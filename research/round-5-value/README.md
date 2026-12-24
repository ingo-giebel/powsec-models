---
title: "PoW Security Models forecast research round 5, value of a better forecast"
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
# PoW Security Models forecast research round 5, value of a better forecast

This directory holds the test of a statement: a forecast with a 5% lower error decides whether speculation pays. It depends on what is forecast.

## 1. Result

**For swings, the statement did not hold.** A rule holds more bitcoin when the forecast swing is small and less when it is large. At a cost of 0.10% per trade, it earned 22.8% a year from 2020 to 2026 with our one-day forecast. With a 5% lower error, it would have earned 23.4%. A plain 30-day average earned 27.9%, although its error is 42% higher. All four tests failed.

**For the direction of the price, it comes close.** At the same cost, a daily trader needs to be right on 52.4% of days to cover the costs and on 55.3% to beat holding bitcoin.

**For the size of the price change, less would be enough.** A squared error 0.8% lower than that of “no change” would beat holding bitcoin. None of our models reached this reliably.

## 2. Why a better swing forecast did not earn more

Measured: our one-day forecast trades 33 times the capital a year, the 30-day average 4.4 times. Costs explain 2.9 of the 5.1 points between them. The rest can be chance, and it comes from the years since 2023 alone. The largest loss was slightly smaller with our forecast (61% against 64%).

## 3. What to know before you use the files

The forecasts with a 5% lower error are artificial: they use part of the outcome, which nobody can know in advance. The simulation trades at the closing price, without taxes, interest or the difference between buying and selling prices. It is not investment advice.

The plan also has an exploratory part on option prices. Its program is included, its result is not, because we have not yet calculated it a second time. The table of all settings (24 megabytes) and a summary of all results are left out; the programs write them again.

## 4. Run it again

The programs need the stored forecasts of the [risk models](../round-4-risk/README.md), so run the steps `round-4-risk` and `round-4-risk-without-record` first.

We ran all steps again from this published version on December 24, 2026, on one machine and with the stored data. All result files are identical.

## 5. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [PLAN.txt](PLAN.txt) | Plan |
| [AMENDMENTS.txt](AMENDMENTS.txt) | Notes written after the run; no decision changed |
| [HASHES.txt](HASHES.txt) | Log of plan, programs and results; times in UTC |
| [common.py](common.py) | Costs, periods and the artificial forecasts |
| [swings.py](swings.py) | The run that decides: four tests |
| [grid.py](grid.py) | All settings of the rule |
| [thresholds.py](thresholds.py) | Hit rates and errors needed to cover the costs and to beat holding bitcoin |
| [variance.py](variance.py) | Exploratory part on option prices |
| [unit.py](unit.py) | Rehearsal on simulated prices with known answers |
| [assemble.py](assemble.py) | Writes `failures.json` and the summary |
| [inspect_summary.py](inspect_summary.py) | Prints single numbers |
| [order.txt](order.txt) | Script that started the programs |
| [decision.json](decision.json) | Result of the run that decides |
| [run-log.txt](run-log.txt) | Printed output of this run |
| [failures.json](failures.json) | The four tests with reasons |
| [thresholds.json](thresholds.json) | Hit rates and errors needed, by cost, period and horizon |
| [value-curve.json](value-curve.json) | Extra return for errors 1% to 40% lower |
| [scores.json](scores.json) | Errors of the forecasts |
| [attribution.json](attribution.json) | Where the extra return comes from: exposure, timing or costs |
| [simulated.json](simulated.json) | Result of the rehearsal |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
