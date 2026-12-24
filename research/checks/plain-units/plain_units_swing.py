"""Reader check (independent read 4, statistics): plain units of the swing forecasts by year.
Measure used in Table 5 of the paper for the swings: mean absolute miss of daily volatility in percentage points.
Adds: the same measure for 2023-2026, the bias (mean forecast minus mean outcome), and a Newey-West test of the
model's absolute miss against that of the simple rule with the smallest absolute miss (code fm.pval, read-only).
Run: python3.14 -B plain_units_swing.py [coinbase|bitstamp]
"""
import json,sys,warnings;warnings.filterwarnings('ignore')
import numpy as np,pandas as pd
RES='../../../forecast-models'
OUT='out'
sys.path.insert(0,RES);import fm
T=pd.Timestamp
SRC=sys.argv[1] if len(sys.argv)>1 else 'coinbase'
if SRC=='coinbase': H=json.load(open(RES+'/history/coinbase-to-now.json'))
else:
    H=json.load(open(RES+'/round2/bitstamp.json'));H={d:dict(open=v[0],high=v[1],low=v[2],close=v[3]) for d,v in H.items() if '2015-07-20'<=d<='2026-12-22'}  # [open, high, low, close]; same start as the research files
days=sorted(H);ix={d:i for i,d in enumerate(days)};col=lambda k:np.array([H[d][k] for d in days],float)
C=np.log(col('close'));gk=fm.garman_klass(np.log(col('open')),np.log(col('high')),np.log(col('low')),C);gk=np.maximum(gk,1e-8)
r=np.r_[0,np.diff(C)];dow=np.array([T(d).dayofweek for d in days]);yr=np.array([int(d[:4]) for d in days])
out={'source':SRC}
def block(h):
    F,y=fm.volatility(gk,r,dow,h)
    rules=[k for k in F if k[0]!='V' and (h==1 or 'weekday' not in k)]
    sd=100*np.sqrt(y);P={k:100*np.sqrt(F[k]) for k in F}
    A={k:np.abs(sd-P[k]) for k in F}          # absolute miss, points
    res={}
    groups={'2016-2022':('2016-07-01','2022-12-31'),'2023-2026':('2023-01-01','2026-12-22')}
    for yy in range(2016,2027): groups[str(yy)]=(f'{yy}-01-01',f'{yy}-12-31')
    for g,(a,b) in groups.items():
        if a<days[0]: a=days[0]
        if b>days[-1]: b=days[-1]
        O=np.arange(ix[a],ix[b]-h+1);O=O[np.all([np.isfinite(A[k][O]) for k in rules+['V3 +falls']],0)]
        mae={k:float(A[k][O].mean()) for k in rules+['V3 +falls']};q={k:float((y[O]/F[k][O]-np.log(y[O]/F[k][O])-1).mean()) for k in rules+['V3 +falls']}
        bm=min(rules,key=lambda k:mae[k]);bq=min(rules,key=lambda k:q[k])
        res[g]=dict(n=int(len(O)),mean_vol_points=round(float(sd[O].mean()),3),
            mae_best_rule=[bm,round(mae[bm],3)],mae_model=round(mae['V3 +falls'],3),
            mae_gain_pct=round(100*(1-mae['V3 +falls']/mae[bm]),2),
            qlike_best_rule=[bq,round(q[bq],4)],qlike_model=round(q['V3 +falls'],4),qlike_gain_pct=round(100*(1-q['V3 +falls']/q[bq]),2),
            p_mae_model_vs_mae_best_rule=float(fm.pval(A[bm][O]-A['V3 +falls'][O],h)),
            p_mae_model_vs_qlike_best_rule=float(fm.pval(A[bq][O]-A['V3 +falls'][O],h)),
            bias_model=round(float((P['V3 +falls'][O]-sd[O]).mean()),3),bias_best_rule=round(float((P[bm][O]-sd[O]).mean()),3),
            median_miss_model=round(float(np.median(A['V3 +falls'][O])),3),median_miss_best_rule=round(float(np.median(A[bm][O])),3),
            mae_fixed_comparator=round(float(A['30-day mean' if h==7 else '7-day mean, weekday'][O].mean()),3))
    return res
out['swing_1_day']=block(1);out['swing_7_days']=block(7)
json.dump(out,open(f'{OUT}/plain_units_swing_{SRC}.json','w'),indent=1,default=float)
for k in ('swing_1_day','swing_7_days'):
    print('==',SRC,k)
    for g,v in out[k].items():
        print(f"{g:9s} n {v['n']:4d} vol {v['mean_vol_points']:5.2f} | MAE rule {v['mae_best_rule'][0]:22s} {v['mae_best_rule'][1]:5.3f} model {v['mae_model']:5.3f} gain {v['mae_gain_pct']:6.1f}% p {v['p_mae_model_vs_mae_best_rule']:.3f} | QLIKE rule {v['qlike_best_rule'][0]:22s} {v['qlike_best_rule'][1]:.4f} model {v['qlike_model']:.4f} gain {v['qlike_gain_pct']:5.1f}% | bias model {v['bias_model']:+.3f} rule {v['bias_best_rule']:+.3f} | median model {v['median_miss_model']:.3f} rule {v['median_miss_best_rule']:.3f} | vs fixed comparator {v['mae_fixed_comparator']:.3f} gain {100*(1-v['mae_model']/v['mae_fixed_comparator']):+.1f}%")
