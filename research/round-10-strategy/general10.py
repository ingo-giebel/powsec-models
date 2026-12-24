"""Round 10, part C8: are the two warnings general? 98 markets, 2014 to 2026, daily, against Treasury bills. Read ../PLAN.md first."""
import sys; from pathlib import Path
HERE = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(HERE.parent / "round9/code")]
from value9 import *
import models9 as m9, torch, nets8
from concurrent.futures import ProcessPoolExecutor
HERE = Path(__file__).resolve().parents[1]; R9 = HERE.parent / "round9"; YEARS = range(2014, 2027); COST = .0005; g0 = r.ix(p, "2014-01-02"); g1 = n - 1
def series():
    out = {}
    for f in sorted((R9 / "data").glob("*.json")):
        q = json.load(open(f))["chart"]["result"][0]; c = q["indicators"].get("adjclose", [{}])[0].get("adjclose") or q["indicators"]["quote"][0]["close"]; s = pd.Series(c, pd.to_datetime(q["timestamp"], unit="s", utc=True).tz_convert(q["meta"]["exchangeTimezoneName"]).tz_localize(None).normalize(), dtype=float).dropna(); s = s[s > 0]; s = s[~s.index.duplicated(keep="last")]
        if len(s) >= 1500: l = np.log(s).diff().clip(-.3, .3).fillna(0).cumsum(); out[f.stem] = l
    return out
def parts(l):
    """on the US calendar: price, swing, drift, inputs; fresh: the market closed on this day; its own surprise over the next 21 sessions and the day on which it is known"""
    d = l.diff(); sg_ = (d.pow(2).ewm(halflife=30, min_periods=60).mean() * 21) ** .5; mu = d.expanding(504).mean() * 21; at = lambda x: pd.Series(x, l.index).reindex(CAL, method="ffill", limit=15).values; v = ((l.shift(-21) - l - mu) / (sg_ + 1e-9)).clip(-3, 3); k = pd.Series(l.index, l.index).shift(-21); own = lambda x: x.reindex(CAL).values; return at(l.values), at(sg_.values), at(mu.values), pd.DataFrame(m9.features(l), l.index).reindex(CAL, method="ffill", limit=15).values, CAL.isin(l.index), own(v), own(k)
def net(a):
    """pretraining step only, all markets with outcomes before January 1 of the year"""
    y, s = a; torch.set_num_threads(1); MX, MV, MD = pd.read_pickle(R9 / "markets.pkl"); m = np.flatnonzero(MD < np.datetime64(f"{y}-01-01")); mu, sd = MX[m].mean(0), MX[m].std(0) + 1e-6; mc = np.digitize(MV, m9.EDGES); S_ = ((MX[m] - mu) / sd).astype("float32"); T = torch.from_numpy(mc[m].astype("int64")); seed = m9.SEED + 1000 * s + y; N = nets8.Net(14, m9.HID, m9.K, seed); rng = np.random.default_rng(seed); opt = torch.optim.Adam(N.parameters(), .003)
    for i in range(1500):
        if i == 1000: opt.param_groups[0]["lr"] = .001
        j = rng.integers(0, len(S_), (nets8.MEMBERS, 512)); l = torch.nn.functional.cross_entropy(N(torch.from_numpy(S_[j])).reshape(-1, m9.K), T[j].reshape(-1)) * nets8.MEMBERS + 1e-4 * sum((w ** 2).sum() for w in N.parameters()); opt.zero_grad(); l.backward(); opt.step()
    return a, (mu, sd, N, np.array([MV[m][mc[m] == c].mean() for c in range(m9.K)]))
def tradable(q, fresh):
    """a change waits for the next day on which the market itself closes"""
    q = q.copy()
    for t in range(1, len(q)): q[t] = np.where(fresh[t], q[t], q[t - 1])
    return q
def held(fc, bill, keep0=True):
    """1: hold the market, 0: bills. A change needs a lead of at least half of the return expected from bills"""
    q = np.empty(len(fc), bool); cur = keep0; d = fc - bill; need = .5 * np.abs(bill)
    for t in range(len(fc)):
        if np.isfinite(d[t]):
            if d[t] >= need[t] and d[t] > 0: cur = True
            elif -d[t] >= need[t] and d[t] < 0: cur = False
        q[t] = cur
    return q
if __name__ == "__main__":
    SR = series(); names = list(SR); X = {k: parts(l) for k, l in SR.items()}
    with ProcessPoolExecutor(12) as ex: NT = dict(ex.map(net, [(y, s) for y in YEARS for s in range(3)]))
    LP, SG, MU = (np.column_stack([X[k][i] for k in names]) for i in (0, 1, 2)); FE = np.stack([X[k][3] for k in names], 1); M = len(names); yr = CAL.year.values; ES = np.full((n, M), np.nan)
    for y in YEARS:
        t = np.flatnonzero(yr == y); z = FE[t].reshape(-1, 14); ok = np.isfinite(z).all(1); acc = np.zeros(len(z))
        for s in range(3):
            mu, sd, N, vc = NT[y, s]
            with torch.no_grad(): P = torch.softmax(nets8.out(N, ((np.nan_to_num(z) - mu) / sd).astype("float32")), -1).mean(0).numpy()
            acc += P @ vc / 3
        ES[t] = np.where(ok, acc, np.nan).reshape(len(t), M)
    # stress: one ridge for the mean surprise of all markets over the next 21 trading days
    FR, V, KN = (np.column_stack([X[k][i] for k in names]) for i in (4, 5, 6)); target = np.nanmean(np.where(np.isfinite(V), V, np.nan), 1); kd = np.array([np.datetime64("2100-01-01") if not np.isfinite(V[t]).any() else KN[t][np.isfinite(V[t])].max() for t in range(n)]).astype("datetime64[ns]"); known = np.searchsorted(CAL.values, kd); C = [c for c in E if c.startswith("RISK.")]; Xs = E[C].values; zs = np.zeros(n)
    for t in range(g0, n, 21): k = np.flatnonzero((known <= t) & np.isfinite(target) & (np.arange(n) >= r.ix(p, "2012-01-03"))); q = np.arange(t, min(t + 21, n)); A, B_, _ = m6.scale(Xs, k, q); zs[q] = B_ @ np.linalg.solve(A.T @ A + .3 * len(A) * np.eye(A.shape[1]), A.T @ target[k])
    bill = np.r_[np.zeros(21), p.TBILL.values[21:] / p.TBILL.values[:-21] - 1]; RM = np.expm1(np.diff(LP, axis=0)); RB = p.TBILL.values[1:] / p.TBILL.values[:-1] - 1; T = np.arange(g0 + 1, g1); m = len(T); live_ = np.isfinite(LP[T]) & np.isfinite(LP[T + 1]) & np.isfinite(MU[T]) & np.isfinite(ES[T - 1]); H = {}
    for k, sur in (("network", ES), ("stress", np.repeat(zs[:, None], M, 1))): fc = np.expm1(MU + SG * sur); H[k] = np.column_stack([held(fc[T - 1, j], bill[T - 1]) for j in range(M)])          # decided the day before
    H["either"] = H["network"] & H["stress"]; H = {k: tradable(q, FR[T]) for k, q in H.items()}
    def logs(q):
        """log2 growth per day and market, with costs at changes; only days with prices"""
        g = np.where(q, np.nan_to_num(RM[T]), RB[T][:, None]); c = np.r_[np.zeros((1, M)), (q[1:] != q[:-1]) * 1.]; return np.where(live_, np.log2(1 + g) + c * 2 * np.log2(1 - COST), 0.)
    base = logs(np.ones((m, M), bool)); years = live_.sum(0) / 252; use = years >= 3; out = {}; print("markets", M, "used", int(use.sum()), "days", m, CAL[g0].date(), CAL[g1].date()); offs = np.arange(21, m - 20)
    def fall(x): c = np.cumsum(x, 0); return 2 ** (c - np.maximum.accumulate(np.r_[np.zeros((1, M)), c])[1:]).min(0) - 1
    kind = {k: ("raw materials" if k.endswith("3DF") else "currencies" if k.endswith("3DX") or k.startswith("DX-Y") else "share indices" if k.startswith("5E") or k.startswith("0000") or k.startswith("3990") else "funds") for k in names}
    for k, q in H.items():
        a = logs(q); d = (a - base).sum(0)[use]; own = a.sum(0)[use].mean(); sh = np.array([logs(np.roll(q, o, 0)).sum(0)[use].mean() for o in offs]); f0, f1 = fall(base)[use], fall(a)[use]; grp = {g: float(np.median([(a - base).sum(0)[j] for j in range(M) if use[j] and kind[names[j]] == g])) for g in sorted(set(kind.values()))}; out[k] = dict(median_doublings=float(np.median(d)), mean_doublings=float(d.mean()), better=int((d > 0).sum()), of=int(use.sum()), out_share=float(1 - q[live_].mean()), fall_held=float(np.median(f0)), fall=float(np.median(f1)), smaller_fall=int((f1 > f0 + 1e-9).sum()), mean_against_itself=float(own - sh.mean()), p=pval(sh, own), groups=grp); print(k, {x: (round(y, 3) if isinstance(y, float) else y) for x, y in out[k].items() if x != "groups"}, {x: round(y, 2) for x, y in grp.items()}, flush=True)
    json.dump(dict(markets=int(use.sum()), first=str(CAL[g0].date()), last=str(CAL[g1].date()), versions=out), open(HERE / "general10.json", "w"), indent=1); pd.to_pickle(dict(H=H, names=names, use=use, live=live_), HERE / "general10.pkl")
