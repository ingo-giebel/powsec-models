"""Reader check (independent read 4, statistics): paper line 143 says the later replacement of the swing model "did not
create the pass".  Evidence is given for the two swing forecasts only.  Here the 4% move and the range are rebuilt with the
swing model selected first in the first plan (V5 average, one day) on 2016-07..2022-12, Coinbase with the repaired candle.
Functions fm.volatility, fm.large_move, fm.ranges, fm.pval of the research folder are used read-only.
Run: python3.14 -B check_first_choice_move.py
"""
import json,sys,warnings;warnings.filterwarnings('ignore')
import numpy as np,pandas as pd
from scipy import stats
RES='../../../forecast-models'
OUT='out'
sys.path.insert(0,RES);import fm
T=pd.Timestamp
H=json.load(open(RES+'/history/coinbase-to-now.json'));days=sorted(H);ix={d:i for i,d in enumerate(days)}
col=lambda k:np.array([H[d][k] for d in days],float)
C=np.log(col('close'));gk=np.maximum(fm.garman_klass(np.log(col('open')),np.log(col('high')),np.log(col('low')),C),1e-8)
r=np.r_[0,np.diff(C)];dow=np.array([T(d).dayofweek for d in days])
F,y=fm.volatility(gk,r,dow,1)
a,b='2016-07-01','2022-12-31';O=np.arange(ix[a],ix[b])
def score(name,L,rules,cand):
    O2=O[np.all([np.isfinite(L[k][O]) for k in rules+[cand]],0)]
    m={k:L[k][O2].mean() for k in rules+[cand]};best=min(rules,key=lambda k:m[k])
    p=max(fm.pval(L[q][O2]-L[cand][O2],1) for q in rules)
    print(f'{name:34s} n {len(O2)} best {best:22s} gain {100*(1-m[cand]/m[best]):6.2f}%  p {p:.2g}')
out={}
for v in ('V3 +falls','V5 average'):
    p,e,yy=fm.large_move(C,F[v],dow);S={k:np.where(np.isfinite(yy),(f-e)**2,np.nan) for k,f in p.items()}
    score(f'4% move on {v} (Brier)',S,['base rate','base rate, weekday'],'model')
    q,yy2=fm.ranges(C,F[v],dow,1);TAU=fm.TAU
    P={k:np.mean(np.maximum(TAU*(yy2[:,None]-w),(TAU-1)*(yy2[:,None]-w)),1) for k,w in q.items()}
    score(f'90% range on {v} (pinball)',P,['history','history, weekday'],'model')
