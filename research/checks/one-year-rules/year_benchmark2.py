"""Post-hoc: do the swing and fee forecasts also beat one-year (and 90-day) averages?"""
import json,os,sys,warnings;warnings.filterwarnings('ignore')
import numpy as np,pandas as pd
sys.path.insert(0,'../../../repository/programs/python');import forecast as f
from year_benchmark import cb,bs,B,load
S=lambda x,k:pd.Series(x).rolling(k,min_periods=30).mean().to_numpy();res={}
for name,c in(('coinbase',cb),('bitstamp',bs)):
    m=f.Market(c);n=len(m.days);kind=np.isin((m.weekday+1)%7,(5,6))
    for h in(1,7):
        V=m.volatility(h,range(120,n));act=f.later_mean(m.var,h);V['90-day mean']=S(m.var,90);V['365-day mean']=S(m.var,365)
        if h==1:
            wk=np.where(m.weekday==5,1,np.where(m.weekday==6,2,0));tom={5:1,6:2}
            for k in(90,365):
                base=V[f'{k}-day mean'];out=np.full(n,np.nan)
                for t in range(365,n):
                    v=m.var[t-364:t+1];g=tom.get((m.weekday[t]+1)%7,0);out[t]=base[t]*v[wk[t-364:t+1]==g].mean()/v.mean()
                V[f'{k}-day mean, weekday']=out
        L={k:f.qlike(act,v) for k,v in V.items()}
        for p,(a,b) in {'2016-2022':('2016-07-20','2022-12-31'),'2023-2026':('2023-01-01','2026-12-22')}.items():
            d=np.arange(m.days.index(a),m.days.index(b)-h+1);res[f'{name} swing {h} {p}']=(f.compare({k:v for k,v in L.items() if k[:2] not in('90','36')},d,h),f.compare(L,d,h))
M=pd.DataFrame(json.load(open(B+'round2/cm.json')));M.index=M.time.str[:10];raw=load(B+'round2/bitstamp.json');raw={k:v for k,v in raw.items() if '2011-08-18'<=k<='2026-12-22'};m=f.Market(raw)
fee=pd.to_numeric(M.FeeTotNtv).reindex(m.days).to_numpy();cnt=pd.to_numeric(M.BlkCnt).reindex(m.days).to_numpy();n=len(m.days)
for h in(1,7):
    F=f.fee_forecasts(m,fee,cnt,h,range(500,n));act=np.log(f.later_mean(fee,h));F['90-day mean']=np.log(S(fee,90));F['365-day mean']=np.log(S(fee,365));L={k:(v-act)**2 for k,v in F.items()}
    for p,(a,b) in {'2019-2022':('2019-01-01','2022-12-31'),'2023-2026':('2023-01-01','2026-12-22')}.items():
        d=np.arange(m.days.index(a),min(m.days.index(b),n-1-h)+1);res[f'fees {h} {p}']=(f.compare({k:v for k,v in L.items() if k[:2] not in('90','36')},d,h),f.compare(L,d,h))
for k,(a,b) in res.items(): print(k,'| registered',a['best_simple_rule'],round(a['error_reduction_percent'],2),round(a['p_value'],5),'| + 90/365',b['best_simple_rule'],round(b['error_reduction_percent'],2),round(b['p_value'],5))
json.dump(res,open('year_benchmark2.json','w'),indent=1)
M2=M.PriceUSD.reindex(['2011-11-24','2011-11-25','2011-11-26']);print(M2.to_dict(),{d:raw[d] for d in('2011-11-24','2011-11-25','2011-11-26')})
