"""Round 14 research-only cutoff calibration. Usage: calibrate14.py INPUT_ROOT OUTPUT."""
from copy import deepcopy
from datetime import date, timedelta
from hashlib import sha256
import json
from math import fsum, log
from pathlib import Path
from statistics import quantiles
import sys

CUTOFF = '2026-02-17T23:59:59Z'
FILES = ('data/etf-and-cme-flows-2024-20260217.json',
         'data/btc-spot-and-ai-index-daily-2023-20260217.json',
         'data/public-miners-filings-2023-20260217.json',
         'configuration/ex-ante-bitcoin-20260217.json')


def write(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')


def fit(points, sign):
    xs = [max(0., sign * r) for r, _ in points]
    ys = [max(0., sign * flow) for _, flow in points]
    xx = fsum(x*x for x in xs)
    xy = fsum(x*y for x, y in zip(xs, ys, strict=True))
    return dict(n_nonzero_x=sum(x > 0 for x in xs), xx=xx, xy=xy, slope=max(0., xy/xx))


def calibrate(root, out):
    raw = {f: (root/f).read_bytes() for f in FILES}
    funds, spot, miners, scenario = map(json.loads, raw.values())
    for table in (funds, spot, miners):
        if table['cutoff_utc'] != CUTOFF:
            raise ValueError('wrong vintage')
    closes = {date.fromisoformat(x['date_utc']): x['btc_close_usd']
              for x in spot['daily_observations'] if x['as_of_utc'] <= CUTOFF}
    etf = scenario['engine5_liquidity_cascade']
    window = timedelta(days=etf['etf_momentum_window_days'])
    assert window.days > 0 and not window.seconds and not window.microseconds
    prior = None
    missing = 0
    points = []
    dates = []
    for row in funds['daily_flows']:
        assert row['as_of_utc'] <= CUTOFF
        if not row['nyse_market_open']:
            continue
        d = date.fromisoformat(row['date_utc'])
        if d >= date(2024, 1, 11):
            if prior is None:
                missing += 1
            else:
                end = d - timedelta(days=1)
                points.append((log(closes[end]/closes[end-window]), row['etf_net_flow_btc']/prior))
                dates.append(d.isoformat())
        prior = row['estimated_etf_total_aum_btc']
    inflow, outflow = fit(points, 1), fit(points, -1)
    tariff = 'power_tariff_usd_per_mwh'
    filings = [f for f in miners['filings'] if f['as_of_utc'] <= CUTOFF]
    costs = [f[tariff] for f in filings if f[tariff] is not None]
    cohorts = scenario['engine2_miners']['cohorts']
    # See DEVIATIONS.md: this is not a filing estimate when the disclosure set is empty.
    source = 'filings' if costs else 'exploratory scenario tariff proxy: no disclosed costs'
    quartiles = quantiles(costs or [c[tariff] for c in cohorts], n=4, method='inclusive')
    q1, q2, q3 = quartiles
    fraction = min(.85, max(.05, (q3-q1)/(2*q2)))
    widths = {c['cohort_id']: c[tariff]*fraction for c in cohorts}
    params = dict(etf_inflow_return_sensitivity=inflow['slope'],
                  etf_outflow_return_sensitivity=outflow['slope'],
                  etf_max_aum_btc=2*etf['etf_initial_aum_btc'], etf_proportional_outflow_mode=True)
    out.mkdir(parents=True, exist_ok=True)
    write(out/'calib14.json', dict(cutoff=CUTOFF, sha256={k: sha256(v).hexdigest() for k,v in raw.items()},
          etf=dict(n=len(points), missing_prior_aum=missing, first=dates[0], last=dates[-1],
                   window_days=window.days, inflow=inflow, outflow=outflow, parameters=params),
          miner=dict(filings=len(filings), observed_costs=len(costs), source=source,
                     quartiles=quartiles, fraction=fraction, widths=widths)))
    for cell in ('etf-only', 'miner-only', 'both'):
        cfg = deepcopy(scenario)
        if cell != 'miner-only':
            cfg['engine5_liquidity_cascade'].update(params)
        if cell != 'etf-only':
            for cohort in cfg['engine2_miners']['cohorts']:
                cohort['power_tariff_half_width_usd_per_mwh'] = widths[cohort['cohort_id']]
        write(out/f'scenario-{cell}.json', cfg)


if __name__ == '__main__':
    calibrate(*map(Path, sys.argv[1:]))
