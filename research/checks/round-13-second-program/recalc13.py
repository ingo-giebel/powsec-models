"""From check/, run /opt/homebrew/bin/python3.14 -B recalc13.py STAGE, sequentially:
 A (once in an empty check; exclusive-create blind record; never overwrite),
 raw, money, equity, coinraw, coins, audit, supplement, B.
 B combines caches; run the other post-blind stages first to regenerate them.
 All model settings fixed by TASK/PLAN or the independent blind design; no tuning.
 The original blind record is immutable. No original scoring module is imported."""
import os,sys,io,re,json,datetime as dt,hashlib
from pathlib import Path
for v in ('OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'): os.environ[v]='1'
os.environ['TMPDIR']=os.getcwd()
import numpy as np,pandas as pd
from scipy.special import expit
from scipy.optimize import minimize
from scipy.stats import rankdata
D=Path('../data'); A=Path('recalc13_stepA.json'); END='2026-10-30'
def enc(x):
    if isinstance(x,np.ndarray):return x.tolist()
    if isinstance(x,np.generic):return x.item()
    raise TypeError(type(x))
def dump(file,obj,mode='w'):
    s=json.dumps(obj,default=enc,allow_nan=False,indent=2)
    with open(file,mode) as f:f.write(s+'\n')
def yahoo(f):
    a=json.loads(f.read_text())['chart']['result'][0]
    t=pd.to_datetime(a['timestamp'],unit='s',utc=True).tz_convert(a['meta']['exchangeTimezoneName']).tz_localize(None).normalize()
    x=pd.Series(a['indicators']['quote'][0]['close'],index=t).dropna()
    return x.groupby(level=0).last().loc[:END]
def french(name):
    text=next((D/('x_'+name)).iterdir()).read_text(encoding='latin1')
    part=re.search(r'^,.*\n(?:\d{8} *,.*\n)+',text,re.M)[0]
    a=pd.read_csv(io.StringIO(part),index_col=0,na_values=[-99.99,-999]); a.index=pd.to_datetime(a.index.astype(str),format='%Y%m%d');return a/100
def us():
    f=french('F-F_Research_Data_Factors_daily'); i=french('49_Industry_Portfolios_daily'); i['US']=f['Mkt-RF']+f.RF
    return np.log1p(i),f.RF
def h15():
    raw={}
    with open(D/'x_fed_h15/H15_data.xml') as f:
        k=None
        for l in f:
            if 'SERIES_NAME=' in l:
                k=l.split('SERIES_NAME="')[1].split('"')[0]
                if k not in ['RIFSGFSM03_N.M','RIFSGFSM03_N.B','RIFLGFCY10_N.B','RIFLGFCY02_N.B']:k=None
                else:raw[k]={}
            if k and 'OBS_STATUS="A"' in l:raw[k][l.split('TIME_PERIOD="')[1].split('"')[0]]=float(l.split('OBS_VALUE="')[1].split('"')[0])
    for k,a in raw.items():
        x=pd.Series(a); x.index=pd.to_datetime(x.index);raw[k]=x
    return raw
def econ(r,rf):
    t=r.index; h=h15(); sh=pd.read_csv(D/'shiller_sp500.csv',index_col=0,parse_dates=True)
    def monthly(x,lag=45):
        x=x.dropna().copy();x.index=x.index+pd.offsets.MonthEnd(0)+pd.Timedelta(days=lag);return x.reindex(t,method='ffill')
    def daily(x):return x.dropna().reindex(t,method='ffill',tolerance=pd.Timedelta(days=10)).shift()
    def credit(c):
        def read(s):return pd.read_csv(D/f'fred/{s}.csv',index_col=0,parse_dates=True).iloc[:,0]
        return daily(read('D'+c).loc['1986':]).fillna(monthly(read(c)))
    s=daily(h['RIFSGFSM03_N.B'].loc['1962':]).fillna(monthly(h['RIFSGFSM03_N.M'])).fillna(monthly(rf.resample('ME').mean()*25200))
    l=daily(h['RIFLGFCY10_N.B'].loc['1962':]).fillna(daily(yahoo(D/'yahoo/rate_TNX.json').loc['1962':])).fillna(monthly(sh['Long Interest Rate']))
    a=daily(h['RIFLGFCY02_N.B']); spread=l-s; b=credit('BAA'); cs=b-credit('AAA')
    inf=monthly(sh['Consumer Price Index'].pct_change(12)*100); vol=l.diff().rolling(63).std().clip(lower=.001)
    earn=monthly(sh['Real Earnings'].rolling(120).mean(),90)
    # Match the US market move to the actual anchor month-end; avoid a fixed-length overlap.
    m=r.US.cumsum(); anchor=m.resample('ME').last(); price=monthly(sh['Real Price'],90)*np.exp(m-monthly(anchor,90))
    return pd.concat([(s-s.rolling(2520,252).median())/s.rolling(2520,252).std().clip(lower=.1),s.diff(252),s.diff(63)-s.diff(252)/4,s-inf,inf-inf.rolling(756).mean(),spread,(spread<0).rolling(252).mean(),(l-a).fillna(spread/2),l.diff(126),np.log(vol/vol.expanding(252).median()),cs,cs.diff(126)/cs.expanding(252).median(),b-l,100*earn/price-l+inf],axis=1,ignore_index=True)
def internal(r):
    x=r.iloc[:,:49]; out=[x.mean(axis=1),x.std(axis=1)]
    for n in (5,21,63,252):
        z=x.rolling(n).sum();out.extend([z.mean(axis=1),z.std(axis=1),z.gt(0).sum(axis=1)/z.count(axis=1)])
    return pd.concat(out,axis=1,ignore_index=True)
def native(p,common,code):
    p=p.dropna(); g=p.diff(); y=p.shift(-1)[::-1].rolling(63).min()[::-1]-p
    x=[np.log(g.rolling(n).std().clip(lower=1e-5)) for n in (5,21,63)]+[p.diff(n) for n in (1,5,21,63,126,252)]+[p-p.rolling(n).max() for n in (21,63,126,252)]
    a=pd.concat([*x,common.reindex(p.index,method='ffill')],axis=1,ignore_index=True)
    a['end']=p.index.to_series().shift(-63);a['y']=(y<=np.log(.9)).astype(float);a['id']=code
    return a.iloc[255::5].dropna()
def logit(x,y,u,ridge=.001):
    def f(w):
        z=x@w[1:]+w[0]; d=(expit(z)-y)/len(y)
        return np.mean(np.logaddexp(0,z)-y*z)+ridge*(w[1:]@w[1:])/2,np.r_[d.sum(),x.T@d+ridge*w[1:]]
    w=minimize(f,np.zeros(1+x.shape[1]),jac=True,method='L-BFGS-B').x;return u@w[1:]+w[0]
def neural(x,y,u,seed,dynamic):
    # Independent tanh MLP. Every 40 updates replace weakest edges by high-gradient absent ones.
    rng=np.random.default_rng(seed); dim=x.shape[1]; n=32 if dynamic else 16
    w=rng.normal(size=(dim,n))*.16; mask=rng.random(w.shape)<(.32 if dynamic else 1);w*=mask
    para=[w,np.zeros(n),rng.normal(size=n)*.12,np.array(-1.)]; mom=[np.zeros_like(i) for i in para];sq=[i.copy() for i in mom]
    for step in range(1,321):
        idx=rng.integers(len(y),size=512);b=x[idx]; w,c,v,d=para; h=np.tanh(b@w+c);e=(expit(h@v+d)-y[idx])/len(idx);dh=e[:,None]*v*(1-h*h);dw=b.T@dh
        if dynamic and not step%40 and step<320:
            k=int(mask.sum()*.15);cut=np.argsort(np.where(mask,abs(w),np.inf),axis=None)[:k];grow=np.argsort(np.where(mask,np.inf,-abs(dw)),axis=None)[:k];mask.flat[cut]=False;mask.flat[grow]=True
            for j in (w,mom[0],sq[0]):j.flat[cut]=0
        for j,grad in enumerate([dw*mask+.001*w,dh.sum(0),h.T@e+.001*v,e.sum()]):
            mom[j]=.9*mom[j]+.1*grad;sq[j]=.999*sq[j]+.001*grad**2;para[j]-=.006*mom[j]/(np.sqrt(sq[j])+1e-8)*np.sqrt(1-.999**step)/(1-.9**step)
    return np.tanh(u@w+c)@v+d
def auc(y,z):
    pos=y.astype(bool);n=pos.sum();return (rankdata(z)[pos].sum()-n*(n+1)/2)/(n*(len(y)-n))
def draws(y,z,year,weights):
    # U statistic in a matrix of ordered pairs of years; multiplicities include ties.
    idx=np.unique(year,return_inverse=True)[1];P=np.bincount(idx,weights=y);N=np.bincount(idx,weights=1-y);U=np.empty((len(P),len(P)))
    for k in range(len(P)):
        neg=np.sort(z[(idx==k)&(y==0)]);pos=z[y==1];v=(np.searchsorted(neg,pos)+np.searchsorted(neg,pos,'right'))*.5;U[:,k]=np.bincount(idx[y==1],weights=v,minlength=len(P))
    return ((weights@U)*weights).sum(1)/((weights@P)*(weights@N))
def a_money(schedules):
    shifts=np.r_[0,np.arange(65,min(len(w) for w,r,c in schedules)-62,5)]; paths=[];stats=[]
    for w,r,c in schedules:
        falls=[]
        for chunk in np.array_split(shifts,(len(shifts)+63)//64):
            a=w[(np.arange(len(w))[None,:]-chunk[:,None])%len(w)];lr=np.log1p(c+(r-c)*a-.0005*abs(np.diff(a,axis=1,prepend=0)));g=lr.cumsum(1);falls.extend((np.maximum.accumulate(g.clip(min=0),axis=1)-g).max(1))
            if chunk[0]==0:stats.append([w.mean(),252*lr[0].mean(),252*np.log1p(c+(r-c)*w.mean()).mean(),252*np.log1p(r).mean()])
        paths.append(falls)
    f=np.mean(paths,0);return dict(zip(['share','ann_log','matched','held'],np.mean(stats,0)))|dict(fall=f[0],common_shifts=len(f)-1,p=np.mean(f<=f[0]))
def stepA():
    assert not A.exists();r,rf=us();common=pd.concat([internal(r),econ(r,rf)],axis=1,ignore_index=True)
    country={f.stem.split('_')[1]:np.log(yahoo(f)) for f in sorted((D/'yahoo').glob('country_*.json'))};start={k:str(v.index[0].date()) for k,v in country.items()};eligible=[k for k in country if start[k]<'1996']
    train=pd.concat([native(v.dropna().cumsum(),common,k) for k,v in r.items()]);test=pd.concat([native(country[k],common.shift(),k) for k in eligible]);test=test[test.index.year>=1990]
    splits=[]; refits={}
    for yr in range(1960,2030,5):
        tr=train[train.end.dt.year<yr];a=train if yr<1990 else test;ev=a[(a.index.year>=yr)&(a.index.year<yr+5)].copy();y=tr.y.to_numpy();ev['base']=y.mean();refits[yr]=[len(y),str(tr.end.max().date()),y.mean()];print(yr,len(y),len(ev),flush=True)
        x=tr.iloc[:,:41].to_numpy(float);u=ev.iloc[:,:41].to_numpy(float);mu=x.mean(0);sd=x.std(0).clip(min=1e-6);x=((x-mu)/sd).clip(-5,5);u=((u-mu)/sd).clip(-5,5)
        for name,ids in {'SWING':np.arange(3),'PRICE':np.arange(27),'MACRO':np.r_[0:3,27:41],'JOINT':np.arange(41)}.items():
            b=np.ascontiguousarray(x[:,ids]);v=u[:,ids];ev['LOGIT_'+name if name!='SWING' else name]=logit(b,y,v)
            if name!='SWING':
                ev['DYNAMIC_'+name]=neural(b,y,v,yr,True)
                if name!='MACRO':ev['FIXED_'+name]=neural(b,y,v,yr,False)
        splits.append(ev.iloc[:,42:])
    val=pd.concat(splits[:6]);te=pd.concat(splits[6:]);names=list(te.columns[3:]);years=te.index.year.to_numpy();ny=len(np.unique(years));rng=np.random.default_rng(1326);w=rng.multinomial(ny,np.full(ny,1/ny),2000)
    out=dict(created_utc=dt.datetime.now(dt.UTC).isoformat(),countries=start,eligible=eligible,refits=refits,validation=[len(val),val.y.mean()],fresh=[len(te),te.y.mean(),str(te.index.min().date()),str(te.index.max().date())],scores={},method='Native closes; first week at index 255; 3 log SDs; lagged US cross-section and 14 macro inputs, 45/90 days; 16 tanh fixed, 32 sparse gradient regrowth; 2000 paired years, two equal tails; cyclic shifts every five local days common offset; t+1 close, cost from zero; cash last prior US rate.')
    boots={}
    for k in names:
        z=te[k].values; y=te.y.values; boots[k]=draws(y,z,years,w);a=auc(y,z);s=dict(bits=np.mean(np.logaddexp(0,val[k])-val.y*val[k])/np.log(2),auc=a,ci=np.quantile(boots[k],[.025,.975]));out['scores'][k]=s
        for base in ['SWING']+([k.replace('JOINT','PRICE')] if 'JOINT' in k else []):
            diff=boots[k]-boots[base];s['vs_'+base]=dict(delta=a-out['scores'][base]['auc'],p=min(1.,2*min(np.mean(diff>=0),np.mean(diff<=0))),ci=np.quantile(diff,[.025,.975]))
        sch=[]
        for c,h in te.groupby('id'):
            p=country[c];share=np.rint(np.minimum(1,h.base/expit(h[k]))*5)/5;wt=share.reindex(p.index).ffill().shift(2).dropna();cash=rf.shift(1).reindex(wt.index,method='ffill');sch.append((wt.values,np.expm1(p.diff().loc[wt.index]).values,cash.values))
        s['money']=a_money(sch);print(k,s['bits'],s['auc'],s['money'],flush=True)
    dump(A,out,'x');dump('recalc13.json',{'stepA':out})
if __name__=='__main__' and sys.argv[1]=='A':stepA()

# Step B. Only neural kernels are shared, for exact refit checks; no production scoring code.
from concurrent.futures import ProcessPoolExecutor
ROOT=Path('..');R12=Path('../../round12');sys.path.insert(0,str(ROOT/'code'))
REG={'PRICE':list(range(27)),'MACRO':[0,7,8,*range(27,41)],'JOINT':list(range(41))}
NET='DENSE MEMORY RESERVOIR REWIRING GROWING EVOLUTION PLASTIC'.split();CUT=list(range(1960,2030,5))
def init():
    global days,wk,yr,known,X,Y,R,rf,names,group,F,meta,C
    assert A.is_file();z=np.load(ROOT/'weeks13.npz');days=pd.DatetimeIndex(z['days']);wk=z['wk'];yr=days.year.values[wk];known=days.year.values[np.minimum(wk+63,len(days)-1)]
    X,Y,R,rf,names,group=[z[k] for k in ('X','Y','R','rf','names','groups')];C=dict(np.load(ROOT/'coins13.npz'));meta=pd.read_pickle(ROOT/'forecasts13.pkl');F=meta['F'];assert np.array_equal(wk,meta['weeks'])
def fit_idx(year,g):return np.where(np.isfinite(X[:50,:,REG[g]]).all(2)&np.isfinite(Y[:50])&(known<year))
def standard(year,g):
    i,j=fit_idx(year,g);b=X[:,:,REG[g]];a=b[i,j];m=a.mean(0);s=a.std(0)+1e-6
    return i,j,m,s,np.clip((b-m)/s,-5,5)
def ridge(b,y):
    design=np.column_stack((b,np.ones(len(y))));p=np.full(design.shape[1],.01);p[-1]=0
    def objective(w):
        z=design@w;return np.mean(np.logaddexp(0,z)-y*z)+.5*np.sum(p*w*w),design.T@(expit(z)-y)/len(z)+p*w
    return minimize(objective,np.zeros(len(p)),jac=True,method='L-BFGS-B').x
def refit(year,g,seed_id,kind='EVOLUTION',coins=True):
    import nets13 as net
    i,j,m,s,b=standard(year,g);y=Y[i,j];net.set_inputs(len(m));te=(yr>=year)&(yr<year+5)
    if coins:b=np.vstack((b,np.clip((C['X'][:,:,REG[g]]-m)/s,-5,5)))
    ok=np.isfinite(b[:,te]).all(2);out=np.full(ok.shape,np.nan,'f')
    if kind=='SWING':
        w=ridge(b[i,j][:,[0,7,8]],y);out[ok]=b[:,te][ok][:,[0,7,8]]@w[:-1]+w[-1]
    else:
        seed=20261225+year*7+seed_id*1000+NET.index(kind)*31+{'PRICE':0,'JOINT':100000,'MACRO':200000}[g]
        if kind=='EVOLUTION':
            yy=np.full((50,sum(yr<year)),np.nan,'f'); yy[i,j]=y;model=net.evolution(b[:50,yr<year],yy,yr[yr<year]//10,seed)
            pred=net.evolution_predict(model)(b[:,yr<year+5])[:,-te.sum():];out[ok]=pred[ok]
        else:
            net.SPLIT['clock']=(np.arange(len(yr)),yr.astype(float));net.split(yr[j],j,seed_id);model=net.dense(b[i,j],y,yr[j]//10,seed);out[ok]=net.predict(model)(b[:,te][ok])
    return out,te
def cw(job):
    yr0,g,k,n=job;pred,te=refit(yr0,g,k,n);old=F[n,g,k][:,te];sub=yr[te]>=2018;diff=pred[:len(old),sub]-old[:,sub];assert np.array_equal(np.isnan(old[:,sub]),np.isnan(pred[:len(old),sub]));print(job,np.nanmax(abs(diff)),flush=True);return pred[len(old):],np.nanmax(abs(diff))
def coin_refits():
    init();jobs=[(a,b,c,'EVOLUTION') for a in [2025,2020,2015] for b in REG for c in range(3)]+[(a,'PRICE',0,'SWING') for a in [2015,2020,2025]];result={};dev=[]
    with ProcessPoolExecutor(5,initializer=init) as ex:
        for (a,b,c,n),(pred,d) in zip(jobs,ex.map(cw,jobs)):
            v=result.setdefault(f'{n} {b} {c}',np.full(C['Y'].shape,np.nan,'f'));v[:,(yr>=a)&(yr<a+5)]=pred;dev.append(d)
    np.savez_compressed('coin_refits.npz',dev=dev,**result)
if __name__=='__main__' and sys.argv[1]=='coins':coin_refits()

def checkdiff(a,b):
    assert np.array_equal(np.isnan(a),np.isnan(b)),(a.shape,b.shape,np.sum(np.isnan(a)!=np.isnan(b)))
    return float(np.nanmax(abs(a-b)))
def rawcheck(date):
    import data13 as d
    from unittest.mock import patch
    t=pd.Timestamp(date);cal=days[days<=t];french_r,bill=us();french_r=french_r.loc[:t];mk=french_r.pop('US');assert cal.equals(mk.index)
    bill=np.log1p(bill.loc[:t]);assert checkdiff(rf[:len(cal)],bill.values)==0
    h,f,ya,rc=d.parse_h15_series,d.parse_fred,d.parse_yahoo_close,pd.read_csv
    def limit(path,*a,**kw):
        q=rc(path,*a,**kw)
        if 'shiller' in str(path):q=q[pd.to_datetime(q.Date)+pd.offsets.MonthEnd(0)<=t]
        return q
    with patch.object(d,'parse_h15_series',lambda keys:{k:v.loc[:t] for k,v in h(keys).items()}),patch.object(d,'parse_fred',lambda n:f(n).loc[:t]),patch.object(d,'parse_yahoo_close',lambda n:ya(n).loc[:t]),patch.object(pd,'read_csv',limit):
        M=d.build_causal_macro(cal,bill,mk)
    B=d.wide(french_r,mk);q=np.load(R12/'shares12.npz');od={'macro':checkdiff(M,np.load(ROOT/'macro13.npy')[:len(cal)]),'structure':checkdiff(B.astype('f'),q['X'][0,:len(cal),13:])};del q
    series=[mk,*[v for k,v in french_r.items()]];returns=list(series)
    for code in ('Developed','Europe','Japan','Asia_Pacific_ex_Japan','North_America'):
        a=french(code+'_3_Factors_Daily').loc[:t];z=np.log1p(a['Mkt-RF']+a.RF).dropna();series.append(z);returns.append(z.cumsum().reindex(cal,method='ffill').diff())
    for code in names[55:]:
        if code=='MSCI World':
            v=json.load(open(D/'msci_world.json'))['chart']['result'][0];p=pd.Series(v['indicators']['quote'][0]['close'],pd.to_datetime(v['timestamp'],unit='s').normalize()).dropna();p=p[~p.index.duplicated(keep='last')]
        else:p=ya('country_'+code+'.json').dropna()
        p=p.loc[:t];z=np.log(p).reindex(cal,method='ffill').diff() if len(p) else pd.Series(np.nan,index=cal);series.append(z);returns.append(z)
    select=wk<len(cal);ix=wk[select];xx=np.full_like(X,np.nan);yy=np.full_like(Y,np.nan);future_errors=[]
    for a,r in enumerate(series):
        r=r.dropna(); assert np.array_equal(returns[a].reindex(cal).values,R[a,:len(cal)],equal_nan=True),names[a]
        if not len(r):
            if a<55:xx[a,select,27:]=M[ix]
            continue
        pos=r.index.get_indexer(cal[ix]);valid=pos>=0;k=ix[valid];p=pos[valid];o=d.own(r)[p];struct=B[k-int(55<=a<70)];block=np.c_[o,struct,M[k]]
        if a>=55:
            block[~np.isfinite(o).all(1)]=np.nan
        else:xx[a,select,27:]=M[ix]
        xx[a,np.where(valid)[0]]=block
        lp=r.cumsum();lo=lp.shift(-1)[::-1].rolling(63).min()[::-1];yy[a,np.where(valid)[0]]=np.where(lo.isna(),np.nan,(lo-lp<=np.log(.9)).astype(float))[p]
        if a<50:future_errors.extend(np.flatnonzero(np.isnan(yy[a])&np.isfinite(Y[a])&(wk+63<len(cal))).tolist())
    od['weekly']=checkdiff(X[:,select],xx[:,select]);ok=np.isfinite(yy);od['targets']=checkdiff(Y[ok],yy[ok]);od['unresolved_US']=len(future_errors);print(date,od,flush=True)
    if date!=END:
        X[:]=xx;Y[:]=yy;year=t.year//5*5
        for k in ['DENSE','EVOLUTION']:
            pred,te=refit(year,'JOINT',0,k,False);mask=select[te];a=pred[:,mask];b=F[k,'JOINT',0][:,te][:,mask];od[k]=[int(np.isfinite(a).sum()),checkdiff(a,b)];print(date,k,od[k],flush=True)
    return od
if __name__=='__main__' and sys.argv[1]=='raw':
    rec={}
    for cut in [END,'1989-12-29','2007-10-31']:
        init();rec[cut]=rawcheck(cut);dump('rawcheck.json',rec)

def prepare():
    global S,rate,usual,panels,valid
    init();S={'SWING':F['SWING','PRICE',0].astype(float)}
    for g in REG:
        S['LOGIT '+g]=F['LOGIT',g,0].astype(float)
        for k in NET:S[k+' '+g]=sum(F[k,g,r].astype(float) for r in range(3))/3
        S['COMMITTEE '+g]=sum(S[k+' '+g] for k in NET)/len(NET)
    rate={str(c):float(Y[fit_idx(c,'JOINT')].mean()) for c in CUT};usual=np.array([rate.get(str(y//5*5),np.nan) for y in yr]);valid=np.isfinite(X).all(2)&np.isfinite(Y)
    panels={'fresh':np.where(group=='fresh_country')[0],'round12':np.arange(1,55),'late':np.where(group=='late_country')[0],'msci':np.where(group=='msci_world')[0]}
def schedule(i,key):
    j=np.where((yr>=1990)&np.isfinite(S[key][i]))[0];target=np.minimum(usual[j]/expit(S[key][i,j]),1);cur=target[0];held=[]
    for x in target:
        if abs(x-cur)>=.2-1e-9:cur=x
        held.append(cur)
    t=np.arange(wk[j[0]]+2,len(days));return np.array(held)[np.searchsorted(wk[j]+2,t,'right')-1],np.expm1(R[i,t]),np.expm1(rf[t])
def money(pick):
    keys=['SWING','EVOLUTION JOINT','EVOLUTION PRICE','EVOLUTION MACRO','COMMITTEE JOINT','LOGIT JOINT'];result={};extra={}
    for key in keys:
        paths=[]
        for i in pick:
            cand=[schedule(i,k) for k in keys];n=min(len(a) for a,_,_ in cand);a,b,c=cand[keys.index(key)];assert np.isfinite(b[-n:]).all();paths.append((a[-n:],b[-n:],c[-n:]))
        lengths=[len(a) for a,b,c in paths];offsets=np.arange(0,max(lengths)-126,5);nc=sum(offsets<min(lengths)-126);data=[];null=[]
        for a,b,c in paths:
            n=len(a);base=a.mean();idx=np.r_[0,63+offsets%(n-126)];roll=np.concatenate([a,a]);cuts=np.lib.stride_tricks.sliding_window_view(roll,n);dd=[]
            for i in range(0,len(idx),32):
                w=cuts[n-idx[i:i+32]]
                if i==0:w=np.vstack([np.ones(n),np.full(n,base),w])
                pnl=np.log1p(c+w*(b-c));pnl[:,1:]-=.0005*np.abs(np.diff(w,axis=1));g=np.cumsum(pnl,axis=1)
                if i==0:g1,gc,ga=g[:3,-1]
                dd.extend(np.min(g-np.maximum.accumulate(g.clip(min=0),axis=1),axis=1))
            d1,dc,da=dd[:3];null.append(dd[3:]);data.append([base,d1,dc,da,g1,gc,ga,np.sum(abs(np.diff(a))>1e-9),gc*252/n,ga*252/n])
        share,d1,dc,da,g1,gc,ga,trades,ac,aa=np.mean(data,axis=0);arr=np.mean(null,axis=0);p=lambda z:(1+np.sum(z>=da-1e-12))/(len(z)+1)
        result[key]=dict(series=len(pick),mean_share=share,max_fall_pct=np.expm1(da),max_fall_held_pct=np.expm1(d1),max_fall_constant_pct=np.expm1(dc),max_fall_shifted_pct=np.expm1(arr.mean()),p_fall_primary=p(arr),p_fall_common_shifts=p(arr[:nc]),n_shifts_primary=len(arr),n_shifts_common=nc,log_growth=ga,log_growth_held=g1,log_growth_constant=gc,growth_beats_or_equals_constant=bool(ga>=gc),mean_trades=trades)
        extra[key]=dict(annualized=aa,annual_constant=ac,common_fall=np.expm1(arr[:nc].mean()));print(len(pick),key,ga,p(arr[:nc]),flush=True)
    return result,extra
if __name__=='__main__' and sys.argv[1]=='money':
    prepare();dump('money.json',{k:money(panels[k]) for k in ['fresh','round12']})

def controls():
    out={}
    for tag,a,b in [('val',1960,1990),('test',1990,2027)]:
        old=pd.read_pickle(R12/f'forecasts12-{tag}.pkl');n=len(old['weeks']);assert np.array_equal(old['weeks'],wk[:n]);k=(yr[:n]>=a)&(yr[:n]<b)
        for (m,g,i),vals in F.items():
            if g=='PRICE':out[f'{m}|{i}|{a}-{b-1}']=checkdiff(old['F'][m,i][:,k],vals[:55,:n][:,k])
    return out
def bits(y,z):return np.logaddexp(0,(1-2*y)*z).mean()/np.log(2)
def val():
    i,j=np.where(valid[:50]&(yr>=1960)&(known<1990));y=Y[i,j].astype(float);b=S['SWING'][i,j];scores={}
    for k,f in S.items():
        z=f[i,j];de={}
        for t in (196,197,198):
            a=yr[j]//10==t;de[str(t)]=bits(y[a],b[a])-bits(y[a],z[a])
        scores[k]=dict(gain_bits=bits(y,b)-bits(y,z),auc=auc(y,z),decades=de)
    best={g:max(NET,key=lambda k:scores[k+' '+g]['gain_bits']) for g in REG};return dict(cases=len(y),collapses=y.mean(),swing_bits=bits(y,b),candidate=best['JOINT'],best=best,models=scores)
def vs(a,b,x,y):
    d=x-y;left=(1+sum(d<=0))/(len(d)+1);right=(1+sum(d>=0))/(len(d)+1)
    return dict(gain_over_swing=a-b,gain_ci95=np.quantile(d,[.025,.975]),p_one_sided=left,p_two_sided=min(1.,2*min(left,right)))
def detection(y,Z,t,paired=False):
    n=len(np.unique(t));idx=np.random.default_rng(13).integers(n,size=(2000,n));w=np.array([np.bincount(r,minlength=n) for r in idx]);out={};boot={};first=next(iter(Z))
    for k,z in Z.items():
        assert np.isfinite(z).all();a=auc(y,z);grouped=pd.qcut(z,4000,labels=False,duplicates='drop');b=draws(y,grouped,t,w);boot[k]=b;out[k]=dict(auc=a,ci95=np.quantile(b,[.025,.975]),p_chance=(1+sum(b<=.5))/2001)
        if k!=first:out[k].update(vs(a,out[first]['auc'],b,boot[first]))
    if not paired:return out
    J='EVOLUTION JOINT';compare={}
    for k in ('EVOLUTION PRICE','EVOLUTION MACRO'):
        compare[k]={v:out[J][v] for v in ['auc','ci95','p_chance']}|vs(out[J]['auc'],out[k]['auc'],boot[J],boot[k])
    return out,compare
def panel(tag,moneyfile):
    ids=panels[tag];i,j=np.where(valid&(yr>=1990)&np.isin(np.arange(len(X)),ids)[:,None]);y=Y[i,j].astype(float);Z={k:z[i,j] for k,z in S.items()};d,delta=detection(y,Z,yr[j],True);J='EVOLUTION JOINT'
    for k,z in Z.items():
        per={}
        if k in ['SWING',J,'EVOLUTION PRICE','EVOLUTION MACRO']:
            for m in ids:
                h=i==m
                if 0<y[h].mean()<1:per[names[m]]=auc(y[h],z[h])
        d[k].update(series=per,gain_bits=bits(y,Z['SWING'])-bits(y,z))
    title={'fresh':'FRESH COUNTRIES','round12':'THE 54 SERIES OF ROUND 12','late':'LATE COUNTRIES','msci':'MSCI WORLD'}[tag];o=dict(label=title,series=names[ids].tolist(),cases=len(y),collapses=y.mean(),detection=d,joint_minus=delta)
    if tag in moneyfile:o.update(protection=moneyfile[tag][0],days=[str(days[wk[yr>=1990][0]+1].date()),END])
    if tag=='fresh' and tag in moneyfile:
        q=o['protection'][J];a=d[J]['p_two_sided'];b=q['p_fall_common_shifts'];h=[min(1,max(k,2*min(a,b))) for k in [a,b]];gr=q['growth_beats_or_equals_constant'];o['primary']=dict(candidate=J,detection_p=a,protection_p=b,holm=h,growth_not_lower=gr,detection=bool(h[0]<.05 and d[J]['gain_over_swing']>0),protection=bool(h[1]<.05 and gr))
    return o
def peaks():
    windows=[('1973','1973-01','1974-12'),('1987','1987-08','1987-12'),('1998','1998-07','1998-10'),('2000 to 2002','2000-01','2002-12'),('2008','2007-07','2009-06'),('2011','2011-04','2011-12'),('2020','2020-01-15','2020-05'),('2022','2021-11','2022-12')];out={};details={};models=['SWING','LOGIT MACRO']+[m+' '+g for m in ['EVOLUTION','COMMITTEE'] for g in REG]
    for n,(tag,start,end) in enumerate(windows):
        for i in [0 if n<2 else 50,70]:
            prices=pd.Series(np.nan_to_num(R[i]).cumsum(),days).loc[start:end];hi=days.get_loc(prices.idxmax());lo=days.get_loc(prices.iloc[prices.argmax()+1:].idxmin());j=wk.searchsorted(hi,'right')-1;rows=wk.searchsorted(np.arange(hi-252,hi+1,5),'right')-1
            if i==70 and not np.isfinite(S['SWING'][i,j]):continue
            ratio={k:expit(S[k][i])/usual for k in models};r=np.cumsum(R[i,hi+1:hi+64]);info=dict(series=names[i],high=str(days[hi].date()),low=str(days[lo].date()),depth=np.expm1(prices.min()-prices.max()) if prices.argmin()>prices.argmax() else np.expm1(prices.iloc[prices.argmax()+1:].min()-prices.max()),at_high={k:v[j] for k,v in ratio.items()},year_before_mean={k:v[rows].mean() for k,v in ratio.items()});details[tag+' '+names[i]]=dict(info=info,signal_date=str(days[wk[j]].date()),actual63=np.expm1(r.min()),usual=usual[j],own_full_rate=Y[i,valid[i]].mean(),own_test_rate=Y[i,valid[i]&(yr>=1990)].mean(),signal_y=Y[i,j]);
            if i!=70:out[tag]=info
    return out,details
def nfci():
    q=pd.read_csv(D/'nfci.csv');n=pd.Series(q.NFCI.values,pd.to_datetime(q.Friday_of_Week)+pd.Timedelta(7,'D')).sort_index().reindex(days[wk],method='ffill');tab=np.dstack((X[:,:,[0,7,8]],np.broadcast_to(n.values,Y.shape)));good=valid&np.isfinite(tab).all(-1);Z={k:np.full(Y.shape,np.nan) for k in ['SWING','SWING + NFCI']}
    for c in CUT[6:]:
        tr=good&(known<c)&(np.arange(len(X))[:,None]<50);te=good&(yr>=c)&(yr<c+5);u=tab[tr];v=((tab-u.mean(0))/u.std(0)).clip(-5,5)
        for j,k in enumerate(Z,3):
            b=ridge(v[tr][:,:j],Y[tr]);Z[k][te]=v[te][:,:j]@b[:-1]+b[-1]
    i,j=np.where(good&(yr>=1990)&(group[:,None]=='fresh_country'));return dict(cases=len(j),detection=detection(Y[i,j].astype(float),{k:v[i,j] for k,v in Z.items()},yr[j]))
def weights():
    values={};dev={}
    for c in CUT:
        i,j,_,_,b=standard(c,'JOINT');w=ridge(b[i,j],Y[i,j]);values[str(c)]=w.tolist();dev[str(c)]=np.max(abs(w-meta['info'][f'LOGIT|JOINT|{c}|0']['weights']))
    return values,dev
def check(a,b):
    new=json.loads(json.dumps(a,default=enc,allow_nan=False));stats=dict(leaves=0,numeric=0,worst=0.,mismatch={})
    def walk(v,w,k):
        if isinstance(v,dict):
            for key in v.keys()|w.keys():
                if key not in v or key not in w:stats['mismatch'][k+'/'+key]='missing'
                else:walk(v[key],w[key],k+'/'+key)
        elif isinstance(v,list):
            assert len(v)==len(w)
            for l,(x,y) in enumerate(zip(v,w)):walk(x,y,k+'/'+str(l))
        else:
            stats['leaves']+=1
            if type(v) in (float,int):
                err=abs(v-w);stats['numeric']+=1;stats['worst']=max(stats['worst'],err)
                if err>1e-10:stats['mismatch'][k]=[v,w]
            elif v!=w:stats['mismatch'][k]=[v,w]
    walk(new,b,'');return stats
if __name__=='__main__' and sys.argv[1]=='equity':
    prepare();v=val();ctl=controls();p,diagnostics=peaks();w,dev=weights();moneyfile=json.load(open('money.json')) if Path('money.json').exists() else sys.exit('run money first');t=dict(validation=v,usual=rate,highs=p,inputs_logit_joint=w,seconds=meta['seconds']);
    for k in panels:t[k]=panel(k,moneyfile);print(k,t[k]['cases'],flush=True)
    for k,x in [('control',ctl),('val',v),('test',t)]:print(k,str(check(x,json.load(open(ROOT/(k+'13.json')))))[:600],flush=True)
    dump('equity.json',dict(control13=ctl,val13=v,test13=t,nfci=nfci(),peaks=diagnostics,weight_errors=dev))

def coin_raw():
    import data13 as d
    from decimal import Decimal
    src=json.load(open('../../round11/data/coins.json'),parse_float=Decimal);excluded=set('USDC TUSD PAX BUSD USDP FDUSD DAI SUSD USDS USDSB UST USTC USD1 USDE XUSD BFUSD RLUSD AEUR EURI EUR GBP AUD TRY BRL RUB UAH NGN ZAR JPY BIDR IDRT BVND BKRW VAI EURS USDSOLD PYUSD U USDD GUSD LUSD FRAX KGST RWUSD USDEB WNXM PAXG XAUT WBTC WBETH BNSOL BTCB BETH WSTETH CBBTC WAXL_ BCC BCHABC BCHSV'.split());base={k[:-4] for k in src};cal=pd.bdate_range('2017-08-17','2026-12-23');main='BTC ETH LTC XRP BCH XLM'.split();raw={};log={};raw_records={}
    for key in main+[k[:-4] for k in src if k[:-4] not in main]:
        if key in excluded or any(key.endswith(a) and (key[:-len(a)] in base or key==a) for a in ('UP','DOWN','BEAR','BULL')):continue
        a=src[key+'USDT'];p=pd.Series([Decimal(x) for x in a['close']],pd.to_datetime(a['days']));p=p[p>0];p=p[~p.index.duplicated(keep='last')];v=np.log(p.astype(float));breaks=np.where((v.index.to_series().diff().dt.days>=3)&(abs(v.diff())>np.log(3)))[0]
        for j,part in enumerate(np.split(np.arange(len(p)),breaks)):
            if key not in main and len(part)<380:continue
            name=key if j==0 else f'{key}#{j+1}';ss=p.iloc[part];raw_records[name]=ss;tc=cal[(cal>=ss.index[0])&(cal<=ss.index[-1])];raw[name]=ss.reindex(tc,method='ffill');log[name]=np.log(raw[name].astype(float))*(np.log(.9)/np.log(.7))
    wc_trunc={}
    for cut in [str(days[wk[yr==y][-1]].date()) for y in (2022,2024)]:
        take=[k for k in log if k in main or len(raw_records[k].loc[:cut])>=380]
        panel=pd.DataFrame({k:log[k].loc[:cut] for k in take},index=cal[cal<=cut]);btc=panel.BTC.diff();others=panel.iloc[:,1:].diff();others.columns='Banks Steel Autos Mach BldMt Food Util Drugs Hshld'.split()+[f'X{i}' for i in range(len(others.columns)-9)];start=others.count(axis=1).ge(20).idxmax();wc_cut=d.wide(others.loc[start:],btc.loc[start:].fillna(0));wc_trunc[cut]=(panel.shape[1],start,wc_cut[-1])
    P=pd.DataFrame(log,index=cal);R0=P.diff();others=R0.iloc[:,1:].copy();others.columns='Banks Steel Autos Mach BldMt Food Util Drugs Hshld'.split()+[f'X{i}' for i in range(len(others.columns)-9)];start=others.count(axis=1).ge(20).idxmax();wc=pd.DataFrame(d.wide(others.loc[start:],R0.BTC.loc[start:].fillna(0)),index=cal[cal>=start]);wc[[11,12]]=standard(2015,'PRICE')[2][[24,25]];first=wc.dropna().index[0];M=np.load('../macro13.npy');ix=days[wk];use=[];diffs=[];short=0;ties=0;err=0;after=0;yn=0
    first_20_252=others.rolling(252).count().eq(252).sum(axis=1).ge(20).idxmax()
    wc_trunc={cut:dict(n=n,start=str(st.date()),max_change=float(np.nanmax(abs((wc.loc[cut].values-vec)[np.r_[0:11,13]])))) for cut,(n,st,vec) in wc_trunc.items()}
    for k in P:
        r=R0[k].dropna();pos=r.index.get_indexer(ix);mask=(pos>=0)&(yr>=2018);rows=np.flatnonzero(mask);ip=pos[mask];xx=np.column_stack([d.own(r)[ip],wc.reindex(ix[mask]).values,M[wk[mask]]]).astype('f');good=np.isfinite(xx).all(1)
        if not good.any():continue
        i=len(use);use.append(k);assert k==C['names'][i];assert np.array_equal(np.where(np.isfinite(C['X'][i]).all(1))[0],rows[good]);err=max(err,checkdiff(C['X'][i,rows[good]],xx[good]));lp=r.cumsum().to_numpy();rawp=raw[k].loc[r.index].values;ended=r.index[-1]<cal[-1];yy=np.full(len(ix),np.nan)
        for w,t,g in zip(rows,ip,good):
            if t==len(r)-1 or (not ended and t+63>=len(r)):continue
            yy[w]=float(lp[t+1:t+64].min()-lp[t]<=np.log(.9))
            if not g:continue
            yn+=1;short+=int(t+63>=len(r));after+=int(r.index[min(t+63,len(r)-1)]>days[-1]);lo=min(rawp[t+1:t+64]);exact=10*lo<=7*rawp[t];ties+=int(10*lo==7*rawp[t]);
            if exact!=yy[w]:diffs.append([k,str(ix[w].date()),str(rawp[t]),str(lo),yy[w],bool(exact)])
        assert checkdiff(yy,C['Y'][i])==0
    a,j=np.where(np.isfinite(C['X']).all(2)&np.isfinite(C['Y']));assert yn==len(a);return dict(first_20_252=str(first_20_252.date()),wc_truncation=wc_trunc,raw_panel=len(P.columns),any_features=len(use),scored=len(np.unique(a)),cases=len(a),short=short,after_end=after,ties=ties,decimal_disagreements=diffs,WC_start=str(start.date()),WC_first=str(first.date()),first_week=str(ix[j.min()].date()),last_week=str(ix[j.max()].date()),n_weeks=len(np.unique(j)),cases_by_refit={str(c):np.sum((yr[j]>=c)&(yr[j]<c+5)) for c in CUT[-3:]},max_input_diff=err)
if __name__=='__main__' and sys.argv[1]=='coinraw':
    init();ans=coin_raw();print(str(ans)[:800]);dump('coinraw.json',ans)

def calendar():
    import data13 as d
    summary={};native=[];scores={k:[] for k in ['SWING','EVOLUTION JOINT','EVOLUTION PRICE']};trades=0;closed=0
    for i in range(55,70):
        p=d.parse_yahoo_close('country_'+names[i]+'.json').dropna();t=days[wk];j=np.flatnonzero(valid[i]&(yr>=1990));u=t[j];idx=p.index.searchsorted(u,'right')-1;last=p.index.searchsorted(days[wk[j]+63],'right')-1;span=last-idx;open_=p.index[idx]==u;enough=p.index[idx+63]<=days[-1];orig=Y[i,j];actual=np.array([p.values[a+1:a+64].min()<=.9*p.values[a] for a in idx]);flip=actual!=orig;nonus=p.loc['1990':END].index.difference(days);q=schedule(i,'EVOLUTION JOINT')[0];exec_days=days[len(days)-len(q)-1:-1][1:][np.diff(q)!=0];mid=~exec_days.isin(p.index)
        summary[names[i]]=dict(cases=len(j),dated_closed=sum(~open_),nonUS_sessions=len(nonus),min_sessions=min(span),max_sessions=max(span),not63=sum(span!=63),flips=sum(flip),comparable=sum(enough&open_),open_flips=sum(flip&open_&enough),trades=len(mid),closed_trades=sum(mid),contiguous=bool(np.all(np.diff(np.flatnonzero(np.isfinite(R[i])))==1)))
        if i in panels['fresh']:
            h=enough&open_;native.extend(actual[h]);trades+=len(mid);closed+=sum(mid)
            for k in scores:scores[k].extend(S[k][i,j[h]])
    return dict(detail=summary,fresh={k:int(sum(summary[names[i]][k] for i in panels['fresh'])) for k in ['cases','dated_closed','nonUS_sessions','not63','flips','comparable','open_flips','trades','closed_trades']},fresh_native_same_open_dates_auc={k:auc(np.array(native),np.array(a)) for k,a in scores.items()})
def provenance():
    def sha(p):
        with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
    def stamp(p):return dt.datetime.fromtimestamp(p.stat().st_mtime).astimezone().isoformat(timespec='seconds')
    lines=[]
    for l in (ROOT/'HASHES.txt').read_text().splitlines():
        if l.startswith('---'):continue
        t,h,name=l.split()[:3];p=ROOT/name;original=ROOT/'before-fix'/p.name
        if sha(p)!=h and original.exists():p=original
        lines.append(dict(path=str(p),date=t,mtime=stamp(p),matches=sha(p)==h))
    unread={p.name:[stamp(p),sha(p)] for p in (ROOT/'before-fix/UNREAD').iterdir()};raw={}
    for line in (ROOT/'INPUT-HASHES.txt').read_text().splitlines():
        h,size,name=line.split();p=D/name;raw[name]=p.exists() and p.stat().st_size==int(size) and sha(p)==h
    old=np.load(ROOT/'before-fix/shares13-first.npz');q=np.load(R12/'shares12.npz');a=old['X'][:55,:,:27];b=q['X'];difference=dict(mask_differences=np.sum(np.isfinite(a)!=np.isfinite(b)),changed_finite=np.sum(np.isfinite(a)&np.isfinite(b)&(a!=b)))
    return dict(seals=lines,unread=unread,raw=raw,first_before_fix=difference,stepA=[stamp(A),sha(A)])
def other():
    import data13 as d
    first=[];spans=[];V={}
    for i in range(50):
        positions=np.flatnonzero(np.isfinite(R[i]));p=positions.searchsorted(wk);avail=np.where(valid[i])[0];ends=positions[p[avail]+63];lag=ends-wk[avail]-63
        if lag.max()>0:spans.append([names[i],sum(lag>0),lag.max()])
        for c in CUT:
            wrong=(known[avail]<c)&(days[ends].year>=c)
            if wrong.any():first.append([names[i],c,sum(wrong)])
    h=d.parse_h15_series({'RIFSGFSM03_N.M','RIMLPBAAR_N.M','RIFLGFCY10_N.M','RIFLGFCY10_N.B','RIFSGFSM03_N.B','RIFLGFCY02_N.B','RIFLGFCY01_N.B','RIFLGFCY03_N.B'})
    h.update({k:d.parse_fred(k) for k in ['DAAA','DBAA']});h['TNX']=d.parse_yahoo_close('rate_TNX.json').dropna()
    for k,a in h.items():V[k]=[str(a.index[0].date()),str(a.index[-1].date())]
    daily=lambda v:v.reindex(v.index.union(days)).ffill(limit=10).reindex(days).shift(1)
    paired=(daily(h['DAAA'])+daily(h['DBAA'])).notna();both=paired[paired.idxmax():];return dict(US_cases_past_cut=first,US_lags=spans,sources=V,first_pair=str(both.index[0].date()),missing_after=sum(~both))
if __name__=='__main__' and sys.argv[1]=='audit':
    prepare();p=provenance();cl=calendar();o=other();dump('audit.json',dict(provenance=p,calendar=cl,checks=o));print(cl['fresh'],cl['fresh_native_same_open_dates_auc'],o);print([a for a in p['seals'] if not a['matches']],p['unread'],p['first_before_fix']);print([k for k,v in p['raw'].items() if not v]);

def plastic_lag():
    # Replay numpy sampling positions only. Optimizer/replacement uses torch, not this generator.
    lag={}
    for g in REG:
        v=np.isfinite(X[:50,:,REG[g]]).all(2)&np.isfinite(Y[:50]);clock,asset=np.nonzero(v.T);start=np.searchsorted(clock,np.arange(len(wk)+1));end=np.zeros_like(asset)
        for i in range(50):
            good=np.flatnonzero(np.isfinite(R[i]));sel=asset==i;end[sel]=good[good.searchsorted(wk[clock[sel]])+63]
        excess=end-wk[clock]-65;idx=np.where(excess>0)[0];mature=np.searchsorted(wk,end);obs=[]
        for seed in range(3):
            rng=np.random.default_rng(20261225+77*seed+{'PRICE':0,'JOINT':100000,'MACRO':200000}[g]);seen=set();hits=0
            for k in range(52,mature[idx].max()-13):
                if start[k+1]<500:continue
                for _ in range(4):
                    for lower,num in [(start[k-52],96),(0,160)]:
                        draw=rng.integers(lower,start[k+1],(4,num));late=draw[mature[draw]>k+13];hits+=late.size;seen.update(late.ravel())
            obs.append({'cases':len(seen),'draws':hits,'latest_end':str(days[end[list(seen)].max()].date())})
        lag[g]=dict(eligible=len(idx),latest_end=str(days[end[idx].max()].date()),by_seed=obs)
    return lag

def native_validation():
    # Post-blind supplementary: apply the same maturity restriction to the last validation observations.
    r,b=us();common=pd.concat([internal(r),econ(r,b)],axis=1,ignore_index=True);T=pd.concat([native(v.dropna().cumsum(),common,k) for k,v in r.items()]);yr0=1985;tr=T[T.end.dt.year<yr0];ev=T[(T.index.year>=1985)&(T.index.year<1990)&(T.end.dt.year>=1990)];x=tr.iloc[:,:41].to_numpy(float);u=ev.iloc[:,:41].to_numpy(float);mu=x.mean(0);sd=x.std(0).clip(min=1e-6);x=((x-mu)/sd).clip(-5,5);u=((u-mu)/sd).clip(-5,5);y=tr.y.to_numpy();test=ev.y.to_numpy();forecasts={}
    for name,ids in {'SWING':np.arange(3),'PRICE':np.arange(27),'MACRO':np.r_[0:3,27:41],'JOINT':np.arange(41)}.items():
        b=np.ascontiguousarray(x[:,ids]);v=u[:,ids];forecasts['LOGIT_'+name if name!='SWING' else name]=logit(b,y,v)
        if name!='SWING':
            forecasts['DYNAMIC_'+name]=neural(b,y,v,yr0,True)
            if name!='MACRO':forecasts['FIXED_'+name]=neural(b,y,v,yr0,False)
    old=json.load(open(A));n=old['validation'][0];return dict(n=n-len(test),removed=len(test),bits={k:(n*old['scores'][k]['bits']-bits(test,z)*len(test))/(n-len(test)) for k,z in forecasts.items()})
def native_peaks():
    a=json.load(open('equity.json'))['peaks'];f=french('Developed_3_Factors_Daily');market=us()[0].US.cumsum();world=np.log1p(f['Mkt-RF']+f.RF).dropna().cumsum();ms=json.load(open('../data/msci_world.json'))['chart']['result'][0];ms=pd.Series(np.log(np.array(ms['indicators']['quote'][0]['close'],float)),pd.to_datetime(ms['timestamp'],unit='s').normalize()).dropna();ms=ms[~ms.index.duplicated(keep='last')];o={}
    for k,b in a.items():
        z={'Market':market,'World':world,'MSCI World':ms}[b['info']['series']];p=z.loc[b['info']['high']:].iloc[:64];o[k]=np.expm1(p.iloc[1:].min()-p.iloc[0])
    return o
if __name__=='__main__' and sys.argv[1]=='supplement':
    prepare();supp=dict(maturity=plastic_lag(),native_validation=native_validation(),native_peaks=native_peaks());print(supp);dump('supplement.json',supp)

def coin_score():
    z=np.load('coin_refits.npz');i,j=np.where(np.isfinite(C['X']).all(2)&np.isfinite(C['Y']));a={'SWING':z['SWING PRICE 0'][i,j].astype(float)}
    for g in REG:a['EVOLUTION '+g]=sum(z[f'EVOLUTION {g} {s}'][i,j].astype(float) for s in range(3))/3
    y=C['Y'][i,j].astype(float);bt=C['names'][i]=='BTC';block=yr[j]*4+(days[wk[j]].month.values-1)//3;weeks=np.unique(j);bins=[np.flatnonzero(j==w) for w in weeks];valid_bins=[k for k in bins if len(k)>20 and .05<y[k].mean()<.95];mean=lambda x:np.array([np.mean(x[k]) for k in bins]);my=mean(y)
    results=dict(coins=len(np.unique(i)),cases=len(y),collapses=y.mean(),detection=detection(y,a,block),across_weeks={k:np.corrcoef(mean(x),my)[0,1] for k,x in a.items()},within_weeks={k:np.mean([auc(y[b],x[b]) for b in valid_bins]) for k,x in a.items()},bitcoin=dict(weeks=int(bt.sum()),collapses=y[bt].mean(),auc={k:auc(y[bt],x[bt]) for k,x in a.items()}))
    corrected=y.copy();changes=json.load(open('coinraw.json'))['decimal_disagreements']
    for name,day,_,_,_,out in changes:corrected[(C['names'][i]==name)&(days[wk[j]]==day)]=int(out)
    return dict(deviation=z['dev'].max(),coins=results),dict(individual_deviations=z['dev'],valid_bins=len(valid_bins),btc_range=[str(days[wk[j[bt].min()]].date()),str(days[wk[j[bt].max()]].date())],exact_rate=corrected.mean(),exact_auc={k:auc(corrected,x) for k,x in a.items()})
def aggregate():
    init();read=lambda k:json.load(open(k+'.json'));body=read('equity');later,extra=coin_score();later['nfci']=body.pop('nfci');body['later13']=later;body['stepA']=json.load(open(A));body['audit']=read('audit')|read('supplement')|dict(raw_truncation=read('rawcheck'),coins=read('coinraw')|extra,money={k:t[1] for k,t in read('money').items()});body['verification']={k:check(body[k],read('../'+k)) for k in ['val13','test13','control13','later13']};body['note']='Stored forecast evaluation; seconds is metadata checked against forecasts13.pkl, not remeasured. Truncation tests and exact EVOLUTION/DENSE replays use original neural kernels; all scoring and Step A are independent.';print(body['verification']);print(extra);dump('recalc13.json',body);assert all(not v['mismatch'] for v in body['verification'].values());assert len(body['audit']['raw_truncation'])==3
if __name__=='__main__' and sys.argv[1]=='B':aggregate()
