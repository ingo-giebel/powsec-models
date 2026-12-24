from common import *
import pickle
from datetime import datetime,UTC

def load(m):
    z={}
    for ms,v in json.loads((FM/'round3-direction/data/btc-dvol-hourly.json').read_text()):
        stamp=datetime.fromtimestamp(ms/1000,UTC)
        if stamp.hour==22 and stamp.minute==0:z[stamp.date().isoformat()]=float(v)/100
    return np.array([z.get(d,np.nan) for d in m.days])

def har(r):
    var=r*r; y=365*fc.later_mean(var,30);g=np.maximum(1e-10,var);x=np.c_[np.ones(len(r)),*(fc.log_mean(g,k) for k in (1,7,30))]; f=np.full_like(y,np.nan)
    for j in range(400,len(var)-30):
        b=slice(30,j-29);z=np.log(np.maximum(1e-10,y[b]));beta=np.linalg.lstsq(x[b],z,rcond=None)[0];e=z-x[b]@beta
        f[j]=np.exp(x[j]@beta+e.var(ddof=4)/2)
    return y,f

def spread(p,d,sgn):
    # Full bid-ask vol width s: P(s) = P(0) - s*E[D] + s^2 E[side]/4.
    v=d*d-sgn*p
    return np.where((p>0)&(v>=0),200*p/(d+np.sqrt(np.maximum(0,v))),0.)

def run(m,d):
    y,f=har(m.ret);cut=m.days.index('2023-06-30');r2=m.ret.copy();r2[cut+1:]=.04
    d2=d.copy();d2[cut+1:]=1.;_,g=har(r2)
    assert np.array_equal(f[:cut+1],g[:cut+1],equal_nan=True)
    assert np.array_equal((d*d>f)[:cut+1],(d2*d2>g)[:cut+1]);parts={}
    for p in 'AB':
        j=bounds(m,30,p);i=j[np.isfinite(d[j])]; a=y[i];v=d[i];h=f[i]
        v5=exact(h,a,5,SEED+int(i[0]));parts[p]=(i,a,v,h,v5)
    parts['AB']=tuple(np.concatenate(x) for x in zip(parts['A'],parts['B']))
    out=dict(internal='Exploration only. No publication or executable option prices. Spread is full width in annual vol points; payoff in annual decimal variance units.',perturb_through=m.days[cut],periods={})
    for p,(i,a,v,h,v5) in parts.items():
        n=len(a);s=blockstarts(n,9999);z=out['periods'][p]=dict(n=n,first=m.days[i[0]],last=m.days[i[-1]],loss=fc.qlike(a,h).mean(),synthetic_loss=fc.qlike(a,v5).mean())
        base=np.where(v*v>=h,1.,-1.);dlt=v*v-a;prev=None
        for k,side in [('HAR',base),('synthetic5',np.where(v*v>=v5,1.,-1.)),('always_sell',np.ones(n)),('always_buy',-np.ones(n))]:
            x=dlt*side;diff=x-dlt*base;u=np.c_[x,v,side,diff];b=np.vstack([u.mean(0),bmeans(u,s)]);br=spread(*b[:,:3].T)
            if k=='HAR':prev=br
            z[k]=dict(share_sell=(side>0).mean(),switches_from_HAR=np.sum(side!=base),payoff=[x.mean(),*ci(b[1:,0])],gain_vs_HAR=[diff.mean(),*ci(b[1:,3])],full_width=[br[0],*ci(br[1:])],width_diff=[br[0]-prev[0],*ci(br[1:]-prev[1:])],nominal_detect80=2.4865*b[1:,3].std())
    return out
if __name__=='__main__':
    with open('inputs.pkl','rb') as file:m=pickle.load(file)[1][0]
    dump('variance-private.json',run(m,load(m)))
