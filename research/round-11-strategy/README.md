---
title: "PoW Security Models strategy test 7, alarms without a rhythm and failed coins"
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
# PoW Security Models strategy test 7, alarms without a rhythm and failed coins

This directory holds the seventh strategy test. It asks whether great falls can be seen coming without assuming a four-year rhythm, and repeats an earlier lead with all coins, also those that failed.

## 1. Result

**Both main tests failed.** The *storm network* states the chance of a great fall from the shape of the price alone. On 483 scored coin histories (171 of which ended before the end of 2026) with 391,615 overlapping 30-day windows, it did no better than chance (area under the ROC curve 0.48 against 0.52 for the three-swing regression; raw current swing 0.40), and it limited mean log drawdown no more than holding a constant smaller share ($p = 0.12$ against shifted positions). On the 98 other markets it reached 0.58, still not above the three-swing regression (0.59).

**Secondary check on classical rules:** holding less when a market swings more slightly reduced mean log drawdown relative to constant exposure on the coins ($p = 0.004$) and on the 98 markets (39.5% against 42.1%, $p = 0.057$), though on the 98 markets it cost cumulative growth and slightly deepened mean drawdown.

**A check of our own claim:** on Bitcoin (2020 to 2026, in-sample), the largest fall of the joint model (36%) is smaller than almost all circular shifts of the same calls: only 5 of 1,712 shifts are as small ($p = 0.004$ including the unshifted path; shifted median 65%). Market stress alone, without any rhythm, passes the same timing check ($p = 0.005$).

**An earlier lead is gone.** With five surviving coins, *best coin* had made $18 million. Across all 551 eligible Binance Tether histories (at least one year of prior prices), it turns $100,000 into $49, and across those still traded at the end of 2026 into $1,800. The basket ends at $4.55 million, virtually the same as the joint model on Bitcoin alone ($4.54 million, versus $0.68 million for holding Bitcoin), with a 51% fall instead of 36%.

**On Bitcoin itself (2020 to 2026, not blind), neither gradual alarms nor binary trend and stop-loss rules prevented deep falls.** Adding the *leverage alarm* (borrowed positions at Bitfinex, futures open interest, funding and option volatility) did not beat shifted calls significantly on its own (AUC 0.51 to 0.62 across four targets, $p \ge 0.17$) and ended below its constant share ($0.43 million against $0.59 million with Treasury bills, $0.51 million against $0.64 million with world shares). Across 2020 to 2026 it exceeded six times its usual rate on 71 days in 2021 (peaking at 11.41 on March 11, 2021); on our selected dates it stood at 6.20 times usual on May 11, 2021, 1.40 on March 11, 2020, 1.13 on June 9, 2022, and below usual at 0.65 on the October 6, 2025 high (market alarm 0.48, storm index 0.77). While the storm network, the market alarm and the combined *storm index* ranked dangerous days above shifted calls on the first three targets (AUC 0.64 to 0.78 for falls of 1.5 swings or 20%, $p = 0.009$ to $0.039$; for 30% in 30 days, market alarm 0.80, $p = 0.004$, storm index 0.73, $p = 0.051$ or $0.048$ across all shifts, storm network 0.63, $p = 0.15$), scaling exposure inversely with the alarm (in 0.20 steps) left 82% to 86% invested on average: the storm index ended at $0.76 million with bills ($0.85 million with world shares) with a largest fall of −73% ($p = 0.87$ with bills; −72%, $p = 0.52$ with shares), far deeper than the joint model's −36% ($4.54 million). The tested volatility rule never moved from its 80% share after 2020 because its expanding median swing still includes Bitcoin's wilder early years.

## 2. What to know before you use the files

- **The coins were new to us, Bitcoin was not.** Results on Bitcoin since 2020 are never blind, and requiring one year of training prices plus 126 test days still leaves out coins that failed faster.
- **Coins often fall together.** After their first year, their 21-day returns have an average pairwise correlation of 0.63.
- **A failed test is specific to the tested model.** Finer data or other inputs could perform differently; this network did not beat the coin benchmark.
- **A great fall** means a close at least 1.5 usual swings below today's within 30 days.
- **The five coins** of the earlier test and Bitcoin itself are not among the 483.

## 3. Run it again

The steps begin with `round-11-strategy` and need the results of the first six strategy tests and PyTorch. The downloads take about an hour, because one exchange answers slowly; the calculations take about five minutes.

## 4. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [PLAN.txt](PLAN.txt) | Plan, written before the results |
| [AMENDMENTS.txt](AMENDMENTS.txt) | Details, additions and corrections after the plan |
| [HASHES.txt](HASHES.txt) | Log of the plan |
| [fetch11.py](fetch11.py) | Download of the coins, futures, borrowed positions and expected volatility |
| [claim11.py](claim11.py) | Check of the claim on the smaller largest fall |
| [storm11.py](storm11.py) | Cleaning of the coins, storm network, other alarms, classical rules |
| [eval11.py](eval11.py) | The two main tests on 483 coins and 98 markets |
| [fair11.py](fair11.py) | Basket and best coin with all coins; what became of the coins |
| [bestcoins11.py](bestcoins11.py) | Where the money of the best coin was lost |
| [bitcoin11.py](bitcoin11.py) | All alarms on Bitcoin, with the leverage alarm |
| [textbook11.py](textbook11.py) | Data for the figures of the textbook appendix |
| [export11.py](export11.py) | Inputs for the second program |
| [claim11.json](claim11.json) | Result of `claim11.py` |
| [eval11.json](eval11.json) | Result of `eval11.py` |
| [fair11.json](fair11.json) | Result of `fair11.py` |
| [bestcoins11.json](bestcoins11.json) | Result of `bestcoins11.py` |
| [bitcoin11.json](bitcoin11.json) | Result of `bitcoin11.py` |
| [textbook11.json](textbook11.json) | Result of `textbook11.py` |
| [coins11.csv](coins11.csv) | What became of one dollar in each coin |
| [claim11.txt](claim11.txt) | Printed output of `claim11.py` |
| [eval11.txt](eval11.txt) | Printed output of `eval11.py` |
| [fair11.txt](fair11.txt) | Printed output of `fair11.py` |
| [bitcoin11.txt](bitcoin11.txt) | Printed output of `bitcoin11.py` |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
