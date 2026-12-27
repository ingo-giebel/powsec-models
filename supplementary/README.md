---
title: "PoW Security Models supplementary model catalog"
document_type: "evidence"
status: "current"
version: "0.2.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models supplementary model catalog

This content area lists the simulations, forecasts, trading strategies, and crash alarms that we tested, including the failures. The workbook [model-outcomes-overview.xlsx](model-outcomes-overview.xlsx) holds nine sheets; three CSV files and a JSON manifest repeat its main content as plain text. One program writes all of them from the committed result files of the [research](../research/README.md) and of the simulation in the [paper](../paper/README.md).

## 1. Result

**Of 338 main tests across 23 stages, 25 met the rule of their plan (7.40%).** Table 1 splits them by domain. A pass is no proof of skill: for the trading strategies all years were known, the single December 2026 holdout pass in Round 14 (`spot_usd` RMSE `0.988x`, `p = 0.4303`) is statistically indistinguishable from noise, and no correction covers all rounds together.

**Table 1.** Main tests by domain. `Stages` gives the codes used in the workbook, `Rows` the rows of the master sheet, `Main tests` the tests that the plans name as such, and `Passed` those that met the rule of their plan.

| Domain | Stages | Rows | Main tests | Passed | What passed |
|---|---|---:|---:|---:|---|
| Coupled simulation | `S01`, `S17` | 338 | 16 | 2 | Futures basis in `S01`; December holdout spot price in `S17` (`0.988x`, `p = 0.4303`, indistinguishable from noise) |
| Forecasts | `S02`–`S07` | 1,132 | 240 | 18 | Difficulty, price risk, fees, trading volume, daily span; never the size or direction of the price |
| Trading strategies | `S08`–`S14` | 669 | 36 | 5 | Four models against random strategies; the joint model against the leading model |
| Crash alarms for shares | `S15`–`S16` | 306 | 4 | 0 | None |
| Neural and decision studies | `S18`–`S23` | 42 | 42 | 0 | None |
| **Total** | `S01`–`S23` | **2,487** | **338** | **25** | |

**The 2,487 rows are not 2,487 independent models.** They also hold 231 settings of one strategy grid, repeated runs with other random seeds, diagnostic hindcasts, benchmarks, controls, follow-up checks, and shares of single simulation parts. Use the column `role_or_kind` to select the main tests.

## 2. What to know before you use the files

- **New studies (`S18`–`S23`):** Round 16 includes a failed shuffled-training control; its primary tests remain in the denominator, not as evidence of predictive skill. Round 17 neural timing probabilities compare a strategy to its own shifted positions, not to the return of holding. Rounds 18–20 (`S21`–`S23`) add 6 multi-horizon allocation tests (`0/6`), 7 self-organizing network gates (`0/7` both registered and after post-hoc correction, with two Bitcoin timing sub-criteria failing on cross-market non-transfer), and 9 coupled cyclic dual-NN seed-level tests (`0/9`, `Holm p = 0.7896–1.0000`). The 42 decisions in sheet 09 do not repeat sensitivity runs or count the 42 guide panels as extra tests.

- **How we count.** `PASSED` means that a row met the rule of its own plan. In the first comparison, one of 37 entries is a price band without a formal test. In round 1, the table counts first runs only; after one faulty day was replaced, six of seven claims passed. In rounds 4 and 5, only a gain over the published models that survives one correction over the round counts.
- **Failure categories are a reading aid.** The program assigns them by fixed rules to help with sorting. They are no test results, and many failures have more than one cause.
- **The joint model passed its criterion, but this proves little.** It was better than the leading model in nine of nine training runs, as the plan required. The gain comes almost entirely from 2021, is not significant against shifted calls (`p = 0.125`), and the rule beat holding on only 26 of 98 other markets.
- **Not included:** sensitivity runs with other costs, dates, delays, and settings of a strategy already listed; the variants of strategy test 1 with market value against purchase value ([mvrv.json](../research/round-5-strategy/mvrv.json)); and the rules of strategy test 3 on XRP, Bitcoin Cash, and Stellar ([newcoins.txt](../research/round-7-strategy/newcoins.txt)). Their results stand in the directories of the tests.
- **Empty cells mean that the source holds no value.** Round 2, for example, reports gains by period only; they stand in `secondary_metrics`.
- **Units differ between rows.** Read `model_metric_value` together with `primary_metric_name`. The sheet `08_Column_Dictionary` defines all columns.

## 3. Sheets and failure categories

Table 2 describes the sheets of the workbook.

**Table 2.** Sheets of `model-outcomes-overview.xlsx`. `Rows` excludes the header.

| Sheet | Rows | Columns | Content |
|---|---:|---:|---|
| `01_Executive_Summary` | 24 | 13 | One row per stage (`S01`–`S23`) with main tests, passes, and result, and a total |
| `02_All_Models_Master` | 2,487 | 28 | All rows of sheets 03 to 06 and 09 with the same columns |
| `03_Coupled_Simulations` | 338 | 41 | Simulation against simple rules, 13 post-mortem versions with their seeds, Shapley values, and Round 14 repairs plus December holdout |
| `04_Forecast_Tests_R0_R5` | 1,132 | 43 | Every entry of the forecast [register](../research/REGISTER.md) |
| `05_Trading_Strategies_T1_T7` | 669 | 32 | Strategy tests 1 to 7 ([overview](../research/STRATEGIES.md) of the first three) |
| `06_Structural_Crash_Nets_T8_T9` | 306 | 32 | Strategy tests 8 and 9 on shares, with transfer to coins |
| `07_Failure_Taxonomy` | 9 | 9 | Failure categories with an example before and after the decisive check |
| `08_Column_Dictionary` | 231 | 5 | Type, unit, and meaning of every column |
| `09_Network_Tests_R15_R20` | 42 | 28 | Primary decisions across Rounds 15–20 (4 self-modification, 7 time-delay, 9 policy, 6 multi-horizon, 7 self-organizing, and 9 coupled cyclic dual-NN tests) |

Table 3 lists the failure categories.

**Table 3.** Failure categories. `Rows` counts the rows of the master sheet with this category; the other 1,159 rows have the category `NONE`.

| Code | Category | Rows | Meaning |
|---|---|---:|---|
| `FT-01` | `STRUCTURAL_ONE_SIDED_CASCADE_FEEDBACK` | 153 | Withdrawals, liquidity evaporation, and forced sales feed on price swings in the simulation |
| `FT-02` | `MARTINGALE_PRICE_AND_DIRECTION_NOISE` | 119 | The size or direction of the price could not be forecast |
| `FT-03` | `MULTIPLE_TESTING_AND_HOLM_ATTRITION` | 258 | Good by chance among many tries, or not significant after correction |
| `FT-04` | `OVERPARAMETERIZED_NEURAL_AND_MACRO_DILUTION` | 301 | Larger networks or more inputs did not beat simpler models |
| `FT-05` | `LOOKAHEAD_AND_CALENDAR_CYCLE_LEAKAGE` | 195 | Used unknown dates, failed a shuffled control, or did no better than a calendar rule |
| `FT-06` | `REGIME_CONCENTRATION_AND_CROSS_MARKET_NONTRANSFER` | 188 | The gain does not carry over to other periods, coins, or markets |
| `FT-07` | `SURVIVORSHIP_AND_DELISTING_SELECTION_BIAS` | 29 | Tested on coins known to have survived |
| `FT-08` | `REACTIVE_LATE_CRASH_DETECTION_AT_MARKET_PEAKS` | 36 | The alarm rises only after the fall has begun |
| `FT-09` | `ECONOMIC_FRICTION_AND_EXECUTION_DELAY_EROSION` | 49 | Costs or late trades consume the gain |

## 4. Build and check

The program needs Python 3.14 and the package `openpyxl`. Run it from the repository root; with `--verify`, it builds everything in memory, compares each file byte for byte, and ends with an error if one differs:

```sh
python3 supplementary/build_supplementary.py
python3 supplementary/build_supplementary.py --verify
```

The dates inside the workbook are fixed, so repeated builds give the same bytes. We built the files with Python 3.14.11, `openpyxl` 3.1.5 and `zlib` 1.2.12; another version of these can compress the same content differently, so that only the workbook differs. The [manifest](supplementary-manifest.json) holds the row counts and SHA-256 hashes across all 23 stages (`S01` through `S23`).

## 5. Contents

Table 4 maps each entry of this directory to its responsibility.

**Table 4.** Directory contents. `Entry` links the file, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
| [all-models-master.csv](all-models-master.csv) | Sheet `02_All_Models_Master` as UTF-8 text |
| [build_supplementary.py](build_supplementary.py) | Program that writes and checks all files |
| [executive-summary.csv](executive-summary.csv) | Sheet `01_Executive_Summary` as UTF-8 text |
| [failure-taxonomy.csv](failure-taxonomy.csv) | Sheet `07_Failure_Taxonomy` as UTF-8 text |
| [model-outcomes-overview.xlsx](model-outcomes-overview.xlsx) | Workbook with all nine sheets |
| [supplementary-manifest.json](supplementary-manifest.json) | Row counts, counts of verdicts and categories, sizes, and SHA-256 hashes |
