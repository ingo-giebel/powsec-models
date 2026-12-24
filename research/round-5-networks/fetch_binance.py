"""Hourly spot bars of other coins from the public archive data.binance.vision.

Rule for the list (fixed before the download, uses no later knowledge):
  USDT pairs whose first monthly 1h file in the archive is 2018-06 or earlier,
  without BTCUSDT (Bitcoin enters from Bitstamp) and without pairs whose base is a
  token pegged to a currency. If more than 30 remain: the 30 with the earliest first
  month, ties in alphabetical order. A pair that was delisted or renamed later stays
  in the list and simply ends with its last bar; nothing is dropped for what happened
  after 2018-06.
Months 2017-08 to 2026-11 (the archive has monthly files only for finished months).
The script prints counts, dates and gaps only, never a price.
"""
import io, os, sys, time, zipfile, re, json
import urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np

UA = {"User-Agent": "research-script/1.0"}
LIST = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix="
BASE = "https://data.binance.vision/"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "binance")
PEGGED = {"TUSD", "USDC", "PAX", "USDS", "USDSB", "BUSD", "DAI", "FDUSD", "USDP", "UST", "SUSD", "EUR", "GBP", "AUD"}
LAST_MONTH = "2026-11"


def get(url, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            if k == tries - 1:
                raise
            time.sleep(2 + 3 * k)


def listing(prefix):
    keys, prefixes, marker = [], [], ""
    while True:
        text = get(LIST + prefix + ("&marker=" + marker if marker else "")).decode()
        keys += re.findall(r"<Key>([^<]+)</Key>", text)
        prefixes += re.findall(r"<Prefix>([^<]+)</Prefix>", text)[1:]
        if "<IsTruncated>true</IsTruncated>" not in text:
            return keys, prefixes
        nxt = re.findall(r"<NextMarker>([^<]+)</NextMarker>", text)
        marker = nxt[0] if nxt else (keys[-1] if keys else prefixes[-1])


def first_month(symbol):
    keys, _ = listing(f"data/spot/monthly/klines/{symbol}/1h/")
    months = sorted(k[-11:-4] for k in keys if k.endswith(".zip"))
    return symbol, months


def month_bars(args):
    symbol, month = args
    raw = get(f"{BASE}data/spot/monthly/klines/{symbol}/1h/{symbol}-1h-{month}.zip")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        text = z.read(z.namelist()[0]).decode()
    rows = [r.split(",") for r in text.strip().split("\n") if r and r[0].isdigit()]
    a = np.array([[float(x) for x in r[:6]] for r in rows])
    ts = a[:, 0]
    ts = np.where(ts > 1e14, ts / 1e6, ts / 1e3)  # microseconds from 2025 on
    return symbol, month, np.column_stack([ts, a[:, 1:6]])


def main():
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    _, prefixes = listing("data/spot/monthly/klines/")
    symbols = sorted(p.rstrip("/").split("/")[-1] for p in prefixes)
    # pair names of capital letters and digits only (the archive also holds a few names in other scripts)
    usdt = [s for s in symbols if re.fullmatch(r"[A-Z0-9]+USDT", s) and s != "BTCUSDT" and s[:-4] not in PEGGED]
    print(f"symbols in archive {len(symbols)}; USDT pairs considered {len(usdt)}", flush=True)
    with ThreadPoolExecutor(16) as pool:
        firsts = dict(pool.map(first_month, usdt))
    early = sorted((m[0], s) for s, m in firsts.items() if m and m[0] <= "2018-06")
    chosen = [s for _, s in early[:30]]
    print(f"pairs with first month <= 2018-06: {len(early)}; chosen {len(chosen)}: {chosen}", flush=True)
    jobs = [(s, m) for s in chosen for m in firsts[s] if m <= LAST_MONTH]
    parts = {s: [] for s in chosen}
    with ThreadPoolExecutor(16) as pool:
        for s, m, a in pool.map(month_bars, jobs):
            parts[s].append(a)
    log = {"retrieved_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "method": "HTTPS GET of monthly 1h kline zip files, data.binance.vision, no account or key", "rule": __doc__, "pairs": {}}
    for s in chosen:
        a = np.concatenate(parts[s])
        a = a[np.argsort(a[:, 0], kind="stable")]
        ts = a[:, 0].astype(np.int64)
        keep = np.r_[True, np.diff(ts) > 0]
        a, ts = a[keep], ts[keep]
        np.savez_compressed(os.path.join(OUT, f"{s}-1h.npz"), ts=ts, open=a[:, 1], high=a[:, 2], low=a[:, 3], close=a[:, 4], volume=a[:, 5])
        gaps = int((np.diff(ts) != 3600).sum())
        missing = int(((ts[-1] - ts[0]) // 3600 + 1) - len(ts))
        iso = lambda x: time.strftime("%Y-%m-%d %H:%M", time.gmtime(int(x)))
        log["pairs"][s] = dict(bars=len(ts), first=iso(ts[0]), last=iso(ts[-1]), first_month=firsts[s][0], last_month=max(m for m in firsts[s] if m <= LAST_MONTH), months=len([m for m in firsts[s] if m <= LAST_MONTH]), gaps=gaps, missing_bars=missing)
        print(s, log["pairs"][s], flush=True)
    json.dump(log, open(os.path.join(OUT, "fetch-log.json"), "w"), indent=1)
    print(f"DONE {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
