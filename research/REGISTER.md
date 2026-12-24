---
title: "PoW Security Models register of forecast tests"
document_type: "evidence"
status: "current"
version: "0.2.0"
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

A gain is the reduction in error against the best simple rule of the same period; a negative gain means that the simple rule was better. The first p-value is the chance of such a gain if the model were no better than one of the rules. The second is corrected for the number of tests in its family with Holm's method. No correction covers all rounds together. Rounds 4 and 5 have two kinds of opponents and therefore their own sections. The development of round 1 and all later work used years that we had already seen in part. A dash means that the result files hold no value.

Table 1 counts the entries by kind.

**Table 1.** Entries of the register. `Kind` is the field in the JSON file, `Entries` the number, and `Meaning` explains it.

| Kind | Entries | Meaning |
|---|---:|---|
| test | 239 | belongs to a family whose p-values are corrected together |
| side test | 8 | planned with a verdict, but outside the family that is corrected together |
| candidate | 108 | computed and reported, but not the choice that was tested |
| repeat | 86 | a test repeated after a correction of data or rules; the first run stays |
| check | 551 | follow-up or stress test, written after the result was known |
| description | 140 | a comparison without a test, most of them gains by horizon |

## 2. Totals

Table 2 gives the result of each group. In all rounds together, 19 models for the size of the price change were tested; none passed.

**Table 2.** Tests and passes. `Tests` counts the entries whose p-values were corrected, `Passed` those that met the rule of their plan; in rounds 4 and 5, this rule is “better” for all forecasts.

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
| Round 4, networks | 16 | 0 | none; 4 “useful, not better” |
| Round 4, risk models | 7 | 0 | none; 5 “useful, not better” |
| Round 4, economic data | 40 | 0 | none |
| Follow-up to round 4, other coins | 2 | 0 | none; the linear correction made the forecasts worse |
| Round 5, swings | 12 | 1 | C3 for seven days, but not because of its networks, and not with one correction over the round |
| Round 5, swings from five-minute prices | 12 | 0 | none; 12 “useful, not better” |
| Round 5, option index | 2 | 0 | none |
| Round 5, value of a better forecast | 4 | 0 | none; a better swing forecast did not earn reliably more |
| Follow-up to round 5, shorter memory | 2 | 0 | none; the gain on Bitcoin did not carry over to other coins |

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

## 11. Round 4

**0 of 63 tests are “better”.** In this round, the simple rules are not enough: the published model is the opponent that decides. “Better” means a lower error than the published model and than every simple rule, in 2020 to 2022 and since 2023, and significance after correction. “Useful, not better” means the same against the simple rules only. “Failed” is everything else. The result: 0 better, 9 useful, 54 failed.

With one correction over all 63 tests, the smallest p-value for “better” is 0.47. Then only 5 tests are still useful, all for the one-day swing. All networks contain the published model, so beating the simple rules is not their own merit.

All prices are from Bitstamp. Every cell with three gains gives 2020 to December 22, 2026, then 2020 to 2022, then the time since 2023.

### 11.1. Networks

Four neural networks that correct the published forecasts, for four questions. N4 contains N1 for the one-day swing and N2 for the others. The corrections are for 16 and for 63 tests. The star marks two verdicts that the plan calls not confirmed, because a control failed ([KNOWN-ISSUES](KNOWN-ISSUES.md)). Table 11 shows the result.

**Table 11.** Round 4, networks. `Test` names question, horizon and candidate, the next two columns give the gains, then come the p-values against each opponent, and for “better” the raw p-value and both corrections.

| Test | Against the best simple rule | Against the published model | p: rules / published | p for “better”: raw / corrected in this part / over 63 | Verdict |
|---|---|---|---|---|---|
| price swing, 1 day: N1 network on the inputs of the published models | +15.1% / +15.2% / +15.1% | +0.7% / +2.1% / −0.5% | < 0.001 / 0.34 | 0.34 / 1.00 / 1.00 | useful, not better |
| price swing, 7 days: N1 network on the inputs of the published models | +21.6% / +26.7% / +7.7% | −1.4% / +5.3% / −9.8% | 0.018 / 0.69 | 0.69 / 1.00 / 1.00 | failed |
| 90% range of the price change, 1 day: N1 network on the inputs of the published models | +3.2% / +1.9% / +4.7% | +1.2% / +1.4% / +0.9% | 0.017 / 0.043 | 0.043 / 0.51 / 1.00 | failed |
| fall of 10% or more within the horizon, 7 days: N1 network on the inputs of the published models | +3.4% / +2.2% / +2.9% | −0.7% / −1.1% / −0.3% | 0.059 / 0.84 | 0.84 / 1.00 / 1.00 | failed |
| price swing, 1 day: N2 network on 64 days with their hours | +15.9% / +13.3% / +18.1% | +1.6% / −0.1% / +3.1% | < 0.001 / 0.091 | 0.091 / 1.00 / 1.00 | useful, not better\* |
| price swing, 7 days: N2 network on 64 days with their hours | +20.2% / +21.7% / +11.2% | −3.2% / −1.3% / −5.6% | 0.011 / 0.93 | 0.93 / 1.00 / 1.00 | failed |
| 90% range of the price change, 1 day: N2 network on 64 days with their hours | +3.7% / +1.8% / +5.8% | +1.6% / +1.3% / +2.0% | 0.012 / < 0.001 | 0.012 / 0.16 / 0.69 | failed |
| fall of 10% or more within the horizon, 7 days: N2 network on 64 days with their hours | +3.5% / +3.0% / +2.1% | −0.6% / −0.3% / −1.0% | 0.051 / 0.88 | 0.88 / 1.00 / 1.00 | failed |
| price swing, 1 day: N3 as N2, trained on six coins | +16.0% / +15.8% / +16.1% | +1.7% / +2.8% / +0.8% | < 0.001 / 0.11 | 0.11 / 1.00 / 1.00 | useful, not better\* |
| price swing, 7 days: N3 as N2, trained on six coins | +22.4% / +24.2% / +13.3% | −0.3% / +1.9% / −3.1% | 0.006 / 0.55 | 0.55 / 1.00 / 1.00 | failed |
| 90% range of the price change, 1 day: N3 as N2, trained on six coins | +3.9% / +3.2% / +4.7% | +1.9% / +2.7% / +0.9% | 0.008 / < 0.001 | 0.008 / 0.12 / 0.47 | failed |
| fall of 10% or more within the horizon, 7 days: N3 as N2, trained on six coins | +4.7% / +4.5% / +2.9% | +0.6% / +1.3% / −0.3% | 0.032 / 0.23 | 0.23 / 1.00 / 1.00 | failed |
| price swing, 1 day: N4 half the correction of the best network | +16.2% / +15.3% / +17.0% | +2.0% / +2.2% / +1.8% | < 0.001 / 0.010 | 0.010 / 0.14 / 0.59 | useful, not better |
| price swing, 7 days: N4 half the correction of the best network | +22.8% / +23.2% / +15.7% | +0.2% / +0.6% / −0.3% | 0.006 / 0.45 | 0.45 / 1.00 / 1.00 | failed |
| 90% range of the price change, 1 day: N4 half the correction of the best network | +3.1% / +1.3% / +5.1% | +1.0% / +0.8% / +1.3% | 0.030 / < 0.001 | 0.030 / 0.39 / 1.00 | failed |
| fall of 10% or more within the horizon, 7 days: N4 half the correction of the best network | +4.0% / +3.3% / +2.7% | −0.1% / +0.0% / −0.4% | 0.032 / 0.72 | 0.72 / 1.00 / 1.00 | failed |

### 11.2. Risk models

One candidate per question, chosen on the years up to 2019; the others are in the JSON file. The corrections are for 7 and for 63 tests. For the two loss limits, the gain is a difference of the score in hundredths, not a percentage. “Published model” means our present approach. For the loss limits, it is the swing forecast combined with past surprises. For difficulty, it is the block pace read as yes or no; for slow days, it is chance at 144 blocks a day. Table 12 shows the result.

**Table 12.** Round 4, risk models. `Test` names question, horizon and candidate, the next two columns give the gains, then come the p-values against each opponent, and for “better” the raw p-value and both corrections.

| Test | Against the best simple rule | Against the published model | p: rules / published | p for “better”: raw / corrected in this part / over 63 | Verdict |
|---|---|---|---|---|---|
| price swing, 1 day: HAR two regimes | +16.6% / +13.0% / +19.6% | +2.4% / −0.5% / +4.9% | < 0.001 / 0.010 | 0.010 / 0.067 / 0.59 | useful, not better |
| price swing, 7 days: Average | +29.1% / +32.4% / +18.5% | +8.3% / +12.6% / +3.0% | 0.007 / 0.011 | 0.011 / 0.067 / 0.64 | useful, not better |
| loss limit at 5% with the mean loss beyond it, 1 day: Average | +9.3 / +5.7 / +9.7 | +0.5 / +1.8 / −0.4 | 0.001 / 0.39 | 0.39 / 1.00 / 1.00 | useful, not better |
| loss limit at 1% with the mean loss beyond it, six coins, 1 day: Average | +13.2 / +3.1 / +10.4 | −8.7 / −11.3 / −6.8 | 0.003 / 0.99 | 0.99 / 1.00 / 1.00 | useful, not better |
| fall of 10% or more within the horizon, 7 days: Self-exciting | +4.3% / +2.1% / +4.9% | +0.2% / −1.2% / +1.9% | 0.035 / 0.43 | 0.43 / 1.00 / 1.00 | failed |
| difficulty falls by 5% or more, next adjustment: Past surprises | +35.9% / +46.6% / +20.3% | +52.4% / +41.0% / +59.2% | 0.014 / < 0.001 | 0.014 / 0.070 / 0.81 | useful, not better |
| a day with fewer than 115 blocks within the horizon, 7 days: Power of 14 days | +7.4% / +13.6% / −1.0% | +8.3% / +14.4% / −0.0% | 0.096 / 0.084 | 0.096 / 0.38 / 1.00 | failed |

### 11.3. Economic data

Four sets of data for the four questions of the networks, and four sets for the price. We publish no model for the price, so the price is compared with constant guesses only. The corrections are for 40 and for 63 tests. Table 13 shows the result.

**Table 13.** Round 4, economic data. `Test` names question, horizon and candidate, the next two columns give the gains, then come the p-values against each opponent, and for “better” the raw p-value and both corrections.

| Test | Against the best simple rule | Against the published model | p: rules / published | p for “better”: raw / corrected in this part / over 63 | Verdict |
|---|---|---|---|---|---|
| price swing, 1 day: G1 financial stress | −8.5% / −4.2% / −12.4% | −2.4% / −6.3% / +0.7% | 0.97 / 0.89 | 0.97 / 1.00 / 1.00 | failed |
| price swing, 1 day: G2 interest rates and dollar | −8.0% / +1.5% / −16.7% | −1.9% / −0.4% / −3.1% | 0.96 / 0.98 | 0.98 / 1.00 / 1.00 | failed |
| price swing, 1 day: G3 calendar of announcements | −6.0% / +2.0% / −13.3% | −0.0% / +0.1% / −0.1% | 0.90 / 0.65 | 0.90 / 1.00 / 1.00 | failed |
| price swing, 1 day: G4 all signals, shrunk | −5.5% / +2.6% / −13.0% | +0.4% / +0.7% / +0.2% | 0.88 / 0.048 | 0.88 / 1.00 / 1.00 | failed |
| price swing, 7 days: G1 financial stress | +19.2% / +26.1% / +3.0% | +1.5% / +3.3% / −0.4% | 0.038 / 0.12 | 0.12 / 1.00 / 1.00 | failed |
| price swing, 7 days: G2 interest rates and dollar | +17.7% / +18.6% / +9.5% | −0.3% / −6.5% / +6.3% | 0.015 / 0.61 | 0.61 / 1.00 / 1.00 | failed |
| price swing, 7 days: G3 calendar of announcements | +18.1% / +23.7% / +3.5% | +0.1% / +0.1% / +0.1% | 0.038 / 0.35 | 0.35 / 1.00 / 1.00 | failed |
| price swing, 7 days: G4 all signals, shrunk | +18.2% / +23.4% / +4.1% | +0.3% / −0.2% / +0.8% | 0.034 / 0.24 | 0.24 / 1.00 / 1.00 | failed |
| 90% range of the price change, 1 day: G1 financial stress | −0.5% / −3.2% / +2.7% | −2.4% / −4.4% / −0.1% | 0.60 / 1.00 | 1.00 / 1.00 / 1.00 | failed |
| 90% range of the price change, 1 day: G2 interest rates and dollar | +1.4% / +0.2% / +2.9% | −0.5% / −1.0% / +0.1% | 0.20 / 0.97 | 0.97 / 1.00 / 1.00 | failed |
| 90% range of the price change, 1 day: G3 calendar of announcements | +2.0% / +1.2% / +2.8% | +0.1% / +0.1% / −0.0% | 0.12 / 0.19 | 0.19 / 1.00 / 1.00 | failed |
| 90% range of the price change, 1 day: G4 all signals, shrunk | +1.8% / +1.0% / +2.8% | −0.1% / −0.1% / −0.0% | 0.14 / 0.84 | 0.84 / 1.00 / 1.00 | failed |
| fall of 10% or more within the horizon, 7 days: G1 financial stress | +4.0% / +2.8% / +3.3% | −0.2% / −0.5% / +0.2% | 0.068 / 0.63 | 0.63 / 1.00 / 1.00 | failed |
| fall of 10% or more within the horizon, 7 days: G2 interest rates and dollar | +3.2% / +2.6% / +1.9% | −0.9% / −0.7% / −1.3% | 0.038 / 0.91 | 0.91 / 1.00 / 1.00 | failed |
| fall of 10% or more within the horizon, 7 days: G3 calendar of announcements | +3.7% / +2.9% / +2.6% | −0.5% / −0.4% / −0.6% | 0.053 / 0.88 | 0.88 / 1.00 / 1.00 | failed |
| fall of 10% or more within the horizon, 7 days: G4 all signals, shrunk | +4.0% / +3.4% / +2.6% | −0.2% / +0.1% / −0.5% | 0.038 / 0.71 | 0.71 / 1.00 / 1.00 | failed |
| size of the price change, 1 day: P1 liquidity | +0.2% / +0.3% / −0.1% | – | 0.22 / – | 0.22 / 1.00 / 1.00 | failed |
| size of the price change, 1 day: P2 real interest rate and dollar | −0.1% / −0.0% / −0.2% | – | 0.89 / – | 0.89 / 1.00 / 1.00 | failed |
| size of the price change, 1 day: P3 change of stress | −0.0% / +0.0% / −0.1% | – | 0.57 / – | 0.57 / 1.00 / 1.00 | failed |
| size of the price change, 1 day: P4 all signals, shrunk | +0.1% / +0.3% / −0.2% | – | 0.29 / – | 0.29 / 1.00 / 1.00 | failed |
| direction of the price, all days, 1 day: P1 liquidity | −0.0% / +0.1% / −0.2% | – | 0.56 / – | 0.56 / 1.00 / 1.00 | failed |
| direction of the price, all days, 1 day: P2 real interest rate and dollar | −0.2% / −0.3% / −0.2% | – | 0.89 / – | 0.89 / 1.00 / 1.00 | failed |
| direction of the price, all days, 1 day: P3 change of stress | −0.1% / −0.1% / −0.2% | – | 0.70 / – | 0.70 / 1.00 / 1.00 | failed |
| direction of the price, all days, 1 day: P4 all signals, shrunk | −0.1% / −0.0% / −0.2% | – | 0.65 / – | 0.65 / 1.00 / 1.00 | failed |
| size of the price change, 7 days: P1 liquidity | +1.0% / +2.0% / −0.8% | – | 0.23 / – | 0.23 / 1.00 / 1.00 | failed |
| size of the price change, 7 days: P2 real interest rate and dollar | −0.8% / −0.8% / −0.7% | – | 0.93 / – | 0.93 / 1.00 / 1.00 | failed |
| size of the price change, 7 days: P3 change of stress | +0.3% / +0.3% / +0.2% | – | 0.36 / – | 0.36 / 1.00 / 1.00 | failed |
| size of the price change, 7 days: P4 all signals, shrunk | +0.4% / +0.9% / −0.5% | – | 0.32 / – | 0.32 / 1.00 / 1.00 | failed |
| direction of the price, all days, 7 days: P1 liquidity | +0.1% / +0.4% / −0.2% | – | 0.44 / – | 0.44 / 1.00 / 1.00 | failed |
| direction of the price, all days, 7 days: P2 real interest rate and dollar | −0.0% / +0.1% / −0.2% | – | 0.51 / – | 0.51 / 1.00 / 1.00 | failed |
| direction of the price, all days, 7 days: P3 change of stress | −0.2% / −0.4% / −0.1% | – | 0.57 / – | 0.57 / 1.00 / 1.00 | failed |
| direction of the price, all days, 7 days: P4 all signals, shrunk | +0.3% / +0.3% / +0.2% | – | 0.39 / – | 0.39 / 1.00 / 1.00 | failed |
| size of the price change, 30 days: P1 liquidity | +1.8% / +3.7% / −1.5% | – | 0.25 / – | 0.25 / 1.00 / 1.00 | failed |
| size of the price change, 30 days: P2 real interest rate and dollar | −1.8% / −0.5% / −3.9% | – | 0.90 / – | 0.90 / 1.00 / 1.00 | failed |
| size of the price change, 30 days: P3 change of stress | +0.1% / +0.1% / +0.1% | – | 0.43 / – | 0.43 / 1.00 / 1.00 | failed |
| size of the price change, 30 days: P4 all signals, shrunk | +0.2% / +1.5% / −2.0% | – | 0.43 / – | 0.43 / 1.00 / 1.00 | failed |
| direction of the price, all days, 30 days: P1 liquidity | +0.2% / −1.1% / +0.3% | – | 0.50 / – | 0.50 / 1.00 / 1.00 | failed |
| direction of the price, all days, 30 days: P2 real interest rate and dollar | −0.5% / −1.9% / −0.4% | – | 0.89 / – | 0.89 / 1.00 / 1.00 | failed |
| direction of the price, all days, 30 days: P3 change of stress | −0.1% / −1.7% / +0.1% | – | 0.55 / – | 0.55 / 1.00 / 1.00 | failed |
| direction of the price, all days, 30 days: P4 all signals, shrunk | −0.1% / −1.4% / −0.1% | – | 0.55 / – | 0.55 / 1.00 / 1.00 | failed |

### 11.4. The typical day, outside the count

The networks were also asked to forecast the swing of a typical day instead of the average swing. The plan gave these 8 tests a verdict but kept them out of the family of 16. 7 of them met the numerical rule for “better”. Three facts limit this. First, by the rule of the plan, only 2 of the 7 stand: N1 for seven days and N4 for one day. The other 5, marked with a star, are not confirmed, because N2 and N3 failed the control with shuffled outcomes, for the range and for the typical swing over seven days, and N4 is half of N2 for seven days. Second, a plain linear correction, found afterward, does as well on Bitcoin ([explore_median2.txt](checks/round-4-second-program/explore_median2.txt)), but it failed on five other coins (section 11.5). Third, since 2023 the gain is only 0.01 to 0.03 percentage points of daily swing. Table 14 shows the tests.

**Table 14.** Round 4, the typical day. Columns as before; the p-values are not corrected.

| Test | Against the best simple rule | Against the published model | p: rules / published | p for “better”, not corrected | Verdict |
|---|---|---|---|---|---|
| price swing of a typical day, 1 day: N1 network on the inputs of the published models | +9.8% / +9.1% / +10.6% | +1.5% / +0.6% / +2.6% | < 0.001 / 0.062 | 0.062 | useful, not better |
| price swing of a typical day, 7 days: N1 network on the inputs of the published models | +15.9% / +16.3% / +15.4% | +3.5% / +2.4% / +4.9% | < 0.001 / < 0.001 | < 0.001 | better |
| price swing of a typical day, 1 day: N2 network on 64 days with their hours | +10.0% / +9.1% / +11.1% | +1.7% / +0.6% / +3.1% | < 0.001 / < 0.001 | < 0.001 | better\* |
| price swing of a typical day, 7 days: N2 network on 64 days with their hours | +15.4% / +15.8% / +14.9% | +2.9% / +1.9% / +4.3% | < 0.001 / < 0.001 | < 0.001 | better\* |
| price swing of a typical day, 1 day: N3 as N2, trained on six coins | +9.8% / +10.0% / +9.5% | +1.5% / +1.6% / +1.4% | < 0.001 / < 0.001 | < 0.001 | better\* |
| price swing of a typical day, 7 days: N3 as N2, trained on six coins | +17.1% / +17.8% / +16.2% | +4.8% / +4.1% / +5.7% | < 0.001 / < 0.001 | < 0.001 | better\* |
| price swing of a typical day, 1 day: N4 half the correction of the best network | +9.8% / +9.6% / +10.1% | +1.5% / +1.1% / +2.0% | < 0.001 / < 0.001 | < 0.001 | better |
| price swing of a typical day, 7 days: N4 half the correction of the best network | +14.8% / +15.3% / +14.0% | +2.1% / +1.3% / +3.3% | < 0.001 / < 0.001 | < 0.001 | better\* |

### 11.5. Follow-up: the linear correction on other coins

This follow-up belongs neither to the 63 tests nor to their correction. The linear correction had been found on Bitcoin after the tests. So a new plan tried it on Ether, Litecoin, XRP, Bitcoin Cash and Stellar, each with coefficients from its own past. **Both tests failed.** The corrected forecast had a lower error than the simple rules, but so does the forecast without the correction. Compared with that, the correction raised the error in both periods. Table 15 shows the tests.

**Table 15.** Follow-up on five coins. The gains cover 2021 to December 2026, then 2021 to 2022, then the time since 2023, all in percent of the error without the correction. The p-values are corrected for these two tests.

| Test | Against the best simple rule | Against no correction | p: rules / no correction | p for “better”: raw / corrected | Verdict |
|---|---|---|---|---|---|
| price swing of a typical day, five coins, 1 day: linear correction | +7.36% / +7.80% / +7.05% | −2.15% / −3.98% / −0.85% | < 0.001 / 1.00 | 1.00 / 1.00 | failed |
| price swing of a typical day, five coins, 7 days: linear correction | +5.83% / +4.35% / +6.87% | −4.62% / −4.15% / −4.95% | 0.079 / 0.99 | 0.99 / 1.00 | failed |

## 12. Round 5

**One of 30 tests met its rule, and we do not count it as an improvement.** The average of six networks and nine statistical models (C3) had a 7.3% lower error than the published model for seven days. But the nine statistical models alone reach 7.6%, and with one correction over all 30 tests, the gain is not significant (p = 0.06). The words of the verdicts are those of round 4. All prices are from Bitstamp. Every cell with three gains gives 2020 to December 22, 2026, then 2020 to 2022, then the time since 2023.

### 12.1. Swings

The published model decides, as in round 4. The corrections are for 12 and for 30 tests. Table 16 shows the result.

**Table 16.** Round 5, swings. `Test` names question, horizon and candidate, the next two columns give the gains, then come the p-values against each opponent, and for “better” the raw p-value and both corrections.

| Test | Against the best simple rule | Against the published model | p: rules / published | p for “better”: raw / corrected in this part / over 30 | Verdict |
|---|---|---|---|---|---|
| price swing, 1 day: C1 best single network, chosen again every year | +15.2% / +14.4% / +15.9% | +0.8% / +1.1% / +0.5% | < 0.001 / 0.31 | 0.31 / 1.00 / 1.00 | useful, not better |
| price swing, 1 day: C2 average of six networks | +15.4% / +13.6% / +17.0% | +1.1% / +0.2% / +1.8% | < 0.001 / 0.14 | 0.14 / 1.00 / 1.00 | useful, not better |
| price swing, 1 day: C3 average of six networks and nine statistical models | +16.2% / +14.8% / +17.3% | +1.9% / +1.6% / +2.2% | < 0.001 / 0.020 | 0.020 / 0.18 / 0.53 | useful, not better |
| price swing, 1 day: C4 small network that weights nine statistical models | +17.8% / +14.4% / +20.7% | +3.9% / +1.2% / +6.2% | < 0.001 / 0.007 | 0.007 / 0.079 / 0.21 | useful, not better |
| price swing, 1 day: C5 like C3, with its level corrected every day | +14.8% / +12.5% / +16.7% | +0.3% / −1.0% / +1.5% | < 0.001 / 0.40 | 0.40 / 1.00 / 1.00 | useful, not better |
| price swing, 1 day: C6 large network, trained on 17 coins | +12.9% / +12.9% / +12.9% | −1.9% / −0.5% / −3.0% | < 0.001 / 0.97 | 0.97 / 1.00 / 1.00 | useful, not better |
| price swing, 7 days: C1 best single network, chosen again every year | +22.3% / +18.6% / +20.7% | −0.4% / −5.3% / +5.7% | 0.003 / 0.60 | 0.60 / 1.00 / 1.00 | useful, not better |
| price swing, 7 days: C2 average of six networks | +23.9% / +19.4% / +23.5% | +1.6% / −4.3% / +9.0% | 0.003 / 0.31 | 0.31 / 1.00 / 1.00 | useful, not better |
| price swing, 7 days: C3 average of six networks and nine statistical models | +28.3% / +26.1% / +25.1% | +7.3% / +4.5% / +10.9% | 0.002 / < 0.001 | 0.002 / 0.025 / 0.063 | better |
| price swing, 7 days: C4 small network that weights nine statistical models | +28.6% / +29.5% / +21.3% | +7.7% / +8.8% / +6.4% | 0.004 / 0.009 | 0.009 / 0.087 / 0.24 | useful, not better |
| price swing, 7 days: C5 like C3, with its level corrected every day | +19.9% / +13.8% / +21.2% | −3.6% / −11.4% / +6.2% | 0.005 / 0.85 | 0.85 / 1.00 / 1.00 | useful, not better |
| price swing, 7 days: C6 large network, trained on 17 coins | +24.6% / +23.0% / +20.3% | +2.5% / +0.4% / +5.2% | 0.007 / 0.26 | 0.26 / 1.00 / 1.00 | useful, not better |

### 12.2. Swings from five-minute prices

Here the swing of a day is measured from its five-minute prices, which is more exact. The published formula was fitted to this measure. The stronger opponent is a regression on the same five-minute prices (HAR). No candidate beats it reliably. Table 17 shows the result.

**Table 17.** Round 5, swings from five-minute prices. Columns as before, with the regression in place of the simple rules; every candidate beats every simple rule.

| Test | Against the published formula | Against the regression | p: published / regression | p for “better”: raw / corrected in this part / over 30 | Verdict |
|---|---|---|---|---|---|
| price swing, measured from five-minute prices, 1 day: C1 best single network, chosen again every year | +17.9% / +10.3% / +23.5% | −0.0% / +0.9% / −0.8% | < 0.001 / 0.50 | 0.50 / 1.00 / 1.00 | useful, not better |
| price swing, measured from five-minute prices, 1 day: C2 average of six networks | +19.1% / +10.0% / +25.7% | +1.4% / +0.6% / +2.1% | < 0.001 / 0.097 | 0.097 / 1.00 / 1.00 | useful, not better |
| price swing, measured from five-minute prices, 1 day: C3 average of six networks and nine statistical models | +16.3% / +8.4% / +22.2% | −1.9% / −1.2% / −2.6% | < 0.001 / 0.91 | 0.91 / 1.00 / 1.00 | useful, not better |
| price swing, measured from five-minute prices, 1 day: C4 small network that weights nine statistical models | +18.3% / +8.9% / +25.2% | +0.5% / −0.7% / +1.5% | < 0.001 / 0.42 | 0.42 / 1.00 / 1.00 | useful, not better |
| price swing, measured from five-minute prices, 1 day: C5 like C3, with its level corrected every day | +16.3% / +6.9% / +23.1% | −2.0% / −2.9% / −1.3% | < 0.001 / 0.97 | 0.97 / 1.00 / 1.00 | useful, not better |
| price swing, measured from five-minute prices, 1 day: C6 large network, trained on 17 coins | +16.3% / +7.4% / +22.8% | −2.0% / −2.3% / −1.7% | < 0.001 / 0.94 | 0.94 / 1.00 / 1.00 | useful, not better |
| price swing, measured from five-minute prices, 7 days: C1 best single network, chosen again every year | +19.5% / +2.1% / +35.5% | +0.8% / −6.0% / +8.9% | < 0.001 / 0.45 | 0.45 / 1.00 / 1.00 | useful, not better |
| price swing, measured from five-minute prices, 7 days: C2 average of six networks | +18.9% / +0.1% / +36.2% | +0.0% / −8.2% / +9.9% | 0.001 / 0.55 | 0.55 / 1.00 / 1.00 | useful, not better |
| price swing, measured from five-minute prices, 7 days: C3 average of six networks and nine statistical models | +20.9% / +5.9% / +34.7% | +2.5% / −1.9% / +7.7% | < 0.001 / 0.055 | 0.055 / 0.66 / 1.00 | useful, not better |
| price swing, measured from five-minute prices, 7 days: C4 small network that weights nine statistical models | +19.0% / +8.7% / +28.5% | +0.1% / +1.1% / −1.0% | < 0.001 / 0.54 | 0.54 / 1.00 / 1.00 | useful, not better |
| price swing, measured from five-minute prices, 7 days: C5 like C3, with its level corrected every day | +11.6% / −11.1% / +32.5% | −8.9% / −20.3% / +4.6% | 0.079 / 0.97 | 0.97 / 1.00 / 1.00 | useful, not better |
| price swing, measured from five-minute prices, 7 days: C6 large network, trained on 17 coins | +20.3% / +3.2% / +35.8% | +1.7% / −4.8% / +9.4% | < 0.001 / 0.34 | 0.34 / 1.00 / 1.00 | useful, not better |

### 12.3. With the index of option traders

C7 adds the swings that option traders expect. The index starts in March 2021, so the gains cover 2023 to December 22, 2026 only. Here the opponent is a regression with the same index. Table 18 shows the result.

**Table 18.** Round 5, option index. Columns as in Table 17.

| Test | Against the published model | Against the regression with the index | p: published / regression | p for “better”: raw / corrected in this part / over 30 | Verdict |
|---|---|---|---|---|---|
| price swing, 1 day: C7 C3 combined with the option index | +1.5% | −9.3% | 0.27 / 1.00 | 1.00 / 1.00 / 1.00 | failed |
| price swing, 7 days: C7 C3 combined with the option index | +12.2% | −3.7% | 0.036 / 0.95 | 0.95 / 1.00 / 1.00 | failed |

### 12.4. Value of a better forecast

A rule holds more bitcoin when the forecast swing is small and less when it is large. Does a better forecast earn more than cash, holding bitcoin, a fixed share, the published forecast and every simple rule? **All four tests failed.** Two candidates are artificial: they know part of the outcome, so that their error is exactly 5% lower. Table 19 shows the result.

**Table 19.** Round 5, value. All returns are per year after costs of 0.10% per trade, without interest on interest: `Return` in percent, the next two columns in percentage points. `p / corrected` refers to the hardest opponent, which is holding bitcoin.

| Test | Return | Against the published forecast | Against the best simple rule | p / corrected | Verdict |
|---|---|---|---|---|---|
| 1 day: artificial forecast with a 5% lower error | +23.4 / +22.1 / +24.4 | +0.6 / +1.0 / +0.3 | −4.5 / +1.1 / −8.7 (30-day mean) | 0.99 / 1.00 | failed |
| 1 day: regression with two market states | +22.5 / +21.4 / +23.3 | −0.3 / +0.3 / −0.8 | −5.4 / +0.4 / −9.7 (30-day mean) | 1.00 / 1.00 | failed |
| 7 days: artificial forecast with a 5% lower error | +22.7 / +22.4 / +22.9 | +0.6 / +0.8 / +0.5 | −5.0 / +0.6 / −9.3 (30-day mean) | 0.99 / 1.00 | failed |
| 7 days: average of eight statistical models | +23.5 / +24.4 / +22.9 | +1.4 / +2.7 / +0.5 | −4.2 / +2.6 / −9.3 (30-day mean) | 0.99 / 1.00 | failed |

### 12.5. Follow-up: shorter memory

This follow-up does not belong to the 30 tests. On Bitcoin, models that learn only from recent years had done better. We saw this after the tests, so a new plan tried it on Bitcoin and on five other coins. **Both tests failed**, because the gain does not carry over to the other coins. Table 20 shows the tests.

**Table 20.** Shorter memory: gains against the published formula fitted to all years. For Bitcoin, the three gains cover the periods named above; `Coins` counts those with a gain. The p-values are corrected for the two horizons.

| Horizon | Gain on Bitcoin | p / corrected | Gain on five coins | Coins | p / corrected | Verdict |
|---|---|---|---|---|---|---|
| 1 day | +4.4% / +1.8% / +6.6% | 0.013 / 0.026 | −1.5% | 2 of 5 | 0.90 / 1.00 | failed |
| 7 days | +3.3% / −0.1% / +7.5% | 0.24 / 0.24 | −1.0% | 2 of 5 | 0.73 / 1.00 | failed |

## 13. Horizon

Here only the horizon changes, from one to 60 days, and for difficulty the number of days before the adjustment. These years had been used before, so this part describes and does not test. A gain is shown if the 95% band over all horizons stays above zero against every rule. The band is somewhat too narrow; see [KNOWN-ISSUES](KNOWN-ISSUES.md). Table 21 lists the horizons.

**Table 21.** Horizons with a visible gain. `Forecast` names the question, `Period` the years, `Shown` the horizons in days with a gain, and `Range of gains` the lowest and highest gain over all horizons.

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

## 14. Checks after the results

These entries were computed after the results were known. They can weaken a result but not turn a failure into a pass. Table 22 counts them; the single entries are in the JSON file.

**Table 22.** Follow-up checks. `Check` names the group and file, `Entries` their number, and `Not significant` those with a corrected p of 0.05 or more or, if none was corrected, with p of 0.05 or more.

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
| rounds 1 and 2, one-year rules ([fall-one-year.json](checks/one-year-rules/fall-one-year.json)) | 3 | 0 |
| round 4, second program ([explore_median2.txt](checks/round-4-second-program/explore_median2.txt)) | 8 | 0 |
| follow-up to round 4, other coins ([results.json](round-4-coins/results.json)) | 12 | 12 |
| follow-up to round 5, shorter memory ([run-log.txt](round-5-memory/run-log.txt)) | 10 | 10 |
