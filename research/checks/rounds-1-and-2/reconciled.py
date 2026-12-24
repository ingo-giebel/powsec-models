"""Post-unblinding: reimplement precise settings on the independent engine."""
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
        if smear:o[i]+=(t-x@b).var(ddof=len(b))/2
    return o

from sklearn.linear_model import LogisticRegression
def logit(X,y,h,start,w):
    step=1 if h==1 else 7
    X=np.column_stack(X);o=np.full(len(y),np.nan);y=np.asarray(y)
    for i in range(start,len(y),step):
        a=slice(max(0,i-h+1-w),i-h+1);x=X[a];t=y[a];ok=np.isfinite(x).all(axis=1)&np.isfinite(t);x=x[ok];t=t[ok]
        mu=x.mean(0);sd=x.std(0)
        model=LogisticRegression(alpha=1,max_iter=300).fit((x-mu)/sd,t)
        o[i:i+step]=model.predict_proba((X[i:i+step]-mu)/sd)[:,1]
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
    f={'CB':'coinbase-to-now','BS':'bitstamp-daily','raw':'coinbase-daily'}[src];x=candles('history/'+f,poison).loc[:'2022-12-31'];idx=x.index;v=x.v;r=np.log(x.close).diff();wd=(idx.day_of_week+1)%7;we=wd>=5
    start=idx.searchsorted('2016-07-01');m=(idx>='2016-07-01')&(idx<'2022-12-31');prefix=src+':'
    ma={str(j):v.rolling(j).mean() for j in (1,7,30)};ma['all']=v.expanding().mean()
    fac=np.ones(len(x))
    for i in range(start,len(x)):
        group=idx.day_of_week[:i+1]; choose=group==wd[i] if we[i] else group<5
        fac[i]=v.iloc[:i+1][choose].mean()/ma['all'].iat[i]
    for h in (1,7):
        y=v.rolling(h).mean().shift(-h); X=[np.log(ma[str(j)]) for j in (1,7,30)]
        if h==1:X.extend([wd==k for k in (5,6,0)])
        if h==1:v2=np.exp(ols(X,np.log(y),h,120,w,True))
        X.extend([r.clip(upper=0).rolling(j).sum() for j in (1,7)])
        p=np.exp(ols(X,np.log(y),h,120,w,True)); rules=ma.copy()
        if h==1:rules.update({k+'wd':b*fac for k,b in ma.items() if k!='1'});v1=p
        if h==1:register(out,prefix+'V5',idx,m,y,(v2*p*rules['30wd'])**(1/3),rules,qlike)
        if h==7:
            price=np.log(x.close);ret=price.shift(-7)-price
            register(out,prefix+'P',idx,m&(idx+day*7<='2022-12-31'),ret,ols([np.sign(price.diff(28))],ret,7,start,w),{'flat':np.zeros(len(x))},sq)
        register(out,prefix+'V'+str(h),idx,m&(idx+day*h<='2022-12-31'),y,p,rules,qlike)
    y=r.shift(-1).to_numpy();z=y/np.sqrt(v1);pr=np.zeros((len(idx),2));q=pr.copy();qwe=q.copy()
    for i in np.flatnonzero(m):
        pr[i]=np.sqrt(v1[i])*np.nanquantile(z[max(0,i-w):i],[.05,.95]);q[i]=np.quantile(y[:i],[.05,.95]);qwe[i]=np.quantile(y[:i][we[:i]==we[i]],[.05,.95])
    register(out,prefix+'R',idx,m,y,pr,dict(all=q,weektype=qwe),pin)
    for k in ([4,3,5] if alts else [4]):
        l=pd.Series((np.abs(np.expm1(y))>=k/100).astype(float),index=idx); p=logit([np.log(v1)],l,1,start,w)
        base=l.shift().expanding().mean();by=l.groupby(we).transform(lambda a:a.shift().expanding().mean())
        register(out,prefix+'L'+str(k),idx,m,l,p,dict(all=base,weektype=by),sq)

def r2(out,poison,w,alts):
    x=candles('round2/bitstamp',poison).loc[:'2026-12-22'];idx=x.index;cm=df('round2/cm').reindex(idx); fees=cm.FeeTotNtv.astype(float);blocks=cm.BlkCnt.astype(float)
    if poison:
        count=sum(idx>cut);fees.loc[idx>cut]=np.arange(count)%51+500.;blocks.loc[idx>cut]=np.arange(count)%10+22
    wd=(idx.day_of_week+1)%7;start=idx.searchsorted('2019-01-01');v=x.v.clip(lower=1e-7);ma={str(j):np.log(fees.rolling(j).mean()) for j in (1,7,30)}
    for h in (1,7):
        y=np.log(fees.rolling(h).mean().shift(-h));X=list(ma.values());rules=ma.copy()
        if h==1:X.extend([wd==d for d in range(1,7)]+[np.log(blocks),np.log(v.rolling(7).mean())]);rules['weekday']=ma['1'].shift(6)
        p=ols(X,y,h,start,w);m=(idx>='2019-01-01')&(idx+day*h<=idx[-1]);register(out,'F'+str(h),idx,m,y,p,rules,sq)
    for k in ([10,7,15] if alts else [10]):
        y=(x.low.rolling(7).min().shift(-7)<=x.close*(1-k/100)).astype(float);X=[np.log(v.rolling(j).mean()) for j in (7,30,90)]
        p=logit(X,y,7,500,w);rules={'all':y.shift(7).expanding().mean(),'365':y.shift(7).rolling(365).mean()}
        register(out,'S'+str(k),idx,m,y,p,rules,sq)

def difficulty(out,poison,w):
    a=read('history/anchor');b=df('history/blkcnt-to-now').BlkCnt.astype(int);adj=pd.DataFrame(read('history/adjustments'),columns=['s','ht','diff','ratio']).sort_values('ht').reset_index(drop=True);adj['dt']=pd.to_datetime(adj.s,unit='s');adj=adj[adj.dt>='2013-01-01'].copy();adj.index=adj.ht//2016
    if poison:
        b.loc[b.index>cut]=100+np.arange(sum(b.index>cut))%40;future=adj.dt>=cut+day;adj.loc[future,'diff']=1e10+np.arange(future.sum())*1e8;adj.loc[future,'s']+=19000;adj.loc[future,'dt']+=pd.Timedelta(seconds=19000);adj.loc[future,'ratio']=2.
    h=b.cumsum()+a['height']-b.loc[:'2015-12-31'].sum();ep=h//2016;n=h%2016+1
    sec=(h.index+day).as_unit('s').astype('int64').values;el=sec-ep.map(adj.s); rel=adj['diff']/adj['diff'].shift(-1)
    mids=pd.DataFrame({'epoch':ep,'n':n,'el':el})[n.between(1001,1300)].groupby('epoch').first()
    drift=np.log((1209600-el.groupby(ep).first()*0-mids.el/rel)/(600*(2016-mids.n)))
    fit=pd.DataFrame({'x':drift.shift(1),'z':np.log(rel),'date':adj.dt}).dropna();rows=[]
    for k in range(207,381):
        prev=fit[(fit.index<k)&(fit.date>=adj.dt[k]-day*w)]
        beta=np.dot(prev.x,prev.z)/np.dot(prev.x,prev.x); strength=1/max(.0001,np.mean(np.expm1(prev.z-beta*prev.x)**2)-1/2016)
        cen=600*np.exp(beta*drift[k-1]);
        for i in np.flatnonzero((ep==k)&(n<2016)&(el>0)):
            s=el.iat[i];u=n.iat[i];left=2016-u
            def change(pace):return 100*(1209600/(s+left*pace)-1)
            rows.append([b.index[i],adj.dt[k+1],100*(1/rel[k]-1),change((s+strength*cen)/(u+strength)),0,change(600),change(s/u)])
    d=pd.DataFrame(rows,columns=['date','epoch','y','model','flat','known','pace']).set_index('date');y=d.pop('y');epochs=d.pop('epoch');out['D']=d.sub(y,axis=0).abs().groupby(epochs).mean(),y,dict(d.items())

from rebuild import boot,inspect,leak
from scipy.stats import t as student
from statsmodels.stats.multitest import multipletests

def run(poison=False,w=20000,alts=False,raw=False):
    out={};
    for src in (['CB','BS','raw'] if raw else ['CB','BS']):r1(out,src,poison,w,alts and src!='raw')
    r2(out,poison,w,alts); difficulty(out,poison,w); return out

def prob(x,h):
    if h==0:return wilcoxon(x,alternative='greater').pvalue
    n=len(x);z=x-x.mean();s=z@z+sum(2*(1-j/8)*(z[j:]@z[:-j]) for j in range(1,8));return student.sf(x.sum()/np.sqrt(s)*np.sqrt((n-h)*(n-h+1))/n,n-1)
def summary(name,d,bs=False):
    m=d.mean();t=m.iloc[1:].idxmin();diff=d.iloc[:,1:].sub(d.model,axis=0);h=0 if name=='D' else (7 if name.startswith('S') or name.endswith((':P',':V7','F7')) else 1);p=max(prob(x.values,h) for _,x in diff.items());gain=100*(1-m.model/m[t]);z=dict(n=len(d),loss=m.model,best=t,rule=m[t],gain=gain,p=p)
    if bs:z['mbb']=max(boot(x.values,4 if name=='D' else 28) for _,x in diff.items())
    return z

def holm(s,bs):
    for ex in ('CB','BS','raw'):
        for level in ('L4','L3','L5'):
            names=[ex+':'+k for k in ['V1','V7','R',level,'V5','P']]+['D']
            if not all(k in s for k in names):continue
            for key in (['p','mbb'] if bs else ['p']):
                adj=multipletests([s[k][key] for k in names],method='holm')[1]
                for k,v in zip(names,adj):
                    if level=='L4' or k.endswith(level):s[k][key+'Adj'+(ex if k=='D' else '')]=v
    for level in ['S10','S7','S15']:
        names=['F1','F7',level];
        if not all(k in s for k in names):continue
        for key in (['p','mbb'] if bs else ['p']):
            adj=multipletests([s[k][key] for k in names]+[1.]*9,method='holm')[1]
            for k,v in zip(names,adj):
                if level=='S10' or k==level:s[k][key+'Adj']=v

def tables(out,label,full):
    ss={};pairs={};loo={}
    for name,(d,y,t) in out.items():
        ss[name]=summary(name,d,full);pairs[name]=d.mean().to_dict()
        if name[0] in 'FS':
            for i,sub in d.groupby(d.index.year>=2023):ss[name+('B' if i else 'A')]=summary(name,sub)
        if full:
            for yr in d.index.year.unique():loo.setdefault(yr,{})[name]=summary(name,d[d.index.year!=yr])
    holm(ss,full)
    for subset in loo.values():holm(subset,False)
    for tab,suffix in [(ss,'scores'),(pairs,'rules'),({name+'-'+str(yr):v for yr,subset in loo.items() for name,v in subset.items()},'loo')]:
        if not tab:continue
        a=pd.DataFrame.from_dict(tab,orient='index');a.to_csv(HERE/(label+'-'+suffix+'.csv'))
        if suffix=='scores':print(a.to_string())
if __name__=='__main__':
    out=run(alts=True,raw=True);tables(out,'matched',True);inspect({k:v for k,v in out.items() if not k.endswith(':P')});leak(out,run(poison=True));tables(run(w=1461),'matched4y',False)
