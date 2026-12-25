"""Data for the figures of the textbook appendix: real prices and calls where possible, otherwise small made-up examples."""
import sys; from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent)]
from storm11 import *
D10 = pd.read_pickle(H11.parent / "round10/joint10.pkl")["P"]; J = "Either alarm"; LR = np.log1p(R); T = len(R); out = {}; P_ = p.BTC.values; day = CAL[i0:i1 + 1]
C2 = np.log1p(-e.COST)
def mdd(q): ch = np.r_[True, q[1:] != q[:-1]]; c = np.where(ch, C2[q], 0); c[1:] += np.where(ch[1:], C2[q[:-1]], 0); w = np.r_[0, np.cumsum(LR[np.arange(T), q] + c)]; return float(np.expm1((w - np.maximum.accumulate(w)).min()))
sh = [mdd(np.roll(D10[J], o)) for o in range(21, T - 20)]; h, e_ = np.histogram(100 * np.array(sh), bins=np.arange(-90, -19, 2.5)); out["shifts"] = dict(edges=e_.tolist(), count=h.tolist(), own=round(100 * mdd(D10[J]), 1))
rr = 100 * np.expm1(np.log(P_[21:]) - np.log(P_[:-21]))[r.ix(p, "2012-01-03") - 21:]; h, e_ = np.histogram(rr, bins=np.arange(-60, 125, 5)); w5 = np.sort(rr)[:int(.05 * len(rr))]; out["months"] = dict(edges=e_.tolist(), count=h.tolist(), worst5_limit=float(w5[-1]), worst5_mean=float(w5.mean()))
k = np.arange(i0, i1 + 1, 5); hi = np.maximum.accumulate(P_[i0:i1 + 1]); out["price"] = dict(day=[str(CAL[x].date()) for x in k], price=[round(float(P_[x])) for x in k], high=[round(float(hi[x - i0])) for x in k])
# rules on Bitcoin since 2020, with the costs of bitcoin11.py: share held, decided the day before; the rest in bills. The picture shows a livelier volatility rule (usual swing of the last two years, times 3/4, band 0.1), because the tested one never moves on Bitcoin
c = pd.Series(np.log(P_), CAL); sg_ = m6.swing(p)[:, 0]; us = pd.Series(sg_).expanding(60).median().values; bill = np.diff(np.log(p.TBILL.values)); rules = {"200-day average": trend(np.log(P_)), "Stop-loss": stop(np.log(P_), sg_), "Volatility targeting": share(pd.Series(sg_).rolling(504, min_periods=120).median().values / sg_ * .75, .1), "Volatility targeting, as tested": share(us / sg_)}; out["rules"] = {"average": [round(float(x)) for x in pd.Series(P_).rolling(200).mean().values[k]]}; rb = np.diff(np.log(P_))
for n_, q in {"Buy and hold": np.ones(n), **rules}.items(): W = q[i0 - 1:i1 - 1]; g = np.log1p(W * np.expm1(rb[i0:i1]) + (1 - W) * np.expm1(bill[i0:i1])) - np.r_[W[0] * e.COST[0] + (1 - W[0]) * e.COST[2], np.abs(np.diff(W)) * (e.COST[0] + e.COST[2])]; w = np.r_[0, np.cumsum(g)]; out["rules"][n_] = dict(share=[round(float(q[x - 1]), 2) for x in k], money=float(1e5 * np.exp(w[-1])), fall=float(np.expm1((w - np.maximum.accumulate(w)).min())), changes=int((np.diff(W) != 0).sum()), mean_share=float(W.mean()), first_share=float(W[0])); print(n_, {a: b for a, b in out["rules"][n_].items() if a != "share"})
# best of N useless strategies: doublings against holding
rng = np.random.default_rng(5); from_ = value9 = None
import value9 as v9; ch = np.log2(v9.chimps(7, np.random.default_rng(6)) / HOLD); out["luck"] = {str(N): [float(x) for x in np.quantile(ch[rng.integers(0, len(ch), (4000, N))].max(1), (.05, .5, .95))] for N in (1, 3, 10, 30, 100, 300)}
# overfitting: 95 made-up months, regression with ever more useless inputs next to two useful ones
tr, te = np.zeros(13), np.zeros(13); sizes = [1, 2, 3, 5, 8, 12, 18, 25, 35, 45, 55, 65, 75]
for _ in range(300):
    X = rng.standard_normal((190, 75)); y = .35 * X[:, 0] + .25 * X[:, 1] + rng.standard_normal(190)
    for i, m in enumerate(sizes): b = np.linalg.lstsq(X[:95, :m], y[:95], rcond=None)[0]; tr[i] += ((y[:95] - X[:95, :m] @ b) ** 2).mean() / 300; te[i] += ((y[95:] - X[95:, :m] @ b) ** 2).mean() / 300
out["overfitting"] = dict(size=sizes, train=tr.tolist(), test=te.tolist()); 
# ROC curves on the coins: today's swing for falls of 20%, storm network for falls of 1.5 own swings
G = pd.read_pickle(H11 / "eval11.pkl"); C_ = G["cases"]; ends = np.searchsorted(CAL.values, (CAL + pd.Timedelta(days=30)).values, side="right") - 1; LPk = G["LP"]; SR, *_ = coins(); sgk = np.full(LPk.shape, np.nan); mn = np.full(LPk.shape, np.nan)
for j, k_ in enumerate(G["keep"]): z = coin_table(SR[k_]); sgk[z["ix"], j] = z["sg"]
for x in range(n): mn[x] = np.nanmin(np.vstack([np.full(LPk.shape[1], np.inf), LPk[x + 1:ends[x] + 1]]), 0) - LPk[x]
ti, ji = C_[:, 0].astype(int), C_[:, 1].astype(int); yp = mn[ti, ji] <= np.log(.8)
def roc(s, y): o = np.argsort(-s); tp = np.cumsum(y[o]) / y.sum(); fp = np.cumsum(~y[o].astype(bool)) / (~y.astype(bool)).sum(); g = np.linspace(0, 1, 41); return [round(float(v), 4) for v in np.interp(g, fp, tp)]
out["roc"] = dict(false_alarms=np.linspace(0, 1, 41).round(3).tolist(), swing_20=roc(sgk[ti, ji], yp.astype(float)), storm_own=roc(C_[:, 3], C_[:, 6])); F_ = pd.read_csv(H11 / "coins11.csv"); h, e_ = np.histogram(np.log10(F_.times.clip(1e-4, 200)), bins=np.arange(-4, 2.51, .25)); out["coins"] = dict(edges=e_.round(2).tolist(), count=h.tolist(), delisted=np.histogram(np.log10(F_.times[F_.delisted].clip(1e-4, 200)), bins=e_)[0].tolist())
json.dump(out, open(H11 / "textbook11.json", "w")); print("luck", out["luck"], "| worst 5%", out["months"]["worst5_limit"], out["months"]["worst5_mean"]); print(np.round(tr, 2), np.round(te, 2))
