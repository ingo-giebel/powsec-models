"""Forecast price swings, fall risk, fees, volume and the next difficulty change.

The models say nothing about the direction of the price. `issue` prints one sealed
forecast, `score` compares past forecasts with what happened, and `evaluate` repeats
the tests on past years. All output goes to standard output.
"""

import argparse
import hashlib
import json
import os
import time
import urllib.parse
import urllib.request
from datetime import UTC, date, datetime, timedelta
from http.client import HTTPException
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.linear_model import LogisticRegression

VERSION = "1.2.0"
START = "2015-07-20"
BITSTAMP_START = "2011-08-18"
MOVE = 0.04
FALL = 0.10
WEEK = 7
TAU = np.array([0.05, 0.95])
EPOCH = 2016
TARGET = EPOCH * 600
# Coinbase reports a low of 0.06 USD on this day; these are the Bitstamp values.
REPAIR = {"2017-04-15": (1169.53, 1192.5, 1165.0, 1173.45)}
FIRST_WINDOW = 29
YEAR = 365
# Stricter rules added after the main test; they never enter its verdict.
YEAR_RULES = ("last 365 days", "last 365 days, weekday")
DAILY_DEADLINE = timedelta(hours=2)
DEFAULT_DEADLINE_SECONDS = int(DAILY_DEADLINE.total_seconds())
# Archive size only; these windows do not limit model inputs or scoring.
TAIL_DAYS = 14
TAIL_EPOCHS = 2
# Added in version 1.2.0: name in the scores, key in the forecast file, days ahead.
ADDED = {
    "volume 1 d": ("log_volume_1", 1),
    "volume 7 d": ("log_volume_7", WEEK),
    "span 1 d": ("log_span_1", 1),
}
FIRST_FIT = 300


# --- models -----------------------------------------------------------------


def least_squares(x, y):
    return np.linalg.lstsq(np.c_[np.ones(len(x)), x], y, rcond=None)[0]


def garman_klass(o, h, low, c):
    """Daily variance from the logs of open, high, low and close."""
    return 0.5 * (h - low) ** 2 - (2 * np.log(2) - 1) * (c - o) ** 2


def later_mean(v, h):
    """Mean of the next h values, for every day."""
    total = np.r_[0, np.cumsum(v)]
    out = np.full(len(v), np.nan)
    out[: len(v) - h] = (total[h + 1 :] - total[1 : len(v) - h + 1]) / h
    return out


def volatility(var, ret, weekday, h, days):
    """Variance forecasts: simple rules and the regression model.

    The model explains the log variance by the last day, week and month, by recent
    losses and, for one day ahead, by the weekday of the target day.
    """
    n = len(var)
    y = np.log(later_mean(var, h))
    s = pd.Series(var)
    tomorrow = (weekday + 1) % 7
    kind = np.where(weekday == 5, 1, np.where(weekday == 6, 2, 0))
    loss = np.minimum(ret, 0)
    columns = [np.log(var), np.log(s.rolling(7).mean()), np.log(s.rolling(30).mean())]
    if h == 1:
        columns += [(tomorrow == d).astype(float) for d in (5, 6, 0)]
    columns += [loss, pd.Series(loss).rolling(7).sum()]
    x = np.column_stack(columns)
    names = ["last day", "7-day mean", "30-day mean", "all days"]
    out = {k: np.full(n, np.nan) for k in names}
    if h == 1:
        out |= {f"{k}, weekday": np.full(n, np.nan) for k in names[1:]}
    out["model"] = np.full(n, np.nan)
    for t in days:
        mean = var[: t + 1].mean()
        rules = dict(
            zip(
                names,
                [var[t], var[t - 6 : t + 1].mean(), var[t - 29 : t + 1].mean(), mean],
                strict=True,
            )
        )
        for k, v in rules.items():
            out[k][t] = v
        if h == 1:
            group = {5: 1, 6: 2}.get(tomorrow[t], 0)
            factor = var[: t + 1][kind[: t + 1] == group].mean() / mean
            for k in names[1:]:
                out[f"{k}, weekday"][t] = rules[k] * factor
        past = np.arange(FIRST_WINDOW, t - h + 1)
        b = least_squares(x[past], y[past])
        error = y[past] - b[0] - x[past] @ b[1:]
        out["model"][t] = np.exp(b[0] + x[t] @ b[1:] + error.var(ddof=len(b)) / 2)
    return out


def simple_groups(past, weekend, t):
    """Past days that each simple rule looks at, with and without the weekday."""
    recent = past[-YEAR:]
    return {
        "all days": past,
        "all days, weekday": past[weekend[past] == weekend[t]],
        "last 365 days": recent,
        "last 365 days, weekday": recent[weekend[recent] == weekend[t]],
    }


def price_range(close, var, weekday, days):
    """5% and 95% quantile of tomorrow's log return."""
    n = len(close)
    y = np.r_[np.diff(close), np.nan]
    weekend = np.isin((weekday + 1) % 7, (5, 6))
    z = y / np.sqrt(var)
    names = ("all days", "all days, weekday", *YEAR_RULES, "model")
    out = {k: np.full((n, 2), np.nan) for k in names}
    for t in days:
        past = np.arange(t)
        for rule, group in simple_groups(past, weekend, t).items():
            out[rule][t] = np.quantile(y[group], TAU)
        known = z[past][np.isfinite(z[past])]
        out["model"][t] = np.quantile(known, TAU) * np.sqrt(var[t])
    return out


def large_move(close, var, weekday, days):
    """Probability that tomorrow's close differs by at least 4%."""
    n = len(close)
    event = np.abs(np.expm1(np.r_[np.diff(close), np.nan])) >= MOVE
    weekend = np.isin((weekday + 1) % 7, (5, 6))
    x = np.log(var)
    names = ("all days", "all days, weekday", *YEAR_RULES, "model")
    out = {k: np.full(n, np.nan) for k in names}
    for t in days:
        past = np.arange(t)
        for rule, group in simple_groups(past, weekend, t).items():
            out[rule][t] = event[group].mean()
        known = past[np.isfinite(x[past])]
        m, s = x[known].mean(), x[known].std()
        fit = LogisticRegression(alpha=1.0).fit(
            ((x[known] - m) / s)[:, None], event[known]
        )
        out["model"][t] = fit.predict_proba([[(x[t] - m) / s]])[0, 1]
    return out, event


def log_mean(values, k):
    return np.log(pd.Series(values).rolling(k).mean().to_numpy())


def fee_forecasts(market, fees, count, h, days):
    """Log of the mean daily fees over the next h days."""
    y = np.log(later_mean(fees, h))
    last, week, month = np.log(fees), log_mean(fees, 7), log_mean(fees, 30)
    out = {"last day": last, "7-day mean": week, "30-day mean": month}
    columns = [last, week, month]
    if h == 1:
        out["same weekday"] = pd.Series(last).shift(6).to_numpy()
        tomorrow = (market.weekday + 1) % 7
        columns += [(tomorrow == d).astype(float) for d in range(6)]
        columns += [np.log(count), log_mean(market.var, 7)]
    x = np.column_stack(columns)
    out["model"] = np.full(len(y), np.nan)
    for t in days:
        past = np.arange(FIRST_WINDOW, t - h + 1)
        b = least_squares(x[past], y[past])
        out["model"][t] = b[0] + x[t] @ b[1:]
    return out


def regression(x, y, h, fits, every):
    """Least squares on all days whose outcome is known, refitted on the given days."""
    out = np.full(len(y), np.nan)
    usable = np.isfinite(x).all(axis=1) & np.isfinite(y)
    for t in fits:
        past = np.flatnonzero(usable[: max(t - h + 1, 0)])
        if len(past) >= FIRST_FIT:
            b = least_squares(x[past], y[past])
            out[t : t + every] = b[0] + x[t : t + every] @ b[1:]
    return out


def last_year(outcome, h, weekend, how):
    """Mean or median of the last 365 known outcomes, for tomorrow also by weekday."""
    known = pd.Series(outcome).shift(h)
    out = {"": getattr(known.rolling(YEAR), how)().to_numpy()}
    if h == 1:
        same = [
            getattr(known.where(kind).rolling(YEAR, min_periods=50), how)()
            for kind in (np.roll(weekend, 1), ~np.roll(weekend, 1))
        ]
        out[", weekday"] = np.where(weekend, *same)
    return out


def volume_forecasts(market, volume, h, fits, every=1):
    """Log of the mean daily volume over the next h days: outcome and forecasts."""
    y = np.log(pd.Series(volume).rolling(h).mean().shift(-h).to_numpy())
    last, week, month = np.log(volume), log_mean(volume, 7), log_mean(volume, 30)
    out = {"last day": last, "7-day mean": week, "30-day mean": month}
    columns = [last, week, month]
    tomorrow = (market.weekday + 1) % 7
    if h == 1:
        out["same weekday"] = pd.Series(last).shift(6).to_numpy()
        columns += [np.log(market.var), log_mean(market.var, 7)]
        columns += [(tomorrow == d).astype(float) for d in range(6)]
    weekend = tomorrow >= 5
    for k, v in last_year(np.exp(y), h, weekend, "mean").items():
        out[f"last 365 days, mean{k}"] = np.log(v)
    for name, how in (("median", "median"), ("mean of logs", "mean")):
        for k, v in last_year(y, h, weekend, how).items():
            out[f"last 365 days, {name}{k}"] = v
    out["model"] = regression(np.column_stack(columns), y, h, fits, every)
    return y, out


def span_forecasts(market, span, fits, every=1):
    """Log of the span between tomorrow's high and low: outcome and forecasts."""
    s, next_span = pd.Series(span), np.r_[span[1:], np.nan]
    y = np.log(next_span)
    tomorrow = (market.weekday + 1) % 7
    month, always = s.rolling(30).median(), s.expanding(200).median()
    factor = np.full(len(span), np.nan)
    for kind in ((0, 1, 2, 3, 4), (5,), (6,)):
        usual = s.where(np.isin(market.weekday, kind)).expanding(60).median().ffill()
        factor = np.where(np.isin(tomorrow, kind), usual / always, factor)
    rules = {
        "last day": s,
        "7-day mean": s.rolling(7).mean(),
        "7-day median": s.rolling(7).median(),
        "30-day mean": s.rolling(30).mean(),
        "30-day median": month,
        "all days, median": always,
        "30-day median, weekday": month * factor,
    }
    for k, v in last_year(next_span, 1, tomorrow >= 5, "median").items():
        rules[f"last 365 days, median{k}"] = v
    out = {k: np.log(np.asarray(v)) for k, v in rules.items()}
    loss = np.minimum(market.ret, 0)
    columns = [out[k] for k in ("last day", "7-day mean", "30-day mean")]
    columns += [(tomorrow == d).astype(float) for d in (5, 6, 0)]
    columns += [loss, pd.Series(loss).rolling(7).sum()]
    out["model"] = regression(np.column_stack(columns), y, 1, fits, every)
    return y, out


def error_range(model, y, h, days):
    """90% range: the forecast plus the usual errors of all earlier forecasts."""
    out = np.full((len(y), 2), np.nan)
    error = y - model
    for t in days:
        known = error[: max(t - h + 1, 0)]
        known = known[np.isfinite(known)]
        if len(known):
            out[t] = model[t] + np.quantile(known, TAU)
    return out


def fall_risk(market, fits, every):
    """Probability that a low of the next seven days is at least 10% below today."""
    n = len(market.close)
    lowest = np.full(n, np.nan)
    windows = np.lib.stride_tricks.sliding_window_view(market.low, WEEK)
    lowest[: n - WEEK] = windows[1:].min(axis=1)
    fell = np.expm1(lowest - market.close) <= -FALL
    event = np.where(np.isfinite(lowest), fell, np.nan)
    finished = pd.Series(event).shift(WEEK)
    out = {
        "past frequency": finished.expanding(200).mean().to_numpy(),
        "last 365 days": finished.rolling(365).mean().to_numpy(),
        "model": np.full(n, np.nan),
    }
    x = np.column_stack([log_mean(market.var, k) for k in (7, 30, 90)])
    for t in fits:
        past = np.arange(89, t - WEEK + 1)
        m, s = x[past].mean(0), x[past].std(0)
        fit = LogisticRegression(alpha=1.0, max_iter=300).fit(
            (x[past] - m) / s, event[past] > 0
        )
        days = np.arange(t, min(t + every, n))
        out["model"][days] = fit.predict_proba((x[days] - m) / s)[:, 1]
    return out, event


def change(seconds):
    """Difficulty change in percent if the epoch takes this long."""
    return 100 * (TARGET / seconds - 1)


def difficulty(epochs, closes, first):
    """Forecasts of the next change at every daily close.

    epochs maps an index to (first height, start in seconds, change at its end or
    None); closes lists (day, height, seconds). The mean block interval of an epoch
    has a gamma prior. Past epochs give its strength in blocks and its center, which
    depends on how the pace shifted within the previous epoch.
    """
    done = {k: 1 / (1 + v[2]) for k, v in epochs.items() if v[2] is not None}
    keys = sorted(epochs)
    heights = np.array([epochs[k][0] for k in keys])
    seen = {k: [] for k in keys}
    for day, height, seconds in closes:
        j = np.searchsorted(heights, height, "right") - 1
        if j >= 0:
            k = keys[j]
            seen[k].append((day, height - epochs[k][0] + 1, seconds - epochs[k][1]))
    drift = {}
    for k, ratio in done.items():
        middle = [(n, s) for _, n, s in seen[k] if 1001 <= n < 1301]
        if middle:
            n, s = middle[0]
            rest = (ratio * TARGET - s) / (EPOCH - n)
            drift[k] = np.log(rest / (ratio * 600))
    rows = []
    for k in keys:
        if k < first:
            continue
        past = [j for j in done if j < k and j - 1 in drift]
        x = np.array([drift[j - 1] for j in past])
        y = np.log([done[j] for j in past])
        slope = x @ y / (x @ x) if x.any() else 0.0
        center = 600 * np.exp(slope * drift.get(k - 1, 0))
        spread = np.mean(np.expm1(y - slope * x) ** 2) - 1 / EPOCH
        strength = 1 / max(spread, 1e-4)
        for day, n, s in seen[k]:
            if not 1 <= n < EPOCH or s <= 0:
                continue
            left = EPOCH - n
            interval = (s + center * strength) / (n + strength)
            low, high = stats.f.ppf(TAU, 2 * left, 2 * (n + strength))
            rows.append(
                {
                    "epoch": k,
                    "day": day,
                    "blocks": n,
                    "actual": 100 * (1 / done[k] - 1) if k in done else np.nan,
                    "no change": 0.0,
                    "known part": change(s + left * 600),
                    "pace": change(s + left * s / n),
                    "model": change(s + left * interval),
                    "low": change(s + left * interval * high),
                    "high": change(s + left * interval * low),
                    "seconds_left": left * interval,
                }
            )
    return pd.DataFrame(rows, columns=None if rows else ["epoch", "day"])


# --- data -------------------------------------------------------------------


def fetch(url, **query):
    if query:
        url += "?" + urllib.parse.urlencode(query)
    request = urllib.request.Request(url, headers={"User-Agent": "powsec-models"})
    for wait in (5, 30, None):
        try:
            with urllib.request.urlopen(request, timeout=60) as reply:
                return json.load(reply)
        except OSError, HTTPException:
            if wait is None:
                raise
            time.sleep(wait)


def coinbase(first, last):
    out = {}
    a, end = date.fromisoformat(first), date.fromisoformat(last)
    while a <= end:
        b = min(a + timedelta(days=299), end)
        rows = fetch(
            "https://api.exchange.coinbase.com/products/BTC-USD/candles",
            granularity=86400,
            start=f"{a}T00:00:00Z",
            end=f"{b}T00:00:00Z",
        )
        for stamp, low, high, o, c, *volume in rows:
            day = datetime.fromtimestamp(stamp, UTC).date()
            if day <= end:
                out[day.isoformat()] = (o, high, low, c, *volume)
        a = b + timedelta(days=1)
        time.sleep(0.3)
    return out | {d: (*v, *out[d][4:]) for d, v in REPAIR.items() if d in out}


def volume_series(rows, days):
    """Coinbase volume in BTC; NaN where it is missing or cannot be right.

    A candle that is not complete yet shows too little. The lowest volume so far was
    11% of the mean of the 30 days before, the highest 19 times that mean.
    """
    table = {d: v[4] for d, v in rows.items() if len(v) > 4}
    values = pd.to_numeric(pd.Series(table, dtype=object), errors="coerce")
    values = values.reindex(days).astype(float)
    usual = values.rolling(30).mean().shift()
    wrong = (values <= 0) | (values < usual / 20) | (values > usual * 50)
    return values.mask(wrong).to_numpy()


def span_series(market):
    """100 times the log of high over low; NaN where the candle cannot be right.

    Bitstamp had 63 days with a single price before 2015-07-20; they count as 0.01.
    """
    span = 100 * (market.high - market.low)
    early = np.array(market.days) < START
    return np.where((span > 0) | (early & (span == 0)), np.maximum(span, 0.01), np.nan)


def bitstamp(first, last):
    out = {}
    stamp = int(datetime.fromisoformat(first + "T00:00:00+00:00").timestamp())
    end = int(datetime.fromisoformat(last + "T00:00:00+00:00").timestamp())
    while stamp <= end:
        rows = fetch(
            "https://www.bitstamp.net/api/v2/ohlc/btcusd/",
            step=86400,
            limit=1000,
            start=stamp,
        )["data"]["ohlc"]
        for r in rows:
            if int(r["timestamp"]) <= end:
                day = datetime.fromtimestamp(int(r["timestamp"]), UTC).date()
                values = [float(r[k]) for k in ("open", "high", "low", "close")]
                out[day.isoformat()] = tuple(values)
        stamp += 1000 * 86400
    return out


def daily_fees(last):
    """Total fees in BTC and number of blocks per day."""
    rows = fetch(
        "https://community-api.coinmetrics.io/v4/timeseries/asset-metrics",
        assets="btc",
        metrics="FeeTotNtv,BlkCnt",
        frequency="1d",
        start_time=BITSTAMP_START,
        end_time=last,
        page_size=10000,
    )["data"]
    out = {r["time"][:10]: (float(r["FeeTotNtv"]), int(r["BlkCnt"])) for r in rows}
    day = date.fromisoformat(max(out))
    while (day := day + timedelta(days=1)).isoformat() <= last:
        # Coin Metrics publishes some hours after midnight; add up the blocks.
        out[day.isoformat()] = fees_from_blocks(day.isoformat())
        check_blocks(out[day.isoformat()][1], day)
    return out


def check_blocks(count, day):
    """Reject a day of which the source clearly lacks blocks; 144 are normal."""
    if not 72 <= count <= 288:
        raise ValueError(f"mempool.space lists {count} blocks for {day}")


def fees_from_blocks(day):
    api = "https://mempool.space/api/v1"
    first = int(seconds(day))
    end = first + 86400
    height = fetch(f"{api}/mining/blocks/timestamp/{end - 1}")["height"]
    total, count, stamp = 0, 0, end
    while stamp >= first - 7200:
        page = fetch(f"{api}/blocks/{height}")
        if not page:
            raise ValueError(f"mempool.space lists no blocks from {height}")
        for block in page:
            height, stamp = block["height"] - 1, block["timestamp"]
            if first <= stamp < end:
                total += block["extras"]["totalFees"]
                count += 1
        time.sleep(0.2)
    return total / 1e8, count


def seconds(day):
    return datetime.fromisoformat(day + "T00:00:00+00:00").timestamp()


def blocks(last):
    """Epochs since 2013 and the block height at every daily close."""
    rows = fetch(
        "https://community-api.coinmetrics.io/v4/timeseries/asset-metrics",
        assets="btc",
        metrics="BlkCnt",
        frequency="1d",
        start_time="2013-01-01",
        end_time=last,
        page_size=10000,
    )["data"]
    names = [r["time"][:10] for r in rows]
    count = np.cumsum([int(r["BlkCnt"]) for r in rows])
    api = "https://mempool.space/api/v1/mining"
    anchor = fetch(f"{api}/blocks/timestamp/{int(seconds('2016-01-01')) - 1}")["height"]
    count += anchor - count[names.index("2015-12-31")]
    heights = dict(zip(names, map(int, count), strict=True))
    day = date.fromisoformat(names[-1])
    while (day := day + timedelta(days=1)).isoformat() <= last:
        # Coin Metrics can be a few hours late; ask for the last block of the day.
        end = int(seconds(day.isoformat())) + 86399
        height = fetch(f"{api}/blocks/timestamp/{end}")["height"]
        check_blocks(height - heights[(day - timedelta(days=1)).isoformat()], day)
        heights[day.isoformat()] = height
    closes = [(d, h, seconds(d) + 86400) for d, h in heights.items()]
    starts = {
        r[1] // EPOCH: r
        for r in fetch(f"{api}/difficulty-adjustments/all")
        if r[1] % EPOCH == 0 and seconds("2013-01-01") <= r[0] < seconds(last) + 86400
    }
    epochs = {
        k: (r[1], r[0], starts[k + 1][2] / r[2] - 1 if k + 1 in starts else None)
        for k, r in starts.items()
    }
    return epochs, closes


class Market:
    def __init__(self, candles):
        self.days = sorted(candles)
        gaps = np.diff([seconds(d) for d in self.days])
        if not (gaps == 86400).all():
            raise ValueError("Missing daily candles")
        o, h, low, self.close = np.log([candles[d][:4] for d in self.days]).T
        self.high, self.low = h, low
        self.var = np.maximum(garman_klass(o, h, low, self.close), 1e-7)
        self.ret = np.r_[0, np.diff(self.close)]
        self.weekday = np.array([date.fromisoformat(d).weekday() for d in self.days])

    def volatility(self, h, days):
        return volatility(self.var, self.ret, self.weekday, h, days)


class World:
    """Everything the forecasts need up to one day."""

    def __init__(self, last):
        self.last = last
        rows = coinbase(START, last)
        self.candles = {
            "coinbase": {d: v[:4] for d, v in rows.items()},
            "bitstamp": bitstamp(BITSTAMP_START, last),
        }
        self.epochs, self.closes = blocks(last)
        self.daily = daily_fees(last)
        series = [*self.candles.values(), self.daily]
        if any(max(s) != last for s in series) or self.closes[-1][0] != last:
            raise ValueError(f"No complete data for {last}")
        self.market = Market(self.candles["coinbase"])
        self.long = Market(self.candles["bitstamp"])
        table = [self.daily[d] for d in self.long.days]
        self.fees, self.count = np.array(table, float).T
        self.volume = volume_series(rows, self.long.days)
        self.span = span_series(self.long)

    def digest(self):
        return digest([self.candles, self.epochs, self.closes, self.daily])

    def input_tail(self):
        """Archive the latest completed days and epochs at publication precision."""
        days = self.long.days[-TAIL_DAYS:]
        tail = {
            name: {day: rows[day] for day in days}
            for name, rows in self.candles.items()
        }
        # Keep whole seconds exact when rounding the other values to six digits.
        tail["epochs"] = {}
        for k in sorted(self.epochs)[-TAIL_EPOCHS:]:
            height, start, adjustment = self.epochs[k]
            tail["epochs"][str(k)] = [height, int(start), adjustment]
        tail["closes"] = {
            day: [height, int(stamp)] for day, height, stamp in self.closes[-TAIL_DAYS:]
        }
        tail["daily"] = {day: self.daily[day] for day in days}
        tail["volume"] = {
            day: value if np.isfinite(value) else None
            for day, value in zip(days, self.volume[-TAIL_DAYS:], strict=True)
        }
        return rounded(tail)


def digest(data):
    source = json.dumps(data, sort_keys=True, default=int)
    return hashlib.sha256(source.encode()).hexdigest()


def verify_input_tail(forecast_dict) -> bool:
    """Check the archived rows offline. Earlier forecasts have no such witness."""
    tail = forecast_dict.get("input_tail")
    return isinstance(tail, dict) and digest(tail) == forecast_dict.get(
        "input_tail_sha256"
    )


# --- commands ---------------------------------------------------------------


def rounded(value):
    if isinstance(value, dict):
        return {k: rounded(v) for k, v in value.items()}
    if isinstance(value, list | tuple | np.ndarray):
        return [rounded(v) for v in value]
    return float(f"{value:.6g}") if isinstance(value, float) else value


def added_forecasts(world, name, fits, every=1):
    """Logs of one target of version 1.2.0: outcome and forecasts."""
    h = ADDED[name][1]
    if name == "span 1 d":
        return span_forecasts(world.long, world.span, fits, every)
    return volume_forecasts(world.long, world.volume, h, fits, every)


def check_input(world, name):
    """Reject a target if a day of its input is missing or cannot be right."""
    needed = {"Coinbase volume": world.volume, "Bitstamp high and low": world.span}
    if name == "span 1 d":
        del needed["Coinbase volume"]
    if name == "volume 7 d":
        del needed["Bitstamp high and low"]
    for source, values in needed.items():
        known = np.isfinite(values)
        bad = np.flatnonzero(~known[np.argmax(known) :]) + np.argmax(known)
        if len(bad):
            day = world.long.days[bad[-1]]
            raise ValueError(f"No plausible {source} on {len(bad)} day(s), last {day}")


def added_today(world):
    """Today's forecasts of volume and span, and the reason for each missing one."""
    t = len(world.long.days) - 1
    found, missing = {}, {}
    for name, (_, h) in ADDED.items():
        try:
            check_input(world, name)
            y, out = added_forecasts(world, name, range(t + 1))
            limits = error_range(out["model"], y, h, [t])[t]
            logs = {k: float(v[t]) for k, v in out.items()}
            if not np.isfinite([*limits, *logs.values()]).all():
                raise ValueError("Too few earlier days")
            found[name] = (logs, limits)
        # Whatever goes wrong here must not stop the first eight forecasts.
        except Exception as error:  # noqa: BLE001
            missing[name] = str(error) or type(error).__name__
    return found, missing


def with_added(sealed, world):
    """Put volume and span into the file, next to the first eight forecasts."""
    found, sealed["not_available"] = added_today(world)
    for name, (logs, limits) in found.items():
        key, h = ADDED[name]
        sealed["for_scoring"][key] = logs
        values = np.exp([logs["model"], *limits])
        label, unit = "coinbase_volume", "btc" if h == 1 else "btc_per_day"
        if name == "span 1 d":
            # From 100 times the log to the usual percentage above the low.
            label, unit = "high_low_span", "percent"
            values = 100 * np.expm1(values / 100)
        middle, *limits = values.tolist()
        block = sealed["next_day" if h == 1 else "next_7_days"]
        block |= {f"{label}_{unit}": middle, f"{label}_range_90_{unit}": limits}
    sealed["volume_sha256"] = digest(world.volume.tolist())
    return sealed


def daily_times(issued_utc, data_through):
    issued = datetime.fromisoformat(issued_utc)
    close = datetime.fromtimestamp(seconds(data_through) + 86400, UTC)
    return issued, close


def require_window(issued_utc, data_through, deadline_seconds):
    issued, close = daily_times(issued_utc, data_through)
    if not 0 <= (issued - close).total_seconds() <= deadline_seconds:
        raise SystemExit(
            f"Outside UTC scoring window: issued_utc={issued_utc} "
            f"data_through={data_through} close={close.isoformat()} "
            f"deadline_seconds={deadline_seconds}"
        )


def issue(
    *, require_scoring_window=False, scoring_deadline_seconds=DEFAULT_DEADLINE_SECONDS
):
    now = datetime.now(UTC)
    last = (now.date() - timedelta(days=1)).isoformat()
    if require_scoring_window:
        require_window(
            now.isoformat(timespec="seconds"), last, scoring_deadline_seconds
        )
    world = World(last)
    m, epochs, closes = world.market, world.epochs, world.closes
    t = len(m.days) - 1
    warm = range(120, t + 1)
    day, week = m.volatility(1, warm), m.volatility(7, [t])
    ranges = price_range(m.close, day["model"], m.weekday, [t])
    moves, _ = large_move(m.close, day["model"], m.weekday, [t])
    price = float(np.exp(m.close[t]))
    # On the day of an adjustment no block of the new epoch may be known yet.
    table = difficulty(epochs, closes, max(epochs))
    table = table[table["day"] == last]
    row = table.iloc[-1] if len(table) else None
    end = len(world.long.days) - 1
    fees = {
        h: fee_forecasts(world.long, world.fees, world.count, h, [end])
        for h in (1, WEEK)
    }
    risk, _ = fall_risk(world.long, [end], 1)
    input_tail = world.input_tail()
    issued = datetime.now(UTC)
    sealed = rounded(
        {
            "model_version": VERSION,
            "issued_utc": issued.isoformat(timespec="seconds"),
            "data_through": last,
            "input_sha256": world.digest(),
            "input_tail": input_tail,
            "input_tail_sha256": digest(input_tail),
            "price_usd": price,
            "next_day": {
                "date": (now.date()).isoformat(),
                "daily_volatility_percent": 100 * float(np.sqrt(day["model"][t])),
                "range_90_usd": (price * np.exp(ranges["model"][t])).tolist(),
                "probability_move_4_percent": float(moves["model"][t]),
                "fees_btc": float(np.exp(fees[1]["model"][end])),
            },
            "next_7_days": {
                "daily_volatility_percent": 100 * float(np.sqrt(week["model"][t])),
                "probability_fall_10_percent": float(risk["model"][end]),
                "fees_btc_per_day": float(np.exp(fees[WEEK]["model"][end])),
            },
            "next_difficulty": row is not None
            and {
                "epoch": int(row["epoch"]),
                "blocks_known": int(row["blocks"]),
                "change_percent": float(row["model"]),
                "range_90_percent": [float(row["low"]), float(row["high"])],
                "expected_utc": datetime.fromtimestamp(
                    closes[-1][2] + row["seconds_left"], UTC
                ).isoformat(timespec="minutes"),
            },
            "for_scoring": {
                "variance_1": {k: float(v[t]) for k, v in day.items()},
                "variance_7": {k: float(v[t]) for k, v in week.items()},
                "range_1": {k: v[t].tolist() for k, v in ranges.items()},
                "move_1": {k: float(v[t]) for k, v in moves.items()},
                "log_fees_1": {k: float(v[end]) for k, v in fees[1].items()},
                "log_fees_7": {k: float(v[end]) for k, v in fees[WEEK].items()},
                "fall_7": {k: float(v[end]) for k, v in risk.items()},
                "difficulty": row is not None
                and {
                    k: float(row[k])
                    for k in ("no change", "known part", "pace", "model")
                },
            },
        }
    )
    if require_scoring_window:
        # A download can finish after the deadline. Check the exact stored time.
        require_window(
            sealed["issued_utc"], sealed["data_through"], scoring_deadline_seconds
        )
    return rounded(with_added(sealed, world))


def qlike(actual, forecast):
    ratio = actual / forecast
    return ratio - np.log(ratio) - 1


def pinball(actual, quantiles):
    d = actual - np.asarray(quantiles)
    return float(np.mean(np.maximum(TAU * d, (TAU - 1) * d)))


def added_loss(name, forecast, actual):
    """Squared error of the log of volume; absolute error of the span in points."""
    if name == "span 1 d":
        return np.abs(np.exp(forecast) - np.exp(actual))
    return (forecast - actual) ** 2


def losses(forecast, world):
    """Losses of one sealed forecast for every target that is already known."""
    out = {}
    market, long = world.market, world.long
    f = forecast["for_scoring"]
    t = market.days.index(forecast["data_through"])
    issued, close = daily_times(forecast["issued_utc"], forecast["data_through"])
    if issued - close <= DAILY_DEADLINE:
        for h in (1, 7):
            if t + h < len(market.days):
                actual = market.var[t + 1 : t + h + 1].mean()
                out[f"volatility {h} d"] = {
                    k: float(qlike(actual, v)) for k, v in f[f"variance_{h}"].items()
                }
        if t + 1 < len(market.days):
            r = market.ret[t + 1]
            event = abs(np.expm1(r)) >= MOVE
            out["range 1 d"] = {k: pinball(r, v) for k, v in f["range_1"].items()}
            out["move 1 d"] = {k: (v - event) ** 2 for k, v in f["move_1"].items()}
        end = long.days.index(forecast["data_through"])
        if "fall_7" in f:
            for h in (1, WEEK):
                if end + h < len(long.days):
                    actual = np.log(world.fees[end + 1 : end + h + 1].mean())
                    out[f"fees {h} d"] = {
                        k: (v - actual) ** 2 for k, v in f[f"log_fees_{h}"].items()
                    }
            if end + WEEK < len(long.days):
                low = long.low[end + 1 : end + WEEK + 1].min()
                fell = np.expm1(low - long.close[end]) <= -FALL
                out["fall 7 d"] = {k: (v - fell) ** 2 for k, v in f["fall_7"].items()}
        for name, (key, _) in ADDED.items():
            # Missing in older files; the outcome is missing until all days are over.
            if key in f:
                y, _ = added_forecasts(world, name, [])
                if np.isfinite(y[end]):
                    out[name] = {
                        k: added_loss(name, v, y[end]) for k, v in f[key].items()
                    }
    if f["difficulty"]:
        epoch = forecast["next_difficulty"]["epoch"]
        known = world.epochs.get(epoch, (0, 0, None))[2]
        if known is not None and issued.timestamp() < world.epochs[epoch + 1][1]:
            out["difficulty"] = {
                k: abs(v - 100 * known) for k, v in f["difficulty"].items()
            }
    return out


def score(folder):
    files = sorted(folder.glob("*.json"))
    last = (datetime.now(UTC).date() - timedelta(days=1)).isoformat()
    world = World(last)
    table = {}
    for path in files:
        sealed = json.loads(path.read_bytes())
        for name, values in losses(sealed, world).items():
            # Each adjustment counts once, however often it was forecast.
            single = name == "difficulty"
            group = sealed["next_difficulty"]["epoch"] if single else str(path)
            table.setdefault(name, []).append({"group": group, **values})
    for name, rows in table.items():
        if len({frozenset(r) for r in rows}) > 1:
            raise ValueError(f"The rules for '{name}' changed between forecasts")
    return rounded(
        {
            "forecasts": len(files),
            "data_through": last,
            "mean_loss": {
                k: {
                    "count": len({r["group"] for r in v}),
                    **pd.DataFrame(v).groupby("group").mean().mean().to_dict(),
                }
                for k, v in table.items()
            },
        }
    )


def p_better(gain, h):
    """One-sided p-value for a positive mean gain (Newey-West, small-sample)."""
    n, u = len(gain), gain - gain.mean()
    lags = max(h - 1, 7)
    v = u @ u + 2 * sum(
        (1 - k / (lags + 1)) * (u[k:] @ u[:-k]) for k in range(1, lags + 1)
    )
    t = gain.mean() * n / np.sqrt(v) * np.sqrt((n + 1 - 2 * h + h * (h - 1) / n) / n)
    return float(stats.t.sf(t, n - 1))


def compare(loss, days, h):
    """The model against the best simple rule, tested against every rule."""
    rules = [k for k in loss if k != "model"]
    mean = {k: float(np.mean(v[days])) for k, v in loss.items()}
    best = min(rules, key=mean.get)
    return {
        "count": len(days),
        "best_simple_rule": best,
        "error_reduction_percent": 100 * (1 - mean["model"] / mean[best]),
        "p_value": max(p_better((loss[k] - loss["model"])[days], h) for k in rules),
    }


def compare_twice(loss, days, h):
    """The main test, and the same against the rules that look back one year."""
    main = {k: v for k, v in loss.items() if not k.startswith("last 365 days")}
    return compare(main, days, h) | {"with_one_year_rules": compare(loss, days, h)}


def evaluate_market(market, first, last):
    a, b = market.days.index(first), market.days.index(last)
    warm = range(120, len(market.days))
    out = {}
    for h in (1, 7):
        forecasts = market.volatility(h, warm)
        actual = later_mean(market.var, h)
        loss = {k: qlike(actual, v) for k, v in forecasts.items()}
        out[f"volatility {h} d"] = compare(loss, np.arange(a, b - h + 1), h)
        if h == 1:
            model = forecasts["model"]
    days = np.arange(a, b)
    warm = range(250, len(market.days))
    ranges = price_range(market.close, model, market.weekday, warm)
    r = np.r_[np.diff(market.close), np.nan]
    loss = {
        k: np.array([pinball(x, q) for x, q in zip(r, v, strict=True)])
        for k, v in ranges.items()
    }
    out["range 1 d"] = compare_twice(loss, days, 1)
    inside = (r >= ranges["model"][:, 0]) & (r <= ranges["model"][:, 1])
    out["range 1 d"]["coverage_percent"] = 100 * float(inside[days].mean())
    moves, event = large_move(market.close, model, market.weekday, warm)
    loss = {k: (v - event) ** 2 for k, v in moves.items()}
    out["move 1 d"] = compare_twice(loss, days, 1)
    top = days[np.argsort(-moves["model"][days])[: len(days) // 5]]
    out["move 1 d"]["frequency_top_fifth_percent"] = 100 * float(event[top].mean())
    rest = np.setdiff1d(days, top)
    out["move 1 d"]["frequency_rest_percent"] = 100 * float(event[rest].mean())
    return out


def evaluate_difficulty(epochs, closes, first, last, since):
    """Every adjustment counts once: its daily errors are averaged first."""
    table = difficulty(epochs, closes, first)
    table = table[(table["epoch"] <= last) & (table["day"] >= since)]
    rules = ["no change", "known part", "pace"]
    errors = table[[*rules, "model"]].sub(table["actual"], axis=0).abs()
    mean = errors.groupby(table["epoch"]).mean()
    best = min(rules, key=lambda k: mean[k].mean())
    tests = [
        stats.wilcoxon(mean[k] - mean["model"], alternative="greater").pvalue
        for k in rules
    ]
    inside = table["actual"].between(table["low"], table["high"])
    return {
        "count": len(mean),
        "best_simple_rule": best,
        "mean_error_points": mean.mean().to_dict(),
        "error_reduction_percent": 100 * (1 - mean["model"].mean() / mean[best].mean()),
        "p_value": float(max(tests)),
        "coverage_percent": 100 * float(inside.mean()),
    }


def evaluate_network(world, first, last):
    """Fees and fall risk; the logistic model is refitted every seven days."""
    market = world.long
    a, b = market.days.index(first), market.days.index(last)
    out = {}
    for h in (1, WEEK):
        warm = range(500, len(market.days))
        forecasts = fee_forecasts(market, world.fees, world.count, h, warm)
        actual = np.log(later_mean(world.fees, h))
        loss = {k: (v - actual) ** 2 for k, v in forecasts.items()}
        days = np.arange(a, min(b, len(market.days) - 1 - h) + 1)
        out[f"fees {h} d"] = compare(loss, days, h)
        miss = np.abs(np.expm1(forecasts["model"] - actual))[days]
        out[f"fees {h} d"]["median_miss_percent"] = 100 * float(np.median(miss))
    risk, event = fall_risk(market, range(500, len(market.days), WEEK), WEEK)
    days = np.arange(a, min(b, len(market.days) - 1 - WEEK) + 1)
    out["fall 7 d"] = compare({k: (v - event) ** 2 for k, v in risk.items()}, days, 7)
    order = days[np.argsort(risk["model"][days])]
    fifth = len(days) // 5
    out["fall 7 d"]["frequency_top_fifth_percent"] = 100 * event[order[-fifth:]].mean()
    out["fall 7 d"]["frequency_low_fifth_percent"] = 100 * event[order[:fifth]].mean()
    return out


def evaluate_added(world):
    """Volume and span from 2020 on; the models are refitted every seven days."""
    days = world.long.days
    halves = (("2020-01-01", "2022-12-31"), ("2023-01-01", days[-1]))
    out = {}
    for name, (_, h) in ADDED.items():
        y, forecasts = added_forecasts(world, name, range(0, len(days), WEEK), WEEK)
        limits = error_range(forecasts["model"], y, h, range(len(days)))
        loss = {k: added_loss(name, v, y) for k, v in forecasts.items()}
        inside = (y >= limits[:, 0]) & (y <= limits[:, 1])
        parts = [
            np.arange(days.index(first), days.index(last) - h + 1)
            for first, last in halves
        ]
        periods = [*halves, (halves[0][0], halves[1][1])]
        for period, chosen in zip(
            periods, [*parts, np.concatenate(parts)], strict=True
        ):
            result = compare_twice(loss, chosen, h)
            pair = {
                k: forecasts[k][chosen] for k in ("model", result["best_simple_rule"])
            }
            if name == "span 1 d":
                result["mean_error_points"] = {
                    k: float(loss[k][chosen].mean()) for k in pair
                }
            else:
                result["median_miss_percent"] = {
                    k: 100 * float(np.median(np.abs(np.expm1(v - y[chosen]))))
                    for k, v in pair.items()
                }
            result["coverage_percent"] = 100 * float(inside[chosen].mean())
            if h == 1:
                saturday = chosen[world.long.weekday[chosen] == 4]
                strict = compare(loss, saturday, h)
                ratio = np.exp(y - forecasts["model"])[saturday]
                result["saturdays"] = {
                    "count": len(saturday),
                    "best_simple_rule": strict["best_simple_rule"],
                    "error_reduction_percent": strict["error_reduction_percent"],
                    "median_outcome_to_forecast": float(np.median(ratio)),
                    "coverage_percent": 100 * float(inside[saturday].mean()),
                }
            out.setdefault(" to ".join(period), {})[name] = result
    return out


def evaluate():
    last, newest = "2026-12-06", "2026-12-22"
    epochs, closes = blocks(last)
    out = {"model_version": VERSION}
    periods = {
        "2016-07 to 2022-12": ("2016-07-01", "2022-12-31", 207, 380),
        "2025-01 to 2026-02": ("2025-01-01", "2026-02-17", 435, 463),
        "2026-02 to 2026-12": ("2026-02-17", last, 464, 484),
        "2023-01 to 2026-12": ("2023-01-01", newest, 381, 484),
    }
    for source in (coinbase, bitstamp):
        market = Market(source(START, newest))
        for name, (a, b, _, _) in periods.items():
            result = evaluate_market(market, a, b)
            out.setdefault(name, {})[source.__name__] = result
    for name, (since, _, first, final) in periods.items():
        # The main test starts with the first adjustment after July 1, 2016.
        since = "" if first == 207 else since
        out[name]["difficulty"] = evaluate_difficulty(
            epochs, closes, first, final, since
        )
    world = World(newest)
    for first, final in (
        ("2019-01-01", "2022-12-31"),
        ("2023-01-01", newest),
        ("2019-01-01", newest),
    ):
        out[f"{first} to {final}"] = evaluate_network(world, first, final)
    out["volume and span"] = evaluate_added(world)
    return rounded(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    issuance = commands.add_parser("issue")
    issuance.add_argument(
        "--require-scoring-window",
        action="store_true",
        help="Fail outside the daily UTC issuance window",
    )
    issuance.add_argument(
        "--scoring-deadline-seconds",
        type=int,
        default=os.getenv("POWSEC_FORECAST_DEADLINE_SECONDS", DEFAULT_DEADLINE_SECONDS),
        help=f"Publication cutoff after close (POWSEC_FORECAST_DEADLINE_SECONDS, default {DEFAULT_DEADLINE_SECONDS}); scoring rules stay fixed",
    )
    commands.add_parser("evaluate")
    commands.add_parser("score").add_argument("folder", type=Path)
    args = parser.parse_args()
    if args.command == "issue":
        if args.scoring_deadline_seconds < 0:
            issuance.error("--scoring-deadline-seconds must be nonnegative")
        result = issue(
            require_scoring_window=args.require_scoring_window,
            scoring_deadline_seconds=args.scoring_deadline_seconds,
        )
    elif args.command == "score":
        result = score(args.folder)
    else:
        result = evaluate()
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
