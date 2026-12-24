"""Own check of the closest miss of round 3a: 28-day momentum and the sign of the next 7 days (K1), from the protocol text."""
import json
import numpy as np
D='../round3-direction/data/'
b=json.load(open(D+'btc-bitstamp-round2.json')); days=sorted(b); o,h,l,c=np.log(np.array([b[d] for d in days],float)).T; n=len(days)
v=.5*(h-l)**2-(2*np.log(2)-1)*(c-o)**2
m90=np.full(n,np.nan); cs=np.r_[0,np.cumsum(v)]; m90[89:]=(cs[90:]-cs[:-90])/90
mom=np.full(n,np.nan); mom[28:]=c[28:]-c[:-28]; s=np.clip(mom/np.sqrt(28*m90),-3,3)
rng=np.random.default_rng(3)
for H in (1,7,30):
    y=np.full(n,np.nan); y[:-H]=(c[H:]>c[:-H]); p=np.full(n,np.nan); q=np.full(n,np.nan); beta=0
    z=np.full(n,np.nan)
    ok=np.where(np.isfinite(s))[0]
    for t in ok[180:]:
        w=s[ok[0]:t+1]; z[t]=np.clip((s[t]-w.mean())/w.std(),-4,4)
    base=np.array([np.nan]*n)
    for t in range(400,n): base[t]=y[:t-H+1].mean()
    L=lambda x: np.log(x/(1-x))
    for t in range(800,n):
        if (t-800)%7==0:
            i=np.arange(400,t-H+1); i=i[np.isfinite(z[i])]
            if len(i)<365: continue
            off=L(base[i]);
            for _ in range(30):
                pr=1/(1+np.exp(-off-beta*z[i])); g=((y[i]-pr)*z[i]).sum()/H-beta/.01; hh=(pr*(1-pr)*z[i]**2).sum()/H+1/.01; beta+=g/hh
                if abs(g/hh)<1e-9: break
        q[t]=base[t]; p[t]=1/(1+np.exp(-L(base[t])-beta*z[t]))
    for a,e in (('2020-01-01','2022-12-31'),('2023-01-01','2026-12-22'),('2020-01-01','2026-12-22')):
        i=np.arange(days.index(a),days.index(e)-H+1); f=y[i].mean(); cons=min(((y[i]-x)**2).mean() for x in (.5,q[i],f)); gain=100*(1-((y[i]-p[i])**2).mean()/cons)
        edge=np.sign(p[i]-q[i])*(y[i]-q[i]); d=(y[i]-q[i])*(p[i]-q[i]); B=max(2*H,28); k=int(np.ceil(len(i)/B)); cc=np.r_[0,np.cumsum(np.r_[d,d[:B]]-d.mean())]; st=rng.integers(0,len(i),(5000,k)); m=(cc[st+B]-cc[st]).sum(1)/(k*B)
        print(H,a[:4],e[:4],'n',len(i),'Brier gain vs best constant %.2f%%'%gain,'edge %.1f'%(100*edge.mean()),'p %.4f'%((1+(m>=d.mean()).sum())/5001),'up share %.1f%%'%(100*f),'beta %.3f'%beta)
