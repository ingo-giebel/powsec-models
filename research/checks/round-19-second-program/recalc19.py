#!/usr/bin/env python3
"""Round 19 second program. Only the isolated comparator runs sealed code."""

import argparse
import ast
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

for var in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[var] = "1"
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
SRC = HERE.parents[1] / "round-19-selforg"
OUT = HERE / "recalc19.json"
PINS = {
    "round7/full7.pkl": "d2831e11d9276494a941b6169ef5ad46d572dcbb2b26d7ec23a74faeb6e79e93",
    "round4/shared-data/btc-5min.npz": "61aff4dfe74b6416e37db3ca07473921babadab5c86f8f973b73f3099ee0d3de",
    "round11/data/coins.json": "38d6924e3d381aebcae0b6e613954671485cfc39a176845d49edb160de6cc5ed",
    "round11/coins11.csv": "c4ad955b25c7559155cdac9b4bb55af22fe9a03118e4203a1db119754e2bb70d",
    "round11/eval11.pkl": "e4ef6f5bc534e3b261a98b40af18b1fda66c5c17bfd026cd2cc1ae5c474d05e4",
    "round12/shares12.npz": "7aac037692d9326b28d3a9a9a14c4bc91ac17f3257e6acb73e37b3f1387fb16b",
}
DAILY, BARS, COINS, META, EVAL, SHARES = PINS
C = np.array([20, 5, 2]) * 1e-4
RIDGE = "Static Ridge Policy Baseline"
BTC = "Always Bitcoin"
EQ = "Equal 1/3 Rebalanced"
MIX = "Equal 1/3, every month start"


def read(name):
    return json.loads((SRC / (name + "19.json")).read_text())


def verify(root, pins):
    for name, pin in pins.items():
        with (root / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != pin:
                raise ValueError(name)


def seals():
    pins = {
        n: h
        for h, n in (s.split() for s in (SRC / "HASHES.txt").read_text().splitlines())
    }
    assert len(pins) == 16
    verify(SRC, pins)
    return len(pins)


# Out-of-process black-box comparator. No author object enters the engine.
# Emit the missing full-precision ensemble paths, not author performance numbers.
ORACLE = """
import json,sys,numpy as np,correction19 as c
from pathlib import Path
spec=json.load(sys.stdin)
v=c._load_json('val19.json')['locked_params']
relock=c._load_json('correction19.json')['core']['morphact_repaired']['locked_params']
paths={}
if 'capture' in spec:
    b=c.load_multi_asset_bundle(Path(spec['root']))
    tasks=[]
    for i in spec['capture']:
        a=list(v)[i%8]
        patch='sparse_morph' if i==12 else 'none'
        for s in range(9):
            for mech in spec['mech']:
                tasks.append((str(i)+('a' if mech else 'b'),a,patch,relock if i==12 else v[a],s,'b',c.HOLD_YEARS,mech,None))
    for (key,a),runs in c._run(tasks, min(len(tasks),12),{'b':b}).items():
        paths[key]=c._ensemble(runs).tolist()
"""


def oracle(**spec):
    raw = subprocess.check_output(
        [sys.executable, "-B", "-c", ORACLE + "\nprint(json.dumps(paths))"],
        input=json.dumps(spec).encode(),
        cwd=SRC,
    )
    return json.loads(raw)


def save(key, val):
    doc = json.loads(OUT.read_text()) if OUT.exists() else {}
    if "partial" not in doc:
        doc = {"partial": {}}
    doc["partial"].update({key: val})
    OUT.write_text(json.dumps(doc, allow_nan=False))
    print(key, "complete")


def capture(root, key):
    ids, mech = {
        "neat": ([6], [True, False]),
        "fast": ([2], [True, False]),
        "maps": ([0, 1], [True, False]),
        "torch": ([3, 4, 5, 7, 12], [True, False]),
    }[key]
    save(key, oracle(root=str(root), capture=ids, mech=mech))


def funds(hold, w, net):
    """Newton on discounted cash residual. Iterate until the active set clears."""
    V = hold.sum(-1, keepdims=True)
    for _ in range(5):
        a = np.where(w * V > hold, 1 / net, net)
        V = (a * hold).sum(-1, keepdims=True) / (a * w).sum(-1, keepdims=True)
        delta = w * V - hold
        if np.max(np.abs(np.where(delta > 0, delta / net, delta * net).sum(-1))) < 1e-7:
            return w * V
    raise ArithmeticError("unsettled trade")


def ledger(w, p, fee=1.0):
    assert len(p) == len(w) + 1 and np.all(p > 0) and np.min(w) >= 0
    net = 1 - C * fee
    units = np.zeros_like(w, dtype=float)
    turn = []
    last = None
    for t, target in enumerate(w):
        if t == 0:
            h = target * (100000 / (target / net).sum())
        elif np.abs(target - last).sum() <= 1e-9:
            units[t] = units[t - 1]
            continue
        else:
            old = p[t] * units[t - 1]
            h = funds(old, target, net)
            turn.append(0.5 * np.abs(h - old).sum() / old.sum())
        units[t] = h / p[t]
        last = target
    return (
        np.r_[100000.0, (units * p[1:]).sum(1)],
        units,
        np.sum(turn) * 252 / len(w),
        int(np.sum(np.array(turn) > 1e-4)),
    )


def smoke():
    a, b = [
        ledger(np.array([[1.0, 0, 0], [0, 1, 0], x]), np.ones((4, 3)))
        for x in ([0, 1, 0], [0.5, 0.5, 0])
    ]
    assert np.array_equal(a[0][:3], b[0][:3]) and np.array_equal(a[1][1], a[1][2])
    assert abs(a[0][2] - 99550.5998) < 1e-9
    return {"step2": float(a[0][2]), "difference": float(a[0][2] - b[0][2])}


def swing(s):
    return np.sqrt(21 * s.diff().pow(2).ewm(halflife=30, min_periods=60).mean())


def price(s):
    def roll(x, k):
        return x.rolling(k, k // 2)

    def vol(k):
        return roll(s.diff(), k).std() + 1e-9

    y = vol(252)
    m = [s.diff(k) / (y * np.sqrt(k)) for k in (5, 21, 63, 126, 252)]
    hi = roll(s, 252)
    two = roll(s, 504)
    return np.column_stack(
        m
        + [
            s.diff(504).fillna(s.diff(252)) / (y * np.sqrt(504)),
            (s - hi.max()) / (y * np.sqrt(252)),
            (s - two.max()) / (y * np.sqrt(504)),
            (s - two.min()) / (y * np.sqrt(504)),
            np.log(vol(21) / y),
            np.log(vol(63) / vol(504)),
            hi.apply(lambda x: x.size - 1 - x.argmax(), raw=True) / 252,
            (s - roll(s, 200).mean()) / (y * np.sqrt(200)),
            m[2] - m[4],
        ]
    ).clip(-5, 5)


def daily(root):
    p, e, _ = pd.read_pickle(root / DAILY)["A"]["btc"]
    d = p.index
    p = p[["BTC", "MSCI", "TBILL"]]
    with np.load(root / BARS) as z:
        t, c, v, o = (z[k] for k in ("ts", "close", "volume", "open"))
    dt = np.diff(t)
    assert (dt == 300).all() and t[0] % 86400 == 0
    idx = pd.to_datetime(t[::288], unit="s")
    V = v.reshape(-1, 288).sum(1)
    proxy = np.divide(
        (v * c).reshape(-1, 288).sum(1), V, out=c.reshape(-1, 288).mean(1), where=V > 0
    )
    rv = np.maximum(
        (np.diff(np.log(c), prepend=np.log(c[0])) ** 2).reshape(-1, 288).sum(1), 1e-10
    )
    audit = {
        "total_bars": len(t),
        "duplicate_timestamps": int(sum(dt == 0)),
        "gap_intervals_gt_step": int(sum(dt > 300)),
        "zero_volume_bars": int(sum(v <= 0)),
        "days_total": len(idx),
        "days_incomplete_lt_288": 0,
        "days_zero_total_volume": int(sum(V <= 0)),
        "first_utc": pd.Timestamp(t[0], unit="s", tz="UTC").isoformat(),
        "last_utc": pd.Timestamp(t[-1], unit="s", tz="UTC").isoformat(),
    }
    prev = c[287:-1:288]
    first = o[288::288]
    last = c[575::288]
    error = np.max(abs((first / prev) * (last / first) - last / prev))
    assert error < 5e-14
    g = pd.DataFrame({"proxy": proxy, "vol": V, "rv": rv}, index=idx).reindex(d)
    s = np.log(p.BTC)
    sg = swing(s)
    m = np.log(p.MSCI)

    def ratio(a, eps):
        return np.log((a.rolling(5, 2).mean() + eps) / (a.rolling(63, 15).mean() + eps))

    intra = np.column_stack(
        [
            ratio(g.vol.ffill().fillna(0), 1e-9),
            0.5 * ratio(g.rv.ffill().fillna(1e-6), 1e-10),
            ((s - np.log(g.proxy)) / (sg + 1e-6)).where(g.proxy.notna(), 0),
        ]
    ).clip(-4, 4)
    cross = e[["MSCI.m_mom63", "MSCI.m_mom252", "MSCI.m_d200", "MSCI.m_vol"]]
    macro = e[
        [
            "RISK.stress",
            "RISK.stress21",
            "RISK.credit",
            "RATES.dollar",
            "RATES.slope",
            "LIQ.m2",
        ]
    ]
    x = np.column_stack(
        [
            price(s),
            intra,
            cross,
            ((s.diff(21) - m.diff(21)).fillna(0) / (sg + 1e-6)).clip(-4, 4),
            macro,
        ]
    )
    return d, p.values, x, sg.values, audit, float(error)


def soft(x):
    z = np.exp(x - x.max(1, keepdims=True))
    return z / z.sum(1, keepdims=True)


def teacher(p, sg, h):
    r = np.log(np.maximum(p[1:] / p[:-1], 0.05))
    path = np.lib.stride_tricks.sliding_window_view(r, h, axis=0).cumsum(2)
    dd = (np.maximum.accumulate(path.clip(min=0), axis=2) - path).max(2)
    a = path[:, :, -1]
    u = a - a[:, 2:] - 1.5 * (C + C[-1]) - 0.35 * dd
    u[:, 2] = 0
    scale = np.maximum(0.025, 0.45 * np.sqrt(h / 21) * sg[: len(a)])
    return soft((u / scale[:, None]).clip(-12, 12))


def scale(x):
    use = np.isfinite(x).sum(0) >= 40
    mu = np.nanmean(x, 0)
    sd = np.nanstd(x, 0) + 1e-6
    return np.stack([np.where(use, mu, 0), np.where(use & (sd > 1e-6), sd, 1), use])


def ksom(x, z, seed, size, active):
    rng = np.random.default_rng(seed)
    k = size**2
    idx = rng.choice(len(x), k, replace=False)
    nodes = x[idx] + rng.normal(0, 0.1, (k, x.shape[1]))
    affected = 0
    worst = 0.0
    if active:
        coords = np.indices((size, size)).reshape(2, -1)
        grid = ((coords[:, :, None] - coords[:, None, :]) ** 2).sum(0)
        freq = np.ones(k) / k
        order = np.concatenate([rng.permutation(len(x)) for _ in range(18)])
        learn = np.geomspace(0.35, 0.02, len(order))
        width = np.geomspace(size / 2, 0.6, len(order))
        for i, j in enumerate(order):
            v = x[j] - nodes
            dist = np.einsum("ij,ij->i", v, v)
            b = (dist + 1.5 * freq).argmin()
            affected += int(b != dist.argmin())
            worst = max(worst, float(1.5 * (freq.max() - freq.min())))
            nodes += v * (learn[i] * np.exp(-grid[b] / (2 * width[i] ** 2)))[:, None]
            freq *= 0.995
            freq[b] += 0.005
    dist = ((np.vstack([x, z])[:, None] - nodes) ** 2).sum(2)
    temp = max(0.5, 1.6 * np.median(dist[: len(x)].min(1)))
    a = np.exp(dist / (-2 * temp))
    a /= a.sum(1, keepdims=True) + 1e-8
    return a[: len(x)], a[len(x) :], affected, worst


def predict(data, start, end, seed=0, size=0, active=True):
    d, p, x, sg = data[:4]
    Y = teacher(p, sg, 21)
    rows = []
    sc = []
    changed = 0
    bias = 0.0
    for y in range(start, end + 1):
        a, b = d.searchsorted([f"{y}-01-01", f"{y + 1}-01-01"])
        b = min(b, len(p) - 1)
        train = slice(300, a - 21)
        s = scale(x[train])
        sc.append(s)

        def std(t, s=s):
            return np.nan_to_num(((x[t] - s[0]) / s[1]).clip(-4.5, 4.5)) * s[2]

        f, z = std(train), std(slice(a, b))
        if size:
            f, z, n, w = ksom(f, z, 20261227 + 10000 * seed + 37 * y, size, active)
            changed += n
            bias = max(w, bias)
        penalty = np.full(f.shape[1] + 1, 1.0 if size else 10.0)
        penalty[-1] = 0.05 if size else 0.1
        # Augment observations instead of using the normal equations.
        A = np.vstack([np.c_[f, np.ones(len(f))], np.diag(np.sqrt(penalty))])
        B = np.c_[z, np.ones(len(z))]
        Yt = np.log(Y[train].clip(0.001, 1))
        Yt -= Yt.mean(1, keepdims=True)
        coef = np.linalg.lstsq(A, np.pad(Yt, ((0, len(penalty)), (0, 0))), rcond=None)[
            0
        ]
        rows.append(soft((B @ coef).clip(-12, 12)))
    return np.vstack(rows), np.array(sc), changed, bias


def band(w, eps):
    out = w.copy()
    for t in range(1, len(w)):
        if np.abs(out[t] - out[t - 1]).sum() <= eps:
            out[t] = out[t - 1]
    return out


def summary(w, p):
    paths = []
    for lag in range(6):
        lagged = np.vstack([np.tile([0.0, 0.0, 1.0], (lag, 1)), w[: len(w) - lag]])
        curve, _, turn, n = ledger(lagged, p)
        paths.append(curve)
        if lag == 0:
            excess = curve[1:] / curve[:-1] - p[1:, 2] / p[:-1, 2]
            stats = {
                "final": curve[-1],
                "max_dd": (curve / np.maximum.accumulate(curve) - 1).min(),
                "ann_turnover": turn,
                "trades": n,
                "sharpe": 252 * excess.mean() / (np.sqrt(252) * excess.std() + 1e-12),
            }
    daily = np.diff(np.log(paths), axis=1).mean(0)
    stats.update(
        later=[v[-1] for v in paths],
        mean_later=np.mean([v[-1] for v in paths]),
        val_score=252 * daily.mean()
        + 0.5 * stats["max_dd"]
        - 0.002 * stats["ann_turnover"],
    )
    return stats, daily


def trial(job):
    root, start, end, size, seed = job
    data = daily(root)
    if start == 2016:
        n = data[0].searchsorted("2020-01-01")
        data = tuple(a[:n] for a in data[:4])
    raw, _, hits, bias = predict(data, start, end, seed, size)
    return size, seed, raw, hits, bias


def refit(root):
    v = read("val")
    a = next(iter(v["locked_params"]))
    assert a == v["selected_primary_candidate"]
    data = daily(root)
    d, p = data[:2]
    t, u = d.searchsorted(["2016", "2020"])
    pv = p[t:u]
    jobs = [(root, 2020, 2026, 6, s) for s in range(9)] + [
        (root, 2016, 2019, k, s) for s in range(3) for k in (6, 8)
    ]
    with ProcessPoolExecutor(12) as pool:
        r = list(pool.map(trial, jobs))
    scores = []
    for row in v["sweeps"][a]:
        cfg = row["params"]
        w = np.mean(
            [
                band(q, cfg["hold_band"])
                for k, _, q, _, _ in r[9:]
                if k == cfg["grid_size"]
            ],
            0,
        )
        scores.append(summary(w, pv)[0]["val_score"])
        assert abs(scores[-1] - row["val_score"]) < 1e-10, (scores, row)
    assert np.argmax(scores) == 0 and max(scores) > max(
        x for k, x in v["locked_val_scores"].items() if k != a
    )
    frozen = np.mean(
        [band(predict(data, 2020, 2026, s, 6, False)[0], 0.08) for s in range(9)], 0
    )
    trained = np.mean([band(q, 0.08) for _, _, q, _, _ in r[:9]], 0)
    paths = json.loads(OUT.read_text())["partial"]["maps"]
    delta = [
        float(np.max(abs(q - np.array(paths[key]))))
        for key, q in [("0a", trained), ("0b", frozen)]
    ]
    assert max(delta) < 1e-10, delta
    save(
        "refit",
        {
            "scores": scores,
            "max_score_error": max(
                abs(s - row["val_score"]) for s, row in zip(scores, v["sweeps"][a])
            ),
            "weight_errors": delta,
            "conscience_changed_winners": sum(x[-2] for x in r[:9]),
            "largest_bias_range": max(x[-1] for x in r[:9]),
        },
    )


def perturb(root, tmp, cut, stress):
    """Project only the cache fields consumed by Round 19; never modify a source."""
    for key in PINS:
        (tmp / key).parent.mkdir(parents=True, exist_ok=True)
    p, e, g = pd.read_pickle(root / DAILY)["A"]["btc"]
    n = p.index.searchsorted(cut, side="right")
    if stress:
        p.iloc[n:] *= 100
        e.iloc[n:] *= 100
    else:
        p, e, g = p.iloc[:n], e.iloc[:n], g[:n]
    pd.to_pickle({"A": {"btc": (p, e, g)}}, tmp / DAILY)
    with np.load(root / BARS) as z:
        t = z["ts"]
        a = t.searchsorted((cut + pd.Timedelta(days=1)).value // 10**9)
        q = dict(z)
        if stress:
            for k, field in q.items():
                if k != "ts":
                    field[a:] *= 100
        else:
            q = {k: v[:a] for k, v in q.items()}
        np.savez(tmp / BARS, **q)
    coins = json.loads((root / COINS).read_text())
    empty = 0
    available = set()
    for ticker, entry in coins.items():
        days = np.array(entry["days"])
        j = int(np.searchsorted(days, str(cut.date()), side="right"))
        empty += j == 0
        for k, lst in list(entry.items()):
            if isinstance(lst, list):
                if not stress:
                    entry[k] = lst[:j]
                elif k != "days":
                    lst[j:] = [100 * float(u) for u in lst[j:]]
        if not entry["days"]:
            continue
        base = ticker[:-4]
        available.add(base)
        gaps = np.diff(np.asarray(entry["days"], dtype="datetime64[D]")).astype(int)
        for i in range(
            np.sum((gaps >= 3) & (abs(np.diff(np.log(entry["close"]))) > np.log(3)))
        ):
            available.add(f"{base}#{i + 2}")
    (tmp / COINS).write_text(json.dumps(coins))
    (tmp / META).write_bytes((root / META).read_bytes())
    z = pd.read_pickle(root / EVAL)
    keep = np.isin(z["keep"], list(available))
    t = np.asarray(z["T"])
    lp = z["LP"]
    if stress:
        lp[n:] += np.log(100)
    else:
        lp = lp[:n]
        t = t[t + 1 < n]
    pd.to_pickle(
        {
            "T": t,
            "keep": np.array(z["keep"])[keep].tolist(),
            "LP": lp[:, keep],
            "act": z["act"][: len(t), keep],
        },
        tmp / EVAL,
    )
    with np.load(root / SHARES) as z:
        q = {k: z[k] for k in ("days", "names", "R", "rf", "X")}
        j = q["days"].searchsorted(cut.to_datetime64(), side="right")
        for k in ("days", "rf", "X", "R"):
            m = q[k].T if k == "R" else (q[k].swapaxes(0, 1) if k == "X" else q[k])
            if stress:
                if k == "R":
                    m[j] += np.log(100)
                if k == "X":
                    m[j:] *= 100
            else:
                q[k] = q[k][:, :j] if k in ("R", "X") else q[k][:j]
        np.savez(tmp / SHARES, **q)
    return int(empty), int(keep.sum())


ORACLE += """
if 'roots' in spec:
    import data19 as data
    roots=spec['roots'];years=tuple(spec['years']);n=spec['n'];start=spec['start']
    bundles={i:c.load_multi_asset_bundle(Path(root)) for i,root in enumerate(roots)}
    tasks=[];base=bundles[0];count=n-start-1
    paths['state']=base['X_state'][:n].tolist()
    paths['targets']={str(h):base['targets_by_h'][h]['w_teacher'][300:n-h].tolist() for h in (5,21,63)}
    for i,b in bundles.items():
        paths[str(i)]={}
        for key in ('X_state','X_seq','X_state_vwap','X_state_close_only','R_all'):
            end=n-int(key=='R_all');np.testing.assert_equal(b[key][:end],base[key][:end])
        scales=[]
        for y in years:
            stop=b['cal'].searchsorted(str(y))-21
            for key in ('X_state','X_seq'):
                scales.extend(np.ravel(c.so.fit_causal_scaler(b[key][300:stop])))
        paths[str(i)]['scale']=np.array(scales).tolist()
        bench=c.so.build_reference_benchmarks(b,years)
        for key,w in bench.items():paths[str(i)][key]=w[:count].tolist()
        for a in v:tasks.append((str(i),a,'none',v[a],0,i,years,True,None))
        tasks.append((str(i)+'r',c.MORPH,'sparse_morph',relock,0,i,years,True,None))
    runs=c._run(tasks,12,bundles)
    for (key,a),seeds in runs.items():
        w=seeds[0][0][:count];paths[key[0]][a+key[1:]]=w.tolist()
    for i,b in bundles.items():
        for key,w in list(paths[str(i)].items()):
            if key!='scale':paths[str(i)]['ledger '+key]=data.wealth_self_financing(np.array(w),b['R_all'][start:n-1])[0].tolist()
"""


def prefix(root, when):
    cut = pd.Timestamp(when)
    end = cut.year
    start = 2016 if end == 2019 else 2020
    base = daily(root)
    d, p, x, sg = base[:4]
    n = d.searchsorted(cut, side="right")
    a = d.searchsorted(str(start))
    rep = {
        "decisions": int(n - a - 1),
        "last_decision": str(d[n - 2].date()),
        "mark": when,
    }
    with tempfile.TemporaryDirectory() as work:
        roots = [root, Path(work) / "short", Path(work) / "stress"]
        for i, path in enumerate(roots[1:]):
            rep[["short", "stress"][i]] = perturb(root, path, cut, i)
        res = oracle(
            roots=list(map(str, roots)),
            n=int(n),
            start=int(a),
            years=list(range(start, end + 1)),
        )

        def diff(u, v):
            u, v = np.asarray(u), np.asarray(v)
            assert u.shape == v.shape and np.array_equal(np.isnan(u), np.isnan(v))
            return float(np.nanmax(abs(u - v)))

        rep["state_vs_sealed"] = diff(x[:n], res["state"])
        assert rep["state_vs_sealed"] < 1e-10
        rep["teacher_vs_sealed"] = max(
            diff(teacher(p[:n], sg[:n], h)[300:], res["targets"][str(h)])
            for h in (5, 21, 63)
        )
        assert rep["teacher_vs_sealed"] < 1e-10
        ref = {}
        rep["prefix_max"] = {}
        for i, path in enumerate(roots):
            data = daily(path)
            quotes = data[1][a:n]
            box = res[str(i)]

            def check(group, key, value, i=i):
                if i == 0:
                    ref[key] = value
                err = diff(ref[key], value)
                assert err == 0, (i, key, err)
                rep["prefix_max"][group] = max(rep["prefix_max"].get(group, 0), err)

            check("features", "x", data[2][:n])
            check("scalers", "sealed", box.pop("scale"))

            def trace(key, w, quotes=quotes):
                wc, u, _, _ = ledger(w, quotes)
                check("units", "unit " + key, u)
                check("wealth", "cash " + key, wc)
                check("decisions", key, w)

            for k, v in box.items():
                if k.startswith("ledger "):
                    check("wealth", k, v)
                else:
                    trace(k, np.array(v))
            for size, active, key in [
                (0, True, RIDGE),
                (6, True, "KOHONEN_KSOM_REGIME"),
                (6, False, "twin"),
            ]:
                raw, sc, _, _ = predict(data, start, end, 0, size, active)
                check("scalers", "independent", sc)
                w = band(raw, 0.08 if size else 0.1)[: n - a - 1]
                trace("independent " + key, w)
                if key != "twin":
                    assert diff(w, box[key]) < 1e-10
        rep["paths_per_case"] = len(box) // 2 + 3
    save(when, rep)


def random_trader(job):
    p, idx, frequency, turn, obs, matched = job
    T = len(p) - 1
    rate = frequency / T
    seed = 7000 + 10 * idx if matched else 10300 + idx

    def simulate(n, step, pilot=False):
        rng = np.random.default_rng(seed + int(matched and not pilot))
        tot = 0.0
        final = []
        m = n if matched else 2000
        for _ in range(n // m):
            if not matched:
                draws = rng.random((m, T)) < rate
                draws[:, 0] = False
                choices = rng.dirichlet([1.0] * 3, draws.sum())
                j = 0
            w = rng.dirichlet([1.0] * 3, m)
            h = 100000 * w / (w / (1 - C)).sum(1, keepdims=True)
            for t in range(1, T):
                h *= p[t] / p[t - 1]
                if matched:
                    k = np.flatnonzero(rng.random(m) < rate)
                    q = rng.dirichlet([1.0] * 3, m)[k]
                    w[k] += step * (q - w[k])
                else:
                    k = np.flatnonzero(draws[:, t])
                    w[k] = choices[j : j + len(k)]
                    j += len(k)
                if not len(k):
                    continue
                old = h[k]
                h[k] = funds(old, w[k], 1 - C)
                if matched:
                    tot += np.sum(abs(h[k] - old).sum(1) / old.sum(1))
            final.extend((h * (p[-1] / p[-2])).sum(1))
        return np.array(final), tot * 126 / n / T

    step = 1.0
    if matched:
        left, right = 0.0, 1.0
        for _ in range(9):
            mid = (left + right) / 2
            if simulate(300, mid, True)[1] > turn:
                right = mid
            else:
                left = mid
        step = (left + right) / 2
    finals, got = simulate(10000, step)
    return {
        "p": float((1 + np.sum(finals >= obs)) / 10001),
        "median": np.median(finals),
        "step": step,
        "turn": got if matched else None,
    }


def chimps(root, matched):
    d, p = daily(root)[:2]
    p = p[d.searchsorted("2020") :]
    test = read("test")["strategies"]
    core = read("correction")["core"]
    jobs = []
    keys = (
        list(core["turnover_matched_chimpanzees"])
        if matched
        else list(read("val")["locked_params"])
    )
    for i, k in enumerate(keys):
        row = (core["strategies"] if matched else test)[k]
        jobs.append((p, i, row["trades"], row["ann_turnover"], row["final"], matched))
    with ProcessPoolExecutor(9) as pool:
        out = dict(zip(keys, pool.map(random_trader, jobs)))
    for k, j in out.items():
        if matched:
            ref = core["turnover_matched_chimpanzees"][k]
            assert (
                j["step"] == ref["step_fraction"]
                and j["p"] == ref["p_chimp_turnover_matched"]
                and abs(j["turn"] - ref["chimp_ann_turnover"]) < 1e-10
                and abs(j["median"] - ref["median_final_usd"]) < 1e-6
            ), (k, j, ref)
        else:
            assert j["p"] == test[k]["p_chimp"], (k, j)
    save("matched" if matched else "registered", out)


def univ(lp):
    vol = swing(lp) + 1e-9
    ret = lp.diff()
    neg = ret.clip(upper=0).pow(2).rolling(63, 31).sum()
    total = ret.pow(2).rolling(63, 31).sum()
    return np.c_[
        price(lp),
        np.log(vol / (swing(lp).expanding(126).median() + 1e-9)).clip(-4, 4),
        (4 * neg / (total + 1e-12) - 2).clip(-2, 2),
    ]


# Compare each native series on common dates, never backfill a missing prefix.
ORACLE += """
if 'panel' in spec:
    import data19 as data,pandas as pd,hashlib
    r=Path(spec['panel']);p=pd.read_pickle(r/'round7/full7.pkl')['A']['btc'][0]
    h=data.load_cross_market_panels(r,p.index,p.TBILL)
    for key,t in h['coins_483']['tabs'].items():
        n=t['days'].searchsorted(spec['date'],side='right')
        if n:paths[key]=hashlib.sha256(np.nan_to_num(t['X_univ'][:n]).round(9).tobytes()).hexdigest()
    if spec['full']:
        pools=c._registered_pools(h);repaired,counts=c._repaired_pools(h)
        paths['counts']=counts
        paths['sizes']={str(k):len(z[0]) for k,z in pools.items()}
"""


def panel_digest(root, when, cap=None):
    d = pd.read_pickle(root / DAILY)["A"]["btc"][0].index
    z = pd.read_pickle(root / EVAL)
    panels = json.loads((root / COINS).read_text())
    result = {}
    close_error = 0.0
    lens = {}
    for j, key in enumerate(z["keep"]):
        ticker, *part = key.split("#")
        entry = panels[ticker + "USDT"]
        price_series = pd.Series(
            entry["close"], index=pd.DatetimeIndex(entry["days"]), dtype=float
        )
        s = np.log(price_series[price_series > 0].groupby(level=0).last())
        split = (
            s.index.to_series().diff().dt.days.ge(3) & s.diff().abs().gt(np.log(3))
        ).cumsum() + 1
        s = s[split == int((part or [1])[0])]
        mask = (d >= s.index[0]) & (d <= s.index[-1])
        lp = s.reindex(d[mask], method="pad")
        m = lp.index.searchsorted(when, side="right")
        if not m:
            continue
        diff = lp.values[:m] - z["LP"][mask, j][:m]
        if np.any(np.isfinite(diff)):
            close_error = max(close_error, float(np.nanmax(abs(diff))))
        if cap:
            m = min(m, cap[key])
        result[key] = hashlib.sha256(
            np.nan_to_num(univ(lp)[:m]).round(9).tobytes()
        ).hexdigest()
        lens[key] = m
    return result, close_error, lens


def panels(root, when):
    with tempfile.TemporaryDirectory() as work:
        ref = None
        report = {}
        raw = {}
        for i, path in enumerate([root, Path(work) / "short", Path(work) / "stress"]):
            if i:
                perturb(root, path, pd.Timestamp(when), i == 2)
            obs, err, lens = panel_digest(path, when)
            expected = oracle(panel=str(path), date=when, full=i == 0)
            if not i:
                report.update(
                    counts=expected.pop("counts"),
                    sizes=expected.pop("sizes"),
                    prefix_assets=len(obs),
                    max_log_price_error=err,
                )
                ref = obs
                full_lens = lens
            assert obs == expected, (
                [k for k in obs if obs[k] != expected.get(k)][:10],
                len(obs),
                len(expected),
            )
            if i:
                report["missing_stale_tail_" + str(i)] = {
                    k: int(full_lens[k] - lens[k])
                    for k in obs
                    if lens[k] != full_lens[k]
                }
                assert obs == panel_digest(root, when, lens)[0]
            else:
                assert obs == ref
            z = pd.read_pickle(path / EVAL)
            keep = z["keep"]
            mask = np.isin(keep, sorted(obs))
            d = pd.read_pickle(path / DAILY)["A"]["btc"][0].index
            n = d.searchsorted(when, side="right")
            with np.load(path / SHARES) as e:
                j = e["days"].searchsorted(np.datetime64(when), side="right")
                for key, m in [
                    ("X", e["X"][:, :j]),
                    ("RF", e["rf"][:j]),
                    ("R", e["R"][:, :j]),
                    ("LP", z["LP"][:n, mask]),
                    ("act", z["act"][z["T"] + 1 < n][:, mask]),
                ]:
                    if not i:
                        raw[key] = m.copy()
                    np.testing.assert_equal(raw[key], m)
        report.update(panel_prefix_mismatches=0)
        save("panels" + when, report)


def bootstrap(diff, seed):
    n = len(diff)
    d = 252 * diff
    blocks = np.lib.stride_tricks.sliding_window_view(np.r_[d, d[:20]], 21).mean(1)
    boot = blocks[
        np.random.default_rng(seed).integers(n, size=(10000, (n + 20) // 21))
    ].mean(1)
    obs = d.mean()
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return {
        "ann_log_growth_diff": obs,
        "ci95_low": lo,
        "ci95_high": hi,
        "p_two_sided": float((1 + np.sum(abs(boot - obs) >= abs(obs))) / 10001),
    }


def holm(ps):
    out = {}
    high = 0.0
    for i, k in enumerate(sorted(ps, key=ps.get)):
        high = min(1.0, max(high, (len(ps) - i) * ps[k]))
        out[k] = high
    return out


def timing(w, p, obs):
    n = len(w)
    assert n == 1753
    starts = np.arange(21, n - 20)
    assert len(starts) == 1712
    changed = np.abs(w - np.roll(w, 1, axis=0)).sum(1) > 1e-9
    target = w[starts]
    h = 100000 * target / (target / (1 - C)).sum(1, keepdims=True)
    for t in range(1, n):
        h *= p[t] / p[t - 1]
        idx = (starts + t) % n
        take = changed[idx]
        if take.any():
            h[take] = funds(h[take], w[idx[take]], 1 - C)
    wealth = (h * p[-1] / p[-2]).sum(1)
    return float((1 + np.sum(np.log2(wealth) >= np.log2(obs) - 1e-12)) / 1713)


def performance(job):
    name, w, p, stress = job
    s, logs = summary(w, p)
    s.pop("val_score")
    s["p_itself"] = timing(w, p, s["final"])
    if stress:
        s["fees"] = {
            str(c) + "x": ledger(w, p, c)[0][-1] for c in (0.0, 0.5, 1.0, 2.0, 2.5, 5.0)
        }
    return name, s, logs


def benchmarks(d, p, data):
    n = len(d)
    w = {
        k: np.tile(row, (n, 1))
        for row, k in zip(np.eye(3), (BTC, "Always MSCI World", "Always US T-Bills"))
    }
    month = d.to_period("M")
    starts = np.r_[True, month[1:] != month[:-1]]
    prev = np.maximum.accumulate(starts * np.arange(n))
    w[EQ] = 1 / 3 + ((prev // 15) % 2)[:, None] * np.array([2e-8, -2e-8, 0])
    w[MIX] = 1 / 3 + ((starts.cumsum() - 1) % 2)[:, None] * np.array([2e-8, 0, -2e-8])
    w[RIDGE] = band(predict(data, 2020, 2026)[0], 0.1)
    return w


def results(root, partial):
    v = read("val")
    test = read("test")
    core = read("correction")["core"]
    ctrl = read("controls")
    arch = list(v["locked_params"])
    data = daily(root)
    d, p, _x, sg, audit, error = data
    assert audit == ctrl["btc_5min_bar_quality_audit"]
    a, b = d.searchsorted(["2016", "2020"])
    pv = p[a:b]
    check = summary(
        band(predict(tuple(z[:b] for z in data[:4]), 2016, 2019)[0], 0.1), pv
    )[0]
    vr = v["reference_benchmarks_val"][RIDGE]
    assert (
        abs(check["val_score"] - vr["val_score"]) < 1e-10
        and abs(check["final"] - vr["final_usd"]) < 1e-6
    )
    maturity = {}
    for h in (5, 21, 63):
        labels = teacher(p[:b], sg[:b], h)
        late = 0
        rows = 0
        for y in range(2016, 2021):
            end = d.searchsorted(str(y))
            ix = np.arange(300, end - h)
            rows += len(ix)
            assert np.isfinite(labels[ix]).all()
            late += int(np.sum(d[ix + h].year >= y))
        assert late == 0
        maturity[str(h)] = {
            "annual_training_rows_through_2020_fit": rows,
            "late": late,
            "last_label": str(d[ix[-1] + h].date()),
        }
    w = benchmarks(d[b:-1], p[b:], data)
    first = set(w) - {MIX}
    repaired = {}
    for group in ("neat", "maps", "fast", "torch"):
        for k, arr in partial[group].items():
            idx = int(k[:-1])
            a = arch[idx % 8]
            label = (
                ("repaired" if idx == 12 else "selforg")
                if k[-1] == "a"
                else ("repaired_static" if idx == 12 else "static")
            )
            key = a + "|" + label
            w[key] = np.asarray(arr)
            if label == "selforg":
                first.add(key)
            if label.startswith("repaired"):
                repaired[a] = a + "|repaired"
    with ProcessPoolExecutor(12) as pool:
        runs = list(
            pool.map(performance, [(k, q, p[b:], k in first) for k, q in w.items()])
        )
    stats = {k: s for k, s, _ in runs}
    logs = {k: x for k, _, x in runs}
    errors = {}

    def compare(field, new, old):
        diff = float(np.max(np.abs(np.array(old) - np.array(new))))
        errors[field] = max(errors.get(field, 0.0), diff)
        tol = (
            1e-6
            if field in ("final", "mean_later", "later", "fees")
            else (0 if field in ("trades", "p_itself", "p_two_sided") else 1e-10)
        )
        assert diff <= tol, (field, diff, new, old)

    for k, s in stats.items():
        if k in first:
            name = k.split("|")[0]
            row = test["strategies"][name]
            for fee, c in s["fees"].items():
                compare(
                    "fees",
                    c,
                    ctrl["robustness"]["strategies"][name]["fee_stress_finals_usd"][
                        fee
                    ],
                )
            for f in s.keys() & row.keys():
                compare(f, s[f], row[f])
        if k in core["strategies"]:
            row = core["strategies"][k]
            for f in s.keys() & row.keys():
                compare(f, s[f], row[f])
    effects = {}
    for i, a in enumerate(arch):
        key = repaired.get(a, a + "|selforg")
        twin = a + ("|repaired_static" if a in repaired else "|static")
        row = bootstrap(logs[key] - logs[twin], 1900 + i)
        effects[a] = row
        assert row["ci95_low"] < 0 < row["ci95_high"]
        for k, val in row.items():
            compare(k, val, core["paired_block_bootstrap"]["mechanism_vs_static"][a][k])
    for a, h in holm({a: effects[a]["p_two_sided"] for a in arch[:7]}).items():
        effects[a]["p_holm_7"] = h
        compare(
            "paired_holm",
            h,
            core["paired_block_bootstrap"]["mechanism_vs_static"][a]["p_holm_7"],
        )
    assert stats[EQ]["trades"] == 51 and stats[MIX]["trades"] == 83
    return {
        "strategies": stats,
        "errors": errors,
        "bootstrap": effects,
        "bars": audit,
        "overnight_chain_error": error,
        "validation_ridge": check,
        "maturity": maturity,
    }


def source_checks():
    # AST-scoped tripwires for the counter-read, not proofs of semantics.
    needles = {
        "D1": [
            ("selforg", "MorphActBasisNet", "n_dorm"),
            ("selforg", "MorphActBasisNet", "0.25"),
            ("correction", "SparseInitMorphNet", "-0.25"),
        ],
        "D2": [
            ("test", "main", "X_pool_c[-1600:]"),
            ("correction", "_repaired_pools", "k - POOL_ROWS"),
        ],
        "D3": [
            ("test", "main", "cut_eq, 10"),
            ("test", "main", "horizon=6"),
            ("correction", "_repaired_pools", "k + 20"),
        ],
        "D4": [
            ("selforg", "fit_neat_recurrent", "n_samples - 504"),
            ("correction", "patched", "PATCHES"),
        ],
        "D5": [
            ("selforg", "build_reference_benchmarks", "t // 15 % 2"),
            ("correction", "month_start_mix", "count % 2"),
        ],
        "D6": [
            ("selforg", "fit_kohonen_ksom", "gamma_c"),
            ("selforg", "fit_growing_neural_gas", "win_vec"),
        ],
        "D7": [
            (
                "selforg",
                "predict_torch_architecture",
                "net.forward_full_sequence(x_seq_slice)",
            )
        ],
        "R1": [
            ("test", "main", "st['mean_later'] > btc_hold_final"),
            ("correction", "stage_verdict", "btc_like"),
        ],
        "R2": [
            ("data", "chimp_benchmark", "ch_rate"),
            ("correction", "_partial_switch_chimps", "step * fresh"),
        ],
        "maturity": [
            ("val", "main", "cut_date='2019-12-31'"),
            ("selforg", "run_walkforward_seed", "mat_idx <= cut_idx"),
        ],
        "controls": [
            ("controls", "main", "n_step_cut"),
            ("ablation", "_summarize_variant", "apply_execution_lags"),
        ],
    }
    nodes = {}
    for path in SRC.glob("*19.py"):
        for node in ast.parse(path.read_text()).body:
            if isinstance(node, (ast.ClassDef, ast.FunctionDef)):
                nodes[path.stem[:-2], node.name] = node
    for group, tests in needles.items():
        for mod, fn, s in tests:
            assert s in ast.unparse(nodes[mod, fn]), (group, s)
    m = read("topology")["architectures"]["MORPHACT_BASIS_POLICY"]["annual_refits"]
    assert all(
        v["rewired_edges_total_max"] == 0 and v["edge_density_min"] >= 0.998214
        for v in m.values()
    )
    return {k: [nodes[a, b].lineno for a, b, _ in v] for k, v in needles.items()}


def gates(stats, registered, matched):
    test = read("test")
    post = read("correction")
    m, e, q = test["cross_market_generalization"].values()
    arch = list(read("val")["locked_params"])[:7]
    results = {}
    for fixed in (False, True):

        def name(a, fixed=fixed):
            return a + ("|repaired" if fixed and a == arch[4] else "|selforg")

        shifts = holm({a: stats[name(a)]["p_itself"] for a in arch})
        null = holm(
            {a: (matched[name(a)] if fixed else registered[a])["p"] for a in arch}
        )
        rows = {}
        for a in arch:
            ref = (post["verdict"] if fixed else test["verdicts"])["primary_family"][a]
            assert (
                shifts[a] == ref["p_itself_holm"]
                and null[a]
                == ref["p_chimp_turnover_matched_holm" if fixed else "p_chimp_holm"]
            )
            panels = (
                post["panels"]["architectures"][a]
                if fixed
                else {
                    "majors_6": m["strategies"][a],
                    "coins_483": e["all_483"][a],
                    "equities_54": q["all_54"][a],
                }
            )
            wins = []
            for k in ("majors_6", "coins_483", "equities_54"):
                x = panels[k]
                win = (
                    x["max_dd"] > x["max_dd_constant"]
                    or x["mean_log_growth"] > x["mean_log_growth_constant"]
                )
                assert win == x["passes_panel_check"]
                if win:
                    wins.append(k)
            assert len(wins) == ref["external_panels_passing"]
            value = stats[name(a)]["mean_later"]
            rest = (
                len(wins) >= 2
                and max(shifts[a], null[a]) < 0.05
                and value > stats[MIX if fixed else EQ]["mean_later"]
            )
            strict = bool(rest and value > stats[BTC]["final"])
            like = bool(rest and value > stats[BTC]["mean_later"])
            assert (
                strict == ref["passes_strict" if fixed else "passes_primary_gate"]
                and not strict
                and not like
            )
            rows[a] = {
                "p_shift_holm": shifts[a],
                "p_chimp_holm": null[a],
                "panels": wins,
                "strict": strict,
                "same_delay": like,
            }
        results["corrected" if fixed else "registered"] = rows
    return results


DATES = ("2019-12-31", "2022-12-30")
GROUPS = ("neat", "maps", "fast", "torch")
STAGES = (
    *GROUPS,
    "refit",
    "registered",
    "matched",
    *DATES,
    *("panels" + k for k in DATES),
    "finish",
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--data-root", default=os.getenv("POWSEC_DATA_ROOT"))
    parser.add_argument("--stage", choices=STAGES)
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit("Assertions required")
    header = {"seals": seals(), "regression": smoke(), "source_lines": source_checks()}
    if args.check:
        if OUT.exists():
            saved = json.loads(OUT.read_text())
            if "partial" not in saved:
                assert saved["verdicts"] == gates(
                    saved["performance"]["strategies"],
                    saved["registered"],
                    saved["matched"],
                )
        print(json.dumps(header))
        return
    if not args.data_root:
        parser.error("Provide --data-root or use --check")
    root = Path(args.data_root).resolve()
    verify(root, PINS)
    for stage in [args.stage] if args.stage else STAGES:
        if stage in GROUPS:
            capture(root, stage)
        elif stage == "refit":
            refit(root)
        elif stage in ("registered", "matched"):
            chimps(root, stage == "matched")
        elif stage in DATES:
            prefix(root, stage)
        elif stage.startswith("panels"):
            panels(root, stage[6:])
        else:
            tmp = json.loads(OUT.read_text())["partial"]
            scores = results(root, tmp)
            for date in DATES:
                assert (
                    tmp["panels" + date]["counts"]
                    == read("correction")["panels"]["pool_rows"]
                )
            assert scores == results(root, tmp), "non-deterministic replay"
            assert all(k in tmp for k in STAGES[:-1])
            for k in GROUPS:
                del tmp[k]
            tmp["performance"] = scores
            tmp["verdicts"] = gates(
                scores["strategies"], tmp["registered"], tmp["matched"]
            )
            OUT.write_text(
                json.dumps(header | tmp, indent=2, sort_keys=True, allow_nan=False)
                + "\n"
            )
            print("0/7 registered and corrected", scores["errors"])


if __name__ == "__main__":
    main()
