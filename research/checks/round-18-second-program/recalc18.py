#!/usr/bin/env python3.14
"""Independent Round 18 audit. The original programs are read as text only."""

import argparse
import ast
import hashlib
import json
import math
import os
import re
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

for opt in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[opt] = "1"

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "round-18-horizons"
COST = np.array([0.002, 0.0005, 0.0002])
INITIAL = 100000.0
NN = "STATEFUL_HYSTERESIS_NET"
DIFF = "DIFF_WEALTH_POLICY"
RIDGE = "RIDGE_RELATIVE_MATCHED_WH"
LOCK = "RIDGE_RELATIVE_LOCKED"
JOINT = "JOINT_OR_ALARM"
BTC = "BUY_HOLD_BTC"
EQ = "EQUAL_WEIGHT"
WINDOWS = (5, 21, 63, 126, 252, 504, 756)
HORIZONS = (1, 5, 21, 63, 126, 252)
END = "2019-12-31"
TOL = 1e-9


def require(ok, label):
    if not ok:
        raise ValueError(label)


class Audit:
    def __init__(self):
        self.out = {}
        self.counts = {}
        self.errors = []
        self.maximum = {}

    def compare(self, group, label, value, published, tolerance=TOL):
        delta = abs(float(value) - float(published))
        require(math.isfinite(delta), label)
        self.counts[group] = self.counts.get(group, 0) + 1
        self.maximum[group] = max(delta, self.maximum.get(group, 0.0))
        if delta > tolerance:
            self.errors.append(
                {
                    "group": group,
                    "field": label,
                    "computed": float(value),
                    "reference": float(published),
                    "error": delta,
                    "tolerance": tolerance,
                }
            )

    def summary(self):
        return {
            "checks": sum(self.counts.values()),
            "comparisons": self.counts,
            "max_abs_error_by_group": self.maximum,
            "max_abs_error_excluding_display": max(
                v for k, v in self.maximum.items() if k != "display"
            ),
            "exceptions": len(self.errors),
            "discrepancies": self.errors,
        }


def archive(a):
    lines = (SOURCE / "HASHES.txt").read_text().splitlines()
    hashes = {line.split()[1]: line.split()[0] for line in lines}
    require(
        len(lines) == len(hashes) == 12 and lines[0].endswith("  PLAN.txt"), "manifest"
    )
    for name, digest in hashes.items():
        require(Path(name).name == name, "nonlocal manifest entry")
        require(
            hashlib.sha256((SOURCE / name).read_bytes()).hexdigest() == digest, name
        )
    files = ["val18.json", "test18.json", "controls18.json", "ablation18.json"]
    embedded = {
        file: hashes["PLAN.txt"] in (SOURCE / file).read_text() for file in files
    }
    a.out["seals"] = {
        "verified": 12,
        "plan_sha256": hashes["PLAN.txt"],
        "plan_line_one": (SOURCE / "PLAN.txt").read_text().splitlines()[0],
        "embedded_plan_digest": embedded,
        "shared_manifest_verified": files,
    }
    trees = {
        Path(name).stem: ast.parse((SOURCE / name).read_text())
        for name in hashes
        if name.endswith(".py")
    }
    require(len(trees) == 6, "source count")
    v = trees["val18"]
    require(
        not any(
            isinstance(n, ast.ImportFrom) and n.module == "test18" for n in ast.walk(v)
        ),
        "test import",
    )
    require(
        not any(
            isinstance(n, ast.Constant)
            and re.search(r"20[2-9]\d-\d\d-\d\d", str(n.value))
            for n in ast.walk(v)
            if not isinstance(n, ast.Constant)
            or not isinstance(n.value, str)
            or "\n" not in n.value
        ),
        "later date literal",
    )
    years = next(
        ast.literal_eval(n.value)
        for n in v.body
        if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == "VAL_PRED_YEARS"
    )
    require(years == list(range(2016, 2020)), "refit years")
    calls = [
        n
        for n in ast.walk(v)
        if isinstance(n, ast.Call) and ast.unparse(n.func) == "walkforward_predict"
    ]
    require(len(calls) == 2, "fit sites")
    for call in calls:
        kw = {arg.arg: ast.unparse(arg.value) for arg in call.keywords}
        require(
            ast.unparse(call.args[1]) == "ctx['cal_pre']"
            and kw["eval_years"] == "VAL_PRED_YEARS"
            and kw["max_train_cutoff_idx"] == "ctx['i19_end']",
            "validation fold bounds",
        )
    # Pin the audited slicing and mask expressions, not comments containing those words.
    checks = {
        "val18": [
            "n_pre = b['i19_end'] + 1",
            "cal_pre = b['cal'][:n_pre]",
            "R_pre = b['R_close'][:b['i19_end']]",
            "R_val = b['R_close'][i17:i19_end]",
            "R_val = ctx['R_pre'][i17:i19_end]",
            "px_pre = px_close[:n_pre]",
            "S_t2[:n_pre]",
            "S_raw[:n_pre]",
            "px_m[:n_pre]",
            "val_mask[i17:i19_end] = True",
        ],
        "data18": [
            "i19_end = idx_of(cal, '2019-12-31', side='right')",
            "max_origin = N - H",
            "valid_y[:max_origin] = True",
        ],
        "models18": [
            "cutoff = a - 1",
            "cutoff = min(cutoff, int(max_train_cutoff_idx))",
            "max_origin_k = cutoff - H",
            "cand_mask[max_origin_k + 1:] = False",
            "tr_idx = np.flatnonzero(cand_mask)",
            "last_mat_idx <= cutoff",
        ],
    }
    for module, lines in checks.items():
        nodes = {
            ast.unparse(n)
            for n in ast.walk(trees[module])
            if isinstance(n, (ast.Assign, ast.Subscript, ast.Compare))
        }
        for expr in lines:
            require(expr in nodes, expr)
    a.out["static"] = {
        "parsed": sorted(trees),
        "bounded_calls": len(calls),
        "refit_years": years,
        "verified_expressions": sum(map(len, checks.values())),
        "full_bundle_loaded": "cut=False" in ast.unparse(v),
        "scope": "Selection arrays bounded after full archive load; not physical isolation or a vintage audit.",
    }
    return [json.loads((SOURCE / f).read_text()) for f in files]


def summaries(a, val, test):
    for data, n, prefix in [(val, 753, "val"), (test, 1753, "test")]:
        for group, rows in data.items():
            if not isinstance(rows, dict):
                continue
            for name, row in rows.items():
                if not isinstance(row, dict):
                    continue
                port = row.get("portfolio", row)
                series = port.get("later_finals", port.get("delay_finals"))
                if series is None:
                    continue
                k = f"{prefix}/{group}/{name}"
                require(len(series) == 6, k)
                zero = port.get("lag0", port)
                growth = np.log(np.array(series) / INITIAL) * 252 / n
                for field, x in [
                    ("final", series[0]),
                    ("ann_log_growth", growth[0]),
                    ("cagr", math.expm1(growth[0])),
                    ("calmar", zero["cagr"] / (abs(zero["max_dd"]) + 1e-9)),
                ]:
                    a.compare("summary", k + "/" + field, x, zero[field])
                a.compare(
                    "summary", k + "/delay", np.mean(series), port["mean_0_5d_final"]
                )
                a.compare(
                    "summary",
                    k + "/growth",
                    growth.mean(),
                    port["mean_0_5d_ann_log_growth"],
                )
                if "val_score" in port:
                    auc = row.get("forecast", {}).get("mean_pairwise_auc", 0.5)
                    score = (
                        growth.mean()
                        - abs(zero["max_dd"]) / 2
                        - zero["ann_turnover"] / 500
                        + (auc - 0.5) / 2
                    )
                    a.compare("score", k, score, port["val_score"])
                    a.compare("score", k + "/outer", score, row["val_score"])
                else:
                    a.compare(
                        "summary",
                        k + "/lag5",
                        series[-1] / series[0],
                        port["lag5_vs_lag0_ratio"],
                    )
                    for scale, sub in port["fee_stress"].items():
                        a.compare(
                            "summary",
                            k + "/" + scale,
                            (sub["final"] / INITIAL) ** (252 / n) - 1,
                            sub["cagr"],
                        )
    for h in HORIZONS:
        best = max(
            WINDOWS, key=lambda w: val["grid_wx_h_neural"][f"W{w}_H{h}"]["val_score"]
        )
        require(best == val["best_W_per_H"][str(h)], f"window {h}")
    top = max(val["arch_horizon_table"].values(), key=lambda row: row["val_score"])
    require(
        val["locked_primary"] == test["locked_primary"]
        and all(
            top[k] == val["locked_primary"][k] for k in ("arch", "W", "H", "config")
        )
        and (top["arch"], top["W"], top["H"]) == (NN, 63, 252),
        "lock",
    )


def maturity(a, dates, val, ctrl):
    i, j = dates.get_loc("2017-01-03"), dates.get_loc(END)
    require(j - i == 753 and dates[j + 1] == pd.Timestamp("2020-01-02"), "calendar")
    cells = {}
    for h in HORIZONS:
        ref = ctrl["control_4_pre2020_label_maturity"]["horizons"][f"H={h}d"]
        for w in WINDOWS:
            key = f"W{w}_H{h}"
            starts = np.arange(max(w - 1, i), j - h + 1)
            due = dates[starts + h]
            leaks = int((due > END).sum())
            require(
                not leaks and str(due[-1].date()) == ref["last_maturity_date"] == END,
                key,
            )
            require(str(dates[starts[-1]].date()) == ref["last_origin_date"], key)
            for suffix in ("neural", "ridge_endpoint", "ridge_excursion"):
                rec = val["grid_wx_h_" + suffix][key]
                require((rec["W"], rec["H"]) == (w, h), key)
                a.compare(
                    "maturity",
                    key + "/" + suffix,
                    len(starts),
                    rec["forecast"]["n_obs"],
                )
                for yr in range(2016, 2020):
                    end = dates.searchsorted(f"{yr}-01-01") - 1
                    stamp = rec["max_train_label_maturity"].get(str(yr))
                    expected = str(dates[end].date()) if end - h - w + 2 >= 40 else None
                    require(stamp == expected, (key, yr, stamp, expected))
            cells[key] = {
                "n": len(due),
                "last_origin": ref["last_origin_date"],
                "label_maturity_ts": str(due[-1].date()),
                "leaks": leaks,
            }
    a.out["maturity"] = {
        "cells": cells,
        "leaky_labels": sum(x["leaks"] for x in cells.values()),
        "holdout_validation_intervals": int((dates[i + 1 : j + 1] > END).sum()),
        "last_return_endpoint": str(dates[j].date()),
    }


def bars(a, root, prices, ctrl):
    cal = prices.index

    def boundary(minutes):
        local = (cal + pd.Timedelta(minutes=minutes)).tz_localize("America/New_York")
        return local.as_unit("s").asi8

    with np.load(root / "round4/shared-data/btc-5min.npz", allow_pickle=False) as data:
        t = data["ts"]
        o, high, low, c, volume = (
            data[k].astype(float) for k in ("open", "high", "low", "close", "volume")
        )
    require(
        len(t) == 1575360 and (np.diff(t) == 300).all() and (volume >= 0).all(),
        "5m grid",
    )
    require(np.isfinite([o, high, low, c, volume]).all(), "nonfinite bar")
    edges = t.searchsorted(boundary(960))
    morning = t.searchsorted(boundary(570))
    size = np.diff(edges, prepend=0)
    total = np.zeros(len(cal))
    proxy, closing, opening = (prices.BTC.to_numpy(float, copy=True) for _ in range(3))
    typical = (high + low + c) / 3
    for k in np.flatnonzero(size):
        right = edges[k]
        s = slice(right - size[k], right)
        total[k] = np.add.accumulate(volume[s])[-1]
        proxy[k] = (
            np.average(typical[s], weights=volume[s]) if total[k] else typical[s].mean()
        )
        closing[k] = c[right - 1]
        if morning[k] < right:
            opening[k] = o[morning[k]]
    previous = closing[:-1]
    overnight = opening[1:] / previous - 1
    daytime = closing[1:] / opening[1:] - 1
    error = float(abs((1 + overnight) * (1 + daytime) - closing[1:] / previous).max())
    require(error < 1e-12, "overnight identity")
    ref = ctrl["control_2_5min_vw_proxy_and_return_decomposition"]
    mask = size >= 200
    stats = {
        "total_5m_bars": len(t),
        "zero_vol_bars": int(sum(volume == 0)),
        "sessions_with_5m_bars": int((size > 0).sum()),
        "zero_vol_sessions": int(((size > 0) & (total == 0)).sum()),
    }
    for k, v in stats.items():
        a.compare("bars", k, v, ref["btc_5min_archive_audit"][k])

    def spread(basis):
        d = (10000 * abs(proxy - basis) / basis)[mask]
        return {
            "median_bps": float(np.median(d)),
            "mean_bps": float(d.mean()),
            "p95_bps": float(np.percentile(d, 95)),
            "p99_bps": float(np.percentile(d, 99)),
        }

    report = spread(prices.BTC.to_numpy())
    for k, v in report.items():
        a.compare("bars", k, v, ref["vw_proxy_vs_close_abs_diff_bps"][k])
    text = (SOURCE / "README.md").read_text()
    values = re.search(
        r"median of `([\d.]+)` bps \(`mean ([\d.]+)` bps, `95th` percentile `([\d.]+)`",
        text,
    )
    for key, printed in zip(report, values.groups()):
        a.compare("display", key, report[key], printed, 0.05)
    a.out["bars"] = dict(
        **stats,
        eligible_sessions=int(mask.sum()),
        identity_max_error=error,
        vs_cached_ny_close=report,
        vs_last_observed_bar=spread(closing),
        partial_last_session=str(cal[-1].date())
        if t[-1] + 300 < boundary(960)[-1]
        else None,
    )
    return total


def channels(root, p, macro, volume):
    def yahoo(ticker):
        file = "round7" if ticker == "BIL" else "round6"
        info = json.loads((root / file / "data" / f"y_{ticker}.json").read_text())[
            "chart"
        ]["result"][0]
        date = pd.to_datetime(info["timestamp"], unit="s", utc=True).tz_convert(
            "America/New_York"
        )
        frame = pd.DataFrame(
            info["indicators"]["quote"][0], index=date.tz_localize(None).normalize()
        )
        adj = np.array(info["indicators"]["adjclose"][0]["adjclose"], dtype=float)
        frame["close"] *= (adj / frame.close).fillna(1)
        frame["close"] = frame.close.ffill().bfill()
        return (
            frame[~frame.index.duplicated(keep="last")]
            .sort_index()
            .reindex(p.index, method="ffill")
        )

    def anomaly(v):
        s = pd.Series(np.asarray(v)).fillna(0).clip(lower=0)
        ratio = (
            s.rolling(5, min_periods=1).mean() / s.rolling(63, min_periods=10).mean()
        )
        return (
            np.log(ratio.where((ratio > 0) & np.isfinite(ratio), 1))
            .clip(-4, 4)
            .to_numpy()
        )

    lp = np.log(p[["BTC", "MSCI", "TBILL"]])
    b, m, cash = (lp[col] for col in lp)
    shy = np.log(yahoo("SHY").close.ffill().bfill())
    daily = [x.diff().fillna(0) for x in (b, m, cash, shy)]
    relative = [
        (x.diff(d) - y.diff(d)).fillna(0)
        for x, y, d in ((b, m, 5), (b, cash, 21), (m, cash, 21))
    ]
    standardized = [
        x / x.rolling(63, min_periods=10).std().where(lambda z: z > 1e-7, 1)
        for x in daily + relative
    ]
    risk = [
        x.rolling(21, min_periods=5).std().fillna(f)
        for x, f in zip(daily, (0.01, 0.008))
    ]
    names = [
        "RISK.stress",
        "RISK.stress21",
        "RISK.credit",
        "RISK.term",
        "RATES.dollar",
        "RATES.slope",
    ]
    return np.column_stack(
        [
            *standardized,
            *risk,
            (b - b.rolling(252, min_periods=10).max()).fillna(0),
            anomaly(volume),
            anomaly(yahoo("SPY").volume) - anomaly(yahoo("BIL").volume),
            macro[names],
        ]
    )


def features(x, width):
    # Prefix moments, with the missing-sample count specific to each feature.
    def prefix(z):
        return np.vstack([np.zeros(x.shape[1]), np.cumsum(z, axis=0, dtype=float)])

    z = np.nan_to_num(x)
    count, one, two = map(prefix, (np.isfinite(x), z, z * z))
    end = np.arange(width, len(x) + 1)

    def mean(right, size):
        n = count[right] - count[right - size]
        return (one[right] - one[right - size]) / np.where(n > 0, n, np.nan)

    avg = mean(end, width)
    n = count[end] - count[end - width]
    var = (two[end] - two[end - width]) / np.where(n > 1, n, np.nan) - avg**2
    table = np.column_stack(
        [x[width - 1 :], mean(end, max(1, width // 4)), avg, np.sqrt(var.clip(min=0))]
    )
    output = {"tab": table.astype("f")}
    if width == 63:
        cuts = np.cumsum([6] * 6 + [3] * 7 + [1] * 6)
        blocks = [mean(end - width + r, r - l) for l, r in zip([0, *cuts], cuts)]
        output["seq"] = np.stack(blocks, axis=1).astype("f")
    return output


def targets(prices):
    logp = np.log(prices)
    daily = pd.DataFrame(logp).diff()
    sig = [
        (daily[i] - daily[2])
        .ewm(halflife=30, min_periods=10)
        .std()
        .fillna(f)
        .clip(lower=floor)
        for i, f, floor in [(0, 0.025, 0.005), (1, 0.01, 0.003)]
    ]
    risk = np.column_stack([*sig, np.full(len(logp), 0.002)]) * math.sqrt(252)
    # For each origin, locate the first exit from the open interval (-1.5, 1).
    paths = np.lib.stride_tricks.sliding_window_view(logp, 253, axis=0)
    g = paths[:, :, 1:] - paths[:, :, :1]
    raw = g[:, :, -1]
    y = ((raw - raw.mean(axis=1, keepdims=True)) / (risk[:-252] + 1e-4)).clip(-5, 5)
    leads = np.stack([g[:, 0] - g[:, 1:].max(axis=1), g[:, 1] - g[:, 2]], axis=1)
    hurdles = COST[:-1] + COST[1:]
    norm = (leads - hurdles[None, :, None]) / np.maximum(
        2 * hurdles, risk[:-252, :2] / 2
    )[:, :, None]
    first = np.argmax((norm >= 1) | (norm <= -1.5), axis=-1)
    hits = np.take_along_axis(norm, first[..., None], axis=-1)[:, :, 0] >= 1
    excursion = np.column_stack(
        [norm.max(axis=-1).clip(-4, 4), np.where(hits.any(axis=1), -0.5, 1.0)]
    )
    return raw, y, excursion, hits


def normalize(x):
    return x / x.sum(axis=-1, keepdims=True)


def folds(x, year, width, validation):
    data = features(x, width)
    first = 2016 if validation else 2019
    for y in range(first, 2020 if validation else 2027):
        start, stop = year.searchsorted([y, y + 1])
        train = start - 252 - width + 1
        arrays = {}
        for kind, samples in data.items():
            ref = samples[:train] if kind == "tab" else samples[:train, -1]
            enabled = np.isfinite(ref).sum(0) >= 20
            center = np.nanmean(ref, 0)
            scale = np.nanstd(ref, 0) + 1e-6

            def transform(sub, center=center, scale=scale, enabled=enabled):
                scaled = (sub - center) / np.where(scale > 1e-6, scale, 1.0)
                return np.nan_to_num(scaled.clip(-4, 4)) * enabled

            arrays[kind] = (
                transform(samples[:train]),
                transform(samples[start - width + 1 : stop - width + 1]),
            )
        yield y, start, stop, arrays


def ridge(blocks, y, width, n):
    q = np.full((n, 3), np.nan)
    for _, start, stop, arrays in blocks:
        train, test = arrays["tab"]
        x = np.column_stack([train, np.ones(len(train))])
        rhs = x.T @ y[width - 1 : start - 252]
        gram = x.T @ x
        gram.flat[:: len(gram) + 1] += np.r_[np.full(len(gram) - 1, 0.4 * len(x)), 1e-4]
        scores = (
            np.column_stack([test, np.ones(len(test))])
            @ np.linalg.solve(gram, rhs)
            / 0.65
        )
        q[start:stop] = normalize(
            np.exp((scores - scores.max(1, keepdims=True)).clip(-40, 0))
        )
    return q


def make_net(name):
    # Only the locked 63-session, 18-channel, 2x64 design is needed here.
    import torch as t
    from torch import nn

    linear, norm = nn.Linear, nn.LayerNorm

    class Network(nn.Module):
        def __init__(self):
            super().__init__()
            dim = 75 if name == NN else 72
            if name == "GRU_SEQ":
                self.read = nn.GRU(18, 64, batch_first=True)
                dim = 64
            elif name == "CLASSIC_TDNN":
                self.read = nn.Sequential(linear(72, 64), norm(64), nn.GELU())
                dim = 192
            elif name == "DILATED_MULTISCALE_TDNN":
                self.banks = nn.ModuleList([linear(72, 32), linear(72, 32)])
                dim = 64
            elif name == "SEQ2SEQ_WINDOW_TDNN":
                self.read = nn.Sequential(linear(54, 64), norm(64), nn.GELU())
                self.pool = linear(64, 1)
                dim = 128
            elif name == "PATCH_ATTENTION_NET":
                self.read = linear(18, 64)
                self.position = nn.Parameter(t.empty(1, 32, 64).normal_(std=0.02))
                self.split = linear(64, 192)
                self.merge = linear(64, 64)
                self.pre = norm(64)
                dim = 64
            self.base = nn.Sequential(
                linear(dim, 64), norm(64), nn.GELU(), nn.Dropout(0.12)
            )
            if name in (
                NN,
                DIFF,
                "DENSE_MLP",
                "RESNET_TABULAR",
                "DILATED_MULTISCALE_TDNN",
            ):
                self.layer = linear(64, 64)
                self.scale = norm(64)
            self.output = linear(64, 3)
            if name == NN:
                self.stay = linear(64, 1)
                nn.init.zeros_(self.stay.weight)
                nn.init.constant_(self.stay.bias, 1.1)
            if name in (NN, DIFF):
                nn.init.normal_(self.output.weight, std=0.05)
                nn.init.zeros_(self.output.bias)

        def forward(self, x, state=None):
            def taps(indices):
                return t.cat([x[:, -1 - i] for i in indices], dim=1)

            if name == NN:
                x = t.cat((x, state), 1)
            elif name == "GRU_SEQ":
                x = self.read(x)[0][:, -1]
            elif name == "CLASSIC_TDNN":
                x = t.cat(
                    [self.read(taps([j, j + 1, j + 2, j + 4])) for j in (0, 2, 4)], 1
                )
            elif name == "DILATED_MULTISCALE_TDNN":
                x = t.cat(
                    [
                        nn.functional.gelu(layer(taps(offsets)))
                        for layer, offsets in zip(
                            self.banks, ([0, 1, 2, 3], [0, 3, 6, 10])
                        )
                    ],
                    1,
                )
            elif name == "SEQ2SEQ_WINDOW_TDNN":
                lagged = nn.functional.pad(x, (0, 0, 2, 0))
                h = self.read(t.cat([lagged[:, j : j + 19] for j in (2, 1, 0)], 2))
                weights = self.pool(h).squeeze(2).softmax(1)
                x = t.cat([h[:, -1], (h * weights[:, :, None]).sum(1)], 1)
            elif name == "PATCH_ATTENTION_NET":
                h = self.pre(self.read(x) + self.position[:, :19])
                q, k, v = self.split(h).reshape(-1, 19, 3, 4, 16).unbind(2)
                att = (q[:, -1:].transpose(1, 2) @ k.permute(0, 2, 3, 1) / 4).softmax(
                    -1
                )
                x = h[:, -1] + self.merge((att @ v.transpose(1, 2)).reshape(-1, 64))
            z = self.base(x)
            if hasattr(self, "layer"):
                hidden = self.base[3](nn.functional.gelu(self.layer(self.scale(z))))
                z = hidden + z if name == "RESNET_TABULAR" else hidden
            logits = self.output(z)
            if name != NN:
                return logits
            keep = self.stay(z).sigmoid()
            return keep * state + (1 - keep) * logits.softmax(1)

        def path(self, rows, old=None):
            s = rows.new_full((len(rows), 3), 1 / 3) if old is None else old
            sequence = []
            for day in rows.unbind(1):
                s = self(day, s)
                sequence.append(s)
            return t.stack(sequence, 1)

    return Network()


def train(task):
    import torch as t

    t.set_num_threads(1)
    model, replicate, blocks, outcome, length = task
    result = np.full((length, 3), np.nan)
    state = None
    direct = model in (NN, DIFF)
    for yr, start, stop, inputs in blocks:
        key = 20261227 + 37 * yr + 7 * 252 + 1009 * replicate
        t.manual_seed(key)
        random = np.random.default_rng(key)
        net = make_net(model)
        opt = t.optim.AdamW(net.parameters(), lr=0.002, weight_decay=0.002)
        schedule = t.optim.lr_scheduler.CosineAnnealingLR(opt, 25, eta_min=0.002 * 0.15)
        x, future = map(t.from_numpy, inputs)
        target = t.tensor(outcome[62 : start - 252], dtype=t.float32)
        require(len(x) == len(target), "training sample length")
        for epoch in range(25):
            if model == NN:
                batches = [random.integers(len(x) - 63, size=(20, 1)) + np.arange(64)]
            else:
                order = (
                    np.roll(np.arange(len(x)), -random.integers(192))
                    if direct
                    else random.permutation(len(x))
                )
                batches = [order[i : i + 192] for i in range(0, len(order), 192)]
            for indices in batches:
                if len(indices) < 4:
                    continue
                opt.zero_grad()
                if direct:
                    allocation = (
                        net.path(x[indices])
                        if model == NN
                        else net(x[indices]).softmax(1)[None]
                    )
                    lag = t.cat(
                        [allocation[:, :1].detach(), allocation[:, :-1]], 1
                    ).flatten(0, 1)
                    u = allocation.flatten(0, 1)
                    g = target[indices].reshape(-1, 3)
                    gain = (u * ((g - g[:, 2:]) * (1 / math.sqrt(252)))).sum(1)
                    churn = ((u - lag).square() + 1e-8).sqrt() * u.new_tensor(COST)
                    utility = (
                        gain
                        - (1.5 / math.sqrt(252)) * churn.sum(1)
                        - 0.6 * t.relu(-gain).square()
                    )
                    loss = -(
                        utility - 0.008 * (u * u.clamp_min(1e-6).log()).sum(1)
                    ).mean()
                else:
                    loss = t.nn.functional.huber_loss(net(x[indices]), target[indices])
                loss.backward()
                t.nn.utils.clip_grad_norm_(net.parameters(), 2.0)
                opt.step()
            schedule.step()
        net.eval()
        with t.no_grad():
            if model == NN:
                prob = normalize(net.path(future[None], state)[0].numpy().astype(float))
                state = t.tensor(prob[-1:], dtype=t.float32)
            else:
                scores = net(future).numpy().astype(float) / (1 if direct else 0.7)
                prob = normalize(
                    np.exp((scores - scores.max(axis=1, keepdims=True)).clip(-40, 0))
                )
            result[start:stop] = prob
    return result


def positions(signals, start, stop, lag, direct):
    p = normalize(signals[start - lag : stop - lag])
    candidates = p if direct else normalize(p**1.85)
    distance = 0.045 if direct else 0.075 + 0.015 * math.log(253)
    hold = 1 if direct else 15
    last = np.zeros(len(p), dtype=int)
    anchor = 0
    for day in range(1, len(p)):
        move = np.abs(candidates[day] - candidates[anchor]).sum() / 2
        if (day - anchor >= hold and move >= distance) or (
            p[day, 2] >= 0.52 and candidates[anchor, 2] < 0.45 and move >= 0.10
        ):
            anchor = day
        last[day] = anchor
    return candidates[last], last == np.arange(len(last))


def benchmarks(root, p, drift, start, stop):
    n = stop - start
    q = p.index.quarter.to_numpy()[start:stop]
    path = {}
    for key, weights in zip(
        (BTC, "BUY_HOLD_MSCI", "BUY_HOLD_TBILL", "SIXTY_FORTY", EQ),
        [*np.eye(3), [0, 0.6, 0.4], [1 / 3] * 3],
    ):
        entry = np.r_[True, (q[1:] != q[:-1]) & (key in ("SIXTY_FORTY", EQ))]
        path[key] = [(np.tile(weights, (n, 1)), entry)] * 6
    # Historical forecasts are inputs, not recalibrated versions of the earlier models.
    risk = pd.read_pickle(root / "round6/wave2.pkl")["avg"]["RISK"][: len(p)]
    m = pd.read_pickle(root / "round9/models9.pkl")

    def expert(name):
        a = m["experts"][name][: len(p)]
        return np.where(np.isfinite(a), a, 1 / 7)

    nets = [m["nets"][k][0][: len(p)] for k in sorted(m["nets"]) if k[1]]
    ensemble = np.mean(
        [np.where(np.isfinite(net), net, expert("Usual growth")) for net in nets],
        axis=0,
    )
    classes = m["nets"][0, True][1]
    values = np.where((p.index.year < 2020)[:, None], classes[2019], classes[2020])
    signal = ((ensemble + expert("Learned rhythm")) * 0.5 * values).sum(1)
    vol = np.sqrt(
        np.log(p.BTC).diff().pow(2).ewm(halflife=30, min_periods=60).mean().values * 21
    )
    lead = np.column_stack([np.expm1(drift + vol * signal), risk[:, 1]])

    def choice(forecast, d):
        current = 1
        picks = []
        for b, m in forecast[start - d : stop - d, :2]:
            if b != m and abs(b - m) >= abs(m) / 2:
                current = int(m > b)
            picks.append(2 if max(b, m) < 0 else current)
        return np.array(picks)

    path[JOINT] = []
    for d in range(1, 7):
        l = choice(lead, d)
        path[JOINT].append(
            (np.eye(3)[np.where(l == 0, choice(risk, d), l)], np.ones(n, bool))
        )
    return path


def ledger(path, returns, multiplier=1.0):
    weights, orders = path
    target = normalize(weights)
    cost = multiplier * COST
    require(np.isfinite(target).all() and (target >= 0).all(), "allocation")
    n = len(returns)
    nav = np.empty(n + 1)
    nav[0] = INITIAL
    quantities = np.zeros((n, 3))
    mark = np.zeros(3)
    quote = np.ones(3)
    traded = np.zeros(n)
    fees = np.zeros(n)
    # Maintain marks by daily return factors, independently cross-check against
    # quantities times cumulative prices. Neither ledger trades on a HOLD.
    for day, gross in enumerate(1 + returns):
        proposed = target[day]
        amount = nav[day]
        if day:
            quantities[day] = quantities[day - 1]
        if not day or orders[day]:
            change = abs(proposed - mark / amount)
            fraction = change.sum() / 2 if day else 0.0
            if not day or fraction > 1e-12:
                traded[day] = fraction
                fees[day] = cost @ change
                mark = amount * max(0.0, 1 - fees[day]) * proposed
                quantities[day] = mark / quote
        mark *= gross
        quote *= gross
        nav[day + 1] = mark.sum()
    unit_check = quantities * np.cumprod(1 + returns, axis=0)
    require(np.allclose(unit_check.sum(1), nav[1:], rtol=1e-12, atol=0), "unit marks")
    ret = nav[1:] / nav[:-1] - 1
    excess = ret - returns[:, 2]
    dd = nav / np.maximum.accumulate(nav) - 1
    annual = 252 / n
    return (
        {
            "final": float(nav[-1]),
            "ann_log_growth": math.log(nav[-1] / INITIAL) * annual,
            "sharpe": float(
                excess.mean() * 252 / (math.sqrt(252) * excess.std() + 1e-12)
            ),
            "max_dd": float(dd.min()),
            "ann_turnover": float(traded.sum() * annual),
            "trades": int((traded > 1e-4).sum()),
            "total_fee_drag": float(fees.sum()),
            "cagr": float((nav[-1] / INITIAL) ** annual - 1),
            "vol": float(ret.std() * math.sqrt(252)),
        },
        nav,
        quantities,
        fees,
    )


def prefix(a, control):
    baseline = [[1, 0, 0], [0, 1, 0]]
    values = [
        float(
            ledger((np.array(baseline + [third]), [True] * 3), np.zeros((3, 3)))[1][2]
        )
        for third in ([0, 1, 0], [0.5, 0.5, 0])
    ]
    require(values[0] == values[1] == 99550.5, "step 2")
    ref = control["control_1_prefix_invariant_ledger"]
    for key, value in zip(("msci", "half"), values):
        a.compare(
            "prefix", key, value, ref["zero_return_step2_wealth_btc_msci_" + key], 0.0
        )
    _, _, units, fees = ledger(
        (np.array([[0.4, 0.4, 0.2], [0, 0, 1]]), [True, False]),
        np.array([[0.1, -0.3, 0], [0.1, 0, 0]]),
    )
    require(np.array_equal(units[0], units[1]) and fees[1] == 0.0, "HOLD")
    a.out["prefix"] = {
        "step2": values,
        "abs_diff": abs(values[0] - values[1]),
        "hold_units_unchanged": True,
        "hold_fee": float(fees[1]),
    }


def shifted(path, quote):
    # Rotate target/mask pairs. Buy the day-zero allocation even when the
    # rotated day would otherwise be a HOLD, then jump between fill events.
    w, mask = path
    n = len(w)
    offsets = np.arange(252, n - 251)
    first = normalize(w[-offsets])
    units = first * (INITIAL * (1 - first @ COST))[:, None]
    for t in range(1, n):
        indices = t - offsets
        rows = np.flatnonzero(mask[indices])
        if len(rows):
            rebalance(units, rows, quote[t], w[indices[rows]])
    return units @ quote[-1]


def rebalance(units, rows, prices, target):
    value = units[rows] * prices
    nav = value.sum(1, keepdims=True)
    delta = abs(value / nav - target)
    active = delta.sum(1) > 2e-12
    updated = (nav * (1 - delta @ COST[:, None])) * target / prices
    units[rows[active]] = updated[active]


def random_null(quote, count):
    size, n = 10000, len(quote) - 1
    rng = np.random.default_rng(10007)
    switch = rng.random((size, n)) < count / n
    first = rng.dirichlet(np.ones(3), size=size)
    units = first * (INITIAL * (1 - first @ COST))[:, None]
    for day in range(1, n):
        rows = np.flatnonzero(switch[:, day])
        rebalance(units, rows, quote[day], rng.dirichlet(np.ones(3), size=len(rows)))
    return units @ quote[-1]


def tail(x, observed):
    return (1 + int(np.count_nonzero(x >= observed - 1e-12))) / (len(x) + 1)


def bootstrap(pred, reference, outcomes, test_id):
    # Compute Mann-Whitney area by tallying negatives below each positive
    # score, reusing one ordering across all resamples (including duplicates).
    n = len(pred)
    rng = np.random.default_rng(20000 + test_id)
    starts = rng.integers(n, size=(2000, math.ceil(n / 252)))
    sample = (starts[:, :, None] + np.arange(252)) % n
    index = sample.reshape(2000, -1)[:, :n]
    frequencies = np.vstack(
        [np.ones(n, dtype=int), *[np.bincount(s, minlength=n) for s in index]]
    )

    def area(score, label):
        _, group = np.unique(score, return_inverse=True)
        estimates = []
        for f in frequencies:
            pos = np.bincount(group, weights=f * label)
            neg = np.bincount(group, weights=f * (~label))
            denom = pos.sum() * neg.sum()
            estimates.append(
                pos @ (np.cumsum(neg) - neg * 0.5) / denom if denom else 0.5
            )
        return np.array(estimates)

    def skill(p):
        b, m, c = normalize(p).T
        if test_id == 1:
            scores = [b - m, b - c, m - c]
        else:
            scores = [b - np.maximum(m, c), m - c]
        return np.mean([area(s, l) for s, l in zip(scores, outcomes.T)], axis=0)

    x, y = skill(pred), skill(reference)
    diff = x - y
    null = diff[1:]
    return {
        "obs_a": float(x[0]),
        "obs_b": float(y[0]),
        "diff": float(diff[0]),
        "ci95_low": float(np.quantile(null, 0.025)),
        "ci95_high": float(np.quantile(null, 0.975)),
        "p_boot": tail(null - null.mean(), diff[0]),
    }


def holm(raw):
    # Closed form: maximum step-down product over ranks up to each test.
    return [
        min(
            1.0,
            max(p * (len(raw) - rank) for rank, p in enumerate(sorted(raw)) if p <= v),
        )
        for v in raw
    ]


def inference(a, test, paths, scores, answers, prices, start):
    records = test["primary_hypothesis_family"]["tests"]
    one, two = [], []
    for k, outcomes in enumerate(answers, 1):
        stop = len(outcomes)
        result = bootstrap(
            scores[NN][start:stop],
            scores[RIDGE if k == 1 else "exc"][start:stop],
            outcomes[start:],
            k,
        )
        for field, v in result.items():
            a.compare("bootstrap", f"T{k}/{field}", v, records[k - 1]["details"][field])
        one.append(result["p_boot"])
        two.append(result["diff"] > 0)
    quotes = prices[start:] / prices[start]
    stats = a.out["holdout"]
    simulated = {}
    for name in (NN, RIDGE, EQ, JOINT):
        simulated[name] = np.stack(
            [shifted(path, quotes) for path in paths[name]]
            if name != EQ
            else [shifted(paths[name][0], quotes)] * 6
        )

    def paired(name, arithmetic=False):
        obs = np.array(stats[NN]["delays"])
        sim = simulated[NN]
        other = np.array(stats[name]["delays"])
        other_sim = simulated.get(name, other[:, None])
        if not arithmetic:
            obs, sim, other, other_sim = map(np.log2, (obs, sim, other, other_sim))
        delta = (sim - other_sim).mean(0)
        effect = float((obs - other).mean())
        return tail(delta - delta.mean(), effect), effect

    p3, e3 = paired(RIDGE)
    p6, e6 = paired(JOINT)
    random = random_null(quotes, stats[NN]["lag0"]["trades"])
    end = stats[NN]["delays"][0]
    shift = simulated[NN][0]
    ps, pc = (tail(np.log2(sim), math.log2(end)) for sim in (shift, random))
    p4 = max(ps, pc)
    p_eq, _ = paired(EQ)
    p5 = max(ps, p_eq)
    best = max((BTC, EQ, "SIXTY_FORTY"), key=lambda x: stats[x]["mean"])
    require(best == BTC, "best static")
    planned, _ = paired(best, arithmetic=True)
    for label, calc, ref in [
        ("shift", ps, records[3]["details"]["p_shift"]),
        ("random", pc, records[3]["details"]["p_chimp"]),
        (
            "equal",
            p_eq,
            records[4]["details"]["paired_vs_equal_weight"]["p_paired_shift"],
        ),
        ("T3 effect", e3, records[2]["details"]["doublings_diff_0_5d"]),
        ("T6 effect", e6, records[5]["details"]["doublings_diff_0_5d"]),
    ]:
        a.compare("nulls", label, calc, ref)
    raw = one + [p3, p4, p5, p6]
    dd_ok = stats[NN]["lag0"]["max_dd"] >= stats[EQ]["lag0"]["max_dd"] - TOL
    directions = two + [
        e3 > 0,
        end > max(np.median(random), np.median(shift)),
        stats[NN]["mean"] > stats[best]["mean"] and dd_ok,
        e6 > 0,
    ]
    tests = {}
    text = (SOURCE / "README.md").read_text()
    for i, (p, q, d, rec) in enumerate(zip(raw, holm(raw), directions, records), 1):
        key = f"T{i}"
        require(
            rec["id"] == key
            and d == rec["directional_ok"]
            and (d and q < 0.05) == rec["passed"],
            key,
        )
        tests[key] = {
            "raw": p,
            "holm": q,
            "direction": bool(d),
            "passed": bool(d and q < 0.05),
        }
        row = next(s for s in text.splitlines() if s.startswith(f"| `{key}` |")).split(
            "|"
        )
        for j, (field, num) in enumerate([("p_raw", p), ("p_holm", q)]):
            a.compare("p_values", key + "/" + field, num, rec[field])
            a.compare("display", key + "/" + field, num, row[4 + j], 0.00005)
    substitute = raw.copy()
    substitute[4] = planned
    a.out["family"] = {
        "tests": tests,
        "passed": sum(t["passed"] for t in tests.values()),
        "shift_count": len(shift),
        "random_count": len(random),
        "bootstrap_count": 2000,
        "p_shift": ps,
        "p_random": pc,
        "T5_equal_weight_p": p_eq,
        "T5_best_static": best,
        "T5_paired_arithmetic_centered": planned,
        "T5_sensitivity_holm": holm(substitute),
        "T5_drawdown_gate": bool(dd_ok),
    }


def verify_path(a, name, group, paths, r, ref):
    report = [ledger(path, r)[0] for path in paths]
    actual = report[0]
    label = group + "/" + name
    for k, v in actual.items():
        a.compare("ledger", label + "/" + k, v, ref.get("lag0", ref)[k])
    series = [item["final"] for item in report]
    for i, v in enumerate(series):
        a.compare(
            "delay",
            label + f"/{i}",
            v,
            ref.get("delay_finals", ref.get("later_finals"))[i],
        )
    mean = float(np.mean(series))
    a.compare("delay", label + "/mean", mean, ref["mean_0_5d_final"])
    a.compare(
        "delay",
        label + "/growth",
        np.mean([s["ann_log_growth"] for s in report]),
        ref["mean_0_5d_ann_log_growth"],
    )
    details = {"lag0": actual, "delays": series, "mean": mean}
    if group == "holdout":
        for scale, stored in ref["fee_stress"].items():
            multiplier = float(scale[:-1])
            stress = ledger(paths[0], r, multiplier)[0]
            for k, v in stored.items():
                a.compare("stress", label + "/" + scale + "/" + k, stress[k], v)
            if multiplier == 5:
                details["fee_5x"] = stress["final"]
        text = (SOURCE / "README.md").read_text()
        row = next(s for s in text.splitlines() if s.startswith(f"| `{name}` |")).split(
            "|"
        )
        for j, (num, tol) in enumerate(
            [
                (series[0], 0.5),
                (mean, 0.5),
                (actual["sharpe"], 0.005),
                (100 * actual["max_dd"], 0.05),
                (actual["ann_turnover"], 0.005),
                (details["fee_5x"], 0.5),
            ],
            5,
        ):
            value = row[j].strip().rstrip("x%").replace(",", "").replace("−", "-")
            a.compare("display", label + f"/column{j}", num, value, tol)
    a.out.setdefault(group, {})[name] = details


def run(a, root, workers):
    val, test, ctrl, ablation = archive(a)
    prefix(a, ctrl)
    summaries(a, val, test)
    p, e, drift = pd.read_pickle(root / "round7/full7.pkl")["A"]["btc"]
    cal = p.index
    maturity(a, cal, val, ctrl)
    volume = bars(a, root, p, ctrl)
    price_rows = ablation["axes"]["price_representations"]
    a.out["bars"]["ablation_has_bps_fields"] = "median_bps" in json.dumps(ablation)
    a.out["bars"]["ablation_price_variants"] = list(price_rows)
    x = channels(root, p, e, volume)
    prices = p[["BTC", "MSCI", "TBILL"]].to_numpy(dtype=float)
    years = cal.year.to_numpy()
    raw, scaled, ex, hits = targets(prices)
    truth = raw[:, [0, 0, 1]] > raw[:, [1, 2, 2]]
    architectures = [
        name for name, row in test["models_holdout"].items() if row.get("seeds")
    ]
    require(len(architectures) == 9, architectures)
    names = [NN] + [name for name in architectures if name != NN]
    for name in names:
        record = val["best_per_arch"][name]
        require((record["W"], record["H"]) == (63, 252), name)
    for phase in ("holdout", "validation"):
        validation = phase == "validation"
        start = cal.get_loc("2017-01-03" if validation else "2020-01-02")
        stop = cal.get_loc(END) if validation else len(cal) - 1
        n = stop + 1
        r = prices[start + 1 : n] / prices[start:stop] - 1
        require(len(r) == (753 if validation else 1753), "interval count")
        blocks = list(folds(x[:n], years[:n], 63, validation))
        paths = {}
        signals = {}
        refs = {
            name: (val["best_per_arch"] if validation else test["models_holdout"])[
                name
            ]["portfolio"]
            for name in names
        }
        paths = benchmarks(root, p, drift, start, stop)
        signals[RIDGE] = ridge(blocks, scaled, 63, n)
        signals["exc"] = ridge(blocks, ex, 63, n)
        signals[LOCK] = ridge(folds(x[:n], years[:n], 5, validation), scaled, 5, n)
        if validation:
            refs.update(val["pre2020_benchmarks"])
            for name, width in [(LOCK, 5), (RIDGE, 63)]:
                refs[name] = val["grid_wx_h_ridge_endpoint"][f"W{width}_H252"][
                    "portfolio"
                ]
        else:
            for name in [*paths, RIDGE, LOCK]:
                refs[name] = test["models_holdout"][name]["portfolio"]
        jobs = []
        seeds = 3 if validation else 9
        for name in names:
            kind = "tab" if name in (NN, DIFF, "DENSE_MLP", "RESNET_TABULAR") else "seq"
            pack = [(yr, lo, hi, inputs[kind]) for yr, lo, hi, inputs in blocks]
            for seed in range(seeds):
                jobs.append(
                    (name, seed, pack, raw if name in (NN, DIFF) else scaled, n)
                )
        with ProcessPoolExecutor(max_workers=min(len(jobs), workers)) as pool:
            predictions = pool.map(train, jobs)
            for name in names:
                signals[name] = np.mean(
                    [next(predictions) for _ in range(seeds)], axis=0
                )
        for name, q in signals.items():
            if name != "exc":
                paths[name] = [
                    positions(q, start, stop, d, name in (NN, DIFF))
                    for d in range(1, 7)
                ]
        for name, all_delays in paths.items():
            verify_path(a, name, phase, all_delays, r, refs[name])
        if not validation:
            inference(a, test, paths, signals, (truth, hits), prices, start)
        print(phase, len(paths), "replays;", len(a.errors), "exceptions", flush=True)


def output(a):
    data = dict(
        a.out,
        summary=a.summary(),
        audit="OpenAI GPT / Google Gemini",
        findings=[
            "No embedded plan digest in the four reports; manifest consistency only.",
            "Validation slices the full bundle, rather than physically isolating it.",
            "Proxy distribution requires >=200 bars, unlike the any-bar session count.",
            "T5 uses max(lag-zero shift, paired equal-weight log shift), not a paired best-static delay mean.",
        ],
    )
    (HERE / "results.json").write_text(
        json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n"
    )
    print(
        a.summary()["comparisons"], a.summary()["max_abs_error_by_group"], a.errors[:3]
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="zero-data source, summary and ledger tests",
    )
    parser.add_argument("--data-root", default=os.environ.get("POWSEC_DATA_ROOT"))
    parser.add_argument("--workers", type=int, default=9)
    args = parser.parse_args()
    a = Audit()
    if args.check:
        val, test, ctrl, _ = archive(a)
        summaries(a, val, test)
        prefix(a, ctrl)
        tests = test["primary_hypothesis_family"]["tests"]
        for row, v in zip(tests, holm([t["p_raw"] for t in tests])):
            a.compare("holm", row["id"], v, row["p_holm"])
        require(not a.errors, a.errors[:3])
        print(
            "zero-data OK: 12 digests, 6 sources,",
            sum(a.counts.values()),
            "numerical comparisons",
        )
        return
    if not args.data_root or args.workers < 1:
        parser.error(
            "specify --data-root or POWSEC_DATA_ROOT and a positive worker count"
        )
    run(a, Path(args.data_root), args.workers)
    output(a)
    if a.errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
