"""Second calculation: a depot with units and fees, day by day, prices straight from the raw files. Shares no code with engine.py."""
import json, datetime as dt, zoneinfo, pickle, bisect
import pandas as pd, numpy as np
NY = zoneinfo.ZoneInfo("America/New_York"); C = json.load(open("config.json")); fee = C["cost_per_side"]
def y(n):
    r = json.load(open(f"data/y_{n}.json"))["chart"]["result"][0]; return {dt.datetime.fromtimestamp(t, NY).date(): v for t, v in zip(r["timestamp"], r["indicators"]["adjclose"][0]["adjclose"]) if v}
U, B = y("URTH"), y("BIL"); z = np.load("../../round4/shared-data/btc-1h.npz"); H = dict(zip(z["ts"].tolist(), z["close"].tolist()))
for b in json.load(open("data/btc-1h-tail.json"))["data"]["ohlc"]: H.setdefault(int(b["timestamp"]), float(b["close"]))
def btc(d): return H[int(dt.datetime(d.year, d.month, d.day, 15, tzinfo=NY).timestamp())]          # bar 15:00 to 16:00
days = [d for d in sorted(U) if dt.date(2019, 12, 1) <= d <= dt.date(2026, 12, 23)]; px = {d: {"BTC": btc(d), "MSCI": U[d], "TBILL": B[d]} for d in days}
F = pickle.load(open("full.pkl", "rb"))["F"]; I = [x.date() for x in pickle.load(open("full.pkl", "rb"))["p"].index]; res = json.load(open("results.json"))
def depot(model, mode, thr, every):
    start = days.index(dt.date(2020, 1, 2)); cash = float(C["start_capital_usd"]); held = None; units = 0.0; risky = "MSCI"; bills = False; trades = 0
    for n, i in enumerate(range(start, len(days))):
        d, prev = days[i], days[i - 1]
        if i == len(days) - 1: break
        if n % every == 0:
            fb, fm = F[model][I.index(prev)]; gap = fb - fm; hurdle = thr if mode == "points" else thr * abs(fm)
            if gap > 0 and gap >= hurdle: risky = "BTC"
            if gap < 0 and -gap >= hurdle: risky = "MSCI"
            bills = fb < 0 and fm < 0
        want = "TBILL" if bills else risky
        if want != held:
            if held: cash = units * px[d][held] * (1 - fee[held]); trades += 1
            units = cash * (1 - fee[want]) / px[d][want]; held = want
    return units * px[days[-1]][held], trades
rows = {q: r["setting"] for q, r in res["family"].items() if q != "adaptive"}; bad = 0
for q, s in list(rows.items()) + [("literal " + m, f"{m} | 50 points | every 1") for m in res["literal"]]:
    m, t, e = [x.strip() for x in s.split("|")]; v, k = depot(m, "relative" if "relative" in t else "points", float(t.split("%")[0].split()[0]) / 100, int(e.split()[1])); r = res["literal"][q[8:]] if q.startswith("literal") else res["family"][q]
    ok = abs(v / r["final"] - 1) < 1e-6 and k == r["trades"]; bad += not ok; print(f"{q:22s}{v:12.0f}{r['final']:12.0f} {k:4d}{r['trades']:4d} {'ok' if ok else 'DIFFERENT'}")
a, b = days[days.index(dt.date(2020, 1, 2))], days[-1]
for k in ("BTC", "MSCI", "TBILL"): v = 1e5 * (1 - fee[k]) * px[b][k] / px[a][k]; print("hold", k, round(v), round(res["hold"][k]["final"]), px[a][k], px[b][k])
# expanding mean and trend forecast, slow and separate, on five days
p = pickle.load(open("full.pkl", "rb"))["p"]; L = np.log(p[["BTC", "MSCI"]].to_numpy()); up = np.log(p["BTC"]) > np.log(p["BTC"]).rolling(200).mean()
for day in ("2020-03-16", "2021-04-15", "2022-06-15", "2024-03-01", "2026-10-01"):
    t = p.index.get_loc(pd.Timestamp(day)); s = [j for j in range(t) if p.index[j] + pd.Timedelta(days=30) <= p.index[t]]; o = [L[bisect.bisect_right(p.index, p.index[j] + pd.Timedelta(days=30)) - 1] - L[j] for j in s]; m = np.expm1(np.mean(o, 0)); d = np.abs(m - F["mean"][t]).max(); bad += d > 1e-9; print(day, "mean forecast", m.round(4), "difference", d)
print("PROBLEMS", bad)
