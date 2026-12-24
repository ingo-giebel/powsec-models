"""Check the published research programs and run them again.

    run.py verify                          compare every file with the hashes in provenance.csv
    run.py start                           show that every program starts without any data
    run.py prepare WORK [--inputs DIR]     lay out programs and downloaded data as they were
    run.py list                            show the steps
    run.py step WORK NAME [NAME ...]       run steps ("offline" runs all that need no network)
    run.py compare WORK                    compare new results with the published ones

The programs keep their original form, so they expect their original folders. WORK is a new
directory with that structure. The checks of other people's work use one more package:

    uv run --project programs/python --locked --with statsmodels==0.15.0 python research/run.py start
"""

import argparse
import csv
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parent
FM = "forecast-models"
BUNDLE = "m3-prep/20261223-backtest-bundle-v210"
FOLD = "m4-revision/independent-read-3/fold"
DIRECTION, HORIZON, ADAPTIVE = (
    f"{FM}/round3-{n}" for n in ("direction", "horizon", "adaptive")
)
AUDIT = f"{FM}/rebuild3-b"
FIRST_RUN = {"SKIP_FLAT": "0"}

# name: (folder, arguments, file for the printed output, extra environment)
OFFLINE = {
    "first-comparison": ("forecast-study", ["study.py", "../repository", f"../{BUNDLE}", "results.json"], None, {}),
    "first-comparison-posthoc": ("forecast-study", ["posthoc.py", "../repository", f"../{BUNDLE}"], "posthoc.log", {}),
    "first-comparison-corrected": ("forecast-study-r2", ["study.py", "../repository-r2", "../repository/paper/figures/inputs", "results.json"], None, {}),
    "first-comparison-corrected-posthoc": ("forecast-study-r2", ["posthoc.py", "../repository-r2", "../repository/paper/figures/inputs"], "posthoc.log", {}),
    "check-first-comparison": ("forecast-study/rebuild", ["rebuild.py"], None, {}),
    "check-first-comparison-compare": ("forecast-study/rebuild", ["compare.py"], "compare.log", {}),
    "round-1-development": (FM, ["models.py", "../repository", "results.json"], None, {}),
    "round-1-confirmation-coinbase": (FM, ["confirm.py", "../repository", "coinbase"], None, {}),
    "round-1-confirmation-bitstamp": (FM, ["confirm.py", "../repository", "bitstamp"], None, {}),
    "round-2": (FM, ["round2/run2.py"], None, {}),
    "check-price-record-2011": (f"{FM}/price-record-2011", ["round2/run2.py"], None, {}),
    "check-one-year-rules": (FOLD, ["year_benchmark.py"], None, {}),
    "check-one-year-rules-2": (FOLD, ["year_benchmark2.py"], None, {}),
    "check-rounds-1-and-2-blind": (f"{FM}/rebuild2", ["rebuild.py"], "blind.txt", {}),
    "check-rounds-1-and-2": (f"{FM}/rebuild2", ["reconciled.py"], "matched.txt", {}),
    "check-rounds-1-and-2-family": (f"{FM}/rebuild2", ["family.py"], "family.txt", {}),
    "check-rounds-1-and-2-blocks": (f"{FM}/rebuild2", ["refine.py"], "refine.txt", {}),
    "check-rounds-1-and-2-look-ahead": (f"{FM}/rebuild2", ["public_check.py"], "public.txt", {}),
    "round-3-direction": (DIRECTION, ["scripts/run.py", "real", "data", "results.json"], None, {}),
    "round-3-direction-posthoc": (DIRECTION, ["scripts/posthoc.py", "data", "posthoc.json"], None, {}),
    "round-3-direction-amended": (DIRECTION, ["scripts/amend2.py", "data", "results.json", "amend2.json"], None, {}),
    "round-3-horizon-replicate": (HORIZON, ["scripts/replicate.py"], "replication.txt", {}),
    "round-3-horizon-reach": (HORIZON, ["scripts/part1.py", "part1.json"], None, {}),
    "round-3-horizon-reach-first-run": (f"{HORIZON}-first", ["scripts/part1.py", "part1.json"], None, {}),
    "round-3-networks-first-run": (HORIZON, ["scripts/part2.py", "first-run.json"], None, FIRST_RUN),
    "round-3-networks-diagnose": (HORIZON, ["scripts/diagnose.py"], None, FIRST_RUN),
    "round-3-networks-amended": (HORIZON, ["scripts/part2.py", "amended-run.json"], None, {}),
    "round-3-networks-strict-first": (HORIZON, ["scripts/strict.py", "first-run.json", "strict-first.json"], None, FIRST_RUN),
    "round-3-networks-strict-amended": (HORIZON, ["scripts/strict.py", "amended-run.json", "strict-amended.json"], None, {}),
    "round-3-horizon-look-ahead": (HORIZON, ["scripts/lookahead.py", "lookahead.json"], None, {}),
    "round-3-horizon-extras": (HORIZON, ["scripts/extras.py"], None, {}),
    "round-3-horizon-switch": (HORIZON, ["scripts/switch.py"], None, {}),
    "round-3-adaptive": (ADAPTIVE, ["scripts/run.py", "real"], None, {}),
    "round-3-adaptive-posthoc": (ADAPTIVE, ["scripts/posthoc.py"], None, {}),
    "round-3-adaptive-look-ahead": (ADAPTIVE, ["scripts/run.py", "leak"], None, {}),
    "check-round-3-second-program": (f"{FM}/rebuild3-a", ["rebuild.py"], "rebuild.log", {}),
    "check-round-3-second-program-direction": (f"{FM}/rebuild3-a", ["direction.py"], "direction.log", {}),
    "check-round-3-second-program-difficulty": (f"{FM}/rebuild3-a", ["difficulty.py"], "difficulty.log", {}),
    "check-round-3-audit-corrections": (AUDIT, ["audit.py"], "audit.log", {}),
    "check-round-3-audit-directions": (AUDIT, ["directions.py"], "directions.log", {}),
    "check-round-3-audit-targets": (AUDIT, ["targets.py"], "targets.log", {}),
    "check-round-3-audit-risk": (AUDIT, ["risk.py"], "risk.log", {}),
    "check-round-3-audit-bands": (AUDIT, ["bands.py"], "bands.log", {}),
    "check-round-3-audit-stress": (AUDIT, ["stress.py"], "stress.log", {}),
    "check-round-3-audit-candles": (AUDIT, ["candles.py"], "candle.log", {}),
}  # fmt: skip
NETWORK = {
    "round-1-fetch": (FM, ["fetch_history.py"], None, {}),
    "round-1-fetch-bitstamp": (FM, ["fetch_bitstamp.py"], None, {}),
    "round-1-later-periods": (FM, ["extend.py", "../repository"], "extend.log", {}),
    "round-1-figure-inputs": (FM, ["figure_inputs.py"], None, {}),
    "round-3-direction-fetch": (DIRECTION, ["scripts/fetch.py", "data", ".."], None, {}),
    "round-3-networks-fetch": (HORIZON, ["scripts/fetch.py"], None, {}),
    "round-3-adaptive-fetch": (ADAPTIVE, ["scripts/fetch.py"], None, {}),
}  # fmt: skip
STEPS = OFFLINE | NETWORK
# A program without data must stop at a missing file, argument or connection, never earlier.
STOPS = (
    "FileNotFoundError",
    "URLError",
    "IndexError",
    "KeyError: 'height'",
    "ValueError: not enough values",
)
# Plans grew only at the end, so an earlier logged hash belongs to the first bytes of the file.
SEALS = (
    ("first-comparison/PLAN.txt", None, "5014ec7bef231e46358c1705f0bc520789278282744101f707c711e8bccbbe08"),
    ("round-1/PLAN.txt", None, "8f9e3dafde16f9483182af04e61f3de3104d29cae3b511a74e21cf27ff92fe3e"),
    ("round-1/PLAN-CONFIRMATION.txt", 1336, "e3213a0436f7a97491a245b076693ddedf659f4717c9fd0bc3c6a2868a8bd17a"),
    ("round-1/PLAN-CONFIRMATION.txt", None, "cbdfbe07648780fe68bc2e4322af8a5b0c35b3710a66eecbcf105a61562035d6"),
    ("round-2/PLAN.txt", None, "d312654d862bee4d5652dc973e1e3056df1828f5b0952a60a1c395c2a1c6013a"),
    ("round-3-direction/PLAN-FIRST-SEALED.txt", None, "3ee58794712315cd43ec0e1573e986ad8430e545896be44fcc64728400dbb79a"),
    ("round-3-direction/PLAN.txt", 13704, "88d1eb090f4b348ed765f3cb309f7f2ed33d97232d9ee1d692402351d76d2564"),
    ("round-3-horizon/PLAN.txt", 10702, "64659845a96ba099d61aa38b2f7b34c89ba3290eceed5baef82132b180fd4c7b"),
    ("round-3-horizon/PLAN.txt", 11658, "986a2ab61c1e2d7a43532c4a95bc4e047c99834124dee4588ef6486b570411f9"),
    ("round-3-horizon/PLAN.txt", 12861, "41b7bfdb9c5756492cded52dd79c644e9e460a5f602bad3c5d0efd24e42446bd"),
)  # fmt: skip
CORRECTED = "btc-spot-and-ai-index-daily-2023-2026"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def table(name):
    with (HERE / name).open(newline="") as file:
        return list(csv.DictReader(file))


def verify():
    """Published bytes, and the original bytes where only the JSON indentation changed."""
    bad, rows = [], table("provenance.csv")
    for row in rows:
        data = (HERE / row["file"]).read_bytes()
        if digest(data) != row["published_sha256"]:
            bad.append(f"{row['file']}: differs from provenance.csv")
        if (
            row["change"] == "none"
            and row["original_sha256"] != row["published_sha256"]
        ):
            bad.append(f"{row['file']}: called unchanged, but the hashes differ")
        if row["change"] == "indentation only":
            text = json.dumps(json.loads(data), indent=1)
            if row["original_sha256"] not in (
                digest(text.encode()),
                digest(f"{text}\n".encode()),
            ):
                bad.append(f"{row['file']}: the original cannot be restored")
    known = {row["file"] for row in rows}
    own = {
        "register.json",
        "run.py",
        "register.py",
        "inputs.csv",
        "provenance.csv",
        "round-1/fetch_bitstamp.py",
    }
    for path in sorted(HERE.rglob("*")):
        name = path.relative_to(HERE).as_posix()
        if (
            path.is_file()
            and path.suffix not in (".md", ".pyc")
            and name not in known | own
        ):
            bad.append(f"{name}: not listed in provenance.csv")
    for name, size, seal in SEALS:
        if digest((HERE / name).read_bytes()[:size]) != seal:
            bad.append(
                f"{name}: the first {size or 'all'} bytes do not match the hash in PLANS.md"
            )
    print(
        "\n".join(bad)
        or f"{len(rows)} files agree with provenance.csv, {len(SEALS)} plan hashes agree"
    )
    return bool(bad)


def link(target, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.symlink_to(target)


def prepare(work, inputs=None):
    """Original folders with the programs, links to this repository and, if given, the data."""
    if work.exists() and any(work.iterdir()):
        raise SystemExit(f"{work} is not empty")
    for row in table("provenance.csv"):
        for name in filter(None, row["work_path"].split(";")):
            path = work / name
            path.parent.mkdir(parents=True, exist_ok=True)
            if path.suffix == ".py":
                path.write_bytes((HERE / row["file"]).read_bytes())
    (work / FM / "fetch_bitstamp.py").write_bytes(
        (HERE / "round-1/fetch_bitstamp.py").read_bytes()
    )
    for folder in (
        "history",
        "round3-direction/data",
        "round3-horizon/data",
        "round3-adaptive/data",
    ):
        (work / FM / folder).mkdir(parents=True, exist_ok=True)
    link(REPOSITORY, work / "repository")
    # The first comparison read the price file under its old name; r2 corrects one day.
    for path in sorted((REPOSITORY / "data").glob("*-2026.json")):
        source = (
            path.with_name(f"{CORRECTED}-r2.json") if path.stem == CORRECTED else path
        )
        link(source, work / "repository-r2/data" / path.name)
    # The first run also used the backtest file with the wrong price of November 13, 2026.
    text = (REPOSITORY / "paper/figures/inputs/hindcast-daily-summary.csv").read_bytes()
    old = text.replace(b"2026-11-13,68236.54,", b"2026-11-13,64113.26,")
    old = old.replace(b",29.21844200074074,", b",27.45288035982498,")
    (work / BUNDLE).mkdir(parents=True)
    (work / BUNDLE / "hindcast-daily-summary.csv").write_bytes(old)
    if inputs is None:
        return
    for row in table("inputs.csv"):
        source, target = inputs / row["file"], work / row["file"]
        if not source.exists():
            print("missing", row["file"])
            continue
        data = source.read_bytes()
        if digest(data) != row["sha256"]:
            print("differs from the file we used:", row["file"])
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)


def price_record(work):
    """Data of round 2 with a high of $2.75 instead of $15.00 on November 25, 2011."""
    place = work / FM / "price-record-2011/round2"
    rows = json.loads((work / FM / "round2/bitstamp.json").read_text())
    rows["2011-11-25"][1] = 2.75
    (place / "bitstamp.json").write_text(json.dumps(rows))
    if not (place / "cm.json").exists():
        link(work.resolve() / FM / "round2/cm.json", place / "cm.json")


def both_runs(work):
    """The audit read both runs on other networks from one file."""
    runs = {
        f"part2 {k}": json.loads((work / HORIZON / f"{k}.json").read_text())
        for k in ("first-run", "amended-run")
    }
    (work / HORIZON / "results.json").write_text(json.dumps(runs))


def step(work, names):
    if names == ["offline"]:
        names = list(OFFLINE)
    for name in names:
        folder, arguments, output, extra = STEPS[name]
        if name == "check-price-record-2011":
            price_record(work)
        if name == "check-round-3-audit-corrections":
            both_runs(work)
        run = subprocess.run(
            [sys.executable, "-B", *arguments],
            cwd=work / folder,
            env=os.environ | extra,
            capture_output=True,
            check=False,
            text=True,
        )
        (work / folder / (output or f"{name}.out")).write_text(run.stdout)
        print("done" if run.returncode == 0 else "FAILED", name, flush=True)
        if run.returncode:
            print(run.stderr[-1500:])
            return True
    return False


def lines(text):
    return [line.rstrip() for line in text.rstrip().splitlines()]


def compare(work):
    """Every published result that has a counterpart in WORK."""
    differ = False
    for row in table("provenance.csv"):
        path = work / row["work_path"].split(";")[0]
        if not row["work_path"] or path.suffix == ".py":
            continue
        published = HERE / row["file"]
        if not path.exists():
            state = "not computed"
        elif path.suffix == ".json":
            same = json.loads(path.read_text()) == json.loads(published.read_text())
            state = "identical" if same else "DIFFERENT"
        else:
            new, old = lines(path.read_text()), lines(published.read_text())
            rest = iter(new)
            state = "identical" if new == old else "DIFFERENT"
            if new != old and all(line in rest for line in old):
                state = "identical, with extra lines"
        differ |= state == "DIFFERENT"
        print(f"{row['file']}: {state}")
    return differ


def start():
    """Run every program without data and without a network connection."""
    bad = 0
    closed = {f"{k}_proxy": "http://127.0.0.1:9" for k in ("http", "https")}
    with tempfile.TemporaryDirectory() as name:
        work = Path(name) / "work"
        prepare(work)
        programs = [r for r in table("provenance.csv") if r["file"].endswith(".py")]
        for row in programs:
            path = work / row["work_path"].split(";")[0]
            guarded = "__name__" in path.read_text()
            command = ["-c", f"import {path.stem}"] if guarded else [path.name]
            folder = path.parent
            if not guarded and folder.name in ("scripts", "round2"):
                folder, command = folder.parent, [f"{folder.name}/{path.name}"]
            run = subprocess.run(
                [sys.executable, "-B", *command],
                cwd=folder,
                env=os.environ | closed,
                capture_output=True,
                check=False,
                text=True,
                timeout=300,
            )
            last = (run.stderr.strip().splitlines() or [""])[-1]
            good = run.returncode == 0 or any(s in last for s in STOPS)
            bad += not good
            reason = "imported" if guarded else last[:70] or "ran"
            print(
                "starts" if good else "BROKEN",
                row["file"],
                "-",
                reason if good else last,
            )
    print(f"{len(programs) - bad} of {len(programs)} programs start")
    return bool(bad)


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("verify", "start", "list"):
        commands.add_parser(name)
    for name in ("prepare", "step", "compare"):
        commands.add_parser(name).add_argument("work", type=Path)
    commands.choices["prepare"].add_argument("--inputs", type=Path)
    commands.choices["step"].add_argument(
        "names", nargs="+", choices=["offline", *STEPS]
    )
    a = parser.parse_args()
    if a.command == "verify":
        return verify()
    if a.command == "start":
        return start()
    if a.command == "list":
        for name in STEPS:
            print(name, "(network)" if name in NETWORK else "")
        return False
    if a.command == "prepare":
        return prepare(a.work, a.inputs)
    return step(a.work, a.names) if a.command == "step" else compare(a.work)


if __name__ == "__main__":
    sys.exit(main())
