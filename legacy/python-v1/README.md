---
title: "PoW Security Models Python v1.2.0 reference modules"
document_type: "readme"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models Python v1.2.0 reference modules

This directory holds the frozen `v1.2.0` Python implementation used to generate the simulation results in *Quantitative Risk Assessment of Bitcoin's Proof-of-Work Security Model* (February 17, 2026; `DOI: 10.5281/zenodo.18675186`). These scripts remain untouched semantically so that `M3` of the `v2.0` roadmap can execute a strict historical-replay backtest comparing February 2026 predictions against November–December 2026 market realizations.

## 1. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [`__init__.py`](__init__.py) | Python package marker for the `v1.2.0` reference scripts |
| [content_pollution.py](content_pollution.py) | `v1.2.0` fee-dampened Ordinals and `OP_RETURN` block-space saturation model |
| [hashrate_concentration.py](hashrate_concentration.py) | `v1.2.0` mining-pool Nakamoto coefficient, HHI, and censorship-cost model |
| [institutional_exit.py](institutional_exit.py) | `v1.2.0` institutional exit cascade simulation with static Almgren-Chriss impact |
| [miner_stress.py](miner_stress.py) | `v1.2.0` miner break-even, capitulation, and continuous partial-DAA stress model |
| [output](output) | Frozen `v1.2.0` CSV data tables and vector PDF plots |
| [requirements.txt](requirements.txt) | Python package dependencies for reproducing `v1.2.0` runs |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
