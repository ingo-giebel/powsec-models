"""Draw one vector plate per method and a two-up reading copy."""

from pathlib import Path
import textwrap, json, sys
import xml.etree.ElementTree as ET
import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.backends.backend_pdf import PdfPages

mpl.rcParams.update(
    {
        "svg.hashsalt": "nn-atlas",
        "pdf.fonttype": 42,
        "font.family": "DejaVu Sans",
        "text.parse_math": False,
    }
)
root = Path(__file__).resolve().parents[2] / "research"
root15 = root / "round-15-selfmod"
root17 = root / "round-17-policy"
lock = root / "round-16-tdnn" / "val16.json"
val = json.loads(lock.read_text())
out = Path(sys.argv[1])
out.mkdir(exist_ok=True)
equity = json.loads((root15 / "test15.json").read_text())["detection"]["models"]
coin = json.loads((root15 / "crypto15.json").read_text())["six"]["models"]
policies = json.loads((root17 / "test17.json").read_text())["strategies"]
test = json.loads(lock.with_name("test16.json").read_text())
metrics = test["metrics"]
ctrl = json.loads(lock.with_name("controls16.json").read_text())
assert test["locked_windows_per_architecture"] == val["locked_windows_per_architecture"]
assert test["hypothesis_tests"]["primary_passed_count"] == 0
navy = "#142F48"
blue = "#24639A"
green = "#006C65"
rust = "#B44723"
grey = "#496174"
pale = "#E9F4F2"
light = "#EAF0F5"
white = "#FFFFFF"
cards = [
    s.split("|")
    for s in Path(__file__).with_name("atlas-cards.txt").read_text().splitlines()
]
assert len({c[1] for c in cards}) == len(cards)
meta = {
    "CreationDate": None,
    "ModDate": None,
    "Title": "How the networks worked | Historical comparisons · Draft",
}


def draw(ax, i):
    rd, title, shape, x1, x2, x3, body, *values = cards[i]
    key = values[0]
    ax.set(xlim=(0, 468), ylim=(0, 265))
    ax.axis("off")
    artists = []

    def txt(x, y, t, z=9, c=navy, b=False, a="left", size=450):
        art = ax.text(
            x,
            y,
            t,
            ha=a,
            va="center",
            color=c,
            fontsize=z,
            fontweight="bold" if b else "normal",
            linespacing=1.35,
        )
        artists.append((art, size))
        return art

    def line(x, y, x2, y2, c=blue, w=1.3, ls="-"):
        ax.plot([x, x2], [y, y2], color=c, linewidth=w, solid_capstyle="round", ls=ls)

    def box(x, y, w, h, c):
        ax.add_patch(
            FancyBboxPatch(
                (x, y),
                w,
                h,
                boxstyle="round,pad=0,rounding_size=4",
                facecolor=c,
                edgecolor="none",
            )
        )

    def dot(x, y, c=green, r=3):
        ax.plot(x, y, "o", color=c, markersize=2 * r, markeredgewidth=0)

    txt(8, 251, f"FIELD GUIDE    /    {i + 1:02}     •     ROUND {rd}", 8, green, True)
    txt(
        460,
        251,
        "HISTORICAL REPLAY"
        if rd != "16"
        else "CONTROL FAILED"
        if key == "SEQ2SEQ_WINDOW_TDNN"
        else "HISTORICAL TEST",
        8,
        grey,
        True,
        "right",
    )
    line(8, 241, 460, 241, green, 0.9)
    txt(8, 224, title, 15, navy, True)
    for j, (xx, caption) in enumerate(
        zip(
            [8, 167, 326],
            [
                x1,
                x2,
                {
                    "5": "1 and 7 days",
                    "7": "Nine runs",
                    "12": "Gain vs baseline",
                    "15": "Equity / coins",
                    "16": "7 / 14 / 30 days",
                    "17": "Delay 0 to 5",
                }[rd],
            ],
        )
    ):
        box(xx, 152, 134, 55, [light, pale, light][j])
        txt(xx + 67, 163, caption, 8.5, navy, True, "center", 130)
        if j < 2:
            ax.annotate(
                "",
                xy=(xx + 157, 179),
                xytext=(xx + 136, 179),
                arrowprops={"arrowstyle": "->", "color": grey, "lw": 1.4},
            )
    for j, h in enumerate([8, 15, 6, 10, 19, 14, 9, 16, 5, 7, 12, 20]):
        x = 36 + j * 7
        line(x, 178, x, 178 + h, blue if j < 9 else green, 3.8)
    centers = {
        "fan": [[180, 188, 196], [188], [188]],
        "chain": [[187], [187], [187]],
        "grid": [[180, 188, 196], [178, 185, 192, 199], [183, 193]],
        "skip": [[181], [181], [181]],
        "cut": [[180, 188, 196], [182, 194], [182, 194]],
        "split": [[188], [181, 195], [177, 185, 193, 201]],
        "graph": [[184, 197], [179, 191], [184, 197]],
    }[shape]
    for j in [0, 1]:
        for k, y in enumerate(centers[j]):
            for m, yy in enumerate(centers[j + 1]):
                if shape == "split" and j == 1 and k != m // 2:
                    continue
                if shape == "cut" and k != m:
                    line(195 + 39 * j, y, 234 + 39 * j, yy, rust, 0.8, ":")
                    continue
                line(195 + 39 * j, y, 234 + 39 * j, yy, green, 0.85)
    if shape == "skip":
        ax.plot([195, 206, 262, 273], [181, 197, 197, 181], lw=1.4, color=blue)
    if shape == "chain":
        ax.annotate(
            "",
            xy=(197, 190),
            xytext=(270, 190),
            arrowprops={
                "arrowstyle": "->",
                "color": blue,
                "connectionstyle": "arc3,rad=.28",
            },
        )
    if shape == "graph":
        line(195, 184, 195, 197)
        line(273, 184, 273, 197)
        line(234, 179, 234, 191)
    for j, ys in enumerate(centers):
        for y in ys:
            dot(195 + 39 * j, y, green if j == 1 else navy, 2.4)
    if rd == "17":
        path = policies[key]["later"]
        vmax = max(max(path), policies["Always Bitcoin"]["final"]) * 1.10
        base = policies["Always Bitcoin"]["final"] / vmax * 24 + 176
        line(346, base, 439, base, rust, 0.9, ":")
        for j, value in enumerate(path):
            line(353 + j * 16, 176, 353 + j * 16, 176 + 24 * value / vmax, green, 6)
    elif rd == "16":
        for j, h in enumerate(["H7", "H14", "H30"]):
            results = metrics["q1"][h]["1p5_sigma"]["models"]
            yy = 197 - 9 * j
            line(349, yy, 437, yy, "#CEDFE5", 2)
            dot(349 + 88 * results[key]["auc"], yy, green, 2.4)
            xx = 349 + 88 * results["HAR_LINEAR"]["auc"]
            line(xx, yy - 3, xx, yy + 3, rust, 1.3)
    elif rd == "15":
        for j, metric in enumerate([equity, coin]):
            y = 195 - 12 * j
            line(349, y, 437, y, "#CEDFE5", 3)
            dot(349 + 88 * metric[key]["auc"], y, green, 3)
            xx = 349 + 88 * metric["SWING"]["auc"]
            line(xx, y - 4, xx, y + 4, rust, 1.3)
    elif rd == "7":
        for j in range(9):
            dot(351 + j * 10, 188, green if j < int(values[1]) else "#B8C8D6", 3.3)
    else:
        for j, num in enumerate(values):
            y = 195 - 12 * j
            delta = float(num.replace("−", "-"))
            width = delta * (4.4 if rd == "5" else (1550 if not j else 75))
            line(393, y, 393 + width, y, green if delta >= 0 else rust, 4)
        line(393, 178, 393, 200, navy, 1)
    txt(
        8,
        141,
        x3
        + "   •   "
        + {
            "5": "Right: error reduction at 1 and 7 days, centered on zero.",
            "7": "Right: one dot per run. Green means the network beat the rhythm.",
            "12": "Right: AUC and growth changes. Sign only; the two scales differ.",
            "15": "Right: AUC (0–1). Green: network. Red: volatility.",
            "16": "Swing AUC by horizon (0–1). Green: network. Red: linear.",
            "17": "Right: wealth at delays 0–5, scaled per panel. Dotted: Bitcoin.",
        }[rd],
        7.6,
        grey,
    )
    txt(8, 116, textwrap.fill(body, 90), 8.8, navy, size=452)
    box(8, 22, 452, 70, "#F1F5F8")
    if rd == "5":
        labels = ["1 DAY", "7 DAYS"]
        nums = [v + "%" for v in values]
        note = "Error reduction vs published model · positive is better"
        src = "R5 networks · Tables 1–2 • best size per horizon where applicable"
    elif rd == "7":
        labels = ["MEAN END VALUE", "RUNS ABOVE RHYTHM"]
        nums = ["$" + key + "m", values[1] + " / 9"]
        note = "Rhythm: $2.77m · $100k start · mean across 0–5 sessions of delay"
        src = "Strategy designs table · 2020–2026 • average policy and individual runs differ"
    elif rd == "12":
        labels = ["AUC VS SWING", "GROWTH VS FIXED SHARE"]
        nums = [key, values[1] + " pp / yr"]
        note = "Higher is better in both columns · different comparators"
        src = "Equity model table · 1990–2026 • descriptive differences, not proof of skill"
    elif rd == "15":
        labels = ["EQUITY AUC", "SIX-COIN AUC"]
        nums = [f"{m[key]['auc']:.4f}" for m in [equity, coin]]
        note = "Volatility benchmark: 0.6683 and 0.5054 · chance ranking: 0.5000"
        src = "R15 detection and six-coin panels · only Modular Split was selected"
    elif rd == "16":
        w = val["locked_windows_per_architecture"][key]
        q = metrics["q1"]["H30"]["1p5_sigma"]["models"][key]
        d = metrics["q3"]["H30"]["models"][key]
        labels = ["SWING AUC · 30 DAYS", "DIRECTION AUC IF SWING"]
        nums = [f"{q['auc']:.4f}", f"{d['auc_up_vs_down_given_swing']:.4f}"]
        note = f"{w} days of history · linear AUC: 0.6052 and 0.7370 · chance: 0.5"
        src = "R16 • 0/7 primary tests passed • shuffled-control failure in the decoder"
        if key == "SEQ2SEQ_WINDOW_TDNN":
            src = "Caution: shuffled training still reduced range loss by 7.26% vs the base."
        if key == "CLASSIC_TDNN":
            src = "Selected · direction vs base rate: Holm p = 0.0689 · 0/7 primary tests passed"
    else:
        r = policies[key]
        labels = ["MEAN END VALUE", "WORST FALL · NO EXTRA LAG"]
        nums = [f"${r['mean_later'] / 1e6:.3f}m", f"{r['max_dd']:.1%}"]
        note = f"BTC $0.679m · turnover {r['ann_turnover']:.1f}×/yr · adjusted timing p = {r['holm_family_B']['p_itself']:.3f}"
        src = "R17 · $100k start · mean across 0–5 sessions of delay • timing not significant"
    for j, x in enumerate([20, 243]):
        txt(x, 80, labels[j], 7.8, grey, True)
        txt(x, 60, nums[j], 13, green if j == 0 else navy, True)
    txt(20, 35, note, 8.6, navy)
    txt(8, 10, src, 7.8, grey)
    for art, _ in artists:
        if art.get_position()[1] == 116:
            assert art.get_text().count("\n") <= 2
    return artists


with PdfPages(out / "atlas-r16.pdf", metadata=meta) as pdf:
    for i in range(0, len(cards), 2):
        fig = plt.figure(figsize=(7.5, 8.75))
        for j in range(2):
            if i + j < len(cards):
                draw(
                    fig.add_axes(
                        [36 / 540, (330 - 294 * j) / 630, 468 / 540, 265 / 630]
                    ),
                    i + j,
                )
        pdf.savefig(fig)
        plt.close(fig)
for i in range(len(cards)):
    fig = plt.figure(figsize=(6.5, 265 / 72), dpi=72)
    a = draw(fig.add_axes([0, 0, 1, 1]), i)
    fig.canvas.draw()
    for t, w in a:
        bb = t.get_window_extent()
        assert (
            bb.x0 >= 0 and bb.x1 <= 468 and bb.width <= w and bb.y0 > 0 and bb.y1 < 265
        ), (i, t.get_text(), bb)
    name = out / f"study-{62 + i}-atlas"
    fig.savefig(name.with_suffix(".pdf"), metadata=meta)
    fig.savefig(name.with_suffix(".svg"), metadata={"Date": None})
    plt.close(fig)
    root = ET.parse(name.with_suffix(".svg")).getroot()
    assert root.get("width") == "468pt" and not root.findall(".//{*}image")
    assert b"/CreationDate" not in name.with_suffix(".pdf").read_bytes()
print(len(cards), "pairs validated")
