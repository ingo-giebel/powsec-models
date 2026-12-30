"""Offline checks for live refresh failures, expected sessions, and the append-only decision record."""

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import urllib.parse
from datetime import UTC, datetime
from pathlib import Path
from unittest import mock
from zoneinfo import ZoneInfo

import numpy as np

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
REPO_TEST = unittest.skipUnless(
    HERE.parent.name == "research",
    "requires the research repository, not a standalone copy",
)
NY_TZ = ZoneInfo("America/New_York")

FROZEN_LOG_BYTES = 8305
FROZEN_RECEIPTS_BYTES = 415
FROZEN_AMENDMENTS_BYTES = 8369
FROZEN_LOG_SHA256 = "59939d6c48c568600af83602f9d110b054343b8a6764ed4b9155871674b1d327"
FROZEN_RECEIPTS_SHA256 = (
    "b97208134e7c07caf94d6c5c6a8e1a5843226fcb4580a90e9939be5b0791fee7"
)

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
        shutil.copyfile(HERE / "live.py", self.work / "live.py")
        self.log = self.work / "log.jsonl"
        self.receipts = self.work / "receipts.jsonl"
        frozen_log = (HERE / "log.jsonl").read_bytes()[:FROZEN_LOG_BYTES]
        frozen_receipts = (HERE / "receipts.jsonl").read_bytes()[:FROZEN_RECEIPTS_BYTES]
        self.assertEqual(len(frozen_log), FROZEN_LOG_BYTES)
        self.assertEqual(len(frozen_receipts), FROZEN_RECEIPTS_BYTES)
        self.assertEqual(hashlib.sha256(frozen_log).hexdigest(), FROZEN_LOG_SHA256)
        self.assertEqual(
            hashlib.sha256(frozen_receipts).hexdigest(), FROZEN_RECEIPTS_SHA256
        )
        self.log.write_bytes(frozen_log)
        self.receipts.write_bytes(frozen_receipts)
        self.day = json.loads(self.log.read_text(encoding="utf-8").splitlines()[-1])[
            "day"
        ]
        self.assertEqual(self.day, "2026-12-24")
        self.data_dir = self.work / "data"
        self.data_dir.mkdir()
        self.spy = self.data_dir / "y_SPY.json"
        self.urth = self.data_dir / "y_URTH.json"
        self.bil = self.data_dir / "y_BIL.json"
        self.btc_tail = self.data_dir / "btc-1h-tail.json"
        self.write_spy_days(self.day)
        # Default clock: Christmas morning after the 2026-12-24 session closed,
        # so checks remain deterministic on every future calendar date.
        self.default_now_utc = f"{self.day}T23:30:00+00:00"

    def write_yahoo(self, path, *days, adjcloses=None):
        stamps = [
            int(datetime.fromisoformat(day + "T15:00:00+00:00").timestamp())
            for day in days
        ]
        values = (
            [100.0 + index for index in range(len(days))]
            if adjcloses is None
            else list(adjcloses)
        )
        payload = {
            "chart": {
                "result": [
                    {
                        "timestamp": stamps,
                        "indicators": {"adjclose": [{"adjclose": values}]},
                    }
                ]
            }
        }
        path.write_text(json.dumps(payload), encoding="utf-8")

    def write_btc_tail(self, *days, closes=None, hour_ny=16):
        values = (
            [95000.0 + 100.0 * index for index in range(len(days))]
            if closes is None
            else list(closes)
        )
        ohlc = []
        for day, close in zip(days, values, strict=True):
            end_ny = datetime.fromisoformat(f"{day}T{hour_ny:02d}:00:00").replace(
                tzinfo=NY_TZ
            )
            bar_start = int(end_ny.timestamp()) - 3600
            ohlc.append({"timestamp": str(bar_start), "close": f"{close:.2f}"})
        self.btc_tail.write_text(json.dumps({"data": {"ohlc": ohlc}}), encoding="utf-8")

    def write_spy_days(self, *days):
        for path in (self.spy, self.urth, self.bil):
            self.write_yahoo(path, *days)
        self.write_btc_tail(*days)

    def stub_decide_code(self, *days):
        days_literal = repr(list(days))
        frozen_line2 = (
            (HERE / "log.jsonl")
            .read_bytes()[:FROZEN_LOG_BYTES]
            .decode("utf-8")
            .splitlines()[-1]
        )
        models_literal = repr(list(json.loads(frozen_line2)["decision"]))
        return f"""
import numpy as np
sys.modules['e'] = sys.modules['engine']
live.e.COST = [0.002, 0.0005, 0.0002]
idx = pd.to_datetime({days_literal})
n = len(idx)
p_df = pd.DataFrame({{
    'BTC': [100.0 + i for i in range(n)],
    'MSCI': [100.0 + 0.5 * i for i in range(n)],
    'TBILL': [100.0 + 0.01 * i for i in range(n)],
}}, index=idx)
f_df = pd.DataFrame({{'feat': [1.0 + 0.1 * i for i in range(n)]}}, index=idx)
models_names = {models_literal}
out_stub = {{
    k: (
        None if k in ('Gelernter Rhythmus', 'Eine Warnung genügt') else np.array([0.02, 0.01]),
        np.zeros(n + 1, dtype=int),
    )
    for k in models_names
}}
live.decide = lambda day: (p_df, f_df, dict(out_stub), {{2026: 120}})
"""

    def append_valid_record_line(self, log_path, receipts_path, day, on_disk):
        prev_lines = log_path.read_text(encoding="utf-8")[:-1].split("\n")
        prev_obj = json.loads(prev_lines[-1])
        entry = dict(
            prev_obj,
            day=day,
            written=on_disk,
            previous=hashlib.sha256(prev_lines[-1].encode("utf-8")).hexdigest(),
        )
        raw_line = json.dumps(entry, ensure_ascii=False)
        with log_path.open("a", encoding="utf-8") as handle:
            handle.write(raw_line + "\n")
        receipt = json.dumps(
            {
                "day": day,
                "sha256": hashlib.sha256(raw_line.encode("utf-8")).hexdigest(),
                "on_disk": on_disk,
            }
        )
        with receipts_path.open("a", encoding="utf-8") as handle:
            handle.write(receipt + "\n")
        return raw_line

    def make_research_shadow(self, source_research=None):
        shadow = Path(self.enterContext(tempfile.TemporaryDirectory())) / "research"
        if source_research is None:
            source_research = REPO_ROOT / "research"
        copied = {
            "run.py",
            "strategy-live/log.jsonl",
            "strategy-live/receipts.jsonl",
            "strategy-live/AMENDMENTS.txt",
            "strategy-live/live.py",
            "strategy-live/reproduce_from_github.py",
            "strategy-live/test_live.py",
        }
        scratch_prefixes = (
            "strategy-live/root/",
            "strategy-live/work.pkl",
            "strategy-live/replay.pkl",
        )
        for path in source_research.rglob("*"):
            if "__pycache__" in path.parts or path.suffix == ".pyc":
                continue
            rel = path.relative_to(source_research).as_posix()
            if rel == "strategy-live/root" or rel.startswith(scratch_prefixes):
                continue
            target = shadow / rel
            if path.is_dir() and not path.is_symlink():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            if rel in copied:
                shutil.copyfile(path, target)
            else:
                target.symlink_to(path.resolve() if path.is_symlink() else path)
        # Start from the frozen prefixes so days or operational notes that the real
        # record gains over time never repeat synthetic test additions.
        shadow_live = shadow / "strategy-live"
        for rel_name, prefix_len in (
            ("log.jsonl", FROZEN_LOG_BYTES),
            ("receipts.jsonl", FROZEN_RECEIPTS_BYTES),
            ("AMENDMENTS.txt", FROZEN_AMENDMENTS_BYTES),
        ):
            target = shadow_live / rel_name
            raw = target.read_bytes()
            self.assertGreaterEqual(len(raw), prefix_len, rel_name)
            target.write_bytes(raw[:prefix_len])
        return shadow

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

    def test_year_end_refresh(self):
        if str(HERE) not in sys.path:
            sys.path.insert(0, str(HERE))
        import fetch_live as fetch

        (self.work / "funding_01.json").write_text('[{"fundingTime": 1}]')
        (self.work / "tga").mkdir()
        (self.work / "tga/page1.json").touch()
        for stamp, years in (
            ("2026-12-31T23:30:00Z", [2026]),
            ("2027-01-01T00:01:00Z", [2026, 2027]),
            ("2027-01-04T06:14:00Z", [2026, 2027]),
            ("2027-01-05T06:14:00Z", [2026, 2027]),
        ):
            now = datetime.fromisoformat(stamp)
            with (
                self.subTest(stamp=stamp),
                mock.patch.object(fetch.dt, "datetime", wraps=datetime) as clock,
                mock.patch.multiple(
                    fetch,
                    D6=self.work,
                    G4=self.work,
                    S5=self.work,
                    D7=self.work,
                    R2=self.work,
                    bad=[],
                ),
                mock.patch.object(fetch.time, "sleep"),
                mock.patch.object(fetch, "put", return_value=False) as put,
                mock.patch.object(fetch, "raw", side_effect=OSError),
                mock.patch("urllib.request.urlopen", side_effect=OSError),
            ):
                clock.now.return_value = now
                fetch.refresh()
                clock.now.assert_called_once_with(UTC)
                requests = [
                    (path.name, url)
                    for call in put.call_args_list
                    for path, url, *_ in [call.args]
                    if path.parent.name in {"treasury", "rrp"}
                ]
                self.assertEqual(
                    [name for name, _ in requests],
                    [
                        f"{kind}_{yr}.csv"
                        for yr in years
                        for kind in ("yield", "real_yield")
                    ]
                    + [f"{yr}.json" for yr in years],
                )
                for name, url in requests:
                    yr = int(name.split(".")[0].split("_")[-1])
                    query = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)
                    if name.endswith(".csv"):
                        self.assertIn(f"/{yr}/all?", url)
                        self.assertEqual(query["field_tdr_date_value"], [str(yr)])
                        kind = name.rsplit("_", 1)[0]
                        self.assertEqual(
                            query["type"], [f"daily_treasury_{kind}_curve"]
                        )
                    else:
                        self.assertEqual(query["startDate"], [f"{yr}-01-01"])
                        end = stamp[:10] if yr == now.year else f"{yr}-12-31"
                        self.assertEqual(query["endDate"], [end])

    def test_failed_refresh_with_cached_session(self):
        result = self.run_live("y_SPY.json: HTTP 429")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("price source missing: y_SPY.json", result.stderr)
        self.assertNotIn("NOTHING NEW", result.stdout)

    def test_price_failures_precede_reading_the_session(self):
        self.spy.write_text("unreadable", encoding="utf-8")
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
        lines = self.log.read_text(encoding="utf-8").splitlines()
        last = json.loads(lines[-1]) | {"day": "2027-01-15"}
        lines[-1] = json.dumps(last)
        self.log.write_text("\n".join(lines) + "\n", encoding="utf-8")
        recs = self.receipts.read_text(encoding="utf-8").splitlines()
        recs[-1] = json.dumps(
            {
                "day": "2027-01-15",
                "sha256": hashlib.sha256(lines[-1].encode("utf-8")).hexdigest(),
                "on_disk": "2027-01-16T06:10:00+00:00",
            }
        )
        self.receipts.write_text("\n".join(recs) + "\n", encoding="utf-8")
        self.write_spy_days("2027-01-15")
        result = self.run_live(now_utc="2027-01-19T06:10:00+00:00")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "NOTHING NEW 2027-01-15")

    def test_nyse_holiday_calendar_and_1800_cutoff_sensitivity(self):
        self.write_spy_days("2026-12-28", "2026-12-29")
        code = """
# 1. 18:00 New York cutoff sensitivity (excludes unfinished session at 17:59, includes at 18:00).
assert str(live.expected_day('2026-12-29T22:59:59+00:00').date()) == '2026-12-28'
assert str(live.expected_day('2026-12-29T23:00:00+00:00').date()) == '2026-12-29'
assert str(live.expected_day('2027-07-06T21:59:59+00:00').date()) == '2027-07-02'
assert str(live.expected_day('2027-07-06T22:00:00+00:00').date()) == '2027-07-06'

live.now_ny = lambda: pd.Timestamp('2026-12-29T22:59:59+00:00').tz_convert('America/New_York')
assert str(live.last_day().date()) == '2026-12-28'
live.now_ny = lambda: pd.Timestamp('2026-12-29T23:00:00+00:00').tz_convert('America/New_York')
assert str(live.last_day().date()) == '2026-12-29'

# 2. New Year's Day: Jan 1 weekday, Jan 2 Monday observed, and NYSE Rule 7.2 Saturday Jan 1 (Dec 31 open).
assert live.nyse_holiday('2027-01-01')
assert str(live.expected_day('2027-01-01T23:30:00+00:00').date()) == '2026-12-31'
assert live.nyse_holiday('2023-01-02')
assert str(live.expected_day('2023-01-02T23:30:00+00:00').date()) == '2022-12-30'
assert not live.nyse_holiday('2024-01-02')
assert not live.nyse_holiday('2027-12-31')
assert not live.nyse_holiday('2021-12-31')
assert str(live.expected_day('2027-12-31T23:30:00+00:00').date()) == '2027-12-31'

# 3. MLK Day and Washington's Birthday.
assert live.nyse_holiday('2027-01-18')
assert live.nyse_holiday('2028-01-17')
assert live.nyse_holiday('2027-02-15')
assert live.nyse_holiday('2028-02-21')

# 4. Good Friday.
assert live.nyse_holiday('2027-03-26')
assert live.nyse_holiday('2028-04-14')

# 5. Memorial Day (last Monday of May).
assert live.nyse_holiday('2027-05-31')
assert live.nyse_holiday('2028-05-29')
assert not live.nyse_holiday('2027-05-24')
assert str(live.expected_day('2027-05-31T22:30:00+00:00').date()) == '2027-05-28'

# 6. Juneteenth and Independence Day.
assert live.nyse_holiday('2027-06-18')
assert live.nyse_holiday('2027-07-05')
assert live.nyse_holiday('2028-07-04')

# 7. Labor Day (first Monday of September).
assert live.nyse_holiday('2027-09-06')
assert live.nyse_holiday('2028-09-04')
assert not live.nyse_holiday('2027-09-13')
assert str(live.expected_day('2027-09-06T22:30:00+00:00').date()) == '2027-09-03'

# 8. Thanksgiving (fourth Thursday of November; Black Friday stays open with early close).
assert live.nyse_holiday('2027-11-25')
assert live.nyse_holiday('2028-11-23')
assert not live.nyse_holiday('2027-11-26')
assert live.close_hour('2027-11-26') == 13
assert str(live.expected_day('2027-11-25T23:30:00+00:00').date()) == '2027-11-24'

# 9. Christmas Day (weekday, Friday observed, Monday observed).
assert live.nyse_holiday('2026-12-25')
assert live.nyse_holiday('2027-12-24')
assert live.nyse_holiday('2022-12-26')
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
        prev_lines = self.log.read_text(encoding="utf-8").splitlines()
        prev_obj = json.loads(prev_lines[-1])
        crashed_entry = dict(
            prev_obj,
            day="2026-12-28",
            previous=hashlib.sha256(prev_lines[-1].encode("utf-8")).hexdigest(),
        )
        crashed_line = json.dumps(crashed_entry, ensure_ascii=False)
        self.log.write_text(
            "\n".join([*prev_lines, crashed_line]) + "\n", encoding="utf-8"
        )
        self.write_spy_days("2026-12-24", "2026-12-28", "2026-12-29")

        stopped = self.run_live(now_utc="2026-12-30T06:10:00+00:00")
        self.assertNotEqual(stopped.returncode, 0)
        self.assertIn("different line counts", stopped.stderr)

        # 2. Follow documented append-only recovery: append matching SHA-256 receipt with recovery UTC time.
        recovery_receipt = json.dumps(
            {
                "day": "2026-12-28",
                "sha256": hashlib.sha256(crashed_line.encode("utf-8")).hexdigest(),
                "on_disk": "2026-12-29T12:00:00+00:00",
            }
        )
        with self.receipts.open("a", encoding="utf-8") as handle:
            handle.write(recovery_receipt + "\n")

        # 3. Next trading day (2026-12-29) runs with stubbed decide() and stores its decision cleanly.
        stub_decide = self.stub_decide_code(
            "2026-12-23", "2026-12-24", "2026-12-28", "2026-12-29"
        )
        recovered = self.run_live(
            now_utc="2026-12-30T06:10:00+00:00", extra_code=stub_decide
        )
        self.assertEqual(recovered.returncode, 0, recovered.stderr)
        self.assertIn("LOGGED 2026-12-29", recovered.stdout)
        final_logs = [
            json.loads(line)
            for line in self.log.read_text(encoding="utf-8").splitlines()
        ]
        final_recs = [
            json.loads(line)
            for line in self.receipts.read_text(encoding="utf-8").splitlines()
        ]
        self.assertEqual(len(final_logs), len(final_recs))
        self.assertEqual(final_logs[-1]["day"], "2026-12-29")
        self.assertEqual(final_recs[-1]["day"], "2026-12-29")

    def test_missing_trailing_newlines_stop_before_writing_and_recover(self):
        self.write_spy_days("2026-12-24", "2026-12-28")
        stub = self.stub_decide_code("2026-12-23", "2026-12-24", "2026-12-28")

        for target, label in (
            (self.log, "log.jsonl"),
            (self.receipts, "receipts.jsonl"),
        ):
            with self.subTest(file=label):
                self.log.write_bytes(
                    (HERE / "log.jsonl").read_bytes()[:FROZEN_LOG_BYTES]
                )
                self.receipts.write_bytes(
                    (HERE / "receipts.jsonl").read_bytes()[:FROZEN_RECEIPTS_BYTES]
                )
                stripped = target.read_bytes()[:-1]
                target.write_bytes(stripped)
                log_before = self.log.read_bytes()
                rec_before = self.receipts.read_bytes()

                stopped = self.run_live(
                    now_utc="2026-12-28T23:30:00+00:00", extra_code=stub
                )
                self.assertNotEqual(stopped.returncode, 0)
                self.assertIn(f"{label}: missing final line break", stopped.stderr)
                self.assertNotIn("Traceback", stopped.stderr)
                self.assertEqual(self.log.read_bytes(), log_before)
                self.assertEqual(self.receipts.read_bytes(), rec_before)

                # Documented recovery: restore the missing final newline, then run.
                with target.open("ab") as handle:
                    handle.write(b"\n")
                recovered = self.run_live(
                    now_utc="2026-12-28T23:30:00+00:00", extra_code=stub
                )
                self.assertEqual(recovered.returncode, 0, recovered.stderr)
                self.assertIn("LOGGED 2026-12-28", recovered.stdout)

    def test_partial_receipt_json_stops_without_traceback_and_recovers(self):
        prev_lines = self.log.read_text(encoding="utf-8")[:-1].split("\n")
        prev_obj = json.loads(prev_lines[-1])
        crashed_entry = dict(
            prev_obj,
            day="2026-12-28",
            previous=hashlib.sha256(prev_lines[-1].encode("utf-8")).hexdigest(),
        )
        crashed_line = json.dumps(crashed_entry, ensure_ascii=False)
        self.log.write_text(
            "\n".join([*prev_lines, crashed_line]) + "\n", encoding="utf-8"
        )
        good_receipts = self.receipts.read_bytes()
        self.write_spy_days("2026-12-24", "2026-12-28", "2026-12-29")
        stub = self.stub_decide_code(
            "2026-12-23", "2026-12-24", "2026-12-28", "2026-12-29"
        )

        for fragment in (b'{"day": "2026-12-28", "sha256": "abc', b'{"day":\n', b"\n"):
            with self.subTest(fragment=fragment):
                self.receipts.write_bytes(good_receipts + fragment)
                log_before = self.log.read_bytes()
                rec_before = self.receipts.read_bytes()
                stopped = self.run_live(
                    now_utc="2026-12-30T06:10:00+00:00", extra_code=stub
                )
                self.assertNotEqual(stopped.returncode, 0)
                self.assertIn(
                    "receipts.jsonl: malformed JSON at line 3", stopped.stderr
                )
                self.assertNotIn("Traceback", stopped.stderr)
                self.assertNotIn("JSONDecodeError", stopped.stderr)
                self.assertEqual(self.log.read_bytes(), log_before)
                self.assertEqual(self.receipts.read_bytes(), rec_before)

        # Documented recovery: trim incomplete trailing fragment back to last newline,
        # append matching SHA-256 receipt with UTC recovery timestamp and newline.
        raw_rec = self.receipts.read_bytes()
        trimmed = raw_rec[: raw_rec.rfind(b"\n", 0, len(good_receipts)) + 1]
        self.assertEqual(trimmed, good_receipts)
        recovery_receipt = json.dumps(
            {
                "day": "2026-12-28",
                "sha256": hashlib.sha256(crashed_line.encode("utf-8")).hexdigest(),
                "on_disk": "2026-12-29T12:00:00+00:00",
            }
        )
        self.receipts.write_bytes(trimmed + (recovery_receipt + "\n").encode("utf-8"))

        recovered = self.run_live(now_utc="2026-12-30T06:10:00+00:00", extra_code=stub)
        self.assertEqual(recovered.returncode, 0, recovered.stderr)
        self.assertIn("LOGGED 2026-12-29", recovered.stdout)
        self.assertEqual(len(self.log.read_text(encoding="utf-8")[:-1].split("\n")), 4)
        self.assertEqual(
            len(self.receipts.read_text(encoding="utf-8")[:-1].split("\n")), 4
        )

    def test_companion_price_freshness_and_1830_run_without_daily_btc_candle(self):
        now_1830_ny = "2026-12-28T23:30:00+00:00"
        stub = self.stub_decide_code("2026-12-23", "2026-12-24", "2026-12-28")
        log_before = self.log.read_bytes()

        # 1. Stale y_URTH.json (world shares missing 2026-12-28, or null adjclose on 2026-12-28).
        self.write_spy_days("2026-12-24", "2026-12-28")
        self.write_yahoo(self.urth, "2026-12-24")
        res_urth = self.run_live(now_utc=now_1830_ny, extra_code=stub)
        self.assertNotEqual(res_urth.returncode, 0)
        self.assertIn("y_URTH.json", res_urth.stderr)
        self.assertIn("2026-12-28", res_urth.stderr)
        self.assertEqual(self.log.read_bytes(), log_before)

        self.write_yahoo(self.urth, "2026-12-24", "2026-12-28", adjcloses=[100.0, None])
        res_urth_null = self.run_live(now_utc=now_1830_ny, extra_code=stub)
        self.assertNotEqual(res_urth_null.returncode, 0)
        self.assertIn("y_URTH.json", res_urth_null.stderr)
        self.assertEqual(self.log.read_bytes(), log_before)

        # 2. Stale y_BIL.json (Treasury bills missing 2026-12-28).
        self.write_spy_days("2026-12-24", "2026-12-28")
        self.write_yahoo(self.bil, "2026-12-24")
        res_bil = self.run_live(now_utc=now_1830_ny, extra_code=stub)
        self.assertNotEqual(res_bil.returncode, 0)
        self.assertIn("y_BIL.json", res_bil.stderr)
        self.assertIn("2026-12-28", res_bil.stderr)
        self.assertEqual(self.log.read_bytes(), log_before)

        # 3. Stale btc-1h-tail.json (has 15:00 NY end bar on 2026-12-28, missing 16:00 NY bar).
        self.write_spy_days("2026-12-24", "2026-12-28")
        self.write_btc_tail("2026-12-28", hour_ny=15)
        res_btc = self.run_live(now_utc=now_1830_ny, extra_code=stub)
        self.assertNotEqual(res_btc.returncode, 0)
        self.assertIn("btc-1h-tail.json", res_btc.stderr)
        self.assertIn("2026-12-28", res_btc.stderr)
        self.assertEqual(self.log.read_bytes(), log_before)

        # 4. Normal run at 18:30 NY with current SPY/URTH/BIL/16:00-NY-BTC and NO daily UTC
        #    Bitcoin candle for 2026-12-28 in bitstamp.json stores its decision cleanly.
        self.write_spy_days("2026-12-24", "2026-12-28")
        bitstamp_daily = self.work / "forecast-models/round2/bitstamp.json"
        bitstamp_daily.parent.mkdir(parents=True, exist_ok=True)
        bitstamp_daily.write_text(
            json.dumps({"2026-12-27": [95000.0, 95500.0, 94500.0, 95200.0]}),
            encoding="utf-8",
        )
        ok_run = self.run_live(now_utc=now_1830_ny, extra_code=stub)
        self.assertEqual(ok_run.returncode, 0, ok_run.stderr)
        self.assertIn("LOGGED 2026-12-28", ok_run.stdout)
        logged = [
            json.loads(line)
            for line in self.log.read_text(encoding="utf-8")[:-1].split("\n")
        ]
        self.assertEqual(logged[-1]["day"], "2026-12-28")

    @REPO_TEST
    def test_paper_prints_current_provenance(self):
        prov_sha12 = hashlib.sha256(
            (HERE.parent / "provenance.csv").read_bytes()
        ).hexdigest()[:12]
        qmd_text = (REPO_ROOT / "paper/paper.qmd").read_text(encoding="utf-8")
        for marker in ("`research/checks`", "`research/provenance.csv`"):
            matching = [
                line
                for line in qmd_text.splitlines()
                if line.lstrip().startswith("|")
                and marker in line
                and "run.py verify" in line
            ]
            self.assertEqual(len(matching), 1, marker)
            digests = re.findall(r"`([0-9a-f]{12})`", matching[0])
            self.assertEqual(digests[0], prov_sha12)

    @REPO_TEST
    def test_growing_record_passes_lanes_and_rejects_prefix_or_chain_corruptions(self):
        shadow = self.make_research_shadow()
        shadow_live = shadow / "strategy-live"
        shadow_log = shadow_live / "log.jsonl"
        shadow_rec = shadow_live / "receipts.jsonl"
        shadow_amend = shadow_live / "AMENDMENTS.txt"
        shadow_prov = shadow / "provenance.csv"

        prov_sha12 = hashlib.sha256(shadow_prov.read_bytes()).hexdigest()[:12]
        for day, on_disk in (
            ("2026-12-28", "2026-12-28T23:31:00+00:00"),
            ("2026-12-29", "2026-12-29T23:31:00+00:00"),
            ("2026-12-30", "2026-12-30T23:31:00+00:00"),
        ):
            self.append_valid_record_line(shadow_log, shadow_rec, day, on_disk)
        with shadow_amend.open("a", encoding="utf-8") as handle:
            handle.write("7. 2026-12-31, operational note appended after freeze.\n")

        # 1. live.lines() and test_live.py pass when real log.jsonl has grown through Dec 30.
        read_days = 'print(json.dumps([x["day"] for x in live.lines()]))'
        lines_res = subprocess.run(
            [sys.executable, "-B", "-c", BOOTSTRAP + read_days],
            cwd=shadow_live,
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(
            json.loads(lines_res.stdout),
            ["2026-12-23", "2026-12-24", "2026-12-28", "2026-12-29", "2026-12-30"],
        )
        suite_res = subprocess.run(
            [
                sys.executable,
                "-B",
                "-m",
                "unittest",
                "test_live.LiveRecord.test_fresh_already_logged_session",
                "test_live.LiveRecord.test_stale_download_without_error_fails_and_names_both_days",
                "test_live.LiveRecord.test_original_record",
            ],
            cwd=shadow_live,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(suite_res.returncode, 0, suite_res.stderr)

        # 2. run.py verify passes on the grown record without touching provenance.csv.
        verify_ok = subprocess.run(
            [sys.executable, "-B", str(shadow / "run.py"), "verify"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(verify_ok.returncode, 0, verify_ok.stdout + verify_ok.stderr)
        self.assertIn(
            "852 files agree with provenance.csv, 32 plan hashes agree",
            verify_ok.stdout,
        )
        self.assertEqual(
            hashlib.sha256(shadow_prov.read_bytes()).hexdigest()[:12], prov_sha12
        )

        # 3. Negative checks on run.py verify: frozen-prefix mutations, broken appended chain,
        #    and missing appended receipt each fail.
        good_log = shadow_log.read_bytes()
        good_rec = shadow_rec.read_bytes()
        good_amend = shadow_amend.read_bytes()

        def assert_verify_fails(expected_text):
            failed = subprocess.run(
                [sys.executable, "-B", str(shadow / "run.py"), "verify"],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(failed.returncode, 0)
            self.assertIn(expected_text, failed.stdout)

        # 3a. 1-byte mutation inside frozen 8,305-byte log.jsonl prefix.
        mutated_log = bytearray(good_log)
        mutated_log[10] = ord("X") if mutated_log[10] != ord("X") else ord("Y")
        shadow_log.write_bytes(bytes(mutated_log))
        assert_verify_fails("strategy-live/log.jsonl: differs from provenance.csv")
        shadow_log.write_bytes(good_log)

        # 3b. 1-byte mutation inside frozen 415-byte receipts.jsonl prefix.
        mutated_rec = bytearray(good_rec)
        mutated_rec[10] = ord("X") if mutated_rec[10] != ord("X") else ord("Y")
        shadow_rec.write_bytes(bytes(mutated_rec))
        assert_verify_fails("strategy-live/receipts.jsonl: differs from provenance.csv")
        shadow_rec.write_bytes(good_rec)

        # 3c. 1-byte mutation inside frozen 4,055-byte pre-trade AMENDMENTS.txt prefix.
        mutated_amend = bytearray(good_amend)
        mutated_amend[10] = ord("X") if mutated_amend[10] != ord("X") else ord("Y")
        shadow_amend.write_bytes(bytes(mutated_amend))
        assert_verify_fails("strategy-live/AMENDMENTS.txt")
        shadow_amend.write_bytes(good_amend)

        # 3d. Broken hash chain in an appended line (line 4, 2026-12-29) with matching receipt.
        log_lines = good_log.decode("utf-8")[:-1].split("\n")
        rec_lines = good_rec.decode("utf-8")[:-1].split("\n")
        broken_obj = json.loads(log_lines[3]) | {"previous": "0" * 64}
        log_lines[3] = json.dumps(broken_obj, ensure_ascii=False)
        rec_lines[3] = json.dumps(
            json.loads(rec_lines[3])
            | {"sha256": hashlib.sha256(log_lines[3].encode("utf-8")).hexdigest()}
        )
        shadow_log.write_text("\n".join(log_lines) + "\n", encoding="utf-8")
        shadow_rec.write_text("\n".join(rec_lines) + "\n", encoding="utf-8")
        assert_verify_fails("strategy-live/log.jsonl: chain broken at line 4")
        shadow_log.write_bytes(good_log)
        shadow_rec.write_bytes(good_rec)

        # 3e. Missing appended receipt for line 5 (2026-12-30).
        shadow_rec.write_text(
            "\n".join(good_rec.decode("utf-8")[:-1].split("\n")[:-1]) + "\n",
            encoding="utf-8",
        )
        assert_verify_fails("different line counts (5 and 4)")
        shadow_rec.write_bytes(good_rec)

        # 3f. Even a matching receipt and valid chain cannot repeat a day.
        self.append_valid_record_line(
            shadow_log, shadow_rec, "2026-12-28", "2026-12-30T23:32:00+00:00"
        )
        assert_verify_fails("duplicate day 2026-12-28 at line 6")
        shadow_log.write_bytes(good_log)
        shadow_rec.write_bytes(good_rec)

        # 4. Making a fresh shadow from an already-extended 4-line or 5-line source tree
        #    truncates back to the frozen prefixes and yields identical growing-record checks.
        nested_shadow = self.make_research_shadow(source_research=shadow)
        nested_live = nested_shadow / "strategy-live"
        nested_log = nested_live / "log.jsonl"
        nested_rec = nested_live / "receipts.jsonl"
        self.assertEqual(len(nested_log.read_bytes()), FROZEN_LOG_BYTES)
        self.assertEqual(len(nested_rec.read_bytes()), FROZEN_RECEIPTS_BYTES)
        self.assertEqual(
            len((nested_live / "AMENDMENTS.txt").read_bytes()), FROZEN_AMENDMENTS_BYTES
        )
        for day, on_disk in (
            ("2026-12-28", "2026-12-28T23:31:00+00:00"),
            ("2026-12-29", "2026-12-29T23:31:00+00:00"),
            ("2026-12-30", "2026-12-30T23:31:00+00:00"),
        ):
            self.append_valid_record_line(nested_log, nested_rec, day, on_disk)
        nested_days = [
            json.loads(line)["day"]
            for line in nested_log.read_text(encoding="utf-8")[:-1].split("\n")
        ]
        self.assertEqual(
            nested_days,
            ["2026-12-23", "2026-12-24", "2026-12-28", "2026-12-29", "2026-12-30"],
        )
        nested_verify = subprocess.run(
            [sys.executable, "-B", str(nested_shadow / "run.py"), "verify"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(
            nested_verify.returncode, 0, nested_verify.stdout + nested_verify.stderr
        )

    @REPO_TEST
    def test_verify_ignores_live_scratch_and_rejects_unlisted_file(self):
        shadow = self.make_research_shadow()
        shadow_live = shadow / "strategy-live"
        dummy = shadow_live / "root/dummy"
        dummy.parent.mkdir(parents=True, exist_ok=True)
        dummy.write_text("scratch\n", encoding="utf-8")
        (shadow_live / "work.pkl").write_bytes(b"work")
        (shadow_live / "replay.pkl").write_bytes(b"replay")

        ok = subprocess.run(
            [sys.executable, "-B", str(shadow / "run.py"), "verify"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
        self.assertIn(
            "852 files agree with provenance.csv, 32 plan hashes agree", ok.stdout
        )

        unlisted = shadow_live / "unlisted.txt"
        unlisted.write_text("unexpected\n", encoding="utf-8")
        failed = subprocess.run(
            [sys.executable, "-B", str(shadow / "run.py"), "verify"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn(
            "strategy-live/unlisted.txt: not listed in provenance.csv", failed.stdout
        )

    @REPO_TEST
    def test_reproduce_check_code_hashes_accepts_next_amendment_and_rejects_prefix_mutation(
        self,
    ):
        shadow = self.make_research_shadow()
        shadow_live = shadow / "strategy-live"
        shadow_amend = shadow_live / "AMENDMENTS.txt"
        with shadow_amend.open("a", encoding="utf-8") as handle:
            handle.write("7. 2026-12-31, operational note appended after freeze.\n")
        good_amend = shadow_amend.read_bytes()
        self.assertGreater(len(good_amend), FROZEN_AMENDMENTS_BYTES)

        ok = subprocess.run(
            [
                sys.executable,
                "-B",
                str(shadow_live / "reproduce_from_github.py"),
                "--check-code-hashes",
            ],
            cwd=shadow_live,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
        self.assertIn("[CHANGE-OK]   AMENDMENTS.md", ok.stdout)
        self.assertIn("[CHANGE-OK]   fetch_live.py", ok.stdout)
        self.assertIn("failures=0", ok.stdout)

        # Materialized strategy-live/root/ from reproduce_from_github.py stays clean under verify.
        verify_ok = subprocess.run(
            [sys.executable, "-B", str(shadow / "run.py"), "verify"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(verify_ok.returncode, 0, verify_ok.stdout + verify_ok.stderr)

        for index in (10, 5000, FROZEN_AMENDMENTS_BYTES - 1):
            with self.subTest(mutated_byte_index=index):
                mutated = bytearray(good_amend)
                mutated[index] = ord("X") if mutated[index] != ord("X") else ord("Y")
                shadow_amend.write_bytes(bytes(mutated))
                bad = subprocess.run(
                    [
                        sys.executable,
                        "-B",
                        str(shadow_live / "reproduce_from_github.py"),
                        "--check-code-hashes",
                    ],
                    cwd=shadow_live,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertNotEqual(bad.returncode, 0)
                self.assertIn("[FAIL]        AMENDMENTS.md", bad.stdout)
        shadow_amend.write_bytes(good_amend)

    def test_partial_log_decision_line_stops_and_recovers_after_trim(self):
        good_log = self.log.read_bytes()
        good_rec = self.receipts.read_bytes()
        self.write_spy_days("2026-12-24", "2026-12-28")
        stub = self.stub_decide_code("2026-12-23", "2026-12-24", "2026-12-28")
        now_1830_ny = "2026-12-28T23:30:00+00:00"

        for fragment, expected_err in (
            (
                b'{"day": "2026-12-28", "written": "2026-12-29',
                "log.jsonl: malformed JSON at line 3",
            ),
            (
                b'{"day": "2026-12-28", "decision": {"B\xc3',
                "log.jsonl: invalid UTF-8",
            ),
        ):
            with self.subTest(expected_err=expected_err):
                self.log.write_bytes(good_log + fragment)
                log_before = self.log.read_bytes()
                stopped = self.run_live(now_utc=now_1830_ny, extra_code=stub)
                self.assertNotEqual(stopped.returncode, 0)
                self.assertIn(expected_err, stopped.stderr)
                self.assertNotIn("Traceback", stopped.stderr)
                self.assertEqual(self.log.read_bytes(), log_before)
                self.assertEqual(self.receipts.read_bytes(), good_rec)

        # Documented repair: remove only the incomplete trailing fragment back to previous '\n'.
        raw_log = self.log.read_bytes()
        trimmed = raw_log[: raw_log.rfind(b"\n") + 1]
        self.assertEqual(trimmed, good_log)
        self.log.write_bytes(trimmed)

        recovered = self.run_live(now_utc=now_1830_ny, extra_code=stub)
        self.assertEqual(recovered.returncode, 0, recovered.stderr)
        self.assertIn("LOGGED 2026-12-28", recovered.stdout)
        self.assertEqual(len(self.log.read_text(encoding="utf-8")[:-1].split("\n")), 3)
        self.assertEqual(
            len(self.receipts.read_text(encoding="utf-8")[:-1].split("\n")), 3
        )

    @REPO_TEST
    def test_fetch_bitstamp_hourly_extends_past_december_2026_to_current_utc_hour(self):
        # Imported here because a reproduction work directory has no copy of this module.
        if str(HERE) not in sys.path:
            sys.path.insert(0, str(HERE))
        import reproduce_from_github

        march_2027 = datetime(2027, 3, 15, 12, 34, 56, tzinfo=UTC)
        expected_end_ts = int(march_2027.timestamp()) // 3600 * 3600
        default_end_ts = int(reproduce_from_github.CONFIG["default_end_utc_epoch"])
        self.assertGreater(expected_end_ts, default_end_ts)

        root = self.work / "repro-root"
        (root / "round4/shared-data").mkdir(parents=True, exist_ok=True)
        requested_starts: list[int] = []

        def fake_http_get_json(url, timeout, tries, base_wait):
            params = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)
            start = int(params["start"][0])
            step = int(params["step"][0])
            limit = int(params["limit"][0])
            requested_starts.append(start)
            return {
                "data": {
                    "ohlc": [
                        {
                            "timestamp": str(start + step * idx),
                            "open": "95000.0",
                            "high": "95100.0",
                            "low": "94900.0",
                            "close": "95050.0",
                            "volume": "12.5",
                        }
                        for idx in range(limit)
                    ]
                }
            }

        with (
            mock.patch.dict(
                reproduce_from_github.CONFIG, {"bitstamp_hourly_coins": {"btc": 2026}}
            ),
            mock.patch.object(
                reproduce_from_github.time,
                "time",
                return_value=march_2027.timestamp(),
            ),
            mock.patch.object(reproduce_from_github.time, "sleep"),
            mock.patch.object(
                reproduce_from_github, "http_get_json", side_effect=fake_http_get_json
            ),
        ):
            reproduce_from_github.fetch_bitstamp_hourly(
                root, timeout=5, tries=1, base_wait=0.0
            )

        self.assertTrue(requested_starts)
        self.assertGreater(requested_starts[-1], default_end_ts)
        self.assertGreaterEqual(requested_starts[-1] + 1000 * 3600, expected_end_ts)
        with np.load(root / "round4/shared-data/btc-1h.npz") as archive:
            ts = archive["ts"]
        start_2026 = int(datetime(2026, 1, 1, tzinfo=UTC).timestamp())
        self.assertEqual(int(ts[0]), start_2026)
        self.assertEqual(int(ts[-1]), expected_end_ts - 3600)
        self.assertEqual(set(np.diff(ts).tolist()), {3600})
        self.assertIn(default_end_ts, set(ts.tolist()))

    def assert_stopped(self, reason):
        result = self.run_live()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(reason, result.stderr)
        self.assertNotIn("NOTHING NEW", result.stdout)

    def test_changed_last_line(self):
        lines = self.log.read_text(encoding="utf-8").splitlines()
        lines[-1] = json.dumps(json.loads(lines[-1]) | {"money": {"changed": 1}})
        self.log.write_text("\n".join(lines) + "\n", encoding="utf-8")
        self.assert_stopped("receipt mismatch")

    def test_deleted_last_line(self):
        self.log.write_text(
            "\n".join(self.log.read_text(encoding="utf-8").splitlines()[:-1]) + "\n",
            encoding="utf-8",
        )
        self.assert_stopped("different line counts")

    def test_wrong_receipt_day(self):
        lines = self.receipts.read_text(encoding="utf-8").splitlines()
        lines[-1] = json.dumps(json.loads(lines[-1]) | {"day": "2000-01-01"})
        self.receipts.write_text("\n".join(lines) + "\n", encoding="utf-8")
        self.assert_stopped("receipt mismatch")

    def test_missing_receipts(self):
        self.receipts.rename(self.work / "missing")
        self.assert_stopped("different line counts")

    def test_broken_chain_with_matching_receipt(self):
        lines = self.log.read_text(encoding="utf-8").splitlines()
        lines[-1] = json.dumps(json.loads(lines[-1]) | {"previous": "wrong"})
        self.log.write_text("\n".join(lines) + "\n", encoding="utf-8")
        receipts = self.receipts.read_text(encoding="utf-8").splitlines()
        digest = hashlib.sha256(lines[-1].encode("utf-8")).hexdigest()
        receipts[-1] = json.dumps(json.loads(receipts[-1]) | {"sha256": digest})
        self.receipts.write_text("\n".join(receipts) + "\n", encoding="utf-8")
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
        real_receipts_path = HERE / "receipts.jsonl"
        self.assertTrue(real_receipts_path.read_bytes().endswith(b"\n"))
        receipts = [
            json.loads(r)
            for r in real_receipts_path.read_text(encoding="utf-8")[:-1].split("\n")
        ]
        self.assertTrue(receipts)
        self.assertEqual(json.loads(result.stdout), [r["on_disk"] for r in receipts])


if __name__ == "__main__":
    unittest.main()
