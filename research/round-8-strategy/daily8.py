"""Part A: every daily call against chance."""
from lib8 import *
from scipy.stats import binom
def die(c, cls, A, rng, B=4000):
    T = len(c); h0, g0 = (c == cls).mean(), A[np.arange(T), c].mean(); k = rng.integers(0, 3, (B, T)); h, g = (k == cls).mean(1), A[np.arange(T)[None], k].mean(1); pr = (cls >= 0) / 3; mu, sd = pr.sum(), np.sqrt((pr * (1 - pr)).sum())
    from scipy.stats import norm
    return dict(die_hit=float(h.mean()), p_die_hit=float(norm.sf((h0 * T - .5 - mu) / sd)), die_advantage=float(g.mean()), p_die_advantage=float(norm.sf(g0 / (g.std() + 1e-12))))
def monthly(c, cls, A, rng, step=21, B=4000):
    P, Q, N = [], [], []
    for s in range(step):
        i = np.arange(s, len(c), step); a, b, g = c[i], cls[i], A[i]; m = len(i); perm = np.argsort(rng.random((B, m)), 1); S = a[perm]; h = (S == b).mean(1); v = g[np.arange(m)[None], S].mean(1); P.append((1 + (h >= (a == b).mean() - 1e-12).sum()) / (B + 1)); Q.append((1 + (v >= g[np.arange(m), a].mean() - 1e-12).sum()) / (B + 1)); N.append(m)
    return dict(months=int(np.median(N)), p_month_hit=float(np.median(P)), p_month_advantage=float(np.median(Q)))
def table(P, days=30, thr=.5):
    rng = np.random.default_rng(8); out = {}
    for k, q in P.items():
        t, c, cls, A, y = daily(q, days, thr); d = shift_test(c, cls, A) | die(c, cls, A, rng) | monthly(c, cls, A, rng); d["money"] = float(money(q)); d["changes"] = int((np.diff(q) != 0).sum())
        d["by_call"] = {}
        for a in range(3):
            m = c == a
            if m.any(): T = len(c); off = np.arange(21, T - 20); S = np.stack([np.roll(m, o) for o in off]); w = S.sum(1); hh = (S & (cls == a)).sum(1) / w; aa = (S * A[:, a]).sum(1) / w; h, g = (cls[m] == a).mean(), A[m, a].mean(); d["by_call"][NAMES[a]] = dict(days=int(m.sum()), right=float(h), usual=float((cls == a).mean()), p_right=float((1 + (hh >= h - 1e-12).sum()) / (1 + len(off))), advantage=float(g), p_advantage=float((1 + (aa >= g - 1e-12).sum()) / (1 + len(off))), episodes=int((np.diff(np.r_[0, m.astype(int)]) == 1).sum()))
        out[k] = d
    return out
if __name__ == "__main__":
    F = models(); P = {k: pos(f) for k, f in F.items()}
    if (HERE / "comb8.pkl").exists(): P |= pd.read_pickle(HERE / "comb8.pkl")["P_primary"]
    ref = {"Bitcoin held": np.zeros(i1 - i0, int), "World shares held": np.ones(i1 - i0, int)}
    out = table(P); ho, ha = holm([out[k]["p_hit"] for k in P]), holm([out[k]["p_advantage"] for k in P])
    for k, a, b in zip(P, ho, ha): out[k]["holm_hit"], out[k]["holm_advantage"] = float(a), float(b)
    for k, q in ref.items(): t, c, cls, A, y = daily(q); rng = np.random.default_rng(8); out[k] = dict(days=len(c), hit=float((c == cls).mean()), advantage=float(A[np.arange(len(c)), c].mean()), money=float(money(q))) | die(c, cls, A, rng)
    t, c, cls, A, y = daily(ref["Bitcoin held"]); mix = {NAMES[a]: float((cls == a).mean()) for a in range(3)} | {"no call": float((cls < 0).mean())}
    json.dump(dict(first=str(p.index[t[0]].date()), last=str(p.index[t[-1]].date()), days=len(t), right_call_shares=mix, models=out), open(HERE / "daily8.json", "w"), indent=1); print(mix, len(t), p.index[t[0]].date(), p.index[t[-1]].date())
    for k, d in out.items():
        print(f"{k:38s} {d['money']:9.0f} hit {d['hit']:.3f}", f"chance {d.get('chance_hit', 0):.3f} p {d.get('p_hit', 9):.3f} holm {d.get('holm_hit', 9):.2f} | adv {d['advantage']:+.2f} (chance {d.get('chance_advantage', 0):+.2f}) p {d.get('p_advantage', 9):.3f} holm {d.get('holm_advantage', 9):.2f} | die p {d['p_die_hit']:.1e} {d['p_die_advantage']:.1e} | month p {d.get('p_month_hit', 9):.3f} {d.get('p_month_advantage', 9):.3f}"); [print("      ", a, {x: round(y, 3) for x, y in v.items()}) for a, v in d.get("by_call", {}).items()]
    rows = pd.DataFrame({"day": p.index[t].strftime("%Y-%m-%d"), "bitcoin_30d_pct": (100 * y[:, 0]).round(2), "shares_30d_pct": (100 * y[:, 1]).round(2), "bills_30d_pct": (100 * y[:, 2]).round(2), "right_call": np.where(cls < 0, "-", np.array(list("BMT"))[cls])} | {k: np.array(list("BMT"))[q[:len(t)]] for k, q in P.items()}); rows.to_csv(HERE / "calls.csv", index=False)
    f = pd.DataFrame({k: v for k0, g in F.items() for k, v in ((k0 + " | Bitcoin", (100 * g[t, 0]).round(3)), (k0 + " | shares", (100 * g[t, 1]).round(3)))}); f.insert(0, "day", rows.day); f.to_csv(HERE / "forecasts.csv", index=False)
