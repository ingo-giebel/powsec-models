"""Summaries and plotting inputs. Does not fit, rank or change any learner."""

from collections import Counter
import json
from data15 import HERE, MODELS, NEW, digest, options, read, save


def summarize(rows):
    out = {}
    for key in (
        "allocated_parameters",
        "input_edges",
        "active_parameters",
        "width",
        "modules",
        "trace_norm",
        "alpha_norm",
        "delta_norm",
    ):
        if key in rows[0]:
            v = [x[key] for x in rows]
            out[key] = dict(min=min(v), max=max(v), mean=sum(v) / len(v))
    if "dominant" in rows[0]:
        out["dominant"] = dict(Counter(y for x in rows for y in x["dominant"]))
    if "history" in rows[0]:
        events = [y for x in rows for y in x["history"]]
        out["events"] = {
            k: sum(y[k] for y in events)
            for k in ("pruned", "reset", "split", "edges_cut")
            if k in events[0]
        }
        if "modules" in rows[0]:
            out["events"]["split"] = sum(y["destination"] is not None for y in events)
    return out


def graphs(a):
    import data12 as d

    names = d.OWN + ["BTC: " + k for k in d.OWN]
    names.insert(23, "six: log 21-day dispersion")
    result = dict(
        features=dict(equity=d.OWN + d.WIDE, crypto=names),
        edges="[input, hidden, signed effective weight], zero-based, four strongest edges at six largest input hubs. Dynamic edges: first decision in first batch. Norms and routing: first 1024 series-major decisions. Members in seed order.",
        refits={},
        last={},
    )
    for stage in ("val", "test", "crypto"):
        data = json.loads((a.work / f"{stage}-info.json").read_text())
        result["refits"][stage] = {}
        for year, models in data.items():
            for k in NEW:
                for x in models[k]:
                    if k == "MODULAR_SPLIT":
                        x["active_parameters"] = 202 * x["modules"]
                    if k == "MORPHACT":
                        x["inference_parameters"] = x["input_edges"] + 16 + 80 + 17
            result["refits"][stage][year] = {k: summarize(models[k]) for k in NEW}
        if stage != "val":
            result["last"][stage] = {k: data[max(data)][k] for k in NEW}
    save(HERE / "info15-structures.json", result)


def report():
    v, e, c, t = [read(f"{k}15.json") for k in ("val", "test", "crypto", "controls")]
    candidate = v["candidate"]
    lines = [
        "ROUND 15 | historical replay | selected " + candidate,
        "Primary family (one-sided; protection also needs nonnegative growth difference)",
    ]
    for key, row in t["primary"].items():
        lines.append(
            f"{key:22} p={row['raw']:.6f} Holm={row['holm']:.6f} gate={row['gate']} pass={row['passed']}"
        )
    for key, data in [
        ("US validation", v),
        ("Equities", e["detection"]),
        ("World", e["world"]),
        ("Six coins", c["six"]),
        ("Transfer", c["transfer"]),
        ("Transfer: delisted", c["delisted"]),
    ]:
        lines.extend(
            [
                "",
                f"{key}: {data['cases']:,} cases, event rate {data['rate']:.3%}",
                "Model             AUC    bits lost   bits saved vs SWING   raw p (AUC gain)",
            ]
        )
        for k, r in data["models"].items():
            p = f"{r['p_gain']:.5f}" if "p_gain" in r else "-"
            lines.append(
                f"{k:16} {r['auc']:.4f}   {r['bits']:.5f}       {r['gain_bits']:+.5f}              {p}"
            )
    for key, rows in [
        ("Equities", e["protection"]),
        ("World", e["world_protection"]),
        ("BTC, mean over delays 0-5", c["overlay"]),
    ]:
        lines.extend(
            [
                "",
                key
                + " | C: matched constant share | p: unadjusted timing | USD: mean end balance",
                "Model           growth   C growth   fall    C fall   p(fall) p(growth)   USD",
            ]
        )
        for k, r in rows.items():
            lines.append(
                f"{k:16} {r['growth']:6.3f}   {r['growth_constant']:6.3f} {r['fall']:8.2%} {r['fall_constant']:8.2%}   {r['p_fall']:.4f}  {r['p_growth']:.4f}   {r.get('end', 0):,.0f}".removesuffix(
                    "   0"
                )
            )
    lines.extend(
        ["", "World peaks | last available risk / training frequency for " + candidate]
    )
    lines.extend(
        f"{x['high']}  {x['models'][candidate]['at_high']:.4f}   sessions until -10%: {x['sessions_to_10']}"
        for x in e["peaks"]
    )
    lines.extend(["", f"Prefix within tolerance: {t['prefix_passed']}"])
    for k, row in t["shuffled"].items():
        r = row["auc"].values()
        lines.append(f"{k} shuffled AUC range: {min(r):.5f} to {max(r):.5f}")
    (HERE / "test15.txt").write_text("\n".join(lines) + "\n")


def provenance(a):
    import torch, numpy, pandas, scipy, platform

    files = [
        *sorted((a.data_dir / "round12/data").glob("x_*/*")),
        a.data_dir / "round11/data/coins.json",
        *[a.data_dir / f"round12/forecasts12-{k}.pkl" for k in ("val", "test")],
    ]
    save(
        HERE / "inputs15.json",
        dict(
            cpu=platform.machine(),
            python=platform.python_version(),
            libraries={
                m.__name__: m.__version__ for m in (torch, numpy, pandas, scipy)
            },
            sha256={
                str(f.relative_to(a.data_dir)): digest(f) for f in files if f.is_file()
            },
        ),
    )


if __name__ == "__main__" and (args := options()):
    graphs(args)
    report()
    provenance(args)
