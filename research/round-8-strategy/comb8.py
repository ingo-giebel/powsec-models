"""Part C, evaluation: is network + statistics better than the statistics alone?"""
from lib8 import *
import nets8
O = pd.read_pickle(HERE / "nets8.pkl"); C = pd.read_pickle(HERE / "nets8cut.pkl"); L = {"RESIDUAL": "Rhythm + network for the rest", "GATE": "Network that weights seven models", "THREE COINS": "Network with the rhythm, three coins", "CLASSIFIER": "Network that names the asset", "FEATURES": "Network features + monthly regression"}; PRIM = ["RESIDUAL", "GATE", "THREE COINS"]
rh = Z7["RHYTHM"]; fro = [N7["btc", "NET frozen"][:, 0]] + [v[:, 0] for (_, kind, x), v in WB if kind == "net" and x[0] == "btc" and x[1] == "NET frozen"]; kee = [N7["btc", "NET keeps learning"][:, 0]] + [v[:, 0] for (_, kind, x), v in WB if kind == "net" and x[0] == "btc" and x[1] == "NET keeps learning"]
def forecasts(k, s=None):
    if k == "RHYTHM": return frc(rh)
    if k == "NET": return frc(np.mean(fro, 0) if s is None else fro[s])
    if k == "NET further": return frc(np.mean(kee, 0) if s is None else kee[s])
    if k == "AVERAGE": return frc((rh + (np.mean(fro, 0) if s is None else fro[s])) / 2)
    if k == "RESIDUAL": return frc(rh + (np.mean([O[k, i] for i in range(9)], 0) if s is None else O[k, s]))
    return frc(np.mean([O[k, i] for i in range(9)], 0) if s is None else O[k, s])
def path(k, s=None, lag=1):
    if k == "CLASSIFIER": q = np.mean([O[k, i] for i in range(9)], 0) if s is None else O[k, s]; return q[i0 - lag if lag == 1 else i0 - lag:i1 - lag].argmax(1) if np.isfinite(q[i0 - lag]).all() else np.r_[np.full(lag - 1, q[i0 - 1].argmax()), q[i0 - 1:i1 - lag].argmax(1)]
    return pos(forecasts(k, s), lag=lag)
if __name__ == "__main__":
    bad = {k: float(np.nanmax(np.abs(O[k][:len(C[k])][np.isfinite(C[k])] - C[k][np.isfinite(C[k])]))) for k in C}; print("files that end on 2022-12-30: largest difference of any forecast", max(bad.values()), "over", len(bad), "fits")
    ALL = ["RHYTHM", "NET", "NET further", "AVERAGE", *L]; name = {"RHYTHM": "Learned four-year rhythm alone", "NET": "Network trained once, nine runs", "NET further": "Network trained further, nine runs", "AVERAGE": "Average of rhythm and network"} | L; out = {}
    base = None
    for k in ALL:
        fin = lambda s=None: [float(money(path(k, s, 1 + x))) for x in range(6)]
        q = path(k); w = e.wealth(q, R); l = fin(); t, c, cls, A, y = daily(q); s = shift_test(c, cls, A); runs = [fin(i) for i in range(9)] if k != "RHYTHM" else [l]; gm = lambda v: float(np.exp(np.mean(np.log(v))))
        o = out[k] = dict(name=name[k], final=float(w[-1]), later=l, mean_later=float(np.mean(l)), runs=[x[0] for x in runs], runs_mean_later=[float(np.mean(x)) for x in runs], changes=int((np.diff(q) != 0).sum()), fall=float((w / np.maximum.accumulate(w) - 1).min()), share=[float((q == a).mean()) for a in range(3)], **s, now="BMT"[q[-1]]); base = base or o
        f = None if k == "CLASSIFIER" else forecasts(k)
        if f is not None: V = q7.target(p, drift)[0]; z = (np.log1p(f[:, 0]) - drift) / sg[:, 0]; g = np.arange(i0 - 1, n); g = g[np.isfinite(V[g])]; o["correlation"] = float(np.corrcoef(z[g], V[g])[0, 1]); o["error_against_drift"] = float(1 - ((V[g] - z[g]) ** 2).mean() / (V[g] ** 2).mean())
        o["runs_better_than_rhythm"] = sum(x > base["mean_later"] for x in o["runs_mean_later"]) if k != "RHYTHM" else None
        yr = p.index[i0 + 1:i1 + 1].year; lw = np.diff(np.log(w)); lb = np.log1p(R[:, 0]); o["years"] = {int(a): float(np.exp((lw - lb)[yr == a].sum())) for a in range(2020, 2027)}
        print(f"{o['name']:40s}{o['final']:9.0f} later {[round(x / 1e6, 2) for x in l]} mean {o['mean_later'] / 1e6:.2f} runs {min(o['runs']) / 1e6:.2f}-{max(o['runs']) / 1e6:.2f} better than rhythm {o['runs_better_than_rhythm']} changes {o['changes']} fall {o['fall']:.0%} hit {o['hit']:.3f} ({o['chance_hit']:.3f}) p {o['p_hit']:.3f} adv {o['advantage']:.2f} p {o['p_advantage']:.3f} corr {o.get('correlation', 0):.2f} err {o.get('error_against_drift', 0):+.1%} now {o['now']}")
    json.dump(dict(models=out, sizes={k: dict(shape=v, parameters=nets8.size(*v)) for k, v in nets8.SIZES.items()}, largest_difference_cut_files=max(bad.values())), open(HERE / "comb8.json", "w"), indent=1); pd.to_pickle(dict(P={k: path(k) for k in ALL}, P_primary={L[k]: path(k) for k in PRIM}), HERE / "comb8.pkl")
