"""Markdown tables for REPORT.md from results.json and posthoc.json (no computation beyond formatting)."""
import json, sys
R = json.load(open(sys.argv[1])); P = json.load(open(sys.argv[2]))
NAME = dict(K1='K1 momentum', K2='K2 momentum by state', K3='K3 Coinbase-Bitstamp gap', K4='K4 funding (Bybit)', K5='K5 stablecoin growth', K6='K6 exchange net flow', K7='K7 implied vs realized', K8='K8 combination')
tr = {(t['h'], t['cand']): t for t in P['trade']}
f = lambda v, d=2: 'n/a' if v is None else f'{100 * v:+.{d}f}'
print('| Days | Candidate | Brier gain A / B, % | Edge, points | p | Holm p | Confident days A / B | Edge there | p there | Ether | Net gain, pp/yr |')
print('|---:|---|---:|---:|---:|---:|---:|---:|---:|---|---:|')
for r in R['direction']:
    A, B = r['periods']['A'], r['periods']['B']
    t = tr[(r['h'], r['cand'])]
    e = r['ether']
    print(f"| {r['h']} | {NAME[r['cand']]}{' (dev)' if r.get('dev_winner') else ''} | {f(A['gain_vs_best_constant'])} / {f(B['gain_vs_best_constant'])} | {f(r['lean_edge_pooled'], 1)} | {r['p_all']:.3f} | {r['holm_all']:.2f} | {A['n_conf']} / {B['n_conf']} | {f(r.get('conf_edge_pooled'), 1)} | {'n/a' if r.get('p_conf') is None else '%.3f' % r['p_conf']} | {'same' if e['stat'] > 0 else 'opposite'} | {t['net10']:+.0f} ± {t['se']:.0f} |")
print()
print('| Target | Candidate | Loss, model vs best rule | Gain dev / A / B, % | p | Holm p | Verdict |')
print('|---|---|---|---:|---:|---:|---|')
for r in R['targets']:
    g = r['gain']
    pl = r.get('plain')
    extra = f"; median miss {pl['median_abs_pct_model']:.1f}% vs {pl['median_abs_pct_rule']:.1f}%" if pl else ''
    print(f"| {r['target']} | {r['cand']}{' (dev)' if r['dev_winner'] else ''} | {r['pooled']['loss']:.4g} vs {r['pooled']['best_rule_loss']:.4g} ({r['pooled']['best_rule']}){extra} | {100 * g['dev']:+.1f} / {100 * g['A']:+.1f} / {100 * g['B']:+.1f} | {r['p']:.4f} | {r['holm']:.3f} | {'**pass**' if r['pass'] else 'fail'} |")
print()
print('MDE lean edge (5% uncorrected, Holm bound), points:')
for h in (1, 7, 30):
    v = [r['mde_lean_edge'] for r in R['direction'] if r['h'] == h]
    print(h, 'min %.1f max %.1f | holm min %.1f max %.1f' % (100 * min(x[0] for x in v), 100 * max(x[0] for x in v), 100 * min(x[1] for x in v), 100 * max(x[1] for x in v)))
print('passes direction:', sum(r['pass_all'] for r in R['direction']), sum(r['pass_conf'] for r in R['direction']), 'lower Brier both halves:', [(r['h'], r['cand']) for r in R['direction'] if r['lower_brier_both_halves']], 'conf hit both halves:', [(r['h'], r['cand']) for r in R['direction'] if r['conf_hit_both_halves']])
print('calls down share >0:', [(r['h'], r['cand'], round(r['periods']['A']['calls_down'], 3), round(r['periods']['B']['calls_down'], 3)) for r in R['direction'] if r['periods']['A']['calls_down'] + r['periods']['B']['calls_down'] > 0])
for r in R['direction']:
    if r['cand'] in ('K1', 'K2') and r['h'] == 7:
        print(r['cand'], {k: (v.get('hit_call'), v.get('hit_best_constant'), v.get('conf_hit'), v.get('conf_best_constant'), v['brier']) for k, v in r['periods'].items() if 'brier' in v}, r['ether'])
