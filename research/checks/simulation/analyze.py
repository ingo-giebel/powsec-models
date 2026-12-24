import csv,json,math,os,sys
R=sys.argv[1]
def f(x): return float(x) if x not in('',None) else None
def pin(y,q,t): return max(t*(y-q),(t-1)*(y-q))
print(f"{'run':14}{'end q05':>9}{'end med':>9}{'end q95':>9}{'pinball':>9}{'RMSE med':>9}{'>q95 %':>8}{'in band%':>9}{'hr med0 from':>13}{'days hr0':>9} | ablation 64 paths: end off, end on, maxfall off/on, minhr off")
for n in sorted(os.listdir(R),key=lambda n:(n.split('-s')[-1] if '-s' in n else '',n)):
    p=f"{R}/{n}/hindcast-daily-summary.csv"
    if not os.path.exists(p): continue
    d=list(csv.DictReader(open(p)))
    y=[f(r['realized_spot_btc_usd']) for r in d]; q=[[f(r[f'hc_spot_{k}']) for r in d] for k in('q05','q50','q95')]
    N=len(d)
    pb=sum(pin(a,b,.05)+pin(a,c,.5)+pin(a,e,.95) for a,b,c,e in zip(y,*q))/(3*N)
    rm=math.sqrt(sum((a-c)**2 for a,c in zip(y,q[1]))/N)
    hr=[f(r['hc_hr_q50']) for r in d]; z=[r['date_utc'] for r,h in zip(d,hr) if h==0]
    a={r['estimand']:r for r in csv.DictReader(open(f"{R}/{n}/engine-ablation-shapley.csv")) if r['record_type']=='main_effect' and r['engine'].startswith('e5')}
    g=lambda e,k:float(a[e][k])
    print(f"{n:14}{q[0][-1]:9.0f}{q[1][-1]:9.0f}{q[2][-1]:9.0f}{pb:9.0f}{rm:9.0f}{100*sum(u>v for u,v in zip(y,q[2]))/N:8.1f}{100*sum(l<=u<=v for l,u,v in zip(q[0],y,q[2]))/N:9.1f}{(z[0] if z else '-'):>13}{len(z):9d} | {math.exp(g('terminal_log_btc_price','all_disabled_mean')):8.0f}{math.exp(g('terminal_log_btc_price','all_enabled_mean')):8.0f}  {1-math.exp(-g('max_log_price_drawdown','all_disabled_mean')):.2f}/{1-math.exp(-g('max_log_price_drawdown','all_enabled_mean')):.2f}  {g('min_active_hashrate_fraction','all_disabled_mean'):.3f}")
print("market end",y[-1])
