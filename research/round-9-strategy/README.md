---
title: "PoW Security Models strategy test 5, value of the calls and the leading model"
document_type: "readme"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-30"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models strategy test 5, value of the calls and the leading model

This directory holds the fifth strategy test. It weighs each daily call by its information value and presents the leading model of the [paper](../../paper/README.md): a learned four-year rhythm joined with a network that studied 98 markets, the *bubble network*.

## 1. Result

**The leading model turned $100,000 into $3.25 million** from January 2, 2020 to December 23, 2026; holding Bitcoin gave $679,308. It made four calls: buy, sell, buy, sell. It beat 99.8% of 10,000 random strategies that change their asset equally often on average.

**Weighed by value, four of 17 strategies beat the uniform random ones, and one beats asset-share-matched random ones** after Holm correction over the 17 strategies: under the uniform random-strategy null (`1/3` Bitcoin, `1/3` world shares, `1/3` Treasury bills, matched only on switch frequency), boosted trees (`Holm p = 0.007` in the archived 18-member run, `0.0085` over the 17 published columns), the leading model (`0.032` / `0.0406`), market stress (`0.032` / `0.0360`), and a network trained once (`0.032` / `0.0320`) pass 5%. Because those four hold Bitcoin on `59.6%` to `75.0%` of sessions (`0%` to `7.8%` in bills) during a bull period, matching each strategy's empirical `BTC / MSCI / T-bill` holding shares as well as its switch frequency ([share-matched-null.py](../checks/share-matched-null.py)) leaves only boosted trees below 5% after Holm correction (`Holm p = 0.0306`, beating `99.83%`), while the leading model (`0.0640`, `99.61%`), market stress (`0.0645`, `99.58%`), and the network trained once (`0.0645`, `99.56%`) move above 5% (the Round 10 joint model still passes both at `Holm p = 0.0084` uniform and `0.0189` share-matched over 21 strategies, beating `99.92%`). Against their own calls at other times, only market stress passes after correction (`p = 0.03`).

**The network improved the rhythm in all nine training runs,** but both models differ on only 115 days, and chance explains such a gain in 37% of cases. On five other coins, it helped on four without delay and on two with late trades.

**Two of three main models of the plan failed.** The information pool ended at $1.27 million, the pool with a variable share of Bitcoin at $1.51 million.

**Sudden crashes:** the leading model missed the fall of 30% within a week in March 2020 and was out of Bitcoin before that of June 2022, on one of six days in total. The simple model of market stress was out of Bitcoin on all six days before them. We saw this after the test.

## 2. What to know before you use the files

- **All years were known,** and more than 80 models had been tried before. No p-value corrects for that.
- **The random strategies** in `eval9.py` draw assets uniformly (`1/3, 1/3, 1/3`) and match how often a strategy changes its asset, not how long it holds Bitcoin; [share-matched-null.py](../checks/share-matched-null.py) evaluates both the uniform comparator and an asset-share-matched reversible Markov comparator from [positions.csv](../checks/round-9-second-program/positions.csv).
- **`trade_signal.py`** uses the weights in `bubble-network.json`: the first of nine runs, five networks for each year.
- **In the names of the result files,** "90 markets" means the 98 markets.

The file [calls9.csv](calls9.csv) shows for every day the asset of six strategies and what this day was worth compared with holding Bitcoin, in bits (doublings), and how surprising the following 30 days were.

## 3. Run it again

The steps begin with `round-9-strategy` and need the results of the first four strategy tests and PyTorch. They take about three minutes. On December 24, 2026, we ran them again from these files, on the same machine and with the stored data; all result files agree to the last digit.

## 4. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [PLAN.txt](PLAN.txt) | Plan, with the earlier work on the value of forecasts |
| [AMENDMENTS.txt](AMENDMENTS.txt) | Changes, corrections and additions after the plan |
| [HASHES.txt](HASHES.txt) | Log of the plan |
| [fetch9.py](fetch9.py) | Download of the 98 markets |
| [models9.py](models9.py) | Bubble network, experts and information pool |
| [value9.py](value9.py) | Measures: doublings, random strategies, weighted timing score, rare falls |
| [eval9.py](eval9.py) | Result of all models |
| [coins9.py](coins9.py) | The leading model on five other coins |
| [extra9.py](extra9.py) | Other leads, frequencies, starts, costs and assets |
| [export9.py](export9.py) | Data for the paper, the second program and `trade_signal.py` |
| [eval9.json](eval9.json) | Result of `eval9.py` |
| [coins9.json](coins9.json) | Result of `coins9.py` |
| [extra9.json](extra9.json) | Result of `extra9.py` |
| [chimps9.json](chimps9.json) | Range of the random strategies |
| [curves9.json](curves9.json) | Money over time and the four calls |
| [matrix9.json](matrix9.json) | Forecasts of the leading model for the decision matrix |
| [rhythm9.json](rhythm9.json) | Price and learned wave |
| [bubble-network.json](bubble-network.json) | Trained weights of the bubble network |
| [calls9.csv](calls9.csv) | Every daily call with its value |
| [eval9.txt](eval9.txt) | Printed output of `eval9.py` |
| [coins9.txt](coins9.txt) | Printed output of `coins9.py` |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
