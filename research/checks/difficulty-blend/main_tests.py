"""Second program: check the referee's new numbers (findings 1-5, 8) from stored results and with own code."""
import json,os,sys,warnings;warnings.filterwarnings('ignore')
import numpy as np,pandas as pd
B=os.path.abspath('../../../forecast-models')+'/'
sys.path.insert(0,'../../../repository/programs/python');sys.path.insert(1,B)
import forecast as f,fm
def holm(p):
    o=np.argsort(p);r=0;out=np.empty(len(p))
    for k,i in enumerate(o): r=max(r,(len(p)-k)*p[i]);out[i]=min(1,r)
    return out
C={s:json.load(open(B+f'confirmation-{s}.json')) for s in('coinbase','bitstamp')}
print('== 3 Holm per exchange');[print(s,{k:round(v,5) for k,v in c['holm'].items()}) for s,c in C.items()]
print('== 4 HAR against ours, stored losses')
for s,c in C.items():
    for r in c['history']:
        if r['target']=='V': L=r['loss'];print(s,r['h'],'V3 vs V1 %.2f%%'%(100*(1-L['V3 +falls']/L['V1 HAR'])),'V3 vs V2 %.2f%%'%(100*(1-L['V3 +falls']/L.get('V2 +weekday',np.nan))),'V1 vs best %.2f%%'%(100*r['gain']['V1 HAR']),'V3 vs best %.2f%%'%(100*r['gain']['V3 +falls']),'p V1',r['p']['V1 HAR'])
print('round2 files',[x for x in os.listdir(B+'round2')])
raw=lambda c:{k:min(v for v in [1]) for k in c}
