from score import *
for i,h in enumerate([1,7]):
 M=B[:,5+i];y=.5*np.log(Y[:,i])-np.log(M);j=ix(h)
 for w,Z in enumerate([X[:,[0,1,2,4,5,6,7,8]],X[:,:9],X,np.c_[X,H[:,2:5],H[:,5:29].mean(1),H[:,23:29].mean(1)]]):
  for start in [at('2015-08-01'),st,at('2017-01-01')]:
   f=M.copy()
   for yr in yrs:
    test=I[D.year==yr];u=I[start:test[0]-h];u=u[np.isfinite(y[u])&np.isfinite(Z[u]).all(1)];A=np.c_[np.ones(n),(Z-Z[u].mean(0))/Z[u].std(0)];m=len(u);k=A.shape[1];r=linprog(np.r_[np.zeros(k),np.ones(2*m)],A_eq=hstack([A[u],eye(m),-eye(m)]),b_eq=y[u],bounds=[(None,None)]*k+[(0,None)]*(2*m),options={'threads':1});assert r.success;f[test]*=np.exp(A[test]@r.x[:k]);
   assess('M'+str(h),f,(w,start,int(u[0])),False);np.save(f'med{h}-{w}-{start}',f)
