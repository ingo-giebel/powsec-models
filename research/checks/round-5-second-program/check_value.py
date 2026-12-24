"""Own recalculation of the main numbers of lane V, from the raw daily file; no code of the lane is used."""
import json, numpy as np
from datetime import date
d=json.load(open('../../forecast-models/round2/bitstamp.json')); days=[x for x in sorted(d) if x<='2026-12-22']
P=np.array([d[x] for x in days],float); o,h,l,c=P.T
gk=np.maximum(.5*np.log(h/l)**2-(2*np.log(2)-1)*np.log(c/o)**2,1e-7)
r=np.r_[np.nan,c[1:]/c[:-1]-1]; ix={x:i for i,x in enumerate(days)}
def origins(a,b): return np.arange(ix[a],ix[b])      # origin t, return t+1 <= b
A=origins('2020-01-01','2022-12-31'); B=origins('2023-01-01','2026-12-22'); print('n',len(A),len(B))
R=np.r_[r[A+1],r[B+1]]; print('mean |r| %.4f%%  mean r %.4f%% a day; hold per year %.1f%%'%(100*abs(R).mean(),100*R.mean(),36500*R.mean()))
s=np.where(R>=0,1.,-1.); n=len(R)
def net(m,c): # long/short, expected
    return (R*m).mean()-c*((1-(m[1:]*m[:-1])).sum()+1)/n
def solve(c,ref):
    lo,hi=.5,1.
    for _ in range(60):
        p=(lo+hi)/2
        if net((2*p-1)*s,c)>ref: hi=p
        else: lo=p
    return hi
for bp in (0,5,10,25,50):
    c0=bp/1e4; print(bp,'bp  hits to beat cash %.2f%%  to beat cash and hold %.2f%%'%(100*solve(c0,0),100*max(solve(c0,0),solve(c0,R.mean()-c0/n))))
# simulation instead of the formula
g=np.random.default_rng(1); 
for p in (.55,.5533):
    x=np.mean([(lambda z:(z*R).mean()-1e-3*(abs(np.diff(z)).sum()+1)/n)(np.where(g.random(n)<p,s,-s)) for _ in range(3000)]); print('p',p,'simulated net per year at 10 bp %.1f%%, hold %.1f%%'%(36500*x,36500*(R.mean()-1e-3/n)))
# volatility targeting, 40% a year, cap 1, 10 bp
def run(f,bp=10,target=.4,cap=1):
    out=[]
    for per in (A,B):
        w=np.minimum(cap,target/np.sqrt(365*f[per])); prev=0.; ret=[]
        for k,t in enumerate(per):
            ret.append(w[k]*r[t+1]-bp/1e4*abs(w[k]-prev)); gross=1+w[k]*r[t+1]; prev=w[k]*(1+r[t+1])/gross
        out.append(np.array(ret))
    return out
m30=np.convolve(gk,np.ones(30)/30)[:len(gk)]
a,b=run(m30); ab=np.r_[a,b]; print('30-day rule: net per year A %.2f B %.2f pooled %.2f  Sharpe %.2f'%(36500*a.mean(),36500*b.mean(),36500*ab.mean(),ab.mean()/ab.std()*365**.5))
import pickle,sys; sys.path.insert(0,'../../round4/risk/scripts')
