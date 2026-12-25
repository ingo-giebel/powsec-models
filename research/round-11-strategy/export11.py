"""Inputs for the second program: calls of round 10, prices, stress inputs; no result of round 11."""
from storm11 import *
C = H11 / "check"; d = CAL.strftime("%Y-%m-%d"); D = pd.read_pickle(H11.parent / "round10/joint10.pkl")["P"]
T = p[["BTC", "MSCI", "TBILL"]].copy()
sys.path[:0] = [str(H11.parent / "round10/code")]
import joint10 as j10
for c in ("eth", "ltc", "xrp", "bch", "xlm"): T[c.upper()] = j10.price(c).values
T.index = d; T.to_csv(C / "prices11.csv", float_format="%.10g"); S = E[[c for c in E if c.startswith("RISK.")] + ["ATTN.funding"]].copy(); S.index = d; S.to_csv(C / "stress11.csv", float_format="%.10g"); pd.DataFrame({k: np.array(list("BMT"))[q] for k, q in D.items()}, d[i0:i1]).to_csv(C / "calls11.csv"); print(len(T), list(D))
