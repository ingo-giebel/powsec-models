"""Offline checks for live refresh failures and the append-only decision record."""

import hashlib
import json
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
import sys
from pathlib import Path
from types import SimpleNamespace

for name in 'm6 models engine run6 rhythm6 m7 run7 net7 waveb lead10'.split():
    sys.modules[name] = SimpleNamespace()
sys.modules['m6'].S5 = Path.cwd()
sys.modules['fetch_live'] = SimpleNamespace(refresh=lambda: sys.argv[1:])
import live
"""


class LiveRecord(unittest.TestCase):
    def setUp(self):
        self.work = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for name in ("live.py", "log.jsonl", "receipts.jsonl"):
            shutil.copyfile(HERE / name, self.work / name)
        self.log = self.work / "log.jsonl"
        self.receipts = self.work / "receipts.jsonl"
        self.day = json.loads(self.log.read_text().splitlines()[-1])["day"]
        stamp = int(datetime.fromisoformat(self.day + "T15:00:00+00:00").timestamp())
        self.spy = self.work / "data/y_SPY.json"
        self.spy.parent.mkdir()
        self.spy.write_text(json.dumps({"chart": {"result": [{"timestamp": [stamp]}]}}))

    def run_live(self, *failures):
        return subprocess.run(
            [sys.executable, "-B", "-c", BOOTSTRAP + "live.main()", *failures],
            cwd=self.work,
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
