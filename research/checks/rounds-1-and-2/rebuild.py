"""Independent protocol reconstruction. No use of study modules or outputs."""
from pathlib import Path
import json, math
import pandas as pd, numpy as np
from scipy.special import expit
from scipy.stats import norm, wilcoxon, rankdata
HERE=Path(__file__).resolve().parent
cut=pd.Timestamp('2021-06-30'); day=pd.Timedelta(days=1)
def read(f): return json.loads((HERE.parent/(f+'.json')).read_text())
def df(f):
    z=read(f)
    if isinstance(z,list): d=pd.DataFrame(z).set_index([pd.to_datetime([i['time'][:10] for i in z])])
    else:
        d=pd.DataFrame.from_dict(z,orient='index'); d.index=pd.to_datetime(d.index)
        if 'round2' in f:d.columns=['open','high','low','close']
    d=d.sort_index();assert (d.index.to_series().diff().dropna()==day).all(); return d

def candles(f,poison):
    x=df(f)[['open','high','low','close']].astype(float)
    if poison:
        n=sum(x.index>cut);r=np.random.default_rng(42).uniform(50,300,(n,1)); x.loc[x.index>cut]=r*np.array([[1,1.3,.65,1.1]])
    x['v']=(.5*np.log(x.high/x.low)**2-(2*np.log(2)-1)*np.log(x.close/x.open)**2).clip(lower=1e-10)
    return x

def ols(X,y,h,start,w,smear=False):
    X=np.ascontiguousarray(np.column_stack([np.ones(len(y)),*X])); y=np.asarray(y);o=np.full(len(y),np.nan)
    for i in range(start,len(y)):
        a=slice(max(0,i-h+1-w),i-h+1);x=X[a]; t=y[a];ok=np.isfinite(x).all(axis=1)&np.isfinite(t);x=x[ok];t=t[ok]
        b=np.linalg.solve(x.T@x,x.T@t); o[i]=X[i]@b
        if smear:o[i]+=np.log(np.exp(t-x@b).mean())
    return o

def logit(X,y,h,start,w):
    X=np.column_stack(X);o=np.full(len(y),np.nan);y=np.asarray(y)
    for i in range(start,len(y),7):
        a=slice(max(0,i-h+1-w),i-h+1);x=X[a];t=y[a];ok=np.isfinite(x).all(axis=1)&np.isfinite(t);x=x[ok];t=t[ok]
        mu=x.mean(0);sd=x.std(0); x=np.column_stack([np.ones(len(x)),(x-mu)/sd]);b=np.zeros(x.shape[1])
        for _ in range(25):
            p=expit(x@b); step=np.linalg.solve(x.T@(x*(p*(1-p))[:,None]),x.T@(t-p));b+=step
            if np.linalg.norm(step)<1e-9:break
        o[i:i+7]=expit(b[0]+((X[i:i+7]-mu)/sd)@b[1:])
    return o

def register(out,name,idx,mask,y,p,rules,loss):
    z={'model':p,**rules}; obs=np.asarray(y)[mask]; test={k:np.asarray(t)[mask] for k,t in z.items()}
    losses=pd.DataFrame({k:loss(obs,t) for k,t in test.items()},index=idx[mask]); assert np.isfinite(losses).all().all(),name
    out[name]=losses,obs,test

def qlike(y,p): return y/p-1-np.log(y/p)
def sq(y,p):return (y-p)**2
def pin(y,p):
    d=y[:,None]-p;return np.maximum(d*[.05,.95],d*[-.95,-.05]).mean(1)

def r1(out,src,poison,w,alts):
    f={'CB':'coinbase-to-now','BS':'bitstamp-daily','raw':'coinbase-daily'}[src];x=candles('history/'+f,poison).loc[:'2022-12-31'];idx=x.index;v=x.v;r=np.log(x.close).diff();wd=(idx.weekday+1)%7;we=wd>=5
    start=idx.searchsorted('2016-07-01');m=(idx>='2016-07-01')&(idx<'2022-12-31');prefix=src+':'
    ma={str(j):v.rolling(j).mean() for j in (1,7,30)};ma['all']=v.expanding().mean()
    fac=np.ones(len(x))
    for i in range(start,len(x)):fac[i]=v.iloc[(i+1)%7:i+1:7].mean()/ma['all'].iat[i]
    for h in (1,7):
        y=v.rolling(h).mean().shift(-h); X=[np.log(ma[str(j)]) for j in (1,7,30)]
        if h==1:X.extend([wd==k for k in (5,6,0)])
        X.extend([r.rolling(j).sum().clip(upper=0) for j in (1,7)])
        p=np.exp(ols(X,np.log(y),h,150,w,True)); rules=ma.copy()
        if h==1:rules.update({k+'wd':b*fac for k,b in ma.items()});v1=p
        register(out,prefix+'V'+str(h),idx,m&(idx+day*h<='2022-12-31'),y,p,rules,qlike)
    y=r.shift(-1).to_numpy();z=y/np.sqrt(v1);pr=np.zeros((len(idx),2));q=pr.copy();qwe=q.copy()
    for i in np.flatnonzero(m):
        pr[i]=np.sqrt(v1[i])*np.nanquantile(z[max(0,i-w):i],[.05,.95]);q[i]=np.quantile(y[:i],[.05,.95]);qwe[i]=np.quantile(y[:i][we[:i]==we[i]],[.05,.95])
    register(out,prefix+'R',idx,m,y,pr,dict(all=q,weektype=qwe),pin)
    for k in ([4,3,5] if alts else [4]):
        l=pd.Series((np.abs(y)>=k/100).astype(float),index=idx); p=logit([np.log(v1)],l,1,start,w)
        base=l.shift().expanding().mean();by=l.groupby(we).transform(lambda a:a.shift().expanding().mean())
        register(out,prefix+'L'+str(k),idx,m,l,p,dict(all=base,weektype=by),sq)

def r2(out,poison,w,alts):
    x=candles('round2/bitstamp',poison).loc[:'2026-12-22'];idx=x.index;cm=df('round2/cm').reindex(idx); fees=cm.FeeTotNtv.astype(float);blocks=cm.BlkCnt.astype(float)
    if poison:
        count=sum(idx>cut);fees.loc[idx>cut]=np.arange(count)%51+500.;blocks.loc[idx>cut]=np.arange(count)%10+22
    wd=(idx.weekday+1)%7;start=idx.searchsorted('2019-01-01');v=x.v;ma={str(j):np.log(fees.rolling(j).mean()) for j in (1,7,30)}
    for h in (1,7):
        y=np.log(fees.rolling(h).mean().shift(-h));X=list(ma.values());rules=ma.copy()
        if h==1:X.extend([wd==d for d in range(1,7)]+[blocks,np.log(v.rolling(7).mean())]);rules['weekday']=ma['1'].shift(6)
        p=ols(X,y,h,start,w);m=(idx>='2019-01-01')&(idx+day*h<=idx[-1]);register(out,'F'+str(h),idx,m,y,p,rules,sq)
    for k in ([10,7,15] if alts else [10]):
        y=(x.low.rolling(7).min().shift(-7)<=x.close*(1-k/100)).astype(float);X=[np.log(v.rolling(j).mean()) for j in (7,30,90)]
        p=logit(X,y,7,start,w);rules={'all':y.shift(7).expanding().mean(),'365':y.shift(7).rolling(365).mean()}
        register(out,'S'+str(k),idx,m,y,p,rules,sq)

def difficulty(out,poison,w):
    a=read('history/anchor');b=df('history/blkcnt-to-now').BlkCnt.astype(int);b=b.loc['2016-01-01':];adj=pd.DataFrame(read('history/adjustments'),columns=['s','ht','diff','ratio']).sort_values('ht').reset_index(drop=True);adj['dt']=pd.to_datetime(adj.s,unit='s');
    if poison:
        b.loc[b.index>cut]=100+np.arange(sum(b.index>cut))%40;future=adj.dt>=cut+day;adj.loc[future,'diff']=1e10+np.arange(future.sum())*1e8;adj.loc[future,'s']+=19000;adj.loc[future,'dt']+=pd.Timedelta(seconds=19000);adj.loc[future,'ratio']=2.
    heights=(b.cumsum()+a['height']).values; dates=b.index;sec=(dates+day).as_unit('s').astype('int64').values;rows=[]
    for j in range(1,len(adj)-1):
        t=adj.iloc[j];nxt=adj.iloc[j+1];
        when=nxt['dt'];
        if when<pd.Timestamp('2016-07-01') or when>=pd.Timestamp('2023-01-01'):continue
        hist=adj[(adj['dt']<=t['dt'])&(adj['dt']>=max(pd.Timestamp('2013-01-01'),t['dt']-day*w))];k=1/max(1e-6,(1/hist.ratio).var()-1/2016)
        half=np.interp(t.ht-1008,heights,sec);prior=(t.s-half)/1008*t['diff']/adj.iloc[j-1]['diff'];
        for i in np.flatnonzero((sec>t.s)&(sec<nxt.s)&(heights>=t.ht)&(heights<t.ht+2016)):
            elapsed=sec[i]-t.s;done=heights[i]-t.ht;left=2015-done
            def change(pace):return 100*(1209600/(elapsed+left*pace)-1)
            rows.append([dates[i],when,100*(nxt['diff']/t['diff']-1),change((elapsed+k*prior)/(done+k)),0,change(600),change(elapsed/max(1,done))])
    d=pd.DataFrame(rows,columns=['date','epoch','y','model','flat','known','pace']).set_index('date'); y=d.pop('y');epochs=d.pop('epoch'); out['D']=d.sub(y,axis=0).abs().groupby(epochs).mean(),y,dict(d.items())

def run(poison=False,w=20000,alts=False,raw=False):
    out={};
    for src in (['CB','BS','raw'] if raw else ['CB','BS']):r1(out,src,poison,w,alts and src!='raw')
    r2(out,poison,w,alts); difficulty(out,poison,w); return out

def prob(x,d=False):
    if d:return wilcoxon(x,alternative='greater').pvalue
    z=x-x.mean();s=z@z+sum(2*(1-j/8)*(z[j:]@z[:-j]) for j in range(1,8));return norm.sf(x.sum()/np.sqrt(s))
def boot(x,L):
    # fixed-length, overlapping, non-wrapping moving blocks, null-centred by bootstrap expectation
    n=len(x);k,r=divmod(n,L);cs=np.r_[0.,x.cumsum()];rng=np.random.default_rng(519);s=cs[L:]-cs[:-L];s-=s.mean(); draws=s[rng.integers(len(s),size=(9999,k))].sum(1)
    if r:
        t=cs[r:]-cs[:-r];draws+=t[rng.integers(len(t),size=len(draws))]-t.mean()
    return (1+sum(draws>=x.sum()))/10000

def summary(name,d,bs=False):
    m=d.mean();t=m.iloc[1:].idxmin();diff=d.iloc[:,1:].sub(d.model,axis=0);p=max(prob(x.values,name=='D') for _,x in diff.items());gain=100*(1-m.model/m[t]);mult=12 if name[0] in 'FS' else 7
    z=dict(n=len(d),loss=m.model,best=t,rule=m[t],gain=gain,p=p,bound=min(1,p*mult))
    if bs:z['mbb']=max(boot(x.values,4 if name=='D' else 28) for _,x in diff.items())
    return z

def inspect(out):
    for name,(d,y,t) in out.items():
        best=d.mean().iloc[1:].idxmin();pr=t['model'];ref=t[best];
        if ':V' in name:f=lambda u:np.mean(abs(np.sqrt(y)-np.sqrt(u)))*100
        elif ':R' in name:f=lambda u:(np.mean((y>=u[:,0])&(y<=u[:,1])),np.mean(u[:,1]-u[:,0])*100)
        elif name.startswith('F'):f=lambda u:(np.mean(abs(np.exp(y)-np.exp(u))),np.mean(abs(y-u)))
        elif name=='D': f=lambda u:np.mean(abs(y-u))
        else:f=lambda u:(y.mean(),u.mean(),(rankdata(u)[y==1].sum()-y.sum()*(y.sum()+1)/2)/(y.sum()*(len(y)-y.sum())))
        print(name,'model / best:',f(pr),f(ref))

def tables(out,label,full):
    scores={};pairs={};loo={}
    for name,(d,y,t) in out.items():
        scores[name]=summary(name,d,full);pairs[name]=d.mean().to_dict()
        if name[0] in 'FS':
            for i,sub in d.groupby(d.index.year>=2023):scores[name+('B' if i else 'A')]=summary(name,sub)
        if full:
            for yr in d.index.year.unique():loo[name+'-'+str(yr)]=summary(name,d[d.index.year!=yr])
    for tab,suffix in [(scores,'scores'),(pairs,'rules'),(loo,'loo')]:
        if not tab:continue
        a=pd.DataFrame.from_dict(tab,orient='index');a.to_csv(HERE/(label+'-'+suffix+'.csv'))
        if suffix=='scores':print(a.to_string())

def leak(out,changed):
    for name,(d,y,t) in changed.items():
        d0,_,t0=out[name]; p=t['model'];idx=p.index if name=='D' else d.index;sel=idx<=cut;delta=[]
        for key in t:
            a,b=t0[key],t[key]
            if name=='D':a=a.loc[:cut];b=b.loc[:cut];assert a.index.equals(b.index)
            else:a=a[sel];b=b[sel]
            delta.append(np.max(np.abs(a-b)))
        print('poison',name,sum(sel),max(delta));assert max(delta)<1e-10
if __name__=='__main__':
    out=run(alts=True,raw=True);tables(out,'blind',True);inspect(out);leak(out,run(poison=True));tables(run(w=1461),'rolling',False)
