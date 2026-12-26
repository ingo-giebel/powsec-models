"""Primary 2020-2026 walk-forward holdout evaluation (Q1-Q4) for Round 16 TDNN."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import time
from typing import Any

import numpy as np
import pandas as pd

import data16
import tdnn16

HERE = Path(__file__).resolve().parent
HOLDOUT_YEARS = [2020, 2021, 2022, 2023, 2024, 2025, 2026]


def _slice_preds(preds: dict[str, dict[str, np.ndarray]], mask: np.ndarray) -> dict[str, dict[str, np.ndarray]]:
    return {m: {k: v[mask] for k, v in d.items()} for m, d in preds.items()}


def evaluate_seq2seq_subwindows(
    seq2seq_preds: dict[str, np.ndarray],
    tb_preds: dict[str, np.ndarray],
    btc_panel: dict[str, Any],
    rows: np.ndarray,
) -> dict[str, Any]:
    """Score SEQ2SEQ_WINDOW_TDNN explicit future sub-window trajectory [1..7, 8..14, 15..30]."""
    valid = np.flatnonzero(
        np.isfinite(btc_panel["y_sub_span"][rows]).all(axis=1)
        & np.isfinite(btc_panel["y_sub_rvar"][rows]).all(axis=1)
    )
    r_v = rows[valid]
    labels = ("subwindow_1_days_1_7", "subwindow_2_days_8_14", "subwindow_3_days_15_30")
    ref_h_map = (0, 0, 1)  # duration-matched trailing scale anchor index (7d, 7d, ~14-16d)
    out: dict[str, Any] = {"cases": int(len(r_v)), "subwindows": {}}

    for m_i, sw_name in enumerate(labels):
        y_sp = btc_panel["y_sub_span"][r_v, m_i].astype(float)
        y_rv = btc_panel["y_sub_rvar"][r_v, m_i].astype(float)
        y_up = btc_panel["y_sub_up"][r_v, m_i].astype(float)
        y_dn = btc_panel["y_sub_dn"][r_v, m_i].astype(float)

        f_sp = seq2seq_preds["sub_span"][valid, m_i]
        f_rv = seq2seq_preds["sub_rvar"][valid, m_i]
        p_up = seq2seq_preds["sub_up"][valid, m_i]
        p_dn = seq2seq_preds["sub_dn"][valid, m_i]

        hi_ref = ref_h_map[m_i]
        tb_sp = tb_preds["span"][valid, hi_ref]
        tb_rv = tb_preds["rvar"][valid, hi_ref]

        ql_sp = tdnn16.qlike_np(y_sp, f_sp).mean()
        ql_sp_tb = tdnn16.qlike_np(y_sp, tb_sp).mean()
        ql_rv = tdnn16.qlike_np(y_rv, f_rv).mean()
        ql_rv_tb = tdnn16.qlike_np(y_rv, tb_rv).mean()

        out["subwindows"][sw_name] = {
            "up_excursion_rate": float(y_up.mean()),
            "down_excursion_rate": float(y_dn.mean()),
            "auc_up": tdnn16.roc_auc(p_up, y_up),
            "auc_down": tdnn16.roc_auc(p_dn, y_dn),
            "span_qlike": float(ql_sp),
            "span_qlike_red_vs_trailing_pct": float(100.0 * (1.0 - ql_sp / max(ql_sp_tb, 1e-12))),
            "rvar_qlike": float(ql_rv),
            "rvar_qlike_red_vs_trailing_pct": float(100.0 * (1.0 - ql_rv / max(ql_rv_tb, 1e-12))),
        }
    return out


def evaluate_bitcoin_strategies(
    btc_panel: dict[str, Any],
    all_rows: np.ndarray,
    all_preds: dict[str, dict[str, np.ndarray]],
    us_table: pd.DataFrame,
    locked_arch: str,
    locked_mode: str,
    cfg: dict[str, Any],
) -> dict[str, Any]:
    """Evaluate $100,000 Buy/Sell/Hold Bitcoin utility (2020-01-02 .. 2026-12-23) with costs and 0-5d delays."""
    utc_days = btc_panel["days"][all_rows]
    cal = us_table.index
    # Include late 2019 indices so lag 1..5 on 2020-01-02 uses real December 2019 signals
    pre_idx = np.flatnonzero((cal >= pd.Timestamp("2019-11-01")) & (cal <= pd.Timestamp("2026-12-23")))
    pre_idx = pre_idx[pre_idx + 1 < len(cal)]  # holding from close t to close t+1 up to 2026-12-23

    prior_utc = (cal[pre_idx] - pd.Timedelta(days=1)).strftime("%Y-%m-%d").to_numpy()
    pos_utc = np.searchsorted(utc_days, prior_utc, side="right") - 1
    ok_align = pos_utc >= 0
    pre_idx = pre_idx[ok_align]
    pos_utc = pos_utc[ok_align]

    hold_mask = cal[pre_idx] >= pd.Timestamp("2020-01-02")
    hold_positions = np.flatnonzero(hold_mask)
    t_idx = pre_idx[hold_positions]

    ret_btc = us_table["BTC"].to_numpy()[t_idx + 1] / us_table["BTC"].to_numpy()[t_idx] - 1.0
    ret_tb = us_table["TBILL"].to_numpy()[t_idx + 1] / us_table["TBILL"].to_numpy()[t_idx] - 1.0
    ret_ms = us_table["MSCI"].to_numpy()[t_idx + 1] / us_table["MSCI"].to_numpy()[t_idx] - 1.0

    cost_btc = float(cfg["costs"]["BTC"])
    cost_tb = float(cfg["costs"]["TBILL"])
    cost_ms = float(cfg["costs"]["MSCI"])
    cap = float(cfg["start_capital_usd"])
    band = float(cfg["rebalance_band"])
    guard = int(cfg["shift_guard_days"])

    base_d3_timeline = all_preds["TRAILING_BASERATE"]["p_dir3"][pos_utc, 2]
    strat_models = [*tdnn16.TDNN_ARCHS, "DENSE_SUMMARY", "HAR_LINEAR"]

    table_lag1: dict[str, Any] = {}
    for m_name in strat_models:
        p3_tl = all_preds[m_name]["p_dir3"][pos_utc, 2]
        for mode in ("RISK_GATE", "ASYM_SIZING"):
            w_tl = tdnn16.strategy_signals_from_preds(p3_tl, base_d3_timeline, mode=mode, band=band)
            # lag = 1 trading day
            w_hold = w_tl[hold_positions - 1]
            for safe_name, r_safe, c_safe in (("TBILL", ret_tb, cost_tb), ("MSCI", ret_ms, cost_ms)):
                key = f"{m_name}|{mode}|{safe_name}"
                table_lag1[key] = tdnn16.evaluate_portfolio_path(
                    w_hold,
                    ret_btc,
                    r_safe,
                    cost_risky=cost_btc,
                    cost_safe=c_safe,
                    capital=cap,
                    shift_guard=guard,
                )

    # Execution delay sweep lag in {0, 1, 2, 3, 4, 5} trading days for locked primary TDNN and HAR_LINEAR
    delay_sweep: dict[str, Any] = {}
    for m_name in (locked_arch, "HAR_LINEAR"):
        p3_tl = all_preds[m_name]["p_dir3"][pos_utc, 2]
        w_tl = tdnn16.strategy_signals_from_preds(p3_tl, base_d3_timeline, mode=locked_mode, band=band)
        delay_sweep[m_name] = {}
        for lag in range(0, 6):
            w_lag = w_tl[hold_positions - lag]
            ev_tb = tdnn16.evaluate_portfolio_path(
                w_lag, ret_btc, ret_tb, cost_risky=cost_btc, cost_safe=cost_tb, capital=cap, shift_guard=guard
            )
            ev_ms = tdnn16.evaluate_portfolio_path(
                w_lag, ret_btc, ret_ms, cost_risky=cost_btc, cost_safe=cost_ms, capital=cap, shift_guard=guard
            )
            delay_sweep[m_name][f"lag_{lag}"] = {
                "vs_tbill_terminal_usd": ev_tb["terminal_usd"],
                "vs_tbill_max_drawdown": ev_tb["max_drawdown"],
                "vs_tbill_p_shift_drawdown": ev_tb["p_shift_max_drawdown"],
                "vs_tbill_p_shift_terminal": ev_tb["p_shift_terminal"],
                "vs_msci_terminal_usd": ev_ms["terminal_usd"],
                "vs_msci_max_drawdown": ev_ms["max_drawdown"],
                "vs_msci_p_shift_drawdown": ev_ms["p_shift_max_drawdown"],
            }

    return {
        "period_start": str(cal[t_idx[0]].date()),
        "period_end": str(cal[t_idx[-1] + 1].date()),
        "trading_days": int(len(t_idx)),
        "start_capital_usd": cap,
        "locked_primary_key_tbill": f"{locked_arch}|{locked_mode}|TBILL",
        "locked_primary_key_msci": f"{locked_arch}|{locked_mode}|MSCI",
        "strategies_lag1": table_lag1,
        "execution_delay_0_to_5_days": delay_sweep,
    }


def build_hypothesis_tables(
    scored: dict[str, Any],
    strat: dict[str, Any],
    locked_arch: str,
    locked_mode: str,
    transfer_data: dict[str, Any] | None,
) -> dict[str, Any]:
    """Build step-down Holm-Bonferroni tables for pre-registered primary tests and full 15-test grids."""
    prim_key_tb = f"{locked_arch}|{locked_mode}|TBILL"
    st_prim = strat["strategies_lag1"][prim_key_tb]

    primary_entries: list[dict[str, Any]] = [
        {
            "id": "P1_Q1_large_swing_H30_bits_vs_har",
            "question": "Q1",
            "metric": "H=30 (1.5*sigma) log-likelihood bits vs HAR_LINEAR",
            "estimate": scored["q1"]["H30"]["1p5_sigma"]["models"][locked_arch]["bits_vs_har"],
            "locked_auc": scored["q1"]["H30"]["1p5_sigma"]["models"][locked_arch]["auc"],
            "har_auc": scored["q1"]["H30"]["1p5_sigma"]["models"]["HAR_LINEAR"]["auc"],
            "raw_p": scored["q1"]["H30"]["1p5_sigma"]["models"][locked_arch]["p_bits_vs_har"],
            "extra_condition_met": True,
        },
        {
            "id": "P2_Q2a_span_H30_qlike_vs_har",
            "question": "Q2",
            "metric": "H=30 peak-to-trough log span QLIKE % reduction vs HAR_LINEAR",
            "estimate": scored["q2"]["H30"]["peak_to_trough_log_span"]["models"][locked_arch]["qlike_red_vs_har_pct"],
            "raw_p": scored["q2"]["H30"]["peak_to_trough_log_span"]["models"][locked_arch]["p_qlike_vs_har"],
            "extra_condition_met": True,
        },
        {
            "id": "P3_Q2b_rvol_H30_qlike_vs_har",
            "question": "Q2",
            "metric": "H=30 5-min realized variance QLIKE % reduction vs HAR_LINEAR",
            "estimate": scored["q2"]["H30"]["realized_volatility"]["models"][locked_arch]["qlike_red_vs_har_pct"],
            "raw_p": scored["q2"]["H30"]["realized_volatility"]["models"][locked_arch]["p_qlike_vs_har"],
            "extra_condition_met": True,
        },
        {
            "id": "P4_Q3_cond_direction_H30_bits",
            "question": "Q3",
            "metric": "H=30 conditional direction bits (Up vs Down | Large Swing) vs base rate",
            "estimate": scored["q3"]["H30"]["models"][locked_arch]["bits_direction_given_swing"],
            "cond_auc": scored["q3"]["H30"]["models"][locked_arch]["auc_up_vs_down_given_swing"],
            "raw_p": scored["q3"]["H30"]["models"][locked_arch]["p_direction_given_swing_positive"],
            "extra_condition_met": True,
        },
    ]

    if transfer_data is not None:
        p5a = transfer_data["primary_tests_q4_transfer"]["P5a_binance_coins_zeroshot_vs_har"]
        p5b = transfer_data["primary_tests_q4_transfer"]["P5b_global_98_markets_zeroshot_vs_har"]
        primary_entries.extend(
            [
                {
                    "id": "P5a_Q4_binance_coins_auc_vs_har",
                    "question": "Q4",
                    "metric": "Binance coins (incl. delisted) H=30 large-swing ROC AUC gain vs HAR_LINEAR",
                    "estimate": p5a["auc_gain"],
                    "locked_auc": p5a["locked_tdnn_auc"],
                    "har_auc": p5a["har_linear_auc"],
                    "raw_p": p5a["p_one_sided"],
                    "extra_condition_met": True,
                },
                {
                    "id": "P5b_Q4_global_98_markets_auc_vs_har",
                    "question": "Q4",
                    "metric": "98 global markets H=21-session large-swing ROC AUC gain vs HAR_LINEAR",
                    "estimate": p5b["auc_gain"],
                    "locked_auc": p5b["locked_tdnn_auc"],
                    "har_auc": p5b["har_linear_auc"],
                    "raw_p": p5b["p_one_sided"],
                    "extra_condition_met": True,
                },
            ]
        )

    primary_entries.append(
        {
            "id": "P6_Q4_btc_strategy_drawdown_and_growth",
            "question": "Q4",
            "metric": "$100k BTC strategy max drawdown vs circular shifts + non-inferior growth vs constant share",
            "estimate": st_prim["max_drawdown"] - st_prim["constant_share_max_drawdown"],
            "max_drawdown": st_prim["max_drawdown"],
            "terminal_usd": st_prim["terminal_usd"],
            "constant_share_terminal_usd": st_prim["constant_share_terminal_usd"],
            "raw_p": st_prim["p_shift_max_drawdown"],
            "extra_condition_met": bool(st_prim["beats_constant_share_growth"]),
        }
    )

    adj = tdnn16.holm_bonferroni([e["raw_p"] for e in primary_entries])
    for e, p_adj in zip(primary_entries, adj):
        e["holm_p"] = float(p_adj)
        e["passed_alpha_0p05"] = bool(p_adj < 0.05 and e["estimate"] > 0.0 and e["extra_condition_met"])

    # Full 15-test (5 TDNN architectures x 3 horizons) grids
    full_grids: dict[str, list[dict[str, Any]]] = {}
    for grid_name, getter in (
        (
            "Q1_1p5sigma_bits_vs_har_15tests",
            lambda hk, a: (
                scored["q1"][hk]["1p5_sigma"]["models"][a]["bits_vs_har"],
                scored["q1"][hk]["1p5_sigma"]["models"][a]["p_bits_vs_har"],
            ),
        ),
        (
            "Q2_span_qlike_vs_har_15tests",
            lambda hk, a: (
                scored["q2"][hk]["peak_to_trough_log_span"]["models"][a]["qlike_red_vs_har_pct"],
                scored["q2"][hk]["peak_to_trough_log_span"]["models"][a]["p_qlike_vs_har"],
            ),
        ),
        (
            "Q2_rvol_qlike_vs_har_15tests",
            lambda hk, a: (
                scored["q2"][hk]["realized_volatility"]["models"][a]["qlike_red_vs_har_pct"],
                scored["q2"][hk]["realized_volatility"]["models"][a]["p_qlike_vs_har"],
            ),
        ),
        (
            "Q3_cond_direction_bits_15tests",
            lambda hk, a: (
                scored["q3"][hk]["models"][a]["bits_direction_given_swing"],
                scored["q3"][hk]["models"][a]["p_direction_given_swing_positive"],
            ),
        ),
    ):
        rows_g = []
        for hk in ("H7", "H14", "H30"):
            for arch in tdnn16.TDNN_ARCHS:
                est, rp = getter(hk, arch)
                rows_g.append({"horizon": hk, "architecture": arch, "estimate": float(est), "raw_p": float(rp)})
        g_adj = tdnn16.holm_bonferroni([r["raw_p"] for r in rows_g])
        for r, pa in zip(rows_g, g_adj):
            r["holm_p"] = float(pa)
            r["significant_0p05"] = bool(pa < 0.05 and r["estimate"] > 0.0)
        full_grids[grid_name] = rows_g

    return {
        "primary_family_size": len(primary_entries),
        "primary_passed_count": sum(1 for e in primary_entries if e["passed_alpha_0p05"]),
        "primary_tests": primary_entries,
        "full_architecture_horizon_grids": full_grids,
    }


def format_text_report(payload: dict[str, Any]) -> str:
    """Format concise quantitative holdout report for test16.txt."""
    lines: list[str] = []
    la = payload["locked_primary_architecture"]
    lw = payload["locked_primary_window"]
    lm = payload["locked_strategy_mode"]
    lines.append(f"Round 16 Holdout Report (2020-2026) — Locked Primary: {la} (W={lw}), Strategy: {lm}")
    lines.append("=" * 98)
    lines.append(
        f"Holdout UTC days: {payload['holdout_cases']} ({payload['first_day']} .. {payload['last_day']}), "
        f"Locked windows: {payload['locked_windows_per_architecture']}"
    )
    lines.append("")

    lines.append("1. Pre-Registered Primary Hypothesis Tests (Step-Down Holm-Bonferroni, alpha = 0.05)")
    lines.append("-" * 98)
    for t in payload["hypothesis_tests"]["primary_tests"]:
        verdict = "PASS" if t["passed_alpha_0p05"] else "FAIL"
        lines.append(
            f"  [{verdict}] {t['id']:38s} est={t['estimate']:+8.4f}  raw_p={t['raw_p']:.4f}  holm_p={t['holm_p']:.4f}"
        )
    lines.append("")

    lines.append("2. Q1 Large Swing Occurrence (1.5 * sigma_trail): ROC AUC / Bits vs HAR_LINEAR")
    lines.append("-" * 98)
    for hk in ("H7", "H14", "H30"):
        blk = payload["metrics"]["q1"][hk]["1p5_sigma"]
        lines.append(f"  {hk} (cases={blk['cases']}, event_rate={blk['event_rate']:.3f}):")
        for m in tdnn16.ALL_MODELS:
            md = blk["models"][m]
            lines.append(
                f"    {m:26s} AUC={md['auc']:.4f}  BSS={md['bss_vs_baserate']:+.4f}  "
                f"bits_vs_base={md['bits_vs_baserate']:+.4f}  bits_vs_HAR={md['bits_vs_har']:+.4f} (p={md['p_bits_vs_har']:.4f})"
            )
    lines.append("")

    lines.append("3. Q2 Future Segment Range & 5-Min Realized Volatility: QLIKE % Error Reduction vs HAR_LINEAR")
    lines.append("-" * 98)
    for hk in ("H7", "H14", "H30"):
        lines.append(f"  {hk}:")
        for m in tdnn16.ALL_MODELS:
            sp = payload["metrics"]["q2"][hk]["peak_to_trough_log_span"]["models"][m]
            rv = payload["metrics"]["q2"][hk]["realized_volatility"]["models"][m]
            lines.append(
                f"    {m:26s} Span QLIKE={sp['qlike']:.4f} ({sp['qlike_red_vs_har_pct']:+6.2f}% vs HAR, p={sp['p_qlike_vs_har']:.4f}, logRMSE {sp['log_rmse_red_vs_har_pct']:+5.2f}%) | "
                f"RV5 QLIKE={rv['qlike']:.4f} ({rv['qlike_red_vs_har_pct']:+6.2f}% vs HAR, p={rv['p_qlike_vs_har']:.4f}, MCS={rv['mcs_p']:.3f})"
            )
    lines.append("")

    lines.append("4. Q3 Directional Asymmetry (Bounded / Up >= +1.5s / Down <= -1.5s): Exact Bits Decomposition")
    lines.append("-" * 98)
    for hk in ("H7", "H14", "H30"):
        blk = payload["metrics"]["q3"][hk]
        cr = blk["class_rates"]
        lines.append(
            f"  {hk} (bounded={cr['bounded']:.3f}, up={cr['up_breakout']:.3f}, down={cr['down_drop']:.3f}, whipsaw={blk['whipsaw_both_hit_rate']:.3f}):"
        )
        for m in tdnn16.ALL_MODELS:
            md = blk["models"][m]
            lines.append(
                f"    {m:26s} 3cls_bits={md['bits_3class_vs_baserate']:+.4f} = mag_bits({md['bits_unsigned_magnitude']:+.4f}) "
                f"+ P(sw)*dir_bits({md['bits_direction_total_contrib']:+.4f}) | AUC(Up|Sw)={md['auc_up_vs_down_given_swing']:.4f} (p_dir={md['p_direction_given_swing_positive']:.4f})"
            )
    lines.append("")

    lines.append("5. Q4 Bitcoin $100,000 Buy/Sell/Hold Utility (2020-01-02 .. 2026-12-23, lag=1, with costs)")
    lines.append("-" * 98)
    st = payload["strategy_q4"]
    bh_key = st["locked_primary_key_tbill"]
    bh_ref = st["strategies_lag1"][bh_key]
    lines.append(
        f"  Buy-and-Hold BTC: terminal=${bh_ref['buy_and_hold_terminal_usd']:,.0f}, max_drawdown={bh_ref['buy_and_hold_max_drawdown']:.1%}"
    )
    for m in [*tdnn16.TDNN_ARCHS, "DENSE_SUMMARY", "HAR_LINEAR"]:
        for safe in ("TBILL", "MSCI"):
            rec = st["strategies_lag1"][f"{m}|{lm}|{safe}"]
            lines.append(
                f"    {m:26s} | {lm:11s} | {safe:5s}: share={rec['mean_share']:.2f} trades={rec['rebalances']:3d} "
                f"end=${rec['terminal_usd']:10,.0f} (const=${rec['constant_share_terminal_usd']:10,.0f}) "
                f"maxDD={rec['max_drawdown']:.1%} (const={rec['constant_share_max_drawdown']:.1%}, p_shift_DD={rec['p_shift_max_drawdown']:.4f}, p_shift_end={rec['p_shift_terminal']:.4f})"
            )
    return "\n".join(lines) + "\n"


def run_test(
    data_dir: str | Path | None = None,
    val_path: Path | None = None,
    transfer_path: Path | None = None,
    out_json: Path | None = None,
    out_txt: Path | None = None,
) -> dict[str, Any]:
    t0 = time.time()
    vfile = val_path or (HERE / "val16.json")
    if not vfile.exists():
        raise FileNotFoundError(f"Validation lock file required before holdout run: {vfile}")
    val_data = json.loads(vfile.read_text(encoding="utf-8"))

    locked_windows = {k: int(v) for k, v in val_data["locked_windows_per_architecture"].items()}
    locked_arch = str(val_data["locked_primary_candidate"]["architecture"])
    locked_w = int(val_data["locked_primary_candidate"]["window"])
    locked_mode = str(val_data["locked_strategy_selection"]["locked_strategy_mode"])

    cfg = dict(tdnn16.DEFAULT_CONFIG)
    btc = data16.load_bitcoin(data_dir)
    us_table = data16.load_us_strategy_calendar(data_dir)

    # Fit 2019..2026 so December 2019 provides causal lag 1..5 signals for early January 2020
    all_preds, all_rows, meta = tdnn16.run_annual_walkforward_bitcoin(
        btc_panel=btc,
        years=[2019, *HOLDOUT_YEARS],
        arch_windows=locked_windows,
        cfg=cfg,
    )

    hold_mask = btc["days"][all_rows] >= "2020-01-01"
    hold_rows = all_rows[hold_mask]
    hold_preds = _slice_preds(all_preds, hold_mask)

    scored = tdnn16.score_predictions(hold_preds, btc, hold_rows, cfg)

    # Sub-period stability split: 2020-2022 vs 2023-2026
    mask_a = btc["days"][hold_rows] <= "2022-12-31"
    mask_b = btc["days"][hold_rows] >= "2023-01-01"
    scored_2020_2022 = tdnn16.score_predictions(_slice_preds(hold_preds, mask_a), btc, hold_rows[mask_a], cfg)
    scored_2023_2026 = tdnn16.score_predictions(_slice_preds(hold_preds, mask_b), btc, hold_rows[mask_b], cfg)

    subperiods = {}
    for label_sp, sc_sp in (("2020_2022", scored_2020_2022), ("2023_2026", scored_2023_2026)):
        subperiods[label_sp] = {
            m: {
                "q1_H30_auc": sc_sp["q1"]["H30"]["1p5_sigma"]["models"][m]["auc"],
                "q2_H30_span_qlike_red_vs_har_pct": sc_sp["q2"]["H30"]["peak_to_trough_log_span"]["models"][m]["qlike_red_vs_har_pct"],
                "q2_H30_rvol_qlike_red_vs_har_pct": sc_sp["q2"]["H30"]["realized_volatility"]["models"][m]["qlike_red_vs_har_pct"],
                "q3_H30_cond_dir_auc": sc_sp["q3"]["H30"]["models"][m]["auc_up_vs_down_given_swing"],
            }
            for m in tdnn16.ALL_MODELS
        }

    # Window-length sensitivity on 2020-2026 for the locked primary architecture across W in {21, 63, 126}
    w_sens_preds, w_sens_rows, _ = tdnn16.run_annual_walkforward_bitcoin(
        btc_panel=btc,
        years=HOLDOUT_YEARS,
        arch_windows={f"{locked_arch}@W{w}": int(w) for w in cfg["windows"]},
        cfg=cfg,
    )
    w_sens_sc = tdnn16.score_predictions(w_sens_preds, btc, w_sens_rows, cfg)
    window_sensitivity = {
        f"W{w}": {
            "composite_score": tdnn16.validation_composite_score(w_sens_sc, f"{locked_arch}@W{w}"),
            "q1_H30_auc": w_sens_sc["q1"]["H30"]["1p5_sigma"]["models"][f"{locked_arch}@W{w}"]["auc"],
            "q2_H30_span_qlike_red_vs_har_pct": w_sens_sc["q2"]["H30"]["peak_to_trough_log_span"]["models"][f"{locked_arch}@W{w}"]["qlike_red_vs_har_pct"],
            "q2_H30_rvol_qlike_red_vs_har_pct": w_sens_sc["q2"]["H30"]["realized_volatility"]["models"][f"{locked_arch}@W{w}"]["qlike_red_vs_har_pct"],
            "q3_H30_cond_dir_auc": w_sens_sc["q3"]["H30"]["models"][f"{locked_arch}@W{w}"]["auc_up_vs_down_given_swing"],
        }
        for w in cfg["windows"]
    }

    # Intraday OHLC high-low range diagnostic on Bitcoin (comparing close-span vs high-low bar span)
    vh30 = np.flatnonzero(np.isfinite(btc["y_hl_span"][hold_rows, 2]))
    y_hl30 = btc["y_hl_span"][hold_rows[vh30], 2].astype(float)
    y_cl30 = btc["y_span"][hold_rows[vh30], 2].astype(float)
    hl_scale = float(np.mean(y_hl30 / y_cl30))
    ql_hl_har = tdnn16.qlike_np(y_hl30, hold_preds["HAR_LINEAR"]["span"][vh30, 2] * hl_scale).mean()
    ohlc_hl_span_diag = {
        m: float(100.0 * (1.0 - tdnn16.qlike_np(y_hl30, hold_preds[m]["span"][vh30, 2] * hl_scale).mean() / ql_hl_har))
        for m in tdnn16.ALL_MODELS
    }

    seq2seq_sub = evaluate_seq2seq_subwindows(
        hold_preds["SEQ2SEQ_WINDOW_TDNN"], hold_preds["TRAILING_BASERATE"], btc, hold_rows
    )

    strat = evaluate_bitcoin_strategies(
        btc_panel=btc,
        all_rows=all_rows,
        all_preds=all_preds,
        us_table=us_table,
        locked_arch=locked_arch,
        locked_mode=locked_mode,
        cfg=cfg,
    )

    tfile = transfer_path or (HERE / "transfer16.json")
    transfer_data = json.loads(tfile.read_text(encoding="utf-8")) if tfile.exists() else None

    hyp = build_hypothesis_tables(
        scored=scored,
        strat=strat,
        locked_arch=locked_arch,
        locked_mode=locked_mode,
        transfer_data=transfer_data,
    )

    payload = {
        "stage": "holdout_2020_2026",
        "holdout_years": HOLDOUT_YEARS,
        "holdout_cases": int(len(hold_rows)),
        "first_day": str(btc["days"][hold_rows[0]]),
        "last_day": str(btc["days"][hold_rows[-1]]),
        "elapsed_seconds": round(time.time() - t0, 2),
        "locked_primary_architecture": locked_arch,
        "locked_primary_window": locked_w,
        "locked_windows_per_architecture": locked_windows,
        "locked_strategy_mode": locked_mode,
        "hypothesis_tests": hyp,
        "metrics": scored,
        "subperiod_stability": subperiods,
        "locked_architecture_window_sensitivity": window_sensitivity,
        "seq2seq_subwindow_profile_metrics": seq2seq_sub,
        "bitcoin_ohlc_high_low_span_qlike_red_vs_har_H30_pct": ohlc_hl_span_diag,
        "strategy_q4": strat,
        "fit_logs": {k: [r for r in v if r["year"] >= 2020] for k, v in meta["fit_logs"].items()},
    }

    jdest = out_json or (HERE / "test16.json")
    tdest = out_txt or (HERE / "test16.txt")
    jdest.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    report_txt = format_text_report(payload)
    tdest.write_text(report_txt, encoding="utf-8")
    return payload


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-dir", default=None, help="External dataset root (or POWSEC_DATA_DIR)")
    ap.add_argument("--val", type=Path, default=HERE / "val16.json", help="Validation JSON path")
    ap.add_argument("--transfer", type=Path, default=HERE / "transfer16.json", help="Optional transfer JSON path")
    ap.add_argument("--out-json", type=Path, default=HERE / "test16.json", help="Output JSON path")
    ap.add_argument("--out-txt", type=Path, default=HERE / "test16.txt", help="Output TXT path")
    args = ap.parse_args()
    res = run_test(
        data_dir=args.data_dir,
        val_path=args.val,
        transfer_path=args.transfer,
        out_json=args.out_json,
        out_txt=args.out_txt,
    )
    print((args.out_txt).read_text(encoding="utf-8"))
