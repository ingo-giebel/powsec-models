"""Checks on the prepared data: do the published Bitstamp figures come out again,
which days are wild, and how long does one daily forecast take?

usage: reproduce.py TAG
"""

import json
import os
import sys
import time

import numpy as np
import torch

import data
import evaluate
import forecast_published as fp
import nets
import train

PUBLISHED = os.path.join(data.ROOT, "../../repository/forecasts/evaluation.json")


def main():
    tag = sys.argv[1]
    coins = data.get(tag)
    coin = coins["btc"]
    out = {}
    with open(PUBLISHED) as source:
        known = json.load(source)
    period = ("2023-01-01", "2026-12-22")
    for target, key, h in (("S1", "volatility 1 d", 1), ("S7", "volatility 7 d", 7), ("Q1", "range 1 d", 1)):
        table = evaluate.opponents(target, coin)
        # The published main test has no 90-day and 365-day averages.
        table = {k: v for k, v in table.items() if k not in ("90-day mean", "365-day mean")}
        days = evaluate.origins(coin, *period, h)
        if target == "Q1":
            ref = known["2023-01 to 2026-12"]["bitstamp"][key]["with_one_year_rules"]
        else:
            ref = known["2023-01 to 2026-12"]["bitstamp"][key]
        mean = {k: float(v[days].mean()) for k, v in table.items()}
        best = min((k for k in mean if k != "model"), key=mean.get)
        out[target] = {
            "cases": [len(days), ref["count"]],
            "best_rule": [best, ref["best_simple_rule"]],
            "gain_percent": [100 * (1 - mean["model"] / mean[best]), ref["error_reduction_percent"]],
        }
    # The published test of the fall refits every seven days; this lane refits daily.
    days = evaluate.origins(coin, *period, 7)
    ref = known["2023-01-01 to 2026-12-22"]["fall 7 d"]
    market = fp.Market(data.load_real()["btc_daily"]) if tag.startswith("real") else None
    out["F7"] = {"cases": [len(days), ref["count"]]}
    table = evaluate.opponents("F7", coin)
    mean = {k: float(v[days].mean()) for k, v in table.items()}
    best = min((k for k in mean if k != "model"), key=mean.get)
    out["F7"]["gain_percent_daily_refit"] = [100 * (1 - mean["model"] / mean[best]), ref["error_reduction_percent"]]
    if market is not None:
        if tag == "real-no2011":
            market = None
    if market is not None:
        risk, event = fp.fall_risk(market, range(500, len(market.days), 7), 7)
        loss = {k: (v - event) ** 2 for k, v in risk.items()}
        mean = {k: float(v[days].mean()) for k, v in loss.items()}
        best = min((k for k in mean if k != "model"), key=mean.get)
        out["F7"]["gain_percent_weekly_refit"] = [100 * (1 - mean["model"] / mean[best]), ref["error_reduction_percent"]]
    out["wild_days"] = {k: v["wild"] for k, v in coins.items()}
    out["daily_file_check"] = coin["daily_file_check"]
    # Time for one daily forecast: published models for the last day, then one pass
    # of ten networks of each kind.
    t0 = time.time()
    n = len(coin["days"])
    off = coin["days"].index(fp.START)
    var, weekday = coin["var"][off:], coin["weekday"][off:]
    ret = np.r_[0, np.diff(coin["close"][off:])]
    last = [len(var) - 1]
    for h in (1, 7):
        swing = fp.volatility(var, ret, weekday, h, last)
    model = np.where(np.isfinite(swing["model"]), swing["model"], var)
    fp.price_range(coin["close"][off:], model, weekday, last)
    out["seconds_published_swing_and_range_models_one_day"] = time.time() - t0
    timing = {}
    for name, config in (("N1", "N1-a"), ("N2", "N2-a")):
        kind, width, dropout, _, channels, window = train.CONFIGS[config]
        for device in ("cpu", "mps"):
            model = nets.Network(kind, 12, width, dropout, channels).to(device).eval()
            static = torch.zeros(1, 10, 12, device=device)
            seq = torch.zeros(1, 10, 30, max(window, 1), device=device) if kind == "tcn" else None
            with torch.no_grad():
                model(static, seq)
                t0 = time.time()
                for _ in range(50):
                    model(static, seq).cpu()
                timing[f"{name} {device}"] = (time.time() - t0) / 50
    out["seconds_one_pass_of_ten_networks"] = timing
    out["days"] = n
    path = os.path.join(data.OUT, f"reproduce-{tag}.json")
    with open(path, "w") as sink:
        json.dump(fp.rounded(out), sink, indent=1)
    print(json.dumps(fp.rounded({k: v for k, v in out.items() if k != "wild_days"}), indent=1))
    print("wild days:", {k: len(v) for k, v in out["wild_days"].items()})


if __name__ == "__main__":
    main()
