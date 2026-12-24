---
title: "PoW Security Models strategy test 2, economic data"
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
# PoW Security Models strategy test 2, economic data

This directory holds the second strategy test: 47 inputs, most of them on the world economy, and the question whether Bitcoin's four-year rhythm can be learned from past prices alone.

## 1. Result

**Both main models of the plan beat holding Bitcoin, but no more than chance could explain.** They turned $100,000 into $1.14 million (without the halving) and $1.11 million (with it); holding Bitcoin gave $679,308. Of all 26 planned models, 24 ended ahead of holding.

**Other models did much better.** We picked them after seeing results, so they prove less. Table 1 shows the three that we examined most closely.

**Table 1.** Three models picked after the results. `End value` is what $100,000 became, `Later trades` gives the lowest and highest value if every trade comes 0 to 5 trading days later, and `Depends on` names the weak point.

| Model | End value | Later trades | Depends on |
|---|---:|---:|---|
| Boosted trees on all data and the halving, corrected | $3.83 million | $3.12 to 4.83 million | The halving dates; with a learned rhythm instead, $1.2 million |
| Rhythm of about four years, learned from past prices | $2.70 million | $2.70 to 2.87 million | Two full cycles before 2020 and two after |
| Market stress and credit, without a calendar | $2.58 million | $1.07 to 2.58 million | The exact day of each trade |

The [overview](../STRATEGIES.md) lists all 42 models of this test. Models with the halving contain the error described in the [correction](../checks/strategy-correction/README.md); the values in Table 1 do not.

## 2. What worked, and why

- **The rhythm was visible before 2020.** With prices up to a given January only, the best period lies between 3.5 and 4.25 years in every year from 2016 to 2026. In January 2020, it was 3.75 years. The idea to look for a rhythm is still ours, from 2026.
- **Economic data gave an alarm in 2022.** Interest rates and market stress rose, and all four groups of economic data did better than Bitcoin that year.
- **Averaging nine training runs** took out much of the luck of a single run. Single runs of the trees ended between $1.9 and 4.4 million before the correction.

## 3. What did not work, and why

- **Economic data gave no alarm in 2025 and 2026.** Bitcoin lost 62% from October 2025 on, while world shares gained 10% and market stress stayed low. The fall came from Bitcoin itself.
- **Averaging all groups** dilutes every alarm. The main models traded seven and nine times in seven years.
- **Trees without the halving** ended at $0.49 million as the mean of nine runs, with economic data alone at $0.35 million.
- **Past money was no guide.** Models that earned most from 2016 to 2019 did rather worse afterward (rank correlation −0.36).
- **Fear and greed, funding rates and stablecoins** have data only since 2017 to 2019, too few to learn from a long fall.

## 4. Run it again

The steps begin with `round-6-strategy` and need those of the first strategy test, because they use its programs and compare with its result.

On December 24, 2026, we ran all steps again from this published version, on one machine and with the stored data. All result files are identical.

## 5. Contents

Table 2 maps each entry of this directory to its responsibility.

**Table 2.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [PLAN.txt](PLAN.txt) | Plan |
| [PLAN-B.txt](PLAN-B.txt) | Plan of the second wave, written after the first results |
| [AMENDMENTS.txt](AMENDMENTS.txt) | Changes before the run and checks added afterward |
| [HASHES.txt](HASHES.txt) | Log of plans and programs |
| [fetch.py](fetch.py) | Download of the data |
| [look.py](look.py) | Coverage and gaps of the files |
| [m6.py](m6.py) | Inputs with their release delays, forecasts and the rule trained on money |
| [unit6.py](unit6.py) | Units, delays and look-ahead of the inputs |
| [run6.py](run6.py) | The planned run |
| [robust6.py](robust6.py) | Nine training runs, left-out inputs, 200 worlds with shuffled prices |
| [dates6.py](dates6.py) | Result by year, exits, later trades |
| [wave2.py](wave2.py) | The second wave |
| [lead6.py](lead6.py) | Checks of the leading model |
| [period6.py](period6.py) | Which period do past prices show? |
| [learned6.py](learned6.py) | Leading model with the learned rhythm |
| [rhythm6.py](rhythm6.py) | The learned rhythm alone, with tests against chance |
| [results6.json](results6.json) | Result of the planned run |
| [wave2.json](wave2.json) | Result of all 42 models, also on other coins and with later trades |
| [robust6.json](robust6.json) | Result of `robust6.py` |
| [run6.txt](run6.txt) | Printed output of `run6.py` |
| [robust6.txt](robust6.txt) | Printed output of `robust6.py` |
| [dates6.txt](dates6.txt) | Printed output of `dates6.py` |
| [wave2.txt](wave2.txt) | Printed output of `wave2.py` |
| [lead6.txt](lead6.txt) | Printed output of `lead6.py` |
| [period6.txt](period6.txt) | Printed output of `period6.py` |
| [learned6.txt](learned6.txt) | Printed output of `learned6.py` |
| [rhythm6.txt](rhythm6.txt) | Printed output of `rhythm6.py` |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
