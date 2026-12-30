---
title: "PoW Security Models live record of the strategies"
document_type: "readme"
status: "current"
version: "0.7.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-30"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models live record of the strategies

This directory holds the setup of a live record: thirteen frozen strategies decide after every US trading day, with play money. Only new prices can show whether the lead of the past was real.

## 1. Rules

- **Start:** $100,000 for each strategy at the close of December 28, 2026. Both pre-trade baseline lines are in the log: eleven strategies for December 23, and all thirteen frozen strategies for December 24 (stored on December 25 at 06:14:41 UTC with six calls for Bitcoin and seven for world shares).
- **Decision:** after each US trading day, every strategy names what it holds next: Bitcoin (`B`), world shares (`M`) or US Treasury bills (`T`).
- **Trade:** at the close of the next US trading day, with the costs of the earlier tests.
- **No second chance:** a decision counts only for that one day, and only if it was stored before the close. Otherwise it is void, and the strategy keeps what it holds.
- **No changes:** models and settings stay as they are. [HASHES.txt](HASHES.txt) preserves the original hashes. [provenance.csv](../provenance.csv) records the original and published hashes, including the path replacement in `models.py` and the operational amendments to `live.py`; `research/run.py verify` checks the frozen byte prefixes of `log.jsonl`, `receipts.jsonl` and `AMENDMENTS.txt` while verifying full hash-chain and receipt continuity across all appended lines.

The [December 27 and December 28 pre-trade amendments and December 29 operational amendment](AMENDMENTS.txt) add five operational checks while leaving all frozen models, settings, and stored log and receipt lines unchanged (Operational Amendment 5 of December 29, 2026 is the first operational amendment recorded after the December 28 US close of the first trade, before any December 28 decision line had been logged). A failed refresh of SPY, URTH, BIL, hourly Bitcoin prices or Bitstamp stops the run with a nonzero exit code and names the source before the program reads the saved SPY session. After a successful refresh, `lines()` requires both [log.jsonl](log.jsonl) and [receipts.jsonl](receipts.jsonl) (whenever non-empty) to end with a newline (`\n`), parses every line of both files as a JSON object without skipping blank lines (turning a truncated fragment, malformed JSON, missing field, or missing final line break into a named nonzero stop before writing), checks the previous-line SHA-256 chain, and requires one receipt per log line in order with matching day and SHA-256 hash. Next, the program compares the latest completed SPY session (`18:00` New York cutoff) with the expected completed US trading day under the NYSE Rule 7.2 holiday calendar: if `y_SPY.json` lacks the latest completed session, the run exits nonzero and names both days, whereas weekends and scheduled full-day NYSE market holidays return `NOTHING NEW` with exit code 0. On an unscheduled full-day NYSE exchange closure (not covered by NYSE Rule 7.2), no new SPY session appears while `expected_day()` advances after `18:00` New York, so the program exits nonzero reporting stale `y_SPY.json` data and writes nothing until the next completed session is available. Finally, the program requires `y_URTH.json` (world shares) and `y_BIL.json` (US Treasury bills) to contain a valid positive price on the latest completed SPY session date and requires `btc-1h-tail.json` to contain a finite positive close for the 1-hour Bitstamp Bitcoin candle ending at `16:00` New York on that date (candle start `15:00` New York), exiting nonzero and naming the stale file and date if any is missing; the daily UTC Bitcoin candle (`bitstamp.json`), which closes at `00:00` UTC after the US close, is not required for that date.

If a crash leaves a missing final line break after a complete valid JSON line in [log.jsonl](log.jsonl) or [receipts.jsonl](receipts.jsonl), the next run stops with `missing final line break`; append only `\n` to restore the line boundary. A decision line in [log.jsonl](log.jsonl) that was written only in part (`log.jsonl: malformed JSON at line N`, where N is the last line, or `log.jsonl: invalid UTF-8`; in both cases the last line has no line break) has no receipt and was never stored: remove only this fragment back to the previous `\n` and run again. If a run is interrupted after flushing a complete JSON decision line to [log.jsonl](log.jsonl) and before flushing its receipt to [receipts.jsonl](receipts.jsonl), the next run stops with `different line counts` (or with `receipts.jsonl: malformed JSON at line N` if a crash truncated [receipts.jsonl](receipts.jsonl) mid-line). To recover without breaking the append-only audit trail, keep all complete lines intact, remove only any incomplete trailing byte fragment in [receipts.jsonl](receipts.jsonl) back to the previous `\n`, append one complete receipt line `{"day": "<YYYY-MM-DD>", "sha256": "<sha256-of-log-line>", "on_disk": "<recovery-UTC-ISO-8601>"}` followed by `\n` to [receipts.jsonl](receipts.jsonl), and record the event as a dated operational entry in [AMENDMENTS.txt](AMENDMENTS.txt) stating whether the decision counts: it counts only if the recovery `on_disk` timestamp precedes the next US market close (`16:00` or `13:00` New York), and otherwise remains in the hash chain as void so all strategies keep their prior holdings.

Run `python3.14 -B research/strategy-live/test_live.py` from the repository root to check all guards and the interrupted-write recovery offline. The tests read the original record and change only temporary copies. They need no downloaded models or market data. The last check of `test_books.py` holds only while every line of the real log was stored before the close of the next weekday; a void line, or a line for the day before a holiday stored after that holiday, makes it print `BOOKS WRONG` although the record is valid. From November 26, 2027, its check of the short sessions fails for every record, because its list ends on December 24, 2026.

[Operational Amendment 6](AMENDMENTS.txt), dated 2026-12-30, fixes the main question: does the leading model end 2030 with more money after costs than holding Bitcoin? A model with no true lead would pass about half the time, so a pass cannot establish skill. The secondary measure is the correlation of forecast and realized 30-day return differences, first tested after 48 non-overlapping cases for each of the 11 strategies with numerical forecasts. Interim and annual reports and comparisons across the 13 strategies give descriptive ranges without p-values.

The same amendment extends [fetch_live.py](fetch_live.py) to refresh nominal and real Treasury yields and New York Fed reverse repos for every year since 2026 through the current UTC year. Check for the December 31 observations after 21:30 UTC and retry if necessary. No model or stored line changes.

Yahoo Finance adjusts historical ETF closes for dividends and splits. In a one-year comparison, earlier `close` values shifted by about 1.2% for world shares and 3.7% for bills. Do not divide closes from different downloads: `money` uses prices adjusted together and remains the exact total-return account after costs.

## 2. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [live.py](live.py) | Loads the data, lets the strategies decide and writes the log |
| [fetch_live.py](fetch_live.py) | Refreshes the data |
| [reproduce_from_github.py](reproduce_from_github.py) | Materializes `root/`, verifies digests, optionally fetches public data and rebuilds `networks.npz`, and replays `live.py` from a clean clone |
| [models.py](models.py) | Program of the first test; the last trading day is passed in |
| [lead10.py](lead10.py) | The leading model and the joint rule |
| [rhythm6.py](rhythm6.py) | Program of the second test; the years are open-ended |
| [m7.py](m7.py) | Program of the third test; hourly prices of ether and litecoin are extended |
| [raw.py](raw.py) | Reader of the economic data of round 4; the years are open-ended |
| [log.jsonl](log.jsonl) | The decisions |
| [receipts.jsonl](receipts.jsonl) | Time at which each line was stored |
| [HASHES.txt](HASHES.txt) | Hashes of all programs, as frozen |
| [AMENDMENTS.txt](AMENDMENTS.txt) | Dated pre-trade and operational amendments (models and stored lines unchanged after freeze) |
| [test_books.py](test_books.py) | Tests of money, sessions and late decisions |
| [test_books.txt](test_books.txt) | Printed output of `test_books.py` |
| [test_live.py](test_live.py) | Offline checks of failed refreshes, companion price freshness, NYSE calendar cutoffs, interrupted-write recovery and growing-record prefix verification |
| [test_main.py](test_main.py) | Test of a whole run without data |
| [test_main.txt](test_main.txt) | Printed output of `test_main.py` |
| [compare_replay.py](compare_replay.py) | Compares the live program with the earlier tests |
| [compare_replay.txt](compare_replay.txt) | Printed output: days with another decision, because sources had corrected values |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |

## 3. The strategies

Table 2 lists them. The log uses German names.

**Table 2.** Frozen strategies. `Name in the log` is the key in `log.jsonl`, `Strategy` explains it, and `Holds` gives the logged decision for December 24, 2026.

| Name in the log | Strategy | Holds |
|---|---|---|
| Baseline | Average of nine models, chosen on 2016 to 2019 | Bitcoin |
| Alle Daten + Halving-Termine | Boosted trees on all data and the halving | Bitcoin |
| Börsenstress | Market stress and credit | World shares |
| Geplant ohne Kalender | Main model 1 of the second test, without the halving | World shares |
| Geplant mit Kalender | Main model 2 of the second test, with the halving | World shares |
| Gelernter Rhythmus | Rhythm learned from past prices | World shares |
| Rhythmus + Dollar | The same with the dollar | World shares |
| Bäume aus drei Währungen | Boosted trees trained on three coins | Bitcoin |
| Vier Netze gemittelt | Average of four ways to train a network | Bitcoin |
| Netz ohne Nachtraining | Network trained once | Bitcoin |
| Netz mit Nachtraining | Network trained further every month | Bitcoin |
| Rhythmus + Blasennetz | Leading model: rhythm and bubble network | World shares |
| Eine Warnung genügt | Joint model: Bitcoin only if neither the leading model nor market stress warns | World shares |

The last two strategies were added on December 24, 2026, after their results since 2020 were known; [AMENDMENTS.txt](AMENDMENTS.txt) says how. The networks of the leading model keep their weights of January 2026. The file with these weights is not published, because it is binary; [weights10.py](../round-10-strategy/weights10.py) writes it, and [HASHES.txt](HASHES.txt) gives its hash.

The models with the halving assume that the present cycle lasts 1,461 days, until April 20, 2028. Because the frozen `HALVINGS` table in [models.py](models.py) ends on `2028-04-20`, **April 19, 2028** (`2028-04-19`) is the last operating day of the unmodified program; from April 20, 2028, onward it stops with an index error unless extended by a documented amendment before then. For finished cycles the models use the true dates, which are known today. The error of the past tests therefore does not exist here.

## 4. What the record can prove, and what not

After `live.py` stores a decision and its receipt, run [publish-live-line.sh](../../programs/shell/publish-live-line.sh) immediately with `--live-dir DIR` or set `POWSEC_LIVE_DIR`. The publisher checks both files against `origin/main` in a temporary checkout. It rejects changed old bytes, incomplete lines, broken hashes, unmatched receipts and duplicate days. Only the first valid, timely decision for a day can count; a duplicate stops publication and `research/run.py verify` even with a matching receipt. Investigate before continuing. Never replace a published line.

Each log line after the first carries the preceding line’s hash. The times in [receipts.jsonl](receipts.jsonl) and the Git commit come from the recording computer. The GitHub Actions CI run start time for that push is an external witness: the commit existed by then. It cannot prove the earlier local write time.

The live record can be reproduced independently from a clean clone of this repository using [reproduce_from_github.py](reproduce_from_github.py). It materializes the `root/` layout expected by `live.py` and `fetch_live.py` directly from the tracked repository modules (including the exact compact `root/round5/strategy/config.json` matching [HASHES.txt](HASHES.txt)), verifies code and config digests against [HASHES.txt](HASHES.txt) and [provenance.csv](../provenance.csv), optionally downloads all public unauthenticated data series and deterministically rebuilds `root/round10/networks.npz`, and runs `live.py --replay <YYYY-MM-DD>`:

```bash
# 1. Materialize root/ in an isolated workspace and verify frozen code digests
python3.14 research/strategy-live/reproduce_from_github.py \
  --workdir /tmp/powsec-live-repro \
  --check-code-hashes

# 2. Download public raw series, rebuild root/round10/networks.npz (requires curl, soffice, PyTorch),
#    and replay a trading day's 13 frozen strategy calls
python3.14 research/strategy-live/reproduce_from_github.py \
  --workdir /tmp/powsec-live-repro \
  --fetch-and-build \
  --replay 2026-12-23
```

Omitting `--workdir` materializes the gitignored `research/strategy-live/root/` workspace inside the clone while keeping `git status` clean. If upstream providers later revise historical macro or price series, a fresh download sees the revised history whereas the hash-chained `log.jsonl` and `receipts.jsonl` preserve the exact point-in-time decisions stored before each US market close.
