"""Download the raw series of round 3a into data/. Public read-only APIs, no login. Prints counts and dates only."""
import datetime as dt
import json
import os
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

OUT = sys.argv[1]
OLD = sys.argv[2]  # forecast-models directory of the earlier rounds (read only)
LAST = '2026-12-22'
UTC = dt.timezone.utc


def get(u, tries=5):
    for k in range(tries):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'research-script/1.0'}), timeout=120))
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            code = getattr(e, 'code', None)
            print('   retry', k, code or type(e).__name__, flush=True)
            time.sleep(5 + 10 * k)
    raise RuntimeError('unreachable: ' + u.split('?')[0])


def save(name, obj):
    json.dump(obj, open(f'{OUT}/{name}', 'w'))


def done(name):
    return os.path.exists(f'{OUT}/{name}')


def span(name, keys):
    keys = sorted(keys)
    print(f'{name}: {len(keys)} records, {keys[0]} to {keys[-1]}', flush=True)


def coinbase(product, start, name):
    if done(name):
        return
    out, a, end = {}, start, dt.date.fromisoformat(LAST)
    while a <= end:
        b = min(a + dt.timedelta(days=299), end)
        for k in get(f'https://api.exchange.coinbase.com/products/{product}/candles?granularity=86400&start={a}T00:00:00Z&end={b}T00:00:00Z'):
            d = dt.datetime.fromtimestamp(k[0], UTC).date().isoformat()
            if d <= LAST:
                out[d] = dict(low=k[1], high=k[2], open=k[3], close=k[4], vol=k[5])
        a = b + dt.timedelta(days=1)
        time.sleep(0.4)
    save(name, out)
    span(name, out)


def bitstamp(pair, start, name):
    if done(name):
        return
    out, t = {}, int(dt.datetime.fromisoformat(start).replace(tzinfo=UTC).timestamp())
    while t < time.time():
        for k in get(f'https://www.bitstamp.net/api/v2/ohlc/{pair}/?step=86400&limit=1000&start={t}')['data']['ohlc']:
            d = dt.datetime.fromtimestamp(int(k['timestamp']), UTC).date().isoformat()
            if d <= LAST:
                out[d] = dict(open=float(k['open']), high=float(k['high']), low=float(k['low']), close=float(k['close']), vol=float(k['volume']))
        t += 1000 * 86400
        time.sleep(0.4)
    save(name, out)
    span(name, out)


def bybit(symbol, name):
    """Funding history of a Bybit inverse perpetual (amendment 1; BitMEX answers 403 from this host)."""
    if done(name):
        return
    rows, end = {}, int(time.time() * 1000)
    while True:
        j = get(f'https://api.bybit.com/v5/market/funding/history?category=inverse&symbol={symbol}&endTime={end}&limit=200')['result']['list']
        if not j:
            break
        for r in j:
            rows[int(r['fundingRateTimestamp'])] = float(r['fundingRate'])
        first = min(int(r['fundingRateTimestamp']) for r in j)
        if first >= end:
            break
        end = first - 1
        time.sleep(0.15)
    out = [[dt.datetime.fromtimestamp(k / 1000, UTC).strftime('%Y-%m-%dT%H:%M:%S.%fZ'), v] for k, v in sorted(rows.items()) if dt.datetime.fromtimestamp(k / 1000, UTC).date().isoformat() <= LAST]
    save(name, out)
    span(name, [r[0] for r in out])


def deribit(cur, name, res='3600'):
    if done(name):
        return
    rows, end = {}, int(dt.datetime.fromisoformat(LAST + 'T23:59:59').replace(tzinfo=UTC).timestamp() * 1000)
    start = int(dt.datetime(2021, 1, 1, tzinfo=UTC).timestamp() * 1000)
    while end and end > start:
        r = get(f'https://www.deribit.com/api/v2/public/get_volatility_index_data?currency={cur}&start_timestamp={start}&end_timestamp={end}&resolution={res}')['result']
        if not r['data']:
            break
        for k in r['data']:
            rows[int(k[0])] = k[4]
        end = r.get('continuation')
        time.sleep(0.25)
    save(name, sorted(rows.items()))
    span(name, [dt.datetime.fromtimestamp(k / 1000, UTC).isoformat() for k in rows])


def coinmetrics(assets, metrics, name):
    if done(name):
        return
    rows, u = [], f'https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets={assets}&metrics={metrics}&frequency=1d&start_time=2011-01-01&end_time={LAST}&page_size=10000'
    while u:
        j = get(u)
        rows += [{k: v for k, v in r.items() if 'status' not in k} for r in j['data']]
        u = j.get('next_page_url')
    save(name, rows)
    span(name, [r['time'][:10] for r in rows])


for src, dst in (('round2/bitstamp.json', 'btc-bitstamp-round2.json'), ('round2/cm.json', 'btc-coinmetrics-round2.json'), ('history/adjustments.json', 'adjustments-round1.json'), ('history/anchor.json', 'anchor-round1.json')):
    if not done(dst):
        shutil.copyfile(f'{OLD}/{src}', f'{OUT}/{dst}')
        print('copied', src)
steps = [
    (coinbase, ('BTC-USD', dt.date(2015, 7, 20), 'btc-coinbase.json')),
    (coinbase, ('ETH-USD', dt.date(2016, 5, 18), 'eth-coinbase.json')),
    (bitstamp, ('btcusd', '2011-08-18', 'btc-bitstamp.json')),
    (bitstamp, ('ethusd', '2017-08-16', 'eth-bitstamp.json')),
    (coinmetrics, ('usdt_omni,usdt_eth,usdt_trx,usdc_eth', 'SplyCur', 'stablecoins-coinmetrics.json')),
    (coinmetrics, ('eth', 'FlowInExNtv,FlowOutExNtv,SplyCur', 'eth-coinmetrics.json')),
    (deribit, ('BTC', 'btc-dvol-hourly.json')),
    (deribit, ('ETH', 'eth-dvol-hourly.json')),
    (bybit, ('BTCUSD', 'btc-funding-bybit.json')),
    (bybit, ('ETHUSD', 'eth-funding-bybit.json')),
]
failed = []
for f, a in steps:
    try:
        f(*a)
    except Exception as e:  # reported, never replaced by another source
        failed.append((a[-1], str(e)[:200]))
        print('FAILED', a[-1], str(e)[:200], flush=True)
print('fetched at', dt.datetime.now(UTC).isoformat(timespec='seconds'), 'failed:', failed)
