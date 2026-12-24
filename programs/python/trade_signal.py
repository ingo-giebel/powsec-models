"""Turn a forecast into an instruction: buy, sell or hold Bitcoin, world shares or bills.

`today` prints what the joint model of the paper would do now, `history` what it
would have done since 2020 and what its calls were worth. The model holds Bitcoin only
if neither of its two parts warns. The leading model joins a rhythm learned from past
prices with a small neural network, whose trained weights are read from
`research/round-9-strategy`. The stress alarm looks at banks, bonds and expected
volatility. Both commands load public daily data (Bitstamp, Yahoo Finance, Office of
Financial Research) and need no account. The past lead of this strategy rests on few
price falls and was found in hindsight; see the paper.
"""

import argparse
import json
import urllib.parse
import urllib.request
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import ndtr

import forecast

ASSETS = ("bitcoin", "shares", "bills")
NAMES = {
    "bitcoin": "Bitcoin",
    "shares": "world shares (MSCI World fund)",
    "bills": "US Treasury bills (1 to 3 months)",
}
COST = np.array([0.0020, 0.0005, 0.0002])  # per purchase or sale
GENESIS = pd.Timestamp("2009-01-03")
HALVINGS = pd.to_datetime(["2012-11-28", "2016-07-09", "2020-05-11", "2024-04-20"])
HORIZON = 30  # calendar days
THRESHOLD = 0.5  # relative lead that a change needs
PERIODS = np.arange(1.5, 8.01, 0.25)  # years
FIRST_FIT, REFIT, MIN_DAYS = "2015-07-01", 21, 500
WARNING = (
    "This is a research result, not advice: the model was built in hindsight and "
    "has not yet proven itself on new prices."
)
WEIGHTS = (
    Path(__file__).resolve().parents[2]
    / "research/round-9-strategy/bubble-network.json"
)
KERNEL = 0.3  # width that smooths past errors into chances
YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/"
STRESS_INDEX = "https://www.financialresearch.gov/financial-stress-index/data/fsi.csv"
STRESS_RUNS = 9  # the alarm is the mean of nine runs whose refits start 9 days apart
MODELS = ("joint", "leading", "stress", "rhythm")
TITLES = {
    "joint": "Joint model",
    "leading": "Leading model",
    "stress": "Stress alarm",
    "rhythm": "Learned rhythm",
}


# --- data -------------------------------------------------------------------


def yahoo(symbol, last):
    """Daily closes with dividends, by New York day."""
    end = int(datetime.fromisoformat(f"{last}T00:00:00+00:00").timestamp()) + 2 * 86400
    reply = forecast.fetch(
        YAHOO + urllib.parse.quote(symbol),
        period1=1230768000,
        period2=end,
        interval="1d",
        events="div,split",
    )["chart"]["result"][0]
    days = pd.to_datetime(reply["timestamp"], unit="s", utc=True)
    days = days.tz_convert("America/New_York").normalize().tz_localize(None)
    quotes = reply["indicators"]
    if "adjclose" in quotes:
        values = quotes["adjclose"][0]["adjclose"]
    else:  # an index pays no dividends
        values = quotes["quote"][0]["close"]
    out = pd.Series(values, days, dtype=float).dropna()
    return out[~out.index.duplicated(keep="last")][: pd.Timestamp(last)]


def load(last):
    """Prices of the three assets on every US trading day up to `last`."""
    coin = forecast.bitstamp(forecast.BITSTAMP_START, last)
    coin = pd.Series({pd.Timestamp(d): v[3] for d, v in coin.items()}).sort_index()
    fund, index = yahoo("URTH", last), yahoo("^990100-USD-STRD", last)
    days = yahoo("SPY", last)[coin.index[0] :].index
    shares = fund.reindex(days)
    early = days < fund.index[0]  # the fund did not exist yet: price index
    shares[early] = (index.reindex(days, method="ffill") / index[fund.index[0]])[
        early
    ] * fund.iloc[0]
    return pd.DataFrame(
        {
            "bitcoin": coin.reindex(days),
            "shares": shares.ffill(),
            "bills": yahoo("BIL", last).reindex(days).ffill(),
        }
    ).dropna()


def load_stress(last, days):
    """The six inputs of the stress alarm, each only from the day it was public."""
    request = urllib.request.Request(
        STRESS_INDEX, headers={"User-Agent": "powsec-models"}
    )
    with urllib.request.urlopen(request, timeout=60) as reply:
        index = pd.read_csv(reply, index_col=0, parse_dates=True)["OFR FSI"]
    index = index[: pd.Timestamp(last)]
    index.index += pd.Timedelta(days=4)  # published some days later

    def at(series, back=0):
        moved = series.reindex(days - pd.Timedelta(days=back), method="ffill")
        return pd.Series(moved.to_numpy(), days)

    def ratio(risky, safe):
        price = np.log(at(yahoo(risky, last)) / at(yahoo(safe, last)))
        return price - price.shift(63)

    index = at(index)
    bonds = np.log(at(yahoo("^MOVE", last), 1))
    return pd.DataFrame(
        {
            "stress index": index,
            "its change over 21 days": index - index.shift(21),
            "risky against safe bonds": ratio("HYG", "IEF"),
            "volatility, 1 against 3 months": np.log(
                at(yahoo("^VIX", last)) / at(yahoo("^VIX3M", last))
            ),
            "volatility of bonds": bonds - bonds.rolling(252).mean(),
            "cyclical against defensive shares": ratio("XLY", "XLP"),
        }
    )


# --- model ------------------------------------------------------------------


def outcomes(prices, days=HORIZON):
    """Row of the last close within `days` calendar days, and whether they are over."""
    later = prices.index + pd.Timedelta(days=days)
    row = prices.index.searchsorted(later, side="right") - 1
    return row, np.asarray(later <= prices.index[-1])


def wave(prices, years):
    turn = 2 * np.pi * (prices.index - prices.index[0]).days.to_numpy() / 365.25 / years
    return np.c_[np.sin(turn), np.cos(turn)]


def ridge(x, y, penalty):
    return np.linalg.solve(x.T @ x + penalty * len(x) * np.eye(x.shape[1]), x.T @ y)


def usual_growth(prices):
    """Growth over 30 days on the long-term trend: log price against log age."""
    age = (prices.index - GENESIS).days.to_numpy(float)
    x, y, n = np.log(age), np.log(prices.bitcoin.to_numpy()), np.arange(len(age)) + 1
    mx, my = np.cumsum(x) / n, np.cumsum(y) / n
    spread = np.maximum(np.cumsum(x * x) / n - mx * mx, 1e-12)
    slope = (np.cumsum(x * y) / n - mx * my) / spread
    return slope * np.log((age + HORIZON) / age)


def shape(log):
    """The 14 inputs of the network: the shape of the price in units of its swing."""
    step = log.diff()

    def swing(days, least=None):
        return step.rolling(days, min_periods=least or days // 2).std() + 1e-9

    year = swing(252, 126)

    def change(days):
        return (log - log.shift(days)) / (year * days**0.5)

    top = log.rolling(252, min_periods=126).max()
    long = log.rolling(504, min_periods=252)
    since = log.rolling(252, min_periods=126).apply(
        lambda a: len(a) - 1 - a.argmax(), raw=True
    )
    columns = [change(k) for k in (5, 21, 63, 126, 252)] + [
        (log - log.shift(504)).fillna(log - log.shift(252)) / (year * 504**0.5),
        (log - top) / (year * 252**0.5),
        (log - long.max()) / (year * 504**0.5),
        (log - long.min()) / (year * 504**0.5),
        np.log(swing(21) / year),
        np.log(swing(63) / swing(504, 252)),
        since / 252,
        (log - log.rolling(200, min_periods=100).mean()) / (year * 200**0.5),
        change(63) - change(252),
    ]
    return np.clip(np.column_stack(columns), -5, 5)


def network(inputs, trained):
    """Chances of seven outcomes: average of five networks, 14-24-12-7, tanh."""
    x = (np.nan_to_num(inputs) - trained["mean"]) / trained["sd"]
    x = np.broadcast_to(x, (5, *x.shape))
    for layer in trained["layers"]:
        if x.shape[-1] != len(inputs[0]):
            x = np.tanh(x)
        weights, bias = np.array(layer["weights"]), np.array(layer["bias"])
        x = x @ weights + bias[:, None]
    x = np.exp(x - x.max(-1, keepdims=True))
    return (x / x.sum(-1, keepdims=True)).mean(0)


def chances(center, errors, edges):
    """Chances of the outcomes around a forecast, from past errors of the wave."""
    errors = errors - errors.mean()
    below = [ndtr((edge - center - errors) / KERNEL).mean() for edge in edges]
    return np.diff([0, *below, 1])


def surprises(prices):
    """Usual growth and swing of Bitcoin, its past surprises, and when they are known."""
    n, log = len(prices), np.log(prices[["bitcoin", "shares"]])
    row, over = outcomes(prices)
    future = np.where(over[:, None], log.to_numpy()[row] - log.to_numpy(), np.nan)
    known = np.where(over, row, n)
    growth = usual_growth(prices)
    squares = log.bitcoin.diff().pow(2).ewm(halflife=30, min_periods=60).mean()
    swing = np.sqrt(squares.to_numpy() * 21)
    with np.errstate(invalid="ignore"):
        surprise = np.clip((future[:, 0] - growth) / swing, -3, 3)
    return log, future, known, growth, swing, surprise


def stress_forecasts(prices, stress):
    """Expected return of Bitcoin from the six stress inputs alone: a ridge regression.

    Every run refits it each 21 trading days on the outcomes known by then.
    """
    n = len(prices)
    _, _, known, growth, swing, surprise = surprises(prices)
    usable, x = np.isfinite(surprise), stress.to_numpy(float)
    center = np.zeros((STRESS_RUNS, n))
    for run in range(STRESS_RUNS):
        first = pd.Timestamp(FIRST_FIT) + pd.Timedelta(days=9 * run)
        for start in range(prices.index.searchsorted(first), n, REFIT):
            rows = np.flatnonzero((known <= start) & usable)
            use = np.isfinite(x[rows]).sum(0) >= MIN_DAYS
            if not use.any():
                continue
            past, now = x[rows][:, use], x[start : start + REFIT][:, use]
            mean, sd = np.nanmean(past, 0), np.nanstd(past, 0) + 1e-9
            past, now = (
                np.nan_to_num(np.clip((part - mean) / sd, -4, 4))
                for part in (past, now)
            )
            weights_now = ridge(past, surprise[rows], 0.3)
            center[run, start : start + REFIT] = now @ weights_now
    return np.expm1(growth + swing * center.mean(0))


def forecasts(prices, trained=None):
    """Expected return of Bitcoin and of shares over the next 30 days, for every day.

    Bitcoin: usual growth plus usual swing times the expected surprise. A wave gives
    the surprise; its length is chosen each January, its height and position every 21
    days, always from outcomes known by then. With `trained` weights, the wave and the
    network each give chances of seven outcomes, and their average counts. Shares:
    average of all past 30-day returns.
    """
    n = len(prices)
    log, future, known, growth, swing, surprise = surprises(prices)
    usable = np.isfinite(surprise)
    bitcoin, shares, period = np.full(n, np.nan), np.full(n, np.nan), {}
    center = np.zeros(n)
    inputs = shape(log.bitcoin) if trained else None

    def explained(rows, years):
        x, y = wave(prices, years)[rows], surprise[rows]
        return 1 - ((y - x @ ridge(x, y, 0.15)) ** 2).sum() / (y**2).sum()

    for start in range(prices.index.searchsorted(pd.Timestamp(FIRST_FIT)), n, REFIT):
        rows = np.flatnonzero((known <= start) & usable)
        if len(rows) < MIN_DAYS:
            continue
        for t in range(start, min(start + REFIT, n)):
            year = prices.index[t].year
            if year not in period:
                january = prices.index.searchsorted(pd.Timestamp(year, 1, 1))
                past = np.flatnonzero((known <= january) & usable)
                period[year] = max(PERIODS, key=lambda p, r=past: explained(r, p))
            x = wave(prices, period[year])
            mean, sd = x[rows].mean(0), x[rows].std(0) + 1e-9
            height = ridge((x[rows] - mean) / sd, surprise[rows], 0.3)
            center[t] = (x[t] - mean) / sd @ height
            bitcoin[t] = growth[t] + swing[t] * center[t]
            shares[t] = future[known <= t, 1].mean()
        if trained is None:
            continue
        for t in range(start, min(start + REFIT, n)):
            year = str(min(prices.index[t].year, max(map(int, trained["years"]))))
            if year in trained["years"]:
                wave_part = chances(
                    center[t], surprise[rows] - center[rows], trained["edges"]
                )
                part = network(inputs[t : t + 1], trained["years"][year])[0]
                surprise_now = (wave_part + part) / 2 @ trained["class_values"]
                bitcoin[t] = growth[t] + swing[t] * surprise_now
    return np.expm1(np.c_[bitcoin, shares]), period


# --- rule -------------------------------------------------------------------


def call(bitcoin, shares, last, threshold=THRESHOLD):
    """Asset for one pair of returns; `last` stays if neither leads clearly."""
    if bitcoin < 0 and shares < 0:
        return 2
    lead, need = bitcoin - shares, threshold * abs(shares)
    if lead > 0 and lead >= need:
        return 0
    if lead < 0 and -lead >= need:
        return 1
    return last


def calls(expected, first, threshold=THRESHOLD):
    """Call of every day from row `first` on. Bills never count as the last asset."""
    risky, out = 1, []
    for bitcoin, shares in expected[first:]:
        now = call(bitcoin, shares, risky, threshold)
        risky = risky if now == 2 else now
        out.append(now)
    return np.array(out)


def either(leading, stress):
    """Bitcoin only if both calls say so; otherwise the asset of the part that warns."""
    return np.where(leading != 0, leading, stress)


def decide(prices, stress, first, threshold=THRESHOLD, model="joint"):
    """Calls from row `first` on, the forecasts of the parts, and the wave length."""
    expected, period = forecasts(prices, None if model == "rhythm" else weights())
    parts = {"rhythm" if model == "rhythm" else "leading": expected}
    if model in ("joint", "stress"):
        parts["stress"] = np.c_[stress_forecasts(prices, stress), expected[:, 1]]
    made = {k: calls(v, first, threshold) for k, v in parts.items()}
    if model == "joint":
        made["joint"] = either(made["leading"], made["stress"])
    return made, parts, period


def clock(day):
    """Crude rule for comparison: no Bitcoin from 18 to 30 months after a halving."""
    for halving in HALVINGS:
        start = halving + pd.DateOffset(months=18)
        if start <= day < start + pd.DateOffset(months=12):
            return 1
    return 0


def wealth(prices, held, money=100_000.0):
    """Money at every close; held[i] is owned from close i to close i + 1."""
    growth = prices.to_numpy()[1:] / prices.to_numpy()[:-1]
    out, old = [money], None
    for i, asset in enumerate(held):
        if asset != old:
            money *= (1 - COST[asset]) * (1 if old is None else 1 - COST[old])
        money *= growth[i, asset]
        out.append(money)
        old = asset
    return np.array(out)


def worth(prices, held):
    """Doublings of the money, and those of the same calls moved in time."""
    own = np.log2(wealth(prices, held, 1.0)[-1])
    moved = [
        np.log2(wealth(prices, np.roll(held, k), 1.0)[-1])
        for k in range(21, len(held) - 20)
    ]
    p = (1 + np.sum(np.array(moved) >= own - 1e-12)) / (1 + len(moved))
    return own, float(np.mean(moved)), float(p)


def against_chance(prices, made, first):
    """Share of right calls and the same calls moved in time (at least 21 days)."""
    row, over = outcomes(prices)
    values = prices.to_numpy()
    rows = np.arange(first, first + len(made))
    rows = rows[over[rows]]
    true = values[row[rows]] / values[rows] - 1
    right = np.array([call(b, s, -1) for b, s, _ in true])
    made = made[: len(rows)]
    moved = [np.mean(np.roll(made, k) == right) for k in range(21, len(made) - 20)]
    hit = np.mean(made == right)
    p = (1 + np.sum(np.array(moved) >= hit - 1e-12)) / (1 + len(moved))
    return hit, float(np.mean(moved)), float(p), float(np.mean(right == 0))


# --- output -----------------------------------------------------------------


def instruction(holding, target):
    if holding == target:
        return f"HOLD {NAMES[target]}. No trade."
    return f"SELL {NAMES[holding]}. BUY {NAMES[target]}."


def weights():
    return json.loads(WEIGHTS.read_text())


def today(prices, stress, holding, threshold=THRESHOLD, model="joint"):
    first = prices.index.searchsorted(pd.Timestamp("2019-12-31"))
    made, parts, period = decide(prices, stress, first, threshold, model)
    target, day = ASSETS[made[model][-1]], prices.index[-1]
    lines = [f"Prices up to the US close of {day.date()}"]
    lines.append(f"Expected over the next {HORIZON} days:")
    shares = next(iter(parts.values()))[-1, 1]
    for name in [k for k in parts if model == "joint" or k == model]:
        says = NAMES[ASSETS[made[name][-1]]]
        lines.append(
            f"  {TITLES[name] + ':':15s} Bitcoin {parts[name][-1, 0]:+.1%}, "
            f"world shares {shares:+.1%} -> {says}"
        )
    lines += [
        f"Length of the wave this year: {period[day.year]} years",
        f"Strategy holds: {NAMES[target]}",
        f"INSTRUCTION for the next US close: {instruction(holding, target)}",
        f"For comparison, the halving clock holds: {NAMES[ASSETS[clock(day)]]}",
        WARNING,
    ]
    return "\n".join(lines)


def history(prices, stress, start, threshold=THRESHOLD, model="joint"):
    first = prices.index.searchsorted(pd.Timestamp(start))
    # The call of the day before the first trade counts as well.
    paths, _, _ = decide(prices, stress, first - 1, threshold, model)
    made = paths[model]
    part, held = prices.iloc[first:], made[: len(prices) - first - 1]
    hours = [clock(d) for d in prices.index[first - 1 : len(prices) - 2]]
    lines = [f"$100,000 from {part.index[0].date()} to {part.index[-1].date()}"]
    others = [k for k in paths if k != model]
    for name, path in (
        *((TITLES[k], paths[k][: len(held)]) for k in [model, *others]),
        ("Halving clock", np.array(hours)),
        ("Bitcoin held", np.zeros(len(held), int)),
        ("World shares held", np.ones(len(held), int)),
        ("Treasury bills held", np.full(len(held), 2)),
    ):
        changes = int(np.count_nonzero(np.diff(path)))
        money = wealth(part, path)
        fall = (money / np.maximum.accumulate(money) - 1).min()
        lines.append(
            f"  {name:20s} ${money[-1]:>12,.0f}   changes {changes:3d}"
            f"   largest fall {fall:.0%}"
        )
    lines.append("Calls that changed something:")
    lines += [
        f"  {part.index[i].date()}  {NAMES[ASSETS[held[i]]]}"
        for i in np.flatnonzero(np.r_[True, np.diff(held) != 0])
    ]
    doublings, moved, p = worth(part, held)
    lines.append(
        f"Doublings of the money: {doublings:.1f}; the same calls at other times: "
        f"{moved:.1f} (p = {p:.3f})"
    )
    hit, chance, p, always = against_chance(prices, made, first - 1)
    lines.append(
        f"Right calls, all days alike: {hit:.0%}; the same calls at other times: "
        f"{chance:.0%} (p = {p:.2f}); always Bitcoin: {always:.0%}"
    )
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    now = commands.add_parser("today", help="instruction for the next US close")
    now.add_argument("--holding", choices=ASSETS, required=True)
    past = commands.add_parser("history", help="trades and money since a start day")
    past.add_argument("--start", type=date.fromisoformat, default=date(2020, 1, 2))
    for command in (now, past):
        command.add_argument("--threshold", type=float, default=THRESHOLD)
        command.add_argument("--prices", help="read or keep the prices in this file")
        command.add_argument("--model", choices=MODELS, default="joint")
    args = parser.parse_args()
    # A day counts once its Bitcoin price at midnight UTC is final.
    last = (datetime.now(UTC) - timedelta(days=1)).date().isoformat()
    try:
        with open(args.prices or "") as file:
            stored = json.load(file)
        days = pd.to_datetime(stored["days"])
        prices = pd.DataFrame(stored["prices"], days)
        stress = pd.DataFrame(stored["stress"], days, dtype=float)
    except FileNotFoundError:
        prices = load(last)
        stress = load_stress(last, prices.index)
        if args.prices:
            stored = {
                "days": [str(d.date()) for d in prices.index],
                "prices": prices.to_dict("list"),
                "stress": stress.astype(object)
                .where(stress.notna(), None)
                .to_dict("list"),
            }
            with open(args.prices, "w") as file:
                json.dump(stored, file)
    if args.command == "today":
        print(today(prices, stress, args.holding, args.threshold, args.model))
    else:
        print(history(prices, stress, args.start, args.threshold, args.model))


if __name__ == "__main__":
    main()
