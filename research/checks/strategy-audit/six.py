from fits import *

p = raw()[0]
ix = p.index
k = ix.get_loc(start)
n = len(p)
D = power(p, history())[1]
S = np.sqrt(
    np.log(p.BTC).diff().pow(2).ewm(halflife=30, min_periods=60).mean()
).values * np.sqrt(21)
y, j = targets(p)
V = np.clip((y[:, 0] - D) / S, -3, 3)
w = pd.read_pickle(six / "wave2.pkl")
ms = w["avg"]["RISK"][:, 1]
a = ix.get_loc("2016-01-04")
G = (ix - ix[0]).days.to_numpy() / 365.25


def predict(X, bag=None):
    step = 21 if bag is None else 63
    first = ix.searchsorted(
        pd.Timestamp("2015-07-01") + pd.Timedelta(days=9 * (bag or 0))
    )
    v = np.zeros(n)
    for t in range(first, n, step):
        train = (j <= t) & np.isfinite(V)
        ind = np.isfinite(X[train]).sum(0) >= 500
        A = X[train][:, ind]
        q = slice(t, t + step)
        m = np.nanmean(A, 0)
        s = np.nanstd(A, 0) + 1e-9
        scale = lambda x: np.nan_to_num(((x - m) / s).clip(-4, 4))
        A = scale(A)
        B = scale(X[q][:, ind])
        r = V[train]
        if bag is None:
            v[q] = B @ np.linalg.solve(
                A.T @ A + 0.3 * len(A) * np.eye(A.shape[1]), A.T @ r
            )
        else:
            v[q] = boost(cfg["seed"] + 100 * bag).fit(A, r).predict(B)
    return np.expm1(D + S * v)


def positions(b):
    return strategy(np.c_[b, ms][a - 1 : -2])


def rhythm():
    grid = np.arange(1.5, 8.01, 0.25)
    X = {T: np.c_[np.sin(2 * np.pi * G / T), np.cos(2 * np.pi * G / T)] for T in grid}
    Y = ix[a:-1].year
    allT = []
    for year in range(2016, 2027):
        t = ix.searchsorted(str(year))
        pair = []
        for stop in [t, t - 1]:
            ok = (j <= stop) & np.isfinite(V)
            v = V[ok]
            score = []
            for T in grid:
                A = X[T][ok]
                coef = np.linalg.solve(A.T @ A + 0.15 * len(v) * np.eye(2), A.T @ v)
                score.append(np.linalg.norm(v - A @ coef))
            pair.append(grid[np.argmin(score)])
        print("period", year, *pair, "same-close labels", sum(j == t))
        allT.append(pair)
    Z = {T: positions(predict(X[T])) for T in np.unique(allT)}
    for i in [0, 1]:
        z = np.concatenate([Z[row[i]][Y == yr] for yr, row in enumerate(allT, 2016)])
        print(
            "rhythm difference",
            sum(z != pd.read_pickle(six / "rhythm6.pkl")["pos"]),
            ledger(p.iloc[k:], z[k - a :])[:2],
        )


def trees():
    F = pd.read_pickle(six / "inputs-full.pkl").filter(regex="^(?!MSCI)")
    print("phase max diff", np.max(abs(F.iloc[:, -2:].values - phase(ix, False))))
    print("drift diff", max(abs(D - pd.read_pickle(six / "full.pkl")["drift"])))
    for causal in [False, True]:
        if causal:
            F.iloc[:, -2:] = phase(ix, True)
        b = np.mean([predict(F.values, i) for i in range(9)], 0)
        z = positions(b)
        print(
            "trees",
            causal,
            np.nanmax(abs(b[k - 1 :] - w["avg"]["BOOSTING cal"][k - 1 :, 0])),
            sum(z != w["P"]["BAG BOOSTING cal"]),
            ledger(p.iloc[k:], z[k - a :])[:2],
            flush=True,
        )


if __name__ == "__main__":
    rhythm()
    trees()
