//! Strict 171-parameter scenario configuration loader, canonical share normalizer, Sobol
//! coordinate transformer, and runtime cross-field validator (`SCENARIO-CONTRACT.md` §§1–2,
//! Gate `M2.1`).
//!
//! All structural bounds load from [`ScenarioSchemaContract`] (`configuration/scenario.schema.json`)
//! and all tolerances load from the scenario payload or [`ScenarioLoaderPolicy`], preserving
//! `PSM-REQ-002` (zero hard-coded tuning constants).

use core::fmt;
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::path::Path;

use crate::dataset::{
    DatasetError, DatasetMode, DatasetTableKind, DatasetVerificationPolicy,
    VerifiedDatasetManifest, validate_rfc3339_utc, verify_dataset_manifest_file,
};
use crate::scenario_schema::{
    ScenarioSchemaContract, mutate_wire_number_pointer, validate_safe_rel_json_path,
};
use crate::sha256::sha256_hex;
use crate::wire_json::{WireJsonError, WireJsonValue, parse_wire_json_bytes};
use crate::{ConfigError, ProtocolScheduleConfig};

/// Calendar hours per day (`CONCEPT.md` §2: $\Delta t_{\text{day}} = \Delta t_h / 24$).
const HOURS_PER_DAY: f64 = 24.0;
/// Model hours per standard 365-day year (`CONCEPT.md` §2: $\Delta t_{\text{yr}} = \Delta t_h / 8760$).
const HOURS_PER_YEAR: f64 = 8_760.0;
/// Bitcoin protocol target-1 expected hashes ($2^{32}$, `CONCEPT.md` §2.3).
const HASHES_PER_UNIT_DIFFICULTY: f64 = 4_294_967_296.0;
/// SI metric conversion from hashes/s to exahashes/s ($10^{18}$, `CONCEPT.md` §2.3).
const HASHES_PER_EXAHASH: f64 = 1.0e18;
/// Base matrices `(A, B)` added to `d` radial matrices `A^(1..d)` in Saltelli/Jansen RQMC designs
/// (`CONCEPT.md` §3.2: `(d + 2)` design evaluations per base sample).
const SOBOL_BASE_MATRIX_COUNT: usize = 2;
/// Algorithmic bound on exact vertex enumeration: at most 2^10 = 1,024 corners per constraint.
const MAX_COUPLED_SOBOL_GROUP_DIMS: usize = 10;
/// Algorithmic branch-and-bound ceiling for outward-rounded interval certification of coupled
/// nonlinear Sobol images before failing closed (`4 * 2^10 = 4,096` bisections).
const MAX_SOBOL_INTERVAL_SUBDIVISIONS: usize = 4 << MAX_COUPLED_SOBOL_GROUP_DIMS;
/// Algorithmic absolute share margin ($2^{-36} \approx 1.46 \times 10^{-11}$) added to interval
/// parity enclosures so certification also dominates the binary64 evaluation error of the runtime
/// loader path, not only exact real arithmetic: log-domain interpolation perturbs a transformed
/// input by at most about $2(|\ln a| + |\ln b|)\,\varepsilon \le 3{,}000\,\varepsilon$ relative,
/// step-0 shares in $[0, 1]$ move by at most six times the largest relative input error, and loader
/// normalization, products, sums and the final division add a few hundred ULPs of 1.0 at most.
const SOBOL_PARITY_FLOAT_MARGIN: f64 = f64::EPSILON * 65_536.0;

/// Caller-supplied loader policy specifying the authoritative `scenario.schema.json` path and
/// dataset verification tolerances (`PSM-REQ-002`; no `Default` implementation).
#[derive(Debug, Clone, PartialEq)]
pub struct ScenarioLoaderPolicy {
    /// Repository-relative path to `scenario.schema.json` (e.g. `"configuration/scenario.schema.json"`).
    pub schema_rel_path: String,
    /// Caller-supplied structural depth and dataset verification policy.
    pub dataset_policy: DatasetVerificationPolicy,
}

impl ScenarioLoaderPolicy {
    /// Validates that the caller-supplied loader policy fields are well-formed.
    ///
    /// # Examples
    ///
    /// ```
    /// use powsec_core::dataset::DatasetVerificationPolicy;
    /// use powsec_core::scenario::ScenarioLoaderPolicy;
    ///
    /// let policy = ScenarioLoaderPolicy {
    ///     schema_rel_path: String::from("configuration/scenario.schema.json"),
    ///     dataset_policy: DatasetVerificationPolicy {
    ///         max_json_depth: 16,
    ///         signaling_share_abs_tol: 1.0e-6,
    ///     },
    /// };
    /// assert_eq!(policy.validate(), Ok(()));
    /// ```
    ///
    /// # Errors
    ///
    /// Returns [`ScenarioError::InvalidLoaderPolicy`] if `dataset_policy` is invalid, or
    /// [`ScenarioError::UnsafeRelativePath`] if `schema_rel_path` is empty, absolute, or contains
    /// path traversal.
    pub fn validate(&self) -> Result<(), ScenarioError> {
        if self.dataset_policy.validate().is_err() {
            return Err(ScenarioError::InvalidLoaderPolicy);
        }
        validate_safe_rel_json_path(&self.schema_rel_path)
    }
}

/// Scalar risk functional decomposed by RQMC Sobol global sensitivity (`SCENARIO-CONTRACT.md` §2.1).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum SobolEstimand {
    /// Tail exceedance probability $\mathbb{P}[\min_t H_t / H_0 < \theta_{\text{crit}}]$.
    HashrateSurvivalExceedance,
    /// Maximum realized epoch duration in seconds across the simulated horizon.
    PeakEpochDurationSeconds,
    /// Maximum peak-to-trough log-price drawdown across the simulated horizon.
    MaxLogPriceDrawdown,
}

/// Bijective coordinate transform mapping latent $u_j \in [0, 1]$ into scenario space
/// (`CONCEPT.md` §3.2).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum SobolTransformKind {
    /// Linear map $T_j(\mathbf{u}) = a_j + (b_j - a_j) u_j$.
    UniformInterval,
    /// Log-uniform map $T_j(\mathbf{u}) = a_j (b_j / a_j)^{u_j}$ ($0 < a_j < b_j$).
    LogUniformInterval,
    /// Coupled positive increment $T_j(\mathbf{u}) = T_{j-1}(\mathbf{u}) + a_j + (b_j - a_j) u_j$
    /// ($j > 0$, $0 < a_j < b_j$).
    PositiveIncrementAbovePrevious,
}

/// Single Sobol global sensitivity coordinate specification (`simulation.sobol_dimensions[]`).
#[derive(Debug, Clone, PartialEq)]
pub struct SobolDimensionConfig {
    /// Unique coordinate slug (`dimension_id`).
    pub dimension_id: String,
    /// RFC 6901 JSON Pointer addressing a continuous `number` leaf under `exogenous_factors` or
    /// `engine1_daa..engine5_liquidity_cascade`.
    pub target_pointer: String,
    /// Bijective coordinate transform kind.
    pub transform_kind: SobolTransformKind,
    /// Lower interval (or increment) bound $a_j$.
    pub lower_bound: f64,
    /// Upper interval (or increment) bound $b_j > a_j$.
    pub upper_bound: f64,
}

/// PPA curtailment payoff mode for a miner cohort (`engine2_miners.cohorts[].curtailment_payoff_mode`).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum CurtailmentPayoffMode {
    /// Curtailment avoids `power_tariff_usd_per_mwh` with zero credit (`curtailment_credit_usd_per_mwh == 0.0`).
    AvoidedTariffOnly,
    /// Curtailment avoids tariff and earns positive `curtailment_credit_usd_per_mwh > 0.0`.
    AdditiveCredit,
    /// Fixed-strike PPA resale replacement with `curtailment_credit_usd_per_mwh > 0.0`.
    StrikeReplacement,
}

/// Validated `simulation` section together with derived step-grid and checked evaluation budgets.
#[derive(Debug, Clone, PartialEq)]
pub struct SimulationControlConfig {
    /// 64-character lowercase hex master seed ($K_0$).
    pub seed_hex: String,
    /// Decoded 32-byte master seed $K_0$ for domain-separated `ChaCha20Rng` key derivation.
    pub master_seed: [u8; 32],
    /// Number of independent Monte Carlo trajectories ($M$).
    pub monte_carlo_paths: u32,
    /// Total simulated horizon in days.
    pub horizon_days: f64,
    /// Uniform grid step size $\Delta t_h$ in hours.
    pub time_step_hours: f64,
    /// Total step count $N_{\text{steps}} = \lceil 24 \cdot \text{horizon\_days} / \Delta t_h \rceil \ge 1$.
    pub total_steps: u64,
    /// Exact positive duration in hours of final step $N_{\text{steps}} - 1$ in `(0, time_step_hours]`.
    pub final_step_hours: f64,
    /// Configured Monte Carlo step-evaluation ceiling.
    pub max_mc_step_evaluations: u64,
    /// Checked `monte_carlo_paths * total_steps` evaluation count.
    pub mc_step_evaluations: u64,
    /// Configured RQMC Sobol step-evaluation ceiling.
    pub max_sobol_step_evaluations: u64,
    /// Checked `sobol_scramble_replicates * sobol_samples * (d + 2) * sobol_inner_paths * total_steps`.
    pub sobol_step_evaluations: u64,
    /// Per-step Stage 1/4 block arrival ceiling $K_{\max,\text{step}}$.
    pub max_blocks_per_step: u32,
    /// Per-`(path, stage, step)` `ChaCha20Rng` 32-bit word ceiling $W_{\max,\text{rng}}$.
    pub max_step_rng_words: u32,
    /// Independent Owen-scramble digital-net replicates $R_{\text{scram}}$.
    pub sobol_scramble_replicates: u32,
    /// Power-of-two Sobol base sample count $N_{\text{sobol}}$.
    pub sobol_samples: u32,
    /// Inner common-random-number Monte Carlo paths $M_{\text{inner}}$ per Sobol design point.
    pub sobol_inner_paths: u32,
    /// Selected scalar Sobol estimand $g(\mathbf{u})$.
    pub sobol_estimand: SobolEstimand,
    /// Critical active-hashrate survival threshold ratio $\theta_{\text{crit}}$.
    pub sobol_critical_hashrate_fraction: f64,
    /// Variance floor $\varepsilon_{\text{sobol}}$ below which a scramble emits `null`.
    pub sobol_zero_variance_tol: f64,
    /// Ordered Sobol coordinate definitions ($1 \le d \le 32$).
    pub sobol_dimensions: Vec<SobolDimensionConfig>,
    /// Repository-relative path under `data/` to the pinned dataset manifest.
    pub dataset_manifest_path: String,
    /// Pinned 64-character lowercase hex SHA-256 digest of `dataset_manifest_path`.
    pub dataset_manifest_sha256: String,
}

/// Validated `exogenous_factors` section for Stage 0 bivariate Merton jump-diffusion.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct ExogenousFactorsConfig {
    /// Compensated expected BTC spot level-growth rate $\mu_P$ (`1/yr`).
    pub btc_drift_annual: f64,
    /// Annualized BTC diffusion volatility $\sigma_P$ (`yr^-1/2`).
    pub btc_vol_annual: f64,
    /// Compensated expected AI/HPC equity factor level-growth rate $\mu_F$ (`1/yr`).
    pub ai_equity_drift_annual: f64,
    /// Annualized AI/HPC equity factor diffusion volatility $\sigma_F$ (`yr^-1/2`).
    pub ai_equity_vol_annual: f64,
    /// Instantaneous Brownian correlation $\rho \in [-1, 1]$.
    pub correlation_btc_ai_equity: f64,
    /// Poisson co-jump arrival intensity $\lambda_J$ (`1/yr`).
    pub jump_intensity_per_year: f64,
    /// Mean of normal BTC log-jump size $\mu_J$.
    pub jump_mean_log_btc: f64,
    /// Standard deviation of normal BTC log-jump size $\sigma_J$.
    pub jump_std_log_btc: f64,
    /// AI/HPC co-jump multiplier $\beta_{J,\text{AI}}$ on BTC log-jumps.
    pub ai_cojump_beta: f64,
    /// Hard upper cap $N_{J,\max}$ for adaptive posterior jump truncation.
    pub max_posterior_jump_count: u32,
    /// Maximum tolerated unconditional and conditional jump-tail probability $\varepsilon_{\text{jump,tail}}$.
    pub posterior_jump_tail_mass_tol: f64,
    /// Exact load-time log-space unconditional Poisson tail $\ln \mathbb{P}[J > N_{J,\max}]$ at
    /// full grid step $\Delta t_h$ (`f64::NEG_INFINITY` when $\lambda_J = 0$).
    pub unconditional_poisson_log_tail: f64,
}

/// Validated `engine1_daa` section for discrete difficulty adjustment and epoch dilation.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Engine1DaaConfig {
    /// Nominal protocol block interval $\tau_0$ in seconds.
    pub target_block_seconds: f64,
    /// Blocks per difficulty retarget epoch $N_{\text{epoch}}$.
    pub epoch_blocks: u32,
    /// Lower multiplicative retarget clamp $c_{\min} \in (0, 1]$.
    pub min_downward_retarget_factor: f64,
    /// Upper multiplicative retarget clamp $c_{\max} \ge 1$.
    pub max_upward_retarget_factor: f64,
    /// Protocol minimum difficulty floor $D_{\min} \ge 1$.
    pub minimum_difficulty_floor: f64,
    /// Step-zero consensus difficulty $D_0 \ge D_{\min}$.
    pub initial_difficulty: f64,
    /// Declared step-zero equilibrium hashrate in `EH/s`.
    pub initial_equilibrium_hashrate_ehs: f64,
    /// Derived $H^{\text{eq}}_0 = D_0 \cdot 2^{32} / (\tau_0 \cdot 10^{18})$ in `EH/s`.
    pub derived_initial_equilibrium_hashrate_ehs: f64,
    /// Maximum relative discrepancy $\varepsilon_{\text{eq}}$ between declared and derived $H^{\text{eq}}_0$.
    pub equilibrium_hashrate_rel_tol: f64,
    /// Opening intra-epoch block counter $b_0 < N_{\text{epoch}}$.
    pub initial_intra_epoch_blocks: u32,
    /// Opening intra-epoch elapsed wall time $\tau_{\text{epoch},0}$ in seconds.
    pub initial_epoch_elapsed_seconds: f64,
    /// Protocol coinbase subsidy $S_{\text{sub}}$ in `BTC/block`.
    pub block_subsidy_btc: f64,
    /// Confirmation depth $z$ in blocks.
    pub confirmation_depth_blocks: u32,
    /// Attacker hashrate security margin $\varepsilon_{\text{att}}$.
    pub attacker_margin_epsilon: f64,
}

impl Engine1DaaConfig {
    /// Extracts the core [`ProtocolScheduleConfig`] record validated by `powsec-core`.
    #[must_use]
    pub const fn protocol_schedule(&self) -> ProtocolScheduleConfig {
        ProtocolScheduleConfig {
            target_block_seconds: self.target_block_seconds,
            epoch_blocks: self.epoch_blocks,
            max_upward_retarget_factor: self.max_upward_retarget_factor,
            min_downward_retarget_factor: self.min_downward_retarget_factor,
        }
    }
}

/// Validated miner cohort record (`engine2_miners.cohorts[]`) with canonically normalized
/// `pool_routing_weights`.
#[derive(Debug, Clone, PartialEq)]
pub struct MinerCohortConfig {
    /// Unique miner cohort slug.
    pub cohort_id: String,
    /// Controlling template entity slug when negotiating independent Stratum V2 templates.
    pub template_entity_id: String,
    /// True if dispersed anonymous capacity evaluated under residual HHI bounds under SV2.
    pub is_dispersed_fleet_bucket: bool,
    /// Installed fleet capacity $h^{\text{inst}}_i$ (`EH/s`).
    pub installed_hashrate_ehs: f64,
    /// Step-zero active fraction $\alpha^{\text{init}}_i \in [0, 1]$.
    pub initial_active_fraction: f64,
    /// Fleet energy efficiency (`J/TH`, numerically equal to `MW/(EH/s)`).
    pub efficiency_j_per_th: f64,
    /// PPA curtailment payoff rule.
    pub curtailment_payoff_mode: CurtailmentPayoffMode,
    /// All-in electricity tariff $c^{\text{elec}}_i$ (`USD/MWh`).
    pub power_tariff_usd_per_mwh: f64,
    /// Half-width of uniform marginal tariff dispersion (USD/MWh); zero selects step dispatch.
    pub power_tariff_half_width_usd_per_mwh: f64,
    /// Curtailment credit or fixed PPA strike $c^{\text{curt}}_i$ (`USD/MWh`).
    pub curtailment_credit_usd_per_mwh: f64,
    /// Restart deadband margin $\delta^{\text{hyst}}_i$ (`USD/MWh`).
    pub restart_hysteresis_usd_per_mwh: f64,
    /// Fraction $\theta^{\text{sell,op}}_i \in [0, 1]$ of newly mined BTC sold operationally.
    pub operating_btc_liquidation_fraction: f64,
    /// Daily fixed operating expense (`USD/day`).
    pub fixed_opex_usd_per_day: f64,
    /// Daily debt service obligation (`USD/day`).
    pub debt_service_usd_per_day: f64,
    /// Minimum cash covenant floor $C^{\min}_i$ (`USD`).
    pub min_cash_covenant_usd: f64,
    /// Step-zero cash balance $C_{i,0}$ (`USD`).
    pub initial_cash_usd: f64,
    /// Step-zero BTC treasury $B_{i,0}$ (`BTC`).
    pub initial_btc_treasury: f64,
    /// Step-zero drawn credit revolver debt $L^{\text{miner}}_{i,0} \le L^{\max}_i$ (`USD`).
    pub initial_revolver_debt_usd: f64,
    /// Maximum credit revolver facility limit $L^{\max}_i$ (`USD`).
    pub max_revolver_debt_usd: f64,
    /// Contracted daily AI/HPC colocation net revenue $R^{\text{AI}}_i$ (`USD/day`).
    pub ai_hpc_revenue_usd_per_day: f64,
    /// AI factor threshold $\theta_{\text{cp},i}$ below which counterparty haircut applies.
    pub ai_counterparty_factor_threshold: f64,
    /// Fractional haircut $\xi_i \in [0, 1]$ applied to AI/HPC revenue below threshold.
    pub ai_counterparty_haircut: f64,
    /// Miner equity log-return beta $\beta_{i,\text{BTC}}$ to BTC log-return.
    pub equity_beta_btc: f64,
    /// Miner equity log-return beta $\beta_{i,\text{AI}}$ to AI/HPC factor log-return.
    pub equity_beta_ai: f64,
    /// Maximum peak-to-trough log-equity drawdown $\delta_{\text{refi},i}$ permitting revolver draws.
    pub refinancing_max_equity_drawdown: f64,
    /// Canonically loader-normalized routing weights $W_{i,p} = W^{\text{raw}}_{i,p} / \sum_q W^{\text{raw}}_{i,q}$.
    pub pool_routing_weights: BTreeMap<String, f64>,
}

impl MinerCohortConfig {
    /// Returns step-zero active hashrate $h^{\text{act}}_{i,0} = \alpha^{\text{init}}_i h^{\text{inst}}_i$ (`EH/s`).
    #[must_use]
    pub fn initial_active_hashrate_ehs(&self) -> f64 {
        self.installed_hashrate_ehs * self.initial_active_fraction
    }
}

/// Validated `engine2_miners` section with aggregate step-zero active fleet hashrate $H_0 > 0$.
#[derive(Debug, Clone, PartialEq)]
pub struct Engine2MinersConfig {
    /// Maximum tolerated deviation of raw cohort `pool_routing_weights` row sums from `1.0`.
    pub pool_routing_row_sum_tol: f64,
    /// Validated miner cohorts with unique `cohort_id` and normalized `pool_routing_weights`.
    pub cohorts: Vec<MinerCohortConfig>,
    /// Verified strictly positive step-zero active network hashrate $H_0 = \sum_i h^{\text{act}}_{i,0}$ (`EH/s`).
    pub initial_active_fleet_hashrate_ehs: f64,
}

/// Soft-fork version-bit signaling parameters (`engine3_pool_governance.soft_fork_signaling`).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct SoftForkSignalingConfig {
    /// Minimum signaled block share $\theta_{\text{act}} \in (0, 1]$ for soft-fork lock-in.
    pub activation_threshold: f64,
    /// Rolling signaling observation window length $W_{\text{sig}}$ in blocks.
    pub signaling_window_blocks: u32,
    /// Step-zero signaled blocks $g_0 \le W_{\text{sig}}$ in the rolling window.
    pub initial_signaled_blocks_in_window: u32,
    /// Fraction $\psi_{\text{filter}} \in [0, 1]$ of inscription fees forfeited when filtering.
    pub inscription_fee_loss_fraction: f64,
    /// Switching penalty $c^{\text{switch}}_p$ per winning block (`BTC/block`).
    pub miner_switching_penalty_btc_per_block: f64,
}

/// Validated mining pool record (`engine3_pool_governance.pools[]`) with canonically normalized
/// `nominal_share`.
#[derive(Debug, Clone, PartialEq)]
pub struct MiningPoolConfig {
    /// Unique mining pool slug.
    pub pool_id: String,
    /// Canonically loader-normalized nominal hashrate share $\bar{s}_p = \bar{s}^{\text{raw}}_p / \sum_q \bar{s}^{\text{raw}}_q$.
    pub nominal_share: f64,
    /// Beneficial controlling entity slug $g(p)$.
    pub beneficial_entity_id: String,
    /// True only for dispersed residual pool buckets evaluated under `HHI_LB` / `HHI_UB`.
    pub is_residual_bucket: bool,
    /// Fraction $\theta^{\text{SV2}}_p \in [0, 1]$ selecting independent templates via Stratum V2.
    pub stratum_v2_job_negotiation_share: f64,
    /// True if pool filters disallowed inscriptions prior to soft-fork activation.
    pub pre_activation_filters_inscriptions: bool,
    /// Per-winning-block ideological signaling utility $u^{\text{ideo}}_p$ (`BTC/block`).
    pub ideological_utility_btc_per_block: f64,
}

/// Validated `engine3_pool_governance` section with step-zero routed share parity verified.
#[derive(Debug, Clone, PartialEq)]
pub struct Engine3PoolGovernanceConfig {
    /// Consecutive block horizon $k_{\text{cens}}$ for censorship probability metrics.
    pub censorship_horizon_blocks: u32,
    /// Maximum tolerated deviation of raw `sum(pools[].nominal_share)` from `1.0`.
    pub nominal_share_sum_tol: f64,
    /// Soft-fork version-bit signaling parameters.
    pub soft_fork_signaling: SoftForkSignalingConfig,
    /// Validated pools with unique `pool_id` and canonically normalized `nominal_share`.
    pub pools: Vec<MiningPoolConfig>,
    /// Verified step-zero fleet-routed pool shares $s_{p,0}$ (`CONCEPT.md` §2.6).
    pub initial_routed_pool_shares: BTreeMap<String, f64>,
}

/// Validated `engine4_fee_thermostat` section with positive effective block capacity $W_{\text{eff}}$.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Engine4FeeThermostatConfig {
    /// Consensus block weight ceiling $W_{\max}$ (`WU`).
    pub block_weight_limit_wu: u64,
    /// Reserved header and coinbase weight $W_{\text{res}}$ (`WU`).
    pub reserved_header_coinbase_wu: u64,
    /// Effective payload block capacity $W_{\text{eff}} = W_{\max} - W_{\text{res}} > 0$ (`WU`).
    pub effective_block_weight_wu: u64,
    /// Aggregate mempool eviction ceiling $W_{\text{evict}} \ge W_{\max}$ (`WU`).
    pub mempool_eviction_limit_wu: u64,
    /// Floor relay feerate $f_{\min}$ (`sat/vB`).
    pub min_relay_fee_sat_per_vb: f64,
    /// Reference feerate $f_{\text{ref}}$ (`sat/vB`).
    pub reference_fee_sat_per_vb: f64,
    /// Step-zero clearing feerate $f_0 \ge f_{\min}$ (`sat/vB`).
    pub initial_clearing_fee_sat_per_vb: f64,
    /// Monetary priority fee premium $\pi_{\text{mon}}$.
    pub monetary_priority_fee_premium: f64,
    /// Congestion sensitivity exponent $\kappa_{\text{fee}}$.
    pub congestion_exponent_kappa: f64,
    /// Representative monetary transaction weight $w_{\text{mon}} \le W_{\text{eff}}$ (`WU`).
    pub monetary_tx_weight_wu: u64,
    /// Representative inscription transaction weight $w_{\text{ins}} \le W_{\text{eff}}$ (`WU`).
    pub inscription_tx_weight_wu: u64,
    /// Step-zero monetary mempool backlog $Q_{\text{mon},0}$ (`WU`).
    pub initial_monetary_backlog_wu: f64,
    /// Step-zero inscription mempool backlog $Q_{\text{ins},0}$ (`WU`).
    pub initial_inscription_backlog_wu: f64,
    /// Per-block EMA smoothing weight $\alpha_{\text{fee}} \in (0, 1]$.
    pub fee_ema_smoothing_alpha: f64,
    /// Initial expected total fee revenue $\hat{r}_{\text{fee},0}$ (`BTC/block`).
    pub initial_expected_total_fee_btc_per_block: f64,
    /// Initial expected inscription fee revenue $\hat{r}_{\text{ins},0} \le \hat{r}_{\text{fee},0}$ (`BTC/block`).
    pub initial_expected_inscription_fee_btc_per_block: f64,
    /// Baseline monetary arrival rate $\lambda_{\text{mon},0}$ (`tx/s`).
    pub base_monetary_arrival_tx_per_sec: f64,
    /// Baseline inscription arrival rate $\lambda_{\text{ins},0}$ (`tx/s`).
    pub base_inscription_arrival_tx_per_sec: f64,
    /// Monetary fee elasticity $\eta_{\text{mon}} > 0$.
    pub monetary_fee_elasticity: f64,
    /// Inscription fee elasticity $\eta_{\text{ins}} > \eta_{\text{mon}}$.
    pub inscription_fee_elasticity: f64,
}

/// Validated leveraged corporate BTC treasury entity (`engine5_liquidity_cascade.corporate_treasuries[]`).
#[derive(Debug, Clone, PartialEq)]
pub struct CorporateTreasuryConfig {
    /// Unique corporate treasury entity slug.
    pub entity_id: String,
    /// Step-zero corporate BTC holdings $B^{\text{corp}}_{m,0}$ (`BTC`).
    pub btc_holdings: f64,
    /// Informational accounting acquisition cost basis (`USD/BTC`).
    pub cost_basis_usd_per_btc: f64,
    /// Step-zero unsecured convertible debt $L^{\text{conv}}_{m,0}$ (`USD`).
    pub convertible_debt_usd: f64,
    /// Step-zero BTC-collateralized margin-secured debt $L^{\text{sec}}_{m,0}$ (`USD`).
    pub secured_debt_usd: f64,
    /// Step-zero corporate USD cash buffer $C^{\text{corp}}_{m,0}$ (`USD`).
    pub initial_corporate_cash_usd: f64,
    /// Step-zero gross mNAV multiple $\operatorname{mNAV}^{\text{gross}}_{m,0}$.
    pub initial_mnav_multiple: f64,
    /// Corporate equity log-return sensitivity $\beta^{\text{corp}}_m$ to BTC log-return.
    pub equity_btc_leverage_beta: f64,
    /// Total passive index-exclusion equity outflow $U^{\text{idx,total}}_m$ (`USD`).
    pub index_exclusion_equity_outflow_usd: f64,
    /// Start day $t^{\text{idx,start}}_m$ of index-exclusion window.
    pub index_exclusion_start_day: f64,
    /// Duration $W_{\text{idx},m}$ in days of index-exclusion execution.
    pub index_exclusion_window_days: f64,
    /// Log-equity impact sensitivity $\gamma_{\text{eq},m}$ to secondary equity outflows.
    pub index_outflow_equity_impact: f64,
    /// Minimum gross mNAV covenant threshold $\theta_{\text{mNAV},m}$.
    pub covenant_mnav_threshold: f64,
    /// Net-debt-to-BTC LTV threshold $\theta_{\text{LTV},m}$ for joint liquidation gate.
    pub liquidation_ltv_threshold: f64,
    /// Hard secured-debt-to-BTC margin breach threshold $\theta_{\text{sec,LTV},m}$.
    pub secured_ltv_liquidation_threshold: f64,
    /// Continuous daily forced-sale hazard rate $\lambda^{\text{sale}}_m$ (`1/day`).
    pub forced_sale_rate_per_day: f64,
}

/// Validated `engine5_liquidity_cascade` section for state-dependent impact and forced-flow channels.
#[derive(Debug, Clone, PartialEq)]
pub struct Engine5LiquidityCascadeConfig {
    /// Step-zero spot BTC price $P_0$ (`USD/BTC`).
    pub initial_btc_price_usd: f64,
    /// Lower log-price safety clamp $X_{\min} < \ln P_0$.
    pub min_log_price_clamp: f64,
    /// Upper log-price safety clamp $X_{\max} > \ln P_0$.
    pub max_log_price_clamp: f64,
    /// Positive BTC denominator safety floor $\varepsilon_{\text{BTC}}$.
    pub min_denominator_btc: f64,
    /// Positive USD denominator safety floor and corporate-treasury absorbing equity-wipeout floor $\varepsilon_{\text{USD}}$ (`CONCEPT.md` §2.7).
    pub min_denominator_usd: f64,
    /// Baseline daily traded volume proxy $V_0$ (`USD/day`).
    pub normal_daily_adv_usd: f64,
    /// Realized volatility look-back window $W_{\text{vol}}$ (`days`).
    pub realized_vol_window_days: f64,
    /// Minimum contracted liquidity fraction $d_{\min} \in (0, 1]$.
    pub depth_floor_fraction: f64,
    /// Liquidity contraction sensitivity $\alpha_{\text{vol}}$ to excess realized volatility.
    pub volatility_depth_decay_alpha: f64,
    /// Liquidity contraction sensitivity $\beta_{\text{vel}}$ to forced-sell velocity.
    pub velocity_depth_decay_beta: f64,
    /// Permanent log-price impact coefficient $\gamma_{\text{perm}}$ (`1/day`).
    pub permanent_impact_gamma: f64,
    /// Temporary log-price impact coefficient $\eta_{\text{temp}}$ (`1/day`).
    pub temporary_impact_eta: f64,
    /// Concave temporary impact exponent $\nu_{\text{imp}} \in (0, 2]$.
    pub temporary_impact_exponent_nu: f64,
    /// Continuous-time OU temporary dislocation reversion rate $\kappa_{\text{rev}}$ (`1/day`).
    pub temporary_reversion_rate_per_day: f64,
    /// Step-zero temporary log-price dislocation $\psi^{\text{temp}}_0$.
    pub initial_temporary_dislocation: f64,
    /// Maximum OTC desk inventory capacity $I_{\text{OTC},\max}$ (`BTC`).
    pub otc_max_inventory_btc: f64,
    /// Step-zero utilized OTC inventory $I_{\text{OTC},0} \le I_{\text{OTC},\max}$ (`BTC`).
    pub otc_initial_inventory_used_btc: f64,
    /// Eligible flow fraction $\omega_{\text{OTC}} \in [0, 1]$ routed to OTC buffer first.
    pub otc_eligible_flow_fraction: f64,
    /// Continuous OTC inventory replenishment rate $\rho_{\text{OTC}}$ (`BTC/day`).
    pub otc_replenishment_btc_per_day: f64,
    /// Step-zero redeemable Spot ETF stock $A^{\text{ETF}}_0$ (`BTC`).
    pub etf_initial_aum_btc: f64,
    /// Rolling ETF momentum look-back window $W_{\text{mom}}$ (`days`).
    pub etf_momentum_window_days: f64,
    /// ETF redemption sensitivity $\chi_{\text{ETF}}$ (`BTC/(day * log-drawdown)` or fractional in proportional mode).
    pub etf_outflow_return_sensitivity: f64,
    /// Daily fractional creation hazard per unit positive momentum.
    pub etf_inflow_return_sensitivity: f64,
    /// Custody ceiling in BTC (defaults to opening holdings).
    pub etf_max_aum_btc: f64,
    /// Interpret the redemption coefficient as a fractional rather than BTC rate.
    pub etf_proportional_outflow_mode: bool,
    /// Step-zero cash-and-carry basis BTC stock $A^{\text{basis}}_0$ (`BTC`).
    pub basis_initial_stock_btc: f64,
    /// Step-zero annualized futures basis $b^{\text{fut}}_0$ (`pct/yr`).
    pub initial_futures_basis_annual_pct: f64,
    /// Equilibrium annualized futures basis $b^{\text{fut}}_{\text{eq}}$ (`pct/yr`).
    pub equilibrium_futures_basis_annual_pct: f64,
    /// Daily futures basis mean-reversion rate $\kappa_{\text{basis}}$ (`1/day`).
    pub basis_reversion_rate_per_day: f64,
    /// Basis return sensitivity $\beta_{\text{basis}}$ (`pct/yr`).
    pub basis_return_sensitivity_pct: f64,
    /// Basis unwind hurdle rate $b^{\text{hurdle}}$ (`pct/yr`).
    pub basis_hurdle_annual_pct: f64,
    /// Basis unwind slope $\chi_{\text{basis}}$ (`BTC/(day * pct/yr)`).
    pub basis_unwind_btc_per_annual_pct: f64,
    /// Poisson narrative shock arrival intensity $\lambda_{\text{narr}}$ (`1/yr`).
    pub narrative_shock_intensity_per_year: f64,
    /// Per-event BTC liquidation impulse $q_{\text{narr}}$ (`BTC`).
    pub narrative_shock_liquidation_btc: f64,
    /// Step-zero derivatives open interest $O^{\text{deriv}}_0$ (`BTC`).
    pub derivatives_open_interest_btc: f64,
    /// Intra-step relative drawdown trigger $\theta_{\text{dd}} \in (0, 1)$.
    pub derivatives_cascade_drawdown_trigger: f64,
    /// Maintenance-margin width $b_{\text{maint}} \in (0, 1]$.
    pub maintenance_margin_band: f64,
    /// Daily derivatives OI replenishment rate $\rho_{\text{OI}}$ (`1/day`).
    pub derivatives_oi_replenishment_rate_per_day: f64,
    /// Leveraged corporate BTC treasury entities (`[]` disables the channel).
    pub corporate_treasuries: Vec<CorporateTreasuryConfig>,
}

/// Complete validated 171-parameter scenario configuration (`scenario.schema.json` `0.5.0`).
#[derive(Debug, Clone, PartialEq)]
pub struct ScenarioConfig {
    /// Declared `$schema` string (`"scenario.schema.json"` or `"urn:powsec-models:schema:scenario:2"`).
    pub schema_id: String,
    /// Exact scenario contract version (`"0.5.0"`).
    pub schema_version: String,
    /// Unique scenario identifier slug.
    pub scenario_id: String,
    /// Human-readable scenario summary.
    pub description: String,
    /// Monte Carlo, Sobol, step-grid, and dataset pin parameters.
    pub simulation: SimulationControlConfig,
    /// Stage 0 bivariate Merton jump-diffusion parameters.
    pub exogenous_factors: ExogenousFactorsConfig,
    /// Engine 1 consensus difficulty-adjustment parameters.
    pub engine1_daa: Engine1DaaConfig,
    /// Engine 2 miner fleet, PPA curtailment, and balance-sheet parameters.
    pub engine2_miners: Engine2MinersConfig,
    /// Engine 3 pool concentration, SV2 template negotiation, and soft-fork signaling parameters.
    pub engine3_pool_governance: Engine3PoolGovernanceConfig,
    /// Engine 4 fluid-weight fee-market thermostat parameters.
    pub engine4_fee_thermostat: Engine4FeeThermostatConfig,
    /// Engine 5 panic-liquidity, OTC, ETF/basis, derivatives, and corporate treasury parameters.
    pub engine5_liquidity_cascade: Engine5LiquidityCascadeConfig,
    wire_backing: WireJsonValue,
}

impl ScenarioConfig {
    /// Evaluates the closed bijective Sobol coordinate transform $T(\mathbf{u})$ (`CONCEPT.md` §3.2)
    /// at latent unit-hypercube coordinates `unit_coords` ($\mathbf{u} \in [0, 1]^d$).
    ///
    /// # Errors
    ///
    /// Returns [`ScenarioError::InvalidSobolUnitCoordinates`] if `unit_coords.len()` differs from
    /// `self.simulation.sobol_dimensions.len()` or any coordinate lies outside `[0.0, 1.0]`.
    /// Returns [`ScenarioError::PositiveIncrementAtFirstSobolDimension`] for an increment without
    /// a predecessor, [`ScenarioError::NonRepresentableSobolPositiveIncrement`] if the binary64
    /// sum is not finite and strictly greater than its predecessor, or
    /// [`ScenarioError::InvalidSobolInterval`] for a non-finite interval transform.
    pub fn evaluate_sobol_coordinates(
        &self,
        unit_coords: &[f64],
    ) -> Result<Vec<f64>, ScenarioError> {
        let dims = &self.simulation.sobol_dimensions;
        if unit_coords.len() != dims.len() {
            return Err(ScenarioError::InvalidSobolUnitCoordinates {
                expected_len: dims.len(),
                actual_len: unit_coords.len(),
                detail: String::from(
                    "unit coordinate slice length does not match sobol_dimensions",
                ),
            });
        }
        let mut transformed: Vec<f64> = Vec::with_capacity(dims.len());
        for (idx, (dim, &u)) in dims.iter().zip(unit_coords.iter()).enumerate() {
            if !u.is_finite() || !(0.0..=1.0).contains(&u) {
                return Err(ScenarioError::InvalidSobolUnitCoordinates {
                    expected_len: dims.len(),
                    actual_len: unit_coords.len(),
                    detail: format!("coordinate u[{idx}] = {u} must be finite in [0.0, 1.0]"),
                });
            }
            let a = dim.lower_bound;
            let b = dim.upper_bound;
            let val = match dim.transform_kind {
                SobolTransformKind::UniformInterval => interpolate_linear_exact_endpoints(a, b, u),
                SobolTransformKind::LogUniformInterval => interpolate_log_exact_endpoints(a, b, u),
                SobolTransformKind::PositiveIncrementAbovePrevious => {
                    if idx == 0 {
                        return Err(ScenarioError::PositiveIncrementAtFirstSobolDimension {
                            dimension_id: dim.dimension_id.clone(),
                        });
                    }
                    let prev = transformed[idx - 1];
                    let inc = interpolate_linear_exact_endpoints(a, b, u);
                    let next = prev + inc;
                    if !next.is_finite() || next <= prev {
                        return Err(ScenarioError::NonRepresentableSobolPositiveIncrement {
                            dimension_id: dim.dimension_id.clone(),
                            predecessor_min: prev,
                            predecessor_max: prev,
                            lower_bound: a,
                            upper_bound: b,
                            half_max_upward_ulp: 0.5 * (prev.next_up() - prev),
                        });
                    }
                    next
                }
            };
            if !val.is_finite() {
                return Err(ScenarioError::InvalidSobolInterval {
                    dimension_id: dim.dimension_id.clone(),
                    transform_kind: dim.transform_kind,
                    lower_bound: a,
                    upper_bound: b,
                });
            }
            transformed.push(val);
        }
        Ok(transformed)
    }

    /// Applies the bijective Sobol coordinate transform $T(\mathbf{u})$ via RFC 6901
    /// `target_pointer` mutations and returns the fully schema- and runtime-validated
    /// [`ScenarioConfig`].
    ///
    /// # Errors
    ///
    /// Returns [`ScenarioError`] if `unit_coords` are invalid or if the mutated configuration
    /// violates any schema bound or runtime cross-field invariant.
    pub fn transform_sobol_point(
        &self,
        unit_coords: &[f64],
        schema: &ScenarioSchemaContract,
    ) -> Result<Self, ScenarioError> {
        let values = self.evaluate_sobol_coordinates(unit_coords)?;
        let mut mutated_wire = self.wire_backing.clone();
        for (dim, val) in self.simulation.sobol_dimensions.iter().zip(values) {
            mutate_wire_number_pointer(
                &dim.dimension_id,
                &dim.target_pointer,
                &mut mutated_wire,
                val,
            )?;
        }
        schema.validate_scenario_wire(&mutated_wire)?;
        decode_and_validate_runtime(mutated_wire, schema, false)
    }

    /// Computes a deterministic SHA-256 digest over all effective public fields of this
    /// [`ScenarioConfig`] (using IEEE-754 `f64::to_bits()` and exact integer/string encodings) so
    /// in-memory mutations and synthetic runs have an unambiguous replay identity (`PSM-REQ-008`).
    ///
    /// # Guarantees
    ///
    /// - Commits deterministically to every public field across `schema_id`, `schema_version`,
    ///   `scenario_id`, `description`, `simulation`, `exogenous_factors`, `engine1_daa`,
    ///   `engine2_miners`, `engine3_pool_governance`, `engine4_fee_thermostat`, and
    ///   `engine5_liquidity_cascade`, distinguishing `-0.0` from `+0.0` and distinct `NaN` payloads
    ///   via `f64::to_bits()`.
    /// - Returns a 64-character lowercase hexadecimal SHA-256 digest and never panics or fails.
    ///
    /// # Caller requirements
    ///
    /// Can be called on any [`ScenarioConfig`] reference, whether freshly loaded or mutated in
    /// memory for synthetic experiments.
    ///
    /// # Cancellation and commit point
    ///
    /// Pure synchronous in-memory hashing with no side effects, global state mutation, or I/O.
    ///
    /// # Non-guarantees
    ///
    /// - Excludes private `wire_backing` formatting tokens, whitespace, and raw file byte layout;
    ///   use [`VerifiedScenario::config_sha256`] for raw JSON file byte identity.
    /// - Computes an in-memory structural identity digest, not cryptographic authentication of an
    ///   external file or schema validation proof for fields mutated after loading.
    ///
    /// # Examples
    ///
    /// ```no_run
    /// use std::path::Path;
    /// use powsec_core::dataset::DatasetVerificationPolicy;
    /// use powsec_core::scenario::{ScenarioLoaderPolicy, load_verified_scenario_file};
    ///
    /// # fn main() -> Result<(), Box<dyn std::error::Error>> {
    /// let policy = ScenarioLoaderPolicy {
    ///     schema_rel_path: String::from("configuration/scenario.schema.json"),
    ///     dataset_policy: DatasetVerificationPolicy {
    ///         max_json_depth: 16,
    ///         signaling_share_abs_tol: 1.0e-6,
    ///     },
    /// };
    /// let mut cfg = load_verified_scenario_file(
    ///     Path::new("../../.."),
    ///     "configuration/baseline-bitcoin-2026.json",
    ///     &policy,
    /// )?
    /// .config;
    /// let d0 = cfg.canonical_effective_config_sha256();
    /// cfg.exogenous_factors.btc_vol_annual += 0.01;
    /// assert_ne!(d0, cfg.canonical_effective_config_sha256());
    /// # Ok(())
    /// # }
    /// ```
    #[must_use]
    pub fn canonical_effective_config_sha256(&self) -> String {
        fn push_str(buf: &mut Vec<u8>, s: &str) {
            buf.extend_from_slice(&(s.len() as u64).to_le_bytes());
            buf.extend_from_slice(s.as_bytes());
        }
        fn push_f64(buf: &mut Vec<u8>, v: f64) {
            buf.extend_from_slice(&v.to_bits().to_le_bytes());
        }
        fn push_u32(buf: &mut Vec<u8>, v: u32) {
            buf.extend_from_slice(&v.to_le_bytes());
        }
        fn push_u64(buf: &mut Vec<u8>, v: u64) {
            buf.extend_from_slice(&v.to_le_bytes());
        }

        let mut buf = Vec::with_capacity(2048);
        buf.extend_from_slice(b"powsec:scenario-effective-config:v1\0");

        let Self {
            schema_id,
            schema_version,
            scenario_id,
            description,
            simulation,
            exogenous_factors,
            engine1_daa,
            engine2_miners,
            engine3_pool_governance,
            engine4_fee_thermostat,
            engine5_liquidity_cascade,
            wire_backing: _,
        } = self;

        push_str(&mut buf, schema_id);
        push_str(&mut buf, schema_version);
        push_str(&mut buf, scenario_id);
        push_str(&mut buf, description);

        let SimulationControlConfig {
            seed_hex,
            master_seed,
            monte_carlo_paths,
            horizon_days,
            time_step_hours,
            total_steps,
            final_step_hours,
            max_mc_step_evaluations,
            mc_step_evaluations,
            max_sobol_step_evaluations,
            sobol_step_evaluations,
            max_blocks_per_step,
            max_step_rng_words,
            sobol_scramble_replicates,
            sobol_samples,
            sobol_inner_paths,
            sobol_estimand,
            sobol_critical_hashrate_fraction,
            sobol_zero_variance_tol,
            sobol_dimensions,
            dataset_manifest_path,
            dataset_manifest_sha256,
        } = simulation;
        push_str(&mut buf, seed_hex);
        buf.extend_from_slice(master_seed);
        push_u32(&mut buf, *monte_carlo_paths);
        push_f64(&mut buf, *horizon_days);
        push_f64(&mut buf, *time_step_hours);
        push_u64(&mut buf, *total_steps);
        push_f64(&mut buf, *final_step_hours);
        push_u64(&mut buf, *max_mc_step_evaluations);
        push_u64(&mut buf, *mc_step_evaluations);
        push_u64(&mut buf, *max_sobol_step_evaluations);
        push_u64(&mut buf, *sobol_step_evaluations);
        push_u32(&mut buf, *max_blocks_per_step);
        push_u32(&mut buf, *max_step_rng_words);
        push_u32(&mut buf, *sobol_scramble_replicates);
        push_u32(&mut buf, *sobol_samples);
        push_u32(&mut buf, *sobol_inner_paths);
        buf.push(match sobol_estimand {
            SobolEstimand::HashrateSurvivalExceedance => 1,
            SobolEstimand::PeakEpochDurationSeconds => 2,
            SobolEstimand::MaxLogPriceDrawdown => 3,
        });
        push_f64(&mut buf, *sobol_critical_hashrate_fraction);
        push_f64(&mut buf, *sobol_zero_variance_tol);
        push_u64(&mut buf, sobol_dimensions.len() as u64);
        for SobolDimensionConfig {
            dimension_id,
            target_pointer,
            transform_kind,
            lower_bound,
            upper_bound,
        } in sobol_dimensions
        {
            push_str(&mut buf, dimension_id);
            push_str(&mut buf, target_pointer);
            buf.push(match transform_kind {
                SobolTransformKind::UniformInterval => 1,
                SobolTransformKind::LogUniformInterval => 2,
                SobolTransformKind::PositiveIncrementAbovePrevious => 3,
            });
            push_f64(&mut buf, *lower_bound);
            push_f64(&mut buf, *upper_bound);
        }
        push_str(&mut buf, dataset_manifest_path);
        push_str(&mut buf, dataset_manifest_sha256);

        let ExogenousFactorsConfig {
            btc_drift_annual,
            btc_vol_annual,
            ai_equity_drift_annual,
            ai_equity_vol_annual,
            correlation_btc_ai_equity,
            jump_intensity_per_year,
            jump_mean_log_btc,
            jump_std_log_btc,
            ai_cojump_beta,
            max_posterior_jump_count,
            posterior_jump_tail_mass_tol,
            unconditional_poisson_log_tail,
        } = exogenous_factors;
        push_f64(&mut buf, *btc_drift_annual);
        push_f64(&mut buf, *btc_vol_annual);
        push_f64(&mut buf, *ai_equity_drift_annual);
        push_f64(&mut buf, *ai_equity_vol_annual);
        push_f64(&mut buf, *correlation_btc_ai_equity);
        push_f64(&mut buf, *jump_intensity_per_year);
        push_f64(&mut buf, *jump_mean_log_btc);
        push_f64(&mut buf, *jump_std_log_btc);
        push_f64(&mut buf, *ai_cojump_beta);
        push_u32(&mut buf, *max_posterior_jump_count);
        push_f64(&mut buf, *posterior_jump_tail_mass_tol);
        push_f64(&mut buf, *unconditional_poisson_log_tail);

        let Engine1DaaConfig {
            target_block_seconds,
            epoch_blocks,
            min_downward_retarget_factor,
            max_upward_retarget_factor,
            minimum_difficulty_floor,
            initial_difficulty,
            initial_equilibrium_hashrate_ehs,
            derived_initial_equilibrium_hashrate_ehs,
            equilibrium_hashrate_rel_tol,
            initial_intra_epoch_blocks,
            initial_epoch_elapsed_seconds,
            block_subsidy_btc,
            confirmation_depth_blocks,
            attacker_margin_epsilon,
        } = engine1_daa;
        push_f64(&mut buf, *target_block_seconds);
        push_u32(&mut buf, *epoch_blocks);
        push_f64(&mut buf, *min_downward_retarget_factor);
        push_f64(&mut buf, *max_upward_retarget_factor);
        push_f64(&mut buf, *minimum_difficulty_floor);
        push_f64(&mut buf, *initial_difficulty);
        push_f64(&mut buf, *initial_equilibrium_hashrate_ehs);
        push_f64(&mut buf, *derived_initial_equilibrium_hashrate_ehs);
        push_f64(&mut buf, *equilibrium_hashrate_rel_tol);
        push_u32(&mut buf, *initial_intra_epoch_blocks);
        push_f64(&mut buf, *initial_epoch_elapsed_seconds);
        push_f64(&mut buf, *block_subsidy_btc);
        push_u32(&mut buf, *confirmation_depth_blocks);
        push_f64(&mut buf, *attacker_margin_epsilon);

        let Engine2MinersConfig {
            pool_routing_row_sum_tol,
            cohorts,
            initial_active_fleet_hashrate_ehs,
        } = engine2_miners;
        push_f64(&mut buf, *pool_routing_row_sum_tol);
        push_f64(&mut buf, *initial_active_fleet_hashrate_ehs);
        push_u64(&mut buf, cohorts.len() as u64);
        for MinerCohortConfig {
            cohort_id,
            template_entity_id,
            is_dispersed_fleet_bucket,
            installed_hashrate_ehs,
            initial_active_fraction,
            efficiency_j_per_th,
            curtailment_payoff_mode,
            power_tariff_usd_per_mwh,
            power_tariff_half_width_usd_per_mwh: _,
            curtailment_credit_usd_per_mwh,
            restart_hysteresis_usd_per_mwh,
            operating_btc_liquidation_fraction,
            fixed_opex_usd_per_day,
            debt_service_usd_per_day,
            min_cash_covenant_usd,
            initial_cash_usd,
            initial_btc_treasury,
            initial_revolver_debt_usd,
            max_revolver_debt_usd,
            ai_hpc_revenue_usd_per_day,
            ai_counterparty_factor_threshold,
            ai_counterparty_haircut,
            equity_beta_btc,
            equity_beta_ai,
            refinancing_max_equity_drawdown,
            pool_routing_weights,
        } in cohorts
        {
            push_str(&mut buf, cohort_id);
            push_str(&mut buf, template_entity_id);
            buf.push(u8::from(*is_dispersed_fleet_bucket));
            push_f64(&mut buf, *installed_hashrate_ehs);
            push_f64(&mut buf, *initial_active_fraction);
            push_f64(&mut buf, *efficiency_j_per_th);
            buf.push(match curtailment_payoff_mode {
                CurtailmentPayoffMode::AvoidedTariffOnly => 1,
                CurtailmentPayoffMode::AdditiveCredit => 2,
                CurtailmentPayoffMode::StrikeReplacement => 3,
            });
            push_f64(&mut buf, *power_tariff_usd_per_mwh);
            push_f64(&mut buf, *curtailment_credit_usd_per_mwh);
            push_f64(&mut buf, *restart_hysteresis_usd_per_mwh);
            push_f64(&mut buf, *operating_btc_liquidation_fraction);
            push_f64(&mut buf, *fixed_opex_usd_per_day);
            push_f64(&mut buf, *debt_service_usd_per_day);
            push_f64(&mut buf, *min_cash_covenant_usd);
            push_f64(&mut buf, *initial_cash_usd);
            push_f64(&mut buf, *initial_btc_treasury);
            push_f64(&mut buf, *initial_revolver_debt_usd);
            push_f64(&mut buf, *max_revolver_debt_usd);
            push_f64(&mut buf, *ai_hpc_revenue_usd_per_day);
            push_f64(&mut buf, *ai_counterparty_factor_threshold);
            push_f64(&mut buf, *ai_counterparty_haircut);
            push_f64(&mut buf, *equity_beta_btc);
            push_f64(&mut buf, *equity_beta_ai);
            push_f64(&mut buf, *refinancing_max_equity_drawdown);
            push_u64(&mut buf, pool_routing_weights.len() as u64);
            for (k, v) in pool_routing_weights {
                push_str(&mut buf, k);
                push_f64(&mut buf, *v);
            }
        }

        let Engine3PoolGovernanceConfig {
            censorship_horizon_blocks,
            nominal_share_sum_tol,
            soft_fork_signaling:
                SoftForkSignalingConfig {
                    activation_threshold,
                    signaling_window_blocks,
                    initial_signaled_blocks_in_window,
                    inscription_fee_loss_fraction,
                    miner_switching_penalty_btc_per_block,
                },
            pools,
            initial_routed_pool_shares,
        } = engine3_pool_governance;
        push_u32(&mut buf, *censorship_horizon_blocks);
        push_f64(&mut buf, *nominal_share_sum_tol);
        push_f64(&mut buf, *activation_threshold);
        push_u32(&mut buf, *signaling_window_blocks);
        push_u32(&mut buf, *initial_signaled_blocks_in_window);
        push_f64(&mut buf, *inscription_fee_loss_fraction);
        push_f64(&mut buf, *miner_switching_penalty_btc_per_block);
        push_u64(&mut buf, pools.len() as u64);
        for MiningPoolConfig {
            pool_id,
            nominal_share,
            beneficial_entity_id,
            is_residual_bucket,
            stratum_v2_job_negotiation_share,
            pre_activation_filters_inscriptions,
            ideological_utility_btc_per_block,
        } in pools
        {
            push_str(&mut buf, pool_id);
            push_f64(&mut buf, *nominal_share);
            push_str(&mut buf, beneficial_entity_id);
            buf.push(u8::from(*is_residual_bucket));
            push_f64(&mut buf, *stratum_v2_job_negotiation_share);
            buf.push(u8::from(*pre_activation_filters_inscriptions));
            push_f64(&mut buf, *ideological_utility_btc_per_block);
        }
        push_u64(&mut buf, initial_routed_pool_shares.len() as u64);
        for (k, v) in initial_routed_pool_shares {
            push_str(&mut buf, k);
            push_f64(&mut buf, *v);
        }

        let Engine4FeeThermostatConfig {
            block_weight_limit_wu,
            reserved_header_coinbase_wu,
            effective_block_weight_wu,
            mempool_eviction_limit_wu,
            min_relay_fee_sat_per_vb,
            reference_fee_sat_per_vb,
            initial_clearing_fee_sat_per_vb,
            monetary_priority_fee_premium,
            congestion_exponent_kappa,
            monetary_tx_weight_wu,
            inscription_tx_weight_wu,
            initial_monetary_backlog_wu,
            initial_inscription_backlog_wu,
            fee_ema_smoothing_alpha,
            initial_expected_total_fee_btc_per_block,
            initial_expected_inscription_fee_btc_per_block,
            base_monetary_arrival_tx_per_sec,
            base_inscription_arrival_tx_per_sec,
            monetary_fee_elasticity,
            inscription_fee_elasticity,
        } = engine4_fee_thermostat;
        push_u64(&mut buf, *block_weight_limit_wu);
        push_u64(&mut buf, *reserved_header_coinbase_wu);
        push_u64(&mut buf, *effective_block_weight_wu);
        push_u64(&mut buf, *mempool_eviction_limit_wu);
        push_f64(&mut buf, *min_relay_fee_sat_per_vb);
        push_f64(&mut buf, *reference_fee_sat_per_vb);
        push_f64(&mut buf, *initial_clearing_fee_sat_per_vb);
        push_f64(&mut buf, *monetary_priority_fee_premium);
        push_f64(&mut buf, *congestion_exponent_kappa);
        push_u64(&mut buf, *monetary_tx_weight_wu);
        push_u64(&mut buf, *inscription_tx_weight_wu);
        push_f64(&mut buf, *initial_monetary_backlog_wu);
        push_f64(&mut buf, *initial_inscription_backlog_wu);
        push_f64(&mut buf, *fee_ema_smoothing_alpha);
        push_f64(&mut buf, *initial_expected_total_fee_btc_per_block);
        push_f64(&mut buf, *initial_expected_inscription_fee_btc_per_block);
        push_f64(&mut buf, *base_monetary_arrival_tx_per_sec);
        push_f64(&mut buf, *base_inscription_arrival_tx_per_sec);
        push_f64(&mut buf, *monetary_fee_elasticity);
        push_f64(&mut buf, *inscription_fee_elasticity);

        let Engine5LiquidityCascadeConfig {
            initial_btc_price_usd,
            min_log_price_clamp,
            max_log_price_clamp,
            min_denominator_btc,
            min_denominator_usd,
            normal_daily_adv_usd,
            realized_vol_window_days,
            depth_floor_fraction,
            volatility_depth_decay_alpha,
            velocity_depth_decay_beta,
            permanent_impact_gamma,
            temporary_impact_eta,
            temporary_impact_exponent_nu,
            temporary_reversion_rate_per_day,
            initial_temporary_dislocation,
            otc_max_inventory_btc,
            otc_initial_inventory_used_btc,
            otc_eligible_flow_fraction,
            otc_replenishment_btc_per_day,
            etf_initial_aum_btc,
            etf_momentum_window_days,
            etf_outflow_return_sensitivity,
            etf_inflow_return_sensitivity,
            etf_max_aum_btc,
            etf_proportional_outflow_mode,
            basis_initial_stock_btc,
            initial_futures_basis_annual_pct,
            equilibrium_futures_basis_annual_pct,
            basis_reversion_rate_per_day,
            basis_return_sensitivity_pct,
            basis_hurdle_annual_pct,
            basis_unwind_btc_per_annual_pct,
            narrative_shock_intensity_per_year,
            narrative_shock_liquidation_btc,
            derivatives_open_interest_btc,
            derivatives_cascade_drawdown_trigger,
            maintenance_margin_band,
            derivatives_oi_replenishment_rate_per_day,
            corporate_treasuries,
        } = engine5_liquidity_cascade;
        push_f64(&mut buf, *initial_btc_price_usd);
        push_f64(&mut buf, *min_log_price_clamp);
        push_f64(&mut buf, *max_log_price_clamp);
        push_f64(&mut buf, *min_denominator_btc);
        push_f64(&mut buf, *min_denominator_usd);
        push_f64(&mut buf, *normal_daily_adv_usd);
        push_f64(&mut buf, *realized_vol_window_days);
        push_f64(&mut buf, *depth_floor_fraction);
        push_f64(&mut buf, *volatility_depth_decay_alpha);
        push_f64(&mut buf, *velocity_depth_decay_beta);
        push_f64(&mut buf, *permanent_impact_gamma);
        push_f64(&mut buf, *temporary_impact_eta);
        push_f64(&mut buf, *temporary_impact_exponent_nu);
        push_f64(&mut buf, *temporary_reversion_rate_per_day);
        push_f64(&mut buf, *initial_temporary_dislocation);
        push_f64(&mut buf, *otc_max_inventory_btc);
        push_f64(&mut buf, *otc_initial_inventory_used_btc);
        push_f64(&mut buf, *otc_eligible_flow_fraction);
        push_f64(&mut buf, *otc_replenishment_btc_per_day);
        push_f64(&mut buf, *etf_initial_aum_btc);
        push_f64(&mut buf, *etf_momentum_window_days);
        push_f64(&mut buf, *etf_outflow_return_sensitivity);
        push_f64(&mut buf, *basis_initial_stock_btc);
        push_f64(&mut buf, *initial_futures_basis_annual_pct);
        push_f64(&mut buf, *equilibrium_futures_basis_annual_pct);
        push_f64(&mut buf, *basis_reversion_rate_per_day);
        push_f64(&mut buf, *basis_return_sensitivity_pct);
        push_f64(&mut buf, *basis_hurdle_annual_pct);
        push_f64(&mut buf, *basis_unwind_btc_per_annual_pct);
        push_f64(&mut buf, *narrative_shock_intensity_per_year);
        push_f64(&mut buf, *narrative_shock_liquidation_btc);
        push_f64(&mut buf, *derivatives_open_interest_btc);
        push_f64(&mut buf, *derivatives_cascade_drawdown_trigger);
        push_f64(&mut buf, *maintenance_margin_band);
        push_f64(&mut buf, *derivatives_oi_replenishment_rate_per_day);
        push_u64(&mut buf, corporate_treasuries.len() as u64);
        for CorporateTreasuryConfig {
            entity_id,
            btc_holdings,
            cost_basis_usd_per_btc,
            convertible_debt_usd,
            secured_debt_usd,
            initial_corporate_cash_usd,
            initial_mnav_multiple,
            equity_btc_leverage_beta,
            index_exclusion_equity_outflow_usd,
            index_exclusion_start_day,
            index_exclusion_window_days,
            index_outflow_equity_impact,
            covenant_mnav_threshold,
            liquidation_ltv_threshold,
            secured_ltv_liquidation_threshold,
            forced_sale_rate_per_day,
        } in corporate_treasuries
        {
            push_str(&mut buf, entity_id);
            push_f64(&mut buf, *btc_holdings);
            push_f64(&mut buf, *cost_basis_usd_per_btc);
            push_f64(&mut buf, *convertible_debt_usd);
            push_f64(&mut buf, *secured_debt_usd);
            push_f64(&mut buf, *initial_corporate_cash_usd);
            push_f64(&mut buf, *initial_mnav_multiple);
            push_f64(&mut buf, *equity_btc_leverage_beta);
            push_f64(&mut buf, *index_exclusion_equity_outflow_usd);
            push_f64(&mut buf, *index_exclusion_start_day);
            push_f64(&mut buf, *index_exclusion_window_days);
            push_f64(&mut buf, *index_outflow_equity_impact);
            push_f64(&mut buf, *covenant_mnav_threshold);
            push_f64(&mut buf, *liquidation_ltv_threshold);
            push_f64(&mut buf, *secured_ltv_liquidation_threshold);
            push_f64(&mut buf, *forced_sale_rate_per_day);
        }

        // Preserve the legacy effective digest when the extension has its default values.
        if *etf_inflow_return_sensitivity != 0.0
            || *etf_proportional_outflow_mode
            || etf_max_aum_btc != etf_initial_aum_btc
            || cohorts
                .iter()
                .any(|c| c.power_tariff_half_width_usd_per_mwh != 0.0)
        {
            push_str(&mut buf, "signed-etf-miner-band-v1");
            push_f64(&mut buf, *etf_inflow_return_sensitivity);
            push_f64(&mut buf, *etf_max_aum_btc);
            buf.push(u8::from(*etf_proportional_outflow_mode));
            for cohort in cohorts {
                push_f64(&mut buf, cohort.power_tariff_half_width_usd_per_mwh);
            }
        }
        sha256_hex(&buf)
    }
}

#[derive(Debug, Clone, PartialEq)]
struct VerifiedScenarioSeal {
    effective_config_sha256: String,
    config_sha256: String,
    schema_sha256: String,
    dataset_manifest: VerifiedDatasetManifest,
}

/// Fully verified scenario configuration paired with its raw-file SHA-256 digest and verified
/// dataset manifest (`PSM-REQ-008`, Gate `M2.1`).
#[derive(Debug, Clone, PartialEq)]
pub struct VerifiedScenario {
    /// Validated 171-parameter scenario configuration with normalized routing/nominal shares.
    pub config: ScenarioConfig,
    /// Exact 64-character lowercase hexadecimal SHA-256 digest of the raw scenario JSON file.
    pub config_sha256: String,
    /// Exact 64-character lowercase hexadecimal SHA-256 digest of `scenario.schema.json`.
    pub schema_sha256: String,
    /// Verified dataset manifest and all SHA-256-pinned empirical snapshots it references.
    pub dataset_manifest: VerifiedDatasetManifest,
    loader_seal: VerifiedScenarioSeal,
}

impl VerifiedScenario {
    pub(crate) fn verify_untampered(&self) -> Result<(), String> {
        if self.config_sha256 != self.loader_seal.config_sha256 {
            return Err(String::from(
                "VerifiedScenario.config_sha256 was mutated after load",
            ));
        }
        if self.schema_sha256 != self.loader_seal.schema_sha256 {
            return Err(String::from(
                "VerifiedScenario.schema_sha256 was mutated after load",
            ));
        }
        if self.dataset_manifest != self.loader_seal.dataset_manifest {
            return Err(String::from(
                "VerifiedScenario.dataset_manifest was mutated after load",
            ));
        }
        let current_effective = self.config.canonical_effective_config_sha256();
        if current_effective != self.loader_seal.effective_config_sha256 {
            return Err(String::from(
                "VerifiedScenario.config was mutated in memory after load",
            ));
        }
        Ok(())
    }
}

/// Typed errors returned when loading, parsing, or validating a scenario configuration
/// (`ENG-019`, `SCENARIO-CONTRACT.md` §§1–2).
#[non_exhaustive]
#[derive(Debug, Clone, PartialEq)]
pub enum ScenarioError {
    /// Caller-supplied [`ScenarioLoaderPolicy`] has zero depth or invalid dataset tolerances.
    InvalidLoaderPolicy,
    /// Repository-relative JSON path is empty, absolute, contains `..` or `\`, or has newlines.
    UnsafeRelativePath {
        /// Offending path string.
        path: String,
    },
    /// File system read failed for `scenario.schema.json` or the scenario JSON file.
    IoError {
        /// Repository-relative path being read.
        path: String,
        /// Human-readable OS I/O error message.
        detail: String,
    },
    /// Wire-level UTF-8 JSON parsing failed (including duplicate keys or fractional integer tokens).
    WireJson {
        /// File or section label where parsing failed.
        context: String,
        /// Underlying wire-JSON parser error.
        source: WireJsonError,
    },
    /// Loaded `scenario.schema.json` document is malformed or carries an unexpected `$id`.
    InvalidSchemaDocument {
        /// Explanation of the schema metadata defect.
        detail: String,
    },
    /// Scenario payload violated a structural constraint declared in `scenario.schema.json`.
    SchemaViolation {
        /// RFC 6901 pointer to the offending field (`""` for document root).
        pointer: String,
        /// Explanation of the violated schema rule.
        detail: String,
    },
    /// Derived step count $N_{\text{steps}} = \lceil 24 \cdot \text{horizon\_days} / \Delta t_h \rceil$
    /// overflowed finite `f64` or `u64`.
    StepGridOverflow {
        /// Configured horizon in days.
        horizon_days: f64,
        /// Configured uniform step size in hours.
        time_step_hours: f64,
    },
    /// Final residual step duration underflowed to non-positive annualized time $\Delta t_{\text{yr}} \le 0$.
    StepGridUnderflow {
        /// Configured horizon in days.
        horizon_days: f64,
        /// Configured uniform step size in hours.
        time_step_hours: f64,
    },
    /// Total Monte Carlo step evaluations `monte_carlo_paths * N_steps` exceeded
    /// `max_mc_step_evaluations` or overflowed.
    McStepBudgetExceeded {
        /// Computed `monte_carlo_paths * N_steps` (`u128::MAX` on overflow).
        evaluated: u128,
        /// Configured `max_mc_step_evaluations` ceiling.
        max_allowed: u64,
    },
    /// Total RQMC Sobol step evaluations `R_scram * N_sobol * (d + 2) * M_inner * N_steps`
    /// exceeded `max_sobol_step_evaluations` or overflowed.
    SobolStepBudgetExceeded {
        /// Computed Sobol step evaluations (`u128::MAX` on overflow).
        evaluated: u128,
        /// Configured `max_sobol_step_evaluations` ceiling.
        max_allowed: u64,
    },
    /// Repeated identifier slug appeared inside `sobol_dimensions`, `cohorts`, `pools`, or
    /// `corporate_treasuries`.
    DuplicateIdentifier {
        /// Collection name where the duplicate slug appeared.
        collection: &'static str,
        /// Duplicate identifier slug.
        id: String,
    },
    /// Instantaneous diffusion correlation $\rho$ failed finite Cholesky validation $1 - \rho^2 \ge 0$.
    InvalidCorrelation {
        /// Offending correlation value.
        correlation: f64,
    },
    /// Exogenous Merton jump compensator $\kappa_J$ or $\kappa_{J,\text{AI}}$ overflowed finite `f64`.
    ExogenousCompensatorOverflow,
    /// Load-time log-space unconditional Poisson tail $\ln \mathbb{P}[J > N_{J,\max}]$ exceeded
    /// $\ln(\text{posterior\_jump\_tail\_mass\_tol})$.
    PoissonTailTruncationExceeded {
        /// Computed log-space upper tail $\ln \mathbb{P}[J > N_{J,\max}]$.
        log_tail_mass: f64,
        /// Logarithm of `posterior_jump_tail_mass_tol`.
        log_max_allowed: f64,
        /// Configured `max_posterior_jump_count` ($N_{J,\max}$).
        max_posterior_jump_count: u32,
    },
    /// Core `engine1_daa` protocol schedule failed [`ProtocolScheduleConfig::validate`].
    ProtocolSchedule(ConfigError),
    /// `initial_difficulty` lies below `minimum_difficulty_floor` ($D_0 < D_{\min}$).
    InitialDifficultyBelowFloor {
        /// Configured `initial_difficulty`.
        initial_difficulty: f64,
        /// Configured `minimum_difficulty_floor`.
        minimum_difficulty_floor: f64,
    },
    /// `initial_intra_epoch_blocks` is not strictly less than `epoch_blocks` ($b_0 \ge N_{\text{epoch}}$).
    IntraEpochBlocksOutOfBounds {
        /// Configured `initial_intra_epoch_blocks`.
        initial_intra_epoch_blocks: u32,
        /// Configured `epoch_blocks`.
        epoch_blocks: u32,
    },
    /// Opening intra-epoch elapsed wall time violates $b_0 = 0 \iff \tau_{\text{epoch},0} = 0$.
    EpochBoundaryElapsedMismatch {
        /// Configured `initial_intra_epoch_blocks`.
        initial_intra_epoch_blocks: u32,
        /// Configured `initial_epoch_elapsed_seconds`.
        initial_epoch_elapsed_seconds: f64,
    },
    /// Declared `initial_equilibrium_hashrate_ehs` deviates from $D_0 \cdot 2^{32} / (\tau_0 \cdot 10^{18})$
    /// beyond `equilibrium_hashrate_rel_tol`.
    EquilibriumHashrateMismatch {
        /// Declared `initial_equilibrium_hashrate_ehs`.
        declared_ehs: f64,
        /// Derived $H^{\text{eq}}_0$ (`EH/s`).
        derived_ehs: f64,
        /// Observed relative discrepancy $|H^{\text{decl}} - H^{\text{eq}}_0| / H^{\text{eq}}_0$.
        rel_diff: f64,
        /// Declared `equilibrium_hashrate_rel_tol`.
        max_rel_tol: f64,
    },
    /// `curtailment_credit_usd_per_mwh` violates `curtailment_payoff_mode` (`== 0` vs `> 0`).
    CurtailmentPayoffCreditMismatch {
        /// Offending `cohort_id`.
        cohort_id: String,
        /// Configured curtailment payoff mode.
        mode: CurtailmentPayoffMode,
        /// Configured `curtailment_credit_usd_per_mwh`.
        credit_usd_per_mwh: f64,
    },
    /// Cohort `initial_revolver_debt_usd` exceeds `max_revolver_debt_usd`.
    RevolverDebtExceedsFacility {
        /// Offending `cohort_id`.
        cohort_id: String,
        /// Configured `initial_revolver_debt_usd`.
        initial_usd: f64,
        /// Configured `max_revolver_debt_usd`.
        max_usd: f64,
    },
    /// Cohort `pool_routing_weights` keys do not match `engine3_pool_governance.pools[].pool_id`.
    PoolRoutingKeyMismatch {
        /// Offending `cohort_id`.
        cohort_id: String,
        /// Missing or unknown `pool_id` diagnostic.
        detail: String,
    },
    /// Raw sum of a cohort's `pool_routing_weights` differs from `1.0` by more than `pool_routing_row_sum_tol`.
    PoolRoutingRowSumOutOfTolerance {
        /// Offending `cohort_id`.
        cohort_id: String,
        /// Observed raw sum $\sum_p W^{\text{raw}}_{i,p}$.
        raw_sum: f64,
        /// Configured `pool_routing_row_sum_tol`.
        tolerance: f64,
    },
    /// Step-zero active fleet hashrate $H_0 = \sum_i \alpha^{\text{init}}_i h^{\text{inst}}_i$ is
    /// not finite and strictly positive.
    NonPositiveInitialFleetHashrate {
        /// Computed aggregate active hashrate $H_0$ (`EH/s`).
        total_active_ehs: f64,
    },
    /// Raw sum of `pools[].nominal_share` differs from `1.0` by more than `nominal_share_sum_tol`.
    NominalShareSumOutOfTolerance {
        /// Observed raw sum $\sum_p \bar{s}^{\text{raw}}_p$.
        raw_sum: f64,
        /// Configured `nominal_share_sum_tol`.
        tolerance: f64,
    },
    /// Step-zero fleet-routed pool share $s_{p,0}$ deviates from normalized `nominal_share` $\bar{s}_p$.
    StepZeroRoutedShareMismatch {
        /// Offending `pool_id`.
        pool_id: String,
        /// Step-zero routed share $s_{p,0}$.
        routed_share: f64,
        /// Normalized nominal share $\bar{s}_p$.
        nominal_share: f64,
        /// Maximum permitted discrepancy `max(nominal_share_sum_tol, pool_routing_row_sum_tol)`.
        max_abs_tol: f64,
    },
    /// `initial_signaled_blocks_in_window` exceeds `signaling_window_blocks`.
    InitialSignaledBlocksExceedWindow {
        /// Configured `initial_signaled_blocks_in_window`.
        initial_signaled: u32,
        /// Configured `signaling_window_blocks`.
        window_blocks: u32,
    },
    /// `reserved_header_coinbase_wu >= block_weight_limit_wu`, leaving non-positive $W_{\text{eff}}$.
    NonPositiveEffectiveBlockWeight {
        /// Configured `block_weight_limit_wu`.
        block_weight_limit_wu: u64,
        /// Configured `reserved_header_coinbase_wu`.
        reserved_header_coinbase_wu: u64,
    },
    /// `mempool_eviction_limit_wu < block_weight_limit_wu`.
    EvictionLimitBelowBlockWeight {
        /// Configured `mempool_eviction_limit_wu`.
        mempool_eviction_limit_wu: u64,
        /// Configured `block_weight_limit_wu`.
        block_weight_limit_wu: u64,
    },
    /// `monetary_tx_weight_wu` or `inscription_tx_weight_wu` exceeds $W_{\text{eff}} = W_{\max} - W_{\text{res}}$.
    TransactionWeightExceedsEffectiveBlock {
        /// Parameter name (`"monetary_tx_weight_wu"` or `"inscription_tx_weight_wu"`).
        field: &'static str,
        /// Configured transaction weight (`WU`).
        tx_weight_wu: u64,
        /// Effective block payload capacity $W_{\text{eff}}$ (`WU`).
        effective_block_weight_wu: u64,
    },
    /// `initial_clearing_fee_sat_per_vb < min_relay_fee_sat_per_vb`.
    ClearingFeeBelowMinRelay {
        /// Configured `initial_clearing_fee_sat_per_vb`.
        initial_clearing_fee_sat_per_vb: f64,
        /// Configured `min_relay_fee_sat_per_vb`.
        min_relay_fee_sat_per_vb: f64,
    },
    /// `initial_expected_inscription_fee_btc_per_block > initial_expected_total_fee_btc_per_block`.
    InscriptionFeeExceedsTotalFee {
        /// Configured `initial_expected_inscription_fee_btc_per_block`.
        initial_inscription_fee_btc: f64,
        /// Configured `initial_expected_total_fee_btc_per_block`.
        initial_total_fee_btc: f64,
    },
    /// Fee elasticities violate `inscription_fee_elasticity > monetary_fee_elasticity > 0`.
    InvalidFeeElasticityOrdering {
        /// Configured `monetary_fee_elasticity`.
        monetary_fee_elasticity: f64,
        /// Configured `inscription_fee_elasticity`.
        inscription_fee_elasticity: f64,
    },
    /// `ln(initial_btc_price_usd)` does not lie strictly inside `(min_log_price_clamp, max_log_price_clamp)`.
    InitialLogPriceOutsideClamps {
        /// Computed $\ln(P_0)$.
        ln_initial_price: f64,
        /// Configured `min_log_price_clamp`.
        min_log_price_clamp: f64,
        /// Configured `max_log_price_clamp`.
        max_log_price_clamp: f64,
    },
    /// `otc_initial_inventory_used_btc > otc_max_inventory_btc`.
    OtcInitialInventoryExceedsMax {
        /// Configured `otc_initial_inventory_used_btc`.
        initial_used_btc: f64,
        /// Configured `otc_max_inventory_btc`.
        max_inventory_btc: f64,
    },
    /// Sobol coordinate interval violates `lower_bound < upper_bound` (or `lower_bound > 0`).
    InvalidSobolInterval {
        /// Offending `dimension_id`.
        dimension_id: String,
        /// Configured transform kind.
        transform_kind: SobolTransformKind,
        /// Configured `lower_bound`.
        lower_bound: f64,
        /// Configured `upper_bound`.
        upper_bound: f64,
    },
    /// `positive_increment_above_previous` was configured at dimension index `j == 0`.
    PositiveIncrementAtFirstSobolDimension {
        /// Offending `dimension_id` at index `0`.
        dimension_id: String,
    },
    /// A Sobol increment cannot guarantee a finite, strictly larger binary64 result.
    NonRepresentableSobolPositiveIncrement {
        /// Offending increment's `dimension_id`.
        dimension_id: String,
        /// Minimum predecessor value, or the evaluated predecessor at a single point.
        predecessor_min: f64,
        /// Maximum predecessor value, or the evaluated predecessor at a single point.
        predecessor_max: f64,
        /// Configured lower increment bound.
        lower_bound: f64,
        /// Configured upper increment bound.
        upper_bound: f64,
        /// Half the largest gap to the next greater binary64 value over the predecessor range.
        half_max_upward_ulp: f64,
    },
    /// Two Sobol dimensions targeted the same RFC 6901 `target_pointer`, breaking bijectivity.
    DuplicateSobolTargetPointer {
        /// Repeated `target_pointer`.
        target_pointer: String,
    },
    /// RFC 6901 `target_pointer` failed syntax, scope, array-index, or float-leaf resolution.
    InvalidSobolTargetPointer {
        /// Offending `dimension_id`.
        dimension_id: String,
        /// Offending `target_pointer`.
        target_pointer: String,
        /// Resolution failure reason.
        detail: String,
    },
    /// Caller passed invalid latent Sobol unit coordinates $\mathbf{u} \notin [0, 1]^d$.
    InvalidSobolUnitCoordinates {
        /// Expected vector length $d$.
        expected_len: usize,
        /// Supplied vector length.
        actual_len: usize,
        /// Coordinate error detail.
        detail: String,
    },
    /// More Sobol dimensions couple into one cross-field runtime constraint dependency group
    /// than exact deterministic vertex enumeration supports.
    SobolCoupledConstraintDimensionLimitExceeded {
        /// Identifier of the coupled runtime constraint dependency group.
        constraint_group: &'static str,
        /// Number of Sobol dimensions (including increment-chain prefixes) affecting the group.
        coupled_dimensions: usize,
        /// Maximum supported coupled dimensions for exact `2^k` vertex enumeration.
        max_supported: usize,
    },
    /// Outward-rounded interval branch-and-bound could not certify a coupled nonlinear Sobol
    /// constraint image collision-free within the deterministic subdivision budget.
    UncertifiedSobolConstraintImage {
        /// Identifier of the coupled runtime constraint dependency group.
        constraint_group: &'static str,
        /// Deterministic branch-and-bound bisection ceiling reached before failing closed.
        max_subdivisions: usize,
    },
    /// A corner, chain extremum, or interior point of `sobol_dimensions[]` produced an invalid
    /// transformed scenario.
    InvalidSobolTransformedImage {
        /// Label of the failing unit-hypercube test point.
        unit_point_label: String,
        /// Underlying schema or runtime cross-field violation at that image point.
        cause: Box<ScenarioError>,
    },
    /// Dataset manifest or pinned empirical table verification failed in [`crate::dataset`].
    DatasetVerification(DatasetError),
    /// Raw SHA-256 of `dataset_manifest_path` differed from `simulation.dataset_manifest_sha256`.
    DatasetManifestSha256Mismatch {
        /// Repository-relative `dataset_manifest_path`.
        path: String,
        /// Declared `simulation.dataset_manifest_sha256`.
        expected: String,
        /// Actual SHA-256 of the verified manifest file on disk.
        actual: String,
    },
    /// Caller-supplied `max_cutoff_utc` is not a valid canonical `YYYY-MM-DDTHH:MM:SSZ` UTC timestamp.
    InvalidCalibrationCutoffTimestamp {
        /// Offending `max_cutoff_utc` string supplied by the caller.
        max_cutoff_utc: String,
        /// Calendar or format diagnostic.
        detail: String,
    },
    /// Ex-ante `M3` calibration requires `DatasetMode::Empirical`, rejecting `Synthetic` manifests.
    NonEmpiricalCalibrationDataset {
        /// Verified `manifest_id`.
        manifest_id: String,
        /// Observed non-empirical dataset mode.
        dataset_mode: DatasetMode,
    },
    /// Pinned dataset manifest `cutoff_utc` exceeds the permitted ex-ante calibration boundary.
    CalibrationCutoffExceeded {
        /// Verified `manifest_id`.
        manifest_id: String,
        /// Manifest's `cutoff_utc` timestamp.
        manifest_cutoff_utc: String,
        /// Maximum permitted ex-ante `cutoff_utc` timestamp.
        max_cutoff_utc: String,
    },
    /// Empirical calibration manifest omits or duplicates one of the six required `M1` table families.
    IncompleteCalibrationDatasetTables {
        /// Verified `manifest_id`.
        manifest_id: String,
        /// Diagnostic listing the missing or duplicated table family.
        detail: String,
    },
}

impl fmt::Display for ScenarioError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::InvalidLoaderPolicy => {
                f.write_str("ScenarioLoaderPolicy parameters are invalid.")
            }
            Self::UnsafeRelativePath { path } => {
                write!(f, "Unsafe repository-relative scenario path `{path}`.")
            }
            Self::IoError { path, detail } => {
                write!(f, "Failed reading scenario artifact `{path}`: {detail}")
            }
            Self::WireJson { context, source } => {
                write!(f, "Wire-JSON error in `{context}`: {source}")
            }
            Self::InvalidSchemaDocument { detail } => {
                write!(f, "Invalid scenario.schema.json metadata: {detail}")
            }
            Self::SchemaViolation { pointer, detail } => {
                write!(f, "Scenario schema violation at `{pointer}`: {detail}")
            }
            Self::StepGridOverflow {
                horizon_days,
                time_step_hours,
            } => write!(
                f,
                "Step grid overflowed for horizon_days={horizon_days}, time_step_hours={time_step_hours}."
            ),
            Self::StepGridUnderflow {
                horizon_days,
                time_step_hours,
            } => write!(
                f,
                "Step grid annualized residual step underflowed to zero for horizon_days={horizon_days}, time_step_hours={time_step_hours}."
            ),
            Self::McStepBudgetExceeded {
                evaluated,
                max_allowed,
            } => write!(
                f,
                "Monte Carlo step evaluations ({evaluated}) exceed max_mc_step_evaluations ({max_allowed})."
            ),
            Self::SobolStepBudgetExceeded {
                evaluated,
                max_allowed,
            } => write!(
                f,
                "RQMC Sobol step evaluations ({evaluated}) exceed max_sobol_step_evaluations ({max_allowed})."
            ),
            Self::DuplicateIdentifier { collection, id } => {
                write!(f, "Duplicate identifier `{id}` in `{collection}`.")
            }
            Self::InvalidCorrelation { correlation } => {
                write!(
                    f,
                    "Invalid diffusion correlation {correlation} outside [-1.0, 1.0]."
                )
            }
            Self::ExogenousCompensatorOverflow => {
                f.write_str("Exogenous jump compensator overflowed finite IEEE-754 f64.")
            }
            Self::PoissonTailTruncationExceeded {
                log_tail_mass,
                log_max_allowed,
                max_posterior_jump_count,
            } => write!(
                f,
                "Unconditional log Poisson tail ({log_tail_mass:.3}) above N_J_max={max_posterior_jump_count} exceeds tolerance ({log_max_allowed:.3})."
            ),
            Self::ProtocolSchedule(err) => write!(f, "Engine 1 protocol schedule invalid: {err}"),
            Self::InitialDifficultyBelowFloor {
                initial_difficulty,
                minimum_difficulty_floor,
            } => write!(
                f,
                "initial_difficulty ({initial_difficulty}) is below minimum_difficulty_floor ({minimum_difficulty_floor})."
            ),
            Self::IntraEpochBlocksOutOfBounds {
                initial_intra_epoch_blocks,
                epoch_blocks,
            } => write!(
                f,
                "initial_intra_epoch_blocks ({initial_intra_epoch_blocks}) must be < epoch_blocks ({epoch_blocks})."
            ),
            Self::EpochBoundaryElapsedMismatch {
                initial_intra_epoch_blocks,
                initial_epoch_elapsed_seconds,
            } => write!(
                f,
                "Inconsistent opening intra-epoch state: blocks={initial_intra_epoch_blocks}, elapsed_seconds={initial_epoch_elapsed_seconds}."
            ),
            Self::EquilibriumHashrateMismatch {
                declared_ehs,
                derived_ehs,
                rel_diff,
                max_rel_tol,
            } => write!(
                f,
                "initial_equilibrium_hashrate_ehs ({declared_ehs}) differs from D_0-derived {derived_ehs} by rel_diff={rel_diff:.3e} > {max_rel_tol:.3e}."
            ),
            Self::CurtailmentPayoffCreditMismatch {
                cohort_id,
                mode,
                credit_usd_per_mwh,
            } => write!(
                f,
                "Cohort `{cohort_id}` curtailment credit ({credit_usd_per_mwh}) incompatible with mode {mode:?}."
            ),
            Self::RevolverDebtExceedsFacility {
                cohort_id,
                initial_usd,
                max_usd,
            } => write!(
                f,
                "Cohort `{cohort_id}` initial_revolver_debt_usd ({initial_usd}) exceeds max_revolver_debt_usd ({max_usd})."
            ),
            Self::PoolRoutingKeyMismatch { cohort_id, detail } => {
                write!(
                    f,
                    "Cohort `{cohort_id}` pool_routing_weights key mismatch: {detail}"
                )
            }
            Self::PoolRoutingRowSumOutOfTolerance {
                cohort_id,
                raw_sum,
                tolerance,
            } => write!(
                f,
                "Cohort `{cohort_id}` pool_routing_weights sum ({raw_sum}) outside 1.0 +/- {tolerance}."
            ),
            Self::NonPositiveInitialFleetHashrate { total_active_ehs } => {
                write!(
                    f,
                    "Initial active fleet hashrate H_0 ({total_active_ehs}) must be > 0."
                )
            }
            Self::NominalShareSumOutOfTolerance { raw_sum, tolerance } => write!(
                f,
                "Sum of pools[].nominal_share ({raw_sum}) outside 1.0 +/- {tolerance}."
            ),
            Self::StepZeroRoutedShareMismatch {
                pool_id,
                routed_share,
                nominal_share,
                max_abs_tol,
            } => write!(
                f,
                "Pool `{pool_id}` step-0 routed share ({routed_share}) differs from nominal_share ({nominal_share}) beyond {max_abs_tol}."
            ),
            Self::InitialSignaledBlocksExceedWindow {
                initial_signaled,
                window_blocks,
            } => write!(
                f,
                "initial_signaled_blocks_in_window ({initial_signaled}) exceeds signaling_window_blocks ({window_blocks})."
            ),
            Self::NonPositiveEffectiveBlockWeight {
                block_weight_limit_wu,
                reserved_header_coinbase_wu,
            } => write!(
                f,
                "reserved_header_coinbase_wu ({reserved_header_coinbase_wu}) must be < block_weight_limit_wu ({block_weight_limit_wu})."
            ),
            Self::EvictionLimitBelowBlockWeight {
                mempool_eviction_limit_wu,
                block_weight_limit_wu,
            } => write!(
                f,
                "mempool_eviction_limit_wu ({mempool_eviction_limit_wu}) < block_weight_limit_wu ({block_weight_limit_wu})."
            ),
            Self::TransactionWeightExceedsEffectiveBlock {
                field,
                tx_weight_wu,
                effective_block_weight_wu,
            } => write!(
                f,
                "{field} ({tx_weight_wu} WU) exceeds effective block capacity ({effective_block_weight_wu} WU)."
            ),
            Self::ClearingFeeBelowMinRelay {
                initial_clearing_fee_sat_per_vb,
                min_relay_fee_sat_per_vb,
            } => write!(
                f,
                "initial_clearing_fee_sat_per_vb ({initial_clearing_fee_sat_per_vb}) < min_relay_fee_sat_per_vb ({min_relay_fee_sat_per_vb})."
            ),
            Self::InscriptionFeeExceedsTotalFee {
                initial_inscription_fee_btc,
                initial_total_fee_btc,
            } => write!(
                f,
                "initial_expected_inscription_fee_btc_per_block ({initial_inscription_fee_btc}) > initial_expected_total_fee_btc_per_block ({initial_total_fee_btc})."
            ),
            Self::InvalidFeeElasticityOrdering {
                monetary_fee_elasticity,
                inscription_fee_elasticity,
            } => write!(
                f,
                "Require inscription_fee_elasticity ({inscription_fee_elasticity}) > monetary_fee_elasticity ({monetary_fee_elasticity}) > 0."
            ),
            Self::InitialLogPriceOutsideClamps {
                ln_initial_price,
                min_log_price_clamp,
                max_log_price_clamp,
            } => write!(
                f,
                "ln(initial_btc_price_usd) ({ln_initial_price}) must lie strictly inside ({min_log_price_clamp}, {max_log_price_clamp})."
            ),
            Self::OtcInitialInventoryExceedsMax {
                initial_used_btc,
                max_inventory_btc,
            } => write!(
                f,
                "otc_initial_inventory_used_btc ({initial_used_btc}) > otc_max_inventory_btc ({max_inventory_btc})."
            ),
            Self::InvalidSobolInterval {
                dimension_id,
                transform_kind,
                lower_bound,
                upper_bound,
            } => write!(
                f,
                "Sobol dimension `{dimension_id}` ({transform_kind:?}) has invalid bounds [{lower_bound}, {upper_bound}]."
            ),
            Self::PositiveIncrementAtFirstSobolDimension { dimension_id } => write!(
                f,
                "Sobol dimension `{dimension_id}` at index 0 cannot use positive_increment_above_previous."
            ),
            Self::NonRepresentableSobolPositiveIncrement {
                dimension_id,
                predecessor_min,
                predecessor_max,
                lower_bound,
                upper_bound,
                half_max_upward_ulp,
            } => write!(
                f,
                "Sobol dimension `{dimension_id}` cannot guarantee a finite strict increase over [{predecessor_min}, {predecessor_max}] with increments [{lower_bound}, {upper_bound}] (half maximum upward ULP: {half_max_upward_ulp})."
            ),
            Self::DuplicateSobolTargetPointer { target_pointer } => {
                write!(f, "Duplicate Sobol target_pointer `{target_pointer}`.")
            }
            Self::InvalidSobolTargetPointer {
                dimension_id,
                target_pointer,
                detail,
            } => write!(
                f,
                "Invalid Sobol target_pointer `{target_pointer}` on `{dimension_id}`: {detail}"
            ),
            Self::InvalidSobolUnitCoordinates {
                expected_len,
                actual_len,
                detail,
            } => write!(
                f,
                "Invalid Sobol unit coordinates (expected {expected_len}, got {actual_len}): {detail}"
            ),
            Self::SobolCoupledConstraintDimensionLimitExceeded {
                constraint_group,
                coupled_dimensions,
                max_supported,
            } => write!(
                f,
                "Sobol constraint group `{constraint_group}` couples {coupled_dimensions} dimensions; exact vertex enumeration supports at most {max_supported}"
            ),
            Self::UncertifiedSobolConstraintImage {
                constraint_group,
                max_subdivisions,
            } => write!(
                f,
                "Sobol constraint group `{constraint_group}` could not be certified across the continuous unit hypercube within {max_subdivisions} interval subdivisions"
            ),
            Self::InvalidSobolTransformedImage {
                unit_point_label,
                cause,
            } => write!(
                f,
                "Sobol transformed image failed validation at `{unit_point_label}`: {cause}"
            ),
            Self::DatasetVerification(err) => {
                write!(f, "Pinned dataset manifest verification failed: {err}")
            }
            Self::DatasetManifestSha256Mismatch {
                path,
                expected,
                actual,
            } => write!(
                f,
                "Dataset manifest SHA-256 mismatch for `{path}`: scenario expects {expected}, disk has {actual}."
            ),
            Self::InvalidCalibrationCutoffTimestamp {
                max_cutoff_utc,
                detail,
            } => write!(
                f,
                "Invalid ex-ante calibration cutoff timestamp `{max_cutoff_utc}`: {detail}"
            ),
            Self::NonEmpiricalCalibrationDataset {
                manifest_id,
                dataset_mode,
            } => write!(
                f,
                "Ex-ante calibration requires an empirical dataset manifest, but `{manifest_id}` has mode {dataset_mode:?}."
            ),
            Self::CalibrationCutoffExceeded {
                manifest_id,
                manifest_cutoff_utc,
                max_cutoff_utc,
            } => write!(
                f,
                "Dataset manifest `{manifest_id}` cutoff_utc `{manifest_cutoff_utc}` exceeds ex-ante calibration cutoff `{max_cutoff_utc}`."
            ),
            Self::IncompleteCalibrationDatasetTables {
                manifest_id,
                detail,
            } => write!(
                f,
                "Empirical calibration dataset manifest `{manifest_id}` has incomplete table coverage: {detail}"
            ),
        }
    }
}

impl std::error::Error for ScenarioError {}

/// Computes the exact log-space unconditional Poisson upper tail $\ln \mathbb{P}[J > N_{\max}]$
/// for $J \sim \operatorname{Poisson}(\Lambda)$ without floating-point `1 - CDF` cancellation.
///
/// Returns `f64::NEG_INFINITY` when `lambda == 0.0`.
///
/// # Examples
///
/// ```
/// use powsec_core::scenario::log_poisson_upper_tail;
///
/// assert_eq!(log_poisson_upper_tail(0.0, 16), Ok(f64::NEG_INFINITY));
/// // For hourly lambda_J = 4/yr (Lambda = 4 / 8760), tail above N_max = 16 is well below 1e-12.
/// let log_tail = log_poisson_upper_tail(4.0 / 8_760.0, 16)?;
/// assert!(log_tail < libm::log(1.0e-12));
/// # Ok::<(), powsec_core::scenario::ScenarioError>(())
/// ```
///
/// # Errors
///
/// Returns [`ScenarioError::ExogenousCompensatorOverflow`] if `lambda` is negative or non-finite.
pub fn log_poisson_upper_tail(lambda: f64, n_max: u32) -> Result<f64, ScenarioError> {
    if !lambda.is_finite() || lambda < 0.0 {
        return Err(ScenarioError::ExogenousCompensatorOverflow);
    }
    if lambda == 0.0 {
        return Ok(f64::NEG_INFINITY);
    }
    // When mean `lambda >= n_max + 1`, the median of Poisson(lambda) exceeds `n_max`, so
    // P[J > n_max] > 0.5 (ln P > -ln 2). Sum directly from the lower tail in that regime to avoid
    // divergence of the upper geometric ratio `lambda / (n_max + 2)`.
    let upper_start = u64::from(n_max) + 1;
    let log_lambda = libm::log(lambda);
    if lambda >= upper_start as f64 {
        let mut max_log = f64::NEG_INFINITY;
        let mut logs = Vec::with_capacity(upper_start as usize);
        let mut log_fact = 0.0_f64;
        for k in 0..upper_start {
            if k > 0 {
                log_fact += libm::log(k as f64);
            }
            let lk = -lambda + (k as f64) * log_lambda - log_fact;
            max_log = max_log.max(lk);
            logs.push(lk);
        }
        let sum_exp: f64 = logs.iter().map(|&lk| libm::exp(lk - max_log)).sum();
        let log_cdf = max_log + libm::log(sum_exp);
        if log_cdf >= 0.0 {
            return Ok(0.0);
        }
        let tail = -libm::expm1(log_cdf);
        return Ok(libm::log(tail));
    }

    // Exact cancellation-free positive series in log space:
    // P[J >= N+1] = p_{N+1} * (1 + Lambda/(N+2) + Lambda^2/((N+2)(N+3)) + ...)
    let mut log_fact_np1 = 0.0_f64;
    for i in 2..=upper_start {
        log_fact_np1 += libm::log(i as f64);
    }
    let log_p_np1 = -lambda + (upper_start as f64) * log_lambda - log_fact_np1;
    let mut series_sum = 1.0_f64;
    let mut term = 1.0_f64;
    let mut denom = upper_start + 1;
    loop {
        let next_term = term * (lambda / (denom as f64));
        if !next_term.is_finite() {
            return Err(ScenarioError::ExogenousCompensatorOverflow);
        }
        let next_sum = series_sum + next_term;
        if next_sum == series_sum {
            break;
        }
        if next_term >= term {
            return Err(ScenarioError::ExogenousCompensatorOverflow);
        }
        term = next_term;
        series_sum = next_sum;
        denom = denom.saturating_add(1);
    }
    Ok(log_p_np1 + libm::log(series_sum))
}

/// Parses and validates raw UTF-8 scenario JSON bytes against `schema` and all Gate `M2.1`
/// cross-field runtime invariants (without performing disk dataset-manifest I/O).
///
/// # Errors
///
/// Returns [`ScenarioError`] if `max_json_depth == 0`, wire-JSON duplicate-key/exact-integer
/// parsing fails, any structural rule of `scenario.schema.json` fails, or any runtime cross-field
/// or Sobol image check fails.
pub fn parse_and_validate_scenario_bytes(
    raw_bytes: &[u8],
    schema: &ScenarioSchemaContract,
    max_json_depth: usize,
) -> Result<ScenarioConfig, ScenarioError> {
    if max_json_depth == 0 {
        return Err(ScenarioError::InvalidLoaderPolicy);
    }
    let wire_root = parse_wire_json_bytes(raw_bytes, max_json_depth).map_err(|source| {
        ScenarioError::WireJson {
            context: String::from("scenario"),
            source,
        }
    })?;
    schema.validate_scenario_wire(&wire_root)?;
    decode_and_validate_runtime(wire_root, schema, true)
}

/// Loads, schema-validates, cross-field-checks, and SHA-256-verifies a repository scenario JSON
/// file together with its pinned `dataset_manifest_path` and all referenced dataset snapshots.
///
/// # Guarantees
///
/// 1. Rejects path traversal and reads `policy.schema_rel_path` and `scenario_rel_path` from
///    `repo_root`.
/// 2. Rejects duplicate JSON object keys and fractional float tokens on exact integer fields.
/// 3. Validates every structural bound from `scenario.schema.json` (`0.5.0`) with zero hard-coded
///    tuning constants (`PSM-REQ-002`).
/// 4. Canonically normalizes `pool_routing_weights` and `pools[].nominal_share` and verifies all
///    Gate `M2.1` cross-field invariants and Sobol transformed image corners.
/// 5. Verifies `simulation.dataset_manifest_path` raw-file SHA-256 against
///    `simulation.dataset_manifest_sha256` and validates every pinned dataset table snapshot via
///    [`verify_dataset_manifest_file`].
///
/// # Caller Requirements
///
/// `repo_root` must point to the repository checkout root, `scenario_rel_path` must be a safe
/// repository-relative `.json` path, and `policy` must supply explicit JSON depth and signaling
/// share tolerances.
///
/// # Errors
///
/// Returns [`ScenarioError`] naming the exact failed parser, schema, runtime cross-field, Sobol
/// image, or dataset provenance check.
///
/// # Cancellation and Commit Point
///
/// Read-only verification with zero filesystem mutations; returns `Ok(VerifiedScenario)` only
/// after every check completes cleanly.
///
/// # Non-Guarantees
///
/// Does not execute Monte Carlo path simulation (Gates `M2.2`–`M2.4`).
pub fn load_verified_scenario_file(
    repo_root: &Path,
    scenario_rel_path: &str,
    policy: &ScenarioLoaderPolicy,
) -> Result<VerifiedScenario, ScenarioError> {
    policy.validate()?;
    validate_safe_rel_json_path(scenario_rel_path)?;
    let schema = ScenarioSchemaContract::from_file(
        repo_root,
        &policy.schema_rel_path,
        policy.dataset_policy.max_json_depth,
    )?;
    let full_scenario_path = repo_root.join(scenario_rel_path);
    let raw_bytes = fs::read(&full_scenario_path).map_err(|err| ScenarioError::IoError {
        path: String::from(scenario_rel_path),
        detail: err.to_string(),
    })?;
    let config_sha256 = sha256_hex(&raw_bytes);
    let config = parse_and_validate_scenario_bytes(
        &raw_bytes,
        &schema,
        policy.dataset_policy.max_json_depth,
    )?;
    let dataset_manifest = match verify_dataset_manifest_file(
        repo_root,
        &config.simulation.dataset_manifest_path,
        &policy.dataset_policy,
    ) {
        Ok(manifest) => manifest,
        Err(err) => return Err(ScenarioError::DatasetVerification(err)),
    };
    if dataset_manifest.manifest_sha256 != config.simulation.dataset_manifest_sha256 {
        return Err(ScenarioError::DatasetManifestSha256Mismatch {
            path: config.simulation.dataset_manifest_path.clone(),
            expected: config.simulation.dataset_manifest_sha256.clone(),
            actual: dataset_manifest.manifest_sha256,
        });
    }
    let schema_sha256 = String::from(schema.schema_sha256());
    let loader_seal = VerifiedScenarioSeal {
        effective_config_sha256: config.canonical_effective_config_sha256(),
        config_sha256: config_sha256.clone(),
        schema_sha256: schema_sha256.clone(),
        dataset_manifest: dataset_manifest.clone(),
    };
    Ok(VerifiedScenario {
        config,
        config_sha256,
        schema_sha256,
        dataset_manifest,
        loader_seal,
    })
}

/// Verifies that an already-loaded [`VerifiedScenario`] satisfies the strict Milestone `M3`
/// pre-cutoff empirical calibration boundary (`CONCEPT.md` §4.1, `MILESTONES.md` §2.5 Gate `M3.1`).
///
/// Specifically enforces:
/// 1. `max_cutoff_utc` is a valid canonical ISO-8601 UTC timestamp (`YYYY-MM-DDTHH:MM:SSZ`).
/// 2. `verified.dataset_manifest.dataset_mode == DatasetMode::Empirical` (rejecting synthetic
///    manifests such as `data/synthetic-baseline-manifest.json`).
/// 3. `verified.dataset_manifest.cutoff_utc <= max_cutoff_utc` (preventing post-cutoff evaluation
///    manifests such as `2026-12-06T23:59:59Z` from leaking into `<= 2026-02-17T23:59:59Z` ex-ante
///    calibration).
/// 4. Exactly one verified snapshot is present for each of the six canonical `M1` empirical table
///    families ([`DatasetTableKind::ALL`]).
///
/// # Examples
///
/// ```no_run
/// use std::path::Path;
/// use powsec_core::dataset::DatasetVerificationPolicy;
/// use powsec_core::scenario::{
///     ScenarioLoaderPolicy, load_verified_scenario_file, verify_ex_ante_calibration_scenario,
/// };
///
/// # fn main() -> Result<(), Box<dyn std::error::Error>> {
/// let policy = ScenarioLoaderPolicy {
///     schema_rel_path: String::from("configuration/scenario.schema.json"),
///     dataset_policy: DatasetVerificationPolicy {
///         max_json_depth: 32,
///         signaling_share_abs_tol: 1.0e-6,
///     },
/// };
/// let verified = load_verified_scenario_file(
///     Path::new("../../.."),
///     "configuration/ex-ante-bitcoin-20260217.json",
///     &policy,
/// )?;
/// verify_ex_ante_calibration_scenario(&verified, "2026-02-17T23:59:59Z")?;
/// # Ok(())
/// # }
/// ```
///
/// # Errors
///
/// Returns [`ScenarioError::InvalidCalibrationCutoffTimestamp`] if `max_cutoff_utc` is malformed,
/// [`ScenarioError::NonEmpiricalCalibrationDataset`] if the pinned manifest is not empirical,
/// [`ScenarioError::CalibrationCutoffExceeded`] if `dataset_manifest.cutoff_utc > max_cutoff_utc`,
/// or [`ScenarioError::IncompleteCalibrationDatasetTables`] if any of the six canonical empirical
/// table families is missing or duplicated.
pub fn verify_ex_ante_calibration_scenario(
    verified: &VerifiedScenario,
    max_cutoff_utc: &str,
) -> Result<(), ScenarioError> {
    if let Err(err) = validate_rfc3339_utc(max_cutoff_utc, "max_cutoff_utc") {
        return Err(ScenarioError::InvalidCalibrationCutoffTimestamp {
            max_cutoff_utc: String::from(max_cutoff_utc),
            detail: err.to_string(),
        });
    }
    let manifest = &verified.dataset_manifest;
    if manifest.dataset_mode != DatasetMode::Empirical {
        return Err(ScenarioError::NonEmpiricalCalibrationDataset {
            manifest_id: manifest.manifest_id.clone(),
            dataset_mode: manifest.dataset_mode,
        });
    }
    if manifest.cutoff_utc.as_str() > max_cutoff_utc {
        return Err(ScenarioError::CalibrationCutoffExceeded {
            manifest_id: manifest.manifest_id.clone(),
            manifest_cutoff_utc: manifest.cutoff_utc.clone(),
            max_cutoff_utc: String::from(max_cutoff_utc),
        });
    }
    let mut seen_kinds = BTreeSet::new();
    for src in &manifest.sources {
        if !seen_kinds.insert(src.table_kind) {
            return Err(ScenarioError::IncompleteCalibrationDatasetTables {
                manifest_id: manifest.manifest_id.clone(),
                detail: format!(
                    "duplicate empirical table family `{}` in source `{}`",
                    src.table_kind.canonical_name(),
                    src.source_id
                ),
            });
        }
    }
    for required_kind in DatasetTableKind::ALL {
        if !seen_kinds.contains(&required_kind) {
            return Err(ScenarioError::IncompleteCalibrationDatasetTables {
                manifest_id: manifest.manifest_id.clone(),
                detail: format!(
                    "missing required empirical table family `{}`",
                    required_kind.canonical_name()
                ),
            });
        }
    }
    Ok(())
}

/// Loads, validates, SHA-256-verifies, and enforces the strict Milestone `M3` pre-cutoff empirical
/// calibration boundary (`<= max_cutoff_utc`) on a repository scenario JSON file.
///
/// # Errors
///
/// Returns [`ScenarioError`] if `max_cutoff_utc` is not a canonical `YYYY-MM-DDTHH:MM:SSZ` UTC
/// timestamp, if [`load_verified_scenario_file`] fails, or if
/// [`verify_ex_ante_calibration_scenario`] rejects a non-empirical, post-cutoff, or table-incomplete
/// dataset manifest.
pub fn load_verified_ex_ante_scenario_file(
    repo_root: &Path,
    scenario_rel_path: &str,
    policy: &ScenarioLoaderPolicy,
    max_cutoff_utc: &str,
) -> Result<VerifiedScenario, ScenarioError> {
    if let Err(err) = validate_rfc3339_utc(max_cutoff_utc, "max_cutoff_utc") {
        return Err(ScenarioError::InvalidCalibrationCutoffTimestamp {
            max_cutoff_utc: String::from(max_cutoff_utc),
            detail: err.to_string(),
        });
    }
    let verified = load_verified_scenario_file(repo_root, scenario_rel_path, policy)?;
    verify_ex_ante_calibration_scenario(&verified, max_cutoff_utc)?;
    Ok(verified)
}

fn interpolate_linear_exact_endpoints(a: f64, b: f64, u: f64) -> f64 {
    if u == 0.0 {
        a
    } else if u == 1.0 {
        b
    } else {
        (a + (b - a) * u).clamp(a, b)
    }
}

fn interpolate_log_exact_endpoints(a: f64, b: f64, u: f64) -> f64 {
    if u == 0.0 {
        a
    } else if u == 1.0 {
        b
    } else {
        // Interpolate the logs directly: even finite positive endpoints can overflow b / a.
        let log_a = libm::log(a);
        let log_b = libm::log(b);
        let raw = libm::exp((1.0 - u) * log_a + u * log_b);
        if raw.is_finite() && raw > 0.0 {
            raw.clamp(a, b)
        } else {
            f64::NAN
        }
    }
}

fn decode_and_validate_runtime(
    wire_root: WireJsonValue,
    schema: &ScenarioSchemaContract,
    check_sobol_image: bool,
) -> Result<ScenarioConfig, ScenarioError> {
    let root = as_obj(&wire_root, "scenario")?;
    let schema_id = String::from(req_str(root, "$schema", "scenario")?);
    let schema_version = String::from(req_str(root, "schema_version", "scenario")?);
    let scenario_id = String::from(req_str(root, "scenario_id", "scenario")?);
    let description = String::from(req_str(root, "description", "scenario")?);

    let simulation = decode_simulation(req_obj(root, "simulation", "scenario")?)?;
    let exogenous_factors = decode_exogenous(
        req_obj(root, "exogenous_factors", "scenario")?,
        simulation.time_step_hours,
    )?;
    let engine1_daa = decode_engine1(req_obj(root, "engine1_daa", "scenario")?)?;

    // Decode Engine 3 pools first so Engine 2 can validate routing key-set equality and step-0
    // routed share parity against normalized nominal pool shares.
    let (mut engine3_pool_governance, pool_id_set) =
        decode_engine3(req_obj(root, "engine3_pool_governance", "scenario")?)?;
    let engine2_miners =
        decode_engine2(req_obj(root, "engine2_miners", "scenario")?, &pool_id_set)?;

    // Verify step-0 fleet-routed share parity against normalized `pools[].nominal_share` (`CONCEPT.md` §2.6).
    let routed_raw: BTreeMap<String, f64> = pool_id_set
        .iter()
        .map(|pid| {
            let pool_ehs: f64 = engine2_miners
                .cohorts
                .iter()
                .map(|cohort| {
                    cohort.initial_active_hashrate_ehs()
                        * cohort.pool_routing_weights.get(pid).copied().unwrap_or(0.0)
                })
                .sum();
            (pid.clone(), pool_ehs)
        })
        .collect();
    let routed_sum: f64 = routed_raw.values().sum();
    if !routed_sum.is_finite() {
        return Err(ScenarioError::NonPositiveInitialFleetHashrate {
            total_active_ehs: routed_sum,
        });
    }
    let parity_tol = engine3_pool_governance
        .nominal_share_sum_tol
        .max(engine2_miners.pool_routing_row_sum_tol);
    let mut initial_routed_pool_shares = BTreeMap::new();
    for pool in &engine3_pool_governance.pools {
        let s_p0 = routed_raw.get(&pool.pool_id).copied().unwrap_or(0.0) / routed_sum;
        let diff = (s_p0 - pool.nominal_share).abs();
        if !diff.is_finite() || diff > parity_tol {
            return Err(ScenarioError::StepZeroRoutedShareMismatch {
                pool_id: pool.pool_id.clone(),
                routed_share: s_p0,
                nominal_share: pool.nominal_share,
                max_abs_tol: parity_tol,
            });
        }
        initial_routed_pool_shares.insert(pool.pool_id.clone(), s_p0);
    }
    engine3_pool_governance.initial_routed_pool_shares = initial_routed_pool_shares;

    let engine4_fee_thermostat =
        decode_engine4(req_obj(root, "engine4_fee_thermostat", "scenario")?)?;
    let engine5_liquidity_cascade =
        decode_engine5(req_obj(root, "engine5_liquidity_cascade", "scenario")?)?;

    // Validate RFC 6901 `target_pointer` resolution against both scenario instance and schema leaf type.
    for dim in &simulation.sobol_dimensions {
        schema.resolve_number_pointer(&dim.dimension_id, &dim.target_pointer, &wire_root)?;
    }

    let config = ScenarioConfig {
        schema_id,
        schema_version,
        scenario_id,
        description,
        simulation,
        exogenous_factors,
        engine1_daa,
        engine2_miners,
        engine3_pool_governance,
        engine4_fee_thermostat,
        engine5_liquidity_cascade,
        wire_backing: wire_root,
    };

    if check_sobol_image {
        validate_sobol_image_extrema(&config, schema)?;
    }

    Ok(config)
}

fn decode_simulation(
    obj: &BTreeMap<String, WireJsonValue>,
) -> Result<SimulationControlConfig, ScenarioError> {
    let ctx = "simulation";
    let seed_hex = String::from(req_str(obj, "seed_hex", ctx)?);
    let master_seed = decode_hex32(&seed_hex)?;
    let monte_carlo_paths = req_u32(obj, "monte_carlo_paths", ctx)?;
    let horizon_days = req_f64(obj, "horizon_days", ctx)?;
    let time_step_hours = req_f64(obj, "time_step_hours", ctx)?;

    let (total_steps, final_step_hours) = compute_step_grid(horizon_days, time_step_hours)?;

    let max_mc_step_evaluations = req_u64(obj, "max_mc_step_evaluations", ctx)?;
    let mc_evals_u128 = u128::from(monte_carlo_paths).saturating_mul(u128::from(total_steps));
    if mc_evals_u128 > u128::from(max_mc_step_evaluations) {
        return Err(ScenarioError::McStepBudgetExceeded {
            evaluated: mc_evals_u128,
            max_allowed: max_mc_step_evaluations,
        });
    }
    let Ok(mc_step_evaluations) = u64::try_from(mc_evals_u128) else {
        return Err(ScenarioError::McStepBudgetExceeded {
            evaluated: mc_evals_u128,
            max_allowed: max_mc_step_evaluations,
        });
    };

    let max_sobol_step_evaluations = req_u64(obj, "max_sobol_step_evaluations", ctx)?;
    let max_blocks_per_step = req_u32(obj, "max_blocks_per_step", ctx)?;
    let max_step_rng_words = req_u32(obj, "max_step_rng_words", ctx)?;
    let sobol_scramble_replicates = req_u32(obj, "sobol_scramble_replicates", ctx)?;
    let sobol_samples = req_u32(obj, "sobol_samples", ctx)?;
    if !sobol_samples.is_power_of_two() {
        return Err(ScenarioError::SchemaViolation {
            pointer: String::from("/simulation/sobol_samples"),
            detail: format!("sobol_samples ({sobol_samples}) must be a power of two"),
        });
    }
    let sobol_inner_paths = req_u32(obj, "sobol_inner_paths", ctx)?;
    let sobol_estimand = match req_str(obj, "sobol_estimand", ctx)? {
        "hashrate_survival_exceedance" => SobolEstimand::HashrateSurvivalExceedance,
        "peak_epoch_duration_seconds" => SobolEstimand::PeakEpochDurationSeconds,
        "max_log_price_drawdown" => SobolEstimand::MaxLogPriceDrawdown,
        other => {
            return Err(ScenarioError::SchemaViolation {
                pointer: String::from("/simulation/sobol_estimand"),
                detail: format!("unrecognized sobol_estimand `{other}`"),
            });
        }
    };
    let sobol_critical_hashrate_fraction = req_f64(obj, "sobol_critical_hashrate_fraction", ctx)?;
    let sobol_zero_variance_tol = req_f64(obj, "sobol_zero_variance_tol", ctx)?;

    let dims_arr = req_arr(obj, "sobol_dimensions", ctx)?;
    let mut seen_dim_ids = BTreeSet::new();
    let mut seen_pointers = BTreeSet::new();
    let mut sobol_dimensions = Vec::with_capacity(dims_arr.len());
    let mut prev_range: Option<(f64, f64)> = None;
    for (idx, item) in dims_arr.iter().enumerate() {
        let d_ctx = format!("simulation.sobol_dimensions[{idx}]");
        let d_obj = as_obj(item, &d_ctx)?;
        let dimension_id = String::from(req_str(d_obj, "dimension_id", &d_ctx)?);
        if !seen_dim_ids.insert(dimension_id.clone()) {
            return Err(ScenarioError::DuplicateIdentifier {
                collection: "simulation.sobol_dimensions",
                id: dimension_id,
            });
        }
        let target_pointer = String::from(req_str(d_obj, "target_pointer", &d_ctx)?);
        if !seen_pointers.insert(target_pointer.clone()) {
            return Err(ScenarioError::DuplicateSobolTargetPointer { target_pointer });
        }
        let transform_kind = match req_str(d_obj, "transform_kind", &d_ctx)? {
            "uniform_interval" => SobolTransformKind::UniformInterval,
            "log_uniform_interval" => SobolTransformKind::LogUniformInterval,
            "positive_increment_above_previous" => {
                SobolTransformKind::PositiveIncrementAbovePrevious
            }
            other => {
                return Err(ScenarioError::SchemaViolation {
                    pointer: format!("/simulation/sobol_dimensions/{idx}/transform_kind"),
                    detail: format!("unrecognized transform_kind `{other}`"),
                });
            }
        };
        let lower_bound = req_f64(d_obj, "lower_bound", &d_ctx)?;
        let upper_bound = req_f64(d_obj, "upper_bound", &d_ctx)?;
        let needs_positive_lower = matches!(
            transform_kind,
            SobolTransformKind::LogUniformInterval
                | SobolTransformKind::PositiveIncrementAbovePrevious
        );
        if lower_bound >= upper_bound || (needs_positive_lower && lower_bound <= 0.0) {
            return Err(ScenarioError::InvalidSobolInterval {
                dimension_id,
                transform_kind,
                lower_bound,
                upper_bound,
            });
        }
        let next_range = match transform_kind {
            SobolTransformKind::UniformInterval | SobolTransformKind::LogUniformInterval => {
                (lower_bound, upper_bound)
            }
            SobolTransformKind::PositiveIncrementAbovePrevious => {
                let Some((prev_min, prev_max)) = prev_range else {
                    return Err(ScenarioError::PositiveIncrementAtFirstSobolDimension {
                        dimension_id,
                    });
                };
                // Either endpoint can have the widest upward spacing. A half-ULP tie
                // can round back to an even predecessor strictly inside the range.
                let ulp_lo = prev_min.next_up() - prev_min;
                let ulp_hi = prev_max.next_up() - prev_max;
                let half_max_upward_ulp = 0.5 * ulp_lo.max(ulp_hi);
                let next_min = prev_min + lower_bound;
                let next_max = prev_max + upper_bound;
                if lower_bound <= half_max_upward_ulp || !next_max.is_finite() {
                    return Err(ScenarioError::NonRepresentableSobolPositiveIncrement {
                        dimension_id,
                        predecessor_min: prev_min,
                        predecessor_max: prev_max,
                        lower_bound,
                        upper_bound,
                        half_max_upward_ulp,
                    });
                }
                (next_min, next_max)
            }
        };
        prev_range = Some(next_range);
        sobol_dimensions.push(SobolDimensionConfig {
            dimension_id,
            target_pointer,
            transform_kind,
            lower_bound,
            upper_bound,
        });
    }

    let radial_factor = (sobol_dimensions.len() + SOBOL_BASE_MATRIX_COUNT) as u128;
    let sobol_evals_u128 = u128::from(sobol_scramble_replicates)
        .saturating_mul(u128::from(sobol_samples))
        .saturating_mul(radial_factor)
        .saturating_mul(u128::from(sobol_inner_paths))
        .saturating_mul(u128::from(total_steps));
    if sobol_evals_u128 > u128::from(max_sobol_step_evaluations) {
        return Err(ScenarioError::SobolStepBudgetExceeded {
            evaluated: sobol_evals_u128,
            max_allowed: max_sobol_step_evaluations,
        });
    }
    let Ok(sobol_step_evaluations) = u64::try_from(sobol_evals_u128) else {
        return Err(ScenarioError::SobolStepBudgetExceeded {
            evaluated: sobol_evals_u128,
            max_allowed: max_sobol_step_evaluations,
        });
    };

    let dataset_manifest_path = String::from(req_str(obj, "dataset_manifest_path", ctx)?);
    let dataset_manifest_sha256 = String::from(req_str(obj, "dataset_manifest_sha256", ctx)?);

    Ok(SimulationControlConfig {
        seed_hex,
        master_seed,
        monte_carlo_paths,
        horizon_days,
        time_step_hours,
        total_steps,
        final_step_hours,
        max_mc_step_evaluations,
        mc_step_evaluations,
        max_sobol_step_evaluations,
        sobol_step_evaluations,
        max_blocks_per_step,
        max_step_rng_words,
        sobol_scramble_replicates,
        sobol_samples,
        sobol_inner_paths,
        sobol_estimand,
        sobol_critical_hashrate_fraction,
        sobol_zero_variance_tol,
        sobol_dimensions,
        dataset_manifest_path,
        dataset_manifest_sha256,
    })
}

fn compute_step_grid(horizon_days: f64, time_step_hours: f64) -> Result<(u64, f64), ScenarioError> {
    if !horizon_days.is_finite() || horizon_days <= 0.0 {
        return Err(ScenarioError::StepGridOverflow {
            horizon_days,
            time_step_hours,
        });
    }
    let total_hours = HOURS_PER_DAY * horizon_days;
    if !total_hours.is_finite() {
        return Err(ScenarioError::StepGridOverflow {
            horizon_days,
            time_step_hours,
        });
    }
    let raw_steps = libm::ceil(total_hours / time_step_hours);
    if !(1.0..=(u64::MAX as f64)).contains(&raw_steps) {
        return Err(ScenarioError::StepGridOverflow {
            horizon_days,
            time_step_hours,
        });
    }
    #[allow(clippy::cast_possible_truncation, clippy::cast_sign_loss)]
    let n_ceil = raw_steps as u64;
    // Guard against 1-ULP upward division rounding where `(n_ceil - 1) * time_step_hours >= total_hours`.
    let (total_steps, final_step_hours) = if ((n_ceil - 1) as f64) * time_step_hours >= total_hours
    {
        (n_ceil - 1, time_step_hours)
    } else {
        let elapsed_before_last = ((n_ceil - 1) as f64) * time_step_hours;
        let rem = (total_hours - elapsed_before_last).min(time_step_hours);
        (n_ceil, rem)
    };
    let final_dt_yr = final_step_hours / HOURS_PER_YEAR;
    if final_dt_yr == 0.0 {
        return Err(ScenarioError::StepGridUnderflow {
            horizon_days,
            time_step_hours,
        });
    }
    Ok((total_steps, final_step_hours))
}

fn decode_hex32(hex: &str) -> Result<[u8; 32], ScenarioError> {
    if hex.len() != 64 {
        return Err(ScenarioError::SchemaViolation {
            pointer: String::from("/simulation/seed_hex"),
            detail: String::from("seed_hex must contain 64 lowercase hexadecimal characters"),
        });
    }
    let mut out = [0_u8; 32];
    for (idx, &[hi_b, lo_b]) in hex.as_bytes().as_chunks::<2>().0.iter().enumerate() {
        let hi = decode_lower_hex_nibble(hi_b)?;
        let lo = decode_lower_hex_nibble(lo_b)?;
        out[idx] = (hi << 4) + lo;
    }
    Ok(out)
}

fn decode_lower_hex_nibble(byte: u8) -> Result<u8, ScenarioError> {
    match byte {
        b'0'..=b'9' => Ok(byte - b'0'),
        b'a'..=b'f' => Ok(byte - b'a' + 10),
        _ => Err(ScenarioError::SchemaViolation {
            pointer: String::from("/simulation/seed_hex"),
            detail: String::from("seed_hex contains non-lowercase-hexadecimal character"),
        }),
    }
}

fn decode_exogenous(
    obj: &BTreeMap<String, WireJsonValue>,
    time_step_hours: f64,
) -> Result<ExogenousFactorsConfig, ScenarioError> {
    let ctx = "exogenous_factors";
    let btc_drift_annual = req_f64(obj, "btc_drift_annual", ctx)?;
    let btc_vol_annual = req_f64(obj, "btc_vol_annual", ctx)?;
    let ai_equity_drift_annual = req_f64(obj, "ai_equity_drift_annual", ctx)?;
    let ai_equity_vol_annual = req_f64(obj, "ai_equity_vol_annual", ctx)?;
    let correlation_btc_ai_equity = req_f64(obj, "correlation_btc_ai_equity", ctx)?;
    let jump_intensity_per_year = req_f64(obj, "jump_intensity_per_year", ctx)?;
    let jump_mean_log_btc = req_f64(obj, "jump_mean_log_btc", ctx)?;
    let jump_std_log_btc = req_f64(obj, "jump_std_log_btc", ctx)?;
    let ai_cojump_beta = req_f64(obj, "ai_cojump_beta", ctx)?;
    let max_posterior_jump_count = req_u32(obj, "max_posterior_jump_count", ctx)?;
    let posterior_jump_tail_mass_tol = req_f64(obj, "posterior_jump_tail_mass_tol", ctx)?;

    if !(-1.0..=1.0).contains(&correlation_btc_ai_equity) {
        return Err(ScenarioError::InvalidCorrelation {
            correlation: correlation_btc_ai_equity,
        });
    }

    let kappa_btc = libm::expm1(jump_mean_log_btc + 0.5 * jump_std_log_btc * jump_std_log_btc);
    let ai_jump_std = ai_cojump_beta * jump_std_log_btc;
    let kappa_ai =
        libm::expm1(ai_cojump_beta * jump_mean_log_btc + 0.5 * ai_jump_std * ai_jump_std);
    if !kappa_btc.is_finite() || !kappa_ai.is_finite() {
        return Err(ScenarioError::ExogenousCompensatorOverflow);
    }

    let dt_yr = time_step_hours / HOURS_PER_YEAR;
    let lambda_step = jump_intensity_per_year * dt_yr;
    let unconditional_poisson_log_tail =
        log_poisson_upper_tail(lambda_step, max_posterior_jump_count)?;
    let log_tol = libm::log(posterior_jump_tail_mass_tol);
    if unconditional_poisson_log_tail > log_tol {
        return Err(ScenarioError::PoissonTailTruncationExceeded {
            log_tail_mass: unconditional_poisson_log_tail,
            log_max_allowed: log_tol,
            max_posterior_jump_count,
        });
    }

    Ok(ExogenousFactorsConfig {
        btc_drift_annual,
        btc_vol_annual,
        ai_equity_drift_annual,
        ai_equity_vol_annual,
        correlation_btc_ai_equity,
        jump_intensity_per_year,
        jump_mean_log_btc,
        jump_std_log_btc,
        ai_cojump_beta,
        max_posterior_jump_count,
        posterior_jump_tail_mass_tol,
        unconditional_poisson_log_tail,
    })
}

fn decode_engine1(
    obj: &BTreeMap<String, WireJsonValue>,
) -> Result<Engine1DaaConfig, ScenarioError> {
    let ctx = "engine1_daa";
    let target_block_seconds = req_f64(obj, "target_block_seconds", ctx)?;
    let epoch_blocks = req_u32(obj, "epoch_blocks", ctx)?;
    let min_downward_retarget_factor = req_f64(obj, "min_downward_retarget_factor", ctx)?;
    let max_upward_retarget_factor = req_f64(obj, "max_upward_retarget_factor", ctx)?;
    let minimum_difficulty_floor = req_f64(obj, "minimum_difficulty_floor", ctx)?;
    let initial_difficulty = req_f64(obj, "initial_difficulty", ctx)?;
    let initial_equilibrium_hashrate_ehs = req_f64(obj, "initial_equilibrium_hashrate_ehs", ctx)?;
    let equilibrium_hashrate_rel_tol = req_f64(obj, "equilibrium_hashrate_rel_tol", ctx)?;
    let initial_intra_epoch_blocks = req_u32(obj, "initial_intra_epoch_blocks", ctx)?;
    let initial_epoch_elapsed_seconds = req_f64(obj, "initial_epoch_elapsed_seconds", ctx)?;
    let block_subsidy_btc = req_f64(obj, "block_subsidy_btc", ctx)?;
    let confirmation_depth_blocks = req_u32(obj, "confirmation_depth_blocks", ctx)?;
    let attacker_margin_epsilon = req_f64(obj, "attacker_margin_epsilon", ctx)?;

    let schedule = ProtocolScheduleConfig {
        target_block_seconds,
        epoch_blocks,
        max_upward_retarget_factor,
        min_downward_retarget_factor,
    };
    schedule
        .validate()
        .map_err(ScenarioError::ProtocolSchedule)?;

    if initial_difficulty < minimum_difficulty_floor {
        return Err(ScenarioError::InitialDifficultyBelowFloor {
            initial_difficulty,
            minimum_difficulty_floor,
        });
    }
    if initial_intra_epoch_blocks >= epoch_blocks {
        return Err(ScenarioError::IntraEpochBlocksOutOfBounds {
            initial_intra_epoch_blocks,
            epoch_blocks,
        });
    }
    let elapsed_consistent = if initial_intra_epoch_blocks == 0 {
        initial_epoch_elapsed_seconds == 0.0
    } else {
        initial_epoch_elapsed_seconds > 0.0
    };
    if !elapsed_consistent {
        return Err(ScenarioError::EpochBoundaryElapsedMismatch {
            initial_intra_epoch_blocks,
            initial_epoch_elapsed_seconds,
        });
    }

    let derived_initial_equilibrium_hashrate_ehs = (initial_difficulty
        * HASHES_PER_UNIT_DIFFICULTY)
        / (target_block_seconds * HASHES_PER_EXAHASH);
    if !derived_initial_equilibrium_hashrate_ehs.is_finite()
        || derived_initial_equilibrium_hashrate_ehs <= 0.0
    {
        return Err(ScenarioError::ProtocolSchedule(
            ConfigError::ArithmeticOverflow,
        ));
    }
    let rel_diff = (initial_equilibrium_hashrate_ehs - derived_initial_equilibrium_hashrate_ehs)
        .abs()
        / derived_initial_equilibrium_hashrate_ehs;
    if !rel_diff.is_finite() || rel_diff > equilibrium_hashrate_rel_tol {
        return Err(ScenarioError::EquilibriumHashrateMismatch {
            declared_ehs: initial_equilibrium_hashrate_ehs,
            derived_ehs: derived_initial_equilibrium_hashrate_ehs,
            rel_diff,
            max_rel_tol: equilibrium_hashrate_rel_tol,
        });
    }

    Ok(Engine1DaaConfig {
        target_block_seconds,
        epoch_blocks,
        min_downward_retarget_factor,
        max_upward_retarget_factor,
        minimum_difficulty_floor,
        initial_difficulty,
        initial_equilibrium_hashrate_ehs,
        derived_initial_equilibrium_hashrate_ehs,
        equilibrium_hashrate_rel_tol,
        initial_intra_epoch_blocks,
        initial_epoch_elapsed_seconds,
        block_subsidy_btc,
        confirmation_depth_blocks,
        attacker_margin_epsilon,
    })
}

fn decode_engine3(
    obj: &BTreeMap<String, WireJsonValue>,
) -> Result<(Engine3PoolGovernanceConfig, BTreeSet<String>), ScenarioError> {
    let ctx = "engine3_pool_governance";
    let censorship_horizon_blocks = req_u32(obj, "censorship_horizon_blocks", ctx)?;
    let nominal_share_sum_tol = req_f64(obj, "nominal_share_sum_tol", ctx)?;

    let sf_obj = req_obj(obj, "soft_fork_signaling", ctx)?;
    let sf_ctx = "engine3_pool_governance.soft_fork_signaling";
    let activation_threshold = req_f64(sf_obj, "activation_threshold", sf_ctx)?;
    let signaling_window_blocks = req_u32(sf_obj, "signaling_window_blocks", sf_ctx)?;
    let initial_signaled_blocks_in_window =
        req_u32(sf_obj, "initial_signaled_blocks_in_window", sf_ctx)?;
    if initial_signaled_blocks_in_window > signaling_window_blocks {
        return Err(ScenarioError::InitialSignaledBlocksExceedWindow {
            initial_signaled: initial_signaled_blocks_in_window,
            window_blocks: signaling_window_blocks,
        });
    }
    let inscription_fee_loss_fraction = req_f64(sf_obj, "inscription_fee_loss_fraction", sf_ctx)?;
    let miner_switching_penalty_btc_per_block =
        req_f64(sf_obj, "miner_switching_penalty_btc_per_block", sf_ctx)?;

    let pools_arr = req_arr(obj, "pools", ctx)?;
    let mut seen_pool_ids = BTreeSet::new();
    let mut raw_pools = Vec::with_capacity(pools_arr.len());
    let mut raw_nominal_sum = 0.0_f64;
    for (idx, item) in pools_arr.iter().enumerate() {
        let p_ctx = format!("engine3_pool_governance.pools[{idx}]");
        let p_obj = as_obj(item, &p_ctx)?;
        let pool_id = String::from(req_str(p_obj, "pool_id", &p_ctx)?);
        if !seen_pool_ids.insert(pool_id.clone()) {
            return Err(ScenarioError::DuplicateIdentifier {
                collection: "engine3_pool_governance.pools",
                id: pool_id,
            });
        }
        let raw_share = req_f64(p_obj, "nominal_share", &p_ctx)?;
        raw_nominal_sum += raw_share;
        let beneficial_entity_id = String::from(req_str(p_obj, "beneficial_entity_id", &p_ctx)?);
        let is_residual_bucket = req_bool(p_obj, "is_residual_bucket", &p_ctx)?;
        let stratum_v2_job_negotiation_share =
            req_f64(p_obj, "stratum_v2_job_negotiation_share", &p_ctx)?;
        let pre_activation_filters_inscriptions =
            req_bool(p_obj, "pre_activation_filters_inscriptions", &p_ctx)?;
        let ideological_utility_btc_per_block =
            req_f64(p_obj, "ideological_utility_btc_per_block", &p_ctx)?;
        raw_pools.push(MiningPoolConfig {
            pool_id,
            nominal_share: raw_share,
            beneficial_entity_id,
            is_residual_bucket,
            stratum_v2_job_negotiation_share,
            pre_activation_filters_inscriptions,
            ideological_utility_btc_per_block,
        });
    }

    if !raw_nominal_sum.is_finite()
        || raw_nominal_sum <= 0.0
        || (raw_nominal_sum - 1.0).abs() > nominal_share_sum_tol
    {
        return Err(ScenarioError::NominalShareSumOutOfTolerance {
            raw_sum: raw_nominal_sum,
            tolerance: nominal_share_sum_tol,
        });
    }
    // Canonical loader normalization (`CONCEPT.md` §2.6): \bar{s}_p = \bar{s}^{raw}_p / \sum_q \bar{s}^{raw}_q.
    for pool in &mut raw_pools {
        pool.nominal_share /= raw_nominal_sum;
    }

    Ok((
        Engine3PoolGovernanceConfig {
            censorship_horizon_blocks,
            nominal_share_sum_tol,
            soft_fork_signaling: SoftForkSignalingConfig {
                activation_threshold,
                signaling_window_blocks,
                initial_signaled_blocks_in_window,
                inscription_fee_loss_fraction,
                miner_switching_penalty_btc_per_block,
            },
            pools: raw_pools,
            initial_routed_pool_shares: BTreeMap::new(),
        },
        seen_pool_ids,
    ))
}

fn decode_engine2(
    obj: &BTreeMap<String, WireJsonValue>,
    pool_ids: &BTreeSet<String>,
) -> Result<Engine2MinersConfig, ScenarioError> {
    let ctx = "engine2_miners";
    let pool_routing_row_sum_tol = req_f64(obj, "pool_routing_row_sum_tol", ctx)?;
    let cohorts_arr = req_arr(obj, "cohorts", ctx)?;

    let mut seen_cohorts = BTreeSet::new();
    let mut cohorts = Vec::with_capacity(cohorts_arr.len());
    let mut total_active_ehs = 0.0_f64;

    for (idx, item) in cohorts_arr.iter().enumerate() {
        let c_ctx = format!("engine2_miners.cohorts[{idx}]");
        let c_obj = as_obj(item, &c_ctx)?;
        let cohort_id = String::from(req_str(c_obj, "cohort_id", &c_ctx)?);
        if !seen_cohorts.insert(cohort_id.clone()) {
            return Err(ScenarioError::DuplicateIdentifier {
                collection: "engine2_miners.cohorts",
                id: cohort_id,
            });
        }
        let template_entity_id = String::from(req_str(c_obj, "template_entity_id", &c_ctx)?);
        let is_dispersed_fleet_bucket = req_bool(c_obj, "is_dispersed_fleet_bucket", &c_ctx)?;
        let installed_hashrate_ehs = req_f64(c_obj, "installed_hashrate_ehs", &c_ctx)?;
        let initial_active_fraction = req_f64(c_obj, "initial_active_fraction", &c_ctx)?;
        let efficiency_j_per_th = req_f64(c_obj, "efficiency_j_per_th", &c_ctx)?;
        let curtailment_payoff_mode = match req_str(c_obj, "curtailment_payoff_mode", &c_ctx)? {
            "avoided_tariff_only" => CurtailmentPayoffMode::AvoidedTariffOnly,
            "additive_credit" => CurtailmentPayoffMode::AdditiveCredit,
            "strike_replacement" => CurtailmentPayoffMode::StrikeReplacement,
            other => {
                return Err(ScenarioError::SchemaViolation {
                    pointer: format!("/engine2_miners/cohorts/{idx}/curtailment_payoff_mode"),
                    detail: format!("unrecognized curtailment_payoff_mode `{other}`"),
                });
            }
        };
        let power_tariff_usd_per_mwh = req_f64(c_obj, "power_tariff_usd_per_mwh", &c_ctx)?;
        let curtailment_credit_usd_per_mwh =
            req_f64(c_obj, "curtailment_credit_usd_per_mwh", &c_ctx)?;
        let credit_ok = match curtailment_payoff_mode {
            CurtailmentPayoffMode::AvoidedTariffOnly => curtailment_credit_usd_per_mwh == 0.0,
            CurtailmentPayoffMode::AdditiveCredit | CurtailmentPayoffMode::StrikeReplacement => {
                curtailment_credit_usd_per_mwh > 0.0
            }
        };
        if !credit_ok {
            return Err(ScenarioError::CurtailmentPayoffCreditMismatch {
                cohort_id,
                mode: curtailment_payoff_mode,
                credit_usd_per_mwh: curtailment_credit_usd_per_mwh,
            });
        }

        let power_tariff_half_width_usd_per_mwh =
            optional_number(c_obj, "power_tariff_half_width_usd_per_mwh", &c_ctx, 0.0)?;
        if !(0.0..power_tariff_usd_per_mwh).contains(&power_tariff_half_width_usd_per_mwh)
            || (curtailment_payoff_mode == CurtailmentPayoffMode::StrikeReplacement
                && power_tariff_half_width_usd_per_mwh >= curtailment_credit_usd_per_mwh)
        {
            return Err(ScenarioError::SchemaViolation {
                pointer: format!(
                    "/engine2_miners/cohorts/{idx}/power_tariff_half_width_usd_per_mwh"
                ),
                detail: String::from(
                    "half-width must be nonnegative and below tariff and dispatch cutoff",
                ),
            });
        }
        let restart_hysteresis_usd_per_mwh =
            req_f64(c_obj, "restart_hysteresis_usd_per_mwh", &c_ctx)?;
        let operating_btc_liquidation_fraction =
            req_f64(c_obj, "operating_btc_liquidation_fraction", &c_ctx)?;
        let fixed_opex_usd_per_day = req_f64(c_obj, "fixed_opex_usd_per_day", &c_ctx)?;
        let debt_service_usd_per_day = req_f64(c_obj, "debt_service_usd_per_day", &c_ctx)?;
        let min_cash_covenant_usd = req_f64(c_obj, "min_cash_covenant_usd", &c_ctx)?;
        let initial_cash_usd = req_f64(c_obj, "initial_cash_usd", &c_ctx)?;
        let initial_btc_treasury = req_f64(c_obj, "initial_btc_treasury", &c_ctx)?;
        let initial_revolver_debt_usd = req_f64(c_obj, "initial_revolver_debt_usd", &c_ctx)?;
        let max_revolver_debt_usd = req_f64(c_obj, "max_revolver_debt_usd", &c_ctx)?;
        if initial_revolver_debt_usd > max_revolver_debt_usd {
            return Err(ScenarioError::RevolverDebtExceedsFacility {
                cohort_id,
                initial_usd: initial_revolver_debt_usd,
                max_usd: max_revolver_debt_usd,
            });
        }
        let ai_hpc_revenue_usd_per_day = req_f64(c_obj, "ai_hpc_revenue_usd_per_day", &c_ctx)?;
        let ai_counterparty_factor_threshold =
            req_f64(c_obj, "ai_counterparty_factor_threshold", &c_ctx)?;
        let ai_counterparty_haircut = req_f64(c_obj, "ai_counterparty_haircut", &c_ctx)?;
        let equity_beta_btc = req_f64(c_obj, "equity_beta_btc", &c_ctx)?;
        let equity_beta_ai = req_f64(c_obj, "equity_beta_ai", &c_ctx)?;
        let refinancing_max_equity_drawdown =
            req_f64(c_obj, "refinancing_max_equity_drawdown", &c_ctx)?;

        let routing_obj = req_obj(c_obj, "pool_routing_weights", &c_ctx)?;
        for key in routing_obj.keys() {
            if !pool_ids.contains(key) {
                return Err(ScenarioError::PoolRoutingKeyMismatch {
                    cohort_id,
                    detail: format!(
                        "unknown pool_id `{key}` not declared in engine3_pool_governance.pools"
                    ),
                });
            }
        }
        for expected_pool in pool_ids {
            if !routing_obj.contains_key(expected_pool) {
                return Err(ScenarioError::PoolRoutingKeyMismatch {
                    cohort_id,
                    detail: format!("missing routing weight for pool_id `{expected_pool}`"),
                });
            }
        }
        let mut raw_row = BTreeMap::new();
        let mut row_sum = 0.0_f64;
        for (pid, w_val) in routing_obj {
            let w = w_val
                .as_f64_finite()
                .map_err(|source| ScenarioError::WireJson {
                    context: format!("{c_ctx}.pool_routing_weights.{pid}"),
                    source,
                })?;
            row_sum += w;
            raw_row.insert(pid.clone(), w);
        }
        if !row_sum.is_finite()
            || row_sum <= 0.0
            || (row_sum - 1.0).abs() > pool_routing_row_sum_tol
        {
            return Err(ScenarioError::PoolRoutingRowSumOutOfTolerance {
                cohort_id,
                raw_sum: row_sum,
                tolerance: pool_routing_row_sum_tol,
            });
        }
        // Canonical loader normalization (`CONCEPT.md` §2.6): W_{i,p} = W^{raw}_{i,p} / \sum_q W^{raw}_{i,q}.
        for w in raw_row.values_mut() {
            *w /= row_sum;
        }

        let cohort = MinerCohortConfig {
            cohort_id,
            template_entity_id,
            is_dispersed_fleet_bucket,
            installed_hashrate_ehs,
            initial_active_fraction,
            efficiency_j_per_th,
            curtailment_payoff_mode,
            power_tariff_usd_per_mwh,
            power_tariff_half_width_usd_per_mwh,
            curtailment_credit_usd_per_mwh,
            restart_hysteresis_usd_per_mwh,
            operating_btc_liquidation_fraction,
            fixed_opex_usd_per_day,
            debt_service_usd_per_day,
            min_cash_covenant_usd,
            initial_cash_usd,
            initial_btc_treasury,
            initial_revolver_debt_usd,
            max_revolver_debt_usd,
            ai_hpc_revenue_usd_per_day,
            ai_counterparty_factor_threshold,
            ai_counterparty_haircut,
            equity_beta_btc,
            equity_beta_ai,
            refinancing_max_equity_drawdown,
            pool_routing_weights: raw_row,
        };
        total_active_ehs += cohort.initial_active_hashrate_ehs();
        cohorts.push(cohort);
    }

    if !total_active_ehs.is_finite() || total_active_ehs <= 0.0 {
        return Err(ScenarioError::NonPositiveInitialFleetHashrate { total_active_ehs });
    }

    Ok(Engine2MinersConfig {
        pool_routing_row_sum_tol,
        cohorts,
        initial_active_fleet_hashrate_ehs: total_active_ehs,
    })
}

fn decode_engine4(
    obj: &BTreeMap<String, WireJsonValue>,
) -> Result<Engine4FeeThermostatConfig, ScenarioError> {
    let ctx = "engine4_fee_thermostat";
    let block_weight_limit_wu = req_u64(obj, "block_weight_limit_wu", ctx)?;
    let reserved_header_coinbase_wu = req_u64(obj, "reserved_header_coinbase_wu", ctx)?;
    if reserved_header_coinbase_wu >= block_weight_limit_wu {
        return Err(ScenarioError::NonPositiveEffectiveBlockWeight {
            block_weight_limit_wu,
            reserved_header_coinbase_wu,
        });
    }
    let effective_block_weight_wu = block_weight_limit_wu - reserved_header_coinbase_wu;

    let mempool_eviction_limit_wu = req_u64(obj, "mempool_eviction_limit_wu", ctx)?;
    if mempool_eviction_limit_wu < block_weight_limit_wu {
        return Err(ScenarioError::EvictionLimitBelowBlockWeight {
            mempool_eviction_limit_wu,
            block_weight_limit_wu,
        });
    }

    let min_relay_fee_sat_per_vb = req_f64(obj, "min_relay_fee_sat_per_vb", ctx)?;
    let reference_fee_sat_per_vb = req_f64(obj, "reference_fee_sat_per_vb", ctx)?;
    let initial_clearing_fee_sat_per_vb = req_f64(obj, "initial_clearing_fee_sat_per_vb", ctx)?;
    if initial_clearing_fee_sat_per_vb < min_relay_fee_sat_per_vb {
        return Err(ScenarioError::ClearingFeeBelowMinRelay {
            initial_clearing_fee_sat_per_vb,
            min_relay_fee_sat_per_vb,
        });
    }

    let monetary_priority_fee_premium = req_f64(obj, "monetary_priority_fee_premium", ctx)?;
    let congestion_exponent_kappa = req_f64(obj, "congestion_exponent_kappa", ctx)?;
    let monetary_tx_weight_wu = req_u64(obj, "monetary_tx_weight_wu", ctx)?;
    if monetary_tx_weight_wu > effective_block_weight_wu {
        return Err(ScenarioError::TransactionWeightExceedsEffectiveBlock {
            field: "monetary_tx_weight_wu",
            tx_weight_wu: monetary_tx_weight_wu,
            effective_block_weight_wu,
        });
    }
    let inscription_tx_weight_wu = req_u64(obj, "inscription_tx_weight_wu", ctx)?;
    if inscription_tx_weight_wu > effective_block_weight_wu {
        return Err(ScenarioError::TransactionWeightExceedsEffectiveBlock {
            field: "inscription_tx_weight_wu",
            tx_weight_wu: inscription_tx_weight_wu,
            effective_block_weight_wu,
        });
    }

    let initial_monetary_backlog_wu = req_f64(obj, "initial_monetary_backlog_wu", ctx)?;
    let initial_inscription_backlog_wu = req_f64(obj, "initial_inscription_backlog_wu", ctx)?;
    let fee_ema_smoothing_alpha = req_f64(obj, "fee_ema_smoothing_alpha", ctx)?;
    let initial_expected_total_fee_btc_per_block =
        req_f64(obj, "initial_expected_total_fee_btc_per_block", ctx)?;
    let initial_expected_inscription_fee_btc_per_block =
        req_f64(obj, "initial_expected_inscription_fee_btc_per_block", ctx)?;
    if initial_expected_inscription_fee_btc_per_block > initial_expected_total_fee_btc_per_block {
        return Err(ScenarioError::InscriptionFeeExceedsTotalFee {
            initial_inscription_fee_btc: initial_expected_inscription_fee_btc_per_block,
            initial_total_fee_btc: initial_expected_total_fee_btc_per_block,
        });
    }

    let base_monetary_arrival_tx_per_sec = req_f64(obj, "base_monetary_arrival_tx_per_sec", ctx)?;
    let base_inscription_arrival_tx_per_sec =
        req_f64(obj, "base_inscription_arrival_tx_per_sec", ctx)?;
    let monetary_fee_elasticity = req_f64(obj, "monetary_fee_elasticity", ctx)?;
    let inscription_fee_elasticity = req_f64(obj, "inscription_fee_elasticity", ctx)?;
    if monetary_fee_elasticity <= 0.0 || inscription_fee_elasticity <= monetary_fee_elasticity {
        return Err(ScenarioError::InvalidFeeElasticityOrdering {
            monetary_fee_elasticity,
            inscription_fee_elasticity,
        });
    }

    Ok(Engine4FeeThermostatConfig {
        block_weight_limit_wu,
        reserved_header_coinbase_wu,
        effective_block_weight_wu,
        mempool_eviction_limit_wu,
        min_relay_fee_sat_per_vb,
        reference_fee_sat_per_vb,
        initial_clearing_fee_sat_per_vb,
        monetary_priority_fee_premium,
        congestion_exponent_kappa,
        monetary_tx_weight_wu,
        inscription_tx_weight_wu,
        initial_monetary_backlog_wu,
        initial_inscription_backlog_wu,
        fee_ema_smoothing_alpha,
        initial_expected_total_fee_btc_per_block,
        initial_expected_inscription_fee_btc_per_block,
        base_monetary_arrival_tx_per_sec,
        base_inscription_arrival_tx_per_sec,
        monetary_fee_elasticity,
        inscription_fee_elasticity,
    })
}

fn decode_engine5(
    obj: &BTreeMap<String, WireJsonValue>,
) -> Result<Engine5LiquidityCascadeConfig, ScenarioError> {
    let ctx = "engine5_liquidity_cascade";
    let initial_btc_price_usd = req_f64(obj, "initial_btc_price_usd", ctx)?;
    let min_log_price_clamp = req_f64(obj, "min_log_price_clamp", ctx)?;
    let max_log_price_clamp = req_f64(obj, "max_log_price_clamp", ctx)?;
    let ln_p0 = libm::log(initial_btc_price_usd);
    if !ln_p0.is_finite() || ln_p0 <= min_log_price_clamp || ln_p0 >= max_log_price_clamp {
        return Err(ScenarioError::InitialLogPriceOutsideClamps {
            ln_initial_price: ln_p0,
            min_log_price_clamp,
            max_log_price_clamp,
        });
    }

    let min_denominator_btc = req_f64(obj, "min_denominator_btc", ctx)?;
    let min_denominator_usd = req_f64(obj, "min_denominator_usd", ctx)?;
    let normal_daily_adv_usd = req_f64(obj, "normal_daily_adv_usd", ctx)?;
    let realized_vol_window_days = req_f64(obj, "realized_vol_window_days", ctx)?;
    let depth_floor_fraction = req_f64(obj, "depth_floor_fraction", ctx)?;
    let volatility_depth_decay_alpha = req_f64(obj, "volatility_depth_decay_alpha", ctx)?;
    let velocity_depth_decay_beta = req_f64(obj, "velocity_depth_decay_beta", ctx)?;
    let permanent_impact_gamma = req_f64(obj, "permanent_impact_gamma", ctx)?;
    let temporary_impact_eta = req_f64(obj, "temporary_impact_eta", ctx)?;
    let temporary_impact_exponent_nu = req_f64(obj, "temporary_impact_exponent_nu", ctx)?;
    let temporary_reversion_rate_per_day = req_f64(obj, "temporary_reversion_rate_per_day", ctx)?;
    let initial_temporary_dislocation = req_f64(obj, "initial_temporary_dislocation", ctx)?;
    let otc_max_inventory_btc = req_f64(obj, "otc_max_inventory_btc", ctx)?;
    let otc_initial_inventory_used_btc = req_f64(obj, "otc_initial_inventory_used_btc", ctx)?;
    if otc_initial_inventory_used_btc > otc_max_inventory_btc {
        return Err(ScenarioError::OtcInitialInventoryExceedsMax {
            initial_used_btc: otc_initial_inventory_used_btc,
            max_inventory_btc: otc_max_inventory_btc,
        });
    }
    let otc_eligible_flow_fraction = req_f64(obj, "otc_eligible_flow_fraction", ctx)?;
    let otc_replenishment_btc_per_day = req_f64(obj, "otc_replenishment_btc_per_day", ctx)?;
    let etf_initial_aum_btc = req_f64(obj, "etf_initial_aum_btc", ctx)?;
    let etf_momentum_window_days = req_f64(obj, "etf_momentum_window_days", ctx)?;
    let etf_outflow_return_sensitivity = req_f64(obj, "etf_outflow_return_sensitivity", ctx)?;
    let etf_inflow_return_sensitivity =
        optional_number(obj, "etf_inflow_return_sensitivity", ctx, 0.0)?;
    let etf_max_aum_btc = optional_number(obj, "etf_max_aum_btc", ctx, etf_initial_aum_btc)?;
    if etf_max_aum_btc < etf_initial_aum_btc {
        return Err(ScenarioError::SchemaViolation {
            pointer: String::from("/engine5_liquidity_cascade/etf_max_aum_btc"),
            detail: String::from("ETF capacity cannot be below initial custody"),
        });
    }
    let etf_proportional_outflow_mode = obj.contains_key("etf_proportional_outflow_mode")
        && req_bool(obj, "etf_proportional_outflow_mode", ctx)?;
    let basis_initial_stock_btc = req_f64(obj, "basis_initial_stock_btc", ctx)?;
    let initial_futures_basis_annual_pct = req_f64(obj, "initial_futures_basis_annual_pct", ctx)?;
    let equilibrium_futures_basis_annual_pct =
        req_f64(obj, "equilibrium_futures_basis_annual_pct", ctx)?;
    let basis_reversion_rate_per_day = req_f64(obj, "basis_reversion_rate_per_day", ctx)?;
    let basis_return_sensitivity_pct = req_f64(obj, "basis_return_sensitivity_pct", ctx)?;
    let basis_hurdle_annual_pct = req_f64(obj, "basis_hurdle_annual_pct", ctx)?;
    let basis_unwind_btc_per_annual_pct = req_f64(obj, "basis_unwind_btc_per_annual_pct", ctx)?;
    let narrative_shock_intensity_per_year =
        req_f64(obj, "narrative_shock_intensity_per_year", ctx)?;
    let narrative_shock_liquidation_btc = req_f64(obj, "narrative_shock_liquidation_btc", ctx)?;
    let derivatives_open_interest_btc = req_f64(obj, "derivatives_open_interest_btc", ctx)?;
    let derivatives_cascade_drawdown_trigger =
        req_f64(obj, "derivatives_cascade_drawdown_trigger", ctx)?;
    let maintenance_margin_band = req_f64(obj, "maintenance_margin_band", ctx)?;
    let derivatives_oi_replenishment_rate_per_day =
        req_f64(obj, "derivatives_oi_replenishment_rate_per_day", ctx)?;

    let treasuries_arr = req_arr(obj, "corporate_treasuries", ctx)?;
    let mut seen_entities = BTreeSet::new();
    let mut corporate_treasuries = Vec::with_capacity(treasuries_arr.len());
    for (idx, item) in treasuries_arr.iter().enumerate() {
        let t_ctx = format!("engine5_liquidity_cascade.corporate_treasuries[{idx}]");
        let t_obj = as_obj(item, &t_ctx)?;
        let entity_id = String::from(req_str(t_obj, "entity_id", &t_ctx)?);
        if !seen_entities.insert(entity_id.clone()) {
            return Err(ScenarioError::DuplicateIdentifier {
                collection: "engine5_liquidity_cascade.corporate_treasuries",
                id: entity_id,
            });
        }
        corporate_treasuries.push(CorporateTreasuryConfig {
            entity_id,
            btc_holdings: req_f64(t_obj, "btc_holdings", &t_ctx)?,
            cost_basis_usd_per_btc: req_f64(t_obj, "cost_basis_usd_per_btc", &t_ctx)?,
            convertible_debt_usd: req_f64(t_obj, "convertible_debt_usd", &t_ctx)?,
            secured_debt_usd: req_f64(t_obj, "secured_debt_usd", &t_ctx)?,
            initial_corporate_cash_usd: req_f64(t_obj, "initial_corporate_cash_usd", &t_ctx)?,
            initial_mnav_multiple: req_f64(t_obj, "initial_mnav_multiple", &t_ctx)?,
            equity_btc_leverage_beta: req_f64(t_obj, "equity_btc_leverage_beta", &t_ctx)?,
            index_exclusion_equity_outflow_usd: req_f64(
                t_obj,
                "index_exclusion_equity_outflow_usd",
                &t_ctx,
            )?,
            index_exclusion_start_day: req_f64(t_obj, "index_exclusion_start_day", &t_ctx)?,
            index_exclusion_window_days: req_f64(t_obj, "index_exclusion_window_days", &t_ctx)?,
            index_outflow_equity_impact: req_f64(t_obj, "index_outflow_equity_impact", &t_ctx)?,
            covenant_mnav_threshold: req_f64(t_obj, "covenant_mnav_threshold", &t_ctx)?,
            liquidation_ltv_threshold: req_f64(t_obj, "liquidation_ltv_threshold", &t_ctx)?,
            secured_ltv_liquidation_threshold: req_f64(
                t_obj,
                "secured_ltv_liquidation_threshold",
                &t_ctx,
            )?,
            forced_sale_rate_per_day: req_f64(t_obj, "forced_sale_rate_per_day", &t_ctx)?,
        });
    }

    Ok(Engine5LiquidityCascadeConfig {
        initial_btc_price_usd,
        min_log_price_clamp,
        max_log_price_clamp,
        min_denominator_btc,
        min_denominator_usd,
        normal_daily_adv_usd,
        realized_vol_window_days,
        depth_floor_fraction,
        volatility_depth_decay_alpha,
        velocity_depth_decay_beta,
        permanent_impact_gamma,
        temporary_impact_eta,
        temporary_impact_exponent_nu,
        temporary_reversion_rate_per_day,
        initial_temporary_dislocation,
        otc_max_inventory_btc,
        otc_initial_inventory_used_btc,
        otc_eligible_flow_fraction,
        otc_replenishment_btc_per_day,
        etf_initial_aum_btc,
        etf_momentum_window_days,
        etf_outflow_return_sensitivity,
        etf_inflow_return_sensitivity,
        etf_max_aum_btc,
        etf_proportional_outflow_mode,
        basis_initial_stock_btc,
        initial_futures_basis_annual_pct,
        equilibrium_futures_basis_annual_pct,
        basis_reversion_rate_per_day,
        basis_return_sensitivity_pct,
        basis_hurdle_annual_pct,
        basis_unwind_btc_per_annual_pct,
        narrative_shock_intensity_per_year,
        narrative_shock_liquidation_btc,
        derivatives_open_interest_btc,
        derivatives_cascade_drawdown_trigger,
        maintenance_margin_band,
        derivatives_oi_replenishment_rate_per_day,
        corporate_treasuries,
    })
}

/// Collect the coordinates affecting each runtime constraint, including all earlier
/// coordinates on which an increment depends. Group and bit order determine diagnostics.
fn sobol_constraint_groups(
    config: &ScenarioConfig,
    chain_root: &[usize],
) -> Vec<(&'static str, BTreeSet<usize>)> {
    let dims = &config.simulation.sobol_dimensions;
    let dependencies = |matches_pointer: &dyn Fn(&str) -> bool| -> BTreeSet<usize> {
        dims.iter()
            .enumerate()
            .filter(|(_, dim)| matches_pointer(&dim.target_pointer))
            .flat_map(|(m, _)| chain_root[m]..=m)
            .collect()
    };
    let mut groups = Vec::new();
    for (m, &root) in chain_root.iter().enumerate() {
        if root != m {
            groups.push(("sobol_increment_chain", (root..=m).collect()));
        }
    }
    groups.push((
        "simulation_and_exogenous",
        dependencies(&|ptr| {
            matches!(
                ptr,
                "/simulation/horizon_days"
                    | "/simulation/time_step_hours"
                    | "/exogenous_factors/jump_mean_log_btc"
                    | "/exogenous_factors/jump_std_log_btc"
                    | "/exogenous_factors/ai_cojump_beta"
                    | "/exogenous_factors/jump_intensity_per_year"
                    | "/exogenous_factors/posterior_jump_tail_mass_tol"
            )
        }),
    ));
    groups.push((
        "engine1_daa",
        dependencies(&|ptr| ptr.starts_with("/engine1_daa/")),
    ));
    for i in 0..config.engine2_miners.cohorts.len() {
        let prefix = format!("/engine2_miners/cohorts/{i}/");
        groups.push((
            "engine2_cohort_balance_sheet",
            dependencies(&|ptr| {
                ptr.strip_prefix(&prefix)
                    .is_some_and(|field| !field.starts_with("pool_routing_weights/"))
            }),
        ));
    }
    groups.push((
        "fleet_routing_and_pool_shares",
        dependencies(&|ptr| {
            matches!(
                ptr.split('/').collect::<Vec<_>>().as_slice(),
                ["", "engine3_pool_governance", "nominal_share_sum_tol"]
                    | ["", "engine3_pool_governance", "pools", _, "nominal_share"]
                    | ["", "engine2_miners", "pool_routing_row_sum_tol"]
                    | [
                        "",
                        "engine2_miners",
                        "cohorts",
                        _,
                        "installed_hashrate_ehs" | "initial_active_fraction"
                    ]
                    | [
                        "",
                        "engine2_miners",
                        "cohorts",
                        _,
                        "pool_routing_weights",
                        _
                    ]
            )
        }),
    ));
    groups.push((
        "engine4_fee_thermostat",
        dependencies(&|ptr| ptr.starts_with("/engine4_fee_thermostat/")),
    ));
    let mut liquidity = dependencies(&|ptr| ptr.starts_with("/engine5_liquidity_cascade/"));
    if !liquidity.is_empty() {
        liquidity.extend(dependencies(&|ptr| {
            matches!(
                ptr,
                "/simulation/time_step_hours" | "/exogenous_factors/btc_vol_annual"
            )
        }));
        groups.push(("engine5_liquidity_cascade", liquidity));
    }
    groups
}

/// Check global and single-chain extrema, every vertex of each coupled constraint, and
/// outward-rounded interval branch-and-bound across nonlinear coupled fleet-routing images
/// (`CONCEPT.md` §3.2, `SCENARIO-CONTRACT.md` §2.1).
fn validate_sobol_image_extrema(
    config: &ScenarioConfig,
    schema: &ScenarioSchemaContract,
) -> Result<(), ScenarioError> {
    visit_sobol_image_extrema(config, |label, coords| {
        config
            .transform_sobol_point(coords, schema)
            .map(|_| ())
            .map_err(|err| ScenarioError::InvalidSobolTransformedImage {
                unit_point_label: label,
                cause: Box::new(err),
            })
    })?;
    certify_fleet_routing_continuum(config, schema)
}

fn sobol_chain_roots(dims: &[SobolDimensionConfig]) -> Vec<usize> {
    let mut chain_root = vec![0_usize; dims.len()];
    for m in 1..dims.len() {
        if dims[m].transform_kind == SobolTransformKind::PositiveIncrementAbovePrevious {
            chain_root[m] = chain_root[m - 1];
        } else {
            chain_root[m] = m;
        }
    }
    chain_root
}

#[derive(Clone, Copy)]
enum LeafSource {
    Fixed(f64),
    Sobol(usize),
}

/// Certifies step-0 fleet-routed pool share parity across the entire continuous unit hypercube
/// $[0, 1]^k$ of coupled `fleet_routing_and_pool_shares` Sobol coordinates via outward-rounded
/// IEEE-754 interval enclosures and exact $(C - 1)$-prefix fractional extrema.
fn certify_fleet_routing_continuum(
    config: &ScenarioConfig,
    schema: &ScenarioSchemaContract,
) -> Result<(), ScenarioError> {
    let dims = &config.simulation.sobol_dimensions;
    let d = dims.len();
    let chain_root = sobol_chain_roots(dims);
    let active_dims: Vec<usize> = sobol_constraint_groups(config, &chain_root)
        .into_iter()
        .find(|(name, _)| *name == "fleet_routing_and_pool_shares")
        .map(|(_, set)| set.into_iter().collect())
        .unwrap_or_default();
    let k = active_dims.len();
    if active_dims.is_empty() {
        return Ok(());
    }

    let ptr_to_dim: BTreeMap<&str, usize> = dims
        .iter()
        .enumerate()
        .map(|(idx, dim)| (dim.target_pointer.as_str(), idx))
        .collect();
    let source_for = |ptr: &str, raw_val: f64| -> LeafSource {
        ptr_to_dim
            .get(ptr)
            .copied()
            .map_or(LeafSource::Fixed(raw_val), LeafSource::Sobol)
    };

    let root = as_obj(&config.wire_backing, "scenario")?;
    let g_obj = req_obj(root, "engine3_pool_governance", "scenario")?;
    let m_obj = req_obj(root, "engine2_miners", "scenario")?;
    let nom_tol_src = source_for(
        "/engine3_pool_governance/nominal_share_sum_tol",
        req_f64(g_obj, "nominal_share_sum_tol", "engine3_pool_governance")?,
    );
    let row_tol_src = source_for(
        "/engine2_miners/pool_routing_row_sum_tol",
        req_f64(m_obj, "pool_routing_row_sum_tol", "engine2_miners")?,
    );

    let pools_arr = req_arr(g_obj, "pools", "engine3_pool_governance")?;
    let num_pools = pools_arr.len();
    let mut pool_nom_srcs = Vec::with_capacity(num_pools);
    for (p_idx, p_val) in pools_arr.iter().enumerate() {
        let p_obj = as_obj(p_val, "engine3_pool_governance.pools")?;
        let raw_nom = req_f64(p_obj, "nominal_share", "engine3_pool_governance.pools")?;
        let ptr = format!("/engine3_pool_governance/pools/{p_idx}/nominal_share");
        pool_nom_srcs.push(source_for(&ptr, raw_nom));
    }

    let cohorts_arr = req_arr(m_obj, "cohorts", "engine2_miners")?;
    let num_cohorts = cohorts_arr.len();
    let mut cohort_inst_srcs = Vec::with_capacity(num_cohorts);
    let mut cohort_act_srcs = Vec::with_capacity(num_cohorts);
    let mut cohort_weight_srcs = Vec::with_capacity(num_cohorts);
    for (c_idx, c_val) in cohorts_arr.iter().enumerate() {
        let c_obj = as_obj(c_val, "engine2_miners.cohorts")?;
        let inst_ptr = format!("/engine2_miners/cohorts/{c_idx}/installed_hashrate_ehs");
        cohort_inst_srcs.push(source_for(
            &inst_ptr,
            req_f64(c_obj, "installed_hashrate_ehs", "engine2_miners.cohorts")?,
        ));
        let act_ptr = format!("/engine2_miners/cohorts/{c_idx}/initial_active_fraction");
        cohort_act_srcs.push(source_for(
            &act_ptr,
            req_f64(c_obj, "initial_active_fraction", "engine2_miners.cohorts")?,
        ));
        let w_obj = req_obj(c_obj, "pool_routing_weights", "engine2_miners.cohorts")?;
        let mut row = Vec::with_capacity(num_pools);
        for pool in &config.engine3_pool_governance.pools {
            let w_ptr = format!(
                "/engine2_miners/cohorts/{c_idx}/pool_routing_weights/{}",
                pool.pool_id
            );
            row.push(source_for(
                &w_ptr,
                req_f64(w_obj, &pool.pool_id, "pool_routing_weights")?,
            ));
        }
        cohort_weight_srcs.push(row);
    }

    let simplex_enclosure = |xs: &[(f64, f64)]| -> Vec<(f64, f64)> {
        let mut out = Vec::with_capacity(xs.len());
        for (p, &(xp_lo, xp_hi)) in xs.iter().enumerate() {
            let mut rest_lo = 0.0_f64;
            let mut rest_hi = 0.0_f64;
            for (q, &(xq_lo, xq_hi)) in xs.iter().enumerate() {
                if q != p {
                    rest_lo = (rest_lo + xq_lo).next_down().max(0.0);
                    rest_hi = (rest_hi + xq_hi).next_up();
                }
            }
            let lo = (xp_lo / (xp_lo + rest_hi).next_up().max(f64::MIN_POSITIVE))
                .next_down()
                .max(0.0);
            let hi = (xp_hi / (xp_hi + rest_lo).next_down().max(f64::MIN_POSITIVE))
                .next_up()
                .min(1.0);
            out.push((lo, hi));
        }
        out
    };

    let box_exceedance = |subbox: &[(f64, f64)]| -> f64 {
        let mut u_lo = vec![0.5_f64; d];
        let mut u_hi = vec![0.5_f64; d];
        for (slot, &dim_idx) in active_dims.iter().enumerate() {
            u_lo[dim_idx] = subbox[slot].0;
            u_hi[dim_idx] = subbox[slot].1;
        }
        let mut dim_iv = Vec::<(f64, f64)>::with_capacity(d);
        for (idx, dim) in dims.iter().enumerate() {
            let a = dim.lower_bound;
            let b = dim.upper_bound;
            let (u0, u1) = (u_lo[idx], u_hi[idx]);
            let pair = match dim.transform_kind {
                SobolTransformKind::UniformInterval => (
                    interpolate_linear_exact_endpoints(a, b, u0)
                        .next_down()
                        .max(a),
                    interpolate_linear_exact_endpoints(a, b, u1)
                        .next_up()
                        .min(b),
                ),
                SobolTransformKind::LogUniformInterval => (
                    interpolate_log_exact_endpoints(a, b, u0)
                        .next_down()
                        .next_down()
                        .max(a),
                    interpolate_log_exact_endpoints(a, b, u1)
                        .next_up()
                        .next_up()
                        .min(b),
                ),
                SobolTransformKind::PositiveIncrementAbovePrevious => {
                    let (p_lo, p_hi) = dim_iv[idx - 1];
                    let inc_lo = interpolate_linear_exact_endpoints(a, b, u0)
                        .next_down()
                        .max(a);
                    let inc_hi = interpolate_linear_exact_endpoints(a, b, u1)
                        .next_up()
                        .min(b);
                    ((p_lo + inc_lo).next_down(), (p_hi + inc_hi).next_up())
                }
            };
            dim_iv.push(pair);
        }

        let resolve = |src: LeafSource| -> (f64, f64) {
            match src {
                LeafSource::Fixed(v) => (v.max(0.0), v.max(0.0)),
                LeafSource::Sobol(idx) => (dim_iv[idx].0.max(0.0), dim_iv[idx].1.max(0.0)),
            }
        };

        let parity_tol_lo = resolve(nom_tol_src).0.max(resolve(row_tol_src).0);
        let raw_nom_iv: Vec<(f64, f64)> = pool_nom_srcs.iter().map(|&s| resolve(s)).collect();
        let s_bar_iv = simplex_enclosure(&raw_nom_iv);

        let mut h_iv = Vec::with_capacity(num_cohorts);
        let mut w_iv = Vec::with_capacity(num_cohorts);
        for c_idx in 0..num_cohorts {
            let (inst_lo, inst_hi) = resolve(cohort_inst_srcs[c_idx]);
            let (act_lo, act_hi) = resolve(cohort_act_srcs[c_idx]);
            h_iv.push((
                (inst_lo * act_lo).next_down().max(0.0),
                (inst_hi * act_hi).next_up(),
            ));
            let raw_row_iv: Vec<(f64, f64)> = cohort_weight_srcs[c_idx]
                .iter()
                .map(|&s| resolve(s))
                .collect();
            w_iv.push(simplex_enclosure(&raw_row_iv));
        }

        let split_end = num_cohorts.max(2);
        let mut worst_exceedance = f64::NEG_INFINITY;
        for (p, &(s_bar_lo, s_bar_hi)) in s_bar_iv.iter().enumerate() {
            let mut desc_idx: Vec<usize> = (0..num_cohorts).collect();
            desc_idx.sort_by(|&a, &b| w_iv[b][p].1.total_cmp(&w_iv[a][p].1));
            let mut routed_hi = 0.0_f64;
            for split in 1..split_end {
                let mut num_hi = 0.0_f64;
                let mut den_lo = 0.0_f64;
                for (rank, &ci) in desc_idx.iter().enumerate() {
                    let h = if rank < split { h_iv[ci].1 } else { h_iv[ci].0 };
                    num_hi = (num_hi + (h * w_iv[ci][p].1).next_up()).next_up();
                    den_lo = (den_lo + h).next_down().max(0.0);
                }
                routed_hi =
                    routed_hi.max((num_hi / den_lo.max(f64::MIN_POSITIVE)).next_up().min(1.0));
            }

            let mut asc_idx: Vec<usize> = (0..num_cohorts).collect();
            asc_idx.sort_by(|&a, &b| w_iv[a][p].0.total_cmp(&w_iv[b][p].0));
            let mut routed_lo = 1.0_f64;
            for split in 1..split_end {
                let mut num_lo = 0.0_f64;
                let mut den_hi = 0.0_f64;
                for (rank, &ci) in asc_idx.iter().enumerate() {
                    let h = if rank < split { h_iv[ci].1 } else { h_iv[ci].0 };
                    num_lo = (num_lo + (h * w_iv[ci][p].0).next_down().max(0.0))
                        .next_down()
                        .max(0.0);
                    den_hi = (den_hi + h).next_up();
                }
                routed_lo = routed_lo.min(
                    (num_lo / den_hi.max(f64::MIN_POSITIVE))
                        .next_down()
                        .max(0.0),
                );
            }

            let dev_hi = (routed_hi - s_bar_lo)
                .next_up()
                .max((s_bar_hi - routed_lo).next_up());
            worst_exceedance = worst_exceedance
                .max(((dev_hi + SOBOL_PARITY_FLOAT_MARGIN).next_up() - parity_tol_lo).next_up());
        }
        worst_exceedance
    };

    let root_box = vec![(0.0_f64, 1.0_f64); k];
    if !box_exceedance(&root_box).is_sign_positive() {
        return Ok(());
    }

    let mut worklist = vec![root_box];
    for subdivisions in 0..MAX_SOBOL_INTERVAL_SUBDIVISIONS {
        let Some(mut subbox) = worklist.pop() else {
            return Ok(());
        };
        let mut pt_mid = vec![0.5_f64; d];
        for (slot, &dim_idx) in active_dims.iter().enumerate() {
            pt_mid[dim_idx] = 0.5 * (subbox[slot].0 + subbox[slot].1);
        }
        config
            .transform_sobol_point(&pt_mid, schema)
            .map_err(|err| ScenarioError::InvalidSobolTransformedImage {
                unit_point_label: format!("fleet_routing_and_pool_shares[interior={subdivisions}]"),
                cause: Box::new(err),
            })?;

        struct SplitCandidate {
            slot: usize,
            mid: f64,
            score: f64,
            l_exc: f64,
            r_exc: f64,
        }
        let chosen = (0..k)
            .map(|slot| {
                let (lo, hi) = subbox[slot];
                let mid = 0.5 * (lo + hi);
                subbox[slot] = (lo, mid);
                let l_exc = box_exceedance(&subbox);
                subbox[slot] = (mid, hi);
                let r_exc = box_exceedance(&subbox);
                subbox[slot] = (lo, hi);
                SplitCandidate {
                    slot,
                    mid,
                    score: l_exc.max(r_exc),
                    l_exc,
                    r_exc,
                }
            })
            .min_by(|a, b| a.score.total_cmp(&b.score));

        if let Some(chosen) = chosen {
            if chosen.l_exc.is_sign_positive() {
                let mut left = subbox.clone();
                left[chosen.slot].1 = chosen.mid;
                worklist.push(left);
            }
            if chosen.r_exc.is_sign_positive() {
                subbox[chosen.slot].0 = chosen.mid;
                worklist.push(subbox);
            }
        }
    }
    if worklist.is_empty() {
        Ok(())
    } else {
        Err(ScenarioError::UncertifiedSobolConstraintImage {
            constraint_group: "fleet_routing_and_pool_shares",
            max_subdivisions: MAX_SOBOL_INTERVAL_SUBDIVISIONS,
        })
    }
}

fn visit_sobol_image_extrema(
    config: &ScenarioConfig,
    mut visit: impl FnMut(String, &[f64]) -> Result<(), ScenarioError>,
) -> Result<(), ScenarioError> {
    let dims = &config.simulation.sobol_dimensions;
    let d = dims.len();
    let chain_root = sobol_chain_roots(dims);

    let mut seen = BTreeSet::<Vec<u64>>::new();
    let mut check_point = |label: String, coords: &[f64]| {
        if seen.insert(coords.iter().map(|u| u.to_bits()).collect()) {
            visit(label, coords)?;
        }
        Ok(())
    };
    check_point(String::from("u=all_zeros"), &vec![0.0; d])?;
    check_point(String::from("u=all_ones"), &vec![1.0; d])?;
    check_point(String::from("u=midpoint"), &vec![0.5; d])?;

    for (j, &root) in chain_root.iter().enumerate() {
        let mut low = vec![0.5; d];
        low[root..=j].fill(0.0);
        check_point(format!("chain_min[{j}]"), &low)?;
        let mut high = vec![0.5; d];
        high[root..=j].fill(1.0);
        check_point(format!("chain_max[{j}]"), &high)?;
    }

    for (group_name, dim_set) in sobol_constraint_groups(config, &chain_root) {
        let k = dim_set.len();
        if matches!(k, 0 | 1) {
            continue;
        }
        if k > MAX_COUPLED_SOBOL_GROUP_DIMS {
            return Err(
                ScenarioError::SobolCoupledConstraintDimensionLimitExceeded {
                    constraint_group: group_name,
                    coupled_dimensions: k,
                    max_supported: MAX_COUPLED_SOBOL_GROUP_DIMS,
                },
            );
        }
        for mask in 0..(1_usize << k) {
            let mut pt = vec![0.5; d];
            for (bit, &dim_idx) in dim_set.iter().enumerate() {
                pt[dim_idx] = if ((mask >> bit) & 1) == 1 { 1.0 } else { 0.0 };
            }
            check_point(format!("{group_name}[mask={mask:#x}]"), &pt)?;
        }
    }
    Ok(())
}

fn map_wire_err<T>(res: Result<T, WireJsonError>, context: String) -> Result<T, ScenarioError> {
    match res {
        Ok(val) => Ok(val),
        Err(source) => Err(ScenarioError::WireJson { context, source }),
    }
}

fn as_obj<'a>(
    val: &'a WireJsonValue,
    context: &str,
) -> Result<&'a BTreeMap<String, WireJsonValue>, ScenarioError> {
    map_wire_err(val.as_object(), String::from(context))
}

fn req_field<'a>(
    obj: &'a BTreeMap<String, WireJsonValue>,
    key: &str,
    context: &str,
) -> Result<&'a WireJsonValue, ScenarioError> {
    match obj.get(key) {
        Some(val) => Ok(val),
        None => Err(ScenarioError::SchemaViolation {
            pointer: format!("/{context}/{key}"),
            detail: format!("missing required field `{key}`"),
        }),
    }
}

fn req_obj<'a>(
    obj: &'a BTreeMap<String, WireJsonValue>,
    key: &str,
    context: &str,
) -> Result<&'a BTreeMap<String, WireJsonValue>, ScenarioError> {
    let val = req_field(obj, key, context)?;
    map_wire_err(val.as_object(), format!("{context}.{key}"))
}

fn req_arr<'a>(
    obj: &'a BTreeMap<String, WireJsonValue>,
    key: &str,
    context: &str,
) -> Result<&'a [WireJsonValue], ScenarioError> {
    let val = req_field(obj, key, context)?;
    map_wire_err(val.as_array(), format!("{context}.{key}"))
}

fn req_str<'a>(
    obj: &'a BTreeMap<String, WireJsonValue>,
    key: &str,
    context: &str,
) -> Result<&'a str, ScenarioError> {
    let val = req_field(obj, key, context)?;
    map_wire_err(val.as_str(), format!("{context}.{key}"))
}

fn optional_number(
    obj: &BTreeMap<String, WireJsonValue>,
    key: &str,
    ctx: &str,
    default: f64,
) -> Result<f64, ScenarioError> {
    if obj.contains_key(key) {
        req_f64(obj, key, ctx)
    } else {
        Ok(default)
    }
}

fn req_bool(
    obj: &BTreeMap<String, WireJsonValue>,
    key: &str,
    context: &str,
) -> Result<bool, ScenarioError> {
    let val = req_field(obj, key, context)?;
    map_wire_err(val.as_bool(), format!("{context}.{key}"))
}

fn req_u32(
    obj: &BTreeMap<String, WireJsonValue>,
    key: &str,
    context: &str,
) -> Result<u32, ScenarioError> {
    let val = req_field(obj, key, context)?;
    map_wire_err(val.as_u32_exact(), format!("{context}.{key}"))
}

fn req_u64(
    obj: &BTreeMap<String, WireJsonValue>,
    key: &str,
    context: &str,
) -> Result<u64, ScenarioError> {
    let val = req_field(obj, key, context)?;
    map_wire_err(val.as_u64_exact(), format!("{context}.{key}"))
}

fn req_f64(
    obj: &BTreeMap<String, WireJsonValue>,
    key: &str,
    context: &str,
) -> Result<f64, ScenarioError> {
    let val = req_field(obj, key, context)?;
    map_wire_err(val.as_f64_finite(), format!("{context}.{key}"))
}

#[cfg(test)]
#[path = "scenario_tests.rs"]
mod tests;

#[cfg(test)]
mod unit_tests {
    use super::*;
    use crate::wire_json::WireJsonNumber;

    fn repo_root() -> std::path::PathBuf {
        Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../../..")
            .canonicalize()
            .unwrap()
    }

    fn test_policy() -> ScenarioLoaderPolicy {
        ScenarioLoaderPolicy {
            schema_rel_path: String::from("configuration/scenario.schema.json"),
            dataset_policy: DatasetVerificationPolicy {
                max_json_depth: 16,
                signaling_share_abs_tol: 1.0e-6,
            },
        }
    }

    fn load_schema() -> ScenarioSchemaContract {
        let root = repo_root();
        let policy = test_policy();
        ScenarioSchemaContract::from_file(
            &root,
            &policy.schema_rel_path,
            policy.dataset_policy.max_json_depth,
        )
        .unwrap()
    }

    fn load_baseline_wire() -> WireJsonValue {
        let raw = fs::read(repo_root().join("configuration/baseline-bitcoin-2026.json")).unwrap();
        parse_wire_json_bytes(&raw, 16).unwrap()
    }

    fn wire_float(v: f64) -> WireJsonValue {
        WireJsonValue::Number(WireJsonNumber::Float {
            value: v,
            has_fraction_or_exponent: true,
        })
    }

    fn wire_uint(v: u64) -> WireJsonValue {
        WireJsonValue::Number(WireJsonNumber::UnsignedInt(v))
    }

    fn set_path(root: &mut WireJsonValue, segments: &[&str], new_val: WireJsonValue) {
        let mut cur = root;
        for &seg in &segments[..segments.len() - 1] {
            cur = match cur {
                WireJsonValue::Object(map) => map.get_mut(seg).unwrap(),
                WireJsonValue::Array(arr) => {
                    let idx: usize = seg.parse().unwrap();
                    &mut arr[idx]
                }
                _ => panic!("expected container at {seg}"),
            };
        }
        let last = segments[segments.len() - 1];
        match cur {
            WireJsonValue::Object(map) => {
                map.insert(String::from(last), new_val);
            }
            WireJsonValue::Array(arr) => {
                let idx: usize = last.parse().unwrap();
                arr[idx] = new_val;
            }
            _ => panic!("expected container for leaf {last}"),
        }
    }

    fn make_sobol_dim(id: &str, ptr: &str, kind: &str, lower: f64, upper: f64) -> WireJsonValue {
        let mut m = BTreeMap::new();
        m.insert(
            String::from("dimension_id"),
            WireJsonValue::String(String::from(id)),
        );
        m.insert(
            String::from("target_pointer"),
            WireJsonValue::String(String::from(ptr)),
        );
        m.insert(
            String::from("transform_kind"),
            WireJsonValue::String(String::from(kind)),
        );
        m.insert(String::from("lower_bound"), wire_float(lower));
        m.insert(String::from("upper_bound"), wire_float(upper));
        WireJsonValue::Object(m)
    }

    #[test]
    fn scenario_loader_policy_validate_rejects_invalid_and_accepts_valid() {
        let valid = test_policy();
        assert_eq!(valid.validate(), Ok(()));

        let bad_depth = ScenarioLoaderPolicy {
            schema_rel_path: String::from("configuration/scenario.schema.json"),
            dataset_policy: DatasetVerificationPolicy {
                max_json_depth: 0,
                signaling_share_abs_tol: 1.0e-6,
            },
        };
        assert_eq!(
            bad_depth.validate(),
            Err(ScenarioError::InvalidLoaderPolicy)
        );
        assert_eq!(
            load_verified_scenario_file(
                &repo_root(),
                "configuration/baseline-bitcoin-2026.json",
                &bad_depth
            ),
            Err(ScenarioError::InvalidLoaderPolicy)
        );

        let bad_path = ScenarioLoaderPolicy {
            schema_rel_path: String::from("../escape.json"),
            dataset_policy: DatasetVerificationPolicy {
                max_json_depth: 16,
                signaling_share_abs_tol: 1.0e-6,
            },
        };
        assert!(matches!(
            bad_path.validate(),
            Err(ScenarioError::UnsafeRelativePath { .. })
        ));
    }

    #[test]
    fn log_poisson_upper_tail_covers_both_regimes_exact_values_and_errors() {
        for bad in [-0.1, f64::NAN, f64::INFINITY, f64::NEG_INFINITY] {
            assert_eq!(
                log_poisson_upper_tail(bad, 2),
                Err(ScenarioError::ExogenousCompensatorOverflow)
            );
        }
        assert_eq!(log_poisson_upper_tail(0.0, 0), Ok(f64::NEG_INFINITY));

        // Lower-tail regime (lambda >= n_max + 1), with k >= 2 exercising factorial sum.
        let actual_lower = log_poisson_upper_tail(5.0, 2).unwrap();
        let expected_lower = (1.0 - (-5.0_f64).exp() * (1.0 + 5.0 + 12.5)).ln();
        assert!(
            (actual_lower - expected_lower).abs() < 1.0e-12,
            "actual={actual_lower} expected={expected_lower}"
        );

        // Exact boundary lambda == n_max + 1.
        let actual_boundary = log_poisson_upper_tail(2.0, 1).unwrap();
        let expected_boundary = (1.0 - (-2.0_f64).exp() * 3.0).ln();
        assert!((actual_boundary - expected_boundary).abs() < 1.0e-12);

        // Upper-tail series regime (lambda < n_max + 1) with lambda > 1 so denom scaling is essential.
        let actual_series = log_poisson_upper_tail(2.5, 3).unwrap();
        let expected_series = (1.0 - (-2.5_f64).exp() * (1.0 + 2.5 + 3.125 + 15.625 / 6.0)).ln();
        assert!(
            (actual_series - expected_series).abs() < 1.0e-12,
            "actual={actual_series} expected={expected_series}"
        );

        // Upper-tail series with n_max = 0 (upper_start = 1).
        let actual_n0 = log_poisson_upper_tail(0.5, 0).unwrap();
        let expected_n0 = (1.0 - (-0.5_f64).exp()).ln();
        assert!((actual_n0 - expected_n0).abs() < 1.0e-12);
    }

    #[test]
    fn interpolate_exact_endpoints_verifies_endpoints_and_interior() {
        assert!((interpolate_linear_exact_endpoints(0.25, 1.75, 0.0) - 0.25).abs() < 1.0e-15);
        assert!((interpolate_linear_exact_endpoints(0.25, 1.75, 1.0) - 1.75).abs() < 1.0e-15);
        assert!(
            (interpolate_linear_exact_endpoints(0.25, 1.75, 0.37) - (0.25 + 1.5 * 0.37)).abs()
                < 1.0e-12
        );

        assert!((interpolate_log_exact_endpoints(0.25, 1.75, 0.0) - 0.25).abs() < 1.0e-15);
        assert!((interpolate_log_exact_endpoints(0.25, 1.75, 1.0) - 1.75).abs() < 1.0e-15);
        let expected_log = 0.25 * (1.75_f64 / 0.25_f64).powf(0.37);
        assert!((interpolate_log_exact_endpoints(0.25, 1.75, 0.37) - expected_log).abs() < 1.0e-12);
    }

    #[test]
    fn compute_step_grid_covers_boundaries_ulp_guard_and_underflow() {
        for (h, dt) in [
            (-1.0, -1.0),
            (0.0, 1.0),
            (f64::NAN, 1.0),
            (f64::INFINITY, 1.0),
            (1.0, 0.0),
            (1.0, -1.0),
            (1.0, f64::NAN),
            (1.0, f64::INFINITY),
            (1.0e308, 1.0),
            (1.0e-310, 1.0e20),
            (1.0e20, 1.0),
        ] {
            assert!(
                matches!(
                    compute_step_grid(h, dt),
                    Err(ScenarioError::StepGridOverflow { .. })
                ),
                "expected overflow for h={h}, dt={dt}"
            );
        }

        // Single-step exact boundary (`raw_steps == 1.0`).
        assert_eq!(compute_step_grid(1.0, 24.0), Ok((1, 24.0)));
        // Exact non-integer step without 1-ULP rounding (`239 / 0.1 >= 24.0` vs `239 * 0.1 < 24.0`).
        let (steps_240, rem_240) = compute_step_grid(1.0, 0.1).unwrap();
        assert_eq!(steps_240, 240);
        assert!((rem_240 - 0.1).abs() < 1.0e-12);
        // Enters 1-ULP upward division guard (`0.84 / 0.14 = 6.000000000000001`, ceil = 7, 6 * 0.14 >= 0.84).
        assert_eq!(compute_step_grid(0.035, 0.14), Ok((6, 0.14)));
        // Year-multiple hours (`8760.0 % 8760.0 == 0.0` must still succeed).
        assert_eq!(compute_step_grid(365.0, 8_760.0), Ok((1, 8_760.0)));
        // Boundary `raw_steps == u64::MAX as f64`.
        assert_eq!(
            compute_step_grid((u64::MAX as f64) / HOURS_PER_DAY, 1.0),
            Ok((u64::MAX - 1, 1.0))
        );

        // Subnormal annual step underflow.
        assert!(matches!(
            compute_step_grid(1.0e-322, 1.0),
            Err(ScenarioError::StepGridUnderflow { .. })
        ));
    }

    #[test]
    fn decode_hex32_handles_lowercase_a_to_f_nibbles() {
        let hex = "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef";
        let bytes = decode_hex32(hex).unwrap();
        assert_eq!(
            &bytes[..8],
            &[0x01, 0x23, 0x45, 0x67, 0x89, 0xab, 0xcd, 0xef]
        );
        assert_eq!(
            &bytes[24..],
            &[0x01, 0x23, 0x45, 0x67, 0x89, 0xab, 0xcd, 0xef]
        );
        assert!(matches!(
            decode_hex32("0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcde"),
            Err(ScenarioError::SchemaViolation { .. })
        ));
        assert!(matches!(
            decode_hex32("0123456789abcdeg0123456789abcdef0123456789abcdef0123456789abcdef"),
            Err(ScenarioError::SchemaViolation { .. })
        ));
        assert!(matches!(
            decode_hex32("0123456789ABCDEf0123456789abcdef0123456789abcdef0123456789abcdef"),
            Err(ScenarioError::SchemaViolation { .. })
        ));
    }

    #[test]
    fn decode_simulation_accepts_exact_budget_ceilings() {
        let mut wire = load_baseline_wire();
        set_path(
            &mut wire,
            &["simulation", "max_mc_step_evaluations"],
            wire_uint(43_200_000),
        );
        set_path(
            &mut wire,
            &["simulation", "max_sobol_step_evaluations"],
            wire_uint(283_115_520),
        );
        let sim = decode_simulation(
            wire.as_object()
                .unwrap()
                .get("simulation")
                .unwrap()
                .as_object()
                .unwrap(),
        )
        .unwrap();
        assert_eq!(sim.mc_step_evaluations, 43_200_000);
        assert_eq!(sim.sobol_step_evaluations, 283_115_520);
    }

    #[test]
    fn decode_exogenous_verifies_compensators_correlation_and_poisson_tail() {
        let mut wire = load_baseline_wire();
        set_path(
            &mut wire,
            &["exogenous_factors", "correlation_btc_ai_equity"],
            wire_float(-0.35),
        );
        set_path(
            &mut wire,
            &["exogenous_factors", "jump_intensity_per_year"],
            wire_float(12.0),
        );
        set_path(
            &mut wire,
            &["exogenous_factors", "jump_mean_log_btc"],
            wire_float(-0.35),
        );
        set_path(
            &mut wire,
            &["exogenous_factors", "jump_std_log_btc"],
            wire_float(0.42),
        );
        set_path(
            &mut wire,
            &["exogenous_factors", "ai_cojump_beta"],
            wire_float(0.65),
        );
        set_path(
            &mut wire,
            &["exogenous_factors", "max_posterior_jump_count"],
            wire_uint(4),
        );
        set_path(
            &mut wire,
            &["exogenous_factors", "posterior_jump_tail_mass_tol"],
            wire_float(1.0e-6),
        );

        let exo_obj = wire
            .as_object()
            .unwrap()
            .get("exogenous_factors")
            .unwrap()
            .as_object()
            .unwrap();
        let cfg = decode_exogenous(exo_obj, 3.0).unwrap();
        let expected_tail = log_poisson_upper_tail(12.0 * (3.0 / HOURS_PER_YEAR), 4).unwrap();
        assert!((cfg.unconditional_poisson_log_tail - expected_tail).abs() < 1.0e-12);

        // Exercise every operator in kappa_btc and kappa_ai overflow checks.
        for (mu, sigma, beta, expect_ok) in [
            (600.0, 15.0, 0.0, false), // kappa_btc overflows; tests + -> -, * -> /, +
            (-10.0, 38.0, 0.0, false), // kappa_btc overflows; tests + -> *
            (0.0, 30.0, 0.0, true),    // kappa_btc finite; tests 0.5 * sigma -> 0.5 + sigma
            (0.0, 20.0, 2.0, false),   // kappa_ai overflows via ai_jump_std; tests *, +
            (0.0, 15.0, 2.0, true),    // kappa_ai finite; tests 0.5 * ai_jump_std -> 0.5 + ...
            (200.0, 0.0, 4.0, false),  // kappa_ai overflows via beta * mu; tests * -> +, /
            (200.0, 10.0, 3.0, false), // kappa_ai overflows via sum; tests + -> -
        ] {
            let mut w = wire.clone();
            set_path(
                &mut w,
                &["exogenous_factors", "jump_mean_log_btc"],
                wire_float(mu),
            );
            set_path(
                &mut w,
                &["exogenous_factors", "jump_std_log_btc"],
                wire_float(sigma),
            );
            set_path(
                &mut w,
                &["exogenous_factors", "ai_cojump_beta"],
                wire_float(beta),
            );
            let res = decode_exogenous(
                w.as_object()
                    .unwrap()
                    .get("exogenous_factors")
                    .unwrap()
                    .as_object()
                    .unwrap(),
                3.0,
            );
            if expect_ok {
                assert!(
                    res.is_ok(),
                    "expected Ok for ({mu}, {sigma}, {beta}), got {res:?}"
                );
            } else {
                assert_eq!(
                    res,
                    Err(ScenarioError::ExogenousCompensatorOverflow),
                    "expected overflow for ({mu}, {sigma}, {beta})"
                );
            }
        }

        // Correlation boundaries [-1.0, 1.0] accepted; outside rejected.
        for ok_rho in [-1.0, 1.0] {
            let mut w = wire.clone();
            set_path(
                &mut w,
                &["exogenous_factors", "correlation_btc_ai_equity"],
                wire_float(ok_rho),
            );
            let obj = w
                .as_object()
                .unwrap()
                .get("exogenous_factors")
                .unwrap()
                .as_object()
                .unwrap();
            assert!(decode_exogenous(obj, 3.0).is_ok());
        }
        for bad_rho in [-1.01, 1.01] {
            let mut w = wire.clone();
            set_path(
                &mut w,
                &["exogenous_factors", "correlation_btc_ai_equity"],
                wire_float(bad_rho),
            );
            let obj = w
                .as_object()
                .unwrap()
                .get("exogenous_factors")
                .unwrap()
                .as_object()
                .unwrap();
            assert!(matches!(
                decode_exogenous(obj, 3.0),
                Err(ScenarioError::InvalidCorrelation { .. })
            ));
        }

        // Only kappa_btc overflows.
        let mut ov_btc = wire.clone();
        set_path(
            &mut ov_btc,
            &["exogenous_factors", "jump_mean_log_btc"],
            wire_float(800.0),
        );
        set_path(
            &mut ov_btc,
            &["exogenous_factors", "ai_cojump_beta"],
            wire_float(0.0),
        );
        assert_eq!(
            decode_exogenous(
                ov_btc
                    .as_object()
                    .unwrap()
                    .get("exogenous_factors")
                    .unwrap()
                    .as_object()
                    .unwrap(),
                3.0
            ),
            Err(ScenarioError::ExogenousCompensatorOverflow)
        );

        // Only kappa_ai overflows while kappa_btc stays finite.
        let mut ov_ai = wire.clone();
        set_path(
            &mut ov_ai,
            &["exogenous_factors", "jump_mean_log_btc"],
            wire_float(10.0),
        );
        set_path(
            &mut ov_ai,
            &["exogenous_factors", "jump_std_log_btc"],
            wire_float(1.0),
        );
        set_path(
            &mut ov_ai,
            &["exogenous_factors", "ai_cojump_beta"],
            wire_float(100.0),
        );
        assert_eq!(
            decode_exogenous(
                ov_ai
                    .as_object()
                    .unwrap()
                    .get("exogenous_factors")
                    .unwrap()
                    .as_object()
                    .unwrap(),
                3.0
            ),
            Err(ScenarioError::ExogenousCompensatorOverflow)
        );

        // Exact boundary unconditional_poisson_log_tail == log_tol must pass.
        let mut chosen_intensity = None;
        for step in 1..40 {
            let intensity = 10.0 + f64::from(step) * 0.37;
            let tail = log_poisson_upper_tail(intensity * (3.0 / HOURS_PER_YEAR), 4).unwrap();
            let tol = libm::exp(tail);
            if tol.is_finite() && tol > 0.0 && libm::log(tol) == tail {
                chosen_intensity = Some((intensity, tol));
                break;
            }
        }
        let (intensity, exact_tol) = chosen_intensity.unwrap();
        let mut eq_tail = wire.clone();
        set_path(
            &mut eq_tail,
            &["exogenous_factors", "jump_intensity_per_year"],
            wire_float(intensity),
        );
        set_path(
            &mut eq_tail,
            &["exogenous_factors", "posterior_jump_tail_mass_tol"],
            wire_float(exact_tol),
        );
        assert!(
            decode_exogenous(
                eq_tail
                    .as_object()
                    .unwrap()
                    .get("exogenous_factors")
                    .unwrap()
                    .as_object()
                    .unwrap(),
                3.0
            )
            .is_ok()
        );
    }

    #[test]
    fn decode_engine1_covers_boundaries_and_overflow_underflow() {
        let base = load_baseline_wire();

        // initial_difficulty == minimum_difficulty_floor boundary.
        let mut eq_floor = base.clone();
        let derived_at_one = (1.0 * HASHES_PER_UNIT_DIFFICULTY) / (600.0 * HASHES_PER_EXAHASH);
        set_path(
            &mut eq_floor,
            &["engine1_daa", "initial_difficulty"],
            wire_float(1.0),
        );
        set_path(
            &mut eq_floor,
            &["engine1_daa", "minimum_difficulty_floor"],
            wire_float(1.0),
        );
        set_path(
            &mut eq_floor,
            &["engine1_daa", "initial_equilibrium_hashrate_ehs"],
            wire_float(derived_at_one),
        );
        assert!(
            decode_engine1(
                eq_floor
                    .as_object()
                    .unwrap()
                    .get("engine1_daa")
                    .unwrap()
                    .as_object()
                    .unwrap()
            )
            .is_ok()
        );

        // Non-zero intra-epoch blocks with elapsed == 0.0 must fail; > 0.0 must pass.
        let mut bad_elapsed = base.clone();
        set_path(
            &mut bad_elapsed,
            &["engine1_daa", "initial_intra_epoch_blocks"],
            wire_uint(5),
        );
        set_path(
            &mut bad_elapsed,
            &["engine1_daa", "initial_epoch_elapsed_seconds"],
            wire_float(0.0),
        );
        assert!(matches!(
            decode_engine1(
                bad_elapsed
                    .as_object()
                    .unwrap()
                    .get("engine1_daa")
                    .unwrap()
                    .as_object()
                    .unwrap()
            ),
            Err(ScenarioError::EpochBoundaryElapsedMismatch { .. })
        ));
        let mut ok_elapsed = bad_elapsed;
        set_path(
            &mut ok_elapsed,
            &["engine1_daa", "initial_epoch_elapsed_seconds"],
            wire_float(3000.0),
        );
        assert!(
            decode_engine1(
                ok_elapsed
                    .as_object()
                    .unwrap()
                    .get("engine1_daa")
                    .unwrap()
                    .as_object()
                    .unwrap()
            )
            .is_ok()
        );

        // Derived hashrate overflow (+inf) and underflow (0.0).
        let mut ov = base.clone();
        set_path(
            &mut ov,
            &["engine1_daa", "initial_difficulty"],
            wire_float(1.0e305),
        );
        set_path(
            &mut ov,
            &["engine1_daa", "target_block_seconds"],
            wire_float(1.0),
        );
        assert_eq!(
            decode_engine1(
                ov.as_object()
                    .unwrap()
                    .get("engine1_daa")
                    .unwrap()
                    .as_object()
                    .unwrap()
            ),
            Err(ScenarioError::ProtocolSchedule(
                ConfigError::ArithmeticOverflow
            ))
        );
        let mut uv = base.clone();
        set_path(
            &mut uv,
            &["engine1_daa", "initial_difficulty"],
            wire_float(1.0e-310),
        );
        set_path(
            &mut uv,
            &["engine1_daa", "minimum_difficulty_floor"],
            wire_float(1.0e-310),
        );
        set_path(
            &mut uv,
            &["engine1_daa", "target_block_seconds"],
            wire_float(1.0e10),
        );
        assert_eq!(
            decode_engine1(
                uv.as_object()
                    .unwrap()
                    .get("engine1_daa")
                    .unwrap()
                    .as_object()
                    .unwrap()
            ),
            Err(ScenarioError::ProtocolSchedule(
                ConfigError::ArithmeticOverflow
            ))
        );

        // rel_diff division vs % / * and exact boundary rel_diff == equilibrium_hashrate_rel_tol.
        let derived_base =
            (136_900_000_000_000.0_f64 * HASHES_PER_UNIT_DIFFICULTY) / (600.0 * HASHES_PER_EXAHASH);
        let declared_offset = derived_base + 0.05;
        let exact_rel = (declared_offset - derived_base).abs() / derived_base;
        let mut tol_test = base;
        set_path(
            &mut tol_test,
            &["engine1_daa", "initial_equilibrium_hashrate_ehs"],
            wire_float(declared_offset),
        );
        set_path(
            &mut tol_test,
            &["engine1_daa", "equilibrium_hashrate_rel_tol"],
            wire_float(1.0e-4),
        );
        assert!(
            decode_engine1(
                tol_test
                    .as_object()
                    .unwrap()
                    .get("engine1_daa")
                    .unwrap()
                    .as_object()
                    .unwrap()
            )
            .is_ok()
        );
        set_path(
            &mut tol_test,
            &["engine1_daa", "equilibrium_hashrate_rel_tol"],
            wire_float(exact_rel),
        );
        assert!(
            decode_engine1(
                tol_test
                    .as_object()
                    .unwrap()
                    .get("engine1_daa")
                    .unwrap()
                    .as_object()
                    .unwrap()
            )
            .is_ok()
        );
    }

    #[test]
    fn decode_engine2_and_engine3_and_runtime_boundaries() {
        let schema = load_schema();
        let base = load_baseline_wire();

        // Engine 3: initial_signaled_blocks_in_window == signaling_window_blocks.
        let mut e3_eq = base.clone();
        set_path(
            &mut e3_eq,
            &[
                "engine3_pool_governance",
                "soft_fork_signaling",
                "initial_signaled_blocks_in_window",
            ],
            wire_uint(2016),
        );
        let (_, pool_ids) = decode_engine3(
            e3_eq
                .as_object()
                .unwrap()
                .get("engine3_pool_governance")
                .unwrap()
                .as_object()
                .unwrap(),
        )
        .unwrap();

        // Engine 3: raw_nominal_sum == 0.0 with large tol -> NominalShareSumOutOfTolerance.
        let mut e3_zero = base.clone();
        set_path(
            &mut e3_zero,
            &["engine3_pool_governance", "nominal_share_sum_tol"],
            wire_float(1.5),
        );
        for idx in 0..6 {
            let idx_s = idx.to_string();
            set_path(
                &mut e3_zero,
                &["engine3_pool_governance", "pools", &idx_s, "nominal_share"],
                wire_float(0.0),
            );
        }
        assert!(matches!(
            decode_engine3(
                e3_zero
                    .as_object()
                    .unwrap()
                    .get("engine3_pool_governance")
                    .unwrap()
                    .as_object()
                    .unwrap()
            ),
            Err(ScenarioError::NominalShareSumOutOfTolerance { .. })
        ));

        // Engine 3: exact boundary (raw_nominal_sum - 1.0).abs() == nominal_share_sum_tol.
        let tol_exact = 2.0_f64.powi(-11);
        let mut e3_tol = base.clone();
        set_path(
            &mut e3_tol,
            &["engine3_pool_governance", "nominal_share_sum_tol"],
            wire_float(tol_exact),
        );
        let dyadic_shares = [0.25 + tol_exact, 0.25, 0.125, 0.125, 0.125, 0.125];
        for (idx, share) in dyadic_shares.iter().enumerate() {
            let idx_s = idx.to_string();
            set_path(
                &mut e3_tol,
                &["engine3_pool_governance", "pools", &idx_s, "nominal_share"],
                wire_float(*share),
            );
        }
        assert!(
            decode_engine3(
                e3_tol
                    .as_object()
                    .unwrap()
                    .get("engine3_pool_governance")
                    .unwrap()
                    .as_object()
                    .unwrap()
            )
            .is_ok()
        );

        // Engine 2: AdditiveCredit with 0.0 credit -> CurtailmentPayoffCreditMismatch.
        let mut e2_credit = base.clone();
        set_path(
            &mut e2_credit,
            &["engine2_miners", "cohorts", "0", "curtailment_payoff_mode"],
            WireJsonValue::String(String::from("additive_credit")),
        );
        set_path(
            &mut e2_credit,
            &[
                "engine2_miners",
                "cohorts",
                "0",
                "curtailment_credit_usd_per_mwh",
            ],
            wire_float(0.0),
        );
        assert!(matches!(
            decode_engine2(
                e2_credit
                    .as_object()
                    .unwrap()
                    .get("engine2_miners")
                    .unwrap()
                    .as_object()
                    .unwrap(),
                &pool_ids
            ),
            Err(ScenarioError::CurtailmentPayoffCreditMismatch { .. })
        ));

        // Engine 2: initial_revolver_debt_usd == max_revolver_debt_usd boundary.
        let mut e2_debt = base.clone();
        set_path(
            &mut e2_debt,
            &[
                "engine2_miners",
                "cohorts",
                "0",
                "initial_revolver_debt_usd",
            ],
            wire_float(75_000_000.0),
        );
        assert!(
            decode_engine2(
                e2_debt
                    .as_object()
                    .unwrap()
                    .get("engine2_miners")
                    .unwrap()
                    .as_object()
                    .unwrap(),
                &pool_ids
            )
            .is_ok()
        );

        // Engine 2: row_sum == 0.0 with tol = 1.5 -> PoolRoutingRowSumOutOfTolerance.
        let mut e2_zero_row = base.clone();
        set_path(
            &mut e2_zero_row,
            &["engine2_miners", "pool_routing_row_sum_tol"],
            wire_float(1.5),
        );
        for pid in &pool_ids {
            set_path(
                &mut e2_zero_row,
                &[
                    "engine2_miners",
                    "cohorts",
                    "0",
                    "pool_routing_weights",
                    pid,
                ],
                wire_float(0.0),
            );
        }
        assert!(matches!(
            decode_engine2(
                e2_zero_row
                    .as_object()
                    .unwrap()
                    .get("engine2_miners")
                    .unwrap()
                    .as_object()
                    .unwrap(),
                &pool_ids
            ),
            Err(ScenarioError::PoolRoutingRowSumOutOfTolerance { .. })
        ));

        // Engine 2: exact boundary (row_sum - 1.0).abs() == pool_routing_row_sum_tol.
        let mut e2_row_tol = base.clone();
        set_path(
            &mut e2_row_tol,
            &["engine2_miners", "pool_routing_row_sum_tol"],
            wire_float(tol_exact),
        );
        for (pid, w) in [
            ("antpool", 0.25 + tol_exact),
            ("f2pool", 0.25),
            ("foundry-usa", 0.125),
            ("ocean-filtering-niche", 0.125),
            ("spiderpool-and-others", 0.125),
            ("viabtc", 0.125),
        ] {
            set_path(
                &mut e2_row_tol,
                &[
                    "engine2_miners",
                    "cohorts",
                    "0",
                    "pool_routing_weights",
                    pid,
                ],
                wire_float(w),
            );
        }
        assert!(
            decode_engine2(
                e2_row_tol
                    .as_object()
                    .unwrap()
                    .get("engine2_miners")
                    .unwrap()
                    .as_object()
                    .unwrap(),
                &pool_ids
            )
            .is_ok()
        );

        // Engine 2: total_active_ehs == 0.0 AND total_active_ehs == inf.
        let mut e2_inactive = base.clone();
        for idx in 0..4 {
            let idx_s = idx.to_string();
            set_path(
                &mut e2_inactive,
                &[
                    "engine2_miners",
                    "cohorts",
                    &idx_s,
                    "initial_active_fraction",
                ],
                wire_float(0.0),
            );
        }
        assert!(matches!(
            decode_engine2(
                e2_inactive
                    .as_object()
                    .unwrap()
                    .get("engine2_miners")
                    .unwrap()
                    .as_object()
                    .unwrap(),
                &pool_ids
            ),
            Err(ScenarioError::NonPositiveInitialFleetHashrate { .. })
        ));
        let mut e2_inf = base.clone();
        for idx in 0..2 {
            let idx_s = idx.to_string();
            set_path(
                &mut e2_inf,
                &[
                    "engine2_miners",
                    "cohorts",
                    &idx_s,
                    "installed_hashrate_ehs",
                ],
                wire_float(1.0e308),
            );
        }
        assert!(matches!(
            decode_engine2(
                e2_inf
                    .as_object()
                    .unwrap()
                    .get("engine2_miners")
                    .unwrap()
                    .as_object()
                    .unwrap(),
                &pool_ids
            ),
            Err(ScenarioError::NonPositiveInitialFleetHashrate { .. })
        ));

        // Step-0 routed share parity exact boundary: diff == parity_tol must pass.
        let parity_tol = 2.0_f64.powi(-10);
        let mut rt = base;
        let pools_arr = rt
            .as_object()
            .unwrap()
            .get("engine3_pool_governance")
            .unwrap()
            .as_object()
            .unwrap()
            .get("pools")
            .unwrap()
            .as_array()
            .unwrap();
        let two_pools = vec![pools_arr[0].clone(), pools_arr[1].clone()];
        set_path(
            &mut rt,
            &["engine3_pool_governance", "pools"],
            WireJsonValue::Array(two_pools),
        );
        set_path(
            &mut rt,
            &["engine3_pool_governance", "pools", "0", "nominal_share"],
            wire_float(0.5),
        );
        set_path(
            &mut rt,
            &["engine3_pool_governance", "pools", "1", "nominal_share"],
            wire_float(0.5),
        );
        set_path(
            &mut rt,
            &["engine3_pool_governance", "nominal_share_sum_tol"],
            wire_float(parity_tol),
        );
        set_path(
            &mut rt,
            &["engine2_miners", "pool_routing_row_sum_tol"],
            wire_float(parity_tol),
        );
        let cohorts_arr = rt
            .as_object()
            .unwrap()
            .get("engine2_miners")
            .unwrap()
            .as_object()
            .unwrap()
            .get("cohorts")
            .unwrap()
            .as_array()
            .unwrap();
        let mut single_cohort = cohorts_arr[0].clone();
        let mut routing = BTreeMap::new();
        routing.insert(String::from("foundry-usa"), wire_float(0.5 + parity_tol));
        routing.insert(String::from("antpool"), wire_float(0.5 - parity_tol));
        set_path(
            &mut single_cohort,
            &["pool_routing_weights"],
            WireJsonValue::Object(routing),
        );
        set_path(
            &mut rt,
            &["engine2_miners", "cohorts"],
            WireJsonValue::Array(vec![single_cohort]),
        );
        assert!(decode_and_validate_runtime(rt, &schema, false).is_ok());
    }

    #[test]
    fn decode_engine4_and_engine5_boundaries() {
        let base = load_baseline_wire();

        // Engine 4 boundaries: == accepted, +1 rejected.
        let mut e4_ok = base.clone();
        set_path(
            &mut e4_ok,
            &["engine4_fee_thermostat", "mempool_eviction_limit_wu"],
            wire_uint(4_000_000),
        );
        set_path(
            &mut e4_ok,
            &["engine4_fee_thermostat", "initial_clearing_fee_sat_per_vb"],
            wire_float(1.0),
        );
        set_path(
            &mut e4_ok,
            &["engine4_fee_thermostat", "monetary_tx_weight_wu"],
            wire_uint(3_996_000),
        );
        set_path(
            &mut e4_ok,
            &["engine4_fee_thermostat", "inscription_tx_weight_wu"],
            wire_uint(3_996_000),
        );
        set_path(
            &mut e4_ok,
            &[
                "engine4_fee_thermostat",
                "initial_expected_inscription_fee_btc_per_block",
            ],
            wire_float(0.07),
        );
        assert!(
            decode_engine4(
                e4_ok
                    .as_object()
                    .unwrap()
                    .get("engine4_fee_thermostat")
                    .unwrap()
                    .as_object()
                    .unwrap()
            )
            .is_ok()
        );

        let mut e4_bad_mon = e4_ok.clone();
        set_path(
            &mut e4_bad_mon,
            &["engine4_fee_thermostat", "monetary_tx_weight_wu"],
            wire_uint(3_996_001),
        );
        assert!(matches!(
            decode_engine4(
                e4_bad_mon
                    .as_object()
                    .unwrap()
                    .get("engine4_fee_thermostat")
                    .unwrap()
                    .as_object()
                    .unwrap()
            ),
            Err(ScenarioError::TransactionWeightExceedsEffectiveBlock { .. })
        ));

        let mut e4_bad_ins = e4_ok;
        set_path(
            &mut e4_bad_ins,
            &["engine4_fee_thermostat", "inscription_tx_weight_wu"],
            wire_uint(3_996_001),
        );
        assert!(matches!(
            decode_engine4(
                e4_bad_ins
                    .as_object()
                    .unwrap()
                    .get("engine4_fee_thermostat")
                    .unwrap()
                    .as_object()
                    .unwrap()
            ),
            Err(ScenarioError::TransactionWeightExceedsEffectiveBlock { .. })
        ));

        // Engine 5 boundary: otc_initial_inventory_used_btc == otc_max_inventory_btc.
        let mut e5_ok = base;
        set_path(
            &mut e5_ok,
            &[
                "engine5_liquidity_cascade",
                "otc_initial_inventory_used_btc",
            ],
            wire_float(45_000.0),
        );
        assert!(
            decode_engine5(
                e5_ok
                    .as_object()
                    .unwrap()
                    .get("engine5_liquidity_cascade")
                    .unwrap()
                    .as_object()
                    .unwrap()
            )
            .is_ok()
        );
    }

    #[test]
    fn req_bool_reads_false_and_rejects_non_bool() {
        let mut map = BTreeMap::new();
        map.insert(String::from("flag_false"), WireJsonValue::Bool(false));
        map.insert(String::from("flag_true"), WireJsonValue::Bool(true));
        map.insert(
            String::from("not_bool"),
            WireJsonValue::String(String::from("false")),
        );
        assert_eq!(req_bool(&map, "flag_false", "ctx"), Ok(false));
        assert_eq!(req_bool(&map, "flag_true", "ctx"), Ok(true));
        assert!(matches!(
            req_bool(&map, "not_bool", "ctx"),
            Err(ScenarioError::WireJson { .. })
        ));

        let cfg = load_verified_scenario_file(
            &repo_root(),
            "configuration/baseline-bitcoin-2026.json",
            &test_policy(),
        )
        .unwrap()
        .config;
        assert!(!cfg.engine2_miners.cohorts[0].is_dispersed_fleet_bucket);
        assert!(!cfg.engine3_pool_governance.pools[0].is_residual_bucket);
        assert!(!cfg.engine3_pool_governance.pools[0].pre_activation_filters_inscriptions);
    }

    fn uniform_design(fields: &[(&str, f64, f64)]) -> WireJsonValue {
        let mut wire = load_baseline_wire();
        let dimensions = fields
            .iter()
            .enumerate()
            .map(|(i, &(pointer, lower, upper))| {
                make_sobol_dim(
                    &format!("dim-{i}"),
                    pointer,
                    "uniform_interval",
                    lower,
                    upper,
                )
            })
            .collect();
        set_path(
            &mut wire,
            &["simulation", "sobol_dimensions"],
            WireJsonValue::Array(dimensions),
        );
        wire
    }

    fn validate_design(
        fields: &[(&str, f64, f64)],
        schema: &ScenarioSchemaContract,
    ) -> Result<ScenarioConfig, ScenarioError> {
        let wire = uniform_design(fields);
        schema.validate_scenario_wire(&wire)?;
        decode_and_validate_runtime(wire, schema, true)
    }

    fn check_three_dimensional_control(
        config: &ScenarioConfig,
        schema: &ScenarioSchemaContract,
    ) -> Result<(), ScenarioError> {
        for x in [0.0, 1.0] {
            for y in [0.0, 1.0] {
                for z in [0.0, 1.0] {
                    config.transform_sobol_point(&[x, y, z], schema)?;
                }
            }
        }
        Ok(())
    }

    #[test]
    fn nominal_share_sum_checks_joint_maxima_at_minimum_tolerance() -> Result<(), ScenarioError> {
        let schema = load_schema();
        let mut fields = [
            (
                "/engine3_pool_governance/pools/0/nominal_share",
                0.31,
                0.3100008,
            ),
            (
                "/engine3_pool_governance/pools/1/nominal_share",
                0.24,
                0.2400008,
            ),
            (
                "/engine3_pool_governance/nominal_share_sum_tol",
                1.25e-6,
                2e-6,
            ),
        ];
        let result = validate_design(&fields, &schema);
        assert!(
            matches!(&result,
                Err(ScenarioError::InvalidSobolTransformedImage { unit_point_label, cause })
                    if unit_point_label == "fleet_routing_and_pool_shares[mask=0x3]"
                    && matches!(**cause, ScenarioError::NominalShareSumOutOfTolerance { .. })
            ),
            "{result:?}"
        );
        fields[2].1 = 1.7e-6;
        check_three_dimensional_control(&validate_design(&fields, &schema)?, &schema)
    }

    #[test]
    fn routing_row_checks_joint_maxima_at_minimum_tolerance() -> Result<(), ScenarioError> {
        let schema = load_schema();
        let mut fields = [
            (
                "/engine2_miners/cohorts/0/pool_routing_weights/antpool",
                0.2,
                0.2000008,
            ),
            (
                "/engine2_miners/cohorts/0/pool_routing_weights/viabtc",
                0.1,
                0.1000008,
            ),
            ("/engine2_miners/pool_routing_row_sum_tol", 1.25e-6, 2e-6),
        ];
        let result = validate_design(&fields, &schema);
        assert!(
            matches!(&result,
                Err(ScenarioError::InvalidSobolTransformedImage { unit_point_label, cause })
                    if unit_point_label == "fleet_routing_and_pool_shares[mask=0x3]"
                    && matches!(**cause, ScenarioError::PoolRoutingRowSumOutOfTolerance { .. })
            ),
            "{result:?}"
        );
        fields[2].1 = 1.7e-6;
        check_three_dimensional_control(&validate_design(&fields, &schema)?, &schema)
    }

    #[test]
    fn poisson_tail_checks_joint_maxima_at_minimum_tolerance() -> Result<(), ScenarioError> {
        let schema = load_schema();
        let mut wire = load_baseline_wire();
        set_path(
            &mut wire,
            &["exogenous_factors", "max_posterior_jump_count"],
            wire_uint(16),
        );
        let mut config = decode_and_validate_runtime(wire, &schema, false)?;
        // The wire schema excludes simulation targets. Exercise the runtime validator
        // directly with a typed design, retaining the original valid wire metadata.
        let design = uniform_design(&[
            ("/simulation/time_step_hours", 12.0, 24.0),
            ("/exogenous_factors/jump_intensity_per_year", 50.0, 100.0),
            (
                "/exogenous_factors/posterior_jump_tail_mass_tol",
                5e-25,
                9e-25,
            ),
        ]);
        config.simulation = decode_simulation(req_obj(
            as_obj(&design, "scenario")?,
            "simulation",
            "scenario",
        )?)?;
        // P[J > 16] is about 5.993e-25 at the joint maximum, but below 5e-27
        // when either time step or intensity is held at its midpoint.
        let result = validate_sobol_image_extrema(&config, &schema);
        assert!(
            matches!(&result,
                Err(ScenarioError::InvalidSobolTransformedImage { unit_point_label, cause })
                    if unit_point_label == "simulation_and_exogenous[mask=0x3]"
                    && matches!(**cause, ScenarioError::PoissonTailTruncationExceeded { .. })
            ),
            "{result:?}"
        );
        config.simulation.sobol_dimensions[2].lower_bound = 6e-25;
        validate_sobol_image_extrema(&config, &schema)?;
        check_three_dimensional_control(&config, &schema)
    }

    #[test]
    fn liquidity_checks_low_price_against_high_minimum_clamp() -> Result<(), ScenarioError> {
        let schema = load_schema();
        let mut fields = [
            (
                "/engine5_liquidity_cascade/initial_btc_price_usd",
                50_000.0,
                100_000.0,
            ),
            ("/engine5_liquidity_cascade/min_log_price_clamp", 10.0, 11.0),
            ("/engine5_liquidity_cascade/max_log_price_clamp", 12.0, 13.0),
        ];
        let result = validate_design(&fields, &schema);
        assert!(
            matches!(&result,
                Err(ScenarioError::InvalidSobolTransformedImage { unit_point_label, cause })
                    if unit_point_label == "engine5_liquidity_cascade[mask=0x2]"
                    && matches!(**cause, ScenarioError::InitialLogPriceOutsideClamps { .. })
            ),
            "{result:?}"
        );
        fields[1].2 = 10.75;
        check_three_dimensional_control(&validate_design(&fields, &schema)?, &schema)
    }

    #[test]
    fn fleet_constraint_accepts_ten_dimensions_and_rejects_eleven() -> Result<(), ScenarioError> {
        let schema = load_schema();
        let fields = [
            (
                "/engine3_pool_governance/pools/0/nominal_share",
                0.31,
                0.31000001,
            ),
            (
                "/engine3_pool_governance/pools/1/nominal_share",
                0.24,
                0.24000001,
            ),
            (
                "/engine3_pool_governance/pools/2/nominal_share",
                0.13,
                0.13000001,
            ),
            (
                "/engine3_pool_governance/pools/3/nominal_share",
                0.11,
                0.11000001,
            ),
            (
                "/engine3_pool_governance/pools/4/nominal_share",
                0.185,
                0.18500001,
            ),
            (
                "/engine3_pool_governance/pools/5/nominal_share",
                0.025,
                0.02500001,
            ),
            (
                "/engine2_miners/cohorts/0/installed_hashrate_ehs",
                300.0,
                300.00001,
            ),
            (
                "/engine2_miners/cohorts/0/initial_active_fraction",
                0.99999999,
                1.0,
            ),
            (
                "/engine2_miners/cohorts/0/pool_routing_weights/viabtc",
                0.1,
                0.10000001,
            ),
            ("/engine3_pool_governance/nominal_share_sum_tol", 1e-6, 2e-6),
            ("/engine2_miners/pool_routing_row_sum_tol", 1e-6, 2e-6),
        ];
        let config = validate_design(&fields[..10], &schema)?;
        let mut seen = BTreeSet::new();
        visit_sobol_image_extrema(&config, |_, point| {
            assert!(seen.insert(point.iter().map(|u| u.to_bits()).collect::<Vec<_>>()));
            Ok(())
        })?;
        // All 1,024 fleet corners (including global extrema), the midpoint, 20 single
        // extrema, and four vertices for the two cohort fields with other inputs fixed.
        assert_eq!(seen.len(), 1024 + 1 + 20 + 4);
        let result = validate_design(&fields, &schema);
        let limit = ScenarioError::SobolCoupledConstraintDimensionLimitExceeded {
            constraint_group: "fleet_routing_and_pool_shares",
            coupled_dimensions: 11,
            max_supported: 10,
        };
        assert_eq!(
            limit.to_string(),
            "Sobol constraint group `fleet_routing_and_pool_shares` couples 11 dimensions; exact vertex enumeration supports at most 10"
        );
        assert_eq!(result, Err(limit));
        Ok(())
    }

    #[test]
    fn increment_prefixes_expand_cross_engine_constraints() -> Result<(), ScenarioError> {
        let schema = load_schema();
        let mut wire = uniform_design(&[
            ("/exogenous_factors/btc_vol_annual", 0.3, 0.4),
            ("/exogenous_factors/ai_equity_vol_annual", 0.2, 0.3),
            ("/engine4_fee_thermostat/monetary_fee_elasticity", 0.1, 0.2),
            (
                "/engine5_liquidity_cascade/volatility_depth_decay_alpha",
                0.1,
                0.3,
            ),
            (
                "/engine4_fee_thermostat/inscription_fee_elasticity",
                1.0,
                1.5,
            ),
        ]);
        for index in ["2", "3"] {
            set_path(
                &mut wire,
                &["simulation", "sobol_dimensions", index, "transform_kind"],
                WireJsonValue::String(String::from("positive_increment_above_previous")),
            );
        }
        let config = decode_and_validate_runtime(wire, &schema, false)?;
        let mut points = BTreeMap::new();
        visit_sobol_image_extrema(&config, |label, point| {
            points.insert(label, point.to_vec());
            Ok(())
        })?;
        assert_eq!(points["chain_min[3]"], [0.5, 0.0, 0.0, 0.0, 0.5]);
        assert_eq!(points["chain_max[2]"], [0.5, 1.0, 1.0, 0.5, 0.5]);
        assert_eq!(
            points["sobol_increment_chain[mask=0x5]"],
            [0.5, 1.0, 0.0, 1.0, 0.5]
        );
        assert_eq!(
            points["engine4_fee_thermostat[mask=0x5]"],
            [0.5, 1.0, 0.0, 0.5, 1.0]
        );
        assert_eq!(
            points["engine5_liquidity_cascade[mask=0xc]"],
            [0.0, 0.0, 1.0, 1.0, 0.5]
        );
        Ok(())
    }

    #[test]
    fn log_uniform_quantiles_preserve_endpoints_and_wide_interiors() -> Result<(), ScenarioError> {
        let schema = load_schema();
        for (lower, midpoint) in [(0.3, 0.6), (1e-310, 1.0954451150103322e-155)] {
            let mut wire = load_baseline_wire();
            set_path(
                &mut wire,
                &["simulation", "sobol_dimensions", "0", "lower_bound"],
                wire_float(lower),
            );
            let config = decode_and_validate_runtime(wire, &schema, true)?;
            let mut values = Vec::new();
            for u in [0.0, 0.25, 0.5, 0.75, 1.0] {
                let mut coords = [0.5; 6];
                coords[0] = u;
                values.push(config.evaluate_sobol_coordinates(&coords)?[0]);
            }
            assert!(values.iter().all(|v| v.is_finite()));
            assert!(values.windows(2).all(|pair| pair[0] < pair[1]));
            assert_eq!(values[0], lower);
            assert_eq!(values[4], 1.2);
            if lower == 0.3 {
                assert_eq!(values[2], midpoint);
                assert!((values[1] - 0.4242640687119285).abs() < 1e-15);
                assert!((values[3] - 0.848528137423857).abs() < 1e-15);
            } else {
                assert!((values[2] / midpoint - 1.0).abs() < 1e-12);
            }
        }
        let mut config = decode_and_validate_runtime(load_baseline_wire(), &schema, false)?;
        config.simulation.sobol_dimensions[0].lower_bound = 0.0;
        assert!(matches!(
            config.evaluate_sobol_coordinates(&[0.5; 6]),
            Err(ScenarioError::InvalidSobolInterval {
                transform_kind: SobolTransformKind::LogUniformInterval,
                ..
            })
        ));
        assert!(interpolate_log_exact_endpoints(0.0, 1.2, 0.5).is_nan());
        assert!(interpolate_log_exact_endpoints(0.3, f64::INFINITY, 0.5).is_nan());
        Ok(())
    }

    #[test]
    fn validate_sobol_image_extrema_catches_chain_ordering_and_chain_root_mutations() {
        let schema = load_schema();
        let k_605 = HASHES_PER_UNIT_DIFFICULTY / (605.0 * HASHES_PER_EXAHASH);

        // Case A: (u0=0.5, u1=0.0, u2=1.0) fails within the increment chain.
        let mut case_a = load_baseline_wire();
        set_path(
            &mut case_a,
            &["engine1_daa", "target_block_seconds"],
            wire_float(605.0),
        );
        set_path(
            &mut case_a,
            &["engine1_daa", "initial_equilibrium_hashrate_ehs"],
            wire_float(99.8),
        );
        set_path(
            &mut case_a,
            &["engine1_daa", "initial_difficulty"],
            wire_float(99.8 / k_605),
        );
        set_path(
            &mut case_a,
            &["engine1_daa", "equilibrium_hashrate_rel_tol"],
            wire_float(0.0072),
        );
        let a_2 = 99.9 / k_605 - 99.6;
        let b_2 = 100.4 / k_605 - 100.0;
        let dims_a = vec![
            make_sobol_dim(
                "d0-tau",
                "/engine1_daa/target_block_seconds",
                "uniform_interval",
                603.2,
                606.8,
            ),
            make_sobol_dim(
                "d1-heq",
                "/engine1_daa/initial_equilibrium_hashrate_ehs",
                "uniform_interval",
                99.6,
                100.0,
            ),
            make_sobol_dim(
                "d2-diff",
                "/engine1_daa/initial_difficulty",
                "positive_increment_above_previous",
                a_2,
                b_2,
            ),
        ];
        set_path(
            &mut case_a,
            &["simulation", "sobol_dimensions"],
            WireJsonValue::Array(dims_a),
        );
        let err_a = decode_and_validate_runtime(case_a, &schema, true).unwrap_err();
        assert!(
            matches!(
                err_a,
                ScenarioError::InvalidSobolTransformedImage {
                    ref unit_point_label,
                    ..
                } if unit_point_label == "sobol_increment_chain[mask=0x2]"
            ),
            "expected sobol_increment_chain[mask=0x2] failure, got {err_a:?}"
        );

        // Case B: the chain alone passes, but minimizing both the block interval and
        // equilibrium hashrate with maximum difficulty fails in the full DAA group.
        let mut case_b = load_baseline_wire();
        set_path(
            &mut case_b,
            &["engine1_daa", "target_block_seconds"],
            wire_float(605.0),
        );
        set_path(
            &mut case_b,
            &["engine1_daa", "initial_equilibrium_hashrate_ehs"],
            wire_float(100.0),
        );
        set_path(
            &mut case_b,
            &["engine1_daa", "initial_difficulty"],
            wire_float(100.0 / k_605),
        );
        set_path(
            &mut case_b,
            &["engine1_daa", "equilibrium_hashrate_rel_tol"],
            wire_float(0.0095),
        );
        let a_2_b = 99.8 / k_605 - 99.8;
        let b_2_b = 100.6 / k_605 - 100.2;
        let dims_b = vec![
            make_sobol_dim(
                "d0-tau",
                "/engine1_daa/target_block_seconds",
                "uniform_interval",
                602.0,
                608.0,
            ),
            make_sobol_dim(
                "d1-heq",
                "/engine1_daa/initial_equilibrium_hashrate_ehs",
                "uniform_interval",
                99.8,
                100.2,
            ),
            make_sobol_dim(
                "d2-diff",
                "/engine1_daa/initial_difficulty",
                "positive_increment_above_previous",
                a_2_b,
                b_2_b,
            ),
        ];
        set_path(
            &mut case_b,
            &["simulation", "sobol_dimensions"],
            WireJsonValue::Array(dims_b),
        );
        assert!(matches!(
            decode_and_validate_runtime(case_b, &schema, true),
            Err(ScenarioError::InvalidSobolTransformedImage { unit_point_label, cause })
                if unit_point_label == "engine1_daa[mask=0x4]"
                && matches!(*cause, ScenarioError::EquilibriumHashrateMismatch { .. })
        ));
    }

    fn build_chained_fleet_routing_wire(
        slope: f64,
        tol: f64,
        root_kind: &str,
        root_bounds: (f64, f64),
        nom_scale: f64,
        row_scale: f64,
    ) -> WireJsonValue {
        let mut wire = load_baseline_wire();
        set_path(
            &mut wire,
            &["engine3_pool_governance", "nominal_share_sum_tol"],
            wire_float(tol),
        );
        set_path(
            &mut wire,
            &["engine2_miners", "pool_routing_row_sum_tol"],
            wire_float(tol),
        );
        let pool_shares: Vec<(String, f64)> = wire
            .as_object()
            .expect("root")
            .get("engine3_pool_governance")
            .and_then(|g| g.as_object().ok())
            .and_then(|g| g.get("pools"))
            .and_then(|p| p.as_array().ok())
            .expect("pools")
            .iter()
            .map(|p| {
                let obj = p.as_object().expect("pool");
                let id = obj["pool_id"].as_str().expect("id").to_owned();
                let share = obj["nominal_share"].as_f64_finite().expect("share");
                (id, share)
            })
            .collect();

        for (p_idx, (_, share)) in pool_shares.iter().enumerate() {
            let p_str = p_idx.to_string();
            set_path(
                &mut wire,
                &["engine3_pool_governance", "pools", &p_str, "nominal_share"],
                wire_float(share * nom_scale),
            );
        }

        for (idx, (h, f)) in [(0.0727, 1.0), (0.5, 0.5), (0.49, 0.48), (170.0, 0.0)]
            .into_iter()
            .enumerate()
        {
            let i_str = idx.to_string();
            set_path(
                &mut wire,
                &[
                    "engine2_miners",
                    "cohorts",
                    &i_str,
                    "installed_hashrate_ehs",
                ],
                wire_float(h),
            );
            set_path(
                &mut wire,
                &[
                    "engine2_miners",
                    "cohorts",
                    &i_str,
                    "initial_active_fraction",
                ],
                wire_float(f),
            );
            let delta = slope * ((if idx == 1 { 1.0 } else { 0.0 }) - 0.27);
            for (pid, share) in &pool_shares {
                let adjusted = if pid == "foundry-usa" {
                    share + delta
                } else if matches!(pid.as_str(), "antpool" | "viabtc" | "f2pool") {
                    share - delta / 3.0
                } else {
                    *share
                };
                set_path(
                    &mut wire,
                    &[
                        "engine2_miners",
                        "cohorts",
                        &i_str,
                        "pool_routing_weights",
                        pid,
                    ],
                    wire_float(adjusted * row_scale),
                );
            }
        }
        let dims = vec![
            make_sobol_dim(
                "axis-0",
                "/engine2_miners/cohorts/2/initial_active_fraction",
                root_kind,
                root_bounds.0,
                root_bounds.1,
            ),
            make_sobol_dim(
                "axis-1",
                "/engine2_miners/cohorts/2/installed_hashrate_ehs",
                "positive_increment_above_previous",
                0.00999,
                0.01001,
            ),
            make_sobol_dim(
                "axis-2",
                "/engine2_miners/cohorts/1/initial_active_fraction",
                "positive_increment_above_previous",
                0.00999,
                0.01001,
            ),
        ];
        set_path(
            &mut wire,
            &["simulation", "sobol_dimensions"],
            WireJsonValue::Array(dims),
        );
        wire
    }

    #[test]
    fn certifies_safe_chained_fleet_routing_and_rejects_interior_and_tangent_images()
    -> Result<(), ScenarioError> {
        let schema = load_schema();

        // Safe paired control (max interior deviation ~0.000899 < 0.001) passes continuum certification,
        // both at unit sum and with tolerance-perturbed raw nominal (1.0008) / routing (0.9992) sums.
        let safe_wire = build_chained_fleet_routing_wire(
            0.0040,
            0.001,
            "uniform_interval",
            (0.0, 0.96),
            1.0,
            1.0,
        );
        let safe_cfg = decode_and_validate_runtime(safe_wire, &schema, true)?;
        assert!(
            safe_cfg
                .transform_sobol_point(&[0.25, 0.5, 0.5], &schema)
                .is_ok()
        );
        let safe_perturbed = build_chained_fleet_routing_wire(
            0.0036,
            0.001,
            "uniform_interval",
            (0.0, 0.96),
            1.0008,
            0.9992,
        );
        decode_and_validate_runtime(safe_perturbed, &schema, true)?;

        // Unsafe chained design (all 8 corners <= 0.000716 and midpoint 0.000855 pass, but
        // interior peak ~0.001079 > 0.001) is rejected at admission with an explicit interior point.
        let bad_wire = build_chained_fleet_routing_wire(
            0.0048,
            0.001,
            "uniform_interval",
            (0.0, 0.96),
            1.0,
            1.0,
        );
        let bad_err = decode_and_validate_runtime(bad_wire, &schema, true).unwrap_err();
        assert!(
            matches!(
                bad_err,
                ScenarioError::InvalidSobolTransformedImage { ref unit_point_label, ref cause }
                    if unit_point_label.starts_with("fleet_routing_and_pool_shares[interior=")
                    && matches!(**cause, ScenarioError::StepZeroRoutedShareMismatch { ref pool_id, .. } if pool_id == "foundry-usa")
            ),
            "expected interior StepZeroRoutedShareMismatch on foundry-usa, got {bad_err:?}"
        );

        // Log-uniform root with negative slope on foundry-usa (-D) balanced by +D/3 across three
        // other pools so routed_lo < s_bar_hi on foundry-usa is the unique violation channel.
        let log_safe = build_chained_fleet_routing_wire(
            -0.0036,
            0.001,
            "log_uniform_interval",
            (0.01, 0.96),
            1.0008,
            0.9992,
        );
        decode_and_validate_runtime(log_safe, &schema, true)?;

        let log_bad = build_chained_fleet_routing_wire(
            -0.0048,
            0.001,
            "log_uniform_interval",
            (0.01, 0.96),
            1.0,
            1.0,
        );
        let unguarded = decode_and_validate_runtime(log_bad.clone(), &schema, false)?;
        assert!(
            unguarded
                .transform_sobol_point(&[0.25, 0.5, 0.5], &schema)
                .is_ok()
        );
        let log_err = decode_and_validate_runtime(log_bad, &schema, true).unwrap_err();
        assert!(matches!(
            log_err,
            ScenarioError::InvalidSobolTransformedImage { ref unit_point_label, ref cause }
                if unit_point_label.starts_with("fleet_routing_and_pool_shares[interior=")
                && matches!(**cause, ScenarioError::StepZeroRoutedShareMismatch { ref pool_id, .. } if pool_id == "foundry-usa")
        ));

        // Razor-tangent ridge (nominal_share_sum_tol placed 1 ULP above the exact continuum peak
        // across an invariant ridge where axis-1 and axis-2 have near-machine-epsilon span) cannot
        // be certified by outward-rounded intervals and fails closed.
        let probe_cfg = decode_and_validate_runtime(
            build_chained_fleet_routing_wire(
                0.0042,
                0.001,
                "uniform_interval",
                (0.0, 0.96),
                1.0,
                1.0,
            ),
            &schema,
            false,
        )?;
        // Maximize actual decoded deviation over fine grid around x ~ 0.242 (u0 ~ 0.252) with u1=1, u2=1.
        let mut max_dev = 0.0_f64;
        for step in 0..=8000 {
            let u0 = 0.24 + 0.03 * (f64::from(step) / 8000.0);
            let pt_cfg = probe_cfg.transform_sobol_point(&[u0, 1.0, 1.0], &schema)?;
            let foundry_nom = pt_cfg
                .engine3_pool_governance
                .pools
                .iter()
                .find(|p| p.pool_id == "foundry-usa")
                .expect("foundry")
                .nominal_share;
            let foundry_routed =
                pt_cfg.engine3_pool_governance.initial_routed_pool_shares["foundry-usa"];
            max_dev = max_dev.max((foundry_routed - foundry_nom).abs());
        }
        let tangent_wire = build_chained_fleet_routing_wire(
            0.0042,
            max_dev.next_up(),
            "uniform_interval",
            (0.0, 0.96),
            1.0,
            1.0,
        );
        let tangent_err = decode_and_validate_runtime(tangent_wire, &schema, true).unwrap_err();
        assert!(
            matches!(
                tangent_err,
                ScenarioError::UncertifiedSobolConstraintImage {
                    constraint_group: "fleet_routing_and_pool_shares",
                    max_subdivisions,
                } if max_subdivisions > 0 && max_subdivisions <= MAX_SOBOL_INTERVAL_SUBDIVISIONS
            ),
            "expected fail-closed UncertifiedSobolConstraintImage, got {tangent_err:?}"
        );
        assert!(
            tangent_err
                .to_string()
                .contains("could not be certified across the continuous unit hypercube")
        );

        // Two-cohort fleet (split_end == 2, single split == 1) with delta spread across all five
        // non-Foundry pools so both upper (`+0.0022`) and lower (`-0.0022`) interior peaks pass
        // all 8 corners and u=0.5 while failing around u0 ~ 0.035 only via `rank < split`.
        for two_cohort_slope in [0.0022_f64, -0.0022_f64] {
            let mut two_wire = load_baseline_wire();
            set_path(
                &mut two_wire,
                &["engine3_pool_governance", "nominal_share_sum_tol"],
                wire_float(0.001),
            );
            set_path(
                &mut two_wire,
                &["engine2_miners", "pool_routing_row_sum_tol"],
                wire_float(0.001),
            );
            let base_cohorts = two_wire
                .as_object()
                .expect("root")
                .get("engine2_miners")
                .and_then(|m| m.as_object().ok())
                .and_then(|m| m.get("cohorts"))
                .and_then(|c| c.as_array().ok())
                .expect("cohorts")[..2]
                .to_vec();
            set_path(
                &mut two_wire,
                &["engine2_miners", "cohorts"],
                WireJsonValue::Array(base_cohorts),
            );
            let pool_shares: Vec<(String, f64)> = two_wire
                .as_object()
                .expect("root")
                .get("engine3_pool_governance")
                .and_then(|g| g.as_object().ok())
                .and_then(|g| g.get("pools"))
                .and_then(|p| p.as_array().ok())
                .expect("pools")
                .iter()
                .map(|p| {
                    let obj = p.as_object().expect("pool");
                    (
                        obj["pool_id"].as_str().expect("id").to_owned(),
                        obj["nominal_share"].as_f64_finite().expect("share"),
                    )
                })
                .collect();
            for (idx, (h, f)) in [(0.25, 0.4), (0.42, 0.44)].into_iter().enumerate() {
                let i_str = idx.to_string();
                set_path(
                    &mut two_wire,
                    &[
                        "engine2_miners",
                        "cohorts",
                        &i_str,
                        "installed_hashrate_ehs",
                    ],
                    wire_float(h),
                );
                set_path(
                    &mut two_wire,
                    &[
                        "engine2_miners",
                        "cohorts",
                        &i_str,
                        "initial_active_fraction",
                    ],
                    wire_float(f),
                );
                let delta = two_cohort_slope * ((if idx == 0 { 1.0 } else { 0.0 }) - 0.18);
                for (pid, share) in &pool_shares {
                    let adj = if pid == "foundry-usa" {
                        share + delta
                    } else {
                        share - delta / 5.0
                    };
                    set_path(
                        &mut two_wire,
                        &[
                            "engine2_miners",
                            "cohorts",
                            &i_str,
                            "pool_routing_weights",
                            pid,
                        ],
                        wire_float(adj),
                    );
                }
            }
            set_path(
                &mut two_wire,
                &["simulation", "sobol_dimensions"],
                WireJsonValue::Array(vec![
                    make_sobol_dim(
                        "c0-act",
                        "/engine2_miners/cohorts/0/initial_active_fraction",
                        "uniform_interval",
                        0.0,
                        0.80,
                    ),
                    make_sobol_dim(
                        "c1-inst",
                        "/engine2_miners/cohorts/1/installed_hashrate_ehs",
                        "positive_increment_above_previous",
                        0.0199,
                        0.0201,
                    ),
                    make_sobol_dim(
                        "c1-act",
                        "/engine2_miners/cohorts/1/initial_active_fraction",
                        "positive_increment_above_previous",
                        0.0199,
                        0.0201,
                    ),
                ]),
            );
            let two_err = decode_and_validate_runtime(two_wire, &schema, true).unwrap_err();
            assert!(
                matches!(
                    two_err,
                    ScenarioError::InvalidSobolTransformedImage { ref unit_point_label, ref cause }
                        if unit_point_label.starts_with("fleet_routing_and_pool_shares[interior=")
                        && matches!(**cause, ScenarioError::StepZeroRoutedShareMismatch { ref pool_id, .. } if pool_id == "foundry-usa")
                ),
                "expected 2-cohort interior mismatch for slope {two_cohort_slope}, got {two_err:?}"
            );
        }
        Ok(())
    }

    #[test]
    fn continuum_certification_reserves_runtime_float_margin_below_parity_tolerance()
    -> Result<(), ScenarioError> {
        let schema = load_schema();
        // One monotone axis (cohort 1 active fraction): the step-0 routed share is a Moebius
        // function of the axis, so the runtime maximum deviation sits at a vertex.
        let single_axis_wire = |tol: f64| {
            let mut wire = build_chained_fleet_routing_wire(
                0.002,
                tol,
                "uniform_interval",
                (0.0, 0.96),
                1.0,
                1.0,
            );
            set_path(
                &mut wire,
                &["simulation", "sobol_dimensions"],
                WireJsonValue::Array(vec![make_sobol_dim(
                    "c1-act",
                    "/engine2_miners/cohorts/1/initial_active_fraction",
                    "uniform_interval",
                    0.3,
                    0.7,
                )]),
            );
            wire
        };
        let probe = decode_and_validate_runtime(single_axis_wire(0.001), &schema, false)?;
        let mut dev_max = 0.0_f64;
        for u in [0.0, 1.0] {
            let image = probe.transform_sobol_point(&[u], &schema)?;
            for pool in &image.engine3_pool_governance.pools {
                let routed =
                    image.engine3_pool_governance.initial_routed_pool_shares[&pool.pool_id];
                dev_max = dev_max.max((routed - pool.nominal_share).abs());
            }
        }
        assert!(dev_max > 1.0e-4 && dev_max < 1.0e-3);

        // Tolerance 2^-38 above the runtime peak: every runtime row passes, but the peak lies
        // inside the reserved 2^-36 float margin, so certification fails closed.
        let tight = dev_max + SOBOL_PARITY_FLOAT_MARGIN / 4.0;
        let tight_err =
            decode_and_validate_runtime(single_axis_wire(tight), &schema, true).unwrap_err();
        assert!(
            matches!(
                tight_err,
                ScenarioError::UncertifiedSobolConstraintImage {
                    constraint_group: "fleet_routing_and_pool_shares",
                    max_subdivisions: MAX_SOBOL_INTERVAL_SUBDIVISIONS,
                }
            ),
            "expected fail-closed certification inside the float margin, got {tight_err:?}"
        );
        let unguarded = decode_and_validate_runtime(single_axis_wire(tight), &schema, false)?;
        for u in [0.0, 0.25, 0.5, 0.75, 1.0] {
            unguarded.transform_sobol_point(&[u], &schema)?;
        }

        // Tolerance 2^-33 above the peak clears the margin and certifies.
        let roomy = dev_max + 8.0 * SOBOL_PARITY_FLOAT_MARGIN;
        decode_and_validate_runtime(single_axis_wire(roomy), &schema, true)?;
        assert_eq!(SOBOL_PARITY_FLOAT_MARGIN, 1.0 / 68_719_476_736.0);
        Ok(())
    }
}
