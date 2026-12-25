"""Round 11 second review. Independent inputs and previous second-program helpers.
Run from check: python3.14 -B recalc11d.py. No first-program artefact in blind pass.
"""
from recalc11 import (np,pd,Path,json,DATA,P,S,D,T,DT,G,R,COST,YEAR,SWING,FIVE,expit,logit,
                       clean,scored,panel,audit_frame,markets,ridge_audit,walk,bands,shifts,rankdata)
from recalc11 import JOINT
OUT=Path('recalc11d.json')
START=D.get_loc(DT[0]); decide=D[START-1:-2]
EVENTS=['2020-03-11','2021-05-11','2022-06-09','2025-10-06','2026-12-23']

def checkpoint(o):
    OUT.write_text(json.dumps(o,indent=2,sort_keys=True,allow_nan=False,default=lambda x:x.tolist())+'\n')
    print('Saved',list(o),flush=True)

def lev(f):
    margin=json.loads((DATA/'margin.json').read_text()); assert all(max(margin[k])=='2026-12-23' for k in ('long','short'))
    positions=json.loads((DATA/'metrics.json').read_text())['BTCUSDT']
    series=[margin['long'],margin['short'],{d:float(v['sum_open_interest']) for d,v in positions.items()}]
    def daily(data):
        s=pd.Series(data,dtype=float);s.index=pd.to_datetime(s.index)
        return np.log(s[s>0]).sort_index().asfreq('D').ffill(limit=7)
    def past(s): return s.reindex(D-pd.Timedelta('1D'),method='ffill',limit=7).values
    xx=[]
    for row in series:
        x=daily(row);xx.extend([past(x-x.rolling(365,min_periods=200).mean()),past(x.diff(30))])
    iv=past(daily(json.loads((DATA/'dvol.json').read_text())['BTC']))
    xx.extend([S.iloc[:,-1].values,iv-np.log(100*np.sqrt(12)*f.sigma.values)])
    x=np.array(xx).T
    for y in range(2019,2027):
        k=(D>='2017-06-01')&(f.due<pd.Timestamp(y,1,1))&f.fall.notna(); p=D.year==y
        f.loc[p,'leverage']=ridge_audit(x[k],f.fall[k].values,x[p],250)
        f.loc[p,'baselev']=f.fall[k].mean()

def model(coins,aligned=False):
    f=audit_frame(P.BTC)
    frames=[audit_frame(c) for c in coins.values()]
    means=pd.concat([g.fall.iloc[YEAR:] for g in frames]+[f.fall.iloc[0 if aligned else YEAR:]],axis=1,sort=True).mean(axis=1).reindex(D)
    train=pd.concat([markets(True)]+[g.iloc[YEAR:].dropna(subset=['fall',*SWING]).iloc[::5] for g in frames])
    for y in range(2014,2027):
        jan=pd.Timestamp(y,1,1);p=D.year==y
        k=means.notna()&(f.due<jan);r=S.iloc[:,:6].values
        f.loc[p,'market']=ridge_audit(r[k],means[k].values,r[p],500);f.loc[p,'usual']=means[k].mean()
        fit=train[train.due<jan]; f.loc[p,'normal']=fit.fall.mean()
        f.loc[p,'swing']=ridge_audit(fit[SWING].values,fit.fall.values,f.loc[p,SWING].values)
    lev(f)
    if aligned:
        f['storm']=pd.read_pickle('../bitcoin11.pkl')['chance']['Storm network']
        f['stormbase']=f.normal
        return f
    own=walk(scored(coins)).loc['BTC']
    f['storm']=own.storm; f['stormbase']=own.normal
    return f

def portfolio(w,j,method='simple'):
    x=shifts(w); share=w.mean(); x=np.vstack([x,np.full(T,share)])
    delta=np.abs(np.diff(x,axis=1,prepend=0.))*(COST[0]+COST[j]);delta[:,0]=x[:,0]*COST[0]+(1-x[:,0])*COST[j]
    if method=='from_alt':delta[:,0]=x[:,0]*(COST[0]+COST[j])
    gains=G[:,j]+x*(G[:,0]-G[:,j]); changes=np.log(gains)+(np.log1p(-delta) if method=='simple' else -delta)
    wealth=np.column_stack([np.zeros(len(x)),changes.cumsum(axis=1)])
    dd=wealth-np.maximum.accumulate(wealth,axis=1); mons=wealth[:,21:]-wealth[:,:-21]; n=mons.shape[1]//20
    worst=np.partition(mons,n,axis=1)[:,:n]
    avg=lambda a:np.expm1(a.mean(1)) if method=='from_alt' else np.expm1(a).mean(1)
    stats=dict(fall=np.expm1(dd.min(1)),depth=avg(dd),worst=avg(worst),end=1e5*np.exp(wealth[:,-1]))
    result={'share':share,'changes':int((abs(np.diff(w))>1.e-9).sum()),'constant':{},'p':{},'p_raw':{}}
    for k,v in stats.items():
        result[k]=v[0];result['constant'][k]=v[-1];better=v[1:-1]>=v[0]-max(abs(v[0]),1.)*1e-12
        result['p_raw'][k]=better.mean();result['p'][k]=(1+better.sum())/(1+len(better))
    return result

def detect(f,names):
    out={};z=np.log(P.BTC)
    for name,h,limit in [('swing30',30,None),('20/7',7,.8),('20/30',30,.8),('30/30',30,.7)]:
        floor=z[::-1].rolling(str(h)+'D',closed='left').min()[::-1]
        label=f.fall if limit is None else (floor-z<=np.log(limit)).astype(float)
        ix=decide[decide+pd.Timedelta(days=h)<=D[-1]]; y=label.loc[ix].values; n=len(y); pos=y.sum()
        out[name]={'events':int(pos),'n':n}
        for k in names+['sigma']:
            ranks=rankdata(f.loc[ix,k].values)
            # Rank sum for every circular permutation by cyclic correlation.
            sums=np.fft.irfft(np.fft.rfft(y)*np.conj(np.fft.rfft(ranks)),n=n)
            auc=(sums-pos*(pos+1)/2)/(pos*(n-pos))
            v=auc[21:n-20]; p=lambda a:(1+(a>=auc[0]-1e-12).sum())/(1+len(a))
            out[name][k]=dict(auc=auc[0],p=p(v),p3=p(v[::3]))
    return out

def evaluate(f,method='simple'):
    base={'market':'usual','leverage':'baselev','storm':'stormbase','swing':'normal','index':'stormbase'}
    diffs=[logit(f[k])-logit(f[base[k]]) for k in ('market','leverage','storm')]
    f['index']=expit(logit(f.stormbase)+sum(diffs)/3)
    w={k:bands(f[v]/f[k]) for k,v in base.items()}; w['volatility']=bands(f.volatility)
    w.update(average=f.average.values,stop=f.stop.values)
    out={'events':{d:{k:f.at[pd.Timestamp(d),k]/f.at[pd.Timestamp(d),v] for k,v in base.items()} for d in EVENTS},
         'detection':detect(f,list(base))}
    for j,key in [(1,'shares'),(2,'bills')]:
        out[key]={k:portfolio(np.asarray(weights)[START-1:-2],j,method) for k,weights in w.items()}
    return out

def blind():
    coins=clean()[0]; f=model(coins);return evaluate(f),f

# Post-blind verification: only the network scores are shared with programme one.
NAMES={'average':'200-day average','stop':'Stop-loss','volatility':'Volatility','swing':'Swing only',
       'storm':'Storm network','market':'Market alarm','index':'Storm index','leverage':'Leverage alarm','sigma':"Today's swing"}

def compare(d):
    orig=json.loads(Path('../bitcoin11.json').read_text());errors={}
    for j in ('shares','bills'):
        for k,r in d[j].items():
            v=orig['strategies'][NAMES[k]+' | '+j]
            for sub in ('constant','p','direct'):
                left,right=(r,v) if sub=='direct' else (r[sub],v[sub])
                for name,val in right.items():
                    if isinstance(val,dict):continue
                    e=abs(left['worst' if name=='worst_months' else name]-val)
                    errors[sub+'_'+name]=max(e,errors.get(sub+'_'+name,0))
    for nm,old in zip(('swing30','20/7','20/30','30/30'),orig['detection'].values()):
        pred=d['detection'][nm]; assert old['days']==pred['events']
        for k in pred:
            if k not in NAMES:continue
            for key,local in [('auc','auc'),('p','p3')]:
                errors[key]=max(errors.get(key,0),abs(pred[k][local]-old[NAMES[k]][key]))
    errors['rounded_events']=max(abs(round(d['events'][dt][k],2)-old[NAMES[k]]) for dt,old in zip(EVENTS,orig['events'].values()) for k in ('index','storm','leverage','market'))
    return errors

def basket(coins,raw):
    a=P[['BTC']+FIVE].join(panel(coins)).join(P[['MSCI','TBILL']]); valid=(a.notna().cumsum()>252)&a.notna()
    r=(a.shift(-1)/a).loc[DT].fillna(1).values
    listed=a.loc[DT].notna().values.copy(); fresh=listed.copy()
    for i,k in enumerate(coins,6):fresh[:,i]&=DT.isin(pd.to_datetime(raw[k.split('_')[0]+'USDT']['days']))
    tradable=valid.loc[DT].values&fresh;tradable[:,[0,-2,-1]]=False
    survivor=a.iloc[-1].notna().values
    fees=np.r_[np.full(len(a.columns)-2,.002),.0005,.0002]
    result={'ever':int(valid.loc[DT].any(axis=0).sum()-3),'start':int(tradable[0].sum()),'last':int(tradable[-1].sum())}
    for name,q in [('all',JOINT),('survivors',JOINT),('held',np.zeros(T,int)),('five',JOINT)]:
        amounts=np.zeros(len(fees)); path=[1e5];sales=0;locked=0;delayed=[]
        for i,c in enumerate(q):
            gone=~listed[i];sales+=int((amounts[gone]>0).sum())
            amounts[-1]+=amounts[gone].sum()*(1-.002)*(1-.0002);amounts[gone]=0
            if i==0 or c!=q[i-1] or (c==0 and DT[i].month!=DT[i-1].month):
                w=np.zeros(len(fees)); mask=tradable[i].copy()
                if name=='survivors':mask&=survivor
                if name=='five':mask[6:]=False
                if c:w[c-3]=1
                else:w[0]=.5;w[mask]=.5/mask.sum()
                locked+=int((amounts[~fresh[i]]>0).sum())
                cash=amounts[fresh[i]].sum() if i else 1e5
                charges=np.dot(abs(amounts[fresh[i]]-w[fresh[i]]*cash),fees[fresh[i]])
                amounts[fresh[i]]=w[fresh[i]]*(cash-charges)
            if c and (amounts[fresh[i]][:-2]>0).any():delayed.append(str(DT[i].date()))
            amounts*=r[i];path.append(amounts.sum())
        result[name]=dict(end=path[-1],fall=np.min(path/np.maximum.accumulate(path))-1,sales=sales,locked=locked,coin_still_held_outside=delayed)
    return result

def vol_paths(coins,raw,foreign):
    if foreign:
        src={}
        for file in sorted(Path('../../round9/data').glob('*.json')):
            q=json.loads(file.read_text())['chart']['result'][0];v=q['indicators']
            d=pd.to_datetime(q['timestamp'],unit='s',utc=True).tz_convert(q['meta']['exchangeTimezoneName']).tz_localize(None).normalize()
            x=pd.Series(v['adjclose'][0]['adjclose'] if 'adjclose' in v else v['quote'][0]['close'],index=d)
            src[file.stem]=x[x>0].groupby(level=0).last()
    else:src=scored(coins)
    paths=[];stale={};cut=0;cut_test=0
    for k,x in src.items():
        z=np.log(x).diff()
        if foreign:
            cut+=int((z.abs()>.3).sum());cut_test+=int((z.loc['2014':].abs()>.3).sum());z=z.clip(-.3,.3)
        sd=np.sqrt(21*z.pow(2).ewm(halflife=30,min_periods=60).mean())
        q=pd.Series(bands(sd.expanding(60).median()/sd),index=x.index)
        if foreign:
            live=D.isin(x.index); valid=D>='2014-01-02';valid &= D>=max(x.index[YEAR],x.index[x.index>='2014-01-01'][0])
            p=x.reindex(D,method='ffill',limit=15);w=q.reindex(D,method='ffill',limit=15).fillna(1)
        else:
            live=x.index.isin(pd.to_datetime(raw[k.split('_')[0]+'USDT']['days']));valid=(x.index>='2019-01-02')&(x.index>=x.index[YEAR]);p=x;w=q
        allocate=w.where(live).ffill().shift().fillna(1)
        index=np.flatnonzero(valid)[:-1];r=(p.shift(-1)/p-1).values[index]
        if (~live[index]).any():
            frozen=(~live[index])&(abs(allocate.diff().values[index])>1e-10)
            if frozen.any():stale[k]=int(frozen.sum())
        paths.append((allocate.values[index],r,R.TBILL.loc[p.index[index]].values,live[index]))
    return paths,dict(stale=stale,cut=cut,cut_test=cut_test)

def volatility(coins,raw,foreign):
    paths,out=vol_paths(coins,raw,foreign); cost=.0007 if foreign else .0022
    sizes=np.array([len(row[0]) for row in paths]);offsets=np.arange(0,sizes.max()-56,7); total=[]; stales=0
    for w,r,b,live in paths:
        n=len(r);lags=28+offsets%(n-56);assert np.minimum(lags,n-lags).min()>=28
        z=w[(np.arange(n)[None,:]-lags[:,None])%n]
        weights=np.vstack([w,np.full(n,w.mean()),np.ones(n),z])
        change=abs(np.diff(weights,axis=1,prepend=weights[:,:1])); stales+=int((change[3:,~live]>1e-9).sum())
        value=(np.log1p(b+(r-b)*weights)-change*cost).cumsum(axis=1)
        depth=value-np.maximum(np.maximum.accumulate(value,axis=1),0.)
        total.append([depth.min(1),depth.mean(1),value[:,-1]])
    m=np.mean(total,axis=0);out.update(n=len(total),shifts=len(offsets),shifted_stale_trades=stales,share=np.mean([row[0].mean() for row in paths]))
    for key,stats in zip(('fall','depth','growth'),m):
        y=stats if key=='growth' else np.expm1(stats)
        out[key]=dict(own=y[0],constant=y[1],held=y[2],p=(1+(stats[3:]>=stats[0]-1e-12).sum())/(1+len(offsets)))
    return out

def diagnostics(coins,raw,frame):
    # Eligibility, raw swing AUC, clustering and suspensions, without using
    # the original test panel. Count gaps both in sessions and calendar days.
    observations=[];changes=[];first=pd.Timestamp('2019-01-02')
    for key,x in scored(coins).items():
        g=audit_frame(x); live=x.index.isin(pd.to_datetime(raw[key.split('_')[0]+'USDT']['days']))
        delayed=g.average.where(live).ffill().shift()
        for t in x.index[(~live)&(delayed.diff().abs()>0)&(x.index>=first)&(x.index>=x.index[YEAR])]:
            changes.append((key,str(t.date())))
        observations.append(g.iloc[YEAR:].loc[first:,['sigma','fall']].dropna())
    obs=pd.concat(observations);by_day=obs.fall.groupby(level=0).mean();episodes=by_day[by_day>=.30].index
    ranks=rankdata(obs.sigma); hits=obs.fall.values; pos=hits.sum()
    multiple=(frame.leverage/frame.baselev).loc['2020':]
    return dict(n=len(obs),frequency=hits.mean(),days_above_30pct=len(episodes),
                raw_swing_auc=((ranks@hits)-pos*(pos+1)/2)/(pos*(len(obs)-pos)),
                more_than_21_sessions=int((np.diff(D.get_indexer(episodes))>21).sum()+1),
                more_than_30_days=int((np.diff(episodes)>np.timedelta64(30,'D')).sum()+1),
                suspended_average=changes,strong_days=int((multiple>6).sum()),max_warning=multiple.max(),
                strongest=str(multiple.idxmax().date()), threshold_today=1-np.exp(-1.5*frame.sigma.iloc[-1]))

def audit(out):
    coins=clean()[0]; raw=json.loads((DATA/'coins.json').read_text()); frame=model(coins,True)
    out['replay']=evaluate(frame,'aligned');out['maximum_errors']=compare(out['replay']);checkpoint(out)
    out['basket']=basket(coins,raw)
    for label,flag in [('coins',False),('markets',True)]:out[label]=volatility(coins,raw,flag);checkpoint(out)
    m=pd.DataFrame({k:x.iloc[YEAR:] for k,x in scored(coins).items()}).reindex(D)
    r=np.log(m).diff(21).loc['2019':].iloc[::21];rho=np.nanmean(r.corr(min_periods=12).values[np.triu_indices(len(m.columns),1)])
    out['correlation']=rho;out['claims']=diagnostics(coins,raw,frame);checkpoint(out)

if __name__=='__main__':
    first,frame=blind();out={'blind':first};checkpoint(out);audit(out)
