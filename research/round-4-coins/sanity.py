"""After the run: the same functions must reproduce the known gains on Bitcoin (2.77% and 3.53%)."""
import re, sys, numpy as np
src = open("run.py").read().split("out, fam = ")[0]; sys.argv = ["", "../neural/out/prep-real.pkl", ""]; exec(src)
q = PREP["btc"]; days = np.array(q["days"]); first = {d: i for i, d in enumerate(q["days"])}; years = np.array([int(d[:4]) for d in days]); Z = np.where(np.isfinite(q["base"]).all(1)[:, None], q["static"], np.nan)
for k in (1, 7):
    u = q["base"][:, COL[k]]; v = np.sqrt(q["target"][f"y{k}"]); fits = refit(Z, np.log(v) - np.log(u), days, k, first); f = apply(Z, u, np.flatnonzero(np.isfinite(Z).all(1)), fits, years)
    r = np.flatnonzero((days >= "2020-01-01") & np.isfinite(v) & np.isfinite(f)); a, b = np.abs(v - u), np.abs(v - f); g = lambda i: round(100 * (1 - b[i].mean() / a[i].mean()), 2)
    # one origin per period boundary is left out in round 4 when its target crosses the boundary
    print(k, "both", g(r), "to 2022", g(r[days[r] < "2023"]), "since 2023", g(r[days[r] >= "2023"]), "p", round(p_of((a - b)[r], k), 4), "| from 2021", g(r[days[r] >= "2021"]), "| if training starts two years before the first forecast:", end=" ")
    Zs = Z.copy(); Zs[: first["2019-01-01"]] = np.nan; fits = refit(Zs, np.log(v) - np.log(u), days, k, first); f = apply(Z, u, np.flatnonzero(np.isfinite(Z).all(1)), fits, years); r = np.flatnonzero((days >= "2021-01-01") & np.isfinite(v) & np.isfinite(f)); b = np.abs(v - f); print(g(r), "to 2022", g(r[days[r] < "2023"]), "since 2023", g(r[days[r] >= "2023"]))
