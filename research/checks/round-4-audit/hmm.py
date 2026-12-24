from risk import *
u=np.load('../shared-data/btc-5min.npz');rv=np.full(n,np.nan);r=np.diff(np.log(u['close']),prepend=C[at('2011-12-31')]);rv[-len(r)//288:]=(r*r).reshape(-1,288).sum(1);J=s+29;A=np.c_[np.ones(n),*[np.log(roll(rv,h)) for h in [1,7,30]]][J:];Z=X[J:,4:9];y=np.log(Y[J:,:2]);f=np.full((n,2),np.nan)
def est(X,y,w,var):
 m=len(y);c=X.shape[1];L=np.vstack([np.c_[A[:m],np.zeros((m,4)),X],np.c_[np.zeros((m,4)),A[:m],X]]);ww=(w/var).T.ravel();b=np.linalg.solve((L.T*ww)@L,L.T@(ww*np.tile(y,2)));M=np.array([b[:4],b[4:8]]);fit=A@M.T+(Z[:,-c:]@b[8:])[:,None];v=np.average if False else ((fit[:m]-y[:,None])**2*w).sum(0)/w.sum(0);return fit,v.clip(.02)
def filter2(e,P):
 p,q=P[:,0];r=.5;pred=[r];prob=[]
 for l in e[:,1]/e[:,0]:
  a=r/(r+l*(1-r));r=q+(p-q)*a;pred.append(r);prob.append(a)
 return np.array(pred),np.array(prob)
P0=np.array([[.94,.06],[.12,.88]]);v=np.array([.38,1.3]);mu=np.repeat((A@np.linalg.lstsq(A[:91],y[:91,0],rcond=None)[0])[:,None],2,axis=1)
for t in range(s+120,n,28):
 m=t-J;end=min(m+28,len(y))
 for _ in range(14):
  dens=np.exp(-.5*(y[:m,0,None]-mu[:m])**2/v)/np.sqrt(v);pr,post=filter2(dens,P0);g0=post[-1];smooth=[g0];pp,qq=P0[:,0];count=0
  for a,r in zip(post[-2::-1],pr[-2:0:-1]):
   x=g0/r;u=(1-g0)/(1-r);count+=a*pp*x;g0=a*(pp*x+(1-pp)*u);smooth.append(g0)
  w=np.array(smooth[::-1]);pa=np.array([count/w[:-1].sum(),(w[1:].sum()-count)/(1-w[:-1]).sum()]);P0=np.c_[pa,1-pa];mu,v=est(Z[:m],y[:m,0],np.c_[w,1-w],v)
 pr,_=filter2(np.exp(-.5*(y[:end-1,0,None]-mu[:end-1])**2/v)/np.sqrt(v),P0);pw=np.c_[pr,1-pr];z,u=est(Z[:m-6,-2:],y[:m-6,1],pw[:m-6],np.ones(2))
 for i,h in enumerate([mu+.5*v,z+.5*u]):f[t:J+end,i]=(pw[m:end]*np.exp(h[m:end])).sum(1)
np.save('regimes',f)
a=at("2020-01-01")
for i,h in enumerate([1,7]):
 for z in [f[:,i],F['S',h,'HAR two regimes']]:
  loss=lambda x:Y[:,i]/x-np.log(Y[:,i]/x)-1;u=loss(B[:,i]);w=loss(z);print(h,[round(100*(1-w[j].mean()/u[j].mean()),3) for j in [I[a:b-h],I[b:n-h],ix(h)]],prob((u-w)[ix(h)],h))
