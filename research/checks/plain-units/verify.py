"""Own check of the statistics report (read 4). Written from the paper's description; imports none of the research code.
Swings: plain units (average and typical miss in points of daily volatility), level, rank correlation, and a version
aimed at the typical instead of the average swing. Fees, seven days: every simple rule by year. Counts: one correction.
Everything about the typical-swing version is exploratory: made after the results were known."""
import json, sys
import numpy as np, pandas as pd
from scipy import stats
R = '../../../../forecast-models/'


def load(source):
    if source == 'coinbase':
        h = json.load(open(R + 'history/coinbase-to-now.json'))
        f = pd.DataFrame({d: [h[d][k] for k in ('open', 'high', 'low', 'close')] for d in sorted(h)}).T
    else:
        h = json.load(open(R + 'round2/bitstamp.json'))
        f = pd.DataFrame({d: h[d] for d in sorted(h) if '2015-07-20' <= d <= '2026-12-22'}).T.iloc[:, :4]
    f.columns = ['o', 'h', 'l', 'c']; f.index = pd.to_datetime(f.index)
    return f.astype(float)


def p_better(gain, h):
    """One-sided p for mean(gain) > 0, Bartlett weights, lag as in the paper (at least seven days)."""
    g = np.asarray(gain); n = len(g); lag = max(7, h, int(np.ceil(1.3 * np.sqrt(n)))); e = g - g.mean()
    v = e @ e / n + 2 * sum((1 - k / (lag + 1)) * (e[k:] @ e[:-k]) / n for k in range(1, lag + 1))
    return float(stats.t.sf(g.mean() / np.sqrt(v / n), n - 1))


def swings(f, h):
    lo, hi = np.log(f), None
    v = (0.5 * (lo.h - lo.l) ** 2 - (2 * np.log(2) - 1) * (lo.c - lo.o) ** 2).clip(lower=1e-8).to_numpy()
    n = len(v); s = pd.Series(v); dow = f.index.dayofweek.to_numpy(); nxt = (dow + 1) % 7
    ret = lo.c.diff().fillna(0).to_numpy(); neg = np.minimum(ret, 0)
    y = s.rolling(h).mean().shift(-h).to_numpy()
    X = [np.ones(n), np.log(v), np.log(s.rolling(7).mean()), np.log(s.rolling(30).mean())]
    if h == 1: X += [nxt == 5, nxt == 6, nxt == 0]
    X += [neg, pd.Series(neg).rolling(7).sum()]
    X = np.column_stack([np.asarray(x, float) for x in X]); ly = np.log(y)
    kind = np.where(dow == 5, 1, np.where(dow == 6, 2, 0)); kn = np.where(nxt == 5, 1, np.where(nxt == 6, 2, 0))
    names = ['last', 'm7', 'm30', 'all'] + (['m7w', 'm30w', 'allw'] if h == 1 else [])
    F = {k: np.full(n, np.nan) for k in names + ['model', 'typical']}
    m7, m30 = s.rolling(7).mean().to_numpy(), s.rolling(30).mean().to_numpy()
    for t in range(200, n):
        a = np.arange(29, t - h + 1); b, *_ = np.linalg.lstsq(X[a], ly[a], rcond=None); e = ly[a] - X[a] @ b
        F['typical'][t] = np.exp(X[t] @ b); F['model'][t] = F['typical'][t] * np.exp(e @ e / (len(a) - X.shape[1]) / 2)
        m = v[:t + 1].mean(); F['last'][t], F['m7'][t], F['m30'][t], F['all'][t] = v[t], m7[t], m30[t], m
        if h == 1:
            w = v[:t + 1][kind[:t + 1] == kn[t]].mean() / m
            F['m7w'][t], F['m30w'][t], F['allw'][t] = m7[t] * w, m30[t] * w, m * w
    # rules rescaled to the typical swing with the median ratio of the past, so that the comparison stays fair
    for k in names:
        ratio = np.log(y / F[k]); F[k + '~'] = np.full(n, np.nan)
        for t in range(260, n): F[k + '~'][t] = F[k][t] * np.exp(np.nanmedian(ratio[200:t - h + 1]))
    return F, y, names


PERIODS = [('2016-07-01', '2022-12-31'), ('2023-01-01', '2026-12-22')] + [(f'{j}-01-01', f'{j}-12-31') for j in range(2023, 2027)]
for source in ('coinbase', 'bitstamp'):
    f = load(source); pos = {d: i for i, d in enumerate(f.index)}
    for h in (1, 7):
        F, y, names = swings(f, h); sd = 100 * np.sqrt(y)
        for a, b in PERIODS:
            i0 = pos[pd.Timestamp(a)]; i1 = pos[min(pd.Timestamp(b), f.index[-1])] - h
            o = np.arange(i0, i1 + 1); P = {k: 100 * np.sqrt(F[k][o]) for k in F}; z = sd[o]
            miss = {k: np.abs(z - P[k]) for k in P}; ql = {k: y[o] / F[k][o] - np.log(y[o] / F[k][o]) - 1 for k in F}
            bq = min(names, key=lambda k: ql[k].mean()); bm = min(names, key=lambda k: miss[k].mean())
            bd = min(names, key=lambda k: np.median(miss[k]))
            bt = min(names + [k + '~' for k in names], key=lambda k: miss[k].mean())
            rk = {k: stats.spearmanr(P[k], z)[0] for k in names + ['model']}; br = max(names, key=rk.get)
            print(f"{source} h{h} {a[:7]}-{b[:7]} n{len(o)} | QLIKE {bq} gain {100*(1-ql['model'].mean()/ql[bq].mean()):.1f}%"
                  f" | avg miss {bm} {miss[bm].mean():.3f} -> {miss['model'].mean():.3f} (p better {p_better(miss[bm]-miss['model'],h):.3f})"
                  f" | typical miss {bd} {np.median(miss[bd]):.3f} -> {np.median(miss['model']):.3f}"
                  f" | level {np.mean(P[bm]-z):+.2f} -> {np.mean(P['model']-z):+.2f}, mean {z.mean():.2f}"
                  f" | rank {br} {rk[br]:.3f} -> {rk['model']:.3f}"
                  f" | TYPICAL version: best rule {bt} {miss[bt].mean():.3f} -> {miss['typical'].mean():.3f}"
                  f" (gain {100*(1-miss['typical'].mean()/miss[bt].mean()):.1f}%, p {p_better(miss[bt]-miss['typical'],h):.4f}), level {np.mean(P['typical']-z):+.2f}")
