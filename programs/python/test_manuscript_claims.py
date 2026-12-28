"""Check manuscript claims against the archived experiments, not page numbers."""

import ast
import csv
import json
import math
import os
import re
import subprocess
import sys
from itertools import product
from pathlib import Path
from statistics import fmean
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

import trade_signal

ROOT = Path(__file__).resolve().parents[2]
PAPER = (ROOT / "paper/paper.qmd").read_text(encoding="utf-8")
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


def test_round_20_settling_and_adjoint_diagnostics():
    results = load(R20 / "results20.json")
    comparison = results["normalization_tri_comparison"]
    settling = claim("**Failure 1: Initial four-tick")
    assert "purged out-of-fold (OOF) coupling and a 32-tick cap" in settling
    assert f"`100.0%` of the `{results['sessions']:,}` test days" in settling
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


def early_plan_test_counts():
    """Main tests of the two plans with neither a logged nor a sealed hash, and all."""
    plans = (ROOT / "research/PLANS.md").read_text(encoding="utf-8")
    file_date_only = set(
        re.findall(
            r"^\|[^|]*\]\(([^)]+)\)[^|]*\| `[0-9a-f]{64}` \| Not logged; file date",
            plans,
            re.MULTILINE,
        )
    )
    master = read_csv(ROOT / "supplementary/all-models-master.csv")
    with_main_tests = {
        row["plan_reference"].removeprefix("research/")
        for row in master
        if row["role_or_kind"] in ("test", "primary_test")
    }
    assert file_date_only & with_main_tests == {
        "first-comparison/PLAN.txt",
        "round-1/PLAN.txt",
    }
    stages = {
        row["stage_id"]: int(row["primary_tests_count"])
        for row in read_csv(ROOT / "supplementary/executive-summary.csv")
    }
    development = sum(
        row["plan_reference"] == "research/round-1/PLAN.txt"
        and row["role_or_kind"] == "test"
        for row in master
    )
    return stages["S02"], development, stages["TOTAL"]


def plan_hash_statement_is_qualified(text, counts):
    first, development, total = counts
    plain = text.replace("`", "")
    return "written and hashed locally before" not in plain and all(
        re.search(pattern, plain)
        for pattern in (
            r"two early (?:ones|exceptions|plans)",
            rf"first comparison(?: \(| with ){first} main tests",
            rf"Round 1(?: development)?(?: \(| with ){development}\b",
            rf"together {first + development} of {total}\b",
            r"research/PLANS\.md",
        )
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
        "zenodo": load(ROOT / "paper/.zenodo.json")["description"],
        "supplementary": catalog_line,
    }


def test_plan_hash_statements_name_the_two_exceptions():
    counts = early_plan_test_counts()
    assert counts == (37, 12, 338)
    for place, text in plan_hash_statements().items():
        assert plan_hash_statement_is_qualified(text, counts), place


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
    assert not plan_hash_statement_is_qualified(old, early_plan_test_counts())


# Retracted words on active pages. Left out: review records, change logs, the issue
# record, frozen acceptance pages, bibliography records (other authors' titles),
# scratch data, and every file that a HASHES*.txt log seals.
RETRACTED = re.compile(
    r"pre[-‑ ]?(?:register|registration)|out[-‑ ]of[-‑ ]sample", re.IGNORECASE
)
SKIPPED_DIRS = {
    ".git",
    ".pytest_cache",
    ".ruff_cache",
    ".venv",
    "__pycache__",
    "literature",
    "node_modules",
    "reviews",
    "scratch",
    "target",
}
SKIPPED_FILES = {"CHANGELOG.md", "KNOWN-ISSUES.md"}
# Phrases in a statistical sense, not about the period after February 2026.
ALLOWED_PHRASES = {
    "concept/CONCEPT.md": ("prospective out-of-sample claims",),
    "concept/PRIOR-ART-EVALUATION.md": ("independent out-of-sample realizations",),
    "docs/MILESTONES.md": ("fresh out-of-sample discipline",),
    "paper/figures/README.md": ("out-of-sample test metrics",),
    "research/checks/round-13-second-program/README.md": ("lowers out-of-sample AUC",),
    "research/round-18-horizons/README.md": (
        "historical out-of-sample backtest",
        "collapsed out-of-sample AUCs",
        "Out-of-sample `2020–2026` holdout",
        "`7 x 6` out-of-sample holdout matrix",
        "shifts out-of-sample relative",
        "Out-of-sample 3-pair AUCs",
    ),
    "research/round-20-coupled-rust/README.md": ("not blind out-of-sample evidence",),
}
FIGURE_2 = "paper/figures/fig2-table3-scorecard-comparison.svg"


def sealed_files():
    sealed = set()
    for log in (ROOT / "research").rglob("HASHES*.txt"):
        for name in re.findall(
            r"\b[0-9a-f]{64}\s+(\S+)", log.read_text(encoding="utf-8")
        ):
            sealed.add((log.parent / name).resolve())
    return sealed


def active_pages():
    sealed = sealed_files()
    for directory, subdirectories, files in os.walk(ROOT):
        subdirectories[:] = sorted(set(subdirectories) - SKIPPED_DIRS)
        for file in sorted(files):
            path = Path(directory) / file
            name = path.relative_to(ROOT).as_posix()
            if (
                path.suffix in (".md", ".html")
                and file not in SKIPPED_FILES
                and not (name.startswith("docs/showcase/") and path.suffix == ".html")
                and path.resolve() not in sealed
            ):
                yield name


def retracted_words(name, text):
    for phrase in ALLOWED_PHRASES.get(name, ()):
        text = text.replace(phrase, "")
    return RETRACTED.findall(text)


def test_retracted_words_are_absent_from_active_pages():
    names = [*active_pages(), FIGURE_2]
    assert {
        "BINDING-REQUIREMENTS.md",
        "VISION.html",
        "docs/MILESTONES.md",
        "docs/PROJECT-STATUS.md",
        "research/round-14-simrepair/README.md",
        "research/round-19-selforg/README.md",
    } <= set(names)
    found = {
        name: words
        for name in names
        if (words := retracted_words(name, (ROOT / name).read_text(encoding="utf-8")))
    }
    assert not found


@pytest.mark.parametrize(
    ("name", "old"),
    [
        ("VISION.html", "but failed both pre-registered 1990–2026 primary tests"),
        ("docs/MILESTONES.md", "under pre-registered temporal validation/test splits"),
        ("docs/MILESTONES.md", "All pre-registered exogenous-signal network studies"),
        ("docs/PROJECT-STATUS.md", "Table 3 out-of-sample backtest scorecard engine"),
        ("docs/PROJECT-STATUS.md", "`34` out-of-sample filings across `9` tickers"),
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
