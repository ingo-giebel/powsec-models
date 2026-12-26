"""One equity test and the six retrospective World peak diagnostics."""

from data15 import (
    HERE,
    MODELS,
    NEW,
    archive,
    equities,
    options,
    predict,
    read,
    save,
    scores,
    share,
    pval,
    expit,
)
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd

WINDOWS = [
    ("1998-07-01", "1998-10-31"),
    ("2000-01-01", "2002-12-31"),
    ("2007-07-01", "2009-06-30"),
    ("2011-04-01", "2011-12-31"),
    ("2020-01-15", "2020-05-31"),
    ("2021-11-01", "2022-12-31"),
]


def paths(w, r, b):
    g = np.log1p(w * r + (1 - w) * b)
    g[..., 1:] -= 0.0005 * np.abs(np.diff(w, axis=-1))
    c = g.cumsum(-1)
    peak = np.maximum.accumulate(np.maximum(c, 0), axis=-1)
    return np.stack((c[..., -1], (c - peak).min(-1)), axis=-1)


def summarize(base, null, common):
    (g, f), (gc, fc), (gh, fh) = base[:3]
    o = dict(
        growth=g,
        fall=np.expm1(f),
        growth_constant=gc,
        fall_constant=np.expm1(fc),
        growth_held=gh,
        fall_held=np.expm1(fh),
        share=base[3, 0],
        changes=base[3, 1],
        p_growth=pval(null[:, 0], g),
        p_fall=pval(null[:, 1], f),
        shifts=len(null),
        common_shifts=common,
        p_common=pval(null[:common, 1], f),
    )
    return o


def protection(task):
    name, Q, R, bill = task
    allbase = []
    shifts = []
    world = None
    lengths = np.isfinite(Q).sum(0)
    off = np.arange(0, lengths.max() - 126, 5)
    common = int((off < lengths.min() - 126).sum())
    for i, n in enumerate(lengths):
        w = Q[-n:, i]
        r = R[-n:, i]
        b = bill[-n:]
        assert np.isfinite(w + r + b).all()
        base = np.vstack(
            [
                paths(np.stack((w, np.full(n, w.mean()), np.ones(n))), r, b),
                [w.mean(), (abs(np.diff(w)) > 1e-9).sum()],
            ]
        )
        null = []
        # Slice doubled exposure to rotate in the series' own active calendar.
        slide = np.lib.stride_tricks.sliding_window_view(np.tile(w, 2), n)
        for chunk in np.array_split(off, 60):
            null.append(paths(slide[n - 63 - chunk % (n - 126)], r, b))
        allbase.append(base)
        shifts.append(np.concatenate(null))
        if i == 49:
            count = int((off < n - 126).sum())
            world = summarize(base, shifts[-1][:count], count)
            for k in ("", "_constant", "_held"):
                world["end" + k] = 1e5 * np.exp(world["growth" + k])
    return name, summarize(np.mean(allbase, 0), np.mean(shifts, 0), common), world


def positions(p, z, usual):
    q = np.full((len(p.cal), 54), np.nan)
    for j in range(1, 55):
        ok = np.isfinite(z[j]) & np.isfinite(usual)
        q[p.week[ok], j - 1] = share(usual[ok] / expit(z[j, ok]))
    return pd.DataFrame(q).ffill().values


def peaks(p, out, usual, Q):
    events = []
    l = p.L[:, 50]
    for start, end in WINDOWS:
        k = np.flatnonzero((p.cal >= start) & (p.cal <= end))
        hi = k[l[k].argmax()]
        lo = hi + 1 + l[hi + 1 : k[-1] + 1].argmin()
        m10 = hi + np.flatnonzero(l[hi : lo + 1] - l[hi] <= np.log(0.9))[0]
        at = lambda t: np.searchsorted(p.week, t, side="right") - 1
        row = dict(
            high=str(p.cal[hi].date()),
            low=str(p.cal[lo].date()),
            decision=str(p.days[at(hi)].date()),
            depth=np.expm1(l[lo] - l[hi]),
            sessions_to_10=m10 - hi,
            usual=usual[at(hi)],
            models={},
        )
        for m in MODELS:
            prob = expit(out[m][50])
            ratio = prob / usual
            row["models"][m] = dict(
                probability=prob[at(hi)],
                at_high=ratio[at(hi)],
                four_weeks_before=ratio[at(hi - 20)],
                at_minus10=ratio[at(m10)],
                share_high=Q[m][hi - 1, 49],
                share_mean=Q[m][hi - 1 : lo - 1, 49].mean(),
            )
        events.append(row)
    return events


def main(a):
    cand = read("val15.json")["candidate"]
    p = equities(a, 2027)
    out = archive(a, p, "test")
    new, usual, audit = predict(a, p, "test", range(1990, 2030, 5), 5, NEW)
    out.update(new)
    mask = (p.days.year >= 1990) & np.isfinite(p.Y) & np.isfinite(p.X).all(2)
    mask[0] = False
    result = dict(
        candidate=cand,
        refits=audit,
        detection=scores(out, mask, p, True),
        world=scores(out, mask & (np.arange(55) == 50)[:, None], p),
    )
    Q = {m: positions(p, out[m], usual) for m in MODELS}
    result["peaks"] = peaks(p, out, usual, Q)
    T = np.arange(p.week[np.flatnonzero(p.days.year >= 1990)[0]] + 1, len(p.cal) - 1)
    R = np.expm1(p.L[T + 1, 1:] - p.L[T, 1:])
    bill = np.expm1(p.bill[T + 1])
    result.update(
        protection={},
        world_protection={},
        days=[str(p.cal[T[0]].date()), str(p.cal[T[-1] + 1].date())],
    )
    with ProcessPoolExecutor(a.jobs) as pool:
        for m, o, w in pool.map(
            protection, [(m, Q[m][T - 1], R, bill) for m in MODELS]
        ):
            result["protection"][m] = o
            result["world_protection"][m] = w
            print(m, "protection complete", flush=True)
    save(HERE / "test15.json", result)


if __name__ == "__main__" and (args := options()):
    main(args)
