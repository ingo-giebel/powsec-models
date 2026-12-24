"""Data for the figures and tables of the paper, the table of every daily call with its value, and the weights for trade_signal.py."""
from eval9 import *
D = pd.read_pickle(HERE / "eval9.pkl"); doc = json.load(open(HERE / "eval9.json")); day = CAL[i0:i1 + 1]; c0 = json.load(open(PSM / "round8/curves8.json")); pick = [int(np.searchsorted(day.values, np.datetime64(d))) for d in c0["dates"]]; LEAD = "Rhythm + bubble network"
rng = np.random.default_rng(9); m = i1 - i0; paths = np.empty((4000, len(pick)))
for b in range(4000):
    ch = rng.random(m) < 1 / 252; ch[0] = True; k = np.flatnonzero(ch); a = (rng.integers(3) + np.r_[0, np.cumsum(rng.integers(1, 3, len(k) - 1))]) % 3; paths[b] = e.wealth(np.repeat(a, np.diff(np.r_[k, m])), R)[pick]
w = D["W"]; c0["values"][LEAD] = [round(float(w[LEAD][i])) for i in pick]; c0["final"][LEAD] = round(float(w[LEAD][-1])); q = D["P"][LEAD]; ch = np.flatnonzero(np.r_[True, np.diff(q) != 0])
c0["chimpanzees"] = {str(x): [round(float(v)) for v in np.quantile(paths, x / 100, axis=0)] for x in (5, 50, 95)}; c0["calls_of_the_leading_model"] = [dict(day=str(CAL[i0 + a].date()), asset="BMT"[q[a]], bitcoin=round(float(p.BTC.values[i0 + a])), money=round(float(w[LEAD][a]))) for a in ch]; json.dump(c0, open(HERE / "curves9.json", "w"), indent=1)
# chimpanzee ranges per strategy, in doublings against Bitcoin held
out = {}
for j, (k, x) in enumerate(D["P"].items()): v = doc["value"][k]; c = np.log2(chimps(max(v["changes"], 1), np.random.default_rng(1000 + j)) / HOLD); out[k] = dict(strategy=v["doublings_vs_bitcoin"], low=float(np.quantile(c, .05)), median=float(np.median(c)), high=float(np.quantile(c, .95)), top=float(np.quantile(c, .99)), beats=v["beats_chimps"], holm=v.get("holm_chimp"))
json.dump(out, open(HERE / "chimps9.json", "w"), indent=1)
# matrix: forecasts of the leading model on every day since 2020
F = D["F"][LEAD]; t = np.arange(i0 - 1, n); json.dump(dict(day=[str(CAL[x].date()) for x in t[::3]], bitcoin=[round(100 * float(F[x, 0]), 2) for x in t[::3]], shares=[round(100 * float(F[x, 1]), 2) for x in t[::3]], now=[round(100 * float(x), 2) for x in F[-1]]), open(HERE / "matrix9.json", "w"))
# rhythm: wave and surprise
z = Z7["RHYTHM"]; json.dump(dict(day=[str(CAL[x].date()) for x in range(0, n, 10)], price=[round(float(p.BTC.values[x]), 2) for x in range(0, n, 10)], wave=[None if CAL[x] < pd.Timestamp("2016-01-04") else round(float(z[x]), 3) for x in range(0, n, 10)]), open(HERE / "rhythm9.json", "w"))
# every daily call with the value of its day
names = {k: v for k, v in D["P"].items()}; T = np.arange(i0, i1); g = {}
for k, x in names.items(): g[k + " | asset"] = np.array(list("BMT"))[x]; g[k + " | bits"] = np.round(np.diff(np.log2(w[k])) - np.log2(1 + R[:, 0]), 5)
rows = pd.DataFrame({"held_from_close_of": [str(CAL[x].date()) for x in T], "bitcoin_next_day_pct": (100 * R[:, 0]).round(3), "shares_next_day_pct": (100 * R[:, 1]).round(3), "bitcoin_minus_shares_30d_pct": np.where(OK, 100 * np.expm1(GAP), np.nan).round(2), "surprise_bits": np.where(OK, BITS[CLS(np.nan_to_num(GAP))], np.nan).round(2)} | {k: v for k, v in g.items() if k.split(" | ")[0] in ("Average of nine models", "Boosted trees, all data and halving", "Learned four-year rhythm", "Market stress and credit", LEAD, "Halving clock (crude rule)")}); rows.to_csv(HERE / "calls9.csv", index=False)
# weights of the first run for the program of the paper
K_ = pd.read_pickle(HERE / "weights9.pkl"); s6 = lambda x: json.loads(json.dumps(np.asarray(x, float).tolist()), parse_float=lambda y: float(f"{float(y):.5g}"))
json.dump(dict(about="Bubble network: first of nine runs, five networks for each year, trained on data before January 1 of that year. Layers 14, 24, 12, 7; tanh; softmax.", inputs=m9.FEATURES, edges=m9.EDGES.tolist(), class_values=s6(B_ := K_[2020]["values"]), years={str(y): dict(mean=s6(v["mean"]), sd=s6(v["sd"]), layers=[dict(weights=s6(a), bias=s6(b[:, 0])) for a, b in zip([*v["W"], v["O"]], [*v["B"], v["o"]])]) for y, v in K_.items()}), open(HERE / "bubble-network.json", "w"), separators=(",", ":"))
import os; print({f: os.path.getsize(HERE / f) // 1000 for f in ("curves9.json", "chimps9.json", "matrix9.json", "rhythm9.json", "calls9.csv", "bubble-network.json")}); print(c0["calls_of_the_leading_model"]); print({k: (round(v["strategy"], 2), round(v["low"], 2), round(v["median"], 2), round(v["high"], 2), v["holm"]) for k, v in out.items()}); print("chimp band end", {k: v[-1] for k, v in c0["chimpanzees"].items()})
# lead in the two falls and outside
yr = CAL[i0 + 1:i1 + 1]; f = (yr.year == 2022) | (yr >= "2025-10-01"); lb = np.log1p(R[:, 0]); print({k: [round(float(np.exp((np.diff(np.log(w[k])) - lb)[x].sum())), 2) for x in (f, ~f)] for k in (LEAD, "Learned four-year rhythm", "Boosted trees, all data and halving", "Halving clock (crude rule)")})
# the two tables from which the second program (check/recalc9.py) starts
(HERE / "check").mkdir(exist_ok=True); x = pd.DataFrame({k: np.array(list("BMT"))[q] for k, q in D["P"].items()}, index=[str(z.date()) for z in CAL[i0:i1]]); x.index.name = "held_from_close_of"; x.to_csv(HERE / "check/positions.csv"); y = p[["BTC", "MSCI", "TBILL"]].copy(); y.index = [str(z.date()) for z in y.index]; y.index.name = "day"; y.to_csv(HERE / "check/prices.csv")
