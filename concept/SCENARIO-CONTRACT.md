---
title: "PoW Security Models scenario configuration contract"
document_type: "concept"
status: "current"
version: "0.5.7"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models scenario configuration contract

This document specifies the normative configuration contract between scenario JSON files under [configuration](../configuration/README.md), the Draft 2020-12 JSON Schema [scenario.schema.json](../configuration/scenario.schema.json) (`schema_version: "0.5.0"`), [dataset-manifest.schema.json](../data/dataset-manifest.schema.json), and the Rust domain structs of `powsec-core`. Under `PSM-REQ-002`, no simulation routine may embed hard-coded tuning literals; every parameter below is explicitly supplied by configuration with a documented physical unit, mathematical symbol in [CONCEPT](CONCEPT.md) (`0.6.5`), and declared validation layer.

## 1. Requirement traceability and validation layers

Scenario acceptance is partitioned cleanly across three complementary verification layers so structural guarantees available at `M0` are never conflated with `M2` parser or runtime invariants:

1. **Parser checks (`M2` Rust scenario loader, Gate `M2.1`):** Strict UTF-8 JSON parsing that rejects duplicate JSON object member names on wire input, rejects fractional float tokens (`2016.0`) on integer fields, and enforces finite IEEE-754 `f64` bounds on all floating-point parameters and derived arithmetic.
2. **Structural JSON Schema (`M0` `ENG-036` + `schema_fixtures`):** Draft 2020-12 validation against [scenario.schema.json](../configuration/scenario.schema.json) enforcing the pinned `$schema` enum (`"scenario.schema.json"` or `"urn:powsec-models:schema:scenario:2"`), independent contract version `schema_version: "0.5.0"`, exact 64-character lowercase hexadecimal lengths (`minLength`/`maxLength: 64`) and newline exclusion (`"not": { "pattern": "[\\r\\n]" }`) on every string identifier, hash, path, and description, `u32` upper bounds (`4294967295`), power-of-two `sobol_samples` enumeration (`16..1048576`), `cohorts.contains` ($H_0 > 0$), closed objects (`additionalProperties: false`), and Draft 2020-12 `allOf` conditional rules (`curtailment_payoff_mode` vs. `curtailment_credit_usd_per_mwh`, `initial_intra_epoch_blocks` vs. `initial_epoch_elapsed_seconds`, `mempool_eviction_limit_wu >= 4000000` when `block_weight_limit_wu >= 4000000`, and `sobol_dimensions[].lower_bound > 0` for `log_uniform_interval` / `positive_increment_above_previous`).
3. **Runtime cross-field invariants (`M2` Rust scenario loader, Gate `M2.1` unit tests):** Cross-field equations and provenance checks enforced before simulation starts, covering step-resolution policy, checked per-mode Monte Carlo and RQMC Sobol step-evaluation budgets, Poisson posterior truncation tail mass (`<= posterior_jump_tail_mass_tol` in log space at load time, plus per-observation conditional posterior tail certification up to `max_posterior_jump_count` in `M3` Stage 0, returning `SimulationError::PosteriorJumpTruncationExceeded` if $N_{J,\max}$ cannot certify), `initial_intra_epoch_blocks < epoch_blocks`, `initial_difficulty >= minimum_difficulty_floor`, $H_0 > 0$, difficulty-implied equilibrium hashrate consistency, unique identifiers, tolerance-checked and canonically loader-normalized routing/pool weights, transaction feasibility, log-price bracket containment, OTC inventory bounds, `sobol_dimensions[]` interval ordering (`lower_bound < upper_bound`), `j > 0` and strict IEEE-754 binary64 ordering for every `positive_increment_above_previous` link (the lower increment must exceed half the largest upward ULP over the propagated predecessor range and the upper sum must be finite; see §2.1), RFC 6901 `target_pointer` resolution and Sobol image validity (global/chain extrema, $2^k$ coupled-group joint vertices for $k \le 10$, and outward-rounded interval branch-and-bound continuum certification of nonlinear coupled step-zero fleet-routing pool-share parity with a reserved $2^{-36}$ absolute binary64 evaluation margin, failing closed if uncertified within the subdivision ceiling), and exact raw-file SHA-256 verification of `dataset_manifest_path`.

Table 1 maps every binding requirement (`PSM-REQ-001` through `PSM-REQ-008`) of [BINDING-REQUIREMENTS](../BINDING-REQUIREMENTS.md) to its owning section in [CONCEPT](CONCEPT.md) (`0.6.5`), its RFC 6901 JSON Pointer in `scenario.schema.json` (or `"none"` when the requirement governs code/archive structure rather than scenario parameters), and its verification layer obligations.

**Table 1.** Traceability from binding requirements to owning concept sections, schema pointers, and verification layers. `Requirement and concept` names the invariant and its owning section, `Schema pointer` gives the RFC 6901 JSON Pointer in `scenario.schema.json`, and `Verification layer and obligation` separates parser, structural, compile/archive, and M2 runtime checks.

| Requirement and concept | Schema pointer | Verification layer and obligation |
|---|---|---|
| `PSM-REQ-001` ([CONCEPT](CONCEPT.md) §2.1) | `none` (crate/lint invariant) | **Compile/lint (`M0`+):** enforced via `unsafe_code = "forbid"` and Clippy `unwrap_used`/`expect_used`/`panic = "deny"` across `programs/rust/` |
| `PSM-REQ-002` ([CONCEPT](CONCEPT.md) §§2.1, 3) | `/` (`additionalProperties: false`) | **Structural (`M0`) + compile (`M0`+):** closed JSON Schema objects reject unknown keys and require explicit numeric fields; Rust library types expose no production `Default` tuning literals |
| `PSM-REQ-003` ([CONCEPT](CONCEPT.md) §4; [PROVENANCE](../legacy/PROVENANCE.md)) | `none` (archival invariant) | **Archive/provenance (`M0`+):** frozen `v1.2.0` scripts, CSVs, vector PDFs, and `paper.pdf` pinned by SHA-256 in `legacy/PROVENANCE.md` against tag `v1.2.0` (`dc836b1`) |
| `PSM-REQ-004` ([CONCEPT](CONCEPT.md) §2.3) | `/properties/engine1_daa` | **M0:** DAA schedule, clamps, floor, `allOf` intra-epoch; **M2:** $b_0 < N_{\text{epoch}}$, $D_0 \ge D_{\min}$, $H^{\text{eq}}_0$ tol, step bound |
| `PSM-REQ-005` ([CONCEPT](CONCEPT.md) §§2.2, 2.5) | `/properties/engine2_miners`, `/properties/exogenous_factors` | **M0:** `cohorts[]` ($H_0 > 0$), `template_entity_id`, `is_dispersed_fleet_bucket`, PPA `allOf`, $\rho$; **M2:** unique `cohort_id`, routing checks |
| `PSM-REQ-006` ([CONCEPT](CONCEPT.md) §2.6) | `/properties/engine3_pool_governance` | **M0:** `pools[]`, `nominal_share`, `is_residual_bucket`, SV2 share, `pre_activation_filters_inscriptions`, `activation_threshold`; **M2:** unique `pool_id`, share sum tol, routed parity, signaling window |
| `PSM-REQ-007` ([CONCEPT](CONCEPT.md) §2.7) | `/properties/engine5_liquidity_cascade` | **M0:** positive price/ADV, log clamps, `min_denominator_*`, `depth_floor_fraction`, ETF/basis/narrative/deriv triggers, `corporate_treasuries[]`; **M2:** unique `entity_id`, log-price bracket, OTC bounds |
| `PSM-REQ-008` ([CONCEPT](CONCEPT.md) §§2.1, 3) | `/properties/simulation` | **M0:** `schema_version: "0.5.0"`, 64-hex `seed_hex`/manifest SHA, `max_blocks_per_step`, `max_step_rng_words`, `sobol_dimensions[]`; **M2:** strict JSON, MC/Sobol budgets, step ceilings, manifest SHA-256 |

## 2. Top-level scenario structure and physical units

Every scenario file declares `$schema` (`"scenario.schema.json"` or `"urn:powsec-models:schema:scenario:2"`, validated automatically under `ENG-036`), `schema_version` (`"0.5.0"`, decoupled from unreleased crate tags), `scenario_id` (`"not": { "pattern": "[\\r\\n]" }`), `description` (`"not": { "pattern": "[\\r\\n]" }`), and seven required top-level parameter blocks summarized in Table 2.

**Table 2.** Scenario configuration sections and runtime cross-field invariants. `Section` names the JSON object key, `Physical unit scope` summarizes the primary SI or financial units, and `Runtime cross-field checks (M2)` states invariants enforced beyond single-field and `allOf` JSON Schema bounds.

| Section | Physical unit scope | Runtime cross-field checks (`M2`) |
|---|---|---|
| `simulation` | `256-bit hex` seed, counts, `days`, `hours`, `SHA-256` | Step bound; MC & Sobol budgets (`§2.1`); `max_blocks_per_step` and `max_step_rng_words` runtime step guards; `sobol_dimensions[]` ordering & RFC 6901 validity; manifest SHA-256 check |
| `exogenous_factors` | Expected level-growth (`1/yr`), diffusion vol (`yr^-1/2`), `[-1, 1]` | Positive finite vols & real $\sqrt{1 - \rho^2}$; load-time Poisson tail & per-step `M3` conditional posterior tail $\le \text{posterior\_jump\_tail\_mass\_tol}$ (`§2.2`) |
| `engine1_daa` | Seconds (`s`), `blocks`, `EH/s`, `BTC/block`, clamps | `c_min <= 1 <= c_max`; `b_0 < epoch_blocks`; `D_0 >= D_min`; $H^{\text{eq}}_0$ tol check (`§2.3`) |
| `engine2_miners` | `EH/s`, `J/TH` (`MW/(EH/s)`), `USD/MWh`, `USD/day`, `BTC` | Unique `cohort_id`; $H_0 > 0$; `initial_revolver_debt_usd <= max_revolver_debt_usd`; `pool_routing_weights` keys match `pools[].pool_id`, row-sum tol check, and loader normalization $W_{i,p}$ |
| `engine3_pool_governance` | Pool/entity shares `[0, 1]`, `blocks`, `BTC/block` | Unique `pool_id`; `abs(sum(nominal_share) - 1.0) <= nominal_share_sum_tol` and canonical loader normalization $\bar{s}_p$; step-0 routed share consistency when $H_0 > 0$; `initial_signaled_blocks_in_window <= signaling_window_blocks` |
| `engine4_fee_thermostat` | Weight units (`WU`), `sat/vB`, `BTC/block`, `tx/s`, elasticities | Eviction `>= W_max`; tx weights `<= W_eff`; clearing fee `>= f_min`; `r_hat_ins_0 <= r_hat_fee_0`; `eta_ins > eta_mon > 0` |
| `engine5_liquidity_cascade` | `USD`, `USD/day`, `BTC`, `1/day`, `pct/yr`, `mNAV` and `LTV` ratios | Unique `entity_id` across `corporate_treasuries[]`; `min_log_price_clamp < ln(initial_btc_price_usd) < max_log_price_clamp`; `otc_initial_inventory_used_btc <= otc_max_inventory_btc` |

Subsections 2.1 through 2.7 specify every parameter key of `scenario.schema.json` (`0.5.0`) with its physical unit, symbol in [CONCEPT](CONCEPT.md) (`0.6.5`), and validation layer:

### 2.1 Simulation control (`simulation`)

The `simulation` block specifies Monte Carlo, Sobol, and provenance parameters:

- `seed_hex` (`64` lowercase hex chars, `#/$defs/hex64`, $K_0$, `M0`): 256-bit master seed for cryptographic `(path, stage, step)` `ChaCha20Rng` keys $K_{m,s,n}$ and `K_sobol,r` key derivation.
- `monte_carlo_paths` (`integer` in `[1, 1000000]`, `M0`): number of independent Monte Carlo trajectories.
- `horizon_days` (`days` in `(0, 3650]`, `M0`): total simulated horizon; non-integer step coverage runs in `M2` with exact residual time tracking.
- `time_step_hours` (`hours` in `(0, 24]`, `M0` + `M2` step-size bound): uniform grid step $\Delta t_h$.
- `max_mc_step_evaluations` (`integer` in `[1, 10000000000]`, `M0` + `M2` checked product bound): hard ceiling on total Monte Carlo `monte_carlo_paths * N_steps` evaluations.
- `max_sobol_step_evaluations` (`integer` in `[1, 100000000000]`, `M0` + `M2` checked product bound): hard ceiling on total RQMC Sobol `sobol_scramble_replicates * sobol_samples * (sobol_dimensions.len() + 2) * sobol_inner_paths * N_steps` evaluations.
- `max_blocks_per_step` (`integer` in `[1, 100000000]`, $K_{\max,\text{step}}$, `M0` + `M2` runtime step guard): deterministic per-step Stage 1/4 block arrival ceiling aborting runaway parameterizations with `SimulationError::StepBlockBudgetExceeded`.
- `max_step_rng_words` (`integer` in `[64, 4294967295]`, $W_{\max,\text{rng}}$, `M0` + `M2` runtime step guard): deterministic per-`(path, stage, step)` `ChaCha20Rng` 32-bit word consumption ceiling aborting with `SimulationError::StepRngWordBudgetExceeded`.
- `sobol_scramble_replicates` (`integer` in `[2, 256]`, $R_{\text{scram}}$, `M0`): independent Owen-scramble digital-net replicates for approximate replicate-based conditional RQMC intervals across valid scrambles $\mathcal{R}_{\text{valid}}$ with deterministic mixed-null handling ($R_{\text{valid}} = 0, 1, \ge 2$).
- `sobol_samples` (`integer` power of two in `{16, 32, ..., 1048576}`, $N_{\text{sobol}}$, `M0` `enum`): Owen-scrambled Saltelli/Jansen base sample count.
- `sobol_inner_paths` (`integer` in `[1, 100000]`, $M_{\text{inner}}$, `M0`): inner common-random-number Monte Carlo paths per Sobol design point.
- `sobol_estimand` (`enum` `"hashrate_survival_exceedance" | "peak_epoch_duration_seconds" | "max_log_price_drawdown"`, $g(\mathbf{u})$, `M0`): scalar conditional estimand decomposed by Sobol sensitivity.
- `sobol_critical_hashrate_fraction` (dimensionless in `(0, 1]`, $\theta_{\text{crit}}$, `M0`): survival threshold ratio for `hashrate_survival_exceedance`.
- `sobol_zero_variance_tol` (dimensionless in `(0, 1e-6]`, $\varepsilon_{\text{sobol}}$, `M0`): variance floor below which Sobol indices emit `null`.
- `sobol_dimensions[]` (`minItems: 1`, `maxItems: 32`, `M0` + `M2` uniqueness, interval ordering, `j > 0` for `positive_increment_above_previous`, RFC 6901 resolution, and image validity): each entry specifies:
  - `dimension_id` (`#/$defs/slug_id`, `M0` + `M2` uniqueness).
  - `target_pointer` (RFC 6901 JSON Pointer under `exogenous_factors` or `engine1..engine5`, `M0` + `M2` resolution).
  - `transform_kind` (`enum` `"uniform_interval" | "log_uniform_interval" | "positive_increment_above_previous"`, `M0` `allOf` + `M2` `j > 0`).
  - `lower_bound` (`number`, $a_j$, `M0` `allOf` `> 0` for `log_uniform_interval`/`positive_increment_above_previous` + `M2` `< upper_bound`). For `positive_increment_above_previous`, `M2` additionally requires $a_j > \frac{1}{2} \max(\Delta^+(p_{\min,j-1}), \Delta^+(p_{\max,j-1}))$, where $[p_{\min,j-1}, p_{\max,j-1}]$ is the propagated predecessor range and $\Delta^+(x) = \operatorname{nextUp}(x) - x$ is the upward IEEE-754 binary64 spacing. The strict inequality excludes ties that can round back to the predecessor.
  - `upper_bound` (`number`, $b_j$, `M0` + `M2` `> lower_bound` and transformed image validity). For `positive_increment_above_previous`, `M2` requires a finite binary64 upper sum $p_{\max,j-1} + b_j$ and propagates $[p_{\min,j-1} + a_j, p_{\max,j-1} + b_j]$ to the next link. Both interval transforms reset the range to $[a_j, b_j]$.
- `dataset_manifest_path` (`#/$defs/manifest_rel_path` matching `^data/[a-z0-9][a-z0-9._/-]{2,120}\.json$` without `..` or `[\r\n]`, `M0` + `M2` schema check against [dataset-manifest.schema.json](../data/dataset-manifest.schema.json), plus `M3` pre-cutoff empirical calibration check via `verify_ex_ante_calibration_scenario` / `load_verified_ex_ante_scenario_file` requiring `dataset_mode == "empirical"`, `cutoff_utc <= max_cutoff_utc`, and complete six-table `M1` coverage): repository-relative path to the pinned dataset manifest.
- `dataset_manifest_sha256` (`#/$defs/hex64`, unconditional 64-character lowercase hexadecimal SHA-256 digest, `M0` + `M2` raw-file digest check against `dataset_manifest_path`): dataset provenance pin (`PSM-REQ-008`, zero unpinned sentinel strings).

### 2.2 Exogenous jump-diffusion factors (`exogenous_factors`)

The `exogenous_factors` block specifies the bivariate jump-diffusion process parameters:

- `btc_drift_annual` (`1/yr` in `[-5, 5]`, $\mu_P$, `M0`): compensated expected BTC spot level-growth rate.
- `btc_vol_annual` (`yr^-1/2` in `(0, 5]`, $\sigma_P$, `M0`): annualized BTC diffusion volatility.
- `ai_equity_drift_annual` (`1/yr` in `[-5, 5]`, $\mu_F$, `M0`): compensated expected AI/HPC equity factor level-growth rate.
- `ai_equity_vol_annual` (`yr^-1/2` in `(0, 5]`, $\sigma_F$, `M0`): annualized AI/HPC factor diffusion volatility.
- `correlation_btc_ai_equity` (dimensionless in `[-1, 1]`, $\rho$, `M0` + `M2` Cholesky check): instantaneous diffusion correlation.
- `jump_intensity_per_year` (`1/yr` in `[0, 100]`, $\lambda_J$, `M0`): Poisson co-jump arrival intensity.
- `jump_mean_log_btc` (dimensionless in `[-2, 2]`, $\mu_J$, `M0`): mean of normal BTC log-jump size.
- `jump_std_log_btc` (dimensionless in `[0, 2]`, $\sigma_J$, `M0`): standard deviation of normal BTC log-jump size.
- `ai_cojump_beta` (dimensionless in `[-5, 5]`, $\beta_{J,\text{AI}}$, `M0`): AI/HPC factor multiplier on BTC log-jumps.
- `max_posterior_jump_count` (`integer` in `[16, 1024]`, $N_{J,\max}$, `M0` + `M2` load-time & per-observation `M3` guard): hard upper cap for adaptive per-observation `M3` conjugate Poisson-Gaussian posterior support expansion (aborting deterministically with `SimulationError::PosteriorJumpTruncationExceeded` if $N_{J,\max}$ cannot certify `posterior_jump_tail_mass_tol`).
- `posterior_jump_tail_mass_tol` (dimensionless in `(0, 1e-6]`, $\varepsilon_{\text{jump,tail}}$, `M0` + `M2` check): maximum tolerated tail probability bounding **both** the load-time unconditional Poisson tail (evaluated in log space) **and** the per-observation omitted conditional posterior mass $\overline{B}_{N_t} / (A_{N_t}(y_t) + \overline{B}_{N_t}) \le \varepsilon_{\text{jump,tail}}$ in `M3` Stage 0.

### 2.3 Consensus difficulty schedule (`engine1_daa`)

The `engine1_daa` block specifies protocol difficulty-adjustment and confirmation parameters:

- `target_block_seconds` (`s` in `(0, 86400]`, $\tau_0$, `M0`): nominal protocol target block interval.
- `epoch_blocks` (`blocks` integer in `[1, 2^32 - 1]`, $N_{\text{epoch}}$, `M0`): blocks per difficulty epoch.
- `min_downward_retarget_factor` (dimensionless in `(0, 1]`, $c_{\min}$, `M0`): downward retarget clamp.
- `max_upward_retarget_factor` (dimensionless in `[1, 1000]`, $c_{\max}$, `M0`): upward retarget clamp.
- `minimum_difficulty_floor` (dimensionless in `[1, 1e18]`, $D_{\min}$, `M0`): protocol minimum difficulty floor.
- `initial_difficulty` (dimensionless in `[1, 1e24]`, $D_0$, `M0` + `M2` `>= minimum_difficulty_floor`): authoritative step-zero network difficulty.
- `initial_equilibrium_hashrate_ehs` (`EH/s` in `(0, 1e9]`, `M0` + `M2` consistency check): declared step-zero equilibrium hashrate checked against $H^{\text{eq}}_0 = D_0 \cdot 2^{32} / (\tau_0 \cdot 10^{18})$.
- `equilibrium_hashrate_rel_tol` (dimensionless in `(0, 0.01]`, `M0` + `M2` check): allowed relative discrepancy between `initial_equilibrium_hashrate_ehs` and $H^{\text{eq}}_0$.
- `initial_intra_epoch_blocks` (`blocks` integer in `[0, 2^32 - 2]`, $b_0$, `M0` `allOf` + `M2` `< epoch_blocks`): opening intra-epoch block counter.
- `initial_epoch_elapsed_seconds` (`s` in `[0, 1e12]`, $\tau_{\text{epoch},0}$, `M0` `allOf`): opening intra-epoch elapsed wall time (`0.0` iff `initial_intra_epoch_blocks == 0`, strictly positive otherwise).
- `block_subsidy_btc` (`BTC/block` in `[0, 50]`, $S_{\text{sub}}$, `M0`): coinbase subsidy per block.
- `confirmation_depth_blocks` (`blocks` integer in `[1, 2^32 - 1]`, $z$, `M0`): confirmation depth for latency metrics.
- `attacker_margin_epsilon` (dimensionless in `(0, 1]`, $\varepsilon_{\text{att}}$, `M0`): positive hash-rate security margin.

### 2.4 Miner fleet and AI/HPC balance sheets (`engine2_miners`)

Top-level `engine2_miners` keys:
- `pool_routing_row_sum_tol` (dimensionless in `(0, 0.001]`, `M0` + `M2` row-sum tolerance around `1.0`).
- `cohorts[]` (`minItems: 1`, `contains` at least one cohort with `initial_active_fraction > 0`, `M0` + `M2` unique `cohort_id` and $H_0 > 0$): each cohort specifies:
  - `cohort_id` (`#/$defs/slug_id`, `M0` + `M2` uniqueness).
  - `template_entity_id` (`#/$defs/slug_id`, $g(i)$, `M0`): beneficial template-controlling entity slug for cohort-negotiated Stratum V2 hashrate.
  - `is_dispersed_fleet_bucket` (`boolean`, $\text{disp}(i)$, `M0`): `true` if cohort represents dispersed anonymous capacity evaluated under residual HHI bounds when using Stratum V2.
  - `installed_hashrate_ehs` (`EH/s > 0`, $h^{\max}_i$, `M0`).
  - `initial_active_fraction` (dimensionless in `[0, 1]`, $h^{\text{act}}_{i,0} / h^{\max}_i$, `M0`).
  - `efficiency_j_per_th` (`J/TH > 0`, numerically `MW/(EH/s)`, $\eta_i$, `M0`).
  - `curtailment_payoff_mode` (`enum` `"avoided_tariff_only" | "additive_credit" | "strike_replacement"`, `M0` `allOf`): PPA curtailment rule.
  - `power_tariff_usd_per_mwh` (`USD/MWh > 0`, $c^{\text{elec}}_i$, `M0`).
  - `power_tariff_half_width_usd_per_mwh` (optional finite USD/MWh, default `0.0`): nonnegative and strictly below the tariff and the mode-specific cutoff (also below the strike under `strike_replacement`). Zero preserves step dispatch. For positive width `d`, set `U(R) = clip((R - cutoff + d)/(2d), 0, 1)` and project opening utilization onto `[U(R - hysteresis), U(R)]`. The cheapest active tranche pays `tariff - d + d * utilization`; strike replacement still pays for the full band. See [CONCEPT](CONCEPT.md) §2.5.
  - `curtailment_credit_usd_per_mwh` (`USD/MWh >= 0`, $c^{\text{curt}}_i$, `M0` `allOf`: `0.0` under `avoided_tariff_only`, strictly `> 0.0` under `additive_credit` or `strike_replacement`).
  - `restart_hysteresis_usd_per_mwh` (`USD/MWh` in `[0, 500]`, $\delta^{\text{hyst}}_i$, `M0`).
  - `operating_btc_liquidation_fraction` (dimensionless in `[0, 1]`, $\theta^{\text{sell,op}}_i$, `M0`).
  - `fixed_opex_usd_per_day` (`USD/day >= 0`, $\operatorname{Opex}^{\text{fix}}_i$, `M0`).
  - `debt_service_usd_per_day` (`USD/day >= 0`, $D^{\text{serv}}_i$, `M0`).
  - `min_cash_covenant_usd` (`USD >= 0`, $C^{\min}_i$, `M0`).
  - `initial_cash_usd` (`USD >= 0`, $C_{i,0}$, `M0`).
  - `initial_btc_treasury` (`BTC >= 0`, $B_{i,0}$, `M0`).
  - `initial_revolver_debt_usd` (`USD >= 0`, $L^{\text{miner}}_{i,0}$, `M0` + `M2` `<= max_revolver_debt_usd`).
  - `max_revolver_debt_usd` (`USD >= 0`, $L^{\max}_i$, `M0`).
  - `ai_hpc_revenue_usd_per_day` (`USD/day >= 0`, $R^{\text{AI}}_i$, `M0`).
  - `ai_counterparty_factor_threshold` (dimensionless in `[0, 1]`, $\theta_{\text{cp},i}$, `M0`).
  - `ai_counterparty_haircut` (dimensionless in `[0, 1]`, $\xi_i$, `M0`).
  - `equity_beta_btc` (dimensionless in `[-5, 5]`, $\beta_{i,\text{BTC}}$, `M0`).
  - `equity_beta_ai` (dimensionless in `[-5, 5]`, $\beta_{i,\text{AI}}$, `M0`).
  - `refinancing_max_equity_drawdown` (log-drawdown in `(0, 5]`, $\delta_{\text{refi},i}$, `M0`).
  - `pool_routing_weights` (`pool_id -> [0, 1]`, $W_{i,p}$, `M0` + `M2` key-set equality with `pools[].pool_id`, row-sum tolerance `pool_routing_row_sum_tol`, and canonical loader normalization $W_{i,p} = W^{\text{raw}}_{i,p} / \sum_q W^{\text{raw}}_{i,q}$).

### 2.5 Pool concentration and signaling governance (`engine3_pool_governance`)

The `engine3_pool_governance` block specifies pool concentration, soft-fork signaling, and filtering parameters:

- `censorship_horizon_blocks` (`blocks` integer in `[1, 2^32 - 1]`, $k_{\text{cens}}$, `M0`).
- `nominal_share_sum_tol` (dimensionless in `(0, 0.001]`, `M0` + `M2` sum check).
- `soft_fork_signaling`:
  - `activation_threshold` (dimensionless in `(0, 1]`, $\theta_{\text{act}}$, `M0`).
  - `signaling_window_blocks` (`blocks` integer in `[1, 52560]`, $W_{\text{sig}}$, `M0` + `M2`).
  - `initial_signaled_blocks_in_window` (`blocks` integer in `[0, 52560]`, `M0` + `M2` `<= signaling_window_blocks`).
  - `inscription_fee_loss_fraction` (dimensionless in `[0, 1]`, $\psi_{\text{filter}}$, `M0`).
  - `miner_switching_penalty_btc_per_block` (`BTC/winning block >= 0`, $c^{\text{switch}}_p$, `M0`).
- `pools[]` (`minItems: 1`, `M0` + `M2` unique `pool_id` and step-0 routed share parity):
  - `pool_id` (slug, `M0` + `M2` uniqueness).
  - `nominal_share` (dimensionless in `(0, 1]`, $\bar{s}_p$, `M0` + `M2` sum check and canonical loader normalization $\bar{s}_p = \bar{s}^{\text{raw}}_p / \sum_q \bar{s}^{\text{raw}}_q$).
  - `beneficial_entity_id` (slug, $g(p)$, `M0`).
  - `is_residual_bucket` (`boolean`, $\text{res}(p)$, `M0`).
  - `stratum_v2_job_negotiation_share` (dimensionless in `[0, 1]`, $\theta^{\text{SV2}}_p$, `M0`).
  - `pre_activation_filters_inscriptions` (`boolean`, $p \in \mathcal{P}_{\text{filter}}$, `M0`).
  - `ideological_utility_btc_per_block` (`BTC/winning block >= 0`, $u^{\text{ideo}}_p$, `M0`).

### 2.6 Congested fee-market thermostat (`engine4_fee_thermostat`)

The `engine4_fee_thermostat` block specifies block capacity, mempool eviction, fee EMA, and arrival elasticity parameters:

- `block_weight_limit_wu` (`WU` integer in `[8000, 100000000]`, $W_{\max}$, `M0` `allOf` + `M2`).
- `reserved_header_coinbase_wu` (`WU` integer in `[0, 4000]`, $W_{\text{res}}$, `M0`; defines $W_{\text{eff}} = W_{\max} - W_{\text{res}}$).
- `mempool_eviction_limit_wu` (`WU` integer in `[8000, 100000000000]`, $W_{\text{evict}}$, `M0` `allOf` `>= 4000000` when `block_weight_limit_wu >= 4000000` + `M2` general `>= block_weight_limit_wu`).
- `min_relay_fee_sat_per_vb` (`sat/vB` in `(0, 10000]`, $f_{\min}$, `M0`).
- `reference_fee_sat_per_vb` (`sat/vB` in `(0, 100000]`, $f_{\text{ref}}$, `M0`).
- `initial_clearing_fee_sat_per_vb` (`sat/vB` in `(0, 100000]`, $f_0$, `M0` + `M2` `>= min_relay_fee_sat_per_vb`).
- `monetary_priority_fee_premium` (dimensionless in `[0, 10]`, $\pi_{\text{mon}}$, `M0`).
- `congestion_exponent_kappa` (dimensionless in `(0, 10]`, $\kappa_{\text{fee}}$, `M0`).
- `monetary_tx_weight_wu` (`WU` integer in `[1, 400000]`, $w_{\text{mon}}$, `M0` + `M2` `<= W_eff`).
- `inscription_tx_weight_wu` (`WU` integer in `[1, 3996000]`, $w_{\text{ins}}$, `M0` + `M2` `<= W_eff`).
- `initial_monetary_backlog_wu` (`WU >= 0`, $Q_{\text{mon},0}$, `M0`).
- `initial_inscription_backlog_wu` (`WU >= 0`, $Q_{\text{ins},0}$, `M0`).
- `fee_ema_smoothing_alpha` (dimensionless in `(0, 1]`, $\alpha_{\text{fee}}$, `M0`).
- `initial_expected_total_fee_btc_per_block` (`BTC/block >= 0`, $\hat{r}_{\text{fee},0}$, `M0`).
- `initial_expected_inscription_fee_btc_per_block` (`BTC/block >= 0`, $\hat{r}_{\text{ins},0}$, `M0` + `M2` `<= initial_expected_total_fee_btc_per_block`).
- `base_monetary_arrival_tx_per_sec` (`tx/s` in `[0, 100000]`, $\lambda_{\text{mon},0}$, `M0`).
- `base_inscription_arrival_tx_per_sec` (`tx/s` in `[0, 100000]`, $\lambda_{\text{ins},0}$, `M0`).
- `monetary_fee_elasticity` (dimensionless in `(0, 20]`, $\eta_{\text{mon}}$, `M0` + `M2` ordering).
- `inscription_fee_elasticity` (dimensionless in `(0, 20]`, $\eta_{\text{ins}}$, `M0` + `M2` `inscription_fee_elasticity > monetary_fee_elasticity > 0`).

### 2.7 Panic-liquidity and institutional/treasury cascade (`engine5_liquidity_cascade`)

The `engine5_liquidity_cascade` block specifies price-impact, OTC buffer, Spot ETF, futures basis, derivatives, and corporate-treasury parameters:

- `initial_btc_price_usd` (`USD/BTC` in `(0, 1e8]`, $P_0$, `M0` + `M2` clamp bracket).
- `min_log_price_clamp` (log-price in `[-5, 15]`, $X_{\min}$, `M0` + `M2` `< ln(P_0)`).
- `max_log_price_clamp` (log-price in `[5, 30]`, $X_{\max}$, `M0` + `M2` `> ln(P_0)`).
- `min_denominator_btc` (`BTC` in `(0, 1]`, $\varepsilon_{\text{BTC}}$, `M0`).
- `min_denominator_usd` (`USD` in `(0, 1e6]`, $\varepsilon_{\text{USD}}$, `M0`): positive USD denominator safety floor and absorbing corporate-treasury equity-wipeout threshold. When raw repriced equity falls strictly below $\varepsilon_{\text{USD}}$, set $E^{\text{corp}}_{m,t+\Delta t} \leftarrow 0$; zero equity remains absorbing ([CONCEPT](CONCEPT.md) §2.7).
- `normal_daily_adv_usd` (`USD/day > 0`, $V_0$, `M0`).
- `realized_vol_window_days` (`days` in `(0, 365]`, $W_{\text{vol}}$, `M0`).
- `depth_floor_fraction` (dimensionless in `(0, 1]`, $d_{\min}$, `M0`).
- `volatility_depth_decay_alpha` (dimensionless in `[0, 50]`, $\alpha_{\text{vol}}$, `M0`).
- `velocity_depth_decay_beta` (dimensionless in `[0, 50]`, $\beta_{\text{vel}}$, `M0`).
- `permanent_impact_gamma` (`1/day` in `[0, 10]`, $\gamma_{\text{perm}}$, `M0`): permanent log-price impact coefficient per unit daily effective-ADV sell notional.
- `temporary_impact_eta` (`1/day` in `[0, 50]`, $\eta_{\text{temp}}$, `M0`).
- `temporary_impact_exponent_nu` (dimensionless in `(0, 2]`, $\nu_{\text{imp}}$, `M0`).
- `temporary_reversion_rate_per_day` (`1/day` in `[0, 100]`, $\kappa_{\text{rev}}$, `M0`).
- `initial_temporary_dislocation` (dimensionless log-price offset in `[-5, 5]`, $\psi^{\text{temp}}_0$, `M0`).
- `otc_max_inventory_btc` (`BTC >= 0`, $I_{\text{OTC},\max}$, `M0`).
- `otc_initial_inventory_used_btc` (`BTC >= 0`, $I_{\text{OTC},0}$, `M0` + `M2` `<= otc_max_inventory_btc`).
- `otc_eligible_flow_fraction` (dimensionless in `[0, 1]`, $\omega_{\text{OTC}}$, `M0`).
- `otc_replenishment_btc_per_day` (`BTC/day >= 0`, $\rho_{\text{OTC}}$, `M0`).
- `etf_initial_aum_btc` (`BTC >= 0`, $A^{\text{ETF}}_0$, `M0`).
- `etf_momentum_window_days` (`days` in `(0, 365]`, $W_{\text{mom}}$, `M0`).
- `etf_outflow_return_sensitivity` (`BTC/(day * log-drawdown) >= 0`, $\chi_{\text{ETF}}$, `M0`).
- `etf_proportional_outflow_mode` (optional boolean, default `false`): true changes the preceding coefficient from BTC to fractional hazard per day per unit negative momentum, without division by remaining custody.
- `etf_inflow_return_sensitivity` (optional finite number, default `0.0`, nonnegative): fractional daily hazard per unit positive momentum. For either proportional hazard `k * r`, step quantity is `A * (1 - exp(-k * r * days))` with `r` the relevant positive part. Creations additionally cannot exceed unused capacity.
- `etf_max_aum_btc` (optional finite BTC, defaults to `etf_initial_aum_btc`): cannot be less than initial custody. Redemptions minus creations equal the signed market sale and the negative custody change. Only positive net eligible orders consume OTC headroom. Temporary impact uses the configured `temporary_impact_exponent_nu` in both modes. With inflows enabled, it uses the signed power `sign(v) * |v|^nu` of residual order velocity `v` for both buys and sells. Permanent impact is linear in signed velocity; depth depends on absolute velocity. See [CONCEPT](CONCEPT.md) §2.7. No new random draws occur in either extension.
- `basis_initial_stock_btc` (`BTC >= 0`, $A^{\text{basis}}_0$, `M0`).
- `initial_futures_basis_annual_pct` (`pct/yr` in `[-50, 100]`, $b^{\text{fut}}_0$, `M0`).
- `equilibrium_futures_basis_annual_pct` (`pct/yr` in `[-50, 100]`, $b^{\text{fut}}_{\text{eq}}$, `M0`).
- `basis_reversion_rate_per_day` (`1/day` in `[0, 50]`, $\kappa_{\text{basis}}$, `M0`).
- `basis_return_sensitivity_pct` (`pct/yr` in `[0, 200]`, $\beta_{\text{basis}}$, `M0`).
- `basis_hurdle_annual_pct` (`pct/yr` in `[-10, 50]`, $b^{\text{hurdle}}$, `M0`).
- `basis_unwind_btc_per_annual_pct` (`BTC/(day * pct/yr) >= 0`, $\chi_{\text{basis}}$, `M0`).
- `narrative_shock_intensity_per_year` (`1/yr` in `[0, 100]`, $\lambda_{\text{narr}}$, `M0`).
- `narrative_shock_liquidation_btc` (`BTC >= 0`, $q_{\text{narr}}$, `M0`).
- `derivatives_open_interest_btc` (`BTC >= 0`, $O^{\text{deriv}}_0$, `M0`).
- `derivatives_cascade_drawdown_trigger` (dimensionless in `(0, 1)`, $\theta_{\text{dd}}$, `M0`).
- `maintenance_margin_band` (dimensionless in `(0, 1]`, $b_{\text{maint}}$, `M0`).
- `derivatives_oi_replenishment_rate_per_day` (`1/day` in `[0, 50]`, $\rho_{\text{OI}}$, `M0`).
- `corporate_treasuries[]` (`minItems: 0`, where `[]` disables the corporate-treasury channel, `M0` + `M2` unique `entity_id`):
  - `entity_id` (slug, `M0` + `M2` uniqueness).
  - `btc_holdings` (`BTC > 0`, $B^{\text{corp}}_{m,0}$, `M0`).
  - `cost_basis_usd_per_btc` (`USD/BTC > 0`, informational benchmark only, `M0`).
  - `convertible_debt_usd` (`USD >= 0`, $L^{\text{conv}}_{m,0}$, `M0`).
  - `secured_debt_usd` (`USD >= 0`, $L^{\text{sec}}_{m,0}$, `M0`).
  - `initial_corporate_cash_usd` (`USD >= 0`, $C^{\text{corp}}_{m,0}$, `M0`).
  - `initial_mnav_multiple` (dimensionless `> 0`, $\operatorname{mNAV}^{\text{gross}}_{m,0}$, `M0`).
  - `equity_btc_leverage_beta` (dimensionless in `[0, 5]`, $\beta^{\text{corp}}_m$, `M0`).
  - `index_exclusion_equity_outflow_usd` (`USD >= 0`, $U^{\text{idx,total}}_m$, `M0`).
  - `index_exclusion_start_day` (`days >= 0`, $t^{\text{idx,start}}_m$, `M0`).
  - `index_exclusion_window_days` (`days` in `(0, 365]`, $W_{\text{idx},m}$, `M0`).
  - `index_outflow_equity_impact` (dimensionless in `[0, 10]`, $\gamma_{\text{eq},m}$, `M0`).
  - `covenant_mnav_threshold` (dimensionless `> 0`, $\theta_{\text{mNAV},m}$, `M0`).
  - `liquidation_ltv_threshold` (dimensionless in `(0, 2]`, $\theta_{\text{LTV},m}$, `M0`).
  - `secured_ltv_liquidation_threshold` (dimensionless in `(0, 1]`, $\theta_{\text{sec,LTV},m}$, `M0`).
  - `forced_sale_rate_per_day` (`1/day` in `(0, 20]`, $\lambda^{\text{sale}}_m$, `M0`).

## 3. Baseline reference configuration and fixture suite

[baseline-bitcoin-2026.json](../configuration/baseline-bitcoin-2026.json) instantiates `scenario.schema.json` (`schema_version: "0.5.0"`) with a stationary late-2026 Bitcoin network (`1,150.0 EH/s` total installed capacity with `980.0 EH/s` active across Tiers 1–3 and `tier4-marginal-legacy-asic` initialized at `initial_active_fraction: 0.0`), $D_0$-consistent equilibrium hashrate (`979.968371370667 EH/s`), cohort `template_entity_id` and `is_dispersed_fleet_bucket` metadata, row-normalized `pool_routing_weights` matching `pools[].nominal_share` at step zero, explicit Fee/Liquidity/Treasury parameters, `max_blocks_per_step: 100000`, `max_step_rng_words: 1048576`, `max_posterior_jump_count: 64`, `posterior_jump_tail_mass_tol: 1e-12`, `6` configured `sobol_dimensions` (`sobol_scramble_replicates: 8`, `sobol_samples: 32`, `sobol_inner_paths: 32`) with checked MC/Sobol budgets (`43,200,000 <= 100,000,000` and `283,115,520 <= 500,000,000`), and `dataset_manifest_path: "data/synthetic-baseline-manifest.json"` pinned by exact SHA-256 (`dataset_manifest_sha256`). Alongside [fixtures](../configuration/fixtures/README.md) (`2` valid scenarios including the fast runnable MC + Sobol fixture `valid-calm-stationary-no-treasury.json`, and `9` single-rule negative fixtures), it is continuously verified under `ENG-036` (`schema_fixtures` in [project-manifest.json](../project-manifest.json)) during `M0`, while empirical calibration files pinned to primary market and SEC 10-Q/10-K series are added under [data](../data/README.md) in `M1`.
