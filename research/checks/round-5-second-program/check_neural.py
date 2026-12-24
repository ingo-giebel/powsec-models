"""Lead's own code for lane N5 (round 5): outcomes, opponents, 24+2 tests, twins, Holm over the round, implied volatility, short history, money.
Reads the stored forecasts of the lane, raw prices and the round 4 forecasts; imports nothing of the lane."""
import sys,json,pickle,glob,os
sys.path.insert(0,'../../repository/programs/python')
import numpy as np, pandas as pd, forecast as fc
from scipy import stats
N='../neural/'; z=np.load(N+'run1/forecasts.npz',allow_pickle=False); days=z['origin']; names=list(z['models']); H={'gk1':1,'gk7':7,'rv1':1,'rv7':7}
F={h:{m:z['forecast__'+h][:,i] for i,m in enumerate(names)} for h in H}; Y={h:z['outcome__'+h] for h in H}
lane=json.load(open(N+'run1/results.json'))
# 1 outcomes from raw files
d=json.load(open('../../forecast-models/round2/bitstamp.json')); d={k:v for k,v in d.items() if k<='2026-12-22'}; D=sorted(d); o,h_,l,c=np.log(np.array([d[k][:4] for k in D],float)).T
gk=np.maximum(.5*(h_-l)**2-(2*np.log(2)-1)*(c-o)**2,1e-7); ix={k:i for i,k in enumerate(D)}
b=np.load('../../round4/shared-data/btc-5min.npz'); lp=np.r_[np.log(b['open'][0]),np.log(b['close'])]; k=len(b['ts'])//288; rvd=np.maximum((np.diff(lp)[:k*288].reshape(k,288)**2).sum(1),1e-7)
rvday=[pd.Timestamp(int(t),unit='s').strftime('%Y-%m-%d') for t in b['ts'][:k*288:288]]; rv=np.full(len(D),np.nan)
for q,v in zip(rvday,rvd):
    if q in ix: rv[ix[q]]=v
pos=np.array([ix[q] for q in days])
for h,s,n in (('gk1',gk,1),('gk7',gk,7),('rv1',rv,1),('rv7',rv,7)):
    y=np.array([s[p+1:p+1+n].mean() if p+n<len(D) else np.nan for p in pos]); both=np.isfinite(y)&np.isfinite(Y[h]); assert (np.isfinite(y)==np.isfinite(Y[h])).all()
    print(h,'outcome: largest relative difference %.1e'%np.max(np.abs(y[both]/Y[h][both]-1)),'days',both.sum())
# 2 published model and round 4
M=fc.Market({k:tuple(map(float,v)) for k,v in d.items() if k>=fc.START}); mx={k:i for i,k in enumerate(M.days)}; q=np.array([mx[x] for x in days])
R4=pickle.load(open('../../round4/risk/data/results.pkl','rb'))
for h,n in (('gk1',1),('gk7',7)):
    f=dict(M.volatility(n,range(120,len(M.days))))['model'][q]; e=np.isfinite(f)&np.isfinite(F[h]['published formula']); print(h,'published model: largest relative difference %.1e'%np.max(np.abs(f[e]/F[h]['published formula'][e]-1)))
    for a,bn in (('HAR two regimes','HAR two regimes'),('Average','Average of eight')):
        g=R4['S',n,a][-len(M.days):][q]; e=np.isfinite(g)&np.isfinite(F[h][bn]); print('   round 4',a,'%.1e'%np.max(np.abs(g[e]/F[h][bn][e]-1)))
# 3 combinations rebuilt
G9=('HAR-RV','HAR two regimes','HAR up/down','HAR jumps','HARQ','GJR','Realized GARCH','30-day mean','90-day mean')
geo=lambda L:np.exp(np.mean(np.log(L),0)); ar=[f'arch {i}' for i in range(1,7)]
for h in H: print(h,'C3 rebuilt %.1e'%np.nanmax(np.abs(geo([F[h][x] for x in ar+list(G9)])/F[h]['C3']-1)),'C2 %.1e'%np.nanmax(np.abs(geo([F[h][x] for x in ar])/F[h]['C2']-1)),'nine %.1e'%np.nanmax(np.abs(geo([F[h][x] for x in G9])/F[h]['stat average (9)']-1)))
# 4 tests
ql=lambda y,f:y/f-np.log(y/f)-1
rng=np.random.default_rng(4711); C={}
def P(x,h):
    n=len(x); L=max(7,2*(h-1)); u=x-x.mean(); v=u@u/n+2*sum((1-j/(L+1))*(u[j:]@u[:-j])/n for j in range(1,L+1)); p1=stats.norm.sf(x.mean()/np.sqrt(v/n))
    if n not in C: s=rng.integers(0,n-27,(9999,-(-n//28))); C[n]=(s[:,:,None]+np.arange(28)).reshape(9999,-1)[:,:n].astype(np.int32)
    return max(p1,(1+(x[C[n]].mean(1)-x.mean()>=x.mean()).sum())/10000)
def per(h):
    n=H[h]; end=np.array([D[p+n] if p+n<len(D) else '9' for p in pos]); return (days>='2020-01-01')&(end<='2022-12-31'),(days>='2023-01-01')&(end<='2026-12-22')
def holm(p):
    p=np.array(p); o=np.argsort(p); r=np.empty(len(p)); m=0
    for k,i in enumerate(o): m=max(m,(len(p)-k)*p[i]); r[i]=min(1,m)
    return r
def comp(h,a,b,only=None):
    A,B=per(h); AB=A|B if only is None else B; la,lb=ql(Y[h],F[h][a]),ql(Y[h],F[h][b]); g=lambda i:100*(1-la[i].mean()/lb[i].mean()); return g(A),g(B),g(AB),P((lb-la)[AB],H[h])
allp={}
for tg in ('gk','rv'):
    R=[]
    for h in (tg+'1',tg+'7'):
        A,B=per(h); opp=['published formula']+[m for m in names if m.startswith('rule: ') and np.isfinite(F[h][m][A|B]).all()]+(['HAR-RV'] if tg=='rv' else [])
        for pr in ('C1','C2','C3','C4','C5','C6'):
            r=[comp(h,pr,x) for x in opp]; R.append((h,pr,r[0],max(x[3] for x in r),all(x[0]>0 and x[1]>0 for x in r),max(x[3] for x in r[1:] ) if tg=='gk' else np.nan,len(opp)))
    hb=holm([r[3] for r in R]); lv={(v['head'],v['procedure']):v for v in lane['verdicts'][tg]}
    for r,p in zip(R,hb):
        v=lv[r[0],r[1]]; allp[r[0],r[1]]=(r[3],r[4]); g=v['vs_present']['gain']
        print(f"{r[0]} {r[1]}: {r[2][0]:+5.1f} {r[2][1]:+5.1f} {r[2][2]:+5.1f} p {r[3]:.4f} Holm {p:.3f} lower everywhere {r[4]} | lane {g['A+B']:+5.1f} p {v['p_better']:.4f} Holm {v['holm_better']:.3f} {v['verdict']} opponents {r[6]}")
# 5 twins
print('\ntwins (A, B, A+B, p)')
for h,a,b_ in (('gk7','C3','stat average (9)'),('gk7','C3','Average of eight'),('gk7','stat average (9)','published formula'),('gk7','Average of eight','published formula'),('gk1','C4','gate-const'),('gk1','C4','stat average (9)'),('gk1','C4','HAR two regimes'),('gk1','C4','Average of eight'),('gk7','C4','gate-const'),('gk1','harconv-8','har10-ols'),('gk7','harconv-8','har10-ols'),('gk1','harconv-4','har10-ols'),('gk7','harconv-4','har10-ols'),('gk1','harconv-8','HAR two regimes'),('gk7','harconv-8','Average of eight'),('gk1','C6','large-solo'),('gk7','C6','large-solo'),('gk1','C5','C3'),('gk7','C5','C3'),('gk7','img-s','lin-img'),('gk7','lin-img','published formula'),('gk1','gru-16','lin-seq'),('gk1','patch-60','lin-patch'),('gk1','mlp-32','lin-ms'),('gk1','ols','published formula'),('gk7','ols','published formula'),('gk1','level-nonet (no online level)','published formula'),('gk7','level-nonet (no online level)','published formula')):
    print(' ',h,a,'vs',b_,' '.join('%+.1f'%x for x in comp(h,a,b_)[:3]),'p %.4f'%comp(h,a,b_)[3])
# 6 all planned tests of round 5 in one family
val=[t['raw'] for t in json.load(open('../value/decision.json'))['tests']]; c7=[x['p_better'] for x in lane['C7']]; ps=[v[0] for v in allp.values()]+val+c7; r=holm(ps); keys=list(allp)
print('\none Holm over round 5:',len(ps),'tests; C3 seven days %.3f'%r[keys.index(('gk7','C3'))],'; C4 one day %.3f'%r[keys.index(('gk1','C4'))],'; C7',c7); print('Bonferroni of C3 over 282 tests %.2f'%(282*allp['gk7','C3'][0]))
pickle.dump(allp,open('neural-p.pkl','wb'))
