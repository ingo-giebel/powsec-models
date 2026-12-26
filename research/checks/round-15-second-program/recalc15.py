#!/usr/bin/env python3
"""Independent standalone second-program verification for Round 15.

Verifies published SHA-256 seals, input provenance digests, summary and report
invariants, Holm-Bonferroni primary family decisions, structural plasticity
records, and—when forecast and raw data directories are supplied—reconstructs
all equity and crypto panels from raw sources without importing any author
Round 12 or Round 15 module, recomputing validation selection, pooled and
per-series detection scores, paired calendar-year bootstraps, equity drawdown
protection, World peak diagnostics, 477-coin transfer, 6-lag Bitcoin overlay,
truncation prefix equivalence, and shuffled-target controls.

Usage:
    python3.14 -B recalc15.py [--round15-dir PATH] [--forecast-dir PATH]
                              [--data-dir PATH] [--output PATH]
"""

import argparse
from collections import Counter
from hashlib import sha256
import json
import math
import multiprocessing as mp
import os
from pathlib import Path
import pickle
import re
import sys
from typing import Any

for _env_key in ("VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ.setdefault(_env_key, "1")

import numpy as np
import pandas as pd
from scipy.special import expit as scipy_expit


SEALED_PLAN_SHA256 = (
    "3837f083b6629901b58811f8b1e98e46270d0e860d891b0d4fe397fc7ccaed15"
)
CONTROLS = ("SWING", "DENSE", "PLASTIC", "EVOLUTION")
NEW_MODELS = ("HYPERNET", "FASTWEIGHT", "SELFSURGERY", "MORPHACT", "MODULAR_SPLIT")
ALL_MODELS = (*CONTROLS, *NEW_MODELS)
BASIS_NAMES = ("linear", "tanh", "relu", "sin", "gaussian")
MAJORS = ("BTC", "ETH", "LTC", "XRP", "BCH", "XLM")

REGIONAL_TABLES = (
    ("World", "Developed_3_Factors_Daily"),
    ("Europe", "Europe_3_Factors_Daily"),
    ("Japan", "Japan_3_Factors_Daily"),
    ("Asia-Pacific", "Asia_Pacific_ex_Japan_3_Factors_Daily"),
    ("North America", "North_America_3_Factors_Daily"),
)

PEAK_WINDOWS = (
    ("1998-07-01", "1998-10-31"),
    ("2000-01-01", "2002-12-31"),
    ("2007-07-01", "2009-06-30"),
    ("2011-04-01", "2011-12-31"),
    ("2020-01-15", "2020-05-31"),
    ("2021-11-01", "2022-12-31"),
)

STABLE_EXCLUSIONS = frozenset(
    "USDC TUSD PAX BUSD USDP FDUSD DAI SUSD USDS USDSB UST USTC USD1 USDE XUSD "
    "BFUSD RLUSD AEUR EURI EUR GBP AUD TRY BRL RUB UAH NGN ZAR JPY BIDR IDRT "
    "BVND BKRW VAI EURS USDSOLD PYUSD U USDD GUSD LUSD FRAX KGST RWUSD USDEB".split()
)
OTHER_EXCLUSIONS = frozenset(
    "WNXM PAXG XAUT WBTC WBETH BNSOL BTCB BETH WSTETH CBBTC WAXL_".split()
)
LEGACY_EXCLUSIONS = frozenset(("BCC", "BCHABC", "BCHSV"))
LEVERAGED_SUFFIXES = ("UP", "DOWN", "BULL", "BEAR")

ALLOCATED_PARAMS_EXPECTED = {
    "HYPERNET": (27 * 16 + 16) + (4 * 8 + 8) + (8 * 43 + 43) + (16 + 1),
    "FASTWEIGHT": (27 * 12 + 12) + (12 + 1) + (12 * 27) + 12,
    "SELFSURGERY": (27 * 24 + 24) + (24 + 1),
    "MORPHACT": (27 * 16 + 16) + (16 + 1) + (16 * 27) + (16 * 5),
    "MODULAR_SPLIT": (27 * 36 + 36) + (6 * 6) + (27 * 6 + 6),
}


def sha256_file(path: Path) -> str:
    h = sha256()
    with path.open("rb") as fp:
        for chunk in iter(lambda: fp.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(path: Path) -> Any:
    return json.loads(path.read_bytes())


def sigmoid(x: np.ndarray | float) -> np.ndarray | float:
    return scipy_expit(x)


def sigmoid_f64(x: np.ndarray | float) -> np.ndarray | float:
    return scipy_expit(np.asarray(x, dtype=np.float64))


def exact_auc(scores_arr: np.ndarray, labels: np.ndarray) -> float:
    x = np.asarray(scores_arr, dtype=np.float64)
    y = np.asarray(labels, dtype=np.float64)
    _, inv = np.unique(x, return_inverse=True)
    pos = np.bincount(inv, weights=y)
    neg = np.bincount(inv, weights=1.0 - y)
    cum_neg = np.cumsum(neg)
    return float(np.dot(pos, cum_neg - 0.5 * neg) / (pos.sum() * neg.sum()))


def bce_bits(logits: np.ndarray, labels: np.ndarray) -> float:
    x = np.asarray(logits, dtype=np.float64)
    y = np.asarray(labels, dtype=np.float64)
    return float(np.mean(np.logaddexp(0.0, x) - y * x) / math.log(2.0))


def holm_step_down(raw_pvals: list[float]) -> list[float]:
    m = len(raw_pvals)
    indexed = sorted(enumerate(raw_pvals), key=lambda pair: pair[1])
    adjusted = [0.0] * m
    running = 0.0
    for rank, (orig_idx, p_val) in enumerate(indexed):
        running = max(running, min(1.0, (m - rank) * p_val))
        adjusted[orig_idx] = running
    return adjusted


def hysteresis_share(ratio: np.ndarray, band: float = 0.2) -> np.ndarray:
    cur: float | None = None
    out = np.empty(len(ratio), dtype=np.float64)
    clipped = np.minimum(1.0, ratio)
    for i, x in enumerate(clipped):
        xv = float(x)
        if cur is None or abs(xv - cur) >= band - 1e-9:
            cur = xv
        out[i] = cur
    return out


def timing_pval(null_vals: np.ndarray, observed: float) -> float:
    return float((1 + int(np.sum(null_vals >= observed - 1e-12))) / (len(null_vals) + 1))


def numeric_max_diff(a: Any, b: Any, prefix: str = "") -> tuple[float, list[str]]:
    """Compare two nested JSON-like structures; return (max_abs_diff, mismatch_notes)."""
    if isinstance(a, bool) or isinstance(b, bool):
        if a != b:
            return float("inf"), [f"{prefix}: {a!r} != {b!r}"]
        return 0.0, []
    if isinstance(a, (int, float, np.number)) and isinstance(b, (int, float, np.number)):
        diff = abs(float(a) - float(b))
        return diff, []
    if type(a) is not type(b):
        return float("inf"), [f"{prefix}: type {type(a).__name__} != {type(b).__name__}"]
    if isinstance(a, dict):
        keys_a, keys_b = set(a.keys()), set(b.keys())
        notes: list[str] = []
        max_d = 0.0
        if keys_a != keys_b:
            notes.append(
                f"{prefix}: missing={sorted(keys_b - keys_a)} extra={sorted(keys_a - keys_b)}"
            )
            max_d = float("inf")
        for k in sorted(keys_a & keys_b):
            sub = f"{prefix}.{k}" if prefix else str(k)
            d, n = numeric_max_diff(a[k], b[k], sub)
            max_d = max(max_d, d)
            notes.extend(n)
        return max_d, notes
    if isinstance(a, list):
        if len(a) != len(b):
            return float("inf"), [f"{prefix}: len {len(a)} != {len(b)}"]
        max_d = 0.0
        notes = []
        for idx, (x, y) in enumerate(zip(a, b, strict=True)):
            d, n = numeric_max_diff(x, y, f"{prefix}[{idx}]")
            max_d = max(max_d, d)
            notes.extend(n)
        return max_d, notes
    if a != b:
        return float("inf"), [f"{prefix}: {a!r} != {b!r}"]
    return 0.0, []


# ---------------------------------------------------------------------------
# Section 1: Seals, Input Digests, Summary Invariants, Holm, Structures
# ---------------------------------------------------------------------------


def verify_hashes(round15_dir: Path) -> dict[str, Any]:
    lines = [
        ln.strip()
        for ln in (round15_dir / "HASHES.txt").read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    entries: dict[str, str] = {}
    mismatches: list[str] = []
    plan_digest = ""
    for idx, line in enumerate(lines):
        parts = line.split()
        if len(parts) != 2:
            mismatches.append(f"malformed line {idx + 1}: {line}")
            continue
        expected, rel_name = parts
        target = round15_dir / rel_name
        if not target.is_file():
            mismatches.append(f"missing: {rel_name}")
            continue
        actual = sha256_file(target)
        entries[rel_name] = actual
        if rel_name == "PLAN.txt":
            plan_digest = actual
        if actual != expected:
            mismatches.append(f"digest mismatch: {rel_name}")
    plan_ok = plan_digest == SEALED_PLAN_SHA256
    if not plan_ok:
        mismatches.append("PLAN.txt does not match sealed SHA-256 constant")
    return {
        "entries_checked": len(lines),
        "entries_verified": len(lines) - len(mismatches),
        "mismatches": mismatches,
        "plan_sha256": plan_digest,
        "plan_matches_sealed_constant": plan_ok,
        "digests": entries,
    }


def verify_raw_inputs(round15_dir: Path, data_dir: Path) -> dict[str, Any]:
    manifest = load_json(round15_dir / "inputs15.json")
    expected_map: dict[str, str] = manifest["sha256"]
    mismatches: list[str] = []
    verified: dict[str, str] = {}
    for rel_path, expected in sorted(expected_map.items()):
        target = data_dir / rel_path
        if not target.is_file():
            mismatches.append(f"missing: {rel_path}")
            continue
        actual = sha256_file(target)
        verified[rel_path] = actual
        if actual != expected:
            mismatches.append(f"digest mismatch: {rel_path}")
    return {
        "entries_checked": len(expected_map),
        "entries_verified": len(expected_map) - len(mismatches),
        "mismatches": mismatches,
        "digests": verified,
    }


def verify_summary_invariants(round15_dir: Path) -> dict[str, Any]:
    val15 = load_json(round15_dir / "val15.json")
    test15 = load_json(round15_dir / "test15.json")
    crypto15 = load_json(round15_dir / "crypto15.json")
    controls15 = load_json(round15_dir / "controls15.json")

    # 1. Candidate selection from validation cross-entropy
    selected_recalc = min(NEW_MODELS, key=lambda k: val15["models"][k]["bits"])
    cand = val15["candidate"]
    candidate_agreement = (
        selected_recalc == cand == test15["candidate"] == crypto15["candidate"] == controls15["candidate"]
    )
    val_new_bits = {k: val15["models"][k]["bits"] for k in NEW_MODELS}
    val_new_aucs = {k: val15["models"][k]["auc"] for k in NEW_MODELS}
    val_all_new_lose_to_swing = all(
        val15["models"][k]["gain_bits"] < 0.0 for k in NEW_MODELS
    )
    selected_lowest_new_val_auc = (
        min(NEW_MODELS, key=lambda k: val_new_aucs[k]) == cand
    )

    # 2. gain_bits consistency across every scoring table
    gain_bits_max_diff = 0.0
    for block in (
        val15["models"],
        test15["detection"]["models"],
        test15["world"]["models"],
        crypto15["six"]["models"],
        crypto15["transfer"]["models"],
        crypto15["delisted"]["models"],
        *(crypto15["coins"][c]["models"] for c in MAJORS),
    ):
        base = block["SWING"]["bits"]
        for m in ALL_MODELS:
            gain_bits_max_diff = max(
                gain_bits_max_diff,
                abs((base - block[m]["bits"]) - block[m]["gain_bits"]),
            )

    # 3. Refit temporal strictness (last_label < YYYY-01-01)
    refit_leak_violations: list[str] = []
    for stage_name, refit_map in (
        ("val", val15["refits"]),
        ("test", test15["refits"]),
        ("crypto", crypto15["refits"]),
        ("cut-test", controls15["prefix"]["test"]["refits"]),
        ("cut-crypto", controls15["prefix"]["crypto"]["refits"]),
    ):
        for yr_str, info in refit_map.items():
            if not (info["last_label"] < f"{int(yr_str):04d}-01-01"):
                refit_leak_violations.append(
                    f"{stage_name} {yr_str}: last_label={info['last_label']}"
                )

    # 4. World protection wealth & peaks ratio invariants
    world_end_max_diff = 0.0
    for m, row in test15["world_protection"].items():
        for suffix in ("", "_constant", "_held"):
            expected_end = 1e5 * math.exp(row["growth" + suffix])
            world_end_max_diff = max(
                world_end_max_diff, abs(expected_end - row["end" + suffix])
            )

    peak_ratio_max_diff = 0.0
    for pk in test15["peaks"]:
        u = pk["usual"]
        for m, mrow in pk["models"].items():
            peak_ratio_max_diff = max(
                peak_ratio_max_diff, abs(mrow["probability"] / u - mrow["at_high"])
            )
    cand_peak_ratios = [pk["models"][cand]["at_high"] for pk in test15["peaks"]]

    # 5. Six-coin partition sum consistency
    six_cases_sum = sum(crypto15["coins"][c]["cases"] for c in MAJORS)
    six_pos_sum = sum(
        crypto15["coins"][c]["cases"] * crypto15["coins"][c]["rate"] for c in MAJORS
    )
    six_rate_diff = abs(six_pos_sum / six_cases_sum - crypto15["six"]["rate"])

    # 6. Six-lag Bitcoin overlay wealth & geometric drawdown invariants
    overlay_max_diffs = {
        "lag_end_vs_exp_growth": 0.0,
        "mean_growth": 0.0,
        "mean_end": 0.0,
        "geometric_mean_fall": 0.0,
        "mean_end_constant": 0.0,
        "mean_growth_constant": 0.0,
    }
    overlay_day_count_ok = True
    overlay_shifts_ok = True
    for m, ov in crypto15["overlay"].items():
        lags = ov["lags"]
        if len(lags) != 6:
            overlay_day_count_ok = False
        if ov["shifts"] != 2488:
            overlay_shifts_ok = False
        g_vals: list[float] = []
        end_vals: list[float] = []
        log_dd_vals: list[float] = []
        c_end_vals: list[float] = []
        c_g_vals: list[float] = []
        for idx, lg in enumerate(lags):
            if lg["lag"] != idx or (lg["buy"] + lg["sell"] + lg["hold"]) != 2547:
                overlay_day_count_ok = False
            overlay_max_diffs["lag_end_vs_exp_growth"] = max(
                overlay_max_diffs["lag_end_vs_exp_growth"],
                abs(1e5 * math.exp(lg["growth"]) - lg["end"]),
            )
            g_vals.append(lg["growth"])
            end_vals.append(lg["end"])
            log_dd_vals.append(math.log1p(lg["fall"]))
            c_end_vals.append(lg["constant_end"])
            c_g_vals.append(math.log(lg["constant_end"] / 1e5))
        overlay_max_diffs["mean_growth"] = max(
            overlay_max_diffs["mean_growth"],
            abs(sum(g_vals) / 6.0 - ov["growth"]),
        )
        overlay_max_diffs["mean_end"] = max(
            overlay_max_diffs["mean_end"],
            abs(sum(end_vals) / 6.0 - ov["end"]),
        )
        overlay_max_diffs["geometric_mean_fall"] = max(
            overlay_max_diffs["geometric_mean_fall"],
            abs(math.expm1(sum(log_dd_vals) / 6.0) - ov["fall"]),
        )
        overlay_max_diffs["mean_end_constant"] = max(
            overlay_max_diffs["mean_end_constant"],
            abs(sum(c_end_vals) / 6.0 - ov["end_constant"]),
        )
        overlay_max_diffs["mean_growth_constant"] = max(
            overlay_max_diffs["mean_growth_constant"],
            abs(sum(c_g_vals) / 6.0 - ov["growth_constant"]),
        )

    # 7. Holm-Bonferroni primary family recomputation
    eq_det = test15["detection"]["models"]
    eq_pro = test15["protection"][cand]
    cr_det = crypto15["six"]["models"]
    cr_pro = crypto15["overlay"][cand]

    raw_primary = {
        "equity_detection": {
            "raw": eq_det[cand]["p_gain"],
            "auc_gain": eq_det[cand]["auc"] - eq_det["SWING"]["auc"],
            "gate": (eq_det[cand]["auc"] - eq_det["SWING"]["auc"]) > 0.0,
        },
        "equity_protection": {
            "raw": eq_pro["p_fall"],
            "growth_difference": eq_pro["growth"] - eq_pro["growth_constant"],
            "gate": (eq_pro["growth"] - eq_pro["growth_constant"]) >= 0.0,
        },
        "crypto_detection": {
            "raw": cr_det[cand]["p_gain"],
            "auc_gain": cr_det[cand]["auc"] - cr_det["SWING"]["auc"],
            "gate": (cr_det[cand]["auc"] - cr_det["SWING"]["auc"]) > 0.0,
        },
        "crypto_protection": {
            "raw": cr_pro["p_fall"],
            "growth_difference": cr_pro["growth"] - cr_pro["growth_constant"],
            "gate": (cr_pro["growth"] - cr_pro["growth_constant"]) >= 0.0,
        },
    }
    keys_order = list(raw_primary.keys())
    holm_adj = holm_step_down([raw_primary[k]["raw"] for k in keys_order])
    for k, hp in zip(keys_order, holm_adj, strict=True):
        raw_primary[k]["holm"] = hp
        raw_primary[k]["passed"] = bool(raw_primary[k]["gate"] and hp < 0.05)

    holm_max_diff, holm_notes = numeric_max_diff(raw_primary, controls15["primary"])

    # 8. Exact re-rendering of test15.txt
    rendered_text = render_test15_txt(val15, test15, crypto15, controls15)
    published_text = (round15_dir / "test15.txt").read_text(encoding="utf-8")
    test15_txt_exact_match = rendered_text == published_text

    return {
        "candidate_selected": selected_recalc,
        "candidate_agreement_all_artifacts": candidate_agreement,
        "val_new_bits": val_new_bits,
        "val_new_aucs": val_new_aucs,
        "val_all_new_lose_to_swing_bits": val_all_new_lose_to_swing,
        "selected_has_lowest_new_val_auc": selected_lowest_new_val_auc,
        "gain_bits_max_abs_diff": gain_bits_max_diff,
        "refit_temporal_leak_violations": refit_leak_violations,
        "world_end_formula_max_abs_diff": world_end_max_diff,
        "peak_ratio_formula_max_abs_diff": peak_ratio_max_diff,
        "candidate_world_peak_ratios": cand_peak_ratios,
        "candidate_world_peaks_all_below_one": all(r < 1.0 for r in cand_peak_ratios),
        "six_coin_cases_sum_matches": six_cases_sum == crypto15["six"]["cases"],
        "six_coin_rate_max_abs_diff": six_rate_diff,
        "btc_overlay_invariants_max_abs_diff": overlay_max_diffs,
        "btc_overlay_day_counts_exact_2547": overlay_day_count_ok,
        "btc_overlay_shifts_exact_2488": overlay_shifts_ok,
        "primary_family": raw_primary,
        "primary_family_pass_count": sum(1 for v in raw_primary.values() if v["passed"]),
        "primary_family_max_abs_diff": holm_max_diff,
        "primary_family_notes": holm_notes,
        "test15_txt_exact_match": test15_txt_exact_match,
    }


def render_test15_txt(
    v: dict[str, Any],
    e: dict[str, Any],
    c: dict[str, Any],
    t: dict[str, Any],
) -> str:
    candidate = v["candidate"]
    lines = [
        "ROUND 15 | historical replay | selected " + candidate,
        "Primary family (one-sided; protection also needs nonnegative growth difference)",
    ]
    for key, row in t["primary"].items():
        lines.append(
            f"{key:22} p={row['raw']:.6f} Holm={row['holm']:.6f} "
            f"gate={row['gate']} pass={row['passed']}"
        )
    for key, data in (
        ("US validation", v),
        ("Equities", e["detection"]),
        ("World", e["world"]),
        ("Six coins", c["six"]),
        ("Transfer", c["transfer"]),
        ("Transfer: delisted", c["delisted"]),
    ):
        lines.extend(
            [
                "",
                f"{key}: {data['cases']:,} cases, event rate {data['rate']:.3%}",
                "Model             AUC    bits lost   bits saved vs SWING   raw p (AUC gain)",
            ]
        )
        for k, r in data["models"].items():
            p = f"{r['p_gain']:.5f}" if "p_gain" in r else "-"
            lines.append(
                f"{k:16} {r['auc']:.4f}   {r['bits']:.5f}       "
                f"{r['gain_bits']:+.5f}              {p}"
            )
    for key, rows in (
        ("Equities", e["protection"]),
        ("World", e["world_protection"]),
        ("BTC, mean over delays 0-5", c["overlay"]),
    ):
        lines.extend(
            [
                "",
                key
                + " | C: matched constant share | p: unadjusted timing | USD: mean end balance",
                "Model           growth   C growth   fall    C fall   p(fall) p(growth)   USD",
            ]
        )
        for k, r in rows.items():
            lines.append(
                f"{k:16} {r['growth']:6.3f}   {r['growth_constant']:6.3f} "
                f"{r['fall']:8.2%} {r['fall_constant']:8.2%}   "
                f"{r['p_fall']:.4f}  {r['p_growth']:.4f}   "
                f"{r.get('end', 0):,.0f}".removesuffix("   0")
            )
    lines.extend(
        ["", "World peaks | last available risk / training frequency for " + candidate]
    )
    lines.extend(
        f"{x['high']}  {x['models'][candidate]['at_high']:.4f}   "
        f"sessions until -10%: {x['sessions_to_10']}"
        for x in e["peaks"]
    )
    lines.extend(["", f"Prefix within tolerance: {t['prefix_passed']}"])
    for k, row in t["shuffled"].items():
        vals = row["auc"].values()
        lines.append(f"{k} shuffled AUC range: {min(vals):.5f} to {max(vals):.5f}")
    return "\n".join(lines) + "\n"


def summarize_structure_members(rows: list[dict[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key in (
        "allocated_parameters",
        "input_edges",
        "active_parameters",
        "width",
        "modules",
        "trace_norm",
        "alpha_norm",
        "delta_norm",
    ):
        if key in rows[0]:
            vals = [x[key] for x in rows]
            out[key] = {"min": min(vals), "max": max(vals), "mean": sum(vals) / len(vals)}
    if "dominant" in rows[0]:
        out["dominant"] = dict(Counter(b for x in rows for b in x["dominant"]))
    if "history" in rows[0]:
        events = [ev for x in rows for ev in x["history"]]
        out["events"] = {
            k: sum(ev[k] for ev in events)
            for k in ("pruned", "reset", "split", "edges_cut")
            if k in events[0]
        }
        if "modules" in rows[0]:
            out["events"]["split"] = sum(ev["destination"] is not None for ev in events)
    return out


def verify_structures(
    round15_dir: Path, forecast_dir: Path | None = None
) -> dict[str, Any]:
    st = load_json(round15_dir / "info15-structures.json")
    violations: list[str] = []
    last_summary_max_diff = 0.0
    step159_audit: dict[str, Any] = {}

    for stage, final_year in (("test", "2025"), ("crypto", "2026")):
        last_block = st["last"][stage]
        refit_block = st["refits"][stage][final_year]
        recomputed = {k: summarize_structure_members(last_block[k]) for k in NEW_MODELS}
        d, notes = numeric_max_diff(recomputed, refit_block, f"structures.{stage}.{final_year}")
        last_summary_max_diff = max(last_summary_max_diff, d)
        violations.extend(notes)

        for k in NEW_MODELS:
            members = last_block[k]
            if len(members) != 12:
                violations.append(f"{stage}.{k}: expected 12 members, got {len(members)}")
            for idx, m in enumerate(members):
                if m["allocated_parameters"] != ALLOCATED_PARAMS_EXPECTED[k]:
                    violations.append(
                        f"{stage}.{k}[{idx}]: allocated={m['allocated_parameters']} "
                        f"!= {ALLOCATED_PARAMS_EXPECTED[k]}"
                    )
                if k == "HYPERNET":
                    if m["input_edges"] != 432 or m["delta_norm"] <= 0.0:
                        violations.append(f"{stage}.HYPERNET[{idx}] edge/norm invariant failed")
                elif k == "FASTWEIGHT":
                    if m["input_edges"] != 324 or m["trace_norm"] <= 0.0 or m["alpha_norm"] <= 0.0:
                        violations.append(f"{stage}.FASTWEIGHT[{idx}] edge/norm invariant failed")
                elif k == "SELFSURGERY":
                    exp_active = m["input_edges"] + 2 * m["width"] + 1
                    if m["active_parameters"] != exp_active:
                        violations.append(f"{stage}.SELFSURGERY[{idx}] active_parameters mismatch")
                    if len(m["history"]) != 8 or m["history"][-1]["width"] != m["width"]:
                        violations.append(f"{stage}.SELFSURGERY[{idx}] history length/width mismatch")
                elif k == "MORPHACT":
                    exp_inf = m["input_edges"] + 16 + 80 + 17
                    if m["inference_parameters"] != exp_inf:
                        violations.append(f"{stage}.MORPHACT[{idx}] inference_parameters mismatch")
                    for u_idx, mix in enumerate(m["mixtures"]):
                        if abs(sum(mix) - 1.0) > 1e-5:
                            violations.append(f"{stage}.MORPHACT[{idx}] mixture[{u_idx}] sum != 1")
                        dom = BASIS_NAMES[int(np.argmax(mix))]
                        if dom != m["dominant"][u_idx]:
                            violations.append(f"{stage}.MORPHACT[{idx}] dominant[{u_idx}] mismatch")
                elif k == "MODULAR_SPLIT":
                    mods = m["modules"]
                    if (
                        m["active_parameters"] != 202 * mods
                        or m["input_edges"] != 162 * mods
                        or m["width"] != 6 * mods
                    ):
                        violations.append(f"{stage}.MODULAR_SPLIT[{idx}] parameter/edge scaling mismatch")
                    if abs(sum(m["traffic"]) - 1.0) > 1e-5:
                        violations.append(f"{stage}.MODULAR_SPLIT[{idx}] traffic sum != 1")
                    if len(m["history"]) != 8 or m["history"][-1]["modules"] != mods:
                        violations.append(f"{stage}.MODULAR_SPLIT[{idx}] history length/modules mismatch")

        # Audit post-final-gradient step-159 cycle mutations in final refit
        surg_last = last_block["SELFSURGERY"]
        mod_last = last_block["MODULAR_SPLIT"]
        step159_audit[f"{stage}_{final_year}"] = {
            "selfsurgery_step159_splits": sum(m["history"][-1]["split"] for m in surg_last),
            "selfsurgery_step159_prunes": sum(m["history"][-1]["pruned"] for m in surg_last),
            "selfsurgery_step159_resets": sum(m["history"][-1]["reset"] for m in surg_last),
            "selfsurgery_step159_edges_cut": sum(m["history"][-1]["edges_cut"] for m in surg_last),
            "modular_split_step159_splits": sum(
                1 for m in mod_last if m["history"][-1]["destination"] is not None
            ),
            "modular_split_step159_prunes": sum(m["history"][-1]["pruned"] for m in mod_last),
        }

    # Optional full refit check against forecast_dir/*-info.json
    full_info_max_diff: float | None = None
    full_info_stages_checked: list[str] = []
    all_refit_step159: dict[str, Any] = {}
    if forecast_dir is not None:
        full_info_max_diff = 0.0
        for stage in ("val", "test", "crypto"):
            info_path = forecast_dir / f"{stage}-info.json"
            if not info_path.is_file():
                continue
            full_info_stages_checked.append(stage)
            raw_info = load_json(info_path)
            rebuilt_stage: dict[str, Any] = {}
            min_surg_hist_width = 999
            s159_surg_splits = 0
            s159_surg_edges = 0
            s159_mod_splits = 0
            s159_mod_prunes = 0
            n_mod_members = 0
            for yr, models_map in raw_info.items():
                enriched: dict[str, list[dict[str, Any]]] = {}
                for k in NEW_MODELS:
                    rows = []
                    for item in models_map[k]:
                        row = dict(item)
                        if k == "MODULAR_SPLIT":
                            row["active_parameters"] = 202 * row["modules"]
                        if k == "MORPHACT":
                            row["inference_parameters"] = row["input_edges"] + 16 + 80 + 17
                        rows.append(row)
                    enriched[k] = rows
                rebuilt_stage[yr] = {
                    k: summarize_structure_members(enriched[k]) for k in NEW_MODELS
                }
                for m in enriched["SELFSURGERY"]:
                    min_surg_hist_width = min(
                        min_surg_hist_width, min(ev["width"] for ev in m["history"])
                    )
                    s159_surg_splits += m["history"][-1]["split"]
                    s159_surg_edges += m["history"][-1]["edges_cut"]
                for m in enriched["MODULAR_SPLIT"]:
                    n_mod_members += 1
                    s159_mod_splits += int(m["history"][-1]["destination"] is not None)
                    s159_mod_prunes += m["history"][-1]["pruned"]
            d, notes = numeric_max_diff(rebuilt_stage, st["refits"][stage], f"refits.{stage}")
            full_info_max_diff = max(full_info_max_diff, d)
            violations.extend(notes)
            all_refit_step159[stage] = {
                "selfsurgery_min_history_width": min_surg_hist_width,
                "selfsurgery_step159_total_splits": s159_surg_splits,
                "selfsurgery_step159_total_edges_cut": s159_surg_edges,
                "modular_split_step159_splits": s159_mod_splits,
                "modular_split_total_members": n_mod_members,
                "modular_split_step159_prunes": s159_mod_prunes,
            }

    return {
        "allocated_parameter_counts": ALLOCATED_PARAMS_EXPECTED,
        "last_refit_summary_max_abs_diff": last_summary_max_diff,
        "full_info_stages_checked": full_info_stages_checked,
        "full_info_refits_max_abs_diff": full_info_max_diff,
        "invariant_violations": violations,
        "step159_final_refit_mutations": step159_audit,
        "step159_all_refits_mutations": all_refit_step159,
    }


# ---------------------------------------------------------------------------
# Section 2: Independent Raw Equity & Crypto Panel Reconstruction
# ---------------------------------------------------------------------------


def parse_french_daily_csv(csv_path: Path, section: str | None = None) -> pd.DataFrame:
    lines = csv_path.read_text(encoding="utf-8", errors="replace").splitlines()
    start_scan = 0
    if section is not None:
        start_scan = next(idx for idx, ln in enumerate(lines) if section in ln)
    date_re = re.compile(r"\s*\d{8}")
    first_data = next(
        idx for idx in range(start_scan, len(lines)) if date_re.match(lines[idx])
    )
    columns = [tok.strip() for tok in lines[first_data - 1].split(",")][1:]
    dates: list[str] = []
    values: list[list[float]] = []
    for ln in lines[first_data:]:
        if not date_re.match(ln):
            break
        toks = [tok for tok in ln.replace(" ", "").split(",") if tok]
        dates.append(str(int(float(toks[0]))))
        values.append([float(tok) for tok in toks[1:]])
    df = pd.DataFrame(values, index=pd.to_datetime(dates, format="%Y%m%d"), columns=columns)
    return df.where(df > -99.0) / 100.0


def build_own_features(r: pd.Series) -> np.ndarray:
    """Reconstruct the 13 single-series features from daily log returns."""
    s = r.cumsum()
    std_fn = lambda k, m=None: r.rolling(k, min_periods=m or (k // 2)).std() + 1e-9
    y_vol = std_fn(252, 126)
    hi_1y = s.rolling(252, min_periods=126).max()
    hi_2y = s.rolling(504, min_periods=252).max()
    norm_ret = lambda k: (s - s.shift(k)) / (y_vol * math.sqrt(k))
    ewm_vol = r.pow(2).ewm(halflife=21, min_periods=42).mean().pow(0.5)
    down_share = r.clip(upper=0.0).pow(2).rolling(63, min_periods=42).sum() / (
        r.pow(2).rolling(63, min_periods=42).sum() + 1e-12
    )
    days_since_hi = (
        s.rolling(252, min_periods=126).apply(
            lambda a: len(a) - 1 - int(np.argmax(a)), raw=True
        )
        / 252.0
    )
    return np.column_stack(
        [
            np.log(ewm_vol * math.sqrt(252.0)) + 1.6,
            norm_ret(5),
            norm_ret(21),
            norm_ret(63),
            norm_ret(252),
            (s - hi_1y) / (y_vol * math.sqrt(252.0)),
            (s - hi_2y) / (y_vol * math.sqrt(504.0)),
            np.log(std_fn(21) / y_vol),
            np.log(std_fn(63) / std_fn(504, 252)),
            np.log(ewm_vol / ewm_vol.expanding(504).median()),
            4.0 * (down_share - 0.5),
            r.rolling(63, min_periods=42).skew(),
            days_since_hi,
        ]
    )


def build_wide_features(ind: pd.DataFrame, mk: pd.Series) -> np.ndarray:
    """Reconstruct the 14 US cross-industry market-structure features."""
    panel = ind.dropna(axis=1, how="all")
    ok = panel.notna().values
    t_len = len(panel)
    cum = panel.fillna(0.0).cumsum()
    mkt_own = build_own_features(mk)
    z_df = (panel / (panel.rolling(252, min_periods=126).std() + 1e-9)).clip(-6.0, 6.0)
    z_mat = np.nan_to_num(z_df.values)
    corr_block = np.full((t_len, 5), np.nan, dtype=np.float64)
    for t in range(252, t_len, 5):
        valid_cols = ok[t - 251 : t + 1].all(axis=0)
        sub = z_mat[t - 251 : t + 1][:, valid_cols]
        n_cols = int(valid_cols.sum())
        for j, win in ((0, 252), (1, 63)):
            jitter = 1e-12 * np.random.default_rng(0).standard_normal((n_cols, win))
            cmat = np.corrcoef(sub[-win:].T + jitter)
            corr_block[t, j] = (cmat.sum() - n_cols) / (n_cols * (n_cols - 1))
            eig = np.linalg.eigvalsh(cmat)
            corr_block[t, 2 + j] = eig[-max(1, n_cols // 10) :].sum() / n_cols
        cov = np.cov(sub[:-21].T) + 0.1 * np.eye(n_cols)
        centered = sub[-21:] - sub[:-21].mean(axis=0)
        inv_cov = np.linalg.inv(cov)
        turb = np.einsum("ij,jk,ik->i", centered, inv_cov, centered).mean() / n_cols
        corr_block[t, 4] = math.log(float(turb))

    corr_filled = pd.DataFrame(corr_block, index=panel.index).ffill(limit=5).values
    n_avail = panel.notna().sum(axis=1)
    above_200 = (
        (cum > cum.rolling(200, min_periods=100).mean()) & panel.notna()
    ).sum(axis=1) / n_avail
    new_low = (
        ((cum <= cum.rolling(252, min_periods=126).min()) & panel.notna())
        .sum(axis=1)
        .rolling(21)
        .mean()
        / n_avail
    )
    cs_std = panel.std(axis=1)
    disp = np.log(cs_std.rolling(21).mean() / cs_std.rolling(252, min_periods=126).mean())
    mk_scale = mk.rolling(252, min_periods=126).std() * math.sqrt(63.0)

    def rel_group(cols_a: list[str], cols_b: list[str] | pd.Series) -> pd.Series:
        left = panel[cols_a].mean(axis=1).rolling(63).sum()
        right = (
            cols_b.rolling(63).sum()
            if isinstance(cols_b, pd.Series)
            else panel[cols_b].mean(axis=1).rolling(63).sum()
        )
        return (left - right) / mk_scale

    return np.column_stack(
        [
            mkt_own[:, 2],
            mkt_own[:, 4],
            mkt_own[:, 5],
            mkt_own[:, 9],
            4.0 * (corr_filled[:, 0] - 0.5),
            6.0 * (corr_filled[:, 1] - corr_filled[:, 0]),
            6.0 * (corr_filled[:, 2] - 0.7),
            8.0 * (corr_filled[:, 3] - corr_filled[:, 2]),
            corr_filled[:, 4],
            4.0 * (above_200 - 0.5),
            2.0 * disp,
            rel_group(["Banks"], mk),
            rel_group(["Steel", "Autos", "Mach", "BldMt"], ["Food", "Util", "Drugs", "Hshld"]),
            6.0 * new_low,
        ]
    )


def equity_crash_outcome(r: pd.Series, horizon: int = 63, depth: float = 0.10) -> np.ndarray:
    s = r.cumsum().values
    n = len(s)
    y = np.full(n, np.nan, dtype=np.float64)
    thresh = math.log(1.0 - depth)
    for t in range(n - horizon):
        y[t] = float(s[t + 1 : t + horizon + 1].min() - s[t] <= thresh)
    return y


def load_equities_panel(data_dir: Path, end_year: int) -> dict[str, Any]:
    r12_data = data_dir / "round12" / "data"
    ind_csv = next((r12_data / "x_49_Industry_Portfolios_daily").glob("*"))
    ff_csv = next((r12_data / "x_F-F_Research_Data_Factors_daily").glob("*"))

    ind_raw = parse_french_daily_csv(ind_csv, "Average Value Weighted Returns -- Daily")
    ff_raw = parse_french_daily_csv(ff_csv)
    ind = np.log1p(ind_raw)
    mk = np.log1p(ff_raw["Mkt-RF"] + ff_raw["RF"])
    rf = np.log1p(ff_raw["RF"])
    reg: dict[str, pd.Series] = {}
    for label, folder in REGIONAL_TABLES:
        csv_path = next((r12_data / f"x_{folder}").glob("*"))
        rdf = parse_french_daily_csv(csv_path)
        reg[label] = np.log1p(rdf["Mkt-RF"] + rdf["RF"])

    stop = f"{end_year}-01-01"
    ind = ind[ind.index < stop]
    mk = mk[mk.index < stop]
    cal = mk.index
    week = np.arange(504, len(cal), 5)
    days = cal[week]
    series_map = {"Market": mk, **{c: ind[c] for c in ind.columns}, **reg}
    wide_mat = build_wide_features(ind, mk)

    n_series = len(series_map)
    x_arr = np.full((n_series, len(week), 27), np.nan, dtype=np.float32)
    y_arr = np.full((n_series, len(week)), np.nan, dtype=np.float32)
    l_mat = np.full((len(cal), n_series), np.nan, dtype=np.float64)
    known = np.full((n_series, len(week)), np.datetime64("2100-01-01"))

    for i, r_ser in enumerate(series_map.values()):
        r_clean = r_ser[r_ser.index < stop].dropna()
        if r_clean.empty:
            continue
        l_mat[:, i] = r_clean.cumsum().reindex(cal, method="ffill").values
        ix = r_clean.index.get_indexer(days)
        ok = ix >= 0
        x_arr[i, ok, :13] = build_own_features(r_clean)[ix[ok]]
        x_arr[i, ok, 13:] = wide_mat[week[ok]]
        y_arr[i, ok] = equity_crash_outcome(r_clean)[ix[ok]]
        ok_mat = ok & (ix + 63 < len(r_clean))
        known[i, ok_mat] = r_clean.index[ix[ok_mat] + 63].values.astype("datetime64[D]")

    return {
        "X": x_arr,
        "Y": y_arr,
        "days": days,
        "known": known,
        "ntrain": 50,
        "L": l_mat,
        "cal": cal,
        "week": week,
        "bill": rf.reindex(cal).fillna(0.0).values,
        "names": list(series_map.keys()),
    }


def load_crypto_panel(data_dir: Path, end_year: int) -> dict[str, Any]:
    raw = load_json(data_dir / "round11" / "data" / "coins.json")
    base_names = {sym[:-4] for sym in raw}
    prices: dict[str, pd.Series] = {}
    delisted: list[bool] = []

    ordered = list(MAJORS) + sorted(base_names - set(MAJORS))
    for name in ordered:
        is_lev = any(
            name.endswith(suf) and (name[: -len(suf)] in base_names or name == suf)
            for suf in LEVERAGED_SUFFIXES
        )
        if name in STABLE_EXCLUSIONS or name in OTHER_EXCLUSIONS or name in LEGACY_EXCLUSIONS or is_lev:
            continue
        entry = raw[name + "USDT"]
        ser = pd.Series(entry["close"], index=pd.to_datetime(entry["days"]), dtype=float)
        ser = ser[(ser > 0.0) & (ser.index.year < end_year)]
        ser = np.log(ser[~ser.index.duplicated(keep="last")].sort_index())
        gap_days = ser.index.to_series().diff().dt.days
        seg_id = ((gap_days >= 3) & (ser.diff().abs() > math.log(3.0))).cumsum()
        for seg_idx, (_, seg) in enumerate(ser.groupby(seg_id)):
            if seg.empty:
                continue
            seg_name = name + (f"#{seg_idx + 1}" if seg_idx else "")
            prices[seg_name] = seg
            delisted.append(entry["status"] == "BREAK")

    assert list(prices.keys())[:6] == list(MAJORS), "first 6 coins must match MAJORS"
    days = pd.date_range(prices["BTC"].index.min(), prices["BTC"].index.max(), freq="D")
    btc_lp = prices["BTC"].reindex(days)
    assert btc_lp.notna().all(), "BTC daily grid must have no gaps"

    btc_feats = build_own_features(btc_lp.diff())
    disp = (
        pd.DataFrame({k: prices[k].diff() for k in MAJORS})
        .std(axis=1)
        .rolling(21)
        .mean()
    )
    common = np.insert(
        btc_feats, 10, np.log(disp.reindex(days).values + 1e-9), axis=1
    )

    n_series = len(prices)
    x_arr = np.full((n_series, len(days), 27), np.nan, dtype=np.float32)
    y_arr = np.full((n_series, len(days)), np.nan, dtype=np.float32)
    known = np.broadcast_to(
        (days + pd.Timedelta(days=30)).values.astype("datetime64[D]"),
        (n_series, len(days)),
    )
    last_day = days[-1]

    for j, s in enumerate(prices.values()):
        s = s[s.index >= days[0]]
        if len(s) < 2:
            continue
        ix = days.get_indexer(s.index)
        assert ix.min() >= 0
        x_arr[j, ix, :13] = build_own_features(s.diff())
        x_arr[j, ix, 13:] = common[ix]
        swing = (
            s.diff().pow(2).ewm(halflife=30, min_periods=60).mean() * 21.0
        ).pow(0.5).values
        # Explicit forward (t, t + 30D] minimum without descending-index rolling
        t_ns = s.index.values.astype("datetime64[ns]")
        hi_ns = (s.index + pd.Timedelta(days=30)).values.astype("datetime64[ns]")
        right_idx = np.searchsorted(t_ns, hi_ns, side="right")
        vals = s.values
        low = np.full(len(vals), np.nan, dtype=np.float64)
        for idx_i in range(len(vals)):
            r_end = int(right_idx[idx_i])
            if r_end > idx_i + 1:
                low[idx_i] = float(vals[idx_i + 1 : r_end].min())
        matured = np.asarray((s.index + pd.Timedelta(days=30)) <= last_day, dtype=bool)
        valid = np.isfinite(swing) & np.isfinite(low) & matured
        y_arr[j, ix[valid]] = (
            (low[valid] - vals[valid]) <= (-1.5 * swing[valid])
        ).astype(np.float32)

    return {
        "days": days,
        "lp": btc_lp.values,
        "X": x_arr,
        "Y": y_arr,
        "known": known,
        "ntrain": 6,
        "names": list(prices.keys()),
        "delisted": np.array(delisted, dtype=bool),
    }


def build_refit_audit(
    panel: dict[str, Any], cuts: range, span: int
) -> tuple[np.ndarray, dict[str, dict[str, Any]]]:
    x_fin = np.isfinite(panel["X"][: panel["ntrain"]]).all(axis=2)
    y_fin = np.isfinite(panel["Y"][: panel["ntrain"]])
    days = panel["days"]
    usual = np.full(len(days), np.nan, dtype=np.float64)
    audit: dict[str, dict[str, Any]] = {}
    for year in cuts:
        cutoff = np.datetime64(f"{year}-01-01")
        tr_mask = x_fin & y_fin & (panel["known"][: panel["ntrain"]] < cutoff)
        if span == 5:
            cal = panel["cal"]
            week = panel["week"]
            grid_mature = cal[np.minimum(week + 63, len(cal) - 1)].year < year
            assert np.array_equal(tr_mask, x_fin & y_fin & grid_mature)
        y_tr = panel["Y"][: panel["ntrain"]][tr_mask]
        u_val = float(y_tr.mean())
        usual[(days.year >= year) & (days.year < year + span)] = u_val
        audit[str(year)] = {
            "rows": int(len(y_tr)),
            "usual": u_val,
            "last_label": str(panel["known"][: panel["ntrain"]][tr_mask].max()),
        }
    return usual, audit


def load_archived_r12_controls(
    data_dir: Path, panel: dict[str, Any], stage: str
) -> dict[str, np.ndarray]:
    pkl_path = data_dir / "round12" / f"forecasts12-{stage}.pkl"
    with pkl_path.open("rb") as fp:
        blob = pickle.load(fp)
    assert np.array_equal(blob["weeks"], panel["week"]), f"weeks mismatch in {stage}"
    out: dict[str, np.ndarray] = {}
    for m in CONTROLS:
        n_runs = 1 if m == "SWING" else 3
        out[m] = np.mean([blob["F"][m, r] for r in range(n_runs)], axis=0)
    return out


# ---------------------------------------------------------------------------
# Section 3: Scoring, Paired Bootstrap, Protection, Peaks, Overlay, Controls
# ---------------------------------------------------------------------------


def score_panel(
    forecasts: dict[str, np.ndarray],
    mask: np.ndarray,
    panel: dict[str, Any],
    do_bootstrap: bool = False,
) -> dict[str, Any]:
    y = panel["Y"][mask].astype(np.float64)
    years = panel["days"].year.values[np.nonzero(mask)[1]]
    assert 0.0 < float(y.mean()) < 1.0
    uniq_yr, grp = np.unique(years, return_inverse=True)
    counts: np.ndarray | None = None
    if do_bootstrap:
        rng = np.random.default_rng(12)
        counts = np.array(
            [
                np.bincount(rng.integers(len(uniq_yr), size=len(uniq_yr)), minlength=len(uniq_yr))
                for _ in range(2000)
            ],
            dtype=np.float64,
        )

    rows: dict[str, dict[str, Any]] = {}
    base_bits = 0.0
    swing_rep: np.ndarray | None = None
    for m in ALL_MODELS:
        x = forecasts[m][mask].astype(np.float64)
        assert np.isfinite(x).all(), f"non-finite forecast in {m}"
        b = bce_bits(x, y)
        if m == "SWING":
            base_bits = b
        row: dict[str, Any] = {
            "auc": exact_auc(x, y),
            "bits": b,
            "gain_bits": base_bits - b,
        }
        if do_bootstrap and counts is not None:
            bins = pd.qcut(x, 4000, labels=False, duplicates="drop")
            p_tab = np.zeros((len(uniq_yr), 4000), dtype=np.float64)
            n_tab = np.zeros((len(uniq_yr), 4000), dtype=np.float64)
            np.add.at(p_tab, (grp, bins), y)
            np.add.at(n_tab, (grp, bins), 1.0 - y)
            pos = counts @ p_tab
            neg = counts @ n_tab
            rep = (pos * (np.cumsum(neg, axis=1) - 0.5 * neg)).sum(axis=1) / (
                pos.sum(axis=1) * neg.sum(axis=1)
            )
            assert np.isfinite(rep).all()
            row["ci"] = np.quantile(rep, [0.025, 0.975]).tolist()
            if m == "SWING":
                swing_rep = rep
            else:
                assert swing_rep is not None
                diff_rep = rep - swing_rep
                row["p_gain"] = float((1 + int(np.sum(rep <= swing_rep))) / 2001)
                row["gain_ci"] = np.quantile(diff_rep, [0.025, 0.975]).tolist()
        rows[m] = row
    return {"cases": int(len(y)), "rate": float(y.mean()), "models": rows}


def equity_paths_stats(w: np.ndarray, r: np.ndarray, b: np.ndarray) -> np.ndarray:
    g = np.log1p(w * r + (1.0 - w) * b)
    g[..., 1:] -= 0.0005 * np.abs(np.diff(w, axis=-1))
    cum = np.cumsum(g, axis=-1)
    peak = np.maximum.accumulate(np.maximum(cum, 0.0), axis=-1)
    return np.stack((cum[..., -1], (cum - peak).min(axis=-1)), axis=-1)


def summarize_protection_block(
    base: np.ndarray, null: np.ndarray, common: int
) -> dict[str, Any]:
    (g, f), (gc, fc), (gh, fh) = base[:3]
    return {
        "growth": float(g),
        "fall": float(math.expm1(float(f))),
        "growth_constant": float(gc),
        "fall_constant": float(math.expm1(float(fc))),
        "growth_held": float(gh),
        "fall_held": float(math.expm1(float(fh))),
        "share": float(base[3, 0]),
        "changes": float(base[3, 1]),
        "p_growth": timing_pval(null[:, 0], float(g)),
        "p_fall": timing_pval(null[:, 1], float(f)),
        "shifts": int(len(null)),
        "common_shifts": int(common),
        "p_common": timing_pval(null[:common, 1], float(f)),
    }


def _equity_protection_worker(
    task: tuple[str, np.ndarray, np.ndarray, np.ndarray]
) -> tuple[str, dict[str, Any], dict[str, Any], dict[str, Any]]:
    name, q_mat, r_mat, bill = task
    lengths = np.isfinite(q_mat).sum(axis=0)
    offsets = np.arange(0, int(lengths.max()) - 126, 5)
    common = int((offsets < int(lengths.min()) - 126).sum())

    all_base: list[np.ndarray] = []
    all_shifts: list[np.ndarray] = []
    world_summary: dict[str, Any] = {}
    for i, n_len in enumerate(lengths):
        n = int(n_len)
        w = q_mat[-n:, i]
        r = r_mat[-n:, i]
        b = bill[-n:]
        assert np.isfinite(w + r + b).all()
        base = np.vstack(
            [
                equity_paths_stats(
                    np.stack((w, np.full(n, w.mean()), np.ones(n))), r, b
                ),
                [float(w.mean()), float((np.abs(np.diff(w)) > 1e-9).sum())],
            ]
        )
        slide = np.lib.stride_tricks.sliding_window_view(np.tile(w, 2), n)
        chunks = [
            equity_paths_stats(slide[n - 63 - (ch % (n - 126))], r, b)
            for ch in np.array_split(offsets, 60)
        ]
        null_i = np.concatenate(chunks, axis=0)
        all_base.append(base)
        all_shifts.append(null_i)
        if i == 49:
            w_cnt = int((offsets < n - 126).sum())
            world_summary = summarize_protection_block(base, null_i[:w_cnt], w_cnt)
            for suffix in ("", "_constant", "_held"):
                world_summary["end" + suffix] = 1e5 * math.exp(
                    world_summary["growth" + suffix]
                )

    mean_base = np.mean(all_base, axis=0)
    mean_null = np.mean(all_shifts, axis=0)
    pooled_summary = summarize_protection_block(mean_base, mean_null, common)

    # Diagnostic tail breakdown: common (0..1698) vs tail (1699..1829) & US vs regions
    obs_f = float(mean_base[0, 1])
    hits_all = np.flatnonzero(mean_null[:, 1] >= obs_f - 1e-12)
    hits_common = int(np.sum(hits_all < common))
    hits_tail = int(np.sum(hits_all >= common))
    us_obs = float(np.mean([b[0, 1] for b in all_base[:49]]))
    us_null = np.mean([s[:, 1] for s in all_shifts[:49]], axis=0)
    reg_obs = float(np.mean([b[0, 1] for b in all_base[49:]]))
    reg_null = np.mean([s[:common, 1] for s in all_shifts[49:]], axis=0)
    diag = {
        "hits_all_1830": int(len(hits_all)),
        "hits_common_1699": hits_common,
        "hits_tail_131": hits_tail,
        "p_us49_alone_1830": timing_pval(us_null, us_obs),
        "p_regions5_alone_1699": timing_pval(reg_null, reg_obs),
    }
    return name, pooled_summary, world_summary, diag


def compute_equity_positions(
    panel: dict[str, Any], z_mat: np.ndarray, usual: np.ndarray
) -> np.ndarray:
    q = np.full((len(panel["cal"]), 54), np.nan, dtype=np.float64)
    for j in range(1, 55):
        ok = np.isfinite(z_mat[j]) & np.isfinite(usual)
        q[panel["week"][ok], j - 1] = hysteresis_share(usual[ok] / sigmoid(z_mat[j, ok]))
    return pd.DataFrame(q).ffill().values


def compute_world_peaks(
    panel: dict[str, Any],
    forecasts: dict[str, np.ndarray],
    usual: np.ndarray,
    positions_map: dict[str, np.ndarray],
) -> list[dict[str, Any]]:
    events: list[dict[str, Any]] = []
    cal = panel["cal"]
    week = panel["week"]
    days = panel["days"]
    world_l = panel["L"][:, 50]
    for start_s, end_s in PEAK_WINDOWS:
        k = np.flatnonzero((cal >= start_s) & (cal <= end_s))
        hi = int(k[int(np.argmax(world_l[k]))])
        lo = hi + 1 + int(np.argmin(world_l[hi + 1 : int(k[-1]) + 1]))
        m10 = hi + int(
            np.flatnonzero((world_l[hi : lo + 1] - world_l[hi]) <= math.log(0.9))[0]
        )
        at = lambda t: int(np.searchsorted(week, t, side="right") - 1)
        row: dict[str, Any] = {
            "high": str(cal[hi].date()),
            "low": str(cal[lo].date()),
            "decision": str(days[at(hi)].date()),
            "depth": float(math.expm1(float(world_l[lo] - world_l[hi]))),
            "sessions_to_10": int(m10 - hi),
            "usual": float(usual[at(hi)]),
            "models": {},
        }
        for m in ALL_MODELS:
            prob = sigmoid(forecasts[m][50])
            ratio = prob / usual
            row["models"][m] = {
                "probability": float(prob[at(hi)]),
                "at_high": float(ratio[at(hi)]),
                "four_weeks_before": float(ratio[at(hi - 20)]),
                "at_minus10": float(ratio[at(m10)]),
                "share_high": float(positions_map[m][hi - 1, 49]),
                "share_mean": float(positions_map[m][hi - 1 : lo - 1, 49].mean()),
            }
        events.append(row)
    return events


def btc_overlay_replay(w: np.ndarray, r: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    change = np.abs(np.diff(w, axis=-1, prepend=0.0))
    g = np.log1p(w * r) - 0.001 * change
    levels = np.cumsum(g, axis=-1)
    peak = np.maximum.accumulate(np.maximum(levels, 0.0), axis=-1)
    return levels[..., -1], (levels - peak).min(axis=-1)


def compute_btc_overlay(
    panel: dict[str, Any], z_btc: np.ndarray, usual: np.ndarray
) -> dict[str, Any]:
    start = int(panel["days"].get_loc("2020-01-02"))
    r = np.expm1(np.diff(panel["lp"][start:]))
    n = len(r)
    q = hysteresis_share(usual[start - 1 : -2] / sigmoid(z_btc[start - 1 : -2]))
    assert len(q) == n and np.isfinite(q).all()
    w = np.stack([np.pad(q, (lag, 0))[:n] for lag in range(6)])
    g, f = btc_overlay_replay(w, r)
    cg, cf = btc_overlay_replay(
        np.broadcast_to(w.mean(axis=1, keepdims=True), w.shape), r
    )
    hg, hf = btc_overlay_replay(np.ones(n, dtype=np.float64), r)
    shifts = np.arange(30, n - 29)
    null_chunks: list[np.ndarray] = []
    idx_base = np.arange(n)[None, :]
    for sl in np.array_split(shifts, 50):
        rot = w[:, (idx_base - sl[:, None]) % n]
        a, b = btc_overlay_replay(rot, r)
        null_chunks.append(np.column_stack((a.mean(axis=0), b.mean(axis=0))))
    null_mat = np.concatenate(null_chunks, axis=0)
    delta = np.diff(w, axis=1, prepend=0.0)
    lags = [
        {
            "lag": i,
            "growth": float(g[i]),
            "end": float(1e5 * math.exp(float(g[i]))),
            "fall": float(math.expm1(float(f[i]))),
            "buy": int((delta[i] > 0.0).sum()),
            "sell": int((delta[i] < 0.0).sum()),
            "hold": int((delta[i] == 0.0).sum()),
            "share": float(w[i].mean()),
            "constant_end": float(1e5 * math.exp(float(cg[i]))),
        }
        for i in range(6)
    ]
    return {
        "lags": lags,
        "growth": float(g.mean()),
        "growth_constant": float(cg.mean()),
        "end": float(1e5 * np.exp(g).mean()),
        "fall": float(math.expm1(float(f.mean()))),
        "end_constant": float(1e5 * np.exp(cg).mean()),
        "fall_constant": float(math.expm1(float(cf.mean()))),
        "end_held": float(1e5 * math.exp(float(hg))),
        "fall_held": float(math.expm1(float(hf))),
        "shifts": int(len(shifts)),
        "p_fall": timing_pval(null_mat[:, 1], float(f.mean())),
        "p_growth": timing_pval(null_mat[:, 0], float(g.mean())),
    }


def verify_prefix_controls(
    forecast_dir: Path,
    cut_eq_panel: dict[str, Any],
    cut_cr_panel: dict[str, Any],
    published_controls: dict[str, Any],
) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for stage, panel, cuts, span in (
        ("test", cut_eq_panel, range(1990, 2022, 5), 5),
        ("crypto", cut_cr_panel, range(2020, 2022, 1), 1),
    ):
        _, audit = build_refit_audit(panel, cuts, span)
        z_cut = np.load(forecast_dir / f"cut-{stage}-pred.npz")
        z_full = np.load(forecast_dir / f"{stage}-pred.npz")
        n_days = len(panel["days"])
        assert np.array_equal(panel["days"].values, z_cut["days"])
        assert np.array_equal(panel["days"].values, z_full["days"][:n_days])
        assert list(panel["names"]) == [str(s) for s in z_cut["names"]]
        full_lookup = {str(s): i for i, s in enumerate(z_full["names"])}
        row_idx = [full_lookup[s] for s in panel["names"]]
        models_res: dict[str, Any] = {}
        for m in NEW_MODELS:
            x_cut = z_cut[m]
            y_full_all = z_full[m][:, :n_days]
            assert int(np.isfinite(y_full_all).sum()) == int(np.isfinite(x_cut).sum())
            y_full = y_full_all[row_idx]
            assert np.array_equal(np.isnan(x_cut), np.isnan(y_full))
            delta = np.abs(y_full - x_cut)
            models_res[m] = {
                "cases": int(np.isfinite(x_cut).sum()),
                "max_abs": float(np.nanmax(delta)),
                "outside_tolerance": int(np.sum(delta > 1e-13)),
            }
        rebuilt = {"models": models_res, "refits": audit}
        diff, notes = numeric_max_diff(rebuilt, published_controls["prefix"][stage], f"prefix.{stage}")
        out[stage] = {
            "max_abs_diff_vs_published": diff,
            "notes": notes,
            "models": models_res,
            "refits": audit,
        }
    return out


def verify_shuffled_controls(
    eq_panel: dict[str, Any],
    eq_forecasts: dict[str, np.ndarray],
    cr_panel: dict[str, Any],
    cr_forecasts: dict[str, np.ndarray],
    published_controls: dict[str, Any],
) -> dict[str, Any]:
    rebuilt: dict[str, Any] = {}
    eq_ix = np.arange(len(eq_panel["names"]))
    eq_valid = (
        np.isfinite(eq_panel["X"]).all(axis=2)
        & np.isfinite(eq_panel["Y"])
        & (eq_panel["days"].year >= 1990)
    )
    eq_mask = eq_valid & (eq_ix > 0)[:, None]
    y_eq = np.random.default_rng(15).permutation(eq_panel["Y"][eq_mask])
    rebuilt["equity"] = {
        "cases": int(len(y_eq)),
        "auc": {m: exact_auc(eq_forecasts[m][eq_mask], y_eq) for m in ALL_MODELS},
    }

    cr_ix = np.arange(len(cr_panel["names"]))
    cr_valid = (
        np.isfinite(cr_panel["X"]).all(axis=2)
        & np.isfinite(cr_panel["Y"])
        & (cr_panel["days"].year >= 2020)
    )
    for key, sel in (("six", cr_ix < 6), ("transfer", cr_ix >= 6)):
        mask = cr_valid & sel[:, None]
        y_shuf = np.random.default_rng(15).permutation(cr_panel["Y"][mask])
        rebuilt[key] = {
            "cases": int(len(y_shuf)),
            "auc": {m: exact_auc(cr_forecasts[m][mask], y_shuf) for m in ALL_MODELS},
        }
    diff, notes = numeric_max_diff(rebuilt, published_controls["shuffled"], "shuffled")
    return {
        "max_abs_diff_vs_published": diff,
        "notes": notes,
        "recomputed": rebuilt,
    }


def run_full_recalculation(
    round15_dir: Path, forecast_dir: Path, data_dir: Path, jobs: int
) -> dict[str, Any]:
    val15_pub = load_json(round15_dir / "val15.json")
    test15_pub = load_json(round15_dir / "test15.json")
    crypto15_pub = load_json(round15_dir / "crypto15.json")
    controls15_pub = load_json(round15_dir / "controls15.json")

    # 1. Validation (1960-1989 US equities)
    val_panel = load_equities_panel(data_dir, 1990)
    _, val_audit = build_refit_audit(val_panel, range(1960, 1990, 5), 5)
    val_out = load_archived_r12_controls(data_dir, val_panel, "val")
    z_val = np.load(forecast_dir / "val-pred.npz")
    assert np.array_equal(val_panel["days"].values, z_val["days"])
    assert val_panel["names"] == [str(s) for s in z_val["names"]]
    for m in NEW_MODELS:
        val_out[m] = z_val[m]
    val_mask = (
        (val_panel["days"].year >= 1960)
        & np.isfinite(val_panel["X"]).all(axis=2)
        & np.isfinite(val_panel["Y"])
    )
    val_mask[50:] = False
    val_rebuilt = score_panel(val_out, val_mask, val_panel, do_bootstrap=False)
    val_rebuilt["refits"] = val_audit
    val_rebuilt["candidate"] = min(
        NEW_MODELS, key=lambda k: val_rebuilt["models"][k]["bits"]
    )
    val_diff, val_notes = numeric_max_diff(val_rebuilt, val15_pub, "val15")

    # 2. Equities test (1990-2026, 54 series + World + 6 peaks + protection)
    test_panel = load_equities_panel(data_dir, 2027)
    test_usual, test_audit = build_refit_audit(test_panel, range(1990, 2030, 5), 5)
    test_out = load_archived_r12_controls(data_dir, test_panel, "test")
    z_test = np.load(forecast_dir / "test-pred.npz")
    assert np.array_equal(test_panel["days"].values, z_test["days"])
    assert test_panel["names"] == [str(s) for s in z_test["names"]]
    for m in NEW_MODELS:
        test_out[m] = z_test[m]

    test_mask = (
        (test_panel["days"].year >= 1990)
        & np.isfinite(test_panel["Y"])
        & np.isfinite(test_panel["X"]).all(axis=2)
    )
    test_mask[0] = False
    world_mask = test_mask & (np.arange(55) == 50)[:, None]

    eq_det = score_panel(test_out, test_mask, test_panel, do_bootstrap=True)
    world_det = score_panel(test_out, world_mask, test_panel, do_bootstrap=False)
    q_map = {m: compute_equity_positions(test_panel, test_out[m], test_usual) for m in ALL_MODELS}
    peaks = compute_world_peaks(test_panel, test_out, test_usual, q_map)

    first_1990_week = int(test_panel["week"][np.flatnonzero(test_panel["days"].year >= 1990)[0]])
    t_idx = np.arange(first_1990_week + 1, len(test_panel["cal"]) - 1)
    r_eq = np.expm1(test_panel["L"][t_idx + 1, 1:] - test_panel["L"][t_idx, 1:])
    bill_eq = np.expm1(test_panel["bill"][t_idx + 1])

    tasks = [(m, q_map[m][t_idx - 1], r_eq, bill_eq) for m in ALL_MODELS]
    prot_res: dict[str, Any] = {}
    world_prot_res: dict[str, Any] = {}
    shift_diag: dict[str, Any] = {}
    if jobs > 1:
        with mp.Pool(processes=min(jobs, len(tasks))) as pool:
            worker_out = pool.map(_equity_protection_worker, tasks)
    else:
        worker_out = [_equity_protection_worker(t) for t in tasks]
    for m, p_row, w_row, d_row in worker_out:
        prot_res[m] = p_row
        world_prot_res[m] = w_row
        shift_diag[m] = d_row

    test_rebuilt = {
        "candidate": val_rebuilt["candidate"],
        "refits": test_audit,
        "detection": eq_det,
        "world": world_det,
        "peaks": peaks,
        "protection": prot_res,
        "world_protection": world_prot_res,
        "days": [
            str(test_panel["cal"][t_idx[0]].date()),
            str(test_panel["cal"][t_idx[-1] + 1].date()),
        ],
    }
    test_diff_by_section: dict[str, float] = {}
    test_notes: list[str] = []
    for sec in (
        "candidate",
        "refits",
        "detection",
        "world",
        "peaks",
        "protection",
        "world_protection",
        "days",
    ):
        d, n = numeric_max_diff(test_rebuilt[sec], test15_pub[sec], f"test15.{sec}")
        test_diff_by_section[sec] = d
        test_notes.extend(n)

    # 3. Crypto (2020-2026: 6 majors, 477 transfer, 169 delisted, 6-lag BTC overlay)
    cr_panel = load_crypto_panel(data_dir, 2027)
    cr_usual, cr_audit = build_refit_audit(cr_panel, range(2020, 2027), 1)
    z_cr = np.load(forecast_dir / "crypto-pred.npz")
    assert np.array_equal(cr_panel["days"].values, z_cr["days"])
    assert cr_panel["names"] == [str(s) for s in z_cr["names"]]
    cr_out = {m: z_cr[m] for m in ALL_MODELS}

    cr_rebuilt: dict[str, Any] = {
        "candidate": val_rebuilt["candidate"],
        "refits": cr_audit,
        "overlay": {},
        "coins": {},
    }
    ix_cr = np.arange(len(cr_panel["names"]))
    valid_cr = (
        (cr_panel["days"].year >= 2020)
        & np.isfinite(cr_panel["Y"])
        & np.isfinite(cr_panel["X"]).all(axis=2)
    )
    for key, sel in [
        ("six", ix_cr < 6),
        ("transfer", ix_cr >= 6),
        ("delisted", (ix_cr >= 6) & cr_panel["delisted"]),
        *[(coin, ix_cr == idx) for idx, coin in enumerate(MAJORS)],
    ]:
        mask = valid_cr & sel[:, None]
        sc = score_panel(cr_out, mask, cr_panel, do_bootstrap=key in ("six", "transfer"))
        sc["series"] = int(mask.any(axis=1).sum())
        if key in MAJORS:
            cr_rebuilt["coins"][key] = sc
        else:
            cr_rebuilt[key] = sc
    for m in ALL_MODELS:
        cr_rebuilt["overlay"][m] = compute_btc_overlay(cr_panel, cr_out[m][0], cr_usual)

    crypto_diff_by_section: dict[str, float] = {}
    crypto_notes: list[str] = []
    for sec in ("candidate", "refits", "overlay", "coins", "six", "transfer", "delisted"):
        d, n = numeric_max_diff(cr_rebuilt[sec], crypto15_pub[sec], f"crypto15.{sec}")
        crypto_diff_by_section[sec] = d
        crypto_notes.extend(n)

    # 4. Causal prefix truncation & shuffled-target controls
    cut_eq_panel = load_equities_panel(data_dir, 2022)
    cut_cr_panel = load_crypto_panel(data_dir, 2022)
    prefix_res = verify_prefix_controls(
        forecast_dir, cut_eq_panel, cut_cr_panel, controls15_pub
    )
    shuffled_res = verify_shuffled_controls(
        test_panel, test_out, cr_panel, cr_out, controls15_pub
    )

    # 5. Forecast archive SHA-256 digests (relative names only)
    forecast_digests = {
        fname: sha256_file(forecast_dir / fname)
        for fname in (
            "val-pred.npz",
            "test-pred.npz",
            "crypto-pred.npz",
            "cut-test-pred.npz",
            "cut-crypto-pred.npz",
        )
        if (forecast_dir / fname).is_file()
    }

    # 6. Feature tensor exact cross-check against stored refit archives
    feature_tensor_checks: dict[str, Any] = {}
    for label, fname, panel in (
        ("val1985", "val1985.npz", val_panel),
        ("test2025", "test2025.npz", test_panel),
        ("crypto2026", "crypto2026.npz", cr_panel),
    ):
        fpath = forecast_dir / fname
        if fpath.is_file():
            zf = np.load(fpath)
            x_ref = zf["X"]
            nan_eq = bool(np.array_equal(np.isnan(x_ref), np.isnan(panel["X"])))
            max_abs = float(np.nanmax(np.abs(x_ref - panel["X"])))
            feature_tensor_checks[label] = {
                "shape": list(panel["X"].shape),
                "nan_mask_identical": nan_eq,
                "max_abs_diff": max_abs,
            }

    # 7. Diagnostic audits for counter-read documentation
    cand = val_rebuilt["candidate"]
    diagnostics: dict[str, Any] = {}

    # 7a. Float32 vs float64 expit sensitivity on archived Round 12 controls (World)
    f32_world_end_max_diff = 0.0
    f32_world_trade_diff = 0
    for m in CONTROLS:
        q_f64 = np.full((len(test_panel["cal"]), 54), np.nan, dtype=np.float64)
        for j in range(1, 55):
            ok = np.isfinite(test_out[m][j]) & np.isfinite(test_usual)
            q_f64[test_panel["week"][ok], j - 1] = hysteresis_share(
                test_usual[ok] / sigmoid_f64(test_out[m][j, ok])
            )
        q_f64 = pd.DataFrame(q_f64).ffill().values[t_idx - 1]
        n_w = int(np.isfinite(q_f64[:, 49]).sum())
        w_f64 = q_f64[-n_w:, 49]
        g_f64, _ = equity_paths_stats(w_f64, r_eq[-n_w:, 49], bill_eq[-n_w:])
        end_f64 = 1e5 * math.exp(float(g_f64))
        f32_world_end_max_diff = max(
            f32_world_end_max_diff, abs(end_f64 - world_prot_res[m]["end"])
        )
        trades_f64 = int((np.abs(np.diff(w_f64)) > 1e-9).sum())
        f32_world_trade_diff = max(
            f32_world_trade_diff, abs(trades_f64 - int(world_prot_res[m]["changes"]))
        )
    diagnostics["float32_control_expit_world_end_max_abs_diff_usd"] = f32_world_end_max_diff
    diagnostics["float32_control_expit_world_trade_count_max_diff"] = f32_world_trade_diff

    # 7b. Hysteresis 0.2-band lock-in audit (target == 1.0 while share trapped in (0.8, 1.0))
    ok_w = np.isfinite(test_out[cand][50]) & np.isfinite(test_usual)
    tgt_w = np.minimum(1.0, test_usual[ok_w] / sigmoid(test_out[cand][50, ok_w]))
    sh_w = hysteresis_share(test_usual[ok_w] / sigmoid(test_out[cand][50, ok_w]))
    trapped_w = (tgt_w >= 1.0 - 1e-12) & (sh_w > 0.8) & (sh_w < 1.0 - 1e-9)

    btc_start = int(cr_panel["days"].get_loc("2020-01-02"))
    btc_ratio = cr_usual[btc_start - 1 : -2] / sigmoid(cr_out[cand][0, btc_start - 1 : -2])
    tgt_b = np.minimum(1.0, btc_ratio)
    sh_b = hysteresis_share(btc_ratio)
    trapped_b = (tgt_b >= 1.0 - 1e-12) & (sh_b > 0.8) & (sh_b < 1.0 - 1e-9)
    diagnostics["hysteresis_band_lockin"] = {
        "world_decision_weeks": int(len(sh_w)),
        "world_target_one_weeks": int((tgt_w >= 1.0 - 1e-12).sum()),
        "world_trapped_weeks": int(trapped_w.sum()),
        "world_trapped_fraction": float(trapped_w.mean()),
        "btc_decision_days": int(len(sh_b)),
        "btc_target_one_days": int((tgt_b >= 1.0 - 1e-12).sum()),
        "btc_trapped_days": int(trapped_b.sum()),
        "btc_trapped_fraction": float(trapped_b.mean()),
    }

    # 7c. Exact unbinned vs 4000-bin paired calendar-year bootstrap sensitivity
    unbinned_sens: dict[str, Any] = {}
    for label, panel, out_map, mask, pub_block in (
        ("equities", test_panel, test_out, test_mask, test15_pub["detection"]["models"]),
        ("six_coins", cr_panel, cr_out, valid_cr & (ix_cr < 6)[:, None], crypto15_pub["six"]["models"]),
    ):
        y_b = panel["Y"][mask].astype(np.float64)
        yrs_b = panel["days"].year.values[np.nonzero(mask)[1]]
        u_yr, grp = np.unique(yrs_b, return_inverse=True)
        rng = np.random.default_rng(12)
        cnts = np.array(
            [
                np.bincount(rng.integers(len(u_yr), size=len(u_yr)), minlength=len(u_yr))
                for _ in range(2000)
            ],
            dtype=np.float64,
        )
        reps_u: dict[str, np.ndarray] = {}
        for m in ("SWING", cand):
            _, inv = np.unique(out_map[m][mask].astype(np.float64), return_inverse=True)
            n_uniq = int(inv.max()) + 1
            p_tab = np.zeros((len(u_yr), n_uniq), dtype=np.float64)
            n_tab = np.zeros((len(u_yr), n_uniq), dtype=np.float64)
            np.add.at(p_tab, (grp, inv), y_b)
            np.add.at(n_tab, (grp, inv), 1.0 - y_b)
            pos = cnts @ p_tab
            neg = cnts @ n_tab
            reps_u[m] = (pos * (np.cumsum(neg, axis=1) - 0.5 * neg)).sum(axis=1) / (
                pos.sum(axis=1) * neg.sum(axis=1)
            )
        p_u = float((1 + int(np.sum(reps_u[cand] <= reps_u["SWING"]))) / 2001)
        ci_u = np.quantile(reps_u[cand] - reps_u["SWING"], [0.025, 0.975]).tolist()
        pub_m = pub_block[cand]
        unbinned_sens[label] = {
            "binned_p_gain": pub_m["p_gain"],
            "unbinned_p_gain": p_u,
            "p_gain_abs_diff": abs(p_u - pub_m["p_gain"]),
            "binned_gain_ci": pub_m["gain_ci"],
            "unbinned_gain_ci": ci_u,
            "gain_ci_max_abs_diff": float(
                max(abs(a - b) for a, b in zip(ci_u, pub_m["gain_ci"], strict=True))
            ),
        }
    diagnostics["unbinned_bootstrap_sensitivity"] = unbinned_sens

    # 7d. Crypto training composition and control behavior audit
    cinfo_path = forecast_dir / "crypto-info.json"
    if cinfo_path.is_file():
        cinfo = load_json(cinfo_path)
        cr_days = cr_panel["days"]
        cr_x_fin = np.isfinite(cr_panel["X"][:6]).all(axis=2)
        cr_y_fin = np.isfinite(cr_panel["Y"][:6])
        per_year: dict[str, Any] = {}
        for yr in range(2020, 2027):
            tr_m = cr_x_fin & cr_y_fin & (cr_panel["known"][:6] < np.datetime64(f"{yr}-01-01"))
            ser_idx, day_idx = np.nonzero(tr_m)
            before = int((cr_days.year < yr).sum())
            stop = int(0.85 * before)
            yrs_tr = cr_days[day_idx].year.values
            r_2019 = int((yrs_tr == 2019).sum())
            r_2020s = int((yrs_tr >= 2020).sum())
            per_year[str(yr)] = {
                "total_rows": int(len(day_idx)),
                "coin_rows": {MAJORS[i]: int((ser_idx == i).sum()) for i in range(6)},
                "dense_train_rows": int((day_idx + 30 < stop).sum()),
                "dense_purge_rows": int(((day_idx + 30 >= stop) & (day_idx < stop)).sum()),
                "dense_stop_rows": int((day_idx >= stop).sum()),
                "dense_stopped_steps": cinfo[str(yr)]["DENSE"]["stopped"],
                "plastic_replaced_units": cinfo[str(yr)]["PLASTIC"]["replaced"],
                "evolution_2019_rows": r_2019,
                "evolution_2020s_rows": r_2020s,
                "evolution_2019_per_row_weight_ratio": (
                    float(r_2020s / r_2019) if (r_2019 > 0 and r_2020s > 0) else 1.0
                ),
            }
        diagnostics["crypto_refit_training_audit"] = per_year

    return {
        "forecast_archive_sha256": forecast_digests,
        "feature_tensor_checks": feature_tensor_checks,
        "validation": {
            "cases": val_rebuilt["cases"],
            "rate": val_rebuilt["rate"],
            "candidate": val_rebuilt["candidate"],
            "max_abs_diff": val_diff,
            "notes": val_notes,
        },
        "equities": {
            "cases": eq_det["cases"],
            "world_cases": world_det["cases"],
            "days": test_rebuilt["days"],
            "max_abs_diff_by_section": test_diff_by_section,
            "max_abs_diff": max(test_diff_by_section.values()),
            "notes": test_notes,
            "circular_shift_tail_diagnostics": shift_diag,
        },
        "crypto": {
            "six_cases": cr_rebuilt["six"]["cases"],
            "transfer_cases": cr_rebuilt["transfer"]["cases"],
            "transfer_series": cr_rebuilt["transfer"]["series"],
            "delisted_cases": cr_rebuilt["delisted"]["cases"],
            "delisted_series": cr_rebuilt["delisted"]["series"],
            "max_abs_diff_by_section": crypto_diff_by_section,
            "max_abs_diff": max(crypto_diff_by_section.values()),
            "notes": crypto_notes,
        },
        "controls": {
            "prefix": prefix_res,
            "prefix_passed": all(
                r["outside_tolerance"] == 0
                for stage in ("test", "crypto")
                for r in prefix_res[stage]["models"].values()
            ),
            "shuffled": shuffled_res,
        },
        "diagnostics": diagnostics,
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    default_r15 = Path(__file__).resolve().parent / ".." / ".." / "round-15-selfmod"
    parser = argparse.ArgumentParser(
        description="Standalone second-program recalculation for Round 15."
    )
    parser.add_argument(
        "--round15-dir",
        type=Path,
        default=default_r15,
        help="Path to published round-15-selfmod directory (default: ../../round-15-selfmod).",
    )
    parser.add_argument(
        "--forecast-dir",
        type=Path,
        default=None,
        help="Optional path to stored forecast .npz archives and *-info.json files.",
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=None,
        help="Optional path to raw cached data root (French CSVs, Round 12 pickles, Round 11 coins.json).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Optional JSON output path.",
    )
    parser.add_argument(
        "--jobs",
        type=int,
        default=4,
        help="Worker processes for equity circular-shift null recomputation (default: 4).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    round15_dir = args.round15_dir.resolve()
    if not (round15_dir / "HASHES.txt").is_file():
        raise FileNotFoundError("Missing HASHES.txt in --round15-dir")

    forecast_dir = args.forecast_dir.resolve() if args.forecast_dir is not None else None
    data_dir = args.data_dir.resolve() if args.data_dir is not None else None

    hashes_res = verify_hashes(round15_dir)
    summary_res = verify_summary_invariants(round15_dir)
    structures_res = verify_structures(round15_dir, forecast_dir=forecast_dir)

    raw_inputs_res: dict[str, Any] | None = None
    if data_dir is not None:
        raw_inputs_res = verify_raw_inputs(round15_dir, data_dir)

    full_recalc_res: dict[str, Any] | None = None
    mode = "offline"
    if forecast_dir is not None and data_dir is not None:
        mode = "full"
        full_recalc_res = run_full_recalculation(
            round15_dir, forecast_dir, data_dir, jobs=max(1, int(args.jobs))
        )

    # Aggregate overall pass/fail & global numerical max discrepancy
    tol = 1e-12
    checks_passed = (
        len(hashes_res["mismatches"]) == 0
        and hashes_res["plan_matches_sealed_constant"]
        and summary_res["candidate_agreement_all_artifacts"]
        and summary_res["gain_bits_max_abs_diff"] <= tol
        and len(summary_res["refit_temporal_leak_violations"]) == 0
        and summary_res["world_end_formula_max_abs_diff"] <= 1e-9
        and summary_res["peak_ratio_formula_max_abs_diff"] <= tol
        and summary_res["six_coin_cases_sum_matches"]
        and summary_res["six_coin_rate_max_abs_diff"] <= tol
        and all(
            v <= 1e-9 for v in summary_res["btc_overlay_invariants_max_abs_diff"].values()
        )
        and summary_res["btc_overlay_day_counts_exact_2547"]
        and summary_res["btc_overlay_shifts_exact_2488"]
        and summary_res["primary_family_max_abs_diff"] <= tol
        and summary_res["test15_txt_exact_match"]
        and structures_res["last_refit_summary_max_abs_diff"] <= tol
        and len(structures_res["invariant_violations"]) == 0
    )

    if raw_inputs_res is not None:
        checks_passed = checks_passed and len(raw_inputs_res["mismatches"]) == 0

    if structures_res["full_info_refits_max_abs_diff"] is not None:
        checks_passed = checks_passed and structures_res["full_info_refits_max_abs_diff"] <= tol

    if full_recalc_res is not None:
        checks_passed = (
            checks_passed
            and all(
                ft["nan_mask_identical"] and ft["max_abs_diff"] <= tol
                for ft in full_recalc_res["feature_tensor_checks"].values()
            )
            and full_recalc_res["validation"]["max_abs_diff"] <= tol
            and full_recalc_res["equities"]["max_abs_diff"] <= 1e-9
            and full_recalc_res["crypto"]["max_abs_diff"] <= 1e-9
            and full_recalc_res["controls"]["prefix_passed"]
            and full_recalc_res["controls"]["prefix"]["test"]["max_abs_diff_vs_published"] <= tol
            and full_recalc_res["controls"]["prefix"]["crypto"]["max_abs_diff_vs_published"] <= tol
            and full_recalc_res["controls"]["shuffled"]["max_abs_diff_vs_published"] <= tol
        )

    report: dict[str, Any] = {
        "schema": "powsec-round15-second-program-v1",
        "mode": mode,
        "all_checks_passed": bool(checks_passed),
        "hashes": hashes_res,
        "summary_invariants": summary_res,
        "structures": structures_res,
    }
    if raw_inputs_res is not None:
        report["raw_inputs"] = raw_inputs_res
    if full_recalc_res is not None:
        report["full_recalculation"] = full_recalc_res

    serialized = json.dumps(report, indent=1, allow_nan=False) + "\n"
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(serialized, encoding="utf-8")

    # Concise stdout status line (no local filesystem paths)
    print(
        f"recalc15 mode={mode} passed={checks_passed} "
        f"hashes={hashes_res['entries_verified']}/{hashes_res['entries_checked']} "
        f"primary_pass={summary_res['primary_family_pass_count']}/4 "
        f"test15_txt_exact={summary_res['test15_txt_exact_match']}"
    )
    if full_recalc_res is not None:
        print(
            "full_max_abs_diff: "
            f"val={full_recalc_res['validation']['max_abs_diff']:.3e} "
            f"eq={full_recalc_res['equities']['max_abs_diff']:.3e} "
            f"crypto={full_recalc_res['crypto']['max_abs_diff']:.3e} "
            f"prefix_test={full_recalc_res['controls']['prefix']['test']['max_abs_diff_vs_published']:.3e} "
            f"prefix_crypto={full_recalc_res['controls']['prefix']['crypto']['max_abs_diff_vs_published']:.3e} "
            f"shuffled={full_recalc_res['controls']['shuffled']['max_abs_diff_vs_published']:.3e}"
        )

    return 0 if checks_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
