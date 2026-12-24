from data import *
import pandas as pd
from scipy.optimize import linprog
from scipy.sparse import hstack,eye
from scipy.stats import norm,t
from scipy.special import logit
cut=pd.Timestamp('2023-01-01')
def fit(name,h,start='2016-03-26',first=2020):
 b=a[name];d=pd.DatetimeIndex(b['days']);assert d.equals(pd.date_range(d[0],'2026-12-22'));v=b['var'];x=b['static'];f=b['forecasts']['M'+str(h)];m=f['model'];y=np.sqrt(pd.Series(v).rolling(h).mean().shift(-h).values);np.testing.assert_allclose(y[:-h]**2,b['target']['y'+str(h)][:-h],rtol=1e-7)
 z=np.log(y/m);good=np.isfinite(z)&np.isfinite(x).all(1)&(d>=start);pred=np.full(len(y),np.nan);history=[]
 for yr in range(first,2027):
  jan=pd.Timestamp(yr,1,1);u=good&(d+pd.Timedelta(days=h)<jan);test=(d.year==yr);n=u.sum()
  if n<730:continue
  history.append(n);mask=np.ptp(x[u],axis=0)>0;X=x[:,mask];A=np.c_[np.ones(len(z)),(X-X[u].mean(0))/X[u].std(0)];p=A.shape[1]
  res=linprog(np.r_[np.zeros(p),np.ones(n*2)],A_eq=hstack((A[u],eye(n),-eye(n))),b_eq=z[u],bounds=[(None,None)]*p+[(0,None)]*(2*n),options={'threads':1});assert res.success;pred[test]=m[test]*np.exp(A[test]@res.x[:p]);
 ok=np.isfinite(pred)&np.isfinite(y)&((d>=cut)|(d+pd.Timedelta(days=h)<cut));L=pd.DataFrame(np.abs(np.stack([pred,m,*list(f.values())[:-1]],axis=1)-y[:,None])[ok]*100,index=d[ok]);assert not L.isna().any().any();print(name,h,start,L.index[0].date(),len(L),history[0],gain(L), 'best simple gap',L.mean()[2:].min()-L.mean()[1]);return L
def gain(L):return [round(float(100*(1-r[0].mean()/r[1].mean())),5) for r in (L[L.index<cut],L[L.index>=cut],L)]
def test(x,h):
 mu=x.mean();c=x-mu;n=len(x);k=max(7,2*h-2);se=np.linalg.norm(np.convolve(c,np.ones(k+1)))/np.sqrt(k+1)/n
 s=np.random.default_rng(20261224).integers(0,n-27,(9999,(n+27)//28));w=np.minimum(28,n-28*np.arange(s.shape[1]));p=np.r_[0,c.cumsum()];mc=(1+np.count_nonzero((p[s+w]-p[s]).sum(1)>=mu*n))/10000
 return np.array([norm.sf(mu/se),t.sf(mu/se*np.sqrt((n+1-2*h+h*(h-1)/n)/n),n-1),mc,se,mu])
for h in (1,7):
 losses=[fit(name,h) for name in a if name!='btc'];pool=pd.concat([r/r[1].mean() for r in losses]).groupby(level=0).mean();print('pooled',gain(pool),len(pool));print('opponents nw,hln,mbb,se,mean',np.array([test((pool[i]-pool[0]).values,h) for i in pool if i]));print('unscaled',gain(pd.concat(losses).groupby(level=0).mean()))
 for start,first in [('2016-03-26',2020),('2019-01-01',2021)]:
  r=fit('btc',h,start,first);x=r[1]-r[0];pn,pt,pm,se,mu=test(x.values,h);print('BTC B pp',x[x.index>=cut].mean(),'years',[(se*(norm.isf(alpha)+norm.ppf(.8))/mu)**2*len(r)/365.25 for alpha in [.05,.025]],pn,pt,pm)
