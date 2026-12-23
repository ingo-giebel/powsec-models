"""Contracts of the forecasts: known answers, no look-ahead, honest scoring."""

import io
import json
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import numpy as np
import pytest

import forecast as f


def market(n=420, seed=1, waves=0.0):
    rng = np.random.default_rng(seed)
    first = datetime(2024, 1, 1, tzinfo=UTC)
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
        f, "coinbase", lambda a, b: {d: v for d, v in candles.items() if d <= b}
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
        market=f.Market(candles),
        long=f.Market(candles),
        fees=np.array([v[0] for v in fees.values()]),
        epochs={k: (h, s, 0.1) for k, (h, s, _) in epochs.items()}
        | {len(epochs): (len(epochs) * f.EPOCH, last + 86400, None)},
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
    }
    assert out["difficulty"]["no change"] == pytest.approx(10)
    late = sealed | {"issued_utc": "2025-02-24T09:00:00+00:00"}
    assert set(f.losses(late, offline)) == {"difficulty"}
    after = sealed | {"issued_utc": "2025-04-01T00:20:00+00:00"}
    assert f.losses(after, offline) == {}
    (tmp_path / "2025-02-23.json").write_text(json.dumps(sealed))
    assert f.score(tmp_path)["forecasts"] == 1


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
