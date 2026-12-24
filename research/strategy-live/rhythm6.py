"""Simple model with learned rhythm: luck tests, stays outside, position now; and the figure."""
import os
for v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "1"
import json, numpy as np, pandas as pd, m6, engine as e, run6 as r, models as M5
from concurrent.futures import ProcessPoolExecutor
def rhythm(p, drift, ms):
    y, known = M5.outcomes(p); sg = m6.swing(p)[:, 0]; V = np.clip((y[:, 0] - drift) / sg, -3, 3); day = (p.index - p.index[0]).days.values / 365.25; n = len(p); L = np.arange(1.5, 8.01, .25); w = {T: np.c_[np.sin(2 * np.pi * day / T), np.cos(2 * np.pi * day / T)] for T in L}; ok = np.isfinite(V); a0, i1 = r.ix(p, "2016-01-04"), n - 1; yr = p.index[a0:i1].year; pos = np.empty(i1 - a0, int); Ts = {}
    for yy in range(2016, p.index[-1].year + 1):
        t1 = int(np.searchsorted(p.index.values, np.datetime64(f"{yy}-01-01"))); k = np.flatnonzero((known <= t1) & ok)
        def f(T): X = w[T][k]; b = np.linalg.solve(X.T @ X + .15 * len(k) * np.eye(2), X.T @ V[k]); return 1 - ((V[k] - X @ b) ** 2).sum() / (V[k] ** 2).sum()
        T = max(L, key=f); Ts[yy] = float(T)
    for T in set(Ts.values()):
        z = np.zeros(n)
        for t in range(r.ix(p, "2015-07-01"), n, 21):
            k = np.flatnonzero((known <= t) & ok); q = np.arange(t, min(t + 21, n)); A, B, _ = m6.scale(w[T], k, q); z[q] = B @ np.linalg.solve(A.T @ A + .3 * len(A) * np.eye(2), A.T @ V[k])
        P = e.positions(np.c_[np.expm1(drift + sg * z), ms], a0, i1, .5, "relative", 1)
        for yy in Ts:
            if Ts[yy] == T: pos[yr == yy] = P[yr == yy]
    return pos, Ts, a0, i1
def world(k):
    d = pd.read_pickle(m6.HERE / "full.pkl"); p = d["p"].copy(); i0 = r.ix(p, "2020-01-02"); rng = np.random.default_rng(9000 + k); lr = np.diff(np.log(p.BTC.values)); q = lr.copy()
    for s, t in ((0, i0), (i0, len(lr))): b = [lr[x:min(x + 63, t)] for x in range(s, t, 63)]; q[s:t] = np.concatenate([b[j] for j in rng.permutation(len(b))])
    p["BTC"] = np.exp(np.r_[np.log(p.BTC.values[0]), np.log(p.BTC.values[0]) + np.cumsum(q)]); pos, Ts, a0, i1 = rhythm(p, d["drift"], pd.read_pickle(m6.HERE / "wave2.pkl")["avg"]["RISK"][:, 1]); return e.wealth(pos[i0 - a0:], e.returns(p, i0, i1))[-1]
if __name__ == "__main__":
    d = pd.read_pickle(m6.HERE / "full.pkl"); w2 = pd.read_pickle(m6.HERE / "wave2.pkl"); p = d["p"]; i0 = r.ix(p, "2020-01-02"); pos, Ts, a0, i1 = rhythm(p, d["drift"], w2["avg"]["RISK"][:, 1]); o = i0 - a0; R = e.returns(p, i0, i1); W = e.wealth(pos[o:], R); sh = r.shifts(pos[o:], R); st = e.stats(W, pos[o:])
    print("learned rhythm", st, "luck by shifts", (1 + (sh >= W[-1]).sum()) / (1 + len(sh)), "holds now", "BMT"[pos[-1]])
    q = pos[o:]; idx = p.index[i0:i1]; c = np.flatnonzero(np.r_[True, q[1:] != q[:-1]]); print([(str(idx[a].date()), "BMT"[q[a]], int(b - a), round(float(np.log1p(R[a:b, q[a]]).sum() - np.log1p(R[a:b, 0]).sum()), 2)) for a, b in zip(c, np.r_[c[1:], len(q)]) if q[a]]); RD = e.returns(p, a0, i0 - 1); print("money 2016 to 2019", round(e.wealth(pos[:o - 1], RD)[-1]), "Bitcoin held", round(e.hold(p, a0, i0 - 1, "BTC", e.COST[0])[-1]))
    with ProcessPoolExecutor(12) as ex: w = np.array(list(ex.map(world, range(300))))
    print("shuffled worlds: median %.0f, 95%% %.0f, as good %.3f, 20%% above holding %.0f%%, 100%% above %.0f%%" % (np.median(w), np.quantile(w, .95), (1 + (w >= W[-1]).sum()) / 301, 100 * np.mean(w - 1e5 >= 1.2 * 579308), 100 * np.mean(w - 1e5 >= 2 * 579308)))
    pd.to_pickle(dict(pos=pos, W=W, worlds=w), m6.HERE / "rhythm6.pkl")
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, matplotlib.dates as md
    h = r.holds(p, i0, i1); ix = p.index[i0:i1 + 1]; old = pd.read_pickle(m6.S5 / "curves.pkl")["W"]["PRIMARY"]; f = lambda k: e.wealth(w2["P"][k][o:], R)
    fig, ax = plt.subplots(figsize=(10, 6.2), dpi=170); S = [("Alle Daten + Halving-Termine", f("BAG BOOSTING cal"), "#c1440e", 2.2, "-"), ("Selbst gelernter Rhythmus", W, "#1f5fa8", 2.2, "-"), ("Börsenstress, ohne Kalender", f("BAG RISK"), "#2e8b57", 1.8, "-"), ("Bisherige Baseline", old, "#8a6fb0", 1.5, "-"), ("Bitcoin halten", h["BTC"], "#444444", 1.6, "--"), ("MSCI World halten", h["MSCI"], "#999999", 1.4, "--")]
    ys = []
    for n, v, c, l, s in S: ax.plot(ix, v, color=c, lw=l, ls=s)
    ax.set_yscale("log"); last = sorted([(np.log(v[-1]), n, v[-1], c) for n, v, c, *_ in S]); y = -9
    for ly, n, v, c in last: y = max(ly, y + .17); ax.annotate(f"{n}\n{v / 1e6:.2f} Mio.".replace(".", ",", 1) if v >= 1e6 else f"{n}\n{v / 1e3:.0f}.000", (ix[-1], v), xytext=(ix[-1] + pd.Timedelta(days=35), np.exp(y)), color=c, fontsize=9, va="center"); y += .10
    ax.set_yticks([1e5, 2e5, 5e5, 1e6, 2e6, 4e6]); ax.set_yticklabels(["100.000", "200.000", "500.000", "1 Mio.", "2 Mio.", "4 Mio."]); ax.minorticks_off(); ax.set_ylim(6e4, 7e6); ax.set_xlim(ix[0], ix[-1] + pd.Timedelta(days=720)); ax.set_xticks([pd.Timestamp(f"{y}-01-01") for y in range(2020, 2027)]); ax.xaxis.set_major_formatter(md.DateFormatter("%Y")); ax.grid(axis="y", color="#e5e5e5"); [ax.spines[s].set_visible(False) for s in ("top", "right")]
    ax.set_title("Was aus 100.000 USD wurde (2. Januar 2020 bis 23. Dezember 2026)", loc="left", fontsize=13, fontweight="bold"); ax.set_ylabel("USD, logarithmisch"); fig.text(.01, .01, "Rückrechnung auf bekannten Kursen, mit Handelskosten, ohne Steuern. Handel einen Tag nach der Prognose.", fontsize=8, color="#666666"); fig.tight_layout(rect=(0, .025, 1, 1)); fig.savefig(m6.HERE / "strategie2.png")
