from checks import *

p = raw()[0]
a = p.index.get_loc("2016-01-04")
k = p.index.get_loc(start)
P = p.iloc[k:]
F = pd.read_pickle(base / "full.pkl")["F"]
S = {}
count = 0
for name, v in F.items():
    for rel, th in [(False, x) for x in cfg["grid"]["threshold_points"]] + [
        (True, 0.5)
    ]:
        for every in [1, 5, 21]:
            args = (th, every, rel)
            z = strategy(v[a - 1 : -2], *args)
            g = ledger(p.iloc[a:], z)[2]
            S[name, rel, th, every] = np.r_[0, g.cumsum()]
            f = v[k - 1 : -2]
            v1 = strategy(f, *args)
            v2 = strategy(f, *args, memory=False)
            if np.any(v1 != v2):
                count += 1
                if count < 4:
                    print(
                        "memory",
                        name,
                        rel,
                        th,
                        every,
                        round(ledger(P, v1)[0]),
                        round(ledger(P, v2)[0]),
                    )
print("memory differing", count)
for year in range(2020, 2027):
    i = p.index.searchsorted(str(year)) - a
    print(year, [max(S, key=lambda u: S[u][i - d]) for d in (0, 1)])
for m, x in pd.read_pickle(six / "wave2.pkl")["P"].items():
    if m != "BAG BOOSTING cal":
        continue
    z = x[k - a :]
    print("bag switches", P.index[1:-1][np.diff(z) != 0].strftime("%F").tolist())


# Dates are New York local time. No import or execution of the live program.
def accepts(day, written, session):
    u = pd.Timestamp(session)
    return pd.Timestamp(day) < u and pd.Timestamp(written) < u + pd.Timedelta(
        hours=13 if (u.month, u.day) == (12, 24) else 16
    )


print("Black Friday", accepts("2027-11-24", "2027-11-26 14:00", "2027-11-26"))
print(
    "stale",
    accepts("2027-01-04", "2027-01-05 16:01", "2027-01-05"),
    accepts("2027-01-04", "2027-01-05 16:01", "2027-01-06"),
)
