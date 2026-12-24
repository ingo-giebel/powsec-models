"""Figure: gain against horizon, one panel per target."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import common as c

R = c.read(c.ROOT / "part1.json")
PANELS = [
    ("swing", "Price swing"),
    ("range", "90% range of the return"),
    ("fees", "Total network fees"),
    ("fall A", "Fall of 10% within the horizon"),
    ("fall B", "Fall, threshold grows with the horizon"),
    ("difficulty", "Next difficulty change"),
]
COLORS = {"2016-07 to 2022-12": "#1f5fa8", "2023-01 to 2026-12": "#c8571b"}
LIMITS = {"swing": (-100, 60), "range": (-30, 25), "fees": (-50, 50),
          "fall A": (-25, 30), "fall B": (-45, 35), "difficulty": (-42, 40)}
plt.rcParams.update({"font.size": 9, "font.family": "Helvetica Neue", "svg.fonttype": "none",
                     "axes.spines.top": False, "axes.spines.right": False})
fig, axes = plt.subplots(2, 3, figsize=(11, 6.6))
for ax, (key, title) in zip(axes.flat, PANELS, strict=True):
    low, high = LIMITS[key]
    lead = key == "difficulty"
    ax.axhline(0, color="#444", lw=0.9)
    for i, (period, color) in enumerate(COLORS.items()):
        r = R[key][period]
        steps = (r["lead"] if lead else r)["by_step"]
        x = np.array([float(s) for s in steps])
        x = x + (i - 0.5) * 0.22 if lead else x * (0.965, 1.035)[i]
        g = 100 * np.array([v["gain"] for v in steps.values()])
        ci = 100 * np.array([v["ci95"] for v in steps.values()])
        band = 100 * np.array([v["band95"] for v in steps.values()])
        ax.fill_between(x, band[:, 0], band[:, 1], color=color, alpha=0.11, lw=0)
        ax.vlines(x, ci[:, 0], ci[:, 1], color=color, lw=1.3)
        ax.plot(x, g, color=color, lw=1)
        shown = np.array([v["state"] == "shown" for v in steps.values()])
        ax.plot(x[shown], g[shown], "o", color=color, ms=5.5)
        ax.plot(x[~shown], g[~shown], "o", mfc="white", mec=color, ms=5.5)
        own = r.get("published_one_day_form")
        if own:
            ax.plot(x[0] * 0.88, 100 * own["gain"], "D", color=color, ms=5, mec="black", mew=0.7)
    ax.set_ylim(low, high)
    ax.set_title(title, loc="left", fontweight="bold", fontsize=10)
    if lead:
        ax.set_xticks([1, 3, 5, 7, 9, 11, 13])
        ax.set_xlabel("Days until the adjustment (blocks left / 144)")
    else:
        ax.set_xscale("log")
        ax.set_xticks([1, 2, 3, 5, 7, 14, 30, 60], ["1", "2", "3", "5", "7", "14", "30", "60"])
        ax.minorticks_off()
        ax.set_xlabel("Horizon in days")
for ax in axes[:, 0]:
    ax.set_ylabel("Gain over the best simple rule, %")
handles = [plt.Line2D([], [], color=k, lw=2, label=p.replace(" to ", " to ")) for p, k in COLORS.items()]
grey = "#555"
handles += [
    plt.Line2D([], [], ls="", marker="o", color=grey, label="gain shown"),
    plt.Line2D([], [], ls="", marker="o", mfc="white", mec=grey, label="not shown"),
    plt.Line2D([], [], ls="", marker="D", color=grey, mec="black", label="published one-day form"),
    plt.Line2D([], [], color=grey, lw=1.3, label="95% interval"),
    plt.Rectangle((0, 0), 1, 1, color=grey, alpha=0.2, label="95% band over all horizons"),
]
fig.legend(handles=handles, loc="lower center", ncol=7, frameon=False, fontsize=8.5)
fig.tight_layout(rect=(0, 0.045, 1, 1), h_pad=1.8)
fig.savefig(c.ROOT / "figure-reach.svg")
fig.savefig(c.ROOT / "figure-reach.png", dpi=170)
