"""Round 12: all networks, refitted every five years with the outcomes known by then. usage: run12.py val | test"""
import time; from nets12 import *; import nets12 as nn
from concurrent.futures import ProcessPoolExecutor
STAGE = sys.argv[1] if len(sys.argv) > 1 else "val"; CUTS = {"val": range(1960, 1990, 5), "test": range(1990, 2030, 5)}[STAGE]; END = {"val": 1990, "test": 2027}[STAGE]; RUNS = 3
NETS = ["DENSE", "MEMORY", "RESERVOIR", "REWIRING", "GROWING", "EVOLUTION", "PLASTIC", "GRAPH", "SIMULATED WORLDS", "WORST DECADE"]
Z = np.load(HERE / "shares12.npz"); NAMES = list(Z["names"]); DAYS = pd.DatetimeIndex(Z["days"]); WK = np.arange(504, len(DAYS), STEP); WK = WK[DAYS[WK].year < END]; X = Z["X"][:, WK].astype("float32"); Y = Z["Y"][:, WK].astype("float32").copy(); YR = DAYS[WK].year.values; TR = np.arange(55) < 50; FULL = np.isfinite(X).all(-1)
KNOWN = np.minimum(WK + H, len(DAYS) - 1); KD = DAYS[KNOWN]; SWX = [0, 7, 8]
def cases(cut):
    """series, weeks of all training cases with outcomes known before January 1 of `cut`"""
    ok = FULL & np.isfinite(Y) & (KD < f"{cut}-01-01")[None] & TR[:, None]; return np.nonzero(ok)
def scale(cut): s, w = cases(cut); A = X[s, w]; return A.mean(0), A.std(0) + 1e-6
def job(a):
    kind, cut, r_ = a; t0 = time.time(); seed = SEED + 1000 * r_ + cut * 7 + 31 * NETS.index(kind) if kind in NETS else 0; s, w = cases(cut); mu, sd = scale(cut); Xs = np.clip((X - mu) / sd, -5, 5); A, y, dec = Xs[s, w], Y[s, w], YR[w] // 10; SPLIT["clock"] = (np.arange(len(YR)), YR.astype(float)); split(YR[w], w, r_); te = (YR >= cut) & (YR < cut + 5); out = np.full((55, int(te.sum())), np.nan, "float32"); ok = FULL[:, te]; info = {}
    fill = lambda f: out.__setitem__(ok, f(Xs[:, te][ok]))
    if kind == "SWING": b = logistic(A[:, SWX], y); fill(lambda x: x[:, SWX] @ b[:-1] + b[-1])
    elif kind == "LOGIT": b = logistic(A, y); fill(lambda x: x @ b[:-1] + b[-1]); info = dict(weights=b.tolist())
    elif kind == "DENSE": fill(predict(dense(A, y, dec, seed))); info = dense.info
    elif kind == "WORST DECADE": fill(predict(worst_decade(A, y, dec, seed)))
    elif kind == "SIMULATED WORLDS":
        W = np.load(HERE / "worlds12.npz"); a, b = W["X"].reshape(-1, 27), W["Y"].ravel(); g = np.isfinite(a).all(1) & np.isfinite(b); a, b = a[g], b[g]; a = np.clip((a - a.mean(0)) / (a.std(0) + 1e-6), -5, 5); fill(predict(dense(A, y, dec, seed + 1, start=pre(a, b, seed, len(W["Y"]), W["Y"].shape[2], g, (YR[w], w, r_)), steps=1200, lr=.001)))
    elif kind == "REWIRING": fill(predict(rewiring(A, y, dec, seed))); info = {k: v for k, v in rewiring.info.items() if k not in ("before", "after") or (r_ == 0 and cut == CUTS[-1])}
    elif kind == "GROWING": fill(growing_predict(growing(A, y, dec, seed))); info = growing.info
    elif kind == "MEMORY":
        Xz = np.nan_to_num(Xs); look = lambda s_, w_: Xz[s_[:, None], np.maximum(0, w_[:, None] + np.arange(-WEEKS + 1, 1))]; f = memory_predict(memory(lambda j: look(s[j], w[j]), len(s), y, dec, seed)); q, k = np.nonzero(ok); k0 = np.flatnonzero(te)[0]; out[ok] = np.concatenate([f(look(q[i:i + 4000], k[i:i + 4000] + k0)) for i in range(0, len(q), 4000)])
    elif kind == "RESERVOIR": R_ = Reservoir(seed); St = R_.states(np.nan_to_num(Xs[:, YR < cut + 5])); m, v = St[s, w].mean(0), St[s, w].std(0) + 1e-6; b = logistic(np.c_[A, (St[s, w] - m) / v][::2], y[::2], .02); k = np.flatnonzero(te); out[ok] = (np.concatenate([Xs[:, k], (St[:, k] - m) / v], -1) @ b[:-1] + b[-1])[ok]
    elif kind == "EVOLUTION":
        L = YR < cut; yy = np.full((50, int(L.sum())), np.nan, "float32"); k = w < L.sum(); yy[s[k], w[k]] = y[k]; P = evolution(Xs[:50, L], yy, YR[L] // 10, seed); z = evolution_predict(P)(Xs[:, YR < cut + 5]); out[ok] = z[:, te[:z.shape[1]]][ok]; info = evolution.info
    elif kind == "GRAPH":
        L = np.flatnonzero((YR < cut) & (KD < f"{cut}-01-01")); R = Z["R"]; split(YR[L[::2]], L[::2], r_); At = np.stack([neighbours(R[:50], WK[t]) for t in L[::2]]); P = graph(Xs[:50, L[::2]].transpose(1, 0, 2), At, np.where(FULL, Y, np.nan)[:50, L[::2]].T, seed); f = graph_predict(P); k = np.flatnonzero(te); Ae = np.stack([neighbours(R, WK[t]) for t in k]); out[ok] = np.concatenate([graph_eval(f, Xs[:, k[i:i + 50]].transpose(1, 0, 2), Ae[i:i + 50]) for i in range(0, len(k), 50)]).T[ok]
    return kind, cut, r_, te, out, info, time.time() - t0
def pre(a, b, seed, worlds, weeks, good, real):
    """first school: artificial markets; every member stops on other worlds"""
    n = np.arange(len(good))[good] // (len(good) // worlds); SPLIT["parts"] = [(np.flatnonzero(n % 6 != k % 6), np.flatnonzero(n % 6 == k % 6)) for k in range(M)]; P = dense(a, b, np.zeros(len(b)), seed); split(*real); return P
def graph_eval(f, x, A): return f(x, A)
def life(r_):
    """PLASTIC: one run through all weeks; scaling from the cases known in 1960, fixed for life"""
    t0 = time.time(); mu, sd = scale(1960); Xs = np.clip((X - mu) / sd, -5, 5); out = plastic(np.where(FULL[..., None], Xs, np.nan), Y, 13, int(np.flatnonzero(YR >= 1935)[0]), SEED + 77 * r_, TR); 
    k = np.flatnonzero(YR >= 1935); z = out.copy()          # trust in its own forecasts: logistic regression on the past ones, new every 26 weeks
    for t in range(np.flatnonzero(YR >= CUTS[0])[0], len(WK), 26): q = k[k < t - 13]; g = np.isfinite(out[:50, q]) & np.isfinite(Y[:50, q]); c = logistic(out[:50, q][g][:, None], Y[:50, q][g], 0.); z[:, t:t + 26] = c[0] * out[:, t:t + 26] + c[1]
    out = z; return "PLASTIC", None, r_, YR >= CUTS[0], np.where(FULL[:, YR >= CUTS[0]], out[:, YR >= CUTS[0]], np.nan), plastic.info, time.time() - t0
if __name__ == "__main__":
    print(STAGE, "weeks", len(WK), "cases", {c: len(cases(c)[0]) for c in CUTS}, "share of collapses", {c: round(float(Y[cases(c)].mean()), 3) for c in CUTS}, flush=True)
    J = [(k, c, r) for k in ("EVOLUTION", "GRAPH", "MEMORY", "GROWING", "REWIRING", "RESERVOIR", "SIMULATED WORLDS", "WORST DECADE", "DENSE") for c in CUTS for r in range(RUNS)] + [(k, c, 0) for k in ("SWING", "LOGIT") for c in CUTS]; te = YR >= CUTS[0]; F = {}; I = {}; T = {}
    with ProcessPoolExecutor(12) as ex:
        L = [ex.submit(life, r) for r in range(RUNS)]; Q = [ex.submit(job, a) for a in J]
        for q in [*L, *Q]: k, c, r, w, o, info, sec = q.result(); f = F.setdefault((k, r), np.full((55, len(WK)), np.nan, "float32")); f[:, w] = o; I[f"{k}|{c}|{r}"] = info; T[k] = T.get(k, 0) + sec
    pd.to_pickle(dict(F=F, info=I, weeks=WK, seconds=T), HERE / f"forecasts12-{STAGE}.pkl"); json.dump(I, open(HERE / f"info12-{STAGE}.json", "w")); print("seconds", {k: round(v) for k, v in T.items()})
