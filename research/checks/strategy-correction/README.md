---
title: "PoW Security Models correction of the strategy tests"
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
# PoW Security Models correction of the strategy tests

This directory corrects an error in the first two strategy tests and shows how much it matters.

## 1. The error

One input is the position in the halving cycle: the days since the last halving, divided by the length of the cycle. The program [models.py](../../round-5-strategy/models.py) took the true length. In 2020, it thus knew that the next halving would come on April 20, 2024. Our own look-ahead test cut off later prices, but not this date, and missed the error. The [audit](../strategy-audit/README.md) found it.

## 2. The effect

**The lead over holding Bitcoin remains, but it is smaller.** The baseline ends at $1.90 instead of 2.28 million. We tried three ways to do without the unknown date; the [overview](../../STRATEGIES.md) shows them side by side. We count the simplest one: every cycle lasts 1,461 days.

**The choice of the setting was partly luck.** With each of the three corrected inputs, another setting would have won on 2016 to 2019. Choosing again gives between $1.56 and 3.24 million.

**All end values are rough.** If the same input is only rounded differently, with changes below 0.00000000000001, the baseline moves from $2.28 to 2.75 million, because seven days of trading change.

**Most of the lead comes from two falls.** Table 1 separates 2022 and the time since October 2025 from all other days.

**Table 1.** Where the lead comes from. Each number divides the growth of the strategy by that of Bitcoin; above 1 means ahead. `Two falls` covers 2022 and October 2025 onward.

| Strategy | All days | Two falls | Other days |
|---|---:|---:|---:|
| Boosted trees on all data and the halving | 5.6 | 4.5 | 1.2 |
| Learned four-year rhythm | 4.0 | 6.1 | 0.6 |
| Market stress and credit | 3.8 | 2.7 | 1.4 |
| Baseline, chosen on 2016 to 2019 | 2.8 | 3.5 | 0.8 |

## 3. Run it again

The steps begin with `check-strategy-correction`. The mode `old` of [causal.py](causal.py) repeats the original numbers exactly.

On December 24, 2026, we ran all steps again from this published version, on one machine and with the stored data. All result files are identical.

## 4. Contents

Table 2 maps each entry of this directory to its responsibility.

**Table 2.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [causal.py](causal.py) | Trains the halving models again, with four versions of the input |
| [evaluate.py](evaluate.py) | Money of these models, choice made again |
| [evaluate.txt](evaluate.txt) | Printed output of `evaluate.py` |
| [causal.json](causal.json) | End values, trades, falls and later trades of all versions |
| [extra.py](extra.py) | Rounding, choice of the rhythm in January, lead by year |
| [extra.txt](extra.txt) | Printed output of `extra.py` |
| [coins_outside.py](coins_outside.py) | Lead on six coins with and without the two falls |
| [coins_outside.txt](coins_outside.txt) | Printed output of `coins_outside.py` |
| [curves.py](curves.py) | Curves for the figure in the paper |
| [curves.json](curves.json) | These curves, every fifth trading day, and where the lead comes from |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
