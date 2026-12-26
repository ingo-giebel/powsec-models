#!/usr/bin/env python3
"""Round 17 cross-market & survivorship-free crypto generalization tests.

Evaluates rhythm-free benchmarks, rhythm-free Part-1 rules, and pooled universal cross-market
neural policies (trained strictly causally on pre-year 98 non-crypto global markets) on:
  1. 98 Global Markets (2014-01-02 to 2026-12-23, 0.05% cost, native exchange trading days)
  2. 483 Survivorship-Free Crypto Pairs including 171 delisted histories (2019-01-02 to 2026-12-22,
     0.20% cost, zero-retraining out-of-domain transfer)
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

for _v in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np
import pandas as pd

from data17 import (
    BASE_SEED,
    build_univ_sequence_tensor,
    downside_asymmetry,
    ewma_swing,
    idx_of,
    load_btc_bundle,
    price_features,
    pval_ge,
    resolve_data_root,
)
from policies17 import (
    fit_pooled_universal,
    predict_diff_wealth,
    predict_neat_policy,
    predict_q_table,
    predict_stateful_hysteresis,
    predict_tdnn_policy,
    rollout_q_policy,
)
from rules17 import (
    regime_filtered_trend_1d,
    single_asset_drawdown_cooling_rf,
    single_asset_fractional_kelly_rf,
    single_asset_ma200,
    stop_loss_signal_1d,
    vol_target_signal_1d,
)

HERE = Path(__file__).resolve().parent
COST_MARKET = 0.0005
COST_COIN = 0.0020
COST_BILL = 0.0002
UNIV_SEEDS = (0, 1, 2)  # 3-seed ensemble per refit year across all 5 neural architectures
UNIV_ARCHS = (
    "DIFF_WEALTH_POLICY",
    "STATEFUL_HYSTERESIS_NET",
    "TDNN_DIRECT_POLICY",
    "COST_AWARE_Q_POLICY",
    "NEAT_TINY_POLICY",
)
FIVE_EXCL = {"ETH", "LTC", "XRP", "BCH", "XLM", "BTC", "BCC", "BCHABC", "BCHSV"}
STABLE_EXCL = set(
    "USDC TUSD PAX BUSD USDP FDUSD DAI SUSD USDS USDSB UST USTC USD1 USDE XUSD BFUSD RLUSD AEUR "
    "EURI EUR GBP AUD TRY BRL RUB UAH NGN ZAR JPY BIDR IDRT BVND BKRW VAI EURS USDSOLD PYUSD U "
    "USDD GUSD LUSD FRAX KGST RWUSD USDEB".split()
)
OTHER_EXCL = set("WNXM PAXG XAUT WBTC WBETH BNSOL BTCB BETH WSTETH CBBTC WAXL_".split())


def wait_fresh(q: np.ndarray, fresh: np.ndarray) -> np.ndarray:
    """Freeze target allocation on days where the market/coin did not trade."""
    out = q.copy()
    for t in np.flatnonzero(~fresh):
        if t > 0:
            out[t] = out[t - 1]
    return out


def panel_growth(W: np.ndarray, R_log: np.ndarray, bill_log: np.ndarray, act: np.ndarray, cost_asset: float) -> np.ndarray:
    """Exact Round 11 panel daily log-growth net of proportional switching costs."""
    ch = np.abs(np.diff(W, axis=0, prepend=W[:1]))
    ch[1:] *= act[:-1]
    r_port = W * np.expm1(R_log) + (1.0 - W) * np.expm1(bill_log)[:, None]
    return np.where(act, np.log1p(np.maximum(r_port, -0.95)) - ch * (cost_asset + COST_BILL), 0.0)


def panel_score(G: np.ndarray, act: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (max_log_dd, mean_log_depth, total_log_growth) per asset."""
    c = np.vstack([np.zeros((1, G.shape[1])), np.cumsum(G, axis=0)])
    d = c - np.maximum.accumulate(c, axis=0)
    return d.min(axis=0), (d[1:] * act).sum(axis=0) / np.maximum(act.sum(axis=0), 1), c[-1]


def evaluate_panel(
    W: np.ndarray,
    R_log: np.ndarray,
    bill_log: np.ndarray,
    act: np.ndarray,
    cost_asset: float,
    step: int = 7,
    lo: int = 28,
    subset_mask: np.ndarray | None = None,
) -> dict[str, Any]:
    """Exact Round 11 panel drawdown & growth evaluation with matched constant share and circular shifts."""
    if subset_mask is not None:
        W = W[:, subset_mask]
        R_log = R_log[:, subset_mask]
        act = act[:, subset_mask]

    M = W.shape[1]
    W_eff = np.where(act, W, 1.0)
    f, dp, g = panel_score(panel_growth(W_eff, R_log, bill_log, act, cost_asset), act)

    mean_w = np.where(act, W_eff, 0.0).sum(axis=0) / np.maximum(act.sum(axis=0), 1)
    Wc = np.where(act, mean_w[None, :], 1.0)
    fc, dc, gc = panel_score(panel_growth(Wc, R_log, bill_log, act, 0.0), act)
    f1, d1, g1 = panel_score(panel_growth(np.ones_like(W_eff), R_log, bill_log, act, 0.0), act)

    # Circular shift within each asset's own active trading days
    first = act.argmax(axis=0)
    L_ = np.maximum(act.sum(axis=0), 1)
    t_idx = np.arange(len(W_eff))[:, None]
    pos = np.clip(t_idx - first, 0, L_ - 1)
    span = max(1, int(L_.max()) - 2 * lo)
    offs = np.arange(0, span, step)
    S = np.empty((len(offs), 3), dtype=np.float64)
    cols_idx = np.arange(M)[None, :]
    mod_base = np.maximum(1, L_ - 2 * lo)
    for i, o in enumerate(offs):
        sh_row = first + (pos - lo - (o % mod_base)) % L_
        Z = np.where(act, W_eff[sh_row, cols_idx], 1.0)
        af, adp, ag = panel_score(panel_growth(Z, R_log, bill_log, act, cost_asset), act)
        S[i] = af.mean(), adp.mean(), ag.mean()

    own = np.array([f.mean(), dp.mean(), g.mean()])
    dbl = (g - g1) / np.log(2.0)
    return {
        "assets": int(M),
        "mean_share": float(mean_w.mean()),
        "max_dd": float(np.expm1(f.mean())),
        "max_dd_held": float(np.expm1(f1.mean())),
        "max_dd_constant": float(np.expm1(fc.mean())),
        "max_dd_shifted": float(np.expm1(S[:, 0].mean())),
        "p_fall": pval_ge(S[:, 0], own[0]),
        "mean_depth": float(np.expm1(dp.mean())),
        "mean_depth_constant": float(np.expm1(dc.mean())),
        "p_depth": pval_ge(S[:, 1], own[1]),
        "mean_log_growth": float(g.mean()),
        "mean_log_growth_held": float(g1.mean()),
        "mean_log_growth_constant": float(gc.mean()),
        "mean_log_growth_shifted": float(S[:, 2].mean()),
        "p_growth": pval_ge(S[:, 2], own[2]),
        "median_doublings_vs_held": float(np.median(dbl)),
        "mean_doublings_vs_held": float(np.mean(dbl)),
        "beats_held_count": int((g > g1).sum()),
        "beats_held_share": float((g > g1).mean()),
        "smaller_fall_than_constant_share": float((f > fc + 1e-9).mean()),
        "beats_constant_growth_share": float((g > gc).mean()),
    }


def load_98_markets(data_root: Path, cal: pd.DatetimeIndex, tbill_series: pd.Series) -> dict[str, dict[str, Any]]:
    """Load all 98 global markets from round9/data/*.json with exact Round 10/11 conventions."""
    markets: dict[str, dict[str, Any]] = {}
    for f in sorted((data_root / "round9" / "data").glob("*.json")):
        q = json.loads(f.read_text(encoding="utf-8"))["chart"]["result"][0]
        c = q["indicators"].get("adjclose", [{}])[0].get("adjclose") or q["indicators"]["quote"][0]["close"]
        dt = (
            pd.to_datetime(q["timestamp"], unit="s", utc=True)
            .tz_convert(q["meta"]["exchangeTimezoneName"])
            .tz_localize(None)
            .normalize()
        )
        s = pd.Series(c, index=dt, dtype=float).dropna()
        s = s[s > 0]
        s = s[~s.index.duplicated(keep="last")].sort_index()
        if len(s) < 1500:
            continue
        lp_raw = np.log(s)
        lp_clean = lp_raw.diff().clip(-0.3, 0.3).fillna(0.0).cumsum()
        xp = price_features(lp_clean)
        xseq = build_univ_sequence_tensor(lp_clean)
        sg = ewma_swing(lp_clean, 21)
        da = downside_asymmetry(lp_clean, 63)
        # Align T-bill daily simple returns onto this market's own session dates
        tb_aligned = tbill_series.reindex(s.index, method="ffill").bfill()
        r_mkt = np.expm1(lp_raw.diff().shift(-1).fillna(0.0).values)
        r_tb = tb_aligned.pct_change().shift(-1).fillna(0.0).values
        markets[f.stem] = {
            "days": s.index,
            "lp_raw": lp_raw,
            "lp_clean": lp_clean,
            "X": xp,
            "X_seq": xseq,
            "sg": sg,
            "da": da,
            "R2": np.column_stack([r_mkt, r_tb]).astype(np.float64),
        }
    return markets


def load_483_coins(data_root: Path, cal: pd.DatetimeIndex) -> tuple[dict[str, dict[str, Any]], list[str], np.ndarray, np.ndarray, np.ndarray]:
    """Load exact Round 11 483 survivorship-free coin panel (312 surviving + 171 delisted)."""
    e11 = pd.read_pickle(data_root / "round11" / "eval11.pkl")
    keep: list[str] = list(e11["keep"])
    act: np.ndarray = e11["act"]
    T: np.ndarray = e11["T"]
    LP_panel: np.ndarray = e11["LP"]

    coins_csv = pd.read_csv(data_root / "round11" / "coins11.csv").set_index("coin")
    delisted_mask = np.array([bool(coins_csv.loc[k, "delisted"]) for k in keep], dtype=bool)

    raw_coins = json.loads((data_root / "round11" / "data" / "coins.json").read_text(encoding="utf-8"))
    base_set = {s[:-4] for s in raw_coins}
    cleaned: dict[str, pd.Series] = {}
    for sym, d in raw_coins.items():
        b = sym[:-4]
        lev = any(b.endswith(x) and (b[: -len(x)] in base_set or b == x) for x in ("UP", "DOWN", "BULL", "BEAR")) or b in ("BULL", "BEAR")
        if b in STABLE_EXCL or b in OTHER_EXCL or lev or b in FIVE_EXCL:
            continue
        q = pd.Series(d["close"], index=pd.to_datetime(d["days"]), dtype=float)
        q = q[q > 0]
        q = q[~q.index.duplicated(keep="last")].sort_index()
        l = np.log(q)
        gap = l.index.to_series().diff().dt.days.fillna(1).values
        ch = l.diff().fillna(0.0).abs().values
        at = [0, *np.flatnonzero((gap >= 3) & (ch > np.log(3.0))), len(l)]
        for i, (a, z) in enumerate(zip(at, at[1:])):
            cleaned[b + (f"#{i + 1}" if i else "")] = l.iloc[a:z]

    coin_tabs: dict[str, dict[str, Any]] = {}
    for k in keep:
        l = cleaned[k]
        c = l.reindex(cal[(cal >= l.index[0]) & (cal <= l.index[-1])], method="ffill")
        coin_tabs[k] = {
            "ix": np.searchsorted(cal.values, c.index.values),
            "days": c.index,
            "fresh": np.isin(c.index.values, l.index.values),
            "lp": c.values,
            "X": price_features(c),
            "X_seq": build_univ_sequence_tensor(c),
            "sg": ewma_swing(c, 21),
            "da": downside_asymmetry(c, 63),
        }
    return coin_tabs, keep, act, T, LP_panel, delisted_mask


def _train_univ_job(
    task: tuple[str, int, int, list[np.ndarray], list[np.ndarray], dict[str, Any]]
) -> tuple[str, int, int, Any, tuple[np.ndarray, np.ndarray, np.ndarray]]:
    arch, year, seed, ep_X, ep_R, params = task
    run_seed = BASE_SEED + 50_000 + 1000 * seed + year
    model, scaler = fit_pooled_universal(arch, ep_X, ep_R, COST_MARKET, COST_BILL, seed=run_seed, params=params)
    return arch, year, seed, model, scaler


def predict_univ_on_series(
    arch: str,
    models_by_year: dict[int, list[tuple[Any, tuple[np.ndarray, np.ndarray, np.ndarray]]]],
    days: pd.DatetimeIndex,
    X: np.ndarray,
    X_seq: np.ndarray,
    R_prev2: np.ndarray,
    params: dict[str, Any],
    first_year: int = 2014,
) -> np.ndarray:
    """Predict risky-asset weight w[t] in [0, 1] using strictly annual causal universal models."""
    yrs = days.year.values
    n = len(yrs)
    w_out = np.ones(n, dtype=np.float64)
    tau = float(params.get("tau", 1.0))
    kappa = float(params.get("kappa", 0.50))

    prev_w_seeds = [np.array([0.5, 0.5], dtype=np.float64) for _ in UNIV_SEEDS]
    prev_q_act = 0

    for y in range(first_year, 2027):
        idx = np.flatnonzero(yrs == y)
        if len(idx) == 0 or y not in models_by_year:
            continue
        a, b = int(idx[0]), int(idx[-1]) + 1
        ms = models_by_year[y]

        if arch == "DIFF_WEALTH_POLICY":
            preds = [predict_diff_wealth(m, sc, X[a:b], tau=tau)[:, 0] for m, sc in ms]
            w_out[a:b] = np.mean(preds, axis=0)
        elif arch == "STATEFUL_HYSTERESIS_NET":
            preds = []
            for j, (m, sc) in enumerate(ms):
                ws, _ = predict_stateful_hysteresis(m, sc, X[a:b], R_prev2[a:b], w_init=prev_w_seeds[j], tau=tau)
                prev_w_seeds[j] = ws[-1].copy()
                preds.append(ws[:, 0])
            w_out[a:b] = np.mean(preds, axis=0)
        elif arch == "TDNN_DIRECT_POLICY":
            preds = [predict_tdnn_policy(m, sc, X_seq, a, b, tau=tau)[:, 0] for m, sc in ms]
            w_out[a:b] = np.mean(preds, axis=0)
        elif arch == "COST_AWARE_Q_POLICY":
            qts = [predict_q_table(m, sc, X[a:b]) for m, sc in ms]
            q_ens = np.mean(qts, axis=0)
            ws = rollout_q_policy(q_ens, kappa=kappa, init_action=prev_q_act)
            prev_q_act = int(np.argmax(ws[-1]))
            w_out[a:b] = ws[:, 0]
        elif arch == "NEAT_TINY_POLICY":
            preds = [predict_neat_policy(m, sc, X[a:b], tau=tau)[:, 0] for m, sc in ms]
            w_out[a:b] = np.mean(preds, axis=0)
    return np.clip(np.nan_to_num(w_out, nan=1.0), 0.0, 1.0)


def main() -> None:
    parser = argparse.ArgumentParser(description="Round 17 98-market & 483-coin generalization tests.")
    parser.add_argument("--data-root", default=None, help="Path to cached raw data root (or POWSEC_DATA_ROOT).")
    parser.add_argument("--workers", type=int, default=10, help="Parallel worker processes.")
    parser.add_argument("--check", action="store_true", help="Zero-data startup check.")
    args = parser.parse_args()
    if args.check:
        print(json.dumps({"status": "ok", "mode": "zero-data-check", "script": "general17.py"}))
        return

    t0 = time.time()
    val_path = HERE / "val17.json"
    if not val_path.exists():
        raise FileNotFoundError("val17.json not found. Run val17.py first.")
    locked = json.loads(val_path.read_text(encoding="utf-8"))["locked_params"]

    root = resolve_data_root(args.data_root)
    b = load_btc_bundle(root, cut=False)
    cal = b["cal"]
    n = b["n"]
    bill_log = np.log(b["p"]["TBILL"].values.astype(np.float64))
    tbill_series = b["p"]["TBILL"]

    print("[general17] Loading 98 global markets and 483 survivorship-free crypto pairs...", flush=True)
    markets = load_98_markets(root, cal, tbill_series)
    mkt_names = sorted(markets.keys())
    coin_tabs, keep_coins, act_coins, T_coins, LP_coins, delisted_mask = load_483_coins(root, cal)
    print(
        f"[general17] Loaded {len(mkt_names)} global markets and {len(keep_coins)} coins "
        f"({int((~delisted_mask).sum())} surviving, {int(delisted_mask.sum())} delisted).",
        flush=True,
    )

    # Train universal 2-asset neural policies strictly causally on pre-year 98 markets (2014..2026)
    # Every episode strictly ends BEFORE Jan 1 of year y (t + 2 < jan_y)!
    print("[general17] Building pre-year pooled episodes and training 5 universal neural policies (2014..2026 x 3 seeds)...", flush=True)
    train_tasks = []
    for y in range(2014, 2027):
        cutoff = pd.Timestamp(f"{y}-01-01")
        ep_X_feat, ep_X_seq, ep_R = [], [], []
        for mk in mkt_names:
            md = markets[mk]
            # strictly finished outcomes before Jan 1 of year y (need t+1 < cutoff -> t <= cutoff - 2 sessions)
            k_end = int(np.searchsorted(md["days"].values, np.datetime64(cutoff))) - 2
            if k_end < 300:
                continue
            # Start after 252d feature warmup
            ep_X_feat.append(md["X"][252:k_end])
            ep_X_seq.append(md["X_seq"][252:k_end])
            ep_R.append(md["R2"][252:k_end])
        for arch in UNIV_ARCHS:
            ep_use = ep_X_seq if arch == "TDNN_DIRECT_POLICY" else ep_X_feat
            for s in UNIV_SEEDS:
                train_tasks.append((arch, y, s, ep_use, ep_R, locked[arch]))

    univ_models: dict[str, dict[int, list[Any]]] = {a: {} for a in UNIV_ARCHS}
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        for arch, y, s, model, scaler in ex.map(_train_univ_job, train_tasks):
            univ_models[arch].setdefault(y, []).append((model, scaler))
    print(f"[general17] Trained {len(train_tasks)} universal cross-market models in {time.time() - t0:.1f}s.", flush=True)

    # -----------------------------------------------------------------------
    # Panel 1: 98 Global Markets (2014-01-02 to 2026-12-23, 0.05% cost)
    # -----------------------------------------------------------------------
    g0 = idx_of(cal, "2014-01-02")
    T_mkt = np.arange(g0, n - 1)
    M_mkt = len(mkt_names)
    LP_mkt = np.full((n, M_mkt), np.nan, dtype=np.float64)
    act_mkt = np.zeros((len(T_mkt), M_mkt), dtype=bool)

    rule_names_panel = [
        "200-Day Moving Average",
        "Stop-Loss 1.5x Swing",
        "Adaptive Volatility Targeting",
        "REGIME_TREND_PURE",
        "REGIME_FILTERED_TREND_STRESS",
        "FRACTIONAL_KELLY_RF",
        "DRAWDOWN_COOLING_RF",
    ]
    all_panel_names = rule_names_panel + [f"{a}_UNIV" for a in UNIV_ARCHS]
    Q_mkt = {k: np.ones((n, M_mkt), dtype=np.float64) for k in all_panel_names}

    p_reg = locked["REGIME_FILTERED_TREND_STRESS"]
    p_krf = locked["FRACTIONAL_KELLY_RF"]
    p_drf = locked["DRAWDOWN_COOLING_RF"]
    risk_z_series = pd.Series(b["risk_z"], index=cal)

    for j, mk in enumerate(mkt_names):
        md = markets[mk]
        days = md["days"]
        lp_raw = md["lp_raw"]
        lp_clean = md["lp_clean"].values
        X, X_seq, sg, da = md["X"], md["X_seq"], md["sg"], md["da"]
        rz_m = risk_z_series.reindex(days, method="ffill").fillna(0.0).values
        r_prev2 = np.vstack([np.zeros((1, 2)), md["R2"][:-1]])

        # Compute rules on native exchange dates
        sigs = {
            "200-Day Moving Average": single_asset_ma200(lp_clean),
            "Stop-Loss 1.5x Swing": stop_loss_signal_1d(lp_clean, sg, k_mult=1.5, reenter_win=21),
            "Adaptive Volatility Targeting": vol_target_signal_1d(sg, lookback=504, band=0.10),
            "REGIME_TREND_PURE": regime_filtered_trend_1d(X, da, stress_z=None, **p_reg),
            "REGIME_FILTERED_TREND_STRESS": regime_filtered_trend_1d(X, da, stress_z=rz_m, **p_reg),
            "FRACTIONAL_KELLY_RF": single_asset_fractional_kelly_rf(X, sg, k_frac=p_krf["k_frac"], band=p_krf["band"]),
            "DRAWDOWN_COOLING_RF": single_asset_drawdown_cooling_rf(
                lp_clean, X, sg, dd_mult=p_drf["dd_mult"], ladder_days=p_drf["ladder_days"]
            ),
        }
        for arch in UNIV_ARCHS:
            sigs[f"{arch}_UNIV"] = predict_univ_on_series(
                arch, univ_models[arch], days, X, X_seq, r_prev2, locked[arch], first_year=2014
            )

        fresh = cal.isin(days)
        LP_mkt[:, j] = lp_raw.reindex(cal, method="ffill", limit=15).values
        for name, vec in sigs.items():
            on_cal = pd.Series(vec, index=days).reindex(cal, method="ffill", limit=15).values
            Q_mkt[name][:, j] = wait_fresh(np.nan_to_num(on_cal, nan=1.0), fresh)

        ok_sg = np.isfinite(pd.Series(sg, index=days).reindex(cal, method="ffill", limit=15).values)
        act_mkt[:, j] = np.isfinite(LP_mkt[T_mkt, j]) & np.isfinite(LP_mkt[T_mkt + 1, j]) & ok_sg[T_mkt]

    # Ensure active span contiguous from each market's first valid day (matching eval11.py)
    first_m = act_mkt.argmax(axis=0)
    act_mkt = act_mkt & (np.arange(len(T_mkt))[:, None] >= first_m)
    R_mkt_log = np.where(act_mkt, np.nan_to_num(LP_mkt[T_mkt + 1] - LP_mkt[T_mkt]), 0.0)
    bill_mkt = bill_log[T_mkt + 1] - bill_log[T_mkt]

    print("[general17] Scoring 98 global markets (2014..2026)...", flush=True)
    res_markets: dict[str, Any] = {}
    for name in all_panel_names:
        res_markets[name] = evaluate_panel(Q_mkt[name][T_mkt - 1], R_mkt_log, bill_mkt, act_mkt, COST_MARKET)
        r = res_markets[name]
        print(
            f"  [98 mkt] {name:32s} share={r['mean_share']:.2f} DD={r['max_dd']*100:6.1f}% (const {r['max_dd_constant']*100:5.1f}%) "
            f"p_fall={r['p_fall']:.4f} logG={r['mean_log_growth']:+.3f} (const {r['mean_log_growth_constant']:+.3f}) "
            f"p_g={r['p_growth']:.4f} beat_held={r['beats_held_count']}/{r['assets']}",
            flush=True,
        )

    # -----------------------------------------------------------------------
    # Panel 2: 483 Survivorship-Free Crypto Pairs (312 surviving + 171 delisted)
    # -----------------------------------------------------------------------
    M_coin = len(keep_coins)
    Q_coin = {k: np.ones((n, M_coin), dtype=np.float64) for k in all_panel_names}

    for j, ck in enumerate(keep_coins):
        ct = coin_tabs[ck]
        ix = ct["ix"]
        days = ct["days"]
        fresh = ct["fresh"]
        lp = ct["lp"]
        X, X_seq, sg, da = ct["X"], ct["X_seq"], ct["sg"], ct["da"]
        rz_c = risk_z_series.reindex(days, method="ffill").fillna(0.0).values
        r_c = np.expm1(np.r_[0.0, np.diff(lp)])
        tb_c = tbill_series.reindex(days, method="ffill").pct_change().fillna(0.0).values
        r_prev2 = np.column_stack([r_c, tb_c])

        sigs = {
            "200-Day Moving Average": single_asset_ma200(lp),
            "Stop-Loss 1.5x Swing": stop_loss_signal_1d(lp, sg, k_mult=1.5, reenter_win=21),
            "Adaptive Volatility Targeting": vol_target_signal_1d(sg, lookback=504, band=0.10),
            "REGIME_TREND_PURE": regime_filtered_trend_1d(X, da, stress_z=None, **p_reg),
            "REGIME_FILTERED_TREND_STRESS": regime_filtered_trend_1d(X, da, stress_z=rz_c, **p_reg),
            "FRACTIONAL_KELLY_RF": single_asset_fractional_kelly_rf(X, sg, k_frac=p_krf["k_frac"], band=p_krf["band"]),
            "DRAWDOWN_COOLING_RF": single_asset_drawdown_cooling_rf(
                lp, X, sg, dd_mult=p_drf["dd_mult"], ladder_days=p_drf["ladder_days"]
            ),
        }
        for arch in UNIV_ARCHS:
            sigs[f"{arch}_UNIV"] = predict_univ_on_series(
                arch, univ_models[arch], days, X, X_seq, r_prev2, locked[arch], first_year=2019
            )

        for name, vec in sigs.items():
            Q_coin[name][ix, j] = wait_fresh(vec, fresh)

    R_coin_log = np.where(act_coins, np.nan_to_num(LP_coins[T_coins + 1] - LP_coins[T_coins]), 0.0)
    bill_coin = bill_log[T_coins + 1] - bill_log[T_coins]

    print("[general17] Scoring 483 survivorship-free crypto pairs (312 surviving + 171 delisted)...", flush=True)
    res_coins_all: dict[str, Any] = {}
    res_coins_surv: dict[str, Any] = {}
    res_coins_delist: dict[str, Any] = {}
    surv_mask = ~delisted_mask

    for name in all_panel_names:
        W_lag = Q_coin[name][T_coins - 1]
        res_coins_all[name] = evaluate_panel(W_lag, R_coin_log, bill_coin, act_coins, COST_COIN)
        res_coins_surv[name] = evaluate_panel(W_lag, R_coin_log, bill_coin, act_coins, COST_COIN, subset_mask=surv_mask)
        res_coins_delist[name] = evaluate_panel(W_lag, R_coin_log, bill_coin, act_coins, COST_COIN, subset_mask=delisted_mask)
        r = res_coins_all[name]
        rd = res_coins_delist[name]
        print(
            f"  [483 cn] {name:32s} share={r['mean_share']:.2f} DD={r['max_dd']*100:6.1f}% (const {r['max_dd_constant']*100:5.1f}%) "
            f"p_fall={r['p_fall']:.4f} logG={r['mean_log_growth']:+.3f} (held {r['mean_log_growth_held']:+.3f}) "
            f"p_g={r['p_growth']:.4f} | delist171 DD={rd['max_dd']*100:6.1f}% logG={rd['mean_log_growth']:+.3f}",
            flush=True,
        )

    out = {
        "markets_98": {
            "count": M_mkt,
            "window": [str(cal[g0].date()), str(cal[n - 1].date())],
            "cost_per_side": COST_MARKET,
            "strategies": res_markets,
        },
        "coins_483": {
            "count": M_coin,
            "surviving_count": int(surv_mask.sum()),
            "delisted_count": int(delisted_mask.sum()),
            "window": [str(cal[T_coins[0]].date()), str(cal[T_coins[-1]].date())],
            "cost_per_side": COST_COIN,
            "all_483": res_coins_all,
            "surviving_312": res_coins_surv,
            "delisted_171": res_coins_delist,
        },
        "elapsed_seconds": round(time.time() - t0, 2),
    }
    dest = HERE / "general17.json"
    dest.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"[general17] Wrote {dest} in {out['elapsed_seconds']}s.", flush=True)


if __name__ == "__main__":
    main()
