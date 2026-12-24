---
title: "PoW Security Models forecast research round 4, economic data"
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
# PoW Security Models forecast research round 4, economic data

This directory holds the test of whether data on the world economy improve our forecasts. They do not.

## 1. Result

Four sets of data entered the four risk forecasts: financial stress, interest rates and the dollar, the calendar of announcements, and all together. Four other sets were tried on the price change and its direction over 1, 7 and 30 days: the money that the US central bank and Treasury supply or withdraw, the real interest rate and the dollar, the change in financial stress, and all together. **All 40 tests failed.** The smallest raw p-value is 0.12 for risk and 0.22 for the price.

## 2. What the diagnosis shows

Values without any delay did not help either. Values of the coming days, which nobody knows in advance, would have helped for some targets. This is a description of the past: neither a forecast nor an upper bound. [KNOWN-ISSUES](../KNOWN-ISSUES.md) names the words in the result files that go too far.

## 3. Sources

The data come from official publishers. [SOURCES](../SOURCES.md) quotes their terms and names the sources that we did not use. The program [raw.py](raw.py) needs the tool `pdftotext` to read the printed calendars.

## 4. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [PLAN.txt](PLAN.txt) | Plan with two amendments; the second was written after the run |
| [HASHES.txt](HASHES.txt) | Log of plan, programs, data and results |
| [fetch.py](fetch.py) | Downloads |
| [fetch-log.txt](fetch-log.txt) | Log of the downloads |
| [h41_names.py](h41_names.py) | Lists the names of the series in the balance sheet of the Federal Reserve |
| [totext.py](totext.py) | Turns a web page into text, used to read terms |
| [raw.py](raw.py) | Reads the files and gives every value its first usable day |
| [lib.py](lib.py) | Signals, models, rules and tests |
| [run.py](run.py) | The run that decides |
| [checks.py](checks.py) | Look-ahead test and comparison with the published program |
| [diag.py](diag.py) | Diagnosis: delay, knowledge in hindsight, stability and event days |
| [posthoc.py](posthoc.py) | Checks written after the run |
| [deliver.py](deliver.py) | Table of all tests with reasons |
| [forecast_1_2_0.py](forecast_1_2_0.py) | Forecast program 1.2.0, the opponent |
| [results-first-run.json](results-first-run.json) | Result of the run that decides |
| [run-log.txt](run-log.txt) | Printed output of this run |
| [results.json](results.json) | The same result with diagnosis and later checks |
| [diagnosis.json](diagnosis.json) | Result of the diagnosis |
| [diagnosis.txt](diagnosis.txt) | Printed output of the diagnosis |
| [posthoc.json](posthoc.json) | Result of the checks after the run |
| [posthoc.txt](posthoc.txt) | Printed output of these checks |
| [lookahead.json](lookahead.json) | Result of the look-ahead test |
| [failures.json](failures.json) | Every test with gain, p-values and reason, and the sources that could not be used |
| [failures-table.txt](failures-table.txt) | The same tests as a table |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
