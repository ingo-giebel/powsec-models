"""The 45 bubble networks of January 2026 (nine runs of five) and their probabilities up to 2026-12-23, for the live record."""
import sys; from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[2] / "round9/code")]
import numpy as np, pandas as pd, models9 as m9
from concurrent.futures import ProcessPoolExecutor
def one(s): D, p, drift, V, known, sg, Z = m9.prepare(); k = {}; P = m9.bubble(s, True, m9.features(np.log(p.BTC)), V, known, p.index, keep=k)[0]; return k, P
if __name__ == "__main__":
    with ProcessPoolExecutor(9) as ex: Q = list(ex.map(one, range(9)))
    M = pd.read_pickle(m9.HERE / "models9.pkl")["nets"]; D, p, *_ = m9.prepare(); assert all(np.array_equal(q[1], M[s, True][0], equal_nan=True) for s, q in enumerate(Q)); k = [q[0][2026] for q in Q]
    np.savez_compressed(sys.argv[1], days=p.index.values.astype("datetime64[D]"), chances=np.mean([q[1] for q in Q], 0), values=M[0, True][1][2020], mean=k[0]["mean"], sd=k[0]["sd"], **{f"{n}{i}": np.concatenate([x[n][i] for x in k]) for n in "WB" for i in range(2)}, O=np.concatenate([x["O"] for x in k]), o=np.concatenate([x["o"] for x in k])); print("saved, equal to round 9")
