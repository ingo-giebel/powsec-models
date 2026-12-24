"""Post-lock audit. Keep rebuild.py frozen. Extend it in memory for ancillary fields and matched assumptions."""
import json,csv
import numpy as np,pandas as pd
from scipy import stats,signal,optimize
from sklearn.linear_model import LogisticRegression
from pathlib import Path
ref=json.load(open('../results.json')); blind=json.load(open('results.json'))
source=Path('rebuild.py').read_text().split("if __name__")[0]
pool=json.load(open('../../repository/data/mining-pools-and-bip110-2023-2026.json'))['daily_pool_snapshots']
clocks=[pd.Timestamp(a['as_of_utc']) for a in pool]
conv=[]
def check(result):conv.append(result.success);return result.fun
first=Path('../study.py').read_text(); exec(first[first.index('def garch_fit'):first.index('HX = har_X')].replace('key=lambda o: o.fun','key=check'))
def firstfit(r):
    w,a,b,v0=garch_fit(r)
    last=signal.lfilter([1],[1,-b],np.r_[v0,w+a*r*r])[-1]
    return np.array([w*1e4,a,b]),last*1e4

def calc(matched):
    code=source
    def sub(a,b):
        nonlocal code
        assert code.count(a)==1,a
        code=code.replace(a,b)
    sub('rows[name]=row;', '''
        if fam=='A':row['up']=np.mean(y>0)
        if fam=='B':row['corr_log']=np.corrcoef(np.log(y),np.log(q))[0,1]
        if fam=='C':row.update(below=np.mean(y<q[:,0]),above=np.mean(y>q[:,-1]))
        if fam=='D':
            row['clusters']=int(np.sum((y==1)&(np.r_[0,y[:-1]]==0)))
            store[per,key,name]=(q,y)
        if fam=='E':row.update(rmse=np.sqrt(np.mean((q-y)**2)),hit=np.mean(np.sign(y)==np.sign(q)))
        if fam=='F':row.update(median_rmse=np.sqrt(np.mean((q[:,1]-y)**2)),end=q[-1].tolist());store[name]=q
        rows[name]=row;''')
    sub('if name in refs:continue', '''row.update(best=best,skill=1-row['loss']/rows[best]['loss'])
            if fam=='B':row['gain_log']=1-row['log_mse']/min(rows[k]['log_mse'] for k in refs)
            if name in refs:continue''')
    sub('if j<20:continue','if j<11:continue')
    sub('E[ep]={}',"E[ep]={};store[ep]={'epoch':ep,'actual':(e.iloc[j+2].difficulty/e.iloc[j+1].difficulty-1)*100 if j+2<len(e) else None}")
    sub('E[ep][k]=v;',"store[ep][k]=v;E[ep][k]=v;")
    sub('if count>=pct*2016/100 and name not in E[ep]:epred',"if count>=pct*2016/100 and name not in E[ep]:store[ep]['done'+str(pct)]=count;epred")
    sub('rng=np.random.default_rng(42); H=len(b)', '''rng=ci(store) if MATCH else np.random.default_rng(42); H=len(b)
    if not MATCH:ci(store)''')
    if matched:
        sub('f.etf_net_flow_usd','f.etf_net_flow_btc');sub('f.cme_open_interest_btc.dropna().diff','np.log(f.cme_open_interest_btc.dropna()).diff')
        sub('np.mean((v-xx@a)**2)/2','np.var(v-xx@a,ddof=4)/2');sub('29+h+99','150')
        sub('fit(r2[1:i+1])','firstfit(r[1:i+1])');sub('p=max(ps.values())','p=ps[best]')
        sub('np.std(tr,ddof=1)','np.sqrt(h*r2[1:i+1].mean())');sub('for j in range(1,8)','for j in [7]')
        sub('np.sqrt(har[:,None])','np.log(har[:,None])');sub('a=np.zeros(xx.shape[1]);', 'return LogisticRegression(max_iter=500).fit(xx[:,1:],v).predict_proba(xt[None,1:])[0,1]\n        a=np.zeros(xx.shape[1]);')
        sub("pd.Timestamp(idx[t]+'T23:59:59Z')",'clocks[t]');sub("-end).total_seconds()","-pd.Timestamp(done.iloc[j].end_block_header_utc)).total_seconds()");sub('qs=np.quantile(sim,[.05,.5,.95],axis=0).T','qs=np.exp(lp.iloc[i1]+np.quantile(draws.cumsum(1),[.05,.5,.95],axis=0)).T')
    env=dict(__file__=str(Path('rebuild.py').resolve()),store={},MATCH=matched,ci=ci,LogisticRegression=LogisticRegression,firstfit=firstfit,clocks=clocks)
    exec(code,env); _,r=env['run'](); return r,env['store']

def ci(store):
    rng=np.random.default_rng(20261223)
    for key in ['down','abs']:
        for per in ['primary','earlier']:
            for k in ['rate','vol','joint']:
                q,y=store[per,key,k]; n=len(y); ids=(rng.integers(0,n-20,(2000,n//21+1,1))+np.arange(21)).reshape(2000,-1)[:,:n]; obs=y[ids]; a=obs.sum(axis=1); good=(a>0)&(a<n); a=a[good]; ranks=stats.rankdata(q[ids[good]],axis=1); auc=((ranks*obs[good]).sum(axis=1)-a*(a+1)/2)/(a*(n-a));store[per,key,k,'ci']=np.quantile(auc,[.025,.975])
    return rng

nm={'A':['mean','own','net','flows','pool'],'B':['last','ma30','mean','har','ewma','garch'],'C':['hist','normal','har'],'D':['rate','vol','joint'],'E':['zero','mean','last','price','pace25','pace50','pace75'],'F':['bootstrap','coupled']}
rename={'r2':'skill','gain':'skill','qlike':'loss','mse_log':'log_mse','pinball':'loss','brier':'loss','mae':'loss','sign':'hit'}

def flat(r,store):
    for fam in 'ABCDEF':
        orig=ref[fam] if fam!='F' else [dict(model=k,period='primary',**v) for k,v in ref[fam].items()]
        names=dict(zip(dict.fromkeys(t['model'] for t in orig),nm[fam],strict=True))
        for row in orig:
            key=str(row['h']) if 'h' in row else ('down' if row.get('event','').startswith('fall') else 'abs') if fam=='D' else 'epoch' if fam=='E' else 'fixed'; per='primary' if row['period']=='primary' else 'earlier'; name=names[row['model']]; group=r[fam][key][per]; x=group[name]
            for k,v in row.items():
                if k in ['model','period','event'] or v is None:continue
                if k=='h':val=int(key)
                elif k=='better':val=x['skill']>0
                elif k=='best_benchmark':val=names[v]==x['best'];v=True
                elif k=='mae_none':val=group['zero']['loss']
                elif k=='auc_ci':val=store[per,key,name,'ci']
                else:val=x[rename.get(k,k)]
                for j,(a,b) in enumerate(zip(np.atleast_1d(v),np.atleast_1d(val),strict=True)):
                    yield (fam,per,key,name,k if np.ndim(v)==0 else k+str(j)),(float(a),float(b))
    for row in ref['E_rows']:
        for k,v in row.items():
            if k=='end':continue
            yield ('E','detail',str(row['epoch']),k,k),(float(v),float(store[row['epoch']]['zero' if k=='none' else k]))
    for j,row in enumerate(ref['F_bands']):
        for i,k in enumerate(['q05','q50','q95']):yield ('F','detail',str(j+1),'bootstrap',k),(row[i],store['bootstrap'][j,i])

def main():
    rb,sb=calc(False);rm,sm=calc(True); print('converged',sum(conv),len(conv)); print('max persistence',max(sum(a[1:]) for a in rm['garch_fits'].values()))
    for fam in 'ABCDEF':
        for h,per in blind[fam].items():
            for p,group in per.items():
                for name,row in group.items():
                    for k,v in row.items():
                        if v is not None:assert rb[fam][h][p][name][k]==v,(fam,h,name,k)
    f0=dict(flat(rb,sb));f1=dict(flat(rm,sm));print('cells',len(f0));out=[];bad=[];large=[]
    for label,(a,b) in f0.items():
        c=f1[label][1]; big=abs(a-b)>.02*abs(a) and abs(a-b)>1e-13
        if big:large.append(label)
        if not np.isclose(a,c,rtol=1e-6,atol=1e-9):bad.append((label,a,c))
        out.append([*label,a,b,c,int(big)])
    print('>2%',len(large),'unmatched',len(bad),bad[:8]);print('large by family',pd.Series([x[0] for x in large]).value_counts()); print('changed better',[x for x in large if x[-1]=='better']);print('B/C', [x for x in large if x[0] in 'BC'])
    with open('comparison.csv','w') as f:
        w=csv.writer(f);w.writerow(['family','window','horizon_event_or_detail','name','metric','first','blind','matched','over2pct']);w.writerows(out)
    for k in ['down','abs']:
        print(k,rb['D'][k]['primary']['rate']['clusters'])
    cp=ref['E_rows'][-21:];print('threshold mean fractions',[np.mean([r['done'+str(k)]/2016 for r in cp]) for k in [25,50,75]])
    print('F relative error max',np.max(abs(sb['bootstrap']/np.array(ref['F_bands'])-1)))
if __name__=='__main__':main()
