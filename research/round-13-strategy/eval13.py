"""Round 13: detection, position sizes and protection. Functions of the first program, which follow test12.py; unchanged except that scores come from val13."""
from val13 import *
COST = 0.0005
auc_fast = lambda s, y: auc(s, y)


def detect_bootstrap(A: np.ndarray, y: np.ndarray, years: np.ndarray, names: list[str], reps: int = 2000) -> dict:
    B = 4000
    q = np.column_stack([pd.qcut(pd.Series(a), B, labels=False, duplicates="drop").values for a in A.T])
    bl, bi = np.unique(years, return_inverse=True)
    K_, m = len(bl), A.shape[1]
    P_, N_ = np.zeros((m, K_, B)), np.zeros((m, K_, B))
    for j in range(m):
        np.add.at(P_[j], (bi, q[:, j]), y)
        np.add.at(N_[j], (bi, q[:, j]), 1.0 - y)

    def au(w: np.ndarray) -> np.ndarray:
        a = np.einsum("k,mkb->mb", w, P_)
        b = np.einsum("k,mkb->mb", w, N_)
        return (a * (np.cumsum(b, 1) - b / 2.0)).sum(1) / (a.sum(1) * b.sum(1))

    rng = np.random.default_rng(13)
    S = np.array([au(np.bincount(rng.integers(0, K_, K_), minlength=K_).astype(float)) for _ in range(reps)])
    own = np.array([auc_fast(a, y) for a in A.T])
    out = {
        k: {
            "auc": float(own[j]),
            "ci95": [float(np.quantile(S[:, j], 0.025)), float(np.quantile(S[:, j], 0.975))],
            "p_chance": float((1 + (S[:, j] <= 0.5).sum()) / (reps + 1)),
        }
        for j, k in enumerate(names)
    }
    for j, k in enumerate(names[1:], 1):
        d = S[:, j] - S[:, 0]
        # Two-sided and one-sided p against SWING (names[0])
        p_one = float((1 + (d <= 0).sum()) / (reps + 1))
        p_two = float(min(1.0, 2.0 * min((1 + (d <= 0).sum()) / (reps + 1), (1 + (d >= 0).sum()) / (reps + 1))))
        out[k].update(
            {
                "gain_over_swing": float(own[j] - own[0]),
                "gain_ci95": [float(np.quantile(d, 0.025)), float(np.quantile(d, 0.975))],
                "p_one_sided": p_one,
                "p_two_sided": p_two,
            }
        )
    return out


def share_rule(ratio: np.ndarray, band: float = 0.2) -> np.ndarray:
    q = np.empty(len(ratio))
    cur = None
    for t, x in enumerate(np.minimum(1.0, ratio)):
        if cur is None:
            cur = 1.0 if not np.isfinite(x) else float(x)
        elif np.isfinite(x) and abs(float(x) - cur) >= band - 1e-9:
            cur = float(x)
        q[t] = cur
    return q


def growth_daily(W: np.ndarray, R_: np.ndarray, bill: np.ndarray, act: np.ndarray, cost: float) -> np.ndarray:
    ch = np.abs(np.diff(W, axis=0, prepend=W[:1]))
    ch[1:] *= act[:-1]
    return np.where(act, np.log1p(W * np.expm1(R_) + (1.0 - W) * np.expm1(bill)[:, None]) - ch * cost, 0.0)


def dd_and_end(G: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    c = np.vstack([np.zeros((1, G.shape[1])), np.cumsum(G, 0)])
    return (c - np.maximum.accumulate(c, 0)).min(0), c[-1]


def holm(pvals: list[float]) -> list[float]:
    p = np.asarray(pvals, dtype=float)
    o = np.argsort(p)
    adj = np.empty(len(p))
    m = 0.0
    for i, j in enumerate(o):
        m = max(m, min(1.0, (len(p) - i) * p[j]))
        adj[j] = m
    return adj.tolist()


def eval_protection(W_mat: np.ndarray, R_: np.ndarray, bill: np.ndarray, act: np.ndarray, lo: int = 63, step: int = 5) -> dict:
    W = np.where(act, W_mat, 1.0)
    f, g = dd_and_end(growth_daily(W, R_, bill, act, COST))
    mean_w = np.where(act, W, 0.0).sum(0) / np.maximum(1, act.sum(0))
    fc, gc = dd_and_end(growth_daily(np.where(act, mean_w[None], 1.0), R_, bill, act, 0.0))
    f1, g1 = dd_and_end(growth_daily(np.ones_like(W), R_, bill, act, 0.0))

    first = act.argmax(0)
    L_ = act.sum(0)
    min_len = int(L_.min())
    max_len = int(L_.max())
    offs_all = np.arange(0, max(1, max_len - 2 * lo), step)
    offs_common = np.arange(0, max(1, min_len - 2 * lo), step)
    pos = np.clip(np.arange(len(W))[:, None] - first, 0, L_ - 1)
    cols = np.arange(W.shape[1])[None]

    def shift_scores(offs: np.ndarray) -> np.ndarray:
        res = []
        for o in offs:
            W_sh = np.where(act, W[first + (pos - lo - o % np.maximum(1, L_ - 2 * lo)) % L_, cols], 1.0)
            fs, gs = dd_and_end(growth_daily(W_sh, R_, bill, act, COST))
            res.append((float(fs.mean()), float(gs.mean())))
        return np.array(res)

    S_all = shift_scores(offs_all)
    S_com = shift_scores(offs_common)
    pval = lambda s, obs: float((1 + (s >= obs - 1e-12).sum()) / (len(s) + 1))

    return {
        "series": int(W.shape[1]),
        "mean_share": float(mean_w.mean()),
        "max_fall_pct": float(np.expm1(f.mean())),
        "max_fall_held_pct": float(np.expm1(f1.mean())),
        "max_fall_constant_pct": float(np.expm1(fc.mean())),
        "max_fall_shifted_pct": float(np.expm1(S_all[:, 0].mean())),
        "p_fall_primary": pval(S_all[:, 0], float(f.mean())),
        "p_fall_common_shifts": pval(S_com[:, 0], float(f.mean())),
        "n_shifts_primary": int(len(S_all)),
        "n_shifts_common": int(len(S_com)),
        "log_growth": float(g.mean()),
        "log_growth_held": float(g1.mean()),
        "log_growth_constant": float(gc.mean()),
        "growth_beats_or_equals_constant": bool(float(g.mean()) >= float(gc.mean())),
        "mean_trades": float(((np.abs(np.diff(W, axis=0)) > 1e-9) & act[:-1] & act[1:]).sum(0).mean()),
    }
