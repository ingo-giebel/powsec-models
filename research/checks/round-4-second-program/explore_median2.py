"""EXPLORATORY, after the results: linear corrections of the published median version by median regression, refit on January 1,
training days from 2016-03-26 like the networks. Which inputs carry the 'typical day' gain?"""
import warnings; warnings.filterwarnings("ignore")
import io, contextlib
src = open("check_neural.py").read().split("# controls: linear and shuffled versions")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
import statsmodels.api as sm
st, sq = prep["static"], prep["seq"]; t0 = ix["2016-03-26"]
hourly = np.column_stack([sq[:, 2], sq[:, 3], sq[:, 4], sq[:, 5:29].mean(1), sq[:, 23:29].mean(1)]) # hourly variance, span, volume, mean |hour|, last 6 hours
sets = {"published inputs only": st[:, [0, 1, 2, 4, 5, 6, 7, 8]], "plus 90-day mean": st[:, [0, 1, 2, 3, 4, 5, 6, 7, 8]], "all 12 inputs of N1": st, "12 inputs plus hourly detail": np.column_stack([st, hourly])}
for t, k in (("M1", 1), ("M7", 7)):
    Y = np.log(fwd(gk, k)) / 2 - np.log(own[t]); ab = span[k]["A+B"]
    for tag, Z in sets.items():
        f = np.full(n, np.nan)
        for y in range(2020, 2027):
            a = np.arange(t0, ix[f"{y}-01-01"] - k); a = a[np.isfinite(Z[a]).all(1) & np.isfinite(Y[a])]; m, s = Z[a].mean(0), Z[a].std(0); i = np.array([j for j in T if days[j][:4] == str(y)])
            keep = s > 1e-9; b = sm.QuantReg(Y[a], np.c_[np.ones(len(a)), ((Z[a] - m) / np.where(keep, s, 1))[:, keep]]).fit(q=.5, max_iter=5000).params; f[i] = own[t][i] * np.exp(np.c_[np.ones(len(i)), ((Z[i] - m) / np.where(keep, s, 1))[:, keep]] @ b)
        x = loss(t, f); print(t, f"{tag:30s}", {q: round(float(100 * (1 - x[i].mean() / LP[t][i].mean())), 2) for q, i in span[k].items()}, f"p {p_of((LP[t] - x)[ab], k):.4f}", "| N2 against it", round(float(100 * (1 - loss(t, fc(w['N2'])[t])[ab].mean() / x[ab].mean())), 2), f"p {p_of((x - loss(t, fc(w['N2'])[t]))[ab], k):.3f}", "| N3", round(float(100 * (1 - loss(t, fc(w['N3'])[t])[ab].mean() / x[ab].mean())), 2), f"p {p_of((x - loss(t, fc(w['N3'])[t]))[ab], k):.3f}")
