"""Raw inputs: real files, simulated world, and corruption after a day for the leak test."""
import json
from pathlib import Path
import numpy as np, pandas as pd
import models as m
ROOT = Path(__file__).resolve().parents[3]; HIST = ROOT / "forecast-models"; SHARED = ROOT / "round4/shared-data"; LAST = "2026-12-22"
COINS = ("eth", "ltc", "xrp", "bch", "xlm"); F = ("open", "high", "low", "close")
sec = lambda d: int(pd.Timestamp(d, tz="UTC").timestamp()); iso = lambda s: pd.Timestamp(int(s), unit="s").strftime("%Y-%m-%d")

def real(record=None):
    d = json.loads((HIST / "round2/bitstamp.json").read_text()); days = [x for x in sorted(d) if x <= LAST]; o = np.array([d[x][:4] for x in days], float)
    if record: o[days.index("2011-11-25"), 1] = record
    load = lambda f: {k: v for k, v in np.load(SHARED / f).items()}
    b = json.loads((HIST / "history/blkcnt-to-now.json").read_text())
    return dict(days=days, daily=o, m5=load("btc-5min.npz"), coins={c: load(f"{c}-1h.npz") for c in COINS}, blocks=[(r["time"][:10], int(r["BlkCnt"])) for r in b if r["time"][:10] <= LAST],
                adj=json.loads((HIST / "history/adjustments.json").read_text()), anchor=json.loads((HIST / "history/anchor.json").read_text())["height"])

def bars(x, step):
    """Whole UTC days from bars: days, OHLC."""
    a = int(np.argmax(x["ts"] % 86400 == 0)); k = (len(x["ts"]) - a) // step; g = {f: x[f][a:a + k * step].reshape(k, step) for f in F}; t = x["ts"][a:a + k * step:step]
    assert (np.diff(x["ts"][a:]) == 86400 // step).all()
    return [iso(s) for s in t], np.column_stack([g["open"][:, 0], g["high"].max(1), g["low"].min(1), g["close"][:, -1]])

def simulated(seed=1, last=LAST):
    """Log variance follows an AR(1) with leverage and jumps; bars from it; blocks from a drifting power."""
    rng = np.random.default_rng(seed); days = list(pd.date_range("2011-08-18", last).strftime("%Y-%m-%d")); n = len(days); wd = pd.DatetimeIndex(days).weekday; lead = days.index("2012-01-01")
    def series(z, step, i0):
        lv, r, v = np.log(9e-4), np.zeros((n, step)), 0
        for i in range(n):
            s = np.exp(lv / 2) * (.7 if wd[i] >= 5 else 1) / np.sqrt(step); r[i] = s * (.6 * z[i, :step] + .8 * rng.standard_normal(step)) * np.sqrt(4 / rng.chisquare(6, step))
            if rng.random() < .02: r[i, rng.integers(step)] -= .06
            lv = np.log(9e-4) + .96 * (lv - np.log(9e-4)) + .25 * rng.standard_normal() - 2.5 * r[i].sum()
        c = np.exp(np.cumsum(r.ravel())) * 10; o = np.r_[10, c[:-1]]; w = np.abs(rng.standard_normal(len(c))) * .3 * np.abs(r).mean(); h = np.maximum(o, c) * (1 + w); l = np.minimum(o, c) * (1 - w)
        x = dict(ts=sec(days[0]) + np.arange(n * step) * (86400 // step), open=o, high=h, low=l, close=c); return {k: q[i0 * step:] for k, q in x.items()}, x
    z = rng.standard_normal((n, 288)); m5, full = series(z, 288, lead); daily = bars(full, 288)[1]
    coins = {c: series(z, 24, i)[0] for c, i in zip(COINS, (2190, 2128, 1962, 2300, 3206))}
    # blocks
    p, D, height, t, start = 1., 1., 214_000 // 2016 * 2016, sec("2012-12-20"), None; adj, count = [[t, height, 1., 1.]], {}
    start = t; end = sec(last) + 86400; lp = 0.
    while t < end:
        t += rng.exponential(600 * D / np.exp(lp)); height += 1; lp += rng.normal(1.2e-5, .004)
        if height % 2016 == 0: D *= float(np.clip(1209600 / (t - start), .25, 4)); start = t; adj.append([int(t), height, D, 1.])
        if t < end and t >= sec("2013-01-01"): count[iso(t)] = count.get(iso(t), 0) + 1
        if iso(t) <= "2015-12-31": anchor = height
    return dict(days=days, daily=daily, m5=m5, coins=coins, blocks=sorted(count.items()), adj=adj[::-1], anchor=anchor)

def corrupt(x, day, keep=40, seed=7):
    """Replace everything after `day` by nonsense; cut the series `keep` days later to save time."""
    rng = np.random.default_rng(seed); T, E = sec(day) + 86400, sec(day) + 86400 * (keep + 1); y = dict(x); i = x["days"].index(day) + 1
    def junk(b):
        q = {k: v[b["ts"] < E].copy() for k, v in b.items()}; bad = q["ts"] >= T; k = bad.sum(); v = np.sort(rng.uniform(1, 9e4, (k, 4)), 1)
        for f, c in zip(("low", "open", "close", "high"), v.T): q[f][bad] = c
        return q
    v = np.sort(rng.uniform(1, 9e4, (keep, 4)), 1); y["days"] = x["days"][:i + keep]; y["daily"] = np.r_[x["daily"][:i], v[:, [1, 3, 0, 2]]]
    y["m5"] = junk(x["m5"]); y["coins"] = {c: junk(b) for c, b in x["coins"].items() if b["ts"][0] < T - 86400 * 600}
    y["blocks"] = [(d, n if d <= day else int(rng.integers(20, 400))) for d, n in x["blocks"] if sec(d) < E]
    # adjustments after the day: wrong times and difficulties, heights continue
    old = [r for r in x["adj"] if r[0] < T]; h = max(r[1] for r in old); d = max(old, key=lambda r: r[1])[2]
    y["adj"] = [[T + 86400 * 3 * k, h + 2016 * k, d * float(rng.uniform(.3, 3)), 1.] for k in range(8, 0, -1)] + old
    return y
