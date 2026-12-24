"""Run from this directory: sh py alignment.py. No project imports, no output files."""

from pathlib import Path
import pandas as pd, numpy as np, json

base = Path("../strategy")
six = Path("../../round6")
seven = Path("../../round7")
read = lambda f: json.loads(f.read_text())
cfg = read(base / "config.json")
fee = np.array([cfg["cost_per_side"][i] for i in ["BTC", "MSCI", "TBILL"]])
start = cfg["start"]
end = "2026-12-23"


def etf(t, verify=False, root=base):
    c = read(root / "data" / ("y_" + t + ".json"))["chart"]["result"][0]
    idx = (
        pd.to_datetime(c["timestamp"], unit="s", utc=True)
        .tz_convert("America/New_York")
        .tz_localize(None)
        .normalize()
    )
    a = c["indicators"]
    s = pd.Series(a["adjclose"][0]["adjclose"], idx)
    p = pd.Series(a["quote"][0]["close"], idx)
    if verify:
        ds = {
            pd.to_datetime(r["date"], unit="s").normalize(): r["amount"]
            for r in c.get("events", {}).get("dividends", {}).values()
        }
        d = pd.Series(ds, dtype=float).reindex(idx, fill_value=0)
        diff = (s / s.shift() - p / (p.shift() - d)).abs() * 1e4
        print(t, idx[0], len(ds), "worst residual bp", diff.max(), diff.idxmax())
    return s.loc[:end]


def coin(t="btc", hour=16):
    a = np.load("../../round4/shared-data/" + t + "-1h.npz")
    h = dict(zip(a["ts"], a["close"]))
    if t == "btc":
        h.update(
            {
                int(r["timestamp"]): float(r["close"])
                for r in read(base / "data/btc-1h-tail.json")["data"]["ohlc"]
            }
        )
    s = pd.Series(h).sort_index()
    s.index = (
        pd.to_datetime(s.index + 3600, unit="s", utc=True)
        .tz_convert("America/New_York")
        .tz_localize(None)
    )
    s = s[s.index.hour == hour]
    s.index = s.index.normalize()
    return s.loc[:end]


def panel(v=False):
    a = {t: etf(t, v) for t in "URTH BIL SPY QQQ ACWI GLD".split()}
    return pd.DataFrame({"BTC": coin(), **a}).reindex(a["SPY"].index).loc["2012":end]


def signals(f, style="relative"):
    state = 1
    out = []
    for b, m in f:
        d = 0.5 * (
            {
                "relative": abs(m),
                "gross": 1 + m,
                "symmetric": min(abs(m), abs(b)),
                "points": 1,
            }.get(style, abs(m))
        )
        trig = 0 if b - m >= d else 1 if m - b >= d else None
        if b < 0 and m < 0 and (style != "threshold_first" or trig is None):
            out.append(2)
            continue
        if trig is not None:
            state = trig
        elif out and out[-1] == 2 and style == "reset":
            state = 1
        elif out and out[-1] == 2 and style == "stay":
            out.append(2)
            continue
        out.append(state)
    return np.array(out)


def ledger(p, z, liquidate=False):
    r = np.diff(np.log(np.array(p)[:, :3]), axis=0)
    i = np.arange(len(z))
    x = r[i, z]
    switch = i[1:][np.diff(z) != 0]
    x[0] += np.log1p(-fee[z[0]])
    x[switch] += np.log1p(-fee[z[switch]]) + np.log1p(-fee[z[switch - 1]])
    if liquidate:
        x[-1] += np.log1p(-fee[z[-1]])
    return 1e5 * np.exp(x.sum()), len(switch), x


def shifts(p, z):
    r = np.diff(np.log(np.array(p)[:, :3]), axis=0)
    n = len(z)
    i = np.arange(n)
    v = np.array([r[i, np.roll(z, j)].sum() for j in i])
    print(
        "shift",
        [
            (
                j,
                len(v[j : n - j + 1]),
                sum(v[j : n - j + 1] >= v[0]),
                np.mean(v[j : n - j + 1] >= v[0]),
            )
            for j in [1, 21, 63, 126]
        ],
    )


def periods(p):
    s = np.log(p.BTC)
    t = (s.index - s.index[0]).days.to_numpy() / 365.25
    idx = s.index.searchsorted(s.index + pd.Timedelta(days=30))
    g = np.arange(1.5, 8.01, 0.25)
    for y in range(2016, 2027):
        lim = s.index.searchsorted(str(y))
        j = np.where(idx < lim)[0]
        r = s.values[idx[j]] - s.values[j]
        X = np.exp(2j * np.pi * t[j, None] / g)
        print(y, g[np.argmax(abs((r - r.mean()) @ X))], s.index[idx[j[-1]]].date())


if __name__ == "__main__":
    P = panel(True)
    p = P.loc[start:]
    print(p.iloc[[0, -1]], p.isna().sum())
    print("hold", p.iloc[-1] / p.iloc[0] * 1e5 * (1 - np.r_[fee, [0.0005] * 4]))
    print("period scan")
    periods(P.dropna())
    a = pd.read_pickle(base / "full.pkl")
    I = a["p"].index
    k = I.get_loc(start)
    print(
        "max raw diff", abs(p.to_numpy() - a["p"].iloc[k:, :7].to_numpy()).max(axis=0)
    )
    f = a["F"]["average"][k - 1 : -2]
    print("dates", I[k - 1], I[-3])
    for u in [f, np.expm1(f)]:
        for sty in [
            "relative",
            "threshold_first",
            "reset",
            "stay",
            "symmetric",
            "gross",
            "points",
        ]:
            z = signals(u, sty)
            print(sty, ledger(p, z)[:2], ledger(p, z, True)[0])
            if sty == "relative":
                shifts(p, z)
                print(p.index[1:-1][np.diff(z) != 0].strftime("%F").tolist())
    w = pd.read_pickle(six / "wave2.pkl")
    print("r6")
    for z in [
        pd.read_pickle(six / "rhythm6.pkl")["pos"],
        w["P"]["BAG BOOSTING cal"],
        signals(np.expm1(w["avg"]["BOOSTING cal"][k - 1 : -2])),
        signals(w["avg"]["BOOSTING cal"][k - 1 : -2]),
    ]:
        z = z[-len(p) + 1 :]
        print(ledger(p, z)[:2], ledger(p, z, True)[0])
        shifts(p, z)
    a5 = pd.DataFrame(
        [x[3]["chosen"] for x in read(base / "robust.json") if x[0] == "placebo"]
    )
    print(a5.shape, (a5[["blend", "btc"]].values[:, :, None] >= [0.2, 1, 2.76]).sum(0))
