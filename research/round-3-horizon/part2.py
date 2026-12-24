"""Part 2: the unchanged models of forecast.py on other networks."""

import os
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from scipy import stats

import common as c
import forecast as fc
import forecast_112 as newer
from fetch import COINS

FIRST_SCORE = 347  # days from 2015-07-20 to 2016-07-01, as for Bitcoin
FIRST_SLOW = 500  # first forecast of fees and falls in evaluate_network
HORIZON = {
    "swing 1 d": 1,
    "swing 7 d": 7,
    "range 1 d": 1,
    "move 4% 1 d": 1,
    "fall 10% 7 d": 7,
    "fees 1 d": 1,
    "fees 7 d": 7,
}
OTHER = {"coinbase": "bitstamp", "bitstamp": "coinbase"}
WIDER = 0.25
POW_END = {"ETH": "2022-09-14"}
POW = ("LTC", "BCH", "ETC", "ETH")
LTC_SCALE = 4
# Amendment A1; SKIP_FLAT=0 repeats the first run.
SKIP_FLAT = os.environ.get("SKIP_FLAT", "1") == "1"


# --- data -------------------------------------------------------------------


def load(coin, source):
    path = c.ROOT / "data" / f"{coin}-{source}.json"
    return c.read(path) if path.exists() else {}


def market_of(coin, source, start, repair=True):
    """Gap-free candles; faulty and missing ones come from the references."""
    main = load(coin, source)
    if start not in main:
        start = min(d for d in main if d > start and d.endswith("-01"))
    second, third = load(coin, OTHER[source]), load(coin, "bitfinex")
    if SKIP_FLAT:
        second, third = (
            {d: v for d, v in x.items() if v[1] > v[2]} for x in (second, third)
        )
    out, log = {}, []
    for d in c.calendar(start):
        reference = second.get(d) or third.get(d)
        where = "second" if d in second else "bitfinex"
        own = main.get(d)
        if own is None:
            out[d] = tuple(reference) if reference else out[previous]  # noqa: F821
            log.append([d, "missing", None, reference, where if reference else "carry"])
        else:
            out[d] = tuple(own)
            if repair and reference:
                extra = np.log(own[1] / own[2]) - np.log(reference[1] / reference[2])
                if extra > WIDER:
                    out[d] = tuple(reference)
                    log.append([d, "wider", own, reference, where])
        previous = d  # noqa: F841
    return fc.Market(out), log


def fees_of(coin, days):
    rows = {r["time"][:10]: r for r in load(coin, "fees")}
    missing = [d for d in days if d not in rows or rows[d].get("FeeTotNtv") is None]
    if missing:
        raise ValueError(f"{coin}: {len(missing)} days without fees, {missing[:3]}")
    fees = np.array([float(rows[d]["FeeTotNtv"]) for d in days])
    count = np.array([float(rows[d]["BlkCnt"]) for d in days])
    if (fees <= 0).any() or (count <= 0).any():
        bad = [d for d, f, k in zip(days, fees, count, strict=True) if min(f, k) <= 0]
        raise ValueError(f"{coin}: {len(bad)} days with zero fees or blocks, {bad[:3]}")
    return fees, count


# --- forecasts and losses ---------------------------------------------------


def price_forecasts(m):
    n = len(m.days)
    f = {f"swing {h} d": m.volatility(h, range(120, n)) for h in (1, 7)}
    swing = f["swing 1 d"]["model"]
    days = range(250, n)
    f["range 1 d"] = fc.price_range(m.close, swing, m.weekday, days)
    f["move 4% 1 d"], _ = fc.large_move(m.close, swing, m.weekday, days)
    # Version 1.1.2 has the same models and two stricter rules (second view only).
    extra = {
        "range 1 d": newer.price_range(m.close, swing, m.weekday, days),
        "move 4% 1 d": newer.large_move(m.close, swing, m.weekday, days)[0],
    }
    for target, g in extra.items():
        if not np.array_equal(g["model"], f[target]["model"], equal_nan=True):
            raise ValueError("the two versions differ in the model")
        f[target] |= {k: g[k] for k in newer.YEAR_RULES}
    return f


def published(table):
    """Without the rules that version 1.1.1 does not have."""
    return table[[k for k in table if not (k in newer.YEAR_RULES and "all days" in table)]]


def slow_forecasts(m, fees, count):
    n = len(m.days)
    f = {}
    f["fall 10% 7 d"], _ = fc.fall_risk(m, range(FIRST_SLOW, n, 7), 7)
    if fees is not None:
        for h in (1, 7):
            f[f"fees {h} d"] = fc.fee_forecasts(
                m, fees, count, h, range(FIRST_SLOW, n)
            )
    return f


def score(m, fees, forecasts):
    """{target: (losses per rule as a table by day, plain units)}"""
    n = len(m.days)
    index = pd.Index(m.days)
    out = {}
    for target, f in forecasts.items():
        h = HORIZON[target]
        first = FIRST_SCORE if target[:4] in ("swin", "rang", "move") else FIRST_SLOW
        rows = np.arange(first, n - h)
        plain = {}
        if target.startswith("swing"):
            actual = fc.later_mean(m.var, h)
            loss = {k: fc.qlike(actual, v) for k, v in f.items()}
            root = np.sqrt(actual)
            plain = {
                k: 100 * np.abs(np.sqrt(v) - root)[rows].mean() for k, v in f.items()
            }
        elif target.startswith("range"):
            r = np.r_[np.diff(m.close), np.nan]
            loss = {
                k: np.array([fc.pinball(x, q) for x, q in zip(r, v, strict=True)])
                for k, v in f.items()
            }
            for k, v in f.items():
                inside = (r >= v[:, 0]) & (r <= v[:, 1])
                plain[f"coverage, {k}"] = 100 * inside[rows].mean()
                plain[f"width, {k}"] = 100 * (v[:, 1] - v[:, 0])[rows].mean()
        elif target.startswith("fees"):
            actual = np.log(fc.later_mean(fees, h))
            loss = {k: (v - actual) ** 2 for k, v in f.items()}
            plain = {
                f"median miss %, {k}": 100
                * float(np.median(np.abs(np.expm1(v - actual))[rows]))
                for k, v in f.items()
            }
        else:
            if target.startswith("move"):
                event = np.abs(np.expm1(np.r_[np.diff(m.close), np.nan])) >= fc.MOVE
            else:
                low = np.full(n, np.nan)
                for t in range(n - h):
                    low[t] = m.low[t + 1 : t + h + 1].min()
                event = np.expm1(low - m.close) <= -fc.FALL
            loss = {k: (v - event) ** 2 for k, v in f.items()}
            order = rows[np.argsort(f["model"][rows])]
            fifth = len(rows) // 5
            plain = {
                "frequency %": 100 * event[rows].mean(),
                "low fifth %": 100 * event[order[:fifth]].mean(),
                "top fifth %": 100 * event[order[-fifth:]].mean(),
            }
        table = pd.DataFrame(loss, index=index).iloc[rows]
        if not np.isfinite(table.to_numpy()).all():
            raise ValueError(f"missing forecasts in {target}")
        out[target] = (table, plain)
    return out


def coin_scores(job):
    warnings.filterwarnings("ignore")
    coin, source, start, repair, slow = job
    m, log = market_of(coin, source, start, repair)
    forecasts = price_forecasts(m)
    fees = count = None
    note = None
    if slow:
        try:
            fees, count = fees_of(coin, m.days)
        except ValueError as error:
            note = str(error)
        forecasts |= slow_forecasts(m, fees, count)
    span = [m.days[0], m.days[-1], len(m.days)]
    return coin, score(m, fees, forecasts), {"span": span, "log": log, "note": note}


def btc_scores():
    cb = c.btc_coinbase()
    bs, fees, count = c.btc_bitstamp()
    out = score(cb, None, price_forecasts(cb))
    return out | score(bs, fees, slow_forecasts(bs, fees, count))


def lagged_fee_losses(m, fees, count, h):
    """Fees and counts known one day later: model and rules see day t-1, not t."""
    n = len(fees)
    y = np.r_[np.log(fc.later_mean(fees, h))[1:], np.nan]  # one more day of lead
    out = {
        "last day": np.log(fees),
        "7-day mean": fc.log_mean(fees, 7),
        "30-day mean": fc.log_mean(fees, 30),
    }
    columns = list(out.values())
    if h == 1:
        out["same weekday"] = pd.Series(np.log(fees)).shift(5).to_numpy()
        target_day = (m.weekday + 2) % 7
        columns += [(target_day == d).astype(float) for d in range(6)]
        # the swing is known one day later than the fees used here
        swing = np.r_[fc.log_mean(m.var, 7)[1:], np.nan]
        columns += [np.log(count), swing]
    x = np.column_stack(columns)
    out["model"] = np.full(n, np.nan)
    for t in range(FIRST_SLOW, n - 1):
        past = np.arange(fc.FIRST_WINDOW, t - h)
        b = fc.least_squares(x[past], y[past])
        out["model"][t] = b[0] + x[t] @ b[1:]
    rows = np.arange(FIRST_SLOW, n - h - 1)
    loss = {k: ((v - y) ** 2)[rows] for k, v in out.items()}
    return pd.DataFrame(loss, index=np.array(m.days)[rows])


# --- tests ------------------------------------------------------------------


def pool(tables, how="mean"):
    """One row per day: mean (or sum) over the coins scored that day."""
    grouped = pd.concat(tables.values()).groupby(level=0)
    return (grouped.mean() if how == "mean" else grouped.sum()).sort_index()


def judge(table, h, seed=1, block=28, strict=True):
    rules = [k for k in table if k != "model"]
    mean = table.mean()
    best = mean[rules].idxmin()
    newey, boot = {}, {}
    for k in rules:
        d = (table[k] - table["model"]).to_numpy()
        newey[k] = fc.p_better(d, h)
        boot[k] = c.bootstrap_p(d, block, seed=seed) if strict else np.nan
    d = (table[best] - table["model"]).to_numpy()
    se = c.standard_error(d, h)
    out = {
        "days": len(table),
        "best_simple_rule": best,
        "gain_percent": 100 * (1 - mean["model"] / mean[best]),
        "p_newey_west": max(newey.values()),
        "smallest_gain_found_with_80_percent_power": 100
        * (stats.norm.isf(0.05 / 8) + stats.norm.isf(0.2))
        * se
        / mean[best],
    }
    if strict:
        out["p_bootstrap"] = max(boot.values())
        out["p"] = max(max(newey[k], boot[k]) for k in rules)
    return out


def independence(tables, pooled, btc, best, h):
    """How much the coins add beyond Bitcoin's own results on the same days."""
    d = pd.DataFrame({k: v[best] - v["model"] for k, v in tables.items()})
    b = (btc[best] - btc["model"]).reindex(d.index)
    corr = d.corr(min_periods=200).to_numpy()
    n = len(d.columns)
    between = float(np.nanmean(corr[np.triu_indices(n, 1)]))
    with_btc = {k: float(d[k].corr(b)) for k in d}
    y = (pooled[best] - pooled["model"]).loc[b.dropna().index]
    x = b.dropna()
    slope = float(np.cov(y, x)[0, 1] / x.var())
    rest = (y - slope * x).to_numpy()
    monthly = pd.DataFrame({"coins": y, "btc": x})
    monthly = monthly.groupby(monthly.index.str[:7]).mean()
    return {
        "mean_correlation_between_coins": between,
        "effective_number_of_coins": n / (1 + (n - 1) * max(between, 0)),
        "correlation_with_bitcoin": with_btc,
        "pooled_correlation_with_bitcoin": float(y.corr(x)),
        "pooled_correlation_with_bitcoin_monthly": float(monthly.corr().iloc[0, 1]),
        "slope_on_bitcoin": slope,
        "gain_percent_same_days_bitcoin": 100
        * (1 - btc.loc[x.index, "model"].mean() / btc.loc[x.index, best].mean()),
        "share_of_gain_not_explained": float(rest.mean() / y.mean()),
        "p_rest": fc.p_better(rest, h),
    }


def litecoin_difficulty():
    epochs, closes = c.chain(
        load("LTC", "blocks"),
        load("LTC", "anchor")["height"],
        load("LTC", "adjustments"),
        LTC_SCALE,
    )
    return difficulty_scores(epochs, closes, LTC_SCALE)


def difficulty_scores(epochs, closes, scale):
    keys = sorted(epochs)
    ends = {k: epochs[k + 1][1] / scale for k in keys if k + 1 in epochs}
    first = min(k for k in ends if ends[k] >= fc.seconds("2016-07-01"))
    last = max(ends)
    summary = fc.evaluate_difficulty(epochs, closes, first, last, "")
    table = fc.difficulty(epochs, closes, first)
    table = table[table["actual"].notna()]
    rules = ["no change", "known part", "pace"]
    errors = table[[*rules, "model"]].sub(table["actual"], axis=0).abs()
    mean = errors.groupby(table["epoch"]).mean()
    boot = max(c.bootstrap_p(mean[k] - mean["model"], 8) for k in rules)
    best = summary["best_simple_rule"]
    d = (mean[best] - mean["model"]).to_numpy()
    lead = np.ceil((fc.EPOCH - table["blocks"]) / 576).clip(1, 4).astype(int)
    by_lead = errors.groupby([table["epoch"], lead]).mean().groupby(level=1).mean()
    dates = pd.Series({k: str(pd.to_datetime(ends[k], unit="s"))[:4] for k in ends})
    years = mean.groupby(dates.reindex(mean.index)).mean()
    month = pd.Series({k: str(pd.to_datetime(ends[k], unit="s"))[:7] for k in ends})
    monthly = (mean[best] - mean["model"]).groupby(month.reindex(mean.index)).mean()
    return {
        "summary": summary
        | {
            "epochs": [first, last],
            "epochs_in_data": len(epochs),
            "missing_epochs": sorted(set(range(first, last + 1)) - set(mean.index)),
            "p_wilcoxon": summary["p_value"],
            "p_bootstrap": boot,
            "p": max(summary["p_value"], boot),
            "gain_percent": summary["error_reduction_percent"],
            "smallest_gain_found_with_80_percent_power": 100
            * (stats.norm.isf(0.05 / 8) + stats.norm.isf(0.2))
            * c.standard_error(d, 1)
            / mean[best].mean(),
        },
        "mean_error_by_days_left": by_lead.to_dict("index"),
        "gain_percent_by_year": {
            y: 100 * (1 - r["model"] / min(r[k] for k in rules))
            for y, r in years.iterrows()
        },
        "monthly": monthly,
    }


# --- report -----------------------------------------------------------------


def main(name):
    warnings.filterwarnings("ignore")
    jobs = [(k, s, a, True, True) for k, (s, a) in COINS.items()]
    raw = [(k, s, a, False, False) for k, (s, a) in COINS.items()]
    second = [
        (k, OTHER[COINS[k][0]], "0000-00-00", True, False)
        for k in ("ETH", "LTC", "BCH", "XLM")
    ]
    with ProcessPoolExecutor(8) as pool_:
        tasks = list(pool_.map(coin_scores, jobs + raw + second))
    main_, unrepaired, other = tasks[:6], tasks[6:12], tasks[12:]
    btc = btc_scores()
    result = {"data": {k: info for k, _, info in main_}, "claims": {}}
    result["data_second"] = {k: info for k, _, info in other}
    for target, h in HORIZON.items():
        full = {k: s[target][0] for k, s, _ in main_ if target in s}
        tables = {k: published(t) for k, t in full.items()}
        pooled = pool(tables)
        r = judge(pooled, h)
        best = r["best_simple_rule"]
        r["coins"] = {}
        for k, s, _ in main_:
            if target in s:
                one = judge(tables[k], h, strict=False)
                one["first_day"] = s[target][0].index[0]
                one["plain"] = s[target][1]
                r["coins"][k] = one
        own_best = np.mean([t["model"].mean() for t in tables.values()]) / np.mean(
            [min(t[k].mean() for k in t if k != "model") for t in tables.values()]
        )
        r["gain_percent_against_best_rule_of_each_coin"] = 100 * (1 - own_best)
        r["per_coin_day"] = judge(pool(tables, "sum"), h, strict=False)
        years = pooled.groupby(pooled.index.str[:4]).mean()
        rules = [k for k in pooled if k != "model"]
        r["gain_percent_by_year"] = {
            y: 100 * (1 - v["model"] / v[rules].min()) for y, v in years.iterrows()
        }
        r["independence"] = independence(tables, pooled, btc[target][0], best, h)
        if target in unrepaired[0][1]:
            r["without_repair"] = judge(
                pool({k: published(s[target][0]) for k, s, _ in unrepaired}), h, strict=False
            )
            r["second_exchange"] = judge(
                pool({k: published(s[target][0]) for k, s, _ in other}), h, strict=False
            )
        if target in ("range 1 d", "move 4% 1 d"):
            r["with_one_year_rules"] = judge(pool(full), h)
        if target.startswith("fees"):
            mined = {
                k: t[t.index <= POW_END.get(k, "9")]
                for k, t in tables.items()
                if k in POW
            }
            r["proof_of_work_only"] = judge(pool(mined), h, strict=False)
            if "ETH" in tables:
                t = tables["ETH"]
                r["ether_before_2021_08_05"] = judge(
                    t[t.index < "2021-08-05"], h, strict=False
                )
                r["ether_after"] = judge(t[t.index >= "2021-08-05"], h, strict=False)
            late = {}
            for k in tables:
                m, _ = market_of(k, *COINS[k])
                late[k] = lagged_fee_losses(m, *fees_of(k, m.days), h)
            r["fees_known_one_day_later"] = judge(pool(late), h, strict=False)
        result["claims"][target] = r
    ltc = litecoin_difficulty()
    bitcoin = difficulty_scores(*c.btc_blocks(), 1)
    both = pd.DataFrame({"ltc": ltc.pop("monthly"), "btc": bitcoin.pop("monthly")})
    claim = ltc.pop("summary") | ltc
    claim["monthly_correlation_with_bitcoin"] = float(both.corr().iloc[0, 1])
    claim["bitcoin_same_period"] = bitcoin["summary"]
    result["claims"]["Litecoin difficulty"] = claim
    names = list(result["claims"])
    adjusted = c.holm([result["claims"][k]["p"] for k in names])
    for k, p in zip(names, adjusted, strict=True):
        r = result["claims"][k]
        r["p_holm"] = float(p)
        r["passed"] = bool(p < 0.05 and r["gain_percent"] > 0)
    c.dump(name, result)
    for part in ("data", "data_second"):
        for k, info in result[part].items():
            print(part, k, info["span"], "replaced", len(info["log"]), info["note"])
    for k, r in result["claims"].items():
        print(
            f"\n{k}: gain {r['gain_percent']:.1f}% vs {r['best_simple_rule']} p {r['p']:.2g}"
            f" Holm {r['p_holm']:.2g} {'PASS' if r['passed'] else 'FAIL'}"
            f" detectable {r['smallest_gain_found_with_80_percent_power']:.1f}%"
        )
        for coin, v in r.get("coins", {}).items():
            print(
                f"   {coin} {v['gain_percent']:6.1f}% p {v['p_newey_west']:.2g} n {v['days']}"
                f" vs {v['best_simple_rule']}"
            )


if __name__ == "__main__":
    main(sys.argv[1])
