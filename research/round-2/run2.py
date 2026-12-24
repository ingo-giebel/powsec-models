import json,os,time,urllib.request,datetime as dt,warnings,sys;warnings.filterwarnings('ignore')
import numpy as np,pandas as pd
from sklearn.linear_model import LogisticRegression
sys.path.insert(0,'.');import fm
get=lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'research-script/1.0'}),timeout=90))
if not os.path.exists('round2/cm.json'):
    rows,u=[], 'https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=btc&metrics=FeeTotNtv,HashRate,CapMVRVCur,FlowInExNtv,FlowOutExNtv,AdrActCnt,PriceUSD,BlkCnt,IssTotNtv,SplyCur&frequency=1d&start_time=2011-01-01&page_size=10000'
    while u: j=get(u);rows+=j['data'];u=j.get('next_page_url')
    json.dump(rows,open('round2/cm.json','w'))
    B={};t=int(dt.datetime(2011,8,18,tzinfo=dt.timezone.utc).timestamp())
    while t<time.time():
        for k in get(f'https://www.bitstamp.net/api/v2/ohlc/btcusd/?step=86400&limit=1000&start={t}')['data']['ohlc']: B[dt.datetime.fromtimestamp(int(k['timestamp']),dt.timezone.utc).date().isoformat()]=[float(k[q]) for q in('open','high','low','close')]
        t+=1000*86400;time.sleep(.3)
    json.dump(B,open('round2/bitstamp.json','w'))
M=pd.DataFrame(json.load(open('round2/cm.json')));M.index=M.time.str[:10];M=M[['FeeTotNtv','HashRate','CapMVRVCur','FlowInExNtv','FlowOutExNtv','AdrActCnt','PriceUSD','BlkCnt','IssTotNtv','SplyCur']].apply(pd.to_numeric)
B=json.load(open('round2/bitstamp.json'));days=[d for d in sorted(B) if d<='2026-12-22'];full=pd.date_range(days[0],days[-1]).strftime('%Y-%m-%d');print('candles',len(days),'expected',len(full),'missing',[d for d in full if d not in B][:5])
O=pd.DataFrame({d:B[d] for d in days}).T.reindex(full).ffill();M=M.reindex(full);print('CM missing',M.isna().sum().to_dict())
o,h,l,c=np.log(O.to_numpy(float).T);gk=fm.garman_klass(o,h,l,c);big=[(full[i],round(gk[i],2),O.iloc[i].tolist()) for i in np.where(gk>.2)[0]];print('GK>0.2',big[:12]);zero=int((gk<=1e-9).sum());print('zero-variance days',zero);gk=np.maximum(gk,1e-7)
N=len(full);ix={d:i for i,d in enumerate(full)};dow=np.array([pd.Timestamp(d).dayofweek for d in full]);nxt=(dow+1)%7;s=lambda x:pd.Series(x)
rm=lambda x,k:s(x).rolling(k).mean().to_numpy();lag=lambda x,k:np.r_[np.full(k,np.nan),x[k:]-x[:-k]]
ahead=lambda x,k:np.r_[(np.convolve(x,np.ones(k),'valid')/k)[1:],np.full(k,np.nan)]
def roll(X,y,k,start=500,step=1):
    f=np.full(N,np.nan);ok=np.isfinite(X).all(1)&np.isfinite(y)
    for t in range(start,N,step):
        q=np.where(ok[:t-k+1])[0]
        if len(q)<300: continue
        b=fm.ols(X[q],y[q]);e=slice(t,min(t+step,N));f[e]=b[0]+X[e]@b[1:]
    return f
def rollvar(X,y,k,f):
    e2=(y-f)**2;return f+.5*s(e2).shift(k).expanding(60).mean().to_numpy()
def logit(X,e,k,start=500):
    f=np.full(N,np.nan);ok=np.isfinite(X).all(1)&np.isfinite(e)
    for t in range(start,N,7):
        q=np.where(ok[:t-k+1])[0]
        if len(q)<300 or e[q].sum()<10: continue
        m,sd=X[q].mean(0),X[q].std(0);z=slice(t,min(t+7,N));g=np.isfinite(X[z]).all(1);mod=LogisticRegression(C=1.0,max_iter=300).fit((X[q]-m)/sd,e[q]>.5);v=np.full(z.stop-z.start,np.nan);v[g]=mod.predict_proba((X[z][g]-m)/sd)[:,1];f[z]=v
    return f
past=lambda y,k:s(y).shift(k).expanding(200).mean().to_numpy()
year=lambda y,k:s(y).shift(k).rolling(365).mean().to_numpy()
RES=[]
def judge(name,k,L,rules,cands,extra=None):
    per={'dev':np.arange(ix['2014-01-01'],ix['2018-12-31']-k+1),'A':np.arange(ix['2019-01-01'],ix['2022-12-31']+1),'B':np.arange(ix['2023-01-01'],N-k)};ok=np.all([np.isfinite(L[q]) for q in rules+cands],0);per={p:v[ok[v]] for p,v in per.items()}
    m={p:{q:float(L[q][v].mean()) for q in rules+cands} for p,v in per.items()};ch=min(cands,key=lambda q:m['dev'][q]);AB=np.r_[per['A'],per['B']];r=dict(target=name,h=k,chosen=ch,n={p:len(v) for p,v in per.items()},gain={p:{q:1-m[p][q]/min(m[p][z] for z in rules) for q in cands} for p in per},best={p:min(rules,key=lambda z:m[p][z]) for p in per},p={q:max(fm.pval(L[z][AB]-L[q][AB],k) for z in rules) for q in cands},pA=max(fm.pval(L[z][per['A']]-L[ch][per['A']],k) for z in rules),pB=max(fm.pval(L[z][per['B']]-L[ch][per['B']],k) for z in rules))
    if extra:r['extra']={p:extra(ch,v) for p,v in per.items() if p!='dev'}
    RES.append(r)
corr=lambda F,y:(lambda ch,v:dict(corr=round(float(np.corrcoef(F[ch][v],y[v])[0,1]),3)))
# F
fee=np.log(M.FeeTotNtv.to_numpy());W=np.c_[tuple((nxt==j).astype(float) for j in range(6))];lb=np.log(M.BlkCnt.to_numpy());fv=np.exp(fee)
for k in(1,7,30):
    y=np.log(ahead(fv,k));F={'last day':fee,'7-day mean':np.log(rm(fv,7)),'30-day mean':np.log(rm(fv,30))};
    if k==1:F['same weekday']=s(fee).shift(6).to_numpy()
    rules=list(F);X1=np.c_[fee,np.log(rm(fv,7)),np.log(rm(fv,30))];X2=np.c_[(X1,W,lb) if k==1 else (X1,lb)];X3=np.c_[X2,np.log(rm(gk,7))]
    for q,X in(('F1',X1),('F2',X2),('F3',X3)):F[q]=roll(X,y,k)
    judge('F fees',k,{q:(y-f)**2 for q,f in F.items()},rules,['F1','F2','F3'],lambda ch,v,F=F,y=y,X1=X1:dict(corr_change=round(float(np.corrcoef((F[ch]-fee)[v],(y-fee)[v])[0,1]),3),median_abs_pct=round(100*float(np.median(np.abs(np.expm1(F[ch][v]-y[v])))),1)))
# G
hr=M.HashRate.to_numpy();h30=np.log(rm(hr,30));lp=np.log(M.PriceUSD.to_numpy());rev=np.log(M.IssTotNtv.to_numpy()+fv)+lp-np.log(hr);rv=s(rev).rolling(30).mean().to_numpy()
for k in(30,90):
    y=np.r_[h30[k:]-h30[:-k],np.full(k,np.nan)];F={'no change':np.zeros(N),'mean growth':past(y,k),'last growth':lag(h30,k)};X1=np.c_[lag(h30,30),lag(h30,90)];X2=np.c_[X1,lag(rm(lp,7),90),lag(rm(lp,7),180)];X3=np.c_[X2,rv-rm(rev,365)]
    for q,X in(('G1',X1),('G2',X2),('G3',X3)):F[q]=roll(X,y,k)
    judge('G mining power',k,{q:(y-f)**2 for q,f in F.items()},['no change','mean growth','last growth'],['G1','G2','G3'],corr(F,y))
# S
lv=np.log(np.c_[rm(gk,7),rm(gk,30),rm(gk,90)]);tr=c-rm(c,200);mv=np.log(M.CapMVRVCur.to_numpy());nf=(M.FlowInExNtv-M.FlowOutExNtv).to_numpy()/M.SplyCur.to_numpy()*1e4
for k,th in((7,.10),(30,.20)):
    lo=np.full(N,np.nan);sw=np.lib.stride_tricks.sliding_window_view(l,k);lo[:N-k]=sw[1:].min(1);e=np.where(np.isfinite(lo),(np.expm1(lo-c)<=-th).astype(float),np.nan);F={'past frequency':past(e,k),'last 365 days':year(e,k)}
    for q,X in(('S1',lv),('S2',np.c_[lv,tr]),('S3',np.c_[lv,tr,mv,rm(nf,7)])):F[q]=logit(X,e,k)
    def ex(ch,v,F=F,e=e):
        from scipy import stats
        r=stats.rankdata(F[ch][v]);n1=e[v].sum();n0=len(v)-n1;top=v[np.argsort(-F[ch][v])[:len(v)//5]];low=v[np.argsort(F[ch][v])[:len(v)//5]];return dict(auc=round(float((r[e[v]>.5].sum()-n1*(n1+1)/2)/(n1*n0)),3),rate=round(float(e[v].mean()),3),top_fifth=round(float(e[top].mean()),3),low_fifth=round(float(e[low].mean()),3))
    judge(f'S fall {int(100*th)}%',k,{q:(f-e)**2 for q,f in F.items()},['past frequency','last 365 days'],['S1','S2','S3'],ex)
# V, R
k=30;y=ahead(gk,k);X=np.log(np.c_[gk,rm(gk,7),rm(gk,30),rm(gk,90)]);f=roll(X,np.log(y),k);V={'30-day mean':rm(gk,30),'90-day mean':rm(gk,90),'all days':s(gk).expanding(200).mean().to_numpy(),'V1':np.exp(rollvar(X,np.log(y),k,f))};Q=lambda a,b:a/b-np.log(a/b)-1
judge('V swing',30,{q:Q(y,v) for q,v in V.items()},['30-day mean','90-day mean','all days'],['V1'],lambda ch,v:dict(corr=round(float(np.corrcoef(np.log(V[ch][v]),np.log(y[v]))[0,1]),3)))
ret=np.r_[0,np.diff(c)];neg=np.minimum(ret,0);X7=np.c_[np.log(np.c_[gk,rm(gk,7),rm(gk,30)]),neg,s(neg).rolling(7).sum().to_numpy()];y7=np.log(ahead(gk,7));f7=roll(X7,y7,7);v7=np.exp(rollvar(X7,y7,7,f7))
for k,vv in((7,v7),(30,V['V1'])):
    y=np.r_[c[k:]-c[:-k],np.full(k,np.nan)];sd=np.sqrt(k*vv);z=y/sd;qs={q:np.full((N,2),np.nan) for q in('all past','last 365 days','R1')}
    for t in range(700,N):
        a=y[:t-k+1];qs['all past'][t]=np.quantile(a,fm.TAU);qs['last 365 days'][t]=np.quantile(a[-365:],fm.TAU);zz=z[:t-k+1];zz=zz[np.isfinite(zz)]
        if len(zz)>150:qs['R1'][t]=np.quantile(zz,fm.TAU)*sd[t]
    judge('R range',k,{q:np.mean(np.maximum(fm.TAU*(y[:,None]-w),(fm.TAU-1)*(y[:,None]-w)),1) for q,w in qs.items()},['all past','last 365 days'],['R1'],lambda ch,v,qs=qs,y=y:dict(coverage={q:round(float(np.mean((y[v]>=w[v,0])&(y[v]<=w[v,1]))),3) for q,w in qs.items()}))
# P
aa=np.log(rm(M.AdrActCnt.to_numpy(),30))
for k in(30,90):
    y=np.r_[c[k:]-c[:-k],np.full(k,np.nan)];F={'no change':np.zeros(N),'past mean':past(y,k)}
    for q,X in(('P1 trend',np.sign(tr)[:,None]),('P2 MVRV',mv[:,None]),('P3 exchange flow',rm(nf,30)[:,None]),('P4 addresses',lag(aa,30)[:,None])):F[q]=roll(X,y,k)
    F['P5 mean']=np.mean([F[q] for q in F if q[0]=='P'],0)
    judge('P return',k,{q:(y-f)**2 for q,f in F.items()},['no change','past mean'],[q for q in F if q[0]=='P'],lambda ch,v,F=F,y=y:dict(hit={q:round(float(np.mean(np.sign(F[q][v])==np.sign(y[v]))),3) for q in F if q!='no change'},up=round(float(np.mean(y[v]>0)),3)))
hp=fm.holm(np.array([r['p'][r['chosen']] for r in RES]))
for r,p in zip(RES,hp):
    ch=r['chosen'];r['holm']=float(p);r['confirmed']=bool(p<.05 and r['gain']['A'][ch]>0 and r['gain']['B'][ch]>0);pc=lambda d:{q:f'{100*v:.1f}%' for q,v in d.items()}
    print(f"\n{r['target']} h={r['h']} CHOSEN {ch} | gain dev {100*r['gain']['dev'][ch]:.1f}% A {100*r['gain']['A'][ch]:.1f}% B {100*r['gain']['B'][ch]:.1f}% | p {r['p'][ch]:.2g} (A {r['pA']:.2g}, B {r['pB']:.2g}) Holm {p:.2g} {'*** CONFIRMED' if r['confirmed'] else ''}\n   best rules {r['best']} n {r['n']}\n   all A {pc(r['gain']['A'])} B {pc(r['gain']['B'])}\n   {r.get('extra')}")
json.dump(RES,open('round2/results2.json','w'),indent=1,default=float)
