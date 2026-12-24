import contextlib,io,warnings,os,sys; warnings.filterwarnings('ignore'); os.chdir('../lead-check')
src=open('check_neural.py').read().split('# 5 twins')[0].split('# 4 tests')
with contextlib.redirect_stdout(io.StringIO()): exec(src[0]); exec('# 4'+src[1].split('allp={}')[0])
WIN=(365,730,1460,None)
def forecasts(var,ret,dates,n,first,wins=WIN):
    N_=len(var); rm=lambda x,k:pd.Series(x).rolling(k).mean().to_numpy(); ls=np.minimum(np.nan_to_num(ret),0); wd=(pd.DatetimeIndex(dates).day_of_week.to_numpy()+1)%7
    X=np.column_stack([np.ones(N_)]+[np.log(rm(var,k)) for k in (1,7,30)]+([wd==5,wd==6,wd==0] if n==1 else [])+[ls,rm(ls,7)*7]).astype(float)
    y=rm(var,n); y=np.r_[y[n:],np.full(n,np.nan)]; ly=np.log(y); ok=np.isfinite(X).all(1)&np.isfinite(ly); out={w:np.full(N_,np.nan) for w in wins}
    for i in range(first,N_):
        if not np.isfinite(X[i]).all(): continue
        for w in wins:
            tr=np.arange(0 if w is None else max(0,i-n+1-w),i-n+1); tr=tr[ok[tr]]
            if len(tr)<250: continue
            be,*_=np.linalg.lstsq(X[tr],ly[tr],rcond=None); e=ly[tr]-X[tr]@be; out[w][i]=np.exp(X[i]@be+e.var(ddof=X.shape[1])/2)
    if len(wins)>1: out['short']=np.exp(np.mean([np.log(out[w]) for w in wins if w],0))
    return out,y
s=ix[fc.START]; dat,var,rt=D[s:],gk[s:],np.r_[np.nan,np.diff(c[s:])]
if sys.argv[1]=='proof':
    for h,n in (('gk1',1),('gk7',7)):
        f,_=forecasts(var,rt,dat,n,len(dat)-400,(None,)); a=f[None][-400:]; print(h,'full history against published: %.1e'%np.nanmax(np.abs(a/F[h]['published formula'][-400:]-1)))
    sys.exit()
res={}
for h,n in (('gk1',1),('gk7',7)):
    f,_=forecasts(var,rt,dat,n,s and dat.index('2019-12-31')); f={k:v[pos-s] for k,v in f.items()}; A,B=per(h); AB=A|B; L={k:ql(Y[h],v) for k,v in f.items()}; g=lambda a,b,m:100*(1-a[m].mean()/b[m].mean())
    for k in ('short',365,730,1460): print(f'BTC {h} {k}: A {g(L[k],L[None],A):+.1f} B {g(L[k],L[None],B):+.1f} A+B {g(L[k],L[None],AB):+.1f} p {P((L[None]-L[k])[AB],n):.4f}')
    for x in ('HAR two regimes','Average of eight','C4'): lb=ql(Y[h],F[h][x]); print(f'   short vs {x}: A {g(L["short"],lb,A):+.1f} B {g(L["short"],lb,B):+.1f} A+B {g(L["short"],lb,AB):+.1f} p {P((lb-L["short"])[AB],n):.3f}')
    r=np.expm1(np.diff(c)); 
    def go(w0,per_):
        prev=0.; o_=[]
        for w,i in zip(w0,per_): o_.append(w*r[i]-1e-3*abs(w-prev)); prev=w*(1+r[i])/(1+w*r[i])
        return o_
    print('   money per year, net:',{str(k):round(36500*np.mean(sum((go(np.minimum(1,.4/np.sqrt(365*f[k][m])),pos[m]) for m in (np.flatnonzero(A),np.flatnonzero(B))),[])),1) for k in ('short',None)})
    res['btc',h]=(P((L[None]-L['short'])[AB],n),g(L['short'],L[None],A)>0 and g(L['short'],L[None],B)>0); T={}
    for coin in ('eth','ltc','xrp','bch','xlm'):
        b_=np.load(f'../../round4/shared-data/{coin}-1h.npz'); q=pd.DataFrame({k:b_[k] for k in ('open','high','low','close')},index=pd.to_datetime(b_['ts'],unit='s')); cnt=q.close.resample('D').count(); q=q.resample('D').agg({'open':'first','high':'max','low':'min','close':'last'})[cnt==24]; q=q.asfreq('D'); q=q[q.index<='2026-12-22']
        O,HH,LL,CC=np.log(q.to_numpy()).T; v=np.maximum(.5*(HH-LL)**2-(2*np.log(2)-1)*(CC-O)**2,1e-7); f2,y2=forecasts(v,np.r_[np.nan,np.diff(CC)],q.index,n,731); m=np.isfinite(y2)&np.isfinite(f2['short'])&np.isfinite(f2[None])&(q.index>='2020-01-01'); l0,l1=ql(y2[m],f2[None][m]),ql(y2[m],f2['short'][m])
        T[coin]=pd.Series((l0-l1)/l0.mean(),q.index[m]); print(f'{coin} {h}: {100*(1-l1.mean()/l0.mean()):+.1f}% p {P(l0-l1,n):.3f} days {m.sum()} missing days {int(np.isnan(CC).sum())}; single windows',{w:round(100*(1-ql(y2[m],f2[w][m]).mean()/l0.mean()),1) for w in (365,730,1460)})
    pool=pd.DataFrame(T).mean(1).dropna().to_numpy(); pos5=sum(t.mean()>0 for t in T.values()); res['coins',h]=(P(pool,n),pos5); print(f'five coins together {h}: {100*pool.mean():+.1f}% p {res["coins",h][0]:.4f}, positive {pos5} of 5')
hb,hc=holm([res['btc',h][0] for h in ('gk1','gk7')]),holm([res['coins',h][0] for h in ('gk1','gk7')])
for i,h in enumerate(('gk1','gk7')): print('VERDICT',h,'passed' if hb[i]<.05 and res['btc',h][1] and hc[i]<.05 and res['coins',h][1]>=4 else 'failed',f'Holm Bitcoin {hb[i]:.4f}, coins {hc[i]:.4f}')
