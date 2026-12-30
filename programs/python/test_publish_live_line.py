"""Exercise the live publisher without contacting a hosted repository."""

import hashlib
import json
import shutil
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from publish_live_line import FILES, append_snapshot, main, validate

ROOT = Path(__file__).resolve().parents[2]
RECORD = Path("research/strategy-live")
SCRIPT = Path("programs/shell/publish-live-line.sh")


def append(folder, day="2026-12-28", *, broken=False, on_disk=None):
    log, proof = [folder / name for name in FILES]
    digest = hashlib.sha256(log.read_bytes().splitlines()[-1]).hexdigest()
    raw = json.dumps({"day": day, "previous": None if broken else digest}).encode()
    with log.open("ab") as out:
        out.write(raw + b"\n")
    with proof.open("ab") as out:
        receipt = {
            "day": day,
            "sha256": hashlib.sha256(raw).hexdigest(),
            "on_disk": f"{day}T06:15:00+00:00" if on_disk is None else on_disk,
        }
        out.write(json.dumps(receipt).encode() + b"\n")


@pytest.fixture
def records(tmp_path):
    live = tmp_path / "live"
    live.mkdir()
    # Use only the first two frozen pairs so the fixture never grows with the record.
    for name in FILES:
        lines = (ROOT / RECORD / name).read_bytes().splitlines(keepends=True)
        (live / name).write_bytes(b"".join(lines[:2]))
    return live, shutil.copytree(live, tmp_path / "target")


@pytest.mark.parametrize("value", [None, "", "  \t"])
def test_cli_requires_explicit_live_dir(records, monkeypatch, capsys, value):
    live, target = records
    monkeypatch.chdir(live)  # An empty path must not select the current directory.
    if value is None:
        monkeypatch.delenv("POWSEC_LIVE_DIR", raising=False)
    else:
        monkeypatch.setenv("POWSEC_LIVE_DIR", value)
    monkeypatch.setattr(
        sys, "argv", ["publish_live_line.py", "--target-dir", str(target)]
    )
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 2
    assert "error: set --live-dir or POWSEC_LIVE_DIR" in capsys.readouterr().err


def test_cli_uses_live_dir_environment(records, monkeypatch):
    live, target = records
    append(live)
    monkeypatch.setenv("POWSEC_LIVE_DIR", str(live))
    monkeypatch.setattr(
        sys, "argv", ["publish_live_line.py", "--target-dir", str(target)]
    )
    main()
    for name in FILES:
        assert (target / name).read_bytes() == (live / name).read_bytes()


@pytest.mark.parametrize("name", FILES)
def test_old_byte_rejected(records, name):
    live, target = records
    append(live)
    path = live / name
    raw = path.read_bytes()
    path.write_bytes(raw.replace(b"2026", b"2025", 1))
    with pytest.raises(ValueError, match="prefix changed"):
        append_snapshot(live, target)
    assert all(len((target / f).read_bytes().splitlines()) == 2 for f in FILES)


@pytest.mark.parametrize(
    "problem",
    [
        "duplicate day",
        "broken previous",
        "receipt mismatch",
        "different line counts",
        "invalid JSON",
        "newline-terminated",
    ],
)
def test_invalid_append_never_staged(records, problem):
    live, target = records
    append(
        live,
        "2026-12-23" if problem == "duplicate day" else "2026-12-28",
        broken=problem == "broken previous",
    )
    receipt = live / FILES[1]
    raw = receipt.read_bytes()
    if problem == "receipt mismatch":
        receipt.write_bytes(raw.replace(b"2026-12-28", b"2026-12-29", 1))
    elif problem == "different line counts":
        receipt.write_bytes((target / FILES[1]).read_bytes())
    elif problem == "invalid JSON":
        receipt.write_bytes(raw[:-2] + b"\n")
    elif problem == "newline-terminated":
        receipt.write_bytes(raw[:-1])
    with pytest.raises(ValueError, match=problem):
        append_snapshot(live, target)
    assert all(len((target / f).read_bytes().splitlines()) == 2 for f in FILES)


@pytest.mark.parametrize(
    ("days", "previous"),
    [(("2026-12-22",), "2026-12-24"), (("2026-12-29", "2026-12-28"), "2026-12-29")],
)
def test_out_of_order_append_rejects_entire_batch(records, days, previous):
    live, target = records
    for day in days:
        append(live, day)
    message = f"log.jsonl:{2 + len(days)}: out-of-order day {days[-1]} after {previous}"
    with pytest.raises(ValueError, match=message):
        append_snapshot(live, target)
    assert all(len((target / f).read_bytes().splitlines()) == 2 for f in FILES)


@pytest.mark.parametrize(
    ("on_disk", "error"),
    [
        (0, "invalid receipt timestamp"),
        ("", "invalid receipt timestamp"),
        ("pending", "invalid receipt timestamp"),
        ("2026-12-28T06:15:00", "invalid receipt timestamp"),
        ("2026-12-27T23:59:59Z", "receipt precedes day"),
        ("2026-12-28T00:15:00+01:00", "receipt precedes day"),
    ],
)
def test_invalid_receipt_timestamp_never_staged(records, on_disk, error):
    live, target = records
    append(live, on_disk=on_disk)
    with pytest.raises(ValueError, match=f"receipts.jsonl:3: {error}"):
        append_snapshot(live, target)
    assert all(len((target / f).read_bytes().splitlines()) == 2 for f in FILES)


def test_future_day_rejected(records):
    live, _ = records
    append(live, "2031-01-02")
    now = datetime(2026, 12, 30, tzinfo=UTC)
    with pytest.raises(
        ValueError, match="receipts.jsonl:3: future receipt for 2031-01-02"
    ):
        validate(*[(live / name).read_bytes() for name in FILES], now=now)


def test_receipt_allows_at_most_five_minutes_clock_skew(records):
    live, _ = records
    append(live, on_disk="2026-12-27T23:05:00-01:00")
    log, receipts = [(live / name).read_bytes() for name in FILES]
    now = datetime(2026, 12, 28, tzinfo=UTC)
    assert validate(log, receipts, now=now) == 3
    with pytest.raises(ValueError, match="future receipt"):
        validate(log, receipts, now=now - timedelta(seconds=1))


def test_publish_and_noop_on_local_remote(records, tmp_path, monkeypatch):
    live, target = records
    checkout, remote = tmp_path / "checkout", tmp_path / "remote.git"
    checkout.mkdir()
    for rel in (SCRIPT, Path("programs/python/publish_live_line.py")):
        (checkout / rel.parent).mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, checkout / rel)
    shutil.copytree(target, checkout / RECORD)
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", "/dev/null")
    monkeypatch.setenv("GIT_ALLOW_PROTOCOL", "file")

    def git(*args):
        return subprocess.run(
            ["git", *args], cwd=checkout, capture_output=True, check=True
        ).stdout

    git("init", "-b", "main")
    git("config", "user.name", "Local Test")
    git("config", "user.email", "test@example.org")
    git("add", ".")
    git("commit", "-m", "initial")
    git("init", "--bare", "-b", "main", str(remote))
    git("remote", "add", "origin", str(remote))
    git("push", "origin", "main")
    command = [str(checkout / SCRIPT), "--live-dir", str(live)]
    initial = git("rev-parse", "HEAD")
    subprocess.run(command, cwd=tmp_path, check=True)
    assert git("rev-parse", "origin/main") == initial
    append(live)
    (checkout / "unrelated").write_text("private change")
    git("add", "unrelated")
    subprocess.run(command, cwd=tmp_path, check=True)
    git("fetch", "origin", "main")
    assert git("rev-parse", "origin/main^") == initial
    assert git("diff", "--name-only", "HEAD", "origin/main").decode().splitlines() == [
        str(RECORD / f) for f in FILES
    ]
    for name in FILES:
        assert git("show", f"origin/main:{RECORD / name}") == (live / name).read_bytes()
    assert git("diff", "--cached", "--name-only") == b"unrelated\n"
    assert len(git("worktree", "list").splitlines()) == 1
