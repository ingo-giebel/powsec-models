"""Round 15 data contract: rows are series, columns are decision times."""

import argparse, os, sys, json, hashlib
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from types import SimpleNamespace

for k in ("VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[k] = "1"
import numpy as np
import pandas as pd
from scipy.special import expit
from nets15 import NEW, ensemble

HERE = Path(__file__).resolve().parent
R12 = next(
    (
        d
        for d in (
            HERE.parent / "round-12-strategy",
            HERE.parent.parent / "round12/code",
        )
        if (d / "data12.py").exists()
    ),
    None,
)
if R12:
    sys.path.insert(0, str(R12))
MODELS = ["SWING", "DENSE", "PLASTIC", "EVOLUTION", *NEW]


def options():
    p = argparse.ArgumentParser()
    p.add_argument("--check-start", action="store_true")
    p.add_argument("--data-dir", type=Path, default=os.getenv("POWSEC_DATA"))
    p.add_argument("--work", type=Path, default=HERE.parents[1] / "scratch/r15")
    p.add_argument("--jobs", type=int, default=8)
    a = p.parse_args()
    if a.check_start or not a.data_dir or not a.data_dir.is_dir():
        return None
    assert digest(HERE / "PLAN.txt") == (HERE / "HASHES.txt").read_text().split()[0]
    a.work.mkdir(parents=True, exist_ok=True)
    return a


def digest(f):
    with open(f, "rb") as fp:
        return hashlib.file_digest(fp, "sha256").hexdigest()


def save(path, value):
    path.write_text(
        json.dumps(value, indent=1, allow_nan=False, default=lambda v: v.item()) + "\n"
    )


def read(name):
    return json.loads((HERE / name).read_text())


def equities(a, end):
    import data12 as d

    d.D = a.data_dir / "round12/data"
    ind, mk, rf, reg = d.load()
    stop = f"{end}-01-01"
    ind = ind[ind.index < stop]
    mk = mk[mk.index < stop]
    cal = mk.index
    week = np.arange(504, len(cal), 5)
    days = cal[week]
    series = {"Market": mk, **{c: ind[c] for c in ind}, **reg}
    wide = d.wide(ind, mk)
    X = np.full((55, len(week), 27), np.nan, "f")
    Y = np.full(X.shape[:2], np.nan, "f")
    L = np.full((len(cal), 55), np.nan)
    known = np.full(Y.shape, np.datetime64("2100-01-01"))
    for i, r in enumerate(series.values()):
        r = r[r.index < stop].dropna()
        if r.empty:
            continue
        L[:, i] = r.cumsum().reindex(cal, method="ffill")
        ix = r.index.get_indexer(days)
        ok = ix >= 0
        X[i, ok, :13] = d.own(r)[ix[ok]]
        X[i, ok, 13:] = wide[week[ok]]
        Y[i, ok] = d.outcome(r)[ix[ok]]
        ok &= ix + 63 < len(r)
        known[i, ok] = r.index[ix[ok] + 63].values.astype("datetime64[D]")
    return SimpleNamespace(
        X=X,
        Y=Y,
        days=days,
        known=known,
        ntrain=50,
        L=L,
        cal=cal,
        week=week,
        bill=rf.reindex(cal).fillna(0).values,
        names=list(series),
    )


def fold(p, year, span):
    train = (
        np.isfinite(p.X[: p.ntrain]).all(2)
        & np.isfinite(p.Y[: p.ntrain])
        & (p.known[: p.ntrain] < np.datetime64(f"{year}-01-01"))
    )
    if span == 5:
        grid = p.cal[np.minimum(p.week + 63, len(p.cal) - 1)].year < year
        assert np.array_equal(
            train, np.isfinite(p.X[:50]).all(2) & np.isfinite(p.Y[:50]) & grid
        )
    pred = (p.days.year >= year) & (p.days.year < year + span)
    test = np.isfinite(p.X).all(2) & pred
    return np.flatnonzero(train), np.flatnonzero(test)


def fit_one(task):
    path, kind = task
    z = np.load(path, mmap_mode="r")
    year = int(z["year"])
    X = z["X"]
    train = z["train"]
    test = z["test"]
    y = z["y"]
    A = X.reshape(-1, 27)[train]
    Xs = np.clip((X - A.mean(0)) / (A.std(0) + 1e-6), -5, 5)
    if kind in NEW:
        v, info = ensemble(kind, year, Xs, train, y, test)
    else:
        from crypto15 import baseline

        v, info = baseline(kind, year, Xs, train, y, test, z["years"])
    assert np.isfinite(v).all()
    print(kind, year, len(v), flush=True)
    return year, kind, v, info


def predict(a, p, stage, cuts, span, models):
    out = {m: np.full(p.Y.shape, np.nan) for m in models}
    usual = np.full(len(p.days), np.nan)
    tasks = []
    idx = {}
    audit = {}
    structures = {}
    for year in cuts:
        tr, te = fold(p, year, span)
        idx[year] = te
        y = p.Y.ravel()[tr]
        usual[(p.days.year >= year) & (p.days.year < year + span)] = y.mean()
        audit[year] = dict(
            rows=len(y),
            usual=float(y.mean()),
            last_label=str(p.known.ravel()[tr].max()),
        )
        path = a.work / f"{stage}{year}.npz"
        np.savez(
            path, X=p.X, year=year, y=y, train=tr, test=te, years=p.days.year.values
        )
        tasks.extend((path, m) for m in models)
    with ProcessPoolExecutor(a.jobs) as pool:
        for year, m, v, info in pool.map(fit_one, tasks):
            out[m].ravel()[idx[year]] = v
            structures.setdefault(year, {})[m] = info
    save(a.work / f"{stage}-info.json", structures)
    np.savez(a.work / f"{stage}-pred.npz", days=p.days.values, names=p.names, **out)
    return out, usual, audit


def archive(a, p, stage):
    src = a.data_dir / f"round12/forecasts12-{stage}.pkl"
    z = pd.read_pickle(src)
    assert np.array_equal(z["weeks"], p.week)
    return {
        m: np.mean([z["F"][m, i] for i in range(1 if m == "SWING" else 3)], axis=0)
        for m in MODELS[:4]
    }


def auc(x, y):
    _, j = np.unique(x, return_inverse=True)
    pos = np.bincount(j, y)
    neg = np.bincount(j, 1 - y)
    return (pos @ (neg.cumsum() - 0.5 * neg)) / (pos.sum() * neg.sum())


def scores(out, mask, p, boot=False):
    y = p.Y[mask].astype(float)
    years = p.days.year.values[np.nonzero(mask)[1]]
    rows = {}
    assert 0 < y.mean() < 1
    yr, g = np.unique(years, return_inverse=True)
    rng = np.random.default_rng(12)
    if boot:
        counts = np.array(
            [
                np.bincount(rng.integers(len(yr), size=len(yr)), minlength=len(yr))
                for _ in range(2000)
            ],
            float,
        )
    for m in MODELS:
        x = out[m][mask].astype(float)
        assert np.isfinite(x).all(), m
        b = (np.logaddexp(0, x) - y * x).mean() / np.log(2)
        if m == "SWING":
            base = b
        row = rows[m] = dict(auc=auc(x, y), bits=b, gain_bits=base - b)
        if boot:
            q = pd.qcut(x, 4000, labels=False, duplicates="drop")
            P = np.zeros((len(yr), 4000))
            N = P.copy()
            np.add.at(P, (g, q), y)
            np.add.at(N, (g, q), 1 - y)
            pos = counts @ P
            neg = counts @ N
            rep = (pos * (neg.cumsum(1) - 0.5 * neg)).sum(1) / (pos.sum(1) * neg.sum(1))
            assert np.isfinite(rep).all()
            row["ci"] = np.quantile(rep, [0.025, 0.975]).tolist()
            if m == "SWING":
                swing = rep
            else:
                row.update(
                    p_gain=(1 + (rep <= swing).sum()) / 2001,
                    gain_ci=np.quantile(rep - swing, [0.025, 0.975]).tolist(),
                )
    return dict(cases=len(y), rate=y.mean(), models=rows)


def share(ratio):
    cur = None
    result = []
    for x in np.minimum(1, ratio):
        if cur is None or abs(x - cur) >= 0.2 - 1e-9:
            cur = x
        result.append(cur)
    return np.array(result)


def pval(null, x):
    return (1 + (null >= x - 1e-12).sum()) / (len(null) + 1)
