"""Controls and explanations that need extra fits (run after the deciding run).
usage: post.py TAG shuffle|curve|coins [procedure procedure]
  shuffle: scores out/TAG#shuffle (networks trained on shuffled and recentred targets)
  curve:   scores out/TAG#share25 and out/TAG#share50 against the full fits
  coins:   scores the frozen procedures on the five other coins (fits in out/TAG, files *@coin.npz)
"""
import json
import os
import sys

import numpy as np

import combine
import prep
from combine import HEADS, HOR, TG, qlike

SHUFFLE = ("gru-16", "patch-60", "harconv-4", "mlp-32", "img-s", "level-32")
CURVE = ("gru-16", "harconv-4", "mlp-32", "level-32", "img-s")


def variant_scores(tag, variant, names, opponents, periods=("A", "B", "A+B")):
    c = prep.get(tag)["btc"]
    n, di = len(c["days"]), {d: i for i, d in enumerate(c["days"])}
    out = {}
    for name in names:
        lf, info = combine.members(tag + (f"#{variant}" if variant else ""), name, n, di)
        if lf is None:
            continue
        f = np.exp(lf).mean(1)
        out[name] = {"epochs_mean": float(np.mean([i["epochs"] for i in info])), "zero_epoch_share": float(np.mean([i["zero_epoch_share"] for i in info]))}
        for k, h in enumerate(HEADS):
            y, hor = c["y"][:, k], HOR[h]
            S = combine.sets(c, hor)
            if not np.isfinite(f[S["A+B"], k]).all():
                out[name][h] = "forecasts missing"
                continue
            out[name][h] = {}
            for o in opponents:
                v = combine.versus(qlike(y, c["stat"][TG[h]][o][hor]), qlike(y, f[:, k]), S, hor)
                out[name][h][o] = {"gain": v["gain"], "p": v["p"]}
    return out


def shuffle(tag):
    res = variant_scores(tag, "shuffle", SHUFFLE, ("rule: 30-day mean", "published formula"))
    worst = min((res[n][h][o]["p"], n, h, o) for n in res for h in HEADS if isinstance(res[n][h], dict) for o in res[n][h])
    res["_smallest_raw_p"] = {"p": worst[0], "network": worst[1], "head": worst[2], "against": worst[3]}
    res["_passed"] = bool(worst[0] >= 0.05)
    return res


def curve(tag):
    out = {}
    for share, variant in ((25, "share25"), (50, "share50"), (100, "")):
        out[share] = variant_scores(tag, variant, CURVE, ("published formula",))
    return out


def coins(tag, procedures):
    out = {}
    for coin in prep.OTHERS:
        c, F, Y, info, mem, choice = combine.build_forecasts(tag, coin, configs=["gru-16", "patch-60", "mlp-32", "level-32", "gate-16", "ols"])
        out[coin] = {"first_day": c["days"][0]}
        for h in HEADS[:2]:
            f, y, hor = F[h], Y[h], HOR[h]
            S = combine.sets(c, hor)
            rules = [k for k in f if k.startswith("rule: ")]
            need = procedures + ["published formula", "stat average (9)", "HAR two regimes", "Average of eight"] + rules
            fin = np.isfinite(np.column_stack([f[k] for k in need])).all(1) & np.isfinite(y)
            S = {k: v[fin[v]] for k, v in S.items()}
            L = {k: qlike(y, f[k]) for k in need}
            best = min(rules, key=lambda k: L[k][S["A+B"]].mean())
            out[coin][h] = {"cases": {k: int(len(v)) for k, v in S.items()}, "first_origin": c["days"][S["A+B"][0]], "best_rule": best}
            for p in procedures:
                r = {}
                for o in ("published formula", best, "stat average (9)", "HAR two regimes", "Average of eight"):
                    d = (L[o] - L[p])[S["A+B"]]
                    r["best rule" if o == best else o] = {"gain": {k: combine.gain(L[o], L[p], v) for k, v in S.items() if len(v)}, "p": combine.p_one_sided(d, hor)[0]}
                out[coin][h][p] = r
    return out


if __name__ == "__main__":
    tag, what = sys.argv[1], sys.argv[2]
    res = {"shuffle": shuffle, "curve": curve}[what](tag) if what != "coins" else coins(tag, sys.argv[3:])
    path = os.path.join(prep.OUT, tag, f"post-{what}.json")
    with open(path, "w") as fh:
        json.dump(combine.clean(res), fh, indent=1)
    print(json.dumps(combine.clean(res), indent=1)[:6000])
