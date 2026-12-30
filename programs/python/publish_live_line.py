"""Validate a live record snapshot and append only its new bytes in a disposable tree."""

import argparse
import hashlib
import json
import os
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

FILES = ("log.jsonl", "receipts.jsonl")


def _invalid_constant(value):
    raise ValueError(f"not a JSON number: {value}")


def _lines(data, name):
    if not data or not data.endswith(b"\n"):
        raise ValueError(f"{name}: expected nonempty, newline-terminated JSON lines")
    rows = []
    for number, raw in enumerate(data[:-1].split(b"\n"), 1):
        try:
            record = json.loads(raw.decode("utf-8"), parse_constant=_invalid_constant)
        except ValueError as exc:
            raise ValueError(f"{name}:{number}: invalid JSON") from exc
        if not isinstance(record, dict):
            raise TypeError(f"{name}:{number}: expected JSON object")
        rows.append((raw, record))
    return rows


def _receipt_utc(on_disk, number, day):
    invalid = f"receipts.jsonl:{number}: invalid receipt timestamp for {day}"
    if not isinstance(on_disk, str) or not on_disk:
        raise ValueError(invalid)
    try:
        on_disk_dt = datetime.fromisoformat(on_disk)
        if on_disk_dt.tzinfo is None or on_disk_dt.utcoffset() is None:
            raise ValueError("missing UTC offset")
        return on_disk_dt.astimezone(UTC)
    except (ValueError, OverflowError) as exc:
        raise ValueError(invalid) from exc


def validate(log, receipts, *, now=None):
    decisions = _lines(log, FILES[0])
    proofs = _lines(receipts, FILES[1])
    if len(decisions) != len(proofs):
        raise ValueError("different line counts in log.jsonl and receipts.jsonl")
    latest = (now if now is not None else datetime.now(UTC)) + timedelta(minutes=5)
    previous = None
    previous_day: date | None = None
    days = set()
    for number, ((raw, entry), (_, receipt)) in enumerate(
        zip(decisions, proofs, strict=True), 1
    ):
        day = entry.get("day")
        try:
            parsed_day = date.fromisoformat(day) if isinstance(day, str) else None
        except ValueError:
            parsed_day = None
        if parsed_day is None or parsed_day.isoformat() != day:
            raise ValueError(f"log.jsonl:{number}: invalid day")
        if day in days:
            raise ValueError(f"log.jsonl:{number}: duplicate day {day}")
        if previous_day is not None and parsed_day <= previous_day:
            raise ValueError(
                f"log.jsonl:{number}: out-of-order day {day} after {previous_day}"
            )
        days.add(day)
        previous_day = parsed_day
        if "previous" not in entry or entry["previous"] != previous:
            raise ValueError(f"log.jsonl:{number}: broken previous hash")
        previous = hashlib.sha256(raw).hexdigest()
        if receipt.get("day") != day or receipt.get("sha256") != previous:
            raise ValueError(f"receipts.jsonl:{number}: receipt mismatch for {day}")
        on_disk_utc = _receipt_utc(receipt.get("on_disk"), number, day)
        if on_disk_utc.date() < parsed_day:
            raise ValueError(f"receipts.jsonl:{number}: receipt precedes day {day}")
        if on_disk_utc > latest:
            raise ValueError(f"receipts.jsonl:{number}: future receipt for {day}")
    return len(days)


def append_snapshot(live_dir, target_dir):
    """Check both files in memory before writing either one. Never re-read the source."""
    old = [(target_dir / name).read_bytes() for name in FILES]
    new = [(live_dir / name).read_bytes() for name in FILES]
    for name, prefix, data in zip(FILES, old, new, strict=True):
        if not data.startswith(prefix):
            raise ValueError(f"{name}: published byte prefix changed or truncated")
    count = validate(*new) - validate(*old)
    if count:
        for name, prefix, data in zip(FILES, old, new, strict=True):
            with (target_dir / name).open("ab") as output:
                output.write(data[len(prefix) :])
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--live-dir", default=os.environ.get("POWSEC_LIVE_DIR", "").strip() or None
    )
    parser.add_argument("--target-dir", type=Path, required=True)
    args = parser.parse_args()
    if args.live_dir is None or not args.live_dir.strip():
        parser.error("set --live-dir or POWSEC_LIVE_DIR")
    try:
        count = append_snapshot(Path(args.live_dir), args.target_dir)
    except (ValueError, TypeError, OSError) as exc:
        parser.error(str(exc))
    print(f"Validated {count} new live line(s)")


if __name__ == "__main__":
    main()
