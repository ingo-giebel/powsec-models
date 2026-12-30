"""Bootstrap and independently reproduce the frozen live strategy record from a GitHub clone.

Materializes the ``root/`` directory layout expected by ``live.py`` and ``fetch_live.py``
from tracked repository modules, verifies frozen file digests against ``HASHES.txt``
(cross-checking documented publication changes in ``research/provenance.csv``),
optionally downloads public unauthenticated data series and deterministically rebuilds
``root/round10/networks.npz``, and runs ``live.py --replay <YYYY-MM-DD>``.

Zero local machine paths are hardcoded. Every network timeout, endpoint URL, retry bound,
and default date lives in ``CONFIG`` below and can be overridden from CLI flags where noted.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import shutil
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
HASHES_FILE = HERE / "HASHES.txt"
PROVENANCE_CSV = REPO_ROOT / "research" / "provenance.csv"

CONFIG: dict[str, Any] = {
    "user_agent": "powsec-models-repro/1.0",
    "http_timeout_seconds": 60,
    "script_timeout_seconds": 3600,
    "retry_attempts": 4,
    "retry_base_seconds": 2.0,
    "default_cut_date": "2026-12-23",
    "default_end_utc_epoch": 1798070400,  # 2026-12-24T00:00:00Z
    "bitstamp_ohlc_url": "https://www.bitstamp.net/api/v2/ohlc/{pair}/",
    "bitstamp_hourly_coins": {"btc": 2012, "eth": 2017, "ltc": 2017},
    "bitstamp_daily_start": "2011-08-18",
    "coinmetrics_url": (
        "https://community-api.coinmetrics.io/v4/timeseries/asset-metrics"
        "?assets=btc"
        "&metrics=FeeTotNtv,HashRate,CapMVRVCur,FlowInExNtv,FlowOutExNtv,"
        "AdrActCnt,PriceUSD,BlkCnt,IssTotNtv,SplyCur"
        "&frequency=1d&start_time=2011-01-01&page_size=10000"
    ),
    "networks_build_cut": "2026-12-23",
}

# Exact compact JSON text for root/round5/strategy/config.json matching HASHES.txt.
ROUND5_CONFIG_TEXT = (
    "{\n"
    '  "start_capital_usd": 100000,\n'
    '  "start": "2020-01-02",\n'
    '  "end": "2026-12-27",\n'
    '  "development": ["2016-01-04", "2019-12-31"],\n'
    '  "horizon_calendar_days": 30,\n'
    '  "threshold_mode": "points",\n'
    '  "threshold": 0.50,\n'
    '  "decision_every_trading_days": 1,\n'
    '  "execution_lag_trading_days": 1,\n'
    '  "initial_asset": "MSCI",\n'
    '  "cash_rule": "both_forecasts_negative",\n'
    '  "cost_per_side": {"BTC": 0.0020, "MSCI": 0.0005, "TBILL": 0.0002},\n'
    '  "benchmark_weights": {"BTC": 0.5, "MSCI": 0.5},\n'
    '  "valuable_at": 0.20,\n'
    '  "target_at": 1.00,\n'
    '  "grid": {\n'
    '    "threshold_points": [0.0, 0.02, 0.05, 0.10, 0.20, 0.50],\n'
    '    "threshold_relative": [0.50],\n'
    '    "decision_every_trading_days": [1, 5, 21]\n'
    "  },\n"
    '  "seed": 20261224\n'
    "}\n"
)

# Mapping from destination under <workdir>/root/ to tracked source relative to REPO_ROOT.
ROOT_CODE_MAP: dict[str, str] = {
    "round4/global/scripts/raw.py": "research/strategy-live/raw.py",
    "round5/strategy/engine.py": "research/round-5-strategy/engine.py",
    "round5/strategy/models.py": "research/strategy-live/models.py",
    "round6/code/m6.py": "research/round-6-strategy/m6.py",
    "round6/code/rhythm6.py": "research/strategy-live/rhythm6.py",
    "round6/code/run6.py": "research/round-6-strategy/run6.py",
    "round6/code/wave2.py": "research/round-6-strategy/wave2.py",
    "round7/code/ind7.py": "research/round-7-strategy/ind7.py",
    "round7/code/m7.py": "research/strategy-live/m7.py",
    "round7/code/net7.py": "research/round-7-strategy/net7.py",
    "round7/code/run7.py": "research/round-7-strategy/run7.py",
    "round7/code/waveb.py": "research/round-7-strategy/waveb.py",
    "round10/code/lead10.py": "research/strategy-live/lead10.py",
    "round10/code/weights10.py": "research/round-10-strategy/weights10.py",
}

# Round 8 and Round 9 Python modules copied so weights10.py can rebuild networks.npz.
ROUND_DIR_COPIES: dict[str, str] = {
    "round8/code": "research/round-8-strategy",
    "round9/code": "research/round-9-strategy",
}

# Empty data directories created under <workdir>/root/.
ROOT_DATA_DIRS: tuple[str, ...] = (
    "round4/shared-data",
    "round4/global/data/fsi",
    "round4/global/data/ecb",
    "round4/global/data/fed",
    "round4/global/data/treasury",
    "round4/global/data/tga",
    "round4/global/data/rrp",
    "round5/strategy/data",
    "round6/data",
    "round7/data/xlsx",
    "round9/data",
    "forecast-models/round2",
)

# Frozen top-level files copied into <workdir> when workdir != HERE (so Path(__file__).resolve()
# resolves to <workdir> instead of HERE).
TOP_LEVEL_FILES: tuple[str, ...] = (
    "live.py",
    "fetch_live.py",
    "compare_replay.py",
    "test_books.py",
    "test_live.py",
    "test_main.py",
    "log.jsonl",
    "receipts.jsonl",
    "HASHES.txt",
    "AMENDMENTS.txt",
)

# HASHES.txt entries that are binary/fetched data artifacts rather than tracked code.
DATA_HASH_ENTRIES: frozenset[str] = frozenset(
    {
        "root/round4/shared-data/btc-1h.npz",
        "root/round4/shared-data/eth-1h.npz",
        "root/round4/shared-data/ltc-1h.npz",
        "root/round10/networks.npz",
    }
)

# HASHES.txt entry name -> published repository filename under research/strategy-live/.
HASH_NAME_ALIASES: dict[str, str] = {
    "AMENDMENTS.md": "AMENDMENTS.txt",
}

# Frozen originals with documented redactions or operational amendments.
PROVENANCE_KEYS: dict[str, str] = {
    "AMENDMENTS.md": "strategy-live/AMENDMENTS.txt",
    "live.py": "strategy-live/live.py",
    "fetch_live.py": "strategy-live/fetch_live.py",
    "root/round5/strategy/models.py": "strategy-live/models.py",
}
LIVE_PREFIX_BYTES: dict[str, int] = {"AMENDMENTS.md": 8369}


def sha256_file(path: Path) -> str:
    """Return lowercase hex SHA-256 digest of ``path``."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def ensure_symlink(link_path: Path, target_path: Path) -> None:
    """Create or refresh a symlink ``link_path -> target_path``."""
    if link_path.is_symlink():
        if link_path.resolve() == target_path.resolve():
            return
        link_path.unlink()
    elif link_path.exists():
        return
    link_path.parent.mkdir(parents=True, exist_ok=True)
    link_path.symlink_to(target_path.resolve())


def materialize(workdir: Path) -> Path:
    """Materialize the ``root/`` directory tree expected by ``live.py`` and ``fetch_live.py``."""
    root = workdir / "root"
    workdir.mkdir(parents=True, exist_ok=True)
    root.mkdir(parents=True, exist_ok=True)

    # Link repository root so models.py resolves REPO = PSM / "repository".
    ensure_symlink(root / "repository", REPO_ROOT)

    for rel_dir in ROOT_DATA_DIRS:
        (root / rel_dir).mkdir(parents=True, exist_ok=True)

    for dst_rel, src_rel in ROOT_CODE_MAP.items():
        src = REPO_ROOT / src_rel
        dst = root / dst_rel
        if not src.is_file():
            raise FileNotFoundError(f"Missing tracked repository file: {src_rel}")
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)

    for dst_rel, src_rel in ROUND_DIR_COPIES.items():
        src_dir = REPO_ROOT / src_rel
        dst_dir = root / dst_rel
        dst_dir.mkdir(parents=True, exist_ok=True)
        for py_file in sorted(src_dir.glob("*.py")):
            shutil.copyfile(py_file, dst_dir / py_file.name)

    # Emit exact compact config.json bytes so SHA-256 matches HASHES.txt.
    cfg_dst = root / "round5/strategy/config.json"
    cfg_dst.parent.mkdir(parents=True, exist_ok=True)
    cfg_dst.write_bytes(ROUND5_CONFIG_TEXT.encode("utf-8"))

    # Cross-check semantic equivalence against research/round-5-strategy/config.json.
    tracked_cfg = REPO_ROOT / "research/round-5-strategy/config.json"
    if json.loads(cfg_dst.read_text(encoding="utf-8")) != json.loads(
        tracked_cfg.read_text(encoding="utf-8")
    ):
        raise ValueError(
            "Generated root/round5/strategy/config.json differs semantically from "
            "research/round-5-strategy/config.json"
        )

    # If running in an isolated workdir outside HERE, copy top-level frozen entrypoints
    # so Path(__file__).resolve().parent points at workdir rather than HERE.
    if workdir.resolve() != HERE.resolve():
        for name in TOP_LEVEL_FILES:
            src = HERE / name
            dst = workdir / name
            if dst.is_symlink():
                dst.unlink()
            shutil.copyfile(src, dst)

    return root


def load_provenance() -> dict[str, dict[str, str]]:
    """Load ``research/provenance.csv`` keyed by the ``file`` column."""
    rows: dict[str, dict[str, str]] = {}
    if not PROVENANCE_CSV.is_file():
        return rows
    with PROVENANCE_CSV.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            rows[row["file"]] = row
    return rows


def check_code_hashes(workdir: Path) -> int:
    """Verify code and config digests against ``HASHES.txt`` and ``research/provenance.csv``."""
    provenance = load_provenance()
    entries: list[tuple[str, str]] = []
    for raw_line in HASHES_FILE.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        expected, rel_path = line.split("  ", 1)
        entries.append((expected, rel_path))

    exact_ok = 0
    changed_ok = 0
    data_ok = 0
    data_absent = 0
    failures: list[str] = []

    for expected, rel_path in entries:
        disk_rel = HASH_NAME_ALIASES.get(rel_path, rel_path)
        target = workdir / disk_rel

        if rel_path in DATA_HASH_ENTRIES:
            if not target.exists():
                print(f"[DATA-ABSENT] {rel_path} (expected {expected[:12]}...)")
                data_absent += 1
            else:
                actual = sha256_file(target)
                if actual == expected:
                    print(f"[DATA-OK]     {rel_path}")
                    data_ok += 1
                else:
                    print(
                        f"[DATA-DIFF]   {rel_path}: actual={actual} expected={expected} "
                        "(provider revisions or fresh end date can change raw data digests)"
                    )
                    data_absent += 1
            continue

        if not target.is_file():
            failures.append(f"MISSING {rel_path} (expected at {target})")
            print(f"[FAIL]        {rel_path}: missing")
            continue

        frozen = target.read_bytes()[: LIVE_PREFIX_BYTES.get(rel_path)]
        actual = hashlib.sha256(frozen).hexdigest()
        if actual == expected:
            print(f"[OK]          {rel_path}")
            exact_ok += 1
            continue

        prov_key = PROVENANCE_KEYS.get(rel_path)
        prov_row = provenance.get(prov_key) if prov_key else None
        if (
            prov_row is not None
            and prov_row.get("original_sha256") == expected
            and prov_row.get("published_sha256") == actual
        ):
            print(f"[CHANGE-OK]   {rel_path} ({prov_row['change']})")
            changed_ok += 1
            continue

        failures.append(f"MISMATCH {rel_path}: actual={actual} expected={expected}")
        print(f"[FAIL]        {rel_path}: actual={actual} expected={expected}")

    print(
        f"\nSummary: exact_ok={exact_ok}, documented_change_ok={changed_ok}, "
        f"data_ok={data_ok}, data_absent_or_revised={data_absent}, failures={len(failures)}"
    )
    return 1 if failures else 0


def http_get_json(url: str, timeout: int, tries: int, base_wait: float) -> Any:
    """Fetch JSON over HTTPS with bounded retries and explicit User-Agent."""
    last_err: Exception | None = None
    for attempt in range(tries):
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": CONFIG["user_agent"]}
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as exc:  # noqa: BLE001
            last_err = exc
            time.sleep(base_wait * (2**attempt))
    raise RuntimeError(f"Failed to fetch {url}: {last_err}")


def fetch_bitstamp_hourly(
    root: Path, timeout: int, tries: int, base_wait: float
) -> None:
    """Download Bitstamp 1-hour OHLC series for btc, eth, and ltc into ``round4/shared-data/``."""
    import numpy as np

    out_dir = root / "round4/shared-data"
    end_ts = int(time.time()) // 3600 * 3600
    step = 3600
    for coin, start_year in CONFIG["bitstamp_hourly_coins"].items():
        target = out_dir / f"{coin}-1h.npz"
        if target.exists() and target.stat().st_size > 0:
            print(f"[SKIP] {target.relative_to(root)} already exists")
            continue
        start_ts = int(dt.datetime(start_year, 1, 1, tzinfo=dt.UTC).timestamp())
        bars: dict[int, list[float]] = {}
        cursor = start_ts
        while cursor < end_ts:
            query = urllib.parse.urlencode(
                {"step": step, "limit": 1000, "start": cursor}
            )
            url = f"{CONFIG['bitstamp_ohlc_url'].format(pair=coin + 'usd')}?{query}"
            payload = http_get_json(url, timeout, tries, base_wait)
            for bar in payload["data"]["ohlc"]:
                ts = int(bar["timestamp"])
                if ts < end_ts:
                    bars[ts] = [
                        float(bar["open"]),
                        float(bar["high"]),
                        float(bar["low"]),
                        float(bar["close"]),
                        float(bar["volume"]),
                    ]
            cursor += 1000 * step
            time.sleep(0.25)
        ordered_ts = sorted(bars)
        arr = np.array([bars[ts] for ts in ordered_ts], dtype=float)
        np.savez_compressed(
            target,
            ts=np.array(ordered_ts, dtype="i8"),
            open=arr[:, 0],
            high=arr[:, 1],
            low=arr[:, 2],
            close=arr[:, 3],
            volume=arr[:, 4],
        )
        print(f"[OK] wrote {target.relative_to(root)} ({len(ordered_ts)} bars)")


def fetch_round2_data(root: Path, timeout: int, tries: int, base_wait: float) -> None:
    """Download CoinMetrics daily BTC metrics and Bitstamp daily BTC OHLC into ``round2/``."""
    out_dir = root / "forecast-models/round2"
    cm_path = out_dir / "cm.json"
    if not cm_path.exists():
        rows: list[dict[str, Any]] = []
        url: str | None = CONFIG["coinmetrics_url"]
        while url:
            payload = http_get_json(url, timeout, tries, base_wait)
            rows.extend(payload["data"])
            url = payload.get("next_page_url")
        cm_path.write_text(json.dumps(rows), encoding="utf-8")
        print(f"[OK] wrote {cm_path.relative_to(root)} ({len(rows)} rows)")

    bs_path = out_dir / "bitstamp.json"
    if not bs_path.exists():
        start_dt = dt.date.fromisoformat(CONFIG["bitstamp_daily_start"])
        cursor = int(
            dt.datetime(
                start_dt.year, start_dt.month, start_dt.day, tzinfo=dt.UTC
            ).timestamp()
        )
        end_ts = int(CONFIG["default_end_utc_epoch"])
        daily: dict[str, list[float]] = {}
        while cursor < end_ts:
            query = urllib.parse.urlencode(
                {"step": 86400, "limit": 1000, "start": cursor}
            )
            url = f"{CONFIG['bitstamp_ohlc_url'].format(pair='btcusd')}?{query}"
            payload = http_get_json(url, timeout, tries, base_wait)
            for bar in payload["data"]["ohlc"]:
                day_iso = (
                    dt.datetime.fromtimestamp(int(bar["timestamp"]), dt.UTC)
                    .date()
                    .isoformat()
                )
                daily[day_iso] = [
                    float(bar[k]) for k in ("open", "high", "low", "close")
                ]
            cursor += 1000 * 86400
            time.sleep(0.25)
        bs_path.write_text(json.dumps(daily), encoding="utf-8")
        print(f"[OK] wrote {bs_path.relative_to(root)} ({len(daily)} days)")


def run_step(cmd: list[str], cwd: Path, timeout: int) -> None:
    """Run a bounded subprocess step, streaming output and failing cleanly on non-zero exit."""
    print(f"[RUN] {' '.join(cmd)} (cwd={cwd})")
    subprocess.run(cmd, cwd=cwd, check=True, timeout=timeout)


def fetch_and_build(
    workdir: Path, root: Path, timeout: int, script_timeout: int
) -> None:
    """Download public raw data via tracked fetch scripts and rebuild ``networks.npz``."""
    if shutil.which("soffice") is None:
        raise RuntimeError(
            "LibreOffice ('soffice') is required on PATH to convert gpr.xls and ie_data.xls to .xlsx."
        )
    if shutil.which("curl") is None:
        raise RuntimeError("'curl' is required on PATH for tracked fetch scripts.")

    tries = int(CONFIG["retry_attempts"])
    base_wait = float(CONFIG["retry_base_seconds"])
    py = sys.executable

    fetch_bitstamp_hourly(root, timeout, tries, base_wait)
    fetch_round2_data(root, timeout, tries, base_wait)
    run_step(
        [
            py,
            str(REPO_ROOT / "research/round-4-global/fetch.py"),
            str(root / "round4/global/data"),
        ],
        cwd=workdir,
        timeout=script_timeout,
    )
    run_step(
        [
            py,
            str(REPO_ROOT / "research/round-5-strategy/fetch.py"),
            str(root / "round5/strategy/data"),
        ],
        cwd=workdir,
        timeout=script_timeout,
    )
    run_step(
        [
            py,
            str(REPO_ROOT / "research/round-6-strategy/fetch.py"),
            str(root / "round6/data"),
        ],
        cwd=workdir,
        timeout=script_timeout,
    )
    for script_name in ("fetch7.py", "fetch7b.py", "fetch7c.py"):
        run_step(
            [
                py,
                str(REPO_ROOT / f"research/round-7-strategy/{script_name}"),
                str(root / "round7/data"),
            ],
            cwd=workdir,
            timeout=script_timeout,
        )
    run_step(
        [
            py,
            str(REPO_ROOT / "research/round-9-strategy/fetch9.py"),
            str(root / "round9/data"),
        ],
        cwd=workdir,
        timeout=script_timeout,
    )
    run_step([py, str(workdir / "fetch_live.py")], cwd=workdir, timeout=script_timeout)

    # Rebuild round 7 inputs, round 9 bubble networks, and round 10 frozen network archive.
    cut = str(CONFIG["networks_build_cut"])
    run_step(
        [py, str(root / "round7/code/m7.py"), cut, "full7.pkl"],
        cwd=workdir,
        timeout=script_timeout,
    )
    run_step(
        [py, str(root / "round7/code/run7.py"), "full7.pkl", "z7.pkl"],
        cwd=workdir,
        timeout=script_timeout,
    )
    run_step(
        [py, str(root / "round7/code/waveb.py"), "full7.pkl", "waveb.pkl"],
        cwd=workdir,
        timeout=script_timeout,
    )
    run_step(
        [py, str(root / "round9/code/models9.py")], cwd=workdir, timeout=script_timeout
    )
    run_step(
        [
            py,
            str(root / "round10/code/weights10.py"),
            str(root / "round10/networks.npz"),
        ],
        cwd=workdir,
        timeout=script_timeout,
    )


def run_replay(workdir: Path, day: str, script_timeout: int) -> None:
    """Invoke ``live.py --replay <day>`` inside ``workdir``."""
    required = [
        workdir / "root/round4/shared-data/btc-1h.npz",
        workdir / "root/round5/strategy/data/y_SPY.json",
        workdir / "root/round10/networks.npz",
    ]
    missing = [str(p) for p in required if not p.exists()]
    if missing:
        raise FileNotFoundError(
            "Required data files are missing. Run with --fetch-and-build first. Missing: "
            + ", ".join(missing)
        )
    run_step(
        [sys.executable, str(workdir / "live.py"), "--replay", day],
        cwd=workdir,
        timeout=script_timeout,
    )


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Materialize, verify, bootstrap, and replay the frozen live strategies from GitHub."
    )
    parser.add_argument(
        "--workdir",
        type=Path,
        default=HERE,
        help="Target workspace directory holding root/ (default: research/strategy-live).",
    )
    parser.add_argument(
        "--check-code-hashes",
        action="store_true",
        help="Verify materialized code and config SHA-256 digests against HASHES.txt and provenance.csv.",
    )
    parser.add_argument(
        "--fetch-and-build",
        action="store_true",
        help="Download public raw series and deterministically rebuild root/round10/networks.npz.",
    )
    parser.add_argument(
        "--replay",
        metavar="YYYY-MM-DD",
        help="Run live.py --replay YYYY-MM-DD after materializing (and optional fetch/build).",
    )
    parser.add_argument(
        "--http-timeout",
        type=int,
        default=int(CONFIG["http_timeout_seconds"]),
        help="HTTP request timeout in seconds for direct JSON downloads.",
    )
    parser.add_argument(
        "--script-timeout",
        type=int,
        default=int(CONFIG["script_timeout_seconds"]),
        help="Subprocess timeout in seconds for fetch/build/replay steps.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    workdir = args.workdir.expanduser().resolve()
    root = materialize(workdir)
    print(f"[OK] materialized live root layout at {root}")

    rc = 0
    if args.check_code_hashes:
        rc = check_code_hashes(workdir)
        if rc != 0:
            return rc

    if args.fetch_and_build:
        fetch_and_build(workdir, root, args.http_timeout, args.script_timeout)

    if args.replay:
        dt.date.fromisoformat(args.replay)
        run_replay(workdir, args.replay, args.script_timeout)

    return rc


if __name__ == "__main__":
    raise SystemExit(main())
