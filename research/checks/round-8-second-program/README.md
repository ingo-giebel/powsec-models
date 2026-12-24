---
title: "PoW Security Models second program for the daily calls"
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
# PoW Security Models second program for the daily calls

This directory holds a second program for the fourth strategy test. An AI agent based on another model wrote it from a description of the rule, without seeing the first program.

## 1. Result

**All numbers agree.** The program recalculated the end values, trades, hit rates, advantages and p-values of eight strategies, the share of days on which each asset was the right call, and three crude rules. It starts from the stored forecasts and prices, so it does not check how the forecasts were made.

**One rule can be read in two ways.** "Sell after a fall" ends at $785,432 if the high and the low start again on the day of the signal, as in our program, and at $904,605 if they start again on the day of the trade. Both are far below our leading strategies.

**The random strategies differ slightly,** because the random numbers differ: 2.0% instead of 1.9% reach $1.9 million.

**The day from which a call is scored hardly matters.** The first program scores a call from the close at which it is made, although the trade follows one close later. Our own check (`entry.py`), written after the second program had pointed to this, scores all eleven strategies from the close of the trade. For right calls, the smallest corrected p-value is then 0.67 instead of 0.55, for the advantage in money 0.13 instead of 0.12.

The judgment of the second program: moving the calls in time is useful, but only an approximate test, and the results neither prove nor rule out skill.

## 2. Contents

Table 1 maps each entry of this directory to its responsibility. Both programs also read `prices.csv`, which `export8.py` of the fourth test writes; we do not publish prices.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [recalc.py](recalc.py) | The program |
| [recalc.json](recalc.json) | Its result |
| [entry.py](entry.py) | Our check: calls scored from the close of the trade |
| [entry.txt](entry.txt) | Its printed output |
| [forecasts.csv](forecasts.csv) | Forecasts of the eight strategies for every day since December 31, 2019 |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
