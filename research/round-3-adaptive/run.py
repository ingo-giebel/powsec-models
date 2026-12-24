"""Round 3c: choice on Bitcoin 2016-2022, tests on Bitcoin 2023-2026 and on Ether and Litecoin.

run.py simulate   code check on simulated prices, no real data
run.py real       the run that decides; writes results.json
run.py leak       perturbation test
"""

import json
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
from scipy import stats

import adaptive as ad
import present_forecast as pf

HERE = Path(__file__).resolve().parent.parent
OLD = HERE.parent
CHOICE = ("2016-07-01", "2022-12-31")
TEST = ("2023-01-01", "2026-12-22")
WARM = 500
SEED = 20261223
HORIZON = {"M": 1, "R": 1, "S": 7}


# --- data -------------------------------------------------------------------


def load(path):
    out = {}
    for day, v in json.loads(Path(path).read_text()).items():
        values = [v[k] for k in ("open", "high", "low", "close")] if isinstance(v, dict) else v
        out[day] = tuple(map(float, values))
    return out


def real_candles():
    cb = {k: v for k, v in load(OLD / "history/coinbase-to-now.json").items() if k <= TEST[1]}
    cb |= {d: v for d, v in pf.REPAIR.items() if d in cb}
    cb = {k: v for k, v in cb.items() if k >= pf.START}
    bs = {k: v for k, v in load(OLD / "round2/bitstamp.json").items() if k <= TEST[1]}
    return {
        "BTC coinbase": cb,
        "BTC bitstamp": bs,
        "ETH": load(HERE / "data/ETH-used.json"),
        "LTC": load(HERE / "data/LTC-used.json"),
    }


def simulated_candles():
    """Prices with clustered swings that get calmer over time; no skill beyond that."""
    rng = np.random.default_rng(1)
    out = {}
    first = {"BTC coinbase": "2015-07-20", "BTC bitstamp": "2011-08-18", "ETH": "2016-05-18", "LTC": "2016-08-17"}
    for name, begin in first.items():
        a, b = date.fromisoformat(begin), date.fromisoformat(TEST[1])
        n = (b - a).days + 1
        s, price, rows = 0.0, 100.0, {}
        for i in range(n):
            s = 0.95 * s + 0.25 * rng.standard_normal()
            sd = (0.045 - 0.022 * i / n) * np.exp(s - 0.3)
            path = price * np.exp(np.cumsum(sd / 7 * rng.standard_t(4, 49) / np.sqrt(2)))
            rows[(a + timedelta(days=i)).isoformat()] = (price, max(price, path.max()), min(price, path.min()), path[-1])
            price = path[-1]
        out[name] = rows
    return out


# --- tests ------------------------------------------------------------------


class Series:
    """All forecasts of one price series."""

    def __init__(self, candles):
        self.market = pf.Market(candles)
        self.days = self.market.days
        self.ordinal = np.array([date.fromisoformat(d).toordinal() for d in self.days])
        self.result = ad.one_day(self.market) | (ad.fall(self.market))

    def origins(self, first, last, h):
        """Origins from first on whose whole target lies before or on last."""
        a = self.days.index(first) if first else WARM
        return np.arange(a, self.days.index(last) - h + 1)


def pooled(parts, h):
    """parts: groups of (ordinals, loss of rule, loss of model); groups count equally.

    Within a group the mean losses of its members are averaged. Returns gain, standard
    error, p value and the demeaned daily contributions.
    """
    gain, days = 0.0, []
    for group in parts:
        level = np.mean([np.mean(rule) for _, rule, _ in group])
        for ordinal, rule, model in group:
            d = rule - model
            weight = 1 / (len(parts) * len(group) * level)
            gain += weight * d.mean()
            days.append((ordinal, weight * (d - d.mean()) / len(d)))
    low = min(o[0] for o, _ in days)
    u = np.zeros(max(o[-1] for o, _ in days) - low + 1)
    for o, c in days:
        u[o - low] += c
    n, lags = len(u), max(h - 1, 7)
    v = u @ u + 2 * sum((1 - k / (lags + 1)) * (u[k:] @ u[:-k]) for k in range(1, lags + 1))
    factor = np.sqrt((n + 1 - 2 * h + h * (h - 1) / n) / n)
    se = np.sqrt(v) / factor
    return gain, se, float(stats.t.sf(gain / se, n - 1)), u


def bootstrap(gain, u, block=28, draws=9999):
    rng = np.random.default_rng(SEED)
    n = len(u)
    total = np.cumsum(np.r_[0, u, u[:block]])
    sums = total[block:][:n] - total[:n]
    k = n // block
    rest = n - k * block
    tail = total[rest:][:n] - total[:n]
    draw = sums[rng.integers(0, n, (draws, k))].sum(1) + tail[rng.integers(0, n, draws)]
    return float((1 + (draw >= gain).sum()) / (draws + 1))


def compare(target, model, groups, with_bootstrap=False):
    """One model against every rule of the verdict on groups of (series, origins)."""
    h, rows = HORIZON[target], {}
    for rule in ad.VERDICT[target] + ad.EXTRA + ("present",):
        if rule == model:
            continue
        parts = [
            [(s.ordinal[d], s.result[target]["loss"][rule][d], s.result[target]["loss"][model][d]) for s, d in g]
            for g in groups
        ]
        gain, se, p, u = pooled(parts, h)
        rows[rule] = {"gain_percent": 100 * gain, "se_percent": 100 * se, "p": p}
        if with_bootstrap:
            rows[rule]["p_bootstrap"] = bootstrap(gain, u)
    binding = {k: rows[k] for k in ad.VERDICT[target]}
    worst = min(binding, key=lambda k: binding[k]["gain_percent"])
    out = {
        "best_rule": worst,
        "gain_percent": binding[worst]["gain_percent"],
        "se_percent": binding[worst]["se_percent"],
        "p": max(v["p"] for v in binding.values()),
        "origins": [len(d) for g in groups for _, d in g],
        "all_rules": rows,
    }
    if with_bootstrap:
        out["p_bootstrap"] = max(v["p_bootstrap"] for v in binding.values())
    return out


def holm(p):
    order = sorted(p, key=p.get)
    out, top = {}, 0.0
    for k, name in enumerate(order):
        top = max(top, (len(order) - k) * p[name])
        out[name] = min(1.0, top)
    return out


# --- calibration ------------------------------------------------------------


def mean_interval(d, lags=28):
    n, u = len(d), d - d.mean()
    v = u @ u + 2 * sum((1 - k / (lags + 1)) * (u[k:] @ u[:-k]) for k in range(1, lags + 1))
    half = 1.96 * np.sqrt(max(v, 0)) / n
    return [100 * d.mean(), 100 * (d.mean() - half), 100 * (d.mean() + half)]


def level(series, target, model, days):
    r = series.result[target]
    f, a = r["forecast"][model][days], r["actual"][days]
    years = np.array([series.days[i][:4] for i in days])
    if target == "R":
        inside = ((a >= f[:, 0]) & (a <= f[:, 1])).astype(float)
        width = 100 * (f[:, 1] - f[:, 0])
        return {
            "coverage_percent": 100 * inside.mean(),
            "coverage_minus_90": mean_interval(inside - 0.9),
            "below_percent": 100 * float((a < f[:, 0]).mean()),
            "above_percent": 100 * float((a > f[:, 1]).mean()),
            "mean_width_points": width.mean(),
            "years": {y: [100 * inside[years == y].mean(), width[years == y].mean()] for y in np.unique(years)},
        }
    order = np.argsort(f, kind="stable")
    return {
        "stated_percent": 100 * f.mean(),
        "observed_percent": 100 * a.mean(),
        "stated_minus_observed": mean_interval(f - a),
        "fifths_stated_observed": [[100 * f[g].mean(), 100 * a[g].mean()] for g in np.array_split(order, 5)],
        "years": {y: [100 * f[years == y].mean(), 100 * a[years == y].mean()] for y in np.unique(years)},
    }


# --- run --------------------------------------------------------------------


def evaluate(candles):
    s = {k: Series(v) for k, v in candles.items()}
    main = {"M": s["BTC coinbase"], "R": s["BTC coinbase"], "S": s["BTC bitstamp"]}
    swap = {"M": s["BTC bitstamp"], "R": s["BTC bitstamp"], "S": s["BTC coinbase"]}
    out, p, pb = {"series": {k: [len(v.days), v.days[0], v.days[-1]] for k, v in s.items()}}, {}, {}
    for target, h in HORIZON.items():
        btc = main[target]
        choice = [[(btc, btc.origins(*CHOICE, h))]]
        test = [(btc, btc.origins(*TEST, h))]
        coins = [(s[k], s[k].origins(None, TEST[1], h)) for k in ("ETH", "LTC")]
        periods = {
            "choice BTC 2016-2022": choice,
            "test 1 BTC 2023-2026": [test],
            "test 2 ETH+LTC": [coins],
            "ETH": [coins[:1]],
            "LTC": [coins[1:]],
            "ETH+LTC from 2023": [[(s[k], s[k].origins(TEST[0], TEST[1], h)) for k in ("ETH", "LTC")]],
            "other exchange BTC 2023-2026": [[(swap[target], swap[target].origins(*TEST, h))]],
            "pooled": [test, coins],
        }
        models = ("present", *ad.CANDIDATES[target])
        loss = {
            name: {
                k: float(np.mean([np.mean(sr.result[target]["loss"][k][d]) for g in groups for sr, d in g]))
                for k in (*ad.VERDICT[target], *ad.EXTRA, *models)
            }
            for name, groups in periods.items()
            if name != "pooled"
        }
        chosen = min(ad.CANDIDATES[target], key=loss["choice BTC 2016-2022"].get)
        table = {
            name: {m: compare(target, m, groups, name in ("pooled", "test 1 BTC 2023-2026", "test 2 ETH+LTC")) for m in models}
            for name, groups in periods.items()
        }
        verdict = table["pooled"][chosen]
        p[target], pb[target] = verdict["p"], verdict["p_bootstrap"]
        cal = {
            name: {m: level(sr, target, m, d) for m in ("present", chosen, ad.VERDICT[target][-1])}
            for name, (sr, d) in {"BTC 2016-2022": choice[0][0], "BTC 2023-2026": test[0], "ETH": coins[0], "LTC": coins[1]}.items()
        }
        out[target] = {"chosen": chosen, "mean_loss": loss, "comparison": table, "calibration": cal}
    adjusted, adjusted_b = holm(p), holm(pb)
    for target in HORIZON:
        r = out[target]
        c = r["chosen"]
        lower = all(r["comparison"][k][c]["gain_percent"] > 0 for k in ("test 1 BTC 2023-2026", "test 2 ETH+LTC"))
        se = r["comparison"]["pooled"][c]["se_percent"]
        passed = lower and adjusted[target] < 0.05
        r["verdict"] = {
            "lower_loss_in_both_tests": lower,
            "holm_p": adjusted[target],
            "holm_p_bootstrap": adjusted_b[target],
            "result": ("passes" if adjusted_b[target] < 0.05 else "passes, fragile") if passed else "fails",
            "detectable_gain_percent_5": (1.645 + 0.842) * se,
            "detectable_gain_percent_holm": (stats.norm.isf(0.05 / 3) + 0.842) * se,
        }
    return out, s


def leak_test(candles):
    """Replace all candles after a cut by nonsense; forecasts up to the cut must not change."""
    rng = np.random.default_rng(7)
    out = {}
    for name, c in candles.items():
        whole = Series(c)
        for cut in ("2019-06-30", "2022-12-31", "2025-03-15"):
            k = whole.days.index(cut)
            bad = dict(c)
            for d in whole.days[k + 1 :]:
                o, cl = np.exp(rng.normal(3, 2, 2))
                bad[d] = (o, max(o, cl) * 1.5, min(o, cl) / 2, cl)
            other = Series(bad)
            worst, changed_later = 0.0, False
            for t in HORIZON:
                for m, f in whole.result[t]["forecast"].items():
                    g = other.result[t]["forecast"][m]
                    if not np.array_equal(f[: k + 1], g[: k + 1], equal_nan=True):
                        worst = max(worst, float(np.nanmax(np.abs(f[: k + 1] - g[: k + 1]))))
                    changed_later |= not np.array_equal(f[k + 1 :], g[k + 1 :], equal_nan=True)
            out[f"{name} {cut}"] = {"largest_change_up_to_cut": worst, "later_forecasts_changed": bool(changed_later)}
            print(name, cut, out[f"{name} {cut}"], flush=True)
    return out


def reproduce(series):
    """Present model against the figures of year_benchmark.json (Coinbase, same day filter)."""
    known = json.loads((OLD.parent / "m4-revision/independent-read-3/fold/year_benchmark.json").read_text())
    out = {}
    for label, days in (("2016-07..2022-12", ("2016-07-01", "2022-12-31")), ("2023-01..2026-12-22", TEST)):
        for word, target in (("move", "M"), ("range", "R")):
            s = series["BTC coinbase"]
            d = np.arange(s.days.index(days[0]), s.days.index(days[1]))
            r = compare(target, "present", [[(s, d[d >= 365])]])
            k = known[f"coinbase {label} {word}"]
            out[f"{label} {word}"] = {"here": [r["gain_percent"], r["p"]], "known": [k["new_gain"], k["new_p"]]}
    return out


def code_checks():
    """The Newton fit against scikit-learn; the weighted quantile against numpy."""
    from sklearn.linear_model import LogisticRegression

    rng = np.random.default_rng(3)
    x = rng.normal(size=(900, 3))
    y = (rng.random(900) < ad.sigmoid(-1.5 + x @ [0.8, 0.2, -0.3])).astype(float)
    z = (x - x.mean(0)) / x.std(0)
    ref = LogisticRegression(C=1.0, tol=1e-10, max_iter=1000).fit(z, y).predict_proba(z)[:, 1]
    q = rng.normal(size=777)
    return {
        "logit_difference": float(np.abs(ref - ad.standard_logit(x, y, x)).max()),
        "quantile_difference": float(np.abs(np.quantile(q, ad.TAU) - ad.weighted_quantile(q, np.ones(777))).max()),
    }


def show(out):
    for t in HORIZON:
        r = out[t]
        print(f"\n{t}: chosen {r['chosen']}  {json.dumps(r['verdict'])}")
        for name, table in r["comparison"].items():
            print(f"  {name}")
            for m, v in table.items():
                print(f"    {m:24s} {v['gain_percent']:7.2f}% (se {v['se_percent']:.2f}) p {v['p']:.5f} vs {v['best_rule']}  n {v['origins']}")


def main():
    mode = sys.argv[1]
    if mode == "leak":
        result = leak_test(real_candles())
        (HERE / "leak_test.json").write_text(json.dumps(result, indent=1))
        return
    candles = simulated_candles() if mode == "simulate" else real_candles()
    out, series = evaluate(candles)
    out["code_checks"] = code_checks()
    if mode == "real":
        out["reproduction"] = reproduce(series)
    name = "simulation.json" if mode == "simulate" else "results.json"
    target = HERE / name
    if mode == "real" and target.exists():
        raise SystemExit("results.json exists; the first run is kept")
    target.write_text(json.dumps(out, indent=1, default=float))
    show(out)
    print(json.dumps({k: out[k] for k in ("series", "code_checks", "reproduction") if k in out}, indent=1))


if __name__ == "__main__":
    main()
