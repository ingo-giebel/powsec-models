---
title: "PoW Security Models live forecasts"
document_type: "readme"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-23"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models live forecasts

This content area holds forecasts that are published before the outcome is known, the rules for judging them, and the test on earlier years.

## 1. What we forecast

Table 1 lists the five forecasts. None of them says whether the price will rise or fall.

**Table 1.** Forecasts. `Question` names the target, `Model` the method, and `Must beat` the simple rules it is measured against.

| Question | Model | Must beat |
|---|---|---|
| How strongly will the price move tomorrow? | Regression on the swings of the last day, week and month, recent losses and the weekday | Last day; averages of 7 days, 30 days and all days, with and without weekday |
| How strongly over the next seven days? | The same without the weekday | Last day; averages of 7 days, 30 days and all days |
| In which range will tomorrow's price lie with 90% probability? | Expected swing times the usual size of past surprises | Range of all past days, with and without weekday |
| How likely is a move of 4% or more tomorrow? | Logistic regression on the expected swing | Past frequency, with and without weekday |
| How will the next adjustment change mining difficulty? | Pace of the blocks so far, combined with past epochs | No change; known blocks only; pace alone |

## 2. Test on earlier years

We built the models on data from 2023 and 2024. The choice between three similar models for the swings also used results from 2025 and 2026. We then tested the models unchanged on July 2016 to December 2022, years that had played no part in building them. Table 2 shows the result.

**Table 2.** Test on 2016 to 2022. `Gain` is the reduction in error against the best simple rule, `p` the chance of such a gain if the model were no better than one of the rules.

| Forecast | Cases | Gain | p |
|---|---:|---:|---:|
| Swing, one day | 2,374 | 17% | 0.0001 |
| Swing, seven days | 2,368 | 25% | 0.002 |
| Range, one day | 2,374 | 4% | 0.02 |
| Move of 4%, one day | 2,374 | 7% | < 0.0001 |
| Next difficulty change | 174 | 20% | 0.003 |

All five remain significant after correction for seven tests. A second exchange, Bitstamp, gives the same result. A sixth candidate, following the price trend of the last 28 days, failed. The first run was spoiled by one faulty Coinbase record, a low of $0.06 on April 15, 2017; it is replaced by the Bitstamp record. Later years agree in direction, but the seven-day swing and the difficulty forecast are not significant there. The [full results](evaluation.json) can be repeated with `forecast.py evaluate`.

## 3. Rules of the live test

1. A forecast is made every day shortly after midnight UTC, with data up to the end of the previous day.
2. A daily forecast counts only if it was made within two hours after its data end. A difficulty forecast counts if it was made before the adjustment.
3. Published files are never changed. The Git history shows when each one appeared. Missing days stay missing and are not filled in later.
4. The models, version `1.0.0`, stay fixed. A changed model gets a new version and starts its own test.
5. The main evaluation takes place on June 30, 2027. The main question is the one-day swing: is its error lower than that of every simple rule? All other results are reported next to it, good or bad.
6. These forecasts are research. They are not investment advice.

The first file dates from December 23, 2026. It was made late in the day, so only its difficulty forecast counts.

## 4. Contents

Table 3 maps each entry of this directory to its responsibility.

**Table 3.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [`live`](live/) | One file per forecast, named after the last day of its data |
| [evaluation.json](evaluation.json) | Results on 2016 to 2022 and on two later periods |
| [scores.json](scores.json) | Mean error of the live forecasts and of the simple rules so far |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |

The program is [forecast.py](../programs/python/forecast.py). Prices come from Coinbase, block counts from Coin Metrics, and difficulty from mempool.space.
