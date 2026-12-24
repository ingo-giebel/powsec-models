from score import *
for i,h in enumerate((1,7)):
 M=B[:,5+i];name='M'+str(h);p=err(name,M);j=ix(h);d={}
 for model in ['N1-a','N2-b','N3','N4']:
  m=('N1-a' if h==1 else 'N2-b') if model=='N4' else model;u=np.load('../neural/run1/'+m+'@2020-2026.npz');f=M.copy();f[a:]*=np.exp(np.vstack([u[f'delta_{y}'].mean(1) for y in yrs])[:,5+i]/(2 if model=='N4' else 1));d[model]=err(name,f)
 for start in [1444,1682,1963]:
  d[str(start)]=err(name,np.load(f'med{h}-2-{start}.npy'))
  if start!=1444 and P(f'paired1-{start}-2026.npy').exists():
   f=M.copy();f[a:]*=np.exp(np.vstack([np.load(f'paired1-{start}-{y}.npy') for y in yrs])[:,5+i]);d['paired'+str(start)]=err(name,f)
 for tag,x in d.items():
  print(h,tag,'gain A/B/AB',np.round([100*(1-x[u].sum()/p[u].sum()) for u in [j[j<b],j[j>=b],j]],2),'max omit p',round(max(prob((p-x)[j[D.year[j]!=y]],h) for y in yrs),4),'vs12 p',round(prob((d['1682']-x)[j],h),4) if tag!='1682' else '-')
