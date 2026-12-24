"""Follow-up checks, written AFTER the deciding run. They change no verdict."""
import pickle, json, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from pathlib import Path
import models as m, inputs, evaluate as ev, forecast as fc
from forecasts import SWING
OUT = Path(__file__).resolve().parents[1]; raw = inputs.real(); F = pickle.load(open(OUT / "data/results.pkl", "rb")); P = m.Prices(raw["days"], raw["daily"], raw["m5"]); F["prices"] = P; R = json.loads((OUT / "results.json").read_text()); X = {}
# a. daily candles against 5-minute bars
d, o5 = inputs.bars(raw["m5"], 288); o1 = raw["daily"][[P.ix[x] for x in d]]; e = np.abs(o5 / o1 - 1); bad = e.max(1) > 1e-6; T = pd.DataFrame(e[bad], columns=["open", "high", "low", "close"], index=np.array(d)[bad]); T["year"] = T.index.str[:4]
X["daily_vs_5min"] = dict(per_year=T.groupby("year").size().to_dict(), by_field={c: int((T[c] > 1e-6).sum()) for c in ("open", "high", "low", "close")}, larger_than_1_percent=[(i, [round(float(100 * v), 2) for v in r[:4]]) for i, r in zip(T.index, T.to_numpy()) if max(r[:4]) > .01][:40])
g5 = np.maximum(fc.garman_klass(*np.log(o5).T), 1e-7); i = np.array([P.ix[x] for x in d]); late = i >= P.s; X["daily_vs_5min"]["log_variance_gap_since_2015_07"] = dict(days=int((np.abs(np.log(g5 / P.var[i]))[late] > .01).sum()), largest=float(np.abs(np.log(g5 / P.var[i]))[late].max()))
per = {h: ev.spans(P.days, ev.PRICE, h) for h in (1, 7)}; [per[h].update(AB=np.r_[per[h]["A"], per[h]["B"]]) for h in per]
# b. miss in points (mean-level forecasts): raw p against best rule of each kind and present model
pts = lambda a, b: np.abs(100 * np.sqrt(a) - 100 * np.sqrt(b)); X["points"] = {}
for h in (1, 7):
    y = fc.later_mean(P.var, h); f = {k[2]: v for k, v in F.items() if k[0] == "S" and k[1] == h}; rules = [k for k in f if k not in SWING and k != "present model"]
    for c in ("HAR-RV", "HAR two regimes", "Average"):
        X["points"][f"S{h} {c}"] = {p: dict(model=float(pts(y, f[c])[per[h][p]].mean()), present=float(pts(y, f["present model"])[per[h][p]].mean()), rule=min(float(pts(y, f[k])[per[h][p]].mean()) for k in rules), p_present=ev.test((pts(y, f["present model"]) - pts(y, f[c]))[per[h][p]], h)["p"], p_rules=max(ev.test((pts(y, f[k]) - pts(y, f[c]))[per[h][p]], h)["p"] for k in rules)) for p in ("A", "B", "AB")}
# c. swing: gain over the present model per year; days that decide development
X["swing_per_year"] = {}; X["swing_days"] = {}
for h, cs in ((1, ("HAR-RV", "HAR two regimes", "Average")), (7, ("HAR-RV", "HAR two regimes", "Average"))):
    y = fc.later_mean(P.var, h); q = lambda k: fc.qlike(y, F["S", h, k]); yr = np.array([x[:4] for x in P.days])
    for c in cs:
        X["swing_per_year"][f"S{h} {c}"] = {a: float(100 * (1 - np.nanmean(q(c)[(yr == a)]) / np.nanmean(q("present model")[yr == a]))) for a in map(str, range(2017, 2027))}
        g = (q("present model") - q(c)); dv = per[h]["dev"]; k = dv[np.argsort(g[dv])[:5]]; X["swing_days"][f"S{h} {c}"] = [(P.days[a + 1], round(float(g[a]), 1), float(f"{y[a]:.3g}"), float(f"{F['S', h, c][a]:.3g}"), float(f"{F['S', h, 'present model'][a]:.3g}"), float(f"{P.rv[a]:.3g}"), float(f"{P.var[a]:.3g}")) for a in k]
        chosen = [a for a in map(str, range(2020, 2027))]; X["swing_per_year"][f"S{h} {c} p without one year"] = {a: ev.test(g[[j for j in per[h]["AB"] if yr[j] != a]], h)["p"] for a in chosen}
# d. D5 against the ten-minute rule as yes/no and mean of the epoch's later part
T = F["D5"]; T = T[np.isfinite(T["actual"])]; g = T["epoch"].to_numpy(); evn = T["event"].to_numpy(float); ep = sorted(set(g)); L = {k: pd.Series((T[k].to_numpy() - evn)**2).groupby(g).mean().reindex(ep).to_numpy() for k in ("ten minutes, yes/no", "Past surprises", "Published distribution", "past frequency", "last 26 epochs")}
fst, lst = T.groupby("epoch")["day"].min().tolist(), T.groupby("epoch")["day"].max().tolist(); pe = {p: np.array([i for i in range(len(ep)) if a <= fst[i] and lst[i] < b]) for p, (a, b) in ev.NET.items()}; pe["AB"] = np.r_[pe["A"], pe["B"]]
X["D5_ten_minutes"] = {k: {p: dict(gain=float(100 * (1 - L[k][i].mean() / L["ten minutes, yes/no"][i].mean())), p=ev.test((L["ten minutes, yes/no"] - L[k])[i], 1, 2)["p"]) for p, i in pe.items()} for k in ("Past surprises", "Published distribution")}
X["D5_past_surprises_without_one_year"] = {a: ev.test((L["past frequency"] - L["Past surprises"])[[i for i in pe["AB"] if fst[i][:4] != a]], 1, 2)["p"] for a in map(str, range(2020, 2027))}
# e. present model of V5, V1, F7 against every rule
rules = ["all days", "all days, weekday", "last 365 days", "last 365 days, weekday"]; days = {"btc": P.days} | {c: F["coin", c]["days"] for c in inputs.COINS}; ret = {"btc": P.ret} | {c: F["coin", c]["ret"] for c in inputs.COINS}; X["present_limits"] = {}
for k, a in m.ALPHAS.items():
    S = {}
    for q in (*rules, "present model", "Average"):
        series = {}
        for c in days:
            f = F["V", c, k, q] if q != "Average" else (F["V", c, k, R[k]["average_of"][0]] + F["V", c, k, R[k]["average_of"][1]]) / 2
            series[c] = pd.Series(np.where(np.arange(len(days[c])) >= (0 if c == "btc" else 500), ev.fz0(np.r_[ret[c][1:], np.nan], f, a), np.nan), index=days[c])
        S[q] = pd.DataFrame(series).reindex(P.days)
    for who, get in (("bitcoin", lambda t: t["btc"].to_numpy()), ("six coins", lambda t: t.mean(axis=1).to_numpy())):
        X["present_limits"][f"{k} {who}"] = {p: dict(gain=float(100 * (min(get(S[r])[per[1][p]].mean() for r in rules) - get(S["present model"])[per[1][p]].mean())), p=max(ev.test((get(S[r]) - get(S["present model"]))[per[1][p]])["p"] for r in rules)) for p in ("A", "B", "AB")}
z = F["event", "F7"]; b = lambda k: (F["F7", k] - z)**2; X["present_F7"] = {p: dict(gain=float(100 * (1 - b("present model")[per[7][p]].mean() / min(b(r)[per[7][p]].mean() for r in ("past frequency", "last 365 days")))), p=max(ev.test((b(r) - b("present model"))[per[7][p]], 7)["p"] for r in ("past frequency", "last 365 days"))) for p in ("A", "B", "AB")}
# f. slow days: observed per year; share of A explained by summer 2021
D = F["B7", "days"]; s = {}; C = m.Chain(raw["blocks"], raw["adj"], raw["anchor"]); yb = np.array([x[:4] for x in D]); X["slow_days_per_year"] = {a: int((C.count[yb == a] < 115).sum()) for a in map(str, range(2015, 2027))}
i = ev.spans(D, ev.NET, 7); h = F["event", "B7"]; no21 = np.array([j for j in np.r_[i["A"], i["B"]] if not "2021-05-15" <= D[j] <= "2021-07-31"]); bb = lambda k: (F["B7", k] - h)**2
X["B7_without_May_to_July_2021"] = {k: dict(gain_rule=float(100 * (1 - bb(k)[no21].mean() / min(bb("past frequency")[no21].mean(), bb("last 365 days")[no21].mean()))), gain_poisson=float(100 * (1 - bb(k)[no21].mean() / bb("present: Poisson 144")[no21].mean())), observed=float(100 * h[no21].mean())) for k in ("Power of 7 days", "Power of 14 days")}
from run import clean
(OUT / "followup.json").write_text(json.dumps(clean(X), indent=1)); print(json.dumps(clean(X), indent=None, separators=(",", ":")).replace('},"', '},\n"'))
