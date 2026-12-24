"""Sensitivity: score daily calls from the close of the trade (t+1) instead of the close of the call (t). Reads calls.csv and prices.csv only."""
import sys, numpy as np, pandas as pd
R=sys.argv[1] if len(sys.argv)>1 else ".."
c=pd.read_csv(R+'/calls.csv',parse_dates=['day']); p=pd.read_csv(R+'/check/prices.csv',index_col=0,parse_dates=[0])[['BTC','MSCI','TBILL']]
names=list(c.columns[5:]); print(len(names),names)
idx=p.index; P=p.values; t=idx.get_indexer(c.day); assert (t>=0).all()
last=lambda d: idx.searchsorted(d,side='right')-1
def right(y):
    b,m=y[:,0],y[:,1]; return np.where((b<0)&(m<0),2,np.where((b>m)&(b-m>=.5*abs(m)),0,np.where((m>b)&(m-b>=.5*abs(m)),1,-1)))
def holm(x):
    x=np.array(x);o=np.argsort(x);h=0;r=np.empty(len(x))
    for i,j in enumerate(o): h=min(1,max(h,(len(x)-i)*x[j])); r[j]=h
    return r
def run(tag,s,e,keep):
    y=P[e[keep]]/P[s[keep]]-1; k=right(y); A=100*(y-y.mean(1,keepdims=True)); n=len(k); off=np.arange(21,n-20); ix=(np.arange(n)[None]-off[:,None])%n
    print(f'\n{tag}: days {n}, always BTC hit {np.mean(k==0):.4f} adv {A[:,0].mean():.2f}'); rows=[]
    for m in names:
        q=c[m].map({'B':0,'M':1,'T':2}).values[keep]; S=q[ix]; h0=(q==k).mean(); g0=A[np.arange(n),q].mean(); h=(S==k).mean(1); g=A[np.arange(n)[None],S].mean(1)
        rows.append((m,h0,(1+(h>=h0-1e-12).sum())/(1+len(off)),g0,g.mean(),(1+(g>=g0-1e-12).sum())/(1+len(off))))
    H,G=holm([r[2] for r in rows]),holm([r[5] for r in rows])
    for r,a,b in zip(rows,H,G): print(f'{r[0]:40s} hit {r[1]:.4f} p {r[2]:.3f} holm {a:.2f} | adv {r[3]:.2f} (moved {r[4]:.2f}) p {r[5]:.4f} holm {b:.3f}')
d=c.day; e0=last(pd.DatetimeIndex(d+pd.Timedelta(days=30))); al=np.ones(len(t),bool)
run('A published: from close t to t+30d',t,e0,al)
run('B from close t+1, same end',t+1,e0,al)
e2=last(pd.DatetimeIndex(idx[t+1]+pd.Timedelta(days=30))); run('C from close t+1, 30 days from there',t+1,e2,idx[t+1]+pd.Timedelta(days=30)<=idx[-1])
