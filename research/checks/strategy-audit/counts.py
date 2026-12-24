from coins import *
from scipy.stats import rankdata


def count(E, v, h):
    R = []
    for lo, hi in [(2012, 2016), (2016, 2020), (2020, 2023), (2023, 2027)]:
        inc = (ix.year >= lo) & (h < ix.searchsorted(str(hi))) & np.isfinite(v)
        a = E.values[inc]
        y = v[inc]
        r = np.full(E.shape[1], np.nan)
        for mask in np.unique(np.isfinite(a).T, axis=0):
            if mask.sum() < 250:
                continue
            cols = np.all(np.isfinite(a) == mask[:, None], axis=0)
            X = rankdata(a[mask][:, cols], axis=0)
            b = rankdata(y[mask])
            X -= X.mean(0)
            b -= b.mean()
            r[cols] = X.T @ b / (np.linalg.norm(X, axis=0) * np.linalg.norm(b))
        R.append(r)
    R = np.array(R)
    fin = np.isfinite(R)
    eligible = fin.sum(0) >= 3
    return eligible & (
        ((R >= 0.05) | ~fin).all(0) | ((R <= -0.05) | ~fin).all(0)
    ), eligible


def run():
    A = pd.read_pickle(seven / "full7.pkl")["A"]
    repeats = pd.read_pickle(seven / "waveb.pkl")
    net = pd.read_pickle(seven / "net7.pkl")
    common = []
    for t, (_, E, _) in A.items():
        q = p.assign(BTC=close(t))
        E = E.filter(regex="^(?!MSCI)")
        r, h = targets(q)
        sg = np.sqrt(
            np.log(q.iloc[:, :2]).diff().pow(2).ewm(halflife=30, min_periods=60).mean()
        ).values * np.sqrt(21)
        baseM = np.array(
            [r[h <= i, 1].mean() if i >= 300 else np.nan for i in range(n)]
        )
        wins = []
        for name in ["NET frozen", "NET keeps learning"]:
            Z = [net[t, name]] + [
                v for (_, kind, x), v in repeats if kind == "net" and x[:2] == (t, name)
            ]
            scores = []
            for z in Z:
                f = np.expm1(np.c_[D, baseM] + sg * z[:, [0, 3]])
                scores.append(
                    [
                        ledger(q.iloc[k:], strategy(f[k - 1 - u : -2 - u]))[0]
                        for u in range(6)
                    ]
                )
            wins.append(np.log(scores))
        print(
            "keeps wins gm, no extra delay",
            t,
            np.shape(wins),
            sum(wins[1].mean(1) > wins[0].mean(1)),
            sum(wins[1][:, 0] > wins[0][:, 0]),
        )
        v = (r[:, 0] - r[:, 1]) / sg[:, 0]
        ii = np.isfinite(v)
        ok, el = count(E, v, h)
        print(t, ok.sum(), el.sum(), E.columns[ok].tolist())
        trial = []
        for s in np.random.default_rng(7).integers(250, ii.sum() - 250, 200):
            u = v.copy()
            u[ii] = np.roll(v[ii], s)
            trial.append(count(E, u, h)[0].sum())
        print("avg", np.mean(trial))
        pool = [ok]
        den = []
        for s in np.random.default_rng(11).integers(250, n - 250, 300):
            hit, eligible = count(E, np.roll(v, s), h)
            pool.append(hit)
            den.append(sum(eligible))
        print("eligible range", min(den), max(den))
        common.append(np.array(pool))
    shared = np.logical_and.reduce(common)
    cnt = shared.sum(1)
    print("joint", E.columns[shared[0]], cnt[1:].mean(), np.mean(cnt >= cnt[0]))


if __name__ == "__main__":
    run()
