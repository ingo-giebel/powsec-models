"""Round 5, lane N5: raw inputs (real or simulated), corruption for the look-ahead
proof, statistical models (copied round 4 code in models.py) and per-coin arrays.

Every array at index t uses data up to the close of UTC day t only. Targets are the
only arrays that look ahead; they are named y_*.
"""
import copy
import json
import multiprocessing as mp
import os
import pickle
import sys
import warnings
from datetime import UTC, datetime

import numpy as np
import pandas as pd
from scipy.signal import lfilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
for _k in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "2")
import forecast as fc  # noqa: E402  unchanged copy of forecast.py 1.2.0
import models as m  # noqa: E402  unchanged copy of round 4 risk models

ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "out")
BASE = os.path.dirname(os.path.dirname(ROOT))
SHARED = os.path.join(BASE, "round4", "shared-data")
DAILY = os.path.join(BASE, "forecast-models", "round2", "bitstamp.json")
DVOL = os.path.join(BASE, "forecast-models", "round3-direction", "data", "btc-dvol-hourly.json")
BINANCE = os.path.join(ROOT, "data", "binance")
LAST = "2026-12-22"
OTHERS = ("eth", "ltc", "xrp", "bch", "xlm")
HEADS = ("gk1", "gk7", "rv1", "rv7")
HOR = (1, 7, 1, 7)
STAT = ("HAR-RV", "HAR up/down", "HAR jumps", "HARQ", "GARCH", "GJR", "Realized GARCH", "HAR two regimes")
GATE = ("HAR-RV", "HAR two regimes", "HAR up/down", "HAR jumps", "HARQ", "GJR", "Realized GARCH", "30-day mean", "90-day mean")
STATIC = ("log v - a", "log m7 - a", "log m90 - a", "log m365 - a", "Sat", "Sun", "Mon", "loss", "loss7",
          "log hrv - a", "log hrv7 - a", "log hrv30 - a", "a_rv - a", "log rv - a_rv", "log rv7 - a_rv", "a - a(30 days ago)")
N_SEQ = 30

sec = lambda d: int(pd.Timestamp(d, tz="UTC").timestamp())  # noqa: E731
iso = lambda s: pd.Timestamp(int(s), unit="s").strftime("%Y-%m-%d")  # noqa: E731


def later_mean(v, h):
    """Mean of the next h values; NaN when one of them is unknown."""
    return pd.Series(v).rolling(h).mean().shift(-h).to_numpy()


def rmean(x, k, least=None):
    return pd.Series(x).rolling(k, min_periods=least or k).mean().to_numpy()


# ---------------------------------------------------------------- raw inputs
def load_real():
    with open(DAILY) as f:
        table = json.load(f)
    days = [d for d in sorted(table) if d <= LAST]  # the file also holds the unfinished 2026-12-23
    raw = {"days": days, "daily": np.array([table[d][:4] for d in days], float), "hourly": {}, "pool": {}}
    load = lambda p: {k: v for k, v in np.load(p).items()}  # noqa: E731
    raw["m5"] = load(os.path.join(SHARED, "btc-5min.npz"))
    for c in ("btc", *OTHERS):
        raw["hourly"][c] = load(os.path.join(SHARED, f"{c}-1h.npz"))
    for f in sorted(os.listdir(BINANCE)):
        if f.endswith("-1h.npz"):
            raw["pool"][f[:-7]] = load(os.path.join(BINANCE, f))
    with open(DVOL) as f:
        d = np.array(json.load(f), float)
    raw["dvol"] = {"ts": (d[:, 0] / 1000).astype(np.int64), "value": d[:, 1]}
    return raw


def _bars(ts, price, volume, step):
    k = step // 300
    n = len(ts) // k * k
    p = price[:n].reshape(-1, k)
    before = np.r_[price[0], p[:-1, -1]]
    return {"ts": ts[:n:k], "open": before, "high": np.maximum(p.max(1), before), "low": np.minimum(p.min(1), before),
            "close": p[:, -1], "volume": volume[:n].reshape(-1, k).sum(1)}


def simulate(planted=True, seed=1, last=LAST):
    """Simulated world with the same structure as the real files. With `planted`, the
    variance has a fast hourly component and reacts to large falls, so that a model
    which sees hours can beat a daily regression; the level also drifts slowly."""
    rng = np.random.default_rng(seed)
    start, end = sec("2011-08-18"), sec(last) + 86400
    days = (end - start) // 86400
    common_slow, common_mid = rng.normal(0, 1, days), rng.normal(0, 1, days)
    first = {"btc": "2012-01-01", "eth": "2017-08-17", "ltc": "2017-06-17", "xrp": "2017-01-01", "bch": "2017-12-05",
             "xlm": "2020-05-29", "P1USDT": "2017-08-17", "P2USDT": "2017-11-06", "P3USDT": "2018-04-17", "P4USDT": "2018-05-28"}
    raw = {"hourly": {}, "pool": {}}
    weekday = (np.arange(days) + datetime.fromtimestamp(start, UTC).weekday()) % 7
    for name in first:
        slow = lfilter([1], [1, -0.985], 0.09 * (common_slow + rng.normal(0, 1, days)))
        mid = lfilter([1], [1, -0.75], 0.25 * (common_mid + rng.normal(0, 1, days)))
        level = -7.6 + slow + mid - 0.45 * (weekday >= 5) - 0.0002 * np.arange(days)
        hours = days * 24
        log_var = np.repeat(level, 24) - np.log(24) + 0.3 * np.cos(2 * np.pi * (np.arange(hours) % 24 - 15) / 24)
        if planted:
            log_var += lfilter([1], [1, -0.9], rng.normal(0, 0.35, hours))
        sd = np.sqrt(np.exp(log_var) / 12)
        step = np.repeat(sd, 12) * rng.standard_t(5, hours * 12) / np.sqrt(5 / 3)
        if planted:
            daily = step.reshape(days, 288).sum(1)
            shock = (daily < -0.04).astype(float)
            boost = 1 + shock[:-1]
            boost[1:] += shock[:-2]
            step.reshape(days, 288)[1:] *= np.sqrt(boost)[:, None]
        price = 100 * np.exp(np.cumsum(step))
        volume = np.exp(rng.normal(0, 0.5, len(step))) * np.repeat(sd, 12) * 1e4
        ts = start + 300 * np.arange(len(step))
        keep = ts >= sec(first[name])
        if name == "P2USDT":  # a pair that is delisted later, with a hole in its bars
            keep &= ts < sec("2022-06-13")
        hourly = _bars(ts[keep], price[keep], volume[keep], 3600)
        if name == "P2USDT":
            hole = (hourly["ts"] >= sec("2019-05-15") + 7200) & (hourly["ts"] < sec("2019-05-15") + 36000)
            hourly = {k: v[~hole] for k, v in hourly.items()}
        (raw["pool"] if name.endswith("USDT") else raw["hourly"])[name] = hourly
        if name == "btc":
            day = _bars(ts, price, volume, 86400)
            raw["days"] = [iso(t) for t in day["ts"]]
            raw["daily"] = np.column_stack([day[k] for k in ("open", "high", "low", "close")])
            five = _bars(ts[keep], price[keep], volume[keep], 300)
            raw["m5"] = {k: five[k] for k in ("ts", "open", "high", "low", "close")}
            # an implied-volatility index: next week's true level plus noise
            ahead = pd.Series(np.exp(level)).rolling(7).mean().shift(-7).ffill().to_numpy()
            dts = start + 3600 * np.arange(hours)
            value = 100 * np.sqrt(365 * np.repeat(ahead, 24)) * np.exp(rng.normal(0, 0.05, hours))
            ok = dts >= sec("2021-03-24")
            raw["dvol"] = {"ts": dts[ok], "value": value[ok]}
    return raw


def corrupt(raw, after):
    """Replace every value after the given day by nonsense, in every input file."""
    rng = np.random.default_rng(7)
    limit = sec(after) + 86400
    out = {"days": raw["days"], "hourly": {}, "pool": {}}
    daily = raw["daily"].copy()
    late = np.array([d > after for d in raw["days"]])
    c = np.exp(rng.normal(5, 2, late.sum()))
    daily[late] = np.column_stack([c, c * np.exp(np.abs(rng.normal(0, 1, late.sum()))), c / 3, c * 1.1])
    out["daily"] = daily

    def junk(b):
        new = {k: v.copy() for k, v in b.items()}
        late = b["ts"] >= limit
        c = np.exp(rng.normal(5, 2, late.sum()))
        for k, f in (("open", 1), ("close", 1.1), ("high", 2), ("low", 1 / 3)):
            if k in new:
                new[k][late] = c * f
        if "volume" in new:
            new["volume"][late] = rng.uniform(0, 1e6, late.sum())
        return new

    out["m5"] = junk(raw["m5"])
    out["hourly"] = {k: junk(v) for k, v in raw["hourly"].items()}
    out["pool"] = {k: junk(v) for k, v in raw["pool"].items()}
    late = raw["dvol"]["ts"] >= limit
    value = raw["dvol"]["value"].copy()
    value[late] = rng.uniform(5, 500, late.sum())
    out["dvol"] = {"ts": raw["dvol"]["ts"], "value": value}
    return out


# ---------------------------------------------------------------- daily arrays
def hourly_days(h):
    """Contiguous UTC calendar from the first to the last complete day of hourly bars.
    Days with fewer than 24 bars stay in the calendar as unknown (NaN)."""
    ts = h["ts"].astype(np.int64)
    day = ts // 86400
    first = np.flatnonzero(np.r_[True, np.diff(day) > 0])
    count = np.diff(np.r_[first, len(ts)])
    full = first[count == 24]
    index = full[:, None] + np.arange(24)
    d0, d1 = day[full[0]], day[full[-1]]
    n = int(d1 - d0 + 1)
    row = (day[full] - d0).astype(int)
    lc = np.log(h["close"])
    step = np.r_[np.nan, np.diff(lc)]
    step[np.r_[False, np.diff(ts) != 3600]] = np.nan  # a return across a hole is unknown
    out = {k: np.full(n, np.nan) for k in ("open", "high", "low", "close", "volume")}
    out["open"][row] = h["open"][index[:, 0]]
    out["high"][row] = h["high"][index].max(1)
    out["low"][row] = h["low"][index].min(1)
    out["close"][row] = h["close"][index[:, -1]]
    out["volume"][row] = h["volume"][index].sum(1)
    hour = np.full((n, 24), np.nan)
    hour[row] = step[index]
    days = [iso(86400 * int(d)) for d in range(int(d0), int(d1) + 1)]
    return days, out, hour


def garman_klass(o, h, low, c):
    o, h, low, c = np.log(o), np.log(h), np.log(low), np.log(c)
    return np.maximum(0.5 * (h - low) ** 2 - (2 * np.log(2) - 1) * (c - o) ** 2, 1e-7)


class HourPrices(m.Prices):
    """Round 4 price object for a coin with hourly bars: realized measures from 24 returns."""

    def __init__(self, days, ohlc, hour):
        super().__init__(days, ohlc, None)
        r, k = np.nan_to_num(hour), 24
        self.rv = np.maximum((r**2).sum(1), 1e-7)
        self.down = np.maximum((np.minimum(r, 0) ** 2).sum(1), 1e-8)
        self.up = np.maximum((np.maximum(r, 0) ** 2).sum(1), 1e-8)
        self.bv = np.pi / 2 * k / (k - 1) * (np.abs(r[:, 1:]) * np.abs(r[:, :-1])).sum(1)
        self.rq = k / 3 * (r**4).sum(1)
        self.cont = np.maximum(np.minimum(self.rv, self.bv), 0.01 * self.rv)


def _stat_job(args):
    """One group of statistical forecasts; each returns {(target, name, h): array}."""
    warnings.filterwarnings("ignore")
    kind, P, first = args
    out = {}
    views = {"gk": P}
    Q = copy.copy(P)
    Q.var = np.where(np.isfinite(P.rv), P.rv, P.var)  # realized variance as the target (rows before it exists are never used)
    views["rv"] = Q
    if kind == "har":
        for tg, V in views.items():
            for name, cols in m.har_inputs(P).items():
                for h in (1, 7):
                    out[tg, name, h] = m.har(V, h, cols)
            gkcols = [np.log(m.rmean(P.var, k)) for k in (1, 7, 30)]
            for h in (1, 7):
                out[tg, "published formula", h] = m.har(V, h, gkcols)
                for name, f in m.swing_rules(V, h).items():
                    out[tg, "rule: " + name, h] = f
                out[tg, "30-day mean", h] = m.rmean(V.var, 30)
                out[tg, "90-day mean", h] = m.rmean(V.var, 90)
    if kind == "regime":
        for tg, V in views.items():
            o, _ = m.regimes(V)
            for h in (1, 7):
                out[tg, "HAR two regimes", h] = o[h]
    if kind in ("garch", "gjr", "rgarch"):
        if kind == "rgarch":
            o, _ = m.realized_garch(P, first)
        else:
            o, _, _, _ = m.garch(P, kind == "gjr", first)
        name = {"garch": "GARCH", "gjr": "GJR", "rgarch": "Realized GARCH"}[kind]
        for tg, V in views.items():
            for h in (1, 7):
                out[tg, name, h] = m.rescale(o[h], fc.later_mean(V.var, h), h, P.s, P.nextkind if h == 1 else None)
    return out


def stat_forecasts(P, first=731, workers=5):
    jobs = [(k, P, first) for k in ("gjr", "rgarch", "garch", "regime", "har")]
    out = {}
    with mp.get_context("fork").Pool(workers) as pool:
        for y in pool.imap_unordered(_stat_job, jobs):
            out |= y
    S = {tg: {} for tg in ("gk", "rv")}
    for (tg, name, h), v in out.items():
        S[tg].setdefault(name, {})[h] = v
    for tg in S:
        S[tg]["Average of eight"] = {h: np.exp(np.mean([np.log(S[tg][k][h]) for k in STAT], 0)) for h in (1, 7)}
    return S


def online_level(f, y, h, half=60, least=30, lo=0.5, hi=2.0):
    """Forecast times the exponentially weighted mean of the earlier known ratios
    outcome / forecast. The ratio of origin j is known at j + h; nothing later enters."""
    ratio = pd.Series(y / f).shift(h)
    c = ratio.ewm(halflife=half, min_periods=least, ignore_na=True).mean().to_numpy()
    return f * np.clip(np.where(np.isfinite(c), c, 1.0), lo, hi)


def coin_arrays(name, days, o, h, low, c, volume, hour, rv=None, ten=None):
    """Network inputs and targets of one coin on its daily calendar."""
    n = len(days)
    with np.errstate(divide="ignore", invalid="ignore"):
        gk = garman_klass(o, h, low, c)
        lc = np.log(c)
        ret = np.r_[np.nan, np.diff(lc)]
        wd = pd.DatetimeIndex(days).day_of_week.to_numpy()
        hrv = np.where(np.isfinite(hour).all(1), np.maximum((hour**2).sum(1), 1e-8), np.nan)
        if rv is None:
            rv = np.maximum(hrv, 1e-7)
        least = lambda k: max(1, int(np.ceil(0.8 * k)))  # noqa: E731
        a = np.log(rmean(gk, 30, least(30)))
        a_rv = np.log(rmean(rv, 30, least(30)))
        sd = np.exp(a / 2)
        loss = np.minimum(np.nan_to_num(ret), 0)
        tomorrow = (wd + 1) % 7
        static = np.column_stack([
            np.log(gk) - a, np.log(rmean(gk, 7, least(7))) - a, np.log(rmean(gk, 90, least(90))) - a,
            np.log(rmean(gk, 365, 90)) - a, tomorrow == 5, tomorrow == 6, tomorrow == 0, loss / sd,
            pd.Series(loss).rolling(7, min_periods=5).sum().to_numpy() / sd, np.log(hrv) - a,
            np.log(rmean(hrv, 7, least(7))) - a, np.log(rmean(hrv, 30, least(30))) - a, a_rv - a, np.log(rv) - a_rv,
            np.log(rmean(rv, 7, least(7))) - a_rv, a - pd.Series(a).shift(30).to_numpy()]).astype(float)
        usual = pd.Series(volume).rolling(30, min_periods=20).mean().shift().to_numpy()
        seq = np.column_stack([np.log(gk), ret, np.log(hrv), np.log(np.maximum(np.log(h) - np.log(low), 1e-4)),
                               np.log(np.clip(volume / usual, 1e-3, 1e3)), np.log(np.abs(hour) + 1e-4), (wd >= 5).astype(float)])
    y = np.column_stack([later_mean(gk, 1), later_mean(gk, 7), later_mean(rv, 1), later_mean(rv, 7)])
    out = {"name": name, "days": days, "gk": gk, "rv": rv, "ret": ret, "wd": wd, "a": a, "a_rv": a_rv, "static": static,
           "seq": seq, "hour": hour, "y": y, "anchor": np.column_stack([a, a, a_rv, a_rv])}
    if ten is not None:
        out["ten"] = ten
    return out


def build(raw, others=True, pool=True, stats=True):
    """All coins. Bitcoin: Bitstamp daily candles, hourly detail, 5-minute realized
    measures and all statistical forecasts. Others: arrays from hourly bars."""
    coins = {}
    P = m.Prices(raw["days"], raw["daily"], raw["m5"])
    days, n = P.days, P.n
    hd, hb, hour = hourly_days(raw["hourly"]["btc"])
    where = {d: i for i, d in enumerate(hd)}
    rows = np.array([where.get(d, -1) for d in days])
    have = rows >= 0
    H = np.full((n, 24), np.nan)
    H[have] = hour[rows[have]]
    vol = np.full(n, np.nan)
    vol[have] = hb["volume"][rows[have]]
    k = len(raw["m5"]["ts"]) // 288
    r5 = np.diff(np.r_[np.log(raw["m5"]["open"][0]), np.log(raw["m5"]["close"])]).reshape(k, 288)
    ten = np.full((n, 144), np.nan)
    ten[n - k:] = r5.reshape(k, 144, 2).sum(2)
    btc = coin_arrays("btc", days, *raw["daily"].T, vol, H, rv=P.rv, ten=ten)
    if stats:
        btc["stat"] = stat_forecasts(P)
        btc["s"] = P.s
        ts, value = raw["dvol"]["ts"], raw["dvol"]["value"]
        pos = np.searchsorted(ts, np.array([sec(d) + 86400 for d in days]), side="left") - 1  # last value before the close
        dv = np.where(pos >= 0, value[np.maximum(pos, 0)], np.nan)
        stale = np.array([sec(d) + 86400 for d in days]) - ts[np.maximum(pos, 0)] > 86400
        btc["dvol_var"] = np.where(stale, np.nan, (dv / 100) ** 2 / 365)
    btc["wild"] = [(d, float(v)) for d, v in zip(days, P.var) if v > 0.1]
    coins["btc"] = btc
    extra = []
    if others:
        extra += [(c, raw["hourly"][c], True) for c in OTHERS]
    if pool:
        extra += [(c, b, False) for c, b in raw["pool"].items()]
    for c, bars, stat in extra:
        d, b, hour = hourly_days(bars)
        coins[c] = coin_arrays(c, d, b["open"], b["high"], b["low"], b["close"], b["volume"], hour)
        if stat and stats:
            ohlc = np.column_stack([b[k] for k in ("open", "high", "low", "close")])
            Pc = HourPrices(d, ohlc, hour)
            coins[c]["stat"] = stat_forecasts(Pc, first=400)
            coins[c]["s"] = Pc.s
    return coins


def cached(tag, make):
    path = os.path.join(OUT, f"prep-{tag}.pkl")
    if os.path.exists(path):
        with open(path, "rb") as f:
            return pickle.load(f)
    coins = make()
    os.makedirs(OUT, exist_ok=True)
    with open(path, "wb") as f:
        pickle.dump(coins, f)
    return coins


def get(tag):
    tag = tag.split("#")[0]
    if tag == "sim":
        return cached(tag, lambda: build(simulate(True)))
    if tag == "sim-plain":
        return cached(tag, lambda: build(simulate(False)))
    if tag == "real":
        return cached(tag, lambda: build(load_real()))
    raise ValueError(tag)


if __name__ == "__main__":
    import time
    t = time.time()
    coins = get(sys.argv[1])
    b = coins["btc"]
    print("coins", len(coins), "btc days", len(b["days"]), b["days"][0], b["days"][-1], f"{time.time() - t:.0f}s")
    print("stat models", sorted(b["stat"]["gk"]))
