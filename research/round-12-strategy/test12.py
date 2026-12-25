"""Round 12, test years 1990 to October 2026, looked at once: detection, protection, the World with 100,000 USD, single collapses. The candidate comes from the validation. usage: test12.py [val]"""
import sys; STG = sys.argv[1] if len(sys.argv) > 1 else "test"; sys.argv = [sys.argv[0], STG]
from val12 import *
from data12 import load
HI = {"val": "1990-01-01", "test": "2100-01-01"}[STG]; COST = .0005; pval = lambda s, o: float((1 + (s >= o - 1e-12).sum()) / (len(s) + 1))
def holm(p): o = np.argsort(p); a = np.empty(len(p)); m = 0.; [(m := max(m, min(1., (len(p) - i) * p[j])), a.__setitem__(j, m)) for i, j in enumerate(o)]; return a
def share(ratio, band=.2):
    """target share min(1, ratio); moves only if the target is at least `band` away"""
    q = np.empty(len(ratio)); cur = None
    for t, x in enumerate(np.minimum(1, ratio)):
        if cur is None: cur = 1. if not np.isfinite(x) else x
        elif np.isfinite(x) and abs(x - cur) >= band - 1e-9: cur = x
        q[t] = cur
    return q
def growth(W, R_, bill, act, cost):
    """daily log growth; W[t] is held from close t to close t+1; costs when the target share changes"""
    ch = np.abs(np.diff(W, axis=0, prepend=W[:1])); ch[1:] *= act[:-1]; return np.where(act, np.log1p(W * np.expm1(R_) + (1 - W) * np.expm1(bill)[:, None]) - ch * cost, 0.)
def score(G): c = np.vstack([np.zeros((1, G.shape[1])), np.cumsum(G, 0)]); return (c - np.maximum.accumulate(c, 0)).min(0), c[-1]
def moved(a):
    """positions of all series moved together in a circle, each within its own days"""
    W, act, o, lo = a; first, L_ = act.argmax(0), act.sum(0); pos = np.clip(np.arange(len(W))[:, None] - first, 0, L_ - 1); return np.where(act, W[first + (pos - lo - o % np.maximum(1, L_ - 2 * lo)) % L_, np.arange(W.shape[1])[None]], 1.)
def many(a): W, act, R_, bill, lo, offs = a; return [[x.mean() for x in score(growth(moved((W, act, o, lo)), R_, bill, act, COST))] for o in offs]
def protect(ex, W, R_, bill, act, name, lo=63, step=5):
    W = np.where(act, W, 1.); f, g = score(growth(W, R_, bill, act, COST)); mean = np.where(act, W, 0).sum(0) / act.sum(0); fc, gc = score(growth(np.where(act, mean[None], 1.), R_, bill, act, 0.)); f1, g1 = score(growth(np.ones_like(W), R_, bill, act, 0.)); offs = np.arange(0, act.sum(0).max() - 2 * lo, step); S = np.array([x for z in ex.map(many, [(W, act, R_, bill, lo, q) for q in np.array_split(offs, 44)]) for x in z]); e = lambda x: float(np.expm1(np.mean(x)))
    o = dict(series=W.shape[1], share=float(mean.mean()), fall=e(f), fall_held=e(f1), fall_constant=e(fc), fall_other_times=e(S[:, 0]), p_fall=pval(S[:, 0], f.mean()), growth=float(g.mean()), growth_held=float(g1.mean()), growth_constant=float(gc.mean()), growth_other_times=float(S[:, 1].mean()), p_growth=pval(S[:, 1], g.mean()), smaller_fall_than_constant=float((f > fc + 1e-9).mean()), more_than_constant=float((g > gc).mean()), more_than_held=float((g > g1).mean()), changes=float(((np.abs(np.diff(W, axis=0)) > 1e-9) & act[:-1] & act[1:]).sum(0).mean()))
    print(f"{name:17s} share {o['share']:.2f} | fall {o['fall']:.1%} (held {o['fall_held']:.1%}, constant {o['fall_constant']:.1%}, other times {o['fall_other_times']:.1%}) p {o['p_fall']:.4f} | log growth {o['growth']:.2f} (held {o['growth_held']:.2f}, constant {o['growth_constant']:.2f}, other {o['growth_other_times']:.2f}) p {o['p_growth']:.4f} | smaller fall {o['smaller_fall_than_constant']:.0%}, more {o['more_than_constant']:.0%}", flush=True); return o
def detect(A, y, block, names, reps=2000):
    """AUC per model; resampling whole calendar years; the first name is the opponent"""
    B = 4000; q = np.column_stack([pd.qcut(pd.Series(a), B, labels=False, duplicates="drop").values for a in A.T]); bl, bi = np.unique(block, return_inverse=True); K_, m = len(bl), A.shape[1]; P_, N_ = np.zeros((m, K_, B)), np.zeros((m, K_, B))
    for j in range(m): np.add.at(P_[j], (bi, q[:, j]), y); np.add.at(N_[j], (bi, q[:, j]), 1 - y)
    def au(w): a, b = np.einsum("k,mkb->mb", w, P_), np.einsum("k,mkb->mb", w, N_); return (a * (np.cumsum(b, 1) - b / 2)).sum(1) / (a.sum(1) * b.sum(1))
    rng = np.random.default_rng(12); S = np.array([au(np.bincount(rng.integers(0, K_, K_), minlength=K_).astype(float)) for _ in range(reps)]); own = np.array([auc(a, y) for a in A.T]); o = {k: dict(auc=float(own[j]), low=float(np.quantile(S[:, j], .025)), high=float(np.quantile(S[:, j], .975)), p_chance=float((1 + (S[:, j] <= .5).sum()) / (reps + 1))) for j, k in enumerate(names)}
    for j, k in enumerate(names[1:], 1): d = S[:, j] - S[:, 0]; o[k] |= dict(gain_over_swing=float(own[j] - own[0]), p_gain=float((1 + (d <= 0).sum()) / (reps + 1)), gain_low=float(np.quantile(d, .025)), gain_high=float(np.quantile(d, .975)))
    return o
def money():
    """log prices of the 54 series on the US calendar (a day on which only the region traded is not lost)"""
    ind, mk, rf, reg = load(); S = {"Market": mk, **{c: ind[c] for c in ind}, **reg}; assert list(S) == NAMES; L = np.full((len(DAYS), 55), np.nan)
    for j, k in enumerate(NAMES): s = S[k].dropna().cumsum(); L[:, j] = s.reindex(s.index.union(DAYS)).ffill().reindex(DAYS).values
    return L, np.nan_to_num(rf.values)
if __name__ == "__main__":
    D = pd.read_pickle(HERE / f"forecasts12-{STG}.pkl"); F = D["F"]; CAND = json.load(open(HERE / "val12.json"))["candidate"]; Z_ = {"SWING": F["SWING", 0], "LOGIT": F["LOGIT", 0], **{k: np.nanmean([F[k, r] for r in range(RUNS)], 0) for k in NETS}, "COMMITTEE": committee(F, NETS)}; MODELS = list(Z_); te = YR >= CUTS[0]; USUAL = np.full(len(WK), np.nan)
    for c in CUTS: USUAL[(YR >= c) & (YR < c + 5)] = Y[cases(c)].mean()
    pick = np.arange(1, 55) if STG == "test" else np.arange(0, 50); ok = np.isfinite(Y) & FULL & (te & (KD < HI))[None] & np.isin(np.arange(55), pick)[:, None]; s, w = np.nonzero(ok); y = Y[ok]; A = np.column_stack([Z_[k][ok] for k in MODELS]); assert np.isfinite(A).all()
    order = ["SWING", CAND, *[k for k in MODELS if k not in ("SWING", CAND)]]; ix = [MODELS.index(k) for k in order]; det = detect(A[:, ix], y, YR[w], order); out = dict(candidate=CAND, cases=len(y), collapses=float(y.mean()), usual={str(c): float(Y[cases(c)].mean()) for c in CUTS}, detection=det); b0 = bits(A[:, 0], y); print("cases", len(y), "collapses", y.mean().round(3), "CANDIDATE", CAND)
    for k in order: v = det[k]; v["gain_bits"] = b0 - bits(Z_[k][ok], y); v["regions"] = {NAMES[j]: auc(Z_[k][j][ok[j]], Y[j][ok[j]]) for j in (50, 51, 52, 53, 54, 0) if ok[j].any()}; v["runs"] = [auc(F[k, r][ok], y) for r in range(RUNS)] if k in NETS else []; print(f"{k:17s} AUC {v['auc']:.3f} [{v['low']:.3f}, {v['high']:.3f}] gain {v.get('gain_over_swing', 0):+.3f} p {v.get('p_gain', 1):.4f} | bits {v['gain_bits']:+.4f} | " + " ".join(f"{a} {b:.3f}" for a, b in v["regions"].items()))
    df = pd.DataFrame(np.c_[w, A, y], columns=["w", *MODELS, "y"]); day = df.groupby("w").mean(); out["across_weeks_correlation"] = {k: float(day[k].corr(day.y)) for k in MODELS}; out["within_weeks"] = {k: float(np.mean([auc(g[k].values, g.y.values) for _, g in df.groupby("w") if .05 < g.y.mean() < .95])) for k in ("SWING", "LOGIT", CAND, "COMMITTEE")}; print("across weeks", {k: round(v, 3) for k, v in out["across_weeks_correlation"].items()}, "within weeks", out["within_weeks"])
    q = expit(A[:, MODELS.index(CAND)]); out["calibration"] = pd.DataFrame(dict(q=q, y=y, b=pd.qcut(q, 10, labels=False, duplicates="drop"))).groupby("b")[["q", "y"]].mean().values.tolist()
    # protection
    L, bill = money(); n = len(DAYS); last = n if STG == "test" else int(np.searchsorted(DAYS, pd.Timestamp(HI))); i0 = int(WK[te][0]); T = np.arange(i0 + 1, last - 1); R_ = L[T + 1][:, pick] - L[T][:, pick]; bl = bill[T + 1]; Q = {}
    for k in MODELS:
        q = np.full((n, len(pick)), np.nan)
        for a, j in enumerate(pick): x = USUAL / expit(Z_[k][j]); i = np.flatnonzero(te & np.isfinite(Z_[k][j])); q[WK[i], a] = share(x[i])
        Q[k] = pd.DataFrame(q).ffill().values
    act = np.isfinite(Q["SWING"][T - 1]) & np.isfinite(R_); assert all((np.diff(act.astype(int), axis=0) >= 0).all(0)); R_ = np.nan_to_num(R_); out["days"] = [str(DAYS[T[0]].date()), str(DAYS[T[-1] + 1].date())]
    with ProcessPoolExecutor(12) as ex:
        out["protection"] = {k: protect(ex, Q[k][T - 1], R_, bl, act, k) for k in MODELS}
        a = 49 if STG == "test" else 0; g = act[:, a:a + 1].argmax(); sl = slice(g, None); print("ALONE:", NAMES[pick[a]], DAYS[T[g]].date()); out["alone"] = {k: protect(ex, Q[k][T - 1][sl, a:a + 1], R_[sl, a:a + 1], bl[sl], act[sl, a:a + 1], k) for k in MODELS}
    for k, v in out["alone"].items(): v |= {x: float(1e5 * np.exp(v[y_])) for x, y_ in (("end", "growth"), ("end_held", "growth_held"), ("end_constant", "growth_constant"))}
    out["alone_name"] = NAMES[pick[a]]; out["alone_from"] = str(DAYS[T[g]].date()); p1, p2 = det[CAND]["p_gain"], out["protection"][CAND]["p_fall"]; h = holm(np.array([p1, p2])); pr = out["protection"][CAND]; out["primary"] = dict(detection_p=p1, protection_p=p2, holm=h.tolist(), growth_not_lower=bool(pr["growth"] >= pr["growth_constant"]), detection=bool(h[0] < .05), protection=bool(h[1] < .05 and pr["growth"] >= pr["growth_constant"])); print("PRIMARY", out["primary"])
    # single collapses of the World
    if STG == "test":
        EV = {"1998": ("1998-07-01", "1998-10-31"), "2000 to 2002": ("2000-01-01", "2002-12-31"), "2008": ("2007-07-01", "2009-06-30"), "2011": ("2011-04-01", "2011-12-31"), "2020": ("2020-01-15", "2020-05-31"), "2022": ("2021-11-01", "2022-12-31")}; lw = L[:, 50]; out["events"] = {}
        for e, (a, b) in EV.items():
            k = np.flatnonzero((DAYS >= a) & (DAYS <= b)); hi = k[lw[k].argmax()]; lo = k[k > hi][lw[k[k > hi]].argmin()]; m10 = next(t for t in range(hi, lo + 1) if lw[t] <= lw[hi] + np.log(.9)); o = dict(high=str(DAYS[hi].date()), low=str(DAYS[lo].date()), depth=float(np.expm1(lw[lo] - lw[hi])), minus10=str(DAYS[m10].date())); at = lambda k_, t: float(expit(Z_[k_][50][(i := np.flatnonzero(WK <= t)[-1])]) / USUAL[i])
            o["models"] = {k_: dict(at_high=at(k_, hi), four_weeks_before=at(k_, hi - 20), at_minus10=at(k_, m10), highest=max(at(k_, t) for t in range(hi, lo, 5)), share_high=float(Q[k_][hi - 1, 49]), share_mean=float(Q[k_][hi - 1:lo - 1, 49].mean()), loss=float(np.expm1(growth(Q[k_][hi - 1:lo - 1, 49:50], (lw[hi + 1:lo + 1] - lw[hi:lo])[:, None], bill[hi + 1:lo + 1], np.ones((lo - hi, 1), bool), COST).sum()))) for k_ in MODELS}; out["events"][e] = o; print(e, o["high"], o["low"], f"{o['depth']:.0%}", {k_: (round(o["models"][k_]["at_high"], 2), round(o["models"][k_]["share_mean"], 2), f"{o['models'][k_]['loss']:.0%}") for k_ in ("SWING", "LOGIT", CAND, "COMMITTEE")})
    pd.to_pickle(dict(Q=Q, T=T, L=L, bill=bill, act=act, pick=pick, usual=USUAL, Z=Z_), HERE / f"test12-{STG}.pkl"); json.dump(out, open(HERE / f"test12-{STG}.json", "w"), indent=1)
