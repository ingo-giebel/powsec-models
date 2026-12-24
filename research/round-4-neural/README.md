---
title: "PoW Security Models forecast research round 4, neural networks"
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
# PoW Security Models forecast research round 4, neural networks

This directory holds the test of four small neural networks against the published models. None was better.

## 1. Result

The networks correct the published forecasts. Four networks answered four questions: swings over one and seven days, the 90% range and the 10% fall. **0 of 16 tests are “better”.** For the one-day swing, all four are “useful, not better”: they beat the simple rules, but they contain the published model, which does that alone. The other 12 tests failed. On 2017 to 2019, the years of the choice, the two chosen networks had 5% to 6% lower errors for swings. Afterward they gained 0.7% and 1.6% for one day, which can be chance, and lost 1.4% and 3.2% for seven days.

## 2. The typical day

Eight more tests asked for the swing of a typical day instead of the average swing. The plan gave them a verdict but kept them out of the count of 16. Seven met the numerical rule for “better”. Only two of these stand: the other five rest on networks that failed the control with shuffled outcomes. And even the seven do not show that a network is needed: a plain linear correction, found afterward, does as well on Bitcoin ([second program](../checks/round-4-second-program)), but failed on five other coins ([follow-up](../round-4-coins/README.md)).

## 3. What to know before you use the files

The control with shuffled outcomes was built wrongly for this kind of model, and some reasons in [failures.json](failures.json) go too far. [KNOWN-ISSUES](../KNOWN-ISSUES.md) lists both.

The networks need PyTorch and an Apple graphics chip. All steps together take about 13 minutes. The file [results.json](results.json) was put together from the outputs of the single steps; the program for this last step was not kept, and neither was the one for the notes at the end of `failures.json`. The deciding numbers stand in [results-first-run.json](results-first-run.json).

## 4. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [PLAN.txt](PLAN.txt) | Plan |
| [HASHES.txt](HASHES.txt) | Log of plan, programs and results; times in UTC |
| [core.py](core.py) | Preparation of the data: targets, published forecasts, rules and inputs |
| [data.py](data.py) | Reads the prices, simulates prices for the rehearsal, and replaces later prices by nonsense |
| [nets.py](nets.py) | The networks |
| [train.py](train.py) | Training and configurations |
| [evaluate.py](evaluate.py) | Choice, scores, tests and verdicts |
| [run_all.py](run_all.py) | The run that decides, step by step |
| [leak.py](leak.py) | Look-ahead test |
| [reproduce.py](reproduce.py) | Repeats the published numbers and measures the time of one forecast |
| [posthoc.py](posthoc.py) | Checks written after the run |
| [report.py](report.py) | Table of all tests with reasons |
| [forecast_published.py](forecast_published.py) | Forecast program 1.2.0, the opponent |
| [results-first-run.json](results-first-run.json) | Result of the run that decides |
| [summary.txt](summary.txt) | The same result as text |
| [run-log.txt](run-log.txt) | Log of the run |
| [tuning.json](tuning.json) | Scores of the ten configurations on 2017 to 2019 |
| [chosen.json](chosen.json) | Chosen configurations |
| [n4.json](n4.json) | Choice of the network for the fourth candidate |
| [results.json](results.json) | The same result with the later controls and checks |
| [reasons.json](reasons.json) | Reasons for each result, written by hand after the run |
| [failures.json](failures.json) | Every test with gain, p-values, verdict and reason |
| [posthoc.json](posthoc.json) | Result of the checks after the run |
| [lookahead.json](lookahead.json) | Result of the look-ahead test |
| [reproduction.json](reproduction.json) | Repeated numbers, days with extreme swings and times |
| [results-without-2011-record.json](results-without-2011-record.json) | Result with one price record of 2011 corrected |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
