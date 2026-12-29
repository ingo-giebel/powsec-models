#!/usr/bin/env python3
"""Deterministic builder and verifier for the supplementary model-outcomes package.

Reads committed JSON and CSV empirical artifacts across the PoW Security Models
repository and generates:
  - supplementary/model-outcomes-overview.xlsx (9 formatted sheets, deterministic bytes)
  - supplementary/executive-summary.csv
  - supplementary/all-models-master.csv
  - supplementary/failure-taxonomy.csv
  - supplementary/supplementary-manifest.json

Usage:
  python3 supplementary/build_supplementary.py           # build all artifacts
  python3 supplementary/build_supplementary.py --verify  # verify committed files byte-for-byte
"""

from __future__ import annotations

import argparse
import ast
import bisect
import csv
import hashlib
import importlib
import importlib.util
import io
import json
import math
import os
import re
import statistics
import sys
import zipfile
from collections import Counter
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from xml.etree import ElementTree

# Force standard-library XML serialization in openpyxl (D-06 Option A / F-24) so generated
# .xlsx bytes and SHA-256 digests are 100% identical with or without optional lxml/defusedxml.
os.environ["OPENPYXL_LXML"] = "False"
os.environ["OPENPYXL_DEFUSEDXML"] = "False"

if "openpyxl" in sys.modules and getattr(sys.modules["openpyxl"], "LXML", False):
    for _mod_name in [
        m for m in list(sys.modules) if m == "openpyxl" or m.startswith("openpyxl.")
    ]:
        del sys.modules[_mod_name]

import openpyxl
import openpyxl.xml
import openpyxl.xml.functions as _openpyxl_xml_functions
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter


def assert_stdlib_openpyxl_serializer() -> None:
    """Verify openpyxl is bound to xml.etree.ElementTree rather than lxml."""
    if openpyxl.LXML or openpyxl.xml.LXML:
        raise RuntimeError("openpyxl LXML flag remained True despite stdlib XML lock")
    if _openpyxl_xml_functions.Element is not ElementTree.Element:
        raise RuntimeError(
            f"openpyxl Element bound to {_openpyxl_xml_functions.Element!r}, expected ElementTree.Element"
        )


SUPP_DIR = Path(__file__).resolve().parent
REPO_ROOT = SUPP_DIR.parent

FIXED_ISO_TIMESTAMP = "2026-12-25T00:00:00Z"
FIXED_ZIP_DATETIME = (2026, 12, 25, 0, 0, 0)
CUTOFF_DATE = "2026-02-17"
TARGET_EPOCH_SECONDS = 14 * 86400

# Standardized failure taxonomy codes (FT-01 through FT-09) plus NONE for non-failed rows.
FT_CASCADE = "STRUCTURAL_ONE_SIDED_CASCADE_FEEDBACK"
FT_MARTINGALE = "MARTINGALE_PRICE_AND_DIRECTION_NOISE"
FT_HOLM = "MULTIPLE_TESTING_AND_HOLM_ATTRITION"
FT_DILUTION = "OVERPARAMETERIZED_NEURAL_AND_MACRO_DILUTION"
FT_LOOKAHEAD = "LOOKAHEAD_AND_CALENDAR_CYCLE_LEAKAGE"
FT_NONTRANSFER = "REGIME_CONCENTRATION_AND_CROSS_MARKET_NONTRANSFER"
FT_SURVIVOR = "SURVIVORSHIP_AND_DELISTING_SELECTION_BIAS"
FT_LATE_PEAK = "REACTIVE_LATE_CRASH_DETECTION_AT_MARKET_PEAKS"
FT_FRICTION = "ECONOMIC_FRICTION_AND_EXECUTION_DELAY_EROSION"
FT_NONE = "NONE"

# Strategy Test 1..3 metadata mirrors research/strategies.py for human-readable descriptions.
T1_MODELS = {
    "PRIMARY": ("Ensemble (9 models)", "Prices + volatility + halving cycle"),
    "mean": ("Expanding mean", "Historical return mean"),
    "trend": ("Moving-average trend", "Spot price vs. 200-day moving average"),
    "momentum": ("Multi-horizon momentum", "1-month, 3-month, and 12-month returns"),
    "power law": ("Log-time power law", "Deviation from long-term power-law trend"),
    "cycle": ("Halving clock", "Phase since prior Bitcoin halving"),
    "published risk": ("HAR risk regression", "Published swing and 10%-fall forecasts"),
    "ridge": ("Ridge regression", "All price, risk, and halving inputs"),
    "forest": ("Random forest", "All price, risk, and halving inputs"),
    "boosting": ("Gradient-boosted trees", "All price, risk, and halving inputs"),
    "network": ("Feedforward neural net", "All price, risk, and halving inputs"),
    "adaptive": ("Annual re-selection", "Best grid setting re-chosen each January"),
    "average": ("Equal-weight ensemble", "Nine-model average"),
}
T1_HALVING = {
    "PRIMARY",
    "cycle",
    "ridge",
    "forest",
    "boosting",
    "network",
    "adaptive",
    "average",
}

# Named statistics of sheet 05; each strategy row fills only the ones its source reports.
STRATEGY_STAT_COLUMNS = (
    "cagr",
    "annual_volatility",
    "daily_hit_rate",
    "fraction_beaten",
    "mean_risky_share",
)

COIN_LABELS = {
    "btc": "Bitcoin (BTC)",
    "eth": "Ether (ETH)",
    "ltc": "Litecoin (LTC)",
    "xrp": "XRP",
    "bch": "Bitcoin Cash (BCH)",
    "xlm": "Stellar (XLM)",
}


# Result files read through load_json and load_csv; the dollar check reads them again.
_LOADED_RESULTS: set[str] = set()


def load_json(rel_path: str) -> Any:
    _LOADED_RESULTS.add(rel_path)
    return json.loads((REPO_ROOT / rel_path).read_text(encoding="utf-8"))


def load_csv(rel_path: str) -> list[dict[str, str]]:
    _LOADED_RESULTS.add(rel_path)
    with (REPO_ROOT / rel_path).open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def clean_num(val: Any, digits: int = 8) -> float | int | None:
    if val is None or isinstance(val, bool):
        return None
    if isinstance(val, int):
        return val
    try:
        fval = float(val)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(fval):
        return None
    return round(fval, digits)


def clean_p(val: Any) -> float | None:
    """Normalize p-values as full-precision IEEE-754 floats so Holm bounds hold within 1e-12."""
    if val is None or isinstance(val, bool):
        return None
    try:
        fval = float(val)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(fval):
        return None
    return fval


def fmt_compact(val: Any, digits: int = 4) -> str:
    if val is None:
        return ""
    if isinstance(val, list):
        return "[" + ", ".join(fmt_compact(x, digits) for x in val) + "]"
    if isinstance(val, dict):
        return "; ".join(f"{k}={fmt_compact(v, digits)}" for k, v in val.items())
    if isinstance(val, float):
        if not math.isfinite(val):
            return ""
        if abs(val) >= 1000:
            return f"{val:,.2f}"
        return f"{val:.{digits}g}"
    return str(val)


def num_text(val: Any) -> str:
    """Compact number for a diagnosis; a missing value is named, not left blank."""
    return "n/a" if val is None else fmt_compact(val)


def money(val: float | None) -> str:
    """Dollar text for a diagnosis; a missing value is named, not shown as zero."""
    return (
        "n/a" if val is None else f"${val:,.2f}" if abs(val) < 1000 else f"${val:,.0f}"
    )


def mean_of(values: list[float] | None) -> float | None:
    if not values:
        return None
    clean = [float(v) for v in values if v is not None and math.isfinite(float(v))]
    return (sum(clean) / len(clean)) if clean else None


def load_strategy_names() -> Any:
    """Load research/strategies.py, which names every model of the first three strategy tests."""
    spec = importlib.util.spec_from_file_location(
        "research_strategies", REPO_ROOT / "research/strategies.py"
    )
    if spec is None or spec.loader is None:
        raise ImportError("research/strategies.py cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = keep
    return module


STRATEGY_NAMES = load_strategy_names()


def strategy_family(description: str) -> str:
    """Model family from the description in research/strategies.py."""
    low = description.lower()
    for words, family in (
        (("random forest",), "Random Forest"),
        (("boosted trees",), "Boosted Trees"),
        (("linear regression, decided", "economic data: linear"), "Linear Regression"),
        (("one alarm is enough", "majority"), "Voting Rule"),
        (("weighted vote",), "Weighted Vote of Models"),
        (
            ("rhythm of bitcoin and", "average of", "economic data: average"),
            "Average or Combination of Models",
        ),
        (("bitcoin network data",), "Rule on One Group of Inputs"),
        (("size corrected",), "Average, Size Corrected by Its Record"),
        (("same sign", "with the sign"), "Average of Inputs by Sign"),
        (("directly on money",), "Rule Trained Directly on Money"),
        (("network", "trained"), "Neural Network"),
        (("learned rhythm",), "Learned Rhythm"),
        (("200-day average",), "Moving-Average Rule"),
    ):
        if any(w in low for w in words):
            return family
    return "Rule on One Group of Inputs"


SIM_STAT_COLUMNS = (
    "terminal_price_q05_usd",
    "terminal_price_q50_usd",
    "terminal_price_q95_usd",
    "price_pinball_loss_usd",
    "pinball_loss_q05",
    "pinball_loss_q50",
    "pinball_loss_q95",
    "coverage_90",
    "spearman_rank",
    "mean_signed_difference",
    "max_abs_difference",
    "weighted_rmse",
    "mse_standard_error",
    "shapley_standard_error",
    "leave_one_out_effect",
    "add_one_effect",
    "joint_removal_effect",
    "top_coalition_interaction",
    "all_engines_disabled_mean",
    "all_engines_enabled_mean",
    "total_coupling_effect",
    "days_mining_power_zero",
)


def sim_stats(**values: Any) -> dict[str, float | int | None]:
    """Fill the named statistics of sheet 03; statistics a row does not report stay empty."""
    unknown = set(values) - set(SIM_STAT_COLUMNS)
    if unknown:
        raise ValueError(f"Unknown simulation statistic(s): {sorted(unknown)}")
    return {c: clean_num(values.get(c)) for c in SIM_STAT_COLUMNS}


def coverage_90(scores: dict[str, Any]) -> float:
    """Share of outcomes inside the central 90% band, from the two exceedance rates."""
    return float(scores["exceedance_q05"]) - float(scores["exceedance_q95"])


PAPER_ANCHORS = frozenset(
    re.findall(
        r"\{#(sec-[a-z0-9-]+)",
        (REPO_ROOT / "paper/paper.qmd").read_text(encoding="utf-8"),
    )
)


def paper_ref(*anchors: str) -> str:
    """Cite paper sections by anchor and reject anchors that the paper does not define."""
    missing = [a for a in anchors if a not in PAPER_ANCHORS]
    if missing:
        raise KeyError(f"paper/paper.qmd defines no anchor {missing}")
    return "paper.qmd " + ", ".join(f"#{a}" for a in anchors)


def holm_adjust(p_values: dict[str, float]) -> dict[str, float]:
    """Holm's step-down correction over one family of tests."""
    ranked = sorted(p_values.items(), key=lambda kv: kv[1])
    adjusted: dict[str, float] = {}
    running = 0.0
    for idx, (key, p_val) in enumerate(ranked):
        running = max(running, min(1.0, (len(ranked) - idx) * p_val))
        adjusted[key] = running
    return adjusted


def rmse_against(
    values: list[float],
    base: float | list[float] = 0.0,
    weights: list[float] | None = None,
) -> float:
    if isinstance(base, list):
        sq = [(v - b) ** 2 for v, b in zip(values, base, strict=True)]
    else:
        sq = [(v - base) ** 2 for v in values]
    if weights is not None:
        w_sum = sum(weights)
        return math.sqrt(sum(s * w for s, w in zip(sq, weights, strict=True)) / w_sum)
    return math.sqrt(sum(sq) / len(sq))


# ---------------------------------------------------------------------------
# 1. Coupled PoW Simulation Backtest (Sheet 03 + Master rows)
# ---------------------------------------------------------------------------


def compute_table3_simple_benchmarks(scorecard: dict[str, Any]) -> list[dict[str, Any]]:
    """Reproduce exact simple-rule RMSE benchmarks from committed data snapshots."""
    rows = scorecard["rows"]
    daily_summary = load_csv("paper/figures/inputs/hindcast-daily-summary.csv")
    chain_data = load_json("data/btc-consensus-epochs-2023-2026.json")
    chain = chain_data["daily_chain_stats"]
    epochs = chain_data["epochs"]
    prices = load_json("data/btc-spot-and-ai-index-daily-2023-2026-r2.json")[
        "daily_observations"
    ]
    funds = load_json("data/etf-and-cme-flows-2024-2026.json")["daily_flows"]
    equities = load_json("data/public-miners-filings-2023-2026-r2.json")[
        "daily_equity_returns"
    ]
    mnav_records = load_json("data/corporate-treasuries-mnav-2023-2026.json")[
        "daily_mnav"
    ]

    cut_chain = next(r for r in chain if r["date_utc"] == CUTOFF_DATE)
    start_spot = float(
        next(r["btc_close_usd"] for r in prices if r["date_utc"] == CUTOFF_DATE)
    )

    spot_series = [float(r["realized_spot_btc_usd"]) for r in daily_summary]
    hr_series = [float(r["realized_hashrate_ehs"]) for r in daily_summary]
    diff_series = [float(r["realized_difficulty"]) for r in daily_summary]

    r3 = rows["row3_epoch_duration"]
    completed_epochs = [
        float(e["realized_duration_seconds"])
        for e in epochs
        if r3["first_post_cutoff_epoch_index"]
        <= e["epoch_index"]
        <= r3["last_completed_epoch_index"]
    ][: r3["v2_epoch_duration_seconds"]["evaluated_pairs"]]

    after_chain = [d for d in chain if d["date_utc"] > CUTOFF_DATE]
    feerate_after = [float(d["median_feerate_sat_per_vb"]) for d in after_chain]
    insc_after = [float(d["inscription_fee_share"]) for d in after_chain]

    def sessions_after_and_cut(
        records: list[dict[str, Any]], field: str
    ) -> tuple[list[float], float]:
        valid = [d for d in records if d[field] is not None]
        after_vals = [float(d[field]) for d in valid if d["date_utc"] > CUTOFF_DATE]
        cut_val = float(next(d[field] for d in valid if d["date_utc"] == CUTOFF_DATE))
        return after_vals, cut_val

    etf_flows, _ = sessions_after_and_cut(funds, "etf_net_flow_btc")
    pos_outflows = [max(-x, 0.0) for x in etf_flows]
    signed_outflows = [-x for x in etf_flows]
    cme_after, cme_cut = sessions_after_and_cut(funds, "cme_annualized_basis_pct")
    mnav_after, mnav_cut = sessions_after_and_cut(mnav_records, "gross_mnav_multiple")

    def ticker_group_mean(tickers: list[str]) -> list[float]:
        per_ticker = [
            sessions_after_and_cut(
                [d for d in equities if d["ticker"] == t], "equity_log_return"
            )[0]
            for t in tickers
        ]
        n_obs = len(per_ticker[0])
        return [
            sum(per_ticker[k][i] for k in range(len(tickers))) / len(tickers)
            for i in range(n_obs)
        ]

    ai_mean = ticker_group_mean(["CIFR", "CORZ", "HUT", "IREN", "WULF"])
    pure_mean = ticker_group_mean(["BITF", "CLSK", "MARA", "RIOT"])
    equity_spread = [a - b for a, b in zip(ai_mean, pure_mean, strict=True)]

    specs = [
        (
            "row1_spot_btc",
            "v2_spot_btc_close_usd",
            "Spot BTC close (USD/BTC)",
            f"Persistence: cutoff value (${start_spot:,.2f})",
            spot_series,
            start_spot,
            None,
            True,
        ),
        (
            "row2_hashrate_and_difficulty",
            "v2_daily_active_hashrate_ehs",
            "Daily active hashrate (EH/s)",
            f"Persistence: cutoff value ({cut_chain['estimated_active_hashrate_ehs']:.2f} EH/s)",
            hr_series,
            float(cut_chain["estimated_active_hashrate_ehs"]),
            None,
            True,
        ),
        (
            "row2_hashrate_and_difficulty",
            "v2_daily_difficulty_close",
            "Daily difficulty close",
            "Persistence: cutoff difficulty",
            diff_series,
            float(cut_chain["difficulty_close"]),
            None,
            True,
        ),
        (
            "row3_epoch_duration",
            "v2_epoch_duration_seconds",
            "Realized 2016-block epoch duration (s)",
            f"Protocol target ({TARGET_EPOCH_SECONDS:,} s)",
            completed_epochs,
            float(TARGET_EPOCH_SECONDS),
            None,
            True,
        ),
        (
            "row4_fee_and_feerate",
            "v2_clearing_fee_sat_per_vb",
            "Daily clearing feerate (sat/vB)",
            f"Persistence: cutoff median ({cut_chain['median_feerate_sat_per_vb']:.4f} sat/vB)",
            feerate_after,
            float(cut_chain["median_feerate_sat_per_vb"]),
            None,
            True,
        ),
        (
            "row4_fee_and_feerate",
            "v2_inscription_fee_share",
            "Inscription fee share of block fees",
            f"Persistence: cutoff share ({cut_chain['inscription_fee_share']:.4f})",
            insc_after,
            float(cut_chain["inscription_fee_share"]),
            None,
            True,
        ),
        (
            "row5_ai_equity_spread",
            "v2_equity_spread_log_return",
            "AI-pivot minus pure-play miner equity log-return spread",
            "Zero daily spread",
            equity_spread,
            0.0,
            None,
            True,
        ),
        (
            "row6_spot_etf_redemption",
            "v2_positive_part_redemption_btc",
            "US Spot BTC ETF positive-part redemption (BTC/day)",
            "Zero daily outflow",
            pos_outflows,
            0.0,
            None,
            True,
        ),
        (
            "row6_spot_etf_redemption",
            "v2_signed_net_outflow_btc",
            "US Spot BTC ETF signed net outflow (BTC/day)",
            "Zero daily net flow",
            signed_outflows,
            0.0,
            None,
            True,
        ),
        (
            "row7_cme_basis_and_unwind",
            "v2_cme_annualized_basis_pct",
            "CME annualized futures-spot basis (pct/yr)",
            f"Persistence: cutoff basis ({cme_cut:.3f}%/yr)",
            cme_after,
            cme_cut,
            None,
            True,
        ),
        (
            "row8_corporate_treasury",
            "daily_gross_mnav",
            "Corporate treasury MSTR gross mNAV multiple",
            f"Persistence: cutoff mNAV ({mnav_cut:.4f}x)",
            mnav_after,
            mnav_cut,
            None,
            True,
        ),
    ]

    out: list[dict[str, Any]] = []
    for (
        row_key,
        field_key,
        label,
        bench_name,
        obs_vals,
        base_val,
        weights,
        is_primary,
    ) in specs:
        block = (
            rows[row_key]["daily_gross_mnav"][0]["gross_mnav"]
            if field_key == "daily_gross_mnav"
            else rows[row_key][field_key]
        )
        scores = block["scores"]
        model_rmse = float(scores["rmse"])
        bench_rmse = rmse_against(obs_vals, base_val, weights)
        ratio = model_rmse / bench_rmse
        out.append(
            {
                "row_key": row_key,
                "field_key": field_key,
                "target_estimand": label,
                "evaluation_regime": "Calendar hindcast (2026-02-18 to 2026-12-06)",
                "sample_size_n": int(scores["count"]),
                "benchmark_comparator": bench_name,
                "primary_metric_name": "RMSE",
                "model_metric_value": model_rmse,
                "benchmark_metric_value": bench_rmse,
                "error_ratio_or_delta": ratio,
                "pinball_q50": float(scores["mean_pinball_q50"]),
                "pinball_q05": float(scores["mean_pinball_q05"]),
                "pinball_q95": float(scores["mean_pinball_q95"]),
                "coverage_90": coverage_90(scores),
                "spearman_rank": None,
                "is_primary": is_primary,
            }
        )

    # Row 9 binned difficulty curve vs. simple rules (4 variants)
    curve = rows["row9_binned_difficulty_curve"]["v2_hindcast_vs_realized"]
    bins = curve["matched_bins"]
    ref_means = [float(b["reference_mean"]) for b in bins]
    ref_counts = [float(b["reference_count"]) for b in bins]
    pre_cut_diffs = [
        float(d["difficulty_close"]) for d in chain if d["date_utc"] <= CUTOFF_DATE
    ][-365:]
    trailing_ratio = (sum(pre_cut_diffs) / len(pre_cut_diffs)) / float(
        cut_chain["difficulty_close"]
    )

    for base_label, const_val in [
        ("Persistence: cutoff difficulty ratio (1.0)", 1.0),
        (f"Prior-year trailing mean ratio ({trailing_ratio:.4f})", trailing_ratio),
    ]:
        for weight_label, metric_key, w_vec in [
            ("equal $5k price bins", "equal_bin_rmse", None),
            ("day-weighted $5k price bins", "reference_weighted_rmse", ref_counts),
        ]:
            m_rmse = float(curve[metric_key])
            b_rmse = rmse_against(ref_means, const_val, w_vec)
            out.append(
                {
                    "row_key": "row9_binned_difficulty_curve",
                    "field_key": f"v2_hindcast_vs_realized.{metric_key}",
                    "target_estimand": f"DAA difficulty ratio vs. BTC price ({weight_label})",
                    "evaluation_regime": "Binned stress curve ($5k price bins)",
                    "sample_size_n": int(curve["matched_bin_count"]),
                    "benchmark_comparator": base_label,
                    "primary_metric_name": metric_key,
                    "model_metric_value": m_rmse,
                    "benchmark_metric_value": b_rmse,
                    "error_ratio_or_delta": m_rmse / b_rmse,
                    "pinball_q50": None,
                    "pinball_q05": None,
                    "pinball_q95": None,
                    "coverage_90": None,
                    "spearman_rank": float(curve["spearman_rank_agreement"]),
                    "is_primary": False,
                }
            )
    return out


def build_coupled_simulation_rows() -> tuple[
    list[dict[str, Any]], list[dict[str, Any]]
]:
    """Build Sheet 03 rows and corresponding Sheet 02 master rows for Stage S01."""
    scorecard = load_json("paper/figures/inputs/table3-scorecard.json")
    collapse = load_json("paper/figures/inputs/collapse-causes.json")
    shapley_csv = load_csv("paper/figures/inputs/engine-ablation-shapley.csv")

    sim_rows: list[dict[str, Any]] = []
    master_rows: list[dict[str, Any]] = []
    seq = 0

    def next_id() -> str:
        nonlocal seq
        seq += 1
        return f"SIM-{seq:04d}"

    # Part A1: Table 3 Scorecard vs. Simple Benchmarks (15 comparisons)
    bench_items = compute_table3_simple_benchmarks(scorecard)
    persistence_rmse = float(bench_items[0]["benchmark_metric_value"])
    control = collapse["versions"][0]
    if control["name"] != "control":
        raise ValueError("collapse-causes.json must list the control version first")
    control_zero_days = int(control["runs"][0]["days_median_mining_power_zero"])
    for item in bench_items:
        eid = next_id()
        ratio = item["error_ratio_or_delta"]
        beat_bench = ratio < 1.0
        if item["is_primary"]:
            verdict = "PASSED" if beat_bench else "FAILED"
            role = "primary_backtest"
        else:
            verdict = "USEFUL_NOT_BETTER" if beat_bench else "EXPLORATORY_ONLY"
            role = "curve_benchmark_contrast"
        fcat = FT_NONE if beat_bench else FT_CASCADE
        diag = (
            f"v2.1.0 coupled hindcast RMSE={item['model_metric_value']:.4g} vs. simple rule "
            f"RMSE={item['benchmark_metric_value']:.4g} (error ratio={ratio:.3f}x"
            + (
                f", 90% band coverage={100 * item['coverage_90']:.1f}%)."
                if item["pinball_q50"] is not None
                else f", Spearman rank={item['spearman_rank']:.3f})."
            )
        )
        if not beat_bench:
            diag += (
                " Coupled feedback amplified error above the zero-parameter benchmark."
            )

        sim_rows.append(
            {
                "entry_id": eid,
                "stage_id": "S01",
                "sub_group": "Table 3 Scorecard vs. Simple Rules",
                "model_or_variant": "Coupled PoW Simulation v2.1.0 (256-path Regime-2 hindcast)",
                "role_or_kind": role,
                "target_estimand": item["target_estimand"],
                "evaluation_regime": item["evaluation_regime"],
                "evaluation_period": "2026-02-18 to 2026-12-06",
                "sample_size_n": item["sample_size_n"],
                "benchmark_comparator": item["benchmark_comparator"],
                "primary_metric_name": item["primary_metric_name"],
                "model_metric_value": clean_num(item["model_metric_value"]),
                "benchmark_metric_value": clean_num(item["benchmark_metric_value"]),
                "error_ratio": clean_num(ratio),
                **sim_stats(
                    pinball_loss_q05=item["pinball_q05"],
                    pinball_loss_q50=item["pinball_q50"],
                    pinball_loss_q95=item["pinball_q95"],
                    coverage_90=item["coverage_90"],
                    spearman_rank=item["spearman_rank"],
                    days_mining_power_zero=control_zero_days
                    if item["row_key"] == "row1_spot_btc"
                    else None,
                ),
                "changed_settings_or_engine": f"{item['row_key']}.{item['field_key']}",
                "verdict": verdict,
                "failure_category": fcat,
                "detailed_diagnosis": diag,
                "source_artifact_path": "paper/figures/inputs/table3-scorecard.json",
            }
        )
        master_rows.append(
            {
                "entry_id": eid,
                "domain": "Coupled Simulation",
                "stage_id": "S01",
                "stage_or_round": "M3 Coupled PoW Backtest",
                "test_family": "Table 3 Scorecard vs. Simple Rules",
                "target_or_task": item["target_estimand"],
                "horizon": "292-day fixed-origin trajectory",
                "asset_universe": "Bitcoin PoW network, ETFs, CME basis, MSTR, 9 listed miners",
                "evaluation_period": "2026-02-18 to 2026-12-06",
                "sample_size_n": item["sample_size_n"],
                "model_name": "Coupled PoW Simulation v2.1.0",
                "architecture_family": "5-Engine Coupled Monte Carlo (Rust)",
                "feature_inputs": "Ex-ante 2026-02-17 calibration + realized AI/HPC equity returns",
                "role_or_kind": role,
                "benchmark_comparator": item["benchmark_comparator"],
                "primary_metric_name": item["primary_metric_name"],
                "model_metric_value": clean_num(item["model_metric_value"]),
                "benchmark_metric_value": clean_num(item["benchmark_metric_value"]),
                "gain_or_delta": clean_num(
                    item["benchmark_metric_value"] - item["model_metric_value"]
                ),
                "secondary_metrics": f"RMSE_ratio={ratio:.3f}x"
                + (
                    f"; pinball_q50={item['pinball_q50']:.4g}; cov90={100 * item['coverage_90']:.1f}%"
                    if item["pinball_q50"] is not None
                    else f"; spearman={item['spearman_rank']:.3f}"
                ),
                "raw_p_value": None,
                "holm_corrected_p_value": None,
                "family_size_m": 12 if item["is_primary"] else None,
                "verdict": verdict,
                "failure_category": fcat,
                "detailed_diagnosis": diag,
                "paper_coverage": paper_ref(
                    "sec-scorecard-results", "sec-app-scorecard"
                ),
                "source_artifact_path": "paper/figures/inputs/table3-scorecard.json",
            }
        )

    # Part A2: Remaining Table 3 Scorecard structural contrasts (frozen v1.2.0 + CFTC + miners + pools + exit cascade)
    t3 = scorecard["rows"]

    # Frozen v1.2.0 difficulty stress curve (primary ex-ante baseline test #12)
    leg_curve = t3["row9_binned_difficulty_curve"]["legacy_v1_vs_realized"]
    leg_bins = leg_curve["matched_bins"]
    leg_bench_rmse = rmse_against([float(b["reference_mean"]) for b in leg_bins], 1.0)
    leg_rmse = float(leg_curve["equal_bin_rmse"])
    eid = next_id()
    leg_diag = (
        f"Frozen February 2026 v1.2.0 Python stress-test curve equal-bin RMSE={leg_rmse:.4f} vs. "
        f"constant ratio 1.0 RMSE={leg_bench_rmse:.4f} ({leg_rmse / leg_bench_rmse:.3f}x), "
        f"Spearman={leg_curve['spearman_rank_agreement']:.3f}; predicted PoW difficulty collapse did not occur."
    )
    sim_rows.append(
        {
            "entry_id": eid,
            "stage_id": "S01",
            "sub_group": "Frozen v1.2.0 Baseline Scorecard",
            "model_or_variant": "Frozen Legacy v1.2.0 Stress-Curve Forecast (DOI 10.5281/zenodo.18675186)",
            "role_or_kind": "primary_backtest",
            "target_estimand": "DAA difficulty ratio vs. BTC price (equal $5k price bins)",
            "evaluation_regime": "Static stress grid vs. realized 2026 bins",
            "evaluation_period": "2026-02-18 to 2026-12-06",
            "sample_size_n": int(leg_curve["matched_bin_count"]),
            "benchmark_comparator": "Persistence: cutoff difficulty ratio (1.0)",
            "primary_metric_name": "equal_bin_rmse",
            "model_metric_value": clean_num(leg_rmse),
            "benchmark_metric_value": clean_num(leg_bench_rmse),
            "error_ratio": clean_num(leg_rmse / leg_bench_rmse),
            **sim_stats(
                mean_signed_difference=leg_curve["mean_signed_difference"],
                max_abs_difference=leg_curve["max_abs_difference"],
                weighted_rmse=leg_curve["reference_weighted_rmse"],
                spearman_rank=leg_curve["spearman_rank_agreement"],
            ),
            "changed_settings_or_engine": "row9_binned_difficulty_curve.legacy_v1_vs_realized",
            "verdict": "FAILED",
            "failure_category": FT_CASCADE,
            "detailed_diagnosis": leg_diag,
            "source_artifact_path": "paper/figures/inputs/table3-scorecard.json",
        }
    )
    master_rows.append(
        {
            "entry_id": eid,
            "domain": "Coupled Simulation",
            "stage_id": "S01",
            "stage_or_round": "M3 Coupled PoW Backtest",
            "test_family": "Frozen v1.2.0 Baseline Scorecard",
            "target_or_task": "DAA difficulty ratio vs. BTC price ($5k bins)",
            "horizon": "Static stress grid vs. 292-day realization",
            "asset_universe": "Bitcoin PoW network",
            "evaluation_period": "2026-02-18 to 2026-12-06",
            "sample_size_n": int(leg_curve["matched_bin_count"]),
            "model_name": "Frozen Legacy v1.2.0 Stress-Curve Model",
            "architecture_family": "Static Stress-Grid Simulation (Python v1.2.0)",
            "feature_inputs": "Pre-2026-02-17 miner cost and institutional exit assumptions",
            "role_or_kind": "primary_backtest",
            "benchmark_comparator": "Persistence: cutoff difficulty ratio (1.0)",
            "primary_metric_name": "equal_bin_rmse",
            "model_metric_value": clean_num(leg_rmse),
            "benchmark_metric_value": clean_num(leg_bench_rmse),
            "gain_or_delta": clean_num(leg_bench_rmse - leg_rmse),
            "secondary_metrics": f"weighted_rmse={leg_curve['reference_weighted_rmse']:.4f}; spearman={leg_curve['spearman_rank_agreement']:.3f}",
            "raw_p_value": None,
            "holm_corrected_p_value": None,
            "family_size_m": 12,
            "verdict": "FAILED",
            "failure_category": FT_CASCADE,
            "detailed_diagnosis": leg_diag,
            "paper_coverage": paper_ref("sec-february-curve", "sec-february"),
            "source_artifact_path": "paper/figures/inputs/table3-scorecard.json",
        }
    )

    # Row 2 ordinal epoch retarget difficulty (censored at 19 completed simulated epochs)
    ep_ret = t3["row2_hashrate_and_difficulty"]["v2_epoch_retarget_difficulty"]
    eid = next_id()
    ep_diag = (
        f"Ordinal epoch retarget difficulty RMSE={ep_ret['scores']['rmse']:.4e} across {ep_ret['evaluated_pairs']} "
        f"matched epochs; {ep_ret['inference']['missing_active_slots']} realized epochs unreached due to simulated hashpower collapse."
    )
    sim_rows.append(
        {
            "entry_id": eid,
            "stage_id": "S01",
            "sub_group": "Table 3 Structural & Window Contrasts",
            "model_or_variant": "Coupled PoW Simulation v2.1.0 (ordinal epoch retarget)",
            "role_or_kind": "structural_diagnostic",
            "target_estimand": "Epoch-boundary retarget difficulty",
            "evaluation_regime": "Ordinal 2016-block epoch sequence",
            "evaluation_period": "Epochs 464 to 482 (2026-02-18 to 2026-12-06)",
            "sample_size_n": int(ep_ret["evaluated_pairs"]),
            "benchmark_comparator": "Realized consensus retarget schedule (21 epochs)",
            "primary_metric_name": "RMSE",
            "model_metric_value": clean_num(ep_ret["scores"]["rmse"]),
            "benchmark_metric_value": None,
            "error_ratio": None,
            **sim_stats(
                pinball_loss_q05=ep_ret["scores"]["mean_pinball_q05"],
                pinball_loss_q50=ep_ret["scores"]["mean_pinball_q50"],
                pinball_loss_q95=ep_ret["scores"]["mean_pinball_q95"],
                coverage_90=coverage_90(ep_ret["scores"]),
            ),
            "changed_settings_or_engine": "row2_hashrate_and_difficulty.v2_epoch_retarget_difficulty",
            "verdict": "EXPLORATORY_ONLY",
            "failure_category": FT_CASCADE,
            "detailed_diagnosis": ep_diag,
            "source_artifact_path": "paper/figures/inputs/table3-scorecard.json",
        }
    )
    master_rows.append(
        {
            "entry_id": eid,
            "domain": "Coupled Simulation",
            "stage_id": "S01",
            "stage_or_round": "M3 Coupled PoW Backtest",
            "test_family": "Table 3 Structural & Window Contrasts",
            "target_or_task": "Epoch-boundary retarget difficulty",
            "horizon": "19 reached 2016-block epochs",
            "asset_universe": "Bitcoin PoW consensus epochs",
            "evaluation_period": "2026-02-18 to 2026-12-06",
            "sample_size_n": int(ep_ret["evaluated_pairs"]),
            "model_name": "Coupled PoW Simulation v2.1.0 (epoch retarget)",
            "architecture_family": "5-Engine Coupled Monte Carlo (Rust)",
            "feature_inputs": "Discrete 2016-block Poisson DAA with epoch dilation",
            "role_or_kind": "structural_diagnostic",
            "benchmark_comparator": "Realized consensus retarget schedule",
            "primary_metric_name": "RMSE",
            "model_metric_value": clean_num(ep_ret["scores"]["rmse"]),
            "benchmark_metric_value": None,
            "gain_or_delta": None,
            "secondary_metrics": f"missing_epochs={ep_ret['inference']['missing_active_slots']}",
            "raw_p_value": None,
            "holm_corrected_p_value": None,
            "family_size_m": None,
            "verdict": "EXPLORATORY_ONLY",
            "failure_category": FT_CASCADE,
            "detailed_diagnosis": ep_diag,
            "paper_coverage": paper_ref("sec-mining", "sec-app-scorecard"),
            "source_artifact_path": "paper/figures/inputs/table3-scorecard.json",
        }
    )

    # Row 7 weekly CFTC COT basis unwind intervals (2 contrasts)
    cftc = t3["row7_cme_basis_and_unwind"]["cftc_interval_unwind"]
    for uw_key, uw_label in [
        (
            "positive_part_unwind",
            "CME weekly CFTC leveraged-funds positive-part unwind (BTC/week)",
        ),
        (
            "signed_net_outflow",
            "CME weekly CFTC leveraged-funds signed position change (BTC/week)",
        ),
    ]:
        uw = cftc[uw_key]
        eid = next_id()
        uw_diag = (
            f"41 weekly CFTC COT intervals ({cftc['first_interval'][0]} to {cftc['last_interval'][1]}): "
            f"point RMSE={uw['point_rmse_btc']:.2f} BTC, mean signed diff={uw['mean_signed_difference_btc']:.2f} BTC, "
            f"Spearman={uw['spearman_rank_agreement']:.3f}."
        )
        sim_rows.append(
            {
                "entry_id": eid,
                "stage_id": "S01",
                "sub_group": "Table 3 Structural & Window Contrasts",
                "model_or_variant": f"Coupled PoW Simulation v2.1.0 ({uw_key})",
                "role_or_kind": "structural_diagnostic",
                "target_estimand": uw_label,
                "evaluation_regime": "Weekly CFTC COT release intervals",
                "evaluation_period": f"{cftc['first_interval'][0]} to {cftc['last_interval'][1]}",
                "sample_size_n": int(cftc["interval_count"]),
                "benchmark_comparator": "CFTC Disaggregated/TFF COT weekly net position changes",
                "primary_metric_name": "point_rmse_btc",
                "model_metric_value": clean_num(uw["point_rmse_btc"]),
                "benchmark_metric_value": None,
                "error_ratio": None,
                **sim_stats(
                    mean_signed_difference=uw["mean_signed_difference_btc"],
                    mse_standard_error=uw["newey_west_mse_se"],
                    spearman_rank=uw["spearman_rank_agreement"],
                ),
                "changed_settings_or_engine": f"row7_cme_basis_and_unwind.cftc_interval_unwind.{uw_key}",
                "verdict": "EXPLORATORY_ONLY",
                "failure_category": FT_CASCADE,
                "detailed_diagnosis": uw_diag,
                "source_artifact_path": "paper/figures/inputs/table3-scorecard.json",
            }
        )
        master_rows.append(
            {
                "entry_id": eid,
                "domain": "Coupled Simulation",
                "stage_id": "S01",
                "stage_or_round": "M3 Coupled PoW Backtest",
                "test_family": "Table 3 Structural & Window Contrasts",
                "target_or_task": uw_label,
                "horizon": "41 weekly CFTC COT intervals",
                "asset_universe": "CME Bitcoin futures",
                "evaluation_period": f"{cftc['first_interval'][0]} to {cftc['last_interval'][1]}",
                "sample_size_n": int(cftc["interval_count"]),
                "model_name": f"Coupled PoW Simulation v2.1.0 ({uw_key})",
                "architecture_family": "5-Engine Coupled Monte Carlo (Rust)",
                "feature_inputs": "Engine 5 CME basis and derivatives open-interest unwind",
                "role_or_kind": "structural_diagnostic",
                "benchmark_comparator": "Realized CFTC COT weekly position changes",
                "primary_metric_name": "point_rmse_btc",
                "model_metric_value": clean_num(uw["point_rmse_btc"]),
                "benchmark_metric_value": None,
                "gain_or_delta": None,
                "secondary_metrics": f"mean_signed_diff_btc={uw['mean_signed_difference_btc']:.2f}; spearman={uw['spearman_rank_agreement']:.3f}",
                "raw_p_value": None,
                "holm_corrected_p_value": None,
                "family_size_m": None,
                "verdict": "EXPLORATORY_ONLY",
                "failure_category": FT_CASCADE,
                "detailed_diagnosis": uw_diag,
                "paper_coverage": paper_ref("sec-app-scorecard"),
                "source_artifact_path": "paper/figures/inputs/table3-scorecard.json",
            }
        )

    # Row 10 miner capitulation curve contrasts (6 cohorts x 2 curves = 12 rows)
    for mc in t3["row10_miner_capitulation"]["miner_curve_contrasts"]:
        cid = mc["cohort_id"]
        for ck, clabel in [
            (
                "inactive_hashrate_fraction_vs_legacy",
                "Inactive hashrate fraction vs. legacy v1.2.0 curve",
            ),
            (
                "permanent_insolvency_vs_legacy",
                "Permanent insolvency probability vs. legacy v1.2.0 curve",
            ),
        ]:
            cb = mc[ck]
            eid = next_id()
            mc_diag = (
                f"Cohort {cid} ({clabel}): equal-bin RMSE={cb['equal_bin_rmse']:.4f} across "
                f"{cb['matched_bin_count']} price bins, mean signed diff={cb['mean_signed_difference']:.4f}, "
                f"Spearman={'constant series' if cb['spearman_rank_agreement'] is None else format(cb['spearman_rank_agreement'], '.3f')}."
            )
            sim_rows.append(
                {
                    "entry_id": eid,
                    "stage_id": "S01",
                    "sub_group": "Table 3 Miner Capitulation Contrasts",
                    "model_or_variant": f"Coupled PoW Simulation v2.1.0 ({cid})",
                    "role_or_kind": "structural_diagnostic",
                    "target_estimand": f"{clabel} ({cid})",
                    "evaluation_regime": "Binned miner stress grid ($5k BTC bins)",
                    "evaluation_period": "2026-02-18 to 2026-12-06",
                    "sample_size_n": int(cb["matched_bin_count"]),
                    "benchmark_comparator": "Frozen Legacy v1.2.0 miner stress-test CSV",
                    "primary_metric_name": "equal_bin_rmse",
                    "model_metric_value": clean_num(cb["equal_bin_rmse"]),
                    "benchmark_metric_value": None,
                    "error_ratio": None,
                    **sim_stats(
                        mean_signed_difference=cb["mean_signed_difference"],
                        max_abs_difference=cb["max_abs_difference"],
                        weighted_rmse=cb["reference_weighted_rmse"],
                        spearman_rank=cb["spearman_rank_agreement"],
                    ),
                    "changed_settings_or_engine": f"row10_miner_capitulation.{cid}.{ck}",
                    "verdict": "EXPLORATORY_ONLY",
                    "failure_category": FT_CASCADE,
                    "detailed_diagnosis": mc_diag,
                    "source_artifact_path": "paper/figures/inputs/table3-scorecard.json",
                }
            )
            master_rows.append(
                {
                    "entry_id": eid,
                    "domain": "Coupled Simulation",
                    "stage_id": "S01",
                    "stage_or_round": "M3 Coupled PoW Backtest",
                    "test_family": "Table 3 Miner Capitulation Contrasts",
                    "target_or_task": f"{clabel} ({cid})",
                    "horizon": "16 matched $5k price bins",
                    "asset_universe": f"Miner cohort: {cid}",
                    "evaluation_period": "2026-02-18 to 2026-12-06",
                    "sample_size_n": int(cb["matched_bin_count"]),
                    "model_name": f"Coupled PoW Simulation v2.1.0 ({cid})",
                    "architecture_family": "5-Engine Coupled Monte Carlo (Engine 2 Miners)",
                    "feature_inputs": "Cohort power cost, balance-sheet runway, AI/HPC equity beta",
                    "role_or_kind": "structural_diagnostic",
                    "benchmark_comparator": "Frozen Legacy v1.2.0 miner stress-test CSV",
                    "primary_metric_name": "equal_bin_rmse",
                    "model_metric_value": clean_num(cb["equal_bin_rmse"]),
                    "benchmark_metric_value": None,
                    "gain_or_delta": None,
                    "secondary_metrics": f"mean_signed_diff={cb['mean_signed_difference']:.4f}; max_abs_diff={cb['max_abs_difference']:.4f}",
                    "raw_p_value": None,
                    "holm_corrected_p_value": None,
                    "family_size_m": None,
                    "verdict": "EXPLORATORY_ONLY",
                    "failure_category": FT_CASCADE,
                    "detailed_diagnosis": mc_diag,
                    "paper_coverage": paper_ref("sec-breakeven", "sec-app-scorecard"),
                    "source_artifact_path": "paper/figures/inputs/table3-scorecard.json",
                }
            )

    # Row 11 pool concentration & BIP-110 signaling (7 rows)
    r11 = t3["row11_pool_concentration_and_bip110"]
    bip = r11["bip110_window_scores"]
    eid = next_id()
    bip_diag = (
        f"BIP-110 signaling share across {bip['count']} 2016-block windows: RMSE={bip['rmse']:.5f}, "
        f"pinball_q50={bip['mean_pinball_q50']:.5f} (legacy v1.2.0 left BIP-110 unmodeled)."
    )
    sim_rows.append(
        {
            "entry_id": eid,
            "stage_id": "S01",
            "sub_group": "Table 3 Pool Concentration & BIP-110",
            "model_or_variant": "Coupled PoW Simulation v2.1.0 (Engine 3 BIP-110 signaling)",
            "role_or_kind": "structural_diagnostic",
            "target_estimand": "BIP-110 2016-block signaling share",
            "evaluation_regime": "15 consensus retarget windows",
            "evaluation_period": "2026-02-18 to 2026-12-06",
            "sample_size_n": int(bip["count"]),
            "benchmark_comparator": "Realized coinbase/version-bit signaling share",
            "primary_metric_name": "RMSE",
            "model_metric_value": clean_num(bip["rmse"]),
            "benchmark_metric_value": None,
            "error_ratio": None,
            **sim_stats(
                pinball_loss_q05=bip["mean_pinball_q05"],
                pinball_loss_q50=bip["mean_pinball_q50"],
                pinball_loss_q95=bip["mean_pinball_q95"],
                coverage_90=coverage_90(bip),
            ),
            "changed_settings_or_engine": "row11_pool_concentration_and_bip110.bip110_window_scores",
            "verdict": "EXPLORATORY_ONLY",
            "failure_category": FT_NONE,
            "detailed_diagnosis": bip_diag,
            "source_artifact_path": "paper/figures/inputs/table3-scorecard.json",
        }
    )
    master_rows.append(
        {
            "entry_id": eid,
            "domain": "Coupled Simulation",
            "stage_id": "S01",
            "stage_or_round": "M3 Coupled PoW Backtest",
            "test_family": "Table 3 Pool Concentration & BIP-110",
            "target_or_task": "BIP-110 2016-block signaling share",
            "horizon": "15 consensus retarget windows",
            "asset_universe": "Bitcoin mining pools",
            "evaluation_period": "2026-02-18 to 2026-12-06",
            "sample_size_n": int(bip["count"]),
            "model_name": "Coupled PoW Simulation v2.1.0 (Engine 3 BIP-110)",
            "architecture_family": "5-Engine Coupled Monte Carlo (Engine 3 Pools)",
            "feature_inputs": "Entity-adjusted pool routing and signaling thresholds",
            "role_or_kind": "structural_diagnostic",
            "benchmark_comparator": "Realized consensus signaling share",
            "primary_metric_name": "RMSE",
            "model_metric_value": clean_num(bip["rmse"]),
            "benchmark_metric_value": None,
            "gain_or_delta": None,
            "secondary_metrics": f"pinball_q50={bip['mean_pinball_q50']:.5f}",
            "raw_p_value": None,
            "holm_corrected_p_value": None,
            "family_size_m": None,
            "verdict": "EXPLORATORY_ONLY",
            "failure_category": FT_NONE,
            "detailed_diagnosis": bip_diag,
            "paper_coverage": paper_ref("sec-other", "sec-app-scorecard"),
            "source_artifact_path": "paper/figures/inputs/table3-scorecard.json",
        }
    )

    for win_key, win_label in [
        ("full_window_daily", "Full 292-day window"),
        ("focus_window_daily", "August 2026 focus window"),
    ]:
        win = r11[win_key]
        period_str = f"{win['start_date_utc']} to {win['end_date_utc']}"
        for mk, mlabel in [
            ("hhi_entity_lb", "Entity-adjusted pool HHI lower bound"),
            ("hhi_entity_ub", "Entity-adjusted pool HHI upper bound"),
            ("nakamoto_coefficient_51", "51% Nakamoto consensus coefficient"),
        ]:
            sc = win[mk]["scores"]
            eid = next_id()
            p_diag = (
                f"{win_label} ({period_str}) {mlabel}: RMSE={sc['rmse']:.4f}, "
                f"pinball_q50={sc['mean_pinball_q50']:.4f}, N={sc['count']} days."
            )
            sim_rows.append(
                {
                    "entry_id": eid,
                    "stage_id": "S01",
                    "sub_group": "Table 3 Pool Concentration & BIP-110",
                    "model_or_variant": f"Coupled PoW Simulation v2.1.0 ({win_key}.{mk})",
                    "role_or_kind": "structural_diagnostic",
                    "target_estimand": f"{mlabel} ({win_label})",
                    "evaluation_regime": win_label,
                    "evaluation_period": period_str,
                    "sample_size_n": int(sc["count"]),
                    "benchmark_comparator": "Realized entity-attributed daily pool shares",
                    "primary_metric_name": "RMSE",
                    "model_metric_value": clean_num(sc["rmse"]),
                    "benchmark_metric_value": None,
                    "error_ratio": None,
                    **sim_stats(
                        pinball_loss_q05=sc["mean_pinball_q05"],
                        pinball_loss_q50=sc["mean_pinball_q50"],
                        pinball_loss_q95=sc["mean_pinball_q95"],
                        coverage_90=coverage_90(sc),
                    ),
                    "changed_settings_or_engine": f"row11_pool_concentration_and_bip110.{win_key}.{mk}",
                    "verdict": "EXPLORATORY_ONLY",
                    "failure_category": FT_NONE,
                    "detailed_diagnosis": p_diag,
                    "source_artifact_path": "paper/figures/inputs/table3-scorecard.json",
                }
            )
            master_rows.append(
                {
                    "entry_id": eid,
                    "domain": "Coupled Simulation",
                    "stage_id": "S01",
                    "stage_or_round": "M3 Coupled PoW Backtest",
                    "test_family": "Table 3 Pool Concentration & BIP-110",
                    "target_or_task": f"{mlabel} ({win_label})",
                    "horizon": f"{sc['count']} UTC days",
                    "asset_universe": "Bitcoin mining pools",
                    "evaluation_period": period_str,
                    "sample_size_n": int(sc["count"]),
                    "model_name": f"Coupled PoW Simulation v2.1.0 ({mk})",
                    "architecture_family": "5-Engine Coupled Monte Carlo (Engine 3 Pools)",
                    "feature_inputs": "Cohort hashshare survival and pool routing weights",
                    "role_or_kind": "structural_diagnostic",
                    "benchmark_comparator": "Realized entity-attributed daily pool shares",
                    "primary_metric_name": "RMSE",
                    "model_metric_value": clean_num(sc["rmse"]),
                    "benchmark_metric_value": None,
                    "gain_or_delta": None,
                    "secondary_metrics": f"pinball_q50={sc['mean_pinball_q50']:.4f}",
                    "raw_p_value": None,
                    "holm_corrected_p_value": None,
                    "family_size_m": None,
                    "verdict": "EXPLORATORY_ONLY",
                    "failure_category": FT_NONE,
                    "detailed_diagnosis": p_diag,
                    "paper_coverage": paper_ref("sec-other", "sec-app-scorecard"),
                    "source_artifact_path": "paper/figures/inputs/table3-scorecard.json",
                }
            )

    # Row 12 compliance exit cascade (6 contrasts)
    r12 = t3["row12_compliance_exit_cascade"]
    for ex_key, ex_model, ex_bench in [
        (
            "realized_positive_etf_vs_legacy",
            "Frozen Legacy v1.2.0 Compliance Exit Cascade",
            "Realized cumulative positive-part US Spot ETF redemptions",
        ),
        (
            "realized_signed_etf_vs_legacy",
            "Frozen Legacy v1.2.0 Compliance Exit Cascade (vs. signed net)",
            "Realized cumulative signed US Spot ETF net outflows",
        ),
        (
            "v2_etf_redemption_vs_legacy",
            "Coupled PoW Simulation v2.1.0 (ETF redemptions vs. legacy)",
            "Frozen Legacy v1.2.0 Compliance Exit Cascade (70,000 BTC)",
        ),
        (
            "v2_combined_exit_vs_legacy",
            "Coupled PoW Simulation v2.1.0 (ETF + CME basis exits vs. legacy)",
            "Frozen Legacy v1.2.0 Compliance Exit Cascade (70,000 BTC)",
        ),
    ]:
        eb = r12[ex_key]
        candidate_btc = float(eb["terminal_candidate_cumulative_outflow_btc"])
        legacy_btc = float(eb["terminal_legacy_cumulative_btc_sold"])
        # In the first two contrasts the "candidate" of the scorecard is the realized flow.
        ex_value, ex_reference = (
            (legacy_btc, candidate_btc)
            if ex_key.startswith("realized_")
            else (candidate_btc, legacy_btc)
        )
        eid = next_id()
        ex_diag = (
            f"Cumulative outflow after nine 30-day windows: {ex_model} {ex_value:,.1f} BTC, "
            f"{ex_bench} {ex_reference:,.1f} BTC (monthly Spearman={eb['monthly_outflow_spearman']:.3f})."
        )
        sim_rows.append(
            {
                "entry_id": eid,
                "stage_id": "S01",
                "sub_group": "Table 3 Institutional Exit Cascade",
                "model_or_variant": ex_model,
                "role_or_kind": "structural_diagnostic",
                "target_estimand": "30-day institutional BTC exit cascade trajectory",
                "evaluation_regime": "9 complete 30-day windows",
                "evaluation_period": "2026-02-18 to 2026-11-14",
                "sample_size_n": int(r12["complete_window_count"]),
                "benchmark_comparator": ex_bench,
                "primary_metric_name": "terminal_cumulative_outflow_btc",
                "model_metric_value": clean_num(ex_value),
                "benchmark_metric_value": clean_num(ex_reference),
                "error_ratio": None,
                **sim_stats(spearman_rank=eb["monthly_outflow_spearman"]),
                "changed_settings_or_engine": f"row12_compliance_exit_cascade.{ex_key}",
                "verdict": "EXPLORATORY_ONLY",
                "failure_category": FT_CASCADE,
                "detailed_diagnosis": ex_diag,
                "source_artifact_path": "paper/figures/inputs/table3-scorecard.json",
            }
        )
        master_rows.append(
            {
                "entry_id": eid,
                "domain": "Coupled Simulation",
                "stage_id": "S01",
                "stage_or_round": "M3 Coupled PoW Backtest",
                "test_family": "Table 3 Institutional Exit Cascade",
                "target_or_task": "30-day institutional BTC exit cascade trajectory",
                "horizon": "9x30-day windows",
                "asset_universe": "US Spot BTC ETFs and CME futures",
                "evaluation_period": "2026-02-18 to 2026-11-14",
                "sample_size_n": int(r12["complete_window_count"]),
                "model_name": ex_model,
                "architecture_family": "Institutional Exit Cascade Model",
                "feature_inputs": "One-sided redemption sensitivity and panic depth feedback",
                "role_or_kind": "structural_diagnostic",
                "benchmark_comparator": ex_bench,
                "primary_metric_name": "terminal_cumulative_outflow_btc",
                "model_metric_value": clean_num(ex_value),
                "benchmark_metric_value": clean_num(ex_reference),
                "gain_or_delta": None,
                "secondary_metrics": f"terminal_diff_btc={ex_value - ex_reference:,.1f}; monthly_spearman={eb['monthly_outflow_spearman']:.3f}",
                "raw_p_value": None,
                "holm_corrected_p_value": None,
                "family_size_m": None,
                "verdict": "EXPLORATORY_ONLY",
                "failure_category": FT_CASCADE,
                "detailed_diagnosis": ex_diag,
                "paper_coverage": paper_ref("sec-etf", "sec-app-scorecard"),
                "source_artifact_path": "paper/figures/inputs/table3-scorecard.json",
            }
        )

    realized_outflow = float(
        r12["realized_positive_etf_vs_legacy"][
            "terminal_candidate_cumulative_outflow_btc"
        ]
    )
    for ex_key, ex_label, terminal_key in [
        (
            "v2_etf_only_vs_realized_positive",
            "Coupled v2.1.0 ETF-only redemptions vs. realized positive outflows",
            "v2_etf_redemption_vs_legacy",
        ),
        (
            "v2_combined_etf_and_basis_vs_realized_positive",
            "Coupled v2.1.0 ETF+basis exits vs. realized positive outflows",
            "v2_combined_exit_vs_legacy",
        ),
    ]:
        simulated_outflow = float(
            r12[terminal_key]["terminal_candidate_cumulative_outflow_btc"]
        )
        eb = r12[ex_key]
        sc = eb["scores"]
        eid = next_id()
        ex_diag = (
            f"9x30-day cumulative exit RMSE={sc['rmse']:,.1f} BTC vs. realized positive ETF redemptions "
            f"(pinball_q50={sc['mean_pinball_q50']:,.1f} BTC, monthly Spearman={eb['monthly_spearman']:.3f}); "
            f"simulated terminal outflow {simulated_outflow:,.0f} BTC is {simulated_outflow / realized_outflow:.1f}x "
            f"the realized gross redemptions of {realized_outflow:,.0f} BTC."
        )
        sim_rows.append(
            {
                "entry_id": eid,
                "stage_id": "S01",
                "sub_group": "Table 3 Institutional Exit Cascade",
                "model_or_variant": ex_label,
                "role_or_kind": "structural_diagnostic",
                "target_estimand": "30-day cumulative institutional BTC outflow",
                "evaluation_regime": "9 complete 30-day windows",
                "evaluation_period": "2026-02-18 to 2026-11-14",
                "sample_size_n": int(sc["count"]),
                "benchmark_comparator": "Realized positive-part US Spot ETF redemptions",
                "primary_metric_name": "RMSE",
                "model_metric_value": clean_num(sc["rmse"]),
                "benchmark_metric_value": None,
                "error_ratio": None,
                **sim_stats(
                    pinball_loss_q05=sc["mean_pinball_q05"],
                    pinball_loss_q50=sc["mean_pinball_q50"],
                    pinball_loss_q95=sc["mean_pinball_q95"],
                    spearman_rank=eb["monthly_spearman"],
                ),
                "changed_settings_or_engine": f"row12_compliance_exit_cascade.{ex_key}",
                "verdict": "EXPLORATORY_ONLY",
                "failure_category": FT_CASCADE,
                "detailed_diagnosis": ex_diag,
                "source_artifact_path": "paper/figures/inputs/table3-scorecard.json",
            }
        )
        master_rows.append(
            {
                "entry_id": eid,
                "domain": "Coupled Simulation",
                "stage_id": "S01",
                "stage_or_round": "M3 Coupled PoW Backtest",
                "test_family": "Table 3 Institutional Exit Cascade",
                "target_or_task": "30-day cumulative institutional BTC outflow",
                "horizon": "9x30-day windows",
                "asset_universe": "US Spot BTC ETFs and CME futures",
                "evaluation_period": "2026-02-18 to 2026-11-14",
                "sample_size_n": int(sc["count"]),
                "model_name": ex_label,
                "architecture_family": "5-Engine Coupled Monte Carlo (Engine 5 Liquidity)",
                "feature_inputs": "One-sided ETF outflow sensitivity + CME basis unwind",
                "role_or_kind": "structural_diagnostic",
                "benchmark_comparator": "Realized positive-part US Spot ETF redemptions",
                "primary_metric_name": "RMSE",
                "model_metric_value": clean_num(sc["rmse"]),
                "benchmark_metric_value": None,
                "gain_or_delta": None,
                "secondary_metrics": f"pinball_q50={sc['mean_pinball_q50']:,.1f}; monthly_spearman={eb['monthly_spearman']:.3f}",
                "raw_p_value": None,
                "holm_corrected_p_value": None,
                "family_size_m": None,
                "verdict": "EXPLORATORY_ONLY",
                "failure_category": FT_CASCADE,
                "detailed_diagnosis": ex_diag,
                "paper_coverage": paper_ref("sec-etf", "sec-app-scorecard"),
                "source_artifact_path": "paper/figures/inputs/table3-scorecard.json",
            }
        )

    # Part B: Counterfactual Post-Mortem Runs in collapse-causes.json (13 6-seed summaries + 78 individual seed runs)
    obs_final = float(collapse["observed_final_price_usd"])
    period_cc = f"{collapse['period'][0]} to {collapse['period'][1]}"
    for ver in collapse["versions"]:
        vname = ver["name"]
        vdesc = ver["description"]
        changes = (
            fmt_compact(ver["changed_settings"])
            if ver.get("changed_settings")
            else ver.get("program_change", "None (as tested baseline)")
        )
        runs = ver["runs"]
        mean_rmse = mean_of([r["price_rmse_of_median_usd"] for r in runs]) or 0.0
        mean_pin = mean_of([r["price_pinball_loss_usd"] for r in runs]) or 0.0
        mean_q05 = mean_of([r["final_price_usd"]["q05"] for r in runs]) or 0.0
        mean_q50 = mean_of([r["final_price_usd"]["q50"] for r in runs]) or 0.0
        mean_q95 = mean_of([r["final_price_usd"]["q95"] for r in runs]) or 0.0
        mean_zero = mean_of([r["days_median_mining_power_zero"] for r in runs]) or 0.0

        is_ctl = vname == "control"
        verdict_sum = "CONTROL" if is_ctl else "EXPLORATORY_ONLY"
        fcat_sum = FT_CASCADE if mean_zero > 0 else FT_NONE
        sum_diag = (
            f"Post-mortem counterfactual '{vname}' ({vdesc}), 6-seed mean: terminal BTC q50=${mean_q50:,.2f} "
            f"(q05=${mean_q05:,.2f}, q95=${mean_q95:,.2f}) vs. observed ${obs_final:,.2f}; "
            f"median-path RMSE=${mean_rmse:,.1f} vs. persistence ${persistence_rmse:,.1f}, pinball=${mean_pin:,.1f}, "
            f"days median mining power=0: {mean_zero:.1f}. Changed: {changes}"
        )
        eid = next_id()
        sim_rows.append(
            {
                "entry_id": eid,
                "stage_id": "S01",
                "sub_group": "Collapse Post-Mortem (6-Seed Summary)",
                "model_or_variant": f"Counterfactual {vname}: {vdesc} (6-seed mean)",
                "role_or_kind": "control_summary"
                if is_ctl
                else "counterfactual_summary",
                "target_estimand": "Spot BTC terminal price & trajectory median RMSE (USD)",
                "evaluation_regime": "Post-mortem 256-path counterfactual (6 seeds)",
                "evaluation_period": period_cc,
                "sample_size_n": len(runs),
                "benchmark_comparator": "Persistence: cutoff value (RMSE over the same 292 days)",
                "primary_metric_name": "price_rmse_of_median_usd",
                "model_metric_value": clean_num(mean_rmse),
                "benchmark_metric_value": clean_num(persistence_rmse),
                "error_ratio": clean_num(mean_rmse / persistence_rmse),
                **sim_stats(
                    terminal_price_q05_usd=mean_q05,
                    terminal_price_q50_usd=mean_q50,
                    terminal_price_q95_usd=mean_q95,
                    price_pinball_loss_usd=mean_pin,
                    days_mining_power_zero=mean_zero,
                ),
                "changed_settings_or_engine": changes,
                "verdict": verdict_sum,
                "failure_category": fcat_sum,
                "detailed_diagnosis": sum_diag,
                "source_artifact_path": "paper/figures/inputs/collapse-causes.json",
            }
        )
        master_rows.append(
            {
                "entry_id": eid,
                "domain": "Coupled Simulation",
                "stage_id": "S01",
                "stage_or_round": "M3 Collapse Post-Mortem",
                "test_family": "Counterfactual Collapse-Causes Ablation (6-seed mean)",
                "target_or_task": "Spot BTC median trajectory RMSE & mining blackout days",
                "horizon": "292 days (6 independent RNG seeds x 256 paths)",
                "asset_universe": "Bitcoin PoW coupled ecosystem",
                "evaluation_period": period_cc,
                "sample_size_n": len(runs),
                "model_name": f"Coupled v2.1.0 counterfactual: {vname} ({vdesc})",
                "architecture_family": "5-Engine Coupled Monte Carlo (Counterfactual)",
                "feature_inputs": changes,
                "role_or_kind": "control_summary"
                if is_ctl
                else "counterfactual_summary",
                "benchmark_comparator": "Persistence: cutoff value (RMSE over the same 292 days)",
                "primary_metric_name": "price_rmse_of_median_usd",
                "model_metric_value": clean_num(mean_rmse),
                "benchmark_metric_value": clean_num(persistence_rmse),
                "gain_or_delta": clean_num(persistence_rmse - mean_rmse),
                "secondary_metrics": f"q50=${mean_q50:,.2f}; pinball=${mean_pin:,.1f}; zero_hash_days={mean_zero:.1f}",
                "raw_p_value": None,
                "holm_corrected_p_value": None,
                "family_size_m": None,
                "verdict": verdict_sum,
                "failure_category": fcat_sum,
                "detailed_diagnosis": sum_diag,
                "paper_coverage": paper_ref("sec-why", "sec-causes"),
                "source_artifact_path": "paper/figures/inputs/collapse-causes.json",
            }
        )

        for idx, run in enumerate(runs, start=1):
            eid_r = next_id()
            fp = run["final_price_usd"]
            seed_short = run["seed_hex"][:12]
            zdays = int(run["days_median_mining_power_zero"])
            r_diag = (
                f"Counterfactual '{vname}' seed #{idx} ({seed_short}): terminal q50=${fp['q50']:,.2f} "
                f"[${fp['q05']:,.2f}, ${fp['q95']:,.2f}] vs. ${obs_final:,.2f}, "
                f"RMSE=${run['price_rmse_of_median_usd']:,.1f} vs. persistence ${persistence_rmse:,.1f}, pinball=${run['price_pinball_loss_usd']:,.1f}, "
                f"zero-hashrate days={zdays}."
            )
            sim_rows.append(
                {
                    "entry_id": eid_r,
                    "stage_id": "S01",
                    "sub_group": "Collapse Post-Mortem (Seed Replicates)",
                    "model_or_variant": f"Counterfactual {vname} [seed {idx}: {seed_short}]",
                    "role_or_kind": "control_seed_run"
                    if is_ctl
                    else "counterfactual_seed_run",
                    "target_estimand": "Spot BTC terminal price & trajectory median RMSE (USD)",
                    "evaluation_regime": "Single 256-path seed replicate",
                    "evaluation_period": period_cc,
                    "sample_size_n": 292,
                    "benchmark_comparator": "Persistence: cutoff value (RMSE over the same 292 days)",
                    "primary_metric_name": "price_rmse_of_median_usd",
                    "model_metric_value": clean_num(run["price_rmse_of_median_usd"]),
                    "benchmark_metric_value": clean_num(persistence_rmse),
                    "error_ratio": clean_num(
                        run["price_rmse_of_median_usd"] / persistence_rmse
                    ),
                    **sim_stats(
                        terminal_price_q05_usd=fp["q05"],
                        terminal_price_q50_usd=fp["q50"],
                        terminal_price_q95_usd=fp["q95"],
                        price_pinball_loss_usd=run["price_pinball_loss_usd"],
                        days_mining_power_zero=zdays,
                    ),
                    "changed_settings_or_engine": changes,
                    "verdict": verdict_sum,
                    "failure_category": FT_CASCADE if zdays > 0 else FT_NONE,
                    "detailed_diagnosis": r_diag,
                    "source_artifact_path": "paper/figures/inputs/collapse-causes.json",
                }
            )
            master_rows.append(
                {
                    "entry_id": eid_r,
                    "domain": "Coupled Simulation",
                    "stage_id": "S01",
                    "stage_or_round": "M3 Collapse Post-Mortem",
                    "test_family": "Counterfactual Collapse-Causes Seed Replicates",
                    "target_or_task": "Spot BTC median trajectory RMSE & mining blackout days",
                    "horizon": "292 days (256 Monte Carlo paths)",
                    "asset_universe": "Bitcoin PoW coupled ecosystem",
                    "evaluation_period": period_cc,
                    "sample_size_n": 292,
                    "model_name": f"Coupled v2.1.0 counterfactual: {vname} [seed {idx}]",
                    "architecture_family": "5-Engine Coupled Monte Carlo (Counterfactual)",
                    "feature_inputs": changes,
                    "role_or_kind": "control_seed_run"
                    if is_ctl
                    else "counterfactual_seed_run",
                    "benchmark_comparator": "Persistence: cutoff value (RMSE over the same 292 days)",
                    "primary_metric_name": "price_rmse_of_median_usd",
                    "model_metric_value": clean_num(run["price_rmse_of_median_usd"]),
                    "benchmark_metric_value": clean_num(persistence_rmse),
                    "gain_or_delta": clean_num(
                        persistence_rmse - run["price_rmse_of_median_usd"]
                    ),
                    "secondary_metrics": f"seed={seed_short}; q50=${fp['q50']:,.2f}; zero_hash_days={zdays}",
                    "raw_p_value": None,
                    "holm_corrected_p_value": None,
                    "family_size_m": None,
                    "verdict": verdict_sum,
                    "failure_category": FT_CASCADE if zdays > 0 else FT_NONE,
                    "detailed_diagnosis": r_diag,
                    "paper_coverage": paper_ref("sec-why", "sec-causes"),
                    "source_artifact_path": "paper/figures/inputs/collapse-causes.json",
                }
            )

    # Part C: 5-Engine Exact Coalition Shapley & Pairwise Interaction Attribution (135 rows)
    for sh in shapley_csv:
        eid = next_id()
        rec_type = sh["record_type"]
        estimand = sh["estimand"]
        eng_a = sh["engine"]
        eng_b = sh["engine_b"]
        eng_pair = f"{eng_a} x {eng_b}" if eng_b else eng_a
        all_dis = clean_num(sh["all_disabled_mean"])
        all_en = clean_num(sh["all_enabled_mean"])
        tot_eff = clean_num(sh["total_coupling_effect_mean"])

        if rec_type == "main_effect":
            m_name = "shapley_mean"
            m_val = clean_num(sh["shapley_mean"])
            m_se = clean_num(sh["shapley_se"])
            loo_v = clean_num(sh["loo_mean"])
            add1_v = clean_num(sh["add_one_mean"])
            sh_stats = {"leave_one_out_effect": loo_v, "add_one_effect": add1_v}
            sh_diag = (
                f"32-coalition exact Shapley main effect of {eng_a} on {estimand}: "
                f"phi={m_val} (SE={m_se}), LOO={loo_v}, add-one={add1_v}, "
                f"all-disabled={all_dis} -> all-enabled={all_en}."
            )
        else:
            m_name = "shapley_interaction_mean"
            m_val = clean_num(sh["shapley_interaction_mean"])
            m_se = clean_num(sh["shapley_interaction_se"])
            loo_v = clean_num(sh["joint_removal_effect_mean"])
            add1_v = clean_num(sh["top_coalition_interaction_mean"])
            sh_stats = {
                "joint_removal_effect": loo_v,
                "top_coalition_interaction": add1_v,
            }
            sh_diag = (
                f"32-coalition exact Shapley pairwise interaction ({eng_pair}) on {estimand}: "
                f"I_ij={m_val} (SE={m_se}), joint_removal={loo_v}, top_coalition_interaction={add1_v}."
            )

        sh_stats |= {
            "shapley_standard_error": m_se,
            "all_engines_disabled_mean": all_dis,
            "all_engines_enabled_mean": all_en,
            "total_coupling_effect": tot_eff,
        }
        sim_rows.append(
            {
                "entry_id": eid,
                "stage_id": "S01",
                "sub_group": f"5-Engine Shapley Attribution ({rec_type})",
                "model_or_variant": f"Coalition ablation: {eng_pair}",
                "role_or_kind": f"shapley_{rec_type}",
                "target_estimand": estimand,
                "evaluation_regime": "32-coalition shared-shock factorial (64 paths/coalition)",
                "evaluation_period": "2026-02-18 to 2026-12-06",
                "sample_size_n": 32,
                "benchmark_comparator": "All-engines-disabled baseline (coalition 00000)",
                "primary_metric_name": m_name,
                "model_metric_value": m_val,
                "benchmark_metric_value": None,
                "error_ratio": None,
                **sim_stats(**sh_stats),
                "changed_settings_or_engine": eng_pair,
                "verdict": "EXPLORATORY_ONLY",
                "failure_category": FT_NONE,
                "detailed_diagnosis": sh_diag,
                "source_artifact_path": "paper/figures/inputs/engine-ablation-shapley.csv",
            }
        )
        master_rows.append(
            {
                "entry_id": eid,
                "domain": "Coupled Simulation",
                "stage_id": "S01",
                "stage_or_round": "M3 5-Engine Shapley Attribution",
                "test_family": f"Coalition Shapley ({rec_type})",
                "target_or_task": estimand,
                "horizon": "292 days (32 coalitions x 64 paths)",
                "asset_universe": "Bitcoin PoW 5-engine coupled system",
                "evaluation_period": "2026-02-18 to 2026-12-06",
                "sample_size_n": 32,
                "model_name": f"Shapley {rec_type}: {eng_pair}",
                "architecture_family": "Exact 2^5 Game-Theoretic Shapley Decomposition",
                "feature_inputs": eng_pair,
                "role_or_kind": f"shapley_{rec_type}",
                "benchmark_comparator": "All-disabled coalition (00000)",
                "primary_metric_name": m_name,
                "model_metric_value": m_val,
                "benchmark_metric_value": None,
                "gain_or_delta": None,
                "secondary_metrics": f"SE={m_se}; all_disabled={all_dis}; all_enabled={all_en}; total_coupling={tot_eff}",
                "raw_p_value": None,
                "holm_corrected_p_value": None,
                "family_size_m": None,
                "verdict": "EXPLORATORY_ONLY",
                "failure_category": FT_NONE,
                "detailed_diagnosis": sh_diag,
                "paper_coverage": paper_ref("sec-ablation", "sec-app-shapley"),
                "source_artifact_path": "paper/figures/inputs/engine-ablation-shapley.csv",
            }
        )

    return sim_rows, master_rows


# ---------------------------------------------------------------------------
# 2. Optional Forward-Compatible Round 14 Auto-Detection (Stage S17)
# ---------------------------------------------------------------------------


R14_ROW_LABELS = {
    "R1 spot": "Spot BTC close (USD/BTC)",
    "R2 hashrate": "Daily active hashrate (EH/s)",
    "R2 difficulty": "Daily difficulty close",
    "R3 epoch seconds": "Realized 2016-block epoch duration (s)",
    "R4 fee rate": "Daily clearing feerate (sat/vB)",
    "R4 data share": "Inscription fee share of block fees",
    "R5 spread": "AI-pivot minus pure-play miner equity log-return spread",
    "R6 positive": "US Spot BTC ETF positive-part redemption (BTC/day)",
    "R6 signed": "US Spot BTC ETF signed net outflow (BTC/day)",
    "R7 basis": "CME annualized futures-spot basis (pct/yr)",
    "R8 mNAV": "Corporate treasury MSTR gross mNAV multiple",
    "R9 last equal": "Difficulty curve, equal bins, cutoff ratio",
    "R9 last days": "Difficulty curve, day-weighted bins, cutoff ratio",
    "R9 prior year equal": "Difficulty curve, equal bins, prior-year ratio",
    "R9 prior year days": "Difficulty curve, day-weighted bins, prior-year ratio",
}

R14_CHANNEL_LABELS = {
    "spot_usd": "Spot BTC close (USD/BTC)",
    "hashrate_ehs": "Daily active hashrate (EH/s)",
    "etf_cumulative_btc": "Cumulative Spot ETF net flow (BTC)",
    "first_epoch_duration_seconds": "Duration of the first completed epoch (s)",
}


def ingest_round14_if_present() -> tuple[
    list[dict[str, Any]], list[dict[str, Any]], dict[str, Any] | None
]:
    """Ingest Round 14 (hindcast14.json and holdout14.json) as stage S17 when committed.

    The parser follows the published schema of the two files and raises on any other shape,
    because a silently misread result would be worse than a stopped build.
    """
    r14_dirs = [
        d
        for d in sorted((REPO_ROOT / "research").glob("round-14-*"))
        if (d / "hindcast14.json").is_file() or (d / "holdout14.json").is_file()
    ]
    if not r14_dirs:
        return [], [], None
    if len(r14_dirs) > 1:
        raise ValueError(f"Expected one Round 14 directory, found {r14_dirs}")
    base = r14_dirs[0].relative_to(REPO_ROOT).as_posix()

    sim_rows: list[dict[str, Any]] = []
    master_rows: list[dict[str, Any]] = []

    def add_r14(
        *,
        group: str,
        model: str,
        role: str,
        target: str,
        regime: str,
        period: str,
        n: int,
        bench: str,
        model_rmse: float,
        bench_rmse: float,
        p_value: float | None,
        verdict: str,
        diag: str,
        changed: str,
        src: str,
    ) -> None:
        eid = f"R14-{len(sim_rows) + 1:04d}"
        ratio = model_rmse / bench_rmse
        fcat = FT_NONE if ratio < 1.0 or verdict == "CONTROL" else FT_CASCADE
        sim_rows.append(
            {
                "entry_id": eid,
                "stage_id": "S17",
                "sub_group": group,
                "model_or_variant": model,
                "role_or_kind": role,
                "target_estimand": target,
                "evaluation_regime": regime,
                "evaluation_period": period,
                "sample_size_n": int(n),
                "benchmark_comparator": bench,
                "primary_metric_name": "RMSE",
                "model_metric_value": clean_num(model_rmse),
                "benchmark_metric_value": clean_num(bench_rmse),
                "error_ratio": clean_num(ratio),
                **sim_stats(),
                "changed_settings_or_engine": changed,
                "verdict": verdict,
                "failure_category": fcat,
                "detailed_diagnosis": diag,
                "source_artifact_path": src,
            }
        )
        master_rows.append(
            {
                "entry_id": eid,
                "domain": "Coupled Simulation",
                "stage_id": "S17",
                "stage_or_round": "Round 14 Coupled Simulation Repair (M5.2)",
                "test_family": group,
                "target_or_task": target,
                "horizon": regime,
                "asset_universe": "Bitcoin PoW coupled ecosystem",
                "evaluation_period": period,
                "sample_size_n": int(n),
                "model_name": model,
                "architecture_family": "5-Engine Coupled Monte Carlo (Rust)",
                "feature_inputs": changed,
                "role_or_kind": role,
                "benchmark_comparator": bench,
                "primary_metric_name": "RMSE",
                "model_metric_value": clean_num(model_rmse),
                "benchmark_metric_value": clean_num(bench_rmse),
                "gain_or_delta": clean_num(bench_rmse - model_rmse),
                "secondary_metrics": f"RMSE_ratio={ratio:.3f}x",
                "raw_p_value": clean_num(p_value),
                "holm_corrected_p_value": None,
                "family_size_m": None,
                "verdict": verdict,
                "failure_category": fcat,
                "detailed_diagnosis": diag,
                "paper_coverage": paper_ref("sec-simrepair"),
                "source_artifact_path": src,
            }
        )

    changes = {
        "baseline": "None (as released in v2.1.0)",
        "etf-only": "Bidirectional proportional ETF flows",
        "miner-only": "Miner power-tariff dispersion (exploratory proxy)",
        "both": "Bidirectional ETF flows and miner power-tariff dispersion",
    }
    hindcast_text = ""
    if (r14_dirs[0] / "hindcast14.json").is_file():
        hind = load_json(f"{base}/hindcast14.json")
        for cell, block in hind["cells"].items():
            arm = cell.rsplit("-", 1)[0]
            for row_key, row in block["rows"].items():
                target = R14_ROW_LABELS[row_key]
                add_r14(
                    group="Round 14 Diagnostic Hindcast (not blind)",
                    model=f"Coupled simulation, {arm} ({block['paths']:,} paths)",
                    role="control_hindcast"
                    if arm == "baseline"
                    else "diagnostic_hindcast",
                    target=target,
                    regime="292-day conditioned hindcast",
                    period=hind["window"].replace("..", " to "),
                    n=row["n"],
                    bench="Simple rule of the Table 3 scorecard",
                    model_rmse=float(row["model"]),
                    bench_rmse=float(row["benchmark"]),
                    p_value=None,
                    verdict="CONTROL" if arm == "baseline" else "EXPLORATORY_ONLY",
                    diag=f"Diagnostic hindcast '{cell}' on {target}: RMSE={row['model']:.4g} vs. simple rule {row['benchmark']:.4g} ({row['ratio']:.3f}x); these dates were known, so the row is no test.",
                    changed=changes[arm],
                    src=f"{base}/hindcast14.json",
                )
        wins = ", ".join(
            f"{c} {b['wins']}/{b['wins'] + b['ties'] + b['losses']}"
            for c, b in hind["cells"].items()
        )
        hindcast_text = f" Diagnostic hindcast wins over simple rules: {wins}."

    primary = 0
    passed = 0
    holdout_text = "No holdout file was present."
    if (r14_dirs[0] / "holdout14.json").is_file():
        hold = load_json(f"{base}/holdout14.json")
        days = [o["date"] for o in hold["observations"]]
        parts = []
        for channel, block in hold["scores"].items():
            target = R14_CHANNEL_LABELS[channel]
            rmse = block["rmse"]
            for role, comparator, key, bench in (
                (
                    "primary_test",
                    "both_vs_persistence",
                    "persistence",
                    "Persistence: December 6 value",
                ),
                (
                    "repair_vs_released_model",
                    "both_vs_baseline",
                    "baseline",
                    "Coupled simulation v2.1.0",
                ),
            ):
                comp = block[comparator]
                lower = bool(comp["strictly_lower"])
                p_val = comp["paired_bootstrap_p"]
                if role == "primary_test":
                    primary += 1
                    passed += lower
                    verdict = "PASSED" if lower else "FAILED"
                    parts.append(f"{channel} {comp['ratio']:.3f}x")
                else:
                    verdict = "EXPLORATORY_ONLY"
                p_text = "not computed" if p_val is None else f"{p_val:.4f}"
                add_r14(
                    group="Round 14 Untouched December Holdout",
                    model=f"Coupled simulation, both repairs, vs. {key}",
                    role=role,
                    target=target,
                    regime="Fixed-origin December holdout",
                    period=f"{days[0]} to {days[-1]}",
                    n=block["n"],
                    bench=bench,
                    model_rmse=float(rmse["both"]),
                    bench_rmse=float(rmse[key]),
                    p_value=p_val,
                    verdict=verdict,
                    diag=f"Holdout {target}: both repairs RMSE={rmse['both']:.4g} vs. {key} {rmse[key]:.4g} ({comp['ratio']:.3f}x, one-sided bootstrap p={p_text}). The plan counts a strictly lower RMSE; it sets no significance level.",
                    changed=changes["both"],
                    src=f"{base}/holdout14.json",
                )
        holdout_text = (
            f"Repaired simulation beat December 6 persistence on {passed}/{primary} holdout channels "
            f"(RMSE ratios: {', '.join(parts)})."
        )

    stage17_summary = {
        "stage_id": "S17",
        "domain": "Coupled Simulation",
        "stage_name": "Round 14 — Coupled Simulation ETF-Flow & Miner-Curtailment Repairs (M5.2)",
        "period_and_universe": "2026-02-18 to 2026-12-06 hindcast and December 2026 holdout; Bitcoin PoW ecosystem",
        "total_documented_rows": len(master_rows),
        "primary_tests_count": primary,
        "passed_count": passed,
        "failed_or_non_superior_count": primary - passed,
        "pass_rate_pct": round(100.0 * passed / primary, 2) if primary else 0.0,
        "headline_outcome": holdout_text + hindcast_text,
        "dominant_failure_mechanism": FT_CASCADE,
        "source_directory": base,
        "paper_reference": paper_ref("sec-simrepair"),
    }
    return sim_rows, master_rows, stage17_summary


# ---------------------------------------------------------------------------
# 3. Forecast Tests Rounds 0..5 (Sheet 04 + Master rows, 1,132 entries)
# ---------------------------------------------------------------------------


def map_register_stage(round_name: str) -> str:
    if round_name == "first comparison":
        return "S02"
    if round_name.startswith(("round 1", "rounds 1 and 2")):
        return "S03" if round_name.startswith("round 1") else "S04"
    if round_name == "round 2":
        return "S04"
    if round_name.startswith("round 3"):
        return "S05"
    if (
        round_name.startswith("round 4")
        or round_name == "follow-up to round 4, other coins"
    ):
        return "S06"
    return "S07"


def register_reference(row: dict[str, Any]) -> str:
    """Name the table of REGISTER.md that lists a register entry, or the JSON file if none does."""
    rnd, kind = row["round"], row["kind"]
    if kind == "candidate":
        return "register.json (candidate, not tabulated)"
    if kind == "check":
        return "REGISTER.md Table 22"
    if rnd == "round 4, networks" and kind == "side test":
        return "REGISTER.md Table 14; " + paper_ref("sec-more-details")
    table, anchor = REGISTER_TABLES[rnd]
    return f"REGISTER.md Table {table}; {paper_ref(anchor)}"


def register_universe(round_name: str) -> str:
    """Assets behind a register entry, as the plans of the rounds name them."""
    if round_name == "round 3, other networks":
        return "Six other cryptocurrencies (ETH, LTC, XRP, BCH, ETC, XLM)"
    if round_name == "follow-up to round 4, other coins":
        return "Five other cryptocurrencies (ETH, LTC, XRP, BCH, XLM)"
    if round_name == "follow-up to round 5, shorter memory":
        return "Bitcoin and five other cryptocurrencies (ETH, LTC, XRP, BCH, XLM)"
    if round_name == "round 3, adaptive versions":
        return "Bitcoin, Ether, and Litecoin"
    return "Bitcoin (price, on-chain, fee, or flow series)"


# Table number in research/REGISTER.md and paper anchor for each round with tabulated entries.
REGISTER_TABLES = {
    "first comparison": (3, "sec-app-first"),
    "round 1, development": (4, "sec-test-forecast"),
    "round 1, confirmation": (5, "sec-test-forecast"),
    "round 2": (6, "sec-test-forecast"),
    "round 3, direction": (7, "sec-price-direction"),
    "round 3, new targets": (8, "sec-volume"),
    "round 3, other networks": (9, "sec-coins"),
    "round 3, adaptive versions": (10, "sec-adaptive"),
    "round 3, horizon": (21, "sec-stress"),
    "round 4, networks": (11, "sec-more-details"),
    "round 4, risk models": (12, "sec-more-details"),
    "round 4, economic data": (13, "sec-more-details"),
    "follow-up to round 4, other coins": (15, "sec-more-details"),
    "round 5, swings": (16, "sec-more-details"),
    "round 5, swings from five-minute prices": (17, "sec-more-details"),
    "round 5, option index": (18, "sec-more-details"),
    "round 5, value of a better forecast": (19, "sec-more-details"),
    "follow-up to round 5, shorter memory": (20, "sec-more-details"),
}


def classify_register_arch(candidate: str, round_name: str) -> str:
    low = candidate.lower()
    if round_name == "first comparison" and "network" in low:
        return "Linear Regression on On-Chain Mining Data"
    if low.startswith("linear correction"):
        return "HAR / Regularized Linear Regression"
    if low.startswith("c7"):
        return "Hybrid Neural + Statistical Ensemble"
    if any(w in low for w in ("gjr", "caviar", "self-exciting", "extreme-value")):
        return "Parametric Volatility / Tail-Risk Model"
    if any(
        w in low
        for w in (
            "network",
            "n1",
            "n2",
            "n3",
            "n4",
            "c1",
            "c2",
            "c5",
            "c6",
            "gru",
            "mlp",
            "patch",
            "conv",
        )
    ):
        if "statistical" in low or "c3" in low or "c4" in low or "c5" in low:
            return "Hybrid Neural + Statistical Ensemble"
        return "Neural Network Forecaster"
    if (
        "garch" in low
        or "ewma" in low
        or "evt" in low
        or "quantile" in low
        or "loss" in low
    ):
        return "Parametric Volatility / Tail-Risk Model"
    if "har" in low or "regression" in low or "linear" in low or "logit" in low:
        return "HAR / Regularized Linear Regression"
    if "pace" in low or "block" in low:
        return "Consensus Block-Pace Estimator"
    if "artificial" in low:
        return "Synthetic Oracle Perturbation"
    if round_name.startswith("round 4, economic"):
        return "Macroeconomic / Global Factor Regression"
    return "Statistical Time-Series Forecaster"


def gain_text(row: dict[str, Any]) -> str:
    """State the gain of a register entry; round 2 reports it by period only."""
    unit = row.get("gain_unit", "percent")
    suffix = "%" if unit == "percent" else f" {unit}"
    if row.get("gain_percent") is not None:
        return f"gain {row['gain_percent']}{suffix}"
    parts = [
        f"{p['gain_percent']}{suffix} in {p['period']}"
        for p in row.get("other_periods") or []
        if p.get("gain_percent") is not None
    ]
    if parts:
        return "gain " + ", ".join(parts)
    return "gain not reported"


def p_text(label: str, value: Any) -> str:
    return f"{label}={value}" if value is not None else f"{label} not reported"


def classify_register_verdict_and_failure(row: dict[str, Any]) -> tuple[str, str, str]:
    """Map a register.json entry to (verdict, failure_category, detailed_diagnosis)."""
    rnd = row["round"]
    kind = row["kind"]
    rv = row["verdict"]
    question = row["question"]
    cand = row["candidate"]
    remark = row.get("remark", "") or ""
    gain = gain_text(row)
    p_raw = row.get("p")
    p_corr = row.get("p_corrected")
    p30 = row.get("p_better_corrected_over_30")
    p63 = row.get("p_better_corrected_over_63")

    if "failed the control with shuffled outcomes" in remark:
        return (
            "INVALIDATED_BIAS",
            FT_LOOKAHEAD,
            f"{cand} on '{question}' had an apparent {gain}, but the network failed the control with shuffled outcomes ({remark}).",
        )

    if (
        rnd == "round 5, swings"
        and rv == "better"
        and p30 is not None
        and float(p30) >= 0.05
    ):
        p_fam = row.get("p_better_corrected_in_family", p_corr)
        return (
            "FAILED_AFTER_HOLM",
            FT_HOLM,
            f"{cand} met the within-family rule (p_family={p_fam}) but failed round-wide Holm correction across 30 Round-5 tests (p_Holm_30={p30}); nine statistical models alone gained 7.6%.",
        )

    if kind in ("test", "repeat", "side test"):
        if rv in ("passed", "better"):
            if kind == "side test":
                return (
                    "EXPLORATORY_ONLY",
                    FT_NONTRANSFER,
                    f"Side test outside the corrected family met its rule ({gain}, {p_text('raw p', p_raw)}). A linear correction found afterward does as well on Bitcoin, but failed on five other coins.",
                )
            return (
                "PASSED",
                FT_NONE,
                f"Passed family-corrected test planned before the run against '{row['simple_rule']}' ({gain}, {p_text('raw p', p_raw)}, {p_text('Holm p', p_corr)}).",
            )
        if rv == "useful, not better":
            fcat = FT_DILUTION
            return (
                "USEFUL_NOT_BETTER",
                fcat,
                f"Beat the simple rules ({p_text('p', row.get('p_against_simple_rules'))}) but not the published model ({p_text('raw p', row.get('p_better'))}, {p_text('Holm p over the round', p63 if p63 is not None else p30)}).",
            )
        # rv == "failed"
        has_round_holm = p63 is not None or p30 is not None
        dec_raw = row.get("p_better") if has_round_holm else p_raw
        dec_corr = (p63 if p63 is not None else p30) if has_round_holm else p_corr
        dec_m = (
            (63 if p63 is not None else 30)
            if has_round_holm
            else row.get("family_size")
        )
        if has_round_holm:
            simple_sub = f"; vs. simple rules {p_text('raw p', p_raw)}" + (
                f", {p_text('part Holm p', p_corr)}" if p_corr is not None else ""
            )
            numbers = f"({gain}, {p_text('raw p', dec_raw)}, {p_text('Holm p', dec_corr)} over {dec_m}{simple_sub})"
        else:
            numbers = (
                f"({gain}, {p_text('raw p', dec_raw)}, {p_text('Holm p', dec_corr)})"
            )
        q_low = question.lower()
        holm_only = (
            dec_raw is not None
            and float(dec_raw) < 0.05
            and dec_corr is not None
            and float(dec_corr) >= 0.05
        )
        if "direction" in q_low or "size of the price change" in q_low:
            fcat = FT_MARTINGALE
            reason = f"No reliable gain over the simple rule for the size or direction of the price {numbers}."
        elif rnd == "round 5, value of a better forecast":
            fcat = FT_FRICTION
            reason = f"The forecast did not earn reliably more than the simple rules after costs of 0.10% per trade {numbers}."
        elif "other coins" in rnd or "shorter memory" in rnd or "other networks" in rnd:
            fcat = FT_NONTRANSFER
            reason = f"No significant gain on the other coins under the rule of the plan {numbers}."
        elif rnd == "round 1, development":
            fcat = FT_HOLM
            reason = f"No significant gain in both later periods, as the plan required {numbers}."
        elif holm_only:
            fcat = FT_HOLM
            reason = f"The raw p-value is below 0.05, but not after Holm's correction over {dec_m} tests {numbers}."
        elif rnd.startswith(("round 4", "round 5")):
            fcat = FT_DILUTION
            reason = f"No reliable gain over the simple rules and the published model {numbers}."
        else:
            fcat = FT_HOLM
            reason = f"No significant gain over '{row['simple_rule']}' after Holm's correction {numbers}."
        if remark:
            reason += f" Note: {remark}"
        return "FAILED_AFTER_HOLM" if holm_only else "FAILED", fcat, reason

    # Non-primary kinds: candidate, check, description
    if kind == "candidate":
        return (
            "EXPLORATORY_ONLY",
            FT_NONE,
            f"Candidate computed and reported but not chosen for the test, so it has no verdict of its own ({gain}).",
        )
    if kind == "check":
        fcat = FT_NONE if rv in ("significant", "reported") else FT_NONTRANSFER
        return (
            "EXPLORATORY_ONLY",
            fcat,
            f"Follow-up check, written after the results (register status='{rv}', {gain}, {p_text('p', p_raw)})."
            + (f" {remark}" if remark else ""),
        )
    return (
        "EXPLORATORY_ONLY",
        FT_NONE,
        f"Description without a test (register status='{rv}')."
        + (f" {remark}" if remark else ""),
    )


def build_forecast_register_rows() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Flatten all 1,132 entries from research/register.json into Sheet 04 and Sheet 02."""
    entries = load_json("research/register.json")["entries"]
    sheet4_rows: list[dict[str, Any]] = []
    master_rows: list[dict[str, Any]] = []

    for r in entries:
        stage_id = map_register_stage(r["round"])
        others = r.get("other_periods") or []
        p2 = others[0] if others else {}
        more_periods = (
            "; ".join(
                f"{op['period']}: {p_text('gain', op.get('gain_percent'))}, {p_text('p', op.get('p'))}, {p_text('n', op.get('n'))}"
                for op in others[1:]
            )
            if len(others) > 1
            else ""
        )
        net_ret = r.get("net_return_percent")
        net_ret_scalar = clean_num(
            net_ret[0] if isinstance(net_ret, list) and net_ret else net_ret
        )

        verdict, fcat, diag = classify_register_verdict_and_failure(r)
        src_path = f"research/{r['source']}"

        # Choose primary metric representation cleanly
        if r.get("gain_percent") is not None:
            m_name = f"error_reduction_pct ({r.get('gain_unit', 'percent')})"
            m_val = clean_num(r["gain_percent"])
            b_val = 0.0
            delta = m_val
        elif r.get("gains_over_published_model"):
            m_name = f"gain_over_published_model ({r.get('gain_unit', 'percent')})"
            m_val = clean_num(r["gains_over_published_model"][0])
            b_val = 0.0
            delta = m_val
        elif r.get("gains_over_simple_rule"):
            m_name = f"gain_over_simple_rule ({r.get('gain_unit', 'percent')})"
            m_val = clean_num(r["gains_over_simple_rule"][0])
            b_val = 0.0
            delta = m_val
        elif net_ret_scalar is not None:
            m_name = "net_annual_return_pct"
            m_val = net_ret_scalar
            b_val = 0.0
            delta = net_ret_scalar
        else:
            m_name = "error_reduction_pct"
            m_val = None
            b_val = None
            delta = None

        # Pair raw_p, holm_p, and family_size_m from the identical hypothesis comparison (F-14).
        if r.get("p_better_corrected_over_30") is not None:
            eff_raw_p = clean_p(r.get("p_better"))
            eff_holm_p = clean_p(r.get("p_better_corrected_over_30"))
            eff_family_m: int | float | None = 30
        elif r.get("p_better_corrected_over_63") is not None:
            eff_raw_p = clean_p(r.get("p_better"))
            eff_holm_p = clean_p(r.get("p_better_corrected_over_63"))
            eff_family_m = 63
        else:
            eff_raw_p = clean_p(
                r.get("p") if r.get("p") is not None else r.get("p_better")
            )
            eff_holm_p = clean_p(r.get("p_corrected"))
            eff_family_m = clean_num(r.get("family_size"))

        # In 12 register.json entries, %.6g formatting rounded p downward and p_corrected upward by 1 ULP (<= 1e-6).
        if (
            eff_raw_p is not None
            and eff_holm_p is not None
            and eff_family_m is not None
        ):
            upper = min(1.0, eff_raw_p * float(eff_family_m))
            if 0.0 < eff_holm_p - upper <= 2e-6:
                eff_holm_p = upper

        s4_p = clean_p(r.get("p"))
        s4_p_corr = clean_p(r.get("p_corrected"))
        s4_fam = clean_num(r.get("family_size"))
        if s4_p is not None and s4_p_corr is not None and s4_fam is not None:
            s4_upper = min(1.0, s4_p * float(s4_fam))
            if 0.0 < s4_p_corr - s4_upper <= 2e-6:
                s4_p_corr = s4_upper

        sheet4_rows.append(
            {
                "id": r["id"],
                "stage_id": stage_id,
                "round": r["round"],
                "run": r["run"],
                "kind": r["kind"],
                "question": r["question"],
                "horizon": r["horizon"],
                "candidate": r["candidate"],
                "simple_rule": r["simple_rule"],
                "period": r["period"],
                "n": clean_num(r.get("n")),
                "gain_percent": clean_num(r.get("gain_percent")),
                "gain_unit": r.get("gain_unit", "percent"),
                "edge_points": clean_num(r.get("edge_points")),
                "net_return_percent": net_ret_scalar,
                "gains_over_simple_rule": fmt_compact(r.get("gains_over_simple_rule")),
                "gains_over_published_model": fmt_compact(
                    r.get("gains_over_published_model")
                ),
                "p": s4_p,
                "p_corrected": s4_p_corr,
                "family_size": s4_fam,
                "p_against_simple_rules": clean_p(r.get("p_against_simple_rules")),
                "p_against_published_model": clean_p(
                    r.get("p_against_published_model")
                ),
                "p_better": clean_p(r.get("p_better")),
                "p_better_corrected_in_part": clean_p(
                    r.get("p_better_corrected_in_part")
                ),
                "p_better_corrected_over_63": clean_p(
                    r.get("p_better_corrected_over_63")
                ),
                "p_better_corrected_in_family": clean_p(
                    r.get("p_better_corrected_in_family")
                ),
                "p_better_corrected_over_30": clean_p(
                    r.get("p_better_corrected_over_30")
                ),
                "p_against_regression": clean_p(r.get("p_against_regression")),
                "p_against_cash": clean_p(r.get("p_against_cash")),
                "second_period": p2.get("period", ""),
                "second_period_n": clean_num(p2.get("n")),
                "second_period_gain_pct": clean_num(p2.get("gain_percent")),
                "second_period_p": clean_num(p2.get("p")),
                "additional_periods": more_periods,
                "coins_with_a_gain": clean_num(r.get("coins_with_a_gain")),
                "gain_on_five_coins": clean_num(r.get("gain_on_five_coins")),
                "register_verdict": r["verdict"],
                "verdict": verdict,
                "failure_category": fcat,
                "detailed_diagnosis": diag,
                "remark": r.get("remark", ""),
                "source": src_path,
                "code": r.get("code", ""),
            }
        )

        sec_parts = []
        if r.get("edge_points") is not None:
            sec_parts.append(f"edge_pts={r['edge_points']}")
        for period in others:
            if period.get("gain_percent") is not None:
                sec_parts.append(f"gain({period['period']})={period['gain_percent']}")
        if r.get("gains_over_simple_rule"):
            sec_parts.append(f"vs_simple={fmt_compact(r['gains_over_simple_rule'])}")
        if r.get("coins_with_a_gain") is not None:
            sec_parts.append(
                f"coins_gain={r.get('coins_with_a_gain')}/5 ({r.get('gain_on_five_coins')}%)"
            )

        if (
            r.get("p_better_corrected_over_63") is not None
            or r.get("p_better_corrected_over_30") is not None
        ) and r.get("p") is not None:
            sub_p = f"vs_simple_p={fmt_compact(r.get('p'))}"
            if r.get("p_corrected") is not None:
                sub_p += f" (part_holm={fmt_compact(r.get('p_corrected'))}, m={r.get('family_size')})"
            sec_parts.append(sub_p)

        master_rows.append(
            {
                "entry_id": r["id"],
                "domain": "Forecasting",
                "stage_id": stage_id,
                "stage_or_round": r["round"],
                "test_family": f"{r['round']} ({r['run']})",
                "target_or_task": r["question"],
                "horizon": str(r["horizon"]),
                "asset_universe": register_universe(r["round"]),
                "evaluation_period": str(r["period"]),
                "sample_size_n": clean_num(r.get("n")),
                "model_name": r["candidate"],
                "architecture_family": classify_register_arch(
                    r["candidate"], r["round"]
                ),
                "feature_inputs": r.get("code")
                or f"Historical lag features for {r['question']}",
                "role_or_kind": r["kind"],
                "benchmark_comparator": r["simple_rule"],
                "primary_metric_name": m_name,
                "model_metric_value": m_val,
                "benchmark_metric_value": b_val,
                "gain_or_delta": delta,
                "secondary_metrics": "; ".join(sec_parts),
                "raw_p_value": eff_raw_p,
                "holm_corrected_p_value": eff_holm_p,
                "family_size_m": eff_family_m,
                "verdict": verdict,
                "failure_category": fcat,
                "detailed_diagnosis": diag,
                "paper_coverage": register_reference(r),
                "source_artifact_path": src_path,
            }
        )

    return sheet4_rows, master_rows


# ---------------------------------------------------------------------------
# 4. Trading Strategies T1..T7 (Sheet 05 + Master rows)
# ---------------------------------------------------------------------------


def build_trading_strategy_rows() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Extract exhaustive strategy model rows across Strategy Tests 1..7 (Rounds 5..11)."""
    strategy_rows: list[dict[str, Any]] = []
    master_rows: list[dict[str, Any]] = []
    seq = 0

    def add_strategy(
        stage_id: str,
        stest: str,
        sub_fam: str,
        mname: str,
        arch: str,
        inputs: str,
        uses_cal: str,
        role: str,
        universe: str,
        period: str,
        n_obs: int | None,
        bench_name: str,
        metric_name: str,
        val: float | None,
        b_val: float | None,
        late_usd: float | None,
        stats: dict[str, Any] | None,
        max_dd: float | None,
        extra: dict[str, Any] | None,
        trades: float | None,
        dev_usd: float | None,
        raw_p: float | None,
        holm_p: float | None,
        family_m: int | None,
        verdict: str,
        fcat: str,
        diag: str,
        paper_cov: str,
        src: str,
    ) -> None:
        nonlocal seq
        seq += 1
        eid = f"STR-{seq:04d}"
        delta = (val - b_val) if (val is not None and b_val is not None) else None
        unknown = set(stats or {}) - set(STRATEGY_STAT_COLUMNS)
        if unknown:
            raise ValueError(f"Unknown strategy statistic(s): {sorted(unknown)}")
        extra_text = "; ".join(
            f"{k}={fmt_compact(v)}" for k, v in (extra or {}).items() if v is not None
        )
        strategy_rows.append(
            {
                "entry_id": eid,
                "stage_id": stage_id,
                "strategy_test": stest,
                "sub_family": sub_fam,
                "model_name": mname,
                "architecture_family": arch,
                "feature_inputs": inputs,
                "uses_halving_or_rhythm": uses_cal,
                "role_or_kind": role,
                "asset_universe": universe,
                "evaluation_period": period,
                "sample_size_n": clean_num(n_obs),
                "benchmark_comparator": bench_name,
                "primary_metric_name": metric_name,
                "final_wealth_usd_or_score": clean_num(val),
                "benchmark_wealth_usd_or_score": clean_num(b_val),
                "mean_delayed_0_5d_usd": clean_num(late_usd),
                **{c: clean_num((stats or {}).get(c)) for c in STRATEGY_STAT_COLUMNS},
                "max_drawdown_pct": clean_num(
                    None if max_dd is None else 100.0 * max_dd
                ),
                "trades_or_switches": clean_num(trades),
                "development_2016_2019_usd": clean_num(dev_usd),
                "secondary_metrics": extra_text,
                "raw_p_value": clean_p(raw_p),
                "holm_corrected_p_value": clean_p(holm_p),
                "verdict": verdict,
                "failure_category": fcat,
                "detailed_diagnosis": diag,
                "source_artifact_path": src,
            }
        )
        sec = []
        if late_usd is not None:
            sec.append(f"mean_0_5d_delay=${late_usd:,.0f}")
        if max_dd is not None:
            sec.append(f"max_dd={100.0 * max_dd:.1f}%")
        if trades is not None:
            sec.append(f"trades={trades}")
        if dev_usd is not None:
            sec.append(f"dev_2016_19=${dev_usd:,.0f}")
        if extra_text:
            sec.append(extra_text)

        master_rows.append(
            {
                "entry_id": eid,
                "domain": "Trading Strategy",
                "stage_id": stage_id,
                "stage_or_round": stest,
                "test_family": sub_fam,
                "target_or_task": "3-asset allocation (BTC / MSCI World / US T-bills) from $100,000",
                "horizon": "30-day return / daily-to-monthly execution",
                "asset_universe": universe,
                "evaluation_period": period,
                "sample_size_n": clean_num(n_obs),
                "model_name": mname,
                "architecture_family": arch,
                "feature_inputs": inputs,
                "role_or_kind": role,
                "benchmark_comparator": bench_name,
                "primary_metric_name": metric_name,
                "model_metric_value": clean_num(val),
                "benchmark_metric_value": clean_num(b_val),
                "gain_or_delta": clean_num(delta),
                "secondary_metrics": "; ".join(sec),
                "raw_p_value": clean_p(raw_p),
                "holm_corrected_p_value": clean_p(holm_p),
                "family_size_m": family_m,
                "verdict": verdict,
                "failure_category": fcat,
                "detailed_diagnosis": diag,
                "paper_coverage": paper_cov,
                "source_artifact_path": src,
            }
        )

    # --- S08: Strategy Test 1 (round-5-strategy + strategy-correction/causal.json) ---
    r5 = load_json("research/round-5-strategy/results.json")
    sel5 = load_json("research/round-5-strategy/selection.json")
    nocyc5 = load_json("research/round-5-strategy/nocycle.json")
    causal5 = load_json("research/checks/strategy-correction/causal.json")
    p5 = f"{r5['first']} to {r5['last']}"
    btc_hold = float(r5["hold"]["BTC"]["final"])
    btc_label = f"Hold BTC (${btc_hold:,.0f})"
    primary_fixed = causal5["baseline (frozen setting)"]["fixed"]

    for asset, hv in r5["hold"].items():
        add_strategy(
            "S08",
            "Strategy Test 1 — Prices & Halving",
            "Passive Buy-and-Hold Benchmarks",
            f"Hold {asset}",
            "Buy-and-Hold Benchmark",
            "None (constant 100% allocation)",
            "no",
            "benchmark",
            f"{asset} ($100,000 start)",
            p5,
            1753,
            btc_label,
            "final_wealth_usd",
            float(hv["final"]),
            btc_hold,
            None,
            {"cagr": float(hv["cagr"]), "annual_volatility": float(hv["vol"])},
            float(hv["maxfall"]),
            None,
            0,
            None,
            None,
            None,
            None,
            "BENCHMARK",
            FT_NONE,
            f"Passive buy-and-hold {asset}: $100,000 -> ${hv['final']:,.2f} (CAGR={100 * hv['cagr']:.1f}%, max drawdown={100 * hv['maxfall']:.1f}%).",
            "STRATEGIES.md Table 1",
            "research/round-5-strategy/results.json",
        )

    for k, fv in r5["family"].items():
        arch, finp = T1_MODELS.get(k, ("Strategy Family", k))
        has_cal = "halving_exact_leaked" if k in T1_HALVING else "no"
        is_prim = k == "PRIMARY"
        shift_p = fv.get("luck_p")
        if is_prim:
            verdict = "FAILED"
            fcat = FT_LOOKAHEAD
            role = "primary_test"
            diag = (
                f"Predeclared PRIMARY baseline ({fv.get('setting')}): $100k -> ${fv['final']:,.0f} before halving-leakage fix "
                f"(${primary_fixed['final']:,.0f} after causal fix); shift p={shift_p:.4f} ({primary_fixed['luck']:.4f} after the fix), "
                f"block-bootstrap p vs. BTC={fv['vs_btc']['p']:.4f}: not significant at 5%, and the first run used future halving dates."
            )
        else:
            verdict = (
                "INVALIDATED_BIAS"
                if k in T1_HALVING and float(fv["final"]) > btc_hold
                else "EXPLORATORY_ONLY"
            )
            fcat = FT_LOOKAHEAD if k in T1_HALVING else FT_NONTRANSFER
            role = "family_selected"
            diag = (
                f"2016-2019 selected setting for family '{k}' ({fv.get('setting')}): $100k -> ${fv['final']:,.0f} "
                f"(vs. BTC ${btc_hold:,.0f}, max drawdown={100 * fv['maxfall']:.1f}%, trades={fv['trades']})."
            )
        add_strategy(
            "S08",
            "Strategy Test 1 — Prices & Halving",
            "2016-2019 Selected Family Leaders",
            f"T1 Family: {k}",
            arch,
            finp,
            has_cal,
            role,
            "BTC / MSCI World / US T-bills",
            p5,
            1753,
            btc_label,
            "final_wealth_usd",
            float(fv["final"]),
            btc_hold,
            None,
            {"cagr": float(fv["cagr"]), "annual_volatility": float(fv["vol"])},
            float(fv["maxfall"]),
            None,
            int(fv["trades"]),
            None,
            shift_p,
            None,
            1 if is_prim else None,
            verdict,
            fcat,
            diag,
            "STRATEGIES.md Table 3",
            "research/round-5-strategy/results.json",
        )

    hs = r5["hindsight"]
    add_strategy(
        "S08",
        "Strategy Test 1 — Prices & Halving",
        "Post-Hoc Hindsight Best-of-231",
        f"T1 Hindsight Best ({hs['setting']})",
        "Gradient-boosted trees (post-hoc pick)",
        "All price, risk, and leaked exact halving inputs",
        "halving_exact_leaked",
        "posthoc_hindsight",
        "BTC / MSCI World / US T-bills",
        p5,
        1753,
        btc_label,
        "final_wealth_usd",
        float(hs["final"]),
        btc_hold,
        None,
        {"cagr": float(hs["cagr"]), "annual_volatility": float(hs["vol"])},
        float(hs["maxfall"]),
        None,
        int(hs["trades"]),
        None,
        float(hs["luck_p"]),
        float(hs["luck_p_max"]),
        231,
        "INVALIDATED_BIAS",
        FT_LOOKAHEAD,
        f"Picked ex-post as best of 231 grid combinations ({hs['setting']}): $100k -> ${hs['final']:,.0f}; suffers both ex-post selection bias over 231 settings and exact-date halving look-ahead.",
        "round-5-strategy/README.md",
        "research/round-5-strategy/results.json",
    )

    for nk, nv in nocyc5.items():
        add_strategy(
            "S08",
            "Strategy Test 1 — Prices & Halving",
            "Cycle-Free Ablation (nocycle.json)",
            f"T1 No-Cycle: {nk}",
            "Cycle-Removed Ablation",
            "Price and risk inputs without halving clock",
            "no",
            "ablation_no_cycle",
            "BTC / MSCI World / US T-bills",
            p5,
            1753,
            btc_label,
            "final_wealth_usd",
            float(nv["final"]),
            btc_hold,
            None,
            {"cagr": nv.get("cagr"), "annual_volatility": nv.get("vol")},
            nv.get("maxfall"),
            None,
            nv.get("trades"),
            None,
            None,
            None,
            None,
            "FAILED"
            if float(nv["final"]) <= btc_hold * (1.0 + 1e-9)
            else "EXPLORATORY_ONLY",
            FT_LOOKAHEAD,
            f"Without the halving clock among the inputs, '{nk}' ended at ${nv['final']:,.0f}, "
            + (
                f"the same as holding BTC (${btc_hold:,.0f}), because it never left Bitcoin."
                if math.isclose(float(nv["final"]), btc_hold, rel_tol=1e-9)
                else f"against ${btc_hold:,.0f} for holding BTC."
            ),
            "round-5-strategy/README.md Table 1",
            "research/round-5-strategy/nocycle.json",
        )

    for ck, modes in causal5.items():
        for mode_key, mode_desc in [
            ("old", "as run, with the future halving date"),
            ("fixed", "every cycle taken as 1,461 days"),
            (
                "live",
                "finished cycles with their true length, the running one as 1,461 days",
            ),
            ("blocks", "rest of the cycle estimated from the missing blocks"),
        ]:
            mv = modes[mode_key]
            late_avg = mean_of(mv.get("late", []))
            v_code = "INVALIDATED_BIAS" if mode_key == "old" else "EXPLORATORY_ONLY"
            add_strategy(
                "S08",
                "Strategy Test 1 — Prices & Halving",
                "Halving Look-Ahead Audit & Repair",
                f"Causal Audit: {ck} [{mode_key}]",
                "Halving-Clock Leakage Repair",
                mode_desc,
                "halving_exact_leaked" if mode_key == "old" else "halving_causal",
                f"leakage_audit_{mode_key}",
                "BTC / MSCI World / US T-bills",
                p5,
                1753,
                btc_label,
                "final_wealth_usd",
                float(mv["final"]),
                btc_hold,
                late_avg,
                None,
                float(mv["fall"]),
                None,
                int(mv["trades"]),
                None,
                float(mv["luck"]),
                None,
                None,
                v_code,
                FT_LOOKAHEAD,
                f"Halving leakage audit '{ck}' ({mode_key} — {mode_desc}): $100k -> ${mv['final']:,.0f}, circular-shift p={mv['luck']:.4f}, days changed vs. leaked={mv['days_changed']}.",
                "STRATEGIES.md Table 2; checks/strategy-correction/README.md",
                "research/checks/strategy-correction/causal.json",
            )

    for gkey, gv in r5["all"].items():
        fam_prefix = gkey.split(" | ")[0]
        arch, finp = T1_MODELS.get(fam_prefix, ("Grid Strategy", fam_prefix))
        dev_val = sel5["final"].get(gkey)
        has_cal = "halving_exact_leaked" if fam_prefix in T1_HALVING else "no"
        fcat_g = FT_LOOKAHEAD if fam_prefix in T1_HALVING else FT_HOLM
        add_strategy(
            "S08",
            "Strategy Test 1 — Prices & Halving",
            "Full 231-Setting Hyperparameter Grid",
            f"Grid: {gkey}",
            arch,
            f"{finp} ({gkey})",
            has_cal,
            "grid_candidate",
            "BTC / MSCI World / US T-bills",
            p5,
            1753,
            btc_label,
            "final_wealth_usd",
            float(gv["final"]),
            btc_hold,
            None,
            {"cagr": float(gv["cagr"]), "annual_volatility": float(gv["vol"])},
            float(gv["maxfall"]),
            None,
            int(gv["trades"]),
            float(dev_val) if dev_val is not None else None,
            None,
            None,
            231,
            "EXPLORATORY_ONLY",
            fcat_g,
            f"Grid candidate '{gkey}': 2016-2019 dev=${dev_val:,.0f} -> 2020-2026 test=${gv['final']:,.0f} (CAGR={100 * gv['cagr']:.1f}%, max_dd={100 * gv['maxfall']:.1f}%, trades={gv['trades']}).",
            "round-5-strategy/selection.json & results.json",
            "research/round-5-strategy/results.json",
        )

    # --- S09: Strategy Test 2 — Economic Data (round-6-strategy) ---
    r6_full = load_json("research/round-6-strategy/results6.json")
    r6_planned = r6_full["results"]
    r6_look = r6_full["lookahead"]
    w2 = load_json("research/round-6-strategy/wave2.json")

    for mk, mv in r6_planned.items():
        wv = w2.get(mk, {})
        late_avg = mean_of(wv.get("late", []))
        look_err = r6_look.get(mk, 0)
        base_name = mk.removeprefix("BAG ")
        has_cal = base_name.endswith(
            STRATEGY_NAMES.HALVING_2
        ) and not base_name.endswith("no cal")
        is_main = mk in ("NO CALENDAR", "WITH CALENDAR")
        holm_p = float(mv["holm"])
        raw_p = float(mv["luck"])
        if is_main:
            verdict = "FAILED"
            fcat = FT_DILUTION
            role = "primary_test"
        elif holm_p < 0.05 and has_cal:
            verdict = "INVALIDATED_BIAS"
            fcat = FT_LOOKAHEAD
            role = "planned_family_member"
        elif raw_p < 0.05 and holm_p >= 0.05:
            verdict = "FAILED_AFTER_HOLM"
            fcat = FT_HOLM
            role = "planned_family_member"
        else:
            verdict = "FAILED" if holm_p >= 0.05 else "PASSED"
            fcat = FT_DILUTION if not has_cal else FT_LOOKAHEAD
            role = "planned_family_member"
        add_strategy(
            "S09",
            "Strategy Test 2 — Economic Data",
            "Planned 26 Macro & On-Chain Models",
            mk,
            strategy_family(STRATEGY_NAMES.MODELS_2[base_name]),
            STRATEGY_NAMES.MODELS_2[base_name],
            "halving_exact_leaked" if has_cal else "no",
            role,
            "BTC / MSCI World / US T-bills",
            p5,
            1753,
            btc_label,
            "final_wealth_usd",
            float(mv["final"]),
            btc_hold,
            late_avg,
            {"cagr": float(mv["cagr"]), "annual_volatility": float(mv["vol"])},
            float(mv["maxfall"]),
            None,
            int(mv["trades"]),
            float(mv["dev"]),
            raw_p,
            holm_p,
            2 if is_main else len(r6_planned) - 2,
            verdict,
            fcat,
            f"Planned T2 model '{mk}': $100k -> ${mv['final']:,.0f} (0-5d delayed mean={money(late_avg)}, 2016-19 dev=${mv['dev']:,.0f}, raw p={raw_p:.4f}, Holm p={holm_p:.4f}, input lookahead diff={look_err})."
            + (" Contains leaked exact halving dates." if has_cal else ""),
            "STRATEGIES.md Table 4",
            "research/round-6-strategy/results6.json",
        )

    for mk, wv in w2.items():
        if mk in r6_planned:
            continue
        base_name = mk.removeprefix("BAG ")
        has_cal = base_name.endswith(
            STRATEGY_NAMES.HALVING_2
        ) and not base_name.endswith("no cal")
        late_avg = mean_of(wv.get("late", []))
        raw_p = float(wv["luck"])
        add_strategy(
            "S09",
            "Strategy Test 2 — Economic Data",
            "Models Added After the Results (16 models)",
            mk,
            strategy_family(STRATEGY_NAMES.MODELS_2[base_name]),
            STRATEGY_NAMES.MODELS_2[base_name]
            + (", mean of nine runs" if mk != base_name else ""),
            "halving_exact_leaked" if has_cal else "no",
            "posthoc_wave2",
            "BTC / MSCI World / US T-bills",
            p5,
            1753,
            btc_label,
            "final_wealth_usd",
            float(wv["final"]),
            btc_hold,
            late_avg,
            {"cagr": float(wv["cagr"]), "annual_volatility": float(wv["vol"])},
            float(wv["maxfall"]),
            None,
            int(wv["trades"]),
            float(wv["dev"]),
            raw_p,
            None,
            None,
            "INVALIDATED_BIAS" if has_cal else "EXPLORATORY_ONLY",
            FT_LOOKAHEAD if has_cal else FT_HOLM,
            f"Post-hoc Wave-2 model '{mk}' designed after seeing Wave-1 results: $100k -> ${wv['final']:,.0f} (0-5d delayed mean={money(late_avg)}, unadjusted shift p={raw_p:.4f}).",
            "STRATEGIES.md Table 5",
            "research/round-6-strategy/wave2.json",
        )

    # --- S10: Strategy Test 3 — Indicators, Fine-Tuned Networks & Coins (round-7-strategy) ---
    r7 = load_json("research/round-7-strategy/results7.json")
    ind7 = load_json("research/round-7-strategy/ind7.json")
    rb7 = load_json("research/round-7-strategy/resultsb.json")["waveb"]
    held7 = {
        c: float(next(iter(v.values()))["final"])
        / float(next(iter(v.values()))["factor"])
        for c, v in r7.items()
    }

    # PLAN.txt of this test names two primary models on Bitcoin with Holm over two.
    holm7 = holm_adjust(
        {k: float(r7["btc"][k]["luck"]) for k in ("RELIABLE", "NET keeps learning")}
    )

    for coin, c_label in [
        ("btc", "Bitcoin (BTC)"),
        ("eth", "Ether (ETH)"),
        ("ltc", "Litecoin (LTC)"),
    ]:
        iv = ind7[coin]
        add_strategy(
            "S10",
            "Strategy Test 3 — Indicators, Fine-Tuned Nets & Coins",
            "Reliable-Sign Indicator Count vs. Chance",
            f"Sign-consistent indicators ({coin.upper()})",
            "Sign-Stability Screen Across Sub-Periods",
            f"{iv['of']} candidate macro/on-chain/market indicators",
            "no",
            "indicator_count_vs_chance",
            c_label,
            "2012 to 2026 sub-periods",
            int(iv["of"]),
            f"Chance mean ({iv['chance_mean']:.2f}, 95th pct={iv['chance95']})",
            "reliable_indicator_count",
            float(iv["reliable"]),
            float(iv["chance_mean"]),
            None,
            None,
            None,
            None,
            None,
            None,
            float(iv["p"]),
            None,
            None,
            "FAILED",
            FT_HOLM,
            f"On {c_label}, {iv['reliable']}/{iv['of']} indicators kept consistent sign across sub-periods vs. {iv['chance_mean']:.2f} expected by chance (95% null={iv['chance95']}, p={iv['p']:.4f}): no more than noise.",
            "round-7-strategy/README.md Section 2",
            "research/round-7-strategy/ind7.json",
        )

    for coin, models_dict in r7.items():
        c_hold = held7[coin]
        for mk, mv in models_dict.items():
            is_main = coin == "btc" and mk in ("RELIABLE", "NET keeps learning")
            late_avg = mean_of(mv.get("late", []))
            raw_p = float(mv["luck"])
            max_p = float(mv.get("luck_max", raw_p))
            words7 = STRATEGY_NAMES.MODELS_3[mk]
            arch = strategy_family(words7)
            uses_r = (
                "price_rhythm"
                if "rhythm" in words7 and "without rhythm" not in words7
                else "no"
            )
            if is_main:
                verdict = "FAILED"
                role = "primary_test"
                fcat = FT_DILUTION if "NET" in mk else FT_NONTRANSFER
            else:
                verdict = "EXPLORATORY_ONLY"
                role = "planned_coin_or_ablation"
                fcat = (
                    FT_FRICTION
                    if (late_avg is not None and late_avg < 0.7 * float(mv["final"]))
                    else FT_DILUTION
                )
            add_strategy(
                "S10",
                "Strategy Test 3 — Indicators, Fine-Tuned Nets & Coins",
                f"Wave-A Indicator & Neural Models ({coin.upper()})",
                f"{mk} [{coin.upper()}]",
                arch,
                words7,
                uses_r,
                role,
                f"{COIN_LABELS[coin]} / MSCI World / T-bills",
                p5,
                1753,
                f"Hold {coin.upper()} (${c_hold:,.0f})",
                "final_wealth_usd",
                float(mv["final"]),
                c_hold,
                late_avg,
                {"cagr": float(mv["cagr"]), "annual_volatility": float(mv["vol"])},
                float(mv["maxfall"]),
                None,
                int(mv["trades"]),
                None,
                raw_p,
                holm7[mk] if is_main else None,
                2 if is_main else None,
                verdict,
                fcat,
                f"T3 '{mk}' on {coin.upper()}: $100k -> ${mv['final']:,.0f} ({mv['factor']:.2f}x hold, 0-5d delay mean={money(late_avg)}, shift p={raw_p:.4f}, p against the best of all models={max_p:.4f}"
                + (
                    f", Holm p over the two primary models={holm7[mk]:.4f})."
                    if is_main
                    else ")."
                ),
                "STRATEGIES.md Table 6",
                "research/round-7-strategy/results7.json",
            )

    for mk, coin_map in rb7.items():
        for coin, mv in coin_map.items():
            c_hold = held7[coin]
            late_avg = mean_of(mv.get("late", []))
            raw_p = float(mv["luck"])
            add_strategy(
                "S10",
                "Strategy Test 3 — Indicators, Fine-Tuned Nets & Coins",
                f"Wave-B Post-Hoc Multi-Coin Models ({coin.upper()})",
                f"Wave-B {mk} [{coin.upper()}]",
                strategy_family(STRATEGY_NAMES.MODELS_3[mk]),
                STRATEGY_NAMES.MODELS_3[mk],
                "price_rhythm" if "rhythm" in STRATEGY_NAMES.MODELS_3[mk] else "no",
                "posthoc_wave_b",
                f"{COIN_LABELS[coin]} / MSCI World / T-bills",
                p5,
                1753,
                f"Hold {coin.upper()} (${c_hold:,.0f})",
                "final_wealth_usd",
                float(mv["final"]),
                c_hold,
                late_avg,
                None,
                float(mv["fall"]),
                None,
                int(mv["trades"]),
                None,
                raw_p,
                None,
                None,
                "EXPLORATORY_ONLY",
                FT_NONTRANSFER,
                f"Post-hoc Wave-B '{mk}' on {coin.upper()}: $100k -> ${mv['final']:,.0f} (0-5d delay mean={money(late_avg)}, unadjusted shift p={raw_p:.4f}); coins co-moved strongly in 2022 and 2025-2026.",
                "STRATEGIES.md Table 7",
                "research/round-7-strategy/resultsb.json",
            )

    # --- S11: Strategy Test 4 — Daily Calls vs. Chance & Crude Rules (round-8-strategy) ---
    c8 = load_json("research/round-8-strategy/chance8.json")
    d8 = load_json("research/round-8-strategy/daily8.json")
    rules8 = load_json("research/round-8-strategy/rules8.json")
    comb8 = load_json("research/round-8-strategy/comb8.json")
    comb8b = load_json("research/round-8-strategy/comb8b.json")
    swing8 = load_json("research/round-8-strategy/swing8.json")
    p8 = f"{d8['first']} to {d8['last']}"

    add_strategy(
        "S11",
        "Strategy Test 4 — Unweighted Daily Calls & Crude Rules",
        "Unweighted Daily Call Accuracy vs. Chance",
        "Always call Bitcoin (constant benchmark)",
        "Constant Call Benchmark",
        "None",
        "no",
        "benchmark",
        "BTC / MSCI World / US T-bills",
        p8,
        int(d8["days"]),
        "Circular-shift chance baseline",
        "daily_hit_rate",
        float(c8["always_bitcoin"]["hit"]),
        float(c8["always_bitcoin"]["hit"]),
        None,
        {"daily_hit_rate": float(c8["always_bitcoin"]["hit"])},
        None,
        None,
        0,
        None,
        None,
        None,
        None,
        "BENCHMARK",
        FT_NONE,
        f"Always calling Bitcoin was right on {100 * c8['always_bitcoin']['hit']:.2f}% of {d8['days']} trading days (mean 30d edge={c8['always_bitcoin']['advantage']:.2f} pts).",
        paper_ref("sec-chance"),
        "research/round-8-strategy/chance8.json",
    )

    # The plan corrects over the eleven models it fixed in advance. The two crude rules and
    # the very small network of the second wave were added to the table for comparison.
    added8 = {
        "Halving clock (crude rule)",
        "Price above its 200-day average (crude rule)",
        "Rhythm + very small network",
    }
    planned8 = [k for k in c8["models"] if k not in added8]
    holm8 = holm_adjust({k: float(c8["models"][k]["p_hit"]) for k in planned8})

    for mk, mv in c8["models"].items():
        is_planned = mk in holm8
        add_strategy(
            "S11",
            "Strategy Test 4 — Unweighted Daily Calls & Crude Rules",
            "Unweighted Daily Call Accuracy vs. Chance",
            f"Daily-Call Test: {mk}",
            "Evaluated Strategy Call Sequence",
            mk,
            "price_rhythm"
            if "rhythm" in mk.lower()
            else ("halving" if "halving" in mk.lower() else "no"),
            "primary_test" if is_planned else "added_comparator",
            "BTC / MSCI World / US T-bills",
            p8,
            int(mv["days"]),
            f"Circular-shift null (hit={100 * mv['chance_hit']:.1f}%)",
            "daily_hit_rate",
            float(mv["hit"]),
            float(mv["chance_hit"]),
            None,
            {"daily_hit_rate": float(mv["hit"])},
            None,
            {
                "final_wealth_usd": float(mv["final"]),
                "share_of_falls_spent_out": float(mv["out_in_falls"]),
            },
            None,
            None,
            float(mv["p_hit"]),
            holm8.get(mk),
            len(planned8) if is_planned else None,
            "FAILED",
            FT_NONTRANSFER,
            f"Unweighted daily calls for '{mk}': hit rate={100 * mv['hit']:.2f}% vs. circular-shift chance={100 * mv['chance_hit']:.2f}% (p_hit={mv['p_hit']:.4f}, p_advantage={mv['p_advantage']:.4f}, end=${mv['final']:,.0f})"
            + (
                f"; Holm p over eleven planned models={holm8[mk]:.4f}: not reliably better than chance."
                if is_planned
                else "; shown for comparison, outside the corrected family."
            ),
            paper_ref("sec-chance"),
            "research/round-8-strategy/chance8.json",
        )

    for rk, rv in rules8["rules"].items():
        grid_vals = [float(x) for x in rv.get("grid", {}).values()]
        delayed8 = mean_of(rv.get("later"))
        usual_setting = rv.get("usual", "parameter-free allocation/DCA")
        n_changes = rv.get("changes", 0)
        is_bench_rule = rk == "Halving clock" or "usual" not in rv
        add_strategy(
            "S11",
            "Strategy Test 4 — Unweighted Daily Calls & Crude Rules",
            "20 Crude Technical & Calendar Rules (rules8.json)",
            f"Crude Rule: {rk}",
            "Zero-Training Heuristic / Calendar / DCA Rule",
            f"Usual setting={usual_setting}",
            "halving_calendar" if "Halving" in rk else "no",
            "benchmark" if is_bench_rule else "crude_rule_comparator",
            "BTC / US T-bills or MSCI World",
            p5,
            1753,
            f"Hold BTC (${rules8['bitcoin']:,.0f})",
            "final_wealth_usd",
            float(rv["final"]),
            float(rules8["bitcoin"]),
            delayed8,
            {"daily_hit_rate": rv.get("hit")},
            float(rv["fall"]),
            {
                "settings_tried": len(grid_vals),
                "settings_low_usd": min(grid_vals),
                "settings_median_usd": statistics.median(grid_vals),
                "settings_high_usd": max(grid_vals),
            }
            if grid_vals
            else None,
            int(n_changes),
            None,
            rv.get("p_hit"),
            None,
            None,
            "BENCHMARK" if is_bench_rule else "EXPLORATORY_ONLY",
            FT_LOOKAHEAD if rk == "Halving clock" else FT_NONE,
            f"Model-free crude rule '{rk}' (setting={usual_setting}): $100k -> ${rv['final']:,.0f} ({n_changes} switches, max_dd={100 * rv['fall']:.1f}%"
            + (
                f", other settings ${min(grid_vals):,.0f} to ${max(grid_vals):,.0f})."
                if len(grid_vals) > 1
                else ")."
            ),
            paper_ref("sec-crude"),
            "research/round-8-strategy/rules8.json",
        )

    rhythm_base_usd = float(comb8["models"]["RHYTHM"]["final"])
    for ck, cv in comb8["models"].items():
        runs_text = (
            ""
            if ck == "RHYTHM"
            else f"runs beating rhythm alone={cv['runs_better_than_rhythm']}/9, "
        )
        add_strategy(
            "S11",
            "Strategy Test 4 — Unweighted Daily Calls & Crude Rules",
            "Rhythm + Neural Combination Architectures (comb8.json)",
            f"{ck}: {cv['name']}",
            "Rhythm-Neural Hybrid Architecture",
            cv["name"],
            "price_rhythm",
            "control" if ck == "RHYTHM" else "neural_combination_test",
            "BTC / MSCI World / US T-bills",
            p8,
            int(cv["days"]),
            f"Learned 4-year rhythm alone (${rhythm_base_usd:,.0f})",
            "final_wealth_usd",
            float(cv["final"]),
            rhythm_base_usd,
            float(cv["mean_later"]),
            {"daily_hit_rate": float(cv["hit"])},
            float(cv["fall"]),
            None,
            int(cv["changes"]),
            None,
            float(cv["p_hit"]),
            None,
            None,
            "CONTROL" if ck == "RHYTHM" else "FAILED",
            FT_NONE if ck == "RHYTHM" else FT_DILUTION,
            f"Combination '{ck}' ({cv['name']}): $100k -> ${cv['final']:,.0f} (0-5d delay mean=${cv['mean_later']:,.0f}, {runs_text}p_hit={cv['p_hit']:.4f}).",
            "round-8-strategy/README.md Section 1",
            "research/round-8-strategy/comb8.json",
        )

    for ck in ("TRUST", "SMALL REST"):
        cv = comb8b[ck]
        add_strategy(
            "S11",
            "Strategy Test 4 — Unweighted Daily Calls & Crude Rules",
            "Wave-2 Rhythm + Small Neural Hybrids (comb8b.json)",
            f"{ck}: {cv['name']}",
            "Small Trust-Weighted Rhythm-Neural Hybrid",
            cv["name"],
            "price_rhythm",
            "posthoc_neural_combination",
            "BTC / MSCI World / US T-bills",
            p8,
            int(cv["days"]),
            f"Learned 4-year rhythm alone (${rhythm_base_usd:,.0f})",
            "final_wealth_usd",
            float(cv["final"]),
            rhythm_base_usd,
            float(cv["mean_later"]),
            {"daily_hit_rate": float(cv["hit"])},
            float(cv["fall"]),
            None,
            int(cv["changes"]),
            None,
            float(cv["p_hit"]),
            None,
            None,
            "FAILED",
            FT_DILUTION,
            f"Second-wave hybrid '{ck}' ({cv['name']}): $100k -> ${cv['final']:,.0f} (0-5d delay mean=${cv['mean_later']:,.0f}, runs beating rhythm={cv['runs_better_than_rhythm']}/9, p_hit={cv['p_hit']:.4f}).",
            "round-8-strategy/README.md Section 1",
            "research/round-8-strategy/comb8b.json",
        )

    for sk, sv in swing8.items():
        add_strategy(
            "S11",
            "Strategy Test 4 — Unweighted Daily Calls & Crude Rules",
            "31 Round-4/5 Swing Forecasters as Trading Filters (swing8.json)",
            f"Swing Filter: {sk}",
            "Volatility-Overlay Trading Rule",
            f"Round 4/5 swing forecaster '{sk}'",
            "price_rhythm",
            "swing_overlay_check",
            "BTC / MSCI World / US T-bills",
            p5,
            1753,
            f"Learned rhythm alone (${rhythm_base_usd:,.0f})",
            "final_wealth_usd",
            float(sv["rhythm"]),
            rhythm_base_usd,
            None,
            None,
            None,
            {
                "with_stress_usd": float(sv["stress"]),
                "alone_usd": float(sv["alone"]),
                "days_changed": int(sv["rhythm days changed"]),
            },
            None,
            None,
            None,
            None,
            None,
            "EXPLORATORY_ONLY",
            FT_FRICTION,
            f"Swing filter '{sk}': with rhythm=${sv['rhythm']:,.0f} ({sv['rhythm days changed']} days changed), with stress=${sv['stress']:,.0f}, alone=${sv['alone']:,.0f}, complete={sv['complete']}; the round README warns that one factor chosen differently changed these values by up to $0.6 million.",
            "round-8-strategy/README.md Section 2",
            "research/round-8-strategy/swing8.json",
        )

    # --- S12: Strategy Test 5 — Dollar-Weighted Value & 98-Market Bubble Net (round-9-strategy) ---
    chimps9 = load_json("research/round-9-strategy/chimps9.json")
    eval9 = load_json("research/round-9-strategy/eval9.json")
    coins9 = load_json("research/round-9-strategy/coins9.json")

    all_r9_names = list(dict.fromkeys([*eval9["value"].keys(), *chimps9.keys()]))
    for mk in all_r9_names:
        ev = eval9["value"].get(mk, {})
        cv = chimps9.get(mk, {})
        fin_usd = ev.get("final")
        doublings_btc = ev.get("doublings_vs_bitcoin", cv.get("strategy"))
        beats_c = ev.get("beats_chimps", cv.get("beats"))
        raw_p = ev.get(
            "p_chimp", (1.0 - float(beats_c)) if beats_c is not None else None
        )
        holm_p = cv.get("holm")
        is_tested_17 = holm_p is not None
        uses_cal = (
            "halving_calendar"
            if "halving" in mk.lower() or "clock" in mk.lower()
            else ("price_rhythm" if "rhythm" in mk.lower() else "no")
        )
        if is_tested_17:
            role = "primary_test"
            if float(holm_p) < 0.05:
                verdict = "PASSED"
                fcat = FT_NONE
            elif raw_p is not None and float(raw_p) < 0.05:
                verdict = "FAILED_AFTER_HOLM"
                fcat = FT_HOLM
            else:
                verdict = "FAILED"
                fcat = FT_HOLM
        else:
            role = "benchmark_or_posthoc"
            verdict = "BENCHMARK" if "clock" in mk.lower() else "EXPLORATORY_ONLY"
            fcat = FT_LOOKAHEAD if "clock" in mk.lower() else FT_NONE

        add_strategy(
            "S12",
            "Strategy Test 5 — Dollar-Weighted Value & 98-Market Bubble Net",
            "Dollar-Weighted Value vs. 10,000 Random Strategies",
            mk,
            "98-Market Bubble Net + Rhythm"
            if "bubble" in mk.lower()
            else "Evaluated Multi-Asset Strategy",
            mk,
            uses_cal,
            role,
            "BTC / MSCI World / US T-bills",
            p5,
            1753,
            "10,000 random strategies with the same frequency of changes",
            "final_wealth_usd" if fin_usd is not None else "doublings_vs_bitcoin",
            float(fin_usd) if fin_usd is not None else float(doublings_btc),
            btc_hold if fin_usd is not None else float(cv.get("median", 0.0)),
            None,
            {"fraction_beaten": float(beats_c) if beats_c is not None else None},
            ev.get("fall"),
            {"weighted_hit_rate": ev.get("weighted_hits")},
            ev.get("changes"),
            None,
            raw_p,
            holm_p,
            17 if is_tested_17 else None,
            verdict,
            fcat,
            f"Dollar-weighted evaluation of '{mk}': final=${fin_usd or 0:,.0f}, doublings vs. BTC={doublings_btc:.3f}, beats {100 * (beats_c or 0):.2f}% of random strategies ({p_text('raw p', None if raw_p is None else round(raw_p, 4))}, {'Holm p over 17 models=' + format(holm_p, '.4f') if holm_p is not None else 'outside the corrected family'})."
            + (
                f" All years were known, and the model-free halving clock made ${float(rules8['rules']['Halving clock']['final']):,.0f} in the same window."
                if verdict == "PASSED"
                else ""
            ),
            paper_ref("sec-worth"),
            "research/round-9-strategy/eval9.json; research/round-9-strategy/chimps9.json",
        )

    for coin, cblock in coins9.items():
        c_hold = float(cblock["held"])
        c_start = cblock["start"]
        for mk in (
            "Learned rhythm of Bitcoin",
            "Rhythm of Bitcoin + bubble network",
            "Bubble network alone",
        ):
            mv = cblock[mk]
            add_strategy(
                "S12",
                "Strategy Test 5 — Dollar-Weighted Value & 98-Market Bubble Net",
                "5-Survivor Altcoin Transfer (coins9.json)",
                f"{mk} [{coin.upper()}]",
                "Cross-Coin Transfer Rule",
                mk,
                "price_rhythm" if "rhythm" in mk.lower() else "no",
                "coin_transfer_check",
                f"{COIN_LABELS.get(coin, coin.upper())} (from {c_start})",
                f"{c_start} to 2026-12-23",
                None,
                f"Hold {coin.upper()} (${c_hold:,.0f})",
                "final_wealth_usd",
                float(mv["final"]),
                c_hold,
                float(mv["mean_factor"]) * c_hold,
                None,
                None,
                None,
                int(mv["changes"]),
                None,
                float(mv["p_itself"]),
                None,
                None,
                "EXPLORATORY_ONLY",
                FT_SURVIVOR,
                f"Transfer of '{mk}' to surviving coin {coin.upper()}: $100k -> ${mv['final']:,.0f} ({mv['factor']:.2f}x hold, 0-5d delay factor={mv['mean_factor']:.2f}x, shift p={mv['p_itself']:.4f}); conditioned on 5 large surviving coins.",
                paper_ref("sec-other-coins"),
                "research/round-9-strategy/coins9.json",
            )

    # --- S13: Strategy Test 6 — Joint Alarm & 98 Global Markets (round-10-strategy) ---
    j10 = load_json("research/round-10-strategy/joint10.json")
    s10 = load_json("research/round-10-strategy/skill10.json")
    g10 = load_json("research/round-10-strategy/general10.json")

    joint = j10["models"]["Either alarm"]
    runs_better = int(joint["better_than_leading_mean"])
    leading_usd = float(eval9["value"]["Rhythm + bubble network"]["final"])
    joint_met = runs_better >= 8
    add_strategy(
        "S13",
        "Strategy Test 6 — Joint Alarm & 98 Global Markets",
        "Joint Alarm, Criterion of the Plan (joint10.json)",
        "Either alarm (joint model), primary criterion",
        "Disjunctive Dual-Alarm Rule (Rhythm+Bubble OR Market Stress)",
        "4-year rhythm + 98-market bubble net + bank/bond/VIX stress",
        "price_rhythm",
        "primary_test",
        "BTC / MSCI World / US T-bills",
        p5,
        1753,
        "Leading model (rhythm + bubble network)",
        "final_wealth_usd",
        float(joint["later"][0]),
        leading_usd,
        float(joint["mean_later"]),
        None,
        float(j10["value"]["Either alarm"]["fall"]),
        {"training_runs_better_of_9": runs_better},
        int(j10["value"]["Either alarm"]["changes"]),
        None,
        None,
        None,
        None,
        "PASSED" if joint_met else "FAILED",
        FT_NONE if joint_met else FT_NONTRANSFER,
        f"The plan calls the joint model better if its mean over trades 0 to 5 days late is higher in at least 8 of 9 training runs; it was in {runs_better} of 9. "
        f"The years were known, so this is no proof: the gain is not significant against shifted calls (p={j10['gain']['against the leading model']['p']:.4f}) and comes almost entirely from 2021.",
        paper_ref("sec-joint-result"),
        "research/round-10-strategy/joint10.json",
    )

    for gk, gv in j10["gain"].items():
        add_strategy(
            "S13",
            "Strategy Test 6 — Joint Alarm & 98 Global Markets",
            "Joint Alarm Incremental Gain Tests (joint10.json)",
            f"Either alarm (joint model) {gk}",
            "Disjunctive Dual-Alarm Rule (Rhythm+Bubble OR Market Stress)",
            "4-year rhythm + 98-market bubble net + bank/bond/VIX stress",
            "price_rhythm",
            "joint_shift_test",
            "BTC / MSCI World / US T-bills",
            p5,
            int(gv["days"]),
            gk.removeprefix("against "),
            "incremental_doublings",
            float(gv["doublings"]),
            0.0,
            float(j10["models"]["Either alarm"]["mean_later"]),
            None,
            float(j10["value"]["Either alarm"]["fall"]),
            None,
            int(j10["value"]["Either alarm"]["changes"]),
            None,
            float(gv["p"]),
            None,
            None,
            "FAILED",
            FT_NONTRANSFER,
            f"Joint alarm ('Either alarm') incremental gain {gk}: {gv['doublings']:+.3f} doublings across {gv['days']} differing days, not significant against shifted calls (p={gv['p']:.4f}).",
            paper_ref("sec-joint-result"),
            "research/round-10-strategy/joint10.json",
        )

    for vk, vv in g10["versions"].items():
        is_joint = vk == "either"
        add_strategy(
            "S13",
            "Strategy Test 6 — Joint Alarm & 98 Global Markets",
            "98-Market Out-of-Sample Generalization (general10.json)",
            f"98-Market Transfer: {vk} alarm",
            "Cross-Asset Alarm Generalization",
            f"Alarm component '{vk}' tested across 98 equity, fund, FX, and commodity markets",
            "no",
            "blind_generalization_test" if is_joint else "generalization_component",
            "98 Global Markets (equities, funds, FX, commodities)",
            f"{g10['first']} to {g10['last']}",
            int(vv["of"]),
            "Buy-and-hold & circularly shifted calls on each market",
            "median_doublings_vs_hold",
            float(vv["median_doublings"]),
            0.0,
            None,
            {
                "fraction_beaten": float(vv["better"]) / float(vv["of"]),
                "mean_risky_share": 1.0 - float(vv["out_share"]),
            },
            float(vv["fall"]),
            None,
            None,
            None,
            float(vv["p"]),
            None,
            None,
            "FAILED",
            FT_NONTRANSFER,
            f"Out-of-sample transfer of '{vk}' alarm across 98 global markets: beat holding on only {vv['better']}/{vv['of']} markets (median={vv['median_doublings']:+.3f} doublings, mean={vv['mean_doublings']:+.3f}, shift p={vv['p']:.4f}).",
            paper_ref("sec-general"),
            "research/round-10-strategy/general10.json",
        )

    for mk, mv in j10["models"].items():
        val_blk = j10["value"].get(mk, {})
        fin_v = float(mv["later"][0])
        is_survivor_coin = mk in ("Basket", "Best coin")
        add_strategy(
            "S13",
            "Strategy Test 6 — Joint Alarm & 98 Global Markets",
            "Joint & Multi-Coin Strategy Variants (joint10.json)",
            f"T6 Variant: {mk}",
            "Disjunctive Alarm / Multi-Coin Allocation",
            mk,
            "price_rhythm",
            "exploratory_variant",
            "5 Surviving Coins"
            if is_survivor_coin
            else "BTC / MSCI World / US T-bills",
            p5,
            1753,
            btc_label,
            "final_wealth_usd",
            fin_v,
            btc_hold,
            float(mv["mean_later"]),
            {"fraction_beaten": val_blk.get("beats_chimps")},
            val_blk.get("fall"),
            None,
            val_blk.get("changes"),
            None,
            val_blk.get("p_itself"),
            None,
            None,
            "INVALIDATED_BIAS" if is_survivor_coin else "EXPLORATORY_ONLY",
            FT_SURVIVOR if is_survivor_coin else FT_NONTRANSFER,
            f"T6 variant '{mk}': $100k -> ${fin_v:,.0f} (0-5d delayed mean=${mv['mean_later']:,.0f})"
            + (
                "; conditioned on 5 surviving large-cap coins (the survivorship audit of Strategy Test 7 repeats it with all coins)."
                if is_survivor_coin
                else "; built on years that were known."
            ),
            paper_ref("sec-joint-result", "sec-coins-decision"),
            "research/round-10-strategy/joint10.json",
        )

    for mk, ev in j10["early"].items():
        add_strategy(
            "S13",
            "Strategy Test 6 — Joint Alarm & 98 Global Markets",
            "Pre-2020 Early-Period Check (2016-2019)",
            f"2016-2019 Check: {mk}",
            "Pre-2020 Historical Back-Check",
            mk,
            "price_rhythm"
            if "rhythm" in mk.lower()
            or "leading" in mk.lower()
            or "either" in mk.lower()
            else "no",
            "early_period_check",
            "BTC / MSCI World / US T-bills",
            "2016-01-04 to 2019-12-31",
            None,
            f"Hold BTC 2016-2019 (${ev['held']:,.0f})",
            "final_wealth_usd",
            float(ev["final"]),
            float(ev["held"]),
            mean_of(ev.get("late", [])),
            {"fraction_beaten": float(ev["beats_chimps"])},
            float(ev["fall"]),
            None,
            int(ev["changes"]),
            None,
            float(ev["p_itself"]),
            None,
            None,
            "EXPLORATORY_ONLY",
            FT_HOLM if float(ev["p_itself"]) >= 0.05 else FT_NONE,
            f"2016-2019 check of '{mk}': $100k -> ${ev['final']:,.0f} vs. Hold BTC ${ev['held']:,.0f} (shift p={ev['p_itself']:.4f}, max_dd={100 * ev['fall']:.1f}% vs. {100 * ev['fall_held']:.1f}%).",
            paper_ref("sec-general"),
            "research/round-10-strategy/joint10.json",
        )

    for coin, cb in j10["coins"].items():
        c_hold = float(cb["held"])
        add_strategy(
            "S13",
            "Strategy Test 6 — Joint Alarm & 98 Global Markets",
            "Joint Alarm on 5 Surviving Altcoins (joint10.json['coins'])",
            f"Either alarm vs. Leading model [{coin.upper()}]",
            "Cross-Coin Disjunctive Dual-Alarm Transfer",
            "Bitcoin 4-year rhythm + 98-market bubble net + market stress",
            "price_rhythm",
            "coin_transfer_check",
            f"{COIN_LABELS.get(coin, coin.upper())} (from {cb['start']})",
            f"{cb['start']} to 2026-12-23",
            None,
            f"Hold {coin.upper()} (${c_hold:,.0f}; leading={cb['leading']:.2f}x)",
            "final_wealth_usd",
            float(cb["either"]) * c_hold,
            c_hold,
            float(cb["either_late"]) * c_hold,
            None,
            None,
            None,
            None,
            None,
            float(cb["p"]),
            None,
            None,
            "EXPLORATORY_ONLY",
            FT_SURVIVOR,
            f"Joint alarm on surviving coin {coin.upper()}: either={cb['either']:.2f}x hold (${cb['either'] * c_hold:,.0f}, 0-5d delay={cb['either_late']:.2f}x) vs. leading={cb['leading']:.2f}x (shift p={cb['p']:.4f}); subject to 5-survivor selection bias.",
            paper_ref("sec-other-coins"),
            "research/round-10-strategy/joint10.json",
        )

    for sk, sv in s10["skill"].items():
        add_strategy(
            "S13",
            "Strategy Test 6 — Joint Alarm & 98 Global Markets",
            "Synthetic Forecaster Skill Power Curve (skill10.json)",
            f"Synthetic Forecaster (skill={sk})",
            "Monte Carlo Power / Horizon Calibration",
            f"Synthetic correlation/skill parameter={sk}",
            "no",
            "synthetic_power_calibration",
            "BTC / MSCI World / US T-bills",
            f"{s10['window'][0]} to {s10['window'][1]}",
            1734,
            "Hold BTC (0.0 doublings)",
            "median_doublings_vs_hold",
            float(sv["median"]),
            0.0,
            None,
            {"fraction_beaten": float(sv["beats_holding"])},
            float(sv["fall"]),
            {"share_proven_at_5pct": float(sv["proven"])},
            float(sv["changes"]),
            None,
            None,
            None,
            None,
            "EXPLORATORY_ONLY",
            FT_NONE,
            f"Synthetic forecaster with skill={sk}: median={sv['median']:+.3f} doublings [p05={sv['low']:+.2f}, p95={sv['high']:+.2f}], beats holding={100 * sv['beats_holding']:.1f}%, proven at 5%={100 * sv['proven']:.1f}%, months needed={num_text(sv['months'])}.",
            paper_ref("sec-skill"),
            "research/round-10-strategy/skill10.json",
        )

    # --- S14: Strategy Test 7 — Rhythm-Free Crash Alarm & 483/551-Coin Audit (round-11-strategy) ---
    b11 = load_json("research/round-11-strategy/bitcoin11.json")
    e11 = load_json("research/round-11-strategy/eval11.json")
    f11 = load_json("research/round-11-strategy/fair11.json")
    ended_early = int(f11["coins"]["delisted"])
    counts11 = re.search(
        r"at the end: (\d+) ever since 2020: (\d+)",
        (REPO_ROOT / "research/round-11-strategy/fair11.txt").read_text(
            encoding="utf-8"
        ),
    )
    if counts11 is None:
        raise ValueError("fair11.txt no longer states the number of coins")
    n_traded, n_all = (int(x) for x in counts11.groups())

    # Primary 483-coin Storm network tests (detection & protection) + comparators
    swing_c_auc = float(e11["detection"]["Swing only"]["auc"])
    for dk, dv in e11["detection"].items():
        is_prim = dk == "Storm network"
        is_bench = dk == "Swing only"
        raw_p = (
            float(e11["primary"]["detection_p"]) if is_prim else float(dv["p_chance"])
        )
        holm_p = float(e11["primary"]["holm"][0]) if is_prim else None
        add_strategy(
            "S14",
            "Strategy Test 7 — Rhythm-Free Alarm & 483/551-Coin Audit",
            "483-Coin Great-Fall Detection (eval11.json)",
            f"483-Coin Detector: {dk}",
            "Rhythm-Free Price-Shape Neural Net"
            if "Storm" in dk
            else "Volatility / Market Stress Baseline",
            "Normalized trailing price-path shape & volatility without calendar rhythm",
            "no",
            "primary_test"
            if is_prim
            else ("benchmark" if is_bench else "detector_comparator"),
            f"{e11['coins']} Binance coin histories ({e11['cases']:,} cases, {ended_early} ended early)",
            "2019 to 2026 (out-of-sample across 483 coins)",
            int(e11["cases"]),
            f"Swing only (AUC={swing_c_auc:.4f})",
            "roc_auc",
            float(dv["auc"]),
            swing_c_auc,
            None,
            None,
            None,
            None,
            None,
            None,
            raw_p,
            holm_p,
            2 if is_prim else None,
            "FAILED" if is_prim else ("BENCHMARK" if is_bench else "FAILED"),
            FT_NONE if is_bench else FT_DILUTION,
            f"483-coin great-fall detection '{dk}': ROC AUC={dv['auc']:.4f} [95% CI {dv['low']:.3f}, {dv['high']:.3f}], vs. chance p={dv['p_chance']:.4f}"
            + (
                f", vs. Swing only p={e11['primary']['detection_p']:.4f} (Holm p={holm_p:.4f}): rhythm-free price network no better than chance or latest swing."
                if is_prim
                else "."
            ),
            paper_ref("sec-storm"),
            "research/round-11-strategy/eval11.json",
        )

    for pk, pv in e11["protection"].items():
        is_prim = pk == "Storm network"
        raw_p = float(e11["primary"]["protection_p"]) if is_prim else pv.get("p_fall")
        holm_p = float(e11["primary"]["holm"][1]) if is_prim else None
        add_strategy(
            "S14",
            "Strategy Test 7 — Rhythm-Free Alarm & 483/551-Coin Audit",
            "483-Coin Drawdown Protection (eval11.json)",
            f"483-Coin Protection: {pk}",
            "Gradual / Binary De-Risking Rule",
            pk,
            "no",
            "primary_test" if is_prim else "protection_comparator",
            f"{pv['markets']} Binance coin histories ({ended_early} ended early)",
            "2019 to 2026 (out-of-sample across 483 coins)",
            int(pv["markets"]),
            f"Matched constant coin share (fall={100 * pv['fall_constant']:.1f}%)",
            "mean_max_drawdown_fraction",
            float(pv["fall"]),
            float(pv["fall_constant"]),
            None,
            {"mean_risky_share": float(pv["share"])},
            float(pv["fall"]),
            None,
            pv.get("changes"),
            None,
            raw_p,
            holm_p,
            2 if is_prim else None,
            "FAILED" if is_prim else "EXPLORATORY_ONLY",
            FT_SURVIVOR
            if is_prim
            else (
                FT_NONE
                if pv["fall"] > pv["fall_constant"] and pv["p_fall"] < 0.05
                else FT_LATE_PEAK
            ),
            f"483-coin protection '{pk}': mean max fall={100 * pv['fall']:.2f}% vs. constant-share={100 * pv['fall_constant']:.2f}% and held={100 * pv['fall_held']:.2f}% (mean exposure={100 * pv['share']:.1f}%)"
            + (
                f"; failed primary protection test (Holm p={holm_p:.4f}, growth_not_lower={e11['primary']['growth_not_lower']})."
                if is_prim
                else "."
            ),
            paper_ref("sec-storm"),
            "research/round-11-strategy/eval11.json",
        )

    # All 6 survivor-only vs. all-551-coins strategies in fair11.json
    for fk in (
        "Basket, five survivors",
        "Basket, all still traded",
        "Basket, all coins",
        "Best coin, five survivors",
        "Best coin, all still traded",
        "Best coin, all coins",
    ):
        fv = f11[fk]
        fin_v = float(fv["later"][0])
        has_basket_hold = fv.get("held") is not None
        held_v = float(fv["held"]) if has_basket_hold else btc_hold
        bench_label = (
            f"Passive Basket Hold (${held_v:,.2f})"
            if has_basket_hold
            else f"Hold BTC (${btc_hold:,.2f})"
        )
        late_avg = mean_of(fv["later"])
        is_surv = "five survivors" in fk or "still traded" in fk
        add_strategy(
            "S14",
            "Strategy Test 7 — Rhythm-Free Alarm & 483/551-Coin Audit",
            "5-Survivor vs. All-551-Coin Survivorship Audit (fair11.json)",
            f"Survivorship Audit: {fk}",
            "Multi-Coin Selection / Equal Basket",
            fk,
            "price_rhythm",
            "survivorship_biased_comparison" if is_surv else "unbiased_551_coin_audit",
            "5 Large Survivors"
            if "five survivors" in fk
            else (
                "All Still-Traded Binance Pairs"
                if "still traded" in fk
                else f"All {n_all} Eligible Binance USDT Pairs (including delistings)"
            ),
            p5,
            5
            if "five survivors" in fk
            else (n_traded if "still traded" in fk else n_all),
            bench_label,
            "final_wealth_usd",
            fin_v,
            held_v,
            late_avg,
            None,
            float(fv["fall"]),
            None,
            None,
            None,
            fv.get("p_calls"),
            None,
            None,
            "INVALIDATED_BIAS"
            if is_surv
            else ("FAILED" if fin_v < btc_hold else "EXPLORATORY_ONLY"),
            FT_SURVIVOR,
            f"Survivorship audit '{fk}': $100,000 -> ${fin_v:,.2f} (0-5d delayed mean={money(late_avg)}, max fall={100 * fv['fall']:.2f}%, comparator={bench_label}). "
            + (
                "Chosen among coins known to have survived, so the value is biased upward."
                if "five survivors" in fk
                else (
                    "Coins that ended early are left out, so the value is still biased upward."
                    if is_surv
                    else "Holds every eligible coin of its day, also those that later failed."
                )
            ),
            paper_ref("sec-storm"),
            "research/round-11-strategy/fair11.json",
        )

    # All 16 Bitcoin gradual/binary alarm strategies in bitcoin11.json
    for bk, bv in b11["strategies"].items():
        c_end = float(bv["constant"]["end"])
        p_blk = bv.get("p", {})
        add_strategy(
            "S14",
            "Strategy Test 7 — Rhythm-Free Alarm & 483/551-Coin Audit",
            "16 In-Sample Bitcoin Gradual & Binary Alarm Rules (bitcoin11.json)",
            f"BTC Alarm: {bk}",
            "Rhythm-Free / Leverage / Trend De-Risking",
            bk,
            "no",
            "in_sample_btc_diagnostic",
            "BTC / US T-bills or MSCI World",
            p5,
            1753,
            f"Constant matched BTC share (${c_end:,.0f})",
            "final_wealth_usd",
            float(bv["end"]),
            c_end,
            None,
            {"mean_risky_share": float(bv["share"])},
            float(bv["fall"]),
            None,
            int(bv["changes"]),
            None,
            p_blk.get("fall"),
            None,
            None,
            "EXPLORATORY_ONLY",
            FT_LATE_PEAK if float(bv["fall"]) < -0.50 else FT_NONTRANSFER,
            f"In-sample Bitcoin check '{bk}': $100k -> ${bv['end']:,.0f} vs. constant-share ${c_end:,.0f} (max_dd={100 * bv['fall']:.1f}% vs. {100 * bv['constant']['fall']:.1f}%, switches={bv['changes']}, p_fall={num_text(p_blk.get('fall'))}).",
            "round-11-strategy/README.md Section 1",
            "research/round-11-strategy/bitcoin11.json",
        )

    # All Bitcoin crash-horizon detection AUCs in bitcoin11.json["detection"]
    for hz_label, det_blk in b11["detection"].items():
        n_crash_days = int(det_blk["days"])
        sw_btc_auc = float(det_blk["Swing only"]["auc"])
        for dk, dv in det_blk.items():
            if dk == "days":
                continue
            add_strategy(
                "S14",
                "Strategy Test 7 — Rhythm-Free Alarm & 483/551-Coin Audit",
                f"In-Sample Bitcoin Crash Detection ({hz_label}, bitcoin11.json)",
                f"BTC Detector ({hz_label}): {dk}",
                "Rhythm-Free / Stress / Leverage Crash Detector",
                dk,
                "no",
                "benchmark" if dk == "Swing only" else "in_sample_btc_detector",
                "Bitcoin (BTC, in-sample 2020-2026)",
                p5,
                n_crash_days,
                f"Swing only (AUC={sw_btc_auc:.4f})",
                "roc_auc",
                float(dv["auc"]),
                sw_btc_auc,
                None,
                None,
                None,
                None,
                None,
                None,
                float(dv["p"]),
                None,
                None,
                "BENCHMARK" if dk == "Swing only" else "EXPLORATORY_ONLY",
                FT_NONE if dk == "Swing only" else FT_NONTRANSFER,
                f"In-sample Bitcoin crash detection ({hz_label}, {n_crash_days} event days) '{dk}': ROC AUC={dv['auc']:.4f} (circular-shift p={dv['p']:.4f}); in-sample years that were known.",
                "round-11-strategy/bitcoin11.json",
                "research/round-11-strategy/bitcoin11.json",
            )

    # Higher-cost 483-coin protection (0.5% cost) & 98-market Storm network checks in eval11.json
    for pk, pv in e11.get("protection_costs_0.5", {}).items():
        add_strategy(
            "S14",
            "Strategy Test 7 — Rhythm-Free Alarm & 483/551-Coin Audit",
            "483-Coin Drawdown Protection at 50 bps Cost (eval11.json)",
            f"483-Coin Protection (50 bps cost): {pk}",
            "Gradual De-Risking Rule (50 bps friction)",
            pk,
            "no",
            "cost_sensitivity_check",
            f"{pv['markets']} Binance coin histories",
            "2019 to 2026",
            int(pv["markets"]),
            f"Matched constant coin share (fall={100 * pv['fall_constant']:.1f}%)",
            "mean_max_drawdown_fraction",
            float(pv["fall"]),
            float(pv["fall_constant"]),
            None,
            {"mean_risky_share": float(pv["share"])},
            float(pv["fall"]),
            None,
            None,
            None,
            pv.get("p_fall"),
            None,
            None,
            "FAILED",
            FT_FRICTION,
            f"483-coin protection at 0.50% transaction cost '{pk}': mean max fall={100 * pv['fall']:.2f}% worse than constant share {100 * pv['fall_constant']:.2f}%.",
            "round-11-strategy/eval11.json",
            "research/round-11-strategy/eval11.json",
        )

    m98 = e11["markets"]
    sw98_auc = float(m98["detection"]["Swing only"]["auc"])
    for dk, dv in m98["detection"].items():
        pv98 = m98["protection"].get(dk, {})
        is_sw = dk == "Swing only"
        add_strategy(
            "S14",
            "Strategy Test 7 — Rhythm-Free Alarm & 483/551-Coin Audit",
            "98-Market Storm Network Detection & Protection (eval11.json)",
            f"98-Market Storm Check: {dk}",
            "Rhythm-Free Price-Shape Neural Net"
            if "Storm" in dk
            else "Volatility Baseline",
            dk,
            "no",
            "benchmark" if is_sw else "cross_market_storm_check",
            "98 Global Markets",
            "2014 to 2026",
            int(m98["markets"]),
            f"Swing only (AUC={sw98_auc:.4f})",
            "roc_auc",
            float(dv["auc"]),
            sw98_auc,
            None,
            {"mean_risky_share": pv98.get("share")},
            pv98.get("fall"),
            None,
            None,
            None,
            dv.get("p_gain", dv.get("p_chance")),
            None,
            None,
            "BENCHMARK" if is_sw else "FAILED",
            FT_NONE if is_sw else FT_DILUTION,
            f"98-market check '{dk}': AUC={dv['auc']:.4f} vs. Swing only {sw98_auc:.4f} (delta={dv.get('gain_over_swing', 0.0):+.4f}, p_gain={num_text(dv.get('p_gain'))}), mean max fall={100 * pv98.get('fall', 0):.1f}% vs. constant {100 * pv98.get('fall_constant', 0):.1f}%.",
            paper_ref("sec-storm"),
            "research/round-11-strategy/eval11.json",
        )

    return strategy_rows, master_rows


# ---------------------------------------------------------------------------
# 5. Structural Crash Networks T8..T9 (Sheet 06 + Master rows)
# ---------------------------------------------------------------------------


def parse_round13_feature_names() -> list[str]:
    """Read OWN_NAMES, WIDE_NAMES, MACRO_NAMES directly from research/round-13-strategy/data13.py."""
    src = (REPO_ROOT / "research/round-13-strategy/data13.py").read_text(
        encoding="utf-8"
    )
    tree = ast.parse(src)
    extracted: dict[str, list[str]] = {}
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id in (
                    "OWN_NAMES",
                    "WIDE_NAMES",
                    "MACRO_NAMES",
                ):
                    val = ast.literal_eval(node.value)
                    extracted[target.id] = [str(x) for x in val]
    return [
        *(f"own: {x}" for x in extracted["OWN_NAMES"]),
        *(f"market: {x}" for x in extracted["WIDE_NAMES"]),
        *(f"macro: {x}" for x in extracted["MACRO_NAMES"]),
        "intercept (bias)",
    ]


def classify_crash_net_arch(model_name: str) -> str:
    if model_name.startswith("SWING + NFCI"):
        return "Volatility Logistic Regression + NFCI"
    mapping = {
        "SWING": "3-Feature Volatility Logistic Baseline",
        "LOGIT": "Penalized Logistic Regression",
        "DENSE": "Fixed Feedforward Network",
        "MEMORY": "Gated Recurrent Network (GRU)",
        "RESERVOIR": "Fixed Random Reservoir (Echo-State Network)",
        "REWIRING": "Sparse Network with Cut and Regrown Connections",
        "GROWING": "Constructive Unit-Growing Network",
        "EVOLUTION": "Evolved Free-Topology Network (60 generations)",
        "PLASTIC": "Continually Learning Network with Unit Replacement",
        "GRAPH": "Graph Network over Industry Correlations",
        "SIMULATED": "Feedforward Network Pretrained on Artificial Markets",
        "WORST": "Feedforward Network Weighted to the Worst Decade",
        "COMMITTEE": "Mean Log-Odds Committee of the Networks",
    }
    for token in model_name.split():
        if token in mapping:
            return mapping[token]
    return "Diagnostic over Several Models"


def build_structural_crash_net_rows() -> tuple[
    list[dict[str, Any]], list[dict[str, Any]]
]:
    """Extract exhaustive rows from Strategy Tests 8 (Round 12) and 9 (Round 13)."""
    net_rows: list[dict[str, Any]] = []
    master_rows: list[dict[str, Any]] = []
    seq = 0

    def add_net(
        stage_id: str,
        stest: str,
        sub_panel: str,
        mname: str,
        fgroup: str,
        role: str,
        universe: str,
        period: str,
        n_cases: int | None,
        base_rate: float | None,
        bench_name: str,
        auc_v: float | None,
        bench_auc: float | None,
        auc_gain: float | None,
        bit_gain: float | None,
        split_str: str,
        eq_share: float | None,
        max_dd: float | None,
        const_dd: float | None,
        log_g: float | None,
        const_g: float | None,
        raw_p: float | None,
        holm_p: float | None,
        family_m: int | None,
        verdict: str,
        fcat: str,
        diag: str,
        paper_cov: str,
        src: str,
        primary_metric_override: tuple[str, float | None, float | None, float | None]
        | None = None,
    ) -> None:
        nonlocal seq
        seq += 1
        eid = f"NET-{seq:04d}"
        arch = classify_crash_net_arch(mname)
        if primary_metric_override is not None:
            pm_name, pm_val, pm_bench, pm_delta = primary_metric_override
        else:
            pm_name = "roc_auc"
            pm_val = auc_v
            pm_bench = bench_auc
            pm_delta = auc_gain

        net_rows.append(
            {
                "entry_id": eid,
                "stage_id": stage_id,
                "strategy_test": stest,
                "sub_panel": sub_panel,
                "model_name": mname,
                "architecture_family": arch,
                "feature_group": fgroup,
                "role_or_kind": role,
                "asset_universe": universe,
                "evaluation_period": period,
                "sample_size_n": clean_num(n_cases),
                "collapse_base_rate": clean_num(base_rate),
                "benchmark_comparator": bench_name,
                "primary_metric_name": pm_name,
                "primary_metric_value": clean_num(pm_val),
                "primary_benchmark_value": clean_num(pm_bench),
                "roc_auc": clean_num(auc_v),
                "benchmark_auc": clean_num(bench_auc),
                "auc_gain_over_benchmark": clean_num(auc_gain),
                "bit_gain_over_swing": clean_num(bit_gain),
                "decade_or_regional_split": split_str,
                "mean_equity_share": clean_num(eq_share),
                "max_drawdown_pct": clean_num(
                    None if max_dd is None else 100.0 * max_dd
                ),
                "constant_share_drawdown_pct": clean_num(
                    None if const_dd is None else 100.0 * const_dd
                ),
                "cumulative_log_growth": clean_num(log_g),
                "constant_share_log_growth": clean_num(const_g),
                "raw_p_value": clean_p(raw_p),
                "holm_corrected_p_value": clean_p(holm_p),
                "verdict": verdict,
                "failure_category": fcat,
                "detailed_diagnosis": diag,
                "source_artifact_path": src,
            }
        )

        sec = []
        if bit_gain is not None:
            sec.append(f"bit_gain={bit_gain:+.4f}")
        if max_dd is not None and const_dd is not None:
            sec.append(f"max_dd={100 * max_dd:.1f}% (const={100 * const_dd:.1f}%)")
        if log_g is not None and const_g is not None:
            sec.append(f"log_growth={log_g:.2f} (const={const_g:.2f})")
        if split_str:
            sec.append(split_str)

        master_rows.append(
            {
                "entry_id": eid,
                "domain": "Structural Crash Network",
                "stage_id": stage_id,
                "stage_or_round": stest,
                "test_family": sub_panel,
                "target_or_task": ">=30% fall of a coin within 63 sessions"
                if "cryptocurrencies" in universe
                else ">=10% fall of a share index within 63 sessions",
                "horizon": "63 trading days (weekly evaluation)",
                "asset_universe": universe,
                "evaluation_period": period,
                "sample_size_n": clean_num(n_cases),
                "model_name": mname,
                "architecture_family": arch,
                "feature_inputs": fgroup,
                "role_or_kind": role,
                "benchmark_comparator": bench_name,
                "primary_metric_name": pm_name,
                "model_metric_value": clean_num(pm_val),
                "benchmark_metric_value": clean_num(pm_bench),
                "gain_or_delta": clean_num(pm_delta),
                "secondary_metrics": "; ".join(sec),
                "raw_p_value": clean_p(raw_p),
                "holm_corrected_p_value": clean_p(holm_p),
                "family_size_m": family_m,
                "verdict": verdict,
                "failure_category": fcat,
                "detailed_diagnosis": diag,
                "paper_coverage": paper_cov,
                "source_artifact_path": src,
            }
        )

    # --- S15: Strategy Test 8 — Ten Neural & Self-Rebuilding Architectures (round-12-strategy) ---
    v12_first = load_json("research/round-12-strategy/val12-first.json")
    v12 = load_json("research/round-12-strategy/val12.json")
    t12 = load_json("research/round-12-strategy/test12-test.json")
    l12 = load_json("research/round-12-strategy/later12.json")

    for label_run, vobj, rel_src in [
        (
            "1960-1989 Validation (First Run, candidate=EVOLUTION)",
            v12_first,
            "research/round-12-strategy/val12-first.json",
        ),
        (
            "1960-1989 Validation (Amended Calibration, candidate=PLASTIC)",
            v12,
            "research/round-12-strategy/val12.json",
        ),
    ]:
        sw_auc = float(vobj["models"]["SWING"]["auc"])
        for mk, mv in vobj["models"].items():
            dec_s = ", ".join(f"{k}0s={v:+.4f}" for k, v in mv["decades"].items())
            is_sw = mk == "SWING"
            is_sel = mk == vobj["candidate"]
            add_net(
                "S15",
                "Strategy Test 8 — Ten Neural & Self-Rebuilding Architectures",
                label_run,
                mk,
                "PRICE (27 own-price + US industry-structure inputs)",
                "benchmark"
                if is_sw
                else ("validation_winner" if is_sel else "validation_candidate"),
                "50 US market & industry equity series",
                "1960-01-01 to 1989-12-29",
                int(vobj["cases"]),
                float(vobj["collapses"]),
                f"SWING (AUC={sw_auc:.4f}, bits={vobj['swing_bits']:.4f})",
                float(mv["auc"]),
                sw_auc,
                float(mv["auc"]) - sw_auc,
                float(mv["gain_bits"]),
                dec_s,
                None,
                None,
                None,
                None,
                None,
                None,
                None,
                None,
                "BENCHMARK" if is_sw else "EXPLORATORY_ONLY",
                FT_NONE if (is_sw or float(mv["gain_bits"]) > 0) else FT_DILUTION,
                f"{label_run} '{mk}': bit_gain={mv['gain_bits']:+.4f} bits, AUC={mv['auc']:.4f} (within-market={mv['auc_market']:.3f}, across-time={mv['auc_time']:.3f}; {dec_s}).",
                paper_ref("sec-shares"),
                rel_src,
            )

    # 1990-2026 Holdout Test (13 models paired across detection + protection + alone + primary protection row)
    sw12_auc = float(t12["detection"]["SWING"]["auc"])
    for mk, dv in t12["detection"].items():
        pv = t12["protection"][mk]
        av = t12["alone"][mk]
        reg_s = ", ".join(f"{rk}={rv:.3f}" for rk, rv in dv.get("regions", {}).items())
        is_sw = mk == "SWING"
        is_cand = mk == t12["candidate"]
        auc_gain = dv.get("gain_over_swing", float(dv["auc"]) - sw12_auc)
        raw_p = (
            float(t12["primary"]["detection_p"])
            if is_cand
            else dv.get("p_gain", dv.get("p_chance"))
        )
        holm_p = float(t12["primary"]["holm"][0]) if is_cand else None
        if is_sw:
            verdict = "BENCHMARK"
            fcat = FT_NONE
            role = "benchmark"
        elif is_cand:
            verdict = "FAILED"
            fcat = FT_DILUTION
            role = "primary_test"
        else:
            verdict = "USEFUL_NOT_BETTER" if float(dv["p_chance"]) < 0.05 else "FAILED"
            fcat = FT_DILUTION
            role = "holdout_architecture_comparison"
        add_net(
            "S15",
            "Strategy Test 8 — Ten Neural & Self-Rebuilding Architectures",
            "1990-2026 Holdout Crash Detection & Protection (54 Series)",
            mk,
            "PRICE (3 volatility features)"
            if is_sw
            else "PRICE (27 own-price + US industry-structure inputs)",
            role,
            "54 US industry & developed regional equity indices",
            f"{t12['days'][0]} to {t12['days'][1]}",
            int(t12["cases"]),
            float(t12["collapses"]),
            f"SWING (AUC={sw12_auc:.4f})",
            float(dv["auc"]),
            sw12_auc,
            float(auc_gain),
            float(dv["gain_bits"]),
            reg_s,
            float(pv["share"]),
            float(pv["fall"]),
            float(pv["fall_constant"]),
            float(pv["growth"]),
            float(pv["growth_constant"]),
            raw_p,
            holm_p,
            2 if is_cand else None,
            verdict,
            fcat,
            f"1990-2026 holdout '{mk}': AUC={dv['auc']:.4f} vs. SWING {sw12_auc:.4f} (delta={auc_gain:+.4f}, p_chance={dv['p_chance']:.4f}), "
            f"54-series mean fall={100 * pv['fall']:.1f}% vs. constant={100 * pv['fall_constant']:.1f}% (log growth={pv['growth']:.2f} vs. {pv['growth_constant']:.2f}), "
            f"World-alone $100k -> ${av['end']:,.0f} vs. constant ${av['end_constant']:,.0f}.",
            paper_ref("sec-shares"),
            "research/round-12-strategy/test12-test.json",
        )

    # Explicit Primary Test #2 row for Round 12 (PLASTIC drawdown protection + growth non-inferiority gate)
    p12_cand = t12["protection"]["PLASTIC"]
    add_net(
        "S15",
        "Strategy Test 8 — Ten Neural & Self-Rebuilding Architectures",
        "1990-2026 Primary Test 2 — Drawdown Protection Without Growth Drag",
        "PLASTIC (Primary Test 2: Protection Gate)",
        "PRICE (27 own-price + US industry-structure inputs)",
        "primary_test",
        "54 US industry & developed regional equity indices",
        f"{t12['days'][0]} to {t12['days'][1]}",
        int(p12_cand["series"]),
        float(t12["collapses"]),
        f"Matched constant equity share (fall={100 * p12_cand['fall_constant']:.1f}%, growth={p12_cand['growth_constant']:.2f})",
        float(t12["detection"]["PLASTIC"]["auc"]),
        sw12_auc,
        float(t12["detection"]["PLASTIC"]["gain_over_swing"]),
        float(t12["detection"]["PLASTIC"]["gain_bits"]),
        "Holm family m=2 with Primary Test 1",
        float(p12_cand["share"]),
        float(p12_cand["fall"]),
        float(p12_cand["fall_constant"]),
        float(p12_cand["growth"]),
        float(p12_cand["growth_constant"]),
        float(t12["primary"]["protection_p"]),
        float(t12["primary"]["holm"][1]),
        2,
        "FAILED_AFTER_HOLM",
        FT_LATE_PEAK,
        f"Round-12 Primary Test 2 (PLASTIC drawdown protection): raw shift p={t12['primary']['protection_p']:.4f} missed 5% after Holm-2 correction (Holm p={t12['primary']['holm'][1]:.4f}) AND cumulative log growth lagged constant share ({p12_cand['growth']:.2f} < {p12_cand['growth_constant']:.2f}, growth_not_lower={t12['primary']['growth_not_lower']}).",
        paper_ref("sec-shares"),
        "research/round-12-strategy/test12-test.json",
        primary_metric_override=(
            "max_drawdown_fraction",
            float(p12_cand["fall"]),
            float(p12_cand["fall_constant"]),
            float(p12_cand["fall"]) - float(p12_cand["fall_constant"]),
        ),
    )

    # Pre-peak silent-alarm diagnostics across 6 major World equity peaks (test12-test.json["events"])
    for ev_name, ev_blk in t12["events"].items():
        pl_high = float(ev_blk["models"]["PLASTIC"]["at_high"])
        sw_high = float(ev_blk["models"]["SWING"]["at_high"])
        ev_high = float(ev_blk["models"]["EVOLUTION"]["at_high"])
        add_net(
            "S15",
            "Strategy Test 8 — Ten Neural & Self-Rebuilding Architectures",
            "World Index Pre-Peak Alarm Silence Diagnostics (6 Crashes)",
            f"Peak Alarm Ratio ({ev_name} crash, peak {ev_blk['high']})",
            "PRICE (all 13 models evaluated at exact pre-crash peak)",
            "peak_timing_diagnostic",
            "Developed World equity index",
            f"{ev_blk['high']} to {ev_blk['low']} (depth {100 * ev_blk['depth']:.1f}%)",
            1,
            float(t12["collapses"]),
            "Training collapse base rate (ratio = 1.0)",
            None,
            None,
            None,
            None,
            f"SWING_at_high={sw_high:.2f}x; EVOLUTION_at_high={ev_high:.2f}x",
            None,
            float(ev_blk["depth"]),
            None,
            None,
            None,
            None,
            None,
            None,
            "EXPLORATORY_ONLY",
            FT_LATE_PEAK if pl_high < 1.0 else FT_NONE,
            f"World crash '{ev_name}' (high {ev_blk['high']}, fall {100 * ev_blk['depth']:.1f}%): at the exact market peak, PLASTIC stood at {pl_high:.2f}x usual frequency (SWING={sw_high:.2f}x, EVOLUTION={ev_high:.2f}x)"
            + (
                " — silent (<1.0x baseline) before the fall began."
                if pl_high < 1.0
                else "."
            ),
            paper_ref("sec-shares"),
            "research/round-12-strategy/test12-test.json",
            primary_metric_override=(
                "alarm_to_baserate_ratio_at_peak",
                pl_high,
                1.0,
                pl_high - 1.0,
            ),
        )

    # later12.json MSCI World & 390-coin checks
    for msci_win in (
        "MSCI World 1974 to 1989",
        "MSCI World 1990 to 2026",
        "MSCI World 1974 to 2026",
    ):
        wb = l12[msci_win]
        sw_m = float(wb["detection"]["SWING"]["auc"])
        for mk, dv in wb["detection"].items():
            money_blk = (
                l12["MSCI World, money"].get(mk, {}) if "1990" in msci_win else {}
            )
            is_sw = mk == "SWING"
            add_net(
                "S15",
                "Strategy Test 8 — Ten Neural & Self-Rebuilding Architectures",
                f"External Index Check: {msci_win} (later12.json)",
                f"{mk} [{msci_win}]",
                "PRICE",
                "benchmark" if is_sw else "external_index_check",
                "MSCI World index",
                msci_win.replace("MSCI World ", ""),
                int(wb["weeks"]),
                float(wb["collapses"]),
                f"SWING (AUC={sw_m:.4f})",
                float(dv["auc"]),
                sw_m,
                dv.get("gain_over_swing", 0.0),
                None,
                "",
                money_blk.get("share"),
                money_blk.get("fall"),
                money_blk.get("fall_constant"),
                money_blk.get("growth"),
                money_blk.get("growth_constant"),
                dv.get("p_gain", dv.get("p_chance")),
                None,
                None,
                "BENCHMARK"
                if is_sw
                else (
                    "USEFUL_NOT_BETTER"
                    if float(dv["p_chance"]) < 0.05
                    and dv.get("gain_over_swing", 0.0) <= 0
                    else "EXPLORATORY_ONLY"
                ),
                FT_NONE if is_sw or dv.get("gain_over_swing", 0.0) > 0 else FT_DILUTION,
                f"{msci_win} '{mk}': AUC={dv['auc']:.4f} vs. SWING {sw_m:.4f} (delta={dv.get('gain_over_swing', 0.0):+.4f}, p_chance={dv['p_chance']:.4f}).",
                paper_ref("sec-shares"),
                "research/round-12-strategy/later12.json",
            )

    c12 = l12["coins"]
    sw_c12 = float(c12["detection"]["SWING"]["auc"])
    for mk, dv in c12["detection"].items():
        is_sw = mk == "SWING"
        add_net(
            "S15",
            "Strategy Test 8 — Ten Neural & Self-Rebuilding Architectures",
            "Zero-Retraining 390-Coin Crypto Transfer (later12.json)",
            f"{mk} [390 Coins]",
            "PRICE (equity-trained weights transferred directly to crypto)",
            "benchmark" if is_sw else "cross_asset_transfer_check",
            f"{c12['coins']} cryptocurrencies ({c12['cases']:,} weekly cases)",
            "2021-03 to 2026-12",
            int(c12["cases"]),
            float(c12["collapses"]),
            f"SWING (AUC={sw_c12:.4f})",
            float(dv["auc"]),
            sw_c12,
            dv.get("gain_over_swing", 0.0),
            None,
            f"BTC_only_AUC={c12['bitcoin']['auc'][mk]:.3f}; within_wk={c12['within_weeks'][mk]:.3f}",
            None,
            None,
            None,
            None,
            None,
            dv.get("p_gain", dv.get("p_chance")),
            None,
            None,
            "BENCHMARK" if is_sw else "FAILED",
            FT_NONE if is_sw else FT_NONTRANSFER,
            f"390-coin transfer of equity-trained '{mk}': AUC={dv['auc']:.4f} vs. SWING {sw_c12:.4f} (delta={dv.get('gain_over_swing', 0.0):+.4f}, p_chance={dv['p_chance']:.4f}); trained on shares, not on coins.",
            paper_ref("sec-shares"),
            "research/round-12-strategy/later12.json",
        )

    # --- S16: Strategy Test 9 — Exogenous Macro-Credit Structural Networks (round-13-strategy) ---
    v13 = load_json("research/round-13-strategy/val13.json")
    ctl13 = load_json("research/round-13-strategy/control13.json")
    t13 = load_json("research/round-13-strategy/test13.json")
    l13 = load_json("research/round-13-strategy/later13.json")

    # 28 validation models in val13.json
    sw13_val_auc = float(v13["models"]["SWING"]["auc"])
    for mk, mv in v13["models"].items():
        parts = mk.split()
        fgrp = parts[1] if len(parts) > 1 else "PRICE"
        dec_s = ", ".join(f"{k}0s={v:+.4f}" for k, v in mv["decades"].items())
        is_sw = mk == "SWING"
        is_sel = mk == f"{v13['candidate']} JOINT"
        add_net(
            "S16",
            "Strategy Test 9 — Exogenous Macro-Credit Structural Networks",
            "1960-1989 US Validation (28 PRICE / MACRO / JOINT Models)",
            mk,
            f"{fgrp} ({'27 price' if fgrp == 'PRICE' else ('3 swing + 14 US macro-credit' if fgrp == 'MACRO' else '27 price + 14 US macro-credit = 41')} inputs)",
            "benchmark"
            if is_sw
            else ("validation_winner" if is_sel else "validation_candidate"),
            "50 US market & industry equity series",
            "1960-01-01 to 1989-12-29",
            int(v13["cases"]),
            float(v13["collapses"]),
            f"SWING (AUC={sw13_val_auc:.4f}, bits={v13['swing_bits']:.4f})",
            float(mv["auc"]),
            sw13_val_auc,
            float(mv["auc"]) - sw13_val_auc,
            float(mv["gain_bits"]),
            dec_s,
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            "BENCHMARK" if is_sw else "EXPLORATORY_ONLY",
            FT_NONE if (is_sw or float(mv["gain_bits"]) > 0) else FT_DILUTION,
            f"1960-1989 US validation '{mk}': bit_gain={mv['gain_bits']:+.4f} bits over SWING, AUC={mv['auc']:.4f} ({dec_s}).",
            paper_ref("sec-macro-shares"),
            "research/round-13-strategy/val13.json",
        )

    # 46 Round-12 exact price reproduction controls in control13.json
    for ck, max_diff in ctl13.items():
        arch_k, seed_k, per_k = ck.split("|")
        add_net(
            "S16",
            "Strategy Test 9 — Exogenous Macro-Credit Structural Networks",
            "Round-12 Exact Forecast Reproduction Controls (control13.json)",
            f"Control {arch_k} PRICE [seed {seed_k}, {per_k}]",
            "PRICE (27 inputs, invariance check vs. Round 12)",
            "reproduction_control",
            "55 Round-12 US & regional equity series",
            per_k,
            None,
            None,
            f"Round-12 {arch_k} log-odds forecast",
            None,
            None,
            None,
            None,
            f"seed={seed_k}; max_abs_log_odds_diff={max_diff:.3g}",
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            "CONTROL",
            FT_NONE,
            f"Exact invariance check of Round-13 runner on '{arch_k}' PRICE (seed {seed_k}, {per_k}): maximum log-odds deviation from Round 12 = {max_diff:.3g}.",
            "round-13-strategy/README.md Section 2",
            "research/round-13-strategy/control13.json",
            primary_metric_override=(
                "max_abs_log_odds_diff",
                float(max_diff),
                0.0,
                float(max_diff),
            ),
        )

    # test13.json panels: fresh (12 untouched countries), round12 (54 series), late (3 countries), msci (MSCI World)
    panel_specs = [
        (
            "fresh",
            "1990-2026 Primary Holdout: 12 Untouched Countries (21,099 cases)",
            "12 untouched single-country equity indices (UK, DE, FR, JP, CA, AU, CH, NL, HK, SG, MX, BR)",
            True,
        ),
        (
            "round12",
            "1990-2026 Secondary Panel: 54 Round-12 Series (98,867 cases)",
            "54 US industry & developed regional equity indices",
            False,
        ),
        (
            "late",
            "1990-2026 Late-Starting Countries Panel (SE, TW, KR)",
            "3 late-starting country indices (SE_OMX, TW_TWII, KR_KOSPI)",
            False,
        ),
        ("msci", "1990-2026 MSCI World Index Panel", "MSCI World index", False),
    ]
    for pkey, plabel, puniv, is_fresh in panel_specs:
        pb = t13[pkey]
        sw_p_auc = float(pb["detection"]["SWING"]["auc"])
        p_days = (
            f"{pb['days'][0]} to {pb['days'][1]}"
            if "days" in pb
            else "1990-01-03 to 2026-10-30"
        )
        prot_map = pb.get("protection", {})

        for mk, dv in pb["detection"].items():
            pv = prot_map.get(mk, {})
            parts = mk.split()
            fgrp = parts[1] if len(parts) > 1 else "PRICE"
            is_sw = mk == "SWING"
            is_prim_det = is_fresh and mk == "EVOLUTION JOINT"
            auc_g = dv.get("gain_over_swing", float(dv["auc"]) - sw_p_auc)
            raw_p = (
                float(pb["primary"]["detection_p"])
                if is_prim_det
                else dv.get("p_two_sided", dv.get("p_chance"))
            )
            holm_p = float(pb["primary"]["holm"][0]) if is_prim_det else None

            if is_sw:
                verdict = "BENCHMARK"
                fcat = FT_NONE
                role = "benchmark"
            elif is_prim_det:
                verdict = "FAILED"
                fcat = FT_DILUTION
                role = "primary_test"
            else:
                verdict = (
                    "USEFUL_NOT_BETTER"
                    if (float(dv["p_chance"]) < 0.05 and float(auc_g) <= 0)
                    else "EXPLORATORY_ONLY"
                )
                fcat = (
                    FT_DILUTION
                    if fgrp in ("MACRO", "JOINT") or float(auc_g) <= 0
                    else FT_NONE
                )
                role = "holdout_panel_comparison"

            add_net(
                "S16",
                "Strategy Test 9 — Exogenous Macro-Credit Structural Networks",
                plabel,
                f"{mk} [{pb['label']}]",
                fgrp,
                role,
                puniv,
                p_days,
                int(pb["cases"]),
                float(pb["collapses"]),
                f"SWING (AUC={sw_p_auc:.4f})",
                float(dv["auc"]),
                sw_p_auc,
                float(auc_g),
                dv.get("gain_bits"),
                f"95% CI [{dv['ci95'][0]:.3f}, {dv['ci95'][1]:.3f}]",
                pv.get("mean_share"),
                pv.get("max_fall_pct"),
                pv.get("max_fall_constant_pct"),
                pv.get("log_growth"),
                pv.get("log_growth_constant"),
                raw_p,
                holm_p,
                2 if is_prim_det else None,
                verdict,
                fcat,
                f"{pb['label']} '{mk}': AUC={dv['auc']:.4f} vs. SWING {sw_p_auc:.4f} (delta={auc_g:+.4f}, two-sided p={num_text(dv.get('p_two_sided'))}, p_chance={dv['p_chance']:.4f})"
                + (
                    f", max fall={100 * pv['max_fall_pct']:.1f}% (const={100 * pv['max_fall_constant_pct']:.1f}%), log growth={pv['log_growth']:.2f} (const={pv['log_growth_constant']:.2f})."
                    if pv
                    else "."
                ),
                paper_ref("sec-macro-shares"),
                "research/round-13-strategy/test13.json",
            )

        # Committee protection rows that appear in protection (e.g. COMMITTEE JOINT)
        for pk, pv in prot_map.items():
            if pk in pb["detection"]:
                continue
            add_net(
                "S16",
                "Strategy Test 9 — Exogenous Macro-Credit Structural Networks",
                plabel,
                f"{pk} Protection [{pb['label']}]",
                pk.split()[-1],
                "holdout_protection_comparison",
                puniv,
                p_days,
                int(pv["series"]),
                float(pb["collapses"]),
                f"Matched constant share (fall={100 * pv['max_fall_constant_pct']:.1f}%)",
                None,
                None,
                None,
                None,
                "",
                float(pv["mean_share"]),
                float(pv["max_fall_pct"]),
                float(pv["max_fall_constant_pct"]),
                float(pv["log_growth"]),
                float(pv["log_growth_constant"]),
                float(pv["p_fall_common_shifts"]),
                None,
                None,
                "EXPLORATORY_ONLY",
                FT_LATE_PEAK,
                f"{pb['label']} '{pk}' protection: max fall={100 * pv['max_fall_pct']:.1f}% vs. constant={100 * pv['max_fall_constant_pct']:.1f}% (p_common={pv['p_fall_common_shifts']:.4f}), log growth={pv['log_growth']:.2f} vs. {pv['log_growth_constant']:.2f}.",
                paper_ref("sec-macro-shares"),
                "research/round-13-strategy/test13.json",
                primary_metric_override=(
                    "max_drawdown_fraction",
                    float(pv["max_fall_pct"]),
                    float(pv["max_fall_constant_pct"]),
                    float(pv["max_fall_pct"]) - float(pv["max_fall_constant_pct"]),
                ),
            )

        # Paired JOINT minus PRICE / MACRO macro-addition contrasts
        for jk, jv in pb["joint_minus"].items():
            add_net(
                "S16",
                "Strategy Test 9 — Exogenous Macro-Credit Structural Networks",
                f"{plabel} — Paired Macro-Input Contrast",
                f"EVOLUTION JOINT vs. {jk} [{pb['label']}]",
                "JOINT minus " + jk.split()[-1],
                "paired_feature_ablation",
                puniv,
                p_days,
                int(pb["cases"]),
                float(pb["collapses"]),
                jk,
                float(jv["auc"]),
                float(jv["auc"]) - float(jv["gain_over_swing"]),
                float(jv["gain_over_swing"]),
                None,
                f"delta 95% CI [{jv['gain_ci95'][0]:+.3f}, {jv['gain_ci95'][1]:+.3f}]",
                None,
                None,
                None,
                None,
                None,
                float(jv["p_two_sided"]),
                None,
                None,
                "FAILED" if float(jv["gain_over_swing"]) < 0 else "EXPLORATORY_ONLY",
                FT_DILUTION if float(jv["gain_over_swing"]) < 0 else FT_NONE,
                f"Paired feature contrast on {pb['label']}: EVOLUTION JOINT minus {jk} AUC delta={jv['gain_over_swing']:+.4f} (95% CI [{jv['gain_ci95'][0]:+.3f}, {jv['gain_ci95'][1]:+.3f}], two-sided p={jv['p_two_sided']:.4f}).",
                paper_ref("sec-macro-shares"),
                "research/round-13-strategy/test13.json",
            )

        # Explicit Primary Test #2 row for Round 13 on Fresh 12 Countries
        if is_fresh:
            pv_j = prot_map["EVOLUTION JOINT"]
            add_net(
                "S16",
                "Strategy Test 9 — Exogenous Macro-Credit Structural Networks",
                "1990-2026 Primary Test 2 — 12-Country Protection Without Growth Drag",
                "EVOLUTION JOINT (Primary Test 2: Protection Gate)",
                "JOINT (27 price + 14 US macro-credit inputs)",
                "primary_test",
                puniv,
                p_days,
                int(pv_j["series"]),
                float(pb["collapses"]),
                f"Matched constant share (fall={100 * pv_j['max_fall_constant_pct']:.1f}%, log growth={pv_j['log_growth_constant']:.2f})",
                float(pb["detection"]["EVOLUTION JOINT"]["auc"]),
                sw_p_auc,
                float(pb["detection"]["EVOLUTION JOINT"]["gain_over_swing"]),
                float(pb["detection"]["EVOLUTION JOINT"]["gain_bits"]),
                f"Holm p={pb['primary']['holm'][1]:.4f}",
                float(pv_j["mean_share"]),
                float(pv_j["max_fall_pct"]),
                float(pv_j["max_fall_constant_pct"]),
                float(pv_j["log_growth"]),
                float(pv_j["log_growth_constant"]),
                float(pb["primary"]["protection_p"]),
                float(pb["primary"]["holm"][1]),
                2,
                "FAILED",
                FT_LATE_PEAK,
                f"Round-13 Primary Test 2 (EVOLUTION JOINT 12-country protection): drawdown improved ({100 * pv_j['max_fall_pct']:.1f}% vs. {100 * pv_j['max_fall_constant_pct']:.1f}%, Holm p={pb['primary']['holm'][1]:.4f}), "
                f"but failed mandatory non-inferior growth gate (cumulative log growth {pv_j['log_growth']:.2f} < {pv_j['log_growth_constant']:.2f}, growth_not_lower={pb['primary']['growth_not_lower']}).",
                paper_ref("sec-macro-shares"),
                "research/round-13-strategy/test13.json",
                primary_metric_override=(
                    "max_drawdown_fraction",
                    float(pv_j["max_fall_pct"]),
                    float(pv_j["max_fall_constant_pct"]),
                    float(pv_j["max_fall_pct"]) - float(pv_j["max_fall_constant_pct"]),
                ),
            )

    # test13.json["highs"]: 8 historical peaks pre-crash alarm multiples
    for ev_name, hb in t13["highs"].items():
        ej_h = float(hb["at_high"]["EVOLUTION JOINT"])
        ep_h = float(hb["at_high"]["EVOLUTION PRICE"])
        sw_h = float(hb["at_high"]["SWING"])
        add_net(
            "S16",
            "Strategy Test 9 — Exogenous Macro-Credit Structural Networks",
            "Pre-Peak Macro-Credit Warning Multiples (8 Historical Crashes)",
            f"Macro-Joint Peak Ratio ({ev_name} {hb['series']} peak {hb['high']})",
            "JOINT vs. PRICE & SWING at exact pre-crash peak",
            "peak_timing_diagnostic",
            f"{hb['series']} equity index",
            f"{hb['high']} to {hb['low']} (depth {100 * hb['depth']:.1f}%)",
            1,
            None,
            "Training collapse base rate (ratio = 1.0)",
            None,
            None,
            None,
            None,
            f"SWING={sw_h:.2f}x; EVOLUTION_PRICE={ep_h:.2f}x; yr_before_JOINT={hb['year_before_mean']['EVOLUTION JOINT']:.2f}x",
            None,
            float(hb["depth"]),
            None,
            None,
            None,
            None,
            None,
            None,
            "EXPLORATORY_ONLY",
            FT_LATE_PEAK if ej_h < 1.0 else FT_NONE,
            f"Peak diagnostic '{ev_name}' ({hb['series']} high {hb['high']}, fall {100 * hb['depth']:.1f}%): EVOLUTION JOINT stood at {ej_h:.2f}x training base rate (EVOLUTION PRICE={ep_h:.2f}x, SWING={sw_h:.2f}x).",
            paper_ref("sec-macro-shares"),
            "research/round-13-strategy/test13.json",
            primary_metric_override=(
                "alarm_to_baserate_ratio_at_peak",
                ej_h,
                1.0,
                ej_h - 1.0,
            ),
        )

    # test13.json["usual"]: 14 five-year causal training collapse base rates (1960..2025)
    usual_vals = [float(v) for v in t13["usual"].values()]
    add_net(
        "S16",
        "Strategy Test 9 — Exogenous Macro-Credit Structural Networks",
        "Causal 5-Year Refit Base-Rate Schedule (test13.json['usual'])",
        "US 50-Series Causal Collapse Base Rate (1960-2025 refits)",
        "Historical empirical collapse frequency prior",
        "control",
        "50 US market & industry equity series",
        "14 five-year refit cutoffs (1960 to 2025)",
        len(usual_vals),
        mean_of(usual_vals),
        "Constant base-rate reference",
        None,
        None,
        None,
        None,
        f"1960={t13['usual']['1960']:.3f}; 1990={t13['usual']['1990']:.3f}; 2025={t13['usual']['2025']:.3f}",
        None,
        None,
        None,
        None,
        None,
        None,
        None,
        None,
        "CONTROL",
        FT_NONE,
        f"Causal US training collapse base rate across 14 five-year refit cutoffs (1960..2025): mean={mean_of(usual_vals):.4f}, range=[{min(usual_vals):.4f}, {max(usual_vals):.4f}].",
        "round-13-strategy/test13.py",
        "research/round-13-strategy/test13.json",
        primary_metric_override=("collapse_base_rate", mean_of(usual_vals), None, None),
    )

    # test13.json["inputs_logit_joint"]: all 42 single-feature weights across 14 five-year refits
    feat_names = parse_round13_feature_names()
    cuts = sorted(t13["inputs_logit_joint"].keys(), key=int)
    for f_idx, fname in enumerate(feat_names):
        w_all = [float(t13["inputs_logit_joint"][c][f_idx]) for c in cuts]
        w_pre = [
            float(t13["inputs_logit_joint"][c][f_idx]) for c in cuts if int(c) < 1990
        ]
        w_post = [
            float(t13["inputs_logit_joint"][c][f_idx]) for c in cuts if int(c) >= 1990
        ]
        m_all = mean_of(w_all) or 0.0
        m_pre = mean_of(w_pre) or 0.0
        m_post = mean_of(w_post) or 0.0
        f_kind = fname.split(":")[0] if ":" in fname else "intercept"
        sign_flipped = (m_pre * m_post) < 0 and f_kind == "macro"
        add_net(
            "S16",
            "Strategy Test 9 — Exogenous Macro-Credit Structural Networks",
            "LOGIT JOINT Standardized Feature Weights Across 14 Refits",
            f"LOGIT JOINT weight #{f_idx + 1:02d}: {fname}",
            f_kind.upper(),
            "feature_weight_diagnostic",
            "50 US market & industry equity series",
            "14 five-year refits (1960 to 2025)",
            len(cuts),
            None,
            "Zero weight (0.0)",
            None,
            None,
            None,
            None,
            f"pre1990_mean={m_pre:+.4f}; post1990_mean={m_post:+.4f}; 2025={w_all[-1]:+.4f}",
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            "EXPLORATORY_ONLY",
            FT_DILUTION if sign_flipped else FT_NONE,
            f"Standardized LOGIT JOINT coefficient for '{fname}' across 14 causal refits: overall mean={m_all:+.4f} (1960-1985 mean={m_pre:+.4f}, 1990-2025 mean={m_post:+.4f}, range=[{min(w_all):+.4f}, {max(w_all):+.4f}]).",
            paper_ref("sec-macro-shares"),
            "research/round-13-strategy/test13.json",
            primary_metric_override=("standardized_logit_weight", m_all, 0.0, m_all),
        )

    # later13.json: 389-coin crypto transfer (4 models) + Chicago Fed NFCI check (2 models)
    c13 = l13["coins"]
    sw_c13 = float(c13["detection"]["SWING"]["auc"])
    for mk, dv in c13["detection"].items():
        is_sw = mk == "SWING"
        add_net(
            "S16",
            "Strategy Test 9 — Exogenous Macro-Credit Structural Networks",
            "Zero-Retraining 389-Coin Crypto Transfer (later13.json)",
            f"{mk} [389 Coins]",
            mk.split()[-1] if not is_sw else "PRICE",
            "benchmark" if is_sw else "cross_asset_transfer_check",
            f"{c13['coins']} cryptocurrencies ({c13['cases']:,} weekly cases)",
            "2021-03 to 2026-10",
            int(c13["cases"]),
            float(c13["collapses"]),
            f"SWING (AUC={sw_c13:.4f})",
            float(dv["auc"]),
            sw_c13,
            dv.get("gain_over_swing", 0.0),
            None,
            f"BTC_AUC={c13['bitcoin']['auc'][mk]:.3f}; across_wk={c13['across_weeks'][mk]:+.3f}",
            None,
            None,
            None,
            None,
            None,
            dv.get("p_two_sided", dv.get("p_chance")),
            None,
            None,
            "BENCHMARK" if is_sw else "FAILED",
            FT_NONE if is_sw else FT_NONTRANSFER,
            f"Zero-retraining transfer of US-equity '{mk}' to {c13['coins']} coins: AUC={dv['auc']:.4f} vs. SWING {sw_c13:.4f} (delta={dv.get('gain_over_swing', 0.0):+.4f}, two-sided p={num_text(dv.get('p_two_sided'))}).",
            paper_ref("sec-macro-shares"),
            "research/round-13-strategy/later13.json",
        )

    nfci = l13["nfci"]
    sw_nf = float(nfci["detection"]["SWING"]["auc"])
    for mk, dv in nfci["detection"].items():
        is_sw = mk == "SWING"
        add_net(
            "S16",
            "Strategy Test 9 — Exogenous Macro-Credit Structural Networks",
            "Chicago Fed NFCI Broad Financial-Conditions Check (later13.json)",
            f"{mk} [12 Fresh Countries]",
            "PRICE" if is_sw else "SWING + Chicago Fed NFCI (105 financial indicators)",
            "benchmark" if is_sw else "nfci_stress_index_check",
            "12 untouched single-country equity indices",
            "1990-01-03 to 2026-10-30",
            int(nfci["cases"]),
            float(t13["fresh"]["collapses"]),
            f"SWING (AUC={sw_nf:.4f})",
            float(dv["auc"]),
            sw_nf,
            dv.get("gain_over_swing", 0.0),
            None,
            f"95% CI [{dv['ci95'][0]:.3f}, {dv['ci95'][1]:.3f}]",
            None,
            None,
            None,
            None,
            None,
            dv.get("p_two_sided", dv.get("p_chance")),
            None,
            None,
            "BENCHMARK" if is_sw else "FAILED",
            FT_NONE if is_sw else FT_DILUTION,
            f"Chicago Fed NFCI check '{mk}' on 12 untouched countries: AUC={dv['auc']:.4f} vs. SWING {sw_nf:.4f} (delta={dv.get('gain_over_swing', 0.0):+.4f}, two-sided p={num_text(dv.get('p_two_sided'))}).",
            paper_ref("sec-macro-shares"),
            "research/round-13-strategy/later13.json",
        )

    return net_rows, master_rows


# ---------------------------------------------------------------------------
# 6. Executive Summary (Sheet 01) & Failure Taxonomy (Sheet 07) & Dictionary (Sheet 08)
# ---------------------------------------------------------------------------


def silent_peaks(t12: dict[str, Any]) -> tuple[int, int]:
    """Count World highs at which every one of the ten networks stood below its usual level."""
    not_networks = {"SWING", "LOGIT", "COMMITTEE"}
    silent = 0
    for event in t12["events"].values():
        ratios = [
            float(m["at_high"])
            for name, m in event["models"].items()
            if name not in not_networks
        ]
        if len(ratios) != 10:
            raise ValueError(f"Expected ten networks at each high, found {len(ratios)}")
        silent += all(r < 1.0 for r in ratios)
    return silent, len(t12["events"])


def build_executive_summary(
    master_rows: list[dict[str, Any]],
    sheet4_rows: list[dict[str, Any]],
    stage17_opt: dict[str, Any] | None,
) -> list[dict[str, Any]]:
    """Build Stage-by-Stage overview (Sheet 01) directly from ingested artifact rows."""
    by_stage = Counter(r["stage_id"] for r in master_rows)

    def reg_pick(
        rnd: str, run: str | None = "first run", kind: str | None = "test"
    ) -> list[dict[str, Any]]:
        return [
            r
            for r in sheet4_rows
            if r["round"] == rnd
            and (run is None or r["run"] == run)
            and (kind is None or r["kind"] == kind)
        ]

    # S01: primary_backtest rows in S01
    s01_prim = [
        r
        for r in master_rows
        if r["stage_id"] == "S01" and r["role_or_kind"] == "primary_backtest"
    ]
    s01_pass = sum(1 for r in s01_prim if r["verdict"] == "PASSED")

    # S02: First comparison, corrected price, counted as in REGISTER.md Table 2.
    s02_prim = reg_pick(
        "first comparison", "price of November 13, 2026 corrected", None
    )
    s02_pass = sum(1 for r in s02_prim if r["register_verdict"] == "passed")

    # S03: Round 1 development (12) + confirmation first run (7) = 19 primary first-run tests
    s03_dev = reg_pick("round 1, development")
    s03_conf = reg_pick("round 1, confirmation")
    s03_prim_n = len(s03_dev) + len(s03_conf)
    s03_pass_n = sum(1 for r in s03_dev + s03_conf if r["register_verdict"] == "passed")

    # S04: Round 2 (12 primary tests, 3 passed)
    s04_prim = reg_pick("round 2")
    s04_pass = sum(1 for r in s04_prim if r["register_verdict"] == "passed")

    # S05: Round 3 first-run primary tests (48 direction + 16 new targets + 8 other networks + 3 adaptive = 75)
    s05_prim = (
        reg_pick("round 3, direction")
        + reg_pick("round 3, new targets")
        + reg_pick("round 3, other networks")
        + reg_pick("round 3, adaptive versions")
    )
    s05_pass = sum(1 for r in s05_prim if r["register_verdict"] == "passed")

    # S06: Round 4 (63 primary tests + 2 coin follow-up = 65; 0 beat published models)
    s06_prim = (
        reg_pick("round 4, networks")
        + reg_pick("round 4, risk models")
        + reg_pick("round 4, economic data")
        + reg_pick("follow-up to round 4, other coins")
    )
    s06_pass = sum(1 for r in s06_prim if r["verdict"] == "PASSED")

    # S07: Round 5 (30 primary tests + 2 short-memory follow-up = 32; 0 survived round-wide Holm over 30)
    s07_prim = (
        reg_pick("round 5, swings")
        + reg_pick("round 5, swings from five-minute prices")
        + reg_pick("round 5, option index")
        + reg_pick("round 5, value of a better forecast")
        + reg_pick("follow-up to round 5, shorter memory")
    )
    s07_pass = sum(1 for r in s07_prim if r["verdict"] == "PASSED")

    def strategy_prim(sid: str) -> tuple[int, int]:
        rows = [
            r
            for r in master_rows
            if r["stage_id"] == sid and r["role_or_kind"] == "primary_test"
        ]
        return len(rows), sum(1 for r in rows if r["verdict"] == "PASSED")

    first = [r for r in sheet4_rows if r["run"] == "first run"]

    def tally(rows: list[dict[str, Any]], verdict: str) -> str:
        return f"{sum(1 for r in rows if r['verdict'] == verdict)}/{len(rows)}"

    # Facts for the headlines, read from the same artifacts as the rows.
    collapse = load_json("paper/figures/inputs/collapse-causes.json")
    causes = {v["name"]: v["runs"] for v in collapse["versions"]}
    zero_days = {
        k: [int(r["days_median_mining_power_zero"]) for r in runs]
        for k, runs in causes.items()
    }
    basis = next(r for r in s01_prim if "basis" in r["target_or_task"])
    basis_ratio = basis["model_metric_value"] / basis["benchmark_metric_value"]
    coupled = [r for r in s01_prim if "v2.1.0" in r["model_name"]]
    coupled_lost = sum(1 for r in coupled if r["verdict"] != "PASSED")

    s02_size = [r for r in s02_prim if r["question"] == "size of the price change"]
    s02_open = sum(1 for r in s02_prim if r["register_verdict"] == "no test")
    s03_later = [
        reg_pick("round 1, confirmation", run, "repeat")
        for run in ("day of the $0.06 trades replaced", "Bitstamp data")
    ]
    s04_names = ", ".join(
        f"{r['question']} ({r['horizon']})"
        for r in s04_prim
        if r["verdict"] == "PASSED"
    )
    s04_n = max(int(r["n"]) for r in s04_prim if r["n"] is not None)
    s06_main = [r for r in s06_prim if not r["round"].startswith("follow-up")]
    s06_useful = sum(
        1 for r in s06_main if r["register_verdict"] == "useful, not better"
    )
    s06_side = [
        r
        for r in first
        if r["kind"] == "side test" and r["register_verdict"] == "better"
    ]
    s06_invalid = sum(1 for r in s06_side if r["verdict"] == "INVALIDATED_BIAS")
    s07_main = [r for r in s07_prim if not r["round"].startswith("follow-up")]
    s07_blend = next(r for r in s07_main if r["register_verdict"] == "better")

    r5 = load_json("research/round-5-strategy/results.json")
    btc_usd = float(r5["hold"]["BTC"]["final"])
    causal5 = load_json("research/checks/strategy-correction/causal.json")[
        "baseline (frozen setting)"
    ]
    nocycle5 = load_json("research/round-5-strategy/nocycle.json")["frozen setting"]
    r6 = load_json("research/round-6-strategy/results6.json")["results"]
    r7 = load_json("research/round-7-strategy/results7.json")["btc"]
    ind7 = load_json("research/round-7-strategy/ind7.json")
    c8 = load_json("research/round-8-strategy/chance8.json")
    clock8 = load_json("research/round-8-strategy/rules8.json")["rules"][
        "Halving clock"
    ]
    e9 = load_json("research/round-9-strategy/eval9.json")["value"]
    ch9 = load_json("research/round-9-strategy/chimps9.json")
    family9 = [k for k, v in ch9.items() if v.get("holm") is not None]
    shift9 = holm_adjust({k: float(e9[k]["p_itself"]) for k in family9})
    shift9_pass = [k for k, p in shift9.items() if p < 0.05]
    lead9 = "Rhythm + bubble network"
    j10 = load_json("research/round-10-strategy/joint10.json")
    g10 = load_json("research/round-10-strategy/general10.json")["versions"]["either"]
    e11 = load_json("research/round-11-strategy/eval11.json")
    f11 = load_json("research/round-11-strategy/fair11.json")
    t12 = load_json("research/round-12-strategy/test12-test.json")
    t13 = load_json("research/round-13-strategy/test13.json")["fresh"]
    l13 = load_json("research/round-13-strategy/later13.json")["coins"]
    s11_prim = [
        r
        for r in master_rows
        if r["stage_id"] == "S11" and r["role_or_kind"] == "primary_test"
    ]
    s11_hits = [float(r["model_metric_value"]) for r in s11_prim]
    s11_holm = min(float(r["holm_corrected_p_value"]) for r in s11_prim)
    holm7 = holm_adjust(
        {k: float(r7[k]["luck"]) for k in ("RELIABLE", "NET keeps learning")}
    )
    silent, peaks = silent_peaks(t12)

    stage_defs = [
        (
            "S01",
            "Coupled Simulation",
            "Coupled PoW Simulation Backtest (M3: v1.2.0 & v2.1.0 vs. Simple Rules, Post-Mortem & Shapley)",
            "2026-02-18 to 2026-12-06 (292 days); BTC PoW, ETFs, CME, MSTR, 9 miners",
            len(s01_prim),
            s01_pass,
            f"Simple rules beat the coupled v2.1.0 hindcast on {coupled_lost}/{len(coupled)} measures (only the CME basis was better, {basis_ratio:.3f}x) and the frozen v1.2.0 curve on the twelfth. The simulated collapse did not happen. Post-mortem with known outcome: without fund withdrawals and forced sales by leveraged traders, days without median mining power fall from {min(zero_days['control'])}-{max(zero_days['control'])} to {max(zero_days['nofundsmargin'])} across six seeds.",
            FT_CASCADE,
            "paper/figures/inputs",
            paper_ref("sec-app-failed", "sec-scorecard-results", "sec-causes"),
        ),
        (
            "S02",
            "Forecasting",
            "First Comparison — Standard Models vs. Simple Rules",
            "2025-01-12 to 2026-12-06; BTC price, swings, and consensus epochs",
            len(s02_prim),
            s02_pass,
            f"{s02_pass}/{len(s02_prim)} register entries passed: the next difficulty change with 50% and 75% of the blocks known. {tally(s02_size, 'PASSED')} forecasts of the size of the price change passed. {s02_open} of the {len(s02_prim)} entries is a 292-day price band without a formal test.",
            FT_MARTINGALE,
            "research/first-comparison",
            "REGISTER.md Table 3; " + paper_ref("sec-app-first"),
        ),
        (
            "S03",
            "Forecasting",
            "Round 1 — Own Models: Development and Confirmation (2016-2022)",
            "2016-07 to 2026-12; Coinbase and Bitstamp BTC prices, difficulty",
            s03_prim_n,
            s03_pass_n,
            f"{tally(s03_dev, 'PASSED')} development tests met the rule for both later periods; {tally(s03_conf, 'PASSED')} passed in the first confirmation run, which one day with trades at $0.06 decided. With that day replaced, {tally(s03_later[0], 'PASSED')} passed, and on Bitstamp data {tally(s03_later[1], 'PASSED')}, among them the five published forecasts. This table counts first runs only.",
            FT_HOLM,
            "research/round-1",
            "REGISTER.md Tables 4-5; " + paper_ref("sec-test-forecast"),
        ),
        (
            "S04",
            "Forecasting",
            "Round 2 — Dedicated Models for Network, Flow, Fee & Tail-Fall Targets",
            f"2019 to 2026 (up to {s04_n:,} cases); BTC price risk, fees, difficulty, flows",
            len(s04_prim),
            s04_pass,
            f"{tally(s04_prim, 'PASSED')} primary tests passed: {s04_names}. With the five forecasts of round 1, they form the eight published risk and network forecasts.",
            FT_HOLM,
            "research/round-2",
            "REGISTER.md Table 6; " + paper_ref("sec-test-forecast"),
        ),
        (
            "S05",
            "Forecasting",
            "Round 3 — Price Direction, New Targets, Other Coins & Adaptive Windows",
            "2016 to 2026; BTC and six other coins (ETH, LTC, XRP, BCH, ETC, XLM)",
            len(s05_prim),
            s05_pass,
            f"{tally(reg_pick('round 3, direction'), 'PASSED')} tests of the price direction passed, {tally(reg_pick('round 3, new targets'), 'PASSED')} of new targets (trading volume, daily span), {tally(reg_pick('round 3, other networks'), 'PASSED')} on other coins in the first run, and {tally(reg_pick('round 3, adaptive versions'), 'PASSED')} adaptive versions against the simple rules, none reliably better than the published models.",
            FT_MARTINGALE,
            "research/round-3-direction, round-3-horizon, round-3-adaptive",
            "REGISTER.md Tables 7-10; "
            + paper_ref(
                "sec-price-direction", "sec-volume", "sec-coins", "sec-adaptive"
            ),
        ),
        (
            "S06",
            "Forecasting",
            "Round 4 — Neural Networks, Tail-Risk Models, Global Economy & 5-Coin Follow-up",
            "2020-01 to 2026-12; BTC, economic series, and five other coins",
            len(s06_prim),
            s06_pass,
            f"{tally(s06_main, 'PASSED')} tests beat the published models; {s06_useful} beat the simple rules only. Outside this family, {len(s06_side)} side tests on the typical day met their rule, but {s06_invalid} of these came from networks that failed a control with shuffled outcomes. The follow-up on five coins failed as well.",
            FT_DILUTION,
            "research/round-4-neural, round-4-risk, round-4-global, round-4-coins",
            "REGISTER.md Tables 11-15; " + paper_ref("sec-more", "sec-more-details"),
        ),
        (
            "S07",
            "Forecasting",
            "Round 5 — Larger Networks, 5-Min Prices, Option Index, Economic Value & Short Memory",
            "2020-01 to 2026-12; BTC daily and 5-minute prices, option index; five other coins",
            len(s07_prim),
            s07_pass,
            f"{tally(s07_main, 'PASSED')} survived one correction over the round. {s07_blend['candidate']} met its own rule (Holm p={s07_blend['p_better_corrected_in_family']:.3f} in its family, {s07_blend['p_better_corrected_over_30']:.3f} over the round), but its statistical models alone do as well. A swing forecast with a 5% lower error did not earn reliably more, and shorter memory did not help on other coins.",
            FT_FRICTION,
            "research/round-5-networks, round-5-value, round-5-memory",
            "REGISTER.md Tables 16-20; " + paper_ref("sec-more", "sec-more-details"),
        ),
    ]

    strategy_stage_meta = [
        (
            "S08",
            "Trading Strategy",
            "Strategy Test 1 — Prices, Volatility & Halving Grid (231 Settings + Leakage Repair)",
            "2020-01-02 to 2026-12-23 ($100k start; choice on 2016-2019); BTC / MSCI World / US T-bills",
            f"The setting chosen on 2016-2019 ended at {money(causal5['old']['final'])} as run and {money(causal5['fixed']['final'])} after removing future halving dates, against {money(btc_usd)} for holding BTC; not significant against shifted calls (p={causal5['old']['luck']:.4f}, after the fix {causal5['fixed']['luck']:.4f}). Without the halving clock it ended at {money(nocycle5['final'])}.",
            FT_LOOKAHEAD,
            "research/round-5-strategy",
            "STRATEGIES.md Tables 1-3",
        ),
        (
            "S09",
            "Trading Strategy",
            "Strategy Test 2 — 47 Mostly Economic Inputs, With and Without the Halving",
            "2020-01-02 to 2026-12-23; BTC / MSCI World / US T-bills (26 planned + 16 later models)",
            f"Neither main model was significant: NO CALENDAR {money(r6['NO CALENDAR']['final'])} (Holm p={r6['NO CALENDAR']['holm']:.4f}), WITH CALENDAR † {money(r6['WITH CALENDAR']['final'])} (Holm p={r6['WITH CALENDAR']['holm']:.4f}; † used the unknown future halving date). Economic data gave an alarm in 2022, but none for the fall that began in October 2025.",
            FT_DILUTION,
            "research/round-6-strategy",
            "STRATEGIES.md Tables 4-5",
        ),
        (
            "S10",
            "Trading Strategy",
            "Strategy Test 3 — Reliable Indicators, Networks Trained Further & Other Coins",
            "2020-01-02 to 2026-12-23; BTC, ETH, LTC / MSCI World / US T-bills",
            f"Both main models narrowly missed 5% after correction: RELIABLE {money(r7['RELIABLE']['final'])} (Holm p={holm7['RELIABLE']:.4f}), NET keeps learning {money(r7['NET keeps learning']['final'])} (Holm p={holm7['NET keeps learning']:.4f}). No more indicators kept their sign than by chance (p={min(v['p'] for v in ind7.values()):.2f}-{max(v['p'] for v in ind7.values()):.2f}). Monthly training was worse than the untouched network in all nine runs on BTC and LTC and better in all nine on ETH.",
            FT_DILUTION,
            "research/round-7-strategy",
            "STRATEGIES.md Tables 6-8; " + paper_ref("sec-nets-strategy"),
        ),
        (
            "S11",
            "Trading Strategy",
            "Strategy Test 4 — Unweighted Daily Calls vs. Chance, 20 Crude Rules & Combined Networks",
            f"2020-01-02 to 2026-12-23 ({int(s11_prim[0]['sample_size_n']):,} scored days); BTC / MSCI World / US T-bills",
            f"No planned model called reliably better than shifted calls: right on {100 * min(s11_hits):.0f}-{100 * max(s11_hits):.0f}% of days against {100 * c8['always_bitcoin']['hit']:.0f}% for always saying Bitcoin, smallest Holm p={s11_holm:.2f}. The model-free halving clock made {money(clock8['final'])}. Of eight combinations of rhythm and network, seven were worse than the rhythm in all nine runs; the best was better in four.",
            FT_NONTRANSFER,
            "research/round-8-strategy",
            paper_ref("sec-chance", "sec-crude", "sec-settings", "sec-hybrid"),
        ),
        (
            "S12",
            "Trading Strategy",
            "Strategy Test 5 — Dollar-Weighted Value of the Calls & 98-Market Bubble Network",
            "2020-01-02 to 2026-12-23; BTC / MSCI World / US T-bills; five other coins",
            f"{sum(1 for k in family9 if ch9[k]['holm'] < 0.05)}/{len(family9)} models beat 10,000 uniform random strategies after correction (catalog pass rule; PLAN.txt sets no single-null threshold), among them the leading model ({money(e9[lead9]['final'])}, Holm p={ch9[lead9]['holm']:.3f}); under empirical asset-share matching only Boosted trees passes (Holm p=0.031). Against their own shifted calls, only {', '.join(shift9_pass)} passes. All years were known, and the model-free halving clock made {money(clock8['final'])}.",
            FT_LOOKAHEAD,
            "research/round-9-strategy",
            paper_ref("sec-money", "sec-worth", "sec-other-coins"),
        ),
        (
            "S13",
            "Trading Strategy",
            "Strategy Test 6 — Joint Model (Leading Model OR Stress) & 98 Markets",
            "2014-01-02 to 2026-12-23; BTC, five surviving coins, and 98 other markets",
            f"The joint model ({money(j10['value']['Either alarm']['final'])}, largest fall {100 * abs(j10['value']['Either alarm']['fall']):.0f}%) met the criterion of the plan: better than the leading model in {j10['models']['Either alarm']['better_than_leading_mean']}/9 training runs. This is no proof: the years were known, the gain comes almost entirely from 2021 (shift p={j10['gain']['against the leading model']['p']:.3f}), and on other markets the rule beat holding on only {g10['better']}/{g10['of']} (p={g10['p']:.2f}).",
            FT_NONTRANSFER,
            "research/round-10-strategy",
            paper_ref("sec-joint-result", "sec-coins-decision", "sec-general"),
        ),
        (
            "S14",
            "Trading Strategy",
            "Strategy Test 7 — Alarm Without a Rhythm & Coins Including the Failed Ones",
            f"2019 to 2026; {e11['coins']} scored coin histories ({f11['coins']['delisted']} ended early) and all eligible Binance pairs",
            f"Both main tests failed: the storm network had AUC {e11['detection']['Storm network']['auc']:.3f} against {e11['detection']['Swing only']['auc']:.3f} for the swing (p={e11['primary']['detection_p']:.3f}), and its protection had Holm p={e11['primary']['holm'][1]:.3f}. The strategy 'best coin' ended at {money(f11['Best coin, five survivors']['later'][0])} with five surviving coins, {money(f11['Best coin, all still traded']['later'][0])} with all coins still traded, and {money(f11['Best coin, all coins']['later'][0])} with all coins.",
            FT_SURVIVOR,
            "research/round-11-strategy",
            paper_ref("sec-storm", "sec-coins-decision"),
        ),
        (
            "S15",
            "Structural Crash Network",
            "Strategy Test 8 — Ten Kinds of Networks on a Century of Shares",
            f"1926 to 2026 (validation 1960-1989; test 1990-2026 on 54 series, {t12['cases']:,} weekly cases)",
            f"Both main tests failed: {t12['candidate']} had AUC {t12['detection'][t12['candidate']]['auc']:.3f} against {t12['detection']['SWING']['auc']:.3f} for the swing (p={t12['primary']['detection_p']:.3f}), and its protection had Holm p={t12['primary']['holm'][1]:.4f} with lower growth. At {silent}/{peaks} highs of the World index, all ten networks stood below their usual level.",
            FT_LATE_PEAK,
            "research/round-12-strategy",
            paper_ref("sec-shares", "sec-ten-models"),
        ),
        (
            "S16",
            "Structural Crash Network",
            "Strategy Test 9 — 14 US Interest-Rate, Credit & Valuation Inputs",
            f"1926 to October 2026 (validation 1960-1989; test 1990-2026 on {len(t13['series'])} untouched countries, {t13['cases']:,} weekly cases); {l13['coins']} coins",
            f"Both main tests failed: EVOLUTION JOINT had AUC {t13['detection']['EVOLUTION JOINT']['auc']:.3f} against {t13['detection']['SWING']['auc']:.3f} for the swing (p={t13['primary']['detection_p']:.3f}) and {t13['detection']['EVOLUTION PRICE']['auc']:.3f} without the new inputs. Its falls were smaller (Holm p={t13['primary']['holm'][1]:.4f}), but growth was lower ({t13['protection']['EVOLUTION JOINT']['log_growth']:.2f} against {t13['protection']['EVOLUTION JOINT']['log_growth_constant']:.2f}), so the test failed its second condition.",
            FT_DILUTION,
            "research/round-13-strategy",
            paper_ref("sec-macro-shares"),
        ),
    ]

    for sid, dom, sname, per, headline, mech, sdir, pref in strategy_stage_meta:
        p_cnt, pass_cnt = strategy_prim(sid)
        stage_defs.append(
            (sid, dom, sname, per, p_cnt, pass_cnt, headline, mech, sdir, pref)
        )

    exec_rows: list[dict[str, Any]] = []
    for sid, dom, sname, per, p_cnt, pass_cnt, headline, mech, sdir, pref in stage_defs:
        fail_cnt = p_cnt - pass_cnt
        rate = round(100.0 * pass_cnt / p_cnt, 2) if p_cnt else 0.0
        exec_rows.append(
            {
                "stage_id": sid,
                "domain": dom,
                "stage_name": sname,
                "period_and_universe": per,
                "total_documented_rows": by_stage[sid],
                "primary_tests_count": p_cnt,
                "passed_count": pass_cnt,
                "failed_or_non_superior_count": fail_cnt,
                "pass_rate_pct": rate,
                "headline_outcome": headline,
                "dominant_failure_mechanism": mech,
                "source_directory": sdir,
                "paper_reference": pref,
            }
        )

    if stage17_opt is not None:
        exec_rows.append(stage17_opt)

    exec_rows.extend(network_decisions()[1])
    tot_docs = sum(int(r["total_documented_rows"]) for r in exec_rows)
    tot_prim = sum(int(r["primary_tests_count"]) for r in exec_rows)
    tot_pass = sum(int(r["passed_count"]) for r in exec_rows)
    tot_fail = sum(int(r["failed_or_non_superior_count"]) for r in exec_rows)
    exec_rows.append(
        {
            "stage_id": "TOTAL",
            "domain": "All Domains",
            "stage_name": f"Program-Wide Total Across All {len(exec_rows)} Empirical Stages",
            "period_and_universe": "1926-2026 equities & macro; 2011-2026 BTC, PoW consensus, 551 crypto pairs, 98 global markets",
            "total_documented_rows": tot_docs,
            "primary_tests_count": tot_prim,
            "passed_count": tot_pass,
            "failed_or_non_superior_count": tot_fail,
            "pass_rate_pct": round(100.0 * tot_pass / tot_prim, 2) if tot_prim else 0.0,
            "headline_outcome": (
                f"{tot_pass}/{tot_prim} main tests planned before the run met the catalog rule ({100.0 * tot_pass / tot_prim:.2f}%); "
                f"{tot_fail} did not (24/326 = 7.36% excluding post-hoc S01 simple-rule benchmarks; 22/338 = 6.51% requiring dual-null S12 passage; "
                f"26/338 = 7.69% restoring the original within-family S07 pass). The {tot_docs:,} rows also hold settings, seeds, benchmarks, controls, and checks, so they are not {tot_docs:,} independent models."
            ),
            "dominant_failure_mechanism": "See 07_Failure_Taxonomy",
            "source_directory": "paper/figures/inputs + research/*",
            "paper_reference": "paper.qmd",
        }
    )
    return exec_rows


def build_failure_taxonomy(master_rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Build Sheet 07 (9 structured empirical failure modes) with live artifact metrics."""
    cat_counts = Counter(r["failure_category"] for r in master_rows)
    cat_stages: dict[str, list[str]] = {}
    for r in master_rows:
        fc = r["failure_category"]
        if fc != FT_NONE:
            cat_stages.setdefault(fc, [])
            if r["stage_id"] not in cat_stages[fc]:
                cat_stages[fc].append(r["stage_id"])

    cc = load_json("paper/figures/inputs/collapse-causes.json")
    causes = {v["name"]: v["runs"][0] for v in cc["versions"]}
    ctl, repaired = causes["control"], causes["nofundsmargin"]
    r5 = load_json("research/round-5-strategy/results.json")
    btc_usd = float(r5["hold"]["BTC"]["final"])
    causal5 = load_json("research/checks/strategy-correction/causal.json")[
        "baseline (frozen setting)"
    ]
    nocyc5 = load_json("research/round-5-strategy/nocycle.json")["frozen setting"]
    r7_net = load_json("research/round-7-strategy/results7.json")["btc"]["NET frozen"]
    clock8 = load_json("research/round-8-strategy/rules8.json")["rules"][
        "Halving clock"
    ]
    c8 = load_json("research/round-8-strategy/chance8.json")["models"]
    j10 = load_json("research/round-10-strategy/joint10.json")["value"]["Either alarm"]
    gen10 = load_json("research/round-10-strategy/general10.json")["versions"]["either"]
    fair11 = load_json("research/round-11-strategy/fair11.json")
    t12 = load_json("research/round-12-strategy/test12-test.json")
    val13 = load_json("research/round-13-strategy/val13.json")["models"]
    t13 = load_json("research/round-13-strategy/test13.json")["fresh"]
    det13, prot13 = t13["detection"], t13["protection"]["EVOLUTION JOINT"]
    p12 = t12["protection"][t12["candidate"]]
    silent, peaks = silent_peaks(t12)
    reg = load_json("research/register.json")["entries"]
    blend = next(r for r in reg if r["id"] == "T1099")
    value_tests = [
        r
        for r in reg
        if r["round"] == "round 5, value of a better forecast" and r["kind"] == "test"
    ]
    price_tests = [
        r
        for r in reg
        if r["kind"] == "test"
        and (
            r["question"] == "size of the price change"
            or r["question"].startswith("direction of the price")
        )
    ]
    price_passed = sum(1 for r in price_tests if r["verdict"] in ("passed", "better"))
    size_best = max(
        (
            r
            for r in price_tests
            if r["question"] == "size of the price change"
            and r["gain_percent"] is not None
        ),
        key=lambda r: r["gain_percent"],
    )
    c8_best = min(c8, key=lambda k: c8[k]["p_hit"])

    specs = [
        (
            "FT-01",
            FT_CASCADE,
            "The coupled simulation lets fund withdrawals and forced sales feed on falling prices, without inflows and without gradual shutdown of miners, so price and mining power collapse in the model.",
            "Frozen v1.2.0 stress curve; coupled simulation v2.1.0 and its counterfactual versions",
            f"Coupled simulation as tested: median final price ${ctl['final_price_usd']['q50']:,.2f}, {ctl['days_median_mining_power_zero']} days without median mining power",
            f"Observed final price ${cc['observed_final_price_usd']:,.2f}; without fund withdrawals and forced sales by leveraged traders ${repaired['final_price_usd']['q50']:,.2f} and {repaired['days_median_mining_power_zero']} such days",
            "paper/figures/inputs/table3-scorecard.json; paper/figures/inputs/collapse-causes.json",
        ),
        (
            "FT-02",
            FT_MARTINGALE,
            "The size and the direction of price changes could not be forecast from public prices, flows, on-chain, or economic data at horizons of 1 to 30 days.",
            "First comparison, price models; Round 3, direction of the price; Round 4, economic data",
            f"Largest error reduction for the size of the price change: {size_best['gain_percent']:+.2f}% ({size_best['id']}, {size_best['horizon']}, raw p={size_best['p']:.2f})",
            f"{price_passed}/{len(price_tests)} first-run tests of size or direction passed; Holm p of that largest gain={size_best['p_corrected']:.2f}",
            "research/register.json",
        ),
        (
            "FT-03",
            FT_HOLM,
            "Many tests, settings, or later ideas were tried, so some look good by chance. Such results do not survive a correction for the number of tries, or were never corrected.",
            "Round 1 development; Round 5 average of networks and statistical models (T1099); grid of 231 settings in Strategy Test 1",
            f"T1099: Holm p={blend['p_corrected']:.4f} within its family; best of 231 settings in hindsight {money(r5['hindsight']['final'])}",
            f"T1099: Holm p={blend['p_better_corrected_over_30']:.4f} over the whole round; setting chosen in advance {money(causal5['fixed']['final'])} after the halving correction",
            "research/register.json; research/round-5-strategy/results.json; research/checks/strategy-correction/causal.json",
        ),
        (
            "FT-04",
            FT_DILUTION,
            "Larger networks, repeated training, and additional economic inputs fitted the training or validation years better but did not beat simpler models on later data.",
            "Round 4 networks and economic data; networks trained further in Strategy Test 3; EVOLUTION JOINT in Strategy Test 9",
            f"EVOLUTION JOINT on 1960-1989 US validation: {val13['EVOLUTION JOINT']['gain_bits']:+.4f} bits against SWING, AUC {val13['EVOLUTION JOINT']['auc']:.3f} against {val13['SWING']['auc']:.3f}",
            f"On {len(t13['series'])} untouched countries, 1990-2026: {det13['EVOLUTION JOINT']['gain_bits']:+.4f} bits, AUC {det13['EVOLUTION JOINT']['auc']:.3f} against {det13['SWING']['auc']:.3f} for SWING (p={t13['primary']['detection_p']:.3f}) and {det13['EVOLUTION PRICE']['auc']:.3f} without the economic inputs",
            "research/round-13-strategy/val13.json; research/round-13-strategy/test13.json",
        ),
        (
            "FT-05",
            FT_LOOKAHEAD,
            "The model used information that nobody had, such as the date of the next halving, failed a control with shuffled outcomes, or did no better than a calendar rule without a model.",
            "Strategy Test 1 models with the halving; networks N2 and N3 of Round 4; halving clock of Strategy Test 4",
            f"Strategy Test 1, chosen setting with future halving dates: {money(causal5['old']['final'])}",
            f"With causal halving dates {money(causal5['fixed']['final'])} (shift p={causal5['fixed']['luck']:.4f}); without the halving {money(nocyc5['final'])}; holding BTC {money(btc_usd)}; halving clock without a model {money(clock8['final'])}",
            "research/checks/strategy-correction/causal.json; research/round-5-strategy/nocycle.json; research/round-8-strategy/rules8.json",
        ),
        (
            "FT-06",
            FT_NONTRANSFER,
            "The gain rests on one or two episodes or on one market and does not carry over to other periods, coins, or markets.",
            "Daily calls of Strategy Test 4; joint model of Strategy Test 6 on 98 other markets; shorter memory of Round 5 on other coins",
            f"Joint model on Bitcoin, 2020-2026: {money(j10['final'])}, largest fall {100 * j10['fall']:.1f}%",
            f"Same rule on 98 other markets: better than holding on {gen10['better']}/{gen10['of']}, median {gen10['median_doublings']:+.3f} doublings, p={gen10['p']:.3f}. Daily calls counted without weights: smallest raw p={c8[c8_best]['p_hit']:.3f} ({c8_best}), none significant after correction",
            "research/round-10-strategy/general10.json; research/round-8-strategy/chance8.json",
        ),
        (
            "FT-07",
            FT_SURVIVOR,
            "Strategies that choose among coins look good when only coins known to have survived are allowed. Real choices also include coins that later failed.",
            "'Best coin' and 'Basket' of Strategy Tests 6 and 7; transfer to five surviving coins in Strategy Tests 5 and 6",
            f"Best coin among five survivors: {money(fair11['Best coin, five survivors']['later'][0])}; basket {money(fair11['Basket, five survivors']['later'][0])}",
            f"Best coin among all coins still traded: {money(fair11['Best coin, all still traded']['later'][0])}; among all coins {money(fair11['Best coin, all coins']['later'][0])}. Basket of all coins {money(fair11['Basket, all coins']['later'][0])}",
            "research/round-11-strategy/fair11.json",
        ),
        (
            "FT-08",
            FT_LATE_PEAK,
            "Alarms rise only after prices have started to swing. At the high before a fall they are low, so they reduce falls late and cost growth.",
            f"{t12['candidate']} in Strategy Test 8 and EVOLUTION JOINT in Strategy Test 9, protection tests; alarms at the highs of the World index",
            f"Mean largest fall against a constant share: {t12['candidate']} {100 * p12['fall']:.1f}% against {100 * p12['fall_constant']:.1f}%; EVOLUTION JOINT {100 * prot13['max_fall_pct']:.1f}% against {100 * prot13['max_fall_constant_pct']:.1f}%",
            f"Log growth against a constant share: {p12['growth']:.2f} against {p12['growth_constant']:.2f}; {prot13['log_growth']:.2f} against {prot13['log_growth_constant']:.2f}. All ten networks were below their usual level at {silent}/{peaks} World highs",
            "research/round-12-strategy/test12-test.json; research/round-13-strategy/test13.json",
        ),
        (
            "FT-09",
            FT_FRICTION,
            "Trading costs and late trades consume the gain, or a better forecast of swings does not turn into a better return.",
            "Value tests of Round 5 (T1117-T1120); untouched network of Strategy Test 3 with late trades",
            f"Artificial forecast with a 5% lower error; untouched network {money(r7_net['final'])} with trades on time",
            f"{sum(1 for r in value_tests if r['verdict'] != 'failed')}/{len(value_tests)} value tests passed after costs of 0.10% per trade (smallest p={min(r['p'] for r in value_tests):.3f}); untouched network {money(r7_net['late'][-1])} with trades five days late",
            "research/register.json; research/round-7-strategy/results7.json",
        ),
    ]

    tax_rows: list[dict[str, Any]] = []
    for tid, fcat, mech, examples, apparent, corrected, path in specs:
        tax_rows.append(
            {
                "trap_id": tid,
                "failure_category": fcat,
                "mechanism_and_statistical_cause": mech,
                "affected_stages": ", ".join(cat_stages.get(fcat, [])),
                "affected_model_count": cat_counts[fcat],
                "illustrative_failed_models": examples,
                "apparent_uncorrected_metric": apparent,
                "corrected_or_out_of_sample_metric": corrected,
                "diagnostic_evidence_path": path,
            }
        )
    return tax_rows


# Column metadata definitions for Sheet 08 (exact 1-to-1 coverage of sheets 01..08).
COLUMN_META: dict[str, list[tuple[str, str, str, str]]] = {
    "01_Executive_Summary": [
        (
            "stage_id",
            "string",
            "identifier",
            "Canonical empirical stage code (S01..S16, optional S17, plus TOTAL).",
        ),
        (
            "domain",
            "string",
            "category",
            "Research domain: Coupled Simulation, Forecasting, Trading Strategy, or Structural Crash Network.",
        ),
        ("stage_name", "string", "text", "Descriptive stage or strategy-test title."),
        (
            "period_and_universe",
            "string",
            "date range & assets",
            "Evaluation window, sample size, and market universe covered by the stage.",
        ),
        (
            "total_documented_rows",
            "integer",
            "count",
            "Total rows belonging to this stage in 02_All_Models_Master.",
        ),
        (
            "primary_tests_count",
            "integer",
            "count",
            "Tests that the plan of the stage named as main tests, or scorecard comparisons in S01.",
        ),
        (
            "passed_count",
            "integer",
            "count",
            "Main tests that met the rule of their plan, including its correction for several tests where the plan has one.",
        ),
        (
            "failed_or_non_superior_count",
            "integer",
            "count",
            "primary_tests_count minus passed_count.",
        ),
        (
            "pass_rate_pct",
            "float",
            "percent [0, 100]",
            "Primary-test pass rate: 100 * passed_count / primary_tests_count.",
        ),
        (
            "headline_outcome",
            "string",
            "text",
            "Concise quantitative summary of what passed, what failed, and why.",
        ),
        (
            "dominant_failure_mechanism",
            "string",
            "enum",
            "Code from 07_Failure_Taxonomy that describes most failures of the stage.",
        ),
        (
            "source_directory",
            "string",
            "repo path",
            "Repository directory holding the committed JSON/CSV outputs and programs for the stage.",
        ),
        (
            "paper_reference",
            "string",
            "section/table",
            "Tables of REGISTER.md or STRATEGIES.md and anchors of the sections in paper/paper.qmd.",
        ),
    ],
    "02_All_Models_Master": [
        (
            "entry_id",
            "string",
            "identifier",
            "Unique row identifier across the entire workbook (SIM-*, T0001..T1132, STR-*, NET-*).",
        ),
        ("domain", "string", "category", "Research domain of the model or test row."),
        (
            "stage_id",
            "string",
            "identifier",
            "Foreign key to 01_Executive_Summary.stage_id (S01..S16/S17).",
        ),
        (
            "stage_or_round",
            "string",
            "text",
            "Round or strategy-test label from the underlying study.",
        ),
        (
            "test_family",
            "string",
            "text",
            "Sub-family or statistical multiplicity group within the round.",
        ),
        (
            "target_or_task",
            "string",
            "text",
            "Predicted quantity, portfolio allocation task, or crash event definition.",
        ),
        (
            "horizon",
            "string",
            "duration",
            "Forecast horizon, trajectory length, or decision cadence.",
        ),
        (
            "asset_universe",
            "string",
            "assets",
            "Evaluated asset(s), consensus series, coin universe, or equity panel.",
        ),
        (
            "evaluation_period",
            "string",
            "ISO dates",
            "Calendar period over which the primary metric is scored.",
        ),
        (
            "sample_size_n",
            "integer",
            "observations",
            "Number of scored days, consensus epochs, weekly cases, coins, or coalition runs.",
        ),
        (
            "model_name",
            "string",
            "text",
            "Specific candidate model, strategy variant, counterfactual, or Shapley coalition label.",
        ),
        (
            "architecture_family",
            "string",
            "category",
            "Mathematical or machine-learning model family.",
        ),
        (
            "feature_inputs",
            "string",
            "text",
            "Input variables, lag structure, or modified structural scenario parameters.",
        ),
        (
            "role_or_kind",
            "string",
            "enum",
            "Protocol role: primary_test, primary_backtest, test, repeat, candidate, check, benchmark, control, etc.",
        ),
        (
            "benchmark_comparator",
            "string",
            "text",
            "Zero-parameter simple rule, published baseline, passive asset hold, or SWING comparator.",
        ),
        (
            "primary_metric_name",
            "string",
            "metric name",
            "Name of the primary quantitative evaluation metric.",
        ),
        (
            "model_metric_value",
            "float",
            "metric units",
            "Candidate model value on primary_metric_name.",
        ),
        (
            "benchmark_metric_value",
            "float",
            "metric units",
            "Comparator value on the same metric; empty if the row has no comparator on that metric.",
        ),
        (
            "gain_or_delta",
            "float",
            "metric units",
            "Difference to the comparator; positive favors the model. For losses such as RMSE it is comparator minus model, otherwise model minus comparator. Empty if the difference is no gain.",
        ),
        (
            "secondary_metrics",
            "string",
            "key=value list",
            "Further named values of the row.",
        ),
        (
            "raw_p_value",
            "float",
            "probability [0, 1]",
            "p-value before correction, against the comparator or against chance as stated in the diagnosis.",
        ),
        (
            "holm_corrected_p_value",
            "float",
            "probability [0, 1]",
            "p-value after Holm's correction over the family of the plan; rounds 4 and 5 use the whole round.",
        ),
        (
            "family_size_m",
            "integer",
            "count",
            "Number of tests in the family of the plan.",
        ),
        (
            "verdict",
            "string",
            "enum",
            "PASSED (met the rule of its own plan; this alone is no proof of skill), FAILED, FAILED_AFTER_HOLM (raw p below 0.05 only), USEFUL_NOT_BETTER (beats simple rules or chance, not the stronger model), INVALIDATED_BIAS, EXPLORATORY_ONLY, BENCHMARK, CONTROL.",
        ),
        (
            "failure_category",
            "string",
            "enum",
            "Code from 07_Failure_Taxonomy, or NONE. Assigned by the rules in build_supplementary.py as a reading aid; it is not itself a test result.",
        ),
        (
            "detailed_diagnosis",
            "string",
            "text",
            "Result of the row in words, with its main numbers.",
        ),
        (
            "paper_coverage",
            "string",
            "section/table",
            "Where the result is reported: paper anchor, register table, or README.",
        ),
        (
            "source_artifact_path",
            "string",
            "repo path",
            'Repository path of the JSON or CSV file with the values; several paths are separated by "; ".',
        ),
        (
            "rule_origin",
            "string",
            "enum",
            "Origin of the headline pass rule: plan (fixed in the round's PLAN.txt before the run), catalog (codified in the catalog or post-hoc scorecard: S01 simple-rule benchmarks, S07 round-wide 30-test Holm gate, S12 uniform random-strategy single-null rule), or non_primary (secondary, diagnostic, sensitivity, benchmark, or control row).",
        ),
        (
            "plan_reference",
            "string",
            "repo path",
            "Repository path to the governing pre-run plan (research/*/PLAN*.txt) or post-hoc scorecard contract (configuration/backtest-policy.json for S01). Non-empty and verified on disk for every headline main-test row.",
        ),
        (
            "matched_mechanism_control",
            "string",
            "enum",
            "Mechanism-control pairing class: matched_static_twin (S22 Round 19 seven frozen/static-topology twins with paired 95% block-bootstrap CIs), mechanism_ablation (S23 Round 20 equal-initial-size fixed random cyclic graphs, NN1-only argmax, and settling ablations; simulation link-ablation/repair counterfactuals), rule_or_statistical_baseline (Rounds 12, 13, 15, 16, 17, 18 and forecast/strategy baselines without matched frozen twins), or not_applicable.",
        ),
    ],
    "03_Coupled_Simulations": [
        (
            "entry_id",
            "string",
            "identifier",
            "Unique coupled-simulation row ID (SIM-0001..).",
        ),
        (
            "stage_id",
            "string",
            "identifier",
            "Stage code (S01, or S17 when Round 14 artifacts are present).",
        ),
        (
            "sub_group",
            "string",
            "category",
            "Scorecard benchmark, structural contrast, counterfactual post-mortem, or Shapley attribution.",
        ),
        (
            "model_or_variant",
            "string",
            "text",
            "Simulation version, counterfactual variant, or engine coalition.",
        ),
        (
            "role_or_kind",
            "string",
            "enum",
            "Protocol role (primary_backtest, structural_diagnostic, counterfactual_summary, counterfactual_seed_run, shapley_*).",
        ),
        (
            "target_estimand",
            "string",
            "text",
            "Empirical PoW, market, miner, pool, or institutional-flow target.",
        ),
        (
            "evaluation_regime",
            "string",
            "text",
            "Calendar hindcast, binned stress curve, retarget window, or 32-coalition factorial.",
        ),
        ("evaluation_period", "string", "ISO dates", "Evaluation date range."),
        (
            "sample_size_n",
            "integer",
            "observations",
            "Scored days, bins, windows, seeds, or coalitions.",
        ),
        (
            "benchmark_comparator",
            "string",
            "text",
            "Simple persistence/target/zero benchmark, observed close, or legacy v1.2.0 baseline.",
        ),
        (
            "primary_metric_name",
            "string",
            "metric name",
            "Primary loss or attribution estimand (RMSE, equal_bin_rmse, shapley_mean, etc.).",
        ),
        (
            "model_metric_value",
            "float",
            "metric units",
            "Simulation score or Shapley effect value.",
        ),
        (
            "benchmark_metric_value",
            "float",
            "metric units",
            "Comparator value on the same metric: error of the simple rule, or legacy outflow. Empty if there is none.",
        ),
        (
            "error_ratio",
            "float",
            "ratio",
            "Error of the model divided by the error of the simple rule; below 1 the model is better.",
        ),
        (
            "terminal_price_q05_usd",
            "float",
            "USD",
            "5% quantile of the simulated final price (post-mortem runs).",
        ),
        (
            "terminal_price_q50_usd",
            "float",
            "USD",
            "Median of the simulated final price (post-mortem runs).",
        ),
        (
            "terminal_price_q95_usd",
            "float",
            "USD",
            "95% quantile of the simulated final price (post-mortem runs).",
        ),
        (
            "price_pinball_loss_usd",
            "float",
            "USD",
            "Pinball loss of the simulated price (post-mortem runs).",
        ),
        (
            "pinball_loss_q05",
            "float",
            "metric units",
            "Mean pinball loss of the 5% quantile.",
        ),
        (
            "pinball_loss_q50",
            "float",
            "metric units",
            "Mean pinball loss of the median.",
        ),
        (
            "pinball_loss_q95",
            "float",
            "metric units",
            "Mean pinball loss of the 95% quantile.",
        ),
        (
            "coverage_90",
            "float",
            "fraction [0, 1]",
            "Share of outcomes inside the central 90% band; 0.9 is ideal.",
        ),
        (
            "spearman_rank",
            "float",
            "correlation [-1, 1]",
            "Rank correlation between simulation and comparison series.",
        ),
        (
            "mean_signed_difference",
            "float",
            "metric units",
            "Mean of simulation minus comparison.",
        ),
        (
            "max_abs_difference",
            "float",
            "metric units",
            "Largest absolute difference over the bins.",
        ),
        (
            "weighted_rmse",
            "float",
            "metric units",
            "RMSE with bins weighted by their number of days.",
        ),
        (
            "mse_standard_error",
            "float",
            "squared metric units",
            "Newey-West standard error of the mean squared error.",
        ),
        (
            "shapley_standard_error",
            "float",
            "estimand units",
            "Standard error of the Shapley value or interaction.",
        ),
        (
            "leave_one_out_effect",
            "float",
            "estimand units",
            "Effect of removing one engine from the full model.",
        ),
        (
            "add_one_effect",
            "float",
            "estimand units",
            "Effect of adding one engine to the empty model.",
        ),
        (
            "joint_removal_effect",
            "float",
            "estimand units",
            "Effect of removing both engines of a pair from the full model.",
        ),
        (
            "top_coalition_interaction",
            "float",
            "estimand units",
            "Interaction of the pair within the full model.",
        ),
        (
            "all_engines_disabled_mean",
            "float",
            "estimand units",
            "Mean of the estimand with all five engines disabled.",
        ),
        (
            "all_engines_enabled_mean",
            "float",
            "estimand units",
            "Mean of the estimand with all five engines enabled.",
        ),
        (
            "total_coupling_effect",
            "float",
            "estimand units",
            "All engines enabled minus all disabled.",
        ),
        (
            "days_mining_power_zero",
            "float",
            "days",
            "Days on which the median simulated mining power was zero; for summaries the mean over the seeds.",
        ),
        (
            "changed_settings_or_engine",
            "string",
            "JSON pointer / ID",
            "Modified scenario JSON pointers, scorecard field key, or ablated engine(s).",
        ),
        (
            "verdict",
            "string",
            "enum",
            "PASSED (met the rule of its own plan; this alone is no proof of skill), FAILED, FAILED_AFTER_HOLM (raw p below 0.05 only), USEFUL_NOT_BETTER (beats simple rules or chance, not the stronger model), INVALIDATED_BIAS, EXPLORATORY_ONLY, BENCHMARK, CONTROL.",
        ),
        (
            "failure_category",
            "string",
            "enum",
            "Code from 07_Failure_Taxonomy, or NONE. Assigned by the rules in build_supplementary.py as a reading aid; it is not itself a test result.",
        ),
        (
            "detailed_diagnosis",
            "string",
            "text",
            "Result of the row in words, with its main numbers.",
        ),
        (
            "source_artifact_path",
            "string",
            "repo path",
            "Source JSON/CSV path in paper/figures/inputs/.",
        ),
    ],
    "04_Forecast_Tests_R0_R5": [
        (
            "id",
            "string",
            "identifier",
            "Canonical forecast-register ID (T0001..T1132) from research/register.json.",
        ),
        ("stage_id", "string", "identifier", "Mapped stage ID (S02..S07)."),
        ("round", "string", "text", "Forecast round name from register.json."),
        (
            "run",
            "string",
            "text",
            "Execution run vintage (first run, corrected price, Bitstamp data, etc.).",
        ),
        (
            "kind",
            "string",
            "enum",
            "Register entry kind: test, side test, candidate, repeat, check, or description.",
        ),
        ("question", "string", "text", "Forecast target question."),
        (
            "horizon",
            "string",
            "duration",
            "Prediction horizon (1 day, 7 days, 30 days, next adjustment, etc.).",
        ),
        ("candidate", "string", "text", "Evaluated forecasting model name."),
        (
            "simple_rule",
            "string",
            "text",
            "Best zero-parameter simple rule or baseline comparator.",
        ),
        ("period", "string", "ISO dates", "Primary evaluation period."),
        (
            "n",
            "integer",
            "observations",
            "Sample size in the primary evaluation period.",
        ),
        (
            "gain_percent",
            "float",
            "percent",
            "Percentage loss reduction vs. best simple rule (positive = lower error than simple rule).",
        ),
        (
            "gain_unit",
            "string",
            "unit",
            "Scale of gain (percent or hundredths of FZ0 score).",
        ),
        (
            "edge_points",
            "float",
            "percentage points",
            "Directional accuracy edge in percentage points over benchmark.",
        ),
        (
            "net_return_percent",
            "float",
            "percent/year",
            "Yearly net return after costs of 0.10% per trade, value tests of round 5 only; full period.",
        ),
        (
            "gains_over_simple_rule",
            "string",
            "list",
            "Full-period and half-period percentage gains over simple rules (Rounds 4-5).",
        ),
        (
            "gains_over_published_model",
            "string",
            "list",
            "Full-period and half-period percentage gains over published Round 1-2 models.",
        ),
        (
            "p",
            "float",
            "probability [0, 1]",
            "Raw one-sided p-value against the toughest opponent in the test rule.",
        ),
        (
            "p_corrected",
            "float",
            "probability [0, 1]",
            "Within-family Holm-Bonferroni corrected p-value.",
        ),
        (
            "family_size",
            "integer",
            "count",
            "Size of the within-question or within-round Holm correction family.",
        ),
        (
            "p_against_simple_rules",
            "float",
            "probability [0, 1]",
            "Largest one-sided p-value against simple rules (Rounds 4-5).",
        ),
        (
            "p_against_published_model",
            "float",
            "probability [0, 1]",
            "One-sided p-value against the published Round 1-2 model (Rounds 4-5).",
        ),
        (
            "p_better",
            "float",
            "probability [0, 1]",
            "Raw p-value for beating both simple rules and the published baseline.",
        ),
        (
            "p_better_corrected_in_part",
            "float",
            "probability [0, 1]",
            "Holm-corrected p_better within its Round-4 part.",
        ),
        (
            "p_better_corrected_over_63",
            "float",
            "probability [0, 1]",
            "Round-wide Holm-corrected p_better across all 63 Round-4 primary tests.",
        ),
        (
            "p_better_corrected_in_family",
            "float",
            "probability [0, 1]",
            "Within-family Holm-corrected p_better in Round 5.",
        ),
        (
            "p_better_corrected_over_30",
            "float",
            "probability [0, 1]",
            "Round-wide Holm-corrected p_better across all 30 Round-5 primary tests.",
        ),
        (
            "p_against_regression",
            "float",
            "probability [0, 1]",
            "p-value against linear/HAR regression with the same inputs.",
        ),
        (
            "p_against_cash",
            "float",
            "probability [0, 1]",
            "p-value of net volatility-timed return against cash.",
        ),
        (
            "second_period",
            "string",
            "ISO dates",
            "Secondary validation/holdout period from other_periods[0].",
        ),
        ("second_period_n", "integer", "observations", "Sample size in second_period."),
        (
            "second_period_gain_pct",
            "float",
            "percent",
            "Percentage error reduction in second_period.",
        ),
        (
            "second_period_p",
            "float",
            "probability [0, 1]",
            "Raw one-sided p-value in second_period.",
        ),
        (
            "additional_periods",
            "string",
            "summary",
            "Third/fourth sub-period metrics when len(other_periods) > 1.",
        ),
        (
            "coins_with_a_gain",
            "integer",
            "count",
            "Number of non-BTC coins (out of 5) showing positive error reduction.",
        ),
        (
            "gain_on_five_coins",
            "float",
            "percent",
            "Mean percentage error reduction across the five non-BTC follow-up coins.",
        ),
        (
            "register_verdict",
            "string",
            "text",
            "Original verbatim verdict string in research/register.json.",
        ),
        (
            "verdict",
            "string",
            "enum",
            "PASSED (met the rule of its own plan; this alone is no proof of skill), FAILED, FAILED_AFTER_HOLM (raw p below 0.05 only), USEFUL_NOT_BETTER (beats simple rules or chance, not the stronger model), INVALIDATED_BIAS, EXPLORATORY_ONLY, BENCHMARK, CONTROL.",
        ),
        (
            "failure_category",
            "string",
            "enum",
            "Code from 07_Failure_Taxonomy, or NONE. Assigned by the rules in build_supplementary.py as a reading aid; it is not itself a test result.",
        ),
        (
            "detailed_diagnosis",
            "string",
            "text",
            "Result of the row in words, with its main numbers.",
        ),
        (
            "remark",
            "string",
            "text",
            "Original author remark from research/register.json.",
        ),
        (
            "source",
            "string",
            "repo path",
            "Committed result JSON path under research/.",
        ),
        ("code", "string", "identifier", "Short model/target code in Rounds 4-5."),
    ],
    "05_Trading_Strategies_T1_T7": [
        (
            "entry_id",
            "string",
            "identifier",
            "Unique trading-strategy row ID (STR-0001..).",
        ),
        ("stage_id", "string", "identifier", "Stage code (S08..S14)."),
        (
            "strategy_test",
            "string",
            "text",
            "Strategy Test 1 through Strategy Test 7 label.",
        ),
        (
            "sub_family",
            "string",
            "text",
            "Experimental block or audit sub-group within the strategy test.",
        ),
        (
            "model_name",
            "string",
            "text",
            "Strategy, grid setting, crude rule, or coin-basket variant name.",
        ),
        (
            "architecture_family",
            "string",
            "category",
            "Decision-rule or machine-learning model class.",
        ),
        (
            "feature_inputs",
            "string",
            "text",
            "Signals and threshold/cadence settings driving the allocation call.",
        ),
        (
            "uses_halving_or_rhythm",
            "string",
            "enum",
            "Whether the rule uses exact leaked halving dates, causal halving, learned price rhythm, or none.",
        ),
        (
            "role_or_kind",
            "string",
            "enum",
            "Protocol role (primary_test, grid_candidate, posthoc_wave2, benchmark, survivorship_biased_comparison, etc.).",
        ),
        (
            "asset_universe",
            "string",
            "assets",
            "Traded assets or multi-coin/98-market universe.",
        ),
        ("evaluation_period", "string", "ISO dates", "Backtest evaluation window."),
        (
            "sample_size_n",
            "integer",
            "observations",
            "Scored trading days, coin-day cases, or evaluated markets.",
        ),
        (
            "benchmark_comparator",
            "string",
            "text",
            "Buy-and-hold, circular-shift null, random strategies, or Swing-only comparator.",
        ),
        (
            "primary_metric_name",
            "string",
            "metric name",
            "Primary outcome metric (final_wealth_usd, daily_hit_rate, roc_auc, median_doublings_vs_hold, etc.).",
        ),
        (
            "final_wealth_usd_or_score",
            "float",
            "USD or score",
            "Terminal portfolio value from $100,000 initial capital (or primary score when non-dollar test).",
        ),
        (
            "benchmark_wealth_usd_or_score",
            "float",
            "USD or score",
            "Comparator terminal portfolio value or baseline score.",
        ),
        (
            "mean_delayed_0_5d_usd",
            "float",
            "USD",
            "Mean final value when all trades come 0 to 5 trading days late; empty if not computed.",
        ),
        ("cagr", "float", "fraction per year", "Compound annual growth rate."),
        (
            "annual_volatility",
            "float",
            "fraction per year",
            "Annualized volatility of the daily returns.",
        ),
        (
            "daily_hit_rate",
            "float",
            "fraction [0, 1]",
            "Share of days on which the call named the best asset of the next 30 days.",
        ),
        (
            "fraction_beaten",
            "float",
            "fraction [0, 1]",
            "Share of random strategies, of markets, or of holding runs that the strategy beat; the comparator is named in the row.",
        ),
        (
            "mean_risky_share",
            "float",
            "fraction [0, 1]",
            "Mean share of the money in the risky asset.",
        ),
        (
            "max_drawdown_pct",
            "float",
            "percent [-100, 0]",
            "Worst peak-to-trough portfolio drawdown in percent.",
        ),
        (
            "trades_or_switches",
            "float",
            "count",
            "Number of portfolio asset switches/trades over the evaluation window.",
        ),
        (
            "development_2016_2019_usd",
            "float",
            "USD",
            "Pre-2020 selection-period terminal wealth from $100,000 where applicable.",
        ),
        (
            "secondary_metrics",
            "string",
            "key=value list",
            "Further named values, such as the spread over other settings.",
        ),
        (
            "raw_p_value",
            "float",
            "probability [0, 1]",
            "Unadjusted circular-shift, bootstrap, or random-strategy p-value.",
        ),
        (
            "holm_corrected_p_value",
            "float",
            "probability [0, 1]",
            "p-value after Holm's correction over the family of the plan.",
        ),
        (
            "verdict",
            "string",
            "enum",
            "PASSED (met the rule of its own plan; this alone is no proof of skill), FAILED, FAILED_AFTER_HOLM (raw p below 0.05 only), USEFUL_NOT_BETTER (beats simple rules or chance, not the stronger model), INVALIDATED_BIAS, EXPLORATORY_ONLY, BENCHMARK, CONTROL.",
        ),
        (
            "failure_category",
            "string",
            "enum",
            "Code from 07_Failure_Taxonomy, or NONE. Assigned by the rules in build_supplementary.py as a reading aid; it is not itself a test result.",
        ),
        (
            "detailed_diagnosis",
            "string",
            "text",
            "Result of the row in words, with its main numbers.",
        ),
        (
            "source_artifact_path",
            "string",
            "repo path",
            'Repository path of the result file; several paths are separated by "; ".',
        ),
    ],
    "06_Structural_Crash_Nets_T8_T9": [
        (
            "entry_id",
            "string",
            "identifier",
            "Unique structural-crash-network row ID (NET-0001..).",
        ),
        (
            "stage_id",
            "string",
            "identifier",
            "Stage code (S15 for Round 12, S16 for Round 13).",
        ),
        (
            "strategy_test",
            "string",
            "text",
            "Strategy Test 8 or Strategy Test 9 title.",
        ),
        (
            "sub_panel",
            "string",
            "text",
            "Validation, holdout panel, reproduction control, peak-timing, or single-feature weight block.",
        ),
        (
            "model_name",
            "string",
            "text",
            "Neural/statistical architecture and feature-set variant.",
        ),
        (
            "architecture_family",
            "string",
            "category",
            "Fixed, recurrent, reservoir, or self-rebuilding topology class.",
        ),
        (
            "feature_group",
            "string",
            "category",
            "Input feature block (PRICE, MACRO, JOINT, NFCI, or feature class).",
        ),
        (
            "role_or_kind",
            "string",
            "enum",
            "Protocol role (primary_test, validation_candidate, reproduction_control, peak_timing_diagnostic, etc.).",
        ),
        (
            "asset_universe",
            "string",
            "assets",
            "Evaluated equity series, untouched country indices, MSCI World, or cryptocurrency panel.",
        ),
        (
            "evaluation_period",
            "string",
            "ISO dates",
            "Validation or out-of-sample holdout window.",
        ),
        (
            "sample_size_n",
            "integer",
            "observations",
            "Scored weekly market-cases, series count, or refit cutoffs.",
        ),
        (
            "collapse_base_rate",
            "float",
            "fraction [0, 1]",
            "Share of cases followed by a collapse: at least 10% lower within 63 sessions for shares, at least 30% for coins.",
        ),
        (
            "benchmark_comparator",
            "string",
            "text",
            "SWING, another input set of the same network, or a constant share with the same mean exposure.",
        ),
        (
            "primary_metric_name",
            "string",
            "metric name",
            "Main metric of the row: roc_auc, fall, alarm level at a high, model weight, or control difference.",
        ),
        (
            "primary_metric_value",
            "float",
            "metric units",
            "Value of the model on primary_metric_name.",
        ),
        (
            "primary_benchmark_value",
            "float",
            "metric units",
            "Value of the comparator on primary_metric_name.",
        ),
        (
            "roc_auc",
            "float",
            "AUC [0, 1]",
            "Area under the ROC curve; 0.5 is chance. Empty if the row is no detection result.",
        ),
        (
            "benchmark_auc",
            "float",
            "AUC [0, 1]",
            "AUC of the comparator named in benchmark_comparator; empty if the row is no detection result.",
        ),
        (
            "auc_gain_over_benchmark",
            "float",
            "AUC delta",
            "AUC minus AUC of the comparator; positive means that the model detects better.",
        ),
        (
            "bit_gain_over_swing",
            "float",
            "bits/case",
            "Information gain in bits per weekly case relative to SWING log-loss.",
        ),
        (
            "decade_or_regional_split",
            "string",
            "key=value list",
            "Decade bit-gains (1960s/1970s/1980s), regional AUCs, or 95% confidence intervals.",
        ),
        (
            "mean_equity_share",
            "float",
            "fraction [0, 1]",
            "Mean risky equity allocation maintained by the alarm-weighted position rule.",
        ),
        (
            "max_drawdown_pct",
            "float",
            "percent [-100, 0]",
            "Mean worst peak-to-trough drawdown (%) across panel series.",
        ),
        (
            "constant_share_drawdown_pct",
            "float",
            "percent [-100, 0]",
            "Worst drawdown (%) of a constant equity share with identical average exposure.",
        ),
        (
            "cumulative_log_growth",
            "float",
            "natural log units",
            "Mean cumulative log portfolio growth over the holdout window.",
        ),
        (
            "constant_share_log_growth",
            "float",
            "natural log units",
            "Mean cumulative log growth of the matched constant-exposure benchmark.",
        ),
        (
            "raw_p_value",
            "float",
            "probability [0, 1]",
            "Year-block bootstrap or common-circular-shift p-value.",
        ),
        (
            "holm_corrected_p_value",
            "float",
            "probability [0, 1]",
            "Holm-Bonferroni adjusted p-value across the two predeclared primary tests.",
        ),
        (
            "verdict",
            "string",
            "enum",
            "PASSED (met the rule of its own plan; this alone is no proof of skill), FAILED, FAILED_AFTER_HOLM (raw p below 0.05 only), USEFUL_NOT_BETTER (beats simple rules or chance, not the stronger model), INVALIDATED_BIAS, EXPLORATORY_ONLY, BENCHMARK, CONTROL.",
        ),
        (
            "failure_category",
            "string",
            "enum",
            "Code from 07_Failure_Taxonomy, or NONE. Assigned by the rules in build_supplementary.py as a reading aid; it is not itself a test result.",
        ),
        (
            "detailed_diagnosis",
            "string",
            "text",
            "Result of the row in words, with its main numbers.",
        ),
        (
            "source_artifact_path",
            "string",
            "repo path",
            "Committed JSON artifact path under research/round-12-strategy or round-13-strategy.",
        ),
    ],
    "07_Failure_Taxonomy": [
        (
            "trap_id",
            "string",
            "identifier",
            "Canonical failure-mode identifier (FT-01..FT-09).",
        ),
        (
            "failure_category",
            "string",
            "enum",
            "Standardized failure_category code used across sheets 01..06.",
        ),
        (
            "mechanism_and_statistical_cause",
            "string",
            "text",
            "What goes wrong, in words.",
        ),
        (
            "affected_stages",
            "string",
            "stage list",
            "Empirical stages (S01..S16/S17) containing rows governed by this failure mode.",
        ),
        (
            "affected_model_count",
            "integer",
            "count",
            "Number of rows in 02_All_Models_Master with this code; rows, not independent models.",
        ),
        (
            "illustrative_failed_models",
            "string",
            "text",
            "Representative failed models, strategies, or simulations exhibiting the trap.",
        ),
        (
            "apparent_uncorrected_metric",
            "string",
            "text",
            "Result before the check that exposed the problem.",
        ),
        (
            "corrected_or_out_of_sample_metric",
            "string",
            "text",
            "Result of that check.",
        ),
        (
            "diagnostic_evidence_path",
            "string",
            "repo path",
            "Primary committed JSON/CSV proof artifacts isolating the failure mechanism.",
        ),
    ],
    "08_Column_Dictionary": [
        (
            "sheet_name",
            "string",
            "worksheet title",
            "Exact worksheet tab name in model-outcomes-overview.xlsx.",
        ),
        (
            "column_name",
            "string",
            "field identifier",
            "Exact snake_case column header in row 1 of the worksheet.",
        ),
        (
            "data_type",
            "string",
            "type",
            "Logical data type: string, integer, or float.",
        ),
        (
            "units_or_scale",
            "string",
            "unit",
            "Measurement unit, probability bounds, currency, or enum role.",
        ),
        (
            "definition_and_sign_convention",
            "string",
            "text",
            "Exact field semantics and directional sign convention.",
        ),
    ],
}


# The new sheet uses the master schema: every planned decision is counted once.
COLUMN_META["09_Network_Tests_R15_R20"] = COLUMN_META["02_All_Models_Master"]


def network_decisions():
    """Append the 42 decisions planned before the run across Rounds 15–20, not seed, horizon or cost sensitivities."""
    rows = []
    stages = []

    def stage(code, title, universe, directory, headline, failure):
        stages.append(
            {
                "stage_id": code,
                "domain": "Neural and decision studies",
                "stage_name": title,
                "period_and_universe": universe,
                "total_documented_rows": 0,
                "primary_tests_count": 0,
                "passed_count": 0,
                "failed_or_non_superior_count": 0,
                "pass_rate_pct": 0.0,
                "headline_outcome": headline,
                "dominant_failure_mechanism": failure,
                "source_directory": "research/" + directory,
                "paper_reference": "paper.qmd #sec-nn-field-guide",
            }
        )

    def put(
        task,
        model,
        metric,
        value,
        comparator,
        reference,
        raw,
        adjusted,
        size,
        source,
        note,
        horizon,
        universe,
        period,
        inputs,
        family,
        *,
        allow_multigate_fail=False,
    ):
        s = stages[-1]
        if adjusted < 0.05 and not allow_multigate_fail:
            raise ValueError(
                "Reassess the joint pass conditions before changing the recorded negative findings"
            )
        for k in (
            "total_documented_rows",
            "primary_tests_count",
            "failed_or_non_superior_count",
        ):
            s[k] += 1
        row = {
            "entry_id": f"{s['stage_id']}-{s['primary_tests_count']:02d}",
            "domain": s["domain"],
            "stage_id": s["stage_id"],
            "stage_or_round": s["stage_name"],
            "test_family": family,
            "target_or_task": task,
            "horizon": horizon,
            "asset_universe": universe,
            "evaluation_period": period,
            "sample_size_n": None,
            "model_name": model,
            "architecture_family": s["stage_name"],
            "feature_inputs": inputs,
            "role_or_kind": "primary_test",
            "benchmark_comparator": comparator,
            "primary_metric_name": metric,
            "model_metric_value": value,
            "benchmark_metric_value": reference,
            "gain_or_delta": value - reference,
            "secondary_metrics": note,
            "raw_p_value": raw,
            "holm_corrected_p_value": adjusted,
            "family_size_m": size,
            "verdict": "FAILED",
            "failure_category": s["dominant_failure_mechanism"],
            "detailed_diagnosis": s["headline_outcome"],
            "paper_coverage": s["paper_reference"],
            "source_artifact_path": s["source_directory"] + "/" + source,
        }
        rows.append(row)

    stage(
        "S18",
        "Round 15: self-modification",
        "Equities 1990–2026; crypto 2020–2026",
        "round-15-selfmod",
        "No adjusted win. Better equity ranking did not carry over to coins.",
        FT_NONTRANSFER,
    )
    equity = load_json("research/round-15-selfmod/test15.json")
    crypto = load_json("research/round-15-selfmod/crypto15.json")
    model = equity["candidate"]
    tests = [
        equity["detection"]["models"][model],
        equity["protection"][model],
        crypto["six"]["models"][model],
        crypto["overlay"][model],
    ]
    raw = {str(i): t["p_fall" if i % 2 else "p_gain"] for i, t in enumerate(tests)}
    adj = holm_adjust(raw)
    for i, t in enumerate(tests):
        base = [equity["detection"], crypto["six"]][i // 2]["models"]["SWING"]["auc"]
        put(
            "Protection" if i % 2 else "Detection",
            model,
            "Signed drawdown fraction" if i % 2 else "AUC",
            t["fall" if i % 2 else "auc"],
            "Matched constant share" if i % 2 else "SWING",
            t["fall_constant"] if i % 2 else base,
            raw[str(i)],
            adj[str(i)],
            4,
            "crypto15.json" if i >= 2 else "test15.json",
            "Protection tests timing and requires no loss of growth."
            if i % 2
            else "Ranking, not accuracy.",
            "See Round 15 plan",
            ["Equities", "Equities", "Six coins", "Bitcoin"][i],
            "1990–2026" if i < 2 else "2020–2026",
            "Market and price indicators",
            "Round 15 primary",
        )
    stage(
        "S19",
        "Round 16: time-delay networks",
        "2020–2026; Bitcoin, coins and global markets",
        "round-16-tdnn",
        "No primary win. The decoder failed the implemented shuffled-training control; its thresholds differed from the plan.",
        FT_HOLM,
    )
    test = load_json("research/round-16-tdnn/test16.json")
    primary = test["hypothesis_tests"]["primary_tests"]
    assert len(primary) == 7 and test["hypothesis_tests"]["primary_passed_count"] == 0
    for i, t in enumerate(primary):
        put(
            t["id"],
            test["locked_primary_architecture"],
            t["metric"] + " (difference; positive is better)",
            t["estimate"],
            [
                "HAR",
                "HAR",
                "HAR",
                "Conditional base rate",
                "HAR",
                "HAR",
                "Matched share; timing vs shifts",
            ][i],
            0,
            t["raw_p"],
            t["holm_p"],
            7,
            "test16.json",
            "Selected history: 63 days. Shuffled control failure belongs to the separate decoder.",
            "One-session lag" if i == 6 else ("21 sessions" if i == 5 else "30 days"),
            {4: "Binance coins", 5: "Global markets"}.get(i, "Bitcoin"),
            "2020–2026",
            "Twelve time-series channels",
            "Round 16 primary",
        )
    stage(
        "S20",
        "Round 17: trading rules and neural policies",
        "2020–2026; Bitcoin, world equities and bills",
        "round-17-policy",
        "No rule beat the joint alarm under the plan. No neural policy passed the corrected timing requirement.",
        FT_HOLM,
    )
    report = load_json("research/round-17-policy/test17.json")
    strategies = report["strategies"]
    for rules, group in [(True, "part1_vs_joint"), (False, "part2_btc_standalone")]:
        family = report["verdicts"][group]
        ref = "Joint OR-Alarm Model" if rules else "Always Bitcoin"
        for name, decision in family.items():
            assert not decision[
                "passes_beat_joint_rule" if rules else "passes_btc_standalone"
            ]
            r = strategies[name]
            p = r["paired"]["vs_joint"]["p_paired_shift"] if rules else r["p_itself"]
            adjusted = decision["p_vs_joint_holm" if rules else "holm_p_itself"]
            note = (
                (
                    "Paired timing vs joint"
                    if rules
                    else "Timing vs own shifts, not a p-value against holding"
                )
                + f"; lag-zero drawdown={r['max_dd']:.3%}; turnover={r['ann_turnover']:.2f}x/year"
            )
            put(
                "Rule improvement" if rules else "Standalone skill",
                name,
                "Mean terminal USD from 100000",
                r["mean_later"],
                ref,
                strategies[ref]["mean_later"],
                p,
                adjusted,
                len(family),
                "test17.json",
                note,
                "0–5 sessions of extra delay",
                "BTC / world / bills",
                "2020–2026",
                "Strategy-specific; see Round 17 plan",
                "A: rules" if rules else "B: neural",
            )
    r18 = load_json("research/round-18-horizons/test18.json")
    r18_nn, r18_btc, r18_ridge = (
        money(r18["models_holdout"][name]["portfolio"]["mean_0_5d_final"])
        for name in (
            r18["locked_primary"]["arch"],
            "BUY_HOLD_BTC",
            "RIDGE_RELATIVE_MATCHED_WH",
        )
    )
    stage(
        "S21",
        "Round 18: multi-horizon forecasting and allocation",
        "2020–2026; Bitcoin, world equities and bills",
        "round-18-horizons",
        f"No adjusted primary win (0/6). Pre-2020-locked STATEFUL_HYSTERESIS_NET(63, 252) led neural wealth ({r18_nn} mean 0–5d delay vs. {r18_btc} Bitcoin and {r18_ridge} matched Ridge) but lost on endpoint AUC, exceeded equal-weight drawdown (-66.2% vs. -38.7%), and missed 5% Holm adjustment (min Holm p = 0.1535).",
        FT_HOLM,
    )
    r18_tests = r18["primary_hypothesis_family"]["tests"]
    assert len(r18_tests) == 6 and all(not t["passed"] for t in r18_tests)
    r18_model = f"{r18['locked_primary']['arch']}(W={r18['locked_primary']['W']},H={r18['locked_primary']['H']})"
    for t in r18_tests:
        tid = t["id"]
        det = t["details"]
        if tid == "T1":
            metric, val, comp, ref = (
                "Endpoint 3-pair mean ROC-AUC",
                det["obs_a"],
                "RIDGE_RELATIVE(63,252)",
                det["obs_b"],
            )
            note = f"95% block-bootstrap CI [{det['ci95_low']:.4f}, {det['ci95_high']:.4f}]"
            hz = "252 sessions (63d input)"
        elif tid == "T2":
            metric, val, comp, ref = (
                "Within-horizon path-excursion ROC-AUC",
                det["obs_a"],
                "RIDGE_RELATIVE(63,252)",
                det["obs_b"],
            )
            note = f"95% block-bootstrap CI [{det['ci95_low']:.4f}, {det['ci95_high']:.4f}]"
            hz = "252 sessions (63d input)"
        elif tid == "T3":
            metric, val, comp, ref = (
                "0–5d mean log2 terminal wealth",
                det["mean_log2_a"],
                "RIDGE_RELATIVE(63,252)",
                det["mean_log2_b"],
            )
            note = f"Delta = {det['doublings_diff_0_5d']:+.3f} doublings; guard = 252 sessions"
            hz = "0–5 sessions of extra delay"
        elif tid == "T4":
            metric, val, comp, ref = (
                "Log2 wealth gain vs circular shifts",
                det["doublings_vs_shift"],
                "Overlap-guarded shifts & 10,000 chimpanzees",
                0.0,
            )
            note = f"p_shift={det['p_shift']:.4f}; p_chimp={det['p_chimp']:.4f}; +{det['doublings_vs_chimp']:.3f} dbl vs chimpanzees"
            hz = "Lag-0 timing (guard = 252)"
        elif tid == "T5":
            metric, val, comp, ref = (
                "0–5d mean terminal USD from 100000",
                det["nn_mean_0_5d"],
                f"{det['best_static_name']} & EQUAL_WEIGHT drawdown cap",
                det["best_static_mean_0_5d"],
            )
            note = (
                f"Max drawdown {det['nn_max_dd']:.2%} breached EQUAL_WEIGHT {det['equal_weight_max_dd']:.2%}; "
                f"paired equal-weight shift p={det['paired_vs_equal_weight']['p_paired_shift']:.4f}"
            )
            hz = "0–5 sessions of extra delay"
        else:
            metric, val, comp, ref = (
                "0–5d mean log2 terminal wealth",
                det["mean_log2_a"],
                "JOINT_OR_ALARM",
                det["mean_log2_b"],
            )
            note = f"Delta = {det['doublings_diff_0_5d']:+.3f} doublings vs prior-round Joint OR-Alarm"
            hz = "0–5 sessions of extra delay"
        put(
            tid,
            r18_model,
            metric,
            val,
            comp,
            ref,
            t["p_raw"],
            t["p_holm"],
            6,
            "test18.json",
            note,
            hz,
            "BTC / world / bills",
            "2020–2026",
            "Tier 2 multi-asset & macro-stress channels",
            "Round 18 primary",
        )

    stage(
        "S22",
        "Round 19: self-organizing and self-modifying networks",
        "2020–2026; BTC/world/bills and 3 external panels",
        "round-19-selforg",
        "No primary win (0/7 planned before the run and 0/7 after post-hoc repairs). None beat its static twin on paired 95% CIs, and the four networks meeting Bitcoin wealth/timing gates failed cross-market transfer on both crypto panels.",
        FT_NONTRANSFER,
    )
    r19 = load_json("research/round-19-selforg/test19.json")
    r19_corr = load_json("research/round-19-selforg/correction19.json")
    r19_fam = r19["verdicts"]["primary_family"]
    assert (
        len(r19_fam) == 7
        and r19["verdicts"]["primary_family_passes"] == 0
        and r19_corr["verdict"]["corrected_passes_strict"] == 0
        and r19_corr["verdict"]["corrected_passes_same_delay_btc"] == 0
    )
    btc_ref = r19["strategies"]["Always Bitcoin"]["final"]
    for name, dec in r19_fam.items():
        assert not dec["passes_primary_gate"]
        st = r19["strategies"][name]
        corr_dec = r19_corr["verdict"]["primary_family"][name]
        note = (
            f"Final=${st['final']:,.0f}; max_dd={st['max_dd']:.1%}; turnover={st['ann_turnover']:.1f}x/yr; "
            f"p_chimp_holm={dec['p_chimp_holm']:.4f}; external panels={dec['external_panels_passing']}/3 "
            f"(post-hoc corrected={corr_dec['external_panels_passing']}/3, pass={corr_dec['passes_strict']})"
        )
        put(
            "Self-organizing allocation gate",
            name,
            "0–5d mean terminal USD from 100000",
            st["mean_later"],
            "Always Bitcoin (lag-0) + >=2/3 transfer panels",
            btc_ref,
            dec["p_itself_raw"],
            dec["p_itself_holm"],
            7,
            "test19.json",
            note,
            "0–5 sessions of extra delay",
            "BTC / world / bills + 3 transfer panels",
            "2020–2026",
            "28 multi-asset, volatility, and macro channels",
            "Round 19 primary",
            allow_multigate_fail=True,
        )

    r20_res = load_json("research/round-20-coupled-rust/results20.json")
    r20_ablation = load_json("research/round-20-coupled-rust/ablation20.json")
    r20_ctl = load_json("research/round-20-coupled-rust/controls20.json")
    r20_named = derive_round20_named_figures(r20_res, r20_ablation, r20_ctl)
    stage(
        "S23",
        "Round 20: safe-Rust coupled cyclic dual-NN policies",
        "2020–2026; Bitcoin, world equities and bills",
        "round-20-coupled-rust",
        r20_named["s23_diagnosis"],
        FT_DILUTION,
    )
    assert not r20_res["passed"] and r20_ctl["primary_holm_family_size"] == 9
    for seed in ("01", "02", "03"):
        full_s = r20_res["full"][seed]
        naive_s = r20_ablation[seed]["naive"]
        rand_s = r20_ablation[seed]["fixed_random_cyclic"]
        ctl_s = r20_ctl["by_seed"][seed]
        sh = ctl_s["shift_vs_naive"]
        put(
            f"Seed {seed}: paired circular shift vs NN1-only",
            f"COUPLED_CYCLIC_DUAL_NN(seed={seed})",
            "Terminal net wealth USD from 100000",
            full_s["end"],
            "NN1-only argmax (naive)",
            naive_s["end"],
            sh["p"],
            sh["holm_p"],
            9,
            "controls20.json",
            f"Log gain={sh['log_gain']:+.4f}; switches={full_s['switches']}; max_dd={full_s['max_drawdown']:.2%}; 100% settled",
            "1,753 nonzero lag-0 rotations",
            "BTC / URTH / BIL",
            "2020–2026",
            "1,824 multi-scale causal channels (756 sessions)",
            "Round 20 primary",
        )
        bb = ctl_s["block_bootstrap_L21_vs_fixed_random_cyclic"]
        put(
            f"Seed {seed}: L=21 block bootstrap vs fixed random cyclic",
            f"COUPLED_CYCLIC_DUAL_NN(seed={seed})",
            "Terminal net wealth USD from 100000",
            full_s["end"],
            "Fixed random cyclic network",
            rand_s["end"],
            bb["p"],
            bb["holm_p"],
            9,
            "controls20.json",
            f"Obs log diff={bb['obs_log_diff']:+.4f}; 95% CI [{bb['ci95_log_diff'][0]:.3f}, {bb['ci95_log_diff'][1]:.3f}]; L=63 p={ctl_s['block_bootstrap_L63_sensitivity']['p']:.4f}",
            "4,000 circular 21-session blocks",
            "BTC / URTH / BIL",
            "2020–2026",
            "1,824 multi-scale causal channels (756 sessions)",
            "Round 20 primary",
        )
        rt = ctl_s["random_traders"]
        put(
            f"Seed {seed}: switch-matched random traders",
            f"COUPLED_CYCLIC_DUAL_NN(seed={seed})",
            "Terminal net wealth USD from 100000",
            full_s["end"],
            "10,000 switch-matched random traders & passive BTC",
            r20_res["passive"]["BTC"]["end"],
            rt["p"],
            rt["holm_p"],
            9,
            "controls20.json",
            f"{rt['as_good']:,}/{rt['n']:,} random traders at least as good at {rt['switches']} switches; passive BTC=${r20_res['passive']['BTC']['end']:,.0f}",
            "Lag-0 matched switch count",
            "BTC / URTH / BIL",
            "2020–2026",
            "1,824 multi-scale causal channels (756 sessions)",
            "Round 20 primary",
        )

    assert [s["primary_tests_count"] for s in stages] == [4, 7, 9, 6, 7, 9]
    return rows, stages


def build_column_dictionary() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for sheet_name, cols in COLUMN_META.items():
        for col_name, dtype, units, desc in cols:
            rows.append(
                {
                    "sheet_name": sheet_name,
                    "column_name": col_name,
                    "data_type": dtype,
                    "units_or_scale": units,
                    "definition_and_sign_convention": desc,
                }
            )
    return rows


# ---------------------------------------------------------------------------
# 7. Deterministic Workbook & Companion CSV/JSON Serialization
# ---------------------------------------------------------------------------

HEADER_FILL = PatternFill(fill_type="solid", start_color="1B365D", end_color="1B365D")
ZEBRA_FILL = PatternFill(fill_type="solid", start_color="F8FAFC", end_color="F8FAFC")
TOTAL_FILL = PatternFill(fill_type="solid", start_color="E8EEF5", end_color="E8EEF5")

VERDICT_STYLES: dict[str, tuple[PatternFill, Font]] = {
    "PASSED": (
        PatternFill(fill_type="solid", start_color="E2EFDA", end_color="E2EFDA"),
        Font(name="Calibri", size=10, bold=True, color="1E4620"),
    ),
    "FAILED": (
        PatternFill(fill_type="solid", start_color="FCE4D6", end_color="FCE4D6"),
        Font(name="Calibri", size=10, bold=True, color="7F1D1D"),
    ),
    "INVALIDATED_BIAS": (
        PatternFill(fill_type="solid", start_color="F8CBAD", end_color="F8CBAD"),
        Font(name="Calibri", size=10, bold=True, color="7C2D12"),
    ),
    "FAILED_AFTER_HOLM": (
        PatternFill(fill_type="solid", start_color="FFF2CC", end_color="FFF2CC"),
        Font(name="Calibri", size=10, bold=True, color="713F12"),
    ),
    "USEFUL_NOT_BETTER": (
        PatternFill(fill_type="solid", start_color="FFF2CC", end_color="FFF2CC"),
        Font(name="Calibri", size=10, bold=True, color="713F12"),
    ),
    "EXPLORATORY_ONLY": (
        PatternFill(fill_type="solid", start_color="FFF2CC", end_color="FFF2CC"),
        Font(name="Calibri", size=10, bold=True, color="713F12"),
    ),
    "BENCHMARK": (
        PatternFill(fill_type="solid", start_color="EDEDED", end_color="EDEDED"),
        Font(name="Calibri", size=10, bold=True, color="374151"),
    ),
    "CONTROL": (
        PatternFill(fill_type="solid", start_color="EDEDED", end_color="EDEDED"),
        Font(name="Calibri", size=10, bold=True, color="374151"),
    ),
}

HEADER_FONT = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
BODY_FONT = Font(name="Calibri", size=10, bold=False, color="111827")
TOTAL_FONT = Font(name="Calibri", size=10, bold=True, color="1B365D")

THIN_SIDE = Side(border_style="thin", color="D0D7DE")
NAVY_SIDE = Side(border_style="medium", color="1B365D")
CELL_BORDER = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)
TOTAL_BORDER = Border(left=THIN_SIDE, right=THIN_SIDE, top=NAVY_SIDE, bottom=NAVY_SIDE)

WRAP_KEYWORDS = (
    "diagnosis",
    "outcome",
    "mechanism",
    "remark",
    "definition",
    "models",
    "metric",
    "inputs",
    "comparator",
    "universe",
    "split",
    "periods",
    "name",
    "question",
    "task",
    "reference",
    "directory",
    "coverage",
    "path",
    "cause",
    "stages",
)


def choose_number_format(col_name: str, val: float) -> str:
    if isinstance(val, int):
        return "#,##0"
    low = col_name.lower()
    if low == "p" or low.startswith("p_") or low.endswith(("_p_value", "_p")):
        if 0.0 < abs(val) < 1e-4:
            return "0.00E+00"
        return "0.0000"
    if "pct" in low or "percent" in low:
        return "0.00"
    if abs(val) >= 1000.0:
        return "#,##0.00"
    if 0.0 < abs(val) < 1e-3:
        return "0.00E+00"
    return "0.0000"


def canonicalize_xlsx_bytes(raw_xlsx: bytes) -> bytes:
    """Normalize core.xml timestamps and all ZIP member headers for deterministic SHA-256."""
    in_buf = io.BytesIO(raw_xlsx)
    out_buf = io.BytesIO()
    with zipfile.ZipFile(in_buf, "r") as zin, zipfile.ZipFile(out_buf, "w") as zout:
        for name in sorted(zin.namelist()):
            content = zin.read(name)
            if name == "docProps/core.xml":
                xml_text = content.decode("utf-8")
                # Keep the opening tags: they declare the namespace of their xsi:type attribute.
                for tag, text in (
                    ("dcterms:created", FIXED_ISO_TIMESTAMP),
                    ("dcterms:modified", FIXED_ISO_TIMESTAMP),
                    ("dc:creator", "PoW Security Models"),
                ):
                    xml_text, count = re.subn(
                        rf"(<{tag}[^>]*>).*?(</{tag}>)",
                        rf"\g<1>{text}\g<2>",
                        xml_text,
                        flags=re.DOTALL,
                    )
                    if count != 1:
                        raise ValueError(f"docProps/core.xml holds {count} {tag} tags")
                content = xml_text.encode("utf-8")

            zinfo = zipfile.ZipInfo(filename=name, date_time=FIXED_ZIP_DATETIME)
            zinfo.compress_type = zipfile.ZIP_DEFLATED
            zinfo.create_system = 3
            zinfo.external_attr = 0o100644 << 16
            zout.writestr(
                zinfo, content, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9
            )
    return out_buf.getvalue()


def render_workbook_bytes(sheets: list[tuple[str, list[dict[str, Any]]]]) -> bytes:
    wb = Workbook()
    wb.remove(wb.active)

    for sheet_name, rows in sheets:
        headers = [c[0] for c in COLUMN_META[sheet_name]]
        if rows:
            actual_keys = list(rows[0].keys())
            if actual_keys != headers:
                raise ValueError(
                    f"Schema mismatch on {sheet_name}: {actual_keys} != {headers}"
                )

        ws = wb.create_sheet(title=sheet_name)
        ws.views.sheetView[0].showGridLines = True

        # Header row
        ws.row_dimensions[1].height = 28
        max_widths = [len(h) + 3 for h in headers]
        wrap_flags = [any(k in h.lower() for k in WRAP_KEYWORDS) for h in headers]

        for c_idx, h_text in enumerate(headers, start=1):
            cell = ws.cell(row=1, column=c_idx, value=h_text)
            cell.fill = HEADER_FILL
            cell.font = HEADER_FONT
            cell.border = CELL_BORDER
            cell.alignment = Alignment(
                horizontal="left", vertical="center", wrap_text=True
            )

        # Data rows
        for r_idx, row_dict in enumerate(rows, start=2):
            is_total_row = (
                sheet_name == "01_Executive_Summary"
                and row_dict.get("stage_id") == "TOTAL"
            )
            use_zebra = (r_idx % 2 == 1) and not is_total_row

            for c_idx, col_name in enumerate(headers, start=1):
                val = row_dict.get(col_name)
                cell = ws.cell(row=r_idx, column=c_idx, value=val)
                cell.border = TOTAL_BORDER if is_total_row else CELL_BORDER

                is_num = isinstance(val, (int, float)) and not isinstance(val, bool)
                horiz = "right" if is_num else "left"
                cell.alignment = Alignment(
                    horizontal=horiz,
                    vertical="top",
                    wrap_text=wrap_flags[c_idx - 1] and not is_num,
                )

                if is_num:
                    cell.number_format = choose_number_format(col_name, val)

                if is_total_row:
                    cell.fill = TOTAL_FILL
                    cell.font = TOTAL_FONT
                elif (
                    col_name == "verdict"
                    and isinstance(val, str)
                    and val in VERDICT_STYLES
                ):
                    v_fill, v_font = VERDICT_STYLES[val]
                    cell.fill = v_fill
                    cell.font = v_font
                    cell.alignment = Alignment(
                        horizontal="center", vertical="top", wrap_text=False
                    )
                else:
                    cell.font = BODY_FONT
                    if use_zebra:
                        cell.fill = ZEBRA_FILL

                disp_len = (
                    len(f"{val:,.4f}")
                    if isinstance(val, float)
                    else len(str(val or ""))
                )
                max_widths[c_idx - 1] = max(max_widths[c_idx - 1], disp_len + 2)

        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions

        for c_idx, width in enumerate(max_widths, start=1):
            col_letter = get_column_letter(c_idx)
            capped = max(12, min(52, width))
            ws.column_dimensions[col_letter].width = capped

    raw_buf = io.BytesIO()
    wb.save(raw_buf)
    xlsx_bytes = canonicalize_xlsx_bytes(raw_buf.getvalue())
    check_workbook_opens(xlsx_bytes, sheets)
    return xlsx_bytes


def check_workbook_opens(
    xlsx_bytes: bytes, sheets: list[tuple[str, list[dict[str, Any]]]]
) -> None:
    """Parse every XML part and reopen the workbook; equal bytes alone do not prove a valid file."""
    with zipfile.ZipFile(io.BytesIO(xlsx_bytes)) as archive:
        for name in archive.namelist():
            if name.endswith((".xml", ".rels")):
                ElementTree.fromstring(archive.read(name))
    wb = load_workbook(io.BytesIO(xlsx_bytes), read_only=True)
    try:
        found = [(ws.title, ws.max_row - 1) for ws in wb.worksheets]
    finally:
        wb.close()
    expected = [(name, len(rows)) for name, rows in sheets]
    if found != expected:
        raise ValueError(f"Reopened workbook holds {found}, expected {expected}")


def render_csv_bytes(sheet_name: str, rows: list[dict[str, Any]]) -> bytes:
    headers = [c[0] for c in COLUMN_META[sheet_name]]
    sio = io.StringIO()
    writer = csv.writer(sio, lineterminator="\n")
    writer.writerow(headers)
    for r in rows:
        out_row = []
        for h in headers:
            v = r.get(h)
            if v is None:
                out_row.append("")
            elif isinstance(v, str):
                out_row.append(v.strip())
            else:
                out_row.append(v)
        writer.writerow(out_row)
    return sio.getvalue().encode("utf-8")


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


FORECAST_ROUND_PLAN_MAP: dict[str, str] = {
    "first comparison": "research/first-comparison/PLAN.txt",
    "round 1, development": "research/round-1/PLAN.txt",
    "round 1, confirmation": "research/round-1/PLAN-CONFIRMATION.txt",
    "round 2": "research/round-2/PLAN.txt",
    "rounds 1 and 2, second program": "research/round-2/PLAN.txt",
    "round 3, direction": "research/round-3-direction/PLAN.txt",
    "round 3, new targets": "research/round-3-horizon/PLAN.txt",
    "round 3, other networks": "research/round-3-horizon/PLAN.txt",
    "round 3, adaptive versions": "research/round-3-adaptive/PLAN.txt",
    "round 4, networks": "research/round-4-neural/PLAN.txt",
    "round 4, risk models": "research/round-4-risk/PLAN.txt",
    "round 4, economic data": "research/round-4-global/PLAN.txt",
    "round 4, second program": "research/round-4-common/PLAN.txt",
    "follow-up to round 4, other coins": "research/round-4-coins/PLAN.txt",
    "round 5, swings": "research/round-5-networks/PLAN.txt",
    "round 5, swings from five-minute prices": "research/round-5-networks/PLAN.txt",
    "round 5, option index": "research/round-5-networks/PLAN.txt",
    "round 5, value of a better forecast": "research/round-5-value/PLAN.txt",
    "follow-up to round 5, shorter memory": "research/round-5-memory/PLAN.txt",
}

STAGE_PLAN_MAP: dict[str, str] = {
    "S01": "configuration/backtest-policy.json",
    "S08": "research/round-5-strategy/PLAN.txt",
    "S09": "research/round-6-strategy/PLAN.txt",
    "S10": "research/round-7-strategy/PLAN.txt",
    "S11": "research/round-8-strategy/PLAN.txt",
    "S12": "research/round-9-strategy/PLAN.txt",
    "S13": "research/round-10-strategy/PLAN.txt",
    "S14": "research/round-11-strategy/PLAN.txt",
    "S15": "research/round-12-strategy/PLAN.txt",
    "S16": "research/round-13-strategy/PLAN.txt",
    "S17": "research/round-14-simrepair/PLAN.txt",
    "S18": "research/round-15-selfmod/PLAN.txt",
    "S19": "research/round-16-tdnn/PLAN.txt",
    "S20": "research/round-17-policy/PLAN.txt",
    "S21": "research/round-18-horizons/PLAN.txt",
    "S22": "research/round-19-selforg/PLAN.txt",
    "S23": "research/round-20-coupled-rust/PLAN.txt",
}

FORECAST_HEADLINE_ROUNDS = {
    "round 1, development",
    "round 1, confirmation",
    "round 2",
    "round 3, direction",
    "round 3, new targets",
    "round 3, other networks",
    "round 3, adaptive versions",
    "round 4, networks",
    "round 4, risk models",
    "round 4, economic data",
    "follow-up to round 4, other coins",
    "round 5, swings",
    "round 5, swings from five-minute prices",
    "round 5, option index",
    "round 5, value of a better forecast",
    "follow-up to round 5, shorter memory",
}

S07_ROUND_WIDE_CATALOG_ROUNDS = {
    "round 5, swings",
    "round 5, swings from five-minute prices",
    "round 5, option index",
    "round 5, value of a better forecast",
}


def is_headline_main_test_row(
    row: dict[str, Any], sheet4_by_id: dict[str, dict[str, Any]]
) -> bool:
    """Exact predicate identifying the 338 headline main-test rows across S01..S23."""
    sid = row["stage_id"]
    if sid == "S01":
        return row["role_or_kind"] == "primary_backtest"
    if sid in ("S02", "S03", "S04", "S05", "S06", "S07"):
        s4 = sheet4_by_id.get(row["entry_id"])
        if s4 is None:
            return False
        if s4["round"] == "first comparison":
            return s4["run"] == "price of November 13, 2026 corrected"
        return (
            s4["round"] in FORECAST_HEADLINE_ROUNDS
            and s4["run"] == "first run"
            and s4["kind"] == "test"
        )
    return row["role_or_kind"] == "primary_test"


def classify_matched_mechanism_control(row: dict[str, Any]) -> str:
    """Classify mechanism-control pairing across rounds (F-11)."""
    sid = row["stage_id"]
    role = str(row.get("role_or_kind", ""))
    if sid == "S22":
        return "matched_static_twin"
    if sid == "S23":
        return "mechanism_ablation"
    if sid in ("S01", "S17") and any(
        tok in role or tok in str(row.get("test_family", "")).lower()
        for tok in ("shapley", "ablation", "post_mortem", "repair", "diagnostic")
    ):
        return "mechanism_ablation"
    if row.get("verdict") in ("BENCHMARK", "CONTROL") or role in (
        "benchmark_hold",
        "benchmark_or_posthoc",
        "control",
        "description",
    ):
        return "not_applicable"
    return "rule_or_statistical_baseline"


def annotate_master_governance_columns(
    master_rows: list[dict[str, Any]], sheet4_rows: list[dict[str, Any]]
) -> None:
    """Populate rule_origin, plan_reference, and matched_mechanism_control on master & sheet09 rows."""
    s4_by_id = {r["id"]: r for r in sheet4_rows}
    for row in master_rows:
        sid = row["stage_id"]
        if sid in ("S02", "S03", "S04", "S05", "S06", "S07"):
            s4 = s4_by_id[row["entry_id"]]
            plan_ref = FORECAST_ROUND_PLAN_MAP.get(s4["round"], "")
        else:
            plan_ref = STAGE_PLAN_MAP.get(sid, "")

        if is_headline_main_test_row(row, s4_by_id):
            if (
                sid == "S01"
                or sid == "S12"
                or sid == "S07"
                and s4_by_id[row["entry_id"]]["round"] in S07_ROUND_WIDE_CATALOG_ROUNDS
            ):
                origin = "catalog"
            else:
                origin = "plan"
        else:
            origin = "non_primary"

        row["rule_origin"] = origin
        row["plan_reference"] = plan_ref
        row["matched_mechanism_control"] = classify_matched_mechanism_control(row)


def derive_and_verify_headline_rule_counts(
    master_rows: list[dict[str, Any]],
    sheet4_rows: list[dict[str, Any]],
    *,
    shift9_pass_names: set[str] | None = None,
) -> dict[str, dict[str, Any]]:
    """Derive pass totals under all four D-05 Option A rules and verify plan references (F-03)."""
    s4_by_id = {r["id"]: r for r in sheet4_rows}
    if shift9_pass_names is None:
        e9 = load_json("research/round-9-strategy/eval9.json")["value"]
        ch9 = load_json("research/round-9-strategy/chimps9.json")
        fam9 = [k for k, v in ch9.items() if v.get("holm") is not None]
        sh9 = holm_adjust({k: float(e9[k]["p_itself"]) for k in fam9})
        shift9_pass_names = {k for k, p in sh9.items() if p < 0.05}

    headline_rows = [r for r in master_rows if is_headline_main_test_row(r, s4_by_id)]
    if not headline_rows:
        raise ValueError("No headline main-test rows found")

    for row in headline_rows:
        origin = row.get("rule_origin")
        pref = str(row.get("plan_reference") or "").strip()
        if origin not in ("plan", "catalog"):
            raise ValueError(
                f"Headline main-test row {row['entry_id']} has invalid rule_origin={origin!r}"
            )
        if not pref:
            raise ValueError(
                f"Headline main-test row {row['entry_id']} lacks a plan_reference"
            )
        if not (REPO_ROOT / pref).is_file():
            raise ValueError(
                f"Headline main-test row {row['entry_id']} references missing file {pref!r}"
            )
        if origin == "plan" and "PLAN" not in Path(pref).name:
            raise ValueError(
                f"Plan-origin main-test row {row['entry_id']} must reference a PLAN file, got {pref!r}"
            )

    def summarize(num: int, den: int, desc: str) -> dict[str, Any]:
        return {
            "passed_count": num,
            "primary_tests_count": den,
            "pass_rate_pct": round(100.0 * num / den, 2) if den else 0.0,
            "description": desc,
        }

    cat_den = len(headline_rows)
    cat_pass = sum(1 for r in headline_rows if r["verdict"] == "PASSED")

    no_s01 = [r for r in headline_rows if r["stage_id"] != "S01"]
    no_s01_pass = sum(1 for r in no_s01 if r["verdict"] == "PASSED")

    dual_s12_pass = 0
    for r in headline_rows:
        if r["stage_id"] == "S12":
            if r["verdict"] == "PASSED" and r["model_name"] in shift9_pass_names:
                dual_s12_pass += 1
        elif r["verdict"] == "PASSED":
            dual_s12_pass += 1

    orig_s07_pass = 0
    for r in headline_rows:
        if r["stage_id"] == "S07":
            s4 = s4_by_id[r["entry_id"]]
            if s4["register_verdict"] in ("passed", "better"):
                orig_s07_pass += 1
        elif r["verdict"] == "PASSED":
            orig_s07_pass += 1

    return {
        "catalog_baseline": summarize(
            cat_pass,
            cat_den,
            "Catalog baseline across S01-S23 (includes S01 post-hoc simple-rule benchmarks, S07 round-wide Holm-30 gate, and S12 uniform random-strategy null).",
        ),
        "excluding_posthoc_s01": summarize(
            no_s01_pass,
            len(no_s01),
            "Excluding S01 (12 coupled-simulation scorecard comparisons whose simple-rule benchmarks were codified post-hoc).",
        ),
        "dual_null_s12": summarize(
            dual_s12_pass,
            cat_den,
            "Requiring S12 (Round 9) strategies to pass Holm correction against both the uniform random-strategy null and circular shifted calls.",
        ),
        "restoring_original_s07_plan_rule": summarize(
            orig_s07_pass,
            cat_den,
            "Restoring the within-family S07 (Forecast Round 5) pass (C3, Holm p=0.025 in family of 12) before the round-wide 30-test filter.",
        ),
    }


def verify_holm_p_value_bounds(
    rows: list[dict[str, Any]],
    sheet_name: str,
    *,
    raw_key: str = "raw_p_value",
    holm_key: str = "holm_corrected_p_value",
    family_key: str | None = "family_size_m",
) -> None:
    """Assert raw_p - 1e-12 <= holm_p <= min(1.0, raw_p * family_size) + 1e-12 for every numeric row (F-14)."""
    for row in rows:
        rp = row.get(raw_key)
        hp = row.get(holm_key)
        if rp is None or hp is None or isinstance(rp, bool) or isinstance(hp, bool):
            continue
        raw_f = float(rp)
        holm_f = float(hp)
        rid = row.get("entry_id") or row.get("id") or "<unknown>"
        if not (-1e-12 <= raw_f <= 1.0 + 1e-12):
            raise ValueError(f"{sheet_name} row {rid}: raw_p={raw_f} outside [0, 1]")
        if not (raw_f - 1e-12 <= holm_f <= 1.0 + 1e-12):
            raise ValueError(
                f"{sheet_name} row {rid}: holm_p={holm_f} < raw_p={raw_f} or > 1"
            )
        if family_key is not None and row.get(family_key) is not None:
            m_f = float(row[family_key])
            if m_f < 1.0 - 1e-12:
                raise ValueError(
                    f"{sheet_name} row {rid}: invalid family_size={m_f} < 1"
                )
            hi = min(1.0, raw_f * m_f)
            if not (raw_f - 1e-12 <= holm_f <= hi + 1e-12):
                raise ValueError(
                    f"{sheet_name} row {rid}: holm_p={holm_f} violates [raw_p={raw_f}, min(1, raw_p*{m_f})={hi}]"
                )


def verify_matched_control_column_invariants(master_rows: list[dict[str, Any]]) -> None:
    """Verify matched_mechanism_control distinguishes Round 19 twins and Round 20 ablations from Rounds 12/15/17 (F-11)."""
    twin_stages = {
        r["stage_id"]
        for r in master_rows
        if r.get("matched_mechanism_control") == "matched_static_twin"
    }
    if twin_stages != {"S22"}:
        raise ValueError(
            f"matched_static_twin must appear strictly on S22 (Round 19), found {sorted(twin_stages)}"
        )
    s23_vals = {
        r["matched_mechanism_control"] for r in master_rows if r["stage_id"] == "S23"
    }
    if s23_vals != {"mechanism_ablation"}:
        raise ValueError(
            f"S23 (Round 20) primary rows must carry mechanism_ablation, found {sorted(s23_vals)}"
        )
    for baseline_stage in ("S15", "S18", "S20"):
        prim_vals = {
            r["matched_mechanism_control"]
            for r in master_rows
            if r["stage_id"] == baseline_stage and r["role_or_kind"] == "primary_test"
        }
        if prim_vals != {"rule_or_statistical_baseline"}:
            raise ValueError(
                f"{baseline_stage} primary rows lack matched frozen twins and must be rule_or_statistical_baseline, found {sorted(prim_vals)}"
            )


def get_network_appendix_ledger_lookup() -> list[dict[str, Any]]:
    """Canonical lookup mapping network-appendix dollar citations to their source file, field, and ledger (F-34)."""
    return [
        {
            "concept": "Bitcoin buy-and-hold",
            "displayed_usd": 679308,
            "ledger": "Round 5-19 close-to-close ledger (lag-0 close fills)",
            "artifact": "research/round-17-policy/test17.json",
            "field_path": ("strategies", "Always Bitcoin", "final"),
        },
        {
            "concept": "Bitcoin buy-and-hold",
            "displayed_usd": 660731,
            "ledger": "Round 20 9:30 a.m. ET ledger (lag-0 morning fills)",
            "artifact": "research/round-20-coupled-rust/results20.json",
            "field_path": ("passive", "BTC", "end"),
        },
        {
            "concept": "Joint OR-alarm",
            "displayed_usd": 4542987,
            "ledger": "Round 10/17 close-to-close ledger (lag-0 close fills)",
            "artifact": "research/round-17-policy/test17.json",
            "field_path": ("strategies", "Joint OR-Alarm Model", "final"),
        },
        {
            "concept": "Joint OR-alarm",
            "displayed_usd": 3281569,
            "ledger": "Round 17 close-to-close ledger (0-5d delayed-call mean)",
            "artifact": "research/round-17-policy/test17.json",
            "field_path": ("strategies", "Joint OR-Alarm Model", "mean_later"),
        },
        {
            "concept": "Joint OR-alarm",
            "displayed_usd": 3281440,
            "ledger": "Round 18 step-local prefix-invariant close ledger (0-5d delayed-call mean)",
            "artifact": "research/round-18-horizons/test18.json",
            "field_path": (
                "models_holdout",
                "JOINT_OR_ALARM",
                "portfolio",
                "mean_0_5d_final",
            ),
        },
        {
            "concept": "Round 17 DIFF_WEALTH_POLICY",
            "displayed_usd": 822216,
            "ledger": "Round 17 close-to-close ledger (0-5d delayed-call mean)",
            "artifact": "research/round-17-policy/test17.json",
            "field_path": ("strategies", "DIFF_WEALTH_POLICY", "mean_later"),
        },
        {
            "concept": "Round 17 STATEFUL_HYSTERESIS_NET",
            "displayed_usd": 1261478,
            "ledger": "Round 17 close-to-close ledger (0-5d delayed-call mean)",
            "artifact": "research/round-17-policy/test17.json",
            "field_path": ("strategies", "STATEFUL_HYSTERESIS_NET", "mean_later"),
        },
        {
            "concept": "Round 18 STATEFUL_HYSTERESIS_NET (63,252)",
            "displayed_usd": 819563,
            "ledger": "Round 18 step-local close ledger (lag-0)",
            "artifact": "research/round-18-horizons/test18.json",
            "field_path": (
                "models_holdout",
                "STATEFUL_HYSTERESIS_NET",
                "portfolio",
                "final",
            ),
        },
        {
            "concept": "Round 18 STATEFUL_HYSTERESIS_NET (63,252)",
            "displayed_usd": 779590,
            "ledger": "Round 18 step-local close ledger (0-5d delayed-call mean)",
            "artifact": "research/round-18-horizons/test18.json",
            "field_path": (
                "models_holdout",
                "STATEFUL_HYSTERESIS_NET",
                "portfolio",
                "mean_0_5d_final",
            ),
        },
        {
            "concept": "Round 19 KOHONEN_KSOM_REGIME",
            "displayed_usd": 645962,
            "ledger": "Round 19 close-to-close ledger (lag-0)",
            "artifact": "research/round-19-selforg/test19.json",
            "field_path": ("strategies", "KOHONEN_KSOM_REGIME", "final"),
        },
        {
            "concept": "Round 19 KOHONEN_KSOM_REGIME",
            "displayed_usd": 632281,
            "ledger": "Round 19 close-to-close ledger (0-5d delayed-call mean)",
            "artifact": "research/round-19-selforg/test19.json",
            "field_path": ("strategies", "KOHONEN_KSOM_REGIME", "mean_later"),
        },
        {
            "concept": "Round 19 Static Ridge Policy",
            "displayed_usd": 1233567,
            "ledger": "Round 19 close-to-close ledger (lag-0)",
            "artifact": "research/round-19-selforg/test19.json",
            "field_path": ("strategies", "Static Ridge Policy Baseline", "final"),
        },
        {
            "concept": "Round 19 Static Ridge Policy",
            "displayed_usd": 1021837,
            "ledger": "Round 19 close-to-close ledger (0-5d delayed-call mean)",
            "artifact": "research/round-19-selforg/test19.json",
            "field_path": ("strategies", "Static Ridge Policy Baseline", "mean_later"),
        },
        {
            "concept": "Round 20 MA200 rule",
            "displayed_usd": 626864,
            "ledger": "Round 20 9:30 a.m. ET ledger (lag-0 morning fills)",
            "artifact": "research/round-20-coupled-rust/results20.json",
            "field_path": ("ma200", "end"),
        },
    ]


def verify_network_appendix_ledger_labels(
    lookup: list[dict[str, Any]] | None = None,
    *,
    check_manuscript: bool = True,
) -> None:
    """Verify dollar citations match committed JSON fields and distinct values carry distinct ledger names (F-34)."""
    entries = lookup if lookup is not None else get_network_appendix_ledger_lookup()
    by_concept_ledger: dict[tuple[str, str], int] = {}
    cache: dict[str, Any] = {}
    for item in entries:
        concept = str(item["concept"])
        ledger = str(item["ledger"]).strip()
        disp = int(item["displayed_usd"])
        if not ledger:
            raise ValueError(f"Missing ledger name for {concept} (${disp:,})")
        key = (concept, ledger)
        if key in by_concept_ledger and by_concept_ledger[key] != disp:
            raise ValueError(
                f"Concept {concept!r} has two different dollar values (${by_concept_ledger[key]:,} vs. ${disp:,}) "
                f"under the identical ledger label {ledger!r}"
            )
        by_concept_ledger[key] = disp

        art = item["artifact"]
        if art not in cache:
            cache[art] = load_json(art)
        cur = cache[art]
        for step in item["field_path"]:
            cur = cur[step]
        if round(float(cur)) != disp:
            raise ValueError(
                f"Ledger lookup mismatch on {concept} ({art} {item['field_path']}): "
                f"rounded artifact value {round(float(cur))} != displayed {disp}"
            )

    if check_manuscript and (REPO_ROOT / "paper/paper.qmd").is_file():
        qmd = (REPO_ROOT / "paper/paper.qmd").read_text("utf-8")
        fg_start = qmd.find("## Neural network field guide {#sec-nn-field-guide}")
        fg_end = qmd.find("### Forecasting volatility", max(fg_start, 0))
        if fg_start < 0 or fg_end < 0:
            raise ValueError(
                "Cannot locate #sec-nn-field-guide overview block in paper/paper.qmd"
            )
        fg = qmd[fg_start:fg_end]
        for required_phrase in (
            r"\$3,281,569 for the existing joint alarm (Round 17 0–5-session delay mean; \$4,542,987 at lag zero)",
            r"\$3,281,440 Round 18 step-local 0–5-delay mean",
            r"\$660,731 at 9:30 a.m. fills, versus \$679,308 at close fills",
        ):
            if required_phrase not in fg:
                raise ValueError(
                    f"Missing required F-34 ledger/delay qualifier in #sec-nn-field-guide: {required_phrase}"
                )


def verify_round7_reliable_need3_rule(source: str | None = None) -> None:
    """Exercise the archived selector without importing the training stack."""
    path = REPO_ROOT / "research/round-7-strategy/run7.py"
    tree = ast.parse(
        path.read_text("utf-8") if source is None else source, filename=str(path)
    )
    (reliable,) = (
        n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "reliable"
    )
    defaults = [ast.literal_eval(d) for d in reliable.args.defaults]
    params = dict(
        zip(
            [a.arg for a in reliable.args.args][-len(defaults) :], defaults, strict=True
        )
    )
    if params != {"parts": 4, "need": 3}:
        raise ValueError(f"Expected reliable(..., parts=4, need=3), found {params}")
    (assignment,) = (
        node
        for node in ast.walk(reliable)
        if isinstance(node, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == "ok" for t in node.targets)
    )
    selector = compile(ast.Expression(assignment.value), str(path), "eval")

    # Evaluate the real mask one element at a time; reduce axis 0 across the
    # four periods below. The figure suite also runs the entire NumPy function.
    def sign(value):
        return (value > 0) - (value < 0)

    def where(condition, yes, no):
        return SimpleNamespace(all=lambda axis: yes if condition else no)

    np = SimpleNamespace(isfinite=math.isfinite, sign=sign, where=where)
    for estimates, expected in (
        ((1, 1, 1, 1), (True, True)),
        ((math.nan, -1, -1, -1), (True, False)),
        ((math.nan, 1, 1, -1), (False, False)),
        ((math.nan, math.nan, 1, 1), (False, False)),
    ):
        finite = [v for v in estimates if math.isfinite(v)]
        scope = {
            "__builtins__": {},
            "np": np,
            "parts": params["parts"],
            "have": len(finite),
            "s": sign(sum(map(sign, finite))),
        }
        for need, keep in zip((params["need"], params["parts"]), expected, strict=True):
            selected = all(
                eval(selector, scope, {"S": value, "need": need}) for value in estimates
            )
            if selected != keep:
                raise ValueError(
                    f"run7.py reliable need={need} selected={selected} for {estimates}"
                )


DIAGNOSIS_COLUMNS = (
    "detailed_diagnosis",
    "headline_outcome",
    "dominant_failure_mechanism",
    "apparent_uncorrected_metric",
    "corrected_or_out_of_sample_metric",
)
_DOLLAR_RE = re.compile(
    r"\$(\d[\d,]*(?:\.\d+)?)(k\b|M\b|B\b|\s?million\b|\s?billion\b)?"
)
_DOLLAR_SCALE = {"": 1.0, "k": 1e3, "M": 1e6, "million": 1e6, "B": 1e9, "billion": 1e9}


def collect_result_values(sheets: list[list[dict[str, Any]]]) -> list[float]:
    """Sorted numbers of the loaded result files and of the numeric cells computed from them."""
    values: set[float] = set()

    def walk(obj: Any) -> None:
        if isinstance(obj, dict):
            obj = list(obj.values())
        if isinstance(obj, list):
            for item in obj:
                walk(item)
        elif obj is not None and not isinstance(obj, bool):
            try:
                values.add(float(obj))
            except ValueError:
                pass

    for rel_path in sorted(_LOADED_RESULTS):
        load = load_csv if rel_path.endswith(".csv") else load_json
        walk(load(rel_path))
    for rows in sheets:
        for row in rows:
            walk([v for v in row.values() if not isinstance(v, str)])
    return sorted(v for v in values if math.isfinite(v))


APPROVED_R20_SETTLING_SENTENCES = (
    "With the 32-tick cap, every tested variant settles on every test day. "
    "Among all four settling variants, including the one without normalization, "
    "saturating divisive normalization settles faster, because it needs the fewest ticks."
)


def derive_round20_named_figures(
    r20_res: dict[str, Any] | None = None,
    r20_ablation: dict[str, Any] | None = None,
    r20_ctl: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Derive Round 20 dollar figures and ranges directly from named fields in results20.json, ablation20.json, and controls20.json."""
    res = (
        r20_res
        if r20_res is not None
        else load_json("research/round-20-coupled-rust/results20.json")
    )
    ablation = (
        r20_ablation
        if r20_ablation is not None
        else load_json("research/round-20-coupled-rust/ablation20.json")
    )
    ctl = (
        r20_ctl
        if r20_ctl is not None
        else load_json("research/round-20-coupled-rust/controls20.json")
    )
    seeds = ("01", "02", "03")
    family_size = int(ctl["primary_holm_family_size"])
    holm_ps = [
        float(ctl["by_seed"][s][key]["holm_p"])
        for s in seeds
        for key in (
            "shift_vs_naive",
            "block_bootstrap_L21_vs_fixed_random_cyclic",
            "random_traders",
        )
    ]
    btc_end = float(res["passive"]["BTC"]["end"])
    ma200_end = float(res["ma200"]["end"])
    full_ends = [float(res["full"][s]["end"]) for s in seeds]
    naive_ends: list[float] = []
    fixed_random_ends: list[float] = []
    for idx, s in enumerate(seeds):
        if abs(full_ends[idx] - float(ablation[s]["full"]["end"])) > 1e-6:
            raise ValueError(f"Seed {s} full wealth mismatch between results20 and ablation20")
        log_gain = float(ctl["by_seed"][s]["shift_vs_naive"]["log_gain"])
        naive_from_ctl = full_ends[idx] * math.exp(-log_gain)
        naive_end = float(ablation[s]["naive"]["end"])
        if abs(naive_from_ctl - naive_end) > 1e-4:
            raise ValueError(
                f"Seed {s} naive wealth mismatch against controls20 shift_vs_naive.log_gain"
            )
        naive_ends.append(naive_end)
        obs_log_diff = float(
            ctl["by_seed"][s]["block_bootstrap_L21_vs_fixed_random_cyclic"]["obs_log_diff"]
        )
        rand_from_ctl = full_ends[idx] * math.exp(-obs_log_diff)
        rand_end = float(ablation[s]["fixed_random_cyclic"]["end"])
        if abs(rand_from_ctl - rand_end) > 1e-4:
            raise ValueError(
                f"Seed {s} fixed_random_cyclic mismatch against controls20 obs_log_diff"
            )
        fixed_random_ends.append(rand_end)

    permuted_ends = [float(ablation[s]["permuted_targets"]["end"]) for s in seeds]
    mask_only_ends = [float(ablation[s]["mask_only_2015"]["end"]) for s in seeds]

    if res["passed"] or any(p <= 0.05 for p in holm_ps):
        raise ValueError("Round 20 primary pass status contradicts Holm p-values")
    if not all(f > n for f, n in zip(full_ends, naive_ends, strict=True)):
        raise ValueError("Round 20 full policies did not beat NN1-only on all seeds")
    if not all(f < btc_end and f < ma200_end for f in full_ends):
        raise ValueError("Round 20 full policies did not trail passive BTC and MA200")
    if not (min(permuted_ends) <= max(full_ends) and max(permuted_ends) >= min(full_ends)):
        raise ValueError("Round 20 permuted-target range does not overlap primary policies")
    if not (max(mask_only_ends) >= max(full_ends)):
        raise ValueError("Round 20 mask-only control does not match/exceed primary policies")

    btc_k = f"${btc_end / 1e3:.1f}k"
    btc_usd = f"${btc_end:,.0f}"
    ma200_k = f"${ma200_end / 1e3:.1f}k"
    ma200_usd = f"${ma200_end:,.0f}"
    s23_diagnosis = (
        f"No primary win (0/{family_size} across {len(seeds)} seeds, "
        f"Holm p = {min(holm_ps):.4f}–{max(holm_ps):.4f}). "
        f"{APPROVED_R20_SETTLING_SENTENCES} "
        f"All seeds beat NN1-only argmax, yet trailed passive Bitcoin ({btc_k}) "
        f"and MA200 ({ma200_k}) and matched permuted-target and mask-only controls."
    )
    return {
        "btc_end": btc_end,
        "btc_k": btc_k,
        "btc_usd": btc_usd,
        "ma200_end": ma200_end,
        "ma200_k": ma200_k,
        "ma200_usd": ma200_usd,
        "full_ends": full_ends,
        "full_k": " / ".join(f"${v / 1e3:.1f}k" for v in full_ends),
        "full_usd": [f"${v:,.0f}" for v in full_ends],
        "naive_ends": naive_ends,
        "naive_k": " / ".join(f"${v / 1e3:.1f}k" for v in naive_ends),
        "naive_range_k": f"${min(naive_ends) / 1e3:.1f}k–${max(naive_ends) / 1e3:.1f}k",
        "naive_usd": [f"${v:,.0f}" for v in naive_ends],
        "fixed_random_ends": fixed_random_ends,
        "permuted_ends": permuted_ends,
        "permuted_range_k": f"${min(permuted_ends) / 1e3:.1f}k–${max(permuted_ends) / 1e3:.1f}k",
        "permuted_range_usd": (f"${min(permuted_ends):,.0f}", f"${max(permuted_ends):,.0f}"),
        "mask_only_ends": mask_only_ends,
        "mask_only_range_k": f"${min(mask_only_ends) / 1e3:.1f}k–${max(mask_only_ends) / 1e3:.1f}k",
        "mask_only_range_usd": (f"${min(mask_only_ends):,.0f}", f"${max(mask_only_ends):,.0f}"),
        "s23_diagnosis": s23_diagnosis,
    }


def _verify_s23_row_named_dollars(
    row: dict[str, Any], r20_named: dict[str, Any]
) -> None:
    label = str(row.get("entry_id") or row.get("stage_id") or "S23")
    for column in (*DIAGNOSIS_COLUMNS, "secondary_metrics"):
        text = row.get(column)
        if not isinstance(text, str) or "$" not in text:
            continue
        found = [m.group(0) for m in _DOLLAR_RE.finditer(text)]
        if column in ("detailed_diagnosis", "headline_outcome"):
            expected_pair = [r20_named["btc_k"], r20_named["ma200_k"]]
            if (
                found != expected_pair
                or f"passive Bitcoin ({r20_named['btc_k']})" not in text
                or f"MA200 ({r20_named['ma200_k']})" not in text
            ):
                raise ValueError(
                    f"{label} {column}: Round 20 dollar figures {found} do not match named passive BTC ({r20_named['btc_k']}) and MA200 ({r20_named['ma200_k']})"
                )
        elif column == "secondary_metrics":
            if found != [r20_named["btc_usd"]] or f"passive BTC={r20_named['btc_usd']}" not in text:
                raise ValueError(
                    f"{label} secondary_metrics: {found} does not match named passive BTC={r20_named['btc_usd']}"
                )
        else:
            raise ValueError(f"{label} {column}: unexpected dollar figure {found} in S23")


def verify_round20_summary_passage(
    surface_name: str, text: str, r20_named: dict[str, Any] | None = None
) -> None:
    """Verify Round 20 summary dollar figures and ranges directly against named Round 20 JSON fields."""
    named = r20_named if r20_named is not None else derive_round20_named_figures()
    plain = text.replace("`", "").replace("\\$", "$")
    if surface_name == "research/README.md":
        required = (
            f"({named['full_k']} vs. {named['naive_k']})",
            f"passive Bitcoin ({named['btc_k']})",
            f"MA200 ({named['ma200_k']})",
            f"permuted-target ({named['permuted_range_k']})",
            f"mask+age+source-ID-only ({named['mask_only_range_k']})",
        )
    elif surface_name == "docs/PROJECT-STATUS.md":
        full_slash = " / ".join(named["full_usd"])
        required = (
            f"{full_slash} beating NN1-only {named['naive_range_k']}",
            f"passive Bitcoin ({named['btc_usd']})",
            f"MA200 ({named['ma200_usd']})",
            f"permuted-target ({named['permuted_range_k']})",
            f"mask+age+source-ID-only ({named['mask_only_range_k']})",
        )
    elif surface_name == "paper/paper.qmd":
        f0, f1, f2 = named["full_usd"]
        n0, n1, n2 = named["naive_usd"]
        p_lo, p_hi = named["permuted_range_usd"]
        m_lo, m_hi = named["mask_only_range_usd"]
        required = (
            f"ended at {f0}, {f1}, and {f2}",
            f"NN1-only argmax baseline ({n0}, {n1}, and {n2})",
            f"passive Bitcoin ({named['btc_usd']} at 9:30 a.m. fills",
            f"200-session moving-average rule ({named['ma200_usd']} at 9:30 a.m. fills)",
            f"permuted training targets ({p_lo} to {p_hi})",
            f"mask+age+source-ID-only controls ({m_lo} to {m_hi})",
        )
    else:
        raise ValueError(f"Unknown Round 20 summary surface: {surface_name}")

    for phrase in required:
        if phrase not in plain:
            raise ValueError(
                f"{surface_name} missing named Round 20 figure phrase: {phrase!r}"
            )


def verify_diagnosis_dollar_values(
    rows: list[dict[str, Any]],
    result_values: list[float],
    *,
    r20_named: dict[str, Any] | None = None,
) -> None:
    """Reject a dollar amount in a diagnosis that equals no result at its printed precision (and bind S23 directly to named Round 20 fields)."""
    named_r20: dict[str, Any] | None = r20_named
    for row in rows:
        is_s23 = row.get("stage_id") == "S23" or str(
            row.get("entry_id") or ""
        ).startswith("S23")
        if is_s23:
            if named_r20 is None:
                named_r20 = derive_round20_named_figures()
            _verify_s23_row_named_dollars(row, named_r20)
            continue
        for column in DIAGNOSIS_COLUMNS:
            text = row.get(column)
            if not isinstance(text, str):
                continue
            for match in _DOLLAR_RE.finditer(text):
                digits = match[1].rstrip(",").replace(",", "")
                scale = _DOLLAR_SCALE[(match[2] or "").strip()]
                target = float(digits) * scale
                half_step = 0.5 * 10 ** -len(digits.partition(".")[2]) * scale + 1e-9
                idx = bisect.bisect_left(result_values, target - half_step)
                if idx == len(result_values) or result_values[idx] > target + half_step:
                    label = row.get("entry_id") or row.get("stage_id")
                    raise ValueError(
                        f"{label} {column}: {match[0]} equals no loaded result"
                    )


def run_unit_tests(
    master_rows: list[dict[str, Any]],
    sheet4_rows: list[dict[str, Any]],
    text_sheets: list[list[dict[str, Any]]],
) -> dict[str, dict[str, Any]]:
    """Run positive and negative regression unit tests for F-03, F-09, F-11, F-14, F-24, F-34, and F-35."""
    # F-09 (review-20261228-01): dollar amounts in diagnoses equal results + negative case.
    result_values = collect_result_values(text_sheets)
    for rows in text_sheets:
        verify_diagnosis_dollar_values(rows, result_values)
    bad_dollar = {
        "entry_id": "NEG-S21",
        "detailed_diagnosis": "$779,590 mean 0–5d delay vs. $600,247 matched Ridge",
    }
    try:
        verify_diagnosis_dollar_values([bad_dollar], result_values)
    except ValueError:
        pass
    else:
        raise AssertionError("F-09 negative test failed: $600,247 was accepted")

    # F-24: stdlib XML serializer lock.
    assert_stdlib_openpyxl_serializer()

    # F-03: 4-rule derivation + negative case (missing plan_reference must fail).
    rule_counts = derive_and_verify_headline_rule_counts(master_rows, sheet4_rows)
    expected_rules = {
        "catalog_baseline": (25, 338),
        "excluding_posthoc_s01": (24, 326),
        "dual_null_s12": (22, 338),
        "restoring_original_s07_plan_rule": (26, 338),
    }
    for rkey, (exp_pass, exp_den) in expected_rules.items():
        got = (
            rule_counts[rkey]["passed_count"],
            rule_counts[rkey]["primary_tests_count"],
        )
        if got != (exp_pass, exp_den):
            raise ValueError(
                f"F-03 rule count mismatch on {rkey}: got {got}, expected {(exp_pass, exp_den)}"
            )

    s4_by_id = {r["id"]: r for r in sheet4_rows}
    first_headline_idx = next(
        idx
        for idx, r in enumerate(master_rows)
        if is_headline_main_test_row(r, s4_by_id)
    )
    mutated_missing_plan = [
        ({**r, "plan_reference": ""} if idx == first_headline_idx else r)
        for idx, r in enumerate(master_rows)
    ]
    try:
        derive_and_verify_headline_rule_counts(mutated_missing_plan, sheet4_rows)
    except ValueError:
        pass
    else:
        raise AssertionError(
            "F-03 negative test failed: missing plan_reference did not raise ValueError"
        )

    # F-14: Holm p-value bounds + two negative cases (holm > raw * m and holm < raw).
    verify_holm_p_value_bounds(master_rows, "02_All_Models_Master")
    verify_holm_p_value_bounds(
        sheet4_rows,
        "04_Forecast_Tests_R0_R5",
        raw_key="p",
        holm_key="p_corrected",
        family_key="family_size",
    )
    for bad_row in (
        {
            "entry_id": "NEG-T0970",
            "raw_p_value": 0.0001,
            "holm_corrected_p_value": 1.0,
            "family_size_m": 16,
        },
        {
            "entry_id": "NEG-UNDER",
            "raw_p_value": 0.05,
            "holm_corrected_p_value": 0.01,
            "family_size_m": 4,
        },
    ):
        try:
            verify_holm_p_value_bounds([bad_row], "negative_test")
        except ValueError:
            pass
        else:
            raise AssertionError(f"F-14 negative test failed on {bad_row}")

    # F-11: matched_mechanism_control column invariants.
    verify_matched_control_column_invariants(master_rows)

    # F-34: network-appendix dollar-to-ledger lookup + negative case (collision under same ledger name).
    verify_network_appendix_ledger_labels()
    bad_lookup = [
        *get_network_appendix_ledger_lookup()[:1],
        {
            **get_network_appendix_ledger_lookup()[1],
            "ledger": get_network_appendix_ledger_lookup()[0]["ledger"],
        },
    ]
    try:
        verify_network_appendix_ledger_labels(bad_lookup, check_manuscript=False)
    except ValueError:
        pass
    else:
        raise AssertionError(
            "F-34 negative test failed: colliding ledger labels did not raise ValueError"
        )

    # F-35: Round 7 run7.py need=3 missing-subperiod selection rule.
    verify_round7_reliable_need3_rule()

    # F-24 (review-20261228-01) & F-16 (review-20261228-02): Round 20 exact settling sentence & named-field dollar amounts.
    r20_named = derive_round20_named_figures()
    s23_rows = [r for r in master_rows if r.get("stage_id") == "S23"]
    if len(s23_rows) != 9:
        raise ValueError(f"Expected 9 S23 primary rows, found {len(s23_rows)}")
    for idx, s23_row in enumerate(s23_rows):
        seed_idx = idx // 3
        test_kind = idx % 3
        exp_full = r20_named["full_ends"][seed_idx]
        if abs(float(s23_row["model_metric_value"]) - exp_full) > 1e-6:
            raise ValueError(f"{s23_row['entry_id']} model_metric_value != named full[{seed_idx}]")
        exp_bench = (
            r20_named["naive_ends"][seed_idx]
            if test_kind == 0
            else r20_named["fixed_random_ends"][seed_idx]
            if test_kind == 1
            else r20_named["btc_end"]
        )
        if abs(float(s23_row["benchmark_metric_value"]) - exp_bench) > 1e-6:
            raise ValueError(f"{s23_row['entry_id']} benchmark_metric_value mismatch")

    for rel_surface in ("research/README.md", "docs/PROJECT-STATUS.md", "paper/paper.qmd"):
        surf_path = REPO_ROOT / rel_surface
        if surf_path.is_file():
            verify_round20_summary_passage(
                rel_surface, surf_path.read_text("utf-8"), r20_named
            )

    s23_master_diagnoses = [str(r["detailed_diagnosis"]) for r in s23_rows]
    verify_round20_settling_diagnosis(s23_master_diagnoses)
    verify_round20_settling_diagnosis(
        [
            f"{APPROVED_R20_SETTLING_SENTENCES} With all five coupling links on, "
            "the feedback drove the hashrate to zero in 100% of paths."
        ]
    )
    for bad_s23_diag in (
        f"{APPROVED_R20_SETTLING_SENTENCES} Divisive normalization is why every variant settles.",
        f"{APPROVED_R20_SETTLING_SENTENCES} Divisive normalization is the reason every variant settles.",
        f"{APPROVED_R20_SETTLING_SENTENCES} Settling reached 100% thanks to divisive normalization.",
        "No primary win (0/9 across 3 seeds, Holm p = 0.7896–1.0000). Wave-2 saturating divisive normalization raised settling to 100% and beat NN1-only argmax, yet trailed passive Bitcoin ($660.7k) and MA200 ($626.9k) and matched permuted-target and mask-only controls.",
        "No primary win (0/9 across 3 seeds, Holm p = 0.7896–1.0000). The Wave-2 32-tick iteration limit and purged out-of-fold coupling settled on 100% of test days across all four settling variants (including without normalization), while saturating divisive normalization settled faster; all seeds beat NN1-only argmax, yet trailed passive Bitcoin ($660.7k) and MA200 ($626.9k) and matched permuted-target and mask-only controls.",
        "The 32-tick iteration limit ran across all four variants (without normalization), and saturating divisive normalization caused 100% settling while settling faster.",
        "100% settling was achieved via pre-activation LayerNorm across all four variants (without normalization), settling faster under the 32-tick iteration limit.",
        "Constant-sum normalization enabled 100% settled test days across all four variants (including unnormalized) and settled faster.",
        "The Wave-2 32-tick iteration limit settled on 100% of test days, while saturating divisive normalization settled faster.",
        "Normalization made every run settle.",
        r20_named["s23_diagnosis"].replace(
            APPROVED_R20_SETTLING_SENTENCES,
            "Normalization made every run settle.",
        ),
        f"{r20_named['s23_diagnosis']} Normalization made every run settle.",
    ):
        try:
            verify_round20_settling_diagnosis([bad_s23_diag])
        except ValueError:
            pass
        else:
            raise AssertionError(
                f"F-24/F-16 negative test failed: misattributed Round 20 settling diagnosis did not raise ValueError: {bad_s23_diag!r}"
            )

    # F-16 negative cases: changing passive Bitcoin and MA200 in Round 20 text from $660.7k and $626.9k to $650.0k and $700.0k must fail.
    bad_s23_dollars = {
        **s23_rows[0],
        "detailed_diagnosis": (
            s23_rows[0]["detailed_diagnosis"]
            .replace("$660.7k", "$650.0k")
            .replace("$626.9k", "$700.0k")
        ),
    }
    try:
        verify_diagnosis_dollar_values([bad_s23_dollars], result_values, r20_named=r20_named)
    except ValueError:
        pass
    else:
        raise AssertionError(
            "F-16 negative test failed: $650.0k and $700.0k in S23 diagnosis were accepted"
        )
    if (REPO_ROOT / "research/README.md").is_file():
        research_readme = (REPO_ROOT / "research/README.md").read_text("utf-8")
        for old_tok, wrong_tok in (
            ("$660.7k", "$650.0k"),
            ("$626.9k", "$700.0k"),
            ("$135.6k", "$140.0k"),
            ("$45.6k", "$50.0k"),
            ("$113.6k–$228.5k", "$110.0k–$228.5k"),
            ("$123.1k–$279.6k", "$120.0k–$279.6k"),
        ):
            try:
                verify_round20_summary_passage(
                    "research/README.md",
                    research_readme.replace(old_tok, wrong_tok),
                    r20_named,
                )
            except ValueError:
                pass
            else:
                raise AssertionError(
                    f"F-16 negative test failed on research/README.md mutation {old_tok} -> {wrong_tok}"
                )

    return rule_counts


# Gap between a settling subject, its verb, and its object: anything inside one
# sentence. A period ends the gap only before whitespace or at the end, so a file
# name such as `AMENDMENTS.txt` or a value such as `0.0%` inside a clause does not
# hide a claim. Kept in parity with programs/python/test_manuscript_claims.py.
_R20_GAP = r"(?:[^.;\n]|\.(?=[A-Za-z0-9]))*?"

_R20_DISPROVED_SETTLE_CAUSE_SUBJECT_RE = re.compile(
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
)

_R20_DISPROVED_SETTLE_CAUSE_PASSIVE_RE = re.compile(
    r"\b(?:100%\s*(?:settled|settling)?|settling(?:\s+to\s+100%)?|settles\s+on\s+every\s+test\s+day)\b[^.;]*?"
    r"\b(?:due\s+to|because\s+of|owing\s+to|thanks\s+to|caused\s+by|"
    r"achieved\s+(?:by|via|with|through)|raised\s+(?:by|via|with|through)|"
    r"enabled\s+(?:by|via|with|through))\b[^.;]*?"
    r"(?:normalization|layernorm|layer\s+norm|saturating\s+divisive|constant[-_\s]sum|row[-_\s]l1|"
    r"out[-_\s]of[-_\s]fold|\boof\b|coupling)",
    re.IGNORECASE,
)

_R20_DISPROVED_SETTLE_REASON_RE = re.compile(
    r"(?:normalization|saturating\s+divisive|out[-_\s]of[-_\s]fold|\boof\b|coupling)"
    + _R20_GAP
    + r"\b(?:is\s+why|is\s+the\s+reason)\b"
    + _R20_GAP
    + r"\bsettl",
    re.IGNORECASE,
)


def verify_round20_settling_diagnosis(
    s23_diagnoses: list[str], *, ablation: dict[str, Any] | None = None
) -> None:
    """Require the exact approved Round 20 settling sentences and reject any S23 diagnosis crediting normalization or OOF coupling as causing 100% settling."""
    if not s23_diagnoses:
        raise ValueError(
            "Expected at least one S23 Round 20 diagnosis string to validate"
        )
    r20_ab = (
        ablation
        if ablation is not None
        else load_json("research/round-20-coupled-rust/ablation20.json")
    )
    required_variants = (
        "full",
        "constant_sum",
        "row_l1_contraction",
        "unnormalized",
        "no_oof",
    )
    seeds = ("01", "02", "03")
    if not all(var in r20_ab[seed] for seed in seeds for var in required_variants):
        raise ValueError("Missing required settling variants in ablation20.json")
    all_variants_settle_100 = all(
        r20_ab[seed][var]["settled_rate"] == [1.0, 1.0]
        for seed in seeds
        for var in r20_ab[seed]
    )
    if not all_variants_settle_100:
        return
    for raw_text in s23_diagnoses:
        norm = " ".join(raw_text.split())
        if any(
            pattern.search(norm)
            for pattern in (
                _R20_DISPROVED_SETTLE_CAUSE_SUBJECT_RE,
                _R20_DISPROVED_SETTLE_CAUSE_PASSIVE_RE,
                _R20_DISPROVED_SETTLE_REASON_RE,
            )
        ):
            raise ValueError(
                "Round 20 settling diagnosis falsely credits normalization or OOF coupling as causing 100% settling "
                f"although every variant (including unnormalized and no_oof) settles 100%: {norm!r}"
            )
        if APPROVED_R20_SETTLING_SENTENCES not in norm:
            raise ValueError(
                "Round 20 settling diagnosis must carry the exact approved settling sentences "
                f"{APPROVED_R20_SETTLING_SENTENCES!r}, got {norm!r}"
            )


def generate_all_artifacts() -> dict[str, bytes]:
    """Build all 5 supplementary deliverables in memory and enforce accounting invariants."""
    assert_stdlib_openpyxl_serializer()
    sim_s01, master_s01 = build_coupled_simulation_rows()
    fc_s02_s07, master_s02_s07 = build_forecast_register_rows()
    strategy_s08_s14, master_s08_s14 = build_trading_strategy_rows()
    net_s15_s16, master_s15_s16 = build_structural_crash_net_rows()
    sim_s17, master_s17, stage17_summary = ingest_round14_if_present()

    sheet09, _ = network_decisions()
    sheet03 = [*sim_s01, *sim_s17]
    sheet04 = fc_s02_s07
    sheet05 = strategy_s08_s14
    sheet06 = net_s15_s16
    sheet02 = [
        *master_s01,
        *master_s02_s07,
        *master_s08_s14,
        *master_s15_s16,
        *master_s17,
        *sheet09,
    ]

    if len(sheet02) != len(sheet03) + len(sheet04) + len(sheet05) + len(sheet06) + len(
        sheet09
    ):
        raise RuntimeError(
            "Master row count does not equal sum of detail sheets 03..06 and 09"
        )
    if len(sheet04) != 1132:
        raise RuntimeError(f"Expected 1,132 forecast register rows, got {len(sheet04)}")

    annotate_master_governance_columns(sheet02, sheet04)
    verify_holm_p_value_bounds(sheet05, "05_Trading_Strategies_T1_T7", family_key=None)
    verify_holm_p_value_bounds(
        sheet06, "06_Structural_Crash_Nets_T8_T9", family_key=None
    )
    verify_holm_p_value_bounds(sheet09, "09_Network_Tests_R15_R20")
    sheet01 = build_executive_summary(sheet02, sheet04, stage17_summary)
    sheet07 = build_failure_taxonomy(sheet02)
    rule_counts = run_unit_tests(
        sheet02,
        sheet04,
        [sheet01, sheet02, sheet03, sheet04, sheet05, sheet06, sheet07, sheet09],
    )
    verify_round20_settling_diagnosis(
        [str(r["headline_outcome"]) for r in sheet01 if r.get("stage_id") == "S23"]
    )
    sheet08 = build_column_dictionary()

    tot_row = sheet01[-1]
    if tot_row["total_documented_rows"] != len(sheet02):
        raise RuntimeError(
            f"Executive summary total_documented_rows ({tot_row['total_documented_rows']}) != master ({len(sheet02)})"
        )

    sheets = [
        ("01_Executive_Summary", sheet01),
        ("02_All_Models_Master", sheet02),
        ("03_Coupled_Simulations", sheet03),
        ("04_Forecast_Tests_R0_R5", sheet04),
        ("05_Trading_Strategies_T1_T7", sheet05),
        ("06_Structural_Crash_Nets_T8_T9", sheet06),
        ("07_Failure_Taxonomy", sheet07),
        ("08_Column_Dictionary", sheet08),
        ("09_Network_Tests_R15_R20", sheet09),
    ]

    xlsx_bytes = render_workbook_bytes(sheets)
    exec_csv_bytes = render_csv_bytes("01_Executive_Summary", sheet01)
    master_csv_bytes = render_csv_bytes("02_All_Models_Master", sheet02)
    tax_csv_bytes = render_csv_bytes("07_Failure_Taxonomy", sheet07)

    verdict_counts = dict(sorted(Counter(r["verdict"] for r in sheet02).items()))
    failure_counts = dict(
        sorted(Counter(r["failure_category"] for r in sheet02).items())
    )
    domain_counts = dict(sorted(Counter(r["domain"] for r in sheet02).items()))
    rule_origin_counts = dict(
        sorted(Counter(r["rule_origin"] for r in sheet02).items())
    )
    matched_control_counts = dict(
        sorted(Counter(r["matched_mechanism_control"] for r in sheet02).items())
    )

    manifest = {
        "schema_version": "1.1.0",
        "title": "PoW Security Models Supplementary Model-Outcomes Catalog Manifest",
        "generator": "supplementary/build_supplementary.py",
        "xml_serializer": "xml.etree.ElementTree (stdlib, OPENPYXL_LXML=False)",
        "deterministic_timestamp_utc": FIXED_ISO_TIMESTAMP,
        "empirical_stages_count": len(sheet01) - 1,
        "primary_tests_summary": {
            "primary_tests_count": tot_row["primary_tests_count"],
            "passed_count": tot_row["passed_count"],
            "failed_or_non_superior_count": tot_row["failed_or_non_superior_count"],
            "pass_rate_pct": tot_row["pass_rate_pct"],
            "counts_by_rule": rule_counts,
        },
        "sheet_row_counts": {name: len(rows) for name, rows in sheets},
        "domain_row_counts": domain_counts,
        "rule_origin_counts": rule_origin_counts,
        "matched_mechanism_control_counts": matched_control_counts,
        "verdict_counts": verdict_counts,
        "failure_category_counts": failure_counts,
        "artifacts": {
            "model-outcomes-overview.xlsx": {
                "bytes": len(xlsx_bytes),
                "sha256": sha256_hex(xlsx_bytes),
            },
            "executive-summary.csv": {
                "bytes": len(exec_csv_bytes),
                "sha256": sha256_hex(exec_csv_bytes),
            },
            "all-models-master.csv": {
                "bytes": len(master_csv_bytes),
                "sha256": sha256_hex(master_csv_bytes),
            },
            "failure-taxonomy.csv": {
                "bytes": len(tax_csv_bytes),
                "sha256": sha256_hex(tax_csv_bytes),
            },
        },
    }
    manifest_bytes = (json.dumps(manifest, indent=2) + "\n").encode("utf-8")

    return {
        "model-outcomes-overview.xlsx": xlsx_bytes,
        "executive-summary.csv": exec_csv_bytes,
        "all-models-master.csv": master_csv_bytes,
        "failure-taxonomy.csv": tax_csv_bytes,
        "supplementary-manifest.json": manifest_bytes,
    }


def print_rule_counts(manifest_obj: dict[str, Any]) -> None:
    """Print the 4-rule headline pass breakdown derived by build_supplementary.py."""
    print("Main-test pass counts by rule (planned before the run, D-05 Option A):")
    for rkey, info in manifest_obj["primary_tests_summary"]["counts_by_rule"].items():
        print(
            f"  {rkey:36s}: {info['passed_count']:2d} / {info['primary_tests_count']:3d} "
            f"({info['pass_rate_pct']:5.2f}%)"
        )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build or verify deterministic supplementary Excel, CSV, and JSON model-outcome catalogs."
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Recompute all supplementary artifacts in memory and verify byte-for-byte SHA-256 parity on disk.",
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Run built-in positive and negative governance/invariant unit tests without writing files.",
    )
    args = parser.parse_args()

    expected = generate_all_artifacts()
    manifest_obj = json.loads(expected["supplementary-manifest.json"].decode("utf-8"))

    if args.test:
        print(
            "All supplementary unit tests (F-03, F-09, F-11, F-14, F-16, F-24, F-34, F-35) passed."
        )
        print_rule_counts(manifest_obj)
        return 0

    if args.verify:
        drifted: list[str] = []
        for fname, exp_bytes in expected.items():
            fpath = SUPP_DIR / fname
            if not fpath.is_file():
                drifted.append(f"{fname}: missing on disk")
                continue
            disk_bytes = fpath.read_bytes()
            if disk_bytes != exp_bytes:
                drifted.append(
                    f"{fname}: byte mismatch (disk sha256={sha256_hex(disk_bytes)[:16]}.. "
                    f"!= expected sha256={sha256_hex(exp_bytes)[:16]}..)"
                )
        if drifted:
            for msg in drifted:
                print(f"VERIFY FAILED: {msg}", file=sys.stderr)
            return 1
        print(
            "Verified 5/5 supplementary artifacts byte-for-byte "
            f"(xlsx={manifest_obj['artifacts']['model-outcomes-overview.xlsx']['bytes']:,} B, "
            f"sha256={manifest_obj['artifacts']['model-outcomes-overview.xlsx']['sha256']}; "
            f"master_rows={manifest_obj['sheet_row_counts']['02_All_Models_Master']:,})."
        )
        print_rule_counts(manifest_obj)
        return 0

    SUPP_DIR.mkdir(parents=True, exist_ok=True)
    for fname, content in expected.items():
        (SUPP_DIR / fname).write_bytes(content)

    print("Built supplementary model-outcomes package:")
    for sname, cnt in manifest_obj["sheet_row_counts"].items():
        print(f"  {sname:32s}: {cnt:5d} rows")
    for fname, meta in manifest_obj["artifacts"].items():
        print(f"  {fname:32s}: {meta['bytes']:9,d} B  sha256={meta['sha256']}")
    print_rule_counts(manifest_obj)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
