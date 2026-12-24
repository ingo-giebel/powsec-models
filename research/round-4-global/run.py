"""Lane G, deciding run: forecasts, tests, verdicts. Usage: run.py OUT.json [--sim SEED]"""
import json, sys, time
from datetime import date
from pathlib import Path
import numpy as np, pandas as pd
import forecast_1_2_0 as F, lib as L, raw as R

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT.parents[1] / 'forecast-models/round2/bitstamp.json'
END, N20, N23 = (R.iso(x) for x in ('2026-12-22', '2020-01-01', '2023-01-01'))
HP = (1, 7, 30)
day = lambda x: date.fromordinal(int(x) + R.EPOCH).isoformat()


class Px:
    """Daily candles in logs."""
    def __init__(self, t, o, h, low, c):
        self.t, self.o, self.h, self.low, self.c = t, o, h, low, c
        self.var = np.maximum(F.garman_klass(o, h, low, c), 1e-7); self.ret = np.r_[0, np.diff(c)]; self.wd = (t + 3) % 7


def bitstamp(cap=False):
    d = {R.iso(k): v for k, v in json.load(open(CACHE)).items()}; t = np.array(sorted(k for k in d if k <= END)); assert (np.diff(t) == 1).all()
    v = np.array([d[k][:4] for k in t], float)
    if cap:
        i = R.iso('2011-11-25') - t[0]; assert v[i, 1] == 15.0; v[i, 1] = max(v[i, 0], v[i, 3])
    return Px(t, *np.log(v).T)


def simulated(seed, cal, effect=True):
    """Prices and economic series with known links: stress and FOMC days raise the swings; no signal moves the price."""
    g = np.random.default_rng(seed); t = np.arange(R.iso('2011-08-18'), END + 1); n = len(t); first = R.iso('2011-01-03')
    B = np.array([d for d in range(first, END + 2) if (d + 3) % 7 < 5]); X = R.business(B); k = len(B); raw = {}
    ar = lambda s, r: np.array(pd.Series(g.normal(0, s, k)).ewm(alpha=1 - r, adjust=False).mean() / (1 - r))
    fsi = ar(.25, .98); raw['fsi'] = R.series(B[:-2], fsi[:-2], [R.after(d, X, 2) for d in B[:-2]])
    for a, s in (('y2', .05), ('y10', .05), ('r10', .05), ('eur', .005)):
        raw[a] = R.series(B, ar(s, .999), B)
    raw['tga'] = R.series(B[:-1], 5e5 + 1e5 * ar(.1, .98)[:-1], [R.after(d, X, 1) for d in B[:-1]]); raw['rrp'] = R.series(B, np.abs(1e5 * ar(.1, .98)), B)
    W = np.arange(first + 2, END, 7); raw['assets'] = R.series(W, 5e6 * np.exp(np.cumsum(g.normal(0, .003, len(W)))), W + 2)
    s = np.interp(t, B, fsi); v = np.zeros(n); fo = np.isin(t, cal['fomc'])
    for i in range(1, n):
        v[i] = .93 * v[i - 1] + g.normal(0, .25)
    sd = .03 * np.exp((v + (effect * (.5 * (s - s.mean()) / s.std() + 1.0 * fo)) - .3 * ((t + 3) % 7 >= 5)) / 2)
    x = g.standard_normal((n, 96)) * (sd / np.sqrt(96))[:, None]; p = np.c_[np.zeros(n), np.cumsum(x, 1)]; c = np.cumsum(p[:, -1]) + 5; o = np.r_[5, c[:-1]]
    return raw, Px(t, o, o + p.max(1), o + p.min(1), c)


def compute(raw, cal, px, delay=True, window=None, price=True, risk=True, which=None):
    """All forecasts. Result: {target: dict(y, h, present, rules, models)}; for prices the constants take the place of the present model."""
    t, out = px.t, {}; pick = lambda D: {k: v for k, v in D.items() if which is None or k in which}
    if risk:
        s1, s7 = (L.signals(raw, cal, t, h, delay) for h in (1, 7))
        for name, h, s in (('S1', 1, s1), ('S7', 7, s7)):
            present, rules = L.variance_rules(px.var, px.ret, px.wd, h)
            if window:
                y = F.later_mean(px.var, h); present = L.regress(L.base_columns(px.var, px.ret, px.wd, h), np.log(y), h, window=window)
            m, y, picks = L.variance_models(px.var, px.ret, px.wd, s, h, window, pick(L.RISK))
            out[name] = dict(y=y, h=h, present=present, rules=rules, models=m, picks=picks)
        q = F.price_range(px.c, out['S1']['present'], px.wd, range(200, len(t))); y = L.ahead(px.c, 1); present = q.pop('model')
        if window:
            present = L.range_model(y, out['S1']['present'], window=window)
        out['Q1'] = dict(y=y, h=1, present=present, rules=q, models={g: L.range_model(y, v, window=window) for g, v in out['S1']['models'].items()})
        present, rules, e = L.fall_rules(px.c, px.low, px.var, px.wd)
        if window:
            present = L.fall_models(px.var, e, {'x': np.zeros(len(t))}, window, {'x': ('x',)})[0]['x']
        m, picks = L.fall_models(px.var, e, s7, window, pick(L.RISK)); out['F7'] = dict(y=e, h=7, present=present, rules=rules, models=m, picks=picks)
    if price:
        sig = L.signals(raw, cal, t, 1, delay)
        for h in HP:
            y = L.ahead(px.c, h); u, b = L.base_rates(y, h, px.wd); base = b['past frequency']
            ch, di = L.price_models(sig, y, u, base, h, window, pick(L.PRICE))[:2]
            mean = pd.Series(y).shift(h).expanding(365).mean().to_numpy()
            out[f'C{h}'] = dict(y=y, h=h, present=None, rules={'no change': np.zeros(len(t)), 'past mean': mean}, models=ch)
            out[f'D{h}'] = dict(y=u, h=h, present=None, rules=b, models=di)
    return out


LOSS = {'S': L.qlike, 'Q': L.pinball, 'F': lambda y, f: (y - f) ** 2, 'C': lambda y, f: (y - f) ** 2, 'D': lambda y, f: (y - f) ** 2}


def periods(t, h, start=R.iso('2016-01-01')):
    e = t + h
    return dict(dev=(t >= start) & (e < N20), A=(t >= N20) & (e < N23), B=(t >= N23) & (e <= END))


def evaluate(T, t, name):
    """Losses per period, gains and p values of every candidate of one target."""
    f, h = LOSS[name[0]], T['h']; P = periods(t, h); P['AB'] = P['A'] | P['B']; yy = T['y']
    lo = {k: f(yy, v) for k, v in T['rules'].items()}; ml = {k: f(yy, v) for k, v in T['models'].items()}; pl = None if T['present'] is None else f(yy, T['present'])
    every = [*lo.values(), *ml.values()] + ([pl] if pl is not None else []); good = np.isfinite(np.column_stack(every)).all(1); dropped = {k: int((P[k] & ~good).sum()) for k in P}
    P = {k: v & good for k, v in P.items()}; mean = lambda x: {k: float(x[v].mean()) for k, v in P.items()}
    out = dict(n={k: int(v.sum()) for k, v in P.items()}, dropped=dropped, rules={k: mean(v) for k, v in lo.items()}, present=None if pl is None else mean(pl), models={})
    if name[0] == 'D':
        out['hindsight_frequency'] = {k: float(((yy[P[k]] - yy[P[k]].mean()) ** 2).mean()) for k in ('A', 'B')}
    best = {k: min(out['rules'], key=lambda r: out['rules'][r][k]) for k in P}; out['best_rule'] = best; q = P['AB']
    for g, x in ml.items():
        m = mean(x); r = {k: L.test(v[q] - x[q], h) for k, v in lo.items()}; w = max(r, key=lambda k: r[k]['p'])
        row = dict(loss=m, gain_rule={k: 100 * (1 - m[k] / out['rules'][best[k]][k]) for k in P}, tests_rules=r, worst_rule=w, p_rules=r[w]['p'])
        below = all(m[k] < min(v[k] for v in out['rules'].values()) for k in ('A', 'B'))
        if name[0] == 'D':
            below = below and all(m[k] < out['hindsight_frequency'][k] for k in ('A', 'B'))
        row['below_rules'] = below; opp, tt = out['rules'][w]['AB'], r[w]
        if pl is not None:
            row['gain_present'] = {k: 100 * (1 - m[k] / out['present'][k]) for k in P}; row['test_present'] = z = L.test(pl[q] - x[q], h)
            row['below_present'] = all(m[k] < out['present'][k] for k in ('A', 'B')); row['p_all'] = max(z['p'], row['p_rules'])
            row['mde_present'] = [100 * c * z['se'] / out['present']['AB'] for c in (2.486, 3.865)]
        else:
            row['below_present'], row['p_all'] = True, row['p_rules']
        row['mde_rule'] = [100 * c * tt['se'] / opp for c in (2.486, 3.865)]; out['models'][g] = row
    return out


def units(T, t, name):
    """Plain units: misses of the swing, coverage of the range, observed frequency per fifth."""
    P = periods(t, T['h']); y, out = T['y'], {}; P['AB'] = P['A'] | P['B']; fs = dict(T['rules'], **T['models'])
    if T['present'] is not None:
        fs['present'] = T['present']
    if name[0] == 'S':
        h = T['h']
        for k, f in fs.items():
            typical = f * pd.Series(y / f).shift(h).expanding(365).median().to_numpy(); r = {}
            for p, m in P.items():
                a, b = 100 * np.abs(np.sqrt(y) - np.sqrt(f))[m], 100 * np.abs(np.sqrt(y) - np.sqrt(typical))[m]
                r[p] = dict(mean=float(np.nanmean(a)), median=float(np.nanmedian(a)), typical_mean=float(np.nanmean(b)))
            out[k] = r; T.setdefault('typical', {})[k] = typical
        rule = min(T['rules'], key=lambda k: out[k]['AB']['typical_mean']); q = P['AB']; e = lambda k: 100 * np.abs(np.sqrt(y) - np.sqrt(T['typical'][k]))[q]
        out['typical_tests'] = {g: {o: L.test(e(k) - e(g), h) for o, k in (('present', 'present'), ('best rule: ' + rule, rule))} for g in T['models']}
    if name[0] == 'Q':
        out = {k: {p: dict(coverage=float(100 * ((y[m] >= f[m, 0]) & (y[m] <= f[m, 1])).mean()), width=float(100 * (f[m, 1] - f[m, 0]).mean())) for p, m in P.items()} for k, f in fs.items()}
    if name[0] in 'FD':
        for k, f in fs.items():
            out[k] = {}
            for p, m in P.items():
                i = np.flatnonzero(m & np.isfinite(f) & np.isfinite(y)); o = i[np.argsort(f[i], kind='stable')]
                out[k][p] = [(round(100 * float(f[z].mean()), 2), round(100 * float(y[z].mean()), 2)) for z in np.array_split(o, 5)] if len(i) else None
    if name[0] in 'CD':
        for g, f in T['models'].items():
            b = T['rules']['past frequency' if name[0] == 'D' else 'past mean']; m = P['AB']; x = ((y - b) * (f - b) if name[0] == 'D' else y * f)[m]
            z = {'noise_free': L.test(x, T['h'])}
            if name[0] == 'D':
                z['hit_rate'] = {p: float(((f >= .5) == (y > .5))[k].mean()) for p, k in P.items()}; z['best_constant_call'] = {p: float(max(y[k].mean(), 1 - y[k].mean())) for p, k in P.items()}
            else:
                z['with_past_mean_gain_vs_no_change'] = {p: float(100 * (1 - ((y - b - f)[k] ** 2).mean() / (y[k] ** 2).mean())) for p, k in P.items()}
            out['extra ' + g] = z
    return out


def verdicts(E):
    """Holm over the 40 tests, once with every opponent and once with the rules only."""
    keys = [(n, g) for n in E for g in E[n]['models']]; row = [E[n]['models'][g] for n, g in keys]
    a, b = L.holm([r['p_all'] for r in row]), L.holm([r['p_rules'] for r in row])
    for (n, g), r, x, y in zip(keys, row, a, b):
        r['holm_all'], r['holm_rules'] = float(x), float(y)
        r['verdict'] = 'better' if r['below_rules'] and r['below_present'] and x < .05 else 'useful, not better' if r['below_rules'] and y < .05 and n[0] not in 'CD' else 'failed'
    return len(keys)


def report(E):
    for n, e in E.items():
        print(f"\n{n}  n {e['n']} dropped {e['dropped']}  best rule {e['best_rule']}" + (f"  present vs best rule % {({k: round(100 * (1 - e['present'][k] / e['rules'][e['best_rule'][k]][k]), 2) for k in ('dev', 'A', 'B', 'AB')})}" if e['present'] else ''))
        for g, r in e['models'].items():
            f = lambda x: ' '.join(f'{x[k]:+7.2f}' for k in ('dev', 'A', 'B', 'AB'))
            print(f"  {g} vs rule {f(r['gain_rule'])} p {r['p_rules']:.4f} | vs present {f(r['gain_present']) if 'gain_present' in r else '-':>31} p_all {r['p_all']:.4f} Holm {r['holm_all']:.3f}/{r['holm_rules']:.3f} mde {[round(x, 2) for x in r.get('mde_present', r['mde_rule'])]} {r['verdict']}")


if __name__ == '__main__':
    a = time.time(); raw, cal = R.load(ROOT / 'data')
    if '--sim' in sys.argv:
        raw, px = simulated(int(sys.argv[sys.argv.index('--sim') + 1]), cal, '--null' not in sys.argv)
    else:
        px = bitstamp()
    print('days', day(px.t[0]), day(px.t[-1]), len(px.t), 'variance above 0.1:', [(day(px.t[i]), round(float(px.var[i]), 3)) for i in np.flatnonzero(px.var > .1)], flush=True)
    T = compute(raw, cal, px); print('forecasts', round(time.time() - a), 's', flush=True)
    E = {n: evaluate(x, px.t, n) for n, x in T.items()}; m = verdicts(E); U = {n: units(x, px.t, n) for n, x in T.items()}; print('family', m); report(E)
    P = {n: {g: {day(px.t[i]): None if x.get('picks') is None else int(x['picks'][i]) for i in range(400, len(px.t), 365)} for g in ('G4',)} for n, x in T.items() if 'picks' in x}
    json.dump(dict(tests=E, units=U, penalty_choice=P), open(sys.argv[1], 'w'), indent=1); print('done', round(time.time() - a), 's')
