import json,sys
import numpy as np, pandas as pd
from scipy import stats
from sklearn.linear_model import LogisticRegression
import warnings; warnings.filterwarnings('ignore')
REPO,OUT=sys.argv[1:3]
L=lambda n: json.load(open(f'{REPO}/data/{n}')); T=pd.Timestamp
spot=pd.DataFrame(L('btc-spot-and-ai-index-daily-2023-2026.json')['daily_observations']).set_index('date_utc')
E=L('btc-consensus-epochs-2023-2026.json'); chain=pd.DataFrame(E['daily_chain_stats']).set_index('date_utc')
flow=pd.DataFrame(L('etf-and-cme-flows-2024-2026.json')['daily_flows']).set_index('date_utc')
pools=L('mining-pools-and-bip110-2023-2026.json')['daily_pool_snapshots']
mret=pd.DataFrame(L('public-miners-filings-2023-2026.json')['daily_equity_returns'])
days=list(spot.index); N=len(days); ix={d:i for i,d in enumerate(days)}; dow=np.array([T(d).dayofweek for d in days])
C,H,Lo,Op=(np.log(spot[f'btc_{k}_usd'].to_numpy(float)) for k in ('close','high','low','open'))
gk=.5*(H-Lo)**2-(2*np.log(2)-1)*(C-Op)**2; r=np.r_[0,np.diff(C)]
PER={'validation':(ix['2025-01-01'],ix['2026-02-17']),'test':(ix['2026-02-17'],N-1)}
def org(p,h): a,b=PER[p]; b=b if p=='test' else ix['2026-02-17']; return np.arange(a,b-h+1)
DEVEND=ix['2024-12-31']
def nwt(d,h):
    d=np.asarray(d,float);n=len(d);m=d.mean();u=d-m;q=max(h-1,7)
    v=u@u/n+2*sum((1-k/(q+1))*(u[k:]@u[:-k])/n for k in range(1,q+1)); c=np.sqrt(max((n+1-2*h+h*(h-1)/n)/n,1e-9))
    return m/np.sqrt(v/n)*c,n
def pval(d,h): t,n=nwt(d,h); return float(stats.t.sf(t,n-1))
ols=lambda X,y: np.linalg.lstsq(np.c_[np.ones(len(X)),X],y,rcond=None)[0]
ALL=[]
def report(target,h,losses,bench,cands,origin_sets,test=pval,extra=None):
    """losses: name -> array over all days"""
    dev=origin_sets['development']; ok=lambda k,O: np.isfinite(losses[k][O])
    common=dev[np.all([ok(k,dev) for k in bench+cands],0)]
    dl={k:losses[k][common].mean() for k in bench+cands}; best=min(cands,key=lambda k:dl[k])
    row=dict(target=target,h=h,chosen=best,n_dev=len(common),dev={k:v for k,v in dl.items()})
    for p in ('validation','test'):
        O=origin_sets[p]; O=O[np.all([ok(k,O) for k in bench+cands],0)]; m={k:losses[k][O].mean() for k in bench+cands}; b=min(bench,key=lambda k:m[k])
        row[p]=dict(n=len(O),loss=m,best_bench=b,gain={k:1-m[k]/m[b] for k in cands},p={k:max(test(losses[q][O]-losses[k][O],h) for q in bench) for k in cands})
        if extra: row[p].update(extra(best,O))
    ALL.append(row); return best
# ---------------- V
wk=np.where(dow==5,1,np.where(dow==6,2,0))
def vol(h):
    F={k:np.full(N,np.nan) for k in ('last day','7-day mean','30-day mean','expanding mean','7-day mean, weekday','30-day mean, weekday','expanding mean, weekday','V1 HAR','V2 +weekday','V3 +falls','V4 +fund flows','V5 average')}
    cs=np.r_[0,np.cumsum(gk)]; y=np.full(N,np.nan); y[:N-h]=(cs[h+1:]-cs[1:N-h+1])/h; ly=np.log(y); s=pd.Series(gk)
    B=np.log(np.c_[gk,s.rolling(7).mean(),s.rolling(30).mean()]); nxt=(dow+1)%7
    W=np.c_[nxt==5,nxt==6,nxt==0].astype(float); neg=np.minimum(r,0); G=np.c_[neg,pd.Series(neg).rolling(7).sum()]
    fs=pd.Series([np.nan if v is None else v for v in flow['etf_net_flow_btc']],index=[ix[d] for d in flow.index]).dropna(); a=fs.rolling(5).sum().abs()
    fl=np.log((a+500)/(a.rolling(60).mean()+500)).reindex(range(N)).ffill().to_numpy()[:,None]
    XX={'V1 HAR':B,'V2 +weekday':np.c_[B,W] if h==1 else B,'V3 +falls':np.c_[B,W,G] if h==1 else np.c_[B,G]}; XX['V4 +fund flows']=np.c_[XX['V3 +falls'],fl]
    for t in range(120,N):
        tr=np.arange(29,t-h+1); m=gk[:t+1].mean()
        fac=np.array([gk[:t+1][wk[:t+1]==j].mean() for j in range(3)])/m; f=fac[1 if nxt[t]==5 else 2 if nxt[t]==6 else 0] if h==1 else 1
        F['last day'][t]=gk[t]
        for k,v in (('7-day mean',gk[t-6:t+1].mean()),('30-day mean',gk[t-29:t+1].mean()),('expanding mean',m)): F[k][t]=v; F[k+', weekday'][t]=v*f
        for k,X in XX.items():
            q=tr[np.isfinite(X[tr]).all(1)]
            if len(q)<90 or not np.isfinite(X[t]).all(): continue
            b=ols(X[q],ly[q]); e=ly[q]-np.c_[np.ones(len(q)),X[q]]@b; F[k][t]=np.exp(b[0]+X[t]@b[1:]+e.var(ddof=X.shape[1]+1)/2)
        F['V5 average'][t]=np.exp(np.mean([np.log(F[k][t]) for k in ('V2 +weekday','V3 +falls','30-day mean, weekday')]))
    Q={k:y/f-np.log(y/f)-1 for k,f in F.items()}
    dev=np.arange(ix['2023-07-01'],DEVEND-h+1); bench=[k for k in F if k[0]!='V' and (h==1 or 'weekday' not in k)]
    # V4 exists only from 2024: compared on its own common sample, reported separately
    c4=dev[np.isfinite(Q['V4 +fund flows'][dev])]; print('V4 dev common n',len(c4),{k:round(Q[k][c4].mean(),4) for k in ('V2 +weekday','V3 +falls','V4 +fund flows','V5 average')})
    Q4=Q.pop('V4 +fund flows')
    ex=lambda b,O: dict(corr=float(np.corrcoef(np.log(F[b][O]),ly[O])[0,1]),v4=float(np.nanmean(Q4[O])))
    best=report('V volatility',h,Q,bench,['V1 HAR','V2 +weekday','V3 +falls','V5 average'],{'development':dev,**{p:org(p,h) for p in PER}},extra=ex)
    return F,best,y
VF={}
for h in (1,7): VF[h]=vol(h)
# ---------------- R, L
tau=np.array([.05,.95])
for h in (1,7):
    F,b,_=VF[h]; y=np.full(N,np.nan); y[:-h]=C[h:]-C[:-h]; nxt=(dow+1)%7; we=np.isin(nxt,(5,6)); sd=np.sqrt(h*F[b]); z=y/sd
    qs={k:np.full((N,2),np.nan) for k in ('history','history, weekday','model')}
    for t in range(200,N):
        tr=np.arange(0,t-h+1); qs['history'][t]=np.quantile(y[tr],tau); s=tr[we[tr]==we[t]] if h==1 else tr; qs['history, weekday'][t]=np.quantile(y[s],tau)
        zz=z[tr]; zz=zz[np.isfinite(zz)]
        if len(zz)>60: qs['model'][t]=np.quantile(zz,tau)*sd[t]
    P={k:np.mean(np.maximum(tau*(y[:,None]-q),(tau-1)*(y[:,None]-q)),1) for k,q in qs.items()}
    cov=lambda best,O:{'coverage':{k:float(np.mean((y[O]>=q[O,0])&(y[O]<=q[O,1]))) for k,q in qs.items()},'width':{k:float(np.mean(q[O,1]-q[O,0])) for k,q in qs.items()}}
    report('R 90% range',h,P,['history','history, weekday'],['model'],{'development':np.arange(ix['2023-10-01'],DEVEND-h+1),**{p:org(p,h) for p in PER}},extra=cov)
    if h==1:
        e=(np.abs(np.expm1(y))>=.04); X=np.log(F[b])[:,None]; pr={k:np.full(N,np.nan) for k in ('base rate','base rate, weekday','model')}
        for t in range(250,N):
            tr=np.arange(0,t); pr['base rate'][t]=e[tr].mean(); s=tr[we[tr]==we[t]]; pr['base rate, weekday'][t]=e[s].mean(); q=tr[np.isfinite(X[tr,0])]; m,sg=X[q].mean(),X[q].std()
            pr['model'][t]=LogisticRegression(C=1.0).fit((X[q]-m)/sg,e[q]).predict_proba([[(X[t,0]-m)/sg]])[0,1]
        S={k:np.where(np.isfinite(y),(f-e)**2,np.nan) for k,f in pr.items()}
        def au(best,O):
            o={}
            for k,f in pr.items():
                rk=stats.rankdata(f[O]);n1=e[O].sum();n0=len(O)-n1;o[k]=float((rk[e[O]].sum()-n1*(n1+1)/2)/(n1*n0))
            top=O[np.argsort(-pr['model'][O])[:len(O)//5]]; return dict(auc=o,events=int(e[O].sum()),rate_top_fifth=float(e[top].mean()),rate_rest=float(e[np.setdiff1d(O,top)].mean()))
        report('L move of 4% tomorrow',1,S,['base rate','base rate, weekday'],['model'],{'development':np.arange(ix['2023-10-01'],DEVEND),**{p:org(p,1) for p in PER}},extra=au)
# ---------------- P
ai=spot['ai_index_log_return'].astype(float).fillna(0).to_numpy(); mb=mret.assign(v=pd.to_numeric(mret.equity_log_return)).groupby('date_utc').v.mean().reindex(days).fillna(0).to_numpy()
lag=lambda x,k: np.r_[np.full(k,np.nan),x[k:]-x[:-k]]
basis=pd.Series([np.nan if v is None else v for v in flow['cme_annualized_basis_pct']],index=[ix[d] for d in flow.index]).dropna(); db=basis.diff(5).reindex(range(N)).ffill().to_numpy()
XP={'P1 momentum':np.sign(lag(C,28))[:,None],'P2 stocks':np.c_[ai,mb],'P3 weekend':np.c_[np.where(dow==6,lag(C,2),0),np.where(dow==6,0,r)],'P4 futures':db[:,None]}
for h in (1,7):
    y=np.full(N,np.nan); y[:-h]=C[h:]-C[:-h]; F={'no change':np.zeros(N)}
    AllX=np.c_[tuple(XP.values())]
    for k,X in list(XP.items())+[('P5 ridge of all',AllX)]:
        f=np.full(N,np.nan)
        for t in range(400,N):
            q=np.arange(0,t-h+1); q=q[np.isfinite(X[q]).all(1)]
            if len(q)<150 or not np.isfinite(X[t]).all(): continue
            m,s=X[q].mean(0),X[q].std(0)+1e-12; Z=(X[q]-m)/s; lam=len(q)*(0.1 if k[:2]=='P5' else 0); b=np.linalg.solve(Z.T@Z+lam*np.eye(Z.shape[1])+1e-9*np.eye(Z.shape[1]),Z.T@(y[q]-y[q].mean())); f[t]=y[q].mean()+(X[t]-m)/s@b
        F[k]=f
    S={k:(y-f)**2 for k,f in F.items()}
    hit=lambda b,O:{'hit':{k:float(np.mean(np.sign(f[O])==np.sign(y[O]))) for k,f in F.items() if k!='no change'},'up':float(np.mean(y[O]>0))}
    report('P price',h,S,['no change'],[k for k in F if k!='no change'],{'development':np.arange(ix['2024-06-15'],DEVEND-h+1),**{p:org(p,h) for p in PER}},extra=hit)
# ---------------- D
ep=pd.DataFrame(E['epochs']).set_index('epoch_index'); dif=ep.difficulty.astype(float); snap=[(ix[p['date_utc']],int(p['block_height_end']),T(p['as_of_utc'])) for p in pools]
t0={k:T(ep.prev_epoch_end_header_utc[k]) for k in ep.index}; chg={k:dif[k+1]/dif[k]-1 for k in ep.index[:-1]}
rel={k:1/(1+chg[k]) for k in chg}   # mean interval / 600 s
second={}
for k in chg:
    mid=[(h_,a) for _,h_,a in snap if ep.start_height[k]+1000<=h_<ep.start_height[k]+1000+300]
    if mid:
        n=mid[0][0]-ep.start_height[k]+1; el=(mid[0][1]-t0[k]).total_seconds(); tot=rel[k]*600*2016; second[k]=np.log(((tot-el)/(2016-n))/(tot/2016))
rows=[]; dayD={}
for k in ep.index[12:]:
    past=[j for j in chg if j<k]; x=np.log([rel[j] for j in past]); k1=1/max(np.mean((np.exp(x)-1)**2)-1/2016,1e-4)
    tr=[j for j in past if j-1 in second]; sx=np.array([second[j-1] for j in tr]); ty=np.log([rel[j] for j in tr]); be=(sx@ty)/(sx@sx) if len(tr)>5 else 0
    c=np.exp(be*second.get(k-1,0)); k2=1/max(np.mean((np.exp(ty-be*sx)-1)**2)-1/2016,1e-4)
    for i,hh,a in snap:
        n=hh-ep.start_height[k]+1
        if n<1 or n>=2016: continue
        el=(a-t0[k]).total_seconds(); m=2016-n; act=100*chg[k] if k in chg else np.nan; g=lambda tot:100*(1209600/tot-1)
        d=dict(epoch=k,day=i,n=n,act=act,none=0.,known=g(el+m*600),pace=g(el+m*el/n))
        for nm,kk,cc in (('D1',k1,1.),('D2',k2,c)):
            th=(el+600*cc*kk)/(n+kk); d[nm]=g(el+m*th)
            fq=stats.f.ppf([.05,.95],2*m,2*(n+kk)); d[nm+'lo'],d[nm+'hi']=g(el+m*th*fq[1]),g(el+m*th*fq[0]); d[nm+'th'],d[nm+'a']=th,n+kk
        d['el']=el; rows.append(d); dayD[i]=d
R=pd.DataFrame(rows); names=['none','known','pace','D1','D2']
for k in names: R['e_'+k]=(R[k]-R.act).abs()
end={k:ep.end_block_header_utc[k][:10] for k in ep.index}; R['end']=R.epoch.map(end); Rk=R[R.act.notna()]
sets={'development':Rk[(Rk.epoch>=393)&(Rk.end<='2024-12-31')],'validation':Rk[(Rk.end>'2024-12-31')&(Rk.end<='2026-02-17')],'test':Rk[Rk.end>'2026-02-17']}
D={}
for p,S in sets.items():
    g=S.groupby('epoch')[['e_'+k for k in names]].mean(); D[p]=dict(epochs=len(g),mae=g.mean().to_dict())
    best='D1' if p=='development' else ch;
    if p=='development': ch=min(('D1','D2'),key=lambda k:g['e_'+k].mean()); D['chosen']=ch
    D[p]['p']={c:max(float(stats.wilcoxon(g['e_'+b]-g['e_'+c],alternative='greater').pvalue) for b in ('none','known','pace')) for c in ('D1','D2')}
    D[p]['coverage90']={c:float(((S.act>=S[c+'lo'])&(S.act<=S[c+'hi'])).mean()) for c in ('D1','D2')}
    D[p]['by_progress']={q:{k:float(S[S.n>=q/100*2016].groupby('epoch').first()['e_'+k].mean()) for k in names} for q in (0,10,25,50,75)}
    D[p]['sign']={c:float((np.sign(S[c])==np.sign(S.act)).mean()) for c in ('D1','D2','pace')}
# ---------------- M
ld=np.log(chain.difficulty_close.to_numpy(float)); hpv=C-ld
for h in (7,14):
    y=np.full(N,np.nan); y[:-h]=hpv[h:]-hpv[:-h]; F={'no change':np.zeros(N),'pace':np.full(N,np.nan),'model':np.full(N,np.nan)}
    for i,d in dayD.items():
        m=2016-d['n']; rem=h*86400; F['pace'][i]=-np.log1p(d['pace']/100)*(m*d['el']/d['n']<=rem)
        pr=stats.f.cdf(rem/(m*d[ch+'th']),2*m,2*d[ch+'a']); F['model'][i]=-np.log1p(d[ch]/100)*pr
    S={k:(y-f)**2 for k,f in F.items()}
    report('M miner revenue',h,S,['no change','pace'],['model'],{'development':np.arange(ix['2023-07-01'],DEVEND-h+1),**{p:org(p,h) for p in PER}},extra=lambda b,O:{'corr':float(np.corrcoef(F['model'][O],y[O])[0,1]),'hit_when_active':float(np.mean(np.sign(F['model'][O])[abs(F['model'][O])>.01]==np.sign(y[O])[abs(F['model'][O])>.01]))})
# ---------------- F
fs=pd.Series([np.nan if v is None else v for v in flow['etf_net_flow_btc']],index=[ix[d] for d in flow.index]).dropna(); si=fs.index.to_numpy(); f=fs.to_numpy(); n=len(f)
m5=fs.rolling(5).mean().to_numpy(); m20=fs.rolling(20).mean().to_numpy(); XF=np.full((n,4),np.nan); Y=np.full(n,np.nan)
for j in range(20,n-1): Y[j]=f[j+1]
for j in range(20,n):
    o=(si[j+1]-1) if j+1<n else N-1; XF[j]=[f[j],m5[j],C[si[j]]-C[si[j]-1],C[o]-C[si[j]]]
G={'zero':np.zeros(n),'last session':f.copy(),'5-session mean':m5,'20-session mean':m20,'F1 all data':np.full(n,np.nan),'F2 last 120':np.full(n,np.nan)}
for j in range(100,n):
    for k,a in (('F1 all data',20),('F2 last 120',max(20,j-120))):
        q=np.arange(a,j); q=q[np.isfinite(Y[q])]; b=ols(XF[q],Y[q]); G[k][j]=b[0]+XF[j]@b[1:]
S={k:(Y-g)**2 for k,g in G.items()}; tgt=np.array([si[j+1] if j+1<n else N for j in range(n)]); J=np.arange(n)
OS={'development':J[(tgt>=ix['2024-07-01'])&(tgt<=DEVEND)],'validation':J[(tgt>DEVEND)&(tgt<=ix['2026-02-17'])],'test':J[(tgt>ix['2026-02-17'])&(tgt<N)]}
report('F fund flow',1,S,['zero','last session','5-session mean','20-session mean'],['F1 all data','F2 last 120'],OS,extra=lambda b,O:{'hit':{k:float(np.mean(np.sign(G[k][O])==np.sign(Y[O]))) for k in G if k!='zero'},'corr':float(np.corrcoef(G[b][O],Y[O])[0,1]),'r2_vs_zero':float(1-S[b][O].sum()/S['zero'][O].sum())})
# ---------------- H
hr=chain.estimated_active_hashrate_ehs.astype(float); h30=np.log(hr.rolling(30).mean().to_numpy()); lhp=pd.Series(hpv); X=np.c_[(lhp.rolling(7).mean()-lhp.rolling(120).mean()).to_numpy(),lag(h30,30)]
y=np.full(N,np.nan); y[:-30]=h30[30:]-h30[:-30]; F={'no change':np.zeros(N),'mean growth':np.full(N,np.nan),'H1':np.full(N,np.nan)}
for t in range(330,N):
    q=np.arange(0,t-29); q=q[np.isfinite(y[q])]; F['mean growth'][t]=y[q].mean(); q=q[np.isfinite(X[q]).all(1)]
    if len(q)>90: b=ols(X[q],y[q]); F['H1'][t]=b[0]+X[t]@b[1:]
report('H mining power',30,{k:abs(y-f_) for k,f_ in F.items()},['no change','mean growth'],['H1'],{'development':np.arange(ix['2024-01-15'],DEVEND-29),**{p:org(p,30) for p in PER}})
json.dump(dict(rows=ALL,D=D),open(OUT,'w'),indent=1,default=float)
fm=lambda d:{k:round(v,4) for k,v in d.items()}
for w in ALL:
    print(f"\n{w['target']} h={w['h']} chosen={w['chosen']} n_dev={w['n_dev']}\n  dev {fm(w['dev'])}")
    for p in ('validation','test'):
        q=w[p]; print(' ',p,'n',q['n'],'best simple',q['best_bench'],'| gain',fm(q['gain']),'| p',fm(q['p']),{k:(fm(v) if isinstance(v,dict) else round(v,4)) for k,v in q.items() if k not in('n','loss','best_bench','gain','p')})
print('\nD',json.dumps(D,indent=0,default=lambda v:round(float(v),3))[:6000])
