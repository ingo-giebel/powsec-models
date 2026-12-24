import json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
ROOT=Path(__file__).resolve().parents[2]
FM=ROOT/'forecast-models'; RISK=ROOT/'round4/risk'
REPO=ROOT/'repository'
sys.path.insert(0,str(REPO/'programs/python'))
import forecast as fc
SEED=20261224; COST=[0,5,10,25,50]; DROPS=[1,2,5,10,20,40]
PERIODS={'dev':('2016-07-01','2019-12-31'),'A':('2020-01-01','2022-12-31'),'B':('2023-01-01','2026-12-22')}

def clean(x):
    if isinstance(x,dict):return {str(k):clean(v) for k,v in x.items()}
    if isinstance(x,(list,tuple,np.ndarray)):return [clean(i) for i in x]
    if isinstance(x,(float,np.floating)):return float('%.10g'%x) if np.isfinite(x) else None
    if isinstance(x,np.bool_):return bool(x)
    if isinstance(x,np.integer):return int(x)
    return x

def dump(name,x):
    Path(name).write_text(json.dumps(clean(x),allow_nan=False,indent=1)+'\n')

def bounds(m,h,p,step=1):
    a,b=PERIODS[p];return np.arange(m.days.index(a),m.days.index(b)-h+1,step)

def exact(f,y,drop,seed,stress=False):
    # Invert exp(x)-x-1 on the original side of zero. Adjacent pairs share
    # equal and opposite random loss offsets. Not an investable forecast.
    a=drop/100; x=np.log(y/f); loss=np.expm1(x)-x
    r=np.random.default_rng(seed); k=len(x)//2
    noise=.8*min(a,1-a)*np.minimum(loss[0:2*k:2],loss[1:2*k:2])*r.uniform(-1,1,k)
    q=(1-a)*loss; q[0:2*k:2]+=noise; q[1:2*k:2]-=noise
    lo=np.zeros_like(x); hi=np.ones_like(x)
    for _ in range(50):
        u=(lo+hi)*.5; z=x*u; left=(np.expm1(z)-z)<q
        lo=np.where(left,u,lo);hi=np.where(left,hi,u)
    z=x*(lo+hi)*.5
    if stress: # Same QLIKE path, wrong side on 10% of days (illustrative).
        flip=r.random(len(x))<.10
        l=np.zeros_like(z); t=np.where(z>0,q+2,np.log1p(q+1)+3)
        for _ in range(60):
            v=(l+t)/2; b=-np.sign(z)*v; left=np.expm1(b)-b<q
            l=np.where(left,v,l); t=np.where(left,t,v)
        z=np.where(flip,-np.sign(z)*(l+t)/2,z)
    out=y*np.exp(-z)
    assert np.isclose(fc.qlike(y,out).mean(),(1-a)*loss.mean(),rtol=1e-9,atol=1e-12)
    return out

def blockstarts(n,B,block=28,seed=SEED):
    k=(n+block-1)//block; rng=np.random.default_rng(seed)
    return rng.integers(0,n-block+1,(B,k))

def bmeans(x,start,b=28):
    x=np.asarray(x); n=len(x); end=start+b; end[:,-1]=start[:,-1]+n-b*(start.shape[1]-1)
    cs=np.cumsum(x,axis=0); cs=np.concatenate((np.zeros_like(cs[:1]),cs))
    if x.ndim==1:return (cs[end]-cs[start]).sum(1)/n
    return np.stack([((v[end]-v[start]).sum(1)/n) for v in cs.T],1)

def ci(x):return np.percentile(x,[2.5,97.5],axis=0).T

def nw(x,h):
    n=len(x); u=x-x.mean(); lag=max(7,2*(h-1)); v=u@u+2*sum((1-j/(lag+1))*(u[j:]@u[:-j]) for j in range(1,lag+1))
    return np.sqrt(max(0,v))/n/np.sqrt((n+1-2*h+h*(h-1)/n)/n)

def test(x,h,start):
    boot=bmeans(x,start); se=nw(x,h); mean=x.mean(); pn=stats.t.sf(mean/se,len(x)-1) if se else float(mean<=0)
    pb=(1+np.sum(boot-mean>=mean))/(1+len(boot)); mx=max(se,boot.std(ddof=1))
    return dict(gain=mean,interval=ci(boot),NW=pn,block=pb,p=max(pn,pb),SE=mx,detect80=2.4865*mx,detect80_family=3.0831*mx)

def holm(ps):
    idx=np.argsort(ps); z=np.empty(len(ps)); z[idx]=np.minimum(1,np.maximum.accumulate(np.array(ps)[idx]*np.arange(len(ps),0,-1)));return z
