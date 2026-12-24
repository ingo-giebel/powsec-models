---
title: "PoW Security Models forecast research round 3, direction and new targets"
document_type: "readme"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-24"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models forecast research round 3, direction and new targets

This directory holds the test of whether the price will rise or fall, and the test of five new targets.

## 1. Direction

Eight signals were tested for 1, 7 and 30 days, each on all days and on the days on which the signal was strongest. None of the 48 tests passed. The smallest corrected p-value is 0.25.

## 2. New targets

Of 16 tests, four passed: the trading volume on Coinbase for the next day, two models for the volume of the next seven days, and one of two models for the span between tomorrow's highest and lowest price. The largest fall within 30 days, miners' revenue and the difficulty change after the next one failed.

## 3. Amendments

BitMEX refused the download of funding rates, so we changed the source before the run. After the run we added rules that look back one year. No verdict changed.

## 4. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [PLAN-FIRST-SEALED.txt](PLAN-FIRST-SEALED.txt) | First version of the plan |
| [PLAN.txt](PLAN.txt) | Final plan with both amendments |
| [HASHES.txt](HASHES.txt) | Log of plans, programs, data and results |
| [catalog_check.py](catalog_check.py) | Lists the available series without reading values |
| [fetch.py](fetch.py) | Downloads |
| [check_data.py](check_data.py) | Counts, gaps and units of the data |
| [panel.py](panel.py) | Daily table of all inputs, and noise for the look-ahead test |
| [lib.py](lib.py) | Signals, models and statistics |
| [run.py](run.py) | The run that decides |
| [posthoc.py](posthoc.py) | Descriptions after the run |
| [amend2.py](amend2.py) | Added one-year rules |
| [tables.py](tables.py) | Tables from the results |
| [results.json](results.json) | Result of the run |
| [posthoc.json](posthoc.json) | Result of the descriptions |
| [amend2.json](amend2.json) | Result with the added rules |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
