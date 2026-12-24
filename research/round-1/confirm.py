import json,sys,urllib.request,datetime as dt,os
import numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
from scipy import stats
import fm
T=pd.Timestamp
def score(name,h,S,bench,cands,O,years,extra=None):
    O=O[np.all([np.isfinite(S[k][O]) for k in bench+cands],0)];m={k:S[k][O].mean() for k in bench+cands};b=min(bench,key=lambda k:m[k]);r=dict(target=name,h=h,n=len(O),best=b,loss=m,gain={k:1-m[k]/m[b] for k in cands},p={k:max(fm.pval(S[q][O]-S[k][O],h) for q in bench) for k in cands})
    r['years']={k:{int(y):round(1-S[k][O[years[O]==y]].mean()/S[b][O[years[O]==y]].mean(),3) for y in np.unique(years[O])} for k in cands}
    if extra:r.update(extra(O))
    return r
def run(days,o,h_,l,c,epochs,snaps,first,a,b,ep_a,ep_b,gkcheck=None):
    dow=np.array([T(d).dayofweek for d in days]);yr=np.array([int(d[:4]) for d in days]);ix={d:i for i,d in enumerate(days)};C=np.log(c);gk=fm.garman_klass(np.log(o),np.log(h_),np.log(l),C);bad=int((gk<=0).sum());gk=np.maximum(gk,1e-8);r=np.r_[0,np.diff(C)];res=[]
    print('days',len(days),'nonpositive GK',bad)
    for h in (1,7):
        O=np.arange(ix[a],ix[b]-h+1);F,y=fm.volatility(gk,r,dow,h);Q={k:y/f-np.log(y/f)-1 for k,f in F.items()};bench=[k for k in F if k[0]!='V' and (h==1 or 'weekday' not in k)];ca=['V1 HAR','V2 +weekday','V3 +falls','V5 average'] if h==1 else ['V1 HAR','V3 +falls','V5 average']
        res.append(score('V',h,Q,bench,ca,O,yr,lambda O:dict(corr={k:round(float(np.corrcoef(np.log(F[k][O]),np.log(y[O]))[0,1]),3) for k in ca+['30-day mean']})))
        if h==1:
            for v in ('V3 +falls','V5 average'):
                q,yy=fm.ranges(C,F[v],dow,1);P={k:np.mean(np.maximum(fm.TAU*(yy[:,None]-w),(fm.TAU-1)*(yy[:,None]-w)),1) for k,w in q.items()};res.append(score('R '+v,1,P,['history','history, weekday'],['model'],O,yr,lambda O:dict(coverage={k:round(float(np.mean((yy[O]>=w[O,0])&(yy[O]<=w[O,1]))),3) for k,w in q.items()},width={k:round(float(np.mean(w[O,1]-w[O,0])),4) for k,w in q.items()})))
            p,e,yy=fm.large_move(C,F['V3 +falls'],dow);S={k:np.where(np.isfinite(yy),(f-e)**2,np.nan) for k,f in p.items()}
            def au(O):
                rk=stats.rankdata(p['model'][O]);n1=e[O].sum();n0=len(O)-n1;top=O[np.argsort(-p['model'][O])[:len(O)//5]];return dict(auc=float((rk[e[O]].sum()-n1*(n1+1)/2)/(n1*n0)),events=int(n1),top_fifth=float(e[top].mean()),rest=float(e[np.setdiff1d(O,top)].mean()))
            res.append(score('L',1,S,['base rate','base rate, weekday'],['model'],O,yr,au))
        y=np.full(len(C),np.nan);y[:-h]=C[h:]-C[:-h];lag=lambda k:np.r_[np.full(k,np.nan),C[k:]-C[:-k]];XP={'P1 momentum':np.sign(lag(28))[:,None],'P3 weekend':np.c_[np.where(dow==6,lag(2),0),np.where(dow==6,0,r)]};G={'no change':np.zeros(len(C))}
        for k,X in XP.items():
            f=np.full(len(C),np.nan)
            for t in range(300,len(C)):
                q=np.arange(28,t-h+1);m,s=X[q].mean(0),X[q].std(0)+1e-12;Z=(X[q]-m)/s;bb=np.linalg.solve(Z.T@Z+1e-9*np.eye(Z.shape[1]),Z.T@(y[q]-y[q].mean()));f[t]=y[q].mean()+(X[t]-m)/s@bb
            G[k]=f
        res.append(score('P',h,{k:(y-f)**2 for k,f in G.items()},['no change'],list(XP),O,yr,lambda O:dict(hit={k:round(float(np.mean(np.sign(f[O])==np.sign(y[O]))),3) for k,f in G.items() if k!='no change'},up=round(float(np.mean(y[O]>0)),3))))
    R=fm.difficulty(epochs,snaps,first);R=R[R.act.notna()&(R.epoch>=ep_a)&(R.epoch<=ep_b)];nm=['none','known','pace','D1','D2']
    for k in nm:R['e_'+k]=(R[k]-R.act).abs()
    g=R.groupby('epoch')[['e_'+k for k in nm]].mean();D=dict(epochs=len(g),mae=g.mean().round(3).to_dict(),p={c:max(float(stats.wilcoxon(g['e_'+b]-g['e_'+c],alternative='greater').pvalue) for b in ('none','known','pace')) for c in ('D1','D2')},coverage={c:round(float(((R.act>=R[c+'lo'])&(R.act<=R[c+'hi'])).mean()),3) for c in ('D1','D2')},progress={q:{k:round(float(R[R.n>=q/100*2016].groupby('epoch').first()['e_'+k].mean()),2) for k in nm} for q in (0,10,25,50,75)})
    return res,D
def show(res,D):
    for w in res: print('\n',w['target'],'h',w['h'],'n',w['n'],'best simple:',w['best'],'\n   gain',{k:f'{100*v:.1f}%' for k,v in w['gain'].items()},'p',{k:f'{v:.2g}' for k,v in w['p'].items()},{k:v for k,v in w.items() if k not in('target','h','n','best','gain','p','loss','years')},'\n   years',{k:{y:f'{100*x:.0f}%' for y,x in v.items()} for k,v in w['years'].items()})
    print('\n D',json.dumps(D))
if __name__=='__main__':
    REPO=sys.argv[1]; L=lambda n: json.load(open(f'{REPO}/data/{n}'))
    # A. identity with models.py on 2023-2026
    s=pd.DataFrame(L('btc-spot-and-ai-index-daily-2023-2026.json')['daily_observations']);E=pd.DataFrame(L('btc-consensus-epochs-2023-2026.json')['epochs']).set_index('epoch_index');dif=E.difficulty.astype(float);days=list(s.date_utc);ix={d:i for i,d in enumerate(days)};sec=lambda t:T(t).timestamp()
    ep={k:(int(E.start_height[k]),sec(E.prev_epoch_end_header_utc[k]),dif[k+1]/dif[k]-1 if k+1 in dif else None) for k in E.index};sn=[(ix[p['date_utc']],int(p['block_height_end']),sec(p['as_of_utc'])) for p in L('mining-pools-and-bip110-2023-2026.json')['daily_pool_snapshots']]
    a=run(days,*[s[f'btc_{k}_usd'].to_numpy(float) for k in ('open','high','low','close')],ep,sn,393,'2026-02-17',days[-1],464,484);old=json.load(open('results.json'))
    v=[x for x in old['rows'] if x['target'][0]=='V' and x['h']==1][0]['test'];print('identity V3',a[0][0]['loss']['V3 +falls'],v['loss']['V3 +falls'],'D2',a[1]['mae']['e_D2'],old['D']['test']['mae']['e_D2'])
    # B. untouched history
    SRC=sys.argv[2];H=json.load(open('history/coinbase-daily.json'));BS=json.load(open('history/bitstamp-daily.json'));H=BS if SRC=='bitstamp' else {**H,'2017-04-15':BS['2017-04-15']};days=sorted(d for d in H if d<='2022-12-31');ix={d:i for i,d in enumerate(days)};col=lambda k:np.array([H[d][k] for d in days],float)
    if not os.path.exists('history/blkcnt.json'):
        u='https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=btc&metrics=BlkCnt&frequency=1d&start_time=2013-01-01&end_time=2023-01-05&page_size=10000';json.dump(json.load(urllib.request.urlopen(u,timeout=60))['data'],open('history/blkcnt.json','w'))
        json.dump(json.load(urllib.request.urlopen(urllib.request.Request('https://mempool.space/api/v1/mining/blocks/timestamp/1451606399',headers={'User-Agent':'research-script/1.0'}),timeout=60)),open('history/anchor.json','w'))
    B={x['time'][:10]:int(x['BlkCnt']) for x in json.load(open('history/blkcnt.json'))};an=json.load(open('history/anchor.json'));bd=sorted(B);cum=np.cumsum([B[d] for d in bd]);off=an['height']-cum[bd.index('2015-12-31')];hgt={d:int(c+off) for d,c in zip(bd,cum)}
    A=sorted(json.load(open('history/adjustments.json')),key=lambda x:x[1]);A=[x for x in A if x[1]>=0];ad={x[1]//2016:x for x in A if x[1]%2016==0}
    chk=[(d,hgt[d]) for d in ('2017-07-14','2022-12-31')];print('height check',chk)
    ep={k:(x[1],x[0],ad[k+1][2]/x[2]-1 if k+1 in ad else None) for k,x in ad.items() if x[0]>=sec('2013-01-01T00:00:00Z') and x[0]<sec('2023-01-05T00:00:00Z')}
    sn=[(i,hgt[d],sec(d+'T00:00:00Z')+86400) for i,d in enumerate(bd) if d in hgt];ea=min(k for k in ep if k+1 in ep and ep[k+1][1]>=sec('2016-07-01T00:00:00Z'));eb=max(k for k in ep if k+1 in ad and ad[k+1][0]<sec('2023-01-01T00:00:00Z'))
    print('epochs with data from',min(ep),'scored',ea,eb,'parameters',min(ep));b=run(days,col('open'),col('high'),col('low'),col('close'),ep,sn,ea,'2016-07-01','2022-12-31',ea,eb)
    print('\n==== HISTORY 2016-2022');show(*b)
    R=b[0];g=lambda t,h,k:[x for x in R if x['target']==t and x['h']==h][0]['p'][k];cl={'V3 one day':g('V',1,'V3 +falls'),'V5 one day':g('V',1,'V5 average'),'V3 seven days':g('V',7,'V3 +falls'),'D2':b[1]['p']['D2'],'R one day':g('R V3 +falls',1,'model'),'L one day':g('L',1,'model'),'P1 seven days':g('P',7,'P1 momentum')};hp=dict(zip(cl,fm.holm(np.array(list(cl.values())))));print('\nHOLM',{k:float(f'{v:.3g}') for k,v in hp.items()})
    json.dump(dict(history=b[0],D=b[1],holm=hp),open(f'confirmation-{SRC}.json','w'),indent=1,default=float)
