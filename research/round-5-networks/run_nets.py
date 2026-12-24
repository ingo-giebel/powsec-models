"""Stage 1: yearly refits of every configuration on one coin (default Bitcoin).
usage: run_nets.py TAG WORKER [name,name,...] [--years=a,b] [--shuffle] [--share=f] [--coin=c] [--E=n] [--variant=v]
WORKER: mps, cpu, or cpuI/N (takes every N-th of the cpu configurations)."""
import os
import sys

os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "2")
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import torch  # noqa: E402

import nets  # noqa: E402
import prep  # noqa: E402
from configs import CONFIGS, MASTER, YEARS  # noqa: E402


def ordinal(day):
    return int(np.datetime64(day).astype("datetime64[D]").astype(np.int64))


def level_extra(c):
    """Recent errors of the running level: surprise of each day against the 30-day mean
    of the days before it (7 lags, means over 7, 30, 90 days, for both outcome series)."""
    u = pd.Series(np.log(c["gk"]) - pd.Series(c["a"]).shift().to_numpy())
    v = pd.Series(np.log(c["rv"]) - pd.Series(c["a_rv"]).shift().to_numpy())
    cols = [u.shift(k) for k in range(7)] + [u.rolling(k, min_periods=int(0.8 * k)).mean() for k in (7, 30, 90)]
    cols += [v.rolling(k, min_periods=int(0.8 * k)).mean() for k in (7, 30, 90)]
    return np.column_stack(cols)


def stat_array(c):
    """Logs of the statistical forecasts the gate may weight: [days, models, heads]."""
    return np.stack([np.column_stack([np.log(c["stat"][tg][k][h]) for tg, h in (("gk", 1), ("gk", 7), ("rv", 1), ("rv", 7))]) for k in prep.GATE], 1)


def year_rows(pack, ok, Y):
    """Training origins before Dec 31 of Y-1 (outcomes complete by that day), forecast
    origins in calendar year Y."""
    cutoff, hi = ordinal(f"{Y - 1}-12-31"), ordinal(f"{Y}-12-31")
    return np.flatnonzero(ok & (pack.ord < cutoff)), np.flatnonzero(ok & (pack.ord > cutoff) & (pack.ord <= hi)), cutoff


def shuffled(coin, rows, cutoff, pack, rng):
    """Control: shuffled AND recentred targets. The surprise of a training day is its outcome
    over its anchor (the 30-day mean, which every network corrects). The surprises are handed
    to other days at random, which removes everything about the day, and then divided by their
    mean, which removes the average surprise (the level). A network trained on these targets
    can learn nothing: its best forecast is the anchor itself. Only outcomes complete by the
    cutoff are used."""
    y = coin["y"].copy()
    for h in range(4):
        u = y[rows, h] / np.exp(coin["anchor"][rows, h])
        k = np.isfinite(u) & (pack.ord[rows] + nets.HOR[h] <= cutoff)
        u2 = u[k][rng.permutation(k.sum())]
        y[rows[k], h] = np.exp(coin["anchor"][rows[k], h]) * u2 / u2.mean()
    return y


def fit_year(coin, name, Y, dev, E=10, share=1.0, shuffle=False, cfg_over=None):
    cfg = dict(CONFIGS[name]) | (cfg_over or {})
    extra = level_extra(coin)
    stat = stat_array(coin) if "stat" in coin else None
    n_stat = 0 if stat is None else stat.shape[1]
    if cfg["kind"] in ("harconv", "image", "flatimg") and "ten" not in coin:
        return None
    if cfg["kind"] == "gate" and stat is None:
        return None
    pack0 = nets.Pack([coin], "cpu", extra, stat)
    need = nets.Net(cfg, 1, 16, nets.scales(pack0, np.arange(400, 800), cfg), extra.shape[1], n_stat).need
    ok = pack0.valid(need, cfg.get("days", 0))
    tr, pr, cutoff = year_rows(pack0, ok, Y)
    if len(pr) == 0 or len(tr) < 300:
        return None
    if share < 1:
        tr = tr[int(len(tr) * (1 - share)):]
    work = coin
    if shuffle:
        work = dict(coin)
        work["y"] = shuffled(coin, tr, cutoff, pack0, np.random.default_rng(MASTER + Y))
    pack = nets.Pack([work], dev, extra, stat)
    watch = tr[int(len(tr) * 0.85):]
    watch = watch[pack.ord[watch] + 7 <= cutoff]
    weight = None
    if "half" in cfg:
        weight = 0.5 ** ((pack.ord[tr].max() - pack.ord[tr]) / cfg["half"])
    seed = MASTER + 1000 * Y + list(CONFIGS).index(name)
    r = nets.two_stage(cfg, pack, tr, watch, pr, cutoff, seed, E, weight, extra.shape[1], n_stat)
    r["days"] = pack.day[pr]
    r["extra_out"] = {}
    m = r["model"]
    if cfg["kind"] == "gate":
        m.eval()
        with torch.no_grad():
            m(pack.batch(torch.tensor(pr, device=dev)[None].expand(E, -1), m.need, 10**9))
            r["extra_out"]["gate_w"] = m.last_w.mean(0).cpu().numpy()
    if cfg["kind"] == "harconv" and not cfg.get("untrained"):
        r["extra_out"] = {"theta": m.theta.detach().cpu().numpy(), "u7": torch.softmax(m.u7, -1).detach().cpu().numpy(),
                          "u30": torch.softmax(m.u30, -1).detach().cpu().numpy()}
    return r


def main():
    tag, worker = sys.argv[1], sys.argv[2]
    names = sys.argv[3].split(",") if len(sys.argv) > 3 and not sys.argv[3].startswith("--") else None
    opt = {a.split("=")[0][2:]: (a.split("=")[1] if "=" in a else True) for a in sys.argv[3:] if a.startswith("--")}
    years = [int(y) for y in opt["years"].split(",")] if "years" in opt else YEARS
    E, coin_name, share = int(opt.get("E", 0)), opt.get("coin", "btc"), float(opt.get("share", 1.0))
    out_dir = os.path.join(prep.OUT, tag + (f"#{opt['variant']}" if "variant" in opt else ""))
    os.makedirs(out_dir, exist_ok=True)
    coin = prep.get(tag)[coin_name]
    dev = "mps" if worker.startswith("mps") else "cpu"
    if dev == "cpu":
        torch.set_num_threads(2)
    mine = [k for k, v in CONFIGS.items() if (k in names if names else v["dev"] == dev)]
    if "/" in worker:
        i, n = map(int, worker[3:].split("/"))
        mine = [k for j, k in enumerate(mine) if j % n == i]
    for name in mine:
        for Y in years:
            path = os.path.join(out_dir, f"{name}@{Y}{'' if coin_name == 'btc' else '@' + coin_name}.npz")
            if os.path.exists(path):
                continue
            r = fit_year(coin, name, Y, dev, E or CONFIGS[name].get("E", 10), share, "shuffle" in opt)
            if r is None:
                continue
            np.savez_compressed(path, logf=r["logf"], days=r["days"], epochs=r["epochs"], watch=r["watch"], seconds=r["seconds"],
                                parameters=r["parameters"], train_rows=r["train_rows"], **r["extra_out"])
            print(f"{name} {Y} rows {r['train_rows']} pred {len(r['days'])} params {r['parameters']} epochs {r['epochs'].mean(0).round(1)} "
                  f"watch {r['watch'].mean(0).round(4)} {r['seconds']:.1f}s", flush=True)
    print("WORKER DONE", worker, flush=True)


if __name__ == "__main__":
    main()
