"""Round 9, part A: value of the calls in doublings, weighted timing score, share of perfect foresight, rare falls."""
import sys; from pathlib import Path
HERE = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(HERE.parent / "round8/code")]
from lib8 import *
HERE = Path(__file__).resolve().parents[1]
LB, LM, LT = (np.log(p[a].values) for a in e.A); CAL = p.index; T0 = np.arange(i0, i1)                      # a position held from the close of t: t = i0 .. i1-1
def ahead(days, first):
    """row of the last close within `days` calendar days after the close of row `first`; -1 if not over"""
    to = CAL[first] + pd.Timedelta(days=days); j = CAL.searchsorted(to, side="right") - 1; return np.where(to <= CAL[-1], j, -1)
J30 = ahead(30, T0); OK = J30 >= 0; GAP = np.where(OK, (LB[J30] - LB[T0]) - (LM[J30] - LM[T0]), np.nan)
CE = np.log1p(np.array([-.3, -.2, -.1, 0, .1, .2, .3])); a_, b_ = CAL.searchsorted(pd.Timestamp("2012-01-01")), CAL.searchsorted(pd.Timestamp("2019-12-31")); past = np.arange(a_, b_); jp = ahead(30, past); ok_ = CAL[past] + pd.Timedelta(days=30) <= pd.Timestamp("2019-12-31"); past, jp = past[ok_], jp[ok_]
CLS = lambda g: np.digitize(g, CE); FREQ = np.bincount(CLS((LB[jp] - LB[past]) - (LM[jp] - LM[past])), minlength=8) / len(past); BITS = -np.log2(FREQ)
def timing(inn, w, g):
    up, dn = g > 0, g < 0; return (w * inn)[..., up].sum(-1) / w[up].sum() - (w * inn)[..., dn].sum(-1) / w[dn].sum()
def circle(x, lo=21): T = len(x); off = np.arange(lo, T - lo + 1); return x[(np.arange(T)[None] - off[:, None]) % T]
def pval(sim, real): return float((1 + (sim >= real - 1e-12).sum()) / (1 + len(sim)))
def growth(q):
    """log2 growth per holding day after costs"""
    return np.diff(np.log2(e.wealth(q, R)))
def chimps(changes, rng, B=10000):
    m = i1 - i0; out = np.empty(B)
    for b in range(B):
        ch = rng.random(m) < changes / m; ch[0] = True; k = np.flatnonzero(ch); a = np.empty(len(k), int); a[0] = rng.integers(3); s = rng.integers(1, 3, len(k)); a = (a[0] + np.r_[0, np.cumsum(s[1:])]) % 3; out[b] = money(np.repeat(a, np.diff(np.r_[k, m])))
    return out
jx = np.where(ahead(30, np.arange(n)) >= 0, ahead(30, np.arange(n)), n - 1); TR = p[["BTC", "MSCI"]].values; TR = TR[jx] / TR - 1; PERFECT = pos(np.r_[TR[1:], TR[-1:]]); WP = money(PERFECT)          # the rule, knowing on day t the returns from the close of the trade (t+1) on
def falls(q):
    out = {}
    for d, x in ((7, .2), (7, .3), (30, .2), (30, .3), (30, .4)):
        j = ahead(d, T0); ok = j >= 0; low = np.array([LB[t + 1:e_ + 1].min() if e_ > t else np.inf for t, e_ in zip(T0, j)]); f = ok & (low - LB[T0] <= np.log(1 - x)); o = q != 0; H, F = o[f].mean(), o[ok & ~f].mean(); S = circle(o[ok].astype(float)); g = f[ok]; dif = S[:, g].mean(1) - S[:, ~g].mean(1); k = np.flatnonzero(f); ep = 1 + int((np.diff(k) > max(5, d * 5 // 7)).sum()) if len(k) else 0
        if 0 < H < 1 and 0 < F < 1: sedi = (np.log(F) - np.log(H) - np.log(1 - F) + np.log(1 - H)) / (np.log(F) + np.log(H) + np.log(1 - F) + np.log(1 - H))
        else: sedi = None
        out[f"{int(100 * x)}% in {d} days"] = dict(days=int(f.sum()), episodes=ep, out=float(H), false_alarm=float(F), sedi=None if sedi is None else float(sedi), p=pval(dif, H - F))
    return out
def value(q, w=None, seed=0, B=10000):
    """q: positions 0/1/2 for i0..i1-1. w: wealth if the strategy holds shares of assets"""
    W = money(q); sh = np.log2(r.shifts(q, R)); ch = int((np.diff(q) != 0).sum()); c = np.log2(chimps(max(ch, 1), np.random.default_rng(1000 + seed), B)); inn = (q == 0).astype(float)[OK]; g = GAP[OK]; wt = BITS[CLS(g)]; S = circle(inn); st = e.stats(e.wealth(q, R), q); years = (i1 - i0) / 252
    o = dict(final=float(W), doublings_vs_bitcoin=float(np.log2(W / HOLD)), doublings_vs_itself=float(np.log2(W) - sh.mean()), bits_per_year=float((np.log2(W) - sh.mean()) / years), p_itself=pval(sh, np.log2(W)), doublings_vs_chimp=float(np.log2(W) - np.median(c)), beats_chimps=float((c < np.log2(W)).mean()), p_chimp=pval(c, np.log2(W)), changes=ch, fall=float(st["maxfall"]), share=st["share"])
    for n_, x in (("score", wt), ("plain_score", np.ones_like(wt))): z = timing(inn, x, g); s = timing(S, x, g); o[n_] = float(z); o["p_" + n_] = pval(s, z)
    o["weighted_hits"] = float((wt * np.where(g > 0, inn, 1 - inn)).sum() / wt.sum()); o["perfect"] = float(np.log(W / HOLD) / np.log(WP / HOLD)); o["falls"] = falls(q); return o
if __name__ == "__main__":
    print("classes of 30 days, Bitcoin minus shares: usual frequency 2012 to 2019", FREQ.round(3), "bits", BITS.round(2), "| days since 2020", np.bincount(CLS(GAP[OK]), minlength=8)); print("perfect foresight of the same rule", f"{WP:.3g}")
