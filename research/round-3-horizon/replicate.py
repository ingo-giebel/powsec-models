"""Check before any new data: the pipeline reproduces the published Bitcoin numbers."""

import numpy as np

import common as c
import forecast as fc
import part1

PUBLISHED = c.read(
    c.ROOT.parents[1] / "repository/forecasts/evaluation.json"
)


class World:
    pass


def main():
    cb = c.btc_coinbase()
    world = World()
    world.long, world.fees, world.count = c.btc_bitstamp()
    epochs, closes = c.btc_blocks()
    got = {
        "market": fc.evaluate_market(cb, "2016-07-01", "2022-12-31"),
        "network": fc.evaluate_network(world, "2019-01-01", c.LAST),
        "difficulty": fc.evaluate_difficulty(epochs, closes, 207, 380, ""),
    }
    old = PUBLISHED["2016-07 to 2022-12"]
    want = {
        "market": old["coinbase"],
        "network": PUBLISHED["2019-01-01 to 2026-12-22"],
        "difficulty": old["difficulty"],
    }
    for part, values in got.items():
        rows = {"": values} if part == "difficulty" else values
        for name, v in rows.items():
            w = want[part] if part == "difficulty" else want[part][name]
            print(
                f"{part:10} {name:15} gain {v['error_reduction_percent']:8.4f} published "
                f"{w['error_reduction_percent']:8.4f}  p {v['p_value']:.4g} / {w['p_value']:.4g}"
                f"  n {v['count']} / {w['count']}"
            )
    # The generalized seven-day forms equal the published seven-day models.
    warm = range(120, len(cb.days))
    a = part1.swing(cb.var, cb.ret, 7)["model"]
    b = cb.volatility(7, warm)["model"]
    print("swing form, largest difference", np.nanmax(np.abs(a / b - 1)))
    a = part1.fees_form(world.fees, 7)["model"]
    b = fc.fee_forecasts(
        world.long, world.fees, world.count, 7, range(500, len(world.fees))
    )["model"]
    print("fee form", np.nanmax(np.abs(a - b)))
    a = part1.fall(world.long, 7, 0.10)[0]["model"]
    b = fc.fall_risk(world.long, range(500, len(world.fees), 7), 7)[0]["model"]
    print("fall form", np.nanmax(np.abs(a - b)))


if __name__ == "__main__":
    main()
