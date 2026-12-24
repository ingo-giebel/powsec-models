"""Round 8: shared pieces. Positions of all models, true 30-day returns, right calls, tests against chance."""
import os, sys
for v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ.setdefault(v, "1")
import warnings; warnings.filterwarnings("ignore"); sys.dont_write_bytecode = True
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]; PSM = HERE.parent; sys.path[:0] = [str(HERE / "code"), str(PSM / "round7/code"), str(PSM / "round5/audit-fold")]
import json, numpy as np, pandas as pd, m7, m6, models as M5, engine as e, run6 as r, run7 as q7
from nets8 import called
H7 = m7.HERE; H6 = m6.HERE; NAMES = ["Bitcoin", "World shares", "Treasury bills"]
D7 = pd.read_pickle(H7 / "full7.pkl")["A"]; p, E, drift = D7["btc"]; n = len(p); a0, i0, i1 = r.ix(p, "2016-01-04"), r.ix(p, "2020-01-02"), n - 1; R = e.returns(p, i0, i1); sg = m6.swing(p); HOLD = e.hold(p, i0, i1, "BTC", e.COST[0])[-1]
w2 = pd.read_pickle(H6 / "wave2.pkl"); ms = w2["avg"]["RISK"][:, 1]; Z7 = pd.read_pickle(H7 / "z7.pkl")["Z"]["btc"]; WB = pd.read_pickle(H7 / "waveb.pkl"); N7 = pd.read_pickle(H7 / "net7.pkl")
def frc(z, m=None): return np.c_[np.expm1(drift + sg[:, 0] * z), ms if m is None else m]
def pos(F, thr=.5, every=1, lag=1, start=None): return e.positions(F, i0 if start is None else start, i1, thr, "relative", every, lag=lag)
def money(q): return e.wealth(q, R)[-1]
def late(F): return [float(money(pos(F, lag=1 + x))) for x in range(6)]
def corrected():
    """baseline and trees with 1,461 days for every halving cycle (round5/audit-fold/curves.py)"""
    R5, R6 = pd.read_pickle(PSM / "round5/audit-fold/causal.pkl"); d5 = pd.read_pickle(PSM / "round5/strategy/full.pkl"); bags = pd.read_pickle(H6 / "bags.pkl"); F = {k: np.log1p(d5["F"][k]).copy() for k in M5.MODELS[1:-1]}
    for (mode, k), v in R5.items():
        if mode == "fixed": F[k][:, 0] = v
    d6 = pd.read_pickle(H6 / "full.pkl"); return np.expm1(np.mean(list(F.values()), 0)), np.mean([np.c_[np.expm1(d6["drift"] + sg[:, 0] * R6["fixed", b][1]), bags[b][0]["CYCLE"][:, 1]] for b in range(9)], 0)
def base_ms():
    y, kn = M5.outcomes(p); b = np.full(n, np.nan)
    for t in range(300, n): b[t] = y[kn <= t, 1].mean()
    return b
def models():
    """name -> forecasts (n x 2)"""
    B, T = corrected(); bm = base_ms(); net = lambda k: frc(N7["btc", k][:, 0], np.expm1(bm + sg[:, 1] * N7["btc", k][:, 3]))
    F = {"Average of nine models": B, "Boosted trees, all data and halving": T, "Learned four-year rhythm": frc(Z7["RHYTHM"]), "Market stress and credit": w2["avg"]["RISK"], "Inputs that kept their sign": frc(Z7["RELIABLE"]), "Network trained once": net("NET frozen"), "Network trained further": net("NET keeps learning"), "All kinds of data, no halving": w2["avg"]["NO CALENDAR"]}
    return F
def true_returns(days=30):
    """simple returns of the three assets from the close of t over the next `days` calendar days, nan if not over yet"""
    cal = p.index; j = np.searchsorted(cal.values, (cal + pd.Timedelta(days=days)).values, side="right") - 1; ok = cal + pd.Timedelta(days=days) <= cal[-1]; v = p[e.A].values; return np.where(ok[:, None], v[j] / v - 1, np.nan)
def daily(q, days=30, thr=.5, first=None):
    """q: position for i0..i1-1, decided the day before. -> decision days, calls, true class, advantage of the called asset over the mean of three (points)"""
    t = np.arange(i0 - 1, i1 - 1); Y = true_returns(days); ok = np.isfinite(Y[t]).all(1); t, c = t[ok], np.asarray(q)[ok]; y = Y[t]; cls = called(y[:, 0], y[:, 1], thr); return t, c, cls, 100 * (y - y.mean(1, keepdims=True)), y
def shift_test(c, cls, A, lo=21):
    """hit rate and advantage against the same calls shifted in a circle"""
    T = len(c); off = np.arange(lo, T - lo + 1); idx = (np.arange(T)[None] - off[:, None]) % T; S = c[idx]; h0, g0 = (c == cls).mean(), A[np.arange(T), c].mean(); h, g = (S == cls).mean(1), A[np.arange(T)[None], S].mean(1)
    return dict(days=T, hit=float(h0), chance_hit=float(h.mean()), p_hit=float((1 + (h >= h0 - 1e-12).sum()) / (1 + len(h))), advantage=float(g0), chance_advantage=float(g.mean()), p_advantage=float((1 + (g >= g0 - 1e-12).sum()) / (1 + len(g))))
def holm(x): return r.holm(np.array(x))
