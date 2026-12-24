---
title: "PoW Security Models known issues of the forecast research"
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
# PoW Security Models known issues of the forecast research

This document lists the weaknesses that we know in the plans and programs of the forecast tests, and what each one changes. We publish the programs as they ran and do not repair them, because a repaired program would no longer show how the results came about.

## 1. All rounds

These points concern the whole search. Table 1 lists the known weaknesses.

**Table 1.** All rounds. `No.` numbers the entry, `Weakness` states it, and `Effect` says what it changes.

| No. | Weakness | Effect |
|---:|---|---|
| 1 | The plans were not public before the runs. | The order of plan and run rests on our records alone ([PLANS](PLANS.md)). |
| 2 | The p-values are corrected within a family of tests, not across all rounds. | Taken together, the chance of a false pass is higher than each corrected p-value says. |
| 3 | Most Bitcoin years were used more than once. | Only the ranking of candidates was kept apart from the test years. The plans say what had been seen. |
| 4 | The data are those published in December 2026. We did not check when a value first appeared or whether it was revised. | Unknown. Forecasts made in advance avoid this. |
| 5 | Fees and block counts of a day are used right after midnight. Coin Metrics publishes them some hours later. | A node operator knows them in time. With one day of delay, the fee gains on the six other coins fall from 22% and 15% to 20% and 12%. |

## 2. First comparison

An independent second program and its author's reading of [study.py](first-comparison/study.py) found the first six. Table 2 lists the known weaknesses.

**Table 2.** First comparison. `No.` numbers the entry, `Weakness` states it, and `Effect` says what it changes.

| No. | Weakness | Effect |
|---:|---|---|
| 6 | New coins per block are set by date, not by height. One block of April 20, 2024 gets 3.125 instead of 6.25 BTC. | The largest change is 0.000013 in R² and 0.0000001 in the Brier score. No verdict changes. |
| 7 | The program does not check whether the GARCH fit succeeded. | All 48 starting runs had converged. |
| 8 | The bootstrap of question D and the price paths of question F share one random generator. | The second program, with its own generator, found a loss of $2,393 for the simple bands instead of $2,401. |
| 9 | The p-value compares the model with the best simple rule only, not with every rule. | For HAR at one day, the corrected value rises from 0.10 to 0.14. No verdict changes. |
| 10 | "Within seven days" was tested as the price after exactly seven days. | With any daily close, falls of 10% are 18 of 286 days in three episodes. There is still no reliable warning. |
| 11 | The start of an epoch is read from the row of the finished epoch, and the block pace is measured at the last block, not at midnight. | The facts were known in time. With the clock at midnight, the error at 50% of the blocks is 1.57 instead of 1.55 points. |
| 12 | The close of November 13, 2026 was wrong in our data. | Both versions are published. No verdict changes. The paper uses the corrected one. |

## 3. Round 1

The plan had two parts: development with a first test, and the confirmation on earlier years. Table 3 lists the known weaknesses.

**Table 3.** Round 1. `No.` numbers the entry, `Weakness` states it, and `Effect` says what it changes.

| No. | Weakness | Effect |
|---:|---|---|
| 13 | After the first test missed its criterion, another swing model (V3) replaced the chosen ones (V5 and V1). Its results for 2025 and 2026 were known. | V5 and V1 do about as well on 2016 to 2022 (17.5% and 25.2%). V3 feeds four of the first five forecasts. |
| 14 | The plan asked for corrected p-values. The program [models.py](round-1/models.py) printed uncorrected ones. | The register adds the correction. No target passes with or without it. The fund flow has p = 0.02 and 0.09 before and 0.24 and 0.95 after correction. |
| 15 | For mining power, the plan names a mean of 180 days. The program uses 120 days. | With 180 days, the model loses to "no change" in both periods (−0.6% and −9.6%). It fails either way. |
| 16 | Two tiny real trades at $0.06 on Coinbase (April 15, 2017) decided the first confirmation run. That day was then replaced, and the pass rule was changed. | All three runs are published. With the original day, the swing models have more than twice the error of the simple rule, and the range fails too. |
| 17 | The version of confirm.py that made the first run was not kept. | The published version cannot repeat that run. The second program found the same numbers on the raw data. |
| 18 | The difficulty range uses another distribution than the plan names. It is too narrow. | It contained the actual change in 80% of cases, not 90%. |
| 19 | The difficulty model uses the first daily close after 1,001 to 1,300 blocks, not exactly 1,008. | The second program, which took exactly 1,008 blocks, found a gain of 19.5% instead of 20.1%. |
| 20 | For the later periods, whole epochs are scored. Ten closes before February 17, 2026 and three before 2025 slip in. | None on the test of 2016 to 2022. The effect on the later periods was not measured. |

## 4. Round 2

The plan is short, and the program follows it with one gap. Table 4 lists the known weaknesses.

**Table 4.** Round 2. `No.` numbers the entry, `Weakness` states it, and `Effect` says what it changes.

| No. | Weakness | Effect |
|---:|---|---|
| 21 | The plan asked to check records with a very large span against Coinbase. The program only printed them. A high of $15.00 on November 25, 2011 stayed in. | With a high of $2.75, the three gains change by about 0.1 points or less. All three still pass. |
| 22 | Net flows to exchanges enter on the same day, although Coin Metrics publishes them later. | This could only help the candidates that use them. None of these was chosen or passed. Round 3 uses the day before. |
| 23 | The 10% fall loses significance with other tests: block bootstrap, four years of training, or without 2019. | Corrected p = 0.057, 0.15 and 0.11. The paper says so. |

## 5. Round 3

Two further programs and an audit checked this round. Table 5 lists the known weaknesses.

**Table 5.** Round 3. `No.` numbers the entry, `Weakness` states it, and `Effect` says what it changes.

| No. | Weakness | Effect |
|---:|---|---|
| 24 | BitMEX refused the download. The funding rate of Bybit replaced it before any funding data were loaded. | The first test half of this signal starts in May 2020 instead of January. It failed. |
| 25 | In the direction tests, hit rates on fewer than 20 confident days are not computed. The plan does not name this limit. | No verdict depends on it. |
| 26 | The test of a signal gives more weight to days with a strong signal. The reported edge does not. | For the 28-day trend at seven days, both give about the same p-value (0.29 and 0.30 after correction). |
| 27 | The bands over all horizons allow for only one simple rule per horizon. | With all rules, gains of swings and falls from 2016 to 2022 are visible for three days instead of seven and five, and none since 2023. |
| 28 | The bands are also too narrow in a simulation built to be difficult. | They held the true value in 87% of cases instead of 95%. |
| 29 | The first run of the horizon part used a wrong copy of the forecast program. | The curves are identical. Only one extra point differs, the published one-day range. Both runs are published. |
| 30 | Our repair rule replaced a real fall of Ethereum Classic (December 4, 2026) by a record without any price movement. | Both swing tests on other coins failed because of it. They pass after the correction, but the first verdict stands. |
| 31 | Both swing tests also depend on replacing the day on which Ether traded at $0.10 (June 21, 2017). These trades were real. | With the original day, both fail. |
| 32 | An adaptive version can pass through the results of Ether and Litecoin, even if its gain on Bitcoin is not significant. | This is the case for the 4% move (p = 0.17) and the 10% fall (p = 0.12). |
| 33 | The tests of the adaptive versions on Ether and Litecoin overlap with the years of the choice. | From 2023 on, the 10% fall misses (corrected p = 0.066). The other two still pass. |
| 34 | The files of raw candles behind single repaired days are not published. | The results of the horizon part name each repaired day with its values. For the adaptive versions, the download program writes this list again. |
