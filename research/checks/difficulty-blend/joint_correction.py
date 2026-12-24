"""Second program: referee findings 1 (one-year rules, whole test period), 2 (single coins), 3 (joint Holm), 5 (blend)."""
import json,os,sys,warnings;warnings.filterwarnings('ignore')
import numpy as np,pandas as pd
B=os.path.abspath('../../../forecast-models')+'/'
sys.path.insert(0,'../../../repository/programs/python');sys.path.insert(1,B)
import forecast as f,fm
from scipy import stats
os.chdir(B)
# 3: raw p of the first group (max over rules), twelve of the second
C={s:json.load(open(f'confirmation-{s}.json')) for s in('coinbase','bitstamp')};R2=json.load(open('round2/results2.json'))
p2={f"{r['target']} {r['h']}":r['p'][r['chosen']] for r in R2};print('== 3 second group',len(p2),{k:round(r['holm'],5) for k,r in zip(p2,R2)})
for s,c in C.items():
    g=lambda t,h,k:[x for x in c['history'] if x['target']==t and x['h']==h][0]['p'][k]
    p1={'swing1':g('V',1,'V3 +falls'),'V5':g('V',1,'V5 average'),'swing7':g('V',7,'V3 +falls'),'D2':c['D']['p']['D2'],'range':g('R V3 +falls',1,'model'),'move':g('L',1,'model'),'P1':g('P',7,'P1 momentum')}
    k=list(p1)+list(p2);h=dict(zip(k,fm.holm(np.array(list(p1.values())+list(p2.values())))));print(s,'joint Holm 19',{q:round(float(h[q]),4) for q in h if q in p1 or R2[list(p2).index(q)]['confirmed']})
# 2: single coins
d=json.load(open('round3-horizon/first-run.json'))['claims']
print('== 2 single coins: gain, p')
for c,v in d.items():
    if 'coins' in v: print(c,{k:tuple(round(x,4) for q,x in w.items() if q in('gain_percent','p','p_newey_west','p_bootstrap','error_reduction_percent','p_value') and isinstance(x,(int,float))) for k,w in v['coins'].items()})
print(json.dumps(list(d['fees 1 d']['coins'].values())[0])[:600])
# 5: blend by share of blocks found
ns={}
src=open(B+'confirm.py').read()
print('== 5');
for a in(1,):
    BL={x['time'][:10]:int(x['BlkCnt']) for x in json.load(open('history/blkcnt.json'))}
