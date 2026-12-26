"""Run the frozen release experiment. The model and accounting live in Rust."""

import argparse
import concurrent.futures
import hashlib
import json
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CONFIG = ROOT / "configuration/coupled-nn-policy.json"
BINARY = ROOT / "programs/rust/target/release/powsec-cli"
SEEDS = ("01", "02", "03")
# Name: (panel, policy override). Never select a seed or setting on performance.
CASES = {
    "full": ("proxy", {}),
    "frozen": ("proxy", {"online_test_learning_scale": 0.0}),
    "naive": ("proxy", {"naive": True}),
    "no_normalization": ("proxy", {"normalize": False}),
    "reservoir": (
        "proxy",
        {
            "static_reservoir": True,
            "neurogenesis_fraction": 0.0,
            "synapse_prune_fraction": 0.0,
        },
    ),
    "standard": ("standard", {}),
    "shy": ("shy", {}),
    "start_2013": ("proxy", {"train_start_date": "2013-07-01"}),
    "start_2015": ("proxy", {"train_start_date": "2015-01-02"}),
    "mask_only": ("proxy", {"mask_only": True}),
    "cut": ("cut", {"test_end_date": "2022-12-30"}),
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n")


def execute(work, binary, case, seed):
    name, changes = CASES[case]
    panel = work / f"{name}.csv"
    stem = f"{case}-{seed}"
    config = work / f"{stem}-policy.json"
    p = json.loads(CONFIG.read_text()) | changes | {"seed_hex": seed * 32}
    save(config, p)
    t0 = time.perf_counter()
    result = subprocess.run(
        [binary, "coupled-nn", "--config", config, "--panel", panel],
        stdout=subprocess.PIPE,
        check=True,
    )
    elapsed = time.perf_counter() - t0
    data = json.loads(result.stdout)
    if (data["config_sha256"], data["dataset_manifest_sha256"], data["seed_hex"]) != (
        digest(config),
        digest(panel),
        seed * 32,
    ):
        raise ValueError(f"provenance failure: {stem}")
    if (
        data["daily"][0]["date"] != p["test_start_date"]
        or data["daily"][-1]["date"] != p["test_end_date"]
    ):
        raise ValueError(f"test date coverage failure: {stem}")
    (work / f"{stem}.json").write_bytes(result.stdout)
    print(stem, round(elapsed, 3), "seconds", flush=True)
    return stem, elapsed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--work", type=Path, required=True, help="external panel and receipt directory"
    )
    parser.add_argument("--binary", type=Path, default=BINARY)
    parser.add_argument("--jobs", type=int, default=6)
    args = parser.parse_args()
    runs = {}
    t0 = time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        jobs = [
            pool.submit(execute, args.work, args.binary, case, seed)
            for case in CASES
            for seed in SEEDS
        ]
        for job in concurrent.futures.as_completed(jobs):
            name, elapsed = job.result()
            runs[name] = elapsed
    save(
        args.work / "timings.json",
        {
            "seconds": dict(sorted(runs.items())),
            "batch_seconds": time.perf_counter() - t0,
            "parallelism": args.jobs,
            "binary_sha256": digest(args.binary),
        },
    )


if __name__ == "__main__":
    main()
