"""Check manuscript claims against the archived experiments, not page numbers."""

import csv
import json
import math
import re
from itertools import product
from pathlib import Path
from statistics import fmean

import pytest

import trade_signal

ROOT = Path(__file__).resolve().parents[2]
PAPER = (ROOT / "paper/paper.qmd").read_text(encoding="utf-8")
R10 = ROOT / "research/round-10-strategy"
R11 = ROOT / "research/round-11-strategy"
R19 = ROOT / "research/round-19-selforg"
R20 = ROOT / "research/round-20-coupled-rust"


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
