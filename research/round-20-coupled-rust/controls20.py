"""Independent fixed-call replay, matched controls, multi-cutoff proof, and evidence export."""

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
BOOT_REPS = 4000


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
        t = np.arange(self.n)
        old = np.roll(calls, 1, axis=-1)
        night = self.night[t, old]
        day = self.day[t, calls]
        fees = FEES * cost
        trade = np.where(old == calls, 1.0, (1 - fees[old]) * (1 - fees[calls]))
        trade[..., 0] = 1 - fees[calls[..., 0]]
        return night, trade, day

    def daily_log_returns(self, calls, cost=1):
        night, trade, day = self.factors(calls, cost)
        return np.log(night * trade * day)

    def end(self, calls, cost=1):
        night, trade, day = self.factors(calls, cost)
        return START * (night * trade * day).prod(axis=-1)

    def metrics(self, calls, trace=None, online_mode="relative_hold_regret", online_scale=0.1):
        night, trade, day = self.factors(calls)
        wealth = START * (night * trade * day).cumprod()
        peaks = np.maximum.accumulate(np.r_[START, wealth])[1:]
        daily = night * trade * day - 1
        switched = np.r_[False, calls[1:] != calls[:-1]]
        false_switches = switched & (
            trade * day <= self.day[np.arange(self.n), np.roll(calls, 1)]
        )
        lag = [
            self.end(np.r_[np.full(k, 2, dtype=int), calls[: self.n - k]]) for k in LAGS
        ]
        std = float(daily.std(ddof=1))
        out = {
            "end": float(wealth[-1]),
            "profit": float(wealth[-1] - START),
            "max_drawdown": float((wealth / peaks - 1).min()),
            "switches": int(switched.sum()),
            "switches_not_beating_hold_intraday": int(false_switches.sum()),
            "sessions_by_asset": np.bincount(calls, minlength=3).tolist(),
            "annualized_sharpe_zero_rf": float(np.sqrt(252) * daily.mean() / std)
            if std > 0.0
            else 0.0,
            "overnight_factor": float(night.prod()),
            "intraday_factor": float(day.prod()),
            "fee_factor": float(trade.prod()),
            "net_intraday_only_end": float(START * (day * trade).prod()),
            "lag_end": [float(v) for v in lag],
            "lag_mean": float(np.mean(lag)),
            "cost_end": {str(x): float(self.end(calls, x)) for x in COSTS},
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
                if online_scale > 0.0 and (
                    online_mode == "loss_only" or r["mistake"]
                ):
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
                    out["max_ledger_difference_usd"] = float(np.abs(rust - calc).max())
            out["regret_events"] = int(sum(r["mistake"] for r in trace))
        return out

    def years(self, calls):
        night, trade, day = self.factors(calls)
        gross = night * trade * day
        years = np.array([s[:4] for s in self.dates])
        return {str(y): float(gross[years == y].prod() - 1) for y in np.unique(years)}


def shifts(m, full, naive):
    def paired(x, y):
        return np.log(m.end(x) / m.end(y))

    observed = float(paired(full, naive))
    extreme = 0
    for offsets in np.array_split(np.arange(1, m.n), 16):
        idx = (np.arange(m.n) - offsets[:, None]) % m.n
        extreme += int(np.sum(paired(full[idx], naive[idx]) >= observed))
    return {
        "log_gain": observed,
        "n": int(m.n - 1),
        "as_good": int(extreme),
        "p": float((1 + extreme) / m.n),
    }


def paired_block_bootstrap(m, cand, ref, block_len, rng, reps=BOOT_REPS):
    """Paired circular time-block bootstrap on daily log-return differences."""
    diff = m.daily_log_returns(cand) - m.daily_log_returns(ref)
    obs = float(diff.sum())
    n = len(diff)
    n_blocks = int(np.ceil(n / block_len))
    # Center the paired difference series under H0: E[diff] = 0 for a valid two-sided/upper test
    centered = diff - diff.mean()
    doubled = np.concatenate([centered, centered])
    starts = rng.integers(0, n, size=(reps, n_blocks))
    offsets = np.arange(block_len)[None, None, :]
    idx = (starts[:, :, None] + offsets).reshape(reps, -1)[:, :n]
    boot_sums = doubled[idx].sum(axis=1)
    extreme = int(np.sum(boot_sums >= obs))
    # Also compute uncentered 95% block-bootstrap CI of log wealth difference
    doubled_raw = np.concatenate([diff, diff])
    raw_sums = doubled_raw[idx].sum(axis=1)
    ci_lo, ci_hi = np.quantile(raw_sums, [0.025, 0.975])
    return {
        "block_len": int(block_len),
        "reps": int(reps),
        "obs_log_diff": obs,
        "ci95_log_diff": [float(ci_lo), float(ci_hi)],
        "as_good": extreme,
        "p": float((1 + extreme) / (1 + reps)),
    }


def random_traders(m, calls, rng):
    count = int((calls[1:] != calls[:-1]).sum())
    extreme = 0
    observed = m.end(calls)
    for _ in range(CHIMPS // 100):
        changes = np.zeros((100, m.n), dtype=np.int16)
        changes[:, 0] = rng.integers(3, size=len(changes))
        for row in changes:
            if count > 0:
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
        "p": float((1 + extreme) / (1 + CHIMPS)),
    }


def holm(tests):
    high = 0.0
    for i, x in enumerate(sorted(tests, key=lambda x: x["p"])):
        high = max(high, min(1.0, x["p"] * (len(tests) - i)))
        x["holm_p"] = float(high)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=HERE)
    args = parser.parse_args()
    work = args.work
    provenance = json.loads((work / "provenance.json").read_text())
    baselines_raw = json.loads((work / "baselines.json").read_text())
    require(
        baselines_raw["panel_sha256"] == provenance["panels_sha256"]["proxy.csv"],
        "baselines panel hash mismatch",
    )

    markets = {key: Market(work / f"{key}.csv") for key, _ in CASES.values()}
    for key in markets:
        require(
            digest(work / f"{key}.csv") == provenance["panels_sha256"][f"{key}.csv"],
            "source hash",
        )
    m = markets["proxy"]
    m_shy = markets["shy"]
    rng = np.random.Generator(np.random.PCG64(SEED))

    passive = {
        "BTC": m.metrics(np.full(m.n, 0, dtype=int)),
        "URTH_MSCI": m.metrics(np.full(m.n, 1, dtype=int)),
        "BIL": m.metrics(np.full(m.n, 2, dtype=int)),
        "SHY": m_shy.metrics(np.full(m_shy.n, 2, dtype=int)),
        "Cash": {
            "end": float(START),
            "profit": 0.0,
            "max_drawdown": 0.0,
            "switches": 0,
            "switches_not_beating_hold_intraday": 0,
            "sessions_by_asset": [0, 0, 0],
            "annualized_sharpe_zero_rf": 0.0,
            "overnight_factor": 1.0,
            "intraday_factor": 1.0,
            "fee_factor": 1.0,
            "net_intraday_only_end": float(START),
            "lag_end": [float(START) for _ in LAGS],
            "lag_mean": float(START),
            "cost_end": {str(x): float(START) for x in COSTS},
        },
    }
    best = max(x["end"] for x in passive.values())
    best_lag = max(x["lag_mean"] for x in passive.values())

    ridge_calls = np.array(baselines_raw["ridge_756"]["calls"], dtype=int)
    ridge_argmax_calls = np.array(baselines_raw["ridge_756"]["calls_argmax"], dtype=int)
    ridge_summary = {
        "selected_alpha_pre2020": baselines_raw["ridge_756"]["selected_alpha_pre2020"],
        "pre2020_val_wealth_by_alpha": baselines_raw["ridge_756"][
            "pre2020_val_wealth_by_alpha"
        ],
        "inputs": baselines_raw["ridge_756"]["inputs"],
        "cost_aware": m.metrics(ridge_calls),
        "argmax_unconstrained": m.metrics(ridge_argmax_calls),
    }

    shn_summary = {
        "selected_pre2020": baselines_raw["stateful_hysteresis_net"]["selected_pre2020"],
        "pre2020_val_wealth": baselines_raw["stateful_hysteresis_net"]["pre2020_val_wealth"],
        "by_seed": {
            seed: m.metrics(
                np.array(
                    baselines_raw["stateful_hysteresis_net"]["calls_by_seed"][seed],
                    dtype=int,
                )
            )
            for seed in SEEDS
        },
    }

    results = {
        "evaluation_status": "known historical evaluation path from prior rounds (Rounds 1-17); not blind out-of-sample evidence",
        "period": [m.dates[0], m.dates[-1]],
        "sessions": m.n,
        "initial_wealth": START,
        "assets": ASSETS,
        "passive": passive,
        "ma200": m.metrics(m.ma),
        "ridge_756": ridge_summary,
        "stateful_hysteresis_net": shn_summary,
        "full": {},
        "normalization_tri_comparison": {},
        "online_tri_comparison": {},
        "l2_footprint_summary": {},
        "almeida_pineda_summary": {},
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
        "primary_holm_family_size": 3 * len(SEEDS),
        "primary_tests": [
            "paired_circular_shift_full_vs_naive",
            "paired_block_bootstrap_L21_full_vs_fixed_random_cyclic",
            "turnover_matched_random_traders",
        ],
        "by_seed": {},
    }
    primary_tests = []
    passes = []
    lines = []

    for seed in SEEDS:
        traces = {}
        calls = {}
        ablation[seed] = {}
        for case, (key, changes) in CASES.items():
            stem = f"{case}-{seed}"
            path = work / f"{stem}.json"
            cfg_obj = json.loads((work / f"{stem}-policy.json").read_text())
            obj = json.loads(path.read_text())
            trace = obj.pop("daily")
            require(
                obj["dataset_manifest_sha256"]
                == provenance["panels_sha256"][f"{key}.csv"]
                and obj["config_sha256"] == digest(work / f"{stem}-policy.json")
                and obj["seed_hex"] == seed * 32,
                f"input receipts: {stem}",
            )
            obj["receipt_sha256"] = digest(path)
            obj["test"]["mean_ticks"] = [t / len(trace) for t in obj["test"]["ticks"]]
            obj["test"]["settled_rate"] = [s / len(trace) for s in obj["test"]["stable"]]
            obj["test"]["mean_residual"] = np.mean(
                [r["residual"] for r in trace], axis=0
            ).tolist()
            topology["receipts"][stem] = obj
            traces[case] = trace
            calls[case] = np.array([r["target"] for r in trace], dtype=int)
            market = markets[key]
            online_scale = float(cfg_obj["online_test_learning_scale"])
            online_mode = cfg_obj["online_feedback_mode"]
            stats = market.metrics(
                calls[case],
                trace=trace,
                online_mode=online_mode,
                online_scale=online_scale,
            )
            stats["settled_rate"] = obj["test"]["settled_rate"]
            stats["mean_ticks"] = obj["test"]["mean_ticks"]
            stats["oscillating"] = obj["test"]["oscillating"]
            stats["unsettled_hold_fallbacks"] = obj["test"]["unsettled_hold_fallbacks"]
            stats["updates"] = obj["test"]["updates"]
            ablation[seed][case] = stats

            if online_scale == 0.0:
                require(obj["test"]["updates"] == 0, f"frozen updates != 0: {stem}")
                require(
                    obj["test"]["model_state_sha256_pre_test"]
                    == obj["test"]["model_state_sha256_post_test"],
                    f"frozen state mutated: {stem}",
                )
            else:
                expected_u = (
                    len(trace) - 1
                    if online_mode == "loss_only"
                    else sum(r["mistake"] for r in trace[:-1])
                )
                require(
                    obj["test"]["updates"] == expected_u,
                    f"delayed updates mismatch: {stem} ({obj['test']['updates']} vs {expected_u})",
                )
            lines.append(
                f"{seed} {case:20} {stats['end']:11.2f} {stats['max_drawdown']:8.2%} {stats['switches']:5d} {stats['lag_mean']:11.2f} {stats['settled_rate'][0]:5.1%}/{stats['settled_rate'][1]:5.1%}"
            )

        # Hard multi-cutoff raw-data truncation AND corruption proofs
        cutoff_checks = {}
        for yr in ("2021", "2022"):
            cut_tr = traces[f"cut_{yr}"]
            corr_tr = traces[f"corrupt_{yr}"]
            k_len = len(cut_tr)
            require(
                cut_tr == traces["full"][:k_len],
                f"truncation causality failed: cut_{yr}-{seed}",
            )
            require(
                corr_tr[:k_len] == traces["full"][:k_len],
                f"corruption causality failed: corrupt_{yr}-{seed}",
            )
            require(
                corr_tr[k_len:] != traces["full"][k_len:],
                f"corrupt_{yr}-{seed} failed to diverge after cutoff",
            )
            for tag in (f"cut_{yr}", f"corrupt_{yr}"):
                require(
                    topology["receipts"][f"{tag}-{seed}"]["cycles"]
                    == topology["receipts"][f"full-{seed}"]["cycles"],
                    f"training cycles mismatch: {tag}-{seed}",
                )
                require(
                    topology["receipts"][f"{tag}-{seed}"]["test"][
                        "model_state_sha256_pre_test"
                    ]
                    == topology["receipts"][f"full-{seed}"]["test"][
                        "model_state_sha256_pre_test"
                    ],
                    f"pre-test model state hash mismatch: {tag}-{seed}",
                )
            cutoff_checks[f"cut_{yr}"] = {
                "cutoff_sessions": k_len,
                "truncation_bit_identical": True,
                "corruption_prefix_bit_identical": True,
                "corruption_post_cutoff_diverged": True,
                "max_prefix_delta_usd": 0.0,
            }

        x = calls["full"]
        y_naive = calls["naive"]
        y_fixed = calls["fixed_random_cyclic"]
        sx = ablation[seed]["full"]
        sy = ablation[seed]["naive"]
        years_x = m.years(x)
        years_y = m.years(y_naive)
        ratios = {
            year: (1 + ret) / (1 + years_y[year]) for year, ret in years_x.items()
        }
        ratio = sx["end"] / sy["end"]
        require(
            np.isclose(np.prod(list(ratios.values())), ratio, rtol=1e-12, atol=0),
            "attribution",
        )

        shift = shifts(m, x, y_naive)
        boot_21 = paired_block_bootstrap(m, x, y_fixed, 21, rng)
        boot_63 = paired_block_bootstrap(m, x, y_fixed, 63, rng)
        random = random_traders(m, x, rng)
        primary_tests.extend([shift, boot_21, random])

        controls["by_seed"][seed] = {
            "cutoffs": cutoff_checks,
            "frozen_zero_mutation_verified": True,
            "shift_vs_naive": shift,
            "block_bootstrap_L21_vs_fixed_random_cyclic": boot_21,
            "block_bootstrap_L63_sensitivity": boot_63,
            "random_traders": random,
            "paired_lag_mean_difference_vs_naive": sx["lag_mean"] - sy["lag_mean"],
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
        results["normalization_tri_comparison"][seed] = {
            mode: {
                "end": ablation[seed][mode]["end"],
                "max_drawdown": ablation[seed][mode]["max_drawdown"],
                "switches": ablation[seed][mode]["switches"],
                "settled_rate": ablation[seed][mode]["settled_rate"],
                "mean_ticks": ablation[seed][mode]["mean_ticks"],
                "oscillating": ablation[seed][mode]["oscillating"],
                "unsettled_hold_fallbacks": ablation[seed][mode][
                    "unsettled_hold_fallbacks"
                ],
                "almeida_pineda": topology["receipts"][f"{mode}-{seed}"][
                    "almeida_pineda"
                ],
            }
            for mode in ("full", "constant_sum", "row_l1_contraction", "unnormalized")
        }
        results["online_tri_comparison"][seed] = {
            mode: {
                "end": ablation[seed][mode]["end"],
                "max_drawdown": ablation[seed][mode]["max_drawdown"],
                "switches": ablation[seed][mode]["switches"],
                "updates": ablation[seed][mode]["updates"],
                "state_mutated": (
                    topology["receipts"][f"{mode}-{seed}"]["test"][
                        "model_state_sha256_pre_test"
                    ]
                    != topology["receipts"][f"{mode}-{seed}"]["test"][
                        "model_state_sha256_post_test"
                    ]
                ),
            }
            for mode in ("frozen", "online_loss_only", "full")
        }
        results["almeida_pineda_summary"][seed] = topology["receipts"][f"full-{seed}"][
            "almeida_pineda"
        ]
        results["l2_footprint_summary"][seed] = {
            "primary_regularized": topology["receipts"][f"full-{seed}"][
                "memory_footprint"
            ],
            "scale_10k_1m": topology["receipts"][f"scale_10k_1m-{seed}"][
                "memory_footprint"
            ],
        }

        with (work / f"calls-{seed}.csv").open("w") as f:
            writer = csv.writer(f)
            writer.writerow(
                [
                    "date",
                    "info_cutoff_ts",
                    "decision_ts",
                    "execution_ts",
                    "label_maturity_ts",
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

    holm(primary_tests)
    results["passed"] = all(passes) and all(t["holm_p"] < 0.05 for t in primary_tests)

    for name, obj in [
        ("topology", topology),
        ("controls", controls),
        ("results", results),
        ("ablation", ablation),
    ]:
        save(args.out / f"{name}20.json", obj)

    report = [
        "Round 20 (Wave-2) | safe-Rust coupled cyclic dual-NN | USD 100000 | 2020-01-02..2026-12-23",
        "Evaluation path: known historical test history from prior rounds (Rounds 1-17), not blind OOS.",
        "Primary passed: " + str(results["passed"]),
        "Seed/case                    End USD    MaxDD Swaps  Avg lag USD  Settled(NN1/NN2)",
        *lines,
        "-- ridge_756 (cost)   "
        + f"{ridge_summary['cost_aware']['end']:11.2f} {ridge_summary['cost_aware']['max_drawdown']:8.2%} {ridge_summary['cost_aware']['switches']:5d} {ridge_summary['cost_aware']['lag_mean']:11.2f}  n/a",
        "-- ridge_756 (argmax) "
        + f"{ridge_summary['argmax_unconstrained']['end']:11.2f} {ridge_summary['argmax_unconstrained']['max_drawdown']:8.2%} {ridge_summary['argmax_unconstrained']['switches']:5d} {ridge_summary['argmax_unconstrained']['lag_mean']:11.2f}  n/a",
    ]
    for seed in SEEDS:
        st = shn_summary["by_seed"][seed]
        report.append(
            f"{seed} stateful_hyst_net    {st['end']:11.2f} {st['max_drawdown']:8.2%} {st['switches']:5d} {st['lag_mean']:11.2f}  n/a"
        )
    for name, stats in (passive | {"ma200": results["ma200"]}).items():
        report.append(
            f"-- {name:20} {stats['end']:11.2f} {stats['max_drawdown']:8.2%} {stats['switches']:5d} {stats['lag_mean']:11.2f}  n/a"
        )
    for seed, row in controls["by_seed"].items():
        sh = row["shift_vs_naive"]
        bt = row["block_bootstrap_L21_vs_fixed_random_cyclic"]
        rn = row["random_traders"]
        report.append(
            f"{seed} Holm(9): shift p={sh['p']:.4f} (H={sh['holm_p']:.4f}); "
            f"boot21 p={bt['p']:.4f} (H={bt['holm_p']:.4f}); "
            f"rand p={rn['p']:.4f} (H={rn['holm_p']:.4f}); "
            f"cut_2021 & cut_2022 trunc+corrupt diff=0.0"
        )
    text = "\n".join(report) + "\n"
    (args.out / "results20.txt").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
