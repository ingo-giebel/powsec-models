"""Coinbase 2015-07-20 to yesterday; scores 2025-01-01..2026-12-06 and the 16 new days with the long history."""
import json,sys,urllib.request,datetime as dt,time,warnings; warnings.filterwarnings('ignore')
import numpy as np,pandas as pd,fm,confirm
from pathlib import Path
get=lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'research-script/1.0'}),timeout=60))
H=json.load(open('history/coinbase-daily.json'));H['2017-04-15']=json.load(open('history/bitstamp-daily.json'))['2017-04-15'];y=dt.datetime.now(dt.timezone.utc).date()-dt.timedelta(days=1);a=dt.date(2023,1,1)
while a<=y:
    b=min(a+dt.timedelta(days=299),y)
    for k in get(f'https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity=86400&start={a}T00:00:00Z&end={b}T00:00:00Z'):
        d=dt.datetime.fromtimestamp(k[0],dt.timezone.utc).date().isoformat()
        if d<=y.isoformat(): H[d]=dict(low=k[1],high=k[2],open=k[3],close=k[4])
    a=b+dt.timedelta(days=1);time.sleep(.3)
json.dump(H,open('history/coinbase-to-now.json','w'));days=sorted(H);print(len(days),days[-1],H[days[-1]])
S=pd.DataFrame(json.load(open(sys.argv[1]+'/data/btc-spot-and-ai-index-daily-2023-2026.json'))['daily_observations']).set_index('date_utc');dv=[abs(np.log(H[d]['close']/S.btc_close_usd[d])) for d in S.index if d in H];print('Coinbase vs repository close: max log difference',max(dv))
u='https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=btc&metrics=BlkCnt&frequency=1d&start_time=2013-01-01&page_size=10000';j=get(u);print('CoinMetrics to',j['data'][-1],'more' if 'next_page_url' in j else '');json.dump(j['data'],open('history/blkcnt-to-now.json','w'))
an=json.load(open('history/anchor.json'));B={x['time'][:10]:int(x['BlkCnt']) for x in j['data']};bd=sorted(B);cum=np.cumsum([B[d] for d in bd]);off=an['height']-cum[bd.index('2015-12-31')];hg={d:int(c+off) for d,c in zip(bd,cum)}
P={p['date_utc']:p['block_height_end'] for p in json.load(open(sys.argv[1]+'/data/mining-pools-and-bip110-2023-2026.json'))['daily_pool_snapshots']};print('height difference to repository',max(abs(hg[d]-P[d]) for d in P if d in hg),'tip',get('https://mempool.space/api/blocks/tip/height'))
A={x[1]//2016:x for x in get('https://mempool.space/api/v1/mining/difficulty-adjustments/all') if x[1]%2016==0};sec=lambda t:pd.Timestamp(t).timestamp()
ep={k:(x[1],x[0],A[k+1][2]/x[2]-1 if k+1 in A else None) for k,x in A.items() if x[0]>=sec('2013-01-01T00:00:00Z')};sn=[(i,hg[d],sec(d+'T00:00:00Z')+86400) for i,d in enumerate(bd)]
col=lambda k:np.array([H[d][k] for d in days],float)
for nm,x,z,e1,e2 in (('2025-01-01..2026-02-17','2025-01-01','2026-02-17',435,463),('2026-02-17..2026-12-06','2026-02-17','2026-12-06',464,484)):
    print('\n######',nm);confirm.show(*confirm.run(days,col('open'),col('high'),col('low'),col('close'),ep,sn,300,x,z,e1,e2))
C=np.log(col('close'));gk=fm.garman_klass(*(np.log(col(k)) for k in('open','high','low','close')));dow=np.array([pd.Timestamp(d).dayofweek for d in days]);F,yy=fm.volatility(gk,np.r_[0,np.diff(C)],dow,1);O=np.arange(days.index('2026-12-06'),len(days)-1)
print('\nnew days',days[O[0]+1],'to',days[-1],'n',len(O),{k:round(float(np.mean(yy[O]/f[O]-np.log(yy[O]/f[O])-1)),3) for k,f in F.items()})
R=fm.difficulty(ep,sn,480);q=R[R.epoch==485];print('epoch 485 (ended Dec 12, change',round(100*ep[485][2],2),'%)');print(q[['day','n','known','pace','D2','D2lo','D2hi']].round(2).to_string(index=False));print(R[R.epoch==486][['day','n','known','pace','D2','D2lo','D2hi']].round(2).to_string(index=False))
