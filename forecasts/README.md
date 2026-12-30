---
title: "PoW Security Models live forecasts"
document_type: "readme"
status: "current"
version: "0.8.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-30"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models live forecasts

This content area holds forecasts that are published before the outcome is known, the rules for judging them, and the test on past years.

## 1. What we forecast

Table 1 lists the eleven forecasts. None of them says where the price will go. The last three started with version `1.2.0`.

**Table 1.** Forecasts. `Question` names the target, `Model` the method, and `Must beat` the simple rules it is measured against.

| Question | Model | Must beat |
|---|---|---|
| How strongly will the price move tomorrow? | Regression on the swings of the last day, week and month, recent losses and the weekday | Last day; averages of 7 days, 30 days and all days, with and without weekday |
| How strongly over the next seven days? | The same without the weekday | Last day; averages of 7 days, 30 days and all days |
| In which range will tomorrow's closing price lie with 90% probability? | Expected swing times the usual size of past surprises | Range of all past days and of the last 365 days, with and without weekday |
| How likely is tomorrow's close at least 4% above or below today's? | Logistic regression on the expected swing | Past frequency, over all days and over the last 365 days, with and without weekday |
| How likely does the price drop at least 10% below today's close at some point in the next seven days? | Logistic regression on the swings of the last week, month and quarter | Past frequency, over all days and over the last 365 days |
| How much will all users together pay in fees tomorrow? | Regression on the fees of the last day, week and month, the weekday, the number of blocks and recent price swings | Last day; same weekday; averages of 7 and 30 days |
| How much per day over the next seven days? | Regression on the fees of the last day, week and month | Last day; averages of 7 and 30 days |
| How will the next adjustment change mining difficulty? | Pace of the blocks so far, combined with past epochs | No change; known blocks only; pace alone |
| How much bitcoin will be traded for dollars on Coinbase tomorrow? | Regression on the volume of the last day, week and month, the weekday and recent price swings | Last day; same weekday; averages of 7 and 30 days; averages and median of the last 365 days, with and without weekday |
| How much per day over the next seven days? | Regression on the volume of the last day, week and month | Last day; averages of 7 and 30 days; averages and median of the last 365 days |
| How far apart will tomorrow's highest and lowest price be on Bitstamp? | Regression on the spans of the last day, week and month, recent losses and the weekday | Last day; averages and medians of 7 and 30 days; median of all days; 30-day median by weekday; median of the last 365 days, with and without weekday |

For the last three, the file also holds a 90% range. It is the forecast plus the usual errors of all earlier forecasts. The span is given in percent of the lowest price.

## 2. Test on earlier years

We ranked the candidates for the first five forecasts on data from 2023 and 2024 and tested them on July 2016 to December 2022, years that had played no part in the ranking. Table 2 shows the result.

This was the second test of these five. Our first plan asked for a significant gain in two later periods, January 2025 to February 2026 and February to December 2026. The five selected forecasts had lower errors than the simple rules in both, but none was significant in both. Then we changed two things. We wrote a plan for 2016 to 2022 before we loaded those years. And we replaced the selected swing models by another candidate, the regression with recent losses, whose results for 2025 and 2026 we knew. It feeds four of the five forecasts. The two models selected first do about as well on 2016 to 2022 (17.5% and 25.2%).

Three models came later the same day: the two for fees and the one for falls. We chose them on data up to 2018 and tested them on January 2019 to December 22, 2026. For these, both halves of the period had to show a gain.

**Table 2.** Test on later or earlier years. `Gain` is the reduction in error against the best simple rule of the main test, `p` the chance of such a gain if the model were no better than one of the rules, before correction for the number of tests.

| Forecast | Cases | Gain | p |
|---|---:|---:|---:|
| Swing, one day | 2,374 | 17% | 0.0001 |
| Swing, seven days | 2,368 | 25% | 0.002 |
| Range, one day | 2,374 | 4% | 0.02 |
| Move of 4%, one day | 2,374 | 7% | < 0.0001 |
| Next difficulty change | 174 | 20% | 0.003 |
| Fall of 10% within seven days | 2,906 | 5% | 0.0007 |
| Fees, one day | 2,912 | 33% | < 0.0001 |
| Fees, seven days | 2,906 | 18% | < 0.0001 |

The first five remain significant after correction for seven tests, the other three after correction for twelve. A second exchange, Bitstamp, gives the same result for the first five.

A second implementation, first written from the description alone, found gains of similar size for these eight. With the exact formulas, it reproduced all eight results. It then put them under stress: it left out single years, limited the training to four years, and used a different significance test. We added a fourth check: rules that look back only one year. For swings and fees, these are averages over 90 and 365 days; for the three models that passed, they were never the best simple rule. **Three models passed all four checks: the one-day swing and both fee forecasts.** The 4% move fails the last one: against the frequency of the last 365 days, by weekday or weekend, its gain is 6% from 2016 to 2022 but only 0.2% since 2023, because the model learns from all days since 2015 and states too high a risk in calmer years. The other four kept a gain when single years were left out or the training was limited, but not always a significant one. The seven-day swing, the range and the difficulty forecast lose significance without 2017, the range also without several other years. The difficulty forecast is borderline without 2018, and the seven-day swing narrowly misses on Bitstamp without 2020. The 10% fall loses it without 2019, with four years of training and with the other significance test, which the range also misses on Coinbase.

The gains refer to the error measure of each test, which punishes large misses more than small ones. Table 3 shows the average miss in plain units, against the simple rule with the smallest one.

**Table 3.** Average miss in plain units. `Rule` is the simple rule with the smallest average miss, `Model` the forecast. Swings are in percentage points of daily volatility on Coinbase, fees in BTC per day, difficulty in percentage points.

| Forecast | Main test: rule | Main test: model | Since 2023: rule | Since 2023: model |
|---|---:|---:|---:|---:|
| Swing, one day | 1.60 | 1.55 | 0.88 | 0.90 |
| Swing, seven days | 1.47 | 1.45 | 0.68 | 0.84 |
| Fees, one day | 9.4 | 8.0 | 8.7 | 8.3 |
| Fees, seven days | 12.7 | 11.4 | 12.7 | 11.6 |
| Next difficulty change | 3.4 | 2.7 | 2.3 | 2.1 |

So the swing forecasts have shown no gain in percentage points since 2023; for seven days, a plain 30-day average was better. One reason is their level. They forecast the average variance, which a few wild days dominate, and are therefore too high for an ordinary day. With model and rules both aimed at the typical day, the one-day forecast misses by 7% to 8% less than the best rule in both periods; for seven days since 2023, the difference can be chance. We made this comparison after the test. The seven-day fee forecast lost to plain averages in 2025 and 2026, when fees were low: its error was 7% higher than that of the 7-day average and 24% higher than that of the 30-day average.

Over all rounds of our search, we planned about 250 tests. With one correction for all of them, only four of these eight would pass: the one-day swing, the 4% move and both fee forecasts.

Other candidates failed: the price change over 1, 7, 30 and 90 days, with every signal we tried; the direction of the price over 1, 7 and 30 days, with twelve signals; mining power 30 and 90 days ahead; miners' revenue per unit of mining power over 7 and 14 days; fees, price swings and price ranges 30 days ahead; the seven-day price range; a fall of 20% and the largest fall within 30 days; and the difficulty change after the next one. In a fourth round, we compared neural networks, further risk models and data on the world economy with the published models. None of 63 tests found a reliable improvement. One day on Coinbase decided the first run: on April 15, 2017, after almost four hours without a trade, two trades of 0.78 BTC in total were made at $0.06. We replaced that day with the Bitstamp record. With the original day, the swing models have more than twice the error of the best simple rule, and the range fails too; we therefore required a pass on the repaired Coinbase data and on Bitstamp data. A second suspicious record, a Bitstamp high of $15.00 on November 25, 2011, was noticed only after the test of the last three models. With a high of $2.75 instead, their gains change by about 0.1 percentage points or less and all three still pass. The live program keeps the record, because the models stay fixed. The span forecast uses it too; without it, its gains would be lower by 0.1 percentage points or less. Later years agree in direction, but the seven-day swing and the difficulty forecast are not significant there. The [scores of all eleven forecasts](evaluation.json) can be recalculated with `forecast.py evaluate`. The entry `with_one_year_rules` holds the fourth check for the range and the 4% move, and the period `2023-01 to 2026-12` shows the calmer years since 2023 as a whole; it overlaps the two later periods. The corrected p-values, the failed candidates, the first three checks, the fourth for swings and fees, and the tests in the next two paragraphs come from the programs in [research](../research/README.md); its [register](../research/REGISTER.md) lists every test up to December 24, 2026.

**Other cryptocurrencies.** We applied the unchanged models to Ether, Litecoin, XRP, Bitcoin Cash, Ethereum Classic and Stellar. This is one joint test over all coins, not one per coin. Four of eight forecasts passed: both fee forecasts, the range and the 4% move, the last two also against the one-year rules. The 10% fall and the difficulty of Litecoin failed. The two swing forecasts failed because our own cleaning rule had inserted one bad record; with that record corrected they pass, but we made this correction after seeing the result. They fail again if Ether's trades at $0.10 on Coinbase on June 21, 2017 are kept. These trades were real; our rule had replaced that day with the record of a second exchange.

**Added in version `1.2.0`: trading volume and the daily span.** These three come from a later search with 16 tests. We ranked the candidates on the years up to 2019 and tested them on 2020 to 2022 and on 2023 to 2026. No year was new to us, because earlier tests had used the prices of all of them. For both volume forecasts, we publish the candidate that ranked first. For the span, the candidate that ranked first failed: since 2023 it was worse than the best simple rule. We publish the second one, which passed. It resembles our swing model, which we chose knowing these years, so the evidence for it is weaker.

**Table 4.** Volume and span. `Gain` is the reduction in error against the best simple rule of the main test, `One-year rules` the same with rules that look back one year added, and `Range holds` the share of outcomes inside the 90% range. Each cell gives 2020 to 2022, then 2023 to December 22, 2026.

| Forecast | Cases | Gain | One-year rules | Range holds |
|---|---:|---:|---:|---:|
| Volume, one day | 1,095 / 1,451 | 44% / 44% | 44% / 39% | 92% / 85% |
| Volume, seven days | 1,089 / 1,445 | 16% / 18% | 16% / 18% | 94% / 90% |
| Span, one day | 1,095 / 1,451 | 7% / 8% | 7% / 8% | 94% / 92% |

All three remain significant after correction for the 16 tests. A second program found the same gains for volume. For the span, taken there as a plain percentage, it found 10% and 9%. In plain units, the typical miss for tomorrow's volume is 25% instead of 33%. For seven days it is 21% instead of 22%, and since 2023 it is no smaller than that of the 7-day average (23% each); the gain there comes from fewer large misses. The average miss of the span falls from 1.76 to 1.63 percentage points. The test measures the span on a logarithmic scale, which is nearly the same on normal days.

**These forecasts are too high for Saturdays.** Saturdays have become quieter: from 2016 to 2019, the typical volume on a Saturday was 66% of that on a weekday, since 2023 it is 30%; the span fell from 90% to 41%. The models learn from all years and expect too much. On the Saturdays since 2023, the typical volume was only 58% of the forecast, and the typical span 65%. The 90% range held 49% of these Saturdays for volume and 71% for the span. Against the one-year rules, almost no gain is left on these days: 0.3% for volume and 2.5% for the span. We saw this after the models had been chosen and leave them unchanged.

A version of the price range that adapts to calmer years beats all simple rules since 2023, but is not clearly better than the present one. It is not part of the daily forecasts.

## 3. Rules of the live test

1. A forecast is made every day shortly after midnight UTC, with data up to the end of the previous day. The day it describes has then just begun. Models and simple rules use nothing that happened after midnight.
2. A daily forecast counts only if it was made within two hours after its data end. A difficulty forecast counts if it was made before the adjustment.
3. Published files are never changed. They are public from the moment of upload. The dates in the version history come from our own computer; an independent time stamp is still missing. Missing days stay missing and are not filled in later.
4. The models stay fixed. Version `1.0.0` held the first five; version `1.1.0` adds three and leaves the five unchanged; version `1.1.1` only repairs the program for days on which the difficulty is adjusted; version `1.1.2` adds the one-year rules as stricter opponents, before the first daily forecast that counts, and leaves all models unchanged; version `1.2.0` adds volume and the span and leaves the first eight unchanged. The number describes the models: repairs of downloads and of the publishing script do not change it. The commit of each forecast names the state of the program that made it. A changed model would get a new version and start its own test.
5. The main evaluation takes place on June 30, 2027. It uses all forecasts whose outcome is known by the end of June 29, 2027, UTC. The main question is the one-day swing: is its error lower than that of every simple rule? Its average miss in percentage points is reported as well. All other results are reported next to it, good or bad, for the range and the 4% move also against the one-year rules. The three forecasts of version `1.2.0` start with the first file made by that version. They get their own evaluation on the same day, against all their simple rules including the one-year rules, with the share of outcomes inside each range. The main question does not change.
6. Each difficulty adjustment counts once: the errors of its daily forecasts are averaged first.
7. The 90% range for difficulty is too narrow. It contained the actual change in 80% of cases in 2016 to 2022 and in 87% since 2023.
8. The models for falls, volume and the span are refitted every day. In the tests on earlier years they were refitted every seven days. For volume and the span, daily refitting changes the gains by less than 0.1 percentage points.
9. Prices count as Coinbase reports them, including trades at extreme prices. Because a few such trades can decide the swing score, the main evaluation is repeated with Bitstamp prices, and both results are reported.
10. A forecast for seven days is scored only when all seven days are over.
11. If the volume of a day is missing, or if a volume, high or low cannot be right, the file names the missing forecast and the reason under `not_available`. All others still appear. An outcome that cannot be right is not scored. If all prices of a day are missing, no forecast appears, because the first eight need them too.
12. These forecasts are research. They are not investment advice.

The first file dates from December 23, 2026. It was made late in the day, so only its difficulty forecast counts.

**Evaluation note, 2026-12-30.** Rule 5 is unchanged. Table 5 puts its one-day swing question in context. The 188-day periods overlap; there are only about 19 independent periods. Even a model with no advantage over the best simple rule passes Rule 5 in an estimated 21%–24% of such periods.

**Table 5.** Past 188-day periods. `Prices` names the exchange and years. `Lower error` is the share in which the model beat every simple rule. `Also significant` requires lower error and `p < 0.05` against every rule.

| Prices | Lower error | Also significant |
|---|---:|---:|
| Coinbase, 2016–2026 | 79% | 21% |
| Bitstamp, 2016–2026 | 93% | 31% |

On **2027-06-30**, report the following for each exchange, with Coinbase primary and Bitstamp the repeat:

- If any rule ties or beats the model: “The model did not beat every simple rule.”
- If the model beats them all but any comparison has `p ≥ 0.05`: “The model had lower error than every simple rule, but the evidence against at least one rule is inconclusive.”
- If all comparisons also have `p < 0.05`: “The model had significantly lower error than every simple rule in this period.”

Publish that answer as final. On **2029-12-31**, ask once more, using all eligible one-day outcomes known by the end of December 30 UTC: is the error lower with `p < 0.05` against every simple rule? With about 1,100 cases, estimated power is about 80% if the historical advantage persists. This second result cannot revise the first. There is no third date.

### 3.1 Checking the inputs offline

The five files named for December 22–26, 2026 (`forecasts/live/2026-12-22.json` through `forecasts/live/2026-12-26.json`) contain `input_sha256` for the full price, difficulty, block-height and fee histories. Those for December 23–26 also contain `volume_sha256` for the full volume series. We did not archive those series. Providers can revise recent observations, for example when Coin Metrics replaces a provisional fee total calculated from individual blocks. After a revision, downloading the same dates does not recover the original inputs, so the historical hash alone cannot be reproduced. We leave those files unchanged.

Forecasts issued from December 28, 2026, onward keep both hashes and add `input_tail` and `input_tail_sha256`. The first such file covers data through December 27. The archive includes the last 14 days of Coinbase and Bitstamp prices (open, high, low, close), closing block heights and times, daily fees and block counts, Coinbase volume (`null` if unavailable), and the last two difficulty epochs. The program rounds floating-point values to six significant digits before hashing and keeps timestamps in whole seconds.

To check a downloaded file without contacting a provider, pass the parsed JSON to `verify_input_tail` in [forecast.py](../programs/python/forecast.py). It returns `True` if the archived rows match their hash and `False` if they differ or the file predates the archive. This checks only those rows, not the full histories or the accuracy of the providers. Compare the file with its Git commit to see what was published and the recorded commit time. Neither the hash nor the Git timestamp is an independent time stamp.

## 4. Contents

Table 6 maps each entry of this directory to its responsibility.

**Table 6.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [`live`](live/) | One file per forecast, named after the last day of its data |
| [evaluation.json](evaluation.json) | Results for all test periods |
| [scores.json](scores.json) | Mean error of the live forecasts and of the simple rules so far |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |

The program is [forecast.py](../programs/python/forecast.py). Prices come from Coinbase and Bitstamp, volume from Coinbase, block counts and fees from Coin Metrics, and difficulty from mempool.space. Coin Metrics publishes fees some hours after midnight, so the fees of the last day are added up from the blocks at mempool.space. On two days we checked, the two sources differed by 2% and 4%. The error of the newest fee forecast is therefore provisional and can change once. If Coin Metrics is late, the block count and block height of the last day also come from mempool.space. The program stops if that day has fewer than 72 or more than 288 blocks; a smaller gap would go unnoticed. The tests on past data use all series as published today; we did not check when each value first appeared or whether it was revised later.
