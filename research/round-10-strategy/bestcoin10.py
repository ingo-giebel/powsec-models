"""Which coins the version BEST COIN held, and where its lead over Bitcoin came from (added after the plan, descriptive)."""
import sys; from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent)]
from joint10 import *
B=e9.build(str(R9/"models9.pkl")); D=pd.read_pickle(HERE/"joint10.pkl"); CN=D["coin_nets"]; M=pd.read_pickle(R9/"models9.pkl")["nets"]; rh=B["base"]["Learned rhythm (as probabilities)"]; sd=B["seeds"]; q=D["P"][J]; PX={"btc":p.BTC}|{c:price(c) for c in CO}
sur=np.column_stack([((rh+x)/2*B["values"]).sum(1) for x in [np.mean([M[s,True][0] for s in sd],0)]+[np.nanmean([CN[s][c] for s in sd],0) for c in CO]]); names=["btc",*CO]; first=np.array([int(np.flatnonzero(np.isfinite(PX[c].values))[0]) for c in names]); cur=0; h=[]
for k in range(i1-i0):
    t=i0+k
    if q[k]: h.append(-1); continue
    s=sur[t-1]; ok=np.isfinite(s)&(t-first>=252); j=int(np.where(ok,s,-9).argmax())
    if k==0 or q[k-1]: cur=j
    elif j!=cur and s[j]-s[cur]>=.5*abs(s[cur]): cur=j
    h.append(cur)
h=np.array(h); print({names[i] if i>=0 else "out":int((h==i).sum()) for i in range(-1,6)})
RX=np.column_stack([PX[c].values[i0+1:i1+1]/PX[c].values[i0:i1] for c in names]); yr=CAL[i0+1:i1+1].year
for i in range(6): print(names[i], {int(y): round(float(np.log2(RX[(h==i)&(yr==y),i]).sum()),2) for y in range(2020,2027) if ((h==i)&(yr==y)).any()}, "btc on same days", round(float(np.log2(RX[h==i,0]).sum()),2))
lx=np.where(h>=0, np.log2(RX[np.arange(len(h)),np.maximum(h,0)])-np.log2(RX[:,0]),0); top=np.argsort(-lx)[:10]; print("total", lx.sum(), "best 10 days", lx[top].sum(), [(str(CAL[i0+1+a].date()),names[h[a]],round(lx[a],2)) for a in top])
json.dump(dict(days={names[i] if i >= 0 else "out": int((h == i).sum()) for i in range(-1, 6)}, doublings_against_bitcoin=float(lx.sum()), stellar_in_november_2024=float(lx[(yr == 2024) & (CAL[i0 + 1:i1 + 1].month == 11) & (h == 5)].sum())), open(HERE / "bestcoin10.json", "w"), indent=1); print(open(HERE / "bestcoin10.json").read())
