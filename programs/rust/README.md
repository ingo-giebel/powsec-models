---
title: "PoW Security Models Rust root"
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
# PoW Security Models Rust root

This directory is the language root of the primary `rust` implementation in PoW Security Models, holding the workspace manifest, lockfile, toolchain pin, supply-chain policy, and simulation crates (`OD-13`).

## 1. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [Cargo.lock](Cargo.lock) | Locked dependency versions |
| [Cargo.toml](Cargo.toml) | Workspace manifest with strict safety and documentation lints |
| [clippy.toml](clippy.toml) | Clippy settings that admit panicking calls only in tests |
| [deny.toml](deny.toml) | Supply-chain and license policy for `cargo deny check` |
| [powsec-cli](powsec-cli/README.md) | Command-line runner and RQMC Sobol analyzer binary crate |
| [powsec-core](powsec-core/README.md) | Core configuration contracts and PoW simulation primitives |
| [rust-toolchain.toml](rust-toolchain.toml) | Exact Rust toolchain pin with Clippy and rustfmt |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
