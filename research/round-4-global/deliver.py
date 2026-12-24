"""Build results.json, failures.json and failures-table.md from the kept outputs. No new estimates except one look at 2020-03-11."""
import json
import numpy as np
import raw as R, run as X
from pathlib import Path
O = X.ROOT; r1, dg, ph = (json.load(open(O / f)) for f in ('results-run1.json', 'diagnosis.json', 'posthoc.json'))
raw, cal = R.load(O / 'data'); px = X.bitstamp(); T = X.compute(raw, cal, px, price=False)
i = R.iso('2020-03-11') - px.t[0]; vol = lambda v: round(100 * float(np.sqrt(v[i])), 2)
look = {n: {'actual': vol(T[n]['y']), 'present': vol(T[n]['present']), **{g: vol(v) for g, v in T[n]['models'].items()}} for n in ('S1', 'S7')}; print('daily volatility % for origin 2020-03-11', look)
s = dg['stability']; sg = lambda k: f"{sum(v[0] > 0 for y, v in s[k].items() if y != 'all')} of 11"
names = dict(S1='swing, 1 day', S7='swing, 7 days', Q1='90% range, 1 day', F7='fall of 10% in 7 days', C1='price change, 1 day', C7='price change, 7 days', C30='price change, 30 days', D1='direction, 1 day', D7='direction, 7 days', D30='direction, 30 days')
cn = dict(G1='financial stress', G2='rates and dollar', G3='calendar', G4='all, shrunk', P1='liquidity', P2='real yield and dollar', P3='stress change', P4='all, shrunk'); sp = ph['spring 2020']
rows = []
for n, e in r1['tests'].items():
    for g, m in e['models'].items():
        a = None
        if g == 'G1' and n in ('S1', 'Q1'): z = sp[n + ' G1']; why = f"No stable link: the yearly coefficient of the stress level is positive in {sg('s1')} years. " + ('Almost all of' if n == 'S1' else 'More than half of') + f" the loss falls on spring 2020; without it the gain is {z['gain_without']:+.1f}%, not significant"; how = 'measured (yearly coefficients; spring 2020 left out)'
        elif g == 'G1': why = f"The yearly coefficient of the stress level changes its sign (positive in {sg('s1')} years), and values without publication delay do not help either"; how = 'measured (yearly coefficients; hindsight ladder, step b)'
        elif g == 'G2': why = f"Moves in yields and the dollar say nothing stable about later swings: positive coefficient in {sg('s3')} years (2-year), {sg('s4')} (10-year), {sg('s5')} (dollar)"; how = 'measured (yearly coefficients)'
        elif g == 'G3': ev = dg['events']['Garman-Klass']['fomc']; why = f"The extra swing on event days does not last: on FOMC days {ev['2016-2019'][1]:+.0f}% (2016-2019), {ev['2020-2022'][1]:+.0f}% (2020-2022), {ev['2023-2026'][1]:+.0f}% (since 2023)"; how = 'measured (event days)'
        elif g == 'G4': why = 'Shrinkage keeps the damage small, but there is no stable signal to keep'; how = 'measured (yearly coefficients), link to this result is a guess'
        else:
            k = {'P1': ('p1',), 'P2': ('p2', 'p3'), 'P3': ('p4',), 'P4': ('p1', 'p2', 'p3', 'p4')}[g]; c = dg['ladder'][n]['b no delay']['AB']
            why = f"The slope on the later 7-day return changes its sign (positive in {', '.join(sg(x) for x in k)} years)" + (f"; without publication delay the gain is {c:+.1f}% for real yield, dollar and stress together" if g != 'P1' else ''); how = 'measured (yearly slopes' + ('; hindsight ladder, step b)' if g != 'P1' else ')')
        gp = m.get('gain_present'); f = lambda x: None if x is None else {p: round(x[p], 2) for p in ('A', 'B', 'AB')}
        rows.append(dict(target=n, target_name=names[n], candidate=g, candidate_name=cn[g], gain_vs_best_rule_percent=f(m['gain_rule']), gain_vs_present_model_percent=f(gp), p_raw_all_opponents=m['p_all'], p_raw_rules_only=m['p_rules'], p_holm40_all_opponents=m['holm_all'], p_holm40_rules_only=m['holm_rules'],
                         smallest_detectable_gain_percent=dict(against='present model' if gp else m['worst_rule'], at_5_percent=round((m.get('mde_present') or m['mde_rule'])[0], 2), at_holm_bound=round((m.get('mde_present') or m['mde_rule'])[1], 2)), verdict=m['verdict'], reason=why + '.', reason_basis=how))
not_run = [dict(attempt='Inflation and jobs dates from the statistics office BLS; oil price from EIA', cause='HTTP 403, not worked around. Dates taken from the yearly OMB schedule instead'),
           dict(attempt='Series from FRED or ALFRED, among them vintages', cause='terms forbid use for training a system'), dict(attempt='VIX from Cboe', cause='terms could not be read'),
           dict(attempt='Daily policy uncertainty and geopolitical risk', cause='terms allow use, but recent values are revised and the current file does not show what was known at the time'),
           dict(attempt='Fed broad dollar index', cause='old values are recalculated and it appears weekly; the ECB rate of the euro was used'), dict(attempt='ECB stress index CISS (euro area, US, China)', cause='second measure of the same thing; left out to keep the family at 40')]
json.dump(dict(family=40, passed=0, rows=rows, not_run=not_run), open(O / 'failures.json', 'w'), indent=1)
json.dump(dict(first_run='results-run1.json', family=40, verdicts={f"{r['target']} {r['candidate']}": r['verdict'] for r in rows}, **r1, diagnoses={k: v for k, v in dg.items() if k != 'side'}, side_results=dg['side'], follow_up_after_the_run=ph, look_ahead_check=json.load(open(O / 'checks.json')), origin_2020_03_11_daily_volatility_percent=look), open(O / 'results.json', 'w'), indent=1)
L = ['# All 40 tests of lane G', '', 'Gain = reduction in loss in %, A / B / A+B. Detectable = smallest true gain found with 80% probability at one-sided 5%, before correction, against the present model (risk) or the rule with the largest p (price). All Holm p for "better" are 1.00. Every verdict is "failed". Reasons with their basis are in `failures.json`.', '', '| Target | Candidate | Against best rule | Against present model | p | p, rules only (Holm) | Detectable |', '|---|---|---:|---:|---:|---:|---:|']
assert all(r['verdict'] == 'failed' and r['p_holm40_all_opponents'] > .995 for r in rows)
tri = lambda x: '-' if x is None else ' / '.join(f'{v:+.1f}' for v in x.values())
for r in rows: L.append(f"| {r['target']} {r['target_name']} | {r['candidate']} {r['candidate_name']} | {tri(r['gain_vs_best_rule_percent'])} | {tri(r['gain_vs_present_model_percent'])} | {r['p_raw_all_opponents']:.3f} | {r['p_raw_rules_only']:.3f} ({r['p_holm40_rules_only']:.2f}) | {r['smallest_detectable_gain_percent']['at_5_percent']:.1f} |")
(O / 'failures-table.md').write_text('\n'.join(L) + '\n'); print(len(rows), {r['reason'] for r in rows})
