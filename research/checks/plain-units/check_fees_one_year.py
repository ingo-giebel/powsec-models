"""Reader check (independent read 4, statistics): do the published fee forecasts (F3 for one day, F1 for seven days;
code of round2/run2.py of the research folder, re-typed here and read-only there) still beat simple rules that look back
365 days or at all days?  These rules were never run for fees.  Also gives plain units (typical miss in percent).
Data: Bitstamp daily candles and Coin Metrics community FeeTotNtv/BlkCnt, both frozen copies of the research folder.
Run: python3.14 -B check_fees_one_year.py
"""
import json,sys,warnings;warnings.filterwarnings('ignore')
import numpy as np,pandas as pd
RES='../../../forecast-models'
OUT='out'
sys.path.insert(0,RES);import fm
M=pd.DataFrame(json.load(open(RES+'/round2/cm.json')));M.index=M.time.str[:10]
M=M[['FeeTotNtv','BlkCnt']].apply(pd.to_numeric)
B=json.load(open(RES+'/round2/bitstamp.json'));days=[d for d in sorted(B) if d<='2026-12-22']
full=pd.date_range(days[0],days[-1]).strftime('%Y-%m-%d')
O=pd.DataFrame({d:B[d] for d in days}).T.reindex(full).ffill();M=M.reindex(full)
to,h,l,c=np.log(O.to_numpy(float).T);gk=fm.garman_klass(to,h,l,c);gk=np.maximum(gk,1e-7)
N=len(full);ix={d:i for i,d in enumerate(full)};dow=np.array([pd.Timestamp(d).dayofweek for d in full]);nxt=(dow+1)%7
s=lambda x:pd.Series(x)
rm=lambda x,k:s(x).rolling(k).mean().to_numpy()
ahead=lambda x,k:np.r_[(np.convolve(x,np.ones(k),'valid')/k)[1:],np.full(k,np.nan)]
def roll(X,y,k,start=500,step=1):
    f=np.full(N,np.nan);ok=np.isfinite(X).all(1)&np.isfinite(y)
    for t in range(start,N,step):
        q=np.where(ok[:t-k+1])[0]
        if len(q)<300: continue
        b=fm.ols(X[q],y[q]);f[t]=b[0]+X[t]@b[1:]
    return f
fee=np.log(M.FeeTotNtv.to_numpy());W=np.c_[tuple((nxt==j).astype(float) for j in range(6))];lb=np.log(M.BlkCnt.to_numpy());fv=np.exp(fee)
out={}
for k in (1,7):
    y=np.log(ahead(fv,k))
    F={'last day':fee,'7-day mean':np.log(rm(fv,7)),'30-day mean':np.log(rm(fv,30))}
    if k==1:F['same weekday']=s(fee).shift(6).to_numpy()
    pub=list(F)
    X1=np.c_[fee,np.log(rm(fv,7)),np.log(rm(fv,30))];X2=np.c_[(X1,W,lb) if k==1 else (X1,lb)];X3=np.c_[X2,np.log(rm(gk,7))]
    for q,X in(('F1',X1),('F2',X2),('F3',X3)):F[q]=roll(X,y,k)
    cand='F3' if k==1 else 'F1'
    # extra simple rules (never run for fees): 90-day, 365-day, all-days means; 365-day median; for one day the mean of the same weekday over the last year
    F['90-day mean']=np.log(rm(fv,90));F['365-day mean']=np.log(rm(fv,365))
    F['365-day median']=np.log(s(fv).rolling(365).median().to_numpy())
    F['all days']=s(fee).shift(1).expanding(120).mean().to_numpy()
    if k==1:
        sw=np.full(N,np.nan)
        for t in range(500,N):
            idx=[u for u in range(t-364,t+1) if dow[u]==dow[t]]
            if len(idx)>=50: sw[t]=fee[idx].mean()
        F['365-day same weekday']=sw
    extra=[q for q in F if q not in pub and q not in ('F1','F2','F3')]
    L={q:(y-f)**2 for q,f in F.items()}
    per={'dev':np.arange(ix['2014-01-01'],ix['2018-12-31']-k+1),'A':np.arange(ix['2019-01-01'],ix['2022-12-31']+1),'B':np.arange(ix['2023-01-01'],N-k)}
    res={}
    for name,rules in (('published_rules',pub),('with_one_year_rules',pub+extra)):
        ok=np.all([np.isfinite(L[q][v]) for q in rules+[cand] for v in ()],0) if False else None
        rr={}
        for p,v in per.items():
            okv=np.all([np.isfinite(L[q][v]) for q in rules+[cand]],0);vv=v[okv]
            m={q:float(L[q][vv].mean()) for q in rules+[cand]};best=min(rules,key=lambda q:m[q])
            AB=None
            if p=='B':
                va=per['A'];oka=np.all([np.isfinite(L[q][va]) for q in rules+[cand]],0)
                AB=(va[oka],vv)
            rr[p]=dict(n=int(len(vv)),best=best,gain_pct=round(100*(1-m[cand]/m[best]),2),
                       median_miss_pct_model=round(100*float(np.median(np.abs(np.expm1(F[cand][vv]-y[vv])))),2),
                       median_miss_pct={q:round(100*float(np.median(np.abs(np.expm1(F[q][vv]-y[vv])))),2) for q in rules+[cand]},
                       mean_miss_btc={q:round(float(np.mean(np.abs(np.exp(F[q][vv])-np.exp(y[vv])))),3) for q in rules+[cand]},
                       loss={q:round(v2,6) for q,v2 in m.items()})
        AB=np.r_[per['A'],per['B']];okab=np.all([np.isfinite(L[q][AB]) for q in rules+[cand]],0);AB=AB[okab]
        mab={q:float(L[q][AB].mean()) for q in rules+[cand]};best=min(rules,key=lambda q:mab[q])
        rr['pooled']=dict(n=int(len(AB)),best=best,gain_pct=round(100*(1-mab[cand]/mab[best]),2),
            p_worst_rule=max(fm.pval(L[z][AB]-L[cand][AB],k) for z in rules),
            p_by_rule={z:float(fm.pval(L[z][AB]-L[cand][AB],k)) for z in rules},
            median_miss_pct={q:round(100*float(np.median(np.abs(np.expm1(F[q][AB]-y[AB])))),2) for q in rules+[cand]},
            mean_miss_btc={q:round(float(np.mean(np.abs(np.exp(F[q][AB])-np.exp(y[AB])))),3) for q in rules+[cand]})
        res[name]=rr
    # per year, pooled loss gain against each published rule and the 365-day mean (percent)
    yrs={}
    for yy in range(2019,2027):
        v=np.arange(ix[f'{yy}-01-01'],ix[f'{yy}-12-31']+1-k) if yy<2026 else np.arange(ix['2026-01-01'],N-k)
        okv=np.all([np.isfinite(L[q][v]) for q in pub+['365-day mean']+[cand]],0);vv=v[okv]
        if len(vv)<50: continue
        yrs[yy]=dict(n=int(len(vv)),**{q:round(100*(1-L[cand][vv].mean()/L[q][vv].mean()),1) for q in pub+['365-day mean']},
                     miss_model=round(100*float(np.median(np.abs(np.expm1(F[cand][vv]-y[vv])))),1),miss_last=round(100*float(np.median(np.abs(np.expm1(F['last day'][vv]-y[vv])))),1))
    res['per_year_gain_vs_rule_pct']=yrs
    out[f'h={k}']=res
json.dump(out,open(OUT+'/check_fees_one_year.json','w'),indent=1,default=float)
for k in (1,7):
    for name in ('published_rules','with_one_year_rules'):
        r=out[f'h={k}'][name]
        for p in ('A','B','pooled'):
            x=r[p];print(k,name,p,'n',x['n'],'best',x['best'],'gain',x['gain_pct'],'p_worst',round(x.get('p_worst_rule',float('nan')),6) if 'p_worst_rule' in x else '-','miss%',x.get('median_miss_pct',{}).get('F3' if k==1 else 'F1'),'vs',x.get('median_miss_pct',{}).get(x['best']))
    print('per year',json.dumps(out[f'h={k}']['per_year_gain_vs_rule_pct']))
    print('pooled p by rule (with one-year rules)',{q:round(v,6) for q,v in out[f'h={k}']['with_one_year_rules']['pooled']['p_by_rule'].items()})
    print('pooled median miss % (published rules)',out[f'h={k}']['published_rules']['pooled']['median_miss_pct'])
    print('pooled mean miss BTC (published rules)',out[f'h={k}']['published_rules']['pooled']['mean_miss_btc'])
