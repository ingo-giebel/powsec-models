"""Independent round 11 audit. Run in check with python3.14 -B recalc11.py.
Only raw data, exported calls and price/stress panels are used. Returns and
losses are fractions; terminal wealth in USD for 100,000 initially.
Default replay keeps the original incomplete-leverage exclusion. To use a
subsequently completed margin history, pass --new-margin explicitly.
"""
from pathlib import Path
import json, os, sys
os.environ['VECLIB_MAXIMUM_THREADS'] = '1'
os.environ['OPENBLAS_NUM_THREADS'] = '1'
import numpy as np
import pandas as pd
from scipy.special import expit, logit
from scipy.stats import rankdata

DATA = Path('../data')
OUT = Path('recalc11.json')
FIRST = '2019-01-01'
YEAR = 252
MIN_TEST = 126
NBOOT = 2000
COST = np.array([.002,.0005,.0002])
FIVE = ['ETH','LTC','XRP','BCH','XLM']
OMIT = set('BTC BCC BCHABC TUSD PAX USDC USDSOLD BUSD EUR GBP AUD PAXG WNXM SUSD USDP USTC WBTC WBETH FDUSD AEUR EURI BNSOL XUSD USD1 BFUSD USDE KGST BETH RLUSD XAUT USDS'.split()) | set(FIVE)

def csv(file):
    return pd.read_csv(file+'11.csv',index_col=0,parse_dates=[0])
P, S, H = map(csv, ['prices','stress','calls'])
D = P.index
DT = H.index
T = len(DT)
assert DT.equals(D[-T-1:-1])
R = P.pct_change(fill_method=None).shift(-1)
G = 1+R.iloc[-T-1:-1,:3].to_numpy()
JOINT = H['Either alarm'].map({'B':0,'M':1,'T':2}).values

def save(res):
    OUT.write_text(json.dumps(res, sort_keys=True, indent=2, allow_nan=False,
                              default=lambda x:x.tolist())+'\n')
    print('saved',list(res),flush=True)

def measures(g):
    w = np.cumprod(np.r_[1.,g])
    depth = 1-w/np.maximum.accumulate(w)
    tail = np.sort(w[21:]/w[:-21]-1)
    return dict(end=1e5*w[-1], fall=depth.max(), depth=depth.mean(),
                worst21=tail[:int(np.ceil(len(tail)*.05))].mean())

def shift_summary(g):
    ans = measures(g[0])
    w = np.cumprod(np.column_stack([np.ones(len(g)),g]),axis=1)
    mdd = 1-(w/np.maximum.accumulate(w,axis=1)).min(axis=1)
    ans.update(shifts=len(g)-1,p_fall=np.mean(mdd[1:]<=mdd[0]+1e-13),
               p_end=np.mean(w[1:,-1]>=w[0,-1]*(1-1e-13)))
    return ans

def shifts(c):
    n = len(c)
    return c[(np.arange(n)[None,:]-np.r_[0,21:n-20].reshape(-1,1))%n]

def asset_factor(c):
    old = np.roll(c,1,axis=-1)
    fees = (COST[c]+COST[old])*(c!=old)
    fees[...,0] = COST[c[...,0]]
    return G[np.arange(T),c]*(1-fees)

def part_a():
    return {col:shift_summary(asset_factor(shifts(H[col].map({'B':0,'M':1,'T':2}).values)))
            for col in H.columns[[0,4,5]]}

def clean(aligned=False):
    raw = json.loads((DATA/'coins.json').read_text())
    names = {k[:-4] for k in raw}
    coins,broken,cuts = {},[],[]
    for key,v in raw.items():
        name = key[:-4]
        if name in (OMIT-({"WNXM"} if aligned else set())) or any(name.endswith(s) and name[:-len(s)] in names
                               for s in ('UP','DOWN','BEAR','BULL')): continue
        d = pd.to_datetime(v['days'])
        x = np.array(v['close'])
        split = np.where((np.diff(d)>=np.timedelta64(3,'D')) &
                         (np.abs(np.diff(np.log(x)))>np.log(3)))[0]+1
        if len(split): cuts.append(name)
        for j,ix in enumerate(np.split(np.arange(len(d)),split)):
            if len(ix)<(380 if aligned else YEAR): continue
            q = pd.Series(x[ix],index=d[ix]).reindex(D).loc[d[ix[0]]:d[ix[-1]]].ffill().dropna()
            if len(q)<=YEAR and not aligned: continue
            token = name if j==0 else f'{name}_{j}'
            coins[token] = q
            if v['status']=='BREAK' or j<len(split): broken.append(token)
    return coins,broken,cuts

def scored(coins):
    return {k:x for k,x in coins.items() if len(x.iloc[YEAR:].loc[FIRST:])>=MIN_TEST}

def describe(coins,broken):
    eligible = {k:x.iloc[YEAR:].loc[FIRST:] for k,x in coins.items()}
    def facts(keys):
        out = []
        for k in sorted(keys):
            x = eligible[k]
            b = P.BTC.loc[x.index[[0,-1]]]
            out.append((x.iloc[-1]/x.iloc[0], b.iloc[-1]/b.iloc[0]))
        value, btc = np.array(out).T
        return dict(n=len(value), median=np.median(value), beat_btc=np.mean(value>btc),
                    loss90=np.mean(value<.1), mean=np.mean(value))
    monthly = pd.DataFrame(eligible).resample('ME').last()
    result = dict(all=facts(coins),failed=facts(set(coins)&set(broken)),
                  live=facts(set(coins)-set(broken)))
    for n in (6,12,24):
        for scale,r in [('log',np.log(monthly).diff()),('simple',monthly.pct_change(fill_method=None))]:
            corr = r.corr(min_periods=n)
            pairs = corr.values[np.triu_indices(len(corr),1)]
            m = np.isfinite(np.diag(corr)).sum()
            rho = np.nanmean(pairs)
            result[f'{scale}_{n}'] = dict(pairs=np.isfinite(pairs).sum(), rho=rho,
                                         effective=m/(1+(m-1)*rho))
    return result

def panel(coins):
    return pd.DataFrame(coins).reindex(D)

def fair(coins):
    # Precompute each possible buy-and-drift basket for the remainder of
    # its month. Re-use it in every shift, not just on the original entries.
    a = panel(coins).join(P[FIVE])
    valid = (a.notna().cumsum()>YEAR)&a.notna()
    base = a.ffill().to_numpy()
    tb = P.TBILL.to_numpy()
    for j in range(len(a.columns)):
        live = np.flatnonzero(a.iloc[:,j].notna())
        e = live[-1]
        base[e:,j] = base[e,j]*(tb[e:]/tb[e])
    q = base[-T-1:]; allowed = valid.loc[DT].to_numpy()
    new = np.r_[True,DT.month[1:]!=DT.month[:-1]]
    lut = np.ones((T,24))
    for i in range(T):
        j = min(T,i+24)
        ix = allowed[i]
        m = q[i:j+1,ix]/q[i,ix]
        basket = .5*(P.BTC.to_numpy()[-T-1:][i:j+1]/P.BTC.to_numpy()[-T-1+i]+m.mean(axis=1))
        lut[i,:j-i] = basket[1:]/basket[:-1]

    def run(c):
        starting = new | (c!=0) | (np.roll(c,1,axis=1)!=0)
        start = np.maximum.accumulate(np.where(starting,np.arange(T),0),axis=1)
        r = asset_factor(c)
        r *= np.where(c==0,lut[start,np.arange(T)-start]/G[:,0],1)
        return r
    return dict(joint=shift_summary(run(shifts(JOINT))), always=measures(run(np.zeros((1,T),int))[0]),
                start_names=allowed[0].sum(),end_names=allowed[-1].sum())

def pick(coins):
    # Trailing three-month log momentum, one close lag. Trade only on a
    # 50% lead over the absolute current score; no future rank information.
    a = P[['BTC']+FIVE].join(panel(coins))
    score = np.log(a/a.shift(63)).shift().where((a.notna().cumsum()>YEAR)&a.notna()).loc[DT]
    gains = (a.shift(-1)/a).loc[DT].fillna(1).to_numpy()
    def test(width):
        current = None; factors = asset_factor(JOINT); changes = 0
        for i,s in enumerate(score.iloc[:,:width].to_numpy()):
            if JOINT[i]!=0:
                current = None; continue
            winner = np.nanargmax(s)
            if current is None or not np.isfinite(s[current]) or s[winner]-s[current]>.5*abs(s[current]):
                if current is not None:
                    factors[i] *= 1-2*COST[0]; changes += 1
                current = winner
            factors[i] *= gains[i,current]/G[i,0]
        return dict(**measures(factors), switches=changes)
    return dict(all=test(len(a.columns)),five=test(6))

# Own price basis: standardised multi-scale returns, ranges, drawdowns,
# relative volatility, recent extremes, downside ratio and serial dependence.
BASIS = ['x'+str(i) for i in range(14)]
SWING = BASIS[:3]
MODELS = ['storm','swing','market','index']

def features(x,exchange=False):
    z = np.log(x); d = z.diff(); r2 = d.pow(2)
    sd = r2.ewm(halflife=30,adjust=False).mean().pow(.5).clip(lower=1e-8)
    def rms(n): return r2.rolling(n,min_periods=20).mean().pow(.5).clip(lower=1e-8)
    inputs = [rms(21)/rms(252), rms(63)/rms(504), sd/sd.expanding().mean()]
    inputs += [z.diff(n)/(sd*np.sqrt(n)) for n in (1,5,21,63,126,252)]
    inputs += [(z-z.rolling(n).max())/(sd*np.sqrt(n)) for n in (21,126)]
    inputs += [d.abs().rolling(21).max()/sd,
               d.clip(upper=0).pow(2).rolling(63).mean()/rms(63)**2,
               (d*d.shift()).rolling(21).mean()/rms(21)**2]
    data = pd.DataFrame(dict(zip(BASIS,inputs)),index=x.index)
    if exchange:
        data['due'] = x.index.to_series().shift(-21)
        floor = z[::-1].rolling(21).min()[::-1].shift(-1)
    else:
        data['due'] = x.index + pd.Timedelta(days=30)
        floor = z[::-1].rolling('30D',closed='left').min()[::-1]
    data['sigma'] = sd*np.sqrt(21)
    data['fall'] = (floor<=z-1.5*data.sigma).astype(float).where(data.due<=x.index[-1])
    data['f20'] = (floor<=z+np.log(.8)).astype(float).where(data.fall.notna())
    if not exchange:
        data['volatility'] = (sd.expanding().median()/sd).clip(upper=1)
        data['average'] = (x>x.rolling(200).mean()).astype(float)
        peak = x.iloc[0]; held = True; states = []
        for p,s,h in zip(x,data.sigma,x.rolling(30).max()):
            if held:
                peak = max(peak,p); held = np.log(peak/p)<1.5*s
            elif p>=h: held=True;peak=p
            states.append(float(held))
        data['stop'] = states
    return data.iloc[YEAR:]

def markets(reconcile=False):
    sample = []
    for file in sorted(Path('../../round9/data').glob('*.json')):
        q = json.loads(file.read_text())['chart']['result'][0]
        d = pd.to_datetime(q['timestamp'],unit='s',utc=True).tz_convert(q['meta']['exchangeTimezoneName']).tz_localize(None).normalize()
        v = q['indicators']
        x = pd.Series(v['adjclose'][0]['adjclose'] if 'adjclose' in v else v['quote'][0]['close'],index=d)
        x = x[x>0].groupby(level=0).last().loc[:D[-1]]
        if reconcile:
            indexed = np.exp(np.log(x).diff().clip(-.3,.3).fillna(0).cumsum())
            sample.append(audit_frame(indexed,True).iloc[YEAR:].dropna(subset=['fall',*SWING]).iloc[::5])
            continue
        sample.append(features(x,True)[BASIS+['due','fall']].dropna())
    assert len(sample)==98
    return pd.concat(sample)

def logistic(x,y,test):
    mu,scale = x.mean(axis=0),x.std(axis=0).clip(min=1e-9)
    def augment(mat): return np.column_stack((np.ones(len(mat)),(mat-mu)/scale))
    X = augment(x); penalty = np.diag(np.r_[0,np.full(x.shape[1],.03*len(y))])
    b = np.zeros(X.shape[1]); b[0] = logit(y.mean())
    for _ in range(20):
        prob = expit(X@b)
        h = (X.T*(prob*(1-prob)))@X+penalty
        step = np.linalg.solve(h,X.T@(prob-y)+penalty@b)
        b -= step
        if np.max(abs(step))<1e-10: break
    return expit(augment(test)@b)

def network(x,y,test,year):
    import torch
    torch.set_num_threads(1)
    torch.manual_seed(911+year)
    # Fifteen independent initialisations and random minibatch streams.
    loc,scale = x.mean(0),x.std(0).clip(min=1e-7)
    def tensor(m): return torch.tensor(((m-loc)/scale).clip(-5,5),dtype=torch.float32)
    X,Y,Z = tensor(x),torch.tensor(y,dtype=torch.float32),tensor(test)
    n = 3*5
    pars = []
    for a,b in [(14,24),(24,12),(12,1)]:
        pars += [(torch.randn(n,a,b)*np.sqrt(2/(a+b))).requires_grad_(),torch.zeros(n,1,b,requires_grad=True)]
    def forward(h):
        for w,b in zip(pars[::2],pars[1::2]):
            h = h@w+b
            if h.size(-1)>1: h = h.tanh()
        return h.squeeze(-1)
    # Explicit Adam steps avoid optional graph compiler/cache initialisation.
    m = [torch.zeros_like(p) for p in pars]; v = [t.clone() for t in m]
    for t in range(1,201):
        idx = torch.randint(len(X),(n,384))
        loss = torch.nn.functional.binary_cross_entropy_with_logits(forward(X[idx]),Y[idx])
        loss.backward()
        with torch.no_grad():
            for i,p in enumerate(pars):
                m[i].lerp_(p.grad,.1); v[i].mul_(.999).addcmul_(p.grad,p.grad,value=.001)
                p.addcdiv_(m[i],v[i].sqrt()+1e-8,value=-.006*np.sqrt(1-.999**t)/(1-.9**t))
                p.grad = None
    with torch.no_grad():
        return torch.cat([forward(batch).sigmoid().mean(0) for batch in Z.split(2048)]).numpy()

def walk(coins):
    btc = features(P.BTC)
    u = pd.concat({k:features(x) for k,x in coins.items()}|{'BTC':btc},names=['asset','time'])
    dates = u.index.get_level_values('time')
    m = markets(); base = pd.concat([m,u[BASIS+['due','fall']].droplevel(0)]).dropna()
    risk = S.iloc[:,:6].copy()
    risk['y'] = u.fall.groupby(level=1).mean()
    for yr in range(2019,2027):
        jan = pd.Timestamp(yr,1,1)
        past = base[base.due<jan]; test = dates.year==yr; sample = u.loc[test]
        y = past.fall.values
        print('training',yr,len(y),len(sample),flush=True)
        u.loc[test,'storm'] = network(past[BASIS].values,y,sample[BASIS].values,yr)
        u.loc[test,'swing'] = logistic(past[SWING].values,y,sample[SWING].values)
        u.loc[test,'normal'] = y.mean()
        a = risk[risk.index+pd.Timedelta(days=30)<jan].dropna()
        u.loc[test,'market'] = logistic(a.values[:,:6],a.y.values,risk.loc[dates[test]].values[:,:6])
        u.loc[test,'usual'] = a.y.mean()
    u['index'] = expit(logit(u.normal)+.5*(logit(u.storm)-logit(u.normal)+logit(u.market)-logit(u.usual)))
    return u

def detection(frame):
    data = frame.dropna(subset=['fall','storm'])
    q = data.index.get_level_values(-1).to_period('Q')
    y = data.fall.values==1
    groups = [np.where(q==p)[0] for p in sorted(q.unique())]
    rng = np.random.default_rng(411)
    n = len(groups)
    weights = rng.multinomial(n,[1/n]*n,size=NBOOT)
    def auc(pred,y):
        # Concordant positive-negative pair counts by ordered quarter pair.
        pos = [np.sort(pred[g[y[g]]]) for g in groups]
        neg = [np.sort(pred[g[~y[g]]]) for g in groups]
        scores = np.array([[(np.searchsorted(b,a,'left').sum()+np.searchsorted(b,a,'right').sum())/2
                            for b in neg] for a in pos])
        counts = np.outer(list(map(len,pos)),list(map(len,neg)))
        def draw(mat): return ((weights@mat)*weights).sum(1)
        return scores.sum()/counts.sum(),draw(scores)/draw(counts)
    out = dict(n=len(data), events=y.sum(), frequency=y.mean(), quarters=n)
    intervals = {}
    for name in MODELS+['sigma','sigma20']:
        a,b = auc(data['sigma' if name=='sigma20' else name].values, data.f20.values==1 if name=='sigma20' else y)
        out[name] = dict(auc=a,ci=np.quantile(b,[.025,.975]),p_chance=np.mean(b<=.5))
        intervals[name] = b
    delta = intervals['storm']-intervals['swing']
    out['storm_minus_swing'] = dict(ci=np.quantile(delta,[.025,.975]),p=np.mean(delta<=0))
    return out

def targets(h):
    p = h[['volatility','average','stop']].copy()
    for key in MODELS+(['leverage'] if 'leverage' in h else []):
        base = {'leverage':'baselev','market':'usual'}.get(key,'normal')
        p[key] = (h[base]/h[key]).clip(upper=1)
    w = p.shift(1).fillna(1).values.copy()
    for i in range(1,len(w)):
        near = np.abs(w[i]-w[i-1])<.2
        w[i,near] = w[i-1,near]
    return pd.DataFrame(w,index=h.index,columns=p.columns)

def returns(w,r,b,coin=.002,cash=.0002):
    changes = np.abs(np.diff(w,axis=-1,prepend=0.))*(coin+cash)
    changes[...,0] = coin*w[...,0]+cash*(1-w[...,0])
    return (1+b+(r-b)*w)*(1-changes)

def protection(u,coins):
    steps = np.r_[0,28:len(P.loc[FIRST:])-27:7]
    names = ['volatility','average','stop']+MODELS
    all_loss = np.zeros((len(names),len(steps)))
    outputs = []
    for k,x in coins.items():
        h = u.loc[k].loc[FIRST:]; w = targets(h).values[:-1].T
        r = x.loc[h.index].pct_change().values[1:]; b = R.TBILL.loc[h.index[:-1]].values
        pos = np.concatenate([w,np.broadcast_to(w.mean(1)[:,None],w.shape),np.ones((1,len(r)))])
        p = np.log(returns(pos,r,b)).cumsum(axis=1)
        high = np.maximum(0,np.maximum.accumulate(p,axis=1)); loss = (high-p).max(1)
        outputs.append((pos.mean(1),p[:,-1],loss))
        take = (np.arange(len(r))-steps[:,None])%len(r)
        for i,v in enumerate(w):
            value = np.log(returns(v[take],r,b)).cumsum(1)
            peak = np.maximum(0,np.maximum.accumulate(value,axis=1))
            all_loss[i] += (peak-value).max(1)
    shares,logs,losses = np.asarray(outputs).transpose(1,0,2)
    all_loss /= len(coins)
    assert np.allclose(all_loss[:,0],losses.mean(0)[:len(names)])
    def summary(i):
        return dict(share=shares[:,i].mean(),log_growth=logs[:,i].mean(),
                    log_fall=losses[:,i].mean(), mean_fall=(-np.expm1(-losses[:,i])).mean())
    out = {'hold':summary(-1),'shifts':len(steps)-1}
    for i,name in enumerate(names):
        j = i+len(names)
        out[name] = dict(**summary(i), constant=summary(j), protected=(losses[:,i]<losses[:,j]).mean(),
                         p_fall=np.mean(all_loss[i,1:]<=all_loss[i,0]+1e-12))
    return out

def leverage(h):
    if '--new-margin' not in sys.argv: return {'not_complete':True}
    margin = json.loads((DATA/'margin.json').read_text())
    end = {k:max(v,default='missing') for k,v in margin.items()}
    if list(end.values()).count('2026-12-23')!=2: return {'not_complete':True}
    def series(v):
        s = pd.Series(v,dtype=float); s.index = pd.to_datetime(s.index)
        return s.reindex(D,method='ffill')
    cols = []
    for k in ('long','short'):
        s = series(margin[k]); cols += [np.log(s/s.rolling(250).mean()),np.log(s/s.shift(21)).where(s.rolling(250).mean().notna())]
    oi = series({k:v['sum_open_interest'] for k,v in json.loads((DATA/'metrics.json').read_text())['BTCUSDT'].items()})
    iv = series(json.loads((DATA/'dvol.json').read_text())['BTC'])/100
    cols += [S.iloc[:,-1].where(S.iloc[:,-1].rolling(250).count()>=250),np.log(oi/oi.rolling(250).mean()),
             np.log(iv/(h.sigma*np.sqrt(12))).where(iv.rolling(250).mean().notna())]
    reg = pd.concat(cols,axis=1).shift().fillna(0)
    for year in range(2019,2027):
        fit = h[(h.due<pd.Timestamp(year,1,1))&(h.index>='2017-11-07')]; test = h.index.year==year
        h.loc[test,'leverage'] = logistic(reg.loc[fit.index].values,fit.fall.values,reg.loc[h.index[test]].values)
        h.loc[test,'baselev'] = fit.fall.mean()
    h['index'] = expit(logit(h.normal)+(logit(h.leverage)-logit(h.baselev)+2*(logit(h['index'])-logit(h.normal)))/3)
    return {'through':end}

def bitcoin(h):
    out = leverage(h)
    out['detection'] = detection(h.loc['2020':])
    pos = targets(h.loc['2019':]).loc[DT]
    for j,key in [(1,'MSCI'),(2,'TBILL')]:
        out[key] = {}
        for name,w in pos.items():
            def run(x): return returns(x,G[:,0]-1,G[:,j]-1,cash=COST[j])
            out[key][name] = dict(shift_summary(run(shifts(w.values))),share=w.mean(),
                                  constant=measures(run(np.full(T,w.mean()))))
    return out

def blind():
    coins,b,cuts = clean(); test = scored(coins)
    out = dict(A=part_a(),fate=describe(test,b),fair=fair(coins),best=pick(coins),
               cleaning=dict(cuts=cuts,eligible=len(coins),tested=len(test)))
    save(out)
    u = walk(test)
    out['detection'] = detection(u.drop(index='BTC',level=0))
    save(out)
    out['protection'] = protection(u,test)
    out['bitcoin'] = bitcoin(u.loc['BTC'].copy())
    save(out)

    return out

# ----- Post-blind reconciliation. Conventions identified on source review. -----
# The preceding calculation was completed and saved before any source comparison.
# Neither pass imports or executes the first program or loads its estimates.

def aligned_a():
    out = {}
    for key in H.columns[[0,4,5]]:
        q = shifts(H[key].map({'B':0,'M':1,'T':2}).values)
        fee = np.ones_like(q,dtype=float)
        fee[:,0] -= COST[q[:,0]]
        move = np.diff(q,axis=1)!=0
        fee[:,1:] = np.where(move,(1-COST[q[:,1:]])*(1-COST[q[:,:-1]]),1.)
        w = np.column_stack((np.ones(len(q)),(G[np.arange(T),q]*fee).cumprod(1)))
        dd = w/np.maximum.accumulate(w,axis=1)-1
        tail = w[:,21:]/w[:,:-21]-1
        metrics = dict(fall=dd.min(1),depth=dd.mean(1),worst21=np.sort(tail,axis=1)[:,:tail.shape[1]//20].mean(1),end=w[:,-1]*1e5)
        out[key] = {}
        for k,r in metrics.items():
            good = r[1:]>=r[0]-1e-12
            out[key][k] = dict(own=r[0],median=np.median(r[1:]),hits=good.sum(),p=good.mean(),p_plus_one=(1+good.sum())/len(r))
    return out

def basket(coins,shift=False,blind_exit=False):
    # Hold a vector of dollar amounts, one row per scenario. At a reset the
    # fee equals gross traded dollars by asset times that asset's unit cost.
    a = P[['BTC']+FIVE].join(panel(coins)).join(P[['MSCI','TBILL']])
    ok = a.notna()&(a.notna().cumsum()>YEAR)
    q = a.loc[DT[0]:].to_numpy(); allowed = ok.loc[DT].to_numpy()
    r = np.nan_to_num(q[1:]/q[:-1],nan=1.)
    fees = np.r_[np.full(q.shape[1]-2,COST[0]),COST[1:]]
    offsets = np.arange(21,T-20,14) if shift else []
    calls = np.array([JOINT,np.zeros(T,int)]+[np.roll(JOINT,o) for o in offsets])
    amounts = np.zeros((len(calls),len(fees))); wealth = [np.full(len(calls),100000.)]
    first = np.r_[True,DT.month[:-1]!=DT.month[1:]]
    missing = 0
    for t in range(T):
        c = calls[:,t]; rebalance = (c!=calls[:,t-1])|((c==0)&first[t])|(t==0)
        tradable = allowed[t].copy()
        if not blind_exit: tradable &= np.isfinite(q[t+1])
        tradable[[0,-2,-1]]=False
        if np.any(rebalance):
            alloc = np.zeros((3,len(fees))); alloc[1,-2]=alloc[2,-1]=1.
            alloc[0,0]=.5; alloc[0,tradable]=.5/tradable.sum()
            w = alloc[c[rebalance]]; cash = wealth[-1][rebalance,None]
            cost = (abs(cash*w-amounts[rebalance])*fees).sum(1,keepdims=True)
            amounts[rebalance] = (cash-cost)*w
        gone = ~np.isfinite(q[t+int(not blind_exit)])
        # If today's absence rather than tomorrow's is used, proceeds are
        # posted to bills at the last mark. This still assumes full recovery.
        if np.any(gone):
            sale = amounts[:,gone].sum(1); dest = -1 if blind_exit else 0
            missing += int(sale[0]>0)
            amounts[:,gone]=0; amounts[:,dest] += sale*(1-COST[0]-fees[dest])
        amounts *= r[t]
        wealth.append(amounts.sum(1))
    w = np.array(wealth); loss = (w/np.maximum.accumulate(w,axis=0)-1).min(0)
    out = dict(end=w[-1,0],fall=loss[0],always=w[-1,1],always_fall=loss[1],sales=missing)
    if shift: out['p_calls'] = (1+(w[-1,2:]>=w[-1,0]).sum())/(1+len(offsets))
    return out

def aligned_fair(coins,broken):
    keep = scored(coins)
    f = describe(keep,broken)
    initial = D.get_loc(P.loc[FIRST:].index[0]); n=len(keep)
    r = np.log(panel(keep)).diff(21).iloc[initial::21]
    rho = np.nanmean(r.corr(min_periods=12).values[np.triu_indices(n,1)])
    short = [k for k in keep if k in broken and keep[k].index[-1]>=D[-3]]
    f.update(rho=rho,effective=n/(1+(n-1)*rho),missed=short,
             old_delisted=describe(keep,[k for k in broken if k not in short])['failed'],
             basket=basket(coins,True), five=basket({}),
             survivors=basket({k:x for k,x in coins.items() if k not in broken}),
             lagged_exits=basket(coins,blind_exit=True))
    return f

def audit_frame(x,market=False):
    z = np.log(x); delta = z.diff()
    v = (21*delta.pow(2).ewm(halflife=30,min_periods=60).mean()).pow(.5)
    def std(days): return delta.rolling(days,min_periods=days//2).std()+1e-9
    logv = np.log(v+1e-9)
    f = pd.DataFrame({'x0':np.log(std(21)/std(252)).clip(-5,5),
                      'x1':np.log(std(63)/std(504)).clip(-5,5),
                      'x2':logv-logv.expanding(120).mean(),'sigma':v})
    if market:
        f['due'] = x.index.to_series().shift(-21)
        floor = z[::-1].rolling(21).min()[::-1].shift(-1)
        mask = v.gt(.0001)&floor.notna()
    else:
        f['due'] = x.index+pd.Timedelta(days=30)
        floor = z[::-1].rolling('30D',closed='left').min()[::-1]
        mask = v.notna()&(f.due<=D[-1])&floor.notna()
        f['volatility'] = v.expanding(60).median()/v
        f['average'] = (x>x.rolling(200).mean()).astype(float)
        h = z.rolling(22,min_periods=1).max(); peak=z.iloc[0]; on=True; states=[]
        for p,a,b in zip(z,h,v):
            if on:
                peak=max(p,peak); on=not(p<=peak-1.5*b)
            elif p==a: peak=p; on=True
            states.append(float(on))
        f['stop']=states
    f['fall']=(floor-z<=-1.5*v).astype(float).where(mask)
    f['f20']=(floor-z<=np.log(.8)).astype(float).where(mask)
    return f

def ridge_audit(a,y,test,minimum=0):
    from scipy.optimize import minimize
    use = np.isfinite(a).sum(0)>=minimum
    centre = np.nanmean(a[:,use],0); scale = np.nanstd(a[:,use],0)+1e-9
    def design(m):
        z = (m[:,use]-centre)/scale
        if minimum: z = np.nan_to_num(z.clip(-4,4))
        return np.column_stack((np.ones(len(z)),z))
    x = design(a); penalty = np.r_[0,np.full(x.shape[1]-1,.03)]
    def fn(b):
        eta = x@b
        return np.mean(np.logaddexp(0,eta)-y*eta)+.5*np.dot(b*b,penalty), x.T@(expit(eta)-y)/len(x)+penalty*b
    fit = minimize(fn,np.zeros(x.shape[1]),method='L-BFGS-B',jac=True)
    assert fit.success
    return expit(design(test)@fit.x)

def bands(target):
    level = min(1.,target.iloc[0]) if np.isfinite(target.iloc[0]) else 1.; path = []
    for t in np.minimum(1,target):
        if abs(level-t)>=.2-1e-9: level=t
        path.append(level)
    return np.array(path)

def area(y,s):
    n = y.sum(); ranks = rankdata(s)
    return (np.dot(y,ranks)-n*(n+1)/2)/(n*(len(y)-n))

def audit_alarms(coins):
    frames = {k:audit_frame(x) for k,x in coins.items()}
    btc = audit_frame(P.BTC)
    training = pd.concat([markets(True)]+[f.iloc[YEAR:].dropna(subset=SWING+['fall']).iloc[::5] for f in frames.values()])
    # The market target includes Bitcoin and all coins with 60 sessions,
    # even when the price-only model is not yet eligible for them.
    means = pd.concat([btc.fall]+[f.fall for f in frames.values()],axis=1).mean(axis=1)
    risk = S.iloc[:,:6].to_numpy()
    a = pd.DataFrame(index=D,columns=['market','usual','normal'],dtype=float)
    keep = scored(coins)
    u = pd.concat({k:frames[k] for k in keep}|{'BTC':btc},names=['asset','time'])
    dates = u.index.get_level_values(1)
    for year in range(2014,2027):
        jan = pd.Timestamp(year,1,1)
        subset = training[training.due<jan]; predict = dates.year==year
        y = subset.fall.values
        u.loc[predict,'swing'] = ridge_audit(subset[SWING].values,y,u.loc[predict,SWING].values)
        fit = (D+pd.Timedelta(days=30)<jan)&means.notna(); test = D.year==year
        a.loc[test,'normal'] = y.mean(); a.loc[test,'usual'] = means[fit].mean()
        a.loc[test,'market'] = ridge_audit(risk[fit],means[fit].values,risk[test],500)
    u = u.join(a,on='time')
    paths=[]; ref=[]
    for k,x in keep.items():
        f = u.loc[k].copy()
        f.loc[f.index[:YEAR],'swing'] = np.nan
        p = pd.DataFrame({'swing':bands(f.normal/f.swing), 'market':bands(f.usual/f.market),
                          'volatility':bands(f.volatility), 'average':f.average, 'stop':f.stop},index=x.index)
        z=f.iloc[YEAR:].loc[FIRST:]; ix=z.index[:-1]
        ref.append(z)
        paths.append((p.shift().loc[ix].values.T,x.loc[z.index].pct_change().values[1:],R.TBILL.loc[ix].values,ix[0]==P.loc[FIRST:].index[0]))
    sample=pd.concat(ref).dropna(subset=['fall']); y=sample.fall.values
    det=dict(n=len(y),frequency=y.mean(),events=y.sum(),percent=sample.f20.mean())
    for key in ('swing','market','sigma','sigma20'):
        s=sample['sigma' if key=='sigma20' else key].values
        label=sample.f20.values if key=='sigma20' else y
        det[key]=dict(auc=area(label,s),binned=area(label,pd.qcut(s,2000,labels=False,duplicates='drop')))
    return det,audit_positions(paths,p.columns),u.loc['BTC']

def audit_positions(paths,names):
    L = np.array([len(r) for _,r,_,_ in paths]); m=len(names)
    offsets = np.r_[0,np.arange(28,int(np.median(L[L>252]))-28,7)]
    loss = np.zeros((m,len(offsets))); growth = np.zeros_like(loss)
    totals=[];wrapped=0
    for w,r,b,initial in paths:
        n=len(r); idx=(np.arange(n)-offsets[:,None])%n
        wrapped += (np.minimum(offsets[1:]%n,n-offsets[1:]%n)<28).sum()
        const = w.mean(1); first = 0 if initial else 1
        def stats(z,cost,prev):
            g=np.log1p(b+(r-b)*z)-cost*np.abs(np.diff(z,axis=1,prepend=prev))
            v=g.cumsum(axis=1); peak=np.maximum(0,np.maximum.accumulate(v,axis=1))
            return np.min(v-peak,axis=1),v[:,-1]
        for i,row in enumerate(w):
            z=row[idx]; dd,g=stats(z,.0022,z[:,:1] if initial else 1.)
            loss[i]+=dd; growth[i]+=g
        dc,gc=stats(const[:,None]*np.ones(n),.0002, const[:,None] if initial else 1.)
        # Matched constant with zero turnover once held; quantify artificial
        # cash charge inherited from a pre-listing weight of 100% in coins.
        totals.append((const,dc,gc,gc+first*.0002*(1-const)))
    loss/=len(L);growth/=len(L); shares,fc,gc,g0=np.mean(totals,axis=0)
    out=dict(shifts=len(offsets)-1,too_close=wrapped.tolist(),comparisons=len(L)*(len(offsets)-1))
    for i,name in enumerate(names):
        out[name]=dict(share=shares[i],fall=np.expm1(loss[i,0]),growth=growth[i,0],
                       p_fall=np.mean(loss[i]>=loss[i,0]-1e-12),constant_fall=np.expm1(fc[i]),
                       constant_growth=gc[i],constant_growth_no_charge=g0[i])
    return out

def calendar_checks(coins,broken):
    raw=json.loads((DATA/'coins.json').read_text()); keep=scored(coins)
    failures=[k for k in keep if k in broken]
    breaks=[k for k in keep if raw[k.split('_')[0]+'USDT']['status']=='BREAK']
    missing={}
    for k,x in keep.items():
        obs=raw[k.split('_')[0]+'USDT']['days']; absent=x.index.difference(pd.to_datetime(obs))
        if len(absent): missing[k]=len(absent)
    # Count phantom sessions in the international-market backtest and
    # observations actually changed by truncating log returns at +/-0.30.
    gaps={}; clipped=0
    for file in sorted(Path('../../round9/data').glob('*.json')):
        q=json.loads(file.read_text())['chart']['result'][0]; v=q['indicators']
        d=pd.to_datetime(q['timestamp'],unit='s',utc=True).tz_convert(q['meta']['exchangeTimezoneName']).tz_localize(None).normalize()
        x=pd.Series(v['adjclose'][0]['adjclose'] if 'adjclose' in v else v['quote'][0]['close'],index=d)
        x=x[x>0].groupby(level=0).last(); clipped+=int((np.log(x).diff().abs()>.3).sum())
        active=x.reindex(D,method='ffill',limit=15).notna().values
        ok=(D[:-1]>='2014-01-02')&active[:-1]&active[1:]&(D[:-1]>=x.index[YEAR])
        lost=(~ok[ok.argmax():]).sum()
        if lost: gaps[file.stem]=int(lost)
    return dict(raw_break_segments=len(breaks),ended_segments=len(failures),
                stale_days=missing,missing_market_days=gaps,clipped_changes=clipped)

def main():
    first=blind()
    coins,broken,_=clean(True)
    matched = dict(A=aligned_a(),fair=aligned_fair(coins,broken),checks=calendar_checks(coins,broken))
    matched['fair']['without_wrapper']=basket({k:v for k,v in coins.items() if k!='WNXM'})
    matched['fair']['momentum_all']=pick(coins)
    matched['fair']['momentum_surviving']=pick({k:v for k,v in coins.items() if k not in broken})
    matched['detection'],matched['protection'],btc=audit_alarms(coins)
    save(dict(blind=first,reconciled=matched))

if __name__=='__main__': main()
