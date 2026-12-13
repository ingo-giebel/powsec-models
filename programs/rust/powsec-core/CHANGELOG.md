---
title: "powsec-core changelog"
document_type: "changelog"
status: "current"
version: "0.3.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-13"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# powsec-core changelog

This changelog records intentional changes in `programs/rust/powsec-core` and their consequences.

## CHG-20261213-002

```yaml
id: "CHG-20261213-002"
date: "2026-12-13"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core/src/lib.rs"
  - "programs/rust/powsec-core/src/scenario.rs"
  - "programs/rust/powsec-core/src/scenario_schema.rs"
  - "programs/rust/powsec-core/src/scenario_tests.rs"
breaking: false
```

Adds `scenario_schema` and `scenario` to `powsec-core`, completing Gate `M2.1` (`SCENARIO-CONTRACT.md` §§1–2, `PSM-REQ-002`, `PSM-REQ-008`): metadata-driven `scenario.schema.json` (`0.5.0`) validation with zero hard-coded tuning constants, typed `171`-parameter `ScenarioConfig` decoding, checked Monte Carlo and RQMC Sobol evaluation budgets, canonical loader normalization of tolerance-perturbed routing and nominal shares (`1 + 5e-7`), step-zero routed share parity, log-space unconditional Poisson tail verification, RFC 6901 `sobol_dimensions[]` resolution and chain-extremum image validity, and SHA-256 dataset manifest binding (`31/31` unit tests, `3/3` doctests, `99.42%` function / `91.22%` line coverage).

## CHG-20261213-001

```yaml
id: "CHG-20261213-001"
date: "2026-12-13"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core/src/dataset.rs"
  - "programs/rust/powsec-core/src/lib.rs"
  - "programs/rust/powsec-core/src/sha256.rs"
  - "programs/rust/powsec-core/src/wire_json.rs"
breaking: false
```

Adds Gate `M2.1` foundational modules to `powsec-core`: pure safe-Rust FIPS 180-4 SHA-256 (`sha256`), an RFC 8259 UTF-8 wire-JSON parser rejecting duplicate object keys and fractional float tokens on exact integer fields (`wire_json`, `SCENARIO-CONTRACT.md` §1.1), and `dataset-manifest.schema.json` raw-file SHA-256 verification with exact pinned table `schema_version` compatibility and Table 4 capability/`BIP-110` cross-record checks (`dataset`, `OI-20261213-01`).

## CHG-20261206-001

```yaml
id: "CHG-20261206-001"
date: "2026-12-06"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Initialized `powsec-core` with configuration-driven protocol difficulty-epoch validation, vulnerability-window dilation, and consensus clamp primitives (`PSM-REQ-001`, `PSM-REQ-004`).
