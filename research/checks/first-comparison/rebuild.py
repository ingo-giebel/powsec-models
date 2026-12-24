"""Independent implementation. Run with python3.14 -B rebuild.py."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy import stats, optimize, signal, special
from statsmodels.stats.multitest import multipletests
here=Path(__file__).resolve().parent
raw=here.parents[1]/'repository/data'
cut='2026-06-30'; split='2026-02-17'; start='2025-01-12'

def load(poison):
    rng=np.random.default_rng(907)
    def table(name,k):
        rows=json.loads(next(raw.glob(name+'*-2026.json')).read_text())[k]
        for row in rows:
            d=row['as_of_utc'][:10]; assert row.get('date_utc',d)==d
            if poison and d>cut:
                for key,val in row.items():
                    if key not in ('as_of_utc','date_utc'):
                        row[key]=float(rng.uniform(1234,9876)) if isinstance(val,(float,int)) or val is None else 'junk'
        frame=pd.DataFrame(rows)
        return frame.set_index('date_utc') if k!='epochs' else frame
    p=table('btc-spot','daily_observations'); c=table('btc-cons','daily_chain_stats'); e=table('btc-cons','epochs'); f=table('etf','daily_flows'); m=table('corporate','daily_mnav')
    b=pd.read_csv(here.parents[1]/'m3-prep/20261223-backtest-bundle-v210/hindcast-daily-summary.csv',index_col='date_utc')
    if poison:
        sel=b.index>cut
        # CSV bands are supplied forecasts, not predictions generated here. Corrupt those too; never use them to generate a forecast.
        b=b.astype(float); b.loc[sel]=rng.uniform(1,2,(sel.sum(),len(b.columns)))
    assert p.index.equals(c.index) and p.index.equals(m.index) and p.index.equals(pd.date_range(p.index[0],p.index[-1]).strftime('%Y-%m-%d'))
    return p,c,e,f,m,b

def regress(X,y,i,n,kind='ols'):
    x=X[:n]; select=np.isfinite(x).all(axis=1)&np.isfinite(y[:n]); x=x[select]; v=y[:n][select]
    mu=x.mean(axis=0); scale=x.std(axis=0); xx=np.c_[np.ones(len(v)),(x-mu)/scale]; xt=np.r_[1.,(X[i]-mu)/scale]
    if kind=='logit':
        a=np.zeros(xx.shape[1]);
        for _ in range(60):
            p=special.expit(xx@a); z=np.linalg.solve((xx.T*(p*(1-p)))@xx,xx.T@(v-p)); a+=z
            if np.max(abs(z))<1e-10: break
        else: raise ValueError('logit did not converge')
        return special.expit(xt@a)
    a=np.linalg.lstsq(xx,v,rcond=None)[0]; guess=xt@a
    if kind=='har': return np.exp(guess+np.mean((v-xx@a)**2)/2)
    return guess

def fit(r2):
    u=r2*10000; initial=u.mean()
    def var(a):
        w,alpha,beta=a
        return signal.lfilter([1.],[1.,-beta],w+alpha*u,zi=[beta*initial])[0]
    def cost(a):
        v=np.r_[initial,var(a)[:-1]]
        return .5*np.mean(np.log(v)+u/v)
    opts=[optimize.minimize(cost,[initial*(1-x-y),x,y],method='SLSQP',bounds=[(1e-8,None),(0,.999999),(0,.999999)],constraints={'type':'ineq','fun':lambda a:.999999-a[1]-a[2]},options={'maxiter':500,'ftol':1e-12}) for x,y in [(.08,.9),(.2,.6),(.01,.98)]]
    a=min((v for v in opts if v.success),key=lambda v:v.fun).x
    return a, var(a)[-1]

def test(d,h):
    n=len(d); z=d-d.mean(); L=max(h-1,7)
    s2=(z@z+2*sum((1-j/(L+1))*(z[j:]@z[:-j]) for j in range(1,L+1)))/n**2
    t=d.mean()/np.sqrt(s2)*np.sqrt((n-h)*(n-h+1))/n
    return stats.t.sf(t,n-1)

def pin(y,q):
    d=y[:,None]-q; a=np.array([.05,.95] if q.shape[1]==2 else [.05,.5,.95])
    return np.mean(np.maximum(d*a,d*(a-1)),axis=1)

def score(res,key,per,fam,h,y,models,refs):
    rows={}; losses={}
    for name,q in models.items():
        row={}
        if fam=='A':
            loss=(y-q)**2; row['rmse']=np.sqrt(loss.mean()); row['hit']=np.mean(np.sign(y)==np.sign(q)) if name!='zero' else None
        elif fam=='B':
            loss=y/q-np.log(y/q)-1; row['log_mse']=np.mean(np.log(y/q)**2)
        elif fam in 'CF':
            loss=pin(y,q); row['coverage']=np.mean((q[:,0]<=y)&(y<=q[:,-1])); row['width']=np.mean(q[:,-1]-q[:,0])
        elif fam=='D':
            loss=(y-q)**2; n=int(y.sum()); row['events']=n; row['auc']=(stats.rankdata(q)[y==1].sum()-n*(n+1)/2)/(n*(len(y)-n))
        else:
            loss=abs(y-q); row['hit']=np.mean(np.sign(y)==np.sign(q)) if name!='zero' else None
        row.update(n=len(y),loss=loss.mean()); rows[name]=row; losses[name]=loss
    if refs:
        best=min(refs,key=lambda k:losses[k].mean())
        for name,row in rows.items():
            if name in refs:continue
            ps={}
            for k in refs:
                diff=losses[k]-losses[name]
                if fam=='A': diff=diff+(models[name]-models[k])**2
                ps[k]=stats.wilcoxon(diff,alternative='greater').pvalue if fam=='E' else test(diff,h)
            row.update(best=best,skill=1-row['loss']/rows[best]['loss'],p_vs=ps,p=max(ps.values()))
    res.setdefault(fam,{}).setdefault(key,{})[per]=rows

def run(poison=False):
    p,c,e,f,m,b=load(poison); idx=p.index; N=len(idx); i0=idx.get_loc(start); i1=idx.get_loc(split); last=idx.get_loc(cut) if poison else N-1
    rec={}; res={}; fits={}
    def record(label,i,val):
        if idx[i]<=cut:rec[(label,i)]=np.asarray(val,dtype='<f8').tobytes()
    price=p.btc_close_usd; lp=np.log(price); r=lp.diff().values; r2=r*r
    gk=.5*np.log(p.btc_high_usd/p.btc_low_usd)**2-(2*np.log(2)-1)*np.log(price/p.btc_open_usd)**2
    assert (gk.iloc[:last+1]>0).all()
    harX=np.log(np.column_stack([gk.rolling(j).mean() for j in [1,7,30]])[:last+1]); g=gk.values
    own=np.column_stack([lp.diff(j) for j in (7,30)])
    reward=np.where(idx<'2024-04-20',6.25,3.125)+c.total_fee_btc/c.blocks_mined
    hp=price*reward*1e15*86400/(c.difficulty_close*2.**32)
    net=np.column_stack([np.log(hp),np.log(c.estimated_active_hashrate_ehs.rolling(7).mean()).diff(30)])
    flows=pd.concat([f.etf_net_flow_usd.dropna().rolling(5).sum(),f.cme_annualized_basis_pct,f.cme_open_interest_btc.dropna().diff(5),np.log(m.gross_mnav_multiple)],axis=1).reindex(idx).ffill().values
    ew=pd.Series(r2).ewm(alpha=.06,adjust=False).mean().values
    G={}
    for i in range(i0,min(last+1,N-1)):
        if (i-i0)%30==0:
            a,v=fit(r2[1:i+1]);w,x,z=a; fits[idx[i]]=a.tolist()
        else:v=w+x*r2[i]*1e4+z*v
        G[i]=np.array([v/1e4,x+z,w/1e4]);record('garch',i,G[i])
    for h in (1,7,30):
        ret=(lp.shift(-h)-lp).values; future=gk.rolling(h).mean().shift(-h).values
        logfuture=np.log(future) if not poison else np.log(np.maximum(future,1e-12))
        har=np.full(N,np.nan); M={k:{} for k in ('A','B','C','down','abs')}
        if h==7:
            moves=np.column_stack([price.shift(-j)/price-1 for j in range(1,8)])
            ev={'down':(moves.min(axis=1)<=-.1).astype(float),'abs':(abs(moves).max(axis=1)>=.1).astype(float)}
        for i in range(29+h+99,min(last+1,N-h)):
            n=i-h+1; har[i]=regress(harX,logfuture,i,n,'har');record('HAR'+str(h),i,har[i])
            if i<i0:continue
            def keep(k,**vals):
                for name,val in vals.items():
                    M[k].setdefault(name,{})[i]=val;record(f'{k}{h}_{name}',i,val)
            tr=ret[:n]; am=[tr.mean()]+[regress(X,ret,i,n) for X in (own,net,flows)]
            keep('A',zero=0,mean=am[0],own=am[1],net=am[2],flows=am[3],pool=np.mean(am))
            scale=g[1:i+1].mean()/r2[1:i+1].mean(); v,rho,w=G[i]; vs=[v]
            for j in range(h-1): vs.append(w+rho*vs[-1])
            keep('B',last=g[i],ma30=g[i-29:i+1].mean(),mean=g[:i+1].mean(),har=har[i],ewma=ew[i]*scale,garch=np.mean(vs)*scale)
            if h<=7:
                q=[.05,.95]; standardized=tr/np.sqrt(h*har[:n]); band=np.nanquantile(standardized,q)*np.sqrt(h*har[i])
                keep('C',hist=np.quantile(tr,q),normal=stats.norm.ppf(q)*np.std(tr,ddof=1),har=band)
            if h==7:
                for k,y in ev.items():keep(k,rate=y[:n].mean(),vol=regress(np.sqrt(har[:,None]),y,i,n,'logit'),joint=regress(np.c_[flows,net],y,i,n,'logit'))
        if poison:continue
        for per,lo,hi in [('primary',i1,N-1),('earlier',i0,i1)]:
            def sc(k,y,refs):
                ids=range(lo,hi-h+1); preds={name:np.array([a[i] for i in ids]) for name,a in M[k].items()}
                score(res,k if k in ['down','abs'] else str(h),per,'D' if k in ['down','abs'] else k,h,y[ids],preds,refs)
            sc('A',ret,['zero']);sc('B',future,['last','ma30','mean'])
            if h<=7:sc('C',ret,['hist','normal'])
            if h==7:
                for k,y in ev.items():sc(k,y,['rate'])
    # Use only already closed epochs as anchors. No future end-height or end-date used to issue forecasts.
    heights=769786+c.blocks_mined.cumsum().values
    done=e[(e.as_of_utc.str[:10]<=idx[last])&(e.is_complete_epoch==True)].copy()
    ends=pd.to_datetime(done.as_of_utc,utc=True).tolist(); E={}; changes=[]; XX=[]
    for j,end in enumerate(ends):
        i=idx.get_loc(str(end.date())); old=done.iloc[j].difficulty
        if heights[i]==done.iloc[j].end_height:i+=1
        if i>last:break
        assert heights[i]>done.iloc[j].end_height
        changes.append((c.difficulty_close.iloc[i]/old-1)*100)
        XX.append(lp.diff(14).iloc[idx.get_loc(str(end.date()))-1]); ep=j+382
        if not poison: assert np.isclose(c.difficulty_close.iloc[i],e.iloc[j+1].difficulty)
        if j<20:continue
        E[ep]={}
        def epred(k,t,v):
            E[ep][k]=v; record('E'+str(ep)+k,t,v)
        epred('zero',i,0);epred('mean',i,np.mean(changes));epred('last',i,changes[-1]);epred('price',i,regress(np.array(XX)[:,None],np.array(changes[1:]),j,j))
        for t in range(i,last+1):
            count=heights[t]-done.iloc[j].end_height
            if count>=2016:break
            elapsed=(pd.Timestamp(idx[t]+'T23:59:59Z')-end).total_seconds()
            for pct in [25,50,75]:
                name='pace'+str(pct)
                if count>=pct*2016/100 and name not in E[ep]:epred(name,t,100*(600*count/elapsed-1))
            if 'pace75' in E[ep]:break
    if not poison:
        for per,lo,hi in [('primary','2026-02-18','2026-12-06'),('earlier','2024-01-01',split)]:
            ids=[j for j,t in enumerate(ends) if lo<=str(t.date())<=hi]; y=np.array(changes)[ids]
            score(res,'epoch',per,'E',1,y,{k:np.array([E[j+381][k] for j in ids]) for k in E[ids[0]+381]},['zero'])
    train=r[1:i1+1]; u=train-train.mean(); rng=np.random.default_rng(42); H=len(b)
    blocks=rng.integers(0,len(u)-19,size=(20000,(H+19)//20)); draws=u[blocks[:,:,None]+np.arange(20)].reshape(len(blocks),-1)[:,:H]
    sim=price.iloc[i1]*np.exp(np.cumsum(draws,axis=1)); qs=np.quantile(sim,[.05,.5,.95],axis=0).T
    record('F',i1,qs)
    if poison:return rec
    y=b.realized_spot_btc_usd.values;assert np.array_equal(price.iloc[i1+1:].values,y)
    score(res,'fixed','primary','F',H,y,dict(bootstrap=qs,coupled=b[['hc_spot_q05','hc_spot_q50','hc_spot_q95']].values),[])
    for fam in 'ABCDE':
        pairs=[(row,group['earlier'][name]) for group in res[fam].values() for name,row in group['primary'].items() if 'p' in row]
        adj=multipletests([a['p'] for a,_ in pairs],method='holm')[1]
        for (row,earlier),pv in zip(pairs,adj):row.update(holm=pv,useful=bool(pv<.05 and row['skill']>0 and earlier['skill']>0))
    res['garch_fits']=fits
    return rec,res

if __name__=='__main__':
    base,res=run(); changed=run(True); assert base==changed, [k for k in set(base)|set(changed) if base.get(k)!=changed.get(k)][:10]
    res['poison_test']={'identical':True,'records':len(base),'scalars':sum(len(v)//8 for v in base.values())}
    (here/'results.json').write_text(json.dumps(res,indent=2,allow_nan=False)+'\n')
    for fam in 'ABCDEF':
        for h,per in res[fam].items():
            for k,a in per['primary'].items():
                print(fam,h,k,*[f'{x}={v:.6g}' for x,v in a.items() if isinstance(v,(int,float))], 'earlier',per.get('earlier',{}).get(k,{}).get('loss'))
    print(res['poison_test'])
