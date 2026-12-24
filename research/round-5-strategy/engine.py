"""Portfolio engine. Asset codes: 0 Bitcoin, 1 MSCI World, 2 Treasury bills."""
import json
from pathlib import Path
import numpy as np, pandas as pd
CFG = json.load(open(Path(__file__).resolve().parent / "config.json")); A = ["BTC", "MSCI", "TBILL"]
COST = np.array([CFG["cost_per_side"][a] for a in A])

def positions(F, i0, i1, thr, mode, every, lag=None, initial=None):
    """Asset held from close t to close t+1, for t in i0..i1-1. The decision of day t trades at t+lag."""
    lag = CFG["execution_lag_trading_days"] if lag is None else lag
    risky = A.index(initial or CFG["initial_asset"]); want = np.empty(i1 - i0, int); cash = False
    for n, t in enumerate(range(i0 - lag, i1 - lag)):
        if n % every == 0:
            b, m = F[t]; need = thr * abs(m) if mode == "relative" else thr; d = b - m
            if d >= need and d > 0: risky = 0
            elif -d >= need and d < 0: risky = 1
            cash = b < 0 and m < 0
        want[n] = 2 if cash else risky
    return want

def wealth(pos, R, cost=COST, capital=None):
    """R: simple returns close t to t+1 for the same days as pos. Entry is charged, the final sale is not."""
    g = 1 + R[np.arange(len(pos)), pos]; sw = np.r_[False, pos[1:] != pos[:-1]]
    fee = np.ones(len(pos)); fee[0] = 1 - cost[pos[0]]; k = np.flatnonzero(sw); fee[k] = (1 - cost[pos[k - 1]]) * (1 - cost[pos[k]])
    return (CFG["start_capital_usd"] if capital is None else capital) * np.r_[1, np.cumprod(g * fee)]

def returns(p, i0, i1): v = p[A].values; return v[i0 + 1:i1 + 1] / v[i0:i1] - 1

def hold(p, i0, i1, col, cost):
    v = p[col].values[i0:i1 + 1]; return np.r_[CFG["start_capital_usd"], CFG["start_capital_usd"] * (1 - cost) * v[1:] / v[0]]

def verdict(G, B):
    """Relative advantage over the benchmark gain; losses count by the avoided part."""
    x = (G - B) / abs(B); return x, ("target" if x >= CFG["target_at"] else "valuable" if x >= CFG["valuable_at"] else "no")

def stats(w, pos=None):
    r = w[1:] / w[:-1] - 1; o = dict(final=w[-1], gain=w[-1] - w[0], cagr=(w[-1] / w[0]) ** (252 / len(r)) - 1, maxfall=(w / np.maximum.accumulate(w) - 1).min(), vol=r.std() * 252 ** .5)
    if pos is not None: o |= dict(trades=int((pos[1:] != pos[:-1]).sum()), share=[float((pos == a).mean()) for a in range(3)])
    return o
