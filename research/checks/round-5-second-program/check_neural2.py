"""Lead's own code, second part: implied volatility, gate by year, short history, money value. Imports nothing of the lane."""
import contextlib,io
with contextlib.redirect_stdout(io.StringIO()): exec(open('check_neural.py').read())
def line(h,la,lb,m): return 100*(1-la[m].mean()/lb[m].mean()),P((lb-la)[m],H[h])
yr=np.array([int(x[:4]) for x in days])
# implied volatility, own refit: last hourly value with a time stamp before the close
dv=np.array(json.load(open('../../forecast-models/round3-direction/data/btc-dvol-hourly.json')),float); t=dv[:,0]/1000; cl=np.array([pd.Timestamp(x).timestamp()+86400 for x in D]); p=np.searchsorted(t,cl)-1
def iv(lag): # value at least `lag` hours before the close
    p=np.searchsorted(t,cl-3600*lag)-1; v=np.where(p>=0,dv[np.maximum(p,0),1],np.nan); v[(cl-3600*lag-t[np.maximum(p,0)])>86400]=np.nan; return np.log((v/100)**2/365)
rm=lambda x,k:pd.Series(x).rolling(k).mean().to_numpy(); ret=np.r_[np.nan,np.diff(c)]; ls=np.minimum(np.nan_to_num(ret),0); wd=(pd.DatetimeIndex(D).dayofweek.to_numpy()+1)%7
def fit(h,extra,src='rv'):
    n=H[h]; s=rv if src=='rv' else gk; y=np.array([gk[i+1:i+1+n].mean() if i+n<len(D) else np.nan for i in range(len(D))])
    X=[np.log(rm(s,k)) for k in (1,7,30)]+([wd==5,wd==6,wd==0] if n==1 else [])+[ls,rm(ls,7)*7]+([iv(extra)] if extra is not None else []); X=np.column_stack([np.ones(len(D))]+X); i0=ix['2021-03-24']; out=np.full(len(D),np.nan); ok=np.isfinite(X).all(1)&np.isfinite(y)&np.isfinite(iv(0)); ly=np.log(y)
    for i in range(ix['2022-12-31'],len(D)):
        tr=np.flatnonzero(ok[i0:i-n+1])+i0; be,*_=np.linalg.lstsq(X[tr],ly[tr],rcond=None); e=ly[tr]-X[tr]@be; out[i]=np.exp(X[i]@be+e.var(ddof=X.shape[1])/2)
    return out[pos]
for h in ('gk1','gk7'):
    B=per(h)[1]; W={'with':fit(h,0),'with, 2 h older':fit(h,2),'without':fit(h,None)}; L={k:ql(Y[h],v) for k,v in W.items()}
    print(h,'own refit against lane: with %.1e, without %.1e'%(np.nanmax(np.abs(W['with'][B]/F[h]['HAR + DVOL'][B]-1)),np.nanmax(np.abs(W['without'][B]/F[h]['HAR, same window (no DVOL)'][B]-1))))
    for a,b_ in (('with','without'),('with, 2 h older','without')): print('  ',a,'vs',b_,'%+.1f%% p %.3f'%line(h,L[a],L[b_],B),'by year',[(q,round(100*(1-L[a][B&(yr==q)].mean()/L[b_][B&(yr==q)].mean()),1)) for q in (2023,2024,2025,2026)])
    for x in ('published formula','HAR two regimes','Average of eight','C4'): lb=ql(Y[h],F[h][x]); print('   with vs',x,'%+.1f%% p %.3f'%line(h,L['with'],lb,B),'by year',[(q,round(100*(1-L['with'][B&(yr==q)].mean()/lb[B&(yr==q)].mean()),1)) for q in (2023,2024,2025,2026)])
print('gate against constant weights, by year',[(q,round(100*(1-ql(Y['gk1'],F['gk1']['C4'])[(yr==q)&np.isfinite(Y['gk1'])].mean()/ql(Y['gk1'],F['gk1']['gate-const'])[(yr==q)&np.isfinite(Y['gk1'])].mean()),1)) for q in range(2017,2027)])
print('gate against two regimes, by year   ',[(q,round(100*(1-ql(Y['gk1'],F['gk1']['C4'])[(yr==q)&np.isfinite(Y['gk1'])].mean()/ql(Y['gk1'],F['gk1']['HAR two regimes'])[(yr==q)&np.isfinite(Y['gk1'])].mean()),1)) for q in range(2017,2027)])
# short history
dix={x:i for i,x in enumerate(days)}
def net(folder,name):
    out=np.full((len(days),4),np.nan)
    for f in sorted(glob.glob(f'{N}out/{folder}/{name}@20[0-9][0-9].npz')):
        q=np.load(f); v=np.exp(q['logf']).mean(1)
        for x,row in zip(q['days'],v):
            if x in dix: out[dix[x]]=row
    return out
print('short history against full history, same network (A, B, A+B, p)')
for name in ('gru-16','harconv-4','mlp-32','img-s','level-32'):
    full,half,quart=net('real',name),net('real#share50',name),net('real#share25',name)
    for j,h in ((0,'gk1'),(1,'gk7')):
        A,B=per(h); AB=A|B; lf,lh,lq,lp_=(ql(Y[h],v) for v in (full[:,j],half[:,j],quart[:,j],F[h]['published formula']))
        g=lambda a,b,m:100*(1-a[m].mean()/b[m].mean()); print(f"  {name:10s}{h} half vs full {g(lh,lf,A):+5.1f} {g(lh,lf,B):+5.1f} {g(lh,lf,AB):+5.1f} p {P((lf-lh)[AB],H[h]):.3f} | half vs published {g(lh,lp_,A):+5.1f} {g(lh,lp_,B):+5.1f} {g(lh,lp_,AB):+5.1f} p {P((lp_-lh)[AB],H[h]):.3f} | quarter vs published {g(lq,lp_,AB):+5.1f}")
# money: 40% volatility target, no borrowing, 0.10% per trade, cash earns nothing (rule of lane V)
r=np.expm1(np.diff(c)); 
def go(w0,per_,bp):
    prev=0.; out=[]; tu=0.
    for w,i in zip(w0,per_): out.append(w*r[i]-bp/1e4*abs(w-prev)); tu+=abs(w-prev); prev=w*(1+r[i])/(1+w*r[i])
    return np.array(out),tu
def fall(x): e=np.cumprod(1+x); return 100*(1-(e/np.maximum.accumulate(np.r_[1,e])[1:]).min())
print('money (net per year in %, A / B / pooled, trades per year, largest fall)')
chk={'published formula':(22.8,22.1),'30-day mean':(27.9,27.7)}
for h in ('gk1','gk7'):
    seg=[np.flatnonzero(m) for m in per(h)]; rows={}
    for m in names:
        if m in ('C1','C2','C3','C4','C5','C6','published formula','30-day mean','90-day mean','HAR two regimes','Average of eight','stat average (9)','harconv-8','mlp-32','gru-16','patch-60','img-s','level-32','ols'):
            for bp in (10,):
                s=[go(np.minimum(1,.4/np.sqrt(365*F[h][m][q_])),pos[q_],bp) for q_ in seg]; x=np.concatenate([a for a,_ in s]); rows[m]=(36500*s[0][0].mean(),36500*s[1][0].mean(),36500*x.mean(),365*sum(b for _,b in s)/len(x),max(fall(a) for a,_ in s),x)
    for m,v in sorted(rows.items(),key=lambda kv:-kv[1][2]):
        q_=np.concatenate(seg); print(f"  {h} {m:20s} {v[0]:5.1f} {v[1]:5.1f} {v[2]:5.1f}  trades {v[3]:5.1f}  fall {v[4]:4.0f}  loss vs published {100*(ql(Y[h],F[h][m])[q_].mean()/ql(Y[h],F[h]['published formula'])[q_].mean()-1):+6.1f}%  p earns more than published {P(v[5]-rows['published formula'][5],1):.2f}")
