"""Reader check (independent read 4, statistics): does the published one-day and seven-day swing model
(V3: HAR + weekday + recent losses; code fm.volatility of the research folder, used read-only)
still beat simple rules that look back only 365 days or 90 days?  These rules were never run for the swing.
Data: Coinbase daily candles 2015-07-20..2026-12-22 with the 2017-04-15 candle replaced by Bitstamp (as published).
Run: python3.14 -B check_swing_one_year.py
"""
import json,sys,warnings;warnings.filterwarnings('ignore')
import numpy as np,pandas as pd
RES='../../../forecast-models'
OUT='out'
sys.path.insert(0,RES);import fm
T=pd.Timestamp
SRC=sys.argv[1] if len(sys.argv)>1 else 'coinbase'
if SRC=='coinbase':
    H=json.load(open(RES+'/history/coinbase-to-now.json'))
else:
    H=json.load(open(RES+'/round2/bitstamp.json'))
    H={d:dict(open=v[0],high=v[1],low=v[2],close=v[3]) for d,v in H.items() if '2015-07-20'<=d<='2026-12-22'}  # Bitstamp files store [open, high, low, close]; same start as the research files
days=sorted(H);full=pd.date_range(days[0],days[-1]).strftime('%Y-%m-%d').tolist()
assert days==full,'gaps'
ix={d:i for i,d in enumerate(days)}
col=lambda k:np.array([H[d][k] for d in days],float)
C=np.log(col('close'));gk=fm.garman_klass(np.log(col('open')),np.log(col('high')),np.log(col('low')),C);gk=np.maximum(gk,1e-8)
r=np.r_[0,np.diff(C)];dow=np.array([T(d).dayofweek for d in days])
Q=lambda y,f:y/f-np.log(y/f)-1
def evaluate(h,S,rules,cand,a,b):
    O=np.arange(ix[a],ix[b]-h+1);O=O[np.all([np.isfinite(S[k][O]) for k in rules+[cand]],0)]
    m={k:float(S[k][O].mean()) for k in rules+[cand]};best=min(rules,key=lambda k:m[k])
    g=1-m[cand]/m[best]
    p=max(fm.pval(S[q][O]-S[cand][O],h) for q in rules)
    return dict(period=f'{a}..{b}',n=int(len(O)),best=best,gain_pct=round(100*g,2),p=p,
                loss_model=round(m[cand],6),loss_best_rule=round(m[best],6),loss={k:round(v,6) for k,v in m.items()})
out={'source':SRC}
for h in (1,7):
    F,y=fm.volatility(gk,r,dow,h)
    s=pd.Series(gk);wk=np.where(dow==5,1,np.where(dow==6,2,0));nxt=(dow+1)%7
    # extra simple rules, same weekday scaling as the published rules
    F['90-day mean']=s.rolling(90).mean().to_numpy();F['365-day mean']=s.rolling(365).mean().to_numpy()
    cls=np.where(nxt==5,1,np.where(nxt==6,2,0))  # weekday class of the TARGET day
    F['365-day mean, weekday']=np.full(len(gk),np.nan)
    if h==1: F['365-day same weekday type']=np.full(len(gk),np.nan)
    for t in range(365,len(gk)):
        m=gk[:t+1].mean();fac=np.array([gk[:t+1][wk[:t+1]==j].mean() for j in range(3)])/m
        f=fac[cls[t]] if h==1 else 1.0
        F['365-day mean, weekday'][t]=F['365-day mean'][t]*f
        if h==1:
            w=gk[t-364:t+1][wk[t-364:t+1]==cls[t]];F['365-day same weekday type'][t]=w.mean()
    S={k:Q(y,v) for k,v in F.items()}
    pub=[k for k in F if k[0]!='V' and (h==1 or 'weekday' not in k)]
    pub=[k for k in pub if '365' not in k and '90-day' not in k]
    extra=[k for k in F if ('365' in k or '90-day' in k) and np.isfinite(F[k]).any()]
    res={'published_rules':[],'with_one_year_rules':[]}
    for a,b in (('2016-07-01','2022-12-31'),('2023-01-01','2026-12-22'),('2025-01-01','2026-02-17'),('2026-02-17','2026-12-06')):
        res['published_rules'].append(evaluate(h,S,pub,'V3 +falls',a,b))
        res['with_one_year_rules'].append(evaluate(h,S,pub+extra,'V3 +falls',a,b))
    out[f'h={h}']=res
    # plain units: mean absolute miss of daily volatility in percentage points, and bias
    sd=np.sqrt(y)*100;pu={}
    keys=[k for k in ('7-day mean, weekday','30-day mean','90-day mean','365-day mean','365-day mean, weekday','365-day same weekday type','V3 +falls') if k in F and (h==1 or 'weekday' not in k)]
    for a,b in (('2016-07-01','2022-12-31'),('2023-01-01','2026-12-22')):
        O=np.arange(ix[a],ix[b]-h+1)
        pu[f'{a}..{b}']={'mean_daily_vol_points':round(float(sd[O].mean()),3),
            'mean_miss_points':{k:round(float(np.nanmean(np.abs(sd[O]-100*np.sqrt(F[k][O])))),3) for k in keys},
            'bias_points':{k:round(float(np.nanmean(100*np.sqrt(F[k][O])-sd[O])),3) for k in keys}}
    out[f'plain_units_h{h}']=pu
json.dump(out,open(f'{OUT}/check_swing_one_year_{SRC}.json','w'),indent=1,default=float)
print(json.dumps(out,indent=1,default=float))
