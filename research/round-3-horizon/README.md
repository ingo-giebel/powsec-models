---
title: "PoW Security Models forecast research round 3, horizon and other networks"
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
# PoW Security Models forecast research round 3, horizon and other networks

This directory answers two questions: how far ahead do the forecasts reach, and do the unchanged models work on other cryptocurrencies?

## 1. Horizon

Only the horizon changes, from one to 60 days. From 2016 to 2022, a gain is visible up to seven days for swings and up to five for a 10% fall; since 2023 only for swings of one day. The data do not show where the gain ends. This part describes and does not test, because these years had been used before.

## 2. Other networks

The Bitcoin models were applied unchanged to six coins. In the first run, which decides, four of eight claims passed: both fee forecasts, the range and the 4% move. Both swing forecasts failed because our repair rule had inserted one bad record. They pass in the amended run, but we made that correction after seeing the result. The 10% fall and the difficulty of Litecoin failed in both.

## 3. First and amended run

The program [part2.py](part2.py) is the amended version. With the environment variable `SKIP_FLAT=0` it repeats the first run exactly.

## 4. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [PLAN.txt](PLAN.txt) | Plan with corrections and two amendments |
| [HASHES.txt](HASHES.txt) | Log of plan, programs, data and results |
| [fetch.py](fetch.py) | Downloads |
| [common.py](common.py) | Data access and statistics |
| [forecast.py](forecast.py) | Forecast program 1.1.1, the version under test |
| [forecast_112.py](forecast_112.py) | Forecast program 1.1.2 with one-year rules |
| [replicate.py](replicate.py) | Repeats the published Bitcoin numbers |
| [part1.py](part1.py) | Horizon |
| [part2.py](part2.py) | Other networks |
| [strict.py](strict.py) | Added one-year rules |
| [lookahead.py](lookahead.py) | Look-ahead test |
| [dryrun.py](dryrun.py) | Trial on Bitcoin data |
| [diagnose.py](diagnose.py) | Search for the cause of the failures |
| [extras.py](extras.py) | Further descriptions |
| [switch.py](switch.py) | Difficulty model against a two-step rule |
| [figure.py](figure.py) | Drawing of the horizon curves |
| [part1-first-run.json](part1-first-run.json) | Horizon, first run with a wrong copy of the program |
| [part1.json](part1.json) | Horizon |
| [first-run.json](first-run.json) | Other networks, first run |
| [amended-run.json](amended-run.json) | Other networks, amended run |
| [strict-first.json](strict-first.json) | One-year rules, first run |
| [strict-amended.json](strict-amended.json) | One-year rules, amended run |
| [lookahead.json](lookahead.json) | Result of the look-ahead test |
| [diagnosis.json](diagnosis.json) | Repaired records and their weight |
| [extras.json](extras.json) | Result of the further descriptions |
| [switch.json](switch.json) | Result against the two-step rule |
| [replication.txt](replication.txt) | Repeated Bitcoin numbers |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
