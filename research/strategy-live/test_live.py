"""Offline checks for live refresh failures, expected sessions, and the append-only decision record."""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Only the model imports and the network are stubbed. Run the real date and log
# readers in a child process so the checks cover the scheduler's exit status.
BOOTSTRAP = """
import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace
import pandas as pd

for name in 'm6 models engine run6 rhythm6 m7 run7 net7 waveb lead10'.split():
    sys.modules[name] = SimpleNamespace()
sys.modules['m6'].S5 = Path.cwd()
sys.modules['fetch_live'] = SimpleNamespace(refresh=lambda: sys.argv[1:])
import live
if os.environ.get('TEST_NOW_UTC'):
    _fixed = pd.Timestamp(os.environ['TEST_NOW_UTC']).tz_convert('America/New_York')
    live.now_ny = lambda: _fixed
"""


class LiveRecord(unittest.TestCase):
    def setUp(self):
        self.work = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for name in ("live.py", "log.jsonl", "receipts.jsonl"):
            shutil.copyfile(HERE / name, self.work / name)
        self.log = self.work / "log.jsonl"
        self.receipts = self.work / "receipts.jsonl"
        self.day = json.loads(self.log.read_text().splitlines()[-1])["day"]
        self.spy = self.work / "data/y_SPY.json"
        self.spy.parent.mkdir()
        self.write_spy_days(self.day)
        # Default clock: Christmas morning after the 2026-12-24 session closed,
        # so checks remain deterministic on every future calendar date.
        self.default_now_utc = f"{self.day}T23:30:00+00:00"

    def write_spy_days(self, *days):
        stamps = [
            int(datetime.fromisoformat(day + "T15:00:00+00:00").timestamp())
            for day in days
        ]
        self.spy.write_text(json.dumps({"chart": {"result": [{"timestamp": stamps}]}}))

    def run_live(self, *failures, now_utc=None, extra_code=""):
        full_env = os.environ | {
            "TEST_NOW_UTC": self.default_now_utc if now_utc is None else now_utc
        }
        return subprocess.run(
            [
                sys.executable,
                "-B",
                "-c",
                BOOTSTRAP + extra_code + "\nlive.main()",
                *failures,
            ],
            cwd=self.work,
            env=full_env,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_failed_refresh_with_cached_session(self):
        result = self.run_live("y_SPY.json: HTTP 429")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("price source missing: y_SPY.json", result.stderr)
        self.assertNotIn("NOTHING NEW", result.stdout)

    def test_price_failures_precede_reading_the_session(self):
        self.spy.write_text("unreadable")
        for source in ("y_SPY", "y_URTH", "y_BIL", "btc-1h", "bitstamp"):
            with self.subTest(source=source):
                result = self.run_live(f"{source}: unavailable")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(f"price source missing: {source}", result.stderr)

    def test_fresh_already_logged_session(self):
        result = self.run_live()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), f"NOTHING NEW {self.day}")

    def test_stale_download_without_error_fails_and_names_both_days(self):
        # Clock stands after Tuesday 2026-12-29 close (two trading days after 2026-12-24),
        # while the stubbed download succeeded without delivering sessions past self.day.
        result = self.run_live(now_utc="2026-12-30T06:10:00+00:00")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(self.day, result.stderr)
        self.assertIn("2026-12-29", result.stderr)
        self.assertNotIn("NOTHING NEW", result.stdout)

    def test_weekend_and_market_holidays_print_nothing_new(self):
        # Christmas Day evening (2026-12-25) and Sunday (2026-12-27) both expect 2026-12-24.
        for now_utc in ("2026-12-26T06:10:00+00:00", "2026-12-27T18:00:00+00:00"):
            with self.subTest(now_utc=now_utc):
                result = self.run_live(now_utc=now_utc)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.strip(), f"NOTHING NEW {self.day}")

        # Morning after MLK Day 2027 (Monday 2027-01-18 closed) expects Friday 2027-01-15.
        lines = self.log.read_text().splitlines()
        last = json.loads(lines[-1]) | {"day": "2027-01-15"}
        lines[-1] = json.dumps(last)
        self.log.write_text("\n".join(lines) + "\n")
        recs = self.receipts.read_text().splitlines()
        recs[-1] = json.dumps(
            {
                "day": "2027-01-15",
                "sha256": hashlib.sha256(lines[-1].encode()).hexdigest(),
                "on_disk": "2027-01-16T06:10:00+00:00",
            }
        )
        self.receipts.write_text("\n".join(recs) + "\n")
        self.write_spy_days("2027-01-15")
        result = self.run_live(now_utc="2027-01-19T06:10:00+00:00")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "NOTHING NEW 2027-01-15")

    def test_nyse_holiday_calendar_2026_to_2028(self):
        code = """
assert live.nyse_holiday('2026-12-25')
assert live.nyse_holiday('2027-03-26')  # Good Friday 2027
assert live.nyse_holiday('2027-06-18')  # Juneteenth observed
assert live.nyse_holiday('2027-07-05')  # Independence Day observed
assert live.nyse_holiday('2027-12-24')  # Christmas observed
assert not live.nyse_holiday('2027-12-31')  # NYSE Rule 7.2: Dec 31 stays open
assert live.nyse_holiday('2028-01-17')  # MLK Day 2028
assert live.nyse_holiday('2028-04-14')  # Good Friday 2028
"""
        res = subprocess.run(
            [sys.executable, "-B", "-c", BOOTSTRAP + code],
            cwd=self.work,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0, res.stderr)

    def test_interrupted_write_recovery_allows_next_decision(self):
        # 1. Simulate crash after flushing a complete line to log.jsonl and before receipts.jsonl.
        prev_lines = self.log.read_text().splitlines()
        prev_obj = json.loads(prev_lines[-1])
        crashed_entry = dict(
            prev_obj,
            day="2026-12-28",
            previous=hashlib.sha256(prev_lines[-1].encode()).hexdigest(),
        )
        crashed_line = json.dumps(crashed_entry, ensure_ascii=False)
        self.log.write_text("\n".join([*prev_lines, crashed_line]) + "\n")
        self.write_spy_days("2026-12-24", "2026-12-28", "2026-12-29")

        stopped = self.run_live(now_utc="2026-12-30T06:10:00+00:00")
        self.assertNotEqual(stopped.returncode, 0)
        self.assertIn("different line counts", stopped.stderr)

        # 2. Follow documented append-only recovery: append matching SHA-256 receipt with recovery UTC time.
        recovery_receipt = json.dumps(
            {
                "day": "2026-12-28",
                "sha256": hashlib.sha256(crashed_line.encode()).hexdigest(),
                "on_disk": "2026-12-29T12:00:00+00:00",
            }
        )
        with self.receipts.open("a", encoding="utf-8") as handle:
            handle.write(recovery_receipt + "\n")

        # 3. Next trading day (2026-12-29) runs with stubbed decide() and stores its decision cleanly.
        stub_decide = """
import numpy as np
sys.modules['e'] = sys.modules['engine']
live.e.COST = [0.002, 0.0005, 0.0002]
idx = pd.to_datetime(['2026-12-23', '2026-12-24', '2026-12-28', '2026-12-29'])
p_df = pd.DataFrame({'BTC': [100.0, 101.0, 102.0, 103.0], 'MSCI': [100.0, 100.5, 101.0, 101.5], 'TBILL': [100.0, 100.01, 100.02, 100.03]}, index=idx)
f_df = pd.DataFrame({'feat': [1.0, 1.1, 1.2, 1.3]}, index=idx)
models_names = list(json.loads(open('log.jsonl').read().splitlines()[-1])['decision'])
out_stub = {k: (None if k in ('Gelernter Rhythmus', 'Eine Warnung genügt') else np.array([0.02, 0.01]), np.array([0, 0, 0, 0, 0])) for k in models_names}
live.decide = lambda day: (p_df, f_df, dict(out_stub), {2026: 120})
"""
        recovered = self.run_live(
            now_utc="2026-12-30T06:10:00+00:00", extra_code=stub_decide
        )
        self.assertEqual(recovered.returncode, 0, recovered.stderr)
        self.assertIn("LOGGED 2026-12-29", recovered.stdout)
        final_logs = [json.loads(line) for line in self.log.read_text().splitlines()]
        final_recs = [
            json.loads(line) for line in self.receipts.read_text().splitlines()
        ]
        self.assertEqual(len(final_logs), len(final_recs))
        self.assertEqual(final_logs[-1]["day"], "2026-12-29")
        self.assertEqual(final_recs[-1]["day"], "2026-12-29")

    def assert_stopped(self, reason):
        result = self.run_live()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(reason, result.stderr)
        self.assertNotIn("NOTHING NEW", result.stdout)

    def test_changed_last_line(self):
        lines = self.log.read_text().splitlines()
        lines[-1] = json.dumps(json.loads(lines[-1]) | {"money": {"changed": 1}})
        self.log.write_text("\n".join(lines) + "\n")
        self.assert_stopped("receipt mismatch")

    def test_deleted_last_line(self):
        self.log.write_text("\n".join(self.log.read_text().splitlines()[:-1]) + "\n")
        self.assert_stopped("different line counts")

    def test_wrong_receipt_day(self):
        lines = self.receipts.read_text().splitlines()
        lines[-1] = json.dumps(json.loads(lines[-1]) | {"day": "2000-01-01"})
        self.receipts.write_text("\n".join(lines) + "\n")
        self.assert_stopped("receipt mismatch")

    def test_missing_receipts(self):
        self.receipts.rename(self.work / "missing")
        self.assert_stopped("different line counts")

    def test_broken_chain_with_matching_receipt(self):
        lines = self.log.read_text().splitlines()
        lines[-1] = json.dumps(json.loads(lines[-1]) | {"previous": "wrong"})
        self.log.write_text("\n".join(lines) + "\n")
        receipts = self.receipts.read_text().splitlines()
        digest = hashlib.sha256(lines[-1].encode()).hexdigest()
        receipts[-1] = json.dumps(json.loads(receipts[-1]) | {"sha256": digest})
        self.receipts.write_text("\n".join(receipts) + "\n")
        self.assert_stopped("chain broken")

    def test_original_record(self):
        read_times = 'print(json.dumps([x["on_disk"] for x in live.lines()]))'
        result = subprocess.run(
            [sys.executable, "-B", "-c", BOOTSTRAP + read_times],
            cwd=HERE,
            capture_output=True,
            text=True,
            check=True,
        )
        receipts = [
            json.loads(r) for r in self.receipts.read_text().splitlines() if r.strip()
        ]
        self.assertTrue(receipts)
        self.assertEqual(json.loads(result.stdout), [r["on_disk"] for r in receipts])


if __name__ == "__main__":
    unittest.main()
