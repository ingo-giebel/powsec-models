//! Stage 1 — Engine 1 discrete difficulty adjustment, conditional exponential block arrival
//! splitting, zero-hashrate chain halt, and single-regime security metrics (`CONCEPT.md` §2.3,
//! §3.1 Table 2; `PSM-REQ-001`, `PSM-REQ-002`, `PSM-REQ-004`; Gate `M2.2`).
//!
//! All consensus schedule parameters load from [`Engine1DaaConfig`], and per-step work ceilings
//! (`max_blocks_per_step`, `max_step_rng_words`) are supplied explicitly by configuration with
//! zero hard-coded tuning constants.

use crate::rng::{RngStageId, SimulationError, StageId, StepStageRng};
use crate::scenario::Engine1DaaConfig;

/// Bitcoin protocol target-1 expected hashes ($2^{32}$, `CONCEPT.md` §2.3).
const HASHES_PER_UNIT_DIFFICULTY: f64 = 4_294_967_296.0;

/// SI metric conversion from hashes/s to exahashes/s ($10^{18}$, `CONCEPT.md` §2.3).
const HASHES_PER_EXAHASH: f64 = 1.0e18;

/// Authoritatively derives epoch equilibrium network hashrate
/// $H^{\text{eq}}_k = D_k \cdot 2^{32} / (\tau_0 \cdot 10^{18})$ in `EH/s` (`CONCEPT.md` §2.3).
///
/// # Errors
///
/// Returns [`SimulationError::InvalidDifficultyState`] if `difficulty < 1.0` or
/// `target_block_seconds <= 0.0` (or either is non-finite), or
/// [`SimulationError::NonFiniteArithmetic`] if the quotient overflows or underflows finite `f64`.
pub fn derive_equilibrium_hashrate_ehs(
    difficulty: f64,
    target_block_seconds: f64,
) -> Result<f64, SimulationError> {
    if !difficulty.is_finite() || difficulty < 1.0 {
        return Err(SimulationError::InvalidDifficultyState {
            detail: "consensus difficulty must be finite and at least 1.0",
        });
    }
    if !target_block_seconds.is_finite() || target_block_seconds <= 0.0 {
        return Err(SimulationError::InvalidDifficultyState {
            detail: "target_block_seconds must be finite and strictly positive",
        });
    }
    let numerator = difficulty * HASHES_PER_UNIT_DIFFICULTY;
    let denominator = target_block_seconds * HASHES_PER_EXAHASH;
    let eq_ehs = numerator / denominator;
    if !eq_ehs.is_finite() || eq_ehs <= 0.0 {
        return Err(SimulationError::NonFiniteArithmetic {
            stage: StageId::Stage1Engine1Daa,
            detail: "equilibrium hashrate derivation overflowed or underflowed finite f64",
        });
    }
    Ok(eq_ehs)
}

/// Markov state slice owned exclusively by Stage 1 (`CONCEPT.md` §2.1 Table 1, §2.3).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Engine1State {
    /// Zero-based difficulty retarget counter $k_t \in \mathbb{N}_0$ since path origin ($k_0 = 0$).
    pub epoch_index: u64,
    /// Current consensus difficulty $D_{k_t} \ge D_{\min}$.
    pub difficulty: f64,
    /// Difficulty-implied equilibrium network hashrate $H^{\text{eq}}_{k_t}$ (`EH/s`).
    pub equilibrium_hashrate_ehs: f64,
    /// Blocks mined so far within the current difficulty epoch ($0 \le b_t < N_{\text{epoch}}$).
    pub intra_epoch_blocks: u32,
    /// Elapsed wall-clock seconds $\tau_{\text{epoch},t} \ge 0$ in the current difficulty epoch.
    pub epoch_elapsed_seconds: f64,
}

impl Engine1State {
    /// Resets the path-zero Stage 1 consensus state $S_0$ from a validated [`Engine1DaaConfig`]
    /// (`CONCEPT.md` §2.1 Table 1).
    ///
    /// # Errors
    ///
    /// Returns [`SimulationError::InvalidDifficultyState`] or
    /// [`SimulationError::NonFiniteArithmetic`] if any configuration field violates consensus
    /// preconditions (including step-zero boundary consistency $b_0 = 0 \iff \tau_{\text{epoch},0} = 0$).
    pub fn from_config(config: &Engine1DaaConfig) -> Result<Self, SimulationError> {
        if (config.initial_intra_epoch_blocks == 0) != (config.initial_epoch_elapsed_seconds == 0.0)
        {
            return Err(SimulationError::InvalidDifficultyState {
                detail: "step-zero boundary requires initial_intra_epoch_blocks == 0 iff initial_epoch_elapsed_seconds == 0.0",
            });
        }
        let equilibrium_hashrate_ehs = derive_equilibrium_hashrate_ehs(
            config.initial_difficulty,
            config.target_block_seconds,
        )?;
        let state = Self {
            epoch_index: 0,
            difficulty: config.initial_difficulty,
            equilibrium_hashrate_ehs,
            intra_epoch_blocks: config.initial_intra_epoch_blocks,
            epoch_elapsed_seconds: config.initial_epoch_elapsed_seconds,
        };
        state.validate(config)?;
        Ok(state)
    }

    /// Validates that all Engine 1 state variables and schedule parameters satisfy runtime bounds.
    ///
    /// # Errors
    ///
    /// Returns [`SimulationError::InvalidDifficultyState`] if any difficulty, clamp, block counter,
    /// or elapsed-time bound is violated.
    pub fn validate(&self, config: &Engine1DaaConfig) -> Result<(), SimulationError> {
        validate_engine1_config(config)?;
        if !self.difficulty.is_finite() || self.difficulty < config.minimum_difficulty_floor {
            return Err(SimulationError::InvalidDifficultyState {
                detail: "state difficulty must be finite and >= minimum_difficulty_floor",
            });
        }
        if !self.equilibrium_hashrate_ehs.is_finite() || self.equilibrium_hashrate_ehs <= 0.0 {
            return Err(SimulationError::InvalidDifficultyState {
                detail: "state equilibrium_hashrate_ehs must be finite and strictly positive",
            });
        }
        if self.intra_epoch_blocks >= config.epoch_blocks {
            return Err(SimulationError::InvalidDifficultyState {
                detail: "intra_epoch_blocks must remain strictly less than epoch_blocks",
            });
        }
        if !self.epoch_elapsed_seconds.is_finite() || self.epoch_elapsed_seconds < 0.0 {
            return Err(SimulationError::InvalidDifficultyState {
                detail: "epoch_elapsed_seconds must be finite and non-negative",
            });
        }
        Ok(())
    }

    /// Evaluates Engine 1 security metrics at the current difficulty regime $D_{k}$ (`CONCEPT.md` §2.3).
    ///
    /// # Errors
    ///
    /// Returns [`SimulationError::InvalidActiveHashrate`] if `active_hashrate_ehs` or
    /// `idle_solvent_hashrate_ehs` is negative or non-finite, [`SimulationError::InvalidDifficultyState`]
    /// if `self` or `config` is invalid, or [`SimulationError::NonFiniteArithmetic`] on `f64` overflow.
    pub fn security_metrics(
        &self,
        config: &Engine1DaaConfig,
        active_hashrate_ehs: f64,
        idle_solvent_hashrate_ehs: f64,
    ) -> Result<Engine1SecurityMetrics, SimulationError> {
        self.validate(config)?;
        validate_hashrates(active_hashrate_ehs, idle_solvent_hashrate_ehs)?;

        if active_hashrate_ehs == 0.0 {
            return Ok(Engine1SecurityMetrics {
                chain_halted: true,
                active_to_equilibrium_ratio: 0.0,
                min_majority_attack_hashrate_ehs: 0.0,
                idle_solvent_hashrate_ehs,
                confirmation_latency_seconds: None,
                single_regime_expected_attack_hashes: None,
            });
        }

        let phi = active_hashrate_ehs / self.equilibrium_hashrate_ehs;
        let min_attack_ehs = (1.0 + config.attacker_margin_epsilon) * active_hashrate_ehs;
        let z_f = f64::from(config.confirmation_depth_blocks);
        let latency_sec = (z_f * config.target_block_seconds) / phi;
        let expected_hashes = (1.0 + config.attacker_margin_epsilon)
            * z_f
            * self.equilibrium_hashrate_ehs
            * HASHES_PER_EXAHASH
            * config.target_block_seconds;

        if !min_attack_ehs.is_finite()
            || !latency_sec.is_finite()
            || latency_sec <= 0.0
            || !expected_hashes.is_finite()
            || expected_hashes <= 0.0
        {
            return Err(SimulationError::NonFiniteArithmetic {
                stage: StageId::Stage1Engine1Daa,
                detail: "security metric evaluation overflowed or underflowed finite f64",
            });
        }

        Ok(Engine1SecurityMetrics {
            chain_halted: false,
            active_to_equilibrium_ratio: phi,
            min_majority_attack_hashrate_ehs: min_attack_ehs,
            idle_solvent_hashrate_ehs,
            confirmation_latency_seconds: Some(latency_sec),
            single_regime_expected_attack_hashes: Some(expected_hashes),
        })
    }

    fn advance_clock(&mut self, seconds: f64) -> Result<(), SimulationError> {
        self.epoch_elapsed_seconds += seconds;
        if !self.epoch_elapsed_seconds.is_finite() {
            return Err(SimulationError::NonFiniteArithmetic {
                stage: StageId::Stage1Engine1Daa,
                detail: "epoch_elapsed_seconds overflowed finite f64",
            });
        }
        Ok(())
    }

    // Called only on the working copy after the final block of an epoch.
    fn retarget(
        &mut self,
        config: &Engine1DaaConfig,
    ) -> Result<EpochRetargetEvent, SimulationError> {
        let realized_epoch_seconds = self.epoch_elapsed_seconds;
        let retarget_factor = if realized_epoch_seconds == 0.0 {
            // The open-closed uniform sampler admits U = 1 (a zero wait).
            config.max_upward_retarget_factor
        } else {
            let nominal = f64::from(config.epoch_blocks) * config.target_block_seconds;
            (nominal / realized_epoch_seconds).clamp(
                config.min_downward_retarget_factor,
                config.max_upward_retarget_factor,
            )
        };
        let new_difficulty =
            (self.difficulty * retarget_factor).max(config.minimum_difficulty_floor);
        if !new_difficulty.is_finite() {
            return Err(SimulationError::NonFiniteArithmetic {
                stage: StageId::Stage1Engine1Daa,
                detail: "post-retarget difficulty overflowed finite f64",
            });
        }
        let event = EpochRetargetEvent {
            completed_epoch_index: self.epoch_index,
            realized_epoch_seconds,
            previous_difficulty: self.difficulty,
            retarget_factor,
            new_difficulty,
        };
        self.epoch_index =
            self.epoch_index
                .checked_add(1)
                .ok_or(SimulationError::NonFiniteArithmetic {
                    stage: StageId::Stage1Engine1Daa,
                    detail: "epoch_index overflowed u64",
                })?;
        self.difficulty = new_difficulty;
        self.equilibrium_hashrate_ehs =
            derive_equilibrium_hashrate_ehs(new_difficulty, config.target_block_seconds)?;
        self.intra_epoch_blocks = 0;
        self.epoch_elapsed_seconds = 0.0;
        Ok(event)
    }
}

/// Record of one completed `epoch_blocks` difficulty retarget inside a step (`CONCEPT.md` §2.3).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct EpochRetargetEvent {
    /// Completed epoch counter $k$ prior to incrementing to $k + 1$.
    pub completed_epoch_index: u64,
    /// Realized wall-clock duration $\tau_{\text{realized},k}$ in seconds across the completed epoch.
    pub realized_epoch_seconds: f64,
    /// Pre-retarget consensus difficulty $D_k$.
    pub previous_difficulty: f64,
    /// Clamped multiplicative retarget factor in $[c_{\min}, c_{\max}]$.
    pub retarget_factor: f64,
    /// Post-retarget consensus difficulty $D_{k+1} = \max(D_{\min}, D_k \cdot \text{retarget\_factor})$.
    pub new_difficulty: f64,
}

/// Instantaneous throughput and single-regime confirmation security metrics (`CONCEPT.md` §2.3).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Engine1SecurityMetrics {
    /// True iff active network hashrate $H_t = 0$.
    pub chain_halted: bool,
    /// Ratio $\phi_t = H_t / H^{\text{eq}}_k$ (`0.0` when $H_t = 0$).
    pub active_to_equilibrium_ratio: f64,
    /// Instantaneous majority-attack throughput barrier $(1 + \varepsilon_{\text{att}}) H_t$ (`EH/s`).
    pub min_majority_attack_hashrate_ehs: f64,
    /// Idle solvent fleet capacity $H_{\text{idle},t}$ (`EH/s`).
    pub idle_solvent_hashrate_ehs: f64,
    /// Expected $z$-confirmation wall-clock latency $T_z(t) = z \tau_0 / \phi_t$ in seconds
    /// (`None` / JSON `null` when $H_t = 0$).
    pub confirmation_latency_seconds: Option<f64>,
    /// Single-regime expected attacker hashes $W_{\text{att}}(z) = (1 + \varepsilon_{\text{att}}) z H^{\text{eq}}_k \cdot 10^{18} \tau_0$
    /// (`None` when $H_t = 0$).
    pub single_regime_expected_attack_hashes: Option<f64>,
}

/// Per-step output emitted by Stage 1 (`Engine 1`) for downstream Stages 2–5 (`CONCEPT.md` §2.3).
#[derive(Debug, Clone, PartialEq)]
pub struct Engine1StepOutput {
    /// Total blocks $K_t$ mined during $[t, t + \Delta t_{\text{sec}})$.
    pub blocks_mined: u32,
    /// Ordered difficulty retarget transitions executed inside this step (`0`, `1`, or multiple).
    pub retargets: Vec<EpochRetargetEvent>,
    /// Post-Stage-1 security metrics evaluated at closing regime $D_{k_{t+\Delta t}}$ and $H_t$.
    pub security: Engine1SecurityMetrics,
    /// Cumulative 32-bit `ChaCha20Rng` words consumed on stream $K_{m,1,n}$.
    pub rng_words_consumed: u128,
}

/// Advances Stage 1 (`Engine 1`) across one step of duration `step_seconds` ($\Delta t_{\text{sec}} > 0$)
/// holding opening active network hashrate $H_t$ fixed (`CONCEPT.md` §2.3, §3.1 Table 2).
///
/// # Guarantees
///
/// - Consumes **zero** PRNG words when $H_t = 0$, setting $K_t = 0$, advancing
///   $\tau_{\text{epoch},t+\Delta t} = \tau_{\text{epoch},t} + \Delta t_{\text{sec}}$, and emitting
///   `chain_halted = true` with `confirmation_latency_seconds = None`.
/// - Supports zero, one, or multiple `epoch_blocks` retargets within a single step via exact
///   conditional exponential interarrival splitting ($\delta\tau = -\ln(U_{\text{blk}})/\lambda_{\text{blk}}(D_k)$),
///   enforcing consensus clamps $[c_{\min}, c_{\max}]$ and `minimum_difficulty_floor` ($D_{\min}$).
/// - Deterministic work-ceiling safety: aborts with [`SimulationError::StepBlockBudgetExceeded`] if
///   $K_t$ would exceed `max_blocks_per_step` and with [`SimulationError::StepRngWordBudgetExceeded`]
///   if 32-bit RNG word consumption would exceed `rng.max_step_rng_words()`.
///
/// # Caller requirements
///
/// Supply a validated scenario, positive finite step duration, finite non-negative fleet
/// rates in `EH/s`, and a fresh [`RngStageId::Stage1Engine1Daa`] stream for this `(path, step)`.
/// Set both budgets from the simulation configuration.
///
/// # Errors
///
/// Returns [`SimulationError::StageRngMismatch`], [`SimulationError::InvalidStepDurationSeconds`],
/// [`SimulationError::InvalidActiveHashrate`], [`SimulationError::InvalidDifficultyState`],
/// [`SimulationError::StepBlockBudgetExceeded`], [`SimulationError::StepRngWordBudgetExceeded`],
/// or [`SimulationError::NonFiniteArithmetic`].
///
/// # Cancellation and commit point
///
/// Atomic on `state`: all mutations occur on a local copy and commit to `*state` only when the
/// entire step succeeds (`Ok`). There are no cancellation points. RNG draws are not rolled
/// back on error; reconstruct the stream from its original seed and indices for replay.
///
/// # Non-guarantees
///
/// Models continuous epoch timespans across `epoch_blocks` arrivals without Bitcoin Core's
/// `N_epoch - 1` off-by-one timestamp convention or 32-bit compact `nBits` target quantization
/// (`CONCEPT.md` §2.3).
///
/// # Examples
///
/// ```
/// use powsec_core::engine1::{Engine1State, advance_engine1_step, derive_equilibrium_hashrate_ehs};
/// use powsec_core::rng::{RngStageId, StepStageRng};
/// use powsec_core::scenario::Engine1DaaConfig;
///
/// # fn main() -> Result<(), powsec_core::rng::SimulationError> {
/// let diff = 136_900_000_000_000.0;
/// let eq_ehs = derive_equilibrium_hashrate_ehs(diff, 600.0)?;
/// let cfg = Engine1DaaConfig {
///     target_block_seconds: 600.0,
///     epoch_blocks: 2016,
///     min_downward_retarget_factor: 0.25,
///     max_upward_retarget_factor: 4.0,
///     minimum_difficulty_floor: 1.0,
///     initial_difficulty: diff,
///     initial_equilibrium_hashrate_ehs: eq_ehs,
///     derived_initial_equilibrium_hashrate_ehs: eq_ehs,
///     equilibrium_hashrate_rel_tol: 1.0e-4,
///     initial_intra_epoch_blocks: 0,
///     initial_epoch_elapsed_seconds: 0.0,
///     block_subsidy_btc: 3.125,
///     confirmation_depth_blocks: 6,
///     attacker_margin_epsilon: 0.02,
/// };
/// let mut state = Engine1State::from_config(&cfg)?;
/// let mut rng = StepStageRng::new(&[0x11_u8; 32], 0, RngStageId::Stage1Engine1Daa, 0, 1_024);
/// let out = advance_engine1_step(&cfg, &mut state, eq_ehs, 170.0, 3_600.0, 1_000, &mut rng)?;
/// assert!(!out.security.chain_halted);
/// assert!(out.rng_words_consumed >= 2);
/// # Ok(())
/// # }
/// ```
pub fn advance_engine1_step(
    config: &Engine1DaaConfig,
    state: &mut Engine1State,
    opening_active_hashrate_ehs: f64,
    idle_solvent_hashrate_ehs: f64,
    step_seconds: f64,
    max_blocks_per_step: u32,
    rng: &mut StepStageRng,
) -> Result<Engine1StepOutput, SimulationError> {
    rng.ensure_stage(RngStageId::Stage1Engine1Daa)?;
    if !step_seconds.is_finite() || step_seconds <= 0.0 {
        return Err(SimulationError::InvalidStepDurationSeconds { step_seconds });
    }
    validate_hashrates(opening_active_hashrate_ehs, idle_solvent_hashrate_ehs)?;
    state.validate(config)?;

    let mut working = *state;
    let mut blocks_mined: u32 = 0;
    let mut retargets = Vec::new();

    let mut residual_seconds = step_seconds;
    if opening_active_hashrate_ehs == 0.0 {
        working.advance_clock(step_seconds)?;
        residual_seconds = 0.0;
    }
    while residual_seconds > 0.0 {
        let lambda_blk = (opening_active_hashrate_ehs / working.equilibrium_hashrate_ehs)
            / config.target_block_seconds;
        if !lambda_blk.is_finite() || lambda_blk <= 0.0 {
            return Err(SimulationError::NonFiniteArithmetic {
                stage: StageId::Stage1Engine1Daa,
                detail: "block arrival intensity lambda_blk is not finite and strictly positive",
            });
        }

        let delta_tau = rng.sample_exponential(lambda_blk)?;
        if delta_tau > residual_seconds {
            working.advance_clock(residual_seconds)?;
            break;
        }

        if blocks_mined >= max_blocks_per_step {
            return Err(SimulationError::StepBlockBudgetExceeded {
                path_index: rng.path_index(),
                step_index: rng.step_index(),
                max_blocks_per_step,
            });
        }

        residual_seconds -= delta_tau;
        working.advance_clock(delta_tau)?;
        blocks_mined += 1;
        working.intra_epoch_blocks += 1;

        if working.intra_epoch_blocks == config.epoch_blocks {
            retargets.push(working.retarget(config)?);
        }
    }

    let security = working.security_metrics(
        config,
        opening_active_hashrate_ehs,
        idle_solvent_hashrate_ehs,
    )?;
    *state = working;
    Ok(Engine1StepOutput {
        blocks_mined,
        retargets,
        security,
        rng_words_consumed: rng.words_consumed(),
    })
}

/// Advances Stage 1 using the continuous `v1` partial-adjustment DAA proxy (`CONCEPT.md` §§1,
/// 4.1 item 3) anchored at the opening difficulty's implied equilibrium hashrate
/// $H^{\text{eq}}(D_0) = D_0 \cdot 2^{32} / (\tau_0 \cdot 10^{18})$, while keeping the
/// `epoch_blocks` window clock and `Engine1State::validate` invariants intact. Used exclusively by
/// `powsec_core::ablation` when Engine 1 is ablated.
#[allow(clippy::too_many_arguments)]
pub(crate) fn advance_engine1_continuous_daa_proxy_step(
    config: &Engine1DaaConfig,
    state: &mut Engine1State,
    opening_active_hashrate_ehs: f64,
    idle_solvent_hashrate_ehs: f64,
    adjustment_rate_per_day: f64,
    min_difficulty_factor: f64,
    step_seconds: f64,
    max_blocks_per_step: u32,
    rng: &mut StepStageRng,
) -> Result<Engine1StepOutput, SimulationError> {
    advance_engine1_continuous_daa_proxy_step_with_anchor(
        config,
        state,
        opening_active_hashrate_ehs,
        idle_solvent_hashrate_ehs,
        None,
        adjustment_rate_per_day,
        min_difficulty_factor,
        step_seconds,
        max_blocks_per_step,
        rng,
    )
}

#[allow(clippy::too_many_arguments)]
fn advance_engine1_continuous_daa_proxy_step_with_anchor(
    config: &Engine1DaaConfig,
    state: &mut Engine1State,
    opening_active_hashrate_ehs: f64,
    idle_solvent_hashrate_ehs: f64,
    override_reference_hashrate_ehs: Option<f64>,
    adjustment_rate_per_day: f64,
    min_difficulty_factor: f64,
    step_seconds: f64,
    max_blocks_per_step: u32,
    rng: &mut StepStageRng,
) -> Result<Engine1StepOutput, SimulationError> {
    rng.ensure_stage(RngStageId::Stage1Engine1Daa)?;
    if !step_seconds.is_finite() || step_seconds <= 0.0 {
        return Err(SimulationError::InvalidStepDurationSeconds { step_seconds });
    }
    if let Some(anchor_ehs) = override_reference_hashrate_ehs
        && (!anchor_ehs.is_finite() || anchor_ehs <= 0.0)
    {
        return Err(SimulationError::InvalidActiveHashrate {
            hashrate_ehs: anchor_ehs,
        });
    }
    if !adjustment_rate_per_day.is_finite() || adjustment_rate_per_day < 0.0 {
        return Err(SimulationError::InvalidDifficultyState {
            detail: "continuous DAA adjustment_rate_per_day must be finite and non-negative",
        });
    }
    if !min_difficulty_factor.is_finite()
        || min_difficulty_factor <= 0.0
        || min_difficulty_factor > 1.0
    {
        return Err(SimulationError::InvalidDifficultyState {
            detail: "continuous DAA min_difficulty_factor must be finite in (0.0, 1.0]",
        });
    }
    validate_hashrates(opening_active_hashrate_ehs, idle_solvent_hashrate_ehs)?;
    state.validate(config)?;
    let reference_equilibrium_hashrate_ehs = match override_reference_hashrate_ehs {
        Some(anchor_ehs) => anchor_ehs,
        None => {
            derive_equilibrium_hashrate_ehs(config.initial_difficulty, config.target_block_seconds)?
        }
    };

    let mut working = *state;
    let opening_difficulty = working.difficulty;
    let mut blocks_mined: u32 = 0;
    let mut retargets = Vec::new();

    let mut residual_seconds = step_seconds;
    if opening_active_hashrate_ehs == 0.0 {
        working.advance_clock(step_seconds)?;
        let security = working.security_metrics(config, 0.0, idle_solvent_hashrate_ehs)?;
        *state = working;
        return Ok(Engine1StepOutput {
            blocks_mined: 0,
            retargets: Vec::new(),
            security,
            rng_words_consumed: rng.words_consumed(),
        });
    }
    let lambda_blk = (opening_active_hashrate_ehs / working.equilibrium_hashrate_ehs)
        / config.target_block_seconds;
    while residual_seconds > 0.0 {
        if !lambda_blk.is_finite() || lambda_blk <= 0.0 {
            return Err(SimulationError::NonFiniteArithmetic {
                stage: StageId::Stage1Engine1Daa,
                detail: "block arrival intensity lambda_blk is not finite and strictly positive",
            });
        }
        let delta_tau = rng.sample_exponential(lambda_blk)?;
        if delta_tau > residual_seconds {
            working.advance_clock(residual_seconds)?;
            break;
        }
        if blocks_mined >= max_blocks_per_step {
            return Err(SimulationError::StepBlockBudgetExceeded {
                path_index: rng.path_index(),
                step_index: rng.step_index(),
                max_blocks_per_step,
            });
        }
        residual_seconds -= delta_tau;
        working.advance_clock(delta_tau)?;
        blocks_mined += 1;
        working.intra_epoch_blocks += 1;

        if working.intra_epoch_blocks == config.epoch_blocks {
            let event = EpochRetargetEvent {
                completed_epoch_index: working.epoch_index,
                realized_epoch_seconds: working.epoch_elapsed_seconds,
                previous_difficulty: opening_difficulty,
                retarget_factor: 1.0,
                new_difficulty: opening_difficulty,
            };
            working.epoch_index =
                working
                    .epoch_index
                    .checked_add(1)
                    .ok_or(SimulationError::NonFiniteArithmetic {
                        stage: StageId::Stage1Engine1Daa,
                        detail: "epoch_index overflowed u64",
                    })?;
            working.intra_epoch_blocks = 0;
            working.epoch_elapsed_seconds = 0.0;
            // try_reserve already skips allocation when there is spare capacity.
            retargets
                .try_reserve(1)
                .map_err(|_| SimulationError::NonFiniteArithmetic {
                    stage: StageId::Stage1Engine1Daa,
                    detail: "failed to reserve continuous DAA retarget buffer",
                })?;
            retargets.push(event);
        }
    }

    let dt_days = step_seconds / (24.0 * 3_600.0);
    let d_target = config.initial_difficulty
        * (opening_active_hashrate_ehs / reference_equilibrium_hashrate_ehs);
    let alpha_daa = -libm::expm1(-adjustment_rate_per_day * dt_days);
    let d_floor =
        (min_difficulty_factor * config.initial_difficulty).max(config.minimum_difficulty_floor);
    let d_next = continuous_daa_difficulty(opening_difficulty, d_target, alpha_daa, d_floor)?;
    working.difficulty = d_next;
    working.equilibrium_hashrate_ehs =
        derive_equilibrium_hashrate_ehs(d_next, config.target_block_seconds)?;

    let security = working.security_metrics(
        config,
        opening_active_hashrate_ehs,
        idle_solvent_hashrate_ehs,
    )?;
    *state = working;
    Ok(Engine1StepOutput {
        blocks_mined,
        retargets,
        security,
        rng_words_consumed: rng.words_consumed(),
    })
}

fn continuous_daa_difficulty(
    opening_difficulty: f64,
    d_target: f64,
    alpha_daa: f64,
    d_floor: f64,
) -> Result<f64, SimulationError> {
    let d_next = (opening_difficulty + alpha_daa * (d_target - opening_difficulty)).max(d_floor);
    // max can mask a NaN intermediate by returning the finite floor.
    if !d_target.is_finite() || !alpha_daa.is_finite() || !d_next.is_finite() {
        return Err(SimulationError::NonFiniteArithmetic {
            stage: StageId::Stage1Engine1Daa,
            detail: "continuous DAA proxy update overflowed finite f64",
        });
    }
    Ok(d_next)
}

fn validate_hashrates(active: f64, idle: f64) -> Result<(), SimulationError> {
    for hashrate_ehs in [active, idle] {
        if !hashrate_ehs.is_finite() || hashrate_ehs < 0.0 {
            return Err(SimulationError::InvalidActiveHashrate { hashrate_ehs });
        }
    }
    Ok(())
}

fn validate_engine1_config(config: &Engine1DaaConfig) -> Result<(), SimulationError> {
    config
        .protocol_schedule()
        .validate()
        .map_err(|_| SimulationError::InvalidDifficultyState {
            detail: "invalid target interval, epoch length, or retarget clamps",
        })?;
    if !config.minimum_difficulty_floor.is_finite() || config.minimum_difficulty_floor < 1.0 {
        return Err(SimulationError::InvalidDifficultyState {
            detail: "minimum_difficulty_floor must be finite and >= 1.0",
        });
    }
    if !config.block_subsidy_btc.is_finite() || config.block_subsidy_btc < 0.0 {
        return Err(SimulationError::InvalidDifficultyState {
            detail: "block_subsidy_btc must be finite and non-negative",
        });
    }
    if config.confirmation_depth_blocks == 0 {
        return Err(SimulationError::InvalidDifficultyState {
            detail: "confirmation_depth_blocks must be >= 1",
        });
    }
    if !config.attacker_margin_epsilon.is_finite() || config.attacker_margin_epsilon <= 0.0 {
        return Err(SimulationError::InvalidDifficultyState {
            detail: "attacker_margin_epsilon must be finite and strictly positive",
        });
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    fn sample_daa_config() -> Engine1DaaConfig {
        let diff = 136_900_000_000_000.0;
        let eq = derive_equilibrium_hashrate_ehs(diff, 600.0).unwrap();
        Engine1DaaConfig {
            target_block_seconds: 600.0,
            epoch_blocks: 2016,
            min_downward_retarget_factor: 0.25,
            max_upward_retarget_factor: 4.0,
            minimum_difficulty_floor: 1.0,
            initial_difficulty: diff,
            initial_equilibrium_hashrate_ehs: eq,
            derived_initial_equilibrium_hashrate_ehs: eq,
            equilibrium_hashrate_rel_tol: 1.0e-4,
            initial_intra_epoch_blocks: 0,
            initial_epoch_elapsed_seconds: 0.0,
            block_subsidy_btc: 3.125,
            confirmation_depth_blocks: 6,
            attacker_margin_epsilon: 0.02,
        }
    }

    #[test]
    fn zero_hashrate_halts_chain_with_zero_rng_draws_and_null_latency() {
        let mut cfg = sample_daa_config();
        cfg.initial_intra_epoch_blocks = 120;
        cfg.initial_epoch_elapsed_seconds = 72_000.0;
        let mut state = Engine1State::from_config(&cfg).unwrap();
        let mut rng = StepStageRng::new(&[0x33_u8; 32], 0, RngStageId::Stage1Engine1Daa, 0, 64);

        let out =
            advance_engine1_step(&cfg, &mut state, 0.0, 1_150.0, 3_600.0, 100, &mut rng).unwrap();
        assert_eq!(out.blocks_mined, 0);
        assert!(out.retargets.is_empty());
        assert_eq!(out.rng_words_consumed, 0);
        assert_eq!(rng.words_consumed(), 0);
        assert!(out.security.chain_halted);
        assert_eq!(out.security.active_to_equilibrium_ratio, 0.0);
        assert_eq!(out.security.min_majority_attack_hashrate_ehs, 0.0);
        assert_eq!(out.security.idle_solvent_hashrate_ehs, 1_150.0);
        assert_eq!(out.security.confirmation_latency_seconds, None);
        assert_eq!(out.security.single_regime_expected_attack_hashes, None);
        assert_eq!(state.intra_epoch_blocks, 120);
        assert_eq!(state.epoch_elapsed_seconds, 75_600.0);
        assert_eq!(state.difficulty, cfg.initial_difficulty);
    }

    #[test]
    fn executes_multiple_retargets_upward_downward_clamps_and_difficulty_floor() {
        // Configure small 4-block epochs with minimum_difficulty_floor = 50.0 and initial_difficulty = 100.0.
        let diff = 100.0;
        let eq = derive_equilibrium_hashrate_ehs(diff, 600.0).unwrap();
        let cfg = Engine1DaaConfig {
            target_block_seconds: 600.0,
            epoch_blocks: 4,
            min_downward_retarget_factor: 0.25,
            max_upward_retarget_factor: 4.0,
            minimum_difficulty_floor: 50.0,
            initial_difficulty: diff,
            initial_equilibrium_hashrate_ehs: eq,
            derived_initial_equilibrium_hashrate_ehs: eq,
            equilibrium_hashrate_rel_tol: 1.0e-4,
            initial_intra_epoch_blocks: 3,
            initial_epoch_elapsed_seconds: 50_000.0, // very slow epoch -> downward clamp 0.25, floored at 50.0!
            block_subsidy_btc: 3.125,
            confirmation_depth_blocks: 6,
            attacker_margin_epsilon: 0.02,
        };
        let mut state = Engine1State::from_config(&cfg).unwrap();
        // Surge active hashrate to 40x equilibrium so multiple epochs complete inside one 14,400s step:
        // First retarget hits downward clamp 0.25 (100 * 0.25 = 25 -> clamped up to floor 50.0!),
        // dropping expected single-regime attack hashes proportionally by 50 / 100 = 0.5;
        // subsequent retarget inside the SAME step hits upward clamp 4.0 (50 * 4 = 200.0).
        let mut rng = StepStageRng::new(&[0x7A_u8; 32], 1, RngStageId::Stage1Engine1Daa, 2, 65_536);
        let mut replay = rng.clone();
        let out =
            advance_engine1_step(&cfg, &mut state, eq * 40.0, 0.0, 14_400.0, 10_000, &mut rng)
                .unwrap();
        assert!(
            out.retargets.len() >= 2,
            "expected >= 2 retargets in step, got {}",
            out.retargets.len()
        );
        let first = out.retargets[0];
        assert_eq!(first.completed_epoch_index, 0);
        assert_eq!(first.retarget_factor, 0.25);
        assert_eq!(first.new_difficulty, 50.0); // minimum_difficulty_floor enforced!

        let second = out.retargets[1];
        assert_eq!(second.completed_epoch_index, 1);
        assert_eq!(second.retarget_factor, 4.0); // upward clamp enforced!
        assert_eq!(second.new_difficulty, 200.0);
        assert_eq!(state.epoch_index, out.retargets.len() as u64);
        assert!(state.intra_epoch_blocks < cfg.epoch_blocks);

        // Replay the first two epochs: the second must use the new rate.
        let first_wait = replay
            .sample_exponential((eq * 40.0 / eq) / cfg.target_block_seconds)
            .unwrap();
        assert_eq!(
            first.realized_epoch_seconds,
            cfg.initial_epoch_elapsed_seconds + first_wait
        );
        let new_eq =
            derive_equilibrium_hashrate_ehs(first.new_difficulty, cfg.target_block_seconds)
                .unwrap();
        let mut second_duration = 0.0;
        for _ in 0..cfg.epoch_blocks {
            second_duration += replay
                .sample_exponential((eq * 40.0 / new_eq) / cfg.target_block_seconds)
                .unwrap();
        }
        assert_eq!(second.realized_epoch_seconds, second_duration);
        assert_eq!(
            out.security,
            state.security_metrics(&cfg, eq * 40.0, 0.0).unwrap()
        );
    }

    #[test]
    fn positive_hashrate_with_no_arrival_consumes_only_the_overshoot_draw() {
        let cfg = sample_daa_config();
        let mut state = Engine1State::from_config(&cfg).unwrap();
        let eq = state.equilibrium_hashrate_ehs;
        let mut rng = StepStageRng::new(&[1; 32], 0, RngStageId::Stage1Engine1Daa, 0, 2);
        let step = rng
            .clone()
            .sample_exponential(1.0 / cfg.target_block_seconds)
            .unwrap()
            / 2.0;
        let out = advance_engine1_step(&cfg, &mut state, eq, 0.0, step, 0, &mut rng).unwrap();
        assert!(out.retargets.is_empty());
        assert_eq!(out.blocks_mined, 0);
        assert_eq!(out.rng_words_consumed, 2);
        assert!(!out.security.chain_halted);
        assert_eq!(state.epoch_elapsed_seconds, step);
        assert_eq!(state.intra_epoch_blocks, 0);
    }

    #[test]
    fn one_retarget_at_exact_step_end_reduces_work_after_latency_dilation() {
        let mut cfg = sample_daa_config();
        cfg.initial_intra_epoch_blocks = cfg.epoch_blocks - 1;
        cfg.initial_epoch_elapsed_seconds = f64::from(cfg.epoch_blocks) * cfg.target_block_seconds
            / cfg.min_downward_retarget_factor;
        let mut state = Engine1State::from_config(&cfg).unwrap();
        let eq = state.equilibrium_hashrate_ehs;
        let active = eq * 0.25;
        let baseline = state.security_metrics(&cfg, eq, 0.0).unwrap();
        let curtailed = state.security_metrics(&cfg, active, eq - active).unwrap();
        assert_eq!(curtailed.active_to_equilibrium_ratio, 0.25);
        assert_eq!(
            curtailed.min_majority_attack_hashrate_ehs,
            (1.0 + cfg.attacker_margin_epsilon) * active
        );
        assert_eq!(curtailed.confirmation_latency_seconds, Some(14_400.0));
        assert_eq!(
            curtailed.single_regime_expected_attack_hashes,
            baseline.single_regime_expected_attack_hashes
        );

        let mut rng = StepStageRng::new(&[2; 32], 0, RngStageId::Stage1Engine1Daa, 0, 2);
        let step = rng
            .clone()
            .sample_exponential(0.25 / cfg.target_block_seconds)
            .unwrap();
        let out =
            advance_engine1_step(&cfg, &mut state, active, eq - active, step, 1, &mut rng).unwrap();
        assert_eq!(out.blocks_mined, 1);
        assert_eq!(out.retargets.len(), 1);
        assert_eq!(out.rng_words_consumed, 2);
        assert_eq!(state.epoch_index, 1);
        assert_eq!(state.epoch_elapsed_seconds, 0.0);
        assert_eq!(state.intra_epoch_blocks, 0);
        assert_eq!(state.equilibrium_hashrate_ehs, active);
        assert_eq!(out.security.confirmation_latency_seconds, Some(3_600.0));
        assert_eq!(
            out.security.single_regime_expected_attack_hashes.unwrap(),
            baseline.single_regime_expected_attack_hashes.unwrap() * 0.25
        );
    }

    #[test]
    fn zero_duration_epoch_uses_upper_clamp() {
        let cfg = sample_daa_config();
        let mut state = Engine1State::from_config(&cfg).unwrap();
        state.intra_epoch_blocks = cfg.epoch_blocks;
        let event = state.retarget(&cfg).unwrap();
        assert_eq!(event.retarget_factor, cfg.max_upward_retarget_factor);
        assert_eq!(
            state.difficulty,
            cfg.initial_difficulty * cfg.max_upward_retarget_factor
        );
    }

    #[test]
    fn enforces_step_block_budget_and_rng_word_budget_with_atomic_rollback() {
        let cfg = sample_daa_config();
        let eq = cfg.derived_initial_equilibrium_hashrate_ehs;
        let initial_state = Engine1State::from_config(&cfg).unwrap();

        // First run unconstrained on seed 0x99 to discover exact block arrival count > 3.
        let mut probe_state = initial_state;
        let mut probe_rng =
            StepStageRng::new(&[0x99_u8; 32], 4, RngStageId::Stage1Engine1Daa, 7, 4_096);
        let probe_out = advance_engine1_step(
            &cfg,
            &mut probe_state,
            eq * 5.0,
            0.0,
            3_600.0,
            1_000,
            &mut probe_rng,
        )
        .unwrap();
        assert!(
            probe_out.blocks_mined >= 4,
            "blocks={}",
            probe_out.blocks_mined
        );

        assert!(probe_out.retargets.is_empty());
        assert_eq!(
            probe_out.rng_words_consumed,
            2 * (u128::from(probe_out.blocks_mined) + 1)
        );

        // Exact boundary max_blocks_per_step == probe_out.blocks_mined MUST succeed.
        let mut exact_state = initial_state;
        let mut exact_rng =
            StepStageRng::new(&[0x99_u8; 32], 4, RngStageId::Stage1Engine1Daa, 7, 4_096);
        let exact_out = advance_engine1_step(
            &cfg,
            &mut exact_state,
            eq * 5.0,
            0.0,
            3_600.0,
            probe_out.blocks_mined,
            &mut exact_rng,
        )
        .unwrap();
        assert_eq!(exact_out.blocks_mined, probe_out.blocks_mined);
        assert_eq!(exact_state, probe_state);

        // Ceiling probe_out.blocks_mined - 1 MUST fail deterministically and leave state untouched!
        let mut capped_state = initial_state;
        let mut capped_rng =
            StepStageRng::new(&[0x99_u8; 32], 4, RngStageId::Stage1Engine1Daa, 7, 4_096);
        let err = advance_engine1_step(
            &cfg,
            &mut capped_state,
            eq * 5.0,
            0.0,
            3_600.0,
            probe_out.blocks_mined - 1,
            &mut capped_rng,
        )
        .unwrap_err();
        assert_eq!(
            err,
            SimulationError::StepBlockBudgetExceeded {
                path_index: 4,
                step_index: 7,
                max_blocks_per_step: probe_out.blocks_mined - 1,
            }
        );
        assert_eq!(
            capped_state, initial_state,
            "state must roll back atomically"
        );

        // Tight RNG word ceiling (2 words = 1 exponential draw, while step needs > 1 draw) MUST fail
        // with StepRngWordBudgetExceeded and roll back state!
        let mut word_capped_state = initial_state;
        let mut word_capped_rng =
            StepStageRng::new(&[0x99_u8; 32], 4, RngStageId::Stage1Engine1Daa, 7, 2);
        let word_err = advance_engine1_step(
            &cfg,
            &mut word_capped_state,
            eq * 5.0,
            0.0,
            3_600.0,
            1_000,
            &mut word_capped_rng,
        )
        .unwrap_err();
        assert_eq!(
            word_err,
            SimulationError::StepRngWordBudgetExceeded {
                path_index: 4,
                stage: StageId::Stage1Engine1Daa,
                step_index: 7,
                words_consumed: 4,
                max_step_rng_words: 2,
            }
        );
        assert_eq!(word_capped_rng.words_consumed(), 2);
        assert_eq!(word_capped_state, initial_state);
    }

    #[test]
    fn rejects_invalid_stage_rng_and_preconditions() {
        let cfg = sample_daa_config();
        let mut state = Engine1State::from_config(&cfg).unwrap();
        let mut wrong_stage_rng =
            StepStageRng::new(&[0x01_u8; 32], 0, RngStageId::Stage2Engine4Fees, 0, 64);
        assert!(matches!(
            advance_engine1_step(
                &cfg,
                &mut state,
                100.0,
                0.0,
                600.0,
                10,
                &mut wrong_stage_rng
            ),
            Err(SimulationError::StageRngMismatch { .. })
        ));

        let mut rng = StepStageRng::new(&[0x01_u8; 32], 0, RngStageId::Stage1Engine1Daa, 0, 64);
        assert!(matches!(
            advance_engine1_step(&cfg, &mut state, 100.0, 0.0, 0.0, 10, &mut rng),
            Err(SimulationError::InvalidStepDurationSeconds { .. })
        ));
        assert!(matches!(
            advance_engine1_step(&cfg, &mut state, -1.0, 0.0, 600.0, 10, &mut rng),
            Err(SimulationError::InvalidActiveHashrate { .. })
        ));
        assert!(matches!(
            advance_engine1_step(&cfg, &mut state, 100.0, f64::NAN, 600.0, 10, &mut rng),
            Err(SimulationError::InvalidActiveHashrate { .. })
        ));

        let mut bad_boundary = cfg;
        bad_boundary.initial_intra_epoch_blocks = 0;
        bad_boundary.initial_epoch_elapsed_seconds = 10.0;
        assert!(matches!(
            Engine1State::from_config(&bad_boundary),
            Err(SimulationError::InvalidDifficultyState { .. })
        ));
        assert!(matches!(
            derive_equilibrium_hashrate_ehs(0.5, 600.0),
            Err(SimulationError::InvalidDifficultyState { .. })
        ));
    }

    #[test]
    fn rejects_invalid_schedule_state_and_metric_inputs() {
        let cfg = sample_daa_config();
        let state = Engine1State::from_config(&cfg).unwrap();
        for bad in [
            Engine1DaaConfig {
                epoch_blocks: 0,
                ..cfg
            },
            Engine1DaaConfig {
                target_block_seconds: f64::NAN,
                ..cfg
            },
            Engine1DaaConfig {
                min_downward_retarget_factor: 0.0,
                ..cfg
            },
            Engine1DaaConfig {
                max_upward_retarget_factor: 0.5,
                ..cfg
            },
            Engine1DaaConfig {
                minimum_difficulty_floor: 0.5,
                ..cfg
            },
            Engine1DaaConfig {
                block_subsidy_btc: -1.0,
                ..cfg
            },
            Engine1DaaConfig {
                confirmation_depth_blocks: 0,
                ..cfg
            },
            Engine1DaaConfig {
                attacker_margin_epsilon: 0.0,
                ..cfg
            },
        ] {
            assert!(matches!(
                state.validate(&bad),
                Err(SimulationError::InvalidDifficultyState { .. })
            ));
        }
        for bad in [
            Engine1State {
                difficulty: 0.0,
                ..state
            },
            Engine1State {
                equilibrium_hashrate_ehs: f64::INFINITY,
                ..state
            },
            Engine1State {
                intra_epoch_blocks: cfg.epoch_blocks,
                ..state
            },
            Engine1State {
                epoch_elapsed_seconds: -1.0,
                ..state
            },
        ] {
            assert!(matches!(
                bad.validate(&cfg),
                Err(SimulationError::InvalidDifficultyState { .. })
            ));
        }
        assert!(matches!(
            state.security_metrics(&cfg, 0.0, -1.0),
            Err(SimulationError::InvalidActiveHashrate { .. })
        ));
        assert!(matches!(
            derive_equilibrium_hashrate_ehs(1.0, 0.0),
            Err(SimulationError::InvalidDifficultyState { .. })
        ));
        assert!(matches!(
            derive_equilibrium_hashrate_ehs(f64::MAX, 1.0),
            Err(SimulationError::NonFiniteArithmetic { .. })
        ));
        assert!(matches!(
            state.security_metrics(&cfg, f64::MAX, 0.0),
            Err(SimulationError::NonFiniteArithmetic { .. })
        ));
    }

    #[test]
    fn arithmetic_failures_do_not_commit_partial_state() {
        let cfg = sample_daa_config();
        let mut state = Engine1State::from_config(&cfg).unwrap();
        let mut rng = StepStageRng::new(&[5; 32], 0, RngStageId::Stage1Engine1Daa, 0, 2);
        state.epoch_elapsed_seconds = f64::MAX;
        let original = state;
        assert!(matches!(
            advance_engine1_step(&cfg, &mut state, 0.0, 0.0, f64::MAX, 1, &mut rng),
            Err(SimulationError::NonFiniteArithmetic { .. })
        ));
        assert_eq!(state, original);
        assert!(matches!(
            advance_engine1_step(&cfg, &mut state, f64::from_bits(1), 0.0, 1.0, 1, &mut rng),
            Err(SimulationError::NonFiniteArithmetic { .. })
        ));
        assert_eq!(rng.words_consumed(), 0);
        assert_eq!(state, original);

        state.epoch_index = u64::MAX;
        state.intra_epoch_blocks = cfg.epoch_blocks - 1;
        state.epoch_elapsed_seconds = cfg.target_block_seconds;
        let original = state;
        let step = rng
            .clone()
            .sample_exponential(1.0 / cfg.target_block_seconds)
            .unwrap();
        assert!(matches!(
            advance_engine1_step(
                &cfg,
                &mut state,
                original.equilibrium_hashrate_ehs,
                0.0,
                step,
                1,
                &mut rng
            ),
            Err(SimulationError::NonFiniteArithmetic { .. })
        ));
        assert_eq!(rng.words_consumed(), 2);
        assert_eq!(state, original);
    }

    #[test]
    fn enforces_exact_difficulty_subsidy_and_retarget_boundaries() {
        // Difficulty lower bound at exact 1.0 succeeds, just below 1.0 fails.
        let eq_at_one = derive_equilibrium_hashrate_ehs(1.0, 600.0).unwrap();
        assert!(eq_at_one > 0.0 && eq_at_one.is_finite());
        assert!(matches!(
            derive_equilibrium_hashrate_ehs(0.999_999, 600.0),
            Err(SimulationError::InvalidDifficultyState { .. })
        ));

        // State difficulty at exact minimum_difficulty_floor succeeds, just below fails.
        let mut cfg = sample_daa_config();
        cfg.minimum_difficulty_floor = 50.0;
        cfg.initial_difficulty = 50.0;
        let eq_50 = derive_equilibrium_hashrate_ehs(50.0, 600.0).unwrap();
        cfg.initial_equilibrium_hashrate_ehs = eq_50;
        cfg.derived_initial_equilibrium_hashrate_ehs = eq_50;
        let mut state = Engine1State::from_config(&cfg).unwrap();
        assert!(state.validate(&cfg).is_ok());
        state.difficulty = 49.999;
        assert!(matches!(
            state.validate(&cfg),
            Err(SimulationError::InvalidDifficultyState { .. })
        ));

        // Zero block subsidy (post-halving terminal epoch) is valid; negative fails.
        cfg.block_subsidy_btc = 0.0;
        state.difficulty = 50.0;
        assert!(state.validate(&cfg).is_ok());
        cfg.block_subsidy_btc = -1.0e-9;
        assert!(matches!(
            state.validate(&cfg),
            Err(SimulationError::InvalidDifficultyState { .. })
        ));

        // Non-clamped retarget factor verifies nominal = epoch_blocks * target_block_seconds.
        let mut unclamped_cfg = sample_daa_config();
        unclamped_cfg.epoch_blocks = 10;
        unclamped_cfg.target_block_seconds = 600.0;
        let mut unclamped_state = Engine1State::from_config(&unclamped_cfg).unwrap();
        unclamped_state.intra_epoch_blocks = 10;
        unclamped_state.epoch_elapsed_seconds = 3_000.0;
        let event = unclamped_state.retarget(&unclamped_cfg).unwrap();
        assert_eq!(event.retarget_factor, 2.0);
        assert_eq!(event.new_difficulty, unclamped_cfg.initial_difficulty * 2.0);
    }

    #[test]
    fn verifies_exact_expected_attack_hashes_and_independent_nonfinite_guards() {
        let mut cfg = sample_daa_config();
        cfg.attacker_margin_epsilon = 0.05;
        cfg.confirmation_depth_blocks = 6;
        cfg.target_block_seconds = 600.0;
        let state = Engine1State::from_config(&cfg).unwrap();
        let eq = state.equilibrium_hashrate_ehs;
        let metrics = state.security_metrics(&cfg, eq, 0.0).unwrap();
        let expected = (1.0 + 0.05) * 6.0 * eq * HASHES_PER_EXAHASH * 600.0;
        assert_eq!(metrics.single_regime_expected_attack_hashes, Some(expected));

        // 1. Only !min_attack_ehs.is_finite() triggers.
        let mut cfg1 = cfg;
        cfg1.target_block_seconds = 1.0e-285;
        cfg1.attacker_margin_epsilon = 1.0;
        cfg1.confirmation_depth_blocks = 6;
        let state1 = Engine1State {
            epoch_index: 0,
            difficulty: 1.0,
            equilibrium_hashrate_ehs: 1.0e280,
            intra_epoch_blocks: 0,
            epoch_elapsed_seconds: 0.0,
        };
        assert!(matches!(
            state1.security_metrics(&cfg1, 1.0e308, 0.0),
            Err(SimulationError::NonFiniteArithmetic { .. })
        ));

        // 2. Only !latency_sec.is_finite() triggers.
        let state2 = Engine1State {
            epoch_index: 0,
            difficulty: 1.0,
            equilibrium_hashrate_ehs: 1.0e5,
            intra_epoch_blocks: 0,
            epoch_elapsed_seconds: 0.0,
        };
        assert!(matches!(
            state2.security_metrics(&cfg, 1.0e-300, 0.0),
            Err(SimulationError::NonFiniteArithmetic { .. })
        ));

        // 3. Only latency_sec <= 0.0 triggers (underflow to 0.0).
        let mut cfg3 = cfg;
        cfg3.target_block_seconds = 1.0e-50;
        cfg3.confirmation_depth_blocks = 1;
        let state3 = Engine1State {
            epoch_index: 0,
            difficulty: 1.0,
            equilibrium_hashrate_ehs: 1.0,
            intra_epoch_blocks: 0,
            epoch_elapsed_seconds: 0.0,
        };
        assert!(matches!(
            state3.security_metrics(&cfg3, 1.0e300, 0.0),
            Err(SimulationError::NonFiniteArithmetic { .. })
        ));

        // 4. Only !expected_hashes.is_finite() triggers.
        let state4 = Engine1State {
            epoch_index: 0,
            difficulty: 1.0,
            equilibrium_hashrate_ehs: 1.0e300,
            intra_epoch_blocks: 0,
            epoch_elapsed_seconds: 0.0,
        };
        assert!(matches!(
            state4.security_metrics(&cfg, 1.0e300, 0.0),
            Err(SimulationError::NonFiniteArithmetic { .. })
        ));

        // 5. Only expected_hashes <= 0.0 triggers (underflow to 0.0).
        let mut cfg5 = cfg;
        cfg5.target_block_seconds = 1.0e-50;
        cfg5.confirmation_depth_blocks = 1;
        let state5 = Engine1State {
            epoch_index: 0,
            difficulty: 1.0,
            equilibrium_hashrate_ehs: f64::MIN_POSITIVE,
            intra_epoch_blocks: 0,
            epoch_elapsed_seconds: 0.0,
        };
        assert!(matches!(
            state5.security_metrics(&cfg5, f64::MIN_POSITIVE, 0.0),
            Err(SimulationError::NonFiniteArithmetic { .. })
        ));
    }

    #[test]
    fn continuous_daa_proxy_validates_each_input_before_a_chain_halt() {
        let cfg = sample_daa_config();
        let opening = Engine1State::from_config(&cfg).unwrap();
        let run = |seconds, fleet, rate, floor| {
            let mut state = opening;
            let mut rng = StepStageRng::new(&[2; 32], 0, RngStageId::Stage1Engine1Daa, 0, 2);
            let result = advance_engine1_continuous_daa_proxy_step_with_anchor(
                &cfg,
                &mut state,
                0.0,
                0.0,
                Some(fleet),
                rate,
                floor,
                seconds,
                1,
                &mut rng,
            );
            assert_eq!(rng.words_consumed(), 0);
            if result.is_err() {
                assert_eq!(state, opening);
            }
            result
        };
        for bad in [f64::NAN, f64::INFINITY, f64::NEG_INFINITY, -1.0, 0.0] {
            assert!(matches!(
                run(bad, 1.0, 0.25, 0.5),
                Err(SimulationError::InvalidStepDurationSeconds { step_seconds })
                    if step_seconds.to_bits() == bad.to_bits()
            ));
            assert!(matches!(
                run(1.0, bad, 0.25, 0.5),
                Err(SimulationError::InvalidActiveHashrate { hashrate_ehs })
                    if hashrate_ehs.to_bits() == bad.to_bits()
            ));
        }
        for rate in [f64::NAN, f64::INFINITY, f64::NEG_INFINITY, -1.0] {
            assert!(matches!(
                run(1.0, 1.0, rate, 0.5),
                Err(SimulationError::InvalidDifficultyState { .. })
            ));
        }
        for floor in [
            f64::NAN,
            f64::INFINITY,
            f64::NEG_INFINITY,
            -1.0,
            0.0,
            1.0_f64.next_up(),
        ] {
            assert!(matches!(
                run(1.0, 1.0, 0.25, floor),
                Err(SimulationError::InvalidDifficultyState { .. })
            ));
        }
        assert!(run(1.0, 1.0, 0.0, 1.0).unwrap().security.chain_halted);
    }

    #[test]
    fn continuous_daa_proxy_counts_an_arrival_at_step_end_without_an_overshoot_draw() {
        let mut cfg = sample_daa_config();
        cfg.initial_intra_epoch_blocks = cfg.epoch_blocks - 1;
        cfg.initial_epoch_elapsed_seconds = 1.0;
        let mut state = Engine1State::from_config(&cfg).unwrap();
        let eq = state.equilibrium_hashrate_ehs;
        let mut rng = StepStageRng::new(&[2; 32], 0, RngStageId::Stage1Engine1Daa, 0, 2);
        let step = rng
            .clone()
            .sample_exponential(1.0 / cfg.target_block_seconds)
            .unwrap();
        let out = advance_engine1_continuous_daa_proxy_step(
            &cfg, &mut state, eq, 0.0, 0.0, 1.0, step, 1, &mut rng,
        )
        .unwrap();
        assert_eq!(out.blocks_mined, 1);
        assert_eq!(out.rng_words_consumed, 2);
        assert_eq!(out.retargets.len(), 1);
        assert_eq!(out.retargets[0].realized_epoch_seconds, 1.0 + step);
        assert_eq!(state.epoch_index, 1);
        assert_eq!(state.epoch_elapsed_seconds, 0.0);
        assert_eq!(state.difficulty, cfg.initial_difficulty);
    }

    #[test]
    fn continuous_daa_proxy_rejects_underflow_and_overflow_before_sampling() {
        let cfg = sample_daa_config();
        let mut state = Engine1State::from_config(&cfg).unwrap();
        let eq = state.equilibrium_hashrate_ehs;
        for (active, equilibrium) in [(f64::from_bits(1), eq), (eq, f64::MIN_POSITIVE)] {
            state.equilibrium_hashrate_ehs = equilibrium;
            let opening = state;
            let mut rng = StepStageRng::new(&[2; 32], 0, RngStageId::Stage1Engine1Daa, 0, 2);
            assert!(matches!(
                advance_engine1_continuous_daa_proxy_step(
                    &cfg, &mut state, active, 0.0, 0.25, 0.5, 1.0, 1, &mut rng,
                ),
                Err(SimulationError::NonFiniteArithmetic {
                    stage: StageId::Stage1Engine1Daa,
                    detail: "block arrival intensity lambda_blk is not finite and strictly positive",
                })
            ));
            assert_eq!(rng.words_consumed(), 0);
            assert_eq!(state, opening);
        }
    }

    #[test]
    fn continuous_daa_proxy_rejects_nonfinite_target_weight_and_result_independently() {
        for (target, alpha, floor) in [
            (f64::INFINITY, 0.0, 1.0),
            (2.0, f64::NAN, 1.0),
            (2.0, 0.5, f64::INFINITY),
        ] {
            assert!(matches!(
                continuous_daa_difficulty(1.0, target, alpha, floor),
                Err(SimulationError::NonFiniteArithmetic {
                    stage: StageId::Stage1Engine1Daa,
                    ..
                })
            ));
        }
    }

    #[test]
    fn continuous_daa_proxy_preserves_state_bitwise_during_zero_hashrate_halt_and_restarts() {
        let mut cfg = sample_daa_config();
        // Set floor well below initial_difficulty / 4 so any spurious decay would be visible.
        cfg.minimum_difficulty_floor = cfg.initial_difficulty * 0.05;
        let initial_state = Engine1State::from_config(&cfg).unwrap();
        let mut state = initial_state;
        let eq = state.equilibrium_hashrate_ehs;
        let rate_ln2 = libm::log(2.0);
        let min_factor = 0.25;
        let one_day = 24.0 * 3_600.0;

        // Repeated full-day total shutdowns must advance only the clock and preserve
        // difficulty, equilibrium hashrate, epoch index, and intra-epoch block count bitwise.
        for step in 0..3_u64 {
            let mut rng =
                StepStageRng::new(&[0x11_u8; 32], 0, RngStageId::Stage1Engine1Daa, step, 1_024);
            let out = advance_engine1_continuous_daa_proxy_step(
                &cfg, &mut state, 0.0, eq, rate_ln2, min_factor, one_day, 10_000, &mut rng,
            )
            .unwrap();
            assert_eq!(out.blocks_mined, 0);
            assert!(out.retargets.is_empty());
            assert_eq!(out.rng_words_consumed, 0);
            assert!(out.security.chain_halted);
            assert_eq!(
                state.difficulty.to_bits(),
                initial_state.difficulty.to_bits()
            );
            assert_eq!(
                state.equilibrium_hashrate_ehs.to_bits(),
                initial_state.equilibrium_hashrate_ehs.to_bits()
            );
            assert_eq!(state.epoch_index, initial_state.epoch_index);
            assert_eq!(state.intra_epoch_blocks, initial_state.intra_epoch_blocks);
            assert_eq!(
                state.epoch_elapsed_seconds,
                initial_state.epoch_elapsed_seconds + (step + 1) as f64 * one_day
            );
        }

        // Restart with positive hashrate H = 0.5 * eq for 1 day and rate ln(2)/day:
        // alpha = 1 - exp(-ln(2)) = 0.5, D_target = 0.5 * D_0, D_next = 0.75 * D_0
        // computed strictly from the preserved opening difficulty D_0.
        let mut rng_restart =
            StepStageRng::new(&[0x11_u8; 32], 0, RngStageId::Stage1Engine1Daa, 3, 100_000);
        let out_restart = advance_engine1_continuous_daa_proxy_step(
            &cfg,
            &mut state,
            0.5 * eq,
            0.5 * eq,
            rate_ln2,
            min_factor,
            one_day,
            10_000,
            &mut rng_restart,
        )
        .unwrap();
        assert!(!out_restart.security.chain_halted);
        assert!(out_restart.blocks_mined > 0);
        let alpha = -libm::expm1(-rate_ln2);
        let expected_d = initial_state.difficulty
            + alpha * (0.5 * cfg.initial_difficulty - initial_state.difficulty);
        assert_eq!(state.difficulty.to_bits(), expected_d.to_bits());
        assert_eq!(
            state.equilibrium_hashrate_ehs.to_bits(),
            derive_equilibrium_hashrate_ehs(expected_d, cfg.target_block_seconds)
                .unwrap()
                .to_bits()
        );
    }

    #[test]
    fn continuous_daa_proxy_positive_hash_enforces_floor_partial_window_and_multi_epoch() {
        let mut cfg = sample_daa_config();
        cfg.epoch_blocks = 10;
        cfg.minimum_difficulty_floor = cfg.initial_difficulty * 0.1;
        let mut state = Engine1State::from_config(&cfg).unwrap();
        let eq = state.equilibrium_hashrate_ehs;

        // Positive tiny hashrate with fast adjustment hits min_difficulty_factor * initial_difficulty.
        let mut rng_floor =
            StepStageRng::new(&[0x22_u8; 32], 0, RngStageId::Stage1Engine1Daa, 0, 100_000);
        let half_day = 12.0 * 3_600.0;
        let out_floor = advance_engine1_continuous_daa_proxy_step(
            &cfg,
            &mut state,
            0.01 * eq,
            0.0,
            50.0,
            0.25,
            half_day,
            10_000,
            &mut rng_floor,
        )
        .unwrap();
        assert!(!out_floor.security.chain_halted);
        assert_eq!(
            state.difficulty.to_bits(),
            (0.25 * cfg.initial_difficulty).to_bits()
        );

        // Partial window with strong positive hashrate crosses multiple short epochs.
        let mut state_multi = Engine1State::from_config(&cfg).unwrap();
        let mut rng_multi =
            StepStageRng::new(&[0x33_u8; 32], 0, RngStageId::Stage1Engine1Daa, 0, 100_000);
        let out_multi = advance_engine1_continuous_daa_proxy_step(
            &cfg,
            &mut state_multi,
            eq * 4.0,
            0.0,
            0.25,
            0.25,
            10.0 * 3_600.0,
            10_000,
            &mut rng_multi,
        )
        .unwrap();
        assert!(out_multi.blocks_mined >= 2 * cfg.epoch_blocks);
        assert!(out_multi.retargets.len() >= 2);
        assert!(state_multi.epoch_index >= 2);
        assert_eq!(
            state_multi.intra_epoch_blocks,
            out_multi.blocks_mined % cfg.epoch_blocks
        );
        let alpha = -libm::expm1(-0.25 * (10.0 / 24.0));
        let expected_d = cfg.initial_difficulty
            + alpha * (4.0 * cfg.initial_difficulty - cfg.initial_difficulty);
        assert_eq!(state_multi.difficulty.to_bits(), expected_d.to_bits());
    }

    #[test]
    fn continuous_daa_proxy_converges_to_target_block_interval_for_all_fleet_levels_and_rejects_old_divisor()
     {
        let mut cfg = sample_daa_config();
        cfg.initial_difficulty = 125_864_590_119_494.0;
        let eq = derive_equilibrium_hashrate_ehs(cfg.initial_difficulty, cfg.target_block_seconds)
            .unwrap();
        cfg.initial_equilibrium_hashrate_ehs = eq;
        cfg.derived_initial_equilibrium_hashrate_ehs = eq;

        let step_seconds = 3_600.0;
        let warmup_steps = 48 * 24_u64;
        let measure_steps = 200 * 24_u64;
        let measure_seconds = (measure_steps as f64) * step_seconds;

        let simulate_mean_interval = |fleet_ehs: f64, override_anchor: Option<f64>| -> (f64, f64) {
            let mut state = Engine1State::from_config(&cfg).unwrap();
            let mut measured_blocks = 0_u64;
            for step in 0..(warmup_steps + measure_steps) {
                let mut rng =
                    StepStageRng::new(&[0x44_u8; 32], 0, RngStageId::Stage1Engine1Daa, step, 4_096);
                let out = match override_anchor {
                    None => advance_engine1_continuous_daa_proxy_step(
                        &cfg,
                        &mut state,
                        fleet_ehs,
                        0.0,
                        0.25,
                        0.25,
                        step_seconds,
                        256,
                        &mut rng,
                    )
                    .unwrap(),
                    Some(anchor) => advance_engine1_continuous_daa_proxy_step_with_anchor(
                        &cfg,
                        &mut state,
                        fleet_ehs,
                        0.0,
                        Some(anchor),
                        0.25,
                        0.25,
                        step_seconds,
                        256,
                        &mut rng,
                    )
                    .unwrap(),
                };
                if step >= warmup_steps {
                    measured_blocks += u64::from(out.blocks_mined);
                }
            }
            (
                measure_seconds / (measured_blocks as f64),
                state.equilibrium_hashrate_ehs,
            )
        };

        // Positive contract: above (1,032.37 EH/s), at (900.97 EH/s), and below (750.0 EH/s)
        // the implied equilibrium hashrate all converge to 600-second blocks.
        for fleet_ehs in [1_032.37, eq, 750.0] {
            let (mean_interval_s, terminal_eq_ehs) = simulate_mean_interval(fleet_ehs, None);
            let rel_eq_err = libm::fabs(terminal_eq_ehs - fleet_ehs) / fleet_ehs;
            assert!(
                rel_eq_err < 1.0e-4,
                "fleet={fleet_ehs} terminal equilibrium {terminal_eq_ehs} rel_err={rel_eq_err}"
            );
            assert!(
                libm::fabs(mean_interval_s - 600.0) <= 10.0,
                "fleet={fleet_ehs} mean block interval {mean_interval_s} s did not converge to 600 s"
            );
        }

        // Negative checks: dividing by initial_active_fleet_hashrate_ehs instead of H_eq(D_0)
        // freezes difficulty at D_0 under constant fleet power, settling near 523.6 s for
        // 1,032.37 EH/s and near 720.8 s for 750.0 EH/s.
        let (old_above_s, _) = simulate_mean_interval(1_032.37, Some(1_032.37));
        assert!(
            libm::fabs(old_above_s - 523.634_26) <= 10.0 && libm::fabs(old_above_s - 600.0) > 50.0,
            "expected old above-equilibrium divisor to settle near 523.6 s, got {old_above_s} s"
        );
        let (old_below_s, _) = simulate_mean_interval(750.0, Some(750.0));
        assert!(
            libm::fabs(old_below_s - 720.779_06) <= 12.0 && libm::fabs(old_below_s - 600.0) > 100.0,
            "expected old below-equilibrium divisor to settle near 720.8 s, got {old_below_s} s"
        );
    }
}
