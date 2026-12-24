from risk import *
sys.path.insert(0,str(b/'scripts'))
import part1 as p

def ltc():
 adj=sorted((r[1]//2016,r[0],r[2]) for r in load(b/'data/LTC-adjustments.json') if r[1]%2016==0 and 1356998400<=r[0]<1797984000)
 series={r['time'][:10]:int(r['BlkCnt']) for r in load(b/'data/LTC-blocks.json') if '2013-01-01'<=r['time'][:10]<='2026-12-22'};counts=pd.Series(series).sort_index().cumsum();heights=counts-counts['2015-12-31']+load(b/'data/LTC-anchor.json')['height'];days=np.array([pf.seconds(t)+86400 for t in counts.index]);hist=[];drift={};errors=[];epochs=[]
 for (k,start,d),(j,end,d1) in zip(adj,adj[1:]):
  assert k+1==j; use=heights//2016==k;n=(heights[use].values%2016)+1;s=days[use]-start;ratio=d/d1;target=150*2016;mid=np.flatnonzero((n>=1001)&(n<=1300));
  if mid.size:
   i=mid[0];drift[k]=np.log((target*ratio-s[i])/(2016-n[i])/(150*ratio))
  if end>=pf.seconds('2016-07-01'):
   x,y=np.array(hist).T;beta=np.linalg.lstsq(x[:,None],y,rcond=None)[0][0];center=150*np.exp(beta*drift.get(k-1,0));prior=1/max(1e-4,np.mean(np.expm1(y-beta*x)**2)-1/2016);ok=(n<2016)&(s>0);n=n[ok];s=s[ok];pred=np.array([np.full(len(n),target),s+150*(2016-n),2016*s/n,s+(2016-n)*(s+prior*center)/(n+prior)]);errors.append(abs(100*(target/pred-1/ratio)).mean(1));epochs.append((k,k-1 in drift))
  if k-1 in drift:hist.append((drift[k-1],np.log(ratio)))
 e=np.array(errors);g=e[:,1]-e[:,-1];print(len(e),e.mean(0),np.mean(g>0),np.mean(np.array(epochs)[:,1]),[(stats.wilcoxon(t-e[:,-1],alternative='greater').pvalue,boot(t-e[:,-1],8)) for t in e.T[:3]],flush=True)
def means(v,L,seed):
 n=len(v);starts=np.random.default_rng(seed).integers(n,size=(4999,(n+L-1)//L));ends=starts+L;ends[:,-1]-=(-n)%L;cs=np.vstack([np.zeros(v.shape[1]),np.tile(v,(2,1)).cumsum(0)]);return (cs[ends]-cs[starts]).sum(1)/n
if __name__=='__main__':
 ltc();cb=market('BTC coinbase');bs=market('BTC bitstamp');res=load(b/'part1.json');
 for key in ('swing','fall A','fall B'):
  store={};m=cb if key=='swing' else bs
  for h in p.HORIZONS:
   if key=='swing':
    pred=p.swing(m.var,m.ret,h);y=pd.Series(m.var).rolling(h).mean().shift(-h).values
   else:pred,y=p.fall(m,h,.1 if key=='fall A' else .1*np.sqrt(h/7))
   x=np.column_stack([pred.pop('model'),*pred.values()]);store[h]=((y[:,None]-x)**2 if key!='swing' else (lambda r:r-1-np.log(r))(y[:,None]/x))
  for period,(start,end) in p.PERIODS.items():
   ref=res[key][period];ts=[];allts=[];lows=[];data=[]
   for h,t in store.items():
    row=ref['by_step'][str(h)];v=t[m.days.index(start):m.days.index(end)-59];gain=lambda w:1-w[...,:1]/w[...,1:];g=gain(v.mean(0));i=g.argmin();sim=gain(means(v,120,7));se=sim.std(0,ddof=1);z=abs(sim-g)/se;ts.append(z[:,i]);allts.append(z.max(1));data.append((h,g,se,i,row));ci=np.quantile(gain(means(v,max(28,2*h),8))[:,i],[.025,.975]);assert np.allclose(ci,row['ci95'],atol=1e-6)
   crit,strict=[np.quantile(np.max(t,axis=0),.95) for t in (ts,allts)];print(key,period,crit,strict,flush=True)
   for h,g,se,i,row in data:
    band=g[i]+np.array([-1,1])*crit*se[i];assert np.allclose(band,row['band95'],atol=1e-6);state='shown' if min(g-crit*se)>0 else 'absent' if band[1]<.02 else 'open';assert state==row['state'];print(h,row['best_rule'],band.round(4),state,'strict shown' if min(g-strict*se)>0 else '-')
