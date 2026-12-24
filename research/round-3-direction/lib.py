"""Round 3a: statistics, direction models and target models. Pure functions on a daily panel; no data access."""
import math

import numpy as np
import pandas as pd
from scipy import stats

SEED = 20261223
TAU_PRIOR = 0.1
HORIZONS = (1, 7, 30)
CANDS = ('K1', 'K2', 'K3', 'K4', 'K5', 'K6', 'K7', 'K8')
S = pd.Series


# ---------------------------------------------------------------- statistics
def nw(d, h):
    """Mean, Newey-West standard error and one-sided p (mean > 0), lag max(2(h-1), 7), t with n//h - 1 df."""
    d = np.asarray(d, float)
    n = len(d)
    m = d.mean()
    u = d - m
    q = min(max(2 * (h - 1), 7), n - 1)
    v = u @ u / n + 2 * sum((1 - k / (q + 1)) * (u[k:] @ u[:-k]) / n for k in range(1, q + 1))
    se = math.sqrt(max(v, 1e-300) / n)
    return m, se, float(stats.t.sf(m / se, max(n // h - 1, 1)))


def mbb(d, block, draws=9999):
    """Centred moving-block bootstrap, one-sided p for mean > 0."""
    d = np.asarray(d, float)
    n = len(d)
    block = min(block, n)
    c = np.r_[0, np.cumsum(d - d.mean())]
    nb = math.ceil(n / block)
    st = np.random.default_rng(SEED).integers(0, n - block + 1, size=(draws, nb))
    means = (c[st + block] - c[st]).sum(1) / (nb * block)
    return float((1 + np.sum(means >= d.mean())) / (draws + 1))


def pvalue(d, h, block=None):
    m, se, p1 = nw(d, h)
    p2 = mbb(d, block or max(2 * h, 28))
    return max(p1, p2), dict(mean=m, se=se, p_nw=p1, p_boot=p2)


def holm(p):
    p = np.asarray(p, float)
    o = np.argsort(p)
    out = np.empty(len(p))
    r = 0
    for k, i in enumerate(o):
        r = max(r, (len(p) - k) * p[i])
        out[i] = min(1, r)
    return out


def mde(se, m):
    """Smallest true mean detected with 80% power: at 5% uncorrected and at the Holm bound 5%/m."""
    return (stats.norm.isf(0.05) + stats.norm.isf(0.2)) * se, (stats.norm.isf(0.05 / m) + stats.norm.isf(0.2)) * se


# ---------------------------------------------------------------- helpers
def garman_klass(o, h, low, c):
    return 0.5 * (h - low) ** 2 - (2 * np.log(2) - 1) * (c - o) ** 2


def rmean(x, k, minp=None):
    return S(x).rolling(k, min_periods=minp or k).mean().to_numpy()


def ahead_mean(x, k):
    """Mean of x[t+1..t+k]; missing if any of the k values is missing."""
    return S(np.asarray(x, float)).rolling(k, min_periods=k).mean().shift(-k).to_numpy()


def zscore(x):
    s = S(x)
    return ((s - s.expanding(180).mean()) / s.expanding(180).std()).clip(-4, 4).to_numpy()


def sigmoid(a):
    return 1 / (1 + np.exp(-a))


def logit(p):
    return np.log(p / (1 - p))


def ols_roll(X, y, k, minn=300, step=7):
    """Expanding least squares, refit every `step` days on pairs whose target was known (s <= t-k)."""
    n = len(y)
    f = np.full(n, np.nan)
    ok = np.isfinite(X).all(1) & np.isfinite(y)
    for t in range(0, n, step):
        q = np.where(ok[: max(t - k + 1, 0)])[0]
        if len(q) < minn:
            continue
        b = np.linalg.lstsq(np.c_[np.ones(len(q)), X[q]], y[q], rcond=None)[0]
        e = slice(t, min(t + step, n))
        f[e] = b[0] + X[e] @ b[1:]
    return f


# ---------------------------------------------------------------- part 1: direction
def fit_logit(Z, y, off, h):
    """Maximize (1/h) log-likelihood - b'b/(2 tau^2); offset, no intercept. Newton steps."""
    b = np.zeros(Z.shape[1])
    pen = np.eye(Z.shape[1]) / TAU_PRIOR ** 2
    for _ in range(30):
        p = sigmoid(off + Z @ b)
        g = Z.T @ (y - p) / h - pen @ b
        H = (Z * (p * (1 - p))[:, None]).T @ Z / h + pen
        step = np.linalg.solve(H, g)
        b = b + step
        if np.abs(step).max() < 1e-10:
            break
    return b


def up_target(c, h):
    n = len(c)
    y = np.full(n, np.nan)
    d = c[h:] - c[:-h]
    y[: n - h] = np.where(np.isfinite(d), (d > 0).astype(float), np.nan)
    return y


def base_rates(y, h):
    s = S(y).shift(h)
    b = s.expanding(365).mean().clip(0.01, 0.99).to_numpy()
    b365 = s.rolling(365, min_periods=365).mean().clip(0.01, 0.99).to_numpy()
    return b, b365


def signals(P):
    """Raw signals of one asset, each known at the close of day t. P: dict of daily arrays (logs for prices)."""
    c, gk = P['c'], P['gk']
    n = len(c)
    lag = lambda x, k: np.r_[np.full(k, np.nan), x[k:] - x[:-k]]
    mom = np.clip(lag(c, 28) / np.sqrt(28 * rmean(gk, 90)), -3, 3)
    v30 = rmean(gk, 30)
    med = S(v30).expanding(180).median().to_numpy()
    calm = np.where(np.isfinite(v30) & np.isfinite(med), (v30 <= med).astype(float), np.nan)
    gap = np.clip(P['gap'], -0.05, 0.05)
    gs = S(gap)
    k3 = (gs.ewm(halflife=3, min_periods=10, ignore_na=True).mean() - gs.rolling(90, min_periods=60).mean()).to_numpy()
    k3 = np.where(np.isfinite(gap), k3, np.nan)
    k4 = rmean(P['funding'], 7, 5)
    st = S(P['stable']).shift(1).to_numpy()  # Coin Metrics value of day t-1
    with np.errstate(divide='ignore', invalid='ignore'):
        k5 = np.log(st) - np.log(np.r_[np.full(30, np.nan), st[:-30]])
        k5 = np.where(np.isfinite(k5), k5, np.nan)
        k6 = S(P['netflow'] / P['supply']).rolling(7, min_periods=7).sum().shift(1).to_numpy()
        k7 = np.log((P['dvol'] / 100) ** 2 / (365 * v30))
    return dict(K1=mom, calm=calm, K3=k3, K4=k4, K5=k5, K6=k6, K7=k7)


def features(sig):
    """Standardized feature matrices per single candidate (K1..K7)."""
    z = {k: zscore(sig[k]) for k in ('K1', 'K3', 'K4', 'K5', 'K6', 'K7')}
    calm = sig['calm']
    F = {k: v[:, None] for k, v in z.items()}
    F['K2'] = np.c_[z['K1'] * calm, z['K1'] * (1 - calm)]
    return F


def direction(P, h, betas=None):
    """Forecast probabilities for one asset and horizon.

    Own fit if betas is None, otherwise the given daily coefficient paths (Bitcoin's) are applied.
    Returns dict with y, b, b365, p[cand], lin[cand], beta[cand] (daily path in force).
    """
    c = P['c']
    n = len(c)
    y = up_target(c, h)
    b, b365 = base_rates(y, h)
    lb = logit(b)
    sig = signals(P)
    F = features(sig)
    out = dict(y=y, b=b, b365=b365, p={}, lin={}, beta={})
    for k in ('K1', 'K2', 'K3', 'K4', 'K5', 'K6', 'K7'):
        Z = F[k]
        if betas is None:
            B = np.full((n, Z.shape[1]), np.nan)
            ok = np.isfinite(Z).all(1) & np.isfinite(y) & np.isfinite(b)
            for t in range(0, n, 7):
                q = np.where(ok[: max(t - h + 1, 0)])[0]
                if len(q) >= 365:
                    B[t: t + 7] = fit_logit(Z[q], y[q], lb[q], h)
        else:
            B = betas[k]
        lin = np.einsum('ij,ij->i', Z, B)
        out['beta'][k] = B
        out['lin'][k] = lin
        out['p'][k] = sigmoid(lb + lin)
    stack = np.c_[tuple(out['lin'][k] for k in ('K1', 'K2', 'K3', 'K4', 'K5', 'K6'))]
    cnt = np.isfinite(stack).sum(1)
    lin8 = np.where(cnt > 0, 0.5 * np.nansum(stack, 1) / np.maximum(cnt, 1), np.nan)
    out['lin']['K8'] = lin8
    out['p']['K8'] = sigmoid(lb + lin8)
    out['conf'] = {}
    for k in CANDS:
        a = S(np.abs(out['lin'][k]))
        thr = a.shift(1).expanding(250).quantile(0.8)
        out['conf'][k] = np.where(thr.notna() & a.notna(), (a >= thr).astype(float), np.nan)
    return out


def trade(p, b, c, h, idx, cost):
    """Timing gain of 'hold if p >= b' against holding the rule's own mean position; percentage points per year (log)."""
    ind = S(np.where(np.isfinite(p) & np.isfinite(b), (p >= b).astype(float), np.nan))
    pos = ind.rolling(h, min_periods=h).mean().to_numpy()
    r = np.r_[c[1:] - c[:-1], np.nan]
    dp = np.abs(np.r_[np.nan, np.diff(pos)])
    i = idx[np.isfinite(pos[idx]) & np.isfinite(r[idx]) & np.isfinite(dp[idx])]
    if len(i) < 30:
        return None
    gross = float(np.mean((pos[i] - pos[i].mean()) * r[i]) * 36500)
    turn = float(np.mean(dp[i]) * 365)
    return dict(gross=gross, turnover_per_year=turn, mean_position=float(pos[i].mean()), net=gross - cost * turn * 100, n=int(len(i)))


# ---------------------------------------------------------------- part 2: targets
def span_models(o, h, low, c, dow):
    """T1. Span of tomorrow in percent."""
    n = len(c)
    s = np.maximum(100 * (h - low), 0.01)
    y = np.r_[s[1:], np.nan]
    ss = S(s)
    nxt = (dow + 1) % 7
    kind = lambda d: np.where(d == 5, 1, np.where(d == 6, 2, 0))
    allmed = ss.expanding(200).median().to_numpy()
    fac = np.full(n, np.nan)
    for j in range(3):
        mj = ss.where(kind(dow) == j).expanding(60).median().ffill().to_numpy()
        fac = np.where(kind(nxt) == j, mj / allmed, fac)
    R = {'last day': s, '7-day mean': rmean(s, 7), '7-day median': ss.rolling(7).median().to_numpy(), '30-day mean': rmean(s, 30),
         '30-day median': ss.rolling(30).median().to_numpy(), 'all-days median': allmed}
    R['30-day median, weekday'] = R['30-day median'] * fac
    r = np.r_[0, np.diff(c)]
    neg = np.minimum(r, 0)
    X1 = np.log(np.c_[s, rmean(s, 7), rmean(s, 30)])
    X2 = np.c_[X1, nxt == 5, nxt == 6, nxt == 0, neg, S(neg).rolling(7).sum().to_numpy()].astype(float)
    ly = np.log(y)
    C = {'H1': np.exp(ols_roll(X1, ly, 1)), 'H2': np.exp(ols_roll(X2, ly, 1))}
    return y, R, C


def fall_models(low_lin, close_lin, gk):
    """T2. Largest fall within 30 days in percent; 50% and 90% quantiles."""
    n = len(gk)
    k = 30
    y = np.full(n, np.nan)
    w = np.lib.stride_tricks.sliding_window_view(low_lin, k)
    y[: n - k] = 100 * np.maximum(0, 1 - w[1:].min(1) / close_lin[: n - k])
    known = S(y).shift(k)
    taus = (0.5, 0.9)
    R = {'all past': np.c_[tuple(known.expanding(200).quantile(q).to_numpy() for q in taus)],
         'last 365 days': np.c_[tuple(known.rolling(365, min_periods=365).quantile(q).to_numpy() for q in taus)]}
    C = {}
    for name, var in (('Q1', rmean(gk, 30)), ('Q2', 0.5 * (rmean(gk, 30) + rmean(gk, 365)))):
        sd = 100 * np.sqrt(k * var)
        z = S(y / sd).shift(k)
        C[name] = np.c_[tuple(z.expanding(200).quantile(q).to_numpy() * sd for q in taus)]
    pin = lambda f: np.mean([np.maximum(q * (y - f[:, j]), (q - 1) * (y - f[:, j])) for j, q in enumerate(taus)], 0)
    cover = lambda f, i: [float(np.mean(y[i] <= f[i, j])) for j in range(2)]
    return y, R, C, pin, cover


def epoch_states(adj, height, close_sec):
    """Per day: epoch number, blocks found, seconds elapsed, difficulty; and the epoch table.

    adj: rows (start_seconds, start_height, difficulty). height: block height at each close.
    """
    ep = {int(a[1]) // 2016: (float(a[0]), int(a[1]), float(a[2])) for a in adj if int(a[1]) % 2016 == 0}
    ks = np.array(sorted(ep))
    hs = np.array([ep[k][1] for k in ks])
    n = len(height)
    st = dict(k=np.full(n, -1), n=np.full(n, np.nan), el=np.full(n, np.nan), D=np.full(n, np.nan))
    for i in range(n):
        if not np.isfinite(height[i]):
            continue
        j = np.searchsorted(hs, height[i], 'right') - 1
        if j < 0:
            continue
        k = int(ks[j])
        st['k'][i] = k
        st['n'][i] = height[i] - ep[k][1] + 1
        st['el'][i] = close_sec[i] - ep[k][0]
        st['D'][i] = ep[k][2]
    return ep, st


def after_next(ep, st, c, rev_usd, first_start):
    """T3. Change of the adjustment after the next one, forecast at the first close with >= 1008 blocks.

    A row can only be built once the start of epoch k is on record (as in real time).
    """
    ch = {k: 100 * (ep[k + 1][2] / ep[k][2] - 1) for k in ep if k + 1 in ep}
    hp = np.log(rev_usd) - np.log(rmean(rev_usd, 365))
    rows = []
    for k in sorted(ep):
        if ep[k][0] < first_start:
            continue
        i = np.where((st['k'] == k) & (st['n'] >= 1008) & (st['n'] < 2016) & (st['el'] > 0))[0]
        if not len(i):
            continue
        i = int(i[0])
        past = [ch[j] for j in sorted(ch) if j < k and ep[j][0] >= first_start]
        if len(past) < 6:
            continue
        n_, el = st['n'][i], st['el'][i]
        rows.append(dict(epoch=k, day=i, pace=100 * (1209600 / (el * 2016 / n_) - 1), last6=float(np.mean(past[-6:])), last=past[-1], allmean=float(np.mean(past)),
                         price60=100 * (c[i] - c[i - 60]) if i >= 60 else np.nan, hp=hp[i], y=ch.get(k + 1, np.nan), end=ep[k + 2][0] if k + 2 in ep else np.nan))
    T = pd.DataFrame(rows)
    for name, cols in (('A1', ['pace', 'last6']), ('A2', ['pace', 'last6', 'price60', 'hp'])):
        f = np.full(len(T), np.nan)
        X = T[cols].to_numpy(float)
        yv = T.y.to_numpy(float)
        ok = np.isfinite(X).all(1) & np.isfinite(yv)
        for r in range(len(T)):
            q = np.where(ok[: max(r - 1, 0)])[0]  # epochs up to k-2: their target was known when epoch k began
            if len(q) >= 60 and np.isfinite(X[r]).all():
                b = np.linalg.lstsq(np.c_[np.ones(len(q)), X[q]], yv[q], rcond=None)[0]
                f[r] = b[0] + X[r] @ b[1:]
        T[name] = f
    T['none'] = 0.0
    return T


def d2_states(ep, height, close_sec, first_start):
    """Seconds per remaining block from the round-1 model D2, through the unchanged fm.difficulty."""
    import fm
    epochs = {k: (v[1], v[0], (ep[k + 1][2] / v[2] - 1) if k + 1 in ep else None) for k, v in ep.items() if v[0] >= first_start}
    snaps = [(i, int(height[i]), float(close_sec[i])) for i in range(len(height)) if np.isfinite(height[i]) and height[i] >= epochs[min(epochs)][0]]
    with np.errstate(all='ignore'):
        R = fm.difficulty(epochs, snaps, min(epochs) + 8)
    th = np.full(len(height), np.nan)
    th[R.day.to_numpy(int)] = R.D2th.to_numpy(float)
    return th


def revenue_models(R, fee, blk, height, st, theta2, price_lin):
    """T4. Log of the mean revenue per unit of mining power over the next 14 days, in BTC and in USD."""
    n = len(R)
    k = 14
    K = 86400e12 / 2 ** 32
    y = np.log(ahead_mean(R, k))
    rules = {'last day': np.log(R), '7-day mean': np.log(rmean(R, 7)), '14-day mean': np.log(rmean(R, 14))}
    fpb7 = S(fee).rolling(7).sum().to_numpy() / S(blk).rolling(7).sum().to_numpy()
    fpb = fee / np.maximum(blk, 1)
    fpb30 = S(fee).rolling(30).sum().to_numpy() / S(blk).rolling(30).sum().to_numpy()
    with np.errstate(divide='ignore', invalid='ignore'):
        Xf = np.log(np.c_[np.maximum(fpb, 1e-6), fpb7, fpb30])
        yf = np.log(ahead_mean(fee, k) / ahead_mean(blk.astype(float), k))
    Xf[~np.isfinite(Xf)] = np.nan
    f3 = np.exp(ols_roll(Xf, yf, k))

    def path(theta, fees):
        f = np.full(n, np.nan)
        j = np.arange(1, k + 1)
        for t in range(n):
            nn, el, th, D, fb = st['n'][t], st['el'][t], theta[t], st['D'][t], fees[t]
            if not (np.isfinite(nn) and nn < 2016 and el > 0 and np.isfinite(th) and np.isfinite(fb) and np.isfinite(height[t])):
                continue
            m = 2016 - nn
            tau = m * th
            chg = 1209600 / (el + tau)  # new difficulty / old
            w = np.clip((tau - (j - 1) * 86400) / 86400, 0, 1)  # share of day j before the adjustment
            mid = (j - 0.5) * 86400
            hexp = height[t] + np.where(mid <= tau, mid / th, m + (mid - tau) / 600)
            sub = 50 / 2 ** np.floor(hexp / 210000)
            f[t] = np.log(np.mean((sub + fb) * K / D * (w + (1 - w) / chg)))
        return f

    pace = st['el'] / st['n']
    C = {'M1': path(pace, fpb7), 'M2': path(theta2, fpb7), 'M3': path(theta2, f3)}
    lp = np.log(price_lin)
    ru = R * price_lin
    yu = np.log(ahead_mean(ru, k))
    rules_u = {'last day': np.log(ru), '7-day mean': np.log(rmean(ru, 7)), '14-day mean': np.log(rmean(ru, 14))}
    Cu = {q: v + lp for q, v in C.items()}
    return (y, rules, C), (yu, rules_u, Cu)


def volume_models(vol, gk, dow, h):
    """T5. Log of Coinbase volume tomorrow (h=1) or of the mean of the next 7 days."""
    with np.errstate(divide='ignore', invalid='ignore'):
        lv = np.log(np.where(vol > 0, vol, np.nan))
    y = np.r_[lv[1:], np.nan] if h == 1 else np.log(ahead_mean(np.where(vol > 0, vol, np.nan), h))
    R = {'last day': lv, '7-day mean': np.log(rmean(vol, 7)), '30-day mean': np.log(rmean(vol, 30))}
    if h == 1:
        R['same weekday'] = S(lv).shift(6).to_numpy()
    X1 = np.c_[lv, R['7-day mean'], R['30-day mean']]
    nxt = (dow + 1) % 7
    g = np.maximum(gk, 1e-7)
    X2 = np.c_[X1, np.log(g), np.log(rmean(g, 7))]
    if h == 1:
        X2 = np.c_[X2, np.c_[tuple((nxt == j).astype(float) for j in range(6))]]
    C = {'U1': ols_roll(X1, y, h), 'U2': ols_roll(X2, y, h)}
    return y, R, C
