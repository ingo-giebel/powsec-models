"""Losses, tests and verdicts as fixed in PROTOCOL.md."""
import numpy as np, pandas as pd
from scipy import stats
from sklearn.metrics import roc_auc_score
import models as m, forecast as fc
from forecasts import SWING
Z80, DRAWS = stats.norm.ppf(.8), 9999
PRICE = {"dev": ("2016-07-01", "2019-12-31"), "A": ("2020-01-01", "2022-12-31"), "B": ("2023-01-01", "2026-12-22")}
NET = PRICE | {"dev": ("2015-01-01", "2019-12-31")}

def newey_west(d, h, lags):
    n, u = len(d), d - d.mean(); v = u @ u + 2 * sum((1 - k / (lags + 1)) * (u[k:] @ u[:-k]) for k in range(1, lags + 1))
    se = np.sqrt(v) / n / np.sqrt((n + 1 - 2 * h + h * (h - 1) / n) / n); return float(stats.t.sf(d.mean() / se, n - 1)), float(se)

IDX = {}
def bootstrap(d, block):
    n = len(d); k = -(-n // block); last = n - (k - 1) * block
    if (n, block) not in IDX: IDX[n, block] = np.random.default_rng(m.SEED).integers(0, n - block + 1, (DRAWS, k))
    i = IDX[n, block]; c = np.r_[0, np.cumsum(d - d.mean())]
    b = ((c[i[:, :-1] + block] - c[i[:, :-1]]).sum(1) + c[i[:, -1] + last] - c[i[:, -1]]) / n; b = b - b.mean()
    return float((1 + (b >= d.mean()).sum()) / (DRAWS + 1)), float(b.std())

def test(d, h=1, block=28):
    """One-sided p for a positive mean of d (gain): the larger of both tests, and the larger standard error."""
    p1, s1 = newey_west(d, h, max(2 * (h - 1), 7)); p2, s2 = bootstrap(d, block); return dict(p=max(p1, p2), p_nw=p1, p_boot=p2, se=max(s1, s2))

def holm(p):
    o = np.argsort(p); out, r = np.empty(len(p)), 0
    for k, i in enumerate(o): r = max(r, (len(p) - k) * p[i]); out[i] = min(1, r)
    return out

def judge(target, loss, rules, present, cands, per, h=1, block=28, relative=True, extra=None):
    """loss: name -> series; per: period -> index. Chooses on dev, tests every candidate, marks the chosen one."""
    ok = np.all([np.isfinite(loss[k]) for k in (*rules, present, *cands)], 0); missing = {p: int((~ok[v]).sum()) for p, v in per.items()}; per = {p: v[ok[v]] for p, v in per.items()}; per["AB"] = np.r_[per["A"], per["B"]]
    mean = {p: {k: float(loss[k][v].mean()) for k in loss} for p, v in per.items()}; chosen = min(cands, key=lambda k: mean["dev"][k])
    best = {p: min(rules, key=mean[p].get) for p in per}; unit = lambda p, o, k: (100 * (1 - mean[p][k] / mean[p][o])) if relative else 100 * (mean[p][o] - mean[p][k])
    rows = {}
    for k in cands:
        T = {o: test((loss[o] - loss[k])[per["AB"]], h, block) for o in (*rules, present)}; R = max(rules, key=lambda o: T[o]["p"]); scale = lambda o: 100 / mean["AB"][o] if relative else 100.; b = best["AB"]
        mde = lambda o, a: float((stats.norm.ppf(1 - a) + Z80) * T[o]["se"] * scale(o))
        rows[k] = dict(gain_rule={p: unit(p, best[p], k) for p in per}, gain_present={p: unit(p, present, k) for p in per}, p_present=T[present]["p"], p_rules=T[R]["p"], hardest_rule=R, p_better=max(T[present]["p"], T[R]["p"]),
                       p_split={o: {q: T[o][q] for q in ("p_nw", "p_boot")} for o in (b, present)}, detectable_rule=[mde(b, .05), mde(b, .05 / 7)], detectable_present=[mde(present, .05), mde(present, .05 / 7)],
                       p_present_by_period={p: test((loss[present] - loss[k])[per[p]], h, block)["p"] for p in ("A", "B")}, p_rules_by_period={p: max(test((loss[o] - loss[k])[per[p]], h, block)["p"] for o in rules) for p in ("A", "B")},
                       lower_than_rules=all(mean[p][k] < mean[p][best[p]] for p in "AB"), lower_than_present=all(mean[p][k] < mean[p][present] for p in "AB"))
    return dict(target=target, chosen=chosen, n={p: len(v) for p, v in per.items()}, dropped=missing, unit="percent of the loss" if relative else "hundredths of FZ0", best_rule=best, mean_loss=mean, candidates=rows)

def spans(days, periods, h):
    ix = {d: i for i, d in enumerate(days)}; return {p: np.arange(ix[a], ix[b] - h + 1) for p, (a, b) in periods.items()}

fz0 = lambda y, f, a: np.where(y <= f[:, 0], (f[:, 0] - y) / (-a * f[:, 1]), 0) + f[:, 0] / f[:, 1] + np.log(-f[:, 1]) - 1
tick = lambda y, q, a: np.where(y >= q, a * (y - q), (a - 1) * (y - q))

def exceedances(hit, a):
    """Kupiec, Christoffersen independence and joint test."""
    n, x = len(hit), int(hit.sum()); L = lambda k, m_, p: (k * np.log(p) if k else 0) + ((m_ - k) * np.log(1 - p) if m_ - k else 0)
    uc = 2 * (L(x, n, x / n) - L(x, n, a)); i, j = hit[:-1], hit[1:]; n0, n1, a01, a11 = int((~i).sum()), int(i.sum()), int((~i & j).sum()), int((i & j).sum()); p = (a01 + a11) / (n - 1)
    ind = 2 * (L(a01, n0, a01 / n0) + (L(a11, n1, a11 / n1) if n1 else 0) - L(a01 + a11, n - 1, p)); s = stats.chi2.sf
    return dict(n=n, expected=round(a * n, 1), exceedances=x, percent=100 * x / n, kupiec_p=float(s(uc, 1)), independence_p=float(s(ind, 1)), joint_p=float(s(uc + ind, 2)))

def swing_target(P, F, h):
    names = [k for t, hh, k in (q for q in F if q[0] == "S") if hh == h]; rules = [k for k in names if k not in SWING and k != "present model"]; f = {k: F["S", h, k] for k in names}; y = fc.later_mean(P.var, h); per = spans(P.days, PRICE, h)
    R = judge(f"S{h}", {k: fc.qlike(y, v) for k, v in f.items()}, rules, "present model", SWING, per, h); points = lambda a, b: np.abs(100 * np.sqrt(a) - 100 * np.sqrt(b)); per["AB"] = np.r_[per["A"], per["B"]]
    R["points"] = {p: {k: dict(average=float(points(y, v)[i].mean()), median=float(np.median(points(y, v)[i])), bias=float((np.sqrt(v) - np.sqrt(y))[i].mean() * 100)) for k, v in f.items()} for p, i in per.items()}
    typical = {k: m.rescale(v, y, h, P.s, how="median", least=100) for k, v in f.items()}
    R["typical_day"] = judge(f"S{h} typical", {k: points(y, v) for k, v in typical.items()}, rules, "present model", SWING, {p: per[p] for p in PRICE}, h); R["typical_day"]["median_points"] = {p: {k: float(np.median(points(y, v)[i])) for k, v in typical.items()} for p, i in per.items()}
    rv = fc.later_mean(np.where(np.isfinite(P.rv), P.rv, 0), h); on_rv = {k: m.rescale(v, rv, h, P.s) for k, v in f.items()}
    R["rv_outcome"] = judge(f"S{h} on RV", {k: fc.qlike(rv, v) for k, v in on_rv.items()}, rules, "present model", SWING, {p: per[p] for p in PRICE}, h)
    why = {}
    for k in (*SWING, "present model", R["best_rule"]["AB"]):
        why[k] = {}
        for p in ("A", "B", "AB"):
            i = per[p]; ratio = y[i] / f[k][i]; g = fc.qlike(y, f["present model"])[i] - fc.qlike(y, f[k])[i]; s = np.sort(g); base = fc.qlike(y, f["present model"])[i]
            why[k][p] = dict(mean_ratio=float(ratio.mean()), qlike_best_constant=float(np.log(ratio.mean()) - np.log(ratio).mean()), log_correlation=float(np.corrcoef(np.log(y[i]), np.log(f[k][i]))[0, 1]),
                             gain_present_without_5_best=float(100 * s[:-5].sum() / base.sum()), gain_present_without_5_worst=float(100 * s[5:].sum() / base.sum()))
    R["why"] = why; return R

def limit_target(F, k, choice=None):
    """V5 or V1. Average (candidate 4) uses the best of 1 to 3 on Bitcoin's development years."""
    P, a = F["prices"], m.ALPHAS[k]; rules = ["all days", "all days, weekday", "last 365 days", "last 365 days, weekday"]; first3 = ["GJR, past surprises", "GJR, extreme-value tail", "CAViaR"]; year = "last 365 days, weekday" if k == "V5" else "last 365 days"
    names = [*rules, "present model", *first3]; coins = ["btc", *sorted(c for t, c in (q for q in F if q[0] == "coin"))]; days = {"btc": P.days} | {c: F["coin", c]["days"] for c in coins[1:]}; ret = {"btc": P.ret} | {c: F["coin", c]["ret"] for c in coins[1:]}
    per = spans(P.days, PRICE, 1); y = {c: np.r_[ret[c][1:], np.nan] for c in coins}; f = {c: {q: F["V", c, k, q] for q in names} for c in coins}; L = {q: fz0(y["btc"], f["btc"][q], a) for q in names}; ok = np.all([np.isfinite(L[q]) for q in names], 0)
    pick = min(first3, key=lambda q: L[q][per["dev"][ok[per["dev"]]]].mean()) if choice is None else choice
    for c in coins: f[c]["Average"] = (f[c][pick] + f[c][year]) / 2
    cands = [*first3, "Average"]; names = [*names, "Average"]; loss = {c: {q: fz0(y[c], f[c][q], a) for q in names} for c in coins}
    R = judge(f"{k} Bitcoin", loss["btc"], rules, "present model", cands, per, relative=False); R["average_of"] = [pick, year]
    # six coins: mean loss per calendar day over all coins with 500 days of history
    pooled = {}
    for q in names:
        T = pd.DataFrame({c: pd.Series(np.where(np.arange(len(days[c])) >= (0 if c == "btc" else 500), loss[c][q], np.nan), index=days[c]) for c in coins}).reindex(P.days); pooled[q] = T.mean(axis=1).to_numpy()
    R["six_coins"] = judge(f"{k} six coins", pooled, rules, "present model", cands, per, relative=False); per["AB"] = np.r_[per["A"], per["B"]]
    R["tick_loss_percent"] = {p: {q: float(100 * tick(y["btc"], f["btc"][q][:, 0], a)[i].mean()) for q in names} for p, i in per.items()}; R["exceedances"] = {p: {q: exceedances((y["btc"] <= f["btc"][q][:, 0])[i], a) for q in names} for p, i in per.items()}
    R["mean_limit_percent"] = {p: {q: [float(100 * f["btc"][q][i, j].mean()) for j in (0, 1)] for q in names} for p, i in per.items()}; R["mean_beyond_percent"] = {p: {q: [float(100 * y["btc"][i][y["btc"][i] <= f["btc"][q][i, 0]].mean()), float(100 * f["btc"][q][i, 1][y["btc"][i] <= f["btc"][q][i, 0]].mean())] for q in names} for p, i in per.items()}
    R["coins"] = {}
    hits = {}
    for c in coins:
        i = np.array([j for j, d in enumerate(days[c]) if "2020-01-01" <= d < PRICE["B"][1] and j >= (0 if c == "btc" else 500)]); i = i[np.isfinite(loss[c]["present model"][i])]
        b = min(rules, key=lambda q: loss[c][q][i].mean()); R["coins"][c] = dict(n=len(i), best_rule=b, gain_rule={q: float(100 * (loss[c][b][i].mean() - loss[c][q][i].mean())) for q in (*cands, "present model")}, exceedances={q: exceedances((y[c] <= f[c][q][:, 0])[i], a) for q in names})
        hits[c] = pd.Series((y[c] <= f[c]["present model"][:, 0])[i], index=[days[c][j] for j in i])
    H = pd.DataFrame(hits); bad = H[H["btc"] == True]; R["joint_falls"] = {c: dict(on_bitcoin_exceedances=float(bad[c].dropna().astype(float).mean()), always=float(H[c].dropna().astype(float).mean())) for c in coins[1:]}
    return R

def event_target(name, event, f, rules, present, cands, per, h, block=28):
    loss = {k: (v - event)**2 for k, v in f.items()}; R = judge(name, loss, rules, present, cands, per, h, block); per = dict(per); per["AB"] = np.r_[per["A"], per["B"]]; R["event_percent"] = {p: float(100 * np.nanmean(event[i])) for p, i in per.items()}; R["fifths"], R["auc"], R["stated_percent"] = {}, {}, {}
    for p, i in per.items():
        i = i[np.isfinite(event[i])]; R["fifths"][p], R["auc"][p] = {}, {}
        for k in (*cands, present):
            o = i[np.argsort(f[k][i], kind="stable")]; q = np.array_split(o, 5); R["fifths"][p][k] = [[float(100 * f[k][g].mean()), float(100 * event[g].mean())] for g in q]
            R["auc"][p][k] = float(roc_auc_score(event[i], f[k][i])) if 0 < event[i].sum() < len(i) else None
        R["stated_percent"][p] = {k: float(100 * v[i].mean()) for k, v in f.items()}
    return R

def everything(F, choices=None):
    P, out = F["prices"], {}; c = choices or {}
    for h in (1, 7): out[f"S{h}"] = swing_target(P, F, h)
    for k in ("V5", "V1"): out[k] = limit_target(F, k)
    best = out["S7"]["chosen"]; f = {k[1]: v for k, v in F.items() if k[0] == "F7" and len(k) == 2} | {"Best swing model": F["F7", "swing", 7, best]}; cands = ["Paths, GJR", "Best swing model", "Self-exciting", "Boosting"]
    out["F7"] = event_target("F7", F["event", "F7"], f, ["past frequency", "last 365 days"], "present model", cands, spans(P.days, PRICE, 7), 7); out["F7"]["best_swing_model"] = best
    # D5: one row per epoch, mean Brier over its daily closes
    T = F["D5"]; T = T[np.isfinite(T["actual"])]; names = ["past frequency", "last 26 epochs", "pace, yes/no", "ten minutes, yes/no", "pace with chance", "Published distribution", "Past surprises"]; ep = sorted(set(T["epoch"])); g = T["epoch"].to_numpy(); ev = T["event"].to_numpy(float)
    L = {k: pd.Series((T[k].to_numpy() - ev)**2).groupby(g).mean().reindex(ep).to_numpy() for k in names}; first = T.groupby("epoch")["day"].min().reindex(ep).tolist(); last = T.groupby("epoch")["day"].max().reindex(ep).tolist()
    per = {p: np.array([i for i in range(len(ep)) if a <= first[i] and last[i] < b]) for p, (a, b) in NET.items()}
    R = out["D5"] = judge("D5", L, ["past frequency", "last 26 epochs"], "pace, yes/no", ["Published distribution", "Past surprises"], per, 1, 2); per["AB"] = np.r_[per["A"], per["B"]]
    e = T.groupby("epoch")["event"].first().reindex(ep).to_numpy(float); R["event_count"] = {p: [int(e[i].sum()), len(i)] for p, i in per.items()}; R["against_pace_with_chance"] = {k: dict(gain={p: float(100 * (1 - L[k][i].mean() / L["pace with chance"][i].mean())) for p, i in per.items()}, **test((L["pace with chance"] - L[k])[per["AB"]], 1, 2)) for k in ("Published distribution", "Past surprises")}
    stage = np.minimum((T["blocks"].to_numpy() / fc.EPOCH * 4).astype(int), 3); inside = {p: np.isin(g, np.array(ep)[i]) for p, i in per.items()}; R["brier_by_quarter_of_epoch"] = {p: {k: [float(((T[k].to_numpy() - ev)**2)[inside[p] & (stage == s)].mean()) for s in range(4)] for k in names} for p in per}
    R["fifths"] = {p: {k: [[float(100 * T[k].to_numpy()[j].mean()), float(100 * ev[j].mean()), len(j)] for lo, hi in ((0, .05), (.05, .2), (.2, .5), (.5, .8), (.8, 1.01)) for j in [np.flatnonzero(inside[p] & (T[k].to_numpy() >= lo) & (T[k].to_numpy() < hi))] if len(j)] for k in ("Published distribution", "Past surprises", "pace with chance")} for p in per}
    f = {k[1]: v for k, v in F.items() if k[0] == "B7" and k[1] != "days"}; out["B7"] = event_target("B7", F["event", "B7"], f, ["past frequency", "last 365 days"], "present: Poisson 144", [f"Power of {k} days" for k in (7, 14, 28)], spans(F["B7", "days"], NET, 7), 7)
    ch = F["info", "chance"]; out["B7"]["chance"] = ch | {f"share_of_observed_{p}": {q: 100 * ch[q] / (out["B7"]["event_percent"][p] / 100) for q in ("poisson_144", "with_adjustments")} for p in ("dev", "A", "B", "AB")}
    verdicts(out); return out

def verdicts(out):
    order = ["S1", "S7", "V5", "V1", "F7", "D5", "B7"]; pick = {}
    for t in order:
        c = out[t]["chosen"]; r = (out[t]["six_coins"] if t == "V1" else out[t])["candidates"][c]; own = out[t]["candidates"][c]; pick[t] = dict(candidate=c, p_better=r["p_better"], p_useful=r["p_rules"], below_rules=r["lower_than_rules"] and own["lower_than_rules"], below_present=r["lower_than_present"] and own["lower_than_present"])
    hb, hu = holm(np.array([pick[t]["p_better"] for t in order])), holm(np.array([pick[t]["p_useful"] for t in order])); both = holm(np.array([pick[t]["p_better"] for t in order] + [pick[t]["p_useful"] for t in order]))
    for i, t in enumerate(order):
        q = pick[t]; q |= dict(holm_better=float(hb[i]), holm_useful=float(hu[i]), holm14_better=float(both[i]), holm14_useful=float(both[i + 7])); q["verdict"] = "better" if q["below_rules"] and q["below_present"] and hb[i] < .05 else "useful, not better" if q["below_rules"] and hu[i] < .05 else "failed"
    out["verdicts"] = pick
