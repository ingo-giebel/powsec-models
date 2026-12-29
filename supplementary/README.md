---
title: "PoW Security Models supplementary model catalog"
document_type: "evidence"
status: "current"
version: "0.3.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models supplementary model catalog

This content area lists the simulations, forecasts, trading strategies, and crash alarms that we tested, including the failures. The workbook [model-outcomes-overview.xlsx](model-outcomes-overview.xlsx) holds nine sheets; three CSV files and a JSON manifest repeat its main content as plain text. One program writes all of them from the committed result files of the [research](../research/README.md) and of the simulation in the [paper](../paper/README.md).

## 1. Result

**Of 338 main tests planned before the run across 23 stages, 25 met the catalog rule (7.40%).** Plans were written before each run. None was deposited in an external public registry, and only our own records show the order. For four plans with main tests we have no record that a hash existed before the run: the first comparison (37 main tests), the development part of Round 1 (12), Round 18 (6), and Round 20 (9), together 64 of 338. [Table 1 of the research plans](../research/PLANS.md) lists the times and their limits. The simple rules for the 12 comparisons in `S01` were fixed after the first forecast. Table 1 splits the 338 catalog main tests by domain, and Table 2 gives the exact count derived by `build_supplementary.py` under all four counting rules (`rule_origin` and `plan_reference` in `02_All_Models_Master`). A pass is no proof of skill: for the trading strategies all years were known, the single December 2026 holdout pass in Round 14 (`spot_usd` RMSE `0.988x`, `p = 0.4303`) is statistically indistinguishable from noise, and no correction covers all rounds together.

**Table 1.** Main tests by domain. `Stages` gives the codes used in the workbook, `Rows` the rows of the master sheet, `Main tests` the tests counted in the catalog baseline, and `Passed` those that met the catalog rule.

| Domain | Stages | Rows | Main tests | Passed | What passed |
|---|---|---:|---:|---:|---|
| Coupled simulation | `S01`, `S17` | 338 | 16 | 2 | Futures basis in `S01` (post-hoc simple-rule benchmark); December holdout spot price in `S17` (`0.988x`, `p = 0.4303`, indistinguishable from noise) |
| Forecasts | `S02`–`S07` | 1,132 | 240 | 18 | Difficulty, price risk, fees, trading volume, daily span; never the size or direction of the price |
| Trading strategies | `S08`–`S14` | 669 | 36 | 5 | Four models against uniform random strategies in `S12` (one under matched asset shares); the joint model against the leading model in `S13` |
| Crash alarms for shares | `S15`–`S16` | 306 | 4 | 0 | None |
| Neural and decision studies | `S18`–`S23` | 42 | 42 | 0 | None |
| **Total** | `S01`–`S23` | **2,487** | **338** | **25** | |

**Table 2.** Main-test pass counts under alternative counting rules derived by `build_supplementary.py`. `Rule` names the counting variant, `Passed / Main tests` gives the exact ratio, `Rate` gives the percentage, and `Difference from catalog baseline` explains what changes.

| Rule | Passed / Main tests | Rate | Difference from catalog baseline |
|---|---:|---:|---|
| Catalog baseline (`S01`–`S23`) | `25 / 338` | `7.40%` | Includes `S01` scorecard benchmarks, `S07` round-wide Holm-30 gate, and `S12` uniform random-strategy null |
| Excluding post-hoc `S01` benchmarks | `24 / 326` | `7.36%` | Drops the 12 `S01` comparisons whose simple-rule benchmarks were codified after the February 2026 forecast (`1` pass) |
| Dual-null `S12` (Round 9) | `22 / 338` | `6.51%` | Requires `S12` strategies to pass Holm correction against both uniform random strategies and circular shifted calls (`1` pass instead of `4`; under empirical asset-share matching only boosted trees passes the random null) |
| Original within-family `S07` (Forecast Round 5) | `26 / 338` | `7.69%` | Restores `C3` (`T1099`, within-family `Holm p = 0.025` over 12 tests) before the stricter round-wide 30-test filter (`0.063`) |

**The 2,487 rows are not 2,487 independent models.** They also hold 231 settings of one strategy grid, repeated runs with other random seeds, diagnostic hindcasts, benchmarks, controls, follow-up checks, and shares of single simulation parts. Use the column `role_or_kind` to select the main tests.

## 2. What to know before you use the files

- **New studies (`S18`–`S23`):** Round 16 includes a failed shuffled-training control; its primary tests remain in the denominator, not as evidence of predictive skill. Round 17 neural timing probabilities compare a strategy to its own shifted positions, not to the return of holding. Rounds 18–20 (`S21`–`S23`) add 6 multi-horizon allocation tests (`0/6`), 7 self-organizing network gates (`0/7` both planned before the run and after post-hoc correction, with two Bitcoin timing sub-criteria failing on cross-market non-transfer), and 9 coupled cyclic dual-NN seed-level tests (`0/9`, `Holm p = 0.7896–1.0000`). The 42 decisions in sheet 09 do not repeat sensitivity runs or count the 42 guide panels as extra tests.

- **How we count and audit controls.** `PASSED` means that a row met its governing rule (`rule_origin = plan` or `catalog`, with `plan_reference` naming the verified `PLAN.txt` or scorecard contract). In the first comparison, one of 37 entries is a price band without a formal test. In round 1, the table counts first runs only; after one faulty day was replaced, six of seven claims passed. In rounds 4 and 5, `raw_p_value`, `holm_corrected_p_value`, and `family_size_m` (`63` and `30`) in the master sheet pair the identical round-wide comparison against both simple rules and the published models. The column `matched_mechanism_control` distinguishes matched static-topology twins (`S22` Round 19, 7 twins) and mechanism ablations (`S23` Round 20) from rule or statistical baselines (`S15`, `S18`, `S20`).
- **Failure categories are a reading aid.** The program assigns them by fixed rules to help with sorting. They are no test results, and many failures have more than one cause.
- **The joint model passed its criterion, but this proves little.** It was better than the leading model in nine of nine training runs, as the plan required. The gain comes almost entirely from 2021, is not significant against shifted calls (`p = 0.125`), and the rule beat holding on only 26 of 98 other markets.
- **Not included:** sensitivity runs with other costs, dates, delays, and settings of a strategy already listed; the variants of strategy test 1 with market value against purchase value ([mvrv.json](../research/round-5-strategy/mvrv.json)); and the rules of strategy test 3 on XRP, Bitcoin Cash, and Stellar ([newcoins.txt](../research/round-7-strategy/newcoins.txt)). Their results stand in the directories of the tests.
- **Empty cells mean that the source holds no value.** Round 2, for example, reports gains by period only; they stand in `secondary_metrics`.
- **Units differ between rows.** Read `model_metric_value` together with `primary_metric_name`. The sheet `08_Column_Dictionary` defines all columns.

## 3. Sheets and failure categories

Table 3 describes the sheets of the workbook.

**Table 3.** Sheets of `model-outcomes-overview.xlsx`. `Rows` excludes the header.

| Sheet | Rows | Columns | Content |
|---|---:|---:|---|
| `01_Executive_Summary` | 24 | 13 | One row per stage (`S01`–`S23`) with main tests, passes, and result, and a total |
| `02_All_Models_Master` | 2,487 | 31 | All rows of sheets 03 to 06 and 09 with the same columns (including `rule_origin`, `plan_reference`, and `matched_mechanism_control`) |
| `03_Coupled_Simulations` | 338 | 41 | Simulation against simple rules, 13 post-mortem versions with their seeds, Shapley values, and Round 14 repairs plus December holdout |
| `04_Forecast_Tests_R0_R5` | 1,132 | 43 | Every entry of the forecast [register](../research/REGISTER.md) |
| `05_Trading_Strategies_T1_T7` | 669 | 32 | Strategy tests 1 to 7 ([overview](../research/STRATEGIES.md) of the first three) |
| `06_Structural_Crash_Nets_T8_T9` | 306 | 32 | Strategy tests 8 and 9 on shares, with transfer to coins |
| `07_Failure_Taxonomy` | 9 | 9 | Failure categories with an example before and after the decisive check |
| `08_Column_Dictionary` | 237 | 5 | Type, unit, and meaning of every column |
| `09_Network_Tests_R15_R20` | 42 | 31 | Primary decisions across Rounds 15–20 (4 self-modification, 7 time-delay, 9 policy, 6 multi-horizon, 7 self-organizing, and 9 coupled cyclic dual-NN tests) |

Table 4 lists the failure categories.

**Table 4.** Failure categories. `Rows` counts the rows of the master sheet with this category; the other 1,159 rows have the category `NONE`.

| Code | Category | Rows | Meaning |
|---|---|---:|---|
| `FT-01` | `STRUCTURAL_ONE_SIDED_CASCADE_FEEDBACK` | 153 | Withdrawals, liquidity evaporation, and forced sales feed on price swings in the simulation |
| `FT-02` | `MARTINGALE_PRICE_AND_DIRECTION_NOISE` | 119 | The size or direction of the price could not be forecast |
| `FT-03` | `MULTIPLE_TESTING_AND_HOLM_ATTRITION` | 245 | Good by chance among many tries, or not significant after correction |
| `FT-04` | `OVERPARAMETERIZED_NEURAL_AND_MACRO_DILUTION` | 314 | Larger networks or more inputs did not beat simpler models |
| `FT-05` | `LOOKAHEAD_AND_CALENDAR_CYCLE_LEAKAGE` | 195 | Used unknown dates, failed a shuffled control, or did no better than a calendar rule |
| `FT-06` | `REGIME_CONCENTRATION_AND_CROSS_MARKET_NONTRANSFER` | 188 | The gain does not carry over to other periods, coins, or markets |
| `FT-07` | `SURVIVORSHIP_AND_DELISTING_SELECTION_BIAS` | 29 | Tested on coins known to have survived |
| `FT-08` | `REACTIVE_LATE_CRASH_DETECTION_AT_MARKET_PEAKS` | 36 | The alarm rises only after the fall has begun |
| `FT-09` | `ECONOMIC_FRICTION_AND_EXECUTION_DELAY_EROSION` | 49 | Costs or late trades consume the gain |

## 4. Build and check

The program needs Python 3.14.11 and the pure-Python packages pinned with SHA-256 digests in [requirements.lock](requirements.lock) (`openpyxl==3.1.5` and `et-xmlfile==2.0.0`). Standard-library `xml.etree.ElementTree` serialization is forced (`OPENPYXL_LXML=False`), so the generated `.xlsx` bytes and SHA-256 digest are identical whether or not `lxml` is installed on the host. To reproduce and verify all five artifacts byte for byte in a clean virtual environment from the repository root:

```sh
uv venv --python 3.14.11 scratch/supp-venv
uv pip install --python scratch/supp-venv/bin/python --require-hashes -r supplementary/requirements.lock
scratch/supp-venv/bin/python -B supplementary/build_supplementary.py --test
scratch/supp-venv/bin/python -B supplementary/build_supplementary.py --verify
```

The dates and ZIP headers inside the workbook are fixed (`2026-12-25T00:00:00Z`), so repeated builds give the same bytes (`zlib` 1.2.12 on Python 3.14.11). The [manifest](supplementary-manifest.json) holds the row counts, four-rule pass breakdown, governance counts, and SHA-256 hashes across all 23 stages (`S01` through `S23`).

## 5. Contents

Table 5 maps each entry of this directory to its responsibility.

**Table 5.** Directory contents. `Entry` links the file, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
| [all-models-master.csv](all-models-master.csv) | Sheet `02_All_Models_Master` as UTF-8 text |
| [build_supplementary.py](build_supplementary.py) | Program that writes, tests, and checks all files |
| [executive-summary.csv](executive-summary.csv) | Sheet `01_Executive_Summary` as UTF-8 text |
| [failure-taxonomy.csv](failure-taxonomy.csv) | Sheet `07_Failure_Taxonomy` as UTF-8 text |
| [model-outcomes-overview.xlsx](model-outcomes-overview.xlsx) | Workbook with all nine sheets (stdlib `xml.etree.ElementTree` serializer) |
| [requirements.lock](requirements.lock) | Hash-pinned `openpyxl==3.1.5` and `et-xmlfile==2.0.0` dependency lock file |
| [supplementary-manifest.json](supplementary-manifest.json) | Row counts, four-rule pass counts, counts of verdicts and categories, sizes, and SHA-256 hashes |
