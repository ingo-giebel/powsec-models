from checks import *
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.neural_network import MLPRegressor
import warnings

warnings.simplefilter("ignore", UserWarning)
H = pd.to_datetime(
    ["2009-01-03", "2012-11-28", "2016-07-09", "2020-05-11", "2024-04-20", "2028-04-20"]
)


def phase(ix, causal):
    i = H.searchsorted(ix, side="right") - 1
    days = (ix - H[i]).days.to_numpy()
    duration = 1461 if causal else (H[i + 1] - H[i]).days.to_numpy()
    a = 2 * np.pi * days / duration
    if not causal:
        a = (ix.values - H.values[i]) * (2 * np.pi) / (H.values[i + 1] - H.values[i])
    return np.c_[np.sin(a), np.cos(a)]


def power(p, s):
    age = lambda a: (a - H[0]).days.to_numpy(dtype=float)
    x = np.log(age(s.index))
    v = np.log(s.values)
    n = np.arange(len(s)) + 1
    X = x.cumsum() / n
    Y = v.cumsum() / n
    b = ((x * v).cumsum() / n - X * Y) / np.maximum((x * x).cumsum() / n - X * X, 1e-12)
    i = s.index.searchsorted(p.index) - 1
    d = age(p.index)
    return np.log(p.BTC.values) - ((Y - b * X)[i] + b[i] * np.log(d)), b[i] * np.log(
        (d + 30) / d
    )


def history():
    s = raw()[1]
    cm = pd.Series(
        {
            pd.Timestamp(v["time"][:10]): float(v["PriceUSD"])
            for v in read(Path("../../forecast-models/round2/cm.json"))
            if v.get("PriceUSD") and v["time"][:10] < "2011-08-18"
        }
    )
    return pd.concat([cm, s]).sort_index()


def matrix(p, causal, fake):
    cols = []
    for l in np.log(p.iloc[:, :2]).T.values:
        x = pd.Series(l)
        cols.extend(
            [x.diff(h) for h in (21, 63, 252)]
            + [
                x - x.rolling(200).mean(),
                np.log(x.diff().rolling(21).std()),
                x - x.rolling(252).max(),
            ]
        )
    return np.column_stack(
        cols
        + [
            np.log(p.BTC).diff(5),
            np.log(p["5EVIX"]),
            np.log(p[["BIL", "IEF", "GLD"]]).diff(63),
            power(p, p.BTC if fake else history())[0],
            phase(p.index, causal),
        ]
    )


def boost(seed):
    return HistGradientBoostingRegressor(
        max_iter=150,
        max_leaf_nodes=7,
        min_samples_leaf=100,
        learning_rate=0.03,
        l2_regularization=10,
        early_stopping=False,
        random_state=seed,
    )


def model5(p, X, name, idx, ntrees):
    y, j = targets(p)
    v = y[:, idx]
    good = np.isfinite(X).all(1)
    out = np.full(len(p), np.nan)
    seed = cfg["seed"]
    step = 63 if name in ["forest", "boosting", "network"] else 21
    for t in range(p.index.searchsorted("2015-07-01"), len(p), step):
        i = (j <= t) & good
        rows = slice(t, t + step)
        x = X[i]
        m = x.mean(0)
        sd = x.std(0) + 1e-9
        A = (x - m) / sd
        B = ((X[rows] - m) / sd).clip(-5, 5)
        target = v[i]
        c = target.mean()
        s = target.std()
        u = (target - c) / s
        if name == "forest":
            g = (
                RandomForestRegressor(
                    n_estimators=ntrees,
                    min_samples_leaf=60,
                    max_features=0.33,
                    n_jobs=1,
                    random_state=seed,
                )
                .fit(A, u)
                .predict(B)
            )
        elif name == "boosting":
            g = boost(seed).fit(A, u).predict(B)
        elif name == "network":
            g = np.mean(
                [
                    MLPRegressor(
                        hidden_layer_sizes=(16, 8),
                        alpha=30,
                        max_iter=150,
                        learning_rate_init=0.003,
                        random_state=seed + k,
                    )
                    .fit(A, u)
                    .predict(B)
                    for k in range(5)
                ],
                0,
            )
        elif name == "ridge":
            g = B @ np.linalg.solve(
                A.T @ A + np.eye(A.shape[1]) * 0.3 * len(A), A.T @ u
            )
        else:
            g = B @ np.linalg.lstsq(A, u, rcond=None)[0]
        out[rows] = c + s * g
    return out


def real():
    p = raw()[0]
    a = pd.read_pickle(base / "full.pkl")
    k = p.index.get_loc(start)
    print(
        "matrix max diff",
        np.nanmax(abs(matrix(p, False, False) - a["f"].values[:, :20])),
    )
    for causal in [False, True]:
        X = matrix(p, causal, False)
        fc = {q: np.log1p(u) for q, u in a["F"].items() if q not in ["average", "mean"]}
        if not causal:
            trial = X.copy()
            i = H.searchsorted(p.index, side="right") - 1
            ang = (
                2
                * np.pi
                * (p.index - H[i]).days.to_numpy()
                / (H[i + 1] - H[i]).days.to_numpy()
            )
            trial[:, 18:] = np.c_[np.sin(ang), np.cos(ang)]
            temp = model5(p, trial, "boosting", 0, 300)
            avg = np.log1p(a["F"]["average"])
            avg[:, 0] += (temp - fc["boosting"][:, 0]) / 9
            print(
                "float phase max delta, outcome",
                np.max(abs(trial[:, 18:] - X[:, 18:])),
                ledger(p.iloc[k:], strategy(np.expm1(avg[k - 1 : -2])))[:2],
            )
        for name in ["cycle", "ridge", "forest", "boosting", "network"]:
            v = model5(p, X[:, 18:] if name == "cycle" else X, name, 0, 300)
            print(causal, name, np.nanmax(abs(fc[name][:, 0] - v)), flush=True)
            fc[name][:, 0] = v
        f = np.expm1(np.mean(list(fc.values()), axis=0))
        z = strategy(f[k - 1 : -2])
        print(
            "annualized phase fixed?",
            causal,
            ledger(p.iloc[k:], z)[:2],
            sum(z != strategy(a["F"]["average"][k - 1 : -2])),
            flush=True,
        )


def placebo(k):
    p = shuffled(raw()[0], k)
    X = matrix(p, False, True)
    t = p.index.get_loc(start)
    j = p.index.get_loc("2016-01-04")
    fc = {}
    y, h = targets(p)
    trial = []
    for m in ["trend", "momentum", "cycle", "ridge", "forest", "boosting", "average"]:
        if m == "average":
            f = np.mean(list(fc.values()), axis=0)
        else:

            def col(a):
                n = 6 * a
                if m == "cycle" and a:
                    return np.array(
                        [
                            y[h <= i, 1].mean() if i >= 300 else np.nan
                            for i in range(len(p))
                        ]
                    )
                sub = {
                    "trend": np.sign(X[:, [n + 3]]),
                    "momentum": X[:, n : n + 3],
                    "cycle": X[:, 18:],
                }.get(m, X if not a else X[:, [6, 7, 8, 9, 10, 11, 13, 14, 15, 16]])
                return model5(p, sub, m, a, 60)

            f = fc[m] = np.c_[col(0), col(1)]
        f = np.expm1(f)
        dev = p.iloc[j:t]
        best = max(
            [
                (ledger(dev, strategy(f[j - 1 : t - 2], x, e, r))[0], (x, e, r))
                for r, xs in [(False, [0, 0.02, 0.05, 0.1, 0.2, 0.5]), (True, [0.5])]
                for x in xs
                for e in [1, 5, 21]
            ],
            key=lambda q: q[0],
        )
        trial.append(
            (
                best[0],
                m,
                best[1],
                ledger(p.iloc[t:], strategy(f[t - 1 : -2], *best[1]))[0],
            )
        )
    value = max(trial, key=lambda x: x[0])
    ref = next(
        q[3]["chosen"] for q in read(base / "robust.json") if q[:2] == ["placebo", k]
    )
    print("world", k, value, ref, flush=True)
    return np.isclose(value[-1], ref["final"])


if __name__ == "__main__":
    real()
    for k in [0, 99, 199]:
        placebo(k)
