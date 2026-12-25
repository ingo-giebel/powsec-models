"""Round 12, for the textbook: one hundred years of falls of the US market (with dividends), and of the World since 1990. Only a description."""
from data12 import *
def falls(l, depth):
    """falls of at least `depth` below the last high until the old high is reached again: (high, low, back, depth, days to the low, days back)"""
    out, hi, lo, on = [], 0, 0, False; v = l.values; d = l.index
    for t in range(len(v)):
        if v[t] >= v[hi]:
            if on: out.append((hi, lo, t))
            hi = lo = t; on = False
        elif v[t] < v[lo] or lo == hi: lo = t; on = on or v[lo] - v[hi] <= np.log(1 - depth)
    if on: out.append((hi, lo, None))
    return [dict(high=str(d[a].date()), low=str(d[b].date()), back=str(d[c].date()) if c else None, depth=float(np.expm1(v[b] - v[a])), months_down=round((d[b] - d[a]).days / 30.44, 1), months_back=round((d[c] - d[b]).days / 30.44, 1) if c else None) for a, b, c in out]
ind, mk, rf, reg = load(); out = {}; m = mk.cumsum(); w = reg["World"].cumsum()
for nm, s in (("US", m), ("World", w)):
    out[nm] = {str(int(100 * x)): falls(s, x) for x in (.1, .2, .3)}; y = (s.index[-1] - s.index[0]).days / 365.25; print(nm, "years", round(y, 1), {k: len(v) for k, v in out[nm].items()})
    for f in out[nm]["20"]: print("  ", f)
r = mk; out["days"] = dict(n=len(r), up=float((r > 0).mean()), worst=[(str(d.date()), float(np.expm1(x))) for d, x in r.nsmallest(5).items()], best=[(str(d.date()), float(np.expm1(x))) for d, x in r.nlargest(5).items()]); a = r.rolling(200).sum(); ma = m > m.rolling(200).mean(); b10, w10 = r.nlargest(20).index, r.nsmallest(20).index
out["days"] |= dict(best20_below_average=float((~ma.shift(1).fillna(True).astype(bool))[b10].mean()), worst20_below_average=float((~ma.shift(1).fillna(True).astype(bool))[w10].mean()), kurtosis=float(r.kurtosis()), four_sigma=int((r.abs() > 4 * r.std()).sum()), four_sigma_normal=float(len(r) * 6.334e-5), clustering=float(r.abs().rolling(21).mean().shift(21).corr(r.abs().rolling(21).mean())), return_memory=float(r.rolling(21).sum().shift(21).corr(r.rolling(21).sum())))
yr = r.groupby(r.index.year).sum(); out["years"] = dict(negative=int((yr < 0).sum()), n=len(yr)); out["growth"] = dict(us=float(np.expm1(r.sum() / (len(r) / 252))), bills=float(np.expm1(rf.sum() / (len(rf) / 252)))); y = outcome(mk); q = pd.Series(y, mk.index); out["collapse_share_by_decade"] = {str(k): float(v) for k, v in q.groupby(q.index.year // 10 * 10).mean().items()}
q5 = pd.qcut(pd.Series(own(mk)[:, 0], mk.index), 5, labels=False); out["next_month_swing_by_quintile"] = [float(x) for x in (r.rolling(21).std().shift(-21) * 252 ** .5).groupby(q5).mean()]; out["next_quarter_return_by_quintile"] = [float(x) for x in r.rolling(63).sum().shift(-63).groupby(q5).mean()]; out["collapse_by_quintile"] = [float(x) for x in q.groupby(q5).mean()]
print({k: v for k, v in out.items() if k not in ("US", "World")}); json.dump(out, open(HERE / "history12.json", "w"), indent=1)
