---
title: "PoW Security Models Round 20 coupled networks changelog"
document_type: "changelog"
status: "current"
version: "0.2.5"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-30"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models Round 20 coupled networks changelog

This changelog records intentional changes to this directory of PoW Security Models and their consequences.

## CHG-20261230-002

```yaml
id: "CHG-20261230-002"
date: "2026-12-30"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/round-20-coupled-rust/README.md"
breaking: false
```

Corrects the statements named in `review-20261230-02`.

## CHG-20261230-001

```yaml
id: "CHG-20261230-001"
date: "2026-12-30"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/round-20-coupled-rust/README.md"
breaking: false
```

Replaces `"avoids the negative alignment (-0.12 to -0.27)"` beneath Table 2 of [README.md](README.md) (`0.2.4`, `F-05` of `review-20261230-01`) with `"shows less negative alignment (NN1 near zero, NN2 -0.04 to -0.11 at 512/128) than constant_sum and row_l1_contraction (-0.12 to -0.27)"` so the prose agrees with Table 2 and `paper/paper.qmd`.

## CHG-20261229-002

```yaml
id: "CHG-20261229-002"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/round-20-coupled-rust/README.md"
breaking: false
```

Aligns the prose summary beneath Table 2 in [README.md](README.md) with the exact mean `NN1` / `NN2` settling ticks (`4.00 / 4.00` primary, `3.00 / 3.00` at `10k/1M`, `7.32 / 5.65` for `constant_sum`, and `8.00 / 7.08` for `row_l1_contraction`) in [ablation20.json](ablation20.json) and the `-0.12` to `-0.27` cosine alignment range in [results20.json](results20.json).

## CHG-20261229-001

```yaml
id: "CHG-20261229-001"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/round-20-coupled-rust/README.md"
breaking: false
```

Replaces the Round 20 settling-cause summary in [README.md](README.md) with the empirical 32-tick settling and saturating-divisive-normalization speed result across all tested variants in [ablation20.json](ablation20.json) while leaving all sealed files in [HASHES.txt](HASHES.txt) unchanged.

## CHG-20261227-002

```yaml
id: "CHG-20261227-002"
date: "2026-12-27"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/round-20-coupled-rust"
breaking: false
```

Adds [AMENDMENTS.txt](AMENDMENTS.txt) and updates [README.md](README.md) under D-03 Option A while keeping all nine sealed Round 20 files in [HASHES.txt](HASHES.txt) byte-identical: corrects Table 3 full-scale `NN2` counts (`1,065h / 66,457e` matching `topology20.json`) and exact single-step Table 1 drawdown rounding (`-57.3%`, `-44.1%`, `-57.5%`, `-76.0%`), discloses `run20.py:471-473` fractional-position state feedback in the PyTorch baseline, clarifies that archived nested pre-2020 selection exists only for the Ridge and PyTorch comparators while Rust neural settings were fixed before holdout, lists all thirteen parameter overrides of `scale_10k_1m` (`run20.py:58-75`), and documents the three-seed `NN2` disconnected input channels and `NN1` metadata weight-share drop from `paper/figures/coupled-nn-snapshots.json`.

## CHG-20261227-001

```yaml
id: "CHG-20261227-001"
date: "2026-12-27"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/round-20-coupled-rust"
breaking: false
```

Upgrades Round 20 to Wave-2 (`schema_version: "0.2.0"`): fixes Wave-1's 4-tick constant-sum non-settling defect (`0% -> 100.0%` settled across all three cyclic normalization regimes), moves primary training to the complete unmasked `2015-01-02..2019-12-31` window with regularized capacity selected strictly inside nested pre-2020 validation, adds purged expanding walk-forward OOF NN1->NN2 coupling, multi-day Bellman DP teacher variant, exact Almeida-Pineda equilibrium gradient alignment, `u16` CSR L2 footprint reporting (`0.258 MB` primary / `7.087 MB` at `10k/1M` scale), matched 756-day Ridge and PyTorch `STATEFUL_HYSTERESIS_NET` baselines, permuted-target and mask+age+source-ID controls, online vs frozen (`kappa = 0` SHA-256 zero-mutation) tri-comparison, pre-specified 9-test joint Holm inference with `L=21`/`L=63` paired time-block bootstrap, and multi-cutoff (`2021-12-31` and `2022-12-30`) raw-data truncation plus post-cutoff corruption causality proofs. Records the honest negative primary outcome (`Primary passed: False`).

## CHG-20261226-001

```yaml
id: "CHG-20261226-001"
date: "2026-12-26"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/round-20-coupled-rust"
breaking: false
```

Records the plan, source transformations, Rust run orchestration, independent controls and negative primary result for Round 20.
