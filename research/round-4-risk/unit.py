"""Do the estimators recover known parameters? Is the test level right?"""
import numpy as np, warnings; warnings.filterwarnings("ignore")
from scipy import stats
import models as m, evaluate as ev
rng = np.random.default_rng(5); days = np.arange(np.datetime64("2012-01-01"), np.datetime64("2026-12-23")).astype(str); n = len(days)
def candles(r, spread=.5):
    c = 4 + np.cumsum(r); o = np.r_[4, c[:-1]]; w = np.abs(r) * spread + 1e-4; return np.exp(np.column_stack([o, np.maximum(o, c) + w, np.minimum(o, c) - w, c]))
# GJR with t5
w, a, g, b, nu = .3, .06, .08, .86, 5.; h, r = np.empty(n), np.empty(n); h[0] = 10
for i in range(n):
    r[i] = np.sqrt(h[i]) * rng.standard_t(nu) * np.sqrt((nu - 2) / nu)
    if i + 1 < n: h[i + 1] = w + (a + g * (r[i] < 0)) * r[i]**2 + b * h[i]
P = m.Prices(days, candles(r / 100)); o, V, risk, info = m.garch(P, True, 731, True, True); print("GJR true", (w, a, g, b, nu), "last fit", {k: round(float(v), 3) for k, v in info[-1].items() if k != "day"})
t = np.arange(1000, n - 1); print("GJR variance vs truth: log corr", np.corrcoef(np.log(o[1][t]), np.log(h[t + 1]))[0, 1].round(4), "ratio", np.mean(o[1][t] * 1e4 / h[t + 1]).round(3))
y = np.r_[P.ret[1:], np.nan]
for k, v in V.items(): print(k, "hit", np.mean(y[t] <= v[t, 0]).round(4), "ES/actual", (v[t, 1][y[t] <= v[t, 0]].mean() / y[t][y[t] <= v[t, 0]].mean()).round(3))
low = m.lowest_low(P); t7 = np.arange(1000, n - 8); print("GJR paths: stated", risk[t7].mean().round(4), "observed", np.mean(low[t7] <= np.log(.9)).round(4))
for k in ("V5", "V1"): v, inf = m.caviar(P, m.ALPHAS[k], 731); print("CAViaR", k, "hit", np.mean(y[t] <= v[t, 0]).round(4), "corr with true sd", np.corrcoef(-v[t, 0], np.sqrt(h[t + 1]))[0, 1].round(3), inf[-1]["p"])
z = stats.genpareto.rvs(.25, scale=1, size=5000, random_state=1); base = -np.r_[z + 1, rng.uniform(-3, 1, 45000)]; q, xi = m.gpd_tail(base); print("GPD shape .25 ->", round(xi, 3), "1% quantile", q["V1"][0].round(3), "sample", np.quantile(base, .01).round(3), "ES", q["V1"][1].round(3), "sample", base[base <= np.quantile(base, .01)].mean().round(3))
# Realized GARCH
w, b, g, xi, phi = .06, .55, .42, -.1, 1.; lh, lx = np.empty(n), np.empty(n); lh[0] = 2
for i in range(n):
    z = rng.standard_t(6) * np.sqrt(4 / 6); r[i] = np.exp(lh[i] / 2) * z; lx[i] = xi + phi * lh[i] - .05 * z + .05 * (z * z - 1) + .4 * rng.standard_normal()
    if i + 1 < n: lh[i + 1] = w + b * lh[i] + g * lx[i]
P = m.Prices(days, candles(r / 100)); P.rv = np.exp(lx) / 1e4; o, info = m.realized_garch(P, 731); print("Realized GARCH true", (w, b, g, 6, phi), "fit", {k: round(float(v), 3) for k, v in info[-1].items() if k != "day"}, "h1 log corr", np.corrcoef(np.log(o[1][t]), lh[t + 1])[0, 1].round(4))
F7 = m.fc.later_mean(np.exp(lh) / 1e4, 7); print("  7-day mean of h: ratio truth/forecast", np.nanmean(F7[t7] / o[7][t7]).round(3))
# two regimes
s = np.empty(n, int); s[0] = 0
for i in range(1, n): s[i] = s[i - 1] if rng.random() < .97 else 1 - s[i - 1]
Xs = np.column_stack([np.ones(n), rng.standard_normal(n)]); Xc = rng.standard_normal((n, 1)); yy = np.where(s, 1.5 + .2 * Xs[:, 1], .6 * Xs[:, 1]) + .3 * Xc[:, 0] + np.where(s, 1., .5) * rng.standard_normal(n)
g0 = np.where(yy > np.median(yy), .9, .1); f = m.switching_fit(yy, Xs, Xc, np.column_stack([1 - g0, g0]), 300); print("Regimes true b (0,.6,1.5,.2,.3) s2 (.25,1) stay .97; fit", f["b"].round(2), f["s2"].round(2), f["P"].round(3).tolist(), "states right", max(np.mean((f["g"][:, 1] > .5) == s), np.mean((f["g"][:, 0] > .5) == s)).round(3))
# size of the test: no true gain, autocorrelated differences
hit = {1: 0, 7: 0}
for h_ in hit:
    for _ in range(400):
        e = rng.standard_normal(2540 + h_) * np.exp(.5 * rng.standard_normal(2540 + h_)); d = np.convolve(e, np.ones(h_) / h_, "valid")[:2540]; hit[h_] += ev.test(d, h_)["p"] < .05
print("false positives at 5%:", {k: v / 400 for k, v in hit.items()})
print("chance", m.chance_only())
