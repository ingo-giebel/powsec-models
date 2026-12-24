import json,os,sys,warnings;warnings.filterwarnings('ignore')
import numpy as np
R='../../../repository/'
sys.path.insert(0,R+'programs/python');import forecast as f
B='../../../forecast-models/'
raw={k:(tuple(v[q] for q in('open','high','low','close')) if isinstance(v,dict) else tuple(v)) for k,v in json.load(open(B+'round2/bitstamp.json')).items()}
raw={k:v for k,v in raw.items() if '2011-08-18'<=k<='2026-12-22'};m=f.Market(raw);n=len(m.days)
F,e=f.fall_risk(m,range(500,n,7),7);L={k:(v-e)**2 for k,v in F.items()}
out={}
for a,b in(('2019-01-01','2026-12-22'),('2019-01-01','2022-12-31'),('2023-01-01','2026-12-22')):
    d=np.arange(m.days.index(a),min(m.days.index(b),n-1-7)+1)
    r=f.compare_twice(L,d,7);out[a+'..'+b]=r;print(a,b,{k:round(float(np.mean(v[d])),6) for k,v in L.items()},r)
json.dump(out,open('fall-one-year.json','w'),indent=1)
r2=json.load(open(B+'round2/results2.json'));print(json.dumps(r2)[:200] if isinstance(r2,list) else list(r2))
