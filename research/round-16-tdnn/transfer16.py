"""Out-of-sample cross-asset transfer and protection tests (Q4) for Round 16 TDNN."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import time
from typing import Any

import numpy as np
import pandas as pd

import data16
import tdnn16

HERE = Path(__file__).resolve().parent
HOLDOUT_YEARS = [2020, 2021, 2022, 2023, 2024, 2025, 2026]


def _fast_prior_baserate(
    panel: dict[str, Any],
    rows: np.ndarray,
    prior: dict[str, np.ndarray],
) -> dict[str, np.ndarray]:
    """Causal expanding empirical base rate blended with pre-year training prior for young assets."""
    n_r = len(rows)
    p_bin = np.zeros((n_r, 3, 3), dtype=np.float64)
    p_dir3 = np.zeros((n_r, 3, 3), dtype=np.float64)
    span = np.zeros((n_r, 3), dtype=np.float64)
    rvar = np.zeros((n_r, 3), dtype=np.float64)

    h_bars = panel["horizons"][-1]
    yb = panel["y_bin"]
    yd = panel["y_dir3"]
    ys = panel["y_span"]
    yr = panel["y_rvar"]
    anc_s = panel["anchor_span"]
    anc_v = panel["anchor_rvar"]

    # Precompute cumulative sums of valid completed targets up to index k
    valid_all = np.isfinite(ys[:, -1]) & (yd[:, -1] >= 0)
    v_float = valid_all.astype(np.float64)
    cum_cnt = np.r_[0.0, np.cumsum(v_float)]

    yb_clean = np.where(valid_all[:, None, None], np.nan_to_num(yb, nan=0.0), 0.0)
    cum_yb = np.concatenate([np.zeros((1, 3, 3)), np.cumsum(yb_clean, axis=0)], axis=0)

    yd_oh = np.zeros((len(yd), 3, 3), dtype=np.float64)
    for hi in range(3):
        for c in range(3):
            yd_oh[:, hi, c] = np.where(valid_all, (yd[:, hi] == c).astype(np.float64), 0.0)
    cum_yd = np.concatenate([np.zeros((1, 3, 3)), np.cumsum(yd_oh, axis=0)], axis=0)

    prior_w = 60.0
    for idx_i, r in enumerate(rows):
        done_end = max(0, int(r) - int(h_bars))
        cnt = cum_cnt[done_end]
        p_bin[idx_i] = np.clip(
            (cum_yb[done_end] + prior_w * prior["bin"]) / (cnt + prior_w),
            1e-4,
            1.0 - 1e-4,
        )
        d3 = (cum_yd[done_end] + prior_w * prior["dir3"]) / (cnt + prior_w)
        d3 = np.clip(d3, 1e-4, 1.0 - 1e-4)
        p_dir3[idx_i] = d3 / d3.sum(axis=-1, keepdims=True)
        span[idx_i] = np.exp(anc_s[r]) * prior["span_mult"]
        rvar[idx_i] = np.exp(anc_v[r]) * prior["rvar_mult"]

    return {
        "p_bin": p_bin,
        "p_dir3": p_dir3,
        "span": np.maximum(span, 1e-5),
        "rvar": np.maximum(rvar, 1e-8),
    }


def _compute_prior_from_btc(btc_panel: dict[str, Any], cutoff: str) -> dict[str, np.ndarray]:
    rows = tdnn16.eligible_rows(btc_panel, window=63, cutoff_day=cutoff, require_targets=True)
    yb = btc_panel["y_bin"][rows].mean(axis=0)
    yd = np.zeros((3, 3), dtype=np.float64)
    sp_m = np.zeros(3, dtype=np.float64)
    rv_m = np.zeros(3, dtype=np.float64)
    for hi in range(3):
        c = np.bincount(btc_panel["y_dir3"][rows, hi], minlength=3).astype(float)
        yd[hi] = np.clip(c / max(1.0, c.sum()), 1e-3, 1.0 - 1e-3)
        yd[hi] /= yd[hi].sum()
        sp_m[hi] = float(np.mean(btc_panel["y_span"][rows, hi] / np.exp(btc_panel["anchor_span"][rows, hi])))
        rv_m[hi] = float(np.mean(btc_panel["y_rvar"][rows, hi] / np.exp(btc_panel["anchor_rvar"][rows, hi])))
    return {"bin": yb, "dir3": yd, "span_mult": sp_m, "rvar_mult": rv_m}


def evaluate_panel_universe(
    panels: dict[str, dict[str, Any]],
    btc_models: dict[tuple[str, int], Any],
    btc_panel: dict[str, Any],
    locked_windows: dict[str, int],
    locked_mode: str,
    us_tbill: pd.Series,
    cost_risky: float,
    cost_safe: float,
    years: list[int],
    cfg: dict[str, Any],
    domain_models: dict[tuple[str, int], Any] | None = None,
) -> dict[str, Any]:
    """Evaluate zero-retraining BTC transfer (and optional within-domain refit) across an asset panel."""
    max_w = max(list(locked_windows.values()) + [63])
    model_keys = [*tdnn16.TDNN_ARCHS, "DENSE_SUMMARY", "HAR_LINEAR", "TRAILING_BASERATE"]
    if domain_models is not None:
        model_keys += ["DOMAIN_LOCKED_TDNN", "DOMAIN_HAR_LINEAR"]

    scores_sw30: dict[str, list[np.ndarray]] = {m: [] for m in model_keys}
    nll_sw30: dict[str, list[np.ndarray]] = {m: [] for m in model_keys}
    bs_sw30: dict[str, list[np.ndarray]] = {m: [] for m in model_keys}
    ql_span30: dict[str, list[np.ndarray]] = {m: [] for m in model_keys}
    cond_up30: dict[str, list[np.ndarray]] = {m: [] for m in model_keys}
    y_sw30_all: list[np.ndarray] = []
    y_dir30_all: list[np.ndarray] = []
    quarters_all: list[np.ndarray] = []
    asset_flags: list[tuple[str, bool, str]] = []  # (name, delisted, group)
    per_asset_auc: dict[str, dict[str, float]] = {}

    # Panel protection accumulators across trading paths
    prot_models = [locked_arch := next(iter(locked_windows)), "HAR_LINEAR"]  # overwritten below
    locked_primary_arch = cfg.get("_primary_arch", tdnn16.TDNN_ARCHS[0])
    prot_models = [locked_primary_arch, "DENSE_SUMMARY", "HAR_LINEAR"]
    if domain_models is not None:
        prot_models.append("DOMAIN_LOCKED_TDNN")
    asset_prot: dict[str, list[dict[str, float]]] = {m: [] for m in prot_models}

    tbill_daily_ret = us_tbill.pct_change().fillna(0.0)
    tbill_map = {d.strftime("%Y-%m-%d"): float(v) for d, v in tbill_daily_ret.items()}

    priors = {yr: _compute_prior_from_btc(btc_panel, f"{yr}-01-01") for yr in years}

    for name, panel in panels.items():
        store = tdnn16.MultiPanelTensorStore([panel])
        asset_rows_list: list[np.ndarray] = []
        asset_preds: dict[str, list[dict[str, np.ndarray]]] = {m: [] for m in model_keys}

        for yr in years:
            rows_yr = tdnn16.eligible_rows(
                panel,
                window=max_w,
                start_day=f"{yr}-01-01",
                end_day=f"{yr}-12-31",
                require_targets=False,
            )
            rows_yr = rows_yr[np.isfinite(panel["y_span"][rows_yr, 2]) & (panel["y_dir3"][rows_yr, 2] >= 0)]
            if len(rows_yr) == 0:
                continue
            asset_rows_list.append(rows_yr)

            for arch in tdnn16.TDNN_ARCHS:
                mdl = btc_models[(arch, yr)]
                asset_preds[arch].append(tdnn16.predict_neural_model(mdl, store, rows_yr))
            asset_preds["DENSE_SUMMARY"].append(
                tdnn16.predict_neural_model(btc_models[("DENSE_SUMMARY", yr)], store, rows_yr)
            )
            asset_preds["HAR_LINEAR"].append(
                tdnn16.predict_har_linear(btc_models[("HAR_LINEAR", yr)], panel, rows_yr)
            )
            asset_preds["TRAILING_BASERATE"].append(_fast_prior_baserate(panel, rows_yr, priors[yr]))

            if domain_models is not None:
                asset_preds["DOMAIN_LOCKED_TDNN"].append(
                    tdnn16.predict_neural_model(domain_models[("DOMAIN_LOCKED_TDNN", yr)], store, rows_yr)
                )
                asset_preds["DOMAIN_HAR_LINEAR"].append(
                    tdnn16.predict_har_linear(domain_models[("DOMAIN_HAR_LINEAR", yr)], panel, rows_yr)
                )

        if not asset_rows_list:
            continue

        arows = np.concatenate(asset_rows_list, axis=0)
        if len(arows) < 30:
            continue

        stitched = {
            m: {k: np.concatenate([p[k] for p in plist], axis=0) for k in plist[0]}
            for m, plist in asset_preds.items()
        }

        y_sw = panel["y_bin"][arows, 2, 0].astype(np.float64)
        y_sp = panel["y_span"][arows, 2].astype(np.float64)
        y_d3 = panel["y_dir3"][arows, 2].astype(np.int64)
        q_str = pd.to_datetime(panel["days"][arows]).to_period("Q").astype(str).to_numpy()

        y_sw30_all.append(y_sw)
        y_dir30_all.append(y_d3)
        quarters_all.append(q_str)
        delisted = bool(panel.get("delisted", False) or panel.get("delisted_early", False))
        grp = str(panel.get("asset_group", "crypto"))
        asset_flags.extend([(name, delisted, grp)] * len(arows))

        if 0.0 < y_sw.mean() < 1.0:
            per_asset_auc[name] = {
                m: tdnn16.roc_auc(stitched[m]["p_bin"][:, 2, 0], y_sw)
                for m in (locked_primary_arch, "HAR_LINEAR", "DENSE_SUMMARY")
            }

        for m in model_keys:
            pm = stitched[m]["p_bin"][:, 2, 0]
            p3 = stitched[m]["p_dir3"][:, 2]
            scores_sw30[m].append(pm)
            nll_sw30[m].append(tdnn16.binary_nll(pm, y_sw))
            bs_sw30[m].append((pm - y_sw) ** 2)
            ql_span30[m].append(tdnn16.qlike_np(y_sp, stitched[m]["span"][:, 2]))
            cond_up30[m].append(np.clip(p3[:, 1] / np.maximum(p3[:, 1] + p3[:, 2], 1e-6), 1e-5, 1.0 - 1e-5))

        # Per-asset Buy/Sell/Hold protection path over consecutive tradable rows
        valid_next = arows[arows + 1 < len(panel["days"])]
        if len(valid_next) >= 80:
            trim = len(valid_next)
            ret_a = np.expm1(panel["log_price"][valid_next + 1] - panel["log_price"][valid_next])
            ret_safe = np.array([tbill_map.get(str(d), 0.0) for d in panel["days"][valid_next]], dtype=np.float64)
            fresh_sub = panel["fresh"][valid_next + 1]
            base_d3 = stitched["TRAILING_BASERATE"]["p_dir3"][:trim, 2]

            for pm_name in prot_models:
                w_sig = tdnn16.strategy_signals_from_preds(
                    stitched[pm_name]["p_dir3"][:trim, 2],
                    base_d3,
                    mode=locked_mode,
                    band=float(cfg["rebalance_band"]),
                )
                # Hold position unchanged across suspended/non-fresh days, 1-day execution lag
                w_exec = np.r_[1.0, w_sig[:-1]]
                for ti in range(1, len(w_exec)):
                    if not fresh_sub[ti]:
                        w_exec[ti] = w_exec[ti - 1]
                ev = tdnn16.evaluate_portfolio_path(
                    w_exec,
                    ret_a,
                    ret_safe,
                    cost_risky=cost_risky,
                    cost_safe=cost_safe,
                    capital=1.0,
                    shift_guard=min(21, max(5, len(w_exec) // 6)),
                )
                asset_prot[pm_name].append(ev)

    y_all = np.concatenate(y_sw30_all)
    y_d3_all = np.concatenate(y_dir30_all)
    q_all = np.concatenate(quarters_all)
    scores_cat = {m: np.concatenate(scores_sw30[m]) for m in model_keys}

    auc_boot = tdnn16.quarter_block_auc_compare(
        scores_cat,
        y_all,
        q_all,
        ref_name="HAR_LINEAR",
        draws=1500,
        seed=int(cfg["seed"]) + 500,
    )

    ln2 = math.log(2.0)
    tb_nll = np.concatenate(nll_sw30["TRAILING_BASERATE"])
    tb_bs = np.concatenate(bs_sw30["TRAILING_BASERATE"])
    har_ql = np.concatenate(ql_span30["HAR_LINEAR"])
    sw_mask = y_d3_all != 0
    y_up_cond = (y_d3_all[sw_mask] == 1).astype(float)

    model_summary: dict[str, Any] = {}
    for m in model_keys:
        m_nll = np.concatenate(nll_sw30[m])
        m_bs = np.concatenate(bs_sw30[m])
        m_ql = np.concatenate(ql_span30[m])
        m_cu = np.concatenate(cond_up30[m])[sw_mask]
        model_summary[m] = {
            **auc_boot[m],
            "bss_vs_baserate": float(1.0 - m_bs.mean() / max(float(tb_bs.mean()), 1e-12)),
            "bits_vs_baserate": float(np.mean(tb_nll - m_nll) / ln2),
            "span_qlike_red_vs_har_pct": float(100.0 * (1.0 - m_ql.mean() / max(float(har_ql.mean()), 1e-12))),
            "auc_up_vs_down_given_swing": tdnn16.roc_auc(m_cu, y_up_cond) if len(y_up_cond) > 10 else 0.5,
        }

    # Breakdowns (delisted vs active, or asset groups)
    delist_mask = np.array([f[1] for f in asset_flags], dtype=bool)
    sub_breakdowns: dict[str, Any] = {}
    if delist_mask.any() and (~delist_mask).any():
        for tag, msk in (("active_pairs", ~delist_mask), ("delisted_or_ended_pairs", delist_mask)):
            sub_breakdowns[tag] = {
                "cases": int(msk.sum()),
                "event_rate": float(y_all[msk].mean()),
                "auc": {m: tdnn16.roc_auc(scores_cat[m][msk], y_all[msk]) for m in model_keys},
            }

    groups = sorted({f[2] for f in asset_flags})
    if len(groups) > 1:
        for g_name in groups:
            msk = np.array([f[2] == g_name for f in asset_flags], dtype=bool)
            if msk.sum() >= 50:
                sub_breakdowns[g_name] = {
                    "cases": int(msk.sum()),
                    "event_rate": float(y_all[msk].mean()),
                    "auc": {m: tdnn16.roc_auc(scores_cat[m][msk], y_all[msk]) for m in model_keys},
                }

    # Aggregate cross-asset portfolio protection summary
    prot_summary: dict[str, Any] = {}
    for pm_name, ev_list in asset_prot.items():
        if not ev_list:
            continue
        prot_summary[pm_name] = {
            "scored_assets": len(ev_list),
            "mean_share": float(np.mean([e["mean_share"] for e in ev_list])),
            "mean_max_drawdown": float(np.mean([e["max_drawdown"] for e in ev_list])),
            "constant_share_mean_max_drawdown": float(np.mean([e["constant_share_max_drawdown"] for e in ev_list])),
            "buy_and_hold_mean_max_drawdown": float(np.mean([e["buy_and_hold_max_drawdown"] for e in ev_list])),
            "mean_log_growth": float(np.mean([e["log_growth"] for e in ev_list])),
            "constant_share_mean_log_growth": float(np.mean([e["constant_share_log_growth"] for e in ev_list])),
            "buy_and_hold_mean_log_growth": float(np.mean([e["buy_and_hold_log_growth"] for e in ev_list])),
            "median_p_shift_max_drawdown": float(np.median([e["p_shift_max_drawdown"] for e in ev_list])),
            "share_smaller_drawdown_than_constant": float(
                np.mean([e["max_drawdown"] > e["constant_share_max_drawdown"] + 1e-9 for e in ev_list])
            ),
            "share_higher_growth_than_constant": float(
                np.mean([e["log_growth"] >= e["constant_share_log_growth"] - 1e-9 for e in ev_list])
            ),
        }

    return {
        "scored_assets": len({f[0] for f in asset_flags}),
        "total_cases": int(len(y_all)),
        "large_swing_rate_h30": float(y_all.mean()),
        "models": model_summary,
        "breakdowns": sub_breakdowns,
        "protection": prot_summary,
        "per_asset_auc_sample_count": len(per_asset_auc),
        "median_within_asset_auc": {
            m: float(np.median([v[m] for v in per_asset_auc.values()]))
            for m in (locked_primary_arch, "HAR_LINEAR", "DENSE_SUMMARY")
        }
        if per_asset_auc
        else {},
    }


def fit_domain_panel_models(
    panels: dict[str, dict[str, Any]],
    locked_arch: str,
    locked_w: int,
    years: list[int],
    cfg: dict[str, Any],
    stride: int = 10,
) -> dict[tuple[str, int], Any]:
    """Fit causal annual within-domain TDNN and HAR_LINEAR models on pre-year multi-asset history."""
    plist = list(panels.values())
    store = tdnn16.MultiPanelTensorStore(plist)
    offsets = store.offsets
    domain_cfg = dict(cfg, train_steps=450)
    models: dict[tuple[str, int], Any] = {}

    for yr in years:
        cutoff = f"{yr}-01-01"
        global_rows = []
        har_pairs = []
        for p_i, p in enumerate(plist):
            r_loc = tdnn16.eligible_rows(p, window=max(locked_w, 63), cutoff_day=cutoff, require_targets=True)
            if len(r_loc) > 0:
                sub_loc = r_loc[::stride]
                if len(sub_loc) > 0:
                    global_rows.append(offsets[p_i] + sub_loc)
                    har_pairs.append((p_i, sub_loc))
        all_tr = np.concatenate(global_rows)
        all_days_arr = np.concatenate([p["days"] for p in plist])[all_tr]
        day_ord = pd.to_datetime(all_days_arr).to_numpy().astype("datetime64[D]").astype(np.int64)
        uniq_ord = np.unique(day_ord)
        e_m = int(cfg["ensemble_members"])
        emb = int(cfg["embargo_days"])
        u_len = len(uniq_ord)
        blk = max(30, min(int(0.14 * u_len), u_len // (e_m + 1)))
        sp_start = max(40, u_len - e_m * blk - 5)
        sp_step = max(10, (u_len - sp_start - blk) // max(1, e_m - 1)) if e_m > 1 else 0
        domain_splits: list[tuple[np.ndarray, np.ndarray]] = []
        for e_i in range(e_m):
            va = min(u_len - blk, sp_start + e_i * sp_step)
            vb = va + blk
            lo_d, hi_d = int(uniq_ord[va]), int(uniq_ord[vb - 1])
            v_rows = all_tr[(day_ord >= lo_d) & (day_ord <= hi_d)]
            t_rows = all_tr[(day_ord < lo_d - emb) | (day_ord > hi_d + emb)]
            if len(t_rows) < 60:
                t_rows = all_tr[day_ord < lo_d - emb]
            domain_splits.append((t_rows, v_rows))

        mdl, _ = tdnn16.fit_neural_model(
            arch=locked_arch,
            window=locked_w,
            store=store,
            train_rows=all_tr,
            cfg=domain_cfg,
            seed=int(cfg["seed"]) + 7000 + yr,
            splits=domain_splits,
        )
        models[("DOMAIN_LOCKED_TDNN", yr)] = mdl
        models[("DOMAIN_HAR_LINEAR", yr)] = tdnn16.fit_har_linear(plist, har_pairs, cfg)

    return models


def run_transfer(
    data_dir: str | Path | None = None,
    val_path: Path | None = None,
    out_path: Path | None = None,
) -> dict[str, Any]:
    t0 = time.time()
    vfile = val_path or (HERE / "val16.json")
    if not vfile.exists():
        raise FileNotFoundError(f"Validation lock file required before transfer run: {vfile}")
    val_data = json.loads(vfile.read_text(encoding="utf-8"))

    locked_windows = {k: int(v) for k, v in val_data["locked_windows_per_architecture"].items()}
    primary_arch = str(val_data["locked_primary_candidate"]["architecture"])
    primary_w = int(val_data["locked_primary_candidate"]["window"])
    locked_mode = str(val_data["locked_strategy_selection"]["locked_strategy_mode"])

    cfg = dict(tdnn16.DEFAULT_CONFIG)
    cfg["_primary_arch"] = primary_arch

    btc = data16.load_bitcoin(data_dir)
    us_table = data16.load_us_strategy_calendar(data_dir)

    # Fit causal annual Bitcoin models for 2018..2026 (2018-2019 cover early-delisted Round-5 Binance coins)
    fit_years = [2018, 2019, *HOLDOUT_YEARS]
    _, _, meta = tdnn16.run_annual_walkforward_bitcoin(
        btc_panel=btc,
        years=fit_years,
        arch_windows=locked_windows,
        cfg=cfg,
        keep_models=True,
    )
    btc_models = meta["saved_models"]

    # 1. Five major hourly coins (ETH, LTC, XRP, BCH, XLM)
    five_coins = data16.load_five_major_coins(data_dir)
    five_eval = evaluate_panel_universe(
        panels=five_coins,
        btc_models=btc_models,
        btc_panel=btc,
        locked_windows=locked_windows,
        locked_mode=locked_mode,
        us_tbill=us_table["TBILL"],
        cost_risky=float(cfg["costs"]["BTC"]),
        cost_safe=float(cfg["costs"]["TBILL"]),
        years=HOLDOUT_YEARS,
        cfg=cfg,
    )
    per_five: dict[str, Any] = {}
    for c_sym, c_pan in five_coins.items():
        single = evaluate_panel_universe(
            panels={c_sym: c_pan},
            btc_models=btc_models,
            btc_panel=btc,
            locked_windows=locked_windows,
            locked_mode=locked_mode,
            us_tbill=us_table["TBILL"],
            cost_risky=float(cfg["costs"]["BTC"]),
            cost_safe=float(cfg["costs"]["TBILL"]),
            years=HOLDOUT_YEARS,
            cfg=cfg,
        )
        per_five[c_sym] = {
            "cases": single["total_cases"],
            "event_rate_h30": single["large_swing_rate_h30"],
            "locked_tdnn_auc": single["models"][primary_arch]["auc"],
            "har_linear_auc": single["models"]["HAR_LINEAR"]["auc"],
            "dense_summary_auc": single["models"]["DENSE_SUMMARY"]["auc"],
            "locked_tdnn_span_qlike_red_vs_har_pct": single["models"][primary_arch]["span_qlike_red_vs_har_pct"],
        }
    five_eval["per_coin"] = per_five

    # 2. 16 Round-5 hourly Binance coins (2018-2026 so BCCUSDT & VENUSDT 2018 delistings are included!)
    b16_hourly = data16.load_binance_hourly_pool(data_dir)
    b16_eval = evaluate_panel_universe(
        panels=b16_hourly,
        btc_models=btc_models,
        btc_panel=btc,
        locked_windows=locked_windows,
        locked_mode=locked_mode,
        us_tbill=us_table["TBILL"],
        cost_risky=float(cfg["costs"]["BTC"]),
        cost_safe=float(cfg["costs"]["TBILL"]),
        years=fit_years,
        cfg=cfg,
    )

    # 3. 98 Global Markets (zero-retraining BTC transfer + causal within-domain global market refit)
    markets_98 = data16.load_global_98_markets(data_dir)
    mkt_domain_models = fit_domain_panel_models(
        panels=markets_98,
        locked_arch=primary_arch,
        locked_w=primary_w,
        years=HOLDOUT_YEARS,
        cfg=cfg,
        stride=12,
    )
    markets_eval = evaluate_panel_universe(
        panels=markets_98,
        btc_models=btc_models,
        btc_panel=btc,
        locked_windows=locked_windows,
        locked_mode=locked_mode,
        us_tbill=us_table["TBILL"],
        cost_risky=float(cfg["costs"]["MSCI"]),
        cost_safe=float(cfg["costs"]["TBILL"]),
        years=HOLDOUT_YEARS,
        cfg=cfg,
        domain_models=mkt_domain_models,
    )

    # 4. All eligible Binance daily USDT histories including delisted/halted pairs
    binance_all, binance_meta = data16.load_binance_all_coins(data_dir)
    coin_domain_models = fit_domain_panel_models(
        panels=binance_all,
        locked_arch=primary_arch,
        locked_w=primary_w,
        years=HOLDOUT_YEARS,
        cfg=cfg,
        stride=20,
    )
    binance_eval = evaluate_panel_universe(
        panels=binance_all,
        btc_models=btc_models,
        btc_panel=btc,
        locked_windows=locked_windows,
        locked_mode=locked_mode,
        us_tbill=us_table["TBILL"],
        cost_risky=float(cfg["costs"]["BTC"]),
        cost_safe=float(cfg["costs"]["TBILL"]),
        years=HOLDOUT_YEARS,
        cfg=cfg,
        domain_models=coin_domain_models,
    )
    binance_eval["universe_metadata"] = binance_meta

    payload = {
        "stage": "cross_asset_transfer_2020_2026",
        "locked_primary_architecture": primary_arch,
        "locked_primary_window": primary_w,
        "locked_windows_per_architecture": locked_windows,
        "locked_strategy_mode": locked_mode,
        "elapsed_seconds": round(time.time() - t0, 2),
        "five_major_coins": five_eval,
        "binance_16_hourly_with_2018_delistings": b16_eval,
        "global_98_markets": markets_eval,
        "binance_all_coins_including_delisted": binance_eval,
        "primary_tests_q4_transfer": {
            "P5a_binance_coins_zeroshot_vs_har": {
                "locked_tdnn_auc": binance_eval["models"][primary_arch]["auc"],
                "har_linear_auc": binance_eval["models"]["HAR_LINEAR"]["auc"],
                "auc_gain": binance_eval["models"][primary_arch]["gain_vs_har"],
                "p_one_sided": binance_eval["models"][primary_arch]["p_vs_har_one_sided"],
                "domain_refit_tdnn_auc": binance_eval["models"]["DOMAIN_LOCKED_TDNN"]["auc"],
                "domain_refit_har_auc": binance_eval["models"]["DOMAIN_HAR_LINEAR"]["auc"],
            },
            "P5b_global_98_markets_zeroshot_vs_har": {
                "locked_tdnn_auc": markets_eval["models"][primary_arch]["auc"],
                "har_linear_auc": markets_eval["models"]["HAR_LINEAR"]["auc"],
                "auc_gain": markets_eval["models"][primary_arch]["gain_vs_har"],
                "p_one_sided": markets_eval["models"][primary_arch]["p_vs_har_one_sided"],
                "domain_refit_tdnn_auc": markets_eval["models"]["DOMAIN_LOCKED_TDNN"]["auc"],
                "domain_refit_har_auc": markets_eval["models"]["DOMAIN_HAR_LINEAR"]["auc"],
            },
        },
    }

    dest = out_path or (HERE / "transfer16.json")
    dest.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-dir", default=None, help="External dataset root (or POWSEC_DATA_DIR)")
    ap.add_argument("--val", type=Path, default=HERE / "val16.json", help="Validation JSON path")
    ap.add_argument("--out", type=Path, default=HERE / "transfer16.json", help="Output JSON path")
    args = ap.parse_args()
    res = run_transfer(data_dir=args.data_dir, val_path=args.val, out_path=args.out)
    pa = res["locked_primary_architecture"]
    print(f"Transfer complete in {res['elapsed_seconds']:.1f}s (locked {pa} W={res['locked_primary_window']}):")
    for key in ("five_major_coins", "global_98_markets", "binance_all_coins_including_delisted"):
        blk = res[key]
        print(
            f"  {key:38s} assets={blk['scored_assets']:3d} cases={blk['total_cases']:6d} | "
            f"{pa} AUC={blk['models'][pa]['auc']:.4f} vs HAR={blk['models']['HAR_LINEAR']['auc']:.4f} "
            f"(p={blk['models'][pa]['p_vs_har_one_sided']:.4f})"
        )
