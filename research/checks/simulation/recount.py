#!/usr/bin/env python3.14
"""recount.py: independent recount of the early-warning table (paper.qmd, sec-app-ews).

Written for the warning-recount lane. The repository is read only. Nothing here calls or
translates the project's Rust program; it is a second program built from the data files.

Stages
  text   : first result, built from the paper text and the policy file ONLY. Kept unchanged
           (frozen copy: recount-stage-text.py, output: first-result-output.txt).
  source : the same program after programs/rust/powsec-core/src/early_warning.rs was read.
           Every rule that the text does not state is marked Sn and cites the Rust line.

Usage: recount.py [--repo PATH] [--stage text|source] [--out FILE]
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import beta, spearmanr

DEFAULT_REPO = Path('../repository')
DAY_MS = 86_400_000


# ----------------------------------------------------------------------------- loading
def load(repo: Path) -> dict:
    policy = json.loads((repo / 'configuration/backtest-policy.json').read_text())
    scenario = json.loads((repo / 'configuration/ex-ante-bitcoin-20260217.json').read_text())
    chain = json.loads((repo / 'data/btc-consensus-epochs-2023-2026.json').read_text())
    spot = json.loads((repo / 'data/btc-spot-and-ai-index-daily-2023-2026-r2.json').read_text())
    flows = json.loads((repo / 'data/etf-and-cme-flows-2024-2026.json').read_text())
    mnav = json.loads((repo / 'data/corporate-treasuries-mnav-2023-2026.json').read_text())
    cftc = json.loads((repo / 'data/cftc-cot-releases-2023-2026.json').read_text())
    # price table before the correction (sensitivity run only)
    spot_old = json.loads((repo / 'data/btc-spot-and-ai-index-daily-2023-2026.json').read_text())
    return dict(policy=policy, scenario=scenario, chain=chain, spot=spot, spot_old=spot_old, flows=flows,
                mnav=mnav, cftc=cftc)


def git_state(repo: Path) -> str:
    """Commit and working-tree state of the files this program reads (git is used read only)."""
    import subprocess

    def run(*a: str) -> str:
        return subprocess.run(['git', '-C', str(repo), *a], capture_output=True, text=True).stdout.strip()

    dirty = run('status', '--porcelain', '--', 'paper/paper.qmd', 'configuration', 'data',
                'programs/rust/powsec-core/src/early_warning.rs')
    state = 'these paths unchanged in the working tree' if not dirty else f'UNCOMMITTED CHANGES: {dirty}'
    return f'HEAD {run("rev-parse", "--short", "HEAD")}, {state}'


def ts_ms(s: str) -> int:
    """RFC 3339 UTC stamp (fraction optional) -> milliseconds."""
    return pd.Timestamp(s).value // 1_000_000


def frames(data: dict, spot_key: str = 'spot') -> pd.DataFrame:
    """One day per row over the full history. spot_key selects the price table ('spot' = corrected r2 table)."""
    chain = pd.DataFrame(data['chain']['daily_chain_stats'])
    chain['date'] = pd.to_datetime(chain['date_utc'])
    spot = pd.DataFrame(data[spot_key]['daily_observations'])
    spot['date'] = pd.to_datetime(spot['date_utc'])
    flows = pd.DataFrame(data['flows']['daily_flows'])
    flows['date'] = pd.to_datetime(flows['date_utc'])
    mnav = pd.DataFrame(data['mnav']['daily_mnav'])
    mnav['date'] = pd.to_datetime(mnav['date_utc'])
    # full history first (lags need the days before the window)
    full = chain.merge(spot[['date', 'btc_close_usd', 'btc_log_return']], on='date', how='inner')
    full = full.merge(flows[['date', 'nyse_market_open', 'etf_net_flow_btc', 'cme_market_open',
                             'cme_observation_status', 'cme_annualized_basis_pct',
                             'cme_open_interest_btc']], on='date', how='left')
    full = full.merge(mnav[['date', 'equity_market_open', 'gross_mnav_multiple', 'net_ltv_ratio',
                            'disclosed_btc_sales_btc_per_day']], on='date', how='left')
    return full.sort_values('date').reset_index(drop=True)


# ----------------------------------------------------------------------------- statistics
def cp_ci(k: int, n: int, alpha: float = 0.05) -> tuple[float, float]:
    """Clopper-Pearson exact binomial interval."""
    if n == 0:
        return (math.nan, math.nan)
    lo = 0.0 if k == 0 else float(beta.ppf(alpha / 2, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(1 - alpha / 2, k + 1, n - k))
    return (lo, hi)


def scores(tp: int, fp: int, fn: int, tn: int) -> dict:
    n = tp + fp + fn + tn
    recall = tp / (tp + fn) if tp + fn else math.nan
    far = fp / (fp + tn) if fp + tn else math.nan
    return dict(n=n, tp=tp, fp=fp, fn=fn, tn=tn, recall=recall, recall_ci=cp_ci(tp, tp + fn),
                far=far, far_ci=cp_ci(fp, fp + tn),
                skill=(recall - far) if (tp + fn) and (fp + tn) else math.nan,
                precision=(tp / (tp + fp)) if tp + fp else math.nan)


def confusion(warn, event) -> tuple[int, int, int, int]:
    w = np.asarray(warn).astype(bool)
    e = np.asarray(event).astype(bool)
    return (int((w & e).sum()), int((w & ~e).sum()), int((~w & e).sum()), int((~w & ~e).sum()))


def _f3(x) -> str:
    return '  nan ' if (isinstance(x, float) and math.isnan(x)) else f'{x:6.3f}'


def fmt_row(name: str, s: dict, paper: str = '') -> str:
    line = (f'{name:<44} {s["tp"]:>3}/{s["fp"]:>3}/{s["fn"]:>3}/{s["tn"]:>3} (n={s["n"]:>3})  '
            f'recall {_f3(s["recall"])} [{s["recall_ci"][0]:.3f},{s["recall_ci"][1]:.3f}]  '
            f'FAR {_f3(s["far"])} [{s["far_ci"][0]:.3f},{s["far_ci"][1]:.3f}]  skill {_f3(s["skill"])}')
    if paper:
        line += f'   | paper: {paper}'
    return line


def forward_event(ev: np.ndarray, horizon: int) -> np.ndarray:
    """Event occurs at least once in t+1..t+horizon; -1 where the window is not complete."""
    n = len(ev)
    out = np.full(n, -1, dtype=int)
    for i in range(n):
        if i + horizon < n:
            out[i] = int(np.asarray(ev[i + 1:i + horizon + 1]).max())
    return out


def onset_lead(warn: np.ndarray, ev: np.ndarray, lookback: int, earliest: bool) -> tuple[int, int, list]:
    """Onset = event day that follows a non-event day. Look back `lookback` steps before it.
    earliest=True reports the lead of the first warning in the lookback, else of the nearest one."""
    ev = np.asarray(ev).astype(bool)
    warn = np.asarray(warn).astype(bool)
    hits, leads, verifiable = 0, [], 0
    for i in np.flatnonzero(ev):
        if i > 0 and ev[i - 1]:
            continue
        if i == 0:
            continue
        verifiable += 1
        w = np.flatnonzero(warn[max(0, i - lookback):i])
        if len(w):
            hits += 1
            leads.append(i - (max(0, i - lookback) + (w[0] if earliest else w[-1])))
    return hits, verifiable, leads


# ----------------------------------------------------------------------------- signals from the TEXT
def text_signals(full: pd.DataFrame, data: dict) -> pd.DataFrame:
    """Reading of paper.qmd sec-ews (line 672) and sec-app-ews (lines 863-896) and of the policy file.

    Every choice that the text leaves open is marked AMBIGUITY and the choice taken is named.
    Computed on the full history, then cut to the evaluation window.
    """
    ew = data['policy']['early_warning']
    sc = data['scenario']
    e5 = sc['engine5_liquidity_cascade']
    e1 = sc['engine1_daa']
    d = full.copy()

    # ---- event: BTC daily log return <= -0.04 (line 896; policy acute_btc_daily_drop_log_threshold)
    d['ret'] = np.log(d['btc_close_usd'] / d['btc_close_usd'].shift(1))  # own return from closes
    d['acute'] = (d['ret'] <= -ew['acute_btc_daily_drop_log_threshold']).astype(int)

    # ---- P1 hashprice screen (line 891; cutoff modes line 479; revenue per MWh line 483)
    tau0 = e1['target_block_seconds']
    sub = e1['block_subsidy_btc']
    d['h_eq'] = d['difficulty_close'] * 2**32 / (tau0 * 1e18)          # line 467
    d['fee_per_block'] = d['total_fee_btc'] / d['blocks_mined']        # AMBIGUITY: fee rule for the data is not stated; daily mean taken
    d['hashprice'] = 86400 / tau0 * (sub + d['fee_per_block']) * d['btc_close_usd'] / (d['h_eq'] * 1e3)  # USD per PH per day
    cutoff = {'avoided_tariff_only': lambda c: c['power_tariff_usd_per_mwh'],
              'additive_credit': lambda c: c['power_tariff_usd_per_mwh'] + c['curtailment_credit_usd_per_mwh'],
              'strike_replacement': lambda c: c['curtailment_credit_usd_per_mwh']}
    cohorts = sc['engine2_miners']['cohorts']
    total = sum(c['installed_hashrate_ehs'] for c in cohorts)          # AMBIGUITY: fleet 4 is off since Feb 17 but counted as installed
    subm = np.zeros(len(d))
    for c in cohorts:
        p = cutoff[c['curtailment_payoff_mode']](c)
        rev_mwh = d['hashprice'] / (24.0 * c['efficiency_j_per_th'] / 1000.0)
        subm += c['installed_hashrate_ehs'] * (p > rev_mwh).values
    d['submarginal_share'] = subm / total
    d['P1'] = (d['submarginal_share'] >= ew['min_sub_marginal_fleet_share_warning']).astype(int)

    # ---- P2 dilation screen (line 892): phi <= 0.90 or a halt
    d['phi'] = d['estimated_active_hashrate_ehs'] / d['h_eq']
    d['P2'] = ((d['phi'] <= ew['daily_phi_dilation_warning_threshold']) | (d['blocks_mined'] == 0)).astype(int)
    d['retreat'] = ((d['phi'] <= ew['hashrate_retreat_phi_threshold']) | (d['blocks_mined'] == 0)).astype(int)

    # ---- P3a ETF momentum warning (line 893): max(0, -ln(P_t / P_{t-10})) >= 0.05
    mom_days = int(e5['etf_momentum_window_days'])
    closes = d['btc_close_usd']
    d['mom'] = np.maximum(0.0, -np.log(closes / closes.shift(mom_days)))
    d['etf_warn'] = (d['mom'] >= ew['etf_negative_momentum_warning_threshold']).astype(int)

    # ---- P3b CME breach (line 894): basis below 4.5 % annualized
    obs = d['cme_observation_status'] == 'observed'
    d['basis_latest'] = d['cme_annualized_basis_pct'].where(obs).ffill()  # AMBIGUITY: last observed session carried to later days
    d['cme_warn'] = (d['basis_latest'] < e5['basis_hurdle_annual_pct']).astype(int)

    # ---- P3c treasury mNAV breach (lines 895-896; policy mnav_parity_warning_threshold = 1.0)
    d['mnav_latest'] = d['gross_mnav_multiple'].ffill()                # AMBIGUITY: 1.00 (policy) or 0.70 (table row) is not stated for the composite
    d['mnav_warn'] = (d['mnav_latest'] < ew['mnav_parity_warning_threshold']).astype(int)

    d['P3'] = ((d['etf_warn'] + d['cme_warn'] + d['mnav_warn']) > 0).astype(int)
    d['active'] = d['P1'] + d['P2'] + d['P3']
    d['composite'] = (d['active'] >= ew['composite_min_active_pillars_warning']).astype(int)
    return d


# ----------------------------------------------------------------------------- signals after reading the SOURCE
def source_signals(full: pd.DataFrame, data: dict) -> pd.DataFrame:
    """Text reading plus the rules that only the Rust source states (early_warning.rs line numbers)."""
    d = text_signals(full, data)
    ew = data['policy']['early_warning']
    e5 = data['scenario']['engine5_liquidity_cascade']
    # S1  early_warning.rs:5094-5095  the ETF warning (4122-4123) counts for the composite only on NYSE open sessions
    sess = d['nyse_market_open'].fillna(False).astype(bool)
    d['etf_session_warn'] = (d['etf_warn'] == 1) & sess
    # S2  early_warning.rs:4303, 4325, 5096  a CME breach exists only on an observed CME session; nothing is carried on
    obs = d['cme_observation_status'] == 'observed'
    d['cme_breach'] = obs & (d['cme_annualized_basis_pct'] < e5['basis_hurdle_annual_pct'])
    # S3  early_warning.rs:4615, 5022, 5097-5107  treasury breach = gross mNAV below the SCENARIO covenant
    #     threshold (0.70), not below the policy parity threshold (1.00; used only at 4621-4623 and 4791); only on a day with a value
    cov = e5['corporate_treasuries'][0]['covenant_mnav_threshold']
    d['mnav_breach'] = d['gross_mnav_multiple'] < cov
    d['P3s'] = (d['etf_session_warn'] | d['cme_breach'] | d['mnav_breach']).astype(int)
    d['composite_s'] = ((d['P1'] + d['P2'] + d['P3s']) >= ew['composite_min_active_pillars_warning']).astype(int)
    # S4  early_warning.rs:5112-5114  the event uses the table's own btc_log_return (6 decimals in the file)
    d['acute_s'] = (d['btc_log_return'] <= -ew['acute_btc_daily_drop_log_threshold']).astype(int)
    return d


def window(sig: pd.DataFrame, data: dict) -> pd.DataFrame:
    pol = data['policy']
    start, end = pol['hindcast_start_date_utc'], pol['hindcast_end_date_utc']
    return sig[(sig['date'] >= start) & (sig['date'] <= end)].copy().reset_index(drop=True)


# ----------------------------------------------------------------------------- epoch tests (pillar 2)
def epoch_tests(d: pd.DataFrame, data: dict) -> dict:
    pol = data['policy']
    ew = pol['early_warning']
    ep = pd.DataFrame(data['chain']['epochs'])
    ep = ep[ep['is_complete_epoch'].astype(bool)].copy()
    # S6  early_warning.rs:3753  complete epochs that close after the origin cutoff and by the evaluation cutoff
    ep['end_ms'] = ep['end_block_header_utc'].map(ts_ms)
    ep['start_ms'] = ep['start_block_header_utc'].map(ts_ms)
    ep['prev_end_ms'] = ep['prev_epoch_end_header_utc'].map(ts_ms)
    ep = ep[(ep['end_ms'] > ts_ms(pol['origin_cutoff_utc'])) & (ep['end_ms'] <= ts_ms(pol['evaluation_as_of_utc']))]
    nominal = 2016 * 600
    # daily warning 3703-3705; the release time of a daily chain record is its as_of stamp (day end); S6 3802 strict interval
    rel = d['as_of_utc'].map(ts_ms).to_numpy()
    raw_warn = ((d['phi'] <= ew['daily_phi_dilation_warning_threshold']) | d['phi'].isna()).to_numpy()
    rows, dil, down = [], [], []
    down_dates = set()
    for _, e in ep.iterrows():
        ratio = e['realized_duration_seconds'] / nominal
        # S7  early_warning.rs:3795-3796  next difficulty from the consensus retarget rule: the block time span
        #     of the epoch against the target; difficulty goes down when the epoch ran longer than the target
        timespan = (e['end_ms'] - e['start_ms']) / 1000.0
        factor = min(max(timespan / nominal, 0.25), 4.0)
        downward = factor > 1.0
        in_epoch = (rel > e['prev_end_ms']) & (rel < e['end_ms'])
        n_days = int(in_epoch.sum())
        w = in_epoch & raw_warn
        preceded = bool(w.any())
        lead = (e['end_ms'] - rel[w].min()) / 1000.0 / 86400.0 if preceded else None
        if downward:
            down_dates.add(e['end_block_header_utc'][:10])
        if n_days >= 1:
            dil.append((preceded, ratio >= ew['epoch_dilation_event_threshold']))
            down.append((preceded, downward))
        rows.append(dict(epoch=int(e['epoch_index']), end=e['end_block_header_utc'], ratio=ratio, downward=downward,
                         days=n_days, preceded=preceded, lead=lead))
    rt = pd.DataFrame(rows)
    dil = np.array(dil, dtype=bool)
    down = np.array(down, dtype=bool)
    phi = d['phi'].to_numpy()
    disc = np.where(np.isnan(phi), 1.0, np.maximum(1.0 - phi, 0.0))
    i_max = int(np.flatnonzero(disc == disc.max())[0])
    return dict(
        rows=rt,
        dilated=rt['ratio'] >= ew['epoch_dilation_event_threshold'],
        downward=rt['downward'],
        dil_scores=scores(*confusion(dil[:, 0], dil[:, 1])),
        down_scores=scores(*confusion(down[:, 0], down[:, 1])),
        lead_dil=(rt.loc[rt.preceded & (rt['ratio'] >= ew['epoch_dilation_event_threshold']), 'lead'].min(),
                  rt.loc[rt.preceded & (rt['ratio'] >= ew['epoch_dilation_event_threshold']), 'lead'].max()),
        lead_down=(rt.loc[rt.preceded & rt['downward'], 'lead'].min(), rt.loc[rt.preceded & rt['downward'], 'lead'].max()),
        max_disc=(disc[i_max], d.loc[i_max, 'date_utc']),
        down_event=d['date_utc'].isin(down_dates).to_numpy().astype(int),
    )


# ----------------------------------------------------------------------------- CME tests (pillar 3b)
def cme_tests(data: dict) -> dict:
    pol = data['policy']
    ew = pol['early_warning']
    hurdle = data['scenario']['engine5_liquidity_cascade']['basis_hurdle_annual_pct']
    start, end = pol['hindcast_start_date_utc'], pol['hindcast_end_date_utc']
    ocut, aof = ts_ms(pol['origin_cutoff_utc']), ts_ms(pol['evaluation_as_of_utc'])
    fl = pd.DataFrame(data['flows']['daily_flows'])
    fl['rel'] = fl['as_of_utc'].map(ts_ms)
    # S8  early_warning.rs:4243-4263  one merged list of observed CME sessions; pre-interval 4370; inside 4393
    obs = fl[(fl['cme_observation_status'] == 'observed') & fl['cme_annualized_basis_pct'].notna()
             & (((fl['rel'] <= ocut) & (fl['date_utc'] < start)) | ((fl['rel'] <= aof) & (fl['date_utc'] >= start) & (fl['date_utc'] <= end)))]
    obs = obs.sort_values('date_utc')
    rep = pd.DataFrame(data['cftc']['reports'])
    rep['rel'] = rep['effective_released_utc'].map(ts_ms)
    rep = rep[rep['previous_report_date_utc'].notna() & rep['report_change_btc'].notna()]
    rep = rep[(rep['report_date_utc'] >= start) & (rep['report_date_utc'] <= end) & (rep['rel'] <= aof)]
    pre, in_c, in_a, sf = [], [], [], []
    x_pre = x_in = 0
    for _, r in rep.iterrows():
        delta = float(r['report_change_btc'])
        unwind = max(0.0, -delta)
        contraction = delta < 0.0
        acute = unwind >= ew['cme_acute_oi_unwind_btc']
        prev = r['previous_report_date_utc']
        # last 5 observed sessions through the previous report date
        pre_s = obs[(obs['date_utc'] <= prev)].tail(ew['cme_pre_interval_lookback_sessions'])['cme_annualized_basis_pct'].to_numpy()
        if len(pre_s) == 0:
            x_pre += 1
        else:
            pre.append((bool((pre_s < hurdle).any()), bool(contraction)))
        # observed sessions after the previous report date, released before the CFTC publication
        inside = obs[(obs['date_utc'] > prev) & (obs['date_utc'] <= r['report_date_utc']) & (obs['rel'] < r['rel'])]
        if len(inside) == 0:
            x_in += 1
        else:
            breach = bool((inside['cme_annualized_basis_pct'] < hurdle).any())
            in_c.append((breach, bool(contraction)))
            in_a.append((breach, bool(acute)))
            sf.append((float((hurdle - inside['cme_annualized_basis_pct']).clip(lower=0).max()), unwind))
    pre, in_c, in_a = np.array(pre, dtype=bool), np.array(in_c, dtype=bool), np.array(in_a, dtype=bool)
    rho = spearmanr([x for x, _ in sf], [y for _, y in sf]).statistic if sf else math.nan
    return dict(n_intervals=len(rep), pre=scores(*confusion(pre[:, 0], pre[:, 1])),
                in_c=scores(*confusion(in_c[:, 0], in_c[:, 1])), in_a=scores(*confusion(in_a[:, 0], in_a[:, 1])),
                rho=float(rho), n_contractions=int(sum(1 for _, r in rep.iterrows() if float(r['report_change_btc']) < 0)),
                x_pre=x_pre, x_in=x_in)


# ----------------------------------------------------------------------------- treasury tests (pillar 3c)
def treasury_tests(data: dict) -> dict:
    pol = data['policy']
    ew = pol['early_warning']
    start, end = pol['hindcast_start_date_utc'], pol['hindcast_end_date_utc']
    ocut, aof = ts_ms(pol['origin_cutoff_utc']), ts_ms(pol['evaluation_as_of_utc'])
    cfg = data['scenario']['engine5_liquidity_cascade']['corporate_treasuries'][0]
    cov_t, ltv_t = cfg['covenant_mnav_threshold'], cfg['liquidation_ltv_threshold']
    mn = pd.DataFrame(data['mnav']['daily_mnav'])
    mn = mn[mn['entity_id'] == cfg['entity_id']]
    win = []
    for f in data['mnav']['filings']:
        rel = ts_ms(f['as_of_utc'])
        if not (ocut < rel <= aof):
            continue
        for s in f.get('disclosed_sale_windows', []):
            ws, we = s['window_start_date_utc'], s['window_end_date_utc']
            if ws < start or we > end:
                continue
            # S9  early_warning.rs:4742-4778  windows filed after the origin cutoff; the 7 days before the window start
            lo = (pd.Timestamp(ws) - pd.Timedelta(days=ew['treasury_sale_pre_window_lookback_days'])).strftime('%Y-%m-%d')
            pre = mn[(mn['date_utc'] >= lo) & (mn['date_utc'] < ws)]
            pre = pre[pre['as_of_utc'].map(ts_ms) < ts_ms(ws + 'T00:00:00Z')]
            pre = pre[pre['gross_mnav_multiple'].notna()]
            m = pre['gross_mnav_multiple'].to_numpy()
            l = pre['net_ltv_ratio'].to_numpy()
            cov_days = pre.loc[pre['gross_mnav_multiple'] < cov_t, 'date_utc']
            win.append(dict(ws=ws, we=we, btc=float(s['btc_sold']), sessions=len(pre), min_mnav=float(m.min()),
                            cov=bool(len(cov_days)),
                            lead=(pd.Timestamp(ws) - pd.Timestamp(cov_days.min())).days if len(cov_days) else None,
                            par=bool((m < ew['mnav_parity_warning_threshold']).any()),
                            conj=bool(((m < cov_t) & (l > ltv_t)).any())))
    w = pd.DataFrame(win)
    tot = w['btc'].sum()
    cov_btc = w.loc[w['cov'], 'btc'].sum()
    par_btc = w.loc[w['par'], 'btc'].sum()
    op = mn[(mn['equity_market_open'].astype(bool)) & (mn['date_utc'] >= start) & (mn['date_utc'] <= end) & mn['gross_mnav_multiple'].notna()]
    return dict(w=w, n=len(w), cov=int(w['cov'].sum()), cov_btc=cov_btc, total=tot,
                cov_vol=cov_btc / tot if tot else math.nan, par=int(w['par'].sum()), par_btc=par_btc,
                par_vol=par_btc / tot if tot else math.nan, conj=int(w['conj'].sum()),
                min_mnav=(float(op['gross_mnav_multiple'].min()), op.loc[op['gross_mnav_multiple'].idxmin(), 'date_utc']),
                max_ltv=(float(op['net_ltv_ratio'].max()), op.loc[op['net_ltv_ratio'].idxmax(), 'date_utc']))


# ----------------------------------------------------------------------------- text stage (first result)
def run_text(d: pd.DataFrame, ew: dict, out: list) -> None:
    acute = d['acute'].to_numpy()
    comp = d['composite'].to_numpy()
    out.append(fmt_row('Composite, coincident acute drop', scores(*confusion(comp, acute)),
                       '5/21/7/259 (292) r .417 [.152,.723] f .075 [.047,.112] k .342'))
    fe = forward_event(acute, int(ew['composite_forward_horizon_days']))
    ok = fe >= 0
    out.append(fmt_row('Composite, 5-day forward acute drop', scores(*confusion(comp[ok], fe[ok])),
                       '6/18/32/231 (287) r .158 [.060,.313] f .072 [.043,.112] k .086'))
    # AMBIGUITY: the text does not define an onset. Taken: an event day whose previous day is not an event day.
    hits, n_on, leads = onset_lead(comp, acute, int(ew['composite_forward_horizon_days']), earliest=False)
    out.append(f'    onsets with a warning in the 5 days before: {hits}/{n_on}, lead {min(leads) if leads else None} to '
               f'{max(leads) if leads else None} d   | paper: onset 4/8 (50.0%), lead 1--3 d')
    out.append('')
    out.append(fmt_row('P1 hashprice retreat, coincident', scores(*confusion(d['P1'].to_numpy(), d['retreat'].to_numpy())),
                       '1/3/60/228 (292) r .016 [.000,.088] f .013 [.003,.037] k .003'))
    retreat = d['retreat'].to_numpy()
    fe = forward_event(retreat, int(ew['hashprice_forward_horizon_days']))
    ok = fe >= 0
    out.append(fmt_row('P1 hashprice retreat, 7-day forward', scores(*confusion(d['P1'].to_numpy()[ok], fe[ok])),
                       '0/0/204/81 (285) r .000 f .000 k .000'))
    sess = d['nyse_market_open'].fillna(False).astype(bool).to_numpy()
    flow = d['etf_net_flow_btc'].to_numpy()
    ewarn = d['etf_warn'].to_numpy()
    out.append(fmt_row('P3a ETF net outflow, coincident', scores(*confusion(ewarn[sess], (flow < 0)[sess])),
                       '42/6/61/93 (202) r .408 [.312,.509] f .061 [.023,.127] k .347'))
    acute_out = flow <= -ew['etf_acute_outflow_event_btc']
    out.append(fmt_row('P3a ETF acute outflow, coincident', scores(*confusion(ewarn[sess], acute_out[sess])),
                       '33/15/21/133 (202) r .611 [.469,.741] f .101 [.058,.162] k .510'))
    run_etf_forward(d, ew, out)


def run_etf_forward(d: pd.DataFrame, ew: dict, out: list, label: str = 'P3a ETF acute outflow, 5-session forward',
                     tag: str = '') -> None:
    hs = int(ew['etf_forward_horizon_sessions'])
    sess = d['nyse_market_open'].fillna(False).astype(bool).to_numpy()
    flow = d['etf_net_flow_btc'].to_numpy()
    acute_out = (flow <= -ew['etf_acute_outflow_event_btc']).astype(int)
    ewarn = d['etf_warn'].to_numpy()
    idx = np.flatnonzero(sess)
    fs = np.full(len(d), -1, dtype=int)
    for j in range(len(idx)):
        if j + hs < len(idx):
            fs[idx[j]] = int(acute_out[idx[j + 1:j + hs + 1]].max())
    ok = fs >= 0
    out.append(f'{tag}{fmt_row(label, scores(*confusion(ewarn[ok], fs[ok])), "35/11/97/54 (197) r .265 [.192,.349] f .169 [.088,.283] k .096")}')
    if not tag:
        return  # the text stage keeps its first result; the onset count was added after the source was read
    # S5  early_warning.rs:1036, 1049  onset = event day after a non-event day; lead to the earliest warning
    sw, se = ewarn[idx], acute_out[idx].astype(bool)
    hits, n_on, leads = onset_lead(sw, se, hs, earliest=True)
    out.append(f'      onsets {hits}/{n_on} ({100 * hits / n_on:.1f}%), lead {min(leads)}--{max(leads)} sessions'
               f'   | paper: onset 11/27 (40.7%), lead 1--5 NYSE sess')


# ----------------------------------------------------------------------------- source stage
def run_source(d: pd.DataFrame, data: dict, out: list) -> None:
    pol = data['policy']
    ew = pol['early_warning']
    P = {  # paper.qmd lines 869-883
        'r1': '1/3/60/228 (292) .016 [.000,.088] .013 [.003,.037] .003',
        'r2': '0/0/204/81 (285) .000 [.000,.018] .000 [.000,.045] .000',
        'r3': '4/10/0/7 (21) 1.000 [.398,1.000] .588 [.329,.816] .412',
        'r4': '9/5/0/7 (21) 1.000 [.664,1.000] .417 [.152,.723] .583',
        'r5': '39/6/87/146 (278) .310 [.230,.398] .039 [.015,.084] .270',
        'r6': '42/6/61/93 (202) .408 [.312,.509] .061 [.023,.127] .347',
        'r7': '33/15/21/133 (202) .611 [.469,.741] .101 [.058,.162] .510',
        'r8': '35/11/97/54 (197) .265 [.192,.349] .169 [.088,.283] .096',
        'r9': '19/13/3/6 (41) .864 [.651,.971] .684 [.434,.874] .179',
        'r10': '13/19/1/8 (41) .929 [.661,.998] .704 [.498,.862] .225',
        'r11': '17/15/5/4 (41) .773 [.546,.922] .789 [.544,.939] -0.017',
        'r14': '5/21/7/259 (292) .417 [.152,.723] .075 [.047,.112] .342',
        'r15': '6/18/32/231 (287) .158 [.060,.313] .072 [.043,.112] .086',
    }

    def line(tag, name, s):
        return f'[{tag}] {fmt_row(name, s, P[tag])}'

    acute = d['acute_s'].to_numpy()
    comp = d['composite_s'].to_numpy()
    out.append(line('r14', 'Comp. multi-pillar (coinc.)', scores(*confusion(comp, acute))))
    out.append(f'      warning days {int(comp.sum())} / acute drop days {int(acute.sum())}   | paper: 26 / 12')
    fe = forward_event(acute, int(ew['composite_forward_horizon_days']))
    ok = fe >= 0
    out.append(line('r15', 'Comp. 5-d forward acute', scores(*confusion(comp[ok], fe[ok]))))
    # S5  early_warning.rs:1036, 1049  onset = event day after a non-event day; lead to the earliest warning
    hits, n_on, leads = onset_lead(comp, acute, int(ew['composite_forward_horizon_days']), earliest=True)
    out.append(f'      onset {hits}/{n_on} ({100 * hits / n_on:.1f}%), lead {min(leads)}--{max(leads)} d   | paper: onset 4/8 (50.0%), lead 1--3 d')
    out.append('')
    p1 = d['P1'].to_numpy()
    retreat = d['retreat'].to_numpy()
    out.append(line('r1', 'P1 hashprice retreat (coinc.)', scores(*confusion(p1, retreat))))
    out.append(f'      min hashprice {d["hashprice"].min():.3f} USD/PH/d on {d.loc[d["hashprice"].idxmin(), "date_utc"]}; '
               f'sub-marginal share 100% on {[x[5:] for x in d.loc[d["submarginal_share"] >= 0.999, "date_utc"]]}   | paper: 19.097 Dec 5; Dec 4--6')
    fe = forward_event(retreat, int(ew['hashprice_forward_horizon_days']))
    ok = fe >= 0
    out.append(line('r2', 'P1 7-d forward retreat', scores(*confusion(p1[ok], fe[ok]))))
    hits, n_on, leads = onset_lead(p1, retreat, int(ew['hashprice_forward_horizon_days']), earliest=True)
    out.append(f'      onset {hits}/{n_on} ({100 * hits / n_on:.1f}%), lead {min(leads)}--{max(leads)} d   | paper: onset 1/38 (2.6%), lead 1 d')
    et = epoch_tests(d, data)
    out.append(line('r3', 'P2 dilated epochs (>= 1.04x)', et['dil_scores']))
    dq = et['rows'][et['dilated']]
    out.append(f'      epochs {len(et["rows"])}, dilated {len(dq)}; min qualifying ratio {dq["ratio"].min():.4f} (epoch {int(dq.loc[dq["ratio"].idxmin(), "epoch"])}); '
               f'epoch 483 {float(et["rows"].loc[et["rows"]["epoch"] == 483, "ratio"].iloc[0]):.4f}; lead {et["lead_dil"][0]:.2f}--{et["lead_dil"][1]:.2f} d'
               f'   | paper: 4; 1.0528 ep 474; 483 1.1012; 7.91--12.82')
    out.append(line('r4', 'P2 downward retargets', et['down_scores']))
    out.append(f'      downward {int(et["downward"].sum())}; lead {et["lead_down"][0]:.2f}--{et["lead_down"][1]:.2f} d; '
               f'peak discount {100 * et["max_disc"][0]:.2f}% ({et["max_disc"][1]})   | paper: 9; 7.91--13.30; 25.00% (Jun 3)')
    fe = forward_event(et['down_event'], int(ew['daily_dilation_forward_horizon_days']))
    ok = fe >= 0
    s5 = scores(*confusion(d['P2'].to_numpy()[ok], fe[ok]))
    out.append(line('r5', 'P2 14-d daily retarget', s5))
    out.append(f'      precision {s5["precision"]:.3f}   | paper: 0.867')
    sess = d['nyse_market_open'].fillna(False).astype(bool).to_numpy()
    flow = d['etf_net_flow_btc'].to_numpy()
    ewarn = d['etf_warn'].to_numpy()
    out.append(line('r6', 'P3a ETF net outflow (coinc.)', scores(*confusion(ewarn[sess], (flow < 0)[sess]))))
    acute_out = flow <= -ew['etf_acute_outflow_event_btc']
    s7 = scores(*confusion(ewarn[sess], acute_out[sess]))
    out.append(line('r7', 'P3a ETF acute outflow (coinc.)', s7))
    out.append(f'      any net outflow {int((flow[sess] < 0).sum())} of {int(sess.sum())} sessions; acute precision {s7["precision"]:.3f}   | paper: 103 of 202; 0.688')
    run_etf_forward(d, ew, out, label='P3a ETF 5-sess forward acute', tag='[r8] ')
    cm = cme_tests(data)
    out.append(line('r9', 'P3b CME contraction (nowcast)', cm['in_c']))
    out.append(line('r10', 'P3b CME acute unwind (nowcast)', cm['in_a']))
    out.append(line('r11', 'P3b CME pre-int. contraction', cm['pre']))
    out.append(f'      weekly intervals {cm["n_intervals"]}, any contraction {cm["n_contractions"]}; rho_s(shortfall, unwind) = {cm["rho"]:+.4f}; '
               f'intervals without an observed session: pre {cm["x_pre"]}, inside {cm["x_in"]}   | paper: 41; 22; +0.5320; 9 rolls missing')
    tr = treasury_tests(data)
    out.append(f'[r12] P3c MSTR mNAV < 0.70: {tr["cov"]}/{tr["n"]} windows ({tr["cov"] / tr["n"]:.3f}), volume weighted {tr["cov_vol"]:.4f} '
               f'({tr["cov_btc"]:,.1f}/{tr["total"]:,.1f} BTC); parity {tr["par"]}/{tr["n"]} ({tr["par_vol"]:.1%})'
               f'   | paper: 4/5 0.800 99.54% 6,916.0/6,948.0; parity 5/5 (100%)')
    out.append(f'[r13] P3c MSTR conjunctive (LTV > 0.65): {tr["conj"]}/{tr["n"]} windows; max net LTV {tr["max_ltv"][0]:.6f}; '
               f'min mNAV {tr["min_mnav"][0]:.4f}   | paper: 0/5; 0.172443; 0.5705')
    out.append('      sale windows: ' + '; '.join(f'{r.ws}..{r.we} {r.btc:.0f} BTC: cov={r.cov} lead={'none' if r.lead is None or pd.isna(r.lead) else str(int(r.lead)) + 'd'} par={r.par} conj={r.conj} ({r.sessions} sess, min {r.min_mnav:.3f})'
                                                  for r in tr['w'].itertuples()))


def build_composite(d: pd.DataFrame, ew: dict, hurdle: float, cov: float,
                    etf_sessions: bool, cme_sessions: bool, mnav_source: bool) -> np.ndarray:
    """Composite warning for one combination of the three rules that the text does not state."""
    sess = d['nyse_market_open'].fillna(False).astype(bool)
    obs = d['cme_observation_status'] == 'observed'
    etf = (d['etf_warn'] == 1) & (sess if etf_sessions else True)
    cme = (obs & (d['cme_annualized_basis_pct'] < hurdle)) if cme_sessions else (d['basis_latest'] < hurdle)
    mnav = (d['gross_mnav_multiple'] < cov) if mnav_source else (d['mnav_latest'] < ew['mnav_parity_warning_threshold'])
    p3 = (etf | cme | mnav).astype(int)
    return ((d['P1'] + d['P2'] + p3) >= ew['composite_min_active_pillars_warning']).astype(int).to_numpy()


def composite_pair(d: pd.DataFrame, comp: np.ndarray, ew: dict) -> tuple[dict, dict]:
    acute = d['acute_s'].to_numpy()
    fe = forward_event(acute, int(ew['composite_forward_horizon_days']))
    ok = fe >= 0
    return scores(*confusion(comp, acute)), scores(*confusion(comp[ok], fe[ok]))


def run_rule_attribution(full: pd.DataFrame, data: dict, out: list, pos: np.ndarray) -> None:
    ew = data['policy']['early_warning']
    e5 = data['scenario']['engine5_liquidity_cascade']
    d = window(source_signals(full, data), data)
    out.append('')
    out.append('What each rule that the text does not state changes (composite warning; 8 combinations)')
    out.append('  ETF warning on   CME breach on        mNAV breach          warnings   coincident TP/FP/FN/TN   forward TP/FP/FN/TN')
    for etf_sessions, cme_sessions, mnav_source in [(False, False, False), (True, False, False), (False, True, False),
                                                     (False, False, True), (True, True, False), (True, False, True),
                                                     (False, True, True), (True, True, True)]:
        comp = build_composite(d, ew, e5['basis_hurdle_annual_pct'], e5['corporate_treasuries'][0]['covenant_mnav_threshold'],
                               etf_sessions, cme_sessions, mnav_source)
        s1, s2 = composite_pair(d, comp, ew)
        tag = 'text reading' if not (etf_sessions or cme_sessions or mnav_source) else ('source' if (etf_sessions and cme_sessions and mnav_source) else '')
        out.append(f'  {"NYSE sessions only" if etf_sessions else "every day       "}   '
                   f'{"observed sessions" if cme_sessions else "carried on     "}     '
                   f'{"< 0.70 with value" if mnav_source else "< 1.00 carried "}     '
                   f'{int(comp.sum()):>3}        {s1["tp"]:>2}/{s1["fp"]:<2}/{s1["fn"]:<2}/{s1["tn"]:<3}            '
                   f'{s2["tp"]:>2}/{s2["fp"]:<2}/{s2["fn"]:<2}/{s2["tn"]:<3}   {tag}')
    # AMBIGUITY from the main text: "daily values are noisy" (line 588 at base), averages over seven days (line 374)
    out.append('  P2 with a smoothed ratio instead of the daily one (source rule otherwise):')
    for wdw in (3, 5, 7):
        d2 = d.copy()
        d2['P2'] = ((full['estimated_active_hashrate_ehs'].rolling(wdw).mean() / full['h_eq']
                     <= ew['daily_phi_dilation_warning_threshold']).astype(int).to_numpy()[pos])
        comp = build_composite(d2, ew, e5['basis_hurdle_annual_pct'], e5['corporate_treasuries'][0]['covenant_mnav_threshold'], True, True, True)
        s1, s2 = composite_pair(d, comp, ew)
        out.append(f'    {wdw}-day rolling mean: P2 on {int(d2["P2"].sum())} days, composite {int(comp.sum())} days, coincident '
                   f'{s1["tp"]}/{s1["fp"]}/{s1["fn"]}/{s1["tn"]}, forward {s2["tp"]}/{s2["fp"]}/{s2["fn"]}/{s2["tn"]}')


def run_old_data(full_old: pd.DataFrame, data: dict, out: list) -> None:
    """Same program and rules on the price table before the correction (file without -r2)."""
    ew = data['policy']['early_warning']
    new = window(source_signals(frames(data), data), data)
    old = window(source_signals(full_old, data), data)
    a_new, b_new = composite_pair(new, new['composite_s'].to_numpy(), ew)
    a_old, b_old = composite_pair(old, old['composite_s'].to_numpy(), ew)
    out.append('')
    out.append(f'Price table before the correction (file without -r2), same rules: acute drop days {int(old["acute_s"].sum())} '
               f'(corrected table {int(new["acute_s"].sum())}), ETF warning days {int(old["etf_warn"].sum())} ({int(new["etf_warn"].sum())}), '
               f'composite warnings {int(old["composite_s"].sum())} ({int(new["composite_s"].sum())})')
    out.append(f'  old: coincident {a_old["tp"]}/{a_old["fp"]}/{a_old["fn"]}/{a_old["tn"]}, forward {b_old["tp"]}/{b_old["fp"]}/{b_old["fn"]}/{b_old["tn"]}'
               f'   | corrected: {a_new["tp"]}/{a_new["fp"]}/{a_new["fn"]}/{a_new["tn"]}, forward {b_new["tp"]}/{b_new["fp"]}/{b_new["fn"]}/{b_new["tn"]}')
    ch = new.loc[(new['btc_close_usd'].to_numpy() != old['btc_close_usd'].to_numpy()), 'date_utc'].tolist()
    out.append(f'  days whose close differs: {ch}')


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', type=Path, default=DEFAULT_REPO)
    ap.add_argument('--stage', choices=['text', 'source'], default='source')
    ap.add_argument('--out', type=Path, default=None)
    args = ap.parse_args()
    data = load(args.repo)
    pol = data['policy']
    full = frames(data)
    sig = text_signals(full, data)
    start, end = pol['hindcast_start_date_utc'], pol['hindcast_end_date_utc']
    pos = np.flatnonzero(((sig['date'] >= start) & (sig['date'] <= end)).to_numpy())
    d = window(sig, data)
    ew = pol['early_warning']
    out = []
    out.append(f'recount.py stage={args.stage}  window {start}..{end}  days={len(d)}')
    if args.stage != 'text':  # the text stage keeps the output of the first result unchanged
        out.append(f'repository state while reading: {git_state(args.repo)}')
    lab = '' if args.stage == 'text' else 'text reading: '   # the first lines show the text reading in both stages
    out.append('')
    out.append(f'days with a sharp drop (log return <= -0.04): {int(d.acute.sum())}   | paper: 12 acute drop days')
    out.append(f'{lab}P1 warning days {int(d.P1.sum())}, P2 warning days {int(d.P2.sum())}, P3 warning days {int(d.P3.sum())} '
               f'(ETF momentum {int(d.etf_warn.sum())}, CME breach {int(d.cme_warn.sum())}, mNAV breach {int(d.mnav_warn.sum())})')
    out.append(f'{lab}composite warning days {int(d.composite.sum())}   | paper: 26 warning days (coincident), 24 warning origins (forward)')
    out.append(f'hashprice minimum {d.hashprice.min():.3f} USD/PH/d on {d.loc[d.hashprice.idxmin(), "date_utc"]}   | paper: 19.097 on Dec 5')
    out.append(f'days with phi <= 0.92 or halt (retreat event) {int(d.retreat.sum())}   | paper: 61 event days (1+60)')
    if args.stage == 'text':
        out.append('')
        run_text(d, ew, out)
    else:
        d = window(source_signals(full, data), data)
        out.append(f'source rules:  P3 warning days {int(d.P3s.sum())} (ETF on sessions {int(d.etf_session_warn.sum())}, '
                   f'CME breach on observed sessions {int(d.cme_breach.sum())}, mNAV < 0.70 on sessions {int(d.mnav_breach.sum())}); '
                   f'composite warning days {int(d.composite_s.sum())}')
        out.append('')
        run_source(d, data, out)
        run_rule_attribution(sig, data, out, pos)
        run_old_data(frames(data, 'spot_old'), data, out)
    text = '\n'.join(out) + '\n'
    sys.stdout.write(text)
    if args.out:
        args.out.write_text(text)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
