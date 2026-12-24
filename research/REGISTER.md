---
title: "PoW Security Models register of forecast tests"
document_type: "evidence"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-24"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models register of forecast tests

This document lists the forecast tests behind the paper, including every failure. The program [register.py](register.py) writes it from the result files; nobody edits it by hand. The file [register.json](register.json) holds every entry with all fields: also the candidates that were not chosen, the follow-up checks, single coins and all periods.

## 1. How to read it

A gain is the reduction in error against the best simple rule of the same period; a negative gain means that the simple rule was better. The first p-value is the chance of such a gain if the model were no better than one of the rules. The second is corrected for the number of tests in its family with Holm's method. No correction covers all rounds together. The development of round 1 and all later work used years that we had already seen in part. A dash means that the result files hold no value.

Table 1 counts the entries by kind.

**Table 1.** Entries of the register. `Kind` is the field in the JSON file, `Entries` the number, and `Meaning` explains it.

| Kind | Entries | Meaning |
|---|---:|---|
| test | 142 | belongs to a family whose p-values are corrected together |
| candidate | 80 | computed and reported, but not the choice that was tested |
| repeat | 86 | a test repeated after a correction of data or rules; the first run stays |
| check | 518 | follow-up or stress test, written after the result was known |
| description | 140 | a comparison without a test, most of them gains by horizon |

## 2. Totals

Table 2 gives the result of each group. In all rounds together, 15 models for the size of the price change were tested; none passed.

**Table 2.** Tests and passes. `Tests` counts the entries whose p-values were corrected, `Passed` those that met the rule of their plan.

| Group | Tests | Passed | What passed |
|---|---:|---:|---|
| First comparison | 37 | 2 | difficulty with 50% and 75% of the blocks known |
| Round 1, development | 12 | 0 | none; this includes the first five published targets |
| Round 1, confirmation, first run | 7 | 2 | 4% move, difficulty; one day decided the swings and the range |
| Round 1, confirmation, both later runs | 7 | 6 | five published forecasts, plus the first choice V5 |
| Round 2 | 12 | 3 | three published forecasts |
| Round 3, direction of the price | 48 | 0 | none |
| Round 3, new targets | 16 | 4 | volume for one and seven days, span |
| Round 3, other networks, first run | 8 | 4 | fees, range, 4% move |
| Round 3, other networks, corrected | 8 | 6 | also both swings; corrected with the result known |
| Round 3, adaptive versions | 3 | 3 | better than the simple rules, not reliably than the present model |

## 3. First comparison

Gains: February 17 to December 6, 2026, then the earlier period. The numbers use the corrected price of November 13, 2026, as the paper does. The first run gave the same verdicts; its rows are in the JSON file. The p-values are corrected within each question: 15 tests of the price change, nine of swings, two of ranges, four of large moves and six of difficulty. The comparison of price bands from one starting day has no test; it is in the JSON file only. Table 3 shows the result.

**Table 3.** First comparison. `Test` names question, horizon and candidate, `Simple rule` the best simple rule, `Gain` the periods named above, and `p / corrected` both p-values.

| Test | Simple rule | Gain | p / corrected | Verdict |
|---|---|---|---|---|
| size of the price change, 1 day: historical mean | no change | −0.7% / −1.1% | 0.78 / 1.00 | failed |
| size of the price change, 1 day: past returns | no change | +0.0% / −1.2% | 0.35 / 1.00 | failed |
| size of the price change, 1 day: network | no change | +0.1% / −0.9% | 0.24 / 1.00 | failed |
| size of the price change, 1 day: capital flows | no change | −0.2% / −0.7% | 0.30 / 1.00 | failed |
| size of the price change, 1 day: average of the four | no change | +0.1% / −0.9% | 0.30 / 1.00 | failed |
| size of the price change, 7 days: historical mean | no change | −3.6% / −10.6% | 0.76 / 1.00 | failed |
| size of the price change, 7 days: past returns | no change | +0.3% / −7.1% | 0.27 / 1.00 | failed |
| size of the price change, 7 days: network | no change | −4.2% / −7.0% | 0.51 / 1.00 | failed |
| size of the price change, 7 days: capital flows | no change | −4.4% / −4.5% | 0.41 / 1.00 | failed |
| size of the price change, 7 days: average of the four | no change | −0.6% / −5.7% | 0.45 / 1.00 | failed |
| size of the price change, 30 days: historical mean | no change | −9.1% / −37.0% | 0.65 / 1.00 | failed |
| size of the price change, 30 days: past returns | no change | −7.2% / −36.6% | 0.63 / 1.00 | failed |
| size of the price change, 30 days: network | no change | −39.2% / −47.1% | 0.98 / 1.00 | failed |
| size of the price change, 30 days: capital flows | no change | −20.4% / −53.4% | 0.85 / 1.00 | failed |
| size of the price change, 30 days: average of the four | no change | −14.3% / −39.1% | 0.95 / 1.00 | failed |
| price swing, 1 day: HAR | 30-day mean | +17.0% / +22.7% | 0.012 / 0.11 | failed |
| price swing, 1 day: EWMA | 30-day mean | +2.2% / +9.9% | 0.37 / 1.00 | failed |
| price swing, 1 day: GARCH | 30-day mean | +3.2% / +11.0% | 0.36 / 1.00 | failed |
| price swing, 7 days: HAR | 30-day mean | +21.3% / +25.6% | 0.089 / 0.71 | failed |
| price swing, 7 days: EWMA | 30-day mean | −4.8% / +11.1% | 0.61 / 1.00 | failed |
| price swing, 7 days: GARCH | 30-day mean | −5.1% / +14.7% | 0.57 / 1.00 | failed |
| price swing, 30 days: HAR | expanding mean | +11.1% / +10.6% | 0.17 / 1.00 | failed |
| price swing, 30 days: EWMA | expanding mean | −50.1% / −48.8% | 0.83 / 1.00 | failed |
| price swing, 30 days: GARCH | expanding mean | +3.5% / +0.6% | 0.099 / 0.71 | failed |
| 90% range of the price change, 1 day: HAR volatility | historical quantiles | +6.0% / +2.9% | 0.10 / 0.21 | failed |
| 90% range of the price change, 7 days: HAR volatility | normal, constant variance | −6.8% / −13.0% | 0.87 / 0.87 | failed |
| fall of 10% or more, after 7 days, 7 days: HAR volatility | past frequency | −0.5% / −0.4% | 0.61 / 1.00 | failed |
| fall of 10% or more, after 7 days, 7 days: capital flows + network | past frequency | +4.8% / −2.4% | 0.31 / 1.00 | failed |
| move of 10% or more, either way, after 7 days, 7 days: HAR volatility | past frequency | +1.0% / −0.4% | 0.37 / 1.00 | failed |
| move of 10% or more, either way, after 7 days, 7 days: capital flows + network | past frequency | +0.3% / −7.1% | 0.46 / 1.00 | failed |
| next difficulty change, next adjustment: mean of past changes | no change | +0.4% / +0.2% | 0.66 / 1.00 | failed |
| next difficulty change, next adjustment: last change | no change | −78.4% / −41.5% | 1.00 / 1.00 | failed |
| next difficulty change, next adjustment: 14-day price change | no change | −1.7% / +0.9% | 0.78 / 1.00 | failed |
| next difficulty change, next adjustment: block pace, 25% of blocks known | no change | +36.2% / +13.5% | 0.032 / 0.13 | failed |
| next difficulty change, next adjustment: block pace, 50% of blocks known | no change | +65.8% / +47.0% | < 0.001 / 0.001 | passed |
| next difficulty change, next adjustment: block pace, 75% of blocks known | no change | +82.7% / +71.4% | < 0.001 / < 0.001 | passed |

## 4. Round 1, development

One candidate per target, chosen on 2023 and 2024. Gains: February 17 to December 6, 2026, then January 2025 to February 17, 2026. p is that of the last period. The plan asked for significance in both periods. The program did not correct its p-values; the correction for 12 tests was added for this register. Table 4 shows the result.

**Table 4.** Round 1, development. `Test` names question, horizon and candidate, `Simple rule` the best simple rule, `Gain` the periods named above, and `p / corrected` both p-values.

| Test | Simple rule | Gain | p / corrected | Verdict |
|---|---|---|---|---|
| price swing, 1 day: V5 average | 7-day mean, weekday | +6.2% / +6.2% | 0.15 / 1.00 | failed |
| price swing, 7 days: V1 HAR | 30-day mean | +21.3% / +23.1% | 0.16 / 1.00 | failed |
| 90% range of the price change, 1 day: model | history, weekday | +7.8% / +4.1% | 0.13 / 1.00 | failed |
| move of 4% or more, 1 day: model | base rate, weekday | +5.0% / +1.9% | 0.11 / 1.00 | failed |
| 90% range of the price change, 7 days: model | history | −3.2% / −1.4% | 0.73 / 1.00 | failed |
| size of the price change, 1 day: P3 weekend | no change | −3.9% / −8.9% | 1.00 / 1.00 | failed |
| size of the price change, 7 days: P2 stocks | no change | −3.3% / −11.1% | 0.86 / 1.00 | failed |
| miners' revenue per unit of mining power, 7 days: model | pace | +1.0% / +2.0% | 0.13 / 1.00 | failed |
| miners' revenue per unit of mining power, 14 days: model | pace | +2.5% / −11.9% | 0.28 / 1.00 | failed |
| net fund flow of the next session, 1 day: F1 all data | 5-session mean | +12.2% / +21.1% | 0.086 / 0.95 | failed |
| mining power, 30 days: H1 | no change | −13.7% / +1.9% | 0.72 / 1.00 | failed |
| next difficulty change, next adjustment: D2 | known | +15.4% / +7.7% | 0.041 / 0.49 | failed |

## 5. Round 1, confirmation

Seven claims on July 2016 to December 2022, in three runs. The first run contained two tiny trades at $0.06 on one day of 2017, which decided the swing and range tests. A claim counts as confirmed only if it passed both later runs. V5 and V1 had been chosen before; V3 had not. Table 5 shows the result.

**Table 5.** Round 1, confirmation. `Test` names question, horizon and candidate, `Run` the data or rules used, `Gain` the periods named above, and `p / corrected` both p-values.

| Test | Run | Gain | p / corrected | Verdict |
|---|---|---|---|---|
| price swing, 1 day: V3 +falls | first run | −253.8% | 0.84 / 1.00 | failed |
| price swing, 1 day: V5 average | first run | −146.3% | 0.85 / 1.00 | failed |
| 90% range of the price change, 1 day: model on V3 +falls | first run | +1.3% | 0.29 / 1.00 | failed |
| move of 4% or more, 1 day: model | first run | +6.2% | < 0.001 / < 0.001 | passed |
| price swing, 7 days: V3 +falls | first run | −125.0% | 0.88 / 1.00 | failed |
| size of the price change, 7 days: P1 momentum | first run | +0.6% | 0.37 / 1.00 | failed |
| next difficulty change, next adjustment: D2 | first run | +20.1% | 0.003 / 0.016 | passed |
| price swing, 1 day: V3 +falls | day of the $0.06 trades replaced | +17.1% | < 0.001 / < 0.001 | passed |
| price swing, 1 day: V5 average | day of the $0.06 trades replaced | +17.5% | < 0.001 / 0.002 | passed |
| 90% range of the price change, 1 day: model on V3 +falls | day of the $0.06 trades replaced | +3.7% | 0.020 / 0.040 | passed |
| move of 4% or more, 1 day: model | day of the $0.06 trades replaced | +7.2% | < 0.001 / < 0.001 | passed |
| price swing, 7 days: V3 +falls | day of the $0.06 trades replaced | +25.0% | 0.002 / 0.007 | passed |
| size of the price change, 7 days: P1 momentum | day of the $0.06 trades replaced | +0.6% | 0.37 / 0.37 | failed |
| next difficulty change, next adjustment: D2 | day of the $0.06 trades replaced | +20.1% | 0.003 / 0.008 | passed |
| price swing, 1 day: V3 +falls | Bitstamp data | +17.9% | < 0.001 / < 0.001 | passed |
| price swing, 1 day: V5 average | Bitstamp data | +17.4% | < 0.001 / < 0.001 | passed |
| 90% range of the price change, 1 day: model on V3 +falls | Bitstamp data | +4.3% | 0.010 / 0.019 | passed |
| move of 4% or more, 1 day: model | Bitstamp data | +7.2% | < 0.001 / < 0.001 | passed |
| price swing, 7 days: V3 +falls | Bitstamp data | +22.6% | 0.006 / 0.017 | passed |
| size of the price change, 7 days: P1 momentum | Bitstamp data | +0.7% | 0.36 / 0.36 | failed |
| next difficulty change, next adjustment: D2 | Bitstamp data | +20.1% | 0.003 / 0.011 | passed |

## 6. Round 2

One candidate per target, chosen on data up to 2018. Gains: 2019 to 2022, then 2023 to December 22, 2026. p covers both halves and is corrected for 12 tests. Table 6 shows the result.

**Table 6.** Round 2. `Test` names question, horizon and candidate, `Simple rule` the best simple rule, `Gain` the periods named above, and `p / corrected` both p-values.

| Test | Simple rule | Gain | p / corrected | Verdict |
|---|---|---|---|---|
| total fees, 1 day: F3 | last day | +48.5% / +21.0% | < 0.001 / < 0.001 | passed |
| total fees, 7 days: F1 | 7-day mean | +15.3% / +10.0% | < 0.001 / < 0.001 | passed |
| total fees, 30 days: F3 | 7-day mean | +19.8% / +9.3% | 0.012 / 0.11 | failed |
| mining power, 30 days: G1 | no change | −15.8% / +8.9% | 0.70 / 1.00 | failed |
| mining power, 90 days: G1 | no change | −61.6% / −13.9% | 0.89 / 1.00 | failed |
| fall of 10% or more within the horizon, 7 days: S1 | past frequency | +4.9% / +3.1% | < 0.001 / 0.007 | passed |
| fall of 20% or more within the horizon, 30 days: S1 | past frequency | +0.2% / −0.1% | 0.15 / 1.00 | failed |
| price swing, 30 days: V1 | 90-day mean | +27.5% / −43.6% | 0.38 / 1.00 | failed |
| 90% range of the price change, 7 days: R1 | all past | −2.2% / −6.2% | 0.98 / 1.00 | failed |
| 90% range of the price change, 30 days: R1 | all past | +0.2% / −6.8% | 0.26 / 1.00 | failed |
| size of the price change, 30 days: P2 MVRV | past mean | −5.5% / −9.2% | 0.97 / 1.00 | failed |
| size of the price change, 90 days: P2 MVRV | no change | −9.4% / −13.0% | 0.96 / 1.00 | failed |

## 7. Round 3, direction

Eight signals, three horizons, two questions. Gains: Brier score against the best constant guess in 2020 to 2022 and in 2023 to December 22, 2026 (K7: 2023 to 2024 and from 2025). The edge says how many points more often the price moved as the model leaned than past frequencies imply. All 48 p-values are corrected together. Table 7 shows the result.

**Table 7.** Round 3, direction. `Test` names question, horizon and candidate, `Simple rule` the best simple rule, `Gain` the periods named above, and `p / corrected` both p-values.

| Test | Simple rule | Gain | p / corrected | Verdict |
|---|---|---|---|---|
| direction of the price, all days, 1 day: K1 trend of 28 days | best constant guess | −0.3% / −0.2%; edge +0.6 points | 0.28 / 1.00 | failed |
| direction of the price, confident days, 1 day: K1 trend of 28 days | best constant call | edge +1.8 points | 0.27 / 1.00 | failed |
| direction of the price, all days, 1 day: K2 trend, calm and turbulent days apart | best constant guess | −0.2% / −0.4%; edge +0.6 points | 0.22 / 1.00 | failed |
| direction of the price, confident days, 1 day: K2 trend, calm and turbulent days apart | best constant call | edge +1.3 points | 0.27 / 1.00 | failed |
| direction of the price, all days, 1 day: K3 price gap between two exchanges | best constant guess | −0.1% / −0.2%; edge +0.3 points | 0.76 / 1.00 | failed |
| direction of the price, confident days, 1 day: K3 price gap between two exchanges | best constant call | edge +8.3 points | 0.28 / 1.00 | failed |
| direction of the price, all days, 1 day: K4 funding rate of futures | best constant guess | −0.3% / −0.2%; edge −2.4 points | 0.92 / 1.00 | failed |
| direction of the price, confident days, 1 day: K4 funding rate of futures | best constant call | edge −1.1 points | 0.67 / 1.00 | failed |
| direction of the price, all days, 1 day: K5 growth of dollar tokens | best constant guess | −0.1% / −0.2%; edge +1.8 points | 0.016 / 0.67 | failed |
| direction of the price, confident days, 1 day: K5 growth of dollar tokens | best constant call | edge +3.1 points | 0.022 / 0.91 | failed |
| direction of the price, all days, 1 day: K6 net flow to exchanges | best constant guess | −0.1% / −0.2%; edge +0.1 points | 0.89 / 1.00 | failed |
| direction of the price, confident days, 1 day: K6 net flow to exchanges | best constant call | edge −6.6 points | 0.96 / 1.00 | failed |
| direction of the price, all days, 1 day: K7 swings expected by option traders | best constant guess | −0.2% / −0.4%; edge +0.1 points | 0.83 / 1.00 | failed |
| direction of the price, confident days, 1 day: K7 swings expected by option traders | best constant call | edge +0.6 points | 0.41 / 1.00 | failed |
| direction of the price, all days, 1 day: K8 combination | best constant guess | −0.1% / −0.2%; edge +0.5 points | 0.28 / 1.00 | failed |
| direction of the price, confident days, 1 day: K8 combination | best constant call | edge +1.5 points | 0.41 / 1.00 | failed |
| direction of the price, all days, 7 days: K1 trend of 28 days | best constant guess | +0.2% / +0.5%; edge +4.4 points | 0.006 / 0.29 | failed |
| direction of the price, confident days, 7 days: K1 trend of 28 days | best constant call | edge +9.4 points | 0.008 / 0.34 | failed |
| direction of the price, all days, 7 days: K2 trend, calm and turbulent days apart | best constant guess | +0.3% / +0.4%; edge +4.4 points | 0.007 / 0.34 | failed |
| direction of the price, confident days, 7 days: K2 trend, calm and turbulent days apart | best constant call | edge +8.9 points | 0.005 / 0.25 | failed |
| direction of the price, all days, 7 days: K3 price gap between two exchanges | best constant guess | −0.4% / −0.5%; edge −1.9 points | 0.68 / 1.00 | failed |
| direction of the price, confident days, 7 days: K3 price gap between two exchanges | best constant call | edge +24.7 points | 0.14 / 1.00 | failed |
| direction of the price, all days, 7 days: K4 funding rate of futures | best constant guess | −1.3% / −0.5%; edge −5.3 points | 0.90 / 1.00 | failed |
| direction of the price, confident days, 7 days: K4 funding rate of futures | best constant call | edge +5.4 points | 0.36 / 1.00 | failed |
| direction of the price, all days, 7 days: K5 growth of dollar tokens | best constant guess | −0.4% / −0.5%; edge +1.9 points | 0.037 / 1.00 | failed |
| direction of the price, confident days, 7 days: K5 growth of dollar tokens | best constant call | edge +4.9 points | 0.10 / 1.00 | failed |
| direction of the price, all days, 7 days: K6 net flow to exchanges | best constant guess | −0.5% / −0.5%; edge −0.6 points | 0.87 / 1.00 | failed |
| direction of the price, confident days, 7 days: K6 net flow to exchanges | best constant call | edge −5.7 points | 0.91 / 1.00 | failed |
| direction of the price, all days, 7 days: K7 swings expected by option traders | best constant guess | −0.4% / −2.9%; edge −3.6 points | 0.99 / 1.00 | failed |
| direction of the price, confident days, 7 days: K7 swings expected by option traders | best constant call | edge −1.8 points | 0.59 / 1.00 | failed |
| direction of the price, all days, 7 days: K8 combination | best constant guess | −0.3% / −0.3%; edge +3.6 points | 0.010 / 0.46 | failed |
| direction of the price, confident days, 7 days: K8 combination | best constant call | edge +10.9 points | 0.015 / 0.65 | failed |
| direction of the price, all days, 30 days: K1 trend of 28 days | best constant guess | −1.5% / −0.3%; edge +2.2 points | 0.17 / 1.00 | failed |
| direction of the price, confident days, 30 days: K1 trend of 28 days | best constant call | edge +9.3 points | 0.047 / 1.00 | failed |
| direction of the price, all days, 30 days: K2 trend, calm and turbulent days apart | best constant guess | −1.8% / −0.3%; edge +0.3 points | 0.20 / 1.00 | failed |
| direction of the price, confident days, 30 days: K2 trend, calm and turbulent days apart | best constant call | edge +4.3 points | 0.21 / 1.00 | failed |
| direction of the price, all days, 30 days: K3 price gap between two exchanges | best constant guess | −1.8% / −0.5%; edge −0.6 points | 0.44 / 1.00 | failed |
| direction of the price, confident days, 30 days: K3 price gap between two exchanges | best constant call | edge +45.1 points | 0.026 / 1.00 | failed |
| direction of the price, all days, 30 days: K4 funding rate of futures | best constant guess | −2.4% / −0.5%; edge −1.8 points | 0.91 / 1.00 | failed |
| direction of the price, confident days, 30 days: K4 funding rate of futures | best constant call | edge +3.9 points | 0.37 / 1.00 | failed |
| direction of the price, all days, 30 days: K5 growth of dollar tokens | best constant guess | −1.8% / −0.5%; edge −2.3 points | 0.92 / 1.00 | failed |
| direction of the price, confident days, 30 days: K5 growth of dollar tokens | best constant call | edge – | – / 1.00 | failed |
| direction of the price, all days, 30 days: K6 net flow to exchanges | best constant guess | −1.8% / −0.6%; edge −0.8 points | 0.62 / 1.00 | failed |
| direction of the price, confident days, 30 days: K6 net flow to exchanges | best constant call | edge −2.1 points | 0.75 / 1.00 | failed |
| direction of the price, all days, 30 days: K7 swings expected by option traders | best constant guess | −3.0% / −4.2%; edge −2.6 points | 0.98 / 1.00 | failed |
| direction of the price, confident days, 30 days: K7 swings expected by option traders | best constant call | edge −1.3 points | 0.58 / 1.00 | failed |
| direction of the price, all days, 30 days: K8 combination | best constant guess | −1.8% / −0.4%; edge +0.3 points | 0.24 / 1.00 | failed |
| direction of the price, confident days, 30 days: K8 combination | best constant call | edge +8.5 points | 0.073 / 1.00 | failed |

## 8. Round 3, new targets

Gains: both halves together, then 2020 to 2022 and 2023 to December 22, 2026. All 16 p-values are corrected together. Table 8 shows the result.

**Table 8.** Round 3, new targets. `Test` names question, horizon and candidate, `Simple rule` the best simple rule, `Gain` the periods named above, and `p / corrected` both p-values.

| Test | Simple rule | Gain | p / corrected | Verdict |
|---|---|---|---|---|
| span between highest and lowest price, 1 day: H1 | 30-day median, weekday | +1.8% / +4.0% / −0.8% | 0.16 / 1.00 | failed |
| span between highest and lowest price, 1 day: H2 | 30-day median, weekday | +7.7% / +7.2% / +8.3% | < 0.001 / 0.002 | passed |
| largest fall within 30 days, 30 days: Q1 | last 365 days | −1.1% / −9.0% / +1.2% | 0.70 / 1.00 | failed |
| largest fall within 30 days, 30 days: Q2 | last 365 days | +1.2% / −5.7% / +2.5% | 0.57 / 1.00 | failed |
| miners' revenue per unit of mining power in BTC, 14 days: M1 | last day | −6.2% / +54.2% / −48.1% | 0.59 / 1.00 | failed |
| miners' revenue per unit of mining power in BTC, 14 days: M2 | last day | +43.4% / +62.2% / +30.4% | 0.012 / 0.11 | failed |
| miners' revenue per unit of mining power in BTC, 14 days: M3 | last day | +62.2% / +71.6% / +55.7% | 0.012 / 0.11 | failed |
| miners' revenue per unit of mining power in USD, 14 days: M1 | last day | −2.1% / +23.2% / −35.3% | 0.59 / 1.00 | failed |
| miners' revenue per unit of mining power in USD, 14 days: M2 | last day | +19.3% / +26.0% / +10.6% | 0.010 / 0.11 | failed |
| miners' revenue per unit of mining power in USD, 14 days: M3 | last day | +25.4% / +25.2% / +25.8% | 0.009 / 0.10 | failed |
| trading volume on Coinbase, 1 day: U1 | same weekday | +12.9% / +18.7% / −2.7% | 0.010 / 0.11 | failed |
| trading volume on Coinbase, 1 day: U2 | same weekday | +49.1% / +44.2% / +44.4% | < 0.001 / 0.002 | passed |
| trading volume on Coinbase, 7 days: U1 | 7-day mean | +17.1% / +15.6% / +18.2% | < 0.001 / 0.002 | passed |
| trading volume on Coinbase, 7 days: U2 | 7-day mean | +19.1% / +18.9% / +19.3% | < 0.001 / 0.002 | passed |
| difficulty change after the next one, two adjustments: A1 | none | −3.5% / −9.7% / −0.3% | 0.82 / 1.00 | failed |
| difficulty change after the next one, two adjustments: A2 | none | −4.4% / −10.9% / −0.9% | 0.87 / 1.00 | failed |

## 9. Round 3, other networks

The unchanged Bitcoin models on Ether, Litecoin, XRP, Bitcoin Cash, Ethereum Classic and Stellar. Eight claims, corrected together. The first run decides. The other runs were made with its result known. Table 9 shows the result.

**Table 9.** Round 3, other networks. `Test` names question, horizon and candidate, `Run` the data or rules used, `Gain` the periods named above, and `p / corrected` both p-values.

| Test | Run | Gain | p / corrected | Verdict |
|---|---|---|---|---|
| price swing, six coins, 1 day: unchanged Bitcoin model | first run | +20.9% | 0.12 / 0.15 | failed |
| price swing, six coins, 7 days: unchanged Bitcoin model | first run | +22.0% | 0.025 / 0.098 | failed |
| 90% range of the price change, six coins, 1 day: unchanged Bitcoin model | first run | +7.2% | < 0.001 / < 0.001 | passed |
| move of 4% or more, six coins, 1 day: unchanged Bitcoin model | first run | +7.9% | < 0.001 / < 0.001 | passed |
| fall of 10% or more within the horizon, six coins, 7 days: unchanged Bitcoin model | first run | +2.7% | 0.050 / 0.15 | failed |
| total fees, six coins, 1 day: unchanged Bitcoin model | first run | +22.3% | < 0.001 / < 0.001 | passed |
| total fees, six coins, 7 days: unchanged Bitcoin model | first run | +15.5% | 0.001 / 0.005 | passed |
| next difficulty change of Litecoin, next adjustment: unchanged Bitcoin model | first run | +7.8% | 0.067 / 0.15 | failed |
| 90% range of the price change, six coins, 1 day: unchanged Bitcoin model | one-year rules added | +4.6% / +3.7% / +6.5% | < 0.001 / 0.003 | passed |
| move of 4% or more, six coins, 1 day: unchanged Bitcoin model | one-year rules added | +5.4% / +5.5% / +5.0% | < 0.001 / < 0.001 | passed |
| fall of 10% or more within the horizon, six coins, 7 days: unchanged Bitcoin model | one-year rules added | +2.7% / +1.9% / +4.0% | 0.050 / 0.15 | failed |
| price swing, six coins, 1 day: unchanged Bitcoin model | flat reference records skipped | +21.5% | < 0.001 / < 0.001 | passed |
| price swing, six coins, 7 days: unchanged Bitcoin model | flat reference records skipped | +22.0% | < 0.001 / 0.001 | passed |
| 90% range of the price change, six coins, 1 day: unchanged Bitcoin model | flat reference records skipped | +7.2% | < 0.001 / < 0.001 | passed |
| move of 4% or more, six coins, 1 day: unchanged Bitcoin model | flat reference records skipped | +7.9% | < 0.001 / < 0.001 | passed |
| fall of 10% or more within the horizon, six coins, 7 days: unchanged Bitcoin model | flat reference records skipped | +2.7% | 0.051 / 0.10 | failed |
| total fees, six coins, 1 day: unchanged Bitcoin model | flat reference records skipped | +22.3% | < 0.001 / < 0.001 | passed |
| total fees, six coins, 7 days: unchanged Bitcoin model | flat reference records skipped | +15.5% | 0.001 / 0.003 | passed |
| next difficulty change of Litecoin, next adjustment: unchanged Bitcoin model | flat reference records skipped | +7.8% | 0.067 / 0.10 | failed |
| 90% range of the price change, six coins, 1 day: unchanged Bitcoin model | flat reference records skipped; one-year rules added | +4.6% / +3.7% / +6.5% | < 0.001 / 0.002 | passed |
| move of 4% or more, six coins, 1 day: unchanged Bitcoin model | flat reference records skipped; one-year rules added | +5.3% / +5.5% / +5.0% | < 0.001 / < 0.001 | passed |
| fall of 10% or more within the horizon, six coins, 7 days: unchanged Bitcoin model | flat reference records skipped; one-year rules added | +2.7% / +1.9% / +4.0% | 0.051 / 0.10 | failed |

## 10. Round 3, adaptive versions

One of five versions per target, chosen on Bitcoin 2016 to 2022. Gains: Bitcoin, Ether and Litecoin together, then the years of the choice, Bitcoin since 2023, and the two other coins. Corrected for three tests. A pass means better than the simple rules, not better than the present model. Table 10 shows the result.

**Table 10.** Round 3, adaptive versions. `Test` names question, horizon and candidate, `Simple rule` the best simple rule, `Gain` the periods named above, and `p / corrected` both p-values.

| Test | Simple rule | Gain | p / corrected | Verdict |
|---|---|---|---|---|
| move of 4% or more, 1 day: adaptive, 5 offset | last 365 days, weekday | +2.0% / +6.5% / +1.0% / +3.0% | 0.002 / 0.003 | passed |
| 90% range of the price change, 1 day: adaptive, 5 average, two years | last 365 days, weekday | +4.4% / +6.4% / +4.0% / +4.7% | < 0.001 / < 0.001 | passed |
| fall of 10% or more within the horizon, 7 days: adaptive, 1 window | last 365 days | +2.5% / +6.0% / +1.8% / +3.2% | 0.022 / 0.022 | passed |

## 11. Horizon

Here only the horizon changes, from one to 60 days, and for difficulty the number of days before the adjustment. These years had been used before, so this part describes and does not test. A gain is shown if the 95% band over all horizons stays above zero against every rule. The band is somewhat too narrow; see [KNOWN-ISSUES](KNOWN-ISSUES.md). Table 11 lists the horizons.

**Table 11.** Horizons with a visible gain. `Forecast` names the question, `Period` the years, `Shown` the horizons in days with a gain, and `Range of gains` the lowest and highest gain over all horizons.

| Forecast | Period | Shown | Range of gains |
|---|---|---|---|
| price swing | 2016-07 to 2022-12 | 1, 2, 3, 5, 7 | +13.1% to +24.7% |
| price swing | 2023-01 to 2026-12 | 1 | −90.3% to +15.1% |
| 90% range of the price change | 2016-07 to 2022-12 | none | −7.7% to +3.0% |
| 90% range of the price change | 2023-01 to 2026-12 | none | −7.7% to +1.5% |
| fall of 10% or more within the horizon | 2016-07 to 2022-12 | 1, 2, 3, 5 | +2.7% to +6.2% |
| fall of 10% or more within the horizon | 2023-01 to 2026-12 | none | −0.7% to +8.0% |
| fall within the horizon, threshold grows | 2016-07 to 2022-12 | 1, 2, 3, 5 | +1.1% to +9.8% |
| fall within the horizon, threshold grows | 2023-01 to 2026-12 | none | −3.3% to +4.2% |
| total fees | 2016-07 to 2022-12 | 2, 3, 7 | −2.4% to +14.2% |
| total fees | 2023-01 to 2026-12 | none | +3.3% to +11.5% |
| next difficulty change | 2016-07 to 2022-12 | 11 | −4.9% to +13.0% |
| next difficulty change | 2023-01 to 2026-12 | none | −16.1% to +13.6% |

## 12. Checks after the results

These entries were computed after the results were known. They can weaken a result but not turn a failure into a pass. Table 12 counts them; the single entries are in the JSON file.

**Table 12.** Follow-up checks. `Check` names the group and file, `Entries` their number, and `Not significant` those with a corrected p of 0.05 or more or, if none was corrected, with p of 0.05 or more.

| Check | Entries | Not significant |
|---|---:|---:|
| round 1, later periods ([later-periods.txt](round-1/later-periods.txt)) | 32 | 20 |
| round 3, other networks ([first-run.json](round-3-horizon/first-run.json)) | 42 | 7 |
| round 3, other networks ([amended-run.json](round-3-horizon/amended-run.json)) | 42 | 5 |
| round 3, adaptive versions ([posthoc.json](round-3-adaptive/posthoc.json)) | 45 | 6 |
| rounds 1 and 2, second program ([blind-scores.csv](checks/rounds-1-and-2/blind-scores.csv)) | 32 | 6 |
| rounds 1 and 2, second program ([matched-scores.csv](checks/rounds-1-and-2/matched-scores.csv)) | 38 | 10 |
| rounds 1 and 2, second program ([matched-loo.csv](checks/rounds-1-and-2/matched-loo.csv)) | 201 | 69 |
| rounds 1 and 2, second program ([matched4y-scores.csv](checks/rounds-1-and-2/matched4y-scores.csv)) | 22 | 5 |
| rounds 1 and 2, one-year rules ([year_benchmark.json](checks/one-year-rules/year_benchmark.json)) | 16 | 12 |
| rounds 1 and 2, one-year rules ([year_benchmark2.json](checks/one-year-rules/year_benchmark2.json)) | 12 | 2 |
| round 3, audit ([stress.txt](checks/round-3-audit/stress.txt)) | 36 | 2 |
