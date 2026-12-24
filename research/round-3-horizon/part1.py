"""Part 1: gain of the fixed Bitcoin models against the horizon (descriptive)."""

import sys
import warnings
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

import common as c
import forecast as fc

HORIZONS = [1, 2, 3, 5, 7, 10, 14, 21, 30, 45, 60]
PERIODS = {
    "2016-07 to 2022-12": ("2016-07-01", "2022-12-31"),
    "2023-01 to 2026-12": ("2023-01-01", c.LAST),
}
EXTRA = {"90-day mean", "last 365 returns"}  # rules beyond the published lists
DRAWS = 4999
JOINT_BLOCK = 120
SMALL = 0.02


# --- the seven-day forms of forecast.py with the horizon as the only change --


def swing(var, ret, h, start=120):
    """forecast.volatility without weekday terms, for any h."""
    n = len(var)
    y = np.log(fc.later_mean(var, h))
    s = pd.Series(var)
    loss = np.minimum(ret, 0)
    x = np.column_stack(
        [
            np.log(var),
            np.log(s.rolling(7).mean()),
            np.log(s.rolling(30).mean()),
            loss,
            pd.Series(loss).rolling(7).sum(),
        ]
    )
    out = {
        "last day": var.copy(),
        "7-day mean": np.array([var[max(0, t - 6) : t + 1].mean() for t in range(n)]),
        "30-day mean": np.array([var[max(0, t - 29) : t + 1].mean() for t in range(n)]),
        "90-day mean": np.array([var[max(0, t - 89) : t + 1].mean() for t in range(n)]),
        "all days": np.array([var[: t + 1].mean() for t in range(n)]),
        "model": np.full(n, np.nan),
    }
    for t in range(max(start, 100 + h), n):
        past = np.arange(fc.FIRST_WINDOW, t - h + 1)
        b = fc.least_squares(x[past], y[past])
        error = y[past] - b[0] - x[past] @ b[1:]
        out["model"][t] = np.exp(b[0] + x[t] @ b[1:] + error.var(ddof=len(b)) / 2)
    return out


def interval(close, var, h, start):
    """forecast.price_range for an h-day return; var is the h-day swing forecast."""
    n = len(close)
    y = np.full(n, np.nan)
    y[: n - h] = close[h:] - close[:-h]
    z = y / np.sqrt(h * var)
    out = {k: np.full((n, 2), np.nan) for k in ("all days", "last 365 returns", "model")}
    for t in range(start, n):
        done = y[: t - h + 1]
        out["all days"][t] = np.quantile(done, fc.TAU)
        out["last 365 returns"][t] = np.quantile(done[-365:], fc.TAU)
        known = z[: t - h + 1]
        known = known[np.isfinite(known)]
        if len(known) > 60:
            out["model"][t] = np.quantile(known, fc.TAU) * np.sqrt(h * var[t])
    return out, y


def fall(market, h, threshold, start=500, every=7):
    """forecast.fall_risk for any window and threshold."""
    n = len(market.close)
    lowest = np.full(n, np.nan)
    windows = np.lib.stride_tricks.sliding_window_view(market.low, h)
    lowest[: n - h] = windows[1:].min(axis=1)
    fell = np.expm1(lowest - market.close) <= -threshold
    event = np.where(np.isfinite(lowest), fell, np.nan)
    finished = pd.Series(event).shift(h)
    out = {
        "past frequency": finished.expanding(200).mean().to_numpy(),
        "last 365 days": finished.rolling(365).mean().to_numpy(),
        "model": np.full(n, np.nan),
    }
    x = np.column_stack([fc.log_mean(market.var, k) for k in (7, 30, 90)])
    for t in range(start, n, every):
        past = np.arange(89, t - h + 1)
        m, s = x[past].mean(0), x[past].std(0)
        if len(np.unique(event[past])) < 2:
            continue
        fit = LogisticRegression(alpha=1.0, max_iter=300).fit(
            (x[past] - m) / s, event[past] > 0
        )
        days = np.arange(t, min(t + every, n))
        out["model"][days] = fit.predict_proba((x[days] - m) / s)[:, 1]
    return out, event


def fees_form(fees, h, start=500):
    """forecast.fee_forecasts in its seven-day form, for any h."""
    y = np.log(fc.later_mean(fees, h))
    out = {
        "last day": np.log(fees),
        "7-day mean": fc.log_mean(fees, 7),
        "30-day mean": fc.log_mean(fees, 30),
        "90-day mean": fc.log_mean(fees, 90),
    }
    x = np.column_stack([out[k] for k in ("last day", "7-day mean", "30-day mean")])
    out["model"] = np.full(len(y), np.nan)
    for t in range(start, len(y)):
        past = np.arange(fc.FIRST_WINDOW, t - h + 1)
        b = fc.least_squares(x[past], y[past])
        out["model"][t] = b[0] + x[t] @ b[1:]
    return out


# --- losses of every horizon ------------------------------------------------


def pin(actual, q):
    d = actual[:, None] - q
    return np.maximum(fc.TAU * d, (fc.TAU - 1) * d).mean(1)


def loss_tables(h):
    """Loss per day of every rule and the model, plus plain units, for one horizon."""
    warnings.filterwarnings("ignore")
    cb = c.btc_coinbase()
    bs, fees, _ = c.btc_bitstamp()
    out = {}
    f = swing(cb.var, cb.ret, h)
    actual = fc.later_mean(cb.var, h)
    root = 100 * np.sqrt(actual)
    out["swing"] = (
        cb.days,
        {k: fc.qlike(actual, v) for k, v in f.items()},
        {k: np.abs(100 * np.sqrt(v) - root) for k, v in f.items()},
    )
    q, y = interval(cb.close, f["model"], h, 250)
    out["range"] = (
        cb.days,
        {k: pin(y, v) for k, v in q.items()},
        {f"inside, {k}": (y >= v[:, 0]) & (y <= v[:, 1]) for k, v in q.items()}
        | {f"width, {k}": 100 * (v[:, 1] - v[:, 0]) for k, v in q.items()},
    )
    for name, level in (("fall A", 0.10), ("fall B", 0.10 * np.sqrt(h / 7))):
        p, event = fall(bs, h, level)
        out[name] = (
            bs.days,
            {k: (v - event) ** 2 for k, v in p.items()},
            {"event": event, "probability": p["model"]},
        )
    f = fees_form(fees, h)
    actual = np.log(fc.later_mean(fees, h))
    out["fees"] = (
        bs.days,
        {k: (v - actual) ** 2 for k, v in f.items()},
        {k: np.abs(np.exp(v) - np.exp(actual)) for k, v in f.items()},
    )
    return h, out


def published_one_day():
    """The published one-day forms, on their own rule lists."""
    cb = c.btc_coinbase()
    bs, fees, count = c.btc_bitstamp()
    f = cb.volatility(1, range(120, len(cb.days)))
    actual = fc.later_mean(cb.var, 1)
    out = {"swing": (cb.days, {k: fc.qlike(actual, v) for k, v in f.items()})}
    q = fc.price_range(cb.close, f["model"], cb.weekday, range(250, len(cb.days)))
    y = np.r_[np.diff(cb.close), np.nan]
    out["range"] = (cb.days, {k: pin(y, v) for k, v in q.items()})
    f = fc.fee_forecasts(bs, fees, count, 1, range(500, len(bs.days)))
    actual = np.log(fc.later_mean(fees, 1))
    out["fees"] = (bs.days, {k: (v - actual) ** 2 for k, v in f.items()})
    return out


# --- gains, intervals, reading rule -----------------------------------------


def analyse(columns, block_of, joint_block, seed):
    """columns: {step: {rule: loss array}}, same rows for every step (NaN allowed)."""
    steps = list(columns)
    n = len(next(iter(columns[steps[0]].values())))
    joint = c.draws(n, joint_block, DRAWS, seed)
    rows, t_all = {}, []
    for s in steps:
        loss = columns[s]
        mean = {k: np.nanmean(v) for k, v in loss.items()}
        rules = [k for k in loss if k != "model"]
        best = min(rules, key=mean.get)
        own = c.draws(n, block_of(s), DRAWS, seed + 1)
        means = {k: np.nanmean(v[own], axis=1) for k, v in loss.items()}
        both = {k: np.nanmean(v[joint], axis=1) for k, v in loss.items()}
        gain = {k: 1 - mean["model"] / mean[k] for k in rules}
        low = {
            k: np.quantile(1 - means["model"] / means[k], [0.025, 0.975]) for k in rules
        }
        spread = {k: (1 - both["model"] / both[k]).std(ddof=1) for k in rules}
        t_all.append(np.abs(1 - both["model"] / both[best] - gain[best]) / spread[best])
        rows[s] = {
            "n": int(np.isfinite(loss["model"]).sum()),
            "best_rule": best,
            "gain": gain[best],
            "ci95": low[best],
            "gain_against": gain,
            "low_pointwise_any_rule": min(v[0] for v in low.values()),
            "se_joint": spread,
            "mean_loss": mean,
        }
    critical = float(np.quantile(np.max(t_all, axis=0), 0.95))
    for r in rows.values():
        se = r.pop("se_joint")
        b = r["best_rule"]
        r["band95"] = [r["gain"] - critical * se[b], r["gain"] + critical * se[b]]
        lowest = min(r["gain_against"][k] - critical * se[k] for k in se)
        r["state"] = (
            "shown" if lowest > 0 else "absent" if r["band95"][1] < SMALL else "open"
        )
    states = [rows[s]["state"] for s in steps]
    shown = [s for s, v in zip(steps, states, strict=True) if v == "shown"]
    end = None
    if shown:
        later = [
            s
            for s, v in zip(steps, states, strict=True)
            if v == "absent" and s > shown[-1]
        ]
        end = [shown[-1], later[0]] if later else None
    return {
        "critical_t": critical,
        "by_step": rows,
        "shown": shown,
        "end_between": end,
    }


def published_only(columns):
    out = {}
    for s, loss in columns.items():
        rules = [k for k in loss if k != "model" and k not in EXTRA]
        means = {k: loss[k].mean() for k in rules}
        best = min(means, key=means.get)
        out[s] = {"best_rule": best, "gain": 1 - loss["model"].mean() / means[best]}
    return out


def plain_units(target, plain, rows, best):
    if target in ("swing", "fees"):
        return {"rule": plain[best][rows].mean(), "model": plain["model"][rows].mean()}
    if target == "range":
        return {k: float(np.mean(v[rows])) for k, v in plain.items()}
    order = rows[np.argsort(plain["probability"][rows])]
    fifth = len(rows) // 5
    e = plain["event"]
    return {
        "frequency": e[rows].mean(),
        "frequency_low_fifth": e[order[:fifth]].mean(),
        "frequency_top_fifth": e[order[-fifth:]].mean(),
    }


def difficulty_part():
    epochs, closes = c.btc_blocks()
    table = fc.difficulty(epochs, closes, 207)
    table = table[table["actual"].notna()].copy()
    table["lead"] = np.ceil((fc.EPOCH - table["blocks"]) / 144).clip(1, 14).astype(int)
    ends = {k: epochs[k + 1][1] for k in epochs if k + 1 in epochs}
    close = {d: s for d, _, s in closes}
    left = table["epoch"].map(ends) - table["day"].map(close)
    table["realized"] = np.ceil(left / 86400).clip(1, 14).astype(int)
    rules = ["no change", "known part", "pace"]
    errors = table[[*rules, "model"]].sub(table["actual"], axis=0).abs()
    errors[["epoch", "lead", "realized"]] = table[["epoch", "lead", "realized"]]
    first_2023 = min(k for k in ends if ends[k] >= fc.seconds("2023-01-01"))
    out = {}
    for name, (a, b) in zip(
        PERIODS, ((207, first_2023 - 1), (first_2023, max(ends))), strict=True
    ):
        part = errors[errors["epoch"].between(a, b)]
        keys = np.arange(a, b + 1)
        out[name] = {"epochs": [a, b]}
        for view in ("lead", "realized"):
            columns = {}
            for s in range(1, 15):
                mean = part[part[view] == s].groupby("epoch")[[*rules, "model"]].mean()
                mean = mean.reindex(keys)
                columns[s] = {k: mean[k].to_numpy() for k in mean}
            out[name][view] = analyse(columns, lambda _: 4, 4, 11)
        whole = part.groupby("epoch")[[*rules, "model"]].mean()
        out[name]["all_leads_mean_error"] = whole.mean().to_dict()
        out[name]["unit"] = "mean error in percentage points per lead: see mean_loss"
    return out


def coverage_simulation(n, runs=400):
    """True coverage of the intervals for overlapping means of a persistent series."""
    rng = np.random.default_rng(5)
    joint = c.draws(n, JOINT_BLOCK, 499, 1)
    point = {h: c.draws(n, max(28, 2 * h), 499, 2) for h in (1, 7, 30, 60)}
    hit, single = 0, dict.fromkeys(point, 0)
    phi, size = 0.95, n + 61
    for _ in range(runs):
        e = rng.normal(size=size + 300) * np.sqrt(1 - phi**2)
        u = np.empty(len(e))
        u[0] = e[0]
        for i in range(1, len(e)):
            u[i] = phi * u[i - 1] + e[i]
        # skewed like a loss: lognormal, centered on its true mean
        u = np.exp(0.7 * u[300:]) - np.exp(0.245)
        total = np.r_[0, np.cumsum(u)]
        stats = []
        for h in HORIZONS:
            d = (total[h + 1 : h + 1 + n] - total[1 : n + 1]) / h
            b = d[joint].mean(1)
            stats.append((abs(d.mean()), np.abs(b - d.mean()), b.std(ddof=1)))
            if h in point:
                low, high = np.quantile(d[point[h]].mean(1), [0.025, 0.975])
                single[h] += low <= 0 <= high
        critical = np.quantile(np.max([b / s for _, b, s in stats], axis=0), 0.95)
        hit += max(m / s for m, _, s in stats) <= critical
    return {
        "days": n,
        "simultaneous_coverage": hit / runs,
        "pointwise_coverage": {h: v / runs for h, v in single.items()},
    }


def main(name):
    with ProcessPoolExecutor(6) as pool:
        tables = dict(pool.map(loss_tables, HORIZONS))
    one_day = published_one_day()
    result = {"difficulty": difficulty_part()}
    for target in ("swing", "range", "fall A", "fall B", "fees"):
        days = tables[1][target][0]
        result[target] = {}
        for period, (a, b) in PERIODS.items():
            rows = np.arange(days.index(a), days.index(b) - max(HORIZONS) + 1)
            columns = {
                h: {k: v[rows] for k, v in tables[h][target][1].items()}
                for h in HORIZONS
            }
            for h, loss in columns.items():
                if not all(np.isfinite(v).all() for v in loss.values()):
                    raise ValueError(f"missing forecasts: {target} {h}")
            r = analyse(columns, lambda h: max(28, 2 * h), JOINT_BLOCK, 7)
            r["origins"] = [days[rows[0]], days[rows[-1]], len(rows)]
            r["published_rules_only"] = published_only(columns)
            for h in HORIZONS:
                r["by_step"][h]["plain"] = plain_units(
                    target, tables[h][target][2], rows, r["by_step"][h]["best_rule"]
                )
            joint = c.draws(len(rows), JOINT_BLOCK, DRAWS, 7)
            best = {h: r["by_step"][h]["best_rule"] for h in HORIZONS}
            sample = {
                h: 1
                - columns[h]["model"][joint].mean(1)
                / columns[h][best[h]][joint].mean(1)
                for h in (7, 14, 30, 60)
            }
            r["gain_7_minus"] = {
                h: {
                    "difference": r["by_step"][7]["gain"] - r["by_step"][h]["gain"],
                    "ci95": np.quantile(sample[7] - sample[h], [0.025, 0.975]),
                }
                for h in (14, 30, 60)
            }
            if target in one_day:
                loss = {k: v[rows] for k, v in one_day[target][1].items()}
                own = analyse({1: loss}, lambda _: 28, 28, 7)["by_step"][1]
                r["published_one_day_form"] = own
            result[target][period] = r
    result["coverage_simulation"] = [coverage_simulation(n) for n in (2315, 1392)]
    c.dump(name, result)
    for target, periods in result.items():
        if target == "coverage_simulation":
            print(target, periods)
            continue
        for period, r in periods.items():
            r = r.get("lead", r)
            print(f"\n{target} {period} crit {r['critical_t']:.2f} shown {r['shown']}")
            print("  end between", r["end_between"], r.get("origins"))
            for s, v in r["by_step"].items():
                lo, hi = v["ci95"]
                print(
                    f"  {s:>3} {100 * v['gain']:6.1f}% [{100 * lo:6.1f},{100 * hi:6.1f}]"
                    f" band [{100 * v['band95'][0]:6.1f},{100 * v['band95'][1]:6.1f}]"
                    f" {v['state']:6} vs {v['best_rule']} n={v['n']}"
                )


if __name__ == "__main__":
    main(sys.argv[1])
