"""Models, rules and tests of lane G. Pure functions; every loop over t uses only what is usable at the close of day t."""
import math
import numpy as np, pandas as pd
from scipy import stats
import forecast_1_2_0 as F

SEED, BASE_WINDOW, MIN_PAIRS, YEAR = 20261224, 1461, 365, 365
KAPPA, TAUS = (10.0, 1.0, 0.1, 0.01), (0.02, 0.05, 0.1)
RISK = {'G1': ('s1', 's2'), 'G2': ('s3', 's4', 's5'), 'G3': ('s6', 's7', 's8')}
RISK['G4'] = RISK['G1'] + RISK['G2'] + RISK['G3']
PRICE = {'P1': ('p1',), 'P2': ('p2', 'p3'), 'P3': ('p4',), 'P4': ('p1', 'p2', 'p3', 'p4')}
S = pd.Series


# ---------------------------------------------------------------- tests
def nw(d, h):
    """Mean, Newey-West standard error with the small-sample factor of fm.py, one-sided p."""
    d = np.asarray(d, float); n = len(d); m = d.mean(); u = d - m; q = max(2 * (h - 1), 7)
    v = u @ u / n + 2 * sum((1 - k / (q + 1)) * (u[k:] @ u[:-k]) / n for k in range(1, q + 1))
    se = math.sqrt(max(v, 1e-300) / n) / math.sqrt((n + 1 - 2 * h + h * (h - 1) / n) / n)
    return m, se, float(stats.t.sf(m / se, n - 1))


def boot(d, block, draws=9999):
    d = np.asarray(d, float); n = len(d); c = np.r_[0, np.cumsum(d - d.mean())]; nb = math.ceil(n / block)
    st = np.random.default_rng(SEED).integers(0, n - block + 1, size=(draws, nb))
    m = (c[st + block] - c[st]).sum(1) / (nb * block)
    return float(m.std()), float((1 + (m >= d.mean()).sum()) / (draws + 1))


def test(d, h):
    m, s1, p1 = nw(d, h); s2, p2 = boot(d, 60 if h == 30 else 28)
    return dict(mean=float(m), se=max(s1, s2), p=max(p1, p2), p_nw=p1, p_boot=p2)


def holm(p):
    p = np.asarray(p, float); o = np.argsort(p); out = np.empty(len(p)); r = 0
    for k, i in enumerate(o):
        r = max(r, (len(p) - k) * p[i]); out[i] = min(1, r)
    return out


# ---------------------------------------------------------------- signals
def last(raw, t, delay=True):
    """Index of the last value usable at the end of each day in t."""
    d, v, known = raw
    i = np.searchsorted(known if delay else d, t, 'right') - 1
    return i


def value(raw, t, delay=True):
    return raw[1][last(raw, t, delay)]


def change(raw, t, k, delay=True):
    i = last(raw, t, delay)
    return raw[1][i] - raw[1][i - k]


def moves(raw, t, unit, delay=True):
    a = np.r_[np.nan, np.abs(np.diff(raw[1]))]
    m = S(a).rolling(5).mean().to_numpy()
    return np.log1p(unit * m[last(raw, t, delay)])


CANCELLED = (18339, 18335)  # 2020-03-18 stays in the calendar for origins up to 2020-03-14 only


def calendar(cal, t, h):
    out = {}
    for s, k in (('s6', 'fomc'), ('s7', 'cpi'), ('s8', 'jobs')):
        e = np.zeros(t[-1] + 40 - t[0]); d = np.array(cal[k]); d = d[(d >= t[0]) & (d < t[-1] + 40)]; e[d - t[0]] = 1
        if k == 'fomc':
            e[CANCELLED[0] - t[0]] = 0
        c = np.r_[0, np.cumsum(e)]; i = t - t[0]; x = c[i + h + 1] - c[i + 1]
        if k == 'fomc':
            x = x + ((t <= CANCELLED[1]) & (t + h >= CANCELLED[0]))
        out[s] = x.astype(float)
    return out


def signals(raw, cal, t, h, delay=True):
    L = lambda u: np.log(value(raw['assets'], u, delay) - value(raw['tga'], u, delay) - value(raw['rrp'], u, delay))
    out = dict(s1=value(raw['fsi'], t, delay), s2=change(raw['fsi'], t, 5, delay),
               s3=moves(raw['y2'], t, 100, delay), s4=moves(raw['y10'], t, 100, delay), s5=moves(raw['eur'], t, 1e4, delay),
               p1=L(t) - L(t - 28), p2=change(raw['r10'], t, 20, delay), p3=100 * change(raw['eur'], t, 20, delay))
    out['p4'] = out['s2']
    return out | calendar(cal, t, h)


def hindsight(raw, t, h):
    """What happens inside the target window; missing where the window is not over."""
    g = lambda k: value(raw[k], np.minimum(t + h, t[-1]), False) - value(raw[k], t, False)
    f, a, b, r, e = g('fsi'), g('y2'), g('y10'), g('r10'), 100 * g('eur')
    out = dict(hf=f, hfa=np.abs(f), h2=np.abs(a), h10=np.abs(b), he=np.abs(e), hr=r, hd=e)
    for v in out.values():
        v[t + h > t[-1]] = np.nan
    return out


# ---------------------------------------------------------------- regressions for the variance
def base_columns(var, ret, wd, h):
    s, loss, nxt = S(var), np.minimum(ret, 0), (wd + 1) % 7
    c = [np.log(var), np.log(s.rolling(7).mean()), np.log(s.rolling(30).mean())]
    if h == 1:
        c += [(nxt == d).astype(float) for d in (5, 6, 0)]
    return np.column_stack(c + [loss, S(loss).rolling(7).sum()])


def regress(X, y, h, start=120, window=None, extra=0, kappa=0.0):
    """Daily refitted least squares of log variance; the last `extra` columns are shrunk by kappa * n * variance of the column."""
    n, p = X.shape; A = np.c_[np.ones(n), X]
    ok = np.isfinite(A).all(1) & np.isfinite(y); ok[:F.FIRST_WINDOW] = False
    Z = np.where(ok[:, None], A, 0.0); w = np.where(ok, y, 0.0)
    G = np.concatenate([np.zeros((1, p + 1, p + 1)), np.cumsum(Z[:, :, None] * Z[:, None, :], 0)])
    b = np.concatenate([np.zeros((1, p + 1)), np.cumsum(Z * w[:, None], 0)]); yy = np.r_[0, np.cumsum(w * w)]
    out = np.full(n, np.nan)
    for t in range(start, n):
        e = t - h + 1; a = 0 if window is None else max(0, e - window)
        g, c, q = G[e] - G[a], b[e] - b[a], yy[e] - yy[a]; m = g[0, 0]
        P = np.zeros(p + 1)
        if kappa:
            j = np.arange(p + 1 - extra, p + 1); P[j] = kappa * np.maximum(g[j, j] - g[0, j] ** 2 / m, 1e-12)
        try:
            k = np.linalg.solve(g + np.diag(P), c)
        except np.linalg.LinAlgError:
            k = np.linalg.lstsq(g + np.diag(P), c, rcond=None)[0]
        rss = q - 2 * k @ c + k @ g @ k
        if np.isfinite(A[t]).all():
            out[t] = np.exp(A[t] @ k + rss / (m - p - 1) / 2)
    return out


def choose(variants, losses, h, strict=MIN_PAIRS):
    """Each day the variant with the lowest mean loss over all own earlier forecasts with known outcome; variant 0 at first."""
    L = np.column_stack([S(x).shift(h).to_numpy() for x in losses]); V = np.column_stack(variants)
    good = np.isfinite(L).all(1); c = np.cumsum(np.where(good[:, None], L, 0), 0); n = np.cumsum(good)
    pick = np.where(n >= strict, c.argmin(1), 0)
    return V[np.arange(len(V)), pick], pick


def qlike(y, f):
    return y / f - np.log(y / f) - 1


def variance_models(var, ret, wd, sig, h, window=None, sets=RISK):
    y = F.later_mean(var, h); ly = np.log(y); B = base_columns(var, ret, wd, h); out, picks = {}, None
    for g, names in sets.items():
        E = np.column_stack([sig[k] for k in names]); X = np.c_[B, E]
        if g == 'G4':
            v = [regress(X, ly, h, window=window, extra=E.shape[1], kappa=k) for k in KAPPA]
            out[g], picks = choose(v, [qlike(y, f) for f in v], h)
        else:
            out[g] = regress(X, ly, h, window=window)
    return out, y, picks


def variance_rules(var, ret, wd, h):
    n = len(var); r = F.volatility(var, ret, wd, h, range(120, n)); s = S(var)
    for k in (90, 365):
        r[f'{k}-day mean'] = s.rolling(k).mean().to_numpy()
    return r.pop('model'), r


# ---------------------------------------------------------------- range
def range_model(y, var, start=200, window=None):
    n = len(y); z = y / np.sqrt(var); out = np.full((n, 2), np.nan)
    for t in range(start, n):
        k = z[max(0, t - window) if window else 0:t]; k = k[np.isfinite(k)]
        if len(k) > 60 and np.isfinite(var[t]):
            out[t] = np.quantile(k, F.TAU) * np.sqrt(var[t])
    return out


def pinball(y, q):
    u = y[:, None] - q
    return np.maximum(F.TAU * u, (F.TAU - 1) * u).mean(1)


# ---------------------------------------------------------------- fall
def logistic(X, e, pen, w0=None):
    """Penalized logistic regression with free constant (Newton steps); pen = penalty per column."""
    A = np.c_[np.ones(len(X)), X]; P = np.diag(np.r_[0.0, pen])
    b = np.r_[np.log(e.mean() / (1 - e.mean())), np.zeros(X.shape[1])] if w0 is None else w0.copy()
    for _ in range(40):
        p = 1 / (1 + np.exp(-(A @ b)))
        s = np.linalg.solve((A * (p * (1 - p))[:, None]).T @ A + P, A.T @ (e - p) - P @ b)
        b += s
        if np.abs(s).max() < 1e-9:
            break
    return b


class Mkt:
    pass


def fall_rules(c, low, var, wd):
    m = Mkt(); m.close, m.low, m.var = c, low, var; n = len(c)
    out, event = F.fall_risk(m, range(365, n), 1)
    e = np.where(np.isfinite(event), event, np.nan); we = np.isin((wd + 1) % 7, (5, 6)); x = np.full(n, np.nan)
    for t in range(YEAR + 7, n):
        q = np.arange(t - 7 - YEAR + 1, t - 7 + 1); x[t] = np.nanmean(e[q[we[q] == we[t]]])
    out['last 365 days, weekday'] = x
    return out.pop('model'), out, e


def fall_models(var, e, sig, window=None, sets=RISK, start=365):
    n = len(var); B = np.column_stack([F.log_mean(var, k) for k in (7, 30, 90)]); out, picks = {}, None
    for g, names in sets.items():
        E = np.column_stack([sig[k] for k in names]); X = np.c_[B, E]; good = np.isfinite(X).all(1) & np.isfinite(e); ks = KAPPA if g == 'G4' else (None,)
        v = [np.full(n, np.nan) for _ in ks]; w = [None] * len(ks)
        for t in range(start, n):
            past = np.arange(max(89, t - 7 + 1 - (window or n)), t - 7 + 1); past = past[good[past]]
            if not 1 < e[past].sum() < len(past) - 1 or not np.isfinite(X[t]).all():
                continue
            m, s = X[past].mean(0), X[past].std(0); s = np.where(s > 1e-9, s, 1.0); Z, zt = (X[past] - m) / s, (X[t] - m) / s; q = e[past].mean()
            for i, k in enumerate(ks):
                pen = np.r_[np.ones(3), np.full(E.shape[1], 1.0 if k is None else k * len(past) * q * (1 - q))]
                w[i] = logistic(Z, e[past], pen, w[i]); v[i][t] = 1 / (1 + np.exp(-(w[i][0] + zt @ w[i][1:])))
        if g == 'G4':
            out[g], picks = choose(v, [(e - f) ** 2 for f in v], 7)
        else:
            out[g] = v[0]
    return out, picks


# ---------------------------------------------------------------- price change and direction
def zscore(x):
    """Own mean and standard deviation of all earlier days including today, at least 180, clipped at 4."""
    s = S(np.where(np.isfinite(x), x, np.nan)); return ((s - s.expanding(180).mean()) / s.expanding(180).std()).clip(-4, 4).to_numpy()


def ahead(c, h):
    y = np.full(len(c), np.nan); y[:-h] = c[h:] - c[:-h]; return y


def change_model(Z, y, h, tau, window=None):
    """Returns beta'z and the past mean m. tau: one number per column."""
    n, p = Z.shape; ok = np.isfinite(Z).all(1) & np.isfinite(y); A = np.where(ok[:, None], Z, 0.0); w = np.where(ok, y, 0.0)
    G = np.concatenate([np.zeros((1, p, p)), np.cumsum(A[:, :, None] * A[:, None, :], 0)]); b = np.concatenate([np.zeros((1, p)), np.cumsum(A * w[:, None], 0)])
    a1 = np.concatenate([np.zeros((1, p)), np.cumsum(A, 0)]); sy, k = np.r_[0, np.cumsum(w)], np.r_[0, np.cumsum(ok)]
    f, m = np.full(n, np.nan), np.full(n, np.nan); T = np.diag(1 / np.broadcast_to(tau, p) ** 2)
    for t in range(n):
        e = max(t - h + 1, 0); a = 0 if window is None else max(0, e - window); c = k[e] - k[a]
        if c < MIN_PAIRS or not np.isfinite(Z[t]).all():
            continue
        m[t] = (sy[e] - sy[a]) / c
        f[t] = Z[t] @ np.linalg.solve((G[e] - G[a]) / h + T, (b[e] - b[a] - m[t] * (a1[e] - a1[a])) / h)
    return f, m


def lg(p):
    return np.log(p / (1 - p))


def direction_model(Z, u, base, h, tau, window=None):
    """p = sigmoid(logit(b) + beta'z), refitted every 7 days, as in round3-direction/scripts/lib.py."""
    n, p = Z.shape; off = lg(base); ok = np.isfinite(Z).all(1) & np.isfinite(u) & np.isfinite(off); out = np.full(n, np.nan)
    P = np.diag(1 / np.broadcast_to(tau, p) ** 2)
    for t in range(0, n, 7):
        e = max(t - h + 1, 0); q = np.flatnonzero(ok[:e]); q = q[q >= e - window] if window else q
        if len(q) < MIN_PAIRS:
            continue
        b = np.zeros(p)
        for _ in range(40):
            r = 1 / (1 + np.exp(-(off[q] + Z[q] @ b)))
            s = np.linalg.solve((Z[q] * (r * (1 - r))[:, None]).T @ Z[q] / h + P, Z[q].T @ (u[q] - r) / h - P @ b); b += s
            if np.abs(s).max() < 1e-10:
                break
        k = np.arange(t, min(t + 7, n)); out[k] = 1 / (1 + np.exp(-(off[k] + Z[k] @ b)))
    return out


def base_rates(y, h, wd):
    u = np.where(np.isfinite(y), (y > 0).astype(float), np.nan); s = S(u).shift(h)
    out = {'past frequency': s.expanding(365).mean().clip(.01, .99).to_numpy(), 'last 365 days': s.rolling(365).mean().clip(.01, .99).to_numpy(), 'one half': np.full(len(u), .5)}
    if h == 1:
        out['last 365 days, weekday'] = F.last_year(u, 1, (wd + 1) % 7 >= 5, 'mean')[', weekday']
    return u, out


def price_models(sig, y, u, base, h, window=None, sets=PRICE, tau=0.1):
    ch, di, mean = {}, {}, None
    for g, names in sets.items():
        Z = np.column_stack([zscore(sig[k]) for k in names])
        if g == 'P4':
            v = [change_model(Z, y, h, k, window)[0] for k in TAUS]; ch[g] = choose(v, [(y - f) ** 2 for f in v], h)[0]
            v = [direction_model(Z, u, base, h, k, window) for k in TAUS]; di[g] = choose(v, [(u - f) ** 2 for f in v], h)[0]
        else:
            ta = tau if np.ndim(tau) == 0 else np.asarray(tau)
            ch[g], m = change_model(Z, y, h, ta, window); mean = m if mean is None else mean; di[g] = direction_model(Z, u, base, h, ta, window)
    return ch, di, mean
