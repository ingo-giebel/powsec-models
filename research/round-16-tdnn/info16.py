"""Export learned delay-tap weights, receptive-field lag saliency, and sample window-to-window forecasts (info16-kernels.json)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import time
from typing import Any

import numpy as np
import torch

import data16
import tdnn16

HERE = Path(__file__).resolve().parent
HOLDOUT_YEARS = [2020, 2021, 2022, 2023, 2024, 2025, 2026]
SAMPLE_DATES = (
    ("covid_crash_eve_2020_03_11", "2020-03-11"),
    ("q4_breakout_squeeze_2020_10_20", "2020-10-20"),
    ("may_leverage_peak_2021_05_11", "2021-05-11"),
    ("contagion_cascade_2022_06_09", "2022-06-09"),
    ("etf_compression_breakout_2023_10_15", "2023-10-15"),
    ("october_cycle_high_2025_10_06", "2025-10-06"),
    ("latest_complete_30d_window_2026_11_22", "2026-11-22"),
)


def extract_classic_tdnn_taps(models_by_year: dict[int, tdnn16.TDNNForecaster]) -> dict[str, Any]:
    """Extract Waibel-style Layer-1 and Layer-2 explicit tap delay L2 norms across channels and years."""
    delays_l1 = list(next(iter(models_by_year.values())).tap1.delays)
    delays_l2 = list(next(iter(models_by_year.values())).tap2.delays)
    n_ch = len(data16.CHANNEL_NAMES)

    l1_by_year: dict[str, list[float]] = {}
    l2_by_year: dict[str, list[float]] = {}
    l1_chan_acc = np.zeros((len(delays_l1), n_ch), dtype=np.float64)

    for yr, mdl in sorted(models_by_year.items()):
        # tap1.proj.w: [E, len(delays_l1)*C, H]
        w1 = mdl.tap1.proj.w.detach().numpy().reshape(mdl.e_members, len(delays_l1), n_ch, mdl.h_dim)
        # RMS magnitude per tap delay averaged across members
        tap1_norms = np.sqrt(np.mean(w1 * w1, axis=(0, 2, 3)))
        l1_by_year[str(yr)] = [round(float(x), 5) for x in tap1_norms]
        l1_chan_acc += np.sqrt(np.mean(w1 * w1, axis=(0, 3))) / len(models_by_year)

        w2 = mdl.tap2.proj.w.detach().numpy().reshape(mdl.e_members, len(delays_l2), mdl.h_dim, mdl.h_dim)
        tap2_norms = np.sqrt(np.mean(w2 * w2, axis=(0, 2, 3)))
        l2_by_year[str(yr)] = [round(float(x), 5) for x in tap2_norms]

    mean_l1 = np.mean([l1_by_year[str(y)] for y in sorted(models_by_year)], axis=0)
    mean_l2 = np.mean([l2_by_year[str(y)] for y in sorted(models_by_year)], axis=0)

    return {
        "layer1_delays_days": delays_l1,
        "layer1_mean_rms_weight_by_delay": [round(float(x), 5) for x in mean_l1],
        "layer1_normalized_share_by_delay": [round(float(x / max(mean_l1.sum(), 1e-9)), 4) for x in mean_l1],
        "layer1_by_year": l1_by_year,
        "layer1_delay_by_channel_rms": {
            f"delay_{d}d": {
                ch: round(float(l1_chan_acc[di, ci]), 5)
                for ci, ch in enumerate(data16.CHANNEL_NAMES)
            }
            for di, d in enumerate(delays_l1)
        },
        "layer2_frame_delays": delays_l2,
        "layer2_mean_rms_weight_by_delay": [round(float(x), 5) for x in mean_l2],
        "layer2_by_year": l2_by_year,
    }


def extract_dilated_multiscale_profile(
    models_by_year: dict[int, tdnn16.TDNNForecaster],
    store: tdnn16.MultiPanelTensorStore,
    btc_panel: dict[str, Any],
) -> dict[str, Any]:
    """Extract fast-burst vs slow-compression dilated kernel norms and squeeze-vs-burst gate activations."""
    fast_d = list(tdnn16.DEFAULT_CONFIG["dilated_fast"])
    slow_d = list(tdnn16.DEFAULT_CONFIG["dilated_slow"])
    fast_norms = np.zeros((len(fast_d), 3), dtype=np.float64)
    slow_norms = np.zeros((len(slow_d), 3), dtype=np.float64)

    squeeze_gates = []
    burst_gates = []

    for yr, mdl in sorted(models_by_year.items()):
        for bi, blk in enumerate(mdl.fast_blocks):
            w = blk.tap.proj.w.detach().numpy().reshape(mdl.e_members, 3, mdl.h_dim, mdl.h_dim)  # taps [0, d, 2d]
            fast_norms[bi] += np.sqrt(np.mean(w * w, axis=(0, 2, 3))) / len(models_by_year)
        for bi, blk in enumerate(mdl.slow_blocks):
            w = blk.tap.proj.w.detach().numpy().reshape(mdl.e_members, 3, mdl.h_dim, mdl.h_dim)
            slow_norms[bi] += np.sqrt(np.mean(w * w, axis=(0, 2, 3))) / len(models_by_year)

        rows_yr = tdnn16.eligible_rows(
            btc_panel, window=mdl.window, start_day=f"{yr}-01-01", end_day=f"{yr}-12-31", require_targets=False
        )
        if len(rows_yr) == 0:
            continue
        comp_vals = btc_panel["seq"][rows_yr, 5]  # vol_compression = ln(sigma_7 / sigma_30)
        sq_rows = rows_yr[comp_vals < -0.25]
        bu_rows = rows_yr[comp_vals > 0.25]
        with torch.no_grad():
            if len(sq_rows) > 0:
                b_sq = store.batch(np.broadcast_to(sq_rows[None, :], (mdl.e_members, len(sq_rows))), mdl.window)
                mdl(b_sq["seq"], b_sq["summary"], b_sq["anchor_span"], b_sq["anchor_rvar"])
                squeeze_gates.append(float(mdl.last_gate_mean.mean().item()))
            if len(bu_rows) > 0:
                b_bu = store.batch(np.broadcast_to(bu_rows[None, :], (mdl.e_members, len(bu_rows))), mdl.window)
                mdl(b_bu["seq"], b_bu["summary"], b_bu["anchor_span"], b_bu["anchor_rvar"])
                burst_gates.append(float(mdl.last_gate_mean.mean().item()))

    return {
        "short_burst_branch_dilations": {
            f"d_{d}": {
                "lags_days": [0, d, 2 * d],
                "kernel_rms": [round(float(x), 5) for x in fast_norms[i]],
            }
            for i, d in enumerate(fast_d)
        },
        "slow_compression_branch_dilations": {
            f"d_{d}": {
                "lags_days": [0, d, 2 * d],
                "kernel_rms": [round(float(x), 5) for x in slow_norms[i]],
            }
            for i, d in enumerate(slow_d)
        },
        "fast_vs_slow_energy_ratio": round(float(np.mean(fast_norms) / max(float(np.mean(slow_norms)), 1e-9)), 4),
        "mean_fast_branch_gate_in_vol_squeeze": round(float(np.mean(squeeze_gates)), 4) if squeeze_gates else 0.5,
        "mean_fast_branch_gate_in_vol_burst": round(float(np.mean(burst_gates)), 4) if burst_gates else 0.5,
    }


def extract_patch_delay_gates(
    models_by_year: dict[int, tdnn16.TDNNForecaster],
    store: tdnn16.MultiPanelTensorStore,
    btc_panel: dict[str, Any],
) -> dict[str, Any]:
    """Extract learned inter-patch delay gating weights across patch lags."""
    sample_mdl = next(iter(models_by_year.values()))
    n_p = len(sample_mdl.patch_starts)
    stride = sample_mdl.patch_stride
    lag_days = [i * stride for i in range(n_p)]

    alpha_calm = np.zeros(n_p, dtype=np.float64)
    alpha_turb = np.zeros(n_p, dtype=np.float64)
    bias_acc = np.zeros(n_p, dtype=np.float64)
    n_c, n_t = 0, 0

    for yr, mdl in sorted(models_by_year.items()):
        bias_acc += mdl.delay_bias.detach().numpy().mean(axis=(0, 1)) / len(models_by_year)
        rows_yr = tdnn16.eligible_rows(
            btc_panel, window=mdl.window, start_day=f"{yr}-01-01", end_day=f"{yr}-12-31", require_targets=False
        )
        if len(rows_yr) == 0:
            continue
        comp = btc_panel["seq"][rows_yr, 5]
        c_rows = rows_yr[comp <= 0.0]
        t_rows = rows_yr[comp > 0.0]
        with torch.no_grad():
            if len(c_rows) > 0:
                bc = store.batch(np.broadcast_to(c_rows[None, :], (mdl.e_members, len(c_rows))), mdl.window)
                mdl(bc["seq"], bc["summary"], bc["anchor_span"], bc["anchor_rvar"])
                alpha_calm += mdl.last_patch_alpha.numpy()
                n_c += 1
            if len(t_rows) > 0:
                bt = store.batch(np.broadcast_to(t_rows[None, :], (mdl.e_members, len(t_rows))), mdl.window)
                mdl(bt["seq"], bt["summary"], bt["anchor_span"], bt["anchor_rvar"])
                alpha_turb += mdl.last_patch_alpha.numpy()
                n_t += 1

    if n_c > 0:
        alpha_calm /= n_c
    if n_t > 0:
        alpha_turb /= n_t

    return {
        "patch_len_days": sample_mdl.eff_plen,
        "patch_stride_days": stride,
        "num_patches": n_p,
        "patch_lag_offset_days": lag_days,
        "learned_delay_bias": [round(float(x), 5) for x in bias_acc],
        "gate_weights_compressed_regime": [round(float(x), 4) for x in alpha_calm],
        "gate_weights_turbulent_regime": [round(float(x), 4) for x in alpha_turb],
    }


def extract_plastic_rewiring_taps(models_by_year: dict[int, tdnn16.TDNNForecaster]) -> dict[str, Any]:
    """Extract lag-by-lag and channel-by-channel connection survival and regrowth in PLASTIC_REWIRING_TDNN."""
    sample_mdl = next(iter(models_by_year.values()))
    w_len = sample_mdl.window
    n_ch = len(data16.CHANNEL_NAMES)
    p_u = sample_mdl.p_units

    init_lag = np.zeros(w_len, dtype=np.float64)
    final_lag = np.zeros(w_len, dtype=np.float64)
    weight_lag = np.zeros(w_len, dtype=np.float64)
    final_chan = np.zeros(n_ch, dtype=np.float64)
    lag_chan_net = np.zeros((w_len, n_ch), dtype=np.float64)
    rewired_list = []
    replaced_list = []

    for yr, mdl in sorted(models_by_year.items()):
        # Input index 0 in seq window is oldest (lag W-1), index W-1 is current day t (lag 0)
        m0 = mdl.initial_tap_mask.numpy().reshape(mdl.e_members, w_len, n_ch, p_u)[:, ::-1, :, :]
        m1 = mdl.tap_mask.numpy().reshape(mdl.e_members, w_len, n_ch, p_u)[:, ::-1, :, :]
        wt = np.abs(mdl.tap_lin.w.detach().numpy().reshape(mdl.e_members, w_len, n_ch, p_u)[:, ::-1, :, :]) * m1

        init_lag += m0.mean(axis=(0, 2, 3)) / len(models_by_year)
        final_lag += m1.mean(axis=(0, 2, 3)) / len(models_by_year)
        weight_lag += wt.mean(axis=(0, 2, 3)) / len(models_by_year)
        final_chan += m1.mean(axis=(0, 1, 3)) / len(models_by_year)
        lag_chan_net += (m1 - m0).mean(axis=(0, 3)) / len(models_by_year)
        rewired_list.append(mdl.rewired_count / mdl.e_members)
        replaced_list.append(mdl.replaced_units / mdl.e_members)

    flat_deltas = [
        (round(float(lag_chan_net[tau, ci]), 4), int(tau), data16.CHANNEL_NAMES[ci])
        for tau in range(w_len)
        for ci in range(n_ch)
    ]
    flat_deltas.sort(reverse=True)
    top_grown = [{"lag_days": t, "channel": c, "density_change": d} for d, t, c in flat_deltas[:10]]
    top_pruned = [{"lag_days": t, "channel": c, "density_change": d} for d, t, c in flat_deltas[-10:][::-1]]

    return {
        "window_days": w_len,
        "lags_0_to_W_minus_1": list(range(w_len)),
        "initial_density_by_lag": [round(float(x), 4) for x in init_lag],
        "final_rewired_density_by_lag": [round(float(x), 4) for x in final_lag],
        "net_density_change_by_lag": [round(float(b - a), 4) for a, b in zip(init_lag, final_lag)],
        "mean_active_weight_by_lag": [round(float(x), 5) for x in weight_lag],
        "final_density_by_channel": {
            ch: round(float(final_chan[ci]), 4) for ci, ch in enumerate(data16.CHANNEL_NAMES)
        },
        "mean_rewired_connections_per_member": round(float(np.mean(rewired_list)), 1),
        "mean_replaced_units_per_member": round(float(np.mean(replaced_list)), 2),
        "top_grown_lag_channel_taps": top_grown,
        "top_pruned_lag_channel_taps": top_pruned,
    }


def compute_receptive_field_saliency(
    all_saved_models: dict[tuple[str, int], Any],
    locked_windows: dict[str, int],
    store: tdnn16.MultiPanelTensorStore,
    btc_panel: dict[str, Any],
) -> dict[str, Any]:
    """Compute exact input-gradient lag saliency E[|d y / d X_{t - tau}|] across 2020-2026 holdout."""
    out: dict[str, Any] = {}
    for arch in tdnn16.TDNN_ARCHS:
        w_len = locked_windows[arch]
        mag_sal = np.zeros((w_len, len(data16.CHANNEL_NAMES)), dtype=np.float64)
        dir_sal = np.zeros((w_len, len(data16.CHANNEL_NAMES)), dtype=np.float64)
        total_rows = 0

        for yr in HOLDOUT_YEARS:
            mdl: tdnn16.TDNNForecaster = all_saved_models[(arch, yr)]
            mdl.eval()
            rows_yr = tdnn16.eligible_rows(
                btc_panel, window=w_len, start_day=f"{yr}-01-01", end_day=f"{yr}-12-31", require_targets=False
            )[::3]  # every 3rd day (~840 days) for crisp, low-variance gradient saliency
            if len(rows_yr) == 0:
                continue
            b = store.batch(np.broadcast_to(rows_yr[None, :], (mdl.e_members, len(rows_yr))), w_len)

            # 1. Unsigned swing magnitude saliency (H=30 log_span + log_rvar + large_swing logit)
            seq_in = b["seq"].clone().detach().requires_grad_(True)
            res = mdl(seq_in, b["summary"], b["anchor_span"], b["anchor_rvar"])
            mag_obj = (res["bin_logits"][:, :, 2, 0] + res["log_span"][:, :, 2] + res["log_rvar"][:, :, 2]).sum()
            mag_obj.backward()
            # Flip window axis so index 0 = lag 0 (day t), index W-1 = lag W-1 (day t-W+1)
            g_mag = seq_in.grad.detach().abs().mean(dim=0).sum(dim=0).numpy()[::-1]
            mag_sal += g_mag

            # 2. Directional asymmetry saliency (H=30 Up breakout logit minus Down drop logit)
            seq_in2 = b["seq"].clone().detach().requires_grad_(True)
            res2 = mdl(seq_in2, b["summary"], b["anchor_span"], b["anchor_rvar"])
            dir_obj = (res2["dir3_logits"][:, :, 2, 1] - res2["dir3_logits"][:, :, 2, 2]).sum()
            dir_obj.backward()
            g_dir = seq_in2.grad.detach().abs().mean(dim=0).sum(dim=0).numpy()[::-1]
            dir_sal += g_dir
            total_rows += len(rows_yr)

        mag_sal /= max(1, total_rows)
        dir_sal /= max(1, total_rows)
        mag_by_lag = mag_sal.sum(axis=1)
        dir_by_lag = dir_sal.sum(axis=1)
        mag_norm = mag_by_lag / max(float(mag_by_lag.sum()), 1e-12)
        dir_norm = dir_by_lag / max(float(dir_by_lag.sum()), 1e-12)

        lags = np.arange(w_len, dtype=np.float64)
        out[arch] = {
            "window_days": w_len,
            "mean_effective_lag_days_magnitude": round(float(np.sum(lags * mag_norm)), 2),
            "mean_effective_lag_days_direction": round(float(np.sum(lags * dir_norm)), 2),
            "lag_0_to_7_share_magnitude": round(float(mag_norm[: min(8, w_len)].sum()), 4),
            "lag_8_plus_share_magnitude": round(float(mag_norm[min(8, w_len) :].sum()), 4),
            "unsigned_magnitude_saliency_by_lag": [round(float(x), 5) for x in mag_norm],
            "directional_asymmetry_saliency_by_lag": [round(float(x), 5) for x in dir_norm],
            "channel_saliency_share_magnitude": {
                ch: round(float(mag_sal[:, ci].sum() / max(float(mag_sal.sum()), 1e-12)), 4)
                for ci, ch in enumerate(data16.CHANNEL_NAMES)
            },
            "channel_saliency_share_direction": {
                ch: round(float(dir_sal[:, ci].sum() / max(float(dir_sal.sum()), 1e-12)), 4)
                for ci, ch in enumerate(data16.CHANNEL_NAMES)
            },
        }
    return out


def build_sample_window_forecasts(
    all_saved_models: dict[tuple[str, int], Any],
    locked_windows: dict[str, int],
    store: tdnn16.MultiPanelTensorStore,
    btc_panel: dict[str, Any],
) -> list[dict[str, Any]]:
    """Export past-window inputs and predicted vs realized future-window profiles on landmark dates."""
    days = btc_panel["days"]
    day_to_idx = {str(d): i for i, d in enumerate(days)}
    samples: list[dict[str, Any]] = []

    for label, d_str in SAMPLE_DATES:
        if d_str not in day_to_idx:
            continue
        r = day_to_idx[d_str]
        yr = int(d_str[:4])
        rows_1 = np.array([r], dtype=np.int64)

        w_vis = locked_windows["SEQ2SEQ_WINDOW_TDNN"]
        past_slice = slice(max(0, r - w_vis + 1), r + 1)
        p0 = float(btc_panel["log_price"][r])
        fut_end = min(len(days), r + 31)

        seq_mdl = all_saved_models[("SEQ2SEQ_WINDOW_TDNN", yr)]
        seq_pred = tdnn16.predict_neural_model(seq_mdl, store, rows_1)

        arch_comp: dict[str, Any] = {}
        for arch in tdnn16.TDNN_ARCHS:
            pr = tdnn16.predict_neural_model(all_saved_models[(arch, yr)], store, rows_1)
            arch_comp[arch] = {
                "p_large_swing_H30": round(float(pr["p_bin"][0, 2, 0]), 4),
                "p_dir3_H30": {
                    "bounded": round(float(pr["p_dir3"][0, 2, 0]), 4),
                    "up_breakout": round(float(pr["p_dir3"][0, 2, 1]), 4),
                    "down_drop": round(float(pr["p_dir3"][0, 2, 2]), 4),
                },
                "pred_span_H30": round(float(pr["span"][0, 2]), 4),
                "pred_rvol_H30": round(float(np.sqrt(30.0 * pr["rvar"][0, 2])), 4),
            }
        har_pr = tdnn16.predict_har_linear(all_saved_models[("HAR_LINEAR", yr)], btc_panel, rows_1)
        arch_comp["HAR_LINEAR"] = {
            "p_large_swing_H30": round(float(har_pr["p_bin"][0, 2, 0]), 4),
            "p_dir3_H30": {
                "bounded": round(float(har_pr["p_dir3"][0, 2, 0]), 4),
                "up_breakout": round(float(har_pr["p_dir3"][0, 2, 1]), 4),
                "down_drop": round(float(har_pr["p_dir3"][0, 2, 2]), 4),
            },
            "pred_span_H30": round(float(har_pr["span"][0, 2]), 4),
            "pred_rvol_H30": round(float(np.sqrt(30.0 * har_pr["rvar"][0, 2])), 4),
        }

        sw_names = ("days_1_to_7", "days_8_to_14", "days_15_to_30")
        sw_lens = (7.0, 7.0, 16.0)
        sub_profile = {}
        for mi, (swn, swl) in enumerate(zip(sw_names, sw_lens)):
            sub_profile[swn] = {
                "predicted_span": round(float(seq_pred["sub_span"][0, mi]), 4),
                "realized_span": round(float(btc_panel["y_sub_span"][r, mi]), 4)
                if np.isfinite(btc_panel["y_sub_span"][r, mi])
                else None,
                "predicted_rvol": round(float(np.sqrt(swl * seq_pred["sub_rvar"][0, mi])), 4),
                "realized_rvol": round(float(np.sqrt(swl * btc_panel["y_sub_rvar"][r, mi])), 4)
                if np.isfinite(btc_panel["y_sub_rvar"][r, mi])
                else None,
                "p_up_excursion": round(float(seq_pred["sub_up"][0, mi]), 4),
                "p_down_excursion": round(float(seq_pred["sub_dn"][0, mi]), 4),
                "realized_up_excursion": int(btc_panel["y_sub_up"][r, mi])
                if np.isfinite(btc_panel["y_sub_up"][r, mi])
                else None,
                "realized_down_excursion": int(btc_panel["y_sub_dn"][r, mi])
                if np.isfinite(btc_panel["y_sub_dn"][r, mi])
                else None,
            }

        samples.append(
            {
                "event_id": label,
                "origin_day": d_str,
                "trailing_30d_sigma": round(float(btc_panel["sigma_1"][r] * np.sqrt(30.0)), 4),
                "vol_compression_ratio_log": round(float(btc_panel["seq"][r, 5]), 4),
                "past_window_rel_log_price": [
                    round(float(x - p0), 4) for x in btc_panel["log_price"][past_slice]
                ],
                "future_30d_rel_log_price": [
                    round(float(x - p0), 4) for x in btc_panel["log_price"][r + 1 : fut_end]
                ],
                "realized_H30": {
                    "large_swing_1p5sigma": int(btc_panel["y_bin"][r, 2, 0])
                    if np.isfinite(btc_panel["y_bin"][r, 2, 0])
                    else None,
                    "dir3_class": int(btc_panel["y_dir3"][r, 2]),
                    "peak_to_trough_log_span": round(float(btc_panel["y_span"][r, 2]), 4)
                    if np.isfinite(btc_panel["y_span"][r, 2])
                    else None,
                    "realized_vol_5m": round(float(np.sqrt(30.0 * btc_panel["y_rvar"][r, 2])), 4)
                    if np.isfinite(btc_panel["y_rvar"][r, 2])
                    else None,
                },
                "seq2seq_window_to_window_profile": sub_profile,
                "model_comparison_H30": arch_comp,
            }
        )
    return samples


def run_info_export(
    data_dir: str | Path | None = None,
    val_path: Path | None = None,
    out_path: Path | None = None,
) -> dict[str, Any]:
    t0 = time.time()
    vfile = val_path or (HERE / "val16.json")
    if not vfile.exists():
        raise FileNotFoundError(f"Validation lock file required: {vfile}")
    val_data = json.loads(vfile.read_text(encoding="utf-8"))
    locked_windows = {k: int(v) for k, v in val_data["locked_windows_per_architecture"].items()}

    cfg = dict(tdnn16.DEFAULT_CONFIG)
    btc = data16.load_bitcoin(data_dir)
    store = tdnn16.MultiPanelTensorStore([btc])

    _, _, meta = tdnn16.run_annual_walkforward_bitcoin(
        btc_panel=btc,
        years=HOLDOUT_YEARS,
        arch_windows=locked_windows,
        cfg=cfg,
        keep_models=True,
    )
    saved = meta["saved_models"]

    by_arch = {
        arch: {yr: saved[(arch, yr)] for yr in HOLDOUT_YEARS}
        for arch in tdnn16.TDNN_ARCHS
    }

    payload = {
        "stage": "infographic_kernels_saliency_and_trajectories",
        "elapsed_seconds": round(time.time() - t0, 2),
        "channel_names": list(data16.CHANNEL_NAMES),
        "locked_windows_per_architecture": locked_windows,
        "locked_primary_candidate": val_data["locked_primary_candidate"],
        "classic_tdnn_delay_taps": extract_classic_tdnn_taps(by_arch["CLASSIC_TDNN"]),
        "dilated_multiscale_branch_profile": extract_dilated_multiscale_profile(
            by_arch["DILATED_MULTISCALE_TDNN"], store, btc
        ),
        "patch_delay_gating_profile": extract_patch_delay_gates(
            by_arch["PATCH_DELAY_NET"], store, btc
        ),
        "plastic_rewiring_tap_evolution": extract_plastic_rewiring_taps(
            by_arch["PLASTIC_REWIRING_TDNN"]
        ),
        "receptive_field_saliency_by_lag": compute_receptive_field_saliency(
            saved, locked_windows, store, btc
        ),
        "sample_window_to_window_forecasts": build_sample_window_forecasts(
            saved, locked_windows, store, btc
        ),
    }

    dest = out_path or (HERE / "info16-kernels.json")
    dest.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-dir", default=None, help="External dataset root (or POWSEC_DATA_DIR)")
    ap.add_argument("--val", type=Path, default=HERE / "val16.json", help="Validation JSON path")
    ap.add_argument("--out", type=Path, default=HERE / "info16-kernels.json", help="Output JSON path")
    args = ap.parse_args()
    res = run_info_export(data_dir=args.data_dir, val_path=args.val, out_path=args.out)
    print(
        f"Exported info16-kernels.json in {res['elapsed_seconds']:.1f}s: "
        f"{len(res['sample_window_to_window_forecasts'])} sample trajectories, "
        f"saliency mean lags = "
        + str({a: v["mean_effective_lag_days_magnitude"] for a, v in res["receptive_field_saliency_by_lag"].items()})
    )
