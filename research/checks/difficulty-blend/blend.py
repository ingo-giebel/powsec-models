"""Second program: finding 5 (simple blend of the two difficulty rules) and finding 1 (one-year rules, whole test period, 7/12-fold Bonferroni)."""
import json,os,sys,warnings;warnings.filterwarnings('ignore')
import numpy as np,pandas as pd
from scipy import stats
sys.path.insert(0,'../../../repository/programs/python');import forecast as f
ep,cl=f.blocks('2026-12-06');T=f.difficulty(ep,cl,207)
for nm,a,b,s in(('2016-07..2022-12',207,380,'2016-07-01'),('2023-01..2026-12',381,485,'2023-01-01')):
    t=T[(T.epoch>=a)&(T.epoch<=b)&T.actual.notna()].copy();w=t.blocks/2016;t['blend']=w*t.pace+(1-w)*t['known part']
    e=t[['no change','known part','pace','model','blend']].sub(t.actual,axis=0).abs().groupby(t.epoch).mean()
    print(nm,len(e),e.mean().round(3).to_dict(),'model beats blend p %.4f'%stats.wilcoxon(e.blend-e.model,alternative='greater').pvalue,'two-sided %.4f'%stats.wilcoxon(e.blend-e.model).pvalue)
sys.path.insert(0,'../../independent-read-3/fold')
B=os.path.abspath('../../../forecast-models')+'/'
def load(p):
    d=json.load(open(p));return {k:(tuple(v[q] for q in('open','high','low','close')) if isinstance(v,dict) else tuple(v)) for k,v in d.items()}
S=lambda x,k:pd.Series(x).rolling(k,min_periods=30).mean().to_numpy()
M=pd.DataFrame(json.load(open(B+'round2/cm.json')));M.index=M.time.str[:10];raw={k:v for k,v in load(B+'round2/bitstamp.json').items() if '2011-08-18'<=k<='2026-12-22'};m=f.Market(raw)
fee=pd.to_numeric(M.FeeTotNtv).reindex(m.days).to_numpy();cnt=pd.to_numeric(M.BlkCnt).reindex(m.days).to_numpy();n=len(m.days)
for h in(1,7):
    F=f.fee_forecasts(m,fee,cnt,h,range(500,n));act=np.log(f.later_mean(fee,h));plain=dict(F);F['90']=np.log(S(fee,90));F['365']=np.log(S(fee,365))
    for p,a,b in(('all','2019-01-01','2026-12-22'),('A','2019-01-01','2022-12-31'),('B','2023-01-01','2026-12-22')):
        d=np.arange(m.days.index(a),min(m.days.index(b),n-1-h)+1);r=f.compare({k:(v-act)**2 for k,v in F.items()},d,h)
        med={k:round(100*float(np.median(np.abs(np.expm1(v-act))[d])),1) for k,v in F.items()};print('fees',h,p,r['count'],r['best_simple_rule'],round(r['error_reduction_percent'],2),'p %.2g x12 %.2g'%(r['p_value'],12*r['p_value']),'median miss',med)
