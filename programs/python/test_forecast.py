"""Contracts of the forecasts: known answers, no look-ahead, honest scoring."""

import io
import json
import sys
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import numpy as np
import pytest

import forecast as f


def market(n=420, seed=1, waves=0.0, first=datetime(2024, 1, 1, tzinfo=UTC)):
    rng = np.random.default_rng(seed)
    price, candles = 100.0, {}
    for i in range(n):
        day = first + timedelta(days=i)
        size = 0.01 if day.weekday() >= 5 else 0.03
        size *= np.exp(waves * np.sin(i / 9))
        path = price * np.exp(np.r_[0, rng.normal(0, size / 5, 25).cumsum()])
        candles[day.date().isoformat()] = (
            path[0],
            path.max() * 1.0001,
            path.min() / 1.0001,
            path[-1],
        )
        price = path[-1]
    return candles


def daily_fees(candles, seed=2):
    """Fees that follow the weekday and drift slowly."""
    rng = np.random.default_rng(seed)
    level, out = 0.0, {}
    for day in candles:
        level = 0.9 * level + rng.normal(0, 0.1)
        weekend = datetime.fromisoformat(day).weekday() >= 5
        blocks = int(rng.poisson(144))
        out[day] = (3 * np.exp(level - 0.3 * weekend) * blocks / 144, blocks)
    return out


def with_volume(candles, seed=5):
    """Candles with a volume that drifts and falls to a third at weekends."""
    rng = np.random.default_rng(seed)
    level, out = 0.0, {}
    for day, candle in candles.items():
        level = 0.9 * level + rng.normal(0, 0.1)
        weekend = datetime.fromisoformat(day).weekday() >= 5
        out[day] = (*candle, 9000 * np.exp(level) / (3 if weekend else 1))
    return out


def added_world(rows):
    """The part of the world that the forecasts of volume and span use."""
    long = f.Market(rows)
    volume = f.volume_series(rows, long.days)
    return SimpleNamespace(long=long, volume=volume, span=f.span_series(long))


def chain(n=30, seconds=540):
    """Steady blocks: every epoch is 10% faster than the target."""
    length = f.EPOCH * seconds
    epochs = {
        k: (k * f.EPOCH, k * length, 600 / seconds - 1 if k < n - 1 else None)
        for k in range(n)
    }
    closes = [
        (str(d), int(d * 86400 / seconds) - 1, d * 86400)
        for d in range(1, int(n * length / 86400))
    ]
    return epochs, closes


def test_steady_blocks_give_the_exact_change():
    table = f.difficulty(*chain(), 8)
    late = table[table["blocks"] > 1800]
    assert late["pace"].to_numpy() == pytest.approx(100 / 9, abs=0.2)
    assert late["model"].to_numpy() == pytest.approx(100 / 9, abs=0.5)
    assert (table["low"] < table["model"]).all()
    assert (table["model"] < table["high"]).all()


def test_forecasts_ignore_later_data():
    candles = market()
    m = f.Market(candles)
    days = [300]
    changed = {
        d: v if i <= 300 else tuple(5 * x for x in v)
        for i, (d, v) in enumerate(candles.items())
    }
    other = f.Market(changed)
    for h in (1, 7):
        a, b = m.volatility(h, days), other.volatility(h, days)
        assert {k: v[300] for k, v in a.items()} == {k: v[300] for k, v in b.items()}
    warm = range(120, 301)
    for rule in (f.price_range, f.large_move):
        results = []
        for x in (m, other):
            var = x.volatility(1, warm)["model"]
            out = rule(x.close, var, x.weekday, days)
            results.append(out[0] if isinstance(out, tuple) else out)
        for k in results[0]:
            assert np.array_equal(results[0][k][300], results[1][k][300])


def test_one_year_rules_look_back_exactly_one_year():
    n, t = 500, 450
    close = np.r_[np.zeros(t - f.YEAR), 0.05 * (np.arange(n - t + f.YEAR) % 2)]
    weekday = np.arange(n) % 7
    moves, _ = f.large_move(close, np.linspace(1e-4, 2e-4, n), weekday, [t])
    assert moves["last 365 days"][t] == 1
    assert moves["all days"][t] == pytest.approx(f.YEAR / t, abs=0.01)
    ranges = f.price_range(close, np.full(n, 1e-4), weekday, [t])
    assert ranges["last 365 days"][t] == pytest.approx([-0.05, 0.05])


def test_one_year_rules_stay_out_of_the_main_verdict():
    rng = np.random.default_rng(4)
    loss = {k: rng.normal(m, 0.1, 300) for k, m in (("all days", 2.0), ("model", 1.0))}
    loss["last 365 days"] = np.full(300, 0.5)
    loss["last 365 days, median, weekday"] = np.full(300, 0.6)
    result = f.compare_twice(loss, np.arange(300), 1)
    assert result["error_reduction_percent"] > 40
    strict = result["with_one_year_rules"]
    assert strict["best_simple_rule"] == "last 365 days"
    assert strict["error_reduction_percent"] < 0
    assert strict["p_value"] > 0.99


def test_calm_weekends_are_learned():
    m = f.Market(market())
    out = m.volatility(1, range(300, 400))["model"]
    before_weekend = np.isin((m.weekday + 1) % 7, (5, 6))
    days = np.arange(300, 400)
    calm = out[days[before_weekend[days]]].mean()
    assert calm < 0.4 * out[days[~before_weekend[days]]].mean()


def test_missing_day_is_rejected():
    candles = market(40)
    del candles["2024-01-20"]
    with pytest.raises(ValueError, match="Missing daily candles"):
        f.Market(candles)


@pytest.fixture
def offline(monkeypatch):
    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(2025, 2, 24, 0, 20, tzinfo=tz)

    candles = market(430)
    rows = with_volume(candles)
    epochs, closes = chain()
    last = f.seconds("2025-02-24")
    shift = last - closes[-1][2]
    epochs = {k: (h, s + shift, c) for k, (h, s, c) in epochs.items()}
    closes = [
        (
            datetime.fromtimestamp(s + shift - 86400, UTC).date().isoformat(),
            h,
            s + shift,
        )
        for _, h, s in closes
    ]
    monkeypatch.setattr(f, "datetime", Clock)
    monkeypatch.setattr(
        f, "coinbase", lambda a, b: {d: v for d, v in rows.items() if d <= b}
    )
    monkeypatch.setattr(
        f, "bitstamp", lambda a, b: {d: v for d, v in candles.items() if d <= b}
    )
    monkeypatch.setattr(f, "blocks", lambda last: (epochs, closes))
    fees = daily_fees(candles)
    monkeypatch.setattr(
        f, "daily_fees", lambda last: {d: v for d, v in fees.items() if d <= last}
    )
    return SimpleNamespace(
        **vars(added_world(rows)),
        rows=rows,
        candles=candles,
        market=f.Market(candles),
        fees=np.array([v[0] for v in fees.values()]),
        epochs={k: (h, s, 0.1) for k, (h, s, _) in epochs.items()}
        | {len(epochs): (len(epochs) * f.EPOCH, last + 86400, None)},
    )


@pytest.mark.parametrize(
    "time, allowed",
    [
        ("23:20", False),
        ("00:00", True),
        ("00:20", True),
        ("02:00", True),
        ("02:01", False),
        ("15:00", False),
    ],
)
def test_utc_scoring_window(offline, monkeypatch, time, allowed):
    stamp = datetime.fromisoformat(f"2025-02-24T{time}:00+00:00")
    monkeypatch.setattr(f.datetime, "now", lambda tz: stamp)
    if allowed:
        assert f.issue(require_scoring_window=True)["issued_utc"] == stamp.isoformat()
    else:
        with pytest.raises(SystemExit, match="Outside UTC scoring window") as exc:
            f.issue(require_scoring_window=True)
        for field in (
            f"issued_utc={stamp.isoformat()}",
            "data_through=2025-02-23",
            "close=2025-02-24T00:00:00+00:00",
            "deadline_seconds=7200",
        ):
            assert field in str(exc.value)


def test_scoring_window_rechecks_seal_time(offline, monkeypatch):
    times = iter(
        [
            datetime(2025, 2, 24, 1, 59, tzinfo=UTC),
            datetime(2025, 2, 24, 2, 0, 1, tzinfo=UTC),
        ]
    )
    monkeypatch.setattr(f.datetime, "now", lambda tz: next(times))
    with pytest.raises(SystemExit, match="02:00:01"):
        f.issue(require_scoring_window=True)
    with pytest.raises(SystemExit, match="Outside UTC scoring window"):
        f.require_window("2025-02-23T23:59:59+00:00", "2025-02-23", 7200)


def test_scoring_window_cli_deadline_and_override(offline, monkeypatch, capsys):
    monkeypatch.setenv("POWSEC_FORECAST_DEADLINE_SECONDS", "1199")
    args = ["forecast.py", "issue", "--require-scoring-window"]
    monkeypatch.setattr(sys, "argv", args)
    with pytest.raises(SystemExit, match="deadline_seconds=1199"):
        f.main()
    for options in (args + ["--scoring-deadline-seconds", "1200"], args[:2]):
        monkeypatch.setattr(sys, "argv", options)
        f.main()
        assert (
            json.loads(capsys.readouterr().out)["issued_utc"]
            == "2025-02-24T00:20:00+00:00"
        )


def test_issue_and_score(offline, tmp_path):
    sealed = f.issue()
    assert sealed["data_through"] == "2025-02-23"
    assert sealed["next_day"]["date"] == "2025-02-24"
    low, high = sealed["next_day"]["range_90_usd"]
    assert low < sealed["price_usd"] < high
    assert 0 < sealed["next_day"]["probability_move_4_percent"] < 1
    assert 0 < sealed["next_7_days"]["probability_fall_10_percent"] < 1
    assert sealed["next_day"]["fees_btc"] == pytest.approx(3, rel=0.7)
    out = f.losses(sealed, offline)
    assert set(out) == {
        "volatility 1 d",
        "volatility 7 d",
        "range 1 d",
        "move 1 d",
        "fees 1 d",
        "fees 7 d",
        "fall 7 d",
        "difficulty",
        *f.ADDED,
    }
    assert out["difficulty"]["no change"] == pytest.approx(10)
    late = sealed | {"issued_utc": "2025-02-24T09:00:00+00:00"}
    assert set(f.losses(late, offline)) == {"difficulty"}
    after = sealed | {"issued_utc": "2025-04-01T00:20:00+00:00"}
    assert f.losses(after, offline) == {}
    (tmp_path / "2025-02-23.json").write_text(json.dumps(sealed))
    assert f.score(tmp_path)["forecasts"] == 1


def test_archived_tail_verifies_offline_after_serialization(offline):
    sealed = json.loads(json.dumps(f.issue(), indent=2, allow_nan=False))
    world = f.World(sealed["data_through"])
    assert sealed["input_sha256"] == world.digest()
    assert sealed["volume_sha256"] == f.digest(world.volume.tolist())
    tail = sealed["input_tail"]
    assert f.verify_input_tail(sealed)
    assert f.digest(tail) == sealed["input_tail_sha256"]
    days = world.long.days[-14:]
    for source in ("coinbase", "bitstamp", "daily", "closes", "volume"):
        assert list(tail[source]) == days
    assert list(tail["epochs"]) == [str(k) for k in sorted(world.epochs)[-2:]]
    for source, candles in world.candles.items():
        assert tail[source] == {day: f.rounded(candles[day]) for day in days}
    assert tail["daily"][days[-1]] == f.rounded(world.daily[days[-1]])
    assert tail["closes"][days[-1]] == list(world.closes[-1][1:])
    assert tail["volume"][days[-1]] == f.rounded(world.volume[-1])

    for source, rows in tail.items():
        for key, row in rows.items():
            rows[key] = None
            assert not f.verify_input_tail(sealed), (source, key)
            rows[key] = row
    assert f.verify_input_tail(sealed)


def test_issue_survives_the_day_of_an_adjustment(offline, monkeypatch):
    epochs, closes = f.blocks("2025-02-23")
    k = max(epochs)
    start = closes[-1][1] + 1
    late = epochs | {k: (*epochs[k][:2], 0.1), k + 1: (start, closes[-1][2] - 1, None)}
    monkeypatch.setattr(f, "blocks", lambda last: (late, closes))
    sealed = f.issue()
    assert sealed["next_difficulty"] is False
    assert sealed["next_day"]["fees_btc"] > 0
    assert "difficulty" not in f.losses(sealed, offline)


def test_evaluation_prefers_the_model_when_it_is_right():
    m = f.Market(market(700, seed=3, waves=0.9))
    result = f.evaluate_market(m, m.days[400], m.days[-1])
    assert result["volatility 1 d"]["error_reduction_percent"] > 0
    assert 80 < result["range 1 d"]["coverage_percent"] < 98
    epochs, closes = chain()
    noisy = f.evaluate_difficulty(epochs, closes, 10, 25, "")
    assert noisy["mean_error_points"]["model"] < noisy["mean_error_points"]["no change"]


def test_network_forecasts_ignore_later_data():
    candles = market(500)
    table = np.array(list(daily_fees(candles).values()))
    a = f.Market(candles)
    b = f.Market(
        {d: v if i <= 400 else (9, 9, 9, 9) for i, (d, v) in enumerate(candles.items())}
    )
    changed = np.where(np.arange(500)[:, None] <= 400, table, 7.0)
    for h in (1, 7):
        x = f.fee_forecasts(a, *table.T, h, [400])
        y = f.fee_forecasts(b, *changed.T, h, [400])
        assert {k: v[400] for k, v in x.items()} == {k: v[400] for k, v in y.items()}
    x, _ = f.fall_risk(a, [400], 1)
    y, _ = f.fall_risk(b, [400], 1)
    assert {k: v[400] for k, v in x.items()} == {k: v[400] for k, v in y.items()}


def test_network_evaluation_finds_the_weekday_pattern():
    candles = market(900, waves=0.9)
    fees = np.array(list(daily_fees(candles).values()))
    m = f.Market(candles)
    world = SimpleNamespace(long=m, fees=fees[:, 0], count=fees[:, 1])
    result = f.evaluate_network(world, m.days[600], m.days[-1])
    assert result["fees 1 d"]["error_reduction_percent"] > 10
    assert result["fees 1 d"]["p_value"] < 0.05
    assert result["fall 7 d"]["count"] == 293


def test_fees_from_blocks_count_only_the_day(monkeypatch):
    first = int(f.seconds("2026-01-02"))

    def reply(url):
        if "timestamp" in url:
            return {"height": 14}
        top = int(url.rsplit("/", 1)[1])
        return [
            {
                "height": h,
                "timestamp": first + (h - 4) * 9000,
                "extras": {"totalFees": 10**8},
            }
            for h in range(top, top - 5, -1)
        ]

    monkeypatch.setattr(f, "fetch", reply)
    monkeypatch.setattr(f.time, "sleep", lambda _: None)
    assert f.fees_from_blocks("2026-01-02") == (10.0, 10)


def test_an_empty_page_of_blocks_is_an_error(monkeypatch):
    monkeypatch.setattr(f, "fetch", lambda url: {"height": 9} if "time" in url else [])
    with pytest.raises(ValueError, match="no blocks from 9"):
        f.fees_from_blocks("2026-01-02")


@pytest.mark.parametrize("count", [71, 289])
def test_a_day_with_missing_blocks_is_rejected(monkeypatch, count):
    row = {"time": "2026-01-01T00", "FeeTotNtv": "3", "BlkCnt": "144"}
    monkeypatch.setattr(f, "fetch", lambda url, **query: {"data": [row]})
    monkeypatch.setattr(f, "fees_from_blocks", lambda day: (3.0, count))
    with pytest.raises(ValueError, match=f"{count} blocks for 2026-01-02"):
        f.daily_fees("2026-01-02")


def test_a_failed_request_is_repeated(monkeypatch):
    replies = [TimeoutError(), OSError(), io.BytesIO(b"[1]")]

    def urlopen(request, timeout):
        reply = replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply

    monkeypatch.setattr(f.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(f.time, "sleep", lambda _: None)
    assert f.fetch("https://example.org") == [1]
    replies[:] = [TimeoutError()] * 3
    with pytest.raises(TimeoutError):
        f.fetch("https://example.org")


def test_changed_rules_are_not_averaged(offline, tmp_path):
    sealed = f.issue() | {"data_through": "2025-02-20"}
    sealed["issued_utc"] = "2025-02-21T00:20:00+00:00"
    (tmp_path / "2025-02-20.json").write_text(json.dumps(sealed))
    assert f.score(tmp_path)["mean_loss"]["range 1 d"]["count"] == 1
    del sealed["for_scoring"]["range_1"]["last 365 days"]
    sealed |= {"data_through": "2025-02-21", "issued_utc": "2025-02-22T00:20:00+00:00"}
    (tmp_path / "2025-02-21.json").write_text(json.dumps(sealed))
    with pytest.raises(ValueError, match="range 1 d"):
        f.score(tmp_path)


def test_tests_and_losses():
    assert f.qlike(1.0, 1.0) == 0
    assert f.pinball(0.0, [-0.1, 0.1]) == pytest.approx(0.005)
    rng = np.random.default_rng(0)
    assert f.p_better(rng.normal(1, 1, 200), 1) < 0.001
    assert f.p_better(rng.normal(-1, 1, 200), 7) > 0.99


def test_volume_and_span_ignore_later_data():
    rows, t = with_volume(market(700)), 600
    noise = np.random.default_rng(8).lognormal(0, 1, 700)
    changed = {
        d: v if i <= t else (9.0, 9.0 + noise[i], 8.0, 8.5, 1e4 * noise[i])
        for i, (d, v) in enumerate(rows.items())
    }
    a, b = added_world(rows), added_world(changed)
    for name, (_, h) in f.ADDED.items():
        for every in (1, 7):
            results = []
            for world in (a, b):
                y, out = f.added_forecasts(world, name, range(0, 700, every), every)
                out["range"] = f.error_range(out["model"], y, h, range(700))
                results.append(out)
            for k, v in results[0].items():
                other = results[1][k]
                assert np.array_equal(v[: t + 1], other[: t + 1], equal_nan=True)
                assert np.isfinite(v[t]).all()
                assert not np.array_equal(v[t + 1 :], other[t + 1 :], equal_nan=True)


def test_volume_forecast_learns_the_weekend():
    world = added_world(with_volume(market(900)))
    y, out = f.added_forecasts(world, "volume 1 d", range(900))
    days = np.arange(500, 899)
    error = {k: np.mean((v - y)[days] ** 2) for k, v in out.items()}
    assert error["model"] < 0.02
    assert error["model"] < 0.8 * min(v for k, v in error.items() if k != "model")
    limits = f.error_range(out["model"], y, 1, days)[days]
    inside = (y[days] >= limits[:, 0]) & (y[days] <= limits[:, 1])
    assert 0.85 < inside.mean() < 0.95


def test_one_year_rules_of_volume_know_the_weekday_and_nothing_newer():
    n = 800
    weekday = np.arange(n) % 7
    volume = np.where(weekday >= 5, 100.0, 1000.0)
    volume[:300] *= 50
    long = SimpleNamespace(weekday=weekday, var=np.full(n, 1e-3))
    _, out = f.volume_forecasts(long, volume, 1, [])
    friday, sunday = 788 - 788 % 7 + 4, 788 - 788 % 7 + 6
    for how in ("mean", "median", "mean of logs"):
        rule = np.exp(out[f"last 365 days, {how}, weekday"])
        assert rule[[friday, sunday]] == pytest.approx([100, 1000])
    assert np.exp(out["last 365 days, median"][friday]) == pytest.approx(1000)
    assert np.exp(out["last 365 days, mean"][friday]) == pytest.approx(743, abs=3)
    assert np.exp(out["last 365 days, mean of logs"][friday]) < 600
    y, out = f.volume_forecasts(long, np.arange(1.0, n + 1), 7, [])
    # The next seven days after day 500 (volume 501) have the mean volume 505.
    assert np.exp(y[500]) == pytest.approx(505)
    # The newest known outcome is that of day 493; 365 of them end there.
    assert np.exp(out["last 365 days, median"][500]) == pytest.approx(498 - 182)


def test_span_rules_scale_the_month_by_the_weekday():
    n = 700
    weekday = np.arange(n) % 7
    span = np.array([4.0, 4, 4, 4, 4, 2, 1])[weekday]
    long = SimpleNamespace(weekday=weekday, ret=np.zeros(n))
    _, out = f.span_forecasts(long, span, [])
    week = np.arange(693, 700)
    rule = np.exp(out["30-day median, weekday"])[week]
    assert rule == pytest.approx([4, 4, 4, 4, 2, 1, 4])
    recent = np.exp(out["last 365 days, median, weekday"])[week]
    assert recent == pytest.approx([4, 4, 4, 4, 1.5, 1.5, 4], abs=0.51)


def test_published_volume_and_span_match_the_scored_values(offline):
    sealed = f.issue()
    logs, day, week = (sealed[k] for k in ("for_scoring", "next_day", "next_7_days"))
    assert sealed["not_available"] == {}
    pairs = (
        (day["coinbase_volume_btc"], np.exp(logs["log_volume_1"]["model"])),
        (week["coinbase_volume_btc_per_day"], np.exp(logs["log_volume_7"]["model"])),
        (
            np.log1p(day["high_low_span_percent"] / 100),
            np.exp(logs["log_span_1"]["model"]) / 100,
        ),
    )
    for published, scored in pairs:
        assert published == pytest.approx(scored, rel=1e-4)
    for block, name in (
        (day, "coinbase_volume_{}btc"),
        (week, "coinbase_volume_{}btc_per_day"),
        (day, "high_low_span_{}percent"),
    ):
        low, high = block[name.format("range_90_")]
        assert low < block[name.format("")] < high


VOLUME = {"volume 1 d", "volume 7 d"}


@pytest.mark.parametrize(
    ("day", "column", "value", "lost"),
    [
        ("2025-02-23", 4, 0.0, VOLUME),
        ("2025-02-23", 4, None, VOLUME),
        ("2025-02-23", 4, "n/a", VOLUME),
        ("2025-02-23", 4, 20.0, VOLUME),
        ("2025-02-23", 4, 1e9, VOLUME),
        ("2024-09-01", 4, 0.0, VOLUME),
        ("2025-02-23", slice(4, 5), (), VOLUME),
        ("2025-02-23", "low", None, {"volume 1 d", "span 1 d"}),
        ("2025-02-23", "flat", None, {"volume 1 d", "span 1 d"}),
    ],
)
def test_bad_input_removes_only_what_needs_it(
    offline, tmp_path, day, column, value, lost
):
    good = f.issue()
    if column in ("low", "flat"):
        o, high, low, c = offline.candles[day]
        offline.candles[day] = (o, low, high, c) if column == "low" else (c,) * 4
    else:
        row = list(offline.rows[day])
        row[column] = value
        offline.rows[day] = tuple(row)
    sealed = f.issue()
    assert set(sealed["not_available"]) == lost
    assert all(day in reason for reason in sealed["not_available"].values())
    assert {k for k, (key, _) in f.ADDED.items() if key in sealed["for_scoring"]} == (
        set(f.ADDED) - lost
    )
    if lost == VOLUME:
        for block in ("next_day", "next_7_days", "for_scoring"):
            rest = {k: v for k, v in good[block].items() if "volume" not in k}
            assert sealed[block] == rest
        assert sealed["input_sha256"] == good["input_sha256"]
        if day == sealed["data_through"]:
            assert sealed["input_tail"]["volume"][day] is None
            assert f.verify_input_tail(json.loads(json.dumps(sealed, allow_nan=False)))
    for block, count in (("next_day", 5), ("next_7_days", 3)):
        first = [k for k in sealed[block] if "volume" not in k and "span" not in k]
        assert len(first) == count
    (tmp_path / "2025-02-23.json").write_text(json.dumps(sealed))
    assert f.score(tmp_path)["forecasts"] == 1


def test_an_unexpected_error_is_named_and_stops_nothing(offline, monkeypatch):
    monkeypatch.setattr(f, "volume_forecasts", lambda *_: 1 / 0)
    sealed = f.issue()
    assert set(sealed["not_available"]) == VOLUME
    assert "zero" in sealed["not_available"]["volume 1 d"]
    assert sealed["next_day"]["high_low_span_percent"] > 0
    assert sealed["next_day"]["fees_btc"] > 0


def test_seven_days_are_scored_only_when_all_are_over(offline):
    sealed = f.issue()
    end = offline.long.days.index("2025-02-23")
    for known in (0, 1, 6, 7):
        rows = dict(list(offline.rows.items())[: end + known + 1])
        world = SimpleNamespace(**(vars(offline) | vars(added_world(rows))))
        out = f.losses(sealed, world)
        assert ("volume 1 d" in out) == (known >= 1)
        assert ("span 1 d" in out) == (known >= 1)
        assert ("volume 7 d" in out) == (known == 7)
    forecast = sealed["for_scoring"]["log_volume_7"]["last day"]
    actual = np.log(np.mean([v[4] for v in rows.values()][-7:]))
    assert out["volume 7 d"]["last day"] == pytest.approx((forecast - actual) ** 2)
    high, low = rows["2025-02-24"][1:3]
    expected = np.exp(sealed["for_scoring"]["log_span_1"]["model"])
    miss = abs(expected - 100 * np.log(high / low))
    assert out["span 1 d"]["model"] == pytest.approx(miss, rel=1e-3)


def test_an_implausible_outcome_is_not_scored(offline):
    sealed = f.issue()
    rows = offline.rows | {"2025-02-24": (*offline.rows["2025-02-24"][:4], 0.0)}
    world = SimpleNamespace(**(vars(offline) | vars(added_world(rows))))
    assert set(f.losses(sealed, offline)) - set(f.losses(sealed, world)) == VOLUME


def test_files_of_earlier_versions_are_still_scored(offline, tmp_path):
    new = f.issue() | {"data_through": "2025-02-20"}
    new["issued_utc"] = "2025-02-21T00:20:00+00:00"
    old = json.loads(json.dumps(new)) | {"data_through": "2025-02-19"}
    old["issued_utc"] = "2025-02-20T00:20:00+00:00"
    for key, _ in f.ADDED.values():
        del old["for_scoring"][key]
    del old["not_available"], old["volume_sha256"]
    del old["input_tail"], old["input_tail_sha256"]
    assert not f.verify_input_tail(old)
    for sealed in (new, old):
        (tmp_path / f"{sealed['data_through']}.json").write_text(json.dumps(sealed))
    mean_loss = f.score(tmp_path)["mean_loss"]
    assert mean_loss["volatility 1 d"]["count"] == 2
    assert mean_loss["volume 1 d"]["count"] == mean_loss["span 1 d"]["count"] == 1
    assert "volume 7 d" not in mean_loss


def test_coinbase_keeps_the_volume_and_repairs_only_prices(monkeypatch):
    first = int(f.seconds("2017-04-14"))
    page = [[first + 86400, 0.06, 1200, 1170, 1173, 77.5], [first, 1, 3, 2, 2]]
    monkeypatch.setattr(f, "fetch", lambda url, **query: page)
    monkeypatch.setattr(f.time, "sleep", lambda _: None)
    rows = f.coinbase("2017-04-14", "2017-04-15")
    assert rows["2017-04-15"] == (*f.REPAIR["2017-04-15"], 77.5)
    assert rows["2017-04-14"] == (2, 3, 1, 2)
    volume = f.volume_series(rows, ["2017-04-13", "2017-04-14", "2017-04-15"])
    assert np.isnan(volume[:2]).all()
    assert volume[2] == 77.5


def test_only_flat_days_of_the_early_years_count_as_a_small_span():
    early = f.Market({"2015-01-06": (9, 9, 9, 9), "2015-01-07": (9, 10, 9, 9)})
    assert f.span_series(early) == pytest.approx([0.01, 100 * np.log(10 / 9)])
    late = f.Market({"2016-01-06": (9, 9, 9, 9), "2016-01-07": (9, 8, 10, 9)})
    assert np.isnan(f.span_series(late)).all()


def test_evaluation_of_volume_and_span_uses_both_periods():
    first = datetime(2018, 9, 1, tzinfo=UTC)
    world = added_world(with_volume(market(1700, waves=0.9, first=first)))
    last = world.long.days[-1]
    result = f.evaluate_added(world)
    halves = [f"2020-01-01 to {d}" for d in ("2022-12-31", last)]
    assert set(result) == {*halves, f"2023-01-01 to {last}"}
    for name, (_, h) in f.ADDED.items():
        a, both = (result[k][name]["count"] for k in halves)
        assert a == 1096 - h
        assert both == a + result[f"2023-01-01 to {last}"][name]["count"]
    volume = result[halves[0]]["volume 1 d"]
    assert volume["error_reduction_percent"] > 10
    assert "last 365 days" not in volume["best_simple_rule"]
    assert 80 < volume["coverage_percent"] < 97
    assert volume["saturdays"]["count"] == 157
    assert volume["saturdays"]["median_outcome_to_forecast"] == pytest.approx(
        1, abs=0.1
    )
    assert "saturdays" not in result[halves[0]]["volume 7 d"]
