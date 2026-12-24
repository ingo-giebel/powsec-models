---
title: "PoW Security Models forecast research round 4, follow-up on other coins"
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
# PoW Security Models forecast research round 4, follow-up on other coins

This directory holds a test that followed round 4: does the linear correction, which had helped on Bitcoin, also help on five other coins? It does not.

## 1. Why this test

After round 4 we found that a plain linear correction lowers the average miss of the forecast for a typical day on Bitcoin, by 2.8% for one day and 3.5% for seven. We found it after the tests, on years that we knew. By the estimate in [power.txt](power.txt), new days on Bitcoin alone would need about 2.6 and 4.3 years to confirm such gains. So a new plan tried the correction on Ether, Litecoin, XRP, Bitcoin Cash and Stellar.

## 2. Result

**Both tests failed.** From 2021 to December 2026, the correction raised the error by 2.1% for one day and by 4.6% for seven. It raised it both up to 2022 and since 2023. The corrected forecast still had a lower error than every simple rule, but so does the forecast without the correction. The coefficients of Bitcoin did worse still (4.0% and 11.3%). As the plan demands, the lead is dropped; the published models stay as they are.

## 3. A possible reason

The coins have shorter histories. After the run we repeated the Bitcoin calculation with training from 2019 only. The gain from 2021 on then fell to 0.35% for one day and turned into a loss of 8.7% for seven ([sanity.txt](sanity.txt)). Short histories may therefore contribute. This does not prove the cause.

## 4. Run it again

The program needs the prepared prices that the [networks](../round-4-neural/README.md) write in their first step, so it belongs to the group `networks` of `run.py`.

## 5. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [PLAN.txt](PLAN.txt) | Plan, written before the correction was fitted to another coin |
| [HASHES.txt](HASHES.txt) | Log of plan, programs and results, with two starts that crashed |
| [run.py](run.py) | The run that decides |
| [results.json](results.json) | Result, with every coin alone and the other descriptions |
| [run-log.txt](run-log.txt) | Printed output of the run; the same numbers as the result |
| [power.py](power.py) | Estimate of how many new days a test on Bitcoin would need; the plan refers to it |
| [power.txt](power.txt) | Output of this estimate |
| [sanity.py](sanity.py) | Check after the run: repeats the known gains on Bitcoin and tries a short history |
| [sanity.txt](sanity.txt) | Output of this check |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
