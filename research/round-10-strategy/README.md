---
title: "PoW Security Models strategy test 6, joint model, other coins and other markets"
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
# PoW Security Models strategy test 6, joint model, other coins and other markets

This directory holds the sixth strategy test. It joins the leading model of the [fifth test](../round-9-strategy/README.md) with the alarm for market stress, asks whether other coins help, and tests the warnings on other years and markets.

## 1. Result

**Joint model:** hold Bitcoin only if neither the leading model nor market stress warns. $100,000 of January 2, 2020 became $4.54 million by December 23, 2026, against $3.25 million with the leading model and $0.68 million for holding Bitcoin. It met the criterion of the plan: better in all nine training runs, on average over trades up to five days late.

**What is solid, and what is not.** The largest fall was smaller in every variant (36% instead of 53% in the main one). The larger gain comes almost entirely from 2021; the joint model won for only 19 of 60 monthly starts. Shifting both series together gave at least as much extra growth in 12.5% of shifts.

**Other coins:** as voters, they did not improve the call for Bitcoin. As investments, a basket ended at $6.2 million and the coin with the best forecast at $18 million. Almost all of the latter lead comes from Stellar in November 2024, and the five coins are survivors.

**Not general:** on 98 other markets from 2014 to 2026, the joint rule beat holding on 26 of 98 markets. Its timing did not reliably beat the same calls shifted together (p = 0.32). On Bitcoin from 2016 to 2019, the joint model ended slightly below holding.

**For the outlook:** `skill10.py` shows with made-up forecasters how good a forecast must be. It changes no model.

## 2. What to know before you use the files

- **All years were known.** The idea of the joint model comes from the same years on which it was tested.
- **Corrections.** The [second program](../checks/round-10-second-program/README.md) agreed with all values of the joint model and found errors in the tests on other markets and coins. We corrected them before publication; [AMENDMENTS.txt](AMENDMENTS.txt) lists them.
- **Names in the files:** `Either alarm` is the joint model, `Rhythm + bubble network` the leading model.

The file [calls10.csv](calls10.csv) shows for every day what the joint model and its two parts held and what the day was worth compared with holding Bitcoin, in bits (doublings).

## 3. Run it again

The steps begin with `round-10-strategy` and need the results of the first five strategy tests and PyTorch. They take about four minutes.

## 4. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [PLAN.txt](PLAN.txt) | Plan, written before the results |
| [AMENDMENTS.txt](AMENDMENTS.txt) | Additions and corrections after the plan |
| [HASHES.txt](HASHES.txt) | Log of the plan |
| [joint10.py](joint10.py) | Joint model, other coins, Bitcoin from 2016 to 2019 |
| [general10.py](general10.py) | The warnings on 98 markets |
| [falls10.py](falls10.py) | Largest fall in every variant |
| [bestcoin10.py](bestcoin10.py) | Where the lead of the best coin comes from |
| [skill10.py](skill10.py) | Made-up forecasters and perfect alarms, for the outlook |
| [figdata10.py](figdata10.py) | Data for the figures, table of the daily calls |
| [export10.py](export10.py) | Inputs for the second program |
| [weights10.py](weights10.py) | Weights of the 45 networks for the live record |
| [joint10.json](joint10.json) | Result of `joint10.py` |
| [general10.json](general10.json) | Result of `general10.py` |
| [falls10.json](falls10.json) | Result of `falls10.py` |
| [bestcoin10.json](bestcoin10.json) | Result of `bestcoin10.py` |
| [skill10.json](skill10.json) | Result of `skill10.py` |
| [curves10.json](curves10.json) | Money over time |
| [timeline10.json](timeline10.json) | What the joint model and its parts held |
| [calls10.csv](calls10.csv) | Every daily call with its value |
| [joint10.txt](joint10.txt) | Printed output of `joint10.py` |
| [general10.txt](general10.txt) | Printed output of `general10.py` |
| [falls10.txt](falls10.txt) | Printed output of `falls10.py` |
| [skill10.txt](skill10.txt) | Printed output of `skill10.py` |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
