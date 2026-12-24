import csv,math,os,sys,statistics as st
R=sys.argv[1]; res={}
def pin(y,q,t): return max(t*(y-q),(t-1)*(y-q))
for n in os.listdir(R):
    p=f"{R}/{n}/hindcast-daily-summary.csv"
    if not os.path.exists(p): continue
    d=list(csv.DictReader(open(p))); y=[float(r['realized_spot_btc_usd']) for r in d]
    q=[[float(r[f'hc_spot_{k}']) for r in d] for k in('q05','q50','q95')]; hr=[float(r['hc_hr_q50']) for r in d]; N=len(d)
    res.setdefault(n.rsplit('-s',1)[0],{})[int(n.rsplit('-s',1)[1])]=dict(med=q[1][-1],lo=q[0][-1],hi=q[2][-1],
      pb=sum(pin(a,b,.05)+pin(a,c,.5)+pin(a,e,.95) for a,b,c,e in zip(y,*q))/(3*N),
      rm=math.sqrt(sum((a-c)**2 for a,c in zip(y,q[1]))/N), over=100*sum(u>v for u,v in zip(y,q[2]))/N, z=sum(h==0 for h in hr), hrend=hr[-1], minhr=min(hr))
print(f"{'variant':15}{'runs':>5} | end median: sealed seed, range | end q05..q95 (sealed seed) | RMSE median range | pinball range | days hr median 0: range | days above q95 %")
for k,v in sorted(res.items(),key=lambda x:x[1][0]['med']):
    g=lambda f:[v[i][f] for i in sorted(v)]
    print(f"{k:15}{len(v):5} | {v[0]['med']:8.0f} {min(g('med')):8.0f}..{max(g('med')):6.0f} | {v[0]['lo']:7.0f}..{v[0]['hi']:7.0f} | {min(g('rm')):7.0f}..{max(g('rm')):6.0f} | {min(g('pb')):6.0f}..{max(g('pb')):6.0f} | {min(g('z')):4d}..{max(g('z')):3d} | {min(g('over')):.0f}..{max(g('over')):.0f}")
print('better pinball than control, by seed:');
for k in res: print('  ',k,[round(res[k][i]['pb']/res['control'][i]['pb'],2) for i in sorted(res[k])])
