"""EXPLORATORY, after the results, no test for a verdict: does the published formula, fitted to the absolute error (median
regression) instead of least squares, already give the 'typical day' gain of the networks? Same inputs, same start 2015-07-20."""
import warnings; warnings.filterwarnings("ignore")
import io, contextlib
src = open("check_neural.py").read().split("# controls: linear and shuffled versions")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
import statsmodels.api as sm
for t, k in (("M1", 1), ("M7", 7)):
    Xk = np.column_stack([np.ones(n), *(np.log(roll(j)) for j in (1, 7, 30)), *([(tom == j).astype(float) for j in (5, 6, 0)] if k == 1 else []), neg, pd.Series(neg).rolling(7).sum()]); Y = np.log(fwd(gk, k)) / 2
    for every, tag in ((None, "refit on January 1"), (7, "refit every week")):
        for fit in ("least squares", "median regression"):
            f = np.full(n, np.nan); w_ = None
            for i in T:
                if w_ is None or (days[i][5:] == "01-01" if every is None else (i - T[0]) % every == 0):
                    a = slice(s0 + 29, i - k + 1); w_ = np.linalg.lstsq(Xk[a], Y[a], rcond=None)[0] if fit == "least squares" else sm.QuantReg(Y[a], Xk[a]).fit(q=.5, max_iter=5000).params
                f[i] = np.exp(Xk[i] @ w_)
            x = loss(t, f); s = span[k]; ab = s["A+B"]; nn = {m: round(100 * (1 - loss(t, fc(w[m])[t])[ab].mean() / x[ab].mean()), 2) for m in w}; pn = {m: round(float(p_of((x - loss(t, fc(w[m])[t]))[ab], k)), 4) for m in w}
            print(t, tag, fit, "| gain against the published median version", {q: round(100 * (1 - x[i].mean() / LP[t][i].mean()), 2) for q, i in s.items()}, f"p {p_of((LP[t] - x)[ab], k):.4f} | networks against it", nn, "p", pn)
