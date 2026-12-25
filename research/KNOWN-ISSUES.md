---
title: "PoW Security Models known issues of the forecast research"
document_type: "evidence"
status: "current"
version: "0.11.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-25"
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
| 2 | The p-values are corrected within a family of tests, not across all rounds. For rounds 4 and 5, the register adds one correction over the 63 and the 30 tests of each round. | Taken together, the chance of a false pass is higher than each corrected p-value says. |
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

## 6. Round 4

A second program and an audit checked this round. Neither changed a verdict. Table 6 lists the known weaknesses.

**Table 6.** Round 4. `No.` numbers the entry, `Weakness` states it, and `Effect` says what it changes.

| No. | Weakness | Effect |
|---:|---|---|
| 35 | Control (b) of the networks was built wrongly for this kind of model. It trains them on shuffled outcomes, where nothing should be left to learn. But shuffling keeps the average error of the published forecast, and a network can learn that. | The second and third network gained for the range (+0.9% and +0.7%) and for the typical swing over seven days (+1.1% and +2.2%), although nothing was to be learned. By the rule of the plan, the gains of both networks are therefore not confirmed, among them the verdict “useful” for the one-day swing. The gain does not show that later data leaked in; the look-ahead test found no change. |
| 36 | The working summary of the network part did not mention that seven of the eight tests on the typical day met the rule for “better”. | The verdicts stand in [failures.json](round-4-neural/failures.json) and in the [register](REGISTER.md). Never read “no network was better” without this addition, nor the seven without the next entry. |
| 37 | Of these seven, five rest on networks that failed the control with shuffled outcomes: the second and the third network for one and seven days, and the fourth, which is half of the second, for seven days. | By the rule of the plan, these five are not confirmed. Only two stand: the first network for seven days and the fourth for one day. The register marks the five. |
| 38 | One reason in [failures.json](round-4-neural/failures.json) is only half true. It explains the gain for the typical day by the fit to the absolute error. | The published formula, fitted that way, gains 2.4% to 2.5% for seven days, but only 0.0% to 0.3% for one day. For one day, only a linear correction of the published forecast does as well (2.3% to 2.8%), and that correction failed on five other coins. |
| 39 | Some reasons for the networks go too far. “Curvature adds nothing” was not shown, and 20 days do not explain the whole loss of the second network for seven days. | The first network was 0.4% better than its linear version (p = 0.37); such a small gain is below what the test can see. Without all forecasts from November 15, 2026 on, the second network is still 3.8% worse since 2023. |
| 40 | The plans of the networks and of the risk models leave out one simple rule for the 10% fall that the common plan asks for: the last 365 days with the same type of weekday. | None on the verdicts. One more rule can only make a pass harder, and all five tests of the 10% fall there failed without it. |
| 41 | The plan of the risk models does not say whether the loss limit at 1% is chosen on Bitcoin or on six coins. | Both ways choose the same candidate and the same parts of it. |
| 42 | Some reasons in [failures.json](round-4-risk/failures.json) call two loss limits “equal”. | This means only that no difference was shown. Differences of up to 5 to 10 hundredths of the score could have been missed. |
| 43 | For the difficulty drop, the plan promises a comparison with the block pace plus pure chance. The program made it, but the working summary left it out. | The candidate is better than this opponent too (+32%, raw p = 0.0001). Against another rule, ten minutes for every missing block, it is 5.6% worse since 2023. This rule was in the program but not in the plan, so it did not count. |
| 44 | Only 18 of 182 epochs since 2020 had a difficulty drop of 5% or more. | The verdict “useful” hangs on few cases: corrected p = 0.042. It is lost with one correction over both questions (0.11) or over all 63 tests. |
| 45 | The share of slow days that chance explains assumes constant mining power. | The 59% to 71% since 2023 are a calculation under this assumption, not a measured cause. |
| 46 | For economic data, the reasons were measured on one target for risk (tomorrow's swing) and one for the price (the change over seven days), and then written next to all others. | For the other targets, “measured” in [failures.json](round-4-global/failures.json) means “measured on a related target”. |
| 47 | The words “real but too late” in [diagnosis.json](round-4-global/diagnosis.json) are too strong for some targets. They come from a reading fixed in the plan. | They hold for the 10% fall and for the price change over seven days. For the seven-day swing, the gain from values known in hindsight (+7.7%) turns into a loss (−3.7%) if the data start in 2015. For the price over 30 days, the periods disagree. |
| 48 | For the direction of the price, the fits with values known in hindsight were compared with past frequency, but the tests with the best constant guess of each period. | Against one half, the gains in hindsight are 0.42%, 4.12% and 8.03% for 1, 7 and 30 days instead of the 0.53%, 4.38% and 8.19% in [diagnosis.json](round-4-global/diagnosis.json). The paper uses the first three. |
| 49 | The fits with values known in hindsight combine other inputs than any single test. | They are no experiment on timing. The distance between such a fit and a test does not measure what faster data would bring. |
| 50 | Values known in hindsight describe the past. They are neither a forecast nor an upper bound for what economic data could add. | A model that learns such links from earlier years can even lose with them (one-day swing: −3.4%). And stocks, interest rates and Bitcoin may react to the same news. |
| 51 | The economic part learns from August 2011 on, the published swing model from July 2015. | The start matters more than any economic series. The present one-day model on Bitstamp data loses 13% to the best simple rule since 2023 with the early data and wins 15% without them. With data from 2015, the economic series still show no reliable gain for swings and range; the other targets were not repeated. |
| 52 | The economic series are today's versions, not those of the time. The stress index before the end of 2017 was calculated afterward. | Repeating the test with the replaced values of the stress index changed no conclusion. Revisions of the other series were not checked. |
| 53 | The calendar is the one printed the year before. Government shutdowns moved some releases. | Those days are wrong in the input, as they would have been a year ahead. |
| 54 | In two of three parts, the first data were opened within a minute of the logged plan: after one second for the economic data and after 44 seconds for the networks. | The order rests on our own log. The programs were finished before; the plans say what was rehearsed on artificial data. |
| 55 | The smallest p-value that the bootstrap can give is 0.0001. | With one correction over about 250 tests, no result can fall below 0.025. |
| 56 | All prices of round 4 come from Bitstamp. Much of the earlier work uses Coinbase. | The numbers of round 4 must not be mixed with those of other rounds in one comparison. The five-minute data differ from the daily data on 307 days, most of them in 2012 and 2013. |
| 57 | Later sections of [results.json](round-4-neural/results.json) and of `failures.json` for the networks were put together by a program that was not kept. | The deciding numbers stand in the file of the first run, which the published program writes again. |

## 7. Follow-up on other coins

These entries concern the two tests of the linear correction on five other coins. Table 7 lists the known weaknesses.

**Table 7.** Follow-up on other coins. `No.` numbers the entry, `Weakness` states it, and `Effect` says what it changes.

| No. | Weakness | Effect |
|---:|---|---|
| 58 | The run was started three times. The first two starts stopped with a program error within seconds. The two crash reports that the log names are not published. | Both stopped in a check that recalculates the forecast without the correction, before any result. The log keeps the hash of each version of the program, but only the last version was kept. A later review rebuilt the first version from its hash: it differs from the last one only in this check. The second version could not be rebuilt. |
| 59 | The five coins are not five independent cases. They move with Bitcoin and with each other, and their prices were used in earlier rounds. | A pass would have been weak evidence. The failure does not depend on this. |
| 60 | The coins enter at different times: three in January 2021, Bitcoin Cash in January 2022 and Stellar in January 2024; Ether enters the seven-day test in January 2022. Each day counts the average of the coins that take part. | Early days rest on fewer coins. Without Ether, the loss for seven days shrinks from 4.6% to 0.9%; no choice of four coins gives a gain. |
| 61 | The follow-up keeps the forecasts whose outcome reaches from 2022 into 2023: one for one day, seven for seven days. The tests on Bitcoin leave them out. | Small. In the review's own calculation without them, the losses round to the same 2.1% and 4.6%, and both tests fail. |
| 62 | The test could only have found gains above about 1.5% for one day and 4.6% for seven, before correction. | A small gain on other coins is not ruled out, but none was measured. |

## 8. Later checks

These entries concern the checks added on December 24, 2026. Table 8 lists the known weaknesses.

**Table 8.** Later checks. `No.` numbers the entry, `Weakness` states it, and `Effect` says what it changes.

| No. | Weakness | Effect |
|---:|---|---|
| 63 | The program for the simple blend of the difficulty forecast and two related programs were kept, but not their output. | The published outputs were written on December 24, 2026 by the published programs. The two comparisons with the blend agree with the numbers in the paper. The blend read the stored data instead of a new download. |
| 64 | The audit read the printed calendars as text. The program that made this text was not kept. | The published version uses `pdftotext` and gives the same numbers. |
| 65 | The runs that explain the simulated collapse need the simulation program itself and, for one variant, a changed copy of it. | `run.py` cannot repeat them. The settings, seeds and results stand in the [paper's data](../paper/figures/inputs/collapse-causes.json), the change of the program in [no-stock-returns.patch](checks/simulation/no-stock-returns.patch). |
| 66 | The forced-sale example calculates a single step from the opening state with the formulas of the simulation. It is not a result of the simulation. | It shows why one sale can halve the simulated price within an hour. It says nothing about the real market. |

## 9. Round 5

A second program checked this round and found the error in entry 67. It changed no verdict. Table 9 lists the known weaknesses.

**Table 9.** Round 5. `No.` numbers the entry, `Weakness` states it, and `Effect` says what it changes.

| No. | Weakness | Effect |
|---:|---|---|
| 67 | The gain from the index of option traders was first given as 6.1% for one day and 6.2% for seven. That comparison was wrong: one regression had learned from March 2021 on (648 days at the end of 2022), the other from all years (3,989 days), although its name says “same window”. | On the same days, the index adds 0.4% for one day (p = 0.36) and 4.2% for seven (p = 0.16) ([check_neural3.txt](checks/round-5-second-program/check_neural3.txt)). The wrong comparison still stands in [results-first-run.json](round-5-networks/results-first-run.json) and [extra-checks.json](round-5-networks/extra-checks.json). It did not decide any verdict. |
| 68 | The only pass of this round (C3 for seven days) was corrected for the 12 tests of its group. | With one correction over the 30 tests of the round, p rises from 0.025 to 0.063. The nine statistical models in it do as well alone (7.6% against 7.3%). |
| 69 | For the small weighting network (C4), the gain over fixed weights was reported for the whole period only (3.0% for one day). | It comes from the years since 2023 alone (5.7%; before, −0.1%). |
| 70 | Models trained on the last half of the days did better on Bitcoin. This was seen after the result. | A [follow-up](round-5-memory/README.md) with its own plan failed on five other coins. Their prices start in 2017 or later, so it does not show whether Bitcoin's own years before 2016 do harm. |
| 71 | During the run that decides, other work slowed the computer down. Some networks were moved from the processor to the graphics chip, and the order of the steps changed. | The numbers of the two recurrent networks are not those that the processor would have given. No result of theirs existed when they were moved. No setting changed. |
| 72 | The second program starts from the stored forecasts of the networks. | It confirms the outcomes, the opponents, the mixtures, all 24 gains and all verdicts, but not the training, the look-ahead test, the control with shuffled outcomes or the runs on other coins. |
| 73 | The image network is our own design, planned without the text of the study by Huang and others (2024) at hand. | It is not a repetition of that study. That we do not see its gain of about 10% for seven days does not refute it. |
| 74 | For swings from five-minute prices, the mixtures with networks look much worse if the plain squared error counts: 15% to 21% behind the regression for one day. | Five days hold 64% of that error. Without them, the same mixtures are 0.7% to 6.2% better. The verdicts use the error measure of the plan. |
| 75 | The rule in the value test never lost money: its average return was above zero in all 240 settings. | The test cannot show whether a 5% lower error turns a loss into a gain. With interest on interest, 12 of the 240 settings were at or below zero, and the better forecast turned two of them positive. |
| 76 | One opponent in the value test, holding bitcoin, takes more risk than the rule. | All four tests also fail without it (p = 0.92 to 0.97, against the 30-day average). |
| 77 | Artificial forecasts with the same error can earn different amounts. | At a cost of 0.50% per trade, two forecasts for one day with a 5% lower error earned 1.1 points more and 1.6 points less than ours. The 0.6 points in the text are an example, not a rule. |
| 78 | The exploratory part on option prices was not calculated a second time. | Its program is published, its result is not. |
| 79 | The follow-up on shorter memory uses code of the second program. | An error in the shared part would affect both. The full formula agrees with the published forecasts. |

## 10. Strategy tests

An audit rebuilt the three tests and found the errors in entries 80 and 93. Table 10 lists the known weaknesses.

**Table 10.** Strategy tests. `No.` numbers the entry, `Weakness` states it, and `Effect` says what it changes.

| No. | Weakness | Effect |
|---:|---|---|
| 80 | The models with the halving used the date of the *next* halving, which nobody knew at the time. | The baseline ends at $1.90 instead of 2.28 million, the best trees at $3.83 instead of 4.03 million. The files of the first two tests still contain the error; the [correction](checks/strategy-correction/README.md) does not. |
| 81 | The setting was chosen with this error. | With each of three corrected inputs, another setting leads on 2016 to 2019, by 2% to 6%. Choosing again gives $1.56 to 3.24 million. |
| 82 | End values react to tiny changes. | Rounding one input differently moves the baseline, before the correction, from $2.28 to 2.75 million. Read end values as rough sizes. |
| 83 | Every year was known when the models were built. We tried 231 settings in the first test, 42 models in the second and more than 40 in the third. | Some strategies would look good by luck alone. Only the [live record](strategy-live/README.md) avoids this. |
| 84 | Economic data are used in today's version, with the usual release delays. Many were revised later; the list of thefts was compiled later. | Models with such data may look better than they could have been. We cannot say by how much. |
| 85 | Most of the lead over holding comes from 2022 and the time since October 2025. | On all other days, the baseline and the learned rhythm trail Bitcoin (0.8 and 0.6 times its growth), trees and market stress lead (1.2 and 1.4 times). |
| 86 | The tests against chance shift or shuffle positions and prices. With few trades and models built on the same history, they do not show skill. The shuffled worlds of the first test also use fewer models and smaller forests. | We report their p-values, but do not count them as evidence. |
| 87 | Our look-ahead test cut off prices, not dates written into the program. | It missed entry 80. In two other cases, a window of 30 days ended on a weekend or a holiday; there, the forecast differs by up to 0.0002, without use of later prices. |
| 88 | On about 13 short trading days, the funds close at 13:00 New York time. The program takes Bitcoin's price at 16:00 on these days too. | No trade of the baseline fell on such a day. |
| 89 | Each January, the learned rhythm takes its period from outcomes known at the close at which it also trades. | With outcomes known one trading day earlier, all periods and the end value stay the same. |
| 90 | The plan says that after Treasury bills, the strategy returns to the asset held before. The program keeps updating this asset in the meantime. | No result changes in any of the 231 settings. |
| 91 | "Better by 50%" can be read in several ways. | Other readings give between $0.23 and 2.36 million for the baseline, before the correction. |
| 92 | The nine repeats of the networks share one history. | "Nine of nine" is one observation, not nine. Without extra delay, further training was better in only four of nine runs on ether. |
| 93 | In the live record, a decision stored too late could still have counted. | Repaired on December 24, 2026, before the first trade. The first decision was stored in time. |
| 94 | Taxes, the effect of one's own orders on the price, and the safekeeping of coins are left out. | Real results would be lower. |
| 95 | In the fourth test, chance is pictured by moving the calls of a strategy in a circle against the calendar. | This keeps habits and destroys timing, but dates are not fully interchangeable, and the end is joined to the beginning. The p-values are approximate. |
| 96 | A call counts as right only if the rule, fed with the true returns, gives the same call. | A strategy that leaves Bitcoin before a fall but buys shares instead of Treasury bills counts as wrong. The advantage in money does not have this weakness. |
| 97 | The halving clock was chosen in December 2026, when the peaks of 2021 and 2025 were known. | Its $3.4 million is hindsight, like the results of our models. |
| 98 | In the test of settings, the trees use 85 inputs and one training run, the leading trees 42 inputs and nine runs. | At our setting, they end at $1.0 instead of 3.8 million. |
| 99 | Each daily call is scored from the close at which it is made; the trade follows one close later. | [Scored from the close of the trade](checks/round-8-second-program/README.md), the smallest corrected p-values are 0.67 and 0.13 instead of 0.55 and 0.12. No conclusion changes. |
| 100 | Until December 24, 2026, 20:30, our texts gave the trees 48 and 88 inputs. | The right numbers are 42 and 85. The programs and results were not affected. The plans of the tests keep the old numbers. |
| 101 | The leading model of the fifth test was built after 80 others, and the stress alarm before sudden crashes was found after the results. | Both are hindsight. Only new prices can confirm them. |
| 102 | The bubble network learned on 98 markets that are still quoted today, with prices adjusted later. | Markets that disappeared are missing. We left out single shares, where this error would be largest. |
| 103 | For the 98 markets, an outcome covers 21 trading days, for Bitcoin 30 calendar days. | Both are about one month. We did not test the difference. |
| 104 | In the fifth test, the comparison with files that end on December 30, 2022 did not cut the files of the 98 markets. | We repeated it [with these files cut too](checks/round-9-second-program/README.md). All forecasts are identical. |
| 105 | The joint model of the sixth test rests on something seen in the same years: market stress was out before both crashes. | Hindsight. Its live record begins with the signal of December 24, 2026. |
| 106 | The network of the fifth test dated the closes of 18 of its 98 markets in UTC, some one day too early. | No outcome crossed the turn of a year, so no network saw a value too early. The sixth test uses the days of the exchange. |
| 107 | The five other coins are still traded today. | Coins that failed are missing. Results of the basket and of the best coin are too good. The [seventh test](round-11-strategy/README.md) repeats them with all coins: the lead disappears. |
| 108 | In the sixth test, the 98 markets have no costs for rolling futures and no dividends for share indices. | Holding is therefore measured too low for indices and wrongly for some raw materials. This favors the warnings, which still did not help. |
| 109 | `trade_signal.py` uses other hours and a simpler forecast for shares than the tests. | With it, the joint model ends at $2.6 million, the leading model at $2.7 million; the largest fall is 38% against 55%. |
| 110 | The seventh test uses only Binance USDT pairs, requiring 252 prior sessions for the basket (551 histories) and 126 test days for the storm test (483 histories). | Coins that never reached Binance or failed within their first year and a half are missing. True losses across all coins are likely deeper. |
| 111 | In the seventh test, fractional target shares (`eval11.py`, `bitcoin11.py`) are restored daily without drift fees; costs apply when target shares change (while the monthly basket rebalances on decision days). | The same simplification holds for the constant-share and shifted benchmarks compared against those fractional rules. |
| 112 | The usual swing of the volatility rule is a median over all past days. For Bitcoin, it still contains the wild early years. | On Bitcoin, the rule never changed its share since 2020 (always 80%). The figure of the textbook therefore shows a livelier version and says so. We did not tune the tested one. |
| 113 | In the seventh test, a delisted coin is marked as sold at its final recorded close (`LAST`), and proceeds move to Treasury bills once the series ends. | Using the final recorded close is a retrospective convention rather than a guaranteed live exit; realized recovery on delistings is often lower. |
| 114 | In the seventh test, Binance coins are timestamped at midnight UTC, whereas Bitcoin, the five earlier coins and US series use the 16:00 New York close (three or four hours earlier), and foreign indices use their own local closes. | The basket combines series marked a few hours apart, so its trades could not all execute at one instant. |
| 115 | In `eval11.py`, suspended quotes freeze signals before the one-day execution lag and before circular rotation; shifts wrap modulo each series' length minus 56 over active listing windows, and `storm11.py` clips 30% single-day jumps in foreign training labels as well as inputs. | One actual 200-day-average coin trade (suspended `KEY` on February 13, 2023), eight closed-session foreign volatility changes, and 561 coin / 5,311 foreign shifted volatility changes lacked a fresh quote, and short histories wrap on separate lengths. None changes any test verdict. |
| 116 | In `bitcoin11.py`, detection $p$-values sample every third circular shift, whereas portfolio protection tests every shift. | Across all shifts, the 30%-in-30-day storm-index detection $p$-value is 0.048 instead of 0.051 and the market alarm 0.0012 instead of 0.0035; all other rounded conclusions match. |
| 117 | In the eighth test, the correction against overfitting was made after the first look at the validation years. | The choice of the candidate depends on it (first the bred network led, then the never-finished one). Both tables are published. The post-1989 rows were already in the input file, but were excluded from training and validation scoring until the single test run. |
| 118 | The eighth test uses industry returns that were calculated later from complete databases. | An investor of the 1930s could not have bought these industries at such low costs. The numbers for growth are too good for early years; the test starts in 1990. |
| 119 | In the eighth test, the coin transfer begins on March 22, 2021, once 20 coins have a year of prices, so only the snapshots of January 2020 and January 2025 are used. | No 2015 snapshot was used, and the network does not learn from coins. Scaling log returns missed three exact 30% falls through rounding (corrected AUC unchanged at 0.53); 1,724 windows ended early at delisting, and the 380-day filter looks ahead for market breadth. |
| 120 | In the eighth test, the last 131 of 1,830 shifts in `test12.py` wrap separately for the shorter regional series. | Restricting the test to the 1,699 strictly common shifts changes the candidate's protection p-value from 0.027 (Holm 0.054) to 0.0012 (Holm 0.0024); its lower growth still fails the main test. |
| 121 | In the eighth test, the never-finished network uses a fixed pre-1960 input scale, sampled 18 to 20 unfinished negative outcomes per run during 1929 to 1943 industry gaps, and included 650 pre-1990 missing-input weeks in its calibration. | These affect early warm-up and calibration, not access to future test outcomes; truncating raw prices in November 1992 reproduced all earlier forecasts without deviation. |
| 122 | In the eighth test, the danger at the six World highs is compared with the pooled US training rate (about 23%), and regional trades run on the US calendar. | The World's own collapse rate is lower (about 14%), two of the six falls (2011 and 2021) took 68 and 77 World sessions to reach −10%, and eight late-2026 MSCI World labels use closes after October 2026. |
| 123 | The bred networks sometimes contain connections that carry nothing. | We do not count them in the paper. The files show them. |
| 124 | In the ninth test, the stopped first runner (`before-fix/run13.py`) computed post-1989 forecasts before writing its unread validation table (`15:33:48 CET`), and three intermediate startup/speed edits of that runner before `15:43:07` were overwritten rather than archived. | No archived test score file existed; the archived stopped runner, all 30 `INPUT-HASHES.txt` entries, and 32 of 35 `HASHES.txt` entries match byte-for-byte, and replacement scoring programs were logged at `15:43:07` before the `15:59:56` forecasts and `16:00`–`16:01` validation/test results. |
| 125 | In the ninth test (`data13.py`), forward-filling the 12 fresh countries onto the US trading grid makes 16,091 of 21,099 windows span 56 to 69 local sessions rather than 63 and puts 555 signals (19 of 580 `EVOLUTION JOINT` trades) on local exchange holidays. | On the 20,543 comparable open local dates with native 63-local-session targets (110 flipped labels), `EVOLUTION JOINT` / `SWING` AUC is `0.648` / `0.659`; the verdict is unchanged, and native local-exchange execution is not claimed. The five inherited Round-12 regions and MSCI World use same-day US structure (interpret at US close). |
| 126 | In the ninth test (`data13.py`), macro lags and scaling differ in detail from the plan text: H.15 daily 3M T-bill starts in 1954 (`+1` US session), monthly H.15/Moody's use `+35` calendar days (`+45` / `+90` for Shiller CPI/rate and earnings/price), early French `RF` uses `+1` session, pre-1976 2Y uses 1Y/3Y midpoint where available, `DAAA`/`DBAA` pair from `1986-01-03` (`10`-row carry limit), short-rate and rate-volatility medians roll over 2,520 sessions while credit and valuation medians expand, and all raw macro series are December 2026 published vintages. | Truncating raw inputs at `1989-12-29` and `2007-10-31` changed `0.0` across `13,756` and `10,010` weekly forecasts per refitted model, proving code causality rather than unrevised initial statistical releases. |
| 127 | In the ninth test (`run13.py`, `nets13.py`), `PLASTIC`'s 13-week replay could draw up to 58 immature labels across early industry gaps. | All 58 immature labels matured by `1944-09-15`, well before the scored 1960–2026 years. |
| 128 | In the ninth test (`eval13.py`, `test13.py`), `0.2` is a trade-change threshold rather than discrete step rounding, and the growth gate checks cumulative mean log growth (`1.796` vs. `1.943` constant share and `2.008` always held). | Annualizing log growth per series also fails (`0.0520` vs. `0.0562`), leaving the negative protection verdict unchanged. |
| 129 | In `eval13.py`, the JSON key `p_fall_primary` stores the all-shifts value `p = 0.0399` (`1,830` shifts), whereas `test13.py` uses `p_fall_common_shifts = 0.0212` (`1,553` shifts common to all 12 series; Holm `0.0425`) for the primary test; detection reports exact point AUC and 2,000 paired bootstraps on 4,000 score bins. | The field name can mislead readers of `test13.json`; `test13.py` applies the planned common-shift test, and all 2,900 fields agree with the independent second program within `2.8×10⁻¹⁴`. |
| 130 | In the ninth test (`test13.py`), the market-peak table evaluates the US Market in 1973 and 1987 and Kenneth French Developed World (not MSCI World) from 1998 onward, using the last weekly forecast on or before each high and comparing against the pooled US training rate (`22.65–24.29%` vs. French World's `13.67%`). | Six of the eight highs reach `−10%` within 63 sessions (`2011` and Nov `2021` lose `7.70%` and `9.96%`). On actual MSCI World peaks, March 2000 gives `1.011x`, January 2022 loses `13.87%` while still silent, and 2011 still misses; report as retrospective peak diagnostics. |
| 131 | In the ninth test (`coins13.py`, `later13.py`), coin transfer scores 283 weeks (`2021-03-22` to `2026-10-30`, `52,588` cases, `389` coins; `2015`/`2020`/`2025` snapshots score `0`/`30,109`/`22,479` cases) on a weekday grid omitting weekends (`1,643` windows end early), log scaling misses 5 of 12 exact 30% ties, no separate macro-stress gate was implemented, and inheriting `later12.py`'s `>=380` eventual-observation filter alters cross-sectional structure under truncation. | Exact decimal-tie AUC is `0.533463` vs. `0.533485` (`SWING` `0.653844`, `p = 0.0050`). This is a zero-retraining US-model transfer check rather than a survivorship-free point-in-time coin screen. |
| 132 | In Round 14 (`calibrate14.py`, `DEVIATIONS.txt`), `0` of `96` pre-cutoff (and `0` of `34` post-cutoff) public miner filings report `power_tariff_usd_per_mwh` or any substitute power-cost field, blocking `PLAN.txt` §3.2; on the `n = 4` scenario tariff presets, the semi-IQR half-width varies `2.74x` across quartile conventions (`8.33%` Type 7 inclusive, `15.59%` Tukey hinges, `22.85%` Type 6 exclusive). | `Miner-only` and `Both` (`[3.00, 3.83, 3.92, 5.33]` USD/MWh half-widths) are strictly exploratory pre-cutoff sensitivity runs rather than an empirical filing calibration. |
| 133 | In Round 14 (`calibrate14.py`, `powsec-core::engine5`), the pre-cutoff zero-intercept ETF flow slopes (`0.036924` creation, `0.016101` redemption, `n = 496` NYSE sessions, `2.2932:1` ratio) vary substantially across specifications (`-29.8%` / `-42.7%` with unconstrained intercepts, `-41.0%` / `-72.6%` on positive-regressor subsets, `-12.1%` / `-23.8%` with a 10-NYSE-session lag, `+10.7%` / `+3.2%` when reconstructing the 30 opening sessions), and `engine5.rs` applies per-NYSE-session slopes on all 365 calendar days. | Calendar-day application scales flow exposure by `1.4455x` over `r2` (`292/202` days/sessions) and `1.2857x` over December (`18/14`), generating systematic upward custody drift under zero BTC drift (`+12,161 BTC` median over 18 holdout days). |
| 134 | In `powsec-core::engine2`, `AvoidedTariffOnly` and `AdditiveCredit` satisfy the envelope theorem to `< 2.7×10⁻¹²` USD/MWh, whereas `StrikeReplacement` (`58.1%` of opening active fleet across Tiers 1 and 2) dispatches over `[K - δ, K + δ]` while billing flat `credit * curtailed` rather than merit-order `(credit + δ u) * curtailed`. | Curtailment revenue is understated by `δ u(1 - u) I` during partial curtailment (up to `$0.75/MWh` installed or `$88,164/day` on Tier 1 and `$0.958/MWh` installed or `$118,726/day` on Tier 2 at `u = 0.5`). |
| 135 | In `powsec-core::engine5`, setting `etf_inflow_return_sensitivity > 0` simultaneously switches temporary price impact from `|v|^{0.65}` (`v2.1.0`) to two-sided square-root `|v|^{0.50}` (`1.41x`–`3.98x` stronger for `|v|` in `[10⁻⁴, 0.1]`), applies symmetric depth contraction `-β |v_base|` on creations, and gives net creations `0%` OTC relief (vs. `45%` for redemptions). | `ETF-only` and `Both` bundle a temporary impact-law and depth-contraction change with the bidirectional custody-law repair. |
| 136 | In `powsec-core::engine5`, `normal_daily_adv_usd` (`$24B`, floored at `$2.88B`) is fixed in USD whereas ETF dollar flow `q_etf_spot_btc * mark` scales linearly with BTC spot price, turning creation feedback supercritical above `$205.7k` (`all_disabled`) and above `$24.7k` at the `$2.88B` depth floor (`all_enabled`). | Although `all_disabled` network collapse drops from `92.19%` to `15.63%`, `all_enabled` paths suffer upper-tail rallies toward `$10M` (`R1` spot RMSE `$39,964 -> $65,563`–`$71,253`) followed by deeper redemption-and-liquidation crashes that collapse `100%` of paths `16–20` days earlier (`$1,276`–`$1,435` terminal median spot vs. `$10,350`). |
| 137 | In Round 14 (`hindcast14.json`), `both-10000` `Table 3` `R8` corporate `gross_mnav` cross-path mean RMSE jumps to `12.0760` (`NW SE(MSE)/MSE = 0.9252`, vs. `0.1147` in `both-1024` and `0.0482` median pinball), and `R3` epoch-duration RMSE compares slightly different matched-epoch counts (`19, 19, 20, 20, 21` of `21` realized epochs) across cells. | The `R8` mean RMSE spike comes from single-step lag where `E_corp` updates at pre-impact `P_exo > $100` before Engine 5 clamps `P_close` to `$100` on hour 23 (single-path `gross_mnav` up to `438,005`); `R3` benchmark RMSE shifts across `64,987`, `69,002`, and `69,871 s` with matched epoch count. |
| 138 | At Round 14 run commit `80f46f5`, `StepConservationAudit.raw_flow_btc_scale` in `powsec-core::orchestrator` computed signed `out5.q_raw_btc.max(summed_eligible)`, which could evaluate to `0.0` or negative values when net ETF creation (`q_etf_spot_btc < 0`) offset basis, corporate, miner, or derivative sales. | Hardened in `powsec-core` `2.2.0-alpha.1` to `libm::fabs(out5.q_raw_btc).max(libm::fabs(summed_eligible)).max(libm::fabs(out5.q_etf_spot_btc))` with unit-test verification; simulated state trajectories are unchanged. |
| 139 | In Round 14 (`holdout14.json` `methods[2]`), prose states that December holdout capacity remained frozen at twice February custody (`2,527,282.9796 BTC`), whereas `holdout.py` line 142 and `holdout/configuration/both.json` set `etf_max_aum_btc = 2,322,312.6738 BTC` (twice December 4 custody). | Maximum simulated custody across all `180,000` `Both` path-days was `1,462,001.38 BTC` (`0` cap hits), so the numerical effect on every trajectory and holdout score is `0.0`. |
| 140 | In the December 7–24, 2026 holdout (`holdout.py`, `holdout14.json`), the partial December 6 reset opens all four February-17 miner cohorts below cutoff at `$46,390.51` / `145.09T` (`100%` `Baseline` and `93%` `Both` hour-1 shutdown), cold-starts trailing return/volatility rings (erasing the `-23.32%` 10-day BTC drop and `107.25%` 14-day realized volatility, a `61%` unmodeled opening depth contraction), mixes Nov 30 8-K and Nov 2 10-Q corporate dates while keeping Feb-17 latent state, scores medians rather than means, uses `L = 3` block bootstrap on `n = 14..18` days, and conditions `first_epoch_duration_seconds` on completion within 18 days. | Cross-path mean scoring flips `spot_usd` from a `$19.77` lead (`$1,624.65` vs. `$1,644.43`, `p = 0.4303`) to a `$10.22` loss (`$1,654.65`), so `Both` loses to persistence on all four channels in mean RMSE; `etf_cumulative_btc` `Both` vs. `Baseline` `p = 0.0452` crosses `0.05` at `L = 1, 2` (`0.0543, 0.0541`); and epoch completion suffers severe differential right-censoring (`25.38%` vs. `84.28%` paths). |
