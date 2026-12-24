"""Run every step for a tag, in the fixed order. A step whose output exists is skipped.

usage: run_all.py TAG [--final-only]
"""

import os
import shutil
import subprocess
import sys
import time

import data
import train

PYTHON = sys.executable
DEV = ["2017", "2018", "2019"]
TEST = [str(y) for y in range(2020, 2027)]
CONTROLS = (
    "N2+linear", "N1+linear", "N1+shuffled", "N2+shuffled", "N3+shuffled",
    "N1+share25", "N1+share50", "N2+share25", "N2+share50", "N3+solo",
)


def step(tag, log, *args, done=None):
    if done and os.path.exists(os.path.join(data.OUT, tag, done)):
        return
    t0 = time.time()
    run = subprocess.run(
        [PYTHON, *args], cwd=core_folder(), capture_output=True, text=True, check=False
    )
    with open(log, "a") as sink:
        sink.write(f"$ {' '.join(args)}\n{run.stdout}{run.stderr[-4000:]}")
        sink.write(f"[{time.time() - t0:.1f} s, exit {run.returncode}]\n")
    if run.returncode:
        raise SystemExit(f"{args} failed, see {log}")


def core_folder():
    return os.path.dirname(os.path.abspath(__file__))


def fit(tag, log, name, years):
    step(tag, log, "train.py", tag, name, *years, done=f"{name}@{years[0]}-{years[-1]}.npz")


def main():
    tag = sys.argv[1]
    folder = os.path.join(data.OUT, tag)
    os.makedirs(folder, exist_ok=True)
    log = os.path.join(folder, "run.log")
    t0 = time.time()
    if "--final-only" in sys.argv:
        # Sensitivity run: configurations and the choice for N4 come from the main run.
        shutil.copy(os.path.join(data.OUT, "real", "chosen.json"), folder)
        for name in ("N1", "N2"):
            chosen = train.chosen_configs(tag)[name]
            fit(tag, log, chosen, TEST)
        fit(tag, log, "N3", TEST)
    else:
        for name in train.CONFIGS:
            fit(tag, log, name, DEV)
        step(tag, log, "evaluate.py", tag, "select-config", done="chosen.json")
        fit(tag, log, "N3", DEV)
        step(tag, log, "evaluate.py", tag, "select-n4", done="n4.json")
        for name in ("N1", "N2"):
            fit(tag, log, train.chosen_configs(tag)[name], TEST)
        fit(tag, log, "N3", TEST)
        for name in CONTROLS:
            fit(tag, log, name, TEST)
    step(tag, log, "evaluate.py", tag, "verdict")
    with open(log, "a") as sink:
        sink.write(f"ALL DONE in {time.time() - t0:.0f} s\n")


if __name__ == "__main__":
    main()
