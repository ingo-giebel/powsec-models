"""Diagnoses 1 to 4 and side results of the protocol. Usage: diag.py OUT.json [--sim SEED]"""
import json, sys, time
import numpy as np, pandas as pd
from scipy import stats
import lib as L, raw as R, run as X, forecast_1_2_0 as F

raw, cal = R.load(X.ROOT / 'data'); sim = '--sim' in sys.argv
px = X.bitstamp()
if sim:
    raw, px = X.simulated(int(sys.argv[sys.argv.index('--sim') + 1]), cal)
t, out, a0 = px.t, {}, time.time(); say = lambda *x: print(*x, flush=True)
PER = ('dev', 'A', 'B', 'AB'); fmt = lambda x: ' '.join(f'{x[k]:+7.2f}' for k in PER)


def gains(y, ref, models, h, loss):
    """Gain in % of each model against ref, with test on A+B."""
    P = X.periods(t, h); P['AB'] = P['A'] | P['B']; r = loss(y, ref); lo = {k: loss(y, v) for k, v in models.items()}
    ok = np.isfinite(np.column_stack([r, *lo.values()])).all(1); res = {}
    for k, v in lo.items():
        z = L.test((r - v)[P['AB'] & ok], h); m0 = r[P['AB'] & ok].mean()
        res[k] = {p: float(100 * (1 - v[P[p] & ok].mean() / r[P[p] & ok].mean())) for p in PER} | dict(p=z['p'], ci=[100 * (z['mean'] + s * 1.96 * z['se']) / m0 for s in (-1, 1)], mde=100 * 2.486 * z['se'] / m0)
    return res


# ------------------------------------------------ 1 hindsight ladder
G12 = L.RISK['G1'] + L.RISK['G2']; STRESS, RATES = ('hf', 'hfa'), ('h2', 'h10', 'he'); ladder = {}
qs = lambda y, f: (y - f) ** 2
for name, h in (('S1', 1), ('S7', 7), ('F7', 7)):
    real, zero, hs = L.signals(raw, cal, t, h), L.signals(raw, cal, t, h, False), L.hindsight(raw, t, h)
    both = {**{'z' + k: v for k, v in zero.items()}, **hs}; z = tuple('z' + k for k in G12)
    sets = {'c hindsight': z + STRESS + RATES, 'c stress only': ('zs1', 'zs2') + STRESS, 'c rates and dollar only': ('zs3', 'zs4', 'zs5') + RATES}
    if name[0] == 'S':
        pres = L.variance_rules(px.var, px.ret, px.wd, h)[0]; f = lambda s, q: L.variance_models(px.var, px.ret, px.wd, s, h, None, q)[0]; y = F.later_mean(px.var, h)
    else:
        pres, _, y = L.fall_rules(px.c, px.low, px.var, px.wd); f = lambda s, q: L.fall_models(px.var, y, s, None, q)[0]
    m = f(real, {'a lagged': G12}) | f(zero, {'b no delay': G12}) | f(both, sets); ladder[name] = gains(y, pres, m, h, L.qlike if name[0] == 'S' else qs)
real, zero = L.signals(raw, cal, t, 1), L.signals(raw, cal, t, 1, False)
for h in X.HP:
    y = L.ahead(px.c, h); u, b = L.base_rates(y, h, px.wd); base = b['past frequency']; hs = L.hindsight(raw, t, h); both = {**{'z' + k: v for k, v in zero.items()}, **hs}
    res = {}
    for lab, s, names, tau in (('a lagged', real, ('p2', 'p3', 'p4'), .1), ('b no delay', zero, ('p2', 'p3', 'p4'), .1), ('c hindsight', both, ('zp2', 'zp3', 'zp4', 'hf', 'hr', 'hd'), (.1, .1, .1, 1, 1, 1)),
                               ('c stress only', both, ('zp4', 'hf'), (.1, 1)), ('c rates and dollar only', both, ('zp2', 'zp3', 'hr', 'hd'), (.1, .1, 1, 1))):
        res[lab] = [v[lab] for v in L.price_models(s, y, u, base, h, None, {lab: names}, tau)[:2]]
    ladder[f'C{h}'] = gains(y, np.zeros(len(t)), {k: v[0] for k, v in res.items()}, h, qs); ladder[f'D{h}'] = gains(u, base, {k: v[1] for k, v in res.items()}, h, qs)
for n, x in ladder.items():
    c, a = x['c hindsight']['AB'], x['a lagged']['AB']; x['reading'] = 'hardly matters' if c < 5 else 'real but too late' if c >= 3 * max(a, 0) else 'mixed'
    say(n, x['reading']); [say('   ', f'{k:26s}', fmt(v), f"p {v['p']:.4f} ci {v['ci'][0]:+.1f} {v['ci'][1]:+.1f}") for k, v in x.items() if k != 'reading']
out['ladder'] = ladder; say('ladder', round(time.time() - a0), 's')

# ------------------------------------------------ 2 already in the price
yr = np.array([int(X.day(x)[:4]) for x in t]); W = (yr >= 2016) & (t < X.END); B = L.base_columns(px.var, px.ret, px.wd, 1); ly = np.r_[np.log(px.var[1:]), np.nan]
one = lambda x: np.c_[np.ones(len(x)), x]; resid = lambda A, y: y - one(A) @ np.linalg.lstsq(one(A), y, rcond=None)[0]; r2 = lambda A, y: float(1 - resid(A, y).var() / y.var())
out['in_price'] = {}
for k in L.RISK['G4']:
    x = real[k][W]; out['in_price'][k] = dict(r2_on_model_inputs=r2(B[W], x), corr_next_logvar=float(np.corrcoef(x, ly[W])[0, 1]), partial_corr=float(np.corrcoef(resid(B[W], x), resid(B[W], ly[W]))[0, 1])); say(k, {a: round(b, 3) for a, b in out['in_price'][k].items()})
RR = np.column_stack([pd.Series(px.ret).rolling(k).sum() for k in (1, 7, 28)])
for k in ('p1', 'p2', 'p3', 'p4'):
    out['in_price'][k] = dict(r2_on_past_returns=r2(RR[W], real[k][W])); say(k, out['in_price'][k])
out['in_price']['present_model_inputs_r2_next_logvar'] = r2(B[W], ly[W]); out['in_price']['plus_all_signals'] = r2(np.c_[B, np.column_stack([real[k] for k in L.RISK['G4']])][W], ly[W])


# ------------------------------------------------ 3 stability per year
def coef(A, y, lag):
    A = one(A); q = np.linalg.pinv(A.T @ A); b = q @ A.T @ y; e = (y - A @ b)[:, None] * A; s = e.T @ e
    for j in range(1, lag + 1):
        g = e[j:].T @ e[:-j]; s = s + (1 - j / (lag + 1)) * (g + g.T)
    return float(b[-1]), float(np.sqrt((q @ s @ q)[-1, -1] * len(y) / (len(y) - A.shape[1])))


out['stability'] = {}; y7 = L.ahead(px.c, 7)
for k in L.RISK['G4'] + ('p1', 'p2', 'p3', 'p4'):
    x = real[k] / real[k][W].std(); out['stability'][k] = {}
    for g in [*range(2016, 2027), 'all']:
        q = (W if g == 'all' else yr == g) & np.isfinite(ly if k[0] == 's' else y7); q &= t < X.END
        b, s = coef(np.c_[B, x][q] if k[0] == 's' else x[q][:, None], ly[q] if k[0] == 's' else 100 * y7[q], 7 if k[0] == 's' else 12); out['stability'][k][g] = [round(b, 4), round(1.96 * s, 4)]
    say(k, ' '.join(f"{g}:{v[0]:+.2f}{'*' if abs(v[0]) > v[1] else ''}" for g, v in out['stability'][k].items()))

# ------------------------------------------------ 5-minute realized variance
if sim:
    rv, rt = px.var * np.exp(np.random.default_rng(1).normal(0, .1, len(t))), t
else:
    z = np.load(X.ROOT.parent / 'shared-data/btc-5min.npz'); c = np.log(z['close']); ts = z['ts'].astype('int64'); ts = ts // (1000 if ts[0] > 1e11 else 1); d = ts // 86400
    r = np.r_[c[0] - np.log(z['open'][0]), np.diff(c)]; rt = np.unique(d); assert (np.diff(rt) == 1).all() and (np.bincount(d - d[0]) == 288).all(); rv = np.maximum(np.bincount(d - d[0], r * r), 1e-7)
out['rv_days'] = [X.day(rt[0]), X.day(rt[-1])]

# ------------------------------------------------ 4 event days
skip = lambda x: X.day(x)[:7] in ('2013-10', '2025-10', '2025-11', '2025-12', '2026-01', '2026-02'); out['events'] = {}
for lab, v, vt in (('Garman-Klass', px.var, t), ('5-minute', rv, rt)):
    lv = dict(zip(vt.tolist(), np.log(v))); out['events'][lab] = {}
    for k in ('fomc', 'cpi', 'jobs'):
        E = set(cal[k]) - {L.CANCELLED[0]}; rows = []
        for x in sorted(E):
            near = [x + j for j in (-14, -7, 7, 14) if x + j not in E and x + j in lv]
            if x in lv and len(near) >= 2 and not (k != 'fomc' and skip(x)):
                rows.append((int(X.day(x)[:4]), lv[x] - np.mean([lv[j] for j in near])))
        q = pd.DataFrame(rows, columns=['y', 'd']); res = {}
        for g, w in [*q.groupby('y').d, ('2016-2019', q[q.y.between(2016, 2019)].d), ('2020-2022', q[q.y.between(2020, 2022)].d), ('2023-2026', q[q.y >= 2023].d), ('all', q.d)]:
            n = len(w); se = w.std(ddof=1) / np.sqrt(n) * stats.t.ppf(.975, n - 1) if n > 1 else np.nan; res[str(g)] = [n, *(round(100 * float(np.expm1(x / 2)), 1) for x in (w.mean(), w.mean() - se, w.mean() + se))]
        out['events'][lab][k] = res; say(lab, k, 'change of daily volatility in %, [n, mean, low, high]', {g: res[g] for g in list(res)[-4:]})

# ------------------------------------------------ side results
side = {}


def run_all(lab, T, tt=t):
    E = {n: X.evaluate(x, tt, n) for n, x in T.items()}; X.verdicts(E); side[lab] = {n: {g: {k: r[k] for k in ('gain_rule', 'gain_present', 'p_rules', 'p_all', 'worst_rule', 'below_rules') if k in r} for g, r in e['models'].items()} for n, e in E.items()}
    say('\n' + lab); [say(' ', n, g, 'rule', fmt(r['gain_rule']), 'present', fmt(r['gain_present']) if 'gain_present' in r else '-', f"p {r['p_rules']:.3f} {r['p_all']:.3f}") for n, e in E.items() for g, r in e['models'].items()]


run_all('rolling window of 1461 days', X.compute(raw, cal, px, window=L.BASE_WINDOW))
late = {**raw, **{k: (raw[k][0], raw[k][1], raw[k][2] + 1) for k in ('y2', 'y10', 'r10')}}
run_all('yields one day later', X.compute(late, cal, px, which=('G2', 'G4', 'P2', 'P4')))
if not sim:
    old, n = R.first_published(X.ROOT / 'data', raw); side['replaced stress values'] = n
    run_all('stress index as first published', X.compute({**raw, 'fsi': old}, cal, px, which=('G1', 'P3')))
    run_all('high of 2011-11-25 capped', X.compute(raw, cal, X.bitstamp(True)))
i = np.searchsorted(t, rt); q = X.Px(rt, px.o[i], px.h[i], px.low[i], px.c[i]); q.var = rv; q.ret = px.ret[i]
T = X.compute(raw, cal, q, price=False); run_all('5-minute variance', {k: T[k] for k in ('S1', 'S7')}, rt)
out['side'] = side; json.dump(out, open(sys.argv[1], 'w'), indent=1); say('done', round(time.time() - a0), 's')
