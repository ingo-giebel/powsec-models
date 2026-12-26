#!/usr/bin/env python3
"""Round 17 Part 1: Nine existing benchmarks and four principled Buy/Sell/Hold decision improvements.

Every rule maps strictly causal information available at close of day t to target simplex
weights W[t] in Delta^2 over (BTC, MSCI, TBILL) (or scalar asset weight w[t] in [0, 1] for
two-asset cross-market transfer against US T-bills), executed at close t + lag (lag = 1..6).
"""
from __future__ import annotations

import argparse
import json
from typing import Any

import numpy as np
import pandas as pd

from data17 import (
    COST,
    load_btc_bundle,
    pos_to_weights,
    resolve_data_root,
    wealth_weights,
)

# ---------------------------------------------------------------------------
# Exact Round 5-10 Discrete Decision Engine (Benchmark Parity)
# ---------------------------------------------------------------------------

def forecast_positions(
    F: np.ndarray,
    start: int,
    end: int,
    thr: float = 0.5,
    mode: str = "relative",
    every: int = 1,
    lag: int = 1,
    initial: int = 1,
) -> np.ndarray:
    """Exact Round 5-10 discrete switching rule on 30-day (BTC, MSCI) forecasts."""
    risky = int(initial)
    want = np.empty(end - start, dtype=np.int64)
    cash = False
    for k, t in enumerate(range(start - lag, end - lag)):
        if k % every == 0:
            b, m = float(F[t, 0]), float(F[t, 1])
            need = thr * abs(m) if mode == "relative" else thr
            d = b - m
            if d >= need and d > 0.0:
                risky = 0
            elif -d >= need and d < 0.0:
                risky = 1
            cash = (b < 0.0) and (m < 0.0)
        want[k] = 2 if cash else risky
    return want


def joint_or_alarm_pos(
    F_lead: np.ndarray,
    F_stress: np.ndarray,
    start: int,
    end: int,
    lag: int = 1,
    thr: float = 0.5,
) -> np.ndarray:
    """Exact Round 10 Either-alarm rule: hold BTC only if neither Leading nor Stress warns."""
    a = forecast_positions(F_lead, start, end, thr=thr, lag=lag)
    b = forecast_positions(F_stress, start, end, thr=thr, lag=lag)
    return np.where(a != 0, a, b)


# ---------------------------------------------------------------------------
# Existing Classical & Model Benchmarks (9 total)
# ---------------------------------------------------------------------------

def bench_always_btc(bundle: dict[str, Any], start: int, end: int, lag: int = 1) -> np.ndarray:
    return pos_to_weights(np.zeros(end - start, dtype=np.int64))


def bench_const_rebal_50_50(bundle: dict[str, Any], start: int, end: int, lag: int = 1) -> np.ndarray:
    """50% BTC / 50% MSCI World rebalanced monthly on exact month boundaries."""
    cal = bundle["cal"]
    m = end - start
    # Use tiny monthly pulse marker? Better: represent exact monthly rebalance schedule via target
    # weights held constant within month; wealth_weights checks |W[t] - W[t-1]|_1 > 1e-9.
    # For exact monthly rebalancing, evaluate via dedicated helper or exact alternating epsilon.
    # To avoid any approximation, we perturb by 0 and handle monthly rebal in wealth_monthly_50_50,
    # OR represent exact 50/50 target weights (rebalanced monthly at month start via 1e-7 toggle).
    # Wait: let's check magnitude of 1e-7 toggle: 1e-7 * $100k = $0.01, exact drift reset!
    mon = cal[start:end].month.values
    W = np.zeros((m, 3), dtype=np.float64)
    flip = 0.0
    for k in range(m):
        if k > 0 and mon[k] != mon[k - 1]:
            flip = 2e-7 if flip == 0.0 else 0.0
        W[k, 0] = 0.5 + flip
        W[k, 1] = 0.5 - flip
    return W


def bench_ma_200(bundle: dict[str, Any], start: int, end: int, lag: int = 1) -> np.ndarray:
    """Exact Round 6/8/9 3-asset 200-day moving average rule (BTC -> MSCI -> TBILL)."""
    p = bundle["p"]
    btc_up = (p["BTC"] > p["BTC"].rolling(200).mean()).values
    msci_up = (p["MSCI"] > p["MSCI"].rolling(200).mean()).values
    idx = np.arange(start - lag, end - lag)
    pos = np.where(btc_up[idx], 0, np.where(msci_up[idx], 1, 2))
    return pos_to_weights(pos)


def stop_loss_signal_1d(log_price: np.ndarray, sg: np.ndarray, k_mult: float = 1.5, reenter_win: int = 21) -> np.ndarray:
    """Exact Round 11 Stop-Loss 1.5x Swing binary signal (1.0 in asset, 0.0 out)."""
    n = len(log_price)
    q = np.ones(n, dtype=np.float64)
    on = True
    top = float(log_price[0])
    for t in range(n):
        lp_t = float(log_price[t])
        if not np.isfinite(lp_t):
            q[t] = float(on)
            continue
        if on:
            if lp_t > top:
                top = lp_t
            if np.isfinite(sg[t]) and lp_t <= top - k_mult * float(sg[t]):
                on = False
        else:
            lo_idx = max(0, t - reenter_win)
            if lp_t >= float(np.nanmax(log_price[lo_idx : t + 1])):
                on = True
                top = lp_t
        q[t] = float(on)
    return q


def bench_stop_loss_15x(bundle: dict[str, Any], start: int, end: int, lag: int = 1) -> np.ndarray:
    """Stop-Loss 1.5x Swing on BTC, rotating into MSCI when MSCI > MA200 else TBILL."""
    p = bundle["p"]
    lb = np.log(p["BTC"].values.astype(np.float64))
    sg_b = bundle["sg_b"]
    btc_on = stop_loss_signal_1d(lb, sg_b, k_mult=1.5, reenter_win=21) > 0.5
    msci_up = (p["MSCI"] > p["MSCI"].rolling(200, min_periods=100).mean()).values
    idx = np.arange(start - lag, end - lag)
    pos = np.where(btc_on[idx], 0, np.where(msci_up[idx], 1, 2))
    return pos_to_weights(pos)


def vol_target_signal_1d(sg: np.ndarray, lookback: int = 504, band: float = 0.10) -> np.ndarray:
    """Causal rolling-median volatility targeting share w in [0, 1] with deadband."""
    s = pd.Series(sg)
    target = s.rolling(lookback, min_periods=126).median().values
    raw = np.where(np.isfinite(sg) & np.isfinite(target) & (sg > 1e-8), np.clip(target / sg, 0.0, 1.0), 1.0)
    out = np.empty(len(sg), dtype=np.float64)
    cur = 1.0
    for t, x in enumerate(raw):
        if t == 0:
            cur = float(x)
        elif abs(float(x) - cur) >= band - 1e-9:
            cur = float(x)
        out[t] = cur
    return out


def bench_adaptive_vol_target(bundle: dict[str, Any], start: int, end: int, lag: int = 1) -> np.ndarray:
    """Adaptive Volatility Targeting across (BTC, MSCI, TBILL)."""
    p = bundle["p"]
    w_btc_all = vol_target_signal_1d(bundle["sg_b"], lookback=504, band=0.10)
    msci_up = (p["MSCI"] > p["MSCI"].rolling(200, min_periods=100).mean()).values
    idx = np.arange(start - lag, end - lag)
    W = np.zeros((end - start, 3), dtype=np.float64)
    w_b = w_btc_all[idx]
    W[:, 0] = w_b
    W[:, 1] = np.where(msci_up[idx], 1.0 - w_b, 0.0)
    W[:, 2] = np.where(msci_up[idx], 0.0, 1.0 - w_b)
    return W


def bench_learned_rhythm(bundle: dict[str, Any], start: int, end: int, lag: int = 1) -> np.ndarray:
    return pos_to_weights(forecast_positions(bundle["rhythm_fc"], start, end, thr=0.5, lag=lag))


def bench_market_stress(bundle: dict[str, Any], start: int, end: int, lag: int = 1, use_causal: bool = False) -> np.ndarray:
    fs = bundle["causal_stress_fc"] if (use_causal or bundle["cut"]) else bundle["stress_fc"]
    return pos_to_weights(forecast_positions(fs, start, end, thr=0.5, lag=lag))


def bench_leading_rhythm_bubble(
    bundle: dict[str, Any],
    start: int,
    end: int,
    lag: int = 1,
    seed: int | str = "all",
    year_causal: bool = False,
) -> np.ndarray:
    fl = (bundle["lead_fc_causal"] if (year_causal or bundle["cut"]) else bundle["lead_fc"])[seed]
    return pos_to_weights(forecast_positions(fl, start, end, thr=0.5, lag=lag))


def bench_joint_or_alarm(
    bundle: dict[str, Any],
    start: int,
    end: int,
    lag: int = 1,
    seed: int | str = "all",
    year_causal: bool = False,
) -> np.ndarray:
    fl = (bundle["lead_fc_causal"] if (year_causal or bundle["cut"]) else bundle["lead_fc"])[seed]
    fs = bundle["causal_stress_fc"] if (year_causal or bundle["cut"]) else bundle["stress_fc"]
    return pos_to_weights(joint_or_alarm_pos(fl, fs, start, end, lag=lag, thr=0.5))


# ---------------------------------------------------------------------------
# Part 1 — Four Principled Decision-Layer / Rule Improvements
# ---------------------------------------------------------------------------

def rule_hysteresis_deadband_joint(
    bundle: dict[str, Any],
    start: int,
    end: int,
    lag: int = 1,
    seed: int | str = "all",
    year_causal: bool = False,
    exit_threshold: float = 0.50,
    enter_threshold: float = 0.75,
    confirm_out: int = 2,
    min_hold: int = 10,
    crash_override_z: float = 1.5,
) -> np.ndarray:
    """Rule 1: HYSTERESIS_DEADBAND_JOINT.

    Asymmetric exit/re-entry thresholds + stress confirmation streak + minimum holding period
    on the exact same causal (Leading, Stress) forecasts as Joint OR-Alarm, preserving fast
    crash overrides while cutting boundary chatter and 0..5d lag fragility.
    """
    fl = (bundle["lead_fc_causal"] if (year_causal or bundle["cut"]) else bundle["lead_fc"])[seed]
    fs = bundle["causal_stress_fc"] if (year_causal or bundle["cut"]) else bundle["stress_fc"]
    sg_b = bundle["sg_b"]

    m = end - start
    want = np.empty(m, dtype=np.int64)
    cur = 1  # Same initial state as Round 5-10 engine (MSCI)
    held_days = min_hold
    stress_warn_streak = 0

    for k, t in enumerate(range(start - lag, end - lag)):
        bl, ml = float(fl[t, 0]), float(fl[t, 1])
        bs, ms = float(fs[t, 0]), float(fs[t, 1])
        s_t = float(sg_b[t]) if np.isfinite(sg_b[t]) and sg_b[t] > 1e-6 else 0.15

        # Leading & Stress raw warning flags
        lead_exit = ((ml - bl) >= exit_threshold * abs(ml) and bl < ml) or (bl < 0.0 and ml < 0.0)
        stress_exit_raw = ((ms - bs) >= exit_threshold * abs(ms) and bs < ms) or (bs < 0.0 and ms < 0.0)
        stress_warn_streak = (stress_warn_streak + 1) if stress_exit_raw else 0
        stress_exit = stress_warn_streak >= confirm_out

        # Severe crash override bypasses min_hold
        severe_crash = (bl < -crash_override_z * s_t) or (bs < -crash_override_z * s_t)

        # Re-entry requires BOTH Leading and Stress to clear stricter enter_threshold margin
        lead_enter = ((bl - ml) >= enter_threshold * abs(ml)) and (bl > ml) and not (bl < 0.0 and ml < 0.0)
        stress_enter = ((bs - ms) >= enter_threshold * abs(ms)) and (bs > ms) and not (bs < 0.0 and ms < 0.0)

        # Defensive destination when out of BTC: T-bills if either forecasts MSCI < 0 & BTC < 0
        defensive_asset = 2 if ((bl < 0.0 and ml < 0.0) or (bs < 0.0 and ms < 0.0)) else 1

        if k == 0:
            if lead_enter and stress_enter:
                cur = 0
            else:
                cur = defensive_asset
            held_days = 1
        else:
            if cur == 0:
                if severe_crash or ((lead_exit or stress_exit) and held_days >= min_hold):
                    cur = defensive_asset
                    held_days = 1
                else:
                    held_days += 1
            else:
                if lead_enter and stress_enter and held_days >= min_hold:
                    cur = 0
                    held_days = 1
                elif cur != defensive_asset and held_days >= min_hold:
                    cur = defensive_asset
                    held_days = 1
                else:
                    held_days += 1
        want[k] = cur
    return pos_to_weights(want)


def rule_fractional_kelly_conviction(
    bundle: dict[str, Any],
    start: int,
    end: int,
    lag: int = 1,
    seed: int | str = "all",
    year_causal: bool = False,
    k_frac: float = 0.50,
    gamma: float = 0.50,
    band: float = 0.15,
    rhythm_free: bool = False,
) -> np.ndarray:
    """Rule 2: FRACTIONAL_KELLY_CONVICTION (and rhythm-free FRACTIONAL_KELLY_RF).

    Continuous simplex allocation across (BTC, MSCI, TBILL) capped at 1.0x leverage, scaling
    ambiguity-averse expected excess return inversely by storm-adjusted trailing variance
    with an L1 rebalancing deadband.
    """
    p = bundle["p"]
    fs = bundle["causal_stress_fc"] if (year_causal or bundle["cut"]) else bundle["stress_fc"]
    sg_b = bundle["sg_b"]
    sg_m = bundle["sg_m"]
    storm = bundle["storm_ratio"]
    tbill_21 = np.r_[np.zeros(21), p["TBILL"].values[21:] / p["TBILL"].values[:-21] - 1.0]

    if not rhythm_free:
        fl = (bundle["lead_fc_causal"] if (year_causal or bundle["cut"]) else bundle["lead_fc"])[seed]
        mu_btc_all = np.minimum(fl[:, 0], fs[:, 0])
        mu_msci_all = np.minimum(fl[:, 1], fs[:, 1])
    else:
        # Rhythm-free: combine causal trend edge + macro stress forecast (no rhythm/halving!)
        xp = bundle["X_price"]
        trend_z = np.nan_to_num(0.3 * xp[:, 1] + 0.4 * xp[:, 2] + 0.3 * xp[:, 12], nan=0.0)
        trend_fc = np.expm1(np.clip(0.25 * sg_b * trend_z, -0.5, 0.5))
        mu_btc_all = np.minimum(trend_fc, fs[:, 0])
        mu_msci_all = fs[:, 1]

    m = end - start
    W = np.zeros((m, 3), dtype=np.float64)
    cur = np.array([0.0, 1.0, 0.0], dtype=np.float64)

    for k, t in enumerate(range(start - lag, end - lag)):
        rf = float(tbill_21[t])
        s_b = float(sg_b[t]) if np.isfinite(sg_b[t]) and sg_b[t] > 1e-4 else 0.15
        s_m = float(sg_m[t]) if np.isfinite(sg_m[t]) and sg_m[t] > 1e-4 else 0.04
        st_mult = 1.0 + gamma * max(0.0, float(storm[t]) - 1.0)

        ex_b = float(mu_btc_all[t]) - rf
        ex_m = float(mu_msci_all[t]) - rf
        # Convert 30-calendar-day (~21 trading-day) excess return & 21d variance to Kelly fraction
        # Use conservative variance floor so low-vol periods do not over-concentrate noisily
        var_b = max(s_b * s_b, 0.04 * 0.04) * st_mult
        var_m = max(s_m * s_m, 0.015 * 0.015) * (1.0 + 0.5 * gamma * max(0.0, float(storm[t]) - 1.0))

        # Relative edge vs MSCI as well as vs T-bills
        if ex_b <= 0.0:
            w_b = 0.0
        else:
            kelly_b = k_frac * ex_b / var_b
            # Reduce BTC share smoothly if MSCI dominates risk-adjusted edge
            if ex_m > 0.0 and (ex_m / (s_m + 1e-6)) > (ex_b / (s_b + 1e-6)):
                kelly_b *= 0.5
            w_b = float(np.clip(kelly_b, 0.0, 1.0))

        rem = 1.0 - w_b
        if ex_m <= 0.0:
            w_m = 0.0
        else:
            w_m = rem * float(np.clip(k_frac * ex_m / var_m, 0.0, 1.0))
        w_t = max(0.0, 1.0 - w_b - w_m)
        target = np.array([w_b, w_m, w_t], dtype=np.float64)
        target /= target.sum()

        if k == 0 or float(np.abs(target - cur).sum()) >= band - 1e-9:
            cur = target
        W[k] = cur
    return W


def rule_drawdown_cooling_hybrid(
    bundle: dict[str, Any],
    start: int,
    end: int,
    lag: int = 1,
    seed: int | str = "all",
    year_causal: bool = False,
    dd_mult: float = 2.0,
    ladder_days: int = 10,
    rhythm_free: bool = False,
) -> np.ndarray:
    """Rule 3: DRAWDOWN_COOLING_HYBRID (and rhythm-free DRAWDOWN_COOLING_RF).

    Couples the Joint alarm (or rhythm-free Stress+Trend alarm) with an adaptive swing-normalized
    peak-to-trough drawdown cooling budget and a gradual 3-stage re-entry ladder (0 -> 1/3 -> 2/3 -> 1).
    """
    p = bundle["p"]
    lb = np.log(p["BTC"].values.astype(np.float64))
    ema21 = pd.Series(lb).ewm(span=21, min_periods=10).mean().values
    sg_b = bundle["sg_b"]
    msci_up = (p["MSCI"] > p["MSCI"].rolling(200, min_periods=100).mean()).values
    fs = bundle["causal_stress_fc"] if (year_causal or bundle["cut"]) else bundle["stress_fc"]

    if not rhythm_free:
        fl = (bundle["lead_fc_causal"] if (year_causal or bundle["cut"]) else bundle["lead_fc"])[seed]
        base_pos = joint_or_alarm_pos(fl, fs, start, end, lag=lag, thr=0.5)
    else:
        stress_pos = forecast_positions(fs, start, end, thr=0.5, lag=lag)
        xp = bundle["X_price"]
        idx = np.arange(start - lag, end - lag)
        trend_ok = np.nan_to_num(xp[idx, 12], nan=0.0) > -0.25
        base_pos = np.where((stress_pos == 0) & trend_ok, 0, np.where(stress_pos != 0, stress_pos, np.where(msci_up[idx], 1, 2)))

    m = end - start
    W = np.zeros((m, 3), dtype=np.float64)
    ladder_levels = (0.0, 1.0 / 3.0, 2.0 / 3.0, 1.0)

    # Track BTC active peak causally from start - lag
    peak_lb = float(lb[start - lag])
    cooling = False
    stage = 3  # 3 -> 100% cap when not cooling
    days_in_stage = 0

    for k, t in enumerate(range(start - lag, end - lag)):
        lp_t = float(lb[t])
        s_t = float(sg_b[t]) if np.isfinite(sg_b[t]) and sg_b[t] > 1e-4 else 0.15
        if lp_t > peak_lb:
            peak_lb = lp_t
        dd_norm = (peak_lb - lp_t) / s_t
        alarm_clear = int(base_pos[k]) == 0
        above_ema = lp_t >= float(ema21[t])

        if not cooling:
            if dd_norm >= dd_mult:
                cooling = True
                stage = 0
                days_in_stage = 0
        else:
            if not alarm_clear:
                # Reset ladder if underlying alarm warns again during cooling
                stage = 0
                days_in_stage = 0
            elif above_ema:
                days_in_stage += 1
                if days_in_stage >= ladder_days:
                    stage = min(3, stage + 1)
                    days_in_stage = 0
                    if stage == 3:
                        cooling = False
                        peak_lb = lp_t

        cap = ladder_levels[stage] if cooling else 1.0
        if alarm_clear:
            w_b = cap
            def_asset = 1 if msci_up[t] else 2
            W[k, 0] = w_b
            W[k, def_asset] = 1.0 - w_b
        else:
            W[k, int(base_pos[k])] = 1.0
            if lp_t < peak_lb - dd_mult * s_t:
                # Re-anchor peak once safely out during deep bear markets
                peak_lb = max(lp_t, float(ema21[t]))
    return W


def regime_filtered_trend_1d(
    x_price: np.ndarray,
    dn_asym: np.ndarray,
    stress_z: np.ndarray | None = None,
    trend_enter: float = 0.25,
    trend_exit: float = -0.25,
    stress_cut: float = 0.50,
    vol_cut: float = 0.50,
    band: float = 0.15,
) -> np.ndarray:
    """Core rhythm-free regime-filtered trend + volatility + stress continuous asset share in [0, 1].

    Works identically on Bitcoin (with macro-credit stress_z), 98 global markets, and 483 coins.
    """
    n = len(x_price)
    # Multi-horizon trend score: 1m (col 1), 3m (col 2), 200d MA distance (col 12)
    t_score = np.nan_to_num(0.25 * x_price[:, 1] + 0.35 * x_price[:, 2] + 0.40 * x_price[:, 12], nan=0.0)
    # Volatility expansion & downside asymmetry regime indicator
    vol_exp = np.nan_to_num(x_price[:, 9], nan=0.0) + 0.5 * np.nan_to_num(dn_asym, nan=0.0)
    st = np.zeros(n, dtype=np.float64) if stress_z is None else np.nan_to_num(stress_z, nan=0.0)

    w_out = np.empty(n, dtype=np.float64)
    state = 0.5  # current target exposure in [0, 1]
    in_trend = True

    for t in range(n):
        tr = float(t_score[t])
        ve = float(vol_exp[t])
        sz = float(st[t])

        # Adaptive thresholds: volatile/stressed regimes tighten exit and require stronger re-entry
        stressed = (sz > stress_cut) or (ve > vol_cut)
        eff_exit = trend_exit + (0.25 if stressed else 0.0)
        eff_enter = trend_enter + (0.35 if stressed else 0.0)

        if in_trend:
            if tr < eff_exit or (sz > stress_cut + 0.75 and tr < 0.25):
                in_trend = False
        else:
            if tr > eff_enter and sz <= stress_cut + 0.50:
                in_trend = True

        if not in_trend:
            raw = 0.0
        else:
            # Smooth conviction scaling moderated by volatility expansion and macro stress
            conv = 1.0 / (1.0 + np.exp(-2.0 * (tr - eff_exit)))
            pen_vol = np.exp(-0.6 * max(0.0, ve - 0.15))
            pen_str = np.exp(-0.5 * max(0.0, sz - (stress_cut - 0.5))) if stress_z is not None else 1.0
            raw = float(np.clip(conv * pen_vol * pen_str, 0.0, 1.0))
            if raw > 0.85:
                raw = 1.0
            elif raw < 0.15:
                raw = 0.0

        if t == 0 or abs(raw - state) >= band - 1e-9 or (raw in (0.0, 1.0) and state != raw):
            state = raw
        w_out[t] = state
    return w_out


def rule_regime_filtered_trend_stress(
    bundle: dict[str, Any],
    start: int,
    end: int,
    lag: int = 1,
    trend_enter: float = 0.25,
    trend_exit: float = -0.25,
    stress_cut: float = 0.50,
    vol_cut: float = 0.50,
    band: float = 0.15,
    use_macro_stress: bool = True,
) -> np.ndarray:
    """Rule 4: REGIME_FILTERED_TREND_STRESS (100% Rhythm-Free).

    Combines multi-horizon momentum, volatility compression/expansion + downside asymmetry filter,
    and causal macro-credit stress into a 3-asset (BTC, MSCI, TBILL) allocation without any
    halving or 4-year rhythm wave.
    """
    p = bundle["p"]
    stress_z = bundle["risk_z"] if use_macro_stress else None
    w_btc_all = regime_filtered_trend_1d(
        bundle["X_price"],
        bundle["dn_asym"],
        stress_z=stress_z,
        trend_enter=trend_enter,
        trend_exit=trend_exit,
        stress_cut=stress_cut,
        vol_cut=vol_cut,
        band=band,
    )
    msci_up = (p["MSCI"] > p["MSCI"].rolling(200, min_periods=100).mean()).values
    # MSCI defensive filter: avoid MSCI when both MSCI is below MA200 AND macro stress is elevated
    msci_ok = msci_up & ((bundle["risk_z"] < stress_cut + 0.5) if use_macro_stress else True)

    idx = np.arange(start - lag, end - lag)
    W = np.zeros((end - start, 3), dtype=np.float64)
    w_b = w_btc_all[idx]
    W[:, 0] = w_b
    W[:, 1] = np.where(msci_ok[idx], 1.0 - w_b, 0.0)
    W[:, 2] = np.where(msci_ok[idx], 0.0, 1.0 - w_b)
    return W


# ---------------------------------------------------------------------------
# Single-Asset Two-State Rules for 98 Markets & 483 Coins (general17.py)
# ---------------------------------------------------------------------------

def single_asset_ma200(log_price: np.ndarray) -> np.ndarray:
    px = pd.Series(np.exp(log_price))
    ma = px.rolling(200, min_periods=100).mean()
    return np.where(ma.isna(), 1.0, (px > ma).astype(np.float64))


def single_asset_fractional_kelly_rf(
    x_price: np.ndarray,
    sg: np.ndarray,
    k_frac: float = 0.50,
    band: float = 0.15,
) -> np.ndarray:
    """Rhythm-free fractional-Kelly conviction rule for any single asset vs T-bills."""
    trend_z = np.nan_to_num(0.30 * x_price[:, 1] + 0.40 * x_price[:, 2] + 0.30 * x_price[:, 12], nan=0.0)
    vol_ratio = np.exp(np.clip(np.nan_to_num(x_price[:, 9], nan=0.0), -2.0, 2.0))
    # Expected 21d edge proportional to trend_z * sg; penalized by vol expansion
    raw = np.clip(k_frac * trend_z / (np.maximum(vol_ratio, 0.5) ** 2), 0.0, 1.0)
    out = np.empty(len(sg), dtype=np.float64)
    cur = 1.0
    for t, x in enumerate(raw):
        if not np.isfinite(sg[t]):
            cur = 1.0
        elif t == 0 or abs(float(x) - cur) >= band - 1e-9 or (x in (0.0, 1.0) and cur != x):
            cur = float(x)
        out[t] = cur
    return out


def single_asset_drawdown_cooling_rf(
    log_price: np.ndarray,
    x_price: np.ndarray,
    sg: np.ndarray,
    dd_mult: float = 2.0,
    ladder_days: int = 10,
) -> np.ndarray:
    """Rhythm-free drawdown cooling + gradual re-entry ladder for any single asset vs T-bills."""
    ema21 = pd.Series(log_price).ewm(span=21, min_periods=10).mean().values
    trend_ok = np.nan_to_num(x_price[:, 12], nan=0.0) > -0.25
    ladder_levels = (0.0, 1.0 / 3.0, 2.0 / 3.0, 1.0)
    n = len(log_price)
    out = np.ones(n, dtype=np.float64)
    peak = float(log_price[0])
    cooling = False
    stage = 3
    days = 0
    for t in range(n):
        lp_t = float(log_price[t])
        if not np.isfinite(lp_t):
            out[t] = ladder_levels[stage] if cooling else 1.0
            continue
        s_t = float(sg[t]) if np.isfinite(sg[t]) and sg[t] > 1e-4 else 0.06
        if lp_t > peak:
            peak = lp_t
        dd_norm = (peak - lp_t) / s_t
        if not cooling:
            if dd_norm >= dd_mult:
                cooling = True
                stage = 0
                days = 0
        else:
            if lp_t >= float(ema21[t]) and bool(trend_ok[t]):
                days += 1
                if days >= ladder_days:
                    stage = min(3, stage + 1)
                    days = 0
                    if stage == 3:
                        cooling = False
                        peak = lp_t
            else:
                stage = 0
                days = 0
        out[t] = ladder_levels[stage] if cooling else (1.0 if trend_ok[t] else 0.0)
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Round 17 rules module parity & zero-data check.")
    parser.add_argument("--data-root", default=None, help="Path to cached raw data root (or POWSEC_DATA_ROOT).")
    parser.add_argument("--check", action="store_true", help="Run zero-data startup check.")
    args = parser.parse_args()
    if args.check:
        # Synthetic smoke test of all 1D causal rule primitives
        n = 300
        rng = np.random.default_rng(1)
        lp = np.cumsum(rng.normal(0.001, 0.03, n))
        sg = np.full(n, 0.12)
        xp = np.zeros((n, 14))
        da = np.zeros(n)
        assert stop_loss_signal_1d(lp, sg).shape == (n,)
        assert vol_target_signal_1d(sg).shape == (n,)
        assert regime_filtered_trend_1d(xp, da).shape == (n,)
        assert single_asset_fractional_kelly_rf(xp, sg).shape == (n,)
        assert single_asset_drawdown_cooling_rf(lp, xp, sg).shape == (n,)
        print(json.dumps({"status": "ok", "mode": "zero-data-check", "benchmarks": 9, "improvements": 4}))
        return

    root = resolve_data_root(args.data_root)
    b = load_btc_bundle(root, cut=False)
    i0, i1 = b["i20"], b["i_end"]
    R = b["R_all"][i0:i1]
    checks = {
        "Always Bitcoin": bench_always_btc(b, i0, i1),
        "Constant Rebalanced 50/50": bench_const_rebal_50_50(b, i0, i1),
        "200-Day Moving Average": bench_ma_200(b, i0, i1),
        "Stop-Loss 1.5x Swing": bench_stop_loss_15x(b, i0, i1),
        "Adaptive Volatility Targeting": bench_adaptive_vol_target(b, i0, i1),
        "Learned Rhythm": bench_learned_rhythm(b, i0, i1),
        "Market Stress & Credit": bench_market_stress(b, i0, i1),
        "Leading Rhythm+Bubble": bench_leading_rhythm_bubble(b, i0, i1),
        "Joint OR-Alarm Model": bench_joint_or_alarm(b, i0, i1),
    }
    summary = {}
    for k, W in checks.items():
        wc, turn, tr = wealth_weights(W, R, cost=COST)
        dd = float((wc / np.maximum.accumulate(wc) - 1.0).min())
        summary[k] = {"final": round(float(wc[-1]), 2), "max_dd": round(dd, 4), "trades": tr}
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
