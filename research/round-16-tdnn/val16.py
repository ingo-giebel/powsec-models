"""Pre-holdout (2016-2019) causal validation and candidate lock for Round 16 TDNN."""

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
VAL_YEARS = [2016, 2017, 2018, 2019]


def evaluate_validation_strategy(
    btc_panel: dict[str, Any],
    val_rows: np.ndarray,
    preds: dict[str, dict[str, np.ndarray]],
    us_table: pd.DataFrame,
    candidate_label: str,
    cfg: dict[str, Any],
) -> dict[str, Any]:
    """Select between RISK_GATE and ASYM_SIZING strictly on 2016-2019 validation returns."""
    utc_days = btc_panel["days"][val_rows]
    p_cand = preds[candidate_label]["p_dir3"][:, 2]  # H=30 is index 2
    p_base = preds["TRAILING_BASERATE"]["p_dir3"][:, 2]

    cal = us_table.index
    mask_us = (cal >= pd.Timestamp("2016-01-04")) & (cal <= pd.Timestamp("2019-12-31"))
    idx_us = np.flatnonzero(mask_us)
    idx_us = idx_us[idx_us + 1 < len(cal)]

    # Strict causal alignment: US close d (16:00 NY) uses last completed UTC day d - 1
    prior_utc = (cal[idx_us] - pd.Timedelta(days=1)).strftime("%Y-%m-%d").to_numpy()
    pos = np.searchsorted(utc_days, prior_utc, side="right") - 1
    valid_align = pos >= 0
    idx_us = idx_us[valid_align]
    pos = pos[valid_align]

    ret_btc = us_table["BTC"].to_numpy()[idx_us + 1] / us_table["BTC"].to_numpy()[idx_us] - 1.0
    ret_tb = us_table["TBILL"].to_numpy()[idx_us + 1] / us_table["TBILL"].to_numpy()[idx_us] - 1.0

    results: dict[str, Any] = {}
    best_mode = "RISK_GATE"
    best_obj = -1e9
    for mode in ("RISK_GATE", "ASYM_SIZING"):
        w_raw = tdnn16.strategy_signals_from_preds(
            p_cand[pos], p_base[pos], mode=mode, band=float(cfg["rebalance_band"])
        )
        # lag = 1 trading day execution
        w_lag1 = np.r_[1.0, w_raw[:-1]]
        ev = tdnn16.evaluate_portfolio_path(
            w_lag1,
            ret_btc,
            ret_tb,
            cost_risky=float(cfg["costs"]["BTC"]),
            cost_safe=float(cfg["costs"]["TBILL"]),
            capital=float(cfg["start_capital_usd"]),
            shift_guard=int(cfg["shift_guard_days"]),
        )
        mean_daily_g = ev["log_growth"] / max(1, ev["days"])
        max_log_dd = abs(np.log1p(max(ev["max_drawdown"], -0.99)))
        obj = float(mean_daily_g - 0.5 * (max_log_dd))
        ev["validation_objective"] = obj
        results[mode] = ev
        if obj > best_obj:
            best_obj = obj
            best_mode = mode

    return {"modes": results, "locked_strategy_mode": best_mode}


def run_validation(data_dir: str | Path | None = None, out_path: Path | None = None) -> dict[str, Any]:
    t0 = time.time()
    cfg = dict(tdnn16.DEFAULT_CONFIG)
    btc = data16.load_bitcoin(data_dir, last_day="2019-12-31")
    us_table = data16.load_us_strategy_calendar(data_dir).loc[:"2019-12-31"]
    assert max(btc["days"]) <= "2019-12-31" and us_table.index.max() < pd.Timestamp("2020-01-01")

    arch_windows = {
        f"{arch}@W{w}": int(w)
        for arch in tdnn16.TDNN_ARCHS
        for w in cfg["windows"]
    }

    preds, val_rows, meta = tdnn16.run_annual_walkforward_bitcoin(
        btc_panel=btc,
        years=VAL_YEARS,
        arch_windows=arch_windows,
        cfg=cfg,
    )
    scored = tdnn16.score_predictions(preds, btc, val_rows, cfg)

    composites = {
        m_name: float(tdnn16.validation_composite_score(scored, m_name))
        for m_name in preds
    }

    locked_windows: dict[str, int] = {}
    arch_table: dict[str, Any] = {}
    for arch in tdnn16.TDNN_ARCHS:
        by_w = {int(w): composites[f"{arch}@W{w}"] for w in cfg["windows"]}
        best_w = max(by_w, key=lambda k: by_w[k])
        locked_windows[arch] = int(best_w)
        arch_table[arch] = {
            "scores_by_window": {f"W{w}": by_w[int(w)] for w in cfg["windows"]},
            "locked_window": int(best_w),
            "best_composite_score": float(by_w[best_w]),
        }

    best_arch = max(tdnn16.TDNN_ARCHS, key=lambda a: arch_table[a]["best_composite_score"])
    best_w = locked_windows[best_arch]
    best_label = f"{best_arch}@W{best_w}"

    strat_lock = evaluate_validation_strategy(
        btc_panel=btc,
        val_rows=val_rows,
        preds=preds,
        us_table=us_table,
        candidate_label=best_label,
        cfg=cfg,
    )

    payload = {
        "stage": "validation_2016_2019",
        "validation_years": VAL_YEARS,
        "validation_cases": int(len(val_rows)),
        "first_day": str(btc["days"][val_rows[0]]),
        "last_day": str(btc["days"][val_rows[-1]]),
        "elapsed_seconds": round(time.time() - t0, 2),
        "composite_scores_all_candidates": composites,
        "architecture_window_selection": arch_table,
        "locked_windows_per_architecture": locked_windows,
        "locked_primary_candidate": {
            "architecture": best_arch,
            "window": int(best_w),
            "label": best_label,
            "validation_composite_score": float(composites[best_label]),
        },
        "locked_strategy_selection": strat_lock,
        "baseline_composite_scores": {
            b: composites[b]
            for b in ("DENSE_SUMMARY", "HAR_LINEAR", "TRAILING_BASERATE", "EMPIRICAL_PERSISTENCE")
        },
        "validation_metrics": scored,
        "fit_logs": meta["fit_logs"],
    }

    dest = out_path or (HERE / "val16.json")
    dest.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-dir", default=None, help="External dataset root (or POWSEC_DATA_DIR)")
    ap.add_argument("--out", type=Path, default=HERE / "val16.json", help="Output JSON path")
    args = ap.parse_args()
    res = run_validation(data_dir=args.data_dir, out_path=args.out)
    lc = res["locked_primary_candidate"]
    print(
        f"Validation 2016-2019 complete ({res['validation_cases']} days, {res['elapsed_seconds']:.1f}s): "
        f"locked primary = {lc['architecture']} (W={lc['window']}, S_val={lc['validation_composite_score']:+.4f}), "
        f"strategy = {res['locked_strategy_selection']['locked_strategy_mode']}"
    )
    for arch, rec in res["architecture_window_selection"].items():
        print(f"  {arch:25s} locked W={rec['locked_window']:3d} | {rec['scores_by_window']}")
    print("  Baselines:", {k: round(v, 4) for k, v in res["baseline_composite_scores"].items()})
