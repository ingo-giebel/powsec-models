"""For the outlook: how good must a forecast be, how long does a proof take, and what would better warnings be worth? No model is changed here."""
import sys; from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent)]
from joint10 import *
B = e9.build(str(R9 / "models9.pkl")); V, known = B["V"], B["known"]; last = int(np.flatnonzero(known < n)[-1]) if (known < n).any() else n - 22; d0 = i0 - 1; days = np.arange(d0, last + 1); N = len(days); RW = R[:N]; U = V[days]; assert np.isfinite(U).all(); mu, sdv = U.mean(), U.std(); u = (U - mu) / sdv; hold = e.wealth(np.zeros(N, int), RW)[-1]
def draw(a):
    """one made-up forecaster: correlation rho with the 30-day surprise, errors as smooth as overlapping returns"""
    rho, seed = a; g = np.random.default_rng(seed); x = np.convolve(g.standard_normal(N + 20), np.ones(21), "valid") / 21 ** .5; x = (x - x.mean()) / x.std(); x -= (x @ u) / N * u; x /= x.std(); s = rho * u + (1 - rho ** 2) ** .5 * x; f = np.full((n, 2), np.nan); f[days, 0] = np.expm1(drift[days] + sg[days, 0] * rho * sdv * s); f[:, 1] = ms; q = e.positions(f, i0, i0 + N, .5, "relative", 1); W = e.wealth(q, RW); return np.log2(W[-1] / hold), int((np.diff(q) != 0).sum()), pval(np.log2(r.shifts(q, RW)), np.log2(W[-1])), float((W / np.maximum.accumulate(W) - 1).min())
if __name__ == "__main__":
    RH = (0., .05, .1, .15, .2, .3, .4, .5, .7, 1.); out = {}
    with ProcessPoolExecutor(12) as ex: Q = list(ex.map(draw, [(x, 1000 * i + j) for i, x in enumerate(RH) for j in range(400)], chunksize=20))
    for i, x in enumerate(RH): z = np.array(Q[400 * i:400 * i + 400]); out[str(x)] = dict(median=float(np.median(z[:, 0])), low=float(np.quantile(z[:, 0], .05)), high=float(np.quantile(z[:, 0], .95)), beats_holding=float((z[:, 0] > 0).mean()), changes=float(np.median(z[:, 1])), proven=float((z[:, 2] < .05).mean()), fall=float(np.median(z[:, 3])), months=None if x == 0 else float(((1.645 + .8416) / np.arctanh(min(x, .9999))) ** 2 + 3)); print(x, {k: v if v is None else round(v, 2) for k, v in out[str(x)].items()})
    # where the real models stand: correlation of the expected surprise with the outcome
    zz = lambda f: ((np.log1p(f[:, 0]) - drift) / sg[:, 0])[days]; M = models(); real = {L: e9.fore(B, B["P"]["all"][L]), "Bubble network alone": e9.fore(B, B["P"]["all"]["Bubble network alone"]), **{k: M[k] for k in ("Learned four-year rhythm", S, "Boosted trees, all data and halving", "Average of nine models")}}; pl = {}
    for k, f in real.items():
        a = zz(f); c = float(np.corrcoef(a, U)[0, 1]); w = e.wealth(e.positions(f, i0, i0 + N, .5, "relative", 1), RW)[-1]; sh = np.array([np.corrcoef(np.roll(a, o), U)[0, 1] for o in range(21, N - 20)]); pl[k] = dict(correlation=c, p=pval(sh, c), doublings=float(np.log2(w / hold))); print(k, {x: round(y, 3) for x, y in pl[k].items()})
    j = joint(real[L]); jw = e.wealth(j[:N], RW)[-1]; pl[J] = dict(correlation=None, doublings=float(np.log2(jw / hold)))
    # perfect alarms added to the leading model: out of Bitcoin (bills) on the days before a fall; nothing else is known
    P = p.BTC.values; cal = p.index; lead = pos(real[L]); al = {}
    for h, x in ((7, .2), (7, .3), (30, .2), (30, .3)):
        k = np.searchsorted(cal.values, (cal + pd.Timedelta(days=h)).values, side="right") - 1; low = np.array([P[t + 1:k[t] + 1].min() / P[t] - 1 if k[t] > t else 0. for t in range(n)]); bad = low <= -x; q = lead.copy(); t = np.arange(i0, i1); q[bad[t] & (q == 0)] = 2; W = e.wealth(q, R); al[f"{x:.0%} within {h} days"] = dict(final=float(W[-1]), days=int((bad[t] & (lead == 0)).sum()), fall=float((W / np.maximum.accumulate(W) - 1).min())); print("perfect alarm", x, h, {a: round(b, 2) for a, b in al[f"{x:.0%} within {h} days"].items()})
        # the same alarm, but it also rings on as many false days per true day as given
    # how many separate great falls does each kind of data contain? (20% within 30 days; separate if 30 days apart)
    k = np.searchsorted(cal.values, (cal + pd.Timedelta(days=30)).values, side="right") - 1; low = np.array([P[t + 1:k[t] + 1].min() / P[t] - 1 if k[t] > t else 0. for t in range(n)]); D = cal[low <= -.2]; ep = [D[0]] + [b for a, b in zip(D[:-1], D[1:]) if (b - a).days > 30]; st = {"price": "2011-08-18", "Bitcoin futures at the CME": "2017-12-18", "perpetual futures at Binance": "2019-09-10", "expected volatility from options (DVOL)": "2021-03-24", "US spot funds": "2024-01-11"}; fl = {a: dict(first=b, falls=int(sum(x >= pd.Timestamp(b) for x in ep)), months=int((cal[-1] - pd.Timestamp(b)).days / 30.44)) for a, b in st.items()}; print(fl, str(cal[0].date()))
    json.dump(dict(window=[str(cal[days[0]].date()), str(cal[days[-1]].date())], skill=out, real=pl, perfect_alarms=al, leading=float(money(lead)), falls_in_data=fl), open(HERE / "skill10.json", "w"), indent=1)
