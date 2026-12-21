//! Dependence-aware standard errors of mean calendar losses (`CONCEPT.md` §4.2).
//!
//! Supply an already aligned series in time order at one declared cadence. Lags and blocks
//! count observation steps at that cadence. Do not silently compress missing grid periods;
//! use these estimators only when the alignment supports treating adjacent rows as adjacent
//! steps. For a matched comparison, form the per-observation signed loss differences before
//! calling either estimator. These are standard errors of a **mean** (e.g., mean pinball loss
//! or mean squared error), not of a nonlinear transform such as RMSE.

use core::fmt;

use rand_chacha::ChaCha20Rng;
use rand_chacha::rand_core::{Rng, SeedableRng};

/// Invalid input or an unrepresentable result for calendar inference.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum InferenceError {
    /// A sampling standard error needs at least two observations.
    TooFewObservations,
    /// A supplied loss or loss difference is nonfinite (zero-based index).
    NonFinite(usize),
    /// The HAC maximum lag must be smaller than the sample size.
    InvalidLag,
    /// The stationary bootstrap mean block length must be at least one observation.
    InvalidBlockLength,
    /// At least two bootstrap replications are required for sample variance.
    TooFewReplications,
    /// The standard error overflows binary64 in the original loss units.
    StandardErrorOverflow,
    /// A uniform draw exhausted the rejection sampler's safety limit.
    RejectionLimitExceeded,
}

impl fmt::Display for InferenceError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::TooFewObservations => f.write_str("inference requires at least two observations"),
            Self::NonFinite(index) => write!(f, "nonfinite loss at observation {index}"),
            Self::InvalidLag => f.write_str("HAC lag must be smaller than the sample size"),
            Self::InvalidBlockLength => f.write_str("mean block length must be at least one"),
            Self::TooFewReplications => f.write_str("bootstrap requires at least two replications"),
            Self::RejectionLimitExceeded => {
                f.write_str("bootstrap uniform draw exceeded the rejection limit")
            }
            Self::StandardErrorOverflow => f.write_str("standard error overflows in loss units"),
        }
    }
}

impl std::error::Error for InferenceError {}

/// Caller-supplied settings for the stationary circular block bootstrap.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct StationaryBootstrap {
    /// Expected geometric block length in observations; `1` resamples observations independently.
    pub mean_block_length: usize,
    /// Number of resampled series, each the same length as the input.
    pub replications: usize,
    /// Seed for an independent, reproducible ChaCha20 stream, not a simulator-stage stream.
    pub seed: [u8; 32],
}

/// Newey–West standard error of a mean loss or paired difference on a verified grid.
/// `max_lag` counts verified steps, not elapsed days unless the cadence is daily.
///
/// # Errors
/// Propagates lag and representability errors from [`newey_west_mean_se`].
pub fn newey_west_cadence_mean_se(
    series: &crate::cadence::VerifiedCadenceLosses,
    max_lag: usize,
) -> Result<f64, InferenceError> {
    newey_west_mean_se(series.losses(), max_lag)
}

/// Stationary bootstrap standard error of a mean loss or paired difference on a verified grid.
/// Block lengths count verified steps.
///
/// # Errors
/// Propagates settings and representability errors from [`stationary_bootstrap_mean_se`].
pub fn stationary_bootstrap_cadence_mean_se(
    series: &crate::cadence::VerifiedCadenceLosses,
    settings: StationaryBootstrap,
) -> Result<f64, InferenceError> {
    stationary_bootstrap_mean_se(series.losses(), settings)
}

/// Newey–West standard error of the mean with Bartlett weights.
///
/// Autocovariances use denominator `n` and weight `1 - k / (max_lag + 1)` at lag `k`.
/// The long-run variance is divided by `n` before taking the square root, without a
/// finite-sample multiplier. Lag zero is the plug-in independent-observation estimator.
///
/// # Errors
///
/// Rejects samples shorter than two, nonfinite losses, lag `>= n`, and unrepresentable results.
pub fn newey_west_mean_se(losses: &[f64], max_lag: usize) -> Result<f64, InferenceError> {
    let (centered, scale) = centered_losses(losses)?;
    let n = centered.len();
    if max_lag >= n {
        return Err(InferenceError::InvalidLag);
    }

    // Bartlett's quadratic form equals the sum of squared, zero-padded sliding-window
    // sums divided by the window width (each lag-k product occurs width-k times).
    let width = max_lag + 1;
    let mut window = 0.0;
    let mut sum_squares = 0.0;
    for i in 0..n + max_lag {
        if i >= width {
            window -= centered[i - width];
        }
        if let Some(value) = centered.get(i) {
            window += value;
        }
        sum_squares += window * window;
    }
    restore_units(libm::sqrt(sum_squares / width as f64) / n as f64, scale)
}

/// Stationary circular block-bootstrap standard error of the mean.
///
/// Each replication starts at a uniform index. At each subsequent observation it restarts
/// at a uniform index with probability `1 / mean_block_length`; otherwise it advances one
/// input step, wrapping from the last observation to the first. The estimate is the sample
/// standard deviation of the replicate means (denominator `replications - 1`).
///
/// # Errors
///
/// Rejects samples shorter than two, nonfinite losses, zero mean block length, fewer than
/// two replications, and unrepresentable results. Fails closed if a uniform draw exhausts
/// the rejection sampler rather than falling back to a biased index.
pub fn stationary_bootstrap_mean_se(
    losses: &[f64],
    settings: StationaryBootstrap,
) -> Result<f64, InferenceError> {
    let (centered, scale) = centered_losses(losses)?;
    if settings.mean_block_length == 0 {
        return Err(InferenceError::InvalidBlockLength);
    }
    if settings.replications < 2 {
        return Err(InferenceError::TooFewReplications);
    }

    let n = centered.len();
    let mut rng = ChaCha20Rng::from_seed(settings.seed);
    let mut sample = |bound| uniform_below(|| rng.next_u64(), bound);
    let mut mean = 0.0;
    let mut m2 = 0.0;
    for rep in 0..settings.replications {
        let mut index = sample(n)?;
        let mut total = centered[index];
        for _ in 1..n {
            index = if sample(settings.mean_block_length)? == 0 {
                sample(n)?
            } else {
                (index + 1) % n
            };
            total += centered[index];
        }
        let draw = total / n as f64;
        let delta = draw - mean;
        mean += delta / (rep + 1) as f64;
        m2 += delta * (draw - mean);
    }
    restore_units(libm::sqrt(m2 / (settings.replications - 1) as f64), scale)
}

fn centered_losses(losses: &[f64]) -> Result<(Vec<f64>, f64), InferenceError> {
    if losses.len() < 2 {
        return Err(InferenceError::TooFewObservations);
    }
    let mut largest: f64 = 0.0;
    for (index, loss) in losses.iter().enumerate() {
        if !loss.is_finite() {
            return Err(InferenceError::NonFinite(index));
        }
        largest = largest.max(loss.abs());
    }
    // Use a binary power for exact scaling of nearby values, including near f64::MAX.
    // Use the smallest normal power for all-subnormal or zero samples.
    let exponent_mask = f64::INFINITY.to_bits();
    let scale =
        f64::from_bits((largest.to_bits() & exponent_mask).max(f64::MIN_POSITIVE.to_bits()));
    let origin = losses[0] / scale;
    let mut centered: Vec<_> = losses.iter().map(|loss| loss / scale - origin).collect();
    let mean = centered.iter().sum::<f64>() / losses.len() as f64;
    for value in &mut centered {
        *value -= mean;
    }
    Ok((centered, scale))
}

pub(crate) fn uniform_below(
    mut next: impl FnMut() -> u64,
    bound: usize,
) -> Result<usize, InferenceError> {
    let bound = bound as u64;
    // Discard the incomplete residue cycle so the restart and index draws are unbiased.
    let threshold = bound.wrapping_neg() % bound;
    // Every nonzero bound rejects less than half the words. This liveness guard
    // costs no extra draws and gives exhaustion probability below 2^-256 for IID words.
    const MAX_DRAW_ATTEMPTS: u32 = 4 * u64::BITS;
    for _ in 0..MAX_DRAW_ATTEMPTS {
        let draw = next();
        if draw >= threshold {
            return Ok((draw % bound) as usize);
        }
    }
    Err(InferenceError::RejectionLimitExceeded)
}

fn restore_units(normalized: f64, scale: f64) -> Result<f64, InferenceError> {
    let result = normalized * scale;
    if result.is_finite() {
        Ok(result)
    } else {
        Err(InferenceError::StandardErrorOverflow)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn uniform_draw_rejects_only_the_incomplete_low_cycle_and_fails_closed() {
        // 2^64 mod 10 = 6. The threshold itself is the first accepted word.
        let mut words = [5, 6, 17].into_iter();
        assert_eq!(uniform_below(|| words.next().unwrap_or(0), 10), Ok(6));
        assert_eq!(words.next(), Some(17));
        assert_eq!(uniform_below(|| 0, 4), Ok(0));
        let mut rejected = 0;
        let exhausted = uniform_below(
            || {
                rejected += 1;
                0
            },
            10,
        );
        assert_eq!(exhausted, Err(InferenceError::RejectionLimitExceeded));
        assert_eq!(rejected, 256);
    }
}
