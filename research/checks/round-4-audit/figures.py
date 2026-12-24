import json,subprocess,math
from pathlib import Path
repo='../../repository'
def git(f):return json.loads(subprocess.check_output(['git','-C',repo,'show','858af02:'+f]))
def get(f):return json.loads(Path('../'+f+'.json').read_text())
doc=git('paper/figures/inputs/other-models.json');table={(q['group'],q['target'],q['candidate']):q for q in doc['tests']};assert len(table)==63
pvals=[]
for lane,group in zip(('neural','risk','global'),('networks','risk models','economic data')):
 for r in get(lane+'/failures')['rows']:
  if not r.get('in_family_of_16',True) or not r.get('chosen_on_development_years',True):continue
  q=table.pop((group,r['target'],r['candidate']));p=r.get('raw_p_better',r.get('p_raw_all_opponents'));pvals.append((p,q));assert round(p,4)==q['p'];s=r.get('gain_vs_best_rule_percent',r.get('gain_against_best_rule'));g=r.get('gain_vs_present_percent',r.get('gain_vs_present_model_percent',r.get('gain_against_present_model'))) or s;ab='A+B' if 'A+B' in g else 'AB';assert [round(x,2) for x in [g['A'],g['B'],g[ab],s[ab]]]==[q[k] for k in ['gain_2020_2022','gain_2023_2026','gain','gain_against_best_rule']]
  if lane=='neural' and r['target'].startswith('S'):print(r['target'],r['smallest_detectable_gain_vs_present_percent'])
  if r['target'] in ['C30','D7']:print(r['target'],r['smallest_detectable_gain_percent'])
assert not table
mx=0
for i,(p,q) in enumerate(sorted(pvals,key=lambda pq:pq[0])):
 mx=min(1,max(mx,p*(63-i)));
 if mx<1 or round(mx,4)!=q['p_corrected_63']:print(q['candidate'],q['target'],p,mx,q['p_corrected_63'])
for target,series in doc['hindsight'].items():
 for k,l in zip(['as_published','no_delay','hindsight'],['a lagged','b no delay','c hindsight']):
  v=get('global/results')['diagnoses']['ladder'][target][l];assert [round(v[period],2) for period in ['A','B','AB']]==list(series[k].values())
print('marks',sum(r['target'] not in ['B7','V5','V1','D5'] for p,r in pvals));print('check direction',str(get('global/results')['tests']['D7'])[:640]);print('ladder',str(get('global/diagnosis')['ladder']['D7'])[:360]);n=get('neural/results');print(n['tuning'],n['n4_choice']);print(n['verdicts_not_confirmed_by_protocol_rule']);print('reg',str(git('research/register.json'))[:410]);c=git('configuration/ex-ante-bitcoin-20260217.json')['engine5_liquidity_cascade'];d=-math.expm1(-.14);sale=c['derivatives_open_interest_btc']*(-math.expm1(-(d-c['derivatives_cascade_drawdown_trigger'])/c['maintenance_margin_band']));v=sale*c['initial_btc_price_usd']*(1-d)*24/c['normal_daily_adv_usd'];print('impact',d,sale,420000*(1-math.exp(-.0506/.12)),v,math.exp(-c['velocity_depth_decay_beta']*v),math.expm1(-c['permanent_impact_gamma']*v/c['depth_floor_fraction']/24));print('Huang',1-284.88/315.71,299.77/280.13-1)
