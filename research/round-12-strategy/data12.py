"""Round 12: daily returns of 49 US industries since 1926, the US market, five regions since 1990, MSCI World since 1972; inputs from the prices alone. Values of a day use only this day and earlier ones."""
import os, sys
for v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ.setdefault(v, "1")
import warnings; warnings.filterwarnings("ignore"); sys.dont_write_bytecode = True
import json, re; from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parents[1]; D = HERE / "data"; H, DEPTH = 63, .10; STEP = 5
def french(name, section=None):
    """daily table of the data library of Kenneth French in log returns"""
    f = next((D / f"x_{name}").glob("*")); t = f.read_text(errors="replace").splitlines(); i = 0 if section is None else next(k for k, x in enumerate(t) if section in x); a = next(k for k in range(i, len(t)) if re.match(r"\s*\d{8}", t[k])); head = [x.strip() for x in t[a - 1].split(",")][1:]; rows = []
    for x in t[a:]:
        if not re.match(r"\s*\d{8}", x): break
        rows.append([float(z) for z in x.replace(" ", "").split(",") if z])
    q = pd.DataFrame([r[1:] for r in rows], pd.to_datetime([str(int(r[0])) for r in rows]), head); return q.where(q > -99) / 100
def load():
    ind = french("49_Industry_Portfolios_daily", "Average Value Weighted Returns -- Daily"); us = french("F-F_Research_Data_Factors_daily"); mk = us["Mkt-RF"] + us["RF"]; reg = {}
    for k, n in (("World", "Developed_3_Factors_Daily"), ("Europe", "Europe_3_Factors_Daily"), ("Japan", "Japan_3_Factors_Daily"), ("Asia-Pacific", "Asia_Pacific_ex_Japan_3_Factors_Daily"), ("North America", "North_America_3_Factors_Daily")): f = french(n); reg[k] = np.log1p(f["Mkt-RF"] + f["RF"])
    return np.log1p(ind), np.log1p(mk), np.log1p(us["RF"]), reg
OWN = ["size of the swing", "return of 1 week", "1 month", "3 months", "1 year", "distance from the 1-year high", "distance from the 2-year high", "swing of 1 month against 1 year", "swing of 3 months against 2 years", "swing against its long median", "share of falls in the swing", "skew of 3 months", "days since the 1-year high"]
WIDE = ["market: 1 month", "market: 1 year", "market: distance from the 1-year high", "market: swing against its long median", "average correlation of industries", "its change", "share of the main direction (absorption)", "its change", "turbulence", "industries above their 200-day average", "spread between industries", "banks against the market", "cyclical against defensive industries", "industries at a new low"]
def own(r):
    """13 inputs of one series of log returns"""
    s = r.cumsum(); v = lambda k, m=None: r.rolling(k, min_periods=m or k // 2).std() + 1e-9; y = v(252, 126); hi, hi2 = s.rolling(252, min_periods=126).max(), s.rolling(504, min_periods=252).max(); u = lambda k: (s - s.shift(k)) / (y * k ** .5); e = r.pow(2).ewm(halflife=21, min_periods=42).mean() ** .5; neg = r.clip(upper=0).pow(2).rolling(63, min_periods=42).sum() / (r.pow(2).rolling(63, min_periods=42).sum() + 1e-12)
    since = s.rolling(252, min_periods=126).apply(lambda a: len(a) - 1 - a.argmax(), raw=True) / 252
    return np.column_stack([np.log(e * 252 ** .5) + 1.6, u(5), u(21), u(63), u(252), (s - hi) / (y * 252 ** .5), (s - hi2) / (y * 504 ** .5), np.log(v(21) / y), np.log(v(63) / v(504, 252)), np.log(e / e.expanding(504).median()), 4 * (neg - .5), r.rolling(63, min_periods=42).skew(), since])
def wide(ind, mk):
    """14 inputs on the state of the whole market, from its industries"""
    I = ind.dropna(axis=1, how="all"); R = I.fillna(0).values; ok = I.notna().values; T, N = R.shape; s = I.fillna(0).cumsum(); m = own(mk); z = (I / (I.rolling(252, min_periods=126).std() + 1e-9)).clip(-6, 6); Z = np.nan_to_num(z.values); C = np.full((T, 5), np.nan)
    for t in range(252, T, STEP):
        k = ok[t - 251:t + 1].all(0); a = Z[t - 251:t + 1][:, k]; n = k.sum()
        for j, w in ((0, 252), (1, 63)): c = np.corrcoef(a[-w:].T + 1e-12 * np.random.default_rng(0).standard_normal((n, w))); C[t, j] = (c.sum() - n) / (n * (n - 1)); C[t, 2 + j] = np.linalg.eigvalsh(c)[-max(1, n // 10):].sum() / n
        cov = np.cov(a[:-21].T) + .1 * np.eye(n); x = a[-21:] - a[:-21].mean(0); C[t, 4] = np.log(np.einsum("ij,jk,ik->i", x, np.linalg.inv(cov), x).mean() / n)
    C = pd.DataFrame(C, I.index).ffill(limit=STEP).values; above = ((s > s.rolling(200, min_periods=100).mean()) & I.notna()).sum(1) / I.notna().sum(1); low = ((s <= s.rolling(252, min_periods=126).min()) & I.notna()).sum(1).rolling(21).mean() / I.notna().sum(1); disp = np.log(I.std(axis=1).rolling(21).mean() / I.std(axis=1).rolling(252, min_periods=126).mean())
    rel = lambda A, B, k=63: (I[A].mean(axis=1).rolling(k).sum() - (B if isinstance(B, pd.Series) else I[B].mean(axis=1)).rolling(k).sum()) / (mk.rolling(252, min_periods=126).std() * k ** .5)
    return np.column_stack([m[:, 2], m[:, 4], m[:, 5], m[:, 9], 4 * (C[:, 0] - .5), 6 * (C[:, 1] - C[:, 0]), 6 * (C[:, 2] - .7), 8 * (C[:, 3] - C[:, 2]), C[:, 4], 4 * (above - .5), 2 * disp, rel(["Banks"], mk), rel(["Steel", "Autos", "Mach", "BldMt"], ["Food", "Util", "Drugs", "Hshld"]), 6 * low])
def outcome(r, h=H, depth=DEPTH):
    """1 if within the next h sessions a close lies at least `depth` below today's; nan while the window is open"""
    s = r.cumsum().values; n = len(s); y = np.full(n, np.nan)
    for t in range(n - h): y[t] = float(s[t + 1:t + h + 1].min() - s[t] <= np.log(1 - depth))
    return y
