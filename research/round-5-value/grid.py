from swings import *
from numpy.lib.stride_tricks import sliding_window_view

def dd_blocks(z,starts,b=28):
    n=len(z); rest=n-b*(starts.shape[1]-1)
    def chunks(l):
        x=sliding_window_view(np.r_[0.,np.cumsum(z)],l+1); prefix=x-x[:,0,None]
        return prefix[:,-1],prefix.max(1),prefix.min(1),np.max(np.maximum.accumulate(prefix,axis=1)-prefix,axis=1)
    sums,peaks,lows,falls=chunks(b); end=chunks(rest)
    def pick(x,y):
        v=x[starts];v[:,-1]=y[starts[:,-1]];return v
    levels=pick(sums,end[0]).cumsum(1);levels[:,1:]=levels[:,:-1].copy();levels[:,0]=0
    peak=np.maximum.accumulate(levels+pick(peaks,end[1]),axis=1)
    cross=peak[:,:-1]-levels[:,1:]-pick(lows,end[2])[:,1:]
    return -np.expm1(-np.maximum(pick(falls,end[3]).max(1),cross.max(1)))

def fee(mu,m2,mu0,m20,g):
    # Equate normalized quadratic utility E[r - gamma*r^2/2], charging a daily fee on the candidate.
    a=1-g*mu;delta=mu-mu0-g/2*(m2-m20)
    return 365*2*delta/(a+np.sqrt(np.maximum(0,a*a+2*g*delta)))

GAMMAS=[2,5,10]
COLS=['net','CAGR','sd','Sharpe','maxFall','turnPerYear','avgWeight','riskMatchedNetGain','RU2','RU5','RU10','horizonRU5','fee2','fee5','fee10','feeVsEqualRisk2','feeVsEqualRisk5','feeVsEqualRisk10']

def metrics(s,wt,c,t,starts,ref=None):
    w,turn=wt; r=s['r'];cost=turn*c*1e-4;gross=w*r;netr=gross-cost;logs=np.log1p(netr);levels=np.r_[0.,logs.cumsum()]
    dd=np.r_[-np.expm1(-np.max(np.maximum.accumulate(levels)-levels)),dd_blocks(logs,starts)]
    # BHHP volatility-timing utility: assume a constant conditional Sharpe equal to target*gamma.
    risk=w*np.sqrt(365*s['y1']);riskh=w*np.sqrt(365*s['y'])
    unit=t*risk-risk**2/2;unith=t*riskh-riskh**2/2
    x=np.c_[netr,netr*netr,logs,turn,w,unit,unith,r,r*r,gross,gross*gross]
    mu,m2,lg,tu,weight,ru,ruh,rm,r2,gm,g2=np.vstack([x.mean(0),bmeans(x,starts)]).T
    std=np.sqrt(np.maximum(0,m2-mu**2)); matched=np.sqrt(np.maximum(0,g2-gm**2)/(r2-rm**2))
    # Hindsight normalization only, no trades: benchmark scaled buy & hold, charge its opening fee once per segment.
    opens=np.r_[True,np.diff(s['idx'])!=1];ec=c*1e-4*opens; refret=r-ec
    a=np.c_[refret,refret**2];mm,mm2=np.vstack([a.mean(0),bmeans(a,starts)]).T
    mh=matched*mm;mh2=matched**2*mm2
    out=[365*mu,np.expm1(365*lg),np.sqrt(365)*std,np.sqrt(365)*mu/std,dd,365*tu,weight,365*(mu-mh)]
    out.extend([g*ru-365*tu*c*1e-4 for g in GAMMAS]);out.append(5*ruh-365*tu*c*1e-4)
    b0,b2=(mu,m2) if ref is None else ref
    for u,v in [(b0,b2),(mh,mh2)]:out.extend([fee(mu,m2,u,v,g) for g in GAMMAS])
    return np.stack(out,1),(mu,m2)

def run_grid(saved,B=999,quick=False):
    curves=[];data={};flips={}; end=[]
    for h,(m,f,parts) in saved.items():
        sets={**parts,'AB':join(parts['A'],parts['B'])}
        for p,s in sets.items():
            n=len(s['r']); starts=blockstarts(n,B); key=str(h)+p
            data[key]=rows={};flips[key]={}
            for t in ([.4] if quick else [.2,.4,.6]):
                for cap in ([1] if quick else [1,2]):
                    for band in ([0] if quick else [0,.05]):
                        if p=='AB':
                            a,b=[exposure(parts[z],t,cap,band) for z in 'AB']; w={k:tuple(np.r_[x,y] for x,y in zip(a[k],b[k])) for k in a}
                        else:w=exposure(s,t,cap,band)
                        for c in COST:
                            tag='%d/%d/%d/%d'%(round(t*100),cap,round(100*band),c);row=rows[tag]={}
                            base,ref=metrics(s,w['model'],c,t,starts)
                            for k,wt in w.items():
                                v=base if k=='model' else metrics(s,wt,c,t,starts,ref)[0]
                                diff=v-base;interval=ci(diff[1:]);row[k]=[v[0],diff[0],interval,2.4865*diff[1:].std(0,ddof=1)]
                                if t==.4 and cap==1 and k.startswith('synthetic'):
                                    curves.append(dict(horizon=h,period=p,cost_bp=c,band=band,loss_reduction_pct=int(k[9:]),gain=diff[0,0],interval=interval[0],fee5=v[0,13],fee5_interval=interval[13],net=v[0,0],net_interval=ci(v[1:,0]),relative_to_risk_matched=v[0,7],risk_matched_interval=ci(v[1:,7]),RU5gain=diff[0,9],RU5interval=interval[9],detect80=2.4865*diff[1:,0].std(ddof=1)))
                        if t==.4 and cap==1 and not band:flips[key]=sign_attribution(s,w,starts)
            print('grid',key,n,len(rows),flush=True)
    return dict(columns=COLS,dimensions='target%/cap/band_pp/cost_bp; per forecast [estimate, minus published, paired 95% interval by column for difference, 80% detectable difference at nominal one-sided 5%]; fee means charge on named forecast relative to published or contemporaneous risk-scaled buy & hold',data=data),curves,flips

def sign_attribution(s,w,starts):
    # Hold the exposure path fixed. Randomize all signs of simple returns, preserving absolute moves.
    r=s['r']; v,b=w['model'];z=np.random.default_rng(SEED).choice([-1.,1.],size=(len(starts),len(r)))
    out={}
    for k,(u,d) in w.items():
        x=(u-v)*r; delta=(d-b)*.001
        part=(u.mean()-v.mean())*r.mean(); flip=365*(z@x/len(r)-delta.mean())
        # Recompute exposure-drift decomposition inside bootstrap.
        X=bmeans(np.c_[r,u-v,x,delta],starts); drift=X[:,0]*X[:,1]
        out[k]=dict(drift=365*part,driftCI=365*ci(drift),timing=365*(x.mean()-part),timingCI=365*ci(X[:,2]-drift),negative_cost=-365*delta.mean(),negative_cost_CI=-365*ci(X[:,3])[::-1],net_gain=365*(x-delta).mean(),random_sign_expectation=-365*delta.mean(),random_sign_95=ci(flip))
    return out

def extra_scores(saved,rv):
    # Native loss, plain misses, median calibration and five-minute proxy. Causal calibrations use only fully known outcomes.
    out={}
    for h,(m,f,parts) in saved.items():
        y=fc.later_mean(m.var,h); ry=fc.later_mean(rv,h); aff={}
        for k,v in f.items():
            med=pd.Series(y/v).shift(h).expanding(1).median().to_numpy(); mult=pd.Series(ry/v).shift(h).expanding(1).mean().to_numpy()
            aff[k]=np.c_[fc.qlike(y,v),100*np.abs(np.sqrt(y)-np.sqrt(v)),100*np.abs(np.sqrt(y)-np.sqrt(v*med)),fc.qlike(ry,v*mult)]
        for p,s in {**parts,'AB':join(parts['A'],parts['B'])}.items():
            i=s['idx'];starts=blockstarts(len(i),999);results=out[str(h)+p]={}
            for k,x0 in aff.items():
                x=x0[i];diff=aff['model'][i]-x;results[k]=dict(mean=x.mean(0),median_miss=np.median(x[:,1]),gain=diff.mean(0),gain_interval=ci(bmeans(diff,starts)),QLIKE_gain_pct=100*(1-x[:,0].mean()/aff['model'][i,0].mean()))
    return dict(columns=['QLIKE','absolute pp miss','typical-day absolute pp miss','QLIKE recalibrated 5-minute RV'],data=out)

def rv5(m):
    with np.load(ROOT/'round4/shared-data/btc-5min.npz') as file:
        c=file['close'];r=np.r_[0.,np.diff(np.log(c))]; v=(r*r).reshape(-1,288).sum(1)
        assert len(v)==len(pd.date_range('2012-01-01',m.days[-1]))
    return np.maximum(v[-len(m.days):],1e-7)

if __name__=='__main__':
    with open('inputs.pkl','rb') as file:saved=pickle.load(file)
    grid,curve,flips=run_grid(saved)
    dump('grid.json',grid);dump('value-curve.json',curve);dump('attribution.json',flips)
    dump('scores.json',extra_scores(saved,rv5(saved[1][0])))
