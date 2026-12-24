from base import *
from scipy.optimize import linprog
from scipy.sparse import hstack,eye
X,H,Y,B,g,C=np.load('base.npz').values();R={};week=tom>=5;kind=lambda d:np.where(d>=5,d,0);G=pd.Series(np.where(I>=s,g,np.nan));T=I[a:];V=np.sqrt(G);W=G.rolling(7).mean()**.5
for k in (1,7):
 J=ix(k);assert len(J)==(2546 if k==1 else 2534)
 for med in [False,True]:
  U=(W if k==7 else V) if med else G;agg=lambda u:(u.median() if med else u.mean()).values;allv=agg(U.expanding());r=[np.sqrt(g) if med else g]+[agg(U.rolling(j)) for j in (7,30,90,365)]+[allv];
  if k==1:
   adj=np.select([kind(tom)==z for z in [0,5,6]],[agg(U.where(kind(wd)==z).expanding()) for z in [0,5,6]])/allv;r+=[r[j]*adj for j in [1,2,5]]
  elif med:r[1]=W.values
  R[('M' if med else 'S')+str(k)]=r
R['Q1']=[];R['F7']=[]
for win in [n,365]:
 for w in [0,1]:
  F=np.full((n,2),np.nan);f=np.full(n,np.nan)
  for t in T:
   u=I[max(s,t-win):t];u=u[week[u]==week[t]] if w else u;F[t]=np.quantile(Y[u,2],[.05,.95]);u=I[max(0,t-win-6):t-6];u=u[week[u]==week[t]] if w else u;f[t]=Y[u,3].mean()
  R['Q1'].append(F)
  if not w or win==365:R['F7'].append(f)
def err(name,z):
 y=Y[:,int(name[-1]=='7')];
 if name[0]=='M':return abs(np.sqrt(y)-z)*100
 if name[0]=='S':return y/z-1-np.log(y/z)
 if name=='Q1':
  e=Y[:,2:3]-z;return np.maximum(e*[.05,.95],e*[-.95,-.05]).mean(1)
 return (z-Y[:,3])**2
def assess(name,f,tag,full=True):
 k=int(name[-1]);j=ix(k);q=err(name,f);p=err(name,dict(S1=B[:,0],S7=B[:,1],Q1=B[:,2:4],F7=B[:,4],M1=B[:,5],M7=B[:,6])[name]);gain=lambda u:100*(1-q[u].sum()/p[u].sum());lo=[gain(j[D.year[j]!=y]) for y in yrs];print(tag,name,np.round([gain(j[j<b]),gain(j[j>=b]),gain(j),min(lo),max(lo)],3),'p',round(prob((p-q)[j],k),6),end=' ')
 if full:
  rl=[err(name,z) for z in R[name]];print('rules',round(max(prob((z-q)[j],k) for z in rl),6),min((z[u]-q[u]).mean() for z in rl for u in (j[j<b],j[j>=b]))>0)
 else:print()
 return q
if __name__=='__main__':
 L={}
 for tag in ['N1-a','N2-b','N3','N4']+[f'net{m}-{start}' for m in (1,2) for start in [st,at('2017-01-01')] if P(f'net{m}-{start}-2026.npy').exists()]:
  d=np.zeros_like(B)
  if tag.startswith('net'):d[a:]=np.vstack([np.load(f'{tag}-{y}.npy') for y in yrs])
  elif tag=='N4':d=L['N2-b']/2;d[:,[0,5]]=L['N1-a'][:,[0,5]]/2
  else:
   u=np.load('../neural/run1/'+tag+'@2020-2026.npz');d[a:]=np.vstack([u[f'delta_{y}'].mean(1) for y in yrs])
  L[tag]=d
  for name,z in zip(['S1','S7','Q1','F7','M1','M7'],[B[:,0]*np.exp(d[:,0]),B[:,1]*np.exp(d[:,1]),B[:,2:4]+np.sqrt(B[:,0:1])*d[:,2:4],expit(logit(B[:,4])+d[:,4]),B[:,5]*np.exp(d[:,5]),B[:,6]*np.exp(d[:,6])]):assess(name,z,tag)
