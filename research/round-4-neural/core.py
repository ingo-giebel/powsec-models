"""Round 4, lane N: data preparation shared by all stages.

Nothing here reads a file at import time. `prepare` takes candles that the caller
loaded (real or simulated) and returns, per coin, the targets, the forecasts of the
published models, the simple rules and the network inputs, all on one daily index.
"""

import os
import sys
from datetime import date, timedelta

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import forecast_published as fp  # noqa: E402  unchanged copy of forecast.py 1.2.0

START = fp.START  # 2015-07-20: first day of the published swing and range models
COINS = ("btc", "eth", "ltc", "xrp", "bch", "xlm")
HOUR_FLOOR = 1e-4  # floor for the absolute hourly log return before the log
N_STATIC = 12
N_SEQ = 30
STATIC_NAMES = (
    "log var", "log mean 7", "log mean 30", "log mean 90", "tomorrow Sat",
    "tomorrow Sun", "tomorrow Mon", "loss", "loss 7", "log base S1", "log base S7",
    "logit base F7",
)


def daily_from_hourly(ts, o, h, low, c, volume):
    """UTC days with all 24 hourly bars: candles and the hourly detail of each day."""
    day = ts // 86400
    first = np.flatnonzero(np.r_[True, np.diff(day) > 0])
    count = np.diff(np.r_[first, len(ts)])
    full = first[count == 24]
    index = full[:, None] + np.arange(24)
    if not (ts[index[:, 0]] % 86400 == 0).all():
        raise ValueError("A day does not start at midnight")
    lc = np.log(c)
    step = np.r_[np.nan, np.diff(lc)]  # hourly log return, close to close
    names = [
        (date(1970, 1, 1) + timedelta(days=int(d))).isoformat() for d in day[full]
    ]
    candles = {
        n: (o[i[0]], h[i].max(), low[i].min(), c[i[-1]])
        for n, i in zip(names, index, strict=True)
    }
    detail = {
        "days": names,
        "hour_ret": step[index],
        "volume": volume[index].sum(axis=1),
    }
    return candles, detail


def realized_variance(ts, c, bars_per_day):
    """Sum of squared log returns of each complete UTC day, keyed by day."""
    day = ts // 86400
    first = np.flatnonzero(np.r_[True, np.diff(day) > 0])
    count = np.diff(np.r_[first, len(ts)])
    full = first[count == bars_per_day]
    step = np.r_[np.nan, np.diff(np.log(c))]
    index = full[:, None] + np.arange(bars_per_day)
    names = [
        (date(1970, 1, 1) + timedelta(days=int(d))).isoformat() for d in day[full]
    ]
    return dict(zip(names, np.nansum(step[index] ** 2, axis=1), strict=True))


def regression_both(x, var, h, days):
    """The published swing regression: mean forecast (as published) and median."""
    n = len(var)
    y = np.log(fp.later_mean(var, h))
    mean, median = np.full(n, np.nan), np.full(n, np.nan)
    for t in days:
        past = np.arange(fp.FIRST_WINDOW, t - h + 1)
        b = fp.least_squares(x[past], y[past])
        error = y[past] - b[0] - x[past] @ b[1:]
        fit = b[0] + x[t] @ b[1:]
        mean[t] = np.exp(fit + error.var(ddof=len(b)) / 2)
        median[t] = np.exp(fit)
    return mean, median


def swing_inputs(var, ret, weekday, h):
    s = pd.Series(var)
    tomorrow = (weekday + 1) % 7
    loss = np.minimum(ret, 0)
    columns = [np.log(var), np.log(s.rolling(7).mean()), np.log(s.rolling(30).mean())]
    if h == 1:
        columns += [(tomorrow == d).astype(float) for d in (5, 6, 0)]
    columns += [loss, pd.Series(loss).rolling(7).sum()]
    return np.column_stack(columns)


def median_rules(var, weekday, h):
    """Simple rules aimed at the typical day: forecasts of the volatility itself."""
    vol = pd.Series(np.sqrt(var))
    out = {"last day": vol.to_numpy()}
    if h == 1:
        for k in (7, 30, 90, 365):
            out[f"{k}-day median"] = vol.rolling(k).median().to_numpy()
        out["all days, median"] = vol.expanding(30).median().to_numpy()
        kind = np.where(weekday == 5, 1, np.where(weekday == 6, 2, 0))
        next_kind = np.roll(kind, -1)
        next_kind[-1] = {5: 1, 6: 2}.get((weekday[-1] + 1) % 7, 0)
        factor = np.full(len(var), np.nan)
        for g in range(3):
            usual = vol.where(kind == g).expanding(10).median().ffill().to_numpy()
            factor = np.where(next_kind == g, usual / out["all days, median"], factor)
        for k in ("7-day median", "30-day median", "all days, median"):
            out[f"{k}, weekday"] = out[k] * factor
    else:
        week = np.sqrt(pd.Series(var).rolling(h).mean())
        out["last 7 days"] = week.to_numpy()
        for k in (30, 90, 365):
            out[f"{k}-day median of weeks"] = week.rolling(k).median().to_numpy()
        out["all days, median of weeks"] = week.expanding(30).median().to_numpy()
    return out


def published(short, long, offset):
    """Forecasts and rules of forecast.py 1.2.0, placed on the index of `long`.

    `short` is the market that the swing and range models see, `long` the one of the
    fall model; `offset` is the position of the first short day in the long index.
    """
    n, ns = len(long.days), len(short.days)

    def place(values):
        out = np.full((n, *np.shape(values)[1:]), np.nan)
        out[offset:] = values
        return out

    result = {}
    warm = range(120, ns)
    var, ret, wd = short.var, short.ret, short.weekday
    for h in (1, 7):
        rules = fp.volatility(var, ret, wd, h, warm)
        mean, median = regression_both(swing_inputs(var, ret, wd, h), var, h, warm)
        if not np.allclose(mean[120:], rules["model"][120:], rtol=1e-10, atol=0):
            raise ValueError("The regression differs from the published one")
        s = pd.Series(var)
        rules["90-day mean"] = s.rolling(90).mean().to_numpy()
        rules["365-day mean"] = s.rolling(365).mean().to_numpy()
        result[f"S{h}"] = {k: place(v) for k, v in rules.items()}
        medians = median_rules(var, wd, h) | {"model": np.sqrt(median)}
        result[f"M{h}"] = {k: place(v) for k, v in medians.items()}
        if h == 1:
            model = rules["model"]
    ranges = fp.price_range(short.close, model, wd, range(250, ns))
    result["Q1"] = {k: place(v) for k, v in ranges.items()}
    risk, event = fp.fall_risk(long, range(500, n), 1)
    result["F7"] = risk
    return result, event


def prepare(name, candles, detail, short_start=None):
    """Everything about one coin on the daily index of its candles."""
    long = fp.Market(candles)
    days = long.days
    n = len(days)
    offset = days.index(short_start) if short_start else 0
    short = fp.Market({d: candles[d] for d in days[offset:]}) if offset else long
    forecasts, event = published(short, long, offset)
    var, close = long.var, long.close
    target = {
        "y1": np.r_[var[1:], np.nan],
        "y7": fp.later_mean(var, 7),
        "r1": np.r_[np.diff(close), np.nan],
        "ev": event,
    }
    s = pd.Series(var)
    tomorrow = (long.weekday + 1) % 7
    loss = np.minimum(long.ret, 0)
    with np.errstate(divide="ignore", invalid="ignore"):
        p = np.clip(forecasts["F7"]["model"], 1e-4, 1 - 1e-4)
        static = np.column_stack(
            [
                np.log(var),
                np.log(s.rolling(7).mean()),
                np.log(s.rolling(30).mean()),
                np.log(s.rolling(90).mean()),
                *[(tomorrow == d).astype(float) for d in (5, 6, 0)],
                loss,
                pd.Series(loss).rolling(7).sum(),
                np.log(forecasts["S1"]["model"]),
                np.log(forecasts["S7"]["model"]),
                np.log(p / (1 - p)),
            ]
        )
    # Hourly detail, aligned to the daily index; missing before the hourly data start.
    where = {d: i for i, d in enumerate(detail["days"])}
    rows = np.array([where.get(d, -1) for d in days])
    have = rows >= 0
    hour = np.full((n, 24), np.nan)
    hour[have] = detail["hour_ret"][rows[have]]
    volume = np.full(n, np.nan)
    volume[have] = detail["volume"][rows[have]]
    usual = pd.Series(volume).rolling(30).mean().shift().to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        relative = np.log(np.clip(volume / usual, 1e-3, 1e3))
        seq = np.column_stack(
            [
                np.log(var),
                long.ret,
                np.log(np.maximum((hour**2).sum(axis=1), 1e-8)),
                np.log(np.maximum(long.high - long.low, 1e-4)),
                relative,
                np.log(np.abs(hour) + HOUR_FLOOR),
                (long.weekday >= 5).astype(float),
            ]
        )
    base = np.column_stack(
        [
            forecasts["S1"]["model"],
            forecasts["S7"]["model"],
            forecasts["Q1"]["model"],
            forecasts["F7"]["model"],
            forecasts["M1"]["model"],
            forecasts["M7"]["model"],
        ]
    )
    return {
        "name": name,
        "days": days,
        "var": var,
        "close": close,
        "weekday": long.weekday,
        "target": target,
        "forecasts": forecasts,
        "static": static,
        "seq": seq,
        "base": base,
        "level": pd.Series(np.log(var)).expanding(250).mean().to_numpy(),
        "wild": [
            {"day": days[i], "garman_klass": float(var[i])}
            for i in np.flatnonzero(var > 0.1)
        ],
    }
