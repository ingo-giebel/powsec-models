"""Tables for the report and failures.json from results.json.

usage: report.py FOLDER REASONS.json   (prints Markdown, writes FOLDER/failures.json)
"""

import glob
import json
import os
import sys

TARGETS = ("S1", "S7", "Q1", "F7", "M1", "M7")


def main():
    folder, reasons_path = sys.argv[1], sys.argv[2]
    with open(os.path.join(folder, "results.json")) as source:
        r = json.load(source)
    with open(reasons_path) as source:
        reasons = json.load(source)
    rows = []
    print("| Candidate | Target | vs best rule A / B / A+B | vs published A / B / A+B | p rules | p published | Holm p | Detectable | Verdict |")
    print("|---|---|---:|---:|---:|---:|---:|---:|---|")
    for name, entry in r["candidates"].items():
        for target in TARGETS:
            c = entry[target]
            m = c["mean_loss"]
            in_family = "verdict" in c
            verdict = c.get("verdict", c.get("verdict_outside_family"))
            reason = reasons.get(f"{name}:{target}", reasons.get(f"{name}:*", {}))
            row = {
                "candidate": name,
                "target": target,
                "in_family_of_16": in_family,
                "gain_vs_best_rule_percent": {p: m[p]["gain_vs_best_rule_percent"] for p in m},
                "best_rule": {p: m[p]["best_rule"] for p in m},
                "gain_vs_present_percent": {p: m[p]["gain_vs_present_percent"] for p in m},
                "raw_p_rules": c["p_rules"],
                "raw_p_present": c["p_present"],
                "raw_p_better": c["p_better"],
                "holm_p_better": c.get("holm_p_better"),
                "holm_p_rules": c.get("holm_p_rules"),
                "smallest_detectable_gain_vs_present_percent": {
                    "one_sided_5_percent": c["smallest_detectable_gain_vs_present_percent_5_percent"],
                    "strictest_holm_level": c["smallest_detectable_gain_vs_present_percent_holm_strictest"],
                },
                "smallest_detectable_gain_vs_best_rule_percent": {
                    "one_sided_5_percent": c["smallest_detectable_gain_vs_best_rule_percent_5_percent"],
                    "strictest_holm_level": c["smallest_detectable_gain_vs_best_rule_percent_holm_strictest"],
                },
                "verdict": verdict,
                "reason": reason.get("reason"),
                "reason_basis": reason.get("basis"),
                "check": reason.get("check"),
            }
            rows.append(row)
            g, q = row["gain_vs_best_rule_percent"], row["gain_vs_present_percent"]
            holm = f"{c['holm_p_better']:.2f}" if in_family else "outside"
            print(
                f"| {name} | {target} | {g['A']:+.1f} / {g['B']:+.1f} / {g['A+B']:+.1f} | "
                f"{q['A']:+.1f} / {q['B']:+.1f} / {q['A+B']:+.1f} | {c['p_rules']:.4f} | {c['p_present']:.3f} | "
                f"{holm} | {c['smallest_detectable_gain_vs_present_percent_5_percent']:.1f} | {verdict} |"
            )
    out = {"rows": rows, "not_run": reasons.get("not_run", []), "controls": reasons.get("controls", {})}
    with open(os.path.join(folder, "failures.json"), "w") as sink:
        json.dump(out, sink, indent=1)
    # Practical record.
    print("\n| Variant | Refits | Parameters per network | Training cases, first to last refit | Seconds per refit of ten networks | Total seconds |")
    print("|---|---:|---:|---|---:|---:|")
    total = 0
    for path in sorted(glob.glob(os.path.join(folder, "*@*.json"))):
        with open(path) as source:
            j = json.load(source)
        seconds = [f["seconds"] for f in j["fits"]]
        total += sum(seconds)
        print(
            f"| {j['variant']} {os.path.basename(path).split('@')[1][:-5]} | {len(seconds)} | {j['fits'][0]['parameters']} | "
            f"{j['fits'][0]['cases']} to {j['fits'][-1]['cases']} | {sum(seconds) / len(seconds):.1f} | {sum(seconds):.0f} |"
        )
    print(f"\nTotal training seconds: {total:.0f}")


if __name__ == "__main__":
    main()
