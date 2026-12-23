---
title: "powsec-cli crate"
document_type: "readme"
status: "current"
version: "0.3.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-23"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# powsec-cli crate

`powsec-cli` owns the safe-Rust command-line runner for PoW Security Models (`v2.1`), exposing deterministic scenario/dataset provenance validation (`validate`), parallel `rayon` coupled Monte Carlo simulation (`simulate`), bijective RQMC Owen-scrambled Sobol global sensitivity analysis (`sobol`), and end-to-end Gate `M3.4` Regime 2 empirical backtesting with Table 3 scorecards, 32-coalition Engine 1–5 Shapley ablation, 3-pillar early-warning validation, and deterministic vector SVG comparison figures (`backtest`), with zero hard-coded tuning constants (`PSM-REQ-001`, `PSM-REQ-002`, `PSM-REQ-008`).

## 1. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
| [Cargo.toml](Cargo.toml) | Package manifest inheriting workspace lint and license policy |
| [src](src) | CLI argument parser, metadata-driven runtime and backtest policy loaders, backtest orchestrator, deterministic SVG renderer, and command handlers |
| [tests](tests) | End-to-end CLI binary, deterministic multi-thread equivalence, and release-seal gate integration tests |

The release-seal gate suite ([release_seal_gate.rs](tests/release_seal_gate.rs)) asserts crate-version uniformity across the workspace, lockfile, mutation-policy release target and Zenodo record; fresh-replay report-seal equality against the manuscript and figures on the reference target; and Figure 1 panel-estimator binding.
