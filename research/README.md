---
title: "PoW Security Models forecast research"
document_type: "readme"
status: "current"
version: "0.15.6"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-30"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models forecast research

This content area holds the plans, programs and results behind the forecast claims of the [paper](../paper/README.md) and of the [live forecasts](../forecasts/README.md), and the tests of trading strategies. It shows what we tested and what failed. The programs are published as they ran, weaknesses included. The [supplementary](../supplementary/README.md) catalog lists every tested and failed model of these directories (`2,487` rows across `23` stages; `25` of `338` main tests passed) in one deterministic nine-sheet Excel workbook with CSV and JSON copies.

## 1. What we tested

There were six stages. The first comparison tried standard models on 2025 and 2026. Round 1 chose own models on 2023 and 2024, missed its first criterion and then tested them on 2016 to 2022. Round 2 asked one question for each part of the network. Round 3 tested the direction of the price, new targets, the horizon, other cryptocurrencies and versions that adapt to calmer years. Round 4 asked whether neural networks, other risk models or data on the world economy do better than our published models. A follow-up tried one lead from round 4 on five other coins. Round 5 tried other and larger networks and mixtures with statistical models, and asked what a better forecast is worth in money. A second follow-up tried whether the models should forget old years.

Eight forecasts from rounds 1 and 2 passed their main test, and three of these passed all four further checks on Bitcoin. In round 3, two forecasts of trading volume and one of the daily span passed as well. These eleven are published daily. In round 4, none of 63 tests was better than what we already had; nine beat the simple rules only. Outside the 63, seven of eight side tests of the networks on the typical day met the rule, but only two of these gains are confirmed ([KNOWN-ISSUES](KNOWN-ISSUES.md)). The follow-up failed in both of its tests. In round 5, one of 30 tests met its rule: an average of networks and statistical models for seven days. The statistical models alone do as well, and with one correction over the whole round the gain is not significant, so we do not count it. The second follow-up failed as well. No model predicted the size or the direction of the price change. The [register](REGISTER.md) lists these tests with their results.

**We also tested complete trading strategies.** They hold Bitcoin, world shares or US Treasury bills. In hindsight, $100,000 of January 2, 2020 became $1.9 million with the strategy chosen on earlier years and $3.8 million with the one that we picked after the results; holding Bitcoin gave $0.68 million. We do not call this skill: we knew all these years, two falls made most of the lead, and none of the five main tests was significant at the 5% level. The first version also contained an error, which we [corrected](checks/strategy-correction/README.md). The [overview](STRATEGIES.md) lists every strategy of the first three tests with its result, including those that failed. From December 28, 2026, thirteen strategies run as a [live record](strategy-live/README.md) with play money.

**Counted without weights, the daily calls were not reliably better than chance** ([fourth test](round-8-strategy/README.md)). Weighed by their value, four of 17 strategies beat random ones even after correction ([fifth test](round-9-strategy/README.md)). Against random strategies that hold the same average share of Bitcoin, and of world shares and bills, as each strategy, only the boosted trees pass ([comparison](checks/share-matched-null.py)). The leading model joins the learned rhythm with a network that studied 98 markets and ended at $3.25 million. A calendar rule without any model did as well.

**Leaving Bitcoin when either the leading model or market stress warns** gave $4.54 million and a smaller largest fall ([sixth test](round-10-strategy/README.md)). The larger gain comes almost entirely from 2021, and on 98 other markets the warnings did not help.

**Our rhythm-free price network did not warn of great falls on coins** ([seventh test](round-11-strategy/README.md)). Tested on 483 coin histories (171 ended early), it did no better than chance. An earlier lead is gone, in two steps. A strategy that had turned $100,000 into $18 million with five large surviving coins chosen in hindsight ends at $1,786 with every coin still traded at the end of 2026: this step drops the choice of five winners. With the failed coins added, across all 551 eligible Binance pairs, it ends at $49.

**For shares, danger can be recognized, but hardly before the fall begins** ([eighth test](round-12-strategy/README.md)). Ten kinds of neural networks, some of which rebuild themselves, learned from a century of shares. All are better than chance, none is clearly better than the size of the latest swings, and at the high before five of six falls of the World index, all stood below the training baseline.

**Adding US interest rates, yield-curve slope, corporate credit spreads and valuation did not improve post-1989 crash alarms** ([ninth test](round-13-strategy/README.md)). Tested once on 12 untouched single-country equity indices from 1990 to October 2026 (`21,099` weekly cases), validation-selected `EVOLUTION JOINT` failed both primary tests: detection AUC was `0.645` against `0.655` for `SWING` (`p = 0.6307`) and `0.670` for `EVOLUTION PRICE`, and drawdown reduction (`−55.6%` vs. `−57.0%` constant share, `Holm p = 0.0425` on `1,553` common shifts) came with lower log growth (`1.80 < 1.94`). Macro signals gained during the 1970–1989 US validation decades but hurt post-1989 generalization across countries, Round-12 series, MSCI World, and zero-retraining transfer to 389 coins (`0.533` vs. `0.654`).

**Repairing one-way fund drain and cliff miner shutdowns stopped simulated ETF depletion, yet coupled feedback still collapsed mining and trailed persistence on December 2026 holdout channels** ([Round 14](round-14-simrepair/README.md)). Calibrated strictly on pre-cutoff data (`<= 2026-02-17`, with exploratory scenario tariff bands documented in `DEVIATIONS.txt` because `0/96` miner filings disclose power tariffs), bounded proportional ETF creations and redemptions retained `87.3%` (`1.103M BTC`) of opening custody over `2026-02-18..2026-12-06` (vs. `0.00%` in `v2.1.0`), yet full coupled impact still collapsed `100%` of paths `16–20` days earlier (`3/15` benchmark rows won). On an untouched 18-day post-`M3` holdout (`2026-12-07..2026-12-24`, `10,000` unconditional paths per arm), the repaired simulator beat `v2.1.0` on all four channels, lost clearly to December 6 persistence on `etf_cumulative_btc` (`1.40x`), `hashrate_ehs` (`3.10x`), and `first_epoch_duration_seconds` (`3.10x`), and showed only an indistinguishable median `spot_usd` edge (`0.988x`, `p = 0.4303`) that flipped to a loss (`1.006x`) on cross-path means.

**Networks that change while learning, time-delay window networks, and direct Buy/Sell/Hold policy networks passed zero of twenty primary tests** ([Round 15](round-15-selfmod/README.md), [Round 16](round-16-tdnn/README.md), [Round 17](round-17-policy/README.md)). Five further adaptive learners (`HYPERNET`, `FASTWEIGHT`, `SELFSURGERY`, `MORPHACT`, `MODULAR_SPLIT`) passed `0/4` primary equity and crypto tests (`MODULAR_SPLIT` equity AUC `0.6857` vs. `0.6683` `SWING`, Holm `p = 0.2354`, lower log growth `2.898 < 3.040`, six-coin AUC `0.3964`). Five time-delay window designs (`CLASSIC_TDNN` locked at `W = 63`) passed `0/7` primary 7/14/30-day Bitcoin swing, range, conditional-direction (`AUC 0.6526`, Holm `p = 0.0689`, vs. linear `0.7370`), transfer (`-0.0444` on 566 coins, `-0.0432` on 98 markets), and strategy tests, while `SEQ2SEQ_WINDOW_TDNN` failed its shuffled-target range control (`+7.26%` vs. `3.0%` ceiling). Four Buy/Sell/Hold decision-rule extensions and five direct neural policies (`0/9` primary tests) confirmed that explicit position memory in `STATEFUL_HYSTERESIS_NET` cut annual turnover by `62%` (`12.4x -> 4.7x`) and lifted 0–5 day delayed mean terminal wealth from `$822,216` to `$1,261,478` (vs. `$679,308` held), yet remained non-significant after Holm timing correction and well below the existing Joint OR alarm (`$3,281,569`). All three rounds were verified by standalone distinct-model second programs (`recalc15.py`, `recalc16.py`, `recalc17.py`).

**Multi-horizon neural allocation, self-organizing networks, and safe-Rust coupled cyclic dual-NN policies passed zero of twenty-two primary tests** ([Round 18](round-18-horizons/README.md), [Round 19](round-19-selforg/README.md), [Round 20](round-20-coupled-rust/README.md)). In Round 18 (`0/6` primary tests), pre-2020-locked `STATEFUL_HYSTERESIS_NET` (`W = 63d, H = 252d`) led nine neural architectures (`$819,563` lag-0, `$779,590` `0–5d` mean vs. `$679,308` Bitcoin and `$600,168` matched Ridge, raw `p_shift = 0.0256`, `p_chimp = 0.0072`) yet lost to linear Ridge on endpoint AUC (`0.597` vs. `0.679`), exceeded Equal-Weight drawdown (`-66.2%` vs. `-38.7%`), and dropped to `Holm p = 0.1535`; Wave-2 controls also confirmed bit-identical multi-cutoff truncation/corruption invariance and zero Round 17 verdict changes under the step-local prefix-invariant ledger. In Round 19 (`0/7` primary tests both in the planned first run and after post-hoc defect repairs), seven self-organizing/self-modifying architectures showed no statistically resolved gain over their static twins (`95%` paired CIs all included zero, `min p_Holm = 0.7013`), and the four networks beating Bitcoin on wealth and timing failed cross-market transfer on both crypto panels. In Round 20 (`0/9` primary tests across three seeds, `Holm p = 0.7896–1.0000`), we evaluated coupled cyclic dual-network policies in safe Rust (`unsafe_code = "forbid"`). With the 32-tick cap, every tested variant settles on every test day. Among all four settling variants, including the one without normalization, saturating divisive normalization settles faster, because it needs the fewest ticks. The primary policies beat NN1-only argmax (`$135.6k / $108.7k / $236.4k` vs. `$45.6k / $91.3k / $129.8k`), yet trailed passive Bitcoin (`$660.7k`) and MA200 (`$626.9k`) and were matched by permuted-target (`$113.6k–$228.5k`) and mask+age+source-ID-only (`$123.1k–$279.6k`) controls. All three rounds were audited by independent second programs (`recalc18.py`, `recalc19.py`, `recalc20.py`).

## 2. What you can verify, and what not

**The order of our work rests on our own records.** We did not publish the plans before the runs. [PLANS](PLANS.md) gives the recorded times, one case in which they are too close to tell, and the plans for which we have no record that a hash existed before the run. Nobody outside can verify the order.

**The years were not new to us.** Every test uses history that everybody knows. We say in each plan what we had already seen. Only the [live forecasts](../forecasts/README.md) avoid this.

**The data are not included.** We publish the download programs and, for each file, its source, period, time of retrieval, size and hash. [SOURCES](SOURCES.md) also says where comparable data can be found. A new download can differ, because providers correct old values.

**The programs have known weaknesses.** We did not repair them after the fact. [KNOWN-ISSUES](KNOWN-ISSUES.md) lists each one with its effect.

## 3. Run it again

**One-minute check.** From the repository root, with Python 3.14 and `uv` installed, run:

```sh
python3.14 -B research/run.py verify
uv run --project programs/python --locked python -B research/checks/share-matched-null.py --json
```

The first command checks published bytes, plan hashes and the live chain. The second recalculates wealth for 21 strategies and rules from the stored daily calls. For example, the joint model gives $4,543,008 against $4,542,987 stored. This checks how the money follows from the calls, not how the models made those calls. No fresh market data are needed. Allow extra time for the first dependency installation. Use a full clone with tags for tests that inspect Git history.

Run these commands from the repository root with `uv` installed. The check programs need one package more than the paper, `statsmodels`. The networks of rounds 4 and 5 also need PyTorch (`torch`; we used 2.16.0) and an Apple graphics chip, the third to eighth strategy tests PyTorch, the third also `openpyxl`, the risk models a C compiler, and the economic data the tool `pdftotext`. One audit program needs `beautifulsoup4`. Without them, the other programs still run; `start` names the programs that it could not try, except the one that needs `beautifulsoup4`, because that one stops earlier for lack of data.

```sh
export UV_PROJECT_ENVIRONMENT="$PWD/scratch/research-venv"
export PYTHONDONTWRITEBYTECODE=1
research() { uv run --project programs/python --locked --with statsmodels==0.15.0 python research/run.py "$@"; }
python3 research/register.py --check
python3 research/strategies.py --check
research verify
research start
research prepare scratch/research-work
research list
research step scratch/research-work first-comparison
research compare scratch/research-work
```

The command `verify` compares every file with its recorded hash. The command `start` shows that every program starts without data; it takes about five minutes. The command `prepare` lays out the original folders, because the programs expect them; with `--inputs DIR` it also copies downloaded data, and with `--results` the published results, so that a later step runs without the earlier ones. The command `step` then runs single steps, and `compare` compares the new results with the published ones. The first comparison needs only the data in this repository; its step takes a few seconds, and `compare` reports all other results as not computed.

In the night of December 23, 2026, we ran every step of the first comparison and of rounds 1 to 3 again from this published version, on one machine and with the data we had used. All 43 result files agree with the published ones, 41 of them exactly. Two text outputs differ by one line each that is not a result: a message about the data and the current block height. A new download for round 1 and for the adaptive versions gave the same data as before. The downloads for the other parts were not repeated.

On December 24, 2026, we did the same for round 4 and for the checks added with it, again on one machine and with the stored data. The runs that decided gave the same results in all three parts, for the networks apart from run times. The follow-up on other coins, the runs after the results, the second programs, the audit with its own networks and the example of a forced sale agree as well; in a few text outputs, a time, a path or the form of a number differs, and in one a line on the state of the repository. No download was repeated, and the runs of the large simulation were not.

For round 5, we did the same on that day, again on one machine and with the stored data. We repeated all 558 fits of the networks and their comparison models, and every one gave exactly the same forecasts as before. All result files agree: for the value of a better forecast, the networks, the follow-up on shorter memory and the second programs. Only run times differ, and one text output lacks a line of a program warning. No download was repeated.

We repeated the three strategy tests, their audit and their correction on that day as well, again from this published version, on one machine and with the stored data. All result files agree to the last digit, those of the networks included. Two text outputs differ: one original holds the output of two steps, and in the other, a rounding error of 0.0000000000000003 has another size. The new download program for the first strategy test gave the same prices as before, apart from differences below 0.0002%; no other download was repeated. We then repeated the fourth and the fifth strategy test in the same way. Their result files agree to the last digit; the stored forecasts for the second program of the fourth differ by less than 0.00000000001.

## 4. Changes for publication

The file [provenance.csv](provenance.csv) lists every file with the hash of the original, the hash of the published version and the change. Its column `work_path` gives the place that the programs expect, which `prepare` creates, and `logged_cet` the time in our log, if there is one. Of 852 files, 643 are unchanged to the byte. In 80 result files only the indentation differs; `verify` restores the original bytes and checks their hash. In 111 others we replaced local paths and a few words that named a person, a reference or a file or spoke of access and publication, spelled out two configuration key names, updated linear-integration revision references or manifest scopes, appended post-run recalculation findings after a sealed prefix, amended the live data refresh, record checks and their reproducer, or removed blanks at line ends, warnings with a local path and one line with a run time. One file was added after the first review. The other 17 files are outputs that had not been kept; we wrote them again with the published programs. For the three files of the live record that grow, the published hash covers the frozen first part; for `log.jsonl` and `receipts.jsonl`, `verify` also checks the chain and the receipts of all lines.

Three programs are new: [fetch_bitstamp.py](round-1/fetch_bitstamp.py) and [fetch.py](round-5-strategy/fetch.py) replace download programs that were not kept, and [reproduce_from_github.py](strategy-live/reproduce_from_github.py) materializes and replays the live strategy record from a clean repository clone.

We left out raw data (except the 27 observation files of Round 14), trained networks, most forecasts of single days, working notes, drafts of reports, test runs on artificial data, drawings and files that a published program can write again.

## 5. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [REGISTER](REGISTER.md) | Every forecast test with its result, written by a program |
| [PLANS](PLANS.md) | The plans, their hashes and times, and what changed for publication |
| [KNOWN-ISSUES](KNOWN-ISSUES.md) | Known weaknesses of plans and programs and their effect |
| [SOURCES](SOURCES.md) | Where, when and how we obtained the data, and where comparable data can be found |
| [first-comparison](first-comparison/README.md) | Standard models against simple rules on 2025 and 2026 |
| [round-1](round-1/README.md) | Own models: choice on 2023 and 2024, test on 2016 to 2022 |
| [round-2](round-2/README.md) | One model for each part of the network, tested on 2019 to 2026 |
| [round-3-direction](round-3-direction/README.md) | Direction of the price and five new targets |
| [round-3-horizon](round-3-horizon/README.md) | Reach of the forecasts, and the same models on six other cryptocurrencies |
| [round-3-adaptive](round-3-adaptive/README.md) | Versions that adapt to calmer years |
| [round-4-common](round-4-common/README.md) | Common plan and method rules of round 4, download of its prices |
| [round-4-neural](round-4-neural/README.md) | Four neural networks against the published models |
| [round-4-risk](round-4-risk/README.md) | Further kinds of risk models, among them limits for losses |
| [round-4-global](round-4-global/README.md) | Data on the world economy for risk and price |
| [round-4-coins](round-4-coins/README.md) | Follow-up: one lead from round 4 on five other coins |
| [round-5-common](round-5-common/README.md) | Common plan of round 5 |
| [round-5-networks](round-5-networks/README.md) | Eight kinds of neural network and their mixtures with statistical models |
| [round-5-value](round-5-value/README.md) | What a forecast with a 5% lower error is worth |
| [round-5-memory](round-5-memory/README.md) | Follow-up: do the models get better if they forget old years? |
| [round-5-strategy](round-5-strategy/README.md) | Strategy test 1: prices and the halving |
| [round-6-strategy](round-6-strategy/README.md) | Strategy test 2: economic data and a rhythm learned from prices |
| [round-7-strategy](round-7-strategy/README.md) | Strategy test 3: indicators, networks trained further, other coins |
| [round-8-strategy](round-8-strategy/README.md) | Strategy test 4: daily calls against chance, crude rules, other settings, combined networks |
| [round-9-strategy](round-9-strategy/README.md) | Strategy test 5: value of the calls, bubble network, leading model |
| [round-10-strategy](round-10-strategy/README.md) | Strategy test 6: joint model, other coins, 98 other markets, outlook |
| [round-11-strategy](round-11-strategy/README.md) | Strategy test 7: alarms without a rhythm, 483 coins with the failed ones |
| [round-12-strategy](round-12-strategy/README.md) | Strategy test 8: ten kinds of networks, collapses of shares since 1926 |
| [round-13-strategy](round-13-strategy/README.md) | Strategy test 9: exogenous interest rates, yield curve, credit spreads and valuation on 12 untouched countries and coins |
| [round-14-simrepair](round-14-simrepair/README.md) | Round 14 coupled simulation repair (`2 x 2` + `10,000`-path diagnostic `r2` ablation and untouched December 7–24, 2026 holdout) |
| [round-15-selfmod](round-15-selfmod/README.md) | Round 15 self-modifying neural networks (`HYPERNET`, `FASTWEIGHT`, `SELFSURGERY`, `MORPHACT`, `MODULAR_SPLIT`) on 100y equities and walk-forward crypto (`0/4` primary tests) |
| [round-16-tdnn](round-16-tdnn/README.md) | Round 16 time-delay and window-to-window swing networks (`0/7` primary tests; failed shuffled decoder range control retained) |
| [round-17-policy](round-17-policy/README.md) | Round 17 Buy/Sell/Hold decision rules and direct neural policy representations (`0/9` primary tests; stateful hold-gate turnover reduction) |
| [round-18-horizons](round-18-horizons/README.md) | Round 18 multi-horizon neural forecasting and allocation across 42 `W x H` cells, 9-axis factorial ablations, and Wave-2 invariance/bootstrap/Round 17 audit controls (`0/6` primary tests) |
| [round-19-selforg](round-19-selforg/README.md) | Round 19 self-organizing and self-modifying networks against static twins and three transfer panels, plus sealed amendments and post-hoc correction replay (`0/7` primary tests) |
| [round-20-coupled-rust](round-20-coupled-rust/README.md) | Round 20 safe-Rust coupled cyclic dual-NN policies, normalization and online-regret tri-comparisons, and 21-variant per-seed ablation suite (`0/9` primary tests) |
| [strategy-live](strategy-live/README.md) | Live record of thirteen frozen strategies with play money |
| [STRATEGIES](STRATEGIES.md) | Every strategy of the first three tests with its result, written by a program |
| [checks](checks/README.md) | Second programs, stress tests, audits and checks of the simulation |
| [register.json](register.json) | The register with all fields |
| [register.py](register.py) | Program that writes the register from the result files |
| [strategies.py](strategies.py) | Program that writes the overview of all strategies from the result files |
| [run.py](run.py) | Checks the published files and runs the programs again |
| [provenance.csv](provenance.csv) | Origin, hashes and changes of every file |
| [inputs.csv](inputs.csv) | Source, period, size and hash of every data file we used |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |

## 6. When to reopen a research direction

We made Table 2 **after seeing the results**, not as a test plan. Failing a test need not rule out a useful gain. In particular, 37 of the 42 main tests in rounds 15–20 use the same Bitcoin price path.

**Table 2.** Seven closed directions. `Direction` names the idea, `Evidence` gives the result and any measured limit, and `Open again only if` states what would justify a new test.

| Direction | Evidence | Open again only if |
|---|---|---|
| More network types on Bitcoin in 2020–2026 | 37 of 42 tests use one path | About 1,000 new days or a new group of markets are available |
| Networks that rebuild themselves | Round 19: 0 of 7 tests passed; the result did not transfer to coins | The plan can detect the expected gain |
| `MODULAR_SPLIT` as an alarm for coins | Worse by 0.109; difference −0.109, interval −0.210 to −0.012 | Not on these coins |
| Networks with time delays against the linear rule | Worse on 98 markets; the test excludes gains above about 5% for the 30-day span | There is reason to expect a gain above that limit |
| Interest rates, credit and profits for alarms on shares | 0.645 against 0.670 without them, p = 0.106 | New countries have data as first published |
| Rules for buying and selling trained on wealth | Round 17: 0 of 9 tests passed | The live record supplies new evidence |
| Dated forecasts from the coupled simulation | Errors were 3.1 times those of no change for mining power and 1.4 times for fund flows. Price was at 0.99 times, indistinguishable from chance (p = 0.43). | Miner responses to low revenue have been measured and market depth follows price with units checked |
