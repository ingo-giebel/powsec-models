"""Part D: crude rules, usual numbers and grid. Decision at the close of t, trade at t+1, costs as for the models."""
from lib8 import *
P0 = p.BTC; S0 = p.MSCI; T = np.arange(n)
def held(sig, other=1):
    """sig: bool per day (True = Bitcoin); -> position for i0..i1-1"""
    s = np.asarray(sig)[i0 - 1:i1 - 1]; return np.where(s, 0, other)
def state(buy, sell, start=True):
    """switches on at buy, off at sell, remembers in between; from the first day of the data"""
    o = np.empty(n, bool); s = start
    for t in range(n):
        if buy[t]: s = True
        elif sell[t]: s = False
        o[t] = s
    return o
def average(k): return held((P0 > P0.rolling(k).mean()).values)
def cross(a, b): return held((P0.rolling(a).mean() > P0.rolling(b).mean()).values)
def dual(m):
    k = 21 * m; b, s, c = (np.log(p[x]).diff(k).values for x in e.A); w = np.where((b > s) & (b > c), 0, np.where(s > c, 1, 2)); mon = p.index.month.values; o = np.empty(n, int); cur = 1
    for t in range(n):
        if t == n - 1 or mon[t + 1] != mon[t]: cur = w[t]
        o[t] = cur
    o[i0 - 1] = w[i0 - 1]; return o[i0 - 1:i1 - 1]
def stop(d, u):
    v = P0.values; o = np.empty(n, bool); s = True; ref = v[0]
    for t in range(n):
        if s:
            ref = max(ref, v[t])
            if v[t] <= ref * (1 - d): s, ref = False, v[t]
        else:
            ref = min(ref, v[t])
            if v[t] >= ref * (1 + u): s, ref = True, v[t]
        o[t] = s
    return held(o)
def dip(d):
    hi = P0.cummax().values; v = P0.values; return held(state(v <= hi * (1 - d), v >= hi, True))
def mayer(hi, lo=1.): x = (P0 / P0.rolling(200).mean()).values; return held(state(x < lo, x > hi))
def mvrv(hi, lo=1.): x = np.exp(E["CHAIN.mvrv"].values); return held(state(x < lo, x > hi))
X, _ = m6.macro("2026-12-23"); FNG = X["fng"].reindex(p.index, method="ffill").values
def greed(lo, hi): return held(state(FNG < lo, FNG > hi))
def may(): m = p.index.month.values; return held((m <= 4) | (m >= 11))
def halving(leave, out):
    s = np.ones(n, bool)
    for h in M5.HALVINGS[1:5]: a, b = h + pd.DateOffset(months=leave), h + pd.DateOffset(months=leave + out); s &= ~((p.index >= a) & (p.index < b))
    return held(s)
def mixed(w, rebal=True):
    """monthly rebalanced weights, costs on the amounts traded"""
    v = np.array(w, float) * 1e5 * (1 - (np.array(w) * e.COST).sum()); o = [v.sum()]; mon = p.index[i0:i1 + 1].month.values
    for t in range(i1 - i0):
        v = v * (1 + R[t]); 
        if rebal and t + 1 < i1 - i0 and mon[t + 1] != mon[t]: z = v.sum() * np.array(w); v = z * (1 - (np.abs(z - v) * e.COST).sum() / v.sum())
        o.append(v.sum())
    return np.array(o)
def parts(k):
    """k equal monthly purchases of Bitcoin, the rest waits in Treasury bills"""
    bills, coin = 1e5, 0.; o = [1e5]; mon = p.index[i0:i1 + 1].month.values; left = k; piece = None
    for t in range(i1 - i0):
        if left and (t == 0 or mon[t] != mon[t - 1]): a = bills / left; bills -= a; coin += a * (1 - e.COST[2]) * (1 - e.COST[0]); left -= 1
        coin *= 1 + R[t, 0]; bills *= 1 + R[t, 2]; o.append(coin + bills)
    return np.array(o)
RULES = {"Halving clock": (halving, (18, 12), [(a, b) for a in (12, 15, 18, 21, 24) for b in (9, 12, 15)]), "Price above its average": (average, (200,), [(k,) for k in (50, 100, 150, 200, 250, 300)]), "Two averages cross": (cross, (50, 200), [(20, 100), (50, 200), (100, 300)]), "Best of the last year": (dual, (12,), [(3,), (6,), (12,)]), "Sell after a fall": (stop, (.2, .2), [(a, b) for a in (.1, .2, .3, .4) for b in (.1, .2, .3, .4)]), "Buy the dip": (dip, (.5,), [(.3,), (.5,), (.7,)]), "Mayer multiple": (mayer, (2.4,), [(2.0,), (2.4,), (2.8,)]), "Market value against purchase value": (mvrv, (3.5,), [(3.0,), (3.5,), (4.0,)]), "Fear and greed": (greed, (20, 80), [(10, 90), (20, 80), (25, 75)]), "Sell in May": (may, (), [()])}
if __name__ == "__main__":
    out = {}; P = {}
    for k, (f, u, grid) in RULES.items():
        q = f(*u); w = e.wealth(q, R); g = [float(money(f(*x))) for x in grid]; t, c, cls, A, y = daily(q); s = shift_test(c, cls, A); P[k] = q
        out[k] = dict(usual=list(u), final=float(w[-1]), changes=int((np.diff(q) != 0).sum()), fall=float((w / np.maximum.accumulate(w) - 1).min()), grid={str(x): v for x, v in zip(grid, g)}, low=min(g), high=max(g), above_bitcoin=sum(v > HOLD for v in g), settings=len(g), hit=s["hit"], p_hit=s["p_hit"], advantage=s["advantage"], p_advantage=s["p_advantage"], share=[float((q == a).mean()) for a in range(3)], later=[float(money(np.r_[np.full(x, q[0]), q[:len(q) - x]])) for x in range(6)])
    W = {"Bitcoin held": e.wealth(np.zeros(i1 - i0, int), R), "World shares held": e.wealth(np.ones(i1 - i0, int), R), "Treasury bills held": e.wealth(np.full(i1 - i0, 2), R), "Half Bitcoin, half shares, never rebalanced": mixed((.5, .5, 0), False), "Half and half, rebalanced monthly": mixed((.5, .5, 0)), "60% shares, 40% bills": mixed((0, .6, .4)), "10% Bitcoin, 90% shares": mixed((.1, .9, 0)), "Bitcoin in 12 monthly parts": parts(12), "Bitcoin in 24 monthly parts": parts(24), "Bitcoin in 48 monthly parts": parts(48)}
    for k, w in W.items(): out[k] = dict(final=float(w[-1]), fall=float((w / np.maximum.accumulate(w) - 1).min()))
    rng = np.random.default_rng(88); chance = {}; m = i1 - i0
    for name, every in (("every month", 21), ("every 6 months", 126), ("every year", 252)):
        fin = []
        for _ in range(10000):
            ch = rng.random(m) < 1 / every; ch[0] = True; k = np.flatnonzero(ch); a = [rng.integers(3)]
            for _ in k[1:]: a.append((a[-1] + rng.integers(1, 3)) % 3)
            fin.append(money(np.repeat(a, np.diff(np.r_[k, m]))))
        fin = np.array(fin); chance[name] = dict(median=float(np.median(fin)), p95=float(np.quantile(fin, .95)), p99=float(np.quantile(fin, .99)), best=float(fin.max()), above_bitcoin=float((fin > HOLD).mean()), above_baseline=float((fin >= 1896251).mean()), above_trees=float((fin >= 3828587).mean()))
    json.dump(dict(rules=out, chance=chance, bitcoin=HOLD), open(HERE / "rules8.json", "w"), indent=1, default=float); pd.to_pickle(P, HERE / "rules8.pkl")
    for k, v in sorted(out.items(), key=lambda x: -x[1]["final"]): print(f"{k:44s}{v['final']:10.0f} fall {v['fall']:.0%} changes {v.get('changes', 0):4d}", (f"grid {v['low'] / 1e6:.2f} to {v['high'] / 1e6:.2f} above BTC {v['above_bitcoin']}/{v['settings']} hit {v['hit']:.3f} p {v['p_hit']:.3f} adv {v['advantage']:.2f} p {v['p_advantage']:.3f} later {[round(x / 1e6, 2) for x in v['later']]}" if "grid" in v else ""))
    print(json.dumps(chance, indent=0)); print({k: v for k, v in out["Halving clock"]["grid"].items()})
