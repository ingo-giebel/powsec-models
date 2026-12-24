"""Lead's own code, third part: why the index gain differs. Suspicion: the lane's 'HAR, same window (no DVOL)' trains on ALL earlier days,
because expanding_ols takes `first` only as the first origin, not as the start of training."""
import contextlib,io,warnings; warnings.filterwarnings('ignore')
with contextlib.redirect_stdout(io.StringIO()): exec(open('check_neural2.py').read().split("for h in ('gk1','gk7'):")[0])
def fit2(h,start,index,base='har'):
    n=H[h]; y=np.array([gk[i+1:i+1+n].mean() if i+n<len(D) else np.nan for i in range(len(D))])
    if base=='har': X=[np.log(rm(rv,k)) for k in (1,7,30)]+([wd==5,wd==6,wd==0] if n==1 else [])+[ls,rm(ls,7)*7]
    else: v=np.full(len(D),np.nan); v[pos]=np.log(F[h]['C3']); X=[v]
    X=np.column_stack([np.ones(len(D))]+X+([iv(0)] if index else [])); ok=np.isfinite(X).all(1)&np.isfinite(y); ly=np.log(y); s=ix[start]; out=np.full(len(D),np.nan)
    for i in range(ix['2022-12-31'],len(D)):
        tr=np.flatnonzero(ok[s:i-n+1])+s; be,*_=np.linalg.lstsq(X[tr],ly[tr],rcond=None); e=ly[tr]-X[tr]@be; out[i]=np.exp(X[i]@be+e.var(ddof=X.shape[1])/2)
    return out[pos],int(ok[s:ix['2023-01-01']].sum())
for h in ('gk1','gk7'):
    B=per(h)[1]; print(h)
    for base,lw,lo in (('har','HAR + DVOL','HAR, same window (no DVOL)'),('C3','C7','C3 recalibrated (no DVOL)')):
        (w,n1),(s,n2),(a,n3)=fit2(h,'2021-03-24',True,base),fit2(h,'2021-03-24',False,base),fit2(h,D[0],False,base)
        dif=lambda u,v:np.nanmax(np.abs(u[B]/F[h][v][B]-1)); print(f'  {base}: with index = lane {dif(w,lw):.1e}; without, all days = lane {dif(a,lo):.1e}; without, since 2021-03-24 = lane {dif(s,lo):.1e}; training days at 2022-12-31: {n1}, {n2}, {n3}')
        Lw,Ls,La=(ql(Y[h],u) for u in (w,s,a)); print('    lane comparison (index AND short history)  %+.1f%% p %.3f'%line(h,Lw,La,B)); print('    index alone, same days                      %+.1f%% p %.3f'%line(h,Lw,Ls,B)); print('    short history alone                         %+.1f%% p %.3f'%line(h,Ls,La,B)); print('    short history, no index, vs published       %+.1f%% p %.3f; vs C4 %+.1f%% p %.3f'%(*line(h,Ls,ql(Y[h],F[h]['published formula']),B),*line(h,Ls,ql(Y[h],F[h]['C4']),B)))
