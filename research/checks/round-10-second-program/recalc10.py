"""Independent round 10 check. Run python3.14 -B recalc10.py; no project imports."""
from pathlib import Path
import json, os
os.environ['VECLIB_MAXIMUM_THREADS']='1'
import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
OUT=HERE/'recalc10.json'
def save(obj):
    OUT.write_text(json.dumps(obj,indent=2,allow_nan=False,default=lambda v:v.tolist())+'\n')

def read(name):
    return pd.read_csv(HERE/(name+'10.csv'),index_col=0,parse_dates=name!='class_values')
prices=read('prices'); d=prices.index; n=len(d); px=prices.to_numpy()
fees=np.array([.002,.0005,.0002]+[.002]*5)
f=read('forecasts'); stress=read('stress_inputs'); c=read('chances'); alt=read('coin_chances')
assert all(x.index.equals(d) for x in (f,stress,c,alt))
coinix=np.array([0,3,4,5,6,7]); coins=prices.columns[coinix]
assert list(alt.columns[::63])==[a.lower()+'_net0_c0' for a in coins[1:]]
values=read('class_values').to_numpy()[np.asarray(d.year>=2020,dtype=int)]
rhythm=np.sum(c.to_numpy()[:,:7]*values,axis=1)
chances=np.concatenate([c.to_numpy()[:,7:][:,None,:],alt.to_numpy().reshape(n,5,63)],axis=1)
z=np.einsum('tcrk,tk->tcr',chances.reshape(n,6,9,7),values)
valid=np.isfinite(z[:,:,0]); assert (valid[:,1:]==(prices.iloc[:,3:].notna().cumsum().values>252)).all()
r0=d.get_loc('2020-01-02'); e0=d.get_loc('2016-01-04'); end=n-1

def calls(b,m,g=.5):
    # Last non-neutral recommendation persists even under a temporary move into bills.
    decisive=(np.abs(b-m)>=g*abs(m))&(b!=m)
    last=np.maximum.accumulate(np.where(decisive,np.arange(len(b)),-1))
    return np.where((b<0)&(m<0),2,(last>=0)&(m[last]>b[last])).astype(int)

own_vol=np.sqrt(21*np.log(prices).diff().pow(2).ewm(halflife=30,min_periods=60).mean()).values

def signals(run=None,g=.5):
    ns=z.mean(2) if run is None else z[:,:,run]
    def leader(s,col=0):
        b=np.expm1(f.drift.values+own_vol[:,col]*(s+rhythm)*.5)
        return calls(b,f.shares_forecast.values,g)
    s=calls(f.stress_btc_forecast.values,f.stress_shares_forecast.values,g)
    l=leader(ns[:,0]); v=leader(np.nanmean(ns,1))
    q={'lead':l,'stress':s,'either':np.where(l,l,s),'bills_under_lead':np.where(l,l,2*(s!=0)),
       'vote':v,'vote_either':np.where(v,v,s),'bills':np.where(s,2,l)}
    for i,name in enumerate(coins[1:],1):
        h=leader(ns[:,i],coinix[i]); q[name+'_lead']=np.where(h,h,coinix[i]); q[name]=np.where(h,h,np.where(s,s,coinix[i]))
    return q,(ns+rhythm[:,None])*.5

def growth(x,a,b,cost=1):
    # log wealth increments on intervals [i,i+1), cost debited at left endpoint.
    i=np.arange(a,b); old=np.r_[-1,x[:-1]]
    charge=(np.log1p(-fees[x]*cost)+np.where(old<0,0,np.log1p(-fees[old]*cost)))*(x!=old)
    return np.log(px[i+1,x]/px[i,x])+charge

def draw(inc):
    y=np.r_[0,np.cumsum(inc)]; return -np.expm1(np.min(y-np.maximum.accumulate(y)))

def usd(inc): return 1e5*np.exp(np.sum(inc))

def shifted(q,r):
    # Each entry k is the dot product of roll(q,k) with r.
    return np.fft.irfft(np.conjugate(np.fft.rfft(q))*np.fft.rfft(r),n=len(q))

def rolls(x,a,b):
    prev=np.roll(x,1); paid=(np.log1p(-fees[x])+np.log1p(-fees[prev]))*(x!=prev)
    lp=paid.sum()+np.log1p(-fees[x])-paid
    result=lp[(-np.arange(len(x)))%len(x)]
    for j in np.unique(x): result+=shifted(x==j,np.diff(np.log(px[a:b+1,j])))
    assert np.isclose(result[0],growth(x,a,b).sum())
    return result

def null(rs):
    other=rs[21:len(rs)-20]
    return {'observed':rs[0],'mean':other.mean(),'p':(1+np.sum(other>=rs[0]-1e-11))/(1+len(other))}

def chimps(x,a,b,seed=102024):
    rng=np.random.default_rng(seed); k=10000; prob=np.mean(x[:-1]!=x[1:]); lr=np.diff(np.log(px[a:b+1,:3]),axis=0)
    cur=rng.integers(3,size=k); out=np.log1p(-fees[cur])+lr[0,cur]
    for line in lr[1:]:
        ix=np.flatnonzero(rng.random(k)<prob); new=(cur[ix]+rng.integers(1,3,len(ix)))%3
        out[ix]+=np.log1p(-fees[cur[ix]])+np.log1p(-fees[new]); cur[ix]=new; out+=line[cur]
    real=growth(x,a,b).sum()
    return dict(bits=(real-out.mean())/np.log(2),p=(1+np.sum(out>=real))/(k+1),
                mean_log_se=out.std()/np.sqrt(k),median=1e5*np.exp(np.median(out)),mean=1e5*np.exp(out).mean())

def scores(x,a,b):
    horizon=d+pd.Timedelta(days=30); month=d.searchsorted(horizon,side='right')-1; ok=horizon<=d[b]
    delta=np.log(px[:,0]/px[:,1]); diff=delta[month[ok]]-delta[ok]
    cat=np.digitize(diff,np.log1p(np.arange(-3,4)/10))
    train=(d[ok].year>=2012)&(horizon[ok]<=d[r0-1]); cnt=np.bincount(cat[train],minlength=8)
    w=-np.log2(cnt[cat]/train.sum()); up=diff[a:]>0; ind=x[:len(up)]==0
    def ts(weight):
        t=weight*up; u=weight*~up
        return null(shifted(ind,t/t.sum()-u/u.sum()))
    res={'weighted':ts(w[a:]),'plain':ts(np.ones(len(up))),'weighted_hits':np.average(ind==up,weights=w[a:])}
    for h,cut in [(7,.2),(7,.3),(30,.2),(30,.3),(30,.4)]:
        stop=d.searchsorted(d[a:b]+pd.Timedelta(days=h),side='right')
        event=np.array([np.min(px[i+1:j,0])<=px[i,0]*(1-cut) for i,j in enumerate(stop,a) if d[i]+pd.Timedelta(days=h)<=d[b]])
        ind=x[:len(event)]==0; ix=np.where(event)[0]; hit=(~ind[:len(event)])[event].mean() if len(ix) else None
        fa=(~ind[:len(event)])[~event].mean()
        v={'days':len(ix),'episodes':int(np.sum(np.diff(ix)>max(5,h*5//7))+bool(len(ix))),
           'out':hit,'false':fa,'dates':[str(dt.date()) for dt in d[ix+a]]}
        if hit is not None:
            v.update(null(shifted(~ind,event/event.sum()-(~event)/(~event).sum())))
            H,F=hit,fa; v['sedi']=None
        if hit is not None and 0<hit<1 and 0<fa<1:
            v['sedi']=(np.log(F/H)-np.log((1-F)/(1-H)))/np.log(F*H*(1-F)*(1-H))
        res[f'{h}d_{cut:.0%}']=v
    return res

def subset(sig,a,b,lag=0,step=1,phase=0):
    t=np.arange(a,b)-1-lag; return sig[t-((np.arange(b-a)-phase)%step)]

def performance(sig,a,b,full=False):
    x=subset(sig,a,b); inc=growth(x,a,b); shifts=null(rolls(x,a,b)/np.log(2))
    r=dict(usd=usd(inc),days=len(x),switches=np.sum(np.diff(x)!=0),fall=draw(inc),
           held_days=np.bincount(x,minlength=3),shifts=shifts,shift_bits=shifts['observed']-shifts['mean'],
           delay=[usd(growth(subset(sig,a,b,i),a,b)) for i in range(6)])
    r['delay_mean']=np.mean(r['delay'])
    if full:
        r.update(hold_bits=np.log2(r['usd']/usd(growth(np.zeros(b-a,int),a,b))),chimps=chimps(x,a,b),timing=scores(x,a,b),
          costs={str(k):usd(growth(x,a,b,k)) for k in [0,.5,1,1.5,2,2.5,3,4,5]},
          frequency={str(k):[usd(growth(subset(sig,a,b,step=k,phase=j),a,b)) for j in range(k)] for k in (1,2,3,5,10,21)},
          years={},starts={})
        dt=d[a:b]
        for year in np.unique(dt.year):
            idx=np.where(d[a+1:b+1].year==year)[0]; r['years'][str(year)]={'usd':usd(growth(x[idx],idx[0]+a,idx[-1]+1+a)),'factor':np.exp(inc[idx].sum())}
        for j in np.flatnonzero(np.r_[True,np.diff(dt.month)!=0]):
            r['starts'][str(dt[j].date())]=usd(growth(x[j:],a+j,b))
    return r

def diversify(sig,ns,a,b,kind,delay=0):
    prev=np.zeros(8); last=-1; inc=[]; changes=0; turnover=0; best=0; held=np.zeros(8,int)
    for i in range(a,b):
        call=sig[i-1-delay]; target=prev.copy(); scores=ns[i-1-delay]
        if call:
            target=np.eye(8)[call]
        elif kind=='basket':
            if last!=call or d[i].month!=d[i-1].month:
                live=valid[i-1,1:]; target=np.zeros(8); target[0]=.5 if live.any() else 1
                if live.any(): target[3:]=live*.5/live.sum()
        else:
            winner=np.nanargmax(np.where(valid[i-1],scores,np.nan))
            if (last!=call or scores[winner]-scores[best] >= .5*abs(scores[best])): best=winner
            target=np.eye(8)[coinix[best]]
        change=abs(target-prev); changes+=int(change.sum()>1e-9); turnover+=change.sum()
        held+=(target>0); final=target*np.nan_to_num(px[i+1]/px[i],nan=1.0)
        inc.append(np.log(final.sum())+np.log1p(-change@fees)); prev=final/final.sum(); last=call
    return dict(usd=usd(inc),fall=draw(inc),purchases_including_initial=changes,turnover=turnover,held=held)

def btc(a,b,extended):
    q,ns=signals(); names=['lead','stress','either','bills']; out={}
    for k in names:
        out[k]=performance(q[k],a,b,True)
    out['bills_under_lead']=performance(q['bills_under_lead'],a,b)
    for j in range(3): out['hold_'+prices.columns[j]]=performance(np.full(n,j),a,b)
    baseline=rolls(subset(q['lead'],a,b),a,b)
    for k in names[1:]: out[k]['gain_shift']=null((rolls(subset(q[k],a,b),a,b)-baseline)/np.log(2))
    out['lead_grid']={}
    for g in (0,.1,.2,.25,.3,.4,.5,.6,.7,.75,.8,.9,1,1.5,2):
        h,_=signals(g=g); out['lead_grid'][str(g)]={k:usd(growth(subset(h[k],a,b),a,b)) for k in names}
    if extended:
        names+=['vote','vote_either']
        for k in names[-2:]: out[k]=performance(q[k],a,b,True)
        for k in ['basket','best']: out[k]=diversify(q['either'],ns,a,b,k)
        for j,k in enumerate(coins[1:],1):
            t=max(a,np.where(valid[:,j])[0][0]+1); out[k]=performance(q[k],t,b)
            out[k].update(start=str(d[t].date()),hold=usd(growth(np.full(b-t,coinix[j]),t,b)),lead=performance(q[k+'_lead'],t,b))
    out['runs']=[]
    for r in range(9):
        h,s=signals(r); row={}
        for k in names:
            row[k]=[usd(growth(subset(h[k],a,b,j),a,b)) for j in range(6)]
        if extended:
            for k in ['basket','best']: row[k]=diversify(h['either'],s,a,b,k)['usd']
            for j,k in enumerate(coins[1:],1):
                t=max(a,np.where(valid[:,j])[0][0]+1); row[k]=usd(growth(subset(h[k],t,b),t,b))
        out['runs'].append(row)
    out['wins']={k:sum(int(np.mean(r[k])>np.mean(r['lead'])) for r in out['runs']) for k in names}
    return out


def panel(utc=False):
    # Use the market's local trading date. Map features to US dates only after forming own-day labels.
    market={}; training=[]
    for path in sorted((HERE/'../../round9/data').glob('*.json')):
        y=json.loads(path.read_bytes())['chart']['result'][0]; meta=y['meta']; data=y['indicators']
        dt=pd.to_datetime(y['timestamp'],utc=True,unit='s').tz_convert('UTC' if utc else meta['exchangeTimezoneName']).tz_localize(None).normalize()
        p=pd.Series(data.get('adjclose',data['quote'])[0].get('adjclose',data['quote'][0]['close']),index=dt)
        p=p[(p>0)&(p.index<=d[-1])]; p=p[~p.index.duplicated(keep='last')].sort_index()
        u=np.log(p).diff().clip(-.30,.30); lp=u.fillna(0).cumsum(); mu=21*u.expanding(min_periods=504).mean()
        vol=np.sqrt(21*u.pow(2).ewm(halflife=30,min_periods=60,adjust=True).mean())
        label=((lp.shift(-21)-lp-mu)/(vol+1e-9)).clip(-3,3)
        # Seven normalised momenta, four volatility ratios, three distances from the running high.
        features=[lp.diff(k)/vol*np.sqrt(21/k) for k in (1,3,5,10,21,63,252)]
        features.extend(u.rolling(k).std()*np.sqrt(21)/vol for k in (5,21,63,252))
        features.extend((lp-lp.rolling(k).max())/vol for k in (21,63,252))
        X=pd.concat(features,axis=1).clip(-8,8); X.columns=[f'x{j}' for j in range(14)]
        table=X.assign(lp=lp,mu=mu,vol=vol,z=label,known=p.index.to_series().shift(-21))
        training.append(table[table.vol>1e-4].dropna().iloc[::5]); aligned=table.reindex(d,method='ffill',limit=7 if utc else None)
        aligned['traded']=d.isin(p.index); market[path.stem]=aligned
    assert len(market)==98
    return market,pd.concat(training,ignore_index=True)

def neural(train,pan,start):
    import torch
    from torch import nn
    torch.set_num_threads(1); torch.use_deterministic_algorithms(True); torch.manual_seed(1010)
    x=train.iloc[:,:14].values.astype('f'); labels=train.z.values
    target=np.digitize(labels,[-2,-1,-.3,.3,1,2]); known=train.known.dt.year.values
    test=np.stack([m.iloc[:,:14].values for m in pan.values()],axis=1).astype('f')
    output=np.zeros((3,n,len(pan)))
    for year in range(2014,2027):
        take=known<year; trainx=x[take]; y=target[take]; ix=np.where((d.year==year)&(np.arange(n)>=start))[0]
        centres=np.bincount(y,weights=labels[take])/np.bincount(y)
        avg=trainx.mean(0); scale=trainx.std(0); X=torch.tensor((trainx-avg)/scale); Y=torch.tensor(y)
        T=torch.tensor(np.nan_to_num((test[ix]-avg)/scale)); ce=nn.CrossEntropyLoss()
        for trial in range(15):
            model=nn.Sequential(nn.Linear(14,24),nn.Tanh(),nn.Linear(24,7)); opt=torch.optim.AdamW(model.parameters(),lr=.009)
            for _ in range(70):
                j=torch.randint(len(y),(1024,)); loss=ce(model(X[j]),Y[j]); opt.zero_grad(); loss.backward(); opt.step()
            with torch.no_grad(): output[trial//5,ix]+=model(T).softmax(-1).numpy()@centres/5
    return output

def ridge(pan,start,us=False):
    X=stress.to_numpy(); z=np.column_stack([m.z for m in pan.values()]); known=np.column_stack([m.known for m in pan.values()])
    if us:
        lp,mu,vol=[np.column_stack([m[k] for m in pan.values()]) for k in ('lp','mu','vol')]
        z[:-21]=np.clip((lp[21:]-lp[:-21]-mu[:-21])/(vol[:-21]+1e-9),-3,3); z[-21:]=np.nan
        known[:-21]=d.values[21:,None]
    out=np.zeros(n); t0=d.get_loc('2012-01-03')
    for i in range(start,n,21):
        ever=np.isfinite(z); keep=(known<=d[i].to_datetime64())&ever
        # All outcomes in each cross-sectional target must have matured by the refit.
        validrows=(np.arange(n)>=t0)&(keep.any(1) if us else keep.all(1))
        y=np.where(keep,z,0).sum(1)[validrows]/keep.sum(1)[validrows]; x=X[validrows]
        use=np.isfinite(x).sum(0)>=500; x=x[:,use]; centre=np.nanmean(x,0); scale=np.nanstd(x,0)+1e-9
        def norm(mat): return np.nan_to_num((mat-centre)/scale).clip(-4,4)
        normal=norm(x)
        co=np.linalg.solve(normal.T@normal+np.eye(sum(use))*len(y)*.3,normal.T@y)
        out[i:i+21]=norm(X[i:i+21,use])@co
    return out

def market_positions(pan,start,pred):
    bill=prices.TBILL.pct_change(21).values; allx=[]
    for j,m in enumerate(pan.values()):
        u=np.expm1(m.mu.values+m.vol.values*pred[:,j])-bill
        hit=np.where((abs(u)>=.5*abs(bill))&(u!=0)&np.isfinite(u),np.arange(n),0)
        ix=np.maximum.accumulate(hit[start:end-1]); allx.append((ix==0)|(u[ix]>0))
    return np.column_stack(allx)

def market_results(pan,start,pos,live=None,details=True):
    offset=start+1; bill=np.diff(np.log(px[offset:,2])); m=len(bill); M=len(pan); replay=live is not None
    if live is None: live=np.ones_like(pos,dtype=bool)
    if live.sum(0).min()<756: raise ValueError('less than three years')
    changes=[]; hold=[]; strat=[]; rows={}; allbits=[]; stale=0; group={}
    for j,(name,frame) in enumerate(pan.items()):
        x=pos[:,j]; ok=live[:,j]; ret=np.nan_to_num(np.diff(frame.lp.to_numpy()[offset:])); fee=np.log1p(-.001) if replay else 2*np.log1p(-.0005)
        turn=x!=np.roll(x,1); switches=turn.copy(); switches[0]=False
        stale+=sum(switches&~frame.traded.values[offset:-1]); changes.append(sum(switches))
        inc=np.where(ok,np.where(x,ret,bill)+fee*switches,0); buy=np.where(ok,ret,0)
        if not replay: inc[0]+=fee/2; buy[0]+=fee/2
        # A non-wrapping fee is charged only on live rows after the first.
        excess=shifted(x,(ret-bill)*ok)-((ret-bill)*ok).sum()+fee*shifted(turn,ok&(np.arange(m)>0))
        assert np.isclose(excess[0],(inc-buy).sum()); bits=excess/np.log(2); allbits.append(bits)
        hold.append(draw(buy)); strat.append(draw(inc)); rows[name]=[bits[0],hold[-1],strat[-1],x[ok].mean(),changes[-1]]
        kind='currencies' if name.endswith('3DX') or name.startswith('DX-Y') else ('raw materials' if name.endswith('3DF') else ('share indices' if name.startswith(('5E','0000','3990')) else 'funds'))
        group.setdefault(kind,[]).append(bits[0])
    values=np.array(allbits); delta=values[:,0]; average=values.mean(0); fall=np.array(strat)-hold; shifts=null(average)
    sampled=average[21:m-20:3]; samplep=(1+sum(sampled>=average[0]-1e-11))/(1+len(sampled))
    summary=dict(n=M,median=np.median(delta),wins=sum(delta>0),fraction=np.mean(delta>0),
        median_fall_held=np.median(hold),median_fall=np.median(strat),smaller_fall=sum(fall < -1e-12),
        fall_change=np.median(fall),mean_fall_change=np.mean(fall),out_share=1-pos[live].mean(),mean_changes=np.mean(changes),
        shifts=shifts,mean_against_itself=average[0]-shifts['mean'],p_stride3=samplep,gain_stride3=average[0]-sampled.mean(),
        stale_switches=stale,groups={k:np.median(w) for k,w in group.items()})
    if details: summary['by_market']=rows
    return summary

def centres_test(train):
    labels=train.z.values; bins=np.digitize(labels,[-2,-1,-.3,.3,1,2]); years=train.known.dt.year.values
    centres={}
    for y in range(2015,2021):
        idx=years<y; centres[str(y)]=np.bincount(bins[idx],weights=labels[idx])/np.bincount(bins[idx])
    chosen=np.stack([centres[str(max(2015,min(2020,y)))] for y in d.year]); prob=.5*(chances[:,0].reshape(n,9,7).mean(1)+c.to_numpy()[:,:7])
    corrected=np.einsum('tc,tc->t',prob,chosen); b=np.expm1(f.drift.values+f.swing.values*corrected)
    lead=calls(b,f.shares_forecast.values); old=signals()[0]; either=np.where(lead,lead,old['stress'])
    out={'means':centres,'max_difference_from_supplied':max(np.max(abs(centres[str(y)]-values[d.year==y][0])) for y in [2019,2020])}
    for key,sig in [('lead',lead),('either',either)]:
        r=performance(sig,e0,r0-1); r['changed_days']=[sum(subset(sig,e0,r0-1,i)!=subset(old[key],e0,r0-1,i)) for i in range(6)]; out[key]=r
    return out

def calculate_markets(report):
    start=d.get_loc('2014-01-02')-1; pan,train=panel(); net=neural(train,pan,start+1)
    def stress_calls(data,us):
        return market_positions(data,start,np.broadcast_to(ridge(data,start+1,us)[:,None],(n,len(data))))
    # Keep the last actual position until the exchange has a new quote. Mark to the last price in between.
    trading=np.column_stack([frame.traded.values[start+1:-1] for frame in pan.values()])
    previous=np.maximum.accumulate(np.where(trading,np.arange(len(trading))[:,None],-1),axis=0)
    def executed(x): return np.where(previous<0,True,np.take_along_axis(x,previous,axis=0))
    s=stress_calls(pan,False); C={'stress':market_results(pan,start,executed(s))}; report['C_markets']=C
    net[:,start]=np.nan
    for i,h in enumerate([*net,net.mean(0)]):
        suffix=str(i) if i<3 else ''; x=market_positions(pan,start,h)
        C['net'+suffix]=market_results(pan,start,executed(x)); C['either'+suffix]=market_results(pan,start,executed(x&s))
    # Post-comparison reconstruction of first program conventions. No trained weights imported.
    raw,T=panel(utc=True); report['class_test']=centres_test(T); u=stress_calls(raw,True)
    live=np.stack([np.isfinite(frame.lp.values[start+1:-1])&np.isfinite(frame.lp.values[start+2:])&np.isfinite(frame.mu.values[start+1:-1])&np.isfinite(frame.lp.values[start:-2]) for frame in raw.values()],axis=1); live[0]=False
    report['C_US_replay']={'stress':market_results(raw,start,u,live)}
    report['C_US_replay']['native_horizon_only']=market_results(raw,start,stress_calls(raw,False),live,False)
    # Diagnostic only, after the independent calculations: re-score saved boolean positions,
    # never use them to train or reproduce the stress forecasts or network.
    recorded=HERE/'../general10.pkl'
    if recorded.is_file():
        blocks=[np.frombuffer(buf,bool).reshape(live.shape) for _,buf in buffers(recorded) if len(buf)==live.size]
        if len(blocks)==4:
            report['recorded_positions_check']={k:market_results(raw,start,x,blocks[-1],False) for k,x in zip(['net','stress','either'],blocks)}
            report['recorded_positions_check'].update(unequal_stress=int(sum((u!=blocks[1]).ravel())),unequal_live=np.sum(live!=blocks[-1]))
    report['C_US_replay']['missing']=int((~live).sum()); report['C_US_replay']['usd_calendar']=len(live)
    for k in ('stress','net','either'): print(k,C[k]['median'],C[k]['wins'],C[k]['shifts']['p'],flush=True)

# Additional audit after the first independent save: match conventions for the ancillary tables.
def matched_chimps(x,a,b,rng,early=False):
    p=max(1,np.count_nonzero(np.diff(x)))/len(x); sample=np.empty(10000)
    fee=np.log1p(-fees[:3]); returns=np.log(px[a:b+1,:3]/px[a,:3]); actual=growth(x,a,b).sum()
    for i in range(len(sample)):
        cuts=np.flatnonzero(rng.random(len(x))<p)
        if not len(cuts) or cuts[0]: cuts=np.insert(cuts,0,0)
        init=rng.integers(3); jumps=rng.integers(1,3,len(cuts)-int(early))
        states=(init+np.r_[0,np.cumsum(jumps[int(not early):])])%3
        hi=np.r_[cuts[1:],len(x)]; sample[i]=(returns[hi,states]-returns[cuts,states]+2*fee[states]).sum()-fee[states[-1]]
    return {'bits_median':(actual-np.median(sample))/np.log(2),'beats':np.mean(sample<actual),'p':(1+np.sum(sample>=actual))/10001}

def settings():
    ret={}
    for lead in (0,.25,.5,1,2):
        for step in (1,5,21):
            at=np.arange(r0-1,end-1,step); z0=z[:,0,:].mean(1)
            b=np.expm1(f.drift.values+own_vol[:,0]*(z0+rhythm)*.5)
            l=calls(b[at],f.shares_forecast.values[at],lead); s=calls(f.stress_btc_forecast.values[at],f.stress_shares_forecast.values[at],lead)
            ret[f'{lead:.0%} every {step}']=usd(growth(np.repeat(np.where(l,l,s),step)[:end-r0],r0,end))
    return ret

def extra_btc(report):
    q,s=signals(); part=report['AB']; a=r0; b=end; early=report['C_btc']; rng=np.random.default_rng(77)
    for k in ('lead','stress','either'):
        early[k]['matched']=matched_chimps(subset(q[k],e0,a-1),e0,a-1,rng,True)
    historical_controls(early,rng)
    H=part['hold_BTC']['usd']; future=d.searchsorted(d+pd.Timedelta(days=30),side='right')-1
    ideal=px[future,:2]/px[:,:2]-1; oracle=usd(growth(calls(*ideal[a:b].T),a,b))
    names=('either','bills','vote','vote_either'); gains={}
    for i,k in enumerate(names):
        row=part[k]; x=subset(q[k],a,b); row['matched']=matched_chimps(x,a,b,np.random.default_rng(1050+i))
        row['perfect']=np.log(row['usd']/H)/np.log(oracle/H); row['bits_per_year']=row['shift_bits']*252/(b-a)
        ref={'vote_either':'either'}.get(k,'lead'); row['vs_ensemble']=sum(np.mean(r[k])>part[ref]['delay_mean'] for r in part['runs'])
        row['paired']=sum(np.mean(r[k])>np.mean(r[ref]) for r in part['runs'])
    for ref in ('lead','stress'):
        x=subset(q['either'],a,b); y=subset(q[ref],a,b); gains[ref]=null((rolls(x,a,b)-rolls(y,a,b))/np.log(2)); gains[ref]['days']=np.sum(x!=y)
    # Only for the joint Holm correction: 17 pre-existing p-values per family are not in the forecast files.
    source=HERE/'../../round9/eval9.json'
    if source.is_file():
        prior=json.loads(source.read_text())['value']
        for measure,fetch in [('itself',lambda v:v['shifts']['p']),('score',lambda v:v['timing']['weighted']['p']),('chimp',lambda v:v['matched']['p'])]:
            family=[v['p_'+measure] for v in prior.values() if 'holm_itself' in v or 'holm_chimp' in v]
            family.extend(fetch(part[k]) for k in names)
            for k in names:
                observed=fetch(part[k]); part[k]['holm_'+measure]=min(1,max(p*(len(family)-j) for j,p in enumerate(sorted(family)) if p<=observed))
    l=subset(q['lead'],a,b); t=subset(q['stress'],a,b); x=subset(q['either'],a,b)
    joint=np.bincount((l!=0)+2*(t!=0),minlength=4)/(b-a); path=1e5*np.exp(np.r_[0,growth(x,a,b).cumsum()]); trades=np.flatnonzero(np.r_[True,np.diff(x)!=0])
    ledger=[dict(day=str(d[a+i].date()),asset='BMT'[x[i]],bitcoin=round(px[a+i,0]),money=round(path[i])) for i in trades]
    dates=list(part['lead']['starts'])[:60]; vs_lead=np.array([part['either']['starts'][j]/part['lead']['starts'][j] for j in dates]); vs_hold=np.array([part['either']['starts'][j]/(1e5*(1-fees[0])*px[b,0]/px[d.get_loc(j),0]) for j in dates])
    years={y:w['factor']/part['lead']['years'][y]['factor']-1 for y,w in part['either']['years'].items()}
    report['A_extra']=dict(days=joint,gains=gains,settings=settings(),oracle=oracle,calls=ledger,vs_lead=vs_lead,vs_hold=vs_hold,
        starts_lead=sum(vs_lead>1+1e-10),starts_hold=sum(vs_hold>1),median_vs_lead=np.median(vs_lead),median_vs_hold=np.median(vs_hold),low_vs_hold=min(vs_hold),
        years=years,without_2021=np.prod([1+v for y,v in years.items() if y!='2021']))
    for kind in ['basket','best']:
        delays=[diversify(q['either'],s,a,b,kind,i)['usd'] for i in range(6)]
        part[kind].update(delay=delays,delay_mean=np.mean(delays))
    part['basket_hold']=diversify(np.zeros(n,int),s,a,b,'basket')
    # Vectorise each placebo over offsets. Order test keeps the Bitcoin gate fixed.
    offsets=np.arange(21,b-a-20); m=len(offsets); A=np.zeros((m,8)); B=np.zeros((m,8)); old=np.full(m,-1); cur=np.zeros(m,int)
    eye=np.eye(8); ix=np.arange(m); prices_ratio=np.nan_to_num(px[a+1:b+1]/px[a:b],nan=1.0); j0=a-1
    for i,ratio in enumerate(prices_ratio):
        j=(i-offsets)%(b-a); w=x[j]; month=d[a+i].month!=d[a+i-1].month
        reb=(old!=w)|((w==0)&month); old=w
        if np.any(reb):
            target=eye[w[reb]]; available=valid[j0+i,1:]; basket=np.r_[.5,0,0,.5*available/available.sum()]
            target[w[reb]==0]=basket; diff=abs(target-A[reb]); scale=1-diff@fees
            if i==0: wa=scale
            else: wa[reb]*=scale
            A[reb]=target
        A*=ratio; factor=A.sum(1); wa*=factor; A/=factor[:,None]
        if x[i]: code=np.full(m,x[i])
        else:
            vals=s[j0+j]; winner=np.nanargmax(np.where(valid[j0+i],vals,np.nan),axis=1)
            if i==0 or x[i-1]: cur=winner
            else:
                base=vals[ix,cur]; cur=np.where(vals[ix,winner]-base>=.5*abs(base),winner,cur)
            code=coinix[cur]
        dest=eye[code]; scale=(1-abs(dest-B)@fees)*ratio[code]; B=dest
        if i==0: wb=scale
        else: wb*=scale
    for key,v in [('basket',wa*1e5),('best',wb*1e5)]:
        for step in (1,7):
            u=v[::step]; part[key]['placebo_stride_'+str(step)]=dict(count=len(u),p=(1+sum(u>=part[key]['usd']))/(1+len(u)),median=np.median(u))

def buffers(path):
    # Extract inert numeric byte strings, never deserialise executable objects.
    import pickletools
    last=None
    for op,data,_ in pickletools.genops(path.read_bytes()):
        if op.name=='SHORT_BINUNICODE' and data not in ('numpy','dtype','f8','<','C','F','numpy._core.numeric','_frombuffer'): last=data
        if op.name in ('BYTEARRAY8','BINBYTES'): yield last,data

def historical_controls(early,rng):
    # These two extra controls are not in the task's CSV files. Use historical *inputs* only.
    left=HERE/'../../round7/z7.pkl'; right=HERE/'../../round5/audit-fold/causal.pkl'; bags=HERE/'../../round6/bags.pkl'
    if not all(p.is_file() for p in (left,right,bags)): return
    zrh=next(np.frombuffer(buf,'<f8') for k,buf in buffers(left) if k=='RHYTHM')
    models=[np.frombuffer(buf,'<f8') for k,buf in buffers(right) if k=='fixed']; assert len(models)==18
    shares=[np.frombuffer(buf,'<f8').reshape(n,2)[:,1] for k,buf in buffers(bags) if k=='CYCLE']; assert len(shares)==9
    for key,b,m in [('rhythm',np.expm1(f.drift.values+f.swing.values*zrh),f.shares_forecast.values),
                    ('trees',np.mean([np.expm1(f.drift.values+f.swing.values*h) for h in models[1::2]],0),np.mean(shares,0))]:
        out=early[key]={}; out['delay']=[]
        for lag in range(1,7):
            span=slice(e0-lag,r0-1-lag); x=calls(b[span],m[span]); inc=growth(x,e0,r0-1); out['delay'].append(usd(inc))
            if lag==1: out.update(usd=usd(inc),fall=draw(inc),switches=np.sum(np.diff(x)!=0),shifts=null(rolls(x,e0,r0-1)/np.log(2)),matched=matched_chimps(x,e0,r0-1,rng,True))

if __name__=='__main__':
    report={'AB':btc(r0,end,True),'C_btc':btc(e0,r0-1,False)}
    extra_btc(report)
    calculate_markets(report)
    save(report)
