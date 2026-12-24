"""Fold of the strategy audit, finding 1: the halving models without knowledge of the next halving date. Written before any result of this file was seen.
Modes of the cycle input (days since the last halving / length of the cycle):
  old     length = actual distance to the next halving (the error)
  fixed   length = 1,461 days for every cycle (as in the audit; also the length the live record uses for the present cycle)
  live    finished cycles with their actual length, the running cycle with 1,461 days, judged anew at every refit
  blocks  rest of the cycle = missing blocks x 10 minutes, block height from the coin supply two days earlier
Nothing else changes: same models, seeds, refit days, rule, costs. Reads round 5 and round 6, writes only here."""
import os, sys, json, warnings
for v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "1"
warnings.filterwarnings("ignore")
from pathlib import Path
HERE = Path(__file__).resolve().parent; PSM = HERE.parents[1]; sys.path[:0] = [str(PSM / "round6/code"), str(PSM / "round5/strategy")]; sys.dont_write_bytecode = True
import numpy as np, pandas as pd, m6, models as M5, engine as e, run6 as r
from concurrent.futures import ProcessPoolExecutor
from sklearn.ensemble import HistGradientBoostingRegressor
MODES = ("old", "fixed", "live", "blocks"); H = M5.HALVINGS; TD = pd.Timedelta

def phases(cal, mode, old):
    """function of the refit day t -> (sin, cos) of all days"""
    j = np.searchsorted(H.values, cal.values, side="right") - 1; el = (cal - H[j]).days.values.astype(float); full = (H[j + 1] - H[j]).days.values.astype(float)
    f = lambda length: np.c_[np.sin(2 * np.pi * el / length), np.cos(2 * np.pi * el / length)]
    if mode == "old": return lambda t: old
    if mode == "fixed": x = f(1461.); return lambda t: x
    if mode == "live": return lambda t: f(np.where(j < j[t], full, 1461.))
    c = json.load(open(PSM / "forecast-models/round2/cm.json")); s = pd.Series({pd.Timestamp(x["time"][:10]) + TD(days=2): float(x["SplyCur"]) for x in c if x.get("SplyCur")}).sort_index()
    h, left, sub = np.zeros(len(s)), s.values.copy(), 50.
    for _ in range(6): k = np.clip(left, 0, 210000 * sub); h += k / sub; left -= k; sub /= 2
    q = pd.DataFrame({"h": h, "d": s.index - TD(days=1)}, s.index).reindex(cal, method="ffill"); rest = (210000. * (j + 1) - q.h.values) / 144 - (cal - pd.DatetimeIndex(q.d)).days.values
    x = f(el + np.maximum(rest, 1.)); return lambda t: x

def five(a):
    """one model of round 5 for Bitcoin (inputs with the cycle)"""
    mode, name = a; d = pd.read_pickle(PSM / "round5/strategy/full.pkl"); p, f = d["p"], d["f"]; M5.JOBS = 1; y, known = M5.outcomes(p); n = len(p); t0 = int(np.searchsorted(p.index.values, np.datetime64("2015-07-01")))
    allf = [c for c in f if c not in ("b_up", "m_up", "swing", "fall")]; cols = ["sin", "cos"] if name == "cycle" else allf; X0 = f[cols].values; g = phases(p.index, mode, f[["sin", "cos"]].values); si = [cols.index("sin"), cols.index("cos")]; o = np.log1p(d["F"]["mean"][:, 0]); step = 63 if name in ("forest", "boosting", "network") else 21
    for t in range(t0, n, step):
        X = X0.copy(); X[:, si] = g(t); good = np.isfinite(X).all(1); k = np.flatnonzero((known <= t) & good & np.isfinite(y[:, 0])); z = np.arange(t, min(t + step, n)); z = z[good[z]]
        if len(k) >= 500 and len(z): o[z] = M5.fit_predict("ols" if name == "cycle" else name, X[k], y[k, 0], X[z], 20261224)
    return a, o

def six(a):
    """one of nine training runs of round 6: ridge on the calendar and the boosted trees with everything"""
    mode, b = a; d = pd.read_pickle(PSM / "round6/full.pkl"); p, F, drift = d["p"], d["F"], d["drift"]; y, known = M5.outcomes(p); n = len(p); sg = m6.swing(p)[:, 0]; V = np.clip((y[:, 0] - drift) / sg, -3, 3)
    t0 = r.ix(p, str((pd.Timestamp("2015-07-01") + TD(days=9 * b)).date())); C = [c for g in m6.GROUPS for c in F if c.startswith(g + ".")]; X0 = F[C].values; si = [C.index("CYCLE.sin"), C.index("CYCLE.cos")]; g = phases(p.index, mode, X0[:, si]); cyc, tre = np.zeros(n), np.zeros(n)
    for t in range(t0, n, 21):
        k = np.flatnonzero((known <= t) & np.isfinite(V)); z = np.arange(t, min(t + 21, n)); A, B, _ = m6.scale(g(t), k, z); cyc[z] = B @ np.linalg.solve(A.T @ A + .3 * len(A) * np.eye(2), A.T @ V[k])
    for t in range(t0, n, 63):
        X = X0.copy(); X[:, si] = g(t); k = np.flatnonzero((known <= t) & np.isfinite(V)); z = np.arange(t, min(t + 63, n)); A, B, _ = m6.scale(X, k, z)
        tre[z] = HistGradientBoostingRegressor(learning_rate=.03, max_iter=150, max_leaf_nodes=7, min_samples_leaf=100, l2_regularization=10, early_stopping=False, random_state=m6.SEED + 100 * b).fit(A, V[k]).predict(B)
    return a, cyc, tre

def main():
    J5 = [(m, k) for m in MODES for k in ("forest", "network", "boosting", "ridge", "cycle")]; J6 = [(m, b) for m in MODES for b in range(9)]
    with ProcessPoolExecutor(12) as ex: q5 = [ex.submit(five, a) for a in J5]; q6 = [ex.submit(six, a) for a in J6]; R5 = {a: o for a, o in (x.result() for x in q5)}; R6 = {a: (c, t) for a, c, t in (x.result() for x in q6)}
    pd.to_pickle((R5, R6), HERE / "causal.pkl")
if __name__ == "__main__": main(); print("DONE")
