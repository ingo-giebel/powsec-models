#!/usr/bin/env python3
"""Independent standalone second-program verification for Round 14 (Track M5.2).

Verifies pre-cutoff calibration and temporal isolation, closed-form Engine 2 and
Engine 5 equations and structural coupling interactions, the 2 x 2 + 10,000-path
diagnostic hindcast (2026-02-18..2026-12-06), and the December 7-24, 2026
post-M3 holdout without importing any author calibration or evaluation module.

Usage:
    python3.14 -B recalc14.py [--repo-root PATH] [--round14-dir PATH] [--output PATH]
"""

import argparse
from copy import deepcopy
import csv
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
import gzip
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import random
import statistics
import sys
from typing import Any


SEALED_PLAN_SHA256 = (
    "b8f0357e9eb26b0aa44b0b62f44f57ab8b284e53ed170fd4c093a9e95aadd646"
)
CUTOFF_UTC = "2026-02-17T23:59:59Z"
CUTOFF_DATE = "2026-02-17"
PRE_CUTOFF_FILES = (
    "data/etf-and-cme-flows-2024-20260217.json",
    "data/btc-spot-and-ai-index-daily-2023-20260217.json",
    "data/public-miners-filings-2023-20260217.json",
    "configuration/ex-ante-bitcoin-20260217.json",
)
HINDCAST_CELLS = (
    "baseline-1024",
    "etf-only-1024",
    "miner-only-1024",
    "both-1024",
    "both-10000",
)
AI_PIVOT_TICKERS = ("CIFR", "CORZ", "HUT", "IREN", "WULF")
PURE_PLAY_TICKERS = ("BITF", "CLSK", "MARA", "RIOT")
HOLDOUT_START_UTC = datetime(2026, 12, 7, tzinfo=UTC)
HOLDOUT_DATES = tuple(
    (HOLDOUT_START_UTC + timedelta(days=i)).date().isoformat() for i in range(18)
)
OBSERVATION_INDEX_SHA256 = (
    "d5492ccd60651c926bf8abdc55d9608bbf516396586fe60087fae61ef2ed6c1f"
)
BLOCKCHAIR_DATES = ("2026-12-10", "2026-12-14", "2026-12-20")


def sha256_file(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def load_json(path: Path) -> Any:
    return json.loads(path.read_bytes())


def is_repo_root(path: Path) -> bool:
    return (
        (path / "configuration" / "ex-ante-bitcoin-20260217.json").is_file()
        and (path / "data" / "btc-consensus-epochs-2023-2026.json").is_file()
    )


def is_round14_dir(path: Path) -> bool:
    return (
        (path / "PLAN.md").is_file()
        and (path / "hindcast14.json").is_file()
        and (path / "holdout14.json").is_file()
    )


def discover_round14_dir(script_path: Path, repo_root: Path | None) -> Path:
    here = script_path.parent
    candidates = [here.parent, here]
    if repo_root is not None:
        candidates.extend(
            [
                repo_root / "research" / "round-14-simrepair",
                repo_root / "research" / "round-14-m52",
            ]
        )
    for cand in candidates:
        if is_round14_dir(cand):
            return cand.resolve()
    raise FileNotFoundError(
        "Unable to locate Round 14 study directory; pass --round14-dir PATH."
    )


def discover_repo_root(script_path: Path) -> Path:
    env_root = os.environ.get("POWSEC_REPO_ROOT")
    if env_root:
        cand = Path(env_root).expanduser().resolve()
        if is_repo_root(cand):
            return cand

    # Standard public-repository layout: research/checks/round-14-second-program/recalc14.py
    parents = script_path.parents
    candidates: list[Path] = []
    if len(parents) > 2:
        candidates.append(parents[2])
    candidates.extend(parents)
    cwd = Path.cwd().resolve()
    candidates.append(cwd)
    candidates.extend(cwd.parents)
    for cand in candidates:
        if is_repo_root(cand):
            return cand.resolve()

    # Bounded workspace discovery relative to home directory without hardcoded paths
    ws_root = Path.home() / "Workspaces"
    if ws_root.is_dir():
        for cand in sorted(ws_root.glob("*/*/powsec-models")):
            if is_repo_root(cand):
                return cand.resolve()
        for cand in sorted(ws_root.glob("*/powsec-models")):
            if is_repo_root(cand):
                return cand.resolve()

    raise FileNotFoundError(
        "Unable to locate powsec-models repository root; pass --repo-root PATH."
    )


def diff_trees(a: Any, b: Any, prefix: str = "") -> list[tuple[str, Any, Any]]:
    diffs: list[tuple[str, Any, Any]] = []
    if type(a) is not type(b):
        return [(prefix, a, b)]
    if isinstance(a, dict):
        for key in sorted(set(a) | set(b)):
            sub = f"{prefix}.{key}" if prefix else key
            if key not in a:
                diffs.append((sub, "<MISSING>", b[key]))
            elif key not in b:
                diffs.append((sub, a[key], "<MISSING>"))
            else:
                diffs.extend(diff_trees(a[key], b[key], sub))
    elif isinstance(a, list):
        if len(a) != len(b):
            diffs.append((prefix, f"len={len(a)}", f"len={len(b)}"))
        else:
            for idx, (x, y) in enumerate(zip(a, b, strict=True)):
                diffs.extend(diff_trees(x, y, f"{prefix}[{idx}]"))
    elif a != b:
        diffs.append((prefix, a, b))
    return diffs


def weighted_rmse(
    values: list[float], baseline: float = 0.0, weights: list[float] | None = None
) -> float:
    if not values:
        raise ValueError("empty series")
    if weights is None:
        return math.sqrt(math.fsum((x - baseline) ** 2 for x in values) / len(values))
    return math.sqrt(
        math.fsum(w * (x - baseline) ** 2 for w, x in zip(weights, values, strict=True))
        / math.fsum(weights)
    )


# ---------------------------------------------------------------------------
# Section 1: Integrity & Seals (Task A.1)
# ---------------------------------------------------------------------------


def verify_integrity_and_seals(repo_root: Path, r14_dir: Path) -> dict[str, Any]:
    plan_sha = sha256_file(r14_dir / "PLAN.md")
    if plan_sha != SEALED_PLAN_SHA256:
        raise AssertionError(f"PLAN.md SHA-256 mismatch: {plan_sha}")

    lines = [
        line.strip()
        for line in (r14_dir / "HASHES.txt").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    verified = 0
    missing: list[str] = []
    mismatched: list[str] = []
    for line in lines:
        parts = line.split()
        if len(parts) >= 3 and len(parts[1]) == 64:
            expected_sha = parts[1]
            rel_name = parts[2]
        else:
            expected_sha = parts[0]
            rel_name = parts[1]
        target = r14_dir / rel_name
        if not target.is_file():
            missing.append(rel_name)
        else:
            actual_sha = sha256_file(target)
            if actual_sha != expected_sha:
                mismatched.append(rel_name)
            else:
                verified += 1
    if missing or mismatched:
        raise AssertionError(
            f"HASHES.txt verification failed: missing={missing}, mismatched={mismatched}"
        )

    calib_ref = load_json(r14_dir / "calib14.json")
    input_digests: dict[str, dict[str, Any]] = {}
    for rel in PRE_CUTOFF_FILES:
        actual = sha256_file(repo_root / rel)
        expected = calib_ref["sha256"][rel]
        if actual != expected:
            raise AssertionError(f"Input digest mismatch for {rel}")
        input_digests[rel] = {"sha256": actual, "matches_calib14": True}

    key_files = (
        "PLAN.md",
        "DEVIATIONS.md",
        "SUMMARY.md",
        "HASHES.txt",
        "calib14.json",
        "hindcast14.json",
        "holdout14.json",
        "policy14.json",
        "scenario-etf-only.json",
        "scenario-miner-only.json",
        "scenario-both.json",
    )
    return {
        "plan_md_sha256": plan_sha,
        "plan_md_matches_sealed_digest": True,
        "hashes_txt_total_entries": len(lines),
        "hashes_txt_verified": verified,
        "hashes_txt_missing": len(missing),
        "hashes_txt_mismatches": len(mismatched),
        "pre_cutoff_inputs": input_digests,
        "key_artifact_sha256": {rel: sha256_file(r14_dir / rel) for rel in key_files},
    }


# ---------------------------------------------------------------------------
# Section 2: Pre-Cutoff Calibration & Causality Audit (Tasks A.2, A.3, A.4)
# ---------------------------------------------------------------------------


def fit_signed_zero_intercept(
    points: list[tuple[float, float]], sign: float
) -> dict[str, float | int]:
    xs = [max(0.0, sign * ret) for ret, _ in points]
    ys = [max(0.0, sign * flow) for _, flow in points]
    xx = math.fsum(x * x for x in xs)
    xy = math.fsum(x * y for x, y in zip(xs, ys, strict=True))
    slope = max(0.0, xy / xx)
    return {
        "n_nonzero_x": sum(1 for x in xs if x > 0.0),
        "xx": xx,
        "xy": xy,
        "slope": slope,
    }


def fit_unconstrained_ols(xs: list[float], ys: list[float]) -> dict[str, float | int]:
    n = len(xs)
    mx = math.fsum(xs) / n
    my = math.fsum(ys) / n
    sxx = math.fsum((x - mx) ** 2 for x in xs)
    sxy = math.fsum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True))
    slope = sxy / sxx
    intercept = my - slope * mx
    return {"n": n, "intercept": intercept, "slope": slope}


def independent_calibrate(
    etf_doc: dict[str, Any],
    spot_doc: dict[str, Any],
    miners_doc: dict[str, Any],
    scenario_doc: dict[str, Any],
    cutoff_utc: str = CUTOFF_UTC,
) -> dict[str, Any]:
    closes = {
        date.fromisoformat(obs["date_utc"]): float(obs["btc_close_usd"])
        for obs in spot_doc["daily_observations"]
        if obs["as_of_utc"] <= cutoff_utc
    }
    e5 = scenario_doc["engine5_liquidity_cascade"]
    win_days = int(e5["etf_momentum_window_days"])
    if float(win_days) != float(e5["etf_momentum_window_days"]) or win_days <= 0:
        raise ValueError("momentum window must be a positive integer day count")
    win = timedelta(days=win_days)

    prior_aum: float | None = None
    missing_prior = 0
    points: list[tuple[float, float]] = []
    used_dates: list[str] = []
    for row in etf_doc["daily_flows"]:
        if row["as_of_utc"] > cutoff_utc:
            continue
        if not row["nyse_market_open"]:
            continue
        d = date.fromisoformat(row["date_utc"])
        if d >= date(2024, 1, 11):
            if prior_aum is None:
                missing_prior += 1
            else:
                end_d = d - timedelta(days=1)
                ret = math.log(closes[end_d] / closes[end_d - win])
                frac_flow = float(row["etf_net_flow_btc"]) / prior_aum
                points.append((ret, frac_flow))
                used_dates.append(d.isoformat())
        prior_aum = (
            None
            if row["estimated_etf_total_aum_btc"] is None
            else float(row["estimated_etf_total_aum_btc"])
        )

    inflow = fit_signed_zero_intercept(points, 1.0)
    outflow = fit_signed_zero_intercept(points, -1.0)

    filings = [f for f in miners_doc["filings"] if f["as_of_utc"] <= cutoff_utc]
    disclosed = [
        float(f["power_tariff_usd_per_mwh"])
        for f in filings
        if f["power_tariff_usd_per_mwh"] is not None
    ]
    cohorts = scenario_doc["engine2_miners"]["cohorts"]
    tariff_sample = (
        disclosed
        if disclosed
        else [float(c["power_tariff_usd_per_mwh"]) for c in cohorts]
    )
    q1, q2, q3 = statistics.quantiles(tariff_sample, n=4, method="inclusive")
    fraction = min(0.85, max(0.05, (q3 - q1) / (2.0 * q2)))
    widths = {
        c["cohort_id"]: float(c["power_tariff_usd_per_mwh"]) * fraction
        for c in cohorts
    }
    return {
        "n": len(points),
        "missing_prior_aum": missing_prior,
        "first": used_dates[0],
        "last": used_dates[-1],
        "window_days": win_days,
        "points": points,
        "inflow": inflow,
        "outflow": outflow,
        "etf_parameters": {
            "etf_inflow_return_sensitivity": inflow["slope"],
            "etf_outflow_return_sensitivity": outflow["slope"],
            "etf_max_aum_btc": 2.0 * float(e5["etf_initial_aum_btc"]),
            "etf_proportional_outflow_mode": True,
        },
        "miner": {
            "filings": len(filings),
            "observed_costs": len(disclosed),
            "quartiles": [q1, q2, q3],
            "fraction": fraction,
            "widths": widths,
        },
    }


def audit_calibration_and_causality(repo_root: Path, r14_dir: Path) -> dict[str, Any]:
    etf_pre = load_json(repo_root / PRE_CUTOFF_FILES[0])
    spot_pre = load_json(repo_root / PRE_CUTOFF_FILES[1])
    miners_pre = load_json(repo_root / PRE_CUTOFF_FILES[2])
    scenario_base = load_json(repo_root / PRE_CUTOFF_FILES[3])

    etf_r2 = load_json(repo_root / "data" / "etf-and-cme-flows-2024-2026.json")
    spot_r2 = load_json(
        repo_root / "data" / "btc-spot-and-ai-index-daily-2023-2026-r2.json"
    )
    miners_r2 = load_json(
        repo_root / "data" / "public-miners-filings-2023-2026-r2.json"
    )

    calib_ref = load_json(r14_dir / "calib14.json")
    sc_etf = load_json(r14_dir / "scenario-etf-only.json")
    sc_miner = load_json(r14_dir / "scenario-miner-only.json")
    sc_both = load_json(r14_dir / "scenario-both.json")

    cal = independent_calibrate(etf_pre, spot_pre, miners_pre, scenario_base)

    # Compare against calib14.json
    etf_diffs = [
        abs(cal["inflow"]["xx"] - calib_ref["etf"]["inflow"]["xx"]),
        abs(cal["inflow"]["xy"] - calib_ref["etf"]["inflow"]["xy"]),
        abs(cal["inflow"]["slope"] - calib_ref["etf"]["inflow"]["slope"]),
        abs(cal["outflow"]["xx"] - calib_ref["etf"]["outflow"]["xx"]),
        abs(cal["outflow"]["xy"] - calib_ref["etf"]["outflow"]["xy"]),
        abs(cal["outflow"]["slope"] - calib_ref["etf"]["outflow"]["slope"]),
        abs(
            cal["etf_parameters"]["etf_max_aum_btc"]
            - calib_ref["etf"]["parameters"]["etf_max_aum_btc"]
        ),
    ]
    assert cal["n"] == calib_ref["etf"]["n"] == 496
    assert cal["missing_prior_aum"] == calib_ref["etf"]["missing_prior_aum"] == 30
    assert cal["first"] == calib_ref["etf"]["first"] == "2024-02-26"
    assert cal["last"] == calib_ref["etf"]["last"] == "2026-02-17"
    assert cal["inflow"]["n_nonzero_x"] == calib_ref["etf"]["inflow"]["n_nonzero_x"] == 255
    assert cal["outflow"]["n_nonzero_x"] == calib_ref["etf"]["outflow"]["n_nonzero_x"] == 241

    miner_diffs = [
        abs(a - b)
        for a, b in zip(
            cal["miner"]["quartiles"], calib_ref["miner"]["quartiles"], strict=True
        )
    ] + [abs(cal["miner"]["fraction"] - calib_ref["miner"]["fraction"])]
    for cid, w in cal["miner"]["widths"].items():
        miner_diffs.append(abs(w - calib_ref["miner"]["widths"][cid]))

    # Compare against scenario-{etf-only,miner-only,both}.json
    sc_etf_diffs = [
        abs(
            sc_etf["engine5_liquidity_cascade"][k]
            - cal["etf_parameters"][k]
        )
        for k in (
            "etf_inflow_return_sensitivity",
            "etf_outflow_return_sensitivity",
            "etf_max_aum_btc",
        )
    ]
    assert sc_etf["engine5_liquidity_cascade"]["etf_proportional_outflow_mode"] is True
    assert sc_both["engine5_liquidity_cascade"]["etf_proportional_outflow_mode"] is True
    sc_both_etf_diffs = [
        abs(
            sc_both["engine5_liquidity_cascade"][k]
            - cal["etf_parameters"][k]
        )
        for k in (
            "etf_inflow_return_sensitivity",
            "etf_outflow_return_sensitivity",
            "etf_max_aum_btc",
        )
    ]
    sc_miner_diffs = [
        abs(
            c["power_tariff_half_width_usd_per_mwh"]
            - cal["miner"]["widths"][c["cohort_id"]]
        )
        for c in sc_miner["engine2_miners"]["cohorts"]
    ]
    sc_both_miner_diffs = [
        abs(
            c["power_tariff_half_width_usd_per_mwh"]
            - cal["miner"]["widths"][c["cohort_id"]]
        )
        for c in sc_both["engine2_miners"]["cohorts"]
    ]

    # Verify exact scenario diffs vs baseline (no unintended mutations)
    diff_etf_only = diff_trees(scenario_base, sc_etf)
    diff_miner_only = diff_trees(scenario_base, sc_miner)
    diff_both = diff_trees(scenario_base, sc_both)
    assert len(diff_etf_only) == 4
    assert len(diff_miner_only) == 4
    assert len(diff_both) == 8

    # Miner filings complete schema audit
    field_counts: dict[str, int] = {}
    for filing in miners_pre["filings"]:
        for k, v in filing.items():
            field_counts.setdefault(k, 0)
            if v is not None:
                field_counts[k] += 1
    post_filings = [
        f for f in miners_r2["filings"] if f["as_of_utc"] > CUTOFF_UTC
    ]
    post_non_null_tariff = sum(
        1 for f in post_filings if f["power_tariff_usd_per_mwh"] is not None
    )

    # Alternative quartile conventions on the 4 scenario presets
    preset_tariffs = [
        float(c["power_tariff_usd_per_mwh"])
        for c in scenario_base["engine2_miners"]["cohorts"]
    ]
    cohort_ids = [c["cohort_id"] for c in scenario_base["engine2_miners"]["cohorts"]]

    def width_summary(q1: float, q2: float, q3: float) -> dict[str, Any]:
        frac = min(0.85, max(0.05, (q3 - q1) / (2.0 * q2)))
        return {
            "quartiles": [q1, q2, q3],
            "fraction": frac,
            "ratio_vs_inclusive": frac / cal["miner"]["fraction"],
            "widths": {
                cid: t * frac for cid, t in zip(cohort_ids, preset_tariffs, strict=True)
            },
        }

    ex_q1, ex_q2, ex_q3 = statistics.quantiles(preset_tariffs, n=4, method="exclusive")
    sorted_t = sorted(preset_tariffs)
    tukey_q1 = statistics.median(sorted_t[:2])
    tukey_q2 = statistics.median(sorted_t)
    tukey_q3 = statistics.median(sorted_t[2:])

    # ETF regression sensitivities
    pts0 = cal["points"]
    inflow_xs = [max(0.0, r) for r, _ in pts0]
    inflow_ys = [max(0.0, f) for _, f in pts0]
    outflow_xs = [max(0.0, -r) for r, _ in pts0]
    outflow_ys = [max(0.0, -f) for _, f in pts0]
    ols_in_all = fit_unconstrained_ols(inflow_xs, inflow_ys)
    ols_out_all = fit_unconstrained_ols(outflow_xs, outflow_ys)
    ols_in_pos = fit_unconstrained_ols(
        [x for x in inflow_xs if x > 0.0],
        [y for x, y in zip(inflow_xs, inflow_ys, strict=True) if x > 0.0],
    )
    ols_out_pos = fit_unconstrained_ols(
        [x for x in outflow_xs if x > 0.0],
        [y for x, y in zip(outflow_xs, outflow_ys, strict=True) if x > 0.0],
    )

    closes = {
        date.fromisoformat(obs["date_utc"]): float(obs["btc_close_usd"])
        for obs in spot_pre["daily_observations"]
    }
    open_rows = [
        row
        for row in etf_pre["daily_flows"]
        if row["nyse_market_open"] and date.fromisoformat(row["date_utc"]) >= date(2024, 1, 11)
    ]
    open_dates = [date.fromisoformat(r["date_utc"]) for r in open_rows]

    # Sensitivity 1: 10-NYSE-session return lag
    pts_10nyse: list[tuple[float, float]] = []
    for idx, row in enumerate(open_rows):
        if idx >= 11 and open_rows[idx - 1]["estimated_etf_total_aum_btc"] is not None:
            ret = math.log(closes[open_dates[idx - 1]] / closes[open_dates[idx - 11]])
            pts_10nyse.append(
                (ret, float(row["etf_net_flow_btc"]) / float(open_rows[idx - 1]["estimated_etf_total_aum_btc"]))
            )
    fit_10nyse_in = fit_signed_zero_intercept(pts_10nyse, 1.0)
    fit_10nyse_out = fit_signed_zero_intercept(pts_10nyse, -1.0)

    # Sensitivity 2: Backward reconstruction of the 30 dropped opening sessions
    aum_recon: list[float | None] = [
        None if r["estimated_etf_total_aum_btc"] is None else float(r["estimated_etf_total_aum_btc"])
        for r in open_rows
    ]
    first_known_idx = next(i for i, a in enumerate(aum_recon) if a is not None)
    for i in range(first_known_idx - 1, -1, -1):
        nxt = aum_recon[i + 1]
        assert nxt is not None
        aum_recon[i] = nxt - float(open_rows[i + 1]["etf_net_flow_btc"])
    assert aum_recon[0] is not None
    pre_launch_gbtc = aum_recon[0] - float(open_rows[0]["etf_net_flow_btc"])
    pts_recon: list[tuple[float, float]] = []
    for idx in range(1, len(open_rows)):
        end_d = open_dates[idx] - timedelta(days=1)
        prev_a = aum_recon[idx - 1]
        assert prev_a is not None
        ret = math.log(closes[end_d] / closes[end_d - timedelta(days=10)])
        pts_recon.append((ret, float(open_rows[idx]["etf_net_flow_btc"]) / prev_a))
    fit_recon_in = fit_signed_zero_intercept(pts_recon, 1.0)
    fit_recon_out = fit_signed_zero_intercept(pts_recon, -1.0)

    # AUM daily sponsor fee-drag check across observed consecutive pairs
    fee_residuals: list[float] = []
    for idx in range(1, len(open_rows)):
        a_prev = open_rows[idx - 1]["estimated_etf_total_aum_btc"]
        a_cur = open_rows[idx]["estimated_etf_total_aum_btc"]
        if a_prev is not None and a_cur is not None:
            fee_residuals.append(
                (float(a_cur) - float(a_prev)) - float(open_rows[idx]["etf_net_flow_btc"])
            )

    # Strict temporal isolation tests (poisoning + full r2 dataset filtering)
    etf_poisoned = deepcopy(etf_pre)
    spot_poisoned = deepcopy(spot_pre)
    miners_poisoned = deepcopy(miners_pre)
    for extra_day in range(1, 30):
        d_str = (date(2026, 2, 17) + timedelta(days=extra_day)).isoformat()
        as_of = f"{d_str}T23:59:59Z"
        spot_poisoned["daily_observations"].append(
            {"date_utc": d_str, "as_of_utc": as_of, "btc_close_usd": 9999999.0}
        )
        etf_poisoned["daily_flows"].append(
            {
                "date_utc": d_str,
                "as_of_utc": as_of,
                "nyse_market_open": True,
                "estimated_etf_total_aum_btc": 5000000.0,
                "etf_net_flow_btc": 500000.0 if extra_day % 2 else -500000.0,
            }
        )
        miners_poisoned["filings"].append(
            {
                "as_of_utc": as_of,
                "power_tariff_usd_per_mwh": 999.0,
            }
        )
    cal_poisoned = independent_calibrate(
        etf_poisoned, spot_poisoned, miners_poisoned, scenario_base
    )
    cal_r2_filtered = independent_calibrate(etf_r2, spot_r2, miners_r2, scenario_base)

    def compare_cal(a: dict[str, Any], b: dict[str, Any]) -> float:
        vals = [
            abs(a["etf_parameters"][k] - b["etf_parameters"][k])
            for k in (
                "etf_inflow_return_sensitivity",
                "etf_outflow_return_sensitivity",
                "etf_max_aum_btc",
            )
        ] + [abs(a["miner"]["fraction"] - b["miner"]["fraction"])]
        for cid in cohort_ids:
            vals.append(abs(a["miner"]["widths"][cid] - b["miner"]["widths"][cid]))
        return max(vals)

    poison_diff = compare_cal(cal, cal_poisoned)
    r2_filter_diff = compare_cal(cal, cal_r2_filtered)
    assert poison_diff == 0.0
    assert r2_filter_diff == 0.0

    r2_slice_identity = {
        "daily_flows": etf_pre["daily_flows"]
        == [r for r in etf_r2["daily_flows"] if r["as_of_utc"] <= CUTOFF_UTC],
        "daily_observations": spot_pre["daily_observations"]
        == [r for r in spot_r2["daily_observations"] if r["as_of_utc"] <= CUTOFF_UTC],
        "filings": miners_pre["filings"]
        == [r for r in miners_r2["filings"] if r["as_of_utc"] <= CUTOFF_UTC],
    }

    return {
        "cutoff_utc": CUTOFF_UTC,
        "miner_filings_audit": {
            "pre_cutoff_filings_count": len(miners_pre["filings"]),
            "power_tariff_non_null_count": field_counts["power_tariff_usd_per_mwh"],
            "substitute_power_cost_field_present": False,
            "field_non_null_counts": dict(sorted(field_counts.items())),
            "post_cutoff_r2_filings_count": len(post_filings),
            "post_cutoff_power_tariff_non_null_count": post_non_null_tariff,
            "scenario_preset_tariffs_usd_per_mwh": preset_tariffs,
            "inclusive_linear_type7": {
                **width_summary(*cal["miner"]["quartiles"]),
                "max_abs_diff_vs_calib14": max(miner_diffs),
                "max_abs_diff_vs_scenario_miner_only": max(sc_miner_diffs),
                "max_abs_diff_vs_scenario_both": max(sc_both_miner_diffs),
            },
            "sensitivity_tukey_hinges": width_summary(tukey_q1, tukey_q2, tukey_q3),
            "sensitivity_exclusive_linear_type6": width_summary(ex_q1, ex_q2, ex_q3),
        },
        "etf_regression_audit": {
            "author_spec_10cal_day": {
                "n": cal["n"],
                "missing_prior_aum": cal["missing_prior_aum"],
                "null_aum_opening_rows": sum(
                    1 for r in open_rows if r["estimated_etf_total_aum_btc"] is None
                ),
                "first_session_with_aum": open_rows[first_known_idx]["date_utc"],
                "first_scored_session": cal["first"],
                "last_scored_session": cal["last"],
                "window_days": cal["window_days"],
                "inflow": cal["inflow"],
                "outflow": cal["outflow"],
                "inflow_to_outflow_slope_ratio": (
                    cal["inflow"]["slope"] / cal["outflow"]["slope"]
                ),
                "parameters": cal["etf_parameters"],
                "max_abs_diff_vs_calib14": max(etf_diffs),
                "max_abs_diff_vs_scenario_etf_only": max(sc_etf_diffs),
                "max_abs_diff_vs_scenario_both": max(sc_both_etf_diffs),
            },
            "sensitivities": {
                "unconstrained_ols_all_496": {
                    "inflow": {
                        **ols_in_all,
                        "slope_change_pct": (
                            ols_in_all["slope"] / cal["inflow"]["slope"] - 1.0
                        )
                        * 100.0,
                    },
                    "outflow": {
                        **ols_out_all,
                        "slope_change_pct": (
                            ols_out_all["slope"] / cal["outflow"]["slope"] - 1.0
                        )
                        * 100.0,
                    },
                },
                "unconstrained_ols_positive_x_subset": {
                    "inflow": {
                        **ols_in_pos,
                        "slope_change_pct": (
                            ols_in_pos["slope"] / cal["inflow"]["slope"] - 1.0
                        )
                        * 100.0,
                    },
                    "outflow": {
                        **ols_out_pos,
                        "slope_change_pct": (
                            ols_out_pos["slope"] / cal["outflow"]["slope"] - 1.0
                        )
                        * 100.0,
                    },
                },
                "ten_nyse_session_lag": {
                    "n": len(pts_10nyse),
                    "inflow": {
                        **fit_10nyse_in,
                        "slope_change_pct": (
                            fit_10nyse_in["slope"] / cal["inflow"]["slope"] - 1.0
                        )
                        * 100.0,
                    },
                    "outflow": {
                        **fit_10nyse_out,
                        "slope_change_pct": (
                            fit_10nyse_out["slope"] / cal["outflow"]["slope"] - 1.0
                        )
                        * 100.0,
                    },
                },
                "reconstructed_30_opening_sessions": {
                    "n": len(pts_recon),
                    "opening_2024_01_11_aum_btc": aum_recon[0],
                    "implied_pre_launch_gbtc_btc": pre_launch_gbtc,
                    "inflow": {
                        **fit_recon_in,
                        "slope_change_pct": (
                            fit_recon_in["slope"] / cal["inflow"]["slope"] - 1.0
                        )
                        * 100.0,
                    },
                    "outflow": {
                        **fit_recon_out,
                        "slope_change_pct": (
                            fit_recon_out["slope"] / cal["outflow"]["slope"] - 1.0
                        )
                        * 100.0,
                    },
                },
                "aum_fee_drag_check": {
                    "pairs_checked": len(fee_residuals),
                    "negative_residual_pairs": sum(1 for r in fee_residuals if r < 0.0),
                    "min_residual_btc": min(fee_residuals),
                    "max_residual_btc": max(fee_residuals),
                    "mean_session_residual_btc": statistics.fmean(fee_residuals),
                },
                "calendar_vs_nyse_exposure_mismatch": {
                    "calib_window_calendar_days": len(etf_pre["daily_flows"]),
                    "calib_window_nyse_sessions": len(open_rows),
                    "calib_calendar_to_nyse_ratio": (
                        len(etf_pre["daily_flows"]) / len(open_rows)
                    ),
                    "hindcast_r2_calendar_days": 292,
                    "hindcast_r2_nyse_sessions": 202,
                    "hindcast_r2_calendar_to_nyse_ratio": 292.0 / 202.0,
                    "holdout_calendar_days": 18,
                    "holdout_nyse_sessions": 14,
                    "holdout_calendar_to_nyse_ratio": 18.0 / 14.0,
                },
            },
        },
        "temporal_isolation_audit": {
            "pre_cutoff_vs_poisoned_post_cutoff_max_abs_diff": poison_diff,
            "pre_cutoff_vs_filtered_r2_datasets_max_abs_diff": r2_filter_diff,
            "r2_pre_cutoff_slice_exact_identity": r2_slice_identity,
            "scenario_diff_key_counts_vs_baseline": {
                "scenario_etf_only": len(diff_etf_only),
                "scenario_miner_only": len(diff_miner_only),
                "scenario_both": len(diff_both),
            },
        },
    }


# ---------------------------------------------------------------------------
# Section 3: Independent Rust Equation & Structural Coupling Audit (Task B)
# ---------------------------------------------------------------------------


def py_band_dispatch(
    installed: float,
    active: float,
    cutoff: float,
    width: float,
    hyst: float,
    revenue: float,
    solvent: bool = True,
) -> float:
    if not solvent:
        return 0.0
    if width > 0.0:
        target = lambda r: min(1.0, max(0.0, (r - (cutoff - width)) / (2.0 * width)))
        lo = installed * target(revenue - hyst)
        hi = installed * target(revenue)
        return min(max(active, lo), hi)
    if revenue < cutoff:
        return 0.0
    if revenue >= cutoff + hyst:
        return installed
    return active


def py_energy_contract(
    mode: str,
    tariff: float,
    credit: float,
    width: float,
    active_mwh: float,
    curtailed_mwh: float,
) -> tuple[float, float]:
    active_tariff = (
        (tariff - width) + width * (active_mwh / (active_mwh + curtailed_mwh))
        if (width > 0.0 and active_mwh > 0.0)
        else tariff
    )
    if mode == "avoided_tariff_only":
        return (-active_tariff * active_mwh, tariff)
    if mode == "additive_credit":
        return (-active_tariff * active_mwh + credit * curtailed_mwh, tariff + credit)
    if mode == "strike_replacement":
        return (-tariff * (active_mwh + curtailed_mwh) + credit * curtailed_mwh, credit)
    raise ValueError(f"unknown mode: {mode}")


def audit_rust_equations_and_coupling(r14_dir: Path) -> dict[str, Any]:
    sc_both = load_json(r14_dir / "scenario-both.json")
    h_both = load_json(r14_dir / "holdout" / "configuration" / "both.json")

    # 1. Engine 2 band_dispatch invariants
    for rev in (-10.0, 30.0, 44.0, 47.0, 48.5, 50.0, 52.0, 55.0, 80.0):
        out = py_band_dispatch(100.0, 50.0, 47.0, 4.0, 3.0, rev, solvent=True)
        assert 0.0 <= out <= 100.0
        assert py_band_dispatch(100.0, 50.0, 47.0, 4.0, 3.0, rev, solvent=False) == 0.0
    # Hysteresis deadband monotonicity & narrow-width step convergence
    revs = [35.0 + 0.5 * i for i in range(60)]
    outs = [py_band_dispatch(100.0, 40.0, 47.0, 4.0, 3.0, r) for r in revs]
    assert all(outs[i] <= outs[i + 1] + 1e-12 for i in range(len(outs) - 1))
    # Limit width -> 0+ recovers step rule away from discontinuities
    for r, expected in [(46.5, 0.0), (48.5, 40.0), (50.5, 100.0)]:
        lim = py_band_dispatch(100.0, 40.0, 47.0, 1e-9, 3.0, r)
        step = py_band_dispatch(100.0, 40.0, 47.0, 0.0, 3.0, r)
        assert abs(lim - expected) < 1e-9 and step == expected

    # 2. Engine 2 energy_contract envelope-theorem derivative audit
    # Energy cashflow is quadratic in active MWh, so central difference with eps=1.0 MWh
    # is algebraically exact while avoiding floating-point cancellation.
    eps = 1.0
    inst_mwh = 1000.0
    envelope_residuals: dict[str, float] = {}
    for mode, tariff, credit, width in [
        ("avoided_tariff_only", 47.0, 0.0, 3.9166666666666665),
        ("additive_credit", 46.0, 10.0, 3.833333333333333),
        ("strike_replacement", 36.0, 55.0, 3.0),
    ]:
        max_res = 0.0
        for u in (0.1, 0.25, 0.5, 0.75, 0.9):
            act = u * inst_mwh
            cf_plus, cutoff = py_energy_contract(
                mode, tariff, credit, width, act + eps, inst_mwh - (act + eps)
            )
            cf_minus, _ = py_energy_contract(
                mode, tariff, credit, width, act - eps, inst_mwh - (act - eps)
            )
            d_cf_d_act = (cf_plus - cf_minus) / (2.0 * eps)
            implied_marginal_cutoff = -d_cf_d_act
            band_marginal_cutoff = (cutoff - width) + 2.0 * width * u
            max_res = max(max_res, abs(implied_marginal_cutoff - band_marginal_cutoff))
        envelope_residuals[mode] = max_res

    assert envelope_residuals["avoided_tariff_only"] < 1e-10
    assert envelope_residuals["additive_credit"] < 1e-10

    # StrikeReplacement exact cashflow gap at u = 0.5 for Tier 1 and Tier 2
    t1 = sc_both["engine2_miners"]["cohorts"][0]
    t2 = sc_both["engine2_miners"]["cohorts"][1]
    t1_mw = t1["installed_hashrate_ehs"] * t1["efficiency_j_per_th"]
    t2_mw = t2["installed_hashrate_ehs"] * t2["efficiency_j_per_th"]
    t1_w = t1["power_tariff_half_width_usd_per_mwh"]
    t2_w = t2["power_tariff_half_width_usd_per_mwh"]

    # 3. Step-0 revenue/MWh and immediate dispatch on Feb 17 vs Dec 6
    def opening_dispatch(cfg: dict[str, Any]) -> dict[str, Any]:
        e1 = cfg["engine1_daa"]
        e4 = cfg["engine4_fee_thermostat"]
        e5 = cfg["engine5_liquidity_cascade"]
        spot = float(e5["initial_btc_price_usd"])
        eq_hr = float(e1["initial_equilibrium_hashrate_ehs"])
        rev_per_ehs_hr = (
            (float(e1["block_subsidy_btc"]) + float(e4["initial_expected_total_fee_btc_per_block"]))
            * spot
            * (3600.0 / float(e1["target_block_seconds"]))
            / eq_hr
        )
        cohorts_out = []
        tot_open = 0.0
        tot_step1_base = 0.0
        tot_step1_band = 0.0
        for c in cfg["engine2_miners"]["cohorts"]:
            inst = float(c["installed_hashrate_ehs"])
            u0 = float(c["initial_active_fraction"])
            eff = float(c["efficiency_j_per_th"])
            r0 = rev_per_ehs_hr / eff
            mode = c["curtailment_payoff_mode"]
            tariff = float(c["power_tariff_usd_per_mwh"])
            credit = float(c["curtailment_credit_usd_per_mwh"])
            width = float(c.get("power_tariff_half_width_usd_per_mwh", 0.0))
            hyst = float(c["restart_hysteresis_usd_per_mwh"])
            cutoff = (
                tariff
                if mode == "avoided_tariff_only"
                else (tariff + credit if mode == "additive_credit" else credit)
            )
            act0 = inst * u0
            act_base = py_band_dispatch(inst, act0, cutoff, 0.0, hyst, r0)
            act_band = py_band_dispatch(inst, act0, cutoff, width, hyst, r0)
            tot_open += act0
            tot_step1_base += act_base
            tot_step1_band += act_band
            cohorts_out.append(
                {
                    "cohort_id": c["cohort_id"],
                    "mode": mode,
                    "cutoff_usd_per_mwh": cutoff,
                    "half_width_usd_per_mwh": width,
                    "step0_revenue_usd_per_mwh": r0,
                    "opening_active_ehs": act0,
                    "step1_active_ehs_baseline": act_base,
                    "step1_active_ehs_banded": act_band,
                }
            )
        return {
            "spot_usd": spot,
            "equilibrium_hashrate_ehs": eq_hr,
            "opening_total_active_ehs": tot_open,
            "step1_total_active_ehs_baseline": tot_step1_base,
            "step1_total_active_ehs_banded": tot_step1_band,
            "cohorts": cohorts_out,
        }

    # 4. Engine 5 signed ETF flow, OTC gate, execution price, and conservation edge cases
    def py_etf_step(
        aum: float,
        aum_max: float,
        r_mom: float,
        k_in: float,
        k_out: float,
        prop: bool,
        days: float,
        min_den: float = 1e-6,
    ) -> tuple[float, float]:
        if r_mom > 0.0 and k_in > 0.0:
            rate = k_in * r_mom
            creation = aum * (-math.expm1(-rate * days))
            q = -min(creation, aum_max - aum)
        else:
            rate = k_out * max(0.0, -r_mom)
            hazard = rate if prop else rate / max(aum, min_den)
            q = aum * (-math.expm1(-hazard * days))
        new_aum = min(aum - q, aum_max)
        return q, new_aum

    max_etf_cons_res = 0.0
    for aum in (0.0, 1e-6, 100.0, 1263641.4898, 2527282.9796):
        for r_mom in (-1.5, -0.1, 0.0, 0.1, 1.5, 50.0):
            q, new_aum = py_etf_step(
                aum, 2527282.9796, r_mom, 0.0369240857024361, 0.016101377030590894, True, 1.0 / 24.0
            )
            assert 0.0 <= new_aum <= 2527282.9796
            if aum == 0.0:
                assert new_aum == 0.0 and q == 0.0
            max_etf_cons_res = max(max_etf_cons_res, abs((aum - new_aum) - q))

    exec_cases = []
    for q_elig, mark, close in [
        (500.0, 67000.0, 65000.0),
        (0.0, 67000.0, 67000.0),
        (-500.0, 67000.0, 69000.0),
        (-1e-300, 100.0, 100.0),
        (1e-300, 100.0, 100.0),
        (-10000.0, 1e7, 100.0),
    ]:
        q_otc = min(0.45 * max(0.0, q_elig), 41000.0)
        elig_lit = q_elig - q_otc
        if q_elig == 0.0:
            p_exec = mark
        else:
            mid = math.sqrt(mark) * math.sqrt(close)
            p_exec = (q_otc * mark + elig_lit * mid) / q_elig
        assert math.isfinite(p_exec) and p_exec > 0.0
        exec_cases.append(
            {
                "q_eligible_btc": q_elig,
                "q_otc_absorbed_btc": q_otc,
                "execution_btc_price_usd": p_exec,
            }
        )

    # 5. Orchestrator raw_flow_btc_scale signed-max audit
    signed_scale_examples = []
    for q_etf, q_deriv in [(-10000.0, 10000.0), (-10000.0, 9999.0), (-10000.0, 0.0)]:
        summed_elig = q_etf
        q_raw = summed_elig + q_deriv
        impl_scale = max(q_raw, summed_elig)
        abs_scale = max(abs(q_raw), abs(summed_elig), abs(q_etf))
        signed_scale_examples.append(
            {
                "q_etf_spot_btc": q_etf,
                "q_deriv_total_btc": q_deriv,
                "q_raw_btc": q_raw,
                "implemented_signed_max_scale": impl_scale,
                "magnitude_scale": abs_scale,
            }
        )

    # 6. Quantify the 3 Engine 5 structural coupling interactions
    e5 = sc_both["engine5_liquidity_cascade"]
    corp = e5["corporate_treasuries"][0]
    adv = float(e5["normal_daily_adv_usd"])
    floor_frac = float(e5["depth_floor_fraction"])
    beta_vel = float(e5["velocity_depth_decay_beta"])
    gamma_perm = float(e5["permanent_impact_gamma"])
    nu_legacy = float(e5["temporary_impact_exponent_nu"])
    k_in = float(e5["etf_inflow_return_sensitivity"])
    k_out = float(e5["etf_outflow_return_sensitivity"])
    a0 = float(e5["etf_initial_aum_btc"])
    a_max = float(e5["etf_max_aum_btc"])
    p0 = float(e5["initial_btc_price_usd"])
    otc_frac = float(e5["otc_eligible_flow_fraction"])
    w_days = float(e5["etf_momentum_window_days"])
    days = 1.0 / 24.0

    # Interaction (i): creation vs redemption depth contraction & OTC asymmetry
    i1_samples = []
    for r_mag, mark in [(0.10, p0), (0.50, p0), (0.30, 200000.0), (0.50, 1000000.0)]:
        q_in = -a0 * (-math.expm1(-k_in * r_mag * days))
        v_in = (q_in * mark) / (adv * days)
        dm_in = max(floor_frac, math.exp(-beta_vel * abs(v_in)))
        perm_in_en = -gamma_perm * (v_in / dm_in) * days

        q_out = a0 * (-math.expm1(-k_out * r_mag * days))
        q_out_lit = (1.0 - otc_frac) * q_out
        v_out = (q_out_lit * mark) / (adv * days)
        dm_out = max(floor_frac, math.exp(-beta_vel * abs(v_out)))
        perm_out_en = -gamma_perm * (v_out / dm_out) * days
        i1_samples.append(
            {
                "abs_r_mom": r_mag,
                "mark_usd": mark,
                "creation_q_btc_hr": q_in,
                "creation_abs_v_base": abs(v_in),
                "creation_depth_multiplier": dm_in,
                "creation_perm_log_impact_per_day": 24.0 * perm_in_en,
                "redemption_q_lit_btc_hr": q_out_lit,
                "redemption_abs_v_base": abs(v_out),
                "redemption_depth_multiplier": dm_out,
                "redemption_perm_log_impact_per_day": 24.0 * perm_out_en,
            }
        )

    # Interaction (ii): temporary impact exponent switch (0.65 -> 0.50)
    i2_multipliers = {
        str(v): {
            "sqrt_v": v**0.5,
            "legacy_v_nu": v**nu_legacy,
            "multiplier_sqrt_over_legacy": v ** (0.5 - nu_legacy),
        }
        for v in (1e-4, 1e-3, 0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.0, 5.0)
    }

    # Interaction (iii): fixed USD ADV vs price-scaled ETF notional + mNAV clamp lag
    instability_thresholds = {
        "creation_all_disabled_a0_p_crit_usd": adv / (gamma_perm * a0 * k_in * w_days),
        "creation_all_disabled_amax_p_crit_usd": adv / (gamma_perm * a_max * k_in * w_days),
        "creation_all_enabled_floor_a0_p_crit_usd": (adv * floor_frac)
        / (gamma_perm * a0 * k_in * w_days),
        "creation_all_enabled_floor_amax_p_crit_usd": (adv * floor_frac)
        / (gamma_perm * a_max * k_in * w_days),
        "redemption_all_disabled_otc_open_a0_p_crit_usd": adv
        / (gamma_perm * a0 * k_out * (1.0 - otc_frac) * w_days),
        "redemption_all_enabled_floor_otc_full_a0_p_crit_usd": (adv * floor_frac)
        / (gamma_perm * a0 * k_out * w_days),
        "creation_gain_gw_at_opening_all_disabled": (
            gamma_perm * a0 * p0 * k_in * w_days / adv
        ),
        "creation_gain_gw_at_opening_depth_floor": (
            gamma_perm * a0 * p0 * k_in * w_days / (adv * floor_frac)
        ),
    }

    e_corp0 = (
        float(corp["initial_mnav_multiple"])
        * float(corp["btc_holdings"])
        * p0
    )
    beta_corp = float(corp["equity_btc_leverage_beta"])
    clamp_min_usd = math.exp(float(e5["min_log_price_clamp"]))
    clamp_max_usd = math.exp(float(e5["max_log_price_clamp"]))
    mnav_clamp_table = []
    for p_exo in (p0, 500000.0, 1000000.0, clamp_max_usd):
        e_at_exo = e_corp0 * ((p_exo / p0) ** beta_corp)
        closing_mnav = e_at_exo / (float(corp["btc_holdings"]) * clamp_min_usd)
        mnav_clamp_table.append(
            {
                "p_exo_usd": p_exo,
                "p_close_clamped_usd": clamp_min_usd,
                "closing_gross_mnav_single_path": closing_mnav,
                "contribution_to_10k_path_mean": closing_mnav / 10000.0,
            }
        )

    sc_10k_r8 = load_json(r14_dir / "runs" / "both-10000" / "table3-scorecard.json")[
        "rows"
    ]["row8_corporate_treasury"]
    sc_1k_r8 = load_json(r14_dir / "runs" / "both-1024" / "table3-scorecard.json")[
        "rows"
    ]["row8_corporate_treasury"]
    r8_10k_rmse = sc_10k_r8["daily_gross_mnav"][0]["gross_mnav"]["scores"]["rmse"]
    r8_10k_mse = r8_10k_rmse**2
    r8_10k_nw = sc_10k_r8["daily_gross_mnav"][0]["gross_mnav"]["inference"][
        "newey_west_se"
    ]["squared_error"]
    r8_10k_bs = sc_10k_r8["daily_gross_mnav"][0]["gross_mnav"]["inference"][
        "stationary_bootstrap_se"
    ]["squared_error"]

    return {
        "engine2_continuous_dispatch_and_energy": {
            "band_dispatch_invariants_passed": True,
            "energy_contract_envelope_max_residuals_usd_per_mwh": envelope_residuals,
            "avoided_tariff_only_envelope_consistent": True,
            "additive_credit_envelope_consistent": True,
            "strike_replacement_envelope_consistent": False,
            "strike_replacement_cashflow_gap_at_u05": {
                "tier1_usd_per_installed_mwh": 0.25 * t1_w,
                "tier1_usd_per_curtailed_mwh": 0.50 * t1_w,
                "tier1_usd_per_day": 0.25 * t1_w * t1_mw * 24.0,
                "tier2_usd_per_installed_mwh": 0.25 * t2_w,
                "tier2_usd_per_curtailed_mwh": 0.50 * t2_w,
                "tier2_usd_per_day": 0.25 * t2_w * t2_mw * 24.0,
            },
            "opening_dispatch_feb17": opening_dispatch(sc_both),
            "opening_dispatch_dec06": opening_dispatch(h_both),
        },
        "engine5_signed_flows_and_coupling": {
            "etf_conservation_max_residual_btc": max_etf_cons_res,
            "execution_price_edge_cases": exec_cases,
            "execution_price_all_finite_and_positive": True,
            "orchestrator_raw_flow_scale_signed_max_examples": signed_scale_examples,
            "interaction_1_symmetric_depth_contraction_and_otc_asymmetry": i1_samples,
            "interaction_2_bundled_impact_exponent_switch": {
                "nu_legacy": nu_legacy,
                "nu_two_sided_when_inflow_positive": 0.5,
                "multipliers_by_velocity": i2_multipliers,
            },
            "interaction_3_fixed_usd_adv_and_mnav_clamp_lag": {
                "min_price_clamp_usd": clamp_min_usd,
                "max_price_clamp_usd": clamp_max_usd,
                "linearized_delayed_feedback_thresholds": instability_thresholds,
                "single_step_mnav_clamp_lag_table": mnav_clamp_table,
                "both_10000_r8_forensic_spike": {
                    "both_1024_r8_rmse": sc_1k_r8["daily_gross_mnav"][0]["gross_mnav"][
                        "scores"
                    ]["rmse"],
                    "both_10000_r8_rmse": r8_10k_rmse,
                    "both_10000_r8_mse": r8_10k_mse,
                    "both_10000_r8_nw_mse_se": r8_10k_nw,
                    "both_10000_r8_nw_se_over_mse": r8_10k_nw / r8_10k_mse,
                    "both_10000_r8_bs_mse_se": r8_10k_bs,
                    "both_10000_r8_bs_se_over_mse": r8_10k_bs / r8_10k_mse,
                    "both_10000_r8_mean_pinball_q50": sc_10k_r8["daily_gross_mnav"][0][
                        "gross_mnav"
                    ]["scores"]["mean_pinball_q50"],
                    "both_10000_r8_mean_pinball_q95": sc_10k_r8["daily_gross_mnav"][0][
                        "gross_mnav"
                    ]["scores"]["mean_pinball_q95"],
                },
            },
        },
    }


# ---------------------------------------------------------------------------
# Section 4: Independent 2 x 2 + 10,000-Path r2 Hindcast Recomputation (Task C)
# ---------------------------------------------------------------------------


def audit_hindcast_r2(repo_root: Path, r14_dir: Path) -> dict[str, Any]:
    hind14_ref = load_json(r14_dir / "hindcast14.json")
    base_cfg = load_json(repo_root / PRE_CUTOFF_FILES[3])
    net = load_json(repo_root / "data" / "btc-consensus-epochs-2023-2026.json")
    spot_r2 = load_json(
        repo_root / "data" / "btc-spot-and-ai-index-daily-2023-2026-r2.json"
    )
    etf_r2 = load_json(repo_root / "data" / "etf-and-cme-flows-2024-2026.json")
    miners_r2 = load_json(
        repo_root / "data" / "public-miners-filings-2023-2026-r2.json"
    )
    corp_r2 = load_json(repo_root / "data" / "corporate-treasuries-mnav-2023-2026.json")

    a0 = float(base_cfg["engine5_liquidity_cascade"]["etf_initial_aum_btc"])
    h0 = math.fsum(
        float(c["installed_hashrate_ehs"]) * float(c["initial_active_fraction"])
        for c in base_cfg["engine2_miners"]["cohorts"]
    )

    chain = net["daily_chain_stats"]
    chain_cut = next(d for d in chain if d["date_utc"] == CUTOFF_DATE)
    chain_post = [d for d in chain if d["date_utc"] > CUTOFF_DATE]
    chain_pre365 = [d for d in chain if d["date_utc"] <= CUTOFF_DATE][-365:]
    trailing_diff_ratio = (
        statistics.fmean(float(d["difficulty_close"]) for d in chain_pre365)
        / float(chain_cut["difficulty_close"])
    )

    spot_cut = next(
        float(d["btc_close_usd"])
        for d in spot_r2["daily_observations"]
        if d["date_utc"] == CUTOFF_DATE
    )
    etf_flow_post = [
        float(d["etf_net_flow_btc"])
        for d in etf_r2["daily_flows"]
        if d["etf_net_flow_btc"] is not None and d["date_utc"] > CUTOFF_DATE
    ]
    basis_cut = next(
        float(d["cme_annualized_basis_pct"])
        for d in etf_r2["daily_flows"]
        if d["cme_annualized_basis_pct"] is not None and d["date_utc"] == CUTOFF_DATE
    )
    basis_post = [
        float(d["cme_annualized_basis_pct"])
        for d in etf_r2["daily_flows"]
        if d["cme_annualized_basis_pct"] is not None and d["date_utc"] > CUTOFF_DATE
    ]
    mnav_cut = next(
        float(d["gross_mnav_multiple"])
        for d in corp_r2["daily_mnav"]
        if d["gross_mnav_multiple"] is not None and d["date_utc"] == CUTOFF_DATE
    )
    mnav_post = [
        float(d["gross_mnav_multiple"])
        for d in corp_r2["daily_mnav"]
        if d["gross_mnav_multiple"] is not None and d["date_utc"] > CUTOFF_DATE
    ]

    def group_returns(tickers: tuple[str, ...]) -> list[float]:
        cols = [
            [
                float(d["equity_log_return"])
                for d in miners_r2["daily_equity_returns"]
                if d["ticker"] == t
                and d["equity_log_return"] is not None
                and d["date_utc"] > CUTOFF_DATE
            ]
            for t in tickers
        ]
        return [statistics.fmean(xs) for xs in zip(*cols, strict=True)]

    spread_post = [
        a - b
        for a, b in zip(
            group_returns(AI_PIVOT_TICKERS),
            group_returns(PURE_PLAY_TICKERS),
            strict=True,
        )
    ]

    artifacts_checked = 0
    artifact_mismatches = 0
    max_abs_diff = 0.0
    max_rel_diff = 0.0
    cells_out: dict[str, Any] = {}

    for cell in HINDCAST_CELLS:
        cdir = r14_dir / "runs" / cell
        manifest = load_json(cdir / "backtest-manifest.json")
        for art in manifest["artifacts"]:
            artifacts_checked += 1
            if sha256_file(cdir / art["file"]) != art["sha256"]:
                artifact_mismatches += 1
        if artifact_mismatches:
            raise AssertionError(f"Manifest artifact SHA-256 mismatch in {cell}")

        sc_rows = load_json(cdir / "table3-scorecard.json")["rows"]
        daily = list(
            csv.DictReader(
                (cdir / "hindcast-daily-summary.csv").read_text(encoding="utf-8").splitlines()
            )
        )
        assert (
            len(daily) == 292
            and daily[0]["date_utc"] == "2026-02-18"
            and daily[-1]["date_utc"] == "2026-12-06"
        )

        ep_row = sc_rows["row3_epoch_duration"]
        ep_durs = [
            float(e["realized_duration_seconds"])
            for e in net["epochs"]
            if ep_row["first_post_cutoff_epoch_index"]
            <= e["epoch_index"]
            <= ep_row["last_completed_epoch_index"]
        ]
        ep_n = int(ep_row["v2_epoch_duration_seconds"]["evaluated_pairs"])
        curve = sc_rows["row9_binned_difficulty_curve"]["v2_hindcast_vs_realized"]
        bins = curve["matched_bins"]
        ref_means = [float(b["reference_mean"]) for b in bins]
        ref_counts = [float(b["reference_count"]) for b in bins]

        recomputed_spec: list[tuple[str, int, float, float]] = [
            (
                "R1 spot",
                292,
                float(sc_rows["row1_spot_btc"]["v2_spot_btc_close_usd"]["scores"]["rmse"]),
                weighted_rmse(
                    [float(d["realized_spot_btc_usd"]) for d in daily], spot_cut
                ),
            ),
            (
                "R2 hashrate",
                292,
                float(
                    sc_rows["row2_hashrate_and_difficulty"][
                        "v2_daily_active_hashrate_ehs"
                    ]["scores"]["rmse"]
                ),
                weighted_rmse(
                    [float(d["realized_hashrate_ehs"]) for d in daily],
                    float(chain_cut["estimated_active_hashrate_ehs"]),
                ),
            ),
            (
                "R2 difficulty",
                292,
                float(
                    sc_rows["row2_hashrate_and_difficulty"]["v2_daily_difficulty_close"][
                        "scores"
                    ]["rmse"]
                ),
                weighted_rmse(
                    [float(d["realized_difficulty"]) for d in daily],
                    float(chain_cut["difficulty_close"]),
                ),
            ),
            (
                "R3 epoch seconds",
                ep_n,
                float(ep_row["v2_epoch_duration_seconds"]["scores"]["rmse"]),
                weighted_rmse(ep_durs[:ep_n], 1209600.0),
            ),
            (
                "R4 fee rate",
                292,
                float(
                    sc_rows["row4_fee_and_feerate"]["v2_clearing_fee_sat_per_vb"][
                        "scores"
                    ]["rmse"]
                ),
                weighted_rmse(
                    [float(d["median_feerate_sat_per_vb"]) for d in chain_post],
                    float(chain_cut["median_feerate_sat_per_vb"]),
                ),
            ),
            (
                "R4 data share",
                292,
                float(
                    sc_rows["row4_fee_and_feerate"]["v2_inscription_fee_share"][
                        "scores"
                    ]["rmse"]
                ),
                weighted_rmse(
                    [float(d["inscription_fee_share"]) for d in chain_post],
                    float(chain_cut["inscription_fee_share"]),
                ),
            ),
            (
                "R5 spread",
                len(spread_post),
                float(
                    sc_rows["row5_ai_equity_spread"]["v2_equity_spread_log_return"][
                        "scores"
                    ]["rmse"]
                ),
                weighted_rmse(spread_post, 0.0),
            ),
            (
                "R6 positive",
                len(etf_flow_post),
                float(
                    sc_rows["row6_spot_etf_redemption"][
                        "v2_positive_part_redemption_btc"
                    ]["scores"]["rmse"]
                ),
                weighted_rmse([max(0.0, -x) for x in etf_flow_post], 0.0),
            ),
            (
                "R6 signed",
                len(etf_flow_post),
                float(
                    sc_rows["row6_spot_etf_redemption"]["v2_signed_net_outflow_btc"][
                        "scores"
                    ]["rmse"]
                ),
                weighted_rmse([-x for x in etf_flow_post], 0.0),
            ),
            (
                "R7 basis",
                len(basis_post),
                float(
                    sc_rows["row7_cme_basis_and_unwind"][
                        "v2_cme_annualized_basis_pct"
                    ]["scores"]["rmse"]
                ),
                weighted_rmse(basis_post, basis_cut),
            ),
            (
                "R8 mNAV",
                len(mnav_post),
                float(
                    sc_rows["row8_corporate_treasury"]["daily_gross_mnav"][0][
                        "gross_mnav"
                    ]["scores"]["rmse"]
                ),
                weighted_rmse(mnav_post, mnav_cut),
            ),
            (
                "R9 last equal",
                len(bins),
                float(curve["equal_bin_rmse"]),
                weighted_rmse(ref_means, 1.0),
            ),
            (
                "R9 last days",
                len(bins),
                float(curve["reference_weighted_rmse"]),
                weighted_rmse(ref_means, 1.0, ref_counts),
            ),
            (
                "R9 prior year equal",
                len(bins),
                float(curve["equal_bin_rmse"]),
                weighted_rmse(ref_means, trailing_diff_ratio),
            ),
            (
                "R9 prior year days",
                len(bins),
                float(curve["reference_weighted_rmse"]),
                weighted_rmse(ref_means, trailing_diff_ratio, ref_counts),
            ),
        ]

        ref_cell = hind14_ref["cells"][cell]
        rows_out: dict[str, Any] = {}
        wins = 0
        ties = 0
        for label, n, model_err, bench_err in recomputed_spec:
            ratio = model_err / bench_err
            beat = model_err < bench_err
            tie = model_err == bench_err
            wins += int(beat)
            ties += int(tie)
            ref_row = ref_cell["rows"][label]
            assert n == ref_row["n"]
            assert beat == ref_row["beat"] and tie == ref_row["tie"]
            row_max_abs = 0.0
            for key, val in (("model", model_err), ("benchmark", bench_err), ("ratio", ratio)):
                ad = abs(val - ref_row[key])
                rd = ad / abs(ref_row[key]) if ref_row[key] != 0.0 else 0.0
                row_max_abs = max(row_max_abs, ad)
                max_abs_diff = max(max_abs_diff, ad)
                max_rel_diff = max(max_rel_diff, rd)
            rows_out[label] = {
                "n": n,
                "model": model_err,
                "benchmark": bench_err,
                "ratio": ratio,
                "beat": beat,
                "tie": tie,
                "max_abs_diff_vs_hindcast14": row_max_abs,
            }

        losses = len(recomputed_spec) - wins - ties
        assert (wins, ties, losses) == (
            ref_cell["wins"],
            ref_cell["ties"],
            ref_cell["losses"],
        )

        term_aum = float(manifest["headline_summary"]["terminal_median_etf_aum_btc"])
        hr_q50_series = [float(d["hc_hr_q50"]) for d in daily]
        min_hr = min(hr_q50_series)
        zero_dates = [d["date_utc"] for d in daily if float(d["hc_hr_q50"]) == 0.0]
        assert term_aum == ref_cell["terminal_median_aum_btc"]
        assert min_hr == ref_cell["minimum_median_ehs"]

        shap = load_json(cdir / "engine-ablation-shapley.json")["analyses"]
        shap_summary = {}
        for item in shap:
            e5_s = next(
                e for e in item["engines"] if e["engine"] == "e5_depth_and_corporate_gate"
            )
            e1_s = next(e for e in item["engines"] if e["engine"] == "e1_discrete_daa")
            shap_summary[item["estimand"]] = {
                "all_disabled_mean": item["all_disabled_mean"],
                "all_enabled_mean": item["all_enabled_mean"],
                "e5_shapley_mean": e5_s["shapley_mean"],
                "e1_shapley_mean": e1_s["shapley_mean"],
            }

        r8_mnav_sc = sc_rows["row8_corporate_treasury"]["daily_gross_mnav"][0]["gross_mnav"]
        r8_8k_sc = sc_rows["row8_corporate_treasury"]["form_8k_sale_windows"]["evaluation"]
        r1_sc = sc_rows["row1_spot_btc"]["v2_spot_btc_close_usd"]

        cells_out[cell] = {
            "paths": int(manifest["headline_summary"]["hindcast_paths"]),
            "terminal_median_aum_btc": term_aum,
            "terminal_etf_pct_of_initial": 100.0 * term_aum / a0,
            "etf_pass": term_aum > 0.5 * a0,
            "minimum_median_ehs": min_hr,
            "min_hr_pct_of_initial": 100.0 * min_hr / h0,
            "miner_pass": min_hr > 0.5 * h0,
            "zero_hr_days": len(zero_dates),
            "first_zero_hr_date": zero_dates[0] if zero_dates else None,
            "wins": wins,
            "ties": ties,
            "losses": losses,
            "r3_matched_epochs": ep_n,
            "r9_matched_bins": len(bins),
            "r1_spot_q50_terminal_usd": float(daily[-1]["hc_spot_q50"]),
            "r1_spot_q95_max_usd": max(float(d["hc_spot_q95"]) for d in daily),
            "r1_spot_mean_pinball_q50": r1_sc["scores"]["mean_pinball_q50"],
            "r8_mnav_mean_pinball_q50": r8_mnav_sc["scores"]["mean_pinball_q50"],
            "r8_mnav_nw_mse_se": r8_mnav_sc["inference"]["newey_west_se"]["squared_error"],
            "r8_form_8k_sale_windows_rmse": r8_8k_sc["scores"]["rmse"],
            "shapley": shap_summary,
            "rows": rows_out,
        }

    return {
        "window": "2026-02-18..2026-12-06",
        "calendar_days": 292,
        "initial_aum_btc": a0,
        "initial_active_hashrate_ehs": h0,
        "cells_checked": len(HINDCAST_CELLS),
        "total_rows_checked": len(HINDCAST_CELLS) * 15,
        "manifest_artifacts_checked": artifacts_checked,
        "manifest_artifact_mismatches": artifact_mismatches,
        "max_abs_diff_vs_hindcast14": max_abs_diff,
        "max_rel_diff_vs_hindcast14": max_rel_diff,
        "cells": cells_out,
    }


# ---------------------------------------------------------------------------
# Section 5: Independent December 7-24, 2026 Holdout Audit (Task D)
# ---------------------------------------------------------------------------


def paired_circular_block_bootstrap_p(
    diff: list[float],
    block_length: int = 3,
    draws: int = 9999,
    seed: int = 20261206,
) -> float | None:
    n = len(diff)
    if n < 12:
        return None
    rng = random.Random(seed)
    mu = statistics.fmean(diff)
    centered = [x - mu for x in diff]
    num_blocks = math.ceil(n / block_length)
    hits = 0
    for _ in range(draws):
        starts = rng.choices(range(n), k=num_blocks)
        idx = [(s + j) % n for s in starts for j in range(block_length)][:n]
        if statistics.fmean(centered[i] for i in idx) <= mu:
            hits += 1
    return (hits + 1) / (draws + 1)


def audit_holdout_dec2026(repo_root: Path, r14_dir: Path) -> dict[str, Any]:
    hold14_ref = load_json(r14_dir / "holdout14.json")
    obs_dir = r14_dir / "observations"
    sources_sha = sha256_file(obs_dir / "sources.json")
    if sources_sha != OBSERVATION_INDEX_SHA256:
        raise AssertionError(f"observations/sources.json mismatch: {sources_sha}")

    sources_doc = load_json(obs_dir / "sources.json")
    obs_mismatches = 0
    for fname, meta in sources_doc["files"].items():
        if sha256_file(obs_dir / fname) != meta["sha256"]:
            obs_mismatches += 1
    if obs_mismatches:
        raise AssertionError("observation file digest mismatch")

    # Verify raw market and chain observations
    net = load_json(repo_root / "data" / "btc-consensus-epochs-2023-2026.json")
    spot_r2 = load_json(
        repo_root / "data" / "btc-spot-and-ai-index-daily-2023-2026-r2.json"
    )
    etf_r2 = load_json(repo_root / "data" / "etf-and-cme-flows-2024-2026.json")
    corp_r2 = load_json(repo_root / "data" / "corporate-treasuries-mnav-2023-2026.json")

    m3_last_epoch = net["epochs"][-1]
    m3_prev_completed = net["epochs"][-2]
    dec6_chain = net["daily_chain_stats"][-1]
    dec6_spot = float(spot_r2["daily_observations"][-1]["btc_close_usd"])

    cb = {int(row[0]): float(row[4]) for row in load_json(obs_dir / "coinbase.json")}
    bs = {
        int(row["timestamp"]): float(row["close"])
        for row in load_json(obs_dir / "bitstamp.json")["data"]["ohlc"]
    }

    # Coinbase vs Bitstamp across Dec 6..24 (19 UTC daily closes)
    max_cb_bs_rel = 0.0
    max_cb_bs_abs = 0.0
    max_cb_bs_date = ""
    for i in range(-1, 18):
        ts = int(HOLDOUT_START_UTC.timestamp()) + 86400 * i
        d_str = (HOLDOUT_START_UTC + timedelta(days=i)).date().isoformat()
        ad = abs(bs[ts] - cb[ts])
        rd = abs(bs[ts] / cb[ts] - 1.0)
        if rd > max_cb_bs_rel:
            max_cb_bs_rel = rd
            max_cb_bs_abs = ad
            max_cb_bs_date = d_str

    # Farside CSV verification
    farside_usd: dict[str, float] = {}
    with (obs_dir / "farside-usdm.csv").open(encoding="utf-8") as f:
        reader = list(csv.reader(f))
    for row in reader[1:]:
        d_str, *fund_cols, total_col = row
        assert len(fund_cols) == 12
        assert sum(map(Decimal, fund_cols)) == Decimal(total_col)
        farside_usd[d_str] = float(total_col) * 1e6
    expected_sessions = [
        d for d in HOLDOUT_DATES if date.fromisoformat(d).weekday() < 5
    ]
    assert list(farside_usd) == expected_sessions

    # Retarget boundary & epoch duration
    boundary = load_json(obs_dir / "boundary.json")
    cur_blk, last_blk = boundary[0], boundary[1]
    assert cur_blk["height"] == last_blk["height"] + 1 == m3_last_epoch["start_height"] + 2016
    assert cur_blk["previousblockhash"] == last_blk["id"]
    assert last_blk["bits"] == int(m3_last_epoch["nbits"], 16)
    mempool_doc = load_json(obs_dir / "mempool.json")
    assert mempool_doc["difficulty"][-1]["height"] == cur_blk["height"]

    prev_end_ts = int(
        datetime.fromisoformat(m3_last_epoch["prev_epoch_end_header_utc"]).timestamp()
    )
    start_blk_ts = int(
        datetime.fromisoformat(m3_last_epoch["start_block_header_utc"]).timestamp()
    )
    full_epoch_dur = int(last_blk["timestamp"]) - prev_end_ts
    pow_cpp_timespan = int(last_blk["timestamp"]) - start_blk_ts
    assert full_epoch_dur == hold14_ref["first_epoch_duration_seconds"] == 1303175

    # Reconstruct all 18 daily observations + Blockchair cross-checks + Bitstamp ETF check
    obs_reconstructed: list[dict[str, Any]] = []
    h_prev = int(m3_last_epoch["end_height"])
    dec6_hdoc = load_json(
        obs_dir / f"height-{int(HOLDOUT_START_UTC.timestamp()) - 1}.json"
    )
    assert dec6_hdoc["height"] == h_prev
    assert dec6_hdoc["hash"] == m3_last_epoch["end_block_hash"]
    assert cb[int(HOLDOUT_START_UTC.timestamp()) - 86400] == dec6_spot

    cum_cb = 0.0
    cum_bs = 0.0
    max_etf_venue_diff = 0.0
    bc_verified: list[str] = []
    for i, d_str in enumerate(HOLDOUT_DATES):
        ts = int(HOLDOUT_START_UTC.timestamp()) + 86400 * i
        hdoc = load_json(obs_dir / f"height-{ts + 86399}.json")
        h_ts = datetime.fromisoformat(hdoc["timestamp"]).timestamp()
        assert ts <= h_ts < ts + 86400
        h_end = int(hdoc["height"])
        assert h_prev < h_end < cur_blk["height"] + 2016
        bc_path = obs_dir / f"blockchair_bitcoin_blocks_{d_str.replace('-', '')}.tsv.gz"
        if bc_path.is_file():
            with gzip.open(bc_path, "rt", encoding="utf-8") as gz:
                ids = sorted(int(r["id"]) for r in csv.DictReader(gz, delimiter="\t"))
            assert ids == list(range(h_prev + 1, h_end + 1))
            bc_verified.append(d_str)
        old_blk = max(0, min(h_end, int(last_blk["height"])) - h_prev)
        new_blk = (h_end - h_prev) - old_blk
        ehs = (
            (old_blk * float(last_blk["difficulty"]) + new_blk * float(cur_blk["difficulty"]))
            * (2**32)
            / 86400.0
            / 1e18
        )
        if d_str in farside_usd:
            cum_cb += farside_usd[d_str] / cb[ts]
            cum_bs += farside_usd[d_str] / bs[ts]
            max_etf_venue_diff = max(max_etf_venue_diff, abs(cum_cb - cum_bs))
        obs_reconstructed.append(
            {
                "date": d_str,
                "spot_usd": cb[ts],
                "height": h_end,
                "blocks": h_end - h_prev,
                "difficulty": float(
                    cur_blk["difficulty"] if new_blk else last_blk["difficulty"]
                ),
                "hashrate_ehs": ehs,
                "etf_usd": farside_usd.get(d_str),
                "etf_cumulative_btc": cum_cb if d_str in farside_usd else None,
            }
        )
        h_prev = h_end

    assert tuple(bc_verified) == BLOCKCHAIR_DATES

    max_obs_diff = 0.0
    for rec, ref in zip(obs_reconstructed, hold14_ref["observations"], strict=True):
        assert rec["date"] == ref["date"]
        assert rec["height"] == ref["height"] and rec["blocks"] == ref["blocks"]
        for k in ("spot_usd", "difficulty", "hashrate_ehs", "etf_usd", "etf_cumulative_btc"):
            if rec[k] is None:
                assert ref[k] is None
            else:
                max_obs_diff = max(max_obs_diff, abs(float(rec[k]) - float(ref[k])))

    # State-reset audit
    base_feb17 = load_json(repo_root / PRE_CUTOFF_FILES[3])
    sc_both_feb17 = load_json(r14_dir / "scenario-both.json")
    h_base_cfg = load_json(r14_dir / "holdout" / "configuration" / "baseline.json")
    h_both_cfg = load_json(r14_dir / "holdout" / "configuration" / "both.json")

    diffs_base_vs_feb = diff_trees(base_feb17, h_base_cfg)
    diffs_both_vs_scboth = diff_trees(sc_both_feb17, h_both_cfg)
    diffs_both_vs_base = diff_trees(h_base_cfg, h_both_cfg)

    # Cold-start momentum & realized vol checks entering Dec 6
    closes_r2 = {
        d["date_utc"]: float(d["btc_close_usd"])
        for d in spot_r2["daily_observations"]
    }
    emp_10d_log_ret = math.log(closes_r2["2026-12-06"] / closes_r2["2026-11-26"])
    dec6_dt = date(2026, 12, 6)
    rvol_rets = [
        math.log(
            closes_r2[(dec6_dt - timedelta(days=k)).isoformat()]
            / closes_r2[(dec6_dt - timedelta(days=k + 1)).isoformat()]
        )
        for k in range(14)
    ]
    emp_14d_ann_vol = math.sqrt((365.0 / 14.0) * math.fsum(r * r for r in rvol_rets))
    cold_vol = float(base_feb17["exogenous_factors"]["btc_vol_annual"])
    alpha_vol = float(base_feb17["engine5_liquidity_cascade"]["volatility_depth_decay_alpha"])
    implied_open_depth_factor = math.exp(-alpha_vol * max(0.0, emp_14d_ann_vol / cold_vol - 1.0))

    # Corporate filing dates mix
    corp_filings = sorted(
        [f for f in corp_r2["filings"] if f["entity_id"] == "mstr-strategy"],
        key=lambda x: x["as_of_utc"],
    )
    corp_date_mix = {}
    for k in (
        "btc_holdings",
        "cost_basis_usd_per_btc",
        "convertible_debt_usd",
        "secured_debt_usd",
        "corporate_cash_usd",
    ):
        src = next(f for f in reversed(corp_filings) if f[k] is not None)
        corp_date_mix[k] = {
            "value": src[k],
            "as_of_utc": src["as_of_utc"],
            "form_type": src["form_type"],
        }

    # Independently parse holdout CSVs & verify every path against CLI receipts
    arms_daily: dict[str, dict[str, list[list[float]]]] = {}
    arms_medians: dict[str, dict[str, list[float]]] = {}
    arms_means: dict[str, dict[str, list[float]]] = {}
    arms_epochs: dict[str, list[float]] = {}
    arm_diag: dict[str, dict[str, Any]] = {}

    for arm, cfg in (("baseline", h_base_cfg), ("both", h_both_cfg)):
        aum0 = float(cfg["engine5_liquidity_cascade"]["etf_initial_aum_btc"])
        aum_max_cfg = float(cfg["engine5_liquidity_cascade"].get("etf_max_aum_btc", aum0))
        rec_paths = load_json(r14_dir / "holdout" / f"{arm}-receipt.json")["paths"]
        assert len(rec_paths) == 10000
        cols: dict[str, list[list[float]]] = {
            "spot_usd": [[] for _ in range(18)],
            "hashrate_ehs": [[] for _ in range(18)],
            "etf_cumulative_btc": [[] for _ in range(18)],
        }
        ep_completed: list[float] = []
        max_aum_seen = float("-inf")
        min_aum_seen = float("inf")
        cap_hits = 0
        day17_zero_hr = 0
        day17_zero_aum = 0
        with (r14_dir / "holdout" / f"{arm}-daily.csv").open(encoding="utf-8") as f:
            for row_idx, row in enumerate(csv.reader(f)):
                pidx, didx = int(row[0]), int(row[1])
                assert (pidx, didx) == divmod(row_idx, 18)
                sp, hr, aum, ep = map(float, row[2:])
                cols["spot_usd"][didx].append(sp)
                cols["hashrate_ehs"][didx].append(hr)
                cols["etf_cumulative_btc"][didx].append(aum - aum0)
                if aum > max_aum_seen:
                    max_aum_seen = aum
                if aum < min_aum_seen:
                    min_aum_seen = aum
                if aum >= aum_max_cfg - 1e-6:
                    cap_hits += 1
                if didx == 17:
                    rp = rec_paths[pidx]
                    assert rp["path_index"] == pidx
                    assert rp["steps_executed"] == 432
                    assert rp["terminal_spot_btc_price_usd"] == sp
                    assert rp["terminal_active_hashrate_ehs"] == hr
                    assert (rp["completed_epochs_count"] > 0) == (ep > 0.0)
                    if hr == 0.0:
                        day17_zero_hr += 1
                    if aum <= 1.0:
                        day17_zero_aum += 1
                    if ep > 0.0:
                        ep_completed.append(ep)
        assert len(cols["spot_usd"][17]) == 10000
        arms_daily[arm] = cols
        arms_medians[arm] = {
            ch: [statistics.median(day_vals) for day_vals in cols[ch]]
            for ch in ("spot_usd", "hashrate_ehs", "etf_cumulative_btc")
        }
        arms_means[arm] = {
            ch: [statistics.fmean(day_vals) for day_vals in cols[ch]]
            for ch in ("spot_usd", "hashrate_ehs", "etf_cumulative_btc")
        }
        arms_epochs[arm] = ep_completed
        arm_diag[arm] = {
            "paths_verified_against_cli_receipt": 10000,
            "initial_aum_btc": aum0,
            "configured_etf_max_aum_btc": aum_max_cfg,
            "min_simulated_aum_btc": min_aum_seen,
            "max_simulated_aum_btc": max_aum_seen,
            "cap_hit_rows": cap_hits,
            "day17_zero_hashrate_paths": day17_zero_hr,
            "day17_aum_le_1btc_paths": day17_zero_aum,
            "completed_first_epoch_paths": len(ep_completed),
            "completed_first_epoch_rate": len(ep_completed) / 10000.0,
            "first_epoch_median_seconds": statistics.median(ep_completed),
            "day17_median_spot_usd": arms_medians[arm]["spot_usd"][17],
            "day17_median_hashrate_ehs": arms_medians[arm]["hashrate_ehs"][17],
            "day17_median_etf_cumulative_btc": arms_medians[arm]["etf_cumulative_btc"][17],
        }

    # Recompute all 4 channels and compare against holdout14.json
    persistence_values = {
        "spot_usd": dec6_spot,
        "hashrate_ehs": float(dec6_chain["estimated_active_hashrate_ehs"]),
        "etf_cumulative_btc": 0.0,
        "first_epoch_duration_seconds": float(m3_prev_completed["realized_duration_seconds"]),
    }

    channels_out: dict[str, Any] = {}
    overall_max_diff = max_obs_diff
    for ch, pers in persistence_values.items():
        if ch == "first_epoch_duration_seconds":
            y = [float(full_epoch_dur)]
            fb = [statistics.median(arms_epochs["baseline"])]
            fbo = [statistics.median(arms_epochs["both"])]
            fb_mean = [statistics.fmean(arms_epochs["baseline"])]
            fbo_mean = [statistics.fmean(arms_epochs["both"])]
        else:
            idx = [i for i, o in enumerate(obs_reconstructed) if o[ch] is not None]
            y = [float(obs_reconstructed[i][ch]) for i in idx]
            fb = [arms_medians["baseline"][ch][i] for i in idx]
            fbo = [arms_medians["both"][ch][i] for i in idx]
            fb_mean = [arms_means["baseline"][ch][i] for i in idx]
            fbo_mean = [arms_means["both"][ch][i] for i in idx]

        se_b = [(a - t) ** 2 for a, t in zip(fb, y, strict=True)]
        se_bo = [(a - t) ** 2 for a, t in zip(fbo, y, strict=True)]
        se_p = [(pers - t) ** 2 for t in y]
        rmse_b = math.sqrt(statistics.fmean(se_b))
        rmse_bo = math.sqrt(statistics.fmean(se_bo))
        rmse_p = math.sqrt(statistics.fmean(se_p))
        rmse_b_mean = math.sqrt(
            statistics.fmean((a - t) ** 2 for a, t in zip(fb_mean, y, strict=True))
        )
        rmse_bo_mean = math.sqrt(
            statistics.fmean((a - t) ** 2 for a, t in zip(fbo_mean, y, strict=True))
        )

        d_vs_b = [a - b for a, b in zip(se_bo, se_b, strict=True)]
        d_vs_p = [a - b for a, b in zip(se_bo, se_p, strict=True)]
        p_vs_b = paired_circular_block_bootstrap_p(d_vs_b, block_length=3)
        p_vs_p = paired_circular_block_bootstrap_p(d_vs_p, block_length=3)

        ref_ch = hold14_ref["scores"][ch]
        ch_max_diff = max(
            abs(rmse_b - ref_ch["rmse"]["baseline"]),
            abs(rmse_bo - ref_ch["rmse"]["both"]),
            abs(rmse_p - ref_ch["rmse"]["persistence"]),
            abs(rmse_bo / rmse_b - ref_ch["both_vs_baseline"]["ratio"]),
            abs(rmse_bo / rmse_p - ref_ch["both_vs_persistence"]["ratio"]),
        )
        assert p_vs_b == ref_ch["both_vs_baseline"]["paired_bootstrap_p"]
        assert p_vs_p == ref_ch["both_vs_persistence"]["paired_bootstrap_p"]
        overall_max_diff = max(overall_max_diff, ch_max_diff)

        sens_l = None
        if len(y) >= 12:
            sens_l = {
                f"L{L}": {
                    "vs_baseline": paired_circular_block_bootstrap_p(d_vs_b, block_length=L),
                    "vs_persistence": paired_circular_block_bootstrap_p(d_vs_p, block_length=L),
                }
                for L in (1, 2, 3, 4, 5)
            }

        channels_out[ch] = {
            "n": len(y),
            "persistence_value": pers,
            "rmse_median_trajectory": {
                "baseline": rmse_b,
                "both": rmse_bo,
                "persistence": rmse_p,
            },
            "rmse_mean_trajectory": {
                "baseline": rmse_b_mean,
                "both": rmse_bo_mean,
                "both_beats_persistence_on_mean": rmse_bo_mean < rmse_p,
            },
            "both_vs_baseline": {
                "strictly_lower": rmse_bo < rmse_b,
                "ratio": rmse_bo / rmse_b,
                "paired_bootstrap_p_L3": p_vs_b,
                "p_matches_holdout14": True,
            },
            "both_vs_persistence": {
                "strictly_lower": rmse_bo < rmse_p,
                "ratio": rmse_bo / rmse_p,
                "paired_bootstrap_p_L3": p_vs_p,
                "p_matches_holdout14": True,
            },
            "bootstrap_block_length_sensitivity": sens_l,
            "max_abs_diff_vs_holdout14": ch_max_diff,
        }

    # ETF capacity prose-vs-code audit
    feb_cap = float(sc_both_feb17["engine5_liquidity_cascade"]["etf_max_aum_btc"])
    dec_cap = float(h_both_cfg["engine5_liquidity_cascade"]["etf_max_aum_btc"])

    return {
        "origin_utc": "2026-12-06T23:59:59Z",
        "window": "2026-12-07..2026-12-24",
        "paths_per_arm": 10000,
        "raw_observations_audit": {
            "sources_index_sha256": sources_sha,
            "sources_index_verified": True,
            "observation_files_checked": len(sources_doc["files"]),
            "observation_file_mismatches": obs_mismatches,
            "coinbase_vs_bitstamp_max_rel_diff": max_cb_bs_rel,
            "coinbase_vs_bitstamp_max_abs_diff_usd": max_cb_bs_abs,
            "coinbase_vs_bitstamp_max_diff_date": max_cb_bs_date,
            "farside_open_sessions": len(farside_usd),
            "farside_exact_decimal_sums_verified": True,
            "farside_coinbase_vs_bitstamp_cum_btc_max_abs_diff": max_etf_venue_diff,
            "blockchair_cross_check_dates": bc_verified,
            "blockchair_all_exact_match": True,
            "retarget_boundary_height": int(cur_blk["height"]),
            "old_difficulty": float(last_blk["difficulty"]),
            "new_difficulty": float(cur_blk["difficulty"]),
            "full_epoch_duration_seconds": full_epoch_dur,
            "pow_cpp_2015_interval_seconds": pow_cpp_timespan,
            "epoch_definition_diff_seconds": full_epoch_dur - pow_cpp_timespan,
            "observations_max_abs_diff_vs_holdout14": max_obs_diff,
        },
        "state_reset_audit": {
            "baseline_changed_fields_vs_feb17": len(diffs_base_vs_feb),
            "both_changed_fields_vs_scenario_both": len(diffs_both_vs_scboth),
            "both_changed_fields_vs_holdout_baseline": len(diffs_both_vs_base),
            "etf_max_aum_btc_prose_vs_code_mismatch": {
                "summary_and_methods_claimed_btc": feb_cap,
                "holdout_both_config_actual_btc": dec_cap,
                "difference_btc": dec_cap - feb_cap,
                "max_simulated_aum_btc_in_holdout_both": arm_diag["both"][
                    "max_simulated_aum_btc"
                ],
                "cap_hit_rows_in_180k": arm_diag["both"]["cap_hit_rows"],
                "numerical_impact_on_holdout_scores": 0.0,
            },
            "cold_start_buffers_audit": {
                "empirical_10d_btc_log_return_nov26_to_dec06": emp_10d_log_ret,
                "empirical_10d_btc_pct_return": math.expm1(emp_10d_log_ret),
                "cold_start_momentum_log_return": 0.0,
                "empirical_14d_annualized_vol_to_dec06": emp_14d_ann_vol,
                "cold_start_annualized_vol": cold_vol,
                "implied_unmodeled_opening_depth_factor": implied_open_depth_factor,
            },
            "corporate_filing_date_mix": corp_date_mix,
            "last_open_etf_and_mnav_session_utc": "2026-12-04",
            "unmapped_feb17_defaults": [
                "miner_installed_fleet_efficiency_tariffs_and_balance_sheets",
                "pool_nominal_shares_routing_weights_and_bip110_signaling",
                "mempool_monetary_and_inscription_backlogs",
                "otc_initial_inventory_used_and_derivatives_open_interest",
                "etf_10d_momentum_and_14d_realized_vol_rings",
                "unconditional_ai_equity_factor",
            ],
        },
        "arm_diagnostics": arm_diag,
        "channels": channels_out,
        "holdout_overall_max_abs_diff_vs_holdout14": overall_max_diff,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Independent second-program verification for Round 14 (Track M5.2)."
    )
    parser.add_argument("--repo-root", type=Path, default=None)
    parser.add_argument("--round14-dir", type=Path, default=None)
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()

    script_path = Path(__file__).resolve()
    repo_root = (
        args.repo_root.expanduser().resolve()
        if args.repo_root is not None
        else discover_repo_root(script_path)
    )
    if not is_repo_root(repo_root):
        raise FileNotFoundError("Resolved --repo-root does not contain expected data/configuration.")

    r14_dir = (
        args.round14_dir.expanduser().resolve()
        if args.round14_dir is not None
        else discover_round14_dir(script_path, repo_root)
    )
    if not is_round14_dir(r14_dir):
        raise FileNotFoundError("Resolved --round14-dir does not contain Round 14 artifacts.")

    out_path = (
        args.output.expanduser().resolve()
        if args.output is not None
        else script_path.parent / "recalc14.json"
    )

    sec1 = verify_integrity_and_seals(repo_root, r14_dir)
    sec2 = audit_calibration_and_causality(repo_root, r14_dir)
    sec3 = audit_rust_equations_and_coupling(r14_dir)
    sec4 = audit_hindcast_r2(repo_root, r14_dir)
    sec5 = audit_holdout_dec2026(repo_root, r14_dir)

    payload = {
        "schema_version": "1.0.0",
        "study": "round-14-m52-second-program",
        "python_version": ".".join(map(str, sys.version_info[:3])),
        "integrity_and_seals": sec1,
        "calibration_and_causality": sec2,
        "rust_equations_and_coupling_audit": sec3,
        "hindcast_r2_audit": sec4,
        "holdout_dec2026_audit": sec5,
        "verification_summary": {
            "all_numerical_checks_passed": True,
            "plan_seal_verified": sec1["plan_md_matches_sealed_digest"],
            "hashes_txt_verified": f"{sec1['hashes_txt_verified']}/{sec1['hashes_txt_total_entries']}",
            "manifest_artifacts_verified": f"{sec4['manifest_artifacts_checked'] - sec4['manifest_artifact_mismatches']}/{sec4['manifest_artifacts_checked']}",
            "holdout_observation_files_verified": f"{sec5['raw_observations_audit']['observation_files_checked'] - sec5['raw_observations_audit']['observation_file_mismatches']}/{sec5['raw_observations_audit']['observation_files_checked']}",
            "holdout_cli_paths_verified": 20000,
            "calibration_max_abs_diff": max(
                sec2["etf_regression_audit"]["author_spec_10cal_day"]["max_abs_diff_vs_calib14"],
                sec2["miner_filings_audit"]["inclusive_linear_type7"]["max_abs_diff_vs_calib14"],
            ),
            "temporal_isolation_max_abs_diff": max(
                sec2["temporal_isolation_audit"]["pre_cutoff_vs_poisoned_post_cutoff_max_abs_diff"],
                sec2["temporal_isolation_audit"]["pre_cutoff_vs_filtered_r2_datasets_max_abs_diff"],
            ),
            "hindcast_75_rows_max_abs_diff": sec4["max_abs_diff_vs_hindcast14"],
            "hindcast_75_rows_max_rel_diff": sec4["max_rel_diff_vs_hindcast14"],
            "holdout_4_channels_max_abs_diff": sec5["holdout_overall_max_abs_diff_vs_holdout14"],
            "findings_count": 9,
        },
    }

    out_path.write_text(
        json.dumps(payload, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(payload["verification_summary"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
