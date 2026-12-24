---
title: "PoW Security Models forecast research round 1"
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
# PoW Security Models forecast research round 1

This directory holds the search for own forecast models and their test on earlier years. Five of the eleven published forecasts come from here.

## 1. Development and first test

We ranked candidates on 2023 and 2024 and tested the choices on two later periods, January 2025 to February 17, 2026 and from there to December 6, 2026. The plan asked for a significant gain in both. None of the 12 choices achieved this. The first five published targets had lower errors in both periods, but not significantly.

## 2. Confirmation

We then wrote a second plan for July 2016 to December 2022, before we loaded those years. We also changed the swing model, knowing its results for 2025 and 2026. One day decided the first run: on April 15, 2017, two tiny trades on Coinbase took place at $0.06. We then replaced this day with the Bitstamp record, and a claim had to pass on the repaired Coinbase data and on Bitstamp data. Six of seven claims did: the five published forecasts and the swing model chosen first. The price trend failed.

## 3. Later periods

The program [extend.py](extend.py) applies the models to the two later periods with all data since 2015. It always loads data up to the day before it runs. Its output is a text file.

## 4. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [PLAN.txt](PLAN.txt) | Plan of development and first test |
| [PLAN-CONFIRMATION.txt](PLAN-CONFIRMATION.txt) | Plan of the confirmation with its amendment |
| [HASHES.txt](HASHES.txt) | Log of the plans of rounds 1 and 2 |
| [models.py](models.py) | Candidates, choice and first test |
| [fm.py](fm.py) | The same models without any data source; round 3 uses it too |
| [confirm.py](confirm.py) | Confirmation on 2016 to 2022 |
| [extend.py](extend.py) | Later periods with the long history |
| [fetch_history.py](fetch_history.py) | Download of Coinbase prices and difficulty adjustments |
| [fetch_bitstamp.py](fetch_bitstamp.py) | Download of Bitstamp prices, written for publication |
| [figure_inputs.py](figure_inputs.py) | Numbers behind three figures of the paper; needs a network connection |
| [results-development.json](results-development.json) | Result of choice and first test |
| [confirmation-first-run.json](confirmation-first-run.json) | First run with the original day of April 15, 2017 |
| [confirmation-coinbase.json](confirmation-coinbase.json) | Coinbase data after the repair |
| [confirmation-bitstamp.json](confirmation-bitstamp.json) | Bitstamp data |
| [later-periods.txt](later-periods.txt) | Output for the later periods |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
