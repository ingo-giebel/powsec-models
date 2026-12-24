from frozen import *
from scipy.signal import lfilter
from scipy.optimize import minimize
X,H,Y,B,g,C=np.load('base.npz').values();kind=np.where(wd>=5,wd,0)
def block():
 d=F['D5'];epoch=d.epoch.values;sec=2016*600;remaining=lambda pct:sec/(1+pct/100)-d.elapsed.values
 w=np.log(remaining(d.low.values)/remaining(d.high.values));z=np.log(remaining(d.actual.values)/d.seconds_left.values)/w;lim=np.log(np.maximum(remaining(-5),1e-10)/d.seconds_left.values)/w;pred=d['Published distribution'].values.copy();bl=d.blocks.values
 for t in range(len(d)):
  old=(epoch<epoch[t])&(abs(bl-bl[t])<=201.6)
  if old.sum()>=50:pred[t]=np.mean(z[old]>=lim[t])
 mask=(d.day>='2020-01-01').values;print('D5',np.mean(abs(pred[mask]-d['Past surprises'].values[mask])),np.max(abs(pred[mask]-d['Past surprises'].values[mask])));np.save('d5',pred)
 for h in [1,7]:
  for tag in ['GARCH','GJR','Realized GARCH']:
   raw=F['raw',h,tag];ratio=Y[:,int(h==7)]/raw;f=raw.copy()
   for t in ix(h):
    z=I[s:t-h+1];z=z[kind[z+1]==kind[t+1]] if h==1 else z;f[t]*=np.nanmean(ratio[z])
   print('scale',h,tag,np.nanmax(abs(f[ix(h)]/F['S',h,tag][ix(h)]-1)))
def tail(coin,alpha):
 if coin=='btc':start=at('2012-01-01');c=C[start:];dates=D[start:];off=start
 else:
  u=np.load('../shared-data/'+coin+'-1h.npz');j=(len(u['ts']))%24;assert (np.diff(u['ts'])==3600).all();c=np.log(u['close'][j+23::24]);dates=D[-len(c):];off=0
 r=np.diff(c,prepend=c[0])*100;wd=dates.day_of_week.to_numpy();wk=np.where(wd>=5,wd,0);k=len(r);tag='V'+str(round(100*alpha));out=np.full((k,2),np.nan);rule=out.copy();params=None
 for t in range(500,k-1,28):
  end=min(k-1,t+28);fac=np.array([np.mean(abs(r[1:t+1][wk[1:t+1]==l]))/np.mean(abs(r[1:t+1])) for l in [0,5,6]]);f=fac[np.searchsorted([0,5,6],wk)];v=r[:end]/f[:end];up=v.clip(min=0);dn=(-v).clip(min=0);init=-np.quantile(v[1:251],alpha)
  def pred(p,l):
   a,b,c,d=p;return lfilter([1],[1,-b],a+c*up[:l]+d*dn[:l],zi=[init*b])[0].clip(.01)
  def loss(p):
   e=v[1:t+1]+pred(p,t);return np.maximum(alpha*e,(alpha-1)*e).sum()
  cand=[(.12,.83,.08,.23)] if params is None else [params];params=min([minimize(loss,x,method='Nelder-Mead',bounds=[(.0001,10),(0,.999),(0,3),(0,3)],options={'maxiter':250}).x for x in cand],key=loss);q=-pred(params,end);ratio=v[1:t+1]/q[:t];mult=max(1,np.mean(ratio[ratio>1]));out[t:end]=q[t:end,None]*f[t+1:end+1,None]*[1,mult]/100
 for t in range(500,k-1):
  u=np.arange(t-364,t+1);u=u[(wd[u]>=5)==(wd[t+1]>=5)] if alpha==.05 else u;z=r[u]/100;q=np.quantile(z,alpha);rule[t]=[q,z[z<=q].mean()]
 prefix=('V',coin,tag);get=lambda name:F[prefix+(name,)][off:];base=get('last 365 days'+(', weekday' if alpha==.05 else ''));y=np.roll(r,-1)/100
 def fz(z):
  q,e=z.T;return np.log(-e)+q/e-1+np.minimum(y-q,0)/(alpha*e)
 stored=get('CAViaR');diff=abs(base-rule);print(coin,tag,'rule',np.nanmax(diff[-2500:],axis=0),'forecast',np.nanmedian(abs(out-stored),axis=0));losses=np.array([fz(x) for x in [get('GJR, past surprises'),get('GJR, extreme-value tail'),stored,(stored+base)/2,(out+rule)/2,get('present model'),get('all days'),get('all days, weekday'),get('last 365 days'),get('last 365 days, weekday')]]);losses[:,:500]=np.nan;return np.pad(losses,((0,0),(n-k,0)),constant_values=np.nan)
if __name__=='__main__':
 block()
 for alpha in [.05,.01]:
  v=np.stack([tail(c,alpha) for c in (['btc'] if alpha==.05 else ['btc','eth','bch','ltc','xrp','xlm'])]);np.save('tail'+str(alpha),v)
  for x in [v[0],np.nanmean(v,axis=0)]:
   print('development',np.round(np.nanmean(x[:5,at('2016-07-01'):a-1],axis=1),5));
   for i in [3,4]:
    j=ix(1);delta=100*(x[5:]-x[i]);print('gain vs present and 4 rules',i,np.round(delta[:,j].mean(1),3),'p',round(max(prob(z[j],1) for z in delta[1:]),5))
