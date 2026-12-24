#!/usr/bin/env python3.14
"""recount.py: independent recount of the early-warning table (paper.qmd, sec-app-ews).

Written from the TEXT of paper/paper.qmd and configuration/backtest-policy.json alone.
It does not translate or call the project's Rust program. The repository is read only.

Stages
  text   : first result, built from the paper text and the policy file only (kept unchanged).
  source : same program after the Rust source was read; each added rule cites the line.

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
from scipy.stats import beta

DEFAULT_REPO = Path('../repository')

# ----------------------------------------------------------------------------- loading


def load(repo: Path) -> dict:
    policy = json.loads((repo / 'configuration/backtest-policy.json').read_text())
    scenario = json.loads((repo / 'configuration/ex-ante-bitcoin-20260217.json').read_text())
    chain = json.loads((repo / 'data/btc-consensus-epochs-2023-2026.json').read_text())
    spot = json.loads((repo / 'data/btc-spot-and-ai-index-daily-2023-2026-r2.json').read_text())
    flows = json.loads((repo / 'data/etf-and-cme-flows-2024-2026.json').read_text())
    mnav = json.loads((repo / 'data/corporate-treasuries-mnav-2023-2026.json').read_text())
    return dict(policy=policy, scenario=scenario, chain=chain, spot=spot, flows=flows, mnav=mnav)


def frames(data: dict) -> pd.DataFrame:
    chain = pd.DataFrame(data['chain']['daily_chain_stats'])
    chain['date'] = pd.to_datetime(chain['date_utc'])
    spot = pd.DataFrame(data['spot']['daily_observations'])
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
                skill=(recall - far) if (tp + fn) and (fp + tn) else math.nan)


def confusion(warn: np.ndarray, event: np.ndarray) -> tuple[int, int, int, int]:
    w = np.asarray(warn).astype(bool)
    e = np.asarray(event).astype(bool)
    return (int((w & e).sum()), int((w & ~e).sum()), int((~w & e).sum()), int((~w & ~e).sum()))


def fmt_row(name: str, s: dict, paper: str = '') -> str:
    def f3(x):
        return '  nan ' if (isinstance(x, float) and math.isnan(x)) else f'{x:6.3f}'
    line = (f'{name:<44} {s["tp"]:>3}/{s["fp"]:>3}/{s["fn"]:>3}/{s["tn"]:>3} (n={s["n"]:>3})  '
            f'recall {f3(s["recall"])} [{s["recall_ci"][0]:.3f},{s["recall_ci"][1]:.3f}]  '
            f'FAR {f3(s["far"])} [{s["far_ci"][0]:.3f},{s["far_ci"][1]:.3f}]  skill {f3(s["skill"])}')
    if paper:
        line += f'   | paper: {paper}'
    return line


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
    d['retreat'] = ((d['phi'] <= ew["hashrate_retreat_phi_threshold"]) | (d['blocks_mined'] == 0)).astype(int)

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


# ----------------------------------------------------------------------------- events and tests
def forward_event(ev: np.ndarray, horizon: int) -> np.ndarray:
    """Event occurs at least once in t+1..t+horizon; -1 where the window is not complete."""
    n = len(ev)
    out = np.full(n, -1, dtype=int)
    for i in range(n):
        if i + horizon < n:
            out[i] = int(ev[i + 1:i + horizon + 1].max())
    return out


def onset_recall(warn: np.ndarray, ev: np.ndarray, horizon: int, onset: np.ndarray) -> tuple[int, int, list]:
    """Look back `horizon` days before each onset; count onsets with a warning and the lead of the nearest one."""
    leads = []
    n_on = int(onset.sum())
    for i in np.flatnonzero(onset):
        lo = max(0, i - horizon)
        w = np.flatnonzero(warn[lo:i])
        if len(w):
            leads.append(i - (lo + w[-1]))  # nearest warning before the onset
    return len(leads), n_on, leads


def composite_tests(d: pd.DataFrame, ew: dict, out: list) -> None:
    h = int(ew['composite_forward_horizon_days'])
    acute = d['acute'].to_numpy()
    comp = d['composite'].to_numpy()
    s = scores(*confusion(comp, acute))
    out.append(fmt_row('Composite, coincident acute drop', s, '5/21/7/259 (292) r .417 [.152,.723] f .075 [.047,.112] k .342'))
    fe = forward_event(acute, h)
    ok = fe >= 0
    s2 = scores(*confusion(comp[ok], fe[ok]))
    out.append(fmt_row(f'Composite, {h}-day forward acute drop', s2, '6/18/32/231 (287) r .158 [.060,.313] f .072 [.043,.112] k .086'))
    # AMBIGUITY: the text does not define an onset. Taken: an event day whose previous day is not an event day.
    onset = (acute == 1) & (np.r_[0, acute[:-1]] == 0)
    hits, n_on, leads = onset_recall(comp, acute, h, onset)
    out.append(f'    onsets with a warning in the {h} days before: {hits}/{n_on}, lead '
               f'{min(leads) if leads else None} to {max(leads) if leads else None} d   | paper: onset 4/8 (50.0%), lead 1--3 d')


def pillar_tests(d: pd.DataFrame, ew: dict, out: list) -> None:
    phi_event = d['retreat'].to_numpy()
    p1 = d['P1'].to_numpy()
    out.append(fmt_row('P1 hashprice retreat, coincident', scores(*confusion(p1, phi_event)),
                       '1/3/60/228 (292) r .016 [.000,.088] f .013 [.003,.037] k .003'))
    h = int(ew['hashprice_forward_horizon_days'])
    fe = forward_event(phi_event, h)
    ok = fe >= 0
    out.append(fmt_row(f'P1 hashprice retreat, {h}-day forward', scores(*confusion(p1[ok], fe[ok])),
                       '0/0/204/81 (285) r .000 f .000 k .000'))
    sess = d['nyse_market_open'].fillna(False).astype(bool).to_numpy()
    flow = d['etf_net_flow_btc'].to_numpy()
    ewarn = d['etf_warn'].to_numpy()
    outflow = (flow < 0)
    acute_out = (flow <= -ew['etf_acute_outflow_event_btc'])
    out.append(fmt_row('P3a ETF net outflow, coincident', scores(*confusion(ewarn[sess], outflow[sess])),
                       '42/6/61/93 (202) r .408 [.312,.509] f .061 [.023,.127] k .347'))
    out.append(fmt_row('P3a ETF acute outflow, coincident', scores(*confusion(ewarn[sess], acute_out[sess])),
                       '33/15/21/133 (202) r .611 [.469,.741] f .101 [.058,.162] k .510'))
    hs = int(ew['etf_forward_horizon_sessions'])
    fs = np.full(len(d), -1, dtype=int)
    idx = np.flatnonzero(sess)
    for j in range(len(idx)):
        if j + hs < len(idx):
            fs[idx[j]] = int(acute_out[idx[j + 1:j + hs + 1]].max())
    ok = fs >= 0
    out.append(fmt_row(f'P3a ETF acute outflow, {hs}-session forward', scores(*confusion(ewarn[ok], fs[ok])),
                       '35/11/97/54 (197) r .265 [.192,.349] f .169 [.088,.283] k .096'))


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
    d = sig[(sig['date'] >= start) & (sig['date'] <= end)].copy().reset_index(drop=True)
    ew = pol['early_warning']
    out = []
    out.append(f'recount.py stage={args.stage}  window {start}..{end}  days={len(d)}')
    out.append('')
    out.append(f'days with a sharp drop (log return <= -0.04): {int(d.acute.sum())}   | paper: 12 acute drop days')
    out.append(f'P1 warning days {int(d.P1.sum())}, P2 warning days {int(d.P2.sum())}, P3 warning days {int(d.P3.sum())} '
               f'(ETF momentum {int(d.etf_warn.sum())}, CME breach {int(d.cme_warn.sum())}, mNAV breach {int(d.mnav_warn.sum())})')
    out.append(f'composite warning days {int(d.composite.sum())}   | paper: 26 warning days (coincident), 24 warning origins (forward)')
    out.append(f'hashprice minimum {d.hashprice.min():.3f} USD/PH/d on {d.loc[d.hashprice.idxmin(), "date_utc"]}   | paper: 19.097 on Dec 5')
    out.append(f'days with phi <= 0.92 or halt (retreat event) {int(d.retreat.sum())}   | paper: 61 event days (1+60)')
    out.append('')
    composite_tests(d, ew, out)
    out.append('')
    pillar_tests(d, ew, out)
    text = '\n'.join(out) + '\n'
    sys.stdout.write(text)
    if args.out:
        args.out.write_text(text)
        d.to_csv(args.out.with_suffix('.days.csv'), index=False)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
