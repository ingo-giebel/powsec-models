//! Stage 2 — Engine 4 fluid-weight priority fee clearing, mempool tail eviction, one-time
//! disallowed-inscription purge at soft-fork activation, and `sat/vB` revenue/EMA rules
//! (`CONCEPT.md` §2.1 Table 1, §2.4, §3.1 Table 2; `PSM-REQ-001`, `PSM-REQ-002`; Gate `M2.2`).
//!
//! Every capacity, arrival, elasticity, and EMA smoothing parameter loads from
//! [`Engine4FeeThermostatConfig`] or caller-supplied protocol state with zero hard-coded tuning
//! constants.

use crate::rng::{RngStageId, SimulationError, StageId, StepStageRng};
use crate::scenario::Engine4FeeThermostatConfig;

/// Bitcoin consensus weight units per virtual byte ($1\,\text{vB} = 4\,\text{WU}$, `CONCEPT.md` §2.4).
const WU_PER_VBYTE: f64 = 4.0;

/// Bitcoin protocol conversion from satoshis to `BTC` ($1\,\text{sat} = 10^{-8}\,\text{BTC}$, `CONCEPT.md` §2.4).
const BTC_PER_SAT: f64 = 1.0e-8;

/// Markov state slice owned exclusively by Stage 2 (`CONCEPT.md` §2.1 Table 1, §2.4).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Engine4State {
    /// Queued monetary transaction weight $Q_{\text{mon},t} \ge 0$ (`WU`).
    pub monetary_backlog_wu: f64,
    /// Queued data/inscription payload weight $Q_{\text{ins},t} \ge 0$ (`WU`).
    pub inscription_backlog_wu: f64,
    /// Current clearing feerate $f_t \ge f_{\min}$ (`sat/vB`).
    pub clearing_fee_sat_per_vb: f64,
    /// Rolling expected per-block total fee EMA $\hat{r}_{\text{fee},t} \ge 0$ (`BTC/block`).
    pub expected_total_fee_btc_per_block: f64,
    /// Rolling expected per-block inscription fee EMA $\hat{r}_{\text{ins},t} \ge 0$ (`BTC/block`).
    pub expected_inscription_fee_btc_per_block: f64,
    /// One-time disallowed-inscription backlog purge latch $\pi^{\text{purged}}_t$
    /// (`CONCEPT.md` Table 1: initialized to $\pi^{\text{purged}}_0 = \Lambda^{\text{sf}}_0$).
    pub disallowed_inscriptions_purged: bool,
}

impl Engine4State {
    /// Initializes a path's Stage 2 fee-market state $S_0$ from a validated
    /// [`Engine4FeeThermostatConfig`] and step-zero soft-fork status $\Lambda^{\text{sf}}_0$
    /// (`CONCEPT.md` §2.1 Table 1).
    ///
    /// # Errors
    ///
    /// Returns [`SimulationError::InvalidFeeMarketState`] if any backlog, feerate, capacity, or
    /// elasticity invariant is violated.
    pub fn from_config(
        config: &Engine4FeeThermostatConfig,
        initial_soft_fork_active: bool,
    ) -> Result<Self, SimulationError> {
        let state = Self {
            monetary_backlog_wu: config.initial_monetary_backlog_wu,
            inscription_backlog_wu: config.initial_inscription_backlog_wu,
            clearing_fee_sat_per_vb: config.initial_clearing_fee_sat_per_vb,
            expected_total_fee_btc_per_block: config.initial_expected_total_fee_btc_per_block,
            expected_inscription_fee_btc_per_block: config
                .initial_expected_inscription_fee_btc_per_block,
            disallowed_inscriptions_purged: initial_soft_fork_active,
        };
        state.validate(config)?;
        Ok(state)
    }

    /// Validates all Engine 4 configuration and Markov state invariants.
    ///
    /// # Errors
    ///
    /// Returns [`SimulationError::InvalidFeeMarketState`] if any state or config quantity lies
    /// outside its domain.
    pub fn validate(&self, config: &Engine4FeeThermostatConfig) -> Result<(), SimulationError> {
        validate_engine4_config(config)?;
        if !self.monetary_backlog_wu.is_finite() || self.monetary_backlog_wu < 0.0 {
            return Err(SimulationError::InvalidFeeMarketState {
                detail: "monetary_backlog_wu must be finite and non-negative",
            });
        }
        if !self.inscription_backlog_wu.is_finite() || self.inscription_backlog_wu < 0.0 {
            return Err(SimulationError::InvalidFeeMarketState {
                detail: "inscription_backlog_wu must be finite and non-negative",
            });
        }
        if !self.clearing_fee_sat_per_vb.is_finite()
            || self.clearing_fee_sat_per_vb < config.min_relay_fee_sat_per_vb
        {
            return Err(SimulationError::InvalidFeeMarketState {
                detail: "clearing_fee_sat_per_vb must be finite and >= min_relay_fee_sat_per_vb",
            });
        }
        if !self.expected_total_fee_btc_per_block.is_finite()
            || self.expected_total_fee_btc_per_block < 0.0
        {
            return Err(SimulationError::InvalidFeeMarketState {
                detail: "expected_total_fee_btc_per_block must be finite and non-negative",
            });
        }
        if !self.expected_inscription_fee_btc_per_block.is_finite()
            || self.expected_inscription_fee_btc_per_block < 0.0
        {
            return Err(SimulationError::InvalidFeeMarketState {
                detail: "expected_inscription_fee_btc_per_block must be finite and non-negative",
            });
        }
        Ok(())
    }
}

/// Per-step output emitted by Stage 2 (`Engine 4`) for downstream Stages 3 and 4 (`CONCEPT.md` §2.4).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Engine4StepOutput {
    /// Elastic monetary arrival intensity $\lambda_{\text{mon}}(f_t)$ (`tx/s`).
    pub monetary_arrival_rate_tx_per_sec: f64,
    /// Effective elastic inscription arrival intensity $\lambda^{\text{eff}}_{\text{ins},t}$ (`tx/s`).
    pub effective_inscription_arrival_rate_tx_per_sec: f64,
    /// Realized monetary transaction arrivals $A_{\text{mon},t}$ (`tx`).
    pub monetary_arrivals_tx: u64,
    /// Realized inscription payload arrivals $A_{\text{ins},t}$ (`tx`).
    pub inscription_arrivals_tx: u64,
    /// True iff the one-time disallowed-inscription backlog purge executed on this step.
    pub purged_this_step: bool,
    /// Queued inscription weight removed by the one-time activation purge (`WU`).
    pub purged_inscription_weight_wu: f64,
    /// Monetary transaction weight cleared into blocks $S_{\text{mon},t}$ (`WU`).
    pub serviced_monetary_wu: f64,
    /// Effective inscription block service capacity $C^{\text{ins}}_t$ (`WU`).
    pub inscription_service_capacity_wu: f64,
    /// Inscription payload weight cleared into blocks $S_{\text{ins},t}$ (`WU`).
    pub serviced_inscription_wu: f64,
    /// Monetary weight evicted above `mempool_eviction_limit_wu` (`WU`).
    pub evicted_monetary_wu: f64,
    /// Inscription weight evicted above `mempool_eviction_limit_wu` (`WU`).
    pub evicted_inscription_wu: f64,
    /// Realized step monetary fee revenue $R_{\text{fee,mon},t}$ (`BTC`).
    pub monetary_fee_revenue_btc: f64,
    /// Realized step inscription fee revenue $R_{\text{fee,ins},t}$ (`BTC`).
    pub inscription_fee_revenue_btc: f64,
    /// Total realized step fee revenue $R_{\text{fee},t} = R_{\text{fee,mon},t} + R_{\text{fee,ins},t}$ (`BTC`).
    pub total_fee_revenue_btc: f64,
    /// Post-eviction total backlog expressed in effective blocks $b^{\text{blk}}_{t+\Delta t}$.
    pub closing_backlog_in_blocks: f64,
    /// Cumulative 32-bit `ChaCha20Rng` words consumed on stream $K_{m,2,n}$.
    pub rng_words_consumed: u128,
}

/// Advances Stage 2 (`Engine 4`) across one step of duration `step_seconds` ($\Delta t_{\text{sec}} > 0$)
/// given Stage 1 `blocks_mined` ($K_t$), opening soft-fork activation state $\Lambda^{\text{sf}}_t$,
/// and opening pre-activation template-filtering share $\Phi^{\text{filter}}_t$ (`CONCEPT.md` §2.4).
///
/// # Guarantees
///
/// - Draws $(A_{\text{mon},t}, A_{\text{ins},t})$ in fixed order from Stage 2's dedicated stream
///   $K_{m,2,n}$ (`CONCEPT.md` §3.1 Table 2) via pure-Rust `libm`-backed Poisson sampling.
/// - Executes the disallowed-inscription backlog purge $\eta^{\text{purge}}_t = 1 - \psi_{\text{filter}}$
///   **at most once** per trajectory when $\Lambda^{\text{sf}}_t = \text{true}$ and
///   $\pi^{\text{purged}}_t = \text{false}$, latching $\pi^{\text{purged}}_{t+\Delta t} = \text{true}$
///   so surviving valid inscriptions are never haircut repeatedly across subsequent active steps.
/// - Preserves head-of-line monetary priority in both block service and mempool tail eviction,
///   and holds $\hat{r}_{\text{fee},t+\Delta t}, \hat{r}_{\text{ins},t+\Delta t}$ invariant on
///   zero-block steps ($K_t = 0$).
///
/// # Caller requirements
///
/// Use the current step's Stage 1 block count and the **opening** governance state. Supply a
/// finite positive duration, a loss fraction in `[0, 1]`, and a filter share in `[0, 1)`.
/// `rng` must be constructed for [`RngStageId::Stage2Engine4Fees`] on the current `(path, step)`.
///
/// # Errors
///
/// Returns [`SimulationError::StageRngMismatch`], [`SimulationError::InvalidStepDurationSeconds`],
/// [`SimulationError::InvalidFeeMarketState`], [`SimulationError::InvalidDistributionParameter`],
/// [`SimulationError::StepRngWordBudgetExceeded`], or [`SimulationError::NonFiniteArithmetic`].
///
/// # Cancellation and commit point
///
/// The synchronous step has no cancellation points. Changes commit to `*state` only on `Ok`.
/// Draws already consumed on error are not rolled back; reconstruct the stream before replay.
///
/// # Non-guarantees
///
/// Models aggregate monetary and inscription fluid weight queues rather than individual
/// UTXO ancestor/descendant package relay graphs (`CONCEPT.md` §2.4).
///
/// # Examples
///
/// ```
/// use powsec_core::engine4::{Engine4State, advance_engine4_step};
/// use powsec_core::rng::{RngStageId, StepStageRng};
/// use powsec_core::scenario::Engine4FeeThermostatConfig;
///
/// let cfg = Engine4FeeThermostatConfig {
///     block_weight_limit_wu: 4_000_000,
///     reserved_header_coinbase_wu: 4_000,
///     effective_block_weight_wu: 3_996_000,
///     mempool_eviction_limit_wu: 1_200_000_000,
///     min_relay_fee_sat_per_vb: 1.0,
///     reference_fee_sat_per_vb: 18.0,
///     initial_clearing_fee_sat_per_vb: 8.06,
///     monetary_priority_fee_premium: 0.25,
///     congestion_exponent_kappa: 1.35,
///     monetary_tx_weight_wu: 560,
///     inscription_tx_weight_wu: 1_800,
///     initial_monetary_backlog_wu: 1_198_800.0,
///     initial_inscription_backlog_wu: 799_200.0,
///     fee_ema_smoothing_alpha: 0.2,
///     initial_expected_total_fee_btc_per_block: 0.07,
///     initial_expected_inscription_fee_btc_per_block: 0.03,
///     base_monetary_arrival_tx_per_sec: 5.2,
///     base_inscription_arrival_tx_per_sec: 2.4,
///     monetary_fee_elasticity: 0.35,
///     inscription_fee_elasticity: 1.45,
/// };
/// let mut state = Engine4State::from_config(&cfg, false)?;
/// let mut rng = StepStageRng::new(&[0x22_u8; 32], 0, RngStageId::Stage2Engine4Fees, 0, 256);
/// let out = advance_engine4_step(&cfg, &mut state, 6, false, 0.85, 0.007, 3_600.0, &mut rng)?;
/// assert!(out.total_fee_revenue_btc > 0.0);
/// assert!(!out.purged_this_step);
/// # Ok::<(), powsec_core::rng::SimulationError>(())
/// ```
#[allow(clippy::too_many_arguments)]
pub fn advance_engine4_step(
    config: &Engine4FeeThermostatConfig,
    state: &mut Engine4State,
    blocks_mined: u32,
    opening_soft_fork_active: bool,
    inscription_fee_loss_fraction: f64,
    opening_pre_activation_filter_share: f64,
    step_seconds: f64,
    rng: &mut StepStageRng,
) -> Result<Engine4StepOutput, SimulationError> {
    advance_engine4_step_with_ablation(
        config,
        state,
        blocks_mined,
        opening_soft_fork_active,
        inscription_fee_loss_fraction,
        opening_pre_activation_filter_share,
        step_seconds,
        rng,
        true,
    )
}

#[allow(clippy::too_many_arguments)]
pub(crate) fn advance_engine4_step_with_ablation(
    config: &Engine4FeeThermostatConfig,
    state: &mut Engine4State,
    blocks_mined: u32,
    opening_soft_fork_active: bool,
    inscription_fee_loss_fraction: f64,
    opening_pre_activation_filter_share: f64,
    step_seconds: f64,
    rng: &mut StepStageRng,
    elastic_and_eviction_enabled: bool,
) -> Result<Engine4StepOutput, SimulationError> {
    rng.ensure_stage(RngStageId::Stage2Engine4Fees)?;
    if !step_seconds.is_finite() || step_seconds <= 0.0 {
        return Err(SimulationError::InvalidStepDurationSeconds { step_seconds });
    }
    if !inscription_fee_loss_fraction.is_finite()
        || !(0.0..=1.0).contains(&inscription_fee_loss_fraction)
    {
        return Err(SimulationError::InvalidFeeMarketState {
            detail: "inscription_fee_loss_fraction must be finite in [0.0, 1.0]",
        });
    }
    if !opening_pre_activation_filter_share.is_finite()
        || !(0.0..1.0).contains(&opening_pre_activation_filter_share)
    {
        return Err(SimulationError::InvalidFeeMarketState {
            detail: "opening_pre_activation_filter_share must be finite in [0.0, 1.0)",
        });
    }
    state.validate(config)?;

    let mut working = *state;

    // 1. Elastic transaction arrival intensities (CONCEPT.md §2.4).
    let fee_ratio = 1.0 + (working.clearing_fee_sat_per_vb / config.reference_fee_sat_per_vb);
    if !fee_ratio.is_finite() || fee_ratio <= 0.0 {
        return Err(SimulationError::NonFiniteArithmetic {
            stage: StageId::Stage2Engine4Fees,
            detail: "clearing-to-reference fee ratio overflowed finite f64",
        });
    }
    let lambda_mon = if elastic_and_eviction_enabled {
        config.base_monetary_arrival_tx_per_sec
            * libm::pow(fee_ratio, -config.monetary_fee_elasticity)
    } else {
        config.base_monetary_arrival_tx_per_sec
    };
    let sf_admission_factor = if opening_soft_fork_active {
        1.0 - inscription_fee_loss_fraction
    } else {
        1.0
    };
    let lambda_ins_eff = if elastic_and_eviction_enabled {
        sf_admission_factor
            * config.base_inscription_arrival_tx_per_sec
            * libm::pow(fee_ratio, -config.inscription_fee_elasticity)
    } else {
        sf_admission_factor * config.base_inscription_arrival_tx_per_sec
    };

    let mean_mon = lambda_mon * step_seconds;
    let mean_ins = lambda_ins_eff * step_seconds;
    if !mean_mon.is_finite() || !mean_ins.is_finite() {
        return Err(SimulationError::NonFiniteArithmetic {
            stage: StageId::Stage2Engine4Fees,
            detail: "Poisson arrival mean overflowed finite f64",
        });
    }

    // 2. Fixed ordered PRNG draws (A_mon, A_ins) on stream K_{m,2,n} (CONCEPT.md §3.1 Table 2).
    let monetary_arrivals_tx = rng.sample_poisson(mean_mon)?;
    let inscription_arrivals_tx = rng.sample_poisson(mean_ins)?;

    // 3. One-time disallowed-inscription backlog purge at soft-fork activation.
    let (eta_purge, purged_this_step) =
        if opening_soft_fork_active && !working.disallowed_inscriptions_purged {
            working.disallowed_inscriptions_purged = true;
            (1.0 - inscription_fee_loss_fraction, true)
        } else {
            (1.0, false)
        };
    let purged_inscription_weight_wu = working.inscription_backlog_wu * (1.0 - eta_purge);

    let pre_clearing_mon_wu = working.monetary_backlog_wu
        + (monetary_arrivals_tx as f64) * (config.monetary_tx_weight_wu as f64);
    let pre_clearing_ins_wu = eta_purge * working.inscription_backlog_wu
        + (inscription_arrivals_tx as f64) * (config.inscription_tx_weight_wu as f64);

    // 4. Priority clearing with pre-activation template-filtering capacity reduction.
    let w_eff = config.effective_block_weight_wu as f64;
    let total_block_capacity_wu = f64::from(blocks_mined) * w_eff;
    let serviced_monetary_wu = pre_clearing_mon_wu.min(total_block_capacity_wu);
    let effective_filter_share = if opening_soft_fork_active {
        0.0
    } else {
        opening_pre_activation_filter_share
    };
    let inscription_service_capacity_wu = ((1.0 - effective_filter_share)
        * (total_block_capacity_wu - serviced_monetary_wu))
        .max(0.0);
    let serviced_inscription_wu = pre_clearing_ins_wu.min(inscription_service_capacity_wu);

    // 5. Head-of-line monetary preservation and inscription-first mempool tail eviction.
    // The physical node memory-pool cap M_max stays active even when the fee-market thermostat
    // link is ablated, preventing unbounded queue accumulation.
    let residual_mon_wu = (pre_clearing_mon_wu - serviced_monetary_wu).max(0.0);
    let residual_ins_wu = (pre_clearing_ins_wu - serviced_inscription_wu).max(0.0);
    let m_max = config.mempool_eviction_limit_wu as f64;
    let next_mon_backlog_wu = residual_mon_wu.min(m_max);
    let next_ins_backlog_wu = residual_ins_wu.min((m_max - next_mon_backlog_wu).max(0.0));
    let evicted_monetary_wu = (residual_mon_wu - next_mon_backlog_wu).max(0.0);
    let evicted_inscription_wu = (residual_ins_wu - next_ins_backlog_wu).max(0.0);

    // 6. Exact sat/vB -> BTC step fee revenues.
    let f_mon = working.clearing_fee_sat_per_vb * (1.0 + config.monetary_priority_fee_premium);
    let f_ins = working.clearing_fee_sat_per_vb;
    let monetary_fee_revenue_btc = (serviced_monetary_wu / WU_PER_VBYTE) * f_mon * BTC_PER_SAT;
    let inscription_fee_revenue_btc =
        (serviced_inscription_wu / WU_PER_VBYTE) * f_ins * BTC_PER_SAT;
    let total_fee_revenue_btc = monetary_fee_revenue_btc + inscription_fee_revenue_btc;

    // 7. Clearing fee thermostat and zero-block-invariant per-block fee EMAs.
    // When the fee-thermostat link is ablated, hold the clearing fee at its opening scenario
    // rate so arrivals, queue cap, and per-byte fees define a bounded unresponsive counterfactual.
    let closing_backlog_in_blocks = (next_mon_backlog_wu + next_ins_backlog_wu) / w_eff;
    let next_clearing_fee = if !elastic_and_eviction_enabled {
        config.initial_clearing_fee_sat_per_vb
    } else if closing_backlog_in_blocks == 0.0 {
        config.min_relay_fee_sat_per_vb
    } else {
        config.min_relay_fee_sat_per_vb
            + config.reference_fee_sat_per_vb
                * libm::pow(closing_backlog_in_blocks, config.congestion_exponent_kappa)
    };

    let (next_expected_total_fee, next_expected_ins_fee) = if blocks_mined > 0 {
        let k_f = f64::from(blocks_mined);
        let alpha = config.fee_ema_smoothing_alpha;
        let r_hat_total = (1.0 - alpha) * working.expected_total_fee_btc_per_block
            + alpha * (total_fee_revenue_btc / k_f);
        let r_hat_ins = (1.0 - alpha) * working.expected_inscription_fee_btc_per_block
            + alpha * (inscription_fee_revenue_btc / k_f);
        (r_hat_total, r_hat_ins)
    } else {
        (
            working.expected_total_fee_btc_per_block,
            working.expected_inscription_fee_btc_per_block,
        )
    };

    // Arrival intensities were checked before sampling. Guard the remaining outputs and
    // closing state together, before committing even the one-time purge latch.
    if ![
        purged_inscription_weight_wu,
        serviced_monetary_wu,
        inscription_service_capacity_wu,
        serviced_inscription_wu,
        evicted_monetary_wu,
        evicted_inscription_wu,
        monetary_fee_revenue_btc,
        inscription_fee_revenue_btc,
        total_fee_revenue_btc,
        closing_backlog_in_blocks,
        next_mon_backlog_wu,
        next_ins_backlog_wu,
        next_clearing_fee,
        next_expected_total_fee,
        next_expected_ins_fee,
    ]
    .into_iter()
    .all(f64::is_finite)
    {
        return Err(SimulationError::NonFiniteArithmetic {
            stage: StageId::Stage2Engine4Fees,
            detail: "Engine 4 closing state or output overflowed finite f64",
        });
    }

    working.monetary_backlog_wu = next_mon_backlog_wu;
    working.inscription_backlog_wu = next_ins_backlog_wu;
    working.clearing_fee_sat_per_vb = next_clearing_fee;
    working.expected_total_fee_btc_per_block = next_expected_total_fee;
    working.expected_inscription_fee_btc_per_block = next_expected_ins_fee;

    *state = working;
    Ok(Engine4StepOutput {
        monetary_arrival_rate_tx_per_sec: lambda_mon,
        effective_inscription_arrival_rate_tx_per_sec: lambda_ins_eff,
        monetary_arrivals_tx,
        inscription_arrivals_tx,
        purged_this_step,
        purged_inscription_weight_wu,
        serviced_monetary_wu,
        inscription_service_capacity_wu,
        serviced_inscription_wu,
        evicted_monetary_wu,
        evicted_inscription_wu,
        monetary_fee_revenue_btc,
        inscription_fee_revenue_btc,
        total_fee_revenue_btc,
        closing_backlog_in_blocks,
        rng_words_consumed: rng.words_consumed(),
    })
}

fn validate_engine4_config(config: &Engine4FeeThermostatConfig) -> Result<(), SimulationError> {
    if config.reserved_header_coinbase_wu >= config.block_weight_limit_wu {
        return Err(SimulationError::InvalidFeeMarketState {
            detail: "reserved_header_coinbase_wu must be strictly less than block_weight_limit_wu",
        });
    }
    let expected_eff = config.block_weight_limit_wu - config.reserved_header_coinbase_wu;
    if config.effective_block_weight_wu != expected_eff {
        return Err(SimulationError::InvalidFeeMarketState {
            detail: "effective_block_weight_wu must equal block_weight_limit_wu - reserved_header_coinbase_wu > 0",
        });
    }
    if config.mempool_eviction_limit_wu < config.block_weight_limit_wu {
        return Err(SimulationError::InvalidFeeMarketState {
            detail: "mempool_eviction_limit_wu must be >= block_weight_limit_wu",
        });
    }
    if config.monetary_tx_weight_wu == 0
        || config.monetary_tx_weight_wu > config.effective_block_weight_wu
        || config.inscription_tx_weight_wu == 0
        || config.inscription_tx_weight_wu > config.effective_block_weight_wu
    {
        return Err(SimulationError::InvalidFeeMarketState {
            detail: "transaction weights must lie in [1, effective_block_weight_wu]",
        });
    }
    if !config.min_relay_fee_sat_per_vb.is_finite()
        || config.min_relay_fee_sat_per_vb <= 0.0
        || !config.reference_fee_sat_per_vb.is_finite()
        || config.reference_fee_sat_per_vb <= 0.0
        || !config.initial_clearing_fee_sat_per_vb.is_finite()
        || config.initial_clearing_fee_sat_per_vb < config.min_relay_fee_sat_per_vb
    {
        return Err(SimulationError::InvalidFeeMarketState {
            detail: "relay, reference, and initial clearing fees must be finite and satisfy f_0 >= f_min > 0",
        });
    }
    if !config.initial_monetary_backlog_wu.is_finite()
        || config.initial_monetary_backlog_wu < 0.0
        || !config.initial_inscription_backlog_wu.is_finite()
        || config.initial_inscription_backlog_wu < 0.0
        || !config.initial_expected_total_fee_btc_per_block.is_finite()
        || !config
            .initial_expected_inscription_fee_btc_per_block
            .is_finite()
        || config.initial_expected_inscription_fee_btc_per_block < 0.0
        || config.initial_expected_inscription_fee_btc_per_block
            > config.initial_expected_total_fee_btc_per_block
    {
        return Err(SimulationError::InvalidFeeMarketState {
            detail: "initial backlogs and fee EMAs must be finite and non-negative, with inscription fees no greater than total fees",
        });
    }
    if !config.monetary_priority_fee_premium.is_finite()
        || config.monetary_priority_fee_premium < 0.0
        || !config.congestion_exponent_kappa.is_finite()
        || config.congestion_exponent_kappa <= 0.0
        || !config.fee_ema_smoothing_alpha.is_finite()
        || config.fee_ema_smoothing_alpha <= 0.0
        || config.fee_ema_smoothing_alpha > 1.0
    {
        return Err(SimulationError::InvalidFeeMarketState {
            detail: "fee premium, kappa, or EMA smoothing alpha out of bounds",
        });
    }
    if !config.base_monetary_arrival_tx_per_sec.is_finite()
        || config.base_monetary_arrival_tx_per_sec < 0.0
        || !config.base_inscription_arrival_tx_per_sec.is_finite()
        || config.base_inscription_arrival_tx_per_sec < 0.0
    {
        return Err(SimulationError::InvalidFeeMarketState {
            detail: "base arrival rates must be finite and non-negative",
        });
    }
    if !config.monetary_fee_elasticity.is_finite()
        || config.monetary_fee_elasticity <= 0.0
        || !config.inscription_fee_elasticity.is_finite()
        || config.inscription_fee_elasticity <= config.monetary_fee_elasticity
    {
        return Err(SimulationError::InvalidFeeMarketState {
            detail: "elasticities must satisfy inscription_fee_elasticity > monetary_fee_elasticity > 0",
        });
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    fn sample_fee_config() -> Engine4FeeThermostatConfig {
        Engine4FeeThermostatConfig {
            block_weight_limit_wu: 4_000_000,
            reserved_header_coinbase_wu: 4_000,
            effective_block_weight_wu: 3_996_000,
            mempool_eviction_limit_wu: 20_000_000,
            min_relay_fee_sat_per_vb: 1.0,
            reference_fee_sat_per_vb: 18.0,
            initial_clearing_fee_sat_per_vb: 10.0,
            monetary_priority_fee_premium: 0.25,
            congestion_exponent_kappa: 1.35,
            monetary_tx_weight_wu: 560,
            inscription_tx_weight_wu: 1_800,
            initial_monetary_backlog_wu: 1_000_000.0,
            initial_inscription_backlog_wu: 4_000_000.0,
            fee_ema_smoothing_alpha: 0.2,
            initial_expected_total_fee_btc_per_block: 0.08,
            initial_expected_inscription_fee_btc_per_block: 0.03,
            base_monetary_arrival_tx_per_sec: 0.0,
            base_inscription_arrival_tx_per_sec: 0.0,
            monetary_fee_elasticity: 0.35,
            inscription_fee_elasticity: 1.45,
        }
    }

    fn fee_rng(step: u64) -> StepStageRng {
        StepStageRng::new(&[0x44; 32], 0, RngStageId::Stage2Engine4Fees, step, 64)
    }

    #[test]
    fn executes_one_time_disallowed_inscription_purge_at_soft_fork_activation()
    -> Result<(), SimulationError> {
        let cfg = sample_fee_config();
        let mut state = Engine4State::from_config(&cfg, false)?;
        assert!(!state.disallowed_inscriptions_purged);

        // Step 0: pre-activation (Lambda^sf = false), 0 blocks mined, 0 arrivals -> no purge.
        let mut rng0 = StepStageRng::new(&[0x44_u8; 32], 0, RngStageId::Stage2Engine4Fees, 0, 64);
        let out0 = advance_engine4_step(&cfg, &mut state, 0, false, 0.85, 0.20, 600.0, &mut rng0)?;
        assert!(!out0.purged_this_step);
        assert_eq!(out0.purged_inscription_weight_wu, 0.0);
        assert_eq!(state.inscription_backlog_wu, 4_000_000.0);
        // Zero blocks mined -> fee EMAs MUST persist unchanged!
        assert_eq!(state.expected_total_fee_btc_per_block, 0.08);
        assert_eq!(state.expected_inscription_fee_btc_per_block, 0.03);

        // Step 1: soft fork transitions 0 -> 1 (Lambda^sf = true, pi^purged = false).
        // Exactly 85% (3,400,000 WU) of queued inscriptions are purged ONCE, leaving 600,000 WU valid.
        let mut rng1 = StepStageRng::new(&[0x44_u8; 32], 0, RngStageId::Stage2Engine4Fees, 1, 64);
        let out1 = advance_engine4_step(&cfg, &mut state, 0, true, 0.85, 0.20, 600.0, &mut rng1)?;
        assert!(out1.purged_this_step);
        assert!((out1.purged_inscription_weight_wu - 3_400_000.0).abs() < 1.0e-6);
        assert!((state.inscription_backlog_wu - 600_000.0).abs() < 1.0e-6);
        assert!(state.disallowed_inscriptions_purged);

        // Step 2: subsequent active step (Lambda^sf = true, pi^purged = true) -> surviving valid
        // 600,000 WU MUST NOT be purged again!
        let mut rng2 = StepStageRng::new(&[0x44_u8; 32], 0, RngStageId::Stage2Engine4Fees, 2, 64);
        let out2 = advance_engine4_step(&cfg, &mut state, 0, true, 0.85, 0.0, 600.0, &mut rng2)?;
        assert!(!out2.purged_this_step);
        assert_eq!(out2.purged_inscription_weight_wu, 0.0);
        assert!((state.inscription_backlog_wu - 600_000.0).abs() < 1.0e-6);

        // Also verify Table 1 invariant: if a scenario starts already active at step 0
        // (Lambda^sf_0 = true), pi^purged_0 initializes true so step 0 does not double-purge.
        let mut pre_active = Engine4State::from_config(&cfg, true)?;
        assert!(pre_active.disallowed_inscriptions_purged);
        let mut rng_pre =
            StepStageRng::new(&[0x44_u8; 32], 1, RngStageId::Stage2Engine4Fees, 0, 64);
        let out_pre = advance_engine4_step(
            &cfg,
            &mut pre_active,
            0,
            true,
            0.85,
            0.0,
            600.0,
            &mut rng_pre,
        )?;
        assert!(!out_pre.purged_this_step);
        assert_eq!(pre_active.inscription_backlog_wu, 4_000_000.0);
        Ok(())
    }

    #[test]
    fn enforces_priority_clearing_filter_capacity_eviction_and_sat_per_vb_revenue()
    -> Result<(), SimulationError> {
        let mut cfg = sample_fee_config();
        // 1 block has W_eff = 3,996,000 WU.
        // Set initial_monetary_backlog_wu = 1,996,000 WU, initial_inscription_backlog_wu = 3,000,000 WU,
        // f_0 = 20.0 sat/vB, premium = 0.25 -> f_mon = 25.0 sat/vB, f_ins = 20.0 sat/vB.
        cfg.initial_monetary_backlog_wu = 1_996_000.0;
        cfg.initial_inscription_backlog_wu = 3_000_000.0;
        cfg.initial_clearing_fee_sat_per_vb = 20.0;
        cfg.mempool_eviction_limit_wu = 4_000_000;

        let mut state = Engine4State::from_config(&cfg, false)?;
        let mut rng = StepStageRng::new(&[0x51_u8; 32], 0, RngStageId::Stage2Engine4Fees, 0, 64);

        // Pre-activation filter share = 0.25 reduces remaining 2,000,000 WU block space to 1,500,000 WU.
        let out = advance_engine4_step(&cfg, &mut state, 1, false, 0.85, 0.25, 600.0, &mut rng)?;
        assert_eq!(out.serviced_monetary_wu, 1_996_000.0);
        assert!((out.inscription_service_capacity_wu - 1_500_000.0).abs() < 1.0e-9);
        assert!((out.serviced_inscription_wu - 1_500_000.0).abs() < 1.0e-9);

        // Exact BTC revenues:
        // monetary: (1,996,000 / 4) vB * 25 sat/vB * 1e-8 = 499,000 * 25 * 1e-8 = 0.12475 BTC
        // inscription: (1,500,000 / 4) vB * 20 sat/vB * 1e-8 = 375,000 * 20 * 1e-8 = 0.07500 BTC
        assert!((out.monetary_fee_revenue_btc - 0.12475).abs() < 1.0e-12);
        assert!((out.inscription_fee_revenue_btc - 0.07500).abs() < 1.0e-12);
        assert!((out.total_fee_revenue_btc - 0.19975).abs() < 1.0e-12);

        assert_eq!(state.inscription_backlog_wu, 1_500_000.0);
        let mut active = Engine4State::from_config(&cfg, true)?;
        let unfiltered = advance_engine4_step(
            &cfg,
            &mut active,
            1,
            true,
            0.85,
            0.25,
            600.0,
            &mut fee_rng(0),
        )?;
        assert_eq!(unfiltered.inscription_service_capacity_wu, 2_000_000.0);
        assert_eq!(unfiltered.serviced_inscription_wu, 2_000_000.0);
        assert_eq!(active.inscription_backlog_wu, 1_000_000.0);

        // Test head-of-line monetary preservation and inscription-first eviction when residual > M_max:
        // Set residual monetary = 3,500,000 WU and residual inscription = 2,000,000 WU against M_max = 4,000,000 WU.
        state.monetary_backlog_wu = 3_500_000.0;
        state.inscription_backlog_wu = 2_000_000.0;
        let mut rng_ev = StepStageRng::new(&[0x51_u8; 32], 0, RngStageId::Stage2Engine4Fees, 1, 64);
        let out_ev =
            advance_engine4_step(&cfg, &mut state, 0, false, 0.85, 0.0, 600.0, &mut rng_ev)?;
        assert_eq!(state.monetary_backlog_wu, 3_500_000.0);
        assert_eq!(state.inscription_backlog_wu, 500_000.0);
        assert_eq!(out_ev.evicted_monetary_wu, 0.0);
        assert_eq!(out_ev.evicted_inscription_wu, 1_500_000.0);

        // Extreme monetary surge > M_max evicts 100% of inscriptions and caps monetary at M_max.
        state.monetary_backlog_wu = 5_000_000.0;
        state.inscription_backlog_wu = 500_000.0;
        let mut rng_ext =
            StepStageRng::new(&[0x51_u8; 32], 0, RngStageId::Stage2Engine4Fees, 2, 64);
        let out_ext =
            advance_engine4_step(&cfg, &mut state, 0, false, 0.85, 0.0, 600.0, &mut rng_ext)?;
        assert_eq!(state.monetary_backlog_wu, 4_000_000.0);
        assert_eq!(state.inscription_backlog_wu, 0.0);
        assert_eq!(out_ext.evicted_monetary_wu, 1_000_000.0);
        assert_eq!(out_ext.evicted_inscription_wu, 500_000.0);
        Ok(())
    }

    #[test]
    fn enforces_rng_word_budget_and_rejects_invalid_inputs_with_atomic_rollback()
    -> Result<(), SimulationError> {
        let mut cfg = sample_fee_config();
        cfg.base_monetary_arrival_tx_per_sec = 5.0;
        cfg.base_inscription_arrival_tx_per_sec = 2.0;
        let initial = Engine4State::from_config(&cfg, false)?;
        let mut state = initial;

        // Two small positive means: the first draw fits, the second exhausts the budget.
        let mut tight_rng =
            StepStageRng::new(&[0x88_u8; 32], 2, RngStageId::Stage2Engine4Fees, 5, 2);
        let result =
            advance_engine4_step(&cfg, &mut state, 6, false, 0.85, 0.0, 1.0, &mut tight_rng);
        assert!(matches!(
            result,
            Err(SimulationError::StepRngWordBudgetExceeded {
                path_index: 2,
                stage: StageId::Stage2Engine4Fees,
                step_index: 5,
                max_step_rng_words: 2,
                words_consumed: 4,
            })
        ));
        assert_eq!(tight_rng.words_consumed(), 2);
        assert_eq!(state, initial, "Engine 4 state must roll back on RNG error");

        let mut wrong_stage =
            StepStageRng::new(&[0x88_u8; 32], 0, RngStageId::Stage1Engine1Daa, 0, 64);
        assert!(matches!(
            advance_engine4_step(
                &cfg,
                &mut state,
                1,
                false,
                0.5,
                0.0,
                600.0,
                &mut wrong_stage
            ),
            Err(SimulationError::StageRngMismatch { .. })
        ));

        let mut ok_rng = StepStageRng::new(&[0x88_u8; 32], 0, RngStageId::Stage2Engine4Fees, 0, 64);
        assert!(matches!(
            advance_engine4_step(&cfg, &mut state, 1, false, 1.5, 0.0, 600.0, &mut ok_rng),
            Err(SimulationError::InvalidFeeMarketState { .. })
        ));
        assert!(matches!(
            advance_engine4_step(&cfg, &mut state, 1, false, 0.5, 1.05, 600.0, &mut ok_rng),
            Err(SimulationError::InvalidFeeMarketState { .. })
        ));
        assert!(matches!(
            advance_engine4_step(&cfg, &mut state, 1, false, 0.5, 0.0, -10.0, &mut ok_rng),
            Err(SimulationError::InvalidStepDurationSeconds { .. })
        ));
        for (loss, filter) in [
            (0.0, 1.0),
            (-0.1, 0.0),
            (0.0, -0.1),
            (f64::NAN, 0.0),
            (0.0, f64::INFINITY),
        ] {
            assert!(matches!(
                advance_engine4_step(&cfg, &mut state, 1, true, loss, filter, 1.0, &mut ok_rng),
                Err(SimulationError::InvalidFeeMarketState { .. })
            ));
        }
        for seconds in [0.0, f64::NAN, f64::INFINITY] {
            assert!(matches!(
                advance_engine4_step(&cfg, &mut state, 1, false, 0.0, 0.0, seconds, &mut ok_rng),
                Err(SimulationError::InvalidStepDurationSeconds { .. })
            ));
        }
        assert_eq!(ok_rng.words_consumed(), 0);
        assert_eq!(wrong_stage.words_consumed(), 0);
        assert_eq!(state, initial);
        Ok(())
    }

    #[test]
    fn ablated_arrivals_retain_soft_fork_admission_cap_backlog_and_hold_initial_fee()
    -> Result<(), SimulationError> {
        let mut cfg = sample_fee_config();
        cfg.base_monetary_arrival_tx_per_sec = 5.0;
        cfg.base_inscription_arrival_tx_per_sec = 2.5;
        cfg.mempool_eviction_limit_wu = 6_000_000;
        let mut state = Engine4State::from_config(&cfg, false)?;
        let out = advance_engine4_step_with_ablation(
            &cfg,
            &mut state,
            0,
            true,
            0.25,
            0.0,
            3_600.0,
            &mut fee_rng(0),
            false,
        )?;
        // 75% of 2.5 tx/s and 100% of 5.0 tx/s, independent of the positive clearing fee.
        assert_eq!(out.monetary_arrival_rate_tx_per_sec, 5.0);
        assert_eq!(out.effective_inscription_arrival_rate_tx_per_sec, 1.875);
        // Physical mempool cap remains active and clearing fee stays fixed at its initial rate.
        assert_eq!(
            state.monetary_backlog_wu + state.inscription_backlog_wu,
            cfg.mempool_eviction_limit_wu as f64
        );
        assert!(out.evicted_monetary_wu > 0.0 || out.evicted_inscription_wu > 0.0);
        assert_eq!(
            state.clearing_fee_sat_per_vb,
            cfg.initial_clearing_fee_sat_per_vb
        );

        // Clearing the entire backlog with abundant blocks still holds the ablated fee at its
        // initial scenario level rather than dropping to min_relay_fee_sat_per_vb.
        let out_clear = advance_engine4_step_with_ablation(
            &cfg,
            &mut state,
            10,
            true,
            0.25,
            0.0,
            1.0,
            &mut fee_rng(1),
            false,
        )?;
        assert_eq!(out_clear.closing_backlog_in_blocks, 0.0);
        assert_eq!(
            state.clearing_fee_sat_per_vb,
            cfg.initial_clearing_fee_sat_per_vb
        );
        Ok(())
    }

    #[test]
    fn draws_elastic_arrivals_in_order_and_purges_only_opening_weight()
    -> Result<(), SimulationError> {
        let mut cfg = sample_fee_config();
        cfg.reference_fee_sat_per_vb = cfg.initial_clearing_fee_sat_per_vb;
        cfg.monetary_fee_elasticity = 1.0;
        cfg.inscription_fee_elasticity = 2.0;
        cfg.base_monetary_arrival_tx_per_sec = 8.0;
        cfg.base_inscription_arrival_tx_per_sec = 8.0;
        // Fee ratio 2 gives 4 monetary and 2 inscription tx/s before admission filtering.
        for (active, loss, ins_rate, retained_wu) in [
            (false, 0.5, 2.0, 4_000_000.0),
            (true, 0.5, 1.0, 2_000_000.0),
            (true, 1.0, 0.0, 0.0),
        ] {
            let mut reference = fee_rng(0);
            let mon = reference.sample_poisson(8.0)?;
            let ins = reference.sample_poisson(ins_rate * 2.0)?;
            let mut state = Engine4State::from_config(&cfg, false)?;
            let out = advance_engine4_step(
                &cfg,
                &mut state,
                0,
                active,
                loss,
                0.25,
                2.0,
                &mut fee_rng(0),
            )?;
            assert_eq!(out.monetary_arrival_rate_tx_per_sec, 4.0);
            assert_eq!(out.effective_inscription_arrival_rate_tx_per_sec, ins_rate);
            assert_eq!(
                (out.monetary_arrivals_tx, out.inscription_arrivals_tx),
                (mon, ins)
            );
            assert_eq!(out.rng_words_consumed, reference.words_consumed());
            assert_eq!(state.monetary_backlog_wu, 1_000_000.0 + mon as f64 * 560.0);
            assert_eq!(
                state.inscription_backlog_wu,
                retained_wu + ins as f64 * 1_800.0
            );
        }
        Ok(())
    }

    #[test]
    fn thermostat_uses_capped_backlog_and_emas_use_per_block_fees() -> Result<(), SimulationError> {
        let mut cfg = sample_fee_config();
        cfg.mempool_eviction_limit_wu = 7_992_000;
        cfg.congestion_exponent_kappa = 2.0;
        cfg.initial_inscription_backlog_wu = 8_000_000.0;
        cfg.fee_ema_smoothing_alpha = 0.5;
        let mut state = Engine4State::from_config(&cfg, false)?;
        let idle =
            advance_engine4_step(&cfg, &mut state, 0, false, 0.0, 0.0, 1.0, &mut fee_rng(0))?;
        assert_eq!(idle.closing_backlog_in_blocks, 2.0);
        assert_eq!(idle.evicted_inscription_wu, 1_008_000.0);
        assert_eq!(state.clearing_fee_sat_per_vb, 73.0);
        assert_eq!(idle.total_fee_revenue_btc, 0.0);
        assert_eq!(idle.rng_words_consumed, 0);
        let cleared =
            advance_engine4_step(&cfg, &mut state, 2, false, 0.0, 0.0, 1.0, &mut fee_rng(1))?;
        assert_eq!(cleared.closing_backlog_in_blocks, 0.0);
        assert_eq!(state.clearing_fee_sat_per_vb, cfg.min_relay_fee_sat_per_vb);
        assert_eq!(
            state.expected_total_fee_btc_per_block,
            0.04 + cleared.total_fee_revenue_btc / 4.0
        );
        assert_eq!(
            state.expected_inscription_fee_btc_per_block,
            0.015 + cleared.inscription_fee_revenue_btc / 4.0
        );
        Ok(())
    }

    #[test]
    fn rejects_invalid_config_and_state() -> Result<(), SimulationError> {
        let cfg = sample_fee_config();
        let state = Engine4State::from_config(&cfg, false)?;
        for bad in [
            Engine4FeeThermostatConfig {
                reserved_header_coinbase_wu: cfg.block_weight_limit_wu,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                effective_block_weight_wu: 1,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                mempool_eviction_limit_wu: 0,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                monetary_tx_weight_wu: 0,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                inscription_tx_weight_wu: cfg.block_weight_limit_wu,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                reference_fee_sat_per_vb: 0.0,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                initial_expected_inscription_fee_btc_per_block: 1.0,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                monetary_priority_fee_premium: -1.0,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                congestion_exponent_kappa: 0.0,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                fee_ema_smoothing_alpha: 0.0,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                fee_ema_smoothing_alpha: 1.5,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                base_monetary_arrival_tx_per_sec: f64::INFINITY,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                base_inscription_arrival_tx_per_sec: -1.0,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                inscription_fee_elasticity: cfg.monetary_fee_elasticity,
                ..cfg
            },
        ] {
            assert!(matches!(
                Engine4State::from_config(&bad, false),
                Err(SimulationError::InvalidFeeMarketState { .. })
            ));
        }
        for bad in [
            Engine4State {
                monetary_backlog_wu: f64::NAN,
                ..state
            },
            Engine4State {
                inscription_backlog_wu: -1.0,
                ..state
            },
            Engine4State {
                clearing_fee_sat_per_vb: 0.0,
                ..state
            },
            Engine4State {
                expected_total_fee_btc_per_block: f64::INFINITY,
                ..state
            },
            Engine4State {
                expected_inscription_fee_btc_per_block: -1.0,
                ..state
            },
        ] {
            assert!(matches!(
                bad.validate(&cfg),
                Err(SimulationError::InvalidFeeMarketState { .. })
            ));
        }
        Ok(())
    }

    #[test]
    fn non_finite_arithmetic_never_commits_the_purge() -> Result<(), SimulationError> {
        let cfg = sample_fee_config();
        for overflow in [
            Engine4FeeThermostatConfig {
                reference_fee_sat_per_vb: f64::MIN_POSITIVE,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                base_monetary_arrival_tx_per_sec: f64::MAX,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                monetary_priority_fee_premium: f64::MAX,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                initial_monetary_backlog_wu: 15_000_000.0,
                congestion_exponent_kappa: f64::MAX,
                ..cfg
            },
        ] {
            let initial = Engine4State::from_config(&overflow, false)?;
            let mut state = initial;
            assert!(matches!(
                advance_engine4_step(
                    &overflow,
                    &mut state,
                    1,
                    true,
                    0.5,
                    0.0,
                    600.0,
                    &mut fee_rng(0)
                ),
                Err(SimulationError::NonFiniteArithmetic {
                    stage: StageId::Stage2Engine4Fees,
                    ..
                })
            ));
            assert_eq!(state, initial);
        }
        Ok(())
    }

    #[test]
    fn validates_state_fee_ema_zero_and_negative_boundaries() -> Result<(), SimulationError> {
        let cfg = sample_fee_config();
        let base = Engine4State::from_config(&cfg, false)?;

        let zero_fees = Engine4State {
            expected_total_fee_btc_per_block: 0.0,
            expected_inscription_fee_btc_per_block: 0.0,
            ..base
        };
        assert!(zero_fees.validate(&cfg).is_ok());

        for bad in [
            Engine4State {
                expected_total_fee_btc_per_block: -0.5,
                ..base
            },
            Engine4State {
                expected_total_fee_btc_per_block: f64::NAN,
                ..base
            },
            Engine4State {
                expected_inscription_fee_btc_per_block: -0.5,
                ..base
            },
            Engine4State {
                expected_inscription_fee_btc_per_block: f64::NAN,
                ..base
            },
        ] {
            assert!(matches!(
                bad.validate(&cfg),
                Err(SimulationError::InvalidFeeMarketState { .. })
            ));
        }
        Ok(())
    }

    #[test]
    fn rejects_independent_arrival_mean_overflows() -> Result<(), SimulationError> {
        let cfg = sample_fee_config();

        let mon_overflow = Engine4FeeThermostatConfig {
            base_monetary_arrival_tx_per_sec: 1.0e308,
            base_inscription_arrival_tx_per_sec: 0.0,
            ..cfg
        };
        let mut mon_state = Engine4State::from_config(&mon_overflow, false)?;
        assert!(matches!(
            advance_engine4_step(
                &mon_overflow,
                &mut mon_state,
                1,
                false,
                0.5,
                0.0,
                10.0,
                &mut fee_rng(0),
            ),
            Err(SimulationError::NonFiniteArithmetic {
                stage: StageId::Stage2Engine4Fees,
                ..
            })
        ));

        let ins_overflow = Engine4FeeThermostatConfig {
            base_monetary_arrival_tx_per_sec: 0.0,
            base_inscription_arrival_tx_per_sec: 1.0e308,
            ..cfg
        };
        let mut ins_state = Engine4State::from_config(&ins_overflow, false)?;
        assert!(matches!(
            advance_engine4_step(
                &ins_overflow,
                &mut ins_state,
                1,
                false,
                0.5,
                0.0,
                10.0,
                &mut fee_rng(1),
            ),
            Err(SimulationError::NonFiniteArithmetic {
                stage: StageId::Stage2Engine4Fees,
                ..
            })
        ));
        Ok(())
    }

    #[test]
    fn validates_every_engine4_config_clause_and_exact_boundary() -> Result<(), SimulationError> {
        let cfg = sample_fee_config();

        let valid_boundaries = [
            Engine4FeeThermostatConfig {
                reserved_header_coinbase_wu: 0,
                effective_block_weight_wu: cfg.block_weight_limit_wu,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                mempool_eviction_limit_wu: cfg.block_weight_limit_wu,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                monetary_tx_weight_wu: 1,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                monetary_tx_weight_wu: cfg.effective_block_weight_wu,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                inscription_tx_weight_wu: 1,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                inscription_tx_weight_wu: cfg.effective_block_weight_wu,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                initial_clearing_fee_sat_per_vb: cfg.min_relay_fee_sat_per_vb,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                initial_monetary_backlog_wu: 0.0,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                initial_inscription_backlog_wu: 0.0,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                initial_expected_total_fee_btc_per_block: 0.0,
                initial_expected_inscription_fee_btc_per_block: 0.0,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                initial_expected_inscription_fee_btc_per_block: cfg
                    .initial_expected_total_fee_btc_per_block,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                monetary_priority_fee_premium: 0.0,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                fee_ema_smoothing_alpha: 1.0,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                base_monetary_arrival_tx_per_sec: 0.0,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                base_inscription_arrival_tx_per_sec: 0.0,
                ..cfg
            },
        ];
        for ok_cfg in valid_boundaries {
            assert!(Engine4State::from_config(&ok_cfg, false).is_ok());
        }

        let invalid_single_clauses = [
            Engine4FeeThermostatConfig {
                reserved_header_coinbase_wu: cfg.block_weight_limit_wu,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                reserved_header_coinbase_wu: cfg.block_weight_limit_wu + 1,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                effective_block_weight_wu: 0,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                effective_block_weight_wu: cfg.effective_block_weight_wu - 1,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                mempool_eviction_limit_wu: cfg.block_weight_limit_wu - 1,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                monetary_tx_weight_wu: 0,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                monetary_tx_weight_wu: cfg.effective_block_weight_wu + 1,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                monetary_tx_weight_wu: cfg.effective_block_weight_wu + 100,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                inscription_tx_weight_wu: 0,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                inscription_tx_weight_wu: cfg.effective_block_weight_wu + 1,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                inscription_tx_weight_wu: cfg.effective_block_weight_wu + 100,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                min_relay_fee_sat_per_vb: f64::NAN,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                min_relay_fee_sat_per_vb: f64::INFINITY,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                min_relay_fee_sat_per_vb: 0.0,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                min_relay_fee_sat_per_vb: -1.0,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                reference_fee_sat_per_vb: f64::NAN,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                reference_fee_sat_per_vb: f64::INFINITY,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                reference_fee_sat_per_vb: 0.0,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                reference_fee_sat_per_vb: -1.0,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                initial_clearing_fee_sat_per_vb: f64::NAN,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                initial_clearing_fee_sat_per_vb: f64::INFINITY,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                initial_clearing_fee_sat_per_vb: cfg.min_relay_fee_sat_per_vb - 0.5,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                initial_monetary_backlog_wu: f64::NAN,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                initial_monetary_backlog_wu: f64::INFINITY,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                initial_monetary_backlog_wu: -0.5,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                initial_inscription_backlog_wu: f64::NAN,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                initial_inscription_backlog_wu: f64::INFINITY,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                initial_inscription_backlog_wu: -0.5,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                initial_expected_total_fee_btc_per_block: f64::NAN,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                initial_expected_total_fee_btc_per_block: f64::INFINITY,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                initial_expected_total_fee_btc_per_block: -0.5,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                initial_expected_inscription_fee_btc_per_block: f64::NAN,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                initial_expected_inscription_fee_btc_per_block: f64::INFINITY,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                initial_expected_inscription_fee_btc_per_block: -0.5,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                initial_expected_inscription_fee_btc_per_block: cfg
                    .initial_expected_total_fee_btc_per_block
                    + 0.01,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                monetary_priority_fee_premium: f64::NAN,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                monetary_priority_fee_premium: f64::INFINITY,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                monetary_priority_fee_premium: -0.1,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                congestion_exponent_kappa: f64::NAN,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                congestion_exponent_kappa: f64::INFINITY,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                congestion_exponent_kappa: 0.0,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                congestion_exponent_kappa: -0.1,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                fee_ema_smoothing_alpha: f64::NAN,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                fee_ema_smoothing_alpha: f64::INFINITY,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                fee_ema_smoothing_alpha: 0.0,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                fee_ema_smoothing_alpha: -0.1,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                fee_ema_smoothing_alpha: 1.01,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                base_monetary_arrival_tx_per_sec: f64::NAN,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                base_monetary_arrival_tx_per_sec: f64::INFINITY,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                base_monetary_arrival_tx_per_sec: -0.1,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                base_inscription_arrival_tx_per_sec: f64::NAN,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                base_inscription_arrival_tx_per_sec: f64::INFINITY,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                base_inscription_arrival_tx_per_sec: -0.1,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                monetary_fee_elasticity: f64::NAN,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                monetary_fee_elasticity: f64::INFINITY,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                monetary_fee_elasticity: 0.0,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                monetary_fee_elasticity: -0.1,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                inscription_fee_elasticity: f64::NAN,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                inscription_fee_elasticity: f64::INFINITY,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                inscription_fee_elasticity: 0.0,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                inscription_fee_elasticity: -0.1,
                ..cfg
            },
            Engine4FeeThermostatConfig {
                inscription_fee_elasticity: cfg.monetary_fee_elasticity,
                ..cfg
            },
        ];
        let valid_state = Engine4State::from_config(&cfg, false)?;
        for bad_cfg in invalid_single_clauses {
            assert!(matches!(
                valid_state.validate(&bad_cfg),
                Err(SimulationError::InvalidFeeMarketState { .. })
            ));
            assert!(matches!(
                Engine4State::from_config(&bad_cfg, false),
                Err(SimulationError::InvalidFeeMarketState { .. })
            ));
        }
        Ok(())
    }
}
