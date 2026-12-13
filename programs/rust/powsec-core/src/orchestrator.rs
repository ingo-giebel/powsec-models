//! Six-stage single-path coupled simulation orchestrator and runtime cash, BTC inventory, and OTC
//! buffer conservation auditor (`CONCEPT.md` §§2.1–2.7, 3.1–3.2; `PSM-REQ-001`, `PSM-REQ-002`,
//! `PSM-REQ-004`, `PSM-REQ-007`; Gate `M2.3`).
//!
//! Within every step $t \to t + \Delta t$, the orchestrator executes the strictly ordered causal
//! pipeline (`Stage 0 -> Stage 1 -> Stage 2 -> Stage 3 -> Stage 4 -> Stage 5`) using isolated
//! `(path, stage, step)` `ChaCha20Rng` keys $K_{m,s,n}$ on stochastic stages `{0, 1, 2, 4, 5}`,
//! zero PRNG state on deterministic Stage 3, single-writer state slices, and explicit conservation
//! verification across all cash, BTC inventory, and OTC dealer buffer balances.

use crate::engine1::{Engine1State, Engine1StepOutput, advance_engine1_step};
use crate::engine2::{
    Engine2SettlementState, Engine2Stage3State, Engine2StepOutput, advance_engine2_step,
};
use crate::engine3::{
    Engine3RoutingState, Engine3SignalingState, Engine3StepOutput, advance_engine3_step,
};
use crate::engine4::{Engine4State, Engine4StepOutput, advance_engine4_step};
use crate::engine5::{Engine5State, Engine5StepOutput, advance_engine5_step};
use crate::rng::{RngStageId, SimulationError, StageId, StepStageRng};
use crate::scenario::{ScenarioConfig, SobolEstimand};
use crate::stage0::{Stage0State, Stage0StepOutput, advance_stage0_step};

/// Exact SI conversion from hours to seconds (`CONCEPT.md` §2: $\Delta t_{\text{sec}} = 3600 \Delta t_h$).
const SECONDS_PER_HOUR: f64 = 3_600.0;

/// Caller-supplied floating-point conservation tolerance policy (`PSM-REQ-002`; no `Default`
/// implementation and no hard-coded tolerance literals).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct ConservationTolerancePolicy {
    /// Absolute tolerance floor in `BTC` for BTC stock, mined reward, and OTC flow identities.
    pub btc_abs_tol: f64,
    /// Relative tolerance multiplier (dimensionless) scaled by step `BTC` magnitude.
    pub btc_rel_tol: f64,
    /// Absolute tolerance floor in `USD` for miner cash and corporate debt-waterfall identities.
    pub usd_abs_tol: f64,
    /// Relative tolerance multiplier (dimensionless) scaled by step `USD` magnitude.
    pub usd_rel_tol: f64,
}

impl ConservationTolerancePolicy {
    /// Validates that all caller-supplied conservation tolerances are finite and non-negative.
    ///
    /// # Errors
    ///
    /// Returns [`SimulationError::ConservationViolation`] if any tolerance field is negative or
    /// non-finite.
    pub fn validate(&self) -> Result<(), SimulationError> {
        let valid = self.btc_abs_tol.is_finite()
            && self.btc_abs_tol >= 0.0
            && self.btc_rel_tol.is_finite()
            && self.btc_rel_tol >= 0.0
            && self.usd_abs_tol.is_finite()
            && self.usd_abs_tol >= 0.0
            && self.usd_rel_tol.is_finite()
            && self.usd_rel_tol >= 0.0;
        if !valid {
            return Err(SimulationError::ConservationViolation {
                stage: StageId::Stage5Engine5Cascade,
                detail: "conservation tolerance policy fields must be finite and non-negative",
            });
        }
        Ok(())
    }

    fn allow_btc(&self, scale_btc: f64) -> f64 {
        self.btc_abs_tol + self.btc_rel_tol * libm::fabs(scale_btc)
    }

    fn allow_usd(&self, scale_usd: f64) -> f64 {
        self.usd_abs_tol + self.usd_rel_tol * libm::fabs(scale_usd)
    }
}

/// Complete Markov state vector $S_t$ for a single Monte Carlo trajectory (`CONCEPT.md` §2.1,
/// Table 1), partitioned across its single-writer subsystem slices.
#[derive(Debug, Clone, PartialEq)]
pub struct CoupledPathState {
    /// Stage 0 exogenous AI/HPC factor slice ($F_t$).
    pub stage0: Stage0State,
    /// Stage 1 consensus difficulty and epoch progress slice ($k_t, D_{k_t}, b_t, \tau_{\text{epoch},t}$).
    pub engine1: Engine1State,
    /// Stage 2 fluid-weight fee-market thermostat slice ($Q_{\text{mon},t}, Q_{\text{ins},t}, f_t, \hat{r}_{\text{fee},t}, \hat{r}_{\text{ins},t}, \pi^{\text{purged}}_t$).
    pub engine4: Engine4State,
    /// Stage 3 miner debt, BTC inventory, and equity index slice ($L^{\text{miner}}_{i,t}, B_{i,t}, E_{i,t}, E^{\max}_{i,t}$).
    pub engine2_stage3: Engine2Stage3State,
    /// Stage 5 post-settlement miner cash, insolvency, and active-fleet slice ($C_{i,t}, \iota_{i,t}, h^{\text{act}}_{i,t}$).
    pub engine2_settlement: Engine2SettlementState,
    /// Stage 4 rolling version-bit signaling window and lock-in slice ($\mathcal{G}_t, \Lambda^{\text{sf}}_t$).
    pub engine3_signaling: Engine3SignalingState,
    /// Stage 5 post-settlement pool shares and pre-activation filtering share ($s_{p,t}, \Phi^{\text{filter}}_t$).
    pub engine3_routing: Engine3RoutingState,
    /// Stage 5 market history, institutional stocks, OTC buffer, OU impact, and corporate treasuries.
    pub engine5: Engine5State,
}

impl CoupledPathState {
    /// Resets the complete Markov state vector $S_0$ from a validated [`ScenarioConfig`] according
    /// to the exact warm-up rules of `CONCEPT.md` §2.1 Table 1.
    ///
    /// # Errors
    ///
    /// Returns [`SimulationError`] if any subsystem slice fails domain initialization.
    pub fn from_scenario(scenario: &ScenarioConfig) -> Result<Self, SimulationError> {
        let stage0 = Stage0State::from_config(&scenario.exogenous_factors)?;
        let engine1 = Engine1State::from_config(&scenario.engine1_daa)?;
        let engine3_signaling =
            Engine3SignalingState::from_config(&scenario.engine3_pool_governance)?;
        let engine3_routing = Engine3RoutingState::initial_from_config(
            &scenario.engine2_miners,
            &scenario.engine3_pool_governance,
            engine3_signaling.soft_fork_active,
        )?;
        let engine4 = Engine4State::from_config(
            &scenario.engine4_fee_thermostat,
            engine3_signaling.soft_fork_active,
        )?;
        let engine2_stage3 = Engine2Stage3State::from_config(&scenario.engine2_miners)?;
        let engine2_settlement = Engine2SettlementState::from_config(&scenario.engine2_miners)?;
        let engine5 = Engine5State::from_config(
            &scenario.engine5_liquidity_cascade,
            scenario.simulation.time_step_hours,
            scenario.exogenous_factors.btc_vol_annual,
        )?;
        Ok(Self {
            stage0,
            engine1,
            engine4,
            engine2_stage3,
            engine2_settlement,
            engine3_signaling,
            engine3_routing,
            engine5,
        })
    }
}

/// Measured floating-point conservation residuals across all coupled balance sheets and flow
/// channels on a single simulated step (`CONCEPT.md` §§2.5, 2.7; Gate `M2.3`).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct StepConservationAudit {
    /// $|\sum_i \Delta B^{\text{mine}}_{i,t} - (K_t S_{\text{sub}} + R_{\text{fee},t})|$ when $H_t > 0$ (`BTC`).
    pub network_mined_btc_residual: f64,
    /// Reference network mined reward scale (`BTC`).
    pub network_mined_btc_scale: f64,
    /// $\max_i |(B_{i,t+\Delta t} - B_{i,t}) + \theta^{\text{sell,op}}_i \Delta B^{\text{mine}}_{i,t} + \Delta B^{\text{sell}}_{i,t} - \Delta B^{\text{mine}}_{i,t}|$ (`BTC`).
    pub max_miner_btc_inventory_residual: f64,
    /// Reference maximum cohort BTC inventory scale (`BTC`).
    pub max_miner_btc_inventory_scale: f64,
    /// $|(A^{\text{ETF}}_t - A^{\text{ETF}}_{t+\Delta t}) - Q^{\text{ETF,spot}}_t|$ (`BTC`).
    pub etf_spot_stock_residual: f64,
    /// $|(A^{\text{basis}}_t - A^{\text{basis}}_{t+\Delta t}) - Q^{\text{basis}}_t|$ (`BTC`).
    pub basis_stock_residual: f64,
    /// $\max_m |(B^{\text{corp}}_{m,t} - B^{\text{corp}}_{m,t+\Delta t}) - Q^{\text{corp}}_{m,t}|$ (`BTC`).
    pub max_corporate_btc_residual: f64,
    /// Reference institutional BTC stock scale (`BTC`).
    pub institutional_btc_stock_scale: f64,
    /// $|Q^{\text{elig}}_t - (Q^{\text{ETF,spot}}_t + Q^{\text{basis}}_t + \sum_m Q^{\text{corp}}_{m,t} + \sum_i \Delta B^{\text{sell}}_{i,t})|$ (`BTC`).
    pub eligible_flow_residual: f64,
    /// $|Q^{\text{raw}}_t - (Q^{\text{elig}}_t + Q^{\text{deriv}}_t)|$ (`BTC`).
    pub raw_flow_channel_residual: f64,
    /// $|Q^{\text{raw}}_t - (Q^{\text{lit}}_t + Q^{\text{OTC}}_t)|$ (`BTC`).
    pub raw_flow_venue_residual: f64,
    /// Reference raw BTC flow scale (`BTC`).
    pub raw_flow_btc_scale: f64,
    /// $|I_{\text{OTC},t+\Delta t} - (I_{\text{OTC},t} - \Delta I^{\text{replenished}}_{\text{OTC},t} + Q^{\text{OTC}}_t)|$ (`BTC`).
    pub otc_buffer_residual: f64,
    /// Reference OTC buffer capacity scale (`BTC`).
    pub otc_buffer_btc_scale: f64,
    /// $\max_i |(C_{i,t+\Delta t} - C_{i,t}) - \Delta C^{\text{accounted}}_{i,t}|$ (`USD`).
    pub max_miner_cash_residual_usd: f64,
    /// Reference maximum cohort USD cashflow/balance scale (`USD`).
    pub max_miner_cash_scale_usd: f64,
    /// $\max_m |(\Delta L^{\text{sec}}_{m,t} + \Delta L^{\text{conv}}_{m,t} + \Delta C^{\text{corp}}_{m,t}) - Q^{\text{corp}}_{m,t} P^{\text{exec}}_t|$ (`USD`).
    pub max_corporate_waterfall_residual_usd: f64,
    /// Reference maximum corporate USD debt/cash scale (`USD`).
    pub max_corporate_waterfall_scale_usd: f64,
}

impl StepConservationAudit {
    /// Returns the worst BTC conservation residual observed across all mined, inventory, ETF,
    /// basis, corporate, and flow-routing identities on this step (`BTC`).
    #[must_use]
    pub fn max_btc_residual(&self) -> f64 {
        self.network_mined_btc_residual
            .max(self.max_miner_btc_inventory_residual)
            .max(self.etf_spot_stock_residual)
            .max(self.basis_stock_residual)
            .max(self.max_corporate_btc_residual)
            .max(self.eligible_flow_residual)
            .max(self.raw_flow_channel_residual)
            .max(self.raw_flow_venue_residual)
    }

    /// Returns the worst USD conservation residual observed across all miner cash and corporate
    /// senior-secured-first debt waterfalls on this step (`USD`).
    #[must_use]
    pub fn max_usd_residual(&self) -> f64 {
        self.max_miner_cash_residual_usd
            .max(self.max_corporate_waterfall_residual_usd)
    }

    /// Verifies every BTC, OTC buffer, and USD cash/debt conservation identity against `policy`.
    ///
    /// # Errors
    ///
    /// Returns [`SimulationError::ConservationViolation`] naming the subsystem stage and violated
    /// identity if any residual exceeds `policy`.
    pub fn verify(&self, policy: &ConservationTolerancePolicy) -> Result<(), SimulationError> {
        policy.validate()?;
        if self.network_mined_btc_residual > policy.allow_btc(self.network_mined_btc_scale) {
            return Err(SimulationError::ConservationViolation {
                stage: StageId::Stage3Engine2Miners,
                detail: "sum of cohort gross mined BTC diverged from block subsidy plus fee revenue",
            });
        }
        if self.max_miner_btc_inventory_residual
            > policy.allow_btc(self.max_miner_btc_inventory_scale)
        {
            return Err(SimulationError::ConservationViolation {
                stage: StageId::Stage3Engine2Miners,
                detail: "cohort BTC treasury update diverged from retained mined BTC minus distressed sales",
            });
        }
        let inst_tol = policy.allow_btc(self.institutional_btc_stock_scale);
        if self.etf_spot_stock_residual > inst_tol {
            return Err(SimulationError::ConservationViolation {
                stage: StageId::Stage5Engine5Cascade,
                detail: "Spot ETF stock depletion diverged from Spot ETF redemption outflow",
            });
        }
        if self.basis_stock_residual > inst_tol {
            return Err(SimulationError::ConservationViolation {
                stage: StageId::Stage5Engine5Cascade,
                detail: "futures basis stock depletion diverged from basis unwind volume",
            });
        }
        if self.max_corporate_btc_residual > inst_tol {
            return Err(SimulationError::ConservationViolation {
                stage: StageId::Stage5Engine5Cascade,
                detail: "corporate BTC treasury depletion diverged from corporate forced sale volume",
            });
        }
        let flow_tol = policy.allow_btc(self.raw_flow_btc_scale);
        if self.eligible_flow_residual > flow_tol {
            return Err(SimulationError::ConservationViolation {
                stage: StageId::Stage5Engine5Cascade,
                detail: "OTC-eligible sell volume diverged from ETF + basis + corporate + miner sales",
            });
        }
        if self.raw_flow_channel_residual > flow_tol {
            return Err(SimulationError::ConservationViolation {
                stage: StageId::Stage5Engine5Cascade,
                detail: "raw BTC sell volume diverged from OTC-eligible plus derivatives volume",
            });
        }
        if self.raw_flow_venue_residual > flow_tol {
            return Err(SimulationError::ConservationViolation {
                stage: StageId::Stage5Engine5Cascade,
                detail: "raw BTC sell volume diverged from lit plus OTC-absorbed volume",
            });
        }
        if self.otc_buffer_residual > policy.allow_btc(self.otc_buffer_btc_scale) {
            return Err(SimulationError::ConservationViolation {
                stage: StageId::Stage5Engine5Cascade,
                detail: "OTC buffer closing inventory diverged from opening minus replenishment plus absorption",
            });
        }
        if self.max_miner_cash_residual_usd > policy.allow_usd(self.max_miner_cash_scale_usd) {
            return Err(SimulationError::ConservationViolation {
                stage: StageId::Stage5Engine5Cascade,
                detail: "post-settlement miner USD cash diverged from operating cashflows, revolver draws, and settled BTC sales",
            });
        }
        if self.max_corporate_waterfall_residual_usd
            > policy.allow_usd(self.max_corporate_waterfall_scale_usd)
        {
            return Err(SimulationError::ConservationViolation {
                stage: StageId::Stage5Engine5Cascade,
                detail: "corporate senior-secured-first debt and cash waterfall diverged from settled BTC proceeds",
            });
        }
        Ok(())
    }
}

/// Complete six-stage step execution trace and verified conservation audit (`CONCEPT.md` §2.1).
#[derive(Debug, Clone, PartialEq)]
pub struct CoupledStepReport {
    /// Zero-based Monte Carlo trajectory index $m$.
    pub path_index: u64,
    /// Zero-based step index $n \in \{0, \dots, N_{\text{steps}} - 1\}$.
    pub step_index: u64,
    /// Executed step duration in hours ($\Delta t_h$, or `final_step_hours` on step $N_{\text{steps}} - 1$).
    pub step_hours: f64,
    /// Stage 0 exogenous shock and Brownian-bridge excursion outputs.
    pub stage0: Stage0StepOutput,
    /// Stage 1 consensus DAA, block count, and security outputs.
    pub stage1_engine1: Engine1StepOutput,
    /// Stage 2 fluid-weight fee clearing, backlog purge, and eviction outputs.
    pub stage2_engine4: Engine4StepOutput,
    /// Stage 3 deterministic miner accounting, financing, and dispatch outputs.
    pub stage3_engine2: Engine2StepOutput,
    /// Stage 4 block-winner pool concentration and soft-fork signaling outputs.
    pub stage4_engine3: Engine3StepOutput,
    /// Stage 5 liquidity cascade, execution settlement, and fleet/routing commit outputs.
    pub stage5_engine5: Engine5StepOutput,
    /// Verified per-step BTC, OTC buffer, and USD cash/debt conservation audit.
    pub conservation: StepConservationAudit,
}

/// Scalar risk and conservation summary accumulated across a complete simulated trajectory
/// (`CONCEPT.md` §§2.1–2.7, 3.2).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct PathTrajectorySummary {
    /// Zero-based Monte Carlo trajectory index $m$.
    pub path_index: u64,
    /// Number of steps executed across the horizon ($N_{\text{steps}}$).
    pub steps_executed: u64,
    /// Step-zero active fleet hashrate $H_0 > 0$ (`EH/s`).
    pub initial_active_hashrate_ehs: f64,
    /// Terminal committed active fleet hashrate $H_T \ge 0$ (`EH/s`).
    pub terminal_active_hashrate_ehs: f64,
    /// Minimum active fleet hashrate $\min_{0 \le t \le T} H_t$ (`EH/s`).
    pub min_active_hashrate_ehs: f64,
    /// Minimum active-to-initial hashrate ratio $\min_{0 \le t \le T} (H_t / H_0)$.
    pub min_active_hashrate_fraction: f64,
    /// True iff $\min_{0 \le t \le T} (H_t / H_0) < \theta_{\text{crit}}$ (`sobol_critical_hashrate_fraction`).
    pub hashrate_survival_exceeded: bool,
    /// Number of difficulty retarget epochs completed during the trajectory.
    pub completed_epochs_count: u64,
    /// Maximum realized wall-clock duration among completed epochs (`None` if zero retargets fired).
    pub max_completed_epoch_duration_seconds: Option<f64>,
    /// Maximum epoch duration in seconds across both completed retargets and open elapsed epoch time.
    pub peak_epoch_duration_seconds: f64,
    /// Step-zero log-price $X_0 = \ln P_0$.
    pub initial_log_btc_price: f64,
    /// Terminal closing log-price $X_T$.
    pub terminal_log_btc_price: f64,
    /// Terminal closing spot BTC price $P_T > 0$ (`USD/BTC`).
    pub terminal_spot_btc_price_usd: f64,
    /// Running peak closing/opening log-price $\max_{0 \le t \le T} X_t$.
    pub peak_log_btc_price: f64,
    /// Maximum peak-to-trough closing log-price drawdown $\max_{0 \le t \le T} (X^{\max}_t - X_t) \ge 0$.
    pub max_log_price_drawdown: f64,
    /// Maximum peak-to-trough log-price drawdown including intra-step Brownian-bridge excursions.
    pub max_intrastep_exogenous_log_drawdown: f64,
    /// Cumulative blocks mined across all steps.
    pub total_blocks_mined: u64,
    /// Cumulative transaction fee revenue across all steps (`BTC`).
    pub total_fee_revenue_btc: f64,
    /// Terminal count of permanently insolvent miner cohorts ($\sum_i \iota_{i,T}$).
    pub permanently_insolvent_cohorts: usize,
    /// Terminal absorbing soft-fork activation state ($\Lambda^{\text{sf}}_T$).
    pub soft_fork_activated: bool,
    /// Worst BTC conservation residual across all steps (`BTC`).
    pub max_btc_conservation_residual: f64,
    /// Worst OTC buffer conservation residual across all steps (`BTC`).
    pub max_otc_conservation_residual: f64,
    /// Worst USD cash/debt conservation residual across all steps (`USD`).
    pub max_usd_conservation_residual: f64,
}

impl PathTrajectorySummary {
    /// Evaluates the scalar risk functional $g_m(\mathbf{u})$ selected by `estimand` for RQMC Sobol
    /// global sensitivity decomposition (`CONCEPT.md` §3.2).
    #[must_use]
    pub fn sobol_estimand_value(&self, estimand: SobolEstimand) -> f64 {
        match estimand {
            SobolEstimand::HashrateSurvivalExceedance => {
                if self.hashrate_survival_exceeded {
                    1.0
                } else {
                    0.0
                }
            }
            SobolEstimand::PeakEpochDurationSeconds => self.peak_epoch_duration_seconds,
            SobolEstimand::MaxLogPriceDrawdown => self.max_log_price_drawdown,
        }
    }
}

/// Executes one complete six-stage causal step (`Stage 0 -> Stage 5`) on `state` for
/// `(path_index, step_index)` and verifies all cash, BTC inventory, and OTC buffer conservation
/// laws against `conservation_policy` (`CONCEPT.md` §§2.1–2.7).
///
/// # Guarantees
///
/// - Executes stages in the exact causal order `0 -> 1 -> 2 -> 3 -> 4 -> 5`, deriving isolated
///   256-bit `ChaCha20Rng` keys $K_{m,s,n}$ for stochastic stages `{0, 1, 2, 4, 5}` and passing no
///   PRNG stream to deterministic Stage 3.
/// - Uses `scenario.simulation.final_step_hours` on step `scenario.simulation.total_steps - 1` and
///   `scenario.simulation.time_step_hours` on all earlier steps.
/// - Audits all 11 cash, BTC inventory, flow-routing, and OTC buffer conservation identities before
///   returning [`CoupledStepReport`].
///
/// # Caller requirements
///
/// - `scenario` must be a validated [`ScenarioConfig`] and `state` must be initialized from
///   [`CoupledPathState::from_scenario`] (or advanced by prior sequential steps).
/// - `step_index` must satisfy `step_index < scenario.simulation.total_steps`.
///
/// # Errors
///
/// Returns [`SimulationError`] if `step_index >= scenario.simulation.total_steps`, if any stage
/// violates a work ceiling (`max_blocks_per_step`, `max_step_rng_words`) or domain precondition, or
/// if any conservation residual exceeds `conservation_policy`.
///
/// # Cancellation and commit point
///
/// Operates exclusively on caller-owned in-memory `state` without external I/O. If an error occurs,
/// execution aborts immediately and returns the typed [`SimulationError`].
///
/// # Non-guarantees
///
/// Does not perform multi-path parallel `rayon` orchestration or RQMC Sobol aggregation (`Gate M2.4`).
///
/// # Examples
///
/// ```no_run
/// use std::path::Path;
/// use powsec_core::dataset::DatasetVerificationPolicy;
/// use powsec_core::orchestrator::{
///     ConservationTolerancePolicy, CoupledPathState, advance_coupled_step,
/// };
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
/// let verified = load_verified_scenario_file(
///     Path::new("."),
///     "configuration/fixtures/valid-calm-stationary-no-treasury.json",
///     &policy,
/// )?;
/// let mut state = CoupledPathState::from_scenario(&verified.config)?;
/// let tol = ConservationTolerancePolicy {
///     btc_abs_tol: 1.0e-9,
///     btc_rel_tol: 1.0e-12,
///     usd_abs_tol: 1.0e-4,
///     usd_rel_tol: 1.0e-12,
/// };
/// let report = advance_coupled_step(&verified.config, &mut state, 0, 0, &tol)?;
/// assert_eq!(report.step_index, 0);
/// # Ok(())
/// # }
/// ```
pub fn advance_coupled_step(
    scenario: &ScenarioConfig,
    state: &mut CoupledPathState,
    path_index: u64,
    step_index: u64,
    conservation_policy: &ConservationTolerancePolicy,
) -> Result<CoupledStepReport, SimulationError> {
    conservation_policy.validate()?;
    if step_index >= scenario.simulation.total_steps {
        return Err(SimulationError::InvalidStepDurationHours { step_hours: 0.0 });
    }
    let step_hours = if step_index + 1 == scenario.simulation.total_steps {
        scenario.simulation.final_step_hours
    } else {
        scenario.simulation.time_step_hours
    };
    if !step_hours.is_finite() || step_hours <= 0.0 {
        return Err(SimulationError::InvalidStepDurationHours { step_hours });
    }
    let step_seconds = step_hours * SECONDS_PER_HOUR;

    // Snapshot opening balances for exact post-step conservation verification.
    let opening_btc_price_usd = state.engine5.spot_btc_price_usd;
    let prev_exo_btc_price_usd = state.engine5.prev_exo_btc_price_usd;
    let opening_active_cohorts = state.engine2_settlement.active_hashrates_vec();
    let opening_active_total_ehs = state.engine2_settlement.total_active_hashrate_ehs();
    let opening_idle_solvent_ehs = state
        .engine2_settlement
        .total_idle_solvent_hashrate_ehs(&scenario.engine2_miners);
    let opening_soft_fork_active = state.engine3_signaling.soft_fork_active;
    let opening_filter_share = state.engine3_routing.pre_activation_filter_share;

    let opening_miner_btc: Vec<f64> = state
        .engine2_stage3
        .cohorts
        .iter()
        .map(|c| c.btc_treasury)
        .collect();
    let opening_miner_debt: Vec<f64> = state
        .engine2_stage3
        .cohorts
        .iter()
        .map(|c| c.revolver_debt_usd)
        .collect();
    let opening_miner_cash: Vec<f64> = state
        .engine2_settlement
        .cohorts
        .iter()
        .map(|c| c.cash_usd)
        .collect();
    let opening_miner_insolvent: Vec<bool> = state
        .engine2_settlement
        .cohorts
        .iter()
        .map(|c| c.permanently_insolvent)
        .collect();

    let opening_etf_aum_btc = state.engine5.etf_aum_btc;
    let opening_basis_stock_btc = state.engine5.basis_stock_btc;
    let opening_otc_used_btc = state.engine5.otc_inventory_used_btc;
    let opening_corp_btc: Vec<f64> = state
        .engine5
        .corporate_treasuries
        .iter()
        .map(|t| t.btc_holdings)
        .collect();
    let opening_corp_sec_debt: Vec<f64> = state
        .engine5
        .corporate_treasuries
        .iter()
        .map(|t| t.secured_debt_usd)
        .collect();
    let opening_corp_conv_debt: Vec<f64> = state
        .engine5
        .corporate_treasuries
        .iter()
        .map(|t| t.convertible_debt_usd)
        .collect();
    let opening_corp_cash: Vec<f64> = state
        .engine5
        .corporate_treasuries
        .iter()
        .map(|t| t.corporate_cash_usd)
        .collect();

    let master_seed = &scenario.simulation.master_seed;
    let max_rng_words = scenario.simulation.max_step_rng_words;

    // Stage 0: Exogenous bivariate Merton jump-diffusion & jump-segmented Brownian-bridge low.
    let mut rng_s0 = StepStageRng::new(
        master_seed,
        path_index,
        RngStageId::Stage0Exogenous,
        step_index,
        max_rng_words,
    );
    let out0 = advance_stage0_step(
        &scenario.exogenous_factors,
        &mut state.stage0,
        opening_btc_price_usd,
        prev_exo_btc_price_usd,
        step_hours,
        &mut rng_s0,
    )?;

    // Stage 1: Engine 1 discrete 2016-block DAA & conditional exponential arrival splitting.
    let mut rng_s1 = StepStageRng::new(
        master_seed,
        path_index,
        RngStageId::Stage1Engine1Daa,
        step_index,
        max_rng_words,
    );
    let out1 = advance_engine1_step(
        &scenario.engine1_daa,
        &mut state.engine1,
        opening_active_total_ehs,
        opening_idle_solvent_ehs,
        step_seconds,
        scenario.simulation.max_blocks_per_step,
        &mut rng_s1,
    )?;

    // Stage 2: Engine 4 fluid-weight priority fee clearing, purge, and eviction.
    let mut rng_s2 = StepStageRng::new(
        master_seed,
        path_index,
        RngStageId::Stage2Engine4Fees,
        step_index,
        max_rng_words,
    );
    let out2 = advance_engine4_step(
        &scenario.engine4_fee_thermostat,
        &mut state.engine4,
        out1.blocks_mined,
        opening_soft_fork_active,
        scenario
            .engine3_pool_governance
            .soft_fork_signaling
            .inscription_fee_loss_fraction,
        opening_filter_share,
        step_seconds,
        &mut rng_s2,
    )?;

    // Stage 3: Engine 2 deterministic miner accounting, revolver draw, BTC sale sizing & dispatch.
    let out3 = advance_engine2_step(
        &scenario.engine2_miners,
        &scenario.engine1_daa,
        &mut state.engine2_stage3,
        &state.engine2_settlement,
        step_hours,
        out1.blocks_mined,
        state.engine1.equilibrium_hashrate_ehs,
        out2.total_fee_revenue_btc,
        state.engine4.expected_total_fee_btc_per_block,
        out0.exo_btc_price_usd,
        out0.non_overlapping_exo_btc_log_return,
        out0.closing_ai_equity_factor,
        out0.ai_equity_log_return,
    )?;

    // Stage 4: Engine 3 current-step block-winner pool governance & version-bit signaling.
    let mut rng_s4 = StepStageRng::new(
        master_seed,
        path_index,
        RngStageId::Stage4Engine3Governance,
        step_index,
        max_rng_words,
    );
    let opening_pool_shares_ref = state.engine3_routing.pool_shares.as_deref();
    let out4 = advance_engine3_step(
        &scenario.engine2_miners,
        &scenario.engine3_pool_governance,
        &mut state.engine3_signaling,
        &opening_active_cohorts,
        opening_pool_shares_ref,
        out1.blocks_mined,
        state.engine4.expected_inscription_fee_btc_per_block,
        &mut rng_s4,
    )?;

    // Stage 5: Engine 5 liquidity cascade, execution settlement, and post-settlement fleet/routing commit.
    let mut rng_s5 = StepStageRng::new(
        master_seed,
        path_index,
        RngStageId::Stage5Engine5Cascade,
        step_index,
        max_rng_words,
    );
    let out5 = advance_engine5_step(
        &scenario.engine5_liquidity_cascade,
        &scenario.engine2_miners,
        &scenario.engine3_pool_governance,
        scenario.exogenous_factors.btc_vol_annual,
        &mut state.engine5,
        &state.engine2_stage3,
        &out3,
        &mut state.engine2_settlement,
        out4.closing_soft_fork_active,
        &mut state.engine3_routing,
        step_index,
        step_hours,
        out0.exo_btc_price_usd,
        out0.non_overlapping_exo_btc_log_return,
        out0.intra_step_relative_drawdown,
        &mut rng_s5,
    )?;

    // Compute and verify exact step-level BTC, OTC, and USD conservation identities.
    let expected_network_mined_btc = if opening_active_total_ehs > 0.0 {
        f64::from(out1.blocks_mined) * scenario.engine1_daa.block_subsidy_btc
            + out2.total_fee_revenue_btc
    } else {
        0.0
    };
    let network_mined_btc_residual =
        libm::fabs(out3.total_gross_mined_btc - expected_network_mined_btc);

    let mut max_miner_btc_inventory_residual = 0.0_f64;
    let mut max_miner_btc_inventory_scale = 0.0_f64;
    let mut max_miner_cash_residual_usd = 0.0_f64;
    let mut max_miner_cash_scale_usd = 0.0_f64;

    for ((((b_open, debt_open), cash_open), insolv_open), ((s3_post, s3_out), s5_post)) in
        opening_miner_btc
            .iter()
            .zip(opening_miner_debt.iter())
            .zip(opening_miner_cash.iter())
            .zip(opening_miner_insolvent.iter())
            .zip(
                state
                    .engine2_stage3
                    .cohorts
                    .iter()
                    .zip(out3.cohorts.iter())
                    .zip(state.engine2_settlement.cohorts.iter()),
            )
    {
        let b_close = s3_post.btc_treasury;
        let debt_close = s3_post.revolver_debt_usd;
        let cash_close = s5_post.cash_usd;

        let btc_lhs = (b_close - *b_open) + s3_out.operating_sold_btc + s3_out.distressed_btc_sale;
        let btc_res = libm::fabs(btc_lhs - s3_out.gross_mined_btc);
        max_miner_btc_inventory_residual = max_miner_btc_inventory_residual.max(btc_res);
        max_miner_btc_inventory_scale = max_miner_btc_inventory_scale
            .max(libm::fabs(*b_open))
            .max(libm::fabs(b_close))
            .max(s3_out.gross_mined_btc);

        let debt_delta = debt_close - *debt_open;
        let expected_cash_delta = if *insolv_open {
            0.0
        } else {
            s3_out.operating_btc_proceeds_usd
                + s3_out.net_energy_cashflow_usd
                + s3_out.ai_hpc_net_cashflow_usd
                - s3_out.fixed_opex_and_debt_service_usd
                + debt_delta
                + s3_out.distressed_btc_sale * out5.execution_btc_price_usd
        };
        let actual_cash_delta = cash_close - *cash_open;
        let cash_res = libm::fabs(actual_cash_delta - expected_cash_delta);
        max_miner_cash_residual_usd = max_miner_cash_residual_usd.max(cash_res);
        max_miner_cash_scale_usd = max_miner_cash_scale_usd
            .max(libm::fabs(*cash_open))
            .max(libm::fabs(cash_close))
            .max(libm::fabs(expected_cash_delta));
    }

    let etf_spot_stock_residual =
        libm::fabs((opening_etf_aum_btc - state.engine5.etf_aum_btc) - out5.q_etf_spot_btc);
    let basis_stock_residual =
        libm::fabs((opening_basis_stock_btc - state.engine5.basis_stock_btc) - out5.q_basis_btc);

    let mut max_corporate_btc_residual = 0.0_f64;
    let mut max_corporate_waterfall_residual_usd = 0.0_f64;
    let mut max_corporate_waterfall_scale_usd = 0.0_f64;
    let mut max_corp_btc_scale = 0.0_f64;

    for ((((b_open, sec_open), conv_open), cash_open), (t_close, t_out)) in opening_corp_btc
        .iter()
        .zip(opening_corp_sec_debt.iter())
        .zip(opening_corp_conv_debt.iter())
        .zip(opening_corp_cash.iter())
        .zip(
            state
                .engine5
                .corporate_treasuries
                .iter()
                .zip(out5.treasuries.iter()),
        )
    {
        let corp_btc_res = libm::fabs((*b_open - t_close.btc_holdings) - t_out.btc_sold);
        max_corporate_btc_residual = max_corporate_btc_residual.max(corp_btc_res);
        max_corp_btc_scale = max_corp_btc_scale.max(*b_open);

        let sec_repaid = *sec_open - t_close.secured_debt_usd;
        let conv_repaid = *conv_open - t_close.convertible_debt_usd;
        let cash_added = t_close.corporate_cash_usd - *cash_open;
        let expected_proceeds = t_out.btc_sold * out5.execution_btc_price_usd;
        let waterfall_res = libm::fabs((sec_repaid + conv_repaid + cash_added) - expected_proceeds);
        max_corporate_waterfall_residual_usd =
            max_corporate_waterfall_residual_usd.max(waterfall_res);
        max_corporate_waterfall_scale_usd = max_corporate_waterfall_scale_usd
            .max(*sec_open + *conv_open + *cash_open)
            .max(t_close.corporate_cash_usd)
            .max(expected_proceeds);
    }

    let institutional_btc_stock_scale = opening_etf_aum_btc
        .max(opening_basis_stock_btc)
        .max(max_corp_btc_scale);

    let summed_eligible = out5.q_etf_spot_btc
        + out5.q_basis_btc
        + out5.q_corp_total_btc
        + out3.total_distressed_btc_sales;
    let eligible_flow_residual = libm::fabs(out5.q_eligible_btc - summed_eligible);
    let raw_flow_channel_residual =
        libm::fabs(out5.q_raw_btc - (out5.q_eligible_btc + out5.q_deriv_total_btc));
    let raw_flow_venue_residual =
        libm::fabs(out5.q_raw_btc - (out5.q_lit_btc + out5.q_otc_absorbed_btc));
    let otc_buffer_residual = libm::fabs(
        state.engine5.otc_inventory_used_btc
            - (opening_otc_used_btc - out5.otc_replenished_btc + out5.q_otc_absorbed_btc),
    );
    let otc_buffer_btc_scale = scenario
        .engine5_liquidity_cascade
        .otc_max_inventory_btc
        .max(opening_otc_used_btc)
        .max(out5.q_otc_absorbed_btc);

    let conservation = StepConservationAudit {
        network_mined_btc_residual,
        network_mined_btc_scale: expected_network_mined_btc,
        max_miner_btc_inventory_residual,
        max_miner_btc_inventory_scale,
        etf_spot_stock_residual,
        basis_stock_residual,
        max_corporate_btc_residual,
        institutional_btc_stock_scale,
        eligible_flow_residual,
        raw_flow_channel_residual,
        raw_flow_venue_residual,
        raw_flow_btc_scale: out5.q_raw_btc.max(summed_eligible),
        otc_buffer_residual,
        otc_buffer_btc_scale,
        max_miner_cash_residual_usd,
        max_miner_cash_scale_usd,
        max_corporate_waterfall_residual_usd,
        max_corporate_waterfall_scale_usd,
    };
    conservation.verify(conservation_policy)?;

    Ok(CoupledStepReport {
        path_index,
        step_index,
        step_hours,
        stage0: out0,
        stage1_engine1: out1,
        stage2_engine4: out2,
        stage3_engine2: out3,
        stage4_engine3: out4,
        stage5_engine5: out5,
        conservation,
    })
}

/// Simulates a complete single Monte Carlo trajectory $m$ (`path_index`) across `steps_to_run`
/// steps (`1..=scenario.simulation.total_steps`) from freshly reset state $S_0$, verifying all
/// conservation laws on every step and returning the final [`CoupledPathState`] and
/// [`PathTrajectorySummary`].
///
/// # Guarantees
///
/// - Resets $S_0$ identically from `scenario` via [`CoupledPathState::from_scenario`] before step `0`.
/// - Verifies `conservation_policy` at every step and tracks all three [`SobolEstimand`] functionals
///   (`hashrate_survival_exceedance`, `peak_epoch_duration_seconds`, `max_log_price_drawdown`).
///
/// # Caller requirements
///
/// - `scenario` must be a validated [`ScenarioConfig`].
/// - `max_steps` (`Option<u64>`) when `Some(n)` limits execution to `n.min(total_steps)` steps for
///   bounded horizon tests; pass `None` to execute the full `scenario.simulation.total_steps` horizon.
///
/// # Errors
///
/// Propagates any [`SimulationError`] returned by state initialization, stage execution, work-budget
/// guards, or conservation verification.
///
/// # Cancellation and commit point
///
/// Pure in-memory simulation; aborts immediately on the first step returning [`SimulationError`].
///
/// # Non-guarantees
///
/// Executes a single path on the calling thread; parallel `rayon` multi-path orchestration belongs
/// to `Gate M2.4`.
///
/// # Examples
///
/// ```no_run
/// use std::path::Path;
/// use powsec_core::dataset::DatasetVerificationPolicy;
/// use powsec_core::orchestrator::{ConservationTolerancePolicy, simulate_single_path};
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
/// let verified = load_verified_scenario_file(
///     Path::new("."),
///     "configuration/fixtures/valid-calm-stationary-no-treasury.json",
///     &policy,
/// )?;
/// let tol = ConservationTolerancePolicy {
///     btc_abs_tol: 1.0e-9,
///     btc_rel_tol: 1.0e-12,
///     usd_abs_tol: 1.0e-4,
///     usd_rel_tol: 1.0e-12,
/// };
/// let (_final_state, summary) = simulate_single_path(&verified.config, 0, Some(12), &tol)?;
/// assert_eq!(summary.steps_executed, 12);
/// # Ok(())
/// # }
/// ```
pub fn simulate_single_path(
    scenario: &ScenarioConfig,
    path_index: u64,
    max_steps: Option<u64>,
    conservation_policy: &ConservationTolerancePolicy,
) -> Result<(CoupledPathState, PathTrajectorySummary), SimulationError> {
    conservation_policy.validate()?;
    let mut state = CoupledPathState::from_scenario(scenario)?;
    let steps_to_run = max_steps.map_or(scenario.simulation.total_steps, |cap| {
        cap.min(scenario.simulation.total_steps)
    });

    let initial_active_ehs = state.engine2_settlement.total_active_hashrate_ehs();
    if !initial_active_ehs.is_finite() || initial_active_ehs <= 0.0 {
        return Err(SimulationError::InvalidMinerState {
            detail: "step-zero active fleet hashrate H_0 must be finite and strictly positive",
        });
    }

    let mut min_active_ehs = initial_active_ehs;
    let mut completed_epochs_count = 0_u64;
    let mut max_completed_epoch_sec: Option<f64> = None;
    let mut peak_epoch_sec = state.engine1.epoch_elapsed_seconds;

    let initial_log_price = state.engine5.log_btc_price;
    let mut peak_log_price = initial_log_price;
    let mut max_log_drawdown = 0.0_f64;
    let mut max_intrastep_log_drawdown = 0.0_f64;

    let mut total_blocks_mined = 0_u64;
    let mut total_fee_revenue_btc = 0.0_f64;
    let mut max_btc_res = 0.0_f64;
    let mut max_otc_res = 0.0_f64;
    let mut max_usd_res = 0.0_f64;

    for step_idx in 0..steps_to_run {
        let opening_log_price = state.engine5.log_btc_price;
        let report = advance_coupled_step(
            scenario,
            &mut state,
            path_index,
            step_idx,
            conservation_policy,
        )?;

        // Intra-step Brownian-bridge trough log-price relative to running peak prior to step close.
        let intrastep_trough_log = opening_log_price + report.stage0.intra_step_log_minimum;
        max_intrastep_log_drawdown =
            max_intrastep_log_drawdown.max((peak_log_price - intrastep_trough_log).max(0.0));

        let closing_log_price = report.stage5_engine5.closing_log_btc_price;
        peak_log_price = peak_log_price.max(closing_log_price);
        let close_dd = (peak_log_price - closing_log_price).max(0.0);
        max_log_drawdown = max_log_drawdown.max(close_dd);
        max_intrastep_log_drawdown = max_intrastep_log_drawdown.max(close_dd);

        let committed_active = report.stage5_engine5.committed_active_fleet_hashrate_ehs;
        min_active_ehs = min_active_ehs.min(committed_active);

        for retarget in &report.stage1_engine1.retargets {
            completed_epochs_count += 1;
            max_completed_epoch_sec = Some(
                max_completed_epoch_sec.map_or(retarget.realized_epoch_seconds, |prev| {
                    prev.max(retarget.realized_epoch_seconds)
                }),
            );
            peak_epoch_sec = peak_epoch_sec.max(retarget.realized_epoch_seconds);
        }
        peak_epoch_sec = peak_epoch_sec.max(state.engine1.epoch_elapsed_seconds);

        total_blocks_mined += u64::from(report.stage1_engine1.blocks_mined);
        total_fee_revenue_btc += report.stage2_engine4.total_fee_revenue_btc;
        max_btc_res = max_btc_res.max(report.conservation.max_btc_residual());
        max_otc_res = max_otc_res.max(report.conservation.otc_buffer_residual);
        max_usd_res = max_usd_res.max(report.conservation.max_usd_residual());
    }

    let min_active_fraction = min_active_ehs / initial_active_ehs;
    let hashrate_survival_exceeded =
        min_active_fraction < scenario.simulation.sobol_critical_hashrate_fraction;
    let permanently_insolvent_cohorts = state
        .engine2_settlement
        .cohorts
        .iter()
        .filter(|c| c.permanently_insolvent)
        .count();

    let summary = PathTrajectorySummary {
        path_index,
        steps_executed: steps_to_run,
        initial_active_hashrate_ehs: initial_active_ehs,
        terminal_active_hashrate_ehs: state.engine2_settlement.total_active_hashrate_ehs(),
        min_active_hashrate_ehs: min_active_ehs,
        min_active_hashrate_fraction: min_active_fraction,
        hashrate_survival_exceeded,
        completed_epochs_count,
        max_completed_epoch_duration_seconds: max_completed_epoch_sec,
        peak_epoch_duration_seconds: peak_epoch_sec,
        initial_log_btc_price: initial_log_price,
        terminal_log_btc_price: state.engine5.log_btc_price,
        terminal_spot_btc_price_usd: state.engine5.spot_btc_price_usd,
        peak_log_btc_price: peak_log_price,
        max_log_price_drawdown: max_log_drawdown,
        max_intrastep_exogenous_log_drawdown: max_intrastep_log_drawdown,
        total_blocks_mined,
        total_fee_revenue_btc,
        permanently_insolvent_cohorts,
        soft_fork_activated: state.engine3_signaling.soft_fork_active,
        max_btc_conservation_residual: max_btc_res,
        max_otc_conservation_residual: max_otc_res,
        max_usd_conservation_residual: max_usd_res,
    };
    Ok((state, summary))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn validates_conservation_policy_and_detects_each_violation_branch() {
        let bad_policy = ConservationTolerancePolicy {
            btc_abs_tol: -1.0,
            btc_rel_tol: 0.0,
            usd_abs_tol: 0.0,
            usd_rel_tol: 0.0,
        };
        assert!(matches!(
            bad_policy.validate(),
            Err(SimulationError::ConservationViolation { .. })
        ));

        let policy = ConservationTolerancePolicy {
            btc_abs_tol: 1.0e-9,
            btc_rel_tol: 1.0e-12,
            usd_abs_tol: 1.0e-4,
            usd_rel_tol: 1.0e-12,
        };
        let zero_audit = StepConservationAudit {
            network_mined_btc_residual: 0.0,
            network_mined_btc_scale: 10.0,
            max_miner_btc_inventory_residual: 0.0,
            max_miner_btc_inventory_scale: 100.0,
            etf_spot_stock_residual: 0.0,
            basis_stock_residual: 0.0,
            max_corporate_btc_residual: 0.0,
            institutional_btc_stock_scale: 1_000.0,
            eligible_flow_residual: 0.0,
            raw_flow_channel_residual: 0.0,
            raw_flow_venue_residual: 0.0,
            raw_flow_btc_scale: 50.0,
            otc_buffer_residual: 0.0,
            otc_buffer_btc_scale: 500.0,
            max_miner_cash_residual_usd: 0.0,
            max_miner_cash_scale_usd: 1_000_000.0,
            max_corporate_waterfall_residual_usd: 0.0,
            max_corporate_waterfall_scale_usd: 1_000_000.0,
        };
        assert_eq!(zero_audit.verify(&policy), Ok(()));
        assert_eq!(zero_audit.max_btc_residual(), 0.0);
        assert_eq!(zero_audit.max_usd_residual(), 0.0);

        let mut cases = Vec::new();
        let mut a = zero_audit;
        a.network_mined_btc_residual = 1.0e-3;
        cases.push(a);

        let mut a = zero_audit;
        a.max_miner_btc_inventory_residual = 1.0e-3;
        cases.push(a);

        let mut a = zero_audit;
        a.etf_spot_stock_residual = 1.0e-3;
        cases.push(a);

        let mut a = zero_audit;
        a.basis_stock_residual = 1.0e-3;
        cases.push(a);

        let mut a = zero_audit;
        a.max_corporate_btc_residual = 1.0e-3;
        cases.push(a);

        let mut a = zero_audit;
        a.eligible_flow_residual = 1.0e-3;
        cases.push(a);

        let mut a = zero_audit;
        a.raw_flow_channel_residual = 1.0e-3;
        cases.push(a);

        let mut a = zero_audit;
        a.raw_flow_venue_residual = 1.0e-3;
        cases.push(a);

        let mut a = zero_audit;
        a.otc_buffer_residual = 1.0e-3;
        cases.push(a);

        let mut a = zero_audit;
        a.max_miner_cash_residual_usd = 10.0;
        cases.push(a);

        let mut a = zero_audit;
        a.max_corporate_waterfall_residual_usd = 10.0;
        cases.push(a);

        for broken in cases {
            assert!(matches!(
                broken.verify(&policy),
                Err(SimulationError::ConservationViolation { .. })
            ));
        }
    }
}
