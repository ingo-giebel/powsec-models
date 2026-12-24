---
title: "PoW Security Models first comparison of standard models"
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
# PoW Security Models first comparison of standard models

This directory holds the first test: standard models against simple rules on 2025 and 2026. It showed where a search for better models might pay off, and it is the source of the appendix on this comparison in the paper.

## 1. Result

Two of 36 tests passed. Both forecast the next difficulty change once half or three quarters of the blocks are known. No model of the price beat the assumption of no change in both periods. The swing model HAR had lower errors at every horizon, but the gains were not significant after correction.

## 2. Two versions of the result

The first run used a wrong price for November 13, 2026. After the correction we ran the unchanged program again. The paper uses the second version. No verdict differs.

The follow-up program was written after the first run. It tests for look-ahead, pools the periods for the swings, adds the year 2024 and splits the difficulty forecast into its known and its forecast part.

## 3. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [PLAN.txt](PLAN.txt) | Plan, written before the run |
| [study.py](study.py) | The comparison |
| [posthoc.py](posthoc.py) | Follow-up written after the first run |
| [results-first-run.json](results-first-run.json) | Result of the first run |
| [results-corrected-price.json](results-corrected-price.json) | Result with the corrected price |
| [posthoc-first-run.txt](posthoc-first-run.txt) | Output of the follow-up, first run |
| [posthoc-corrected-price.txt](posthoc-corrected-price.txt) | Output of the follow-up with the corrected price |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
