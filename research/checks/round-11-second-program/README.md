---
title: "PoW Security Models second program for alarms without a rhythm"
document_type: "readme"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-24"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models second program for alarms without a rhythm

This directory holds an independent second program for the seventh strategy test. Its first pass (`recalc11.py`) was written from the plan and task description before opening the first program; its second pass (`recalc11d.py`) checked the revised calculations and the Bitcoin leverage test, again starting with a blind pass before replaying the stored network weights.

## 1. Result

**Both main tests fail in both programs, and the second pass reproduces the revised calculations and the Bitcoin leverage test.** Before seeing the first program, an independent second program (`recalc11.py`) trained a network of its own design on the coins (area under the ROC curve 0.51 against 0.48, where 0.50 is chance), and a blind pass on Bitcoin (`recalc11d.py`) gave a 68.5% worst fall and $0.83 million terminal wealth for the storm index with bills (against 72.6% and $0.76 million). Replaying with the stored network weights, early Bitcoin history in the market-alarm training set and log-space fee deduction reproduced all 16 Bitcoin strategies and constant-share benchmarks within $0.002, all 24 detection AUCs, p-values and rounded event ratios, the revised baskets ($4.55 million all coins, $5.16 million survivors, $6.24 million five large coins), and the volatility results (coins −92.8% against −93.6% constant, $p = 0.0036$; 98 markets −39.5% against −42.1%, $p = 0.057$).

**The joint model's smaller largest fall is confirmed:** only 5 of 1,712 circular shifts of the same calls are as good ($p = 0.004$ including the unshifted series; shifted median 65.5%).

**Major first-pass defects were fixed, and remaining approximations are disclosed.** Amendments 3 and 4 ([AMENDMENTS](../../round-11-strategy/AMENDMENTS.txt)) excluded the remaining wrapped coin (`WNXM`, leaving 483 scored histories), removed tomorrow's buy list from the basket and best-coin rules, moved delisted proceeds to Treasury bills rather than Bitcoin, stopped clipping the 98-market portfolio returns at 30% per day, and added the all-survivors benchmark (showing that survival alone does not explain the failure of *best coin*). The second pass noted smaller approximations left in the sealed outputs and recorded in [KNOWN-ISSUES](../../KNOWN-ISSUES.md): `eval11.py` freezes suspended signals before lagging and rotating (leaving one 200-day-average coin trade on suspended `KEY`, eight closed-session foreign volatility changes, and shifted trades across stale quotes), wraps shifts modulo each history's length minus 56 over active listing windows, marks delistings retrospectively at the final recorded close, and samples every third shift in `bitcoin11.py` detection ($p = 0.051$ versus $0.048$ across all shifts for the 30%-in-30-day storm index). None alters the conclusions.

## 2. Contents

Table 1 maps each entry of this directory to its responsibility. The scripts read the panels exported by `export11.py`, the downloaded raw JSON files and (for the stored-network replay in `recalc11d.py`) `bitcoin11.pkl` and the 98-market files; we do not redistribute raw exchange prices.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [recalc11.py](recalc11.py) | First-pass independent calculation and code audit |
| [recalc11.json](recalc11.json) | Output of `recalc11.py` |
| [recalc11d.py](recalc11d.py) | Second-pass blind check and exact replay of the revised results and Bitcoin leverage test |
| [recalc11d.json](recalc11d.json) | Output of `recalc11d.py` |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
