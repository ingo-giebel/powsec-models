from frozen import *
from statsmodels.stats.multitest import multipletests
nres=json.loads(P('../neural/run1/results.json').read_text())['candidates'];r=json.loads(P('../risk/results.json').read_text());q=json.loads(P('../global/failures.json').read_text());pairs={};typ={}
for name,c in nres.items():
 for t in ['S1','S7','F7','Q1','M1','M7']:
  x=c[t];(typ if t.startswith('M') else pairs)[name+t]=[x['p_present'],x['p_rules']]
for t,v in r['verdicts'].items():
 x=(r[t]['six_coins'] if t=='V1' else r[t])['candidates'][v['candidate']];pairs['R'+t]=[x['p_present'],x['p_rules']]
for row in next(x for x in q.values() if isinstance(x,list)):
 pairs[row['candidate']+row['target']]=[row['p_raw_all_opponents'],row['p_raw_rules_only']]
assert len(pairs)==63
for d in [pairs,pairs|typ]:
 for extra in [0,190]:
  for test in [max,lambda x:x[1]]:
   pv=[test(x) for x in d.values()]+[1.]*extra;padj=multipletests(pv,method='holm')[1];print(len(pv),round(float(min(padj)),5),' '.join(f'{k}:{v:.4f}' for k,v in zip(d,padj) if v<.05))
T=F['D5'];l=T.elapsed.values;M=np.log(l+T.seconds_left.values);w=np.log((100+T.high.values)/(100+T.low.values));z=(np.log(1209600/(1+T.actual.values/100))-M)/w;lim=(np.log(1209600/.95)-M)/w;pred=T['Published distribution'].values.copy();bl=T.blocks.values;e=T.epoch.values
for i in range(len(T)):
 old=(e<e[i])&(abs(bl-bl[i])<=201.6)
 if old.sum()>=50:pred[i]=(.5+np.sum(z[old]>=lim[i]))/(old.sum()+1)
print('D5',abs(pred-T['Past surprises'].values).max());T['rebuild']=pred
for lo,hi in [('2020-01-01','2022-12-31'),('2023-01-01','2026-12-22')]:
 d=T[T.actual.notna()];g=d.groupby('epoch').day.agg(['min','max']);u=d[d.epoch.isin(g[(g['min']>=lo)&(g['max']<=hi)].index)];loss=lambda name:((u[name]-u.event)**2).groupby(u.epoch).mean().mean();print('epochs',u.epoch.nunique(),[round(float(100*(1-loss('rebuild')/loss(o))),2) for o in ['pace, yes/no','ten minutes, yes/no','pace with chance']])
mac=np.load('macro.npz');x=mac['z'];y=mac['target'];t=I[371:];base=np.full(n,np.nan);base[t]=np.cumsum(y)[t-7]/(t-6);freq=logit(base);f=np.full(n,np.nan)
for i in range(0,n,7):
 u=I[371:i-6] if i>371 else []
 if len(u)<365:continue
 beta=0
 for _ in range(5):
  q=expit(freq[u]+x[u]*beta);beta+=(x[u]@(y[u]-q)-700*beta)/(700+np.sum(q*(1-q)*x[u]**2))
 f[i:i+7]=expit(freq[i:i+7]+x[i:i+7]*beta)
j=ix(7);err=lambda v:(v-y[j])**2
for t in [.5,base[j],roll(y,365)[j-7]]:print('P1',100*(1-err(f[j]).mean()/err(t).mean()),prob(err(t)-err(f[j]),7))
