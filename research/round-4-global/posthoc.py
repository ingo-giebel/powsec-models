"""Follow-up checks of Amendment 2, written after the deciding run."""
import json, sys
import numpy as np
import lib as L, raw as R, run as X, forecast_1_2_0 as F

raw, cal = R.load(X.ROOT / 'data'); px = X.bitstamp(); out = {}; PER = ('dev', 'A', 'B', 'AB'); fmt = lambda x: ' '.join(f'{x[k]:+7.2f}' for k in PER)
G12 = L.RISK['G1'] + L.RISK['G2']; STRESS, RATES = ('hf', 'hfa'), ('h2', 'h10', 'he')
# 1 start in 2015
i = R.iso('2015-07-20') - px.t[0]; p5 = X.Px(*(v[i:] for v in (px.t, px.o, px.h, px.low, px.c))); T = X.compute(raw, cal, p5, price=False); T.pop('F7')
E = {n: X.evaluate(x, p5.t, n) for n, x in T.items()}; X.verdicts(E); out['start 2015'] = {n: dict(present_vs_rule={k: 100 * (1 - e['present'][k] / e['rules'][e['best_rule'][k]][k]) for k in PER}, models=e['models'], units=X.units(T[n], p5.t, n)) for n, e in E.items()}
print('start 2015 (Holm here over 12 tests, for orientation only)')
for n, e in E.items():
    print(n, 'present vs best rule', fmt(out['start 2015'][n]['present_vs_rule']))
    for g, r in e['models'].items():
        print('  ', g, 'rule', fmt(r['gain_rule']), f"p {r['p_rules']:.4f}", 'present', fmt(r['gain_present']), f"p {r['test_present']['p']:.4f} mde {r['mde_present'][0]:.2f}")
out['ladder 2015'] = {}
for name, h in (('S1', 1), ('S7', 7)):
    t = p5.t; y = F.later_mean(p5.var, h); pres = T[name]['present']; P = X.periods(t, h); P['AB'] = P['A'] | P['B']; zero = L.signals(raw, cal, t, h, False)
    both = {**{'z' + k: v for k, v in zero.items()}, **L.hindsight(raw, t, h)}; z = tuple('z' + k for k in G12); f = lambda s, q: L.variance_models(p5.var, p5.ret, p5.wd, s, h, None, q)[0]
    m = f(L.signals(raw, cal, t, h), {'a lagged': G12}) | f(zero, {'b no delay': G12}) | f(both, {'c hindsight': z + STRESS + RATES, 'c stress only': ('zs1', 'zs2') + STRESS, 'c rates and dollar only': ('zs3', 'zs4', 'zs5') + RATES, 'window only': STRESS + RATES})
    out['ladder 2015'][name] = {}
    for k, v in m.items():
        d = L.qlike(y, pres) - L.qlike(y, v); q = P['AB'] & np.isfinite(d); r = {p: float(100 * d[P[p] & np.isfinite(d)].mean() / L.qlike(y, pres)[P[p]].mean()) for p in PER}; r['p'] = L.test(d[q], h)['p']; out['ladder 2015'][name][k] = r; print('  ladder', name, f'{k:26s}', fmt(r), f"p {r['p']:.4f}")
# 2 links fitted inside each period
t = px.t; out['inside'] = {}; print('\ninside the period, blocks left out in turn: share of squared error removed, %')


def cv(A, y, h, blocks=10):
    A = np.c_[np.ones(len(A)), (A - A.mean(0)) / A.std(0)]; e = np.empty(len(y)); k = np.arange(len(y))
    for b in np.array_split(k, blocks):
        tr = k[(k < b[0] - h) | (k > b[-1] + h)]; e[b] = y[b] - A[b] @ np.linalg.lstsq(A[tr], y[tr], rcond=None)[0]
    return e


for name, h in (('S1', 1), ('S7', 7), ('C1', 1), ('C7', 7), ('C30', 30)):
    risk = name[0] == 'S'; s, hs = L.signals(raw, cal, t, h), L.hindsight(raw, t, h); y = np.log(F.later_mean(px.var, h)) if risk else L.ahead(px.c, h)
    B = L.base_columns(px.var, px.ret, px.wd, h) if risk else None; col = lambda D, ks: np.column_stack([D[k] for k in ks]); lag = col(s, G12 if risk else ('p1', 'p2', 'p3', 'p4')); st, ra = (STRESS, RATES) if risk else (('hf',), ('hr', 'hd'))
    for p, q in X.periods(t, h).items():
        if p == 'dev':
            q = q & (t >= R.iso('2016-01-01'))
        yy = y[q]; ref = cv(B[q], yy, h) if risk else yy - yy.mean(); g = lambda *a: float(100 * (1 - (cv(np.column_stack([*([B[q]] if risk else []), *(x[q] for x in a)]), yy, h) ** 2).mean() / (ref ** 2).mean()))
        r = {'lagged signals': g(lag), 'target window, stress': g(col(hs, st)), 'target window, rates and dollar': g(col(hs, ra)), 'target window, all': g(col(hs, st + ra))}
        if risk:
            r['present inputs, share explained'] = float(100 * (1 - (ref ** 2).mean() / yy.var()))
        else:
            r['correlation with stress change'] = float(np.corrcoef(yy, hs['hf'][q])[0, 1])
        out['inside'][f'{name} {p}'] = r; print(' ', name, p, {k: round(v, 2) for k, v in r.items()})
# 3 where the loss comes from
T = X.compute(raw, cal, px, price=False); out['spring 2020'] = {}; print('\nspring 2020')
for n, x in T.items():
    P = X.periods(t, x['h']); q = P['A'] | P['B']; c = (t >= R.iso('2020-02-15')) & (t <= R.iso('2020-04-30')); f = X.LOSS[n[0]]; r = f(x['y'], x['present'])
    for g, v in x['models'].items():
        d = r - f(x['y'], v); top = np.argsort(np.where(q, d, 0))[:3]; o = dict(gain_AB=100 * d[q].mean() / r[q].mean(), gain_without=100 * d[q & ~c].mean() / r[q & ~c].mean(), gain_A_without=100 * d[P['A'] & ~c].mean() / r[P['A'] & ~c].mean(), p_without=L.test(d[q & ~c], x['h'])['p'], worst_days=[X.day(t[k]) for k in top], worst_share_points=float(100 * d[top].sum() / q.sum() / r[q].mean()))
        out['spring 2020'][f'{n} {g}'] = o; print(' ', n, g, {k: round(v, 3) if isinstance(v, float) else v for k, v in o.items()})
json.dump(out, open(X.ROOT / 'posthoc.json', 'w'), indent=1, default=float)
