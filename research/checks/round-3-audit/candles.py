from audit import *
sys.path.insert(0,str(b/'scripts'))
import part2 as p,forecast as f,warnings
warnings.filterwarnings('ignore')
def losses(k,undo=None):
 m,log=p.market_of(k,*p.COINS[k]);src=load(b/('data/'+k+'-'+p.COINS[k][0]+'.json'));u={d:src[d] for d in m.days}
 for d,_,_,v,_ in log:
  if d!=undo:u[d]=v
 m=f.Market(u); n=len(u);fees,count=p.fees_of(k,m.days);r={f'swing {h} d':m.volatility(h,range(120,n)) for h in (1,7)};v=r['swing 1 d']['model'];ix=range(250,n);r['range 1 d']=f.price_range(m.close,v,m.weekday,ix);r['move 4% 1 d']=f.large_move(m.close,v,m.weekday,ix)[0];r.update(p.slow_forecasts(m,fees,count));return {j:t[0] for j,t in p.score(m,fees,r).items()}
def score(base):
 ps=[];g=[]
 for j,h in p.HORIZON.items():
  t=pd.concat([x[j] for x in base.values()]).groupby(level=0).mean();m=t.pop('model'); g.append(1-m.mean()/t.mean().min());ds=[(t[l]-m).values for l in t];ps.append(max(max(nw(d,h,'b'),boot(d)) for d in ds))
 ps.append(.0666692);q=holm(ps);return np.array(g)*100,q
for flat in [False,True]:
 p.SKIP_FLAT=flat; orig=load(b/('amended-run.json' if flat else 'first-run.json'));base={k:losses(k) for k in p.COINS};g,q=score(base);print(flat,g,q,flush=True);assert np.allclose(q,[v['p_holm'] for v in orig['claims'].values()]);
 for k in base:
  for d,*_ in orig['data'][k]['log']:
   cache=P('undo'+k+d+'.pkl')
   if not flat or k in ['ETC','LTC']:s=losses(k,d)
   else:s=pd.read_pickle(cache)
   if not flat and k not in ['ETC','LTC']:pd.to_pickle(s,cache)
   g1,q1=score(base|{k:s});print(flat,k,d,g1[:2].round(3),q1.round(5),np.flatnonzero((q<.05)!=(q1<.05)),flush=True)
