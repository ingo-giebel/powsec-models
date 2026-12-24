"""results.json of the lane: the deciding run unchanged, plus controls and checks made after it.
usage: assemble.py"""
import json
import os

import prep

R = {"lane": "round 5, N5: networks and combinations", "protocol_hashed": "2026-12-24 12:16:52 CET", "deciding_run": "2026-12-24 12:17 to 13:07 CET; first output kept in run1/",
     "note": "No year was unseen. deciding_run is run1/results.json unchanged. Everything under after_the_run was computed later and never enters a verdict."}
R["deciding_run_results"] = json.load(open(os.path.join(prep.ROOT, "run1", "results.json")))
after = {}
for name, path in (("shuffled_and_recentred_targets", "real/post-shuffle.json"), ("learning_curve_over_training_days", "real/post-curve.json"), ("outside_bitcoin", "real/post-coins.json"),
                   ("look_ahead_proof", "leak-real.json"), ("extra_checks", "real/extra-checks.json"), ("per_configuration_summary", "real/summary.json")):
    p = os.path.join(prep.OUT, path)
    after[name] = json.load(open(p)) if os.path.exists(p) else "not run"
R["after_the_run"] = after
with open(os.path.join(prep.ROOT, "data", "binance", "fetch-log.json")) as f:
    R["binance_download"] = json.load(f)
json.dump(R, open(os.path.join(prep.ROOT, "results.json"), "w"), indent=1)
print("results.json written:", {k: (v if isinstance(v, str) else "ok") for k, v in after.items()})
