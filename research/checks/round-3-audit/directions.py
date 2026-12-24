from audit import *
sys.path.insert(0,str(a/'scripts'))
import panel,lib,warnings
from scipy.special import expit,logit
warnings.filterwarnings('ignore');raw=panel.load(a/'data',lambda *args:None);btc,eth,ex=panel.derive(raw);dates=pd.to_datetime(raw['dates']);n=len(dates);r=load(a/'results.json')['direction'];S=pd.Series
B,E=[lib.features(lib.signals(j)) for j in (btc,eth)]
def labels(P,h):
 c=S(P['c']);diff=c.shift(-h)-c;y=(diff>0).astype(float).where(diff.notna());return y.values,y.shift(h).expanding(365).mean().values

def slopes(X,y,base,h):
 out=np.full_like(X,np.nan);off=logit(base);idx=np.flatnonzero(np.isfinite(X).all(1)&np.isfinite(off+y));m=X.shape[1];b0=np.zeros(m);pen=np.eye(m)*100*h
 for t in range(0,n,7):
  j=idx[idx<=t-h]
  if len(j)<365:continue
  u=X[j];D=off[j];a=y[j]
  for _ in range(10):
   p=expit(D+u@b0);step=np.linalg.solve((u.T*(p*(1-p)))@u+pen,u.T@(a-p)-pen@b0);b0+=step
   if np.linalg.norm(step)<1e-11:break
  out[t:t+7]=b0
 return out
ps=[];alt=[];const=0
for h in (1,7,30):
 y,base=labels(btc,h);ye,be=labels(eth,h);lb=[];le=[];edges=[]
 for k in range(1,9):
  name='K'+str(k);row=next(t for t in r if t['cand']==name and t['h']==h);d0,d1,d2=(2023,2024,2025) if k==7 else (2020,2022,2023);periods=[(dates.year>=d0)&((dates+pd.Timedelta(days=h)).year<=d1),dates.year>=d2]
  if k!=8:
   w=slopes(B[name],y,base,h);l=(B[name]*w).sum(1);el=(E[name]*w).sum(1);lb.append(l);le.append(el)
  else:l=.5*np.nanmean(lb[:6],0);el=.5*np.nanmean(le[:6],0)
  prob=expit(logit(base)+l);Q=expit(logit(be)+el);ok=np.isfinite(prob+y);T=(periods[0]|periods[1])&ok;U=(periods[0]|periods[1])&np.isfinite(Q+ye);const+=int(np.min(prob[T])>=.5)
  def confidence(z):
   cut=S(abs(z)).expanding(250).quantile(.8).shift().values;return np.where(np.isfinite(cut),abs(z)>=cut,np.nan)
  cf=confidence(l);ce=confidence(el);es=((Q-be)*(ye-be))[U].mean();assert np.isclose(es,row['ether']['stat']);V=U&(ce==1)
  if V.sum()>=20:assert np.isclose((np.sign(el)*(ye-be))[V].mean(),row['ether']['conf_edge'])
  for nm,mask in zip('AB',periods):
   t=mask&ok;j=t&(cf==1);ref=row['periods'][nm];assert ref['n_conf']==j.sum() and np.isclose(ref['brier']['model'],np.mean((prob[t]-y[t])**2))
   if j.sum()>=20:assert np.isclose(ref['conf_hit'],np.mean((l[j]>0)==(y[j]>0)))
  def test(d):return max(nw(d,h),boot(d,max(28,2*h),False,20261223))
  d=(y-base)*(prob-base);edge=(y-base)*np.sign(l);Tc=T&np.isfinite(cf);u=(edge*cf)[Tc];pc=test(u) if (cf[Tc]==1).any() else 1;pa=test(d[T]);assert np.isclose(pc,row.get('p_conf') or 1) and np.isclose(pa,row['p_all']);ps.extend([pa,pc]);alt.extend([test(edge[T]),pc]);
  limit=hac(edge[T],max(7,2*h-2))*(stats.norm.isf([.05,.05/48])+stats.norm.isf(.2));assert np.allclose(limit,row['mde_lean_edge']);edges.append(limit*100)
  if k==1 and h==7:print('edge',edge[T].mean(),alt[-2],pa,es);print('actual hit',np.mean((l[T]>0)==(y[T]>0)),np.mean(np.where(l[T]>0,base[T],1-base[T])))
  if pc!=1:assert np.allclose(hac(u,max(7,2*h-2))*(stats.norm.isf([.05,.05/48])+stats.norm.isf(.2))/cf[Tc].mean(),row['mde_conf_edge'])
 print('mde',h,np.min(edges,0),np.max(edges,0))
print('constant rows',const,'alt 7d',holm(alt)[16],'original min',min(holm(ps)))
