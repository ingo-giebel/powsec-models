---
title: "PoW Security Models strategy test 3, indicators, networks and other coins"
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
# PoW Security Models strategy test 3, indicators, networks and other coins

This directory holds the third strategy test. It asks three questions: Which inputs are reliable? Does a neural network get better if it is trained further every month? And do the same rules work on other coins?

## 1. Result

**No new model did better on Bitcoin than the best one before.** The two main models of the plan turned $100,000 into $1.87 million (inputs that kept their sign across available parts of the past) and $1.31 million (network, trained further). Holding Bitcoin gave $679,308. Both narrowly missed the 5% line of the plan (p = 0.051 and 0.057 after correction). Note that while [PLAN.txt](PLAN.txt) line 26 wrote "with the same sign of relation in all four" equal past subperiods for `RELIABLE`, [run7.py](run7.py) lines 19–27 sets `need=3` (requiring at least 60 finite observations per subperiod estimate and accepting an input that lacks an estimate in one of the four parts if the other three share the same sign; see [AMENDMENTS.txt](AMENDMENTS.txt) item 6). The strict 4-of-4 (`need=4`) variant was not run.

**One simple rule beat holding on six coins.** It follows the rhythm learned from Bitcoin's past prices, with or without the dollar. But all six coins fell together in 2022 and since autumn 2025. These are two events, not six proofs. Without them, the plain rhythm trails holding on five of the six coins.

The models of this test do not use the halving dates, so the error of the first two tests does not affect them. The [overview](../STRATEGIES.md) lists every model.

## 2. Reliable indicators

**We found no more than chance would give.** An input counts as reliable if its relation to the next 30 days has the same sign in every period from 2012 to 2026 and a minimum size. For Bitcoin, 10 of 84 inputs meet this; with shifted outcomes, where no relation is left, 10.3 do on average. For ether it is 10 of 83 (chance 10.3), for litecoin 8 of 83 (chance 5.1). On all three coins, only the dollar (a rising dollar is bad) and the halving cycle keep their sign.

## 3. What did not work, and why

- **Training the network further every month** made it worse than the same network left alone, in nine of nine runs on Bitcoin and on litecoin. On ether it was better in nine of nine, but there both lost against holding. The nine runs share the same history, so they are not nine independent tests. A likely reason: each month adds only one new, independent 30-day outcome, and the network learns noise. It traded twice as often on Bitcoin (99 trades against 49), more often on ether (134 against 106), and less often on litecoin (109 against 118).
- **Networks depended on the exact day.** With trades five days later, the untouched network keeps $0.8 of 2.5 million.
- **Single topics:** labor market ($0.55 million), political uncertainty ($0.54 million), share prices against interest rates ($0.49 million), security worries ($0.28 million) and the distribution of wealth ($0.21 million) ended below holding Bitcoin. The carry trade ($1.72 million) and artificial intelligence ($1.38 million) were the best new topics, but not better than chance.
- **No economic topic announced the fall** that began in October 2025.
- **Not tested:** the volume of news, weekly claims for unemployment benefits and the balance sheet of the Bank of Japan, because their servers refused the download.

## 4. Run it again

The steps begin with `round-7-strategy` and belong to the group `networks` of `run.py`. They need PyTorch, the package `openpyxl` and the results of the first two strategy tests. Two tables come as old Excel files; we converted them with LibreOffice.

On December 24, 2026, we ran all steps again from this published version, on one machine and with the stored data. All result files are identical.

## 5. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [PLAN.txt](PLAN.txt) | Plan |
| [PLAN-B.txt](PLAN-B.txt) | Plan of the second wave, written after the first results |
| [AMENDMENTS.txt](AMENDMENTS.txt) | Missing data and further checks |
| [HASHES.txt](HASHES.txt) | Log of plan and programs |
| [fetch7.py](fetch7.py) | Download of most data |
| [fetch7b.py](fetch7b.py) | Download of the data on wealth, uncertainty and share valuation |
| [fetch7c.py](fetch7c.py) | Download of the labor market data |
| [m7.py](m7.py) | Inputs for three coins with their release delays |
| [ind7.py](ind7.py) | Which inputs are reliable? |
| [run7.py](run7.py) | Models without networks |
| [net7.py](net7.py) | Networks, trained once and then further by fixed rules |
| [eval7.py](eval7.py) | Result of the planned models |
| [waveb.py](waveb.py) | Models of the second wave and repeats of the networks |
| [evalb.py](evalb.py) | Result of the second wave, look-ahead test |
| [newcoins.py](newcoins.py) | XRP, Bitcoin Cash and Stellar, other seeds |
| [years.py](years.py) | Result by year |
| [results7.json](results7.json) | Result of the planned models |
| [resultsb.json](resultsb.json) | Result of the second wave |
| [ind7.json](ind7.json) | Count of reliable inputs against chance |
| [ind7.txt](ind7.txt) | Printed output of `ind7.py` |
| [run7.txt](run7.txt) | Printed output of `run7.py` |
| [net7.txt](net7.txt) | Printed output of `net7.py` |
| [eval7.txt](eval7.txt) | Printed output of `eval7.py` |
| [waveb.txt](waveb.txt) | Printed output of `waveb.py` |
| [evalb.txt](evalb.txt) | Printed output of `evalb.py` |
| [newcoins.txt](newcoins.txt) | Printed output of `newcoins.py` |
| [years.txt](years.txt) | Printed output of `years.py` |
| [cut7.txt](cut7.txt) | Printed output of `m7.py` and `run7.py` for the look-ahead test |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
