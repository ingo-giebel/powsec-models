"""Round 11: public data for alarms before great falls. Every coin that was ever traded against Tether at Binance (also the delisted ones), open positions in Bitcoin and ether futures, expected volatility from options.
usage: fetch11.py coins | metrics | dvol | margin"""
import csv, io, json, sys, time, urllib.parse, urllib.request, urllib.error, zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
D = Path(__file__).resolve().parents[1] / "data"; END = "2026-12-23"; UA = {"User-Agent": "research-script/1.0"}
def get(u, raw=False, tries=12):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60) as r: b = r.read(); return b if raw else json.loads(b)
        except urllib.error.HTTPError as x:
            if x.code == 404: return None
            time.sleep(65 if x.code in (418, 429) else 2 * (k + 1))
        except OSError: time.sleep(2 * (k + 1))
    raise SystemExit("failed " + u)
ms = lambda d: int(datetime.fromisoformat(d).replace(tzinfo=UTC).timestamp() * 1000)
def coin(x):
    s, out, t = x["symbol"], [], ms("2017-08-01")
    while True:
        r = get(f"https://data-api.binance.vision/api/v3/klines?symbol={urllib.parse.quote(s)}&interval=1d&startTime={t}&endTime={ms(END) + 86399999}&limit=1000")
        out += [[datetime.fromtimestamp(a[0] / 1000, UTC).strftime("%Y-%m-%d"), float(a[1]), float(a[2]), float(a[3]), float(a[4]), float(a[7])] for a in r or []]
        if not r or len(r) < 1000: return s, x["status"], out
        t = r[-1][0] + 86400000
def coins():
    u = [x for x in get("https://data-api.binance.vision/api/v3/exchangeInfo")["symbols"] if x["quoteAsset"] == "USDT"]
    with ThreadPoolExecutor(10) as ex: q = list(ex.map(coin, u))
    json.dump({s: dict(status=st, days=[a[0] for a in o], high=[a[2] for a in o], low=[a[3] for a in o], close=[a[4] for a in o], volume=[round(a[5]) for a in o]) for s, st, o in q if o}, open(D / "coins.json", "w")); print("pairs", len(q), "with data", sum(bool(o) for *_, o in q), "rows", sum(len(o) for *_, o in q))
def metric(a):
    s, d = a; b = get(f"https://data.binance.vision/data/futures/um/daily/metrics/{s}/{s}-metrics-{d}.zip", True)
    if b is None: return s, d, None
    z = zipfile.ZipFile(io.BytesIO(b)); r = list(csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0])))); return s, d, {k: v for k, v in r[-1].items() if k != "symbol"} | {"rows": len(r)}
def metrics():
    a, days = date(2020, 9, 1), []
    while str(a) <= END: days.append(str(a)); a += timedelta(days=1)
    with ThreadPoolExecutor(16) as ex: q = list(ex.map(metric, [(s, d) for s in ("BTCUSDT", "ETHUSDT") for d in days]))
    json.dump({s: {d: r for x, d, r in q if x == s and r} for s in ("BTCUSDT", "ETHUSDT")}, open(D / "metrics.json", "w")); print("metrics", sum(r is not None for *_, r in q), "of", len(q))
def dvol():
    out = {}
    for c in ("BTC", "ETH"):
        rows, end = {}, ms(END) + 86399999
        while end > ms("2021-03-01"):
            r = get(f"https://www.deribit.com/api/v2/public/get_volatility_index_data?currency={c}&start_timestamp={max(ms('2021-03-01'), end - 900 * 86400000)}&end_timestamp={end}&resolution=1D")["result"]["data"]
            for x in r: rows[datetime.fromtimestamp(x[0] / 1000, UTC).strftime("%Y-%m-%d")] = x[4]
            end -= 900 * 86400000
        out[c] = dict(sorted(rows.items()))
    json.dump(out, open(D / "dvol.json", "w")); print({c: (len(v), min(v), max(v)) for c, v in out.items()})
def margin():
    """borrowed long and short positions in Bitcoin at Bitfinex, last value of every day; one request holds one week of minutes"""
    f = D / "margin.json"; out = json.loads(f.read_text()) if f.exists() else {"long": {}, "short": {}}
    for side in ("long", "short"):
        t = max([ms(d) for d in out[side]] or [ms("2016-11-07")])
        while t < ms(END) + 86400000:
            r = get(f"https://api-pub.bitfinex.com/v2/stats1/pos.size:1m:tBTCUSD:{side}/hist?limit=10000&sort=1&start={t}")
            if not r: break
            for a, v in r:
                if a < ms(END) + 86400000: out[side][datetime.fromtimestamp(a / 1000, UTC).strftime("%Y-%m-%d")] = v
            f.write_text(json.dumps(out)); nxt = r[-1][0] + 60000
            if nxt <= t: break
            t = nxt; time.sleep(4.2)
        print(side, len(out[side]), flush=True)
if __name__ == "__main__": D.mkdir(exist_ok=True); globals()[sys.argv[1]]()
