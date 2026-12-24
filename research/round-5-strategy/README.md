---
title: "PoW Security Models strategy test 1, prices and the halving"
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
# PoW Security Models strategy test 1, prices and the halving

This directory holds our first complete strategy: hold Bitcoin, world shares or US Treasury bills, whichever the forecasts favor.

## 1. Result

**In hindsight, $100,000 of January 2, 2020 became about $1.9 million by December 23, 2026.** Holding Bitcoin gave $679,308. We chose the strategy on 2016 to 2019, out of 231 settings, and then ran it once. The first version ended at $2.28 million, but it used the date of the next halving, which nobody knew at the time. The files here still contain that error; the [correction](../checks/strategy-correction/README.md) explains it.

**This is no proof of skill.** The lead over Bitcoin comes from two exits, in 2022 and since November 2025. We knew both falls when we built the model. The [overview](../STRATEGIES.md) lists every strategy with its result.

## 2. What did not work, and why

Table 1 lists the failures.

**Table 1.** What failed. `Idea` names it, `End value` is what $100,000 became, and `Reason` gives the cause.

| Idea | End value | Reason |
|---|---|---|
| The same strategy without the halving cycle | $531,000 | The lead rests on this one input. |
| Market value against purchase value (MVRV) instead of the cycle | Nine runs, in the middle about as good as holding Bitcoin | One run was 21% ahead. That was luck. |
| Our published forecasts of swings and falls | $300,000 | They say how strongly the price will move, not where to. |
| Small neural network | $679,000 | It never left Bitcoin. |
| Trade only at a lead of 50 percentage points in 30 days | $107,000 to $330,000 | Since 2012, Bitcoin has trailed world shares by that much on one day only. A sale is almost never triggered. |

**How good would a forecast have to be?** We tried artificial forecasts that name the better of the two assets every 21 trading days. If they are right in 65% of cases, they double the gain of holding Bitcoin with a probability of 68%; at 60%, the probability is 41%.

## 3. Run it again

The steps begin with `round-5-strategy`. The setting chosen on 2016 to 2019 is in [selection.json](selection.json).

On December 24, 2026, we ran all steps again from this published version, on one machine and with the stored data. All result files are identical.

## 4. Contents

Table 2 maps each entry of this directory to its responsibility.

**Table 2.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [PLAN.txt](PLAN.txt) | Plan |
| [PLAN-CHECKS.txt](PLAN-CHECKS.txt) | Plan of the checks, written after the first result |
| [AMENDMENTS.txt](AMENDMENTS.txt) | Two technical changes |
| [HASHES.txt](HASHES.txt) | Log of plan, programs and data; times in UTC |
| [config.json](config.json) | All settings of the strategy |
| [fetch.py](fetch.py) | Download of the prices, written for publication |
| [models.py](models.py) | Data, inputs and forecasts |
| [engine.py](engine.py) | Trading rule, costs and money |
| [run.py](run.py) | Choice on 2016 to 2019, then the test |
| [unit.py](unit.py) | Known answers for the trading rule |
| [check.py](check.py) | Second calculation from the raw prices |
| [robust.py](robust.py) | Other seeds and refit days, left-out inputs, shuffled prices |
| [nocycle.py](nocycle.py) | The same without the halving cycle |
| [mvrv.py](mvrv.py) | MVRV instead of the cycle |
| [selection.json](selection.json) | The choice and all 231 results of 2016 to 2019 |
| [results.json](results.json) | Result of the test, with all settings, all monthly starts and the needed skill |
| [robust.json](robust.json) | Result of `robust.py` |
| [nocycle.json](nocycle.json) | Result of `nocycle.py` |
| [mvrv.json](mvrv.json) | Result of `mvrv.py` |
| [choice.txt](choice.txt) | Printed output of the choice |
| [run-log.txt](run-log.txt) | Printed output of the test |
| [check.txt](check.txt) | Printed output of `check.py` |
| [robust.txt](robust.txt) | Printed output of `robust.py` |
| [nocycle.txt](nocycle.txt) | Printed output of `nocycle.py` |
| [mvrv.txt](mvrv.txt) | Printed output of `mvrv.py` |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
