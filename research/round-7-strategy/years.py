import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, m7, engine as e
B = pd.read_pickle(m7.HERE / "evalb.pkl")
for c in ("btc", "eth", "ltc"):
    a = B[c]; i0, i1 = a["i0"], a["i1"]; R = e.returns(a["p"], i0, i1); y = a["p"].index[i0:i1].year; h = np.log1p(R[:, 0]); F = a["F"] | a["FB"]; T = {}
    for k in ("RHYTHM" if c == "btc" else "RHYTHM of Bitcoin", "RHYTHM B + DOLLAR", "DOLLAR", "ECONOMY 7", "RISK", "TREES THREE COINS", "RELIABLE", "NET frozen", "NET keeps learning", "NET similar times", "NET from scratch"):
        w = e.wealth(e.positions(F[k], i0, i1, .5, "relative", 1), R); g = np.diff(np.log(w)) - h; T[k] = {int(j): round(float(np.exp(g[y == j].sum())), 2) for j in np.unique(y)}
    T["coin itself"] = {int(j): round(float(np.exp(h[y == j].sum())), 2) for j in np.unique(y)}; print(c, "factor against holding per year"); print(pd.DataFrame(T).T.to_string())
a = B["btc"]; z = a["Z"]; print("correlation of forecasts since 2020: frozen/keeps", np.corrcoef(z["NET frozen"][a["i0"]:], z["NET keeps learning"][a["i0"]:])[0, 1].round(2), "sd", z["NET frozen"][a["i0"]:].std().round(2), z["NET keeps learning"][a["i0"]:].std().round(2))
import models as M5, m6
for c in ("btc", "eth", "ltc"):
    a = B[c]; p = a["p"]; y, k = M5.outcomes(p); D = pd.read_pickle(m7.HERE / "full7.pkl")["A"][c]; v = (y[:, 0] - D[2]) / m6.swing(p)[:, 0]; s = slice(a["i0"], len(p)); ok = np.isfinite(v[s]); print(c, "correlation forecast with outcome since 2020:", {n: round(float(np.corrcoef(a["Z"][n][s][ok], v[s][ok])[0, 1]), 2) for n in ("RHYTHM", "RATES", "ECONOMY 7", "RELIABLE", "TREES no calendar", "NET frozen", "NET keeps learning", "NET similar times", "NET from scratch", "NET recurrent", "NET 64+32", "NET three coins")})
