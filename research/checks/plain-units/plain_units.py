"""Average misses in plain units, computed with the functions of the public program (programs/python/forecast.py).
Also: the typical-day version of the swing forecasts against every rule, the first choice of swing model on both
exchanges, and the count of tests. Everything about the typical-day version was done after the results were known."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
sys.path.insert(0, '../../../../repository/programs/python')
import forecast as f
R = Path('../../../..')
END = '2026-12-22'
h = json.loads((R / 'forecast-models/history/coinbase-to-now.json').read_text())
b = json.loads((R / 'forecast-models/round2/bitstamp.json').read_text())
CB = f.Market({d: tuple(v[k] for k in ('open', 'high', 'low', 'close')) for d, v in h.items() if d <= END})
BS = f.Market({d: tuple(v[:4]) for d, v in b.items() if f.START <= d <= END})
LONG = f.Market({d: tuple(v[:4]) for d, v in b.items() if f.BITSTAMP_START <= d <= END})
print('2017-04-15 low, Coinbase series:', round(float(np.exp(CB.low[CB.days.index('2017-04-15')])), 2))
P = {'2016-2022': ('2016-07-01', '2022-12-31'), '2023-2026': ('2023-01-01', END)}
out = {}


def avg(v): return round(float(v), 4)


for name, m in (('coinbase', CB), ('bitstamp', BS)):
    for hz in (1, 7):
        n = len(m.days); F = m.volatility(hz, range(120, n)); y = f.later_mean(m.var, hz); sd = 100 * np.sqrt(y)
        rules = [k for k in F if k != 'model']
        # typical-day version: the same regression without half the error variance; rules times their median past ratio
        s = pd.Series(m.var); t_ = (m.weekday + 1) % 7; loss = np.minimum(m.ret, 0)
        X = [np.log(m.var), np.log(s.rolling(7).mean()), np.log(s.rolling(30).mean())] + ([(t_ == d).astype(float) for d in (5, 6, 0)] if hz == 1 else []) + [loss, pd.Series(loss).rolling(7).sum()]
        X = np.column_stack(X); ly = np.log(y); typ = np.full(n, np.nan)
        for t in range(120, n):
            a = np.arange(f.FIRST_WINDOW, t - hz + 1); c = f.least_squares(X[a], ly[a]); typ[t] = np.exp(c[0] + X[t] @ c[1:])
        T = {}
        for k in rules:
            q = np.log(y / F[k]); T[k] = np.full(n, np.nan)
            for t in range(200, n): T[k][t] = F[k][t] * np.exp(np.nanmedian(q[120:t - hz + 1]))
        spans = P | {str(j): (f'{j}-01-01', f'{j}-12-31' if j < 2026 else END) for j in range(2017, 2027)}
        for pn, (a, z) in spans.items():
            d = np.arange(m.days.index(a), m.days.index(z) - hz + 1)
            A = {k: np.abs(sd - 100 * np.sqrt(F[k]))[d] for k in F}; best = min(rules, key=lambda k: A[k].mean())
            tm = np.abs(sd - 100 * np.sqrt(typ))[d]; B = {k: np.abs(sd - 100 * np.sqrt(T[k]))[d] for k in rules} | {k + ' (as is)': A[k] for k in rules}
            bt = min(B, key=lambda k: B[k].mean())
            r = dict(rule=best, rule_miss=avg(A[best].mean()), model_miss=avg(A['model'].mean()), typical_rule=avg(min(np.median(A[k]) for k in rules)), typical_model=avg(np.median(A['model'])),
                     level_model=avg((100 * np.sqrt(F['model'][d]) - sd[d]).mean()), level_rule=avg((100 * np.sqrt(F[best][d]) - sd[d]).mean()), mean=avg(sd[d].mean()),
                     day_rule=bt, day_rule_miss=avg(B[bt].mean()), day_model_miss=avg(tm.mean()), day_gain=round(100 * (1 - tm.mean() / B[bt].mean()), 1),
                     day_p=max(f.p_better(B[k] - tm, hz) for k in B))
            out[f'{name} swing {hz} {pn}'] = r; print(name, hz, pn, r)
    # range: coverage and width; first choice of swing model
    F1 = m.volatility(1, range(120, len(m.days))); q = f.price_range(m.close, F1['model'], m.weekday, range(250, len(m.days))); r = np.r_[np.diff(m.close), np.nan]
    s = pd.Series(m.var); t_ = (m.weekday + 1) % 7; X = np.column_stack([np.log(m.var), np.log(s.rolling(7).mean()), np.log(s.rolling(30).mean())] + [(t_ == d).astype(float) for d in (5, 6, 0)])
    ly = np.log(f.later_mean(m.var, 1)); v2 = np.full(len(r), np.nan)
    for t in range(120, len(r)):
        a = np.arange(f.FIRST_WINDOW, t); c = f.least_squares(X[a], ly[a]); e = ly[a] - c[0] - X[a] @ c[1:]; v2[t] = np.exp(c[0] + X[t] @ c[1:] + e.var(ddof=len(c)) / 2)
    v5 = np.exp((np.log(v2) + np.log(F1['model']) + np.log(F1['30-day mean, weekday'])) / 3); q5 = f.price_range(m.close, v5, m.weekday, range(250, len(r)))
    we = np.isin((m.weekday + 1) % 7, (5, 6)); ev = (np.abs(np.expm1(r)) >= f.MOVE).astype(float)

    def move(var):
        x = np.log(var); p = np.full(len(r), np.nan)
        for t in range(250, len(r)):
            k = np.arange(t); k = k[np.isfinite(x[k])]; mu, sg = x[k].mean(), x[k].std()
            p[t] = LogisticRegression(C=1.0).fit(((x[k] - mu) / sg)[:, None], ev[k]).predict_proba([[(x[t] - mu) / sg]])[0, 1]
        return p
    base = {'all': np.full(len(r), np.nan), 'allw': np.full(len(r), np.nan)}
    for t in range(250, len(r)): k = np.arange(t); base['all'][t] = ev[k].mean(); base['allw'][t] = ev[k[we[k] == we[t]]].mean()
    for pn, (a, z) in P.items():
        d = np.arange(m.days.index(a), m.days.index(z))
        print(name, 'range', pn, {k: f"cov {100 * np.mean((r[d] >= v[d, 0]) & (r[d] <= v[d, 1])):.1f} width {100 * np.mean(v[d, 1] - v[d, 0]):.2f}" for k, v in q.items()})
    d = np.arange(m.days.index('2016-07-01'), m.days.index('2022-12-31'))
    for label, qq, var in (('reported', q, F1['model']), ('first choice', q5, v5)):
        L = {k: np.array([f.pinball(x, w) for x, w in zip(r, v)]) for k, v in qq.items() if k not in f.YEAR_RULES}; c1 = f.compare(L, d, 1)
        c2 = f.compare({k: (v - ev) ** 2 for k, v in base.items()} | {'model': (move(var) - ev) ** 2}, d, 1)
        print(name, label, 'range', round(c1['error_reduction_percent'], 2), c1['p_value'], '| 4% move', round(c2['error_reduction_percent'], 2), c2['p_value'])

cm = {x['time'][:10]: (float(x['FeeTotNtv']), float(x['BlkCnt'])) for x in json.loads((R / 'forecast-models/round2/cm.json').read_text()) if x['FeeTotNtv']}
fee, cnt = np.array([cm[d] for d in LONG.days]).T
for hz in (1, 7):
    F = f.fee_forecasts(LONG, fee, cnt, hz, range(500, len(LONG.days))); y = np.log(f.later_mean(fee, hz)); rules = [k for k in F if k != 'model']
    for pn, (a, z) in ({'2019-2026': ('2019-01-01', END), '2019-2022': ('2019-01-01', '2022-12-31'), '2023-2026': ('2023-01-01', END), '2025-2026': ('2025-01-01', END)} | {str(j): (f'{j}-01-01', f'{j}-12-31' if j < 2026 else END) for j in range(2019, 2027)}).items():
        d = np.arange(LONG.days.index(a), min(LONG.days.index(z), len(LONG.days) - 1 - hz) + 1); A = {k: np.abs(np.exp(F[k]) - np.exp(y))[d].mean() for k in F}; S = {k: ((F[k] - y) ** 2)[d].mean() for k in F}
        g = min(rules, key=A.get); out[f'fees {hz} {pn}'] = dict(rule=g, rule_miss=avg(A[g]), model_miss=avg(A['model']), gains={k: round(100 * (1 - S['model'] / S[k]), 1) for k in rules}, mean_fees=round(float(np.exp(y)[d].mean()), 2))
        print('fees', hz, pn, out[f'fees {hz} {pn}'])
json.dump(out, open(Path(__file__).with_name('plain_units.json'), 'w'), indent=1, default=float)


def ps(o):
    if isinstance(o, dict): return sum((1 if isinstance(v, (int, float)) else len(v)) if k == 'p' and v is not None and not isinstance(v, str) else ps(v) for k, v in o.items())
    return sum(map(ps, o)) if isinstance(o, list) else 0


s0 = json.loads((R / 'forecast-study/results.json').read_text()); s1 = json.loads((R / 'forecast-models/results.json').read_text()); s2 = json.loads((R / 'forecast-models/round2/results2.json').read_text())
r3 = json.loads((R / 'forecast-models/round3-direction/results.json').read_text())
first = sum(1 for k in 'ABCDE' for r in s0[k] if r.get('p') is not None and r.get('period') == 'primary') + 1
print('planned tests:', dict(first_comparison=first, first_plan=ps(s1['rows']) + ps(s1['D']), second_plan=len(json.loads((R / 'forecast-models/confirmation-coinbase.json').read_text())['holm']), second_group=len(s2), round3a=2 * len(r3['direction']), round3a_targets=len(r3['targets']), coins=8, adaptive=3))
