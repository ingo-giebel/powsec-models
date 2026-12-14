---
title: "powsec-core crate"
document_type: "readme"
status: "current"
version: "0.3.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-14"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# powsec-core crate

`powsec-core` owns the pure Rust configuration contracts, consensus difficulty-epoch mechanics, and coupled simulation primitives of PoW Security Models (`v2.0`).

## 1. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [Cargo.toml](Cargo.toml) | Package manifest inheriting workspace lint and license policy |
| [build.rs](build.rs) | Build script capturing the Cargo compiler target triple for `PSM-REQ-008` receipts |
| [src](src) | Pure library source and unit tests for `powsec-core` |
| [tests](tests) | Coupled multi-stage scenario integration tests for `powsec-core` |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
