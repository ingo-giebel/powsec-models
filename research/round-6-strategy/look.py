import json,sys,csv,zipfile
from pathlib import Path
import pandas as pd,numpy as np
D=Path(sys.argv[1])
for f in sorted(D.glob('y_*.json')):
    r=json.load(open(f))['chart']['result'][0]; ix=pd.to_datetime(r['timestamp'],unit='s',utc=True).tz_convert('America/New_York').normalize().tz_localize(None)
    q=r['indicators']; v=(q.get('adjclose') or [{'adjclose':q['quote'][0]['close']}])[0]['adjclose']; s=pd.Series(v,ix,dtype=float); ok=s.dropna(); g=ok.index.to_series().diff().dt.days
    print(f"{f.stem:10s} {ok.index[0].date()} {ok.index[-1].date()} n {len(ok)} nan {s.isna().sum()} maxgap {g.max():.0f} last {ok.iloc[-1]:.4g} dup {ok.index.duplicated().sum()} maxmove {np.abs(np.log(ok[ok>0]).diff()).max():.2f} tz {r['meta'].get('exchangeTimezoneName')}")
s=json.load(open(D/'stable.json')); print('stable',len(s),pd.to_datetime(int(s[0]['date']),unit='s').date(),pd.to_datetime(int(s[-1]['date']),unit='s').date(),s[-1]['totalCirculatingUSD'])
f=json.load(open(D/'fng.json'))['data']; print('fng',len(f),pd.to_datetime(int(f[-1]['timestamp']),unit='s').date(),pd.to_datetime(int(f[0]['timestamp']),unit='s').date())
for w in D.glob('wiki_*.json'): i=json.load(open(w))['items']; print(w.stem,len(i),i[0]['timestamp'],i[-1]['timestamp'])
c=json.load(open(D/'cot.json')); d=sorted(x['report_date_as_yyyy_mm_dd'][:10] for x in c); print('cot',len(c),d[0],d[-1])
for n in ('ecb_m3','ecb_assets'): r=list(csv.DictReader(open(D/f'{n}.csv'))); print(n,len(r),r[0]['TIME_PERIOD'],r[-1]['TIME_PERIOD'],r[-1]['OBS_VALUE'])
z=zipfile.ZipFile(D/'h6.zip'); print([ (i.filename,i.file_size) for i in z.infolist()])
fu=[x for f in sorted(D.glob('funding_*.json')) for x in json.load(open(f))]; print('funding',len(fu), fu and (pd.to_datetime(fu[0]['fundingTime'],unit='ms'),pd.to_datetime(fu[-1]['fundingTime'],unit='ms')))
