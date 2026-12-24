"""Round 3a: raw daily panel (load), noise after a cut (corrupt), synthetic panel (synthetic), derived inputs (derive)."""
import datetime as dt
import json

import numpy as np
import pandas as pd

import lib

LAST = '2026-12-22'
FIRST = '2011-08-18'
UTC = dt.timezone.utc


def load(D, log=print):
    """Raw panel: one row per UTC day, values as the source labels them (no lags, no rolling)."""
    J = lambda n: json.load(open(f'{D}/{n}'))
    days = list(pd.date_range(FIRST, LAST).strftime('%Y-%m-%d'))
    ix = {d: i for i, d in enumerate(days)}
    n = len(days)

    def candles(name, keys):
        X = np.full((n, len(keys)), np.nan)
        src = J(name)
        for d, v in src.items():
            if d in ix:
                X[ix[d]] = [v[k] for k in keys]
        ok = np.where(np.isfinite(X[:, 0]))[0]
        log(f'{name}: {len(ok)} days {days[ok[0]]} to {days[ok[-1]]}, gaps inside {int(ok[-1] - ok[0] + 1 - len(ok))}')
        return X

    raw = dict(dates=days)
    raw['btc_bs'] = candles('btc-bitstamp.json', ('open', 'high', 'low', 'close'))
    old = J('btc-bitstamp-round2.json')
    log('Bitstamp against the round-2 copy, largest relative difference of a close: %.2g' % max(abs(raw['btc_bs'][ix[d], 3] / v[3] - 1) for d, v in old.items() if d in ix))
    raw['btc_cb'] = candles('btc-coinbase.json', ('open', 'high', 'low', 'close', 'vol'))
    raw['eth_cb'] = candles('eth-coinbase.json', ('open', 'high', 'low', 'close', 'vol'))
    raw['eth_bs_close'] = candles('eth-bitstamp.json', ('close',))[:, 0]

    def funding(name):
        """Mean of the settlements stamped after 20:00 UTC of day t-1 and up to 20:00 UTC of day t."""
        x, c = np.zeros(n), np.zeros(n)
        try:
            rows = J(name)
        except FileNotFoundError:
            log(name + ': NOT AVAILABLE')
            return np.full(n, np.nan)
        hours = {}
        for ts, rate in rows:
            t = dt.datetime.fromisoformat(ts.replace('Z', '+00:00'))
            hours[t.hour] = hours.get(t.hour, 0) + 1
            d = (t + dt.timedelta(hours=4) - dt.timedelta(microseconds=1)).date().isoformat()  # (20:00, 20:00] -> day
            if d in ix and rate is not None:
                x[ix[d]] += rate
                c[ix[d]] += 1
        log(f'{name}: {len(rows)} settlements {rows[0][0]} to {rows[-1][0]}, stamp hours {dict(sorted(hours.items()))}, days with 3: {int((c == 3).sum())}, other nonzero: {int(((c > 0) & (c != 3)).sum())}')
        return np.where(c > 0, x / np.maximum(c, 1), np.nan)

    def dvol(name):
        """Close of the hourly candle stamped 22:00 UTC of day t."""
        x = np.full(n, np.nan)
        try:
            rows = J(name)
        except FileNotFoundError:
            log(name + ': NOT AVAILABLE')
            return x
        for ms, v in rows:
            t = dt.datetime.fromtimestamp(ms / 1000, UTC)
            if t.hour == 22 and t.minute == 0 and t.date().isoformat() in ix:
                x[ix[t.date().isoformat()]] = v
        ok = np.where(np.isfinite(x))[0]
        log(f'{name}: {len(rows)} hourly values, 22:00 values on {len(ok)} days {days[ok[0]]} to {days[ok[-1]]}, gaps inside {int(ok[-1] - ok[0] + 1 - len(ok))}')
        return x

    raw['btc_funding'], raw['eth_funding'] = funding('btc-funding-bybit.json'), funding('eth-funding-bybit.json')
    raw['btc_dvol'], raw['eth_dvol'] = dvol('btc-dvol-hourly.json'), dvol('eth-dvol-hourly.json')

    def cm(rows, cols, asset=None):
        X = np.full((n, len(cols)), np.nan)
        for r in rows:
            d = r['time'][:10]
            if d in ix and (asset is None or r['asset'] == asset):
                X[ix[d]] = [float(r[c]) if r.get(c) is not None else np.nan for c in cols]
        return X

    st = J('stablecoins-coinmetrics.json')
    parts = {a: cm(st, ['SplyCur'], a)[:, 0] for a in ('usdt_omni', 'usdt_eth', 'usdt_trx', 'usdc_eth')}
    for a, v in parts.items():
        ok = np.where(np.isfinite(v))[0]
        log(f'stablecoin {a}: {len(ok)} days {days[ok[0]]} to {days[ok[-1]]}, gaps inside {int(ok[-1] - ok[0] + 1 - len(ok))}')
    tot = np.nansum(np.c_[tuple(parts.values())], 1)
    raw['stable'] = np.where(np.isfinite(parts['usdt_omni']) & (tot > 0), tot, np.nan)
    B = cm(J('btc-coinmetrics-round2.json'), ['FlowInExNtv', 'FlowOutExNtv', 'SplyCur', 'FeeTotNtv', 'BlkCnt', 'IssTotNtv', 'HashRate'])
    raw['btc_in'], raw['btc_out'], raw['btc_supply'], raw['fee'], raw['blk'], raw['iss'], raw['hashrate'] = B.T
    E = cm(J('eth-coinmetrics.json'), ['FlowInExNtv', 'FlowOutExNtv', 'SplyCur'])
    raw['eth_in'], raw['eth_out'], raw['eth_supply'] = E.T
    for k in ('btc_in', 'btc_supply', 'fee', 'blk', 'iss', 'hashrate', 'eth_in', 'eth_supply', 'stable'):
        ok = np.where(np.isfinite(raw[k]))[0]
        log(f'{k}: {len(ok)} days {days[ok[0]]} to {days[ok[-1]]}, gaps inside {int(ok[-1] - ok[0] + 1 - len(ok))}')
    adj = sorted((a for a in J('adjustments-round1.json') if a[1] % 2016 == 0), key=lambda a: a[1])
    raw['adj'] = np.array([[a[0], a[1], a[2]] for a in adj], float)
    an = J('anchor-round1.json')
    raw['anchor'] = (an['timestamp'][:10], an['height'])
    log(f"adjustments: {len(adj)} epochs, last start {dt.datetime.fromtimestamp(adj[-1][0], UTC).date()}, anchor {raw['anchor']}")
    return raw


ARRAYS = ('btc_bs', 'btc_cb', 'eth_cb', 'eth_bs_close', 'btc_funding', 'eth_funding', 'btc_dvol', 'eth_dvol', 'stable', 'btc_in', 'btc_out', 'btc_supply',
          'fee', 'blk', 'iss', 'hashrate', 'eth_in', 'eth_out', 'eth_supply')


def corrupt(raw, cut, seed=1):
    """Replace every input after the close of day `cut` by noise."""
    rng = np.random.default_rng(seed)
    i = raw['dates'].index(cut)
    out = dict(raw)
    for k in ARRAYS:
        x = np.array(raw[k], float)
        x[i + 1:] = x[i + 1:] * np.exp(rng.normal(0, 1, x[i + 1:].shape)) * rng.choice([1.0, 3.0, 0.2], x[i + 1:].shape)
        if k in ('btc_funding', 'eth_funding'):
            x[i + 1:] = rng.normal(0, 0.01, x[i + 1:].shape)
        if k == 'blk':
            x[i + 1:] = rng.integers(60, 260, x[i + 1:].shape)
        out[k] = x
    a = np.array(raw['adj'], float)
    close = (pd.Timestamp(cut, tz='UTC') + pd.Timedelta(days=1)).timestamp()
    late = a[:, 0] > close
    a[late, 2] *= np.exp(rng.normal(0, 1, late.sum()))
    a[late, 0] += rng.normal(0, 3 * 86400, late.sum())
    out['adj'] = a
    return out


def synthetic(seed=0, effect=0.0):
    """Random panel in the shape of the real one. `effect` plants a link from funding to the next day's return."""
    rng = np.random.default_rng(seed)
    days = list(pd.date_range(FIRST, LAST).strftime('%Y-%m-%d'))
    n = len(days)
    raw = dict(dates=days)
    fund = np.zeros(n)
    for t in range(1, n):
        fund[t] = 0.9 * fund[t - 1] + rng.normal(0, 0.0002)
    vol = np.exp(np.cumsum(rng.normal(0, 0.05, n)) * 0.2 - 3.5)

    def ohlc(drift):
        r = rng.normal(0, 1, n) * vol + drift
        c = 100 * np.exp(np.cumsum(r))
        o = np.r_[100, c[:-1]]
        hi = np.maximum(o, c) * np.exp(np.abs(rng.normal(0, 1, n)) * vol / 2)
        lo = np.minimum(o, c) * np.exp(-np.abs(rng.normal(0, 1, n)) * vol / 2)
        return np.c_[o, hi, lo, c]

    drift = 0.0005 + effect * np.r_[0, fund[:-1]] / 0.0002 * vol
    raw['btc_bs'] = ohlc(drift)
    cb = raw['btc_bs'] * np.exp(rng.normal(0, 0.001, (n, 1)))
    raw['btc_cb'] = np.c_[cb, np.exp(rng.normal(9, 0.5, n))]
    raw['btc_cb'][:1432] = np.nan
    e = ohlc(drift)
    raw['eth_cb'] = np.c_[e, np.exp(rng.normal(9, 0.5, n))]
    raw['eth_cb'][:1735] = np.nan
    raw['eth_bs_close'] = e[:, 3] * np.exp(rng.normal(0, 0.001, n))
    raw['eth_bs_close'][:2190] = np.nan
    raw['btc_funding'] = np.where(np.arange(n) >= 1731, fund, np.nan)
    raw['eth_funding'] = np.where(np.arange(n) >= 2541, fund + rng.normal(0, 0.0001, n), np.nan)
    for a in ('btc', 'eth'):
        raw[a + '_dvol'] = np.where(np.arange(n) >= 3506, 100 * vol * np.sqrt(365) * np.exp(rng.normal(0.1, 0.1, n)), np.nan)
        raw[a + '_in'] = np.exp(rng.normal(10, 0.3, n))
        raw[a + '_out'] = np.exp(rng.normal(10, 0.3, n))
        raw[a + '_supply'] = 1e7 + 900.0 * np.arange(n)
    raw['stable'] = np.where(np.arange(n) >= 1145, np.exp(np.cumsum(rng.normal(0.002, 0.004, n)) + 10), np.nan)
    raw['blk'] = rng.poisson(150, n).astype(float)
    raw['fee'] = np.exp(rng.normal(3, 0.5, n))
    start_h = 141000
    height = start_h + np.cumsum(raw['blk'])
    raw['anchor'] = (days[1596], int(height[1596]))
    close = np.array([(pd.Timestamp(d, tz='UTC') + pd.Timedelta(days=1)).timestamp() for d in days])
    adj, D = [], 1e6
    for hh in range((start_h // 2016 - 2) * 2016, int(height[-1]), 2016):
        t = np.interp(hh, np.r_[start_h - 600 * 150, height], np.r_[close[0] - 600 * 86400, close]) if hh > start_h - 600 * 150 else close[0] - (start_h - hh) * 600 - 600 * 86400
        adj.append([t, hh, D])
        D *= np.exp(rng.normal(0.03, 0.04))
    raw['adj'] = np.array(adj, float)
    sub = 50 / 2 ** np.floor(height / 210000)
    raw['iss'] = raw['blk'] * sub
    dd = np.array([raw['adj'][np.searchsorted(raw['adj'][:, 1], hh, 'right') - 1, 2] for hh in height])
    raw['hashrate'] = raw['blk'] * dd * 2 ** 32 / 86400e12
    return raw


def derive(raw, log=None):
    """Inputs of the models: Bitcoin (Bitstamp) and Ether (Coinbase) panels and the extras of part 2."""
    days = raw['dates']
    n = len(days)
    dow = np.array([pd.Timestamp(d).dayofweek for d in days])
    close_sec = np.array([(pd.Timestamp(d, tz='UTC') + pd.Timedelta(days=1)).timestamp() for d in days])
    with np.errstate(divide='ignore', invalid='ignore'):
        bs = np.log(raw['btc_bs'])
        cb = np.log(raw['btc_cb'][:, :4])
        ec = np.log(raw['eth_cb'][:, :4])
        eb = np.log(raw['eth_bs_close'])
    gap_b, gap_e = cb[:, 3] - bs[:, 3], ec[:, 3] - eb
    if log:
        for nm, g in (('Bitcoin', gap_b), ('Ether', gap_e)):
            big = [days[i] for i in np.where(np.abs(g) > 0.05)[0]]
            log(f'{nm} Coinbase-Bitstamp gap beyond 5%, clipped on {len(big)} days: {big}')
        log('Bitstamp days with zero span: %d' % int((bs[:, 1] - bs[:, 2] <= 0).sum()))
    btc = dict(c=bs[:, 3], gk=np.maximum(lib.garman_klass(*bs.T), 1e-7), gap=gap_b, funding=raw['btc_funding'], dvol=raw['btc_dvol'], stable=raw['stable'],
               netflow=raw['btc_in'] - raw['btc_out'], supply=raw['btc_supply'])
    eth = dict(c=ec[:, 3], gk=np.maximum(lib.garman_klass(*ec.T), 1e-7), gap=gap_e, funding=raw['eth_funding'], dvol=raw['eth_dvol'], stable=raw['stable'],
               netflow=raw['eth_in'] - raw['eth_out'], supply=raw['eth_supply'])
    cum = np.cumsum(np.nan_to_num(raw['blk']))
    height = cum + raw['anchor'][1] - cum[days.index(raw['anchor'][0])]
    R = (raw['iss'] + raw['fee']) / raw['hashrate']
    ex = dict(days=days, dow=dow, close_sec=close_sec, o=bs[:, 0], h=bs[:, 1], l=bs[:, 2], c=bs[:, 3], low_lin=raw['btc_bs'][:, 2], close_lin=raw['btc_bs'][:, 3], gk=btc['gk'],
              vol=raw['btc_cb'][:, 4], fee=raw['fee'], blk=raw['blk'], height=height, R=R, adj=raw['adj'])
    return btc, eth, ex
