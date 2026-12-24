"""Reader check (independent read 4, statistics): count the hypothesis tests of all rounds from the result files
and apply ONE correction over everything to the eight main p-values (Bonferroni and Holm).  Read-only on the research folder.
Run: python3.14 -B count_tests.py
"""
import json
RES='../../..'
OUT=RES+'/m4-revision/independent-read-4/statistics/out'
J=lambda p:json.load(open(p))
def leaves(o):
    """count numbers that look like p-values under keys named p / holm (p only)."""
    n=0
    if isinstance(o,dict):
        for k,v in o.items():
            if k=='p' and isinstance(v,(int,float)) and 0<=v<=1: n+=1
            elif k=='p' and isinstance(v,dict): n+=sum(1 for x in v.values() if isinstance(x,(int,float)) and 0<=x<=1)
            else: n+=leaves(v)
    elif isinstance(o,list):
        for v in o: n+=leaves(v)
    return n
rows=[]
s0=J(RES+'/forecast-study/results.json')
for fam in ('A','B','C','D','E'):
    n=sum(1 for r in s0[fam] if r.get('p') is not None);np_=sum(1 for r in s0[fam] if r.get('p') is not None and r.get('period')=='primary')
    rows.append(('round 0 first comparison, family '+fam,n,np_))
rows.append(('round 0 fixed-origin comparison F',1,1))
s1=J(RES+'/forecast-models/results.json')
n=0
for r in s1['rows']:
    n+=len(r['validation']['p'])+len(r['test']['p'])
n+=len(s1['D']['validation']['p'])+len(s1['D']['test']['p'])
rows.append(('round 1 first plan, validation + test (all candidates)',n,n))
c=J(RES+'/forecast-models/confirmation-coinbase.json')
n=0
for r in c['history']: n+=len(r['p'])
n+=len(c['D']['p'])
rows.append(('round 1 confirmation 2016-2022, all candidates run',n,len(c['holm'])))
s2=J(RES+'/forecast-models/round2/results2.json')
n=sum(len(r['p']) for r in s2)
rows.append(('round 2, candidates on 2019-2026',n,len(s2)))
rows.append(('round 3a direction and other targets (Holm families as registered)',64,64))
rows.append(('round 3b unchanged models on six coins (claims as registered)',8,8))
rows.append(('round 3c adaptive versions (targets as registered, 15 versions compared)',15,3))
tot=sum(r[1] for r in rows);conf=sum(r[2] for r in rows)
for r in rows: print(f'{r[0]:75s} p-values {r[1]:4d}  in a registered correction family {r[2]:4d}')
print('TOTAL p-values computed for verdicts:',tot,' tests inside the registered correction families:',conf)
# the eight main p-values (raw, worst simple rule), Coinbase for the first five
ev=J(RES+'/repository/forecasts/evaluation.json')
A='2016-07 to 2022-12';P='2019-01-01 to 2026-12-22'
main={'Swing, 1 day':ev[A]['coinbase']['volatility 1 d']['p_value'],
      'Swing, 7 days':ev[A]['coinbase']['volatility 7 d']['p_value'],
      'Price range, 1 day':ev[A]['coinbase']['range 1 d']['p_value'],
      'Move of 4%, 1 day':ev[A]['coinbase']['move 1 d']['p_value'],
      'Next difficulty':ev[A]['difficulty']['p_value'],
      'Fall of 10%, 7 days':ev[P]['fall 7 d']['p_value'],
      'Fees, 1 day':ev[P]['fees 1 d']['p_value'],
      'Fees, 7 days':ev[P]['fees 7 d']['p_value']}
reg={'Swing, 1 day':7,'Swing, 7 days':7,'Price range, 1 day':7,'Move of 4%, 1 day':7,'Next difficulty':7,'Fall of 10%, 7 days':12,'Fees, 1 day':12,'Fees, 7 days':12}
def holm_bounds(pvals,N):
    """pvals: dict name->raw p. Returns Bonferroni over N, and the most favorable Holm result possible when the
    other N-len(pvals) tests all have p larger than these (true Holm lies between the two)."""
    items=sorted(pvals.items(),key=lambda kv:kv[1]);run=0;fav={};bon={}
    for i,(k,v) in enumerate(items):
        run=max(run,min(1,(N-i)*v));fav[k]=run;bon[k]=min(1,N*v)
    return bon,fav
published={'Swing, 1 day':c['holm']['V3 one day'],'Swing, 7 days':c['holm']['V3 seven days'],'Price range, 1 day':c['holm']['R one day'],
 'Move of 4%, 1 day':c['holm']['L one day'],'Next difficulty':c['holm']['D2']}
for r in s2:
    nm={'F fees':'Fees','S fall 10%':'Fall of 10%, 7 days'}.get(r['target'])
    if r['target']=='F fees' and r['h'] in (1,7): nm='Fees, 1 day' if r['h']==1 else 'Fees, 7 days'
    if nm: published[nm]=r['holm']
bon1,fav1=holm_bounds(main,conf);bon2,fav2=holm_bounds(main,tot)
print('\n== correction as published (Holm within 7 or 12 tests)')
for k in main: print(f"  {k:22s} raw {main[k]:.3g}  Holm {published[k]:.3g}  {'PASS' if published[k]<0.05 else 'FAIL'}")
for label,bon,fav in (('ONE correction over all registered families',bon1,fav1),('ONE correction over every p-value computed',bon2,fav2)):
    print('\n== '+label)
    for k in main: print(f"  {k:22s} raw {main[k]:.3g}  Bonferroni {bon[k]:.3g}  Holm (best case) {fav[k]:.3g}  {'PASS' if fav[k]<0.05 else 'FAIL'}")
res=dict(published=published,bonferroni_families=bon1,holm_best_case_families=fav1,bonferroni_all=bon2,holm_best_case_all=fav2)
json.dump(dict(rows=rows,total=tot,families=conf,raw=main,results=res),open(OUT+'/count_tests.json','w'),indent=1)
