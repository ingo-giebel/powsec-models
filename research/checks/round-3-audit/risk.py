from audit import *
sys.path.insert(0,str(c/'scripts'))
import present_forecast as pf
from scipy.special import expit
z=load(c/'results.json')
def market(key):
 if key in ['ETH','LTC']:v=load(c/('data/'+key+'-used.json'))
 elif key=='BTC bitstamp':v=load(a/'data/btc-bitstamp-round2.json')
 else:v={d:[r[t] for t in ['open','high','low','close']] for d,r in load(a/'data/btc-coinbase.json').items()}|pf.REPAIR
 return pf.Market({d:r for d,r in v.items() if d<="2026-12-22"})
def fit(x,y,i,off=0):
 u=np.arange(len(y));s=x.std(0);m=x.mean(0);X=np.c_[np.ones(len(u)),(x-m)/s];pen=np.eye(X.shape[1]);pen[0,0]=0;beta=np.zeros(len(pen))
 for _ in range(25):
  p=expit(X@beta+off);delta=np.linalg.solve((X.T*(p*(1-p)))@X+pen, X.T@(y-p)-pen@beta);beta+=delta
  if np.linalg.norm(delta)<1e-10:break
 return np.r_[1,(i-m)/s]@beta

def calc(key,k):
 m=market(key);n=len(m.days); h=7 if k=='S' else 1;idx=pd.to_datetime(m.days);week=(idx.day_of_week+1)%7>=5; ix=np.arange(idx.get_loc('2023-01-01') if key.startswith('BTC') else 500,n-h); r=np.diff(m.close);ta=np.array([.05,.95]); rules=['all days','last 365 days']; first=89
 if h==7:
  x=np.log(np.column_stack([pd.Series(m.var).rolling(w).mean() for w in [7,30,90]]));y=(np.expm1(pd.Series(m.low).rolling(7).min().values[7:]-m.close[:-7])<=-.1).astype(float)
 else:
  x=np.log(m.volatility(1,range(120,n))['model'])[:,None];first=120;y=(np.abs(np.expm1(r))>=.04).astype(float) if k=='M' else r;rules+=['all days, weekday','last 365 days, weekday'];off=np.zeros(n);gap=x.copy()
  for t in range(220,n) if k=="M" else []:
   j=np.arange(max(t-365,0),t);w=j[week[j]==week[t]];count=y[w].sum();off[t]=np.log((count+.5)/(len(w)-count+.5));gap[t]-=x[w[w>=120]].mean(0)
 chosen=z[k]['chosen'];out={j:[] for j in rules+['present',chosen]}
 for t in ix:
  past=np.arange(t-h+1);j=past[first:];last=past[-365:];groups=[past,last];
  if h==1:groups.extend([g[week[g]==week[t]] for g in [past,last]])
  for name,g in zip(rules,groups):out[name].append(y[g].mean() if k!='R' else np.quantile(y[g],ta))
  if k=='R':
   err=y[j]*np.exp((x[t,0]-x[j,0])/2);v=np.quantile(err,ta);f=(np.quantile(err[-730:],ta)+out[rules[-1]][-1])/2
  else:
   v=expit(fit(x[j],y[j],x[t]));ii=j[-1461:] if h==7 else j[100:];f=expit(fit(x[ii],y[ii],x[t])) if h==7 else expit(off[t]+fit(gap[ii],y[ii],gap[t],off[ii]))
  out['present'].append(v);out[chosen].append(f)
 losses={};act=y[ix];ref=z[k]['calibration']['BTC 2023-2026' if key.startswith('BTC') else key]
 for name,F in out.items():
  F=np.array(F);d=act[:,None]-F if k=='R' else act-F;losses[name]=np.max([ta*d,(ta-1)*d],axis=0).mean(1) if k=='R' else d*d
  if name not in ref:continue
  e=((d[:,0]>=0)&(d[:,1]<=0))-.9 if k=='R' else -d;ci=100*(e.mean()) +100*1.96*hac(e,28)*np.array([0,-1,1]);assert np.allclose(ci,ref[name]['coverage_minus_90' if k=='R' else 'stated_minus_observed'],atol=1e-6),(key,k,name,ci,ref[name])
  if k!='R':assert np.allclose([[100*F[j].mean(),100*act[j].mean()] for j in np.array_split(F.argsort(kind='stable'),5)],ref[name]['fifths_stated_observed'])
  for yr,pair in ref[name]['years'].items():
   mask=idx[ix].year==int(yr);assert np.allclose(pair,[100*(e[mask].mean()+.9),100*np.diff(F[mask]).mean()] if k=='R' else [100*F[mask].mean(),100*act[mask].mean()])
  print(k,key,name,ci.round(4),flush=True)
 return pd.DataFrame(losses,index=idx[ix])
if __name__=='__main__':
 P1=[];P2=[]
 for k in 'MRS':
  h=7 if k=='S' else 1;ch=z[k]['chosen'];tables=[calc(j,k) for j in ['BTC bitstamp' if h==7 else 'BTC coinbase','ETH','LTC']];ps=[];pbs=[]
  for rule in tables[0].columns[:-2]:
   A,B,C=[t[rule].mean() for t in tables];diff=[(t[rule]-t[ch])/(2*den) for t,den in zip(tables,[A,B+C,B+C])];g=sum(d.mean() for d in diff);u=pd.concat([(d-d.mean())/len(d) for d in diff],axis=1,sort=True).sum(axis=1).values;n=len(u);se=hac(u,7)*n*n/np.sqrt((n-h)*(n-h+1));ps.append(stats.t.sf(g/se,n-1));rng=np.random.default_rng(20261223);i=rng.integers(n,size=(9999,n//28));j=rng.integers(n,size=9999);s=np.r_[0,np.cumsum(np.tile(u,2))];pbs.append((1+np.sum((s[i+28]-s[i]).sum(1)+s[j+n%28]-s[j]>=g))/10000)
   row=z[k]['comparison']['pooled'][ch]['all_rules'][rule];assert np.allclose([100*g,ps[-1],pbs[-1]],[row['gain_percent'],row['p'],row['p_bootstrap']])
  P1.append(max(ps));P2.append(max(pbs))
 print(holm(P1),holm(P2))
