"""Download history/bitstamp-daily.json: Bitstamp BTC/USD daily candles, July 20, 2015 to January 5, 2023.

Written for publication. The program that made the original file was not kept. On December 23, 2026
this one returned the same 2,727 days with the same values.
"""

import datetime as dt
import json
import time
import urllib.request

UTC = dt.UTC
FIRST, LAST = dt.datetime(2015, 7, 20, tzinfo=UTC), dt.datetime(2023, 1, 5, tzinfo=UTC)
URL = "https://www.bitstamp.net/api/v2/ohlc/btcusd/?step=86400&limit=1000&start="


def main():
    out, stamp = {}, int(FIRST.timestamp())
    while stamp <= LAST.timestamp():
        request = urllib.request.Request(
            URL + str(stamp), headers={"User-Agent": "research-script/1.0"}
        )
        with urllib.request.urlopen(request, timeout=60) as reply:
            rows = json.load(reply)["data"]["ohlc"]
        for row in rows:
            day = dt.datetime.fromtimestamp(int(row["timestamp"]), UTC)
            if day <= LAST:
                out[day.date().isoformat()] = {
                    k: float(row[k]) for k in ("open", "high", "low", "close")
                }
        stamp += 1000 * 86400
        time.sleep(0.5)
    with open("history/bitstamp-daily.json", "w") as file:
        json.dump(out, file)
    print(len(out), "days", min(out), "to", max(out))


if __name__ == "__main__":
    main()
