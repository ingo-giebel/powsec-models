//! Six-stage single-path coupled simulation orchestrator and runtime cash, BTC inventory, and OTC
//! buffer conservation auditor (`CONCEPT.md` §§2.1–2.7, 3.1–3.2; `PSM-REQ-001`, `PSM-REQ-002`,
//! `PSM-REQ-004`, `PSM-REQ-007`; Gate `M2.3`).
//!
//! Within every step $t \to t + \Delta t$, the orchestrator executes the strictly ordered causal
//! pipeline (`Stage 0 -> Stage 1 -> Stage 2 -> Stage 3 -> Stage 4 -> Stage 5`) using isolated
//! `(path, stage, step)` `ChaCha20Rng` keys $K_{m,s,n}$ on stochastic stages `{0, 1, 2, 4, 5}`,
//! zero PRNG state on deterministic Stage 3, single-writer state slices, and explicit conservation
//! verification across all cash, BTC inventory, and OTC dealer buffer balances.

use core::fmt;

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
use crate::scenario::{ExogenousFactorsConfig, ScenarioConfig, SobolEstimand};
use crate::stage0::{
    ConditionedJumpPosterior, ConditionedSubstepShock, Stage0State, Stage0StepOutput,
    advance_stage0_closed_equity_step, advance_stage0_conditioned_step_with_posterior,
    advance_stage0_step,
};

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
    /// Terminal count of corporate treasuries with zero secondary-market equity.
    pub wiped_out_corporate_treasuries: usize,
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

/// Opening balance snapshot for the 11 step-level BTC, OTC, and USD conservation identities.
pub(crate) struct ConservationOpeningSnapshot {
    miner_btc: Vec<f64>,
    miner_debt: Vec<f64>,
    miner_cash: Vec<f64>,
    miner_insolvent: Vec<bool>,
    etf_aum_btc: f64,
    basis_stock_btc: f64,
    otc_used_btc: f64,
    corp_btc: Vec<f64>,
    corp_sec_debt: Vec<f64>,
    corp_conv_debt: Vec<f64>,
    corp_cash: Vec<f64>,
}

impl ConservationOpeningSnapshot {
    pub(crate) fn capture(state: &CoupledPathState) -> Self {
        Self {
            miner_btc: state
                .engine2_stage3
                .cohorts
                .iter()
                .map(|c| c.btc_treasury)
                .collect(),
            miner_debt: state
                .engine2_stage3
                .cohorts
                .iter()
                .map(|c| c.revolver_debt_usd)
                .collect(),
            miner_cash: state
                .engine2_settlement
                .cohorts
                .iter()
                .map(|c| c.cash_usd)
                .collect(),
            miner_insolvent: state
                .engine2_settlement
                .cohorts
                .iter()
                .map(|c| c.permanently_insolvent)
                .collect(),
            etf_aum_btc: state.engine5.etf_aum_btc,
            basis_stock_btc: state.engine5.basis_stock_btc,
            otc_used_btc: state.engine5.otc_inventory_used_btc,
            corp_btc: state
                .engine5
                .corporate_treasuries
                .iter()
                .map(|t| t.btc_holdings)
                .collect(),
            corp_sec_debt: state
                .engine5
                .corporate_treasuries
                .iter()
                .map(|t| t.secured_debt_usd)
                .collect(),
            corp_conv_debt: state
                .engine5
                .corporate_treasuries
                .iter()
                .map(|t| t.convertible_debt_usd)
                .collect(),
            corp_cash: state
                .engine5
                .corporate_treasuries
                .iter()
                .map(|t| t.corporate_cash_usd)
                .collect(),
        }
    }

    #[allow(clippy::too_many_arguments)]
    pub(crate) fn compute_and_verify(
        &self,
        scenario: &ScenarioConfig,
        state: &CoupledPathState,
        out1: &Engine1StepOutput,
        out2: &Engine4StepOutput,
        out3: &Engine2StepOutput,
        out5: &Engine5StepOutput,
        conservation_policy: &ConservationTolerancePolicy,
    ) -> Result<StepConservationAudit, SimulationError> {
        let expected_network_mined_btc = f64::from(out1.blocks_mined)
            * scenario.engine1_daa.block_subsidy_btc
            + out2.total_fee_revenue_btc;
        let network_mined_btc_residual =
            libm::fabs(out3.total_gross_mined_btc - expected_network_mined_btc);

        let mut max_miner_btc_inventory_residual = 0.0_f64;
        let mut max_miner_btc_inventory_scale = 0.0_f64;
        let mut max_miner_cash_residual_usd = 0.0_f64;
        let mut max_miner_cash_scale_usd = 0.0_f64;

        for ((((b_open, debt_open), cash_open), insolv_open), ((s3_post, s3_out), s5_post)) in self
            .miner_btc
            .iter()
            .zip(self.miner_debt.iter())
            .zip(self.miner_cash.iter())
            .zip(self.miner_insolvent.iter())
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

            let btc_lhs =
                (b_close - *b_open) + s3_out.operating_sold_btc + s3_out.distressed_btc_sale;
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
            libm::fabs((self.etf_aum_btc - state.engine5.etf_aum_btc) - out5.q_etf_spot_btc);
        let basis_stock_residual =
            libm::fabs((self.basis_stock_btc - state.engine5.basis_stock_btc) - out5.q_basis_btc);

        let mut max_corporate_btc_residual = 0.0_f64;
        let mut max_corporate_waterfall_residual_usd = 0.0_f64;
        let mut max_corporate_waterfall_scale_usd = 0.0_f64;
        let mut max_corp_btc_scale = 0.0_f64;

        for ((((b_open, sec_open), conv_open), cash_open), (t_close, t_out)) in self
            .corp_btc
            .iter()
            .zip(self.corp_sec_debt.iter())
            .zip(self.corp_conv_debt.iter())
            .zip(self.corp_cash.iter())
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
            let waterfall_res =
                libm::fabs((sec_repaid + conv_repaid + cash_added) - expected_proceeds);
            max_corporate_waterfall_residual_usd =
                max_corporate_waterfall_residual_usd.max(waterfall_res);
            max_corporate_waterfall_scale_usd = max_corporate_waterfall_scale_usd
                .max(*sec_open + *conv_open + *cash_open)
                .max(t_close.corporate_cash_usd)
                .max(expected_proceeds);
        }

        let institutional_btc_stock_scale = self
            .etf_aum_btc
            .max(state.engine5.etf_aum_btc)
            .max(self.basis_stock_btc)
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
                - (self.otc_used_btc - out5.otc_replenished_btc + out5.q_otc_absorbed_btc),
        );
        let otc_buffer_btc_scale = scenario
            .engine5_liquidity_cascade
            .otc_max_inventory_btc
            .max(self.otc_used_btc)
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
            raw_flow_btc_scale: libm::fabs(out5.q_raw_btc)
                .max(libm::fabs(summed_eligible))
                .max(libm::fabs(out5.q_etf_spot_btc)),
            otc_buffer_residual,
            otc_buffer_btc_scale,
            max_miner_cash_residual_usd,
            max_miner_cash_scale_usd,
            max_corporate_waterfall_residual_usd,
            max_corporate_waterfall_scale_usd,
        };
        conservation.verify(conservation_policy)?;
        Ok(conservation)
    }
}

// Shared six-stage causal execution core (`Stage 0 -> Stage 5`) and 11-identity conservation
// audit parameterized solely over the Stage 0 exogenous shock driver.
fn advance_coupled_step_with_stage0<TStage0, F>(
    scenario: &ScenarioConfig,
    state: &mut CoupledPathState,
    path_index: u64,
    step_index: u64,
    conservation_policy: &ConservationTolerancePolicy,
    run_stage0: F,
) -> Result<(CoupledStepReport, TStage0), SimulationError>
where
    F: FnOnce(
        &ExogenousFactorsConfig,
        &mut Stage0State,
        f64,
        f64,
        f64,
    ) -> Result<(Stage0StepOutput, TStage0), SimulationError>,
{
    conservation_policy.validate()?;
    if step_index >= scenario.simulation.total_steps {
        return Err(SimulationError::InvalidStepDurationHours { step_hours: 0.0 });
    }
    let step_hours = if step_index + 1 == scenario.simulation.total_steps {
        scenario.simulation.final_step_hours
    } else {
        scenario.simulation.time_step_hours
    };
    // Stage 0 enforces `step_hours` in `(0, 24]` before any state mutation or PRNG draw.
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

    let snapshot = ConservationOpeningSnapshot::capture(state);

    let master_seed = &scenario.simulation.master_seed;
    let max_rng_words = scenario.simulation.max_step_rng_words;

    // Stage 0: Caller-selected exogenous shock driver (unconditional, conditioned, closed-equity,
    // or precomputed window substep).
    let (out0, stage0_aux) = run_stage0(
        &scenario.exogenous_factors,
        &mut state.stage0,
        opening_btc_price_usd,
        prev_exo_btc_price_usd,
        step_hours,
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
    let conservation = snapshot.compute_and_verify(
        scenario,
        state,
        &out1,
        &out2,
        &out3,
        &out5,
        conservation_policy,
    )?;

    Ok((
        CoupledStepReport {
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
        },
        stage0_aux,
    ))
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
/// Operates exclusively on caller-owned in-memory `state` without external I/O. If an error occurs
/// on a later stage, earlier stages may already have mutated `state` and execution aborts
/// immediately returning the typed [`SimulationError`].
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
    let master_seed = &scenario.simulation.master_seed;
    let max_rng_words = scenario.simulation.max_step_rng_words;
    let (report, ()) = advance_coupled_step_with_stage0(
        scenario,
        state,
        path_index,
        step_index,
        conservation_policy,
        |cfg, s0, open_btc, prev_exo, dt_h| {
            let mut rng_s0 = StepStageRng::new(
                master_seed,
                path_index,
                RngStageId::Stage0Exogenous,
                step_index,
                max_rng_words,
            );
            let out0 = advance_stage0_step(cfg, s0, open_btc, prev_exo, dt_h, &mut rng_s0)?;
            Ok((out0, ()))
        },
    )?;
    Ok(report)
}

/// Executes one six-stage coupled step under the `M3` Regime 2 single-step conditional Stage 0
/// law given `observed_ai_log_return`, returning both the [`CoupledStepReport`] and certified
/// [`ConditionedJumpPosterior`].
///
/// # Guarantees
///
/// - Executes stages in the exact causal order `0 -> 1 -> 2 -> 3 -> 4 -> 5`, certifying the
///   per-observation conditional jump posterior before any Stage 0 PRNG draw and using isolated
///   streams $K_{m,s,n}$ for stochastic stages `{0, 1, 2, 4, 5}`.
/// - Audits all 11 cash, BTC inventory, flow-routing, and OTC buffer conservation identities before
///   returning.
///
/// # Caller requirements
///
/// - `scenario` must be validated, `state` initialized via [`CoupledPathState::from_scenario`] (or
///   advanced sequentially), `step_index < scenario.simulation.total_steps`, and
///   `observed_ai_log_return` finite.
///
/// # Errors
///
/// Propagates any [`SimulationError`] from step bounds, posterior certification, stage execution,
/// or conservation checks.
///
/// # Cancellation and commit point
///
/// Operates exclusively in memory on `state`. If Stage 0 fails, `state` is unchanged; if a later
/// stage fails, earlier stages may already have mutated `state`.
///
/// # Non-guarantees
///
/// Does not perform multi-substep window conditioning (`K > 1`); use
/// [`crate::stage0::sample_conditioned_window_substeps`] paired with
/// [`advance_coupled_precomputed_stage0_step_with_window_open`] for multi-substep windows.
///
/// # Examples
///
/// ```no_run
/// use std::path::Path;
/// use powsec_core::dataset::DatasetVerificationPolicy;
/// use powsec_core::orchestrator::{
///     ConservationTolerancePolicy, CoupledPathState, advance_coupled_conditioned_step,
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
/// let (report, _posterior) = advance_coupled_conditioned_step(&verified.config, &mut state, 0, 0, -0.01, &tol)?;
/// assert_eq!(report.stage0.ai_equity_log_return, -0.01);
/// # Ok(())
/// # }
/// ```
pub fn advance_coupled_conditioned_step(
    scenario: &ScenarioConfig,
    state: &mut CoupledPathState,
    path_index: u64,
    step_index: u64,
    observed_ai_log_return: f64,
    conservation_policy: &ConservationTolerancePolicy,
) -> Result<(CoupledStepReport, ConditionedJumpPosterior), SimulationError> {
    let master_seed = &scenario.simulation.master_seed;
    let max_rng_words = scenario.simulation.max_step_rng_words;
    advance_coupled_step_with_stage0(
        scenario,
        state,
        path_index,
        step_index,
        conservation_policy,
        |cfg, s0, open_btc, prev_exo, dt_h| {
            let mut rng_s0 = StepStageRng::new(
                master_seed,
                path_index,
                RngStageId::Stage0Exogenous,
                step_index,
                max_rng_words,
            );
            advance_stage0_conditioned_step_with_posterior(
                cfg,
                s0,
                open_btc,
                prev_exo,
                dt_h,
                observed_ai_log_return,
                &mut rng_s0,
            )
        },
    )
}

/// Executes one six-stage coupled step for a closed US equity session (`ai_market_open == false`),
/// advancing 24/7 BTC spot under its unconditional Merton law while holding `ai_equity_factor`
/// constant at its last open-session close without evaluating the discarded AI return or `exp`.
///
/// # Guarantees
///
/// - Uses the exact same Stage 0 BTC shock, jump count, bridge minimum, and PRNG draw sequence as
///   [`advance_coupled_step`], while setting `ai_equity_log_return == 0.0` and holding
///   `state.stage0.ai_equity_factor` unchanged.
/// - Runs Stages 1–5 and all 11 conservation audits identically to [`advance_coupled_step`].
///
/// # Caller requirements
///
/// - `scenario` must be validated, `state` initialized via [`CoupledPathState::from_scenario`] (or
///   advanced sequentially), and `step_index < scenario.simulation.total_steps`.
///
/// # Errors
///
/// Propagates any [`SimulationError`] from step bounds, stage execution, or conservation checks.
///
/// # Cancellation and commit point
///
/// Operates exclusively in memory on `state`. If Stage 0 fails, `state` is unchanged; if a later
/// stage fails, earlier stages may already have mutated `state`.
///
/// # Non-guarantees
///
/// Does not verify externally that `step_index` belongs to a NYSE/NASDAQ holiday or weekend; use
/// `powsec_core::hindcast::load_verified_regime2_conditioning_schedule` for empirical calendar binding.
///
/// # Examples
///
/// ```no_run
/// use std::path::Path;
/// use powsec_core::dataset::DatasetVerificationPolicy;
/// use powsec_core::orchestrator::{
///     ConservationTolerancePolicy, CoupledPathState, advance_coupled_closed_equity_step,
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
/// let report = advance_coupled_closed_equity_step(&verified.config, &mut state, 0, 0, &tol)?;
/// assert_eq!(report.stage0.ai_equity_log_return, 0.0);
/// # Ok(())
/// # }
/// ```
pub fn advance_coupled_closed_equity_step(
    scenario: &ScenarioConfig,
    state: &mut CoupledPathState,
    path_index: u64,
    step_index: u64,
    conservation_policy: &ConservationTolerancePolicy,
) -> Result<CoupledStepReport, SimulationError> {
    let master_seed = &scenario.simulation.master_seed;
    let max_rng_words = scenario.simulation.max_step_rng_words;
    let (report, ()) = advance_coupled_step_with_stage0(
        scenario,
        state,
        path_index,
        step_index,
        conservation_policy,
        |cfg, s0, open_btc, prev_exo, dt_h| {
            let mut rng_s0 = StepStageRng::new(
                master_seed,
                path_index,
                RngStageId::Stage0Exogenous,
                step_index,
                max_rng_words,
            );
            let out0 =
                advance_stage0_closed_equity_step(cfg, s0, open_btc, prev_exo, dt_h, &mut rng_s0)?;
            Ok((out0, ()))
        },
    )?;
    Ok(report)
}

/// Executes one six-stage coupled step using a precomputed [`ConditionedSubstepShock`] for Stage 0
/// and running Stages 1–5 plus all 11 conservation checks identically to [`advance_coupled_step`].
///
/// # Guarantees
///
/// - Verifies that `shock` matches `(scenario.simulation.master_seed, path_index, step_index,
///   dt_h)` and satisfies `shock.rng_words_consumed() <= scenario.simulation.max_step_rng_words`
///   before mutating any state.
/// - Runs Stages 1–5 and all 11 conservation audits identically to [`advance_coupled_step`].
///
/// # Caller requirements
///
/// - `shock` must have been produced by [`crate::stage0::sample_conditioned_window_substeps`] for
///   the exact `(scenario.simulation.master_seed, path_index, step_index, step_hours)`.
///
/// # Errors
///
/// Returns [`SimulationError::InvalidExogenousState`] on seed/path/step/duration mismatch,
/// [`SimulationError::StepRngWordBudgetExceeded`] if `shock.rng_words_consumed()` exceeds the
/// scenario ceiling, or any [`SimulationError`] from stage execution or conservation checks.
///
/// # Cancellation and commit point
///
/// Operates exclusively in memory on `state`. Replay-identity and budget checks execute before any
/// mutation; if a later stage fails, earlier stages may already have mutated `state`.
///
/// # Non-guarantees
///
/// Does not pin the terminal substep's AI factor directly to `window_opening * exp(y_window)`; use
/// [`advance_coupled_precomputed_stage0_step_with_window_open`] when multi-substep exact terminal
/// factor pinning is required before Engine 2 runs.
///
/// # Examples
///
/// ```no_run
/// use std::path::Path;
/// use powsec_core::dataset::DatasetVerificationPolicy;
/// use powsec_core::orchestrator::{
///     ConservationTolerancePolicy, CoupledPathState, advance_coupled_precomputed_stage0_step,
/// };
/// use powsec_core::scenario::{ScenarioLoaderPolicy, load_verified_scenario_file};
/// use powsec_core::stage0::{
///     ConditionedWindowSamplingPolicy, sample_conditioned_window_substeps,
/// };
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
/// let cfg = &verified.config;
/// let (shocks, _) = sample_conditioned_window_substeps(
///     &cfg.exogenous_factors,
///     &cfg.simulation.master_seed,
///     0,
///     0,
///     1,
///     cfg.simulation.time_step_hours,
///     -0.01,
///     ConditionedWindowSamplingPolicy {
///         max_substeps_in_window: 24,
///         max_step_rng_words: cfg.simulation.max_step_rng_words,
///     },
/// )?;
/// let mut state = CoupledPathState::from_scenario(cfg)?;
/// let tol = ConservationTolerancePolicy {
///     btc_abs_tol: 1.0e-9,
///     btc_rel_tol: 1.0e-12,
///     usd_abs_tol: 1.0e-4,
///     usd_rel_tol: 1.0e-12,
/// };
/// let report = advance_coupled_precomputed_stage0_step(cfg, &mut state, 0, 0, &shocks[0], &tol)?;
/// assert_eq!(report.step_index, 0);
/// # Ok(())
/// # }
/// ```
pub fn advance_coupled_precomputed_stage0_step(
    scenario: &ScenarioConfig,
    state: &mut CoupledPathState,
    path_index: u64,
    step_index: u64,
    shock: &ConditionedSubstepShock,
    conservation_policy: &ConservationTolerancePolicy,
) -> Result<CoupledStepReport, SimulationError> {
    advance_coupled_precomputed_stage0_step_with_window_open(
        scenario,
        state,
        path_index,
        step_index,
        shock,
        None,
        conservation_policy,
    )
}

/// Variant of [`advance_coupled_precomputed_stage0_step`] that forwards an optional
/// `window_opening_ai_equity_factor` into
/// [`ConditionedSubstepShock::apply_to_marks_with_window_open`] so terminal substeps commit
/// `window_opening * exp(y_window)` (with log-domain fallback) directly before Stage 3
/// (`Engine 2`) executes.
///
/// # Guarantees
///
/// - Enforces all replay-identity (`master_seed`, `ExogenousFactorsConfig` generative law,
///   `path_index`, `step_index`, `step_hours`), word-budget, and Stage 1–5 conservation guarantees
///   of [`advance_coupled_precomputed_stage0_step`].
///
/// # Caller requirements
///
/// - Supply the exact `state.stage0.ai_equity_factor` observed immediately prior to substep `0` of
///   the conditioning window (or `None`).
///
/// # Errors
///
/// Propagates all [`SimulationError`] variants from [`advance_coupled_precomputed_stage0_step`]
/// and [`ConditionedSubstepShock::apply_to_marks_with_window_open`].
///
/// # Cancellation and commit point
///
/// Replay-identity, budget, and window-opening checks execute before mutating `state`; if a later
/// stage fails, earlier stages may already have mutated `state`.
///
/// # Non-guarantees
///
/// Does not verify externally that `window_opening_ai_equity_factor` equals the actual factor
/// observed at substep `0` of the window.
///
/// # Examples
///
/// ```no_run
/// use std::path::Path;
/// use powsec_core::dataset::DatasetVerificationPolicy;
/// use powsec_core::orchestrator::{
///     ConservationTolerancePolicy, CoupledPathState,
///     advance_coupled_precomputed_stage0_step_with_window_open,
/// };
/// use powsec_core::scenario::{ScenarioLoaderPolicy, load_verified_scenario_file};
/// use powsec_core::stage0::{
///     ConditionedWindowSamplingPolicy, sample_conditioned_window_substeps,
/// };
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
/// let cfg = &verified.config;
/// let (shocks, _) = sample_conditioned_window_substeps(
///     &cfg.exogenous_factors,
///     &cfg.simulation.master_seed,
///     0,
///     0,
///     1,
///     cfg.simulation.time_step_hours,
///     -0.01,
///     ConditionedWindowSamplingPolicy {
///         max_substeps_in_window: 24,
///         max_step_rng_words: cfg.simulation.max_step_rng_words,
///     },
/// )?;
/// let mut state = CoupledPathState::from_scenario(cfg)?;
/// let win_open = state.stage0.ai_equity_factor;
/// let tol = ConservationTolerancePolicy {
///     btc_abs_tol: 1.0e-9,
///     btc_rel_tol: 1.0e-12,
///     usd_abs_tol: 1.0e-4,
///     usd_rel_tol: 1.0e-12,
/// };
/// let report = advance_coupled_precomputed_stage0_step_with_window_open(
///     cfg, &mut state, 0, 0, &shocks[0], Some(win_open), &tol,
/// )?;
/// assert_eq!(report.stage0.closing_ai_equity_factor, win_open * libm::exp(-0.01));
/// # Ok(())
/// # }
/// ```
pub fn advance_coupled_precomputed_stage0_step_with_window_open(
    scenario: &ScenarioConfig,
    state: &mut CoupledPathState,
    path_index: u64,
    step_index: u64,
    shock: &ConditionedSubstepShock,
    window_opening_ai_equity_factor: Option<f64>,
    conservation_policy: &ConservationTolerancePolicy,
) -> Result<CoupledStepReport, SimulationError> {
    let master_seed = scenario.simulation.master_seed;
    let max_words = scenario.simulation.max_step_rng_words;
    let (report, ()) = advance_coupled_step_with_stage0(
        scenario,
        state,
        path_index,
        step_index,
        conservation_policy,
        |cfg, s0, open_btc, prev_exo, dt_h| {
            if !(dt_h > 0.0 && dt_h <= 24.0) {
                return Err(SimulationError::InvalidStepDurationHours { step_hours: dt_h });
            }
            if shock.master_seed() != master_seed {
                return Err(SimulationError::InvalidExogenousState {
                    detail: "precomputed shock master_seed does not match scenario",
                });
            }
            if !shock.matches_exogenous_config(cfg) {
                return Err(SimulationError::InvalidExogenousState {
                    detail: "precomputed shock exogenous Stage 0 configuration does not match scenario",
                });
            }
            if shock.path_index() != path_index {
                return Err(SimulationError::InvalidExogenousState {
                    detail: "precomputed shock path_index does not match requested path",
                });
            }
            if shock.step_index() != step_index {
                return Err(SimulationError::InvalidExogenousState {
                    detail: "precomputed shock step_index does not match requested step",
                });
            }
            if shock.step_hours() != dt_h {
                return Err(SimulationError::InvalidExogenousState {
                    detail: "precomputed shock step_hours does not match scenario step duration",
                });
            }
            if shock.rng_words_consumed() > u128::from(max_words) {
                return Err(SimulationError::StepRngWordBudgetExceeded {
                    path_index,
                    stage: StageId::Stage0Exogenous,
                    step_index,
                    words_consumed: shock.rng_words_consumed(),
                    max_step_rng_words: max_words,
                });
            }
            let out0 = shock.apply_to_marks_with_window_open(
                s0,
                open_btc,
                prev_exo,
                window_opening_ai_equity_factor,
            )?;
            Ok((out0, ()))
        },
    )?;
    Ok(report)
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
    simulate_single_path_detailed(scenario, path_index, max_steps, conservation_policy)
        .map_err(|err| err.source)
}

/// A trajectory error located at initialization or at a specific simulation step.
#[derive(Debug, Clone, PartialEq)]
pub struct PathSimulationFailure {
    /// Zero-based trajectory index.
    pub path_index: u64,
    /// Zero-based step index, or `None` for errors before the step loop.
    pub step_index: Option<u64>,
    /// Original simulation error.
    pub source: SimulationError,
}

impl fmt::Display for PathSimulationFailure {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "path {} failed ", self.path_index)?;
        match self.step_index {
            Some(step) => write!(f, "at step {step}: {}", self.source),
            None => write!(f, "before step 0: {}", self.source),
        }
    }
}

impl std::error::Error for PathSimulationFailure {
    fn source(&self) -> Option<&(dyn std::error::Error + 'static)> {
        Some(&self.source)
    }
}

/// Simulates one trajectory, preserving the path and step of the first failure.
///
/// # Guarantees
///
/// Starts from fresh state, checks conservation at each step, and returns the same final state
/// and summary as [`simulate_single_path`] on success.
///
/// # Caller requirements
///
/// Supply a validated scenario, a zero-based path index, and a conservation policy. `max_steps`
/// can shorten but not extend the scenario horizon.
///
/// # Errors
///
/// Returns [`PathSimulationFailure`] with no step for policy or state initialization errors and
/// the zero-based step for any error from [`advance_coupled_step`].
///
/// # Cancellation and commit point
///
/// Runs synchronously without a cancellation hook. State and summary are returned only after all
/// requested steps succeed; an error discards the partial trajectory.
///
/// # Non-guarantees
///
/// Does not schedule other paths or persist checkpoints.
///
/// # Examples
///
/// ```
/// use powsec_core::orchestrator::{ConservationTolerancePolicy, simulate_single_path_detailed};
/// use powsec_core::scenario::ScenarioConfig;
/// # fn run(config: &ScenarioConfig, policy: &ConservationTolerancePolicy) {
/// if let Err(failure) = simulate_single_path_detailed(config, 7, None, policy) {
///     assert_eq!(failure.path_index, 7);
/// }
/// # }
/// ```
pub fn simulate_single_path_detailed(
    scenario: &ScenarioConfig,
    path_index: u64,
    max_steps: Option<u64>,
    conservation_policy: &ConservationTolerancePolicy,
) -> Result<(CoupledPathState, PathTrajectorySummary), PathSimulationFailure> {
    let before_steps = |source| PathSimulationFailure {
        path_index,
        step_index: None,
        source,
    };
    conservation_policy.validate().map_err(before_steps)?;
    let mut state = CoupledPathState::from_scenario(scenario).map_err(before_steps)?;
    let steps_to_run = max_steps.map_or(scenario.simulation.total_steps, |cap| {
        cap.min(scenario.simulation.total_steps)
    });

    let initial_active_ehs = state.engine2_settlement.total_active_hashrate_ehs();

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
        )
        .map_err(|source| PathSimulationFailure {
            path_index,
            step_index: Some(step_idx),
            source,
        })?;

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
        wiped_out_corporate_treasuries: state
            .engine5
            .corporate_treasuries
            .iter()
            .filter(|t| t.corporate_equity_usd == 0.0)
            .count(),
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
    use crate::scenario::{CorporateTreasuryConfig, parse_and_validate_scenario_bytes};
    use crate::scenario_schema::ScenarioSchemaContract;

    type TestResult<T = ()> = Result<T, Box<dyn std::error::Error>>;

    fn load_baseline_scenario() -> TestResult<ScenarioConfig> {
        let schema = ScenarioSchemaContract::from_json_bytes(
            include_bytes!("../../../../configuration/scenario.schema.json"),
            16,
        )?;
        let cfg = parse_and_validate_scenario_bytes(
            include_bytes!("../../../../configuration/baseline-bitcoin-2026.json"),
            &schema,
            16,
        )?;
        Ok(cfg)
    }

    #[test]
    fn validates_conservation_policy_and_detects_each_violation_branch() {
        let valid_policy = ConservationTolerancePolicy {
            btc_abs_tol: 0.25,
            btc_rel_tol: 0.5,
            usd_abs_tol: 2.0,
            usd_rel_tol: 0.5,
        };
        assert_eq!(valid_policy.validate(), Ok(()));

        for bad in [-0.1, f64::NAN, f64::INFINITY] {
            let p1 = ConservationTolerancePolicy {
                btc_abs_tol: bad,
                ..valid_policy
            };
            assert!(matches!(
                p1.validate(),
                Err(SimulationError::ConservationViolation { .. })
            ));
            let p2 = ConservationTolerancePolicy {
                btc_rel_tol: bad,
                ..valid_policy
            };
            assert!(matches!(
                p2.validate(),
                Err(SimulationError::ConservationViolation { .. })
            ));
            let p3 = ConservationTolerancePolicy {
                usd_abs_tol: bad,
                ..valid_policy
            };
            assert!(matches!(
                p3.validate(),
                Err(SimulationError::ConservationViolation { .. })
            ));
            let p4 = ConservationTolerancePolicy {
                usd_rel_tol: bad,
                ..valid_policy
            };
            assert!(matches!(
                p4.validate(),
                Err(SimulationError::ConservationViolation { .. })
            ));
        }

        // Scale = 4.0 != 1.0:
        // allow_btc(4.0) = 0.25 + 0.5 * 4.0 = 2.25 (whereas `/` gives 0.375)
        // allow_usd(4.0) = 2.0 + 0.5 * 4.0 = 4.0 (whereas `/` gives 2.125 and `1.0` gives 1.0)
        assert_eq!(valid_policy.allow_btc(4.0), 2.25);
        assert_eq!(valid_policy.allow_usd(4.0), 4.0);

        let zero_audit = StepConservationAudit {
            network_mined_btc_residual: 0.0,
            network_mined_btc_scale: 4.0,
            max_miner_btc_inventory_residual: 0.0,
            max_miner_btc_inventory_scale: 4.0,
            etf_spot_stock_residual: 0.0,
            basis_stock_residual: 0.0,
            max_corporate_btc_residual: 0.0,
            institutional_btc_stock_scale: 4.0,
            eligible_flow_residual: 0.0,
            raw_flow_channel_residual: 0.0,
            raw_flow_venue_residual: 0.0,
            raw_flow_btc_scale: 4.0,
            otc_buffer_residual: 0.0,
            otc_buffer_btc_scale: 4.0,
            max_miner_cash_residual_usd: 0.0,
            max_miner_cash_scale_usd: 4.0,
            max_corporate_waterfall_residual_usd: 0.0,
            max_corporate_waterfall_scale_usd: 4.0,
        };
        assert_eq!(zero_audit.verify(&valid_policy), Ok(()));
        assert_eq!(zero_audit.max_btc_residual(), 0.0);
        assert_eq!(zero_audit.max_usd_residual(), 0.0);

        // Verify non-zero max_btc_residual across each of its 8 fields.
        let btc_res = 0.375;
        let btc_max_cases = [
            StepConservationAudit {
                network_mined_btc_residual: btc_res,
                ..zero_audit
            },
            StepConservationAudit {
                max_miner_btc_inventory_residual: btc_res,
                ..zero_audit
            },
            StepConservationAudit {
                etf_spot_stock_residual: btc_res,
                ..zero_audit
            },
            StepConservationAudit {
                basis_stock_residual: btc_res,
                ..zero_audit
            },
            StepConservationAudit {
                max_corporate_btc_residual: btc_res,
                ..zero_audit
            },
            StepConservationAudit {
                eligible_flow_residual: btc_res,
                ..zero_audit
            },
            StepConservationAudit {
                raw_flow_channel_residual: btc_res,
                ..zero_audit
            },
            StepConservationAudit {
                raw_flow_venue_residual: btc_res,
                ..zero_audit
            },
        ];
        for audit in btc_max_cases {
            assert_eq!(audit.max_btc_residual(), btc_res);
        }

        // Verify non-zero max_usd_residual across each of its 2 fields.
        let usd_res = 1.5;
        for audit in [
            StepConservationAudit {
                max_miner_cash_residual_usd: usd_res,
                ..zero_audit
            },
            StepConservationAudit {
                max_corporate_waterfall_residual_usd: usd_res,
                ..zero_audit
            },
        ] {
            assert_eq!(audit.max_usd_residual(), usd_res);
        }

        // Boundary check on all 11 verify() inequalities:
        // exact equality `residual == allow` passes, while `allow + 1e-9` fails.
        let exact_btc = 2.25;
        let over_btc = exact_btc + 1.0e-9;
        let btc_boundary_cases = [
            (
                StepConservationAudit {
                    network_mined_btc_residual: exact_btc,
                    ..zero_audit
                },
                StepConservationAudit {
                    network_mined_btc_residual: over_btc,
                    ..zero_audit
                },
            ),
            (
                StepConservationAudit {
                    max_miner_btc_inventory_residual: exact_btc,
                    ..zero_audit
                },
                StepConservationAudit {
                    max_miner_btc_inventory_residual: over_btc,
                    ..zero_audit
                },
            ),
            (
                StepConservationAudit {
                    etf_spot_stock_residual: exact_btc,
                    ..zero_audit
                },
                StepConservationAudit {
                    etf_spot_stock_residual: over_btc,
                    ..zero_audit
                },
            ),
            (
                StepConservationAudit {
                    basis_stock_residual: exact_btc,
                    ..zero_audit
                },
                StepConservationAudit {
                    basis_stock_residual: over_btc,
                    ..zero_audit
                },
            ),
            (
                StepConservationAudit {
                    max_corporate_btc_residual: exact_btc,
                    ..zero_audit
                },
                StepConservationAudit {
                    max_corporate_btc_residual: over_btc,
                    ..zero_audit
                },
            ),
            (
                StepConservationAudit {
                    eligible_flow_residual: exact_btc,
                    ..zero_audit
                },
                StepConservationAudit {
                    eligible_flow_residual: over_btc,
                    ..zero_audit
                },
            ),
            (
                StepConservationAudit {
                    raw_flow_channel_residual: exact_btc,
                    ..zero_audit
                },
                StepConservationAudit {
                    raw_flow_channel_residual: over_btc,
                    ..zero_audit
                },
            ),
            (
                StepConservationAudit {
                    raw_flow_venue_residual: exact_btc,
                    ..zero_audit
                },
                StepConservationAudit {
                    raw_flow_venue_residual: over_btc,
                    ..zero_audit
                },
            ),
            (
                StepConservationAudit {
                    otc_buffer_residual: exact_btc,
                    ..zero_audit
                },
                StepConservationAudit {
                    otc_buffer_residual: over_btc,
                    ..zero_audit
                },
            ),
        ];
        for (ok_case, err_case) in btc_boundary_cases {
            assert_eq!(ok_case.verify(&valid_policy), Ok(()));
            assert!(matches!(
                err_case.verify(&valid_policy),
                Err(SimulationError::ConservationViolation { .. })
            ));
        }

        let exact_usd = 4.0;
        let over_usd = exact_usd + 1.0e-9;
        let usd_boundary_cases = [
            (
                StepConservationAudit {
                    max_miner_cash_residual_usd: exact_usd,
                    ..zero_audit
                },
                StepConservationAudit {
                    max_miner_cash_residual_usd: over_usd,
                    ..zero_audit
                },
            ),
            (
                StepConservationAudit {
                    max_corporate_waterfall_residual_usd: exact_usd,
                    ..zero_audit
                },
                StepConservationAudit {
                    max_corporate_waterfall_residual_usd: over_usd,
                    ..zero_audit
                },
            ),
        ];
        for (ok_case, err_case) in usd_boundary_cases {
            assert_eq!(ok_case.verify(&valid_policy), Ok(()));
            assert!(matches!(
                err_case.verify(&valid_policy),
                Err(SimulationError::ConservationViolation { .. })
            ));
        }
    }

    #[test]
    fn sobol_estimand_value_maps_all_variants_and_boolean_extremes() {
        let base = PathTrajectorySummary {
            path_index: 0,
            steps_executed: 1,
            initial_active_hashrate_ehs: 100.0,
            terminal_active_hashrate_ehs: 100.0,
            min_active_hashrate_ehs: 100.0,
            min_active_hashrate_fraction: 1.0,
            hashrate_survival_exceeded: false,
            completed_epochs_count: 0,
            max_completed_epoch_duration_seconds: None,
            peak_epoch_duration_seconds: 12_345.0,
            initial_log_btc_price: 10.0,
            terminal_log_btc_price: 10.0,
            terminal_spot_btc_price_usd: 22_026.46,
            peak_log_btc_price: 10.2,
            max_log_price_drawdown: 0.42,
            max_intrastep_exogenous_log_drawdown: 0.55,
            total_blocks_mined: 6,
            total_fee_revenue_btc: 0.125,
            permanently_insolvent_cohorts: 0,
            wiped_out_corporate_treasuries: 0,
            soft_fork_activated: false,
            max_btc_conservation_residual: 0.0,
            max_otc_conservation_residual: 0.0,
            max_usd_conservation_residual: 0.0,
        };
        assert_eq!(
            base.sobol_estimand_value(SobolEstimand::HashrateSurvivalExceedance),
            0.0
        );
        assert_eq!(
            base.sobol_estimand_value(SobolEstimand::PeakEpochDurationSeconds),
            12_345.0
        );
        assert_eq!(
            base.sobol_estimand_value(SobolEstimand::MaxLogPriceDrawdown),
            0.42
        );

        let exceeded = PathTrajectorySummary {
            hashrate_survival_exceeded: true,
            ..base
        };
        assert_eq!(
            exceeded.sobol_estimand_value(SobolEstimand::HashrateSurvivalExceedance),
            1.0
        );
    }

    #[test]
    fn path_summary_counts_zero_equity_but_not_positive_equity() -> TestResult {
        let mut cfg = load_baseline_scenario()?;
        let policy = ConservationTolerancePolicy {
            btc_abs_tol: 1.0e-12,
            btc_rel_tol: 1.0e-13,
            usd_abs_tol: 1.0e-6,
            usd_rel_tol: 1.0e-13,
        };
        let (live, summary) = simulate_single_path(&cfg, 0, Some(1), &policy)?;
        assert!(live.engine5.corporate_treasuries[0].corporate_equity_usd > 0.0);
        assert_eq!(summary.wiped_out_corporate_treasuries, 0);
        // Keep initial holdings and mNAV strictly positive, but start the
        // exclusion window immediately and exhaust the tiny equity balance.
        let treasury = &mut cfg.engine5_liquidity_cascade.corporate_treasuries[0];
        treasury.initial_mnav_multiple = 1.0e-300;
        treasury.index_exclusion_start_day = 0.0;
        treasury.index_outflow_equity_impact = 10.0;
        let (wiped, summary) = simulate_single_path(&cfg, 0, Some(1), &policy)?;
        assert_eq!(
            wiped.engine5.corporate_treasuries[0].corporate_equity_usd,
            0.0
        );
        assert_eq!(summary.wiped_out_corporate_treasuries, 1);
        Ok(())
    }

    #[test]
    fn baseline_path_three_latches_wipeout_and_survives_extreme_usd_floor() -> TestResult {
        let base_cfg = load_baseline_scenario()?;
        let policy = ConservationTolerancePolicy {
            btc_abs_tol: 1.0e-9,
            btc_rel_tol: 1.0e-12,
            usd_abs_tol: 1.0e-4,
            usd_rel_tol: 1.0e-12,
        };

        // Baseline path 0 survives above min_denominator_usd; path 3 collapses below $1.00 during
        // the passive index-exclusion window and latches cleanly to absorbing 0.0 equity.
        let (state0, summary0) = simulate_single_path(&base_cfg, 0, None, &policy)?;
        assert!(
            state0.engine5.corporate_treasuries[0].corporate_equity_usd
                >= base_cfg.engine5_liquidity_cascade.min_denominator_usd
        );
        assert_eq!(summary0.wiped_out_corporate_treasuries, 0);

        let (state3, summary3) = simulate_single_path(&base_cfg, 3, None, &policy)?;
        assert_eq!(
            state3.engine5.corporate_treasuries[0].corporate_equity_usd,
            0.0
        );
        assert_eq!(summary3.wiped_out_corporate_treasuries, 1);
        assert_eq!(summary3.steps_executed, 4_320);

        // Even with min_denominator_usd lowered to 1e-305 (so step_outflow / floor overflows f64),
        // path 3 wipes out and continues past step 460 without post-wipeout arithmetic failure.
        let mut tiny_floor_cfg = base_cfg;
        tiny_floor_cfg.engine5_liquidity_cascade.min_denominator_usd = 1.0e-305;
        let (tiny_state3, tiny_summary3) =
            simulate_single_path(&tiny_floor_cfg, 3, Some(465), &policy)?;
        assert_eq!(
            tiny_state3.engine5.corporate_treasuries[0].corporate_equity_usd,
            0.0
        );
        assert_eq!(tiny_summary3.wiped_out_corporate_treasuries, 1);
        assert_eq!(tiny_summary3.steps_executed, 465);
        Ok(())
    }

    #[test]
    fn advance_coupled_step_validates_index_duration_and_final_step_hours() -> TestResult {
        let mut cfg = load_baseline_scenario()?;
        cfg.simulation.total_steps = 2;
        cfg.simulation.time_step_hours = 4.0;
        cfg.simulation.final_step_hours = 1.5;
        // High difficulty ensures 0 blocks mined so epoch_elapsed_seconds advances by exact step_seconds.
        cfg.engine1_daa.initial_difficulty = 1.0e24;
        cfg.engine1_daa.epoch_blocks = 10_000;

        let policy = ConservationTolerancePolicy {
            btc_abs_tol: 1.0e-12,
            btc_rel_tol: 1.0e-13,
            usd_abs_tol: 1.0e-6,
            usd_rel_tol: 1.0e-13,
        };

        let mut state = CoupledPathState::from_scenario(&cfg)?;
        assert!(matches!(
            advance_coupled_step(&cfg, &mut state, 0, 2, &policy),
            Err(SimulationError::InvalidStepDurationHours { .. })
        ));

        let report0 = advance_coupled_step(&cfg, &mut state, 0, 0, &policy)?;
        assert_eq!(report0.step_hours, 4.0);
        assert_eq!(report0.stage1_engine1.blocks_mined, 0);
        assert_eq!(state.engine1.epoch_elapsed_seconds, 4.0 * 3_600.0);

        let report1 = advance_coupled_step(&cfg, &mut state, 0, 1, &policy)?;
        assert_eq!(report1.step_hours, 1.5);
        assert_eq!(report1.stage1_engine1.blocks_mined, 0);
        assert_eq!(state.engine1.epoch_elapsed_seconds, (4.0 + 1.5) * 3_600.0);

        let mut bad_nan_cfg = cfg.clone();
        let mut bad_state = CoupledPathState::from_scenario(&bad_nan_cfg)?;
        bad_nan_cfg.simulation.time_step_hours = f64::NAN;
        assert!(matches!(
            advance_coupled_step(&bad_nan_cfg, &mut bad_state, 0, 0, &policy),
            Err(SimulationError::InvalidStepDurationHours { .. })
        ));

        let mut bad_zero_cfg = cfg;
        let mut bad_zero_state = CoupledPathState::from_scenario(&bad_zero_cfg)?;
        bad_zero_cfg.simulation.time_step_hours = 0.0;
        assert!(matches!(
            advance_coupled_step(&bad_zero_cfg, &mut bad_zero_state, 0, 0, &policy),
            Err(SimulationError::InvalidStepDurationHours { .. })
        ));
        Ok(())
    }

    #[test]
    fn advance_coupled_step_exercises_all_stressed_channels_and_exact_conservation_scales()
    -> TestResult {
        let mut cfg = load_baseline_scenario()?;
        cfg.simulation.total_steps = 1;
        cfg.simulation.time_step_hours = 4.0;
        cfg.simulation.final_step_hours = 4.0;
        // Negative drift with low diffusion pushes exogenous price below opening price -> ETF outflow.
        cfg.exogenous_factors.btc_drift_annual = -10.0;
        cfg.exogenous_factors.btc_vol_annual = 0.01;
        cfg.exogenous_factors.jump_intensity_per_year = 0.0;
        cfg.engine5_liquidity_cascade
            .initial_futures_basis_annual_pct = 2.0;

        // Cohort 1 (AI/HPC pivot): active, positive AI/HPC cashflow, forced revolver draw + distressed BTC sale.
        cfg.engine2_miners.cohorts[1].operating_btc_liquidation_fraction = 0.5;
        cfg.engine2_miners.cohorts[1].initial_cash_usd = 1_000_000.0;
        cfg.engine2_miners.cohorts[1].min_cash_covenant_usd = 200_000_000.0;
        cfg.engine2_miners.cohorts[1].initial_revolver_debt_usd = 10_000_000.0;
        cfg.engine2_miners.cohorts[1].max_revolver_debt_usd = 50_000_000.0;
        cfg.engine2_miners.cohorts[1].refinancing_max_equity_drawdown = 10.0;
        cfg.engine2_miners.cohorts[1].initial_btc_treasury = 500.0;

        // Two corporate treasuries:
        // - Treasury 0: proceeds < secured_debt_usd (sec_repaid > 0 and closing secured_debt_usd > 0, plus max scale = sec + conv + cash).
        // - Treasury 1: proceeds > secured_debt_usd + convertible_debt_usd (sec_repaid > 0, conv_repaid > 0, cash_added > 0).
        let template_corp = cfg.engine5_liquidity_cascade.corporate_treasuries[0].clone();
        cfg.engine5_liquidity_cascade.corporate_treasuries = vec![
            CorporateTreasuryConfig {
                entity_id: String::from("corp-partial-senior-repay"),
                btc_holdings: 200_000.0,
                secured_debt_usd: 5_000_000_000.0,
                convertible_debt_usd: 1_000_000_000.0,
                initial_corporate_cash_usd: 100_000_000.0,
                secured_ltv_liquidation_threshold: 0.1,
                forced_sale_rate_per_day: 0.05,
                ..template_corp.clone()
            },
            CorporateTreasuryConfig {
                entity_id: String::from("corp-full-waterfall-surplus"),
                btc_holdings: 50_000.0,
                secured_debt_usd: 1_000_000.0,
                convertible_debt_usd: 2_000_000.0,
                initial_corporate_cash_usd: 500_000.0,
                secured_ltv_liquidation_threshold: 0.0001,
                forced_sale_rate_per_day: 0.5,
                ..template_corp
            },
        ];

        let mut state = CoupledPathState::from_scenario(&cfg)?;
        // Cohort 0 starts permanently insolvent so both insolvent and solvent branches execute.
        state.engine2_settlement.cohorts[0].permanently_insolvent = true;
        state.engine2_settlement.cohorts[0].active_hashrate_ehs = 0.0;
        state.engine2_stage3.cohorts[0].btc_treasury = 0.0;

        let opening_miner_cash: Vec<f64> = state
            .engine2_settlement
            .cohorts
            .iter()
            .map(|c| c.cash_usd)
            .collect();
        let opening_miner_debt: Vec<f64> = state
            .engine2_stage3
            .cohorts
            .iter()
            .map(|c| c.revolver_debt_usd)
            .collect();
        let opening_miner_insolv: Vec<bool> = state
            .engine2_settlement
            .cohorts
            .iter()
            .map(|c| c.permanently_insolvent)
            .collect();
        let opening_corp_sec: Vec<f64> = state
            .engine5
            .corporate_treasuries
            .iter()
            .map(|t| t.secured_debt_usd)
            .collect();
        let opening_corp_conv: Vec<f64> = state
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

        let tight_policy = ConservationTolerancePolicy {
            btc_abs_tol: 1.0e-12,
            btc_rel_tol: 1.0e-13,
            usd_abs_tol: 1.0e-6,
            usd_rel_tol: 1.0e-13,
        };
        let report = advance_coupled_step(&cfg, &mut state, 0, 0, &tight_policy)?;

        // Verify every stressed channel fired as constructed.
        assert!(report.stage1_engine1.blocks_mined > 0);
        assert!(report.stage2_engine4.total_fee_revenue_btc > 0.0);
        let c1_out = &report.stage3_engine2.cohorts[1];
        assert!(c1_out.operating_sold_btc > 0.0);
        assert!(c1_out.operating_btc_proceeds_usd > 0.0);
        assert_ne!(c1_out.net_energy_cashflow_usd, 0.0);
        assert!(c1_out.ai_hpc_net_cashflow_usd > 0.0);
        assert!(c1_out.fixed_opex_and_debt_service_usd > 0.0);
        assert!(c1_out.revolver_draw_usd > 0.0);
        assert!(c1_out.distressed_btc_sale > 0.0);
        assert_ne!(report.stage5_engine5.execution_btc_price_usd, 1.0);

        assert!(report.stage5_engine5.q_etf_spot_btc > 0.0);
        assert!(report.stage5_engine5.q_basis_btc > 0.0);
        assert!(report.stage5_engine5.q_corp_total_btc > 0.0);

        let t0_out = &report.stage5_engine5.treasuries[0];
        assert!(t0_out.secured_debt_repaid_usd > 0.0);
        assert!(state.engine5.corporate_treasuries[0].secured_debt_usd > 0.0);

        let t1_out = &report.stage5_engine5.treasuries[1];
        assert!(t1_out.secured_debt_repaid_usd > 0.0);
        assert!(t1_out.convertible_debt_repaid_usd > 0.0);
        assert!(t1_out.cash_retained_usd > 0.0);

        // Assert exact scale formulas on StepConservationAudit.
        let expected_network_mined = f64::from(report.stage1_engine1.blocks_mined)
            * cfg.engine1_daa.block_subsidy_btc
            + report.stage2_engine4.total_fee_revenue_btc;
        assert_eq!(
            report.conservation.network_mined_btc_scale,
            expected_network_mined
        );

        let summed_eligible = report.stage5_engine5.q_etf_spot_btc
            + report.stage5_engine5.q_basis_btc
            + report.stage5_engine5.q_corp_total_btc
            + report.stage3_engine2.total_distressed_btc_sales;
        assert_eq!(
            report.conservation.raw_flow_btc_scale,
            report.stage5_engine5.q_raw_btc.max(summed_eligible)
        );

        let mut expected_miner_cash_scale = 0.0_f64;
        for ((((c_open, d_open), insolv), (s3_post, s3_out)), s5_post) in opening_miner_cash
            .iter()
            .zip(opening_miner_debt.iter())
            .zip(opening_miner_insolv.iter())
            .zip(
                state
                    .engine2_stage3
                    .cohorts
                    .iter()
                    .zip(report.stage3_engine2.cohorts.iter()),
            )
            .zip(state.engine2_settlement.cohorts.iter())
        {
            let expected_delta = if *insolv {
                0.0
            } else {
                s3_out.operating_btc_proceeds_usd
                    + s3_out.net_energy_cashflow_usd
                    + s3_out.ai_hpc_net_cashflow_usd
                    - s3_out.fixed_opex_and_debt_service_usd
                    + (s3_post.revolver_debt_usd - *d_open)
                    + s3_out.distressed_btc_sale * report.stage5_engine5.execution_btc_price_usd
            };
            expected_miner_cash_scale = expected_miner_cash_scale
                .max(libm::fabs(*c_open))
                .max(libm::fabs(s5_post.cash_usd))
                .max(libm::fabs(expected_delta));
        }
        assert_eq!(
            report.conservation.max_miner_cash_scale_usd,
            expected_miner_cash_scale
        );

        let mut expected_corp_scale = 0.0_f64;
        for ((((sec_open, conv_open), cash_open), t_close), t_out) in opening_corp_sec
            .iter()
            .zip(opening_corp_conv.iter())
            .zip(opening_corp_cash.iter())
            .zip(state.engine5.corporate_treasuries.iter())
            .zip(report.stage5_engine5.treasuries.iter())
        {
            let proceeds = t_out.btc_sold * report.stage5_engine5.execution_btc_price_usd;
            expected_corp_scale = expected_corp_scale
                .max(*sec_open + *conv_open + *cash_open)
                .max(t_close.corporate_cash_usd)
                .max(proceeds);
        }
        assert_eq!(
            report.conservation.max_corporate_waterfall_scale_usd,
            expected_corp_scale
        );
        Ok(())
    }

    #[test]
    fn simulate_single_path_tracks_exact_epochs_fees_drawdowns_and_survival_boundary() -> TestResult
    {
        let mut base_cfg = load_baseline_scenario()?;
        base_cfg.simulation.total_steps = 4;
        base_cfg.simulation.time_step_hours = 4.0;
        base_cfg.simulation.final_step_hours = 4.0;
        // Small epoch size so multiple retargets occur across 4 steps.
        base_cfg.engine1_daa.epoch_blocks = 2;
        base_cfg.engine1_daa.initial_difficulty = 1.0e14;
        // Positive drift/vol so at least one deterministic path rises on step 0 then draws down.
        base_cfg.exogenous_factors.btc_drift_annual = 0.5;
        base_cfg.exogenous_factors.btc_vol_annual = 1.2;
        base_cfg.exogenous_factors.jump_intensity_per_year = 6.0;
        // Make cohort 2 marginal enough to curtail/drop below initial active hashrate while cohort 0 stays active.
        base_cfg.engine2_miners.cohorts[2].power_tariff_usd_per_mwh = 500.0;
        base_cfg.engine2_miners.cohorts[2].initial_cash_usd = 100.0;
        base_cfg.engine2_miners.cohorts[2].min_cash_covenant_usd = 100.0;
        base_cfg.engine2_miners.cohorts[2].max_revolver_debt_usd = 10_000_000.0;
        base_cfg.engine2_miners.cohorts[2].initial_btc_treasury = 0.0;

        let policy = ConservationTolerancePolicy {
            btc_abs_tol: 1.0e-9,
            btc_rel_tol: 1.0e-12,
            usd_abs_tol: 1.0e-4,
            usd_rel_tol: 1.0e-12,
        };

        // Select deterministic path_index exhibiting:
        // - peak_log_btc_price > initial_log_btc_price
        // - max_intrastep_exogenous_log_drawdown > max_log_price_drawdown > 0.0
        // - completed_epochs_count >= 2
        // - 0.0 < min_active_hashrate_fraction < 1.0
        let mut chosen_path = None;
        for path_idx in 0_u64..64 {
            let (_st, summ) = simulate_single_path(&base_cfg, path_idx, None, &policy)?;
            if summ.peak_log_btc_price > summ.initial_log_btc_price
                && summ.max_intrastep_exogenous_log_drawdown > summ.max_log_price_drawdown
                && summ.max_log_price_drawdown > 0.0
                && summ.completed_epochs_count >= 2
                && summ.total_fee_revenue_btc > 0.0
                && summ.min_active_hashrate_fraction > 0.0
                && summ.min_active_hashrate_fraction < 1.0
            {
                chosen_path = Some((path_idx, summ));
                break;
            }
        }
        let (path_idx, summary) = chosen_path.ok_or(
            "expected at least one deterministic path satisfying drawdown and epoch criteria",
        )?;

        // Independently replay step-by-step via advance_coupled_step and verify exact accumulators.
        let mut replay_state = CoupledPathState::from_scenario(&base_cfg)?;
        let initial_active = replay_state.engine2_settlement.total_active_hashrate_ehs();
        assert_ne!(initial_active, 1.0);

        let mut min_active = initial_active;
        let mut peak_log = replay_state.engine5.log_btc_price;
        let mut expected_close_dd = 0.0_f64;
        let mut expected_intrastep_dd = 0.0_f64;
        let mut expected_epochs = 0_u64;
        let mut expected_fees = 0.0_f64;

        for step_idx in 0..base_cfg.simulation.total_steps {
            let opening_log = replay_state.engine5.log_btc_price;
            let report =
                advance_coupled_step(&base_cfg, &mut replay_state, path_idx, step_idx, &policy)?;
            let trough_log = opening_log + report.stage0.intra_step_log_minimum;
            expected_intrastep_dd = expected_intrastep_dd.max((peak_log - trough_log).max(0.0));
            let close_log = report.stage5_engine5.closing_log_btc_price;
            peak_log = peak_log.max(close_log);
            let close_dd = (peak_log - close_log).max(0.0);
            expected_close_dd = expected_close_dd.max(close_dd);
            expected_intrastep_dd = expected_intrastep_dd.max(close_dd);
            min_active = min_active.min(report.stage5_engine5.committed_active_fleet_hashrate_ehs);
            expected_epochs += u64::try_from(report.stage1_engine1.retargets.len())?;
            expected_fees += report.stage2_engine4.total_fee_revenue_btc;
        }

        assert_eq!(summary.completed_epochs_count, expected_epochs);
        assert!(summary.completed_epochs_count >= 2);
        assert_eq!(summary.total_fee_revenue_btc, expected_fees);
        assert!(summary.total_fee_revenue_btc > 0.0);
        assert_eq!(summary.max_log_price_drawdown, expected_close_dd);
        assert_eq!(
            summary.max_intrastep_exogenous_log_drawdown,
            expected_intrastep_dd
        );
        assert_eq!(
            summary.min_active_hashrate_fraction,
            min_active / initial_active
        );

        // Exact boundary verification on `min_active_fraction < sobol_critical_hashrate_fraction`.
        let mut eq_cfg = base_cfg.clone();
        eq_cfg.simulation.sobol_critical_hashrate_fraction = summary.min_active_hashrate_fraction;
        let (_st_eq, summ_eq) = simulate_single_path(&eq_cfg, path_idx, None, &policy)?;
        assert!(!summ_eq.hashrate_survival_exceeded);

        let mut above_cfg = base_cfg.clone();
        above_cfg.simulation.sobol_critical_hashrate_fraction =
            summary.min_active_hashrate_fraction + 1.0e-9;
        let (_st_above, summ_above) = simulate_single_path(&above_cfg, path_idx, None, &policy)?;
        assert!(summ_above.hashrate_survival_exceeded);

        for bad_hours in [0.0, -2.0, 25.0, f64::INFINITY, f64::NEG_INFINITY, f64::NAN] {
            let mut st = CoupledPathState::from_scenario(&base_cfg)?;
            let mut bad_cfg = base_cfg.clone();
            bad_cfg.simulation.total_steps = 2;
            bad_cfg.simulation.time_step_hours = bad_hours;
            let err = advance_coupled_step(&bad_cfg, &mut st, 0, 0, &policy);
            assert!(matches!(
                err,
                Err(SimulationError::InvalidStepDurationHours { step_hours })
                    if (bad_hours.is_nan() && step_hours.is_nan()) || step_hours == bad_hours
            ));
        }

        Ok(())
    }
    #[test]
    fn coupled_net_creation_passes_all_conservation_checks() -> TestResult {
        let mut cfg = load_baseline_scenario()?;
        cfg.exogenous_factors.btc_drift_annual = 10.0;
        cfg.exogenous_factors.btc_vol_annual = 0.01;
        cfg.exogenous_factors.jump_intensity_per_year = 0.0;
        cfg.engine2_miners.cohorts[0].power_tariff_half_width_usd_per_mwh = 2.0;
        let liq = &mut cfg.engine5_liquidity_cascade;
        liq.etf_max_aum_btc = 2.0 * liq.etf_initial_aum_btc;
        liq.etf_inflow_return_sensitivity = 1.0;
        liq.etf_proportional_outflow_mode = true;
        let mut state = CoupledPathState::from_scenario(&cfg)?;
        let policy = ConservationTolerancePolicy {
            btc_abs_tol: 1.0e-9,
            btc_rel_tol: 1.0e-12,
            usd_abs_tol: 1.0e-4,
            usd_rel_tol: 1.0e-12,
        };
        let report = advance_coupled_step(&cfg, &mut state, 0, 0, &policy)?;
        assert!(report.stage5_engine5.q_etf_spot_btc < 0.0);
        assert!(
            report.conservation.raw_flow_btc_scale
                >= libm::fabs(report.stage5_engine5.q_etf_spot_btc)
        );
        report.conservation.verify(&policy)?;
        Ok(())
    }

    #[test]
    fn opposing_signed_flows_preserve_positive_conservation_raw_flow_scale() -> TestResult {
        let mut cfg = load_baseline_scenario()?;
        cfg.exogenous_factors.btc_drift_annual = 10.0;
        cfg.exogenous_factors.btc_vol_annual = 0.01;
        cfg.exogenous_factors.jump_intensity_per_year = 0.0;
        let liq = &mut cfg.engine5_liquidity_cascade;
        liq.etf_max_aum_btc = 2.0 * liq.etf_initial_aum_btc;
        liq.etf_inflow_return_sensitivity = 1.0;
        liq.etf_proportional_outflow_mode = true;
        let mut state = CoupledPathState::from_scenario(&cfg)?;
        let snapshot = ConservationOpeningSnapshot::capture(&state);
        let policy = ConservationTolerancePolicy {
            btc_abs_tol: 1.0e-9,
            btc_rel_tol: 1.0e-12,
            usd_abs_tol: 1.0e-4,
            usd_rel_tol: 1.0e-12,
        };
        let base_report = advance_coupled_step(&cfg, &mut state, 0, 0, &policy)?;

        // Construct an exact opposing-flow audit case where a 5,000 BTC Spot ETF creation
        // (`q_etf_spot_btc = -5,000`) is offset by 5,000 BTC of basis + corporate unwinds, leaving
        // `q_eligible_btc == 0` and `q_raw_btc == 0` up to floating-point rounding (`1e-12` BTC).
        let creation_btc = 5_000.0_f64;
        let basis_sell_btc = 1_500.0_f64 + 1.0e-12_f64;
        let corp_sell_btc = 3_500.0_f64 - base_report.stage3_engine2.total_distressed_btc_sales;
        state.engine5.etf_aum_btc = snapshot.etf_aum_btc + creation_btc;
        state.engine5.basis_stock_btc = snapshot.basis_stock_btc - basis_sell_btc;
        state.engine5.otc_inventory_used_btc = snapshot.otc_used_btc;
        let mut out5 = base_report.stage5_engine5.clone();
        let exec_price = out5.execution_btc_price_usd;
        for (idx, ((t_close, t_out), ((b_open, sec_open), (conv_open, cash_open)))) in state
            .engine5
            .corporate_treasuries
            .iter_mut()
            .zip(out5.treasuries.iter_mut())
            .zip(
                snapshot
                    .corp_btc
                    .iter()
                    .zip(snapshot.corp_sec_debt.iter())
                    .zip(
                        snapshot
                            .corp_conv_debt
                            .iter()
                            .zip(snapshot.corp_cash.iter()),
                    ),
            )
            .enumerate()
        {
            let sold = if idx == 0 { corp_sell_btc } else { 0.0 };
            t_close.btc_holdings = *b_open - sold;
            t_close.secured_debt_usd = *sec_open;
            t_close.convertible_debt_usd = *conv_open;
            t_close.corporate_cash_usd = *cash_open + sold * exec_price;
            t_out.btc_sold = sold;
        }
        out5.q_etf_spot_btc = -creation_btc;
        out5.q_basis_btc = basis_sell_btc;
        out5.q_corp_total_btc = corp_sell_btc;
        out5.q_eligible_btc = 0.0;
        out5.q_deriv_total_btc = 0.0;
        out5.q_raw_btc = 0.0;
        out5.q_lit_btc = 0.0;
        out5.q_otc_absorbed_btc = 0.0;
        out5.otc_replenished_btc = 0.0;

        let rel_only_policy = ConservationTolerancePolicy {
            btc_abs_tol: 0.0,
            btc_rel_tol: 1.0e-12,
            usd_abs_tol: 1.0e-4,
            usd_rel_tol: 1.0e-12,
        };
        let audit = snapshot.compute_and_verify(
            &cfg,
            &state,
            &base_report.stage1_engine1,
            &base_report.stage2_engine4,
            &base_report.stage3_engine2,
            &out5,
            &rel_only_policy,
        )?;
        assert_eq!(audit.raw_flow_btc_scale, creation_btc);
        assert!(audit.eligible_flow_residual > 0.0);
        audit.verify(&rel_only_policy)?;
        Ok(())
    }
}
