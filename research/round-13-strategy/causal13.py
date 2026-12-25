"""Round 13: no input of a day may change if everything published later is changed. All raw series after a day are replaced by nonsense; the 14 inputs up to that day must stay the same to the last bit. Prints inputs only, no outcomes."""
import data13 as d; import numpy as np, pandas as pd
q = np.load(d.HERE.parent / "round12/shares12.npz"); days = pd.DatetimeIndex(q["days"]); rf, mk = pd.Series(q["rf"], index=days), pd.Series(q["R"][0], index=days); M = np.load(d.HERE / "macro13.npy"); old = d.parse_h15_series, d.parse_fred, d.parse_yahoo_close, pd.read_csv; out = {}
h = old[0]({"RIFSGFSM03_N.M", "RIMLPBAAR_N.M", "RIFLGFCY10_N.M", "RIFLGFCY10_N.B"}); print({k: (str(v.index[0].date()), str(v.index[1].date()), str(v.index[-1].date()), float(v.iloc[-1])) for k, v in h.items()})
for cut in ("1945-06-29", "1961-12-29", "1986-03-31", "1989-12-29", "2007-10-31", "2016-09-30", "2022-01-03"):
    c = pd.Timestamp(cut); g = np.random.default_rng(1)
    def spoil(s, month=False):
        """values that describe a time after the day are nonsense; a monthly value belongs to the end of its month"""
        s = s.copy(); late = (s.index + pd.offsets.MonthEnd(0) if month else s.index) > c; s[late] = g.uniform(.1, 50, int(late.sum())); return s
    d.parse_h15_series = lambda w: {k: spoil(v) for k, v in old[0](w).items()}; d.parse_fred = lambda n: spoil(old[1](n)); d.parse_yahoo_close = lambda n: spoil(old[2](n))
    def rc(f, *a, **k):
        x = old[3](f, *a, **k)
        if "shiller" in str(f):
            late = pd.to_datetime(x["Date"]) + pd.offsets.MonthEnd(0) > c
            for z in x.columns[1:]: x.loc[late, z] = g.uniform(1, 500, int(late.sum()))
        return x
    d.pd.read_csv = rc if False else rc; r2, m2 = rf.copy(), mk.copy(); r2[days > c] = .01; m2[days > c] = -.03; N = d.build_causal_macro(days, r2, m2); k = days <= c; a, b = M[k], N[k]; same = np.isfinite(a) == np.isfinite(b); out[cut] = float(np.nanmax(np.abs(a - b))); assert same.all() and out[cut] == 0, (cut, out[cut], [d.MACRO_NAMES[i] for i in range(14) if np.nanmax(np.abs(a[:, i] - b[:, i])) > 0]); assert np.nanmax(np.abs(M[~k] - N[~k])) > 0; pd.read_csv = old[3]
print("largest change of an input up to the day:", out); t = pd.DataFrame(M, days, d.MACRO_NAMES)
print(t.loc[["1929-09-03", "1981-08-31", "1987-08-25", "2000-03-24", "2006-12-29", "2008-12-15", "2020-03-23", "2022-01-03", "2023-06-30", "2026-10-30"]].round(2).T.to_string())
