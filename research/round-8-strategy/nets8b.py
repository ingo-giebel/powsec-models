"""Round 8, second wave (PLAN-B.md). Writes nets8b.pkl."""
from nets8 import *
from scipy.optimize import nnls
def run2(kind, s):
    torch.set_num_threads(1); D = pd.read_pickle(H7 / "full7.pkl")["A"]; p, E, drift = D["btc"]; n = len(p); t0 = r.ix(p, "2019-12-31", "right"); names = [c for g in m7.ALL7 + ["MSCI"] for c in q7.cols(E, g)]; X = E[names].values; V, known, sg = q7.target(p, drift); seed = SEED + 1000 * s; Ts, w = q7.periods(p, drift); T3 = lambda a: torch.from_numpy(np.asarray(a, "float32")); rh = q7.rhythm(p, drift)[0]; o = np.full(n, np.nan)
    if kind == "TRUST":
        days = [r.ix(p, "2015-12-31", "right"), *[r.ix(p, f"{a}-01-01") + 7 * s for a in range(2017, 2027)]]; nn = np.full(n, np.nan)
        for t, u in zip(days, [*days[1:], n]):
            if t >= n: continue
            k = np.flatnonzero((known <= t) & np.isfinite(V)); q = scaler(X[k]); S, U = q(X[k]), T3(V[k]); net = fit(S, lambda a, i: ((a[..., 0] - U[i]) ** 2).mean(1).sum(), X.shape[1], (16,), 1, seed + t); z = np.arange(t, min(u, n)); nn[z] = out(net, q(X[z])).mean(0)[:, 0].numpy()
        W = np.zeros((n, 2))
        for t in range(t0, n, 21):
            k = np.flatnonzero((known <= t) & np.isfinite(V) & np.isfinite(nn)); z = np.arange(t, min(t + 21, n)); W[z] = nnls(np.c_[rh, nn][k], V[k])[0]; o[z] = np.c_[rh, nn][z] @ W[z[0]]
        return o, W, nn
    q0 = E[STATE].values; days = [t0, *[r.ix(p, f"{a}-01-01") + 7 * s for a in range(2021, 2027)]]
    for t, u in zip(days, [*days[1:], n]):
        k = np.flatnonzero((known <= t) & np.isfinite(V)); A, _, _ = m6.scale(w(Ts[p.index[t].year]), k, k[:1]); fitted = A @ ridge(A, V[k]); q = scaler(q0[k]); S, U = q(q0[k]), T3(V[k] - fitted); net = fit(S, lambda a, i: ((a[..., 0] - U[i]) ** 2).mean(1).sum(), 12, (4,), 1, seed + t, wd=.2); z = np.arange(t, min(u, n)); o[z] = rh[z] + out(net, q(q0[z])).mean(0)[:, 0].numpy()
    return o, None, None
def job2(a): return a, run2(*a)
if __name__ == "__main__":
    with ProcessPoolExecutor(9) as ex: O = dict(ex.map(job2, [(k, s) for k in ("TRUST", "SMALL REST") for s in range(9)]))
    pd.to_pickle(O, HERE / "nets8b.pkl")
    from lib8 import *
    from lib8 import late as L
    Vv = q7.target(p, drift)[0]; g = np.arange(i0 - 1, n); g = g[np.isfinite(Vv[g])]; base = float(np.mean(L(frc(Z7["RHYTHM"])))); res = {}
    for k, nm in (("TRUST", "Rhythm + network, trust learned"), ("SMALL REST", "Rhythm + very small network")):
        z = np.mean([O[k, s][0] for s in range(9)], 0); F = frc(z); q = pos(F); l = L(F); runs = [L(frc(O[k, s][0])) for s in range(9)]; t, c, cls, A, y = daily(q); st = shift_test(c, cls, A); w_ = e.wealth(q, R)
        res[k] = dict(name=nm, final=l[0], later=l, mean_later=float(np.mean(l)), runs=[x[0] for x in runs], runs_mean_later=[float(np.mean(x)) for x in runs], runs_better_than_rhythm=int(sum(np.mean(x) > base for x in runs)), changes=int((np.diff(q) != 0).sum()), fall=float((w_ / np.maximum.accumulate(w_) - 1).min()), correlation=float(np.corrcoef(z[g], Vv[g])[0, 1]), error_against_drift=float(1 - ((Vv[g] - z[g]) ** 2).mean() / (Vv[g] ** 2).mean()), now="BMT"[q[-1]], **st)
        if k == "TRUST": W = np.mean([O[k, s][1] for s in range(9)], 0); res[k]["weights_january"] = {a: [round(float(x), 2) for x in W[r.ix(p, f"{a}-02-01")]] for a in range(2020, 2027)}
        print({a: b for a, b in res[k].items() if a not in ("runs_mean_later",)})
    print("rhythm alone, mean over later trades", base); json.dump(res, open(HERE / "comb8b.json", "w"), indent=1)
