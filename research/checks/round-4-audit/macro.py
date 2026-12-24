from base import *
import re,zipfile,calendar
from bs4 import BeautifulSoup
X,H,Y,B,g,C=np.load('base.npz').values();root=P('../global/data');T=pd.Timestamp
cal=[]
for name in ['Consumer Price Index','Employment Situation']:
 dates=[]
 for y in range(2011,2027):
  txt=' '.join(P(str(y)+'.txt').read_text().split());suf=txt.split(name)[1].replace('(Data are for previous month)','').strip();days=re.match(r'[\d ]+',suf)[0].split()
  if len(days)<12:days=re.findall('10|[1-9]',''.join(days))
  assert len(days)==12,(y,name,days);dates.extend(T(y,i+1,int(d)) for i,d in enumerate(days))
 cal.append(dates)
read=lambda file:' '.join(BeautifulSoup((root/'fomc'/file).read_bytes(),'html.parser').stripped_strings);mm={m:i for i,m in enumerate(calendar.month_abbr)};dates=[];web=read('calendar.htm')
for yr in range(2011,2027):
 txt=read(str(yr)+'.htm') if yr<=2020 else web.split(f'{yr} FOMC Meetings')[1].split('FOMC Meetings')[0];pat=r'([A-Z][a-z]+(?:/[A-Z][a-z]+)?)\s+(?:\d+-)?(\d{1,2})'+(r'(?: \(cancelled\))? Meeting - '+str(yr) if yr<=2020 else r'(?=[* ]|$)');ev=sorted({T(yr,month,int(d)) for m,d in re.findall(pat,txt) if (month:=mm.get(m.split('/')[-1][:3])) and 0<int(d)<=31});
 if len(ev)!=8:print(yr,[str(x.date()) for x in ev]);
 dates+=[d for d in ev if d!=T("2025-08-22")]
dates.append(T("2012-08-01"))
cal.insert(0,[d for d in dates if d!=T('2020-03-18')]);P('events.json').write_text(json.dumps([[str(x.date()) for x in row] for row in cal]));events=np.column_stack([(D+pd.Timedelta(days=1)).isin(q) for q in cal]);print('calendar',events.sum(0));
def series(df,key,val,fmt=None):return pd.Series(df[val].astype(float).values,index=pd.to_datetime(df[key],format=fmt)).dropna().sort_index().loc['2011':]
yieldfile=pd.concat([pd.read_csv(x) for x in (root/'treasury').glob('yield_*.csv')]);y2,y10=[series(yieldfile,'Date',k,'%m/%d/%Y') for k in ['2 Yr','10 Yr']];fx=np.log(series(pd.read_csv(root/'ecb/usd.csv'),'TIME_PERIOD','OBS_VALUE'));fsi=series(pd.read_csv(root/'fsi/fsi.csv'),'Date','OFR FSI');days=y2.index.append(pd.bdate_range(y2.index[-1]+pd.Timedelta(1,'D'),periods=15))
def daily(z,k=0):
 dates=days[days.searchsorted(z.index,side='right')+k-1] if k else z.index;u=dates.searchsorted(D,side='right')-1;assert u.min()>=0;return z.values[u]
move=lambda z,scale:daily(np.log1p(z.diff().abs().rolling(5).mean()*scale));features=lambda k:np.c_[daily(fsi,k),daily(fsi.diff(5),k),move(y2,100),move(y10,100),move(fx,10000)];lag=features(2);now=features(0);diff=lambda z:np.roll(daily(z),-7)-daily(z);future=np.c_[now,diff(fsi),abs(diff(fsi)),abs(diff(y2)),abs(diff(y10)),abs(diff(fx))];j=ix(7)
def gains(x,y,k):
 j=ix(k);print(np.round([100*(1-x[u].mean()/y[u].mean()) for u in [j[j<b],j[j>=b],j]],4),round(prob((y-x)[j],k),5))
def swing(k,more,first=0):
 z=np.c_[np.ones(n),X[:,[0,1,2]+([4,5,6] if k==1 else [])+[7,8]],more];y=Y[:,int(k==7)];f=np.full(n,np.nan);l=np.log(y)
 for t in ix(k):
  u=slice(first+29,t-k+1);f[t]=ols(z[u],l[u],z[t])[0]
 return y/f-1-np.log(y/f)
empty=np.empty((n,0));print('G3');gains(swing(1,events),swing(1,empty),1)
for first in [0,s]:
 ref=swing(7,empty,first)
 for z in [lag,now,future]:print('S7',first,end=' ');gains(swing(7,z,first),ref,7)
def event(z):
 Z=np.c_[X[:,1:4],z];f=np.full(n,np.nan);w=None
 for t in j:
  u=slice(89,t-6);f[t],w=logistic(Z[u],Y[u,3],Z[t],w)
 return (f-Y[:,3])**2
for z in [lag[:,:2],lag,now,future]:print('F7',z.shape,end=' ');gains(event(z),(B[:,4]-Y[:,3])**2,7)
xml=zipfile.ZipFile(root/'fed/h41.zip').read('H41_data.xml').decode(errors='replace').split('SERIES_NAME="RESPPMA_N.WW"')[1].split('Series>')[0];assets=pd.Series({T(k)+pd.Timedelta(2,'D'):float(v) for v,k in re.findall(r'OBS_VALUE="([^"]+)"[^<>]*TIME_PERIOD="([\d-]+)"',xml)}).sort_index();cash={};repo={x:0 for x in y2.index}
for p in (root/'tga').glob('page*.json'):
 for r in json.loads(p.read_text())['data']:
  label=r['account_type'];
  if label in ['Federal Reserve Account','Treasury General Account (TGA)','Treasury General Account (TGA) Closing Balance']:cash[T(r['record_date'])]=float(r['open_today_bal' if 'Closing' in label else 'close_today_bal'])
for p in (root/'rrp').glob('*.json'):
 for r in json.loads(p.read_text())['repo']['operations']:
  if 'Reverse' in r['operationType']:
   t=T(r['operationDate']);repo[t]=repo.get(t,0)+float(r['totalAmtAccepted'])/1e6
L=np.log(daily(assets)-daily(pd.Series(cash).sort_index(),1)-daily(pd.Series(repo).sort_index()));v=pd.Series(L).diff(28);prior=v.expanding(180);z=((v-prior.mean().shift())/prior.std(ddof=0).shift()).clip(-4,4).values;target=(np.roll(C,-7)>C).astype(float);p=np.full(n,np.nan);freq=p.copy();recent=p.copy();beta=0;h=7
for t in range(580,n-7):
 u=I[208:t-6];freq[t]=np.mean(target[:t-6]);recent[t]=target[t-371:t-6].mean()
 if (t-580)%7==0:
  zz=z[u];bb=logit(freq[t]);
  for _ in range(6):
   q=expit(bb+beta*zz);beta+=((target[u]-q)@zz-700*beta)/(700+q@(zz**2*(1-q)))
 p[t]=expit(bb+beta*z[t])
for base in [.5,freq,recent]:print('P1',end=' ');gains((target-p)**2,(target-base)**2,7)
np.savez('macro.npz',z=z,target=target,lag=lag,now=now,future=future)
