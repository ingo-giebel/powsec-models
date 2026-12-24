"""The same networks and Bitcoin's rhythm, unchanged, on five other coins; and the weights of the first run for the program of the paper."""
from eval9 import *
CO = ("eth", "ltc", "xrp", "bch", "xlm")
def price(c):
    q = np.load(PSM / f"round4/shared-data/{c}-1h.npz"); s = pd.Series(q["close"], q["ts"]); s = s[~s.index.duplicated()].sort_index(); s = s[s > 0]; need = np.array([int(t.timestamp()) - 3600 for t in (p.index + pd.Timedelta(hours=16)).tz_localize("America/New_York").tz_convert("UTC")]); i = np.searchsorted(s.index.values, need, side="right") - 1; v = pd.Series(np.where(i >= 0, s.values[np.maximum(i, 0)], np.nan), p.index); return v
def run1(s):
    X = {c: m9.features(np.log(price(c))) for c in CO}; keep = {} if s == 0 else None; V, known, _ = q7.target(p, drift); return s, m9.bubble(s, True, m9.features(np.log(p.BTC)), V, known, p.index, X, keep), keep
if __name__ == "__main__":
    B = build(); M = pd.read_pickle(HERE / "models9.pkl")["nets"]
    with ProcessPoolExecutor(9) as ex: O = list(ex.map(run1, range(9)))
    print("same forecasts on Bitcoin as before:", all(np.array_equal(o[1][0], M[o[0], True][0], equal_nan=True) for o in O)); out = {}
    for c in CO:
        v = price(c); pr = p.copy(); pr["BTC"] = v; f0 = int(np.flatnonzero(np.isfinite(v.values))[0]); net = np.nanmean([o[1][2][c] for o in O], 0); first = int(np.flatnonzero(np.isfinite(net).all(1))[0]); j = max(i0, f0 + 60, first + 1); s_ = m6.swing(pr); RR = e.returns(pr, j, i1); h = e.hold(pr, j, i1, "BTC", e.COST[0])[-1]; row = dict(start=str(p.index[j].date()), held=float(h))
        for k, P_ in (("Learned rhythm of Bitcoin", B["base"]["Learned rhythm (as probabilities)"]), ("Rhythm of Bitcoin + bubble network", (B["base"]["Learned rhythm (as probabilities)"] + np.where(np.isfinite(net), net, 1 / 7)) / 2), ("Bubble network alone", np.where(np.isfinite(net), net, 1 / 7))):
            F_ = np.c_[np.expm1(drift + s_[:, 0] * (P_ * B["values"]).sum(1)), ms]; l = [float(e.wealth(e.positions(F_, j, i1, .5, "relative", 1, lag=1 + x), RR)[-1]) for x in range(6)]; q = e.positions(F_, j, i1, .5, "relative", 1); sh = np.log2(r.shifts(q, RR)); row[k] = dict(final=l[0], factor=l[0] / h, mean_factor=float(np.mean(l)) / h, changes=int((np.diff(q) != 0).sum()), p_itself=pval(sh, np.log2(l[0])))
        out[c] = row; print(c, row["start"], f"held {h:.0f}", {k: (round(x["factor"], 2), round(x["mean_factor"], 2), x["changes"], round(x["p_itself"], 3)) for k, x in row.items() if isinstance(x, dict)})
    json.dump(out, open(HERE / "coins9.json", "w"), indent=1); keep = O[0][2]; pd.to_pickle(keep, HERE / "weights9.pkl")
    # trades of the leading model, and the calm of its nine runs
    q = pos(fore(B, B["P"]["all"]["Rhythm + bubble network"])); ix = p.index[i0:i1]; ch = np.flatnonzero(np.r_[True, np.diff(q) != 0]); print("changes", [(str(ix[a].date()), "BMT"[q[a]], round(float(p.BTC.values[i0 + a]))) for a in ch]); q2 = pos(frc(Z7["RHYTHM"])); ch = np.flatnonzero(np.r_[True, np.diff(q2) != 0]); print("rhythm ", [(str(ix[a].date()), "BMT"[q2[a]], round(float(p.BTC.values[i0 + a]))) for a in ch])
    print("runs", [(round(money(pos(fore(B, B["P"][s]["Rhythm + bubble network"]))) / 1e6, 2), [str(ix[a].date()) for a in np.flatnonzero(np.diff(pos(fore(B, B["P"][s]["Rhythm + bubble network"]))) != 0) + 1]) for s in range(9)])
    f = fore(B, B["P"]["all"]["Rhythm + bubble network"]); print("forecast now", f[-1])
