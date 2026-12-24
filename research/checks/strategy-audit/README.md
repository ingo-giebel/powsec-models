---
title: "PoW Security Models audit of the strategy tests"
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
# PoW Security Models audit of the strategy tests

This directory holds an audit of the three strategy tests by a second author of programs. It rebuilt prices, forecasts, trades and money from the raw files before reading the original programs.

## 1. What it found

- **The arithmetic is right.** Prices, dividends, costs, trades and end values agree.
- **The models with the halving knew too much.** They divided the time since the last halving by the distance to the *next* one. That date was unknown. With 1,461 days instead, the baseline ends at $1.90 instead of 2.28 million, the best trees at $3.83 instead of 4.03 million.
- **The tests against chance prove little.** The strategies switch only a few times, and they were built on the same history.
- **Two shared falls made most of the lead** on all six coins.
- **The live record had a gap:** a late decision could still have counted. This was repaired before the first trade.
- **Other readings of our rule** give between $0.23 and 2.36 million for the first strategy, before the correction ([checks.txt](checks.txt)).

We recalculated the first finding ourselves; see the [correction](../strategy-correction/README.md).

## 2. Run it again

The steps begin with `check-strategy-audit`. They need the finished steps of all three strategy tests. The printed outputs were not kept at first; we wrote them again with the published programs.

## 3. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [alignment.py](alignment.py) | Prices, dividends, trades and shifts of the positions |
| [alignment.txt](alignment.txt) | Printed output of `alignment.py` |
| [checks.py](checks.py) | Forecasts of simple models, other readings of the rule, short trading days, shuffled worlds |
| [checks.txt](checks.txt) | Printed output of `checks.py` |
| [clocks.py](clocks.py) | Release delays of the economic data |
| [clocks.txt](clocks.txt) | Printed output of `clocks.py` |
| [coins.py](coins.py) | The rhythm on six coins, with and without the two falls |
| [coins.txt](coins.txt) | Printed output of `coins.py` |
| [counts.py](counts.py) | Networks compared, reliable inputs against chance |
| [counts.txt](counts.txt) | Printed output of `counts.py` |
| [fits.py](fits.py) | Models of the first test, with and without the next halving |
| [fits.txt](fits.txt) | Printed output of `fits.py` |
| [sensitivity.py](sensitivity.py) | Asset remembered during Treasury bills, yearly choice, late decisions |
| [sensitivity.txt](sensitivity.txt) | Printed output of `sensitivity.py` |
| [six.py](six.py) | Rhythm and trees of the second test, with and without the next halving |
| [six.txt](six.txt) | Printed output of `six.py` |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
