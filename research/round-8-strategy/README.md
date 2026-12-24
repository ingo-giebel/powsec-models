---
title: "PoW Security Models strategy test 4, daily calls, crude rules and combined networks"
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
# PoW Security Models strategy test 4, daily calls, crude rules and combined networks

This directory holds the fourth strategy test. It asks what the end values of the first three leave open: Is a single daily call better than chance? Do crude rules do as well? How much depends on the numbers we chose? And do networks help when they are joined with statistical models?

## 1. Result

**No strategy calls reliably better than chance.** On 1,734 days, the eleven strategies were right in 37% to 45% of cases, the same calls moved in time in 37% to 41%, and always saying "Bitcoin" in 44%. After correction for eleven strategies, the smallest p-value is 0.55 for right calls and 0.12 for the advantage in money.

**One crude rule does as well as most models.** Leaving Bitcoin 18 months after each halving and returning 12 months later turns $100,000 into $3.4 million. Nine other rules with their usual numbers end between $0.4 and 1.3 million.

**The learned rhythm is stable, the other models are not.** Over 75 settings, it ends between $2.2 and 2.9 million, the boosted trees between $0.4 and 4.5 million.

**No network reliably improves the rhythm.** Of eight combinations, seven did worse in all nine training runs. The best, with only 57 weights, was better in four of nine.

## 2. What to know before you use the files

- **All years were known** when the models were built. No p-value corrects for that.
- **Moving calls in time is an approximate picture of chance.** It keeps how often and how long each asset is called, but it joins the end of the period to its beginning.
- **The trees of the settings are not the leading trees.** They use 85 inputs and one training run, the leading ones 42 inputs and nine runs.
- **The second wave of networks** (`nets8b.py`) was planned after the results of the first.
- **The end values of the swing networks** say little: one factor chosen differently changed them by up to $0.6 million.

The file [calls.csv](calls.csv) shows for every day what followed in the next 30 days, which call would have been right, and what each strategy called: `B` for Bitcoin, `M` for world shares (MSCI World), `T` for Treasury bills and `-` for no clear lead.

## 3. Run it again

The steps begin with `round-8-strategy` and need the results of the first three strategy tests, those of the swing networks also the forecasts of the networks of rounds 4 and 5. All steps together take about three minutes. On December 24, 2026, we ran them again from these files, on the same machine and with the stored data; all result files agree to the last digit.

## 4. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [PLAN.txt](PLAN.txt) | Plan |
| [PLAN-B.txt](PLAN-B.txt) | Plan of the second wave of networks, written after the first results |
| [AMENDMENTS.txt](AMENDMENTS.txt) | Changes and additions after the plan |
| [HASHES.txt](HASHES.txt) | Log of the plans |
| [lib8.py](lib8.py) | Shared pieces: positions of all models, right calls, test against chance |
| [daily8.py](daily8.py) | Every daily call against chance |
| [rules8.py](rules8.py) | Crude rules and random strategies |
| [grid8.py](grid8.py) | 375 settings, start dates, costs and other assets |
| [nets8.py](nets8.py) | Networks joined with statistical models |
| [nets8b.py](nets8b.py) | Second wave of these networks |
| [comb8.py](comb8.py) | Result of the combinations, look-ahead test |
| [swing8.py](swing8.py) | Networks for price swings, used in the strategy |
| [export8.py](export8.py) | Data for the figures of the paper and for the second program |
| [calls.csv](calls.csv) | Every daily call since December 31, 2019, with the outcome |
| [daily8.json](daily8.json) | Result of `daily8.py` |
| [rules8.json](rules8.json) | Result of `rules8.py` |
| [grid8.json](grid8.json) | Result of `grid8.py` |
| [comb8.json](comb8.json) | Result of `comb8.py` |
| [comb8b.json](comb8b.json) | Result of `nets8b.py` |
| [swing8.json](swing8.json) | Result of `swing8.py` |
| [chance8.json](chance8.json) | Calls against chance, with ranges, for the paper |
| [curves8.json](curves8.json) | Money over time, for the paper |
| [daily8.txt](daily8.txt) | Printed output of `daily8.py` |
| [rules8.txt](rules8.txt) | Printed output of `rules8.py` |
| [grid8.txt](grid8.txt) | Printed output of `grid8.py` |
| [comb8.txt](comb8.txt) | Printed output of `comb8.py` |
| [nets8b.txt](nets8b.txt) | Printed output of `nets8b.py` |
| [swing8.txt](swing8.txt) | Printed output of `swing8.py` |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
