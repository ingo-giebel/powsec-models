"""Raw inputs: simulated prices for development, Bitstamp files for the deciding run."""

import json
import os
import pickle
from datetime import UTC, datetime

import numpy as np
from scipy.signal import lfilter

import core

ROOT = os.path.dirname(core.HERE)
OUT = os.path.join(ROOT, "out")
SHARED = os.path.join(os.path.dirname(ROOT), "shared-data")
DAILY = os.path.join(
    os.path.dirname(os.path.dirname(ROOT)), "forecast-models", "round2", "bitstamp.json"
)
END = "2026-12-23"
LAST = "2026-12-22"
FIRST = {
    "btc": "2011-08-18T00",
    "eth": "2017-08-16T16",
    "ltc": "2017-06-16T11",
    "xrp": "2017-01-01T00",
    "bch": "2017-12-04T15",
    "xlm": "2020-05-28T08",
}


def stamp(text):
    return int(datetime.fromisoformat(text + ":00:00+00:00").timestamp())


def bars(ts, price, volume, step):
    """Bars of `step` seconds from 5-minute closes; the first open is the first close."""
    k = step // 300
    n = len(ts) // k * k
    p = price[:n].reshape(-1, k)
    before = np.r_[price[0], p[:-1, -1]]
    return {
        "ts": ts[:n:k],
        "open": before,
        "high": np.maximum(p.max(axis=1), before),
        "low": np.minimum(p.min(axis=1), before),
        "close": p[:, -1],
        "volume": volume[:n].reshape(-1, k).sum(axis=1),
    }


def simulate(planted, seed=1):
    """Six simulated coins. With `planted`, the variance has a fast hourly component
    and reacts more than linearly to large falls; a sequence model can then beat the
    regression. Without it, the daily regression is close to the best forecast."""
    rng = np.random.default_rng(seed)
    end = stamp(END + "T00")
    start = stamp(FIRST["btc"])
    days = (end - start) // 86400
    common_slow = rng.normal(0, 1, days)
    common_mid = rng.normal(0, 1, days)
    raw = {"hourly": {}}
    for name in core.COINS:
        slow = lfilter([1], [1, -0.985], 0.09 * (common_slow + rng.normal(0, 1, days)))
        mid = lfilter([1], [1, -0.75], 0.25 * (common_mid + rng.normal(0, 1, days)))
        weekday = (np.arange(days) + datetime.fromtimestamp(start, UTC).weekday()) % 7
        level = -7.6 + slow + mid - 0.45 * (weekday >= 5)
        hours = days * 24
        log_var = np.repeat(level, 24) - np.log(24)
        log_var += 0.3 * np.cos(2 * np.pi * (np.arange(hours) % 24 - 15) / 24)
        if planted:
            log_var += lfilter([1], [1, -0.9], rng.normal(0, 0.35, hours))
        sd = np.sqrt(np.exp(log_var) / 12)
        step = np.repeat(sd, 12) * rng.standard_t(5, hours * 12) / np.sqrt(5 / 3)
        if planted:
            # A fall of more than 4% in a day doubles the variance of the next two.
            daily = step.reshape(days, 288).sum(axis=1)
            shock = (daily < -0.04).astype(float)
            boost = 1 + shock[:-1]
            boost[1:] += shock[:-2]
            step.reshape(days, 288)[1:] *= np.sqrt(boost)[:, None]
        price = 100 * np.exp(np.cumsum(step))
        volume = np.exp(rng.normal(0, 0.5, len(step))) * np.repeat(sd, 12) * 1e4
        ts = start + 300 * np.arange(len(step))
        keep = ts >= stamp(FIRST[name] if name != "btc" else "2012-01-01T00")
        raw["hourly"][name] = bars(ts[keep], price[keep], volume[keep], 3600)
        if name == "btc":
            day = bars(ts, price, volume, 86400)
            names = [
                datetime.fromtimestamp(t, UTC).date().isoformat() for t in day["ts"]
            ]
            raw["btc_daily"] = {
                d: tuple(float(day[k][i]) for k in ("open", "high", "low", "close"))
                for i, d in enumerate(names)
            }
            raw["btc_5min"] = {"ts": ts[keep], "close": price[keep]}
    return raw


def load_real():
    """Bitstamp only. Daily Bitcoin candles from 2011-08-18, hourly bars of six coins
    and 5-minute Bitcoin bars."""
    with open(DAILY) as source:
        table = json.load(source)
    # The file also holds 2026-12-23, an unfinished day when it was saved.
    daily = {d: tuple(v[:4]) for d, v in table.items() if d <= LAST}
    raw = {"btc_daily": daily, "hourly": {}}
    for name in core.COINS:
        with np.load(os.path.join(SHARED, f"{name}-1h.npz")) as z:
            raw["hourly"][name] = {k: z[k] for k in z.files}
    with np.load(os.path.join(SHARED, "btc-5min.npz")) as z:
        raw["btc_5min"] = {"ts": z["ts"], "close": z["close"]}
    return raw


def corrupt(raw, after):
    """Replace every price after the given day by nonsense (for the look-ahead test)."""
    rng = np.random.default_rng(7)
    limit = stamp(after + "T00") + 86400
    out = {"btc_daily": {}, "hourly": {}}
    for d, v in raw["btc_daily"].items():
        if d > after:
            c = float(np.exp(rng.normal(5, 2)))
            v = (c, c * float(np.exp(abs(rng.normal(0, 1)))), c / 3, c * 1.1)
        out["btc_daily"][d] = v
    for name, h in raw["hourly"].items():
        new = {k: v.copy() for k, v in h.items()}
        late = h["ts"] >= limit
        c = np.exp(rng.normal(5, 2, late.sum()))
        new["open"][late], new["close"][late] = c, c * 1.1
        new["high"][late], new["low"][late] = c * 2, c / 3
        new["volume"][late] = rng.uniform(0, 1e6, late.sum())
        out["hourly"][name] = new
    five = raw["btc_5min"]
    late = five["ts"] >= limit
    close = five["close"].copy()
    close[late] = np.exp(rng.normal(5, 2, late.sum()))
    out["btc_5min"] = {"ts": five["ts"], "close": close}
    return out


def prepare_all(raw, replace_2011=False):
    """Per coin: targets, published forecasts, rules and network inputs."""
    coins = {}
    for name in core.COINS:
        h = raw["hourly"][name]
        candles, detail = core.daily_from_hourly(
            h["ts"], h["open"], h["high"], h["low"], h["close"], h["volume"]
        )
        if name == "btc":
            own = dict(raw["btc_daily"])
            if replace_2011 and "2011-11-25" in own:
                o, _, low, c = own["2011-11-25"]
                own["2011-11-25"] = (o, 2.75, low, c)
            both = [d for d in own if d in candles]
            differ = [
                d
                for d in both
                if not np.allclose(own[d], candles[d], rtol=1e-6, atol=0)
            ]
            coins[name] = core.prepare(name, own, detail, core.START)
            coins[name]["daily_file_check"] = {
                "days_in_both": len(both),
                "days_that_differ_from_hourly": len(differ),
                "examples": differ[:10],
            }
            rv = core.realized_variance(
                raw["btc_5min"]["ts"], raw["btc_5min"]["close"], 288
            )
            coins[name]["rv5"] = np.array(
                [rv.get(d, np.nan) for d in coins[name]["days"]]
            )
        else:
            coins[name] = core.prepare(name, candles, detail)
    return coins


def cached(tag, make):
    path = os.path.join(OUT, f"prep-{tag}.pkl")
    if os.path.exists(path):
        with open(path, "rb") as source:
            return pickle.load(source)
    coins = make()
    os.makedirs(OUT, exist_ok=True)
    with open(path, "wb") as sink:
        pickle.dump(coins, sink)
    return coins


def get(tag):
    """Prepared coins for a tag: sim-plain, sim-planted, real or real-no2011."""
    tag = tag.split("#")[0]  # a suffix names a variant of the run on the same data
    if tag == "sim-plain":
        return cached(tag, lambda: prepare_all(simulate(False)))
    if tag == "sim-planted":
        return cached(tag, lambda: prepare_all(simulate(True)))
    if tag == "real":
        return cached(tag, lambda: prepare_all(load_real()))
    if tag == "real-no2011":
        return cached(tag, lambda: prepare_all(load_real(), replace_2011=True))
    raise ValueError(tag)
