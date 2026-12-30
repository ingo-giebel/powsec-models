"""Presentation contracts for the reference study, not a second simulator."""

import csv
import hashlib
import itertools
import json
import math
import re
import runpy
import shutil
import subprocess
from datetime import date
from functools import cache
from xml.etree import ElementTree as ET

import matplotlib as mpl
import numpy as np
import pytest
from fontTools.misc.transform import Transform
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.svgLib.path import parse_path
from matplotlib.font_manager import FontProperties
from matplotlib.path import Path as MplPath
from matplotlib.text import Text
from matplotlib.textpath import TextPath, TextToPath
from matplotlib.transforms import Bbox

import figures as f
import figures_coupled_nn as fc


def _apply_study_rc():
    mpl.rcdefaults()
    mpl.rcParams.update(
        {
            "font.size": 9,
            "font.family": "DejaVu Sans",
            "axes.labelcolor": f.INK,
            "text.color": f.INK,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "axes.edgecolor": f.GRAY,
            "xtick.color": f.INK,
            "ytick.color": f.INK,
            "axes.axisbelow": True,
            "pdf.fonttype": 42,
            "path.simplify": False,
        }
    )


def _collect_drawn_texts(fig):
    """Collect every Text artist actually drawn by Matplotlib on the figure canvas."""
    texts = []
    seen: set[int] = set()

    def add(t):
        if t is None or id(t) in seen or not t.get_visible():
            return
        if not t.get_text().strip():
            return
        seen.add(id(t))
        texts.append(t)

    for t in fig.texts:
        add(t)
    for leg in fig.legends:
        if leg.get_visible():
            for t in leg.get_texts():
                add(t)
            add(leg.get_title())
    for sub in getattr(fig, "subfigs", []):
        for t in sub.texts:
            add(t)
    for ax in fig.axes:
        if not ax.get_visible():
            continue
        for t in ax.texts:
            add(t)
        for t in (ax.title, ax._left_title, ax._right_title):
            add(t)
        leg = ax.get_legend()
        if leg is not None and leg.get_visible():
            for t in leg.get_texts():
                add(t)
            add(leg.get_title())
        if ax.axison:
            for axis, get_lim in ((ax.xaxis, ax.get_xlim), (ax.yaxis, ax.get_ylim)):
                if not axis.get_visible():
                    continue
                add(axis.label)
                add(axis.offsetText)
                lo, hi = sorted(get_lim())
                tol = 1e-6 * max(1.0, abs(hi - lo))
                for tick in (*axis.get_major_ticks(), *axis.get_minor_ticks()):
                    if not tick.get_visible():
                        continue
                    loc = tick.get_loc()
                    if not (lo - tol <= loc <= hi + tol):
                        continue
                    add(tick.label1)
                    add(tick.label2)
    return texts


def assert_figure_text_bounds_and_no_overlap(fig, name, overlap_tol_pt=1.0):
    """Assert every drawn text box lies inside the figure canvas and no two overlap."""
    fig.set_dpi(300)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    width, height = fig.canvas.get_width_height()
    pt_per_px = 72.0 / fig.dpi
    boxes = []
    for t in _collect_drawn_texts(fig):
        bb = Text.get_window_extent(t, renderer=renderer)
        if bb.width <= 0 or bb.height <= 0:
            continue
        raw = t.get_text().strip()
        assert 0.0 <= bb.x0 and bb.x1 <= width and 0.0 <= bb.y0 and bb.y1 <= height, (
            f"{name} clipped text {raw!r}: "
            f"x=({bb.x0 * pt_per_px:.1f}, {bb.x1 * pt_per_px:.1f})/"
            f"{width * pt_per_px:.1f}pt, "
            f"y=({bb.y0 * pt_per_px:.1f}, {bb.y1 * pt_per_px:.1f})/"
            f"{height * pt_per_px:.1f}pt"
        )
        boxes.append((raw, bb))

    tol_px = overlap_tol_pt / pt_per_px
    for i, (ti, bi) in enumerate(boxes):
        for tj, bj in boxes[i + 1 :]:
            ox = min(bi.x1, bj.x1) - max(bi.x0, bj.x0)
            oy = min(bi.y1, bj.y1) - max(bi.y0, bj.y0)
            assert not (ox > tol_px and oy > tol_px), (
                f"{name} text overlap ({ox * pt_per_px:.1f}x{oy * pt_per_px:.1f}pt): "
                f"{ti!r} vs {tj!r}"
            )


def _line_intersects_text_box(ax, line, tb):
    xy = line.get_xydata()
    if len(xy) == 0:
        return False
    disp = line.get_transform().transform(xy)
    if len(disp) == 1:
        p0 = disp[0]
        return (
            tb.x0 - 2.0 <= p0[0] <= tb.x1 + 2.0 and tb.y0 - 2.0 <= p0[1] <= tb.y1 + 2.0
        )
    for p0, p1 in itertools.pairwise(disp):
        if max(p0[0], p1[0]) < tb.x0 or min(p0[0], p1[0]) > tb.x1:
            continue
        if max(p0[1], p1[1]) < tb.y0 or min(p0[1], p1[1]) > tb.y1:
            continue
        ts = np.linspace(0.0, 1.0, 40)
        pts = p0[None, :] + ts[:, None] * (p1 - p0)[None, :]
        if np.any(
            (pts[:, 0] >= tb.x0)
            & (pts[:, 0] <= tb.x1)
            & (pts[:, 1] >= tb.y0)
            & (pts[:, 1] <= tb.y1)
        ):
            return True
    return False


@cache
def _glyph_bounds(d):
    pen = BoundsPen(None)
    parse_path(d, pen)
    return pen.bounds


def _svg_transform(element):
    # Matplotlib embeds glyphs as paths, positioned with nested transforms.
    transform = Transform()
    for op, args in re.findall(r"(\w+)\(([^)]+)\)", element.get("transform", "")):
        params = list(map(float, args.replace(",", " ").split()))
        if op == "rotate":
            x, y = params[1:] or (0, 0)
            transform = (
                transform.translate(x, y)
                .rotate(math.radians(params[0]))
                .translate(-x, -y)
            )
        elif op == "matrix":
            transform = transform.transform(Transform(*params))
        elif op == "translate":
            transform = transform.translate(*params)
        else:
            assert op == "scale"
            transform = transform.scale(*params)
    return transform


def _svg_texts(root):
    """One ink bounding box per printed line, including ticks and legends."""
    glyphs = {p.get("id"): p for p in root.findall(".//{*}path[@id]")}
    for g in root.findall(".//{*}g"):
        if not g.get("id", "").startswith("text_"):
            continue
        for label, group in itertools.pairwise(g):
            if label.tag != ET.Comment:
                continue
            points = []
            t = _svg_transform(group)
            for use in group.findall("{*}use"):
                glyph = glyphs[use.get("{http://www.w3.org/1999/xlink}href")[1:]]
                b = _glyph_bounds(glyph.get("d", ""))
                if b:  # Spaces have no outline.
                    tr = t.transform(_svg_transform(use)).transform(
                        _svg_transform(glyph)
                    )
                    points.extend(
                        tr.transformPoints(itertools.product(b[::2], b[1::2]))
                    )
            if points:
                x, y = zip(*points)
                yield (
                    label.text.strip(),
                    Bbox.from_extents(min(x), min(y), max(x), max(y)),
                    group,
                )


def _svg_style(el):
    style = dict(el.attrib)
    for declaration in el.get("style", "").split(";"):
        if ":" in declaration:
            key, value = declaration.split(":", 1)
            style[key.strip()] = value.strip()
    return style


def _svg_paths(root):
    """Read Matplotlib strokes and patches, not the glyphs inside <defs>."""
    for g in root.findall(".//{*}g"):
        if not g.get("id", "").startswith(("line2d_", "patch_")):
            continue
        for el in g.findall("{*}path"):
            d = el.get("d", "")
            cmd = "".join(re.findall("[A-Zz]", d))
            if cmd not in {"MQ", "MLL", "MLLz", "ML", "MLLLz", "MLQLQLQLQz", "MLLLLL"}:
                continue
            nums = map(float, re.findall(r"[-.0-9]+", d))
            yield cmd, list(zip(nums, nums)), _svg_style(el), el


def _read_svg(data):
    return ET.fromstring(
        data, parser=ET.XMLParser(target=ET.TreeBuilder(insert_comments=True))
    )


def _glyph_uses(root):
    glyph_ids = {
        path.get("id")
        for group in root.findall(".//{*}g")
        if group.get("id", "").startswith("text_")
        for path in group.findall(".//{*}defs/{*}path[@id]")
        if path.get("transform") == "scale(0.015625)"
    }
    return {
        use
        for group in root.findall(".//{*}g")
        if group.get("id", "").startswith("text_")
        for label, line in itertools.pairwise(group)
        if label.tag == ET.Comment
        and line.tag.split("}")[-1] == "g"
        and not line.get("id")
        for use in line.findall("{*}use")
        if use.get("{http://www.w3.org/1999/xlink}href", use.get("href", ""))[1:]
        in glyph_ids
        and {k.split("}")[-1] for k in use.attrib} <= {"href", "x", "y", "transform"}
    }


def _svg_paint(
    el, inherited=None, transform=None, defs=None, glyphs=None, active_defs=frozenset()
):
    """Resolve inline presentation attributes in paint order, skipping definitions."""
    if defs is None:
        defs = {d.get("id"): d for d in el.iter() if d.get("id")}
        glyphs = _glyph_uses(el)
    if el.tag == ET.Comment or el in glyphs:
        return
    tag = el.tag.split("}")[-1]
    if tag not in {
        "svg",
        "g",
        "text",
        "rect",
        "polygon",
        "path",
        "circle",
        "ellipse",
        "use",
    }:
        return
    # Group opacity multiplies; fill and fill-opacity are inherited unless overridden.
    parent = inherited or {}
    style = _svg_style(el)
    opacity = float(parent.get("opacity", 1)) * float(style.get("opacity", 1))
    style = {**parent, **style, "opacity": opacity}
    tr = (transform or Transform()).transform(_svg_transform(el))
    if tag in {"svg", "g"}:
        for child in el:
            yield from _svg_paint(child, style, tr, defs, glyphs, active_defs)
    elif tag == "use":
        # Matplotlib draws collections and markers as <use> of a definition.
        href = el.get("{http://www.w3.org/1999/xlink}href", el.get("href", ""))
        if href.startswith("#"):
            target = defs.get(href[1:])
            if target is not None and target not in active_defs:
                tr = tr.translate(float(el.get("x", 0)), float(el.get("y", 0)))
                for child_tag, shape, st, shape_tr, _ in _svg_paint(
                    target, style, tr, defs, glyphs, active_defs | {target}
                ):
                    yield (
                        child_tag,
                        shape,
                        st,
                        shape_tr,
                        el,
                    )  # painted where <use> stands
    else:
        yield tag, el, style, tr, el


def _native_text(el, style, tr):
    """The four backtest SVGs use native text, not Matplotlib glyph paths."""
    label = "".join(el.itertext())
    font = FontProperties(
        size=float(style.get("font-size", 12)),
        weight=style.get("font-weight", "normal"),
    )
    width = TextToPath().get_text_width_height_descent(label, font, False)[0]
    anchor = {"start": 0, "middle": 0.5, "end": 1}[style.get("text-anchor", "start")]
    x, y = float(el.get("x", 0)) - anchor * width, float(el.get("y", 0))
    ink = TextPath((0, 0), label, prop=font).get_extents()
    points = (
        tr.translate(x, y)
        .scale(1, -1)
        .transformPoints(itertools.product(ink.intervalx, ink.intervaly))
    )
    xs, ys = zip(*points)
    return label, Bbox.from_extents(min(xs), min(ys), max(xs), max(ys)), el


def _fill_path(tag, el, tr):
    """Keep the actual outline: a polygon's bounding box can cover empty space."""
    if tag == "rect":
        x, y, w, h = (float(el.get(k, 0)) for k in ("x", "y", "width", "height"))
        path = MplPath.unit_rectangle()
        tr = tr.translate(x, y).scale(w, h)
    elif tag in {"circle", "ellipse"}:
        x, y = (float(el.get(k, 0)) for k in ("cx", "cy"))
        rx, ry = (float(el.get(k, el.get("r", 0))) for k in ("rx", "ry"))
        path = MplPath.unit_circle()
        tr = tr.translate(x, y).scale(rx, ry)
    else:
        d = "M" + el.get("points") + "z" if tag == "polygon" else el.get("d", "")
        pen = RecordingPen()
        parse_path(d, pen)
        codes = {
            "moveTo": MplPath.MOVETO,
            "lineTo": MplPath.LINETO,
            "qCurveTo": MplPath.CURVE3,
            "curveTo": MplPath.CURVE4,
        }
        # parse_path emits a final line to the contour's origin before closePath.
        vertices = [(pt, codes[op]) for op, pts in pen.value for pt in pts]
        if len(vertices) < 3:
            return None
        path = MplPath(*zip(*vertices))
    return MplPath(tr.transformPoints(path.vertices), path.codes)


def _check_svg_clearance(root):
    """Check arrows, references, container edges and later fills against text ink."""
    order = {el: index for index, el in enumerate(root.iter())}
    grids = {
        p
        for axis in root.findall(".//{*}g")
        if axis.get("id", "").startswith("matplotlib.axis_")
        for p in axis.findall(".//{*}path")
    }
    clips = {
        c.get("id"): Bbox.from_bounds(
            *(float(c[0].get(k)) for k in ("x", "y", "width", "height"))
        )
        for c in root.findall(".//{*}clipPath")
    }
    canvas = Bbox.from_bounds(*map(float, root.get("viewBox").split()))
    labels = list(_svg_texts(root))
    fills = {}
    for tag, el, style, tr, at in _svg_paint(root):
        if tag == "text":
            labels.append(_native_text(el, style, tr))
        elif (
            style.get("fill", "black") != "none"
            and style["opacity"] * float(style.get("fill-opacity", 1)) >= 0.8
        ):
            path = _fill_path(tag, el, tr)
            if path is not None:
                fills.setdefault(at, []).append(
                    (path, clips.get(style.get("clip-path", "")[5:-1]))
                )
    assert labels
    for el, shapes in fills.items():
        for path, clip in shapes:
            for label, ink, text in labels:
                if order[el] <= order[text]:
                    continue
                visible = ink if clip is None else Bbox.intersection(ink, clip)
                if visible is not None:
                    assert not path.intersects_bbox(visible, filled=True), (
                        "fill covers label",
                        label,
                        ink,
                        el.attrib,
                    )
    lines, boxes = [], []
    for cmd, xy, style, el in _svg_paths(root):
        clip = clips.get(el.get("clip-path", "")[5:-1])
        if cmd in ("MLLLz", "MLQLQLQLQz"):
            box = MplPath(xy).get_extents()
            # Axes backgrounds and full-width/height data spans are not label boxes.
            if cmd == "MLLLz":
                if clip is None and any(
                    np.allclose(box.extents, frame.extents)
                    for frame in [canvas, *clips.values()]
                ):
                    continue
                if clip is not None and (
                    box.width >= clip.width - 1e-5 or box.height >= clip.height - 1e-5
                ):
                    continue
            boxes.append((box, style, el))
        elif "stroke" in style and el not in grids:
            # Quadratic arrow shafts, their heads, and solid or dashed reference
            # lines. Oblique neural links and data series are not reference lines.
            if cmd == "ML":
                (x0, y0), (x1, y1) = xy
                # Include long diagonals such as the ROC no-skill reference.
                spans_plot = clip is not None and (
                    abs(x1 - x0) > clip.width / 2 or abs(y1 - y0) > clip.height / 2
                )
                if x0 != x1 and y0 != y1 and not spans_plot:
                    continue
            elif cmd not in ("MQ", "MLL", "MLLz"):
                continue
            codes = (
                [MplPath.MOVETO, MplPath.CURVE3, MplPath.CURVE3]
                if cmd == "MQ"
                else None
            )
            radius = float(style.get("stroke-width", 1)) / 2
            lines.append((MplPath(xy, codes), el, clip, radius))

    for label, ink, text in labels:
        background = -1
        for box, style, el in boxes:
            if order[el] > order[text] or not box.overlaps(ink):
                continue
            if "stroke" not in style and not box.contains(
                *ink.get_points().mean(axis=0)
            ):
                continue
            horizontal = min(ink.x0 - box.x0, box.x1 - ink.x1)
            vertical = min(ink.y0 - box.y0, box.y1 - ink.y1)
            assert min(horizontal, vertical) > 0, (label, ink, box)
            if label == "router":
                assert horizontal > 2, (label, ink, box)
            # A label backplate or framed legend drawn *after* a reference
            # interrupts it. Bare labels always use the full geometric path.
            if el in fills:
                background = max(background, order[el])
        for path, el, clip, radius in lines:
            if order[el] > background and (clip is None or clip.overlaps(ink)):
                assert not path.intersects_bbox(ink.padded(radius), filled=False), (
                    label,
                    ink,
                    path,
                )


def test_svg_line_and_box_clearances():
    atlas = json.loads((f.PAPER / "atlas-specs.json").read_bytes())["plates"]
    stems = [name for name, _ in f.all_plots() + list(fc.PLOTS)] + [
        p["file_stem"] for p in atlas
    ]
    plates = sorted(f.PAPER.glob("*.svg"))
    assert set(stems) <= {path.stem for path in plates}
    for path in plates:
        try:
            _check_svg_clearance(_read_svg(path.read_bytes()))
        except AssertionError as exc:
            raise AssertionError(f"{path.stem}: {exc}") from exc


@pytest.mark.parametrize("stroke", ["#000000", "none"])
@pytest.mark.parametrize(
    "shape",
    [
        'rect x="9" y="10" width="80" height="16"',
        'path d="M9 10 H89 V26 H9 Z"',
        'path d="M9 10 H89 V26 H9"',
        'polygon points="9,10 89,10 89,26 9,26"',
    ],
)
def test_svg_rejects_late_fill_over_text(stroke, shape):
    text = '<text x="10" y="22" font-size="10">Label</text>'
    cover = (
        '<g fill="#ffffff" opacity="0.9"><g style="fill-opacity: 0.9">'
        f'<{shape} stroke="{stroke}"/></g></g>'
    )

    def check(content):
        _check_svg_clearance(_read_svg(f'<svg viewBox="0 0 100 40">{content}</svg>'))

    check(cover + text)
    check(text + cover.replace("0.9", "0.8"))  # 0.8 x 0.8 is below threshold.
    check(text + cover.replace("#ffffff", "none"))
    with pytest.raises(AssertionError, match="fill covers label"):
        check(text + cover)


@pytest.mark.parametrize("stroke", ["#000000", "none"])
def test_svg_rejects_partial_cover_at_threshold(stroke):
    svg_bytes = (f.PAPER / "study-50-learning.svg").read_bytes()
    for into_text_group in (False, True):
        root = _read_svg(svg_bytes)
        ink = next(
            ink
            for label, ink, _ in _svg_texts(root)
            if label == "Stress above average?"
        )
        parent = (
            next(g for g in root.findall(".//{*}g") if g.get("id") == "text_16")
            if into_text_group
            else root
        )
        # Cover only the initial letter, not the center of the label.
        ET.SubElement(
            parent,
            "rect",
            x=str(ink.x0),
            y=str(ink.y0),
            width="4",
            height=str(ink.height),
            fill="white",
            opacity="0.8",
            stroke=stroke,
        )
        with pytest.raises(AssertionError, match="fill covers label"):
            _check_svg_clearance(root)


def test_svg_rejects_late_use_over_text():
    for attr in ("href", "xlink:href"):
        content = (
            '<defs><path id="band" d="M9 10 H89 V26 H9 z"/></defs>'
            '<text x="10" y="22" font-size="10">Label</text>'
            f'<use {attr}="#band" fill="#ffffff"/>'
        )
        with pytest.raises(AssertionError, match="fill covers label"):
            _check_svg_clearance(
                _read_svg(
                    '<svg xmlns="http://www.w3.org/2000/svg" '
                    'xmlns:xlink="http://www.w3.org/1999/xlink" '
                    f'viewBox="0 0 100 40">{content}</svg>'
                )
            )

    # Multi-shape <use> target must retain every painted shape rather than keeping only the last.
    multi_content = (
        '<defs><g id="stamp">'
        '<rect x="9" y="10" width="80" height="16"/>'
        '<rect x="0" y="35" width="2" height="2"/>'
        "</g></defs>"
        '<text x="10" y="22" font-size="10">Label</text>'
        '<use href="#stamp" fill="#ffffff"/>'
    )
    with pytest.raises(AssertionError, match="fill covers label"):
        _check_svg_clearance(
            _read_svg(f'<svg viewBox="0 0 100 40">{multi_content}</svg>')
        )

    # A non-glyph <use> overlay appended inside a Matplotlib text_* group must also fail.
    root = _read_svg((f.PAPER / "study-50-learning.svg").read_bytes())
    ink = next(
        ink for label, ink, _ in _svg_texts(root) if label == "Stress above average?"
    )
    text_16 = next(g for g in root.findall(".//{*}g") if g.get("id") == "text_16")
    defs = ET.SubElement(text_16, "defs")
    ET.SubElement(
        defs,
        "rect",
        id="overlay_band",
        x=str(ink.x0),
        y=str(ink.y0),
        width="4",
        height=str(ink.height),
    )
    ET.SubElement(text_16, "use", href="#overlay_band", fill="white", opacity="0.8")
    with pytest.raises(AssertionError, match="fill covers label"):
        _check_svg_clearance(root)


def _check_delay_ticks(root, curve):
    # Calibrate the ordinate from all six plotted values, independently of
    # the tick generator, including the end ticks themselves.
    paths = list(_svg_paths(root))
    [points] = [
        xy
        for cmd, xy, style, _ in paths
        if cmd == "MLLLLL" and style.get("stroke-width") == "1.5"
    ]
    y = [p[1] for p in points]
    scale, offset = np.polyfit(y, curve, 1)
    assert np.allclose(np.array(y) * scale + offset, curve, atol=1e-6)
    grid = [
        xy[0]
        for cmd, xy, style, _ in paths
        if cmd == "ML"
        and style.get("stroke-width") == "0.45"
        and xy[1][0] - xy[0][0] > 40
        and xy[0][1] == xy[1][1]
    ]
    assert len(grid) == 3
    texts = list(_svg_texts(root))
    for spine, height in grid:
        [printed] = [
            float(label[1:-1])
            for label, box, _ in texts
            if re.fullmatch(r"\$\d+\.\d+m", label)
            and spine - 6 < box.x1 < spine
            and box.y0 < height < box.y1
        ]
        expected = height * scale + offset
        assert abs(printed - expected) < 0.01, (printed, expected)


def _delay_means(spec):
    research = f.ROOT / "research"
    if spec["round"] == "18":
        folder = research / "round-18-horizons"
        models = json.loads((folder / "test18.json").read_bytes())["models_holdout"]
        goals = json.loads((folder / "ablation18.json").read_bytes())["axes"][
            "target_and_rebalancing"
        ]
        return {
            "path": goals["excursion__conviction_hysteresis"]["holdout_2020_2026"][
                "mean_0_5d_final"
            ],
            "end value": goals["endpoint__conviction_hysteresis"]["holdout_2020_2026"][
                "mean_0_5d_final"
            ],
            "Bitcoin": models["BUY_HOLD_BTC"]["portfolio"]["mean_0_5d_final"],
        }
    rows = json.loads((research / "round-19-selforg/test19.json").read_bytes())[
        "strategies"
    ]
    return {
        "network": rows[spec["key"]]["mean_later"],
        "linear": rows["Static Ridge Policy Baseline"]["mean_later"],
        "Bitcoin": rows["Always Bitcoin"]["mean_later"],
    }


def _check_delay_bars(root, spec):
    values = _delay_means(spec)
    metrics = spec["metrics"]
    texts = list(_svg_texts(root))
    assert any(label == "End value, mean of 0–5 days delay" for label, _, _ in texts)
    # Panel (c) has an 84-point plotting width, beginning at x=366 pt.
    per_point = metrics["bars"][0]["max"] * 1e6 / 84
    measured, refs = {}, []
    for cmd, xy, style, _ in _svg_paths(root):
        if cmd != "ML":
            continue
        (x0, y0), (x1, y1) = xy
        if style.get("stroke-width") == "5.2":
            assert x0 == 366 and y0 == y1
            [name] = [
                label
                for label, box, _ in texts
                if label in values and 318 < box.x0 < x0 and box.y0 < y0 < box.y1
            ]
            assert name not in measured
            measured[name] = (x1 - x0) * per_point
        elif x0 == x1 and x0 >= 366 and "stroke-dasharray" in style:
            refs.append((x0 - 366) * per_point)
    # Six SVG decimal places resolve these scales to better than one cent.
    assert measured == pytest.approx(values, abs=0.01, rel=0), (measured, values)
    assert refs == pytest.approx([values["Bitcoin"]], abs=0.01, rel=0), refs
    declared = {bar["label"]: bar["val"] * 1e6 for bar in metrics["bars"]}
    assert declared == pytest.approx(values, abs=0.01, rel=0)
    assert metrics["ref"] * 1e6 == pytest.approx(values["Bitcoin"], abs=0.01, rel=0)
    labels = [label for label, _, _ in texts]
    footer = (
        " ".join(metrics["foot"].splitlines())
        if spec["round"] == "19"
        else spec["verdict_note"]
    )
    assert footer.startswith("0–5d means:") and footer in " ".join(labels)
    for value in values.values():
        assert f"${value:,.0f}" in footer
    if spec["key"] == "KOHONEN_KSOM_REGIME":
        assert metrics["kpi1"]["good"] and measured["network"] > measured["Bitcoin"]
        assert "above Bitcoin on the 0–5d mean" in " ".join(labels)
        assert "it ended below Bitcoin" not in " ".join(labels)


def test_svg_delay_axis_precision_and_bar_measures():
    plates = json.loads((f.PAPER / "atlas-specs.json").read_bytes())["plates"]
    ticks, bars = set(), set()
    for spec in plates:
        sid, metrics = spec["study_id"], spec["metrics"]
        if metrics["chart"] == "delay_curve":
            ticks.add(sid)
            _check_delay_ticks(
                _read_svg((f.PAPER / f"study-{sid}-atlas.svg").read_bytes()),
                metrics["curve"],
            )
        elif 114 <= sid <= 122:
            bars.add(sid)
            _check_delay_bars(
                _read_svg((f.PAPER / f"study-{sid}-atlas.svg").read_bytes()), spec
            )
    assert ticks == {99, 100, 101, 102, 103, 113}
    assert bars == set(range(114, 123))


def _verify_atlas_captions(specs, qmd_text):
    """Fail if any schematic Field Guide plate caption in paper.qmd omits 'schematic'."""
    captions = {
        m.group(2): m.group(1)
        for m in re.finditer(
            r"!\[([^\]]+)\]\(figures/(study-\d+-atlas)\.pdf\)", qmd_text
        )
    }
    missing = []
    for spec in specs:
        stem = spec["file_stem"]
        if stem not in captions:
            raise ValueError(f"Atlas plate {stem} missing from paper.qmd")
        if (
            spec["panel_b_evidence_class"] == "schematic"
            and "schematic" not in captions[stem].lower()
        ):
            missing.append(stem)
    if missing:
        raise ValueError(
            f"Schematic Field Guide captions missing 'schematic': {', '.join(missing)}"
        )


def _check_auc_bars(ax, metrics):
    assert metrics["baseline"] == 0.50
    ticks = {t.get_text(): t.get_position()[0] for t in ax.texts if t.get_visible()}

    # Interpolate from the rendered numeric axis independently of the bar code.
    def map_x(value):
        return ticks["0.4"] + (value - 0.4) / 0.3 * (ticks["0.7"] - ticks["0.4"])

    assert ticks["0.5"] == pytest.approx(map_x(0.5))
    bars = [
        line for line in ax.lines if line.get_visible() and line.get_linewidth() == 5.5
    ]
    assert len(bars) == len(metrics["items"]) == 2
    for bar, item in zip(bars, metrics["items"], strict=True):
        assert bar.get_ydata()[0] == bar.get_ydata()[1]
        assert bar.get_xdata() == pytest.approx([map_x(0.5), map_x(item["val"])])
    return bars, map_x(0.38)


def _check_vertical_ticks(ax, chart):
    # Each horizontal gridline must have its own visible label to the left of
    # the spine. Text elsewhere (in particular the KPI callouts) cannot count.
    grid = sorted(
        (line.get_ydata()[0], line.get_xdata()[0])
        for line in ax.lines
        if line.get_linewidth() == 0.45
        and line.get_ydata()[0] == line.get_ydata()[1]
        and line.get_xdata()[1] - line.get_xdata()[0] > 40
    )
    assert len(grid) == 3
    labels = []
    for y, spine in grid:
        found = [
            t
            for t in ax.texts
            if t.get_visible()
            and t.get_ha() == "right"
            and spine - 6 < t.get_position()[0] < spine
            and t.get_position()[1] == pytest.approx(y)
        ]
        assert len(found) == 1
        labels.append(found[0])
    values = [t.get_text() for t in labels]
    if chart == "horizon_lines":
        assert values == ["0.45", "0.55", "0.65"]
    else:
        assert all(re.fullmatch(r"\$\d+\.\d+m", v) for v in values)
        low, mid, high = (float(v[1:-1]) for v in values)
        assert low < mid < high
    return labels


def test_field_guide_rendered_bars_and_ticks():
    plates = json.loads((f.PAPER / "atlas-specs.json").read_bytes())["plates"]
    charts = {
        p["study_id"]: p
        for p in plates
        if p["metrics"]["chart"] in {"auc_compare", "horizon_lines", "delay_curve"}
    }
    assert set(charts) == {*range(89, 104), 110, 112, 113}
    with mpl.rc_context({"text.parse_math": False}):
        draw = runpy.run_path(str(f.PAPER / "build_atlas.py"))["draw_plate"]
        for spec in charts.values():
            fig, ax = f.plt.subplots()
            try:
                draw(ax, spec)
                metrics = spec["metrics"]
                if metrics["chart"] == "auc_compare":
                    bars, wrong_start = _check_auc_bars(ax, metrics)
                    bars[0].set_xdata([wrong_start, bars[0].get_xdata()[1]])
                    with pytest.raises(AssertionError):
                        _check_auc_bars(ax, metrics)
                else:
                    labels = _check_vertical_ticks(ax, metrics["chart"])
                    labels[0].remove()
                    with pytest.raises(AssertionError):
                        _check_vertical_ticks(ax, metrics["chart"])
            finally:
                f.plt.close(fig)


def test_reject_modified_inputs(tmp_path):
    shutil.copytree(f.PAPER / "inputs", tmp_path, dirs_exist_ok=True)
    (tmp_path / "hindcast-daily-summary.csv").write_bytes(b"")
    with pytest.raises(ValueError, match="Checksum mismatch"):
        f.Study(tmp_path)


def test_calendar():
    s = f.Study(f.PAPER / "inputs")
    assert len(s.days) == 292 and (s.days[-1] - s.days[0]).days == 291
    assert len(s.completed) == 21
    assert s.days[s.spot.argmin()].isoformat() == "2026-12-05"
    assert s.start == 67466.70
    assert s.completed[8]["epoch_index"] == 472
    assert s.completed[8]["realized_duration_seconds"] == 1345916


def test_vectors(tmp_path):
    run_a = tmp_path / "run_a"
    run_b = tmp_path / "run_b"
    f.render(f.PAPER / "inputs", run_a)
    f.render(f.PAPER / "inputs", run_b)
    expected = len(f.all_plots())
    assert len(list(run_a.iterdir())) == 2 * expected
    assert len(list(run_b.iterdir())) == 2 * expected
    for svg in sorted(run_a.glob("*.svg")):
        root = ET.parse(svg).getroot()
        expected_w = "396pt" if svg.stem == "study-28-headline" else "468pt"
        assert root.attrib["width"] == expected_w, svg.name
        assert not root.findall(".//{*}image")
        pdf = svg.with_suffix(".pdf").read_bytes()
        assert pdf.startswith(b"%PDF-") and b"/CreationDate" not in pdf
        # Two consecutive builds must produce identical bytes.
        assert svg.read_bytes() == (run_b / svg.name).read_bytes(), svg.name
        assert pdf == (run_b / svg.with_suffix(".pdf").name).read_bytes(), svg.name


def test_error_ratios():
    rows = f.benchmark_rows(f.Study(f.PAPER / "inputs"))
    assert len(rows) == 15
    for (_, ratio), expected in zip(
        rows,
        [
            39914 / 9073,
            699.8 / 114.6,
            11.81 / 11.39,
            183507 / 64987,
            11188.2 / 0.66518,
            0.25784 / 0.03945,
            0.028 / 0.0255,
            7723 / 3388,
            8777 / 4308,
            5.08 / 5.67,
            0.125 / 0.105,
            0.064826 / 0.10755,
            0.07573 / 0.0768,
            0.064826 / 0.06121,
            0.07573 / 0.03225,
        ],
        strict=True,
    ):
        assert ratio == pytest.approx(expected, rel=0.005)


def test_network_overviews_keep_texts_apart():
    s = f.Study(f.PAPER / "inputs")
    for draw in (f.designs, f.swingnets):
        fig = draw(s)
        fig.set_dpi(720)  # hinting at low resolution makes texts look narrower
        width, height = fig.canvas.get_width_height()
        texts = [t for ax in fig.axes for t in ax.texts if t.get_text().strip()]
        boxes = [(t.get_text(), t.get_window_extent()) for t in texts]
        gap = 2 * fig.dpi / 72  # two points between neighbors on a line
        for i, (name, b) in enumerate(boxes):
            assert 0 <= b.x0 and b.x1 <= width and 0 <= b.y0 and b.y1 <= height, name
            for other, c in boxes[i + 1 :]:
                apart_x = max(b.x0, c.x0) - min(b.x1, c.x1)
                apart_y = max(b.y0, c.y0) - min(b.y1, c.y1)
                assert apart_x >= gap or apart_y >= -1, (name, other)
        f.plt.close(fig)


@pytest.fixture(scope="module")
def assessed_manuscript():
    return subprocess.check_output(
        ["git", "show", "4770f56:paper/paper.qmd"], cwd=f.ROOT, text=True
    ).splitlines()


def _assert_run_commits_published(text):
    # Match revision citations, commands, and commit URLs across the full document,
    # not truncated SHA-256 file digests.
    commits = set(
        re.findall(
            r"(?:\b(?:commit|git\s+(?:checkout|show))\s+[`\"']?|github\.com/ingo-giebel/powsec-models/commit/)([0-9a-f]{7,40})\b",
            text,
            re.IGNORECASE,
        )
    )
    assert commits, "missing run commit"
    for rev in commits:
        result = subprocess.run(
            ["git", "merge-base", "--is-ancestor", rev, "HEAD"],
            cwd=f.ROOT,
            check=False,
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, (
            f"{rev} is not an ancestor of HEAD: {result.stderr}"
        )


def test_round14_run_commits_are_published(assessed_manuscript):
    full_manuscript = (f.ROOT / "paper/paper.qmd").read_text(encoding="utf-8")
    for text in (
        full_manuscript,
        (f.ROOT / "research/KNOWN-ISSUES.md").read_text(encoding="utf-8"),
        (f.ROUND_14 / "README.md").read_text(encoding="utf-8"),
        (f.ROUND_14 / "AMENDMENTS.txt").read_text(encoding="utf-8"),
    ):
        _assert_run_commits_published(text)
    with pytest.raises(AssertionError, match="80f46f5 is not an ancestor"):
        _assert_run_commits_published("\n".join(assessed_manuscript))
    with pytest.raises(AssertionError, match="deadbee is not an ancestor"):
        _assert_run_commits_published(
            f"{full_manuscript}\nAppendix check at commit `deadbee`.\n"
        )


def test_round14_replay_digests_match_sealed_tables():
    readme = (f.ROUND_14 / "README.md").read_text()
    sealed = f.ROUND_14 / "runs/etf-only-1024"
    tables = list(sealed.glob("*.csv"))
    assert len(tables) == 4
    for table in tables:
        digest = hashlib.sha256(table.read_bytes()).hexdigest()
        assert f"{digest}  {sealed.name}/{table.name}" in readme


def _check_switched_off_counts(text, expected):
    checked = 0
    for paragraph in text.replace("`", "").split("\n\n"):
        # A version label elsewhere in the paragraph cannot excuse a stale count.
        paragraph = paragraph.replace("92.2% (59/64) in frozen v2.1.0", "")
        for match in re.finditer(
            r"\b(\d+)(?:\s*/\s*64|\s+of\s+(64|them))\b", paragraph
        ):
            if match[2] == "them" and "64 paths" not in paragraph[: match.start()]:
                continue
            assert int(match[1]) == expected, f"wrong switched-off count: {match[0]}"
            checked += 1
    return checked


def test_switched_off_collapse_counts_and_versions(assessed_manuscript):
    with (f.PAPER / "inputs/engine-ablation-coalitions.csv").open(
        newline=""
    ) as csvfile:
        (off,) = (
            row for row in csv.DictReader(csvfile) if row["coalition_mask"] == "0"
        )
    paths = int(off["paths_executed"])
    rate = float(off["hashrate_survival_exceedance"])
    assert (paths, rate) == (64, 0.953125)
    expected = round(rate * paths)
    assert expected == 61
    qmd = (f.ROOT / "paper/paper.qmd").read_text()
    assert _check_switched_off_counts(qmd, expected) >= 3
    caption = next(line for line in qmd.splitlines() if "{#fig-simrepair " in line)
    assert (
        f"{rate:.1%} ({expected}/{paths}) under the corrected counterfactual" in caption
    )
    assert "92.2% (59/64) in frozen `v2.1.0`" in caption
    with pytest.raises(AssertionError, match="wrong switched-off count: 59 of them"):
        _check_switched_off_counts(assessed_manuscript[2074], expected)
    with pytest.raises(AssertionError, match="wrong switched-off count: 59/64"):
        _check_switched_off_counts(caption.replace("v2.1.0", "baseline"), expected)


def test_attribution_and_simrepair_bounds():
    s = f.Study(f.PAPER / "inputs")
    for draw in (f.attribution, f.simrepair):
        fig = draw(s)
        fig.set_dpi(720)
        fig.canvas.draw()
        width, height = fig.canvas.get_width_height()
        texts = [t for ax in fig.axes for t in ax.texts if t.get_text().strip()]
        boxes = [(t.get_text(), t.get_window_extent()) for t in texts]
        gap = 2 * fig.dpi / 72
        for i, (name, b) in enumerate(boxes):
            assert 0 <= b.x0 and b.x1 <= width and 0 <= b.y0 and b.y1 <= height, name
            for other, c in boxes[i + 1 :]:
                apart_x = max(b.x0, c.x0) - min(b.x1, c.x1)
                apart_y = max(b.y0, c.y0) - min(b.y1, c.y1)
                assert apart_x >= gap or apart_y >= -1, (name, other)
        f.plt.close(fig)


@pytest.fixture(scope="module")
def round14_results():
    remediated = json.loads((f.ROUND_14 / "remediated_ablation14.json").read_bytes())[
        "cells"
    ]
    first_zero = {}
    off_rates = {}
    days_at_zero = {}
    for cell in (
        "baseline-1024",
        "etf-only-1024",
        "miner-only-1024",
        "both-1024",
        "both-10000",
    ):
        daily = list(
            csv.DictReader(
                (f.ROUND_14 / "runs" / cell / "hindcast-daily-summary.csv")
                .read_text()
                .splitlines()
            )
        )
        first_zero[cell] = date.fromisoformat(
            next(r["date_utc"] for r in daily if float(r["hc_hr_q50"]) == 0.0)
        )
        days_at_zero[cell] = sum(float(r["hc_hr_q50"]) == 0.0 for r in daily)
        off_rates[cell] = float(
            remediated[cell]["estimands"]["hashrate_survival_exceedance"][
                "all_disabled_mean"
            ]
        )

    ref = first_zero["baseline-1024"]
    assert ref == date(2026, 5, 30)
    assert (first_zero["etf-only-1024"] - ref).days == -20
    assert (first_zero["both-1024"] - ref).days == -17
    assert (first_zero["both-10000"] - ref).days == -16
    assert (first_zero["miner-only-1024"] - ref).days == 6
    assert {key: round(rate * 100, 1) for key, rate in off_rates.items()} == {
        "baseline-1024": 95.3,
        "etf-only-1024": 25.0,
        "miner-only-1024": 95.3,
        "both-1024": 21.9,
        "both-10000": 21.9,
    }

    return first_zero, off_rates, days_at_zero


def _check_round14_claims(path, text, results):
    first, rates, days = results
    baseline = first["baseline-1024"]
    both = sorted((first["both-1024"], first["both-10000"]))
    etf, miner = first["etf-only-1024"], first["miner-only-1024"]
    shift = f"{(baseline - both[1]).days}–{(baseline - both[0]).days} days earlier"
    etf_shift = f"{(baseline - etf).days} days earlier"
    miner_shift = f"{(miner - baseline).days} days later"
    text = text.replace("`", "").replace("*", "")
    lines = [
        line for line in text.splitlines() if "miner tariff-band repair alone" in line
    ]
    paper = path.suffix == ".qmd"
    assert len(lines) == (5 if paper else 1)
    assert not re.search(r"\b16[–-]20\b", text)
    for line in lines:
        if "remediated_ablation14.json" in line:
            assert baseline.isoformat() in line
            assert (
                f"{shift} with both repairs ({both[0]} in both-1024, {both[1]} in both-10000)"
                in line
            )
            assert (
                f"{etf_shift} with the fund-flow repair alone ({etf} in etf-only-1024"
                in line
            )
            assert (
                f"{miner_shift} with the miner tariff-band repair alone ({miner} in miner-only-1024)"
                in line
            )
        else:
            pair = f"{both[0]:%B} {both[0].day}–{both[1].day}"
            assert f"{baseline:%B} {baseline.day}" in line
            assert f"with both repairs ({pair}" in line
            if "{#fig-simrepair " in line:
                assert f"{shift} than v2.1.0 ({baseline:%B %d})" in line
                assert (
                    f"{etf_shift} with the fund-flow repair alone ({etf:%B} {etf.day})"
                    in line
                )
                assert (
                    f"{miner_shift} with the miner tariff-band repair alone ({miner:%B} {miner.day})"
                    in line
                )
            else:
                assert f"{shift} with both repairs" in line
                assert (
                    f"{etf_shift} on {etf:%B} {etf.day} with the fund-flow repair alone"
                    in line
                )
                assert (
                    f"{miner_shift} on {miner:%B} {miner.day} with the miner tariff-band repair alone"
                    in line
                )
                continue  # The short summaries don't quote the ablation rates.
        digits = 1 if paper else 2
        positions = [
            line.find(f"{rates[key]:.{digits}%}")
            for key in ("baseline-1024", "etf-only-1024", "both-1024")
        ]
        assert 0 < positions[0] < positions[1] < positions[2]
    if paper:
        for cell, when in first.items():
            (row,) = [
                line for line in text.splitlines() if line.startswith(f"| {cell} (")
            ]
            fields = [c.strip() for c in row.strip("|").split("|")]
            assert fields[2] == f"{when:%b %d} ({days[cell]})"
            assert fields[7] == f"{rates[cell]:.1%} -> 100%"
        for anchor in (
            "median mining power was zero from",
            "median mining power is zero from",
            "median difficulty still changed after",
        ):
            assert f"{anchor} {baseline:%B %d}" in text


ROUND14_PAGES = [
    f.ROOT / "paper/paper.qmd",
    f.ROOT / "README.md",
    f.ROUND_14 / "README.md",
]


@pytest.mark.parametrize("path", ROUND14_PAGES, ids=["paper", "overview", "round14"])
def test_round14_dates_and_shifts(path, round14_results):
    text = path.read_text(encoding="utf-8")
    _check_round14_claims(path, text, round14_results)
    # Mutate one occurrence at a time; a correct duplicate must not mask a bad one.
    plain = text.replace("`", "").replace("*", "")
    for old, new in (
        ("May 13–14", "May 23–24"),
        ("June 5", "June 25"),
        ("May 10", "May 9"),
        ("6 days later", "6 days earlier"),
        ("20 days earlier", "30 days earlier"),
        ("May 30", "May 3"),
        ("2026-05-30", "2026-05-03"),
        ("2026-06-05", "2026-06-25"),
        ("95.3%", "92.2%"),
        ("21.88%", "15.63%"),
    ):
        for match in re.finditer(re.escape(old), plain):
            with pytest.raises(AssertionError):
                _check_round14_claims(
                    path,
                    plain[: match.start()] + new + plain[match.end() :],
                    round14_results,
                )


def test_all_generated_plates_bounds_and_no_overlap_f27():
    """All 63 main/study plates and all 5 coupled-NN plates stay inside bounds without overlaps."""
    _apply_study_rc()
    s = f.Study(f.PAPER / "inputs")
    for name, fn in f.all_plots():
        fig = fn(s)
        try:
            assert_figure_text_bounds_and_no_overlap(fig, name)
        finally:
            f.plt.close(fig)

    fc._apply_rc()
    cdata = fc.CoupledData()
    for name, fn in fc.PLOTS:
        fig = fn(cdata)
        try:
            assert_figure_text_bounds_and_no_overlap(fig, name)
        finally:
            f.plt.close(fig)


def test_prefix_clipped_layouts_fail_bounds_checker_negative_f27():
    """Negative case (AP-07): pre-fix study-42, study-44, and study-55 layouts fail the bounds test."""
    _apply_study_rc()
    s = f.Study(f.PAPER / "inputs")

    # 1. Pre-fix study-42-storm: single-line wide x-label clips past right canvas edge ("98 m...").
    fig42 = f.storm(s)
    try:
        fig42.axes[1].set_xlabel("Largest fall (from mean log drawdown, 98 markets)")
        with pytest.raises(AssertionError, match="clipped text"):
            assert_figure_text_bounds_and_no_overlap(fig42, "pre-fix-study-42")
    finally:
        f.plt.close(fig42)

    # 2. Pre-fix study-44-stormnet: box 4 at x=76, w=23 clips formula right edge past canvas.
    fig44, ax44 = f.panel(3.6, "The storm network: from the price to a position")
    try:
        f.chain(
            ax44,
            50,
            [
                (
                    1,
                    20,
                    "Shape of the price\n14 inputs, as in the\nbubble network",
                    f.BLUE,
                ),
                (26, 20, "24 + 12 units, tanh\n673 weights\n15 networks", f.BLUE),
                (51, 20, "Chance of a great\nfall in 30 days\n0% to 100%", f.RED),
                (
                    76,
                    23,
                    "Share held = usual / chance\n(max 100%), 0.20 step,\nnext close",
                    f.RED,
                ),
            ],
            27,
            8,
        )
        with pytest.raises(AssertionError, match="clipped text"):
            assert_figure_text_bounds_and_no_overlap(fig44, "pre-fix-study-44")
    finally:
        f.plt.close(fig44)

    # 3. Pre-fix study-55-sharealarm: single-line wide x-label clips right edge AND collides with left x-label.
    fig55 = f.sharealarm(s)
    try:
        fig55.axes[1].set_xlabel("Largest fall (from mean log drawdown, 54 markets)")
        with pytest.raises(AssertionError, match="clipped text|text overlap"):
            assert_figure_text_bounds_and_no_overlap(fig55, "pre-fix-study-55")
    finally:
        f.plt.close(fig55)


def test_study_45_section_refs_and_study_59_swing_legend_f27():
    """study-45 section labels match paper.qmd dynamically; study-59 Swing legend sits outside data axes."""
    _apply_study_rc()
    s = f.Study(f.PAPER / "inputs")
    sec = f.paper_sections()
    assert sec["sec-price-direction"] == "J.1"
    assert sec["sec-more"] == "J.2"
    assert sec["sec-use-strategy"] == "6.14"

    fig45 = f.atlas(s)
    try:
        texts45 = {t.get_text().strip() for t in _collect_drawn_texts(fig45)}
        for expected in ("J.1", "J.2", "6.14", "3", "4", "5.2", "5.3", "5.4", "7.1"):
            assert expected in texts45
        for stale in ("H.1", "H.2", "6.13"):
            assert stale not in texts45
    finally:
        f.plt.close(fig45)

    fig59 = f.regimes(s)
    try:
        fig59.set_dpi(200)
        fig59.canvas.draw()
        ren = fig59.canvas.get_renderer()
        a2 = fig59.axes[1]
        leg = a2.get_legend()
        assert leg is not None
        leg_bb = leg.get_window_extent(renderer=ren)
        # Top data row ("12 fresh countries") sits at y=4 in a2 data coordinates; legend must sit above axes top.
        ax_bb = a2.get_window_extent(renderer=ren)
        assert leg_bb.y0 >= ax_bb.y1 - 1.0, (
            f"study-59 Swing legend sits inside data axes: leg={leg_bb}, ax={ax_bb}"
        )
    finally:
        f.plt.close(fig59)


def test_field_guide_schematic_disclosures_f28():
    """Verify F-28 schematic caption parity and the study-69/86 fixes."""
    atlas = json.loads((f.PAPER / "atlas-specs.json").read_text(encoding="utf-8"))
    plates = atlas["plates"]
    assert len(plates) == 56
    schematic = [p for p in plates if p["panel_b_evidence_class"] == "schematic"]
    assert len(schematic) == 26

    qmd = (f.ROOT / "paper/paper.qmd").read_text(encoding="utf-8")
    # Positive case: paper.qmd discloses all 26 schematic plates in captions and prose.
    _verify_atlas_captions(plates, qmd)
    assert any(
        "26 plates" in line and "56 architectural plates" in line
        for line in qmd.splitlines()
    )

    # Negative case: removing 'schematic' from any schematic plate caption must fail.
    for stem in ("study-62-atlas", "study-86-atlas", "study-112-atlas"):
        broken = re.sub(
            rf"!\[[^\]]+\]\(figures/{stem}\.pdf\)",
            f"![Plain title without disclosure.](figures/{stem}.pdf)",
            qmd,
            count=1,
        )
        with pytest.raises(ValueError, match=stem):
            _verify_atlas_captions(plates, broken)

    # study-86 must not claim exact wiring or links from data.
    p86 = next(p for p in plates if p["study_id"] == 86)
    assert p86["panel_b_evidence_class"] == "schematic"
    svg86 = (f.PAPER / "study-86-atlas.svg").read_text(encoding="utf-8")
    for forbidden in ("Exact wiring", "Links come from data"):
        assert forbidden not in json.dumps(p86)
        assert forbidden not in svg86

    # study-69 must list 6 families and C2 terminal wealth ($2.62m), matching swing8.json.
    p69 = next(p for p in plates if p["study_id"] == 69)
    swing8 = json.loads((f.ROUND_8 / "swing8.json").read_text(encoding="utf-8"))
    expected_69 = f"${swing8['C2']['rhythm'] / 1e6:.2f}m"
    assert expected_69 == "$2.62m"
    assert "6 families" in p69["neurons_spec"]["short"]
    assert expected_69 in p69["verdict_note"]
    assert "$2.64m" not in p69["verdict_note"]


def test_coupled_settling_linearity_and_diagnostics_f29_f43():
    """F-29: study-105 unnormalized reference is strictly linear (no 35.0 clamp); F-43: cosine split & motif notes."""
    fc._apply_rc()
    cdata = fc.CoupledData()

    # F-29: study-105 reference curve must be strictly linear y == x without artificial plateau.
    fig105 = fc.plot_105_settling(cdata)
    try:
        ax_gain = fig105.axes[0]
        ref_line = next(
            ln for ln in ax_gain.lines if ln.get_label() == "Unnorm. / row-L1"
        )
        xdata, ydata = ref_line.get_xdata(), ref_line.get_ydata()
        assert np.allclose(ydata, xdata), "study-105 reference curve is not linear"
        assert float(np.max(ydata)) > 100.0, "study-105 reference curve was clamped"
    finally:
        f.plt.close(fig105)

    # F-43 #10: study-106 separates deployed saturating divisive cosine from reference CS/L1 range.
    fig106 = fc.plot_106_diagnostics(cdata)
    try:
        txt106 = "\n".join(t.get_text() for t in _collect_drawn_texts(fig106))
        assert "−0.11..+0.02" in txt106
        assert "−0.27..−0.12" in txt106
        assert "−0.27..+0.02" not in txt106
    finally:
        f.plt.close(fig106)

    # F-43 #10: study-107 and study-108 explicitly note schematic recurrent arrows.
    for fn, label in (
        (fc.plot_107_nn1_architecture, "study-107"),
        (fc.plot_108_nn2_architecture, "study-108"),
    ):
        fig = fn(cdata)
        try:
            txt = "\n".join(t.get_text() for t in _collect_drawn_texts(fig))
            assert "Schematic recurrent motif" in txt, (
                f"{label} missing schematic motif note"
            )
        finally:
            f.plt.close(fig)


def test_printed_font_sizes_at_least_6pt_and_scorecard_clean_f30():
    """F-30: every included figure in paper.qmd prints at >= 6.0pt; scorecard removes 'Figure 2' title."""
    qmd_lines = (f.ROOT / "paper/paper.qmd").read_text(encoding="utf-8").splitlines()
    textwidth_pt = 6.5 * 72.0

    def parse_dim(val):
        val = val.strip()
        if val.endswith("pt"):
            return float(val[:-2])
        if val.endswith("px"):
            return float(val[:-2]) * 0.75
        if val.endswith("in"):
            return float(val[:-2]) * 72.0
        return float(val)

    checked = []
    for idx, line in enumerate(qmd_lines, 1):
        m = re.search(r"figures/([A-Za-z0-9_.-]+)\.pdf", line)
        if not m:
            continue
        stem = m.group(1)
        svg_path = f.PAPER / f"{stem}.svg"
        svg_text = svg_path.read_text(encoding="utf-8")
        root = ET.fromstring(svg_text)
        vb = root.attrib.get("viewBox")
        vb_w = float(vb.split()[2]) if vb else parse_dim(root.attrib["width"])
        w_pt = parse_dim(root.attrib["width"])
        h_pt = parse_dim(root.attrib["height"])
        hm = re.search(r"height=([0-9.]+)in", line)
        wm = re.search(r"width=([0-9.]+)%", line)
        if hm:
            scale = (float(hm.group(1)) * 72.0) / h_pt
        elif wm:
            scale = ((float(wm.group(1)) / 100.0) * textwidth_pt) / w_pt
        else:
            scale = textwidth_pt / w_pt

        glyph_pts = [
            float(x) * 100.0 * (w_pt / vb_w)
            for x in re.findall(r"scale\(([0-9.]+)\s+-[0-9.]+\)", svg_text)
        ]
        fs_pts = [
            float(val) * (w_pt / vb_w)
            for val, _ in re.findall(
                r'font-size[:=]\s*["\']?([0-9.]+)(pt|px)?', svg_text
            )
        ]
        pts = glyph_pts + fs_pts
        assert pts, f"No font size markers found in {stem}.svg"
        eff_min = min(pts) * scale
        assert eff_min >= 6.0 - 1e-6, (
            f"paper.qmd:{idx} {stem} prints at {eff_min:.2f}pt < 6.0pt "
            f"(min_svg={min(pts):.2f}pt, scale={scale:.3f})"
        )
        checked.append(stem)

    expected = {path.stem for path in f.PAPER.glob("study-*.svg")} - {
        "study-28-strategies"
    }
    assert sorted(checked) == sorted(expected)
    assert "study-28-headline.pdf" in qmd_lines[20]
    # Glossary additions move the appendix without changing the plate.
    start = qmd_lines.index("## Full Scorecard {#sec-app-scorecard}")
    end = qmd_lines.index("## All Shapley Values {#sec-app-shapley}")
    assert sum("study-123-scorecard.pdf" in line for line in qmd_lines[start:end]) == 1
    sc_svg = (f.PAPER / "study-123-scorecard.svg").read_text(encoding="utf-8")
    assert "Figure 2" not in sc_svg


def test_f43_minor_defects_and_result_alignment():
    """F-43: verify counts, end date, histogram coverage, rounding, inequality, and line clearance."""
    _apply_study_rc()
    s = f.Study(f.PAPER / "inputs")

    # 1. study-36-bubble uses 132,182 cases (matching paper.qmd:186), not 137,018.
    fig36 = f.bubble(s)
    try:
        txt36 = "\n".join(t.get_text() for t in _collect_drawn_texts(fig36))
        assert "132,182" in txt36
        assert "137,018" not in txt36
    finally:
        f.plt.close(fig36)

    # 2 & 7. study-41-skill labels end date 2026-11-23 and keeps 'Boosted trees' clear of curve.
    skill10 = json.loads((f.ROUND_10 / "skill10.json").read_text(encoding="utf-8"))
    fig41 = f.skill(s)
    try:
        fig41.set_dpi(200)
        fig41.canvas.draw()
        ren = fig41.canvas.get_renderer()
        txt41 = "\n".join(t.get_text() for t in _collect_drawn_texts(fig41))
        assert skill10["window"][1] in txt41
        ax0 = fig41.axes[0]
        bt = next(t for t in ax0.texts if t.get_text().strip() == "Boosted trees")
        bt_bb = Text.get_window_extent(bt, renderer=ren)
        assert not _line_intersects_text_box(ax0, ax0.lines[0], bt_bb)
    finally:
        f.plt.close(fig41)

    # 3. study-43-survivors and study-48-danger include 100% of archived non-zero histogram bins.
    tb11 = json.loads((f.ROUND_11 / "textbook11.json").read_text(encoding="utf-8"))
    fig43 = f.survivors(s)
    try:
        xlo, xhi = fig43.axes[0].get_xlim()
        edges = tb11["coins"]["edges"]
        nz = [i for i, c in enumerate(tb11["coins"]["count"]) if c > 0]
        assert xlo <= edges[nz[0]] and edges[nz[-1] + 1] <= xhi
    finally:
        f.plt.close(fig43)

    fig48 = f.danger(s)
    try:
        xlo, xhi = fig48.axes[1].get_xlim()
        edges = tb11["months"]["edges"]
        nz = [i for i, c in enumerate(tb11["months"]["count"]) if c > 0]
        assert xlo <= edges[nz[0]] and edges[nz[-1] + 1] <= xhi
    finally:
        f.plt.close(fig48)

    # 4. study-58-macro rounds 0.04247 to 0.042, not 0.043.
    t13 = json.loads((f.ROUND_13 / "test13.json").read_text(encoding="utf-8"))
    expected_p = f"Holm p = {t13['fresh']['primary']['holm'][1]:.3f}"
    assert expected_p == "Holm p = 0.042"
    fig58 = f.macro(s)
    try:
        txt58 = "\n".join(t.get_text() for t in _collect_drawn_texts(fig58))
        assert expected_p in txt58
        assert "Holm p = 0.043" not in txt58
    finally:
        f.plt.close(fig58)

    # 5. study-59-regimes uses <=10% loss instead of <10% loss.
    fig59 = f.regimes(s)
    try:
        txt59 = "\n".join(t.get_text() for t in _collect_drawn_texts(fig59))
        assert "≤10% loss" in txt59
        assert "<10% loss" not in txt59
    finally:
        f.plt.close(fig59)

    # 6. study-47-growth keeps '$100' and '$75' clear of the red curve.
    fig47 = f.growth(s)
    try:
        fig47.set_dpi(200)
        fig47.canvas.draw()
        ren = fig47.canvas.get_renderer()
        ax0 = fig47.axes[0]
        for lbl in ("$100", "$75"):
            t = next(t for t in ax0.texts if t.get_text().strip() == lbl)
            bb = Text.get_window_extent(t, renderer=ren)
            assert not _line_intersects_text_box(ax0, ax0.lines[0], bb)
    finally:
        f.plt.close(fig47)

    # 8. study-60-simrepair and study-61-holdout keep text boxes/footnotes clear of plotted lines.
    for fn, nm in ((f.simrepair, "study-60"), (f.holdout, "study-61")):
        fig = fn(s)
        try:
            fig.set_dpi(200)
            fig.canvas.draw()
            ren = fig.canvas.get_renderer()
            for ax in fig.axes:
                for t in ax.texts:
                    if not t.get_text().strip():
                        continue
                    tb = (
                        t.get_bbox_patch().get_window_extent(renderer=ren)
                        if t.get_bbox_patch()
                        else Text.get_window_extent(t, renderer=ren)
                    )
                    for ln in ax.lines:
                        assert not _line_intersects_text_box(ax, ln, tb), (
                            f"{nm} text {t.get_text()[:30]!r} covers line {ln.get_label()!r}"
                        )
        finally:
            f.plt.close(fig)

    # 9. study-45-atlas keeps the legend square clear of the header bracket.
    fig45 = f.atlas(s)
    try:
        fig45.set_dpi(200)
        fig45.canvas.draw()
        ren = fig45.canvas.get_renderer()
        ax0 = fig45.axes[0]
        hdr = next(t for t in ax0.texts if "MAP OF ALL APPROACHES" in t.get_text())
        hdr_bb = Text.get_window_extent(hdr, renderer=ren)
        for ln in ax0.lines:
            assert not _line_intersects_text_box(ax0, ln, hdr_bb)
    finally:
        f.plt.close(fig45)
