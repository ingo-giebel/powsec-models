"""Post-hoc check: do range and 4% move also beat a rolling one-year rule? (not in the original protocol)"""
import json,os,sys,warnings;warnings.filterwarnings('ignore')
import numpy as np,pandas as pd
sys.path.insert(0,'../../../repository/programs/python');import forecast as f
B='../../../forecast-models/'
def load(p):
    d=json.load(open(p));out={}
    for k,v in d.items():
        out[k]=tuple(v[q] for q in('open','high','low','close')) if isinstance(v,dict) else tuple(v)
    return out
cb=load(B+'history/coinbase-to-now.json');cb={k:v for k,v in cb.items() if k<='2026-12-22'};cb|={d:v for d,v in f.REPAIR.items() if d in cb}
bs={k:v for k,v in load(B+'round2/bitstamp.json').items() if '2015-07-20'<=k<='2026-12-22'}
per={'2016-07..2022-12':('2016-07-01','2022-12-31'),'2025-01..2026-02':('2025-01-01','2026-02-17'),'2026-02..12':('2026-02-17','2026-12-06'),'2023-01..2026-12-22':('2023-01-01','2026-12-22')}
res={}
for name,c in(('coinbase',cb),('bitstamp',bs)):
    m=f.Market(c);n=len(m.days);warm=range(120,n);var=m.volatility(1,warm)['model'];w=range(250,n)
    R=f.price_range(m.close,var,m.weekday,w);M,e=f.large_move(m.close,var,m.weekday,w);y=np.r_[np.diff(m.close),np.nan];we=np.isin((m.weekday+1)%7,(5,6))
    for k in('last 365 days','last 365 days, weekday'): R[k]=np.full((n,2),np.nan);M[k]=np.full(n,np.nan)
    for t in range(365,n):
        p=np.arange(t-365,t);s=p[we[p]==we[t]]
        R['last 365 days'][t]=np.quantile(y[p],f.TAU);R['last 365 days, weekday'][t]=np.quantile(y[s],f.TAU);M['last 365 days'][t]=e[p].mean();M['last 365 days, weekday'][t]=e[s].mean()
    LR={k:np.array([f.pinball(a,q) for a,q in zip(y,v)]) for k,v in R.items()};LM={k:(v-e)**2 for k,v in M.items()}
    for pn,(a,b) in per.items():
        d=np.arange(m.days.index(a),m.days.index(b));d=d[d>=365]
        for tn,L in(('range',LR),('move',LM)):
            full=f.compare(L,d,1);old=f.compare({k:v for k,v in L.items() if '365' not in k},d,1);res[f'{name} {pn} {tn}']=dict(n=len(d),old_gain=round(old['error_reduction_percent'],2),old_p=round(old['p_value'],5),new_best=full['best_simple_rule'],new_gain=round(full['error_reduction_percent'],2),new_p=round(full['p_value'],5))
        q=R['last 365 days, weekday'];res[f'{name} {pn} coverage']={k:round(100*float(np.mean((y[d]>=v[d,0])&(y[d]<=v[d,1]))),1) for k,v in R.items()}
json.dump(res,open('year_benchmark.json','w'),indent=1)
for k,v in res.items(): print(k,v)
