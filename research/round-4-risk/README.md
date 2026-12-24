---
title: "PoW Security Models forecast research round 4, risk models"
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
# PoW Security Models forecast research round 4, risk models

This directory holds the test of further kinds of risk models, among them GARCH models, models with calm and wild states, and models of loss limits. None was better than what we have.

## 1. Result

For each of seven questions, only the candidate with the lowest error on the years up to 2019 was tested. **0 of 7 tests are “better”.** Five are “useful, not better”: both swings, both loss limits and a difficulty drop of 5%. The 10% fall and slow days of the network failed. The closest misses are both swings, with a corrected p-value of 0.067, and the difficulty drop with 0.070.

## 2. Two words

A *loss limit* is the loss that tomorrow will exceed with a probability of only 5% or 1%. For the two loss limits, the files give differences of a score instead of percentages, because this score can be zero or negative.

## 3. The C part

The program [fast.c](fast.c) holds the slow recursions. The command `run.py prepare` compiles it if a C compiler is installed. Without one, the programs of this directory cannot run; everything else can.

## 4. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [PLAN.txt](PLAN.txt) | Plan |
| [AMENDMENTS.txt](AMENDMENTS.txt) | Three details fixed before the run, and two notes written after it |
| [HASHES.txt](HASHES.txt) | Log of plan, programs and results |
| [inputs.py](inputs.py) | Reads prices and block counts, simulates both, and replaces later data by nonsense |
| [models.py](models.py) | The risk models |
| [fast.c](fast.c) | Recursions of the models in C |
| [forecasts.py](forecasts.py) | All forecasts |
| [evaluate.py](evaluate.py) | Scores, tests and verdicts |
| [run.py](run.py) | The run that decides, the run with one record corrected, and the look-ahead test |
| [unit.py](unit.py) | Tests of the estimators on data with known parameters |
| [followup.py](followup.py) | Checks written after the run |
| [failures.py](failures.py) | Table of all candidates with reasons, written after the run |
| [forecast.py](forecast.py) | Forecast program 1.2.0, the opponent |
| [results.json](results.json) | Result of the run that decides |
| [run-log.txt](run-log.txt) | Printed output of this run |
| [results-without-record.json](results-without-record.json) | Result with one price record of 2011 corrected |
| [run-log-without-record.txt](run-log-without-record.txt) | Printed output of that run |
| [followup.json](followup.json) | Result of the checks after the run |
| [failures.json](failures.json) | Every candidate with gains, p-values, verdict and reason |
| [lookahead.json](lookahead.json) | Result of the look-ahead test |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
