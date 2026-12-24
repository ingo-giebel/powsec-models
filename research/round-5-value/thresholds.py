from common import *
from scipy.special import erf
from scipy.optimize import brentq

def moments(r,m,flat):
    g=(r*m).mean(-1); u=1-(m[...,1:]*m[...,:-1]).sum(-1)/r.shape[-1]
    if flat:g=(r.mean(-1)+g)/2;u=(u+m[...,0]/r.shape[-1])/2
    return g,u

def hitroot(r,c,flat,beat):
    n=r.shape[-1]; s=np.where(r>=0,1.,-1.)
    # sign-correctness k=2*p-1, solve a*k^2+b*k+d>=0.
    a=c*(s[...,1:]*s[...,:-1]).sum(-1)/n
    b=np.abs(r).mean(-1)-flat*c*s[...,0]/n
    d=flat*r.mean(-1)-c-beat*(1+flat)
    det=b*b-4*a*d
    k=np.where(d>=0,0,np.where((det>=0)&(a+b+d>=0),-2*d/(b+np.sqrt(np.maximum(0,det))),np.inf))
    return .5*(1+k)

def moveroot(r,c,flat,beat):
    # Broadcast across bootstrap draws. MSE vs no-change; conditional expectation over N(0,1) innovations.
    rms=np.sqrt((r*r).mean(-1)); lo=np.zeros_like(rms); hi=np.ones_like(rms)
    def gap(z):
        x=np.sqrt(z/(2*np.maximum(1-z,1e-20)))/rms
        m=erf(x[...,None]*r);g,u=moments(r,m,flat);return g-c*u-beat
    easy=gap(lo)>=0; hard=gap(hi)<0
    for _ in range(32):
        mid=(lo+hi)/2; go=gap(mid)<0; lo=np.where(go,mid,lo); hi=np.where(go,hi,mid)
    return np.where(easy,0.,np.where(hard,np.inf,hi))

def simulate(r,p,q,rng,N=2048):
    # One signal draw per observation, independent over time given the realized path.
    n=len(r); z=rng.standard_normal((N,n)); pred=q*r+np.sqrt(q*(1-q)*np.mean(r*r))*z
    up=r>=0; u=rng.random(z.shape)<p
    out={'hit_MC':u.mean(),'R2_MC':1-np.mean((pred-r)**2)/np.mean(r*r)}
    for key,sign in [('direction',np.where(u==up,1.,-1.)),('price_change',np.where((pred if q else z)>=0,1.,-1.))]:
        out[key]={}
        for flat in [False,True]:
            v=(sign+flat)/(1+flat);g=(v*r).mean(1);turn=np.abs(np.diff(v,axis=1,prepend=0)).mean(1)
            out[key]['LF' if flat else 'LS']=(g.mean(),turn.mean(),g.std()/np.sqrt(N))
    return out

def summary(r,h,B=999,MC=2048):
    n=len(r); s=np.where(r>=0,1.,-1.); b=28//h; starts=blockstarts(n,B,b)
    idx=(starts[:,:,None]+np.arange(b)).reshape(B,-1)[:,:n]; rr=np.r_[r[None,:],r[idx]]
    mu=rr.mean(1);ms=np.mean(rr**2,1);factor=365/h; rms=np.sqrt(ms)
    out=dict(n=n,mean=mu[0],mean_abs=np.abs(r).mean(),rms=rms[0],costs={},MC=simulate(r,.55,.05,np.random.default_rng(SEED+h),MC))
    maps={'direction':.1*np.where(rr>=0,1.,-1.),'price_change':erf(np.sqrt(.05/.95/2)*rr/rms[:,None])}
    for c0 in COST:
        c=c0*1e-4; buy=mu-c/n; out['costs'][c0]={}
        for flat in [0,1]:
            tag='LF' if flat else 'LS'; row=out['costs'][c0][tag]={}
            for k,beat in [('cash',np.zeros_like(mu)),('hold',buy),('both',np.maximum(0,buy))]:
                # cash and hold thresholds separately; both from their maximum below
                if k=='both':continue
                for name,fn in [('hit',hitroot),('R2',moveroot)]:
                    result=fn(rr,c,flat,beat)
                    row[name+'_'+k]=[result[0],*ci(result[1:])];row['_'+name+k]=result
            for name in ['hit','R2']:
                result=np.maximum(row.pop('_'+name+'cash'),row.pop('_'+name+'hold'))
                row[name+'_both']=[result[0],*ci(result[1:])]
            for name,m in maps.items():
                g,u=moments(rr,m,flat);delta=factor*(g-c*u-np.maximum(0,buy));profit=factor*(g-c*u)
                row[name]=dict(net=[profit[0],*ci(profit[1:])],excess_both=[delta[0],*ci(delta[1:])],gross=g[0],turn=u[0])
            row['MC_at_both_threshold']=simulate(r,row['hit_both'][0],row['R2_both'][0],np.random.default_rng(SEED+flat+c0),min(MC,512))
    # 55% on small versus large moves; wrong on the other 45%.
    order=np.argsort(np.abs(r));out['hit_size_stress']={}
    for label,idx0 in [('small',order),('large',order[::-1])]:
        v=-s.copy();v[idx0[:round(.55*n)]]*=-1
        out['hit_size_stress'][label]={'hits':np.mean(v==s),'gross_long_short':(v*r).mean(),'turn':np.abs(np.diff(v,prepend=0)).mean()}
    return out

def run(m,B=999,MC=2048):
    out={}
    for h in [1,7]:
        for p in ['A','B','AB']:
            i=np.concatenate([bounds(m,h,k,h) for k in p]);r=np.expm1(m.close[i+h]-m.close[i]);out[str(h)+p]=summary(r,h,B,MC)
            print('thresholds',h,p)
    return out
if __name__=='__main__':
    import pickle
    with open('inputs.pkl','rb') as file:m=pickle.load(file)[1][0]
    dump('thresholds.json',run(m))
