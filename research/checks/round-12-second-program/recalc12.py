"""Run from check/: python3.14 -B recalc12.py A; after saving A, repeat with B, C, D and E in order."""
import os,sys,json,io
from pathlib import Path
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS']:
    os.environ[key]='1'
import numpy as np, pandas as pd
from scipy.special import expit
from scipy.optimize import minimize
import torch
from torch import nn
torch.set_num_threads(1)
root=Path('..'); out=Path('recalc12.json')
peaks=['1998-07-20','2000-03-24','2007-10-31','2011-05-02','2020-02-12','2021-11-08']
def save(d):
    out.write_text(json.dumps(d,indent=2,allow_nan=False,default=lambda v:v.tolist())+'\n')
def french(s):
    txt=next((root/'data').glob('x_'+s+'*/*.csv')).read_text(encoding='latin1')
    tbl=txt[txt.index('\n,')+1:].split('\n\n')[0]
    t=pd.read_csv(io.StringIO(tbl),index_col=0,skipinitialspace=True)
    t.index=pd.to_datetime(t.index.astype(str),format='%Y%m%d');t.columns=t.columns.str.strip()
    return t.replace([-99.99,-999],np.nan)*.01
def read_data():
    us=french('F-F'); ind=french('49'); assert us.index.equals(ind.index)
    ind['US']=us['Mkt-RF']+us.RF
    world={}
    for key in ['Developed','Europe','Japan','Asia','North']:
        f=french(key); world[key]=f['Mkt-RF']+f.RF
    return (ind,us.RF),(pd.DataFrame(world),f.RF)

def structures(ind):
    # First PC variance fraction on the trailing correlation matrix. Turbulence:
    # today's industry surprise in yesterday's shrunk inverse covariance metric.
    a=ind.iloc[:,:49].to_numpy(); rows=[]
    for t in range(252,len(a),5):
        block=a[t-252:t+1]; block=block[:,np.isfinite(block).all(0)]
        hist=block[:-1]; z=(block-hist.mean(0))/np.maximum(hist.std(0),.0001)
        cov=z[:-1].T@z[:-1]/252; n=len(cov)
        rows.append([(cov.sum()-n)/(n*(n-1)),np.linalg.eigvalsh(cov)[-1]/n,
            np.log1p(z[-1]@np.linalg.solve(cov+.2*np.eye(n),z[-1])/n),
            (block[-21:].sum(0)>0).mean(),(block[-63:].sum(0)>0).mean()])
    return pd.DataFrame(rows,index=ind.index[252::5])

def cases(r,structure):
    ln=np.log1p(r); p=ln.fillna(0).cumsum(); idx=np.arange(0,len(r),5)
    cols=[np.log(ln.rolling(n).std()+1e-5) for n in (10,42,252)]
    cols.extend(p.diff(n) for n in [5,21,63,252]);cols.extend(p-p.rolling(n).max() for n in [63,252])
    local=np.stack([f.to_numpy()[idx] for f in cols],axis=-1)
    mkt=structure.reindex(r.index[idx],method='ffill').to_numpy()
    x=np.concatenate([local,np.repeat(mkt[:,None,:],r.shape[1],1)],axis=-1)
    y=((p.rolling(63).min().shift(-63)-p)<=np.log(.9)).where(ln.rolling(63).count().shift(-63)==63)
    y=y.where(r.notna()).astype(float).to_numpy()[idx]
    return dict(x=x,y=y,t=idx,d=r.index[idx],end=np.where(idx+63<len(r),r.index.year.to_numpy()[(idx+63).clip(max=len(r)-1)],9999))

def bootstrap_auc(y,score,yrs,weights):
    # For every pair of years: corresponding positive-v-negative wins and ties.
    # Multiplicity of the two years multiplies every cross pair exactly.
    ix,u=np.unique(yrs,return_inverse=True); n=len(ix); pos=y==1; neg=y==0
    wins=[]
    for j in range(n):
        negs=np.sort(score[neg&(u==j)])
        ranks=sum(np.searchsorted(negs,score[pos],side) for side in ['left','right'])/2
        wins.append(np.bincount(u[pos],ranks,minlength=n))
    return ((weights@np.array(wins))*weights).sum(1)/((weights@np.bincount(u[pos],minlength=n))*(weights@np.bincount(u[neg],minlength=n)))

def logit(x,y,v,penalty):
    def grad(b):
        pred=x@b[1:]+b[0]; g=expit(pred)-y
        loss=np.logaddexp(0,pred).sum()-y@pred+penalty*(b[1:]@b[1:])/2
        return loss,np.r_[g.sum(),x.T@g+penalty*b[1:]]
    b=minimize(grad,np.zeros(x.shape[1]+1),jac=True,method='L-BFGS-B',options={'ftol':1e-11}).x
    return expit(v@b[1:]+b[0])

def dense(x,y,v):
    torch.manual_seed(3224);net=nn.Sequential(nn.Linear(x.shape[1],12),nn.Tanh(),nn.Linear(12,1))
    opt=torch.optim.AdamW(net.parameters(),lr=.009); xx,yy,vv=[torch.tensor(z,dtype=torch.float32) for z in [x,y,v]]
    for _ in range(6):
        for b in torch.randperm(len(x)).split(2048):
            opt.zero_grad(); loss=nn.functional.binary_cross_entropy_with_logits(net(xx[b]).flatten(),yy[b]);loss.backward();opt.step()
    return torch.sigmoid(net(vv).flatten()).detach().numpy()

def memory(z):
    g=np.random.default_rng(128); W=g.normal(0,.19,(z.shape[-1],20));U=g.normal(size=(20,20));U=U*.85/np.max(np.abs(np.linalg.eigvals(U)))
    state=np.zeros((z.shape[1],20)); seq=[]
    for inp in np.nan_to_num(z)@W:
        state=.7*state+.3*np.tanh(inp+state@U);seq.append(state)
    return np.concatenate([z,np.stack(seq)],axis=-1)

def backtestA(series,idx,signals,shifts):
    r,bills=series; start=r.index.searchsorted('1990-01-01'); n=len(r)-start;k=r.shape[1]
    # Conditional on close t, fill at close t+1, earn t+2 close-to-close.
    choices=np.zeros((n,k)); last=np.zeros(k)
    for t,desired in zip(idx-start,signals):
        if t<0 or t+2>=n: continue
        last=np.where(abs(desired-last)>=.2,desired,last);choices[t+2]=last
    choices=choices[np.maximum.accumulate(np.where(choices.any(1),np.arange(n),0))]
    rf=bills.to_numpy()[start:,None];diff=r.to_numpy()[start:]-rf; diff=np.nan_to_num(diff)
    def outcome(h):
        costs=.0005*abs(np.diff(h,axis=0,prepend=0.))
        path=np.cumsum(np.log1p(rf+h*diff-costs),axis=0); dd=(np.maximum(0,np.maximum.accumulate(path,axis=0))-path).max(0)
        return dd,path[-1]/((r.index[-1]-r.index[start]).days/365.25)
    a,b=outcome(choices);c,d=outcome(np.broadcast_to(choices.mean(0),choices.shape));e,f=outcome(np.ones_like(choices))
    rnd=np.array([np.mean(outcome(np.roll(choices,s,0)),axis=1) for s in shifts]); years=(r.index[-1]-r.index[start]).days/365.25
    return np.array([a,b,c,d,e,f,choices.mean(0)]),rnd,years

def own():
    us,global_=read_data();st=structures(us[0]);sets=[us,(us[0].iloc[:,:49],us[1]),global_]
    tr,ind,reg=[cases(r,st) for r,_ in sets]; result={'design':'Own every fifth native session from first observation; complete future windows; 252-session local features, 5-session US structure updates carried forward. World starts July 1990. Metrics ordered as in labels.','frequencies':{},'scores':{}}
    for label,case,c in [('US',tr,-1),('industries',ind,slice(None)),('World',reg,0)]:
        result['frequencies'][label]={}
        for a,b in [(1960,1990),(1990,2027)]:
            y=case['y'][(case['d'].year>=a)&(case['d'].year<b),c]; y=y[np.isfinite(y)]
            result['frequencies'][label][str(a)]=[len(y),int(y.sum()),float(y.mean()) if y.size else None]
    save({'A':result});print(result,flush=True)
    panels=[ind,reg]; names=['swing','logit','fixed','memory']
    for s in panels: s['pr']=np.full((*s['y'].shape,5),np.nan)
    for year in range(1990,2027,5):
        mask=np.isfinite(tr['x']).all(2)&np.isfinite(tr['y'])&(tr['end'][:,None]<year)
        x=tr['x'][mask];y=tr['y'][mask]; mu=x.mean(0);sd=x.std(0)
        def norm(s):return np.clip((s['x']-mu)/sd,-5,5)
        X=norm(tr); x=X[mask]; tests=[]; mem=[]; pointers=[]
        for s in panels:
            use=(s['d'].year>=year)&(s['d'].year<year+5);Z=norm(s); select=use[:,None]&np.isfinite(Z).all(2)
            tests.append(Z[select]);mem.append(memory(Z)[select]);pointers.append(select)
            # Estimates by series from known outcomes (US market prior with 104 cases).
            past=s['y'][s['end']<year]; ref=np.nanmean(tr['y'][tr['end']<year,-1]);
            s['pr'][use,:,4]=(np.nansum(past,0)+104*ref)/(np.isfinite(past).sum(0)+104)
        v=np.vstack(tests); probs=np.column_stack([logit(x[:,:3],y,v[:,:3],10),logit(x,y,v,75),dense(x,y,v),logit(memory(X)[mask],y,np.vstack(mem),100)])
        for s,pred,sel in zip(panels,np.split(probs,[len(tests[0])]),pointers):s['pr'][sel,:4]=pred
        print(year,len(y),flush=True)
    g=np.random.default_rng(762);w=np.vstack([np.ones(37),g.multinomial(37,[1/37]*37,2000)]); shifts=g.integers(63, min((r.index>='1990-01-01').sum() for r,b in sets)-62,399)
    result['labels']=['mean max log fall','mean annual log growth','constant fall','constant growth','hold fall','hold growth','mean share'];result['rate_labels']=['N','hits','frequency'];result['events']='last weekly probability / base 20 sessions before peak, at peak, and first -10% session';result['shift_draws']=len(shifts)
    for i,name in enumerate(names):
        y=[];v=[];dt=[];stats=[];null=[];d={}
        for s,pair in zip(panels,sets[1:]):
            z=s['pr'];m=np.isfinite(z[:,:,i]+s['y']);y.extend(s['y'][m]);v.extend(z[:,:,i][m]);dt.extend(s['d'].year.to_numpy()[np.where(m)[0]])
            h=np.minimum(1,z[:,:,4]/z[:,:,i]);obs,sim,years=backtestA(pair,s['t'],h,shifts);stats.append(obs);null.append(sim*obs.shape[1]);
        auc=bootstrap_auc(np.array(y),np.array(v),np.array(dt),w)
        if i==0: ref=auc
        avg=np.hstack(stats).mean(1);pseudo=sum(null)/54;d.update(n=len(y),auc=auc[0],auc95=np.quantile(auc[1:],[.025,.975]),delta=auc[0]-ref[0],delta95=np.quantile((auc-ref)[1:],[.025,.975]),p_one_sided=(1+sum((auc-ref)[1:]<=0))/len(w),portfolio=avg,shifted=pseudo.mean(0),p_fall=(1+sum(pseudo[:,0]<=avg[0]))/(1+len(shifts)),world=obs[:,0],world_usd=1e5*np.exp(years*obs[[1,3,5],0]),world_fall_pct=100*(-np.expm1(-obs[[0,2,4],0])))
        p=(1+global_[0].iloc[:,0]).cumprod();ratio=z[:,0,i]/z[:,0,4];d['events']={}
        for peak in peaks:
            t=p.index.get_loc(peak);hit=t+np.where(p.iloc[t:]<=.9*p.iloc[t])[0][0];j=np.searchsorted(reg['t'],[t-20,t,hit],side='right')-1
            d['events'][peak]=[str(p.index[hit].date()),ratio[j]]
        result['scores'][name]=d;save({'A':result});print(name,auc[0],d['p_one_sided'],avg,flush=True)

if __name__=='__main__' and sys.argv[1]=='A':own()

# B: independently evaluate saved logits. No first-program evaluation functions used.
from concurrent.futures import ThreadPoolExecutor
import hashlib, warnings
from scipy.stats import rankdata
netnames='DENSE MEMORY RESERVOIR REWIRING GROWING EVOLUTION PLASTIC GRAPH'.split()+['SIMULATED WORLDS','WORST DECADE']
region_names=['World','Europe','Japan','Asia-Pacific','North America']
def sigmoid(x):return 1/(1+np.exp(-x))
def build_b():
    z=np.load(root/'shares12.npz'); D=pd.DatetimeIndex(z['days']);w=np.arange(504,len(D),5); dates=D[w];yr=dates.year.to_numpy()
    us,regions=read_data(); series=[us[0].US,*[us[0][i] for i in us[0] if i!='US'],*[regions[0][i] for i in regions[0]]]
    prices=[]; y=[];known=[]
    for r in series:
        l=np.log1p(r.dropna()).cumsum();prices.append(l.reindex(D,method='ffill').values)
        floor=l.rolling(63).min().shift(-63);y.append((floor-l<=np.log(.9)).where(floor.notna()).reindex(dates).to_numpy(dtype=float))
        known.append(l.index.to_series().shift(-63).reindex(dates).to_numpy(dtype='datetime64[D]'))
    Y=np.array(y,dtype='f');K=np.array(known);assert np.array_equal(Y,z['Y'][:,w],equal_nan=True)
    X=z['X'][:,w].astype('f'); ok=np.isfinite(X).all(2); U=np.full(len(w),np.nan);diag={};usm=ok.copy();usm[50:]=False
    for year in range(1960,2030,5):
        ref=np.datetime64('%d-01-01'%year);knownmask=(K<ref)&usm
        usedmask=(D.values[(w+63).clip(max=len(D)-1)]<ref)[None,:]&np.isfinite(Y)&usm
        U[(yr>=year)&(yr<year+5)]=Y[usedmask].mean();diag[str(year)]=[int(knownmask.sum()),int((usedmask&~knownmask).sum()),int((knownmask&~usedmask).sum())]
    F=pd.read_pickle(root/'forecasts12-test.pkl')['F']; Z={k:F[k,0] for k in ['SWING','LOGIT']}
    for k in netnames: Z[k]=np.stack([F[k,i] for i in range(3)]).mean(0)
    Z['COMMITTEE']=np.stack([Z[k] for k in netnames]).mean(0)
    return D,w,yr,X,Y,ok,K,U,F,Z,np.stack(prices),us[1].values,diag

def positions(week,z,u,n):
    t=np.flatnonzero(np.isfinite(z)&np.isfinite(u)); target=np.minimum(1,u[t]/sigmoid(z[t])); hold=target[0]; a=np.full(n,np.nan)
    for j,d in zip(week[t],target):
        if abs(d-hold)>=.2-1e-9:hold=d
        if j+1<n:a[j+1]=hold
    return pd.Series(a).ffill().values[:-1] # signal at t, buy close t+1, earn t+1 to t+2

def draw(h,r,bill):
    log=np.log1p((r-bill)*h+bill)
    log[...,1:]-=.0005*np.abs(np.diff(h,axis=-1))
    np.cumsum(log,axis=-1,out=log); dd=log-np.maximum(np.maximum.accumulate(log,axis=-1),0.)
    return np.stack([dd.min(-1),log[...,-1]],axis=-1)

def rotate_each(h,r,b,m):
    # Concatenate two copies instead of moving a panel; displacements measured from entry.
    v=np.lib.stride_tricks.sliding_window_view(np.tile(h,2),len(h)); displaced=63+(np.arange(0,m-126,5)%(len(h)-126))
    return np.vstack([draw(v[len(h)-d],r,b) for d in np.array_split(displaced,1+len(displaced)//80)])
def trading(h,price,bill):
    obs=[];sims=[];con=[];hold=[];turn=[];avg=[];m=max(np.count_nonzero(np.isfinite(row)) for row in h)
    for row,p in zip(h,price):
        t=np.flatnonzero(np.isfinite(row))[0]; q=row[t:]; r=np.expm1(np.diff(p[t:])); b=bill[t+1:]
        assert len(q)==len(r) and np.isfinite(r+q).all()
        obs.append(draw(q,r,b)); con.append(draw(np.full_like(q,q.mean()),r,b));hold.append(draw(np.ones_like(q),r,b))
        avg.append(q.mean());turn.append(np.count_nonzero(abs(np.diff(q))>1.e-9));sims.append(rotate_each(q,r,b,m))
    a,c,f=np.array(obs),np.array(con),np.array(hold);s=np.mean(sims,0);d={}
    for key,v in zip(['','_constant','_held','_other_times'],[a,c,f,s]):
        d['fall'+key]=np.expm1(v[:,0].mean()); d['growth'+key]=v[:,1].mean()
        if len(h)==1 and key!='_other_times':d['end'+key]=1e5*np.exp(v[:,1].mean())
    d.update(series=len(h),share=np.mean(avg),changes=np.mean(turn),smaller_fall_than_constant=np.mean(a[:,0]>c[:,0]+1e-9),more_than_constant=np.mean(a[:,1]>c[:,1]),more_than_held=np.mean(a[:,1]>f[:,1]))
    d['p_fall'],d['p_growth']=(1+(s>=a.mean(0)-1e-12).sum(0))/(len(s)+1)
    return d

def auc1(a,y):
    n=float(y.sum()); return (rankdata(a.astype(float))[y.astype(bool)].sum()-n*(n+1)/2)/(n*(len(y)-n))
def detect_b(scores,y,groups):
    # Same sequence of resampled years/quarters and cut points, pair-counting algorithm from A.
    n=len(np.unique(groups)); rng=np.random.default_rng(12);draws=rng.integers(n,size=(2000,n))
    weights=np.stack([np.bincount(g,minlength=n) for g in draws]);d={}
    for name,v in scores.items():
        bins=pd.qcut(v,4000,labels=False,duplicates='drop'); a=auc1(v,y); sample=bootstrap_auc(y,bins,groups,weights)
        l,h=np.quantile(sample,[.025,.975]);d[name]=dict(auc=a,low=l,high=h,p_chance=(1+sum(sample<=.5))/2001)
        if name=='SWING':a0,b0=a,sample
        else:
            l,h=np.quantile(sample-b0,[.025,.975]);d[name].update(gain_over_swing=a-a0,p_gain=(1+sum(sample<=b0))/2001,gain_low=l,gain_high=h)
    return d

def sectional(A,y,w,chosen,least=0):
    ii=np.argsort(w,kind='stable');blocks=np.split(ii,np.flatnonzero(np.diff(w[ii]))+1);valid=[j for j in blocks if len(j)>least and .05<y[j].mean()<.95];means=np.array([y[j].mean() for j in blocks]);cor={};within={}
    for k,v in A.items():
        cor[k]=np.corrcoef(means,[v[j].mean() for j in blocks])[0,1]
        if k in chosen:within[k]=np.mean([auc1(v[j],y[j]) for j in valid])
    return cor,within

def main_events(D,w,U,Z,L,bill,H):
    keys=['1998','2000 to 2002','2008','2011','2020','2022'];ends=['1998-10-31','2002-12-31','2009-06-30','2011-12-31','2020-05-31','2022-12-31'];d={};date=lambda i: str(D[i].date())
    for key,peak,end in zip(keys,peaks,ends):
        hi=D.get_loc(peak); lo=hi+np.argmin(L[hi:D.searchsorted(end,side='right')]); stop=hi+np.flatnonzero(np.expm1(L[hi:lo+1]-L[hi])<=-.1)[0];models={}
        d[key]=dict(high=peak,low=date(lo),depth=np.expm1(L[lo]-L[hi]),minus10=date(stop),models=models)
        for k,z in Z.items():
            at=lambda t: (lambda j:sigmoid(z[50,j])/U[j])(np.searchsorted(w,t,'right')-1)
            pos=H[k][49,hi:lo];loss=np.expm1(draw(pos,np.expm1(np.diff(L[hi:lo+1])),bill[hi+1:lo+1])[1]);models[k]=dict(at_high=at(hi),four_weeks_before=at(hi-20),at_minus10=at(stop),highest=max(map(at,range(hi,lo,5))),share_high=pos[0],share_mean=pos.mean(),loss=loss)
    return d

def compare(recalc,ref):
    errors=[];tot=0;worst=(0,'');counts={}
    def walk(a,b,p):
        nonlocal tot,worst
        if isinstance(b,dict):
            if set(a)!=set(b): errors.append([p,sorted(set(b)^set(a))])
            for k in b:
                if k in a:walk(a[k],b[k],p+'/'+k)
        elif isinstance(b,list):
            if len(a)!=len(b):errors.append([p,len(a),len(b)])
            for j,(i,o) in enumerate(zip(a,b)):walk(i,o,p+'/'+str(j))
        else:
            tot+=1
            if type(b) in [int,float]:
                diff=abs(float(a)-float(b));worst=max(worst,(diff,p)); section=p.split('/')[1]; counts[section]=max(counts.get(section,0),diff)
                if not np.isclose(a,b,rtol=1.e-11,atol=2.e-7):errors.append([p,a,b])
            elif a!=b:errors.append([p,a,b])
    walk(recalc,ref,'');return dict(checked=tot,maxabs=worst,max_by_section=counts,mismatches=errors)

def check_main():
    data=json.loads(out.read_text()); D,w,yr,X,Y,ok,K,U,F,Z,L,bill,diag=build_b();te=(yr>=1990);mask=ok&np.isfinite(Y)&te;mask[0]=False; y=Y[mask];weekid=np.nonzero(mask)[1];scores={k:v[mask] for k,v in Z.items()}
    H={k:np.stack([positions(w,s,U,len(D)) for s in v[1:]]) for k,v in Z.items()}; first=np.nanargmax(np.isfinite(H['SWING']),axis=1);date=lambda i:str(D[i].date())
    B=dict(candidate='PLASTIC',cases=len(y),collapses=y.mean(),usual={str(i):U[np.flatnonzero(yr==i)[0]] for i in range(1990,2027,5)},days=[date(min(first)),date(-1)],alone_name='World',alone_from=date(first[49]))
    B['events']=main_events(D,w,U,Z,L[50],bill,H); det=B['detection']=detect_b(scores,y,yr[weekid]); bits=lambda v:np.mean(np.logaddexp(np.float32(0),v)-v*y)/np.log(2)
    for name,v in scores.items():
        det[name].update(gain_bits=bits(scores['SWING'])-bits(v),regions={nm:auc1(Z[name][j,mask[j]],Y[j,mask[j]]) for j,nm in enumerate(region_names,50)},runs=[auc1(F[name,i][mask],y) for i in range(3)] if name in netnames else [])
    B['across_weeks_correlation'],B['within_weeks']=sectional(scores,y,weekid,['SWING','LOGIT','PLASTIC','COMMITTEE']); q=sigmoid(scores['PLASTIC']);binid=pd.qcut(q,10,labels=False);B['calibration']=[[q[binid==j].mean(),y[binid==j].mean()] for j in range(10)]
    if sys.argv[1]=='E':
        data['B'].update(B);B=data['B'];data['main_comparison']=compare(B,json.loads((root/'test12-test.json').read_text()))
        # Sensitivity: stop at the shortest eligible series so every shift is identical.
        pos=H['PLASTIC'];length=np.isfinite(pos).sum(1);m=int(length.min());total=0
        for row,p in zip(pos,L[1:]):
            j=np.flatnonzero(np.isfinite(row))[0];total+=rotate_each(row[j:],np.expm1(np.diff(p[j:])),bill[j+1:],m)
        falls=total[:,0]/len(pos); actual=np.log1p(B['protection']['PLASTIC']['fall']);p=(1+(falls>=actual-1e-12).sum())/(1+len(falls));
        extra=data['sensitivity']={'common_shifts':len(falls),'original_shifts':len(range(0,int(length.max())-126,5)),'p_common':p,'holm_common':2*p,'common_fall':np.expm1(falls.mean()),'bonferroni_evolution_11':11*det['EVOLUTION']['p_gain']}
        regions=read_data()[1][0].Developed;ld=np.log1p(regions).cumsum();events={}
        for peak in peaks:
            i=ld.index.get_loc(peak);hit=i+np.flatnonzero(ld.values[i:]<=ld.iloc[i]+np.log(.9))[0];events[peak]=[int(hit-i),str(ld.index[hit].date())]
        extra['world_native_sessions_to_hit']=events
        x=ok[50]&np.isfinite(Y[50]);extra['world_weekly_rate']=Y[50,x].mean()
        save(data);print(extra,data['main_comparison']);return
    B['protection']={};B['alone']={};data['B']=B;data['training_counts_used_late_missed']=diag;save(data)
    def job(name):return name,trading(H[name],L[1:],bill),trading(H[name][49:50],L[50:51],bill)
    with ThreadPoolExecutor(5) as pool:
        for name,all_,solo in pool.map(job,H):
            B['protection'][name]=all_;B['alone'][name]=solo;save(data);print(name,det[name]['auc'],all_['p_fall'],solo['end'],flush=True)
    p=det['PLASTIC']['p_gain'];s=B['protection']['PLASTIC'];q=s['p_fall'];h=np.maximum(np.minimum(1,2*min(p,q)),[p,q]);growth=s['growth']>=s['growth_constant'];B['primary']=dict(detection_p=p,protection_p=q,holm=h,growth_not_lower=growth,detection=h[0]<.05,protection=(h[1]<.05 and growth))
    data['main_comparison']=compare(B,json.loads((root/'test12-test.json').read_text()));save(data);print(str(data['main_comparison'])[:1600])

if __name__=='__main__' and sys.argv[1] in ('B','E'):check_main()

def main_seals():
    am=(root/'AMENDMENTS.md').read_bytes(); results=[]
    for row in (root/'HASHES.txt').read_text().splitlines():
        if '  ' not in row or len(row.split('  ')[0])!=64: continue
        h,path=row.split('  ');b=(root/path.removeprefix('round12/')).read_bytes();variants=[b]
        if path=='code/later12.py':
            variants.append(b[:b.index(b's0 = int')]+b'WC = wide(J, RC["BTC"].fillna(0))'+b[b.index(b'; neutral ='):])
        if path=='AMENDMENTS.md':variants+=[am.split(b'\n3. ')[0]+b'\n',am.split(b'\n4. ')[0]+b'\n']
        results.append([path,h,any(hashlib.sha256(v).hexdigest()==h for v in variants)])
    return results

def audit():
    data=json.loads(out.read_text()); D,w,yr,X,Y,ok,K,U,F,Z,L,bill,diag=build_b(); d=data['audit']={};d['seals']=main_seals();d['timestamps_CET']={f:str(pd.Timestamp((root/f).stat().st_mtime,unit='s',tz='UTC').tz_convert('Europe/Berlin')) for f in ['shares12.npz','val12-first.json','val12.json','code/test12.py','run12-test.log','forecasts12-test.pkl','test12-test.json','later12.json']}
    d['two_validations']={}
    for f in ['val12-first.json','val12.json']:
        val=json.loads((root/f).read_text());q={k:v['gain_bits'] for k,v in val['models'].items()};d['two_validations'][f]=dict(best=max(netnames,key=q.get),published=val['candidate'],bits=q)
    early=(K[:50]>np.array(D[(w+65).clip(max=len(D)-1)])[None,:])&ok[:50]&np.isfinite(Y[:50]);names=np.load(root/'shares12.npz')['names'];d['maturity']={names[i]:[str(D[w[js[0]]].date()),str(D[w[js[-1]]].date()),len(js)] for i in np.flatnonzero(early.any(1)) for js in [np.flatnonzero(early[i])]};d['calibration_missing_inputs']=np.sum((~ok[:50])&(yr>=1935)&(yr<1990)&np.isfinite(Y[:50]));d['calibration_unresolved']={}
    for year in (1960,1990):
        n_bad=0
        for i in range(np.flatnonzero(yr>=year)[0],len(w),26):
            sel=(yr>=1935)&(np.arange(len(w))<i-13);n_bad+=int(np.sum((K[:50,sel]>D[w[i]].to_datetime64())&np.isfinite(Y[:50,sel])))
        d['calibration_unresolved'][str(year)]=n_bad
    # Replay the exact mini-batch indices for the gap years; a zero requires all 63 prices.
    rows,cols=np.nonzero((ok[:50]&np.isfinite(Y[:50])).T);ptr=np.searchsorted(rows,np.arange(len(w)+1)); d['unresolved_zero_labels_sampled_per_run']=[]
    for seed in range(3):
        rng=np.random.default_rng(20261225+77*seed); hits=set()
        for k in range(52,np.flatnonzero(yr>=1945)[0]):
            if ptr[k+1]<500:continue
            date=D[w[k+13]].to_datetime64()
            for _ in range(4):
                j=np.r_[rng.integers(ptr[k-52],ptr[k+1],(4,96)).ravel(),rng.integers(0,ptr[k+1],(4,160)).ravel()];i,t=cols[j],rows[j];bad=(K[i,t]>date)&(Y[i,t]==0);hits.update(zip(i[bad],t[bad]))
        d['unresolved_zero_labels_sampled_per_run'].append(len(hits))
    d['event_checks']={}
    for key,ev in data['B']['events'].items():
        hi,lo=[D.get_loc(ev[q]) for q in ['high','low']];m=(w>=hi)&(w<lo);lost=[]
        for name,v in Z.items():
            if np.nanmax(sigmoid(v[50,m])/U[m])>ev['models'][name]['highest']+1e-7:lost.append(name)
        d['event_checks'][key]=dict(above_pooled=[n for n in netnames if ev['models'][n]['at_high']>=1],omitted_higher_last_forecast=lost,at_high_max=max(ev['models'][n]['at_high'] for n in netnames),high_to_10_sessions=int(D.get_loc(ev['minus10'])-hi))
    save(data); print('maturity',d['maturity'],d['unresolved_zero_labels_sampled_per_run'],flush=True)
    # Rebuild the first program's inputs and outcomes on truncated raw returns, never use its evaluation script.
    sys.path.insert(0,str((root/'code').resolve()));sys.argv=[sys.argv[0],'test'];import run12 as rn, data12 as dt
    cutoff='1992-11-30';ind,mkt,rf,reg=dt.load();ind=ind.loc[:cutoff];mkt=mkt.loc[:cutoff];wide=dt.wide(ind,mkt);dates=mkt.index;ix=w[w<len(dates)]; rn.DAYS=dates; rn.WK=ix;rn.YR=yr[:len(ix)];rn.KD=dates[(ix+63).clip(max=len(dates)-1)];xx=[];yy=[]
    for s in [mkt,*[ind[k] for k in ind],*reg.values()]:
        r=s.loc[:cutoff].dropna();a=pd.DataFrame(dt.own(r),index=r.index).reindex(dates[ix]);tmp=np.column_stack([a,wide[ix]]);tmp[~dates[ix].isin(r.index)]=np.nan;xx.append(tmp);yy.append(pd.Series(dt.outcome(r),index=r.index).reindex(dates[ix]).values)
    rn.X=np.array(xx,'f');rn.Y=np.array(yy,'f');rn.FULL=np.isfinite(rn.X).all(-1)
    okprefix=rn.FULL; d['cut_raw']={'through':cutoff,'max_diff_complete_X':np.max(abs((rn.X-X[:,:len(ix)])[okprefix])),'mask_mismatches':np.sum(okprefix!=ok[:,:len(ix)])};save(data)
    for key in ['DENSE','RESERVOIR','PLASTIC','EVOLUTION']:
        z=rn.life(0) if key=='PLASTIC' else rn.job((key,1990,0)); vals=z[4].astype('f');target=F[key,0][:,:len(ix)][:,z[3]];d['cut_raw'][key]=dict(forecasts=np.isfinite(target).sum(),masks_differ=(np.isfinite(vals)!=np.isfinite(target)).sum(),max_abs=np.nanmax(abs(vals-target)))
        print(key,d['cut_raw'][key],flush=True);save(data)

if __name__=='__main__' and sys.argv[1]=='C':audit()

def check_coins(q):
    # Rebuild outcomes independently in unscaled prices (30%) and scaled logs (10%).
    raw=json.loads((root/'../round11/data/coins.json').read_text()); scale=np.log(.90)/np.log(.70);truncated=[];ties=[];unscaled=np.zeros(len(q));scaled=unscaled.copy();cal=pd.bdate_range('2017-08-17','2026-12-23')
    for key,grp in q.groupby('coin'):
        name,_,seq=key.partition('#'); c=raw[name+'USDT']; p=pd.Series(c['close'],pd.to_datetime(c['days']),dtype=float);p=p[(p>0)&~p.index.duplicated(keep='last')]
        jumps=(p.index.to_series().diff().dt.days>=3)&(abs(np.log(p).diff())>np.log(3)); piece=jumps.cumsum()+1
        if name not in ['BTC','ETH','LTC','XRP','BCH','XLM']:p=p[piece==int(seq or 1)]
        a=p.reindex(cal[(cal>=p.index.min())&(cal<=p.index.max())],method='ffill'); vals=a.values;idx=a.index.get_indexer(grp.day);assert np.all(idx>=0)
        lows=np.min(vals[np.minimum(idx[:,None]+np.arange(1,64),len(vals)-1)],axis=1)
        unscaled[grp.index]=lows/vals[idx]<=.70+1.e-14;scaled[grp.index]=(np.log(lows)-np.log(vals[idx]))*scale<=np.log(.9)
        for j in np.flatnonzero(abs(lows/vals[idx]-.7)<1e-12):ties.append([key,str(grp.day.iloc[j].date()),vals[idx[j]],lows[j],int(grp.y.iloc[j])])
        truncated.extend(grp.index[idx+63>=len(vals)])
    y=q.y.to_numpy();scores={'SWING':q.swing.values,'PLASTIC':q.plastic.values};btc=q.coin.eq('BTC').values;d=dict(coins=q.coin.nunique(),cases=len(q),collapses=y.mean(),detection=detect_b(scores,y,q.day.dt.to_period('Q').astype(str).values),bitcoin=dict(weeks=btc.sum(),collapses=y[btc].mean(),auc={k:auc1(v[btc],y[btc]) for k,v in scores.items()}))
    d['across_weeks_correlation'],d['within_weeks']=sectional(scores,y,q.day.values,list(scores),20)
    gg=np.ones(len(q),bool);gg[truncated]=False
    extra=dict(at_exact_boundary=ties,scale=scale,first=str(q.day.min().date()),last=str(q.day.max().date()),by_year=q.day.dt.year.value_counts().sort_index().to_dict(),scaled_mismatch=np.sum(scaled!=y),unscaled_mismatch=np.sum(unscaled!=y),short_windows=len(truncated),inclusive_hits=int(unscaled.sum()),inclusive_auc={k:auc1(v,unscaled) for k,v in scores.items()},auc_full_windows={k:auc1(v[gg],y[gg]) for k,v in scores.items()})
    return d,extra

def transfer():
    data=json.loads(out.read_text()); D,w,yr,X,Y,ok,K,U,F,Z,L,bill,diag=build_b();v=pd.read_pickle(root/'later12.pkl'); d=data['transfers']={}; x=data['transfer_checks']={}
    q=json.loads((root/'data/msci_world.json').read_text())['chart']['result'][0];p=pd.Series(q['indicators']['quote'][0]['close'],pd.to_datetime(q['timestamp'],unit='s').normalize()).dropna();p=p[~p.index.duplicated(keep='last')];a=p.iloc[1:];dates=D[w];mins=a.rolling(63).min().shift(-63);y=(mins<=a*.9).astype(float).where(mins.notna()).reindex(dates,method='ffill',tolerance=pd.Timedelta('7D')).values
    assert np.array_equal(y,v['ym'],equal_nan=True);x['msci_start']=str(p.index.min().date());x['msci_latest']=str(p.index.max().date());z=v['z'];sw=v['sw'];ref=v['us'];valid=np.isfinite(y+z+sw)&(yr>=1974); x['outcomes_closing_after_October']=np.sum(valid&(a.index.to_series().shift(-63).reindex(dates,method='ffill').values>D[-1].to_datetime64()))
    for lo,hi in [(1974,1989),(1990,2026),(1974,2026)]:
        m=valid&(yr>=lo)&(yr<=hi);d[f'MSCI World {lo} to {hi}']=dict(weeks=m.sum(),collapses=y[m].mean(),detection=detect_b({'SWING':sw[m],'PLASTIC':z[m]},y[m],yr[m]))
    l=np.log(p.reindex(D,method='ffill').values);mon=d['MSCI World, money']={};first=w[np.where((yr>=1974)&np.isfinite(z))[0][0]]
    for k,s in [('PLASTIC',z),('SWING',sw)]:
        h=positions(w,np.where(w>=first,s,np.nan),ref,len(D));mon[k]=trading(h[None,:],l[None,:],bill);mon[k]['from']=str(D[first+1].date())
    d['coins'],x['coins']=check_coins(v['coins']);save(data);print('Transfers',x,flush=True)
    # First code used only to replay the auxiliary deviation diagnostic, not to evaluate.
    sys.path.insert(0,str((root/'code').resolve()));import later12 as lt
    raw=np.log(p).diff().dropna();own=pd.DataFrame(lt.own(raw),index=raw.index).reindex(dates,method='ffill',tolerance=pd.Timedelta('7D'));XX=np.column_stack([own,X[0,:,13:]]).astype('f')[None];extra=[];deviations=[];state_abs=[]
    for r in range(3):
        states,cal=v['states'][r]; _,zs,kept,cs,mu,sd=lt.life_again(r,XX,set(states));extra.append(zs[55]);deviations.append(np.nanmax(abs(zs[:55]-F['PLASTIC',r])));state_abs.extend(np.max(abs(a-b)) for t in states for l1,l2 in zip(kept[t],states[t]) for a,b in zip(l1,l2));state_abs.extend(np.max(abs(cs[t]-cal[t])) for t in states)
    d['deviation']=max(deviations);x['snapshot_max_abs']=max(state_abs);x['msci_logits_max_abs']=np.nanmax(abs(np.mean(extra,0)-z)); data['transfer_comparison']=compare(d,json.loads((root/'later12.json').read_text()));print(data['transfer_comparison']);save(data)

if __name__=='__main__' and sys.argv[1]=='D':transfer()
