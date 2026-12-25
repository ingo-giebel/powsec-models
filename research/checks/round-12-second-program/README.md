---
title: "PoW Security Models second program for networks that rebuild themselves"
document_type: "readme"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-25"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models second program for networks that rebuild themselves

This directory holds an independent second program for the eighth strategy test. It was written from the plan and task description before opening the first program, and then reviewed the code.

## 1. Result

**All recorded calculations agree, and both main tests fail.** All 1,292 fields of `test12-test.json` and all 106 fields of `later12.json` match to rounding, including all 13 scorecards, resampling, protection, single collapses, Holm corrections and transfers. Cutting raw prices at November 30, 1992 reproduced all 7,485 earlier forecasts per model in the first run of the fixed, reservoir, bred and never-finished networks without deviation.

**Own models confirm the verdict.** Before opening the first program, the second program trained four models of its own on native weekly calendars: a regression on swings (area under the ROC curve 0.67), a regression on all inputs (0.69), a fixed network (0.67) and a recurrent network (0.69). None beat the swing with statistical certainty.

**Small defects and sensitivity checks.** In `test12.py`, the last 131 of 1,830 shifts wrap separately for the shorter regional series; restricting the test to the 1,699 strictly common shifts gives $p = 0.0012$ ($0.0024$ after Holm correction) for the candidate's largest fall, while its lower growth still prevents success. During the warm-up years 1929 to 1943, missing industry sessions left 18 to 20 unfinished negative outcomes per run eligible early, and the candidate's pre-1990 calibration included 650 weeks with missing inputs; neither accessed future test outcomes. On coins (`later12.py`), evaluation begins on March 22, 2021, so only the snapshots of January 2020 and January 2025 were used, and log scaling missed three exact 30% falls through rounding (24,238 instead of 24,235 hits; the corrected AUC remains 0.53 against 0.65 for the swing).

**Scope and baselines.** At five of six highs of the World index, all ten networks stood below the pooled US training rate (about 23%) that governs the trading rule, though not always below the World's own rate (about 14%); from the highs of 2011 and 2021 it took 68 and 77 World sessions to reach −10%. The bred network led the first validation before early stopping was added and led the test afterwards ($p = 0.027$ unadjusted, $0.30$ across 11 comparisons), which remains an exploratory lead.

## 2. Contents

Table 1 maps each entry of this directory to its responsibility. The program reads the downloaded data; we do not publish them.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [recalc12.py](recalc12.py) | The program |
| [recalc12.json](recalc12.json) | Its result |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
