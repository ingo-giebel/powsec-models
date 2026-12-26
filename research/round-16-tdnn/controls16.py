"""Mandatory scientific controls for Round 16 TDNN: shuffled outcomes, 2022 truncation causality, and Holm-Bonferroni audit."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import time
from typing import Any

import numpy as np

import data16
import tdnn16

HERE = Path(__file__).resolve().parent
HOLDOUT_YEARS = [2020, 2021, 2022, 2023, 2024, 2025, 2026]


def run_shuffled_control(
    btc_panel: dict[str, Any],
    locked_windows: dict[str, int],
    cfg: dict[str, Any],
) -> dict[str, Any]:
    """Refit all 5 TDNN architectures (2020-2026) on permuted pre-cutoff outcomes and score on real holdout."""
    shuf_preds, rows, _ = tdnn16.run_annual_walkforward_bitcoin(
        btc_panel=btc_panel,
        years=HOLDOUT_YEARS,
        arch_windows=locked_windows,
        cfg=cfg,
        shuffle_targets=True,
    )
    sc = tdnn16.score_predictions(shuf_preds, btc_panel, rows, cfg)

    summary: dict[str, Any] = {}
    all_pass = True
    for arch in [*tdnn16.TDNN_ARCHS, "DENSE_SUMMARY", "HAR_LINEAR"]:
        q1_m = sc["q1"]["H30"]["1p5_sigma"]["models"][arch]
        q2_sp = sc["q2"]["H30"]["peak_to_trough_log_span"]["models"][arch]
        q2_rv = sc["q2"]["H30"]["realized_volatility"]["models"][arch]
        q3_m = sc["q3"]["H30"]["models"][arch]

        # On shuffled outcomes, no model should achieve significant positive skill over base rate / HAR
        passed_arch = bool(
            q1_m["bits_vs_baserate"] <= 0.02
            and q2_sp["qlike_red_vs_baserate_pct"] <= 3.0
            and abs(q3_m["auc_up_vs_down_given_swing"] - 0.5) <= 0.07
        )
        all_pass = all_pass and passed_arch
        summary[arch] = {
            "q1_H30_auc": q1_m["auc"],
            "q1_H30_bits_vs_baserate": q1_m["bits_vs_baserate"],
            "q2_H30_span_qlike_red_vs_baserate_pct": q2_sp["qlike_red_vs_baserate_pct"],
            "q2_H30_rvol_qlike_red_vs_baserate_pct": q2_rv["qlike_red_vs_baserate_pct"],
            "q3_H30_cond_dir_auc": q3_m["auc_up_vs_down_given_swing"],
            "q3_H30_bits_vs_baserate": q3_m["bits_3class_vs_baserate"],
            "passed": passed_arch,
        }

    return {
        "control": "shuffled_outcome_training_check",
        "cases": int(len(rows)),
        "passed": bool(all_pass),
        "models": summary,
    }


def run_truncation_2022_control(
    raw_btc: dict[str, Any],
    locked_windows: dict[str, int],
    cfg: dict[str, Any],
) -> dict[str, Any]:
    """Corrupt all raw inputs strictly after 2022-12-31 and verify 0.0 pre-2023 feature, weight, and forecast difference."""
    cutoff = "2022-12-31"
    clean_panel = data16.build_bitcoin_panel(raw_btc)
    corrupt_raw = data16.corrupt_raw_bitcoin_after(raw_btc, cutoff_day=cutoff, seed=20261226)
    corrupt_panel = data16.build_bitcoin_panel(corrupt_raw)

    pre_mask = clean_panel["days"] <= cutoff
    post_mask = clean_panel["days"] > cutoff

    feat_diffs_pre = {}
    feat_diffs_post = {}
    for arr_key in ("seq", "summary", "har", "anchor_span", "anchor_rvar"):
        a_pre = np.nan_to_num(clean_panel[arr_key][pre_mask], nan=-999.0)
        b_pre = np.nan_to_num(corrupt_panel[arr_key][pre_mask], nan=-999.0)
        feat_diffs_pre[arr_key] = float(np.max(np.abs(a_pre - b_pre)))

        a_post = np.nan_to_num(clean_panel[arr_key][post_mask], nan=0.0)
        b_post = np.nan_to_num(corrupt_panel[arr_key][post_mask], nan=0.0)
        feat_diffs_post[arr_key] = float(np.max(np.abs(a_post - b_post)))

    # Refit all 5 TDNN architectures + DENSE_SUMMARY + HAR_LINEAR for 2020, 2021, 2022 on both datasets
    check_years = [2020, 2021, 2022]
    preds_clean, rows_clean, meta_clean = tdnn16.run_annual_walkforward_bitcoin(
        btc_panel=clean_panel,
        years=check_years,
        arch_windows=locked_windows,
        cfg=cfg,
        keep_models=True,
    )
    preds_corr, rows_corr, meta_corr = tdnn16.run_annual_walkforward_bitcoin(
        btc_panel=corrupt_panel,
        years=check_years,
        arch_windows=locked_windows,
        cfg=cfg,
        keep_models=True,
    )

    rows_equal = bool(np.array_equal(rows_clean, rows_corr))
    weight_max_diffs: dict[str, float] = {}
    forecast_max_diffs: dict[str, float] = {}

    for arch in [*tdnn16.TDNN_ARCHS, "DENSE_SUMMARY"]:
        w_diff = 0.0
        for yr in check_years:
            sd_a = meta_clean["saved_models"][(arch, yr)].state_dict()
            sd_b = meta_corr["saved_models"][(arch, yr)].state_dict()
            for k in sd_a:
                diff_k = float(np.max(np.abs(sd_a[k].numpy() - sd_b[k].numpy())))
                w_diff = max(w_diff, diff_k)
        weight_max_diffs[arch] = w_diff

    for m_name in [*tdnn16.TDNN_ARCHS, "DENSE_SUMMARY", "HAR_LINEAR", "TRAILING_BASERATE", "EMPIRICAL_PERSISTENCE"]:
        f_diff = 0.0
        for k in preds_clean[m_name]:
            # Note: rows in December 2022 remain forecastable on 2022-12-31 using inputs <= 2022-12-31!
            f_diff = max(f_diff, float(np.max(np.abs(preds_clean[m_name][k] - preds_corr[m_name][k]))))
        forecast_max_diffs[m_name] = f_diff

    max_pre_feat = max(feat_diffs_pre.values())
    min_post_feat = min(feat_diffs_post.values())
    max_wt = max(weight_max_diffs.values())
    max_fc = max(forecast_max_diffs.values())

    passed = bool(
        rows_equal
        and max_pre_feat == 0.0
        and min_post_feat > 0.1
        and max_wt == 0.0
        and max_fc == 0.0
    )

    return {
        "control": "strict_2022_12_31_future_corruption_no_lookahead",
        "cutoff_day": cutoff,
        "tested_refit_years": check_years,
        "scored_rows_2020_2022": int(len(rows_clean)),
        "rows_identical": rows_equal,
        "feature_max_abs_diff_on_or_before_2022_12_31": feat_diffs_pre,
        "negative_control_feature_max_abs_diff_after_2022_12_31": feat_diffs_post,
        "weight_max_abs_diff_2020_2022": weight_max_diffs,
        "forecast_max_abs_diff_2020_2022": forecast_max_diffs,
        "passed": passed,
    }


def run_controls(
    data_dir: str | Path | None = None,
    val_path: Path | None = None,
    test_path: Path | None = None,
    transfer_path: Path | None = None,
    out_path: Path | None = None,
) -> dict[str, Any]:
    t0 = time.time()
    vfile = val_path or (HERE / "val16.json")
    if not vfile.exists():
        raise FileNotFoundError(f"Validation lock file required: {vfile}")
    val_data = json.loads(vfile.read_text(encoding="utf-8"))
    locked_windows = {k: int(v) for k, v in val_data["locked_windows_per_architecture"].items()}

    cfg = dict(tdnn16.DEFAULT_CONFIG)
    raw_btc = data16.load_raw_bitcoin(data_dir)
    btc_panel = data16.build_bitcoin_panel(raw_btc)

    shuffled_res = run_shuffled_control(btc_panel, locked_windows, cfg)
    trunc_res = run_truncation_2022_control(raw_btc, locked_windows, cfg)

    # Multiplicity audit from test16.json (and transfer16.json)
    te_file = test_path or (HERE / "test16.json")
    holm_audit: dict[str, Any] = {}
    if te_file.exists():
        te_data = json.loads(te_file.read_text(encoding="utf-8"))
        ht = te_data["hypothesis_tests"]
        raw_ps = [r["raw_p"] for r in ht["primary_tests"]]
        recomputed_holm = tdnn16.holm_bonferroni(raw_ps)
        stored_holm = [r["holm_p"] for r in ht["primary_tests"]]
        max_holm_diff = float(np.max(np.abs(np.array(recomputed_holm) - np.array(stored_holm))))
        holm_audit = {
            "control": "holm_bonferroni_multiplicity_verification",
            "primary_family_size": ht["primary_family_size"],
            "primary_passed_count": ht["primary_passed_count"],
            "max_recomputation_diff": max_holm_diff,
            "passed": bool(max_holm_diff < 1e-12),
            "primary_tests": ht["primary_tests"],
            "full_grid_significant_counts": {
                k: sum(1 for r in rows_g if r["significant_0p05"])
                for k, rows_g in ht["full_architecture_horizon_grids"].items()
            },
        }

    payload = {
        "stage": "mandatory_controls_round_16",
        "elapsed_seconds": round(time.time() - t0, 2),
        "all_controls_passed": bool(
            shuffled_res["passed"]
            and trunc_res["passed"]
            and holm_audit.get("passed", True)
        ),
        "shuffled_outcome_check": shuffled_res,
        "truncation_2022_no_lookahead_check": trunc_res,
        "holm_bonferroni_audit": holm_audit,
    }

    dest = out_path or (HERE / "controls16.json")
    dest.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-dir", default=None, help="External dataset root (or POWSEC_DATA_DIR)")
    ap.add_argument("--val", type=Path, default=HERE / "val16.json", help="Validation JSON path")
    ap.add_argument("--test", type=Path, default=HERE / "test16.json", help="Test JSON path")
    ap.add_argument("--transfer", type=Path, default=HERE / "transfer16.json", help="Transfer JSON path")
    ap.add_argument("--out", type=Path, default=HERE / "controls16.json", help="Output JSON path")
    args = ap.parse_args()
    res = run_controls(
        data_dir=args.data_dir,
        val_path=args.val,
        test_path=args.test,
        transfer_path=args.transfer,
        out_path=args.out,
    )
    print(
        f"Controls complete in {res['elapsed_seconds']:.1f}s | all_passed={res['all_controls_passed']} "
        f"(shuffled={res['shuffled_outcome_check']['passed']}, "
        f"trunc2022={res['truncation_2022_no_lookahead_check']['passed']}, "
        f"holm={res['holm_bonferroni_audit'].get('passed')})"
    )
