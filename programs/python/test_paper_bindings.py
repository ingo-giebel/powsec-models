"""Bind the Abstract, its description, tbl-value, and tbl-joint to stored result files.

The data file paper-bindings.toml names the source and the rounding rule of each number. Counts of
appendices and textbook sections come from the headings of the manuscript.
"""

from __future__ import annotations

import ast
import csv
import json
import math
import re
import subprocess
import sys
import tomllib
from datetime import date
from functools import cache
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SPEC = tomllib.loads(
    (ROOT / "programs/python/paper-bindings.toml").read_text(encoding="utf-8")
)
QMD = (ROOT / "paper/paper.qmd").read_text(encoding="utf-8")
DESCRIPTION = json.loads((ROOT / "paper/.zenodo.json").read_bytes())["description"]
WORDS = [
    "zero",
    "one",
    "two",
    "three",
    "four",
    "five",
    "six",
    "seven",
    "eight",
    "nine",
    "ten",
    "eleven",
    "twelve",
]


def signed_percent(value: float) -> str:
    return f"{100 * value:+.0f}"


def month_day(value: str) -> str:
    day = date.fromisoformat(value)
    return f"{day:%B} {day.day}"


FORMATS = {
    "usd": lambda v: f"{round(v):,}",
    "usd3": lambda v: f"{round(v, 2 - math.floor(math.log10(v))):,.0f}",
    "usd_k": lambda v: f"{round(v, -3):,.0f}",
    "usd_10k": lambda v: f"{round(v, -4):,.0f}",
    "million1": lambda v: f"{v / 1e6:.1f}",
    "million2": lambda v: f"{v / 1e6:.2f}",
    "int": lambda v: str(int(v)),
    "word": lambda v: WORDS[int(v)],
    "text": str,
    "pct1": lambda v: f"{100 * v:.1f}",
    "pct2": lambda v: f"{100 * v:.2f}",
    "size0": lambda v: f"{100 * abs(v):.0f}",
    "gain": signed_percent,
    "fall": lambda v: f"\u2212{100 * abs(v):.0f}%",
    "fixed1": lambda v: f"{v:.1f}",
    "fixed2": lambda v: f"{v:.2f}",
    "p": lambda v: f"{v:.3f}" if v < 0.1 else f"{v:.2f}",
    "month_day": month_day,
    "day": lambda v: str(date.fromisoformat(v).day),
    "long_date": lambda v: f"{month_day(v)}, {date.fromisoformat(v).year}",
}


@cache
def load(source: str):
    path = ROOT / SPEC["sources"][source]
    if source == "null":
        report = subprocess.check_output(
            [sys.executable, "-B", str(path), "--json"], cwd=ROOT, encoding="utf-8"
        )
        return json.loads(report)
    if path.suffix == ".json":
        return json.loads(path.read_bytes())
    if path.suffix == ".csv":
        with path.open(encoding="utf-8", newline="") as handle:
            return list(csv.DictReader(handle))
    return path.read_text(encoding="utf-8")


def follow(data, path: list):
    for step in path:
        if isinstance(step, dict):
            matches = [row for row in data if step.items() <= row.items()]
            assert len(matches) == 1, f"Selector {step} matches {len(matches)} rows"
            data = matches[0]
        else:
            data = data[step]
    return data


def only_match(pattern: str, text: str) -> re.Match:
    matches = list(re.finditer(pattern, text))
    assert len(matches) == 1, f"{pattern!r} matches {len(matches)} times"
    return matches[0]


def appendix_headings(qmd: str) -> list[str]:
    """Level-two headings after the appendix mark, without the unnumbered back matter."""
    parts = re.split(r"(?m)^\\appendix$", qmd)
    assert len(parts) == 2, "Expected one appendix mark"
    headings = re.findall(r"(?m)^## (.+)$", parts[1])
    return [heading for heading in headings if ".unnumbered" not in heading]


def subsection_headings(qmd: str, section: str) -> list[str]:
    """Level-three headings of the level-two section that has the identifier."""
    start = only_match(rf"(?m)^## .*\{{#{re.escape(section)}[ }}].*$", qmd).end()
    body = re.split(r"(?m)^## ", qmd[start:], maxsplit=1)[0]
    return re.findall(r"(?m)^### (.+)$", body)


def compound(yearly: dict, years: list[str]) -> float:
    return math.prod(1 + yearly[year] for year in years) - 1


def bitcoin_years(rows: list[dict], years: list[str]) -> float:
    """Compound Bitcoin's daily returns by the year in which each return is earned."""
    days = [row["held_from_close_of"] for row in rows]
    # The last decision is held to the end of the evaluation, in the same year.
    earned = days[1:] + [days[-1]]
    return (
        math.prod(
            1 + float(row["bitcoin_next_day_pct"]) / 100
            for row, day in zip(rows, earned, strict=True)
            if day[:4] in years
        )
        - 1
    )


def stored(spec: dict):
    """The unformatted value that a binding names."""
    op = spec.get("op")
    if op == "ratio":
        numerator, denominator = (stored(item) for item in spec["of"])
        return numerator / denominator
    if op == "days_between":
        first, last = (date.fromisoformat(stored(item)) for item in spec["of"])
        return (last - first).days
    if op == "holm_family":
        return len(
            {
                name
                for item in spec["of"]
                for name, entry in follow(load(item["source"]), item["path"]).items()
                if "holm_chimp" in entry
            }
        )
    data = load(spec["source"])
    if op == "appendix_count":
        return len(appendix_headings(data))
    if op == "appendix_last":
        return chr(ord("A") + len(appendix_headings(data)) - 1)
    if op == "subsection_count":
        return len(subsection_headings(data, spec["section"]))
    if op == "list_length":
        assigned = [
            node.value
            for node in ast.parse(data).body
            if isinstance(node, ast.Assign)
            and any(getattr(t, "id", None) == spec["name"] for t in node.targets)
        ]
        assert len(assigned) == 1, spec["name"]
        return len(ast.literal_eval(assigned[0]))
    if op == "both_failed":
        verdicts = only_match(spec["pattern"], data).groups()
        assert verdicts == ("False", "False"), f"A primary test passed: {verdicts}"
        return "both"
    if op == "stage_sum":
        rows = [row for row in data if row["stage_id"] in spec["stages"]]
        assert len(rows) == len(spec["stages"]), spec["stages"]
        return sum(int(row[spec["column"]]) for row in rows)
    if op == "stage_count":
        return sum(row["stage_id"] != "TOTAL" for row in data)
    if op == "bitcoin_years":
        return bitcoin_years(data, spec["years"])
    if op in ("joint_years", "leading_years"):
        joint = data["extra"]["years"]
        if op == "joint_years":
            return compound(joint, spec["years"])
        against = data["extra"]["against_leading"]["years"]
        leading = {y: (1 + joint[y]) / (1 + against[y]) - 1 for y in spec["years"]}
        return compound(leading, spec["years"])
    if "row" in spec:
        cell = follow(data, [spec["row"], spec["column"]])
        if "pattern" in spec:
            return only_match(spec["pattern"], cell)[1]
        return float(cell)
    if "pattern" in spec:
        return float(only_match(spec["pattern"], data)[1])
    value = follow(data, spec["path"])
    if op == "count_keys":
        return len(set(value) - set(spec["without"]))
    if op == "length":
        return len(value)
    if op == "count_lost":
        return sum(
            not channel["both_vs_persistence"]["strictly_lower"]
            for channel in value.values()
        )
    if op == "days_out":
        return value
    assert op is None, f"Unknown operation {op}"
    return value


def formatted(spec: dict) -> str:
    value = stored(spec)
    if spec.get("op") == "days_out":
        return f"{round(value['out'] * value['days'])} of {value['days']}"
    if spec["format"] == "times":
        times = math.ceil(value)
        assert times - value <= 0.5, f"{value:.2f} is not almost {times}"
        return WORDS[times]
    return FORMATS[spec["format"]](value)


def render(template: str) -> str:
    return re.sub(r"\{(\w+)\}", lambda m: formatted(SPEC["values"][m[1]]), template)


def abstract_prose(qmd: str) -> str:
    """The text of the Abstract before the title figure."""
    block = only_match(r"(?ms)^abstract: \|\n(.*?)^keywords:", qmd)[1]
    prose, figure, _ = block.partition("\\vspace{-6pt}")
    assert figure, "Missing title figure after the Abstract"
    return " ".join(prose.split()).replace("**", "").replace('"', "")


def check_prose(text: str, section: dict) -> int:
    """Every bound sentence is present once, and no other number is left."""
    rest = text
    bound = 0
    for template in section["templates"]:
        sentence = render(template)
        assert text.count(sentence) == 1, f"Not found exactly once: {sentence}"
        rest = rest.replace(sentence, " ")
        bound += len(re.findall(r"\{\w+\}", template))
    for constant in section["constants"]:
        assert constant in rest, f"Stale constant: {constant}"
        rest = rest.replace(constant, " ")
    unbound = re.findall(r"\S*\d\S*", rest)
    assert not unbound, f"Numbers without a binding: {unbound}"
    return bound


def table_cells(qmd: str, label: str) -> tuple[list[str], list[list[str]], str]:
    """Header, body rows, and caption of the pipe table above `{#label`."""
    lines = qmd.splitlines()
    found = [i for i, line in enumerate(lines) if f"{{#{label} " in line]
    assert len(found) == 1, f"Expected one caption for {label}"
    end = found[0] - 1
    while not lines[end].strip():
        end -= 1
    start = end
    while lines[start].startswith("|"):
        start -= 1
    table = [
        [cell.strip() for cell in line.strip("|").split("|")]
        for line in lines[start + 1 : end + 1]
    ]
    assert len(table) > 2, f"No table above {label}"
    return table[0], table[2:], lines[found[0]]


def value_row(row: dict) -> list[str]:
    columns = SPEC["tables"]["tbl-value"]["columns"]
    cells = []
    for column in columns:
        if column["key"] == "final" and "final" in row:
            source = row["final"]
        else:
            path = ["value", row["entry"], column["key"]]
            source = {"source": row["source"], "path": path}
        entry = load(source["source"])
        if "missing" in column and column["key"] not in follow(
            entry, source["path"][:-1]
        ):
            cells.append(column["missing"])
            continue
        text = formatted(source | {"format": column["format"]})
        cells.append(column.get("cell", "{}").format(text))
    return cells


def joint_row(row: list) -> list[str]:
    return [
        spec
        if isinstance(spec, str)
        else spec.get("cell", "{}").format(formatted(spec))
        for spec in row
    ]


def check_table(qmd: str, label: str) -> int:
    """Every row and cell of the table equals the formatted stored values."""
    spec = SPEC["tables"][label]
    header, body, caption = table_cells(qmd, label)
    assert header == spec["header"], header
    names = [row[0].replace("*", "") for row in body]
    assert names == list(spec["rows"]), f"{label} rows: {names}"
    build = value_row if label == "tbl-value" else joint_row
    bound = 0
    for name, row in zip(names, body, strict=True):
        expected = build(spec["rows"][name])
        printed = row[1:]
        assert printed == expected, f"{label}, {name}: {printed} != {expected}"
        bound += sum(cell != "–" for cell in expected)
    for template in SPEC.get("captions", {}).get(label, {}).get("templates", []):
        sentence = render(template)
        assert caption.count(sentence) == 1, f"{label} caption: {sentence}"
        bound += len(re.findall(r"\{\w+\}", template))
    return bound


def check_paper(qmd: str) -> int:
    return check_prose(abstract_prose(qmd), SPEC["abstract"]) + sum(
        check_table(qmd, label) for label in SPEC["tables"]
    )


def check_description(description: str) -> int:
    return check_prose(description, SPEC["description"])


def test_abstract_and_tables_match_the_stored_results():
    assert check_paper(QMD) > 0


def test_zenodo_description_matches_the_stored_results():
    assert check_description(DESCRIPTION) > 0


def test_every_named_value_is_used():
    text = json.dumps(
        [SPEC["abstract"], SPEC["description"], SPEC["captions"]], ensure_ascii=False
    )
    used = set(re.findall(r"\{(\w+)\}", text))
    assert used == set(SPEC["values"]), used ^ set(SPEC["values"])


def change_one_digit(text: str, position: int) -> str:
    digit = int(text[position])
    return text[:position] + str((digit + 1) % 10) + text[position + 1 :]


def value_spans(template: str, text: str, offset: int) -> list[tuple[int, int]]:
    """Ranges of the bound values of one sentence in `text`, which starts at `offset`."""
    parts = re.split(r"\{(\w+)\}", template)
    literal = [re.escape(part) for part in parts[::2]]
    values = [f"({re.escape(formatted(SPEC['values'][n]))})" for n in parts[1::2]]
    pattern = "".join(a + b for a, b in zip(literal, values + [""], strict=True))
    pattern = pattern.replace(r"\ ", r"\s+").replace("random", r'"?random')
    matches = list(re.finditer(pattern, text))
    assert len(matches) == 1, f"Cannot locate in the source: {pattern}"
    return [
        (offset + matches[0].start(group), offset + matches[0].end(group))
        for group in range(1, len(values) + 1)
    ]


def bound_spans(qmd: str) -> list[tuple[int, int]]:
    """Character ranges of qmd that hold bound numbers or number words."""
    block = re.search(r"(?ms)^abstract: \|\n.*?\\vspace\{-6pt\}", qmd)
    spans = [
        span
        for template in SPEC["abstract"]["templates"]
        for span in value_spans(template, block[0], block.start())
    ]
    for label in SPEC["tables"]:
        _, body, caption = table_cells(qmd, label)
        for template in SPEC["captions"].get(label, {}).get("templates", []):
            spans += value_spans(template, caption, qmd.index(caption))
        for row in body:
            line = "| " + " | ".join(row) + " |"
            offset = qmd.index(line) + len("| " + row[0] + " | ")
            for cell in row[1:]:
                if cell != "–":
                    spans.append((offset, offset + len(cell)))
                offset += len(cell) + len(" | ")
    return spans


def test_each_changed_bound_number_fails():
    """Negative self-check: change one bound digit or number word at a time."""
    spans = bound_spans(QMD)
    # Every bound value of the Abstract, the tables, and their captions has one range.
    assert len(spans) == check_paper(QMD)
    for start, end in spans:
        digits = [start + m.start() for m in re.finditer(r"\d", QMD[start:end])]
        mutants = [change_one_digit(QMD, position) for position in digits]
        for changed in mutants or [QMD[:start] + "several" + QMD[end:]]:
            assert changed != QMD
            with pytest.raises(AssertionError):
                check_paper(changed)


@pytest.mark.parametrize(
    ("label", "printed", "changed"),
    [
        ("tbl-value", "for 17 strategies", "for 18 strategies"),
        ("tbl-value", "joint model for 21", "joint model for 22"),
        ("tbl-value", "\\$2.72 million", "\\$9.99 million"),
        ("tbl-joint", "December 23, 2026", "December 22, 2026"),
    ],
)
def test_changed_caption_number_fails(label, printed, changed):
    _, _, caption = table_cells(QMD, label)
    assert caption.count(printed) == 1
    mutant = QMD.replace(caption, caption.replace(printed, changed))
    with pytest.raises(AssertionError, match=f"{label} caption"):
        check_paper(mutant)


def test_each_changed_description_number_fails():
    for match in re.finditer(r"\d", DESCRIPTION):
        with pytest.raises(AssertionError):
            check_description(change_one_digit(DESCRIPTION, match.start()))


@pytest.mark.parametrize(
    ("printed", "changed"),
    [
        ("The 23 appendices", "The 24 appendices"),
        ("(A–W)", "(A–V)"),
        ("a 15-section textbook", "a 16-section textbook"),
    ],
)
def test_changed_structural_count_fails(printed, changed):
    assert DESCRIPTION.count(printed) == 1
    with pytest.raises(AssertionError, match="Not found exactly once"):
        check_description(DESCRIPTION.replace(printed, changed))


def test_structural_counts_follow_the_headings():
    text = (
        "## Body\n### Not a textbook section\n\\appendix\n"
        "## Textbook {#sec-app-book}\n### One\n### Two\n"
        "## Terms\n### Not a textbook section\n"
        "## References {#sec-refs .unnumbered}\n"
    )
    assert appendix_headings(text) == ["Textbook {#sec-app-book}", "Terms"]
    assert subsection_headings(text, "sec-app-book") == ["One", "Two"]


def test_new_unbound_number_fails():
    changed = QMD.replace("abstract: |\n", "abstract: |\n  It gained 12% more.\n", 1)
    with pytest.raises(AssertionError, match="Numbers without a binding"):
        check_paper(changed)
