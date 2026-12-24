"""Collect the additional runs into paper/figures/inputs/collapse-causes.json."""
import csv,hashlib,json,math,sys
from pathlib import Path
R,ROOT=Path(sys.argv[1]),Path(sys.argv[2])
base='configuration/ex-ante-bitcoin-20260217.json'
sc=json.loads((ROOT/base).read_bytes())
E='/engine5_liquidity_cascade/'
V=[('control','As tested',{}),
 ('nominer','No forced sales by miners',{'/engine2_miners/cohorts/*/operating_btc_liquidation_fraction':0}),
 ('nocorp','No sales by the company',{E+'corporate_treasuries/0/forced_sale_rate_per_day':1e-12}),
 ('nofunds','No fund withdrawals',{E+'etf_outflow_return_sensitivity':0}),
 ('nomargin','No forced sales by leveraged traders',{E+'derivatives_open_interest_btc':0}),
 ('nodepth','Constant market depth',{E+'depth_floor_fraction':1}),
 ('nofundsmargin','No fund withdrawals and no forced sales by leveraged traders',{E+'etf_outflow_return_sensitivity':0,E+'derivatives_open_interest_btc':0}),
 ('nostock','No observed stock returns','program'),
 ('clock','Stock volatility on the correct clock',{'/exogenous_factors/ai_equity_vol_annual':0.373659}),
 ('step0.5','Steps of half an hour',{'/simulation/time_step_hours':0.5}),
 ('step2','Steps of two hours',{'/simulation/time_step_hours':2}),
 ('step6','Steps of six hours',{'/simulation/time_step_hours':6}),
 ('step24','Steps of 24 hours',{'/simulation/time_step_hours':24})]
seeds=[sc['simulation']['seed_hex']]+[hashlib.sha256(f"appendix-fold-seed-{i}".encode()).hexdigest() for i in range(1,6)]
pin=lambda y,q,t:max(t*(y-q),(t-1)*(y-q))
out=[]
for k,name,ch in V:
    runs=[]
    for i,seed in enumerate(seeds):
        p=R/f'{k}-s{i}'/'hindcast-daily-summary.csv'
        if not p.exists(): continue
        d=list(csv.DictReader(p.open())); N=len(d); assert N==292
        y=[float(r['realized_spot_btc_usd']) for r in d]; q=[[float(r['hc_spot_'+c]) for r in d] for c in('q05','q50','q95')]
        runs.append({'seed_hex':seed,'final_price_usd':{c:round(x[-1],2) for c,x in zip(('q05','q50','q95'),q)},
          'price_rmse_of_median_usd':round(math.sqrt(sum((a-b)**2 for a,b in zip(y,q[1]))/N),1),
          'price_pinball_loss_usd':round(sum(pin(a,b,.05)+pin(a,c,.5)+pin(a,e,.95) for a,b,c,e in zip(y,*q))/(3*N),1),
          'days_median_mining_power_zero':sum(float(r['hc_hr_q50'])==0 for r in d)})
    e={'name':k,'description':name}
    if ch=='program': e['program_change']='The replay skips the conditioning on observed stock returns on every session and draws the bitcoin shocks from the unconditional driver.'
    else: e['changed_settings']=ch
    e['runs']=runs; out.append(e); print(k,len(runs),[round(r['final_price_usd']['q50']) for r in runs],[r['days_median_mining_power_zero'] for r in runs],[r['price_rmse_of_median_usd'] for r in runs][:6])
doc={'title':'Additional runs of the coupled model: what causes the simulated collapse?',
 'status':'Run on December 24, 2026, after the test and with knowledge of its result. The runs explain the simulation; they are not part of the test.',
 'base_scenario':base,'base_scenario_sha256':hashlib.sha256((ROOT/base).read_bytes()).hexdigest(),
 'program':'powsec-cli 2.1.0, backtest, 256 paths, aarch64-apple-darwin','period':['2026-02-18','2026-12-06'],
 'observed_final_price_usd':46390.51,'versions':out}
(ROOT/'paper/figures/inputs/collapse-causes.json').write_text(json.dumps(doc,indent=1)+'\n')
