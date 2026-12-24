"""Forecasts of round 3c: simple rules, present models and five adaptive candidates per target.

Every function gets full arrays but uses, for the forecast at day t, only rows that are
finished at the end of day t. leak_test() in run.py checks this by corruption.
"""

import numpy as np
import pandas as pd
import present_forecast as pf

TAU = pf.TAU
YEAR = 365
VERDICT = {
    "M": ("all days", "all days, weekday", "last 365 days", "last 365 days, weekday"),
    "R": ("all days", "all days, weekday", "last 365 days", "last 365 days, weekday"),
    "S": ("all days", "last 365 days"),
}
EXTRA = ("last 90 days", "last 730 days")
CANDIDATES = {
    "M": ("1 window", "2 fading", "3 level shift", "4 average", "5 offset"),
    "R": ("1 year", "2 two years", "3 fading", "4 average", "5 average, two years"),
    "S": ("1 window", "2 fading", "3 level shift", "4 average", "5 offset"),
}


def sigmoid(v):
    return 1 / (1 + np.exp(-np.clip(v, -35, 35)))


def logit(p):
    return np.log(p / (1 - p))


def fit_logit(x, y, ridge, weight=None, offset=None):
    """Minimise weighted log loss + sum(ridge * b**2) / 2 by Newton steps with halving."""
    n, k = x.shape
    w = np.ones(n) if weight is None else weight
    off = np.zeros(n) if offset is None else offset
    ridge = np.asarray(ridge, float)
    b = np.zeros(k)

    def objective(b):
        v = off + x @ b
        return w @ (np.logaddexp(0, v) - y * v) + ridge @ b**2 / 2

    now = objective(b)
    for _ in range(100):
        p = sigmoid(off + x @ b)
        gradient = x.T @ (w * (p - y)) + ridge * b
        hessian = (x * (w * p * (1 - p))[:, None]).T @ x + np.diag(ridge)
        step = np.linalg.solve(hessian, gradient)
        size = 1.0
        while (new := objective(b - size * step)) > now + 1e-12 and size > 1e-6:
            size /= 2
        b, now = b - size * step, new
        if np.abs(size * step).max() < 1e-9:
            break
    return b


def standard_logit(x, y, at, weight=None):
    """Present form: free constant, ridge 1 on standardized slopes. Forecasts for rows `at`."""
    m, s = x.mean(0), x.std(0)
    design = np.c_[np.ones(len(x)), (x - m) / s]
    b = fit_logit(design, y, np.r_[0, np.ones(x.shape[1])], weight)
    return sigmoid(b[0] + (at - m) / s @ b[1:])


def smoothed(events):
    return (events.sum() + 0.5) / (len(events) + 1)


def weighted_quantile(z, w):
    """Equals numpy's default quantile if all weights are equal."""
    order = np.argsort(z, kind="stable")
    z, w = z[order], w[order]
    total = np.cumsum(w)
    return np.interp(TAU, (total - w) / (total[-1] - w[-1]), z)


def probabilities(event, x, lag, weekend, start, window, half_life, first):
    """Rules, present model and candidates for an event known `lag` days after its origin.

    x has one row of inputs per day, valid from row `first`. weekend is None if the
    weekday plays no role.
    """
    n = len(event)
    rules = VERDICT["S"] if weekend is None else VERDICT["M"]
    names = (*rules, *EXTRA, "present", *CANDIDATES["M"])
    out = {k: np.full(n, np.nan) for k in names}

    def year_group(i):
        """Finished origins of the last 365 days, same weekday type as day i."""
        g = np.arange(max(0, i - lag + 1 - YEAR), i - lag + 1)
        return g if weekend is None else g[weekend[g] == weekend[i]]

    # One-year rule and distance of x from its one-year mean, for every past day.
    base = np.full(n, np.nan)
    gap = np.full_like(x, np.nan)
    for i in range(first + 100 + lag - 1, n):
        g = year_group(i)
        base[i] = logit(smoothed(event[g]))
        gap[i] = x[i] - x[g[g >= first]].mean(0)
    begin = first + 100 + lag - 1

    for t in range(start, n):
        done = np.arange(t - lag + 1)
        same = done if weekend is None else done[weekend[done] == weekend[t]]
        out["all days"][t] = event[done].mean()
        out["last 365 days"][t] = event[done[-YEAR:]].mean()
        if weekend is not None:
            out["all days, weekday"][t] = event[same].mean()
            out["last 365 days, weekday"][t] = event[year_group(t)].mean()
        out["last 90 days"][t] = event[done[-90:]].mean()
        out["last 730 days"][t] = event[done[-730:]].mean()

        past = done[first:]
        recent_x = past[-YEAR:]
        fitted = standard_logit(x[past], event[past], np.r_[x[[t]], x[recent_x]])
        present, recent = fitted[0], fitted[1:]
        out["present"][t] = present

        w = past[-window:]
        out["1 window"][t] = standard_logit(x[w], event[w], x[[t]])[0]
        fade = 0.5 ** ((t - past) / half_life)
        out["2 fading"][t] = standard_logit(x[past], event[past], x[[t]], fade)[0]
        shift = fit_logit(
            np.ones((len(recent_x), 1)), event[recent_x], [1.0], None, logit(recent)
        )
        out["3 level shift"][t] = sigmoid(logit(present) + shift[0])
        out["4 average"][t] = sigmoid((logit(present) + base[t]) / 2)
        rows = done[begin:]
        scale = gap[rows].std(0)
        b = fit_logit(
            np.c_[np.ones(len(rows)), gap[rows] / scale],
            event[rows],
            np.r_[0, np.ones(x.shape[1])],
            None,
            base[rows],
        )
        out["5 offset"][t] = sigmoid(base[t] + b[0] + gap[t] / scale @ b[1:])
    return out


def ranges(close, var, weekend, start):
    n = len(close)
    y = np.r_[np.diff(close), np.nan]
    swing = np.sqrt(var)
    z = y / swing
    first = int(np.flatnonzero(np.isfinite(swing))[0])
    names = (*VERDICT["R"], *EXTRA, "present", *CANDIDATES["R"])
    out = {k: np.full((n, 2), np.nan) for k in names}
    for t in range(start, n):
        done = np.arange(t)
        recent = done[-YEAR:]
        for name, g in {
            "all days": done,
            "all days, weekday": done[weekend[done] == weekend[t]],
            "last 365 days": recent,
            "last 365 days, weekday": recent[weekend[recent] == weekend[t]],
            "last 90 days": done[-90:],
            "last 730 days": done[-730:],
        }.items():
            out[name][t] = np.quantile(y[g], TAU)
        past = done[first:]
        out["present"][t] = np.quantile(z[past], TAU) * swing[t]
        out["1 year"][t] = np.quantile(z[past[-YEAR:]], TAU) * swing[t]
        out["2 two years"][t] = np.quantile(z[past[-730:]], TAU) * swing[t]
        fade = 0.5 ** ((t - past) / YEAR)
        out["3 fading"][t] = weighted_quantile(z[past], fade) * swing[t]
        rule = out["last 365 days, weekday"][t]
        out["4 average"][t] = (out["present"][t] + rule) / 2
        out["5 average, two years"][t] = (out["2 two years"][t] + rule) / 2
    return out


def one_day(market):
    """Forecasts and losses for M and R."""
    n = len(market.days)
    weekend = np.isin((market.weekday + 1) % 7, (5, 6))
    var = market.volatility(1, range(120, n))["model"]
    r = np.r_[np.diff(market.close), np.nan]
    event = np.where(np.isfinite(r), np.abs(np.expm1(r)) >= pf.MOVE, np.nan)
    p = probabilities(event, np.log(var)[:, None], 1, weekend, 250, 730, 365, 120)
    q = ranges(market.close, var, weekend, 250)
    pin = {}
    for k, v in q.items():
        d = r[:, None] - v
        pin[k] = np.maximum(TAU * d, (TAU - 1) * d).mean(axis=1)
    return {
        "M": {"forecast": p, "actual": event, "loss": {k: (v - event) ** 2 for k, v in p.items()}},
        "R": {"forecast": q, "actual": r, "loss": pin},
    }


def fall(market):
    """Forecasts and losses for S."""
    n, h = len(market.days), pf.WEEK
    lowest = np.full(n, np.nan)
    windows = np.lib.stride_tricks.sliding_window_view(market.low, h)
    lowest[: n - h] = windows[1:].min(axis=1)
    fell = np.expm1(lowest - market.close) <= -pf.FALL
    event = np.where(np.isfinite(lowest), fell, np.nan)
    x = np.column_stack([pf.log_mean(market.var, k) for k in (7, 30, 90)])
    p = probabilities(event, x, h, None, 500, 1461, 730, 89)
    return {
        "S": {"forecast": p, "actual": event, "loss": {k: (v - event) ** 2 for k, v in p.items()}}
    }


def frame_market(candles):
    return pf.Market(candles)


def pandas_version():
    return pd.__version__
