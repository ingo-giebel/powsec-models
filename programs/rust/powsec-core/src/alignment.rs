//! Release-gated exact matching for disclosed outcomes (`CONCEPT.md` §4.2).
//!
//! Match on the observation identity, not its release date. Keep the two clocks separate:
//! a filing period, BTC sale window, or report date identifies the target, while the actual
//! publication instant determines when its value is eligible for scoring. No value is carried
//! forward, interpolated, or inferred from a missing disclosure.

use core::fmt;
use std::collections::{BTreeMap, BTreeSet};

use crate::scoring::ForecastPair;

/// One forecast at its native observation granularity.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct KeyedForecast<K> {
    /// Exact target identity, e.g. issuer, period or interval, and measure as needed.
    pub key: K,
    /// Point forecast in the observation's units.
    pub point: f64,
    /// Quantile forecasts in [`crate::scoring::QUANTILE_LEVELS`] order.
    pub quantiles: [f64; 3],
}

/// One observation with a known publication time.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct ReleasedObservation<K> {
    /// The same target identity used in the forecasts; not its publication instant.
    pub key: K,
    /// Actual public availability, as UTC Unix milliseconds.
    pub released_at_ms: i64,
    /// Published outcome in the forecast's units, or `None` if the measure is unavailable.
    pub value: Option<f64>,
}

/// Ambiguous identities in release-gated matching.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum AlignmentError {
    /// The forecast identity already appeared (zero-based input index).
    DuplicateForecast(usize),
    /// An eligible observation reused another eligible observation's identity (input index).
    DuplicateReleasedObservation(usize),
}

impl fmt::Display for AlignmentError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::DuplicateForecast(index) => write!(f, "duplicate forecast key at index {index}"),
            Self::DuplicateReleasedObservation(index) => {
                write!(f, "duplicate released observation key at index {index}")
            }
        }
    }
}

impl std::error::Error for AlignmentError {}

/// Pairs exact target identities using outcomes public at or before `evaluation_as_of_ms`.
///
/// Preserves forecast input order and length. `None` means no eligible value: the observation
/// may be missing, unreleased, or explicitly unavailable. Zero is a value, not a missing code.
/// Both timestamps use UTC Unix milliseconds. Callers must supply the actual release (or a
/// conservative upper bound), not a scheduled release or an observation date. Represent an
/// unknown release by omitting the observation. This gates outcome availability only; callers
/// must separately verify forecast provenance and any cadence required for loss inference.
///
/// # Errors
///
/// Rejects duplicate forecast keys and duplicate eligible observation keys, even when the
/// latter lack values. Revisions must be resolved explicitly or given distinct identities;
/// the matcher never chooses a revision by input order. Numeric scoring checks are deferred
/// to [`crate::scoring::score_forecasts`].
pub fn align_released_observations<K: Ord>(
    forecasts: &[KeyedForecast<K>],
    observations: &[ReleasedObservation<K>],
    evaluation_as_of_ms: i64,
) -> Result<Vec<Option<ForecastPair>>, AlignmentError> {
    let mut eligible = BTreeMap::new();
    for (index, observation) in observations.iter().enumerate() {
        if observation.released_at_ms <= evaluation_as_of_ms
            && eligible
                .insert(&observation.key, observation.value)
                .is_some()
        {
            return Err(AlignmentError::DuplicateReleasedObservation(index));
        }
    }

    let mut seen = BTreeSet::new();
    forecasts
        .iter()
        .enumerate()
        .map(|(index, forecast)| {
            if !seen.insert(&forecast.key) {
                return Err(AlignmentError::DuplicateForecast(index));
            }
            Ok(eligible
                .get(&forecast.key)
                .copied()
                .flatten()
                .map(|observed| ForecastPair {
                    observed,
                    point: forecast.point,
                    quantiles: forecast.quantiles,
                }))
        })
        .collect()
}
