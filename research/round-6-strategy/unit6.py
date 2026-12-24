"""Plausibility of units and delays, before any forecast."""
import m6, numpy as np, pandas as pd, time
t=time.time(); X,C=m6.macro("2026-12-23"); print("macro s",round(time.time()-t))
for k,v in X.items(): print(f"{k:8s} first use {v.index[0].date()} last {v.index[-1].date()} n {len(v)}  2015: {v.asof(pd.Timestamp('2015-06-30')):.6g}  2022: {v.asof(pd.Timestamp('2022-12-30')):.6g}  now {v.iloc[-1]:.6g}")
p,F,sign,drift,f5=m6.inputs("2026-12-23"); print(p.shape,F.shape); print("drift 30d", {str(d.date()):round(float(drift[p.index.get_loc(d)]),3) for d in p.index[[300,1000,2000,3000,-1]]})
print(F.describe().T[["count","mean","std","min","max"]].round(3).to_string()); print("first valid", {c:str(F[c].first_valid_index().date()) for c in F})
F.to_pickle(m6.HERE/"inputs-full.pkl")
# look-ahead: inputs from files cut at 2019-12-31 equal those of the full run
q,H,_,dr,_=m6.inputs("2019-12-31"); k=len(q); d=(H-F.iloc[:k]).abs().max(); print("cut 2019: largest difference per input", d[d>1e-9].to_dict(), "drift", float(np.nanmax(np.abs(dr-drift[:k]))), "NaN pattern equal", bool((H.isna()==F.iloc[:k].isna()).all().all()))
