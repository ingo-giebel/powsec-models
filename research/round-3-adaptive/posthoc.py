"""Follow-up checks written AFTER the first run was seen. They never change the verdict.

1. Pooled test on 2023-2026 only, for Bitcoin and coins (no overlap with the choice years).
2. Pooled test with each calendar year of origins left out of the scores.
3. Other block lengths of the bootstrap.
"""

import json

import numpy as np

import adaptive as ad
import run


def pooled_parts(target, model, rule, groups):
    return [
        [(s.ordinal[d], s.result[target]["loss"][rule][d], s.result[target]["loss"][model][d]) for s, d in g]
        for g in groups
    ]


def worst(target, model, groups, block=None):
    gains, ps = [], []
    for rule in ad.VERDICT[target]:
        g, _, p, u = run.pooled(pooled_parts(target, model, rule, groups), run.HORIZON[target])
        gains.append(100 * g)
        ps.append(run.bootstrap(g, u, block) if block else p)
    return min(gains), max(ps)


def main():
    first = json.loads((run.HERE / "results.json").read_text())
    s = {k: run.Series(v) for k, v in run.real_candles().items()}
    out = {}
    tests = {"from 2023": {}, "blocks 14": {}, "blocks 56": {}, "blocks 90": {}}
    tests |= {f"without {y}": {} for y in range(2017, 2027)}
    for t, h in run.HORIZON.items():
        chosen = first[t]["chosen"]
        btc = s["BTC bitstamp" if t == "S" else "BTC coinbase"]
        test = [(btc, btc.origins(*run.TEST, h))]
        coins = [(s[k], s[k].origins(None, run.TEST[1], h)) for k in ("ETH", "LTC")]
        late = [(s[k], s[k].origins(*run.TEST, h)) for k in ("ETH", "LTC")]
        tests["from 2023"][t] = worst(t, chosen, [test, late])
        for b in (14, 56, 90):
            tests[f"blocks {b}"][t] = worst(t, chosen, [test, coins], b)
        for y in range(2017, 2027):
            def cut(g):
                return [(x, np.array([i for i in d if x.days[i][:4] != str(y)])) for x, d in g]
            tests[f"without {y}"][t] = worst(t, chosen, [cut(test), cut(coins)])
    for name, row in tests.items():
        adjusted = run.holm({t: p for t, (_, p) in row.items()})
        out[name] = {t: {"gain_percent": g, "p": p, "holm_p": adjusted[t]} for t, (g, p) in row.items()}
        print(name, {t: (round(v["gain_percent"], 2), round(v["p"], 4), round(v["holm_p"], 4)) for t, v in out[name].items()})
    present = {t: first[t]["comparison"]["pooled"]["present"] for t in run.HORIZON}
    adjusted = run.holm({t: v["p"] for t, v in present.items()})
    out["present model, same pooled test"] = {
        t: {"gain_percent": v["gain_percent"], "p": v["p"], "holm_p": adjusted[t]} for t, v in present.items()
    }
    print("present", {t: (round(v["gain_percent"], 2), round(v["holm_p"], 4)) for t, v in out["present model, same pooled test"].items()})
    print("first scored origin", {k: s[k].days[run.WARM] for k in ("ETH", "LTC")})
    (run.HERE / "posthoc.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
