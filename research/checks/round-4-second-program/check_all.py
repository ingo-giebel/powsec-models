"""One Holm correction over the 63 planned tests of round 4 (16 neural + 7 risk + 40 global) and together with about 190
earlier tests (counted as tests without a p value below any of these, the most lenient case for round 4). Raw p of the deciding runs."""
import json
from pathlib import Path
R4 = Path(__file__).resolve().parents[1]
def holm(p, extra=0):
    out, r, m = {}, 0, len(p) + extra
    for i, (k, v) in enumerate(sorted(p.items(), key=lambda q: q[1])): r = max(r, (m - i) * v); out[k] = min(1, r)
    return out
better, useful, typical = {}, {}, {}
for c, e in json.loads((R4 / "neural/run1/results.json").read_text())["candidates"].items():
    for t in ("S1", "S7", "Q1", "F7"): better["N", c, t] = max(e[t]["p_rules"], e[t]["p_present"]); useful["N", c, t] = e[t]["p_rules"]
    for t in ("M1", "M7"): typical["N", c, t] = max(e[t]["p_rules"], e[t]["p_present"])
r = json.loads((R4 / "risk/results.json").read_text())
for t, v in r["verdicts"].items():
    e = (r["V1"]["six_coins"] if t == "V1" else r[t])["candidates"][v["candidate"]]; better["R", v["candidate"], t] = max(e["p_rules"], e["p_present"]); useful["R", v["candidate"], t] = e["p_rules"]
for x in next(v for v in json.loads((R4 / "global/failures.json").read_text()).values() if isinstance(v, list)): better["G", x["candidate"], x["target"]] = x["p_raw_all_opponents"]; useful["G", x["candidate"], x["target"]] = x["p_raw_rules_only"]
print("tests", len(better), len(useful))
for name, p in (("better", better), ("useful", useful)):
    for extra in (0, 190):
        h = holm(p, extra); print(f"{name}, {len(p) + extra} tests: smallest", [(" ".join(k), f"raw {p[k]:.4f}", f"Holm {h[k]:.3f}") for k in sorted(p, key=p.get)[:8]], "| below 0.05:", [" ".join(k) for k in h if h[k] < .05])
for extra, fam in ((0, better | typical), (190, better | typical)):
    h = holm(fam, extra); print(f"with the 8 typical-day tests, {len(fam) + extra}:", [(" ".join(k), f"raw {fam[k]:.4f}", f"Holm {h[k]:.3f}") for k in sorted(typical, key=typical.get)])
