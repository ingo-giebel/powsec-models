"""Turn a forecast into an instruction: buy, sell or hold Bitcoin, world shares or bills.

`today` prints what the strategy "learned four-year rhythm" would do now, `history`
what it would have done since 2020 and how often its daily call was right. Both load
public daily prices (Bitstamp, Yahoo Finance) and need no account. The past lead of
this strategy rests on two price falls and proves no skill; see the paper.
"""

import argparse
import json
import urllib.parse
from datetime import UTC, date, datetime, timedelta

import numpy as np
import pandas as pd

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
    "This is a research result, not advice: the daily calls of this strategy "
    "were not reliably better than chance."
)
YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/"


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


def forecasts(prices):
    """Expected return of Bitcoin and of shares over the next 30 days, for every day.

    Bitcoin: usual growth plus usual swing times a wave. The length of the wave is
    chosen each January, its height and position every 21 days, always from outcomes
    known by then. Shares: average of all past 30-day returns.
    """
    n, log = len(prices), np.log(prices[["bitcoin", "shares"]])
    row, over = outcomes(prices)
    future = np.where(over[:, None], log.to_numpy()[row] - log.to_numpy(), np.nan)
    known = np.where(over, row, n)
    growth = usual_growth(prices)
    squares = log.bitcoin.diff().pow(2).ewm(halflife=30, min_periods=60).mean()
    swing = np.sqrt(squares.to_numpy() * 21)
    with np.errstate(invalid="ignore"):
        surprise = np.clip((future[:, 0] - growth) / swing, -3, 3)
    usable = np.isfinite(surprise)
    bitcoin, shares, period = np.full(n, np.nan), np.full(n, np.nan), {}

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
            bitcoin[t] = growth[t] + swing[t] * ((x[t] - mean) / sd @ height)
            shares[t] = future[known <= t, 1].mean()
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


def today(prices, holding, threshold):
    expected, period = forecasts(prices)
    first = prices.index.searchsorted(pd.Timestamp("2019-12-31"))
    target = ASSETS[calls(expected, first, threshold)[-1]]
    day = prices.index[-1]
    both = f"Bitcoin {expected[-1, 0]:+.1%}, world shares {expected[-1, 1]:+.1%}"
    lines = [
        f"Prices up to the US close of {day.date()}",
        f"Expected over the next {HORIZON} days: {both}",
        f"Length of the wave this year: {period[day.year]} years",
        f"Strategy holds: {NAMES[target]}",
        f"INSTRUCTION for the next US close: {instruction(holding, target)}",
        f"For comparison, the halving clock holds: {NAMES[ASSETS[clock(day)]]}",
        WARNING,
    ]
    return "\n".join(lines)


def history(prices, start, threshold):
    expected, _ = forecasts(prices)
    first = prices.index.searchsorted(pd.Timestamp(start))
    made = calls(expected, first - 1, threshold)  # one day before each trade
    part, held = prices.iloc[first:], made[: len(prices) - first - 1]
    hours = [clock(d) for d in prices.index[first - 1 : len(prices) - 2]]
    lines = [f"$100,000 from {part.index[0].date()} to {part.index[-1].date()}"]
    for name, path in (
        ("Learned rhythm", held),
        ("Halving clock", np.array(hours)),
        ("Bitcoin held", np.zeros(len(held), int)),
        ("World shares held", np.ones(len(held), int)),
        ("Treasury bills held", np.full(len(held), 2)),
    ):
        changes = int(np.count_nonzero(np.diff(path)))
        value = wealth(part, path)[-1]
        lines.append(f"  {name:20s} ${value:>12,.0f}   changes {changes}")
    lines.append("Changes of the learned rhythm:")
    lines += [
        f"  {part.index[i].date()}  {NAMES[ASSETS[held[i]]]}"
        for i in np.flatnonzero(np.r_[True, np.diff(held) != 0])
    ]
    hit, chance, p, always = against_chance(prices, made, first - 1)
    lines.append(
        f"Daily calls that were right: {hit:.1%}; the same calls at other times: "
        f"{chance:.1%} (p = {p:.2f}); always Bitcoin: {always:.1%}"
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
    args = parser.parse_args()
    # A day counts once its Bitcoin price at midnight UTC is final.
    last = (datetime.now(UTC) - timedelta(days=1)).date().isoformat()
    try:
        with open(args.prices or "") as file:
            stored = json.load(file)
        prices = pd.DataFrame(stored["prices"], pd.to_datetime(stored["days"]))
    except FileNotFoundError:
        prices = load(last)
        if args.prices:
            days = [str(d.date()) for d in prices.index]
            with open(args.prices, "w") as file:
                json.dump({"days": days, "prices": prices.to_dict("list")}, file)
    if args.command == "today":
        print(today(prices, args.holding, args.threshold))
    else:
        print(history(prices, args.start, args.threshold))


if __name__ == "__main__":
    main()
