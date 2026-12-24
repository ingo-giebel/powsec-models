"""Own check, part 2: fees by year against every simple rule, fees known one day late, the range since 2023,
the correction over all tests, and the first and later periods in plain units. No research code is imported."""
import json
import numpy as np, pandas as pd
import verify as v1  # own module; prints its tables again on import
R = v1.R
print('\n===== part 2 =====')
cm = json.load(open(R + 'round2/cm.json'))
C_ = pd.DataFrame(cm); C_.index = pd.to_datetime(C_.time.str[:10]); C_ = C_.sort_index()
key, cnt = 'FeeTotNtv', 'BlkCnt'
series = lambda k: C_[k].astype(float)


h_ = json.load(open(R + 'round2/bitstamp.json'))
px = pd.DataFrame({d: h_[d] for d in sorted(h_)}).T.iloc[:, :4].astype(float); px.columns = list('ohlc'); px.index = pd.to_datetime(px.index)
l = np.log(px); var = (0.5 * (l.h - l.l) ** 2 - (2 * np.log(2) - 1) * (l.c - l.o) ** 2).clip(lower=1e-8)
D = pd.DataFrame({'fee': series(key), 'n': series(cnt), 'v7': np.log(var.rolling(7).mean())}).loc['2011-09-20':'2026-12-22'].dropna(subset=['fee', 'n'])
print('days', len(D), D.index[0].date(), D.index[-1].date(), 'gaps', len(pd.date_range(D.index[0], D.index[-1])) - len(D))


def fees(h, late):
    f = D.fee.shift(late); lf = np.log(f); w, m = np.log(f.rolling(7).mean()), np.log(f.rolling(30).mean())
    y = np.log(D.fee.rolling(h).mean().shift(-h)); F = {'last': lf, 'm7': w, 'm30': m}
    X = [pd.Series(1., D.index), lf, w, m]; nxt = (D.index.day_of_week + 1) % 7
    if h == 1:
        F['same weekday'] = np.log(D.fee).shift(6)
        X += [pd.Series((nxt == d).astype(float), D.index) for d in range(6)] + [np.log(D.n), D.v7]
    X = np.column_stack([x.to_numpy(float) for x in X]); Y = y.to_numpy(); ok = np.isfinite(X).all(1); out = np.full(len(Y), np.nan)
    for t in range(D.index.get_loc(pd.Timestamp('2019-01-01')) - 1, len(Y)):
        a = np.arange(40, t - h + 1); a = a[ok[a] & np.isfinite(Y[a])]; b, *_ = np.linalg.lstsq(X[a], Y[a], rcond=None); out[t] = X[t] @ b
    return {k: s.to_numpy(float) for k, s in F.items()} | {'model': out}, Y


for h in (1, 7):
    for late in (0, 1):
        F, Y = fees(h, late)
        for a, b in [('2019-01-01', '2022-12-31'), ('2023-01-01', '2026-12-22'), ('2019-01-01', '2026-12-22'), ('2025-01-01', '2026-12-22')] + [(f'{j}-01-01', f'{j}-12-31') for j in range(2019, 2027)]:
            if late and a[:4] not in ('2019', '2023'): continue
            i0 = D.index.get_loc(pd.Timestamp(a)); i1 = D.index.get_loc(min(pd.Timestamp(b), D.index[-1])) - h
            o = np.arange(i0, i1 + 1); sq = {k: ((F[k][o] - Y[o]) ** 2) for k in F}; am = {k: np.abs(np.exp(F[k][o]) - np.exp(Y[o])).mean() for k in F}
            tm = {k: 100 * np.median(np.abs(np.exp(F[k][o] - Y[o]) - 1)) for k in F}
            g = {k: round(100 * (1 - sq['model'].mean() / sq[k].mean()), 1) for k in F if k != 'model'}
            bm = min((k for k in am if k != 'model'), key=am.get)
            print(f"fees h{h} late{late} {a[:7]}..{b[:7]} n{len(o)} gains {g} | avg miss {bm} {am[bm]:.2f} -> {am['model']:.2f} | typical m7 {tm['m7']:.1f} last {tm['last']:.1f} model {tm['model']:.1f}")

print()
for source in ('coinbase', 'bitstamp'):
    f = v1.load(source); F, y, names = v1.swings(f, 1); pos = {d: i for i, d in enumerate(f.index)}
    c = np.log(f.c.to_numpy()); r = np.r_[np.diff(c), np.nan]; we = np.isin((f.index.day_of_week + 1) % 7, (5, 6)); z = r / np.sqrt(F['model'])
    q = {k: np.full((len(r), 2), np.nan) for k in ('all', 'allw', 'y365w', 'model')}
    for t in range(400, len(r) - 0):
        a = np.arange(0, t); s = a[we[a] == we[t]]; q['all'][t] = np.quantile(r[a], (.05, .95)); q['allw'][t] = np.quantile(r[s], (.05, .95))
        k = s[s >= t - 365]; q['y365w'][t] = np.quantile(r[k], (.05, .95)); zz = z[a]; q['model'][t] = np.quantile(zz[np.isfinite(zz)], (.05, .95)) * np.sqrt(F['model'][t])
    for a, b in (('2016-07-01', '2022-12-31'), ('2023-01-01', '2026-12-22')):
        o = np.arange(pos[pd.Timestamp(a)], pos[pd.Timestamp(b)])
        print(source, a[:4], b[:4], {k: f"cov {100*np.mean((r[o]>=q[k][o,0])&(r[o]<=q[k][o,1])):.1f}% width {100*np.mean(q[k][o,1]-q[k][o,0]):.2f}" for k in q})

raw = {'swing1': (1.37334e-4, 5.94823e-5), 'swing7': (.00183809, .00559682), 'range': (.0201731, .00973503), 'move': (7.91959e-6, 2.73421e-6), 'difficulty': (.00271026,), 'fall': (6.64968e-4,), 'fees1': (4.36826e-20,), 'fees7': (1.22354e-5,)}
for n in (187, 266): print(n, {k: round(min(1, n * max(p)), 4) for k, p in raw.items()})
print('split holds for totals from', int(.05 / 6.64968e-4) + 1, 'to', int(.05 / 1.37334e-4))
