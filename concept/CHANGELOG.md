---
title: "PoW Security Models concept changelog"
document_type: "changelog"
status: "current"
version: "0.4.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-06"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models concept changelog

This changelog records intentional changes in `concept/` and their consequences.

## CHG-20261206-003

```yaml
id: "CHG-20261206-003"
date: "2026-12-06"
author: "Ingo Giebel"
category: "fix"
scope:
  - "concept/SCENARIO-CONTRACT.md"
breaking: false
```

Updated `SCENARIO-CONTRACT.md` (`0.2.0`) Table 1 to cover all eight binding requirements (`PSM-REQ-001`..`008`), link owning sections of `CONCEPT.md` and `legacy/PROVENANCE.md`, and separate `M0` structural JSON Schema validation from `M2` runtime loader and compile/archive checks (`review-20261206-01` `F-16`).

## CHG-20261206-002

```yaml
id: "CHG-20261206-002"
date: "2026-12-06"
author: "Ingo Giebel"
category: "feature"
scope:
  - "concept"
breaking: false
```

Expanded `CONCEPT.md` with explicit state equations, causal intra-step engine ordering, bivariate jump-diffusion shocks, fixed-difficulty capacity vs. total-work DAA mechanics, and exponential log-impact price dynamics, and added `SCENARIO-CONTRACT.md` mapping `PSM-REQ-001`..`008` to `configuration/scenario.schema.json`.

## CHG-20261206-001

```yaml
id: "CHG-20261206-001"
date: "2026-12-06"
author: "Ingo Giebel"
category: "feature"
scope:
  - "concept"
breaking: false
```

Added `CONCEPT.md` specifying the coupled five-engine `v2.0` Rust architecture, zero-magic-number configuration contract, and February-vs.-December 2026 backtest methodology.

## CHG-20261205-001

```yaml
id: "CHG-20261205-001"
date: "2026-12-05"
author: "Ingo Giebel"
category: "structure"
scope:
  - "concept"
breaking: false
```

Project Scaffolder created `concept/` from template revision 0.5.4 of standard set 2.0.1.
