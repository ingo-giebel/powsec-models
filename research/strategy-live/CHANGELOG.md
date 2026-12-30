---
title: "PoW Security Models live record of the strategies changelog"
document_type: "changelog"
status: "current"
version: "0.7.4"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-30"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models live record of the strategies changelog

This changelog records intentional changes to this directory of PoW Security Models and their consequences. Daily lines appended to `log.jsonl` and `receipts.jsonl` need no changelog entry.

## CHG-20261230-003

```yaml
id: "CHG-20261230-003"
date: "2026-12-30"
author: "Ingo Giebel"
category: "docs"
scope:
  - "research/strategy-live/AMENDMENTS.txt"
breaking: false
```

Operational Amendment 7 dates each strategy’s first 30-day window from its first logged forecast. The first 8,369 bytes and their seal are unchanged.

## CHG-20261230-002

```yaml
id: "CHG-20261230-002"
date: "2026-12-30"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/strategy-live/README.md"
  - "research/strategy-live/fetch_live.py"
  - "research/strategy-live/AMENDMENTS.txt"
  - "research/strategy-live/reproduce_from_github.py"
  - "research/strategy-live/test_live.py"
breaking: false
```

Records Operational Amendment 6 on evaluation and the annual Treasury and reverse repo refresh. Checks the extended seal, date rollover and duplicate days. Documents publication and the independent time witness.

## CHG-20261230-001

```yaml
id: "CHG-20261230-001"
date: "2026-12-30"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/strategy-live/test_live.py"
breaking: false
```

Moves `import reproduce_from_github` in [test_live.py](test_live.py) inside `test_fetch_bitstamp_hourly_extends_past_december_2026_to_current_utc_hour` (`F-04` of `review-20261230-01`) so copied workdir runs produced by `reproduce_from_github.py --workdir` start cleanly without `ModuleNotFoundError`.

## CHG-20261229-002

```yaml
id: "CHG-20261229-002"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/strategy-live/log.jsonl"
  - "research/strategy-live/receipts.jsonl"
  - "research/strategy-live/test_live.py"
  - "research/strategy-live/reproduce_from_github.py"
  - "research/strategy-live/README.md"
breaking: false
```

Publishes the December 28, 2026 decision line and hash-chained storage receipt (`6a6b8708ea15…`, stored `2026-12-29T06:14:55+00:00` before the December 29 US market close) while preserving the frozen `8,305`-byte and `415`-byte pre-trade prefixes byte-for-byte. Truncates shadow copies of `log.jsonl`, `receipts.jsonl`, and `AMENDMENTS.txt` to their frozen prefixes in `test_live.py` before appending synthetic days so growing-record checks remain invariant as the live record grows, hashes only the frozen `6,466`-byte prefix of `AMENDMENTS.txt` and downloads hourly Bitstamp prices through the current UTC hour in `reproduce_from_github.py`, documents partial `log.jsonl` decision-line repair and frozen `test_books.py` limits in `README.md` (`0.7.1`), and adds offline regression tests for already-extended records, ignored live scratch paths, sixth-amendment hash checks, partial decision lines, and post-December-2026 hourly Bitstamp fetches.

## CHG-20261229-001

```yaml
id: "CHG-20261229-001"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/strategy-live"
breaking: false
```

Records Operational Amendment 5 (`AMENDMENTS.txt`, keeping the pre-trade 4,055-byte prefix unchanged and leaving all frozen models, settings, and stored log and receipt lines unchanged): requires trailing newlines and valid JSON object lines in `log.jsonl` and `receipts.jsonl` before writing, requires current-session `y_URTH.json` and `y_BIL.json` prices plus the `16:00` New York hourly Bitcoin close in `btc-1h-tail.json` (without requiring the daily UTC Bitcoin candle), and documents partial-receipt recovery and unplanned NYSE closures in `README.md`. Isolates `test_live.py` calendar fixtures to the frozen `2026-12-24` byte prefix while validating the full real record in `test_original_record`, and expands offline tests for growing records, companion price freshness, missing newlines, partial JSON receipts, the `18:00` New York cutoff, and NYSE Rule 7.2 holidays.

## CHG-20261228-001

```yaml
id: "CHG-20261228-001"
date: "2026-12-28"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/strategy-live"
breaking: false
```

Compares the latest completed SPY session against the expected completed US trading day under the NYSE Rule 7.2 holiday calendar and exits nonzero naming both days when a download succeeds with stale prices, while preserving `NOTHING NEW` on weekends and NYSE holidays. Documents append-only interrupted-write recovery and the April 19, 2028 operating horizon of the frozen halving table, and adds offline regression tests covering stale downloads, holidays, and recovery. The frozen hashes, models, decisions and receipts are unchanged.

## CHG-20261227-002

```yaml
id: "CHG-20261227-002"
date: "2026-12-27"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/strategy-live"
breaking: false
```

Stops the run on a failed price refresh before checking for a new session and verifies the day and hash of every receipt against the log. The dated amendment and offline tests cover both checks. The reproducer checks the published program against its provenance entry. The frozen hashes, models, decisions and receipts are unchanged.

## CHG-20261227-001

```yaml
id: "CHG-20261227-001"
date: "2026-12-27"
author: "Ingo Giebel"
category: "feature"
scope:
  - "research/strategy-live/reproduce_from_github.py"
  - "research/strategy-live/README.md"
  - ".gitignore"
breaking: false
```

Adds `reproduce_from_github.py` for turnkey independent GitHub reproduction of the thirteen frozen strategies (materializing `root/`, verifying `HASHES.txt` with `provenance.csv` redaction cross-checks, optionally fetching public data and rebuilding `root/round10/networks.npz`, and invoking `live.py --replay`) without altering any frozen file hash in `HASHES.txt`. Updates `README.md` with step-by-step reproduction instructions and adds `.gitignore` rules for `research/strategy-live/root/`, `work.pkl*`, and `replay.pkl`.

## CHG-20261225-001

```yaml
id: "CHG-20261225-001"
date: "2026-12-25"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/strategy-live"
breaking: false
```

Publishes the December 24, 2026 decision line and hash-chained storage receipt (`e172fd19fa41…`, stored `2026-12-25T06:14:41+00:00`) for all thirteen frozen strategies before the first trade on December 28, 2026.

## CHG-20261224-002

```yaml
id: "CHG-20261224-002"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/strategy-live"
breaking: false
```

Adds the leading and the joint model before the first trade. The eleven older strategies and the logged line are unchanged.

## CHG-20261224-001

```yaml
id: "CHG-20261224-001"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/strategy-live"
breaking: false
```

Publishes the rules, programs, hashes and the first decision of the live record, before its first trade on December 28, 2026.
