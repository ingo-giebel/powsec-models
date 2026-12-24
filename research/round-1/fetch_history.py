import json,time,urllib.request,datetime as dt,sys
get=lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'research-script/1.0'}),timeout=40))
out={}; a=dt.date(2015,7,20)
while a<dt.date(2023,1,5):
    b=min(a+dt.timedelta(days=299),dt.date(2023,1,5))
    for k in get(f'https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity=86400&start={a}T00:00:00Z&end={b}T00:00:00Z'):
        d=dt.datetime.fromtimestamp(k[0],dt.timezone.utc).date().isoformat(); out[d]=dict(low=k[1],high=k[2],open=k[3],close=k[4],vol=k[5])
    a=b+dt.timedelta(days=1); time.sleep(.4)
ds=sorted(out); print('candles',len(ds),ds[0],ds[-1]); miss=[(dt.date.fromisoformat(ds[0])+dt.timedelta(days=i)).isoformat() for i in range((dt.date.fromisoformat(ds[-1])-dt.date.fromisoformat(ds[0])).days+1)]; print('missing',[m for m in miss if m not in out][:10])
json.dump(out,open('history/coinbase-daily.json','w'))
adj=get('https://mempool.space/api/v1/mining/difficulty-adjustments/all'); print('adjustments',len(adj),adj[0],adj[-1]); json.dump(adj,open('history/adjustments.json','w'))
