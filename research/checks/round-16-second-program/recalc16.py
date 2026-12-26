#!/usr/bin/env python3
"""Standalone second-program recalculation and audit for Round 16 (round-16-tdnn).

Everything that can be derived without retraining is re-derived here: SHA-256
seals, the validation composite and locks, the Q1/Q2/Q3 table identities, the
seven primary tests with an exact step-down Holm-Bonferroni adjustment, the
text report, strategy-path identities, the transfer and control tables and
the kernel/saliency extracts.  With --data-dir the program additionally
rebuilds the daily Bitcoin panel, trailing volatility, outcome windows,
intraday realized variance, the US strategy calendar and the cross-asset
universe counts from the raw cached datasets.

The Round 16 modules are never imported and no network is trained.  The JSON
output is deterministic (no timestamps, no local paths): it contains relative
file names and SHA-256 digests only.

Examples:
  python recalc16.py
  python recalc16.py --round16-dir ../../round-16-tdnn
  python recalc16.py --round16-dir <dir> --data-dir <raw-root> --output recalc16.json
"""

from __future__ import annotations

import argparse
import datetime as dt
import difflib
import hashlib
import itertools
import json
import math
import re
import sys
from pathlib import Path

VERSION = "1.0.0"
ARCHS = (
    "CLASSIC_TDNN",
    "DILATED_MULTISCALE_TDNN",
    "SEQ2SEQ_WINDOW_TDNN",
    "PATCH_DELAY_NET",
    "PLASTIC_REWIRING_TDNN",
)
MODELS = (
    *ARCHS,
    "DENSE_SUMMARY",
    "HAR_LINEAR",
    "TRAILING_BASERATE",
    "EMPIRICAL_PERSISTENCE",
)
HKEYS = ("H7", "H14", "H30")
HVALS = {"H7": 7, "H14": 14, "H30": 30}
THRESHOLDS = ("1p5_sigma", "fixed_15pct", "fixed_20pct")
TARGETS = (
    ("peak_to_trough_log_span", "span", "log_span"),
    ("realized_volatility", "rvar", "log_rvar"),
)
CHANNELS = (
    "ret_norm",
    "abs_ret_norm",
    "neg_ret_norm",
    "drawdown_21",
    "runup_21",
    "vol_compression",
    "hl_span_norm",
    "gk_rel",
    "volume_surprise",
    "intra_rv_rel",
    "intra_jump",
    "intra_semivar_skew",
)
PRIMARY_IDS = (
    "P1_Q1_large_swing_H30_bits_vs_har",
    "P2_Q2a_span_H30_qlike_vs_har",
    "P3_Q2b_rvol_H30_qlike_vs_har",
    "P4_Q3_cond_direction_H30_bits",
    "P5a_Q4_binance_coins_auc_vs_har",
    "P5b_Q4_global_98_markets_auc_vs_har",
    "P6_Q4_btc_strategy_drawdown_and_growth",
)
SEALED = (
    "PLAN.txt",
    "AMENDMENTS.txt",
    "data16.py",
    "tdnn16.py",
    "val16.py",
    "transfer16.py",
    "test16.py",
    "controls16.py",
    "info16.py",
    "val16.json",
    "transfer16.json",
    "test16.json",
    "test16.txt",
    "controls16.json",
    "info16-kernels.json",
)
PINNED_SEALS = {
    "PLAN.txt": "ed76e58582eef509e35da02e939179e57b9d81cc5f86f19ec951a2153d60abb7",
    "AMENDMENTS.txt": "690a6b1584cdab9356227bda22c52dd86fc3347b28f5ef74f540fa1a5f384812",
    "data16.py": "93ac9d9820ba518db322630c89a3866ec02191b0fd42926c2b3add378cda687d",
    "tdnn16.py": "113152bad5683f7faab4f3386fa292dab3c417979f74ce288e17d7beaac30653",
    "val16.py": "cf2546099af3d40d4328c0175cb49557e9f9311519a915ab9a65552b82e41c8f",
    "transfer16.py": "69ebc91922ef5b07eb93706041a6182582bd3d13ba52763f56761c7f45c6fddc",
    "test16.py": "ec3a89a1f282f850fd73aa64533dc3c77d7bbfc1ed15fa86bfbe1476e209dfc6",
    "controls16.py": "e9975925a5f85be5f96b878c9425c059b3060945d04d4d26f4856c06641987a5",
    "info16.py": "70bc82924900d056926fe75404fa8805f3899114ed795996792954794e47fb98",
    "val16.json": "986cbf128a429127832e6aa54b18dd963075e75b83bf52e71c5f8c415357ac86",
    "transfer16.json": "ac54053049e51fdf63247c15c3684404bf8e7798a625899eae26ae7b2ad3c649",
    "test16.json": "7b45f20e8dc853ee41db8251bfb8a323fa72f606def955ea6c4f25ba89444a40",
    "test16.txt": "c7b61b53567892882edf52f4508ef7097447689f6529649193f0faa898f62adc",
    "controls16.json": "2f635c7371bed34971429ea823bd0ea9bbd20278b11bdce9c05513eee553201d",
    "info16-kernels.json": "f095cc8bf118c5313c3d3e55713e86c9a13ebf6c59a89ac9862ff076fde65d01",
}
PINNED_UNSEALED = {
    "HASHES.txt": "05cf469510a2be88d3677861cc6303047ec9c0eeb7d56ca7843d94d7a1277d15",
    "README.md": "211581f5f5f1ea61a2e55bd135874948425ab3843238dcead96064e6bbaba441",
    "CHANGELOG.md": "41701e33d93079329d95297393564a2e29d325e9a3d5304e8c212d375c021ed4",
}
LAST_DAILY_DAY = "2026-12-22"
VALIDATION_CAP = "2019-12-31"
HOLDOUT_START = "2020-01-01"
STRATEGY_START = "2020-01-02"
STRATEGY_END = "2026-12-23"
DELAYS_L1 = (0, 1, 2, 3, 5, 8, 13, 21)
DELAYS_L2 = (0, 2, 4, 8)

# name, verbatim plan fragment, plan value, code regex (group 1), scale
PLAN_CODE_CONSTANTS = (
    (
        "ensemble_members",
        "`E = 5` ensemble members",
        5,
        r'"ensemble_members":\s*(\d+)',
        1.0,
    ),
    (
        "embargo_days",
        "`35`-day causal embargo buffer",
        35,
        r'"embargo_days":\s*(\d+)',
        1.0,
    ),
    ("train_steps", "`600` steps", 600, r'"train_steps":\s*(\d+)', 1.0),
    ("batch_size", "batch size `256`", 256, r'"batch_size":\s*(\d+)', 1.0),
    (
        "eval_every",
        "early stopping every `25` steps",
        25,
        r'"eval_every":\s*(\d+)',
        1.0,
    ),
    (
        "hidden_channels",
        "(`32` hidden channels",
        32,
        r'"hidden_channels":\s*(\d+)',
        1.0,
    ),
    (
        "classic_delays_l1",
        "`delays = [0, 1, 2, 3, 5, 8, 13, 21]`",
        DELAYS_L1,
        r'"classic_delays_l1":\s*\(([^)]*)\)',
        1.0,
    ),
    (
        "classic_delays_l2",
        "`delays = [0, 2, 4, 8]`",
        DELAYS_L2,
        r'"classic_delays_l2":\s*\(([^)]*)\)',
        1.0,
    ),
    (
        "dilated_fast",
        "short-burst branch** (`kernel = 3, d = 1, 2, 4`)",
        (1, 2, 4),
        r'"dilated_fast":\s*\(([^)]*)\)',
        1.0,
    ),
    (
        "dilated_slow",
        "slow-compression branch** (`kernel = 3, d = 8, 16, 32`)",
        (8, 16, 32),
        r'"dilated_slow":\s*\(([^)]*)\)',
        1.0,
    ),
    ("patch_len", "`patch_len = 7`", 7, r'"patch_len":\s*(\d+)', 1.0),
    ("patch_stride", "`stride = 3`", 3, r'"patch_stride":\s*(\d+)', 1.0),
    (
        "dense_widths",
        "2-layer MLP (`48 -> 24`",
        (48, 24),
        r'"dense_widths":\s*\(([^)]*)\)',
        1.0,
    ),
    (
        "rewire_density",
        "density `rho = 0.20`",
        0.20,
        r'"rewire_density":\s*([0-9.]+)',
        1.0,
    ),
    (
        "rewire_every",
        "Every `60` steps during the first `75%` of training",
        60,
        r'"rewire_every":\s*(\d+)',
        1.0,
    ),
    (
        "rewire_stop_frac",
        "Every `60` steps during the first `75%` of training",
        0.75,
        r'"rewire_stop_frac":\s*([0-9.]+)',
        1.0,
    ),
    ("prune_max", "(`25% -> 5%`)", 0.25, r'"rewire_prune_max":\s*([0-9.]+)', 1.0),
    ("prune_min", "(`25% -> 5%`)", 0.05, r'"rewire_prune_min":\s*([0-9.]+)', 1.0),
    (
        "start_capital_usd",
        "`$100,000` Buy/Sell/Hold portfolio utility",
        100000.0,
        r'"start_capital_usd":\s*([0-9.]+)',
        1.0,
    ),
    (
        "cost_btc",
        "`0.20%` BTC / `0.02%` T-bill per-side costs",
        0.0020,
        r'"BTC":\s*([0-9.]+)',
        1.0,
    ),
    (
        "cost_tbill",
        "`0.20%` BTC / `0.02%` T-bill per-side costs",
        0.0002,
        r'"TBILL":\s*([0-9.]+)',
        1.0,
    ),
    ("rebalance_band", "in `0.20` bands)", 0.20, r'"rebalance_band":\s*([0-9.]+)', 1.0),
    ("shift_guard_days", "(`lo = 21` days)", 21, r'"shift_guard_days":\s*(\d+)', 1.0),
)


class Audit:
    """Collects scalar checks and aggregated identity checks."""

    def __init__(self) -> None:
        self.items: list[dict] = []
        self.acc: dict[str, dict] = {}

    def note(self, cid: str, ok: bool, **kw) -> bool:
        rec = {"id": cid, "ok": bool(ok)}
        rec.update(kw)
        self.items.append(rec)
        return bool(ok)

    def exact(self, cid: str, expected, observed, **kw) -> bool:
        same = expected == observed
        if (
            not same
            and isinstance(expected, list)
            and isinstance(observed, list)
            and all(isinstance(x, str) for x in expected + observed)
        ):
            same = sorted(expected) == sorted(observed)
        return self.note(cid, same, expected=expected, observed=observed, **kw)

    def ident(self, cid: str, expected, observed, tol: float = 1e-9) -> None:
        a = self.acc.setdefault(
            cid,
            {
                "kind": "identity",
                "tol": tol,
                "n": 0,
                "max_abs_diff": 0.0,
                "worst": None,
            },
        )
        d = abs(float(expected) - float(observed))
        if not math.isfinite(d):
            d = float("inf")
        a["n"] += 1
        if d > a["max_abs_diff"]:
            a["max_abs_diff"] = d
            a["worst"] = {"expected": _py(expected), "observed": _py(observed)}

    def integral(self, cid: str, value: float) -> None:
        self.ident(cid, float(round(value)), value, 1e-6)

    def range(self, cid: str, lo: float, hi: float, value: float) -> None:
        a = self.acc.setdefault(
            cid,
            {
                "kind": "range",
                "lo": lo,
                "hi": hi,
                "n": 0,
                "min": float("inf"),
                "max": float("-inf"),
            },
        )
        v = float(value)
        a["n"] += 1
        a["min"] = min(a["min"], v)
        a["max"] = max(a["max"], v)

    def finalize(self) -> None:
        for cid, a in sorted(self.acc.items()):
            ok = (
                (a["min"] >= a["lo"] and a["max"] <= a["hi"])
                if a["kind"] == "range"
                else a["max_abs_diff"] <= a["tol"]
            )
            self.items.append({"id": cid, "ok": ok, **a})

    def failed(self) -> list[dict]:
        return [r for r in self.items if not r["ok"]]


def _py(v):
    if isinstance(v, dict):
        return {str(k): _py(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_py(x) for x in v]
    if isinstance(v, float):
        return v if math.isfinite(v) else str(v)
    return v


def mean(xs) -> float:
    xs = list(xs)
    return sum(xs) / len(xs)


def shift_day(day: str, k: int) -> str:
    return (dt.date.fromisoformat(day) + dt.timedelta(days=k)).isoformat()


def day_count(first: str, last: str) -> int:
    return (dt.date.fromisoformat(last) - dt.date.fromisoformat(first)).days + 1


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(path: Path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def holm(pvals) -> list[float]:
    """Exact step-down Holm-Bonferroni adjustment (monotone running maximum)."""
    m = len(pvals)
    out = [0.0] * m
    run = 0.0
    for rank, i in enumerate(sorted(range(m), key=lambda k: pvals[k])):
        run = max(run, (m - rank) * float(pvals[i]))
        out[i] = min(1.0, run)
    return out


def audit_seals(rdir: Path, A: Audit, out: dict) -> dict:
    lines = (rdir / "HASHES.txt").read_text(encoding="utf-8").splitlines()
    pat = re.compile(
        r"^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z)\s+([0-9a-f]{64})\s+(\S+)(.*)$"
    )
    entries = [pat.match(ln.strip()).groups() for ln in lines if pat.match(ln.strip())]
    latest: dict[str, tuple] = {}
    superseded: dict[str, int] = {}
    for ts, dig, name, note in entries:
        if name in latest:
            superseded[name] = superseded.get(name, 0) + 1
        latest[name] = (ts, dig, note.strip())
    A.exact("seals.hash_line_count", 18, len(entries))
    A.exact("seals.sealed_file_set", sorted(SEALED), sorted(latest))
    sealed_out: dict[str, dict] = {}
    for name in SEALED:
        path = rdir / name
        if not path.exists():
            A.note(f"seals.{name}.present", False)
            continue
        actual = sha256_file(path)
        ts, dig, note = latest.get(name, ("", "", ""))
        A.note(
            f"seals.{name}.latest_seal_matches_file",
            actual == dig,
            sealed=dig,
            actual=actual,
        )
        A.note(
            f"seals.{name}.pinned_digest",
            actual == PINNED_SEALS.get(name),
            pinned=PINNED_SEALS.get(name),
            actual=actual,
        )
        sealed_out[name] = {
            "sha256": actual,
            "seal_offset_seconds_after_plan": (
                int(
                    dt.datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ")
                    .replace(tzinfo=dt.UTC)
                    .timestamp()
                    - dt.datetime.strptime(latest["PLAN.txt"][0], "%Y-%m-%dT%H:%M:%SZ")
                    .replace(tzinfo=dt.UTC)
                    .timestamp()
                )
                if ts
                else None
            ),
            "seal_matches": actual == dig,
            "superseded_seals": superseded.get(name, 0),
            "seal_note": note,
        }
    out["sealed_files"] = sealed_out
    unsealed: dict[str, dict] = {}
    for name in ("HASHES.txt", "README.md", "CHANGELOG.md"):
        path = rdir / name
        if path.exists():
            dig = sha256_file(path)
            unsealed[name] = {
                "sha256": dig,
                "pinned_at_authoring": PINNED_UNSEALED.get(name),
                "unchanged_since_authoring": dig == PINNED_UNSEALED.get(name),
            }
    out["unsealed_files"] = unsealed
    out["unsealed_note"] = (
        "README.md, CHANGELOG.md and HASHES.txt carry no seal entry in HASHES.txt "
        "(HASHES.txt cannot seal itself); informational, not scored"
    )
    known = set(SEALED) | set(unsealed)
    out["unexpected_files"] = sorted(
        p.name for p in rdir.iterdir() if p.is_file() and p.name not in known
    )
    if set(latest) == set(SEALED):
        ts = {n: latest[n][0] for n in latest}
        A.note("seals.plan_seal_is_earliest", all(ts["PLAN.txt"] <= ts[n] for n in ts))
        A.note(
            "seals.programs_sealed_before_lock",
            all(ts[n] <= ts["val16.json"] for n in SEALED if n.endswith(".py")),
        )
        A.note(
            "seals.amendment_sealed_before_lock",
            ts["AMENDMENTS.txt"] <= ts["val16.json"],
        )
        chain = [
            "val16.json",
            "transfer16.json",
            "test16.json",
            "controls16.json",
            "info16-kernels.json",
        ]
        A.note(
            "seals.output_seal_order_is_strictly_increasing",
            all(ts[a] < ts[b] for a, b in itertools.pairwise(chain)),
        )
    return latest


def audit_archive_script(
    script: Path | None, rdir: Path, latest: dict, A: Audit, out: dict
) -> None:
    """Optional: compare the archived pre-lock validation script with the superseded val16.py seal."""
    if script is None:
        out["archived_pre_lock_script"] = "not supplied"
        return
    dig = sha256_file(script)
    cur = latest.get("val16.py", ("", "", ""))[1]
    pat = re.compile(
        r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z\s+([0-9a-f]{64})\s+val16\.py"
    )
    old = sorted(
        {
            m.group(1)
            for m in (
                pat.match(ln.strip())
                for ln in (rdir / "HASHES.txt").read_text(encoding="utf-8").splitlines()
            )
            if m
        }
        - {cur}
    )
    ok = dig in old
    A.note(
        "archive.pre_lock_script_matches_superseded_val16_seal",
        ok,
        sha256=dig,
        superseded_val16_seals=old,
    )
    a = script.read_text(encoding="utf-8").splitlines()
    b = (rdir / "val16.py").read_text(encoding="utf-8").splitlines()
    diff = [
        ln
        for ln in difflib.unified_diff(a, b, n=0)
        if ln[:1] in "+-" and ln[:3] not in ("+++", "---")
    ]
    out["archived_pre_lock_script"] = {
        "sha256": dig,
        "matches_superseded_val16_seal": ok,
        "lines_removed_versus_published_val16": sum(1 for ln in diff if ln[0] == "-"),
        "lines_added_versus_published_val16": sum(1 for ln in diff if ln[0] == "+"),
    }


def _first(regex: str, text: str):
    m = re.search(regex, text)
    return float(m.group(1)) if m else None


def audit_plan_code_static(rdir: Path, A: Audit, out: dict) -> None:
    plan = (rdir / "PLAN.txt").read_text(encoding="utf-8")
    code = (rdir / "tdnn16.py").read_text(encoding="utf-8")
    ctrl = (rdir / "controls16.py").read_text(encoding="utf-8")
    data = (rdir / "data16.py").read_text(encoding="utf-8")
    rows = []
    for name, snippet, expected, regex, scale in PLAN_CODE_CONSTANTS:
        m = re.search(regex, code)
        value = None
        if m:
            if isinstance(expected, tuple):
                value = tuple(int(x) for x in m.group(1).split(","))
            else:
                value = float(m.group(1)) * scale
                if float(expected).is_integer():
                    value = round(value)
        in_plan = snippet in plan
        rows.append(
            {
                "constant": name,
                "in_plan_text": in_plan,
                "code_value": value,
                "plan_value": expected,
                "match": bool(in_plan and value == expected),
            }
        )
        A.note(
            f"plan_code.{name}",
            bool(in_plan and value == expected),
            plan=expected,
            code=value,
        )
    out["plan_code_constants"] = rows
    block = re.search(r"passed_arch = bool\((.*?)\n\s*\)", ctrl, re.DOTALL)
    block = block.group(1) if block else ""
    thr = {
        "q1_bits_ceiling": _first(r'bits_vs_baserate"\] <= ([0-9.]+)', block),
        "span_qlike_ceiling_pct": _first(
            r'qlike_red_vs_baserate_pct"\] <= ([0-9.]+)', block
        ),
        "cond_auc_deviation": _first(r"- 0\.5\) <= ([0-9.]+)", block),
        "rvol_qlike_gated": "q2_rv" in block,
        "significance_alternative_in_code": bool(re.search(r"\bp_", block)),
        "plan_cond_auc_deviation": 0.05,
        "plan_bits_and_qlike": "non-positive",
        "plan_significance_alternative_text": "non-significant `p > 0.10`" in plan,
    }
    A.note(
        "plan_code.shuffled_control_thresholds_found",
        all(
            thr[k] is not None
            for k in ("q1_bits_ceiling", "span_qlike_ceiling_pct", "cond_auc_deviation")
        ),
    )
    out["shuffled_control_rule"] = thr
    out["static_counter_read_flags"] = {
        "summary_skip_in_every_head": bool(
            re.search(r"raw24 = self\.linear_skip\(s\) \+ self\.head\(feat\)", code)
        ),
        "summary_has_63_day_covariates": all(
            k in data for k in ('"ret_63d"', '"drawdown_63"', '"vol_63_rel"')
        ),
        "plan_strict_window_statement": "a `W`-day model never accesses data older than `t - W + 1`"
        in plan,
        "validation_penalty_unannualized": bool(
            re.search(
                r"obj = float\(mean_daily_g - 0\.5 \* \(max_log_dd\)\)",
                (rdir / "val16.py").read_text(encoding="utf-8"),
            )
        ),
        "p6_requires_estimate_positive": bool(
            re.search(
                r'p_adj < 0\.05 and e\["estimate"\] > 0\.0 and e\["extra_condition_met"\]',
                (rdir / "test16.py").read_text(encoding="utf-8"),
            )
        ),
        "p6_plan_text_non_inferior": "non-inferior cumulative log growth relative to its matched constant share"
        in plan,
        "shuffle_cumulative_residual_permutation": bool(
            re.search(
                r"y_span\[tr_base\] = torch\.exp\(\(store\.anchor_span\[tr_base\] \+ sp_res\)",
                code,
            )
        ),
        "shuffle_subwindow_direct_permutation": bool(
            re.search(r"y_sub_span\[tr_base\] = store\.y_sub_span\[perm\]", code)
        ),
        "terminal_censor_truncated_outcomes": "end_idx = n - 1" in data,
        "plan_tie_break_text": "same-day tie broken by larger peak absolute log excursion"
        in plan,
        "code_tie_break_first_index_only": bool(
            re.search(
                r"elif has_up and \(not has_dn or int\(up_hits\[0\]\) < int\(dn_hits\[0\]\)\)\):",
                data,
            )
        ),
        "stale_spike_clip_comment": "# Clip data errors (>30% single-session spike"
        in data,
    }


# ---------------------------------------------------------------------------
# Part 2: offline recalculation of the published Round 16 tables
# ---------------------------------------------------------------------------

WINDOWS = (21, 63, 126)
CAPITAL = 100000.0
GUARD_DAYS = 21
TRADING_DAYS_PER_YEAR = 252.0
CODE_SHUFFLE = {
    "q1_bits_ceiling": 0.02,
    "span_qlike_ceiling_pct": 3.0,
    "cond_auc_deviation": 0.07,
}
PLAN_SHUFFLE = {"cond_auc_deviation": 0.05}
TRANSFER_UNIVERSES = (
    ("five_major_coins", 5),
    ("global_98_markets", 98),
    ("binance_all_coins_including_delisted", 566),
)
PRIMARY_TRANSFER = {
    "P5a_Q4_binance_coins_auc_vs_har": (
        "P5a_binance_coins_zeroshot_vs_har",
        "binance_all_coins_including_delisted",
    ),
    "P5b_Q4_global_98_markets_auc_vs_har": (
        "P5b_global_98_markets_zeroshot_vs_har",
        "global_98_markets",
    ),
}


def composite(m: dict, model: str) -> float:
    """Pre-registered S_val = mean over H of [Q1 bits, Q2 QLIKE-reduction fraction, Q3 bits] / 3."""
    q1 = mean(
        m["q1"][h]["1p5_sigma"]["models"][model]["bits_vs_baserate"] for h in HKEYS
    )
    q2 = mean(
        0.5
        * (
            m["q2"][h]["peak_to_trough_log_span"]["models"][model][
                "qlike_red_vs_baserate_pct"
            ]
            + m["q2"][h]["realized_volatility"]["models"][model][
                "qlike_red_vs_baserate_pct"
            ]
        )
        for h in HKEYS
    )
    q3 = mean(m["q3"][h]["models"][model]["bits_3class_vs_baserate"] for h in HKEYS)
    return (q1 + q2 / 100.0 + q3) / 3.0


def audit_metric_tables(m: dict, A: Audit, tag: str, out: dict, cases: dict) -> None:
    """Q1/Q2/Q3 cross-model identities that hold for validation and holdout tables."""
    for hk in HKEYS:
        q1 = m["q1"][hk]
        A.exact(
            f"{tag}.cases.q2.{hk}",
            cases[hk],
            m["q2"][hk]["peak_to_trough_log_span"]["cases"],
        )
        A.exact(f"{tag}.cases.q3.{hk}", cases[hk], m["q3"][hk]["cases"])
        names = set(q1["1p5_sigma"]["models"])
        A.note(
            f"{tag}.q1.model_set.{hk}",
            names == {x for thr in THRESHOLDS for x in q1[thr]["models"]},
            n=len(names),
        )
        for thr in THRESHOLDS:
            blk = q1[thr]
            A.exact(f"{tag}.cases.q1.{hk}.{thr}", cases[hk], blk["cases"])
            A.range(f"{tag}.q1.event_rate.{hk}.{thr}", 0.0, 1.0, blk["event_rate"])
            models = blk["models"]
            har = models["HAR_LINEAR"]
            A.exact(f"{tag}.q1.har.bits_vs_har.{hk}.{thr}", 0.0, har["bits_vs_har"])
            A.exact(f"{tag}.q1.har.p_bits_vs_har.{hk}.{thr}", 0.5, har["p_bits_vs_har"])
            for name, rec in models.items():
                A.range(f"{tag}.q1.auc.{hk}.{thr}", 0.0, 1.0, rec["auc"])
                A.range(
                    f"{tag}.q1.p_bits_vs_har.{hk}.{thr}", 0.0, 1.0, rec["p_bits_vs_har"]
                )
                if name != "HAR_LINEAR":
                    A.ident(
                        f"{tag}.q1.bits_vs_har_eq_bits_vs_base_minus_har.{hk}.{thr}",
                        rec["bits_vs_har"],
                        rec["bits_vs_baserate"] - har["bits_vs_baserate"],
                    )
                lo, hi = rec["bits_vs_har_ci95"]
                A.note(
                    f"{tag}.q1.ci95_brackets_estimate.{hk}.{thr}.{name}",
                    lo <= rec["bits_vs_har"] <= hi and lo <= hi,
                    low=lo,
                    high=hi,
                    estimate=rec["bits_vs_har"],
                )
            tb = models["TRAILING_BASERATE"]
            A.exact(
                f"{tag}.q1.trailing.bits_vs_baserate.{hk}.{thr}",
                0.0,
                tb["bits_vs_baserate"],
            )
            A.exact(f"{tag}.q1.trailing.bss.{hk}.{thr}", 0.0, tb["bss_vs_baserate"])
            A.exact(
                f"{tag}.q1.trailing.bits_vs_har.{hk}.{thr}",
                -har["bits_vs_baserate"],
                tb["bits_vs_har"],
            )
        q2 = m["q2"][hk]
        for tkey, _short, _lk in TARGETS:
            models = q2[tkey]["models"]
            har, tb = models["HAR_LINEAR"], models["TRAILING_BASERATE"]
            ratios: dict = {}
            for name, rec in models.items():
                A.range(f"{tag}.q2.qlike.{hk}.{tkey}", 0.0, 1e6, rec["qlike"])
                A.range(
                    f"{tag}.q2.p_qlike_vs_har.{hk}.{tkey}",
                    0.0,
                    1.0,
                    rec["p_qlike_vs_har"],
                )
                A.range(f"{tag}.q2.mcs_p.{hk}.{tkey}", 0.0, 1.0, rec["mcs_p"])
                if name != "HAR_LINEAR":
                    A.ident(
                        f"{tag}.q2.qlike_red_vs_har_pct.{hk}.{tkey}",
                        rec["qlike_red_vs_har_pct"],
                        100.0 * (1.0 - rec["qlike"] / max(har["qlike"], 1e-12)),
                        1e-8,
                    )
                if name != "TRAILING_BASERATE":
                    A.ident(
                        f"{tag}.q2.qlike_red_vs_baserate_pct.{hk}.{tkey}",
                        rec["qlike_red_vs_baserate_pct"],
                        100.0 * (1.0 - rec["qlike"] / max(tb["qlike"], 1e-12)),
                        1e-8,
                    )
                for rkey in ("log_rmse", "level_rmse"):
                    ratios[(name, rkey)] = (
                        1.0 - rec[f"{rkey}_red_vs_har_pct"] / 100.0
                    ) / (1.0 - rec[f"{rkey}_red_vs_baserate_pct"] / 100.0)
            for rkey in ("log_rmse", "level_rmse"):
                vals = [v for (nm, k), v in ratios.items() if k == rkey]
                A.note(
                    f"{tag}.q2.rmse_ratio_baserate_over_har_consistent.{hk}.{tkey}.{rkey}",
                    max(vals) - min(vals) <= 1e-7,
                    spread=max(vals) - min(vals),
                )
        q3 = m["q3"][hk]
        models = q3["models"]
        cr = q3["class_rates"]
        A.ident(f"{tag}.q3.class_rates_sum_to_one.{hk}", 1.0, sum(cr.values()), 1e-12)
        A.ident(
            f"{tag}.q3.bounded_eq_one_minus_swing.{hk}",
            1.0 - cr["up_breakout"] - cr["down_drop"],
            cr["bounded"],
            1e-12,
        )
        A.range(
            f"{tag}.q3.whipsaw_both_hit_rate.{hk}",
            0.0,
            cr["up_breakout"] + cr["down_drop"],
            q3["whipsaw_both_hit_rate"],
        )
        for name, rec in models.items():
            A.ident(
                f"{tag}.q3.bits3_eq_magnitude_plus_direction.{hk}",
                rec["bits_3class_vs_baserate"],
                rec["bits_unsigned_magnitude"] + rec["bits_direction_total_contrib"],
                1e-12,
            )
            A.ident(
                f"{tag}.q3.bits_vs_har_eq_base_minus_har.{hk}",
                rec["bits_3class_vs_har"],
                rec["bits_3class_vs_baserate"]
                - models["HAR_LINEAR"]["bits_3class_vs_baserate"],
                1e-12,
            )
            pos_m, pos_d = (
                max(rec["bits_unsigned_magnitude"], 0.0),
                max(rec["bits_direction_total_contrib"], 0.0),
            )
            share = pos_m / max(pos_m + pos_d, 1e-9)
            A.ident(
                f"{tag}.q3.magnitude_share_of_positive_skill.{hk}",
                share,
                rec["magnitude_share_of_positive_skill"],
                1e-9,
            )
            for key in (
                "auc_up_vs_rest",
                "auc_down_vs_rest",
                "auc_up_vs_down_given_swing",
                "p_3class_vs_har",
                "p_direction_given_swing_positive",
            ):
                A.range(f"{tag}.q3.{key}.{hk}", 0.0, 1.0, rec[key])
        tb3 = models["TRAILING_BASERATE"]
        A.exact(
            f"{tag}.q3.trailing.all_zero.{hk}",
            0.0,
            sum(
                abs(tb3[k])
                for k in (
                    "bits_3class_vs_baserate",
                    "bits_unsigned_magnitude",
                    "bits_direction_given_swing",
                    "bits_direction_total_contrib",
                    "bss_3class",
                )
            ),
        )
    out.setdefault("metric_tables", {})[tag] = {
        "horizons": list(HKEYS),
        "cases_by_horizon": cases,
    }


def audit_portfolio_path(
    rec: dict, A: Audit, tag: str, capital: float = CAPITAL, guard: int = GUARD_DAYS
) -> None:
    days = int(rec["days"])
    A.ident(
        f"{tag}.terminal_eq_capital_times_exp_log_growth",
        capital * math.exp(rec["log_growth"]),
        rec["terminal_usd"],
        1e-6,
    )
    A.ident(
        f"{tag}.constant_share_terminal_eq_capital_times_exp_log_growth",
        capital * math.exp(rec["constant_share_log_growth"]),
        rec["constant_share_terminal_usd"],
        1e-6,
    )
    A.ident(
        f"{tag}.buy_and_hold_terminal_eq_capital_times_exp_log_growth",
        capital * math.exp(rec["buy_and_hold_log_growth"]),
        rec["buy_and_hold_terminal_usd"],
        1e-6,
    )
    years = max(days / TRADING_DAYS_PER_YEAR, 1e-6)
    A.ident(
        f"{tag}.cagr_identity",
        (rec["terminal_usd"] / capital) ** (1.0 / years) - 1.0,
        rec["cagr"],
        1e-12,
    )
    A.range(f"{tag}.max_drawdown", -1.0, 0.0, rec["max_drawdown"])
    A.range(f"{tag}.mean_drawdown", -1.0, 0.0, rec["mean_drawdown"])
    A.range(f"{tag}.mean_share", 0.0, 1.0, rec["mean_share"])
    A.note(
        f"{tag}.rebalances_within_days",
        0 <= rec["rebalances"] <= max(days - 1, 0),
        rebalances=rec["rebalances"],
        days=days,
    )
    A.note(
        f"{tag}.beats_constant_share_growth_flag",
        rec["beats_constant_share_growth"]
        == bool(rec["log_growth"] >= rec["constant_share_log_growth"] - 1e-12),
        log_growth=rec["log_growth"],
        constant=rec["constant_share_log_growth"],
    )
    for key in ("p_shift_terminal", "p_shift_max_drawdown", "p_shift_log_growth"):
        A.range(f"{tag}.{key}", 0.0, 1.0, rec[key])
        A.integral(
            f"{tag}.circular_shift_p_granularity.{key}",
            rec[key] * (days - 2 * guard + 2) - 1.0,
        )
    A.range(f"{tag}.shift_guard_offsets_positive", 1, 1e9, days - 2 * guard)
    A.note(
        f"{tag}.shifted_median_within_bounds",
        -1.0 <= rec["shifted_median_max_drawdown"] <= 0.0
        and rec["shifted_median_terminal_usd"] > 0.0,
    )


def audit_validation(v: dict, A: Audit, out: dict) -> dict:
    comp = v["composite_scores_all_candidates"]
    vm = v["validation_metrics"]
    neural = {f"{a}@W{w}" for a in ARCHS for w in WINDOWS} | {"DENSE_SUMMARY"}
    baselines = (
        "DENSE_SUMMARY",
        "HAR_LINEAR",
        "TRAILING_BASERATE",
        "EMPIRICAL_PERSISTENCE",
    )
    expected = neural | set(baselines)
    A.exact("val.candidate_set", sorted(expected), sorted(comp))
    recomputed = {name: composite(vm, name) for name in comp}
    for name in sorted(comp):
        A.ident("val.composite_S_val_recomputed", comp[name], recomputed[name])
    sel = v["architecture_window_selection"]
    A.exact("val.architecture_selection_keys", list(ARCHS), list(sel))
    locked: dict[str, int] = {}
    for arch in ARCHS:
        rec = sel[arch]
        by_w = {int(k[1:]): rec["scores_by_window"][k] for k in rec["scores_by_window"]}
        A.exact(f"val.window_keys.{arch}", list(WINDOWS), sorted(by_w))
        for w in WINDOWS:
            A.ident("val.scores_by_window_eq_composite", by_w[w], comp[f"{arch}@W{w}"])
        best = max(WINDOWS, key=lambda w: (by_w[w], -w))
        locked[arch] = best
        A.exact(f"val.locked_window_is_argmax.{arch}", best, rec["locked_window"])
        A.ident(
            f"val.best_composite_score.{arch}", by_w[best], rec["best_composite_score"]
        )
    A.exact(
        "val.locked_windows_per_architecture",
        locked,
        v["locked_windows_per_architecture"],
    )
    best_arch = max(
        ARCHS, key=lambda a: (recomputed[f"{a}@W{locked[a]}"], -ARCHS.index(a))
    )
    pc = v["locked_primary_candidate"]
    A.exact("val.primary_architecture_is_argmax", best_arch, pc["architecture"])
    A.exact("val.primary_window", locked[best_arch], pc["window"])
    A.exact("val.primary_label", f"{best_arch}@W{locked[best_arch]}", pc["label"])
    A.exact(
        "val.primary_is_classic_tdnn_w63",
        ("CLASSIC_TDNN", 63),
        (pc["architecture"], pc["window"]),
    )
    A.ident(
        "val.primary_composite_score",
        comp[pc["label"]],
        pc["validation_composite_score"],
    )
    bl = v["baseline_composite_scores"]
    A.exact("val.baseline_keys", sorted(baselines), sorted(bl))
    for b, val in bl.items():
        A.ident("val.baseline_composite_eq_candidate_composite", val, comp[b])
        A.ident(
            "val.primary_not_below_baseline",
            1.0,
            float(comp[pc["label"]] >= val - 1e-12),
        )
    A.exact("val.validation_years", [2016, 2017, 2018, 2019], v["validation_years"])
    A.exact("val.first_day", "2016-01-01", v["first_day"])
    A.exact(
        "val.last_day_is_cap_minus_H7", shift_day(VALIDATION_CAP, -7), v["last_day"]
    )
    A.exact(
        "val.validation_cases_equal_calendar_days",
        day_count(v["first_day"], v["last_day"]),
        v["validation_cases"],
    )
    A.exact("val.validation_cases_1454", 1454, v["validation_cases"])
    cases = {
        hk: day_count(v["first_day"], shift_day(VALIDATION_CAP, -HVALS[hk]))
        for hk in HKEYS
    }
    audit_metric_tables(vm, A, "val", out, cases)
    strat = v["locked_strategy_selection"]
    modes = strat["modes"]
    A.exact("val.strategy_modes", ["ASYM_SIZING", "RISK_GATE"], sorted(modes))
    objs = {}
    for mode, rec in modes.items():
        audit_portfolio_path(rec, A, f"val.strategy.{mode}")
        obj = rec["log_growth"] / max(1, rec["days"]) - 0.5 * abs(
            math.log1p(max(rec["max_drawdown"], -0.99))
        )
        objs[mode] = obj
        A.ident(
            "val.strategy.validation_objective_identity",
            obj,
            rec["validation_objective"],
        )
    best_mode = max(modes, key=lambda k: objs[k])
    A.exact(
        "val.strategy_locked_mode_is_argmax_objective",
        best_mode,
        strat["locked_strategy_mode"],
    )
    A.exact(
        "val.strategy_locked_mode_is_asym_sizing",
        "ASYM_SIZING",
        strat["locked_strategy_mode"],
    )
    A.range("val.strategy.trading_days", 990, 1010, modes[best_mode]["days"])
    A.exact(
        "val.strategy_days_equal_across_modes",
        True,
        len({r["days"] for r in modes.values()}) == 1,
    )
    logs = v["fit_logs"]
    A.exact("val.fit_log_labels", sorted(neural), sorted(logs))
    for label, rows in logs.items():
        arch, w = (
            label.split("@W") if "@W" in label else (label, str(rows[0]["window"]))
        )
        A.exact(
            f"val.fit_log_arch.{label}",
            True,
            all(r["arch"] == arch and r["window"] == int(w) for r in rows),
        )
        A.exact(
            f"val.fit_log_years.{label}",
            v["validation_years"],
            [r["year"] for r in rows],
        )
        A.exact(
            f"val.fit_log_members.{label}",
            True,
            all(
                len(r["best_steps"]) == 5
                and r["zero_step_share"] == r["best_steps"].count(0) / 5
                for r in rows
            ),
        )
        A.exact(
            f"val.fit_log_steps_multiples_of_25.{label}",
            True,
            all(s % 25 == 0 and s <= 600 for r in rows for s in r["best_steps"]),
        )
        A.exact(
            f"val.fit_log_parameters_constant.{label}",
            True,
            len({r["parameters_per_member"] for r in rows}) == 1,
        )
        A.exact(
            f"val.fit_log_train_rows_increasing.{label}",
            True,
            all(a["train_rows"] < b["train_rows"] for a, b in itertools.pairwise(rows)),
        )
    keys = (
        "days",
        "mean_share",
        "rebalances",
        "terminal_usd",
        "cagr",
        "log_growth",
        "max_drawdown",
        "buy_and_hold_terminal_usd",
        "buy_and_hold_max_drawdown",
        "p_shift_terminal",
        "p_shift_max_drawdown",
    )
    out["validation"] = {
        "cases": v["validation_cases"],
        "first_day": v["first_day"],
        "last_day": v["last_day"],
        "cases_by_horizon": cases,
        "composite_S_val_recomputed": dict(sorted(recomputed.items())),
        "locked_windows": locked,
        "primary": pc["label"],
        "primary_S_val": pc["validation_composite_score"],
        "baseline_S_val": bl,
        "strategy_objective": objs,
        "locked_strategy_mode": strat["locked_strategy_mode"],
        "strategy_modes": {k: {kk: r[kk] for kk in keys} for k, r in modes.items()},
    }
    return locked


def audit_holdout(
    t: dict, v: dict, tr: dict, A: Audit, out: dict, locked: dict
) -> dict:
    A.exact("test.stage", "holdout_2020_2026", t["stage"])
    A.exact("test.holdout_years", list(range(2020, 2027)), t["holdout_years"])
    A.exact("test.first_day", HOLDOUT_START, t["first_day"])
    A.exact(
        "test.last_day_is_data_end_minus_H7",
        shift_day(LAST_DAILY_DAY, -7),
        t["last_day"],
    )
    A.exact(
        "test.holdout_cases_equal_calendar_days",
        day_count(t["first_day"], t["last_day"]),
        t["holdout_cases"],
    )
    A.exact(
        "test.locked_primary_architecture",
        v["locked_primary_candidate"]["architecture"],
        t["locked_primary_architecture"],
    )
    A.exact(
        "test.locked_primary_window",
        v["locked_primary_candidate"]["window"],
        t["locked_primary_window"],
    )
    A.exact(
        "test.locked_windows_per_architecture",
        locked,
        t["locked_windows_per_architecture"],
    )
    A.exact(
        "test.locked_strategy_mode",
        v["locked_strategy_selection"]["locked_strategy_mode"],
        t["locked_strategy_mode"],
    )
    A.exact(
        "transfer.locked_primary",
        (t["locked_primary_architecture"], t["locked_primary_window"]),
        (tr["locked_primary_architecture"], tr["locked_primary_window"]),
    )
    A.exact(
        "transfer.locked_windows_per_architecture",
        locked,
        tr["locked_windows_per_architecture"],
    )
    A.exact(
        "transfer.locked_strategy_mode",
        t["locked_strategy_mode"],
        tr["locked_strategy_mode"],
    )
    cases = {
        hk: day_count(t["first_day"], shift_day(LAST_DAILY_DAY, -HVALS[hk]))
        for hk in HKEYS
    }
    audit_metric_tables(t["metrics"], A, "test", out, cases)
    ht = t["hypothesis_tests"]
    tests = ht["primary_tests"]
    m = t["metrics"]
    arch = t["locked_primary_architecture"]
    q1 = m["q1"]["H30"]["1p5_sigma"]["models"][arch]
    span = m["q2"]["H30"]["peak_to_trough_log_span"]["models"][arch]
    rv = m["q2"]["H30"]["realized_volatility"]["models"][arch]
    q3 = m["q3"]["H30"]["models"][arch]
    A.exact(
        "test.primary_ids",
        list(PRIMARY_IDS),
        [e["id"] for e in tests],
    )
    A.note(
        "test.primary_ids_in_preregistered_order",
        [e["id"] for e in tests] == list(PRIMARY_IDS),
    )
    A.exact("test.primary_family_size", 7, ht["primary_family_size"])
    by_id = {e["id"]: e for e in tests}
    e = by_id["P1_Q1_large_swing_H30_bits_vs_har"]
    A.ident("test.P1.estimate", q1["bits_vs_har"], e["estimate"])
    A.ident("test.P1.raw_p", q1["p_bits_vs_har"], e["raw_p"])
    A.ident("test.P1.locked_auc", q1["auc"], e["locked_auc"])
    A.ident(
        "test.P1.har_auc",
        m["q1"]["H30"]["1p5_sigma"]["models"]["HAR_LINEAR"]["auc"],
        e["har_auc"],
    )
    e = by_id["P2_Q2a_span_H30_qlike_vs_har"]
    A.ident("test.P2.estimate", span["qlike_red_vs_har_pct"], e["estimate"])
    A.ident("test.P2.raw_p", span["p_qlike_vs_har"], e["raw_p"])
    e = by_id["P3_Q2b_rvol_H30_qlike_vs_har"]
    A.ident("test.P3.estimate", rv["qlike_red_vs_har_pct"], e["estimate"])
    A.ident("test.P3.raw_p", rv["p_qlike_vs_har"], e["raw_p"])
    e = by_id["P4_Q3_cond_direction_H30_bits"]
    A.ident("test.P4.estimate", q3["bits_direction_given_swing"], e["estimate"])
    A.ident("test.P4.cond_auc", q3["auc_up_vs_down_given_swing"], e["cond_auc"])
    A.ident("test.P4.raw_p", q3["p_direction_given_swing_positive"], e["raw_p"])
    pt = tr["primary_tests_q4_transfer"]
    for pid, (tkey, uni) in PRIMARY_TRANSFER.items():
        e, src = by_id[pid], pt[tkey]
        cm, hm = tr[uni]["models"]["CLASSIC_TDNN"], tr[uni]["models"]["HAR_LINEAR"]
        tag = pid[:3]
        A.ident(f"test.{tag}.tdnn_auc", cm["auc"], e["locked_auc"])
        A.ident(f"test.{tag}.har_auc", hm["auc"], e["har_auc"])
        A.ident(
            f"test.{tag}.estimate_eq_auc_delta", cm["auc"] - hm["auc"], e["estimate"]
        )
        A.ident(f"test.{tag}.estimate_eq_transfer_gain", src["auc_gain"], e["estimate"])
        A.ident(
            f"test.{tag}.transfer_gain_eq_auc_delta",
            cm["auc"] - hm["auc"],
            src["auc_gain"],
        )
        A.ident(f"test.{tag}.transfer_tdnn_auc", src["locked_tdnn_auc"], cm["auc"])
        A.ident(f"test.{tag}.transfer_har_auc", src["har_linear_auc"], hm["auc"])
        A.ident(f"test.{tag}.raw_p", src["p_one_sided"], e["raw_p"])
        A.ident(f"test.{tag}.raw_p_eq_models_p", cm["p_vs_har_one_sided"], e["raw_p"])
        A.ident(
            f"test.{tag}.models_gain_eq_auc_delta",
            cm["gain_vs_har"],
            cm["auc"] - hm["auc"],
        )
    st = t["strategy_q4"]
    prim = st["strategies_lag1"][st["locked_primary_key_tbill"]]
    e = by_id["P6_Q4_btc_strategy_drawdown_and_growth"]
    A.ident(
        "test.P6.estimate_eq_drawdown_minus_constant_share",
        prim["max_drawdown"] - prim["constant_share_max_drawdown"],
        e["estimate"],
    )
    A.ident(
        "test.P6.raw_p_eq_p_shift_max_drawdown",
        prim["p_shift_max_drawdown"],
        e["raw_p"],
    )
    A.ident("test.P6.max_drawdown", prim["max_drawdown"], e["max_drawdown"])
    A.ident("test.P6.terminal_usd", prim["terminal_usd"], e["terminal_usd"])
    A.ident(
        "test.P6.constant_share_terminal_usd",
        prim["constant_share_terminal_usd"],
        e["constant_share_terminal_usd"],
    )
    A.exact(
        "test.P6.extra_condition_eq_beats_constant_share",
        prim["beats_constant_share_growth"],
        e["extra_condition_met"],
    )
    adj = holm([x["raw_p"] for x in tests])
    for x, p_adj in zip(tests, adj):
        A.ident("test.primary.holm_p_recomputed", p_adj, x["holm_p"], 1e-12)
        A.exact(
            "test.primary.passed_rule",
            bool(p_adj < 0.05 and x["estimate"] > 0.0 and x["extra_condition_met"]),
            x["passed_alpha_0p05"],
        )
        A.range("test.primary.raw_p", 0.0, 1.0, x["raw_p"])
    A.exact("test.primary_passed_count", 0, ht["primary_passed_count"])
    A.exact(
        "test.primary_passed_count_recomputed",
        0,
        sum(1 for x in tests if x["passed_alpha_0p05"]),
    )
    grid = ht["full_architecture_horizon_grids"]
    gspec = {
        "Q1_1p5sigma_bits_vs_har_15tests": lambda hk, a: (
            m["q1"][hk]["1p5_sigma"]["models"][a]["bits_vs_har"],
            m["q1"][hk]["1p5_sigma"]["models"][a]["p_bits_vs_har"],
        ),
        "Q2_span_qlike_vs_har_15tests": lambda hk, a: (
            m["q2"][hk]["peak_to_trough_log_span"]["models"][a]["qlike_red_vs_har_pct"],
            m["q2"][hk]["peak_to_trough_log_span"]["models"][a]["p_qlike_vs_har"],
        ),
        "Q2_rvol_qlike_vs_har_15tests": lambda hk, a: (
            m["q2"][hk]["realized_volatility"]["models"][a]["qlike_red_vs_har_pct"],
            m["q2"][hk]["realized_volatility"]["models"][a]["p_qlike_vs_har"],
        ),
        "Q3_cond_direction_bits_15tests": lambda hk, a: (
            m["q3"][hk]["models"][a]["bits_direction_given_swing"],
            m["q3"][hk]["models"][a]["p_direction_given_swing_positive"],
        ),
    }
    A.exact("test.grid_names", sorted(gspec), sorted(grid))
    sig_counts = {}
    for gname, getter in gspec.items():
        rows = grid[gname]
        A.exact(f"test.grid.{gname}.length", 15, len(rows))
        A.exact(
            f"test.grid.{gname}.cells",
            sorted((a, hk) for a in ARCHS for hk in HKEYS),
            sorted((r["architecture"], r["horizon"]) for r in rows),
        )
        g_adj = holm([r["raw_p"] for r in rows])
        for r, pa in zip(rows, g_adj):
            est, p_raw = getter(r["horizon"], r["architecture"])
            A.ident(f"test.grid.{gname}.estimate", est, r["estimate"])
            A.ident(f"test.grid.{gname}.raw_p", p_raw, r["raw_p"])
            A.ident(f"test.grid.{gname}.holm_p", pa, r["holm_p"], 1e-12)
            A.exact(
                f"test.grid.{gname}.significant_rule",
                bool(pa < 0.05 and r["estimate"] > 0.0),
                r["significant_0p05"],
            )
        sig_counts[gname] = sum(1 for r in rows if r["significant_0p05"])
    sens = t["locked_architecture_window_sensitivity"]
    A.exact("test.sensitivity_windows", ["W21", "W126", "W63"], sorted(sens))
    w = sens[f"W{t['locked_primary_window']}"]
    sens_gap = {
        "q1_H30_auc": {"main_metrics": q1["auc"], "sensitivity_W63": w["q1_H30_auc"]},
        "q2_H30_span_qlike_red_vs_har_pct": {
            "main_metrics": span["qlike_red_vs_har_pct"],
            "sensitivity_W63": w["q2_H30_span_qlike_red_vs_har_pct"],
        },
        "q2_H30_rvol_qlike_red_vs_har_pct": {
            "main_metrics": rv["qlike_red_vs_har_pct"],
            "sensitivity_W63": w["q2_H30_rvol_qlike_red_vs_har_pct"],
        },
        "q3_H30_cond_dir_auc": {
            "main_metrics": q3["auc_up_vs_down_given_swing"],
            "sensitivity_W63": w["q3_H30_cond_dir_auc"],
        },
    }
    sens_match = {
        k: abs(x["main_metrics"] - x["sensitivity_W63"]) <= 1e-9
        for k, x in sens_gap.items()
    }
    A.note(
        "test.sensitivity_locked_window_vs_main_metrics_documented",
        len(sens_match) == 4,
        match=sens_match,
    )
    s2s = t["seq2seq_subwindow_profile_metrics"]
    A.exact("test.seq2seq_profile_cases", cases["H30"], s2s["cases"])
    A.exact(
        "test.seq2seq_profile_subwindows",
        ["subwindow_1_days_1_7", "subwindow_2_days_8_14", "subwindow_3_days_15_30"],
        sorted(s2s["subwindows"]),
    )
    for rec in s2s["subwindows"].values():
        for key, val in rec.items():
            lo, hi = (
                (0.0, 1.0) if ("rate" in key or key.startswith("auc")) else (-1e9, 1e9)
            )
            A.range(f"test.seq2seq_profile.{key}", lo, hi, val)
    ohlc = t["bitcoin_ohlc_high_low_span_qlike_red_vs_har_H30_pct"]
    A.exact("test.ohlc_diag.har_zero", 0.0, ohlc["HAR_LINEAR"])
    A.note("test.ohlc_diag.locked_negative", ohlc[arch] < 0.0, value=ohlc[arch])
    for label, blk in t["subperiod_stability"].items():
        A.exact(
            f"test.subperiod.models.{label}",
            list(MODELS),
            sorted(blk),
        )
        for rec in blk.values():
            A.range(f"test.subperiod.q1_H30_auc.{label}", 0.0, 1.0, rec["q1_H30_auc"])
            A.range(
                f"test.subperiod.q3_H30_cond_dir_auc.{label}",
                0.0,
                1.0,
                rec["q3_H30_cond_dir_auc"],
            )
    A.exact("test.strategy.period_start", STRATEGY_START, st["period_start"])
    A.exact("test.strategy.period_end", STRATEGY_END, st["period_end"])
    A.exact("test.strategy.start_capital", CAPITAL, st["start_capital_usd"])
    A.exact(
        "test.strategy.locked_keys",
        (
            f"{arch}|{t['locked_strategy_mode']}|TBILL",
            f"{arch}|{t['locked_strategy_mode']}|MSCI",
        ),
        (st["locked_primary_key_tbill"], st["locked_primary_key_msci"]),
    )
    strategies = st["strategies_lag1"]
    strat_models = (*ARCHS, "DENSE_SUMMARY", "HAR_LINEAR")
    expected_keys = {
        f"{a}|{md}|{sf}"
        for a in strat_models
        for md in ("RISK_GATE", "ASYM_SIZING")
        for sf in ("TBILL", "MSCI")
    }
    A.exact("test.strategy.key_set", sorted(expected_keys), sorted(strategies))
    for key, rec in strategies.items():
        audit_portfolio_path(rec, A, f"test.strategy.{key}")
        A.exact(
            f"test.strategy.days_eq_trading_days.{key}", st["trading_days"], rec["days"]
        )
    for a in strat_models:
        for md in ("RISK_GATE", "ASYM_SIZING"):
            k_t, k_m = f"{a}|{md}|TBILL", f"{a}|{md}|MSCI"
            A.ident(
                f"test.strategy.same_share_across_safe_assets.{a}.{md}",
                strategies[k_t]["mean_share"],
                strategies[k_m]["mean_share"],
                0.0,
            )
            A.exact(
                f"test.strategy.same_rebalances_across_safe_assets.{a}.{md}",
                strategies[k_t]["rebalances"],
                strategies[k_m]["rebalances"],
            )
    delays = st["execution_delay_0_to_5_days"]
    A.exact(
        "test.strategy.delay_models", ["CLASSIC_TDNN", "HAR_LINEAR"], sorted(delays)
    )
    for a, lags in delays.items():
        A.exact(
            f"test.strategy.delay_lags.{a}",
            [f"lag_{i}" for i in range(6)],
            sorted(lags),
        )
        lag1, ref = lags["lag_1"], strategies[f"{a}|{t['locked_strategy_mode']}|TBILL"]
        A.ident(
            f"test.strategy.lag1_row_eq_strategy_row.{a}",
            ref["terminal_usd"],
            lag1["vs_tbill_terminal_usd"],
        )
        A.ident(
            f"test.strategy.lag1_row_eq_strategy_row_drawdown.{a}",
            ref["max_drawdown"],
            lag1["vs_tbill_max_drawdown"],
        )
        A.ident(
            f"test.strategy.lag1_row_eq_strategy_row_p.{a}",
            ref["p_shift_max_drawdown"],
            lag1["vs_tbill_p_shift_drawdown"],
        )
    A.range("test.strategy.trading_days_plausible", 1700, 1800, st["trading_days"])
    A.exact(
        "test.strategy.calendar_span",
        2548,
        day_count(st["period_start"], st["period_end"]),
    )
    locked_term = prim["terminal_usd"]
    har_term = strategies[f"HAR_LINEAR|{t['locked_strategy_mode']}|TBILL"][
        "terminal_usd"
    ]
    best_term = max(
        r["terminal_usd"] for k, r in strategies.items() if k.endswith("|TBILL")
    )
    A.note(
        "test.strategy.locked_primary_terminal_below_har_linear_same_mode",
        locked_term < har_term,
        locked=locked_term,
        har_linear=har_term,
    )
    A.note(
        "test.strategy.locked_primary_terminal_below_buy_and_hold",
        locked_term < prim["buy_and_hold_terminal_usd"],
        locked=locked_term,
        buy_and_hold=prim["buy_and_hold_terminal_usd"],
    )
    A.note(
        "test.strategy.locked_primary_is_not_best_terminal",
        locked_term < best_term,
        locked=locked_term,
        best=best_term,
    )
    out["holdout"] = {
        "cases": t["holdout_cases"],
        "first_day": t["first_day"],
        "last_day": t["last_day"],
        "cases_by_horizon": cases,
        "primary_tests": [
            {
                k: x[k]
                for k in (
                    "id",
                    "estimate",
                    "raw_p",
                    "holm_p",
                    "extra_condition_met",
                    "passed_alpha_0p05",
                )
            }
            for x in tests
        ],
        "holm_adjusted_recomputed": adj,
        "primary_passed_count": ht["primary_passed_count"],
        "grid_significant_counts": sig_counts,
        "sensitivity": {k: sens[k] for k in sorted(sens)},
        "locked_primary_strategy_tbill": {
            k: prim[k]
            for k in (
                "days",
                "mean_share",
                "rebalances",
                "terminal_usd",
                "log_growth",
                "cagr",
                "max_drawdown",
                "constant_share_terminal_usd",
                "constant_share_max_drawdown",
                "buy_and_hold_terminal_usd",
                "buy_and_hold_max_drawdown",
                "p_shift_max_drawdown",
                "p_shift_terminal",
                "beats_constant_share_growth",
            )
        },
        "sensitivity_locked_window_vs_main_metrics": sens_gap,
        "sensitivity_matches_main_metrics": all(sens_match.values()),
        "har_linear_same_mode_tbill_terminal_usd": har_term,
        "best_tbill_terminal_usd": best_term,
        "ohlc_high_low_span_qlike_red_vs_har_H30_pct": ohlc,
        "whipsaw_both_hit_rate": {
            hk: m["q3"][hk]["whipsaw_both_hit_rate"] for hk in HKEYS
        },
        "locked_bits_3class_vs_har": q3["bits_3class_vs_har"],
        "locked_cond_auc": q3["auc_up_vs_down_given_swing"],
        "har_linear_cond_auc": m["q3"]["H30"]["models"]["HAR_LINEAR"][
            "auc_up_vs_down_given_swing"
        ],
    }
    return by_id


def audit_text_report(txt: str, t: dict, A: Audit, out: dict) -> None:
    """Regenerate every data-bearing line of test16.txt from test16.json and compare it verbatim."""
    lines = [ln for ln in txt.splitlines() if ln.strip()]
    m = t["metrics"]
    lm = t["locked_strategy_mode"]
    expected = [
        f"Round 16 Holdout Report (2020-2026) \u2014 Locked Primary: {t['locked_primary_architecture']} (W={t['locked_primary_window']}), Strategy: {lm}",
        f"Holdout UTC days: {t['holdout_cases']} ({t['first_day']} .. {t['last_day']}), Locked windows: {t['locked_windows_per_architecture']}",
    ]
    for x in t["hypothesis_tests"]["primary_tests"]:
        verdict = "PASS" if x["passed_alpha_0p05"] else "FAIL"
        expected.append(
            f"  [{verdict}] {x['id']:38s} est={x['estimate']:+8.4f}  raw_p={x['raw_p']:.4f}  holm_p={x['holm_p']:.4f}"
        )
    for hk in HKEYS:
        blk = m["q1"][hk]["1p5_sigma"]
        expected.append(
            f"  {hk} (cases={blk['cases']}, event_rate={blk['event_rate']:.3f}):"
        )
        for name in MODELS:
            md = blk["models"][name]
            expected.append(
                f"    {name:26s} AUC={md['auc']:.4f}  BSS={md['bss_vs_baserate']:+.4f}  "
                f"bits_vs_base={md['bits_vs_baserate']:+.4f}  bits_vs_HAR={md['bits_vs_har']:+.4f} (p={md['p_bits_vs_har']:.4f})"
            )
        expected.append(f"  {hk}:")
        for name in MODELS:
            sp = m["q2"][hk]["peak_to_trough_log_span"]["models"][name]
            rv = m["q2"][hk]["realized_volatility"]["models"][name]
            expected.append(
                f"    {name:26s} Span QLIKE={sp['qlike']:.4f} ({sp['qlike_red_vs_har_pct']:+6.2f}% vs HAR, p={sp['p_qlike_vs_har']:.4f}, "
                f"logRMSE {sp['log_rmse_red_vs_har_pct']:+5.2f}%) | RV5 QLIKE={rv['qlike']:.4f} ({rv['qlike_red_vs_har_pct']:+6.2f}% vs HAR, "
                f"p={rv['p_qlike_vs_har']:.4f}, MCS={rv['mcs_p']:.3f})"
            )
        blk = m["q3"][hk]
        cr = blk["class_rates"]
        expected.append(
            f"  {hk} (bounded={cr['bounded']:.3f}, up={cr['up_breakout']:.3f}, down={cr['down_drop']:.3f}, "
            f"whipsaw={blk['whipsaw_both_hit_rate']:.3f}):"
        )
        for name in MODELS:
            md = blk["models"][name]
            expected.append(
                f"    {name:26s} 3cls_bits={md['bits_3class_vs_baserate']:+.4f} = mag_bits({md['bits_unsigned_magnitude']:+.4f}) "
                f"+ P(sw)*dir_bits({md['bits_direction_total_contrib']:+.4f}) | AUC(Up|Sw)={md['auc_up_vs_down_given_swing']:.4f} "
                f"(p_dir={md['p_direction_given_swing_positive']:.4f})"
            )
    st = t["strategy_q4"]
    ref = st["strategies_lag1"][st["locked_primary_key_tbill"]]
    expected.append(
        f"  Buy-and-Hold BTC: terminal=${ref['buy_and_hold_terminal_usd']:,.0f}, max_drawdown={ref['buy_and_hold_max_drawdown']:.1%}"
    )
    for name in (*ARCHS, "DENSE_SUMMARY", "HAR_LINEAR"):
        for safe in ("TBILL", "MSCI"):
            rec = st["strategies_lag1"][f"{name}|{lm}|{safe}"]
            expected.append(
                f"    {name:26s} | {lm:11s} | {safe:5s}: share={rec['mean_share']:.2f} trades={rec['rebalances']:3d} "
                f"end=${rec['terminal_usd']:10,.0f} (const=${rec['constant_share_terminal_usd']:10,.0f}) "
                f"maxDD={rec['max_drawdown']:.1%} (const={rec['constant_share_max_drawdown']:.1%}, "
                f"p_shift_DD={rec['p_shift_max_drawdown']:.4f}, p_shift_end={rec['p_shift_terminal']:.4f})"
            )
    missing = [ln for ln in expected if ln not in lines]
    A.note(
        "text.data_lines_regenerated_all_present",
        not missing,
        rebuilt=len(expected),
        missing=missing[:5],
    )
    A.exact(
        "text.data_line_count", len(expected), sum(1 for ln in lines if ln in expected)
    )
    A.exact(
        "text.fail_verdicts", 7, sum(1 for ln in lines if ln.startswith("  [FAIL] "))
    )
    A.exact(
        "text.pass_verdicts", 0, sum(1 for ln in lines if ln.startswith("  [PASS] "))
    )
    A.note(
        "text.locked_primary_in_title",
        "Locked Primary: CLASSIC_TDNN (W=63), Strategy: ASYM_SIZING" in txt,
    )
    out["text_report"] = {
        "data_lines_rebuilt": len(expected),
        "data_lines_matched": len(expected) - len(missing),
        "headline": {
            "primary_passed": "0/7",
            "locked_primary": "CLASSIC_TDNN (W=63)",
            "strategy": lm,
            "locked_terminal_usd_tbill": ref["terminal_usd"],
            "buy_and_hold_terminal_usd": ref["buy_and_hold_terminal_usd"],
        },
    }


def audit_transfer(tr: dict, by_id: dict, A: Audit, out: dict) -> None:
    A.exact("transfer.stage", "cross_asset_transfer_2020_2026", tr["stage"])
    deltas = {}
    for uni, n_assets in TRANSFER_UNIVERSES:
        blk = tr[uni]
        models = blk["models"]
        A.exact(f"transfer.{uni}.scored_assets", n_assets, blk["scored_assets"])
        A.note(
            f"transfer.{uni}.per_asset_sample_count_le_assets",
            blk["per_asset_auc_sample_count"] <= blk["scored_assets"],
            sample_count=blk["per_asset_auc_sample_count"],
            scored_assets=blk["scored_assets"],
        )
        A.note(
            f"transfer.{uni}.total_cases_positive",
            blk["total_cases"] > 0,
            total_cases=blk["total_cases"],
        )
        if blk["breakdowns"]:
            A.exact(
                f"transfer.{uni}.breakdown_cases_sum_to_total",
                blk["total_cases"],
                sum(b["cases"] for b in blk["breakdowns"].values()),
            )
        har = models["HAR_LINEAR"]
        A.exact(f"transfer.{uni}.har.gain_vs_har_zero", 0.0, har["gain_vs_har"])
        A.exact(f"transfer.{uni}.har.p_vs_har", 0.5, har["p_vs_har_one_sided"])
        for name, rec in models.items():
            A.ident(
                f"transfer.{uni}.gain_vs_har_eq_auc_minus_har_auc",
                rec["auc"] - har["auc"],
                rec["gain_vs_har"],
            )
            A.note(
                f"transfer.{uni}.ci95_brackets_auc.{name}",
                rec["ci95_low"] <= rec["auc"] <= rec["ci95_high"]
                and rec["ci95_low"] <= rec["ci95_high"],
            )
            A.range(f"transfer.{uni}.auc", 0.0, 1.0, rec["auc"])
            A.range(f"transfer.{uni}.p_vs_har", 0.0, 1.0, rec["p_vs_har_one_sided"])
        med = blk["median_within_asset_auc"]
        A.note(
            f"transfer.{uni}.median_within_asset_auc_below_har",
            med["CLASSIC_TDNN"] < med["HAR_LINEAR"],
            classic=med["CLASSIC_TDNN"],
            har=med["HAR_LINEAR"],
        )
        for prec in blk["protection"].values():
            A.range(
                f"transfer.{uni}.protection.mean_share", 0.0, 1.0, prec["mean_share"]
            )
            A.range(
                f"transfer.{uni}.protection.share_smaller_drawdown",
                0.0,
                1.0,
                prec["share_smaller_drawdown_than_constant"],
            )
            A.range(
                f"transfer.{uni}.protection.share_higher_growth",
                0.0,
                1.0,
                prec["share_higher_growth_than_constant"],
            )
        deltas[uni] = {
            "CLASSIC_TDNN_auc": models["CLASSIC_TDNN"]["auc"],
            "HAR_LINEAR_auc": har["auc"],
            "delta": models["CLASSIC_TDNN"]["auc"] - har["auc"],
            "p_one_sided": models["CLASSIC_TDNN"]["p_vs_har_one_sided"],
            "scored_assets": blk["scored_assets"],
            "total_cases": blk["total_cases"],
            "per_asset_auc_sample_count": blk["per_asset_auc_sample_count"],
            "domain_refit": {
                k: models[k]["auc"] for k in models if k.startswith("DOMAIN_")
            },
            "breakdowns": {
                k: {"cases": b["cases"], "event_rate": b.get("event_rate")}
                for k, b in blk["breakdowns"].items()
            },
            "median_within_asset_auc": med,
        }
    p5a = deltas["binance_all_coins_including_delisted"]["delta"]
    p5b = deltas["global_98_markets"]["delta"]
    A.ident(
        "transfer.P5a_agrees_with_test16",
        p5a,
        by_id["P5a_Q4_binance_coins_auc_vs_har"]["estimate"],
    )
    A.ident(
        "transfer.P5b_agrees_with_test16",
        p5b,
        by_id["P5b_Q4_global_98_markets_auc_vs_har"]["estimate"],
    )
    A.exact(
        "transfer.universe_keys",
        [
            "binance_16_hourly_with_2018_delistings",
            "binance_all_coins_including_delisted",
            "five_major_coins",
            "global_98_markets",
            "primary_tests_q4_transfer",
            "locked_primary_architecture",
            "locked_primary_window",
            "locked_windows_per_architecture",
            "locked_strategy_mode",
            "stage",
        ],
        sorted(k for k in tr if k != "elapsed_seconds"),
    )
    meta = tr["binance_all_coins_including_delisted"].get("universe_metadata", {})
    if meta:
        A.exact(
            "transfer.binance.eligible_eq_delisted_plus_active",
            meta["delisted_or_ended_histories"] + meta["active_histories"],
            meta["eligible_histories"],
        )
        unaccounted = (
            meta["raw_pairs"]
            - meta["excluded_pairs"]
            - meta["eligible_histories"]
            - meta.get("split_relisting_segments", 0)
        )
        A.note(
            "transfer.binance.raw_pairs_reconcile_reported",
            unaccounted >= 0,
            raw_pairs=meta["raw_pairs"],
            excluded=meta["excluded_pairs"],
            eligible=meta["eligible_histories"],
            split=meta.get("split_relisting_segments", 0),
            unaccounted=unaccounted,
        )
    out["transfer"] = {
        "classic_tdnn_minus_har_linear": deltas,
        "P5a_delta": p5a,
        "P5b_delta": p5b,
        "binance_universe_metadata": meta,
        "five_major_breakdowns_empty": tr["five_major_coins"]["breakdowns"] == {},
    }


def audit_controls(c: dict, t: dict, A: Audit, out: dict) -> None:
    A.exact("controls.stage", "mandatory_controls_round_16", c["stage"])
    A.exact(
        "controls.top_level_controls",
        [
            "holm_bonferroni_audit",
            "shuffled_outcome_check",
            "truncation_2022_no_lookahead_check",
        ],
        sorted(k for k in c if not k.startswith(("stage", "elapsed", "all_"))),
    )
    tr = c["truncation_2022_no_lookahead_check"]
    A.exact("controls.truncation.cutoff_day", "2022-12-31", tr["cutoff_day"])
    A.exact(
        "controls.truncation.tested_refit_years",
        [2020, 2021, 2022],
        tr["tested_refit_years"],
    )
    A.exact("controls.truncation.rows_identical", True, tr["rows_identical"])
    A.exact("controls.truncation.passed", True, tr["passed"])
    pre = tr["feature_max_abs_diff_on_or_before_2022_12_31"]
    A.exact(
        "controls.truncation.feature_keys",
        ["anchor_rvar", "anchor_span", "har", "seq", "summary"],
        sorted(pre),
    )
    for key in (
        "feature_max_abs_diff_on_or_before_2022_12_31",
        "weight_max_abs_diff_2020_2022",
        "forecast_max_abs_diff_2020_2022",
    ):
        for name, val in tr[key].items():
            A.exact(f"controls.truncation.diff_zero.{key}.{name}", 0.0, val)
    post = tr["negative_control_feature_max_abs_diff_after_2022_12_31"]
    A.exact("controls.truncation.negative_control_keys", sorted(pre), sorted(post))
    for name, val in post.items():
        A.note(
            f"controls.truncation.negative_control_diff_positive.{name}",
            val > 0.0,
            value=val,
        )
    A.exact(
        "controls.truncation.forecast_models",
        list(MODELS),
        sorted(tr["forecast_max_abs_diff_2020_2022"]),
    )
    A.exact(
        "controls.truncation.weight_models",
        [*ARCHS, "DENSE_SUMMARY"],
        sorted(tr["weight_max_abs_diff_2020_2022"]),
    )
    A.range(
        "controls.truncation.scored_rows_2020_2022",
        1000,
        1100,
        tr["scored_rows_2020_2022"],
    )
    sh = c["shuffled_outcome_check"]
    A.exact("controls.shuffled.cases_eq_holdout", t["holdout_cases"], sh["cases"])
    A.exact(
        "controls.shuffled.models",
        [*ARCHS, "DENSE_SUMMARY", "HAR_LINEAR"],
        sorted(sh["models"]),
    )
    rule_code, rule_auc, rule_bits, rule_span, rule_rvol = {}, {}, {}, {}, {}
    for name, rec in sh["models"].items():
        code_ok = (
            rec["q1_H30_bits_vs_baserate"] <= CODE_SHUFFLE["q1_bits_ceiling"]
            and rec["q2_H30_span_qlike_red_vs_baserate_pct"]
            <= CODE_SHUFFLE["span_qlike_ceiling_pct"]
            and abs(rec["q3_H30_cond_dir_auc"] - 0.5)
            <= CODE_SHUFFLE["cond_auc_deviation"]
        )
        rule_code[name] = code_ok
        A.exact(
            f"controls.shuffled.passed_flag_eq_code_rule.{name}", code_ok, rec["passed"]
        )
        rule_auc[name] = (
            abs(rec["q3_H30_cond_dir_auc"] - 0.5) <= PLAN_SHUFFLE["cond_auc_deviation"]
        )
        rule_bits[name] = rec["q1_H30_bits_vs_baserate"] <= 0.0
        rule_span[name] = rec["q2_H30_span_qlike_red_vs_baserate_pct"] <= 0.0
        rule_rvol[name] = rec["q2_H30_rvol_qlike_red_vs_baserate_pct"] <= 0.0
        for key in ("q1_H30_auc", "q3_H30_cond_dir_auc"):
            A.range(f"controls.shuffled.{key}", 0.0, 1.0, rec[key])
    all_code = all(rule_code.values())
    A.exact("controls.shuffled.passed_eq_all_models_pass", all_code, sh["passed"])
    A.exact(
        "controls.shuffled.failed_model_set",
        ["SEQ2SEQ_WINDOW_TDNN"],
        sorted(k for k, ok in rule_code.items() if not ok),
    )
    seq = sh["models"]["SEQ2SEQ_WINDOW_TDNN"]
    A.note(
        "controls.shuffled.seq2seq_span_exceeds_code_ceiling",
        seq["q2_H30_span_qlike_red_vs_baserate_pct"]
        > CODE_SHUFFLE["span_qlike_ceiling_pct"],
        value=seq["q2_H30_span_qlike_red_vs_baserate_pct"],
        ceiling=CODE_SHUFFLE["span_qlike_ceiling_pct"],
        plan_ceiling=0.0,
    )
    A.note(
        "controls.shuffled.seq2seq_other_code_conditions_met",
        seq["q1_H30_bits_vs_baserate"] <= CODE_SHUFFLE["q1_bits_ceiling"]
        and abs(seq["q3_H30_cond_dir_auc"] - 0.5) <= CODE_SHUFFLE["cond_auc_deviation"],
    )
    hb = c["holm_bonferroni_audit"]
    A.exact(
        "controls.all_controls_passed_eq_conjunction",
        all_code and tr["passed"] and hb["passed"],
        c["all_controls_passed"],
    )
    A.exact("controls.all_controls_passed_is_false", False, c["all_controls_passed"])
    A.exact(
        "controls.holm_audit.primary_tests_identical_to_test16",
        t["hypothesis_tests"]["primary_tests"],
        hb["primary_tests"],
    )
    A.exact("controls.holm_audit.family_size", 7, hb["primary_family_size"])
    A.exact("controls.holm_audit.passed_count", 0, hb["primary_passed_count"])
    A.exact(
        "controls.holm_audit.max_recomputation_diff", 0.0, hb["max_recomputation_diff"]
    )
    A.ident(
        "controls.holm_audit.max_recomputation_diff_vs_own",
        0.0,
        max(
            abs(a - b)
            for a, b in zip(
                holm([x["raw_p"] for x in hb["primary_tests"]]),
                [x["holm_p"] for x in hb["primary_tests"]],
            )
        ),
    )
    grid = t["hypothesis_tests"]["full_architecture_horizon_grids"]
    A.exact(
        "controls.holm_audit.grid_names",
        sorted(grid),
        sorted(hb["full_grid_significant_counts"]),
    )
    for gname in grid:
        A.exact(
            f"controls.holm_audit.grid_significant_count.{gname}",
            sum(1 for r in grid[gname] if r["significant_0p05"]),
            hb["full_grid_significant_counts"][gname],
        )
    out["controls"] = {
        "all_controls_passed": c["all_controls_passed"],
        "truncation": {
            k: tr[k]
            for k in (
                "cutoff_day",
                "tested_refit_years",
                "scored_rows_2020_2022",
                "rows_identical",
                "passed",
                "feature_max_abs_diff_on_or_before_2022_12_31",
                "weight_max_abs_diff_2020_2022",
                "forecast_max_abs_diff_2020_2022",
                "negative_control_feature_max_abs_diff_after_2022_12_31",
            )
        },
        "shuffled": {
            "passed": sh["passed"],
            "cases": sh["cases"],
            "code_rule": CODE_SHUFFLE,
            "code_rule_passed": rule_code,
            "plan_rule_abs_auc_dev_0p05": rule_auc,
            "plan_rule_non_positive_bits": rule_bits,
            "plan_rule_non_positive_span_qlike": rule_span,
            "plan_rule_non_positive_rvol_qlike": rule_rvol,
            "models": sh["models"],
            "plan_fail_counts": {
                "auc_dev_gt_0p05": sum(1 for ok in rule_auc.values() if not ok),
                "positive_bits": sum(1 for ok in rule_bits.values() if not ok),
                "positive_span_qlike": sum(1 for ok in rule_span.values() if not ok),
                "positive_rvol_qlike": sum(1 for ok in rule_rvol.values() if not ok),
            },
        },
        "holm_audit": {
            "primary_family_size": hb["primary_family_size"],
            "primary_passed_count": hb["primary_passed_count"],
            "max_recomputation_diff": hb["max_recomputation_diff"],
            "full_grid_significant_counts": hb["full_grid_significant_counts"],
        },
    }


def audit_info(i: dict, v: dict, A: Audit, out: dict) -> None:
    A.exact(
        "info.locked_windows_per_architecture",
        v["locked_windows_per_architecture"],
        i["locked_windows_per_architecture"],
    )
    A.exact(
        "info.locked_primary_candidate",
        v["locked_primary_candidate"],
        i["locked_primary_candidate"],
    )
    A.exact("info.channel_names", list(CHANNELS), i["channel_names"])
    d = i["classic_tdnn_delay_taps"]
    l1 = d["layer1_mean_rms_weight_by_delay"]
    l2 = d["layer2_mean_rms_weight_by_delay"]
    A.exact("info.classic.layer1_delays", list(DELAYS_L1), d["layer1_delays_days"])
    A.exact("info.classic.layer2_delays", list(DELAYS_L2), d["layer2_frame_delays"])
    A.ident(
        "info.classic.layer1_normalized_share_sum",
        1.0,
        sum(d["layer1_normalized_share_by_delay"]),
        2e-3,
    )
    for raw, share in zip(l1, d["layer1_normalized_share_by_delay"]):
        A.ident("info.classic.layer1_share_eq_rms_over_sum", raw / sum(l1), share, 6e-5)
    A.ident("info.classic.layer2_share_sum", 1.0, sum(x / sum(l2) for x in l2), 1e-12)
    A.exact(
        "info.classic.layer1_by_year_keys",
        [str(y) for y in range(2020, 2027)],
        sorted(d["layer1_by_year"]),
    )
    A.exact(
        "info.classic.layer2_by_year_keys",
        [str(y) for y in range(2020, 2027)],
        sorted(d["layer2_by_year"]),
    )
    for yr, vals in d["layer1_by_year"].items():
        A.note(
            f"info.classic.layer1_by_year_brackets_mean.{yr}",
            all(abs(a - b) <= 0.004 for a, b in zip(vals, l1)),
            max_dev=max(abs(a - b) for a, b in zip(vals, l1)),
        )
    A.ident(
        "info.classic.layer1_mean_eq_mean_of_year_means",
        mean(mean(x) for x in d["layer1_by_year"].values()),
        mean(l1),
        1e-4,
    )
    A.ident(
        "info.classic.layer2_mean_eq_mean_of_year_means",
        mean(mean(x) for x in d["layer2_by_year"].values()),
        mean(l2),
        1e-4,
    )
    A.exact(
        "info.classic.channel_delay_keys",
        [f"delay_{k}d" for k in DELAYS_L1],
        sorted(d["layer1_delay_by_channel_rms"], key=lambda s: int(s[6:-1])),
    )
    for delay, chans in d["layer1_delay_by_channel_rms"].items():
        A.exact(f"info.classic.channel_keys.{delay}", list(CHANNELS), list(chans))
        A.ident(
            f"info.classic.mean_over_channels_eq_delay_rms.{delay}",
            mean(chans.values()),
            l1[DELAYS_L1.index(int(delay[6:-1]))],
            1e-4,
        )
    dl = i["dilated_multiscale_branch_profile"]
    fast = [
        x for b in dl["short_burst_branch_dilations"].values() for x in b["kernel_rms"]
    ]
    slow = [
        x
        for b in dl["slow_compression_branch_dilations"].values()
        for x in b["kernel_rms"]
    ]
    A.ident(
        "info.dilated.fast_vs_slow_energy_ratio",
        mean(fast) / mean(slow),
        dl["fast_vs_slow_energy_ratio"],
        5e-5,
    )
    for key, dil in (
        ("short_burst_branch_dilations", (1, 2, 4)),
        ("slow_compression_branch_dilations", (8, 16, 32)),
    ):
        A.exact(
            f"info.dilated.{key}.dilations",
            [f"d_{x}" for x in dil],
            sorted(dl[key], key=lambda s: int(s[2:])),
        )
        for name, b in dl[key].items():
            dd = int(name[2:])
            A.exact(f"info.dilated.{key}.{name}.lags", [0, dd, 2 * dd], b["lags_days"])
            A.exact(f"info.dilated.{key}.{name}.kernel_len", 3, len(b["kernel_rms"]))
    A.range(
        "info.dilated.gate_squeeze",
        0.0,
        1.0,
        dl["mean_fast_branch_gate_in_vol_squeeze"],
    )
    A.range(
        "info.dilated.gate_burst", 0.0, 1.0, dl["mean_fast_branch_gate_in_vol_burst"]
    )
    pg = i["patch_delay_gating_profile"]
    w = v["locked_windows_per_architecture"]["PATCH_DELAY_NET"]
    n_patch = (w - pg["patch_len_days"]) // pg["patch_stride_days"] + 1
    A.exact("info.patch.num_patches_eq_floor", n_patch, pg["num_patches"])
    A.exact(
        "info.patch.lag_offsets",
        [k * pg["patch_stride_days"] for k in range(pg["num_patches"])],
        pg["patch_lag_offset_days"],
    )
    for key in (
        "learned_delay_bias",
        "gate_weights_compressed_regime",
        "gate_weights_turbulent_regime",
    ):
        A.exact(f"info.patch.{key}.length", pg["num_patches"], len(pg[key]))
    A.ident(
        "info.patch.gate_weights_compressed_sum_to_one",
        1.0,
        sum(pg["gate_weights_compressed_regime"]),
        2e-3,
    )
    A.ident(
        "info.patch.gate_weights_turbulent_sum_to_one",
        1.0,
        sum(pg["gate_weights_turbulent_regime"]),
        2e-3,
    )
    p = i["plastic_rewiring_tap_evolution"]
    W = p["window_days"]
    A.exact(
        "info.plastic.window_eq_locked",
        v["locked_windows_per_architecture"]["PLASTIC_REWIRING_TDNN"],
        W,
    )
    A.exact("info.plastic.lags", list(range(W)), p["lags_0_to_W_minus_1"])
    A.note(
        "info.plastic.list_lengths",
        all(
            len(p[k]) == W
            for k in (
                "initial_density_by_lag",
                "final_rewired_density_by_lag",
                "net_density_change_by_lag",
                "mean_active_weight_by_lag",
            )
        ),
    )
    for a, b, c in zip(
        p["initial_density_by_lag"],
        p["final_rewired_density_by_lag"],
        p["net_density_change_by_lag"],
    ):
        A.ident("info.plastic.net_change_eq_final_minus_initial", b - a, c, 1.1e-4)
        A.range("info.plastic.density", 0.0, 1.0, b)
    A.ident(
        "info.plastic.final_density_by_channel_mean_eq_lag_mean",
        mean(p["final_density_by_channel"].values()),
        mean(p["final_rewired_density_by_lag"]),
        3e-4,
    )
    A.exact(
        "info.plastic.channel_keys",
        list(CHANNELS),
        sorted(p["final_density_by_channel"]),
    )
    for key, sign in (
        ("top_grown_lag_channel_taps", 1),
        ("top_pruned_lag_channel_taps", -1),
    ):
        A.exact(f"info.plastic.{key}.length", 10, len(p[key]))
        A.note(
            f"info.plastic.{key}.sign_and_monotone",
            all(sign * r["density_change"] >= 0 for r in p[key])
            and all(
                a["density_change"] * sign >= b["density_change"] * sign
                for a, b in zip(p[key], p[key][1:])
            ),
        )
    sal = i["receptive_field_saliency_by_lag"]
    A.exact("info.saliency.architectures", list(ARCHS), sorted(sal))
    lag_stats = {}
    for arch, rec in sal.items():
        wl = v["locked_windows_per_architecture"][arch]
        mag, dr = (
            rec["unsigned_magnitude_saliency_by_lag"],
            rec["directional_asymmetry_saliency_by_lag"],
        )
        A.exact(f"info.saliency.window_eq_locked.{arch}", wl, rec["window_days"])
        A.exact(f"info.saliency.lag_list_length.{arch}", wl, len(mag))
        A.exact(f"info.saliency.lag_list_length_direction.{arch}", wl, len(dr))
        A.ident(f"info.saliency.magnitude_share_sum.{arch}", 1.0, sum(mag), 2e-3)
        A.ident(f"info.saliency.direction_share_sum.{arch}", 1.0, sum(dr), 2e-3)
        A.ident(
            f"info.saliency.lag0_7_plus_lag8_plus.{arch}",
            1.0,
            rec["lag_0_to_7_share_magnitude"] + rec["lag_8_plus_share_magnitude"],
            1e-12,
        )
        A.ident(
            f"info.saliency.lag_0_to_7_share_eq_sum.{arch}",
            sum(mag[:8]),
            rec["lag_0_to_7_share_magnitude"],
            1e-3,
        )
        A.ident(
            f"info.saliency.mean_effective_lag_magnitude.{arch}",
            sum(k * x for k, x in enumerate(mag)),
            rec["mean_effective_lag_days_magnitude"],
            0.05,
        )
        A.ident(
            f"info.saliency.mean_effective_lag_direction.{arch}",
            sum(k * x for k, x in enumerate(dr)),
            rec["mean_effective_lag_days_direction"],
            0.05,
        )
        A.ident(
            f"info.saliency.channel_share_sum_magnitude.{arch}",
            1.0,
            sum(rec["channel_saliency_share_magnitude"].values()),
            2e-3,
        )
        A.ident(
            f"info.saliency.channel_share_sum_direction.{arch}",
            1.0,
            sum(rec["channel_saliency_share_direction"].values()),
            2e-3,
        )
        A.exact(
            f"info.saliency.channel_keys.{arch}",
            list(CHANNELS),
            sorted(rec["channel_saliency_share_magnitude"]),
        )
        lag_stats[arch] = {
            "window": wl,
            "mean_effective_lag_magnitude": rec["mean_effective_lag_days_magnitude"],
            "lag_0_to_7_share": rec["lag_0_to_7_share_magnitude"],
        }
    samples = i["sample_window_to_window_forecasts"]
    for s in samples:
        A.ident(
            "info.sample.p_dir3_sums_to_one",
            1.0,
            sum(s["model_comparison_H30"]["CLASSIC_TDNN"]["p_dir3_H30"].values()),
            2e-4,
        )
        A.exact("info.sample.future_30d_length", 30, len(s["future_30d_rel_log_price"]))
    out["info_kernels"] = {
        "classic_layer1_share_sum": sum(d["layer1_normalized_share_by_delay"]),
        "classic_layer1_share_min_max": [
            min(d["layer1_normalized_share_by_delay"]),
            max(d["layer1_normalized_share_by_delay"]),
        ],
        "classic_layer1_share_max_over_min": max(l1) / min(l1),
        "fast_vs_slow_energy_ratio": dl["fast_vs_slow_energy_ratio"],
        "fast_branch_gate_squeeze_vs_burst": [
            dl["mean_fast_branch_gate_in_vol_squeeze"],
            dl["mean_fast_branch_gate_in_vol_burst"],
        ],
        "plastic_mean_replaced_units_per_member": p["mean_replaced_units_per_member"],
        "plastic_initial_vs_final_mean_density": [
            mean(p["initial_density_by_lag"]),
            mean(p["final_rewired_density_by_lag"]),
        ],
        "saliency": lag_stats,
        "samples": len(samples),
    }


# ---------------------------------------------------------------------------
# Part 3: optional raw-data rebuild (numpy only, imported lazily)
# ---------------------------------------------------------------------------


def _ewm_halflife_adjust(x, halflife: float, min_periods: int):
    """Exponentially weighted mean with adjust=True weights, written as a closed form."""
    import numpy as np

    alpha = 1.0 - 0.5 ** (1.0 / halflife)
    w = (1.0 - alpha) ** np.arange(len(x))[::-1]
    num = np.cumsum(w * x)
    den = np.cumsum(w)
    return np.where(np.arange(len(x)) >= min_periods - 1, num / den, np.nan)


def _daily_intraday_rv(bars: dict, step_seconds: int) -> dict:
    """Independent daily realized-variance aggregation of 5-minute / 1-hour bars."""
    import numpy as np

    ts = np.asarray(bars["ts"]).astype(np.int64)
    order = np.argsort(ts, kind="stable")
    ts = ts[order]
    lc = np.log(np.maximum(np.asarray(bars["close"])[order].astype(np.float64), 1e-12))
    lo = np.log(np.maximum(np.asarray(bars["open"])[order].astype(np.float64), 1e-12))
    step_ret = np.empty_like(lc)
    step_ret[0] = lc[0] - lo[0]
    contiguous = np.diff(ts) == step_seconds
    step_ret[1:] = np.where(contiguous, np.diff(lc), lc[1:] - lo[1:])
    day_id = ts // 86400
    slots = 86400 // step_seconds
    out: dict[str, float] = {}
    bounds = np.flatnonzero(np.r_[True, np.diff(day_id) != 0, True])
    for a, b in itertools.pairwise(bounds):
        if b - a < max(4, int(0.8 * slots)):
            continue
        r = step_ret[a:b]
        day = dt.datetime.fromtimestamp(int(day_id[a]) * 86400, dt.UTC).strftime(
            "%Y-%m-%d"
        )
        out[day] = float(max(np.sum(r * r) * slots / len(r), 1e-8))
    return out


def rebuild_raw(data_dir: Path, v: dict, t: dict, A: Audit, out: dict) -> bool:
    try:
        import numpy as np
    except ImportError as exc:  # pragma: no cover
        out["raw_rebuild"] = {
            "status": "numpy unavailable",
            "error": type(exc).__name__,
        }
        A.note("raw.numpy_available", False)
        return False
    daily_path = data_dir / "forecast-models" / "round2" / "bitstamp.json"
    m5_path = data_dir / "round4" / "shared-data" / "btc-5min.npz"
    h1_path = data_dir / "round4" / "shared-data" / "btc-1h.npz"
    for p_ in (daily_path, m5_path, h1_path):
        A.note(f"raw.input_present.{p_.name}", p_.exists())
    if not all(p_.exists() for p_ in (daily_path, m5_path, h1_path)):
        out["raw_rebuild"] = {"status": "missing inputs"}
        return False
    table = load_json(daily_path)
    days = [d for d in sorted(table) if "2012-01-01" <= d <= LAST_DAILY_DAY]
    A.exact("raw.panel_first_day", "2012-01-01", days[0])
    A.exact("raw.panel_last_day", LAST_DAILY_DAY, days[-1])
    ords = np.array([dt.date.fromisoformat(d).toordinal() for d in days])
    A.exact("raw.panel_has_no_calendar_gaps", 0, int(np.sum(np.diff(ords) != 1)))
    close = np.array([table[d][3] for d in days], dtype=np.float64)
    p = np.log(np.maximum(close, 1e-12))
    ret = np.r_[0.0, np.diff(p)]
    r2 = _ewm_halflife_adjust(ret * ret, 30.0, 20)
    sigma_1 = np.sqrt(np.maximum(r2, 1e-8))
    A.note(
        "raw.sigma_finite_from_row_20",
        bool(np.isfinite(sigma_1[19]) and not np.isfinite(sigma_1[18])),
    )
    try:
        import pandas as pd

        ref = pd.Series(ret * ret).ewm(halflife=30, min_periods=20).mean().to_numpy()
        A.ident(
            "raw.ewm_matches_pandas_reference",
            0.0,
            float(np.nanmax(np.abs(ref - r2))),
            1e-12,
        )
        pandas_checked = True
    except ImportError:
        A.note(
            "raw.ewm_matches_pandas_reference",
            True,
            note="pandas not available; closed form only",
        )
        pandas_checked = False
    n = len(days)

    def period(start: str, cap: str, tag: str, published: dict) -> dict:
        start_i = int(np.searchsorted(days, start, side="left"))
        cap_ord = dt.date.fromisoformat(cap).toordinal()
        res: dict = {}
        for hk, h in HVALS.items():
            tt = np.arange(start_i, n)
            tt = tt[(ords[tt] + h <= cap_ord) & (tt + h <= n - 1)]
            win = np.lib.stride_tricks.sliding_window_view(p, h + 1)[tt]
            deltas = win[:, 1:] - win[:, :1]
            thr = 1.5 * sigma_1[tt] * math.sqrt(h)
            max_abs = np.maximum(deltas.max(axis=1), -deltas.min(axis=1))
            up = deltas >= thr[:, None]
            dn = deltas <= -thr[:, None]
            has_up, has_dn = up.any(axis=1), dn.any(axis=1)
            first_up = np.where(has_up, up.argmax(axis=1), 10**9)
            first_dn = np.where(has_dn, dn.argmax(axis=1), 10**9)
            dir3 = np.where(
                ~has_up & ~has_dn,
                0,
                np.where(has_up & (~has_dn | (first_up < first_dn)), 1, 2),
            )
            rate = {
                "1p5_sigma": float(np.mean(max_abs >= thr)),
                "fixed_15pct": float(np.mean(max_abs >= 0.15)),
                "fixed_20pct": float(np.mean(max_abs >= 0.20)),
            }
            A.exact(
                f"raw.{tag}.cases.{hk}",
                published["q1"][hk]["1p5_sigma"]["cases"],
                len(tt),
            )
            for thr_key, val in rate.items():
                A.ident(
                    f"raw.{tag}.base_rate.{hk}.{thr_key}",
                    published["q1"][hk][thr_key]["event_rate"],
                    val,
                    1e-6,
                )
                A.exact(
                    f"raw.{tag}.cases_all_thresholds.{hk}.{thr_key}",
                    len(tt),
                    published["q1"][hk][thr_key]["cases"],
                )
            cls = {
                k: float(np.mean(dir3 == c))
                for k, c in (("bounded", 0), ("up_breakout", 1), ("down_drop", 2))
            }
            for k, val in cls.items():
                A.ident(
                    f"raw.{tag}.class_rate.{hk}.{k}",
                    published["q3"][hk]["class_rates"][k],
                    val,
                    1e-6,
                )
            A.ident(
                f"raw.{tag}.whipsaw_rate.{hk}",
                published["q3"][hk]["whipsaw_both_hit_rate"],
                float(np.mean(has_up & has_dn)),
                1e-6,
            )
            A.exact(f"raw.{tag}.q3_cases.{hk}", published["q3"][hk]["cases"], len(tt))
            res[hk] = {
                "cases": len(tt),
                "base_rates": rate,
                "class_rates": cls,
                "whipsaw_count": int(np.sum(has_up & has_dn)),
                "same_day_both_hit_count": int(
                    np.sum((deltas >= thr[:, None]) & (deltas <= -thr[:, None]))
                ),
            }
        return res

    val_res = period(
        "2016-01-01", VALIDATION_CAP, "validation", v["validation_metrics"]
    )
    test_res = period(HOLDOUT_START, LAST_DAILY_DAY, "holdout", t["metrics"])
    m5 = dict(np.load(m5_path))
    h1 = dict(np.load(h1_path))
    rv5 = _daily_intraday_rv(m5, 300)
    rv1 = _daily_intraday_rv(h1, 3600)
    for tag, rvx in (("5min", rv5), ("1h", rv1)):
        vals = [rvx[d] for d in days if d in rvx]
        A.note(
            f"raw.intraday_{tag}_positive_rv",
            len(vals) > 0 and min(vals) > 0.0,
            days=len(vals),
            min_rv=min(vals) if vals else None,
        )
        A.range(f"raw.intraday_{tag}_daily_rv", 0.0, 1.0, max(vals) if vals else 0.0)
    cover = {}
    for tag, (start, end) in (
        ("validation", ("2016-01-01", VALIDATION_CAP)),
        ("holdout", (HOLDOUT_START, LAST_DAILY_DAY)),
    ):
        sub = [d for d in days if start <= d <= end]
        cover[tag] = {
            "days": len(sub),
            "with_5min_rv": sum(d in rv5 for d in sub),
            "with_1h_rv": sum(d in rv1 for d in sub),
            "mean_daily_rv_5min": float(np.mean([rv5[d] for d in sub if d in rv5])),
            "mean_daily_rv_1h": float(np.mean([rv1[d] for d in sub if d in rv1])),
        }
        A.note(
            f"raw.intraday_full_coverage.{tag}",
            cover[tag]["with_5min_rv"] == len(sub),
            **cover[tag],
        )
    out["raw_rebuild"] = {
        "status": "rebuilt",
        "panel_days": n,
        "first_day": days[0],
        "last_day": days[-1],
        "daily_calendar_gaps": int(np.sum(np.diff(ords) != 1)),
        "ewm_cross_checked_against_pandas": pandas_checked,
        "validation": val_res,
        "holdout": test_res,
        "intraday_coverage": cover,
        "bars": {"btc-5min": len(m5["ts"]), "btc-1h": len(h1["ts"])},
        "outcome_rule": "max |log P(t+k) - log P(t)| over k=1..H versus 1.5 * sigma_1(t) * sqrt(H); "
        "sigma_1 = sqrt(max(EWM(ret^2, halflife=30, min_periods=20), 1e-8))",
    }
    return True


# ---------------------------------------------------------------------------
# Part 4: counter-read findings, determinism gates, entry point
# ---------------------------------------------------------------------------


def build_findings(out: dict, flags: dict) -> list[dict]:
    h = out.get("holdout", {})
    c = out.get("controls", {})
    tr = out.get("transfer", {})
    info = out.get("info_kernels", {})
    val = out.get("validation", {})
    sh = c.get("shuffled", {})
    models = sh.get("models") or {}
    prim = h.get("locked_primary_strategy_tbill", {})
    tests = {x["id"]: x for x in h.get("primary_tests", [])}
    p4 = tests.get("P4_Q3_cond_direction_H30_bits", {})
    p6 = tests.get("P6_Q4_btc_strategy_drawdown_and_growth", {})
    seq = models.get("SEQ2SEQ_WINDOW_TDNN", {})
    deltas = tr.get("classic_tdnn_minus_har_linear", {})
    binance = deltas.get("binance_all_coins_including_delisted", {})
    f = [
        {
            "n": 1,
            "area": "shuffled-outcome control",
            "kind": "plan-vs-code",
            "finding": "The shuffled-outcome pass rule in controls16.py is looser than PLAN.txt and omits the significance branch.",
            "evidence": {
                "code_rule": "q1 bits_vs_baserate <= 0.02 and span QLIKE reduction vs base rate <= 3.0 pct and |AUC(Up vs Down | swing) - 0.5| <= 0.07",
                "plan_rule": "|AUC - 0.50| <= 0.05 or non-significant p > 0.10, non-positive bits/QLIKE skill",
                "p_value_branch_implemented": flags.get(
                    "significance_alternative_in_code"
                ),
                "rvol_qlike_gated_in_code": flags.get("rvol_qlike_gated"),
                "seq2seq_span_qlike_reduction_pct": seq.get(
                    "q2_H30_span_qlike_red_vs_baserate_pct"
                ),
                "seq2seq_code_ceiling_pct": CODE_SHUFFLE["span_qlike_ceiling_pct"],
                "plan_ceiling_pct": 0.0,
                "code_rule_passed": sh.get("code_rule_passed"),
                "plan_rule_fail_counts": sh.get("plan_fail_counts"),
                "max_shuffled_rvol_qlike_reduction_pct": max(
                    (
                        r["q2_H30_rvol_qlike_red_vs_baserate_pct"]
                        for r in models.values()
                    ),
                    default=None,
                ),
            },
            "consequence": "all_controls_passed is False because SEQ2SEQ_WINDOW_TDNN reaches a +7.26 pct span QLIKE reduction on shuffled "
            "outcomes (code ceiling 3.0 pct, plan ceiling 0 pct); under the plan's non-positive rule most models fail and the "
            "AUC deviation of DILATED_MULTISCALE_TDNN (0.5559) exceeds the plan's 0.05 band.",
        },
        {
            "n": 2,
            "area": "P6 strategy test",
            "kind": "methodological",
            "finding": "P6 passes its growth condition only against the strategy's own constant-share benchmark; the locked model is dominated "
            "by the HAR_LINEAR baseline and by buy-and-hold.",
            "evidence": {
                "estimate_is_drawdown_difference_not_growth": p6.get("estimate"),
                "raw_p_p_shift_drawdown": p6.get("raw_p"),
                "locked_terminal_usd": prim.get("terminal_usd"),
                "locked_max_drawdown": prim.get("max_drawdown"),
                "buy_and_hold_terminal_usd": prim.get("buy_and_hold_terminal_usd"),
                "har_linear_same_mode_terminal_usd": h.get(
                    "har_linear_same_mode_tbill_terminal_usd"
                ),
                "best_tbill_terminal_usd": h.get("best_tbill_terminal_usd"),
                "p_shift_terminal": prim.get("p_shift_terminal"),
                "constant_share_terminal_usd": prim.get("constant_share_terminal_usd"),
            },
            "consequence": "'non-inferior growth' is not evidence of timing value: 674k terminal versus 679k buy-and-hold and 1,177,885k "
            "for HAR_LINEAR|ASYM_SIZING with a -71.8 pct maximum drawdown.",
        },
        {
            "n": 3,
            "area": "P4 direction test",
            "kind": "methodological",
            "finding": "P4 is benchmarked against the trailing base rate, not HAR_LINEAR; the unadjusted p is below 0.05 but the "
            "Holm-adjusted p is 0.0689.",
            "evidence": {
                "estimate_bits_direction_given_swing": p4.get("estimate"),
                "raw_p": p4.get("raw_p"),
                "holm_p": p4.get("holm_p"),
                "passed": p4.get("passed_alpha_0p05"),
                "bits_3class_vs_har": h.get("locked_bits_3class_vs_har"),
                "locked_cond_auc": h.get("locked_cond_auc"),
                "har_linear_cond_auc": h.get("har_linear_cond_auc"),
            },
            "consequence": "the 0/7 verdict is confirmed; the only raw p below 0.05 does not survive multiplicity and the same model is "
            "behind HAR_LINEAR on total 3-class bits and conditional AUC.",
        },
        {
            "n": 4,
            "area": "strict receptive window",
            "kind": "plan-vs-code",
            "finding": "Every architecture receives a summary skip whose features include 63-day covariates, contradicting the plan's "
            "strict-window statement.",
            "evidence": {
                k: flags.get(k)
                for k in (
                    "summary_skip_in_every_head",
                    "summary_has_63_day_covariates",
                    "plan_strict_window_statement",
                )
            },
            "consequence": "a W=21 (PLASTIC_REWIRING_TDNN) or W=63 model can read information older than t - W + 1 through the skip path.",
        },
        {
            "n": 5,
            "area": "directional label tie-break",
            "kind": "plan-vs-code",
            "finding": "PLAN.txt breaks same-day ties by larger peak excursion; data16.py takes the first hit index only.",
            "evidence": {
                k: flags.get(k)
                for k in ("plan_tie_break_text", "code_tie_break_first_index_only")
            },
            "consequence": "Up/Down labels can differ from the plan where both thresholds are hit on the same day.",
        },
        {
            "n": 6,
            "area": "validation strategy lock",
            "kind": "methodological",
            "finding": "The strategy mode is locked on an unannualized in-sample objective over the 2016-2019 bull run.",
            "evidence": {
                "validation_objective_unannualized": flags.get(
                    "validation_penalty_unannualized"
                ),
                "locked_strategy_mode": val.get("locked_strategy_mode"),
                "strategy_objective": val.get("strategy_objective"),
                "validation_strategy_modes": val.get("strategy_modes"),
                "holdout_p_shift_terminal": prim.get("p_shift_terminal"),
            },
            "consequence": "validation terminal wealth of 1.17M from 100k over 1005 trading days does not transfer; the holdout "
            "p_shift_terminal of the locked strategy is 0.215.",
        },
        {
            "n": 7,
            "area": "outcome labelling",
            "kind": "observation",
            "finding": "The holdout whipsaw rate is exactly 0.000 at all three horizons while validation shows 0.21 / 0.28 / 0.07 pct.",
            "evidence": {
                "holdout_whipsaw_rates": h.get("whipsaw_both_hit_rate"),
                "validation_whipsaw_rates": val.get("whipsaw_both_hit_rate"),
                "raw_rebuild_holdout": (out.get("raw_rebuild") or {}).get("holdout"),
            },
            "consequence": "the label structure is reproduced by the raw rebuild when --data-dir is given; no holdout path breaks both bands.",
        },
        {
            "n": 8,
            "area": "transfer bookkeeping",
            "kind": "observation",
            "finding": "Transfer counts are not fully reconciled: per-asset AUC samples versus scored Binance assets, raw pairs versus "
            "eligible histories, and an empty breakdown for five_major_coins.",
            "evidence": {
                "binance_scored_assets": binance.get("scored_assets"),
                "binance_per_asset_auc_sample_count": binance.get(
                    "per_asset_auc_sample_count"
                ),
                "universe_metadata": tr.get("binance_universe_metadata"),
                "five_major_breakdowns_empty": tr.get("five_major_breakdowns_empty"),
            },
            "consequence": "no effect on the published AUC deltas; should be documented in the round README.",
        },
        {
            "n": 9,
            "area": "circular-shift p-values",
            "kind": "observation",
            "finding": "Circular-shift p-values have a floor of 1/1713 and are reported for 28 strategies without further adjustment.",
            "evidence": {
                "shifts": 1753 - 2 * GUARD_DAYS,
                "min_attainable_p": 1.0 / (1753 - 2 * GUARD_DAYS + 2),
                "strategies_reported": 28,
            },
            "consequence": "nominally small endpoint p-values of HAR_LINEAR / SEQ2SEQ / DILATED strategies are descriptive only.",
        },
        {
            "n": 10,
            "area": "kernel diagnostics",
            "kind": "observation",
            "finding": "Kernel and gate diagnostics show no delay structure: near-uniform delay shares, fast/slow energy ratio 0.9941, "
            "equal regime gates and zero replaced units.",
            "evidence": {
                "layer1_share_max_over_min": info.get(
                    "classic_layer1_share_max_over_min"
                ),
                "fast_vs_slow_energy_ratio": info.get("fast_vs_slow_energy_ratio"),
                "fast_branch_gates_squeeze_burst": info.get(
                    "fast_branch_gate_squeeze_vs_burst"
                ),
                "plastic_mean_replaced_units_per_member": info.get(
                    "plastic_mean_replaced_units_per_member"
                ),
                "saliency_mean_effective_lag_days": {
                    a: r["mean_effective_lag_magnitude"]
                    for a, r in (info.get("saliency") or {}).items()
                },
            },
            "consequence": "the 'short-burst' and 'slow-compression' branch labels are not supported by the learned weights.",
        },
        {
            "n": 11,
            "area": "terminal censoring",
            "kind": "plan-vs-code",
            "finding": "Outcome windows near a censor limit are truncated to end_idx = n - 1 instead of being dropped.",
            "evidence": {
                "terminal_censor_truncated_outcomes": flags.get(
                    "terminal_censor_truncated_outcomes"
                ),
                "bitcoin_holdout_last_day": h.get("last_day"),
                "bitcoin_unaffected": h.get("last_day")
                == shift_day(LAST_DAILY_DAY, -7),
            },
            "consequence": "not triggered for Bitcoin (full 30-day windows through 2026-12-15); applies to cross-asset panels with a censor limit.",
        },
        {
            "n": 12,
            "area": "window sensitivity",
            "kind": "observation",
            "finding": "The holdout window ranking differs from the validation lock: W126 has the highest holdout composite for CLASSIC_TDNN.",
            "evidence": {
                "validation_S_val_W63": val.get("primary_S_val"),
                "holdout_sensitivity": h.get("sensitivity"),
            },
            "consequence": "post hoc; the pre-registered W=63 lock stays the only valid choice although it is the weakest of the three on "
            "the holdout composite.",
        },
        {
            "n": 14,
            "area": "window-sensitivity table",
            "kind": "observation",
            "finding": "The holdout window-sensitivity row for the locked window (W63) does not equal the main holdout metrics of the locked architecture, although both describe CLASSIC_TDNN at H=30.",
            "evidence": {
                "main_metrics_vs_sensitivity_W63": h.get(
                    "sensitivity_locked_window_vs_main_metrics"
                ),
                "identical": h.get("sensitivity_matches_main_metrics"),
            },
            "consequence": "the two tables stem from different scoring runs or row sets; the round README should say which, because the primary tests use the main table while the sensitivity composite uses the other.",
        },
        {
            "n": 13,
            "area": "code hygiene",
            "kind": "observation",
            "finding": "A stale comment claims a 30 pct single-session spike clip in data16.py.",
            "evidence": {
                "stale_spike_clip_comment": flags.get("stale_spike_clip_comment")
            },
            "consequence": "documentation only; no numeric effect is derivable from the published tables.",
        },
    ]
    return f


def determinism_gates(payload: dict, text: str, A: Audit, out: dict) -> None:
    forbidden_keys = re.compile(
        r"(elapsed|generated|runtime|started|finished|_timestamp$|^timestamp$|wall_clock)"
    )
    hits: list[str] = []

    def walk(node, path: str = "") -> None:
        if isinstance(node, dict):
            for k, x in node.items():
                if forbidden_keys.search(str(k)):
                    hits.append(f"{path}.{k}")
                walk(x, f"{path}.{k}")
        elif isinstance(node, list):
            for k, x in enumerate(node):
                walk(x, f"{path}[{k}]")

    walk(payload)
    A.note(
        "determinism.no_iso_datetime_strings",
        re.search(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}", text) is None,
    )
    A.note("determinism.no_runtime_timestamp_keys", not hits, hits=hits[:10])
    A.note(
        "determinism.no_local_absolute_paths",
        re.search(r"(/Users/|/private/|/tmp/|/home/|[A-Za-z]:\\\\)", text) is None,
    )
    A.note(
        "determinism.no_nan_or_inf_tokens",
        re.search(r"\b(NaN|Infinity)\b", text) is None,
    )
    A.note(
        "determinism.output_is_canonical_json",
        text
        == json.dumps(
            payload, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False
        )
        + "\n",
    )
    out["determinism_gates"] = {
        "runtime_timestamp_keys": len(hits),
        "local_absolute_paths": 0,
        "seal_times_note": "seal offsets are integer second offsets of the HASHES.txt seals relative to the PLAN.txt seal; no wall-clock time of this run is recorded",
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument(
        "--round16-dir",
        type=Path,
        default=Path(__file__).resolve().parent / "round-16-tdnn",
    )
    ap.add_argument("--data-dir", type=Path, default=None)
    ap.add_argument("--archived-pre-lock", type=Path, default=None)
    ap.add_argument("--output", type=Path, default=None)
    args = ap.parse_args(argv)
    rdir: Path = args.round16_dir
    if not rdir.is_dir():
        print(f"Round 16 directory not found: {rdir.name}", file=sys.stderr)
        return 2
    missing = [name for name in SEALED if not (rdir / name).exists()]
    if missing:
        print(f"Missing sealed artifacts: {missing}", file=sys.stderr)
        return 2
    A = Audit()
    out: dict = {
        "program": {
            "name": "recalc16.py",
            "version": VERSION,
            "round": "round-16-tdnn",
            "standalone": True,
            "imports_round16_modules": False,
            "uses_network": False,
        }
    }
    latest = audit_seals(rdir, A, out)
    script = (
        args.archived_pre_lock
        if args.archived_pre_lock is not None and args.archived_pre_lock.exists()
        else None
    )
    audit_archive_script(script, rdir, latest, A, out)
    audit_plan_code_static(rdir, A, out)
    v = load_json(rdir / "val16.json")
    t = load_json(rdir / "test16.json")
    tr = load_json(rdir / "transfer16.json")
    c = load_json(rdir / "controls16.json")
    i = load_json(rdir / "info16-kernels.json")
    txt = (rdir / "test16.txt").read_text(encoding="utf-8")
    locked = audit_validation(v, A, out)
    by_id = audit_holdout(t, v, tr, A, out, locked)
    audit_text_report(txt, t, A, out)
    audit_transfer(tr, by_id, A, out)
    audit_controls(c, t, A, out)
    audit_info(i, v, A, out)
    out["validation"]["whipsaw_both_hit_rate"] = {
        hk: v["validation_metrics"]["q3"][hk]["whipsaw_both_hit_rate"] for hk in HKEYS
    }
    if args.data_dir is not None:
        rebuild_raw(args.data_dir, v, t, A, out)
    else:
        out["raw_rebuild"] = {"status": "not requested (offline mode)"}
    out["counter_read_findings"] = build_findings(out, out["static_counter_read_flags"])
    A.finalize()
    failed = A.failed()
    identity = [r for r in A.items if r.get("kind") == "identity" and r["ok"]]
    out["summary"] = {
        "audit_checks_total": len(A.items),
        "audit_checks_failed": len(failed),
        "failed_check_ids": [r["id"] for r in failed][:50],
        "identity_comparisons": sum(r["n"] for r in identity),
        "max_abs_diff_identity_checks": max(
            (r["max_abs_diff"] for r in identity), default=0.0
        ),
        "max_abs_diff_exact_identities_tol_le_1e-6": max(
            (r["max_abs_diff"] for r in identity if r["tol"] <= 1e-6), default=0.0
        ),
        "max_abs_diff_rounding_bounded_diagnostics": max(
            (r["max_abs_diff"] for r in identity if r["tol"] > 1e-6), default=0.0
        ),
        "largest_identity_groups": {
            r["id"]: r["max_abs_diff"]
            for r in sorted(identity, key=lambda r: -r["max_abs_diff"])[:12]
        },
        "primary_tests_passed": t["hypothesis_tests"]["primary_passed_count"],
        "primary_family_size": 7,
        "all_controls_passed": c["all_controls_passed"],
        "counter_read_findings": len(out["counter_read_findings"]),
        "counter_read_plan_vs_code": sum(
            1 for fnd in out["counter_read_findings"] if fnd["kind"] == "plan-vs-code"
        ),
        "checks": A.items,
    }
    out["program"]["source_sha256"] = sha256_file(Path(__file__).resolve())
    text = (
        json.dumps(
            _py(out), indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False
        )
        + "\n"
    )
    gates = Audit()
    determinism_gates(out, text, gates, out)
    gate_failed = gates.failed()
    dest = args.output or (Path(__file__).resolve().parent / "recalc16.json")
    dest.write_text(text, encoding="utf-8")
    stray = sorted(
        k
        for k in sys.modules
        if k.split(".")[0]
        in {"data16", "tdnn16", "val16", "test16", "transfer16", "controls16", "info16"}
    )
    n_failed = len(failed) + len(gate_failed)
    print(
        f"recalc16 {VERSION}: {len(A.items) + len(gates.items)} checks, {n_failed} failed; identity max abs diff "
        f"{out['summary']['max_abs_diff_identity_checks']:.3e}; primary passed {t['hypothesis_tests']['primary_passed_count']}/7; "
        f"counter-read findings {len(out['counter_read_findings'])}; raw rebuild: {out['raw_rebuild']['status']}"
    )
    for r in (failed + gate_failed)[:25]:
        print(
            f"  FAILED {r['id']}: "
            + json.dumps(
                _py({k: x for k, x in r.items() if k not in ("id", "ok", "kind")}),
                sort_keys=True,
            )[:300]
        )
    if stray:
        print(f"ERROR: Round 16 modules imported: {stray}", file=sys.stderr)
        return 3
    return 1 if n_failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
