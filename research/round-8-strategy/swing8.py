"""Appendix: what the swing networks of rounds 4 and 5 would have changed in the strategy. forecast = drift + swing x direction; direction = learned rhythm; swing = seven-day variance forecast of the network, scaled to 30 days. Also with the direction of market stress. A test of the SIZE of the swing, not of the direction."""
from lib8 import *
z = np.load(PSM / "round5/neural/out/forecasts.npz", allow_pickle=True); M = [str(x) for x in z["models"]]; od = pd.to_datetime([str(x) for x in z["origin"]]); f7 = pd.DataFrame(z["forecast__gk7"], od, M)
# the forecast of origin day d uses data up to d 00:00 UTC of the next day or earlier; taken two days late to be safe
at = lambda s: s.set_axis(s.index + pd.Timedelta(days=2)).reindex(p.index, method="ffill").values
print("usual size of the variance over 7 days", float(np.nanmedian(z["outcome__gk7"])), "one-day", float(np.nanmedian(z["outcome__gk1"]))); y7 = pd.Series(z["outcome__gk7"], od)
k_ = (p.index >= "2017-02-01") & (p.index <= "2019-12-31"); FACTOR = float(np.median(sg[k_, 0] / np.sqrt(at(f7["published formula"])[k_])))          # one factor for all models: seven-day daily swing -> 30-day swing
rz = Z7["RHYTHM"]; w6 = (np.log1p(w2["avg"]["RISK"][:, 0]) - drift) / sg[:, 0]; own = sg[:, 0]; out = {}
def scaled(v7):
    """daily variance over seven days -> swing over 30 days"""
    return np.sqrt(np.where(v7 > 0, v7, np.nan)) * FACTOR
# networks of round 4: corrections of the published seven-day forecast
R4 = PSM / "round4/neural/out"; sys.path.insert(0, str(PSM / "round4/neural/scripts")); b4 = pd.read_pickle(R4 / "prep-real.pkl"); coin = b4["btc"] if "btc" in b4 else b4["coins"]["btc"]
def four(tag):
    x = np.load(R4 / f"real/{tag}@2020-2026.npz"); t = np.concatenate([x[f"t_{y}"] for y in range(2020, 2027)]); d = np.concatenate([x[f"delta_{y}"] for y in range(2020, 2027)]).mean(1)[:, 1]; return pd.Series(coin["base"][t, 1] * np.exp(d), pd.to_datetime([str(coin["days"][i]) for i in t]))
for tag in ("N1-a", "N2-b", "N3"): f7[tag] = four(tag).reindex(f7.index)
ch = json.load(open(R4 / "real/n4.json")); print("network 4 takes", ch)
for name in ["N1-a", "N2-b", "N3", "gru-16", "gru-64", "patch-60", "patch-90", "harconv-1", "harconv-4", "harconv-8", "mlp-32", "mlp-128", "img-s", "img-m", "level-32", "gate-16", "pooled-large", "large-solo", "arch 1", "arch 2", "arch 3", "arch 4", "arch 5", "C1", "C2", "C4", "C5", "stat average (9)", "published formula", "HAR-RV", "30-day mean"]:
    s = scaled(at(f7[name])); ok = np.isfinite(s[i0 + 2:i1]).all(); s = np.where(np.isfinite(s), s, own); r_ = {}
    for d, zz in (("rhythm", rz), ("stress", w6)):
        F = np.c_[np.expm1(drift + s * zz), ms]; q = pos(F); r_[d] = float(money(q)); r_[d + " days changed"] = int((q != pos(np.c_[np.expm1(drift + own * zz), ms])).sum())
    q0 = pos(np.c_[np.expm1(drift), ms]); r_["alone"] = float(money(q0)); out[name] = r_ | dict(complete=bool(ok)); print(f"{name:24s}", r_, ok)
print("usual swing", {"rhythm": round(money(pos(frc(rz)))), "stress": round(money(pos(frc(w6))))}); json.dump(out, open(HERE / "swing8.json", "w"), indent=1)
