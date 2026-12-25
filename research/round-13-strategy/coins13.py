"""Round 13: the 390 coins of Round 12 as further series on the US calendar, with the macro inputs. Own inputs and structure as in later12.py."""
import sys; from pathlib import Path; R12 = Path(__file__).resolve().parents[2] / "round12/code"; sys.path.insert(0, str(R12)); import later12 as q; import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    Z = np.load(HERE / "weeks13.npz"); DAYS, WK = pd.DatetimeIndex(Z["days"]), Z["wk"]; M_ = np.load(HERE / "macro13.npy"); P = q.coins(); cal = P.index; RC = P.diff(); names = ["Banks", "Steel", "Autos", "Mach", "BldMt", "Food", "Util", "Drugs", "Hshld"]; J = RC.drop(columns="BTC"); J.columns = names + [f"X{i}" for i in range(J.shape[1] - 9)]; s0 = int(np.flatnonzero(J.notna().sum(axis=1).values >= 20)[0]); WC = np.full((len(cal), 14), np.nan); WC[s0:] = q.wide(J.iloc[s0:], RC["BTC"].fillna(0).iloc[s0:]); neutral = q.scale(2015)[0]; WC[:, 11], WC[:, 12] = neutral[24], neutral[25]
    at = cal.get_indexer(DAYS[WK]); X, Y = np.full((P.shape[1], len(WK), 41), np.nan, "float32"), np.full((P.shape[1], len(WK)), np.nan, "float32")
    for j, c in enumerate(P):
        r = RC[c].dropna(); pos = pd.Series(np.arange(len(r)), r.index); o, y, s = q.own(r), q.outcome(r), r.cumsum().values
        if r.index[-1] < cal[-1]:          # a coin that ended: its open windows end with the prices that existed
            for t in range(max(0, len(r) - 63), len(r) - 1): y[t] = float(s[t + 1:].min() - s[t] <= np.log(.9))
        k = pos.reindex(DAYS[WK]).values; g = np.isfinite(k) & (at >= 0) & (DAYS[WK].year >= 2018); i = k[g].astype(int); X[j, g] = np.c_[o[i], WC[at[g]], M_[WK[g]]]; Y[j, g] = y[i]; X[j, ~np.isfinite(X[j]).all(1)] = np.nan
    use = np.isfinite(X).all(-1).any(1); np.savez(HERE / "coins13.npz", X=X[use], Y=Y[use], names=np.array(list(P))[use]); print("coins", int(use.sum()), "weeks", int(np.isfinite(X).all(-1).any(0).sum()))
