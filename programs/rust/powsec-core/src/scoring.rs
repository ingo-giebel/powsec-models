//! Calendar loss summaries and rank agreement for matched comparisons (`CONCEPT.md` §4.2).
//!
//! This module does not align dates, apply release gates, or fill missing observations. Supply
//! one homogeneous series in the target's units. For standard errors of mean calendar losses,
//! see [`crate::inference`].

use core::fmt;

/// The ordered quantile levels used by the Table 3 pinball and exceedance summaries.
pub const QUANTILE_LEVELS: [f64; 3] = [0.05, 0.50, 0.95];

/// One forecast and its paired realized observation, in the same units.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct ForecastPair {
    /// Realized observation.
    pub observed: f64,
    /// Point forecast; not implicitly substituted with the median quantile.
    pub point: f64,
    /// Quantile forecasts in [`QUANTILE_LEVELS`] order, allowing ties but not crossings.
    pub quantiles: [f64; 3],
}

/// Per-observation loss whose arithmetic mean supports mean-loss inference.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum MeanLossMetric {
    /// Squared point error; its mean is MSE, not the nonlinear RMSE.
    SquaredError,
    /// Pinball loss at the 5th percentile.
    Pinball05,
    /// Pinball loss at the median.
    Pinball50,
    /// Pinball loss at the 95th percentile.
    Pinball95,
}

/// Invalid per-observation loss or unmatched forecast comparison.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum PairLossError {
    /// An observation or forecast is nonfinite.
    NonFinite,
    /// Quantile forecasts are not nondecreasing.
    CrossedQuantiles,
    /// A point or quantile residual overflows binary64.
    ResidualOverflow,
    /// The requested loss, e.g. a squared residual, overflows binary64.
    LossOverflow,
    /// The forecasts refer to different realized values.
    ObservedMismatch,
    /// Only one forecast has an eligible observation in the supplied slot.
    AvailabilityMismatch,
}

impl fmt::Display for PairLossError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(match self {
            Self::NonFinite => "nonfinite observation or forecast",
            Self::CrossedQuantiles => "crossed forecast quantiles",
            Self::ResidualOverflow => "forecast residual overflows",
            Self::LossOverflow => "forecast loss overflows",
            Self::ObservedMismatch => "paired forecasts disagree on the observation",
            Self::AvailabilityMismatch => "paired forecasts disagree on availability",
        })
    }
}

impl std::error::Error for PairLossError {}

enum InvalidPair {
    NonFinite,
    CrossedQuantiles,
    ResidualOverflow,
}

fn checked_residuals(pair: &ForecastPair) -> Result<(f64, [f64; 3]), InvalidPair> {
    if !pair.observed.is_finite()
        || !pair.point.is_finite()
        || !pair.quantiles.into_iter().all(f64::is_finite)
    {
        return Err(InvalidPair::NonFinite);
    }
    if pair.quantiles[0] > pair.quantiles[1] || pair.quantiles[1] > pair.quantiles[2] {
        return Err(InvalidPair::CrossedQuantiles);
    }
    let point_error = pair.observed - pair.point;
    let residuals = pair.quantiles.map(|forecast| pair.observed - forecast);
    if !point_error.is_finite() || !residuals.into_iter().all(f64::is_finite) {
        return Err(InvalidPair::ResidualOverflow);
    }
    Ok((point_error, residuals))
}

fn pinball(residual: f64, q: f64) -> f64 {
    if residual < 0.0 {
        -residual * (1.0 - q)
    } else {
        residual.abs() * q
    }
}

/// Evaluates one loss, validating the entire forecast regardless of the selected metric.
///
/// # Errors
/// Rejects invalid pairs, residual overflow and unrepresentable losses. Unlike the rescaled
/// RMSE in [`score_forecasts`], squared error must be representable in squared target units.
pub fn evaluate_pair_loss(
    pair: &ForecastPair,
    metric: MeanLossMetric,
) -> Result<f64, PairLossError> {
    let (point_error, residuals) = checked_residuals(pair).map_err(|error| match error {
        InvalidPair::NonFinite => PairLossError::NonFinite,
        InvalidPair::CrossedQuantiles => PairLossError::CrossedQuantiles,
        InvalidPair::ResidualOverflow => PairLossError::ResidualOverflow,
    })?;
    let loss = match metric {
        MeanLossMetric::SquaredError => point_error * point_error,
        MeanLossMetric::Pinball05 => pinball(residuals[0], QUANTILE_LEVELS[0]),
        MeanLossMetric::Pinball50 => pinball(residuals[1], QUANTILE_LEVELS[1]),
        MeanLossMetric::Pinball95 => pinball(residuals[2], QUANTILE_LEVELS[2]),
    };
    if !loss.is_finite() {
        return Err(PairLossError::LossOverflow);
    }
    Ok(loss)
}

/// Returns candidate minus benchmark loss for the same observation. Negative favors candidate.
///
/// # Errors
/// Rejects invalid losses and unequal realized values. Callers must align target identities first.
pub fn evaluate_paired_loss_difference(
    candidate: &ForecastPair,
    benchmark: &ForecastPair,
    metric: MeanLossMetric,
) -> Result<f64, PairLossError> {
    let candidate_loss = evaluate_pair_loss(candidate, metric)?;
    let benchmark_loss = evaluate_pair_loss(benchmark, metric)?;
    if candidate.observed != benchmark.observed {
        return Err(PairLossError::ObservedMismatch);
    }
    Ok(candidate_loss - benchmark_loss)
}

/// Compares an aligned grid slot, preserving a jointly missing pair as `None` for cadence checks.
///
/// # Errors
/// Rejects one-sided availability and propagates errors from [`evaluate_paired_loss_difference`].
pub fn evaluate_optional_paired_loss_difference(
    candidate: Option<&ForecastPair>,
    benchmark: Option<&ForecastPair>,
    metric: MeanLossMetric,
) -> Result<Option<f64>, PairLossError> {
    match (candidate, benchmark) {
        (None, None) => Ok(None),
        (Some(c), Some(b)) => evaluate_paired_loss_difference(c, b, metric).map(Some),
        _ => Err(PairLossError::AvailabilityMismatch),
    }
}

/// Calendar loss summaries with a common paired-sample denominator.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct ForecastScores {
    /// Number of pairs contributing to each score.
    pub count: usize,
    /// Root-mean-square point error, in the target's units.
    pub rmse: f64,
    /// Mean pinball loss in [`QUANTILE_LEVELS`] order, in the target's units.
    pub mean_pinball: [f64; 3],
    /// Empirical fractions with observation strictly above each corresponding quantile.
    pub exceedance: [f64; 3],
}

/// Invalid input to the calendar loss summary.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ScoringError {
    /// No pairs were supplied; an empty series has no score.
    Empty,
    /// A pair contains a nonfinite observation or forecast (zero-based index).
    NonFinite(usize),
    /// A pair's quantiles are not nondecreasing (zero-based index).
    CrossedQuantiles(usize),
    /// A pair's signed residual overflows binary64 (zero-based index).
    ResidualOverflow(usize),
}

impl fmt::Display for ScoringError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Empty => f.write_str("cannot score an empty forecast series"),
            Self::NonFinite(index) => {
                write!(f, "nonfinite observation or forecast at pair {index}")
            }
            Self::CrossedQuantiles(index) => {
                write!(f, "crossed forecast quantiles at pair {index}")
            }
            Self::ResidualOverflow(index) => {
                write!(f, "forecast residual overflows at pair {index}")
            }
        }
    }
}

impl std::error::Error for ScoringError {}

/// Scores one series of paired forecasts without dropping any supplied pair.
///
/// An observation equal to a quantile has zero pinball loss and is not an exceedance.
/// RMSE rescales residuals before squaring to avoid overflow and underflow from squaring in
/// the original units. Pinball losses are averaged without summing in the original units.
///
/// # Errors
///
/// Returns the first invalid pair's [`ScoringError`], or [`ScoringError::Empty`] if none are supplied.
pub fn score_forecasts(pairs: &[ForecastPair]) -> Result<ForecastScores, ScoringError> {
    if pairs.is_empty() {
        return Err(ScoringError::Empty);
    }
    let mut scale: f64 = 0.0;
    let mut mean_pinball = [0.0; 3];
    let mut exceedances = [0_usize; 3];
    for (index, pair) in pairs.iter().enumerate() {
        let (point_error, residuals) = checked_residuals(pair).map_err(|error| match error {
            InvalidPair::NonFinite => ScoringError::NonFinite(index),
            InvalidPair::CrossedQuantiles => ScoringError::CrossedQuantiles(index),
            InvalidPair::ResidualOverflow => ScoringError::ResidualOverflow(index),
        })?;
        scale = scale.max(point_error.abs());
        for (i, q) in QUANTILE_LEVELS.into_iter().enumerate() {
            let loss = pinball(residuals[i], q);
            mean_pinball[i] += (loss - mean_pinball[i]) / (index + 1) as f64;
            exceedances[i] += usize::from(pair.observed > pair.quantiles[i]);
        }
    }
    let count = pairs.len();
    let rmse = if scale == 0.0 {
        0.0
    } else {
        let normalized_squares: f64 = pairs
            .iter()
            .map(|pair| {
                let residual = (pair.observed - pair.point) / scale;
                residual * residual
            })
            .sum();
        scale * libm::sqrt(normalized_squares / count as f64)
    };
    Ok(ForecastScores {
        count,
        rmse,
        mean_pinball,
        exceedance: exceedances.map(|events| events as f64 / count as f64),
    })
}

/// Invalid input to Spearman rank agreement.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct RankError {
    /// Zero-based index of the first pair with a nonfinite value.
    pub index: usize,
}

impl fmt::Display for RankError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "nonfinite value at rank pair {}", self.index)
    }
}

impl std::error::Error for RankError {}

/// Pearson correlation of the average ranks of already matched curve bins or scenario rows.
///
/// Both columns are ranked independently. Exact ties (including signed zeros) receive the
/// average of their occupied ranks. Returns `Ok(None)` when there are fewer than two pairs or
/// either margin is constant. This function does not match rows, weight bins, or assume a
/// calendar cadence.
///
/// # Errors
///
/// Returns the index of the first pair with a nonfinite value, even in a short sample.
pub fn spearman_rank_agreement(pairs: &[(f64, f64)]) -> Result<Option<f64>, RankError> {
    for (index, &(left, right)) in pairs.iter().enumerate() {
        if !left.is_finite() || !right.is_finite() {
            return Err(RankError { index });
        }
    }
    if pairs.len() < 2 {
        return Ok(None);
    }

    let left = centered_ranks(pairs.iter().map(|pair| pair.0));
    let right = centered_ranks(pairs.iter().map(|pair| pair.1));
    let (mut covariance, mut left_squares, mut right_squares) = (0.0, 0.0, 0.0);
    for (&x, y) in left.iter().zip(right) {
        covariance += x * y;
        left_squares += x * x;
        right_squares += y * y;
    }
    if left_squares == 0.0 || right_squares == 0.0 {
        return Ok(None);
    }
    let coefficient = covariance / libm::sqrt(left_squares * right_squares);
    Ok(Some(coefficient.clamp(-1.0, 1.0)))
}

fn centered_ranks(values: impl Iterator<Item = f64>) -> Vec<f64> {
    let mut order: Vec<_> = values.enumerate().collect();
    order.sort_unstable_by(|a, b| a.1.total_cmp(&b.1));
    let mut ranks = vec![0.0; order.len()];
    // Zero-based ranks have mean (n - 1)/2 even with ties. Under total_cmp the two signed
    // zeros are adjacent, and numerical equality assigns both to the same tie group.
    let center = (order.len() - 1) as f64 / 2.0;
    let mut start = 0;
    for tie in order.chunk_by(|a, b| a.1 == b.1) {
        let midrank = start as f64 + (tie.len() - 1) as f64 / 2.0 - center;
        for &(index, _) in tie {
            ranks[index] = midrank;
        }
        start += tie.len();
    }
    ranks
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn centered_midrank_for_a_tie_after_two_singletons() {
        assert_eq!(
            centered_ranks([1.0, 2.0, 3.0, 3.0, 4.0].into_iter()),
            [-2.0, -1.0, 0.5, 0.5, 2.0]
        );
    }
}
