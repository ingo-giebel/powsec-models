"""Round 13: the seven networks of Round 12 with prices (PRICE), macro inputs (MACRO) and both (JOINT), refitted every five years with the outcomes known by then. Writes forecasts only; calculates no score. Follows run12.py."""
import time; from nets13 import *; import nets13 as nn
from concurrent.futures import ProcessPoolExecutor, as_completed
CUTS, RUNS = range(1960, 2030, 5), 3; NETS12 = ["DENSE", "MEMORY", "RESERVOIR", "REWIRING", "GROWING", "EVOLUTION", "PLASTIC"]; SWX = [0, 7, 8]
IDX = {"PRICE": list(range(27)), "MACRO": [0, 7, 8, *range(27, 41)], "JOINT": list(range(41))}; ADD = {"PRICE": 0, "JOINT": 100000, "MACRO": 200000}
Z = np.load(HERE / "weeks13.npz"); NAMES, GROUPS = list(Z["names"]), Z["groups"]; DAYS = pd.DatetimeIndex(Z["days"]); WK = Z["wk"]; X, Y = Z["X"], Z["Y"]; NS = len(X); YR = DAYS[WK].year.values; TR = np.arange(NS) < 50; FULL = {k: np.isfinite(X[..., i]).all(-1) for k, i in IDX.items()}; KD = DAYS[np.minimum(WK + H, len(DAYS) - 1)]
def cases(cut, reg):
    """series, weeks of all training cases with outcomes known before January 1 of `cut`"""
    return np.nonzero(FULL[reg] & np.isfinite(Y) & (KD < f"{cut}-01-01")[None] & TR[:, None])
def scale(cut, reg): s, w = cases(cut, reg); A = X[..., IDX[reg]][s, w]; return A.mean(0), A.std(0) + 1e-6
def job(a):
    kind, reg, cut, r_ = a; t0 = time.time(); nn.set_inputs(len(IDX[reg])); seed = SEED + 1000 * r_ + cut * 7 + 31 * NETS12.index(kind) + ADD[reg] if kind in NETS12 else 0; s, w = cases(cut, reg); mu, sd = scale(cut, reg); Xs = np.clip((X[..., IDX[reg]] - mu) / sd, -5, 5); A, y, dec = Xs[s, w], Y[s, w], YR[w] // 10; SPLIT["clock"] = (np.arange(len(YR)), YR.astype(float)); split(YR[w], w, r_); te = (YR >= cut) & (YR < cut + 5); out = np.full((NS, int(te.sum())), np.nan, "float32"); ok = FULL[reg][:, te]; info = {}
    fill = lambda f: out.__setitem__(ok, f(Xs[:, te][ok]))
    if kind == "SWING": b = logistic(A[:, SWX], y); fill(lambda x: x[:, SWX] @ b[:-1] + b[-1])
    elif kind == "LOGIT": b = logistic(A, y); fill(lambda x: x @ b[:-1] + b[-1]); info = dict(weights=b.tolist())
    elif kind == "DENSE": fill(predict(dense(A, y, dec, seed))); info = dense.info
    elif kind == "REWIRING": fill(predict(rewiring(A, y, dec, seed))); info = {k: v for k, v in rewiring.info.items() if k not in ("before", "after")}
    elif kind == "GROWING": fill(growing_predict(growing(A, y, dec, seed))); info = growing.info
    elif kind == "MEMORY":
        Xz = np.nan_to_num(Xs); look = lambda s_, w_: Xz[s_[:, None], np.maximum(0, w_[:, None] + np.arange(-WEEKS + 1, 1))]; f = memory_predict(memory(lambda j: look(s[j], w[j]), len(s), y, dec, seed)); q, k = np.nonzero(ok); k0 = np.flatnonzero(te)[0]; out[ok] = np.concatenate([f(look(q[i:i + 4000], k[i:i + 4000] + k0)) for i in range(0, len(q), 4000)])
    elif kind == "RESERVOIR": R_ = Reservoir(seed); St = R_.states(np.nan_to_num(Xs[:, YR < cut + 5])); m, v = St[s, w].mean(0), St[s, w].std(0) + 1e-6; b = logistic(np.c_[A, (St[s, w] - m) / v][::2], y[::2], .02); k = np.flatnonzero(te); out[ok] = (np.concatenate([Xs[:, k], (St[:, k] - m) / v], -1) @ b[:-1] + b[-1])[ok]
    elif kind == "EVOLUTION":
        L = YR < cut; yy = np.full((50, int(L.sum())), np.nan, "float32"); k = w < L.sum(); yy[s[k], w[k]] = y[k]; P = evolution(Xs[:50, L], yy, YR[L] // 10, seed); z = evolution_predict(P)(Xs[:, YR < cut + 5]); out[ok] = z[:, te[:z.shape[1]]][ok]; info = evolution.info
    return kind, reg, cut, r_, te, out, info, time.time() - t0
def life(a):
    """PLASTIC: one run through all weeks; scaling from the cases known in 1960, fixed for life; every 26 weeks a logistic regression on its own past forecasts"""
    reg, r_ = a; t0 = time.time(); nn.set_inputs(len(IDX[reg])); mu, sd = scale(1960, reg); Xs = np.clip((X[..., IDX[reg]] - mu) / sd, -5, 5); full = FULL[reg]; out = plastic(np.where(full[..., None], Xs, np.nan), Y, 13, int(np.flatnonzero(YR >= 1935)[0]), SEED + 77 * r_ + ADD[reg], TR); k = np.flatnonzero(YR >= 1935); z = np.full_like(out, np.nan)
    for a_, b_ in ((1960, 1990), (1990, 2030)):          # two stages as in Round 12
        i0, i1 = np.flatnonzero(YR >= a_)[0], np.flatnonzero(YR < b_)[-1] + 1
        for t in range(i0, i1, 26): q = k[k < t - 13]; g = np.isfinite(out[:50, q]) & np.isfinite(Y[:50, q]); c = logistic(out[:50, q][g][:, None], Y[:50, q][g], 0.); e = min(t + 26, i1); z[:, t:e] = c[0] * out[:, t:e] + c[1]
    te = YR >= 1960; return "PLASTIC", reg, None, r_, te, np.where(full, z, np.nan)[:, te], plastic.info, time.time() - t0
if __name__ == "__main__":
    t0 = time.time(); J = [(k, g, c, r) for k in ("EVOLUTION", "MEMORY", "REWIRING", "RESERVOIR", "DENSE", "GROWING") for g in ("JOINT", "MACRO", "PRICE") for c in reversed(CUTS) for r in range(RUNS)] + [("SWING", "PRICE", c, 0) for c in CUTS] + [("LOGIT", g, c, 0) for g in IDX for c in CUTS]; F, I, T = {}, {}, {}; n = len(J) + 9; print("jobs", n, "series", NS, "weeks", len(WK), flush=True)
    with ProcessPoolExecutor(12) as ex:
        for i, q in enumerate(as_completed([*[ex.submit(life, (g, r)) for g in ("JOINT", "MACRO", "PRICE") for r in range(RUNS)], *[ex.submit(job, a) for a in J]]), 1):
            k, g, c, r, w, o, info, sec = q.result(); f = F.setdefault((k, g, r), np.full((NS, len(WK)), np.nan, "float32")); f[:, w] = o; I[f"{k}|{g}|{c}|{r}"] = info; T[k] = T.get(k, 0) + sec
            if i % 50 == 0 or i == n: print(f"{i}/{n} {time.time() - t0:.0f} s", flush=True)
    pd.to_pickle(dict(F=F, info=I, weeks=WK, seconds=T), HERE / "forecasts13.pkl"); print("core seconds", {k: round(v) for k, v in T.items()})
    # control: PRICE must give the forecasts of Round 12
    A = pd.read_pickle(HERE.parent / "round12/forecasts12-val.pkl"); B = pd.read_pickle(HERE.parent / "round12/forecasts12-test.pkl"); ctl = {}
    for k in ["SWING", "LOGIT", *NETS12]:
        for r in range(RUNS if k in NETS12 else 1):
            new = F[k, "PRICE", r][:55]
            for nm, D_, lo, hi in (("1960-1989", A, 1960, 1990), ("1990-2026", B, 1990, 2030)):
                old = D_["F"][k, r]; m = (YR[:len(D_["weeks"])] >= lo) & (YR[:len(D_["weeks"])] < hi); a, b = new[:, :len(D_["weeks"])][:, m], old[:, m]; assert (np.isfinite(a) == np.isfinite(b)).all(), (k, r, nm); ctl[f"{k}|{r}|{nm}"] = float(np.nanmax(np.abs(a - b)))
    json.dump(ctl, open(HERE / "control13.json", "w"), indent=1); worst = {}
    for q, v in ctl.items(): worst[q.split("|")[0]] = max(worst.get(q.split("|")[0], 0), v)
    print("CONTROL largest difference to the log odds of Round 12:", {k: float(f"{v:.2g}") for k, v in worst.items()}, flush=True)
