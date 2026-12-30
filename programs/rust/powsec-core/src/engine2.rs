//! Stage 3: miner operations, financing and proposed dispatch (`CONCEPT.md` §2.1, §2.5).
//! Stage 5 owns final cash, insolvency and fleet commitments. This stage uses no random draws.

use crate::rng::{SimulationError, StageId};
use crate::scenario::{
    CurtailmentPayoffMode, Engine1DaaConfig, Engine2MinersConfig, MinerCohortConfig,
};

const HOURS_PER_DAY: f64 = 24.0;
const SECONDS_PER_HOUR: f64 = 3_600.0;

/// One miner's Stage 3 balance sheet and equity covenants.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Engine2CohortStage3State {
    /// Drawn revolver principal in USD.
    pub revolver_debt_usd: f64,
    /// Treasury BTC after operating retention and distressed sale orders.
    pub btc_treasury: f64,
    /// Equity index relative to the path origin.
    pub equity_index: f64,
    /// Highest equity index observed through the current boundary.
    pub peak_equity_index: f64,
}

/// Miner balances written only by Stage 3.
#[derive(Debug, Clone, PartialEq)]
pub struct Engine2Stage3State {
    /// Balances in scenario cohort order.
    pub cohorts: Vec<Engine2CohortStage3State>,
}

impl Engine2Stage3State {
    /// Initializes configured balances and unit equity indices.
    ///
    /// # Errors
    ///
    /// Returns [`SimulationError::InvalidMinerState`] for invalid balances or cohort terms.
    pub fn from_config(config: &Engine2MinersConfig) -> Result<Self, SimulationError> {
        let state = Self {
            cohorts: config
                .cohorts
                .iter()
                .map(|cfg| Engine2CohortStage3State {
                    revolver_debt_usd: cfg.initial_revolver_debt_usd,
                    btc_treasury: cfg.initial_btc_treasury,
                    equity_index: 1.0,
                    peak_equity_index: 1.0,
                })
                .collect(),
        };
        state.validate(config)?;
        Ok(state)
    }

    /// Checks cohort alignment, contract terms, debt ceilings, treasury and equity domains.
    ///
    /// # Errors
    ///
    /// Returns [`SimulationError::InvalidMinerState`] if a cohort or balance is invalid.
    pub fn validate(&self, config: &Engine2MinersConfig) -> Result<(), SimulationError> {
        if self.cohorts.is_empty() || self.cohorts.len() != config.cohorts.len() {
            return Err(invalid(
                "Stage 3 requires one balance sheet per configured cohort",
            ));
        }
        for (state, cfg) in self.cohorts.iter().zip(&config.cohorts) {
            validate_terms(cfg)?;
            if !(0.0..=cfg.max_revolver_debt_usd).contains(&state.revolver_debt_usd)
                || !nonnegative(state.btc_treasury)
                || !positive(state.equity_index)
                || !state.peak_equity_index.is_finite()
                || state.peak_equity_index < state.equity_index
            {
                return Err(invalid(
                    "invalid miner revolver debt, BTC inventory or equity indices",
                ));
            }
        }
        Ok(())
    }
}

/// One miner's settlement and fleet boundary, written by Stage 5.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Engine2CohortSettlementState {
    /// Settled cash balance in USD, possibly negative.
    pub cash_usd: f64,
    /// Permanent shutdown latch, distinct from reversible curtailment.
    pub permanently_insolvent: bool,
    /// Committed active hashrate in EH/s.
    pub active_hashrate_ehs: f64,
}

/// Settled fleet read at the opening of a step.
#[derive(Debug, Clone, PartialEq)]
pub struct Engine2SettlementState {
    /// Settlement balances in scenario cohort order.
    pub cohorts: Vec<Engine2CohortSettlementState>,
}

impl Engine2SettlementState {
    /// Initializes solvent miners with configured cash and active fractions.
    ///
    /// # Errors
    ///
    /// Returns [`SimulationError::InvalidMinerState`] for invalid cash, capacity or zero initial fleet.
    pub fn from_config(config: &Engine2MinersConfig) -> Result<Self, SimulationError> {
        if config.cohorts.iter().any(|cfg| {
            !nonnegative(cfg.initial_cash_usd)
                || !(0.0..=1.0).contains(&cfg.initial_active_fraction)
        }) {
            return Err(invalid(
                "initial cash and fractions must be valid with positive opening fleet",
            ));
        }
        let state = Self {
            cohorts: config
                .cohorts
                .iter()
                .map(|cfg| Engine2CohortSettlementState {
                    cash_usd: cfg.initial_cash_usd,
                    permanently_insolvent: false,
                    active_hashrate_ehs: cfg.initial_active_hashrate_ehs(),
                })
                .collect(),
        };
        state.validate(config)?;
        if state.total_active_hashrate_ehs() == 0.0 {
            return Err(invalid(
                "initial cash and fractions must be valid with positive opening fleet",
            ));
        }
        Ok(state)
    }

    /// Checks finite cash and fleet bounds, permitting a fully curtailed network after step zero.
    ///
    /// # Errors
    ///
    /// Returns [`SimulationError::InvalidMinerState`] for invalid alignment, cash, fleet totals,
    /// out-of-range hashrate or any active permanently insolvent miner.
    pub fn validate(&self, config: &Engine2MinersConfig) -> Result<(), SimulationError> {
        if self.cohorts.is_empty() || self.cohorts.len() != config.cohorts.len() {
            return Err(invalid(
                "settlement requires one record per configured cohort",
            ));
        }
        for (state, cfg) in self.cohorts.iter().zip(&config.cohorts) {
            if !state.cash_usd.is_finite()
                || !positive(cfg.installed_hashrate_ehs)
                || !(0.0..=cfg.installed_hashrate_ehs).contains(&state.active_hashrate_ehs)
                || (state.permanently_insolvent && state.active_hashrate_ehs != 0.0)
            {
                return Err(invalid("invalid settled cash or active miner capacity"));
            }
        }
        if !self.total_active_hashrate_ehs().is_finite()
            || !self.total_idle_solvent_hashrate_ehs(config).is_finite()
        {
            return Err(invalid("opening fleet totals must be finite"));
        }
        Ok(())
    }

    /// Returns the opening active network hashrate in EH/s.
    #[must_use]
    pub fn total_active_hashrate_ehs(&self) -> f64 {
        self.cohorts
            .iter()
            .map(|state| state.active_hashrate_ehs)
            .sum()
    }

    /// Returns solvent installed capacity not currently mining, in EH/s, in matching cohort order.
    #[must_use]
    pub fn total_idle_solvent_hashrate_ehs(&self, config: &Engine2MinersConfig) -> f64 {
        self.cohorts
            .iter()
            .zip(&config.cohorts)
            .filter(|(state, _)| !state.permanently_insolvent)
            .map(|(state, cfg)| cfg.installed_hashrate_ehs - state.active_hashrate_ehs)
            .sum()
    }

    /// Copies the opening active EH/s vector in scenario order for routing and governance.
    #[must_use]
    pub fn active_hashrates_vec(&self) -> Vec<f64> {
        self.cohorts
            .iter()
            .map(|state| state.active_hashrate_ehs)
            .collect()
    }
}

/// Operating results and Stage 5 settlement instructions for one cohort.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Engine2CohortStepOutput {
    /// Opening fraction of active network hashrate, or zero during a halt.
    pub mining_share: f64,
    /// Allocated block subsidy and fees in BTC.
    pub gross_mined_btc: f64,
    /// Newly mined BTC sold immediately at the exogenous price.
    pub operating_sold_btc: f64,
    /// Newly mined BTC added to treasury before distressed sales.
    pub operating_retained_btc: f64,
    /// USD from operating BTC liquidation.
    pub operating_btc_proceeds_usd: f64,
    /// Electrical load of the opening active fleet in MW.
    pub active_load_mw: f64,
    /// Consumption by active miners in MWh.
    pub active_energy_mwh: f64,
    /// Reversibly curtailed consumption in MWh.
    pub curtailed_energy_mwh: f64,
    /// Signed USD energy cashflow under the configured PPA.
    pub net_energy_cashflow_usd: f64,
    /// Marginal opportunity cost of mining in USD/MWh.
    pub dispatch_cutoff_usd_per_mwh: f64,
    /// Conditional gross mining revenue at post-retarget difficulty in USD/MWh.
    pub expected_revenue_usd_per_mwh: f64,
    /// Whether the closing AI/HPC factor is below the counterparty trigger.
    pub ai_counterparty_distressed: bool,
    /// USD colocation receipts after any haircut.
    pub ai_hpc_net_cashflow_usd: f64,
    /// Fixed operating and debt payments due this step, in USD.
    pub fixed_opex_and_debt_service_usd: f64,
    /// Log ratio of updated peak equity to closing equity.
    pub closing_equity_log_drawdown: f64,
    /// Cash in USD after operations but before credit or distressed sales.
    pub pre_financing_cash_usd: f64,
    /// Additional USD debt drawn this step.
    pub revolver_draw_usd: f64,
    /// Covenant shortfall in USD after the draw and before distressed sales.
    pub remaining_cash_shortfall_usd: f64,
    /// BTC debited from inventory for execution by Stage 5.
    pub distressed_btc_sale: f64,
    /// Next-step EH/s proposal before settlement insolvency checks.
    pub proposed_active_hashrate_ehs: f64,
}

/// Stage 3 results in deterministic scenario order.
#[derive(Debug, Clone, PartialEq)]
pub struct Engine2StepOutput {
    /// Individual operating results and settlement instructions.
    pub cohorts: Vec<Engine2CohortStepOutput>,
    /// Gross BTC allocated to all cohorts.
    pub total_gross_mined_btc: f64,
    /// Total distressed BTC offered for execution.
    pub total_distressed_btc_sales: f64,
    /// Total proposed next-step network hashrate in EH/s.
    pub total_proposed_active_hashrate_ehs: f64,
}

fn invalid(detail: &'static str) -> SimulationError {
    SimulationError::InvalidMinerState { detail }
}

fn positive(value: f64) -> bool {
    value.is_finite() && value > 0.0
}

fn nonnegative(value: f64) -> bool {
    value.is_finite() && value >= 0.0
}

fn finite(value: f64, detail: &'static str) -> Result<f64, SimulationError> {
    if value.is_finite() {
        Ok(value)
    } else {
        Err(SimulationError::NonFiniteArithmetic {
            stage: StageId::Stage3Engine2Miners,
            detail,
        })
    }
}

fn validate_terms(cfg: &MinerCohortConfig) -> Result<(), SimulationError> {
    let credit = cfg.curtailment_credit_usd_per_mwh;
    let valid_credit = match cfg.curtailment_payoff_mode {
        CurtailmentPayoffMode::AvoidedTariffOnly => credit == 0.0,
        CurtailmentPayoffMode::AdditiveCredit | CurtailmentPayoffMode::StrikeReplacement => {
            positive(credit)
        }
    };
    if !valid_credit
        || !positive(cfg.installed_hashrate_ehs)
        || !positive(cfg.efficiency_j_per_th)
        || !positive(cfg.power_tariff_usd_per_mwh)
        || !(0.0..cfg.power_tariff_usd_per_mwh).contains(&cfg.power_tariff_half_width_usd_per_mwh)
        || (cfg.curtailment_payoff_mode == CurtailmentPayoffMode::StrikeReplacement
            && cfg.power_tariff_half_width_usd_per_mwh >= credit)
        || !nonnegative(cfg.restart_hysteresis_usd_per_mwh)
    {
        return Err(invalid("invalid fleet, efficiency, PPA or restart terms"));
    }
    if !nonnegative(cfg.fixed_opex_usd_per_day)
        || !nonnegative(cfg.debt_service_usd_per_day)
        || !nonnegative(cfg.min_cash_covenant_usd)
        || !nonnegative(cfg.max_revolver_debt_usd)
        || !nonnegative(cfg.ai_hpc_revenue_usd_per_day)
        || !nonnegative(cfg.refinancing_max_equity_drawdown)
        || !cfg.equity_beta_btc.is_finite()
        || !cfg.equity_beta_ai.is_finite()
        || !(0.0..=1.0).contains(&cfg.operating_btc_liquidation_fraction)
        || !(0.0..=1.0).contains(&cfg.ai_counterparty_factor_threshold)
        || !(0.0..=1.0).contains(&cfg.ai_counterparty_haircut)
    {
        return Err(invalid(
            "invalid miner financing, operating or AI/HPC contract terms",
        ));
    }
    Ok(())
}

// Return both the realized cashflow and the marginal cost of consuming one more MWh.
fn energy_contract(cfg: &MinerCohortConfig, active: f64, curtailed: f64) -> (f64, f64) {
    let tariff = cfg.power_tariff_usd_per_mwh;
    let credit = cfg.curtailment_credit_usd_per_mwh;
    let width = cfg.power_tariff_half_width_usd_per_mwh;
    let active_tariff = if active > 0.0 {
        (tariff - width) + width * (active / (active + curtailed))
    } else {
        tariff
    };
    match cfg.curtailment_payoff_mode {
        CurtailmentPayoffMode::AvoidedTariffOnly => (-active_tariff * active, tariff),
        CurtailmentPayoffMode::AdditiveCredit => (
            -active_tariff * active + credit * curtailed,
            tariff + credit,
        ),
        CurtailmentPayoffMode::StrikeReplacement => {
            // Full take-or-pay cost integrates both tails: the unconditional mean stays fixed.
            (-tariff * (active + curtailed) + credit * curtailed, credit)
        }
    }
}

// Project opening utilization onto the interval permitted by marginal shutoff and restart.
fn band_dispatch(cfg: &MinerCohortConfig, active: f64, cutoff: f64, revenue: f64) -> f64 {
    let width = cfg.power_tariff_half_width_usd_per_mwh;
    let target = |r: f64| ((r - (cutoff - width)) / (2.0 * width)).clamp(0.0, 1.0);
    let lower = target(revenue - cfg.restart_hysteresis_usd_per_mwh);
    let upper = target(revenue);
    let installed = cfg.installed_hashrate_ehs;
    active.clamp(installed * lower, installed * upper)
}

/// Common step inputs, keeping opening mining allocation separate from forward dispatch.
struct Step {
    hours: f64,
    opening_total_ehs: f64,
    realized_reward_btc: f64,
    expected_reward_usd_per_hour: f64,
    target_seconds_times_equilibrium_ehs: f64,
    price: f64,
    btc_return: f64,
    ai_factor: f64,
    ai_return: f64,
    ai_coupling_enabled: bool,
}

fn advance_cohort(
    cfg: &MinerCohortConfig,
    opening: &Engine2CohortStage3State,
    settled: &Engine2CohortSettlementState,
    step: &Step,
) -> Result<(Engine2CohortStage3State, Engine2CohortStepOutput), SimulationError> {
    let solvent = !settled.permanently_insolvent;
    if !solvent && opening.btc_treasury != 0.0 {
        return Err(invalid("permanently insolvent cohort cannot retain BTC"));
    }
    let active = settled.active_hashrate_ehs;
    let mining_share = if step.opening_total_ehs > 0.0 {
        active / step.opening_total_ehs
    } else {
        0.0
    };
    let gross_mined_btc = mining_share * step.realized_reward_btc;
    let operating_sold_btc = cfg.operating_btc_liquidation_fraction * gross_mined_btc;
    let operating_retained_btc = (1.0 - cfg.operating_btc_liquidation_fraction) * gross_mined_btc;
    let operating_btc_proceeds_usd =
        finite(operating_sold_btc * step.price, "operating BTC proceeds")?;

    let efficiency = cfg.efficiency_j_per_th;
    let active_load_mw = active * efficiency;
    let active_energy_mwh = finite(active_load_mw * step.hours, "active MWh")?;
    let curtailed_energy_mwh = if solvent {
        finite(
            (cfg.installed_hashrate_ehs - active) * efficiency * step.hours,
            "curtailed MWh",
        )?
    } else {
        0.0
    };
    let (net_energy_cashflow_usd, dispatch_cutoff_usd_per_mwh) =
        energy_contract(cfg, active_energy_mwh, curtailed_energy_mwh);
    let restart = finite(
        dispatch_cutoff_usd_per_mwh + cfg.restart_hysteresis_usd_per_mwh,
        "restart cutoff",
    )?;
    let denominator = finite(
        step.target_seconds_times_equilibrium_ehs * efficiency,
        "expected revenue denominator",
    )?;
    let expected_revenue_usd_per_mwh = finite(
        step.expected_reward_usd_per_hour / denominator,
        "expected revenue per MWh",
    )?;
    let proposed_active_hashrate_ehs = if solvent && cfg.power_tariff_half_width_usd_per_mwh > 0.0 {
        band_dispatch(
            cfg,
            active,
            dispatch_cutoff_usd_per_mwh,
            expected_revenue_usd_per_mwh,
        )
    } else if !solvent || expected_revenue_usd_per_mwh < dispatch_cutoff_usd_per_mwh {
        0.0
    } else if expected_revenue_usd_per_mwh >= restart {
        cfg.installed_hashrate_ehs
    } else {
        active
    };

    // Equity marks continue to track the factors even when operations have permanently stopped.
    let eff_beta_ai = if step.ai_coupling_enabled {
        cfg.equity_beta_ai
    } else {
        0.0
    };
    let equity_return = finite(
        cfg.equity_beta_btc * step.btc_return + eff_beta_ai * step.ai_return,
        "miner equity return",
    )?;
    let equity_index = finite(
        opening.equity_index * libm::exp(equity_return),
        "miner equity index",
    )?;
    let peak_equity_index = opening.peak_equity_index.max(equity_index);
    let closing_equity_log_drawdown = finite(
        libm::log(peak_equity_index / equity_index),
        "equity log drawdown",
    )?;
    let ai_counterparty_distressed =
        step.ai_coupling_enabled && step.ai_factor < cfg.ai_counterparty_factor_threshold;
    let haircut = if ai_counterparty_distressed {
        cfg.ai_counterparty_haircut
    } else {
        0.0
    };
    let days = step.hours / HOURS_PER_DAY;
    let (ai_hpc_net_cashflow_usd, fixed_opex_and_debt_service_usd, pre_financing_cash_usd) =
        if solvent {
            let ai = cfg.ai_hpc_revenue_usd_per_day * days * (1.0 - haircut);
            let fixed = (cfg.fixed_opex_usd_per_day + cfg.debt_service_usd_per_day) * days;
            let net = operating_btc_proceeds_usd + net_energy_cashflow_usd + ai - fixed;
            (
                ai,
                fixed,
                finite(settled.cash_usd + net, "pre-financing cash")?,
            )
        } else {
            (0.0, 0.0, settled.cash_usd)
        };

    let need = if solvent {
        finite(
            (cfg.min_cash_covenant_usd - pre_financing_cash_usd).max(0.0),
            "cash covenant deficit",
        )?
    } else {
        0.0
    };
    let headroom = cfg.max_revolver_debt_usd - opening.revolver_debt_usd;
    let revolver_draw_usd = if closing_equity_log_drawdown <= cfg.refinancing_max_equity_drawdown {
        need.min(headroom)
    } else {
        0.0
    };
    let revolver_debt_usd = if revolver_draw_usd == headroom {
        cfg.max_revolver_debt_usd
    } else {
        (opening.revolver_debt_usd + revolver_draw_usd).min(cfg.max_revolver_debt_usd)
    };
    let remaining_cash_shortfall_usd = (need - revolver_draw_usd).max(0.0);
    let available = finite(
        opening.btc_treasury + operating_retained_btc,
        "available BTC",
    )?;
    let requested = remaining_cash_shortfall_usd / step.price;
    // Stage 5 tests exhaustion by exact equality. Never leave a rounding residual on a full sale.
    let (distressed_btc_sale, btc_treasury) = if requested >= available {
        (available, 0.0)
    } else {
        (requested, available - requested)
    };
    let next = Engine2CohortStage3State {
        revolver_debt_usd,
        btc_treasury,
        equity_index,
        peak_equity_index,
    };
    let output = Engine2CohortStepOutput {
        mining_share,
        gross_mined_btc,
        operating_sold_btc,
        operating_retained_btc,
        operating_btc_proceeds_usd,
        active_load_mw,
        active_energy_mwh,
        curtailed_energy_mwh,
        net_energy_cashflow_usd,
        dispatch_cutoff_usd_per_mwh,
        expected_revenue_usd_per_mwh,
        ai_counterparty_distressed,
        ai_hpc_net_cashflow_usd,
        fixed_opex_and_debt_service_usd,
        closing_equity_log_drawdown,
        pre_financing_cash_usd,
        revolver_draw_usd,
        remaining_cash_shortfall_usd,
        distressed_btc_sale,
        proposed_active_hashrate_ehs,
    };
    Ok((next, output))
}

/// Advances all Stage 3 balance sheets and proposes the fleet for the next step.
///
/// # Guarantees
///
/// Allocates realized rewards by opening shares. Dispatch uses the post-retarget equilibrium
/// and fee EMA even during a halt. Eligible credit precedes BTC sales, including retained coins.
/// No random draws are consumed and the settlement slice remains read-only.
///
/// # Caller requirements
///
/// Keep scenario cohort order fixed. Supply opening balances and settlement, duration in
/// `(0, 24]` hours, same-step Stage 1 and 2 results, and Stage 0 marks with the BTC log return
/// measured between consecutive exogenous prices.
///
/// # Errors
///
/// Returns [`SimulationError::InvalidStepDurationHours`] for an invalid duration,
/// [`SimulationError::InvalidMinerState`] for inconsistent inputs or contracts, and
/// [`SimulationError::NonFiniteArithmetic`] for unrepresentable results.
///
/// # Cancellation and commit point
///
/// Synchronous. All balances are buffered and committed together only after every cohort and
/// aggregate succeeds. Any error leaves `stage3_state` unchanged.
///
/// # Non-guarantees
///
/// Does not execute distressed orders, commit cash, declare insolvency or change fleet routing.
/// Those decisions require the Stage 5 execution price.
///
/// # Examples
///
/// ```
/// use powsec_core::engine2::{Engine2SettlementState, Engine2Stage3State, advance_engine2_step};
/// use powsec_core::scenario::{Engine1DaaConfig, Engine2MinersConfig};
/// # fn example(miners: &Engine2MinersConfig, daa: &Engine1DaaConfig)
/// #     -> Result<(), powsec_core::rng::SimulationError> {
/// let mut books = Engine2Stage3State::from_config(miners)?;
/// let opening = Engine2SettlementState::from_config(miners)?;
/// let out = advance_engine2_step(miners, daa, &mut books, &opening, 1.0, 0,
///     daa.derived_initial_equilibrium_hashrate_ehs, 0.0, 0.1, 90_000.0, 0.0, 1.0, 0.0)?;
/// assert_eq!(out.total_gross_mined_btc, 0.0);
/// # Ok(()) }
/// ```
#[allow(clippy::too_many_arguments)]
pub fn advance_engine2_step(
    miners_cfg: &Engine2MinersConfig,
    daa_cfg: &Engine1DaaConfig,
    stage3_state: &mut Engine2Stage3State,
    settlement_state: &Engine2SettlementState,
    step_hours: f64,
    blocks_mined: u32,
    post_stage1_equilibrium_hashrate_ehs: f64,
    step_total_fee_revenue_btc: f64,
    post_stage2_expected_fee_btc_per_block: f64,
    exo_btc_price_usd: f64,
    non_overlapping_exo_btc_log_return: f64,
    closing_ai_equity_factor: f64,
    ai_equity_log_return: f64,
) -> Result<Engine2StepOutput, SimulationError> {
    advance_engine2_step_with_ai_coupling(
        miners_cfg,
        daa_cfg,
        stage3_state,
        settlement_state,
        step_hours,
        blocks_mined,
        post_stage1_equilibrium_hashrate_ehs,
        step_total_fee_revenue_btc,
        post_stage2_expected_fee_btc_per_block,
        exo_btc_price_usd,
        non_overlapping_exo_btc_log_return,
        closing_ai_equity_factor,
        ai_equity_log_return,
        true,
    )
}

#[allow(clippy::too_many_arguments)]
pub(crate) fn advance_engine2_step_with_ai_coupling(
    miners_cfg: &Engine2MinersConfig,
    daa_cfg: &Engine1DaaConfig,
    stage3_state: &mut Engine2Stage3State,
    settlement_state: &Engine2SettlementState,
    step_hours: f64,
    blocks_mined: u32,
    post_stage1_equilibrium_hashrate_ehs: f64,
    step_total_fee_revenue_btc: f64,
    post_stage2_expected_fee_btc_per_block: f64,
    exo_btc_price_usd: f64,
    non_overlapping_exo_btc_log_return: f64,
    closing_ai_equity_factor: f64,
    ai_equity_log_return: f64,
    ai_coupling_enabled: bool,
) -> Result<Engine2StepOutput, SimulationError> {
    if !(step_hours > 0.0 && step_hours <= HOURS_PER_DAY) {
        return Err(SimulationError::InvalidStepDurationHours { step_hours });
    }
    stage3_state.validate(miners_cfg)?;
    settlement_state.validate(miners_cfg)?;
    if !positive(daa_cfg.target_block_seconds)
        || !nonnegative(daa_cfg.block_subsidy_btc)
        || !positive(post_stage1_equilibrium_hashrate_ehs)
        || !nonnegative(step_total_fee_revenue_btc)
        || !nonnegative(post_stage2_expected_fee_btc_per_block)
        || !positive(exo_btc_price_usd)
        || !non_overlapping_exo_btc_log_return.is_finite()
        || !positive(closing_ai_equity_factor)
        || !ai_equity_log_return.is_finite()
    {
        return Err(invalid(
            "invalid difficulty, rewards, prices or factor returns",
        ));
    }
    let opening_total_ehs = settlement_state.total_active_hashrate_ehs();
    if opening_total_ehs == 0.0 && (blocks_mined > 0 || step_total_fee_revenue_btc > 0.0) {
        return Err(invalid("a halted fleet cannot earn blocks or fees"));
    }
    let step = Step {
        hours: step_hours,
        opening_total_ehs,
        realized_reward_btc: finite(
            f64::from(blocks_mined) * daa_cfg.block_subsidy_btc + step_total_fee_revenue_btc,
            "realized mining reward",
        )?,
        expected_reward_usd_per_hour: finite(
            SECONDS_PER_HOUR
                * (daa_cfg.block_subsidy_btc + post_stage2_expected_fee_btc_per_block)
                * exo_btc_price_usd,
            "expected revenue numerator",
        )?,
        target_seconds_times_equilibrium_ehs: daa_cfg.target_block_seconds
            * post_stage1_equilibrium_hashrate_ehs,
        price: exo_btc_price_usd,
        btc_return: non_overlapping_exo_btc_log_return,
        ai_factor: closing_ai_equity_factor,
        ai_return: ai_equity_log_return,
        ai_coupling_enabled,
    };
    let mut next = Vec::with_capacity(miners_cfg.cohorts.len());
    let mut out = Engine2StepOutput {
        cohorts: Vec::with_capacity(miners_cfg.cohorts.len()),
        total_gross_mined_btc: 0.0,
        total_distressed_btc_sales: 0.0,
        total_proposed_active_hashrate_ehs: 0.0,
    };
    for ((cfg, opening), settled) in miners_cfg
        .cohorts
        .iter()
        .zip(&stage3_state.cohorts)
        .zip(&settlement_state.cohorts)
    {
        let (balance, cohort) = advance_cohort(cfg, opening, settled, &step)?;
        out.total_gross_mined_btc = finite(
            out.total_gross_mined_btc + cohort.gross_mined_btc,
            "aggregate BTC mined",
        )?;
        out.total_distressed_btc_sales = finite(
            out.total_distressed_btc_sales + cohort.distressed_btc_sale,
            "aggregate BTC sales",
        )?;
        out.total_proposed_active_hashrate_ehs = finite(
            out.total_proposed_active_hashrate_ehs + cohort.proposed_active_hashrate_ehs,
            "aggregate proposed fleet",
        )?;
        next.push(balance);
        out.cohorts.push(cohort);
    }
    stage3_state.cohorts = next;
    Ok(out)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn daa() -> Engine1DaaConfig {
        Engine1DaaConfig {
            target_block_seconds: 600.0,
            epoch_blocks: 2016,
            min_downward_retarget_factor: 0.25,
            max_upward_retarget_factor: 4.0,
            minimum_difficulty_floor: 1.0,
            initial_difficulty: 60.0 * 600.0 * 1.0e18 / 4_294_967_296.0,
            initial_equilibrium_hashrate_ehs: 60.0,
            derived_initial_equilibrium_hashrate_ehs: 60.0,
            equilibrium_hashrate_rel_tol: 1.0e-4,
            initial_intra_epoch_blocks: 0,
            initial_epoch_elapsed_seconds: 0.0,
            block_subsidy_btc: 1.0,
            confirmation_depth_blocks: 6,
            attacker_margin_epsilon: 0.02,
        }
    }

    fn cohort() -> MinerCohortConfig {
        MinerCohortConfig {
            cohort_id: "producer".into(),
            template_entity_id: "operator".into(),
            is_dispersed_fleet_bucket: false,
            installed_hashrate_ehs: 4.0,
            initial_active_fraction: 0.25,
            efficiency_j_per_th: 2.0,
            curtailment_payoff_mode: CurtailmentPayoffMode::AvoidedTariffOnly,
            power_tariff_usd_per_mwh: 10.0,
            power_tariff_half_width_usd_per_mwh: 0.0,
            curtailment_credit_usd_per_mwh: 0.0,
            restart_hysteresis_usd_per_mwh: 2.0,
            operating_btc_liquidation_fraction: 0.25,
            fixed_opex_usd_per_day: 0.0,
            debt_service_usd_per_day: 0.0,
            min_cash_covenant_usd: 0.0,
            initial_cash_usd: 100.0,
            initial_btc_treasury: 2.0,
            initial_revolver_debt_usd: 70.0,
            max_revolver_debt_usd: 100.0,
            ai_hpc_revenue_usd_per_day: 0.0,
            ai_counterparty_factor_threshold: 0.75,
            ai_counterparty_haircut: 0.25,
            equity_beta_btc: 1.0,
            equity_beta_ai: 0.5,
            refinancing_max_equity_drawdown: 0.25,
            pool_routing_weights: [("pool".into(), 1.0)].into(),
        }
    }

    fn miners(cohorts: Vec<MinerCohortConfig>) -> Engine2MinersConfig {
        Engine2MinersConfig {
            initial_active_fleet_hashrate_ehs: cohorts
                .iter()
                .map(MinerCohortConfig::initial_active_hashrate_ehs)
                .sum(),
            cohorts,
            pool_routing_row_sum_tol: 1.0e-6,
        }
    }

    fn run_one(
        cfg: MinerCohortConfig,
        btc_return: f64,
        ai_factor: f64,
    ) -> Result<(Engine2CohortStage3State, Engine2CohortStepOutput), SimulationError> {
        let miners = miners(vec![cfg]);
        let mut books = Engine2Stage3State::from_config(&miners)?;
        let opening = Engine2SettlementState::from_config(&miners)?;
        let out = advance_engine2_step(
            &miners,
            &daa(),
            &mut books,
            &opening,
            1.0,
            0,
            30.0,
            0.0,
            0.0,
            100.0,
            btc_return,
            ai_factor,
            libm::log(ai_factor),
        )?;
        Ok((books.cohorts[0], out.cohorts[0]))
    }

    #[test]
    fn energy_contracts_pair_cashflows_with_opportunity_costs() -> Result<(), SimulationError> {
        for (mode, credit, net, cutoff) in [
            (CurtailmentPayoffMode::AvoidedTariffOnly, 0.0, -20.0, 10.0),
            (CurtailmentPayoffMode::AdditiveCredit, 3.0, -2.0, 13.0),
            (CurtailmentPayoffMode::StrikeReplacement, 3.0, -62.0, 3.0),
        ] {
            let cfg = MinerCohortConfig {
                curtailment_payoff_mode: mode,
                curtailment_credit_usd_per_mwh: credit,
                ..cohort()
            };
            let (_, out) = run_one(cfg, 0.0, 1.0)?;
            assert_eq!(out.active_load_mw, 2.0);
            assert_eq!(out.active_energy_mwh, 2.0);
            assert_eq!(out.curtailed_energy_mwh, 6.0);
            assert_eq!(out.net_energy_cashflow_usd, net);
            assert_eq!(out.dispatch_cutoff_usd_per_mwh, cutoff);
            assert_eq!(out.pre_financing_cash_usd, 100.0 + net);
        }
        Ok(())
    }

    #[test]
    fn post_retarget_dispatch_uses_expected_fees_and_restarts_from_halt()
    -> Result<(), SimulationError> {
        let miners = miners(vec![cohort()]);
        let mut books = Engine2Stage3State::from_config(&miners)?;
        let mut opening = Engine2SettlementState::from_config(&miners)?;
        for (active, equilibrium, ema, expected, proposed) in [
            (1.0, 60.0, 0.0, 5.0, 0.0),
            (1.0, 30.0, 0.0, 10.0, 1.0),
            (1.0, 30.0, 0.1, 11.0, 1.0),
            (1.0, 25.0, 0.0, 12.0, 4.0),
            (0.0, 30.0, 0.0, 10.0, 0.0),
            (0.0, 50.0, 1.0, 12.0, 4.0),
        ] {
            opening.cohorts[0].active_hashrate_ehs = active;
            let out = advance_engine2_step(
                &miners,
                &daa(),
                &mut books,
                &opening,
                1.0,
                0,
                equilibrium,
                0.0,
                ema,
                100.0,
                0.0,
                1.0,
                0.0,
            )?;
            assert_eq!(out.total_gross_mined_btc, 0.0);
            assert!(libm::fabs(out.cohorts[0].expected_revenue_usd_per_mwh - expected) < 1.0e-12);
            assert_eq!(out.total_proposed_active_hashrate_ehs, proposed);
            assert_eq!(opening.total_active_hashrate_ehs(), active);
        }
        Ok(())
    }

    #[test]
    fn opening_shares_conserve_operating_sales_and_inventory() -> Result<(), SimulationError> {
        let second = MinerCohortConfig {
            cohort_id: "second".into(),
            initial_active_fraction: 0.75,
            ..cohort()
        };
        let miners = miners(vec![cohort(), second]);
        let mut books = Engine2Stage3State::from_config(&miners)?;
        let opening = Engine2SettlementState::from_config(&miners)?;
        assert_eq!(opening.active_hashrates_vec(), vec![1.0, 3.0]);
        assert_eq!(opening.total_idle_solvent_hashrate_ehs(&miners), 4.0);
        let out = advance_engine2_step(
            &miners,
            &daa(),
            &mut books,
            &opening,
            1.0,
            3,
            60.0,
            1.0,
            0.0,
            100.0,
            0.25,
            1.0,
            0.0,
        )?;
        assert_eq!(out.total_gross_mined_btc, 4.0);
        assert_eq!(out.total_proposed_active_hashrate_ehs, 0.0);
        for ((result, balance), gross) in out.cohorts.iter().zip(&books.cohorts).zip([1.0, 3.0]) {
            assert_eq!(result.gross_mined_btc, gross);
            assert_eq!(result.operating_sold_btc, gross * 0.25);
            assert_eq!(result.operating_retained_btc, gross * 0.75);
            assert_eq!(result.operating_btc_proceeds_usd, gross * 25.0);
            assert_eq!(balance.btc_treasury, 2.0 + gross * 0.75);
            assert_eq!(balance.peak_equity_index, libm::exp(0.25));
            assert_eq!(result.revolver_draw_usd, 0.0);
        }
        Ok(())
    }

    #[test]
    fn equity_breach_denies_credit_and_preserves_debt() -> Result<(), SimulationError> {
        let cfg = MinerCohortConfig {
            initial_cash_usd: 0.0,
            min_cash_covenant_usd: 80.0,
            ..cohort()
        };
        let (balance, out) = run_one(cfg, -0.5, 1.0)?;
        assert_eq!(out.pre_financing_cash_usd, -20.0);
        assert!(out.closing_equity_log_drawdown > 0.25);
        assert_eq!(out.revolver_draw_usd, 0.0);
        assert_eq!(balance.revolver_debt_usd, 70.0);
        assert_eq!(out.distressed_btc_sale, 1.0);
        assert_eq!(balance.btc_treasury, 1.0);
        Ok(())
    }

    #[test]
    fn credit_precedes_sales_and_full_liquidation_leaves_exact_zero() -> Result<(), SimulationError>
    {
        for (inventory, sale, remainder) in [(2.0, 0.7, 1.3), (0.7, 0.7, 0.0), (0.1, 0.1, 0.0)] {
            let cfg = MinerCohortConfig {
                initial_cash_usd: 0.0,
                min_cash_covenant_usd: 80.0,
                initial_btc_treasury: inventory,
                ..cohort()
            };
            let (balance, out) = run_one(cfg, 0.0, 1.0)?;
            assert_eq!(out.revolver_draw_usd, 30.0);
            assert_eq!(balance.revolver_debt_usd, 100.0);
            assert_eq!(out.remaining_cash_shortfall_usd, 70.0);
            assert_eq!(out.distressed_btc_sale, sale);
            assert_eq!(balance.btc_treasury, remainder);
        }
        Ok(())
    }

    #[test]
    fn counterparty_haircut_is_strict_and_scales_daily_flows() -> Result<(), SimulationError> {
        for (factor, receipts) in [(0.75, 100.0), (0.5, 75.0)] {
            let cfg = MinerCohortConfig {
                ai_hpc_revenue_usd_per_day: 2400.0,
                fixed_opex_usd_per_day: 240.0,
                debt_service_usd_per_day: 120.0,
                ..cohort()
            };
            let (balance, out) = run_one(cfg, 0.0, factor)?;
            assert_eq!(out.ai_counterparty_distressed, factor < 0.75);
            assert_eq!(out.ai_hpc_net_cashflow_usd, receipts);
            assert_eq!(out.fixed_opex_and_debt_service_usd, 15.0);
            assert_eq!(out.pre_financing_cash_usd, 100.0 - 20.0 + receipts - 15.0);
            assert_eq!(balance.equity_index, libm::exp(0.5 * libm::log(factor)));
        }
        Ok(())
    }

    #[test]
    fn insolvency_freezes_cash_debt_and_operations_and_excludes_idle_capacity()
    -> Result<(), SimulationError> {
        let cfg = MinerCohortConfig {
            initial_btc_treasury: 0.0,
            ai_hpc_revenue_usd_per_day: 2400.0,
            fixed_opex_usd_per_day: 240.0,
            curtailment_payoff_mode: CurtailmentPayoffMode::AdditiveCredit,
            curtailment_credit_usd_per_mwh: 2.0,
            ..cohort()
        };
        let miners = miners(vec![cfg]);
        let mut books = Engine2Stage3State::from_config(&miners)?;
        let mut opening = Engine2SettlementState::from_config(&miners)?;
        opening.cohorts[0] = Engine2CohortSettlementState {
            cash_usd: -5.0,
            permanently_insolvent: true,
            active_hashrate_ehs: 0.0,
        };
        assert_eq!(opening.total_idle_solvent_hashrate_ehs(&miners), 0.0);
        let out = advance_engine2_step(
            &miners,
            &daa(),
            &mut books,
            &opening,
            1.0,
            0,
            1.0,
            0.0,
            0.0,
            100.0,
            0.0,
            1.0,
            0.0,
        )?;
        let result = out.cohorts[0];
        assert_eq!(result.pre_financing_cash_usd, -5.0);
        assert_eq!(result.curtailed_energy_mwh, 0.0);
        assert_eq!(result.ai_hpc_net_cashflow_usd, 0.0);
        assert_eq!(result.fixed_opex_and_debt_service_usd, 0.0);
        assert_eq!(result.revolver_draw_usd, 0.0);
        assert_eq!(result.remaining_cash_shortfall_usd, 0.0);
        assert_eq!(books.cohorts[0].revolver_debt_usd, 70.0);
        assert_eq!(out.total_distressed_btc_sales, 0.0);
        assert_eq!(out.total_proposed_active_hashrate_ehs, 0.0);
        Ok(())
    }

    #[test]
    fn later_cohort_failure_rolls_back_earlier_updates() -> Result<(), SimulationError> {
        let miners = miners(vec![
            cohort(),
            MinerCohortConfig {
                cohort_id: "second".into(),
                ..cohort()
            },
        ]);
        let mut books = Engine2Stage3State::from_config(&miners)?;
        let original = books.clone();
        let mut opening = Engine2SettlementState::from_config(&miners)?;
        opening.cohorts[1].permanently_insolvent = true;
        assert!(opening.validate(&miners).is_err());
        opening.cohorts[1].active_hashrate_ehs = 0.0;
        assert!(matches!(
            advance_engine2_step(
                &miners,
                &daa(),
                &mut books,
                &opening,
                1.0,
                2,
                60.0,
                0.0,
                0.0,
                100.0,
                0.1,
                1.0,
                0.0
            ),
            Err(SimulationError::InvalidMinerState { .. })
        ));
        assert_eq!(books, original);
        Ok(())
    }

    #[test]
    fn invalid_terms_halted_rewards_and_nonfinite_results_are_rejected()
    -> Result<(), SimulationError> {
        let idle = miners(vec![MinerCohortConfig {
            initial_active_fraction: 0.0,
            ..cohort()
        }]);
        assert!(Engine2SettlementState::from_config(&idle).is_err());
        for bad in [
            MinerCohortConfig {
                initial_revolver_debt_usd: 101.0,
                ..cohort()
            },
            MinerCohortConfig {
                efficiency_j_per_th: 0.0,
                ..cohort()
            },
            MinerCohortConfig {
                curtailment_credit_usd_per_mwh: 2.0,
                ..cohort()
            },
            MinerCohortConfig {
                ai_counterparty_haircut: f64::NAN,
                ..cohort()
            },
        ] {
            assert!(Engine2Stage3State::from_config(&miners(vec![bad])).is_err());
        }
        let miners = miners(vec![cohort()]);
        let mut books = Engine2Stage3State::from_config(&miners)?;
        let original = books.clone();
        let mut opening = Engine2SettlementState::from_config(&miners)?;
        opening.cohorts[0].active_hashrate_ehs = 0.0;
        for (blocks, fees, equilibrium, price) in [
            (1, 0.0, 1.0, 1.0),
            (0, 1.0, 1.0, 1.0),
            (0, 0.0, 0.0, 1.0),
            (0, 0.0, 1.0, f64::NAN),
        ] {
            assert!(matches!(
                advance_engine2_step(
                    &miners,
                    &daa(),
                    &mut books,
                    &opening,
                    1.0,
                    blocks,
                    equilibrium,
                    fees,
                    0.0,
                    price,
                    0.0,
                    1.0,
                    0.0
                ),
                Err(SimulationError::InvalidMinerState { .. })
            ));
        }
        assert!(matches!(
            advance_engine2_step(
                &miners,
                &daa(),
                &mut books,
                &opening,
                25.0,
                0,
                1.0,
                0.0,
                0.0,
                1.0,
                0.0,
                1.0,
                0.0
            ),
            Err(SimulationError::InvalidStepDurationHours { .. })
        ));
        assert!(matches!(
            advance_engine2_step(
                &miners,
                &daa(),
                &mut books,
                &opening,
                1.0,
                0,
                1.0,
                0.0,
                0.0,
                1.0,
                f64::MAX,
                1.0,
                0.0
            ),
            Err(SimulationError::NonFiniteArithmetic { .. })
        ));
        assert_eq!(books, original);
        Ok(())
    }

    #[test]
    fn nonnegative_and_single_field_validation_boundaries() -> Result<(), SimulationError> {
        assert!(!nonnegative(f64::NAN));
        assert!(!nonnegative(-0.01));
        assert!(!nonnegative(f64::INFINITY));
        assert!(nonnegative(0.0));

        // Engine2SettlementState::from_config single-field checks
        assert!(
            Engine2SettlementState::from_config(&miners(vec![MinerCohortConfig {
                initial_cash_usd: -1.0,
                ..cohort()
            }]))
            .is_err()
        );
        assert!(
            Engine2SettlementState::from_config(&miners(vec![MinerCohortConfig {
                initial_cash_usd: f64::NAN,
                ..cohort()
            }]))
            .is_err()
        );
        for frac in [-0.1, 1.1, f64::NAN] {
            assert!(
                Engine2SettlementState::from_config(&miners(vec![MinerCohortConfig {
                    initial_active_fraction: frac,
                    ..cohort()
                }]))
                .is_err()
            );
        }

        // Engine2Stage3State::validate empty & mismatch & single-field checks
        let valid_cfg = miners(vec![cohort()]);
        let two_cfg = miners(vec![cohort(), cohort()]);
        assert!(
            Engine2Stage3State { cohorts: vec![] }
                .validate(&miners(vec![]))
                .is_err()
        );
        assert!(
            Engine2Stage3State::from_config(&two_cfg)?
                .validate(&valid_cfg)
                .is_err()
        );

        let base_s3 = Engine2Stage3State::from_config(&valid_cfg)?;
        for mutator in [
            Box::new(|s: &mut Engine2CohortStage3State| s.revolver_debt_usd = -0.01)
                as Box<dyn Fn(&mut Engine2CohortStage3State)>,
            Box::new(|s| s.revolver_debt_usd = 100.01),
            Box::new(|s| s.revolver_debt_usd = f64::NAN),
            Box::new(|s| s.btc_treasury = -0.01),
            Box::new(|s| s.btc_treasury = f64::NAN),
            Box::new(|s| s.equity_index = 0.0),
            Box::new(|s| s.equity_index = -1.0),
            Box::new(|s| s.equity_index = f64::NAN),
            Box::new(|s| s.peak_equity_index = f64::NAN),
            Box::new(|s| s.peak_equity_index = 0.5),
        ] {
            let mut s = base_s3.clone();
            mutator(&mut s.cohorts[0]);
            assert!(s.validate(&valid_cfg).is_err());
        }

        // Engine2SettlementState::validate empty & mismatch & single-field & overflow checks
        assert!(
            Engine2SettlementState { cohorts: vec![] }
                .validate(&miners(vec![]))
                .is_err()
        );
        assert!(
            Engine2SettlementState::from_config(&two_cfg)?
                .validate(&valid_cfg)
                .is_err()
        );
        let base_settle = Engine2SettlementState::from_config(&valid_cfg)?;
        for (mut_state, mut_cfg) in [
            (
                Box::new(|s: &mut Engine2CohortSettlementState| s.cash_usd = f64::NAN)
                    as Box<dyn Fn(&mut Engine2CohortSettlementState)>,
                Box::new(|_: &mut MinerCohortConfig| {}) as Box<dyn Fn(&mut MinerCohortConfig)>,
            ),
            (
                Box::new(|s| s.active_hashrate_ehs = 0.0),
                Box::new(|c| c.installed_hashrate_ehs = 0.0),
            ),
            (Box::new(|s| s.active_hashrate_ehs = -0.1), Box::new(|_| {})),
            (Box::new(|s| s.active_hashrate_ehs = 4.1), Box::new(|_| {})),
            (
                Box::new(|s| s.active_hashrate_ehs = f64::NAN),
                Box::new(|_| {}),
            ),
        ] {
            let mut s = base_settle.clone();
            let mut c = valid_cfg.clone();
            mut_state(&mut s.cohorts[0]);
            mut_cfg(&mut c.cohorts[0]);
            assert!(s.validate(&c).is_err());
        }

        // Overflow checks on total_active vs total_idle_solvent separately
        let big_cfg = miners(vec![
            MinerCohortConfig {
                installed_hashrate_ehs: 1.0e308,
                initial_active_fraction: 1.0,
                ..cohort()
            },
            MinerCohortConfig {
                cohort_id: "second".into(),
                installed_hashrate_ehs: 1.0e308,
                initial_active_fraction: 1.0,
                ..cohort()
            },
        ]);
        let active_overflow = Engine2SettlementState::from_config(&big_cfg);
        assert!(active_overflow.is_err());
        let idle_overflow_state = Engine2SettlementState {
            cohorts: vec![
                Engine2CohortSettlementState {
                    cash_usd: 0.0,
                    permanently_insolvent: false,
                    active_hashrate_ehs: 0.0,
                },
                Engine2CohortSettlementState {
                    cash_usd: 0.0,
                    permanently_insolvent: false,
                    active_hashrate_ehs: 0.0,
                },
            ],
        };
        assert!(idle_overflow_state.validate(&big_cfg).is_err());

        // validate_terms: every field mutated to invalid one at a time
        assert!(validate_terms(&cohort()).is_ok());
        for bad in [
            MinerCohortConfig {
                curtailment_payoff_mode: CurtailmentPayoffMode::AdditiveCredit,
                curtailment_credit_usd_per_mwh: 0.0,
                ..cohort()
            },
            MinerCohortConfig {
                curtailment_payoff_mode: CurtailmentPayoffMode::StrikeReplacement,
                curtailment_credit_usd_per_mwh: -1.0,
                ..cohort()
            },
            MinerCohortConfig {
                installed_hashrate_ehs: 0.0,
                ..cohort()
            },
            MinerCohortConfig {
                efficiency_j_per_th: 0.0,
                ..cohort()
            },
            MinerCohortConfig {
                power_tariff_usd_per_mwh: 0.0,
                power_tariff_half_width_usd_per_mwh: 0.0,
                ..cohort()
            },
            MinerCohortConfig {
                restart_hysteresis_usd_per_mwh: -0.1,
                ..cohort()
            },
            MinerCohortConfig {
                fixed_opex_usd_per_day: -0.1,
                ..cohort()
            },
            MinerCohortConfig {
                debt_service_usd_per_day: -0.1,
                ..cohort()
            },
            MinerCohortConfig {
                min_cash_covenant_usd: -0.1,
                ..cohort()
            },
            MinerCohortConfig {
                max_revolver_debt_usd: -0.1,
                ..cohort()
            },
            MinerCohortConfig {
                ai_hpc_revenue_usd_per_day: -0.1,
                ..cohort()
            },
            MinerCohortConfig {
                refinancing_max_equity_drawdown: -0.1,
                ..cohort()
            },
            MinerCohortConfig {
                equity_beta_btc: f64::NAN,
                ..cohort()
            },
            MinerCohortConfig {
                equity_beta_ai: f64::INFINITY,
                ..cohort()
            },
            MinerCohortConfig {
                operating_btc_liquidation_fraction: 1.1,
                ..cohort()
            },
            MinerCohortConfig {
                ai_counterparty_factor_threshold: -0.1,
                ..cohort()
            },
            MinerCohortConfig {
                ai_counterparty_haircut: 1.1,
                ..cohort()
            },
        ] {
            assert!(validate_terms(&bad).is_err());
        }
        Ok(())
    }

    #[test]
    fn multi_hour_energy_revolver_partial_full_ulp_and_step_input_validation()
    -> Result<(), SimulationError> {
        // Non-unit step_hours = 4.0 verifies active/curtailed MWh multiplication
        let multi_hr_cfg = MinerCohortConfig {
            curtailment_payoff_mode: CurtailmentPayoffMode::AdditiveCredit,
            curtailment_credit_usd_per_mwh: 3.0,
            ..cohort()
        };
        let m_cfg = miners(vec![multi_hr_cfg]);
        let mut books = Engine2Stage3State::from_config(&m_cfg)?;
        let opening = Engine2SettlementState::from_config(&m_cfg)?;
        let out = advance_engine2_step(
            &m_cfg,
            &daa(),
            &mut books,
            &opening,
            4.0,
            0,
            30.0,
            0.0,
            0.0,
            100.0,
            0.0,
            1.0,
            0.0,
        )?;
        assert_eq!(out.cohorts[0].active_energy_mwh, 8.0);
        assert_eq!(out.cohorts[0].curtailed_energy_mwh, 24.0);
        assert_eq!(out.cohorts[0].net_energy_cashflow_usd, -8.0);

        // Partial revolver draw: 0 < draw < headroom
        let partial_cfg = MinerCohortConfig {
            initial_cash_usd: 5.0,
            min_cash_covenant_usd: 0.0,
            initial_revolver_debt_usd: 70.0,
            max_revolver_debt_usd: 100.0,
            ..cohort()
        };
        let (partial_bal, partial_out) = run_one(partial_cfg, 0.0, 1.0)?;
        assert_eq!(partial_out.pre_financing_cash_usd, -15.0);
        assert_eq!(partial_out.revolver_draw_usd, 15.0);
        assert_eq!(partial_bal.revolver_debt_usd, 85.0);

        // Full revolver draw with IEEE-754 1-ULP pair where a + (b - a) < b
        let a = 0.039_928_032_937_330_05_f64;
        let b = 1.755_385_758_503_152_f64;
        assert!(a + (b - a) < b);
        let ulp_cfg = MinerCohortConfig {
            initial_cash_usd: 0.0,
            min_cash_covenant_usd: 10.0,
            initial_revolver_debt_usd: a,
            max_revolver_debt_usd: b,
            ..cohort()
        };
        let (ulp_bal, ulp_out) = run_one(ulp_cfg, 0.0, 1.0)?;
        assert_eq!(ulp_out.revolver_draw_usd, b - a);
        assert_eq!(ulp_bal.revolver_debt_usd.to_bits(), b.to_bits());

        // advance_engine2_step duration boundaries and single-field validation
        let valid_miners = miners(vec![cohort()]);
        let mut s3 = Engine2Stage3State::from_config(&valid_miners)?;
        let settle = Engine2SettlementState::from_config(&valid_miners)?;
        for bad_hours in [0.0, -1.0, 24.1, f64::NAN] {
            assert!(matches!(
                advance_engine2_step(
                    &valid_miners,
                    &daa(),
                    &mut s3,
                    &settle,
                    bad_hours,
                    0,
                    30.0,
                    0.0,
                    0.0,
                    100.0,
                    0.0,
                    1.0,
                    0.0,
                ),
                Err(SimulationError::InvalidStepDurationHours { .. })
            ));
        }
        assert!(
            advance_engine2_step(
                &valid_miners,
                &daa(),
                &mut s3,
                &settle,
                24.0,
                0,
                30.0,
                0.0,
                0.0,
                100.0,
                0.0,
                1.0,
                0.0,
            )
            .is_ok()
        );

        for (bad_daa, eq, fee, ema, price, btc_ret, ai_fac, ai_ret) in [
            (
                Engine1DaaConfig {
                    target_block_seconds: 0.0,
                    ..daa()
                },
                30.0,
                0.0,
                0.0,
                100.0,
                0.0,
                1.0,
                0.0,
            ),
            (
                Engine1DaaConfig {
                    block_subsidy_btc: -0.1,
                    ..daa()
                },
                30.0,
                0.0,
                0.0,
                100.0,
                0.0,
                1.0,
                0.0,
            ),
            (daa(), 0.0, 0.0, 0.0, 100.0, 0.0, 1.0, 0.0),
            (daa(), 30.0, -0.1, 0.0, 100.0, 0.0, 1.0, 0.0),
            (daa(), 30.0, 0.0, -0.1, 100.0, 0.0, 1.0, 0.0),
            (daa(), 30.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0),
            (daa(), 30.0, 0.0, 0.0, 100.0, f64::NAN, 1.0, 0.0),
            (daa(), 30.0, 0.0, 0.0, 100.0, 0.0, 0.0, 0.0),
            (daa(), 30.0, 0.0, 0.0, 100.0, 0.0, 1.0, f64::INFINITY),
        ] {
            assert!(matches!(
                advance_engine2_step(
                    &valid_miners,
                    &bad_daa,
                    &mut s3,
                    &settle,
                    1.0,
                    0,
                    eq,
                    fee,
                    ema,
                    price,
                    btc_ret,
                    ai_fac,
                    ai_ret,
                ),
                Err(SimulationError::InvalidMinerState { .. })
            ));
        }
        Ok(())
    }
    #[test]
    fn uniform_band_hysteresis_and_integrated_energy() {
        let mut c = cohort();
        c.power_tariff_half_width_usd_per_mwh = 2.0;
        for (opening, revenue, expected) in [
            (4.0, 8.0, 0.0),
            (4.0, 10.0, 2.0),
            (1.0, 10.0, 1.0),
            (0.0, 11.0, 1.0),
            (0.0, 14.0, 4.0),
        ] {
            assert_eq!(band_dispatch(&c, opening, 10.0, revenue), expected);
        }
        c.power_tariff_half_width_usd_per_mwh = 3.0;
        assert_eq!(band_dispatch(&c, 4.0, 10.0, 11.5), 3.0);
        c.power_tariff_half_width_usd_per_mwh = 2.0;
        assert_eq!(energy_contract(&c, 1.0, 3.0), (-8.5, 10.0));
        assert_eq!(energy_contract(&c, 4.0, 0.0), (-40.0, 10.0));
        // An idle cohort without curtailed load has no mean active tariff.
        assert_eq!(energy_contract(&c, 0.0, 0.0), (0.0, 10.0));
        c.curtailment_payoff_mode = CurtailmentPayoffMode::AdditiveCredit;
        c.curtailment_credit_usd_per_mwh = 5.0;
        assert_eq!(energy_contract(&c, 1.0, 3.0), (6.5, 15.0));
        c.curtailment_payoff_mode = CurtailmentPayoffMode::StrikeReplacement;
        assert_eq!(energy_contract(&c, 1.0, 3.0), (-25.0, 5.0));
        for width in [-1.0, 5.0, 10.0, f64::INFINITY, f64::NAN] {
            c.power_tariff_half_width_usd_per_mwh = width;
            assert!(validate_terms(&c).is_err());
        }

        // Verify `advance_cohort` routes positive half-width cohorts through `band_dispatch` (2.0 EH/s)
        // rather than discrete step hysteresis (4.0 EH/s) at `expected_revenue == dispatch_cutoff == 10.0`.
        let mut live = cohort();
        live.initial_active_fraction = 1.0;
        live.power_tariff_half_width_usd_per_mwh = 2.0;
        assert_eq!(
            run_one(live, 0.0, 1.0)
                .unwrap()
                .1
                .proposed_active_hashrate_ehs,
            2.0
        );
    }
}
