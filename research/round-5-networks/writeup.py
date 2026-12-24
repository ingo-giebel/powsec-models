"""failures.json from results.json (and summary.json of report.py): one row per test, per
architecture and per combination, with the numbers a reason rests on. The reason text is
derived by fixed rules from measured checks; anything else is added by hand and marked GUESS.
usage: writeup.py TAG OUTFILE"""
import json
import os
import sys

import prep
from configs import ARCH, CONFIGS

tag, outfile = sys.argv[1], sys.argv[2]
D = os.path.join(prep.OUT, tag)
R = json.load(open(os.path.join(D, "results.json")))
S = json.load(open(os.path.join(D, "summary.json")))
T, TW, EX = R["all_models"], R["twins_and_controls"], R["explanations"]
HEADS = ("gk1", "gk7", "rv1", "rv7")
NAME = {"gk1": "Garman-Klass, 1 day", "gk7": "Garman-Klass, 7 days", "rv1": "realized variance, 1 day", "rv7": "realized variance, 7 days"}
rows = []


def level_note(h, k):
    lp = EX[h]["level_and_pattern"].get(k)
    pub = EX[h]["level_and_pattern"]["published formula"]
    if not lp:
        return ""
    return (f"outcome over forecast {lp['A']['outcome_over_forecast']:.2f} in A and {lp['B']['outcome_over_forecast']:.2f} in B (published {pub['A']['outcome_over_forecast']:.2f}, {pub['B']['outcome_over_forecast']:.2f}); "
            f"pattern loss {lp['B']['pattern']:.4f} in B against {pub['B']['pattern']:.4f} for the published formula")


for tg in ("gk", "rv"):
    for r in R["verdicts"][tg]:
        v = r["vs_present"]
        g = v["gain"]
        reasons, checks = [], []
        if r["verdict"] == "better":
            reasons.append("passed")
        else:
            if g["A+B"] <= 0:
                reasons.append(f"loss is higher than that of the published formula ({g['A+B']:+.1f}%)")
                checks.append("mean loss on A+B")
            elif not v["lower_in_A_and_B"]:
                reasons.append(f"not lower than the published formula in both periods (A {g['A']:+.1f}%, B {g['B']:+.1f}%)")
                checks.append("mean loss per period")
            if not r["lower_than_all"] and v["lower_in_A_and_B"]:
                reasons.append("not lower than every rule" + (" and HAR-RV" if tg == "rv" else "") + " in both periods")
                checks.append("mean loss per period against every opponent")
            if g["A+B"] > 0 and r["holm_better"] >= 0.05:
                if g["A+B"] < v["detectable_holm"]:
                    reasons.append(f"gain of {g['A+B']:.1f}% is below what twelve tests can show ({v['detectable_holm']:.1f}%; {v['detectable_5pct']:.1f}% for a single test): not shown, not ruled out")
                else:
                    reasons.append(f"gain of {g['A+B']:.1f}% with raw p {v['p']:.3g} does not survive the correction or an opponent other than the published formula (largest p {r['p_better']:.3g})")
                checks.append("smallest detectable gain; Holm")
        if r["against_round4_statistical"] == "gain not due to the network":
            sa = r["vs Average of eight"] if r["head"].endswith("7") else r["vs HAR two regimes"]
            reasons.append(f"gain not due to the network: against the best statistical candidate of round 4 it is {sa['gain']['A+B']:+.1f}% (p {sa['p']:.3g})")
            checks.append("comparison with two regimes / average of eight")
        rows.append({"kind": "test", "candidate": r["procedure"], "target": NAME[r["head"]], "family": "primary" if tg == "gk" else "second (realized variance)",
                     "gain_vs_best_rule": r["vs_best_rule"], "gain_vs_published": g, "raw_p_vs_published": v["p"], "largest_raw_p_all_opponents": r["p_better"],
                     "holm_p": r["holm_better"], "detectable_gain_5pct": v["detectable_5pct"], "detectable_gain_holm": v["detectable_holm"],
                     "gain_vs_two_regimes": r["vs HAR two regimes"]["gain"]["A+B"], "gain_vs_average_of_eight": r["vs Average of eight"]["gain"]["A+B"],
                     "verdict": r["verdict"], "against_round4_statistics": r["against_round4_statistical"], "reason": "; ".join(reasons),
                     "reason_status": "MEASURED (" + "; ".join(checks) + ")" if checks else "MEASURED (verdict rule)", "level": level_note(r["head"], r["procedure"])})
for r in R["C7"]:
    rows.append({"kind": "test", "candidate": "C7 (C3 plus implied volatility)", "target": NAME[r["head"]], "family": "own family of 2, period B only",
                 "gain_vs_published": {"B": r["vs published formula"]["gain_B"]}, "raw_p_vs_published": r["vs published formula"]["p"],
                 "gain_vs_HAR_plus_DVOL": r["vs HAR + DVOL"]["gain_B"], "raw_p_vs_HAR_plus_DVOL": r["vs HAR + DVOL"]["p"], "gain_vs_C3": r["vs C3"]["gain_B"],
                 "gain_vs_C3_recalibrated_without_DVOL": r["vs C3 recalibrated (no DVOL)"]["gain_B"], "raw_p_vs_C3_recalibrated_without_DVOL": r["vs C3 recalibrated (no DVOL)"]["p"],
                 "largest_raw_p_all_opponents": r["p_better"], "holm_p": r["holm_better"], "verdict": r["verdict"],
                 "reason": "passed" if r["verdict"].startswith("better") else ("not lower than every opponent in B" if not r["lower_than_all"] else "largest p over all opponents does not pass"),
                 "reason_status": "MEASURED (verdict rule; comparison with HAR + DVOL and with C3 recalibrated on the same window)"})
for k, s in S.items():
    for h in HEADS:
        g = s["gain"][h]
        if g["A+B"] is None:
            continue
        tw, vo = (s["vs_twin"] or {}).get(h), s["vs_ols"].get(h)
        reasons, checks = [], []
        if g["A+B"] <= 0:
            reasons.append(f"worse than the published formula ({g['A+B']:+.1f}%)")
            checks.append("mean loss")
        if tw is not None:
            reasons.append(f"against its twin `{s['twin']}`: {tw['gain']['A+B']:+.1f}% (p {tw['p']:.3g})" + ("" if tw["p"] < 0.05 and tw["gain"]["A+B"] > 0 else ", so no gain from the network part is shown"))
            checks.append("twin")
        if vo is not None and k != "ols":
            reasons.append(f"against the linear regression on the static inputs: {vo['gain']['A+B']:+.1f}% (p {vo['p']:.3g})")
            checks.append("ols")
        if s["zero_epoch_share"] > 0.5:
            reasons.append(f"{100 * s['zero_epoch_share']:.0f}% of members and heads stopped at zero epochs: on the held-out last 15% of the training time the trained network was not better than its untrained start")
            checks.append("early stopping record")
        rows.append({"kind": "architecture", "candidate": k, "architecture": s["architecture"], "target": NAME[h], "parameters": s["parameters"], "seconds_per_refit": round(s["seconds_per_refit"], 1),
                     "gain_vs_published": g, "raw_p_vs_published": s["p_vs_present"][h], "inside_model_confidence_set": s["in_mcs"][h], "seed_spread": s["seeds"][h],
                     "zero_epoch_share": s["zero_epoch_share"], "reason": "; ".join(reasons), "reason_status": "MEASURED (" + "; ".join(checks) + ")" if checks else "",
                     "level": level_note(h, k)})
ATTEMPTS = [
    {"kind": "attempt", "candidate": "download of the Binance list, first attempt", "outcome": "crashed", "reason": "pair names in other scripts cannot be put into a request line; rule restricted to names of capital letters and digits; no file had been loaded", "reason_status": "MEASURED (logs/fetch-binance.attempt1-crashed.log)"},
    {"kind": "attempt", "candidate": "patch transformer over 120 days (480 patches)", "outcome": "abandoned before the protocol was hashed", "reason": "more than five minutes per yearly refit on simulated prices; replaced by 90 days with three members", "reason_status": "MEASURED (rehearsal timing)"},
    {"kind": "attempt", "candidate": "own GRU cell for the large network (2 x 384 units)", "outcome": "abandoned before the protocol was hashed", "reason": "166 seconds for a fit that stopped at once (64 time steps as single operations on the GPU); replaced by the library GRU", "reason_status": "MEASURED (rehearsal timing)"},
    {"kind": "attempt", "candidate": "image network with a first layer at full 10-minute resolution", "outcome": "abandoned before the protocol was hashed", "reason": "more than three minutes per yearly refit; first layer now reads 80 minutes at a step of 40", "reason_status": "MEASURED (rehearsal timing)"},
    {"kind": "attempt", "candidate": "large networks at learning rate 0.0005", "outcome": "changed before the protocol was hashed", "reason": "on simulated prices they never improved on their linear start within the patience; rate lowered to 0.0002 and 0.0001", "reason_status": "MEASURED on simulated prices; that the lower rate is right for real prices is a GUESS"},
    {"kind": "attempt", "candidate": "GRU configurations on CPU workers (deciding run)", "outcome": "stopped after five minutes without a finished refit, moved to the GPU", "reason": "outside load on the Mac (load average about 100, another job's compiler runs); device only, no setting changed; no GRU result existed", "reason_status": "MEASURED (logs/real-cpu1.log empty, process table)"},
]
json.dump({"note": "Gains are reductions of QLIKE in % (A = 2020 to 2022, B = 2023 to 2026-12-22). No year was unseen; nothing here is a confirmation.", "rows": rows + ATTEMPTS}, open(outfile, "w"), indent=1)
print(len(rows), "rows +", len(ATTEMPTS), "attempts ->", outfile)
