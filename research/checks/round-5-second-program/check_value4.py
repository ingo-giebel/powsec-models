import json
G=json.load(open('../value/grid.json'))['data']; cr=[];neg=0;tot=0
for k in ('1A','1B','7A','7B'):
    for s,v in G[k].items():
        tot+=1; a=v['model'][0][1]; neg+=a<=0
        if a<=0<v['synthetic5'][0][1]: cr.append((k,s,round(100*a,2),round(100*v['synthetic5'][0][1],2)))
print('compound: published <= 0 in',neg,'of',tot,'; 5% turns it positive in',len(cr)); [print('  ',c) for c in cr]
print('net pooled, published / 30-day / constant / hold-equal-risk gap of published; 30-day minus published [95%]')
for k in ('1AB','7AB'):
    for band in (0,5):
        for c in (0,5,10,25,50):
            v=G[k][f'40/1/{band}/{c}']; q=v['30-day mean']; print(k,'band',band,'cost',c,*['%.2f'%(100*v[z][0][0]) for z in ('model','30-day mean','constant')],'%.2f'%(100*v['model'][0][7]),'| %.2f [%.2f, %.2f]'%(100*q[1][0],100*q[2][0][0],100*q[2][0][1]),'turnover %.1f / %.1f'%(v['model'][0][5],q[0][5]))
n=0;w=0
for k in ('1AB','7AB'):
    for s,v in G[k].items(): n+=1; w+=v['30-day mean'][0][0]>v['model'][0][0]
print('30-day mean earns more than published in',w,'of',n,'pooled settings')
for k in ('devA',): pass
for k in ('1dev','7dev','1A','1B','7A','7B'):
    v=G[k]['40/1/0/10']; print(k,'published %.2f 30-day %.2f constant %.2f'%tuple(100*v[z][0][0] for z in ('model','30-day mean','constant')),'Sharpe %.2f %.2f %.2f'%tuple(v[z][0][3] for z in ('model','30-day mean','constant')),'maxfall %.0f %.0f %.0f hold %.0f'%tuple(100*v[z][0][4] for z in ('model','30-day mean','constant','hold')))
for k in ('1AB','7AB'):
    v=G[k]['40/1/0/10']; print(k,'fee5 vs published: synthetic5',[round(100*x,2) for x in (v['synthetic5'][1][13],*v['synthetic5'][2][13])],'30-day',[round(100*x,2) for x in (v['30-day mean'][1][13],*v['30-day mean'][2][13])],'RU5 (horizon-free) diff 30-day %.2f'%(100*v['30-day mean'][1][9]))
