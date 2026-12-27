"""Independent Round 20 receipt, market, unit-ledger and inference checks."""

import argparse
import csv
import hashlib
import io
import itertools
import json
import math
import os
import re
import subprocess
import tempfile
import tomllib
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ROUND = ROOT / "research/round-20-coupled-rust"
CONF = ROOT / "configuration"
RUST = ROOT / "programs/rust"
SRC = RUST / "powsec-core/src"
P = json.loads((CONF / "coupled-nn-policy.json").read_bytes())
R, A, T, C = [
    json.loads((ROUND / f"{name}20.json").read_bytes())
    for name in ("results", "ablation", "topology", "controls")
]
REC = T["receipts"]
SOURCE = R["sources"]
SEEDS = ("01", "02", "03")
CUTS = ["2021-12-31", "2022-12-30"]
LENGTHS = [1] * 6 + [5, 10, 15, 21, 42, 63, 84, 126, 132, 252]
FEE = np.array([0.002, 0.0005, 0.0002])
START = 100000.0
OHLC = ["open", "high", "low", "close"]
NY = ZoneInfo("America/New_York")
EARLY, TRAIN, TEST, END = "2012-01-03", "2015-01-02", "2020-01-02", "2026-12-23"
ERR = defaultdict(float)


def need(ok, what):
    if not ok:
        raise ValueError(what)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def compare(key, x, y, limit=1e-12):
    delta = np.abs(np.asarray(x) - np.asarray(y)).max().item()
    need(delta <= limit, (key, delta, limit))
    ERR[key] = max(ERR[key], delta)


def sources(root):
    import pandas as pd

    # Do not deserialize anything unpinned; also check every member before use.
    raw = {name: (root / name).read_bytes() for name in SOURCE["inputs_sha256"]}
    need(
        len(raw) == 18
        and {k: sha(v) for k, v in raw.items()} == SOURCE["inputs_sha256"],
        "raw digests",
    )
    past = raw["round7/full7.pkl"]
    need(
        sha(past) == "d2831e11d9276494a941b6169ef5ad46d572dcbb2b26d7ec23a74faeb6e79e93",
        "dated archive",
    )
    frame = pd.read_pickle(io.BytesIO(past))["A"]["btc"][1]
    quotes = {}
    for key, body in raw.items():
        if "/y_" in key or "msci_world" in key:
            obj = json.loads(body)["chart"]["result"][0]
            index = pd.DatetimeIndex(
                [datetime.fromtimestamp(t, NY).date() for t in obj["timestamp"]]
            )
            info = obj["indicators"]
            tab = pd.DataFrame(info["quote"][0], index=index)
            if key.split("_")[-1] in ("SPY.json", "URTH.json", "SHY.json", "BIL.json"):
                multiplier = np.array(info["adjclose"][0]["adjclose"]) / tab.close
                for field in OHLC:
                    tab[field] = tab[field] * multiplier
            quotes[Path(key).stem.removeprefix("y_")] = tab.loc["2008-12-31":END]
    fed = {}
    codes = {
        "RIFLGFCY02_N.B": "dgs2",
        "RIFLGFCY10_N.B": "dgs10",
        "RIFLGFCY10_XII_N.B": "real10",
        "M2.M": "m2",
    }
    for archive, member in [
        ("round13/data/fed_h15.zip", "H15_data.xml"),
        ("round6/data/h6.zip", "H6_data.xml"),
    ]:
        with zipfile.ZipFile(io.BytesIO(raw[archive])) as z, z.open(member) as f:
            for _, el in ET.iterparse(f):
                if el.tag.endswith("}Series"):
                    name = codes.get(el.get("SERIES_NAME"))
                    if name:
                        val = {
                            x.get("TIME_PERIOD"): float(x.get("OBS_VALUE"))
                            for x in el
                            if x.get("OBS_STATUS") == "A" and x.tag.endswith("}Obs")
                        }
                        fed[name] = pd.Series(
                            list(val.values()), index=pd.to_datetime(list(val))
                        ).sort_index()
                    el.clear()
    with np.load(
        io.BytesIO(raw["round4/shared-data/btc-5min.npz"]), allow_pickle=False
    ) as z:
        bars = {k: z[k] for k in ["ts", *OHLC, "volume"]}
    return raw, frame, quotes, fed, bars


def macro(raw, old, fed, q, idx, end, cut):
    import pandas as pd

    def series(name, key, fmt="%Y-%m-%d"):
        v = pd.read_csv(io.BytesIO(raw[name]), index_col=0)[key]
        v.index = pd.to_datetime(v.index, format=fmt)
        return v.sort_index().loc[:end]

    def lag(s, days):
        dated = s.loc[:end].dropna().copy()
        dated.index = dated.index + timedelta(days=days)
        return dated.reindex(idx, method="pad")

    m = pd.DataFrame({name: lag(fed[name], 1) for name in ["dgs2", "dgs10", "real10"]})
    m["slope"] = m.dgs10 - m.dgs2
    m["breakeven"] = m.dgs10 - m.real10
    money = fed["m2"].copy()
    money.index = money.index.to_period("M").to_timestamp("M")
    m["m2"] = lag(money, 32)
    eu = pd.read_csv(io.BytesIO(raw["round6/data/ecb_assets.csv"]))
    eu.index = pd.to_datetime(eu.TIME_PERIOD + "-5", format="%G-W%V-%u")
    m["ecb_assets"] = lag(eu.OBS_VALUE, 6)
    m["ofr_fsi"] = lag(series("round4/global/data/fsi/fsi.csv", "OFR FSI"), 4)
    nfci = series("round6/data/nfci.csv", "NFCI", "%m/%d/%Y")
    m["nfci"] = lag(nfci, 7).where(idx < nfci.index[-1] + timedelta(days=14))
    m["baa_minus_aaa"] = lag(
        series("round13/data/fred/DBAA.csv", "DBAA")
        - series("round13/data/fred/DAAA.csv", "DAAA"),
        10,
    )
    for name in ("VIX", "VVIX"):
        m[name.lower()] = q[name].close
    later = idx > cut
    m.loc[later] = 42.0 - 9.0 * m.loc[later]
    a = old.loc[
        :end,
        [
            "LIQ.net",
            "LIQ.m2",
            "LIQ.ecb",
            "RATES.dollar",
            "RATES.infl",
            "RISK.credit",
            "RISK.stress",
            "ATTN.greed",
            "ATTN.wiki",
            "ATTN.recession",
        ],
    ].reindex(idx)
    a.loc[later] = 7.5 - 13.0 * a.loc[later]
    return pd.concat([m, a], axis=1)


def clocks(idx):
    import pandas as pd

    rows = []
    prior = None
    for d in idx.date:
        thanksgiving = d.month == 11 and d.weekday() == 4 and 23 <= d.day <= 29
        short = thanksgiving or (d.month, d.day) in [(7, 3), (12, 24)]
        am = int(datetime.combine(d, time(9, 30), NY).timestamp())
        pm = int(datetime.combine(d, time(13 if short else 16), NY).timestamp())
        utc = int(datetime.combine(d, time(), UTC).timestamp())
        rows.append((prior or utc, am - 60, am, pm))
        prior = utc + 86400
    t = np.array(rows)
    need((np.diff(t) > 0).all() and (t[1:, 0] >= t[:-1, 3]).all(), "clock")
    return pd.DataFrame(t, index=idx, columns=["latest", "decision", "fill", "evening"])


def coin(raw, bars, ts, end, cut):
    import pandas as pd

    idx = ts.index
    n = bars["ts"].searchsorted(pd.Timestamp(end, tz="UTC").timestamp() + 86400)
    x, o, h, l, c, v = [bars[k][:n].copy() for k in ("ts", *OHLC, "volume")]
    need(
        n % 288 == 0
        and (np.diff(x) == 300).all()
        and x[0] % 86400 == 0
        and (v >= 0).all(),
        "grid",
    )
    later = x >= pd.Timestamp(cut, tz="UTC").timestamp() + 86400
    for col, f in zip((o, h, l, c, v), (0.07, 0.09, 0.05, 0.07, 11.0)):
        col[later] *= f
    v[later] += 50.0
    typ = (h + l + c) / 3.0
    cols = ["morning", "evening_price", "open", "high", "low", "volume"]
    marks = pd.DataFrame(np.nan, index=idx, columns=cols)
    for r in json.loads(raw["forecast-models/round2/cm.json"]):
        key = r["time"][:10]
        if key < EARLY and r["PriceUSD"] and key in idx:
            marks.at[pd.Timestamp(key), "evening_price"] = float(r["PriceUSD"])
    ids = marks.evening_price.notna().astype(float)
    day = pd.Series(np.nan, index=idx)
    days = ts.loc[EARLY:]
    days = days[days.fill < x[-1]]
    i = x.searchsorted(days.fill)
    j = x.searchsorted(days.evening)
    need(
        np.array_equal(x[i], days.fill)
        and np.array_equal(x[j - 1] + 300, days.evening),
        "session bounds",
    )
    marks.loc[days.index] = np.column_stack(
        [
            o[i],
            c[j - 1],
            o[i],
            *[
                np.array([fun(y[a:b]) for a, b in zip(i, j)])
                for y, fun in [(h, np.max), (l, np.min), (v, np.sum)]
            ],
        ]
    )
    ids.loc[days.index] = 2.0
    base = marks.copy()
    empty = {}
    for key, start, size in [
        ("morning", i, 12),
        ("evening", j - 12, 12),
        ("utc_day_missing", x.searchsorted(days.index.as_unit("s").asi8), 288),
    ]:
        cells = start[:, None] + np.arange(size)
        vol = v[cells]
        den = vol.sum(axis=1)
        pos = den > 0
        price = (typ[cells] * vol).sum(axis=1)[pos] / den[pos]
        empty[key] = days.index[~pos].strftime("%Y-%m-%d").tolist()
        if size == 288:
            day.loc[days.index[pos]] = price
        else:
            marks.loc[days.index[pos], cols[int(key == "evening")]] = price
            # Independent compensated summation, not the serialization reduction.
            for a, p in zip(start[pos], price):
                sl = slice(a, a + size)
                err = abs(math.fsum(typ[sl] * v[sl]) / math.fsum(v[sl]) - p)
                ERR["proxy_mark_usd"] = max(err, ERR["proxy_mark_usd"])
    if end == END:
        tail = json.loads(raw["round5/strategy/data/btc-1h-tail.json"])["data"]["ohlc"]
        hour = sorted(
            (int(b["timestamp"]), b)
            for b in tail
            if ts.fill.iloc[-1] < int(b["timestamp"]) < ts.evening.iloc[-1]
        )
        need(len(hour) == 6 and hour[0][0] == ts.fill.iloc[-1] + 1800, "hour tail")
        a = np.array([[float(b[k]) for k in OHLC + ["volume"]] for _, b in hour])
        last = [a[0, 0], a[-1, 3], a[0, 0], a[:, 1].max(), a[:, 2].min(), sum(a[:, 4])]
        if cut < END:
            last = [z * 0.07 for z in last[:-1]] + [last[-1] * 11 + 50]
        base.iloc[-1] = last
        marks.iloc[-1] = last
        ids.iloc[-1] = 3.0
    if end == cut == END:
        st = SOURCE["btc"]
        need(
            (n, int((v == 0).sum()), empty)
            == (st["bars_5m"], st["zero_volume_bars"], st["zero_volume_windows"]),
            "bars/windows",
        )
    need(ERR["proxy_mark_usd"] < 2e-10, "volume reduction")
    return marks, base, day, ids


def panels(inputs, work):
    import pandas as pd

    raw, old, quotes, fed, bars = inputs
    out = {}
    for tag, end, cut in [
        ("proxy", END, END),
        *[
            (kind + "_" + d[:4], d if kind == "cut" else END, d)
            for d in CUTS
            for kind in ("cut", "corrupt")
        ],
    ]:
        q = {name: v.loc[:end].copy() for name, v in quotes.items()}
        for tab in q.values():
            sel = tab.index > cut
            if sel.any():
                tab.loc[sel, OHLC] *= 17.3
                tab.loc[sel, "volume"] = tab.loc[sel, "volume"] * 5.0 + 1000.0
        spy = q["SPY"]
        idx = spy.index.insert(0, pd.Timestamp("2008-12-31"))
        need(
            idx.is_unique and idx.is_monotonic_increasing and idx.get_loc(EARLY) == 757,
            "calendar",
        )
        ts = clocks(idx)
        proxy, standard, utc, code = coin(raw, bars, ts, end, cut)
        m = macro(raw, old, fed, q, idx, end, cut)
        world = q["msci_world"].reindex(idx)
        fund = q["URTH"]
        d0, d1 = "2011-12-30", "2012-01-12"
        need(fund.index[0] == pd.Timestamp(d1), "inception")
        bridge = spy.loc[EARLY:d1, OHLC] * (world.close[d0] / spy.close[d0])
        etf = fund.iloc[1:][OHLC] * (bridge.close[d1] / fund.close[d1])
        link = pd.concat([world.loc[:d0, OHLC], bridge, etf]).reindex(idx)
        link["volume"] = spy.volume
        m["msci_world_index"] = world.close
        m["btc_utc_proxy"] = utc
        m["src_btc"] = code
        m["src_msci"] = np.where(idx <= d0, 1.0, np.where(idx <= d1, 2.0, 3.0))

        def asset(z, cols=proxy.columns):
            return z.assign(morning=z.open, evening_price=z.close)[cols]

        cases = [(tag, proxy, "BIL")]
        if tag == "proxy":
            cases.extend([("standard", standard, "BIL"), ("shy", proxy, "SHY")])
        for name, coin_marks, bond in cases:
            need(q[bond].index.equals(spy.index), "fixed income calendar")
            m["src_tbill"] = np.where(idx == idx[0], 0.0, 1.0 if bond == "BIL" else 2.0)
            z = pd.concat(
                [
                    ts,
                    coin_marks.add_prefix("btc_"),
                    asset(link).add_prefix("msci_"),
                    asset(q[bond]).add_prefix("tbill_"),
                    m,
                ],
                axis=1,
            )
            payload = z.to_csv(
                index_label="date", date_format="%Y-%m-%d", lineterminator="\n"
            ).encode("ascii")
            file = work / (name + ".csv")
            file.write_bytes(payload)
            need(
                sha(payload) == SOURCE["panels_sha256"][file.name], (name, sha(payload))
            )
            out[name] = z
    for d in CUTS:
        a, b = [f"{s}_{d[:4]}.csv" for s in ("cut", "corrupt")]
        head = (work / a).read_bytes()
        full, alt = [(work / v).read_bytes() for v in ("proxy.csv", b)]
        need(
            full.startswith(head) and alt.startswith(head) and full != alt, "raw prefix"
        )
    return out


def policies():
    alt = {
        "full": {},
        "frozen": {"online_test_learning_scale": 0.0},
        "online_loss_only": {"online_feedback_mode": "loss_only"},
        "bellman_dp": {"teacher_mode": "bellman_dp"},
        "naive": {"naive": True},
        "permuted_targets": {"permute_targets": True},
        "fixed_random_cyclic": {
            "static_reservoir": True,
            "neurogenesis_fraction": 0.0,
            "synapse_prune_fraction": 0.0,
        },
        "no_oof": {"oof_folds": 0, "oof_embargo_sessions": 0},
        "start_2012_masked": {"train_start_date": EARLY},
        "mask_only_2012": {"train_start_date": EARLY, "mask_only": True},
        "mask_only_2015": {"mask_only": True},
        "shy": {},
        "standard": {},
        "scale_10k_1m": {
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
    }
    for key in ("constant_sum", "row_l1_contraction", "unnormalized"):
        alt[key] = {"propagation_mode": key}
    for d in CUTS:
        alt["cut_" + d[:4]] = {"test_end_date": d}
        alt["corrupt_" + d[:4]] = {}
    need(len(alt) == 21 and all(set(alt) == A[s].keys() for s in SEEDS), "policy set")
    return {
        f"{case}-{s}": (
            case if case + ".csv" in SOURCE["panels_sha256"] else "proxy",
            P | delta | {"seed_hex": s * 32},
        )
        for case, delta in alt.items()
        for s in SEEDS
    }


def wire(cfg):
    return (json.dumps(cfg, indent=2, allow_nan=False) + "\n").encode()


def run_engine(work):
    build = Path(os.environ.get("CARGO_TARGET_DIR", work / "target")).resolve()
    need(not build.is_relative_to(ROOT), "external cargo target required")
    subprocess.run(
        [
            "cargo",
            "build",
            "--quiet",
            "--locked",
            "--release",
            "-p",
            "powsec-cli",
            "--target-dir",
            build,
        ],
        cwd=RUST,
        check=True,
    )
    binary = build / "release/powsec-cli"

    def run(config, panel):
        return subprocess.check_output(
            [binary, "coupled-nn", "--config", config, "--panel", panel], cwd=work
        )

    fixture = CONF / "fixtures/coupled-nn.csv"
    cfg = CONF / "fixtures/coupled-nn-small.json"
    f = run(cfg, fixture)
    obj = json.loads(f)
    need(
        f == run(cfg, fixture)
        and obj["config_sha256"] == sha(cfg.read_bytes())
        and obj["dataset_manifest_sha256"] == sha(fixture.read_bytes())
        and len(obj["daily"]) == 4,
        "fixture replay",
    )

    def job(item):
        name, (dataset, policy) = item
        path = work / (name + ".json")
        path.write_bytes(wire(policy))
        result = run(path, work / (dataset + ".csv"))
        need(sha(result) == REC[name]["receipt_sha256"], (name, "receipt", sha(result)))
        (work / (name + ".trace")).write_bytes(result)

    tasks = sorted(policies().items(), key=lambda it: not it[0].startswith("scale"))
    with ThreadPoolExecutor(max_workers=min(12, os.cpu_count() or 1)) as pool:
        list(pool.map(job, tasks))
    return sha(f)


def prices(panel):
    return (
        panel.iloc[:, 4:22:6].to_numpy(float),
        panel.iloc[:, 5:22:6].to_numpy(float),
    )


def units(am, pm, orders, cost=1.0):
    """Sell old units and spend proceeds only at boundaries; HOLD carries units."""
    fees = cost * FEE
    entries = np.flatnonzero(np.r_[True, np.diff(orders) != 0])
    n = len(orders)
    wealth = np.empty(n)
    qty = np.empty(n)
    retention = np.ones(n)
    cash = START
    for k, i in enumerate(entries):
        prev = orders[i - 1]
        if i:
            cash = qty[i - 1] * am[i, prev]
            retention[i] *= 1.0 - fees[prev]
        cur = orders[i]
        retention[i] *= 1.0 - fees[cur]
        end = entries[k + 1] if k + 1 < len(entries) else n
        qty[i:end] = cash * retention[i] / am[i, cur]
        wealth[i:end] = qty[i] * pm[i:end, cur]
    held = np.diff(orders) == 0
    need((np.diff(qty)[held] == 0).all() and (retention[1:][held] == 1.0).all(), "HOLD")
    return wealth, retention


def replay(panel, calls, ref, trace=None, config=None):
    test = panel.loc[TEST:]
    am, pm = prices(test)
    n = len(test)
    need(len(calls) == n, "call count")
    t = np.arange(n)
    old = np.r_[2, calls[:-1]]
    wealth, trade = units(am, pm, calls)
    night = np.r_[1.0, am[t[1:], old[1:]] / pm[t[:-1], old[1:]]]
    day = pm / am
    ret = day[t, calls]
    switches = t > 0
    switches &= old != calls
    need(
        ref["switches"] == switches.sum()
        and ref["sessions_by_asset"] == np.bincount(calls, minlength=3).tolist()
        and ref["switches_not_beating_hold_intraday"]
        == int((switches & (trade * ret <= day[t, old])).sum()),
        "trade counts",
    )
    compare("terminal_usd", wealth[-1], ref["end"], 1e-6)
    compare("profit_usd", wealth[-1] - START, ref["profit"], 1e-6)
    compare(
        "drawdown",
        (wealth / np.maximum.accumulate(np.maximum(wealth, START)) - 1).min(),
        ref["max_drawdown"],
    )
    simple = wealth / np.r_[START, wealth[:-1]] - 1
    compare(
        "sharpe",
        math.sqrt(252) * simple.mean() / simple.std(ddof=1),
        ref["annualized_sharpe_zero_rf"],
        1e-10,
    )
    for key, v in [("overnight", night), ("intraday", ret), ("fee", trade)]:
        compare("factors", math.exp(math.fsum(np.log(v))), ref[key + "_factor"], 1e-8)
    compare(
        "intraday_only_usd",
        START * np.prod(trade * ret),
        ref["net_intraday_only_end"],
        1e-6,
    )
    delays = [
        units(am, pm, np.r_[np.full(i, 2, int), calls[: n - i]])[0][-1]
        for i in range(6)
    ]
    compare("lag_usd", delays, ref["lag_end"], 1e-6)
    compare("lag_mean_usd", np.mean(delays), ref["lag_mean"], 1e-6)
    for mult in [0, 1, 2.5, 5]:
        compare(
            "stress_usd",
            units(am, pm, calls, mult)[0][-1],
            ref["cost_end"][str(mult)],
            1e-6,
        )
    if trace is None:
        return
    for key, v in [
        ("wealth", wealth),
        ("retention", trade),
        ("overnight", night),
        ("intraday", ret),
    ]:
        compare(
            "daily_" + key,
            v,
            [row[key] for row in trace],
            1e-6 if key == "wealth" else 1e-13,
        )
    # Reconstruct the switch utility from independent end-of-day dollars.
    dollars = day * (1.0 - FEE[old, None]) * (1.0 - FEE)
    dollars[t, old] = day[t, old]
    dollars[0] = day[0] * (1.0 - FEE)
    relative = np.log(dollars / dollars[t, old, None])
    via_logs = np.log(day) + np.log1p(-FEE) + np.log1p(-FEE[old, None])
    via_logs[t, old] = np.log(day[t, old])
    via_logs[0] = np.log(day[0]) + np.log1p(-FEE)
    compare("one_day_log_utility", relative, via_logs - via_logs[t, old, None])
    u = relative.astype("f") * np.float32(20)
    mistakes = (u.max(axis=1) - u[t, calls]) > np.float32(0.004)
    need(
        mistakes.tolist() == [row["mistake"] for row in trace]
        and ref["regret_events"] == mistakes.sum(),
        "regret trigger",
    )
    q = np.array([row["policy"] for row in trace], dtype="f")
    winner = q.argmax(axis=1)
    chosen = np.where(q[t, winner] - q[:, 0] > np.float32(0.004), winner - 1, old)
    if config["naive"]:
        chosen = np.array([row["forecast"][:3] for row in trace], dtype="f").argmax(
            axis=1
        )
    settled = np.array([row["settled"] for row in trace]).all(axis=1)
    need(np.array_equal(calls, np.where(settled, chosen, old)), "policy decision")
    do_update = (mistakes | (config["online_feedback_mode"] == "loss_only")) & (
        config["online_test_learning_scale"] > 0
    )
    prior = int(panel.loc["2019-12-31", "evening"])
    need(ref["updates"] == do_update[:-1].sum(), "update count")
    need(
        [r["date"] for r in trace] == test.index.strftime("%Y-%m-%d").tolist(),
        "trace dates",
    )
    need(
        np.array_equal(test.iloc[:, :4].values, [r["times"] for r in trace]),
        "trace clock",
    )
    for r, update in zip(trace, do_update):
        need(prior == r["last_update"] <= r["times"][0], "last maturity")
        if update:
            prior = r["times"][3]
    return {
        "max_asset_minus_hold": float(np.max(q[:, 1:] - q[:, :1])),
        "mistakes": int(mistakes.sum()),
        "switches": ref["switches"],
        "updates": ref["updates"],
    }


def trajectories(pan, work):
    paths = {}
    audit = {}
    for seed in SEEDS:
        cases = {}
        diagnostics = {}
        for case, ref in A[seed].items():
            name = f"{case}-{seed}"
            market, config = policies()[name]
            blob = (work / (name + ".trace")).read_bytes()
            obj = json.loads(blob)
            daily = obj.pop("daily")
            obj["receipt_sha256"] = sha(blob)
            for k, v in [("mean_ticks", "ticks"), ("settled_rate", "stable")]:
                obj["test"][k] = [x / len(daily) for x in obj["test"][v]]
            obj["test"]["mean_residual"] = np.mean(
                [row["residual"] for row in daily], axis=0
            ).tolist()
            need(obj == REC[name], (name, "receipt fields"))
            x = np.array([row["target"] for row in daily])
            paths[name] = x
            diag = replay(pan[market], x, ref, daily, config)
            if case in ("full", "frozen", "online_loss_only"):
                diagnostics[case] = diag
            if case in (
                "full",
                "row_l1_contraction",
                "unnormalized",
            ) or case.startswith(("cut_", "corrupt_")):
                cases[case] = daily
        for d in CUTS:
            trunc, pert = [cases[k + "_" + d[:4]] for k in ("cut", "corrupt")]
            n = len(trunc)
            need(
                trunc[-1]["date"] == d and trunc == cases["full"][:n] == pert[:n],
                "daily prefix",
            )
            need(
                n == C["by_seed"][seed]["cutoffs"]["cut_" + d[:4]]["cutoff_sessions"],
                "cut length",
            )
            delta = [
                abs(a["wealth"] - b["wealth"])
                for a, b in zip(cases["full"][n:], pert[n:])
            ]
            changes = sum(
                a["target"] != b["target"] for a, b in zip(cases["full"][n:], pert[n:])
            )
            need(max(delta) > 10000 and changes > 0, "corruption response")
            diagnostics[d] = {
                "sessions": n,
                "prefix_max_usd": 0.0,
                "post_max_usd": max(delta),
                "post_target_changes": changes,
            }
        a, b = cases["row_l1_contraction"], cases["unnormalized"]
        need(
            all(
                x["target"] == y["target"]
                and x["forecast"] == y["forecast"]
                and x["policy"] != y["policy"]
                for x, y in zip(a, b)
            ),
            "normalization equivalence scope",
        )
        diagnostics["row_l1_vs_plain_max_score_delta"] = max(
            abs(v - w) for x, y in zip(a, b) for v, w in zip(x["policy"], y["policy"])
        )
        audit[seed] = diagnostics
    panel = pan["proxy"]
    for asset, k in [("BTC", 0), ("URTH_MSCI", 1), ("BIL", 2), ("SHY", 2)]:
        replay(
            pan["shy"] if asset == "SHY" else panel,
            np.full(1754, k),
            R["passive"][asset],
        )
    cash = R["passive"]["Cash"]
    need(
        all(
            x == START
            for x in [cash["end"], *cash["cost_end"].values(), *cash["lag_end"]]
        )
        and cash["fee_factor"] == 1
        and cash["switches"] == 0,
        "cash",
    )
    close = panel.btc_evening_price.shift()
    ma = (close > close.rolling(200).mean()).loc[TEST:]
    replay(panel, np.where(ma, 0, 2), R["ma200"])
    return paths, audit


def features(panel):
    """Rolling endpoints for each bucket; no row at or after the decision."""
    import pandas as pd

    bars = panel.iloc[:, 4:22].to_numpy(float).reshape(-1, 3, 6)
    last = bars[:, :, 1]
    r = np.diff(np.log(last), axis=0, prepend=np.log(last[:1])) * 20
    vol = pd.DataFrame(bars[:, :, 5]).where(lambda a: a > 0)
    v = np.log(vol / vol.rolling(21, min_periods=1).mean().shift()).to_numpy()
    ran = np.log(bars[:, :, 3] / bars[:, :, 4]) * 20 / math.sqrt(4 * math.log(2))
    dd = last / pd.DataFrame(last).rolling(252, min_periods=1).max().to_numpy() - 1
    other = panel.iloc[:, 22:].to_numpy(dtype=float)
    aux = np.diff(np.arcsinh(other), axis=0, prepend=np.arcsinh(other[:1]))
    aux[:, -3:] = other[:, -3:]
    series = pd.DataFrame(
        np.column_stack([r, r * r, np.minimum(r, 0) ** 2, v, r * v, ran, dd, aux])
    )
    availability = np.isfinite(series.values)
    run = np.arange(len(panel))[:, None]
    age = run - np.maximum.accumulate(np.where(availability, run, -1), axis=0)
    offset = panel.index.get_loc(TRAIN)
    all_blocks = []
    for size in LENGTHS:
        ends = np.arange(offset, offset + len(panel) - panel.index.get_loc(TRAIN)) - 1
        rolling = series.rolling(size, min_periods=1)
        avg = rolling.mean().fillna(0.0).to_numpy()[ends]
        count = rolling.count().to_numpy()[ends] / size
        stale = np.minimum(size, age[ends]) / size
        avg[:, 3:9] = np.sqrt(np.maximum(0, avg[:, 3:9]))
        data = avg[:, :21].reshape(len(ends), 7, 3).transpose(0, 2, 1)
        masks = np.stack([count[:, :3], count[:, 9:12], stale[:, :3]], axis=2)
        asset = np.concatenate([data, masks], axis=2).reshape(len(ends), 30)
        pairs = []
        for a, b in itertools.combinations(range(3), 2):
            # Primary windows have complete returns. Center before summing.
            seq = np.lib.stride_tricks.sliding_window_view(r[:, [a, b]], size, axis=0)[
                ends - size + 1
            ]
            need(np.isfinite(seq).all(), "primary return history")
            seq -= seq.mean(axis=-1, keepdims=True)
            den = np.prod((seq**2).sum(axis=-1), axis=1) ** 0.5
            pairs.append(
                np.divide(
                    seq.prod(axis=1).sum(axis=1),
                    den,
                    out=np.zeros_like(den),
                    where=den > 0,
                )
            )
        meta = np.stack([z[:, 21:] for z in (avg, count, stale)], axis=2).reshape(
            len(ends), -1
        )
        all_blocks.append(np.column_stack([asset, *pairs, meta]))
        offset -= size
    return np.clip(np.column_stack(all_blocks), -3, 3).astype("f")


def calibrate(panel, x):
    am, pm = prices(panel.loc[TRAIN:])
    n = 1258
    split = panel.loc[TRAIN:].index.get_loc("2018-01-02")
    expected = R["ridge_756"]
    need(x.shape == (3012, expected["inputs"]) and split == 755, "design matrix")

    def outputs(cut, end, grid):
        design = x[:end].astype(float)
        design -= design[:cut].mean(axis=0)
        sd = design[:cut].std(axis=0)
        design /= np.where(sd > 1e-8, sd, 1)
        gram = design @ design[:cut].T
        y = np.log(pm[:cut] / am[:cut])
        mean = y.mean(axis=0)
        for penalty in grid:
            prediction = mean + gram[cut:] @ np.linalg.solve(
                gram[:cut] + penalty * np.eye(cut), y - mean
            )
            held = 2
            cost = []
            for pred in prediction:
                gain = pred - pred[held] + np.log1p(-FEE[held]) + np.log1p(-FEE)
                if gain.max() > 0.0002:
                    held = gain.argmax()
                cost.append(held)
            yield penalty, np.array(cost), prediction.argmax(axis=1)

    scores = {}
    for k, calls, _ in outputs(split, n, [10.0, 100.0, 1000.0, 10000.0, 100000.0]):
        scores[k] = float(units(am[split:n], pm[split:n], calls)[0][-1])
        compare(
            "ridge_validation_usd",
            scores[k],
            expected["pre2020_val_wealth_by_alpha"][str(k)],
            1e-7,
        )
    best = max(scores, key=scores.get)
    need(best == expected["selected_alpha_pre2020"], "alpha")
    _, cost, plain = next(outputs(n, len(x), [best]))
    replay(panel, cost, expected["cost_aware"])
    replay(panel, plain, expected["argmax_unconstrained"])
    return {"validation_usd": scores, "selected": best, "dimensions": int(x.shape[1])}


def history(pan):
    z = pan["proxy"]
    dates = z.index.strftime("%Y-%m-%d").tolist()
    i, j, k = [dates.index(d) for d in (EARLY, TRAIN, TEST)]
    need(
        (len(z), k - i, k - j, len(z) - k) == (4523, 2012, 1258, 1754), "session counts"
    )
    need(
        z.evening.iloc[i:k].max() < datetime(2020, 1, 1, tzinfo=UTC).timestamp(),
        "training maturity",
    )
    need(not z.iloc[i:, 4:22].isna().any().any(), "execution completeness")
    need(
        z.index[(z.evening - z.fill) == 12600].strftime("%Y-%m-%d").tolist()
        == SOURCE["half_sessions"],
        "half days",
    )
    am, pm = prices(z.iloc[i - 1 :])
    compare("close_chain", (am[1:] / pm[:-1]) * (pm[1:] / am[1:]), pm[1:] / pm[:-1])
    gaps = np.diff(z.index[i - 1 :].as_unit("s").asi8) > 86400
    compare(
        "btc_gap_chain",
        (am[1:, 0] / pm[:-1, 0] * pm[1:, 0] / am[1:, 0])[gaps],
        (pm[1:, 0] / pm[:-1, 0])[gaps],
    )
    folds = []
    for n, start in [(1258, j), (2012, i)]:
        for f in range(1, 5):
            lo = start + f * n // 5
            hi = start + (f + 1) * n // 5
            stop = lo - 5
            need(
                z.evening.iloc[start:stop].max()
                <= z.evening.iloc[stop - 1]
                < z.latest.iloc[lo]
                and hi <= k,
                "purge",
            )
            folds.append(
                {
                    "training_sessions": n,
                    "fit_length": stop - start,
                    "last_label": dates[stop - 1],
                    "embargo": [dates[stop], dates[lo - 1]],
                    "predict": [dates[lo], dates[hi - 1]],
                    "predict_length": hi - lo,
                }
            )
    window = z.iloc[j - 757 : j]
    need(not window.iloc[:, 5:22:6].isna().any().any(), "757 close levels")
    x = features(z)
    primary = x[:1258].reshape(1258, 16, 114)
    observed = {
        name: int((primary[:, :, fields] == 1).all(axis=(1, 2)).sum())
        for name, fields in [
            ("returns", [7, 17, 27]),
            ("volume", [8, 18, 28]),
            ("auxiliary", slice(34, None, 3)),
        ]
    }
    need(observed == {"returns": 1258, "volume": 496, "auxiliary": 0}, "availability")
    prefixes = {}
    for d in CUTS:
        n = dates.index(d) - j + 1
        for key in ("cut_", "corrupt_"):
            matrix = features(pan[key + d[:4]])
            need(x[:n].tobytes() == matrix[:n].tobytes(), "feature prefix")
            if key == "corrupt_":
                need(not np.array_equal(matrix[n:], x[n:]), "feature suffix")
        prefixes[d] = {"rows": n, "sha256": sha(x[:n].tobytes())}
    return {
        "rows": len(z),
        "primary_train": k - j,
        "early_train": k - i,
        "test": len(z) - k,
        "half_sessions": len(SOURCE["half_sessions"]),
        "complete_primary_histories": observed,
        "latest_training_label": dates[k - 1],
        "gap_intervals": int(gaps.sum()),
        "folds": folds,
        "primary_first_level": dates[j - 757],
        "first_return": dates[j - 756],
        "first_window_missing": {
            name: int(val) for name, val in window.isna().sum().items() if val
        },
        "first_window_zero_btc_volumes": int((window.btc_volume == 0).sum()),
        "first_window_msci_sources": [
            int((window.src_msci == a).sum()) for a in range(1, 4)
        ],
        "prefixes": prefixes,
        "ridge": calibrate(z, x),
    }


SHIFT = "shift_vs_naive"
BLOCK = "block_bootstrap_L21_vs_fixed_random_cyclic"
LONG = "block_bootstrap_L63_sensitivity"
RANDOM = "random_traders"


def holm(raw):
    ordered = sorted(raw, key=raw.get)
    need(len(raw) == 9, "family")
    adj = np.maximum.accumulate(
        [min(1.0, raw[key] * (9 - i)) for i, key in enumerate(ordered)]
    )
    return {k: float(v) for k, v in zip(ordered, adj)}


def transitions(am, pm):
    logfee = np.log1p(-FEE)
    switch = logfee[:, None] + logfee[None, :]
    np.fill_diagonal(switch, 0.0)
    overnight = np.zeros_like(am)
    overnight[1:] = np.log(am[1:] / pm[:-1])
    tape = overnight[:, :, None] + switch[None, :, :] + np.log(pm / am)[:, None, :]
    tape[0] = logfee + np.log(pm[0] / am[0])
    return tape


def inference(panel, paths):
    test = panel.loc[TEST:]
    tape = transitions(*prices(test))
    n = len(tape)
    times = np.arange(n)
    rng = np.random.Generator(np.random.PCG64(20))

    def log_path(choices):
        return tape[times, np.roll(choices, 1, axis=-1), choices]

    results = {}
    family = {}
    for seed in SEEDS:
        full, naive, static = [
            paths[c + "-" + seed] for c in ("full", "naive", "fixed_random_cyclic")
        ]
        ref = C["by_seed"][seed]
        group = {}

        def tail(key, count, rep, ref=ref, group=group, seed=seed):
            value = (int(count) + 1) / (rep + 1)
            compare("p_value", value, ref[key]["p"], 0)
            need(
                ref[key]["as_good"] == count and ref[key]["p"] == value,
                (seed, key, count),
            )
            group[key] = {"p": value, "as_good": int(count)}
            if key != LONG:
                family[seed, key] = value

        lf, ln = log_path(full), log_path(naive)
        obs = lf.sum() - ln.sum()
        compare("log_gain", obs, ref[SHIFT]["log_gain"])
        more = 0
        for i in range(1, n):
            more += int(
                log_path(np.roll(full, i)).sum() - log_path(np.roll(naive, i)).sum()
                >= obs
            )
        tail(SHIFT, more, n - 1)
        diff = lf - log_path(static)
        # Sum contiguous blocks by endpoint differences. The last is shortened.
        prefix = np.r_[0.0, np.cumsum(np.tile(diff, 2))]
        for size, key in [(21, BLOCK), (63, LONG)]:
            lens = np.minimum(size, n - np.arange(0, n, size))
            starts = rng.integers(n, size=(4000, len(lens)))
            draws = (prefix[starts + lens] - prefix[starts]).sum(axis=1)
            compare("bootstrap_log_gain", diff.sum(), ref[key]["obs_log_diff"])
            compare(
                "bootstrap_ci",
                np.percentile(draws, [2.5, 97.5]),
                ref[key]["ci95_log_diff"],
            )
            tail(key, (draws - diff.sum() >= diff.sum()).sum(), 4000)
        count = int(np.count_nonzero(np.diff(full)))
        more = 0
        # Match the published PCG64 consumption order, including 100 initial holdings per batch.
        for _ in range(100):
            hops = np.zeros((100, n), dtype=np.int32)
            hops[:, 0] = rng.integers(3, size=100)
            for i in range(100):
                positions = rng.choice(n - 1, count, replace=False) + 1
                hops[i, positions] = 1 + rng.integers(2, size=count)
            codes = hops.cumsum(axis=1) % 3
            need(
                (np.count_nonzero(np.diff(codes), axis=1) == count).all(),
                "random switch counts",
            )
            more += int((log_path(codes).sum(axis=1) >= lf.sum()).sum())
        tail(RANDOM, more, 10000)
        for y in range(2020, 2027):
            in_year = test.index.year == y
            for key, vals in [
                ("annual_full", lf),
                ("annual_naive", ln),
                ("omit_one_year_relative_gain", lf - ln),
            ]:
                idx = ~in_year if key.startswith("omit") else in_year
                compare("annual_metrics", np.expm1(vals[idx].sum()), ref[key][str(y)])
        results[seed] = group
    for (s, key), v in holm(family).items():
        compare("holm", v, C["by_seed"][s][key]["holm_p"], 0)
        results[s][key]["holm_p"] = v
    return results


def bellman(am, pm):
    """Backward by remaining horizon versus forward max-plus by first action."""
    n = len(am)
    fee = np.log1p(-FEE)
    cost = fee[:, None] + fee[None, :]
    np.fill_diagonal(cost, 0.0)
    intraday = np.log(pm / am)
    base = cost + intraday[:, None, :]
    q = base.copy()
    overnight = np.log(am[1:] / pm[:-1])
    for _ in range(20):
        q[:-1] = base[:-1] + (overnight + 0.95 * q[1:].max(axis=-1))[:, None, :]
    # At t+k carry the preceding close to this morning before charging either leg.
    best = np.full((n, 3, 3), -np.inf)
    j = np.arange(3)
    best[:, j, j] = intraday
    for k in range(1, min(n, 21)):
        start = best[:-k] + 0.95 ** (k - 1) * overnight[k - 1 :, None, :]
        scores = start[:, :, :, None] + 0.95**k * base[k:, None, :, :]
        best[:-k] = scores.max(axis=2)
    q2 = cost + best.max(axis=2)[:, None, :]
    compare("bellman_log_q", q, q2)
    compare(
        "bellman_relative",
        q - np.diagonal(q, axis1=1, axis2=2)[:, :, None],
        q2 - np.diagonal(q2, axis1=1, axis2=2)[:, :, None],
    )
    return q


def teacher_audit(panel):
    days = panel.loc[TRAIN:"2019-12-31"].iloc[251:]
    am, pm = prices(days)
    entire = bellman(am, pm)
    boundaries = [f * 1258 // 5 - 251 for f in range(1, 6)]
    separate = np.concatenate(
        [bellman(am[a:b], pm[a:b]) for a, b in itertools.pairwise(boundaries)]
    )
    affected = np.flatnonzero(np.max(np.abs(entire - separate), axis=(1, 2)) > 1e-12)
    need(
        len(affected) <= 60
        and all(any(0 < b - i <= 20 for b in boundaries[1:-1]) for i in affected),
        "horizon boundary",
    )
    return {
        "q_entries": entire.size,
        "cross_fold_horizons": 60,
        "changed_q_days": len(affected),
        "changed_optimal_state_actions": int(
            np.count_nonzero(entire.argmax(axis=2) != separate.argmax(axis=2))
        ),
        "latest_label": str(days.index[-1].date()),
    }


def math_checks():
    need(P["bucket_lengths_sessions"] == LENGTHS and sum(LENGTHS) == 756, "lag lengths")
    # Rows are separate lag shocks, columns are returns in forward time.
    shocks = np.eye(756)[:, ::-1]
    buckets = np.column_stack(
        [
            part.mean(axis=1)
            for part in np.split(shocks, np.cumsum(LENGTHS[::-1])[:-1], axis=1)[::-1]
        ]
    )
    expected = np.repeat(np.arange(16), LENGTHS)
    need(
        (np.count_nonzero(buckets, axis=1) == 1).all()
        and np.array_equal(buckets.argmax(axis=1), expected),
        "disjoint lags",
    )
    compare("impulse", buckets.max(axis=1), 1.0 / np.array(LENGTHS)[expected], 0.0)
    px = np.ones((3, 3))
    branches = [units(px, px, np.array([0, 1, a]))[0] for a in range(3)]
    # A fourth continuation sells half the position (including fees) to fund BTC.
    amount = branches[1][1]
    sold = amount / (1 + (1 - FEE[1]) * (1 - FEE[0]))
    branches.append(np.r_[branches[1][:2], 2 * (amount - sold)])
    compare("step2_usd", amount, 99550.5998, 2e-11)
    compare("future_branch_usd", np.ptp(np.stack(branches)[:, :2], axis=0), 0.0, 0.0)
    need(branches[1][2] == amount, "hold step 3")
    with (CONF / "fixtures/coupled-nn.csv").open() as f:
        rows = list(csv.reader(f))[2:]
    am, pm = [
        np.array([[float(r[j]) for j in range(start, 23, 6)] for r in rows])
        for start in [5, 6]
    ]
    q = bellman(am, pm)
    # Exhaustive short tails, also checking overnight discount placement.
    brute = np.full((3, 3), -np.inf)
    for actions in itertools.product(range(3), repeat=5):
        for old in range(3):
            value = 0.0
            held = old
            for i, a in enumerate(actions):
                fee = (1 - FEE[held]) * (1 - FEE[a]) if a != held else 1.0
                end = pm[-1, a] if i == 4 else am[i - 4, a]
                value += 0.95**i * math.log(fee * end / am[i - 5, a])
                held = a
            brute[old, actions[0]] = max(value, brute[old, actions[0]])
    compare("bellman_exhaustive", q[-5], brute)
    return {
        "impulses": 756,
        "step2_usd": float(amount),
        "branched_paths": len(branches),
        "enumerated_actions": 3**5,
    }


def adjoints():
    # Synthetic cyclic subproblem away from ReLU kinks. Readout rows are outputs.
    w = np.array([[0.1, 0.03, -0.01], [0.05, -0.03, 0.13], [0.01, 0.04, 0.05]])
    drive = np.array([0.25, 0.17, -0.1])
    out = np.array([[0.2, -0.1, 0.1], [-0.1, 0.4, 0.3]])
    alpha = 0.7
    target = np.array([0.1, 0.5])
    for mode in (
        "saturating_divisive",
        "constant_sum",
        "row_l1_contraction",
        "unnormalized",
    ):

        def fixed(matrix, mode=mode):
            h = np.zeros(3)
            for _ in range(300):
                u = np.maximum(0, (1 - alpha) * h + alpha * (matrix @ h + drive))
                scale = {
                    "saturating_divisive": 1 / (1 + u.sum() / 1.2),
                    "constant_sum": 1.2 / (u.sum() + 1e-8),
                }.get(mode, 1.0)
                nxt = u * scale
                if abs(nxt - h).max() < 1e-15:
                    return nxt, u, scale
                h = nxt
            raise ValueError("equilibrium")

        h, u, s = fixed(w)
        dn = s * np.eye(3)
        if mode in ("saturating_divisive", "constant_sum"):
            dn -= s * np.outer(h, np.ones(3)) / 1.2
        dz = dn @ np.diag((u > 0).astype(float))
        jac = dz @ ((1 - alpha) * np.eye(3) + alpha * w)
        rhs = out.T @ (target - out @ h)
        z = np.linalg.solve(np.eye(3) - jac.T, rhs)
        z_it = rhs.copy()
        for _ in range(64):
            z_it = rhs + jac.T @ z_it
        compare("adjoint_iteration", z, z_it)
        gradient = alpha * np.outer(dz.T @ z, h)

        def score(matrix):
            error = target - out @ fixed(matrix)[0]
            return -(error @ error) / 2

        numeric = np.empty_like(w)
        for idx in np.ndindex(w.shape):
            change = np.zeros_like(w)
            change[idx] = 1e-5
            numeric[idx] = (score(w + change) - score(w - change)) / 2e-5
        compare("gradient_" + mode, numeric, gradient, 1e-9)


def architecture():
    cfg = tomllib.loads((RUST / "Cargo.toml").read_text())
    need(cfg["workspace"]["lints"]["rust"]["unsafe_code"] == "forbid", "safe Rust")
    for crate in ("powsec-core", "powsec-cli"):
        need(
            tomllib.loads((RUST / crate / "Cargo.toml").read_text())["lints"][
                "workspace"
            ],
            "lint inheritance",
        )
    pins = {
        "coupled_nn.rs": "e0da7a4514de800d01559df744585b4e872609614654863152bfa2154585351d",
        "coupled_nn_config.rs": "de123dbf49910d47392f4e8d0ffc7939bfdd0e8dac06b6ac293139b9d5eed42b",
        "coupled_nn_data.rs": "0129f1ec101c360ede9b75b90ea4852c8ecb8026d770d11c5875f09d2869d402",
        "coupled_nn_graph.rs": "0e81043f6d290ae2d32d8723be58d1887ee5f36db9906aa791145312fbe61033",
        "rng.rs": "3e3fa77cc318b37a5edffce7559b3910e63b4a971de9783e7fd1418341d5c3e1",
    }
    for name, pin in pins.items():
        need(sha((SRC / name).read_bytes()) == pin, ("reviewed source changed", name))
    for name, pin in [
        (
            "coupled-nn-small.json",
            "e851e800b4c727cc7a57fe25e5fcf5d8e643b3f2deba528af8762c70cd626336",
        ),
        (
            "coupled-nn.csv",
            "0bb678a43fd8eada717949b110d1eaf0326fef5ffaf053d32389c193f8ee4f28",
        ),
    ]:
        need(sha((CONF / "fixtures" / name).read_bytes()) == pin, "fixture")
    source = (SRC / "coupled_nn_graph.rs").read_text()
    vectors = {}
    for name in ("Incoming", "Graph"):
        block = source.split("struct " + name + " {")[1].split("}")[0]
        vectors.update(re.findall(r"(\w+): Vec<(\w+)>", block))
    types = {
        "start": "usize",
        "source": "u16",
        "age_cycles": "usize",
        "neuron_ids": "u64",
        "last_active_mask": "bool",
    }
    types.update(
        dict.fromkeys(
            [
                "weight",
                "readout",
                "feedback",
                "theta",
                "state",
                "next",
                "prev_hidden",
                "prev2_hidden",
                "activity_sum",
            ],
            "f32",
        )
    )
    need(vectors == types, "graph vector inventory")
    rng = (SRC / "rng.rs").read_text()
    need(
        "ChaCha20Rng::from_seed(sha256_bytes(&preimage))" in rng
        and r"powsec-v2-neural\0" in rng,
        "stream scheme",
    )
    keys = set()
    for num, name in enumerate(
        ("TopologyAndGrowth", "InitialWeights", "SampleOrder"), 1
    ):
        need(f"{name} = {num}," in rng, "domain")
        for seed, network, fold in itertools.product(SEEDS, (1, 2), range(5)):
            body = bytes.fromhex(seed * 32) + b"".join(
                i.to_bytes(8, "little") for i in [network, fold, num]
            )
            keys.add(sha(b"powsec-v2-neural\0" + body))
    need(len(keys) == 90, "distinct sample stream keys")
    need(
        P["oof_folds"] == P["oof_embargo_sessions"] == 5
        and P["bellman_horizon_sessions"] == 21
        and P["bellman_discount"] == 0.95,
        "coupling parameters",
    )
    need(
        P["initial_wealth"] == START
        and [P["asset_transaction_costs_bps"][k] for k in R["assets"]] == [20, 5, 2]
        and P["signal_margin_bps"] == 2
        and P["utility_scale"] == 20,
        "ledger settings",
    )
    need(
        [P[k + "_date"] for k in ("train_start", "train_end", "test_start", "test_end")]
        == [TRAIN, "2019-12-31", TEST, END],
        "dates",
    )
    need((CONF / "coupled-nn-policy.json").read_bytes() == wire(P), "policy encoding")
    return {
        "graph_vectors": vectors,
        "distinct_sample_stream_keys": len(keys),
        "safe_rust": True,
    }


def footprint(obj):
    fp = obj["memory_footprint"]
    size = 0
    extra = {}
    budget = 2**24
    for net, i, o in [("nn1", 1824, 8), ("nn2", 17, 4)]:
        top = obj["cycles"][-1][net]
        h = top["hidden"]
        e = top["edges"] - o * h
        rows = 8 * (h + 1)
        sparse = rows + 6 * e
        node = 41 * h + 12 * i
        total = sparse + 8 * o * h + node
        size += total
        expected = {
            "sparse_synapses": e,
            "csr_row_ptr_bytes": rows,
            "csr_source_bytes": 2 * e,
            "csr_weight_bytes": 4 * e,
            "forward_csr_bytes": sparse,
            "readout_bytes": 4 * o * h,
            "feedback_bytes": 4 * o * h,
            "node_buffers_bytes": node,
            "adjoint_workspace_bytes": 24 * h,
            "total_bytes": total,
            "bytes_per_sparse_synapse_hot": 6,
            "l2_fraction": total / budget,
        }
        need(fp[net] == expected, ("footprint", net))
        extra[net] = {
            "reported_workspace": 24 * h,
            "four_hidden_vectors": 32 * h,
            "gradient": 8 * e,
        }
    need(
        budget == fp["l2_cache_budget_bytes"]
        and size == fp["combined_bytes"] < budget
        and fp["combined_l2_fraction"] == size / budget,
        "combined footprint",
    )
    return {"forward_bytes": size, "adjoint_payloads": extra}


def receipts():
    need(len(REC) == 63 and REC.keys() == policies().keys(), "63 receipts")
    schema = sha((CONF / "coupled-nn-policy.schema.json").read_bytes())
    sizes = {}
    for stem, (panel, p) in policies().items():
        name, s = stem.split("-")
        ref = A[s][name]
        r = REC[stem]
        test = r["test"]
        need(
            r["seed_hex"] == s * 32
            and r["config_sha256"] == sha(wire(p))
            and r["schema_sha256"] == schema
            and r["dataset_manifest_sha256"] == SOURCE["panels_sha256"][panel + ".csv"],
            "config and dataset",
        )
        need(
            all(
                p[key] == r[key]
                for key in ["teacher_mode", "propagation_mode", "online_feedback_mode"]
            ),
            "mode",
        )
        need((r["inputs"], r["nn2_inputs"]) == (1824, 17), "inputs")
        need(len(r["cycles"]) == p["train_cycles"], "cycle count")
        n = 2012 if p["train_start_date"] == EARLY else 1258
        k = p["oof_folds"]
        oof = r["oof"]
        need(
            (
                oof["folds"],
                oof["embargo_sessions"],
                oof["oof_sessions"],
                oof["oof_start_index"],
            )
            == (
                k,
                p["oof_embargo_sessions"],
                n - n // k if k else 0,
                n // k if k else 0,
            ),
            "oof sizes",
        )
        for j, c in enumerate(r["cycles"], 1):
            need(c["cycle"] == j, "cycle order")
            if k:
                need(
                    c["nn1_training"]["sessions"] == n
                    and c["nn2_training"]["sessions"] == n - n // k,
                    "oof training",
                )
            else:
                need(c["training"]["sessions"] == n, "joint training")
            for network in ("nn1", "nn2"):
                graph = c[network]
                need(
                    graph["hidden"]
                    == graph["input_reachable"]
                    == graph["output_reachable"]
                    and graph["cyclic"],
                    "reachability",
                )
                need(
                    graph["births"] == graph["protected_grace_neurons"], "newborn grace"
                )
        size = footprint(r)
        if name in ("full", "scale_10k_1m"):
            sizes[stem] = size
            need(
                R["l2_footprint_summary"][s][
                    "primary_regularized" if name == "full" else name
                ]
                == r["memory_footprint"],
                "summary bytes",
            )
        for key in (
            "settled_rate",
            "mean_ticks",
            "oscillating",
            "unsettled_hold_fallbacks",
            "updates",
        ):
            need(test[key] == ref[key], key)
        count = test["sessions"]
        need(
            sum(ref["sessions_by_asset"]) == count
            and len(ref["lag_end"]) == 6
            and ref["cost_end"]["1"] == ref["end"] == ref["lag_end"][0],
            "summary",
        )
        compare("summary_mean_usd", sum(ref["lag_end"]) / 6, ref["lag_mean"], 1e-8)
        compare(
            "factor_chain_usd",
            START
            * ref["overnight_factor"]
            * ref["intraday_factor"]
            * ref["fee_factor"],
            ref["end"],
            1e-6,
        )
        need(
            test["stable"] == [count, count] and test["unsettled_hold_fallbacks"] == 0,
            "settling",
        )
        pre, post = [test["model_state_sha256_" + x + "_test"] for x in ("pre", "post")]
        need((pre == post) == (name == "frozen"), "state mutation")
        if name in ("frozen", "online_loss_only"):
            need(
                test["updates"] == (0 if name == "frozen" else count - 1)
                and ref["switches"] == 0
                and ref["sessions_by_asset"] == [0, 0, count],
                "bills mandate",
            )
        else:
            need(ref["regret_events"] - test["updates"] in (0, 1), "pending update")
        if name.startswith(("cut_", "corrupt_")):
            primary = REC["full-" + s]
            need(
                r["cycles"] == primary["cycles"]
                and pre == primary["test"]["model_state_sha256_pre_test"],
                "training prefix",
            )
        for key in ("normalization_tri_comparison", "online_tri_comparison"):
            extras = {
                "almeida_pineda": r["almeida_pineda"],
                "state_mutated": pre != post,
            }
            need(
                all(v == (ref | extras)[a] for a, v in R[key][s].get(name, {}).items()),
                key,
            )
    for s in SEEDS:
        need(all(R["full"][s][key] == v for key, v in A[s]["full"].items()), "primary")
        need(
            R["almeida_pineda_summary"][s] == REC["full-" + s]["almeida_pineda"],
            "adjoint summary",
        )
        need(
            A[s]["row_l1_contraction"]["end"] == A[s]["unnormalized"]["end"],
            "normalization ledger",
        )
    return sizes


def publication():
    text = (ROUND / "results20.txt").read_text()
    need(
        C["random_generator"] == "PCG64"
        and C["random_seed"] == 20
        and C["primary_holm_family_size"] == 9,
        "multiplicity",
    )
    raw = {}
    winners = []
    best = max(v["end"] for v in R["passive"].values())
    best_lag = max(v["lag_mean"] for v in R["passive"].values())
    for seed in SEEDS:
        full = A[seed]["full"]
        naive = A[seed]["naive"]
        need(
            full["end"] - best == R["full"][seed]["difference_vs_best_passive"],
            "passive comparison",
        )
        winners.append(
            full["end"] > max(best, naive["end"])
            and full["lag_mean"] > max(best_lag, naive["lag_mean"])
        )
        for name, value in A[seed].items():
            row = next(
                line.split()
                for line in text.splitlines()
                if line.startswith(f"{seed} {name} ")
            )
            need(
                row[2:6]
                == [
                    f"{value['end']:.2f}",
                    f"{value['max_drawdown']:.2%}",
                    str(value["switches"]),
                    f"{value['lag_mean']:.2f}",
                ],
                "text metrics",
            )
        audit = C["by_seed"][seed]
        for key, n in [(SHIFT, 1753), (BLOCK, 4000), (LONG, 4000), (RANDOM, 10000)]:
            item = audit[key]
            v = (1 + item["as_good"]) / (n + 1)
            need(
                v == item["p"] and item.get("n", item.get("reps")) == n,
                "tail arithmetic",
            )
            if key != LONG:
                raw[seed, key] = v
        for key in ("full", "naive"):
            compare(
                "annual_chain_usd",
                START * math.prod(1 + x for x in audit["annual_" + key].values()),
                A[seed][key]["end"],
                1e-7,
            )
        need(
            full["lag_mean"] - naive["lag_mean"]
            == audit["paired_lag_mean_difference_vs_naive"],
            "lag pair",
        )
    adj = holm(raw)
    for (s, key), v in adj.items():
        item = C["by_seed"][s][key]
        line = next(row for row in text.splitlines() if row.startswith(s + " Holm(9):"))
        label = {SHIFT: "shift", BLOCK: "boot21", RANDOM: "rand"}[key]
        need(
            item["holm_p"] == v and f"{label} p={item['p']:.4f} (H={v:.4f})" in line,
            "Holm text",
        )
    passed = all(winners) and max(adj.values()) < 0.05
    need(not passed and not R["passed"] and "Primary passed: False" in text, "verdict")
    return {
        "passed": passed,
        "wealth_wins": sum(winners),
        "minimum_holm": min(adj.values()),
        "significant": sum(v < 0.05 for v in adj.values()),
    }


def offline():
    seals = (ROUND / "HASHES.txt").read_text().splitlines()
    need(len(seals) == 9 and len(set(seals)) == 9, "manifest")
    for pair in seals:
        digest, name = pair.split()
        need(sha((ROUND / name).read_bytes()) == digest, name)
    design = architecture()
    sizes = receipts()
    proof = math_checks()
    adjoints()
    return {
        "seals": len(seals),
        "architecture": design,
        "working_sets": sizes,
        "receipts": len(REC),
        "numerical_tests": proof,
        "primary": publication(),
    }


FINDINGS = {
    "history": "All primary training decisions have 757 closes, not 757 fully observed rows. First window begins 2011-12-28: three MSCI levels, eight SPY, 746 URTH. Three BTC rows lack intraday data; attention channels are missing. Only 496/1258 windows have full volume availability and none has complete auxiliary coverage.",
    "proxy": "Execution is a window start, not a contemporaneous quote. First/final hours each use twelve five-minute bars. Zero-volume training windows use standard marks; last session uses hourly data. SPY volume remains the equity volume even after the splice.",
    "clock": "Clock order and delayed updates hold. Prefix tests operate on dated archives including adjusted ETFs, dated prior features and transformed macros; no proof of unrevised vintages, liquidity or executable fills.",
    "coupling": "Five blocks produce four prediction folds. The five-session purge is one-sided before prediction; fold NN1 fits single-day labels. NN2 consumes the concatenated predictions.",
    "bellman": "Next overnight is credited before discounting the next decision. The 21-session training teacher crosses three internal boundaries for 60 starts, changing eight optimal state actions versus a fold-clipped teacher. No labels cross the training end. Online feedback remains single-day.",
    "online": "LossOnly means unconditional next-session updates, not a negative-return filter. Frozen and unconditional asset advantages stay below the scaled 0.004 gate. Regret updates include missed upside. The final pending example is not applied.",
    "hash": "Frozen equality covers serialized parameters and topology metadata, not activations, ledger, RNG state or every field of Pair.",
    "normalization": "Only hidden-source weights face the 0.85 row cap. Both reference modes use unit activation scaling. NN1 forecasts match, NN2 scores differ on every day but never change the selected asset.",
    "memory": "Forward totals count graph vector lengths including usize ages and row starts, u64 IDs and byte masks. Not resident or peak memory. Adjoint metadata counts three f64 hidden arrays rather than four and excludes the f64 sparse gradient.",
    "alignment": "The implicit Jacobian is correct on a fixed active set. The iterative diagnostic stops at tolerance or a cap; it is not the online learning rule and the alignment proxy omits decay.",
    "controls": "Fixed random matches initial size only; readouts learn. Naive still settles NN2 and shares the fallback. Delays shift recorded calls with initial bills, not policy refits. Cash is separate. Ridge penalties 100 through 100000 tie.",
    "inference": "Known historical path. Shift and bootstrap operate at lag zero. Random trials match switch counts, not realized dollar turnover. L63 is outside Holm. No primary success.",
    "scope": "Locked policy drives tuning parameters; architecture dimensions, stream identifiers, fold stride and numerical guards are code constants. Published evidence does not independently establish nested selection of all neural hyperparameters. No external hysteresis-network refit.",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--check", action="store_true", help="offline verification (default)"
    )
    mode.add_argument("--data-dir", type=Path, help="local pinned data archive")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = {
        "round": 20,
        "reviewed_revision": "23037c500071939b6d983c46ab31c43ca7d4cc9b",
        "offline": offline(),
    }
    if args.data_dir:
        with tempfile.TemporaryDirectory(prefix="round20-") as name:
            work = Path(name).resolve()
            need(not work.is_relative_to(ROOT), "use external temporary storage")
            pan = panels(sources(args.data_dir), work)
            fixture = run_engine(work)
            paths, runs = trajectories(pan, work)
            report.update(
                findings=FINDINGS,
                raw={
                    "source_digests": len(SOURCE["inputs_sha256"]),
                    "byte_identical_panels": sorted(pan),
                    "bars": SOURCE["btc"]["bars_5m"],
                    "zero_volume_bars": SOURCE["btc"]["zero_volume_bars"],
                    "empty_windows": {
                        k: len(v)
                        for k, v in SOURCE["btc"]["zero_volume_windows"].items()
                    },
                    "history": history(pan),
                },
                teacher=teacher_audit(pan["proxy"]),
                rust={
                    "fixture_sha256": fixture,
                    "byte_exact_receipts": len(paths),
                    "fee_multipliers": [0, 1, 2.5, 5],
                    "delays": list(range(6)),
                    "additional_ledgers": [
                        "BTC",
                        "URTH_MSCI",
                        "BIL",
                        "SHY",
                        "Cash",
                        "ma200",
                        "ridge_756_cost",
                        "ridge_756_argmax",
                    ],
                    "sessions": sum(map(len, paths.values())),
                    "by_seed": runs,
                },
                statistics=inference(pan["proxy"], paths),
            )
    report["maximum_absolute_errors"] = dict(ERR)
    payload = json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if args.output:
        args.output.write_text(payload)
    print(
        "Round 20: 9 seals, 63 receipts and offline checks OK; primary failed as published."
        if not args.data_dir
        else "Round 20: offline and raw-data checks OK; 63 exact Rust receipts, primary failed as published."
    )


if __name__ == "__main__":
    main()
