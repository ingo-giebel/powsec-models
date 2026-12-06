---
title: "PoW Security Models scenario configuration contract"
document_type: "concept"
status: "current"
version: "0.2.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-06"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models scenario configuration contract

This document specifies the normative configuration contract between scenario JSON files under [configuration](../configuration/README.md), the Draft 2020-12 JSON Schema [scenario.schema.json](../configuration/scenario.schema.json), and the Rust domain structs of `powsec-core`. Under `PSM-REQ-002`, no simulation routine may embed hard-coded tuning literals; every parameter below is explicitly supplied by configuration with a documented physical unit and validation domain.

## 1. Requirement traceability

Table 1 maps every binding requirement (`PSM-REQ-001` through `PSM-REQ-008`) of [BINDING-REQUIREMENTS](../BINDING-REQUIREMENTS.md) to its owning section in [CONCEPT](CONCEPT.md), its RFC 6901 JSON Pointer in `scenario.schema.json` (or `"none"` when the requirement governs code/archive structure rather than scenario parameters), and the exact verification layer (`structural` JSON Schema under `ENG-036` at `M0`, `runtime` Rust loader checks planned for `M2`, or `compile/archive` checks).

**Table 1.** Traceability from binding requirements to owning concept sections, schema pointers, and verification layers. `Requirement and concept` names the invariant and its owning section, `Schema pointer` gives the RFC 6901 JSON Pointer in `scenario.schema.json`, and `Verification layer and obligation` distinguishes structural schema checks from `M2` runtime and compile/archive checks.

| Requirement and concept | Schema pointer | Verification layer and obligation |
|---|---|---|
| `PSM-REQ-001` ([CONCEPT](CONCEPT.md) §2.1) | `none` (crate/lint invariant) | **Compile/lint (`M0`+):** enforced via `unsafe_code = "forbid"` and Clippy `unwrap_used`/`expect_used`/`panic = "deny"` across `programs/rust/` |
| `PSM-REQ-002` ([CONCEPT](CONCEPT.md) §§2.1, 3) | `/` (`additionalProperties: false`) | **Structural (`M0`) + compile (`M0`+):** closed JSON Schema objects reject unknown keys and require explicit numeric fields; Rust library types expose no production `Default` tuning literals |
| `PSM-REQ-003` ([CONCEPT](CONCEPT.md) §4; [PROVENANCE](../legacy/PROVENANCE.md)) | `none` (archival invariant) | **Archive/provenance (`M0`+):** frozen `v1.2.0` scripts, CSVs, vector PDFs, and `paper.pdf` pinned by SHA-256 in `legacy/PROVENANCE.md` against tag `v1.2.0` (`dc836b1`) |
| `PSM-REQ-004` ([CONCEPT](CONCEPT.md) §2.3) | `/properties/engine1_daa` | **Structural (`M0`):** `target_block_seconds > 0`, `epoch_blocks` in `[1, 2^32 - 1]`, `min_downward_retarget_factor` in `(0, 1]`, `max_upward_retarget_factor >= 1`; **Runtime (`M2`):** finite product/quotient checks and step-size bound |
| `PSM-REQ-005` ([CONCEPT](CONCEPT.md) §§2.2, 2.5) | `/properties/engine2_miners`, `/properties/exogenous_factors` | **Structural (`M0`):** non-empty `cohorts[]` with positive `efficiency_j_per_th`, explicit tariffs/strikes, covenants, AI haircut `[0, 1]`, and correlation `[-1, 1]`; **Runtime (`M2`):** unique `cohort_id` |
| `PSM-REQ-006` ([CONCEPT](CONCEPT.md) §2.6) | `/properties/engine3_pool_governance` | **Structural (`M0`):** non-empty `pools[]` with `nominal_share` in `(0, 1]`, `beneficial_entity_id`, Stratum V2 share `[0, 1]`, and `activation_threshold` in `(0, 1]`; **Runtime (`M2`):** unique `pool_id` and `abs(sum(nominal_share) - 1.0) <= 1e-6` |
| `PSM-REQ-007` ([CONCEPT](CONCEPT.md) §2.7) | `/properties/engine5_liquidity_cascade` | **Structural (`M0`):** positive initial price and ADV, `depth_floor_fraction` in `(0, 1]`, bounded OTC capacity, ETF/basis sensitivities, and `corporate_treasuries[]` thresholds; **Runtime (`M2`):** unique `entity_id` |
| `PSM-REQ-008` ([CONCEPT](CONCEPT.md) §§2.1, 3) | `/properties/simulation` | **Structural (`M0`):** `seed_hex` matches `^[0-9a-f]{64}$`, `dataset_manifest_sha256` matches `^[0-9a-f]{64}$` or `"synthetic-unpinned"`, positive path and Sobol counts; **Runtime (`M2`):** deterministic `ChaCha20Rng` replay and emitted provenance hashes |

## 2. Top-level scenario structure and physical units

Every scenario file declares `"$schema": "scenario.schema.json"` (validated automatically under `ENG-036`) and contains seven required top-level blocks summarized in Table 2.

**Table 2.** Scenario configuration sections and runtime cross-field invariants. `Section` names the JSON object key, `Physical unit scope` summarizes the primary SI or financial units, and `Runtime cross-field checks` states invariants enforced beyond single-field JSON Schema bounds.

| Section | Physical unit scope | Runtime cross-field checks |
|---|---|---|
| `simulation` | `256-bit hex` seed, path count, `days`, `hours`, `SHA-256` | `time_step_hours * 3600 <= (epoch_blocks * target_block_seconds) / max_upward_retarget_factor` |
| `exogenous_factors` | Annualized log drift/volatility (`1/yr`), correlation `[-1, 1]` | Positive volatilities and real Cholesky factor $\sqrt{1 - \rho^2}$ |
| `engine1_daa` | Seconds (`s`), `blocks`, `EH/s`, `BTC/block`, dimensionless clamps | `min_downward_retarget_factor <= 1.0 <= max_upward_retarget_factor` |
| `engine2_miners` | `EH/s`, `J/TH` (`MW` per `EH/s`), `USD/MWh`, `USD/day`, `BTC` | Unique `cohort_id` across `cohorts[]`; non-negative curtailment strikes and cash covenants |
| `engine3_pool_governance` | Pool/entity shares `[0, 1]`, `blocks`, `BTC/block` | Unique `pool_id`; `abs(sum(nominal_share) - 1.0) <= 1e-6` |
| `engine4_fee_thermostat` | Weight units (`WU`), `sat/vB`, `tx/s`, dimensionless elasticities | `mempool_eviction_limit_wu >= block_weight_limit_wu`; `inscription_fee_elasticity > monetary_fee_elasticity > 0` |
| `engine5_liquidity_cascade` | `USD`, `USD/day`, `BTC`, `1/day`, `mNAV` and `LTV` ratios | Unique `entity_id` across `corporate_treasuries[]`; `depth_floor_fraction` in `(0, 1]` |

Subsections 2.1 through 2.7 list the exact parameter keys of each configuration block:

### 2.1 Simulation control (`simulation`)

`seed_hex` (`64` lowercase hex characters initializing `ChaCha20Rng`), `monte_carlo_paths` (`integer >= 1`), `horizon_days` (`days > 0`), `time_step_hours` (`hours` in `(0, 24]`), `sobol_samples` (`integer >= 16` base sample count for Saltelli/Jansen Sobol indices), and `dataset_manifest_sha256` (`64`-hex digest or `"synthetic-unpinned"`).

### 2.2 Exogenous jump-diffusion factors (`exogenous_factors`)

`btc_drift_annual`, `btc_vol_annual`, `ai_equity_drift_annual`, `ai_equity_vol_annual`, `correlation_btc_ai_equity`, `jump_intensity_per_year`, `jump_mean_log_btc`, `jump_std_log_btc`, and `ai_cojump_beta`.

### 2.3 Consensus difficulty schedule (`engine1_daa`)

`target_block_seconds`, `epoch_blocks`, `min_downward_retarget_factor`, `max_upward_retarget_factor`, `initial_difficulty`, `initial_equilibrium_hashrate_ehs`, `block_subsidy_btc`, `confirmation_depth_blocks`, and `attacker_margin_epsilon`.

### 2.4 Miner fleet and AI/HPC balance sheets (`engine2_miners`)

Each entry of `cohorts[]` specifies `cohort_id`, `installed_hashrate_ehs`, `efficiency_j_per_th`, `power_tariff_usd_per_mwh`, `curtailment_credit_usd_per_mwh`, `fixed_opex_usd_per_day`, `debt_service_usd_per_day`, `min_cash_covenant_usd`, `initial_cash_usd`, `initial_btc_treasury`, `ai_hpc_revenue_usd_per_day`, `ai_counterparty_factor_threshold`, `ai_counterparty_haircut`, `equity_beta_btc`, `equity_beta_ai`, and `refinancing_max_equity_drawdown`.

### 2.5 Pool concentration and signaling governance (`engine3_pool_governance`)

`censorship_horizon_blocks`, `soft_fork_signaling` (`activation_threshold`, `signaling_window_blocks`, `inscription_fee_loss_fraction`, and `miner_switching_penalty_btc_per_block`), and `pools[]` (`pool_id`, `nominal_share`, `beneficial_entity_id`, `stratum_v2_job_negotiation_share`, and `ideological_utility_btc_per_block`).

### 2.6 Congested fee-market thermostat (`engine4_fee_thermostat`)

`block_weight_limit_wu`, `mempool_eviction_limit_wu`, `min_relay_fee_sat_per_vb`, `reference_fee_sat_per_vb`, `congestion_exponent_kappa`, `monetary_tx_weight_wu`, `inscription_tx_weight_wu`, `base_monetary_arrival_tx_per_sec`, `base_inscription_arrival_tx_per_sec`, `monetary_fee_elasticity`, and `inscription_fee_elasticity`.

### 2.7 Panic-liquidity and institutional/treasury cascade (`engine5_liquidity_cascade`)

`initial_btc_price_usd`, `normal_daily_adv_usd`, `depth_floor_fraction`, `volatility_depth_decay_alpha`, `velocity_depth_decay_beta`, `permanent_impact_gamma`, `temporary_impact_eta`, `temporary_impact_exponent_nu`, `temporary_reversion_rate_per_day`, `otc_max_inventory_btc`, `otc_eligible_flow_fraction`, `otc_replenishment_btc_per_day`, `etf_initial_aum_btc`, `etf_outflow_return_sensitivity`, `basis_unwind_btc_per_annual_pct`, `narrative_shock_liquidation_btc`, `derivatives_open_interest_btc`, `derivatives_cascade_drawdown_trigger`, and `corporate_treasuries[]` (`entity_id`, `btc_holdings`, `cost_basis_usd_per_btc`, `convertible_debt_usd`, `initial_mnav_multiple`, `index_exclusion_equity_outflow_usd`, `covenant_mnav_threshold`, `liquidation_ltv_threshold`, and `forced_sale_fraction_per_step`).

## 3. Baseline reference configuration

[baseline-bitcoin-2026.json](../configuration/baseline-bitcoin-2026.json) instantiates `scenario.schema.json` with documented late-2026 Bitcoin network, four-tier miner cohort, pool concentration, fee-market, Spot ETF, and corporate-treasury structural baseline values. It serves as the canonical schema validation target under `ENG-036` during `M0`, while empirical calibration files pinned to primary market and SEC 10-Q/10-K series are added under `data/` in `M1`.
