"""Bitstamp candles for round 4. Logs counts and gaps only, never values."""
import json,urllib.request,time,sys,os,numpy as np,concurrent.futures as cf,datetime as dt
OUT=os.path.dirname(os.path.abspath(__file__));END=int(dt.datetime(2026,12,23,tzinfo=dt.timezone.utc).timestamp());T0=lambda y:int(dt.datetime(y,1,1,tzinfo=dt.timezone.utc).timestamp())
def get(pair,step,s):
    u=f'https://www.bitstamp.net/api/v2/ohlc/{pair}/?step={step}&limit=1000&start={s}'
    for k in range(6):
        try: return [[float(b[c]) for c in ('timestamp','open','high','low','close','volume')] for b in json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'research-script/1.0'}),timeout=40))['data']['ohlc']]
        except Exception as e: err=e;time.sleep(2*2**k)
    raise RuntimeError(f'{pair} {step} {s}: {err}')
def load(name,pair,step,y):
    t=time.time()
    with cf.ThreadPoolExecutor(6) as p: R=[b for x in p.map(lambda s:get(pair,step,s),range(T0(y),END,1000*step)) for b in x]
    A=np.array(sorted({b[0]:b for b in R if b[0]<END}.values()));d=np.diff(A[:,0]);g=d>step
    np.savez_compressed(os.path.join(OUT,name),ts=A[:,0].astype('i8'),**{k:A[:,i+1] for i,k in enumerate(('open','high','low','close','volume'))})
    iso=lambda x:dt.datetime.fromtimestamp(x,dt.timezone.utc).strftime('%Y-%m-%d %H:%M')
    print(name,'bars',len(A),'first',iso(A[0,0]),'last',iso(A[-1,0]),'gaps',int(g.sum()),'missing bars',int((d[g]/step-1).sum()),'bars without volume',int((A[:,5]==0).sum()),f'{time.time()-t:.0f}s',flush=True)
for c,y in (('btc',2012),('eth',2017),('ltc',2017),('xrp',2017),('bch',2017),('xlm',2019)):
    try: load(f'{c}-1h.npz',c+'usd',3600,y)
    except Exception as e: print(c,'FAILED',e,flush=True)
load('btc-5min.npz','btcusd',300,2012);print('DONE',flush=True)
