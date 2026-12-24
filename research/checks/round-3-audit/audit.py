from see import *
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
import numpy as np,pandas as pd
from scipy import stats
from functools import lru_cache
def holm(ps):
 return np.array([min(1,max(p*sum(x>=p for x in ps) for p in ps if p<=t)) for t in ps])
def hac(x,q):
 u=x-np.mean(x);return np.linalg.norm(np.convolve(u,np.ones(q+1)))/np.sqrt(q+1)/len(x)
@lru_cache(maxsize=6)
def indices(n,L,circ,seed):return np.random.default_rng(seed).integers(n if circ else n-L+1,size=(9999,(n+L-1)//L))
def boot(x,L=28,circ=True,seed=1):
 n=len(x); i=indices(n,L,circ,seed);cs=np.r_[0,np.cumsum(np.tile(x-x.mean(),2))];end=i+L
 if circ and n%L:end[:,-1]=i[:,-1]+n%L
 return (1+np.sum((cs[end]-cs[i]).sum(1)>=x.mean()*(n if circ else i.size//9999*L)))/10000
def nw(x,h,mode='a'):
 n=len(x); return stats.t.sf(x.mean()/hac(x,max(7,(h-1)*(2 if mode=='a' else 1)))*(1 if mode=='a' else np.sqrt((n-h)*(n-h+1))/n),n//h-1 if mode=='a' else n-1)
def both(d):return max([v for k,v in d.items() if k.startswith('p_') and k!='p_holm'] or [1])
if __name__=='__main__':
 x,y,z=[load(d/'results.json') for d in (a,b,c)]
 for G in [[(both(t.get('test_'+k,{})),t['holm_'+k]) for t in x['direction'] for k in ['all','conf']],[(max(map(both,t['p_detail'].values())),t['holm']) for t in x['targets']]]+ [[(both(t),t['p_holm']) for t in y[k]['claims'].values()] for k in y if k.startswith('part2')]:
  p,q=zip(*G);print(len(p),holm(p),max(abs(holm(p)-q)));assert np.allclose(holm(p),q)
 print(z['M']['comparison'].keys());print(str(list(z['M']['comparison'].values())[-1][z['M']['chosen']])[:900]);print(load(b/'strict-first.json')['holm_over_8_with_stricter_rules'])
