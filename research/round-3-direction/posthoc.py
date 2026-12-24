"""After run 1: descriptions only. Nothing here is a test of the protocol and nothing changes a verdict.

1. Standard error of the trading gain (the protocol asked for the gain as a plausibility check).
2. Miner revenue (T4): how much of the loss falls on the 14 days before a halving.
3. Lean edge of the momentum candidates by calendar year.
usage: posthoc.py <data dir> <out json>
"""
import json
import sys
import warnings

import numpy as np
import pandas as pd

import lib
import panel
import run

warnings.filterwarnings('ignore')
raw = panel.load(sys.argv[1], lambda *a: None)
F, parts = run.forecasts(raw)
days = raw['dates']
ex, btc = parts['ex'], parts['btc']
out = dict(note='descriptive, computed after run 1; no verdict depends on it')

# 1. trading gain with a Newey-West standard error
c = btc['c']
r = np.r_[c[1:] - c[:-1], np.nan]
out['trade'] = []
print('TRADING GAIN net of 10 bp, percentage points per year, with one standard error (Newey-West), test years pooled')
for h in lib.HORIZONS:
    d = parts['D'][h]
    for k in lib.CANDS:
        per = run.periods(days, h, k7=(k == 'K7'))
        T = np.r_[per['A'], per['B']]
        p, b = d['p'][k], d['b']
        ind = pd.Series(np.where(np.isfinite(p) & np.isfinite(b), (p >= b).astype(float), np.nan))
        pos = ind.rolling(h, min_periods=h).mean().to_numpy()
        dp = np.abs(np.r_[np.nan, np.diff(pos)])
        i = T[np.isfinite(pos[T]) & np.isfinite(r[T]) & np.isfinite(dp[T])]
        g = ((pos[i] - pos[i].mean()) * r[i] - 0.001 * dp[i]) * 36500
        m, se, _ = lib.nw(g, max(h, 4))
        hold = float(np.mean(r[i]) * 36500)
        out['trade'].append(dict(h=h, cand=k, net10=float(m), se=float(se), n=int(len(i)), first=days[i[0]], buy_and_hold_pp_per_year=hold, mean_position=float(pos[i].mean())))
        print(f'  {h:2d} days {k}: {m:+6.1f} +- {se:4.1f}   (n {len(i)}, from {days[i[0]]}, mean position {pos[i].mean():.2f}, holding all the time {hold:+.1f})')

# 2. T4 and the halvings
hv = [days[int(np.argmax(ex['height'] >= hh))] for hh in (420000, 630000, 840000)]
print('\nHALVINGS in the data:', hv)
out['t4'] = dict(halvings=hv, rows=[])
for nm, (y, R, C) in zip(('BTC', 'USD'), parts['T4']):
    L = {k: (y - v) ** 2 for k, v in {**R, **C}.items()}
    ok = np.all([np.isfinite(v) for v in L.values()], 0)
    per = run.periods(days, 14, dev_start='2014-01-01')
    T = np.r_[per['A'], per['B']]
    T = T[ok[T]]
    idx = {d: i for i, d in enumerate(days)}
    near = np.zeros(len(days), bool)
    for d in hv:
        near[idx[d] - 14: idx[d] + 1] = True  # origins whose 14-day target contains the halving day
    for k in ('M2', 'M3'):
        for q in R:
            tot_r, tot_m = L[q][T].sum(), L[k][T].sum()
            w = T[near[T]]
            o = T[~near[T]]
            row = dict(unit=nm, cand=k, rule=q, days_near=int(len(w)), share_of_rule_loss_near=float(L[q][w].sum() / tot_r), share_of_model_loss_near=float(L[k][w].sum() / tot_m),
                       gain_all=float(1 - tot_m / tot_r), gain_without_those_days=float(1 - L[k][o].sum() / L[q][o].sum()),
                       gain_without_A=float(1 - L[k][o[o < idx['2023-01-01']]].sum() / L[q][o[o < idx['2023-01-01']]].sum()), gain_without_B=float(1 - L[k][o[o >= idx['2023-01-01']]].sum() / L[q][o[o >= idx['2023-01-01']]].sum()))
            out['t4']['rows'].append(row)
            print(f"  T4 {nm} {k} against '{q}': {len(w)} of {len(T)} origins have a halving in the target; they carry {100 * row['share_of_rule_loss_near']:.0f}% of the rule's loss and {100 * row['share_of_model_loss_near']:.0f}% of the model's; gain all days {100 * row['gain_all']:.1f}%, without them {100 * row['gain_without_those_days']:.1f}% (A {100 * row['gain_without_A']:.1f}%, B {100 * row['gain_without_B']:.1f}%)")

# 3. momentum by year
print('\nLEAN EDGE by calendar year of the origin, 7 days, points (mean of sign(p-b) x (y-b)); and the 7-day up share')
out['years'] = {}
d = parts['D'][7]
yr = np.array([int(x[:4]) for x in days])
for k in ('K1', 'K2', 'K8'):
    p, b, y = d['p'][k], d['b'], d['y']
    okk = np.isfinite(p) & np.isfinite(b) & np.isfinite(y)
    row = {}
    for Y in range(2014, 2027):
        i = np.where(okk & (yr == Y))[0]
        row[Y] = round(float(100 * np.mean(np.sign(p[i] - b[i]) * (y[i] - b[i]))), 1)
    out['years'][k] = row
    print(' ', k, row)
json.dump(out, open(sys.argv[2], 'w'), indent=1)
