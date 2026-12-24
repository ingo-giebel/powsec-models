"""Round 7: old and new inputs for Bitcoin, ether and litecoin; only values usable at the close of each trading day. Read PLAN.md first."""
import csv, json, sys, zipfile
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(HERE.parent / "round6/code"))
import m6, models as M5, engine as e
import numpy as np, pandas as pd
D = HERE / "data"; PSM = m6.PSM; TD = pd.Timedelta; ME = pd.offsets.MonthEnd(0); lg = np.log
ECO7 = ["LIQ", "RATES", "RISK", "GROWTH", "VALUE", "CARRY", "ENERGY", "JOBS", "WEALTH", "AI", "UNCERTAINTY"]; OWN7 = ["CHAIN", "ATTN", "PRICE", "SECURITY", "CSTOCKS", "ALTCOINS"]; ALL7 = ECO7 + OWN7
GENESIS = {"btc": "2009-01-03", "ltc": "2011-10-13", "eth": "2015-07-30", "xrp": "2013-01-01"}; WIKI = {"btc": "Bitcoin", "eth": "Ethereum", "ltc": "Litecoin"}
def ser(v, ix): s = pd.Series(np.asarray(v, float), pd.DatetimeIndex(ix)).dropna().sort_index(); return s[~s.index.duplicated(keep="last")]
def yh(name, cut):
    old = m6.D / f"y_{name}.json"; m6.D, keep = (D if (D / f"y_{name}.json").exists() else m6.D), m6.D
    try: return m6.yahoo(name, cut)
    finally: m6.D = keep
def wiki(a):
    f = next((x for x in (D / f"wiki_{a}.json", m6.D / f"wiki_{a}.json") if x.exists()), None); i = json.load(open(f))["items"]; return ser([x["views"] for x in i], [pd.Timestamp(x["timestamp"][:8]) + TD(days=2) for x in i])
def rel(s, a, b): d = s.asfreq("D"); return lg((d.rolling(a, min_periods=a // 2).mean() + 1e-9) / (d.rolling(b, min_periods=int(b * .8)).mean() + 1e-9))
def bls():
    out = {}
    for f in sorted(D.glob("bls_post_*.json")):
        for s in json.load(open(f))["Results"]["series"]:
            for x in s["data"]:
                if x["value"] not in ("-", ""): out.setdefault(s["seriesID"], {})[pd.Timestamp(f"{x['year']}-{x['period'][1:]}-01") + ME] = float(x["value"])
    late = {pd.Timestamp("2025-09-30"): pd.Timestamp("2025-11-20"), pd.Timestamp("2025-10-31"): pd.Timestamp("2025-12-16"), pd.Timestamp("2025-11-30"): pd.Timestamp("2025-12-16")}      # delayed by the shutdown
    return {k: pd.Series(v).sort_index() for k, v in out.items()}, lambda s, d: s.set_axis([max(late.get(t, t), t + TD(days=d)) for t in s.index]).groupby(level=0).last()
def coin_close(c, cal, cut):
    """price at 16:00 New York; before the hourly bars start: Coin Metrics close of the day before"""
    q = np.load(PSM / f"round4/shared-data/{c}-1h.npz"); h = pd.Series(q["close"], q["ts"]); f = D / f"{c}-1h-tail.json"; b = json.load(open(f))["data"]["ohlc"] if f.exists() else []; h = pd.concat([h, pd.Series([float(x["close"]) for x in b], [int(x["timestamp"]) for x in b], dtype=float)]); h = h[~h.index.duplicated(keep="last")].sort_index()
    need = np.array([int(x.timestamp()) - 3600 for x in (cal + TD(hours=16)).tz_localize("America/New_York").tz_convert("UTC")]); i = np.searchsorted(h.index.values, need, side="right") - 1; v = np.where(i >= 0, h.values[i], np.nan); v = np.where((i >= 0) & (need - h.index.values[np.maximum(i, 0)] <= 3 * 86400), v, np.nan)
    cm = json.load(open(D / f"cm_{c}.json")); d = ser([x.get("PriceUSD") or np.nan for x in cm], [pd.Timestamp(x["time"][:10]) + TD(days=1) for x in cm])
    s = pd.Series(v, cal); last = d.reindex(cal, method="ffill", limit=5); print(c, "hourly prices from", s.first_valid_index().date(), "filled from daily:", int((s.isna() & last.notna()).sum()), "| gap at the seam", round(float(lg(s / last).abs().median()), 4)); return s.fillna(last), d[:cut]
def chain(rows, cal, cut):
    C = pd.DataFrame([{k: (float(x[k]) if x.get(k) not in (None, "") else np.nan) for k in ("AdrActCnt", "CapMVRVCur", "FlowInExNtv", "FlowOutExNtv", "HashRate", "IssTotNtv", "PriceUSD", "SplyCur")} for x in rows], index=pd.to_datetime([x["time"][:10] for x in rows]) + TD(days=2)).sort_index()[:cut]
    C = C[C.PriceUSD.first_valid_index():]; c = C.asfreq("D"); r = lambda s, k: s.rolling(k, min_periods=k // 2).mean(); at = lambda s: s.reindex(cal, method="ffill", limit=10); usd = c.IssTotNtv * c.PriceUSD; cap = lg(c.PriceUSD * c.SplyCur); ad = lg(r(c.AdrActCnt, 28))
    n = np.arange(1, len(c) + 1); u, w = ad.ffill().bfill().values, cap.ffill().bfill().values; mu, mw = np.cumsum(u) / n, np.cumsum(w) / n; b = (np.cumsum(u * w) / n - mu * mw) / np.maximum(np.cumsum(u * u) / n - mu ** 2, 1e-9)
    return {"mvrv": at(lg(c.CapMVRVCur)), "miners": at(lg(r(usd, 7) / r(usd, 365))), "hash": at(lg(r(c.HashRate, 30) / r(c.HashRate, 60))), "active": at(lg(r(c.AdrActCnt, 28) / r(c.AdrActCnt, 365))), "perUser": at(pd.Series(w - mw - b * (u - mu), c.index)), "netflow": at(r((c.FlowInExNtv - c.FlowOutExNtv) / c.SplyCur, 28))}, c
def new_groups(p, cut, btc_chain):
    cal = p.index; cut = pd.Timestamp(cut); at = lambda s, back=0: s[:cut].reindex(cal - TD(days=back), method="ffill").set_axis(cal); ch = lambda s, k: s - s.shift(k); G = {g: {} for g in ("VALUE", "CARRY", "ENERGY", "JOBS", "WEALTH", "AI", "SECURITY", "UNCERTAINTY", "CSTOCKS", "ALTCOINS")}
    X, _ = m6.macro(cut); y = {n: at(yh(n, cut)) for n in ("XLE", "XLU", "NVDA", "IGV", "MSTR", "MARA", "RIOT", "GBTC", "SPY", "VVIX", "OVX", "GVZ", "SKEW")} | {n: at(yh(n, cut), 1) for n in ("OIL", "NATGAS", "JPY", "AUDJPY", "MXNJPY", "USDT")}
    t = pd.read_excel(D / "xlsx/ie_data.xlsx", sheet_name="Data", header=None).iloc[8:]; t = t[pd.to_numeric(t[0], errors="coerce").notna()]; ix = [pd.Timestamp(int(float(a)), max(1, round((float(a) % 1) * 100)), 1) + ME + TD(days=5) for a in t[0]]; ecy = ser(pd.to_numeric(t[16], errors="coerce"), ix)
    G["VALUE"] = {"ecy": at(ecy), "ecy12": at(ecy) - at(ecy, 365)}
    r = [x.split(",") for f in ("jgb_all.csv", "jgb_now.csv") for x in open(D / f, encoding="cp932").read().splitlines() if x[:2] in ("19", "20")]; j2 = ser([float(x[2]) if x[2] not in ("-", "") else np.nan for x in r], [pd.Timestamp(x[0]) + TD(days=1) for x in r]); gap = at(X["y2"]) - at(j2)
    c = json.load(open(D / "cot_yen.json")); cot = ser([(float(x["lev_money_positions_long"]) - float(x["lev_money_positions_short"])) / float(x["open_interest_all"]) for x in c], [pd.Timestamp(x["report_date_as_yyyy_mm_dd"][:10]) + TD(days=6) for x in c])
    G["CARRY"] = {"gap": gap, "gap63": ch(gap, 63), "yen63": ch(lg(y["JPY"]), 63), "yenvol": lg(lg(y["JPY"]).diff().rolling(21).std()), "aud63": ch(lg(y["AUDJPY"]), 63), "mxn63": ch(lg(y["MXNJPY"]), 63), "cot": at(cot)}
    B, when = bls(); u, tmp, pay, el = B["LNS14000000"], B["CES6056132001"], B["CES0000000001"], B["APU000072610"]
    oil = lg(y["OIL"].where(y["OIL"] > 5)); w = btc_chain; rev = lg((w.IssTotNtv * w.PriceUSD).rolling(7, min_periods=4).mean() / w.HashRate.rolling(7, min_periods=4).mean()); rv = at(rev) - oil
    G["ENERGY"] = {"oil63": ch(oil, 63), "oil252": ch(oil, 252), "gas63": ch(lg(y["NATGAS"]), 63), "xle63": ch(lg(y["XLE"] / y["SPY"]), 63), "xlu63": ch(lg(y["XLU"] / y["SPY"]), 63), "power12": at(when(lg(el) - lg(el).shift(12), 20)), "hashoil": rv - rv.rolling(252).mean()}
    u3 = u.reindex(pd.date_range(u.index[0], u.index[-1], freq="ME")).interpolate().rolling(3).mean() if u.isna().any() or len(u) < 215 else u.rolling(3).mean(); u3 = u3[u3.index.isin(u.index)]
    G["JOBS"] = {"sahm": at(when(u3 - u3.rolling(13, min_periods=11).min(), 10)), "u12": at(when(u - u.shift(12), 10)), "temp12": at(when(lg(tmp) - lg(tmp).shift(12), 10)), "pay3": at(when(lg(pay) - lg(pay).shift(3), 10))}
    q = pd.read_csv(zipfile.ZipFile(D / "dfa.zip").open("dfa-networth-shares.csv")); q["d"] = [pd.Period(x.replace(":", ""), "Q").end_time.normalize() + TD(days=90) for x in q.Date]; top = q[q.Category.isin(["TopPt1", "RemainingTop1"])].groupby("d")["Net worth"].sum(); bot = q[q.Category == "Bottom50"].set_index("d")["Net worth"]
    G["WEALTH"] = {"top": at(top - top.shift(4)), "bottom": at(bot - bot.shift(4))}
    G["AI"] = {"nvda63": ch(lg(y["NVDA"] / y["SPY"]), 63), "nvda252": ch(lg(y["NVDA"] / y["SPY"]), 252), "igv63": ch(lg(y["IGV"] / y["SPY"]), 63), "wiki": at(rel(wiki("Artificial_intelligence"), 28, 365))}
    h = json.load(open(D / "hacks.json")); hk = pd.Series([float(x["amount"] or 0) for x in h], [pd.Timestamp(x["date"], unit="s").normalize() + TD(days=2) for x in h]).groupby(level=0).sum().reindex(pd.date_range("2011-06-21", cal[-1]), fill_value=0.)
    G["SECURITY"] = {"hacks": at(lg((hk.rolling(30).sum() + 1e6) / (hk.rolling(365).sum() * 30 / 365 + 1e6)).dropna()), "tether": at(lg(yh("USDT", cut)).abs().rolling(7).max(), 1)} | {k: at(rel(wiki(a), 28, 365)) for k, a in (("quantum", "Quantum_computing"), ("gox", "Mt._Gox"), ("tetherwiki", "Tether_(cryptocurrency)"), ("ponzi", "Ponzi_scheme"))}
    epu = pd.read_csv(D / "epu.csv"); epu = epu[pd.to_numeric(epu.year, errors="coerce").notna()]; ep = ser(epu.daily_policy_index, pd.to_datetime(epu[["year", "month", "day"]].astype(int)) + TD(days=10)); gp = pd.read_excel(D / "xlsx/gpr.xlsx"); gp = ser(gp.GPRD, pd.to_datetime(gp.date) + TD(days=10))
    yr = lambda s: lg(s) - lg(s).rolling(252, min_periods=200).mean(); G["UNCERTAINTY"] = {"policy": at(rel(ep["2009":], 28, 365)), "geo": at(rel(gp["2009":], 28, 365)), "oilvix": yr(y["OVX"]), "goldvix": yr(y["GVZ"]), "vvix": yr(y["VVIX"]), "skew": yr(y["SKEW"])}
    for n, g, k in (("aibubble", "AI", "news"), ("security", "SECURITY", "newstheft"), ("quantum", "SECURITY", "newsquantum"), ("ban", "SECURITY", "newsban")):
        f = D / f"gdelt_{n}.csv"
        if f.exists(): x = pd.read_csv(f, encoding="utf-8-sig"); G[g][k] = at(rel(ser(x["Value"], pd.to_datetime(x["Date"]) + TD(days=3)), 28, 365))
        else: MISSING.append(k)
    b = lg(p.BTCUSD); G["CSTOCKS"] = {"mstr": ch(lg(y["MSTR"]) - b, 63), "miners": ch((lg(y["MARA"]) + lg(y["RIOT"])) / 2 - b, 63), "gbtc": ch(lg(y["GBTC"]) - b, 63)}; G["ALTCOINS"] = {"eth": ch(lg(p.ETHUSD) - b, 63), "ltc": ch(lg(p.LTCUSD) - b, 63)}
    return G
MISSING = []; ALTS = ("eth", "ltc")
def inputs(cut):
    """{coin: (prices with the coin in column BTC, inputs, drift)}"""
    p, F, sign, drift, f5 = m6.inputs(cut); cal = p.index; cut = pd.Timestamp(cut); p = p.copy(); p["BTCUSD"] = p.BTC; px = {}; day = {}
    for c in ALTS: px[c], day[c] = coin_close(c, cal, cut); p[c.upper() + "USD"] = px[c]
    rows = json.load(open(PSM / "forecast-models/round2/cm.json")); _, bc = chain(rows, cal, cut); G = new_groups(p, cut, bc); out = {}
    fresh = pd.DataFrame({f"{g}.{k}": v.astype(float).replace([np.inf, -np.inf], np.nan) for g, q in G.items() for k, v in q.items()}, index=cal); at = lambda s: s.reindex(cal, method="ffill")
    for c in ("btc", *ALTS):
        E = pd.concat([F, fresh], axis=1).copy(); q = p.copy()
        if c != "btc":
            q["BTC"] = px[c]; L = lg(px[c]); ch_, _ = chain(json.load(open(D / f"cm_{c}.json")), cal, cut)
            for k, v in ch_.items(): E["CHAIN." + k] = v
            E["ATTN.wiki"] = at(rel(wiki(WIKI[c]), 7, 365)) if c in WIKI else np.nan; d = day[c]; x = lg((d.index - pd.Timestamp(GENESIS[c])).days.values.astype(float) + 1); z = lg(d.values); n = np.arange(1, len(x) + 1); mx, mz = np.cumsum(x) / n, np.cumsum(z) / n; b = (np.cumsum(x * z) / n - mx * mz) / np.maximum(np.cumsum(x * x) / n - mx * mx, 1e-12); a = mz - b * mx; i = np.searchsorted(d.index.values, cal.values, side="right") - 1; ok = i >= 200
            pw = np.where(ok, L.values - (a[np.maximum(i, 0)] + b[np.maximum(i, 0)] * lg(np.maximum((cal - pd.Timestamp(GENESIS[c])).days.values.astype(float), 1))), np.nan)
            for k, v in (("b_mom21", L - L.shift(21)), ("b_mom63", L - L.shift(63)), ("b_mom252", L - L.shift(252)), ("b_d200", L - L.rolling(200).mean()), ("b_high", L - L.rolling(252).max()), ("b_vol", lg(L.diff().rolling(21).std())), ("power", pd.Series(pw, cal))): E["PRICE." + k] = v
        out[c] = (q, E, drift)
    return out, f5
if __name__ == "__main__":
    import warnings; warnings.filterwarnings("ignore"); A, f5 = inputs(sys.argv[1]); pd.to_pickle(dict(A=A, f5=f5), HERE / sys.argv[2]); print("missing", MISSING)
    q, E, _ = A["btc"]; print(E.shape)
    for c in E: s = E[c]; print(f"{c:22s} from {s.first_valid_index().date()} nan after {int(s[s.first_valid_index():].isna().sum()):4d} last {s.last_valid_index().date()} mean {s.mean():8.3f} sd {s.std():7.3f} now {s.iloc[-1]:8.3f}") if s.notna().any() else print(c, "EMPTY")
    for c in ("eth", "ltc"): print(c, A[c][0].BTC.first_valid_index().date(), A[c][0].BTC.iloc[[-1]].to_dict(), {k: str(A[c][1][k].first_valid_index())[:10] for k in A[c][1] if k.split(".")[0] in ("CHAIN", "PRICE")})
