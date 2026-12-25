"""Usage: python3.14 -B code/eval14.py REPO hindcast|holdout. Run after sealing code."""
import csv
from hashlib import sha256
import json
from math import fsum, sqrt
from pathlib import Path
from shutil import copytree, copyfile
from statistics import fmean
import subprocess
import sys
from tempfile import TemporaryDirectory

OUT = Path(__file__).resolve().parents[1]
CUT = '2026-02-17'
BASE = 'configuration/ex-ante-bitcoin-20260217.json'
CELLS = [('baseline', 1024), ('etf-only', 1024), ('miner-only', 1024), ('both', 1024), ('both', 10000)]


def load(p):
    return json.loads(p.read_bytes())


def metrics(repo, folder):
    """Independent standard-library transcription of benchmark_rows, including matched bins."""
    manifest = load(folder/'backtest-manifest.json')
    for artifact in manifest['artifacts']:
        assert sha256((folder/artifact['file']).read_bytes()).hexdigest() == artifact['sha256']
    rows = load(folder/'table3-scorecard.json')['rows']
    daily = list(csv.DictReader((folder/'hindcast-daily-summary.csv').read_text().splitlines()))
    assert len(daily) == 292 and daily[0]['date_utc'] == '2026-02-18' and daily[-1]['date_utc'] == '2026-12-06'
    results = {}

    def table(name):
        return load(repo/'data'/f'{name}.json')

    def series(data, key):
        return [float(d[key]) for d in data]

    def sessions(data, key):
        valid = [d for d in data if d[key] is not None]
        return (series([d for d in valid if d['date_utc'] > CUT], key),
                next(d[key] for d in valid if d['date_utc'] == CUT))

    def row(label, score, values, base=0., weights=None):
        if weights is None:
            weights = [1]*len(values)
        error = sqrt(fsum(w*(x-base)**2 for w,x in zip(weights,values,strict=True))/fsum(weights))
        results[label] = dict(n=len(values), model=score, benchmark=error, ratio=score/error,
                              beat=score < error, tie=score == error)

    def score(group, field):
        return rows[group][field]['scores']['rmse']

    network = table('btc-consensus-epochs-2023-2026')
    chain = network['daily_chain_stats']
    cut = next(d for d in chain if d['date_utc'] == CUT)
    after = [d for d in chain if d['date_utc'] > CUT]
    prices = table('btc-spot-and-ai-index-daily-2023-2026-r2')['daily_observations']
    funds = table('etf-and-cme-flows-2024-2026')['daily_flows']
    equities = table('public-miners-filings-2023-2026-r2')['daily_equity_returns']
    flow, _ = sessions(funds, 'etf_net_flow_btc')

    def group_returns(tickers):
        columns = [sessions([d for d in equities if d['ticker'] == t], 'equity_log_return')[0] for t in tickers]
        return [fmean(xs) for xs in zip(*columns, strict=True)]

    ai = group_returns(['CIFR', 'CORZ', 'HUT', 'IREN', 'WULF'])
    pure = group_returns(['BITF', 'CLSK', 'MARA', 'RIOT'])
    spread = [x-y for x,y in zip(ai, pure, strict=True)]
    epoch = rows['row3_epoch_duration']
    durations = [e['realized_duration_seconds'] for e in network['epochs']
                 if epoch['first_post_cutoff_epoch_index'] <= e['epoch_index'] <= epoch['last_completed_epoch_index']]
    n = epoch['v2_epoch_duration_seconds']['evaluated_pairs']
    row('R1 spot', score('row1_spot_btc','v2_spot_btc_close_usd'), series(daily,'realized_spot_btc_usd'),
        sessions(prices,'btc_close_usd')[1])
    row('R2 hashrate', score('row2_hashrate_and_difficulty','v2_daily_active_hashrate_ehs'),
        series(daily,'realized_hashrate_ehs'), cut['estimated_active_hashrate_ehs'])
    row('R2 difficulty', score('row2_hashrate_and_difficulty','v2_daily_difficulty_close'),
        series(daily,'realized_difficulty'), cut['difficulty_close'])
    row('R3 epoch seconds', score('row3_epoch_duration','v2_epoch_duration_seconds'), durations[:n], 14*86400)
    row('R4 fee rate', score('row4_fee_and_feerate','v2_clearing_fee_sat_per_vb'),
        series(after,'median_feerate_sat_per_vb'),cut['median_feerate_sat_per_vb'])
    row('R4 data share', score('row4_fee_and_feerate','v2_inscription_fee_share'),
        series(after,'inscription_fee_share'),cut['inscription_fee_share'])
    row('R5 spread', score('row5_ai_equity_spread','v2_equity_spread_log_return'),spread)
    row('R6 positive', score('row6_spot_etf_redemption','v2_positive_part_redemption_btc'),[max(0.,-x) for x in flow])
    row('R6 signed', score('row6_spot_etf_redemption','v2_signed_net_outflow_btc'),[-x for x in flow])
    row('R7 basis', score('row7_cme_basis_and_unwind','v2_cme_annualized_basis_pct'),*sessions(funds,'cme_annualized_basis_pct'))
    row('R8 mNAV', rows['row8_corporate_treasury']['daily_gross_mnav'][0]['gross_mnav']['scores']['rmse'],
        *sessions(table('corporate-treasuries-mnav-2023-2026')['daily_mnav'],'gross_mnav_multiple'))
    curve = rows['row9_binned_difficulty_curve']['v2_hindcast_vs_realized']
    bins = curve['matched_bins']
    trailing = fmean(series([d for d in chain if d['date_utc'] <= CUT][-365:],'difficulty_close'))/cut['difficulty_close']
    for label, base in [('last',1.),('prior year',trailing)]:
        row(f'R9 {label} equal',curve['equal_bin_rmse'],series(bins,'reference_mean'),base)
        row(f'R9 {label} days',curve['reference_weighted_rmse'],series(bins,'reference_mean'),base,series(bins,'reference_count'))
    assert len(results) == 15
    summary = manifest['headline_summary']
    initial = load(repo/BASE)
    a0 = initial['engine5_liquidity_cascade']['etf_initial_aum_btc']
    h0 = fsum(c['installed_hashrate_ehs']*c['initial_active_fraction'] for c in initial['engine2_miners']['cohorts'])
    a = summary['terminal_median_etf_aum_btc']
    h = min(series(daily,'hc_hr_q50'))
    wins = sum(r['beat'] for r in results.values())
    ties = sum(r['tie'] for r in results.values())
    return dict(paths=summary['hindcast_paths'], terminal_median_aum_btc=a, initial_aum_btc=a0,
                etf_fraction=a/a0, etf_pass=a>a0/2, minimum_median_ehs=h, initial_ehs=h0,
                hashrate_fraction=h/h0, miner_pass=h>h0/2, wins=wins, ties=ties,
                losses=len(results)-wins-ties, rows=results)


def hindcast(repo):
    cli = repo/'programs/rust/target/release/powsec-cli'
    cells = {}
    with TemporaryDirectory(dir=OUT) as tmp:
        stage = Path(tmp)
        for name in ('configuration','data','legacy'):
            copytree(repo/name,stage/name)
        # Only relax resource ceilings; keep original seed, scoring and 64 paths per ablation coalition.
        policy_path = stage/'configuration/backtest-policy.json'
        policy = load(policy_path)
        policy['hindcast'].update(max_retained_path_day_records=2920000, max_workspace_bytes=8589934592)
        policy_path.write_text(json.dumps(policy, indent=2)+'\n')
        copyfile(policy_path, OUT/'policy14.json')
        for cell, paths in CELLS:
            key = f'{cell}-{paths}'
            folder = OUT/'runs'/key
            folder.parent.mkdir(exist_ok=True)
            scenario = BASE
            if cell != 'baseline':
                scenario = f'configuration/scenario-{cell}.json'
                copyfile(OUT/f'scenario-{cell}.json', stage/scenario)
            print('diagnostic', key, flush=True)
            if not (folder/'backtest-manifest.json').exists():
                with (OUT/'logs'/f'{key}.log').open('w') as log:
                    subprocess.run([cli,'backtest','--repo-root',stage,'--scenario',scenario,'--paths',str(paths),
                                    '--output-dir',folder], stdout=log, stderr=subprocess.STDOUT,check=True)
            result = metrics(repo,folder)
            assert result['paths'] == paths
            result['exploratory_tariff_proxy'] = cell in ('miner-only','both')
            cells[key] = result
            (OUT/'hindcast14.json').write_text(json.dumps(dict(window='2026-02-18..2026-12-06',
                label='conditioned diagnostic hindcast; no miner cost disclosures; see DEVIATIONS.md',
                cells=cells),allow_nan=False,indent=2)+'\n')


if __name__ == '__main__':
    root = Path(sys.argv[1]).resolve()
    if sys.argv[2] == 'hindcast':
        hindcast(root)
    elif sys.argv[2] == 'holdout':
        import holdout
        holdout.run(root, OUT)
    else:
        raise ValueError('select hindcast or holdout')
