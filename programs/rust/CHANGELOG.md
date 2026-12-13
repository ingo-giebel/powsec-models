---
title: "PoW Security Models Rust root changelog"
document_type: "changelog"
status: "current"
version: "0.6.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-13"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models Rust root changelog

This changelog records intentional changes in `programs/rust` and their consequences.

## CHG-20261213-002

```yaml
id: "CHG-20261213-002"
date: "2026-12-13"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Completes Gate `M2.1` in `powsec-core` by delivering `scenario_schema` (metadata-driven Draft 2020-12 `scenario.schema.json` validator and RFC 6901 float-leaf pointer resolver with zero hard-coded tuning constants) and `scenario` (`171`-parameter typed `ScenarioConfig` loader, checked MC/Sobol step-evaluation budgets, non-integer residual step-grid tracking, canonical loader normalization of tolerance-perturbed shares, step-zero routed share parity, log-space unconditional Poisson tail check, Sobol coordinate transforms and chain-extremum image verification, and SHA-256 dataset manifest binding; `31/31` unit tests and `3/3` doctests).

## CHG-20261213-001

```yaml
id: "CHG-20261213-001"
date: "2026-12-13"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Delivers Gate `M2.1` Slice 1 in `powsec-core` (`sha256`, `wire_json`, and `dataset` modules), verifying duplicate-key-free UTF-8 JSON parsing, exact integer token extraction, raw-file SHA-256 manifest pins across all three repository manifests and twelve frozen snapshots, exact `schema_version` checks, and Table 4 capability/`BIP-110` cross-record invariants (`21/21` unit tests).

## CHG-20261206-003

```yaml
id: "CHG-20261206-003"
date: "2026-12-06"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Added `ConfigError::ArithmeticUnderflow` in `powsec-core` (`lib.rs`), returning it in `ProtocolScheduleConfig::dilated_epoch_seconds` when a positive epoch duration underflows to zero in IEEE-754 `f64` arithmetic, with unit test `rejects_dilated_epoch_subnormal_underflow` and `Display` coverage (`14/14` tests).

## CHG-20261206-002

```yaml
id: "CHG-20261206-002"
date: "2026-12-06"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust/powsec-core"
breaking: true
```
Removed the production `Default` implementation for `ProtocolScheduleConfig` so explicit, validated scenario configuration is the sole construction path (`PSM-REQ-002`); made `ConfigError` `#[non_exhaustive]` with `Display` and `std::error::Error` implementations; added the `NonPositiveRealizedEpochSeconds` and `ArithmeticOverflow` variants, returning the former for invalid `realized_epoch_seconds` and the latter for non-finite nominal or dilated epoch durations; lowered the leading word of the crate description; and expanded boundary tests for overflow, subnormal, and non-finite inputs.

## CHG-20261206-001

```yaml
id: "CHG-20261206-001"
date: "2026-12-06"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust"
breaking: false
```

Set workspace license to `MIT`, added the initial `powsec-core` crate, and committed `Cargo.lock`.


## CHG-20261205-001

```yaml
id: "CHG-20261205-001"
date: "2026-12-05"
author: "Ingo Giebel"
category: "structure"
scope:
  - "programs/rust"
breaking: false
```

Project Scaffolder initialized the `rust` language root from template revision 0.5.4 of standard set 2.0.1.
