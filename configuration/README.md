---
title: "PoW Security Models scenario configuration"
document_type: "readme"
status: "current"
version: "0.8.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models scenario configuration

This directory holds the Draft 2020-12 JSON Schema (`scenario.schema.json`) and baseline scenario configurations governing the coupled five-engine `v2.0` Rust simulation suite under `PSM-REQ-002` and `PSM-REQ-008`. [SCENARIO-CONTRACT](../concept/SCENARIO-CONTRACT.md) defines the mathematical semantics, physical units, and cross-field runtime invariants of each block.

## 1. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [coupled-nn-policy.json](coupled-nn-policy.json) | Round 20 Wave-2 policy (`0.2.0`) for the `coupled-nn` command (2015 full-window primary, `saturating_divisive` settling, purged OOF coupling, grace period, L2 cache budget, and Almeida-Pineda settings) |
| [coupled-nn-policy.schema.json](coupled-nn-policy.schema.json) | Closed Draft 2020-12 neural policy schema (`0.2.0`) embedded in `powsec-core` |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
| [backtest-policy.json](backtest-policy.json) | Documented default Gate `M3.4` backtest execution, ablation, early-warning, and vector SVG rendering policy validated against `backtest-policy.schema.json` |
| [backtest-policy.schema.json](backtest-policy.schema.json) | Draft 2020-12 JSON Schema governing `powsec-cli backtest` operational, statistical, consensus-replay, and Okabe-Ito SVG parameters |
| [baseline-bitcoin-2026.json](baseline-bitcoin-2026.json) | Documented late-2026 Bitcoin baseline scenario validated against `scenario.schema.json` |
| [cli-runtime-policy.json](cli-runtime-policy.json) | Documented default CLI runtime execution policy validated against `cli-runtime-policy.schema.json` |
| [cli-runtime-policy.schema.json](cli-runtime-policy.schema.json) | Draft 2020-12 JSON Schema governing `powsec-cli` loader, thread-pool, conservation, and Sobol confidence parameters |
| [ex-ante-bitcoin-20260217.json](ex-ante-bitcoin-20260217.json) | Strict pre-cutoff (`<= 2026-02-17T23:59:59Z`) ex-ante Bitcoin calibration scenario bound exclusively to `data/empirical-v1-cutoff-20260217-manifest.json` for `M3` Regime 2 structural hindcasts |
| [fixtures](fixtures/README.md) | Positive and negative JSON fixtures wired into `project-manifest.json` `schema_fixtures` (`ENG-036`) |
| [mutation-policy.json](mutation-policy.json) | Change-scoped and affected-test `cargo-mutants` execution policy validated against `mutation-policy.schema.json` |
| [mutation-policy.schema.json](mutation-policy.schema.json) | Draft 2020-12 JSON Schema governing change-scoped `cargo-mutants` scopes, test runners, timeouts, and lane compatibility |
| [scenario.schema.json](scenario.schema.json) | Draft 2020-12 JSON Schema defining all simulation, exogenous-factor, and five-engine parameters |
