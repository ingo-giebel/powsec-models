"""How much of the difficulty gain is left against the better of the two simple rules at each stage of an epoch?"""
import json,sys
sys.path.insert(0,'../round3-horizon/scripts')
import numpy as np, pandas as pd
import forecast as f
R='../history/'
adj=json.load(open(R+'adjustments.json')); cnt=json.load(open(R+'blkcnt-to-now.json')); anchor=json.load(open(R+'anchor.json'))['height']
names=[r['time'][:10] for r in cnt]; c=np.cumsum([int(r['BlkCnt']) for r in cnt]); c=c+anchor-c[names.index('2015-12-31')]
closes=[(d,int(h),f.seconds(d)+86400) for d,h in zip(names,c)]
st={r[1]//2016:r for r in adj if r[1]%2016==0 and r[0]>=f.seconds('2013-01-01')}
ep={k:(r[1],r[0],st[k+1][2]/r[2]-1 if k+1 in st else None) for k,r in st.items()}
t=f.difficulty(ep,closes,200); t=t[t.actual.notna()]
for k in ('no change','known part','pace','model'): t[k+' e']=(t[k]-t.actual).abs()
t['lead']=np.minimum(np.ceil((2016-t.blocks)/144).astype(int),14)
for nm,a,b in (('2016-22',207,380),('2023-26',381,485)):
    x=t[(t.epoch>=a)&(t.epoch<=b)]; g=x.groupby('epoch')[[k+' e' for k in ('no change','known part','pace','model')]].mean().mean(); print(nm,x.epoch.nunique(),g.round(3).to_dict(),'gain vs best single rule %.1f%%'%(100*(1-g['model e']/g[['no change e','known part e','pace e']].min())))
    l=x.groupby(['lead','epoch'])[['known part e','pace e','model e']].mean().groupby('lead').mean(); best=l[['known part e','pace e']].min(axis=1); w=x.groupby('lead').size()
    print('   hindsight best per lead: gain %.1f%%'%(100*(1-(l['model e']).mean()/best.mean())),' weighted by days %.1f%%'%(100*(1-(l['model e']*w).sum()/(best*w).sum())))
