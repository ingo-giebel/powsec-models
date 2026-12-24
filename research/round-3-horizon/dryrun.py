"""Dry run of part2.py on known Bitcoin data only, posing as all six coins and Litecoin."""
import json
import common as c, forecast as fc, part2
cb = c.read(c.OLD / "history/coinbase-to-now.json"); bs = c.read(c.OLD / "round2/bitstamp.json")
A = {d: [float(v[k]) for k in ("open","high","low","close")] for d, v in cb.items()}
cm = c.read(c.OLD / "round2/cm.json")
def load(coin, source):
    if source == "coinbase": return A
    if source == "bitstamp": return {d: v for d, v in bs.items() if d >= "2015-07-20"}
    if source == "bitfinex": return {}
    if source == "fees": return cm
    if source == "blocks": return c.read(c.OLD / "history/blkcnt-to-now.json")
    if source == "anchor": return c.read(c.OLD / "history/anchor.json")
    if source == "adjustments": return c.read(c.OLD / "history/adjustments.json")
part2.load = load
if __name__ == "__main__":
    import multiprocessing as mp; mp.set_start_method("fork")
    part2.LTC_SCALE = 1
    part2.main("dryrun.json")
