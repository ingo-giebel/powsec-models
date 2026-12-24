from six import *


def close(t):
    if t == "btc":
        return p.BTC
    h = np.load("../../round4/shared-data/" + t + "-1h.npz")
    hours = pd.to_datetime(h["ts"] + 3600, unit="s", utc=True)
    s = pd.Series(h["close"], hours)
    r = s.reindex(
        (ix + pd.Timedelta(hours=16)).tz_localize("America/New_York").tz_convert("UTC"),
        method="ffill",
    ).set_axis(ix)
    if t not in ("bch", "xlm"):
        cm = pd.Series(
            {
                pd.Timestamp(d["time"][:10]) + pd.Timedelta(days=1): float(
                    d.get("PriceUSD") or np.nan
                )
                for d in read(seven / "data" / ("cm_" + t + ".json"))
            }
        )
        r = r.fillna(cm.sort_index().reindex(ix, method="ffill", limit=5))
    return r


def periods7():
    w = {
        T: np.c_[np.sin(2 * np.pi * G / T), np.cos(2 * np.pi * G / T)]
        for T in np.arange(1.5, 8.01, 0.25)
    }
    result = {}
    for yr in range(2015, 2027):
        ok = (j <= ix.searchsorted(str(yr))) & np.isfinite(V)
        v = V[ok]
        score = {}
        for T, X in w.items():
            x = X[ok]
            score[T] = np.linalg.norm(
                v - x @ np.linalg.solve(x.T @ x + 0.15 * len(x) * np.eye(2), x.T @ v)
            )
        result[yr] = min(score, key=score.get)
    return result, w


def fit7(q, E):
    Ts, wave = periods7()
    sd = np.sqrt(
        np.log(q.BTC).diff().pow(2).ewm(halflife=30, min_periods=60).mean()
    ).values * np.sqrt(21)
    r = (targets(q)[0][:, 0] - D) / sd
    r = r.clip(-3, 3)
    z = np.zeros(n)
    d = z.copy()
    cols = E[["RATES.dollar", "RATES.two", "CARRY.gap63"]].values
    for t in range(ix.searchsorted("2015-07-01"), n, 21):
        ok = (j <= t) & np.isfinite(r)
        b = np.arange(t, min(n, t + 21))
        if sum(ok) < 500:
            continue

        def reg(X):
            x = X[ok]
            inc = np.isfinite(x).sum(0) >= 500
            x = x[:, inc]
            m = np.nanmean(x, 0)
            s = np.nanstd(x, 0) + 1e-9
            scale = lambda v: np.nan_to_num(((v - m) / s).clip(-4, 4))
            A = scale(x)
            return scale(X[b][:, inc]) @ np.linalg.solve(
                A.T @ A + 0.3 * len(A) * np.eye(A.shape[1]), A.T @ r[ok]
            )

        d[b] = reg(cols)
        for yr in set(ix[b].year):
            h = ix[b].year == yr
            z[b[h]] = reg(wave[Ts[yr]])[h]
    return [np.c_[np.expm1(D + sd * v), ms] for v in [z, (z + d) / 2]]


def check():
    A = pd.read_pickle(seven / "xrp7.pkl")["A"]
    ev = pd.read_pickle(seven / "evalb.pkl")
    for t in ["btc", "eth", "ltc", "xrp", "bch", "xlm"]:
        q = p.assign(BTC=close(t))
        begin = max(k, ix.get_loc(q.BTC.first_valid_index()))
        test = q.iloc[begin:]
        hold = ledger(test, np.zeros(len(test) - 1, int))
        dates = test.index[1:]
        other = (dates.year != 2022) & (dates < "2025-10-01")
        print(t, "hold", round(hold[0]))
        if t in A:
            assert np.allclose(q.BTC, A[t][0].BTC, equal_nan=True)
            fc = fit7(q, A[t][1])
            if t == "btc":
                btc = fc
            if t in ev:
                print(
                    "maxdiff",
                    np.nanmax(abs(fc[1][k:] - ev[t]["FB"]["RHYTHM B + DOLLAR"][k:])),
                )
        else:
            fc = btc
        for f in fc:
            vals = []
            for delay in range(6):
                z = strategy(f[k - 1 - delay : -2 - delay])[begin - k :]
                final, _, log = ledger(test, z)
                delta = log - hold[2]
                vals.append(
                    [
                        final,
                        np.exp(delta.sum()),
                        np.exp(delta[other].sum()),
                        np.exp(delta[dates.year == 2022].sum()),
                        np.exp(delta[dates >= "2025-10-01"].sum()),
                    ]
                )
            print(
                "base,gm,min",
                np.round(vals[0], 3),
                np.exp(np.log(vals).mean(0)).round(3),
                np.min(vals, axis=0)[1].round(2),
            )


if __name__ == "__main__":
    check()
