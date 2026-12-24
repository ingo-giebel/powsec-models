import json,copy,sys,hashlib
base=json.load(open('configuration/ex-ante-bitcoin-20260217.json')); pol=json.load(open('configuration/backtest-policy.json'))
def e5(**k):
    def f(s): s['engine5_liquidity_cascade'].update(k)
    return f
def corp(s): s['engine5_liquidity_cascade']['corporate_treasuries'][0]['forced_sale_rate_per_day']=ZERO
def miner(s):
    for c in s['engine2_miners']['cohorts']: c['operating_btc_liquidation_fraction']=0.0
ZERO=float(sys.argv[1]) if len(sys.argv)>1 else 0.0
funds=e5(etf_outflow_return_sensitivity=0.0); margin=e5(derivatives_open_interest_btc=0.0); depth=e5(depth_floor_fraction=1.0)
V={'nofunds':[funds],'nomargin':[margin],'nodepth':[depth],'nocorp':[corp],'nominer':[miner],
   'nofundsmargin':[funds,margin],'nodepthfunds':[depth,funds],'nodepthmargin':[depth,margin],'nosales':[funds,margin,depth,corp,miner]}
for i in range(6):
    for n,fs in V.items():
        s=copy.deepcopy(base); p=copy.deepcopy(pol)
        if i: s['simulation']['seed_hex']=hashlib.sha256(f"appendix-fold-seed-{i}".encode()).hexdigest()
        # drop Sobol dimensions that point at a value we set to zero
        for f in fs: f(s)
        p['ex_ante_scenario_rel_path']=f'configuration/ch-{n}-s{i}.json'
        json.dump(s,open(p['ex_ante_scenario_rel_path'],'w'),indent=2); json.dump(p,open(f'configuration/ch-policy-{n}-s{i}.json','w'),indent=2)
print(' '.join(V))
