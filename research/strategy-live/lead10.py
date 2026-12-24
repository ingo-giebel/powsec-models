"""The leading model of the paper for the live record: chances of the learned rhythm and of 45 bubble networks, averaged. The weights are those of January 2026 and stay frozen."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]; sys.path += [str(HERE.parent / f"round{k}/code") for k in (7, 6)]
import numpy as np, pandas as pd, run6 as r, run7 as q7
from scipy.special import ndtr
EDGES = np.array([-2., -1., -.3, .3, 1., 2.]); K = 7
def features(s):
    """s: log price on trading days -> 14 inputs in units of the market's own swing (models9.features)"""
    d = s.diff(); v = lambda k, m=None: d.rolling(k, min_periods=m or k // 2).std() + 1e-9; y = v(252, 126); u = lambda k: (s - s.shift(k)) / (y * k ** .5); hi = s.rolling(252, min_periods=126).max(); hi2, lo2 = s.rolling(504, min_periods=252).max(), s.rolling(504, min_periods=252).min()
    since = s.rolling(252, min_periods=126).apply(lambda a: len(a) - 1 - a.argmax(), raw=True) / 252
    f = [u(5), u(21), u(63), u(126), u(252), (s - s.shift(504)).fillna(s - s.shift(252)) / (y * 504 ** .5), (s - hi) / (y * 252 ** .5), (s - hi2) / (y * 504 ** .5), (s - lo2) / (y * 504 ** .5), np.log(v(21) / y), np.log(v(63) / v(504, 252)), since, (s - s.rolling(200, min_periods=100).mean()) / (y * 200 ** .5), u(63) - u(252)]
    return np.clip(np.column_stack([a.values for a in f]), -5, 5)
def spread(z, V, known, t0):
    """one number z -> class probabilities from the centered past errors (models9.spread)"""
    n = len(z); P = np.full((n, K), np.nan); g = np.r_[-np.inf, EDGES, np.inf]
    for t in range(t0, n, 21):
        k = np.flatnonzero((known <= t) & np.isfinite(V)); u = V[k] - z[k]; u = u - u.mean(); q = np.arange(t, min(t + 21, n)); c = ndtr((g[None, None] - z[q][:, None, None] - u[None, :, None]) / .3).mean(1); P[q] = np.diff(c, axis=1)
    return P
def networks(price):
    """chances of the seven classes on every day of 2026 and later"""
    N = np.load(HERE / "networks.npz"); x = ((features(np.log(price)) - N["mean"]) / N["sd"]).astype("float32"); h = np.broadcast_to(x, (len(N["O"]), *x.shape))
    for i in range(2): h = np.tanh(h @ N[f"W{i}"] + N[f"B{i}"])
    a = (h @ N["O"] + N["o"]).astype(float); a = np.exp(a - a.max(-1, keepdims=True)); return N, (a / a.sum(-1, keepdims=True)).mean(0)
def surprise(p, drift):
    """expected surprise of Bitcoin per day: frozen chances up to 2025, networks of January 2026 from then on"""
    V, known, _ = q7.target(p, drift); P = spread(q7.rhythm(p, drift)[0], V, known, r.ix(p, "2016-01-04")); N, Q = networks(p.BTC); new = p.index >= "2026-01-01"; old = pd.DataFrame(N["chances"], pd.to_datetime(N["days"])).reindex(p.index).values; B = np.where(new[:, None], Q, old); return ((P + B) / 2) @ N["values"], float(np.nanmax(np.abs((Q - old)[new])))
def either(lead, stress): return np.where(lead != 0, lead, stress)
