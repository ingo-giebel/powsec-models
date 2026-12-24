"""Tables for REPORT.md, worked.md, failed.md and failures.json from results.json.
usage: report.py TAG   (prints markdown tables; writes out/TAG/tables.md and out/TAG/summary.json)"""
import json
import os
import sys

import numpy as np

import prep
from configs import ARCH, CONFIGS

HEADS = ("gk1", "gk7", "rv1", "rv7")
tag = sys.argv[1]
D = os.path.join(prep.OUT, tag)
R = json.load(open(os.path.join(D, "results.json")))
post = {k: json.load(open(os.path.join(D, f"post-{k}.json"))) for k in ("shuffle", "curve", "coins") if os.path.exists(os.path.join(D, f"post-{k}.json"))}
T, TW, EX = R["all_models"], R["twins_and_controls"], R["explanations"]
out = []
P = out.append
f1 = lambda x: "n/a" if x is None else f"{x:+.1f}"  # noqa: E731
fp = lambda x: "n/a" if x is None else ("<0.001" if x < 0.001 else f"{x:.3f}" if x < 0.1 else f"{x:.2f}")  # noqa: E731


def g(h, k, per="A+B"):
    return T[h][k]["gain_vs_present"][per] if k in T[h] else None


P("## Verdicts (12 tests per outcome)\n")
for tg, title in (("gk", "Garman-Klass (primary)"), ("rv", "5-minute realized variance (second family)")):
    P(f"**{title}.** Gains in % of QLIKE; A / B / A+B.\n")
    P("| Procedure | Days | vs published A / B / A+B | raw p | vs best rule A+B | largest p (all opponents) | Holm | detectable 5% / Holm | vs two regimes (p) | vs average of eight (p) | Verdict | Against round 4 statistics |")
    P("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in R["verdicts"][tg]:
        v = r["vs_present"]
        a, b = r["vs HAR two regimes"], r["vs Average of eight"]
        P(f"| {r['procedure']} | {r['head'][-1]} | {f1(v['gain']['A'])} / {f1(v['gain']['B'])} / {f1(v['gain']['A+B'])} | {fp(v['p'])} | {f1(r['vs_best_rule']['A+B'])} | {fp(r['p_better'])} | {fp(r['holm_better'])} | "
          f"{v['detectable_5pct']:.1f} / {v['detectable_holm']:.1f} | {f1(a['gain']['A+B'])} ({fp(a['p'])}) | {f1(b['gain']['A+B'])} ({fp(b['p'])}) | {r['verdict']} | {r['against_round4_statistical']} |")
    P("")
    if tg == "rv":
        P("RMSE of the variance, gain in % against HAR-RV (A / B / A+B) and against the published formula (A+B):\n")
        P("| Procedure | Days | RMSE vs HAR-RV | RMSE vs published | QLIKE vs HAR-RV A+B (p) |")
        P("|---|---|---|---|---|")
        for r in R["verdicts"][tg]:
            x, y = r["rmse_gain_vs_HAR-RV"], r["rmse_gain_vs_present"]
            P(f"| {r['procedure']} | {r['head'][-1]} | {f1(x['A'])} / {f1(x['B'])} / {f1(x['A+B'])} | {f1(y['A+B'])} | {f1(r['vs_HAR-RV']['gain']['A+B'])} ({fp(r['vs_HAR-RV']['p'])}) |")
        P("")
P("## C7 (period B only, family of 2)\n")
for r in R["C7"]:
    P(f"- **{r['head']}**: {r['verdict']}; Holm {fp(r['holm_better'])}; " + "; ".join(f"{k[3:]} {f1(v['gain_B'])} (p {fp(v['p'])})" for k, v in r.items() if k.startswith("vs ") and not k.startswith("vs rule"))
      + f"; DVOL added to HAR: {f1(r['DVOL added to HAR']['gain_B'])} (p {fp(r['DVOL added to HAR']['p'])})")
P("")
P("## Stage 1: every configuration (gain against the published formula, A+B, in %; * = inside the 10% model confidence set)\n")
P("| Architecture | Configuration | Parameters | Seconds per refit | Zero-epoch share | gk1 | gk7 | rv1 | rv7 | vs twin gk1 (p) | vs twin gk7 (p) | vs `ols` gk1 (p) | vs `ols` gk7 (p) |")
P("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
twin_of = {"gru-16": "lin-seq", "gru-64": "lin-seq", "patch-60": "lin-patch", "patch-90": "lin-patch", "harconv-1": "har10-ols", "harconv-4": "har10-ols", "harconv-8": "har10-ols",
           "mlp-32": "lin-ms", "mlp-128": "lin-ms", "img-s": "lin-img", "img-m": "lin-img", "level-32": "level-nonet", "gate-16": "gate-const", "pooled-large": "large-solo"}
summary = {}
names = list(CONFIGS) + ["pooled-large", "pooled-nofinetune", "large-solo"]
for k in names:
    if k not in R["fits"]:
        continue
    fits = R["fits"][k]
    arch = CONFIGS[k]["arch"] if k in CONFIGS else 8
    star = lambda h: "*" if T[h].get(k, {}).get("in_mcs_10pct") else ""  # noqa: E731
    tw = twin_of.get(k)

    def pair(h, other):
        x = TW[h].get(f"{k} vs {other}") if other else None
        return "" if x is None else f"{f1(x['gain']['A+B'])} ({fp(x['p'])})"
    sec = float(np.mean([f["seconds"] for f in fits]))
    zero = float(np.mean([f["zero_epoch_share"] for f in fits]))
    summary[k] = {"architecture": ARCH.get(arch, "fallback"), "parameters": fits[-1]["parameters"], "seconds_per_refit": sec, "zero_epoch_share": zero,
                  "gain": {h: {p: g(h, k, p) for p in ("A", "B", "A+B")} for h in HEADS}, "p_vs_present": {h: T[h].get(k, {}).get("p_vs_present") for h in HEADS},
                  "twin": tw, "vs_twin": {h: TW[h].get(f"{k} vs {tw}") for h in HEADS} if tw else None, "vs_ols": {h: TW[h].get(f"{k} vs ols") for h in HEADS},
                  "seeds": {h: EX[h]["seeds"].get(k) for h in HEADS}, "in_mcs": {h: T[h].get(k, {}).get("in_mcs_10pct") for h in HEADS}}
    P(f"| {arch} | `{k}`{' (twin)' if CONFIGS.get(k, {}).get('twin') else ''} | {fits[-1]['parameters']:,} | {sec:.1f} | {zero:.2f} | " + " | ".join(f"{f1(g(h, k))}{star(h)}" for h in HEADS)
      + f" | {pair('gk1', tw)} | {pair('gk7', tw)} | {pair('gk1', 'ols')} | {pair('gk7', 'ols')} |")
P("")
P("## Statistical models, combinations and rules (gain against the published formula in %, A / B / A+B; * = in the confidence set)\n")
P("| Model | gk1 | gk7 | rv1 | rv7 |")
P("|---|---|---|---|---|")
show = ["HAR-RV", "HAR up/down", "HAR jumps", "HARQ", "GARCH", "GJR", "Realized GARCH", "HAR two regimes", "30-day mean", "90-day mean", "Average of eight", "stat average (9)",
        "stat average (9) + online level", "published formula + online level", "arch 1", "arch 2", "arch 3", "arch 4", "arch 5", "arch 6", "C1", "C2", "C3", "C4", "C5", "C6", "ols"]
for k in show:
    cells = []
    for h in HEADS:
        if k in T[h]:
            x = T[h][k]["gain_vs_present"]
            cells.append(f"{f1(x['A'])} / {f1(x['B'])} / {f1(x['A+B'])}{'*' if T[h][k]['in_mcs_10pct'] else ''}")
        else:
            cells.append("")
    P(f"| {k} | " + " | ".join(cells) + " |")
P("")
for h in HEADS:
    inside = [k for k, v in T[h].items() if not k.startswith("_") and v["in_mcs_10pct"]]
    allk = [k for k in T[h] if not k.startswith("_")]
    best_rule = min((k for k in allk if k.startswith("rule")), key=lambda k: T[h][k]["loss"]["A+B"])
    P(f"- Confidence set {h}: {len(inside)} of {len(allk)} models inside. Published formula inside: {T[h]['published formula']['in_mcs_10pct']} (p {T[h]['published formula']['mcs_p']:.2f}). "
      f"Best rule `{best_rule}` inside: {T[h][best_rule]['in_mcs_10pct']}. Outside: {', '.join(k for k in allk if k not in inside and not k.startswith('rule'))[:400]}")
P("")
P("## Explanations\n")
nc = R["noise_ceiling"]
for h in ("gk1", "gk7"):
    x = nc[h]["A+B"]
    P(f"- Noise ceiling {h}: published loss {x['published']:.4f}; a forecaster who knew the realized variance of the same days: {x['oracle_loss']:.4f} ({100 * x['share_of_published_loss_that_is_noise']:.0f}% of the published loss is noise of the outcome); "
      f"lowest loss of any model here {x['lowest_of_all_models']:.4f} (`{x['lowest_model']}`); theory for Brownian motion {nc['theory_brownian'][h]:.4f}.")
P(f"- Theory, realized variance: rv1 {nc['theory_brownian']['rv1']:.4f}, rv7 {nc['theory_brownian']['rv7']:.4f}; published-formula loss rv1 {T['rv1']['published formula']['loss']['A+B']:.4f}, rv7 {T['rv7']['published formula']['loss']['A+B']:.4f}.")
for h in HEADS:
    e = EX[h]
    c = e["error_correlation"]
    P(f"- {h}: correlation of log errors network-network {c['log_error']['network-network']:.3f}, statistical-statistical {c['log_error']['statistical-statistical']:.3f}, across {c['log_error']['network-statistical']:.3f}; "
      f"of loss differences to the published formula {c['loss_difference_to_published']['network-network']:.2f}, {c['loss_difference_to_published']['statistical-statistical']:.2f}, {c['loss_difference_to_published']['network-statistical']:.2f}; "
      f"sd of log error: single network {c['sd_log_error']['mean_network']:.3f}, single statistical {c['sd_log_error']['mean_statistical']:.3f}, C2 {c['sd_log_error']['C2']:.3f}, C3 {c['sd_log_error']['C3']:.3f}.")
P("")
P("| Model | Head | outcome/forecast A | B | level error A | B | pattern error A | B | calm months | wild months | share of days better | gain without 5 best days | without 5 worst | share of gain from top 1% |")
P("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for k in ("published formula", "ols", "HAR two regimes", "Average of eight", "stat average (9)", "arch 1", "arch 2", "arch 3", "arch 4", "arch 5", "arch 6", "level-32 (no online level)", "C1", "C2", "C3", "C4", "C5", "C6"):
    for h in HEADS:
        e = EX[h]
        if k not in e["level_and_pattern"]:
            continue
        lp, cw, fw = e["level_and_pattern"][k], e["calm_wild"].get(k, {}), e["few_days"].get(k, {})
        P(f"| {k} | {h} | {lp['A']['outcome_over_forecast']:.2f} | {lp['B']['outcome_over_forecast']:.2f} | {lp['A']['level']:.4f} | {lp['B']['level']:.4f} | {lp['A']['pattern']:.4f} | {lp['B']['pattern']:.4f} | "
          f"{f1(cw.get('calm'))} | {f1(cw.get('wild'))} | {fw.get('share_of_days_with_lower_loss', float('nan')):.2f} | {f1(fw.get('gain_without_5_best_days_pct'))} | {f1(fw.get('gain_without_5_worst_days_pct'))} | "
          f"{'n/a' if fw.get('share_of_sum_from_top_1pct_days') is None else round(fw['share_of_sum_from_top_1pct_days'], 2)} |")
P("")
P("Gain by year (against the published formula, %):\n")
for h in HEADS:
    gy = EX[h]["gain_by_year"]
    years = sorted(next(iter(gy.values())))
    P(f"**{h}** | " + " | ".join(years))
    for k in ("ols", "HAR two regimes", "Average of eight", "stat average (9)", "C1", "C2", "C3", "C4", "C5", "C6"):
        if k in gy:
            P(f"{k} | " + " | ".join(f1(gy[k][y]) for y in years))
    P("")
if "gate" in R:
    G = R["gate"]
    P("Gate, mean weights from 2020 (equal weight %.3f):\n" % G["equal_weight"])
    P("| Head | " + " | ".join(G["models"]) + " |")
    P("|---|" + "---|" * len(G["models"]))
    for h in HEADS:
        P(f"| {h} | " + " | ".join(f"{w:.3f}" for w in G["mean_weight"][h]) + " |")
        P(f"| {h}, high level | " + " | ".join(f"{w:.3f}" for w in G["mean_weight_high_level"][h]) + " |")
        P(f"| {h}, low level | " + " | ".join(f"{w:.3f}" for w in G["mean_weight_low_level"][h]) + " |")
    P("")
P("C1, network chosen per year: " + json.dumps(R["C1_choice_by_year"]))
P("")
P("Seeds (gain against the published formula over single members, A+B, %: mean, sd, min, max):\n")
for k in summary:
    s = summary[k]["seeds"]
    if s["gk1"]:
        P(f"- `{k}`: " + "; ".join(f"{h} {s[h]['mean']:+.1f} sd {s[h]['sd']:.2f} [{s[h]['min']:+.1f}, {s[h]['max']:+.1f}]" for h in HEADS if s[h]))
P("")
if "shuffle" in post:
    P("## Shuffled and recentred targets\n")
    S = post["shuffle"]
    P(f"Passed: {S['_passed']}; smallest raw p {S['_smallest_raw_p']}\n")
    for k, v in S.items():
        if not k.startswith("_"):
            P(f"- `{k}` (mean epochs {v['epochs_mean']:.1f}): " + "; ".join(f"{h}: vs 30-day rule {f1(v[h]['rule: 30-day mean']['gain']['A+B'])} (p {fp(v[h]['rule: 30-day mean']['p'])}), vs published {f1(v[h]['published formula']['gain']['A+B'])}" for h in HEADS if isinstance(v[h], dict)))
    P("")
if "curve" in post:
    P("## Learning curve over training days (gain against the published formula, A+B, %)\n")
    C = post["curve"]
    P("| Configuration | Head | latest 25% | latest 50% | all |")
    P("|---|---|---|---|---|")
    for k in C["100"]:
        for h in HEADS:
            cell = lambda s: f1(C[s][k][h]["published formula"]["gain"]["A+B"]) if k in C[s] and isinstance(C[s][k][h], dict) else "n/a"  # noqa: E731
            P(f"| `{k}` | {h} | {cell('25')} | {cell('50')} | {cell('100')} |")
    P("")
if "coins" in post:
    P("## Outside Bitcoin (gain in %, A+B, raw p)\n")
    C = post["coins"]
    procs = [k for k in C["eth"]["gk1"] if k.startswith("C")]
    P("| Coin | Head | Days | " + " | ".join(f"{p} vs published | {p} vs best rule | {p} vs stat average" for p in procs) + " |")
    P("|---|---|---|" + "---|---|---|" * len(procs))
    for coin, v in C.items():
        for h in ("gk1", "gk7"):
            cells = []
            for p in procs:
                for o in ("published formula", "best rule", "stat average (9)"):
                    cells.append(f"{f1(v[h][p][o]['gain']['A+B'])} ({fp(v[h][p][o]['p'])})")
            P(f"| {coin} | {h} | {v[h]['cases']['A+B']} | " + " | ".join(cells) + " |")
    P("")
text = "\n".join(out)
open(os.path.join(D, "tables.md"), "w").write(text)
json.dump(summary, open(os.path.join(D, "summary.json"), "w"), indent=1)
print(text)
