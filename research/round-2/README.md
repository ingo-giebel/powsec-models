---
title: "PoW Security Models forecast research round 2"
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
# PoW Security Models forecast research round 2

This directory holds the search for one small model for each part of the network. Three of the eleven published forecasts come from here.

## 1. Result

We chose one candidate for each of 12 questions on data up to 2018 and tested it on January 2019 to December 22, 2026. A model had to beat every simple rule in both halves, with a corrected p-value below 0.05. Three did: fees for one day, fees for seven days, and the risk of a 10% fall within seven days. The other nine failed: fees, swings, ranges and a 20% fall over 30 days, the range over seven days, mining power over 30 and 90 days, and the price over 30 and 90 days.

## 2. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [PLAN.txt](PLAN.txt) | Plan, written before the data were loaded |
| [run2.py](run2.py) | Download, models and tests |
| [results2.json](results2.json) | Result |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
