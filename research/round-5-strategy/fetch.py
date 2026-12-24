"""Download the prices of the first strategy test. Written for publication; the original commands were not kept.

Usage: fetch.py DIRECTORY    existing files are kept
"""

import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

SYMBOLS = (
    "SPY",
    "QQQ",
    "ACWI",
    "URTH",
    "BIL",
    "GLD",
    "IEF",
    "^VIX",
    "^990100-USD-STRD",  # MSCI World as a price index, only used before URTH existed
)
PRICES = "https://query1.finance.yahoo.com/v8/finance/chart/"
HOURS = "https://www.bitstamp.net/api/v2/ohlc/btcusd/?step=3600&limit=200"
FIRST, LAST = 1230768000, 1798070400  # January 1, 2009 and December 24, 2026, UTC


def load(url):
    request = urllib.request.Request(url, headers={"User-Agent": "research-script/1.0"})
    with urllib.request.urlopen(request, timeout=60) as reply:
        return reply.read()


def main():
    target = Path(sys.argv[1])
    target.mkdir(parents=True, exist_ok=True)
    period = f"?period1={FIRST}&period2={LAST}&interval=1d&events=div%7Csplit"
    jobs = {
        f"y_{urllib.parse.quote(s).replace('%', '')}.json": PRICES
        + urllib.parse.quote(s)
        + period
        for s in SYMBOLS
    }
    # The last hours of Bitcoin, after the end of the hourly file of round 4.
    jobs["btc-1h-tail.json"] = HOURS
    for name, url in jobs.items():
        path = target / name
        if path.exists():
            continue
        data = load(url)
        json.loads(data)
        path.write_bytes(data)
        print(name, len(data))
        time.sleep(1)


if __name__ == "__main__":
    main()
