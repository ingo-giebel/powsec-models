"""Look-ahead test: nonsense after a cut day must not change any forecast up to it."""

import sys
import warnings
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import common as c
import forecast as fc
import part1
import part2
from fetch import COINS

COLUMNS = ["no change", "known part", "pace", "model", "low", "high"]


def spoil(m, fees, count, keep):
    """Random candles, fees and counts on the days outside keep."""
    rng = np.random.default_rng(99)
    n = len(m.days)
    candles = {}
    for i, d in enumerate(m.days):
        low, close = np.exp(m.low[i]), np.exp(m.close[i])
        candles[d] = (close, close, low, close)
    # Build both markets the same way, so that only the spoiled days differ.
    clean = fc.Market(candles)
    wild = dict(candles)
    for i in np.flatnonzero(~keep):
        a, b, x, y = np.sort(np.exp(rng.normal(3, 2, 4)))
        wild[m.days[i]] = (b, y, a, x)
    noise = np.where(keep, 1, np.exp(rng.normal(0, 3, n)))
    return clean, fc.Market(wild), fees * noise, count * np.where(keep, 1, noise + 1)


def flat(forecasts):
    return {(t, k): v for t, f in forecasts.items() for k, v in f.items()}


def everything(m, fees, count, btc):
    f = flat(part2.price_forecasts(m) | part2.slow_forecasts(m, fees, count))
    if btc:
        for h in (1, 7, 30, 60):
            s = part1.swing(m.var, m.ret, h)
            f |= flat({f"swing form {h}": s})
            f |= flat(
                {f"range form {h}": part1.interval(m.close, s["model"], h, 250)[0]}
            )
            f |= flat({f"fall form {h}": part1.fall(m, h, 0.1)[0]})
            f |= flat({f"fee form {h}": part1.fees_form(fees, h)})
    return f


def check(coin):
    warnings.filterwarnings("ignore")
    btc = coin == "BTC"
    if btc:
        m, fees, count = c.btc_bitstamp()
    else:
        m, _ = part2.market_of(coin, *COINS[coin])
        fees, count = part2.fees_of(coin, m.days)
    n = len(m.days)
    out = {}
    for share in (0.5, 0.85):
        cut = int(share * n)
        day = np.arange(n)
        clean, wild, f2, c2 = spoil(m, fees, count, day <= cut)
        a = everything(clean, fees, count, btc)
        b = everything(wild, f2, c2, btc)
        same = all(np.array_equal(a[k][: cut + 1], b[k][: cut + 1], True) for k in a)
        after = sum(
            not np.array_equal(a[k][cut + 1 :], b[k][cut + 1 :], True) for k in a
        )
        # Control: nonsense on days 200 to 299 must change later forecasts.
        _, wild, f2, c2 = spoil(m, fees, count, (day < 200) | (day >= 300))
        b = everything(wild, f2, c2, btc)
        # (rules with a short memory rightly forget them, so only models are counted)
        models = [k for k in a if k[1] == "model"]
        control = sum(not np.array_equal(a[k][600:], b[k][600:], True) for k in models)
        out[m.days[cut]] = {
            "series": len(a),
            "identical_up_to_cut": same,
            "changed_after_cut": after,
            "models": len(models),
            "models_changed_in_control": control,
        }
    return coin, out


def chain(name, epochs, closes, first, cut):
    """Heights, starts and changes after the cut are replaced."""
    rng = np.random.default_rng(3)
    day = closes[cut][0]
    now = closes[cut][2]
    a = fc.difficulty(epochs, closes, first)
    wild_closes = [
        r if i <= cut else (r[0], r[1] + int(rng.integers(1, 5000)), r[2])
        for i, r in enumerate(closes)
    ]
    wild = {}
    for k, (height, start, change) in epochs.items():
        end = epochs[k + 1][1] if k + 1 in epochs else np.inf
        if start > now:
            start += int(rng.integers(1, 10**6))
        if change is not None and end > now:
            change = float(rng.uniform(-0.5, 0.5))
        wild[k] = (height, start, change)
    b = fc.difficulty(wild, wild_closes, first)
    a, b = a[a["day"] <= day], b[b["day"] <= day]
    same = np.array_equal(a[COLUMNS].to_numpy(), b[COLUMNS].to_numpy())
    return name, {day: {"rows": len(a), "identical_up_to_cut": same}}


def main(name):
    names = ["BTC", *(COINS if (c.ROOT / "data/ETH-fees.json").exists() else [])]
    with ProcessPoolExecutor(7) as pool:
        out = dict(pool.map(check, names))
    e, s = c.btc_blocks()
    for cut in (2500, 4300):
        k, v = chain("BTC difficulty", e, s, 207, cut)
        out.setdefault(k, {}).update(v)
    if len(names) > 1:
        e, s = c.chain(
            part2.load("LTC", "blocks"),
            part2.load("LTC", "anchor")["height"],
            part2.load("LTC", "adjustments"),
            part2.LTC_SCALE,
        )
        first = min(k for k in e if e[k][1] / 4 >= fc.seconds("2016-07-01"))
        for cut in (2500, 4300):
            k, v = chain("LTC difficulty", e, s, first, cut)
            out.setdefault(k, {}).update(v)
    c.dump(name, out)
    for k, v in out.items():
        print(k, v)


if __name__ == "__main__":
    main(sys.argv[1])
