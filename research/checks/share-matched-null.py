#!/usr/bin/env python3
"""Uniform vs. asset-share-matched random-strategy null audit for Round 9 (and Round 10 Joint).

Reconstructs the 1,753-session Round 9 evaluation ledger (2020-01-02 through 2026-12-22)
solely from committed repository CSV artifacts and evaluates all 17 tested Round 9
strategies, the 2 model-free crude rules, passive Bitcoin, and the Round 10 Joint model
("Either alarm") against two 10,000-draw random-strategy ("chimpanzee") nulls:

  1. Uniform asset-share null (1/3 BTC, 1/3 MSCI, 1/3 T-bill), matching switch rate only.
  2. Empirical asset-share-matched reversible Markov null, matching both each strategy's
     empirical BTC / MSCI / T-bill holding shares pi = (pi_B, pi_M, pi_T) and its switch
     rate r = changes / (T - 1) via P_ij = (1 - q) * delta_ij + q * pi_j with initial
     draw a_0 ~ pi and q = min(1, r / (1 - sum(pi^2))).

Includes built-in positive and negative regression checks (--test), including the
negative case that a constant (or near-constant) Bitcoin position does not pass the
share-matched comparison.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

SEED_BASE = 20261224
NUM_DRAWS = 10000
FEES = np.array([0.002, 0.0005, 0.0002], dtype=float)
ENTRY_LOG = np.log1p(-FEES)
SWITCH_LOG = ENTRY_LOG[:, None] + ENTRY_LOG[None, :]
np.fill_diagonal(SWITCH_LOG, 0.0)


def locate_repo_root(start: Path | None = None) -> Path:
    """Resolve the repository root from either research/checks/ or a run.py work tree."""
    here = (start or Path(__file__).resolve()).parent
    for candidate in (here.parent.parent, here.parent / "repository", here.parent.parent / "repository"):
        if (candidate / "research/checks/round-9-second-program/positions.csv").is_file():
            return candidate
    raise FileNotFoundError(
        "Cannot locate repository root containing research/checks/round-9-second-program/positions.csv"
    )


def load_committed_returns_and_positions(
    repo_root: Path, prices_csv: Path | None = None
) -> tuple[np.ndarray, np.ndarray, dict[str, np.ndarray], np.ndarray]:
    """Load 1,753 daily (BTC, MSCI, TBILL) log returns and discrete asset trajectories."""
    pos_path = repo_root / "research/checks/round-9-second-program/positions.csv"
    with pos_path.open(newline="", encoding="utf-8") as handle:
        pos_rows = list(csv.DictReader(handle))

    days = np.array([row["held_from_close_of"] for row in pos_rows], dtype="datetime64[D]")
    names = [k for k in pos_rows[0].keys() if k != "held_from_close_of"]
    positions = {
        name: np.array(["BMT".index(row[name]) for row in pos_rows], dtype=np.int8)
        for name in names
    }

    calls10_path = repo_root / "research/round-10-strategy/calls10.csv"
    with calls10_path.open(newline="", encoding="utf-8") as handle:
        c10_rows = list(csv.DictReader(handle))
    if len(c10_rows) != len(days):
        raise ValueError(f"Expected {len(days)} rows in calls10.csv, got {len(c10_rows)}")
    joint_pos = np.array(
        ["BMT".index(row["Either alarm | asset"]) for row in c10_rows], dtype=np.int8
    )

    if prices_csv is not None:
        with prices_csv.open(newline="", encoding="utf-8") as handle:
            hdr, *prows = list(csv.reader(handle))
        arr = np.array(prows)
        if hdr[1:] != ["BTC", "MSCI", "TBILL"]:
            raise ValueError(f"Unexpected prices.csv columns: {hdr}")
        p_dates = arr[:, 0].astype("datetime64[D]")
        p_vals = arr[:, 1:].astype(float)
        first = len(p_vals) - 1 - len(days)
        if not np.array_equal(days, p_dates[first:-1]):
            raise ValueError("prices.csv dates do not align with positions.csv")
        ret = np.diff(np.log(p_vals[first:]), axis=0)
        return days, ret, positions, joint_pos

    calls9_path = repo_root / "research/round-9-strategy/calls9.csv"
    with calls9_path.open(newline="", encoding="utf-8") as handle:
        c9_rows = list(csv.DictReader(handle))
    if len(c9_rows) != len(days):
        raise ValueError(f"Expected {len(days)} rows in calls9.csv, got {len(c9_rows)}")

    r_btc = np.log1p(np.array([float(r["bitcoin_next_day_pct"]) / 100.0 for r in c9_rows]))
    r_msci = np.log1p(np.array([float(r["shares_next_day_pct"]) / 100.0 for r in c9_rows]))

    calls8_path = repo_root / "research/round-8-strategy/calls.csv"
    with calls8_path.open(newline="", encoding="utf-8") as handle:
        c8_rows = list(csv.DictReader(handle))
    bills_30d = {r["day"]: np.log1p(float(r["bills_30d_pct"]) / 100.0) for r in c8_rows}
    all_closes = np.append(days, np.datetime64("2026-12-23"))
    r_tbill = np.zeros(len(days), dtype=float)
    last_daily_tbill = 0.0
    for idx, day in enumerate(days):
        day_str = str(day)
        if day_str in bills_30d:
            end_idx = int(all_closes.searchsorted(day + np.timedelta64(30, "D"), side="right")) - 1
            last_daily_tbill = bills_30d[day_str] / max(end_idx - idx, 1)
        r_tbill[idx] = last_daily_tbill

    avg_assets = [r["Average of nine models | asset"] for r in c9_rows]
    avg_bits = [float(r["Average of nine models | bits"]) for r in c9_rows]
    for idx, asset in enumerate(avg_assets):
        if asset == "T":
            prev = avg_assets[idx - 1] if idx > 0 else None
            sw_ln = (
                ENTRY_LOG[2]
                if idx == 0
                else (SWITCH_LOG["BMT".index(prev), 2] if prev != "T" else 0.0)
            )
            r_tbill[idx] = r_btc[idx] + avg_bits[idx] * np.log(2.0) - sw_ln

    ret = np.column_stack([r_btc, r_msci, r_tbill])
    return days, ret, positions, joint_pos


def log_net_wealth(assets: np.ndarray, ret: np.ndarray) -> float:
    """Net cumulative log wealth multiplier from a discrete {0, 1, 2} daily trajectory."""
    daily = ret[np.arange(len(ret)), assets].sum()
    sw = SWITCH_LOG[assets[:-1], assets[1:]].sum() if len(assets) > 1 else 0.0
    return float(daily + ENTRY_LOG[assets[0]] + sw)


def upper_tail_p(observed: float, null_draws: np.ndarray) -> float:
    """Conservative Monte Carlo upper-tail p-value (1 + #{null >= obs - 1e-12}) / (1 + B)."""
    return float((1 + int((null_draws >= observed - 1e-12).sum())) / (1 + len(null_draws)))


def build_share_matched_markov(
    pi: np.ndarray, changes: int, n_days: int, *, min_changes: int = 0
) -> tuple[np.ndarray, np.ndarray, float]:
    """Construct the reversible 3-state Markov matrix P matching stationary pi and switch rate."""
    pi_norm = np.asarray(pi, dtype=float)
    pi_norm = pi_norm / pi_norm.sum()
    eff_changes = max(int(changes), int(min_changes))
    denom = 1.0 - float(np.sum(pi_norm**2))
    if eff_changes <= 0 or denom <= 1e-15 or n_days <= 1:
        return pi_norm, np.eye(3, dtype=float), 0.0
    target_rate = eff_changes / (n_days - 1)
    q = min(1.0, target_rate / denom)
    trans = (1.0 - q) * np.eye(3, dtype=float) + q * pi_norm[None, :]
    achieved_rate = float(np.sum(pi_norm * (1.0 - np.diag(trans))))
    return pi_norm, trans, achieved_rate


def simulate_uniform_null(
    ret: np.ndarray,
    totals: np.ndarray,
    changes: int,
    rng: np.random.Generator,
    *,
    draws: int = NUM_DRAWS,
) -> np.ndarray:
    """Exact Round 9 uniform (1/3, 1/3, 1/3) geometric-run null from recalc9.py."""
    n_days = len(ret)
    q = max(int(changes), 1) / n_days
    cur = rng.integers(3, size=draws)
    start = np.zeros(draws, dtype=int)
    net = ENTRY_LOG[cur].copy()
    live = np.arange(draws)
    while len(live):
        stop = np.minimum(n_days, start[live] + rng.geometric(q, len(live)))
        net[live] += totals[stop, cur[live]] - totals[start[live], cur[live]]
        start[live] = stop
        live = live[stop < n_days]
        if len(live):
            nxt = (cur[live] + rng.integers(1, 3, size=len(live))) % 3
            net[live] += SWITCH_LOG[cur[live], nxt]
            cur[live] = nxt
    return net


def simulate_markov_null(
    ret: np.ndarray,
    totals: np.ndarray,
    pi: np.ndarray,
    changes: int,
    rng: np.random.Generator,
    *,
    draws: int = NUM_DRAWS,
    min_changes: int = 0,
) -> np.ndarray:
    """Simulate B stationary Markov random-strategy paths via geometric holding runs."""
    n_days = len(ret)
    pi_norm, trans, _ = build_share_matched_markov(
        pi, changes, n_days, min_changes=min_changes
    )
    cdf0 = np.cumsum(pi_norm)
    cur = np.minimum(2, np.searchsorted(cdf0, rng.random(draws)))
    p_exit = 1.0 - np.diag(trans)
    if np.all(p_exit <= 1e-15):
        return ENTRY_LOG[cur] + (totals[n_days, cur] - totals[0, cur])

    jump_first_prob = np.zeros(3, dtype=float)
    for state in range(3):
        p1 = trans[state, (state + 1) % 3]
        p2 = trans[state, (state + 2) % 3]
        jump_first_prob[state] = p1 / (p1 + p2) if (p1 + p2) > 0.0 else 0.5

    start = np.zeros(draws, dtype=int)
    net = ENTRY_LOG[cur].copy()
    live = np.arange(draws)
    while len(live):
        pe = p_exit[cur[live]]
        safe_pe = np.where(pe > 0.0, pe, 1.0)
        hold_len = np.where(pe > 0.0, rng.geometric(safe_pe), n_days)
        stop = np.minimum(n_days, start[live] + hold_len)
        net[live] += totals[stop, cur[live]] - totals[start[live], cur[live]]
        start[live] = stop
        live = live[stop < n_days]
        if len(live):
            step = np.where(rng.random(len(live)) < jump_first_prob[cur[live]], 1, 2)
            nxt = (cur[live] + step) % 3
            net[live] += SWITCH_LOG[cur[live], nxt]
            cur[live] = nxt
    return net


def holm_step_down(raw_p: dict[str, float], family_size: int | None = None) -> dict[str, float]:
    """Compute step-down Holm-Bonferroni adjusted p-values across a named family."""
    m = family_size if family_size is not None else len(raw_p)
    if m < len(raw_p):
        raise ValueError(f"family_size ({m}) < len(raw_p) ({len(raw_p)})")
    out: dict[str, float] = {}
    running_max = 0.0
    for idx, name in enumerate(sorted(raw_p, key=lambda k: raw_p[k])):
        running_max = min(1.0, max(running_max, raw_p[name] * (m - idx)))
        out[name] = running_max
    return out


def evaluate_round9_nulls(
    repo_root: Path, prices_csv: Path | None = None, draws: int = NUM_DRAWS
) -> dict[str, Any]:
    """Evaluate all Round 9 strategies plus Round 10 Joint under uniform and share-matched nulls."""
    days, ret, positions, joint_pos = load_committed_returns_and_positions(repo_root, prices_csv)
    totals = np.vstack((np.zeros(3, dtype=float), ret.cumsum(axis=0)))
    n_days = len(days)

    eval9 = json.loads((repo_root / "research/round-9-strategy/eval9.json").read_text("utf-8"))
    chimps9 = json.loads((repo_root / "research/round-9-strategy/chimps9.json").read_text("utf-8"))
    joint10 = json.loads((repo_root / "research/round-10-strategy/joint10.json").read_text("utf-8"))

    results: dict[str, dict[str, Any]] = {}
    for idx, (name, assets) in enumerate(positions.items()):
        changes = int(np.count_nonzero(np.diff(assets)))
        shares = np.bincount(assets, minlength=3).astype(float) / n_days
        obs_log = log_net_wealth(assets, ret)

        mc_uniform = simulate_uniform_null(
            ret,
            totals,
            changes,
            np.random.default_rng([SEED_BASE, idx]),
            draws=draws,
        )
        mc_matched = simulate_markov_null(
            ret,
            totals,
            shares,
            changes,
            np.random.default_rng([SEED_BASE, 1000 + idx]),
            draws=draws,
            min_changes=0,
        )

        archived_ev = eval9["value"][name]
        archived_ch = chimps9[name]
        results[name] = {
            "is_primary_17": archived_ch.get("holm") is not None,
            "changes": changes,
            "shares": {
                "BTC": round(float(shares[0]), 6),
                "MSCI": round(float(shares[1]), 6),
                "TBILL": round(float(shares[2]), 6),
            },
            "reconstructed_final_usd": round(100000.0 * float(np.exp(obs_log)), 2),
            "archived_final_usd": round(float(archived_ev["final"]), 2),
            "archived_shift_p": float(archived_ev["p_itself"]),
            "archived_uniform_beats": float(archived_ev["beats_chimps"]),
            "archived_uniform_holm_p": (
                float(archived_ch["holm"]) if archived_ch.get("holm") is not None else None
            ),
            "uniform_beats": float((mc_uniform < obs_log - 1e-12).mean()),
            "uniform_raw_p": upper_tail_p(obs_log, mc_uniform),
            "share_matched_beats": float((mc_matched < obs_log - 1e-12).mean()),
            "share_matched_raw_p": upper_tail_p(obs_log, mc_matched),
        }

    tested_17 = [k for k, v in results.items() if v["is_primary_17"]]
    unif_holm17 = holm_step_down({k: results[k]["uniform_raw_p"] for k in tested_17})
    match_holm17 = holm_step_down({k: results[k]["share_matched_raw_p"] for k in tested_17})
    shift_holm17 = holm_step_down({k: results[k]["archived_shift_p"] for k in tested_17})
    for k in tested_17:
        results[k]["uniform_holm17_p"] = unif_holm17[k]
        results[k]["share_matched_holm17_p"] = match_holm17[k]
        results[k]["archived_shift_holm17_p"] = shift_holm17[k]

    # Round 10 Joint model ("Either alarm")
    j_changes = int(np.count_nonzero(np.diff(joint_pos)))
    j_shares = np.bincount(joint_pos, minlength=3).astype(float) / n_days
    j_obs_log = log_net_wealth(joint_pos, ret)
    j_unif = simulate_uniform_null(
        ret,
        totals,
        j_changes,
        np.random.default_rng([SEED_BASE, 90]),
        draws=draws,
    )
    j_match = simulate_markov_null(
        ret,
        totals,
        j_shares,
        j_changes,
        np.random.default_rng([SEED_BASE, 1090]),
        draws=draws,
        min_changes=0,
    )
    j_unif_p = upper_tail_p(j_obs_log, j_unif)
    j_match_p = upper_tail_p(j_obs_log, j_match)
    joint_summary = {
        "changes": j_changes,
        "shares": {
            "BTC": round(float(j_shares[0]), 6),
            "MSCI": round(float(j_shares[1]), 6),
            "TBILL": round(float(j_shares[2]), 6),
        },
        "reconstructed_final_usd": round(100000.0 * float(np.exp(j_obs_log)), 2),
        "archived_final_usd": round(float(joint10["value"]["Either alarm"]["final"]), 2),
        "uniform_beats": float((j_unif < j_obs_log - 1e-12).mean()),
        "uniform_raw_p": j_unif_p,
        "uniform_holm21_p": min(1.0, j_unif_p * 21),
        "share_matched_beats": float((j_match < j_obs_log - 1e-12).mean()),
        "share_matched_raw_p": j_match_p,
        "share_matched_holm21_p": min(1.0, j_match_p * 21),
    }

    uniform_pass = [k for k in tested_17 if results[k]["uniform_holm17_p"] < 0.05]
    matched_pass = [k for k in tested_17 if results[k]["share_matched_holm17_p"] < 0.05]
    both_random_pass = [k for k in tested_17 if k in uniform_pass and k in matched_pass]

    return {
        "sessions": n_days,
        "first_session": str(days[0]),
        "last_session": str(days[-1]),
        "seed_base": SEED_BASE,
        "draws_per_model": draws,
        "tested_family_size": len(tested_17),
        "uniform_holm17_passed": uniform_pass,
        "share_matched_holm17_passed": matched_pass,
        "both_random_nulls_passed": both_random_pass,
        "strategies": results,
        "round10_joint_model": joint_summary,
    }


def run_self_tests(repo_root: Path, report: dict[str, Any] | None = None) -> None:
    """Verify mathematical invariants, negative cases, and Round 9 findings."""
    days, ret, positions, _ = load_committed_returns_and_positions(repo_root)
    totals = np.vstack((np.zeros(3, dtype=float), ret.cumsum(axis=0)))
    n_days = len(days)
    rep = report if report is not None else evaluate_round9_nulls(repo_root)

    # 1. Reconstructed wealth parity against archived eval9.json across all 20 trajectories.
    for name, row in rep["strategies"].items():
        log_diff = abs(
            np.log(row["reconstructed_final_usd"] / row["archived_final_usd"])
        )
        if log_diff > 0.002:
            raise AssertionError(
                f"Wealth reconstruction drift on {name}: {log_diff:.6f} > 0.002"
            )

    # 2. Exact Markov stationarity pi @ P == pi and switch-rate identity for all trajectories.
    for name, assets in positions.items():
        ch = int(np.count_nonzero(np.diff(assets)))
        pi = np.bincount(assets, minlength=3).astype(float) / n_days
        pi_n, trans, rate = build_share_matched_markov(pi, ch, n_days)
        if not np.allclose(trans.sum(axis=1), 1.0, atol=1e-15):
            raise AssertionError(f"Row sum != 1 on {name}")
        if not np.allclose(pi_n @ trans, pi_n, atol=1e-15):
            raise AssertionError(f"Stationarity failed on {name}: {pi_n @ trans} != {pi_n}")
        expected_rate = 0.0 if (ch == 0 or (pi_n > 0).sum() <= 1) else ch / (n_days - 1)
        if abs(rate - expected_rate) > 1e-15:
            raise AssertionError(
                f"Switch rate mismatch on {name}: {rate} != {expected_rate}"
            )

    # 3. NEGATIVE CASE (required by F-13): A constant 100% Bitcoin position MUST NOT pass
    #    the share-matched random-strategy comparison.
    btc_row = rep["strategies"]["Bitcoin held"]
    if btc_row["share_matched_raw_p"] < 0.05 or btc_row["share_matched_beats"] > 0.0:
        raise AssertionError(
            f"Negative case failed: constant Bitcoin position passed share-matched null ({btc_row})"
        )

    # 4. NEGATIVE CASE 2: A near-constant Bitcoin strategy (1,752 BTC days, 1 T-bill day)
    #    with 1 switch must also fail the share-matched null despite high BTC exposure.
    near_const_btc = np.zeros(n_days, dtype=np.int8)
    near_const_btc[-1] = 2
    obs_near = log_net_wealth(near_const_btc, ret)
    pi_near = np.bincount(near_const_btc, minlength=3).astype(float) / n_days
    mc_near = simulate_markov_null(
        ret,
        totals,
        pi_near,
        1,
        np.random.default_rng([SEED_BASE, 9999]),
        draws=2000,
        min_changes=0,
    )
    p_near = upper_tail_p(obs_near, mc_near)
    if p_near < 0.05:
        raise AssertionError(
            f"Negative case 2 failed: near-constant BTC strategy passed share-matched null (p={p_near})"
        )

    # 5. Round 9 / Round 10 scientific assertions (F-13).
    expected_uniform = {
        "Boosted trees, all data and halving",
        "Rhythm + bubble network",
        "Market stress and credit",
        "Network trained once",
    }
    if set(rep["uniform_holm17_passed"]) != expected_uniform:
        raise AssertionError(
            f"Uniform Holm-17 pass set {rep['uniform_holm17_passed']} != {sorted(expected_uniform)}"
        )
    if rep["both_random_nulls_passed"] != ["Boosted trees, all data and halving"]:
        raise AssertionError(
            f"Expected only Boosted trees to pass both Round-9 random nulls, got {rep['both_random_nulls_passed']}"
        )
    if rep["round10_joint_model"]["share_matched_holm21_p"] >= 0.05:
        raise AssertionError(
            f"Expected Round 10 Joint model to pass share-matched Holm-21, got {rep['round10_joint_model']}"
        )


def print_summary(report: dict[str, Any]) -> None:
    """Print concise comparison table of uniform vs. share-matched random-strategy nulls."""
    print(
        f"Round 9 random-strategy null comparison ({report['sessions']} sessions: "
        f"{report['first_session']}..{report['last_session']}, B={report['draws_per_model']:,}, "
        f"Holm M={report['tested_family_size']})"
    )
    header = (
        f"{'Strategy':44s} {'BTC%':>5s} {'MSCI%':>5s} {'TB%':>5s} {'Sw':>3s} | "
        f"{'Unif%':>6s} {'UnifHolm':>8s} | {'Match%':>6s} {'MatchHolm':>9s}"
    )
    print(header)
    print("-" * len(header))
    ordered = sorted(
        report["strategies"].items(),
        key=lambda kv: (
            not kv[1]["is_primary_17"],
            kv[1].get("share_matched_holm17_p", 2.0),
            -kv[1]["reconstructed_final_usd"],
        ),
    )
    for name, row in ordered:
        sh = row["shares"]
        uh = (
            f"{row['uniform_holm17_p']:.4f}"
            if row.get("uniform_holm17_p") is not None
            else "   n/a"
        )
        mh = (
            f"{row['share_matched_holm17_p']:.4f}"
            if row.get("share_matched_holm17_p") is not None
            else "      n/a"
        )
        print(
            f"{name:44s} {100*sh['BTC']:5.1f} {100*sh['MSCI']:5.1f} {100*sh['TBILL']:5.1f} "
            f"{row['changes']:3d} | {100*row['uniform_beats']:6.2f} {uh:>8s} | "
            f"{100*row['share_matched_beats']:6.2f} {mh:>9s}"
        )
    jm = report["round10_joint_model"]
    jsh = jm["shares"]
    print("-" * len(header))
    print(
        f"{'Round 10 Joint model (Either alarm, M=21)':44s} "
        f"{100*jsh['BTC']:5.1f} {100*jsh['MSCI']:5.1f} {100*jsh['TBILL']:5.1f} "
        f"{jm['changes']:3d} | {100*jm['uniform_beats']:6.2f} {jm['uniform_holm21_p']:8.4f} | "
        f"{100*jm['share_matched_beats']:6.2f} {jm['share_matched_holm21_p']:9.4f}"
    )
    print(
        f"Uniform Holm-17 passes ({len(report['uniform_holm17_passed'])}/17): "
        + ", ".join(report["uniform_holm17_passed"])
    )
    print(
        f"Share-matched Holm-17 passes ({len(report['share_matched_holm17_passed'])}/17): "
        + ", ".join(report["share_matched_holm17_passed"])
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--prices",
        type=Path,
        default=None,
        help="Optional full-precision prices.csv written by export9.py.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit full JSON report to stdout instead of a formatted table.",
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Run positive and negative regression self-tests and exit.",
    )
    args = parser.parse_args(argv)

    repo_root = locate_repo_root()
    report = evaluate_round9_nulls(repo_root, prices_csv=args.prices)
    run_self_tests(repo_root, report=report)

    if args.test:
        print(
            "share-matched-null self-tests passed: stationarity, switch-rate parity, "
            "constant-BTC negative case (p=1.0000), and Round 9/10 Holm audit verified."
        )
        return 0

    if args.json:
        print(json.dumps(report, indent=2, allow_nan=False))
    else:
        print_summary(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
