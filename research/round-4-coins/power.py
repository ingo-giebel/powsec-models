"""How many new days would a live test of the linear correction need? Bitcoin, Bitstamp, 2020 to 2026-12-22."""
import warnings; warnings.filterwarnings("ignore")
import io, contextlib
src = open("check_neural.py").read().split("# controls: linear and shuffled versions")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
import statsmodels.api as sm
st = prep["static"]; t0 = ix["2016-03-26"]
for t, k in (("M1", 1), ("M7", 7)):
    Y = np.log(fwd(gk, k)) / 2 - np.log(own[t]); ab = span[k]["A+B"]; f = np.full(n, np.nan)
    for y in range(2020, 2027):
        a = np.arange(t0, ix[f"{y}-01-01"] - k); a = a[np.isfinite(st[a]).all(1) & np.isfinite(Y[a])]; m, s = st[a].mean(0), st[a].std(0); i = np.array([j for j in T if days[j][:4] == str(y)]); keep = s > 1e-9
        b = sm.QuantReg(Y[a], np.c_[np.ones(len(a)), ((st[a] - m) / np.where(keep, s, 1))[:, keep]]).fit(q=.5, max_iter=5000).params; f[i] = own[t][i] * np.exp(np.c_[np.ones(len(i)), ((st[i] - m) / np.where(keep, s, 1))[:, keep]] @ b)
    for tag, i in (("A+B", ab), ("since 2023", span[k]["B"])):
        x = (LP[t] - loss(t, f))[i]; se = nw(x, k)[1]; z = x.mean() / se
        print(t, tag, f"gain {100 * x.mean() / LP[t][i].mean():.2f}%  z {z:.2f}  days {len(x)}  days for 80% power at one-sided 5%: {len(x) * (2.487 / z) ** 2:.0f}  chance to pass with 187 days {stats.norm.sf(1.645 - z * np.sqrt(187 / len(x))):.2f}")
