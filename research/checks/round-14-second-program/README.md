---
title: "PoW Security Models second program for Round 14 coupled simulation repair and December holdout"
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
# PoW Security Models second program for Round 14 coupled simulation repair and December holdout

This directory holds an independent standalone second-program recalculation and mathematical counter-read for Round 14 (`Track M5.2`: bidirectional proportional Spot ETF flows, continuous within-cohort miner tariff-band curtailment, the `2 x 2` + `10,000`-path diagnostic `r2` hindcast, and the untouched December 7–24, 2026 post-`M3` holdout). Executed on a distinct model family without importing any author calibration or evaluation module, it independently verified file seals, temporal causality, closed-form Rust subsystem equations, and all reported scores.

## 1. Result

**All numerical scores and provenance digests reproduce with `0.0` maximum discrepancy, and the negative coupled-forecasting verdict is confirmed.**

- **Exact numerical and provenance reproduction (`0.0` max discrepancy everywhere).** The second program verified the sealed `PLAN.txt` digest (`b8f0357e9eb26b0aa44b0b62f44f57ab8b284e53ed170fd4c093a9e95aadd646`), `149/149` entries in `HASHES.txt`, `55/55` `backtest-manifest.json` artifacts across the five hindcast cells, `27/27` December holdout raw observation files against `observations/sources.json` (`d5492ccd60651c92…`), and `20,000/20,000` holdout CLI path receipts (`360,000` path-day rows) against daily snapshot trajectories. Pre-cutoff calibration (`calib14.json` and `scenario-{etf-only,miner-only,both}.json`), all `75` (`5 cells x 15 rows`) diagnostic `r2` hindcast metrics (`hindcast14.json`), and all `18` daily holdout observations, `4` channel RMSEs, and `6` paired circular block-bootstrap `p`-values (`holdout14.json`) agree with `0.0` maximum absolute and relative difference.
- **Strict temporal isolation (`<= 2026-02-17T23:59:59Z`).** Injecting extreme synthetic post-cutoff records (`btc_close_usd = $9,999,999`, `etf_net_flow_btc = +-500,000 BTC`, `power_tariff_usd_per_mwh = 999.0`) or filtering the full `r2` evaluation tables at `2026-02-17T23:59:59Z` produced `0.0` change in every calibrated parameter.
- **Nine precision and structural findings recorded for publication.** Equation-level and implementation counter-reading identified nine limitations and one minor conservation-scale defect (folded into [AMENDMENTS.txt](../../round-14-simrepair/AMENDMENTS.txt), [KNOWN-ISSUES.md](../../KNOWN-ISSUES.md) entries `132`–`140`, and `powsec-core` `orchestrator.rs`):
  1. **Missing miner tariff disclosures (`0/96` pre-cutoff, `0/34` post-cutoff filings):** `PLAN.txt` section 3.2 is unestimable; on the `n = 4` scenario presets, semi-IQR half-widths vary `2.74x` across quartile conventions (`8.33%` Type 7 inclusive, `15.59%` Tukey hinges, `22.85%` Type 6 exclusive).
  2. **ETF regression sensitivity and calendar-day application:** Pre-cutoff slopes vary by `-30%` to `-73%` with unconstrained intercepts, `-12%` / `-24%` with a 10-NYSE-session return lag, and `+11%` / `+3%` when reconstructing the 30 dropped opening sessions (`n = 525`). Applying per-NYSE-session slopes on all 365 calendar days (`1.4455x` in `r2`, `1.2857x` in December) with a `2.2932:1` creation-to-redemption ratio generates `+12,161 BTC` median custody drift over 18 holdout days under zero BTC drift.
  3. **`StrikeReplacement` envelope-theorem cashflow gap (`engine2.rs`):** `AvoidedTariffOnly` and `AdditiveCredit` satisfy the envelope theorem to `< 2.7e-12 USD/MWh`, whereas `StrikeReplacement` (`58.1%` of opening active fleet) dispatches over `[K - delta, K + delta]` while billing flat `credit * curtailed`, omitting `delta * u * (1 - u) * I` curtailment revenue (up to `$0.75/MWh` / `$88.2k/day` on Tier 1 and `$0.958/MWh` / `$118.7k/day` on Tier 2 at `u = 0.5`).
  4. **Bundled temporary impact-law switch and symmetric depth contraction (`engine5.rs`):** Setting `etf_inflow_return_sensitivity > 0` switches temporary impact from `|v|^0.65` to `|v|^0.50` on both buy and sell sides (`1.41x`–`3.98x` stronger for `|v|` in `[10^-4, 0.1]`), contracts depth via `-beta * |v_base|` on creations, and gives creations `0%` OTC relief (vs. `45%` for redemptions).
  5. **Supercritical creation feedback under fixed USD ADV:** Fixed `$24B` ADV (`$2.88B` floor) against price-scaled ETF notional turns creation feedback supercritical above `$205.7k` (`all_disabled`) and `$24.7k` (`all_enabled` depth floor), explaining why `all_disabled` network collapse drops `92.19% -> 15.63%` while `all_enabled` paths suffer upper-tail blow-offs (`R1` RMSE `$39,964 -> $65,563`–`$71,253`) followed by `100%` collapse `16–20` days earlier (`$1,276`–`$1,435` terminal median spot vs. `$10,350`).
  6. **`both-10000` `R8 mNAV` RMSE blow-up (`12.0760`) and `R3` epoch counts:** Single-step lag between pre-impact `P_exo` corporate equity updates and Engine 5's `$100` `P_close` floor produces single-path `gross_mnav` ratios up to `438,005` (`NW SE(MSE)/MSE = 0.9252`, vs. `0.0482` median pinball); `R3` matched epoch counts vary (`19, 19, 20, 20, 21`) across cells.
  7. **Step conservation raw-flow denominator hardening (`orchestrator.rs`):** Replaced signed `out5.q_raw_btc.max(summed_eligible)` with `libm::fabs(out5.q_raw_btc).max(libm::fabs(summed_eligible)).max(libm::fabs(out5.q_etf_spot_btc))` so opposing signed flows cannot collapse the relative conservation scale.
  8. **December holdout `etf_max_aum_btc` prose-vs-code correction:** `holdout.py` set `etf_max_aum_btc = 2,322,312.6738 BTC` (`2 x` December 4 custody) rather than `2,527,282.9796 BTC` (`2 x` February 17 custody); maximum holdout custody was `1,462,001.38 BTC` (`0` cap hits, `0.0` numerical impact).
  9. **December 6 partial reset, mean-vs-median flip, bootstrap sensitivity, and epoch censoring:** All four February-17 miner cohorts open below cutoff at December 6 `$46,390.51` / `145.09T` (`100%` / `93%` hour-1 shutdown); cold-start buffers erase the `-23.32%` trailing 10-day drop and `107.25%` realized volatility (`61%` unmodeled depth contraction); cross-path mean scoring flips `spot_usd` from `$1,624.65` (`0.988x`) to `$1,654.65` (`1.006x` vs. `$1,644.43` persistence); `etf_cumulative_btc` `p` crosses `0.05` at `L = 1, 2` (`0.0543, 0.0541`); and `first_epoch_duration_seconds` conditions on `25.38%` vs. `84.28%` path completion.

## 2. Contents

Table 1 maps each entry of this directory to its responsibility. Running `recalc14.py` against a full Round 14 run workspace verifies all 149 workspace hashes and regenerates `recalc14.json` identically.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [recalc14.py](recalc14.py) | Independent standalone second program verifying seals, pre-cutoff calibration, temporal causality, closed-form subsystem equations, `r2` hindcast, and December 2026 holdout |
| [recalc14.json](recalc14.json) | Deterministic verification output and numerical audit record (`0.0` maximum discrepancy across all scores) |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
