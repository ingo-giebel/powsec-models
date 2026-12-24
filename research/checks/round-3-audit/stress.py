from audit import *
sys.path.insert(0,str(a/'scripts'))
import panel,lib,warnings
warnings.filterwarnings('ignore');raw=panel.load(a/'data',lambda *args:None);btc,eth,e=panel.derive(raw);dates=pd.to_datetime(raw['dates']);n=len(dates);w=(dates.day_of_week+1)%7>=5;bs=np.array([loadrow['vol'] if loadrow else np.nan for loadrow in map(load(a/'data/btc-bitstamp.json').get,raw['dates'])]);orig=lib.ols_roll
def rolling(X,y,k,minn=300,step=7):
 out=np.full(n,np.nan);ok=np.isfinite(X).all(1)&np.isfinite(y)
 for t in range(0,n,step):
  ix=np.arange(max(0,t-k+1-1461),t-k+1);j=ix[ok[ix]]
  if len(j)>=300:out[t:t+step]=np.c_[np.ones(n),X][t:t+step]@np.linalg.lstsq(np.c_[np.ones(len(j)),X[j]],y[j],rcond=None)[0]
 return out

def study(tag,h,y,rules,models,annual):
 if annual:
  done=pd.Series(y).shift(h)
  for wk in range(2 if h==1 else 1):
   for what in (['median'] if tag=='span' else ['mean','median','arithmetic']):
    z=(np.exp(done) if what=='arithmetic' else done);new=np.full(n,np.nan)
    for i in np.flatnonzero(dates.year>=2020):
     j=np.arange(i-364,i+1);j=j[w[j-h]==w[i]] if wk else j;new[i]=np.median(z.values[j]) if what=='median' else np.mean(z.values[j])
    rules[what+str(wk)]=np.log(new) if what=='arithmetic' else new
 f=lambda v:abs(v-y) if tag=='span' else (v-y)**2
 r=np.stack([f(v) for v in rules.values()]);end=dates+pd.Timedelta(days=h);A=(dates.year>=2020)&(end.year<=2022);B=(dates.year>=2023)&(end<=dates[-1]);
 for key,v in models.items():
  if key=='H1':continue
  pp=[];loss=f(v);assert np.isfinite(r[:,A|B]).all() and np.isfinite(loss[A|B]).all()
  for drop in [0,*range(2020,2027)] if not limited else [0]:
   sel=(dates.year!=drop)&(end.year!=drop);T=(A|B)&sel;g=[100*(1-loss[q&sel].mean()/r[:,q&sel].mean(1).min()) for q in (A,B)];p=max(max(nw(d,h),boot(d,28,False,20261223)) for d in (r[:,T]-loss[T]));pp.append([*g,p]);
  print(tag,h,key,limited,annual,'full',np.round(pp[0],5),'min',np.round(np.min(pp,0)[:2],3),'maxp',max(t[2] for t in pp),'drop',np.argmax(np.array(pp)[:,2])+2019)
for limited in [False,True]:
 lib.ols_roll=rolling if limited else orig
 for annual in [False,True]:
  study('span',1,*lib.span_models(e['o'],e['h'],e['l'],e['c'],e['dow']),annual)
  for name,vol in [('CB',e['vol']),('BS',bs)]:
   for h in [1,7]:study(name,h,*lib.volume_models(vol,e['gk'],e['dow'],h),annual)
