"""Lead's own code: four economic tests, reasons for failure, weekly and price-change thresholds, exception at 50 bp.
Uses the raw daily file, the repository forecast functions and the stored round 4 forecasts; no code of lane V."""
import sys,json,pickle; sys.path.insert(0,'../../repository/programs/python')
import numpy as np, forecast as fc
from scipy import stats
from scipy.optimize import brentq
from scipy.special import erf
d=json.load(open('../../forecast-models/round2/bitstamp.json')); d={k:tuple(map(float,v)) for k,v in d.items() if fc.START<=k<='2026-12-22'}
M=fc.Market(d); days=M.days; ix={x:i for i,x in enumerate(days)}; r=np.expm1(M.ret); n0=len(days)
R4=pickle.load(open('../../round4/risk/data/results.pkl','rb'))
def go(w0,per,bp):
    prev=0.; out=[]
    for w,t in zip(w0,per): out.append(w*r[t+1]-bp/1e4*abs(w-prev)); prev=w*(1+r[t+1])/(1+w*r[t+1])
    return np.array(out)
ql=lambda y,f:(y/f-np.log(y/f)-1).mean()
def pval(x,h,rng):
    n=len(x); L=max(7,2*(h-1)); u=x-x.mean(); v=u@u/n+2*sum((1-j/(L+1))*(u[j:]@u[:-j])/n for j in range(1,L+1)); p1=stats.norm.sf(x.mean()/np.sqrt(v/n))
    k=-(-n//28); s=rng.integers(0,n-27,(5000,k)); idx=(s[:,:,None]+np.arange(28)).reshape(5000,-1)[:,:n]; b=x[idx].mean(1)
    return max(p1,(1+(b-x.mean()>=x.mean()).sum())/5001)
lane={(t['h'],t['candidate']):t for t in json.load(open('../value/decision.json'))['tests']}
rng=np.random.default_rng(77)
for h in (1,7):
    f=dict(M.volatility(h,range(120,n0)))
    for k in (90,365):
        c=np.cumsum(np.r_[0,M.var]); z=np.full(n0,np.nan); z[k-1:]=(c[k:]-c[:-k])/k; f[f'{k}-day mean']=z
        if h==1: f[f'{k}-day mean, weekday']=z*f['all days, weekday']/f['all days']
    simple=[k for k in f if k!='model']
    for k in ('HAR two regimes','Average'): f[k]=R4['S',h,k][-n0:]
    y=fc.later_mean(M.var,h); P=[np.arange(ix[a],ix[b]-h+1) for a,b in (('2020-01-01','2022-12-31'),('2023-01-01','2026-12-22'))]
    N={}
    for k,v in f.items(): N[k]=[go(np.minimum(1,.4/np.sqrt(365*v[p])),p,10) for p in P]
    syn=[]
    for p in P:
        yy,ff=y[p],f['model'][p]; k=brentq(lambda k:ql(yy,ff**(1-k)*yy**k)-.95*ql(yy,ff),0,1); syn.append(go(np.minimum(1,.4/np.sqrt(365*ff**(1-k)*yy**k)),p,10))
    N['synthetic5']=syn; N['hold']=[go(np.ones(len(p)),p,10) for p in P]; N['cash']=[np.zeros(len(p)) for p in P]
    N['constant']=[go(np.full(len(p),min(1,.4/np.sqrt(365)/r[p[0]-364:p[0]+1].std())),p,10) for p in P]
    J={k:np.concatenate(v) for k,v in N.items()}; Q={k:ql(np.concatenate([y[p] for p in P]),np.concatenate([v[p] for p in P])) for k,v in f.items()}
    print(f'\nS{h}: net per year pooled (A/B), QLIKE against published'); 
    for k in sorted(J,key=lambda k:-J[k].mean()): print(f"  {k:24s} {36500*J[k].mean():6.2f} ({36500*N[k][0].mean():6.2f}/{36500*N[k][1].mean():6.2f}) Sharpe {J[k].mean()/max(J[k].std(),1e-12)*365**.5:5.2f} "+(f"QLIKE {100*(Q[k]/Q['model']-1):+6.1f}%" if k in Q else ''))
    more=[k for k in simple if J[k].mean()>J['model'].mean()]; print('  simple rules earning more than the published forecast:',len(more),'of',len(simple),'; all with worse QLIKE:',all(Q[k]>Q['model'] for k in more))
    ps={k:pval(J[k]-J['model'],h,rng) for k in simple}; print('  smallest one-sided p that a simple rule earns more: %.3f (%s)'%min((v,k) for k,v in ps.items()))
    for cand in ('synthetic5','HAR two regimes' if h==1 else 'Average'):
        opp=[k for k in J if k not in (cand,'synthetic5')]; p={k:pval(J[cand]-J[k],h,rng) for k in opp}; t=lane[h,cand]
        nh={k:v for k,v in p.items() if k!='hold'}; dl=max(abs(p[k]-t['comparisons'][k]['p']) for k in opp); dg=max(abs((J[cand]-J[k]).mean()*365-t['comparisons'][k]['gain']) for k in opp)
        print(f"  TEST {cand}: max p {max(p.values()):.3f} ({max(p,key=p.get)}); lane {t['raw']:.3f}; without hold {max(nh.values()):.3f} ({max(nh,key=nh.get)}); against cash {p['cash']:.3f}; opponents {len(opp)}/{len(t['comparisons'])}; largest difference to lane: p {dl:.3f}, gain {100*dg:.2f} points")
print('\nThresholds, long/short, pooled and by period')
cl=M.close
def path(step,which):
    q=[np.arange(ix[a],ix[b]-step+1,step) for a,b in (('2020-01-01','2022-12-31'),('2023-01-01','2026-12-22'))]; i=np.concatenate([q[j] for j in which]); return np.expm1(cl[i+step]-cl[i])  # close holds logs
T=json.load(open('../value/thresholds.json')); worst=0
for step in (1,7):
    for tag,wh in (('A',[0]),('B',[1]),('AB',[0,1])):
        x=path(step,wh); n=len(x); s=np.where(x>=0,1.,-1.); rms=np.sqrt((x*x).mean())
        net=lambda m,c:(x*m).mean()-c*(1+(1-m[1:]*m[:-1]).sum())/n
        row=[]
        for bp in (0,5,10,25,50):
            c=bp/1e4; ref=max(0,x.mean()-c/n); L=T[f'{step}{tag}']['costs'][str(bp)]['LS']
            a=brentq(lambda p:net((2*p-1)*s,c)-ref,.5,1); b=brentq(lambda q:net(erf(np.sqrt(q/(2*(1-q)))*x/rms),c)-ref,1e-9,.9)
            worst=max(worst,abs(a-L['hit_both'][0]),abs(b-L['R2_both'][0])); row.append(f'{100*a:.2f}/{100*b:.2f}')
        print(f'  step {step} {tag:2s} n={n}: hits%/R2% at 0,5,10,25,50 bp:',' '.join(row))
print('  largest difference to lane %.1e'%worst)
G=json.load(open('../value/grid.json'))['data']; C=0
for k in ('1A','1B','7A','7B'): C+=sum(v['model'][0][0]<=0<v['synthetic5'][0][0] for v in G[k].values())
print('grid: settings where 5% turns loss into gain (arithmetic):',C,'of',sum(len(G[k]) for k in ('1A','1B','7A','7B')))
print('grid: settings with published net <= 0:',sum(v['model'][0][0]<=0 for k in ('1A','1B','7A','7B') for v in G[k].values()))
print('same QLIKE, errors on other side, gain over published at 50 bp:',[(k,[round(100*G[k]['40/1/0/50'][z][1][0],2) for z in ('synthetic5','stress5')],[round(100*q,2) for q in G[k]['40/1/0/50']['stress5'][2][0]]) for k in ('1AB','7AB')])
print('R2 5%, excess over cash and hold, interval: ',[(k,bp,[round(100*v,1) for v in T[k]['costs'][bp]['LS']['price_change']['excess_both']]) for k in ('1A','1B','1AB','7A','7B','7AB') for bp in ('10','25')])
