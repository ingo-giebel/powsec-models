"""Round 14: fixed-origin unconditional forecasts. No simulation on import.

The CLI does not publish per-day ETF holdings. A read-only adapter to the same
release library samples committed state and checks each path against the CLI.
No observed holdout value enters the simulation, including AI returns.
"""
import csv
import gzip
import hashlib
import json
import math
import random
import shutil
import statistics
import subprocess
from datetime import datetime, timedelta, UTC
from decimal import Decimal
from pathlib import Path

START = datetime(2026, 12, 7, tzinfo=UTC)
DATES = [(START + timedelta(days=i)).date().isoformat() for i in range(18)]
INDEX = 'd5492ccd60651c926bf8abdc55d9608bbf516396586fe60087fae61ef2ed6c1f'
N = 10000
E5 = 'engine5_liquidity_cascade'
BASE = 'configuration/ex-ante-bitcoin-20260217.json'
R2 = 'data/empirical-m3-eval-20261206-r2-manifest.json'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + '\n')


def origin(repo):
    data = {}
    for src in read(repo / R2)['sources']:
        p = repo / src['path']
        require(sha(p) == src['sha256'], src['path'])
        doc = read(p)
        if 'daily_mnav' in doc:
            data['corporate_filings'] = doc['filings']
        data.update(doc)
    chain = data['daily_chain_stats'][-1]
    spot = data['daily_observations'][-1]
    epoch = data['epochs'][-1]
    require(chain['date_utc'] == spot['date_utc'] == '2026-12-06', 'origin')
    require(not epoch['is_complete_epoch'] and epoch['end_height'] == 979085, 'wrong epoch')
    return dict(chain=chain, spot=spot['btc_close_usd'], epoch=epoch,
                prior_duration=data['epochs'][-2]['realized_duration_seconds'],
                flow=next(x for x in reversed(data['daily_flows']) if x['nyse_market_open']),
                mnav=next(x for x in reversed(data['daily_mnav']) if x['equity_market_open']),
                filings=sorted(data['corporate_filings'], key=lambda x:x['as_of_utc']))


def observations(folder, state):
    require(sha(folder / 'sources.json') == INDEX, 'source index changed')
    for name, item in read(folder / 'sources.json')['files'].items():
        require(sha(folder / name) == item['sha256'], name)
    spot = {row[0]: row[4] for row in read(folder / 'coinbase.json')}
    check = {int(r['timestamp']): float(r['close']) for r in read(folder / 'bitstamp.json')['data']['ohlc']}
    flows = {}
    with (folder / 'farside-usdm.csv').open() as f:
        for date, *funds, total in list(csv.reader(f))[1:]:
            require(len(funds) == 12 and sum(map(Decimal, funds)) == Decimal(total), date)
            flows[date] = float(total) * 1e6
    require(list(flows) == [d for d in DATES if datetime.fromisoformat(d).weekday() < 5], 'ETF coverage')
    current, last = read(folder / 'boundary.json')[:2]
    epoch = state['epoch']
    require(current['height'] == last['height'] + 1 == epoch['start_height'] + 2016 and
            current['previousblockhash'] == last['id'] and last['bits'] == int(epoch['nbits'], 16), 'retarget')
    require(read(folder / 'mempool.json')['difficulty'][-1]['height'] == current['height'], 'difficulty')
    prev = int(datetime.fromisoformat(epoch['prev_epoch_end_header_utc']).timestamp())
    duration = last['timestamp'] - prev
    rows = []
    cumulative = 0.0
    height = epoch['end_height']
    for i in range(-1, 18):
        ts = int(START.timestamp()) + 86400 * i
        end = read(folder / f'height-{ts+86399}.json')
        require(ts <= datetime.fromisoformat(end['timestamp']).timestamp() < ts + 86400, 'header timestamp')
        require(abs(check[ts] / spot[ts] - 1) < .01, 'cross-venue close discrepancy')
        if i < 0:
            require(end['height'] == height and end['hash'] == epoch['end_block_hash'] and
                    spot[ts] == state['spot'], 'M3 boundary mismatch')
            continue
        d = DATES[i]
        final = end['height']
        require(height < final < current['height'] + 2016, 'invalid height')
        cross = folder / ('blockchair_bitcoin_blocks_' + d.replace('-', '') + '.tsv.gz')
        if cross.exists():
            with gzip.open(cross, 'rt') as f:
                ids = sorted(int(r['id']) for r in csv.DictReader(f, delimiter='\t'))
                require(ids == list(range(height + 1, final + 1)), 'Blockchair mismatch')
        old = max(0, min(final, last['height']) - height)
        new = final - height - old
        ehs = (old * last['difficulty'] + new * current['difficulty']) * 2**32 / 86400 / 1e18
        if d in flows:
            cumulative += flows[d] / spot[ts]
        rows.append(dict(date=d, spot_usd=spot[ts], height=final, blocks=final-height,
                         difficulty=(current if new else last)['difficulty'], hashrate_ehs=ehs,
                         etf_usd=flows.get(d), etf_cumulative_btc=cumulative if d in flows else None))
        height = final
    require(height >= current['height'], 'no retarget')
    return rows, duration


def initialize(s, state, both):
    """Change empirical initial conditions, never the fitted slopes or tariff bands."""
    s['description'] = 'Unconditional 18-day holdout from the December 6 UTC close.'
    s['simulation'].update(horizon_days=18.0, monte_carlo_paths=N)
    require(s['simulation']['time_step_hours'] == 1, 'hourly paths required')
    e, day, flow = state['epoch'], state['chain'], state['flow']
    elapsed = (START - datetime.fromisoformat(e['prev_epoch_end_header_utc'])).total_seconds()
    s['engine1_daa'].update(initial_difficulty=e['difficulty'], initial_intra_epoch_blocks=e['observed_blocks'],
                            initial_epoch_elapsed_seconds=elapsed,
                            initial_equilibrium_hashrate_ehs=e['implied_equilibrium_hashrate_ehs'])
    fleet = s['engine2_miners']['cohorts']
    ratio = day['estimated_active_hashrate_ehs'] / sum(x['installed_hashrate_ehs'] * x['initial_active_fraction'] for x in fleet)
    for x in fleet:
        x['initial_active_fraction'] *= ratio
    s['engine4_fee_thermostat'].update(initial_clearing_fee_sat_per_vb=day['median_feerate_sat_per_vb'],
        initial_expected_total_fee_btc_per_block=day['total_fee_btc'] / day['blocks_mined'],
        initial_expected_inscription_fee_btc_per_block=day['inscription_fee_btc'] / day['blocks_mined'])
    liq = s[E5]
    liq.update(initial_btc_price_usd=state['spot'], etf_initial_aum_btc=flow['estimated_etf_total_aum_btc'],
               basis_initial_stock_btc=flow['cme_open_interest_btc'], initial_futures_basis_annual_pct=flow['cme_annualized_basis_pct'])
    if both:
        require(liq['etf_proportional_outflow_mode'], 'missing repair')
        liq['etf_max_aum_btc'] = 2 * liq['etf_initial_aum_btc']
    corp = liq['corporate_treasuries'][0]
    corp['initial_mnav_multiple'] = state['mnav']['gross_mnav_multiple']
    for k in ('btc_holdings', 'cost_basis_usd_per_btc', 'convertible_debt_usd', 'secured_debt_usd', 'corporate_cash_usd'):
        field = 'initial_' + k if k == 'corporate_cash_usd' else k
        corp[field] = next(x[k] for x in reversed(state['filings']) if x['entity_id'] == corp['entity_id'] and x[k] is not None)
    return s


ADAPTER = r'''
#![forbid(unsafe_code)]
use powsec_core::dataset::DatasetVerificationPolicy;
use powsec_core::scenario::{ScenarioLoaderPolicy,load_verified_scenario_file};
use powsec_core::orchestrator::{CoupledPathState,ConservationTolerancePolicy,advance_coupled_step};
use std::{io::{self,Write}, path::Path};
fn main() -> Result<(),Box<dyn std::error::Error>> {
    let loader = ScenarioLoaderPolicy {
        schema_rel_path: "configuration/scenario.schema.json".into(),
        dataset_policy: DatasetVerificationPolicy { max_json_depth:32, signaling_share_abs_tol:1e-6 }
    };
    let file = std::env::args().nth(1).ok_or("missing scenario")?;
    let v = load_verified_scenario_file(Path::new("."), &file, &loader)?;
    let c = &v.config;
    let tol = ConservationTolerancePolicy { btc_abs_tol:1e-9, btc_rel_tol:1e-12, usd_abs_tol:1e-4, usd_rel_tol:1e-12 };
    let mut out = io::BufWriter::new(io::stdout().lock());
    for i in 0..c.simulation.monte_carlo_paths {
        let mut s = CoupledPathState::from_scenario(c)?;
        let mut first = None;
        for j in 0..c.simulation.total_steps {
            let report = advance_coupled_step(c, &mut s, u64::from(i), j, &tol)?;
            for e in &report.stage1_engine1.retargets { first.get_or_insert(e.realized_epoch_seconds); }
            if j % 24 == 23 {
                writeln!(out,"{},{},{},{},{},{}",i, j/24, s.engine5.spot_btc_price_usd,
                    s.engine2_settlement.total_active_hashrate_ehs(), s.engine5.etf_aum_btc, first.unwrap_or(0.0))?;
            }
        }
    }
    out.flush()?;
    Ok(())
}
'''


def compiler(release):
    # Cargo layouts before and after the per-package artifact-directory change.
    libs = list(release.rglob('*.rlib'))
    core = max((p for p in libs if p.name.startswith('libpowsec_core-')), key=lambda p:p.stat().st_mtime_ns)
    args = ['rustc', '--edition=2024', '-O', '--crate-name', 'snapshots', '--extern', f'powsec_core={core}']
    for dep in sorted({p.parent for p in libs}):
        args.extend(['-L', f'dependency={dep}'])
    return args


def stage(repo, target, manifest):
    paths = ['configuration/cli-runtime-policy.json', 'configuration/cli-runtime-policy.schema.json',
             'configuration/scenario.schema.json', manifest]
    paths.extend(x['path'] for x in read(repo / manifest)['sources'])
    paths.extend(str(p.relative_to(repo)) for p in (repo / 'data').glob('*.schema.json'))
    for rel in paths:
        require(not Path(rel).is_absolute() and '..' not in Path(rel).parts, 'non-relative input')
        (target / rel).parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(repo / rel, target / rel)


def forecast(target, cli, label, scenario):
    file = f'configuration/{label}.json'
    dump(target / file, scenario)
    receipt = target / f'{label}-receipt.json'
    with receipt.open('wb') as f:
        subprocess.run([cli, 'simulate', '--scenario', file, '--paths', str(N), '--include-paths'],
                       cwd=target, stdout=f, check=True)
    paths = read(receipt)['paths']
    require(len(paths) == N, 'CLI path count')
    snapshots = target / f'{label}-daily.csv'
    with snapshots.open('wb') as f:
        subprocess.run([target / 'snapshots', file], cwd=target, stdout=f, check=True)
    daily = [[[], [], []] for _ in DATES]
    epochs = []
    aum = scenario[E5]['etf_initial_aum_btc']
    with snapshots.open() as f:
        for k, row in enumerate(csv.reader(f), 1):
            i, j = map(int, row[:2])
            require((i,j) == divmod(k - 1, 18), 'day index')
            spot, hr, etf, first = map(float, row[2:])
            for col, value in zip(daily[j], (spot, hr, etf - aum), strict=True):
                require(math.isfinite(value), 'nonfinite state')
                col.append(value)
            if j == 17:
                p = paths[i]
                require(p['path_index'] == i and p['steps_executed'] == 432 and
                        p['terminal_spot_btc_price_usd'] == spot and p['terminal_active_hashrate_ehs'] == hr and
                        (p['completed_epochs_count'] > 0) == (first > 0), 'CLI / adapter divergence')
                if first:
                    epochs.append(first)
    require(len(daily[-1][0]) == N, 'snapshot count')
    medians = [dict(zip(('spot_usd','hashrate_ehs','etf_cumulative_btc'), map(statistics.median, day))) for day in daily]
    return dict(daily=medians, first_duration_seconds=statistics.median(epochs) if epochs else None,
                first_completed_paths=len(epochs), scenario_sha256=sha(target / file),
                receipt_sha256=sha(receipt), daily_sha256=sha(snapshots))


def paired_p(diff):
    """One-sided H1: both has lower MSE. Short-window exploratory diagnostic."""
    n = len(diff)
    if n < 12:
        return None
    rng = random.Random(20261206)
    mean = statistics.fmean(diff)
    centered = [x - mean for x in diff]
    hits = 0
    for _ in range(9999):
        indices = [(i + j) % n for i in rng.choices(range(n), k=math.ceil(n / 3)) for j in range(3)]
        hits += statistics.fmean(centered[i] for i in indices[:n]) <= mean
    return (hits + 1) / 10000


def score(truth, base, both, persistence):
    errors = {}
    for key, values in [('baseline', base), ('both', both), ('persistence', [persistence] * len(truth))]:
        if None not in values:
            errors[key] = [(x-y)**2 for x, y in zip(values, truth, strict=True)]
    rmse = {k:math.sqrt(statistics.fmean(v)) for k, v in errors.items()}
    result = dict(n=len(truth), persistence_value=persistence, rmse=rmse)
    for k in ('baseline', 'persistence'):
        if 'both' in errors and k in errors:
            delta = [x-y for x, y in zip(errors['both'], errors[k], strict=True)]
            result['both_vs_' + k] = dict(strictly_lower=rmse['both'] < rmse[k],
                ratio=rmse['both']/rmse[k] if rmse[k] else None, paired_bootstrap_p=paired_p(delta))
    return result


def run(repo: Path, out: Path):
    """Write holdout14.json and holdout/ receipts; return the JSON payload."""
    repo, out = repo.resolve(), out.resolve()
    target = out / 'holdout'
    require(not target.resolve().is_relative_to(repo), 'outputs must be outside repository')
    target.mkdir(exist_ok=True)
    release = repo / 'programs/rust/target/release'
    cli = release / 'powsec-cli'
    state = origin(repo)
    rows, duration = observations(out / 'observations', state)
    base, both = read(repo / BASE), read(out / 'scenario-both.json')
    require(base['simulation']['seed_hex'] == both['simulation']['seed_hex'], 'unpaired seeds')
    stage(repo, target, base['simulation']['dataset_manifest_path'])
    subprocess.run(compiler(release) + ['-o', 'snapshots', '-'], cwd=target, input=ADAPTER.encode(), check=True)
    models = {k:forecast(target, cli, k, initialize(s, state, k == 'both'))
              for k, s in [('baseline', base), ('both', both)]}
    scores = {}
    for name, persistence in [('spot_usd', state['spot']), ('hashrate_ehs', state['chain']['estimated_active_hashrate_ehs']),
                              ('etf_cumulative_btc', 0.0)]:
        idx = [i for i, d in enumerate(rows) if d[name] is not None]
        scores[name] = score([rows[i][name] for i in idx],
                             [models['baseline']['daily'][i][name] for i in idx],
                             [models['both']['daily'][i][name] for i in idx], persistence)
    scores['first_epoch_duration_seconds'] = score([duration], [models['baseline']['first_duration_seconds']],
        [models['both']['first_duration_seconds']], state['prior_duration'])
    report = dict(origin='2026-12-06T23:59:59Z', paths_per_arm=N, observations=rows,
                  first_epoch_duration_seconds=duration, forecasts=models, scores=scores,
                  provenance=dict(raw_index='observations/sources.json', raw_index_sha256=INDEX,
                      m3_manifest=R2, m3_sha256=sha(repo / R2), baseline_sha256=sha(repo / BASE),
                      both_sha256=sha(out / 'scenario-both.json'), cli_sha256=sha(cli),
                      module_sha256=sha(Path(__file__)),
                      daily_csv_columns=['path_index','day_index_zero_based','spot_usd','hashrate_ehs',
                                         'etf_aum_btc','first_epoch_seconds_zero_if_pending']),
                  methods=[
        'Same February seed and parameters; unconditional hourly simulation, not AI-conditioned. CLI path summaries checked against day-end snapshots from the same release core. Median across paths at each UTC close; RMSE over paired observations. Strict lower is a win, per channel only.',
        'M3 r2 state: final spot, difficulty, blocks and elapsed time since previous epoch end to forecast origin, last-day per-block fees and median fee rate. Active fractions scaled pro rata to last daily hash estimate; installed capacity fixed.',
        'Last open session (Dec 4) ETF AUM, basis, CME open interest proxy and gross mNAV. Last available filing per corporate quantity. Repaired capacity remains twice February AUM. Miner widths use exploratory pre-cutoff scenario tariffs: no disclosed power costs in frozen filings. No fitted coefficient refit.',
        'Partial state reset: unmapped miner finances, pool/governance, backlog, OTC and other latent state remain at configuration defaults. Momentum/volatility buffers cold-start. No future inputs.',
        'No direct custody observations. Session-only cumulative signed Farside USD totals / same-date UTC Coinbase closes, versus median ETF AUM change from origin, including intervening simulated weekends. No-change means zero cumulative flow.',
        'Daily estimated EH/s = sum over day of difficulty * 2^32 / 86400 / 1e18, split by retarget height; UTC day-end mempool timestamp lookups rather than full header replay. No direct physical hashrate data.',
        'One epoch ending in window: full prior-end to current-end duration by block header, not 2015-interval retarget timespan. Median conditional on first completion within window; coverage reported. Persistence = last fully completed duration at origin.',
        'Exploratory one-sided paired circular block bootstrap on centered squared-loss differences (both minus comparator), block length 3, 9999 draws, seed 20261206, plus-one p; withheld below 12 observations. Very low power, serial dependence and cumulative/nonstationary losses limit interpretation; no multi-test correction.'
    ])
    dump(out / 'holdout14.json', report)
    return report
