---
title: "PoW Security Models second program for Round 16 time-delay neural networks"
document_type: "readme"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-30"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models second program for Round 16 time-delay neural networks

This directory holds the independent standalone second-program recalculation and code-against-plan counter-read for Round 16 (`round-16-tdnn`: five time-delay architectures — `CLASSIC_TDNN`, `DILATED_MULTISCALE_TDNN`, `SEQ2SEQ_WINDOW_TDNN`, `PATCH_DELAY_NET` and `PLASTIC_REWIRING_TDNN` — for multi-horizon Bitcoin large-swing, range and volatility forecasts, with cross-asset transfer, causal-truncation and shuffled-outcome controls). The program imports no Round 16 module, uses no network and is deterministic.

## 1. Result

**All published tables reproduce with `0` failed audit checks, and the `0/7` primary verdict with `all_controls_passed = False` is confirmed.**

- Full mode (`--data-dir`, `--archived-pre-lock`): **1,923 checks, 0 failed**, 1,479 identity comparisons. Offline mode: 1,836 checks, 0 failed. Two consecutive full runs produce byte-identical `recalc16.json`.
- Seals: 15/15 sealed artifacts match `HASHES.txt`; the archived pre-lock script matches the superseded `val16.py` seal.
- Validation (`val16.json`): `S_val` recomputed for all 19 candidates, window locks 63/126/126/63/21, primary lock `CLASSIC_TDNN@W63` (`S_val = 0.09416`), strategy lock `ASYM_SIZING` by the unannualized validation objective.
- Holdout (`test16.json`, `test16.txt`): all 114 data-bearing report lines regenerate verbatim; the 7 primary tests and 4 x 15 grid tests reproduce with exact step-down Holm-Bonferroni p-values (`0/7` pass, P4 `0.0098 -> 0.0689`); strategy identities hold for 28 strategies (terminal `= 100,000 * exp(log_growth)`, CAGR, circular-shift p granularity `k/1713`).
- Transfer (`transfer16.json`): `CLASSIC_TDNN - HAR_LINEAR` AUC deltas `-0.04441` (566 Binance coins incl. delisted) and `-0.04316` (98 global markets) agree exactly with `P5a`/`P5b`.
- Controls (`controls16.json`): truncation diffs `0.0` on features, weights and forecasts; shuffled rule recomputed per model — `SEQ2SEQ_WINDOW_TDNN` at `+7.256%` span QLIKE reduction exceeds the `3.0%` code ceiling (plan: `0%`), hence `all_controls_passed = False`.
- Raw rebuild from `bitstamp.json`, `btc-5min.npz`, `btc-1h.npz`: gap-free 5,470-day panel 2012-01-01..2026-12-22, own closed-form EWMA volatility (`halflife=30, min_periods=20`) cross-checked against pandas, intraday daily realized variance on all validation and holdout days; cases `1,454/1,447/1,431` and `2,541/2,534/2,518`, base rates and class rates for `H = 7/14/30` agree with the published tables.
- Kernels (`info16-kernels.json`): delay shares, fast/slow energy ratio, density changes and saliency lag sums reproduce within their rounding.

Numerical max discrepancy: `4.3e-11` on exact identities; `8.4e-3` only for re-summed 4/5-decimal rounded diagnostic lists.

## 2. Counter-read findings

Fourteen findings are recorded in `recalc16.json` (`counter_read_findings`) and [AMENDMENT_PROPOSAL.txt](AMENDMENT_PROPOSAL.txt); four are plan-vs-code deviations:

1. Shuffled-outcome rule is looser than the plan and has no significance branch (plan-vs-code).
2. `P6` growth holds only against the strategy's own constant share; locked strategy 674k vs 1,178k for `HAR_LINEAR`.
3. `P4` is benchmarked against the trailing base rate, not `HAR_LINEAR`.
4. Summary skip carries 63-day covariates into every architecture (plan-vs-code).
5. Same-day tie-break by first index instead of larger excursion (plan-vs-code).
6. Strategy mode locked on an unannualized in-sample objective.
7. Holdout whipsaw rate is exactly `0.000`.
8. Transfer counts not reconciled (565/566 assets, short pairs not counted, empty breakdown).
9. Circular-shift p floor `1/1713`, 28 strategies unadjusted.
10. Kernel and gate diagnostics show no delay structure.
11. Truncated outcome windows under a censor limit (plan-vs-code, not triggered for Bitcoin).
12. Holdout window ranking differs from the validation lock (post hoc).
13. Stale spike-clip comment in `data16.py`.
14. W63 window-sensitivity row differs from the main holdout metrics of the locked architecture.

## 3. Usage

```bash
python3.14 recalc16.py \
  --round16-dir <round-16-tdnn> \
  --data-dir <raw cache root> \
  --archived-pre-lock <before-cutoff-fix.py> \
  --output recalc16.json
python3.14 recalc16.py --round16-dir <round-16-tdnn>     # offline mode
python3.14 -c "import recalc16"                            # side-effect free
```

The output contains no run timestamps and no local absolute paths; seal times enter only as integer second offsets relative to the `PLAN.txt` seal.

## 4. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [recalc16.py](recalc16.py) | Independent standalone second program verifying seals, archived pre-lock validation diff, 19-candidate validation composites, 114-line holdout report, Holm adjustments, 28 strategy identities, transfer panels, shuffled controls, kernel diagnostics, and raw daily Bitcoin rebuild |
| [recalc16.json](recalc16.json) | Deterministic verification output and numerical audit record (`1,923` checks, `0` failed, `4.3e-11` exact-identity max discrepancy) |
| [AMENDMENT_PROPOSAL.txt](AMENDMENT_PROPOSAL.txt) | SHA-256 digests, numerical discrepancy summary, and fourteen numbered counter-read findings for `round-16-tdnn` |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
