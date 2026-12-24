---
title: "PoW Security Models forecast research round 5, networks and mixtures"
document_type: "readme"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-24"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models forecast research round 5, networks and mixtures

This directory holds the test of eight kinds of neural network and of their mixtures with statistical models. None of the networks is reliably better than our published models.

## 1. Result

**One of 26 tests met its rule, and the networks did not cause it.** The average of six networks and nine statistical models had a 7.3% lower error for seven days. The nine statistical models alone reach 7.6%. With one correction over all 30 tests of round 5, the gain is not significant (p = 0.06).

No year was new to us. Smaller gains may exist: a single test finds gains of about 2% to 4% for one day and 4% to 9% for seven with a chance of 80%.

## 2. What worked, and how well

Table 1 lists what did its job in part. All gains are reductions of the error from 2020 to December 22, 2026.

**Table 1.** What worked in part. `Idea` names it, `Gain` gives the result for one and seven days, and `Limit` says why it is not enough.

| Idea | Gain | Limit |
|---|---|---|
| Small network that weights nine statistical models | 3.9% and 7.7% against the published model | Not significant after correction (p = 0.08 and 0.09). Against fixed weights, it helps for one day only, and only since 2023 (5.7%; before, −0.1%). |
| Own network that starts as the usual regression (HAR) and reads ten-minute prices | 3.0% and 5.9% against that regression | Only 1.0% and 3.1% ahead of the published model, and 1.4% and 5.7% behind the best statistical models of round 4. |
| Training the large network on 16 more coins | From −7.4% and −19.4% to −1.9% and +2.5% | This only repairs the damage of its size. A regression with 68 parameters does as well. |

## 3. What did not work, and why

Table 2 lists the failures. A reason counts as measured only if a named check shows it.

**Table 2.** What failed. `Idea` names it, `Gain` is measured against the published model for one and seven days, and `Reason` gives the cause. Where a design has two sizes, the better one is shown for each horizon.

| Idea | Gain | Reason |
|---|---|---|
| Recurrent network, two sizes | −0.7% and −0.9% | Measured: hardly more than a linear regression on daily summaries of the same prices. In 35% of cases, training did not improve the starting point. |
| Transformer, two sizes | 0.4% and 0.5% | Measured: a single linear layer on the same prices does as well. |
| Residual network on three time scales, two sizes | −0.5% and 0.4% | Measured: it stays at the linear regression in 45% of cases. Seven times more parameters change nothing. |
| Image network on 30 days of ten-minute prices, two sizes | −0.4% and −0.5% | Measured: for seven days, one linear layer on the same picture is better. A guess: too few days for so many weights. |
| Network whose level is corrected every day | −0.8% and −8.7% | Measured: the correction itself does the harm. It follows the last 60 days and raises the forecast after every wild week. |
| Large network, 1.4 million parameters | −1.9% and 2.5% | Measured: training on all coins stopped after at most three rounds, because more of it made the forecasts for held-out days worse. |
| Averaging networks | 1.1% and 1.6% | Measured: the errors of two networks have a correlation of 0.98 for one day, those of two statistical models 0.90. There is little to average out. |
| Swings measured from five-minute prices | No test better than the regression | Measured: the finer prices help a plain regression just as much. |
| Index of the swings that option traders expect | 0.4% and 4.2% since 2023, added to the regression on the same days | Measured: small enough to be chance. Our first comparison was wrong; see [KNOWN-ISSUES](../KNOWN-ISSUES.md), entry 67. |

About 24% of the error for one day is noise in the measured swing itself, which no model can remove. For seven days, it is 7%.

## 4. What to know before you use the files

The file [failures.json](failures.json) holds every test, every network and every abandoned attempt with its reason. The forecasts of all models and the trained networks are not included; the programs write them again. The files `order-*.txt` are the scripts that started the programs. During the run that decides, some networks moved from the processor to the graphics chip, because other work slowed the computer down; the [amendments](AMENDMENTS.txt) say which and when.

## 5. Run it again

The networks need PyTorch and an Apple graphics chip. One after the other, all fits take about six hours; the scripts ran up to nine of them side by side. The step names begin with `round-5-networks`, and `run.py list` shows them in the right order.

On December 24, 2026, we ran all steps again from this published version, on the same machine and with the stored data. All 558 fits, on the processor and on the graphics chip, gave exactly the same forecasts, and all result files agree apart from run times. On another computer, small differences are possible. We have not tried that.

## 6. Contents

Table 3 maps each entry of this directory to its responsibility.

**Table 3.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [PLAN.txt](PLAN.txt) | Plan |
| [AMENDMENTS.txt](AMENDMENTS.txt) | Changes during the run and checks added afterward |
| [HASHES.txt](HASHES.txt) | Log of plan, programs and results |
| [fetch_binance.py](fetch_binance.py) | Download of hourly prices of 16 other coins |
| [fetch-log.json](fetch-log.json) | Rule for the choice of these coins, with counts and gaps |
| [prep.py](prep.py) | Preparation of the data, and simulated prices for the rehearsal |
| [configs.py](configs.py) | All networks with their settings |
| [nets.py](nets.py) | The networks and their training |
| [run_nets.py](run_nets.py) | Yearly fits of every network |
| [choose_family.py](choose_family.py) | Choice of the design for the large network, on 2017 to 2019 |
| [run_pool.py](run_pool.py) | The large network, on 17 coins and on Bitcoin alone |
| [combine.py](combine.py) | Mixtures, tests and verdicts: the run that decides |
| [leak.py](leak.py) | Look-ahead test |
| [post.py](post.py) | Scores of the control with shuffled outcomes, of shorter histories and of other coins |
| [extra.py](extra.py) | Checks written after the run |
| [report.py](report.py) | Tables of all models |
| [writeup.py](writeup.py) | Writes `failures.json`; the attempts were added by hand |
| [assemble.py](assemble.py) | Puts all results into one file, which is not included |
| [results-first-run.json](results-first-run.json) | Result of the run that decides |
| [run-log.txt](run-log.txt) | The same result as text |
| [failures.json](failures.json) | Every test, network and attempt with gain, p-values, verdict and reason |
| [lookahead.json](lookahead.json) | Result of the look-ahead test |
| [shuffled.json](shuffled.json) | Result of the control with shuffled outcomes: passed |
| [shorter-history.json](shorter-history.json) | Five networks trained on the last quarter or half of the days |
| [other-coins.json](other-coins.json) | Two mixtures on five other coins |
| [extra-checks.json](extra-checks.json) | Result of the checks after the run |
| [order-all.txt](order-all.txt) | Script of the whole run |
| [order-resume.txt](order-resume.txt) | Script for the networks that moved to the graphics chip |
| [order-finish.txt](order-finish.txt) | Script for the last steps of the run |
| [order-controls.txt](order-controls.txt) | Script for the controls |
| [order-controls-first-version.txt](order-controls-first-version.txt) | The same script before it was split |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
