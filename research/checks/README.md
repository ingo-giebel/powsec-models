---
title: "PoW Security Models checks of the forecast research"
document_type: "readme"
status: "current"
version: "0.13.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-30"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models checks of the forecast research

This directory holds programs that try to refute the results: second implementations, stress tests and audits. It covers the forecast research and also three questions about the large simulation of the paper: its warning signals, the cause of its collapse, and the size of one forced sale. All programs were written after the results they check. Start them through `run.py`, as [the research README](../README.md) shows: they expect their original folders and stop with an error elsewhere.

Program for the stored independent checks: `powsec-cli` `2.2.0-alpha.1`.

## 1. What they found

**First comparison.** A second program, written from the plan alone, reached the same verdicts. The comparison program then traced every difference to a choice that the plan had left open.

**Rounds 1 and 2.** A second program was first written from the description alone (`rebuild.py`) and found gains of similar size. With the exact formulas (`reconciled.py`) it reproduced all eight results. It then left out single years, limited the training to four years, used a block bootstrap and replaced later data by nonsense. The swings for one day, the 4% move and both fee forecasts passed all of these checks; the other four did not.

**One-year rules.** Against rules that look back only one year, the 4% move has had no gain since 2023.

**Price record of 2011.** Round 2 was repeated with a suspicious record of November 25, 2011 corrected. No verdict changed. The program is that of round 2; `run.py` changes the one record.

**Round 3, second program.** It was written from the plans and confirmed the results on volume, span, range, 4% move, fees and the closest miss of the direction tests. It also compared the adaptive range with the present one on four further coins.

**Round 3, audit.** The audit reproduced all 75 corrected p-values, the bands over the horizons and the calibration, and put volume and span through stress tests. It changed no verdict.

**Further one-year rules.** The 10% fall also beats the frequency of the last 365 days, over all years since 2019 (+5.4%) and since 2023 (+3.1%).

**Plain units.** Two programs measured the average miss instead of the error score. For swings, the gain is small from 2016 to 2022. Since 2023 there is none for one day, and for seven days a plain 30-day average is better. The programs also counted the tests of the first comparison and of rounds 1 to 3 and tried one correction over all of them.

**Simple blend for the difficulty.** A plain blend of two simple rules is about as good as the published difficulty model: 2.88 against 2.71 points of average miss from 2016 to 2022 (p = 0.58) and 2.04 against 2.13 since 2023 (p = 0.18). We tried it after the test.

**Round 4, second program.** It rebuilt targets, published forecasts, rules, scores and tests from the raw files. It repeated the scores of all networks and risk models and 13 of the 40 tests of economic data. All verdicts are the same. It did not train networks. It also corrected all 63 tests together (`check_all.py`) and found, after the results, that on Bitcoin a linear correction does as well as the networks for the typical day (`explore_median.py`, `explore_median2.py`). The [follow-up on other coins](../round-4-coins/README.md) then failed.

**Round 4, audit.** The audit trained two of the networks with its own code and rebuilt several risk models and economic signals. The numbers differ a little, because training starts at random and some details are its own; no verdict changed. Three first attempts that stopped with a program error are not included.

**Round 4, review.** A later review rebuilt the follow-up on other coins from its plan (`alignment.py`), then with the same conventions as the first program (`match.py`), and reached the same two failures. It also compared the paper's data file with the results (`figures.py`, `validate.py`). It found that corrected p-values had been computed from rounded ones and that two kinds of fits had been measured against different guesses. The paper was corrected; the output shows the state before.

**Round 5, second program.** For the networks (`check_neural.py`), it rebuilt outcomes, opponents and mixtures from the raw prices and the stored forecasts. All 24 gains and verdicts are the same. It also found that a reported gain from the index of option traders came from comparing different training years (`check_neural3.py`). For the value of a better forecast (`check_value.py` to `check_value4.py`), it confirmed the four failures and all 30 thresholds. It added two results: a plain 30-day average earned more than the published forecast, and shorter holding periods need higher hit rates (`hurdle_by_horizon.py`).

**Strategy tests, audit.** The [audit](strategy-audit/README.md) rebuilt prices, trades and money of the three strategy tests from the raw files. The arithmetic was right, but the models with the halving had used the date of the next one.

**Strategy tests, correction.** The [correction](strategy-correction/README.md) trains these models again without that date. The lead over holding Bitcoin gets smaller, but remains. Most of it comes from two falls.

**Strategy tests, daily calls.** A [second program](round-8-second-program/README.md) recalculated end values, daily calls and p-values of eight strategies from the stored forecasts and prices. All numbers agree.

**Strategy tests, value of the calls.** A [second program](round-9-second-program/README.md) recalculated the fifth test and reviewed its code. End values agree; errors in three measures were corrected before publication. A standalone follow-up audit ([share-matched-null.py](share-matched-null.py)) compares the uniform (`1/3, 1/3, 1/3`) random-strategy null against a reversible Markov null matching each strategy's empirical `BTC / MSCI / T-bill` holding shares and switch frequency: of the four Round 9 strategies passing Holm correction under uniform shares, only boosted trees (`Holm p = 0.0306`, plus the Round 10 joint model at `0.0189`) also passes under matched shares, whereas a constant Bitcoin position fails (`p = 1.0000`).

**Strategy tests, joint model.** A [second program](round-10-second-program/README.md) recalculated the sixth test and reviewed its code. All values of the joint model agree; errors in the tests on other markets and coins were corrected before publication.

**Strategy tests, alarms without a rhythm.** A [second program](round-11-second-program/README.md) recalculated the seventh test and reviewed its code.

**Strategy tests, networks that rebuild themselves.** A [second program](round-12-second-program/README.md) recalculated the eighth test and reviewed its code.

**Strategy tests, exogenous macro-credit networks.** A [second program](round-13-second-program/README.md) ran a blind native-calendar sensitivity check before opening production code, reproduced all 2,900 score fields of the ninth test within `2.8×10⁻¹⁴`, verified zero deviation under raw truncation, and documented six calendar, lag, peak, coin, and audit-trail limitations.

**Simulation, warning signals.** A second program first used only the text of the paper (`recount-stage-text.py`) and did not reach the numbers of the combined signal, because the text left out some rules. After reading the source, it reproduced all 15 rows of the table (`recount.py`). The paper now states these rules.

**Simulation, cause of the collapse.** The simulation was run again with single parts switched off. Two kinds of sales cause the collapse together: withdrawals from funds and forced sales by leveraged traders. This explains the simulation, not the market. The program `channels.py` writes the settings, `no-stock-returns.patch` changes the simulation program for one variant, and `analyze.py`, `ch_table.py` and `bench.py` make the tables. They expect a copy of this repository as working directory and the output of `powsec-cli backtest`, so `run.py` does not repeat them.

**Simulation, one forced sale.** After a sudden fall of 13.1%, the rule for leveraged traders sells about 145,000 BTC within one hour. This lowers the simulated price by 64% within the hour; 52% is the lasting part (`impact_example.py`).

**Simulation, Round 14 repair and December holdout.** A standalone [second program](round-14-second-program/README.md) (`recalc14.py`) independently verified all 149 workspace hashes, pre-cutoff calibration and temporal isolation, closed-form Engine 2 and Engine 5 equations, all 75 (`5 x 15`) diagnostic `r2` hindcast metrics, and all 27 observation files, 4 channel RMSEs, and 6 circular block-bootstrap `p`-values of the December 7–24, 2026 holdout (`0.0` maximum discrepancy), while documenting nine structural and contract limitations.

**Round 15, networks that change while learning.** A standalone [second program](round-15-second-program/README.md) (`recalc15.py`) independently verified all 15 seals, all 10 raw input digests, full 27-feature equity and crypto tensors, validation lock (`MODULAR_SPLIT`), 1990–2026 equity and 2020–2026 crypto scores, causal controls, and plasticity diagnostics with `0.0` maximum discrepancy, confirming `0/4` primary passes and recording ten post-run findings.

**Round 16, time-delay networks and future windows.** A standalone [second program](round-16-second-program/README.md) (`recalc16.py`) independently verified all 15 seals, the archived pre-lock validation script, the raw daily Bitcoin panel rebuild, and 1,923 table, Holm-Bonferroni, transfer, and shuffled-control assertions with `0` failed checks (`4.3e-11` exact-identity max discrepancy), confirming `0/7` primary passes, `all_controls_passed = False`, and fourteen counter-read findings ([AMENDMENT_PROPOSAL.txt](round-16-second-program/AMENDMENT_PROPOSAL.txt)).

**Round 17, Buy/Sell/Hold rules and direct neural policies.** A standalone [second program](round-17-second-program/README.md) (`recalc17.py`) independently verified all 16 latest seals and 5 pre-cleanup seals, replayed all 219 validation rule configurations and 16 full strategy fill ledgers within `<= $1.77e-8` terminal wealth, regenerated 220,000 random switch paths and 76 Holm adjustments (`0.0` error), confirmed `0/9` primary passes, and documented thirteen precision findings.

**Round 18, multi-horizon neural forecasting and allocation.** A standalone [second program](round-18-second-program/README.md) (`recalc18.py`) independently verified all 12 study seals, rebuilt the Tier 2 channels, annual folds, 9 neural ensembles, Ridge models, and 6 benchmarks from raw cache, replayed 204 delay paths and 68 fee scenarios, passed all 4,553 numerical comparisons within `<= 7.34e-12` bps (and exact probability match across all 6 tests), confirmed `0/6` primary passes, and documented the `3,765` vs. `3,766` 5-minute bar proxy denominator and `T5` paired-shift sensitivity (`p_raw = 0.180655`, `p_Holm = 0.677858`).

**Round 19, self-organizing and self-modifying networks.** A standalone [second program](round-19-second-program/README.md) (`recalc19.py`) independently verified all 16 study seals, refit Kohonen, its frozen-prototype twin, and annual Ridge, replayed every primary, corrected, delay, and fee-stress ledger within `< $3.4e-8` terminal error, verified exact timing/trader/paired bootstrap p-values (`0/7` primary passes both registered and corrected, all seven static-twin 95% CIs including zero), proved `0.0` primary prefix change under both `2019-12-31` and `2022-12-30` truncation/shock tests while documenting external-panel trailing stale-row sensitivity (`CVC`, `FTT`), non-inert KSOM conscience (`53,282` winner changes), and `MORPHACT` minimum density (`0.998214`).

**Round 20, safe-Rust coupled cyclic dual-NN policies.** A standalone [second program](round-20-second-program/README.md) (`recalc20.py`) independently verified all 9 study seals, 18 raw input digests, 7 rebuilt panel digests, and 63 complete Rust output digests across 103,761 test records (`<= $2.57e-8` daily wealth discrepancy), confirmed `0/9` primary passes (`Holm p = 0.7896–1.0000`) and `0.0` USD prefix delta under both `2021-12-31` and `2022-12-30` truncation/corruption tests, verified normalized-ReLU adjoint derivatives (`<= 2.35e-10`), and documented auxiliary/volume availability (`496/1,258` complete-volume windows), internal OOF fold-spanning Bellman Q starts, `LossOnly` daily update queueing against the `0.004` cost hurdle, hidden-only `row_l1_contraction`, and `4`-vector + `8E` adjoint allocation accounting.

## 2. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [first-comparison](first-comparison) | Second program (`rebuild.py`), its result and the comparison with the first (`compare.py`) |
| [rounds-1-and-2](rounds-1-and-2) | Second program in two versions, stress tests (`family.py`, `refine.py`), look-ahead test of the public program (`public_check.py`) and their output |
| [one-year-rules](one-year-rules) | Published models against rules that look back 90 days or one year, also for the 10% fall |
| [price-record-2011](price-record-2011) | Result of round 2 with one price record corrected |
| [round-3-second-program](round-3-second-program) | Second program for round 3 (`rebuild.py`), for the price trend (`direction.py`) and for the difficulty gain in hindsight (`difficulty.py`) |
| [round-3-audit](round-3-audit) | Audit programs for corrections, direction, risk levels, bands, repaired records and stress tests, with their output |
| [round-4-second-program](round-4-second-program) | Second program for each part of round 4, one correction over all 63 tests, and the linear correction found afterward |
| [round-4-audit](round-4-audit) | Audit programs for networks, typical day, risk models, economic data and corrections, and the later review of the follow-up and of the paper's data file, with their output |
| [round-5-second-program](round-5-second-program) | Second program for the networks and for the value of a better forecast, with its output |
| [round-8-second-program](round-8-second-program/README.md) | Second program for the daily calls of the strategies |
| [round-9-second-program](round-9-second-program/README.md) | Second program for the value of the calls, and code review |
| [share-matched-null.py](share-matched-null.py) | Standalone comparison of uniform vs. empirical asset-share-matched random-strategy nulls for Round 9 (and Round 10 Joint) |
| [round-10-second-program](round-10-second-program/README.md) | Second program for the joint model, and code review |
| [round-11-second-program](round-11-second-program/README.md) | Second program for alarms without a rhythm, and code review |
| [round-12-second-program](round-12-second-program/README.md) | Second program for networks that rebuild themselves, and code review |
| [round-13-second-program](round-13-second-program/README.md) | Second program for exogenous macro-credit networks, blind native-calendar check, and code review |
| [round-14-second-program](round-14-second-program/README.md) | Second program for Round 14 coupled simulation repair, December 2026 holdout, and closed-form subsystem counter-read |
| [round-15-second-program](round-15-second-program/README.md) | Second program for Round 15 self-modifying neural networks, 27-feature tensor rebuild, and code review |
| [round-16-second-program](round-16-second-program/README.md) | Second program for Round 16 time-delay networks, raw daily Bitcoin rebuild, shuffled-control audit, and amendment proposal |
| [round-17-second-program](round-17-second-program/README.md) | Second program for Round 17 Buy/Sell/Hold rules and direct neural policies, raw fill-ledger replay, and code review |
| [round-18-second-program](round-18-second-program/README.md) | Second program for Round 18 multi-horizon forecasting and allocation, full portfolio refit, and joint inference audit |
| [round-19-second-program](round-19-second-program/README.md) | Second program for Round 19 self-organizing networks, ledger replay, dual truncation/shock tests, and defect counter-read |
| [round-20-second-program](round-20-second-program/README.md) | Second program for Round 20 safe-Rust coupled cyclic dual-NN policies, raw panel and receipt audit, adjoint verification, and code review |
| [strategy-audit](strategy-audit/README.md) | Audit of the strategy tests, with its output |
| [strategy-correction](strategy-correction/README.md) | Corrected halving input, effect of rounding, origin of the lead, data of the paper's figure |
| [plain-units](plain-units) | Swings and fees in plain units, one-year rules for swings and fees, the first choice of swing model, and the count of tests |
| [difficulty-blend](difficulty-blend) | Simple blend for the difficulty (`blend.py`), one correction over rounds 1 and 2 (`joint_correction.py`) and the parts of the swing model (`main_tests.py`) |
| [simulation](simulation) | Recount of the warning signals, runs that explain the simulated collapse, and the example of one forced sale |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
