"""Risk models of lane R. Every forecast at index t uses data up to the close of day t."""
import ctypes, os
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
from scipy.optimize import minimize
from scipy.signal import lfilter
from sklearn.ensemble import HistGradientBoostingClassifier
import forecast as fc

SEED, REFIT, WEEK = 20261224, 28, 7
ALPHAS = {"V5": .05, "V1": .01}
HERE = Path(__file__).parent
lib = ctypes.CDLL(str(HERE / "libfast.dylib"))
D, I = ctypes.c_double, ctypes.c_int
A = np.ctypeslib.ndpointer(np.float64, flags="C_CONTIGUOUS")
for name, args, res in (("gjr", [I, A, D, D, D, D, D, D, A], D), ("rgarch", [I, A, A, D, D, D, D, D, A], D),
                        ("caviar", [I, A, D, D, D, D, D, D, A], D), ("filter2", [I, A, A, A, A, A], D),
                        ("smooth2", [I, A, A, A, A, A], None),
                        ("paths", [I, A, A, I, I, D, D, D, D, D, A, D, ctypes.c_uint64], D)):
    f = getattr(lib, name); f.argtypes, f.restype = args, res


# --- data --------------------------------------------------------------------
class Prices:
    """Daily arrays (logs). m5: 5-minute bars or None."""

    def __init__(self, days, ohlc, m5=None):
        self.days, self.n = list(days), len(days)
        self.candles = {d: tuple(map(float, v)) for d, v in zip(self.days, ohlc)}
        self.long = fc.Market(self.candles)
        L = self.long
        self.high, self.low, self.close, self.var, self.ret, self.wd = L.high, L.low, L.close, L.var, L.ret, L.weekday
        self.ix = {d: i for i, d in enumerate(self.days)}
        self.s = self.ix.get(fc.START, 0)                   # start of the published swing model
        self.i0 = self.ix.get("2012-01-01", 0)              # start of the return-based models
        self.kind = np.where(self.wd == 5, 1, np.where(self.wd == 6, 2, 0))
        self.nextkind = np.where((self.wd + 1) % 7 == 5, 1, np.where((self.wd + 1) % 7 == 6, 2, 0))
        if m5 is not None: self.realized(m5)

    def realized(self, m5):
        first = pd.Timestamp(int(m5["ts"][0]), unit="s").strftime("%Y-%m-%d")
        k = len(m5["ts"]) // 288
        assert (np.diff(m5["ts"]) == 300).all() and m5["ts"][0] % 86400 == 0 and self.days[self.ix[first] + k - 1] == self.days[-1]
        c = np.log(m5["close"]); r = np.diff(np.r_[np.log(m5["open"][0]), c]).reshape(k, 288)
        out = {"rv": (r**2).sum(1), "down": (np.minimum(r, 0)**2).sum(1), "up": (np.maximum(r, 0)**2).sum(1),
               "bv": np.pi / 2 * 288 / 287 * (np.abs(r[:, 1:]) * np.abs(r[:, :-1])).sum(1), "rq": 96 * (r**4).sum(1)}
        for name, v in out.items():
            setattr(self, name, np.r_[np.full(self.n - k, np.nan), v])
        self.rv = np.maximum(self.rv, 1e-7); self.down = np.maximum(self.down, 1e-8); self.up = np.maximum(self.up, 1e-8)
        self.cont = np.maximum(np.minimum(self.rv, self.bv), .01 * self.rv)


rmean = lambda x, k: pd.Series(x).rolling(k).mean().to_numpy()


def nm(fun, starts, maxiter=1500):
    best = None
    for x0 in starts:
        r = minimize(fun, x0, method="Nelder-Mead", options=dict(maxiter=maxiter, maxfev=maxiter, xatol=1e-5, fatol=1e-7))
        r = minimize(fun, r.x, method="Nelder-Mead", options=dict(maxiter=maxiter, maxfev=maxiter, xatol=1e-5, fatol=1e-7))
        if best is None or r.fun < best.fun: best = r
    return best.x


def weekday_factor(x, kind):
    """Mean of |x| by type of day relative to all days (0 weekday, 1 Saturday, 2 Sunday)."""
    m = np.abs(x).mean()
    return np.array([np.abs(x[kind == j]).mean() / m for j in range(3)])


def rescale(f, y, h, start, kinds=None, how="mean", least=30):
    """f times the mean (median) of all earlier known ratios y/f."""
    ratio = np.where(np.arange(len(f)) >= start, y / f, np.nan)
    get = lambda r: getattr(pd.Series(r).shift(h).expanding(least), how)().to_numpy()
    if kinds is None: return f * get(ratio)
    c = np.full(len(f), np.nan)
    for j in range(3):
        # shift(h) moves the outcome to the day on which it is known; the type belongs to the target day
        c = np.where(kinds == j, get(np.where(kinds == j, ratio, np.nan)), c)
    return f * c


# --- swings ------------------------------------------------------------------
def swing_rules(P, h):
    v, s = P.var[P.s:], pd.Series(P.var[P.s:])
    out = {"last day": v, **{f"{k}-day mean": s.rolling(k).mean().to_numpy() for k in (7, 30, 90, 365)}, "all days": s.expanding().mean().to_numpy()}
    if h == 1:
        kind, nk, m = P.kind[P.s:], P.nextkind[P.s:], out["all days"]
        fac = np.full(len(v), np.nan)
        for j in range(3):
            fac = np.where(nk == j, s.where(kind == j).expanding().mean().to_numpy() / m, fac)
        out |= {f"{k}, weekday": f * fac for k, f in list(out.items()) if k != "last day"}
    return {k: np.r_[np.full(P.s, np.nan), f] for k, f in out.items()}


def present_swing(P, h, days=None):
    """The published model with its own function; candles from 2015-07-20."""
    M = fc.Market({d: P.candles[d] for d in P.days[P.s:]})
    out = M.volatility(h, range(120, len(M.days)) if days is None else days)
    return np.r_[np.full(P.s, np.nan), out["model"]], out


def har_inputs(P):
    L = lambda x, *ks: [np.log(rmean(x, k)) for k in ks]
    q = np.sqrt(P.rq) / P.rv
    return {"HAR-RV": L(P.rv, 1, 7, 30), "HAR up/down": L(P.down, 1, 7) + L(P.up, 1, 7) + L(P.rv, 30),
            "HAR jumps": L(P.cont, 1, 7, 30) + [np.log(rmean(P.rv, k) / rmean(P.cont, k)) for k in (1, 7, 30)],
            "HARQ": L(P.rv, 1, 7, 30) + [q, q * np.log(P.rv)]}


def common_inputs(P, h):
    loss, tomorrow = np.minimum(P.ret, 0), (P.wd + 1) % 7
    week = [(tomorrow == d).astype(float) for d in (5, 6, 0)] if h == 1 else []
    return week + [loss, rmean(loss, 7) * 7]


def har(P, h, cols):
    X = np.column_stack([np.ones(P.n), *cols, *common_inputs(P, h)])
    y = np.log(fc.later_mean(P.var, h)); out = np.full(P.n, np.nan); a = P.s + fc.FIRST_WINDOW
    for t in range(P.s + 120, P.n):
        x, z = X[a:t - h + 1], y[a:t - h + 1]
        b = np.linalg.lstsq(x, z, rcond=None)[0]; e = z - x @ b
        out[t] = np.exp(X[t] @ b + e.var(ddof=len(b)) / 2)
    return out


def switching_fit(y, Xs, Xc, g, iters):
    """EM for y = Xs b_state + Xc c + noise_state. g: starting state probabilities (n x 2)."""
    n, ks, kc = len(y), Xs.shape[1], Xc.shape[1]
    P0, p0, s2, last = np.array([[.95, .05], [.05, .95]]), np.array([.5, .5]), np.full(2, y.var()), -np.inf
    pred, filt, sm, xi = np.empty((n, 2)), np.empty((n, 2)), np.empty((n, 2)), np.empty((2, 2))
    for _ in range(iters):
        b, s2 = switching_wls(y, Xs, Xc, g, s2)
        mu = np.column_stack([Xs @ b[:ks], Xs @ b[ks:2 * ks]]) + (Xc @ b[2 * ks:])[:, None]
        d = np.exp(-.5 * (y[:, None] - mu)**2 / s2) / np.sqrt(2 * np.pi * s2)
        ll = lib.filter2(n, np.ascontiguousarray(d), P0, p0, pred, filt); lib.smooth2(n, P0, pred, filt, sm, xi)
        g, p0 = sm.copy(), np.clip(sm[0], .01, .99); p0 = p0 / p0.sum()
        P0 = xi / np.maximum(xi.sum(1, keepdims=True), 1e-9); P0 = np.clip(P0, .001, .999); P0 = P0 / P0.sum(1, keepdims=True)
        if ll - last < 1e-5 * abs(ll) and _ > 5: break
        last = ll
    return dict(b=b, s2=s2, P=np.ascontiguousarray(P0), p0=np.ascontiguousarray(p0), g=g, ll=ll)


def switching_wls(y, Xs, Xc, g, s2):
    """Weighted regression: state-specific Xs, common Xc."""
    ks, kc = Xs.shape[1], Xc.shape[1]; M = np.zeros((2 * ks + kc,) * 2); v = np.zeros(2 * ks + kc)
    for j in range(2):
        w = g[:, j] / s2[j]; i = np.r_[ks * j:ks * j + ks, 2 * ks:2 * ks + kc]; X = np.column_stack([Xs, Xc]); XW = X * w[:, None]
        M[np.ix_(i, i)] += XW.T @ X; v[i] += XW.T @ y
    b = np.linalg.solve(M + 1e-6 * np.eye(len(M)), v)
    e = np.column_stack([y - Xs @ b[ks * j:ks * j + ks] - Xc @ b[2 * ks:] for j in range(2)])
    return b, np.maximum((g * e**2).sum(0) / np.maximum(g.sum(0), 1), .01)


def regimes(P):
    """HAR-RV with two hidden states: forecasts for one and seven days."""
    Xs = np.column_stack([np.ones(P.n), *har_inputs(P)["HAR-RV"]]); a, ks = P.s + fc.FIRST_WINDOW, 4
    Xc = {h: np.column_stack(common_inputs(P, h)) for h in (1, 7)}; y = {h: np.log(fc.later_mean(P.var, h)) for h in (1, 7)}
    out, g, info = {h: np.full(P.n, np.nan) for h in (1, 7)}, None, []
    for t0 in range(P.s + 120, P.n, REFIT):
        x, z, end = slice(a, t0), y[1][a:t0], min(t0 + REFIT, P.n)
        if g is None:
            level = (Xs[x, 3] > np.median(Xs[x, 3])).astype(float) * .8 + .1
            e = z - Xs[x] @ np.linalg.lstsq(Xs[x], z, rcond=None)[0]; noise = (np.abs(e) > np.median(np.abs(e))) * .8 + .1
            starts, iters = [np.column_stack([1 - w, w]) for w in (level, noise)], 300
        else:
            starts, iters = [np.r_[g, np.full((t0 - a - len(g), 2), .5)]], 60
        m = max((switching_fit(z, Xs[x], Xc[1][x], w, iters) for w in starts), key=lambda r: r["ll"]); g = m["g"]
        # filter on daily with fixed parameters; pred[i] uses outcomes up to day a+i
        N = end - a; mu = np.column_stack([Xs[a:end] @ m["b"][:ks], Xs[a:end] @ m["b"][ks:2 * ks]]) + (Xc[1][a:end] @ m["b"][2 * ks:])[:, None]
        yy = np.where(np.isfinite(y[1][a:end]), y[1][a:end], 0)
        d = np.exp(-.5 * (yy[:, None] - mu)**2 / m["s2"]) / np.sqrt(2 * np.pi * m["s2"]); pred, filt = np.empty((N, 2)), np.empty((N, 2))
        lib.filter2(N, np.ascontiguousarray(d), m["P"], m["p0"], pred, filt)
        i = np.arange(t0 - a, N); out[1][t0:end] = (pred[i] * np.exp(mu[i] + m["s2"] / 2)).sum(1)
        k = t0 - 7 + 1 - a; w, s2 = pred[:k], np.ones(2)
        for _ in range(3): b, s2 = switching_wls(y[7][a:a + k], Xs[a:a + k], Xc[7][a:a + k], w, s2)
        mu7 = np.column_stack([Xs[t0:end] @ b[:ks], Xs[t0:end] @ b[ks:2 * ks]]) + (Xc[7][t0:end] @ b[2 * ks:])[:, None]
        out[7][t0:end] = (pred[i] * np.exp(mu7 + s2 / 2)).sum(1)
        info.append(dict(day=P.days[t0], P=m["P"].tolist(), s2=m["s2"].tolist(), b=m["b"].tolist()))
    return out, info


# --- GARCH family ------------------------------------------------------------
def gpd_tail(z, share=.10):
    """Generalized Pareto fit to the worst `share` of surprises: quantile and tail mean per level."""
    loss = -z; u = np.quantile(loss, 1 - share); e = loss[loss > u] - u; zeta = len(e) / len(z)
    def nll(p):
        beta, xi = np.exp(p[0]), p[1]
        if not -.5 < xi < .9: return 1e10
        if abs(xi) < 1e-6: return len(e) * p[0] + e.sum() / beta
        a = 1 + xi * e / beta
        return 1e10 if a.min() <= 0 else len(e) * p[0] + (1 / xi + 1) * np.log(a).sum()
    lb, xi = nm(nll, [[np.log(e.mean()), .1]], 400); beta = np.exp(lb); xi = xi if abs(xi) > 1e-6 else 1e-6; out = {}
    for k, a in ALPHAS.items():
        q = u + beta / xi * ((a / zeta)**-xi - 1); out[k] = (-q, -(q + beta - xi * u) / (1 - xi))
    return out, xi


def tail(z, a):
    q = np.quantile(z, a); return q, z[z <= q].mean()


def garch(P, leverage, first, tails=False, fall=False):
    """GARCH(1,1)-t or GJR-GARCH-t on weekday-adjusted returns in percent."""
    n, i0 = P.n, P.i0; r, kind = 100 * P.ret[i0:], P.kind[i0:]; r[0] = 0 if i0 == 0 else r[0]
    drop = 100 * (P.low[i0:] - np.r_[P.close[i0 - 1] if i0 else P.close[0], P.close[i0:-1]])
    out = {1: np.full(n, np.nan), 7: np.full(n, np.nan)}
    V = {(k, m): np.full((n, 2), np.nan) for k in ALPHAS for m in ("GJR, past surprises", "GJR, extreme-value tail")} if tails else {}
    risk, warm, info = np.full(n, np.nan), None, []
    un = (lambda p: (np.exp(p[0]), p[1], p[2], p[3], 2 + np.exp(p[4]))) if leverage else (lambda p: (np.exp(p[0]), p[1], 0., p[2], 2 + np.exp(p[3])))
    cold = [np.log(.3), .08, .05, .88, np.log(2.)] if leverage else [np.log(.3), .1, .88, np.log(2.)]
    week = np.arange(1, 8)
    for t0 in range(first - 1, n - i0, REFIT):                    # t0: last known day, counted from i0
        f = weekday_factor(r[1:t0 + 1], kind[1:t0 + 1]); end = min(t0 + REFIT, n - i0); x = r[:end] / f[kind[:end]]
        fit, h0, buf = np.ascontiguousarray(x[:t0 + 1]), float(np.mean(x[1:101]**2)), np.empty(end + 1)
        fun = lambda p: lib.gjr(t0 + 1, fit, *un(p), h0, buf)
        warm = nm(fun, [cold] if warm is None else [warm, cold]); w, a, g, b, nu = un(warm)
        h = np.empty(end + 1); lib.gjr(end, np.ascontiguousarray(x), w, a, g, b, nu, h0, h)
        t = np.arange(t0, end); per, mean = a + g / 2 + b, w / (1 - a - g / 2 - b)
        ahead = mean + (h[t + 1] - mean)[:, None] * per**(week - 1)
        wd = (P.wd[i0 + t][:, None] + week) % 7; types = np.where(wd == 5, 1, np.where(wd == 6, 2, 0)); ff = f[types]
        out[1][i0 + t] = ahead[:, 0] * ff[:, 0]**2 / 1e4; out[7][i0 + t] = (ahead * ff**2).mean(1) / 1e4
        z = x / np.sqrt(h[:end]); info.append(dict(day=P.days[i0 + t0], w=w, a=a, g=g, b=b, nu=nu))
        if tails:
            evt, xi = gpd_tail(z[100:t0 + 1]); info[-1]["xi"] = xi
            for k, al in ALPHAS.items():
                for s in t:
                    size = np.sqrt(h[s + 1]) * ff[s - t0, 0] / 100
                    V[k, "GJR, past surprises"][i0 + s] = np.array(tail(z[100:s + 1], al)) * size
                    V[k, "GJR, extreme-value tail"][i0 + s] = np.array(evt[k]) * size
        if fall:
            zl = drop[:end] / f[kind[:end]] / np.sqrt(h[:end])
            for s in t:
                risk[i0 + s] = lib.paths(s - 99, np.ascontiguousarray(z[100:s + 1]), np.ascontiguousarray(zl[100:s + 1]), 5000, 7, h[s + 1], w, a, g, b,
                                         np.ascontiguousarray(ff[s - t0]), 100 * np.log(.9), SEED * 100003 + i0 + s)
    return out, V, risk, info


def realized_garch(P, first):
    n, i0 = P.n, P.i0; r, kind, lrv = 100 * P.ret[i0:], P.kind[i0:], np.log(1e4 * P.rv[i0:])
    out, warm, info = {1: np.full(n, np.nan), 7: np.full(n, np.nan)}, None, []
    for t0 in range(first - 1, n - i0, REFIT):
        end = min(t0 + REFIT, n - i0); f = weekday_factor(r[1:t0 + 1], kind[1:t0 + 1])
        m = lrv[:t0 + 1].mean(); g_ = np.array([lrv[:t0 + 1][kind[:t0 + 1] == j].mean() - m for j in range(3)])
        x, lx = np.ascontiguousarray(r[:end] / f[kind[:end]]), np.ascontiguousarray(lrv[:end] - g_[kind[:end]])
        lh0, T = float(np.log(np.mean(x[1:101]**2))), t0 + 1; buf = np.empty(end + 1)
        def measure(lh):
            z = x[:T] * np.exp(-lh[:T] / 2); X = np.column_stack([np.ones(T), lh[:T], z, z * z - 1])
            b = np.linalg.solve(X.T @ X + 1e-8 * np.eye(4), X.T @ lx[:T]); return b, ((lx[:T] - X @ b)**2).mean()
        def fun(p):
            v = lib.rgarch(T, x, lx, p[0], p[1], p[2], 2 + np.exp(p[3]), lh0, buf)
            if v >= 1e10: return 1e10
            if np.abs(buf[:T]).max() > 30: return 1e10
            b, s2 = measure(buf); return 1e10 if p[1] + p[2] * b[1] >= .9999 else v + T / 2 * np.log(s2)
        cold = [.1, .6, .35, np.log(2.)]; warm = nm(fun, [cold] if warm is None else [warm], 800)
        w, b, g, nu = warm[0], warm[1], warm[2], 2 + np.exp(warm[3]); lh = np.empty(end + 1); lib.rgarch(end, x, lx, w, b, g, nu, lh0, lh)
        (xi, phi, _, _), _ = measure(lh); e = lx[:T] - xi - phi * lh[:T]; per, s2 = b + g * phi, g * g * e.var()
        t = np.arange(t0, end); mean, var, ahead = lh[t + 1], 0., []
        for _ in range(7):
            ahead.append(np.exp(mean + var / 2)); mean = w + g * (xi + e.mean()) + per * mean; var = s2 + per**2 * var
        wd = (P.wd[i0 + t][:, None] + np.arange(1, 8)) % 7; ff = f[np.where(wd == 5, 1, np.where(wd == 6, 2, 0))]; ahead = np.column_stack(ahead) * ff**2 / 1e4
        out[1][i0 + t], out[7][i0 + t] = ahead[:, 0], ahead.mean(1); info.append(dict(day=P.days[i0 + t0], w=w, b=b, g=g, nu=nu, phi=phi))
    return out, info


# --- loss limits -------------------------------------------------------------
def limit_rules(P, start):
    """Past quantile and tail mean, and the present model (swing forecast times past surprises)."""
    n, y = P.n, np.r_[np.diff(P.close), np.nan]; swing = present_swing(P, 1)[0]; we = np.isin((P.wd + 1) % 7, (5, 6)); z = y / np.sqrt(swing)
    out = {k: {m: np.full((n, 2), np.nan) for m in ("all days", "all days, weekday", "last 365 days", "last 365 days, weekday", "present model")} for k in ALPHAS}
    for t in range(max(start, P.s + 200), n):
        past = np.arange(P.s, t)
        for m, g in fc.simple_groups(past, we, t).items():
            for k, a in ALPHAS.items(): out[k][m][t] = tail(y[g], a)
        zz = z[past]; zz = zz[np.isfinite(zz)]
        for k, a in ALPHAS.items(): out[k]["present model"][t] = np.array(tail(zz, a)) * np.sqrt(swing[t])
    return out, swing


def caviar(P, a, first):
    n, i0 = P.n, P.i0; r, kind = 100 * P.ret[i0:], P.kind[i0:]; r[0] = 0 if i0 == 0 else r[0]; out, warm, info = np.full((n, 2), np.nan), None, []
    for t0 in range(first - 1, n - i0, REFIT):
        end = min(t0 + REFIT, n - i0); f = weekday_factor(r[1:t0 + 1], kind[1:t0 + 1]); x = np.ascontiguousarray(r[:end] / f[kind[:end]])
        Q, q0, buf = np.quantile(x[1:t0 + 1], a), float(np.quantile(x[1:101], a)), np.empty(end + 1)
        fun = lambda p: lib.caviar(t0 + 1, x, a, *p, q0, buf)
        cold = [[.1 * Q, .85, -.1, .2], [.3 * Q, .6, 0., .3], [.02 * Q, .95, -.05, .1]]
        warm = nm(fun, cold if warm is None else [warm, *cold], 800); q = np.empty(end + 1); lib.caviar(end, x, a, *warm, q0, q)
        past = x[1:t0 + 1]; hit = past <= q[1:t0 + 1]; c = max((past / q[1:t0 + 1])[hit].mean(), 1.0) if hit.any() else 1.3
        t = np.arange(t0, end); v = q[t + 1] * f[P.nextkind[i0 + t]] / 100; out[i0 + t] = np.column_stack([v, c * v]); info.append(dict(day=P.days[i0 + t0], p=list(map(float, warm)), c=float(c)))
    return out, info


# --- fall of 10% within seven days --------------------------------------------
def lowest_low(P):
    out = np.full(P.n, np.nan); w = np.lib.stride_tricks.sliding_window_view(P.low, WEEK); out[:P.n - WEEK] = w[1:].min(1); return out - P.close


def fall_from_swing(P, v7):
    z, out = lowest_low(P) / np.sqrt(v7), np.full(P.n, np.nan)
    for t in range(P.s + 200, P.n):
        k = z[:t - WEEK + 1]; k = k[np.isfinite(k)]
        if len(k) >= 60: out[t] = ((k <= np.log(.9) / np.sqrt(v7[t])).sum() + .5) / (len(k) + 1)
    return out


def self_exciting(P, event, first=500):
    size = -np.expm1(P.low - np.r_[P.close[0], P.close[:-1]]); mark = np.where(size >= .05, size / .05, 0); lives = (3, 7, 15, 30, 60, 120)
    S = {k: lfilter([1.], [1., -.5**(1 / k)], mark) for k in lives}; out, info = np.full(P.n, np.nan), []
    for t0 in range(first, P.n, REFIT):
        e, best = event[30:t0 - WEEK + 1], None
        for k in lives:
            x = S[k][30:t0 - WEEK + 1]
            def nll(p):
                if max(p) > 5: return 1e10
                lam = np.exp(p[0]) + np.exp(p[1]) * x + 1e-9; return -(np.where(e > 0, np.log(-np.expm1(-lam)), -lam)).sum()
            r = minimize(nll, [np.log(.1), np.log(.05)], method="Nelder-Mead", options=dict(maxiter=300))
            if best is None or r.fun < best[0]: best = (r.fun, k, r.x)
        t = np.arange(t0, min(t0 + REFIT, P.n)); _, k, p = best; out[t] = -np.expm1(-(np.exp(p[0]) + np.exp(p[1]) * S[k][t])); info.append(dict(day=P.days[t0], half_life=k, base=float(np.exp(p[0])), jump=float(np.exp(p[1]))))
    return out, info


def boosting(P, event):
    L = lambda x, k: np.log(rmean(x, k)); loss = np.minimum(P.ret, 0)
    X = np.column_stack([*(L(P.var, k) for k in (7, 30, 90)), *(L(P.rv, k) for k in (1, 7, 30)), *(L(P.down, k) - L(P.rv, k) for k in (1, 7)), L(P.rv, 7) - L(P.cont, 7), loss, rmean(loss, 7)])
    a, out = P.i0 + 90, np.full(P.n, np.nan)
    for t0 in range(a + 500, P.n, REFIT):
        m = HistGradientBoostingClassifier(max_iter=100, learning_rate=.05, max_leaf_nodes=4, min_samples_leaf=100, l2_regularization=1., early_stopping=False, random_state=0)
        m.fit(X[a:t0 - WEEK + 1], event[a:t0 - WEEK + 1] > 0); t = slice(t0, min(t0 + REFIT, P.n)); out[t] = m.predict_proba(X[t])[:, 1]
    return out


# --- network -------------------------------------------------------------------
class Chain:
    def __init__(self, counts, adjustments, anchor):
        """counts: list of (day, blocks) from 2013-01-01; anchor: height at the end of 2015-12-31."""
        self.days = [d for d, _ in counts]; self.count = np.array([c for _, c in counts], float); cum = np.cumsum(self.count).astype(int)
        self.height = cum + anchor - cum[self.days.index("2015-12-31")]; self.end = np.array([fc.seconds(d) + 86400 for d in self.days])
        self.closes = [(d, int(h), float(s)) for d, h, s in zip(self.days, self.height, self.end)]
        S = {r[1] // fc.EPOCH: r for r in adjustments if r[1] % fc.EPOCH == 0 and fc.seconds("2013-01-01") <= r[0]}
        self.epochs = {k: (r[1], r[0], S[k + 1][2] / r[2] - 1 if k + 1 in S else None) for k, r in S.items()}; self.start = S
        everything = {r[1] // fc.EPOCH: r[2] for r in adjustments if r[1] % fc.EPOCH == 0}
        self.work = np.zeros(len(self.days)); low = self.height - self.count.astype(int)
        for i, (a, b) in enumerate(zip(low + 1, self.height)):
            for e in range(a // fc.EPOCH, b // fc.EPOCH + 1):
                k = min(b, (e + 1) * fc.EPOCH - 1) - max(a, e * fc.EPOCH) + 1
                self.work[i] += k * everything.get(e, everything[max(everything)] if e > max(everything) else np.nan)
        self.D = everything


def drop_table(C, first):
    """Published difficulty model with its full distribution: P(change <= -5%) at every close."""
    T, limit = fc.difficulty(C.epochs, C.closes, first), fc.TARGET / .95; done = {k: 1 / (1 + v[2]) for k, v in C.epochs.items() if v[2] is not None}
    keys, seen, heights = sorted(C.epochs), {}, np.array([C.epochs[k][0] for k in sorted(C.epochs)])
    for day, height, sec in C.closes:
        j = np.searchsorted(heights, height, "right") - 1
        if j >= 0: seen.setdefault(keys[j], []).append((height - heights[j] + 1, sec - C.epochs[keys[j]][1]))
    drift = {}
    for k, ratio in done.items():
        mid = [(n, s) for n, s in seen.get(k, []) if 1001 <= n < 1301]
        if mid: n, s = mid[0]; drift[k] = np.log((ratio * fc.TARGET - s) / (fc.EPOCH - n) / (ratio * 600))
    strength = {}
    for k in sorted(set(T["epoch"])):
        past = [j for j in done if j < k and j - 1 in drift]; x = np.array([drift[j - 1] for j in past]); y = np.log([done[j] for j in past])
        slope = x @ y / (x @ x) if x.any() else 0.; strength[k] = 1 / max(np.mean(np.expm1(y - slope * x)**2) - 1 / fc.EPOCH, 1e-4)
    ix = {d: i for i, d in enumerate(C.days)}
    s = np.array([C.end[ix[d]] - C.epochs[e][1] for d, e in zip(T["day"], T["epoch"])]); n = T["blocks"].to_numpy(); left = fc.EPOCH - n
    K = T["epoch"].map(strength).to_numpy(); interval = T["seconds_left"].to_numpy() / left
    T["event"] = np.where(np.isfinite(T["actual"]), T["actual"] <= -5, np.nan); T["elapsed"] = s
    T["Published distribution"] = stats.f.sf((limit - s) / (left * interval), 2 * left, 2 * (n + K))
    T["pace, yes/no"] = (T["pace"] <= -5).astype(float); T["ten minutes, yes/no"] = (T["known part"] <= -5).astype(float)
    T["pace with chance"] = stats.f.sf((limit - s) / (left * s / n), 2 * left, 2 * n)
    # past surprises: standardized log errors of finished epochs at a similar stage
    center = np.log(s + left * interval); lo, hi = (np.log(s + left * interval * stats.f.ppf(p, 2 * left, 2 * (n + K))) for p in (.05, .95)); sd = (hi - lo) / 3.29
    err = (np.log(fc.TARGET / (1 + T["actual"].to_numpy() / 100)) - center) / sd; stage, ep = n / fc.EPOCH, T["epoch"].to_numpy(); p2 = T["Published distribution"].to_numpy().copy()
    for i in range(len(T)):
        g = err[(ep < ep[i]) & (np.abs(stage - stage[i]) <= .1)]
        if len(g) >= 50: p2[i] = ((g >= (np.log(limit) - center[i]) / sd[i]).sum() + .5) / (len(g) + 1)
    T["Past surprises"] = p2; ev = {k: float(100 * (1 / v - 1) <= -5) for k, v in done.items()}
    T["past frequency"] = [np.mean([ev[j] for j in ev if j < k]) for k in ep]; T["last 26 epochs"] = [np.mean([ev[j] for j in sorted(ev) if j < k][-26:]) for k in ep]
    return T


def slow_days(C, first, paths=4000):
    """P(at least one of the next seven days has fewer than 115 blocks)."""
    n = len(C.days); slow = C.count < 115; w = np.lib.stride_tricks.sliding_window_view(slow, 7); event = np.full(n, np.nan); event[:n - 7] = w[1:].any(1)
    done = pd.Series(event).shift(7); out = {"past frequency": done.expanding(200).mean().to_numpy(), "last 365 days": done.rolling(365).mean().to_numpy()}
    p = stats.poisson.cdf(114, 144); out["present: Poisson 144"] = np.full(n, 1 - (1 - p)**7); info = {}
    for k in (7, 14, 28):
        base = rmean(C.work, k); R = np.column_stack([np.r_[C.work[j:], np.full(j, np.nan)] for j in range(1, 8)]) / base[:, None]; f = np.full(n, np.nan); par = []
        for t in range(first, n):
            Q = R[max(k - 1, t - 7 - 729):t - 7 + 1]; m = Q.mean(); E = Q / m - 1; level = max(((E.sum(1)**2 - (E**2).sum(1)) / 42).mean(), 1e-5)
            daily = max((E**2).mean() - level - 1 / C.count[max(0, t - 729):t + 1].mean(), 1e-5); rng = np.random.default_rng([SEED, k, t])
            e = int(C.height[t]) // fc.EPOCH; left = np.full(paths, (e + 1) * fc.EPOCH - 1 - int(C.height[t])); lam = base[t] / C.D[e] * m * rng.gamma(1 / level, level, paths)
            clock, ok, gone = C.end[t] - C.start[e][0], np.zeros(paths, bool), np.zeros(paths, bool)
            for j in range(7):
                day = lam * rng.gamma(1 / daily, daily, paths); N = rng.poisson(day); cross = ~gone & (N > left)
                if cross.any():
                    share = (left[cross] + .5) / (N[cross] + .5); ratio = np.clip(fc.TARGET / (clock + 86400 * (j + share)), .25, 4)
                    N[cross] = left[cross] + rng.poisson((1 - share) * day[cross] / ratio); lam[cross] /= ratio; gone |= cross
                left = left - N; ok |= N < 115
            f[t] = (ok.sum() + .5) / (paths + 1); par.append((m, level, daily))
        out[f"Power of {k} days"] = f; info[k] = [par[0], par[len(par) // 2], par[-1]]
    return out, event, info


def chance_only(days=400_000):
    """Constant mining power: Poisson blocks with and without real difficulty changes."""
    rng = np.random.default_rng(SEED); power, D, left, clock, N = 144., 1., 2016, 0., np.empty(days)
    for i in range(days):
        k = rng.poisson(power / D)
        if k >= left:
            share = left / max(k, 1); D *= np.clip((clock + share) * 1.0 / 14, .25, 4)**-1; more = rng.poisson((1 - share) * power / D); k, clock, left = left + more, 1 - share, 2016 - more
        else: left -= k; clock += 1
        N[i] = k
    p = stats.poisson.cdf(114, 144); w = np.lib.stride_tricks.sliding_window_view(N < 115, 7).any(1)
    return dict(poisson_144=float(1 - (1 - p)**7), with_adjustments=float(w.mean()), one_day_poisson=float(p), one_day_with_adjustments=float((N < 115).mean()))
