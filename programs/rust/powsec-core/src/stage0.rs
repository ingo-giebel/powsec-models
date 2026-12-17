//! Stage 0: correlated BTC and AI/HPC Merton innovations, the BTC intra-step low (`CONCEPT.md`
//! §§2.1–2.2), and the `M3` Regime 2 conditioned jump-posterior shock driver (`CONCEPT.md` §4.1).
//! Only the AI/HPC factor is carried here; Stage 5 owns market marks.

use core::f64::consts::TAU;

use crate::rng::{
    RngStageId, SimulationError, StageId, StepStageRng, log_poisson_pmf_cancellation_free,
};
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

fn validate_conditioned_config(cfg: &ExogenousFactorsConfig) -> Result<(), SimulationError> {
    validate_config(cfg)?;
    if cfg.max_posterior_jump_count == 0
        || !cfg.posterior_jump_tail_mass_tol.is_finite()
        || !(cfg.posterior_jump_tail_mass_tol > 0.0 && cfg.posterior_jump_tail_mass_tol < 1.0)
    {
        return Err(invalid(
            "posterior jump cap must be positive and tail tolerance in (0, 1)",
        ));
    }
    Ok(())
}

/// Certified per-observation conjugate Poisson-Gaussian jump-count posterior
/// $\mathbb{P}[J_t = n \mid \Delta \ln F^{\text{obs}}_t = y_t]$ over $0 \le n \le N_t$
/// (`CONCEPT.md` §4.1, Gate `M3.1`).
#[derive(Debug, Clone, PartialEq)]
pub struct ConditionedJumpPosterior {
    /// Smallest truncation index $N_t \in \{0, \dots, N_{J,\max}\}$ certifying omitted
    /// conditional posterior tail mass within `posterior_jump_tail_mass_tol` (`0` when $\Lambda_J = 0$).
    pub certified_max_jumps: u32,
    /// Normalized conditional probabilities $\mathbb{P}[J_t = n \mid y_t]$ for
    /// $n \in \{0, \dots, N_t\}$.
    pub probabilities: Vec<f64>,
    /// Unconditional prior jump probability $\mathbb{P}[J_t \ge 1] = 1 - e^{-\Lambda_J}$.
    pub prior_jump_ge_1_prob: f64,
    /// Conditioned posterior jump probability $\mathbb{P}[J_t \ge 1 \mid y_t] = \sum_{n=1}^{N_t} \mathbb{P}[J_t = n \mid y_t]$.
    pub posterior_jump_ge_1_prob: f64,
    /// Retained unnormalized log-evidence $\ln A_{N_t}(y_t) = \operatorname{logsumexp}_{0 \le n \le N_t} \ell_n(y_t)$ (`0.0` when $\Lambda_J = 0$).
    pub retained_log_evidence: f64,
    /// Geometric upper-tail log-evidence bound $\ln \overline{B}_{N_t}$ (`f64::NEG_INFINITY` when $\Lambda_J = 0$).
    pub tail_bound_log_evidence: f64,
    /// Certified upper bound $\overline{B}_{N_t} / (A_{N_t}(y_t) + \overline{B}_{N_t}) \le \varepsilon_{\text{jump,tail}}$
    /// on omitted conditional posterior mass $\mathbb{P}[J_t > N_t \mid y_t]$ (`0.0` when $\Lambda_J = 0$).
    pub omitted_tail_mass_upper_bound: f64,
}

impl ConditionedJumpPosterior {
    /// Returns the posterior mode jump count $\arg\max_{0 \le n \le N_t} \mathbb{P}[J_t = n \mid y_t]$,
    /// breaking exact ties toward the smallest index $n$.
    #[must_use]
    pub fn mode_jump_count(&self) -> u32 {
        let mut best_idx = 0_u32;
        let mut best_prob = f64::NEG_INFINITY;
        for (idx, &prob) in self.probabilities.iter().enumerate() {
            if prob > best_prob {
                best_prob = prob;
                best_idx = idx as u32;
            }
        }
        best_idx
    }

    /// Inverts a uniform draw $U^{\text{post}}_t \in [0, 1)$ against $\mathbb{P}[J_t = n \mid y_t]$
    /// over $0 \le n \le N_t$, guaranteeing that zero-probability bins are never selected even under
    /// 1-ULP cumulative rounding deficits.
    ///
    /// # Errors
    ///
    /// Returns [`SimulationError::InvalidExogenousState`] if `u_closed0_open1` is outside `[0, 1)`,
    /// if `probabilities.len() != certified_max_jumps as usize + 1`, if any probability entry is
    /// negative or non-finite, or if total positive mass is zero, and
    /// [`SimulationError::NonFiniteArithmetic`] if cumulative mass overflows finite `f64`.
    pub fn invert_cdf(&self, u_closed0_open1: f64) -> Result<u32, SimulationError> {
        if !u_closed0_open1.is_finite() || !(0.0..1.0).contains(&u_closed0_open1) {
            return Err(invalid("posterior CDF uniform must be finite in [0, 1)"));
        }
        if self.probabilities.len() != (self.certified_max_jumps as usize) + 1 {
            return Err(invalid(
                "posterior probability table length must equal certified_max_jumps + 1",
            ));
        }
        let mut cdf = 0.0_f64;
        let mut last_positive = None;
        for (idx, &prob) in self.probabilities.iter().enumerate() {
            if !prob.is_finite() || prob < 0.0 {
                return Err(invalid(
                    "posterior probabilities must be finite and non-negative",
                ));
            }
            if prob > 0.0 {
                let jump_idx = idx as u32;
                last_positive = Some(jump_idx);
                cdf += prob;
                if u_closed0_open1 < cdf {
                    return Ok(jump_idx);
                }
            }
        }
        last_positive.ok_or_else(|| invalid("posterior probability table has zero total mass"))
    }
}

#[derive(Debug, Clone, Copy)]
struct ConditionedAiMoments {
    step_years: f64,
    base_ai_mean: f64,
    base_ai_variance: f64,
}

fn evaluate_conditioned_posterior_and_moments(
    config: &ExogenousFactorsConfig,
    step_hours: f64,
    observed_ai_log_return: f64,
    path_index: u64,
    step_index: u64,
) -> Result<(ConditionedJumpPosterior, ConditionedAiMoments), SimulationError> {
    if !(step_hours > 0.0 && step_hours <= HOURS_PER_DAY) {
        return Err(SimulationError::InvalidStepDurationHours { step_hours });
    }
    validate_conditioned_config(config)?;
    if !observed_ai_log_return.is_finite() {
        return Err(invalid("observed AI log return must be finite"));
    }
    let step_years = step_hours / HOURS_PER_YEAR;
    if step_years == 0.0 {
        return Err(arithmetic("step duration underflow in years"));
    }
    let sigma_f = config.ai_equity_vol_annual;
    let base_ai_variance = finite(sigma_f * sigma_f * step_years, "AI diffusion step variance")?;
    let two_base_var = finite(2.0 * base_ai_variance, "2*AI diffusion step variance")?;
    let two_pi_base_var = finite(TAU * base_ai_variance, "2*pi*AI diffusion step variance")?;
    if two_base_var <= 0.0 {
        return Err(arithmetic("AI diffusion step variance underflow"));
    }
    let beta = config.ai_cojump_beta;
    let mu_j = config.jump_mean_log_btc;
    let sigma_j = config.jump_std_log_btc;
    let beta_sigma_j = finite(beta * sigma_j, "scaled AI jump std")?;
    let kappa_j_ai = finite(
        libm::expm1(finite(
            beta * mu_j + 0.5 * beta_sigma_j * beta_sigma_j,
            "AI jump moment exponent",
        )?),
        "AI jump compensator",
    )?;
    let lambda = config.jump_intensity_per_year;
    let a_f = finite(
        config.ai_equity_drift_annual - 0.5 * sigma_f * sigma_f - lambda * kappa_j_ai,
        "compensated AI log drift",
    )?;
    let base_ai_mean = finite(a_f * step_years, "AI step drift")?;
    let moments = ConditionedAiMoments {
        step_years,
        base_ai_mean,
        base_ai_variance,
    };
    let lambda_step = finite(lambda * step_years, "step jump intensity")?;
    if lambda > 0.0 && lambda_step == 0.0 {
        return Err(arithmetic("step jump intensity underflow"));
    }
    if lambda_step == 0.0 {
        return Ok((
            ConditionedJumpPosterior {
                certified_max_jumps: 0,
                probabilities: vec![1.0],
                prior_jump_ge_1_prob: 0.0,
                posterior_jump_ge_1_prob: 0.0,
                retained_log_evidence: 0.0,
                tail_bound_log_evidence: f64::NEG_INFINITY,
                omitted_tail_mass_upper_bound: 0.0,
            },
            moments,
        ));
    }

    let tol = config.posterior_jump_tail_mass_tol;
    let log_tol_odds = finite(
        libm::log(tol) - libm::log1p(-tol),
        "posterior tail log-odds tolerance",
    )?;
    let half_ln_two_pi_base_var = 0.5 * libm::log(two_pi_base_var);
    let prior_jump_ge_1_prob = (-libm::expm1(-lambda_step)).clamp(0.0, 1.0);
    let step_jump_mean_ai = finite(beta * mu_j, "AI per-jump mean")?;
    let step_jump_var_ai = finite(beta_sigma_j * beta_sigma_j, "AI per-jump variance")?;

    let mut log_weights = Vec::new();
    let mut max_ell = f64::NEG_INFINITY;

    for n in 0..=u64::from(config.max_posterior_jump_count) {
        let nf = n as f64;
        let m_fn = finite(base_ai_mean + nf * step_jump_mean_ai, "conditional AI mean")?;
        let v_fn = finite(
            base_ai_variance + nf * step_jump_var_ai,
            "conditional AI variance",
        )?;
        let two_pi_v_fn = finite(TAU * v_fn, "2*pi*conditional AI variance")?;
        let two_v_fn = finite(2.0 * v_fn, "2*conditional AI variance")?;
        let diff = finite(observed_ai_log_return - m_fn, "AI return residual")?;
        let z_scaled = diff / libm::sqrt(two_v_fn);
        let half_z_sq = z_scaled * z_scaled;
        let ln_pois = log_poisson_pmf_cancellation_free(n, lambda_step);
        let ell_n = ln_pois - 0.5 * libm::log(two_pi_v_fn) - half_z_sq;
        log_weights.push(ell_n);
        max_ell = max_ell.max(ell_n);

        let ratio = lambda_step / (nf + 2.0);
        if ratio < 1.0 && max_ell.is_finite() {
            let scaled_sum_exp: f64 = log_weights
                .iter()
                .map(|&ell| libm::exp(ell - max_ell))
                .sum();
            let ln_a_n = finite(
                max_ell + libm::log(scaled_sum_exp),
                "retained posterior log-evidence",
            )?;
            let ln_pois_next = log_poisson_pmf_cancellation_free(n + 1, lambda_step);
            let ln_b_bar_n = finite(
                ln_pois_next - libm::log1p(-ratio) - half_ln_two_pi_base_var,
                "posterior geometric tail log-bound",
            )?;
            let log_tail_odds = ln_b_bar_n - ln_a_n;
            if log_tail_odds <= log_tol_odds {
                let probabilities: Vec<f64> = log_weights
                    .iter()
                    .map(|&ell| libm::exp(ell - ln_a_n))
                    .collect();
                let posterior_jump_ge_1_prob = probabilities[1..]
                    .iter()
                    .copied()
                    .sum::<f64>()
                    .clamp(0.0, 1.0);
                let tail_odds = libm::exp(log_tail_odds);
                let omitted_tail_mass_upper_bound = tail_odds / (1.0 + tail_odds);
                return Ok((
                    ConditionedJumpPosterior {
                        certified_max_jumps: n as u32,
                        probabilities,
                        prior_jump_ge_1_prob,
                        posterior_jump_ge_1_prob,
                        retained_log_evidence: ln_a_n,
                        tail_bound_log_evidence: ln_b_bar_n,
                        omitted_tail_mass_upper_bound,
                    },
                    moments,
                ));
            }
        }
    }

    Err(SimulationError::PosteriorJumpTruncationExceeded {
        path_index,
        step_index,
        max_posterior_jump_count: config.max_posterior_jump_count,
    })
}

/// Evaluates the per-observation tolerance-certified conjugate Poisson-Gaussian jump-count
/// posterior $\mathbb{P}[J_t = n \mid \Delta \ln F^{\text{obs}}_t = y_t]$ (`CONCEPT.md` §4.1,
/// Gate `M3.1`).
///
/// # Guarantees
///
/// - When $\Lambda_J = \lambda_J \Delta t_{\text{yr}} = 0$, returns $N_t = 0$ with
///   $\mathbb{P}[J_t = 0 \mid y_t] = 1$ and zero omitted posterior mass.
/// - When $\Lambda_J > 0$, sequentially expands $n = 0, 1, \dots, N_{J,\max}$ in log-space without
///   `1 - CDF` cancellation and selects the smallest $N_t$ satisfying $N_t + 2 > \Lambda_J$ and
///   $\ln \overline{B}_{N_t} - \ln A_{N_t}(y_t) \le \ln\bigl(\varepsilon_{\text{jump,tail}} / (1 - \varepsilon_{\text{jump,tail}})\bigr)$.
///
/// # Caller requirements
///
/// Supply validated `ExogenousFactorsConfig` with `max_posterior_jump_count >= 1` and
/// `posterior_jump_tail_mass_tol` in `(0, 1)`, `step_hours` in `(0, 24]`, and finite
/// `observed_ai_log_return`.
///
/// # Errors
///
/// Returns [`SimulationError::InvalidStepDurationHours`] on invalid `step_hours`,
/// [`SimulationError::InvalidExogenousState`] on invalid configuration or non-finite observation,
/// [`SimulationError::NonFiniteArithmetic`] on intermediate overflow or step-variance underflow, and
/// [`SimulationError::PosteriorJumpTruncationExceeded`] when `max_posterior_jump_count` is reached
/// without certifying `posterior_jump_tail_mass_tol`.
///
/// # Cancellation and commit point
///
/// Pure, synchronous, and free of PRNG draws or shared state mutation.
///
/// # Non-guarantees
///
/// Does not draw jump marks, Brownian-bridge excursions, or BTC shocks; call
/// [`advance_stage0_conditioned_step`] to advance Stage 0 under $K_{m,0,n}$.
///
/// # Examples
///
/// ```
/// use powsec_core::scenario::ExogenousFactorsConfig;
/// use powsec_core::stage0::evaluate_conditioned_jump_posterior;
///
/// let cfg = ExogenousFactorsConfig {
///     btc_drift_annual: 0.0,
///     btc_vol_annual: 0.62,
///     ai_equity_drift_annual: 0.04,
///     ai_equity_vol_annual: 0.55,
///     correlation_btc_ai_equity: 0.58,
///     jump_intensity_per_year: 4.0,
///     jump_mean_log_btc: -0.09,
///     jump_std_log_btc: 0.07,
///     ai_cojump_beta: 0.75,
///     max_posterior_jump_count: 64,
///     posterior_jump_tail_mass_tol: 1.0e-12,
///     unconditional_poisson_log_tail: -900.0,
/// };
/// let post = evaluate_conditioned_jump_posterior(&cfg, 1.0, -0.03, 0, 0)?;
/// assert_eq!(post.certified_max_jumps, 4);
/// assert!((post.posterior_jump_ge_1_prob - 0.94816).abs() < 5.0e-6);
/// # Ok::<(), powsec_core::rng::SimulationError>(())
/// ```
pub fn evaluate_conditioned_jump_posterior(
    config: &ExogenousFactorsConfig,
    step_hours: f64,
    observed_ai_log_return: f64,
    path_index: u64,
    step_index: u64,
) -> Result<ConditionedJumpPosterior, SimulationError> {
    let (posterior, _) = evaluate_conditioned_posterior_and_moments(
        config,
        step_hours,
        observed_ai_log_return,
        path_index,
        step_index,
    )?;
    Ok(posterior)
}

fn sample_bridge_given_jump_marks(
    cfg: &ExogenousFactorsConfig,
    step_years: f64,
    diffusion: f64,
    marks: &[f64],
    u_bridge: f64,
    rng: &mut StepStageRng,
) -> Result<f64, SimulationError> {
    if marks.is_empty() {
        return evaluate_jump_segmented_brownian_bridge(
            diffusion,
            cfg.btc_vol_annual,
            step_years,
            &[],
            &[],
            &[u_bridge],
        );
    }
    let mut times = Vec::with_capacity(marks.len());
    for _ in marks {
        times.push(rng.sample_uniform_closed0_open1()?);
    }
    times.sort_unstable_by(f64::total_cmp);
    let jumps: Vec<(f64, f64)> = times.into_iter().zip(marks.iter().copied()).collect();
    let mut normals = Vec::with_capacity(jumps.len());
    for _ in &jumps {
        normals.push(rng.sample_standard_normal()?);
    }
    let mut uniforms = Vec::with_capacity(jumps.len() + 1);
    uniforms.push(u_bridge);
    for _ in &jumps {
        uniforms.push(rng.sample_uniform_open0_closed1()?);
    }
    evaluate_jump_segmented_brownian_bridge(
        diffusion,
        cfg.btc_vol_annual,
        step_years,
        &jumps,
        &normals,
        &uniforms,
    )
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
    // Never allocate from an unchecked Poisson count: each mark first consumes budget.
    let mut marks = Vec::new();
    let mut sum = 0.0;
    for _ in 0..jump_count {
        let size = cfg.jump_mean_log_btc + cfg.jump_std_log_btc * rng.sample_standard_normal()?;
        sum = finite(sum + size, "compound BTC log jump")?;
        marks.push(size);
    }
    let low = sample_bridge_given_jump_marks(cfg, step_years, diffusion, &marks, u_bridge, rng)?;
    Ok((sum, low))
}

fn sample_conditioned_jump_marks(
    cfg: &ExogenousFactorsConfig,
    moments: ConditionedAiMoments,
    observed_ai_log_return: f64,
    jump_count: u32,
    rng: &mut StepStageRng,
) -> Result<(f64, Vec<f64>), SimulationError> {
    if jump_count == 0 {
        return Ok((0.0, Vec::new()));
    }
    let nf = f64::from(jump_count);
    let beta = cfg.ai_cojump_beta;
    let mu_j = cfg.jump_mean_log_btc;
    let sigma_j = cfg.jump_std_log_btc;
    let beta_sigma_j = finite(beta * sigma_j, "scaled AI jump std")?;
    let m_fn = finite(
        moments.base_ai_mean + nf * beta * mu_j,
        "conditional AI mean",
    )?;
    let v_fn = finite(
        moments.base_ai_variance + nf * (beta_sigma_j * beta_sigma_j),
        "conditional AI variance",
    )?;
    let diff = finite(observed_ai_log_return - m_fn, "AI return residual")?;
    let n_sigma_j_sq = finite(nf * sigma_j * sigma_j, "prior jump-sum variance")?;
    let mu_post = finite(
        nf * mu_j + (n_sigma_j_sq * beta / v_fn) * diff,
        "posterior jump-sum mean",
    )?;
    let var_post = finite(
        n_sigma_j_sq * (moments.base_ai_variance / v_fn),
        "posterior jump-sum variance",
    )?;
    let z_sum = rng.sample_standard_normal()?;
    let s_y = finite(
        mu_post + libm::sqrt(var_post) * z_sum,
        "posterior BTC log-jump sum",
    )?;
    if jump_count == 1 {
        return Ok((s_y, vec![s_y]));
    }
    let mut raw_draws = Vec::new();
    let mut raw_sum = 0.0;
    for _ in 0..jump_count {
        let tilde = finite(
            sigma_j * rng.sample_standard_normal()?,
            "exchangeable jump innovation",
        )?;
        raw_sum = finite(raw_sum + tilde, "exchangeable jump innovation sum")?;
        raw_draws.push(tilde);
    }
    let raw_mean = raw_sum / nf;
    let per_jump_mean = s_y / nf;
    let mut marks = Vec::with_capacity(raw_draws.len());
    for tilde in raw_draws {
        marks.push(finite(
            per_jump_mean + (tilde - raw_mean),
            "conditioned BTC jump mark",
        )?);
    }
    Ok((s_y, marks))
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

/// Advances Stage 0 by one step under the `M3` Regime 2 conditional law given realized
/// $\Delta \ln F^{\text{obs}}_t = y_t$ and returns both the step output and certified jump
/// posterior (`CONCEPT.md` §§3.1 Table 2, 4.1; Gate `M3.1`).
///
/// # Guarantees
///
/// - Certifies per-observation omitted conditional posterior mass within
///   `config.posterior_jump_tail_mass_tol` before drawing from `rng`, returning
///   [`SimulationError::PosteriorJumpTruncationExceeded`] deterministically if `max_posterior_jump_count`
///   cannot certify.
/// - Consumes stream $K_{m,0,n}$ in the exact Table 2 schedule
///   $(\epsilon_{1,t}, U^{\text{post}}_t, U^{\text{bridge}}_t)$ (`8` words at $J_t = 0$), followed
///   for $J_t = n \ge 1$ by $Z_{S,t}$, exchangeable split innovations $\tilde{Y}_{1..n}$ (when
///   $n \ge 2$), jump times $V_{1..n}$, interior bridge normals $Z^{\text{seg}}_{1..n}$, and segment
///   uniforms $U^{\text{seg}}_{2..n+1}$.
/// - Commits `state.ai_equity_factor = opening * exp(observed_ai_log_return)` only on success.
///
/// # Caller requirements
///
/// Pass the step's Stage 0 [`StepStageRng`], validated [`ExogenousFactorsConfig`], positive finite
/// `opening_btc_price_usd` and `prev_exo_btc_price_usd`, `step_hours` in `(0, 24]`, and finite
/// `observed_ai_log_return`.
///
/// # Errors
///
/// Returns [`SimulationError`] on stream stage mismatch, posterior truncation failure, RNG word
/// budget exhaustion, invalid duration/state/configuration, non-finite arithmetic, or BTC/AI level
/// overflow or underflow.
///
/// # Cancellation and commit point
///
/// Synchronous. Posterior certification and input checks run before any PRNG draw; `state` mutates
/// only at the final commit point after all checks succeed.
///
/// # Non-guarantees
///
/// Does not settle Engine 5 liquidity impact or commit post-impact BTC prices.
///
/// # Examples
///
/// ```
/// use powsec_core::rng::{RngStageId, SimulationError, StepStageRng};
/// use powsec_core::scenario::ExogenousFactorsConfig;
/// use powsec_core::stage0::{Stage0State, advance_stage0_conditioned_step_with_posterior};
///
/// # fn example(config: &ExogenousFactorsConfig) -> Result<(), SimulationError> {
/// let mut rng = StepStageRng::new(&[7; 32], 0, RngStageId::Stage0Exogenous, 0, 1024);
/// let mut state = Stage0State::new();
/// let (step, post) = advance_stage0_conditioned_step_with_posterior(
///     config, &mut state, 90_000.0, 90_000.0, 1.0, -0.03, &mut rng,
/// )?;
/// assert_eq!(step.ai_equity_log_return, -0.03);
/// assert!(step.jump_count <= u64::from(post.certified_max_jumps));
/// # Ok(()) }
/// ```
pub fn advance_stage0_conditioned_step_with_posterior(
    config: &ExogenousFactorsConfig,
    state: &mut Stage0State,
    opening_btc_price_usd: f64,
    prev_exo_btc_price_usd: f64,
    step_hours: f64,
    observed_ai_log_return: f64,
    rng: &mut StepStageRng,
) -> Result<(Stage0StepOutput, ConditionedJumpPosterior), SimulationError> {
    rng.ensure_stage(RngStageId::Stage0Exogenous)?;
    let (posterior, moments) = evaluate_conditioned_posterior_and_moments(
        config,
        step_hours,
        observed_ai_log_return,
        rng.path_index(),
        rng.step_index(),
    )?;
    if !opening_btc_price_usd.is_finite()
        || opening_btc_price_usd <= 0.0
        || !prev_exo_btc_price_usd.is_finite()
        || prev_exo_btc_price_usd <= 0.0
    {
        return Err(invalid("BTC marks must be finite and positive"));
    }
    state.validate()?;

    let start_words = rng.words_consumed();
    let eps1 = rng.sample_standard_normal()?;
    let u_post = rng.sample_uniform_closed0_open1()?;
    let u_bridge = rng.sample_uniform_open0_closed1()?;
    let jump_count = posterior.invert_cdf(u_post)?;

    let (cumulative_btc_log_jump, marks) =
        sample_conditioned_jump_marks(config, moments, observed_ai_log_return, jump_count, rng)?;

    let step_years = moments.step_years;
    let root_dt = libm::sqrt(step_years);
    let sigma_f = config.ai_equity_vol_annual;
    let sigma_p = config.btc_vol_annual;
    let beta = config.ai_cojump_beta;
    let rho = config.correlation_btc_ai_equity;
    let lambda = config.jump_intensity_per_year;
    let mu_j = config.jump_mean_log_btc;
    let sigma_j = config.jump_std_log_btc;
    let kappa_j = finite(
        libm::expm1(finite(
            mu_j + 0.5 * sigma_j * sigma_j,
            "BTC jump moment exponent",
        )?),
        "BTC jump compensator",
    )?;

    let z_obs_f = finite(
        (observed_ai_log_return - moments.base_ai_mean - beta * cumulative_btc_log_jump)
            / (sigma_f * root_dt),
        "observed AI standardized innovation",
    )?;
    let one_minus_rho_sq = ((1.0 - rho) * (1.0 + rho)).max(0.0);
    let z_p = finite(
        rho * z_obs_f + libm::sqrt(one_minus_rho_sq) * eps1,
        "conditioned BTC Gaussian innovation",
    )?;
    let diffusive_btc_log_increment = finite(
        (config.btc_drift_annual - 0.5 * sigma_p * sigma_p - lambda * kappa_j) * step_years
            + sigma_p * root_dt * z_p,
        "conditioned BTC diffusion increment",
    )?;
    let exo_btc_log_return = finite(
        diffusive_btc_log_increment + cumulative_btc_log_jump,
        "conditioned exogenous BTC log return",
    )?;
    let bridge_low = sample_bridge_given_jump_marks(
        config,
        step_years,
        diffusive_btc_log_increment,
        &marks,
        u_bridge,
        rng,
    )?;
    let intra_step_log_minimum = bridge_low.min(exo_btc_log_return);

    let opening_ai_equity_factor = state.ai_equity_factor;
    let ai_equity_log_return = observed_ai_log_return;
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
    Ok((
        Stage0StepOutput {
            opening_btc_price_usd,
            exo_btc_log_return,
            exo_btc_price_usd,
            non_overlapping_exo_btc_log_return,
            opening_ai_equity_factor,
            ai_equity_log_return,
            closing_ai_equity_factor,
            jump_count: u64::from(jump_count),
            cumulative_btc_log_jump,
            diffusive_btc_log_increment,
            intra_step_log_minimum,
            intra_step_relative_drawdown,
            rng_words_consumed,
        },
        posterior,
    ))
}

/// Advances Stage 0 by one step under the `M3` Regime 2 conditional law given realized
/// $\Delta \ln F^{\text{obs}}_t = y_t$ (`CONCEPT.md` §4.1, Gate `M3.1`).
///
/// Convenience wrapper around [`advance_stage0_conditioned_step_with_posterior`] returning only
/// [`Stage0StepOutput`].
///
/// # Errors
///
/// Propagates all errors from [`advance_stage0_conditioned_step_with_posterior`].
///
/// # Examples
///
/// ```
/// use powsec_core::rng::{RngStageId, SimulationError, StepStageRng};
/// use powsec_core::scenario::ExogenousFactorsConfig;
/// use powsec_core::stage0::{Stage0State, advance_stage0_conditioned_step};
///
/// # fn example(config: &ExogenousFactorsConfig) -> Result<(), SimulationError> {
/// let mut rng = StepStageRng::new(&[0; 32], 0, RngStageId::Stage0Exogenous, 0, 1024);
/// let mut state = Stage0State::new();
/// let step = advance_stage0_conditioned_step(
///     config, &mut state, 90_000.0, 90_000.0, 1.0, -0.01, &mut rng,
/// )?;
/// assert_eq!(state.ai_equity_factor, step.closing_ai_equity_factor);
/// # Ok(()) }
/// ```
pub fn advance_stage0_conditioned_step(
    config: &ExogenousFactorsConfig,
    state: &mut Stage0State,
    opening_btc_price_usd: f64,
    prev_exo_btc_price_usd: f64,
    step_hours: f64,
    observed_ai_log_return: f64,
    rng: &mut StepStageRng,
) -> Result<Stage0StepOutput, SimulationError> {
    advance_stage0_conditioned_step_with_posterior(
        config,
        state,
        opening_btc_price_usd,
        prev_exo_btc_price_usd,
        step_hours,
        observed_ai_log_return,
        rng,
    )
    .map(|(step, _)| step)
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

    fn baseline_m3_config() -> ExogenousFactorsConfig {
        ExogenousFactorsConfig {
            btc_drift_annual: 0.0,
            btc_vol_annual: 0.62,
            ai_equity_drift_annual: 0.04,
            ai_equity_vol_annual: 0.55,
            correlation_btc_ai_equity: 0.58,
            jump_intensity_per_year: 4.0,
            jump_mean_log_btc: -0.09,
            jump_std_log_btc: 0.07,
            ai_cojump_beta: 0.75,
            max_posterior_jump_count: 64,
            posterior_jump_tail_mass_tol: 1.0e-12,
            unconditional_poisson_log_tail: -900.0,
        }
    }

    #[test]
    fn conditioned_posterior_matches_normative_benchmarks_and_zero_rate()
    -> Result<(), SimulationError> {
        // Zero intensity returns exact degenerate N_t = 0 posterior with zero omitted mass.
        let zero_cfg = ExogenousFactorsConfig {
            jump_intensity_per_year: 0.0,
            ..baseline_m3_config()
        };
        let zero_post = evaluate_conditioned_jump_posterior(&zero_cfg, 1.0, -0.03, 0, 0)?;
        assert_eq!(zero_post.certified_max_jumps, 0);
        assert_eq!(zero_post.probabilities, vec![1.0]);
        assert_eq!(zero_post.prior_jump_ge_1_prob, 0.0);
        assert_eq!(zero_post.posterior_jump_ge_1_prob, 0.0);
        assert_eq!(zero_post.retained_log_evidence, 0.0);
        assert_eq!(zero_post.tail_bound_log_evidence, f64::NEG_INFINITY);
        assert_eq!(zero_post.omitted_tail_mass_upper_bound, 0.0);
        assert_eq!(zero_post.mode_jump_count(), 0);

        // Benchmark (a): baseline-bitcoin-2026.json at dt_h = 1, y_t = -0.03.
        let base_cfg = baseline_m3_config();
        let post_a = evaluate_conditioned_jump_posterior(&base_cfg, 1.0, -0.03, 0, 0)?;
        assert_eq!(post_a.certified_max_jumps, 4);
        assert_eq!(post_a.probabilities.len(), 5);
        assert_eq!(post_a.mode_jump_count(), 1);
        assert!(libm::fabs(post_a.prior_jump_ge_1_prob - 0.000_456_516_769_061_282) < 1.0e-15);
        assert!(libm::fabs(post_a.posterior_jump_ge_1_prob - 0.948_159_863_305_973) < 1.0e-14);
        assert!(post_a.omitted_tail_mass_upper_bound <= base_cfg.posterior_jump_tail_mass_tol);
        assert!(post_a.omitted_tail_mass_upper_bound < 5.0e-15);
        let expected_odds =
            libm::exp(post_a.tail_bound_log_evidence - post_a.retained_log_evidence);
        assert!(
            libm::fabs(
                post_a.omitted_tail_mass_upper_bound - expected_odds / (1.0 + expected_odds)
            ) < 1.0e-20
        );

        // Setting beta_{J,AI} = 0 recovers the exact truncated Poisson prior over 0..=4.
        let beta0_cfg = ExogenousFactorsConfig {
            ai_cojump_beta: 0.0,
            ..base_cfg
        };
        let post_beta0 = evaluate_conditioned_jump_posterior(&beta0_cfg, 1.0, -0.03, 0, 0)?;
        assert_eq!(post_beta0.certified_max_jumps, 4);
        let lambda_step = beta0_cfg.jump_intensity_per_year / HOURS_PER_YEAR;
        let pois_weights: Vec<f64> = (0..=4_u64)
            .map(|n| libm::exp(log_poisson_pmf_cancellation_free(n, lambda_step)))
            .collect();
        let pois_total: f64 = pois_weights.iter().sum();
        for (n, &prob) in post_beta0.probabilities.iter().enumerate() {
            assert!(libm::fabs(prob - pois_weights[n] / pois_total) < 1.0e-15);
        }
        assert!(
            libm::fabs(post_beta0.posterior_jump_ge_1_prob - post_a.prior_jump_ge_1_prob) < 1.0e-15
        );

        // Benchmark (b): rare observation with posterior mode n = 17 > 16.
        let dt_yr = 1.0 / HOURS_PER_YEAR;
        let kappa_b = libm::expm1(-0.002);
        let a_f_b = 0.04 - 0.5 * (0.01 * 0.01) - 4.0 * kappa_b;
        let y_b = a_f_b * dt_yr - 0.034;
        let rare_cfg_16 = ExogenousFactorsConfig {
            ai_equity_drift_annual: 0.04,
            ai_equity_vol_annual: 0.01,
            jump_intensity_per_year: 4.0,
            jump_mean_log_btc: -0.002,
            jump_std_log_btc: 0.0,
            ai_cojump_beta: 1.0,
            max_posterior_jump_count: 16,
            posterior_jump_tail_mass_tol: 1.0e-12,
            ..base_cfg
        };
        assert_eq!(
            evaluate_conditioned_jump_posterior(&rare_cfg_16, 1.0, y_b, 7, 42),
            Err(SimulationError::PosteriorJumpTruncationExceeded {
                path_index: 7,
                step_index: 42,
                max_posterior_jump_count: 16,
            })
        );

        let rare_cfg_64 = ExogenousFactorsConfig {
            max_posterior_jump_count: 64,
            ..rare_cfg_16
        };
        let post_b = evaluate_conditioned_jump_posterior(&rare_cfg_64, 1.0, y_b, 7, 42)?;
        assert_eq!(post_b.certified_max_jumps, 19);
        assert_eq!(post_b.mode_jump_count(), 17);
        assert!(post_b.omitted_tail_mass_upper_bound <= 1.40e-14);
        assert!(post_b.omitted_tail_mass_upper_bound <= rare_cfg_64.posterior_jump_tail_mass_tol);
        Ok(())
    }

    #[test]
    fn conditioned_posterior_enforces_domain_ratio_and_underflow_guards()
    -> Result<(), SimulationError> {
        let base = baseline_m3_config();
        let cap_err = Err(invalid(
            "posterior jump cap must be positive and tail tolerance in (0, 1)",
        ));
        assert_eq!(
            evaluate_conditioned_jump_posterior(
                &ExogenousFactorsConfig {
                    max_posterior_jump_count: 0,
                    ..base
                },
                1.0,
                0.0,
                0,
                0,
            ),
            cap_err
        );
        for bad_tol in [
            0.0,
            -1.0e-6,
            1.0,
            1.2,
            f64::NAN,
            f64::INFINITY,
            f64::NEG_INFINITY,
        ] {
            assert_eq!(
                evaluate_conditioned_jump_posterior(
                    &ExogenousFactorsConfig {
                        posterior_jump_tail_mass_tol: bad_tol,
                        ..base
                    },
                    1.0,
                    0.0,
                    0,
                    0,
                ),
                cap_err
            );
        }

        for bad_hours in [0.0, -0.5, 24.000_001, f64::INFINITY] {
            assert_eq!(
                evaluate_conditioned_jump_posterior(&base, bad_hours, 0.0, 0, 0),
                Err(SimulationError::InvalidStepDurationHours {
                    step_hours: bad_hours
                })
            );
        }
        assert!(matches!(
            evaluate_conditioned_jump_posterior(&base, f64::NAN, 0.0, 0, 0),
            Err(SimulationError::InvalidStepDurationHours { step_hours }) if step_hours.is_nan()
        ));
        assert!(evaluate_conditioned_jump_posterior(&base, HOURS_PER_DAY, 0.0, 0, 0).is_ok());

        for bad_y in [f64::NAN, f64::INFINITY, f64::NEG_INFINITY] {
            assert_eq!(
                evaluate_conditioned_jump_posterior(&base, 1.0, bad_y, 0, 0),
                Err(invalid("observed AI log return must be finite"))
            );
        }

        assert_eq!(
            evaluate_conditioned_jump_posterior(&base, f64::from_bits(1), 0.0, 0, 0),
            Err(arithmetic("step duration underflow in years"))
        );
        assert_eq!(
            evaluate_conditioned_jump_posterior(
                &ExogenousFactorsConfig {
                    ai_equity_vol_annual: 1.0e-160,
                    ..base
                },
                1.0,
                0.0,
                0,
                0,
            ),
            Err(arithmetic("AI diffusion step variance underflow"))
        );
        assert_eq!(
            evaluate_conditioned_jump_posterior(
                &ExogenousFactorsConfig {
                    jump_intensity_per_year: f64::from_bits(1),
                    ..base
                },
                1.0,
                0.0,
                0,
                0,
            ),
            Err(arithmetic("step jump intensity underflow"))
        );

        // Exact geometric ratio boundary at n = 1 (lambda_step = 3.0 -> 3 / (1 + 2) = 1.0)
        // and n = 3 (lambda_step = 5.5 -> 5.5 / (3 + 2) = 1.1 >= 1.0, whereas 3 * 2 = 6 > 5.5).
        let high_lambda_cfg = ExogenousFactorsConfig {
            jump_intensity_per_year: 3.0 * 365.0,
            max_posterior_jump_count: 1,
            posterior_jump_tail_mass_tol: 0.99,
            ..base
        };
        assert_eq!(
            evaluate_conditioned_jump_posterior(&high_lambda_cfg, HOURS_PER_DAY, 0.0, 2, 9),
            Err(SimulationError::PosteriorJumpTruncationExceeded {
                path_index: 2,
                step_index: 9,
                max_posterior_jump_count: 1,
            })
        );
        let n3_ratio_cfg = ExogenousFactorsConfig {
            jump_intensity_per_year: 5.5 * 365.0,
            max_posterior_jump_count: 3,
            posterior_jump_tail_mass_tol: 0.999_999,
            ..base
        };
        assert_eq!(
            evaluate_conditioned_jump_posterior(&n3_ratio_cfg, HOURS_PER_DAY, 0.0, 4, 8),
            Err(SimulationError::PosteriorJumpTruncationExceeded {
                path_index: 4,
                step_index: 8,
                max_posterior_jump_count: 3,
            })
        );

        // Exact closed-form check on tail_bound_log_evidence and omitted_tail_mass_upper_bound
        // in the non-degenerate regime where ratio = 0.40 / 2.0 = 0.20 and tail_odds = 0.50.
        let mod_lambda = 0.40 * 365.0;
        let mod_cfg = ExogenousFactorsConfig {
            ai_equity_drift_annual: 0.0,
            ai_equity_vol_annual: 0.50,
            jump_intensity_per_year: mod_lambda,
            jump_mean_log_btc: 0.0,
            jump_std_log_btc: 0.0,
            ai_cojump_beta: 0.0,
            max_posterior_jump_count: 8,
            posterior_jump_tail_mass_tol: 0.45,
            ..base
        };
        let dt_day = HOURS_PER_DAY / HOURS_PER_YEAR;
        let base_var_mod = 0.25 * dt_day;
        let y_mod = -0.5 * 0.25 * dt_day;
        let post_mod = evaluate_conditioned_jump_posterior(&mod_cfg, HOURS_PER_DAY, y_mod, 0, 0)?;
        assert_eq!(post_mod.certified_max_jumps, 0);
        let expected_ln_a0 = -0.40 - 0.5 * libm::log(TAU * base_var_mod);
        let expected_ln_b0 = -0.40 + libm::log(0.40)
            - libm::log1p(-0.40 / 2.0)
            - 0.5 * libm::log(TAU * base_var_mod);
        let expected_tail_odds = libm::exp(expected_ln_b0 - expected_ln_a0);
        let expected_omitted_ub = expected_tail_odds / (1.0 + expected_tail_odds);
        assert!(libm::fabs(post_mod.retained_log_evidence - expected_ln_a0) < 1.0e-14);
        assert!(libm::fabs(post_mod.tail_bound_log_evidence - expected_ln_b0) < 1.0e-14);
        assert!(libm::fabs(post_mod.omitted_tail_mass_upper_bound - expected_omitted_ub) < 1.0e-15);

        // Exact log-odds equality boundary and zero-likelihood (ell_0 = -inf -> ell_1 finite, and all -inf).
        let exact_post = evaluate_conditioned_jump_posterior(&base, 1.0, -0.03, 0, 0)?;
        let post_at_n3 = evaluate_conditioned_jump_posterior(
            &ExogenousFactorsConfig {
                max_posterior_jump_count: 3,
                posterior_jump_tail_mass_tol: 0.5,
                ..base
            },
            1.0,
            -0.03,
            0,
            0,
        )?;
        assert!(post_at_n3.certified_max_jumps <= 3);
        let exact_bound_at_3 = evaluate_conditioned_jump_posterior(
            &ExogenousFactorsConfig {
                max_posterior_jump_count: 3,
                posterior_jump_tail_mass_tol: exact_post.omitted_tail_mass_upper_bound,
                ..base
            },
            1.0,
            -0.03,
            0,
            0,
        );
        assert!(exact_bound_at_3.is_err());
        let exact_bound_at_4 = evaluate_conditioned_jump_posterior(
            &ExogenousFactorsConfig {
                max_posterior_jump_count: 4,
                posterior_jump_tail_mass_tol: exact_post.omitted_tail_mass_upper_bound,
                ..base
            },
            1.0,
            -0.03,
            0,
            0,
        )?;
        assert_eq!(exact_bound_at_4.certified_max_jumps, 4);

        // Case where ell_0 underflows to -inf (w_0 = 0) while n = 1 has exact zero residual (ell_1 finite),
        // followed by case where all n <= cap underflow to -inf.
        let dt_yr = 1.0 / HOURS_PER_YEAR;
        let sharp_cfg = ExogenousFactorsConfig {
            ai_equity_drift_annual: 0.0,
            ai_equity_vol_annual: 1.0e-4,
            jump_intensity_per_year: 4.0,
            jump_mean_log_btc: -0.25,
            jump_std_log_btc: 0.0,
            ai_cojump_beta: 1.0,
            max_posterior_jump_count: 8,
            posterior_jump_tail_mass_tol: 1.0e-12,
            ..base
        };
        let kappa_sharp = libm::expm1(-0.25);
        let a_f_sharp = -0.5 * 1.0e-8 - 4.0 * kappa_sharp;
        let y_one_jump = a_f_sharp * dt_yr - 0.25;
        let post_sharp = evaluate_conditioned_jump_posterior(&sharp_cfg, 1.0, y_one_jump, 0, 0)?;
        assert_eq!(post_sharp.probabilities[0], 0.0);
        assert_eq!(post_sharp.mode_jump_count(), 1);
        assert!((post_sharp.probabilities[1] - 1.0).abs() < 1.0e-15);

        assert_eq!(
            evaluate_conditioned_jump_posterior(&sharp_cfg, 1.0, -50.0, 3, 5),
            Err(SimulationError::PosteriorJumpTruncationExceeded {
                path_index: 3,
                step_index: 5,
                max_posterior_jump_count: 8,
            })
        );
        Ok(())
    }

    #[test]
    fn posterior_mode_and_invert_cdf_handle_ties_boundaries_and_trailing_zeros()
    -> Result<(), SimulationError> {
        let tie_post = ConditionedJumpPosterior {
            certified_max_jumps: 2,
            probabilities: vec![0.25, 0.375, 0.375],
            prior_jump_ge_1_prob: 0.75,
            posterior_jump_ge_1_prob: 0.75,
            retained_log_evidence: 0.0,
            tail_bound_log_evidence: -40.0,
            omitted_tail_mass_upper_bound: 0.0,
        };
        assert_eq!(tie_post.mode_jump_count(), 1);
        assert_eq!(tie_post.invert_cdf(0.0)?, 0);
        assert_eq!(tie_post.invert_cdf(0.25)?, 1);
        assert_eq!(tie_post.invert_cdf(0.625)?, 2);

        // Trailing zero-probability bin is never chosen when prior bins sum to 1 - 1 ULP.
        let deficit_post = ConditionedJumpPosterior {
            certified_max_jumps: 3,
            probabilities: vec![0.5, 0.0, 0.5 - f64::EPSILON, 0.0],
            prior_jump_ge_1_prob: 0.5,
            posterior_jump_ge_1_prob: 0.5,
            retained_log_evidence: 0.0,
            tail_bound_log_evidence: -40.0,
            omitted_tail_mass_upper_bound: 0.0,
        };
        assert_eq!(deficit_post.invert_cdf(1.0 - 0.5 * f64::EPSILON)?, 2);

        let u_err = Err(invalid("posterior CDF uniform must be finite in [0, 1)"));
        for bad_u in [-0.01, 1.0, 1.5, f64::NAN, f64::INFINITY, f64::NEG_INFINITY] {
            assert_eq!(tie_post.invert_cdf(bad_u), u_err);
        }

        let len_mismatch = ConditionedJumpPosterior {
            certified_max_jumps: 3,
            ..tie_post.clone()
        };
        assert_eq!(
            len_mismatch.invert_cdf(0.5),
            Err(invalid(
                "posterior probability table length must equal certified_max_jumps + 1"
            ))
        );

        for bad_prob in [-0.01, f64::NAN, f64::INFINITY] {
            let bad_table = ConditionedJumpPosterior {
                certified_max_jumps: 1,
                probabilities: vec![0.5, bad_prob],
                ..tie_post.clone()
            };
            assert_eq!(
                bad_table.invert_cdf(0.75),
                Err(invalid(
                    "posterior probabilities must be finite and non-negative"
                ))
            );
        }

        let zero_mass = ConditionedJumpPosterior {
            certified_max_jumps: 1,
            probabilities: vec![0.0, 0.0],
            ..tie_post
        };
        assert_eq!(
            zero_mass.invert_cdf(0.0),
            Err(invalid("posterior probability table has zero total mass"))
        );
        Ok(())
    }

    #[test]
    fn conditioned_step_replays_exact_zero_single_and_multi_jump_schedules()
    -> Result<(), SimulationError> {
        let dt_hours = 2.0;
        let dt_years = dt_hours / HOURS_PER_YEAR;
        let root_dt = libm::sqrt(dt_years);

        // 1. Zero-jump conditioned step (8 RNG words: eps1 [4], u_post [2], u_bridge [2]).
        let zero_cfg = ExogenousFactorsConfig {
            jump_intensity_per_year: 0.0,
            btc_drift_annual: 0.15,
            btc_vol_annual: 0.60,
            ai_equity_drift_annual: 0.08,
            ai_equity_vol_annual: 0.45,
            correlation_btc_ai_equity: 0.50,
            ..baseline_m3_config()
        };
        let y0 = -0.012;
        let mut replay0 = stream(10, 64);
        let eps1_0 = replay0.sample_standard_normal()?;
        let _u_post_0 = replay0.sample_uniform_closed0_open1()?;
        let u_bridge_0 = replay0.sample_uniform_open0_closed1()?;
        let a_f0 = zero_cfg.ai_equity_drift_annual
            - 0.5 * zero_cfg.ai_equity_vol_annual * zero_cfg.ai_equity_vol_annual;
        let z_obs_0 = (y0 - a_f0 * dt_years) / (zero_cfg.ai_equity_vol_annual * root_dt);
        let z_p_0 = zero_cfg.correlation_btc_ai_equity * z_obs_0
            + libm::sqrt(1.0 - zero_cfg.correlation_btc_ai_equity.powi(2)) * eps1_0;
        let diff_0 = (zero_cfg.btc_drift_annual - 0.5 * zero_cfg.btc_vol_annual.powi(2)) * dt_years
            + zero_cfg.btc_vol_annual * root_dt * z_p_0;
        let expected_low_0 = brownian_bridge_log_minimum(
            0.0,
            diff_0,
            zero_cfg.btc_vol_annual.powi(2) * dt_years,
            u_bridge_0,
        )?;

        let mut state0 = Stage0State {
            ai_equity_factor: 1.25,
        };
        let out0 = advance_stage0_conditioned_step(
            &zero_cfg,
            &mut state0,
            95_000.0,
            90_000.0,
            dt_hours,
            y0,
            &mut stream(10, 64),
        )?;
        assert_eq!(out0.jump_count, 0);
        assert_eq!(out0.rng_words_consumed, 8);
        assert_eq!(out0.cumulative_btc_log_jump, 0.0);
        assert_eq!(out0.ai_equity_log_return, y0);
        assert_eq!(out0.opening_ai_equity_factor, 1.25);
        assert_eq!(state0.ai_equity_factor, out0.closing_ai_equity_factor);
        assert!(libm::fabs(out0.closing_ai_equity_factor - 1.25 * libm::exp(y0)) < 1.0e-15);
        assert!(libm::fabs(out0.diffusive_btc_log_increment - diff_0) < 1.0e-15);
        assert!(libm::fabs(out0.exo_btc_log_return - diff_0) < 1.0e-15);
        assert!(libm::fabs(out0.exo_btc_price_usd - 95_000.0 * libm::exp(diff_0)) < 1.0e-10);
        assert!(
            libm::fabs(
                out0.non_overlapping_exo_btc_log_return
                    - libm::log(out0.exo_btc_price_usd / 90_000.0)
            ) < 1.0e-15
        );
        assert!(libm::fabs(out0.intra_step_log_minimum - expected_low_0) < 1.0e-15);
        assert!(
            libm::fabs(
                out0.intra_step_relative_drawdown - (-libm::expm1(expected_low_0)).clamp(0.0, 1.0)
            ) < 1.0e-15
        );

        // Singular correlations rho = +/-1 at zero jump rate lock standardized innovations.
        for rho in [-1.0, 1.0] {
            let lock_cfg = ExogenousFactorsConfig {
                btc_drift_annual: 0.25,
                btc_vol_annual: 0.50,
                ai_equity_drift_annual: 0.25,
                ai_equity_vol_annual: 0.50,
                correlation_btc_ai_equity: rho,
                jump_intensity_per_year: 0.0,
                ..baseline_m3_config()
            };
            let mean_step = (0.25 - 0.5 * 0.25) * dt_years;
            let shock = -0.015;
            let out_lock = advance_stage0_conditioned_step(
                &lock_cfg,
                &mut Stage0State::new(),
                100.0,
                100.0,
                dt_hours,
                mean_step + shock,
                &mut stream(0, 8),
            )?;
            assert!(libm::fabs(out_lock.exo_btc_log_return - (mean_step + rho * shock)) < 1.0e-15);
        }

        // 2. Single-jump conditioned step (n = 1 -> 20 RNG words, no exchangeable split draws).
        let single_cfg = ExogenousFactorsConfig {
            btc_drift_annual: 0.05,
            btc_vol_annual: 0.50,
            ai_equity_drift_annual: 0.02,
            ai_equity_vol_annual: 0.02,
            correlation_btc_ai_equity: 0.40,
            jump_intensity_per_year: 6.0,
            jump_mean_log_btc: -0.15,
            jump_std_log_btc: 0.03,
            ai_cojump_beta: 1.2,
            max_posterior_jump_count: 32,
            posterior_jump_tail_mass_tol: 1.0e-12,
            unconditional_poisson_log_tail: -800.0,
        };
        let beta1 = single_cfg.ai_cojump_beta;
        let mu_j1 = single_cfg.jump_mean_log_btc;
        let sigma_j1 = single_cfg.jump_std_log_btc;
        let kappa_j1 = libm::expm1(mu_j1 + 0.5 * sigma_j1 * sigma_j1);
        let kappa_ai1 = libm::expm1(beta1 * mu_j1 + 0.5 * (beta1 * sigma_j1).powi(2));
        let a_f1 = single_cfg.ai_equity_drift_annual
            - 0.5 * single_cfg.ai_equity_vol_annual.powi(2)
            - single_cfg.jump_intensity_per_year * kappa_ai1;
        let y1 = a_f1 * dt_years + beta1 * (mu_j1 - 0.01);

        let mut replay1 = stream(21, 128);
        let eps1_1 = replay1.sample_standard_normal()?;
        let u_post_1 = replay1.sample_uniform_closed0_open1()?;
        let u_bridge_1 = replay1.sample_uniform_open0_closed1()?;
        let post1_expected = evaluate_conditioned_jump_posterior(&single_cfg, dt_hours, y1, 21, 0)?;
        assert_eq!(post1_expected.invert_cdf(u_post_1)?, 1);
        let z_s_1 = replay1.sample_standard_normal()?;
        let t1 = replay1.sample_uniform_closed0_open1()?;
        let bnorm1 = replay1.sample_standard_normal()?;
        let buni1 = replay1.sample_uniform_open0_closed1()?;

        let base_var1 = single_cfg.ai_equity_vol_annual.powi(2) * dt_years;
        let m_f1 = a_f1 * dt_years + beta1 * mu_j1;
        let v_f1 = base_var1 + (beta1 * sigma_j1).powi(2);
        let mu_post_1 = mu_j1 + (sigma_j1 * sigma_j1 * beta1 / v_f1) * (y1 - m_f1);
        let var_post_1 = (sigma_j1 * sigma_j1) * (base_var1 / v_f1);
        let s_y_1 = mu_post_1 + libm::sqrt(var_post_1) * z_s_1;
        let z_obs_1 =
            (y1 - a_f1 * dt_years - beta1 * s_y_1) / (single_cfg.ai_equity_vol_annual * root_dt);
        let z_p_1 = single_cfg.correlation_btc_ai_equity * z_obs_1
            + libm::sqrt(1.0 - single_cfg.correlation_btc_ai_equity.powi(2)) * eps1_1;
        let diff_1 = (single_cfg.btc_drift_annual
            - 0.5 * single_cfg.btc_vol_annual.powi(2)
            - single_cfg.jump_intensity_per_year * kappa_j1)
            * dt_years
            + single_cfg.btc_vol_annual * root_dt * z_p_1;
        let low_1 = evaluate_jump_segmented_brownian_bridge(
            diff_1,
            single_cfg.btc_vol_annual,
            dt_years,
            &[(t1, s_y_1)],
            &[bnorm1],
            &[u_bridge_1, buni1],
        )?
        .min(diff_1 + s_y_1);

        let (out1, post1) = advance_stage0_conditioned_step_with_posterior(
            &single_cfg,
            &mut Stage0State::new(),
            80_000.0,
            80_000.0,
            dt_hours,
            y1,
            &mut stream(21, 128),
        )?;
        assert_eq!(post1, post1_expected);
        assert_eq!(out1.jump_count, 1);
        assert_eq!(out1.rng_words_consumed, 20);
        assert_eq!(out1.rng_words_consumed, replay1.words_consumed());
        assert!(libm::fabs(out1.cumulative_btc_log_jump - s_y_1) < 1.0e-15);
        assert!(libm::fabs(out1.diffusive_btc_log_increment - diff_1) < 1.0e-15);
        assert!(libm::fabs(out1.intra_step_log_minimum - low_1) < 1.0e-15);

        // 3. Multi-jump conditioned step (n = 3 -> 12 + 12*3 = 48 RNG words, exact exchangeable split).
        let multi_cfg = ExogenousFactorsConfig {
            ai_equity_vol_annual: 0.008,
            jump_mean_log_btc: -0.14,
            jump_std_log_btc: 0.015,
            ai_cojump_beta: 1.0,
            ..single_cfg
        };
        let kappa_j3 =
            libm::expm1(multi_cfg.jump_mean_log_btc + 0.5 * multi_cfg.jump_std_log_btc.powi(2));
        let a_f3 = multi_cfg.ai_equity_drift_annual
            - 0.5 * multi_cfg.ai_equity_vol_annual.powi(2)
            - multi_cfg.jump_intensity_per_year * kappa_j3;
        let y3 = a_f3 * dt_years + 3.0 * multi_cfg.jump_mean_log_btc;

        let mut replay3 = stream(33, 256);
        let eps1_3 = replay3.sample_standard_normal()?;
        let u_post_3 = replay3.sample_uniform_closed0_open1()?;
        let u_bridge_3 = replay3.sample_uniform_open0_closed1()?;
        let post3_expected = evaluate_conditioned_jump_posterior(&multi_cfg, dt_hours, y3, 33, 0)?;
        assert_eq!(post3_expected.invert_cdf(u_post_3)?, 3);
        let z_s_3 = replay3.sample_standard_normal()?;
        let mut raw3 = Vec::new();
        for _ in 0..3 {
            raw3.push(multi_cfg.jump_std_log_btc * replay3.sample_standard_normal()?);
        }
        let mut times3 = Vec::new();
        for _ in 0..3 {
            times3.push(replay3.sample_uniform_closed0_open1()?);
        }
        let mut bnorms3 = Vec::new();
        for _ in 0..3 {
            bnorms3.push(replay3.sample_standard_normal()?);
        }
        let mut bunis3 = vec![u_bridge_3];
        for _ in 0..3 {
            bunis3.push(replay3.sample_uniform_open0_closed1()?);
        }
        times3.sort_unstable_by(f64::total_cmp);

        let base_var3 = multi_cfg.ai_equity_vol_annual.powi(2) * dt_years;
        let m_f3 = a_f3 * dt_years + 3.0 * multi_cfg.jump_mean_log_btc;
        let v_f3 = base_var3 + 3.0 * multi_cfg.jump_std_log_btc.powi(2);
        let n_sig_sq3 = 3.0 * multi_cfg.jump_std_log_btc.powi(2);
        let mu_post_3 = 3.0 * multi_cfg.jump_mean_log_btc + (n_sig_sq3 / v_f3) * (y3 - m_f3);
        let var_post_3 = n_sig_sq3 * (base_var3 / v_f3);
        let s_y_3 = mu_post_3 + libm::sqrt(var_post_3) * z_s_3;
        let raw_mean3 = raw3.iter().sum::<f64>() / 3.0;
        let marks3: Vec<f64> = raw3
            .into_iter()
            .map(|r| s_y_3 / 3.0 + (r - raw_mean3))
            .collect();
        let jumps3: Vec<(f64, f64)> = times3.into_iter().zip(marks3).collect();
        let z_obs_3 = (y3 - a_f3 * dt_years - s_y_3) / (multi_cfg.ai_equity_vol_annual * root_dt);
        let z_p_3 = multi_cfg.correlation_btc_ai_equity * z_obs_3
            + libm::sqrt(1.0 - multi_cfg.correlation_btc_ai_equity.powi(2)) * eps1_3;
        let diff_3 = (multi_cfg.btc_drift_annual
            - 0.5 * multi_cfg.btc_vol_annual.powi(2)
            - multi_cfg.jump_intensity_per_year * kappa_j3)
            * dt_years
            + multi_cfg.btc_vol_annual * root_dt * z_p_3;
        let low_3 = evaluate_jump_segmented_brownian_bridge(
            diff_3,
            multi_cfg.btc_vol_annual,
            dt_years,
            &jumps3,
            &bnorms3,
            &bunis3,
        )?
        .min(diff_3 + s_y_3);

        let out3 = advance_stage0_conditioned_step(
            &multi_cfg,
            &mut Stage0State::new(),
            75_000.0,
            80_000.0,
            dt_hours,
            y3,
            &mut stream(33, 256),
        )?;
        assert_eq!(out3.jump_count, 3);
        assert_eq!(out3.rng_words_consumed, 48);
        assert_eq!(out3.rng_words_consumed, replay3.words_consumed());
        assert!(libm::fabs(out3.cumulative_btc_log_jump - s_y_3) < 1.0e-15);
        assert!(libm::fabs(out3.diffusive_btc_log_increment - diff_3) < 1.0e-15);
        assert!(libm::fabs(out3.intra_step_log_minimum - low_3) < 1.0e-15);
        assert!(out3.intra_step_log_minimum <= 0.0_f64.min(out3.exo_btc_log_return));

        // 4. Zero-mean large-dispersion multi-jump step (mu_J = 0, sigma_J = 0.35, low diffusion vol)
        // where opposite-signed exchangeable split marks determine the interior dip minimum directly.
        let disp_cfg = ExogenousFactorsConfig {
            btc_drift_annual: 0.0,
            btc_vol_annual: 1.0e-6,
            ai_equity_drift_annual: 0.0,
            ai_equity_vol_annual: 1.0e-4,
            correlation_btc_ai_equity: 0.0,
            jump_intensity_per_year: 365.0,
            jump_mean_log_btc: 0.0,
            jump_std_log_btc: 0.35,
            ai_cojump_beta: 1.0,
            max_posterior_jump_count: 32,
            posterior_jump_tail_mass_tol: 1.0e-12,
            unconditional_poisson_log_tail: -100.0,
        };
        // Pick a seed where n >= 2 and raw_draws[0] - raw_mean != 0 produces a deep interior excursion.
        let mut found_interior_dip = false;
        for seed_path in 0..64_u64 {
            let mut replay_d = stream(seed_path, 512);
            let eps1_d = replay_d.sample_standard_normal()?;
            let u_post_d = replay_d.sample_uniform_closed0_open1()?;
            let u_bridge_d = replay_d.sample_uniform_open0_closed1()?;
            let post_d =
                evaluate_conditioned_jump_posterior(&disp_cfg, HOURS_PER_DAY, 0.05, seed_path, 0)?;
            let n_d = post_d.invert_cdf(u_post_d)?;
            if n_d < 2 {
                continue;
            }
            let z_s_d = replay_d.sample_standard_normal()?;
            let mut raw_d = Vec::new();
            for _ in 0..n_d {
                raw_d.push(disp_cfg.jump_std_log_btc * replay_d.sample_standard_normal()?);
            }
            let mut times_d = Vec::new();
            for _ in 0..n_d {
                times_d.push(replay_d.sample_uniform_closed0_open1()?);
            }
            let mut bnorms_d = Vec::new();
            for _ in 0..n_d {
                bnorms_d.push(replay_d.sample_standard_normal()?);
            }
            let mut bunis_d = vec![u_bridge_d];
            for _ in 0..n_d {
                bunis_d.push(replay_d.sample_uniform_open0_closed1()?);
            }
            times_d.sort_unstable_by(f64::total_cmp);

            let dt_d = HOURS_PER_DAY / HOURS_PER_YEAR;
            let kappa_d = libm::expm1(0.5 * disp_cfg.jump_std_log_btc.powi(2));
            let a_f_d = -0.5 * disp_cfg.ai_equity_vol_annual.powi(2)
                - disp_cfg.jump_intensity_per_year * kappa_d;
            let base_var_d = disp_cfg.ai_equity_vol_annual.powi(2) * dt_d;
            let nf_d = f64::from(n_d);
            let n_sig_sq_d = nf_d * disp_cfg.jump_std_log_btc.powi(2);
            let v_fn_d = base_var_d + n_sig_sq_d;
            let mu_post_d = (n_sig_sq_d / v_fn_d) * (0.05 - a_f_d * dt_d);
            let var_post_d = n_sig_sq_d * (base_var_d / v_fn_d);
            let s_y_d = mu_post_d + libm::sqrt(var_post_d) * z_s_d;
            let raw_mean_d = raw_d.iter().sum::<f64>() / nf_d;
            let marks_d: Vec<f64> = raw_d
                .iter()
                .map(|&r| s_y_d / nf_d + (r - raw_mean_d))
                .collect();
            let flipped_marks_d: Vec<f64> = raw_d
                .iter()
                .map(|&r| s_y_d / nf_d - (r - raw_mean_d))
                .collect();
            let diff_d = (-0.5 * disp_cfg.btc_vol_annual.powi(2)
                - disp_cfg.jump_intensity_per_year * kappa_d)
                * dt_d
                + disp_cfg.btc_vol_annual * libm::sqrt(dt_d) * eps1_d;
            let jumps_d: Vec<(f64, f64)> = times_d.iter().copied().zip(marks_d).collect();
            let flipped_jumps_d: Vec<(f64, f64)> =
                times_d.into_iter().zip(flipped_marks_d).collect();
            let expected_low_d = evaluate_jump_segmented_brownian_bridge(
                diff_d,
                disp_cfg.btc_vol_annual,
                dt_d,
                &jumps_d,
                &bnorms_d,
                &bunis_d,
            )?
            .min(diff_d + s_y_d);
            let flipped_low_d = evaluate_jump_segmented_brownian_bridge(
                diff_d,
                disp_cfg.btc_vol_annual,
                dt_d,
                &flipped_jumps_d,
                &bnorms_d,
                &bunis_d,
            )?
            .min(diff_d + s_y_d);
            if (expected_low_d - flipped_low_d).abs() > 0.05 {
                let actual_d = advance_stage0_conditioned_step(
                    &disp_cfg,
                    &mut Stage0State::new(),
                    50_000.0,
                    50_000.0,
                    HOURS_PER_DAY,
                    0.05,
                    &mut stream(seed_path, 512),
                )?;
                assert!(libm::fabs(actual_d.intra_step_log_minimum - expected_low_d) < 1.0e-14);
                found_interior_dip = true;
                break;
            }
        }
        assert!(found_interior_dip);
        Ok(())
    }

    #[test]
    fn conditioned_step_failures_preserve_state_and_check_all_guards() {
        let base = baseline_m3_config();
        let mut state = Stage0State {
            ai_equity_factor: 1.75,
        };

        // Wrong stage RNG fails immediately with 0 words consumed.
        let mut wrong = StepStageRng::new(&[0; 32], 0, RngStageId::Stage1Engine1Daa, 0, 64);
        assert!(matches!(
            advance_stage0_conditioned_step(
                &base, &mut state, 100.0, 100.0, 1.0, -0.01, &mut wrong
            ),
            Err(SimulationError::StageRngMismatch { .. })
        ));
        assert_eq!(wrong.words_consumed(), 0);
        assert_eq!(state.ai_equity_factor, 1.75);

        // BTC mark validation and Stage0State validation fail before consuming RNG words.
        let mark_err = Err(invalid("BTC marks must be finite and positive"));
        for (open_p, prev_p) in [
            (0.0, 100.0),
            (-1.0, 100.0),
            (f64::NAN, 100.0),
            (f64::INFINITY, 100.0),
            (100.0, 0.0),
            (100.0, -1.0),
            (100.0, f64::NAN),
            (100.0, f64::INFINITY),
        ] {
            let mut rng = stream(0, 64);
            assert_eq!(
                advance_stage0_conditioned_step(
                    &base, &mut state, open_p, prev_p, 1.0, -0.01, &mut rng
                ),
                mark_err
            );
            assert_eq!(rng.words_consumed(), 0);
        }

        let mut bad_state = Stage0State {
            ai_equity_factor: 0.0,
        };
        let mut rng_bad_state = stream(0, 64);
        assert!(
            advance_stage0_conditioned_step(
                &base,
                &mut bad_state,
                100.0,
                100.0,
                1.0,
                -0.01,
                &mut rng_bad_state,
            )
            .is_err()
        );
        assert_eq!(rng_bad_state.words_consumed(), 0);

        // Word-budget ceilings do not mutate state.
        for budget in [3_u32, 5, 7, 11] {
            let mut short_rng = stream(0, budget);
            let res = advance_stage0_conditioned_step(
                &base,
                &mut state,
                100.0,
                100.0,
                1.0,
                -0.05,
                &mut short_rng,
            );
            if budget < 8 {
                assert!(matches!(
                    res,
                    Err(SimulationError::StepRngWordBudgetExceeded { .. })
                ));
                assert_eq!(state.ai_equity_factor, 1.75);
            }
        }

        // Level overflow/underflow checks on BTC and AI equity levels preserve state.
        let level_err = Err(arithmetic("BTC or AI equity level overflow or underflow"));
        let zero_jump_cfg = ExogenousFactorsConfig {
            jump_intensity_per_year: 0.0,
            ..base
        };
        assert_eq!(
            advance_stage0_conditioned_step(
                &ExogenousFactorsConfig {
                    btc_drift_annual: 100.0 * 365.0,
                    ..zero_jump_cfg
                },
                &mut state,
                1.0e308,
                100.0,
                HOURS_PER_DAY,
                0.0,
                &mut stream(0, 64),
            ),
            level_err
        );
        assert_eq!(
            advance_stage0_conditioned_step(
                &ExogenousFactorsConfig {
                    btc_drift_annual: -1000.0 * 365.0,
                    ..zero_jump_cfg
                },
                &mut state,
                1.0e-300,
                100.0,
                HOURS_PER_DAY,
                0.0,
                &mut stream(0, 64),
            ),
            level_err
        );
        assert_eq!(
            advance_stage0_conditioned_step(
                &zero_jump_cfg,
                &mut Stage0State {
                    ai_equity_factor: 1.0e308,
                },
                100.0,
                100.0,
                1.0,
                10.0,
                &mut stream(0, 64),
            ),
            level_err
        );
        assert_eq!(
            advance_stage0_conditioned_step(
                &zero_jump_cfg,
                &mut Stage0State {
                    ai_equity_factor: 1.0e-300,
                },
                100.0,
                100.0,
                1.0,
                -100.0,
                &mut stream(0, 64),
            ),
            level_err
        );
        assert_eq!(state.ai_equity_factor, 1.75);
    }
}
