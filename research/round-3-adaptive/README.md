---
title: "PoW Security Models forecast research round 3, adaptive versions"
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
# PoW Security Models forecast research round 3, adaptive versions

This directory holds the test of risk forecasts that adapt to calmer years. It exists because the 4% move forecast has had no advantage over a one-year rule since 2023.

## 1. Result

For three forecasts we compared five versions each, chose one on Bitcoin 2016 to 2022 and tested it on Bitcoin since 2023 and on Ether and Litecoin. All three chosen versions beat the simple rules in the joint test. None is reliably better than the model we already publish. On Bitcoin alone, only the range has a significant gain before correction (p = 0.009). The 10% fall loses significance in several later checks. We kept the published models.

## 2. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [PLAN.txt](PLAN.txt) | Plan, written before the data were loaded |
| [HASHES.txt](HASHES.txt) | Log of plan, programs, data and results |
| [fetch.py](fetch.py) | Download and repair of prices |
| [adaptive.py](adaptive.py) | Simple rules, present models and adaptive versions |
| [run.py](run.py) | The run that decides, and the look-ahead test |
| [posthoc.py](posthoc.py) | Checks after the run |
| [summary.py](summary.py) | Prints the main numbers |
| [results.json](results.json) | Result of the run |
| [posthoc.json](posthoc.json) | Result of the later checks |
| [leak_test.json](leak_test.json) | Result of the look-ahead test |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
