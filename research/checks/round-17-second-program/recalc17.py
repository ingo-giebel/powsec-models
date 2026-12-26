#!/usr/bin/env python3.14
"""Independent Round 17 audit. Requires NumPy; raw mode also needs pandas.

Use only trusted research archives: several earlier rounds use pickle. No model
training. Optional round17/daily_actions.npz contains arrays keyed by strategy
name with shape (6, 1753, 3). The public five-session samples cannot replace
this file for continuous neural decisions. All monetary errors are in USD.
"""

import argparse
import json
from hashlib import sha256
from itertools import pairwise, product
from multiprocessing.pool import ThreadPool
from pathlib import Path

import numpy as np

MANIFEST = "fc96391ac9dd980967634c934be29c21e535b9c0a42e963cc431324aa906dc7e"
COINS = ["BTC", "MSCI", "TBILL"]
C = np.array([0.002, 0.0005, 0.0002])
EYE = np.eye(3)
N = 1753
SAMPLE = np.r_[0:N:5, N]
START = 100000
HOLD, MIX, MA, STOP, VOL, RHY, STRESS, LEAD, JOINT = BENCH = [
    "Always Bitcoin",
    "Constant Rebalanced 50/50",
    "200-Day Moving Average",
    "Stop-Loss 1.5x Swing",
    "Adaptive Volatility Targeting",
    "Learned Rhythm",
    "Market Stress & Credit",
    "Leading Rhythm+Bubble",
    "Joint OR-Alarm Model",
]
HYS, KEL, COOL, REG = A = [
    "HYSTERESIS_DEADBAND_JOINT",
    "FRACTIONAL_KELLY_CONVICTION",
    "DRAWDOWN_COOLING_HYBRID",
    "REGIME_FILTERED_TREND_STRESS",
]
KRF, DRF = "FRACTIONAL_KELLY_RF", "DRAWDOWN_COOLING_RF"
Q = "COST_AWARE_Q_POLICY"
B = ["DIFF_WEALTH_POLICY", "STATEFUL_HYSTERESIS_NET", "TDNN_DIRECT_POLICY", Q, "NEAT_TINY_POLICY"]
SIG = ["DIFF_WEALTH_POLICY_SIGNALS", "STATEFUL_HYSTERESIS_SIGNALS"]
WINDOW = ["2020-01-02", "2026-12-23"]


def require(condition, label):
    if not condition:
        raise ValueError(label)


class Audit:
    def __init__(self):
        self.stats = {}
        self.raw = {}
        self.result = {"checks": self.stats, "raw_sha256": self.raw}

    def compare(self, label, actual, expected, tol=1e-10):
        x, y = np.asarray(actual, float), np.asarray(expected, float)
        require(x.shape == y.shape, label + " dimensions")
        err = float(np.abs(x - y).max())
        require(err <= tol, f"{label}: error {err} exceeds {tol}")
        row = self.stats.setdefault(label, {"count": 0, "max_abs": 0.0})
        row["count"] += x.size
        row["max_abs"] = max(err, row["max_abs"])

    def file(self, name):
        path = self.root / name
        self.raw[name] = sha256(path.read_bytes()).hexdigest()
        return path

    def seals(self, folder):
        data = (folder / "HASHES.txt").read_bytes()
        require(sha256(data).hexdigest() == MANIFEST, "unexpected manifest")
        current, old, unchanged = {}, {}, {}
        for line in data.decode().splitlines():
            if line.startswith("---"):
                continue
            stamp, digest, name, *_ = line.split()
            if name in current:
                old[name] = current[name]
            current[name] = digest
            if "02:57:41" in stamp and name != "test17.json":
                unchanged[name] = digest
        require((len(current), len(old), len(unchanged)) == (16, 5, 5), "seal counts")
        for name, digest in current.items():
            raw = (folder / name).read_bytes()
            require(sha256(raw).hexdigest() == digest, name)
            if name in old:
                prior = raw.replace(b"enter_threshold", b"thr_enter").replace(b"exit_threshold", b"thr_exit")
                require(sha256(prior).hexdigest() == old[name], "old " + name)
        self.result["seals"] = {
            "HASHES.txt": MANIFEST,
            "current": current,
            "recovered_by_reversing_key_names_only": old,
            "unchanged_02_57_41": unchanged,
        }
        self.test, self.curves, self.ctrl, self.general, self.val, self.info = [
            json.loads((folder / (f + ".json")).read_text(encoding="utf-8"))
            for f in ("test17", "curves17", "controls17", "general17", "val17", "info17-policies")
        ]
        self.rows = self.test["strategies"]
        self.lock = self.val["locked_params"]
        self.rob = self.ctrl["robustness"]["strategies"]
        self.trunc = self.ctrl["truncation_2022_audit"]
        g = self.general["coins_483"]
        self.groups = [
            self.general["markets_98"]["strategies"],
            g["all_483"],
            g["surviving_312"],
            g["delisted_171"],
        ]


def offline(a, folder):
    t, c, rows = a.test, a.curves, a.rows
    check = a.compare
    require(
        t["sessions"] == N
        and t["window"] == c["window"] == WINDOW
        and t["start_capital_usd"] == START
        and t["costs"] == dict(zip(COINS, C)),
        "specification",
    )
    require(
        list(rows) == BENCH + A + [KRF, DRF] + B + SIG and t["locked_params"] == a.lock, "strategy list/lock"
    )
    require(
        c["sample_step_sessions"] == 5
        and c["delay_lags_days"] == list(range(6))
        and [c["dates"][0], c["dates"][-1]] == WINDOW
        and len(set(c["dates"])) == len(SAMPLE)
        and sorted(c["dates"]) == c["dates"],
        "curve dates",
    )
    for key, vals in a.val["sweeps"].items():
        require(
            vals[0]["params"] == a.lock[key]
            and all(x["val_score"] >= y["val_score"] for x, y in pairwise(vals)),
            "validation order",
        )
    require(a.ctrl["robustness"]["monthly_starts_count"] == 60, "start count")
    table = (folder / "test17.txt").read_text(encoding="utf-8").splitlines()[4:26]
    joint_seeds = np.array(rows[JOINT]["seeds"]["runs_mean_later"])
    for line, (name, r) in zip(table, rows.items(), strict=True):
        u = a.rob[name]
        require(line.startswith(name), "table order")
        cells = line[len(name) :].split()[1:]
        for j, k in enumerate(("ann_log_growth", "sharpe", "calmar"), 2):
            check("printed_" + k, float(cells[j]), r[k], 0.0005 if j == 2 else 0.005)
        w, d = (np.array(c[k][name]) for k in ("equity_usd", "drawdown"))
        z = np.array([c["allocations"][name][k] for k in COINS])
        require(
            w.shape == d.shape == (352,)
            and z.shape == (3, 352)
            and (z >= 0).all()
            and (w > 0).all()
            and w[0] == START
            and d[0] == 0
            and d.max() <= 0,
            "curve domain",
        )
        # Sampled running peaks cannot exceed daily running peaks. Implied
        # daily peaks must be monotone within both printed rounding bins.
        lo = (w - 0.05) / (1 + d + 0.00005)
        hi = (w + 0.05) / (1 + d - 0.00005)
        require(
            np.all(np.maximum.accumulate(lo) <= hi + 1e-7) and d.min() >= r["max_dd"] - 0.00005,
            "peak feasibility",
        )
        check("sample_simplex", z.sum(axis=0), np.ones(352), 0.000151)
        check("curve_terminal", w[-1], r["final"], 0.05)
        check("delay_rounding", c["delay_curves"][name], r["later"], 0.05)
        for key, digits in zip(("final", "mean_later", "max_dd", "trades", "ann_turnover"), (1, 1, 4, 0, 2)):
            check("summary_" + key, c["summary"][name][key], round(r[key], digits), 0)
        later = np.array(r["later"])
        growth = np.log(later / START) * 252 / N
        check(
            "terminal_identities",
            [later[0], later.mean(), np.exp(np.log(later).mean())],
            [r["final"], r["mean_later"], r["geom_mean_later"]],
            1e-7,
        )
        check(
            "growth_identities",
            [
                growth[0],
                np.expm1(growth[0]),
                growth.mean(),
                r["cagr"] / (-r["max_dd"] + 1e-9),
                np.log2(later[0] / rows[HOLD]["final"]),
                r["doublings_vs_itself"] * 252 / N,
            ],
            [
                r[k]
                for k in (
                    "ann_log_growth",
                    "cagr",
                    "mean_later_ann_log_growth",
                    "calmar",
                    "doublings_vs_btc",
                    "bits_per_year",
                )
            ],
        )
        for ref, key in [(JOINT, "vs_joint"), (STRESS, "vs_stress")]:
            check("paired_bits", np.log2(later[0] / rows[ref]["final"]), r["paired"][key]["doublings_diff"])
        for p in (r["p_itself"], r["p_fall"], *(x["p_paired_shift"] for x in r["paired"].values())):
            require(0 < p <= 1, "p range")
            check("shift_grid", p * 1713, round(p * 1713))
        for s in ("", "_continuous"):
            if "p_chimp" + s in r:
                check("chimp_tail", r["p_chimp" + s], (10001 - round(10000 * r["beats_chimps" + s])) / 10001)
        if "seeds" in r:
            seeds = r["seeds"]
            for k in ("final", "mean_later"):
                v = np.array(seeds["runs_" + k])
                require(len(v) == seeds["n_seeds"] == 9, "seeds")
                check(
                    "seed_summaries",
                    [v.min(), np.median(v), v.max(), (v > rows[HOLD]["final"]).sum()],
                    [seeds["seed_" + k + "_" + s] for s in ("min", "median", "max")]
                    + [seeds["wins_vs_btc_" + k]],
                )
            if name != JOINT:
                check(
                    "seed_wins",
                    [(v > joint_seeds).sum(), (v > joint_seeds.mean()).sum()],
                    [seeds["wins_vs_joint_run_by_run"], seeds["wins_vs_joint_mean"]],
                )
        fees = list(u["cost_sensitivity"].values())
        require(all(np.diff(fees) < 0), "fee response")
        check("base_fee", fees[1], r["final"])
        annual = 1 + np.array(list(u["yearly_returns"].values()))
        check("year_chain", START * annual.prod(), r["final"], 1e-6)
        for ref, key in [(JOINT, "joint"), (HOLD, "btc")]:
            q = annual / (1 + np.array(list(a.rob[ref]["yearly_returns"].values())))
            check("omit_year", q.prod() / q - 1, list(u["leave_one_year_out_rel_vs_" + key].values()))
            m = u["monthly_starts_vs_" + key]
            require(0 <= m["wins"] <= m["of"] == 60 and 0 < m["min_ratio"] <= m["median_ratio"], "starts")
    for tag, family in [("A", A), ("B", B), ("combined", A + B)]:
        for k in ["p_itself", "p_chimp", "p_fall", "p_score"] + (["p_vs_joint"] if tag == "A" else []):
            raw = {
                n: rows[n][k] if k != "p_vs_joint" else rows[n]["paired"]["vs_joint"]["p_paired_shift"]
                for n in family
            }
            prev = 0
            for i, n in enumerate(sorted(raw, key=raw.get)):
                prev = min(1, max(prev, (len(family) - i) * raw[n]))
                check("holm_" + tag, prev, rows[n]["holm_family_" + tag][k], 0)
                if tag != "combined":
                    check("holm_alias", prev, rows[n]["holm_family"][k], 0)
    j = rows[JOINT]
    for n in A:
        r = rows[n]
        wins = r.get("seeds", {}).get("wins_vs_joint_run_by_run")
        beat, safe = r["mean_later"] > j["mean_later"], r["max_dd"] >= j["max_dd"] - 0.05
        p = r["holm_family_A"]["p_vs_joint"]
        require(
            t["verdicts"]["part1_vs_joint"][n]
            == {
                "beats_joint_mean_later": beat,
                "dd_within_5pp_of_joint": safe,
                "seed_wins_vs_joint": wins,
                "p_vs_joint_holm": p,
                "passes_beat_joint_rule": beat and safe and ((wins or 0) >= 7 or p < 0.05),
            },
            "rule gate",
        )
    for n in B:
        beat = rows[n]["mean_later"] > rows[HOLD]["final"]
        p = rows[n]["holm_family_B"]
        require(
            t["verdicts"]["part2_btc_standalone"][n]
            == {
                "beats_btc_mean_later": beat,
                "holm_p_itself": p["p_itself"],
                "holm_p_chimp": p["p_chimp"],
                "passes_btc_standalone": beat and max(p["p_itself"], p["p_chimp"]) < 0.05,
            },
            "neural gate",
        )
    tr = a.trunc
    require(
        tr["sessions_checked"] == 754
        and tr["all_causal_passed"]
        and len(tr["strategies"]) == 12
        and not any(tr["feature_max_diff"].values()),
        "truncation metadata",
    )
    for n, x in tr["strategies"].items():
        require(
            x["passed"] == (x["max_weight_diff"] <= 1e-12) == (x["differing_days"] == 0) == (n != KEL),
            "truncation flags",
        )
    a.result["published"] = {
        "strategies": 22,
        "curve_samples": 22 * 352,
        "lag_terminals": 132,
        "seed_runs": 108,
        "rule_passes": sum(v["passes_beat_joint_rule"] for v in t["verdicts"]["part1_vs_joint"].values()),
        "neural_btc_passes": sum(
            v["passes_btc_standalone"] for v in t["verdicts"]["part2_btc_standalone"].values()
        ),
        "truncation": tr,
        "shuffled_return_control": "Not reported. Circular shifts are not shuffled returns.",
        "sharpe_offline": "Printed comparison only; daily excess returns required.",
        "validation_rows": {k: len(v) for k, v in a.val["sweeps"].items()},
    }
    panel_checks(a)


def panel_checks(a):
    m, c = a.general["markets_98"], a.general["coins_483"]
    require(
        [m["count"], c["count"], c["surviving_count"], c["delisted_count"]] == [98, 483, 312, 171]
        and m["cost_per_side"] == 0.0005
        and c["cost_per_side"] == 0.002,
        "panels",
    )
    for group, n, denom in zip(a.groups, (98, 483, 312, 171), (460, 280, 280, 253)):
        require(len(group) == 12, "panel rows")
        for r in group.values():
            require(r["assets"] == n, "panel size")
            a.compare("panel_counts", r["beats_held_share"] * n, r["beats_held_count"])
            a.compare(
                "panel_bits",
                r["mean_doublings_vs_held"],
                (r["mean_log_growth"] - r["mean_log_growth_held"]) / np.log(2),
            )
            for k in ("p_fall", "p_depth", "p_growth"):
                a.compare("panel_shift_grid", r[k] * denom, round(r[k] * denom))
    for name, all_r in a.groups[1].items():
        for k, v in all_r.items():
            if k.startswith("p_") or "shifted" in k or "median" in k:
                continue
            both = np.array([g[name][k] for g in a.groups[2:]])
            if k in ("assets", "beats_held_count"):
                pred = both.sum()
            elif k.startswith(("max_dd", "mean_depth")):
                pred = np.expm1(np.average(np.log1p(both), weights=[312, 171]))
            else:
                pred = np.average(both, weights=[312, 171])
            if name == VOL and k == "beats_constant_growth_share":
                a.result["nonadditive_panel_win_count"] = {
                    "strategy": name,
                    "metric": k,
                    "all_483": round(v * 483),
                    "subgroup_sum": round(pred * 483),
                    "share_error": abs(v - pred),
                }
            else:
                a.compare("panel_recomposition", pred, v)
    a.result["panel_protection_and_no_growth_drag"] = {
        k: [
            name
            for name, r in g.items()
            if r["p_fall"] < 0.05
            and r["max_dd"] > r["max_dd_constant"]
            and r["mean_log_growth"] >= r["mean_log_growth_constant"]
        ]
        for k, g in zip(("markets", "coins"), a.groups)
    }


def fills(w, gross, cost=C):
    """One segment per fill. Mark individual sleeves to market until next order."""
    m = len(w)
    if np.all((w < 1e-9) | (w > 1 - 1e-9)):
        side = w.argmax(1)
        switches = np.flatnonzero(np.diff(side)) + 1
        flow = gross[np.arange(m), side]
        flow[0] *= 1 - cost[side[0]]
        flow[switches] *= (1 - cost[side[switches]]) * (1 - cost[side[switches - 1]])
        count = len(switches)
        return START * np.r_[1, flow.cumprod()], count * 252 / m, count
    starts = np.r_[0, np.flatnonzero(abs(np.diff(w, axis=0)).sum(1) > 1e-9) + 1]
    seg = np.searchsorted(starts, np.arange(m), side="right") - 1
    prices = np.vstack([np.ones(3), gross.cumprod(0)])
    before = prices[1:] * (w[starts] / prices[starts])[seg]
    values = before.sum(1)
    ends = np.r_[starts[1:], m] - 1
    drift = before[ends[:-1]] / values[ends[:-1], None]
    size = abs(w[starts[1:]] - drift)
    one_way = size.sum(1) / 2
    charges = np.r_[cost @ w[0], size @ cost]
    base = np.cumprod(np.r_[START, values[ends[:-1]]] * (1 - charges))
    return np.r_[START, base[seg] * values], one_way.sum() * 252 / m, int((one_way > 1e-4).sum())


def shifts(w, gross):
    """All 1,712 rotations in parallel. Separate dollar ledger from fills()."""
    offs = np.arange(21, N - 20)
    pos = N - offs
    peak = np.full(len(offs), float(START))
    dd = np.zeros(len(offs))
    if np.all((w < 1e-9) | (w > 1 - 1e-9)):
        ids = np.tile(w.argmax(1), 2)
        asset = ids[pos]
        v = START * (1 - C[asset])
        for i, g in enumerate(gross):
            other = ids[pos + i]
            v *= g[other] * np.where(asset == other, 1.0, (1 - C[asset]) * (1 - C[other]))
            asset = other
            peak = np.maximum(peak, v)
            dd = np.minimum(dd, v / peak - 1)
    else:
        # A change in the target schedules a fill, even at the wrap point.
        changed = np.flatnonzero(abs(w - np.roll(w, 1, axis=0)).sum(1) > 1e-9)
        x, y, z = (w[pos] * (START * (1 - w[pos] @ C))[:, None]).T.copy()
        for i, (r, s, t) in enumerate(gross):
            if i:
                rows = (i - changed) % N - 21
                ok = (rows >= 0) & (rows < len(offs))
                k = rows[ok]
                b, h, l = w[changed[ok]].T * v[k]
                fee = C[0] * abs(b - x[k]) + C[1] * abs(h - y[k]) + C[2] * abs(l - z[k])
                f = 1 - fee / v[k]
                x[k], y[k], z[k] = b * f, h * f, l * f
            x *= r
            y *= s
            z *= t
            v = x + y + z
            peak = np.maximum(peak, v)
            dd = np.minimum(dd, v / peak - 1)
    return v, dd


def tail(x):
    return (1 + np.count_nonzero(x >= -1e-12)) / (1 + len(x))


def timing(cal, prices, i):
    rel = np.log(prices[:, 0] / prices[:, 1])
    end = cal + pd.Timedelta(days=30)
    ret = rel[cal.searchsorted(end, side="right") - 1] - rel
    cuts = np.log1p(np.arange(-3, 4) / 10)
    history = ret[(cal >= "2012-01-01") & (end <= "2019-12-31")]
    gap = ret[(cal >= cal[i]) & (end <= cal[-1])]
    freq = np.bincount(np.searchsorted(cuts, history, side="right"), minlength=8) / len(history)
    return gap, -np.log2(freq[np.searchsorted(cuts, gap, side="right")])


def timing_tests(a, w, r):
    gap, wt = a.timing
    b = w[: len(gap), 0]
    for key, weight in [("score", wt), ("plain_score", np.ones_like(wt))]:
        up, dn = weight * (gap > 0), weight * (gap < 0)
        coeff = up / up.sum() - dn / dn.sum()
        # Circular correlation: sum_i coeff[i] * b[i-offset].
        dist = np.fft.ifft(np.fft.fft(coeff) * np.fft.fft(b).conj()).real
        a.compare("timing", dist[0], r[key])
        a.compare("timing_p", tail(dist[21:-20] - dist[0]), r["p_" + key], 0)
    a.compare("timing", np.average(np.where(gap > 0, b, 1 - b), weights=wt), r["weighted_hits"])


def trend_data(lp):
    s = pd.Series(lp)
    d = s.diff()
    vol = d.rolling(252, 126).std() + 1e-9
    features = [(s - s.shift(k)) / (np.sqrt(k) * vol) for k in (21, 63)]
    features.extend(
        [
            (s - s.rolling(200, 100).mean()) / (np.sqrt(200) * vol),
            np.log((d.rolling(21, 10).std() + 1e-9) / vol),
        ]
    )
    x, y, z, v = np.clip(np.array(features), -5, 5)
    asym = (d.clip(upper=0) ** 2).rolling(63, 31).sum() / ((d**2).rolling(63, 31).sum() + 1e-12)
    downside = np.clip(2 * asym.to_numpy() - 1, -1, 1)
    sg = np.sqrt(21 * (d**2).ewm(halflife=30, min_periods=60).mean()).to_numpy()
    ema = s.ewm(span=21, min_periods=10).mean().to_numpy()
    med = pd.Series(sg).rolling(504, 126).median().to_numpy()
    return {
        "lp": np.asarray(lp),
        "sg": sg,
        "med": med,
        "ema": ema,
        "z": np.nan_to_num(z),
        "trend": np.nan_to_num(0.25 * x + 0.35 * y + 0.4 * z),
        "kel": np.nan_to_num(0.3 * x + 0.4 * y + 0.3 * z),
        "v": np.nan_to_num(v),
        "ve": np.nan_to_num(v) + np.nan_to_num(downside),
    }


def banded(x, band, edges=False):
    ans = np.empty(len(x))
    cur = x[0]
    for i, val in enumerate(x):
        if abs(val - cur) >= band - 1e-9 or (edges and val in (0, 1)):
            cur = val
        ans[i] = cur
    return ans


def simple(d):
    lp, sg, med = d["lp"], d["sg"], d["med"]
    prior = pd.Series(lp).rolling(22, 1).max().to_numpy()
    hi = lp[0]
    on = True
    stop = np.empty(len(lp))
    for i, px in enumerate(lp):
        if on:
            hi = max(px, hi)
            if px <= hi - 1.5 * sg[i]:
                on = False
        elif px >= prior[i]:
            on, hi = True, px
        stop[i] = on
    return stop, banded(np.where((sg > 1e-8) & np.isfinite(med), np.minimum(1, med / sg), 1), 0.1)


def regime(d, risk, p):
    t, v, cut = d["trend"], d["ve"], p["stress_cut"]
    z = np.zeros_like(t) if risk is None else risk
    hot = (z > cut) | (v > p["vol_cut"])
    low = p["trend_exit"] + 0.25 * hot
    sell = (t < low) | ((z > cut + 0.75) & (t < 0.25))
    buy = (t > p["trend_enter"] + 0.35 * hot) & (z <= cut + 0.5)
    live = np.ones(len(t), bool)
    for i in range(len(t)):
        live[i] = not sell[i] if live[i - 1] else buy[i]
    zpen = 0 if risk is None else 0.5 * np.maximum(0, z - cut + 0.5)
    w = live * np.exp(-0.6 * np.maximum(0, v - 0.15) - zpen) / (1 + np.exp(2 * (low - t)))
    return banded(np.where(w < 0.15, 0, np.where(w > 0.85, 1, w)), p["band"], True)


def stress_model(cal, lp, e, drift, sg):
    # Refit every 21 sessions on completed 30-calendar-day targets only.
    end = cal + pd.Timedelta(days=30)
    known = cal.searchsorted(end, side="right") - 1
    y = lp[known] - lp
    known[end > cal[-1]] = len(cal) + 1
    count = known.searchsorted(np.arange(len(cal)), side="right")
    ms = np.cumsum(y[:, 1])[np.maximum(0, count - 1)] / np.maximum(count, 1)
    ms[:300] = np.nan
    base = np.column_stack([drift, ms])
    residual = np.clip((y - base) / (sg + 1e-9), -3, 3)
    pred = base.copy()
    for col, pat in enumerate((r"^RISK\.", r"^(RISK|MSCI)\.")):
        x = e.filter(regex=pat).to_numpy(float)
        for i in range(cal.searchsorted("2014-01-02"), len(cal), 21):
            ok = (known <= i) & np.isfinite(residual[:, col])
            if ok.sum() < 300:
                continue
            use = np.isfinite(x[ok]).sum(0) >= 200
            fit = x[ok][:, use]
            mu, sd = np.nanmean(fit, 0), np.nanstd(fit, 0) + 1e-9
            norm = lambda a, mu=mu, sd=sd: np.nan_to_num(np.clip((a - mu) / sd, -4, 4))
            mat = norm(fit)
            coef = np.linalg.solve(
                mat.T @ mat + 0.3 * len(mat) * np.eye(use.sum()), mat.T @ residual[ok, col]
            )
            pred[i : i + 21, col] += sg[i : i + 21, col] * (norm(x[i : i + 21, use]) @ coef)
    return np.expm1(np.nan_to_num(pred))


def history(a, cut=False):
    def read(name):
        return pd.read_pickle(a.file(name + ".pkl"))

    p, e, drift = read("round7/cut7" if cut else "round7/full7")["A"]["btc"]
    cal = p.index
    prices = p[COINS].to_numpy(float)
    logp = np.log(prices[:, :2])
    d = trend_data(logp[:, 0])
    sg = np.column_stack([d["sg"], trend_data(logp[:, 1])["sg"]])
    risk = e[["RISK." + k for k in ("stress", "stress21", "credit", "term")]]
    risk = (
        ((risk - risk.expanding().mean()) / (risk.expanding().std(ddof=0) + 1e-9))
        .clip(-4, 4)
        .fillna(0)
        .mean(axis=1)
        .to_numpy(copy=True)
    )
    risk[:260] = 0
    d.update(
        p=p,
        cal=cal,
        prices=prices,
        e=e,
        risk=risk,
        sm=sg[:, 1],
        bill=p.TBILL.pct_change(21).fillna(0).to_numpy(),
        up=(prices[:, :2] > p[COINS[:2]].rolling(200).mean().to_numpy()),
        ridge=stress_model(cal, logp, e, drift, sg),
    )
    proxy = np.where(d["med"] > 1e-6, d["sg"] / d["med"], 1.0)
    d.update(proxy=proxy, storm=proxy)
    if not cut:
        b = read("round11/bitcoin11")
        st, u = b["chance"]["Storm index"], b["usual"]
        d["storm"] = np.where(np.isfinite(st) & (u > 1e-6), st / np.maximum(u, 1e-6), 1.0)
        d["stress"] = read("round6/wave2")["avg"]["RISK"][: len(cal)]
        d["rhythm"] = np.expm1(drift + d["sg"] * read("round7/z7")["Z"]["btc"]["RHYTHM"][: len(cal)])
    net = read("round9/models9cut" if cut else "round9/models9")
    expert = {k: np.where(np.isfinite(v), v, 1 / 7) for k, v in net["experts"].items()}
    prob = np.array([net["nets"][i, True][0][: len(cal)] for i in range(1 if cut else 9)])
    prob = np.where(np.isfinite(prob), prob, expert["Usual growth"])
    prob = (np.concatenate([prob, prob.mean(0, keepdims=True)]) + expert["Learned rhythm"]) / 2
    vals = net["nets"][0, True][1]
    for key, years in [("lead", np.where(cal.year < 2020, 2019, 2020)), ("annual", cal.year)]:
        classes = np.array([vals[max(min(vals), min(max(vals), y))] for y in years])
        d[key] = np.expm1(drift + d["sg"] * (prob * classes).sum(2))
    return d


def relative(b, m):
    spread = b - m
    cross = (abs(spread) >= 0.5 * abs(m)) & (spread != 0)
    last = np.maximum.accumulate(np.where(cross, np.arange(1, len(b) + 1), 0))
    choice = np.r_[1, (spread < 0).astype(int)][last]
    return np.where((b < 0) & (m < 0), 2, choice)


def hysteresis(b, s, m, sg, p):
    cash = (m < 0) & (np.minimum(b, s) < 0)

    def warn(x):
        return ((x < m) & (m - x >= p["exit_threshold"] * abs(m))) | ((x < 0) & (m < 0))

    alarm = warn(s)
    streak = np.arange(1, len(m) + 1) - np.maximum.accumulate(np.where(alarm, 0, np.arange(1, len(m) + 1)))
    sell = warn(b) | (streak >= p["confirm_out"])
    crash = np.minimum(b, s) < -1.5 * sg
    buy = ~cash & (np.minimum(b, s) > m) & (np.minimum(b, s) - m >= p["enter_threshold"] * abs(m))
    side = np.empty(len(m), int)
    last = -p["min_hold"]
    old = 1
    for i in range(len(m)):
        ready = i - last >= p["min_hold"]
        defense = 1 + int(cash[i])
        if old == 0:
            new = defense if crash[i] or (ready and sell[i]) else 0
        else:
            new = (0 if buy[i] else defense) if ready else old
        if i == 0 or old != new:
            last = i
        old = side[i] = new
    return EYE[side]


def kelly(b, m, sg, sm, bill, storm, p):
    eb, em = b - bill, m - bill
    drag = p["gamma"] * np.maximum(0, storm - 1)
    halve = (em > 0) & (em / (sm + 1e-6) > eb / (sg + 1e-6))
    btc = np.clip(
        p["k_frac"] * eb * np.where(halve, 0.5, 1) / (np.maximum(sg**2, 0.04**2) * (1 + drag)), 0, 1
    )
    msci = (1 - btc) * np.clip(p["k_frac"] * em / (np.maximum(sm**2, 0.015**2) * (1 + 0.5 * drag)), 0, 1)
    w = np.column_stack([btc, msci, np.maximum(0, 1 - btc - msci)])
    w /= w.sum(1, keepdims=True)
    last = 0
    for i in range(1, len(w)):
        if (
            abs(btc[i] - btc[last]) + abs(msci[i] - msci[last]) + abs(w[i, 2] - w[last, 2])
            >= p["band"] - 1e-9
        ):
            last = i
        else:
            w[i] = w[last]
    return w


def ladder(lp, sg, ema, clear, p, panel=False):
    hi = lp[0]
    step = p["ladder_days"]
    full = 3 * step
    counter = full
    out = np.zeros(len(lp))
    for i, px in enumerate(lp):
        hi = max(hi, px)
        floor = hi - p["dd_mult"] * (sg[i] if sg[i] > 1e-4 else 0.06)
        if counter == full:
            if px <= floor:
                counter = 0
        elif not clear[i] or (panel and not px >= ema[i]):
            counter = 0
        elif px >= ema[i]:
            counter += 1
            if counter == full:
                hi = px
        if clear[i]:
            out[i] = (counter // step) / 3
        elif not panel and px < floor:
            hi = max(px, ema[i])
    return out


def split(w, shares):
    return np.column_stack([w, (1 - w) * shares, (1 - w) * ~shares])


def decisions(d, lo, hi, lag, lock, seed=-1, causal=False):
    ix = slice(lo - lag, hi - lag)
    fs = d["ridge" if causal else "stress"][ix]
    b = d["annual" if causal else "lead"][seed, ix]
    s, m = fs.T
    sg, sm, lp, ema, bill, storm, z = (d[k][ix] for k in ("sg", "sm", "lp", "ema", "bill", "storm", "z"))
    shares = d["up"][ix, 1]
    lead, stress = relative(b, m), relative(s, m)
    joint = np.where(lead == 0, stress, lead)
    ans = {
        LEAD: EYE[lead],
        STRESS: EYE[stress],
        JOINT: EYE[joint],
        HYS: hysteresis(b, s, m, sg, lock[HYS]),
        KEL: kelly(np.minimum(b, s), m, sg, sm, bill, storm, lock[KEL]),
    }
    for name, pos in [
        (COOL, joint),
        (DRF, np.where((stress == 0) & (z <= -0.25), np.where(shares, 1, 2), stress)),
    ]:
        w = ladder(lp, sg, ema, pos == 0, lock[name])
        ans[name] = split(w, np.where(pos == 0, shares, pos == 1))
    if seed == -1 or causal:
        p = lock[REG]
        if "reg" not in d:
            d["reg"] = regime(d, d["risk"], p)
        ans[REG] = split(d["reg"][ix], shares & (d["risk"][ix] < p["stress_cut"] + 0.5))
    if seed != -1:
        return ans
    if "stop" not in d:
        d["stop"], d["vol"] = simple(d)
    mon = d["cal"][lo:hi].month.to_numpy()
    mix = 0.5 + 2e-7 * (np.r_[0, np.diff(mon) != 0].cumsum() % 2)
    trend = np.expm1(np.clip(0.25 * sg * d["kel"][ix], -0.5, 0.5))
    ans.update(
        {
            HOLD: EYE[np.zeros(len(m), int)],
            MIX: split(mix, np.ones(len(m), bool)),
            MA: split(d["up"][ix, 0], shares),
            STOP: split(d["stop"][ix], shares),
            VOL: split(d["vol"][ix], shares),
            RHY: EYE[relative(d["rhythm"][ix], m)],
            KRF: kelly(np.minimum(trend, s), m, sg, sm, bill, storm, lock[KRF]),
        }
    )
    return ans


def truncation(a, full, i):
    cut = history(a, True)
    n = len(cut["cal"])
    require(str(cut["cal"][-1].date()) == "2022-12-30" and n - 2 - i == 754, "cut date")
    for k in ("prices", "risk", "trend", "ve", "sg"):
        a.compare("cut_inputs", np.nan_to_num(full[k][:n]), np.nan_to_num(cut[k]), 0)
    a.compare("ridge_before_cut", full["ridge"][: n - 1], cut["ridge"][:-1], 0)
    a.result["excluded_last_close_ridge_diff"] = abs(full["ridge"][n - 1] - cut["ridge"][-1]).tolist()
    a.compare("cut_context", np.nan_to_num(full["e"].to_numpy()[:n]), np.nan_to_num(cut["e"].to_numpy()), 0)
    paths = [decisions(d, i, n - 2, 1, a.lock, 0, True) for d in (full, cut, dict(full, storm=full["proxy"]))]
    aliases = {JOINT: "Joint OR-Alarm (causal)", STRESS: "Market Stress (causal)"}
    for k in [JOINT, STRESS, HYS, KEL, COOL, REG, KEL + " (causal_vol_storm)"]:
        diff = abs(paths[0][k] - paths[1][k]) if k in paths[0] else abs(paths[2][KEL] - paths[1][KEL])
        rec = a.trunc["strategies"][aliases.get(k, k)]
        a.compare(
            "cut_rules",
            [diff.max(), (diff.max(1) > 1e-12).sum()],
            [rec["max_weight_diff"], rec["differing_days"]],
        )
    a.result["cut_scope"] = {
        "first_decision": str(cut["cal"][i - 1].date()),
        "last_decision": str(cut["cal"][n - 4].date()),
        "last_execution": str(cut["cal"][n - 3].date()),
        "rule_rows": 7,
        "neural": "flags only; no refits",
    }


def discrete_q(a, g):
    # The sampled one-hot observations already force three switches. Exhaust
    # the switch dates between samples, without using the published terminal.
    z = np.array([a.curves["allocations"][Q][k] for k in COINS]).T
    y = z.argmax(1)
    flips = np.flatnonzero(np.diff(y))
    require(len(flips) == a.rows[Q]["trades"] == 3 and np.array_equal(EYE[y], z), "Q samples")
    candidates = [np.full(N, y[0])]
    for j in flips:
        new = []
        for path in candidates:
            for k in range(SAMPLE[j] + 1, SAMPLE[j + 1] + 1):
                side = path.copy()
                side[k:] = y[j + 1]
                v = fills(EYE[side], g)[0][SAMPLE[j + 1]]
                if abs(v - a.curves["equity_usd"][Q][j + 1]) <= 0.05:
                    new.append(side)
        candidates = new
    require(len(candidates) == 1, "unique Q path")
    path = candidates[0]
    a.result["Q_inference"] = {
        "switches": (np.flatnonzero(np.diff(path)) + 1).tolist(),
        "source": "Unique lag-0 one-hot path from sample weights, intermediate equity and trade count; test delayed path with first action padded.",
    }
    return [EYE[np.pad(path, (k, 0), mode="edge")[:N]] for k in range(6)]


def drawdown(v):
    return v / np.maximum.accumulate(v) - 1


def validation(a, d, end):
    grids = {
        HYS: {
            "exit_threshold": [0.25, 0.5],
            "enter_threshold": [0.5, 0.75, 1],
            "confirm_out": [1, 2, 3],
            "min_hold": [5, 10, 15, 21],
        },
        KEL: {"k_frac": [0.25, 0.5, 0.75, 1], "gamma": [0, 0.5, 1], "band": [0.1, 0.15, 0.2]},
        COOL: {"dd_mult": [1.5, 2, 2.5], "ladder_days": [5, 10, 15]},
        REG: {
            "trend_enter": [0, 0.25, 0.5],
            "trend_exit": [-0.5, -0.25, 0],
            "stress_cut": [-0.5, 0, 0.5],
            "vol_cut": [0.25, 0.5, 0.75],
            "band": [0.15],
        },
    }
    grids[KRF] = dict(grids[KEL], gamma=[0.5])
    grids[DRF] = grids[COOL]
    counts = {}
    for key, grid in grids.items():
        begin = d["cal"].searchsorted("2016-01-04" if key in (HYS, KEL, COOL) else "2014-01-02")
        g = d["prices"][begin + 1 : end + 1] / d["prices"][begin:end]
        scores = []
        for args in product(*grid.values()):
            params = dict(zip(grid, args, strict=True))
            if key == REG:
                trend = regime(d, d["risk"], params)
            trials = []
            for k in range(1, 7):
                sl = slice(begin - k, end - k)
                b = d["annual"][-1, sl]
                s, m = d["ridge"][sl].T
                sg = d["sg"][sl]
                shares = d["up"][sl, 1]
                if key == HYS:
                    w = hysteresis(b, s, m, sg, params)
                elif key in (KEL, KRF):
                    if key == KRF:
                        b = np.expm1(np.clip(0.25 * sg * d["kel"][sl], -0.5, 0.5))
                    w = kelly(np.minimum(b, s), m, sg, d["sm"][sl], d["bill"][sl], d["storm"][sl], params)
                elif key in (COOL, DRF):
                    st = relative(s, m)
                    if key == COOL:
                        lead = relative(b, m)
                        pos = np.where(lead == 0, st, lead)
                    else:
                        pos = np.where((st == 0) & (d["z"][sl] <= -0.25), np.where(shares, 1, 2), st)
                    x = ladder(d["lp"][sl], sg, d["ema"][sl], pos == 0, params)
                    w = split(x, np.where(pos == 0, shares, pos == 1))
                else:
                    w = split(trend[sl], shares & (d["risk"][sl] < params["stress_cut"] + 0.5))
                trials.append(fills(w, g))
            late = np.array([v[-1] for v, _, _ in trials])
            v, turn, trades = trials[0]
            dd = drawdown(v).min()
            score = np.log(late / START).mean() * 252 / len(g) + 0.5 * dd - 0.002 * turn
            scores.append((score, params, late[0], late.mean(), dd, trades))
        scores.sort(key=lambda t: -t[0])
        require(scores[0][1] == a.lock[key], key + " validation winner")
        counts[key] = len(scores)
        for j, record in enumerate(a.val["sweeps"].get(key, [])):
            score, params, final, mean, dd, trades = scores[j]
            require(params == record["params"], key + " validation order")
            a.compare("validation_score", score, record["val_score"])
            a.compare("validation_dd_trades", [dd, trades], [record["max_dd"], record["trades"]])
            a.compare("validation_usd", [final, mean], [record["final"], record["mean_later"]], 1e-6)
    a.result["replayed_validation_grids"] = counts


def random_discrete(a, gross):
    # Generate the same independent streams, but price via precomputed
    # per-asset cumulative log returns between random switching dates.
    logpx = np.vstack([np.zeros(3), np.log(gross).cumsum(0)])
    fee = np.log1p(-C)
    for seed, row in enumerate(a.rows.values()):
        rng = np.random.default_rng(1000 + seed)
        rate = max(1, row["trades"]) / N
        null = np.empty(10000)
        for i in range(len(null)):
            switch = rng.random(N) < rate
            switch[0] = True
            t = np.flatnonzero(switch)
            start = rng.integers(3)
            step = rng.integers(1, 3, len(t))
            step[0] = start
            side = step.cumsum() % 3
            entry = logpx[t, side]
            delta = logpx[t[1:], side[:-1]] - entry[:-1]
            null[i] = delta.sum() + logpx[-1, side[-1]] - entry[-1] + 2 * fee[side].sum() - fee[side[-1]]
        gap = (null - np.log(row["final"] / START)) / np.log(2)
        a.compare("random_discrete_p", tail(gap), row["p_chimp"], 0)
        a.compare("random_discrete_bits", -np.median(gap), row["doublings_vs_chimp"])


def replay(a):
    d = history(a)
    i = d["cal"].searchsorted(WINDOW[0])
    cal = d["cal"][i:]
    require(
        i == 2105 and len(cal) == N + 1 and list(cal[SAMPLE].strftime("%Y-%m-%d")) == a.curves["dates"],
        "raw dates",
    )
    gross = d["prices"][i + 1 :] / d["prices"][i:-1]
    a.timing = timing(d["cal"], d["prices"], i)
    truncation(a, d, i)
    validation(a, d, i - 1)
    random_discrete(a, gross)
    check = a.compare
    by_lag = [decisions(d, i, i + N, k, a.lock) for k in range(1, 7)]
    paths = {n: [x[n] for x in by_lag] for n in BENCH + A + [KRF, DRF]}
    paths[Q] = discrete_q(a, gross)
    extra = "round17/daily_actions.npz"
    if (a.root / extra).exists():
        with np.load(a.file(extra), allow_pickle=False) as archive:
            for k in B + SIG:
                w = archive[k]
                require(w.shape == (6, N, 3), "daily action layout")
                if k == Q:
                    check("Q_path", w, paths[Q], 0)
                paths[k] = w
    for s in range(9):
        per_seed = [decisions(d, i, i + N, k, a.lock, s) for k in range(1, 7)]
        for name in (LEAD, JOINT, HYS, KEL, COOL):
            curves = [fills(x[name], gross)[0] for x in per_seed]
            rec = a.rows[name]["seeds"]
            check(
                "seed_replay_usd",
                [curves[0][-1], np.mean([v[-1] for v in curves])],
                [rec["runs_final"][s], rec["runs_mean_later"][s]],
                1e-6,
            )
            check("seed_replay_dd", drawdown(curves[0]).min(), rec["runs_max_dd"][s])
    refs, starts, bits = {}, {}, {}
    month = cal[:-1].to_period("M")
    start_idx = np.r_[0, np.flatnonzero(month[1:] != month[:-1]) + 1][:60]
    require(str(month[start_idx[-1]]) == "2024-12", "start window")
    shuffled = gross[np.random.default_rng(17).permutation(N)]
    shuffle_result = {}
    for name, lags in paths.items():
        w = lags[0]
        r = a.rows[name]
        require(np.min(lags) >= -1e-8 and np.max(abs(np.sum(lags, axis=2) - 1)) < 1e-6, "simplex")
        v, turn, trades = fills(w, gross)
        late = np.array([fills(z, gross)[0][-1] for z in lags])
        check("lag_terminal_usd", late, r["later"], 1e-6)
        check("mean_later_usd", late.mean(), r["mean_later"], 1e-6)
        check("final_usd", v[-1], r["final"], 1e-6)
        check("trades", trades, r["trades"], 0)
        check("turnover", turn, r["ann_turnover"])
        check("mean_weights", w.mean(0), r["mean_weights"])
        dd = drawdown(v)
        check("drawdown", [dd.min(), dd.mean()], [r["max_dd"], r["mean_depth"]])
        check("calmar", np.expm1(np.log(v[-1] / START) * 252 / N) / (-dd.min() + 1e-9), r["calmar"])
        ret = np.diff(v) / v[:-1]
        exc = ret - (gross[:, 2] - 1)
        check("sharpe", 252 * exc.mean() / (np.sqrt(252) * exc.std() + 1e-12), r["sharpe"])
        check("volatility", np.sqrt(252) * ret.std(), r["vol"])
        monthlies = v[21:] / v[:-21] - 1
        check("tail_return", np.sort(monthlies)[: len(monthlies) // 20].mean(), r["worst_5pct_21d"])
        const = fills(np.broadcast_to(w.mean(0), w.shape), gross)[0]
        check("constant_usd", const[-1], r["constant_share_final"], 1e-6)
        check("constant_dd", drawdown(const).min(), r["constant_share_dd"])
        check("doublings", np.log2(v[-1] / a.rows[HOLD]["final"]), r["doublings_vs_btc"])
        check("equity_samples_usd", v[SAMPLE], a.curves["equity_usd"][name], 0.05)
        check("dd_samples", dd[SAMPLE], a.curves["drawdown"][name], 0.00005)
        check(
            "weight_samples",
            w[np.minimum(SAMPLE, N - 1)].T,
            [a.curves["allocations"][name][k] for k in COINS],
            0.00005 + 1e-12,
        )
        shifted, falls = shifts(w, gross)
        bits[name] = np.log2(v[-1])
        refs[name] = np.log2(shifted) - bits[name]
        check("shift_p", [tail(refs[name]), tail(falls - dd.min())], [r["p_itself"], r["p_fall"]], 0)
        check("shift_median_usd", np.median(shifted), r["shift_median_final"], 1e-6)
        check("shift_dd", np.median(falls), r["shift_median_dd"])
        check("shift_bits", -refs[name].mean(), r["doublings_vs_itself"])
        timing_tests(a, w, r)
        u = a.rob[name]
        check(
            "fees_usd",
            [fills(w, gross, C * k)[0][-1] for k in (0, 1, 2.5, 5)],
            list(u["cost_sensitivity"].values()),
            1e-6,
        )
        starts[name] = np.array([fills(w[k:], gross[k:])[0][-1] for k in start_idx])
        yearly = np.array([np.prod(1 + ret[cal[1:].year == yr]) - 1 for yr in range(2020, 2027)])
        check("annual", yearly, list(u["yearly_returns"].values()))
        shuffle_result[name] = round(float(fills(w, shuffled)[0][-1]), 2)
    for name in paths:
        for ref, key in [(JOINT, "vs_joint"), (STRESS, "vs_stress")]:
            paired = a.rows[name]["paired"][key]
            check("paired_p", tail(refs[name] - refs[ref]), paired["p_paired_shift"], 0)
            check("paired_doublings", bits[name] - bits[ref], paired["doublings_diff"])
        for ref, tag in [(HOLD, "btc"), (JOINT, "joint")]:
            ratio = starts[name] / starts[ref]
            m = a.rob[name]["monthly_starts_vs_" + tag]
            check("monthly_ratios", [ratio.min(), np.median(ratio)], [m["min_ratio"], m["median_ratio"]])
            check("monthly_wins", (ratio > 1).sum(), m["wins"], 0)
    a.result["raw_replay"] = {
        "names": list(paths),
        "daily_actions_missing": sorted(set(a.rows) - paths.keys()),
        "strategies": len(paths),
        "sessions": N,
        "delay_paths": len(paths) * 6,
        "shift_paths": len(paths) * 1712,
        "rule_seed_paths": 270,
        "monthly_paths": len(paths) * 60,
        "fee_paths": len(paths) * 4,
        "basis": "Prior-round cached features and forecasts; no training; continuous random tests checked via tail identities only.",
        "extra_diagnostic": "One joint daily return permutation, seed 17, fixed targets, not a published test.",
        "shuffled_final_usd": shuffle_result,
    }
    return d


PANEL = [MA, STOP, VOL, "REGIME_TREND_PURE", REG, KRF, DRF]


def signals(lp, risk, lock):
    z = trend_data(lp)
    px = pd.Series(np.exp(lp))
    ma = px.rolling(200, 100).mean()
    stop, vol = simple(z)
    trend = regime(z, None, lock[REG])
    combined = regime(z, risk, lock[REG])
    p = lock[KRF]
    size = p["k_frac"] * z["kel"] / np.maximum(0.5, np.exp(z["v"].clip(-2, 2))) ** 2
    kr = banded(np.where(np.isfinite(z["sg"]), size.clip(0, 1), 1), p["band"], True)
    dr = ladder(lp, z["sg"], z["ema"], z["z"] > -0.25, lock[DRF], True)
    return np.column_stack([ma.isna() | (px > ma), stop, vol, trend, combined, kr, dr]), z["sg"]


def markets(a, d):
    cal = d["cal"]
    risk = pd.Series(d["risk"], index=cal)
    t = np.arange(cal.searchsorted("2014-01-02"), len(cal) - 1)
    for path in sorted((a.root / "round9/data").glob("*.json")):
        raw = json.loads(a.file("round9/data/" + path.name).read_bytes())["chart"]["result"][0]
        bars = raw["indicators"]
        adj = bars.get("adjclose", [{}])[0].get("adjclose") or bars["quote"][0]["close"]
        day = (
            pd.to_datetime(raw["timestamp"], unit="s", utc=True)
            .tz_convert(raw["meta"]["exchangeTimezoneName"])
            .tz_localize(None)
            .normalize()
        )
        px = pd.Series(adj, index=day, dtype=float)
        px = px[px > 0].groupby(level=0).last()
        if len(px) < 1500:
            continue
        lp = np.log(px)
        z = risk.reindex(lp.index, method="ffill").fillna(0).to_numpy()
        targets, sg = signals(lp.diff().fillna(0).clip(-0.3, 0.3).cumsum().to_numpy(), z, a.lock)
        aligned = pd.DataFrame({"lp": lp, "sg": sg}).reindex(cal, method="ffill", limit=15)
        price = aligned.lp.to_numpy()
        active = np.isfinite(price[t] + price[t + 1] + aligned.sg.to_numpy()[t])
        w = pd.DataFrame(targets, index=lp.index).reindex(cal).ffill().fillna(1).to_numpy()
        yield t, active, np.diff(price)[t], w[t - 1], ~cal.isin(lp.index)[t]


def coin_data(a, d):
    cal = d["cal"]
    base = pd.read_pickle(a.file("round11/eval11.pkl"))
    names = base["keep"]
    labels = (
        pd.read_csv(a.file("round11/coins11.csv")).set_index("coin").loc[names, "delisted"].to_numpy(bool)
    )
    require(len(set(names)) == 483 and labels.sum() == 171, "coin membership")
    raw = json.loads(a.file("round11/data/coins.json").read_bytes())
    by_symbol = {k[:-4]: v for k, v in raw.items()}
    t = base["T"]
    require([str(cal[k].date()) for k in (t[0], t[-1])] == a.general["coins_483"]["window"], "coin dates")
    for j, key in enumerate(names):
        sym, _, part = key.partition("#")
        tab = by_symbol[sym]
        px = pd.Series(tab["close"], index=pd.to_datetime(tab["days"]), dtype=float)
        lp = np.log(px[px > 0].groupby(level=0).last())
        splits = (lp.index.to_series().diff().dt.days >= 3) & (lp.diff().abs() > np.log(3))
        lp = lp[splits.cumsum() == int(part or 1) - 1]
        region = np.flatnonzero((cal >= lp.index[0]) & (cal <= lp.index[-1]))
        day = cal[region]
        vec = lp.reindex(day, method="ffill").to_numpy()
        w = np.ones((len(cal), 7))
        q = signals(vec, d["risk"][region], a.lock)[0]
        ix = np.maximum.accumulate(np.where(day.isin(lp.index), np.arange(len(day)), 0))
        w[region] = q[ix]
        active = base["act"][:, j]
        rets = np.diff(base["LP"][:, j])[t]
        a.compare("coin_price_logs", vec, base["LP"][region, j])
        yield t, active, rets, w[t - 1], labels[j]


def log_scores(w, r, rf, fee):
    net = np.log1p(np.maximum(-0.95, w * r + (1 - w) * rf))
    net[1:] -= fee * abs(np.diff(w, axis=0))
    wealth = net.cumsum(0)
    depths = wealth - np.maximum.accumulate(np.maximum(0, wealth), axis=0)
    return depths.min(0), depths.mean(0), wealth[-1]


def shifted_asset(args):
    # Align a doubled strip of targets and its wrap-around fee schedule
    # to every requested offset. The first panel interval has no entry fee.
    w, r, rf, cost, size = args
    n = len(w)
    offsets = 28 + (7 * np.arange(size)) % (n - 56)
    idx = n - offsets
    rtn = (r - rf).ravel()
    outcomes = np.empty((size, 3, len(PANEL)))
    for j, row in enumerate(w.T):
        strip = np.tile(row, 2)
        fee = np.abs(np.diff(strip, prepend=strip[0])) * cost
        z = np.lib.stride_tricks.sliding_window_view(strip, n)
        fees = np.lib.stride_tricks.sliding_window_view(fee, n)
        for start in range(0, size, 64):
            at = idx[start : start + 64]
            v = z[at]
            v *= rtn
            v += rf.ravel()
            np.maximum(v, -0.95, out=v)
            np.log1p(v, out=v)
            v[:, 1:] -= fees[at, 1:]
            np.cumsum(v, axis=1, out=v)
            target = outcomes[start : start + 64, :, j]
            target[:, 2] = v[:, -1]
            v -= np.maximum(0, np.maximum.accumulate(v, axis=1))
            target[:, 0] = v.min(1)
            target[:, 1] = v.mean(1)
    return outcomes


def panels(a, d):
    bills = np.expm1(np.diff(np.log(d["prices"][:, 2])))
    audit = {}
    for group, generator, cost in [("markets", markets, 0.0007), ("coins", coin_data, 0.0022)]:
        result, subset, lengths, jobs = [], [], [], []
        gaps = stale = floored = 0
        for t, ok, lr, targets, tag in generator(a, d):
            idx = np.flatnonzero(ok)
            gaps += int(np.any(np.diff(idx) != 1))
            if group == "markets":
                stale += int(tag[ok].sum())
            else:
                subset.append(tag)
            lengths.append(len(idx))
            w = targets[ok]
            r, rf = np.expm1(lr[ok, None]), bills[t[ok], None]
            floored += int((r < -0.95).sum())
            jobs.append((w, r, rf, cost, 459 if group == "markets" else 279))
            average = w.mean(0)
            f, depth, growth = log_scores(w, r, rf, cost)
            fc, dc, gc = log_scores(np.broadcast_to(average, w.shape), r, rf, 0)
            fh, _, gh = log_scores(np.ones_like(w), r, rf, 0)
            result.append([average, f, depth, growth, fc, dc, gc, fh, gh])
        count = len(result)
        audit[group] = {
            "count": count,
            "noncontiguous": gaps,
            "active_intervals": sum(lengths),
            "log_return_floor_hits_held": floored,
            "active_stale_start_quotes": stale,
        }
        require(not gaps and min(lengths) > 56, "active span")
        with ThreadPool(processes=5) as pool:
            sims = np.stack(list(pool.map(shifted_asset, jobs)))
        samples = [(np.ones(count, bool), a.groups[0 if group == "markets" else 1])]
        if subset:
            samples += [(~np.array(subset), a.groups[2]), (np.array(subset), a.groups[3])]
        for mask, expected in samples:
            require(mask.sum() == expected[MA]["assets"], "panel asset count")
            avg, f, depth, g, fc, dc, gc, fh, gh = np.array(result)[mask].transpose(1, 0, 2)
            gain = (g - gh) / np.log(2)
            scores = {
                "mean_share": avg.mean(0),
                "max_dd": np.expm1(f.mean(0)),
                "max_dd_held": np.expm1(fh.mean(0)),
                "max_dd_constant": np.expm1(fc.mean(0)),
                "mean_depth": np.expm1(depth.mean(0)),
                "mean_depth_constant": np.expm1(dc.mean(0)),
                "mean_log_growth": g.mean(0),
                "mean_log_growth_held": gh.mean(0),
                "mean_log_growth_constant": gc.mean(0),
                "median_doublings_vs_held": np.median(gain, axis=0),
                "mean_doublings_vs_held": gain.mean(0),
                "beats_held_count": (g > gh).sum(0),
                "beats_held_share": (g > gh).mean(0),
                "smaller_fall_than_constant_share": (f > fc + 1e-9).mean(0),
            }
            rotations = len(range(0, int(np.max(np.array(lengths)[mask])) - 56, 7))
            null = sims[mask, :rotations].mean(0)
            scores["max_dd_shifted"] = np.expm1(null[:, 0].mean(0))
            scores["mean_log_growth_shifted"] = null[:, 2].mean(0)
            for i, (obs, metric) in enumerate([(f, "p_fall"), (depth, "p_depth"), (g, "p_growth")]):
                ps = (1 + (null[:, i] >= obs.mean(0) - 1e-12).sum(0)) / (1 + rotations)
                a.compare("panel_replay_p", ps, [expected[n][metric] for n in PANEL], 0)
            for k, value in scores.items():
                a.compare("panel_replay_" + group, value, [expected[n][k] for n in PANEL])
            strict = (g > gc).sum(0)
            stable = (g > gc + 1e-9).sum(0)
            published = np.rint(
                [expected[n]["beats_constant_growth_share"] * mask.sum() for n in PANEL]
            ).astype(int)
            tied = (abs(g - gc) <= 1e-9).sum(0)
            require(np.all((stable <= published) & (published <= stable + tied)), "growth ranks outside ties")
            audit[str(mask.sum())] = {
                "strict_constant_wins": strict.tolist(),
                "wins_beyond_1e_9": stable.tolist(),
                "near_ties": tied.tolist(),
                "published_wins": published.tolist(),
                "shift_count": len(range(0, int(np.max(np.array(lengths)[mask])) - 56, 7)),
            }
    a.result["raw_panel"] = {
        "order": PANEL,
        "groups": audit,
        "scope": "Rule metrics and rotations replayed; neural aggregates and p-value grids checked, not regenerated.",
    }


def probes(a):
    info = a.info
    surfaces = info["decision_surfaces"]
    net = surfaces[B[1]]
    gap = np.array(net["w_BTC_when_holding_BTC"]) - net["w_BTC_when_holding_TBILL"]
    a.compare("probe_gap", gap, net["hysteresis_gap"], 0.000151)
    a.compare(
        "probe_gap_summary",
        [gap.mean(), gap.max()],
        [net["mean_hysteresis_gap_btc_weight"], net["max_hysteresis_gap_btc_weight"]],
        0.000151,
    )
    sal = info["tdnn_temporal_profile"]
    matrix = np.array([sal["saliency_matrix"][k] for k in sal["channels"]])
    a.compare("saliency_sums", matrix.sum(0), sal["total_saliency_by_lag"], 0.000046)
    a.compare(
        "saliency_channel_sums",
        matrix.sum(1),
        [sal["channel_total_saliency"][k] for k in sal["channels"]],
        0.000321,
    )
    graph = info["neat_evolved_graphs"]["ensemble_9seeds_pre2020_summary"]
    require(
        len(graph["edge_counts"]) == 9 and max(graph["edge_counts"]) == graph["max_edges_observed"] == 20,
        "edge budget",
    )
    a.compare("neat_edge_mean", np.mean(graph["edge_counts"]), graph["mean_edges"], 0.005)
    a.result["probe_lag_shares"] = (
        np.add.reduceat(sal["total_saliency_by_lag"], [0, 5, 21]) / np.sum(sal["total_saliency_by_lag"])
    ).tolist()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--round17-dir", type=Path, default=Path(__file__).parent / "../../round-17-policy")
    parser.add_argument("--data-dir", type=Path, help="Trusted cache root for earlier rounds")
    parser.add_argument("--output", type=Path, help="Write audit as JSON, otherwise print it")
    args = parser.parse_args()
    a = Audit()
    a.seals(args.round17_dir)
    offline(a, args.round17_dir)
    probes(a)
    a.result["mode"] = "offline"
    if args.data_dir:
        global pd
        import pandas as pd

        a.root = args.data_dir
        d = replay(a)
        panels(a, d)
        a.result["mode"] = "raw"
    text = json.dumps(a.result, indent=2, sort_keys=True, allow_nan=False)
    if args.output:
        args.output.write_text(text + "\n", encoding="utf-8")
    else:
        print(text)


if __name__ == "__main__":
    main()
