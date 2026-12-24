import os
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[k]='1'
import numpy as np,pandas as pd,json
from pathlib import Path as P
from scipy.special import expit,logit
from scipy.stats import t as student
df=pd.DataFrame.from_dict(json.loads(P('../../forecast-models/round2/bitstamp.json').read_text()),orient='index').sort_index().loc[:'2026-12-22']; D=pd.to_datetime(df.index);assert D.equals(pd.date_range('2011-08-18','2026-12-22')); n=len(D); I=np.arange(n); at=D.get_loc; s=at('2015-07-20');st=at('2016-03-26');a=at('2020-01-01');b=at('2023-01-01');wd=D.day_of_week.to_numpy();tom=(wd+1)%7
roll=lambda x,k:pd.Series(x).rolling(k).mean().values
ix=lambda k:np.r_[a:b-k,b:n-k]; yrs=range(2020,2027)
def logistic(X,y,t,init=None):
 m=X.mean(0);sd=X.std(0).clip(1e-10);Z=np.c_[np.ones(len(X)),(X-m)/sd]; w=np.zeros(Z.shape[1]) if init is None else init; ridge=np.eye(len(w));ridge[0,0]=0
 for j in range(25):
  p=expit(Z@w);d=np.linalg.solve((Z.T*(p*(1-p)))@Z+ridge,Z.T@(y-p)-ridge@w);w=w+d
  if abs(d).max()<1e-10:break
 return expit(w[0]+((t-m)/sd)@w[1:]),w
def ols(X,Y,t):
 w=np.linalg.solve(X.T@X,X.T@Y);f=t@w;return np.exp(f+.5*np.var(Y-X@w,ddof=len(w))),np.exp(.5*f)
def data(bad=False):
 O,H,L,C=np.log(df.values[:,:4]).T.copy();hr=np.load('../shared-data/btc-1h.npz');assert (np.diff(hr['ts'])==3600).all();hc=hr['close'].reshape(-1,24);v=hr['volume'].reshape(-1,24).sum(1);m=len(v);cut=at('2021-06-30')+1
 if bad:
  rng=np.random.default_rng(42);C[cut:]=rng.normal(6,.3,n-cut);O[cut:]=C[cut:]-.05;H[cut:]=C[cut:]+.25;L[cut:]=C[cut:]-.4;hc[cut-n+m:]=np.exp(C[cut:,None]);v[cut-n+m:]=1
 r=np.diff(C,prepend=C[0]);g=(.5*(H-L)**2-(np.log(4)-1)*(C-O)**2).clip(1e-7);neg=np.minimum(r,0);logs=np.array([np.log(roll(g,k)) for k in (1,7,30,90)]).T;X=np.c_[logs,tom==5,tom==6,tom==0,neg,7*roll(neg,7)];B=np.full((n,7),np.nan);Y=np.c_[np.roll(g,-1),np.roll(roll(g,7),-7),np.roll(r,-1),np.roll(pd.Series(L).rolling(7).min().values,-7)-C<=np.log(.9)];Y[-7:,[1,3]]=np.nan;Y[-1]=np.nan
 for j,k in enumerate([1,7]):
  Z=np.c_[np.ones(n),X[:,[0,1,2]+([4,5,6] if j==0 else [])+[7,8]]];y=np.log(Y[:,j]);
  for t in range(s+120,n):
   sl=slice(s+29,t-k+1);B[t,j],B[t,5+j]=ols(Z[sl],y[sl],Z[t])
 z=Y[:,2]/np.sqrt(B[:,0]);w=None
 for t in range(s+120,n):
  if t>=st:B[t,2:4]=np.quantile(z[s+120:t],[.05,.95])*np.sqrt(B[t,0]);
  B[t,4],w=logistic(logs[89:t-6,1:],Y[89:t-6,3],logs[t,1:],w)
 X=np.c_[X,np.log(B[:,:2]),logit(B[:,4].clip(.0001,.9999))];u=np.diff(np.log(hc.ravel()),prepend=0).reshape(-1,24);seq=np.full((n,30),np.nan);seq[-m:]=np.c_[logs[-m:,0],r[-m:],np.log((u*u).sum(1).clip(1e-8)),np.log((H-L)[-m:].clip(1e-4)),np.log((v/np.r_[np.nan,roll(v,30)[:-1]]).clip(.001,1000)),np.log(abs(u)+.0001),wd[-m:]>=5];return X,seq,Y,B,g,C

def prob(x,h):
 m=len(x);mu=x.mean();u=x-mu;q=max(7,2*h-2);v=u@u+2*sum((1-j/(q+1))*(u[j:]@u[:-j]) for j in range(1,q+1));p=student.sf(mu*np.sqrt(m*(m+1-2*h+h*(h-1)/m)/v),m-1);cs=np.r_[0,u.cumsum()];j=np.random.default_rng(20261224).integers(0,m-27,(9999,(m+27)//28));end=np.minimum(np.arange(j.shape[1])*28+28,m)-np.arange(j.shape[1])*28;return max(p,(1+(((cs[j+end]-cs[j]).sum(1))>=mu*m).sum())/10000)
if __name__=='__main__':
 x=data();np.savez('base.npz',*x);u=data(True);cut=at('2021-06-30')+1
 for j in range(6):
  k=cut-(7 if j==2 else 0);print(j,np.nanmax(abs(x[j][:k]-u[j][:k])));assert np.array_equal(x[j][:k],u[j][:k],equal_nan=True);assert not np.array_equal(x[j],u[j],equal_nan=True)
 np.savez('bad.npz',*u);print('perturbation passed',st,n,s,flush=True)
