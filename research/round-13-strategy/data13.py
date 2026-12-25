#!/opt/homebrew/bin/python3.14
"""Round 13 (M5.1): build causal 100-year price + exogenous macro-credit dataset (1926-2026) and untouched 15-country holdout panel.

Causal rules (PLAN.md section 3, AMENDMENTS.md 1):
  - Daily rates and yields of day t enter on the next US session.
  - Monthly rates (before the daily series begin) enter 35 days after the end of the month, consumer prices after 45 days,
    company earnings after 90 days.
  - Moody's Aaa and Baa yields are the published series (FRED DAAA and DBAA daily from 1986, H.15 monthly before). No estimate.
  - Countries get the inputs on the US industries from the US session before, because their markets close earlier.
  - Inputs, outcomes and returns of the 55 series of Round 12 are taken unchanged from Round 12.
"""

from __future__ import annotations

import os
import sys

for _v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json
import re
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parents[1]
D = HERE / "data"
H, DEPTH, STEP = 63, 0.10, 5

OWN_NAMES = [
    "size of the swing",
    "return of 1 week",
    "1 month",
    "3 months",
    "1 year",
    "distance from the 1-year high",
    "distance from the 2-year high",
    "swing of 1 month against 1 year",
    "swing of 3 months against 2 years",
    "swing against its long median",
    "share of falls in the swing",
    "skew of 3 months",
    "days since the 1-year high",
]

WIDE_NAMES = [
    "market: 1 month",
    "market: 1 year",
    "market: distance from the 1-year high",
    "market: swing against its long median",
    "average correlation of industries",
    "its change",
    "share of the main direction (absorption)",
    "its change",
    "turbulence",
    "industries above their 200-day average",
    "spread between industries",
    "banks against the market",
    "cyclical against defensive industries",
    "industries at a new low",
]

MACRO_NAMES = [
    "short rate vs 10y median",
    "short rate 1y tightening",
    "short rate 3m acceleration",
    "real short rate",
    "inflation 1y surprise",
    "yield curve 10y-3m slope",
    "yield curve 1y inversion share",
    "yield curve 10y-2y slope",
    "long rate 6m shock",
    "long rate 3m volatility",
    "credit spread Baa-Aaa",
    "credit spread 6m widening",
    "credit spread Baa-10Y",
    "excess CAPE earnings yield",
]

FRESH_COUNTRY_FILES = [
    ("UK_FTSE", "country_UK_FTSE.json"),
    ("DE_DAX", "country_DE_DAX.json"),
    ("FR_CAC", "country_FR_CAC.json"),
    ("JP_NIKKEI", "country_JP_NIKKEI.json"),
    ("CA_TSX", "country_CA_TSX.json"),
    ("AU_AORD", "country_AU_AORD.json"),
    ("CH_SMI", "country_CH_SMI.json"),
    ("NL_AEX", "country_NL_AEX.json"),
    ("HK_HSI", "country_HK_HSI.json"),
    ("SG_STI", "country_SG_STI.json"),
    ("SE_OMX", "country_SE_OMX.json"),
    ("TW_TWII", "country_TW_TWII.json"),
    ("KR_KOSPI", "country_KR_KOSPI.json"),
    ("MX_IPC", "country_MX_IPC.json"),
    ("BR_BVSP", "country_BR_BVSP.json"),
]


def french(name: str, section: str | None = None) -> pd.DataFrame:
    f = next((D / f"x_{name}").glob("*"))
    t = f.read_text(errors="replace").splitlines()
    i = 0 if section is None else next(k for k, x in enumerate(t) if section in x)
    a = next(k for k in range(i, len(t)) if re.match(r"\s*\d{8}", t[k]))
    head = [x.strip() for x in t[a - 1].split(",")][1:]
    rows = []
    for x in t[a:]:
        if not re.match(r"\s*\d{8}", x):
            break
        rows.append([float(z) for z in x.replace(" ", "").split(",") if z])
    idx = pd.to_datetime([str(int(r[0])) for r in rows])
    q = pd.DataFrame([r[1:] for r in rows], idx, head)
    return q.where(q > -99) / 100.0


def parse_yahoo_close(rel: str) -> pd.Series:
    p = D / "yahoo" / rel
    raw = json.loads(p.read_text(encoding="utf-8"))
    res = raw["chart"]["result"][0]
    ts = res["timestamp"]
    adj = res["indicators"].get("adjclose", [{}])[0].get("adjclose")
    cls = res["indicators"]["quote"][0]["close"]
    vals = adj if adj is not None else cls
    dt = pd.to_datetime(ts, unit="s", utc=True).tz_convert(res["meta"]["exchangeTimezoneName"]).tz_localize(None).normalize()
    s = pd.Series(vals, index=dt, dtype="float64")
    s = s[~s.index.duplicated(keep="last")].sort_index()
    return s.where(s > 0)


def parse_h15_series(wanted: set[str]) -> dict[str, pd.Series]:
    xml_p = D / "x_fed_h15" / "H15_data.xml"
    out: dict[str, list[tuple[str, float]]] = {k: [] for k in wanted}
    cur: str | None = None
    with xml_p.open("r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if "SERIES_NAME=" in line:
                m = re.search(r'SERIES_NAME="([^"]+)"', line)
                sid = m.group(1) if m else ""
                cur = sid if sid in wanted else None
            elif cur is not None and "TIME_PERIOD=" in line and "OBS_VALUE=" in line:
                mt = re.search(r'TIME_PERIOD="([^"]+)"', line)
                mv = re.search(r'OBS_VALUE="([^"]+)"', line)
                if mt and mv:
                    try:
                        val = float(mv.group(1))
                        if np.isfinite(val):
                            out[cur].append((mt.group(1), val))
                    except ValueError:
                        pass
    res: dict[str, pd.Series] = {}
    for k, pairs in out.items():
        if not pairs:
            res[k] = pd.Series(dtype="float64")
            continue
        idx = pd.to_datetime([dt for dt, _ in pairs])
        s = pd.Series([v for _, v in pairs], index=idx, dtype="float64")
        res[k] = s[~s.index.duplicated(keep="last")].sort_index()
    return res


def parse_fred(name: str) -> pd.Series:
    q = pd.read_csv(D / "fred" / f"{name}.csv", index_col=0, parse_dates=True).iloc[:, 0]
    return pd.to_numeric(q, errors="coerce").dropna().sort_index()


def own(r: pd.Series) -> np.ndarray:
    s = r.cumsum()
    v = lambda k, m=None: r.rolling(k, min_periods=m or k // 2).std() + 1e-9
    y = v(252, 126)
    hi = s.rolling(252, min_periods=126).max()
    hi2 = s.rolling(504, min_periods=252).max()
    u = lambda k: (s - s.shift(k)) / (y * (k**0.5))
    e = r.pow(2).ewm(halflife=21, min_periods=42).mean() ** 0.5
    neg = r.clip(upper=0).pow(2).rolling(63, min_periods=42).sum() / (
        r.pow(2).rolling(63, min_periods=42).sum() + 1e-12
    )
    since = (
        s.rolling(252, min_periods=126).apply(lambda a: len(a) - 1 - a.argmax(), raw=True) / 252.0
    )
    return np.column_stack(
        [
            np.log(e * (252**0.5)) + 1.6,
            u(5),
            u(21),
            u(63),
            u(252),
            (s - hi) / (y * (252**0.5)),
            (s - hi2) / (y * (504**0.5)),
            np.log(v(21) / y),
            np.log(v(63) / v(504, 252)),
            np.log(e / e.expanding(504).median()),
            4 * (neg - 0.5),
            r.rolling(63, min_periods=42).skew(),
            since,
        ]
    )


def wide(ind: pd.DataFrame, mk: pd.Series) -> np.ndarray:
    I = ind.dropna(axis=1, how="all")
    R = I.fillna(0).values
    ok = I.notna().values
    T, _ = R.shape
    s = I.fillna(0).cumsum()
    m = own(mk)
    z = (I / (I.rolling(252, min_periods=126).std() + 1e-9)).clip(-6, 6)
    Z = np.nan_to_num(z.values)
    C = np.full((T, 5), np.nan)
    for t in range(252, T, STEP):
        k = ok[t - 251 : t + 1].all(0)
        a = Z[t - 251 : t + 1][:, k]
        n = int(k.sum())
        for j, w in ((0, 252), (1, 63)):
            c = np.corrcoef(a[-w:].T + 1e-12 * np.random.default_rng(0).standard_normal((n, w)))
            C[t, j] = (c.sum() - n) / (n * (n - 1))
            C[t, 2 + j] = np.linalg.eigvalsh(c)[-max(1, n // 10) :].sum() / n
        cov = np.cov(a[:-21].T) + 0.1 * np.eye(n)
        x = a[-21:] - a[:-21].mean(0)
        C[t, 4] = np.log(np.einsum("ij,jk,ik->i", x, np.linalg.inv(cov), x).mean() / n)
    C = pd.DataFrame(C, I.index).ffill(limit=STEP).values
    above = ((s > s.rolling(200, min_periods=100).mean()) & I.notna()).sum(1) / I.notna().sum(1)
    low = (
        ((s <= s.rolling(252, min_periods=126).min()) & I.notna())
        .sum(1)
        .rolling(21)
        .mean()
        / I.notna().sum(1)
    )
    disp = np.log(
        I.std(axis=1).rolling(21).mean() / I.std(axis=1).rolling(252, min_periods=126).mean()
    )
    rel = lambda A, B, k=63: (
        I[A].mean(axis=1).rolling(k).sum()
        - (B if isinstance(B, pd.Series) else I[B].mean(axis=1)).rolling(k).sum()
    ) / (mk.rolling(252, min_periods=126).std() * (k**0.5))
    return np.column_stack(
        [
            m[:, 2],
            m[:, 4],
            m[:, 5],
            m[:, 9],
            4 * (C[:, 0] - 0.5),
            6 * (C[:, 1] - C[:, 0]),
            6 * (C[:, 2] - 0.7),
            8 * (C[:, 3] - C[:, 2]),
            C[:, 4],
            4 * (above - 0.5),
            2 * disp,
            rel(["Banks"], mk),
            rel(["Steel", "Autos", "Mach", "BldMt"], ["Food", "Util", "Drugs", "Hshld"]),
            6 * low,
        ]
    )


def build_causal_macro(days: pd.DatetimeIndex, rf_daily_log: pd.Series, mk_log: pd.Series) -> np.ndarray:
    """Build 14 strictly causal point-in-time exogenous macro, yield-curve, credit, and valuation features."""
    wanted = {
        "RIFSGFSM03_N.B",
        "RIFSGFSM03_N.M",
        "RIFLGFCY10_N.B",
        "RIFLGFCY10_N.M",
        "RIFLGFCY02_N.B",
        "RIFLGFCY01_N.B",
        "RIFLGFCY03_N.B",
        "RIMLPAAAR_N.B",
        "RIMLPAAAR_N.M",
        "RIMLPBAAR_N.B",
        "RIMLPBAAR_N.M",
        "RIFSPPNAAD90_N.B",
        "RIFSPPFAAD90_N.B",
    }
    h15 = parse_h15_series(wanted)

    def to_cal(s: pd.Series, lag_days: int) -> pd.Series:
        if s.empty:
            return pd.Series(np.nan, index=days)
        shifted = pd.Series(s.values, index=s.index + pd.Timedelta(days=lag_days))
        shifted = shifted[~shifted.index.duplicated(keep="last")].sort_index()
        u = shifted.reindex(days.union(shifted.index)).sort_index().ffill()
        return u.reindex(days)

    # Shiller monthly data (1871-2026): CPI, Long Interest Rate, Real Price, Real Earnings
    sh = pd.read_csv(D / "shiller_sp500.csv")
    sh["Date"] = pd.to_datetime(sh["Date"]) + pd.offsets.MonthEnd(0)
    sh = sh.sort_values("Date").set_index("Date")
    sh_cpi = sh["Consumer Price Index"].astype(float).ffill()
    sh_cpi_yoy = 100.0 * np.log(sh_cpi / sh_cpi.shift(12))
    sh_rate10 = sh["Long Interest Rate"].astype(float)
    sh_real_earn_10y = sh["Real Earnings"].astype(float).ffill().rolling(120, min_periods=60).mean()
    sh_real_price = sh["Real Price"].astype(float).ffill()

    cpi_yoy = to_cal(sh_cpi_yoy, lag_days=45)
    cpi_lvl_lag45 = to_cal(sh_cpi, lag_days=45)

    # 1. Short rate (% per year): daily H.15 3M T-bill (1954-, lag 1d), monthly H.15 (1934-54, lag 35d), French RF (1926-34, lag 1d)
    r3m_d = h15["RIFSGFSM03_N.B"].reindex(days.union(h15["RIFSGFSM03_N.B"].index)).sort_index().ffill().reindex(days).shift(1)
    r3m_m = to_cal(h15["RIFSGFSM03_N.M"], lag_days=35)
    rf_ann = (np.expm1(rf_daily_log.reindex(days).ffill()) * 252.0 * 100.0).shift(1)
    short_rate = r3m_d.combine_first(r3m_m).combine_first(rf_ann).ffill()

    # 2. Long 10Y Treasury rate (% per year): daily H.15 (1962-, lag 1d), Yahoo ^TNX tail fill (lag 1d), monthly H.15 (1953-62, lag 35d), Shiller GS10 (pre-1953, lag 45d)
    tnx = parse_yahoo_close("rate_TNX.json")
    # ^TNX was scaled x10 in some early Yahoo decades if >30; normalize cleanly
    tnx = tnx.where(tnx < 30.0, tnx / 10.0)
    tnx_d = tnx.reindex(days.union(tnx.index)).sort_index().ffill().reindex(days).shift(1)
    r10_d = h15["RIFLGFCY10_N.B"].reindex(days.union(h15["RIFLGFCY10_N.B"].index)).sort_index().ffill().reindex(days).shift(1)
    r10_m = to_cal(h15["RIFLGFCY10_N.M"], lag_days=35)
    r10_sh = to_cal(sh_rate10, lag_days=45)
    long_rate = r10_d.combine_first(tnx_d).combine_first(r10_m).combine_first(r10_sh).ffill()

    # 3. 2Y Treasury yield: daily H.15 2Y (1976-, lag 1d), midpoint of 1Y & 3Y H.15 (1962-1976, lag 1d), midpoint of short & 10Y (pre-1962)
    r2_d = h15["RIFLGFCY02_N.B"].reindex(days.union(h15["RIFLGFCY02_N.B"].index)).sort_index().ffill().reindex(days).shift(1)
    r1_d = h15["RIFLGFCY01_N.B"].reindex(days.union(h15["RIFLGFCY01_N.B"].index)).sort_index().ffill().reindex(days).shift(1)
    r3_d = h15["RIFLGFCY03_N.B"].reindex(days.union(h15["RIFLGFCY03_N.B"].index)).sort_index().ffill().reindex(days).shift(1)
    r2_rate = r2_d.combine_first(0.5 * (r1_d + r3_d)).combine_first(0.5 * (short_rate + long_rate)).ffill()

    # 4. Corporate credit spreads: Moody's Baa minus Aaa, and Baa minus the 10-year Treasury yield
    def daily(s: pd.Series, limit: int | None = None) -> pd.Series:
        return s.reindex(days.union(s.index)).sort_index().ffill(limit=limit).reindex(days).shift(1)

    aaa_d, baa_d = daily(parse_fred("DAAA"), 10), daily(parse_fred("DBAA"), 10)
    aaa_m, baa_m = to_cal(h15["RIMLPAAAR_N.M"], lag_days=35), to_cal(h15["RIMLPBAAR_N.M"], lag_days=35)
    first_daily = days[(aaa_d.notna() & baa_d.notna()).values]
    monthly_only = pd.Series(days < (first_daily[0] if len(first_daily) else pd.Timestamp("2100-01-01")), index=days)
    credit_baa_aaa = (baa_d - aaa_d).combine_first((baa_m - aaa_m).where(monthly_only)).ffill()
    credit_baa_10y = (baa_d - long_rate).where(aaa_d.notna()).combine_first((baa_m - long_rate).where(monthly_only)).ffill()

    # 5. Causal Excess CAPE Earnings Yield:
    # Anchor Shiller real price at 90-day-lagged month, compound forward strictly via daily US market return / CPI change
    sh_e10_lag90 = to_cal(sh_real_earn_10y, lag_days=90)
    sh_rp_lag90 = to_cal(sh_real_price, lag_days=90)
    mk_cum = mk_log.reindex(days).fillna(0.0).cumsum().shift(1)
    mk_63d_move = (mk_cum - mk_cum.shift(63)).fillna(0.0)
    real_p_daily = sh_rp_lag90 * np.exp(mk_63d_move)
    cape_causal = (real_p_daily / sh_e10_lag90.clip(lower=1.0)).clip(4.0, 100.0)
    ey_causal = 100.0 / cape_causal
    real_10y = long_rate - cpi_yoy
    excess_ey = (ey_causal - real_10y).ffill()

    # Assemble all 14 causal macro features (scaled cleanly to O(1) without any future stats)
    f1_short_lvl = (short_rate - short_rate.rolling(2520, min_periods=252).median()) / 2.5
    f2_rate_chg_1y = (short_rate - short_rate.shift(252)) / 2.0
    f3_rate_acc_3m = ((short_rate - short_rate.shift(63)) - 0.25 * (short_rate - short_rate.shift(252))) / 1.0
    f4_real_short = (short_rate - cpi_yoy) / 2.5
    f5_infl_surp = (cpi_yoy - cpi_yoy.rolling(756, min_periods=252).mean()) / 2.5
    slope_10_3m = long_rate - short_rate
    f6_slope_10_3m = (slope_10_3m - 1.2) / 1.5
    f7_inv_streak = 2.0 * ((slope_10_3m < 0.0).astype(float).rolling(252, min_periods=63).mean() - 0.15)
    f8_slope_10_2y = ((long_rate - r2_rate) - 0.8) / 1.0
    f9_long_chg_6m = (long_rate - long_rate.shift(126)) / 1.2
    lr_vol = long_rate.diff().rolling(63, min_periods=21).std() + 1e-4
    f10_rate_vol = np.log(lr_vol / (lr_vol.rolling(2520, min_periods=252).median() + 1e-4)).clip(-3, 3)
    f11_baa_aaa = np.log(credit_baa_aaa.clip(lower=0.25) / (credit_baa_aaa.expanding(252).median().clip(lower=0.25)))
    f12_cred_wid_6m = (credit_baa_aaa - credit_baa_aaa.shift(126)) / (credit_baa_aaa.expanding(252).median().clip(lower=0.3))
    f13_baa_10y = (credit_baa_10y - credit_baa_10y.expanding(252).median()) / 1.0
    f14_excess_ey = (excess_ey - excess_ey.expanding(504).median()) / 2.0

    M_mat = np.column_stack(
        [
            f1_short_lvl.values,
            f2_rate_chg_1y.values,
            f3_rate_acc_3m.values,
            f4_real_short.values,
            f5_infl_surp.values,
            f6_slope_10_3m.values,
            f7_inv_streak.values,
            f8_slope_10_2y.values,
            f9_long_chg_6m.values,
            f10_rate_vol.values,
            f11_baa_aaa.values,
            f12_cred_wid_6m.values,
            f13_baa_10y.values,
            f14_excess_ey.values,
        ]
    )
    return np.clip(M_mat, -6.0, 6.0)


def outcome(r: pd.Series, h: int = H, depth: float = DEPTH) -> np.ndarray:
    """1 if within the next h sessions a close lies at least `depth` below the close of today; nan while the window is open"""
    s = r.cumsum().values
    n = len(s)
    y = np.full(n, np.nan)
    for t in range(n - h):
        y[t] = float(s[t + 1 : t + h + 1].min() - s[t] <= np.log(1 - depth))
    return y


RULE_START = pd.Timestamp("1995-12-31")  # plan, section 1: "history starting <= 1995"


def build_all() -> None:
    q = np.load(HERE.parent / "round12" / "shares12.npz")
    days = pd.DatetimeIndex(q["days"])
    rf = pd.Series(q["rf"], index=days)
    mk = pd.Series(q["R"][0], index=days)
    assert not mk.isna().any()
    n = len(days)
    W_ = q["X"][0, :, 13:27]
    W_before = np.vstack([np.full((1, 14), np.nan, "float32"), W_[:-1]])
    M_ = build_causal_macro(days, rf, mk)

    names, groups, X, Y, R = list(q["names"]), ["us_train"] * 50 + ["r12_region"] * 5, [], [], []
    for j in range(55):
        X.append(np.c_[q["X"][j], M_])
        Y.append(q["Y"][j])
        R.append(q["R"][j])
    # Daily returns of the five regions for the money test: a day on which only the region traded is not lost (as in test12.py)
    for j, f in enumerate(("Developed_3_Factors_Daily", "Europe_3_Factors_Daily", "Japan_3_Factors_Daily", "Asia_Pacific_ex_Japan_3_Factors_Daily", "North_America_3_Factors_Daily"), 50):
        a = french(f)
        s = np.log1p(a["Mkt-RF"] + a["RF"]).dropna().cumsum()
        R[j] = s.reindex(s.index.union(days)).ffill().reindex(days).diff().values

    def add(name: str, group: str, px: pd.Series, structure: np.ndarray) -> None:
        lp = np.log(px.dropna())
        on = lp.reindex(days.union(lp.index)).ffill().reindex(days)
        r = on.diff()
        r[days <= lp.index[0]] = np.nan
        z = r.dropna()
        at = days.get_indexer(z.index)
        assert (np.diff(at) == 1).all(), name
        x, y = np.full((n, 41), np.nan), np.full(n, np.nan)
        x[at, :13], x[:, 13:27], x[:, 27:] = own(z), structure, M_
        y[at] = outcome(z)
        x[~np.isfinite(x[:, :13]).all(1)] = np.nan
        names.append(name), groups.append(group), X.append(x), Y.append(y), R.append(r.values)

    for name, f in FRESH_COUNTRY_FILES:
        px = parse_yahoo_close(f)
        add(name, "fresh_country" if px.dropna().index[0] <= RULE_START else "late_country", px, W_before)
    raw = json.loads((D / "msci_world.json").read_text())["chart"]["result"][0]
    ms = pd.Series(raw["indicators"]["quote"][0]["close"], pd.to_datetime(raw["timestamp"], unit="s").normalize(), dtype=float).dropna()
    add("MSCI World", "msci_world", ms[~ms.index.duplicated(keep="last")], W_)

    wk = np.arange(504, n, STEP)
    X, Y, R = np.stack(X).astype("float32"), np.stack(Y).astype("float32"), np.stack(R)
    np.savez(
        HERE / "weeks13.npz", X=X[:, wk], Y=Y[:, wk], R=R, rf=rf.values, days=days.values.astype("datetime64[D]"), wk=wk,
        names=np.array(names), groups=np.array(groups), feature_names=np.array(OWN_NAMES + WIDE_NAMES + MACRO_NAMES),
    )
    np.save(HERE / "macro13.npy", M_)
    count = {g: groups.count(g) for g in dict.fromkeys(groups)}
    first = [str(days[np.isfinite(M_[:, k])][0].date()) for k in range(14)]
    print("series", len(names), count, "| days", n, days[0].date(), days[-1].date(), "| weeks", len(wk))
    print("first day of each of the 14 inputs", dict(zip(MACRO_NAMES, first)), "| gaps after the first complete day", int((~np.isfinite(M_[np.flatnonzero(np.isfinite(M_).all(1))[0]:])).sum()))
    print("late countries", [a for a, g in zip(names, groups) if g == "late_country"])


if __name__ == "__main__":
    build_all()
