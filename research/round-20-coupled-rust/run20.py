"""Run the Wave-2 Round 20 experiment suite and matched 756-day baselines.

The primary coupled model, cyclic settling regimes, OOF coupling, Bellman DP teacher,
Almeida-Pineda equilibrium gradient checks, and ledger accounting live in safe Rust.
Matched Ridge-756 and STATEFUL_HYSTERESIS_NET comparators consume the exact same
756-day disjoint 16-bucket feature matrix and step-local 3-asset ledger.
"""

import argparse
import concurrent.futures
import csv
import hashlib
import json
import math
import subprocess
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CONFIG = ROOT / "configuration/coupled-nn-policy.json"
BINARY = ROOT / "programs/rust/target/release/powsec-cli"
SEEDS = ("01", "02", "03")

# Name: (panel_stem, policy_overrides). Never tune or replace seeds on test outcomes.
CASES = {
    "full": ("proxy", {}),
    "frozen": ("proxy", {"online_test_learning_scale": 0.0}),
    "online_loss_only": ("proxy", {"online_feedback_mode": "loss_only"}),
    "constant_sum": ("proxy", {"propagation_mode": "constant_sum"}),
    "row_l1_contraction": ("proxy", {"propagation_mode": "row_l1_contraction"}),
    "unnormalized": ("proxy", {"propagation_mode": "unnormalized"}),
    "bellman_dp": ("proxy", {"teacher_mode": "bellman_dp"}),
    "fixed_random_cyclic": (
        "proxy",
        {
            "static_reservoir": True,
            "neurogenesis_fraction": 0.0,
            "synapse_prune_fraction": 0.0,
        },
    ),
    "permuted_targets": ("proxy", {"permute_targets": True}),
    "naive": ("proxy", {"naive": True}),
    "no_oof": ("proxy", {"oof_folds": 0, "oof_embargo_sessions": 0}),
    "start_2012_masked": ("proxy", {"train_start_date": "2012-01-03"}),
    "mask_only_2012": (
        "proxy",
        {"train_start_date": "2012-01-03", "mask_only": True},
    ),
    "mask_only_2015": ("proxy", {"mask_only": True}),
    "standard": ("standard", {}),
    "shy": ("shy", {}),
    "scale_10k_1m": (
        "proxy",
        {
            "nn1_initial_neurons": 10000,
            "nn1_initial_synapses": 1000000,
            "nn2_initial_neurons": 1024,
            "nn2_initial_synapses": 65536,
            "growth_edges_per_direction": 48,
            "target_total_activation": 100.0,
            "nn2_target_total_activation": 10.24,
            "initial_weight_scale": 0.025,
            "nn1_learning_rate": 0.004,
            "nn2_learning_rate": 0.02,
            "train_cycles": 2,
            "oof_folds": 3,
            "almeida_pineda_eval_samples": 16,
        },
    ),
    "cut_2021": ("cut_2021", {"test_end_date": "2021-12-31"}),
    "corrupt_2021": ("corrupt_2021", {}),
    "cut_2022": ("cut_2022", {"test_end_date": "2022-12-30"}),
    "corrupt_2022": ("corrupt_2022", {}),
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n")


def execute_rust(work, binary, case, seed):
    name, changes = CASES[case]
    panel = work / f"{name}.csv"
    stem = f"{case}-{seed}"
    config = work / f"{stem}-policy.json"
    p = json.loads(CONFIG.read_text()) | changes | {"seed_hex": seed * 32}
    save(config, p)
    t0 = time.perf_counter()
    result = subprocess.run(
        [binary, "coupled-nn", "--config", config, "--panel", panel],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    elapsed = time.perf_counter() - t0
    data = json.loads(result.stdout)
    if (data["config_sha256"], data["dataset_manifest_sha256"], data["seed_hex"]) != (
        digest(config),
        digest(panel),
        seed * 32,
    ):
        raise ValueError(f"provenance failure: {stem}")
    if (
        data["daily"][0]["date"] != p["test_start_date"]
        or data["daily"][-1]["date"] != p["test_end_date"]
    ):
        raise ValueError(f"test date coverage failure: {stem}")
    (work / f"{stem}.json").write_bytes(result.stdout)
    print(stem, round(elapsed, 3), "seconds", flush=True)
    return stem, elapsed


# ---------------------------------------------------------------------------
# Exact 756-day feature matrix builder matching powsec-core::coupled_nn_data
# for the mandatory Ridge-756 and STATEFUL_HYSTERESIS_NET baselines.
# ---------------------------------------------------------------------------


def build_rust_matched_features(panel_path, policy):
    """Build exact 756-day disjoint 16-bucket feature matrix matching coupled_nn_data.rs."""
    with panel_path.open() as f:
        reader = csv.reader(f)
        header = next(reader)
        raw_rows = list(reader)
    aux_is_src = [name.startswith("src_") for name in header[23:]]
    n_rows = len(raw_rows)
    dates = [r[0] for r in raw_rows]
    n_fields = len(header) - 5
    vals = np.full((n_rows, n_fields), np.nan, dtype=np.float64)
    for i, r in enumerate(raw_rows):
        for j, s in enumerate(r[5:]):
            if s != "":
                vals[i, j] = float(s)

    ret_scale = policy["return_scale"]
    vol_lb = policy["volume_lookback"]
    dd_lb = policy["drawdown_lookback"]
    feat_lim = policy["feature_limit"]
    buckets = policy["bucket_lengths_sessions"]
    depth = sum(buckets)

    # Precompute daily channels matching coupled_nn_data::daily
    returns = np.full((n_rows, 3), np.nan)
    volume = np.full((n_rows, 3), np.nan)
    rng_vol = np.full((n_rows, 3), np.nan)
    draw = np.full((n_rows, 3), np.nan)
    n_aux = n_fields - 18
    aux = np.full((n_rows, n_aux), np.nan)

    sqrt_4ln2 = math.sqrt(4.0 * math.log(2.0))
    for a in range(3):
        ev = vals[:, 6 * a + 1]
        hi = vals[:, 6 * a + 3]
        lo = vals[:, 6 * a + 4]
        vo = vals[:, 6 * a + 5]
        returns[1:, a] = (np.log(ev[1:]) - np.log(ev[:-1])) * ret_scale
        returns[0, a] = 0.0 if np.isfinite(ev[0]) else np.nan
        rng_vol[:, a] = (np.log(hi) - np.log(lo)) * ret_scale / sqrt_4ln2
        for i in range(n_rows):
            lb_v = vo[max(0, i - vol_lb) : i]
            pos = lb_v[np.isfinite(lb_v) & (lb_v > 0.0)]
            if np.isfinite(vo[i]) and vo[i] > 0.0 and len(pos) > 0:
                volume[i, a] = math.log(vo[i] / pos.mean())
            lb_e = ev[max(0, i + 1 - dd_lb) : i + 1]
            fin = lb_e[np.isfinite(lb_e)]
            if np.isfinite(ev[i]) and len(fin) > 0:
                draw[i, a] = ev[i] / fin.max() - 1.0

    for k in range(n_aux):
        col = vals[:, 18 + k]
        if aux_is_src[k]:
            aux[:, k] = col
        else:
            asinh_col = np.arcsinh(col)
            aux[1:, k] = asinh_col[1:] - asinh_col[:-1]
            aux[0, k] = 0.0 if np.isfinite(col[0]) else np.nan

    def compress_window(i):
        # Strictly prior completed sessions [i - depth, i)
        out = []
        end = i
        for blen in buckets:
            start = end - blen
            end = start
            sl = slice(start, start + blen)
            for a in range(3):
                r = returns[sl, a]
                r_fin = r[np.isfinite(r)]
                r_mean = float(r_fin.mean()) if len(r_fin) else 0.0
                r_rms = float(np.sqrt((r_fin**2).mean())) if len(r_fin) else 0.0
                r_dn = (
                    float(np.sqrt((np.minimum(r_fin, 0.0) ** 2).mean()))
                    if len(r_fin)
                    else 0.0
                )
                v = volume[sl, a]
                v_fin = v[np.isfinite(v)]
                v_mean = float(v_fin.mean()) if len(v_fin) else 0.0
                vr_mask = np.isfinite(v) & np.isfinite(r)
                vr_mean = float((v[vr_mask] * r[vr_mask]).mean()) if vr_mask.any() else 0.0
                rg = rng_vol[sl, a]
                rg_fin = rg[np.isfinite(rg)]
                rg_mean = float(rg_fin.mean()) if len(rg_fin) else 0.0
                dr = draw[sl, a]
                dr_fin = dr[np.isfinite(dr)]
                dr_mean = float(dr_fin.mean()) if len(dr_fin) else 0.0
                # Trailing missing run length
                age = 0
                for val in r[::-1]:
                    if np.isnan(val):
                        age += 1
                    else:
                        break
                out.extend(
                    [
                        r_mean,
                        r_rms,
                        r_dn,
                        v_mean,
                        vr_mean,
                        rg_mean,
                        dr_mean,
                        len(r_fin) / blen,
                        len(v_fin) / blen,
                        age / blen,
                    ]
                )
            for a, b in ((0, 1), (0, 2), (1, 2)):
                ra, rb = returns[sl, a], returns[sl, b]
                ok = np.isfinite(ra) & np.isfinite(rb)
                if ok.sum() > 1:
                    xa, xb = ra[ok] - ra[ok].mean(), rb[ok] - rb[ok].mean()
                    den = float((xa**2).sum() * (xb**2).sum())
                    corr = float((xa * xb).sum() / math.sqrt(den)) if den > 0.0 else 0.0
                else:
                    corr = 0.0
                out.append(corr)
            for k in range(n_aux):
                ak = aux[sl, k]
                ak_fin = ak[np.isfinite(ak)]
                ak_mean = float(ak_fin.mean()) if len(ak_fin) else 0.0
                age = 0
                for val in ak[::-1]:
                    if np.isnan(val):
                        age += 1
                    else:
                        break
                out.extend([ak_mean, len(ak_fin) / blen, age / blen])
        return np.clip(np.asarray(out, dtype=np.float32), -feat_lim, feat_lim)

    # Extract train and test ranges matching policy dates
    tr_s, tr_e = policy["train_start_date"], policy["train_end_date"]
    te_s, te_e = policy["test_start_date"], policy["test_end_date"]
    tr_idx = [i for i, d in enumerate(dates) if tr_s <= d <= tr_e]
    te_idx = [i for i, d in enumerate(dates) if te_s <= d <= te_e]

    def extract(indices):
        X = np.stack([compress_window(i) for i in indices], axis=0)
        am = np.array([[vals[i, 6 * a] for a in range(3)] for i in indices])
        pm = np.array([[vals[i, 6 * a + 1] for a in range(3)] for i in indices])
        intraday = pm / am
        overnight = np.ones_like(intraday)
        for pos in range(1, len(indices)):
            prev_i = indices[pos] - 1
            for a in range(3):
                overnight[pos, a] = am[pos, a] / vals[prev_i, 6 * a + 1]
        return X, overnight, intraday, [dates[i] for i in indices]

    return extract(tr_idx), extract(te_idx)


def eval_discrete_ledger(calls, overnight, intraday, fees, initial_wealth):
    n = len(calls)
    old = np.roll(calls, 1)
    night = overnight[np.arange(n), old]
    night[0] = 1.0
    day = intraday[np.arange(n), calls]
    trade = np.where(old == calls, 1.0, (1.0 - fees[old]) * (1.0 - fees[calls]))
    trade[0] = 1.0 - fees[calls[0]]
    return float(initial_wealth * (night * trade * day).prod())


def run_ridge_756_baseline(panel_path, policy):
    """Causal Ridge regression on identical 756-day inputs; alpha locked strictly <= 2019-12-31."""
    (X_tr, ov_tr, in_tr, d_tr), (X_te, ov_te, in_te, d_te) = build_rust_matched_features(
        panel_path, policy
    )
    fees = np.array(
        [policy["asset_transaction_costs_bps"][k] / 10000.0 for k in ("BTC", "MSCI", "TBILL")]
    )
    margin = policy["signal_margin_bps"] / 10000.0
    # Nested pre-2020 validation split: train <= 2017-12-29, val 2018-01-02..2019-12-31
    split = next(i for i, d in enumerate(d_tr) if d >= "2018-01-02")
    y_tr_all = np.log(in_tr)  # intraday log returns for 3 assets

    def fit_predict(X_fit, y_fit, X_eval, alpha):
        mu = X_fit.mean(axis=0, keepdims=True)
        sd = X_fit.std(axis=0, keepdims=True)
        sd = np.where(sd > 1e-8, sd, 1.0)
        Xf = (X_fit - mu) / sd
        Xe = (X_eval - mu) / sd
        # Dual/kernel Ridge when d > n for speed & exactness
        n_f, d_f = Xf.shape
        y_mean = y_fit.mean(axis=0, keepdims=True)
        yc = y_fit - y_mean
        if d_f > n_f:
            gram = Xf @ Xf.T + alpha * np.eye(n_f, dtype=np.float64)
            w = Xf.T @ np.linalg.solve(gram, yc)
        else:
            cov = Xf.T @ Xf + alpha * np.eye(d_f, dtype=np.float64)
            w = np.linalg.solve(cov, Xf.T @ yc)
        return Xe @ w + y_mean

    def decide_from_scores(pred_log_ret):
        calls = np.empty(len(pred_log_ret), dtype=int)
        pos = 2  # default bills mandate
        for t, r_hat in enumerate(pred_log_ret):
            best_a = pos
            best_gain = 0.0
            for a in range(3):
                if a == pos:
                    continue
                switch_cost = math.log((1.0 - fees[pos]) * (1.0 - fees[a]))
                net_gain = float(r_hat[a] - r_hat[pos]) + switch_cost
                if net_gain > margin and net_gain > best_gain:
                    best_gain = net_gain
                    best_a = a
            pos = best_a
            calls[t] = pos
        return calls

    alphas = (10.0, 100.0, 1000.0, 10000.0, 100000.0)
    val_scores = {}
    for alpha in alphas:
        pred_val = fit_predict(
            X_tr[:split].astype(np.float64),
            y_tr_all[:split],
            X_tr[split:].astype(np.float64),
            alpha,
        )
        calls_val = decide_from_scores(pred_val)
        val_scores[str(alpha)] = eval_discrete_ledger(
            calls_val, ov_tr[split:], in_tr[split:], fees, policy["initial_wealth"]
        )
    best_alpha = max(alphas, key=lambda a: val_scores[str(a)])
    pred_test = fit_predict(
        X_tr.astype(np.float64), y_tr_all, X_te.astype(np.float64), best_alpha
    )
    calls_test = decide_from_scores(pred_test)
    # Also compute unconstrained argmax (no cost hurdle) for reference
    calls_argmax = np.argmax(pred_test, axis=1)
    return {
        "selected_alpha_pre2020": best_alpha,
        "pre2020_val_wealth_by_alpha": val_scores,
        "inputs": int(X_tr.shape[1]),
        "train_sessions": int(len(X_tr)),
        "test_sessions": int(len(X_te)),
        "calls": calls_test.tolist(),
        "calls_argmax": calls_argmax.tolist(),
    }


class StatefulHysteresisNet(nn.Module):
    """Round 17 STATEFUL_HYSTERESIS_NET adapted cleanly to the exact Round 20 3-asset panel."""

    def __init__(self, d_in, n_out=3, hidden=24, drop=0.10):
        super().__init__()
        self.n_out = n_out
        self.fc1 = nn.Linear(d_in + n_out, hidden)
        self.fc2 = nn.Linear(hidden, hidden // 2)
        self.head_target = nn.Linear(hidden // 2, n_out)
        self.head_stay = nn.Linear(hidden // 2, 1)
        self.drop = nn.Dropout(drop)
        nn.init.normal_(self.head_target.weight, mean=0.0, std=0.05)
        nn.init.zeros_(self.head_target.bias)
        nn.init.normal_(self.head_stay.weight, mean=0.0, std=0.05)
        nn.init.constant_(self.head_stay.bias, 1.0)

    def step(self, x_t, w_prev):
        z = torch.cat([x_t, w_prev], dim=-1)
        h = torch.tanh(self.fc1(z))
        h = self.drop(h)
        h = torch.tanh(self.fc2(h))
        w_tilde = F.softmax(self.head_target(h), dim=-1)
        g_stay = torch.sigmoid(self.head_stay(h))
        w_t = g_stay * w_prev + (1.0 - g_stay) * w_tilde
        w_t = w_t / w_t.sum(dim=-1, keepdim=True).clamp(min=1e-8)
        return w_t, g_stay

    def rollout(self, X_chunk, R_chunk):
        B, L, _ = X_chunk.shape
        w_prev = torch.tensor([0.0, 0.0, 1.0], dtype=X_chunk.dtype).expand(B, 3)
        ws = []
        for t in range(L):
            w_t, _ = self.step(X_chunk[:, t, :], w_prev)
            ws.append(w_t)
            gross = w_t * (1.0 + R_chunk[:, t, :])
            w_prev = gross / gross.sum(dim=-1, keepdim=True).clamp(min=1e-6)
        return torch.stack(ws, dim=1)


def run_stateful_hysteresis_baseline(panel_path, policy):
    """Train Round 17 STATEFUL_HYSTERESIS_NET strictly on 2015..2019 across seeds 01, 02, 03."""
    (X_tr, ov_tr, in_tr, d_tr), (X_te, ov_te, in_te, d_te) = build_rust_matched_features(
        panel_path, policy
    )
    fees = np.array(
        [policy["asset_transaction_costs_bps"][k] / 10000.0 for k in ("BTC", "MSCI", "TBILL")],
        dtype=np.float32,
    )
    # Full close-to-close / holding-period simple returns on training window
    R_tr = (ov_tr * in_tr - 1.0).astype(np.float32)
    R_te = (ov_te * in_te - 1.0).astype(np.float32)
    split = next(i for i, d in enumerate(d_tr) if d >= "2018-01-02")

    def fit_and_eval(X_fit, R_fit, X_eval, R_eval, seed_int, hidden, lr, lam_dd):
        torch.manual_seed(seed_int)
        rng = np.random.default_rng(seed_int)
        mu = X_fit.mean(axis=0, keepdims=True)
        sd = X_fit.std(axis=0, keepdims=True)
        sd = np.where(sd > 1e-6, sd, 1.0)
        Xf = np.clip((X_fit - mu) / sd, -5.0, 5.0).astype(np.float32)
        Xe = np.clip((X_eval - mu) / sd, -5.0, 5.0).astype(np.float32)

        net = StatefulHysteresisNet(Xf.shape[1], n_out=3, hidden=hidden)
        opt = torch.optim.AdamW(net.parameters(), lr=lr, weight_decay=1e-2)
        cost_t = torch.tensor(fees, dtype=torch.float32)
        Xt = torch.from_numpy(Xf)
        Rt = torch.from_numpy(R_fit)
        L = min(100, max(21, len(Xf) - 1))
        max_start = max(1, len(Xf) - L + 1)
        net.train()
        for step in range(120):
            if step == 84:
                opt.param_groups[0]["lr"] = lr * 0.3
            starts = rng.integers(0, max_start, size=12)
            idx = starts[:, None] + np.arange(L)[None, :]
            wb = net.rollout(Xt[idx], Rt[idx])
            prev_w = torch.cat(
                [torch.tensor([0.0, 0.0, 1.0]).expand(12, 1, 3), wb[:, :-1, :]], dim=1
            )
            dw = torch.abs(wb - prev_w)
            tcost = (dw * cost_t).sum(dim=-1)
            port_r = (wb * Rt[idx]).sum(dim=-1) - tcost
            log_r = torch.log(torch.clamp(1.0 + port_r, min=0.05))
            cum = torch.cumsum(log_r, dim=-1)
            peak = torch.cummax(cum, dim=-1).values
            dd = (peak - cum).mean()
            loss = -log_r.mean() + lam_dd * dd
            opt.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(net.parameters(), 2.0)
            opt.step()

        net.eval()
        calls = []
        with torch.no_grad():
            w_prev = torch.tensor([[0.0, 0.0, 1.0]], dtype=torch.float32)
            for t in range(len(Xe)):
                w_t, _ = net.step(torch.from_numpy(Xe[t : t + 1]), w_prev)
                chosen = int(torch.argmax(w_t[0]).item())
                calls.append(chosen)
                gross = w_t * (1.0 + torch.from_numpy(R_eval[t : t + 1]))
                w_prev = gross / gross.sum(dim=-1, keepdim=True).clamp(min=1e-6)
        return np.array(calls, dtype=int)

    # Strictly nested pre-2020 validation across compact candidate grid (seed 1)
    grid = [(24, 3e-3, 1.5), (24, 3e-3, 3.0), (48, 1e-3, 3.0)]
    val_grid = {}
    for hidden, lr, lam_dd in grid:
        c_val = fit_and_eval(
            X_tr[:split], R_tr[:split], X_tr[split:], R_tr[split:], 1, hidden, lr, lam_dd
        )
        val_grid[f"h{hidden}_lr{lr}_dd{lam_dd}"] = eval_discrete_ledger(
            c_val, ov_tr[split:], in_tr[split:], fees.astype(np.float64), policy["initial_wealth"]
        )
    best_cfg = max(grid, key=lambda g: val_grid[f"h{g[0]}_lr{g[1]}_dd{g[2]}"])
    by_seed = {}
    for s_hex in SEEDS:
        s_int = int(s_hex, 16)
        calls = fit_and_eval(X_tr, R_tr, X_te, R_te, s_int, *best_cfg)
        by_seed[s_hex] = calls.tolist()
    return {
        "selected_pre2020": {
            "hidden": best_cfg[0],
            "lr": best_cfg[1],
            "lam_dd": best_cfg[2],
        },
        "pre2020_val_wealth": val_grid,
        "calls_by_seed": by_seed,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--work", type=Path, required=True, help="external panel and receipt directory"
    )
    parser.add_argument("--binary", type=Path, default=BINARY)
    parser.add_argument("--jobs", type=int, default=9)
    args = parser.parse_args()
    runs = {}
    t0 = time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        jobs = [
            pool.submit(execute_rust, args.work, args.binary, case, seed)
            for case in CASES
            for seed in SEEDS
        ]
        for job in concurrent.futures.as_completed(jobs):
            name, elapsed = job.result()
            runs[name] = elapsed

    policy = json.loads(CONFIG.read_text())
    proxy_panel = args.work / "proxy.csv"
    t_r0 = time.perf_counter()
    ridge = run_ridge_756_baseline(proxy_panel, policy)
    runs["ridge_756"] = time.perf_counter() - t_r0
    print("ridge_756", round(runs["ridge_756"], 3), "seconds", flush=True)

    t_s0 = time.perf_counter()
    shn = run_stateful_hysteresis_baseline(proxy_panel, policy)
    runs["stateful_hysteresis_net"] = time.perf_counter() - t_s0
    print(
        "stateful_hysteresis_net",
        round(runs["stateful_hysteresis_net"], 3),
        "seconds",
        flush=True,
    )

    save(
        args.work / "baselines.json",
        {
            "panel_sha256": digest(proxy_panel),
            "ridge_756": ridge,
            "stateful_hysteresis_net": shn,
        },
    )
    save(
        args.work / "timings.json",
        {
            "seconds": dict(sorted(runs.items())),
            "batch_seconds": time.perf_counter() - t0,
            "parallelism": args.jobs,
            "binary_sha256": digest(args.binary),
        },
    )


if __name__ == "__main__":
    main()
