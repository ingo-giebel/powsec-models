"""Shared helpers of round 3b: local Bitcoin data, block bootstrap, p-values."""

import json
from datetime import date, timedelta
from pathlib import Path

import numpy as np

import forecast as fc

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT.parent
LAST = "2026-12-22"


def read(path):
    return json.loads(Path(path).read_text())


def dump(name, value):
    def plain(x):
        if isinstance(x, dict):
            return {str(k): plain(v) for k, v in x.items()}
        if isinstance(x, list | tuple | np.ndarray):
            return [plain(v) for v in x]
        if isinstance(x, np.bool_):
            return bool(x)
        if isinstance(x, np.integer):
            return int(x)
        if isinstance(x, float | np.floating):
            return float(f"{float(x):.6g}") if np.isfinite(x) else None
        return x

    (ROOT / name).write_text(json.dumps(plain(value), indent=1))


def calendar(first, last=LAST):
    a, b = date.fromisoformat(first), date.fromisoformat(last)
    return [(a + timedelta(days=i)).isoformat() for i in range((b - a).days + 1)]


# --- Bitcoin, frozen files of earlier rounds --------------------------------


def btc_coinbase():
    raw = read(OLD / "history/coinbase-to-now.json")
    candles = {
        d: tuple(float(v[k]) for k in ("open", "high", "low", "close"))
        for d, v in raw.items()
        if fc.START <= d <= LAST
    }
    candles |= fc.REPAIR
    return fc.Market(candles)


def btc_bitstamp():
    raw = read(OLD / "round2/bitstamp.json")
    market = fc.Market({d: tuple(v) for d, v in raw.items() if d <= LAST})
    rows = {r["time"][:10]: r for r in read(OLD / "round2/cm.json")}
    fees = np.array([float(rows[d]["FeeTotNtv"]) for d in market.days])
    count = np.array([float(rows[d]["BlkCnt"]) for d in market.days])
    return market, fees, count


def btc_blocks():
    rows = read(OLD / "history/blkcnt-to-now.json")
    anchor = read(OLD / "history/anchor.json")["height"]
    return chain(rows, anchor, read(OLD / "history/adjustments.json"), 1)


def chain(rows, anchor, adjustments, scale):
    """Epochs and daily heights as in forecast.blocks; all times are multiplied by scale."""
    rows = [r for r in rows if "2013-01-01" <= r["time"][:10] <= LAST]
    names = [r["time"][:10] for r in rows]
    count = np.cumsum([int(r["BlkCnt"]) for r in rows])
    count = count + anchor - count[names.index("2015-12-31")]
    closes = [
        (d, int(h), scale * (fc.seconds(d) + 86400))
        for d, h in zip(names, count, strict=True)
    ]
    starts = {
        r[1] // fc.EPOCH: r
        for r in adjustments
        if r[1] % fc.EPOCH == 0
        and fc.seconds("2013-01-01") <= r[0] < fc.seconds(LAST) + 86400
    }
    epochs = {
        k: (
            r[1],
            scale * r[0],
            starts[k + 1][2] / r[2] - 1 if k + 1 in starts else None,
        )
        for k, r in starts.items()
    }
    return epochs, closes


# --- statistics -------------------------------------------------------------


def draws(n, block, count, seed):
    """Index matrix of a circular moving-block bootstrap."""
    rng = np.random.default_rng(seed)
    blocks = -(-n // block)
    starts = rng.integers(0, n, (count, blocks))
    index = (starts[:, :, None] + np.arange(block)) % n
    return index.reshape(count, -1)[:, :n]


def bootstrap_p(gain, block, count=9999, seed=1):
    """One-sided p for a positive mean: share of centered bootstrap means above it."""
    gain = np.asarray(gain, float)
    mean = gain.mean()
    centered = gain - mean
    hits = 0
    index = draws(len(gain), block, count, seed)
    for part in np.array_split(index, 20):
        hits += int((centered[part].mean(1) >= mean).sum())
    return (hits + 1) / (count + 1)


def holm(p):
    p = np.asarray(p, float)
    out, worst = np.empty(len(p)), 0.0
    for k, i in enumerate(np.argsort(p)):
        worst = max(worst, (len(p) - k) * p[i])
        out[i] = min(1.0, worst)
    return out


def standard_error(gain, h):
    """Newey-West standard error implied by forecast.p_better."""
    n, u = len(gain), gain - gain.mean()
    lags = max(h - 1, 7)
    v = u @ u + 2 * sum(
        (1 - k / (lags + 1)) * (u[k:] @ u[:-k]) for k in range(1, lags + 1)
    )
    return float(np.sqrt(v) / n)
