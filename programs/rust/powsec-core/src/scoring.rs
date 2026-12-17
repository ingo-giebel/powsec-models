//! Loss summaries for already-aligned calendar forecasts (`CONCEPT.md` §4.2).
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
        if !pair.observed.is_finite()
            || !pair.point.is_finite()
            || !pair.quantiles.into_iter().all(f64::is_finite)
        {
            return Err(ScoringError::NonFinite(index));
        }
        if pair.quantiles[0] > pair.quantiles[1] || pair.quantiles[1] > pair.quantiles[2] {
            return Err(ScoringError::CrossedQuantiles(index));
        }
        let point_error = pair.observed - pair.point;
        let residuals = pair.quantiles.map(|forecast| pair.observed - forecast);
        if !point_error.is_finite() || !residuals.into_iter().all(f64::is_finite) {
            return Err(ScoringError::ResidualOverflow(index));
        }
        scale = scale.max(point_error.abs());
        for (i, q) in QUANTILE_LEVELS.into_iter().enumerate() {
            let residual = residuals[i];
            let loss = if residual < 0.0 {
                -residual * (1.0 - q)
            } else {
                residual.abs() * q
            };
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
