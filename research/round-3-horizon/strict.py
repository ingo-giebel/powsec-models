"""Amendment A2: probability and range targets against the rules with one-year memory."""
import sys, warnings
from concurrent.futures import ProcessPoolExecutor
import common as c, part2
from fetch import COINS
warnings.filterwarnings("ignore")
SPLIT = "2023-01-01"
TARGETS = ("range 1 d", "move 4% 1 d", "fall 10% 7 d")

def views(table, h, strict):
    out = {}
    for name, t in (("registered", part2.published(table)), ("with_one_year_rules", table)):
        r = {"all": t, "before 2023": t[t.index < SPLIT], "since 2023": t[t.index >= SPLIT]}
        out[name] = {k: part2.judge(v, h, strict=strict) for k, v in r.items()}
    return out

if __name__ == "__main__":
    base = c.read(c.ROOT / sys.argv[1])
    with ProcessPoolExecutor(6) as pool:
        tasks = list(pool.map(part2.coin_scores, [(k, s, a, True, True) for k, (s, a) in COINS.items()]))
    btc = part2.btc_scores()
    out, p = {}, {k: v["p"] for k, v in base["claims"].items()}
    for target in TARGETS:
        h = part2.HORIZON[target]
        full = {k: s[target][0] for k, s, _ in tasks}
        b = btc[target][0]
        out[target] = {"pooled": views(part2.pool(full), h, True),
                       "coins": {k: views(t, h, False) for k, t in full.items()},
                       "bitcoin": views(b[b.index >= "2016-07-01"], h, False)}
        p[target] = out[target]["pooled"]["with_one_year_rules"]["all"]["p"]
        for who, v in [("pooled", out[target]["pooled"]), *out[target]["coins"].items(), ("BTC", out[target]["bitcoin"])]:
            print(target, f"{who:7}", " | ".join(f"{n[:10]} {q}: {x['gain_percent']:5.1f}% p {x.get('p', x['p_newey_west']):.2g}" for n, w in v.items() for q, x in w.items()))
    adjusted = c.holm(list(p.values()))
    out["holm_over_8_with_stricter_rules"] = dict(zip(p, adjusted, strict=True))
    print(out["holm_over_8_with_stricter_rules"])
    c.dump(sys.argv[2], out)
