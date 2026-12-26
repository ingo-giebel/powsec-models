---
title: "PoW Security Models Rust root"
document_type: "readme"
status: "current"
version: "0.6.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models Rust root

This directory is the language root of the primary `rust` implementation in PoW Security Models, holding the workspace manifest, lockfile, toolchain pin, supply-chain policy, and simulation crates (`OD-13`).

The released `v2.0.0` workspace supplies the coupled engine and Sobol analysis. For the `v2.1.0` target, `M3` adds `powsec-cli backtest` and the [backtest policy](../../configuration/backtest-policy.json) that controls the scorecard, ablations, and early-warning evaluation. The [mutation policy](../../configuration/mutation-policy.json) selects affected tests relative to `v2.0.0`. The [M4 paper](../../paper/README.md) uses the resulting data and figures and documents the replay command.

For `M5`, `powsec-cli coupled-nn --config <PATH> --panel <CSV>` trains two coupled sparse cyclic graphs in `powsec-core` (`u16`-indexed CSR at `6` bytes/synapse, three SHA-256 domain-separated `ChaCha20Rng` streams, three cyclic settling regimes with hidden+output residual and period-2 oscillation checks, protected I/O and grace period, purged expanding walk-forward OOF NN1->NN2 coupling, single-day and multi-day Bellman DP teachers, and exact Almeida-Pineda fixed-point gradient alignment) and emits a deterministic JSON receipt with L2 cache footprint, cryptographic model-state hashes, clocks, and daily balances. Use the [explicit policy](../../configuration/coupled-nn-policy.json) and [round-20-coupled-rust](../../research/round-20-coupled-rust/README.md). The [small configuration](../../configuration/fixtures/coupled-nn-small.json) and [synthetic panel](../../configuration/fixtures/coupled-nn.csv) exercise the entire command without market data.

## 1. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [Cargo.lock](Cargo.lock) | Locked dependency versions |
| [Cargo.toml](Cargo.toml) | Workspace manifest with strict safety and documentation lints |
| [clippy.toml](clippy.toml) | Clippy settings that admit panicking calls only in tests |
| [deny.toml](deny.toml) | Supply-chain and license policy for `cargo deny check` |
| [powsec-cli](powsec-cli/README.md) | Validation, simulation, RQMC Sobol analysis, and empirical backtesting CLI |
| [powsec-core](powsec-core/README.md) | Configuration contracts, PoW simulation, historical replay, scoring, ablation, and warning diagnostics |
| [rust-toolchain.toml](rust-toolchain.toml) | Exact Rust toolchain pin with Clippy and rustfmt |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
