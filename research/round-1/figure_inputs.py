import json,sys,os,warnings;warnings.filterwarnings('ignore')
import numpy as np,pandas as pd
sys.path.insert(0,'../repository/programs/python');import forecast as f
R='../repository/'
w=f.World('2026-12-22');m,L=w.market,w.long;out={}
# passed / failed
ev=json.load(open(R+'forecasts/evaluation.json'));r2=json.load(open('round2/results2.json'));r1=json.load(open('results.json'))['rows'];h=json.load(open('confirmation-coinbase.json'))
A,B1,B2='2016-07 to 2022-12','2025-01 to 2026-02','2026-02 to 2026-12';g=lambda p,k:ev[p]['coinbase'][k]['error_reduction_percent']
P=[]
for k,n in(('volatility 1 d','Size of price swings, 1 day'),('volatility 7 d','Size of price swings, 7 days'),('range 1 d','90% price range, 1 day'),('move 1 d','Move of 4% or more, 1 day')): P.append(dict(name=n,test=g(A,k),later=[g(B1,k),g(B2,k)],p=ev[A]['coinbase'][k]['p_value'],n=ev[A]['coinbase'][k]['count']))
P.append(dict(name='Next difficulty change',test=ev[A]['difficulty']['error_reduction_percent'],later=[ev[B1]['difficulty']['error_reduction_percent'],ev[B2]['difficulty']['error_reduction_percent']],p=ev[A]['difficulty']['p_value'],n=174))
for k,n in(('fall 7 d','Fall of 10% or more, 7 days'),('fees 1 d','Fees, 1 day'),('fees 7 d','Fees, 7 days')): P.append(dict(name=n,test=ev['2019-01-01 to 2026-12-22'][k]['error_reduction_percent'],later=[ev['2019-01-01 to 2022-12-31'][k]['error_reduction_percent'],ev['2023-01-01 to 2026-12-22'][k]['error_reduction_percent']],p=ev['2019-01-01 to 2026-12-22'][k]['p_value'],n=ev['2019-01-01 to 2026-12-22'][k]['count']))
out['passed']=P
F=[]
nm={'F fees':'Fees','G mining power':'Mining power','S fall 20%':'Fall of 20% or more','V swing':'Size of price swings','R range':'90% price range','P return':'Price'}
for x in r2:
    if not x['confirmed']: c=x['chosen'];F.append(dict(name=f"{nm[x['target']]}, {x['h']} days",A=100*x['gain']['A'][c],B=100*x['gain']['B'][c],p=x['p'][c],chosen=c,all={k:[100*x['gain']['A'][k],100*x['gain']['B'][k]] for k in x['gain']['A']}))
for x in h['history']:
    if x['target']=='P': F.append(dict(name=f"Price trend, {x['h']} day{'s' if x['h']>1 else ''}",A=100*x['gain']['P1 momentum'],B=100*[y for y in r1 if y['target'][0]=='P' and y['h']==x['h']][0]['test']['gain']['P1 momentum'],p=x['p']['P1 momentum'],chosen='P1'))
out['failed']=F
out['price_round1']=[dict(h=x['h'],validation={k:100*v for k,v in x['validation']['gain'].items()},test={k:100*v for k,v in x['test']['gain'].items()}) for x in r1 if x['target'][0]=='P']
# risk by predicted fifth
warm=range(120,len(m.days));var=m.volatility(1,warm)['model'];mv,ev4=f.large_move(m.close,var,m.weekday,range(250,len(m.days)));fr,e10=f.fall_risk(L,range(500,len(L.days),7),7)
def fifths(p,e,days,a,b,h):
    d=np.arange(days.index(a),days.index(b)-h+1);o=d[np.argsort(p[d])];return [dict(risk=100*float(p[q].mean()),observed=100*float(np.mean(e[q]))) for q in np.array_split(o,5)]
out['move_fifths']={'2016-2022':fifths(mv['model'],ev4,m.days,'2016-07-01','2022-12-31',1),'2023-2026':fifths(mv['model'],ev4,m.days,'2023-01-01','2026-12-22',1)}
out['fall_fifths']={'2019-2022':fifths(fr['model'],e10,L.days,'2019-01-01','2022-12-31',7),'2023-2026':fifths(fr['model'],e10,L.days,'2023-01-01','2026-12-22',7)}
# difficulty by share known
D=f.difficulty(w.epochs,w.closes,207);D=D[D.actual.notna()&(D.epoch<=485)];D['share']=np.minimum((D.blocks/2016*10).astype(int),9)
def curve(q): return {k:[float((q[q.share==s][k]-q[q.share==s].actual).abs().mean()) for s in range(10)] for k in('no change','known part','pace','model')}
out['difficulty']={'2016-2022':curve(D[D.epoch<=380]),'2023-2026':curve(D[D.epoch>380]),'epochs':[int(D[D.epoch<=380].epoch.nunique()),int(D[D.epoch>380].epoch.nunique())]}
q=D[D.epoch>380];print('difficulty 2023-26 epochs',q.epoch.nunique(),'coverage',q.actual.between(q.low,q.high).mean(), 'first half/after half MAE',{k:(round(float((q[q.blocks>=1008].groupby('epoch').first()[k]-q[q.blocks>=1008].groupby('epoch').first().actual).abs().mean()),2)) for k in('no change','known part','pace','model')})
# fees and swings, 2026
i=[j for j,d in enumerate(L.days) if d>='2026-02-18'];ff=f.fee_forecasts(L,w.fees,w.count,1,range(500,len(L.days)))
out['fees_2026']=dict(days=[L.days[j] for j in i],observed=[float(w.fees[j]) for j in i],forecast=[float(np.exp(ff['model'][j-1])) for j in i])
i=[j for j,d in enumerate(m.days) if d>='2026-02-18'];rg=f.price_range(m.close,var,m.weekday,range(250,len(m.days)))['model']
out['range_2026']=dict(days=[m.days[j] for j in i],ret=[100*float(np.expm1(m.close[j]-m.close[j-1])) for j in i],low=[100*float(np.expm1(rg[j-1,0])) for j in i],high=[100*float(np.expm1(rg[j-1,1])) for j in i])
def rnd(x): return {k:rnd(v) for k,v in x.items()} if isinstance(x,dict) else [rnd(v) for v in x] if isinstance(x,list) else float(f'{x:.5g}') if isinstance(x,float) else x
json.dump(rnd(out),open('figure-inputs.json','w'),indent=1);open('figure-inputs.json','a').write('\n')
for k in('passed','failed','move_fifths','fall_fifths','difficulty','price_round1'): print(k,json.dumps(rnd(out[k]))[:2600])
z=out['range_2026'];print('2026 coverage',np.mean([(a<=r<=b) for r,a,b in zip(z['ret'],z['low'],z['high'])]),len(z['ret']))
