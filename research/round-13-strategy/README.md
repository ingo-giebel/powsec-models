---
title: "PoW Security Models strategy test 9, exogenous interest rates, credit spreads and valuation for self-rebuilding networks"
document_type: "readme"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-25"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models strategy test 9, exogenous interest rates, credit spreads and valuation for self-rebuilding networks

This directory holds the ninth strategy test. It asks whether 14 causal exogenous macroeconomic, yield-curve, corporate credit-spread, real-rate, and equity-valuation inputs improve crash detection and drawdown protection for seven neural architectures from Round 12—including self-rebuilding networks (`PLASTIC`, `EVOLUTION`, `REWIRING`, `GROWING`), reservoir computing (`RESERVOIR`), recurrent (`MEMORY`), and fixed dense (`DENSE`) baselines—evaluated once on 12 untouched single-country equity indices from 1990 to October 2026.

## 1. Result

**Both primary tests failed.** Training remained restricted to the 50 US series with strict five-year causal refits, and validation selection was locked to 1960–1989 (`72,698` cases, `21.30%` collapses), where `EVOLUTION JOINT` led the seven neural architectures (`+0.0113` bits over `SWING`, AUC `0.644`). On the primary holdout of 12 untouched countries from 1990 to October 2026 (`21,099` weekly cases, `20.14%` collapses):

- **Primary test 1 (crash detection vs. `SWING`) failed.** `EVOLUTION JOINT` reached ROC AUC `0.645` (95% CI `[0.581, 0.702]`) against `0.655` (`[0.582, 0.717]`) for `SWING` (`Δ = −0.010`, two-sided `p = 0.6307`, Holm-adjusted `0.6307`).
- **Primary test 2 (drawdown protection without growth drag) failed.** `EVOLUTION JOINT` reduced mean largest fall to `−55.6%` versus `−57.0%` for the matched constant share and `−64.1%` always held (`p = 0.0212` across `1,553` common shifts, Holm-adjusted `0.0425`; `p = 0.0399` across `1,830` all shifts), but its cumulative mean log growth (`1.796`, annualized `0.0520`) trailed the matched constant share (`1.943`, annualized `0.0562`) and always held (`2.008`), failing the growth requirement.

**Adding US macro features lowered post-1989 AUC across paired comparisons.** Comparing identical architectures on the 12 fresh countries, `EVOLUTION JOINT` trailed `EVOLUTION PRICE` (`0.645` vs. `0.670`, `Δ = −0.026`, `p = 0.1059`) while outperforming `EVOLUTION MACRO` (`0.619`, `Δ = +0.025`, `p = 0.1729`). The same pattern held across the 54 Round-12 series (`0.684` vs. `0.693` `PRICE` and `0.668` `SWING`), the three late-starting countries (`0.666` vs. `0.699` `PRICE` and `0.668` `SWING`), and MSCI World (`0.648` vs. `0.693` `PRICE` and `0.656` `SWING`). Macro features gained in the inflation- and rate-shock US validation decades of the 1970s (`+0.018` bits) and 1980s (`+0.028` bits) after losing in the 1960s (`−0.015` bits), and that 1970–1989 regime did not repeat after 1989.

**Secondary checks also showed no usable macro gain.** At all eight retrospective peak diagnostics (US Market in 1973 and 1987; Kenneth French Developed World from 1998 onward), `EVOLUTION JOINT` stood below the pooled US training rate (`22.65–24.29%`, versus French World's `13.67%` rate). On zero-retraining transfer to 389 coins (`52,588` cases from March 2021 to October 2026), `EVOLUTION JOINT` scored AUC `0.533` against `0.654` for `SWING` (`p = 0.0050`), `0.576` for `EVOLUTION PRICE`, and `0.490` for `EVOLUTION MACRO`. Adding Chicago Fed `NFCI` to `SWING` on the 12 fresh countries lowered AUC from `0.661` to `0.654` (`p = 0.5437`).

## 2. What to know before you use the files

- **Exact Round-12 control reproduction.** All 46 `PRICE` controls reproduce Round 12's forecasts (`0.0` maximum log-odds difference for every architecture except three post-1989 `PLASTIC` runs at `2.4e-7`; see [control13.json](control13.json)).
- **Stopped first runner and chronology.** An initial program was stopped after code review found eight specification defects; its unread validation output was archived untouched, and the corrected programs were logged in [HASHES.txt](HASHES.txt) before running. The [independent recalculation](../checks/round-13-second-program/README.md) confirmed that the stopped runner had computed post-1989 forecasts before writing its unread validation table, though no test score file existed; see [AMENDMENTS.txt](AMENDMENTS.txt) section 2 for full details.
- **Calendar, peak, and coin caveats.** Fresh countries use local exchange dates and prior-US structure, but forward-filling onto the US grid makes `16,091` of `21,099` windows span `56–69` local sessions and puts `555` signals on local holidays (native open-date 63-session AUC `0.648` vs. `0.659` `SWING`, verdict unchanged). Inherited Round-12 regions and MSCI World use same-day US structure (interpret at US close). Raw macro series are December 2026 published vintages; truncation tests verify code causality (`0.0` diff) rather than unrevised initial releases. Market-peak ratios are retrospective diagnostics on French Developed World from 1998 onward (two of the eight highs lose `<10%` within 63 sessions). Coin transfer omits weekends, misses 5 of 12 exact 30% ties (`0.533463` vs. `0.533485`), has no separate macro-stress gate, and inherits Round 12's `>=380` eventual-observation filter.

## 3. Run it again

The steps begin with `round-13-strategy` in `research/run.py` and need PyTorch and the Round 12 prepared share archive (`shares12.npz`). Downloading takes about one minute and training all 821 model jobs takes about 20 minutes with 12 processes; coin transfer also needs the seventh strategy test data.

## 4. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [PLAN.txt](PLAN.txt) | Plan, written before data download or calculation |
| [AMENDMENTS.txt](AMENDMENTS.txt) | Corrections after the plan (first 4,068 bytes sealed before the run) and post-run recalculation findings |
| [HASHES.txt](HASHES.txt) | Log of the plan, programs, data files, and results |
| [INPUT-HASHES.txt](INPUT-HASHES.txt) | SHA-256 manifest of the 30 downloaded raw files before the run |
| [base13.py](base13.py) | Shared constants and thread configuration |
| [fetch13.py](fetch13.py) | Download of Federal Reserve H.15, FRED, Shiller, Chicago Fed NFCI, and Yahoo Finance country and rate series |
| [data13.py](data13.py) | Causal assembly of 14 exogenous macro features and 71 equity series |
| [causal13.py](causal13.py) | Future-corruption causality verification on the 14 macro features |
| [nets13.py](nets13.py) | Parameterized Round-12 neural architectures (`DENSE`, `MEMORY`, `RESERVOIR`, `REWIRING`, `GROWING`, `EVOLUTION`, `PLASTIC`) |
| [quick13.py](quick13.py) | Pre-run control verifying `PRICE` parity against Round 12 |
| [run13.py](run13.py) | Five-year causal refits across `PRICE`, `MACRO`, and `JOINT`, plus Round-12 control check |
| [val13.py](val13.py) | 1960–1989 US validation comparison and candidate lock |
| [eval13.py](eval13.py) | Paired year/quarter bootstrap AUC, position sizing, drawdown shifts, and Holm adjustment |
| [test13.py](test13.py) | Single-pass 1990–2026 evaluation on fresh countries, Round-12 series, late countries, MSCI World, and peak diagnostics |
| [coins13.py](coins13.py) | Assembly of the 390-coin transfer dataset with macro inputs |
| [later13.py](later13.py) | Zero-retraining coin transfer and Chicago Fed `NFCI` sensitivity check |
| [control13.json](control13.json) | Maximum log-odds difference across all 46 Round-12 `PRICE` controls |
| [val13.json](val13.json) | Result of `val13.py` (1960–1989 validation table and locked candidate) |
| [test13.json](test13.json) | Result of `test13.py` (all primary and secondary test tables) |
| [later13.json](later13.json) | Result of `later13.py` (coin transfer and `NFCI` check) |
| [run13.txt](run13.txt) | Printed output of `run13.py` |
| [val13.txt](val13.txt) | Printed output of `val13.py` |
| [test13.txt](test13.txt) | Printed output of `test13.py` |
| [later13.txt](later13.txt) | Printed output of `later13.py` |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
