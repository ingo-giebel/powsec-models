"""Does the bubble network use anything after the day of its forecast? The cut test of models9.py cut the Bitcoin files, but read the
cases of the 98 markets from the full files. Here the market files are cut on 2022-12-30 as well. Run with python3.14 -I -B cutmarkets.py.
A: same markets as in the test, files cut.  B: the screen of 1,500 closes is applied to the cut files too."""
import json, sys, tempfile
from pathlib import Path
R9 = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R9 / "code"))
import models9 as m9, numpy as np, pandas as pd
END = pd.Timestamp("2022-12-30")

def series(f):
    q = json.load(open(f))["chart"]["result"][0]
    c = q["indicators"].get("adjclose", [{}])[0].get("adjclose") or q["indicators"]["quote"][0]["close"]
    s = pd.Series(c, pd.to_datetime(q["timestamp"], unit="s").normalize(), dtype=float).dropna(); s = s[s > 0]
    return s[~s.index.duplicated(keep="last")]

def cases(end, screen_after_cut):
    """the lines of models9.markets(), with the files cut on `end`"""
    X, V, D, N = [], [], [], []
    for f in sorted((R9 / "data").glob("*.json")):
        full = series(f); s = full[full.index <= end] if end is not None else full
        if len(s if screen_after_cut else full) < 1500 or len(s) < 60: continue
        l = np.log(s).diff().clip(-.3, .3).fillna(0).cumsum(); d = l.diff(); sg = (d.pow(2).ewm(halflife=30, min_periods=60).mean() * 21) ** .5
        mu = d.expanding(504).mean() * 21; v = ((l.shift(-21) - l - mu) / (sg + 1e-9)).clip(-3, 3); known = pd.Series(l.index, l.index).shift(-21)
        x = m9.features(l); ok = np.isfinite(x).all(1) & np.isfinite(v.values) & (sg.values > 1e-4); k = np.flatnonzero(ok)[::5]
        if len(k): X.append(x[k]); V.append(v.values[k]); D.append(known.values[k]); N.append(f.stem)
    return (np.concatenate(X).astype("float32"), np.concatenate(V), np.concatenate(D)), N

if __name__ == "__main__":
    out = {}; stored = pd.read_pickle(R9 / "markets.pkl"); (full, names) = cases(None, False)
    out["my cases equal markets.pkl"] = bool(all(np.array_equal(a, b) for a, b in zip(full, stored))); out["markets"] = len(names)
    old = pd.read_pickle(R9 / "models9cut.pkl")["nets"][0, True]; whole = pd.read_pickle(R9 / "models9.pkl")["nets"][0, True]
    for label, screen in (("A same markets", False), ("B screen on cut files", True)):
        m, k = cases(END, screen); o = dict(markets=len(k), dropped=sorted(set(names) - set(k)), cases=len(m[0]), last_known=str(m[2].max())[:10]); same = {}
        for y in range(2016, 2023):
            a, b = m[2] < np.datetime64(f"{y}-01-01"), stored[2] < np.datetime64(f"{y}-01-01")
            same[y] = [int(a.sum()), int(b.sum()), bool(a.sum() == b.sum() and all(np.array_equal(u[a], w[b]) for u, w in zip(m, stored)))]
        o["training cases per refit: cut, full, identical"] = same
        with tempfile.TemporaryDirectory() as t:
            m9.HERE = Path(t); pd.to_pickle(m, m9.HERE / "markets.pkl"); P, vals = m9.job((0, True, True))[1]; m9.HERE = R9
        n = len(P); ok = np.isfinite(P).all(1); o["days with a forecast"] = int(ok.sum())
        for what, ref in (("largest difference to the published cut test", old), ("largest difference to the published full run", whole)):
            Q = ref[0][:n]; o[what] = float(np.abs(P[ok] - Q[ok]).max())
        o["largest difference of the class values"] = max(float(np.abs(vals[y] - whole[1][y]).max()) for y in range(2016, 2023)); out[label] = o
    json.dump(out, open(Path(__file__).with_name("cutmarkets.json"), "w"), indent=1); print(json.dumps(out, indent=1))
