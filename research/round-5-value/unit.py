from grid import *
import thresholds as th,variance as va
rng=np.random.default_rng(SEED)
# Known outcomes on a constructed price tape: +1%, -1%, alternating. Fully invested costs once; perfect signs earn +1% per day.
r=np.tile([.01,-.01],500);price=np.r_[100,100*np.cumprod(1+r)];assert np.allclose(np.diff(price)/price[:-1],r)
w,turn=trade(np.ones_like(r),r,1.,0.);assert turn.sum()==1 and np.all(w==1)
assert np.isclose((w*r-.001*turn).sum(),-.001)
g,u=th.moments(r,np.sign(r),0);assert np.isclose(g,.01) and np.isclose(u,1.999)
for c in [0,.001,.0025]:
    p=th.hitroot(r,c,0,0); assert abs((2*p-1)*.01-c*(1+.999*(2*p-1)**2))<1e-12
    q=th.moveroot(r,c,0,0); a=th.erf(np.sqrt(q/(1-q)/2)); assert abs(a*.01-c*(1+.999*a*a))<2e-7
assert np.isclose(fee(.001,.001**2,0.,0.,5),.365)
assert np.isclose(va.spread(.36-.25,.6,1),20)
out=th.simulate(r,.55,.05,rng);assert abs(out['hit_MC']-.55)<.002 and abs(out['R2_MC']-.05)<.002
assert abs(out['direction']['LS'][0]-.001)<.00003
f=np.exp(rng.normal(-7,.7,1001)); y=np.exp(rng.normal(-7,1.,1001))
for a in DROPS:exact(f,y,a,SEED);exact(f,y,a,SEED,True)
for n in [57,294,336]:
    z=rng.normal(size=n)*.02; s=blockstarts(n,50);I=(s[:,:,None]+np.arange(28)).reshape(50,-1)[:,:n]; tmp=np.c_[np.zeros(50),z[I].cumsum(1)]
    assert np.allclose(bmeans(z,s),z[I].mean(1)); assert np.allclose(dd_blocks(z,s),-np.expm1(-(np.maximum.accumulate(tmp,1)-tmp).max(1)))
assert np.allclose(holm([.02,.04,.05,.01]),[.06,.08,.08,.04]);print('known outcomes OK',out)
saved,checks=main(False);m=saved[1][0]
grid,curve,flips=run_grid(saved,29,True);assert np.isfinite(np.array([x['gain'] for x in curve])).all()
scores=extra_scores(saved,m.var);pr=th.run(m,19,32)
d=np.where(np.array(m.days)>='2021-03-24',.48,np.nan);v=va.run(m,d)
dump('simulated.json',dict(known=out,decisions=checks,curve=curve[0],threshold=pr['1A']['costs'][10]['LS'],variance=v['periods']['AB']))
print('end-to-end simulation OK')
