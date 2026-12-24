"""Inputs for the second program: prices, forecasts and chances as csv; no result of round 10."""
import sys; from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent)]
from joint10 import *
C = HERE / "check"; B = e9.build(str(R9 / "models9.pkl")); rh = B["base"]["Learned rhythm (as probabilities)"]; CN = pd.read_pickle(HERE / "joint10.pkl")["coin_nets"]; M = pd.read_pickle(R9 / "models9.pkl")["nets"]; d = p.index.strftime("%Y-%m-%d")
T = p[["BTC", "MSCI", "TBILL"]].copy(); T = T.assign(**{c.upper(): price(c).values for c in CO}); T.index = d; T.to_csv(C / "prices10.csv", float_format="%.10g")
b = B["base"]["Usual growth"]; X = pd.DataFrame(dict(drift=drift, swing=sg[:, 0], shares_forecast=ms, stress_btc_forecast=FS[:, 0], stress_shares_forecast=FS[:, 1]), d); X.to_csv(C / "forecasts10.csv", float_format="%.10g")
pd.DataFrame(np.column_stack([rh] + [np.where(np.isfinite(M[s, True][0]), M[s, True][0], b) for s in range(9)]), d, [f"rhythm_c{j}" for j in range(7)] + [f"net{s}_c{j}" for s in range(9) for j in range(7)]).to_csv(C / "chances10.csv", float_format="%.10g")
pd.DataFrame(np.column_stack([CN[s][c] for c in CO for s in range(9)]), d, [f"{c}_net{s}_c{j}" for c in CO for s in range(9) for j in range(7)]).to_csv(C / "coin_chances10.csv", float_format="%.10g")
pd.DataFrame(np.vstack([B["values"][0], B["values"][-1]]), ["before 2020-01-01", "from 2020-01-01"]).to_csv(C / "class_values10.csv", float_format="%.12g")
S = E[[c for c in E if c.startswith("RISK.")]].copy(); S.index = d; S.to_csv(C / "stress_inputs10.csv", float_format="%.10g"); print("exported", len(p), list(S))
