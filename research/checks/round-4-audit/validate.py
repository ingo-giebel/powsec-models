from data import *
import pandas as pd
from hashlib import sha256
from pathlib import Path
from collections import Counter
exec(open('figures.py').read().split('doc=')[0]);g=get('global/results');doc=git('paper/figures/inputs/other-models.json')
for j in ('D1','D7','D30'):
 base=g['tests'][j]['rules']['past frequency']['AB'];percent=g['diagnoses']['ladder'][j]['c hindsight']['AB'];print(j,percent,'vs 0.5',100*(1-base*(1-percent/100)/.25))
rows=git('research/register.json')['entries'];print(Counter((r['round'],r['kind']) for r in rows if r['kind'] in ['test','repeat']))
s=Path('../followup-coins/run.py').read_text();print('original hash candidate',sha256(s.replace('np.diff(q["close"])','np.diff(np.log(q["close"]))').encode()).hexdigest());
for coin,b in a.items():
 if coin=='btc':continue
 d=pd.DatetimeIndex(b['days']);n=len(d);g=pd.Series(b['var']);r=pd.Series(b['close']).diff().fillna(0).clip(upper=0);tom=(d.dayofweek+1)%7;A=np.c_[np.ones(n),np.log(g),np.log(g.rolling(7).mean()),np.log(g.rolling(30).mean()),r,r.rolling(7).sum()];
 for h in (1,7):
  X=np.c_[A,tom==5,tom==6,tom==0] if h==1 else A;y=np.log(g.rolling(h).mean().shift(-h)).values/2;u=b['forecasts']['M'+str(h)]['model'];e=[]
  for i in np.flatnonzero(np.isfinite(u)):
   if i<120:continue
   s=slice(29,i+1-h);w=np.linalg.solve(X[s].T@X[s],X[s].T@y[s]);e.append(np.exp(X[i]@w)/u[i]-1)
  print(coin,h,max(abs(np.array(e))));assert max(abs(np.array(e)))<1e-8
