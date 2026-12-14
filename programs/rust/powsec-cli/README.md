---
title: "powsec-cli crate"
document_type: "readme"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-14"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# powsec-cli crate

`powsec-cli` owns the safe-Rust command-line runner for PoW Security Models (`v2.0`), exposing deterministic scenario/dataset provenance validation (`validate`), parallel `rayon` coupled Monte Carlo simulation (`simulate`), and bijective RQMC Owen-scrambled Sobol global sensitivity analysis (`sobol`) with zero hard-coded tuning constants (`PSM-REQ-001`, `PSM-REQ-002`, `PSM-REQ-008`).

## 1. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
| [Cargo.toml](Cargo.toml) | Package manifest inheriting workspace lint and license policy |
| [src](src) | CLI argument parser, metadata-driven runtime policy loader, and command handlers |
| [tests](tests) | End-to-end CLI binary and deterministic multi-thread equivalence integration tests |
