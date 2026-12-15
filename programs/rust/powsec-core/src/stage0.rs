//! Stage 0: correlated BTC and AI/HPC Merton innovations and the BTC intra-step low.
//! Only the AI/HPC factor is carried here; Stage 5 owns market marks (`CONCEPT.md` §2.1–2.2).

use crate::rng::{RngStageId, SimulationError, StageId, StepStageRng};
use crate::scenario::ExogenousFactorsConfig;

const HOURS_PER_DAY: f64 = 24.0;
const HOURS_PER_YEAR: f64 = 8_760.0;

/// Stage 0 Markov state at a step boundary.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Stage0State {
    /// Strictly positive AI/HPC equity factor relative to the path origin.
    pub ai_equity_factor: f64,
}

impl Stage0State {
    /// Initializes a path at unit AI/HPC equity ($F_0 = 1.0$, `CONCEPT.md` §2.1 Table 1)
    /// without exposing a production `Default` implementation (`PSM-REQ-002`).
    #[must_use]
    #[allow(clippy::new_without_default)]
    pub const fn new() -> Self {
        Self {
            ai_equity_factor: 1.0,
        }
    }

    /// Initializes a path at unit AI/HPC equity ($F_0 = 1.0$) after verifying `config` domains.
    ///
    /// # Errors
    ///
    /// Returns [`SimulationError::InvalidExogenousState`] if `config` violates Stage 0 bounds.
    pub fn from_config(config: &ExogenousFactorsConfig) -> Result<Self, SimulationError> {
        validate_config(config)?;
        Ok(Self::new())
    }

    /// Checks the factor domain.
    ///
    /// # Errors
    ///
    /// Returns [`SimulationError::InvalidExogenousState`] for non-positive or non-finite equity.
    pub fn validate(&self) -> Result<(), SimulationError> {
        if !self.ai_equity_factor.is_finite() || self.ai_equity_factor <= 0.0 {
            return Err(invalid("AI equity factor must be finite and positive"));
        }
        Ok(())
    }
}

/// Forward exogenous shock and marks passed to the later stages.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Stage0StepOutput {
    /// Previous coupled close in USD/BTC.
    pub opening_btc_price_usd: f64,
    /// BTC log change from the opening price to this exogenous mark.
    pub exo_btc_log_return: f64,
    /// BTC price before this step's liquidity impact, in USD/BTC.
    pub exo_btc_price_usd: f64,
    /// Log change between consecutive exogenous marks, including prior impact once.
    pub non_overlapping_exo_btc_log_return: f64,
    /// AI/HPC equity factor before the step.
    pub opening_ai_equity_factor: f64,
    /// AI/HPC log change including shared jumps.
    pub ai_equity_log_return: f64,
    /// AI/HPC factor after the step.
    pub closing_ai_equity_factor: f64,
    /// Number of shared jumps during the step.
    pub jump_count: u64,
    /// Sum of BTC log-jump sizes.
    pub cumulative_btc_log_jump: f64,
    /// Compensated BTC log drift plus Gaussian innovation, excluding jumps.
    pub diffusive_btc_log_increment: f64,
    /// Lowest log price relative to the step opening, before liquidity impact.
    pub intra_step_log_minimum: f64,
    /// Fraction lost from the opening mark to the exogenous low.
    pub intra_step_relative_drawdown: f64,
    /// Number of 32-bit stream words used by this call.
    pub rng_words_consumed: u128,
}

fn invalid(detail: &'static str) -> SimulationError {
    SimulationError::InvalidExogenousState { detail }
}

fn arithmetic(detail: &'static str) -> SimulationError {
    SimulationError::NonFiniteArithmetic {
        stage: StageId::Stage0Exogenous,
        detail,
    }
}

fn finite(value: f64, detail: &'static str) -> Result<f64, SimulationError> {
    if value.is_finite() {
        Ok(value)
    } else {
        Err(arithmetic(detail))
    }
}

/// Inverts the minimum distribution of one continuous log-price bridge.
/// Zero variance or a unit uniform gives the lower endpoint exactly.
///
/// # Errors
///
/// Returns [`SimulationError::InvalidExogenousState`] for non-finite inputs, negative variance
/// or a uniform outside `(0, 1]`, and [`SimulationError::NonFiniteArithmetic`] on overflow.
pub fn brownian_bridge_log_minimum(
    x_start: f64,
    x_end_pre_jump: f64,
    variance: f64,
    u_open0_closed1: f64,
) -> Result<f64, SimulationError> {
    if !x_start.is_finite()
        || !x_end_pre_jump.is_finite()
        || !variance.is_finite()
        || variance < 0.0
        || !(u_open0_closed1 > 0.0 && u_open0_closed1 <= 1.0)
    {
        return Err(invalid(
            "bridge requires finite endpoints, finite variance >= 0 and U in (0, 1]",
        ));
    }
    let lower = x_start.min(x_end_pre_jump);
    if variance == 0.0 || u_open0_closed1 == 1.0 {
        return Ok(lower);
    }
    let delta = x_end_pre_jump - x_start;
    let root = libm::sqrt(delta * delta - 2.0 * variance * libm::log(u_open0_closed1));
    let low = finite(0.5 * ((x_start + x_end_pre_jump) - root), "bridge minimum")?;
    Ok(low.min(lower))
}

/// Evaluates the conditional BTC log low across continuous segments separated by jumps.
///
/// # Guarantees
///
/// Conditions interior diffusion points on the supplied terminal increment. Each segment ends
/// before its jump; the next starts after it. The result cannot exceed either step endpoint.
///
/// # Caller requirements
///
/// Supply finite inputs, non-negative volatility, positive duration in years, `J` time/size pairs
/// in nondecreasing fractional time `[0, 1]`, `J` standard normals and `J + 1` uniforms in `(0, 1]`.
///
/// # Errors
///
/// Returns [`SimulationError::InvalidExogenousState`] on invalid domains or lengths and
/// [`SimulationError::NonFiniteArithmetic`] on overflow.
///
/// # Cancellation and commit point
///
/// Synchronous and pure: no state or stream changes, and no partial result on failure.
///
/// # Non-guarantees
///
/// Does not sort jumps, generate draws, certify their independence or model execution impact.
///
/// # Examples
///
/// ```
/// use powsec_core::stage0::evaluate_jump_segmented_brownian_bridge;
/// let low = evaluate_jump_segmented_brownian_bridge(
///     0.0, 0.0, 1.0, &[(0.25, -0.2), (0.75, 0.2)], &[0.0; 2], &[1.0; 3],
/// )?;
/// assert_eq!(low, -0.2);
/// # Ok::<(), powsec_core::rng::SimulationError>(())
/// ```
pub fn evaluate_jump_segmented_brownian_bridge(
    diffusive_increment: f64,
    btc_vol_annual: f64,
    step_years: f64,
    ordered_jumps: &[(f64, f64)],
    interior_normals: &[f64],
    segment_uniforms: &[f64],
) -> Result<f64, SimulationError> {
    let Some((&last_u, uniforms)) = segment_uniforms.split_last() else {
        return Err(invalid("a bridge needs a final segment uniform"));
    };
    if !diffusive_increment.is_finite()
        || !btc_vol_annual.is_finite()
        || btc_vol_annual < 0.0
        || !step_years.is_finite()
        || step_years <= 0.0
        || ordered_jumps.len() != interior_normals.len()
        || ordered_jumps.len() != uniforms.len()
    {
        return Err(invalid(
            "invalid diffusion inputs or jump/segment draw counts",
        ));
    }
    let variance = finite(
        btc_vol_annual * btc_vol_annual * step_years,
        "BTC diffusion variance",
    )?;
    let mut previous_time = 0.0;
    let mut diffusion = 0.0;
    let mut jump_sum = 0.0;
    let mut low: f64 = 0.0;
    for ((&(time, size), &normal), &uniform) in
        ordered_jumps.iter().zip(interior_normals).zip(uniforms)
    {
        if !(previous_time..=1.0).contains(&time) || !size.is_finite() || !normal.is_finite() {
            return Err(invalid(
                "jump times must be ordered in [0, 1] with finite sizes and normals",
            ));
        }
        let span = time - previous_time;
        let alpha = if previous_time < 1.0 {
            span / (1.0 - previous_time)
        } else {
            1.0
        };
        let next = diffusion
            + alpha * (diffusive_increment - diffusion)
            + btc_vol_annual * libm::sqrt(step_years * span * (1.0 - alpha)) * normal;
        let start = finite(diffusion + jump_sum, "post-jump segment start")?;
        let end = finite(next + jump_sum, "pre-jump segment end")?;
        low = low.min(brownian_bridge_log_minimum(
            start,
            end,
            variance * span,
            uniform,
        )?);
        jump_sum = finite(jump_sum + size, "cumulative BTC jumps")?;
        diffusion = next;
        previous_time = time;
    }
    // With no jumps this is the only bridge, from zero to the diffusive increment.
    let start = finite(diffusion + jump_sum, "final post-jump mark")?;
    let end = finite(diffusive_increment + jump_sum, "terminal BTC return")?;
    let last = brownian_bridge_log_minimum(start, end, variance * (1.0 - previous_time), last_u)?;
    Ok(low.min(last).min(start).min(end))
}

fn validate_config(cfg: &ExogenousFactorsConfig) -> Result<(), SimulationError> {
    if !cfg.btc_drift_annual.is_finite()
        || !cfg.ai_equity_drift_annual.is_finite()
        || !cfg.btc_vol_annual.is_finite()
        || cfg.btc_vol_annual <= 0.0
        || !cfg.ai_equity_vol_annual.is_finite()
        || cfg.ai_equity_vol_annual <= 0.0
        || !(-1.0..=1.0).contains(&cfg.correlation_btc_ai_equity)
    {
        return Err(invalid(
            "diffusions require finite drifts, positive finite vols and correlation in [-1, 1]",
        ));
    }
    if !cfg.jump_intensity_per_year.is_finite()
        || cfg.jump_intensity_per_year < 0.0
        || !cfg.jump_std_log_btc.is_finite()
        || cfg.jump_std_log_btc < 0.0
        || !cfg.jump_mean_log_btc.is_finite()
        || !cfg.ai_cojump_beta.is_finite()
    {
        return Err(invalid(
            "jump inputs must be finite with non-negative intensity and deviation",
        ));
    }
    Ok(())
}

// Draw marks first, then sort only the times, preserving the original mark order (Table 2).
fn sample_jump_bridge(
    cfg: &ExogenousFactorsConfig,
    step_years: f64,
    diffusion: f64,
    jump_count: u64,
    u_bridge: f64,
    rng: &mut StepStageRng,
) -> Result<(f64, f64), SimulationError> {
    if jump_count == 0 {
        let low = evaluate_jump_segmented_brownian_bridge(
            diffusion,
            cfg.btc_vol_annual,
            step_years,
            &[],
            &[],
            &[u_bridge],
        )?;
        return Ok((0.0, low));
    }
    // Never allocate from an unchecked Poisson count: each mark first consumes budget.
    let mut jumps = Vec::new();
    let mut sum = 0.0;
    for _ in 0..jump_count {
        let size = cfg.jump_mean_log_btc + cfg.jump_std_log_btc * rng.sample_standard_normal()?;
        sum = finite(sum + size, "compound BTC log jump")?;
        jumps.push((0.0, size));
    }
    let mut times = Vec::with_capacity(jumps.len());
    for _ in &jumps {
        times.push(rng.sample_uniform_closed0_open1()?);
    }
    times.sort_unstable_by(f64::total_cmp);
    for (jump, time) in jumps.iter_mut().zip(times) {
        jump.0 = time;
    }
    let mut normals = Vec::with_capacity(jumps.len());
    for _ in &jumps {
        normals.push(rng.sample_standard_normal()?);
    }
    let mut uniforms = Vec::with_capacity(jumps.len() + 1);
    uniforms.push(u_bridge);
    for _ in &jumps {
        uniforms.push(rng.sample_uniform_open0_closed1()?);
    }
    let low = evaluate_jump_segmented_brownian_bridge(
        diffusion,
        cfg.btc_vol_annual,
        step_years,
        &jumps,
        &normals,
        &uniforms,
    )?;
    Ok((sum, low))
}

/// Advances the forward bivariate Merton process by one step (`CONCEPT.md` §2.2, §3.1).
///
/// # Guarantees
///
/// Compensates both level-growth drifts, shares jump marks and consumes the Table 2 draws in
/// order. A zero jump count requires no extra bridge draws. All returned marks are positive.
///
/// # Caller requirements
///
/// Use the step's Stage 0 stream, validated factors, a duration in `(0, 24]` hours, the previous
/// coupled close and previous exogenous mark (both the initial price for step zero).
///
/// # Errors
///
/// Returns [`SimulationError`] on stream mismatch, budget exhaustion, invalid duration, state,
/// configuration or sampling parameters, non-finite arithmetic or level underflow to zero.
///
/// # Cancellation and commit point
///
/// Synchronous. Only the final successful assignment changes `state`. Draws already consumed
/// are not rolled back; discard the stream after failure.
///
/// # Non-guarantees
///
/// Does not run the conditioned posterior, settle liquidity impact or commit BTC price history.
///
/// # Examples
///
/// ```
/// use powsec_core::rng::{RngStageId, SimulationError, StepStageRng};
/// use powsec_core::scenario::ExogenousFactorsConfig;
/// use powsec_core::stage0::{Stage0State, advance_stage0_step};
/// # fn example(config: &ExogenousFactorsConfig) -> Result<(), SimulationError> {
/// let mut rng = StepStageRng::new(&[0; 32], 0, RngStageId::Stage0Exogenous, 0, 1024);
/// let mut state = Stage0State::new();
/// let step = advance_stage0_step(config, &mut state, 90_000.0, 90_000.0, 1.0, &mut rng)?;
/// assert_eq!(state.ai_equity_factor, step.closing_ai_equity_factor);
/// # Ok(()) }
/// ```
pub fn advance_stage0_step(
    config: &ExogenousFactorsConfig,
    state: &mut Stage0State,
    opening_btc_price_usd: f64,
    prev_exo_btc_price_usd: f64,
    step_hours: f64,
    rng: &mut StepStageRng,
) -> Result<Stage0StepOutput, SimulationError> {
    rng.ensure_stage(RngStageId::Stage0Exogenous)?;
    if !(step_hours > 0.0 && step_hours <= HOURS_PER_DAY) {
        return Err(SimulationError::InvalidStepDurationHours { step_hours });
    }
    if !opening_btc_price_usd.is_finite()
        || opening_btc_price_usd <= 0.0
        || !prev_exo_btc_price_usd.is_finite()
        || prev_exo_btc_price_usd <= 0.0
    {
        return Err(invalid("BTC marks must be finite and positive"));
    }
    state.validate()?;
    validate_config(config)?;
    let step_years = step_hours / HOURS_PER_YEAR;
    if step_years == 0.0 {
        return Err(arithmetic("step duration underflow in years"));
    }
    let start_words = rng.words_consumed();
    let (eps1, eps2) = rng.sample_standard_normal_pair()?;
    let u_bridge = rng.sample_uniform_open0_closed1()?;
    let lambda = config.jump_intensity_per_year;
    let jump_count = rng.sample_poisson(lambda * step_years)?;

    let rho = config.correlation_btc_ai_equity;
    let one_minus_rho_sq = ((1.0 - rho) * (1.0 + rho)).max(0.0);
    let z_f = rho * eps1 + libm::sqrt(one_minus_rho_sq) * eps2;
    let beta = config.ai_cojump_beta;
    let mu_j = config.jump_mean_log_btc;
    let sigma_j = config.jump_std_log_btc;
    let sigma_p = config.btc_vol_annual;
    let sigma_f = config.ai_equity_vol_annual;
    let kappa_j = libm::expm1(mu_j + 0.5 * sigma_j * sigma_j);
    let kappa_j_ai = libm::expm1(beta * mu_j + 0.5 * (beta * sigma_j) * (beta * sigma_j));
    let root_dt = libm::sqrt(step_years);
    let diffusive_btc_log_increment = finite(
        (config.btc_drift_annual - 0.5 * sigma_p * sigma_p - lambda * kappa_j) * step_years
            + sigma_p * root_dt * eps1,
        "BTC diffusion increment",
    )?;
    let (cumulative_btc_log_jump, intra_step_log_minimum) = sample_jump_bridge(
        config,
        step_years,
        diffusive_btc_log_increment,
        jump_count,
        u_bridge,
        rng,
    )?;
    let exo_btc_log_return = diffusive_btc_log_increment + cumulative_btc_log_jump;
    let ai_equity_log_return = finite(
        (config.ai_equity_drift_annual - 0.5 * sigma_f * sigma_f - lambda * kappa_j_ai)
            * step_years
            + sigma_f * root_dt * z_f
            + beta * cumulative_btc_log_jump,
        "AI equity log return",
    )?;
    let opening_ai_equity_factor = state.ai_equity_factor;
    let exo_btc_price_usd = opening_btc_price_usd * libm::exp(exo_btc_log_return);
    let closing_ai_equity_factor = opening_ai_equity_factor * libm::exp(ai_equity_log_return);
    if !exo_btc_price_usd.is_finite()
        || exo_btc_price_usd <= 0.0
        || !closing_ai_equity_factor.is_finite()
        || closing_ai_equity_factor <= 0.0
    {
        return Err(arithmetic("BTC or AI equity level overflow or underflow"));
    }
    let non_overlapping_exo_btc_log_return = finite(
        libm::log(exo_btc_price_usd / prev_exo_btc_price_usd),
        "consecutive exogenous mark log return",
    )?;
    let intra_step_relative_drawdown = (-libm::expm1(intra_step_log_minimum)).clamp(0.0, 1.0);
    let rng_words_consumed = rng.words_consumed() - start_words;
    state.ai_equity_factor = closing_ai_equity_factor;
    Ok(Stage0StepOutput {
        opening_btc_price_usd,
        exo_btc_log_return,
        exo_btc_price_usd,
        non_overlapping_exo_btc_log_return,
        opening_ai_equity_factor,
        ai_equity_log_return,
        closing_ai_equity_factor,
        jump_count,
        cumulative_btc_log_jump,
        diffusive_btc_log_increment,
        intra_step_log_minimum,
        intra_step_relative_drawdown,
        rng_words_consumed,
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    fn config() -> ExogenousFactorsConfig {
        ExogenousFactorsConfig {
            btc_drift_annual: 0.125,
            btc_vol_annual: 0.5,
            ai_equity_drift_annual: 0.125,
            ai_equity_vol_annual: 0.5,
            correlation_btc_ai_equity: 0.3,
            jump_intensity_per_year: 0.0,
            jump_mean_log_btc: -0.12,
            jump_std_log_btc: 0.08,
            ai_cojump_beta: -1.5,
            max_posterior_jump_count: 32,
            posterior_jump_tail_mass_tol: 1.0e-10,
            unconditional_poisson_log_tail: f64::NEG_INFINITY,
        }
    }

    fn stream(path: u64, budget: u32) -> StepStageRng {
        StepStageRng::new(&[17; 32], path, RngStageId::Stage0Exogenous, 0, budget)
    }

    #[test]
    fn no_jump_path_consumes_only_pair_bridge_and_optional_count() -> Result<(), SimulationError> {
        for (rate, words) in [(0.0, 6), (f64::EPSILON, 8)] {
            let cfg = ExogenousFactorsConfig {
                jump_intensity_per_year: rate,
                ..config()
            };
            let mut rng = stream(0, words + 2);
            rng.next_u64()?;
            let out =
                advance_stage0_step(&cfg, &mut Stage0State::new(), 120.0, 100.0, 1.0, &mut rng)?;
            assert_eq!(out.jump_count, 0);
            assert_eq!(out.rng_words_consumed, u128::from(words));
            assert_eq!(
                out.non_overlapping_exo_btc_log_return,
                libm::log(out.exo_btc_price_usd / 100.0)
            );
            assert!(out.intra_step_log_minimum <= 0.0_f64.min(out.exo_btc_log_return));
        }
        Ok(())
    }

    #[test]
    fn jump_stream_replays_in_mark_time_normal_uniform_order() -> Result<(), SimulationError> {
        let cfg = ExogenousFactorsConfig {
            jump_intensity_per_year: 365.0 * 8.0,
            ..config()
        };
        let years = HOURS_PER_DAY / HOURS_PER_YEAR;
        let mut replay = stream(1, 4096);
        replay.sample_standard_normal_pair()?;
        let bridge = replay.sample_uniform_open0_closed1()?;
        let n = replay.sample_poisson(cfg.jump_intensity_per_year * years)?;
        let mut marks = Vec::new();
        let mut times = Vec::new();
        let mut normals = Vec::new();
        let mut uniforms = vec![bridge];
        for _ in 0..n {
            marks.push(
                cfg.jump_mean_log_btc + cfg.jump_std_log_btc * replay.sample_standard_normal()?,
            );
        }
        for _ in 0..n {
            times.push(replay.sample_uniform_closed0_open1()?);
        }
        for _ in 0..n {
            normals.push(replay.sample_standard_normal()?);
        }
        for _ in 0..n {
            uniforms.push(replay.sample_uniform_open0_closed1()?);
        }
        times.sort_by(f64::total_cmp);
        let sum: f64 = marks.iter().sum();
        let jumps: Vec<_> = times.into_iter().zip(marks).collect();
        let out = advance_stage0_step(
            &cfg,
            &mut Stage0State::new(),
            1.0,
            1.0,
            HOURS_PER_DAY,
            &mut stream(1, 4096),
        )?;
        assert_eq!(out.jump_count, n);
        assert_eq!(out.rng_words_consumed, replay.words_consumed());
        assert_eq!(out.cumulative_btc_log_jump, sum);
        assert_eq!(
            out.intra_step_log_minimum,
            evaluate_jump_segmented_brownian_bridge(
                out.diffusive_btc_log_increment,
                cfg.btc_vol_annual,
                years,
                &jumps,
                &normals,
                &uniforms,
            )?
        );
        Ok(())
    }

    #[test]
    fn equal_terminal_returns_preserve_jump_order_and_zero_length_lows()
    -> Result<(), SimulationError> {
        for (a, b) in [(0.25, 0.75), (0.0, 0.0), (1.0, 1.0)] {
            let low = |first: f64| {
                evaluate_jump_segmented_brownian_bridge(
                    0.0,
                    0.0,
                    1.0,
                    &[(a, first), (b, -first)],
                    &[0.0; 2],
                    &[0.5; 3],
                )
            };
            assert_eq!(low(-0.2)?, -0.2);
            assert_eq!(low(0.2)?, 0.0);
            assert!(-libm::expm1(low(-0.2)?) > -libm::expm1(low(0.2)?));
        }
        Ok(())
    }

    #[test]
    fn interior_conditioning_and_bridge_endpoints() -> Result<(), SimulationError> {
        assert_eq!(brownian_bridge_log_minimum(1.0, -2.0, 0.0, 0.4)?, -2.0);
        assert_eq!(brownian_bridge_log_minimum(-1.0, 2.0, 1.0, 1.0)?, -1.0);
        let u = 0.5;
        let low = evaluate_jump_segmented_brownian_bridge(0.0, 1.0, 1.0, &[], &[], &[u])?;
        assert_eq!(low, -0.5 * libm::sqrt(-2.0 * libm::log(u)));
        // At halfway, the conditional mean is 0.5 and standard deviation is 0.5.
        assert_eq!(
            evaluate_jump_segmented_brownian_bridge(
                1.0,
                1.0,
                1.0,
                &[(0.5, 0.25)],
                &[-2.0],
                &[1.0; 2]
            )?,
            -0.5
        );
        Ok(())
    }

    #[test]
    fn singular_correlations_give_exact_signed_diffusion() -> Result<(), SimulationError> {
        for rho in [-1.0, 1.0] {
            let cfg = ExogenousFactorsConfig {
                correlation_btc_ai_equity: rho,
                ..config()
            };
            let out = advance_stage0_step(
                &cfg,
                &mut Stage0State::new(),
                1.0,
                1.0,
                1.0,
                &mut stream(0, 6),
            )?;
            assert_eq!(out.ai_equity_log_return, rho * out.exo_btc_log_return);
        }
        Ok(())
    }

    #[test]
    fn compensated_drift_matches_both_mean_level_ratios() -> Result<(), SimulationError> {
        let cfg = ExogenousFactorsConfig {
            jump_intensity_per_year: 73.0,
            ai_equity_drift_annual: -0.25,
            ..config()
        };
        let paths = 16_384_u32;
        let mut btc = 0.0;
        let mut ai = 0.0;
        for path in 0..paths {
            let out = advance_stage0_step(
                &cfg,
                &mut Stage0State::new(),
                1.0,
                1.0,
                HOURS_PER_DAY,
                &mut stream(u64::from(path), 512),
            )?;
            btc += out.exo_btc_price_usd;
            ai += out.closing_ai_equity_factor;
        }
        // Exact relative variance: exp((sigma² + lambda E[(exp(beta Y)-1)²]) dt) - 1.
        let years = HOURS_PER_DAY / HOURS_PER_YEAR;
        for (sum, drift, vol, beta) in [
            (btc, cfg.btc_drift_annual, cfg.btc_vol_annual, 1.0),
            (
                ai,
                cfg.ai_equity_drift_annual,
                cfg.ai_equity_vol_annual,
                cfg.ai_cojump_beta,
            ),
        ] {
            let moment = |b: f64| {
                libm::expm1(
                    b * cfg.jump_mean_log_btc
                        + 0.5 * (b * cfg.jump_std_log_btc) * (b * cfg.jump_std_log_btc),
                )
            };
            let relative_var = libm::expm1(
                (vol * vol
                    + cfg.jump_intensity_per_year * (moment(2.0 * beta) - 2.0 * moment(beta)))
                    * years,
            );
            let mean = libm::exp(drift * years);
            let se = mean * libm::sqrt(relative_var / f64::from(paths));
            assert!(libm::fabs(sum / f64::from(paths) - mean) < 6.0 * se);
        }
        Ok(())
    }

    #[test]
    fn stream_and_arithmetic_failures_do_not_commit() {
        let mut state = Stage0State {
            ai_equity_factor: 2.0,
        };
        let mut wrong = StepStageRng::new(&[0; 32], 0, RngStageId::Stage1Engine1Daa, 0, 64);
        assert!(matches!(
            advance_stage0_step(&config(), &mut state, 1.0, 1.0, 1.0, &mut wrong),
            Err(SimulationError::StageRngMismatch { .. })
        ));
        assert_eq!(wrong.words_consumed(), 0);
        let mut short = stream(0, 5);
        assert!(matches!(
            advance_stage0_step(&config(), &mut state, 1.0, 1.0, 1.0, &mut short),
            Err(SimulationError::StepRngWordBudgetExceeded {
                stage: StageId::Stage0Exogenous,
                ..
            })
        ));
        assert_eq!(short.words_consumed(), 4);
        let cfg = ExogenousFactorsConfig {
            ai_equity_drift_annual: -f64::MAX,
            ..config()
        };
        assert!(matches!(
            advance_stage0_step(&cfg, &mut state, 1.0, 1.0, 1.0, &mut stream(0, 6)),
            Err(SimulationError::NonFiniteArithmetic { .. })
        ));
        assert_eq!(state.ai_equity_factor, 2.0);
    }

    #[test]
    fn invalid_inputs_fail_before_sampling() {
        let mut rng = stream(0, 64);
        let mut state = Stage0State::new();
        for cfg in [
            ExogenousFactorsConfig {
                btc_vol_annual: 0.0,
                ..config()
            },
            ExogenousFactorsConfig {
                ai_equity_vol_annual: f64::NAN,
                ..config()
            },
            ExogenousFactorsConfig {
                correlation_btc_ai_equity: -1.1,
                ..config()
            },
            ExogenousFactorsConfig {
                jump_intensity_per_year: -1.0,
                ..config()
            },
            ExogenousFactorsConfig {
                jump_std_log_btc: -1.0,
                ..config()
            },
            ExogenousFactorsConfig {
                ai_cojump_beta: f64::INFINITY,
                ..config()
            },
        ] {
            assert!(matches!(
                advance_stage0_step(&cfg, &mut state, 1.0, 1.0, 1.0, &mut rng),
                Err(SimulationError::InvalidExogenousState { .. })
            ));
        }
        for hours in [0.0, 25.0, f64::NAN] {
            assert!(matches!(
                advance_stage0_step(&config(), &mut state, 1.0, 1.0, hours, &mut rng),
                Err(SimulationError::InvalidStepDurationHours { .. })
            ));
        }
        assert!(advance_stage0_step(&config(), &mut state, 0.0, 1.0, 1.0, &mut rng).is_err());
        assert!(
            advance_stage0_step(&config(), &mut state, 1.0, f64::INFINITY, 1.0, &mut rng).is_err()
        );
        state.ai_equity_factor = 0.0;
        assert!(advance_stage0_step(&config(), &mut state, 1.0, 1.0, 1.0, &mut rng).is_err());
        assert_eq!(rng.words_consumed(), 0);
    }

    #[test]
    fn invalid_segments_are_not_silently_truncated() {
        for (x_start, x_end, var, u) in [
            (f64::NAN, 0.0, 1.0, 0.5),
            (0.0, f64::NAN, 1.0, 0.5),
            (0.0, 0.0, f64::INFINITY, 0.5),
            (0.0, 0.0, -0.01, 0.5),
            (0.0, 0.0, 1.0, 0.0),
            (0.0, 0.0, 1.0, 1.01),
            (0.0, 0.0, 1.0, f64::NAN),
        ] {
            assert!(brownian_bridge_log_minimum(x_start, x_end, var, u).is_err());
        }
        let jumps = [(0.8, 0.0), (0.1, 0.0)];
        assert!(
            evaluate_jump_segmented_brownian_bridge(0.0, 1.0, 1.0, &jumps, &[0.0; 2], &[1.0; 3])
                .is_err()
        );
        for (inc, vol, dt, jumps, normals, uniforms) in [
            (f64::NAN, 1.0, 1.0, &[][..], &[][..], &[0.5][..]),
            (0.0, f64::NAN, 1.0, &[], &[], &[0.5]),
            (0.0, -0.1, 1.0, &[], &[], &[0.5]),
            (0.0, 1.0, f64::NAN, &[], &[], &[0.5]),
            (0.0, 1.0, 0.0, &[], &[], &[0.5]),
            (0.0, 1.0, 1.0, &[(0.5, 0.0)], &[], &[0.5, 0.5]),
            (0.0, 1.0, 1.0, &[(0.5, 0.0)], &[0.0], &[0.5]),
            (0.0, 1.0, 1.0, &[(1.1, 0.0)], &[0.0], &[0.5, 0.5]),
            (0.0, 1.0, 1.0, &[(0.5, f64::NAN)], &[0.0], &[0.5, 0.5]),
            (0.0, 1.0, 1.0, &[(0.5, 0.0)], &[f64::NAN], &[0.5, 0.5]),
            (0.0, 1.0, 1.0, &[], &[], &[]),
        ] {
            assert!(
                evaluate_jump_segmented_brownian_bridge(inc, vol, dt, jumps, normals, uniforms)
                    .is_err()
            );
        }
    }

    #[test]
    fn bridge_short_circuits_huge_endpoints_and_matches_closed_form() -> Result<(), SimulationError>
    {
        assert_eq!(
            brownian_bridge_log_minimum(-1.0e200, 1.0e200, 0.0, 0.5)?,
            -1.0e200
        );
        assert_eq!(
            brownian_bridge_log_minimum(-1.0e200, 1.0e200, 1.0, 1.0)?,
            -1.0e200
        );

        let x_start = 0.35;
        let x_end = -0.15;
        let var = 0.64;
        let u = 0.25;
        let delta = x_end - x_start;
        let root = libm::sqrt(delta * delta - 2.0 * var * libm::log(u));
        let expected_single = 0.5 * ((x_start + x_end) - root);
        let actual_single = brownian_bridge_log_minimum(x_start, x_end, var, u)?;
        assert!(libm::fabs(actual_single - expected_single) < 1.0e-14);

        let inc = 0.7;
        let vol = 0.6;
        let dt = 0.25;
        let jumps = [(0.25, -0.35), (0.60, -0.25)];
        let normals = [1.1, -0.8];
        let uniforms = [0.3, 0.4, 0.2];
        let total_var = vol * vol * dt;
        let alpha0 = 0.25;
        let next0 = alpha0 * inc + vol * libm::sqrt(dt * 0.25 * (1.0 - alpha0)) * normals[0];
        let low0 = brownian_bridge_log_minimum(0.0, next0, total_var * 0.25, uniforms[0])?;
        let alpha1 = (0.60 - 0.25) / (1.0 - 0.25);
        let next1 = next0
            + alpha1 * (inc - next0)
            + vol * libm::sqrt(dt * 0.35 * (1.0 - alpha1)) * normals[1];
        let low1 =
            brownian_bridge_log_minimum(next0 - 0.35, next1 - 0.35, total_var * 0.35, uniforms[1])?;
        let start2 = next1 - 0.60;
        let end2 = inc - 0.60;
        let low2 = brownian_bridge_log_minimum(start2, end2, total_var * 0.40, uniforms[2])?;
        let expected_segmented = 0.0_f64.min(low0).min(low1).min(low2).min(start2).min(end2);
        let actual_segmented =
            evaluate_jump_segmented_brownian_bridge(inc, vol, dt, &jumps, &normals, &uniforms)?;
        assert!(libm::fabs(actual_segmented - expected_segmented) < 1.0e-14);
        Ok(())
    }

    #[test]
    fn validate_config_and_step_closed_form_and_overflow_guards() -> Result<(), SimulationError> {
        let zero_jump_std = ExogenousFactorsConfig {
            jump_std_log_btc: 0.0,
            ..config()
        };
        assert!(Stage0State::from_config(&zero_jump_std).is_ok());

        for bad in [
            ExogenousFactorsConfig {
                btc_drift_annual: f64::NAN,
                ..config()
            },
            ExogenousFactorsConfig {
                ai_equity_drift_annual: f64::NAN,
                ..config()
            },
            ExogenousFactorsConfig {
                btc_vol_annual: f64::NAN,
                ..config()
            },
            ExogenousFactorsConfig {
                btc_vol_annual: -0.1,
                ..config()
            },
            ExogenousFactorsConfig {
                ai_equity_vol_annual: -0.1,
                ..config()
            },
            ExogenousFactorsConfig {
                correlation_btc_ai_equity: 1.1,
                ..config()
            },
            ExogenousFactorsConfig {
                jump_intensity_per_year: f64::NAN,
                ..config()
            },
            ExogenousFactorsConfig {
                jump_std_log_btc: f64::NAN,
                ..config()
            },
            ExogenousFactorsConfig {
                jump_std_log_btc: -0.01,
                ..config()
            },
            ExogenousFactorsConfig {
                jump_mean_log_btc: f64::NAN,
                ..config()
            },
            ExogenousFactorsConfig {
                ai_cojump_beta: f64::NAN,
                ..config()
            },
        ] {
            assert!(matches!(
                Stage0State::from_config(&bad),
                Err(SimulationError::InvalidExogenousState { .. })
            ));
        }

        let cfg = ExogenousFactorsConfig {
            btc_drift_annual: 0.18,
            btc_vol_annual: 0.55,
            ai_equity_drift_annual: 0.27,
            ai_equity_vol_annual: 0.45,
            correlation_btc_ai_equity: 0.35,
            jump_intensity_per_year: 365.0 * 4.0,
            jump_mean_log_btc: -0.15,
            jump_std_log_btc: 0.12,
            ai_cojump_beta: -1.25,
            ..config()
        };
        let dt = HOURS_PER_DAY / HOURS_PER_YEAR;
        let mut replay = stream(3, 4096);
        let (eps1, eps2) = replay.sample_standard_normal_pair()?;
        let _ = replay.sample_uniform_open0_closed1()?;
        let _ = replay.sample_poisson(cfg.jump_intensity_per_year * dt)?;
        let mut state = Stage0State::new();
        let out = advance_stage0_step(
            &cfg,
            &mut state,
            100.0,
            100.0,
            HOURS_PER_DAY,
            &mut stream(3, 4096),
        )?;
        let kappa_j =
            libm::expm1(cfg.jump_mean_log_btc + 0.5 * cfg.jump_std_log_btc * cfg.jump_std_log_btc);
        let kappa_j_ai = libm::expm1(
            cfg.ai_cojump_beta * cfg.jump_mean_log_btc
                + 0.5 * (cfg.ai_cojump_beta * cfg.jump_std_log_btc).powi(2),
        );
        let expected_btc_diff = (cfg.btc_drift_annual
            - 0.5 * cfg.btc_vol_annual * cfg.btc_vol_annual
            - cfg.jump_intensity_per_year * kappa_j)
            * dt
            + cfg.btc_vol_annual * libm::sqrt(dt) * eps1;
        let z_f = cfg.correlation_btc_ai_equity * eps1
            + libm::sqrt(
                (1.0 - cfg.correlation_btc_ai_equity) * (1.0 + cfg.correlation_btc_ai_equity),
            ) * eps2;
        let expected_ai_ret = (cfg.ai_equity_drift_annual
            - 0.5 * cfg.ai_equity_vol_annual * cfg.ai_equity_vol_annual
            - cfg.jump_intensity_per_year * kappa_j_ai)
            * dt
            + cfg.ai_equity_vol_annual * libm::sqrt(dt) * z_f
            + cfg.ai_cojump_beta * out.cumulative_btc_log_jump;
        assert!(libm::fabs(out.diffusive_btc_log_increment - expected_btc_diff) < 1.0e-14);
        assert!(libm::fabs(out.ai_equity_log_return - expected_ai_ret) < 1.0e-14);
        assert!(out.intra_step_log_minimum < 0.0);
        assert!(out.intra_step_relative_drawdown > 0.0);
        assert!(
            libm::fabs(
                out.intra_step_relative_drawdown - (-libm::expm1(out.intra_step_log_minimum))
            ) < 1.0e-14
        );

        let expected_level_err = Err(arithmetic("BTC or AI equity level overflow or underflow"));
        let btc_overflow_cfg = ExogenousFactorsConfig {
            btc_drift_annual: 100.0 * 365.0,
            ..config()
        };
        assert_eq!(
            advance_stage0_step(
                &btc_overflow_cfg,
                &mut Stage0State::new(),
                1.0e308,
                100.0,
                HOURS_PER_DAY,
                &mut stream(0, 64),
            ),
            expected_level_err
        );
        let btc_underflow_cfg = ExogenousFactorsConfig {
            btc_drift_annual: -1000.0 * 365.0,
            ..config()
        };
        assert_eq!(
            advance_stage0_step(
                &btc_underflow_cfg,
                &mut Stage0State::new(),
                1.0e-300,
                100.0,
                HOURS_PER_DAY,
                &mut stream(0, 64),
            ),
            expected_level_err
        );
        let ai_overflow_cfg = ExogenousFactorsConfig {
            ai_equity_drift_annual: 100.0 * 365.0,
            ..config()
        };
        assert_eq!(
            advance_stage0_step(
                &ai_overflow_cfg,
                &mut Stage0State {
                    ai_equity_factor: 1.0e308
                },
                100.0,
                100.0,
                HOURS_PER_DAY,
                &mut stream(0, 64),
            ),
            expected_level_err
        );
        let ai_underflow_cfg = ExogenousFactorsConfig {
            ai_equity_drift_annual: -1000.0 * 365.0,
            ..config()
        };
        assert_eq!(
            advance_stage0_step(
                &ai_underflow_cfg,
                &mut Stage0State {
                    ai_equity_factor: 1.0e-300
                },
                100.0,
                100.0,
                HOURS_PER_DAY,
                &mut stream(0, 64),
            ),
            expected_level_err
        );
        Ok(())
    }

    #[test]
    fn bridge_and_segmented_bridge_enforce_exact_domain_errors_and_multi_jump_offsets()
    -> Result<(), SimulationError> {
        let bridge_err = Err(invalid(
            "bridge requires finite endpoints, finite variance >= 0 and U in (0, 1]",
        ));
        for bad in [f64::NAN, f64::INFINITY, f64::NEG_INFINITY] {
            assert_eq!(brownian_bridge_log_minimum(bad, 10.0, 1.0, 0.5), bridge_err);
            assert_eq!(brownian_bridge_log_minimum(0.0, bad, 1.0, 0.5), bridge_err);
            assert_eq!(brownian_bridge_log_minimum(0.0, 10.0, bad, 0.5), bridge_err);
            assert_eq!(brownian_bridge_log_minimum(0.0, 10.0, 1.0, bad), bridge_err);
        }
        assert_eq!(
            brownian_bridge_log_minimum(0.0, 10.0, -1.0, 0.5),
            bridge_err
        );
        assert_eq!(brownian_bridge_log_minimum(0.0, 10.0, 1.0, 0.0), bridge_err);
        assert_eq!(
            brownian_bridge_log_minimum(0.0, 10.0, 1.0, -0.25),
            bridge_err
        );
        assert_eq!(
            brownian_bridge_log_minimum(0.0, 10.0, 1.0, 1.25),
            bridge_err
        );

        let input_err = Err(invalid(
            "invalid diffusion inputs or jump/segment draw counts",
        ));
        for bad in [f64::NAN, f64::INFINITY, f64::NEG_INFINITY] {
            assert_eq!(
                evaluate_jump_segmented_brownian_bridge(bad, 0.6, 0.25, &[], &[], &[0.5]),
                input_err
            );
            assert_eq!(
                evaluate_jump_segmented_brownian_bridge(0.1, bad, 0.25, &[], &[], &[0.5]),
                input_err
            );
            assert_eq!(
                evaluate_jump_segmented_brownian_bridge(0.1, 0.6, bad, &[], &[], &[0.5]),
                input_err
            );
        }

        let jump_err = Err(invalid(
            "jump times must be ordered in [0, 1] with finite sizes and normals",
        ));
        assert_eq!(
            evaluate_jump_segmented_brownian_bridge(
                0.1,
                0.6,
                0.25,
                &[(-0.05, -0.1)],
                &[0.0],
                &[0.5, 0.5]
            ),
            jump_err
        );
        assert_eq!(
            evaluate_jump_segmented_brownian_bridge(
                0.1,
                0.6,
                0.25,
                &[(1.05, -0.1)],
                &[0.0],
                &[0.5, 0.5]
            ),
            jump_err
        );
        assert_eq!(
            evaluate_jump_segmented_brownian_bridge(
                0.1,
                0.6,
                0.25,
                &[(0.5, f64::NAN)],
                &[0.0],
                &[0.5, 0.5]
            ),
            jump_err
        );
        assert_eq!(
            evaluate_jump_segmented_brownian_bridge(
                0.1,
                0.6,
                0.25,
                &[(0.5, -0.1)],
                &[f64::NAN],
                &[0.5, 0.5]
            ),
            jump_err
        );

        // Two-jump path with nonzero diffusion and nonzero cumulative jump offset on segment 1.
        let diff_inc = 0.20;
        let vol = 0.80;
        let dt = 0.25;
        let jumps = [(0.25, -0.40), (0.75, 0.50)];
        let normals = [1.20, -0.50];
        let uniforms = [1.0, 0.02, 1.0];
        let actual_low = evaluate_jump_segmented_brownian_bridge(
            diff_inc, vol, dt, &jumps, &normals, &uniforms,
        )?;

        let var_total = vol * vol * dt;
        let alpha0 = 0.25;
        let d1 = alpha0 * diff_inc + vol * libm::sqrt(dt * 0.25 * (1.0 - alpha0)) * normals[0];
        let low0 = brownian_bridge_log_minimum(0.0, d1, var_total * 0.25, uniforms[0])?;
        let j1 = jumps[0].1;
        let span1 = 0.50;
        let alpha1 = span1 / (1.0 - 0.25);
        let d2 = d1
            + alpha1 * (diff_inc - d1)
            + vol * libm::sqrt(dt * span1 * (1.0 - alpha1)) * normals[1];
        let low1 = brownian_bridge_log_minimum(d1 + j1, d2 + j1, var_total * span1, uniforms[1])?;
        let j2 = j1 + jumps[1].1;
        let low2 =
            brownian_bridge_log_minimum(d2 + j2, diff_inc + j2, var_total * 0.25, uniforms[2])?;
        let expected_low = 0.0_f64.min(low0).min(low1).min(low2);
        assert_eq!(expected_low, low1);
        assert!(libm::fabs(actual_low - expected_low) < 1.0e-14);
        Ok(())
    }
}
