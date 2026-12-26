"""Whole-source prefix replay, randomized scoring and family decision."""

from data15 import (
    MODELS,
    NEW,
    HERE,
    archive,
    auc,
    equities,
    options,
    predict,
    read,
    save,
)
from crypto15 import coins
import numpy as np


def holm(raw):
    p = np.asarray(raw)
    order = p.argsort()
    adjusted = np.empty_like(p)
    adjusted[order] = np.minimum(
        1, np.maximum.accumulate(p[order] * np.arange(len(p), 0, -1))
    )
    return adjusted


def family():
    e = read("test15.json")
    c = read("crypto15.json")
    k = read("val15.json")["candidate"]
    assert k == e["candidate"] == c["candidate"]
    tests = {}
    for market, det, alloc in [
        ("equity", e["detection"], e["protection"][k]),
        ("crypto", c["six"], c["overlay"][k]),
    ]:
        rows = det["models"]
        gain = rows[k]["auc"] - rows["SWING"]["auc"]
        growth = alloc["growth"] - alloc["growth_constant"]
        tests[market + "_detection"] = dict(
            raw=rows[k]["p_gain"], auc_gain=gain, gate=gain > 0
        )
        tests[market + "_protection"] = dict(
            raw=alloc["p_fall"], growth_difference=growth, gate=growth >= 0
        )
    for v, p in zip(tests.values(), holm([v["raw"] for v in tests.values()])):
        v.update(holm=p, passed=bool(v["gate"] and p < 0.05))
    return tests


def prefix(a, stage):
    equity = stage == "test"
    p = equities(a, 2022) if equity else coins(a, 2022)
    start, step = (1990, 5) if equity else (2020, 1)
    out, _, audit = predict(a, p, "cut-" + stage, range(start, 2022, step), step, NEW)
    z = np.load(a.work / f"{stage}-pred.npz")
    assert np.array_equal(p.days.values, z["days"][: len(p.days)])
    lookup = {s: i for i, s in enumerate(z["names"])}
    ii = [lookup[s] for s in p.names]
    results = {}
    for k, x in out.items():
        y = z[k][:, : len(p.days)]
        assert np.isfinite(y).sum() == np.isfinite(x).sum()
        y = y[ii]
        assert np.array_equal(np.isnan(x), np.isnan(y))
        delta = np.abs(y - x)
        results[k] = dict(
            cases=np.isfinite(x).sum(),
            max_abs=np.nanmax(delta),
            outside_tolerance=(delta > 1e-13).sum(),
        )
    return dict(models=results, refits=audit)


def shuffle(a, stage):
    eq = stage == "test"
    p = equities(a, 2027) if eq else coins(a, 2027)
    z = np.load(a.work / f"{stage}-pred.npz")
    out = archive(a, p, "test") if eq else {}
    out.update({k: z[k] for k in (NEW if eq else MODELS)})
    ix = np.arange(len(p.names))
    valid = (
        np.isfinite(p.X).all(2)
        & np.isfinite(p.Y)
        & (p.days.year >= (1990 if eq else 2020))
    )
    results = {}
    for key, sel in (
        [("equity", ix > 0)] if eq else [("six", ix < 6), ("transfer", ix >= 6)]
    ):
        mask = valid & sel[:, None]
        y = np.random.default_rng(15).permutation(p.Y[mask])
        results[key] = dict(cases=len(y), auc={k: auc(out[k][mask], y) for k in MODELS})
    return results


def main(a):
    res = dict(
        candidate=read("val15.json")["candidate"],
        primary=family(),
        prefix={},
        shuffled={},
    )
    for stage in ("test", "crypto"):
        res["prefix"][stage] = prefix(a, stage)
        res["shuffled"].update(shuffle(a, stage))
    res["prefix_passed"] = all(
        not r["outside_tolerance"]
        for d in res["prefix"].values()
        for r in d["models"].values()
    )
    save(HERE / "controls15.json", res)
    assert res["prefix_passed"]


if __name__ == "__main__" and (args := options()):
    main(args)
