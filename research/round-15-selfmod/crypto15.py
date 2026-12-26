"""Annual frozen models on six coins, daily transfer and BTC cash overlay."""

from data15 import (
    HERE,
    MODELS,
    options,
    predict,
    read,
    save,
    scores,
    share,
    pval,
    expit,
)
import json
from types import SimpleNamespace
import numpy as np
import pandas as pd

MAJORS = "BTC ETH LTC XRP BCH XLM".split()
# Round 11 stable, fiat, wrapper and legacy exclusions. Never condition on trading status.
STABLE = set(
    "USDC TUSD PAX BUSD USDP FDUSD DAI SUSD USDS USDSB UST USTC USD1 USDE XUSD BFUSD RLUSD AEUR EURI EUR GBP AUD TRY BRL RUB UAH NGN ZAR JPY BIDR IDRT BVND BKRW VAI EURS USDSOLD PYUSD U USDD GUSD LUSD FRAX KGST RWUSD USDEB".split()
)
OTHER = set("WNXM PAXG XAUT WBTC WBETH BNSOL BTCB BETH WSTETH CBBTC WAXL_".split())


def coins(a, end):
    import data12 as d

    raw = json.loads((a.data_dir / "round11/data/coins.json").read_text())
    base = {k[:-4] for k in raw}
    prices = {}
    delisted = []
    for name in MAJORS + sorted(base - set(MAJORS)):
        if name in STABLE | OTHER | {"BCC", "BCHABC", "BCHSV"} or any(
            name.endswith(t) and (name[: -len(t)] in base or name == t)
            for t in ("UP", "DOWN", "BULL", "BEAR")
        ):
            continue
        q = raw[name + "USDT"]
        r = pd.Series(q["close"], pd.to_datetime(q["days"]), dtype=float)
        r = r[(r > 0) & (r.index.year < end)]
        r = np.log(r[~r.index.duplicated(keep="last")].sort_index())
        gap = r.index.to_series().diff().dt.days
        for i, (_, s) in enumerate(
            r.groupby(((gap >= 3) & (r.diff().abs() > np.log(3))).cumsum())
        ):
            if s.empty:
                continue
            prices[name + (f"#{i + 1}" if i else "")] = s
            delisted.append(q["status"] == "BREAK")
    assert list(prices)[:6] == MAJORS
    days = pd.date_range(prices["BTC"].index.min(), prices["BTC"].index.max())
    lp = prices["BTC"].reindex(days)
    assert lp.notna().all()
    common = d.own(lp.diff())
    disp = (
        pd.DataFrame({k: prices[k].diff() for k in MAJORS})
        .std(axis=1)
        .rolling(21)
        .mean()
    )
    common = np.insert(common, 10, np.log(disp.reindex(days).values + 1e-9), axis=1)
    X = np.full((len(prices), len(days), 27), np.nan, "f")
    Y = np.full(X.shape[:2], np.nan, "f")
    known = np.broadcast_to(
        (days + pd.Timedelta(days=30)).values.astype("datetime64[D]"), Y.shape
    )
    for j, s in enumerate(prices.values()):
        s = s[s.index >= days[0]]
        if len(s) < 2:
            continue
        ix = days.get_indexer(s.index)
        assert ix.min() >= 0
        X[j, ix, :13] = d.own(s.diff())
        X[j, ix, 13:] = common[ix]
        swing = (s.diff().pow(2).ewm(halflife=30, min_periods=60).mean() * 21) ** 0.5
        # Right-to-left rolling window open at t, closed at t+30.
        low = s.iloc[::-1].rolling("30D", closed="left").min().iloc[::-1]
        valid = (
            swing.notna() & low.notna() & (s.index + pd.Timedelta(days=30) <= days[-1])
        )
        Y[j, ix[valid]] = (low - s <= -1.5 * swing)[valid].astype(float)
    return SimpleNamespace(
        days=days,
        lp=lp.values,
        X=X,
        Y=Y,
        known=known,
        ntrain=6,
        names=list(prices),
        delisted=np.array(delisted),
    )


def baseline(kind, year, X, train, y, test, years):
    import nets12 as n

    seed = 15000 + year
    t = X.shape[1]
    flat = X.reshape(-1, 27)
    A = flat[train]
    w = train % t
    before = int((years < year).sum())
    Y = np.full((6, t), np.nan, "f")
    Y.ravel()[train] = y
    if kind == "SWING":
        sw = [0, 7, 8]
        coef = n.logistic(A[:, sw], y)
        return flat[test][:, sw] @ coef[:-1] + coef[-1], coef.tolist()
    if kind == "DENSE":
        stop = int(0.85 * before)
        n.SPLIT["parts"] = [
            (np.flatnonzero(w + 30 < stop), np.flatnonzero(w >= stop))
        ] * n.M
        f = n.predict(n.dense(A, y, years[w] // 10, seed))
        info = n.dense.info
    elif kind == "PLASTIC":
        # Capture the actual final Round 12 weights rather than updating on test days.
        from unittest.mock import patch

        params = n.params((27, 48, 24, 1), n.torch.Generator().manual_seed(seed))
        with patch.object(n, "params", return_value=params):
            n.plastic(X[:6, :before], Y[:, :before], 30, before, seed, np.ones(6, bool))
        f = n.predict(n.freeze(params))
        info = n.plastic.info
    else:
        assert kind == "EVOLUTION"
        cohort = np.tile(np.arange(6), 2)
        P = n.evolution(
            X[cohort, :before], Y[cohort, :before], years[:before] // 10, seed
        )
        # One-way recurrent evaluation. No fitness calculations on transfer coins.
        f = n.evolution_predict(P)
        last = int((years <= year).sum())
        v = f(X[:, :last])
        return v[test // t, test % t], n.evolution.info
    return np.concatenate(
        [f(flat[idx]) for idx in np.array_split(test, 1 + len(test) // 4096)]
    ), info


def replay(w, r):
    change = np.abs(np.diff(w, axis=-1, prepend=0.0))
    g = np.log1p(w * r) - 0.001 * change
    levels = np.cumsum(g, axis=-1)
    peak = np.maximum.accumulate(np.maximum(levels, 0), axis=-1)
    return levels[..., -1], (levels - peak).min(-1)


def overlay(p, z, usual):
    start = int(p.days.get_loc("2020-01-02"))
    r = np.expm1(np.diff(p.lp[start:]))
    n = len(r)
    q = share(usual[start - 1 : -2] / expit(z[start - 1 : -2]))
    assert len(q) == n and np.isfinite(q).all()
    w = np.stack([np.pad(q, (lag, 0))[:n] for lag in range(6)])
    g, f = replay(w, r)
    cg, cf = replay(np.broadcast_to(w.mean(1, keepdims=True), w.shape), r)
    hg, hf = replay(np.ones(n), r)
    s = np.arange(30, n - 29)
    null = []
    for sl in np.array_split(s, 50):
        a, b = replay(w[:, (np.arange(n)[None] - sl[:, None]) % n], r)
        null.append(np.c_[a.mean(0), b.mean(0)])
    null = np.concatenate(null)
    delta = np.diff(w, axis=1, prepend=0.0)
    lags = [
        dict(
            lag=i,
            growth=g[i],
            end=1e5 * np.exp(g[i]),
            fall=np.expm1(f[i]),
            buy=(delta[i] > 0).sum(),
            sell=(delta[i] < 0).sum(),
            hold=(delta[i] == 0).sum(),
            share=w[i].mean(),
            constant_end=1e5 * np.exp(cg[i]),
        )
        for i in range(6)
    ]
    return dict(
        lags=lags,
        growth=g.mean(),
        growth_constant=cg.mean(),
        end=1e5 * np.exp(g).mean(),
        fall=np.expm1(f.mean()),
        end_constant=1e5 * np.exp(cg).mean(),
        fall_constant=np.expm1(cf.mean()),
        end_held=1e5 * np.exp(hg),
        fall_held=np.expm1(hf),
        shifts=len(s),
        p_fall=pval(null[:, 1], f.mean()),
        p_growth=pval(null[:, 0], g.mean()),
    )


def main(a):
    cand = read("val15.json")["candidate"]
    p = coins(a, 2027)
    out, usual, audit = predict(a, p, "crypto", range(2020, 2027), 1, MODELS)
    result = dict(candidate=cand, refits=audit, overlay={}, coins={})
    ix = np.arange(len(p.names))
    valid = (p.days.year >= 2020) & np.isfinite(p.Y) & np.isfinite(p.X).all(2)
    for key, sel in [
        ("six", ix < 6),
        ("transfer", ix >= 6),
        ("delisted", (ix >= 6) & p.delisted),
    ] + [(k, ix == j) for j, k in enumerate(MAJORS)]:
        mask = valid & sel[:, None]
        data = scores(out, mask, p, key in ("six", "transfer"))
        data["series"] = mask.any(1).sum()
        if key in MAJORS:
            result["coins"][key] = data
        else:
            result[key] = data
    for k in MODELS:
        result["overlay"][k] = overlay(p, out[k][0], usual)
    save(HERE / "crypto15.json", result)


if __name__ == "__main__" and (args := options()):
    main(args)
