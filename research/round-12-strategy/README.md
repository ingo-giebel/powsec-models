---
title: "PoW Security Models strategy test 8, networks that rebuild themselves and a century of shares"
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
# PoW Security Models strategy test 8, networks that rebuild themselves and a century of shares

This directory holds the eighth strategy test. It asks whether collapses of shares can be recognized, with ten kinds of neural networks, some of which change their own structure while they learn.

## 1. Result

**Both main tests failed.** A collapse is a close at least 10% lower within three months. The network chosen on the years 1960 to 1989 recognized collapses of 1990 to 2026 no better than the size of the latest swings (area under the ROC curve 0.65 against 0.67), and its alarms reduced the mean largest fall only at a cost in growth ($p = 0.054$ after correction; $0.0024$ across the 1,699 shifts strictly common to all series).

**All models are clearly better than chance** (0.65 to 0.69). On average across the 54 markets, positions that follow the alarms fall less deeply than a constant share of the same size, but grow 0.2 to 0.6 percentage points a year more slowly.

**At the top, the alarms were silent.** On the day of the high, all ten networks estimated less danger than the pooled US training rate (about 23%, the baseline of the trading rule; the World's own rate was 14%) before five of six falls of the World index since 1998, and from two of those highs it took 68 and 77 sessions to reach −10%.

**A lead for the future:** networks with a free building plan, bred over 60 generations, were the best ones afterwards. They kept only 6 to 12 connections. Their gain over the swing ($p = 0.027$ unadjusted, $0.30$ across 11 comparisons) is exploratory.

## 2. What to know before you use the files

- **The test years are used up.** `build12.py` built the input array for all years up front, while training and selection excluded all rows from 1990 on until the single test run. Whoever tries further models on 1990 to 2026 will find something by chance.
- **The candidate changed during validation.** In the first comparison on 1960 to 1989, the bred network was in front. After all other networks had learned to stop in time, it was the never-finished one. [val12-first.json](val12-first.json) keeps the first table.
- **The coin transfer starts in March 2021.** Once 20 coins have a year of prices, only the snapshots of January 2020 and January 2025 are used.
- **Industries and regions fall together.** 98,867 weekly cases are far fewer independent ones. We therefore resample whole years.
- **Taxes are missing,** and shares held are restored every day without costs.

## 3. Run it again

The steps begin with `round-12-strategy` and need PyTorch. The download takes a minute, the calculations about 15 minutes with 12 processes. The step for coins needs the data of the seventh test.

## 4. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [PLAN.txt](PLAN.txt) | Plan, written before the results |
| [AMENDMENTS.txt](AMENDMENTS.txt) | Corrections and details after the plan |
| [HASHES.txt](HASHES.txt) | Log of the plan, of the programs before the test, and of the results |
| [fetch12.py](fetch12.py) | Download of the daily returns |
| [data12.py](data12.py) | Returns, 27 inputs, definition of a collapse |
| [build12.py](build12.py) | Inputs of all markets; 40 artificial markets |
| [calib.py](calib.py) | Check of the artificial markets |
| [nets12.py](nets12.py) | The ten kinds of networks |
| [run12.py](run12.py) | Training every five years, forecasts |
| [val12.py](val12.py) | Comparison on 1960 to 1989 |
| [test12.py](test12.py) | The two main tests on 1990 to 2026, single collapses |
| [later12.py](later12.py) | MSCI World since 1972; coins without new training |
| [table12.py](table12.py) | What the bred networks kept |
| [history12.py](history12.py) | One hundred years of falls |
| [textbook12.py](textbook12.py) | Data for the figures |
| [val12-first.json](val12-first.json) | First comparison, before the correction |
| [val12.json](val12.json) | Second and last comparison |
| [test12-test.json](test12-test.json) | Result of `test12.py` |
| [info12-test.json](info12-test.json) | Size and structure of the trained networks |
| [later12.json](later12.json) | Result of `later12.py` |
| [table12.json](table12.json) | Result of `table12.py` |
| [history12.json](history12.json) | Result of `history12.py` |
| [textbook12.json](textbook12.json) | Result of `textbook12.py` |
| [val12-first.txt](val12-first.txt) | Printed output of the first comparison |
| [val12.txt](val12.txt) | Printed output of `val12.py` |
| [test12.txt](test12.txt) | Printed output of `test12.py` |
| [later12.txt](later12.txt) | Printed output of `later12.py` |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
