"""Forecast models, identical to models.py but free of any data source. All arrays are daily and gap-free."""
import numpy as np, pandas as pd
from scipy import stats
from sklearn.linear_model import LogisticRegression
ols=lambda X,y: np.linalg.lstsq(np.c_[np.ones(len(X)),X],y,rcond=None)[0]
TAU=np.array([.05,.95])
def garman_klass(o,h,l,c): return .5*(h-l)**2-(2*np.log(2)-1)*(c-o)**2      # logs
def nwt(d,h):
    d=np.asarray(d,float);n=len(d);m=d.mean();u=d-m;q=max(h-1,7)
    v=u@u/n+2*sum((1-k/(q+1))*(u[k:]@u[:-k])/n for k in range(1,q+1)); return m/np.sqrt(v/n)*np.sqrt((n+1-2*h+h*(h-1)/n)/n),n
def pval(d,h): t,n=nwt(d,h); return float(stats.t.sf(t,n-1))
def holm(p):
    o=np.argsort(p);out=np.empty(len(p));r=0
    for k,i in enumerate(o): r=max(r,(len(p)-k)*p[i]);out[i]=min(1,r)
    return out
def target(gk,h):
    N=len(gk);cs=np.r_[0,np.cumsum(gk)];y=np.full(N,np.nan);y[:N-h]=(cs[h+1:]-cs[1:N-h+1])/h;return y
def volatility(gk,r,dow,h,start=120,only=None):
    N=len(gk);y=target(gk,h);ly=np.log(y);s=pd.Series(gk);nxt=(dow+1)%7;wk=np.where(dow==5,1,np.where(dow==6,2,0))
    B=np.log(np.c_[gk,s.rolling(7).mean(),s.rolling(30).mean()]);W=np.c_[nxt==5,nxt==6,nxt==0].astype(float);neg=np.minimum(r,0);G=np.c_[neg,pd.Series(neg).rolling(7).sum()]
    XX={'V1 HAR':B,'V2 +weekday':np.c_[B,W] if h==1 else B,'V3 +falls':np.c_[B,W,G] if h==1 else np.c_[B,G]}
    F={k:np.full(N,np.nan) for k in ('last day','7-day mean','30-day mean','expanding mean','7-day mean, weekday','30-day mean, weekday','expanding mean, weekday',*XX,'V5 average')}
    for t in (range(start,N) if only is None else only):
        tr=np.arange(29,t-h+1);m=gk[:t+1].mean();fac=np.array([gk[:t+1][wk[:t+1]==j].mean() for j in range(3)])/m;f=fac[1 if nxt[t]==5 else 2 if nxt[t]==6 else 0] if h==1 else 1
        F['last day'][t]=gk[t]
        for k,v in (('7-day mean',gk[t-6:t+1].mean()),('30-day mean',gk[t-29:t+1].mean()),('expanding mean',m)): F[k][t]=v;F[k+', weekday'][t]=v*f
        for k,X in XX.items():
            b=ols(X[tr],ly[tr]);e=ly[tr]-np.c_[np.ones(len(tr)),X[tr]]@b;F[k][t]=np.exp(b[0]+X[t]@b[1:]+e.var(ddof=X.shape[1]+1)/2)
        F['V5 average'][t]=np.exp(np.mean([np.log(F[k][t]) for k in ('V2 +weekday','V3 +falls','30-day mean, weekday')]))
    return F,y
def ranges(C,vol,dow,h,start=200,only=None):
    N=len(C);y=np.full(N,np.nan);y[:-h]=C[h:]-C[:-h];we=np.isin((dow+1)%7,(5,6));sd=np.sqrt(h*vol);z=y/sd;q={k:np.full((N,2),np.nan) for k in ('history','history, weekday','model')}
    for t in (range(start,N) if only is None else only):
        tr=np.arange(0,t-h+1);q['history'][t]=np.quantile(y[tr],TAU);s=tr[we[tr]==we[t]] if h==1 else tr;q['history, weekday'][t]=np.quantile(y[s],TAU);zz=z[tr];zz=zz[np.isfinite(zz)]
        if len(zz)>60:q['model'][t]=np.quantile(zz,TAU)*sd[t]
    return q,y
def large_move(C,vol,dow,level=.04,start=250,only=None):
    N=len(C);y=np.full(N,np.nan);y[:-1]=np.expm1(np.diff(C));e=np.abs(y)>=level;we=np.isin((dow+1)%7,(5,6));x=np.log(vol);p={k:np.full(N,np.nan) for k in ('base rate','base rate, weekday','model')}
    for t in (range(start,N) if only is None else only):
        tr=np.arange(0,t);p['base rate'][t]=e[tr].mean();p['base rate, weekday'][t]=e[tr[we[tr]==we[t]]].mean();q=tr[np.isfinite(x[tr])];m,s=x[q].mean(),x[q].std()
        p['model'][t]=LogisticRegression(C=1.0).fit(((x[q]-m)/s)[:,None],e[q]).predict_proba([[(x[t]-m)/s]])[0,1]
    return p,e,y
def pct(total): return 100*(1209600/total-1)
def difficulty(epochs,snaps,first):
    """epochs: dict k -> (start_height,start_seconds,relative change at its end or None); snaps: (day,height,seconds)"""
    ch={k:v[2] for k,v in epochs.items() if v[2] is not None};rel={k:1/(1+c) for k,c in ch.items()};by={k:[] for k in epochs};ks=sorted(epochs);hs=np.array([epochs[k][0] for k in ks])
    for i,hh,a in snaps:
        j=np.searchsorted(hs,hh,'right')-1
        if j>=0: by[ks[j]].append((i,hh-hs[j]+1,a-epochs[ks[j]][1]))
    second={}
    for k in ch:
        mid=[(n,el) for _,n,el in by[k] if 1001<=n<1301]
        if mid: n,el=mid[0];tot=rel[k]*1209600;second[k]=np.log(((tot-el)/(2016-n))/(tot/2016))
    out=[]
    for k in ks:
        if k<first: continue
        past=[j for j in ch if j<k];x=np.log([rel[j] for j in past]);k1=1/max(np.mean((np.exp(x)-1)**2)-1/2016,1e-4)
        tr=[j for j in past if j-1 in second];sx=np.array([second[j-1] for j in tr]);ty=np.log([rel[j] for j in tr]);be=(sx@ty)/(sx@sx) if len(tr)>5 else 0
        c=np.exp(be*second.get(k-1,0));k2=1/max(np.mean((np.exp(ty-be*sx)-1)**2)-1/2016,1e-4)
        for i,n,el in by[k]:
            if n<1 or n>=2016 or el<=0: continue
            m=2016-n;d=dict(epoch=k,day=i,n=n,el=el,act=100*ch[k] if k in ch else np.nan,none=0.,known=pct(el+m*600),pace=pct(el+m*el/n))
            for nm,kk,cc in (('D1',k1,1.),('D2',k2,c)):
                th=(el+600*cc*kk)/(n+kk);fq=stats.f.ppf(TAU,2*m,2*(n+kk));d.update({nm:pct(el+m*th),nm+'lo':pct(el+m*th*fq[1]),nm+'hi':pct(el+m*th*fq[0]),nm+'th':th,nm+'a':n+kk})
            out.append(d)
    return pd.DataFrame(out)
