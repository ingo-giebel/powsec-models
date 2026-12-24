#!/opt/homebrew/bin/python3.14
"""Independent calculation from prices.csv and forecasts.csv only; run with -IB."""
import json
from pathlib import Path
import sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
BTC, MSCI, BILL, NONE = range(4)
ASSETS = ['BTC', 'MSCI', 'TBILL']
LABELS = ASSETS + ['none']
NET = 1 - np.array([.002, .0005, .0002])
START = 100_000.
SEED = 20261224
SIMS = 10_000


def load(name):
    frame = pd.read_csv(ROOT / name, index_col=0, parse_dates=[0])
    assert frame.index.is_unique and frame.index.is_monotonic_increasing
    assert np.isfinite(frame.values).all()
    return frame


def decision(b, m, fallback):
    if b > m and b - m >= abs(m) / 2:
        return BTC
    if m > b and m - b >= abs(m) / 2:
        return MSCI
    return fallback


def calls_for(pair):
    risky = MSCI
    series = []
    for b, m in pair:
        risky = decision(b, m, risky)  # Keep updating even behind a bill call.
        series.append(BILL if max(b, m) < 0 else risky)
    return np.array(series)


def account(calls, gross):
    # gross[i] goes from price close i+1 to i+2, relative to first call.
    held = calls[:len(gross)]
    assert len(held) == len(gross)
    value = START * NET[held[0]]
    old = held[0]
    switches = 0
    for a, ratios in zip(held, gross):
        if a != old:
            value *= NET[old] * NET[a]
            old = a
            switches += 1
        value *= ratios[a]
    return dict(end_value=float(value), switches=switches)


def score(calls, right, excess):
    n = len(right)
    series = calls[:n]
    days = np.arange(n)
    def evaluate(c):
        return int(np.count_nonzero(c == right)), float(excess[days, c].mean())
    hits, pp = evaluate(series)
    shifts = range(21, n - 21 + 1)
    results = [evaluate(np.roll(series, k)) for k in shifts]
    h = sum(a >= hits for a, b in results)
    v = sum(b >= pp for a, b in results)
    return dict(hits=hits, hit_rate=hits/n, advantage_pp=pp,
                rotation_mean_hit_rate=sum(a for a, b in results)/(n*len(shifts)),
                rotations_ge_hits=h, rotations_ge_advantage=v,
                hit_p=(1+h)/(1+len(shifts)), advantage_p=(1+v)/(1+len(shifts)))


def holm(rows, metric):
    high = 0.
    for i, row in enumerate(sorted(rows, key=lambda x: x[metric+'_p'])):
        high = min(1., max(high, (len(rows)-i)*row[metric+'_p']))
        row[metric+'_holm'] = high


def trailing(prices, reset_at_execution=True):
    # Start on first historical row, not first forecast. Signals are traded
    # one close later in both variants; only the extreme reset date changes.
    target = BTC
    pivot = prices[0]
    signals = []
    reset = False
    for x in prices:
        if reset:
            pivot = x
            reset = False
        if target == BTC:
            pivot = max(pivot, x)
            change = x <= .80 * pivot
        else:
            pivot = min(pivot, x)
            change = x >= 1.20 * pivot
        if change:
            target = 1 - target
            reset = reset_at_execution
            pivot = x
        signals.append(target)
    return np.array(signals)


def crude(p, start, gross):
    out = np.zeros(len(p), dtype=bool)
    for t in pd.to_datetime(['2012-11-28','2016-07-09','2020-05-11','2024-04-20']):
        out |= (p.index >= t+pd.DateOffset(months=18)) & (p.index < t+pd.DateOffset(months=30))
    mean = p.BTC.rolling(200).mean()
    assert mean.iloc[start:].notna().all()
    strategies = {'halving':np.where(out, MSCI, BTC),
                  'mean200':np.where(p.BTC > mean, BTC, MSCI),
                  'trailing20_execution':trailing(p.BTC.values),
                  'trailing20_signal':trailing(p.BTC.values, False)}
    return {k:account(v[start:], gross) for k,v in strategies.items()}


def random_trials(gross, hold):
    rng = np.random.Generator(np.random.PCG64(SEED))
    a = rng.integers(3, size=SIMS)
    wealth = START * NET[a]
    unchanged_btc = a == BTC
    for i, ratios in enumerate(gross):
        if i:
            switch = rng.random(SIMS) < 1 / 252
            old = a[switch]
            new = (old + rng.integers(1, 3, size=len(old))) % 3
            wealth[switch] *= NET[old] * NET[new]
            a[switch] = new
            unchanged_btc[switch] = False
        wealth *= ratios[a]
    # Check exact ties are not counted as beating buy-and-hold.
    assert np.all(wealth[unchanged_btc] == hold)
    def result(mask):
        return {'count':int(mask.sum()), 'share':float(mask.mean())}
    return dict(generator='PCG64', seed=SEED, n=SIMS, above_held_BTC=result(wealth > hold),
                ge_1896251=result(wealth >= 1896251), ge_3828587=result(wealth >= 3828587))


def main():
    p = load('prices.csv')[ASSETS]
    f = load('forecasts.csv')
    start = p.index.get_loc(f.index[0])
    assert (p.values > 0).all() and p.index[start:].equals(f.index)
    assert str(f.index[0].date()) == '2019-12-31' and str(f.index[1].date()) == '2020-01-02'
    assert str(f.index[-1].date()) == '2026-12-23'
    names = list(dict.fromkeys(c.rsplit('|',1)[0] for c in f))
    assert len(names) == 8 and f.shape[1] == 16
    prices = p.values[start:]
    gross = prices[2:] / prices[1:-1]
    deadline = f.index + pd.Timedelta(days=30)
    valid = deadline[deadline <= p.index[-1]]
    n = len(valid)
    end = f.index.searchsorted(valid, side='right') - 1
    assert np.all(f.index[end] <= valid) and np.all(end > np.arange(n))
    r = prices[end] / prices[:n] - 1
    right = np.array([BILL if max(b,m)<0 else decision(b,m,NONE) for b,m,z in r])
    excess = 100 * (r - r.mean(axis=1, keepdims=True))
    dt = lambda t: str(t.date())
    meta = dict(first_call=dt(f.index[0]), first_entry=dt(f.index[1]), last_traded_call=dt(f.index[-3]),
                last_close=dt(f.index[-1]), holdings=len(gross), last_scored_call=dt(f.index[n-1]),
                T=n, offsets=[21,n-21], rotations=n-41,
                versions=dict(python=sys.version.split()[0], numpy=np.__version__, pandas=pd.__version__))
    rates = {k:dict(days=int(np.sum(right==i)), share=float(np.mean(right==i))) for i,k in enumerate(LABELS)}
    held = {k:account(np.full(len(gross), i), gross) for i,k in enumerate(ASSETS[:2])}
    for i,k in enumerate(held):
        assert np.isclose(held[k]['end_value'], START*NET[i]*prices[-1,i]/prices[1,i], rtol=1e-12)
    models = {}
    for k in names:
        c = calls_for(f[[k+'|bitcoin',k+'|shares']].values)
        models[k] = account(c, gross) | score(c, right, excess)
    for metric in ('hit','advantage'):
        holm(models.values(), metric)
    data = dict(sample=meta, models=models, held=held, right_calls=rates, always_BTC_hit_rate=rates['BTC']['share'],
                crude=crude(p,start,gross), random=random_trials(gross,held['BTC']['end_value']))
    print(json.dumps(data, indent=2, allow_nan=False))
    # Keep the full set of realized simple returns and labels for date audits.
    data['realized_30d'] = {dt(f.index[i]):dict(end=dt(f.index[j]), right=LABELS[right[i]],
                             **dict(zip(ASSETS,r[i].tolist()))) for i,j in enumerate(end)}
    (ROOT/'recalc.json').write_text(json.dumps(data, indent=2, allow_nan=False)+'\n')


if __name__ == '__main__':
    main()
