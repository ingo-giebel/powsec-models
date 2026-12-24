import sys; sys.path[:0]=["root/round6/code","root/round5/strategy"]
import pandas as pd, numpy as np, engine as e
o=pd.read_pickle("replay.pkl")["out"]; w=pd.read_pickle("../round6/wave2.pkl"); rh=pd.read_pickle("../round6/rhythm6.pkl")["pos"]; f=pd.read_pickle("../round5/strategy/full.pkl"); p=f["p"]; a0=int(np.searchsorted(p.index.values,np.datetime64("2016-01-04"))); n=len(p); b=e.positions(f["F"]["average"],a0,n-1,.5,"relative",1)
for k,ref in (("Baseline",b),("Alle Daten + Halving-Termine",w["P"]["BAG BOOSTING cal"]),("Börsenstress",w["P"]["BAG RISK"]),("Geplant ohne Kalender",w["P"]["BAG NO CALENDAR"]),("Geplant mit Kalender",w["P"]["BAG WITH CALENDAR"]),("Gelernter Rhythmus",rh)):
    q=o[k][1]; print(f"{k:30s}",len(ref),"days, different:",int((q[:len(ref)]!=ref).sum()),"| next:","".join("BMT"[z] for z in q[len(ref):]))
B=pd.read_pickle("../round7/evalb.pkl")["btc"]; i0,i1=B["i0"],B["i1"]; P=lambda f:e.positions(f,i0,i1,.5,"relative",1)
for k,f in (("Rhythmus + Dollar",B["FB"]["RHYTHM B + DOLLAR"]),("Bäume aus drei Währungen",B["FB"]["TREES THREE COINS"]),("Vier Netze gemittelt",B["FB"]["NET COMMITTEE"]),("Netz mit Nachtraining",B["F"]["NET keeps learning"]),("Netz ohne Nachtraining",B["F"]["NET frozen"])):
    q=o[k][1]; ref=P(f); print(f"{k:30s}",len(ref),"days, different:",int((q[:len(ref)]!=ref).sum()),"| next:","".join("BMT"[z] for z in q[len(ref):]))
