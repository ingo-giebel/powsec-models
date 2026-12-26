---
title: "PoW Security Models Round 20 coupled networks changelog"
document_type: "changelog"
status: "current"
version: "0.2.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models Round 20 coupled networks changelog

This changelog records intentional changes to this directory of PoW Security Models and their consequences.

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
