"""Download ETH and LTC daily candles, fill gaps and repair suspect candles by the fixed rule."""

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parent.parent / "data"
FIRST, LAST = date(2016, 1, 1), date(2026, 12, 22)
CAP = 1.35


def get(url, **query):
    request = urllib.request.Request(
        url + "?" + urllib.parse.urlencode(query),
        headers={"User-Agent": "research-script/1.0"},
    )
    for wait in (2, 5, 15, 30, 0):
        try:
            with urllib.request.urlopen(request, timeout=60) as reply:
                return json.load(reply)
        except urllib.error.HTTPError as error:
            if error.code not in (429, 500, 502, 503) or not wait:
                raise
            time.sleep(wait)


def day_of(stamp):
    return datetime.fromtimestamp(int(stamp), UTC).date()


def keep(out, day, o, h, low, c):
    if FIRST <= day <= LAST:
        out[day.isoformat()] = [float(o), float(h), float(low), float(c)]


def coinbase(coin):
    out, a = {}, FIRST
    while a <= LAST:
        b = min(a + timedelta(days=299), LAST)
        rows = get(
            f"https://api.exchange.coinbase.com/products/{coin}-USD/candles",
            granularity=86400, start=f"{a}T00:00:00Z", end=f"{b}T00:00:00Z",
        )
        for stamp, low, high, o, c, _ in rows:
            keep(out, day_of(stamp), o, high, low, c)
        a = b + timedelta(days=1)
        time.sleep(0.4)
    return out


def bitstamp(coin):
    out = {}
    stamp = int(datetime(2016, 1, 1, tzinfo=UTC).timestamp())
    end = int(datetime(LAST.year, LAST.month, LAST.day, tzinfo=UTC).timestamp())
    while stamp <= end:
        rows = get(
            f"https://www.bitstamp.net/api/v2/ohlc/{coin.lower()}usd/",
            step=86400, limit=1000, start=stamp,
        )["data"]["ohlc"]
        for r in rows:
            keep(out, day_of(r["timestamp"]), r["open"], r["high"], r["low"], r["close"])
        stamp += 1000 * 86400
        time.sleep(0.4)
    return out


def bitfinex(coin):
    out = {}
    stamp = int(datetime(2016, 1, 1, tzinfo=UTC).timestamp()) * 1000
    while day_of(stamp / 1000) <= LAST:
        rows = get(
            f"https://api-pub.bitfinex.com/v2/candles/trade:1D:t{coin}USD/hist",
            limit=1000, sort=1, start=stamp,
        )
        if not rows:
            break
        for ms, o, c, high, low, _ in rows:
            keep(out, day_of(ms / 1000), o, high, low, c)
        stamp = rows[-1][0] + 86400000
        time.sleep(3)
    return out


def variance(candle):
    o, h, low, c = np.log(candle)
    return 0.5 * (h - low) ** 2 - (2 * np.log(2) - 1) * (c - o) ** 2


def clean(main, second, third):
    log = {"filled": {}, "suspect": {}}
    days = [min(main)]
    while days[-1] < LAST.isoformat():
        days.append((date.fromisoformat(days[-1]) + timedelta(days=1)).isoformat())
    out, start = {}, days[0]
    for i, d in enumerate(days):
        if d in main:
            out[d] = main[d]
            continue
        source = next((n for n, s in (("bitstamp", second), ("bitfinex", third)) if d in s), None)
        log["filled"][d] = source or "missing"
        if source:
            out[d] = (second if source == "bitstamp" else third)[d]
        else:
            start = days[i + 1]
    out = {d: v for d, v in out.items() if d >= start}
    log["start"] = start
    for d, v in out.items():
        if variance(v) <= 0.1:
            continue
        name = next((n for n, s in (("bitstamp", second), ("bitfinex", third)) if d in s), None)
        entry = {"candle": v, "variance": variance(v), "second": name}
        if name:
            other = (second if name == "bitstamp" else third)[d]
            entry["other"] = other
            differ = max(abs(v[1] / other[1] - 1), abs(v[2] / other[2] - 1)) > 0.1
            entry["action"] = "replaced" if differ else "kept"
            if differ:
                out[d] = other
        else:
            o, h, low, c = v
            out[d] = [o, min(h, CAP * max(o, c)), max(low, min(o, c) / CAP), c]
            entry["action"] = "capped"
        entry["used"] = out[d]
        log["suspect"][d] = entry
    return out, log


def main():
    DATA.mkdir(exist_ok=True)
    report = {}
    for coin in ("ETH", "LTC"):
        raw = {f.__name__: f(coin) for f in (coinbase, bitstamp, bitfinex)}
        for name, rows in raw.items():
            (DATA / f"{coin}-{name}-raw.json").write_text(json.dumps(rows, sort_keys=True))
        used, log = clean(raw["coinbase"], raw["bitstamp"], raw["bitfinex"])
        (DATA / f"{coin}-used.json").write_text(json.dumps(used, sort_keys=True))
        log["days"] = {k: [len(v), min(v), max(v)] for k, v in raw.items() if v}
        log["used"] = [len(used), min(used), max(used)]
        report[coin] = log
    (DATA / "cleaning.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
