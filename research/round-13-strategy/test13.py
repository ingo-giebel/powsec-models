"""Round 13, test years 1990 to October 2026, looked at once. The candidate comes from val13.json. Primary tests on the 12 fresh countries; everything else is secondary."""
from eval13 import *
def panel(S, V, ex, pick, label, primary=False, money=True):
    c = V["candidate"]; J, P, M_ = f"{c} JOINT", f"{c} PRICE", f"{c} MACRO"; order = list(dict.fromkeys(["SWING", J, P, M_, f"{V['best']['PRICE']} PRICE", f"{V['best']['MACRO']} MACRO", *[m for m in MODELS if m != "SWING"]])); pick = np.array(pick); te = YR >= 1990; ok = np.isfinite(Y) & FULL["JOINT"] & te[None] & np.isin(np.arange(NS), pick)[:, None]; s, w = np.nonzero(ok); y = Y[ok].astype(float); A = np.column_stack([S[k][ok] for k in order]); assert np.isfinite(A).all(); det = detect_bootstrap(A, y, YR[w], order); b0 = bits(A[:, 0], y)
    for j, k in enumerate(order): det[k]["gain_bits"] = b0 - bits(A[:, j], y); det[k]["series"] = {NAMES[i]: auc(S[k][i][ok[i]], Y[i][ok[i]]) for i in pick if 0 < Y[i][ok[i]].mean() < 1} if k in order[:4] else {}
    o = dict(label=label, series=[NAMES[i] for i in pick], cases=len(y), collapses=float(y.mean()), detection=det, joint_minus={k: detect_bootstrap(np.column_stack([S[k][ok], S[J][ok]]), y, YR[w], [k, J])[J] for k in dict.fromkeys([P, M_])}); print(f"\n=== {label}: {len(pick)} series, {len(y)} cases, collapses {y.mean():.3f}")
    if money:
        T = np.arange(int(WK[te][0]) + 1, len(DAYS) - 1); R_ = Z["R"][pick][:, T + 1].T; Q, ks = {}, list(dict.fromkeys(["SWING", J, P, M_, "COMMITTEE JOINT", "LOGIT JOINT"]))
        for k in ks:
            q = np.full((len(DAYS), len(pick)), np.nan)
            for a, i in enumerate(pick): v = np.flatnonzero(te & np.isfinite(S[k][i])); q[WK[v], a] = share_rule((USUAL / expit(S[k][i]))[v])
            Q[k] = pd.DataFrame(q).ffill().values
        act = np.logical_and.reduce([np.isfinite(Q[k][T - 1]) for k in ks]) & np.isfinite(R_); assert (np.diff(act.astype(int), axis=0) >= 0).all(); fs = {k: ex.submit(eval_protection, Q[k][T - 1], np.nan_to_num(R_), Z["rf"][T + 1], act) for k in ks}; o["protection"] = {k: f.result() for k, f in fs.items()}; o["days"] = [str(DAYS[T[0]].date()), str(DAYS[T[-1] + 1].date())]
    for k in order[:9] + [m for m in MODELS if m.endswith("JOINT") and m not in order[:9]]:
        v = det[k]; g = f"gain {v['gain_over_swing']:+.3f} [{v['gain_ci95'][0]:+.3f}, {v['gain_ci95'][1]:+.3f}] p2 {v['p_two_sided']:.4f}" if k != "SWING" else "the opponent"; print(f"{k:18s} AUC {v['auc']:.3f} [{v['ci95'][0]:.3f}, {v['ci95'][1]:.3f}] {g} | bits {v['gain_bits']:+.4f}")
    for k, v in o["joint_minus"].items(): print(f"{J} minus {k}: {v['gain_over_swing']:+.3f} [{v['gain_ci95'][0]:+.3f}, {v['gain_ci95'][1]:+.3f}] p2 {v['p_two_sided']:.4f}")
    for k, v in o.get("protection", {}).items(): print(f"{k:18s} share {v['mean_share']:.2f} | fall {v['max_fall_pct']:.1%} (held {v['max_fall_held_pct']:.1%}, constant {v['max_fall_constant_pct']:.1%}, other times {v['max_fall_shifted_pct']:.1%}) p common {v['p_fall_common_shifts']:.4f} ({v['n_shifts_common']}) p all {v['p_fall_primary']:.4f} ({v['n_shifts_primary']}) | log growth {v['log_growth']:.2f} (held {v['log_growth_held']:.2f}, constant {v['log_growth_constant']:.2f})")
    if primary:
        d, p = det[J], o["protection"][J]; p1, p2 = d["p_two_sided"], p["p_fall_common_shifts"]; h = holm([p1, p2]); o["primary"] = dict(candidate=J, detection_p=p1, protection_p=p2, holm=h, growth_not_lower=p["growth_beats_or_equals_constant"], detection=bool(h[0] < .05 and d["gain_over_swing"] > 0), protection=bool(h[1] < .05 and p["growth_beats_or_equals_constant"])); print("PRIMARY", o["primary"])
    return o
if __name__ == "__main__":
    assert not (HERE / "test13.json").exists(), "the test was already made"; V = json.load(open(HERE / "val13.json")); D_ = pd.read_pickle(HERE / "forecasts13.pkl"); S = combine(D_["F"]); c = V["candidate"]; print("CANDIDATE", c, "JOINT")
    USUAL = np.full(len(WK), np.nan)
    for k in CUTS: USUAL[(YR >= k) & (YR < k + 5)] = Y[cases(k, "JOINT")].mean()
    g = {k: np.flatnonzero(GROUPS == k) for k in dict.fromkeys(GROUPS)}; out = dict(validation=V, usual={str(k): float(Y[cases(k, "JOINT")].mean()) for k in CUTS})
    with ProcessPoolExecutor(6) as ex:
        out["fresh"] = panel(S, V, ex, g["fresh_country"], "FRESH COUNTRIES", primary=True); out["round12"] = panel(S, V, ex, np.arange(1, 55), "THE 54 SERIES OF ROUND 12"); out["late"] = panel(S, V, ex, g["late_country"], "LATE COUNTRIES", money=False); out["msci"] = panel(S, V, ex, g["msci_world"], "MSCI WORLD", money=False)
    # the days of the last highs before the collapses: forecast divided by the usual frequency
    P_ = {}; EV = [("Market", "1973", "1973-01-01", "1974-12-31"), ("Market", "1987", "1987-08-01", "1987-12-31"), ("World", "1998", "1998-07-01", "1998-10-31"), ("World", "2000 to 2002", "2000-01-01", "2002-12-31"), ("World", "2008", "2007-07-01", "2009-06-30"), ("World", "2011", "2011-04-01", "2011-12-31"), ("World", "2020", "2020-01-15", "2020-05-31"), ("World", "2022", "2021-11-01", "2022-12-31")]; ks = list(dict.fromkeys(["SWING", f"{c} PRICE", f"{c} MACRO", f"{c} JOINT", "COMMITTEE PRICE", "COMMITTEE MACRO", "COMMITTEE JOINT", "LOGIT MACRO"])); print("\n=== forecast at the last high, as a multiple of the usual frequency (above 1: warning)")
    for nm, e, a, b in EV:
        i = NAMES.index(nm); lw = np.nan_to_num(Z["R"][i]).cumsum(); k = np.flatnonzero((DAYS >= a) & (DAYS <= b)); hi = k[lw[k].argmax()]; lo = k[k > hi][lw[k[k > hi]].argmin()]; at = lambda m, t: float(expit(S[m][i][(j := np.flatnonzero(WK <= t)[-1])]) / USUAL[j]); P_[e] = dict(series=nm, high=str(DAYS[hi].date()), low=str(DAYS[lo].date()), depth=float(np.expm1(lw[lo] - lw[hi])), at_high={m: at(m, hi) for m in ks}, year_before_mean={m: float(np.mean([at(m, t) for t in range(hi - 252, hi + 1, 5)])) for m in ks}); print(f"{e:13s} {P_[e]['high']} {P_[e]['depth']:.0%}", {m: round(v, 2) for m, v in P_[e]["at_high"].items()})
    out["highs"] = P_; I = D_["info"]; out["inputs_logit_joint"] = {str(k): I[f"LOGIT|JOINT|{k}|0"]["weights"] for k in CUTS}; out["seconds"] = D_["seconds"]; json.dump(out, open(HERE / "test13.json", "w"), indent=1); print("DONE")
