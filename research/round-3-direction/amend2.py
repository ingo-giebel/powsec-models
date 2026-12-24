"""Amendment 2 (after run 1): add the rules that look only at the last 365 days. Models and forecasts are those of run 1.

usage: amend2.py <data dir> <results.json of run 1> <out json>
"""
import json
import sys
import warnings

import numpy as np

import lib
import panel
import run

warnings.filterwarnings('ignore')
log = lambda *a: print(*a, flush=True)
raw = panel.load(sys.argv[1], lambda *a: None)
F, parts = run.forecasts(raw)
R1 = json.load(open(sys.argv[2]))
days = raw['dates']
ex = parts['ex']
n = len(days)
dow = ex['dow']
weekend = np.isin((dow + 1) % 7, (5, 6))  # type of the target day of origin t
out = dict(note='amendment 2, computed after run 1; run 1 stays the decisive record')

# (a) direction, 1 day: frequency of the last 365 known days with the same weekday type
d = parts['D'][1]
y, b, b365 = d['y'], d['b'], d['b365']
bw = np.full(n, np.nan)
for t in range(366, n):
    past = np.arange(t - 365, t)  # origins whose 1-day target is known at t
    g = past[(weekend[past] == weekend[t]) & np.isfinite(y[past])]
    if len(g) >= 50:
        bw[t] = np.clip(y[g].mean(), 0.01, 0.99)
out['direction_1d'] = []
log('DIRECTION, 1 day, with the added constant guess "last 365 days, same weekday type"')
log('cand | Brier model, past, last 365, last 365 weekday type, hindsight (A) | the same (B) | gain vs best constant: run 1 A/B -> amended A/B | lower in both halves: run 1 -> amended')
for k in lib.CANDS:
    p = d['p'][k]
    per = run.periods(days, 1, k7=(k == 'K7'))
    ok = np.isfinite(p) & np.isfinite(y) & np.isfinite(b) & np.isfinite(b365) & np.isfinite(bw)
    row = dict(cand=k)
    old = next(r for r in R1['direction'] if r['h'] == 1 and r['cand'] == k)
    for nm in ('A', 'B'):
        i = per[nm][ok[per[nm]]]
        q = y[i].mean()
        bs = dict(model=np.mean((p[i] - y[i]) ** 2), half=0.25, past=np.mean((b[i] - y[i]) ** 2), last365=np.mean((b365[i] - y[i]) ** 2), last365_weekday=np.mean((bw[i] - y[i]) ** 2), hindsight=q * (1 - q))
        row[nm] = dict(n=int(len(i)), brier={kk: float(v) for kk, v in bs.items()}, gain_vs_best_constant=float(1 - bs['model'] / min(v for kk, v in bs.items() if kk != 'model')),
                       gain_run1=old['periods'][nm]['gain_vs_best_constant'], best=min((kk for kk in bs if kk != 'model'), key=lambda kk: bs[kk]))
    row['lower_both_run1'] = old['lower_brier_both_halves']
    row['lower_both_amended'] = bool(row['A']['gain_vs_best_constant'] > 0 and row['B']['gain_vs_best_constant'] > 0)
    row['pass_run1'], row['pass_amended'] = old['pass_all'], bool(old['pass_all'] and row['lower_both_amended'])
    out['direction_1d'].append(row)
    fb = lambda nm: ' '.join(f"{row[nm]['brier'][kk]:.5f}" for kk in ('model', 'past', 'last365', 'last365_weekday', 'hindsight'))
    log(f"{k} | {fb('A')} | {fb('B')} | {100 * row['A']['gain_run1']:+.2f}/{100 * row['B']['gain_run1']:+.2f} -> {100 * row['A']['gain_vs_best_constant']:+.2f}/{100 * row['B']['gain_vs_best_constant']:+.2f} | {row['lower_both_run1']} -> {row['lower_both_amended']}")

# (b) T1 with the two one-year rules
y1, Ru, C = parts['T1']
s = np.r_[np.nan, y1[:-1]]  # span of day t
kind = np.where(dow == 5, 1, np.where(dow == 6, 1, 0))  # weekend day or not, of the span's own day
nxt_kind = weekend.astype(int)
m365 = np.full(n, np.nan)
m365w = np.full(n, np.nan)
for t in range(365, n):
    w = np.arange(t - 364, t + 1)  # spans of the last 365 days, all known at the close of day t
    v = s[w]
    okv = np.isfinite(v)
    if okv.sum() >= 300:
        m365[t] = np.median(v[okv])
        g = okv & (kind[w] == nxt_kind[t])
        if g.sum() >= 50:
            m365w[t] = np.median(v[g])
Ru2 = {**Ru, 'last 365 days median': m365, 'last 365 days median, weekday type': m365w}
L = {k: np.abs(y1 - v) for k, v in {**Ru2, **C}.items()}
rows = run.judge('T1 span tomorrow', 1, days, L, list(Ru2), list(C), '2014-01-01', log, 'points')
old = {r['cand']: r for r in R1['targets'] if r['target'] == 'T1 span tomorrow'}
p_new = []
for r in R1['targets']:
    if r['target'] == 'T1 span tomorrow':
        p_new.append(next(x['p'] for x in rows if x['cand'] == r['cand']))
    else:
        p_new.append(r['p'])
hp = lib.holm(p_new)
out['targets'] = []
log('\nOTHER TARGETS with the amended T1 rules (all 16 tests, Holm recomputed)')
log('target | cand | Holm run 1 -> amended | verdict run 1 -> amended')
for r, h_ in zip(R1['targets'], hp):
    row = dict(target=r['target'], cand=r['cand'], holm_run1=r['holm'], holm_amended=float(h_), pass_run1=r['pass'])
    if r['target'] == 'T1 span tomorrow':
        x = next(x for x in rows if x['cand'] == r['cand'])
        row.update(gain_amended=x['gain'], best_rule_amended=x['best_rule'], loss_amended=x['loss'], best_rule_loss_amended=x['best_rule_loss'], pooled_amended=x['pooled'], p_amended=x['p'], p_against=x['p_against'], rules=x['rules'], n=x['n'],
                   pass_amended=bool(x['gain']['A'] > 0 and x['gain']['B'] > 0 and h_ < 0.05))
        log(f"  T1 {r['cand']}: n {x['n']}; gain dev/A/B run 1 {100 * r['gain']['dev']:+.2f}/{100 * r['gain']['A']:+.2f}/{100 * r['gain']['B']:+.2f} -> amended {100 * x['gain']['dev']:+.2f}/{100 * x['gain']['A']:+.2f}/{100 * x['gain']['B']:+.2f}; best rule {x['best_rule']}; pooled {x['pooled']['loss']:.4f} vs {x['pooled']['best_rule_loss']:.4f} ({x['pooled']['best_rule']}); p {r['p']:.4f} -> {x['p']:.4f} (against {x['p_against']})")
        log('     rule losses A: ' + ', '.join(f'{k} {v:.4f}' for k, v in x['rules']['A'].items()))
        log('     rule losses B: ' + ', '.join(f'{k} {v:.4f}' for k, v in x['rules']['B'].items()))
    else:
        row['pass_amended'] = bool(r['lower_both_halves'] and h_ < 0.05)
    out['targets'].append(row)
    log(f"{r['target']} | {r['cand']} | {r['holm']:.4f} -> {h_:.4f} | {'PASS' if r['pass'] else 'fail'} -> {'PASS' if row['pass_amended'] else 'fail'}")
json.dump(out, open(sys.argv[3], 'w'), indent=1, default=float)
