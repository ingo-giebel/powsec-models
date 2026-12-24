"""Stage 2: procedures C1 to C7, tests, verdicts, model confidence set, explanations.
usage: combine.py TAG [OUTFILE]   (writes out/TAG/results.json or OUTFILE, and forecasts.npz)
"""
import glob
import json
import os
import sys

import numpy as np
import pandas as pd
from scipy import stats

import prep
from configs import ARCH, CONFIGS, NETWORKS

HEADS = prep.HEADS
HOR = {"gk1": 1, "gk7": 7, "rv1": 1, "rv7": 7}
TG = {"gk1": "gk", "gk7": "gk", "rv1": "rv", "rv7": "rv"}
PERIOD = {"A": ("2020-01-01", "2022-12-31"), "B": ("2023-01-01", "2026-12-22")}
SEED, BLOCK, DRAWS = 20261224, 28, 9999
FAMILY = 12
PROC = ("C1", "C2", "C3", "C4", "C5", "C6")
_draws = {}


def qlike(y, f):
    r = y / f
    return r - np.log(r) - 1


def newey_west(d, h):
    n, u = len(d), d - d.mean()
    lags = max(2 * (h - 1), 7)
    v = u @ u + 2 * sum((1 - k / (lags + 1)) * (u[k:] @ u[:-k]) for k in range(1, lags + 1))
    se = np.sqrt(max(v, 1e-300)) / n
    t = d.mean() / se * np.sqrt((n + 1 - 2 * h + h * (h - 1) / n) / n)
    return float(stats.t.sf(t, n - 1)), float(se)


def boot_index(n, draws=DRAWS):
    if (n, draws) not in _draws:
        rng = np.random.default_rng(SEED)
        blocks = -(-n // BLOCK)
        start = rng.integers(0, n - BLOCK + 1, (draws, blocks))
        _draws[n, draws] = (start[:, :, None] + np.arange(BLOCK)).reshape(draws, -1)[:, :n].astype(np.int32)
    return _draws[n, draws]


def bootstrap(d):
    means = d[boot_index(len(d))].mean(1) - d.mean()
    return float((1 + (means >= d.mean()).sum()) / (DRAWS + 1))


def p_one_sided(d, h):
    """Larger of Newey-West and block-bootstrap p for a positive mean of d."""
    p, se = newey_west(d, h)
    return max(p, bootstrap(d)), se


def holm(p):
    p = np.asarray(p, float)
    out, running = np.empty(len(p)), 0
    for k, i in enumerate(np.argsort(p)):
        running = max(running, (len(p) - k) * p[i])
        out[i] = min(1, running)
    return out


def mcs(L, names, alpha=0.10, draws=2000):
    """Model confidence set of Hansen, Lunde and Nason (2011), T_max statistic, moving-block
    bootstrap. Returns the p value of every model; the set is p >= alpha."""
    n, M = L.shape
    idx = boot_index(n, draws)
    boot = np.column_stack([L[idx, j].mean(1) for j in range(M)])
    mean = L.mean(0)
    alive, p_of, running = list(range(M)), {}, 0.0
    while len(alive) > 1:
        d = mean[alive] - mean[alive].mean()
        bd = boot[:, alive] - boot[:, alive].mean(1, keepdims=True) - d
        sd = np.sqrt((bd**2).mean(0)) + 1e-300
        t = d / sd
        p = float(((bd / sd).max(1) >= t.max()).mean())
        running = max(running, p)
        worst = alive[int(np.argmax(t))]
        p_of[names[worst]] = running
        alive.remove(worst)
    p_of[names[alive[0]]] = 1.0
    return p_of


def members(tag, name, n, days_index, coin="btc"):
    """Log forecasts of all members on the coin's daily index [n, E, 4], and fit records."""
    suffix = "" if coin == "btc" else "@" + coin
    files = sorted(glob.glob(os.path.join(prep.OUT, tag, f"{name}@????{suffix}.npz")))
    out, info = None, []
    for path in files:
        with np.load(path, allow_pickle=False) as z:
            lf = z["logf"]
            if out is None:
                out = np.full((n, lf.shape[1], 4), np.nan)
            out[[days_index[d] for d in z["days"]]] = lf
            info.append({"year": int(os.path.basename(path).split("@")[1][:4]), "seconds": float(z["seconds"]), "parameters": int(z["parameters"]),
                         "train_rows": int(z["train_rows"]), "epochs": z["epochs"].mean(0).round(2).tolist(),
                         "zero_epoch_share": (z["epochs"] == 0).mean(0).round(3).tolist()})
    return out, info


def expanding_ols(X, y, h, first, least=250):
    """Daily refit: forecast at t from a regression on all rows j <= t - h (outcome known)."""
    n = len(y)
    out = np.full(n, np.nan)
    ok = np.isfinite(X).all(1) & np.isfinite(y)
    Z = np.column_stack([np.ones(n), X])
    for t in range(first, n):
        k = ok[: t - h + 1]
        if k.sum() < least or not np.isfinite(X[t]).all():
            continue
        A, b = Z[: t - h + 1][k], y[: t - h + 1][k]
        beta = np.linalg.lstsq(A, b, rcond=None)[0]
        e = b - A @ beta
        out[t] = np.exp(Z[t] @ beta + e.var(ddof=len(beta)) / 2)
    return out


def geo(fs):
    return np.exp(np.mean([np.log(f) for f in fs], 0))


def build_forecasts(tag, coin_name="btc", configs=None, verbose=True):
    """Every forecast series per head on the coin's daily index: {head: {name: array}}."""
    coins = prep.get(tag)
    c = coins[coin_name]
    n, days = len(c["days"]), c["days"]
    di = {d: i for i, d in enumerate(days)}
    Y = {h: c["y"][:, k] for k, h in enumerate(HEADS)}
    F = {h: {} for h in HEADS}
    info, mem = {}, {}
    for k, h in enumerate(HEADS):
        for name, v in c["stat"][TG[h]].items():
            if HOR[h] in v:  # weekday rules exist for one day only
                F[h][name] = v[HOR[h]]
    for name in (configs or CONFIGS):
        if name in os.environ.get("COMBINE_SKIP", "").split(","):  # rehearsal on partial output only
            continue
        lf, inf = members(tag, name, n, di, coin_name)
        if lf is None:
            continue
        info[name], mem[name] = inf, lf
        f = np.exp(lf).mean(1)
        for k, h in enumerate(HEADS):
            F[h][name] = f[:, k]
            if CONFIGS[name]["kind"] == "level":
                F[h][name + " (no online level)"] = f[:, k]
                F[h][name] = prep.online_level(f[:, k], Y[h], HOR[h])
    for name in ("pooled-large", "large-solo", "pooled-nofinetune"):
        lf, inf = members(tag, name, n, di, coin_name)
        if lf is not None:
            info[name], mem[name] = inf, lf
            for k, h in enumerate(HEADS):
                F[h][name] = np.exp(lf).mean(1)[:, k]
    nets = [x for x in NETWORKS if x in F["gk1"]]
    choice = {}
    year = np.array([int(d[:4]) for d in days])
    for h in HEADS:
        f, hor, y = F[h], HOR[h], Y[h]
        archs = sorted({CONFIGS[x]["arch"] for x in nets})
        for a in archs:
            f[f"arch {a}"] = geo([f[x] for x in nets if CONFIGS[x]["arch"] == a])
        f["C2"] = geo([f[f"arch {a}"] for a in archs])
        f["stat average (9)"] = geo([f[x] for x in prep.GATE])
        f["C3"] = geo([f[f"arch {a}"] for a in archs] + [f[x] for x in prep.GATE])
        if "gate-16" in f:
            f["C4"] = f["gate-16"]
        f["C5"] = prep.online_level(f["C3"], y, hor)
        f["stat average (9) + online level"] = prep.online_level(f["stat average (9)"], y, hor)
        f["published formula + online level"] = prep.online_level(f["published formula"], y, hor)
        if "pooled-large" in f:
            f["C6"] = f["pooled-large"]
        # C1: the single network with the lowest loss on all origins whose outcome was known before January 1
        loss = {x: qlike(y, f[x]) for x in nets}
        c1 = np.full(n, np.nan)
        choice[h] = {}
        for yr in sorted(set(year[np.isfinite(f["C2"])])):
            past = np.flatnonzero((year < yr) & np.isfinite(np.column_stack([loss[x] for x in nets])).all(1))
            past = past[[days[j + hor] <= f"{yr - 1}-12-31" for j in past]] if len(past) else past
            pick = min(nets, key=lambda x: np.nanmean(loss[x][past])) if len(past) >= 100 else None
            choice[h][int(yr)] = pick
            c1[year == yr] = (f[pick] if pick else f["C2"])[year == yr]
        f["C1"] = c1
        # C7 (period B only): C3 plus implied volatility, and its opponents
        if "dvol_var" in c and TG[h] == "gk":
            ldv = np.log(c["dvol_var"])
            first = int(np.argmax(np.isfinite(ldv)))
            ly = np.log(y)
            f["C7"] = expanding_ols(np.column_stack([np.log(f["C3"]), ldv]), ly, hor, first)
            f["C3 recalibrated (no DVOL)"] = expanding_ols(np.log(f["C3"])[:, None], ly, hor, first)
            lrv = [np.log(prep.rmean(c["rv"], k)) for k in (1, 7, 30)]
            tom = (c["wd"] + 1) % 7
            loss_ = np.minimum(np.nan_to_num(c["ret"]), 0)
            common = ([tom == 5, tom == 6, tom == 0] if hor == 1 else []) + [loss_, prep.rmean(loss_, 7) * 7]
            f["HAR + DVOL"] = expanding_ols(np.column_stack(lrv + common + [ldv]), ly, hor, first)
            f["HAR, same window (no DVOL)"] = expanding_ols(np.column_stack(lrv + common), ly, hor, first)
    return c, F, Y, info, mem, choice


def sets(c, hor):
    days = c["days"]
    out = {}
    for p, (a, b) in PERIOD.items():
        i0 = int(np.searchsorted(days, a))  # first day on or after the start (a coin may begin later)
        i1 = days.index(b) if b in days else int(np.searchsorted(days, b)) - 1
        out[p] = np.arange(i0, max(i0, i1 - hor + 1))
    out["A+B"] = np.concatenate([out["A"], out["B"]])
    return out


def gain(lo, lc, idx):
    return float(100 * (1 - lc[idx].mean() / lo[idx].mean()))


def versus(lo, lc, S, hor):
    d = (lo - lc)[S["A+B"]]
    p, se = p_one_sided(d, hor)
    base = lo[S["A+B"]].mean()
    return {"gain": {k: gain(lo, lc, v) for k, v in S.items()}, "p": p,
            "detectable_5pct": float(100 * (1.645 + 0.84) * se / base), "detectable_holm": float(100 * (stats.norm.isf(0.05 / FAMILY) + 0.84) * se / base),
            "lower_in_A_and_B": bool(lc[S["A"]].mean() < lo[S["A"]].mean() and lc[S["B"]].mean() < lo[S["B"]].mean())}


def verdicts(c, F, Y, procedures=PROC):
    """12 tests per outcome (6 procedures x 2 horizons), Holm within the outcome."""
    R = {}
    for tg in ("gk", "rv"):
        rows = []
        for h in (f"{tg}1", f"{tg}7"):
            f, y, hor = F[h], Y[h], HOR[h]
            S = sets(c, hor)
            ok = np.isfinite(np.column_stack([f[k] for k in f if k in procedures or k.startswith("rule") or k in ("published formula", "HAR-RV")])[S["A+B"]]).all(1)
            assert ok.all(), (h, int((~ok).sum()))
            L = {k: qlike(y, v) for k, v in f.items()}
            rules = [k for k in f if k.startswith("rule: ")]
            opp = ["published formula"] + rules + (["HAR-RV"] if tg == "rv" else [])
            for pr in procedures:
                if pr not in f:
                    continue
                r = {"procedure": pr, "head": h, "cases": {k: int(len(v)) for k, v in S.items()},
                     "loss": {k: float(L[pr][v].mean()) for k, v in S.items()}}
                r["vs_present"] = versus(L["published formula"], L[pr], S, hor)
                best = {k: min(rules, key=lambda x: L[x][v].mean()) for k, v in S.items()}
                r["best_rule"] = best
                r["vs_best_rule"] = {k: gain(L[best[k]], L[pr], v) for k, v in S.items()}
                each = {o: versus(L[o], L[pr], S, hor) for o in opp}
                r["p_rules"] = max(each[o]["p"] for o in rules)
                r["p_better"] = max(each[o]["p"] for o in opp)
                r["lower_than_all"] = all(each[o]["lower_in_A_and_B"] for o in opp)
                r["lower_than_rules"] = all(each[o]["lower_in_A_and_B"] for o in rules)
                r["detectable_vs_rule"] = each[best["A+B"]]["detectable_5pct"]
                if tg == "rv":
                    r["vs_HAR-RV"] = each["HAR-RV"]
                for o in ("HAR two regimes", "Average of eight", "stat average (9)"):
                    r["vs " + o] = versus(L[o], L[pr], S, hor)
                if tg == "rv":  # root mean squared error of the variance, relative to HAR-RV, as in Huang and others
                    rm = lambda k, v: float(np.sqrt(np.mean((y[v] - f[k][v]) ** 2)))  # noqa: E731
                    r["rmse_gain_vs_HAR-RV"] = {k: 100 * (1 - rm(pr, v) / rm("HAR-RV", v)) for k, v in S.items()}
                    r["rmse_gain_vs_present"] = {k: 100 * (1 - rm(pr, v) / rm("published formula", v)) for k, v in S.items()}
                rows.append(r)
        hb = holm([r["p_better"] for r in rows])
        hr = holm([r["p_rules"] for r in rows])
        for r, a, b in zip(rows, hb, hr):
            r["holm_better"], r["holm_rules"] = float(a), float(b)
            if r["lower_than_all"] and a < 0.05:
                r["verdict"] = "better"
            elif r["lower_than_rules"] and b < 0.05:
                r["verdict"] = "useful, not better"
            else:
                r["verdict"] = "failed"
            sa = r["vs Average of eight"] if r["head"].endswith("7") else r["vs HAR two regimes"]
            beats_pub = r["vs_present"]["lower_in_A_and_B"] and r["vs_present"]["p"] < 0.05
            beats_stat = sa["lower_in_A_and_B"] and sa["p"] < 0.05
            r["against_round4_statistical"] = ("beats it" if beats_stat else "gain not due to the network" if beats_pub else "no gain over the published model shown")
        R[tg] = rows
    return R


def c7_tests(c, F, Y):
    out = []
    for h in ("gk1", "gk7"):
        f, y, hor = F[h], Y[h], HOR[h]
        if "C7" not in f:
            continue
        S = {"B": sets(c, hor)["B"]}
        L = {k: qlike(y, v) for k, v in f.items()}
        rules = [k for k in f if k.startswith("rule: ")]
        opp = ["published formula", "HAR + DVOL"] + rules
        r = {"head": h, "cases": int(len(S["B"])), "missing": int((~np.isfinite(f["C7"][S["B"]])).sum()), "loss": float(L["C7"][S["B"]].mean())}
        for o in opp + ["C3", "C3 recalibrated (no DVOL)", "HAR, same window (no DVOL)", "Average of eight", "HAR two regimes"]:
            d = (L[o] - L["C7"])[S["B"]]
            p, se = p_one_sided(d, hor)
            r["vs " + o] = {"gain_B": gain(L[o], L["C7"], S["B"]), "p": p, "detectable_5pct": float(100 * 2.485 * se / L[o][S["B"]].mean())}
        r["p_better"] = max(r["vs " + o]["p"] for o in opp)
        r["lower_than_all"] = all(r["vs " + o]["gain_B"] > 0 for o in opp)
        d = (L["HAR, same window (no DVOL)"] - L["HAR + DVOL"])[S["B"]]
        r["DVOL added to HAR"] = {"gain_B": gain(L["HAR, same window (no DVOL)"], L["HAR + DVOL"], S["B"]), "p": p_one_sided(d, hor)[0]}
        out.append(r)
    for r, a in zip(out, holm([r["p_better"] for r in out])):
        r["holm_better"] = float(a)
        r["verdict"] = "better (period B only)" if r["lower_than_all"] and a < 0.05 else "failed"
    return out


def table_all(c, F, Y):
    """Every model and combination: gains against the published formula, and the confidence set."""
    T = {}
    for h in HEADS:
        f, y, hor = F[h], Y[h], HOR[h]
        S = sets(c, hor)
        names = [k for k, v in f.items() if np.isfinite(v[S["A+B"]]).all()]
        L = {k: qlike(y, f[k]) for k in names}
        pm = mcs(np.column_stack([L[k][S["A+B"]] for k in names]), names)
        T[h] = {}
        for k in names:
            v = versus(L["published formula"], L[k], S, hor)
            T[h][k] = {"loss": {p: float(L[k][i].mean()) for p, i in S.items()}, "gain_vs_present": v["gain"], "p_vs_present": v["p"],
                       "detectable_5pct": v["detectable_5pct"], "mcs_p": pm[k], "in_mcs_10pct": bool(pm[k] >= 0.10)}
            if TG[h] == "rv":
                T[h][k]["rmse_1e4"] = {p: float(1e4 * np.sqrt(np.mean((y[i] - f[k][i]) ** 2))) for p, i in S.items()}
        T[h]["_not_scored_missing_days"] = [k for k in f if k not in names]
    return T


def twins(c, F, Y):
    """Each network against its linear or no-network twin, and C3 against the statistical average."""
    pairs = [("gru-16", "lin-seq"), ("gru-64", "lin-seq"), ("patch-60", "lin-patch"), ("patch-90", "lin-patch"), ("harconv-1", "har10-ols"),
             ("harconv-4", "har10-ols"), ("harconv-8", "har10-ols"), ("mlp-32", "lin-ms"), ("mlp-128", "lin-ms"), ("img-s", "lin-img"),
             ("img-m", "lin-img"), ("level-32", "level-nonet"), ("level-32", "level-32 (no online level)"), ("gate-16", "gate-const"),
             ("gate-16", "stat average (9)"), ("C3", "stat average (9)"), ("C2", "stat average (9)"), ("C5", "C3"), ("C5", "stat average (9) + online level"),
             ("C3", "Average of eight"), ("C6", "large-solo"), ("C6", "pooled-nofinetune"), ("pooled-large", "arch 1"), ("pooled-large", "arch 2"), ("pooled-large", "arch 4")]
    pairs += [(x, "ols") for x in NETWORKS] + [("lin-seq", "ols"), ("lin-ms", "ols"), ("lin-patch", "ols"), ("lin-img", "ols"), ("ols", "published formula"), ("har10-ols", "HAR-RV")]
    out = {}
    for h in HEADS:
        f, y, hor = F[h], Y[h], HOR[h]
        S = sets(c, hor)
        out[h] = {}
        for a, b in pairs:
            if a in f and b in f and np.isfinite(f[a][S["A+B"]]).all() and np.isfinite(f[b][S["A+B"]]).all():
                v = versus(qlike(y, f[b]), qlike(y, f[a]), S, hor)
                out[h][f"{a} vs {b}"] = {"gain": v["gain"], "p": v["p"]}
    return out


def explanations(c, F, Y, mem):
    E = {}
    days = c["days"]
    month = np.array([d[:7] for d in days])
    for h in HEADS:
        f, y, hor = F[h], Y[h], HOR[h]
        S = sets(c, hor)
        ab = S["A+B"]
        names = [k for k, v in f.items() if np.isfinite(v[ab]).all()]
        L = {k: qlike(y, f[k]) for k in names}
        e = {}
        # level error and pattern error: loss after the best constant factor in hindsight, per period
        split = {}
        for k in names:
            split[k] = {}
            for p in ("A", "B"):
                i = S[p]
                cst = np.mean(y[i] / f[k][i])
                pattern = float(qlike(y[i], f[k][i] * cst).mean())
                split[k][p] = {"outcome_over_forecast": float(cst), "loss": float(L[k][i].mean()), "pattern": pattern, "level": float(L[k][i].mean() - pattern)}
        e["level_and_pattern"] = split
        # calm and wild months (split at the median of the monthly mean outcome)
        mm = pd.Series(y[ab]).groupby(month[ab]).mean()
        wild = np.isin(month[ab], mm.index[mm > mm.median()])
        e["calm_wild"] = {k: {"calm": gain(L["published formula"][ab][~wild], L[k][ab][~wild], slice(None)), "wild": gain(L["published formula"][ab][wild], L[k][ab][wild], slice(None))}
                          for k in names if not k.startswith("rule")}
        # how much of the gain comes from a few days
        few = {}
        for k in names:
            if k.startswith("rule") or k == "published formula":
                continue
            d = (L["published formula"] - L[k])[ab]
            o = np.sort(d)[::-1]
            few[k] = {"total_gain_pct": gain(L["published formula"], L[k], ab), "share_of_sum_from_top_1pct_days": float(o[: max(1, len(o) // 100)].sum() / d.sum()) if d.sum() != 0 else None,
                      "gain_without_5_best_days_pct": float(100 * np.delete(d, np.argsort(d)[-5:]).mean() / L["published formula"][ab].mean()),
                      "gain_without_5_worst_days_pct": float(100 * np.delete(d, np.argsort(d)[:5]).mean() / L["published formula"][ab].mean()),
                      "share_of_days_with_lower_loss": float((d > 0).mean())}
        e["few_days"] = few
        # correlation of log errors between networks and statistical models
        nets = [k for k in NETWORKS if k in names]
        stat = [k for k in prep.GATE if k in names]
        err = {k: (np.log(y) - np.log(f[k]))[ab] for k in nets + stat}
        cc = lambda A, B: float(np.mean([np.corrcoef(err[a], err[b])[0, 1] for a in A for b in B if a != b]))  # noqa: E731
        ld = {k: (L[k] - L["published formula"])[ab] for k in nets + stat if k != "published formula"}
        cd = lambda A, B: float(np.mean([np.corrcoef(ld[a], ld[b])[0, 1] for a in A for b in B if a != b]))  # noqa: E731
        e["error_correlation"] = {"log_error": {"network-network": cc(nets, nets), "statistical-statistical": cc(stat, stat), "network-statistical": cc(nets, stat)},
                                  "loss_difference_to_published": {"network-network": cd(nets, nets), "statistical-statistical": cd(stat, stat), "network-statistical": cd(nets, stat)},
                                  "sd_log_error": {"mean_network": float(np.mean([err[k].std() for k in nets])), "mean_statistical": float(np.mean([err[k].std() for k in stat])),
                                                   "C2": float((np.log(y) - np.log(f["C2"]))[ab].std()), "C3": float((np.log(y) - np.log(f["C3"]))[ab].std())}}
        # seeds: gain of every single member against the published formula
        seeds = {}
        k_h = HEADS.index(h)
        for k, lf in mem.items():
            if np.isfinite(lf[ab]).all():
                g = [gain(L["published formula"], qlike(y, np.exp(lf[:, j, k_h])), ab) for j in range(lf.shape[1])]
                seeds[k] = {"mean": float(np.mean(g)), "sd": float(np.std(g)), "min": float(np.min(g)), "max": float(np.max(g)),
                            "of_member_mean": gain(L["published formula"], qlike(y, np.exp(lf[:, :, k_h]).mean(1)), ab)}
        e["seeds"] = seeds
        # per year
        yr = np.array([int(d[:4]) for d in days])
        e["gain_by_year"] = {k: {int(v): gain(L["published formula"], L[k], ab[yr[ab] == v]) for v in sorted(set(yr[ab]))} for k in names
                             if k in PROC or k in ("C7", "HAR two regimes", "Average of eight", "stat average (9)", "ols") or k.startswith("arch")}
        E[h] = e
    return E


def noise_ceiling(c, F, Y):
    """How low could the loss be? (a) Empirical: the Garman-Klass outcome scored against the
    5-minute realized variance of the SAME days times the best constant: a forecaster who knew
    the realized variance in advance. (b) Theory: Brownian motion with constant variance."""
    out = {}
    rv, gk = c["rv"], c["gk"]
    for h in ("gk1", "gk7"):
        hor = HOR[h]
        S = sets(c, hor)
        oracle = prep.later_mean(rv, hor)
        res = {}
        for p, i in S.items():
            cst = np.mean(Y[h][i] / oracle[i])
            best = min((k for k in F[h] if np.isfinite(F[h][k][i]).all()), key=lambda k: qlike(Y[h][i], F[h][k][i]).mean())
            res[p] = {"oracle_loss": float(qlike(Y[h][i], cst * oracle[i]).mean()), "published": float(qlike(Y[h][i], F[h]["published formula"][i]).mean()),
                      "lowest_of_all_models": float(qlike(Y[h][i], F[h][best][i]).mean()), "lowest_model": best}
            res[p]["share_of_published_loss_that_is_noise"] = res[p]["oracle_loss"] / res[p]["published"]
        out[h] = res
    rng = np.random.default_rng(1)
    r = rng.standard_normal((40000, 288)) / np.sqrt(288)
    path = np.cumsum(r, 1)
    hi, lo, cl = np.maximum(path.max(1), 0), np.minimum(path.min(1), 0), path[:, -1]
    g = np.maximum(0.5 * (hi - lo) ** 2 - (2 * np.log(2) - 1) * cl**2, 1e-7)
    g = g / g.mean()
    r5 = (r**2).sum(1)
    out["theory_brownian"] = {"gk1": float(np.mean(g - np.log(g) - 1)), "gk7": float(np.mean((lambda x: x - np.log(x) - 1)(g[:39998].reshape(-1, 7).mean(1)))),
                              "rv1": float(np.mean(r5 - np.log(r5) - 1)), "rv7": float(np.mean((lambda x: x - np.log(x) - 1)(r5[:39998].reshape(-1, 7).mean(1))))}
    return out


def clean(x):
    if isinstance(x, dict):
        return {str(k): clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple, np.ndarray)):
        return [clean(v) for v in x]
    if isinstance(x, (np.floating, float)):
        return None if not np.isfinite(x) else float(f"{x:.6g}")
    if isinstance(x, np.bool_):
        return bool(x)
    if isinstance(x, np.integer):
        return int(x)
    return x


def save_forecasts(c, F, Y, path):
    days = np.array(c["days"])
    keep = days >= "2017-01-01"
    arrays = {"origin": days[keep], "heads": np.array(HEADS)}
    names = sorted({k for h in HEADS for k in F[h]})
    arrays["models"] = np.array(names)
    for h in HEADS:
        arrays[f"outcome__{h}"] = Y[h][keep]
        arrays[f"forecast__{h}"] = np.column_stack([F[h].get(k, np.full(len(days), np.nan))[keep] for k in names]).astype(np.float64)
    np.savez_compressed(path, **arrays)


def main():
    tag = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(prep.OUT, tag, "results.json")
    c, F, Y, info, mem, choice = build_forecasts(tag)
    R = {"tag": tag, "verdicts": verdicts(c, F, Y), "C7": c7_tests(c, F, Y), "C1_choice_by_year": choice, "all_models": table_all(c, F, Y),
         "twins_and_controls": twins(c, F, Y), "explanations": explanations(c, F, Y, mem), "noise_ceiling": noise_ceiling(c, F, Y), "fits": info,
         "data": {"days": [c["days"][0], c["days"][-1], len(c["days"])], "garman_klass_above_0.1": c.get("wild", [])}}
    if any(k.startswith("gate-16@") for k in os.listdir(os.path.join(prep.OUT, tag))):
        W, st = [], []
        di = {d: i for i, d in enumerate(c["days"])}
        for path in sorted(glob.glob(os.path.join(prep.OUT, tag, "gate-16@????.npz"))):
            with np.load(path) as z:
                W.append(z["gate_w"])
                st += [di[d] for d in z["days"]]
        W, st = np.concatenate(W), np.array(st)
        high = c["a"][st] > np.median(c["a"][st])
        late = np.array([c["days"][i] >= "2020-01-01" for i in st])
        R["gate"] = {"models": list(prep.GATE), "equal_weight": 1 / len(prep.GATE),
                     "mean_weight": {h: W[late][:, k].mean(0).round(4).tolist() for k, h in enumerate(HEADS)},
                     "mean_weight_high_level": {h: W[late & high][:, k].mean(0).round(4).tolist() for k, h in enumerate(HEADS)},
                     "mean_weight_low_level": {h: W[late & ~high][:, k].mean(0).round(4).tolist() for k, h in enumerate(HEADS)},
                     "largest_deviation_from_equal": float(np.abs(W[late] - 1 / len(prep.GATE)).max()),
                     "sd_of_weight_over_days": {h: W[late][:, k].std(0).round(4).tolist() for k, h in enumerate(HEADS)}}
    with open(out, "w") as fh:
        json.dump(clean(R), fh, indent=1)
    save_forecasts(c, F, Y, os.path.join(os.path.dirname(out), "forecasts.npz"))
    for tg in ("gk", "rv"):
        print(f"\n== outcome {tg} ==")
        for r in R["verdicts"][tg]:
            g = r["vs_present"]["gain"]
            print(f"{r['procedure']} {r['head']}: {r['verdict']:20s} vs present A {g['A']:+.1f} B {g['B']:+.1f} A+B {g['A+B']:+.1f} p {r['vs_present']['p']:.4f} "
                  f"p_better {r['p_better']:.4f} Holm {r['holm_better']:.3f} det {r['vs_present']['detectable_5pct']:.1f} | vs avg8 {r['vs Average of eight']['gain']['A+B']:+.1f} "
                  f"vs 2reg {r['vs HAR two regimes']['gain']['A+B']:+.1f} | {r['against_round4_statistical']}")
    for r in R["C7"]:
        print("C7", r["head"], r["verdict"], {k: (round(v["gain_B"], 1), round(v["p"], 3)) for k, v in r.items() if k.startswith("vs ") and not k.startswith("vs rule")})
    for h in HEADS:
        T = R["all_models"][h]
        keep = [k for k in T if not k.startswith("_") and not k.startswith("rule")]
        print(f"\n-- {h}: gain vs published A+B (A / B), MCS p --")
        for k in sorted(keep, key=lambda k: -T[k]["gain_vs_present"]["A+B"]):
            g = T[k]["gain_vs_present"]
            print(f"  {k:36s} {g['A+B']:+6.1f} ({g['A']:+6.1f} / {g['B']:+6.1f}) p {T[k]['p_vs_present']:.3f} mcs {T[k]['mcs_p']:.2f}{' *' if T[k]['in_mcs_10pct'] else ''}")


if __name__ == "__main__":
    main()
