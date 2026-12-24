"""Round 3a, the run: direction of the price (part 1) and five other targets (part 2).

usage: run.py real <data dir> <results.json>   |   run.py synthetic <seed> <effect>
"""
import json
import sys
import warnings

import numpy as np
import pandas as pd
from scipy import stats

import lib
import panel

warnings.filterwarnings('ignore')
H, CANDS = lib.HORIZONS, lib.CANDS
FIRST_EPOCH = pd.Timestamp('2013-01-01', tz='UTC').timestamp()
M1, M2 = 48, 16  # sizes of the two test families, fixed in the protocol


def periods(days, h, k7=False, dev_start=None):
    """Index sets of origins: target inside the same period as the origin."""
    n = len(days)
    i = np.arange(n - h)
    d0 = np.array(days)[i]
    d1 = np.array(days)[i + h]
    a, b, c = ('2023-01-01', '2024-12-31', '2025-01-01') if k7 else ('2020-01-01', '2022-12-31', '2023-01-01')
    dev_end = '2022-12-31' if k7 else '2019-12-31'
    return {'dev': i[(d1 <= dev_end) & (d0 >= (dev_start or '0'))], 'A': i[(d0 >= a) & (d1 <= b)], 'B': i[d0 >= c]}


# ------------------------------------------------------------------ forecasts (pure function of the raw panel)
def forecasts(raw):
    btc, eth, ex = panel.derive(raw)
    F = {}
    D = {h: lib.direction(btc, h) for h in H}
    E = {h: lib.direction(eth, h, betas=D[h]['beta']) for h in H}
    old = dict(btc, gap=np.r_[np.nan, btc['gap'][:-1]])
    L = {h: lib.direction(old, h) for h in H}
    for h in H:
        for k in CANDS:
            F[f'dir{h}_{k}'] = D[h]['p'][k]
            F[f'eth{h}_{k}'] = E[h]['p'][k]
        F[f'dir{h}_b'] = D[h]['b']
        F[f'lag{h}_K3'] = L[h]['p']['K3']
    y1, R1, C1 = lib.span_models(ex['o'], ex['h'], ex['l'], ex['c'], ex['dow'])
    y2, R2, C2, pin, cover = lib.fall_models(ex['low_lin'], ex['close_lin'], ex['gk'])
    ep, st = lib.epoch_states(ex['adj'], ex['height'], ex['close_sec'])
    T3 = lib.after_next(ep, st, ex['c'], ex['R'] * ex['close_lin'], FIRST_EPOCH)
    th2 = lib.d2_states(ep, ex['height'], ex['close_sec'], FIRST_EPOCH)
    t4b, t4u = lib.revenue_models(ex['R'], ex['fee'], ex['blk'], ex['height'], st, th2, ex['close_lin'])
    V = {h: lib.volume_models(ex['vol'], ex['gk'], ex['dow'], h) for h in (1, 7)}
    for nm, d in (('t1', {**R1, **C1}), ('t4btc', {**t4b[1], **t4b[2]}), ('t4usd', {**t4u[1], **t4u[2]}), ('t5_1', {**V[1][1], **V[1][2]}), ('t5_7', {**V[7][1], **V[7][2]})):
        for k, v in d.items():
            F[f'{nm}_{k}'] = v
    for k, v in {**R2, **C2}.items():
        F[f't2_{k}_50'], F[f't2_{k}_90'] = v[:, 0], v[:, 1]
    n = len(raw['dates'])
    for k in ('A1', 'A2', 'pace', 'last6', 'last', 'allmean'):
        a = np.full(n, np.nan)
        a[T3.day.to_numpy(int)] = T3[k].to_numpy(float)
        F['t3_' + k] = a
    parts = dict(btc=btc, eth=eth, ex=ex, D=D, E=E, L=L, T1=(y1, R1, C1), T2=(y2, R2, C2, pin, cover), T3=T3, T4=(t4b, t4u), T5=V)
    return F, parts


def same(Fa, Fb, upto):
    bad = [k for k in Fa if not np.array_equal(Fa[k][: upto + 1], Fb[k][: upto + 1], equal_nan=True)]
    changed = sum(int(not np.array_equal(Fa[k][upto + 1:], Fb[k][upto + 1:], equal_nan=True)) for k in Fa)
    return bad, changed, sum(int(np.isfinite(Fa[k][: upto + 1]).sum()) for k in Fa)


# ------------------------------------------------------------------ part 1
def eval_direction(days, btc, D, E, L, log):
    rows = []
    for h in H:
        d, e, lagged = D[h], E[h], L[h]
        y, b, b365 = d['y'], d['b'], d['b365']
        for k in CANDS:
            p, conf = d['p'][k], d['conf'][k]
            per = periods(days, h, k7=(k == 'K7'))
            ok = np.isfinite(p) & np.isfinite(y) & np.isfinite(b) & np.isfinite(b365)
            r = dict(h=h, cand=k, periods={})
            for nm, i in per.items():
                i = i[ok[i]]
                if len(i) < 30:
                    r['periods'][nm] = dict(n=int(len(i)))
                    continue
                yy, pp, bb = y[i], p[i], b[i]
                q = yy.mean()
                bs = dict(model=np.mean((pp - yy) ** 2), half=0.25, past=np.mean((bb - yy) ** 2), last365=np.mean((b365[i] - yy) ** 2), hindsight=q * (1 - q))
                best = min(v for kk, v in bs.items() if kk != 'model')
                lean = np.sign(pp - bb)
                c = i[conf[i] == 1]
                pr = dict(n=int(len(i)), up=float(q), brier={kk: float(v) for kk, v in bs.items()}, gain_vs_best_constant=float(1 - bs['model'] / best), gain_vs_past_frequency=float(1 - bs['model'] / bs['past']),
                          logloss_model=float(-np.mean(yy * np.log(pp) + (1 - yy) * np.log(1 - pp))), logloss_past=float(-np.mean(yy * np.log(bb) + (1 - yy) * np.log(1 - bb))),
                          hit_call=float(np.mean((pp >= 0.5) == (yy > 0.5))), hit_best_constant=float(max(q, 1 - q)), calls_down=float(np.mean(pp < 0.5)), lean_edge=float(np.mean(lean * (yy - bb))), n_conf=int(len(c)))
                if len(c) >= 20:
                    qc = y[c].mean()
                    pr.update(conf_hit=float(np.mean((p[c] > b[c]) == (y[c] > 0.5))), conf_best_constant=float(max(qc, 1 - qc)), conf_edge=float(np.mean(np.sign(p[c] - b[c]) * (y[c] - b[c]))))
                r['periods'][nm] = pr
            T = np.r_[per['A'][ok[per['A']]], per['B'][ok[per['B']]]]
            if len(T) >= 100:
                dd = (y[T] - b[T]) * (p[T] - b[T])
                r['p_all'], r['test_all'] = lib.pvalue(dd, h)
                le = np.sign(p[T] - b[T]) * (y[T] - b[T])
                _, se, _ = lib.nw(le, h)
                r['lean_edge_pooled'] = float(le.mean())
                r['mde_lean_edge'] = [float(v) for v in lib.mde(se, M1)]
                Tc = T[np.isfinite(conf[T])]
                u = np.sign(p[Tc] - b[Tc]) * (y[Tc] - b[Tc]) * conf[Tc]
                share = conf[Tc].mean()
                if len(Tc) >= 100 and share > 0:
                    r['p_conf'], r['test_conf'] = lib.pvalue(u, h)
                    r['conf_edge_pooled'] = float(u.mean() / share)
                    r['mde_conf_edge'] = [float(v / share) for v in lib.mde(r['test_conf']['se'], M1)]
                    r['conf_share'] = float(share)
                pl = lagged['p'][k]
                okl = np.isfinite(pl[T])
                r['lagged_stat'] = float(np.mean(((y[T] - b[T]) * (pl[T] - b[T]))[okl])) if k == 'K3' and okl.sum() > 100 else None
                r['trade'] = {f'{c_}bp': lib.trade(p, b, btc['c'], h, T, c_ / 1e4) for c_ in (10, 30)}
                r['beta_last'] = [float(v) for v in d['beta'][k][-1]] if k != 'K8' else None
            else:
                r['p_all'] = r['p_conf'] = None
            # Ether, Bitcoin coefficients
            ye, be, pe = e['y'], e['b'], e['p'][k]
            Te = np.r_[per['A'], per['B']]
            Te = Te[np.isfinite(pe[Te]) & np.isfinite(ye[Te]) & np.isfinite(be[Te])]
            if len(Te) >= 100:
                de = (ye[Te] - be[Te]) * (pe[Te] - be[Te])
                ce = Te[e['conf'][k][Te] == 1]
                r['ether'] = dict(n=int(len(Te)), first=days[Te[0]], stat=float(de.mean()), brier_gain_vs_past=float(1 - np.mean((pe[Te] - ye[Te]) ** 2) / np.mean((be[Te] - ye[Te]) ** 2)),
                                  conf_edge=float(np.mean(np.sign(pe[ce] - be[ce]) * (ye[ce] - be[ce]))) if len(ce) >= 20 else None)
            else:
                r['ether'] = None
            rows.append(r)
    # Holm over the fixed family of 48; a missing test counts as p = 1
    ps = [1.0 if r.get('p_all') is None else r['p_all'] for r in rows] + [1.0 if r.get('p_conf') is None else r['p_conf'] for r in rows]
    assert len(ps) == M1
    hp = lib.holm(ps)
    for j, r in enumerate(rows):
        r['holm_all'], r['holm_conf'] = float(hp[j]), float(hp[len(rows) + j])
        A, B = r['periods'].get('A', {}), r['periods'].get('B', {})
        both = 'brier' in A and 'brier' in B
        r['lower_brier_both_halves'] = bool(both and A['gain_vs_best_constant'] > 0 and B['gain_vs_best_constant'] > 0)
        r['ether_same_way'] = bool(r['ether'] and r['ether']['stat'] > 0)
        r['pass_all'] = bool(r['lower_brier_both_halves'] and r['holm_all'] < 0.05 and r['ether_same_way'] and (r['cand'] != 'K3' or (r.get('lagged_stat') or -1) > 0))
        r['conf_hit_both_halves'] = bool(both and 'conf_hit' in A and 'conf_hit' in B and A['conf_hit'] > A['conf_best_constant'] and B['conf_hit'] > B['conf_best_constant'])
        r['pass_conf'] = bool(r['conf_hit_both_halves'] and r['holm_conf'] < 0.05 and r['ether'] and (r['ether']['conf_edge'] or -1) > 0)
    for h in H:
        rr = [r for r in rows if r['h'] == h and 'brier' in r['periods']['dev']]
        w = min(rr, key=lambda r: -r['periods']['dev']['gain_vs_past_frequency'])
        for r in rows:
            if r['h'] == h:
                r['dev_winner'] = r is w
    pc = lambda v: '   n/a' if v is None else f'{100 * v:6.2f}'
    for h in H:
        log(f'\n=== DIRECTION, {h} day(s). Brier gain in % against the best constant guess (incl. hindsight) | against the past frequency; hit rate of the call | best constant call')
        log('cand  dev n  gainP |    A n  up%  gainC  gainP   hit  const |    B n  up%  gainC  gainP   hit  const | p all   Holm | conf: hitA constA  hitB constB  edge%  p     Holm | Ether stat  | net pp/yr 10bp 30bp | verdict')
        for r in (r for r in rows if r['h'] == h):
            P_ = r['periods']
            g = lambda nm, key: P_[nm].get(key) if nm in P_ else None
            tr = r.get('trade') or {}
            t10, t30 = (tr.get('10bp') or {}).get('net'), (tr.get('30bp') or {}).get('net')
            line = f"{r['cand']}{'*' if r.get('dev_winner') else ' '} {P_['dev']['n']:6d} {pc(g('dev', 'gain_vs_past_frequency'))} |"
            for nm in ('A', 'B'):
                line += f" {P_[nm]['n']:5d} {pc(g(nm, 'up'))} {pc(g(nm, 'gain_vs_best_constant'))} {pc(g(nm, 'gain_vs_past_frequency'))} {pc(g(nm, 'hit_call'))} {pc(g(nm, 'hit_best_constant'))} |"
            fp = lambda v: '  n/a ' if v is None else f'{v:6.3f}'
            line += f" {fp(r.get('p_all'))} {r['holm_all']:5.2f} |      {pc(g('A', 'conf_hit'))} {pc(g('A', 'conf_best_constant'))} {pc(g('B', 'conf_hit'))} {pc(g('B', 'conf_best_constant'))} {pc(r.get('conf_edge_pooled'))} {fp(r.get('p_conf'))} {r['holm_conf']:5.2f} |"
            line += f" {'   n/a   ' if not r['ether'] else '%+.2e' % r['ether']['stat']} | {'  n/a' if t10 is None else '%+6.1f' % t10} {'  n/a' if t30 is None else '%+6.1f' % t30} | {'PASS' if r['pass_all'] else 'fail'}/{'PASS' if r['pass_conf'] else 'fail'}"
            log(line)
    return rows


# ------------------------------------------------------------------ part 2
def judge(name, h, days, losses, rules, cands, dev_start, log, unit, plain=None, block=None, extra=None):
    per = periods(days, h, dev_start=dev_start)
    ok = np.all([np.isfinite(losses[k]) for k in rules + cands], 0)
    per = {p: i[ok[i]] for p, i in per.items()}
    m = {p: {k: float(losses[k][i].mean()) for k in rules + cands} for p, i in per.items()}
    T = np.r_[per['A'], per['B']]
    mp = {k: float(losses[k][T].mean()) for k in rules + cands}
    bestp = min(rules, key=lambda k: mp[k])
    out = []
    for c in cands:
        ps = {q: lib.pvalue(losses[q][T] - losses[c][T], h, block) for q in rules}
        worst = max(ps, key=lambda q: ps[q][0])
        se = ps[bestp][1]['se']
        r = dict(target=name, h=h, cand=c, unit=unit, n={p: int(len(i)) for p, i in per.items()}, loss={p: m[p][c] for p in per}, best_rule={p: min(rules, key=lambda k: m[p][k]) for p in per},
                 best_rule_loss={p: min(m[p][k] for k in rules) for p in per}, gain={p: float(1 - m[p][c] / min(m[p][k] for k in rules)) for p in per}, pooled=dict(loss=mp[c], best_rule=bestp, best_rule_loss=mp[bestp], gain=float(1 - mp[c] / mp[bestp])),
                 p=float(ps[worst][0]), p_against=worst, p_detail={q: v[1] for q, v in ps.items()}, mde_gain_pct=[float(100 * v / mp[bestp]) for v in lib.mde(se, M2)], rules={p: m[p] for p in per})
        if plain:
            r['plain'] = plain(c, bestp, T)
        if extra:
            r['extra'] = {p: extra(c, i) for p, i in per.items() if p != 'dev' and len(i)}
        out.append(r)
    w = min(out, key=lambda r: -r['gain']['dev'])
    for r in out:
        r['dev_winner'] = r is w
    return out


def eval_targets(parts, log):
    ex = parts['ex']
    days = ex['days']
    rows = []
    # T1
    y, R, C = parts['T1']
    F = {**R, **C}
    L = {k: np.abs(y - v) for k, v in F.items()}
    rows += judge('T1 span tomorrow', 1, days, L, list(R), list(C), '2014-01-01', log, 'points')
    # T2
    y, R, C, pin, cover = parts['T2']
    F = {**R, **C}
    L = {k: pin(v) for k, v in F.items()}
    rows += judge('T2 largest fall in 30 days', 30, days, L, list(R), list(C), '2014-01-01', log, 'points (pinball)', extra=lambda c, i: dict(share_below_q50_q90=cover(F[c], i), rule_all_past=cover(F['all past'], i), rule_last_365=cover(F['last 365 days'], i)))
    # T4
    for nm, (y, R, C) in zip(('T4 miner revenue 14 days, BTC', 'T4 miner revenue 14 days, USD'), parts['T4']):
        F = {**R, **C}
        L = {k: (y - v) ** 2 for k, v in F.items()}
        rows += judge(nm, 14, days, L, list(R), list(C), '2014-01-01', log, 'squared log', plain=lambda c, b, T, F=F, y=y: dict(median_abs_pct_model=float(100 * np.median(np.abs(np.expm1(F[c][T] - y[T])))), median_abs_pct_rule=float(100 * np.median(np.abs(np.expm1(F[b][T] - y[T]))))))
    # T5
    for h in (1, 7):
        y, R, C = parts['T5'][h]
        F = {**R, **C}
        L = {k: (y - v) ** 2 for k, v in F.items()}
        rows += judge(f'T5 volume, {h} day(s)', h, days, L, list(R), list(C), '2016-07-01', log, 'squared log', plain=lambda c, b, T, F=F, y=y: dict(median_abs_pct_model=float(100 * np.median(np.abs(np.expm1(F[c][T] - y[T])))), median_abs_pct_rule=float(100 * np.median(np.abs(np.expm1(F[b][T] - y[T]))))))
    # T3: one forecast per epoch
    T3 = parts['T3']
    assert (np.diff(T3.epoch) == 1).all(), 'epochs must be consecutive'
    rules, cands = ['none', 'allmean', 'last', 'last6', 'pace'], ['A1', 'A2']
    ok = T3[rules + cands + ['y', 'end']].notna().all(axis=1).to_numpy()
    d0 = np.array(days)[T3.day.to_numpy(int)]
    d1 = np.array([pd.Timestamp(v, unit='s').strftime('%Y-%m-%d') if np.isfinite(v) else '9999' for v in T3.end])
    per = {'dev': ok & (d1 <= '2019-12-31'), 'A': ok & (d0 >= '2020-01-01') & (d1 <= '2022-12-31'), 'B': ok & (d0 >= '2023-01-01') & (d1 <= '2026-12-22')}
    E = {k: (T3[k] - T3.y).abs().to_numpy() for k in rules + cands}
    m = {p: {k: float(E[k][i].mean()) for k in E} for p, i in per.items()}
    T = per['A'] | per['B']
    mp = {k: float(E[k][T].mean()) for k in E}
    bestp = min(rules, key=lambda k: mp[k])
    t3 = []
    for c in cands:
        ps = {}
        for q in rules:
            dd = E[q][T] - E[c][T]
            pw = float(stats.wilcoxon(dd, alternative='greater').pvalue)
            pb = lib.mbb(dd, 4)
            ps[q] = (max(pw, pb), dict(mean=float(dd.mean()), p_wilcoxon=pw, p_boot=pb, se=float(dd.std(ddof=1) / np.sqrt(len(dd)))))
        worst = max(ps, key=lambda q: ps[q][0])
        t3.append(dict(target='T3 difficulty change after the next', h='epoch', cand=c, unit='points', n={p: int(i.sum()) for p, i in per.items()}, loss={p: m[p][c] for p in per}, best_rule={p: min(rules, key=lambda k: m[p][k]) for p in per},
                       best_rule_loss={p: min(m[p][k] for k in rules) for p in per}, gain={p: float(1 - m[p][c] / min(m[p][k] for k in rules)) for p in per}, pooled=dict(loss=mp[c], best_rule=bestp, best_rule_loss=mp[bestp], gain=float(1 - mp[c] / mp[bestp])),
                       p=float(ps[worst][0]), p_against=worst, p_detail={q: v[1] for q, v in ps.items()}, mde_gain_pct=[float(100 * v / mp[bestp]) for v in lib.mde(ps[bestp][1]['se'], M2)], rules={p: m[p] for p in per}))
    w = min(t3, key=lambda r: -r['gain']['dev'])
    for r in t3:
        r['dev_winner'] = r is w
    rows += t3
    assert len(rows) == M2
    hp = lib.holm([r['p'] for r in rows])
    log('\n=== OTHER TARGETS. gain = reduction of the loss against the best simple rule of the same period, in %')
    log('target                               cand   n dev/A/B          gain dev      A      B   pooled | loss model -> best rule (pooled)       | p      Holm  against        | verdict')
    for r, p in zip(rows, hp):
        r['holm'] = float(p)
        r['lower_both_halves'] = bool(r['gain']['A'] > 0 and r['gain']['B'] > 0)
        r['pass'] = bool(r['lower_both_halves'] and p < 0.05)
        g = r['gain']
        log(f"{r['target']:36s} {r['cand']}{'*' if r['dev_winner'] else ' '} {r['n']['dev']:5d}/{r['n']['A']:4d}/{r['n']['B']:4d}   {100 * g['dev']:7.2f} {100 * g['A']:6.2f} {100 * g['B']:6.2f} {100 * r['pooled']['gain']:7.2f} | {r['pooled']['loss']:.5g} -> {r['pooled']['best_rule_loss']:.5g} ({r['pooled']['best_rule']}; {r['unit']}) | {r['p']:.4f} {p:.4f} {r['p_against']:14s} | {'PASS' if r['pass'] else 'fail'} {json.dumps(r.get('plain') or r.get('extra') or '')[:160]}")
    return rows


def main():
    mode = sys.argv[1]
    log = lambda *a: print(*a, flush=True)
    if mode == 'real':
        raw = panel.load(sys.argv[2], log)
        panel.derive(raw, log)
    else:
        raw = panel.synthetic(int(sys.argv[2]), float(sys.argv[3]))
    F, parts = forecasts(raw)
    days = raw['dates']
    ex = parts['ex']
    if mode == 'real':
        K = 86400e12 / 2 ** 32
        ep, st = lib.epoch_states(ex['adj'], ex['height'], ex['close_sec'])
        ratio = ex['R'] / ((raw['iss'] + raw['fee']) / raw['blk'] * K / st['D'])
        i = np.isfinite(ratio)
        log('revenue per hash: Coin Metrics against reward x 86400 / (difficulty x 2^32): median ratio %.4f, share within 1%%: %.3f' % (np.median(ratio[i]), np.mean(np.abs(ratio[i] - 1) < 0.01)))
    rows1 = eval_direction(days, parts['btc'], parts['D'], parts['E'], parts['L'], log)
    rows2 = eval_targets(parts, log)
    look = {}
    for cut in ('2021-06-30', '2024-06-30'):
        Fc, _ = forecasts(panel.corrupt(raw, cut))
        bad, changed, cnt = same(F, Fc, days.index(cut))
        look[cut] = dict(series=len(F), forecasts_up_to_cut=cnt, series_changed_before_cut=bad, series_changed_after_cut=changed)
        log(f'\nLOOK-AHEAD CHECK, inputs after {cut} replaced by noise: {len(F)} forecast series, {cnt} forecasts up to the cut, changed before the cut: {bad or "none"}; series that changed after the cut: {changed}')
    res = dict(direction=rows1, targets=rows2, look_ahead=look, family_sizes=dict(direction=M1, targets=M2), last_day=days[-1])
    if mode == 'real':
        json.dump(res, open(sys.argv[3], 'w'), indent=1, default=float)
    return res


if __name__ == '__main__':
    main()
