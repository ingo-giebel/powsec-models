---
title: "PoW Security Models forecast research round 5, follow-up on shorter memory"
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
# PoW Security Models forecast research round 5, follow-up on shorter memory

This directory holds a test that followed round 5: do the published swing models get better if they forget old years? On Bitcoin they seemed to, on other coins they did not.

## 1. Why this test

In round 5, models that learn only from recent years did better on Bitcoin. We saw this after the tests, on years that we knew. So a new plan fitted the published formula to the last one, two and four years only and averaged the three forecasts. To pass, it had to win on Bitcoin and on Ether, Litecoin, XRP, Bitcoin Cash and Stellar together.

## 2. Result

**Both tests failed.** On Bitcoin, the error fell by 4.4% for one day and by 3.3% for seven. On the five coins together, it rose by 1.5% and 1.0%; two of five coins gained. The published models stay as they are.

## 3. Limit

The prices of the other coins start in 2017 or later. The test therefore says that forgetting does not help in general. It cannot say whether Bitcoin's own years before 2016 do harm.

## 4. Run it again

The program builds on the [second program for the networks](../checks/round-5-second-program) and needs the forecasts of the step `round-5-networks`, so it belongs to the group `networks` of `run.py`. We ran it again from this published version on December 24, 2026: the output is identical.

## 5. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [PLAN.txt](PLAN.txt) | Plan, written before the other coins were tried |
| [HASHES.txt](HASHES.txt) | Log of plan, program and result |
| [run.py](run.py) | The run that decides |
| [run-log.txt](run-log.txt) | Printed output of the run; the only result file |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
