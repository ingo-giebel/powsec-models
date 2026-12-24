---
title: "PoW Security Models checks of the forecast research"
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
# PoW Security Models checks of the forecast research

This directory holds programs that try to refute the results: second implementations, stress tests and an audit. All were written after the results they check.

## 1. What they found

**First comparison.** A second program, written from the plan alone, reached the same verdicts. The comparison program then traced every difference to a choice that the plan had left open.

**Rounds 1 and 2.** A second program was first written from the description alone (`rebuild.py`) and found gains of similar size. With the exact formulas (`reconciled.py`) it reproduced all eight results. It then left out single years, limited the training to four years, used a block bootstrap and replaced later data by nonsense. The swings for one day, the 4% move and both fee forecasts passed all of these checks; the other four did not.

**One-year rules.** Against rules that look back only one year, the 4% move has had no gain since 2023.

**Price record of 2011.** Round 2 was repeated with a suspicious record of November 25, 2011 corrected. No verdict changed. The program is that of round 2; `run.py` changes the one record.

**Round 3, second program.** It was written from the plans and confirmed the results on volume, span, range, 4% move, fees and the closest miss of the direction tests. It also compared the adaptive range with the present one on four further coins.

**Round 3, audit.** The audit reproduced all 75 corrected p-values, the bands over the horizons and the calibration, and put volume and span through stress tests. It changed no verdict.

## 2. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [first-comparison](first-comparison) | Second program (`rebuild.py`), its result and the comparison with the first (`compare.py`) |
| [rounds-1-and-2](rounds-1-and-2) | Second program in two versions, stress tests (`family.py`, `refine.py`), look-ahead test of the public program (`public_check.py`) and their output |
| [one-year-rules](one-year-rules) | Published models against rules that look back 90 days or one year |
| [price-record-2011](price-record-2011) | Result of round 2 with one price record corrected |
| [round-3-second-program](round-3-second-program) | Second program for round 3 (`rebuild.py`), for the price trend (`direction.py`) and for the difficulty gain in hindsight (`difficulty.py`) |
| [round-3-audit](round-3-audit) | Audit programs for corrections, direction, risk levels, bands, repaired records and stress tests, with their output |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
