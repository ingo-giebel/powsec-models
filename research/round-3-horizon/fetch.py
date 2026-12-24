"""Download the raw series of Part 2 (public, read-only). Existing files are kept."""

import json
import time
import urllib.parse
import urllib.request
from datetime import UTC, datetime

import common as c

COINS = {
    "ETH": ("coinbase", "2016-06-01"),
    "LTC": ("coinbase", "2016-09-01"),
    "XRP": ("bitstamp", "2017-02-01"),
    "BCH": ("bitstamp", "2018-01-01"),
    "ETC": ("coinbase", "2018-09-01"),
    "XLM": ("coinbase", "2019-04-01"),
}
BITFINEX = {k: f"t{k}USD" for k in COINS} | {"BCH": "tBCHN:USD"}
END = int(datetime.fromisoformat(c.LAST + "T00:00:00+00:00").timestamp())
DAY = 86400


def get(url, **query):
    if query:
        url += "?" + urllib.parse.urlencode(query)
    request = urllib.request.Request(url, headers={"User-Agent": "research-script/1.0"})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(request, timeout=60) as reply:
                return json.load(reply)
        except OSError as error:
            if attempt == 4:
                raise
            print("retry", url[:90], error)
            time.sleep(5 * (attempt + 1))


def name(stamp):
    return datetime.fromtimestamp(stamp, UTC).date().isoformat()


def coinbase(coin):
    out, a = {}, int(datetime(2016, 5, 1, tzinfo=UTC).timestamp())
    while a <= END:
        b = min(a + 299 * DAY, END)
        rows = get(
            f"https://api.exchange.coinbase.com/products/{coin}-USD/candles",
            granularity=DAY,
            start=f"{name(a)}T00:00:00Z",
            end=f"{name(b)}T00:00:00Z",
        )
        for stamp, low, high, o, close, _ in rows:
            if stamp <= END:
                out[name(stamp)] = [o, high, low, close]
        a = b + DAY
        time.sleep(0.3)
    return out


def bitstamp(coin):
    out, a = {}, int(datetime(2016, 5, 1, tzinfo=UTC).timestamp())
    while a <= END:
        rows = get(
            f"https://www.bitstamp.net/api/v2/ohlc/{coin.lower()}usd/",
            step=DAY,
            limit=1000,
            start=a,
        )["data"]["ohlc"]
        for r in rows:
            if int(r["timestamp"]) <= END:
                out[name(int(r["timestamp"]))] = [
                    float(r[k]) for k in ("open", "high", "low", "close")
                ]
        a += 1000 * DAY
        time.sleep(0.3)
    return out


def bitfinex(coin):
    rows = get(
        f"https://api-pub.bitfinex.com/v2/candles/trade:1D:{BITFINEX[coin]}/hist",
        limit=10000,
        sort=1,
        start=1462060800000,
        end=END * 1000,
    )
    return {name(r[0] // 1000): [r[1], r[3], r[4], r[2]] for r in rows}


def coinmetrics(coin, metrics, start):
    rows, url = [], "https://community-api.coinmetrics.io/v4/timeseries/asset-metrics"
    page = get(
        url,
        assets=coin.lower(),
        metrics=metrics,
        frequency="1d",
        start_time=start,
        end_time=c.LAST,
        page_size=10000,
    )
    rows += page["data"]
    while page.get("next_page_url"):
        page = get(page["next_page_url"])
        rows += page["data"]
    return rows


def keep(file, load):
    path = c.ROOT / "data" / file
    if path.exists():
        return
    try:
        value = load()
    except Exception as error:  # recorded, never silently replaced
        print("FAILED", file, error)
        return
    path.write_text(json.dumps(value))
    print(file, len(value), flush=True)


def main():
    for coin in COINS:
        for source in (coinbase, bitstamp, bitfinex):
            keep(f"{coin}-{source.__name__}.json", lambda s=source, k=coin: s(k))
        keep(
            f"{coin}-fees.json",
            lambda k=coin: coinmetrics(k, "FeeTotNtv,BlkCnt", "2016-05-01"),
        )
    keep("LTC-blocks.json", lambda: coinmetrics("LTC", "BlkCnt", "2013-01-01"))
    api = "https://litecoinspace.org/api/v1/mining"
    keep("LTC-adjustments.json", lambda: get(f"{api}/difficulty-adjustments/all"))
    stamp = int(datetime(2016, 1, 1, tzinfo=UTC).timestamp()) - 1
    keep("LTC-anchor.json", lambda: get(f"{api}/blocks/timestamp/{stamp}"))


if __name__ == "__main__":
    main()
