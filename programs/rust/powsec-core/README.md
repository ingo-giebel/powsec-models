---
title: "powsec-core crate"
document_type: "readme"
status: "current"
version: "0.4.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-22"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# powsec-core crate

`powsec-core` owns the pure Rust configuration contracts, consensus difficulty-epoch mechanics, and coupled simulation primitives released in `v2.0.0`.

For `M3` (target `v2.1.0`), the library adds frozen baseline readers, point-in-time disclosure matching, consensus replay, conditioned hindcasts, loss estimates, engine ablations, and early-warning diagnostics. The [powsec-cli backtest](../powsec-cli/README.md) runner applies the [backtest policy](../../../configuration/backtest-policy.json) and writes the scorecards and figures used in the [M4 paper](../../../paper/README.md). The [mutation policy](../../../configuration/mutation-policy.json) maps changed modules to affected tests.

## 1. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [Cargo.toml](Cargo.toml) | Package manifest inheriting workspace lint and license policy |
| [build.rs](build.rs) | Build script capturing the Cargo compiler target triple for `PSM-REQ-008` receipts |
| [src](src) | Pure library source and unit tests for `powsec-core` |
| [tests](tests) | Simulation and backtest integration tests for `powsec-core` |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
