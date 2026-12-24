import json, numpy as np, pandas as pd, concurrent.futures as cf, robust as r
M = r.M; NAMES = ["trend", "momentum", "mvrv", "ridge", "forest", "boosting"]
def job(k):
    d = pd.read_pickle("full.pkl"); p, f = d["p"], d["f"].drop(columns=["sin", "cos"])
    v = pd.Series({pd.Timestamp(x["time"][:10]): float(x["CapMVRVCur"]) for x in json.load(open("../../forecast-models/round2/cm.json")) if x.get("CapMVRVCur")}).sort_index()
    f["mvrv"] = np.log(v.reindex(p.index - pd.Timedelta(days=2), method="ffill").values); M.SETS["mvrv"] = (["mvrv"], [])
    M.MODELS = ["mean"] + NAMES + ["average"]; F = M.forecasts(p, f, first=str((pd.Timestamp("2015-07-01") + pd.Timedelta(days=9 * k)).date()), seed=20261224 + 100 * k); return str(v.index[-1].date()), r.pick(p, F, NAMES + ["average"])
if __name__ == "__main__":
    with cf.ProcessPoolExecutor(3) as ex: o = list(ex.map(job, range(9)))
    json.dump(o, open("mvrv.json", "w"), default=float); print("last value", o[0][0])
    for m in NAMES + ["average", "chosen"]: print(f"{m:10s}", "first run %.2fM btc %+.0f%%" % (o[0][1][m]["final"] / 1e6, 100 * o[0][1][m]["btc"]), "| all", [round(x[1][m]["final"] / 1e6, 2) for x in o], "| median vs btc %+.0f%%" % (100 * np.median([x[1][m]["btc"] for x in o])))
