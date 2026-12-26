---
title: "PoW Security Models second program for Round 15 self-modifying neural networks"
document_type: "readme"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-26"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models second program for Round 15 self-modifying neural networks

This directory holds an independent standalone second-program recalculation and code-against-plan counter-read for Round 15 (`round-15-selfmod`: five advanced self-modifying neural architectures — `HYPERNET`, `FASTWEIGHT`, `SELFSURGERY`, `MORPHACT`, and `MODULAR_SPLIT` — evaluated across 100 years of equities and walk-forward cryptocurrencies with causal truncation and shuffled-target controls). Executed on a distinct model family without importing any Round 12 or Round 15 author module, it independently verified all published seals, raw feature tensors, equity and crypto scores, Holm-Bonferroni adjustments, and structural plasticity diagnostics.

## 1. Result

**All published scores, raw feature tensors, and provenance digests reproduce with `0.0` maximum discrepancy, and the `0/4` negative primary verdict is confirmed.**

- **Exact numerical and provenance reproduction (`0.0` maximum discrepancy across all scores and feature panels).** The second program verified `15/15` entries in `HASHES.txt` (including `PLAN.txt` `3837f083b6629901b58811f8b1e98e46270d0e860d891b0d4fe397fc7ccaed15`), `10/10` raw input digests in `inputs15.json`, and full 27-feature tensor reconstruction from raw sources (`val1985` `[55, 3316, 27]`, `test2025` `[55, 5172, 27]`, and `crypto2026` `[724, 3416, 27]`, all matching NaN masks and finite values with `0.0` max absolute difference). US validation (`val15.json`, `72,698` cases, `MODULAR_SPLIT` lock at `0.73774` bits/case vs. `SWING` `0.73710`), 1990–2026 equity holdout (`test15.json`, `98,867` cases across 54 series, `1,712` World cases, `2,000` paired calendar-year bootstraps, `6` World peaks, `1,830` / `1,699` circular shifts), 2020–2026 crypto walk-forward (`crypto15.json`, `14,603` six-coin cases, `482,069` transfer cases across `477` series, `141,739` `BREAK` cases across `169` series, 6-lag BTC overlay across `2,547` days and `2,488` shifts), causal truncation and shuffled-target controls (`controls15.json`, `88,060` equity + `36,116` crypto pre-2022 prefix forecasts with `0.0` max difference), structural plasticity (`info15-structures.json`, `120` final-refit members and `21` refit summaries), and `test15.txt` (byte-for-byte identical) all reproduce with `0.0` maximum discrepancy.
- **Ten methodological and plan-vs-code counter-read findings recorded for publication** (folded into [AMENDMENTS.txt](../../round-15-selfmod/AMENDMENTS.txt) and [KNOWN-ISSUES.md](../../KNOWN-ISSUES.md)):
  1. **Asymmetric one-sided truncation artifact in equity `p_common` (`0.00059` vs. `0.03441`, `test15.py`):** Restricting the `1,830`-shift grid to `common = 1,699` (`off < 8,493`, the 5-region span) excises `131` shifts exclusively from the leading (`-716 .. -66` sessions) band of the 49 US series while retaining all lagging shifts (`+63 .. +718`); `100%` of beating shifts for all eight non-`PLASTIC` models (`62/62` for `MODULAR_SPLIT`) lie in that excised US lead tail. Full-circle US-only (`0.0399`) and regions-only (`0.0318`) probabilities match `p_fall = 0.03441`.
  2. **Post-final-gradient unoptimized structural mutations at `step = 159` (`nets15.py`):** `step % 20 == 19` triggers `net.cycle()` immediately after the final Adam step (`159`) with zero subsequent gradient adaptation, adding `+0.04 * randn` split noise to `70/72` (`val`), `89/96` (`test`), and `83/84` (`crypto`) `MODULAR_SPLIT` members and pruning `1,926`–`2,501` synapses in `SELFSURGERY` directly before evaluation.
  3. **`SELFSURGERY` minimum width floor (`6` vs. `8`) and undocumented synapse pruning (`nets15.py`):** `cut[u.argsort()[-6:]] = False` enforces a floor of `6` active hidden units rather than `8` in `PLAN.txt`, and prunes `10%` of active input synapses by `|w * mean(|g|)|` every 20 steps (`2,111`–`2,332` edges cut).
  4. **Validation cross-entropy vs. AUC inversion (`val15.json`, `nets15.py`):** `MODULAR_SPLIT` won validation cross-entropy (`0.73774` bits) despite ranking 5th of 5 new learners in validation AUC (`0.6147` vs. `0.6209`–`0.6236`) because its frozen `logit(y.mean())` expert anchor without a trainable output bias kept mean validation probability near base rate (`0.2111` vs. `0.2130`, compared with `0.1872`–`0.1896` for the other four architectures).
  5. **Hysteresis `0.2`-band lock-in inside `(0.80, 1.0)` (`data15.py`, `test15.py`, `crypto15.py`):** Without boundary snapping at `1.0`, exposure rebounding into `(0.80, 1.0)` cannot return to `1.0` when unconstrained target returns to `1.0` (`|1.0 - cur| < 0.20`), trapping `889/1,725` (`51.5%`) World decision weeks and `649/2,547` (`25.5%`) Bitcoin days below full investment despite `target = 1.0`.
  6. **Ported Round 12 baseline pathologies on daily crypto (`crypto15.py`, `nets12.py`):** `DENSE` slices `stop = int(0.85 * before)` over raw calendar days including 545 warm-up days and stops at step `49` across all `28/28` members; `PLASTIC` shrinks its 52-week recency buffer to 52 days (`~57x` Adam steps) without rolling logistic recalibration (`1.45`–`1.54` bits lost); and `EVOLUTION` weights `2019` rows `1.78x`–`13.19x` relative to `2020–2025` rows via `years // 10` decade averaging.
  7. **Crypto 545-day warm-up, missing `BCH` in 2020–2021, and transfer attrition (`crypto15.py`, `README.md`):** `diff()` (`1`) + `ewm(min_periods=42)` (`42`) + `expanding(504).median()` (`503`) requires `545` prior days rather than `504`, leaving `BCH` with `0` training rows in `2020` and `2021` (`first finite 2021-05-26`) and excluding `234` short altcoin segments (`477` scored transfer series).
  8. **Structural diagnostic measurement conventions and undocumented constants (`nets15.py`, `info15.py`):** `FASTWEIGHT` records `trace_norm` after an unused 6th Oja step; batch-0 (`1,024` series-major decisions) samples excluded `Market` + 11 US industries on equities and `BTC/ETH/LTC` on crypto; `info15.py` omits `MORPHACT` `inference_parameters` from `summarize()`; and `PLAN.txt` omits minor hypernetwork/Oja/gate scales and feature index `23` dispersion placement.
  9. **Crypto causal prefix scope (`controls15.py`):** `cut-crypto` re-checks the five newly trained Round 15 learners (`36,116` cases, `0.0` diff) without re-running the four newly trained daily crypto baselines (`SWING`, `DENSE`, `PLASTIC`, `EVOLUTION`).
  10. **Float32 archived Round 12 equity logits and shift entry conventions (`test15.py`, `crypto15.py`):** Promoting archived `float32` Round 12 logits before `expit` shifts World terminal wealth by `<= $0.11` (`0` trade or `p`-value changes); exact unbinned year bootstrap agrees to `0.0` on `p_gain`; and circular BTC shifts rotate `lag` leading zero-exposure days while charging `10 bp` initial entry to constant comparators.

## 2. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [recalc15.py](recalc15.py) | Independent standalone second program verifying seals, raw feature tensors, US validation, 1990–2026 equities, 2020–2026 crypto walk-forward, Holm-Bonferroni gates, causal controls, and plasticity summaries |
| [recalc15.json](recalc15.json) | Deterministic verification output and numerical audit record (`0.0` maximum discrepancy across all scores and panels) |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
