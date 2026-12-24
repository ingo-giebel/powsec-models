"""Hits needed to cover costs, by holding period (long/short, independent hits, one-way cost per traded value). Bitstamp hourly closes, 2023-01-01 to 2026-12-22."""
import numpy as np
z=np.load('../../round4/shared-data/btc-1h.npz'); ts,c=z['ts'],z['close']; k=ts>=1672531200; c=c[k]
for h in (1,4,24,168):
    x=c[::h]; r=x[1:]/x[:-1]-1; m=abs(r).mean(); s=np.where(r>=0,1.,-1.); rho=(s[1:]*s[:-1]).mean(); out=[]
    for cost in (5e-4,1e-3):
        # (2p-1) m = cost (1 - (2p-1)^2 rho)
        q=np.roots([cost*rho,m,-cost]) if abs(rho)>1e-12 else np.array([cost/m]); q=min(v.real for v in q if v.real>0); out.append(50+50*q)
    print(f"{h:4d} h: mean move {100*m:.2f}%, hits needed at 0.05% {out[0]:.1f}%, at 0.10% {out[1]:.1f}%")
