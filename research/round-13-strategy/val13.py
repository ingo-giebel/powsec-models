"""Round 13, validation 1960 to 1989 on the 50 US series: which JOINT network becomes the candidate? Uses no week whose outcome window ends in 1990 or later."""
from run13 import *
MODELS = ["SWING", *[f"LOGIT {g}" for g in IDX], *[f"{k} {g}" for g in IDX for k in NETS12], *[f"COMMITTEE {g}" for g in IDX]]
def combine(F):
    """mean of the log odds over the three runs; committee: mean over the seven networks (as val12.py)"""
    S = {"SWING": F["SWING", "PRICE", 0].astype(float)} | {f"LOGIT {g}": F["LOGIT", g, 0].astype(float) for g in IDX} | {f"{k} {g}": np.mean([F[k, g, r].astype(float) for r in range(RUNS)], 0) for g in IDX for k in NETS12}; return S | {f"COMMITTEE {g}": np.mean([S[f"{k} {g}"] for k in NETS12], 0) for g in IDX}
bits = lambda z, y: float((np.logaddexp(0, z) - y * z).mean() / np.log(2))
def auc(a, y): u, i = np.unique(a, return_inverse=True); p, n = np.bincount(i, y), np.bincount(i, 1 - y); return float((p * (np.cumsum(n) - n / 2)).sum() / (p.sum() * n.sum()))
if __name__ == "__main__":
    S = combine(pd.read_pickle(HERE / "forecasts13.pkl")["F"]); ok = np.isfinite(Y) & FULL["JOINT"] & ((YR >= 1960) & (KD < "1990-01-01"))[None] & TR[:, None]; y = Y[ok].astype(float); base = bits(S["SWING"][ok], y); O = {}
    for k in MODELS: z = S[k][ok]; assert np.isfinite(z).all(), k; O[k] = dict(gain_bits=base - bits(z, y), auc=auc(z, y), decades={str(d): bits(S["SWING"][q], Y[q]) - bits(S[k][q], Y[q]) for d in (196, 197, 198) for q in [ok & (YR // 10 == d)]})
    best = lambda g: max(NETS12, key=lambda k: O[f"{k} {g}"]["gain_bits"]); c = {g: best(g) for g in IDX}; print("cases", len(y), "collapses", round(float(y.mean()), 3), "SWING bits", round(base, 4))
    for k in sorted(MODELS, key=lambda k: -O[k]["gain_bits"]): print(f"{k:18s} gain {O[k]['gain_bits']:+.4f} bits | AUC {O[k]['auc']:.3f} | decades {({a: round(b, 3) for a, b in O[k]['decades'].items()})}")
    print("CANDIDATE", c["JOINT"], "JOINT | best per group", c); json.dump(dict(cases=len(y), collapses=float(y.mean()), swing_bits=base, candidate=c["JOINT"], best=c, models=O), open(HERE / "val13.json", "w"), indent=1)
