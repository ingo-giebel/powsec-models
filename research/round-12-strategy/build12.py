"""All inputs and outcomes of the shares, one file; and the artificial markets."""
from data12 import *
from concurrent.futures import ProcessPoolExecutor
def one(a): k, r = a; r = r.dropna(); return k, own(r), outcome(r), r.index
def world(seed):
    """artificial market: 20 industries, 30 years, one common factor whose swing rises after falls, and jumps that make further jumps more likely (Hawkes)"""
    g = np.random.default_rng(90000 + seed); T, N = 7560, 20; vol, lam = .008, .004; base = .002 * g.uniform(.5, 2); al = g.uniform(.3, .85); beta = g.uniform(.02, .08); lev = g.uniform(2, 8); B = g.uniform(.5, 1.5, N); R = np.empty((T, N)); m = np.empty(T); h = .0065 ** 2; crowd = 0.
    for t in range(T):
        jump = g.random() < min(lam, .5); size = -g.exponential(.018) * (1 + 1.5 * crowd) if jump else 0.; m[t] = .0004 + h ** .5 * g.standard_t(6) * .816 + size; crowd = .995 * crowd + .005 * np.tanh(60 * m[max(0, t - 126):t + 1].sum() / 6); crowd = max(crowd, 0.); lam = base * (1 + 2 * crowd) + (lam - base) * (1 - beta) + al * beta * jump; h = .0000012 + .93 * h + .03 * m[t] ** 2 + (lev * .003) * min(m[t], 0) ** 2; R[t] = B * m[t] + g.standard_normal(N) * .006 * (1 + 20 * h ** .5)
    ix = pd.bdate_range("1950-01-02", periods=T); names = ["Banks", "Steel", "Autos", "Mach", "BldMt", "Food", "Util", "Drugs", "Hshld"] + [f"X{i}" for i in range(N - 9)]; I = pd.DataFrame(np.clip(R, -.4, .4), ix, names); M = pd.Series(np.clip(m, -.4, .4), ix); W = wide(I, M); w = np.arange(504, T, STEP); return np.stack([np.c_[own(q)[w], W[w]] for q in [M, *[I[c] for c in names[:8]]]]).astype("float32"), np.stack([outcome(q)[w] for q in [M, *[I[c] for c in names[:8]]]]).astype("float32")
if __name__ == "__main__":
    ind, mk, rf, reg = load(); S = {"Market": mk, **{c: ind[c] for c in ind}, **reg}; W = wide(ind, mk); cal = mk.index
    with ProcessPoolExecutor(12) as ex: Q = {k: (x, y, ix) for k, x, y, ix in ex.map(one, S.items())}; sim = list(ex.map(world, range(40)))
    n = len(cal); X = np.full((len(S), n, 27), np.nan, "float32"); Y = np.full((len(S), n), np.nan, "float32"); R = np.full((len(S), n), np.nan)
    for j, k in enumerate(S): x, y, ix = Q[k]; at = cal.get_indexer(ix); ok = at >= 0; X[j, at[ok], :13] = x[ok]; X[j, at[ok], 13:] = W[at[ok]]; Y[j, at[ok]] = y[ok]; R[j, at[ok]] = S[k].dropna().values[ok]
    np.savez(HERE / "shares12.npz", X=X, Y=Y, R=R, names=np.array(list(S)), days=cal.values.astype("datetime64[D]"), rf=rf.values); np.savez(HERE / "worlds12.npz", X=np.stack([a for a, _ in sim]), Y=np.stack([b for _, b in sim])); u = cal.year < 1960; print("series", len(S), "days", n, "inputs", len(OWN) + len(WIDE), "| until 1959 only: missing inputs", float(np.isnan(X[:50, 600:][:, u[600:]]).mean().round(3)), "artificial worlds: collapses", float(np.nanmean([np.nanmean(b) for _, b in sim]).round(3)))
