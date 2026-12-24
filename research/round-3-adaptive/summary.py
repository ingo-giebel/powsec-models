"""Print the parts of results.json that the report uses. Computes nothing new."""

import json
from pathlib import Path

r = json.loads((Path(__file__).resolve().parent.parent / "results.json").read_text())


def f(v):
    return "[" + ", ".join(f"{x:.1f}" for x in v) + "]" if isinstance(v, list) else f"{v:.1f}"


for t in "MRS":
    c = r[t]["chosen"]
    print(f"\n== {t} {c} {r[t]['verdict']}")
    for name, loss in r[t]["mean_loss"].items():
        print("  loss", name, {k: round(v, 6) for k, v in loss.items()})
    for name in ("test 1 BTC 2023-2026", "test 2 ETH+LTC", "ETH+LTC from 2023", "pooled"):
        v = r[t]["comparison"][name][c]
        print("  ", name, "boot", v.get("p_bootstrap"), {k: (round(x["gain_percent"], 2), round(x["p"], 4)) for k, x in v["all_rules"].items()})
    for name, models in r[t]["calibration"].items():
        for m, v in models.items():
            if t == "R":
                print("  ", name, m, "cover", f(v["coverage_percent"]), "-90:", f(v["coverage_minus_90"]), "low/high", f(v["below_percent"]), f(v["above_percent"]), "width", f(v["mean_width_points"]))
            else:
                print("  ", name, m, "stated", f(v["stated_percent"]), "obs", f(v["observed_percent"]), "diff", f(v["stated_minus_observed"]), "fifths", " ".join(f(x) for x in v["fifths_stated_observed"]))
            print("       years", " ".join(f"{y}:{f(x)}" for y, x in v["years"].items()))
