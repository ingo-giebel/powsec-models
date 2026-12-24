"""Round-two auxiliary nine members: freeze original development selections and recompute full-family stress p-values."""
from reconciled import *
from scipy.stats import t

def extra(w):
    x=candles('round2/bitstamp',False).loc[:'2026-12-22'];idx=x.index;cm=df('round2/cm').reindex(idx);v=x.v.clip(lower=1e-7);c=np.log(x.close);fee=cm.FeeTotNtv.astype(float);hr=np.log(cm.HashRate.astype(float).rolling(30).mean());mv=np.log(cm.CapMVRVCur.astype(float));out={}
    def means(series,windows):return [np.log(series.rolling(j).mean()) for j in windows]
    def add(name,h,y,p,rules,loss=sq):
        register(out,name,idx,(idx>='2019-01-01')&(idx+day*h<=idx[-1]),y,p,{str(i):u for i,u in enumerate(rules)},loss)
    f=means(fee,[1,7,30]);y=np.log(fee.rolling(30).mean().shift(-30));add('F30',30,y,ols(f+[np.log(cm.BlkCnt.astype(float)),np.log(v.rolling(7).mean())],y,30,500,w),f)
    for h in (30,90):
        for name,y,X in [('G',hr.diff(h).shift(-h),[hr.diff(30),hr.diff(90)]),('P',c.diff(h).shift(-h),[mv])]:
            add(name+str(h),h,y,ols(X,y,h,500,w),[np.zeros(len(y)),y.shift(h).expanding().mean()]+([hr.diff(h)] if name=='G' else []))
    y=(x.low.rolling(30).min().shift(-30)<=.8*x.close).astype(float);add('S30',30,y,logit(means(v,[7,30,90]),y,30,500,w),[y.shift(30).expanding().mean(),y.shift(30).rolling(365).mean()])
    for h in (7,30):
        y=v.rolling(h).mean().shift(-h);neg=c.diff().clip(upper=0);X=means(v,[1,7,30])+([neg,neg.rolling(7).sum()] if h==7 else means(v,[90]));p=ols(X,np.log(y),h,500,w);est=np.exp(p+.5*((np.log(y)-p)**2).shift(h).rolling(w,min_periods=60).mean())
        if h==30:add('V30',30,y,est,[v.rolling(30).mean(),v.rolling(90).mean(),v.expanding().mean()],qlike)
        yy=c.diff(h).shift(-h);sd=np.sqrt(h*est);z=yy/sd
        def interval(s,n):return np.column_stack([s.shift(h).rolling(n,min_periods=150).quantile(q) for q in [.05,.95]])
        add('R'+str(h),h,yy,interval(z,w)*sd.to_numpy()[:,None],[interval(yy,20000),interval(yy,365)],pin)
    return out

def stats(name,d):
    h=int(name[1:]) if name!='S10' else 7
    def nw(x):
        n=len(x);z=x-x.mean();q=max(7,h-1);s=z@z+sum(2*(1-j/(q+1))*(z[j:]@z[:-j]) for j in range(1,q+1));return t.sf(x.sum()/np.sqrt(s)*np.sqrt((n-h)*(n-h+1))/n,n-1)
    return max(nw((d[u]-d.model).values) for u in d.columns[1:])
for w in [20000,1461]:
    out=extra(w);r2(out,False,w,False)
    for yr in ([None]+list(range(2019,2027)) if w==20000 else [None]):
        rows={}
        for k,(d,*_) in out.items():
            if yr is not None:d=d[d.index.year!=yr]
            rows[k]={'NW':stats(k,d)}
            if w==20000 and yr is None:rows[k]['MBB']=max(boot((d[u]-d.model).values,28) for u in d.columns[1:])
        tab=pd.DataFrame.from_dict(rows,orient='index');
        for col in list(tab):tab[col+'Holm']=multipletests(tab[col],method='holm')[1]
        print('window',w,'omitted',yr);print(tab if yr is None else tab.loc[['F1','F7','S10']]);
