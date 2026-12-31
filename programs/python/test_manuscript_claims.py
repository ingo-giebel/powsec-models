"""Check manuscript claims against the archived experiments, not page numbers."""

import ast
import csv
import hashlib
import json
import math
import os
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import tomllib
import warnings
from collections import Counter
from contextlib import nullcontext
from decimal import ROUND_HALF_UP, Decimal
from itertools import product
from pathlib import Path
from statistics import fmean
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import pandas as pd
import pytest

import figures
import trade_signal

ROOT = Path(__file__).resolve().parents[2]
PAPER = (ROOT / "paper/paper.qmd").read_text(encoding="utf-8")
PLANS = ROOT / "research/PLANS.md"
R10 = ROOT / "research/round-10-strategy"
R11 = ROOT / "research/round-11-strategy"
R19 = ROOT / "research/round-19-selforg"
R20 = ROOT / "research/round-20-coupled-rust"
SUPP = ROOT / "supplementary"
RUN7 = ROOT / "research/round-7-strategy/run7.py"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def claim(anchor):
    """Require a unique paragraph, including when unrelated sections move."""
    matches = [line for line in PAPER.splitlines() if anchor in line]
    assert len(matches) == 1, anchor
    return matches[0]


def section(label):
    _, found, body = PAPER.partition("{#" + label + "}")
    assert found, label
    return re.split(r"^#{1,3} ", body, maxsplit=1, flags=re.MULTILINE)[0]


def fall(value):
    return f"−{abs(value):.0%}"


def test_stress_alarm_comparators():
    text = claim("When to leave Bitcoin can be decided")
    runs = load(R10 / "falls10.json")["runs"]
    assert runs and "Bitcoin in 2020–2026" in text
    for run in runs:
        assert run["joint_fall"] > run["leading_fall"]
        assert (
            f"from {fall(run['leading_fall'])} to {fall(run['joint_fall'])} for the joint model"
            in text
        )
    early = load(R10 / "joint10.json")["early"]["Market stress"]
    assert fall(early["fall"]) == fall(early["fall_held"]) == "−83%"
    assert "2016–2019" in text and "rounded to −83% both" in text
    stress = load(R10 / "general10.json")["versions"]["stress"]
    assert (stress["smaller_fall"], stress["of"]) == (48, 98)
    assert "relative to holding in 48 of 98 external markets" in text


def test_loss_limitation_by_dataset():
    text = claim("**For loss limitation,")
    assert "[-@sec-book-size]" in text and "did not test it against a network" in text
    evaluation = load(R11 / "eval11.json")
    for panel, name in [
        (evaluation, "coins"),
        (evaluation["markets"], "external markets"),
    ]:
        rules = panel["protection"]
        assert rules["Volatility"]["fall"] > rules["Storm network"]["fall"]
        assert f"{rules['Volatility']['markets']} {name}" in text
    assert "Volatility scaling produced smaller mean log drawdowns" in text
    btc = load(R11 / "bitcoin11.json")["strategies"]
    storm, scaling, alarm = (
        btc[f"{name} | bills"]
        for name in ("Storm network", "Volatility", "Market alarm")
    )
    assert "Bitcoin in 2020–2026" in text and "Treasury bills" in text
    assert (
        rf"storm network ended at \${storm['end'] / 1e6:.2f} million and volatility scaling at \${scaling['end'] / 1e6:.2f} million"
        in text
    )
    assert fall(storm["fall"]) == fall(scaling["fall"]) == "−68%"
    assert (
        f"Both had a maximum drawdown of −68%, versus {fall(alarm['fall'])} for the standalone market-stress alarm"
        in text
    )


def test_storm_network_constant_share():
    text = claim("Main test 2: does it limit losses?")
    storm = load(R11 / "eval11.json")["protection"]["Storm network"]
    network, constant = abs(storm["fall"]), abs(storm["fall_constant"])
    assert f"{network:.0%}" == f"{constant:.0%}" == "93%"
    assert text.count("93%") == 2 and "94%" not in text
    assert f"{network:.1%} versus {constant:.1%}" in text


def test_shifted_copy_drawdowns():
    text = claim("**Stop-loss and the 200-day average")
    assert (
        "deeper mean log drawdowns than holding their average exposure constantly"
        in text
    )
    assert "better timed on the 483 coins" in text
    report = (R11 / "eval11.txt").read_text(encoding="utf-8")
    evaluation = load(R11 / "eval11.json")
    expected = []
    for name in ("Stop-loss", "200-day average"):
        for suffix, panel in [("", evaluation), (" (98)", evaluation["markets"])]:
            record = panel["protection"][name]
            assert record["fall"] < record["fall_constant"]
            # Select the first p in the largest-fall column, not depth or growth.
            row = re.search(
                rf"^{re.escape(name + suffix)}\s+share .*?\| largest fall [^|]+ p ([\d.]+) \|",
                report,
                re.MULTILINE,
            )
            assert row and row[1] == f"{record['p_fall']:.4f}"
            expected.append(f"{float(row[1]):.3f}")
    assert (
        re.findall(r"\$p = ([\d.]+)\$", text)
        == expected
        == ["0.014", "0.083", "0.925", "0.246"]
    )
    assert r"p \ge 0.25" not in text


def test_survival_is_not_hindsight_selection():
    fair = load(R11 / "fair11.json")
    all_pairs, traded, five = (
        round(fair[f"Best coin, {group}"]["later"][0])
        for group in ("all coins", "all still traded", "five survivors")
    )
    assert (all_pairs, traded, five) == (49, 1786, 17985748)
    assert "ever since 2020: 551" in (R11 / "fair11.txt").read_text(encoding="utf-8")
    for anchor in ("**Count the dead", "**Were failed coins and companies included?"):
        text = claim(anchor)
        assert rf"\${all_pairs} across all 551 eligible pairs" in text
        assert rf"\${traded:,} across all coins still traded at the end" in text
        assert (
            rf"\${five / 1e6:.0f} million" in text
            and "five large survivors in hindsight" in text
        )
    # The result field labels all early endings alike; the methods distinguish swaps.
    scored = fair["coins"]
    assert (scored["number"], scored["delisted"]) == (483, 171)
    assert "169 delistings and two pre-swap segments" in claim(
        "**Both leads disappeared."
    )
    text = claim("**Coins that disappear.")
    assert (
        "483 coin histories" in text
        and "171 ended early: 169 delistings and 2 token swaps" in text
    )


def test_warning_policy_timing_and_replay():
    for label in ("sec-ews", "sec-app-ews"):
        text = section(label)
        assert "`early_warning` thresholds and event definitions" in text
        assert (
            "December 21, 2026, after the February 18 to December 6, 2026 evaluation window"
            in text
        )
        assert "hit rates and skill scores" in text and "retrospective" in text
    assert "Empirical historical-replay scorecard across `R1`--`R12`" in claim(
        "#tbl-scorecard-results"
    )
    assert "This is a replay, not a forecast made in February" in PAPER
    assert "out-of-sample" not in section("sec-app-scorecard").lower()


def test_forecasting_study_and_six_older_strategies():
    # Huang et al., Table 6: one LSTM plus twelve CNN-LSTM configurations.
    text = claim("best of thirteen neural networks")
    assert (
        "@huang-2024-forecasting-bitcoin-volatility" in text and "all thirteen" in text
    )
    grid = load(ROOT / "research/round-8-strategy/grid8.json")["starts"]
    # grid8.py appends the crude rule separately from the eight earlier models.
    grid.pop("Halving clock (crude rule)")
    winners = [name for name, row in grid.items() if row["better"] == row["n"] == 59]
    assert len(winners) == 6 and "Average of nine models" in winners
    assert "a network with 16 and 8 units" in claim("**Average of nine models.")
    assert (
        "Five used no network; the sixth was an average of nine models, including a neural network"
        in claim("**The start matters little")
    )


def test_decision_rule_matches_live_calls():
    text = section("sec-decision")
    assert "bills** come first if both forecasts are negative" in text
    assert (
        "strictly positive lead of at least half the absolute value of the share forecast"
        in text
    )
    assert "A zero forecast can beat a negative one" in text
    assert "keep the last choice between bitcoin and shares" in text
    # Include ties, the exact half-margin, and a zero return beating a loss.
    assert trade_signal.THRESHOLD == 0.5
    for btc, shares, last in product(range(-3, 4), range(-3, 4), (0, 1)):
        if max(btc, shares) < 0:
            expected = 2
        elif btc == shares or abs(btc - shares) < 0.5 * abs(shares):
            expected = last
        else:
            expected = 0 if btc > shares else 1
        assert trade_signal.call(btc, shares, last) == expected
    assert list(trade_signal.calls([(3, 2), (-1, -2), (0, 0)], 0)) == [0, 2, 0]


def test_round_19_planned_and_repaired_gates():
    first = load(R19 / "test19.json")
    correction = load(R19 / "correction19.json")
    planned = first["verdicts"]["primary_family"]
    repaired = correction["verdict"]["primary_family"]
    assert planned.keys() == repaired.keys() and len(planned) == 7
    passed = {
        name
        for name, row in planned.items()
        if row["beats_btc_and_equal_third_mean_later"] and row["p_itself_holm"] < 0.05
    }
    corrected = {
        name
        for name, row in repaired.items()
        if row["beats_btc_lag0"]
        and row["beats_equal_third"]
        and row["p_itself_holm"] < 0.05
    }
    assert (len(passed), len(corrected)) == (2, 4)
    transfer = first["cross_market_generalization"]
    for panel in (
        transfer["majors_6_coins_2020_2026"]["strategies"],
        transfer["binance_483_survivorship_free_2019_2026"]["all_483"],
    ):
        assert not any(panel[name]["passes_panel_check"] for name in passed)
    for name in corrected:
        panels = correction["panels"]["architectures"][name]
        assert not any(
            panels[key]["passes_panel_check"] for key in ("majors_6", "coins_483")
        )
    text = claim("**Self-organizing and self-modifying allocation networks")
    assert "two of seven networks met the Bitcoin wealth and timing criteria" in text
    assert (
        "Four met them after the post-hoc repairs" in text
        and "either crypto panel" in text
    )


def test_neural_audit_and_update_scope():
    caption = claim("#tbl-neural-rounds")
    assert "audited all six evaluations" in caption
    assert "Only `recalc18.py` independently retrained" in caption
    assert "Likely reason (not tested)" in claim("| Neural Family & Plates")
    intro = claim("every economic gate planned before the run")
    assert "`EVOLUTION`) passed messages twice per week" in intro
    assert "`NEAT_RECURRENT_POLICY` ran four ticks per day" in intro
    assert "all nine primary tests planned before the run" in PAPER
    update = claim("An active pair requires")
    assert r"$s_i^\star > 0$" in update and r"$s_j^\star > 0$" in update
    assert r"If $s_j^\star = 0$, this update leaves the weight unchanged" in update


EMPIRICAL_R20_SETTLING = (
    "With the 32-tick cap, every tested variant settles on every test day. "
    "Among all four settling variants, including the one without normalization, "
    "saturating divisive normalization settles faster, because it needs the fewest ticks."
)


def test_round_20_settling_and_adjoint_diagnostics():
    results = load(R20 / "results20.json")
    ablation = load(R20 / "ablation20.json")
    comparison = results["normalization_tri_comparison"]
    settling = claim("**Failure 1: Initial four-tick")
    assert EMPIRICAL_R20_SETTLING in settling
    assert "purged out-of-fold (OOF) coupling and a 32-tick cap" not in settling
    assert f"`100.0%` of the `{results['sessions']:,}` test days" in settling
    for seed in ("01", "02", "03"):
        assert {
            "full",
            "constant_sum",
            "row_l1_contraction",
            "unnormalized",
            "no_oof",
        } <= set(ablation[seed])
        for variant, row in ablation[seed].items():
            assert row["settled_rate"] == [1, 1], (seed, variant)
            assert row["oscillating"] == [0, 0], (seed, variant)
            assert not row["unsettled_hold_fallbacks"], (seed, variant)
    for mode in ("full", "constant_sum", "row_l1_contraction", "unnormalized"):
        rows = [seed[mode] for seed in comparison.values()]
        assert len(rows) == 3 and all(row["settled_rate"] == [1, 1] for row in rows)
        assert all(
            row["oscillating"] == [0, 0] and not row["unsettled_hold_fallbacks"]
            for row in rows
        )
        if mode != "unnormalized":
            ticks = [fmean(row["mean_ticks"][i] for row in rows) for i in range(2)]
            assert f"`{ticks[0]:.2f} / {ticks[1]:.2f}`" in settling
    text = claim("Almeida–Pineda fixed-point adjoint iteration")
    assert (
        "`32/32` times without numerical blow-up" in text
        and "does not establish a condition number" in text
    )
    for net, qualifier in [("nn1", "near zero"), ("nn2", "mildly negative")]:
        records = [seed[net] for seed in results["almeida_pineda_summary"].values()]
        assert all(r["samples"] == r["converged"] == 32 for r in records)
        values = ", ".join(f"${r['mean_cosine']:+.4f}$" for r in records)
        assert f"{qualifier} for `{net.upper()}` ({values})" in text


def test_round_20_fills_and_paired_tests():
    results = load(R20 / "results20.json")
    close = load(ROOT / "research/round-17-policy/test17.json")["strategies"]
    alarm = close["Joint OR-Alarm Model"]
    text = claim("**Failure 2: Economic underperformance")
    assert (
        rf"passive Bitcoin (\${results['passive']['BTC']['end']:,.0f} at 9:30 a.m. fills; \${close['Always Bitcoin']['final']:,.0f} at close fills)"
        in text
    )
    assert (
        rf"200-session moving average (\${results['ma200']['end']:,.0f} at 9:30 a.m. fills)"
        in text
    )
    assert (
        rf"Round-10 joint alarm (\${alarm['mean_later']:,.0f} Round 17 0–5d close-ledger mean; \${alarm['final']:,.0f} at lag zero)"
        in text
    )
    seed = load(R20 / "ablation20.json")["02"]
    for key in ("full", "naive"):
        assert rf"\${seed[key]['end']:,.0f}" in text
    shifts = [
        s["shift_vs_naive"] for s in load(R20 / "controls20.json")["by_seed"].values()
    ]
    values = ", ".join(f"{row['p']:.4f}" for row in shifts)
    assert all(row["holm_p"] == 1 for row in shifts)
    assert f"raw $p = {values}$ (all Holm `1.0000`)" in text
    assert "paired tests left the advantage unresolved" in text


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


def test_composite_warning_variants():
    """Replay the appendix grid, including the Rust evaluation's original cell."""
    inputs = ROOT / "paper/figures/inputs"
    indicators = read_csv(inputs / "early-warning-indicators.csv")
    daily = [r for r in indicators if r["record_type"] == "daily"]
    hindcast = read_csv(inputs / "hindcast-daily-summary.csv")
    assert [r["date_or_label"] for r in daily] == [r["date_utc"] for r in hindcast]
    policy = load(ROOT / "configuration/backtest-policy.json")["early_warning"]
    scenario = load(ROOT / "configuration/ex-ante-bitcoin-20260217.json")[
        "engine5_liquidity_cascade"
    ]
    covenant = scenario["corporate_treasuries"][0]["covenant_mnav_threshold"]
    parity = policy["mnav_parity_warning_threshold"]
    window = int(scenario["etf_momentum_window_days"])
    horizon = policy["composite_forward_horizon_days"]

    # Include the pre-window closes for the first momentum and daily returns.
    history = load(ROOT / "data/btc-spot-and-ai-index-daily-2023-20260217.json")[
        "daily_observations"
    ]
    prices = [r["btc_close_usd"] for r in history[-window:]]
    prices.extend(float(r["realized_spot_btc_usd"]) for r in hindcast)
    drops = [
        math.log(prices[t] / prices[t - 1])
        <= -policy["acute_btc_daily_drop_log_threshold"]
        for t in range(window, len(prices))
    ]
    assert drops == [r["acute_btc_drop_event"] == "true" for r in daily]
    # The origin itself never counts. Omit the right-censored tail entirely.
    outcomes = [
        any(drops[i + 1 : i + horizon + 1]) for i in range(len(daily) - horizon)
    ]
    events = sum(outcomes)
    nonevents = len(outcomes) - events
    assert (events, nonevents) == (38, 249)
    phi = [float(r["p2_phi"]) for r in daily]
    skills, false_shares = [], []
    for cutoff, carry, days in product((covenant, parity), (False, True), (1, 3, 5, 7)):
        etf = basis = treasury = False
        warnings = []
        for i, row in enumerate(daily):
            # Only carry the last observation of each channel, not their union.
            if not carry:
                etf = basis = treasury = False
            if row["etf_net_flow_btc"]:
                momentum = -math.log(prices[i + window] / prices[i])
                etf = momentum >= policy["etf_negative_momentum_warning_threshold"]
            if row["cme_basis_annual_pct"]:
                basis = (
                    float(row["cme_basis_annual_pct"])
                    < scenario["basis_hurdle_annual_pct"]
                )
            if row["treasury_gross_mnav"]:
                treasury = float(row["treasury_gross_mnav"]) < cutoff
            p1 = (
                float(row["p1_sub_marginal_share"])
                >= policy["min_sub_marginal_fleet_share_warning"]
            )
            p2 = (
                fmean(phi[max(0, i + 1 - days) : i + 1])
                <= policy["daily_phi_dilation_warning_threshold"]
            )
            p3 = etf or basis or treasury
            warnings.append(
                sum((p1, p2, p3)) >= policy["composite_min_active_pillars_warning"]
            )
        pairs = list(zip(warnings[:-horizon], outcomes, strict=True))
        hits = sum(warn and event for warn, event in pairs)
        false = sum(warn and not event for warn, event in pairs)
        skill = hits / events - false / nonevents
        if (cutoff, carry, days) == (covenant, False, 1):
            assert warnings == [r["composite_warning_active"] == "true" for r in daily]
            baseline = next(
                r
                for r in indicators
                if r["date_or_label"] == "composite_forward_horizon"
            )
            assert (
                (hits, false) == (int(baseline["tp"]), int(baseline["fp"])) == (6, 18)
            )
            assert skill == pytest.approx(float(baseline["hk_skill_score"]))
        skills.append(skill)
        false_shares.append(false / (hits + false))
    assert len(skills) == 16
    assert (round(min(skills), 2), round(max(skills), 2)) == (0.07, 0.17)
    text = claim("**Other versions of the composite:")
    assert f"`{len(skills)}` combinations" in text
    assert f"skill ranged from `{min(skills):.2f}` to `{max(skills):.2f}`" in text
    assert f"`{min(false_shares):.0%}` to `{max(false_shares):.0%}`" in text


def test_retracted_claims_are_absent():
    text = PAPER.lower()
    for phrase in (
        "made the largest fall smaller in every variant we tried",
        "outperformed our price-only crash networks",
        "neither beat its shifted positions",
        "at least 0.25 for both",
        r"without them, one of our strategies made \$18 million",
        "171 were delisted",
        "out-of-sample scorecard",
        "pre-registered",
        "best of twelve neural networks",
        "by at least half of the share return",
        "six older strategies without a network",
        "the four networks meeting bitcoin wealth and timing criteria",
        "all six historical evaluations independently verified",
        "financial precondition failure",
        "every neural architecture tested through round 19",
        "pure constant-sum normalization lacked a smooth low-drive contraction",
        "comfortably",
        "proving that the equilibrium jacobian",
        "hovered near zero under saturating divisive normalization",
        "skill then lies between `0.07` and `0.15`",
    ):
        assert phrase not in text


COIN_PAGES = ("VISION.html", "research/README.md")


def coin_values():
    """The three end values of the best coin strategy, as the public pages print them."""
    fair = load(R11 / "fair11.json")
    five, traded, everything = (
        fair[f"Best coin, {group}"]["later"][0]
        for group in ("five survivors", "all still traded", "all coins")
    )
    return f"${five / 1e6:.0f} million", f"${traded:,.0f}", f"${everything:,.0f}"


def names_amount(text, amount):
    return re.search(rf"{re.escape(amount)}(?!\d|[,.]\d)", text) is not None


def coin_lines_without_middle_value(page):
    five, traded, everything = coin_values()
    return [
        line
        for line in page.splitlines()
        if names_amount(line, five)
        and names_amount(line, everything)
        and not names_amount(line, traded)
    ]


@pytest.mark.parametrize("name", COIN_PAGES)
def test_public_pages_give_all_three_coin_values(name):
    page = (ROOT / name).read_text(encoding="utf-8")
    assert any(
        all(names_amount(line, value) for value in coin_values())
        for line in page.splitlines()
    )
    assert not coin_lines_without_middle_value(page)


@pytest.mark.parametrize(
    "old",
    [
        "adding failed coins turned an earlier $18 million five-coin backtest into $49),",
        "a strategy that had made $18 million with five large coins ends at $49.",
    ],
)
def test_coin_values_without_the_middle_step_are_rejected(old):
    assert coin_values() == ("$18 million", "$1,786", "$49")
    assert coin_lines_without_middle_value(old) == [old]


def test_random_strategy_count_is_qualified_by_held_shares():
    lines = (ROOT / "research/README.md").read_text(encoding="utf-8").splitlines()
    [line] = [line for line in lines if "four of 17 strategies beat random" in line]
    assert "same average share of Bitcoin" in line
    assert "only the boosted trees pass" in line
    assert "(checks/share-matched-null.py)" in line


def test_early_forecast_input_hashes():
    forecasts = ROOT / "forecasts"
    for day in range(22, 27):
        record = load(forecasts / f"live/2026-12-{day}.json")
        assert re.fullmatch("[0-9a-f]{64}", record["input_sha256"])
        assert ("volume_sha256" in record) == (day >= 23)
        if day >= 23:
            assert re.fullmatch("[0-9a-f]{64}", record["volume_sha256"])
    text = (forecasts / "README.md").read_text(encoding="utf-8")
    assert (
        "The five files named for December 22–26, 2026 (`forecasts/live/2026-12-22.json` "
        "through `forecasts/live/2026-12-26.json`) contain `input_sha256` for the full price, "
        "difficulty, block-height and fee histories. Those for December 23–26 also contain "
        "`volume_sha256` for the full volume series. We did not archive those series."
    ) in text


def test_coin_history_eligibility():
    evaluation = (R11 / "eval11.txt").read_text(encoding="utf-8")
    fair = (R11 / "fair11.txt").read_text(encoding="utf-8")
    without = int(re.search(r"with a year and more (\d+)", evaluation)[1])
    including = int(re.search(r"ever since 2020: (\d+)", fair)[1])
    assert without + 5 == including == 551
    assert (
        f"{without} histories reached one year of prices ({including} with the five earlier coins)."
        in claim("**Both leads disappeared.**")
    )


def test_literature_selection_accounts_for_lower_ranks():
    unique, scope, collisions, lower, included = figures.literature_flow()
    assert unique == included + collisions + scope + lower == 2628
    text = claim("The search returned")
    for phrase in (
        f"{unique:,} of them unique",
        f"{included:,}",
        f"{collisions} off-domain keyword collisions",
        f"{scope} initial scope exclusions",
        f"and {lower:,} candidates of lower rank were not selected",
    ):
        assert phrase in text


def _swing_aucs(row):
    result = load(ROOT / row["source_artifact_path"])
    plan = (ROOT / row["plan_reference"]).read_text(encoding="utf-8")
    test = result["hypothesis_tests"]["primary_tests"][0]
    assert row["target_or_task"] == test["id"] == "P1_Q1_large_swing_H30_bits_vs_har"
    assert row["model_name"] == result["locked_primary_architecture"]
    assert (
        row["benchmark_comparator"] == "HAR"
        and "HAR_LINEAR" in row["primary_metric_name"]
    )
    assert re.search(
        r"`HAR_LINEAR`: .*swing regression .*L2 logistic regression for Q1", plan
    )
    models = result["metrics"]["q1"]["H30"]["1p5_sigma"]["models"]
    assert models["HAR_LINEAR"]["auc"] == test["har_auc"]
    assert models[row["model_name"]]["auc"] == test["locked_auc"]
    return test["har_auc"], test["locked_auc"]


def _allocation_aucs(endpoint, excursion):
    result = load(ROOT / endpoint["source_artifact_path"])
    plan = (ROOT / endpoint["plan_reference"]).read_text(encoding="utf-8")
    assert "RIDGE_RELATIVE (L2 linear multi-horizon model)" in plan
    locked = result["locked_primary"]
    w, h = locked["W"], locked["H"]
    net = result["models_holdout"][locked["arch"]]["forecast"]
    family = result["primary_hypothesis_family"]
    tests = {test["id"]: test for test in family["tests"]}
    assert tests["T2"]["p_holm"] >= tests["T2"]["p_raw"] > family["alpha"]
    ridge = {}
    for row, key, mode, metric in (
        (endpoint, "T1", "endpoint", "mean_pairwise_auc"),
        (excursion, "T2", "excursion", "mean_excursion_auc"),
    ):
        assert row["target_or_task"] == key
        assert row["source_artifact_path"] == endpoint["source_artifact_path"]
        assert row["plan_reference"] == endpoint["plan_reference"]
        assert row["model_name"] == f"{locked['arch']}(W={w},H={h})"
        assert row["benchmark_comparator"] == f"RIDGE_RELATIVE({w},{h})"
        assert re.search(
            rf"{key}: .*{mode}.*ROC-AUC .* > RIDGE_RELATIVE", plan, re.IGNORECASE
        )
        cell = result[f"grid_wx_h_holdout_ridge_{mode}"][f"W{w}_H{h}"]
        assert cell["target_mode"] == mode
        ridge[mode] = cell["forecast"]
        obs = tests[key]["details"]
        assert net[metric] == obs["obs_a"] == float(row["model_metric_value"])
        assert (
            ridge[mode][metric] == obs["obs_b"] == float(row["benchmark_metric_value"])
        )
    return (
        ridge["endpoint"]["mean_pairwise_auc"],
        net["mean_pairwise_auc"],
        net["mean_excursion_auc"],
        ridge["excursion"]["mean_excursion_auc"],
        ridge["endpoint"]["mean_excursion_auc"],
    )


def test_network_comparators_and_auc_targets():
    rows = {r["entry_id"]: r for r in read_csv(SUPP / "all-models-master.csv")}
    logistic, tdnn = _swing_aucs(rows["S19-01"])
    ridge, network, path, second, first = _allocation_aucs(
        rows["S21-01"], rows["S21-02"]
    )
    assert logistic > tdnn and ridge > network and first > path > second
    assert (
        "In Round 16, a logistic regression on swing inputs ranked large swings better "
        f"than the network ({logistic:.3f} versus {tdnn:.3f}). In Round 18, the matched "
        f"linear Ridge for the endpoint led on the endpoint AUC ({ridge:.3f} versus {network:.3f}). "
        "On the path-excursion AUC, the network was ahead of a second Ridge that was fitted "
        f"to this target ({path:.3f} versus {second:.3f}, not significant), but behind the first one ({first:.3f})."
    ) in claim("**3. Convolutions, classic and dilated time-delay networks")


def test_sealed_and_corrected_collapse_shares():
    cells = load(ROOT / "research/round-14-simrepair/remediated_ablation14.json")[
        "cells"
    ]

    def shares(key):
        cell = cells[key]
        sealed = cell["pre_remediation_all_disabled_collapse"]
        corrected = cell["estimands"]["hashrate_survival_exceedance"][
            "all_disabled_mean"
        ]
        # Round 15.625% up, as in the original table.
        return [
            f"{(Decimal(v) * 100).quantize(Decimal('0.01'), ROUND_HALF_UP)}%"
            for v in (sealed, corrected)
        ]

    base, corrected = shares("baseline-1024")
    old, etf = shares("etf-only-1024")
    same, both = shares("both-1024")
    assert old == same and shares("both-10000") == [old, both]
    text = (ROOT / "research/KNOWN-ISSUES.md").read_text(encoding="utf-8")
    [issue] = [line for line in text.splitlines() if line.startswith("| 136 |")]
    assert (
        f"all_disabled network collapse drops from {base} to {old} "
        f"(sealed runs; corrected: {corrected} to {etf} or {both})"
    ) in issue.replace("`", "")


def test_round19_second_program_record():
    checker = ROOT / "research/checks/round-19-second-program/recalc19.py"
    report = load(checker.with_suffix(".json"))
    assert checker.is_file() and "partial" not in report
    seals = (R19 / "HASHES.txt").read_text(encoding="utf-8").splitlines()
    assert report["seals"] == len(seals) == 16
    assert (
        report["verdicts"]["registered"].keys()
        == load(R19 / "test19.json")["verdicts"]["primary_family"].keys()
    )
    text = (R19 / "README.md").read_text(encoding="utf-8").replace("**", "")
    assert "No second program has checked" not in text
    assert (
        "A second program later checked this round from the sealed files. "
        "It does not show when choices were made."
    ) in text


def test_round15_atlas_member_checks():
    with figures.mpl.rc_context():
        atlas = runpy.run_path(str(ROOT / "paper/figures/build_atlas.py"))
    source = atlas["load_empirical_sources"]()
    check = atlas["starting_states"]
    check(source)
    groups = source["info15"]["last"]["test"]
    assert set(groups) == {
        "HYPERNET",
        "FASTWEIGHT",
        "MORPHACT",
        "MODULAR_SPLIT",
        "SELFSURGERY",
    }
    for design, members in groups.items():
        assert len(members) == 12
        checked = {0}
        if design == "MODULAR_SPLIT":
            checked = set(range(len(members)))
        elif design == "SELFSURGERY":
            checked = {
                i
                for i, member in enumerate(members)
                if not any(event["reset"] for event in member["history"])
            }
            assert len(checked) == 1
        for i, member in enumerate(members):
            for key in ("allocated_parameters", "hidden"):
                with (
                    patch.dict(member, {key: member[key] + 1}),
                    pytest.raises(AssertionError),
                ):
                    check(source)
            # Reverse just this member's trained weights in memory, keeping shape and size.
            flipped = [(a, b, -v) for a, b, v in member["hub_graph"]]
            with (
                patch.dict(member, hub_graph=flipped),
                pytest.raises(AssertionError) if i in checked else nullcontext(),
            ):
                check(source)
    text = (ROOT / "paper/figures/README.md").read_text(encoding="utf-8")
    assert (
        "Sizes and widths are compared for all 12 members. Trained weights are compared "
        "for the first member of three designs, for all members of the modular design, "
        "and only for the one member of the self-surgery design without a reset."
    ) in text


def _check_round15_commit(digest):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT)

    folder = "research/round-15-selfmod"
    seal = "591e2da"
    assert (
        hashlib.sha256(git("show", f"{seal}:{folder}/PLAN.txt")).hexdigest() == digest
    )
    assert git("show", f"{seal}:{folder}/HASHES.txt").decode().split() == [
        digest,
        "PLAN.txt",
    ]
    added = git(
        "log", "--reverse", "--format=%H", "--diff-filter=A", "--", f"{folder}/*.json"
    )
    first = added.decode().splitlines()[0]
    assert not first.startswith(seal) and first.startswith("28aa2ef")
    git("merge-base", "--is-ancestor", seal, first)
    seal_author, seal_commit = (
        git("show", "-s", "--format=%ai|%ci", seal).decode().strip().split("|")
    )
    first_author, first_commit = (
        git("show", "-s", "--format=%ai|%ci", first).decode().strip().split("|")
    )
    assert "02:30:53" in seal_author and "11:49:46" in seal_commit
    assert "02:33:25" in first_author and "11:49:46" in first_commit
    assert seal_author < first_author and seal_commit == first_commit


def _check_round19_seal(digest, changed):
    # The published PLAN.txt has a role instead of a name. The original hash
    # belongs to the two run reports, not the current first line of HASHES.txt.
    published = hashlib.sha256((R19 / "PLAN.txt").read_bytes()).hexdigest()
    assert published != digest and published[:8] in changed
    assert (R19 / "HASHES.txt").read_text(encoding="utf-8").splitlines()[0].split() == [
        published,
        "PLAN.txt",
    ]
    for stem in ("val19", "test19"):
        program = (R19 / f"{stem}.py").read_text(encoding="utf-8")
        assert program.index("plan_sha = verify_plan_seal()") < program.index(
            "load_multi_asset_bundle("
        )
        assert '"plan_sha256": plan_sha,' in program
        assert load(R19 / f"{stem}.json")["plan_sha256"] == digest


def test_round19_guard_rejects_changed_plan(tmp_path):
    # Keep the loader's warning, environment and bytecode settings local.
    with (
        warnings.catch_warnings(),
        patch.dict(os.environ),
        patch.object(sys, "dont_write_bytecode", True),
    ):
        verify = runpy.run_path(str(R19 / "data19.py"))["verify_plan_seal"]
    assert verify() == hashlib.sha256((R19 / "PLAN.txt").read_bytes()).hexdigest()
    (tmp_path / "HASHES.txt").write_bytes((R19 / "HASHES.txt").read_bytes())
    (tmp_path / "PLAN.txt").write_bytes((R19 / "PLAN.txt").read_bytes() + b"\n")
    with pytest.raises(RuntimeError, match="PLAN.txt SHA-256 mismatch"):
        verify(tmp_path)


def plan_test_counts(plans):
    """Join Table 1 to main tests, not to all runs or only to rows labeled 'test'."""
    counts = Counter(
        row["plan_reference"].removeprefix("research/")
        for row in read_csv(SUPP / "all-models-master.csv")
        if row["rule_origin"] in {"plan", "catalog"}
    )
    missing = {}
    seen = set()
    for line in plans.split("**Table 1.**", 1)[1].splitlines():
        if not line.startswith("| "):
            continue
        label, digest, logged, _, changed = line.strip("| ").split(" | ")
        link = re.search(r"\]\(([^)]+)\)", label)
        if not link or link[1] not in counts:
            continue
        plan = link[1]
        seen.add(plan)
        if re.fullmatch(r"(?:\d{4}-\d{2}-\d{2} )?\d{2}:\d{2}(?::\d{2})?", logged):
            continue
        digest = digest.strip("`")
        if (
            plan == "round-15-selfmod/PLAN.txt"
            and "committed with its hash in `591e2da`" in logged
            and "author time 02:30:53, before `28aa2ef` at 02:33:25" in logged
            and "rewritten commit time 11:49:46" in logged
            and "published history alone does not show the order" in logged
        ):
            _check_round15_commit(digest)
        elif (
            plan == "round-19-selforg/PLAN.txt"
            and "refuses to run unless the plan matches the stored hash" in logged
            and "`plan_sha256`" in logged
        ):
            _check_round19_seal(digest, changed)
        else:
            # Neither a file date nor an undated seal proves pre-run hashing.
            missing[plan] = counts[plan]
    # S01 uses the backtest policy, not one of the plans in Table 1.
    assert counts.keys() - seen == {"configuration/backtest-policy.json"}
    assert counts["configuration/backtest-policy.json"] == 12
    return missing, counts.total()


def plan_hash_disclosure():
    missing, total = plan_test_counts(PLANS.read_text(encoding="utf-8"))
    assert missing == {
        "first-comparison/PLAN.txt": 37,
        "round-1/PLAN.txt": 12,
        "round-18-horizons/PLAN.txt": 6,
        "round-20-coupled-rust/PLAN.txt": 9,
    }
    assert (sum(missing.values()), total) == (64, 338)
    return (
        "Plans were written before each run. None was deposited in an external public registry, "
        "and only our own records show the order. For four plans with main tests we have no "
        "record that a hash existed before the run: the first comparison "
        f"({missing['first-comparison/PLAN.txt']} main tests), the development part of Round 1 "
        f"({missing['round-1/PLAN.txt']}), Round 18 ({missing['round-18-horizons/PLAN.txt']}), "
        f"and Round 20 ({missing['round-20-coupled-rust/PLAN.txt']}), together {sum(missing.values())} of {total}."
    )


def plan_hash_statement_is_qualified(text, disclosure):
    return disclosure in text and not re.search(
        r"written and hashed locally before|two early (?:ones|exceptions)|together 49 of 338",
        text,
    )


def plan_hash_statements():
    supplementary = (ROOT / "supplementary/README.md").read_text(encoding="utf-8")
    [catalog_line] = [
        line
        for line in supplementary.splitlines()
        if "main tests planned before the run across" in line
    ]
    return {
        "paper": claim("@tbl-neural-rounds summarizes all six"),
        "limitations": claim("**Nobody else can verify the order of our work.**"),
        "plans": PLANS.read_text(encoding="utf-8")
        .split("## 1. ")[1]
        .split("## 2. ")[0],
        "zenodo": load(ROOT / "paper/.zenodo.json")["description"],
        "supplementary": catalog_line,
    }


@pytest.mark.parametrize(
    "place", ["paper", "limitations", "plans", "zenodo", "supplementary"]
)
def test_plan_hash_statements_name_all_exceptions(place):
    text = plan_hash_statements()[place]
    assert plan_hash_statement_is_qualified(text, plan_hash_disclosure()), place
    if place != "limitations":
        assert (
            "The simple rules for the 12 comparisons in S01 were fixed after the first forecast."
            in text.replace("`", "")
        )


def test_undated_seals_alone_do_not_count_as_pre_run_evidence():
    table = PLANS.read_text(encoding="utf-8")
    unverified = re.sub(
        r"Not logged; [^|]+ \|", "Not logged; sealed in `HASHES.txt` |", table
    )
    missing, _ = plan_test_counts(unverified)
    assert missing["round-15-selfmod/PLAN.txt"] == 4
    assert missing["round-19-selforg/PLAN.txt"] == 7


def _check_round7_selection(source):
    # Isolate the sealed function, not the training script's imports or driver.
    (node,) = (
        n
        for n in ast.parse(source).body
        if isinstance(n, ast.FunctionDef) and n.name == "reliable"
    )
    dates = pd.date_range("2015-01-01", periods=501)
    v = np.tile([-1.0, 1.0], 251)[: len(dates)]
    features = pd.DataFrame(
        {name: v.copy() for name in ("four", "three", "mixed", "two")}, index=dates
    )
    # Each part has 125 rows. Leave fewer than 60 observations in missing parts.
    features.iloc[:100, 1:] = np.nan
    features.iloc[125:225, 3] = np.nan
    features.iloc[375:500, 2] *= -1

    def scale(x, train, test):
        return np.nan_to_num(x[train]), x[test], np.ones(x.shape[1], dtype=bool)

    scope = {
        "np": np,
        "FIRST": dates[500],
        "r": SimpleNamespace(ix=lambda p, day: p.index.get_loc(day)),
        "m7": SimpleNamespace(ALL7=["test"]),
        "cols": lambda frame, group: frame.columns,
        "target": lambda p, drift: (v, np.arange(len(p)) + 1, None),
        "m6": SimpleNamespace(scale=scale),
    }
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(RUN7), "exec"), scope)  # noqa: S102 - sealed reliable function only
    for opts, expected in (({}, ["+four", "+three"]), ({"need": 4}, ["+four"])):
        _, kept = scope["reliable"](features, features, 0, **opts)
        assert kept == {str(dates[500].date()): expected}


def test_round7_reliable_missing_period():
    source = RUN7.read_text(encoding="utf-8")
    _check_round7_selection(source)
    with pytest.raises(AssertionError):
        _check_round7_selection(source.replace("have >= need", "have >= parts"))


def _catalog_rules():
    summary = load(SUPP / "supplementary-manifest.json")["primary_tests_summary"]
    rules = []
    for key in (
        "catalog_baseline",
        "excluding_posthoc_s01",
        "dual_null_s12",
        "restoring_original_s07_plan_rule",
    ):
        row = summary["counts_by_rule"][key]
        passed, total = row["passed_count"], row["primary_tests_count"]
        rate = f"{passed / total:.2%}"
        assert rate == f"{row['pass_rate_pct']:.2f}%"
        rules.append((str(passed), str(total), rate))
    return rules


def _check_catalog(place, text):
    expected = _catalog_rules()
    base, total, rate = expected[0]
    text = text.replace("`", "")
    if place == "paper":
        assert (
            re.findall(
                r"\b(\d+) of (\d+)(?: main tests planned before the run)? \(([\d.]+%)\)",
                text,
            )
            == expected
        )
    elif place == "zenodo":
        # The short deposit description prints the baseline rate only; the
        # other three ratios must still imply the manifest's exact rates.
        assert f" {base} of {total} main tests [{rate}] met the catalog rule" in text
        ratios = re.findall(
            r"\b(\d+)/(\d+) (?=excluding S01|under dual-null S12|restoring the within-family S07)",
            text,
        )
        assert [(a, b, f"{int(a) / int(b):.2%}") for a, b in ratios] == expected[1:]
    else:
        assert (
            f"Of {total} main tests planned before the run across 23 stages, {base} met the catalog rule ({rate})"
            in text
        )
        assert re.findall(r"\| (\d+) / (\d+) \| ([\d.]+%) \|", text) == expected
        assert f"| **{total}** | **{base}** |" in text


@pytest.mark.parametrize("place", ["paper", "zenodo", "supplementary"])
def test_catalog_rule_claims_and_mutations(place):
    text = (
        plan_hash_statements()[place]
        if place != "supplementary"
        else (SUPP / "README.md").read_text(encoding="utf-8")
    )
    _check_catalog(place, text)
    for token in {field for row in _catalog_rules() for field in row}:
        if place == "zenodo" and token.endswith("%") and token not in text:
            continue
        with pytest.raises(AssertionError):
            _check_catalog(
                place,
                re.sub(
                    rf"(?<!\d){re.escape(token)}(?!\d)",
                    "99.99%" if token.endswith("%") else "999",
                    text,
                ),
            )


def test_workbook_serializer_with_lxml_available(tmp_path):
    # openpyxl probes LXML_VERSION even when its lxml serializer is disabled.
    package = tmp_path / "lxml"
    package.mkdir()
    (package / "__init__.py").touch()
    (package / "etree.py").write_text(
        'import os\nif os.environ.get("OPENPYXL_LXML") != "False":\n'
        '    raise RuntimeError("lxml imported despite guard")\nLXML_VERSION = (6, 0, 0, 0)\n'
    )
    source = (SUPP / "build_supplementary.py").read_text(encoding="utf-8")
    probe = tmp_path / "probe.py"

    def run(script):
        probe.write_text(
            script.partition("\nSUPP_DIR =")[0]
            + '\nassert "lxml.etree" in sys.modules\nassert_stdlib_openpyxl_serializer()\n',
            encoding="utf-8",
        )
        return subprocess.run(
            [
                "uv",
                "run",
                "--no-project",
                "--python",
                sys.executable,
                "--with-requirements",
                "requirements.lock",
                "python",
                "-B",
                probe,
            ],
            cwd=SUPP,
            check=False,
            text=True,
            capture_output=True,
            env={**os.environ, "PYTHONPATH": str(tmp_path), "OPENPYXL_LXML": "True"},
        )

    result = run(source)
    assert result.returncode == 0, result.stderr
    broken = run(source.replace('os.environ["OPENPYXL_LXML"] = "False"', ""))
    assert (
        broken.returncode != 0
        and "RuntimeError: lxml imported despite guard" in broken.stderr
    )


@pytest.mark.parametrize(
    "old",
    [
        "(plans were written and hashed locally before each run rather than deposited in an external public registry;",
        "whose plans were written and hashed locally before each run (not deposited in an external public registry;",
        "Each round's plan was written and hashed locally before its test run rather than deposited in an external public registry",
    ],
)
def test_blanket_plan_hash_statement_is_rejected(old):
    disclosure = plan_hash_disclosure()
    assert not plan_hash_statement_is_qualified(old + disclosure, disclosure)


# Retracted words on active pages, including the complete manuscript and
# literature/. Left out: review records, change logs, the issue record, frozen
# acceptance pages, scratch data, and every file that a HASHES*.txt log seals.
RETRACTED = re.compile(
    r"pre[-‑ ]?(?:register|registration)|out[-‑ ]of[-‑ ]sample", re.IGNORECASE
)
SKIPPED_DIRS = {
    ".eggs",
    ".git",
    ".obsidian",
    ".pytest_cache",
    ".quarto",
    ".ruff_cache",
    ".venv",
    "__pycache__",
    "build",
    "dist",
    "node_modules",
    "reviews",
    "scratch",
    "target",
}
SKIPPED_SUBTREES = {
    "literature/downloads",
    "research/strategy-live/root",
}
SKIPPED_FILES = {"CHANGELOG.md", "KNOWN-ISSUES.md"}
# Tightly scoped phrases in a statistical sense, verbatim external paper titles,
# or untouched post-M3 / international holdout references.
ALLOWED_PHRASES = {
    "concept/CONCEPT.md": ("prospective out-of-sample claims",),
    "concept/PRIOR-ART-EVALUATION.md": ("independent out-of-sample realizations",),
    "docs/MILESTONES.md": ("fresh out-of-sample discipline",),
    "literature/README.md": (
        "The anatomy of out-of-sample forecasting accuracy",
        "Out-of-sample comparison of copula specifications in multivariate density forecasts",
        "Choice of Sample Split in Out-of-Sample Forecast Evaluation",
        "Equivalence Between Out-of-Sample Forecast Comparisons and Wald Statistics",
        "Campbell’s Law Explains the Replication Crisis: Pre-Registration Badges Are History Repeating",
    ),
    "literature/borup-2022-anatomy-out-sample.md": (
        "The anatomy of out-of-sample forecasting accuracy",
    ),
    "literature/diebold-1995-comparing-predictive-accuracy.md": (
        "asymptotic test for comparing out-of-sample predictive accuracy",
    ),
    "literature/diks-2010-out-sample-comparison.md": (
        "Out-of-sample comparison of copula specifications in multivariate density forecasts",
    ),
    "literature/giacomini-2006-tests-conditional-predictive.md": (
        "point-in-time out-of-sample forecast comparison under finite estimation windows",
    ),
    "literature/hansen-2012-choice-sample-split.md": (
        "Choice of Sample Split in Out-of-Sample Forecast Evaluation",
    ),
    "literature/hansen-2015-equivalence-out-sample.md": (
        "Equivalence Between Out-of-Sample Forecast Comparisons and Wald Statistics",
    ),
    "literature/klonsky-2024-campbell-law-explains.md": (
        "Campbell’s Law Explains the Replication Crisis: Pre-Registration Badges Are History Repeating",
        r"Campbell\u2019s Law Explains the Replication Crisis: Pre-Registration Badges Are History Repeating",
    ),
    "paper/paper.qmd": (
        "lowered out-of-sample accuracy on 12 untouched countries",
        "only out-of-sample prices can confirm this",
        "while its out-of-sample error blows up",
        "**Test out of sample, including delisted assets.**",
        "**Out of sample.** Tested on data that played no part in building the model.",
        "not blind out-of-sample evidence",
        "strictly on sequential out-of-sample predictive surprise",
        "To test out-of-sample generalization without retuning any post-February parameter",
    ),
    "research/checks/round-13-second-program/README.md": ("lowers out-of-sample AUC",),
    "research/round-20-coupled-rust/README.md": ("not blind out-of-sample evidence",),
}
FIGURE_2 = "paper/figures/fig2-table3-scorecard-comparison.svg"


def sealed_files(root=ROOT):
    sealed = set()
    research_dir = root / "research"
    if not research_dir.is_dir():
        return sealed
    for log in research_dir.rglob("HASHES*.txt"):
        for name in re.findall(
            r"\b[0-9a-f]{64}\s+(\S+)", log.read_text(encoding="utf-8")
        ):
            sealed.add((log.parent / name).resolve())
    return sealed


def active_pages(root=ROOT):
    sealed = sealed_files(root)
    for directory, subdirectories, files in os.walk(root):
        rel_dir = Path(directory).relative_to(root).as_posix()
        prefix = "" if rel_dir == "." else f"{rel_dir}/"
        subdirectories[:] = sorted(
            d
            for d in set(subdirectories) - SKIPPED_DIRS
            if not d.startswith("mutants.out")
            and not d.endswith(".egg-info")
            and f"{prefix}{d}" not in SKIPPED_SUBTREES
        )
        for file in sorted(files):
            path = Path(directory) / file
            name = path.relative_to(root).as_posix()
            if (
                path.suffix in (".md", ".html", ".qmd")
                and file not in SKIPPED_FILES
                and not name.endswith("open-items/OVERVIEW.md")
                and not re.fullmatch(r"docs/showcase/M[0-4]\.html", name)
                and path.resolve() not in sealed
            ):
                yield name


def retracted_words(name, text):
    for phrase in ALLOWED_PHRASES.get(name, ()):
        text = text.replace(phrase, "")
    return RETRACTED.findall(text)


def _retracted_svg_words(name, data):
    """Read native text (including tspans) and Matplotlib's outlined text labels."""
    from html import unescape
    from xml.etree import ElementTree as ET

    root = ET.fromstring(
        data, parser=ET.XMLParser(target=ET.TreeBuilder(insert_comments=True))
    )
    labels = ["".join(el.itertext()).strip() for el in root.findall(".//{*}text")]
    labels.extend(
        unescape(child.text.strip())
        for group in root.findall(".//{*}g")
        if group.get("id", "").startswith("text_")
        for child in group
        if child.tag == ET.Comment
    )
    assert labels, name
    # The methods map pairs this general rule with "Other markets, failed coins".
    if (
        name == "paper/figures/study-45-atlas.svg"
        and "out-of-sample & delisted" in labels
    ):
        labels.remove("out-of-sample & delisted")
    return retracted_words(name, "\n".join(labels))


def test_only_accepted_showcase_editions_skip_word_scan(tmp_path):
    pages = tmp_path / "docs/showcase"
    pages.mkdir(parents=True)
    for number in range(6):
        (pages / f"M{number}.html").touch()
    assert list(active_pages(tmp_path)) == ["docs/showcase/M5.html"]


def test_retracted_words_are_absent_from_active_pages():
    names = [*active_pages(), FIGURE_2, "paper/.zenodo.json"]
    assert {
        "paper/.zenodo.json",
        "BINDING-REQUIREMENTS.md",
        "VISION.html",
        "docs/MILESTONES.md",
        "docs/PROJECT-STATUS.md",
        "docs/showcase/M5.html",
        "literature/README.md",
        "literature/mnih-2015-human-level-control-dqn.md",
        "literature/gneiting-2007-strictly-proper-scoring.md",
        "paper/paper.qmd",
        "research/round-14-simrepair/README.md",
        "research/round-19-selforg/README.md",
    } <= set(names)
    assert not any(
        name.startswith(("literature/downloads/", "research/strategy-live/root/"))
        for name in names
    )
    found = {
        name: words
        for name in names
        if (words := retracted_words(name, (ROOT / name).read_text(encoding="utf-8")))
    }
    for path in sorted((ROOT / "paper/figures").glob("*.svg")):
        name = path.relative_to(ROOT).as_posix()
        if words := _retracted_svg_words(name, path.read_bytes()):
            found[name] = words
    assert not found
    assert retracted_words("paper/.zenodo.json", '{"description": "Pre-registered"}')
    for label in (
        "<text>(c) Out-of-<tspan>sample</tspan> test</text>",
        '<g id="text_1"><!-- (c) Out-of-sample test --></g>',
    ):
        assert _retracted_svg_words(
            "paper/figures/study-62-atlas.svg", f"<svg>{label}</svg>"
        ) == ["Out-of-sample"]

    with tempfile.TemporaryDirectory() as tmp:
        sim = Path(tmp)
        for rel in ("literature/README.md", "open-items/README.md"):
            target = sim / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("ok\n", encoding="utf-8")
        for rel in (
            "literature/downloads/files/archive.html",
            "research/strategy-live/root/note.md",
            "paper/.quarto/cache.html",
            ".obsidian/workspace.md",
            "open-items/OVERVIEW.md",
        ):
            target = sim / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(b"\xa0")
        assert [*active_pages(sim)] == ["literature/README.md", "open-items/README.md"]


@pytest.mark.parametrize(
    ("name", "old"),
    [
        ("VISION.html", "but failed both pre-registered 1990–2026 primary tests"),
        ("docs/MILESTONES.md", "under pre-registered temporal validation/test splits"),
        ("docs/MILESTONES.md", "All pre-registered exogenous-signal network studies"),
        ("docs/PROJECT-STATUS.md", "Table 3 out-of-sample backtest scorecard engine"),
        ("docs/PROJECT-STATUS.md", "`34` out-of-sample filings across `9` tickers"),
        (
            "paper/paper.qmd",
            "| `P09` Scoring rules & tail backtesting | 117 | Out-of-sample backtest |",
        ),
        ("paper/paper.qmd", "failing cross-coin and out-of-sample primary gates"),
        (
            "literature/gneiting-2007-strictly-proper-scoring.md",
            "supporting **M3 Out-of-Sample Backtest Harness & Early-Warning Scorecard**",
        ),
        (
            "literature/mnih-2015-human-level-control-dqn.md",
            "replay buffers mix incompatible macro regimes and fail pre-registered out-of-sample timing tests",
        ),
        (
            "literature/moody-2001-direct-reinforcement.md",
            "hysteresis smoothing cannot create out-of-sample directional timing significance",
        ),
        (
            "literature/ha-2017-hypernetworks.md",
            "context-conditioned weights overfit historical crisis signatures and fail out-of-sample validation",
        ),
        (
            "literature/jacobs-1991-adaptive-mixtures-local-experts.md",
            "gating networks overfit historical regime labels and collapse out of sample",
        ),
        (
            "literature/ba-2016-using-fast-weights.md",
            "without improving out-of-sample drawdown or timing",
        ),
        (
            "literature/fritzke-1994-growing-neural-gas.md",
            "causing prototype proliferation without out-of-sample timing gains",
        ),
        (
            "literature/liu-2025-kan-kolmogorov-arnold-networks.md",
            "yield zero out-of-sample gain over fixed-activation twins",
        ),
        (
            "literature/nie-2023-time-series-64-words-patchtst.md",
            "patched encoders fail to beat penalized linear projections out of sample.",
        ),
        (
            "literature/giebel-2026-quantitative-risk-assessment.md",
            "require out-of-sample scoring against the coupled v2.0.0 Rust engine in Milestone M3.",
        ),
        ("research/round-14-simrepair/README.md", "Pre-registered Round 14 study plan"),
        ("research/round-17-policy/README.md", "Neither pre-registered primary beat"),
        ("research/round-18-horizons/README.md", "six pre-registered primary tests"),
        ("research/round-19-selforg/README.md", "seven pre-registered architectures"),
        (FIGURE_2, "v1.2.0 vs. v2.0.0 Out-of-Sample Error &amp; Calibration"),
    ],
)
def test_retracted_words_of_the_reviewed_revision_are_found(name, old):
    assert retracted_words(name, old)


def split_coins():
    """Coins whose history the program cut, from its printed result."""
    line = (R11 / "eval11.txt").read_text(encoding="utf-8").splitlines()[1]
    assert line.startswith("cut series ")
    return sorted(set(re.findall(r"\('([A-Z0-9]+)', '\d{4}-\d\d-\d\d'", line)))


def split_statement_is_right(text):
    words = "zero one two three four five six seven eight nine ten eleven twelve"
    count = words.split()[len(split_coins())]
    return (
        f"splitting {count} coin histories where trading resumed after a pause of at "
        "least three days at a price more than three times higher or lower"
    ) in text


def test_coin_split_count_matches_the_result_file():
    assert split_coins() == sorted(
        [
            "VEN",
            "COCOS",
            "DREP",
            "LUNA",
            "SUN",
            "STRAX",
            "BTCST",
            "QUICK",
            "VIDT",
            "BNX",
        ]
    )
    program = (R11 / "storm11.py").read_text(encoding="utf-8")
    assert "(gap >= 3) & (ch > np.log(3))" in program
    text = claim("**Both leads disappeared.**")
    assert split_statement_is_right(text)
    assert "169 delistings and two pre-swap segments" in text


def test_two_split_histories_are_rejected():
    assert not split_statement_is_right(
        "Bitcoin and the five earlier coins, and splitting two token-swap histories),"
    )


R20_PREFIX_SENTENCES = (
    "At the December 31, 2019 training boundary, the committed test verifies an unchanged "
    "pre-test model SHA-256 on the synthetic series. At the 2021 and 2022 cutoffs, it "
    "verifies identical daily records on the same series."
)


def _verify_round20_prefix_claim(paper_text: str) -> None:
    matches = [
        line
        for line in paper_text.splitlines()
        if "**Checks for leakage and accounting errors.**" in line
    ]
    assert len(matches) == 1
    para = matches[0]
    # The wealth-only comparison of the assessed revision could not detect a
    # look-ahead, so its "$0.00 prefix delta" wording must not return.
    assert r"\$0.00 prefix delta and unchanged pre-test model SHA-256" not in para, (
        "claims a $0.00 prefix delta that the committed test never compared"
    )
    assert R20_PREFIX_SENTENCES in para
    assert "`standard.csv` and `proxy.csv`" in para
    assert "not archived as repository receipts" in para


def test_round_20_prefix_claim_matches_daily_record_test():
    _verify_round20_prefix_claim(PAPER)
    old_5402649_line = (
        "**Checks for leakage and accounting errors.** Truncation and post-cutoff corruption "
        "showed no dependence on observations after each tested cutoff. At the December 31, 2019 "
        r"training boundary, the committed multi-cutoff prefix test (`coupled_nn_learning.rs`) verifies \$0.00 prefix delta and unchanged pre-test model SHA-256 on the synthetic series;"
    )
    with pytest.raises(AssertionError):
        _verify_round20_prefix_claim(old_5402649_line)


def _extract_recalc20_source_pins() -> dict[str, str]:
    recalc_path = ROOT / "research/checks/round-20-second-program/recalc20.py"
    tree = ast.parse(recalc_path.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == "architecture":
            for stmt in node.body:
                if isinstance(stmt, ast.Assign) and any(
                    isinstance(t, ast.Name) and t.id == "pins" for t in stmt.targets
                ):
                    pins = ast.literal_eval(stmt.value)
                    assert len(pins) == 5 and all(
                        k.endswith(".rs") and re.fullmatch(r"[0-9a-f]{64}", v)
                        for k, v in pins.items()
                    )
                    return pins
    raise AssertionError("Failed to locate pins dict in recalc20.py architecture()")


def _git_blob_bytes(rev: str, rel_path: str) -> bytes | None:
    proc = subprocess.run(
        ["git", "show", f"{rev}:{rel_path}"],
        cwd=ROOT,
        check=False,
        capture_output=True,
    )
    return proc.stdout if proc.returncode == 0 else None


def _has_git_commit(rev: str) -> bool:
    return (
        subprocess.run(
            ["git", "cat-file", "-e", f"{rev}^{{commit}}"],
            cwd=ROOT,
            check=False,
            capture_output=True,
        ).returncode
        == 0
    )


def _verify_recalc20_readme_source_pins(readme_text: str) -> None:
    pins = _extract_recalc20_source_pins()
    src_dir = ROOT / "programs/rust/powsec-core/src"
    differing = [
        name
        for name, pinned_sha in pins.items()
        if hashlib.sha256((src_dir / name).read_bytes()).hexdigest() != pinned_sha
    ]
    if not differing:
        return
    checkout_commits = re.findall(
        r"\bgit\s+checkout\s+(?:--quiet\s+)?([0-9a-f]{7,40})\b", readme_text
    )
    assert checkout_commits, (
        f"recalc20.py pins differ from HEAD for {differing}, "
        "so README.md must document a clean-clone `git checkout <commit>` recipe"
    )
    recalc_rel = "research/checks/round-20-second-program/recalc20.py"
    sealed_recalc_sha = hashlib.sha256((ROOT / recalc_rel).read_bytes()).hexdigest()
    verified_commits = []
    for commit in dict.fromkeys(checkout_commits):
        assert _has_git_commit(commit), f"Commit {commit} not found in Git history"
        recalc_blob = _git_blob_bytes(commit, recalc_rel)
        if recalc_blob is None:
            continue
        if hashlib.sha256(recalc_blob).hexdigest() != sealed_recalc_sha:
            continue
        if all(
            (blob := _git_blob_bytes(commit, f"programs/rust/powsec-core/src/{name}"))
            is not None
            and hashlib.sha256(blob).hexdigest() == pinned_sha
            for name, pinned_sha in pins.items()
        ):
            verified_commits.append(commit)
    assert verified_commits, (
        f"No `git checkout <commit>` in README.md matches both sealed recalc20.py "
        f"and all five pinned Rust source digests ({differing})"
    )


def test_recalc20_readme_documents_verified_commit_when_sources_differ():
    readme_rel = "research/checks/round-20-second-program/README.md"
    _verify_recalc20_readme_source_pins((ROOT / readme_rel).read_text(encoding="utf-8"))
    old_5402649_readme = (
        "This independent counter-read targets Round 20 at "
        "`23037c500071939b6d983c46ab31c43ca7d4cc9b`.\n"
        'check=research/checks/round-20-second-program\npython3.14 "$check/recalc20.py" --check\n'
    )
    with pytest.raises(AssertionError):
        _verify_recalc20_readme_source_pins(old_5402649_readme)
    if _has_git_commit("5402649"):
        blob = _git_blob_bytes("5402649", readme_rel)
        assert blob is not None
        with pytest.raises(AssertionError):
            _verify_recalc20_readme_source_pins(blob.decode("utf-8"))


# Gap between a settling subject, its verb, and its object: anything inside one
# sentence. A period counts as a sentence end unless a letter or digit follows
# directly, so a file name such as `AMENDMENTS.txt` or a value such as `0.0%`
# inside a clause does not hide a claim from the patterns below. The assessed
# revision's Round 20 README stated its cause across exactly such a file name.
_R20_GAP = r"(?:[^.;\n]|\.(?=[A-Za-z0-9]))*?"

_R20_DISPROVED_CAUSE_PATTERNS = (
    re.compile(
        r"(?:normalization|layernorm|layer\s+norm|saturating\s+divisive|constant[-_\s]sum|row[-_\s]l1|"
        r"out[-_\s]of[-_\s]fold|\boof\b|coupling)"
        + _R20_GAP
        + r"\b(?:raised|raises|brought|brings|lifted|lifts|restored|restores|drove|drives|"
        r"pushed|pushes|increased|increases|caused|causes|enabled|enables|achieved|achieves|"
        r"yielded|yields|produced|produces|settled|settles|made|makes|forced|forces|ensured|ensures|"
        r"guaranteed|guarantees|allowed|allows|let|lets|"
        r"(?:was|is|were|are)\s+(?:the\s+cause|necessary|required|needed|mathematically\s+decisive))\b"
        + _R20_GAP
        + r"\b(?:settling|settled|settle|100(?:\.0)?\s*%(?!\s+of\s+(?:the\s+)?(?:simulated\s+)?paths))",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:settling|settled|settles?|100(?:\.0)?\s*%(?!\s+of\s+(?:the\s+)?(?:simulated\s+)?paths))"
        + _R20_GAP
        + r"\b(?:due\s+to|because\s+of|owing\s+to|thanks\s+to|caused\s+by)\b"
        + _R20_GAP
        + r"(?:normalization|saturating\s+divisive|out[-_\s]of[-_\s]fold|\boof\b|coupling)",
        re.IGNORECASE,
    ),
    re.compile(
        r"(?:normalization|saturating\s+divisive|out[-_\s]of[-_\s]fold|\boof\b|coupling)"
        + _R20_GAP
        + r"\b(?:is\s+why|is\s+the\s+reason)\b"
        + _R20_GAP
        + r"\bsettl",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:with|fixing"
        + _R20_GAP
        + r"with)\b"
        + _R20_GAP
        + r"(?:normalization|saturating\s+divisive|out[-_\s]of[-_\s]fold|\boof\b|coupling)"
        + _R20_GAP
        + r"\b(?:settling\s+rose|raised\s+(?:test-time\s+)?settling|achieved\s+`?100(?:\.0)?%`?\s+settling|"
        r"both\s+`?nn1`?\s+and\s+`?nn2`?\s+settled\s+on\s+`?100(?:\.0)?%`?)",
        re.IGNORECASE,
    ),
    re.compile(r"\bmathematically\s+decisive\b", re.IGNORECASE),
    re.compile(r"\bmechanistic\s+root\s+causes?\b", re.IGNORECASE),
    # The figure label derived the prototype's 0% four-tick settling from the
    # constant-sum jump at zero, which no run separates from other factors.
    re.compile(r"⇒\s*0%\s*4-tick\s+settle"),
)


def _verify_round20_settling_text(name: str, text: str, ablation: dict) -> None:
    seeds = ("01", "02", "03")
    settling_variants = (
        "full",
        "constant_sum",
        "row_l1_contraction",
        "unnormalized",
    )
    assert all(
        ablation[s][v]["settled_rate"] == [1.0, 1.0]
        and ablation[s][v]["oscillating"] == [0, 0]
        and ablation[s][v]["unsettled_hold_fallbacks"] == 0
        for s in seeds
        for v in ablation[s]
    )
    assert all("no_oof" in ablation[s] for s in seeds)
    full_ticks = fmean(
        ablation[s]["full"]["mean_ticks"][i] for s in seeds for i in (0, 1)
    )
    for other in settling_variants[1:]:
        other_ticks = fmean(
            ablation[s][other]["mean_ticks"][i] for s in seeds for i in (0, 1)
        )
        assert full_ticks < other_ticks

    norm = " ".join(text.split())
    assert EMPIRICAL_R20_SETTLING in norm, (
        f"{name} missing empirical Round 20 settling sentences"
    )
    for pattern in _R20_DISPROVED_CAUSE_PATTERNS:
        match = pattern.search(text)
        assert match is None, (
            f"{name} states disproved/untested Round 20 cause: {match.group(0)!r}"
        )

    if name == "paper/paper.qmd":
        assert text.count(EMPIRICAL_R20_SETTLING) >= 3
        [div_para] = [
            line
            for line in text.splitlines()
            if "**2. Cortical divisive normalization as competitive gain control.**"
            in line
        ]
        assert "untested explanation" in div_para
        [diag_cap] = [
            line
            for line in text.splitlines()
            if "figures/study-106-coupled-diagnostics.pdf" in line
        ]
        assert "suspected causes (untested)" in diag_cap


def _verify_round20_settling_svg(stem: str, svg_text: str) -> None:
    for pattern in _R20_DISPROVED_CAUSE_PATTERNS:
        match = pattern.search(svg_text)
        assert match is None, f"{stem} SVG contains disproved/untested cause: {match}"
    if stem == "study-105-coupled-settling":
        assert "slow settling (untested)" in svg_text
        assert "0% 4-tick settle" not in svg_text
    elif stem == "study-106-coupled-diagnostics":
        assert "SUSPECTED CAUSE (UNTESTED)" in svg_text
        assert "MECHANISTIC ROOT CAUSE" not in svg_text
    else:
        raise AssertionError(f"Unexpected SVG stem {stem}")


def _s23_csv_texts(csv_bytes: bytes, column: str) -> str:
    rows = list(csv.DictReader(csv_bytes.decode("utf-8").splitlines()))
    s23 = [r[column] for r in rows if r.get("stage_id") == "S23"]
    assert s23
    return "\n".join(s23)


def test_round_20_settling_guard_distinguishes_path_counts_from_causes():
    ablation = load(R20 / "ablation20.json")
    name = "research/README.md"
    true_claim = "With all five coupling links on, the feedback drove the hashrate to zero in 100% of paths."
    _verify_round20_settling_text(
        name, f"{EMPIRICAL_R20_SETTLING} {true_claim}", ablation
    )
    for claim in (
        "Divisive normalization is why every variant settles.",
        "Divisive normalization is the reason every variant settles.",
        "Settling reached 100% thanks to divisive normalization.",
    ):
        with pytest.raises(AssertionError, match="disproved/untested Round 20 cause"):
            _verify_round20_settling_text(
                name, f"{EMPIRICAL_R20_SETTLING} {claim}", ablation
            )


def test_round_20_settling_and_diagnostic_causes_across_all_surfaces():
    ablation = load(R20 / "ablation20.json")
    text_targets = {
        "paper/paper.qmd": PAPER,
        "research/README.md": (ROOT / "research/README.md").read_text(encoding="utf-8"),
        "research/round-20-coupled-rust/README.md": (R20 / "README.md").read_text(
            encoding="utf-8"
        ),
        "literature/carandini-2012-normalization.md": (
            ROOT / "literature/carandini-2012-normalization.md"
        ).read_text(encoding="utf-8"),
        "docs/PROJECT-STATUS.md": (ROOT / "docs/PROJECT-STATUS.md").read_text(
            encoding="utf-8"
        ),
        "supplementary/executive-summary.csv": _s23_csv_texts(
            (SUPP / "executive-summary.csv").read_bytes(), "headline_outcome"
        ),
        "supplementary/all-models-master.csv": _s23_csv_texts(
            (SUPP / "all-models-master.csv").read_bytes(), "detailed_diagnosis"
        ),
    }
    for name, content in text_targets.items():
        _verify_round20_settling_text(name, content, ablation)

    for stem in ("study-105-coupled-settling", "study-106-coupled-diagnostics"):
        svg_text = (ROOT / f"paper/figures/{stem}.svg").read_text(encoding="utf-8")
        _verify_round20_settling_svg(stem, svg_text)


@pytest.mark.parametrize(
    ("name", "old_snippet"),
    [
        (
            "paper/paper.qmd",
            (
                "saturating divisive normalization, a 32-tick cap, and purged walk-forward "
                "out-of-fold coupling raised test-time settling from 0.0% in the initial "
                "four-tick constant-sum prototype to 100.0% across all three normalization regimes"
            ),
        ),
        (
            "paper/paper.qmd",
            (
                "That additive constant in the denominator is mathematically decisive for "
                "discrete-time cyclic settling."
            ),
        ),
        (
            "paper/paper.qmd",
            "through their mechanistic root causes to the next-generation fixes",
        ),
        (
            "research/README.md",
            (
                "fixing Wave-1 non-settling with saturating divisive normalization, purged "
                'walk-forward OOF coupling, and a 32-tick cap in safe Rust (`unsafe_code = "forbid"`) '
                "achieved `100.0%` settling"
            ),
        ),
        (
            "research/round-20-coupled-rust/README.md",
            (
                "Fixing Wave-1's 4-tick constant-sum non-settling defect with saturating divisive "
                "normalization (`u / (1 + sum / A)`), a 32-tick cap, purged expanding walk-forward "
                "out-of-fold (OOF) NN1-to-NN2 coupling, and regularized capacity fixed prior to the "
                "holdout run (see [AMENDMENTS.txt](AMENDMENTS.txt) for pre-2020 selection scope and "
                "scale-run overrides) raised test-time settling from `0.0%` to `100.0%`"
            ),
        ),
        (
            "literature/carandini-2012-normalization.md",
            (
                "that eliminated the origin gain singularity of constant-sum normalization in "
                "Round 20 and raised test-time cyclic settling from `0.0%` to `100.0%` in `3-4` ticks."
            ),
        ),
        (
            "docs/PROJECT-STATUS.md",
            (
                "With the 32-tick cap and purged walk-forward out-of-fold (OOF) coupling, "
                "test-time settling rose from `0.0%` to `100.0%` across all four variants, including "
                "the one without normalization."
            ),
        ),
        (
            "supplementary/executive-summary.csv",
            (
                "The Wave-2 32-tick iteration limit and purged out-of-fold coupling settled on "
                "100% of test days across all four settling variants (including without "
                "normalization), while saturating divisive normalization settled faster"
            ),
        ),
    ],
)
def test_assessed_5402649_round20_settling_claims_are_rejected(name, old_snippet):
    ablation = load(R20 / "ablation20.json")
    # Every snippet is a verbatim part of the assessed revision, where available.
    if _has_git_commit("5402649"):
        old_text = _git_blob_bytes("5402649", name)
        assert old_text is not None
        if name.endswith(".csv"):
            old_text = _s23_csv_texts(old_text, "headline_outcome").encode("utf-8")
        assert old_snippet in old_text.decode("utf-8"), (name, old_snippet)
    assert any(p.search(old_snippet) for p in _R20_DISPROVED_CAUSE_PATTERNS), (
        old_snippet
    )
    with pytest.raises(AssertionError):
        _verify_round20_settling_text(name, old_snippet, ablation)
    # With the corrected sentences present, the old claim still fails on its own.
    with pytest.raises(AssertionError, match="disproved/untested Round 20 cause"):
        _verify_round20_settling_text(
            "research/README.md",
            f"{old_snippet} {EMPIRICAL_R20_SETTLING}",
            ablation,
        )


def test_assessed_5402649_git_artifacts_fail_round20_checks():
    with pytest.raises(AssertionError, match="disproved/untested cause"):
        _verify_round20_settling_svg(
            "study-105-coupled-settling", "<!-- ⇒ 0% 4-tick settle -->"
        )
    with pytest.raises(AssertionError, match="disproved/untested cause"):
        _verify_round20_settling_svg(
            "study-106-coupled-diagnostics", "<!-- MECHANISTIC ROOT CAUSE -->"
        )
    if not _has_git_commit("5402649"):
        return
    ablation = load(R20 / "ablation20.json")
    old_paper = _git_blob_bytes("5402649", "paper/paper.qmd").decode("utf-8")
    with pytest.raises(AssertionError, match="prefix delta"):
        _verify_round20_prefix_claim(old_paper)
    # Every assessed text must fail for what it claims, not merely because the
    # corrected sentences are absent: the empirical sentences are appended.
    for rel_path in (
        "paper/paper.qmd",
        "research/README.md",
        "research/round-20-coupled-rust/README.md",
        "literature/carandini-2012-normalization.md",
        "docs/PROJECT-STATUS.md",
    ):
        blob = _git_blob_bytes("5402649", rel_path)
        assert blob is not None
        old_text = f"{blob.decode('utf-8')}\n{EMPIRICAL_R20_SETTLING}"
        with pytest.raises(AssertionError, match="disproved/untested Round 20 cause"):
            _verify_round20_settling_text(rel_path, old_text, ablation)
    for csv_rel, col in (
        ("supplementary/executive-summary.csv", "headline_outcome"),
        ("supplementary/all-models-master.csv", "detailed_diagnosis"),
    ):
        blob = _git_blob_bytes("5402649", csv_rel)
        assert blob is not None
        old_text = f"{_s23_csv_texts(blob, col)}\n{EMPIRICAL_R20_SETTLING}"
        with pytest.raises(AssertionError, match="disproved/untested Round 20 cause"):
            _verify_round20_settling_text(csv_rel, old_text, ablation)
    for stem in ("study-105-coupled-settling", "study-106-coupled-diagnostics"):
        blob = _git_blob_bytes("5402649", f"paper/figures/{stem}.svg")
        assert blob is not None
        with pytest.raises(AssertionError, match="disproved/untested cause"):
            _verify_round20_settling_svg(stem, blob.decode("utf-8"))


_POSIX_AND_BASE_RUNNER_COMMANDS = {
    "!",
    "[",
    "cd",
    "command",
    "cut",
    "dirname",
    "elif",
    "else",
    "exit",
    "export",
    "fi",
    "for",
    "git",
    "if",
    "mkdir",
    "mktemp",
    "mv",
    "printf",
    "pwd",
    "python3",
    "rm",
    "rustup",
    "sed",
    "set",
    "then",
    "trap",
    "true",
    "xargs",
}

_HOSTED_OMITTED_CHECK_MARKERS = (
    "project-scaffolder offline structure and pin self-check",
    "Poppler (pdftotext, pdftohtml, pdfinfo) and local XeLaTeX PDF text, bold-index destination, overfull-box, and PDF seal assertions",
    "aarch64-apple-darwin reference-target fresh powsec-cli backtest seal and SVG footer byte-identity replay",
    "check-full.sh-only local gates",
    "the deep-lane plan test (m34_backtest_properties.rs), which needs the v2.0.0 tag and cargo-mutants",
)

_SUPPORTED_FAST_LANE_CARGO_SUBCOMMANDS = {
    "metadata",
    "fmt",
    "clippy",
    "doc",
    "test",
}


def _clean_yaml_scalar(raw_val: str) -> str:
    val = raw_val.strip()
    if len(val) >= 2 and val[0] == val[-1] and val[0] in {'"', "'"}:
        return val[1:-1]
    return re.sub(r"\s+#.*$", "", val).strip()


def _parse_workflow_steps(workflow_yaml: str) -> list[dict[str, str]]:
    steps_match = re.search(r"^([ ]*)steps:\s*(?:#.*)?$", workflow_yaml, re.MULTILINE)
    assert steps_match is not None, "missing steps: section in workflow YAML"
    steps_indent = len(steps_match.group(1))
    tail_lines = workflow_yaml[steps_match.end() :].splitlines()

    steps: list[dict[str, str]] = []
    item_indent: int | None = None
    current: dict[str, str] | None = None
    block_key: str | None = None
    block_parent_indent = 0

    step_key = re.compile(r"""^(["']?)([A-Za-z0-9_-]+)\1\s*:\s*(.*)$""")
    for raw in tail_lines:
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        if block_key is not None:
            if indent > block_parent_indent and current is not None:
                prev = current[block_key]
                current[block_key] = f"{prev}\n{stripped}" if prev else stripped
                continue
            block_key = None

        is_list_item = raw[indent:].startswith("- ")
        if item_indent is None:
            if indent < steps_indent or (indent == steps_indent and not is_list_item):
                break
            if is_list_item:
                item_indent = indent
        else:
            if indent < item_indent or (indent == item_indent and not is_list_item):
                break

        if item_indent is not None and indent == item_indent and is_list_item:
            current = {}
            steps.append(current)
            entry = raw[indent + 2 :].strip()
            kv = step_key.match(entry)
            if kv:
                key, val = kv.group(2), _clean_yaml_scalar(kv.group(3))
                if val in {"|", ">", "|-", ">-"}:
                    current[key] = ""
                    block_key = key
                    block_parent_indent = indent + 2
                else:
                    current[key] = val
            continue

        if (
            current is not None
            and item_indent is not None
            and indent == item_indent + 2
        ):
            kv = step_key.match(raw[indent:].strip())
            if kv:
                key, val = kv.group(2), _clean_yaml_scalar(kv.group(3))
                if val in {"|", ">", "|-", ">-"}:
                    current[key] = ""
                    block_key = key
                    block_parent_indent = indent
                else:
                    current[key] = val
    return steps


@pytest.mark.parametrize("quote", ["'", '"'])
def test_quoted_workflow_step_guards(quote):
    text = f"steps:\n  - {quote}if{quote}: false\n    {quote}continue-on-error{quote}: true\n"
    assert _parse_workflow_steps(text) == [{"if": "false", "continue-on-error": "true"}]


def _extract_fast_lane_validation_tools(fast_script: str) -> tuple[set[str], set[str]]:
    # Strip embedded Python heredocs and inline python3 -c '...' scripts,
    # preserving ${PROJECT_SCAFFOLDER} invocations before stripping double-quoted text.
    without_heredocs = re.sub(r"<<'PY'\n.*?\nPY\b", "", fast_script, flags=re.DOTALL)
    without_py_c = re.sub(
        r"python3\s+-c\s+'[^']*'", "python3 -c ''", without_heredocs, flags=re.DOTALL
    )
    preserved_scaffolder = re.sub(
        r'"\$\{PROJECT_SCAFFOLDER[^"]*\}"', "project-scaffolder", without_py_c
    )
    without_quotes = re.sub(r'"[^"]*"|\'[^\']*\'', '""', preserved_scaffolder)
    local_functions = set(
        re.findall(
            r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*\(\)\s*\{",
            without_quotes,
            re.MULTILINE,
        )
    )
    invoked: set[str] = set()
    rust_components: set[str] = set()
    lines = without_quotes.splitlines()
    normalized_lines: list[str] = []
    buf = ""
    for raw in lines:
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.endswith("\\"):
            buf += stripped[:-1] + " "
            continue
        normalized_lines.append(buf + stripped)
        buf = ""
    if buf:
        normalized_lines.append(buf)

    for line in normalized_lines:
        for subcmd in re.findall(r"\bcargo\s+(?:[+-]\S+\s+)*([A-Za-z0-9_-]+)", line):
            assert subcmd in _SUPPORTED_FAST_LANE_CARGO_SUBCOMMANDS, (
                f"unsupported fast-lane cargo subcommand: {subcmd}"
            )
        if "cargo fmt" in line:
            rust_components.add("rustfmt-preview")
        if "cargo clippy" in line:
            rust_components.add("clippy-preview")
        for clause in re.split(r"(?:\|\||&&|\||;|\$\(|\()", line):
            tokens = clause.strip().rstrip(")").split()
            while tokens and (
                tokens[0] in {"if", "elif", "then", "else", "!"}
                or re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", tokens[0])
            ):
                tokens.pop(0)
            if tokens[:2] == ["xargs", "-0"]:
                tokens = tokens[2:]
            if tokens and tokens[0].strip("\"'") == "command":
                rest = tokens[1:]
                is_lookup = False
                while rest and rest[0].startswith("-") and rest[0] != "-":
                    opt = rest.pop(0)
                    if opt == "--":
                        break
                    if any(flag in opt[1:] for flag in ("v", "V")):
                        is_lookup = True
                tokens = [] if is_lookup else rest
            if not tokens:
                continue
            cmd = tokens[0].strip("\"'")
            if cmd == "cargo":
                cargo_args = [
                    tok.strip("\"'")
                    for tok in tokens[1:]
                    if not tok.startswith(("-", "+", "<", ">"))
                ]
                assert cargo_args, (
                    f"bare cargo invocation without subcommand in: {line}"
                )
                subcmd = cargo_args[0]
                assert subcmd in _SUPPORTED_FAST_LANE_CARGO_SUBCOMMANDS, (
                    f"unsupported fast-lane cargo subcommand: {subcmd}"
                )
                if subcmd == "fmt":
                    rust_components.add("rustfmt-preview")
                elif subcmd == "clippy":
                    rust_components.add("clippy-preview")
            if (
                cmd in _POSIX_AND_BASE_RUNNER_COMMANDS
                or cmd in local_functions
                or cmd.startswith(("{", "}", "$script_dir", "$test_tmp"))
                or cmd in {"do", "done", "esac", "in"}
            ):
                continue
            if "PROJECT_SCAFFOLDER" in cmd:
                invoked.add("project-scaffolder")
            elif re.fullmatch(r"[a-z][a-z0-9_-]*", cmd):
                invoked.add(cmd)
    if {"rustc", "cargo"} & invoked:
        rust_components.update({"rustc", "cargo"})
    return invoked, rust_components


def _verify_fast_lane_workflow_pins_and_omitted_checks(
    fast_script: str,
    workflow_yaml: str,
    rust_toolchain_toml: str,
    status_md: str | None = None,
) -> None:
    invoked, required_rust_components = _extract_fast_lane_validation_tools(fast_script)
    assert invoked == {
        "cargo",
        "gitleaks",
        "project-scaffolder",
        "rustc",
        "shellcheck",
        "taplo",
        "typos",
        "uv",
    }, f"unexpected fast-lane tool set: {sorted(invoked)}"
    assert required_rust_components == {
        "cargo",
        "clippy-preview",
        "rustc",
        "rustfmt-preview",
    }

    # Private project-scaffolder must be explicitly reported as skipped_hosted_unavailable.
    assert (
        'if [ "${GITHUB_ACTIONS:-}" = true ] && ! command -v "${PROJECT_SCAFFOLDER:-project-scaffolder}"'
        in fast_script
    )
    assert "skipped_hosted_unavailable" in workflow_yaml

    # Every fetch call in check.yml must verify an immutable 64-hex SHA-256 digest via sha256sum -c.
    assert 'printf \'%s  %s\\n\' "$3" "$2" | sha256sum -c -' in workflow_yaml
    collapsed = re.sub(r"\\\n\s*", " ", workflow_yaml)
    fetches = re.findall(
        r"\bfetch\s+(\"?https://\S+?\"?)\s+(\S+)\s+([0-9a-f]{64})\b",
        collapsed,
    )
    assert fetches, "no SHA-256-verified fetch downloads found in check.yml"

    pinned_rustc = re.search(
        r'^channel\s*=\s*"([^"]+)"', rust_toolchain_toml, re.MULTILINE
    )
    assert pinned_rustc, "missing channel in rust-toolchain.toml"
    expected_rust_ver = pinned_rustc.group(1)

    pinned_tools: set[str] = set()
    pinned_versions: dict[str, str] = {}
    for raw_url, archive, digest in fetches:
        url = raw_url.strip('"')
        assert "latest" not in url.lower(), f"unpinned moving URL: {url}"
        assert len(digest) == 64
        if "$rust.tar.xz" in url:
            rust_var = re.search(
                r'rust="rust-([0-9]+\.[0-9]+\.[0-9]+)-x86_64-unknown-linux-gnu"',
                workflow_yaml,
            )
            assert rust_var and rust_var.group(1) == expected_rust_ver
            comp_match = re.search(r"--components=([A-Za-z0-9_,-]+)", collapsed)
            assert comp_match
            installed_components = set(comp_match.group(1).split(","))
            assert required_rust_components <= installed_components
            pinned_tools.update({"rustc", "cargo"})
            pinned_versions["rust"] = rust_var.group(1)
        elif "/gitleaks/releases/download/" in url:
            m = re.search(r"/download/v([0-9.]+)/gitleaks_\1_linux_x64\.tar\.gz$", url)
            assert m and archive == "gitleaks.tar.gz"
            assert "tar -xzf gitleaks.tar.gz -C bin gitleaks" in workflow_yaml
            pinned_tools.add("gitleaks")
            pinned_versions["gitleaks"] = m.group(1)
        elif "/typos/releases/download/" in url:
            m = re.search(
                r"/download/v([0-9.]+)/typos-v\1-x86_64-unknown-linux-musl\.tar\.gz$",
                url,
            )
            assert m and archive == "typos.tar.gz"
            assert "tar -xzf typos.tar.gz -C bin ./typos" in workflow_yaml
            pinned_tools.add("typos")
            pinned_versions["typos"] = m.group(1)
        elif "/shellcheck/releases/download/" in url:
            m = re.search(
                r"/download/v([0-9.]+)/shellcheck-v\1\.linux\.x86_64\.tar\.xz$", url
            )
            assert m and m.group(1) == "0.12.0" and archive == "shellcheck.tar.xz"
            assert (
                digest
                == "28827970d4166f58329182a0593f506ea54b40e34f18414ff43392baff9dc754"
            )
            assert (
                f"tar -xJf shellcheck.tar.xz -C bin --strip-components=1 shellcheck-v{m.group(1)}/shellcheck"
                in workflow_yaml
            )
            pinned_tools.add("shellcheck")
            pinned_versions["shellcheck"] = m.group(1)
        elif "/taplo/releases/download/" in url:
            m = re.search(r"/download/([0-9.]+)/taplo-linux-x86_64\.gz$", url)
            assert m and archive == "taplo.gz"
            assert "gzip -dc taplo.gz > bin/taplo" in workflow_yaml
            assert "chmod +x bin/taplo" in workflow_yaml
            pinned_tools.add("taplo")
            pinned_versions["taplo"] = m.group(1)
        elif "/uv/releases/download/" in url:
            m = re.search(
                r"/download/([0-9.]+)/uv-x86_64-unknown-linux-gnu\.tar\.gz$", url
            )
            assert m and archive == "uv.tar.gz"
            assert (
                "tar -xzf uv.tar.gz -C bin --strip-components=1 uv-x86_64-unknown-linux-gnu/uv"
                in workflow_yaml
            )
            pinned_tools.add("uv")
            pinned_versions["uv"] = m.group(1)

    assert (
        '"$RUNNER_TEMP/rust/bin" "$RUNNER_TEMP/bin" >> "$GITHUB_PATH"' in workflow_yaml
    )
    required_hosted_tools = invoked - {"project-scaffolder"}
    unpinned = required_hosted_tools - pinned_tools
    assert not unpinned, f"unpinned fast-lane tool(s): {sorted(unpinned)}"

    workflow_header = workflow_yaml.split("steps:", 1)[0]
    assert not re.search(
        r"^\s*[\"']?(?:if|continue-on-error)[\"']?\s*:", workflow_header, re.MULTILINE
    ), "check.yml job must not set an if condition or continue-on-error"
    jobs_section = (
        workflow_yaml.split("\njobs:\n", 1)[1]
        if "\njobs:\n" in workflow_yaml
        else workflow_yaml
    )
    steps_indent_match = re.search(r"^( +)steps\s*:", jobs_section, re.MULTILINE)
    job_prop_indent = len(steps_indent_match.group(1)) if steps_indent_match else 4
    assert not re.search(
        rf"^ {{{job_prop_indent}}}[\"']?(?:if|continue-on-error)[\"']?\s*:",
        jobs_section,
        re.MULTILINE,
    ), "check.yml job must not set an if condition or continue-on-error"
    steps = _parse_workflow_steps(workflow_yaml)
    fast_lane_steps = [
        step for step in steps if step.get("run") == "programs/shell/check-fast.sh"
    ]
    assert len(fast_lane_steps) == 1, (
        "check.yml must execute programs/shell/check-fast.sh in one dedicated step"
    )
    assert "continue-on-error" not in fast_lane_steps[0], (
        "fast-lane workflow step must not set continue-on-error"
    )
    assert "if" not in fast_lane_steps[0], (
        "fast-lane workflow step must not set an if condition"
    )

    for marker in _HOSTED_OMITTED_CHECK_MARKERS:
        assert marker in workflow_yaml, (
            f"check.yml missing omitted-check notice: {marker}"
        )
        assert marker in fast_script, (
            f"check-fast.sh missing omitted-check log line: {marker}"
        )

    if status_md is not None:
        assert "awaits workflow enablement" not in status_md
        assert "once the owner enables the workflow" not in status_md
        assert "the deep-lane plan test, which needs `cargo-mutants`" in status_md
        for tool_key, ver in pinned_versions.items():
            assert f"`{tool_key} {ver}`" in status_md, (tool_key, ver)


def test_fast_lane_workflow_pins_every_validation_tool_and_logs_omitted_checks():
    fast_script = (ROOT / "programs/shell/check-fast.sh").read_text(encoding="utf-8")
    workflow_yaml = (ROOT / ".github/workflows/check.yml").read_text(encoding="utf-8")
    rust_toolchain = (ROOT / "programs/rust/rust-toolchain.toml").read_text(
        encoding="utf-8"
    )
    status_md = (ROOT / "docs/PROJECT-STATUS.md").read_text(encoding="utf-8")
    _verify_fast_lane_workflow_pins_and_omitted_checks(
        fast_script, workflow_yaml, rust_toolchain, status_md
    )

    # Negative probe 1: assessed revision 5402649 fails because shellcheck is unpinned.
    if _has_git_commit("5402649"):
        old_workflow = _git_blob_bytes("5402649", ".github/workflows/check.yml")
        assert old_workflow is not None
        with pytest.raises(
            AssertionError, match=r"unpinned fast-lane tool\(s\): \['shellcheck'\]"
        ):
            _verify_fast_lane_workflow_pins_and_omitted_checks(
                fast_script, old_workflow.decode("utf-8"), rust_toolchain
            )

    # Negative probe 2: omitting any hosted-skipped-check marker from check.yml, check-fast.sh, or status fails.
    for marker in (_HOSTED_OMITTED_CHECK_MARKERS[1], _HOSTED_OMITTED_CHECK_MARKERS[4]):
        with pytest.raises(AssertionError, match="missing omitted-check notice"):
            _verify_fast_lane_workflow_pins_and_omitted_checks(
                fast_script,
                workflow_yaml.replace(marker, ""),
                rust_toolchain,
            )
        with pytest.raises(AssertionError, match="missing omitted-check log line"):
            _verify_fast_lane_workflow_pins_and_omitted_checks(
                fast_script.replace(marker, ""),
                workflow_yaml,
                rust_toolchain,
            )
    with pytest.raises(AssertionError):
        _verify_fast_lane_workflow_pins_and_omitted_checks(
            fast_script,
            workflow_yaml,
            rust_toolchain,
            status_md.replace(
                "the deep-lane plan test, which needs `cargo-mutants`", ""
            ),
        )

    # Negative probe 3: replacing `run: programs/shell/check-fast.sh` with `run: true` fails.
    with pytest.raises(
        AssertionError,
        match="must execute programs/shell/check-fast.sh in one dedicated step",
    ):
        _verify_fast_lane_workflow_pins_and_omitted_checks(
            fast_script,
            workflow_yaml.replace("run: programs/shell/check-fast.sh", "run: true"),
            rust_toolchain,
        )

    # Negative probe 4: adding `continue-on-error: true` to the fast-lane step fails.
    with pytest.raises(AssertionError, match="must not set continue-on-error"):
        _verify_fast_lane_workflow_pins_and_omitted_checks(
            fast_script,
            workflow_yaml.replace(
                "      - name: Run the fast lane\n        run: programs/shell/check-fast.sh",
                "      - name: Run the fast lane\n        continue-on-error: true\n        run: programs/shell/check-fast.sh",
            ),
            rust_toolchain,
        )

    # Negative probe 5: adding `if: false` or `if: always()` to the fast-lane step fails,
    # and job-level `if` or `continue-on-error` (quoted or unquoted, before or after `steps:`) fails.
    for cond in ("false", "always()"):
        with pytest.raises(AssertionError, match="must not set an if condition"):
            _verify_fast_lane_workflow_pins_and_omitted_checks(
                fast_script,
                workflow_yaml.replace(
                    "      - name: Run the fast lane\n        run: programs/shell/check-fast.sh",
                    f"      - name: Run the fast lane\n        if: {cond}\n        run: programs/shell/check-fast.sh",
                ),
                rust_toolchain,
            )
    for job_guard in (
        "    if: false",
        "    'if': false",
        '    "continue-on-error": true',
    ):
        with pytest.raises(
            AssertionError,
            match="job must not set an if condition or continue-on-error",
        ):
            _verify_fast_lane_workflow_pins_and_omitted_checks(
                fast_script,
                workflow_yaml.replace("    steps:", f"{job_guard}\n    steps:"),
                rust_toolchain,
            )
        with pytest.raises(
            AssertionError,
            match="job must not set an if condition or continue-on-error",
        ):
            _verify_fast_lane_workflow_pins_and_omitted_checks(
                fast_script,
                f"{workflow_yaml}\n{job_guard}\n",
                rust_toolchain,
            )

    # Negative probe 6: invoking an unpinned tool via `command` or an unsupported cargo subcommand fails.
    for extra_call in ("command jq --version", "command -p jq --version"):
        with pytest.raises(AssertionError, match="unexpected fast-lane tool set"):
            _verify_fast_lane_workflow_pins_and_omitted_checks(
                f"{fast_script}\n{extra_call}\n",
                workflow_yaml,
                rust_toolchain,
            )
    for cargo_call in ("cargo nextest run", "cargo deny check", "cargo llvm-cov"):
        with pytest.raises(
            AssertionError, match="unsupported fast-lane cargo subcommand"
        ):
            _verify_fast_lane_workflow_pins_and_omitted_checks(
                f"{fast_script}\n{cargo_call}\n",
                workflow_yaml,
                rust_toolchain,
            )


def _round18_matched_ridge_surfaces() -> dict[str, str]:
    return {
        "paper/paper.qmd": PAPER,
        "research/README.md": (ROOT / "research/README.md").read_text(encoding="utf-8"),
        "docs/PROJECT-STATUS.md": (ROOT / "docs/PROJECT-STATUS.md").read_text(
            encoding="utf-8"
        ),
        "research/round-18-horizons/README.md": (
            ROOT / "research/round-18-horizons/README.md"
        ).read_text(encoding="utf-8"),
        "supplementary/executive-summary.csv": (
            SUPP / "executive-summary.csv"
        ).read_text(encoding="utf-8"),
        "supplementary/all-models-master.csv": (
            SUPP / "all-models-master.csv"
        ).read_text(encoding="utf-8"),
    }


def _verify_round18_matched_ridge_wealth(
    surfaces: dict[str, str], expected_mean_0_5d: float
) -> None:
    formatted = f"{expected_mean_0_5d:,.0f}"
    assert formatted == "600,168"
    for name, content in surfaces.items():
        assert "600,247" not in content, f"{name} contains unsupported $600,247"
        if name == "paper/paper.qmd":
            assert rf"\${formatted} 0–5-delay mean for matched linear Ridge" in content
        elif name == "research/round-18-horizons/README.md":
            assert re.search(
                rf"^\| `RIDGE_RELATIVE_MATCHED_WH` \|.*\| {re.escape(formatted)} \|",
                content,
                re.MULTILINE,
            ), name
        else:
            assert f"${formatted} matched Ridge" in content.replace("`", ""), name


def test_round18_matched_ridge_wealth_across_active_surfaces():
    test18 = load(ROOT / "research/round-18-horizons/test18.json")
    expected = test18["models_holdout"]["RIDGE_RELATIVE_MATCHED_WH"]["portfolio"][
        "mean_0_5d_final"
    ]
    surfaces = _round18_matched_ridge_surfaces()
    _verify_round18_matched_ridge_wealth(surfaces, expected)
    for page in active_pages():
        assert "600,247" not in (ROOT / page).read_text(encoding="utf-8"), page

    # Negative probe: $600,247 returning in research/README.md fails (both replacing and alongside).
    bad_research = surfaces["research/README.md"].replace("$600,168", "$600,247")
    assert bad_research != surfaces["research/README.md"]
    with pytest.raises(
        AssertionError, match=r"research/README\.md contains unsupported \$600,247"
    ):
        _verify_round18_matched_ridge_wealth(
            {**surfaces, "research/README.md": bad_research}, expected
        )
    with pytest.raises(
        AssertionError, match=r"research/README\.md contains unsupported \$600,247"
    ):
        _verify_round18_matched_ridge_wealth(
            {
                **surfaces,
                "research/README.md": surfaces["research/README.md"] + "\n$600,247\n",
            },
            expected,
        )


def _verify_switched_off_64_path_counts(
    pages: dict[str, str], expected_collapsed: int
) -> None:
    assert expected_collapsed == 61
    for name, raw in pages.items():
        cleaned = raw.replace("`", "").replace("92.2% (59/64) in frozen v2.1.0", "")
        for match in re.finditer(
            r"\b(\d+)\s*(?:/|(?:out )?of(?: the)?)\s*64\b", cleaned
        ):
            # Other experiments also count 64 paths. Only constrain switched-off
            # claims and the retracted 59/64 outside its frozen comparison.
            found = int(match.group(1))
            window = cleaned[max(0, match.start() - 120) : match.end() + 60].lower()
            if found == 59 or "switched off" in window or "links off" in window:
                assert found == expected_collapsed, (
                    f"{name} has retracted switched-off count {match.group(0)!r}"
                )
    assert f"in {expected_collapsed} of 64 simulated paths" in pages["VISION.html"], (
        "VISION.html missing switched-off simulated-paths count"
    )


def test_retracted_59_of_64_rejected_across_vision_readme_and_active_pages():
    rows = read_csv(ROOT / "paper/figures/inputs/engine-ablation-coalitions.csv")
    (off,) = (r for r in rows if r["coalition_mask"] == "0")
    expected = round(
        float(off["hashrate_survival_exceedance"]) * int(off["paths_executed"])
    )
    pages = {
        "VISION.html": (ROOT / "VISION.html").read_text(encoding="utf-8"),
        "README.md": (ROOT / "README.md").read_text(encoding="utf-8"),
        "paper/paper.qmd": PAPER,
    }
    for rel in active_pages():
        pages.setdefault(rel, (ROOT / rel).read_text(encoding="utf-8"))
    _verify_switched_off_64_path_counts(pages, expected)

    _verify_switched_off_64_path_counts(
        {
            "VISION.html": pages["VISION.html"],
            "README.md": "With ETF flows repaired, 16 of 64 paths still collapsed.",
        },
        expected,
    )
    for phrase in ("59 out of 64", "59 of the 64", "59 out of the 64"):
        with pytest.raises(
            AssertionError, match="VISION.html has retracted switched-off count"
        ):
            _verify_switched_off_64_path_counts(
                {"VISION.html": pages["VISION.html"] + f"\n{phrase} paths collapsed."},
                expected,
            )

    # Negative probes: "59 of 64" in VISION.html or root README.md must fail.
    bad_vision = pages["VISION.html"].replace("61 of 64", "59 of 64")
    assert bad_vision != pages["VISION.html"]
    with pytest.raises(AssertionError, match="VISION.html"):
        _verify_switched_off_64_path_counts(
            {**pages, "VISION.html": bad_vision}, expected
        )
    with pytest.raises(AssertionError, match="README.md"):
        _verify_switched_off_64_path_counts(
            {
                **pages,
                "README.md": pages["README.md"] + "\nCollapsed in 59 of 64 paths.\n",
            },
            expected,
        )


_UNDATED_PLAN_STUDY_PATTERNS = {
    "first-comparison/PLAN.txt": re.compile(
        r"\bfirst[- ]comparison\b",
        re.IGNORECASE,
    ),
    "round-1/PLAN.txt": re.compile(
        r"\b(?:development(?:\s+part)?\s+of\s+round\s*1|round[- ]1/plan\.txt)\b",
        re.IGNORECASE,
    ),
    "round-18-horizons/PLAN.txt": re.compile(
        r"\b(?:round[- ]18(?:-horizons)?)\b",
        re.IGNORECASE,
    ),
    "round-20-coupled-rust/PLAN.txt": re.compile(
        r"\b(?:round[- ]20(?:-coupled-rust)?)\b",
        re.IGNORECASE,
    ),
}

_PRE_RUN_SEAL_OR_HASH_RE = re.compile(
    r"(?:"
    r"\b(?:sealed|hashed)\b[^.\n|]*\b(?:before|prior\s+to|ahead\s+of|pre-(?:run|validation|holdout|execution))\b"
    r"|\b(?:before|prior\s+to|ahead\s+of)\b[^.\n|]*\b(?:sealed|hashed)\b"
    r"|\bpre-(?:run|registered)\s+(?:hash|seal)\b"
    r")",
    re.IGNORECASE,
)

_NEGATED_PRE_RUN_HASH_RE = re.compile(
    r"\b(?:no\s+record\s+that\s+a\s+hash\s+existed\s+before|without\s+a\s+time|"
    r"not\s+(?:logged|sealed|hashed)|does\s+not\s+establish\s+when\s+the\s+hash)\b",
    re.IGNORECASE,
)


def _verify_undated_plan_surfaces(
    pages: dict[str, str], undated_plans: set[str]
) -> None:
    assert undated_plans == set(_UNDATED_PLAN_STUDY_PATTERNS)

    for plan_rel, study_re in _UNDATED_PLAN_STUDY_PATTERNS.items():
        own_readme = f"research/{plan_rel.split('/')[0]}/README.md"
        assert own_readme in pages, f"missing {own_readme}"
        for raw_line in pages[own_readme].splitlines():
            # Exclude Round 1's confirmation plan, which was logged at 19:21:54.
            cleaned = raw_line.replace("PLAN-CONFIRMATION.txt", "")
            mentions_plan_row = "[PLAN.txt](PLAN.txt)" in cleaned
            mentions_plan = bool(
                re.search(
                    r"\b(?:PLAN\.txt|study\s+plan|protocol|plan)\b",
                    cleaned,
                    re.IGNORECASE,
                )
            )
            if mentions_plan_row and re.search(
                r"\b(?:sealed|hashed)\b", cleaned, re.IGNORECASE
            ):
                assert "without a time" in cleaned.lower(), (
                    f"{own_readme} calls undated PLAN.txt sealed/hashed without qualification: {raw_line!r}"
                )
            if mentions_plan and not _NEGATED_PRE_RUN_HASH_RE.search(cleaned):
                assert not _PRE_RUN_SEAL_OR_HASH_RE.search(cleaned), (
                    f"{own_readme} claims undated plan was sealed/hashed before run: {raw_line!r}"
                )

        for page_name, text in pages.items():
            for raw_line in text.splitlines():
                for clause in re.split(r"(?<=[.!?])\s+", raw_line):
                    if not study_re.search(clause):
                        continue
                    if not re.search(
                        r"\b(?:PLAN\.txt|plans?|protocol)\b",
                        clause,
                        re.IGNORECASE,
                    ):
                        continue
                    if _NEGATED_PRE_RUN_HASH_RE.search(clause):
                        continue
                    assert not _PRE_RUN_SEAL_OR_HASH_RE.search(clause), (
                        f"{page_name} claims undated {plan_rel} was sealed/hashed before run: {clause!r}"
                    )

    research_readme = pages["research/README.md"]
    assert (
        "According to our log and to file dates, each plan came first"
        not in research_readme
    ), "research/README.md still asserts every plan came first by log and file dates"
    assert (
        "[PLANS](PLANS.md) gives the recorded times, one case in which they are too "
        "close to tell, and the plans for which we have no record that a hash existed "
        "before the run. Nobody outside can verify the order."
    ) in research_readme


def test_undated_plans_in_round_readmes_and_commit_time_disclosures():
    plans_text = PLANS.read_text(encoding="utf-8")
    missing, total = plan_test_counts(plans_text)
    assert (sum(missing.values()), total) == (64, 338)

    pages: dict[str, str] = {}
    for path in sorted((ROOT / "research").glob("*/README.md")) + sorted(
        (ROOT / "research/checks").glob("*/README.md")
    ):
        rel = path.relative_to(ROOT).as_posix()
        pages[rel] = path.read_text(encoding="utf-8")
    for rel in active_pages():
        pages.setdefault(rel, (ROOT / rel).read_text(encoding="utf-8"))

    _verify_undated_plan_surfaces(pages, set(missing))

    # Verify PLANS.md narrative, Table 1 file-time caption, and Round 15 / 19 times.
    assert (
        "Round 15 has a commit with the plan and its hash, `591e2da`. By its author "
        "time, 02:30:53, it is earlier than the commit with the first result, "
        "`28aa2ef`, with the author time 02:33:25. Both commits were rewritten later "
        "that day and carry the commit time 11:49:46, so the published history alone "
        "does not show the order."
    ) in plans_text
    assert (
        "The times of the first results are file times. Where no published log or note "
        "repeats one, only our own copy of the file shows it."
    ) in plans_text

    r19_amend_log = (
        subprocess.check_output(
            [
                "git",
                "log",
                "--reverse",
                "--format=%ai|%ci",
                "--diff-filter=A",
                "--",
                "research/round-19-selforg/AMENDMENTS.txt",
            ],
            cwd=ROOT,
            encoding="utf-8",
        )
        .strip()
        .splitlines()[0]
    )
    r19_corr_log = (
        subprocess.check_output(
            [
                "git",
                "log",
                "--reverse",
                "--format=%ai|%ci",
                "--diff-filter=A",
                "--",
                "research/round-19-selforg/correction19.json",
            ],
            cwd=ROOT,
            encoding="utf-8",
        )
        .strip()
        .splitlines()[0]
    )
    amend_author, amend_commit = r19_amend_log.split("|")
    corr_author, corr_commit = r19_corr_log.split("|")
    assert "00:50:38" in amend_author and "01:44:09" in amend_commit
    assert "01:05:50" in corr_author and "01:44:09" in corr_commit
    assert amend_author < corr_author and amend_commit == corr_commit
    assert (
        "Not logged; committed before `correction19.json` by author time "
        "(00:50:38 vs. 01:05:50); both commits carry the commit time 01:44:09"
    ) in plans_text

    # When local D-01 Option A refs/backup/* are present, verify all five original commits.
    backup_out = subprocess.check_output(
        ["git", "for-each-ref", "--format=%(refname) %(objectname)", "refs/backup"],
        cwd=ROOT,
        encoding="utf-8",
    ).strip()
    found_refs = dict(line.split() for line in backup_out.splitlines())
    if any(
        r.startswith(("refs/backup/round-15-", "refs/backup/round-19-"))
        for r in found_refs
    ):
        expected_refs = {
            "refs/backup/round-15-plan": "3a3601393ab0392418cab8e3817fa2cece0841e4",
            "refs/backup/round-15-val-result": "db3a954f2d0df21e0a11686461091b8a0be3cd10",
            "refs/backup/round-15-full-results": "3023726050c8535b3aa233891ff9189495c9dd08",
            "refs/backup/round-19-amendments": "17eb1c018d86d0ef476b9a3e6d73c732c14e09d2",
            "refs/backup/round-19-correction": "7022f4785f8ebc14e267369e10767265d56f65cc",
        }
        assert expected_refs.items() <= found_refs.items()
        for sha in expected_refs.values():
            ai, ci = (
                subprocess.check_output(
                    ["git", "show", "-s", "--format=%ai|%ci", sha],
                    cwd=ROOT,
                    encoding="utf-8",
                )
                .strip()
                .split("|")
            )
            assert ai == ci, (sha, ai, ci)

    # Negative case (AP-02 criterion 7): line 205 of Round 18 README at 80d4b48 must fail.
    assessed_r18_line = (
        "| [PLAN.txt](PLAN.txt) | Experimental protocol planned before the run, "
        "sealed as line 1 of `HASHES.txt` before validation or holdout runs |"
    )
    with pytest.raises(AssertionError, match="round-18-horizons/README.md"):
        _verify_undated_plan_surfaces(
            {
                **pages,
                "research/round-18-horizons/README.md": assessed_r18_line,
            },
            set(missing),
        )
    if _has_git_commit("80d4b48"):
        old_r18 = _git_blob_bytes(
            "80d4b48", "research/round-18-horizons/README.md"
        ).decode("utf-8")
        assert assessed_r18_line in old_r18
        with pytest.raises(AssertionError, match="round-18-horizons/README.md"):
            _verify_undated_plan_surfaces(
                {**pages, "research/round-18-horizons/README.md": old_r18},
                set(missing),
            )

    for bad_readme, bad_line in (
        (
            "research/first-comparison/README.md",
            "| [PLAN.txt](PLAN.txt) | Plan, hashed before the run |",
        ),
        (
            "research/round-1/README.md",
            "| [PLAN.txt](PLAN.txt) | Plan of development, sealed before the first test |",
        ),
        (
            "research/round-20-coupled-rust/README.md",
            "| [PLAN.txt](PLAN.txt) | Wave-2 plan, sealed in `HASHES.txt` before holdout runs |",
        ),
    ):
        with pytest.raises(AssertionError, match=re.escape(bad_readme)):
            _verify_undated_plan_surfaces(
                {**pages, bad_readme: bad_line},
                set(missing),
            )

    with pytest.raises(AssertionError, match="research/README.md"):
        _verify_undated_plan_surfaces(
            {
                **pages,
                "research/README.md": (
                    "According to our log and to file dates, each plan came first."
                ),
            },
            set(missing),
        )


def _verify_round20_ticks_and_alignment_surfaces(
    r20_readme: str,
    lillicrap_md: str,
    ablation20: dict,
    results20: dict,
) -> None:
    seeds = ("01", "02", "03")

    def tick_pair(variant: str) -> str:
        nn1 = fmean(ablation20[s][variant]["mean_ticks"][0] for s in seeds)
        nn2 = fmean(ablation20[s][variant]["mean_ticks"][1] for s in seeds)
        return f"{nn1:.2f} / {nn2:.2f}"

    expected_ticks_clause = (
        f"settles in fewer ticks (mean `NN1` / `NN2` `{tick_pair('full')}`, "
        f"or `{tick_pair('scale_10k_1m')}` at `10k/1M`, against "
        f"`{tick_pair('constant_sum')}` for `constant_sum` and "
        f"`{tick_pair('row_l1_contraction')}` for `row_l1_contraction`)"
    )
    assert expected_ticks_clause in r20_readme
    assert "converges nearly twice as fast" not in r20_readme
    assert "`3–4` ticks vs `6–8` ticks" not in r20_readme

    tri = results20["normalization_tri_comparison"]
    neg_cosines = [
        tri[s][mode]["almeida_pineda"][net]["mean_cosine"]
        for s in seeds
        for mode in ("constant_sum", "row_l1_contraction")
        for net in ("nn1", "nn2")
    ]
    div_cosines = [
        tri[s]["full"]["almeida_pineda"][net]["mean_cosine"]
        for s in seeds
        for net in ("nn1", "nn2")
    ]
    neg_range = f"(`{max(neg_cosines):.2f}` to `{min(neg_cosines):.2f}`)"
    div_range = f"(`{max(div_cosines):+.2f}` to `{min(div_cosines):.2f}`)"
    assert neg_range == "(`-0.12` to `-0.27`)"
    assert div_range == "(`+0.02` to `-0.11`)"

    for label, content in (
        ("research/round-20-coupled-rust/README.md", r20_readme),
        ("literature/lillicrap-2016-feedback-alignment.md", lillicrap_md),
    ):
        assert neg_range in content, f"{label} missing {neg_range}"
        assert "`-0.13` to `-0.27`" not in content, f"{label} still has -0.13 to -0.27"
    assert div_range in lillicrap_md


def test_round20_readme_ticks_alignment_and_causal_sentences():
    ablation20 = load(R20 / "ablation20.json")
    results20 = load(R20 / "results20.json")
    r20_readme = (R20 / "README.md").read_text(encoding="utf-8")
    lillicrap_md = (ROOT / "literature/lillicrap-2016-feedback-alignment.md").read_text(
        encoding="utf-8"
    )

    _verify_round20_ticks_and_alignment_surfaces(
        r20_readme, lillicrap_md, ablation20, results20
    )

    # Check the three corrected Round 20 causal sentences in paper/paper.qmd.
    nn2_para = claim("**`NN2` deliberation and policy attractor evolution")
    assert (
        "because single-day net-of-cost switching rarely beats `HOLD`" not in nn2_para
    )
    assert (
        "although a switch for a single day often beats `HOLD`, its average advantage "
        "after costs during `2015–2019` is negative (`20/5/2` bps one-way friction); "
        "consistent with this, `Cycle 4` learns"
    ) in nn2_para

    failure3 = claim("**Failure 3: Falsification by permuted targets")
    assert "88-feature panel" not in failure3
    assert "confirms that the `1,824`-channel daily representation" not in failure3
    assert (
        "(compared with \\$1,233,567 on Round 19's compact 28-feature panel) is "
        "consistent with a severely ill-conditioned `1,824`-channel daily "
        "representation on five years of history (untested; the two runs also differ "
        "in features and fill times)."
    ) in failure3

    one_way = claim("1. *One-way staging rather than closed-loop negotiation.*")
    assert "Purged OOF training severed `NN1` from `NN2`" not in one_way
    assert (
        "The staged design has no path from `NN2` back to `NN1`: `NN1` always settled "
        "blind to"
    ) in one_way

    # Negative probes for outdated settling-tick and alignment-range prose.
    with pytest.raises(AssertionError):
        _verify_round20_ticks_and_alignment_surfaces(
            r20_readme.replace("(`-0.12` to `-0.27`)", "(`-0.13` to `-0.27`)"),
            lillicrap_md,
            ablation20,
            results20,
        )
    with pytest.raises(AssertionError):
        _verify_round20_ticks_and_alignment_surfaces(
            r20_readme,
            lillicrap_md.replace("(`-0.12` to `-0.27`)", "(`-0.13` to `-0.27`)"),
            ablation20,
            results20,
        )


def _provenance_category_counts() -> tuple[dict[str, int], dict[str, int]]:
    rows = read_csv(ROOT / "research/provenance.csv")
    counts = {
        "total": len(rows),
        "unchanged": 0,
        "indentation": 0,
        "modified": 0,
        "added_after_first_review": 0,
        "recreated_without_original": 0,
    }
    for row in rows:
        change = row["change"]
        if change == "none":
            assert row["original_sha256"] == row["published_sha256"] != ""
            counts["unchanged"] += 1
        elif change == "indentation only":
            assert row["original_sha256"] != "" and (
                row["original_sha256"] != row["published_sha256"]
            )
            counts["indentation"] += 1
        elif change.startswith("added after review "):
            counts["added_after_first_review"] += 1
        elif row["original_sha256"] == "":
            assert row["published_sha256"] != ""
            counts["recreated_without_original"] += 1
        else:
            assert row["original_sha256"] != "" and (
                row["original_sha256"] != row["published_sha256"]
            )
            counts["modified"] += 1

    assert (
        counts["unchanged"]
        + counts["indentation"]
        + counts["modified"]
        + counts["added_after_first_review"]
        + counts["recreated_without_original"]
        == counts["total"]
    )

    run_tree = ast.parse((ROOT / "research/run.py").read_text(encoding="utf-8"))
    live_prefixes = None
    for node in run_tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "LIVE_PREFIXES":
                    live_prefixes = ast.literal_eval(node.value)
    assert isinstance(live_prefixes, dict)
    return counts, live_prefixes


def _verify_research_readme_provenance_paragraph(
    readme_text: str, counts: dict[str, int], live_prefixes: dict[str, int]
) -> None:
    section4 = readme_text.split("## 4. Changes for publication", 1)[1].split(
        "## 5. ", 1
    )[0]
    assert (
        f"Of {counts['total']} files, {counts['unchanged']} are unchanged to the byte."
        in section4
    )
    assert (
        f"In {counts['indentation']} result files only the indentation differs;"
        in section4
    )
    assert f"In {counts['modified']} others we replaced" in section4
    assert counts["added_after_first_review"] == 1
    assert "One file was added after the first review." in section4
    assert (
        f"The other {counts['recreated_without_original']} files are outputs that had not been kept;"
        in section4
    )
    assert set(live_prefixes) == {
        "strategy-live/log.jsonl",
        "strategy-live/receipts.jsonl",
        "strategy-live/AMENDMENTS.txt",
    }
    assert len(live_prefixes) == 3
    assert (
        "For the three files of the live record that grow, the published hash covers "
        "the frozen first part; for `log.jsonl` and `receipts.jsonl`, `verify` also "
        "checks the chain and the receipts of all lines."
    ) in section4


def test_research_readme_provenance_category_counts():
    counts, live_prefixes = _provenance_category_counts()
    assert counts == {
        "total": 852,
        "unchanged": 643,
        "indentation": 80,
        "modified": 111,
        "added_after_first_review": 1,
        "recreated_without_original": 17,
    }
    readme_text = (ROOT / "research/README.md").read_text(encoding="utf-8")
    _verify_research_readme_provenance_paragraph(readme_text, counts, live_prefixes)

    live_sentence = (
        " For the three files of the live record that grow, the published hash "
        "covers the frozen first part; for `log.jsonl` and `receipts.jsonl`, "
        "`verify` also checks the chain and the receipts of all lines."
    )
    for old, bad in (
        ("643 are unchanged", "644 are unchanged"),
        ("In 111 others", "In 110 others"),
        ("One file was added after the first review. ", ""),
        (live_sentence, ""),
    ):
        mutated = readme_text.replace(old, bad)
        assert mutated != readme_text
        with pytest.raises(AssertionError):
            _verify_research_readme_provenance_paragraph(mutated, counts, live_prefixes)


def _has_pdftotext(check: str, capsys) -> bool:
    """Say in the output of a passing run that a check of the PDF was left out."""
    if shutil.which("pdftotext"):
        return True
    with capsys.disabled():
        print(f"\nSKIPPED {check}: pdftotext unavailable")
    return False


def _figure_order_map(qmd_text: str) -> dict[str, int]:
    code_span = re.compile(r"(`+)([^`]+)\1")
    prose = code_span.sub("", qmd_text)
    figs = [
        m.group(1) or m.group(2)
        for m in re.finditer(
            r"(?:!\[.*?\]\([^)]*\)\{#(fig-[\w-]+)|\\label\{(fig-[\w-]+)\})",
            prose,
            re.DOTALL,
        )
    ]
    return {fid: idx for idx, fid in enumerate(figs, 1)}


def _appendix_letter_map(qmd_text: str) -> dict[str, str]:
    app_sections = [
        m.group(1)
        for line in qmd_text.split(r"\appendix", 1)[1].splitlines()
        if (m := re.match(r"^##\s+.*\{#(sec-[\w-]+)\}$", line))
    ]
    return {sid: chr(ord("A") + i) for i, sid in enumerate(app_sections)}


def _synthetic_lineage_pdf_text(qmd_text: str) -> str:
    fig_map = _figure_order_map(qmd_text)
    app_map = _appendix_letter_map(qmd_text)
    rendered = re.sub(
        r"\[-@(fig-atlas-\d+)\]",
        lambda m: str(fig_map[m.group(1)]),
        qmd_text.replace("**", ""),
    )
    return re.sub(
        r"\[-@(sec-[\w-]+)\]",
        lambda m: app_map.get(m.group(1), m.group(0)),
        rendered,
    )


def _verify_nn_lineage_table(
    qmd_text: str,
    tex_text: str | None = None,
    pdf_path: Path | None = None,
    pdf_text: str | None = None,
) -> list[list[int]]:
    fig_num = _figure_order_map(qmd_text)

    lines = qmd_text.splitlines()
    header_idx = next(
        i for i, line in enumerate(lines) if line.startswith("| Neural Family & ")
    )
    caption_idx = next(
        i
        for i in range(header_idx + 2, len(lines))
        if lines[i].startswith(": Seven foundational neural architecture families")
    )
    assert "{#tbl-nn-lineage" in lines[caption_idx]
    rows = [
        line for line in lines[header_idx + 2 : caption_idx] if line.startswith("| ")
    ]
    assert len(rows) == 7

    expected_printed_per_row: list[list[int]] = []
    expected_refs_per_row: list[list[str]] = []
    for idx, row in enumerate(rows, 1):
        first_col = row.strip("| ").split(" | ", 1)[0]
        assert first_col.startswith(f"**{idx}. "), first_col
        assert not re.search(r"`\d+`", first_col), (
            f"Row {idx} still contains backticked file number: {first_col}"
        )
        refs = re.findall(r"\[-@fig-atlas-(\d+)\]", first_col)
        assert refs, f"Row {idx} lacks [-@fig-atlas-<N>] cross-references: {first_col}"
        expected_refs_per_row.append([f"fig-atlas-{n}" for n in refs])

        # Expand both single refs and contiguous [-@fig-atlas-A]–[-@fig-atlas-B] spans.
        for a, b in re.findall(
            r"\[-@fig-atlas-(\d+)\]–\[-@fig-atlas-(\d+)\]", first_col
        ):
            span_nums = []
            for k in range(int(a), int(b) + 1):
                fid = f"fig-atlas-{k}"
                assert fid in fig_num, f"Undefined figure {fid} in range {a}–{b}"
                span_nums.append(fig_num[fid])
            assert span_nums == list(range(span_nums[0], span_nums[-1] + 1)), (
                f"Atlas span {a}–{b} is non-contiguous in printed order: {span_nums}"
            )

        printed = []
        for n in refs:
            fid = f"fig-atlas-{n}"
            assert fid in fig_num, f"Undefined figure {fid} in row {idx}"
            printed.append(fig_num[fid])
        expected_printed_per_row.append(printed)

    # Verify paper.tex and (when pdftotext is installed) the printed PDF numbers as well.
    if tex_text is not None:
        tex_table = tex_text.split(r"\label{tbl-nn-lineage}", 1)[1].split(
            r"\end{longtable}", 1
        )[0]
        body = tex_table.split(r"\endlastfoot", 1)[1]
        raw_tex_rows = [
            chunk.strip() for chunk in body.split(r"\\") if r"\textbf{" in chunk
        ]
        assert len(raw_tex_rows) == 7
        for idx, (tex_row, exp_refs) in enumerate(
            zip(raw_tex_rows, expected_refs_per_row, strict=True), 1
        ):
            tex_col1 = re.split(r"(?<!\\)&", tex_row, maxsplit=1)[0]
            assert not re.search(r"\\texttt\{\d+\}", tex_col1), (
                f"paper.tex row {idx} still has bare plate number: {tex_col1}"
            )
            found_refs = re.findall(r"\\ref\{(fig-atlas-\d+)\}", tex_col1)
            assert found_refs == exp_refs, (idx, found_refs, exp_refs)

    if pdf_path is not None or pdf_text is not None:
        raw_pdf = (
            pdf_text
            if pdf_text is not None
            else subprocess.check_output(
                ["pdftotext", str(pdf_path), "-"],
                cwd=ROOT,
                encoding="utf-8",
            )
        )
        # The table cells wrap, so compare without spaces and line breaks.
        compact = "".join(raw_pdf.split())
        app_letter = _appendix_letter_map(qmd_text)
        for row in rows:
            first_col = row.strip("| ").split(" | ", 1)[0].replace("**", "")
            printed_col = re.sub(
                r"\[-@(fig-atlas-\d+)\]",
                lambda m: str(fig_num[m.group(1)]),
                first_col,
            )
            printed_col = re.sub(
                r"\[-@(sec-[\w-]+)\]",
                lambda m: app_letter[m.group(1)],
                printed_col,
            )
            label = re.search(
                r"\w+ \(Figs?\. \d+(?:[–, ]+\d+)*(?:, App\. [A-Z]+)?\)$",
                printed_col,
            )
            assert label, f"No figure numbers in {first_col}"
            compact_col = "".join(printed_col.split())
            assert re.search(rf"(?<!\d){re.escape(compact_col)}", compact), (
                f"The PDF does not print: {printed_col}"
            )

    return expected_printed_per_row


def test_nn_lineage_table_figure_references_and_f05_numbers(capsys, tmp_path: Path):
    tex_path = ROOT / "paper/paper.tex"
    pdf_path = (
        ROOT / "paper/paper.pdf"
        if _has_pdftotext("printed figure numbers of the network families", capsys)
        else None
    )
    printed_rows = _verify_nn_lineage_table(
        PAPER,
        tex_path.read_text(encoding="utf-8") if tex_path.is_file() else None,
        pdf_path,
    )
    # Row 4 (industry graph, study-86-atlas) must map to its printed figure number.
    row4_num = _figure_order_map(PAPER)["fig-atlas-86"]
    row7_last = _figure_order_map(PAPER)["fig-atlas-103"]
    assert printed_rows[3] == [row4_num]

    # Negative probes for @tbl-nn-lineage: bare file number, missing target, stale .tex,
    # or numeric prefix collisions in PDF text (e.g. Fig. 650 for Fig. 65, or 78–820 for 78–82).
    with pytest.raises(AssertionError, match="backticked file number"):
        _verify_nn_lineage_table(PAPER.replace("(Fig. [-@fig-atlas-86])", "(`86`)"))
    with pytest.raises(AssertionError, match="Undefined figure fig-atlas-999"):
        _verify_nn_lineage_table(
            PAPER.replace("(Fig. [-@fig-atlas-86])", "(Fig. [-@fig-atlas-999])")
        )
    bad_sync_tex = (
        r"\label{tbl-nn-lineage}\endlastfoot"
        r"\textbf{1. A} (\ref{fig-atlas-64}, \ref{fig-atlas-70}--\ref{fig-atlas-79}, \ref{fig-atlas-109}--\ref{fig-atlas-112}) & x\\"
        r"\textbf{2. B} (\ref{fig-atlas-62}, \ref{fig-atlas-80}--\ref{fig-atlas-81}) & x\\"
        r"\textbf{3. C} (\ref{fig-atlas-63}, \ref{fig-atlas-65}, \ref{fig-atlas-94}--\ref{fig-atlas-98}, \ref{fig-atlas-113}--\ref{fig-atlas-114}) & x\\"
        r"\textbf{4. D} (\texttt{86}) & x\\"
        r"\textbf{5. E} (\ref{fig-atlas-82}--\ref{fig-atlas-85}, \ref{fig-atlas-91}, \ref{fig-atlas-115}--\ref{fig-atlas-116}, \ref{fig-atlas-118}, \ref{fig-atlas-121}--\ref{fig-atlas-122}) & x\\"
        r"\textbf{6. F} (\ref{fig-atlas-67}, \ref{fig-atlas-75}, \ref{fig-atlas-89}--\ref{fig-atlas-90}, \ref{fig-atlas-92}--\ref{fig-atlas-93}, \ref{fig-atlas-117}, \ref{fig-atlas-119}--\ref{fig-atlas-120}) & x\\"
        r"\textbf{7. G} (\ref{fig-atlas-99}--\ref{fig-atlas-103}) & x"
        r"\end{longtable}"
    )
    with pytest.raises(AssertionError, match="bare plate number"):
        _verify_nn_lineage_table(PAPER, bad_sync_tex)
    if _has_git_commit("80d4b48"):
        old_tex = _git_blob_bytes("80d4b48", "paper/paper.tex")
        assert old_tex is not None
        with pytest.raises(AssertionError, match="bare plate number"):
            _verify_nn_lineage_table(PAPER, old_tex.decode("utf-8"))
    synthetic_pdf = _synthetic_lineage_pdf_text(PAPER)
    _verify_nn_lineage_table(PAPER, pdf_text=synthetic_pdf)
    old_app = _appendix_letter_map(PAPER)["sec-app-coupled-nn"]
    next_app = chr(ord(old_app) + 1)
    shifted_qmd = PAPER.replace(
        r"\appendix",
        "![Extra](figures/study-01.pdf){#fig-extra-before-appendix}\n\n"
        r"\appendix"
        "\n\n## Extra Appendix {#sec-app-extra-shift}\n",
        1,
    )
    assert _appendix_letter_map(shifted_qmd)["sec-app-coupled-nn"] == next_app
    shifted_pdf = _synthetic_lineage_pdf_text(shifted_qmd)
    shifted_rows = _verify_nn_lineage_table(shifted_qmd, pdf_text=shifted_pdf)
    assert shifted_rows[3] == [row4_num + 1]
    with pytest.raises(
        AssertionError,
        match=rf"The PDF does not print:.*App\. {re.escape(next_app)}\)",
    ):
        _verify_nn_lineage_table(
            shifted_qmd,
            pdf_text=shifted_pdf.replace(
                f"App. {next_app})",
                f"App. {old_app})",
            ),
        )
    for old_frag, bad_frag in (
        (f"Fig. {row4_num})", f"Fig. {row4_num}0)"),
        (f"–{row7_last},", f"–{row7_last}0,"),
    ):
        with pytest.raises(AssertionError, match="The PDF does not print:"):
            _verify_nn_lineage_table(
                PAPER,
                pdf_text=synthetic_pdf.replace(old_frag, bad_frag),
            )
    if pdf_path is not None:
        live_pdf_txt = subprocess.check_output(
            ["pdftotext", str(pdf_path), "-"],
            cwd=ROOT,
            encoding="utf-8",
        )
        for old_frag, bad_frag in (
            (f"Fig. {row4_num})", f"Fig. {row4_num}0)"),
            (f"–{row7_last},", f"–{row7_last}0,"),
            ("4. Graph", "14. Graph"),
        ):
            assert old_frag in live_pdf_txt, old_frag
            with pytest.raises(AssertionError, match="The PDF does not print:"):
                _verify_nn_lineage_table(
                    PAPER,
                    pdf_text=live_pdf_txt.replace(old_frag, bad_frag),
                )
        if _has_git_commit("80d4b48"):
            old_pdf = _git_blob_bytes("80d4b48", "paper/paper.pdf")
            assert old_pdf is not None
            old_pdf_file = tmp_path / "old-80d4b48-paper.pdf"
            old_pdf_file.write_bytes(old_pdf)
            with pytest.raises(AssertionError, match="The PDF does not print:"):
                _verify_nn_lineage_table(PAPER, pdf_path=old_pdf_file)

    # F-05 item 2: five TDNN/TCN/patch variants over windows of 21 to 126 days.
    locked_w = load(ROOT / "research/round-16-tdnn/val16.json")[
        "locked_windows_per_architecture"
    ]
    assert len(locked_w) == 5 and (min(locked_w.values()), max(locked_w.values())) == (
        21,
        126,
    )
    conv_para = claim(
        "**3. Convolutions, classic and dilated time-delay networks, and self-attention"
    )
    assert "five 63-day TDNN/TCN/patch variants" not in conv_para
    assert (
        f"five TDNN/TCN/patch variants over windows of {min(locked_w.values())} "
        f"to {max(locked_w.values())} days"
    ) in conv_para

    # F-05 item 3: no-delay ($2.9 vs 2.7M) vs fair-measure ($2.80 vs 2.77M) hybrid wealth.
    hybrid_para = claim("**None was reliably better than the rhythm alone.**")
    assert (
        "Without delay it ends at \\$2.9 instead of 2.7 million, on the fair measure "
        "only at \\$2.80 instead of 2.77 million. Only four of its nine runs beat the "
        "rhythm, and we designed it after seeing the others fail."
    ) in hybrid_para

    # F-05 item 4: 53% to 75% Bitcoin holding share in both places (Joint holds 53.5%).
    assert "54% to 75%" not in PAPER
    assert PAPER.count("53% to 75% of days") == 2

    # F-05 item 5: Round 18 ($679,308 at every delay) vs Round 19 ($618,046 on average).
    btc18 = load(ROOT / "research/round-18-horizons/test18.json")["models_holdout"][
        "BUY_HOLD_BTC"
    ]["portfolio"]
    btc19 = load(R19 / "test19.json")["strategies"]["Always Bitcoin"]
    assert all(
        round(v) == round(btc18["mean_0_5d_final"]) == 679308
        for v in btc18["delay_finals"]
    )
    assert round(btc19["mean_later"]) == 618046
    r19_para = claim(
        "**Self-organizing and self-modifying allocation networks (Round 19).**"
    )
    assert (
        f"The delayed values of holding Bitcoin differ between the two rounds: "
        f"Round 18 does not delay the holding (\\${btc18['mean_0_5d_final']:,.0f} at "
        f"every delay), while Round 19 holds Treasury bills until the delayed purchase "
        f"(\\${btc19['mean_later']:,.0f} on average)."
    ) in r19_para


def _number_satisfies_schema_bounds(spec: dict[str, object], value: object) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    val = float(value)
    if not math.isfinite(val):
        return False
    if "minimum" in spec and val < float(spec["minimum"]):  # type: ignore[arg-type]
        return False
    if "exclusiveMinimum" in spec and val <= float(spec["exclusiveMinimum"]):  # type: ignore[arg-type]
        return False
    if "maximum" in spec and val > float(spec["maximum"]):  # type: ignore[arg-type]
        return False
    return not (
        "exclusiveMaximum" in spec and val >= float(spec["exclusiveMaximum"])  # type: ignore[arg-type]
    )


def test_backtest_policy_schema_rejects_unit_cascade_tolerance():
    schema = load(ROOT / "configuration/backtest-policy.schema.json")
    policy = load(ROOT / "configuration/backtest-policy.json")
    tol_spec = schema["properties"]["scorecard"]["properties"][
        "legacy_cascade_conservation_abs_tol"
    ]
    assert tol_spec == {
        "type": "number",
        "exclusiveMinimum": 0.0,
        "exclusiveMaximum": 1.0,
    }
    assert not _number_satisfies_schema_bounds(tol_spec, 1.0)
    assert not _number_satisfies_schema_bounds(tol_spec, 0.0)
    assert _number_satisfies_schema_bounds(tol_spec, 0.999999)
    assert _number_satisfies_schema_bounds(
        tol_spec, policy["scorecard"]["legacy_cascade_conservation_abs_tol"]
    )

    if _has_git_commit("80d4b48"):
        old_blob = _git_blob_bytes(
            "80d4b48", "configuration/backtest-policy.schema.json"
        )
        assert old_blob is not None
        old_spec = json.loads(old_blob.decode("utf-8"))["properties"]["scorecard"][
            "properties"
        ]["legacy_cascade_conservation_abs_tol"]
        assert _number_satisfies_schema_bounds(old_spec, 1.0)


_PRERELEASE_WORKSPACE_QUALIFICATION_RE = re.compile(
    r"\b(?:active|current)\s+`?powsec-core`?\s+and\s+`?powsec-cli`?\s+`?2\.2\.0-[A-Za-z0-9.-]+`?\s+workspace\b",
    re.IGNORECASE,
)


def _verify_release_invariant_workspace_qualification(
    text: str, *, require_backticks: bool = True
) -> None:
    compact = re.sub(r"\s+", " ", text)
    assert not _PRERELEASE_WORKSPACE_QUALIFICATION_RE.search(compact), (
        "workspace qualification sentence still names a prerelease active/current workspace"
    )
    if require_backticks:
        assert "added in `2.2.0-alpha.1`" in compact
        assert (
            "the current `powsec-core` and `powsec-cli` workspace passes 893 automated Rust tests"
            in compact
        )
    else:
        assert "added in 2.2.0-alpha.1" in compact
        assert (
            "the current powsec-core and powsec-cli workspace passes 893 automated Rust tests"
            in compact
        )
    assert (
        "1,943 mutants generated across 19 changed Rust files in nine scopes, while the other 17 scopes had no mutants in the diff; 1,880 were caught and 63 did not compile, and none went unnoticed or timed out"
        in compact
    )


def test_workspace_qualification_sentence_is_release_invariant(capsys):
    _verify_release_invariant_workspace_qualification(PAPER)

    cargo_toml = tomllib.loads(
        (ROOT / "programs/rust/Cargo.toml").read_text(encoding="utf-8")
    )
    ws_version = cargo_toml["workspace"]["package"]["version"]
    pdf_path = ROOT / "paper/paper.pdf"
    if "-" not in ws_version and _has_pdftotext("release sentence in the PDF", capsys):
        pdf_txt = subprocess.check_output(
            ["pdftotext", str(pdf_path), "-"],
            cwd=ROOT,
            encoding="utf-8",
        )
        _verify_release_invariant_workspace_qualification(
            pdf_txt, require_backticks=False
        )

    if _has_git_commit("80d4b48"):
        old_qmd = _git_blob_bytes("80d4b48", "paper/paper.qmd")
        assert old_qmd is not None
        with pytest.raises(
            AssertionError,
            match="still names a prerelease active/current workspace",
        ):
            _verify_release_invariant_workspace_qualification(old_qmd.decode("utf-8"))


def test_december_24_pretrade_wording_consistency(capsys):
    compact_qmd = " ".join(PAPER.split())
    assert "six held bitcoin" not in compact_qmd.lower()
    assert (
        "On December 24, before trading began, six of them called for bitcoin and seven for world shares."
        in compact_qmd
    )
    assert (
        "For December 24, before trading began, six strategies called for bitcoin and seven for world shares."
        in compact_qmd
    )

    pdf_path = ROOT / "paper/paper.pdf"
    if _has_pdftotext("December 24 pre-trade wording in the PDF", capsys):
        pdf_txt = " ".join(
            subprocess.check_output(
                ["pdftotext", str(pdf_path), "-"],
                cwd=ROOT,
                encoding="utf-8",
            ).split()
        )
        assert "six held bitcoin" not in pdf_txt.lower()
        assert (
            "For December 24, before trading began, six strategies called for bitcoin and seven for world shares."
            in pdf_txt
        )
