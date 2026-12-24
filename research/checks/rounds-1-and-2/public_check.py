"""Exercise public code offline, no World fetching."""
import importlib.util
from rebuild import *
spec=importlib.util.spec_from_file_location('public',HERE.parents[1]/'repository/programs/python/forecast.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
def market(f,poison):
    z=candles(f,poison).iloc[:,:4];return p.Market(dict(zip(z.index.strftime('%Y-%m-%d'),z.values)))
def evaluate(poison):
    out={};
    for src in ['coinbase-to-now','bitstamp-daily']:
        m=market('history/'+src,poison);last=m.days.index('2021-06-30');test=range(m.days.index('2016-07-01'),last+1)
        for h in (1,7):
            v=m.volatility(h,range(120,last+1));out[src+str(h)]=v['model'][test]
            if h==1:
                out[src+'R']=p.price_range(m.close,v['model'],m.weekday,test)['model'][test];out[src+'L']=p.large_move(m.close,v['model'],m.weekday,test)[0]['model'][test]
    m=market('round2/bitstamp',poison);cm=df('round2/cm').reindex(pd.to_datetime(m.days));fees=cm.FeeTotNtv.astype(float).to_numpy(copy=True);blocks=cm.BlkCnt.astype(float).to_numpy(copy=True);last=m.days.index('2021-06-30');test=range(m.days.index('2019-01-01'),last+1)
    if poison:fees[last+1:]=777;blocks[last+1:]=999
    for h in (1,7):out['F'+str(h)]=p.fee_forecasts(m,fees,blocks,h,test)['model'][test]
    out['S']=p.fall_risk(m,range(500,last+1,7),7)[0]['model'][test]
    b=df('history/blkcnt-to-now').BlkCnt.astype(int);a=read('history/anchor');adj={r[1]//2016:r for r in read('history/adjustments') if r[0]>=p.seconds('2013-01-01')}
    if poison:
        b.loc[b.index>cut]=123
        for k,r in adj.items():
            if r[0]>=p.seconds('2021-07-01'):r[0]+=18000;r[2]=1e10+1e8*k
    h=b.cumsum()+a['height']-b.loc[:'2015-12-31'].sum();closes=[(d.strftime('%Y-%m-%d'),u,(d+day).timestamp()) for d,u in h.items()];ep={k:(r[1],r[0],adj[k+1][2]/r[2]-1 if k+1 in adj else None) for k,r in adj.items()};D=p.difficulty(ep,closes,207);out['D']=D.loc[D.day<='2021-06-30',['model','low','high']].to_numpy()
    if not poison:
        print('D',p.evaluate_difficulty(ep,closes,207,380,'')); print('transition issue: epoch 465 started',pd.to_datetime(ep[465][1],unit='s'));cs=[t for t in closes if t[0]<='2026-02-18'];print('eligible dawn rows when max epoch=465',len(p.difficulty(ep,cs,465)))
        print('test period before test start:',D[(D.epoch==464)&(D.day<'2026-02-17')].day.tolist());print('late validation origin dates:',D[(D.epoch==435)&(D.day<'2025-01-01')].day.tolist())
    return out
x=evaluate(False);z=evaluate(True)
for k in x:
    print(k,len(x[k]),np.max(abs(x[k]-z[k])));assert np.array_equal(x[k],z[k])
