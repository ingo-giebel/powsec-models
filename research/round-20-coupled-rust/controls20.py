"""Independent fixed-call replay, matched controls and compact evidence export."""

import argparse
import csv
import json
from pathlib import Path

import numpy as np

from run20 import CASES, CONFIG, HERE, SEEDS, digest, save

P = json.loads(CONFIG.read_text())
ASSETS = ("BTC", "MSCI", "TBILL")
FEES = np.array([P["asset_transaction_costs_bps"][key] for key in ASSETS]) / 10000
START = P["initial_wealth"]
LAGS = range(6)
COSTS = (0, 1, 2.5, 5)
CHIMPS, SEED = 10000, 20


def require(ok, label):
    if not ok:
        raise ValueError(label)


class Market:
    def __init__(self, path):
        with path.open() as f:
            rows = list(csv.reader(f))[1:]
        i = next(i for i, row in enumerate(rows) if row[0] == P["test_start_date"])
        test = rows[i:]
        self.dates = [row[0] for row in test]
        self.training_end = int(rows[i - 1][4])
        self.times = [[int(v) for v in row[1:5]] for row in test]
        self.n = len(test)
        am = np.array([[float(r[j]) for j in (5, 11, 17)] for r in test])
        pm = np.array([[float(r[j]) for j in (6, 12, 18)] for r in test])
        self.day = pm / am
        self.night = np.ones_like(am)
        self.night[1:] = am[1:] / pm[:-1]
        np.testing.assert_allclose(
            (self.night * self.day)[1:], pm[1:] / pm[:-1], atol=0, rtol=1e-14
        )
        closes = np.array([float(r[6]) for r in rows[i - 200 :]])
        self.ma = np.array(
            [
                0 if closes[j - 1] > closes[j - 200 : j].mean() else 2
                for j in range(200, len(closes))
            ]
        )

    def factors(self, calls, cost=1):
        # Prior position earns overnight; a sell and a buy each cost one side.
        t = np.arange(self.n)
        old = np.roll(calls, 1, axis=-1)
        night = self.night[t, old]
        day = self.day[t, calls]
        fees = FEES * cost
        trade = np.where(old == calls, 1.0, (1 - fees[old]) * (1 - fees[calls]))
        trade[..., 0] = 1 - fees[calls[..., 0]]
        return night, trade, day

    def end(self, calls, cost=1):
        night, trade, day = self.factors(calls, cost)
        return START * (night * trade * day).prod(axis=-1)

    def metrics(self, calls, trace=None):
        night, trade, day = self.factors(calls)
        wealth = START * (night * trade * day).cumprod()
        peaks = np.maximum.accumulate(np.r_[START, wealth])[1:]
        daily = night * trade * day - 1
        switched = np.r_[False, calls[1:] != calls[:-1]]
        false_switches = switched & (
            trade * day <= self.day[np.arange(self.n), np.roll(calls, 1)]
        )
        # Delay the entire intended position sequence, including exits. During
        # latency before the first call, buy and keep the default bills position.
        lag = [
            self.end(np.r_[np.full(k, 2, dtype=int), calls[: self.n - k]]) for k in LAGS
        ]
        out = {
            "end": wealth[-1],
            "profit": wealth[-1] - START,
            "max_drawdown": (wealth / peaks - 1).min(),
            "switches": int(switched.sum()),
            "switches_not_beating_hold_intraday": int(false_switches.sum()),
            "sessions_by_asset": np.bincount(calls, minlength=3).tolist(),
            "annualized_sharpe_zero_rf": np.sqrt(252)
            * daily.mean()
            / daily.std(ddof=1),
            "overnight_factor": night.prod(),
            "intraday_factor": day.prod(),
            "fee_factor": trade.prod(),
            "net_intraday_only_end": START * (day * trade).prod(),
            "lag_end": lag,
            "lag_mean": np.mean(lag),
            "cost_end": {str(x): self.end(calls, x) for x in COSTS},
        }
        if trace is not None:
            require(len(trace) == self.n, "trace length")
            prev = self.training_end
            for i, r in enumerate(trace):
                require(
                    r["date"] == self.dates[i] and self.times[i] == r["times"],
                    "ledger dates",
                )
                require(
                    r["last_update"] == prev
                    and prev
                    <= r["times"][0]
                    < r["times"][1]
                    < r["times"][2]
                    < r["times"][3],
                    "observation order",
                )
                if r["mistake"] and self.online:
                    prev = r["times"][3]
            for k, calc in [
                ("overnight", night),
                ("intraday", day),
                ("retention", trade),
                ("wealth", wealth),
            ]:
                rust = np.array([r[k] for r in trace])
                np.testing.assert_allclose(rust, calc, atol=0, rtol=1e-12)
                if k == "wealth":
                    out["max_ledger_difference_usd"] = np.abs(rust - calc).max()
            out["regret_events"] = sum(r["mistake"] for r in trace)
        return out

    def years(self, calls):
        night, trade, day = self.factors(calls)
        gross = night * trade * day
        years = np.array([s[:4] for s in self.dates])
        return {str(y): gross[years == y].prod() - 1 for y in np.unique(years)}


def shifts(m, full, naive):
    def paired(x, y):
        return np.log(m.end(x) / m.end(y))

    observed = paired(full, naive)
    extreme = 0
    for offsets in np.array_split(np.arange(1, m.n), 16):
        idx = (np.arange(m.n) - offsets[:, None]) % m.n
        extreme += int(np.sum(paired(full[idx], naive[idx]) >= observed))
    return {
        "log_gain": observed,
        "n": m.n - 1,
        "as_good": extreme,
        "p": (1 + extreme) / m.n,
    }


def random_traders(m, calls, rng):
    count = int((calls[1:] != calls[:-1]).sum())
    extreme = 0
    observed = m.end(calls)
    for _ in range(CHIMPS // 100):
        changes = np.zeros((100, m.n), dtype=np.int16)
        changes[:, 0] = rng.integers(3, size=len(changes))
        for row in changes:
            idx = 1 + rng.choice(m.n - 1, size=count, replace=False)
            row[idx] = rng.integers(1, 3, size=count)
        traders = np.cumsum(changes, axis=1) % 3
        require(
            np.all((traders[:, 1:] != traders[:, :-1]).sum(axis=1) == count),
            "chimp switches",
        )
        extreme += int(np.sum(m.end(traders) >= observed))
    return {
        "switches": count,
        "n": CHIMPS,
        "as_good": extreme,
        "p": (1 + extreme) / (1 + CHIMPS),
    }


def holm(tests):
    high = 0.0
    for i, x in enumerate(sorted(tests, key=lambda x: x["p"])):
        high = max(high, min(1.0, x["p"] * (len(tests) - i)))
        x["holm_p"] = high


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=HERE)
    args = parser.parse_args()
    work = args.work
    provenance = json.loads((work / "provenance.json").read_text())
    markets = {key: Market(work / f"{key}.csv") for key, _ in CASES.values()}
    for key in markets:
        require(
            digest(work / f"{key}.csv") == provenance["panels_sha256"][f"{key}.csv"],
            "source hash",
        )
    m = markets["proxy"]
    rng = np.random.Generator(np.random.PCG64(SEED))
    passive = {k: m.metrics(np.full(m.n, i)) for i, k in enumerate(ASSETS)}
    best = max(x["end"] for x in passive.values())
    best_lag = max(x["lag_mean"] for x in passive.values())
    results = {
        "period": [m.dates[0], m.dates[-1]],
        "sessions": m.n,
        "initial_wealth": START,
        "assets": ASSETS,
        "passive": passive,
        "ma200": m.metrics(m.ma),
        "full": {},
        "sources": provenance,
    }
    topology = {
        "timings": json.loads((work / "timings.json").read_text()),
        "receipts": {},
    }
    ablation = {}
    controls = {
        "random_generator": "PCG64",
        "random_seed": SEED,
        "paired_shift_statistic": "log end-wealth ratio full / naive",
        "holm_family_size": 2 * len(SEEDS),
        "by_seed": {},
    }
    tests = []
    passes = []
    lines = []
    for seed in SEEDS:
        traces = {}
        calls = {}
        ablation[seed] = {}
        for case, (key, _) in CASES.items():
            stem = f"{case}-{seed}"
            path = work / f"{stem}.json"
            obj = json.loads(path.read_text())
            trace = obj.pop("daily")
            require(
                obj["dataset_manifest_sha256"]
                == provenance["panels_sha256"][f"{key}.csv"]
                and obj["config_sha256"] == digest(work / f"{stem}-policy.json")
                and obj["seed_hex"] == seed * 32,
                "input receipts",
            )
            obj["receipt_sha256"] = digest(path)
            obj["test"]["mean_ticks"] = [t / len(trace) for t in obj["test"]["ticks"]]
            obj["test"]["mean_residual"] = np.mean(
                [r["residual"] for r in trace], axis=0
            ).tolist()
            topology["receipts"][stem] = obj
            traces[case] = trace
            calls[case] = np.array([r["target"] for r in trace])
            market = markets[key]
            market.online = case != "frozen"
            stats = market.metrics(calls[case], trace)
            ablation[seed][case] = stats
            require(
                obj["test"]["updates"]
                == (sum(r["mistake"] for r in trace[:-1]) if market.online else 0),
                "delayed updates",
            )
            lines.append(
                f"{seed} {case:18} {stats['end']:12.2f} {stats['max_drawdown']:9.3%} {stats['switches']:5d} {stats['lag_mean']:12.2f} {stats['net_intraday_only_end']:12.2f}"
            )
        cut = traces["cut"]
        require(cut == traces["full"][: len(cut)], "causal cut failed")
        require(
            topology["receipts"][f"cut-{seed}"]["cycles"]
            == topology["receipts"][f"full-{seed}"]["cycles"],
            "training mismatch",
        )
        x, y = calls["full"], calls["naive"]
        sx = ablation[seed]["full"]
        sy = ablation[seed]["naive"]
        years_x = m.years(x)
        years_y = m.years(y)
        ratios = {
            year: (1 + ret) / (1 + years_y[year]) for year, ret in years_x.items()
        }
        ratio = sx["end"] / sy["end"]
        require(
            np.isclose(np.prod(list(ratios.values())), ratio, rtol=1e-12, atol=0),
            "attribution",
        )
        shift = shifts(m, x, y)
        random = random_traders(m, x, rng)
        tests.extend([shift, random])
        controls["by_seed"][seed] = {
            "cut_sessions": len(cut),
            "max_prefix_delta": 0.0,
            "shift": shift,
            "random": random,
            "paired_lag_mean_difference": sx["lag_mean"] - sy["lag_mean"],
            "annual_full": years_x,
            "annual_naive": years_y,
            "omit_one_year_relative_gain": {
                k: ratio / v - 1 for k, v in ratios.items()
            },
        }
        passes.append(
            sx["end"] > max(best, sy["end"])
            and sx["lag_mean"] > max(best_lag, sy["lag_mean"])
        )
        results["full"][seed] = sx | {
            "difference_vs_best_passive": sx["end"] - best,
            "weekly_or_daily": "daily evening marks",
        }
        with (work / f"calls-{seed}.csv").open("w") as f:
            writer = csv.writer(f)
            writer.writerow(
                [
                    "date",
                    "latest",
                    "decision",
                    "fill_start",
                    "evening",
                    "last_update",
                    "target",
                    "wealth",
                ]
            )
            writer.writerows(
                [
                    [
                        r["date"],
                        *r["times"],
                        r["last_update"],
                        ASSETS[r["target"]],
                        r["wealth"],
                    ]
                    for r in traces["full"]
                ]
            )
    holm(tests)
    results["passed"] = all(passes) and all(t["holm_p"] < 0.05 for t in tests)
    for name, obj in [
        ("topology", topology),
        ("controls", controls),
        ("results", results),
        ("ablation", ablation),
    ]:
        save(args.out / f"{name}20.json", obj)
    report = [
        "Round 20 | full-size runs | USD 100000 | 2020-01-02 through 2026-12-23",
        "Primary passed: " + str(results["passed"]),
        "The cut rows end 2022-12-30. Switches exclude the initial purchase.",
        "Seed/case                  End USD     MaxDD Swaps  Avg lag USD  Day-only USD",
        *lines,
    ]
    for name, stats in (passive | {"ma200": results["ma200"]}).items():
        report.append(
            f"-- {name:18} {stats['end']:12.2f} {stats['max_drawdown']:9.3%} {stats['switches']:5d} {stats['lag_mean']:12.2f} {stats['net_intraday_only_end']:12.2f}"
        )
    for seed, row in controls["by_seed"].items():
        report.append(
            f"{seed} timing p={row['shift']['p']:.6f} Holm={row['shift']['holm_p']:.6f}; random p={row['random']['p']:.6f} Holm={row['random']['holm_p']:.6f}; cut diff=0"
        )
    text = "\n".join(report) + "\n"
    (args.out / "results20.txt").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
