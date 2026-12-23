"""Contracts of the forecasts: known answers, no look-ahead, honest scoring."""

import json
from datetime import UTC, datetime, timedelta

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
    monkeypatch.setattr(f, "blocks", lambda last: (epochs, closes))
    return candles, epochs


def test_issue_and_score(offline, tmp_path):
    candles, epochs = offline
    sealed = f.issue()
    assert sealed["data_through"] == "2025-02-23"
    assert sealed["next_day"]["date"] == "2025-02-24"
    low, high = sealed["next_day"]["range_90_usd"]
    assert low < sealed["price_usd"] < high
    assert 0 < sealed["next_day"]["probability_move_4_percent"] < 1
    full = f.Market(candles)
    known = {k: (h, s, 0.1) for k, (h, s, _) in epochs.items()}
    out = f.losses(sealed, full, known)
    assert set(out) == {
        "volatility 1 d",
        "volatility 7 d",
        "range 1 d",
        "move 1 d",
        "difficulty",
    }
    assert out["difficulty"]["no change"] == pytest.approx(10)
    late = sealed | {"issued_utc": "2025-02-24T09:00:00+00:00"}
    assert set(f.losses(late, full, known)) == {"difficulty"}
    (tmp_path / "2025-02-23.json").write_text(json.dumps(sealed))
    assert f.score(tmp_path)["forecasts"] == 1


def test_evaluation_prefers_the_model_when_it_is_right():
    m = f.Market(market(700, seed=3, waves=0.9))
    result = f.evaluate_market(m, m.days[400], m.days[-1])
    assert result["volatility 1 d"]["error_reduction_percent"] > 0
    assert 80 < result["range 1 d"]["coverage_percent"] < 98
    epochs, closes = chain()
    noisy = f.evaluate_difficulty(epochs, closes, 10, 25)
    assert noisy["mean_error_points"]["model"] < noisy["mean_error_points"]["no change"]


def test_tests_and_losses():
    assert f.qlike(1.0, 1.0) == 0
    assert f.pinball(0.0, [-0.1, 0.1]) == pytest.approx(0.005)
    rng = np.random.default_rng(0)
    assert f.p_better(rng.normal(1, 1, 200), 1) < 0.001
    assert f.p_better(rng.normal(-1, 1, 200), 7) > 0.99
