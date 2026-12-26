#!/usr/bin/env python3
"""Round 18 systematic multi-factor ablations across nine experimental axes:
  1. Feature Tiers (Tier 1 Price/Vol/Volume, Tier 2 +Core Rates/Stress, Tier 3 +90-Feature Macro/Sentiment)
  2. Price Representations (Daily Close, Overnight+Intraday Decomp, 5-Min Bar-Volume-Weighted Proxy + VW Fills)
  3. Causal Preprocessing (Vol-Normalized, Rolling 252d Rank, Expanding Z-Score, EWMA Detrended)
  4. Learning Algorithms (AdamW, SGD+Nesterov+Cosine, RMSprop, SAM rho=0.05)
  5. Loss Objectives (3-Way Cross-Entropy, Huber Excess, Pairwise Margin, Cost-Aware Relative Log-Utility)
  6. Network Depth x Width (1x32, 2x64, 3x128, 4x256, 6x128-Residual)
  7. Training Cycles / Epochs (10, 25, 60, 150)
  8. Target Mode x Rebalancing Rule ({Endpoint, Path Excursion} x {Conviction Hysteresis, Rolling H-Day})
  9. Cross-Coin Crypto Universe (BTC-only vs 6-Coin Causal Basket [BTC,ETH,LTC,XRP,BCH,XLM] + individual coins)

Evaluates both pre-2020 validation (2017-2019, strictly <= 2019-12-31) and 2020-2026 holdout
across 5 deterministic seeds (0..4) per configuration. Supports --check zero-data startup.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import os
import sys
import time
import warnings
from pathlib import Path
from typing import Any

for _env_var in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_env_var, "1")

warnings.filterwarnings("ignore")
sys.dont_write_bytecode = True

import numpy as np

from data18 import (
    COST,
    FEE_MULTIPLIERS,
    SIX_COINS,
    build_horizon_targets,
    build_tier_channels,
    build_window_representations,
    forecast_skill_metrics,
    get_asset_price_matrix,
    load_round18_bundle,
    portfolio_metrics,
    preprocess_channels,
    resolve_data_root,
    validation_composite_score,
)
from models18 import (
    DEPTH_WIDTH_CONFIGS,
    DIRECT_POLICY_ARCHS,
    EPOCH_BUDGETS,
    LOSSES,
    OPTIMIZERS,
    build_benchmark_allocation,
    translate_signals_to_weights,
    walkforward_predict,
)

HERE = Path(__file__).resolve().parent
ABLATION_SEEDS = (0, 1, 2, 3, 4)
ALL_WALK_YEARS = [2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026]

_ABL_CTX: dict[str, Any] = {}


def _init_abl_worker(data_root_str: str) -> None:
    global _ABL_CTX
    _ABL_CTX = {"bundle": load_round18_bundle(Path(data_root_str), cut=False)}


def _run_ablation_spec(spec: dict[str, Any]) -> tuple[str, str, dict[str, Any]]:
    b = _ABL_CTX["bundle"]
    axis = spec["axis"]
    label = spec["label"]
    arch = spec["arch"]
    W = int(spec["W"])
    H = int(spec["H"])
    cfg = dict(spec["config"])

    tier = str(cfg.get("tier", "tier2"))
    price_rep = str(cfg.get("price_rep", "close"))
    preproc = str(cfg.get("preprocess", "vol_norm"))
    crypto_leg = str(cfg.get("crypto_leg", "btc"))
    exec_fill = str(cfg.get("exec_fill", "close"))
    rule = str(cfg.get("rebalance_rule", "conviction_hysteresis"))
    direct = arch in DIRECT_POLICY_ARCHS

    px_mat, R_leg = get_asset_price_matrix(b, price_rep=price_rep, crypto_leg=crypto_leg)
    if crypto_leg == "btc" and exec_fill == "vw_proxy_5m":
        R_exec = b["R_vw_proxy"]
    else:
        R_exec = R_leg

    # Origin validity mask for coins listed after 2012 (e.g., ETH, BCH, XLM)
    origin_ok = None
    if crypto_leg in SIX_COINS and crypto_leg != "btc":
        c_idx = SIX_COINS.index(crypto_leg)
        origin_ok = b["coins6"]["avail_mask"][:, c_idx]

    S_raw, ch_names = build_tier_channels(b, tier=tier, price_rep=price_rep, crypto_leg=crypto_leg)
    S_proc = preprocess_channels(S_raw, mode=preproc)
    win_rep = build_window_representations(S_proc, W)
    if origin_ok is not None:
        win_rep["valid_x"] = win_rep["valid_x"] & origin_ok

    # 1. Pre-2020 strictly isolated slice (<= i19_end)
    n_pre = b["i19_end"] + 1
    i17, i19_end = b["i17"], b["i19_end"]
    win_pre = {
        "W": W,
        "L_tok": win_rep["L_tok"],
        "X_seq": win_rep["X_seq"][:n_pre],
        "X_tab": win_rep["X_tab"][:n_pre],
        "valid_x": win_rep["valid_x"][:n_pre],
    }
    tgt_pre = build_horizon_targets(
        px_mat[:n_pre], H, origin_valid_mask=(origin_ok[:n_pre] if origin_ok is not None else None)
    )

    p_pre_seeds = []
    for s in ABLATION_SEEDS:
        wf_pre = walkforward_predict(
            arch,
            b["cal"][:n_pre],
            win_pre,
            tgt_pre,
            eval_years=[2016, 2017, 2018, 2019],
            seed=s,
            config=cfg,
            max_train_cutoff_idx=i19_end,
        )
        p_pre_seeds.append(wf_pre["P_pred"])
    P_pre_ens = np.nanmean(np.stack(p_pre_seeds, axis=0), axis=0)

    val_mask = np.zeros(n_pre, dtype=bool)
    val_mask[i17:i19_end] = True
    f_pre = forecast_skill_metrics(P_pre_ens, tgt_pre, val_mask)
    w_pre_lags, rm_pre_lags = [], []
    for d in range(6):
        wl, rml = translate_signals_to_weights(P_pre_ens, i17, i19_end, H=H, lag=1 + d, rule=rule, direct_policy=direct)
        w_pre_lags.append(wl)
        rm_pre_lags.append(rml)
    v_pre = validation_composite_score(
        w_pre_lags, rm_pre_lags, R_exec[i17:i19_end], mean_pairwise_auc=f_pre["mean_pairwise_auc"]
    )

    # 2. Out-of-sample 2020-2026 holdout walk-forward (causal annual refits 2019..2026)
    tgt_full = build_horizon_targets(px_mat, H, origin_valid_mask=origin_ok)
    p_hold_seeds = []
    for s in ABLATION_SEEDS:
        wf_h = walkforward_predict(
            arch,
            b["cal"],
            win_rep,
            tgt_full,
            eval_years=[2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026],
            seed=s,
            config=cfg,
        )
        p_hold_seeds.append(wf_h["P_pred"])
    P_hold_ens = np.nanmean(np.stack(p_hold_seeds, axis=0), axis=0)

    i0, i1 = b["i20"], b["i_end"]
    hold_mask = np.zeros(b["n"], dtype=bool)
    hold_mask[i0:i1] = True
    f_hold = forecast_skill_metrics(P_hold_ens, tgt_full, hold_mask)

    R_hold = R_exec[i0:i1]
    bh_w, bh_rm = build_benchmark_allocation("BUY_HOLD_BTC", b, i0, i1, lag=1)
    bh_leg_final = portfolio_metrics(bh_w, R_hold, cost=COST, rebal_mask=bh_rm)["final"]

    m_lags = []
    for d in range(6):
        wl, rml = translate_signals_to_weights(P_hold_ens, i0, i1, H=H, lag=1 + d, rule=rule, direct_policy=direct)
        m_lags.append(portfolio_metrics(wl, R_hold, cost=COST, rebal_mask=rml, hold_btc_final=bh_leg_final))

    w0_h, rm0_h = translate_signals_to_weights(P_hold_ens, i0, i1, H=H, lag=1, rule=rule, direct_policy=direct)
    fee_5x = portfolio_metrics(w0_h, R_hold, cost=COST * 5.0, rebal_mask=rm0_h)["final"]

    res = {
        "arch": arch,
        "W": W,
        "H": H,
        "n_channels": len(ch_names),
        "config": cfg,
        "pre2020_validation": {
            "val_score": v_pre["val_score"],
            "mean_pairwise_auc": f_pre["mean_pairwise_auc"],
            "mean_excursion_auc": f_pre["mean_excursion_auc"],
            "lag0_final": v_pre["lag0"]["final"],
            "mean_0_5d_final": v_pre["mean_0_5d_final"],
            "sharpe": v_pre["lag0"]["sharpe"],
            "max_dd": v_pre["lag0"]["max_dd"],
        },
        "holdout_2020_2026": {
            "forecast": f_hold,
            "lag0": m_lags[0],
            "mean_0_5d_final": float(np.mean([m["final"] for m in m_lags])),
            "mean_0_5d_ann_log_growth": float(np.mean([m["ann_log_growth"] for m in m_lags])),
            "fee_5x_final": float(fee_5x),
            "crypto_leg_buy_hold_final": float(bh_leg_final),
        },
    }
    return axis, label, res


def main() -> None:
    parser = argparse.ArgumentParser(description="Round 18 multi-axis factorial ablations.")
    parser.add_argument("--data-root", default=None, help="Path to cached data root (or POWSEC_DATA_ROOT).")
    parser.add_argument("--workers", type=int, default=min(12, os.cpu_count() or 4), help="Worker processes.")
    parser.add_argument("--check", action="store_true", help="Run zero-data startup check and exit.")
    args = parser.parse_args()

    if args.check:
        print(
            json.dumps(
                {
                    "status": "ok",
                    "mode": "zero-data-check",
                    "ablation_axes": 9,
                    "seeds_per_cell": len(ABLATION_SEEDS),
                    "coins_checked": list(SIX_COINS),
                }
            )
        )
        return

    t0 = time.perf_counter()
    val_path = HERE / "val18.json"
    if not val_path.exists():
        raise FileNotFoundError("val18.json not found. Run val18.py first.")
    val_data = json.loads(val_path.read_text(encoding="utf-8"))
    lp = val_data["locked_primary"]

    # Reference architecture & (W*, H*): use locked primary NN (and if locked primary is tabular
    # direct policy, also verify Tier/Price/Optimizer on sequence-capable primary or locked arch!)
    ref_arch = lp["arch"]
    ref_W = int(lp["W"])
    ref_H = int(lp["H"])
    ref_cfg = dict(lp["config"])

    specs: list[dict[str, Any]] = []

    # Axis 1: Data & Macro Feature Tiers
    for tier in ("tier1", "tier2", "tier3"):
        specs.append({
            "axis": "feature_tiers",
            "label": tier,
            "arch": ref_arch,
            "W": ref_W,
            "H": ref_H,
            "config": {**ref_cfg, "tier": tier},
        })

    # Axis 2: Price Representation & 5-Min Bar-Volume-Weighted Proxy Fill Sensitivity
    for prep_label, prep, efill in (
        ("daily_close_to_close", "close", "close"),
        ("open_close_overnight_decomp", "open_close", "close"),
        ("vw_proxy_5m_features_close_fills", "vw_proxy_5m", "close"),
        ("vw_proxy_5m_features_and_fills", "vw_proxy_5m", "vw_proxy_5m"),
    ):
        specs.append({
            "axis": "price_representations",
            "label": prep_label,
            "arch": ref_arch,
            "W": ref_W,
            "H": ref_H,
            "config": {**ref_cfg, "price_rep": prep, "exec_fill": efill},
        })

    # Axis 3: Preprocessing Variations
    for pmode in ("vol_norm", "rolling_rank", "expanding_z", "ewma_detrend"):
        specs.append({
            "axis": "preprocessing",
            "label": pmode,
            "arch": ref_arch,
            "W": ref_W,
            "H": ref_H,
            "config": {**ref_cfg, "preprocess": pmode},
        })

    # Axis 4: Learning Algorithms / Optimizers
    for opt_n in OPTIMIZERS:
        specs.append({
            "axis": "optimizers",
            "label": opt_n,
            "arch": ref_arch,
            "W": ref_W,
            "H": ref_H,
            "config": {**ref_cfg, "optimizer": opt_n},
        })

    # Axis 5: Training Losses
    for loss_n in LOSSES:
        specs.append({
            "axis": "losses",
            "label": loss_n,
            "arch": ref_arch,
            "W": ref_W,
            "H": ref_H,
            "config": {**ref_cfg, "loss": loss_n},
        })

    # Axis 6: Network Depth & Width
    for dw in DEPTH_WIDTH_CONFIGS:
        specs.append({
            "axis": "depth_width",
            "label": dw,
            "arch": ref_arch,
            "W": ref_W,
            "H": ref_H,
            "config": {**ref_cfg, "depth_width": dw},
        })

    # Axis 7: Training Cycles / Epochs
    for ep in EPOCH_BUDGETS:
        specs.append({
            "axis": "epochs",
            "label": f"epochs_{ep}",
            "arch": ref_arch,
            "W": ref_W,
            "H": ref_H,
            "config": {**ref_cfg, "epochs": int(ep)},
        })

    # Axis 8: Target Mode (Endpoint vs Within-Horizon Path Excursion) x Rebalancing Rule
    for tmode in ("endpoint", "excursion"):
        for rrule in ("conviction_hysteresis", "rolling_H"):
            specs.append({
                "axis": "target_and_rebalancing",
                "label": f"{tmode}__{rrule}",
                "arch": ref_arch,
                "W": ref_W,
                "H": ref_H,
                "config": {**ref_cfg, "target_mode": tmode, "rebalance_rule": rrule},
            })

    # Axis 9: Cross-Coin Crypto Basket (BTC, ETH, LTC, XRP, BCH, XLM) vs BTC-Only & Individual Coins
    for cleg in ("btc", "basket6", "eth", "ltc", "xrp", "bch", "xlm"):
        specs.append({
            "axis": "crypto_universe",
            "label": cleg,
            "arch": ref_arch,
            "W": ref_W,
            "H": ref_H,
            "config": {**ref_cfg, "crypto_leg": cleg},
        })

    root = resolve_data_root(args.data_root)
    grouped: dict[str, dict[str, Any]] = {}
    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init_abl_worker, initargs=(str(root),)) as ex:
        for axis, label, res in ex.map(_run_ablation_spec, specs):
            grouped.setdefault(axis, {})[label] = res

    payload = {
        "metadata": {
            "round": 18,
            "stage": "systematic_factorial_ablations",
            "reference_model": {"arch": ref_arch, "W": ref_W, "H": ref_H, "config": ref_cfg},
            "seeds_per_configuration": list(ABLATION_SEEDS),
            "total_configurations": len(specs),
            "elapsed_seconds": round(time.perf_counter() - t0, 2),
        },
        "axes": grouped,
    }

    out_path = HERE / "ablation18.json"
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "status": "ok",
                "ablation18_json": out_path.name,
                "axes": list(grouped.keys()),
                "total_configurations": len(specs),
                "elapsed_seconds": payload["metadata"]["elapsed_seconds"],
            }
        )
    )


if __name__ == "__main__":
    main()
