"""Published swing forecast against an artificial one with exactly 5% lower QLIKE; own code: plain interpolation in logs, no noise."""
import sys,json; sys.path.insert(0,'../../round4/risk/scripts')
import numpy as np, forecast as fc
from scipy.optimize import brentq
d=json.load(open('../../forecast-models/round2/bitstamp.json')); d={k:tuple(map(float,v)) for k,v in d.items() if fc.START<=k<='2026-12-22'}
M=fc.Market(d); days=M.days; ix={x:i for i,x in enumerate(days)}; r=np.expm1(M.ret)
def go(w0,per,bp):
    prev=0.; out=[]
    for w,t in zip(w0,per): out.append(w*r[t+1]-bp/1e4*abs(w-prev)); prev=w*(1+r[t+1])/(1+w*r[t+1])
    return np.array(out)
ql=lambda y,f:(y/f-np.log(y/f)-1).mean()
for h in (1,7):
    f=fc.volatility(M.var,M.ret,M.weekday,h,range(400,len(days)))['model']; y=fc.later_mean(M.var,h)
    P=[np.arange(ix[a],ix[b]-h+1) for a,b in (('2020-01-01','2022-12-31'),('2023-01-01','2026-12-22'))]
    for bp in (10,50):
        R={}
        for cut in (0,.05,.2,.4,1.):
            z=[]
            for per in P:
                yy,ff=y[per],f[per]; k=0 if cut==0 else 1 if cut==1 else brentq(lambda k:ql(yy,ff**(1-k)*yy**k)-(1-cut)*ql(yy,ff),0,1)
                z.append(go(np.minimum(1,.4/np.sqrt(365*ff**(1-k)*yy**k)),per,bp))
            R[cut]=z
        hold=[go(np.ones(len(p)),p,bp) for p in P]; ab=np.concatenate
        vol=ab(R[0]).std()/ab(hold).std()
        print(f"S{h} {bp} bp: "+"; ".join(f"-{int(100*c)}%: A {36500*z[0].mean():.2f} B {36500*z[1].mean():.2f} AB {36500*ab(z).mean():.2f} Sharpe {ab(z).mean()/ab(z).std()*365**.5:.2f}" for c,z in R.items())+f" | hold at equal risk {36500*ab(hold).mean()*vol:.2f} (Sharpe {ab(hold).mean()/ab(hold).std()*365**.5:.2f})")
