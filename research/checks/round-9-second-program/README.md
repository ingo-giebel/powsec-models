---
title: "PoW Security Models second program for the value of the calls"
document_type: "readme"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-24"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models second program for the value of the calls

This directory holds a second program for the fifth strategy test. An AI agent based on another model wrote it from a description, before it saw the first program, and then reviewed the code.

## 1. Result

**All 20 end values and doublings agree.** The random strategies differ slightly, because the random numbers differ, and so do corrected p-values, because the first program corrects for one model more. In both programs, the same four strategies beat the random ones after correction.

**The review found errors in three measures.** The first version counted a rare fall only if the price was still low at the end of the window; one window of the reference years ended a day too late; and perfect foresight started one day too early. We corrected this before publication ([AMENDMENTS](../../round-9-strategy/AMENDMENTS.txt)).

**One look-ahead was found; it changed no trade.** For forecasts before January 2020, the first version used class values from January 2020. They matter only for the first days of the runs with late trades. We corrected this before publication as well. The review found no other use of later prices, but noted that our test with files that end on December 30, 2022 had not cut the files of the 98 markets. We did that afterward ([cutmarkets.py](cutmarkets.py)): all 1,762 daily forecasts of the first training run are identical.

**A fairer opponent changes nothing.** In the leading model, the rhythm enters as probabilities. Used alone in this form, it ends at $2.81 million, and at $2.80 million on average over trades up to five days late. The leading model is better in all nine runs here too; both differ on 116 days, and chance explains the gain in 39% of cases ([control.py](control.py)).

The review also showed that the leading model and the rhythm differ on only 115 days, and that chance explains the gain in 37% of cases. The paper says so.

## 2. Contents

Table 1 maps each entry of this directory to its responsibility. The program also reads `prices.csv`, which `export9.py` writes; we do not publish prices.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [recalc9.py](recalc9.py) | The program |
| [recalc9.json](recalc9.json) | Its result, with the comparison after the corrections |
| [cutmarkets.py](cutmarkets.py) | Our check: the bubble network with all market files cut on December 30, 2022 |
| [cutmarkets.json](cutmarkets.json) | Its result |
| [control.py](control.py) | Our check: the leading model against the rhythm as probabilities |
| [control.txt](control.txt) | Its printed output |
| [positions.csv](positions.csv) | Asset held on every day by 20 strategies |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
