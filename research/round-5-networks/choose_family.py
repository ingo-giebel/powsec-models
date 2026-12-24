"""Which family becomes the large pooled network: the architecture among 1 (GRU), 2 (patch
transformer) and 4 (residual MLP) with the lowest loss before 2020.
Score: mean over the two Garman-Klass heads of QLIKE(architecture) / QLIKE(published formula),
origins from 2017-01-01 with outcomes complete by 2019-12-31. Prints the family number."""
import sys
import numpy as np
import combine, prep
from configs import CONFIGS

tag = sys.argv[1]
c = prep.get(tag)["btc"]
n, days = len(c["days"]), c["days"]
di = {d: i for i, d in enumerate(days)}
score = {}
for a in (1, 2, 4):
    names = [k for k, v in CONFIGS.items() if v["arch"] == a and not v.get("twin")]
    ms = [combine.members(tag, k, n, di)[0] for k in names]
    fs = [np.exp(x).mean(1) for x in ms if x is not None]
    f = np.exp(np.mean([np.log(x) for x in fs], 0))
    r = []
    for j, h in ((0, 1), (1, 7)):
        idx = np.array([i for i in range(n - h) if days[i] >= "2017-01-01" and days[i + h] <= "2019-12-31" and np.isfinite(f[i, j])])
        pub = c["stat"]["gk"]["published formula"][h]
        r.append(combine.qlike(c["y"][idx, j], f[idx, j]).mean() / combine.qlike(c["y"][idx, j], pub[idx]).mean())
    score[a] = float(np.mean(r))
best = min(score, key=score.get)
print(best)
print("scores (loss relative to the published formula, 2017 to 2019):", score, file=sys.stderr)
