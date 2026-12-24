"""Independent CSV audit. Run with python3.14 -B recalc9.py."""
import csv, json
from pathlib import Path
import numpy as np

root = Path(__file__).resolve().parent
seed = 20261224
N = 10000
cost = np.array([.002,.0005,.0002])
entry = np.log1p(-cost)
switch = entry[:,None] + entry[None,:]
np.fill_diagonal(switch, 0.)

def data(file):
    with (root/file).open() as f:
        h,*rows = csv.reader(f)
    arr = np.array(rows)
    return h[1:], arr[:,0].astype('datetime64[D]'), arr[:,1:]

def offsets(n):
    return np.arange(21,n-20)

def tail(x,ref):
    # Within roundoff, count a tie against the strategy.
    return float((1 + (ref >= x-1e-12).sum())/(1+len(ref)))

def log_net(assets,ret):
    daily = ret[np.arange(len(ret)),assets]
    return daily.sum(axis=-1) + entry[assets[...,0]] + switch[assets[...,:-1],assets[...,1:]].sum(axis=-1)

def monkeys(ret,changes,rng):
    # Generate independent geometric runs instead of drawing a switch each day.
    n = len(ret)
    totals = np.vstack((np.zeros(3),ret.cumsum(axis=0)))
    q = max(changes,1)/n
    a = rng.integers(3,size=N)
    start = np.zeros(N,dtype=int)
    net = entry[a]
    live = np.arange(N)
    while len(live):
        i = live
        stop = np.minimum(n,start[i] + rng.geometric(q,len(i)))
        net[i] += totals[stop,a[i]] - totals[start[i],a[i]]
        start[i] = stop
        live = i[stop<n]
        b = (a[live] + rng.integers(1,3,size=len(live)))%3
        net[live] += switch[a[live],b]
        a[live] = b
    return net

def holm(rows,key):
    names = [name for name in rows if not name.endswith('(crude rule)') and name!='Bitcoin held']
    prev = 0.
    for i,name in enumerate(sorted(names,key=lambda name:rows[name][key])):
        prev = min(1.,max(prev,rows[name][key]*(len(names)-i)))
        rows[name][key+'_holm'] = prev
    return len(names)

def main():
    order,ds,p = data('prices.csv')
    names,days,pos = data('positions.csv')
    p = p.astype(float)
    T = len(days)
    first = len(p)-1-T
    assert order == ['BTC','MSCI','TBILL'] and np.all(p>0) and np.all(np.diff(ds).astype(int)>0)
    assert np.array_equal(days,ds[first:-1]) and str(days[0])=='2020-01-02'
    ret = np.diff(np.log(p[first:]),axis=0)
    end30 = ds.searchsorted(ds+np.timedelta64(30,'D'),side='right')-1
    rel = np.log(p[:,0]/p[:,1])
    gap = rel[end30]-rel
    edges = np.log1p(np.arange(-3,4)*.1)
    labels = np.searchsorted(edges,gap,side='right')
    train = (ds>=np.datetime64('2012-01-01')) & (ds+np.timedelta64(30,'D')<=np.datetime64('2019-12-31'))
    counts = np.bincount(labels[train],minlength=8)
    weights = -np.log2(counts/counts.sum())
    n = int((days+np.timedelta64(30,'D')<=ds[-1]).sum())
    g = gap[first:first+n]
    w = weights[labels[first:first+n]]
    plus,minus = w*(g>0), w*(g<0)
    coeff = plus/plus.sum()-minus/minus.sum()
    falls = {}
    for h in (7,30):
        end = ds.searchsorted(days[days+np.timedelta64(h,'D')<=ds[-1]]+np.timedelta64(h,'D'),side='right')
        low = np.array([p[i+1:j,0].min()/p[i,0] for i,j in enumerate(end,first)])
        for k in (20,30):
            falls[f'{h}d_{k}pct'] = low <= (1-k/100)
    btc = np.log(p[-1,0]/p[first,0])+entry[0]
    rows = {}
    for j,name in enumerate(names):
        a = np.array(['BMT'.index(x) for x in pos[:,j]],dtype='int8')
        changes = int(np.count_nonzero(np.diff(a)))
        real = log_net(a,ret)
        idx = (np.arange(T)[None,:]-offsets(T)[:,None])%T
        rot = log_net(a[idx],ret)
        mc = monkeys(ret,changes,np.random.default_rng([seed,j]))
        on = (a[:n]==0)
        score = (coeff*on).sum()
        scores = (coeff*on[(np.arange(n)[None,:]-offsets(n)[:,None])%n]).sum(axis=1)
        r = rows[name] = dict(changes=changes,end=100000*np.exp(real),vs_BTC=(real-btc)/np.log(2),
          vs_self=(real-rot.mean())/np.log(2),rotation_p=tail(real,rot),chimp_lower=float((mc<real-1e-12).mean()),
          chimp_p=tail(real,mc),score=score,score_p=tail(score,scores),falls={})
        for key,hit in falls.items():
            out = a[:len(hit)]!=0
            r['falls'][key]=dict(completed=len(hit),days=int(hit.sum()),out_hit=out[hit].mean(),out_other=out[~hit].mean())
    for k in ('rotation_p','chimp_p','score_p'):
        size = holm(rows,k)
    assert abs(rows['Bitcoin held']['vs_BTC']) < 1e-12 and rows['Bitcoin held']['rotation_p']==1.
    report = dict(T=T,first=str(days[0]),last_close=str(ds[-1]),timing_n=n,pre_counts=counts.tolist(),weights=weights.tolist(),
       seed=seed,MC_per_column=N,rotations=len(offsets(T)),timing_rotations=len(offsets(n)),holm_per_measure=size,
       note='The lead family includes one more member absent from these columns.',strategies=rows)
    (root/'recalc9.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    print({k:v for k,v in report.items() if k!='strategies'})
    for name,r in rows.items():
        print(name, *(round(x,5) for x in r.values() if not isinstance(x,dict)))

# Part 2 only. Does not read the lead file on a default CSV run.
def compare():
    from collections import Counter
    file = root/'recalc9.json'
    audit = json.loads(file.read_text())
    lead = json.loads((root.parent/'eval9.json').read_text())
    fields = dict(changes='changes',end='final',vs_BTC='doublings_vs_bitcoin',vs_self='doublings_vs_itself',
       rotation_p='p_itself',chimp_lower='beats_chimps',chimp_p='p_chimp',score='score',score_p='p_score',
       rotation_p_holm='holm_itself',chimp_p_holm='holm_chimp',score_p_holm='holm_score')
    diffs=[]
    def record(name,metric,a,b):
        if abs(a-b) > (.01 if 'chimp' in metric else .001):
            diffs.append(dict(strategy=name,measure=metric,independent=a,lead=b))
    counts = audit['pre_counts']
    for i,c in enumerate(counts):
        record('classes',f'frequency[{i}]',c/sum(counts),lead['classes']['usual_frequency'][i])
        record('classes',f'weight[{i}]',audit['weights'][i],lead['classes']['bits'][i])
    assert audit['strategies'].keys()==lead['value'].keys()
    for name,row in audit['strategies'].items():
        ref = lead['value'][name]
        for k,v in fields.items():
            if k in row: record(name,k,row[k],ref[v])
        for label,fall in row['falls'].items():
            h,k = label.split('d_')
            other=ref['falls'][f'{k[:-3]}% in {h} days']
            for key,alias in [('days','days'),('out_hit','out'),('out_other','false_alarm')]:
                record(name,label+'.'+key,fall[key],other[alias])
    audit['comparison'] = dict(tolerance=.001,chimp_tolerance=.01,above_tolerance=diffs)
    file.write_text(json.dumps(audit,indent=2,allow_nan=False)+'\n')
    print(len(diffs),Counter(d['measure'] for d in diffs))
    for d in diffs:
        if 'pct' not in d['measure']: print(d)

if __name__=='__main__':
    import sys
    if sys.argv[1:] == ['--compare']:
        compare()
    else:
        main()
