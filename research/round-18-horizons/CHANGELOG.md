---
title: "PoW Security Models Round 18 multi-horizon neural forecasting and asset allocation changelog"
document_type: "changelog"
status: "current"
version: "0.2.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-30"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models Round 18 multi-horizon neural forecasting and asset allocation changelog

This changelog records intentional changes to this directory of PoW Security Models and their consequences.

## CHG-20261230-001

```yaml
id: "CHG-20261230-001"
date: "2026-12-30"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/round-18-horizons/README.md"
breaking: false
```

Corrects the statements named in `review-20261230-02`.

## CHG-20261229-002

```yaml
id: "CHG-20261229-002"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/round-18-horizons/README.md"
breaking: false
```

Describes the known `2020–2026` window as a historical holdout in the methods, results, controls and file index. No sealed program or result changed.

## CHG-20261229-001

```yaml
id: "CHG-20261229-001"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/round-18-horizons/README.md"
breaking: false
```

Clarifies the `[PLAN.txt](PLAN.txt)` contents row in `README.md` so it states that line 1 of `HASHES.txt` records the plan hash without a time rather than claiming a pre-run dated seal.

## CHG-20261228-001

```yaml
id: "CHG-20261228-001"
date: "2026-12-28"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/round-18-horizons/README.md"
breaking: false
```

Clarifies the six planned tests and the historical holdout for the multi-horizon experiment without changing the sealed evidence.

## CHG-20261227-001

```yaml
id: "CHG-20261227-001"
date: "2026-12-27"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/round-18-horizons"
breaking: false
```

Publishes the pre-registered plan, sealed SHA-256 chain, unified step-local prefix-invariant simplex wealth ledger, 5-minute OHLCV bar-volume-weighted price proxy and overnight-intraday return decomposition, strictly pre-2020 nested validation lock across 42 window-horizon cells and nine neural architectures, 2020–2026 out-of-sample holdout evaluation with six Holm-Bonferroni primary tests, nine-axis factorial ablations including the six-coin crypto basket check, and causal truncation and shuffled-target controls for Round 18.

## CHG-20261227-002

```yaml
id: "CHG-20261227-002"
date: "2026-12-27"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/round-18-horizons"
breaking: false
```

Adds additive Wave-2 methodological controls (`wave2_controls18.py`, `wave2_controls18.json`, sealed in `HASHES_WAVE2.txt`, leaving all 12 files in `HASHES.txt` untouched): multi-cutoff (`2019-12-31` and `2022-12-30`) physical raw-archive truncation and extreme post-cutoff corruption invariance (0.0 float64 max abs diff across Round 18 features, scalers, pre-2020 validation scores, forecasts, weights, share/unit holdings, and step-local wealth), paired circular moving time-block bootstrap sensitivity (`10,000` resamples, `L in {21, 63, 126, 252}`) for `STATEFUL_HYSTERESIS_NET(63, 252)`, and a full 22-strategy read-only empirical audit of Round 17's `data17.py:433-494` `is_discrete_weights` whole-path branching.
