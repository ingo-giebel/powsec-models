"""Additions made AFTER the first run (labelled as such). 1 leakage, 2 pooled volatility + untouched 2024 window, 3 known part of the epoch."""
import json,sys,re,subprocess,tempfile,os,shutil
import numpy as np
REPO,B=sys.argv[1:3]
src=open('study.py').read()
# 1 leakage: garbage after 2026-06-30, forecasts at origins <= that day must be identical
CUT='2026-06-30'
dump='''
import pickle
def _save(tag,O,F): _D[tag]=(list(map(int,O)),{k:np.array(v) for k,v in F.items()})
_D={}
'''
s=src.replace('# ---------------------------------------------------------------- tests',dump+'# --- tests',1)
s=s.replace('        for k, f in F.items():\n            e0, e1','        _save(("A",h,per),O,F)\n        for k, f in F.items():\n            e0, e1')
s=s.replace('        Q = {k: v[O] / f','        _save(("B",h,per),O,F)\n        Q = {k: v[O] / f')
s=s.replace('        P = {k: pin(y[O], q)','        _save(("C",h,per),O,F)\n        P = {k: pin(y[O], q)')
s=s.replace('        S = {k: (f - e[O]) ** 2','        _save(("D",ev,per),O,F)\n        S = {k: (f - e[O]) ** 2')
s=s.replace('res["D"] = D\n','res["D"] = D\npickle.dump(_D,open(OUT+".pkl","wb")); raise SystemExit\n')
s=s.replace('range(2000)','range(1)')
tmp=tempfile.mkdtemp(); os.makedirs(tmp+'/data'); open(tmp+'/s.py','w').write(s)
rng=np.random.default_rng(1)
for n in ("btc-spot-and-ai-index-daily-2023-2026.json","btc-consensus-epochs-2023-2026.json","etf-and-cme-flows-2024-2026.json","corporate-treasuries-mnav-2023-2026.json","mining-pools-and-bip110-2023-2026.json"):
    d=json.load(open(f'{REPO}/data/{n}'))
    for t in ('daily_observations','daily_chain_stats','daily_flows','daily_mnav'):
        for r in d.get(t,[]):
            if r['date_utc']>CUT:
                z=float(rng.uniform(.3,3)); z2=float(rng.uniform(1.01,1.5))
                for k,v in r.items():
                    if isinstance(v,(int,float)) and not isinstance(v,bool): r[k]=v*z
                if 'btc_high_usd' in r: r['btc_high_usd']*=z2; r['btc_low_usd']/=z2
    json.dump(d,open(f'{tmp}/data/{n}','w'))
import pickle
for name,rp in (('true',REPO),('garbled',tmp)):
    p=subprocess.run([sys.executable,'-W','ignore',tmp+'/s.py',rp,B,f'{tmp}/{name}'],capture_output=True,text=True)
    if not os.path.exists(f'{tmp}/{name}.pkl'): print(p.stderr[-1500:]); sys.exit(1)
a,b=(pickle.load(open(f'{tmp}/{n}.pkl','rb')) for n in ('true','garbled'))
import datetime as dt
cut=(dt.date.fromisoformat(CUT)-dt.date(2023,1,1)).days
bad=chk=later=0
for t in a:
    O=np.array(a[t][0]); m=O<=cut
    for k in a[t][1]:
        x,y=a[t][1][k],b[t][1][k]; chk+=m.sum(); bad+=int((~np.isclose(x[m],y[m],rtol=1e-12,atol=0)).sum()); later+=int((~np.isclose(x[~m],y[~m])).sum())
print('leakage test: forecasts checked',chk,'changed by later data',bad,'| control, later origins that did change',later)
# 2 volatility: pooled over both periods, and 2024 (not used before)
env=dict(re=re)
s2=src.split('# ---------------------------------------------------------------- C bands')[0]
s2=s2.replace('PER = {"primary": ("2026-02-17", N - 1), "second": ("2025-01-12", idx["2026-02-17"])}','PER = {"2025-2026 pooled": ("2025-01-12", N - 1), "2024": ("2024-01-01", idx["2025-01-11"]), "2024-2026": ("2024-01-01", N - 1)}').replace('range(idx["2025-01-12"], N, 1)','range(idx["2024-01-01"], N, 1)').replace('(t - idx["2025-01-12"]) % 30','(t - idx["2024-01-01"]) % 30')
s2=re.sub(r'# -+ A price.*?# -+ B volatility','# B',s2,flags=re.S)
sys.argv=['x',REPO,B,'/dev/null']; g={}; exec(s2,g)
print('\nvolatility, h period model n qlike gain p (raw)')
for r in g['B']:
    if r['p'] is not None: print(r['h'],r['period'],r['model'],r['n'],round(r['qlike'],4),'vs',r['best_benchmark'],f"{100*r['gain']:.1f}%",'p=%.4f'%r['p'])
# per calendar quarter: how often HAR beats best simple rule at h=7
# 3 epochs: only the part already fixed (rest at 600 s) vs pace
R=json.load(open('results.json'))['E_rows']
for per,f in (('primary',lambda e:e>'2026-02-17T23:59:59Z'),('second',lambda e:'2024-01-01'<=e<='2026-02-17T23:59:59Z')):
    for q in (25,50,75):
        S=[r for r in R if f(r['end']) and np.isfinite(r[f'pace{q}'])]
        act=np.array([r['actual'] for r in S]); pc=np.array([r[f'pace{q}'] for r in S]); dn=np.array([r[f'done{q}'] for r in S])
        el=1209600/(1+pc/100)/2016*dn; fix=100*(1209600/(el+(2016-dn)*600)-1)
        print(per,q,'n',len(S),'MAE none %.2f known-part %.2f pace %.2f'%tuple(np.abs(act-x).mean() for x in (0*act,fix,pc)))
shutil.rmtree(tmp)
