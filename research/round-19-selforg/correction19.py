#!/usr/bin/env python3
"""Round 19 correction run: replays the first run and repairs the defects listed in AMENDMENTS.txt.

Post-hoc by construction: the 2020-2026 holdout had been seen before this program was written.
The sealed programs are imported, never edited. Stages write into correction19.json:
  core    validation and holdout replay, repaired MORPHACT, extra controls, paired bootstrap,
          turnover-matched chimpanzees
  panels  repaired cross-market training pools, after a parity check on the first-run pools
  verdict the four-part primary gate recomputed from both
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import inspect
import json
import os
from pathlib import Path
import sys
import time
from typing import Any, Callable
import warnings

for _env_var in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_env_var, "1")

warnings.filterwarnings("ignore")
sys.dont_write_bytecode = True

import numpy as np
import pandas as pd
import torch

import selforg19 as so
import test19 as t19
from data19 import (
    BASE_SEED,
    COST,
    HERE,
    HOLDOUT_SEEDS,
    MAJOR_COINS,
    START_CAPITAL,
    VAL_SEEDS,
    apply_execution_lags,
    core_metrics,
    evaluate_2asset_panel,
    holm_bonferroni,
    load_cross_market_panels,
    load_multi_asset_bundle,
    normalize_simplex,
    pval_ge,
    resolve_data_root,
    shift_series_batch,
    solve_self_financing_batch,
    summarize_panel_subset,
    val_score,
    verify_plan_seal,
    wealth_self_financing,
)

OUT = HERE / "correction19.json"
MORPH = "MORPHACT_BASIS_POLICY"
MODULAR = "MODULAR_SPLIT_ROUTER"
KSOM = "KOHONEN_KSOM_REGIME"
NEAT = "NEAT_RECURRENT_POLICY"
VAL_YEARS = (2016, 2017, 2018, 2019)
HOLD_YEARS = t19.HOLDOUT_YEARS
TRUNC_YEARS = (2020, 2021, 2022)
POOL_ROWS = 504
BLOCK = 21
DRAWS = 10_000
PARITY_ARCHS = (KSOM, "FASTWEIGHT_OJA_HOMEOSTATIC", "SELFSURGERY_GROW_PRUNE")


# ---------------------------------------------------------------------------
# Repairs, each applied as one stated change to the sealed module
# ---------------------------------------------------------------------------

def variant_of(fn: Callable[..., Any], old: str, new: str) -> Callable[..., Any]:
    """Recompile a sealed function with exactly one expression replaced."""
    src = inspect.getsource(fn)
    if src.count(old) != 1:
        raise RuntimeError(f"{fn.__name__}: expected one occurrence of {old!r}")
    scope: dict[str, Any] = {}
    exec(compile(src.replace(old, new), f"<{fn.__name__} variant>", "exec"), fn.__globals__, scope)
    return scope[fn.__name__]


class SparseInitMorphNet(so.MorphActBasisNet):
    """MORPHACT whose gates start from the same random mask as its static control (AMENDMENTS C2)."""

    def __init__(self, *args: Any, **kwargs: Any):
        super().__init__(*args, **kwargs)
        if self.mechanism_enabled:
            gen = torch.Generator()
            gen.manual_seed(int(torch.initial_seed()) + 101)  # the seed the static mask is drawn from
            mask = torch.rand((self.hidden, self.d_in), generator=gen) >= 0.45
            with torch.no_grad():
                self.edge_logits.copy_(torch.where(mask, 0.25, -0.25))


class FiveModuleRouterNet(so.ModularSplitRouterNet):
    """Uniform static router with 5 live modules, close to the 4.7 evolved in the 2026 refit (AMENDMENTS C4)."""

    def __init__(self, *args: Any, **kwargs: Any):
        super().__init__(*args, **kwargs)
        if not self.mechanism_enabled:
            self.live.copy_(torch.arange(self.max_modules) < 5)


SCALED_CONSCIENCE = (
    "float(k_units) * float(np.median(np.min(np.sum((X_tr[:, None, :] - protos[None, :, :]) ** 2, "
    "axis=2), axis=1))) if homeostasis else 0.0"
)
PATCHES: dict[str, dict[str, Callable[[], Any]]] = {
    "none": {},
    "sparse_morph": {"MorphActBasisNet": lambda: SparseInitMorphNet},
    "five_modules": {"ModularSplitRouterNet": lambda: FiveModuleRouterNet},
    "scaled_conscience": {
        "fit_kohonen_ksom": lambda: variant_of(
            so.fit_kohonen_ksom, "1.5 if homeostasis else 0.0", SCALED_CONSCIENCE
        )
    },
    "neat_all_rows": {
        "fit_neat_recurrent": lambda: variant_of(
            so.fit_neat_recurrent, "slice(max(0, n_samples - 504), n_samples)", "slice(0, n_samples)"
        )
    },
}


class patched:
    """Temporarily swap named globals of the sealed module."""

    def __init__(self, name: str):
        self.new = {k: make() for k, make in PATCHES[name].items()}

    def __enter__(self) -> None:
        self.old = {k: getattr(so, k) for k in self.new}
        for k, v in self.new.items():
            setattr(so, k, v)

    def __exit__(self, *_: Any) -> None:
        for k, v in self.old.items():
            setattr(so, k, v)


# ---------------------------------------------------------------------------
# Statistics
# ---------------------------------------------------------------------------

def month_start_mix(dates: pd.DatetimeIndex, weights: np.ndarray) -> np.ndarray:
    """Constant mix rebalanced at EVERY month start (AMENDMENTS D5); trigger alternates by month."""
    months = dates.to_period("M")
    count = np.r_[0, np.cumsum(months[1:] != months[:-1])]
    base = np.asarray(weights, dtype=np.float64)
    eps = np.zeros(3)
    order = np.argsort(base)
    eps[order[-1]], eps[order[0]] = -2e-8, 2e-8
    return base[None, :] + (count % 2)[:, None] * eps[None, :]


def lag_mean_log_returns(W: np.ndarray, R: np.ndarray) -> np.ndarray:
    """Daily log return averaged over the six execution delays."""
    rows = [np.diff(np.log(wealth_self_financing(wl, R)[0])) for wl in apply_execution_lags(W, max_lag=5)]
    return np.mean(rows, axis=0)


def paired_bootstrap(a: np.ndarray, b: np.ndarray, seed: int) -> dict[str, float]:
    """Circular block bootstrap of the difference in annual log growth."""
    d = a - b
    T = len(d)
    rng = np.random.default_rng(seed)
    n_blocks = -(-T // BLOCK)
    ext = np.r_[d, d[: BLOCK - 1]]
    csum = np.r_[0.0, np.cumsum(ext)]
    block_sum = csum[BLOCK:] - csum[:-BLOCK]
    starts = rng.integers(0, T, size=(DRAWS, n_blocks))
    boot = 252.0 * block_sum[starts].sum(axis=1) / (n_blocks * BLOCK)
    obs = 252.0 * float(d.mean())
    lo, hi = np.quantile(boot, [0.025, 0.975])
    p = float((1 + np.sum(np.abs(boot - obs) >= abs(obs))) / (1 + DRAWS))
    return {"ann_log_growth_diff": obs, "ci95_low": float(lo), "ci95_high": float(hi), "p_two_sided": p}


def _partial_switch_chimps(changes: int, step: float, R: np.ndarray, n: int, seed: int) -> tuple[np.ndarray, float]:
    rng = np.random.default_rng(seed)
    T = len(R)
    rate = changes / float(T)
    target = rng.dirichlet(np.ones(3), size=n)
    held = target * (START_CAPITAL / np.sum(target / (1.0 - COST)[None, :], axis=1))[:, None]
    turnover = 0.0
    for t in range(T):
        if t > 0:
            sw = rng.random(n) < rate
            fresh = rng.dirichlet(np.ones(3), size=n)
            if sw.any():
                target[sw] = (1.0 - step) * target[sw] + step * fresh[sw]
                pre = held[sw].sum(axis=1)
                new = target[sw] * solve_self_financing_batch(held[sw], target[sw])[:, None]
                turnover += float((0.5 * np.abs(new - held[sw]).sum(axis=1) / pre).sum())
                held[sw] = new
        held = held * (1.0 + R[t])[None, :]
    return held.sum(axis=1), turnover / n / (T / 252.0)


def turnover_matched_chimps(final: float, trades: int, turnover: float, R: np.ndarray, seed: int, n: int = DRAWS) -> dict[str, Any]:
    lo, hi = 0.0, 1.0
    for _ in range(9):
        mid = 0.5 * (lo + hi)
        if _partial_switch_chimps(trades, mid, R, 300, seed)[1] > turnover:
            hi = mid
        else:
            lo = mid
    step = 0.5 * (lo + hi)
    finals, got = _partial_switch_chimps(trades, step, R, n, seed + 1)
    return {
        "chimps": n, "step_fraction": step, "target_ann_turnover": turnover, "chimp_ann_turnover": got,
        "median_final_usd": float(np.median(finals)), "p_chimp_turnover_matched": pval_ge(finals, final),
    }


# ---------------------------------------------------------------------------
# Workers
# ---------------------------------------------------------------------------

_B: dict[str, Any] = {}


def _init(bundles: dict[str, Any]) -> None:
    _B.update(bundles)


def _walk(task: tuple[str, str, str, dict[str, Any], int, str, tuple[int, ...], bool, int | None]) -> tuple[str, str, int, np.ndarray, dict]:
    key, arch, patch, params, seed, bundle, years, mech, shuffle = task
    with patched(patch):
        w, tele, _ = so.run_walkforward_seed(
            arch=arch, bundle=_B[bundle], params=params, seed=seed, eval_years=years,
            mechanism_enabled=mech, shuffle_train_seed=shuffle,
        )
    return key, arch, seed, w, tele


def _chimp(task: tuple[str, float, int, float, int]) -> tuple[str, dict[str, Any]]:
    name, final, trades, turnover, seed = task
    return name, turnover_matched_chimps(final, trades, turnover, _B["R"], seed)


def _run(tasks: list[tuple], workers: int, bundles: dict[str, Any]) -> dict[tuple[str, str], dict[int, tuple[np.ndarray, dict]]]:
    tasks = sorted(tasks, key=lambda x: x[1] != NEAT)
    out: dict[tuple[str, str], dict[int, tuple[np.ndarray, dict]]] = {}
    with ProcessPoolExecutor(max_workers=workers, initializer=_init, initargs=(bundles,)) as ex:
        for key, arch, seed, w, tele in ex.map(_walk, tasks):
            out.setdefault((key, arch), {})[seed] = (w, tele)
    return out


def _ensemble(runs: dict[int, tuple[np.ndarray, dict]]) -> np.ndarray:
    return normalize_simplex(np.mean([runs[s][0] for s in sorted(runs)], axis=0))


def _summary(W: np.ndarray, R: np.ndarray) -> dict[str, Any]:
    m = core_metrics(W, R)
    later = [core_metrics(wl, R)["final"] for wl in apply_execution_lags(W, max_lag=5)]
    shifted, _ = shift_series_batch(W, R, lo=21)
    return {k: m[k] for k in ("final", "ann_log_growth", "sharpe", "max_dd", "trades", "ann_turnover", "mean_weights")} | {
        "mean_later": float(np.mean(later)),
        "p_itself": pval_ge(np.log2(shifted), float(np.log2(m["final"]))),
    }


def _load_json(name: str) -> dict[str, Any]:
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def _save(section: str, payload: dict[str, Any]) -> None:
    doc = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {
        "round": 19, "status": "post-hoc correction run; see AMENDMENTS.txt", "plan_sha256": verify_plan_seal(),
    }
    doc[section] = payload
    OUT.write_text(json.dumps(doc, indent=2, allow_nan=False) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Stage: core
# ---------------------------------------------------------------------------

def stage_core(root: Path, workers: int) -> None:
    t0 = time.time()
    val, test, abl = _load_json("val19.json"), _load_json("test19.json"), _load_json("ablation19.json")
    locked = val["locked_params"]
    grids = so.VALIDATION_GRIDS

    # C1/C2 validation replay and MORPHACT relock, on data truncated at 2019-12-31
    b_val = load_multi_asset_bundle(root, cut_date="2019-12-31")
    yrs = b_val["cal"][: len(b_val["R_all"])].year.values
    R_val = b_val["R_all"][np.isin(yrs, VAL_YEARS)]
    tasks = [(f"cfg{i}", a, "none", p, s, "val", VAL_YEARS, True, None)
             for a in so.ALL_NEURAL_ARCHS for i, p in enumerate(grids[a]) for s in VAL_SEEDS]
    tasks += [(f"sparse{i}", MORPH, "sparse_morph", p, s, "val", VAL_YEARS, True, None)
              for i, p in enumerate(grids[MORPH]) for s in VAL_SEEDS]
    runs = _run(tasks, workers, {"val": b_val})
    score = {k: val_score(apply_execution_lags(_ensemble(v), max_lag=5), R_val) for k, v in runs.items()}
    diffs, same_lock = [], True
    for a in so.ALL_NEURAL_ARCHS:
        old = {r["config_index"]: r["val_score"] for r in val["sweeps"][a]}
        new = {i: score[(f"cfg{i}", a)] for i in old}
        diffs += [abs(old[i] - new[i]) for i in old]
        same_lock &= grids[a][max(new, key=new.get)] == locked[a]
    sparse_scores = [score[(f"sparse{i}", MORPH)] for i in range(len(grids[MORPH]))]
    morph_params = grids[MORPH][int(np.argmax(sparse_scores))]
    print(f"[core] validation replay max diff {max(diffs):.3e}, same locks {same_lock}; "
          f"MORPHACT relock {morph_params} at {max(sparse_scores):+.4f} ({time.time() - t0:.0f}s)", flush=True)

    # Holdout trajectories
    full = load_multi_asset_bundle(root)
    cut = load_multi_asset_bundle(root, cut_date="2022-12-30")
    yrs = full["cal"][: len(full["R_all"])].year.values
    ix = np.flatnonzero(np.isin(yrs, HOLD_YEARS))
    R, dates = full["R_all"][ix], full["cal"][ix]
    H = HOLD_YEARS
    spec: list[tuple] = []
    for s in HOLDOUT_SEEDS:
        for a in so.ALL_NEURAL_ARCHS:
            spec.append(("selforg", a, "none", locked[a], s, "full", H, True, None))
            spec.append(("static", a, "none", locked[a], s, "full", H, False, None))
        spec.append(("repaired", MORPH, "sparse_morph", morph_params, s, "full", H, True, None))
        spec.append(("repaired_static", MORPH, "sparse_morph", morph_params, s, "full", H, False, None))
        spec.append(("repaired_basis_only", MORPH, "sparse_morph", morph_params | {"rewire_frac": 0.0}, s, "full", H, True, None))
        spec.append(("static_5_modules", MODULAR, "five_modules", locked[MODULAR], s, "full", H, False, None))
        spec.append(("scaled_conscience", KSOM, "scaled_conscience", locked[KSOM], s, "full", H, True, None))
    for s in VAL_SEEDS:
        spec.append(("repaired_shuffled", MORPH, "sparse_morph", morph_params, s, "full", H, True, 20261299))
    for a, patch, p in ((MORPH, "sparse_morph", morph_params), (KSOM, "scaled_conscience", locked[KSOM])):
        for which in ("full", "cut"):
            spec.append((f"trunc_{which}", a, patch, p, 0, which, TRUNC_YEARS, True, None))
    runs = _run(spec, workers, {"full": full, "cut": cut})
    print(f"[core] {len(spec)} holdout trajectories ({time.time() - t0:.0f}s)", flush=True)

    W = {f"{a}|{k}": _ensemble(v) for (k, a), v in runs.items() if not k.startswith("trunc")}
    sums = {k: _summary(w, R) for k, w in W.items()}
    replay = {}
    for a in so.ALL_NEURAL_ARCHS:
        st = abl["dimension_A_mechanism_removal"]["architectures"][a]["static_matched_control"]
        replay[a] = {
            "selforg_mean_later_abs_diff_usd": abs(sums[f"{a}|selforg"]["mean_later"] - test["strategies"][a]["mean_later"]),
            "static_mean_later_abs_diff_usd": abs(sums[f"{a}|static"]["mean_later"] - st["mean_later"]),
        }

    n_cut = int((cut["cal"][: len(cut["R_all"])] >= pd.Timestamp("2020-01-02")).sum())
    trunc = {}
    for a in (MORPH, KSOM):
        wf, wc = runs[("trunc_full", a)][0][0][:n_cut], runs[("trunc_cut", a)][0][0][:n_cut]
        trunc[a] = {"decisions": int(len(wc)), "max_weight_diff": float(np.max(np.abs(wf - wc)))}

    # Benchmarks
    bench = so.build_reference_benchmarks(full, HOLD_YEARS)
    W["Static Ridge Policy Baseline"] = bench["Static Ridge Policy Baseline"]
    W["Always Bitcoin"] = bench["Always Bitcoin"]
    W["Equal 1/3, every month start"] = month_start_mix(dates, np.full(3, 1.0 / 3.0))
    for k in ("Static Ridge Policy Baseline", "Always Bitcoin", "Equal 1/3, every month start"):
        sums[k] = _summary(W[k], R)

    # C5 paired mechanism effects
    logs = {k: lag_mean_log_returns(w, R) for k, w in W.items()}
    primary = {a: f"{a}|selforg" for a in so.ALL_NEURAL_ARCHS} | {MORPH: f"{MORPH}|repaired"}
    control = {a: f"{a}|static" for a in so.ALL_NEURAL_ARCHS} | {MORPH: f"{MORPH}|repaired_static"}
    families: dict[str, dict[str, Any]] = {"mechanism_vs_static": {}, "network_vs_static_ridge": {}, "network_vs_own_constant_mix": {}}
    for i, a in enumerate(so.ALL_NEURAL_ARCHS):
        mix = month_start_mix(dates, np.asarray(sums[primary[a]]["mean_weights"]))
        families["mechanism_vs_static"][a] = paired_bootstrap(logs[primary[a]], logs[control[a]], 1900 + i)
        families["network_vs_static_ridge"][a] = paired_bootstrap(logs[primary[a]], logs["Static Ridge Policy Baseline"], 2900 + i)
        families["network_vs_own_constant_mix"][a] = paired_bootstrap(logs[primary[a]], lag_mean_log_returns(mix, R), 3900 + i)
    for fam in families.values():
        for a, p in zip(so.PRIMARY_ARCHS, holm_bonferroni([fam[a]["p_two_sided"] for a in so.PRIMARY_ARCHS])):
            fam[a]["p_holm_7"] = p
    extra = {
        "MORPHACT first run vs its unmatched static": (f"{MORPH}|selforg", f"{MORPH}|static"),
        "MORPHACT repaired vs basis only (rewiring effect)": (f"{MORPH}|repaired", f"{MORPH}|repaired_basis_only"),
        "MORPHACT basis only vs fixed ReLU (activation effect)": (f"{MORPH}|repaired_basis_only", f"{MORPH}|repaired_static"),
        "MODULAR vs 5-module uniform control": (f"{MODULAR}|selforg", f"{MODULAR}|static_5_modules"),
        "KSOM scaled conscience vs first run": (f"{KSOM}|scaled_conscience", f"{KSOM}|selforg"),
    }
    extra_out = {k: paired_bootstrap(logs[a], logs[b], 4900 + i) for i, (k, (a, b)) in enumerate(extra.items())}

    # C6 turnover-matched chimpanzees
    chimp_keys = [primary[a] for a in so.ALL_NEURAL_ARCHS] + ["Static Ridge Policy Baseline"]
    ch_tasks = [(k, sums[k]["final"], sums[k]["trades"], sums[k]["ann_turnover"], 7000 + 10 * i) for i, k in enumerate(chimp_keys)]
    with ProcessPoolExecutor(max_workers=min(workers, len(ch_tasks)), initializer=_init, initargs=({"R": R},)) as ex:
        chimps = dict(ex.map(_chimp, ch_tasks))

    def tele_mean(key: str, arch: str, field: str) -> float:
        return float(np.mean([t[y][field] for _, t in runs[(key, arch)].values() for y in HOLD_YEARS]))

    _save("core", {
        "validation_replay": {
            "trajectories": 96, "max_abs_score_diff": float(max(diffs)), "same_locked_params": bool(same_lock),
        },
        "holdout_replay": replay,
        "morphact_repaired": {
            "validation_scores": sparse_scores, "locked_params": morph_params,
            "selected_candidate_unchanged": bool(max(sparse_scores) < val["selected_primary_val_score"]),
            "rewired_edges_mean": tele_mean("repaired", MORPH, "rewired_edges_total"),
            "edge_density_mean": tele_mean("repaired", MORPH, "edge_density"),
            "active_parameters_mean": tele_mean("repaired", MORPH, "active_parameters"),
            "static_active_parameters_mean": tele_mean("repaired_static", MORPH, "active_parameters"),
            "shuffled_training_p_itself": sums[f"{MORPH}|repaired_shuffled"]["p_itself"],
        },
        "conscience": {
            k: {f: tele_mean(key, KSOM, f) for f in ("dead_units", "quantization_error", "topographic_error", "win_entropy_norm")}
            for k, key in (("first_run_inert", "selforg"), ("scaled", "scaled_conscience"))
        },
        "truncation_2022_12_30": trunc,
        "strategies": sums,
        "paired_block_bootstrap": families,
        "paired_block_bootstrap_extra": extra_out,
        "turnover_matched_chimpanzees": chimps,
        "elapsed_seconds": round(time.time() - t0, 1),
    })
    print(f"[core] done in {time.time() - t0:.0f}s", flush=True)


# ---------------------------------------------------------------------------
# Stage: panels
# ---------------------------------------------------------------------------

def _registered_pools(P: dict[str, Any]) -> dict[tuple[str, int], tuple]:
    """The first-run pools, rebuilt exactly as test19.py builds them, for the parity check."""
    pools: dict[tuple[str, int], tuple] = {}
    bill = P["bill_log_diff"]
    for y in range(2019, 2027):
        parts = []
        for sym in MAJOR_COINS:
            md = P["majors_6"][sym]
            k = int(np.searchsorted(md["days"].values, np.datetime64(f"{y}-01-01"))) - 22
            if k <= 260:
                continue
            r2 = np.column_stack([np.expm1(np.diff(md["lp"])), np.expm1(bill[md["ix"][1:]])])[252:k]
            x = md["X_univ"][252:k]
            ok = np.isfinite(x).all(1) & np.isfinite(r2).all(1)
            if ok.sum() >= 60:
                parts.append((x[ok], r2[ok], t19._build_2asset_teacher(r2[ok], t19.COST_COIN, horizon=21)))
        pools[("crypto", y)] = tuple(np.vstack(c)[-1600:] for c in zip(*parts))
    E = P["equities_55"]
    for y in HOLD_YEARS:
        c = int(np.searchsorted(E["days"].values, np.datetime64(f"{y}-01-01"))) - 22
        g = np.arange(max(600, c - 252 * 12), c, 10)
        parts = []
        for s in range(0, 50, 2):
            x = E["X"][s, g, :]
            r2 = np.column_stack([np.expm1(E["R_log"][s, g + 1]), np.expm1(E["rf_log"][g + 1])])
            ok = np.isfinite(x).all(1) & np.isfinite(r2).all(1)
            if ok.sum() >= 40:
                parts.append((x[ok], r2[ok], t19._build_2asset_teacher(r2[ok], t19.COST_EQUITY, horizon=6)))
        pools[("equity", y)] = tuple(np.vstack(q)[-1600:] for q in zip(*parts))
    return pools


def _repaired_pools(P: dict[str, Any]) -> tuple[dict[tuple[str, int], tuple], dict[str, Any]]:
    """Last 504 contiguous mature sessions of every series with a contiguous 21-session teacher."""
    pools: dict[tuple[str, int], tuple] = {}
    counts: dict[str, Any] = {}
    bill, E = P["bill_log_diff"], P["equities_55"]
    series: dict[str, list[tuple[str, np.ndarray, pd.DatetimeIndex, np.ndarray]]] = {"crypto": [], "equity": []}
    for sym in MAJOR_COINS:
        md = P["majors_6"][sym]
        r2 = np.column_stack([np.expm1(np.diff(md["lp"])), np.expm1(bill[md["ix"][1:]])])
        series["crypto"].append((sym, md["X_univ"][:-1], md["days"], r2))
    for s in range(0, 50, 2):
        r2 = np.column_stack([np.expm1(E["R_log"][s, 1:]), np.expm1(E["rf_log"][1:])])
        series["equity"].append((E["names"][s], E["X"][s, :-1, :], E["days"], r2))
    for domain, cost, years in (("crypto", t19.COST_COIN, range(2019, 2027)), ("equity", t19.COST_EQUITY, HOLD_YEARS)):
        for y in years:
            parts, n = [], {}
            for name, x, days, r2 in series[domain]:
                first = int(np.searchsorted(days.values, np.datetime64(f"{y}-01-01")))
                k = first - 22  # decision t < k uses returns through price index t + 21 < first
                if k <= 260:
                    continue
                lo = max(252, k - POOL_ROWS)
                rs = r2[lo : k + 20]
                w2 = t19._build_2asset_teacher(rs, cost, horizon=21)[: k - lo]
                xs, rs = x[lo:k], rs[: k - lo]
                ok = np.isfinite(xs).all(1) & np.isfinite(rs).all(1)
                if ok.sum() >= 60:
                    parts.append((xs[ok], rs[ok], w2[ok]))
                    n[name] = int(ok.sum())
            pools[(domain, y)] = tuple(np.vstack(q) for q in zip(*parts))
            counts[f"{domain}_{y}"] = {"series": len(n), "rows": int(sum(n.values())), "smallest": min(n.values()), "largest": max(n.values())}
    return pools, counts


def _train(task: tuple) -> tuple:
    domain, arch, y, s, pool, params, patch = task
    X, R2, W2 = pool
    seed = BASE_SEED + (300_000 if domain == "crypto" else 600_000) + 1000 * s + 41 * y
    with patched(patch):
        model, scaler = so.fit_universal_2asset(
            arch, X, R2, W2, params, seed=seed,
            cost_asset=t19.COST_COIN if domain == "crypto" else t19.COST_EQUITY, cost_bill=t19.COST_BILL,
        )
    return domain, arch, y, model, scaler


def _score(task: tuple[str, dict[tuple[str, int], list]]) -> tuple[str, dict[str, Any]]:
    """Score one architecture on the three panels, following test19.py's conventions."""
    arch, models = task
    P = _B["P"]
    bill, n_cal = P["bill_log_diff"], P["n_cal"]

    def risky(domain: str, x: np.ndarray, years: np.ndarray, span: Any) -> np.ndarray:
        w = np.ones(len(x))
        for y in span:
            rows = np.flatnonzero(years == y)
            if len(rows):
                a, b = int(rows[0]), int(rows[-1]) + 1
                w[a:b] = np.mean([so.predict_universal_2asset(m, sc, x[a:b]) for m, sc in models[(domain, y)]], axis=0)
        return w

    t_m = np.arange(P["i20"], n_cal - 1)
    q = np.ones((n_cal, len(MAJOR_COINS)))
    lp = np.full_like(q, np.nan)
    for j, sym in enumerate(MAJOR_COINS):
        md = P["majors_6"][sym]
        lp[md["ix"], j] = md["lp"]
        q[md["ix"], j] = t19._wait_fresh(risky("crypto", md["X_univ"], md["days"].year.values, HOLD_YEARS), md["fresh"])
    act = np.isfinite(lp[t_m]) & np.isfinite(lp[t_m + 1])
    majors, _ = evaluate_2asset_panel(q[t_m], np.where(act, np.nan_to_num(lp[t_m + 1] - lp[t_m]), 0.0), bill[t_m + 1], act, t19.COST_COIN)

    C = P["coins_483"]
    q = np.ones((n_cal, len(C["keep"])))
    for j, name in enumerate(C["keep"]):
        ct = C["tabs"][name]
        q[ct["ix"], j] = t19._wait_fresh(risky("crypto", ct["X_univ"], ct["days"].year.values, range(2019, 2027)), ct["fresh"])
    t_c = C["t_idx"]
    r = np.where(C["act"], np.nan_to_num(C["lp_panel"][t_c + 1] - C["lp_panel"][t_c]), 0.0)
    coins, arr = evaluate_2asset_panel(q[t_c - 1], r, bill[t_c + 1], C["act"], t19.COST_COIN)

    E = P["equities_55"]
    t_e = np.arange(int(np.searchsorted(E["days"].values, np.datetime64("2020-01-02"))), len(E["days"]) - 1)
    yrs = E["days"][t_e].year.values
    r = E["R_log"][1:55, t_e + 1].T
    act = np.isfinite(r) & np.isfinite(E["X"][1:55][:, t_e, :]).all(axis=2).T
    w = np.column_stack([risky("equity", E["X"][j + 1, t_e, :], yrs, HOLD_YEARS) for j in range(54)])
    equities, _ = evaluate_2asset_panel(w, np.where(act, np.nan_to_num(r), 0.0), np.nan_to_num(E["rf_log"][t_e + 1]), act, t19.COST_EQUITY)
    return arch, {
        "majors_6": majors, "coins_483": coins,
        "coins_delisted_171": summarize_panel_subset(arr, C["delisted_mask"]), "equities_54": equities,
    }


def _panel_run(P: dict[str, Any], pools: dict, plan: list[tuple[str, dict, str]], workers: int) -> dict[str, Any]:
    tasks = [(d, a, y, s, pool, params, patch) for a, params, patch in plan
             for (d, y), pool in pools.items() for s in t19.UNIV_SEEDS]
    tasks.sort(key=lambda x: x[1] != NEAT)
    models: dict[str, dict[tuple[str, int], list]] = {a: {} for a, _, _ in plan}
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for d, a, y, m, sc in ex.map(_train, tasks):
            models[a].setdefault((d, y), []).append((m, sc))
    with ProcessPoolExecutor(max_workers=min(workers, len(plan)), initializer=_init, initargs=({"P": P},)) as ex:
        return dict(ex.map(_score, list(models.items())))


def stage_panels(root: Path, workers: int) -> None:
    t0 = time.time()
    locked, test = _load_json("val19.json")["locked_params"], _load_json("test19.json")
    morph_params = _load_json(OUT.name)["core"]["morphact_repaired"]["locked_params"]
    full = load_multi_asset_bundle(root)
    P = load_cross_market_panels(root, full["cal"], full["p"]["TBILL"])

    old = test["cross_market_generalization"]
    ref = {
        "majors_6": old["majors_6_coins_2020_2026"]["strategies"],
        "coins_483": old["binance_483_survivorship_free_2019_2026"]["all_483"],
        "equities_54": old["equities_54_global_and_industries_2020_2026"]["all_54"],
    }
    par = _panel_run(P, _registered_pools(P), [(a, locked[a], "none") for a in PARITY_ARCHS], workers)
    parity = {a: max(abs(par[a][k][f] - ref[k][a][f]) for k in ref for f in ("max_dd", "mean_log_growth", "p_fall", "mean_share"))
              for a in PARITY_ARCHS}
    print(f"[panels] parity with first run: {parity} ({time.time() - t0:.0f}s)", flush=True)
    if max(parity.values()) > 1e-12:
        raise RuntimeError("Panel scorer does not reproduce the first run; repaired pools not evaluated.")

    pools, counts = _repaired_pools(P)
    plan = [(a, morph_params if a == MORPH else locked[a],
             {MORPH: "sparse_morph", NEAT: "neat_all_rows"}.get(a, "none")) for a in so.ALL_NEURAL_ARCHS]
    res = _panel_run(P, pools, plan, workers)
    _save("panels", {
        "parity_with_first_run_max_abs_diff": parity, "pool_rows": counts, "architectures": res,
        "elapsed_seconds": round(time.time() - t0, 1),
    })
    print(f"[panels] done in {time.time() - t0:.0f}s", flush=True)


# ---------------------------------------------------------------------------
# Stage: verdict
# ---------------------------------------------------------------------------

def stage_verdict() -> None:
    doc, test = _load_json(OUT.name), _load_json("test19.json")
    S, chimps, panels = doc["core"]["strategies"], doc["core"]["turnover_matched_chimpanzees"], doc["panels"]["architectures"]
    key = {a: f"{a}|repaired" if a == MORPH else f"{a}|selforg" for a in so.PRIMARY_ARCHS}
    btc_strict, btc_like = S["Always Bitcoin"]["final"], S["Always Bitcoin"]["mean_later"]
    eq3 = S["Equal 1/3, every month start"]["mean_later"]
    holm_s = holm_bonferroni([S[key[a]]["p_itself"] for a in so.PRIMARY_ARCHS])
    holm_c = holm_bonferroni([chimps[key[a]]["p_chimp_turnover_matched"] for a in so.PRIMARY_ARCHS])
    rows = {}
    for i, a in enumerate(so.PRIMARY_ARCHS):
        m = S[key[a]]["mean_later"]
        n_pan = sum(bool(panels[a][k]["passes_panel_check"]) for k in ("majors_6", "coins_483", "equities_54"))
        rest = m > eq3 and holm_s[i] < 0.05 and holm_c[i] < 0.05 and n_pan >= 2
        rows[a] = {
            "mean_later_usd": m, "beats_btc_lag0": bool(m > btc_strict), "beats_btc_same_delays": bool(m > btc_like),
            "beats_equal_third": bool(m > eq3), "p_itself_holm": holm_s[i], "p_chimp_turnover_matched_holm": holm_c[i],
            "external_panels_passing": n_pan, "panels_in_first_run": test["verdicts"]["primary_family"][a]["external_panels_passing"],
            "passes_strict": bool(rest and m > btc_strict), "passes_same_delay_btc": bool(rest and m > btc_like),
        }
    _save("verdict", {
        "btc_lag0_usd": btc_strict, "btc_mean_0_5d_usd": btc_like, "equal_third_mean_0_5d_usd": eq3,
        "registered_first_run_passes": test["verdicts"]["primary_family_passes"],
        "corrected_passes_strict": sum(r["passes_strict"] for r in rows.values()),
        "corrected_passes_same_delay_btc": sum(r["passes_same_delay_btc"] for r in rows.values()),
        "primary_family": rows,
    })
    print(json.dumps(_load_json(OUT.name)["verdict"], indent=1), flush=True)


def zero_data_check() -> dict[str, Any]:
    """Exercise every repair on synthetic data."""
    rng = np.random.default_rng(19)
    X, R = rng.standard_normal((160, 28)), rng.normal(0.0003, 0.015, size=(160, 3))
    W, y = rng.dirichlet(np.ones(3), size=160), (rng.random(160) < 0.2).astype(float)
    p = so.VALIDATION_GRIDS[MORPH][0]
    before = so.MorphActBasisNet
    with patched("sparse_morph"):
        live = so.fit_single_refit(MORPH, X, None, R, W, y, p, seed=5)
        static = so.fit_single_refit(MORPH, X, None, R, W, y, p, seed=5, mechanism_enabled=False)
        torch.manual_seed(5)
        init_mask = so.MorphActBasisNet(28, 3, hidden=20).edge_logits > 0
    assert so.MorphActBasisNet is before
    assert bool(torch.equal(init_mask, static["net"].static_mask > 0.5)), "repaired start mask differs from control mask"
    assert live["telemetry"]["rewired_edges_total"] > 0, "repaired MORPHACT still does not rewire"
    with patched("five_modules"):
        m5 = so.fit_single_refit(MODULAR, X, None, R, W, y, so.VALIDATION_GRIDS[MODULAR][0], seed=5, mechanism_enabled=False)
    assert m5["telemetry"]["final_active_modules"] == 5
    with patched("scaled_conscience"):
        so.fit_single_refit(KSOM, X, None, R, W, y, so.VALIDATION_GRIDS[KSOM][0], seed=5)
    with patched("neat_all_rows"):
        assert so.fit_neat_recurrent is not None
    dates = pd.bdate_range("2020-01-02", "2026-12-23")
    mix = month_start_mix(dates, np.full(3, 1.0 / 3.0))
    rebal = int((np.abs(np.diff(mix, axis=0)).sum(1) > 1e-9).sum())
    assert rebal == 83, f"expected 83 month-start rebalances, got {rebal}"
    zero = paired_bootstrap(R[:, 0], R[:, 0], 1)
    assert zero["ann_log_growth_diff"] == 0.0 and zero["p_two_sided"] == 1.0
    ch = turnover_matched_chimps(START_CAPITAL, 60, 5.0, R, 3, n=400)
    assert abs(ch["chimp_ann_turnover"] / 5.0 - 1.0) < 0.15, ch
    return {"status": "ok", "mode": "zero-data-check", "script": "correction19.py",
            "rewired_edges": live["telemetry"]["rewired_edges_total"], "month_rebalances": rebal,
            "chimp_turnover_target_5": round(ch["chimp_ann_turnover"], 3)}


def main() -> None:
    parser = argparse.ArgumentParser(description="Round 19 post-hoc correction run (AMENDMENTS.txt).")
    parser.add_argument("--data-root", default=None, help="Path to cached research data root (or POWSEC_DATA_ROOT).")
    parser.add_argument("--workers", type=int, default=14, help="Parallel worker processes.")
    parser.add_argument("--stage", default="all", choices=("all", "core", "panels", "verdict"))
    parser.add_argument("--check", action="store_true", help="Run zero-data startup check and exit.")
    args = parser.parse_args()
    if args.check:
        print(json.dumps(zero_data_check()))
        return
    verify_plan_seal()
    if args.stage in ("all", "core"):
        stage_core(resolve_data_root(args.data_root), args.workers)
    if args.stage in ("all", "panels"):
        stage_panels(resolve_data_root(args.data_root), args.workers)
    if args.stage in ("all", "verdict"):
        stage_verdict()


if __name__ == "__main__":
    main()
