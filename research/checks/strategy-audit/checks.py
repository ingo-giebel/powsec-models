from alignment import *
from functools import lru_cache


@lru_cache
def raw():
    ix = etf("SPY").dropna().loc["2011-08-19":].index
    prices = pd.DataFrame(
        {
            t: etf(t).dropna().reindex(ix, method="ffill")
            for t in "URTH BIL SPY QQQ ACWI GLD IEF 5EVIX".split()
        }
    )
    j = prices.URTH.first_valid_index()
    px = etf("5E990100-USD-STRD").dropna().reindex(ix, method="ffill")
    prices.URTH = prices.URTH.fillna(px / px[j] * prices.URTH[j])
    price = coin().reindex(ix)
    v = read(Path("../../forecast-models/round2/bitstamp.json"))
    s = pd.Series({pd.Timestamp(d): q[3] for d, q in v.items()}).sort_index()
    price = price.fillna(s.shift(freq="D").reindex(ix, method="ffill"))
    prices.insert(0, "BTC", price)
    return prices, s


def targets(p):
    ix = p.index
    deadline = ix + pd.Timedelta(days=30)
    known = ix.searchsorted(deadline, side="right") - 1
    v = np.log(p.iloc[:, :2].values)
    y = v[known] - v
    bad = deadline > ix[-1]
    known[bad] = len(ix)
    y[bad] = np.nan
    return y, known


def strategy(f, th=0.5, step=1, rel=True, memory=True):
    b, m = f[::step].T
    cash = (b < 0) & (m < 0)
    diff = b - m
    change = (np.abs(diff) > 0) & (np.abs(diff) >= (abs(m) * th if rel else th))
    change &= (~cash) | memory
    last = np.maximum.accumulate(np.where(change, np.arange(len(diff)) + 1, 0))
    return np.repeat(np.where(cash, 2, np.r_[1, (diff < 0).astype(int)][last]), step)[
        : len(f)
    ]


def shifted(p, z):
    n = len(z)
    money = [ledger(p, np.roll(z, j))[0] for j in [0, *range(21, n - 20)]]
    return np.array(money)


def shuffled(p, k):
    x = np.log(p.BTC.to_numpy())
    r = np.diff(x)
    idx = np.random.default_rng(1000 + k).integers(
        len(r) - 62, size=(len(r) + 62) // 63
    )
    s = np.lib.stride_tricks.sliding_window_view(r, 63)[idx].flatten()[: len(r)]
    return p.assign(BTC=np.exp(x[0] + np.r_[0, s.cumsum()]))


def main():
    p, s = raw()
    a = pd.read_pickle(base / "full.pkl")
    dev = pd.read_pickle(base / "dev.pkl")
    print("raw diff", np.nanmax(abs(p.values - a["p"].values), axis=0))
    k = p.index.get_loc(start)
    print(
        "dev differences",
        [(q, np.nanmax(abs(a["F"][q][:k] - v))) for q, v in dev["F"].items()],
    )
    for cut in ["2019-12-31", "2024-03-01"]:
        t = p.index.get_loc(cut)
        y, j = targets(p)
        u, l = targets(p.iloc[: t + 1])
        ex = p.index[: t + 1][(j[: t + 1] <= t) & (l > t)]
        v = np.expm1(y[j <= t].mean(0))
        print(cut, ex, v, a["F"]["mean"][t], v - np.expm1(np.nanmean(u, axis=0)))
    test = p.loc[start:]
    f = a["F"]["average"][k - 1 : -2]
    z = strategy(f)
    v = shifted(test, z)
    print(
        "shift",
        len(v),
        sum(v >= v[0]),
        np.mean(v >= v[0]),
        "counts",
        np.unique(
            [np.count_nonzero(np.diff(np.roll(z, i))) for i in range(21, len(z) - 20)],
            return_counts=True,
        ),
    )
    early = "2020-11-27 2020-12-24 2021-11-26 2022-11-25 2023-07-03 2023-11-24 2024-07-03 2024-11-29 2024-12-24 2025-07-03 2025-11-28 2025-12-24 2026-11-27".split()
    q = test.copy()
    q.loc[early, "BTC"] = coin(hour=13).loc[early]
    print("early", len(early), ledger(q, z)[:2])
    print("rule")
    for m, x in a["F"].items():
        u = x[k - 1 : -2]
        v = strategy(u)
        r = strategy(u, memory=False)
        print(
            m,
            "memory days",
            sum(v != r),
            "simple vs log",
            sum(v != strategy(np.log1p(u))),
            "money",
            round(ledger(test, v)[0]),
            round(ledger(test, r)[0]),
            "half-day switches",
            len(set(test.index[1:-1][np.diff(v) != 0]) & set(pd.to_datetime(early))),
        )
    for u in [f, np.log1p(f)]:
        b, m = u.T
        v = strategy(np.c_[b, m])
        print(
            "sensitivity",
            [
                (sty, round(ledger(test, signals(u, sty))[0]))
                for sty in ["threshold_first", "symmetric", "gross", "points"]
            ],
        )
    print("initial MSCI", ledger(test, np.r_[1, z[1:]])[:2])
    print("lag two", ledger(test, strategy(a["F"]["average"][k - 2 : -3]))[:2])
    # Independently regenerate all placebo paths, not the model fits in this step
    ans = []
    cases = read(base / "robust.json")
    for tag, i, _, row in cases:
        if tag != "placebo":
            continue
        q = shuffled(p, i).loc[start:]
        hb = q.BTC.iloc[-1] / q.BTC.iloc[0] * 99800 - 1e5
        hm = q.URTH.iloc[-1] / q.URTH.iloc[0] * 99950 - 1e5
        g = row["chosen"]["final"] - 1e5
        u = (hb + hm) / 2
        ans.append([(g - u) / abs(u), (g - hb) / abs(hb), hb, u])
        assert np.isclose(ans[-1][0], row["chosen"]["blend"]) and np.isclose(
            ans[-1][1], row["chosen"]["btc"]
        )
    x = np.array(ans)
    print(
        "placebos",
        len(x),
        (x[:, :2, None] >= [0.2, 1, 2.76]).sum(0),
        "losses",
        (x[:, 2:] < 0).sum(0),
    )
    w = pd.read_pickle(six / "wave2.pkl")
    s6 = np.array([shifted(test, z[-len(test) + 1 :]) for z in w["P"].values()])
    print("42 max", s6[:, 0].max(), sum(s6.max(0) >= s6[:, 0].max()), s6.shape)
    print("adaptive", read(base / "results.json")["family"]["adaptive"]["chosen"])


if __name__ == "__main__":
    main()
