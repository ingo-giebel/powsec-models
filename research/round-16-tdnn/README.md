---
title: "PoW Security Models Round 16 time-delay networks"
document_type: "readme"
status: "current"
version: "0.2.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-30"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models Round 16 time-delay networks

**No primary test passed (0 of 7). The mandatory shuffled-training control also failed.** Do not use this experiment to change a live allocation. Historical replay is not a prospective test. Earlier studies already used these years.

## 1. What the windows predict

The [plan](PLAN.txt) separates the occurrence, size and direction of a large movement. At the end of day t, twelve channels summarize each day in a window ending at t. An excursion counts when a future close moves at least 1.5 times the trailing volatility scaled to the forecast horizon, in either direction. A swing need not persist to the last day. Among windows that cross, the first boundary reached determines direction. That subset is knowable only afterward.

The [validation lock](val16.json) selected the classic delay network with 63 days of history and asymmetric sizing. The [pre-lock correction](AMENDMENTS.txt) caps validation outcomes and next-session returns at December 31, 2019. The 2020–2026 [main report](test16.txt) uses annual refits. Across 7, 14 and 30 days, swing AUC was 0.5280, 0.5074 and 0.4993 versus 0.5979, 0.6085 and 0.6052 for the linear alternative. AUC is a ranking measure, not a percentage of correct calls.

Of 2,518 completed 30-day windows, 652 crossed a boundary. These overlapping windows are not 652 independent events. Conditional direction AUC was 0.6526 versus 0.7370 for the linear model. The selected network gained 0.1015 bits per crossing over a historical rate, not over the linear model. Raw p = 0.0098 became 0.0689 after Holm correction. Descriptive direction AUC fell from 0.794 in the early period to 0.550 in the late period. The split uses forecast origins; outcomes may extend across the split.

Range and realized variance losses exceeded the linear alternative by 10.47% and 17.29%. Transfer AUC differences were negative on coins and global markets. At one trading session of delay, the selected Bitcoin and Treasury bill strategy took $100,000 to $674,314 versus $679,310 held and $623,297 at matched exposure. Its worst fall was 71.85%, versus 76.60% held and 71.23% matched. Neither the drawdown test nor the joint strategy rule passed.

## 2. Control failure and interpretation

In [controls](controls16.json), changing future prices after 2022 left earlier features, weights and predictions unchanged in the tested prefix. This is a limited check, not evidence that every possible source of bias is absent.

The window decoder still reduced range loss by 7.26% against the base after shuffling, beyond the implemented 3% ceiling. Its apparent range skill cannot be credited to learning the original outcomes. The other four time-delay designs passed the implemented rule. That rule is not identical to the plan: it permits up to 0.02 bits, 3% range improvement and a conditional AUC deviation of 0.07, and does not gate on variance improvement. Do not equate its passes with full compliance. The shuffle preserves contemporaneous scale anchors for cumulative targets by permuting log residuals; sub-window targets are permuted directly. The effect of that asymmetry is unresolved. Retain the original failure. A matched anchor-only comparison would require a separately registered diagnostic, not another primary run.

## 3. Evidence and reproduction

[Hashes](HASHES.txt) record revisions and the selection lock. The latest entry for each file identifies the retained version. The code uses Python, NumPy, pandas, SciPy and PyTorch. The external data directory is set with `POWSEC_DATA_DIR`. [Data preparation](data16.py) and [training](tdnn16.py) supply [validation](val16.py), [transfer](transfer16.py), [testing](test16.py), [controls](controls16.py) and [plot extraction](info16.py), in that order. Preserve the original outputs. Read [full metrics](test16.json), [transfer metrics](transfer16.json) and [illustration data](info16-kernels.json) without retraining. Timing fields vary by machine.

An independent [second program](../checks/round-16-second-program/README.md) (`recalc16.py`) verified all 15 seals, the archived pre-lock validation script, the rebuilt daily Bitcoin panel, and 1,923 table and control assertions with `0` failed checks (`4.3e-11` exact-identity max discrepancy), recording fourteen plan-vs-code and methodological findings in [AMENDMENT_PROPOSAL.txt](../checks/round-16-second-program/AMENDMENT_PROPOSAL.txt) and [KNOWN-ISSUES.md](../KNOWN-ISSUES.md) (entries `146`–`151`) while keeping the sealed `AMENDMENTS.txt` unchanged. In particular, the `W63` row of `locked_architecture_window_sensitivity` (`AUC 0.5137`, span `-10.93%`, RV `-13.73%`, cond. AUC `0.6760`) differs from the locked `CLASSIC_TDNN` holdout run (`0.4993`, `-10.47%`, `-17.29%`, `0.6526`) because `test16.py` evaluates `CLASSIC_TDNN@W63` at `arch_idx = 1` inside `{W21, W63, W126}`, shifting `tdnn16.py`'s seed (`seed + yr * 100 + arch_idx * 7 + w_len`) by `+7` relative to `arch_idx = 0`; and in `transfer16.json`, the `803` raw Binance USDT pairs reduce to `566` scored histories (`565` with positive label variance in per-asset AUC): `95` stablecoin, wrapped, core, and leveraged-token pairs are excluded, and at least `142` pairs are shorter than `min_obs`, which the run does not count. The `566` include `17` segments of pairs that were split at a redenomination.
