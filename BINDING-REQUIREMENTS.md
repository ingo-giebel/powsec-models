---
title: "PoW Security Models binding requirements"
document_type: "standard"
status: "current"
version: "0.5.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models binding requirements

This document records durable product and architectural requirements for PoW Security Models. Read it before any project task, and obtain an explicit decision from the design authority before departing from a requirement. Only general project invariants and public contract references belong here; never record internal agent assignments, review orderings, chat identifiers, or personal workstation paths.

## 1. Requirements

Table 1 records each binding requirement with a durable architectural rationale. Named issuer tickers in Table 1 are illustrative cohort examples rather than an exhaustive required ticker list.

**Table 1.** Binding requirements. `ID` is a stable reference, `Requirement` states what must hold, and `Rationale` identifies the owning specification, standard, or design decision.

| ID | Requirement | Rationale |
|---|---|---|
| `PSM-REQ-001` | All active `v2.x` simulation models, CLI runners, and calibration pipelines MUST be implemented in safe Rust (`unsafe_code = "forbid"`) under `programs/rust/` with zero `unwrap`, `expect`, or `panic` in non-test code. | Engineering standard and primary-language decision for `v2.0.0` |
| `PSM-REQ-002` | Simulation and analysis code MUST contain zero hard-coded tuning constants: every economic, consensus, liquidity, fleet, and Monte Carlo parameter MUST load from validated configuration or declared scenario metadata with documented defaults. | [CONCEPT](concept/CONCEPT.md) section 3 and reproducibility discipline |
| `PSM-REQ-003` | The `v1.2.0` Python reference scripts, CSV/PDF outputs, and February 2026 manuscript (`DOI: 10.5281/zenodo.18675186`) MUST remain frozen and reproducible under `legacy/` for head-to-head historical-replay backtesting. | [PROVENANCE](legacy/PROVENANCE.md) and [CONCEPT](concept/CONCEPT.md) section 4 (`M3` ex-post backtest contract) |
| `PSM-REQ-004` | Difficulty adjustment MUST be modeled at discrete epoch boundaries (`2016` blocks default) with Poisson block arrivals and epoch-duration dilation under hashrate drops. | [CONCEPT](concept/CONCEPT.md) section 2.3; transient attack windows |
| `PSM-REQ-005` | Miner balance-sheet stress MUST couple Bitcoin hashprice shocks with equity/capital-market and AI/HPC counterparty beta (such as `CORZ`, `WULF`, `IREN` vs. pure-play fleets), curtailment options, debt covenants, and inventory liquidation. | [CONCEPT](concept/CONCEPT.md) section 2.5; December 2026 AI/HPC pivot |
| `PSM-REQ-006` | Pool concentration and protocol governance models MUST distinguish nominal pool share from entity-adjusted control, Stratum V2 job negotiation, and economic miner signaling thresholds calibrated against empirical signaling outcomes (`BIP-110`). | [CONCEPT](concept/CONCEPT.md) section 2.6 |
| `PSM-REQ-007` | Exit cascades MUST model state-dependent liquidity evaporation, OTC bounds, ETF/basis unwinds, corporate treasury index mechanics (`MSTR`/MSCI), and narrative shocks. | [CONCEPT](concept/CONCEPT.md) section 2.7; replaces `v1.2.0` constant-ADV assumptions |
| `PSM-REQ-008` | Every stochastic run MUST accept an explicit `ChaCha` seed and emit provenance metadata (configuration SHA-256, dataset manifest SHA-256, seed, crate version) for deterministic replay. | [CONCEPT](concept/CONCEPT.md) sections 2.1 and 3; reproducibility |

## 2. Known departures

Table 2 records known departures. Keep each departure until its remedy has been applied and verified; do not extend the departure in the meantime.

**Table 2.** Known departures. `Departure` describes the current state, `Requirements and origin` identifies the affected requirements and introducing change, and `Remedy` identifies the correction.

| Departure | Requirements and origin | Remedy |
|---|---|---|
| Legacy Python scripts in `legacy/python-v1/` contain literal scenario constants from `v1.2.0` | `PSM-REQ-002`, retained deliberately under `PSM-REQ-003` (tag `v1.2.0` at `dc836b1`; `4efd0e1`) | Frozen as historical baseline only; replaced by configuration-driven Rust crates in `M2` |

## 3. Use

In designs and plans, name the affected requirements and explain how the proposed work keeps them. In reviews, record evidence for every affected requirement and block a change that would depart from one without prior authorization.
