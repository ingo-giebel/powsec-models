"""Round 13, control before the long run: a few refits with PRICE inputs against the stored forecasts of Round 12"""
from run13 import *
if __name__ == "__main__":
    A = pd.read_pickle(HERE.parent / "round12/forecasts12-val.pkl")["F"]; J = [("SWING", "PRICE", 1960, 0), ("LOGIT", "PRICE", 1960, 0), *[(k, "PRICE", 1960, 1) for k in ("DENSE", "REWIRING", "GROWING", "RESERVOIR", "MEMORY", "EVOLUTION")]]
    with ProcessPoolExecutor(8) as ex:
        L = ex.submit(life, ("PRICE", 1)); t = [ex.submit(job, a) for a in J]
        for f in [*t, L]:
            k, g, c, r, te, o, info, sec = f.result(); w = np.flatnonzero(te); w = w[w < 3316]; new = o[:55, :len(w)]; old = A[k, r][:, w]; assert (np.isfinite(new) == np.isfinite(old)).all(), k; print(f"{k:10s} largest difference {np.nanmax(np.abs(new - old)):.2g}  ({sec:.0f} s)", flush=True)
