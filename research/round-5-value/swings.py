from common import *
import pickle

R4=['HAR two regimes','Average']
CAND=['synthetic5',*R4]

def forecasts(data,h):
    m=fc.Market({d:v for d,v in data.items() if d>=fc.START})
    warm=range(120,len(m.days)); f=m.volatility(h,warm)
    for k in (90,365):
        name=f'{k}-day mean'; f[name]=pd.Series(m.var).rolling(k).mean().to_numpy()
        if h==1:f[name+', weekday']=f[name]*f['all days, weekday']/f['all days']
    return m,f

def stored(m,f,h,repair=False):
    path=RISK/'data'/('results-without-record.pkl' if repair else 'results.pkl')
    with path.open('rb') as file: old=pickle.load(file)
    diff={}
    for key in (*f,*R4):
        y=old['S',h,'present model' if key=='model' else key][-len(m.days):]
        if key in R4:f[key]=y;continue
        diff[key]=np.nanmax(np.abs(y/f[key]-1))
    assert max(diff.values())<1e-7,diff
    return diff

def trade(want,r,cap,band):
    # Drift between closes ignoring second-order cost financing.
    prev=0.; w=np.empty_like(r); turn=w.copy()
    for i,goal in enumerate(want):
        w[i]=prev if i and prev<=cap and abs(goal-prev)<band else goal
        turn[i]=abs(w[i]-prev); prev=w[i]*(1+r[i])/(1+w[i]*r[i])
    return w,turn

def perturb(data,h,m,f):
    d='2021-06-30'; cut=m.days.index(d)+1
    bad={t:(p if t<=d else [10,14,9,10]) for t,p in data.items()}; m2,g=forecasts(bad,h)
    n=0
    for k in g:
        assert np.array_equal(f[k][:cut],g[k][:cut],equal_nan=True); n+=cut
    for k in f:
        for band in [0,.05]:
            def positions(m,v):
                j=m.days.index('2020-01-01'); goal=np.minimum(1,.4/np.sqrt(365*v[j:-1]));return trade(goal,np.expm1(m.ret[j+1:]),1,band)
            v=(g[k] if k in g else f[k]).copy();v[cut:]=.04
            for u,z in zip(positions(m,f[k]),positions(m2,v)):
                count=cut-m.days.index('2020-01-01'); assert np.array_equal(u[:count],z[:count]); n+=count
    return dict(cut=d,unchanged=n,stored='Upstream perturbation in round4/risk/leak-real.json. Here perturb saved forecasts after cut.')

def series(m,f,h,p,begin='2016-07-18'):
    idx=bounds(m,h,p);idx=idx[idx>=m.days.index(begin)]
    y=fc.later_mean(m.var,h)[idx]; r=np.expm1(m.ret[idx+1]); y1=m.var[idx+1]
    fs={k:v[idx] for k,v in f.items()}; assert np.all(np.isfinite(list(fs.values())))
    for a in DROPS:fs['synthetic'+str(a)]=exact(fs['model'],y,a,SEED+idx[0]+h)
    fs['stress5']=exact(fs['model'],y,5,SEED+idx[0]+h,True)
    fs['perfect1']=y1
    if h==7:fs['perfect7']=y
    init=np.expm1(m.ret[idx[0]-364:idx[0]+1]).std()**2
    fs['constant']=np.full(len(idx),init); fs['hold']=np.full(len(idx),1/365.)
    return dict(idx=idx,y=y,y1=y1,r=r,fs=fs)

def exposure(s,t=.4,cap=1,band=0):
    r=s['r'];return {k:trade(np.ones_like(r) if k=='hold' else np.minimum(cap,t/np.sqrt(365*v)),r,cap,band) for k,v in s['fs'].items()}

def net(s,w,c):return {k:a*s['r']-c*1e-4*b for k,(a,b) in w.items()}

def deciding(parts,h,rules,B=9999):
    # Four one-sided intersection tests, including diagnostics with information not available ex ante.
    nets={p:net(parts[p],exposure(parts[p]),10) for p in 'AB'}
    for p in 'AB':nets[p]['cash']=np.zeros_like(nets[p]['hold'])
    y={k:365*np.concatenate([nets[p][k] for p in 'AB']) for k in nets['A']}
    start=blockstarts(len(y['hold']),B); results=[]
    for cand in ['synthetic5',R4[h==7]]:
        opp=[k for k in [*rules,*R4,'cash','constant','hold'] if k!=cand]
        rows={}
        for k in opp:
            x=y[cand]-y[k]; q=test(x,h,start)
            q['periods']={p:365*(nets[p][cand]-nets[p][k]).mean() for p in 'AB'};rows[k]=q
        best={p:max([k for k in rules if k!='model'],key=lambda k:nets[p][k].mean()) for p in 'AB'}
        best['AB']=max([k for k in rules if k!='model'],key=lambda k:y[k].mean())
        results.append(dict(h=h,candidate=cand,comparisons=rows,raw=max(v['p'] for v in rows.values()),both=all(min(v['periods'].values())>0 for v in rows.values()),best_rule=best,net={p:365*nets[p][cand].mean() for p in 'AB'}|{'AB':y[cand].mean()}))
    return results

def finalize(rows):
    for q,p in zip(rows,holm([q['raw'] for q in rows])):
        q['holm']=p;q['pass']=p<.05 and q['both']
    return rows

def join(a,b):
    return {k:np.r_[a[k],b[k]] if k!='fs' else {i:np.r_[a[k][i],b[k][i]] for i in a[k]} for k in a}

def main(real):
    if real:
        assert not Path('decision.json').exists()
        data=json.loads((FM/'round2/bitstamp.json').read_text());data={d:v for d,v in data.items() if d<='2026-12-22'}
    else:data=sim()
    full=fc.Market(data); check={'highGK':[(d,v) for d,v in zip(full.days,full.var) if v>.1], 'version':fc.VERSION}
    rows=[];alt=[];saved={}
    for h in [1,7]:
        m,f=forecasts(data,h); rules=list(f); ck=check[h]={}
        if real:ck['alignment']=stored(m,f,h)
        else:f.update({k:f['model']*(1.01+i/10) for i,k in enumerate(R4)})
        ck['perturb']=perturb(data,h,m,f);parts={p:series(m,f,h,p) for p in PERIODS};saved[h]=(m,f,parts)
        rows.extend(deciding(parts,h,rules)); print('complete',h,flush=True)
        if real:
            g={k:f[k] for k in rules};ck['repair_alignment']=stored(m,g,h,True)
            ck['repair_max_forecast_change']={k:np.nanmax(abs(g[k]-f[k])) for k in R4}
            alt.extend(deciding({p:series(m,g,h,p) for p in 'AB'},h,rules))
    out=dict(check=check,tests=finalize(rows),repair=finalize(alt) if alt else [])
    if real:
        dump('decision.json',out)
        with open('inputs.pkl','xb') as file:pickle.dump(saved,file)
    return saved,out

def sim():
    rng=np.random.default_rng(SEED);days=pd.date_range('2011-08-18','2026-12-22').strftime('%Y-%m-%d'); n=len(days)
    s=.02+.012*np.sin(np.arange(n)*.014); u=rng.normal(size=n)*s; c=np.cumsum(u); o=c-u
    return dict(zip(days,np.exp(np.c_[o,np.maximum(o,c)+.3*s,np.minimum(o,c)-.3*s,c]).tolist()))
if __name__=='__main__':main(sys.argv[1]=='real')
