import json,numpy as np
J=lambda f:json.load(open(f+'.json')); g=J('grid')['data']; at=J('attribution'); th=J('thresholds');vc=J('value-curve')
for k,v in th.items():
 print(k,v['n'],v['mean'],v['mean_abs']);print('cost LS/LF : hit, R2; LS intervals; positive hit and R2 gaps')
 for c,x in v['costs'].items():
  print(c,[round(y[t+'_both'][0]*100,3) for y in x.values() for t in ['hit','R2']],np.round(np.array([x['LS'][t+'_both'][1:] for t in ('hit','R2')])*100,2).tolist(),[round(y[t]['excess_both'][0]*100,2) for y in x.values() for t in ('direction','price_change')])
for k in ('1AB','7AB'):
 print(k,'net CAGR SD SR DD turn avgW netVsRisk RU5 FKO5 FKO5vRisk netDelta netDelta95')
 for name,x in g[k]['40/1/0/10'].items():
  if name not in ('model','synthetic5','stress5','Average','HAR two regimes','30-day mean','hold','constant','perfect1','synthetic40'):continue
  print(name,np.round(np.r_[np.array(x[0])[[0,1,2,3,4,5,6,7,9,13,16]],x[1][0],x[2][0]],4).tolist())
 print('flip',at[k]['synthetic5']);print('curve',[x for x in vc if str(x['horizon'])+'AB'==k and x['period']=='AB' and x['cost_bp']==10 and not x['band'] and x['loss_reduction_pct']==5]);print('stress sign',th[k]['hit_size_stress'])
print('DVOL',J('variance-private')['periods']['AB'])
