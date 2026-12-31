//! Stage 5: closed liquidity stocks, execution impact and post-settlement routing.
//! All triggers use opening balances and the exogenous mark. Only after pricing
//! the combined order do corporate creditors and miner cohorts receive proceeds.
//! Corporate equity $E^{\text{corp}}_{m,t} \ge 0$ is a secondary-market value:
//! zero is absorbing but does not extinguish BTC, cash or creditor claims.

use std::collections::VecDeque;

use crate::engine2::{
    Engine2CohortSettlementState, Engine2SettlementState, Engine2Stage3State, Engine2StepOutput,
};
use crate::engine3::Engine3RoutingState;
use crate::rng::{RngStageId, SimulationError, StageId, StepStageRng};
use crate::scenario::{
    CorporateTreasuryConfig, Engine2MinersConfig, Engine3PoolGovernanceConfig,
    Engine5LiquidityCascadeConfig,
};

const HOURS_PER_DAY: f64 = 24.0;
const HOURS_PER_YEAR: f64 = 8_760.0;

/// One corporate balance sheet, in configuration order.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct CorporateTreasuryState {
    /// Unsold BTC.
    pub btc_holdings: f64,
    /// Outstanding unsecured convertibles in USD.
    pub convertible_debt_usd: f64,
    /// Outstanding senior secured debt in USD.
    pub secured_debt_usd: f64,
    /// Cash on the corporate balance sheet in USD.
    pub corporate_cash_usd: f64,
    /// Non-negative market value of corporate equity in USD (`0.0` = wipeout).
    pub corporate_equity_usd: f64,
    /// Secondary-market index sales already applied to equity in USD.
    pub cumulative_index_outflow_usd: f64,
}

/// Market and treasury slices owned by Stage 5 (`CONCEPT.md` §2.1, Table 1).
#[derive(Debug, Clone, PartialEq)]
pub struct Engine5State {
    /// Current spot log-price.
    pub log_btc_price: f64,
    /// Current spot mark in USD/BTC.
    pub spot_btc_price_usd: f64,
    /// Previous exogenous mark in USD/BTC, or the initial spot at step zero.
    pub prev_exo_btc_price_usd: f64,
    /// Newest-first log-prices, including the current mark and both lag endpoints.
    pub log_price_history: VecDeque<f64>,
    /// Regular grid interval in hours, including when the last step is shorter.
    pub grid_time_step_hours: f64,
    /// Oldest-first squared spot log-returns for lagged realized volatility.
    pub squared_return_ring: VecDeque<f64>,
    /// Annualized realized volatility through the current mark.
    pub realized_vol_annual: f64,
    /// Remaining redeemable spot ETF stock in BTC.
    pub etf_aum_btc: f64,
    /// Remaining basis-trade spot hedges in BTC, distinct from ETF stock.
    pub basis_stock_btc: f64,
    /// Annualized futures basis in percentage points.
    pub futures_basis_annual_pct: f64,
    /// Open derivatives positions in BTC.
    pub derivatives_open_interest_btc: f64,
    /// Occupied OTC inventory in BTC.
    pub otc_inventory_used_btc: f64,
    /// Signed temporary log-price dislocation.
    pub temporary_dislocation: f64,
    /// Balance sheets parallel to the configured corporate entities.
    pub corporate_treasuries: Vec<CorporateTreasuryState>,
}

fn invalid(detail: &'static str) -> SimulationError {
    SimulationError::InvalidLiquidityCascadeState { detail }
}

fn finite(value: f64, detail: &'static str) -> Result<f64, SimulationError> {
    if value.is_finite() {
        Ok(value)
    } else {
        Err(SimulationError::NonFiniteArithmetic {
            stage: StageId::Stage5Engine5Cascade,
            detail,
        })
    }
}

fn positive(x: f64) -> bool {
    x.is_finite() && x > 0.0
}

fn nonnegative(x: f64) -> bool {
    x.is_finite() && x >= 0.0
}

fn check_hours(step_hours: f64) -> Result<(), SimulationError> {
    if !positive(step_hours) || step_hours > HOURS_PER_DAY || step_hours / HOURS_PER_DAY == 0.0 {
        return Err(SimulationError::InvalidStepDurationHours { step_hours });
    }
    Ok(())
}

// Validate the numerical domains even for callers constructing public records directly.
fn validate_config(c: &Engine5LiquidityCascadeConfig) -> Result<(), SimulationError> {
    let x0 = libm::log(c.initial_btc_price_usd);
    if ![
        c.initial_btc_price_usd,
        c.min_denominator_btc,
        c.min_denominator_usd,
        c.normal_daily_adv_usd,
        c.realized_vol_window_days,
        c.etf_momentum_window_days,
        c.depth_floor_fraction,
        c.temporary_impact_exponent_nu,
        c.maintenance_margin_band,
        c.derivatives_cascade_drawdown_trigger,
    ]
    .into_iter()
    .all(positive)
        || ![
            c.min_log_price_clamp,
            c.max_log_price_clamp,
            c.initial_temporary_dislocation,
            c.initial_futures_basis_annual_pct,
            c.equilibrium_futures_basis_annual_pct,
            c.basis_hurdle_annual_pct,
        ]
        .into_iter()
        .all(f64::is_finite)
        || !(c.min_log_price_clamp < x0 && x0 < c.max_log_price_clamp)
        || c.depth_floor_fraction > 1.0
        || c.maintenance_margin_band > 1.0
        || c.derivatives_cascade_drawdown_trigger >= 1.0
        || c.temporary_impact_exponent_nu > 2.0
        || c.etf_max_aum_btc < c.etf_initial_aum_btc
        || !(0.0..=1.0).contains(&c.otc_eligible_flow_fraction)
        || c.otc_initial_inventory_used_btc > c.otc_max_inventory_btc
        || ![
            c.volatility_depth_decay_alpha,
            c.velocity_depth_decay_beta,
            c.permanent_impact_gamma,
            c.temporary_impact_eta,
            c.temporary_reversion_rate_per_day,
            c.otc_initial_inventory_used_btc,
            c.otc_max_inventory_btc,
            c.otc_replenishment_btc_per_day,
            c.etf_initial_aum_btc,
            c.etf_max_aum_btc,
            c.etf_inflow_return_sensitivity,
            c.etf_outflow_return_sensitivity,
            c.basis_initial_stock_btc,
            c.basis_reversion_rate_per_day,
            c.basis_return_sensitivity_pct,
            c.basis_unwind_btc_per_annual_pct,
            c.narrative_shock_intensity_per_year,
            c.narrative_shock_liquidation_btc,
            c.derivatives_open_interest_btc,
            c.derivatives_oi_replenishment_rate_per_day,
        ]
        .into_iter()
        .all(nonnegative)
    {
        return Err(invalid(
            "invalid liquidity, impact, stock or hazard parameters",
        ));
    }
    for t in &c.corporate_treasuries {
        if ![
            t.btc_holdings,
            t.initial_mnav_multiple,
            t.cost_basis_usd_per_btc,
            t.index_exclusion_window_days,
        ]
        .into_iter()
        .all(positive)
            || ![
                t.convertible_debt_usd,
                t.secured_debt_usd,
                t.initial_corporate_cash_usd,
                t.equity_btc_leverage_beta,
                t.index_exclusion_equity_outflow_usd,
                t.index_exclusion_start_day,
                t.index_outflow_equity_impact,
                t.covenant_mnav_threshold,
                t.liquidation_ltv_threshold,
                t.secured_ltv_liquidation_threshold,
                t.forced_sale_rate_per_day,
            ]
            .into_iter()
            .all(nonnegative)
        {
            return Err(invalid("invalid corporate treasury or exclusion window"));
        }
    }
    Ok(())
}

fn window_lengths(
    c: &Engine5LiquidityCascadeConfig,
    hours: f64,
) -> Result<(usize, usize), SimulationError> {
    check_hours(hours)?;
    let lag = libm::floor(HOURS_PER_DAY * c.etf_momentum_window_days / hours);
    let vol = libm::ceil(HOURS_PER_DAY * c.realized_vol_window_days / hours).max(1.0);
    let capacity = (isize::MAX as usize / size_of::<f64>()) as f64;
    if lag >= capacity || vol >= capacity {
        return Err(invalid("history length exceeds addressable storage"));
    }
    Ok((lag as usize + 2, vol as usize))
}

fn filled_window(len: usize, value: f64) -> Result<VecDeque<f64>, SimulationError> {
    let mut window = VecDeque::new();
    window
        .try_reserve_exact(len + 1)
        .map_err(|_| invalid("cannot allocate price or volatility history"))?;
    window.resize(len, value);
    Ok(window)
}

impl Engine5State {
    /// Resets all stocks, flat pre-origin prices and diffusion-volatility warm-up slots.
    ///
    /// # Errors
    /// Returns [`SimulationError`] for an invalid grid, configuration, volatility,
    /// unrepresentable window or non-finite initial balance.
    pub fn from_config(
        config: &Engine5LiquidityCascadeConfig,
        grid_time_step_hours: f64,
        btc_vol_annual: f64,
    ) -> Result<Self, SimulationError> {
        validate_config(config)?;
        let (history_len, k_vol) = window_lengths(config, grid_time_step_hours)?;
        if !positive(btc_vol_annual) {
            return Err(invalid("BTC diffusion volatility must be positive"));
        }
        let log_btc_price = libm::log(config.initial_btc_price_usd);
        let warm = finite(
            btc_vol_annual * btc_vol_annual * (grid_time_step_hours / HOURS_PER_YEAR),
            "initial squared log-return",
        )?;
        let mut corporate_treasuries = Vec::with_capacity(config.corporate_treasuries.len());
        for t in &config.corporate_treasuries {
            corporate_treasuries.push(CorporateTreasuryState {
                btc_holdings: t.btc_holdings,
                convertible_debt_usd: t.convertible_debt_usd,
                secured_debt_usd: t.secured_debt_usd,
                corporate_cash_usd: t.initial_corporate_cash_usd,
                corporate_equity_usd: finite(
                    t.initial_mnav_multiple * t.btc_holdings * config.initial_btc_price_usd,
                    "initial corporate equity",
                )?,
                cumulative_index_outflow_usd: 0.0,
            });
        }
        let state = Self {
            log_btc_price,
            spot_btc_price_usd: config.initial_btc_price_usd,
            prev_exo_btc_price_usd: config.initial_btc_price_usd,
            log_price_history: filled_window(history_len, log_btc_price)?,
            grid_time_step_hours,
            squared_return_ring: filled_window(k_vol, warm)?,
            realized_vol_annual: btc_vol_annual,
            etf_aum_btc: config.etf_initial_aum_btc,
            basis_stock_btc: config.basis_initial_stock_btc,
            futures_basis_annual_pct: config.initial_futures_basis_annual_pct,
            derivatives_open_interest_btc: config.derivatives_open_interest_btc,
            otc_inventory_used_btc: config.otc_initial_inventory_used_btc,
            temporary_dislocation: config.initial_temporary_dislocation,
            corporate_treasuries,
        };
        state.validate(config)?;
        Ok(state)
    }

    /// Checks numerical domains, window layout, stock bounds and treasury alignment.
    ///
    /// # Errors
    /// Returns [`SimulationError`] for invalid grid hours, parameters or market state.
    pub fn validate(&self, config: &Engine5LiquidityCascadeConfig) -> Result<(), SimulationError> {
        validate_config(config)?;
        let (history_len, k_vol) = window_lengths(config, self.grid_time_step_hours)?;
        if !positive(self.spot_btc_price_usd)
            || !positive(self.prev_exo_btc_price_usd)
            || self.log_price_history.len() != history_len
            || self.log_price_history.front() != Some(&self.log_btc_price)
            || self
                .log_price_history
                .iter()
                .any(|x| !(config.min_log_price_clamp..=config.max_log_price_clamp).contains(x))
            || self.squared_return_ring.len() != k_vol
            || !self.squared_return_ring.iter().copied().all(nonnegative)
            || !nonnegative(self.realized_vol_annual)
        {
            return Err(invalid(
                "invalid spot, price history or realized volatility",
            ));
        }
        if !self.futures_basis_annual_pct.is_finite()
            || !self.temporary_dislocation.is_finite()
            || !(0.0..=config.etf_max_aum_btc).contains(&self.etf_aum_btc)
            || !(0.0..=config.basis_initial_stock_btc).contains(&self.basis_stock_btc)
            || !(0.0..=config.derivatives_open_interest_btc)
                .contains(&self.derivatives_open_interest_btc)
            || !(0.0..=config.otc_max_inventory_btc).contains(&self.otc_inventory_used_btc)
            || self.corporate_treasuries.len() != config.corporate_treasuries.len()
        {
            return Err(invalid(
                "invalid cascade stock, basis, dislocation or treasury count",
            ));
        }
        for (s, c) in self
            .corporate_treasuries
            .iter()
            .zip(&config.corporate_treasuries)
        {
            if !(0.0..=c.btc_holdings).contains(&s.btc_holdings)
                || !(0.0..=c.convertible_debt_usd).contains(&s.convertible_debt_usd)
                || !(0.0..=c.secured_debt_usd).contains(&s.secured_debt_usd)
                || !nonnegative(s.corporate_cash_usd)
                || !nonnegative(s.corporate_equity_usd)
                || !(0.0..=c.index_exclusion_equity_outflow_usd)
                    .contains(&s.cumulative_index_outflow_usd)
            {
                return Err(invalid("invalid treasury balance or index outflow"));
            }
        }
        Ok(())
    }
}

/// Integrates the OU decay kernel against unit forcing held constant for a step.
///
/// # Guarantees
/// Returns the exact zero-rate limit and uses `expm1` to avoid cancellation near zero.
///
/// # Caller requirements
/// Supply a finite nonnegative reversion rate per day and a finite positive duration in days.
///
/// # Errors
/// Returns [`SimulationError::InvalidLiquidityCascadeState`] for invalid arguments and
/// [`SimulationError::NonFiniteArithmetic`] on overflow.
///
/// # Cancellation and commit point
/// Pure, synchronous calculation with no mutable state or cancellation point.
///
/// # Non-guarantees
/// Does not integrate a forcing function that changes within the interval.
///
/// # Examples
/// ```
/// use powsec_core::engine5::continuous_time_ou_forcing_integral;
/// assert_eq!(continuous_time_ou_forcing_integral(0.0, 0.5)?, 0.5);
/// # Ok::<(), powsec_core::rng::SimulationError>(())
/// ```
pub fn continuous_time_ou_forcing_integral(
    reversion_rate_per_day: f64,
    step_days: f64,
) -> Result<f64, SimulationError> {
    if !nonnegative(reversion_rate_per_day) || !positive(step_days) {
        return Err(invalid("OU rate must be nonnegative and duration positive"));
    }
    if reversion_rate_per_day == 0.0 {
        return Ok(step_days);
    }
    let exponent = finite(-reversion_rate_per_day * step_days, "OU decay exponent")?;
    finite(
        -libm::expm1(exponent) / reversion_rate_per_day,
        "OU forcing integral",
    )
}

/// Stress observations and execution ledger for a single corporate treasury.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct CorporateTreasuryStepOutput {
    /// Opening equity divided by gross BTC value at the exogenous mark, or zero without BTC.
    pub opening_gross_mnav: f64,
    /// Opening positive net debt divided by gross BTC value, or zero without BTC.
    pub opening_net_ltv: f64,
    /// Opening secured debt divided by gross BTC value, or zero without BTC.
    pub opening_secured_ltv: f64,
    /// This step's passive secondary equity outflow in USD.
    pub index_outflow_increment_usd: f64,
    /// Closing equity value in USD after BTC and passive-flow effects.
    pub closing_corporate_equity_usd: f64,
    /// Whether either opening stress gate was breached with BTC remaining.
    pub forced_sale_triggered: bool,
    /// BTC disposed of under the sale hazard.
    pub btc_sold: f64,
    /// Executed sale proceeds in USD.
    pub sale_proceeds_usd: f64,
    /// USD proceeds paid to senior creditors.
    pub secured_debt_repaid_usd: f64,
    /// USD proceeds paid to convertible creditors after senior repayment.
    pub convertible_debt_repaid_usd: f64,
    /// USD retained after both repayments.
    pub cash_retained_usd: f64,
    /// Informational closing unrealized profit or loss in USD, not a stress input.
    pub accounting_unrealized_pnl_usd: f64,
}

/// Settlement result for one miner cohort in configuration order.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct MinerSettlementCohortOutput {
    /// Closing USD cash, frozen for previously insolvent miners.
    pub settled_cash_usd: f64,
    /// First transition to permanent shutdown during this step.
    pub newly_insolvent: bool,
    /// Absorbing insolvency flag after execution.
    pub permanently_insolvent: bool,
    /// Next-step active mining hashrate in EH/s.
    pub committed_active_hashrate_ehs: f64,
}

/// Stage 5 order, impact, execution and settlement audit trail (`CONCEPT.md` §2.7).
#[derive(Debug, Clone, PartialEq)]
pub struct Engine5StepOutput {
    /// Interpolated log-price at the momentum lookback boundary.
    pub interpolated_lagged_log_price: f64,
    /// Exogenous log-price relative to that boundary.
    pub etf_momentum_log_return: f64,
    /// Signed net ETF redemptions in BTC (negative for creations).
    pub q_etf_spot_btc: f64,
    /// Unwound spot hedges in BTC.
    pub q_basis_btc: f64,
    /// Combined ETF and basis sales in BTC.
    pub q_etf_total_btc: f64,
    /// Next annualized futures basis in percentage points.
    pub closing_futures_basis_annual_pct: f64,
    /// Combined corporate liquidations in BTC.
    pub q_corp_total_btc: f64,
    /// Distressed miner sales already deducted from Stage 3 inventories in BTC.
    pub q_miner_btc: f64,
    /// Number of narrative shock arrivals.
    pub narrative_shock_events: u64,
    /// Narrative liquidation impulse in BTC.
    pub q_narrative_btc: f64,
    /// Derivatives liquidations from maintenance-margin breaches in BTC.
    pub q_margin_btc: f64,
    /// Narrative and margin sales in BTC, never eligible for OTC execution.
    pub q_deriv_total_btc: f64,
    /// Occupied OTC capacity released before admission in BTC.
    pub otc_replenished_btc: f64,
    /// Occupied OTC inventory after replenishment but before new flow in BTC.
    pub otc_pre_admission_used_btc: f64,
    /// Available OTC capacity before admitting orders in BTC.
    pub otc_headroom_btc: f64,
    /// Signed eligible BTC orders; only net sales can consume OTC capacity.
    pub q_eligible_btc: f64,
    /// Sales executed off-book in BTC.
    pub q_otc_absorbed_btc: f64,
    /// Signed orders reaching the lit market in BTC.
    pub q_lit_btc: f64,
    /// Signed orders before OTC absorption in BTC.
    pub q_raw_btc: f64,
    /// Lagged annualized realized volatility used for liquidity contraction.
    pub opening_realized_vol_annual: f64,
    /// Annualized realized volatility including this step's spot return.
    pub closing_realized_vol_annual: f64,
    /// Lit dollar notional relative to normal step volume.
    pub baseline_sell_velocity_ratio: f64,
    /// Contracted liquidity in USD/day.
    pub effective_daily_liquidity_usd: f64,
    /// Lit dollar notional relative to contracted step volume.
    pub effective_sell_velocity_ratio: f64,
    /// Signed permanent contribution to the spot log-return.
    pub permanent_log_impact: f64,
    /// Opening temporary dislocation in log-price units.
    pub opening_temporary_dislocation: f64,
    /// Closing temporary dislocation in log-price units.
    pub closing_temporary_dislocation: f64,
    /// Clamped closing spot log-price.
    pub closing_log_btc_price: f64,
    /// Closing spot price in USD/BTC.
    pub closing_spot_btc_price_usd: f64,
    /// Blended eligible execution price in USD/BTC, or the exogenous mark for zero volume.
    pub execution_btc_price_usd: f64,
    /// Corporate ledgers in configuration order.
    pub treasuries: Vec<CorporateTreasuryStepOutput>,
    /// Miner ledgers in configuration order.
    pub miner_settlements: Vec<MinerSettlementCohortOutput>,
    /// Post-settlement network hashrate in EH/s used for routing.
    pub committed_active_fleet_hashrate_ehs: f64,
    /// Number of 32-bit words drawn by this call.
    pub rng_words_consumed: u128,
}

// Orders are sized before the common execution price exists. Neither equity repricing
// nor settlement can feed back into the opening covenant tests.
struct TreasuryOrder {
    gross_mnav: f64,
    net_ltv: f64,
    secured_ltv: f64,
    triggered: bool,
    btc_sold: f64,
    index_flow: f64,
    equity: f64,
}

#[allow(clippy::too_many_arguments)]
fn treasury_order(
    c: &CorporateTreasuryConfig,
    s: &CorporateTreasuryState,
    mark: f64,
    exo_return: f64,
    start_day: f64,
    days: f64,
    usd_floor: f64,
    corp_gate_enabled: bool,
) -> Result<TreasuryOrder, SimulationError> {
    let (gross_mnav, net_ltv, secured_ltv) = if s.btc_holdings == 0.0 {
        (0.0, 0.0, 0.0)
    } else {
        let collateral = finite(s.btc_holdings * mark, "corporate BTC collateral")?;
        let net = (s.convertible_debt_usd + s.secured_debt_usd - s.corporate_cash_usd).max(0.0);
        (
            finite(s.corporate_equity_usd / collateral, "gross mNAV")?,
            finite(net / collateral, "net LTV")?,
            finite(s.secured_debt_usd / collateral, "secured LTV")?,
        )
    };
    let triggered = corp_gate_enabled
        && ((gross_mnav < c.covenant_mnav_threshold && net_ltv > c.liquidation_ltv_threshold)
            || secured_ltv > c.secured_ltv_liquidation_threshold);
    let btc_sold = if triggered {
        s.btc_holdings * -libm::expm1(-c.forced_sale_rate_per_day * days)
    } else {
        0.0
    };
    let window = c.index_exclusion_window_days;
    let start = c.index_exclusion_start_day;
    let end = finite(start + window, "index exclusion end day")?;
    let overlap = ((start_day + days).min(end) - start_day.max(start)).max(0.0);
    let total = c.index_exclusion_equity_outflow_usd;
    let index_flow = finite(total * (overlap / window), "index outflow increment")?
        .min((total - s.cumulative_index_outflow_usd).max(0.0));
    let equity = if s.corporate_equity_usd == 0.0 {
        0.0
    } else {
        let den = s.corporate_equity_usd.max(usd_floor);
        let ratio = index_flow / den;
        let outflow_log1p = finite(
            if ratio.is_finite() {
                libm::log1p(ratio)
            } else {
                libm::log(index_flow) - libm::log(den)
            },
            "corporate index outflow log1p",
        )?;
        let equity_return = finite(
            c.equity_btc_leverage_beta * exo_return - c.index_outflow_equity_impact * outflow_log1p,
            "corporate equity log-return",
        )?;
        let raw_equity = finite(
            s.corporate_equity_usd * libm::exp(equity_return),
            "closing corporate equity",
        )?;
        if raw_equity < usd_floor {
            0.0
        } else {
            raw_equity
        }
    };
    Ok(TreasuryOrder {
        gross_mnav,
        net_ltv,
        secured_ltv,
        triggered,
        btc_sold,
        index_flow,
        equity,
    })
}

fn settle_treasury(
    c: &CorporateTreasuryConfig,
    s: &mut CorporateTreasuryState,
    order: TreasuryOrder,
    execution: f64,
    close: f64,
) -> Result<CorporateTreasuryStepOutput, SimulationError> {
    let proceeds = finite(order.btc_sold * execution, "corporate sale proceeds")?;
    let senior = s.secured_debt_usd.min(proceeds);
    let convertible = s.convertible_debt_usd.min(proceeds - senior);
    let retained = proceeds - senior - convertible;
    s.corporate_cash_usd = finite(s.corporate_cash_usd + retained, "closing corporate cash")?;
    s.secured_debt_usd -= senior;
    s.convertible_debt_usd -= convertible;
    s.btc_holdings -= order.btc_sold;
    s.corporate_equity_usd = order.equity;
    s.cumulative_index_outflow_usd = (s.cumulative_index_outflow_usd + order.index_flow)
        .min(c.index_exclusion_equity_outflow_usd);
    Ok(CorporateTreasuryStepOutput {
        opening_gross_mnav: order.gross_mnav,
        opening_net_ltv: order.net_ltv,
        opening_secured_ltv: order.secured_ltv,
        index_outflow_increment_usd: order.index_flow,
        closing_corporate_equity_usd: order.equity,
        forced_sale_triggered: order.triggered,
        btc_sold: order.btc_sold,
        sale_proceeds_usd: proceeds,
        secured_debt_repaid_usd: senior,
        convertible_debt_repaid_usd: convertible,
        cash_retained_usd: retained,
        accounting_unrealized_pnl_usd: finite(
            s.btc_holdings * (close - c.cost_basis_usd_per_btc),
            "corporate unrealized P&L",
        )?,
    })
}

fn miner_orders(
    cfg: &Engine2MinersConfig,
    post: &Engine2Stage3State,
    orders: &Engine2StepOutput,
    opening: &Engine2SettlementState,
) -> Result<f64, SimulationError> {
    let count = cfg.cohorts.len();
    if count == 0
        || post.cohorts.len() != count
        || orders.cohorts.len() != count
        || opening.cohorts.len() != count
    {
        return Err(SimulationError::InvalidMinerState {
            detail: "Stage 5 requires matching nonempty miner cohorts",
        });
    }
    let mut sales = 0.0;
    for (((s, order), balance), cohort) in opening
        .cohorts
        .iter()
        .zip(&orders.cohorts)
        .zip(&post.cohorts)
        .zip(&cfg.cohorts)
    {
        if !s.cash_usd.is_finite()
            || !order.pre_financing_cash_usd.is_finite()
            || !nonnegative(s.active_hashrate_ehs)
            || !nonnegative(balance.btc_treasury)
            || !nonnegative(order.revolver_draw_usd)
            || !nonnegative(order.distressed_btc_sale)
            || !nonnegative(order.proposed_active_hashrate_ehs)
            || order.proposed_active_hashrate_ehs > cohort.installed_hashrate_ehs
            || (s.permanently_insolvent
                && (order.distressed_btc_sale != 0.0
                    || order.revolver_draw_usd != 0.0
                    || balance.btc_treasury != 0.0))
        {
            return Err(SimulationError::InvalidMinerState {
                detail: "invalid Stage 3 order, inventory or opening miner settlement",
            });
        }
        sales += order.distressed_btc_sale;
    }
    finite(sales, "aggregate miner sales")?;
    if sales != orders.total_distressed_btc_sales {
        return Err(SimulationError::InvalidMinerState {
            detail: "aggregate distressed sales disagree with cohort orders",
        });
    }
    Ok(sales)
}

fn settle_miners(
    post: &Engine2Stage3State,
    orders: &Engine2StepOutput,
    opening: &Engine2SettlementState,
    execution: f64,
) -> Result<Vec<MinerSettlementCohortOutput>, SimulationError> {
    let mut settlements = Vec::with_capacity(opening.cohorts.len());
    for ((s, order), balance) in opening
        .cohorts
        .iter()
        .zip(&orders.cohorts)
        .zip(&post.cohorts)
    {
        let settled_cash_usd = if s.permanently_insolvent {
            s.cash_usd
        } else {
            finite(
                order.pre_financing_cash_usd
                    + order.revolver_draw_usd
                    + order.distressed_btc_sale * execution,
                "settled miner cash",
            )?
        };
        let newly_insolvent =
            !s.permanently_insolvent && settled_cash_usd < 0.0 && balance.btc_treasury == 0.0;
        let permanently_insolvent = s.permanently_insolvent || newly_insolvent;
        settlements.push(MinerSettlementCohortOutput {
            settled_cash_usd,
            newly_insolvent,
            permanently_insolvent,
            committed_active_hashrate_ehs: if permanently_insolvent {
                0.0
            } else {
                order.proposed_active_hashrate_ehs
            },
        });
    }
    Ok(settlements)
}

/// Prices one Stage 5 cascade and settles the corporate and miner ledgers.
///
/// # Guarantees
/// Uses only opening stress observations to size orders, replenishes OTC capacity
/// before absorption, and prices the residual lit flow with exact held-forcing OU
/// decay. All eligible orders share one execution mark. Routing uses the surviving
/// fleet and the closing Stage 4 activation flag. Only narrative arrivals draw words.
///
/// # Caller requirements
/// Use matching validated configurations and cohort order, post-sale Stage 3 BTC
/// inventories, opening settlement balances, and the Stage 5 stream for this step.
/// Supply the Stage 0 exogenous mark, its non-overlapping log-return and relative
/// drawdown. The grid determines calendar offsets even for a shorter final step.
///
/// # Errors
/// Returns [`SimulationError`] for wrong RNG stage, exhausted word budget, invalid
/// duration, configuration, state, orders or routing, or non-finite arithmetic.
///
/// # Cancellation and commit point
/// Synchronous with no cancellation polling. Market, miner and routing states are
/// written together only after pricing, settlement and routing succeed. RNG words
/// already drawn are not rewound on error; retry with a fresh step stream.
///
/// # Non-guarantees
/// Does not roll back earlier stages, sell miner BTC twice, or model intrastep
/// changes to the forcing rate. Cost-basis P&L is informational only.
///
/// # Examples
/// ```
/// # use powsec_core::engine2::{Engine2Stage3State, Engine2StepOutput, Engine2SettlementState};
/// # use powsec_core::engine3::Engine3RoutingState;
/// # use powsec_core::engine5::{Engine5State, advance_engine5_step};
/// # use powsec_core::rng::{RngStageId, SimulationError, StepStageRng};
/// # use powsec_core::scenario::ScenarioConfig;
/// # fn first_flat_step(cfg: &ScenarioConfig, market: &mut Engine5State, post: &Engine2Stage3State,
/// # orders: &Engine2StepOutput, miners: &mut Engine2SettlementState, routing: &mut Engine3RoutingState,
/// # active: bool, seed: &[u8; 32], word_limit: u32) -> Result<(), SimulationError> {
/// let mut rng = StepStageRng::new(seed, 0, RngStageId::Stage5Engine5Cascade, 0, word_limit);
/// let hours = market.grid_time_step_hours;
/// let mark = market.spot_btc_price_usd;
/// let step = advance_engine5_step(
///     &cfg.engine5_liquidity_cascade, &cfg.engine2_miners, &cfg.engine3_pool_governance,
///     cfg.exogenous_factors.btc_vol_annual, market, post, orders, miners, active,
///     routing, 0, hours, mark, 0.0, 0.0, &mut rng,
/// )?;
/// assert_eq!(step.committed_active_fleet_hashrate_ehs, routing.active_fleet_hashrate_ehs);
/// # Ok(()) }
/// ```
#[allow(clippy::too_many_arguments)]
pub fn advance_engine5_step(
    cascade_cfg: &Engine5LiquidityCascadeConfig,
    miners_cfg: &Engine2MinersConfig,
    governance_cfg: &Engine3PoolGovernanceConfig,
    btc_vol_annual: f64,
    state: &mut Engine5State,
    miner_stage3_post: &Engine2Stage3State,
    miner_step_out: &Engine2StepOutput,
    miner_settlement: &mut Engine2SettlementState,
    closing_soft_fork_active: bool,
    routing_state: &mut Engine3RoutingState,
    step_index: u64,
    step_hours: f64,
    exo_btc_price_usd: f64,
    non_overlapping_exo_btc_log_return: f64,
    intra_step_relative_drawdown: f64,
    rng: &mut StepStageRng,
) -> Result<Engine5StepOutput, SimulationError> {
    advance_engine5_step_with_ablation(
        cascade_cfg,
        miners_cfg,
        governance_cfg,
        btc_vol_annual,
        state,
        miner_stage3_post,
        miner_step_out,
        miner_settlement,
        closing_soft_fork_active,
        routing_state,
        step_index,
        step_hours,
        exo_btc_price_usd,
        non_overlapping_exo_btc_log_return,
        intra_step_relative_drawdown,
        rng,
        true,
        None,
    )
}

#[allow(clippy::too_many_arguments)]
pub(crate) fn advance_engine5_step_with_ablation(
    cascade_cfg: &Engine5LiquidityCascadeConfig,
    miners_cfg: &Engine2MinersConfig,
    governance_cfg: &Engine3PoolGovernanceConfig,
    btc_vol_annual: f64,
    state: &mut Engine5State,
    miner_stage3_post: &Engine2Stage3State,
    miner_step_out: &Engine2StepOutput,
    miner_settlement: &mut Engine2SettlementState,
    closing_soft_fork_active: bool,
    routing_state: &mut Engine3RoutingState,
    step_index: u64,
    step_hours: f64,
    exo_btc_price_usd: f64,
    non_overlapping_exo_btc_log_return: f64,
    intra_step_relative_drawdown: f64,
    rng: &mut StepStageRng,
    depth_evap_and_corp_gate_enabled: bool,
    engine3_static_init_shares: Option<&[f64]>,
) -> Result<Engine5StepOutput, SimulationError> {
    rng.ensure_stage(RngStageId::Stage5Engine5Cascade)?;
    let starting_words = rng.words_consumed();
    let c = cascade_cfg;
    check_hours(step_hours)?;
    state.validate(c)?;
    if !positive(btc_vol_annual)
        || !positive(exo_btc_price_usd)
        || !non_overlapping_exo_btc_log_return.is_finite()
        || !(0.0..=1.0).contains(&intra_step_relative_drawdown)
    {
        return Err(invalid(
            "invalid diffusion volatility, exogenous mark, return or drawdown",
        ));
    }
    let q_miner_btc = miner_orders(
        miners_cfg,
        miner_stage3_post,
        miner_step_out,
        miner_settlement,
    )?;
    let days = step_hours / HOURS_PER_DAY;
    let start_day = (step_index as f64) * state.grid_time_step_hours / HOURS_PER_DAY;
    let mark = exo_btc_price_usd;
    let log_mark = libm::log(mark);

    // Disjoint spot ETF and cash-and-carry stocks. Validation guarantees both lag endpoints.
    let lag = HOURS_PER_DAY * c.etf_momentum_window_days / state.grid_time_step_hours;
    let k = libm::floor(lag) as usize;
    let alpha = lag - k as f64;
    let interpolated_lagged_log_price = finite(
        (1.0 - alpha) * state.log_price_history[k] + alpha * state.log_price_history[k + 1],
        "interpolated ETF lag",
    )?;
    let etf_momentum_log_return = finite(log_mark - interpolated_lagged_log_price, "ETF momentum")?;
    let q_etf_spot_btc = if etf_momentum_log_return > 0.0 && c.etf_inflow_return_sensitivity > 0.0 {
        let rate = finite(
            c.etf_inflow_return_sensitivity * etf_momentum_log_return,
            "ETF creation hazard",
        )?;
        let creation = state.etf_aum_btc * -libm::expm1(-rate * days);
        -creation.min(c.etf_max_aum_btc - state.etf_aum_btc)
    } else {
        let rate = c.etf_outflow_return_sensitivity * (-etf_momentum_log_return).max(0.0);
        let hazard = finite(
            if c.etf_proportional_outflow_mode {
                rate
            } else {
                rate / state.etf_aum_btc.max(c.min_denominator_btc)
            },
            "ETF redemption hazard",
        )?;
        state.etf_aum_btc * -libm::expm1(-hazard * days)
    };
    let unwind = finite(
        c.basis_unwind_btc_per_annual_pct
            * (c.basis_hurdle_annual_pct - state.futures_basis_annual_pct).max(0.0)
            * days,
        "basis unwind",
    )?;
    let q_basis_btc = state.basis_stock_btc.min(unwind);
    let q_etf_total_btc = finite(q_etf_spot_btc + q_basis_btc, "ETF and basis sales")?;
    let equilibrium = c.equilibrium_futures_basis_annual_pct;
    let closing_futures_basis_annual_pct = finite(
        equilibrium
            + libm::exp(-c.basis_reversion_rate_per_day * days)
                * (state.futures_basis_annual_pct - equilibrium)
            + c.basis_return_sensitivity_pct * non_overlapping_exo_btc_log_return,
        "closing futures basis",
    )?;

    let mut orders = Vec::with_capacity(c.corporate_treasuries.len());
    let mut q_corp_total_btc = 0.0;
    for (cfg, s) in c
        .corporate_treasuries
        .iter()
        .zip(&state.corporate_treasuries)
    {
        let order = treasury_order(
            cfg,
            s,
            mark,
            non_overlapping_exo_btc_log_return,
            start_day,
            days,
            c.min_denominator_usd,
            depth_evap_and_corp_gate_enabled,
        )?;
        q_corp_total_btc += order.btc_sold;
        orders.push(order);
    }
    let q_eligible_btc = finite(
        q_etf_total_btc + q_corp_total_btc + q_miner_btc,
        "eligible volume",
    )?;

    // Only the margin channel depletes open interest. Replenishment also runs on quiet steps.
    let narrative_shock_events =
        rng.sample_poisson(c.narrative_shock_intensity_per_year * (step_hours / HOURS_PER_YEAR))?;
    let q_narrative_btc = narrative_shock_events as f64 * c.narrative_shock_liquidation_btc;
    let breach = (intra_step_relative_drawdown - c.derivatives_cascade_drawdown_trigger).max(0.0);
    let margin_exponent = finite(
        -breach / c.maintenance_margin_band,
        "margin liquidation exponent",
    )?;
    let q_margin_btc = state.derivatives_open_interest_btc * -libm::expm1(margin_exponent);
    let q_deriv_total_btc = finite(q_narrative_btc + q_margin_btc, "derivatives sales")?;
    let post_oi = state.derivatives_open_interest_btc - q_margin_btc;
    let refill = -libm::expm1(-c.derivatives_oi_replenishment_rate_per_day * days);
    let closing_oi = finite(
        post_oi + refill * (c.derivatives_open_interest_btc - post_oi),
        "replenished open interest",
    )?
    .min(c.derivatives_open_interest_btc);

    let otc_pre_admission_used_btc =
        (state.otc_inventory_used_btc - c.otc_replenishment_btc_per_day * days).max(0.0);
    let otc_replenished_btc = state.otc_inventory_used_btc - otc_pre_admission_used_btc;
    let otc_headroom_btc = (c.otc_max_inventory_btc - otc_pre_admission_used_btc).max(0.0);
    let q_otc_absorbed_btc =
        (c.otc_eligible_flow_fraction * q_eligible_btc.max(0.0)).min(otc_headroom_btc);
    let closing_otc = finite(
        otc_pre_admission_used_btc + q_otc_absorbed_btc,
        "closing OTC inventory",
    )?
    .min(c.otc_max_inventory_btc);
    let q_raw_btc = finite(q_eligible_btc + q_deriv_total_btc, "raw sell volume")?;
    // Subtract off-book sales before adding derivatives so small lit impulses survive.
    let eligible_lit = q_eligible_btc - q_otc_absorbed_btc;
    let q_lit_btc = eligible_lit + q_deriv_total_btc;

    let opening_realized_vol_annual = state.realized_vol_annual;
    let lit_usd = finite(q_lit_btc * mark, "lit dollar notional")?;
    let baseline_sell_velocity_ratio = finite(
        lit_usd / (c.normal_daily_adv_usd * days),
        "baseline sell velocity",
    )?;
    let excess_vol = (opening_realized_vol_annual / btc_vol_annual - 1.0).max(0.0);
    let contraction = finite(
        -c.volatility_depth_decay_alpha * excess_vol
            - c.velocity_depth_decay_beta * libm::fabs(baseline_sell_velocity_ratio),
        "liquidity contraction exponent",
    )?;
    let effective_daily_liquidity_usd = if depth_evap_and_corp_gate_enabled {
        c.normal_daily_adv_usd * c.depth_floor_fraction.max(libm::exp(contraction))
    } else {
        c.normal_daily_adv_usd
    };
    let effective_sell_velocity_ratio = finite(
        lit_usd / (effective_daily_liquidity_usd * days),
        "effective sell velocity",
    )?;
    let permanent_log_impact = finite(
        -c.permanent_impact_gamma * effective_sell_velocity_ratio * days,
        "permanent impact",
    )?;
    let opening_temporary_dislocation = state.temporary_dislocation;
    let rate = c.temporary_reversion_rate_per_day;
    let forcing = continuous_time_ou_forcing_integral(rate, days)?;
    // Odd-symmetric power law `copysign(|v|^nu, v)` equals `v^nu` bit-for-bit for all `v >= +0.0`
    // (`nu > 0`) and extends continuously to negative net sell velocities under ETF creation.
    let impact_velocity = libm::copysign(
        libm::pow(
            libm::fabs(effective_sell_velocity_ratio),
            c.temporary_impact_exponent_nu,
        ),
        effective_sell_velocity_ratio,
    );
    let closing_temporary_dislocation = finite(
        libm::exp(-rate * days) * opening_temporary_dislocation
            + c.temporary_impact_eta * impact_velocity * forcing,
        "temporary impact",
    )?;
    let closing_log_btc_price = finite(
        log_mark + permanent_log_impact
            - (closing_temporary_dislocation - opening_temporary_dislocation),
        "unclamped closing log-price",
    )?
    .clamp(c.min_log_price_clamp, c.max_log_price_clamp);
    let closing_spot_btc_price_usd = finite(libm::exp(closing_log_btc_price), "closing spot")?;
    let execution_btc_price_usd = if q_eligible_btc == 0.0 {
        mark
    } else {
        let mid = libm::sqrt(mark) * libm::sqrt(closing_spot_btc_price_usd);
        finite(
            (q_otc_absorbed_btc * mark + eligible_lit * mid) / q_eligible_btc,
            "blended execution price",
        )?
    };
    if closing_spot_btc_price_usd <= 0.0 || execution_btc_price_usd <= 0.0 {
        return Err(invalid("closing or execution price underflowed to zero"));
    }

    let mut closing_treasuries = state.corporate_treasuries.clone();
    let mut treasuries = Vec::with_capacity(orders.len());
    for ((cfg, s), order) in c
        .corporate_treasuries
        .iter()
        .zip(&mut closing_treasuries)
        .zip(orders)
    {
        treasuries.push(settle_treasury(
            cfg,
            s,
            order,
            execution_btc_price_usd,
            closing_spot_btc_price_usd,
        )?);
    }
    let miner_settlements = settle_miners(
        miner_stage3_post,
        miner_step_out,
        miner_settlement,
        execution_btc_price_usd,
    )?;
    let committed_active_hashrates: Vec<_> = miner_settlements
        .iter()
        .map(|m| m.committed_active_hashrate_ehs)
        .collect();
    let mut routing = Engine3RoutingState::compute_from_active_hashrates(
        miners_cfg,
        governance_cfg,
        &committed_active_hashrates,
        closing_soft_fork_active,
    )?;
    if let Some(static_shares) = engine3_static_init_shares {
        if static_shares.len() != governance_cfg.pools.len() {
            return Err(SimulationError::InvalidGovernanceState {
                detail: "static pool share slice length does not match configured pools",
            });
        }
        routing.pre_activation_filter_share = 0.0;
        routing.pool_shares = if routing.active_fleet_hashrate_ehs == 0.0 {
            None
        } else {
            Some(static_shares.to_vec())
        };
    }
    let committed_active_fleet_hashrate_ehs = routing.active_fleet_hashrate_ehs;

    // Sum in the same oldest-first order as the closing ring without mutating it yet.
    let step_log_ret = closing_log_btc_price - state.log_btc_price;
    let square = step_log_ret * step_log_ret;
    let k_vol = state.squared_return_ring.len();
    let sum_sq: f64 = state
        .squared_return_ring
        .iter()
        .skip(1)
        .copied()
        .chain([square])
        .sum();
    let closing_realized_vol_annual = finite(
        libm::sqrt((HOURS_PER_YEAR / (state.grid_time_step_hours * k_vol as f64)) * sum_sq),
        "closing realized volatility",
    )?;

    // Commit point: no further fallible calculations or routing lookups.
    state.prev_exo_btc_price_usd = mark;
    state.log_btc_price = closing_log_btc_price;
    state.spot_btc_price_usd = closing_spot_btc_price_usd;
    state.log_price_history.push_front(closing_log_btc_price);
    state.log_price_history.pop_back();
    state.squared_return_ring.push_back(square);
    state.squared_return_ring.pop_front();
    state.realized_vol_annual = closing_realized_vol_annual;
    state.etf_aum_btc = (state.etf_aum_btc - q_etf_spot_btc).min(c.etf_max_aum_btc);
    state.basis_stock_btc -= q_basis_btc;
    state.futures_basis_annual_pct = closing_futures_basis_annual_pct;
    state.derivatives_open_interest_btc = closing_oi;
    state.otc_inventory_used_btc = closing_otc;
    state.temporary_dislocation = closing_temporary_dislocation;
    state.corporate_treasuries = closing_treasuries;
    for (s, m) in miner_settlement.cohorts.iter_mut().zip(&miner_settlements) {
        *s = Engine2CohortSettlementState {
            cash_usd: m.settled_cash_usd,
            permanently_insolvent: m.permanently_insolvent,
            active_hashrate_ehs: m.committed_active_hashrate_ehs,
        };
    }
    *routing_state = routing;
    Ok(Engine5StepOutput {
        interpolated_lagged_log_price,
        etf_momentum_log_return,
        q_etf_spot_btc,
        q_basis_btc,
        q_etf_total_btc,
        closing_futures_basis_annual_pct,
        q_corp_total_btc,
        q_miner_btc,
        narrative_shock_events,
        q_narrative_btc,
        q_margin_btc,
        q_deriv_total_btc,
        otc_replenished_btc,
        otc_pre_admission_used_btc,
        otc_headroom_btc,
        q_eligible_btc,
        q_otc_absorbed_btc,
        q_lit_btc,
        q_raw_btc,
        opening_realized_vol_annual,
        closing_realized_vol_annual,
        baseline_sell_velocity_ratio,
        effective_daily_liquidity_usd,
        effective_sell_velocity_ratio,
        permanent_log_impact,
        opening_temporary_dislocation,
        closing_temporary_dislocation,
        closing_log_btc_price,
        closing_spot_btc_price_usd,
        execution_btc_price_usd,
        treasuries,
        miner_settlements,
        committed_active_fleet_hashrate_ehs,
        rng_words_consumed: rng.words_consumed() - starting_words,
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::engine2::advance_engine2_step;
    use crate::scenario::{ScenarioConfig, parse_and_validate_scenario_bytes};
    use crate::scenario_schema::ScenarioSchemaContract;

    type TestResult<T = ()> = Result<T, Box<dyn std::error::Error>>;
    const MARK: f64 = 256.0;

    struct Fixture {
        cfg: ScenarioConfig,
        state: Engine5State,
        post: Engine2Stage3State,
        orders: Engine2StepOutput,
        miners: Engine2SettlementState,
        routing: Engine3RoutingState,
    }

    impl Fixture {
        // Use the real cohort and routing layout. Isolate each flow channel by starting
        // with no sale orders, no shocks, and a flat depth curve of one BTC per day.
        fn new(configure: impl FnOnce(&mut Engine5LiquidityCascadeConfig)) -> TestResult<Self> {
            let schema = ScenarioSchemaContract::from_json_bytes(
                include_bytes!("../../../../configuration/scenario.schema.json"),
                16,
            )?;
            let mut cfg = parse_and_validate_scenario_bytes(
                include_bytes!("../../../../configuration/baseline-bitcoin-2026.json"),
                &schema,
                16,
            )?;
            let c = &mut cfg.engine5_liquidity_cascade;
            c.initial_btc_price_usd = MARK;
            c.min_log_price_clamp = 0.0;
            c.normal_daily_adv_usd = MARK;
            c.depth_floor_fraction = 1.0;
            c.permanent_impact_gamma = 1.0;
            c.temporary_impact_eta = 0.0;
            c.initial_temporary_dislocation = 0.0;
            c.narrative_shock_intensity_per_year = 0.0;
            c.etf_initial_aum_btc = 0.0;
            c.basis_initial_stock_btc = 0.0;
            c.otc_eligible_flow_fraction = 0.0;
            c.derivatives_open_interest_btc = 2.0;
            c.derivatives_cascade_drawdown_trigger = 0.25;
            c.maintenance_margin_band = 0.25;
            c.corporate_treasuries.clear();
            configure(c);
            let state =
                Engine5State::from_config(c, HOURS_PER_DAY, cfg.exogenous_factors.btc_vol_annual)?;
            let miners = Engine2SettlementState::from_config(&cfg.engine2_miners)?;
            let mut post = Engine2Stage3State::from_config(&cfg.engine2_miners)?;
            let routing = Engine3RoutingState::initial_from_config(
                &cfg.engine2_miners,
                &cfg.engine3_pool_governance,
                false,
            )?;
            let mut orders = advance_engine2_step(
                &cfg.engine2_miners,
                &cfg.engine1_daa,
                &mut post,
                &miners,
                HOURS_PER_DAY,
                0,
                routing.active_fleet_hashrate_ehs,
                0.0,
                0.0,
                MARK,
                0.0,
                1.0,
                0.0,
            )?;
            for (order, opening) in orders.cohorts.iter_mut().zip(&miners.cohorts) {
                order.pre_financing_cash_usd = opening.cash_usd;
                order.revolver_draw_usd = 0.0;
                order.distressed_btc_sale = 0.0;
                order.proposed_active_hashrate_ehs = opening.active_hashrate_ehs;
            }
            orders.total_distressed_btc_sales = 0.0;
            orders.total_proposed_active_hashrate_ehs = routing.active_fleet_hashrate_ehs;
            Ok(Self {
                cfg,
                state,
                post,
                orders,
                miners,
                routing,
            })
        }

        fn sell(&mut self, quantity: f64) {
            self.orders.cohorts[0].distressed_btc_sale = quantity;
            self.orders.total_distressed_btc_sales = quantity;
            self.post.cohorts[0].btc_treasury = 0.0;
        }

        fn step(
            &mut self,
            index: u64,
            drawdown: f64,
        ) -> Result<Engine5StepOutput, SimulationError> {
            self.step_with_return(index, drawdown, 0.0)
        }

        fn step_with_return(
            &mut self,
            index: u64,
            drawdown: f64,
            exo_return: f64,
        ) -> Result<Engine5StepOutput, SimulationError> {
            let hours = self.state.grid_time_step_hours;
            let mut rng =
                StepStageRng::new(&[0; 32], 0, RngStageId::Stage5Engine5Cascade, index, 128);
            advance_engine5_step(
                &self.cfg.engine5_liquidity_cascade,
                &self.cfg.engine2_miners,
                &self.cfg.engine3_pool_governance,
                self.cfg.exogenous_factors.btc_vol_annual,
                &mut self.state,
                &self.post,
                &self.orders,
                &mut self.miners,
                true,
                &mut self.routing,
                index,
                hours,
                MARK,
                exo_return,
                drawdown,
                &mut rng,
            )
        }
    }

    #[test]
    fn derivatives_only_move_spot_but_do_not_create_eligible_execution() -> TestResult {
        let mut f = Fixture::new(|_| {})?;
        let out = f.step(0, 0.5)?;
        assert_eq!(out.q_eligible_btc, 0.0);
        assert!(out.q_margin_btc > 0.0);
        assert_eq!(out.q_lit_btc, out.q_deriv_total_btc);
        assert!(out.closing_spot_btc_price_usd < MARK);
        assert_eq!(out.execution_btc_price_usd, MARK);
        assert_eq!(out.rng_words_consumed, 0);
        let depleted = f.state.derivatives_open_interest_btc;
        assert!(depleted > 2.0 - out.q_margin_btc && depleted < 2.0);
        let next = f.step(1, 0.25)?;
        assert_eq!(next.q_margin_btc, 0.0);
        assert!(f.state.derivatives_open_interest_btc > depleted);
        Ok(())
    }

    #[test]
    fn replenishment_precedes_admission_and_derivatives_stay_lit() -> TestResult {
        let mut f = Fixture::new(|c| {
            c.otc_max_inventory_btc = 8.0;
            c.otc_initial_inventory_used_btc = 7.0;
            c.otc_replenishment_btc_per_day = 2.0;
            c.otc_eligible_flow_fraction = 1.0;
            c.maintenance_margin_band = 0.001;
        })?;
        f.sell(4.0);
        let out = f.step(0, 0.5)?;
        assert_eq!(out.otc_replenished_btc, 2.0);
        assert_eq!(out.otc_pre_admission_used_btc, 5.0);
        assert_eq!(out.otc_headroom_btc, 3.0);
        assert_eq!(out.q_otc_absorbed_btc, 3.0);
        assert_eq!(f.state.otc_inventory_used_btc, 8.0);
        assert_eq!(out.q_deriv_total_btc, 2.0);
        assert_eq!(out.q_raw_btc, out.q_eligible_btc + out.q_deriv_total_btc);
        assert_eq!(out.q_raw_btc, out.q_lit_btc + out.q_otc_absorbed_btc);
        assert_eq!(
            out.execution_btc_price_usd,
            (3.0 * MARK + libm::sqrt(MARK) * libm::sqrt(out.closing_spot_btc_price_usd)) / 4.0
        );
        Ok(())
    }

    #[test]
    fn permanent_impact_depends_on_volume_at_flat_depth_and_velocity_at_variable_depth()
    -> TestResult {
        let quantity = 0.5;
        let gamma = 0.75;
        let adv = 2.0 * MARK;
        let execute = |hours, beta, orders: &[f64]| -> TestResult<f64> {
            let mut f = Fixture::new(|c| {
                c.normal_daily_adv_usd = adv;
                c.permanent_impact_gamma = gamma;
                c.volatility_depth_decay_alpha = 0.0;
                c.velocity_depth_decay_beta = beta;
                c.depth_floor_fraction = 0.25;
                c.temporary_reversion_rate_per_day = 0.0;
            })?;
            f.state = Engine5State::from_config(
                &f.cfg.engine5_liquidity_cascade,
                hours,
                f.cfg.exogenous_factors.btc_vol_annual,
            )?;
            let mut cumulative = 0.0;
            for (index, &q) in (0..).zip(orders) {
                f.sell(q);
                let out = f.step(index, 0.0)?;
                assert_eq!(out.q_lit_btc, q);
                cumulative += out.permanent_log_impact;
            }
            Ok(cumulative)
        };
        let half = HOURS_PER_DAY / 2.0;
        let split = [quantity / 2.0; 2];
        let expected = -gamma * quantity * MARK / adv;
        assert_eq!(execute(HOURS_PER_DAY, 0.0, &[quantity])?, expected);
        assert_eq!(execute(half, 0.0, &split)?, expected);
        // A day-long order and two half-day slices have the same velocity. To
        // double velocity, concentrate all volume into the first half-day.
        let spread = execute(half, 1.0, &split)?;
        assert_eq!(execute(HOURS_PER_DAY, 1.0, &[quantity])?, spread);
        assert!(execute(half, 1.0, &[quantity, 0.0])? < spread);
        Ok(())
    }

    #[test]
    fn opening_covenants_passive_equity_flow_and_senior_waterfall() -> TestResult {
        let mut f = Fixture::new(|c| {
            c.otc_eligible_flow_fraction = 1.0;
            let joint = CorporateTreasuryConfig {
                entity_id: "joint".into(),
                btc_holdings: 8.0,
                cost_basis_usd_per_btc: 300.0,
                convertible_debt_usd: 1024.0,
                secured_debt_usd: 512.0,
                initial_corporate_cash_usd: 64.0,
                initial_mnav_multiple: 0.5,
                equity_btc_leverage_beta: 1.0,
                index_exclusion_equity_outflow_usd: 128.0,
                index_exclusion_start_day: 0.5,
                index_exclusion_window_days: 1.0,
                index_outflow_equity_impact: 1.0,
                covenant_mnav_threshold: 1.0,
                liquidation_ltv_threshold: 0.5,
                secured_ltv_liquidation_threshold: 0.5,
                forced_sale_rate_per_day: libm::log(2.0),
            };
            let secured = CorporateTreasuryConfig {
                entity_id: "secured".into(),
                initial_mnav_multiple: 2.0,
                secured_ltv_liquidation_threshold: 0.125,
                convertible_debt_usd: 256.0,
                ..joint.clone()
            };
            let boundary = CorporateTreasuryConfig {
                entity_id: "boundary".into(),
                initial_mnav_multiple: 1.0,
                ..joint.clone()
            };
            let senior_only = CorporateTreasuryConfig {
                entity_id: "senior".into(),
                secured_debt_usd: 1280.0,
                ..joint.clone()
            };
            let low_ltv = CorporateTreasuryConfig {
                entity_id: "low-ltv".into(),
                convertible_debt_usd: 0.0,
                ..joint.clone()
            };
            c.corporate_treasuries = vec![joint, secured, boundary, senior_only, low_ltv];
        })?;
        let out = f.step(0, 0.0)?;
        let joint = out.treasuries[0];
        assert!(joint.forced_sale_triggered);
        assert_eq!(joint.opening_gross_mnav, 0.5);
        assert_eq!(joint.opening_secured_ltv, 0.25);
        assert_eq!(joint.btc_sold, 4.0);
        assert_eq!(joint.secured_debt_repaid_usd, 512.0);
        assert_eq!(joint.convertible_debt_repaid_usd, 512.0);
        assert_eq!(joint.cash_retained_usd, 0.0);
        let secured = out.treasuries[1];
        assert!(secured.forced_sale_triggered && secured.opening_gross_mnav > 1.0);
        assert_eq!(secured.secured_debt_repaid_usd, 512.0);
        assert_eq!(secured.convertible_debt_repaid_usd, 256.0);
        assert_eq!(secured.cash_retained_usd, 256.0);
        assert_eq!(f.state.corporate_treasuries[1].corporate_cash_usd, 320.0);
        let boundary = out.treasuries[2];
        assert!(!boundary.forced_sale_triggered);
        assert_eq!(boundary.index_outflow_increment_usd, 64.0);
        assert_eq!(
            boundary.closing_corporate_equity_usd,
            2048.0 * libm::exp(-expected_outflow_impact(64.0 / 2048.0))
        );
        assert_eq!(f.state.corporate_treasuries[2].corporate_cash_usd, 64.0);
        assert_eq!(out.treasuries[3].secured_debt_repaid_usd, 1024.0);
        assert_eq!(out.treasuries[3].convertible_debt_repaid_usd, 0.0);
        assert!(!out.treasuries[4].forced_sale_triggered);
        let second = f.step(1, 0.0)?;
        assert!(second.treasuries[2].forced_sale_triggered);
        assert_eq!(
            f.state.corporate_treasuries[2].cumulative_index_outflow_usd,
            128.0
        );
        Ok(())
    }

    #[test]
    fn held_forcing_and_decay_include_the_zero_rate_limit() -> TestResult {
        assert_eq!(continuous_time_ou_forcing_integral(0.0, 0.5)?, 0.5);
        assert!(continuous_time_ou_forcing_integral(-1.0, 0.5).is_err());
        for rate in [0.0, 2.0] {
            let mut f = Fixture::new(|c| {
                c.temporary_reversion_rate_per_day = rate;
                c.initial_temporary_dislocation = 0.25;
                c.temporary_impact_eta = 0.5;
            })?;
            f.sell(1.0);
            let out = f.step(0, 0.0)?;
            let decay = libm::exp(-rate);
            let integral = if rate == 0.0 {
                1.0
            } else {
                -libm::expm1(-rate) / rate
            };
            assert_eq!(
                out.closing_temporary_dislocation,
                decay * 0.25 + 0.5 * integral
            );
            f.sell(0.0);
            let quiet = f.step(1, 0.0)?;
            assert_eq!(quiet.q_lit_btc, 0.0);
            assert_eq!(quiet.permanent_log_impact, 0.0);
            assert_eq!(
                quiet.closing_temporary_dislocation,
                decay * out.closing_temporary_dislocation
            );
        }
        Ok(())
    }

    #[test]
    fn execution_shortfall_permanently_removes_proposed_hashrate_before_routing() -> TestResult {
        let mut f = Fixture::new(|_| {})?;
        f.sell(1.0);
        f.orders.cohorts[0].pre_financing_cash_usd = -200.0;
        assert!(f.orders.cohorts[0].pre_financing_cash_usd + MARK > 0.0);
        assert!(f.orders.cohorts[0].proposed_active_hashrate_ehs > 0.0);
        let out = f.step(0, 0.0)?;
        let m = out.miner_settlements[0];
        assert!(m.settled_cash_usd < 0.0 && m.newly_insolvent && m.permanently_insolvent);
        assert_eq!(m.committed_active_hashrate_ehs, 0.0);
        assert_eq!(f.miners.cohorts[0].active_hashrate_ehs, 0.0);
        assert_eq!(
            f.routing,
            Engine3RoutingState::compute_from_active_hashrates(
                &f.cfg.engine2_miners,
                &f.cfg.engine3_pool_governance,
                &f.miners.active_hashrates_vec(),
                true
            )?
        );
        f.sell(0.0);
        f.orders.cohorts[0].pre_financing_cash_usd = 100.0;
        let frozen = f.step(1, 0.0)?.miner_settlements[0];
        assert!(frozen.permanently_insolvent && !frozen.newly_insolvent);
        assert_eq!(frozen.settled_cash_usd, m.settled_cash_usd);
        assert_eq!(frozen.committed_active_hashrate_ehs, 0.0);
        Ok(())
    }

    #[test]
    fn fractional_lag_and_realized_vol_use_distinct_opening_windows() -> TestResult {
        let mut f = Fixture::new(|c| {
            c.etf_momentum_window_days = 0.5;
            c.realized_vol_window_days = 1.5;
            c.etf_initial_aum_btc = 8.0;
            c.etf_outflow_return_sensitivity = 8.0;
            c.basis_initial_stock_btc = 2.0;
            c.initial_futures_basis_annual_pct = 1.0;
            c.basis_hurdle_annual_pct = 2.0;
            c.basis_unwind_btc_per_annual_pct = 4.0;
        })?;
        let vol = f.cfg.exogenous_factors.btc_vol_annual;
        let warm = vol * vol * (HOURS_PER_DAY / HOURS_PER_YEAR);
        let x = libm::log(MARK);
        assert_eq!(f.state.log_price_history, VecDeque::from([x, x]));
        assert_eq!(f.state.squared_return_ring, VecDeque::from([warm, warm]));
        f.state.log_price_history[1] = x + 1.0;
        let out = f.step(0, 0.0)?;
        assert_eq!(out.interpolated_lagged_log_price, x + 0.5);
        assert_eq!(out.q_etf_spot_btc, -8.0 * libm::expm1(-0.5));
        assert_eq!(out.q_basis_btc, 2.0);
        assert_eq!(f.state.basis_stock_btc, 0.0);
        assert_eq!(out.opening_realized_vol_annual, vol);
        let ret = out.closing_log_btc_price - x;
        assert_eq!(
            f.state.squared_return_ring,
            VecDeque::from([warm, ret * ret])
        );
        assert_eq!(
            f.state.realized_vol_annual,
            libm::sqrt(HOURS_PER_YEAR / (HOURS_PER_DAY * 2.0) * (warm + ret * ret))
        );
        assert_eq!(
            f.state.log_price_history,
            VecDeque::from([out.closing_log_btc_price, x])
        );
        Ok(())
    }

    #[test]
    fn invalid_routing_leaves_market_settlement_and_pool_state_unchanged() -> TestResult {
        let mut f = Fixture::new(|_| {})?;
        f.sell(1.0);
        let before = (f.state.clone(), f.miners.clone(), f.routing.clone());
        f.cfg.engine3_pool_governance.pools.clear();
        assert!(matches!(
            f.step(0, 0.5),
            Err(SimulationError::InvalidGovernanceState { .. })
        ));
        assert_eq!((f.state, f.miners, f.routing), before);
        Ok(())
    }

    fn base_treasury(entity_id: &str) -> CorporateTreasuryConfig {
        CorporateTreasuryConfig {
            entity_id: entity_id.into(),
            btc_holdings: 8.0,
            cost_basis_usd_per_btc: 100.0,
            convertible_debt_usd: 512.0,
            secured_debt_usd: 256.0,
            initial_corporate_cash_usd: 64.0,
            initial_mnav_multiple: 0.5,
            equity_btc_leverage_beta: 1.0,
            index_exclusion_equity_outflow_usd: 100.0,
            index_exclusion_start_day: 0.0,
            index_exclusion_window_days: 10.0,
            index_outflow_equity_impact: 0.5,
            covenant_mnav_threshold: 1.0,
            liquidation_ltv_threshold: 0.5,
            secured_ltv_liquidation_threshold: 0.5,
            forced_sale_rate_per_day: 2.0,
        }
    }

    #[test]
    fn domain_helpers_and_window_bounds() -> TestResult {
        assert!(positive(1.0));
        assert!(!positive(0.0));
        assert!(!positive(-1.0));
        assert!(!positive(f64::NAN));
        assert!(!positive(f64::INFINITY));

        assert!(check_hours(24.0).is_ok());
        for bad in [0.0, -1.0, f64::NAN, 24.1, f64::from_bits(1)] {
            assert!(check_hours(bad).is_err());
        }

        let f = Fixture::new(|_| {})?;
        let mut big_mom = f.cfg.engine5_liquidity_cascade.clone();
        big_mom.etf_momentum_window_days = 1.0e20;
        big_mom.realized_vol_window_days = 1.0;
        assert!(window_lengths(&big_mom, HOURS_PER_DAY).is_err());

        let mut big_vol = f.cfg.engine5_liquidity_cascade.clone();
        big_vol.etf_momentum_window_days = 1.0;
        big_vol.realized_vol_window_days = 1.0e20;
        assert!(window_lengths(&big_vol, HOURS_PER_DAY).is_err());

        assert!(filled_window(3, 1.5)?.capacity() >= 4);

        assert_eq!(continuous_time_ou_forcing_integral(0.0, 0.5)?, 0.5);
        assert_eq!(
            continuous_time_ou_forcing_integral(2.0, 0.25)?,
            -libm::expm1(-0.5) / 2.0
        );
        assert!(continuous_time_ou_forcing_integral(1.0, 0.0).is_err());
        Ok(())
    }

    #[test]
    fn validate_config_enforces_every_domain_and_boundary() -> TestResult {
        let f = Fixture::new(|c| {
            c.corporate_treasuries = vec![base_treasury("t0")];
        })?;
        let base = f.cfg.engine5_liquidity_cascade;
        assert!(validate_config(&base).is_ok());

        type BoundaryCase<'a> = (
            &'a str,
            fn(&mut Engine5LiquidityCascadeConfig, f64),
            f64,
            bool,
        );
        type ConfigMutator<'a> = (&'a str, fn(&mut Engine5LiquidityCascadeConfig));
        type TreasuryMutator<'a> = (&'a str, fn(&mut CorporateTreasuryConfig));

        // Exact valid boundaries and just-beyond rejections.
        let x0 = libm::log(base.initial_btc_price_usd);
        let boundary_cases: Vec<BoundaryCase<'_>> = vec![
            (
                "depth_floor_ok",
                |c, v| c.depth_floor_fraction = v,
                1.0,
                true,
            ),
            (
                "depth_floor_hi",
                |c, v| c.depth_floor_fraction = v,
                1.01,
                false,
            ),
            ("maint_ok", |c, v| c.maintenance_margin_band = v, 1.0, true),
            (
                "maint_hi",
                |c, v| c.maintenance_margin_band = v,
                1.01,
                false,
            ),
            (
                "dd_ok",
                |c, v| c.derivatives_cascade_drawdown_trigger = v,
                0.99,
                true,
            ),
            (
                "dd_hi",
                |c, v| c.derivatives_cascade_drawdown_trigger = v,
                1.0,
                false,
            ),
            (
                "nu_ok",
                |c, v| c.temporary_impact_exponent_nu = v,
                2.0,
                true,
            ),
            (
                "nu_hi",
                |c, v| c.temporary_impact_exponent_nu = v,
                2.01,
                false,
            ),
            (
                "otc_frac_0",
                |c, v| c.otc_eligible_flow_fraction = v,
                0.0,
                true,
            ),
            (
                "otc_frac_1",
                |c, v| c.otc_eligible_flow_fraction = v,
                1.0,
                true,
            ),
            (
                "otc_frac_lo",
                |c, v| c.otc_eligible_flow_fraction = v,
                -0.01,
                false,
            ),
            (
                "otc_frac_hi",
                |c, v| c.otc_eligible_flow_fraction = v,
                1.01,
                false,
            ),
            ("min_clamp_eq", |c, v| c.min_log_price_clamp = v, x0, false),
            ("max_clamp_eq", |c, v| c.max_log_price_clamp = v, x0, false),
        ];
        for (label, mutate, val, expect_ok) in boundary_cases {
            let mut c = base.clone();
            mutate(&mut c, val);
            assert_eq!(validate_config(&c).is_ok(), expect_ok, "{label}");
        }

        let mut otc_eq = base.clone();
        otc_eq.otc_max_inventory_btc = 5.0;
        otc_eq.otc_initial_inventory_used_btc = 5.0;
        assert!(validate_config(&otc_eq).is_ok());
        otc_eq.otc_initial_inventory_used_btc = 5.01;
        assert!(validate_config(&otc_eq).is_err());

        // Every positive field set to 0.0.
        let positive_mutators: Vec<ConfigMutator<'_>> = vec![
            ("initial_btc_price_usd", |c| c.initial_btc_price_usd = 0.0),
            ("min_denominator_btc", |c| c.min_denominator_btc = 0.0),
            ("min_denominator_usd", |c| c.min_denominator_usd = 0.0),
            ("normal_daily_adv_usd", |c| c.normal_daily_adv_usd = 0.0),
            ("realized_vol_window_days", |c| {
                c.realized_vol_window_days = 0.0
            }),
            ("etf_momentum_window_days", |c| {
                c.etf_momentum_window_days = 0.0
            }),
            ("depth_floor_fraction", |c| c.depth_floor_fraction = 0.0),
            ("temporary_impact_exponent_nu", |c| {
                c.temporary_impact_exponent_nu = 0.0
            }),
            ("maintenance_margin_band", |c| {
                c.maintenance_margin_band = 0.0
            }),
            ("derivatives_cascade_drawdown_trigger", |c| {
                c.derivatives_cascade_drawdown_trigger = 0.0
            }),
        ];
        for (label, mutate) in positive_mutators {
            let mut c = base.clone();
            mutate(&mut c);
            assert!(validate_config(&c).is_err(), "{label}");
        }

        // Every finite field set to NaN.
        let finite_mutators: Vec<ConfigMutator<'_>> = vec![
            ("min_log_price_clamp", |c| c.min_log_price_clamp = f64::NAN),
            ("max_log_price_clamp", |c| c.max_log_price_clamp = f64::NAN),
            ("initial_temporary_dislocation", |c| {
                c.initial_temporary_dislocation = f64::NAN
            }),
            ("initial_futures_basis_annual_pct", |c| {
                c.initial_futures_basis_annual_pct = f64::NAN
            }),
            ("equilibrium_futures_basis_annual_pct", |c| {
                c.equilibrium_futures_basis_annual_pct = f64::NAN
            }),
            ("basis_hurdle_annual_pct", |c| {
                c.basis_hurdle_annual_pct = f64::NAN
            }),
        ];
        for (label, mutate) in finite_mutators {
            let mut c = base.clone();
            mutate(&mut c);
            assert!(validate_config(&c).is_err(), "{label}");
        }

        // Every nonnegative field set to -0.1.
        let nonneg_mutators: Vec<ConfigMutator<'_>> = vec![
            ("volatility_depth_decay_alpha", |c| {
                c.volatility_depth_decay_alpha = -0.1
            }),
            ("velocity_depth_decay_beta", |c| {
                c.velocity_depth_decay_beta = -0.1
            }),
            ("permanent_impact_gamma", |c| {
                c.permanent_impact_gamma = -0.1
            }),
            ("temporary_impact_eta", |c| c.temporary_impact_eta = -0.1),
            ("temporary_reversion_rate_per_day", |c| {
                c.temporary_reversion_rate_per_day = -0.1
            }),
            ("otc_initial_inventory_used_btc", |c| {
                c.otc_initial_inventory_used_btc = -0.1
            }),
            ("otc_max_inventory_btc", |c| c.otc_max_inventory_btc = -0.1),
            ("otc_replenishment_btc_per_day", |c| {
                c.otc_replenishment_btc_per_day = -0.1
            }),
            ("etf_initial_aum_btc", |c| c.etf_initial_aum_btc = -0.1),
            ("etf_outflow_return_sensitivity", |c| {
                c.etf_outflow_return_sensitivity = -0.1
            }),
            ("basis_initial_stock_btc", |c| {
                c.basis_initial_stock_btc = -0.1
            }),
            ("basis_reversion_rate_per_day", |c| {
                c.basis_reversion_rate_per_day = -0.1
            }),
            ("basis_return_sensitivity_pct", |c| {
                c.basis_return_sensitivity_pct = -0.1
            }),
            ("basis_unwind_btc_per_annual_pct", |c| {
                c.basis_unwind_btc_per_annual_pct = -0.1
            }),
            ("narrative_shock_intensity_per_year", |c| {
                c.narrative_shock_intensity_per_year = -0.1
            }),
            ("narrative_shock_liquidation_btc", |c| {
                c.narrative_shock_liquidation_btc = -0.1
            }),
            ("derivatives_open_interest_btc", |c| {
                c.derivatives_open_interest_btc = -0.1
            }),
            ("derivatives_oi_replenishment_rate_per_day", |c| {
                c.derivatives_oi_replenishment_rate_per_day = -0.1
            }),
        ];
        for (label, mutate) in nonneg_mutators {
            let mut c = base.clone();
            mutate(&mut c);
            assert!(validate_config(&c).is_err(), "{label}");
        }

        // Every corporate treasury field.
        let treasury_mutators: Vec<TreasuryMutator<'_>> = vec![
            ("btc_holdings", |t| t.btc_holdings = 0.0),
            ("initial_mnav_multiple", |t| t.initial_mnav_multiple = 0.0),
            ("cost_basis_usd_per_btc", |t| t.cost_basis_usd_per_btc = 0.0),
            ("index_exclusion_window_days", |t| {
                t.index_exclusion_window_days = 0.0
            }),
            ("convertible_debt_usd", |t| t.convertible_debt_usd = -0.1),
            ("secured_debt_usd", |t| t.secured_debt_usd = -0.1),
            ("initial_corporate_cash_usd", |t| {
                t.initial_corporate_cash_usd = -0.1
            }),
            ("equity_btc_leverage_beta", |t| {
                t.equity_btc_leverage_beta = -0.1
            }),
            ("index_exclusion_equity_outflow_usd", |t| {
                t.index_exclusion_equity_outflow_usd = -0.1
            }),
            ("index_exclusion_start_day", |t| {
                t.index_exclusion_start_day = -0.1
            }),
            ("index_outflow_equity_impact", |t| {
                t.index_outflow_equity_impact = -0.1
            }),
            ("covenant_mnav_threshold", |t| {
                t.covenant_mnav_threshold = -0.1
            }),
            ("liquidation_ltv_threshold", |t| {
                t.liquidation_ltv_threshold = -0.1
            }),
            ("secured_ltv_liquidation_threshold", |t| {
                t.secured_ltv_liquidation_threshold = -0.1
            }),
            ("forced_sale_rate_per_day", |t| {
                t.forced_sale_rate_per_day = -0.1
            }),
        ];
        for (label, mutate) in treasury_mutators {
            let mut c = base.clone();
            mutate(&mut c.corporate_treasuries[0]);
            assert!(validate_config(&c).is_err(), "{label}");
        }
        Ok(())
    }

    #[test]
    fn engine5_state_validate_enforces_every_invariant() -> TestResult {
        let f = Fixture::new(|c| {
            c.etf_initial_aum_btc = 10.0;
            c.etf_max_aum_btc = 10.0;
            c.basis_initial_stock_btc = 5.0;
            c.otc_max_inventory_btc = 8.0;
            c.otc_initial_inventory_used_btc = 2.0;
            c.derivatives_open_interest_btc = 4.0;
            c.corporate_treasuries = vec![base_treasury("t0")];
        })?;
        let cfg = &f.cfg.engine5_liquidity_cascade;
        assert!(f.state.validate(cfg).is_ok());

        type StateMutator<'a> = (&'a str, Box<dyn Fn(&mut Engine5State) + 'a>);
        let state_mutators: Vec<StateMutator<'_>> = vec![
            (
                "spot_btc_price_usd",
                Box::new(|s| s.spot_btc_price_usd = 0.0),
            ),
            (
                "prev_exo_btc_price_usd",
                Box::new(|s| s.prev_exo_btc_price_usd = 0.0),
            ),
            (
                "log_price_history_len",
                Box::new(|s| {
                    s.log_price_history.pop_back();
                }),
            ),
            (
                "log_price_history_front",
                Box::new(|s| s.log_price_history[0] += 0.1),
            ),
            (
                "log_price_history_clamp",
                Box::new(|s| s.log_price_history[1] = cfg.min_log_price_clamp - 0.1),
            ),
            (
                "squared_return_ring_len",
                Box::new(|s| {
                    s.squared_return_ring.pop_back();
                }),
            ),
            (
                "squared_return_ring_neg",
                Box::new(|s| s.squared_return_ring[0] = -0.1),
            ),
            (
                "realized_vol_annual",
                Box::new(|s| s.realized_vol_annual = -0.1),
            ),
            (
                "futures_basis_annual_pct",
                Box::new(|s| s.futures_basis_annual_pct = f64::NAN),
            ),
            (
                "temporary_dislocation",
                Box::new(|s| s.temporary_dislocation = f64::NAN),
            ),
            ("etf_aum_neg", Box::new(|s| s.etf_aum_btc = -0.1)),
            ("etf_aum_hi", Box::new(|s| s.etf_aum_btc = 10.1)),
            ("basis_neg", Box::new(|s| s.basis_stock_btc = -0.1)),
            ("basis_hi", Box::new(|s| s.basis_stock_btc = 5.1)),
            (
                "oi_neg",
                Box::new(|s| s.derivatives_open_interest_btc = -0.1),
            ),
            ("oi_hi", Box::new(|s| s.derivatives_open_interest_btc = 4.1)),
            ("otc_neg", Box::new(|s| s.otc_inventory_used_btc = -0.1)),
            ("otc_hi", Box::new(|s| s.otc_inventory_used_btc = 8.1)),
            (
                "corp_len",
                Box::new(|s| {
                    s.corporate_treasuries.pop();
                }),
            ),
            (
                "corp_btc_neg",
                Box::new(|s| s.corporate_treasuries[0].btc_holdings = -0.1),
            ),
            (
                "corp_btc_hi",
                Box::new(|s| s.corporate_treasuries[0].btc_holdings = 8.1),
            ),
            (
                "corp_conv_neg",
                Box::new(|s| s.corporate_treasuries[0].convertible_debt_usd = -0.1),
            ),
            (
                "corp_conv_hi",
                Box::new(|s| s.corporate_treasuries[0].convertible_debt_usd = 512.1),
            ),
            (
                "corp_sec_neg",
                Box::new(|s| s.corporate_treasuries[0].secured_debt_usd = -0.1),
            ),
            (
                "corp_sec_hi",
                Box::new(|s| s.corporate_treasuries[0].secured_debt_usd = 256.1),
            ),
            (
                "corp_cash_neg",
                Box::new(|s| s.corporate_treasuries[0].corporate_cash_usd = -0.1),
            ),
            (
                "corp_eq_neg",
                Box::new(|s| s.corporate_treasuries[0].corporate_equity_usd = -1.0),
            ),
            (
                "corp_eq_nan",
                Box::new(|s| s.corporate_treasuries[0].corporate_equity_usd = f64::NAN),
            ),
            (
                "corp_eq_inf",
                Box::new(|s| s.corporate_treasuries[0].corporate_equity_usd = f64::INFINITY),
            ),
            (
                "corp_outflow_neg",
                Box::new(|s| s.corporate_treasuries[0].cumulative_index_outflow_usd = -0.1),
            ),
            (
                "corp_outflow_hi",
                Box::new(|s| s.corporate_treasuries[0].cumulative_index_outflow_usd = 100.1),
            ),
        ];
        for (label, mutate) in state_mutators {
            let mut s = f.state.clone();
            mutate(&mut s);
            assert!(s.validate(cfg).is_err(), "{label}");
        }
        Ok(())
    }

    #[test]
    fn convertible_only_requires_both_opening_covenant_breaches() -> TestResult {
        let mut f = Fixture::new(|c| {
            c.otc_eligible_flow_fraction = 1.0;
            let convertible = CorporateTreasuryConfig {
                secured_debt_usd: 0.0,
                convertible_debt_usd: 1536.0,
                forced_sale_rate_per_day: libm::log(2.0),
                ..base_treasury("breach")
            };
            c.corporate_treasuries = vec![
                CorporateTreasuryConfig {
                    entity_id: "mnav-boundary".into(),
                    initial_mnav_multiple: convertible.covenant_mnav_threshold,
                    ..convertible.clone()
                },
                CorporateTreasuryConfig {
                    entity_id: "cash-buffer".into(),
                    initial_corporate_cash_usd: 512.0,
                    ..convertible.clone()
                },
                convertible,
            ];
        })?;
        let out = f.step(0, 0.0)?;
        let t = &f.cfg.engine5_liquidity_cascade.corporate_treasuries[2];
        let [mnav, cash, breach] = [out.treasuries[0], out.treasuries[1], out.treasuries[2]];
        assert_eq!(mnav.opening_gross_mnav, t.covenant_mnav_threshold);
        assert!(mnav.opening_net_ltv > t.liquidation_ltv_threshold);
        assert!(cash.opening_gross_mnav < t.covenant_mnav_threshold);
        assert_eq!(cash.opening_net_ltv, t.liquidation_ltv_threshold);
        for safe in [mnav, cash] {
            assert!(!safe.forced_sale_triggered);
            assert_eq!(safe.btc_sold, 0.0);
        }
        assert!(breach.opening_gross_mnav < t.covenant_mnav_threshold);
        assert!(breach.opening_net_ltv > t.liquidation_ltv_threshold);
        assert!(breach.forced_sale_triggered);
        assert_eq!(breach.btc_sold, 4.0);
        assert_eq!(breach.secured_debt_repaid_usd, 0.0);
        assert_eq!(breach.convertible_debt_repaid_usd, 1024.0);
        Ok(())
    }

    #[test]
    fn wiped_out_equity_is_absorbing_but_the_senior_waterfall_continues() -> TestResult {
        let mut f = Fixture::new(|c| {
            c.otc_eligible_flow_fraction = 1.0;
            c.corporate_treasuries = vec![CorporateTreasuryConfig {
                initial_mnav_multiple: 1.0,
                secured_debt_usd: 1280.0,
                secured_ltv_liquidation_threshold: 0.75,
                convertible_debt_usd: 1024.0,
                forced_sale_rate_per_day: libm::log(2.0),
                ..base_treasury("wipeout")
            }];
        })?;
        let crash = f.step_with_return(0, 0.0, -1000.0)?.treasuries[0];
        assert_eq!(crash.opening_gross_mnav, 1.0);
        assert_eq!(crash.closing_corporate_equity_usd, 0.0);
        assert_eq!(crash.btc_sold, 0.0);
        for (index, ret, senior, convertible) in [(1, 0.25, 1024.0, 0.0), (2, -0.5, 256.0, 256.0)] {
            f.state.validate(&f.cfg.engine5_liquidity_cascade)?;
            let before = f.state.corporate_treasuries[0];
            let sale = f.step_with_return(index, 0.0, ret)?.treasuries[0];
            let after = &f.state.corporate_treasuries[0];
            assert_eq!(sale.opening_gross_mnav, 0.0);
            assert_eq!(sale.closing_corporate_equity_usd, 0.0);
            assert_eq!(after.corporate_equity_usd, 0.0);
            assert_eq!(before.btc_holdings, after.btc_holdings + sale.btc_sold);
            assert_eq!(sale.sale_proceeds_usd, sale.btc_sold * MARK);
            assert_eq!(sale.secured_debt_repaid_usd, senior);
            assert_eq!(sale.convertible_debt_repaid_usd, convertible);
            assert_eq!(before.secured_debt_usd, after.secured_debt_usd + senior);
            assert_eq!(
                before.convertible_debt_usd,
                after.convertible_debt_usd + convertible
            );
            assert_eq!(
                before.corporate_cash_usd + sale.sale_proceeds_usd,
                after.corporate_cash_usd + senior + convertible
            );
        }
        assert_eq!(f.state.corporate_treasuries[0].secured_debt_usd, 0.0);
        Ok(())
    }

    fn expected_outflow_impact(ratio: f64) -> f64 {
        libm::log1p(ratio)
    }

    #[test]
    fn equity_repricing_matches_small_large_and_floor_limited_outflows() -> TestResult {
        let mut f = Fixture::new(|c| c.corporate_treasuries.push(base_treasury("index")))?;
        let t = &mut f.cfg.engine5_liquidity_cascade.corporate_treasuries[0];
        let s = &mut f.state.corporate_treasuries[0];
        t.index_exclusion_window_days = 1.0;
        t.index_outflow_equity_impact = 1.5;
        t.equity_btc_leverage_beta = 1.25;
        let floor = 2.0;
        for (equity, flow, ret) in [
            (1.0e9, 100.0, -0.125),
            (1.0e7, 1.0e9, -0.125),
            (0.5 * floor, 3.0, 2.0),
        ] {
            t.index_exclusion_equity_outflow_usd = flow;
            s.corporate_equity_usd = equity;
            let order = treasury_order(t, s, MARK, ret, 0.0, 1.0, floor, true)?;
            let ratio = flow / equity.max(floor);
            let expected = equity * libm::exp(1.25 * ret - 1.5 * expected_outflow_impact(ratio));
            assert_eq!(order.index_flow, flow);
            assert_eq!(order.equity, expected);
            assert!(order.equity >= floor);
        }
        Ok(())
    }

    #[test]
    fn wipeout_floor_latch_and_extreme_ratio_outflows_stay_absorbing_and_conserved() -> TestResult {
        let floor = 2.0;
        let mut f = Fixture::new(|c| {
            c.min_denominator_usd = floor;
            c.otc_eligible_flow_fraction = 1.0;
            c.corporate_treasuries = vec![CorporateTreasuryConfig {
                // 8 BTC * 256 USD/BTC = 2048 USD collateral -> mNAV 1/1024 gives opening equity = 2.0 == floor.
                initial_mnav_multiple: 1.0 / 1024.0,
                equity_btc_leverage_beta: 1.0,
                index_exclusion_equity_outflow_usd: 1.0e8,
                index_exclusion_start_day: 1.0,
                index_exclusion_window_days: 2.0,
                index_outflow_equity_impact: 1.0,
                secured_debt_usd: 512.0,
                convertible_debt_usd: 512.0,
                covenant_mnav_threshold: 0.5,
                liquidation_ltv_threshold: 0.25,
                forced_sale_rate_per_day: libm::log(2.0),
                ..base_treasury("floor-latch")
            }];
        })?;
        assert_eq!(f.state.corporate_treasuries[0].corporate_equity_usd, floor);

        // Exact boundary: closing raw_equity == floor does NOT latch to zero.
        let at_floor = treasury_order(
            &f.cfg.engine5_liquidity_cascade.corporate_treasuries[0],
            &f.state.corporate_treasuries[0],
            MARK,
            0.0,
            0.0,
            1.0,
            floor,
            true,
        )?;
        assert_eq!(at_floor.equity, floor);

        // Overflowing intermediate quotient (flow / den == +inf) still evaluates finite log-return.
        {
            let mut extreme_cfg = f.cfg.engine5_liquidity_cascade.corporate_treasuries[0].clone();
            let mut extreme_st = f.state.corporate_treasuries[0];
            extreme_cfg.index_exclusion_start_day = 0.0;
            extreme_cfg.index_exclusion_window_days = 1.0;
            extreme_cfg.index_exclusion_equity_outflow_usd = 4.0e7;
            extreme_cfg.index_outflow_equity_impact = 0.01;
            extreme_cfg.equity_btc_leverage_beta = 1.0;
            extreme_st.corporate_equity_usd = 1.0e-305;
            let tiny_floor = 1.0e-310;
            assert!(!(4.0e7_f64 / 1.0e-305_f64).is_finite());
            let recovered = treasury_order(
                &extreme_cfg,
                &extreme_st,
                MARK,
                8.0,
                0.0,
                1.0,
                tiny_floor,
                true,
            )?;
            let expected =
                1.0e-305 * libm::exp(8.0 - 0.01 * (libm::log(4.0e7) - libm::log(1.0e-305)));
            assert_eq!(recovered.equity, expected);
            assert!(recovered.equity > tiny_floor);
        }

        // Step 0: gentle -1% return drops raw_equity (~1.98 USD) strictly below floor = 2.0 USD
        // without floating-point underflow, latching closing equity to 0.0 while conserving stocks.
        let before0 = f.state.corporate_treasuries[0];
        let step0 = f.step_with_return(0, 0.0, -0.01)?.treasuries[0];
        let after0 = f.state.corporate_treasuries[0];
        assert_eq!(step0.closing_corporate_equity_usd, 0.0);
        assert_eq!(after0.corporate_equity_usd, 0.0);
        assert_eq!(before0.btc_holdings, after0.btc_holdings + step0.btc_sold);
        assert_eq!(
            before0.corporate_cash_usd + step0.sale_proceeds_usd,
            after0.corporate_cash_usd
                + step0.secured_debt_repaid_usd
                + step0.convertible_debt_repaid_usd
        );

        // Step 1: lower min_denominator_usd to 1e-310 while $5e7 secondary index outflow executes
        // and exogenous return rebounds strongly (+0.5 and +1000.0 probe): wiped-out equity stays
        // absorbing at 0.0 without overflow, secondary cash debit, or conservation drift.
        f.cfg.engine5_liquidity_cascade.min_denominator_usd = 1.0e-310;
        let absorb_probe = treasury_order(
            &f.cfg.engine5_liquidity_cascade.corporate_treasuries[0],
            &f.state.corporate_treasuries[0],
            MARK,
            1000.0,
            1.0,
            1.0,
            1.0e-310,
            true,
        )?;
        assert_eq!(absorb_probe.equity, 0.0);
        assert_eq!(absorb_probe.index_flow, 5.0e7);

        let before1 = f.state.corporate_treasuries[0];
        let step1 = f.step_with_return(1, 0.0, 0.5)?.treasuries[0];
        let after1 = f.state.corporate_treasuries[0];
        assert_eq!(step1.opening_gross_mnav, 0.0);
        assert_eq!(step1.closing_corporate_equity_usd, 0.0);
        assert_eq!(after1.corporate_equity_usd, 0.0);
        assert_eq!(step1.index_outflow_increment_usd, 5.0e7);
        assert_eq!(after1.cumulative_index_outflow_usd, 5.0e7);
        assert_eq!(before1.btc_holdings, after1.btc_holdings + step1.btc_sold);
        assert_eq!(
            before1.corporate_cash_usd + step1.sale_proceeds_usd,
            after1.corporate_cash_usd
                + step1.secured_debt_repaid_usd
                + step1.convertible_debt_repaid_usd
        );
        Ok(())
    }

    #[test]
    fn treasury_order_boundaries_subday_and_settlement_accounting() -> TestResult {
        let mut t_trigger = base_treasury("trigger");
        // collateral = 8 * 256 = 2048; net = 1024 + 256 - 128 = 1152 -> net_ltv = 1152 / 2048 = 0.5625
        t_trigger.convertible_debt_usd = 1024.0;
        t_trigger.secured_debt_usd = 256.0;
        t_trigger.initial_corporate_cash_usd = 128.0;
        t_trigger.initial_mnav_multiple = 0.5;
        t_trigger.cost_basis_usd_per_btc = 100.0;

        let mut t_net_eq = base_treasury("net-eq");
        // net = 768 + 256 - 0 = 1024 -> net_ltv == 0.5 == liquidation_ltv_threshold
        t_net_eq.convertible_debt_usd = 768.0;
        t_net_eq.secured_debt_usd = 256.0;
        t_net_eq.initial_corporate_cash_usd = 0.0;
        t_net_eq.initial_mnav_multiple = 0.5;

        let mut t_sec_eq = base_treasury("sec-eq");
        // secured_ltv = 1024 / 2048 == 0.5 == secured_ltv_liquidation_threshold
        t_sec_eq.convertible_debt_usd = 0.0;
        t_sec_eq.secured_debt_usd = 1024.0;
        t_sec_eq.initial_corporate_cash_usd = 0.0;
        t_sec_eq.initial_mnav_multiple = 2.0;

        let t_zero = base_treasury("zero-btc");
        let t_cap = base_treasury("capped-outflow");

        let mut f = Fixture::new(|c| {
            c.otc_eligible_flow_fraction = 1.0;
            c.corporate_treasuries = vec![t_trigger, t_net_eq, t_sec_eq, t_zero, t_cap];
        })?;
        f.state.grid_time_step_hours = 6.0;
        let (hlen, kvol) = window_lengths(&f.cfg.engine5_liquidity_cascade, 6.0)?;
        f.state.log_price_history = filled_window(hlen, libm::log(MARK))?;
        f.state.squared_return_ring = filled_window(kvol, 0.0)?;
        f.state.corporate_treasuries[3].btc_holdings = 0.0;
        f.state.corporate_treasuries[4].cumulative_index_outflow_usd = 99.0;

        let mut rng = StepStageRng::new(&[1; 32], 0, RngStageId::Stage5Engine5Cascade, 1, 128);
        let exo_ret = -0.1;
        let out = advance_engine5_step(
            &f.cfg.engine5_liquidity_cascade,
            &f.cfg.engine2_miners,
            &f.cfg.engine3_pool_governance,
            f.cfg.exogenous_factors.btc_vol_annual,
            &mut f.state,
            &f.post,
            &f.orders,
            &mut f.miners,
            true,
            &mut f.routing,
            1,
            6.0,
            MARK,
            exo_ret,
            0.0,
            &mut rng,
        )?;

        let o0 = out.treasuries[0];
        assert!(o0.forced_sale_triggered);
        assert_eq!(o0.opening_net_ltv, (1024.0 + 256.0 - 128.0) / 2048.0);
        let expected_sold = 8.0 * -libm::expm1(-2.0 * 0.25);
        assert_eq!(o0.btc_sold, expected_sold);
        assert_eq!(o0.index_outflow_increment_usd, 100.0 * (0.25 / 10.0));
        let expected_eq = 1024.0
            * libm::exp(
                exo_ret - 0.5 * expected_outflow_impact(o0.index_outflow_increment_usd / 1024.0),
            );
        assert_eq!(o0.closing_corporate_equity_usd, expected_eq);
        assert_eq!(
            o0.accounting_unrealized_pnl_usd,
            (8.0 - expected_sold) * (out.closing_spot_btc_price_usd - 100.0)
        );

        assert!(!out.treasuries[1].forced_sale_triggered);
        assert!(!out.treasuries[2].forced_sale_triggered);

        let o3 = out.treasuries[3];
        assert!(!o3.forced_sale_triggered);
        assert_eq!(o3.opening_gross_mnav, 0.0);
        assert_eq!(o3.opening_net_ltv, 0.0);
        assert_eq!(o3.opening_secured_ltv, 0.0);

        assert_eq!(out.treasuries[4].index_outflow_increment_usd, 1.0);
        Ok(())
    }

    #[test]
    fn miner_orders_validation_and_settlement_cash_boundary() -> TestResult {
        let mut f = Fixture::new(|_| {})?;
        let installed = f.cfg.engine2_miners.cohorts[0].installed_hashrate_ehs;

        let mut empty_cfg = f.cfg.engine2_miners.clone();
        empty_cfg.cohorts.clear();
        assert!(matches!(
            miner_orders(&empty_cfg, &f.post, &f.orders, &f.miners),
            Err(SimulationError::InvalidMinerState { .. })
        ));

        let mut short_post = f.post.clone();
        short_post.cohorts.pop();
        assert!(matches!(
            miner_orders(&f.cfg.engine2_miners, &short_post, &f.orders, &f.miners),
            Err(SimulationError::InvalidMinerState { .. })
        ));

        let mut short_orders = f.orders.clone();
        short_orders.cohorts.pop();
        assert!(matches!(
            miner_orders(&f.cfg.engine2_miners, &f.post, &short_orders, &f.miners),
            Err(SimulationError::InvalidMinerState { .. })
        ));

        let mut short_open = f.miners.clone();
        short_open.cohorts.pop();
        assert!(matches!(
            miner_orders(&f.cfg.engine2_miners, &f.post, &f.orders, &short_open),
            Err(SimulationError::InvalidMinerState { .. })
        ));

        type MinerMut = Box<
            dyn Fn(&mut Engine2Stage3State, &mut Engine2StepOutput, &mut Engine2SettlementState),
        >;
        let cases: Vec<(&str, MinerMut)> = vec![
            (
                "cash_nan",
                Box::new(|_, _, m| m.cohorts[0].cash_usd = f64::NAN),
            ),
            (
                "pre_nan",
                Box::new(|_, o, _| o.cohorts[0].pre_financing_cash_usd = f64::NAN),
            ),
            (
                "active_neg",
                Box::new(|_, _, m| m.cohorts[0].active_hashrate_ehs = -1.0),
            ),
            (
                "btc_neg",
                Box::new(|p, _, _| p.cohorts[0].btc_treasury = -1.0),
            ),
            (
                "rev_neg",
                Box::new(|_, o, _| o.cohorts[0].revolver_draw_usd = -1.0),
            ),
            (
                "sale_neg",
                Box::new(|_, o, _| o.cohorts[0].distressed_btc_sale = -1.0),
            ),
            (
                "prop_neg",
                Box::new(|_, o, _| o.cohorts[0].proposed_active_hashrate_ehs = -1.0),
            ),
            (
                "prop_hi",
                Box::new(move |_, o, _| {
                    o.cohorts[0].proposed_active_hashrate_ehs = installed + 1.0
                }),
            ),
            (
                "insolv_sale",
                Box::new(|p, o, m| {
                    m.cohorts[0].permanently_insolvent = true;
                    p.cohorts[0].btc_treasury = 0.0;
                    o.cohorts[0].distressed_btc_sale = 1.0;
                }),
            ),
            (
                "insolv_rev",
                Box::new(|p, o, m| {
                    m.cohorts[0].permanently_insolvent = true;
                    p.cohorts[0].btc_treasury = 0.0;
                    o.cohorts[0].revolver_draw_usd = 1.0;
                }),
            ),
            (
                "insolv_btc",
                Box::new(|p, _, m| {
                    m.cohorts[0].permanently_insolvent = true;
                    p.cohorts[0].btc_treasury = 1.0;
                }),
            ),
            (
                "agg_mismatch",
                Box::new(|_, o, _| o.total_distressed_btc_sales = 1.0),
            ),
        ];
        for (label, mutate) in cases {
            let mut p = f.post.clone();
            let mut o = f.orders.clone();
            let mut m = f.miners.clone();
            mutate(&mut p, &mut o, &mut m);
            assert!(
                matches!(
                    miner_orders(&f.cfg.engine2_miners, &p, &o, &m),
                    Err(SimulationError::InvalidMinerState { .. })
                ),
                "{label}"
            );
        }

        // Exact cash arithmetic with pre + revolver + distressed * execution (execution != 1.0)
        // and settled_cash_usd == 0.0 boundary on cohort 1.
        f.orders.cohorts[0].pre_financing_cash_usd = 10.0;
        f.orders.cohorts[0].revolver_draw_usd = 20.0;
        f.orders.cohorts[0].distressed_btc_sale = 2.0;
        f.orders.total_distressed_btc_sales = 2.0;
        f.post.cohorts[0].btc_treasury = 0.0;

        f.orders.cohorts[1].pre_financing_cash_usd = 0.0;
        f.orders.cohorts[1].revolver_draw_usd = 0.0;
        f.orders.cohorts[1].distressed_btc_sale = 0.0;
        f.post.cohorts[1].btc_treasury = 0.0;

        let out = f.step(0, 0.0)?;
        assert_eq!(
            out.miner_settlements[0].settled_cash_usd,
            10.0 + 20.0 + 2.0 * out.execution_btc_price_usd
        );
        assert!(!out.miner_settlements[0].newly_insolvent);
        assert_eq!(out.miner_settlements[1].settled_cash_usd, 0.0);
        assert!(!out.miner_settlements[1].newly_insolvent);
        assert!(!out.miner_settlements[1].permanently_insolvent);
        Ok(())
    }

    #[test]
    fn advance_engine5_step_multi_channel_subday_and_input_guards() -> TestResult {
        let mut f = Fixture::new(|c| {
            c.etf_momentum_window_days = 0.375;
            c.realized_vol_window_days = 0.5;
            c.etf_initial_aum_btc = 10.0;
            c.etf_max_aum_btc = 10.0;
            c.etf_outflow_return_sensitivity = 5.0;
            c.basis_initial_stock_btc = 10.0;
            c.initial_futures_basis_annual_pct = 5.0;
            c.equilibrium_futures_basis_annual_pct = 2.0;
            c.basis_reversion_rate_per_day = 2.0;
            c.basis_return_sensitivity_pct = 3.0;
            c.basis_hurdle_annual_pct = 7.0;
            c.basis_unwind_btc_per_annual_pct = 2.0;
            c.otc_max_inventory_btc = 8.0;
            c.otc_initial_inventory_used_btc = 7.0;
            c.otc_replenishment_btc_per_day = 2.0;
            c.otc_eligible_flow_fraction = 0.25;
            c.narrative_shock_intensity_per_year = 8_760.0;
            c.narrative_shock_liquidation_btc = 3.0;
            c.derivatives_open_interest_btc = 4.0;
            c.derivatives_cascade_drawdown_trigger = 0.2;
            c.maintenance_margin_band = 0.25;
            c.derivatives_oi_replenishment_rate_per_day = 2.0;
            c.normal_daily_adv_usd = MARK * 64.0;
            c.depth_floor_fraction = 0.1;
            c.volatility_depth_decay_alpha = 0.5;
            c.velocity_depth_decay_beta = 0.1;
            c.permanent_impact_gamma = 0.5;
            c.temporary_impact_eta = 0.5;
            c.temporary_impact_exponent_nu = 1.5;
            c.temporary_reversion_rate_per_day = 2.0;
            c.initial_temporary_dislocation = 0.1;
            let mut t0 = base_treasury("t0");
            t0.index_exclusion_start_day = 0.5;
            t0.index_exclusion_window_days = 2.0;
            t0.index_exclusion_equity_outflow_usd = 200.0;
            let mut t1 = t0.clone();
            t1.entity_id = "t1".into();
            t1.btc_holdings = 6.0;
            c.corporate_treasuries = vec![t0, t1];
        })?;
        let vol = f.cfg.exogenous_factors.btc_vol_annual;
        f.state.grid_time_step_hours = 6.0;
        let (hlen, kvol) = window_lengths(&f.cfg.engine5_liquidity_cascade, 6.0)?;
        let x = libm::log(MARK);
        f.state.log_price_history = filled_window(hlen, x)?;
        f.state.log_price_history[1] = x + 0.4;
        f.state.log_price_history[2] = x + 1.0;
        f.state.squared_return_ring = filled_window(kvol, 0.0)?;
        f.state.realized_vol_annual = 2.0 * vol;

        // Input domain guards.
        for (vol_arg, mark_arg, ret_arg, dd_arg) in [
            (0.0, MARK, 0.0, 0.0),
            (vol, 0.0, 0.0, 0.0),
            (vol, MARK, f64::NAN, 0.0),
            (vol, MARK, 0.0, -0.1),
            (vol, MARK, 0.0, 1.1),
        ] {
            let mut bad_state = f.state.clone();
            let mut bad_miners = f.miners.clone();
            let mut bad_routing = f.routing.clone();
            let mut rng = StepStageRng::new(&[2; 32], 0, RngStageId::Stage5Engine5Cascade, 3, 128);
            assert!(
                advance_engine5_step(
                    &f.cfg.engine5_liquidity_cascade,
                    &f.cfg.engine2_miners,
                    &f.cfg.engine3_pool_governance,
                    vol_arg,
                    &mut bad_state,
                    &f.post,
                    &f.orders,
                    &mut bad_miners,
                    true,
                    &mut bad_routing,
                    3,
                    6.0,
                    mark_arg,
                    ret_arg,
                    dd_arg,
                    &mut rng,
                )
                .is_err()
            );
        }

        // Pre-advance RNG so starting_words == 2 > 0.
        let mut rng = StepStageRng::new(&[3; 32], 0, RngStageId::Stage5Engine5Cascade, 3, 128);
        let _ = rng.next_u64()?;
        assert_eq!(rng.words_consumed(), 2);

        let out = advance_engine5_step(
            &f.cfg.engine5_liquidity_cascade,
            &f.cfg.engine2_miners,
            &f.cfg.engine3_pool_governance,
            vol,
            &mut f.state,
            &f.post,
            &f.orders,
            &mut f.miners,
            true,
            &mut f.routing,
            3,
            6.0,
            MARK,
            -0.2,
            0.45,
            &mut rng,
        )?;

        let days = 0.25;
        let expected_lag = 0.5 * (x + 0.4) + 0.5 * (x + 1.0);
        assert_eq!(out.interpolated_lagged_log_price, expected_lag);
        let hazard = 5.0 * (expected_lag - x) / 10.0;
        assert_eq!(out.q_etf_spot_btc, 10.0 * -libm::expm1(-hazard * days));
        assert_eq!(out.q_basis_btc, 2.0 * (7.0 - 5.0) * days);
        assert_eq!(
            out.closing_futures_basis_annual_pct,
            2.0 + libm::exp(-2.0 * days) * (5.0 - 2.0) + 3.0 * (-0.2)
        );
        assert_eq!(
            out.q_corp_total_btc,
            out.treasuries[0].btc_sold + out.treasuries[1].btc_sold
        );
        // start_day = 3 * 6 / 24 = 0.75 falls cleanly inside [0.5, 2.5].
        assert_eq!(
            out.treasuries[0].index_outflow_increment_usd,
            200.0 * (days / 2.0)
        );
        assert!(out.narrative_shock_events > 0);
        assert_eq!(out.q_narrative_btc, out.narrative_shock_events as f64 * 3.0);
        assert_eq!(out.rng_words_consumed, rng.words_consumed() - 2);
        let expected_margin = 4.0 * -libm::expm1(-0.25 / 0.25);
        assert_eq!(out.q_margin_btc, expected_margin);
        let post_oi = 4.0 - expected_margin;
        let refill = -libm::expm1(-2.0 * days);
        assert_eq!(
            f.state.derivatives_open_interest_btc,
            post_oi + refill * (4.0 - post_oi)
        );
        assert_eq!(out.otc_replenished_btc, 0.5);

        let lit_usd = out.q_lit_btc * MARK;
        let v0 = lit_usd / (MARK * 64.0 * days);
        assert_eq!(out.baseline_sell_velocity_ratio, v0);
        let eff_liq = MARK * 64.0 * libm::exp(-0.5 * 1.0 - 0.1 * v0);
        assert_eq!(out.effective_daily_liquidity_usd, eff_liq);
        let v_eff = lit_usd / (eff_liq * days);
        assert_eq!(out.permanent_log_impact, -0.5 * v_eff * days);
        let forcing = continuous_time_ou_forcing_integral(2.0, days)?;
        assert_eq!(
            out.closing_temporary_dislocation,
            libm::exp(-2.0 * days) * 0.1 + 0.5 * libm::pow(v_eff, 1.5) * forcing
        );
        Ok(())
    }

    #[test]
    fn underflow_guards_reject_zero_spot_and_zero_execution_independently() -> TestResult {
        // Case A: closing_spot_btc_price_usd underflows to 0.0 while execution == mark > 0.0.
        let mut fa = Fixture::new(|c| {
            c.min_log_price_clamp = -1000.0;
            c.permanent_impact_gamma = 1000.0;
        })?;
        assert!(matches!(
            fa.step(0, 0.5),
            Err(SimulationError::InvalidLiquidityCascadeState { .. })
        ));

        // Case B: execution_btc_price_usd underflows to 0.0 while closing_spot_btc_price_usd > 0.0.
        let tiny_mark = 1.0e-20;
        let mut fb = Fixture::new(|c| {
            c.initial_btc_price_usd = tiny_mark;
            c.min_log_price_clamp = -1000.0;
            c.max_log_price_clamp = 0.0;
            c.normal_daily_adv_usd = tiny_mark;
            c.permanent_impact_gamma = 0.0;
            c.temporary_impact_eta = 0.0;
            c.derivatives_open_interest_btc = 0.0;
            c.otc_eligible_flow_fraction = 0.0;
        })?;
        fb.sell(1.0e-310);
        let mut rng = StepStageRng::new(&[4; 32], 0, RngStageId::Stage5Engine5Cascade, 0, 128);
        assert!(matches!(
            advance_engine5_step(
                &fb.cfg.engine5_liquidity_cascade,
                &fb.cfg.engine2_miners,
                &fb.cfg.engine3_pool_governance,
                fb.cfg.exogenous_factors.btc_vol_annual,
                &mut fb.state,
                &fb.post,
                &fb.orders,
                &mut fb.miners,
                true,
                &mut fb.routing,
                0,
                HOURS_PER_DAY,
                tiny_mark,
                0.0,
                0.0,
                &mut rng,
            ),
            Err(SimulationError::InvalidLiquidityCascadeState { .. })
        ));
        Ok(())
    }

    #[test]
    fn filled_window_capacity_and_step_domain_guards_reject_each_invalid_input() -> TestResult {
        let empty = filled_window(0, 1.5)?;
        assert!(empty.is_empty());
        assert!(empty.capacity() >= 1);
        for len in [1_usize, 3, 4, 7, 8, 15, 16] {
            let win = filled_window(len, -2.25)?;
            assert_eq!(win.len(), len);
            assert!(win.capacity() > len);
        }

        let expected = Err(invalid(
            "invalid diffusion volatility, exogenous mark, return or drawdown",
        ));
        let cases: &[(f64, f64, f64, f64)] = &[
            (0.0, MARK, 0.0, 0.1),
            (-0.25, MARK, 0.0, 0.1),
            (f64::NAN, MARK, 0.0, 0.1),
            (f64::INFINITY, MARK, 0.0, 0.1),
            (0.55, 0.0, 0.0, 0.1),
            (0.55, -10.0, 0.0, 0.1),
            (0.55, f64::NAN, 0.0, 0.1),
            (0.55, f64::INFINITY, 0.0, 0.1),
            (0.55, MARK, f64::NAN, 0.1),
            (0.55, MARK, f64::INFINITY, 0.1),
            (0.55, MARK, f64::NEG_INFINITY, 0.1),
            (0.55, MARK, 0.0, -0.01),
            (0.55, MARK, 0.0, 1.01),
            (0.55, MARK, 0.0, f64::NAN),
        ];
        for &(vol, exo_mark, exo_ret, dd) in cases {
            let mut f = Fixture::new(|_| {})?;
            let mut rng = StepStageRng::new(&[9; 32], 0, RngStageId::Stage5Engine5Cascade, 0, 128);
            let res = advance_engine5_step(
                &f.cfg.engine5_liquidity_cascade,
                &f.cfg.engine2_miners,
                &f.cfg.engine3_pool_governance,
                vol,
                &mut f.state,
                &f.post,
                &f.orders,
                &mut f.miners,
                false,
                &mut f.routing,
                0,
                HOURS_PER_DAY,
                exo_mark,
                exo_ret,
                dd,
                &mut rng,
            );
            assert_eq!(res, expected);
        }
        Ok(())
    }
    #[test]
    fn bounded_creation_nets_sellers_and_mirrors_lit_impact() -> TestResult {
        let mut buy = Fixture::new(|c| {
            c.etf_initial_aum_btc = 8.0;
            c.etf_max_aum_btc = 10.0;
            c.etf_inflow_return_sensitivity = 1.0;
            c.etf_momentum_window_days = 1.0;
            c.otc_eligible_flow_fraction = 1.0;
            c.temporary_impact_eta = 0.25;
        })?;
        buy.state.log_price_history[1] = libm::log(MARK) - 1.0;
        buy.sell(1.0);
        let out = buy.step(0, 0.0)?;
        assert_eq!(out.q_etf_spot_btc, -2.0);
        assert_eq!(buy.state.etf_aum_btc, 10.0);
        assert_eq!(out.q_otc_absorbed_btc, 0.0);
        assert_eq!(out.q_lit_btc, -1.0);
        assert!(out.closing_spot_btc_price_usd > MARK);
        let mut sell = Fixture::new(|c| {
            c.etf_inflow_return_sensitivity = 1.0;
            c.temporary_impact_eta = 0.25;
        })?;
        sell.sell(1.0);
        let other = sell.step(0, 0.0)?;
        assert_eq!(out.permanent_log_impact, -other.permanent_log_impact);
        assert_eq!(
            out.closing_temporary_dislocation,
            -other.closing_temporary_dislocation
        );
        Ok(())
    }

    #[test]
    fn etf_creation_below_the_cap_and_redemption_follow_their_own_hazards() -> TestResult {
        let flow = |hours: f64, momentum: f64, inflow: f64| -> TestResult<f64> {
            let mut f = Fixture::new(|c| {
                c.etf_initial_aum_btc = 8.0;
                c.etf_max_aum_btc = 1_000.0;
                c.etf_inflow_return_sensitivity = inflow;
                c.etf_outflow_return_sensitivity = 2.0;
                c.etf_proportional_outflow_mode = true;
                c.etf_momentum_window_days = 1.0;
            })?;
            f.state = Engine5State::from_config(
                &f.cfg.engine5_liquidity_cascade,
                hours,
                f.cfg.exogenous_factors.btc_vol_annual,
            )?;
            let lag = (HOURS_PER_DAY / hours) as usize;
            f.state.log_price_history[lag] = libm::log(MARK) - momentum;
            Ok(f.step(0, 0.0)?.q_etf_spot_btc)
        };
        for hours in [HOURS_PER_DAY, HOURS_PER_DAY / 2.0] {
            let days = hours / HOURS_PER_DAY;
            let creation = 8.0 * libm::expm1(-0.5 * 0.25 * days);
            let redemption = -8.0 * libm::expm1(-2.0 * 0.25 * days);
            assert!((flow(hours, 0.25, 0.5)? - creation).abs() < 1e-12);
            assert!((flow(hours, -0.25, 0.5)? - redemption).abs() < 1e-12);
        }
        // Neither branch may report a negative zero when nothing flows.
        assert_eq!(flow(HOURS_PER_DAY, 0.0, 0.5)?.to_bits(), 0);
        assert_eq!(flow(HOURS_PER_DAY, 0.25, 0.0)?.to_bits(), 0);
        Ok(())
    }

    #[test]
    fn creation_mode_respects_configured_temporary_impact_exponent() -> TestResult {
        let run_with_nu =
            |nu: f64, net_buy: bool| -> Result<(f64, f64), Box<dyn std::error::Error>> {
                let mut f = Fixture::new(|c| {
                    c.normal_daily_adv_usd = 10.0 * MARK;
                    c.etf_initial_aum_btc = 8.0;
                    c.etf_max_aum_btc = 10.0;
                    c.etf_inflow_return_sensitivity = 1.0;
                    c.etf_momentum_window_days = 1.0;
                    c.otc_eligible_flow_fraction = 0.0;
                    c.temporary_impact_eta = 0.25;
                    c.temporary_impact_exponent_nu = nu;
                })?;
                if net_buy {
                    f.state.log_price_history[1] = libm::log(MARK) - 1.0;
                } else {
                    f.sell(2.0);
                }
                let out = f.step(0, 0.0)?;
                Ok((
                    out.closing_temporary_dislocation,
                    out.closing_spot_btc_price_usd,
                ))
            };

        let (disloc_buy_05, spot_buy_05) = run_with_nu(0.5, true)?;
        let (disloc_buy_06, spot_buy_06) = run_with_nu(0.6, true)?;
        assert!(disloc_buy_05 < 0.0 && disloc_buy_06 < 0.0);
        assert_ne!(disloc_buy_05, disloc_buy_06);
        assert_ne!(spot_buy_05, spot_buy_06);
        // For fractional |v| < 1, |v|^0.6 < |v|^0.5, so nu = 0.6 produces smaller temporary lift.
        assert!(disloc_buy_06.abs() < disloc_buy_05.abs());
        assert!(spot_buy_06 < spot_buy_05);

        let (disloc_sell_05, spot_sell_05) = run_with_nu(0.5, false)?;
        let (disloc_sell_06, spot_sell_06) = run_with_nu(0.6, false)?;
        assert!(disloc_sell_05 > 0.0 && disloc_sell_06 > 0.0);
        assert_ne!(disloc_sell_05, disloc_sell_06);
        assert_ne!(spot_sell_05, spot_sell_06);
        assert!(disloc_sell_06 < disloc_sell_05);
        assert!(spot_sell_06 > spot_sell_05);
        Ok(())
    }

    #[test]
    fn zero_inflow_sensitivity_keeps_unsigned_power_law_bit_exact() -> TestResult {
        // With ETF creation disabled (`etf_inflow_return_sensitivity == 0.0`) positive momentum
        // sells nothing, so the net sell velocity stays non-negative and the odd-symmetric impact law
        // must reproduce the plain `v^nu` branch bit-for-bit (no creation, no negative zero).
        let mut f = Fixture::new(|c| {
            c.normal_daily_adv_usd = 10.0 * MARK;
            c.etf_initial_aum_btc = 8.0;
            c.etf_max_aum_btc = 10.0;
            c.etf_inflow_return_sensitivity = 0.0;
            c.etf_momentum_window_days = 1.0;
            c.temporary_impact_eta = 0.25;
            c.temporary_impact_exponent_nu = 0.5;
            c.temporary_reversion_rate_per_day = 2.0;
        })?;
        f.state.log_price_history[1] = libm::log(MARK) - 1.0;
        f.sell(2.0);
        let out = f.step(0, 0.0)?;
        assert_eq!(out.q_etf_spot_btc.to_bits(), 0);
        let v = out.effective_sell_velocity_ratio;
        assert!(v > 0.0 && v.is_sign_positive());
        let days = f.state.grid_time_step_hours / HOURS_PER_DAY;
        let forcing = continuous_time_ou_forcing_integral(2.0, days)?;
        assert_eq!(
            out.closing_temporary_dislocation.to_bits(),
            (0.25 * libm::pow(v, 0.5) * forcing).to_bits()
        );
        Ok(())
    }

    #[test]
    fn fractional_redemptions_are_scale_independent_including_empty_stock() -> TestResult {
        for stock in [0.0, 0.001, 8.0] {
            let mut f = Fixture::new(|c| {
                c.etf_initial_aum_btc = stock;
                c.etf_max_aum_btc = stock;
                c.etf_momentum_window_days = 1.0;
                c.etf_outflow_return_sensitivity = 0.5;
                c.etf_proportional_outflow_mode = true;
            })?;
            f.state.log_price_history[1] = libm::log(MARK) + 1.0;
            let out = f.step(0, 0.0)?;
            assert_eq!(out.q_etf_spot_btc, stock * -libm::expm1(-0.5));
            assert_eq!(f.state.etf_aum_btc, stock - out.q_etf_spot_btc);
        }
        for invalid in [f64::NAN, -1.0, f64::INFINITY] {
            assert!(Fixture::new(|c| c.etf_inflow_return_sensitivity = invalid).is_err());
            assert!(Fixture::new(|c| c.etf_max_aum_btc = invalid).is_err());
        }
        Ok(())
    }
}
