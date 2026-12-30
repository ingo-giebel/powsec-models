---
title: "PoW Security Models forecast research changelog"
document_type: "changelog"
status: "current"
version: "0.24.6"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-30"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models forecast research changelog

This changelog records intentional changes to the forecast research of PoW Security Models and their consequences.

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

Operational Amendment 7 clarifies that each strategy’s first 30-day window starts with its first logged forecast. Ten windows end on 2027-01-22 and the first Rhythmus + Blasennetz window ends on 2027-01-23. The sealed prefix and stored records are unchanged.

## CHG-20261230-002

```yaml
id: "CHG-20261230-002"
date: "2026-12-30"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/README.md"
  - "research/SOURCES.md"
  - "research/KNOWN-ISSUES.md"
  - "research/run.py"
  - "research/provenance.csv"
  - "research/strategy-live"
breaking: false
```

Corrects the research sources and known issues, restores three truncated table rows, and adds a one-minute check and seven post-hoc limits. Extends the live amendment seal and rejects duplicate days.

## CHG-20261230-001

```yaml
id: "CHG-20261230-001"
date: "2026-12-30"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/provenance.csv"
  - "research/round-20-coupled-rust/README.md"
  - "research/strategy-live/test_live.py"
breaking: false
```

Defers `import reproduce_from_github` in `research/strategy-live/test_live.py` so standalone workdir copies start without `ModuleNotFoundError`, updates the `reproduce_from_github.py` and `test_live.py` amendment notes and `test_live.py` digest in `research/provenance.csv` (`ca8dd341f50c`, `F-04` of `review-20261230-01`), and qualifies the primary `saturating_divisive` alignment description beneath Table 2 of `research/round-20-coupled-rust/README.md` (`0.2.4`, `F-05` of `review-20261230-01`).

## CHG-20261229-006

```yaml
id: "CHG-20261229-006"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/README.md"
  - "research/PLANS.md"
  - "research/round-18-horizons/README.md"
  - "research/round-20-coupled-rust/README.md"
breaking: false
```

Qualifies plan-order and commit-timestamp disclosures in `research/README.md`, `research/PLANS.md` (author times and rewritten commit times for Round 15 `591e2da`/`28aa2ef` and Round 19 `AMENDMENTS.txt`/`correction19.json`, plus the Table 1 file-time caption disclosure while keeping `64 of 338` unchanged), and `research/round-18-horizons/README.md`, updates `research/README.md` provenance counts (`644` unchanged, `80` indentation-only, `110` modified, `1` added after the first review, `17` recreated outputs, plus frozen-prefix and full-chain live verification), and aligns settling-tick means and the `-0.12` to `-0.27` alignment range in `research/round-20-coupled-rust/README.md`.

## CHG-20261229-005

```yaml
id: "CHG-20261229-005"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/run.py"
  - "research/provenance.csv"
  - "research/strategy-live"
breaking: false
```

Publishes the December 28, 2026 live decision line and receipt in `strategy-live/log.jsonl` and `strategy-live/receipts.jsonl` (`2026-12-29T06:14:55+00:00`), excludes gitignored live scratch paths (`strategy-live/root/`, `strategy-live/work.pkl`, `strategy-live/replay.pkl`) from unlisted-file errors in `research/run.py verify`, isolates `strategy-live/test_live.py` shadow trees to the frozen byte prefixes across any record length, updates `strategy-live/reproduce_from_github.py` to hash the frozen `6,466`-byte `AMENDMENTS.txt` prefix and fetch hourly Bitstamp candles through the current UTC hour, documents partial `log.jsonl` fragment repair and frozen `test_books.py` limits in `strategy-live/README.md`, and updates `provenance.csv` (`a5fbeb29e654`) while keeping all 32 plan seals and frozen prefixes unchanged.

## CHG-20261229-004

```yaml
id: "CHG-20261229-004"
date: "2026-12-29"
author: "Ingo Giebel"
category: "docs"
scope:
  - "research/CHANGELOG.md"
breaking: false
```

Supplements `CHG-20261228-001` (`4770f56..5402649`) by recording the December 28 updates to `research/README.md` (`0.15.3`: share-matched null comparison `checks/share-matched-null.py`, two-step Round 11 `$18M` to `$1,786` surviving-coins and `$49` all-`551`-pairs decomposition, Round 18 `$600,168` matched Ridge figure, and planned-before-run terminology) and `research/KNOWN-ISSUES.md` (`0.13.2`: qualifying entry `135` as describing the sealed Round 14 runs while the active program uses the configured exponent in both modes, and correcting the Round 14 run commit in entry `138` from `80f46f5` to `b6bd961`).

## CHG-20261229-003

```yaml
id: "CHG-20261229-003"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/README.md"
  - "research/round-20-coupled-rust/README.md"
  - "research/checks/round-20-second-program/README.md"
breaking: false
```

Replaces Round 20 settling-cause statements in `research/README.md` and `research/round-20-coupled-rust/README.md` with the empirical 32-tick settling and saturating-divisive-normalization speed result from `ablation20.json`, and documents the clean-clone replay commands at reviewed commit `6258ac0` in `research/checks/round-20-second-program/README.md` without modifying any sealed files.

## CHG-20261229-002

```yaml
id: "CHG-20261229-002"
date: "2026-12-29"
author: "Ingo Giebel"
category: "docs"
scope:
  - "research/PLANS.md"
  - "research/KNOWN-ISSUES.md"
breaking: false
```

Names the four plans covering 64 of 338 main tests without evidence of a pre-run hash. Records the Round 15 commit and the Round 19 program checks and result hashes, and distinguishes undated seals from logged times. Entry 136 separates the sealed Round 14 collapse shares from their corrected values.

## CHG-20261229-001

```yaml
id: "CHG-20261229-001"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/run.py"
  - "research/provenance.csv"
  - "research/strategy-live"
breaking: false
```

Verifies frozen byte prefixes (`8,305` bytes of `strategy-live/log.jsonl`, `415` bytes of `strategy-live/receipts.jsonl`, and `4,055` / `6,466` bytes of `strategy-live/AMENDMENTS.txt`) together with full hash-chain and receipt continuity across all appended lines in `research/run.py verify`, records Operational Amendment 5 in `strategy-live` (trailing-newline and JSON line checks, companion `y_URTH.json`/`y_BIL.json`/`16:00`-New-York-`btc-1h-tail.json` price freshness, partial-receipt recovery, unplanned NYSE closures, and frozen-prefix test isolation with expanded calendar/cutoff checks), and updates `provenance.csv` while keeping all 32 plan seals and all frozen models and stored lines unchanged.

## CHG-20261228-001

```yaml
id: "CHG-20261228-001"
date: "2026-12-28"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/strategy-live"
  - "research/provenance.csv"
breaking: false
```

Adds the December 28 operational amendment checking the latest completed SPY session against the expected US trading day under NYSE Rule 7.2, documents interrupted-write recovery and the April 19, 2028 halving-table horizon, and updates `provenance.csv` for the amended live runner, amendment ledger, and offline test suite.

## CHG-20261227-005

```yaml
id: "CHG-20261227-005"
date: "2026-12-27"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/checks/share-matched-null.py"
  - "research/round-9-strategy"
  - "research/round-7-strategy"
  - "research/round-15-selfmod"
  - "research/KNOWN-ISSUES.md"
  - "research/STRATEGIES.md"
  - "research/strategies.py"
  - "research/provenance.csv"
  - "research/README.md"
breaking: false
```

Adds `checks/share-matched-null.py` for the Round 9 asset-share-matched vs. uniform random-strategy null audit (`F-13`), records Round 7 post-audit amendment 6 (`run7.py` `need=3` missing-subperiod selection rule, `F-35`) across `round-7-strategy/AMENDMENTS.txt`, `KNOWN-ISSUES.md` entry `167`, `strategies.py`, and `STRATEGIES.md`, clarifies Round 15's `SWING` comparator vs. Round 19 matched static twins (`F-11`), and updates `provenance.csv` (`852` verified files) and `README.md` while keeping all 32 plan seals untouched.

## CHG-20261227-004

```yaml
id: "CHG-20261227-004"
date: "2026-12-27"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/provenance.csv"
  - "research/README.md"
  - "research/round-14-simrepair"
breaking: false
```

Registers `round-14-simrepair/remediated_ablation14.json` in `provenance.csv` and records the dated amendment appended to `round-14-simrepair/AMENDMENTS.txt` with its original SHA-256 preserved, updating the file counts in `README.md`. The amendment and `round-14-simrepair/README.md` report the rerun switched-off (`v(empty)`) collapse rates under the remediated counterfactuals (`95.31%` for Baseline and Miner-only, `25.00%` for ETF-only, `21.88%` for Both) and the exact collapse-date shifts relative to `v2.1.0`; every file sealed in `HASHES.txt` stays unmodified.

## CHG-20261227-003

```yaml
id: "CHG-20261227-003"
date: "2026-12-27"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/provenance.csv"
  - "research/README.md"
  - "research/strategy-live"
breaking: false
```

Records the December 27 live checks, amendment, reproducer and offline regression test in the provenance table. The original hashes remain available alongside the published ones. Both the reproducer and the new test have import paths in the offline layout.

## CHG-20261227-002

```yaml
id: "CHG-20261227-002"
date: "2026-12-27"
author: "Ingo Giebel"
category: "feature"
scope:
  - "research/README.md"
  - "research/strategy-live/reproduce_from_github.py"
  - "research/strategy-live/README.md"
  - "research/strategy-live/CHANGELOG.md"
  - "research/provenance.csv"
breaking: false
```

Adds turnkey independent GitHub reproduction (`strategy-live/reproduce_from_github.py`) for the thirteen frozen live strategies without modifying any file hash in `strategy-live/HASHES.txt`, registers the new script in `provenance.csv` (`848` verified files in `README.md`), and documents clone-to-replay instructions in `strategy-live/README.md`.

## CHG-20261227-001

```yaml
id: "CHG-20261227-001"
date: "2026-12-27"
author: "Ingo Giebel"
category: "content"
scope:
  - "research"
breaking: false
```

Publishes Rounds 18, 19, and 20 (`round-18-horizons`, `round-19-selforg`, `round-20-coupled-rust`: `0/22` primary tests passed across multi-horizon neural allocation, self-organizing networks with post-hoc repairs, and safe-Rust coupled cyclic dual-NN policies) together with independent second-program verifications (`checks/round-18-second-program`, `checks/round-19-second-program`, `checks/round-20-second-program`), expanding `provenance.csv` to `847` files (`337` Python scripts, `324` steps in `run.py`, `32` verified unchanged plan/amendment seals in `PLANS.md`) and `KNOWN-ISSUES.md` through entry `166`.

## CHG-20261226-001

```yaml
id: "CHG-20261226-001"
date: "2026-12-26"
author: "Ingo Giebel"
category: "content"
scope:
  - "research"
breaking: false
```

Publishes Rounds 15, 16, and 17 (`round-15-selfmod`, `round-16-tdnn`, `round-17-policy`: `0/20` primary tests passed across adaptive learners, time-delay window networks, and Buy/Sell/Hold policy representations, retaining Round 16's failed shuffled range control) together with standalone distinct-model second-program verifications (`checks/round-15-second-program`, `checks/round-16-second-program`, `checks/round-17-second-program`), expanding `provenance.csv` to `795` files (`317` executable scripts in `run.py`, `29` verified unchanged plan seals in `PLANS.md`) and `KNOWN-ISSUES.md` through entry `158`.

## CHG-20261225-005

```yaml
id: "CHG-20261225-005"
date: "2026-12-25"
author: "Ingo Giebel"
category: "docs"
scope:
  - "research/README.md"
breaking: false
```

Refers to the `17`-stage, `2,445`-row catalog of all tested and failed models in [supplementary](../supplementary/README.md) from [README](README.md) (`0.13.0`).

## CHG-20261225-004

```yaml
id: "CHG-20261225-004"
date: "2026-12-25"
author: "Ingo Giebel"
category: "content"
scope:
  - "research"
breaking: false
```

Publishes Round 14 (Track `M5.2`): pre-cutoff-calibrated bidirectional proportional Spot ETF flows and exploratory continuous miner tariff-band curtailment across a `2 x 2` + `10,000`-path diagnostic `r2` hindcast (`2026-02-18..2026-12-06`) and an untouched December 7–24, 2026 post-`M3` holdout (`20,000` unconditional paths), together with the independent standalone second program (`recalc14.py`) and nine precision findings (`KNOWN-ISSUES.md` entries 132–140).

## CHG-20261225-003

```yaml
id: "CHG-20261225-003"
date: "2026-12-25"
author: "Ingo Giebel"
category: "content"
scope:
  - "research"
breaking: false
```

Adds the ninth strategy test (Track `M5.1`): 14 causal exogenous interest-rate, yield-curve, corporate credit-spread, real-rate, and equity-valuation inputs across seven Round-12 neural architectures on 12 untouched single-country equity indices, Round-12 series, MSCI World, and 389 coins, together with the independent second program (`recalc13.py`) and six review findings (`KNOWN-ISSUES.md` entries 124–131).

## CHG-20261225-002

```yaml
id: "CHG-20261225-002"
date: "2026-12-25"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/provenance.csv"
  - "research/strategy-live"
breaking: false
```

Records the December 24, 2026 live-record decision line and chained storage receipt for all thirteen frozen trading strategies before the December 28, 2026 start.

## CHG-20261225-001

```yaml
id: "CHG-20261225-001"
date: "2026-12-25"
author: "Ingo Giebel"
category: "content"
scope:
  - "research"
breaking: false
```

Adds the eighth strategy test: ten kinds of neural networks, some of which change their structure while they learn, against collapses of shares since 1926, and a second program.

## CHG-20261224-013

```yaml
id: "CHG-20261224-013"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "research"
breaking: false
```

Adds the seventh strategy test: a network that looks for great falls without a rhythm, tested on 483 coins with the delisted ones, a fair repetition of the earlier strategies with other coins, and a second program.

## CHG-20261224-012

```yaml
id: "CHG-20261224-012"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "research"
breaking: false
```

Adds the sixth strategy test: the joint model of the leading model and market stress, other coins in the decision, Bitcoin from 2016 to 2019, 98 other markets, calculations for the outlook, and a second program. The live record gets two more strategies before its first trade.

## CHG-20261224-011

```yaml
id: "CHG-20261224-011"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "research"
breaking: false
```

Adds two checks of the leading model: market files cut at the end of 2022, and a fairer opponent. Corrects a statement on look-ahead. No conclusion changes.

## CHG-20261224-010

```yaml
id: "CHG-20261224-010"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "research"
breaking: false
```

Adds the fifth strategy test: value of the calls in doublings against random strategies, a network trained on 98 markets, the leading model, and a second program. Corrects the number of inputs of the boosted trees in the texts.

## CHG-20261224-009

```yaml
id: "CHG-20261224-009"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "research"
breaking: false
```

Adds a check of the fourth strategy test: daily calls scored from the close of the trade, one trading day later. No conclusion changes.

## CHG-20261224-008

```yaml
id: "CHG-20261224-008"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "research"
breaking: false
```

Adds the fourth strategy test: every daily call against chance, crude rules, 375 settings, networks joined with statistical models, and a second program. No earlier result changed.

## CHG-20261224-007

```yaml
id: "CHG-20261224-007"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "research"
breaking: false
```

Adds three tests of complete trading strategies, their audit and correction, an overview of all strategies written by `strategies.py`, and the setup of a live record. `run.py` can repeat all steps except the live record. No forecast result changed.

## CHG-20261224-006

```yaml
id: "CHG-20261224-006"
date: "2026-12-24"
author: "Ingo Giebel"
category: "docs"
scope:
  - "research/README.md"
  - "research/round-5-networks"
  - "research/round-5-memory"
breaking: false
```

Reports the finished repeat of round 5: all 558 fits and all result files agree with the published ones. No program or result changed.

## CHG-20261224-005

```yaml
id: "CHG-20261224-005"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "research"
breaking: false
```

Adds round 5: eight kinds of neural network and their mixtures with statistical models, the value of a better forecast, a follow-up on shorter memory, and a second program for all of them. The register lists the 30 tests of the round and the two of the follow-up. Three programs that round 5 shares with round 4 are not copied; `run.py` places them. No earlier result changed.

## CHG-20261224-004

```yaml
id: "CHG-20261224-004"
date: "2026-12-24"
author: "Ingo Giebel"
category: "docs"
scope:
  - "research"
breaking: false
```

Rewrites `SOURCES.md`: it now says where, when and how the data were obtained and where comparable data can be found, with a comparison of the closing prices of Coinbase and Bitstamp. The plans, programs and results are unchanged.

## CHG-20261224-003

```yaml
id: "CHG-20261224-003"
date: "2026-12-24"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research"
breaking: false
```

Corrects `README.md`: three forecasts passed all four further checks on Bitcoin, not every further check. Names the side tests of the networks, shows how to run and compare one step, and explains two columns of `provenance.csv`. No program or result changed.

## CHG-20261224-002

```yaml
id: "CHG-20261224-002"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "research"
breaking: false
```

Adds round 4 with its plans, programs, results and failures, its follow-up on five other coins, its second program and its audit, the later checks of December 23, 2026 and the checks of the simulation. The register now lists the 63 tests of round 4 with both opponents and the two tests of the follow-up. No earlier result changed.

## CHG-20261224-001

```yaml
id: "CHG-20261224-001"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "research"
breaking: false
```

Publishes the plans, programs and results of all forecast tests, a register of every test, the known weaknesses and the origin of each file. No result changed.
