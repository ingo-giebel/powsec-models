"""Validation 1960 to 1989: which network becomes the candidate? Logarithmic score in bits per case against SWING, and AUC; on the 50 US series."""
import sys; sys.argv = [sys.argv[0], *(sys.argv[1:] or ["val"])]
from run12 import *
def committee(F, kinds): return np.nanmean([np.nanmean([F[k, r] for r in range(RUNS)], 0) for k in kinds], 0)
def auc(a, y): u, i = np.unique(a, return_inverse=True); p, n = np.bincount(i, y), np.bincount(i, 1 - y); return float((p * (np.cumsum(n) - n / 2)).sum() / (p.sum() * n.sum()))
bits = lambda z, y: float((np.logaddexp(0, z) - y * z).mean() / np.log(2))
if __name__ == "__main__":
    D = pd.read_pickle(HERE / "forecasts12-val.pkl"); F = D["F"]; te = (YR >= 1960) & (KD < "1990-01-01"); ok = np.isfinite(Y) & FULL & te[None] & TR[:, None]; y = Y[ok]; S = {"SWING": F["SWING", 0], "LOGIT": F["LOGIT", 0], **{k: np.nanmean([F[k, r] for r in range(RUNS)], 0) for k in NETS}, "COMMITTEE": committee(F, NETS)}; base = bits(S["SWING"][ok], y); out = {}; m = ok & (np.arange(55) == 0)[:, None]
    print("cases", ok.sum(), "collapses", y.mean().round(3), "market", Y[m].mean().round(3), "SWING bits", round(base, 4), "entropy", round(float(-(y.mean() * np.log2(y.mean()) + (1 - y.mean()) * np.log2(1 - y.mean()))), 4))
    for k, z in S.items():
        assert np.isfinite(z[ok]).all(), k; runs = [base - bits(F[k, r][ok], y) for r in range(RUNS)] if k in NETS else []; o = out[k] = dict(gain_bits=base - bits(z[ok], y), auc=auc(z[ok], y), auc_market=auc(z[m], Y[m]), auc_time=float(np.nanmean([auc(z[j][ok[j]], Y[j][ok[j]]) for j in range(50) if 0 < Y[j][ok[j]].mean() < 1])), runs=runs, decades={str(d): base_ - b_ for d in (196, 197, 198) for q in [ok & (YR // 10 == d)] for base_, b_ in [(bits(S["SWING"][q], Y[q]), bits(z[q], Y[q]))]}); print(f"{k:16s} gain {o['gain_bits']:+.4f} bits | AUC {o['auc']:.3f} market {o['auc_market']:.3f} over time {o['auc_time']:.3f} | runs {[round(x, 4) for x in runs]} | decades {({a: round(b, 3) for a, b in o['decades'].items()})}")
    c = max(NETS, key=lambda k: out[k]["gain_bits"]); print("CANDIDATE", c); json.dump(dict(cases=int(ok.sum()), collapses=float(y.mean()), swing_bits=base, models=out, candidate=c, seconds=D["seconds"]), open(HERE / "val12.json", "w"), indent=1)
