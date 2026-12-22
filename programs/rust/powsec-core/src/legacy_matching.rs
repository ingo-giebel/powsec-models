//! Structural matching of immutable `v1.2.0` (`legacy_v1`) stress-curve bins and scenario rows
//! before rank-agreement and conditional-curve scoring (`CONCEPT.md` §§4.1–4.2 Table 3 Rows 9–12,
//! `PSM-REQ-002`).
//!
//! This module does not interpolate unvisited price bins, invent undisclosed SEC XBRL operational
//! `EH/s` values, or assign calendar dates to static/undated `v1.2.0` grids. All bin edges, mark
//! prices, and reconciliation tolerances are supplied explicitly by the caller; there are no
//! production `Default` constructors or hard-coded tuning literals.

use core::fmt;
use std::collections::{BTreeMap, BTreeSet};

use crate::cadence::parse_utc_civil_day;
use crate::dataset::{MinerFilingDisclosure, MinerTicker};
use crate::legacy_v1::{
    LegacyHashrateConcentrationRow, LegacyInstitutionalExitCascadeRow,
    LegacyInstitutionalExitRiskRow, LegacyStressTestRow,
};
use crate::scoring::spearman_rank_agreement;

fn normalize_zero(value: f64) -> f64 {
    if value == 0.0 { 0.0 } else { value }
}

fn rescaled_rmse_from_pairs(
    diffs: impl Iterator<Item = f64>,
    weights: Option<&[f64]>,
) -> Result<(f64, f64), String> {
    let values: Vec<f64> = diffs.collect();
    if values.is_empty() {
        return Err(String::from("cannot compute RMSE of an empty slice"));
    }
    let mut max_abs = 0.0_f64;
    for &diff in &values {
        if !diff.is_finite() {
            return Err(String::from("non-finite difference in RMSE calculation"));
        }
        max_abs = max_abs.max(diff.abs());
    }
    if max_abs == 0.0 {
        return Ok((0.0, 0.0));
    }
    let rmse = match weights {
        None => {
            let mut sum_sq = 0.0_f64;
            for &diff in &values {
                let scaled = diff / max_abs;
                sum_sq += scaled * scaled;
            }
            max_abs * libm::sqrt(sum_sq / values.len() as f64)
        }
        Some(w) => {
            if w.len() != values.len() {
                return Err(String::from("RMSE weight length mismatch"));
            }
            let mut total_weight = 0.0_f64;
            let mut weighted_sq = 0.0_f64;
            for (&diff, &weight) in values.iter().zip(w.iter()) {
                if !weight.is_finite() || weight <= 0.0 {
                    return Err(String::from("RMSE weights must be finite and positive"));
                }
                total_weight += weight;
                let scaled = diff / max_abs;
                weighted_sq += weight * (scaled * scaled);
            }
            // The nonempty sum of positive weights is positive. Since |scaled| <= 1,
            // every weighted square (and hence every partial sum) is bounded by its
            // weight (respectively the running total), even with rounding.
            if !total_weight.is_finite() {
                return Err(String::from("RMSE weighted sum overflow"));
            }
            max_abs * libm::sqrt(weighted_sq / total_weight)
        }
    };
    if !rmse.is_finite() {
        return Err(String::from("RMSE overflow"));
    }
    Ok((normalize_zero(rmse), max_abs))
}

fn spearman_checked(
    pairs: &[(f64, f64)],
    context: &str,
) -> Result<Option<f64>, LegacyMatchingError> {
    spearman_rank_agreement(pairs).map_err(|_| LegacyMatchingError::ArithmeticOverflow {
        detail: format!("non-finite rank pair in {context}"),
    })
}

fn rmse_checked(
    diffs: impl Iterator<Item = f64>,
    weights: Option<&[f64]>,
) -> Result<(f64, f64), LegacyMatchingError> {
    rescaled_rmse_from_pairs(diffs, weights)
        .map_err(|detail| LegacyMatchingError::ArithmeticOverflow { detail })
}

fn compensated_mean(values: &[f64]) -> f64 {
    if values.is_empty() {
        return 0.0;
    }
    let mut max_abs = 0.0_f64;
    for &value in values {
        max_abs = max_abs.max(value.abs());
    }
    if max_abs == 0.0 {
        return 0.0;
    }
    let len_f64 = values.len() as f64;
    let unscaled_limit = f64::MAX.midpoint(0.0) / len_f64;
    let mut sum = 0.0_f64;
    let mut comp = 0.0_f64;
    if max_abs <= unscaled_limit {
        for &value in values {
            let t = sum + value;
            if sum.abs() >= value.abs() {
                comp += (sum - t) + value;
            } else {
                comp += (value - t) + sum;
            }
            sum = t;
        }
        normalize_zero((sum + comp) / len_f64)
    } else {
        for &value in values {
            let scaled = value / max_abs;
            let t = sum + scaled;
            if sum.abs() >= scaled.abs() {
                comp += (sum - t) + scaled;
            } else {
                comp += (scaled - t) + sum;
            }
            sum = t;
        }
        normalize_zero(((sum + comp) / len_f64) * max_abs)
    }
}

/// Failures raised while validating grids, matching legacy rows, or scoring matched contrasts.
#[derive(Debug, Clone, PartialEq)]
#[non_exhaustive]
pub enum LegacyMatchingError {
    /// Price-bin grid parameters are invalid, overflow binary64, or suffer ULP edge absorption.
    InvalidBinGridPolicy {
        /// Human-readable validation failure detail.
        detail: String,
    },
    /// Supplied BTC price is `NaN` or infinite.
    NonFinitePrice {
        /// Offending price value.
        btc_price_usd: f64,
    },
    /// A conditional-curve sample carries a non-finite price or outcome.
    NonFiniteSample {
        /// Zero-based index of the first invalid sample.
        index: usize,
    },
    /// No `v1.2.0` stress-test rows were supplied.
    EmptyLegacyStressRows,
    /// A `v1.2.0` stress-test row violates finite or domain bounds.
    InvalidLegacyStressRow {
        /// Zero-based index of the offending row.
        row_index: usize,
        /// Human-readable validation failure detail.
        detail: String,
    },
    /// An archived `v1.2.0` stress-test price falls outside the configured bin grid.
    LegacyStressPriceOutsideGrid {
        /// Zero-based index of the offending row.
        row_index: usize,
        /// Out-of-grid BTC price in USD.
        btc_price_usd: f64,
    },
    /// Candidate and reference curves do not share identical bin definitions or internal invariants.
    IncompatibleBinGrids {
        /// Human-readable mismatch detail.
        detail: String,
    },
    /// Zero bins are jointly populated in both candidate and reference curves.
    NoMatchedPopulatedBins,
    /// Filing evaluation period date is not a valid strict ASCII `YYYY-MM-DD` civil day.
    InvalidEvaluationPeriodDate {
        /// Offending date string.
        period_end_date_utc: String,
    },
    /// No firm capitulation scores were supplied.
    EmptyFirmScores,
    /// A [`LegacyNamedMiner`] appears more than once in `firm_scores`.
    DuplicateFirmScore {
        /// Duplicated miner ticker.
        miner: LegacyNamedMiner,
    },
    /// A firm capitulation probability is non-finite or outside `[0.0, 1.0]`.
    InvalidFirmProbability {
        /// Offending miner ticker.
        miner: LegacyNamedMiner,
        /// Offending probability value.
        probability: f64,
    },
    /// Optional BTC mark price is non-finite or non-positive.
    InvalidBtcMarkPrice {
        /// Offending BTC mark price in USD.
        btc_mark_usd: f64,
    },
    /// More than one released filing exists for the same `(miner, period_end_date_utc)`.
    DuplicateEligibleMinerFiling {
        /// Miner with duplicate eligible filings.
        miner: LegacyNamedMiner,
        /// Shared reporting period end date.
        period_end_date_utc: String,
    },
    /// None of the supplied firm scores have an eligible released filing for the target period.
    NoMatchedMinerFilings,
    /// A balance-sheet or operational filing metric is non-finite, negative, or overflows.
    NonFiniteBalanceSheetMetric {
        /// Offending miner ticker.
        miner: LegacyNamedMiner,
        /// Metric identifier.
        metric: &'static str,
    },
    /// No `v1.2.0` hashrate concentration rows were supplied.
    EmptyLegacyConcentrationRows,
    /// A `v1.2.0` hashrate concentration row violates uniqueness, ordering, or domain bounds.
    InvalidLegacyConcentrationRow {
        /// Zero-based index of the offending row.
        row_index: usize,
        /// Human-readable validation failure detail.
        detail: String,
    },
    /// A scenario label appears more than once in candidate concentration rows.
    DuplicateScenarioKey {
        /// Duplicated scenario label.
        scenario: String,
    },
    /// A candidate concentration scenario label does not exist in `legacy_rows`.
    UnknownScenarioKey {
        /// Unknown scenario label.
        scenario: String,
    },
    /// A legacy concentration scenario label is missing from `candidates`.
    MissingScenarioKey {
        /// Missing scenario label.
        scenario: String,
    },
    /// A candidate concentration scenario violates finite or unit-interval bounds.
    InvalidConcentrationCandidate {
        /// Scenario label.
        scenario: String,
        /// Human-readable validation failure detail.
        detail: String,
    },
    /// Cascade conservation tolerance is non-finite or outside `[0.0, 1.0)`.
    InvalidCascadeTolerance,
    /// No `v1.2.0` institutional exit cascade rows were supplied.
    EmptyLegacyCascadeRows,
    /// No `v1.2.0` institutional exit risk rows were supplied.
    EmptyLegacyRiskRows,
    /// A `v1.2.0` exit cascade row violates contiguity or domain bounds.
    InvalidLegacyCascadeRow {
        /// Zero-based index of the offending row.
        row_index: usize,
        /// Human-readable validation failure detail.
        detail: String,
    },
    /// A `v1.2.0` exit risk row violates uniqueness, ticker syntax, or domain bounds.
    InvalidLegacyRiskRow {
        /// Zero-based index of the offending row.
        row_index: usize,
        /// Human-readable validation failure detail.
        detail: String,
    },
    /// The exit cascade ledger does not reconcile with the risk inventory.
    CascadeRiskReconciliation {
        /// Elapsed month index associated with the mismatch.
        month: u32,
        /// Human-readable reconciliation failure detail.
        detail: String,
    },
    /// No candidate exit cascade month rows were supplied.
    EmptyCascadeCandidates,
    /// A month index appears more than once in candidate exit cascade rows.
    DuplicateCascadeMonth {
        /// Duplicated month index.
        month: u32,
    },
    /// A candidate month index does not exist in `legacy_cascade`.
    UnknownCascadeMonth {
        /// Unknown month index.
        month: u32,
    },
    /// A candidate exit cascade month carries a non-finite outflow.
    InvalidCascadeCandidate {
        /// Offending month index.
        month: u32,
        /// Human-readable validation failure detail.
        detail: String,
    },
    /// Candidate exit cascade months skip one or more elapsed months in `0..=max_month`.
    NonContiguousCascadePrefix {
        /// Next expected contiguous month index.
        expected_month: u32,
        /// Actual month index found after sorting.
        found_month: u32,
    },
    /// Derived difference, cumulative sum, or summary statistic overflowed binary64.
    ArithmeticOverflow {
        /// Human-readable overflow context.
        detail: String,
    },
}

impl fmt::Display for LegacyMatchingError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::InvalidBinGridPolicy { detail } => {
                write!(f, "invalid price-bin grid policy: {detail}")
            }
            Self::NonFinitePrice { btc_price_usd } => {
                write!(f, "non-finite BTC price: {btc_price_usd}")
            }
            Self::NonFiniteSample { index } => {
                write!(f, "non-finite sample at index {index}")
            }
            Self::EmptyLegacyStressRows => f.write_str("legacy stress-test rows must be non-empty"),
            Self::InvalidLegacyStressRow { row_index, detail } => {
                write!(f, "invalid legacy stress-test row {row_index}: {detail}")
            }
            Self::LegacyStressPriceOutsideGrid {
                row_index,
                btc_price_usd,
            } => write!(
                f,
                "legacy stress-test row {row_index} price {btc_price_usd} lies outside configured grid"
            ),
            Self::IncompatibleBinGrids { detail } => {
                write!(f, "incompatible price-bin grids: {detail}")
            }
            Self::NoMatchedPopulatedBins => {
                f.write_str("no price bins are jointly populated in candidate and reference curves")
            }
            Self::InvalidEvaluationPeriodDate {
                period_end_date_utc,
            } => write!(
                f,
                "invalid evaluation period end date: {period_end_date_utc:?}"
            ),
            Self::EmptyFirmScores => f.write_str("firm capitulation scores must be non-empty"),
            Self::DuplicateFirmScore { miner } => {
                write!(f, "duplicate firm capitulation score for {miner}")
            }
            Self::InvalidFirmProbability { miner, probability } => {
                write!(
                    f,
                    "invalid capitulation probability {probability} for {miner}"
                )
            }
            Self::InvalidBtcMarkPrice { btc_mark_usd } => {
                write!(f, "invalid BTC mark price: {btc_mark_usd}")
            }
            Self::DuplicateEligibleMinerFiling {
                miner,
                period_end_date_utc,
            } => write!(
                f,
                "duplicate eligible filing for {miner} at period {period_end_date_utc}"
            ),
            Self::NoMatchedMinerFilings => {
                f.write_str("no supplied firm scores matched an eligible released filing")
            }
            Self::NonFiniteBalanceSheetMetric { miner, metric } => {
                write!(f, "invalid or non-finite metric `{metric}` for {miner}")
            }
            Self::EmptyLegacyConcentrationRows => {
                f.write_str("legacy hashrate concentration rows must be non-empty")
            }
            Self::InvalidLegacyConcentrationRow { row_index, detail } => {
                write!(
                    f,
                    "invalid legacy hashrate concentration row {row_index}: {detail}"
                )
            }
            Self::DuplicateScenarioKey { scenario } => {
                write!(f, "duplicate concentration scenario key: {scenario:?}")
            }
            Self::UnknownScenarioKey { scenario } => {
                write!(f, "unknown concentration scenario key: {scenario:?}")
            }
            Self::MissingScenarioKey { scenario } => {
                write!(f, "missing concentration scenario key: {scenario:?}")
            }
            Self::InvalidConcentrationCandidate { scenario, detail } => {
                write!(f, "invalid concentration candidate {scenario:?}: {detail}")
            }
            Self::InvalidCascadeTolerance => {
                f.write_str("cascade conservation tolerance must be finite and in [0, 1)")
            }
            Self::EmptyLegacyCascadeRows => {
                f.write_str("legacy exit cascade rows must be non-empty")
            }
            Self::EmptyLegacyRiskRows => f.write_str("legacy exit risk rows must be non-empty"),
            Self::InvalidLegacyCascadeRow { row_index, detail } => {
                write!(f, "invalid legacy exit cascade row {row_index}: {detail}")
            }
            Self::InvalidLegacyRiskRow { row_index, detail } => {
                write!(f, "invalid legacy exit risk row {row_index}: {detail}")
            }
            Self::CascadeRiskReconciliation { month, detail } => {
                write!(
                    f,
                    "exit cascade/risk reconciliation failed at month {month}: {detail}"
                )
            }
            Self::EmptyCascadeCandidates => {
                f.write_str("candidate exit cascade rows must be non-empty")
            }
            Self::DuplicateCascadeMonth { month } => {
                write!(f, "duplicate candidate exit cascade month {month}")
            }
            Self::UnknownCascadeMonth { month } => {
                write!(f, "unknown candidate exit cascade month {month}")
            }
            Self::InvalidCascadeCandidate { month, detail } => {
                write!(f, "invalid candidate exit cascade month {month}: {detail}")
            }
            Self::NonContiguousCascadePrefix {
                expected_month,
                found_month,
            } => write!(
                f,
                "non-contiguous candidate exit cascade prefix: expected month {expected_month}, found {found_month}"
            ),
            Self::ArithmeticOverflow { detail } => write!(f, "arithmetic overflow: {detail}"),
        }
    }
}

impl std::error::Error for LegacyMatchingError {}

/// Caller-supplied specification for a uniform IEEE-754 USD price-bin grid (`PSM-REQ-002`).
///
/// There is no `Default` implementation; callers supply explicit bounds and bin counts.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct PriceBinGridPolicy {
    /// Inclusive lower bound of bin `0` in USD (`>= 0.0`, finite).
    pub lower_bound_usd: f64,
    /// Strictly positive width of each bin in USD (`> 0.0`, finite).
    pub bin_width_usd: f64,
    /// Number of contiguous bins (`>= 1`).
    pub bin_count: usize,
}

/// Deterministic placement of a finite BTC price relative to a [`PriceBinGrid`].
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum PriceBinPlacement {
    /// Price is strictly below `edges[0]`.
    BelowGrid,
    /// Price maps into the specified zero-based bin index (`0..bin_count`).
    InBin(usize),
    /// Price is strictly above `edges[bin_count]`.
    AboveGrid,
}

/// Precomputed IEEE-754 price-bin edges with half-open lower bins and a closed top bin.
///
/// Bins `0..bin_count - 1` cover `[edges[k], edges[k + 1})`, and the top bin `bin_count - 1`
/// covers `[edges[bin_count - 1], edges[bin_count]]`.
#[derive(Debug, Clone, PartialEq)]
pub struct PriceBinGrid {
    policy: PriceBinGridPolicy,
    edges: Vec<f64>,
}

impl PriceBinGrid {
    /// Validates `policy` and precomputes strictly ascending IEEE-754 bin edges.
    ///
    /// # Errors
    ///
    /// Returns [`LegacyMatchingError::InvalidBinGridPolicy`] if bounds are non-finite or out of
    /// domain, `bin_count == 0`, an edge overflows binary64, or ULP absorption prevents strict
    /// edge progression (`edges[k + 1] <= edges[k]`).
    pub fn from_policy(policy: PriceBinGridPolicy) -> Result<Self, LegacyMatchingError> {
        if !policy.lower_bound_usd.is_finite() || policy.lower_bound_usd < 0.0 {
            return Err(LegacyMatchingError::InvalidBinGridPolicy {
                detail: String::from("lower_bound_usd must be finite and >= 0.0"),
            });
        }
        if !policy.bin_width_usd.is_finite() || policy.bin_width_usd <= 0.0 {
            return Err(LegacyMatchingError::InvalidBinGridPolicy {
                detail: String::from("bin_width_usd must be finite and > 0.0"),
            });
        }
        if policy.bin_count == 0 {
            return Err(LegacyMatchingError::InvalidBinGridPolicy {
                detail: String::from("bin_count must be >= 1"),
            });
        }
        let edge_count = policy.bin_count.checked_add(1).ok_or_else(|| {
            LegacyMatchingError::InvalidBinGridPolicy {
                detail: String::from("bin_count + 1 overflows usize"),
            }
        })?;
        let mut edges = Vec::new();
        edges.try_reserve_exact(edge_count).map_err(|_| {
            LegacyMatchingError::InvalidBinGridPolicy {
                detail: String::from("bin_count allocation exceeds addressable capacity"),
            }
        })?;
        let canonical_policy = PriceBinGridPolicy {
            lower_bound_usd: normalize_zero(policy.lower_bound_usd),
            ..policy
        };
        for k in 0..=canonical_policy.bin_count {
            let offset = (k as f64) * canonical_policy.bin_width_usd;
            let edge = normalize_zero(canonical_policy.lower_bound_usd + offset);
            if !edge.is_finite() {
                return Err(LegacyMatchingError::InvalidBinGridPolicy {
                    detail: format!("edge[{k}] is non-finite"),
                });
            }
            if let Some(&prev) = edges.last()
                && edge <= prev
            {
                return Err(LegacyMatchingError::InvalidBinGridPolicy {
                    detail: format!(
                        "ULP absorption or non-ascending edge at k={k}: {edge} <= {prev}"
                    ),
                });
            }
            edges.push(edge);
        }
        Ok(Self {
            policy: canonical_policy,
            edges,
        })
    }

    /// Returns the validated policy that constructed this grid.
    #[must_use]
    pub const fn policy(&self) -> PriceBinGridPolicy {
        self.policy
    }

    /// Returns the precomputed strictly ascending edges (`len == bin_count + 1`).
    #[must_use]
    pub fn edges(&self) -> &[f64] {
        &self.edges
    }

    /// Classifies `btc_price_usd` directly against the precomputed edges with zero division
    /// rounding discrepancy.
    ///
    /// # Errors
    ///
    /// Returns [`LegacyMatchingError::NonFinitePrice`] if `btc_price_usd` is `NaN` or infinite.
    pub fn classify_price(
        &self,
        btc_price_usd: f64,
    ) -> Result<PriceBinPlacement, LegacyMatchingError> {
        if !btc_price_usd.is_finite() {
            return Err(LegacyMatchingError::NonFinitePrice { btc_price_usd });
        }
        if btc_price_usd < self.edges[0] {
            return Ok(PriceBinPlacement::BelowGrid);
        }
        if btc_price_usd > self.edges[self.policy.bin_count] {
            return Ok(PriceBinPlacement::AboveGrid);
        }
        let bin_index =
            self.edges[1..self.policy.bin_count].partition_point(|&edge| edge <= btc_price_usd);
        Ok(PriceBinPlacement::InBin(bin_index))
    }

    fn empty_bins(&self) -> Vec<PriceBinSummary> {
        (0..self.policy.bin_count)
            .map(|bin_index| PriceBinSummary {
                bin_index,
                lower_usd: self.edges[bin_index],
                upper_usd: self.edges[bin_index + 1],
                upper_inclusive: bin_index + 1 == self.policy.bin_count,
                sample_count: 0,
                conditional_mean: None,
            })
            .collect()
    }
}

/// One `(btc_price_usd, outcome)` observation for conditional price-bin aggregation.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct PriceOutcomeSample {
    /// BTC spot or simulated price in USD.
    pub btc_price_usd: f64,
    /// Scalar outcome associated with `btc_price_usd`.
    pub outcome: f64,
}

/// Aggregated sample count and optional conditional mean for a single price bin.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct PriceBinSummary {
    /// Zero-based bin index (`0..bin_count`).
    pub bin_index: usize,
    /// Inclusive lower bound in USD.
    pub lower_usd: f64,
    /// Upper bound in USD (inclusive iff `upper_inclusive` is `true`).
    pub upper_usd: f64,
    /// Whether `upper_usd` is included in this bin (`true` only for the top bin).
    pub upper_inclusive: bool,
    /// Number of observations falling into this bin.
    pub sample_count: usize,
    /// Conditional sample mean, or `None` when `sample_count == 0`.
    pub conditional_mean: Option<f64>,
}

/// Complete binned conditional curve retaining out-of-grid sample counts without clamping.
#[derive(Debug, Clone, PartialEq)]
pub struct BinnedConditionalCurve {
    /// Ordered bin summaries (`0..bin_count`).
    pub bins: Vec<PriceBinSummary>,
    /// Number of samples classified into a grid bin.
    pub in_grid_count: usize,
    /// Number of samples strictly below the grid lower bound.
    pub below_grid_count: usize,
    /// Number of samples strictly above the grid upper bound.
    pub above_grid_count: usize,
}

/// Bins `samples` onto `grid` using Neumaier compensated (overflow-rescaled when needed) means
/// without clamping out-of-grid prices into boundary bins.
///
/// When near-`f64::MAX` outcomes trigger overflow rescaling (`max_abs > f64::MAX / (2 * max(n, 2))`),
/// mixed-scale terms whose magnitude underflows `x / max_abs` in binary64 round to zero prior to
/// compensated summation.
///
/// # Errors
///
/// Returns [`LegacyMatchingError::NonFiniteSample`] at the first sample with a non-finite price
/// or outcome.
pub fn bin_conditional_means(
    grid: &PriceBinGrid,
    samples: &[PriceOutcomeSample],
) -> Result<BinnedConditionalCurve, LegacyMatchingError> {
    let mut bins = grid.empty_bins();
    let mut bin_samples: Vec<Vec<f64>> = vec![Vec::new(); bins.len()];
    let mut in_grid_count = 0_usize;
    let mut below_grid_count = 0_usize;
    let mut above_grid_count = 0_usize;
    for (index, sample) in samples.iter().enumerate() {
        if !sample.btc_price_usd.is_finite() || !sample.outcome.is_finite() {
            return Err(LegacyMatchingError::NonFiniteSample { index });
        }
        match grid.classify_price(sample.btc_price_usd)? {
            PriceBinPlacement::BelowGrid => below_grid_count += 1,
            PriceBinPlacement::AboveGrid => above_grid_count += 1,
            PriceBinPlacement::InBin(bin_index) => {
                in_grid_count += 1;
                bin_samples[bin_index].push(normalize_zero(sample.outcome));
            }
        }
    }
    for (bin, values) in bins.iter_mut().zip(bin_samples.iter()) {
        if !values.is_empty() {
            bin.sample_count = values.len();
            bin.conditional_mean = Some(compensated_mean(values));
        }
    }
    Ok(BinnedConditionalCurve {
        bins,
        in_grid_count,
        below_grid_count,
        above_grid_count,
    })
}

/// The six public miners present in `v1.2.0` `stress_test_data.csv` (`CONCEPT.md` Table 3 Row 10).
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub enum LegacyNamedMiner {
    /// TeraWulf Inc. (`WULF`).
    Wulf,
    /// Cipher Mining Inc. (`CIFR`).
    Cifr,
    /// Core Scientific, Inc. (`CORZ`).
    Corz,
    /// MARA Holdings, Inc. (`MARA`).
    Mara,
    /// Riot Platforms, Inc. (`RIOT`).
    Riot,
    /// CleanSpark, Inc. (`CLSK`).
    Clsk,
}

impl LegacyNamedMiner {
    /// Canonical list of all six miners tracked in `stress_test_data.csv`.
    pub const ALL: [Self; 6] = [
        Self::Wulf,
        Self::Cifr,
        Self::Corz,
        Self::Mara,
        Self::Riot,
        Self::Clsk,
    ];

    /// Returns the uppercase ticker string matching `stress_test_data.csv` and SEC filings.
    #[must_use]
    pub const fn as_str(self) -> &'static str {
        match self {
            Self::Wulf => "WULF",
            Self::Cifr => "CIFR",
            Self::Corz => "CORZ",
            Self::Mara => "MARA",
            Self::Riot => "RIOT",
            Self::Clsk => "CLSK",
        }
    }

    /// Converts this legacy miner identifier to its corresponding Table 3 [`MinerTicker`].
    #[must_use]
    pub const fn to_miner_ticker(self) -> MinerTicker {
        match self {
            Self::Wulf => MinerTicker::Wulf,
            Self::Cifr => MinerTicker::Cifr,
            Self::Corz => MinerTicker::Corz,
            Self::Mara => MinerTicker::Mara,
            Self::Riot => MinerTicker::Riot,
            Self::Clsk => MinerTicker::Clsk,
        }
    }

    /// Converts a Table 3 [`MinerTicker`] if it belongs to the `v1.2.0` 6-firm stress cohort.
    #[must_use]
    pub const fn from_miner_ticker(ticker: MinerTicker) -> Option<Self> {
        match ticker {
            MinerTicker::Wulf => Some(Self::Wulf),
            MinerTicker::Cifr => Some(Self::Cifr),
            MinerTicker::Corz => Some(Self::Corz),
            MinerTicker::Mara => Some(Self::Mara),
            MinerTicker::Riot => Some(Self::Riot),
            MinerTicker::Clsk => Some(Self::Clsk),
            MinerTicker::Iren | MinerTicker::Bitf | MinerTicker::Hut => None,
        }
    }

    const fn capitulation_from_row(self, row: &LegacyStressTestRow) -> f64 {
        match self {
            Self::Wulf => row.cap_wulf,
            Self::Cifr => row.cap_cifr,
            Self::Corz => row.cap_corz,
            Self::Mara => row.cap_mara,
            Self::Riot => row.cap_riot,
            Self::Clsk => row.cap_clsk,
        }
    }
}

impl fmt::Display for LegacyNamedMiner {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(self.as_str())
    }
}

/// Binned conditional curves derived from archived `v1.2.0` `stress_test_data.csv` rows.
#[derive(Debug, Clone, PartialEq)]
pub struct BinnedLegacyStressCurves {
    /// Binned mining difficulty multiplier curve (`difficulty_factor`).
    pub difficulty_factor: BinnedConditionalCurve,
    /// Binned fractional security degradation curve (`security_degradation`).
    pub security_degradation: BinnedConditionalCurve,
    /// Binned capitulation probability curves keyed by [`LegacyNamedMiner`].
    pub miner_capitulation: BTreeMap<LegacyNamedMiner, BinnedConditionalCurve>,
}

/// Validates and bins immutable `v1.2.0` stress-test rows onto `grid`, rejecting any row that
/// falls outside `grid` so a misconfigured grid never silently censors `stress_test_data.csv`.
///
/// # Errors
///
/// Returns [`LegacyMatchingError::EmptyLegacyStressRows`] if `rows` is empty,
/// [`LegacyMatchingError::InvalidLegacyStressRow`] if any numeric field violates its domain, or
/// [`LegacyMatchingError::LegacyStressPriceOutsideGrid`] if any row price lies outside `grid`.
pub fn bin_legacy_stress_test_curves(
    grid: &PriceBinGrid,
    rows: &[LegacyStressTestRow],
) -> Result<BinnedLegacyStressCurves, LegacyMatchingError> {
    if rows.is_empty() {
        return Err(LegacyMatchingError::EmptyLegacyStressRows);
    }
    let mut difficulty_samples = Vec::with_capacity(rows.len());
    let mut degradation_samples = Vec::with_capacity(rows.len());
    let mut miner_samples: BTreeMap<LegacyNamedMiner, Vec<PriceOutcomeSample>> =
        LegacyNamedMiner::ALL
            .into_iter()
            .map(|miner| (miner, Vec::with_capacity(rows.len())))
            .collect();

    for (row_index, row) in rows.iter().enumerate() {
        if !row.btc_price_usd.is_finite() || row.btc_price_usd <= 0.0 {
            return Err(LegacyMatchingError::InvalidLegacyStressRow {
                row_index,
                detail: String::from("btc_price_usd must be finite and > 0.0"),
            });
        }
        if !row.difficulty_factor.is_finite() || row.difficulty_factor <= 0.0 {
            return Err(LegacyMatchingError::InvalidLegacyStressRow {
                row_index,
                detail: String::from("difficulty_factor must be finite and > 0.0"),
            });
        }
        if !row.security_degradation.is_finite() || !(0.0..=1.0).contains(&row.security_degradation)
        {
            return Err(LegacyMatchingError::InvalidLegacyStressRow {
                row_index,
                detail: String::from("security_degradation must be finite and in [0.0, 1.0]"),
            });
        }
        match grid.classify_price(row.btc_price_usd)? {
            PriceBinPlacement::InBin(_) => {}
            PriceBinPlacement::BelowGrid | PriceBinPlacement::AboveGrid => {
                return Err(LegacyMatchingError::LegacyStressPriceOutsideGrid {
                    row_index,
                    btc_price_usd: row.btc_price_usd,
                });
            }
        }
        difficulty_samples.push(PriceOutcomeSample {
            btc_price_usd: row.btc_price_usd,
            outcome: row.difficulty_factor,
        });
        degradation_samples.push(PriceOutcomeSample {
            btc_price_usd: row.btc_price_usd,
            outcome: row.security_degradation,
        });
        for miner in LegacyNamedMiner::ALL {
            let cap = miner.capitulation_from_row(row);
            if !cap.is_finite() || !(0.0..=1.0).contains(&cap) {
                return Err(LegacyMatchingError::InvalidLegacyStressRow {
                    row_index,
                    detail: format!(
                        "capitulation probability for {miner} must be finite and in [0.0, 1.0]"
                    ),
                });
            }
            if let Some(vec) = miner_samples.get_mut(&miner) {
                vec.push(PriceOutcomeSample {
                    btc_price_usd: row.btc_price_usd,
                    outcome: cap,
                });
            }
        }
    }

    let difficulty_factor = bin_conditional_means(grid, &difficulty_samples)?;
    let security_degradation = bin_conditional_means(grid, &degradation_samples)?;
    let mut miner_capitulation = BTreeMap::new();
    for (miner, samples) in miner_samples {
        miner_capitulation.insert(miner, bin_conditional_means(grid, &samples)?);
    }
    Ok(BinnedLegacyStressCurves {
        difficulty_factor,
        security_degradation,
        miner_capitulation,
    })
}

/// One jointly populated price bin retained for matched-curve scoring.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct MatchedPriceBin {
    /// Zero-based bin index (`0..bin_count`).
    pub bin_index: usize,
    /// Inclusive lower bound in USD.
    pub lower_usd: f64,
    /// Upper bound in USD (inclusive iff `upper_inclusive` is `true`).
    pub upper_usd: f64,
    /// Whether `upper_usd` is included in this bin.
    pub upper_inclusive: bool,
    /// Candidate sample count in this bin.
    pub candidate_count: usize,
    /// Reference sample count in this bin.
    pub reference_count: usize,
    /// Candidate conditional mean in this bin.
    pub candidate_mean: f64,
    /// Reference conditional mean in this bin.
    pub reference_mean: f64,
    /// Signed difference (`candidate_mean - reference_mean`).
    pub signed_difference: f64,
}

/// Comparison summary across strictly jointly populated price bins (zero interpolation).
#[derive(Debug, Clone, PartialEq)]
pub struct MatchedBinnedCurveComparison {
    /// Ordered jointly populated bins in ascending `bin_index` order.
    pub matched_bins: Vec<MatchedPriceBin>,
    /// Number of matched jointly populated bins.
    pub matched_bin_count: usize,
    /// Number of bins populated only in `candidate`.
    pub skipped_candidate_only_bins: usize,
    /// Number of bins populated only in `reference`.
    pub skipped_reference_only_bins: usize,
    /// Number of bins empty in both curves.
    pub skipped_both_empty_bins: usize,
    /// Equal-bin RMSE computed with max-absolute-difference rescaling and `libm::sqrt`.
    pub equal_bin_rmse: f64,
    /// Reference-count-weighted RMSE computed with rescaling and `libm::sqrt`.
    pub reference_weighted_rmse: f64,
    /// Online mean signed difference (`candidate - reference`) across matched bins.
    pub mean_signed_difference: f64,
    /// Maximum absolute difference across matched bins.
    pub max_abs_difference: f64,
    /// Tie-aware Spearman rank agreement between candidate and reference bin means.
    pub spearman_rank_agreement: Option<f64>,
}

fn validate_binned_curve(
    curve: &BinnedConditionalCurve,
    label: &str,
) -> Result<(), LegacyMatchingError> {
    if curve.bins.is_empty() {
        return Err(LegacyMatchingError::IncompatibleBinGrids {
            detail: format!("{label} curve has no bins"),
        });
    }
    let last_idx = curve.bins.len() - 1;
    let mut prev_upper: Option<f64> = None;
    let mut total_count = 0_usize;
    for (idx, bin) in curve.bins.iter().enumerate() {
        if bin.bin_index != idx {
            return Err(LegacyMatchingError::IncompatibleBinGrids {
                detail: format!(
                    "{label} curve bin index mismatch at position {idx}: found {}",
                    bin.bin_index
                ),
            });
        }
        if !bin.lower_usd.is_finite()
            || !bin.upper_usd.is_finite()
            || bin.lower_usd < 0.0
            || bin.lower_usd >= bin.upper_usd
        {
            return Err(LegacyMatchingError::IncompatibleBinGrids {
                detail: format!(
                    "{label} curve has invalid bounds at bin {idx}: [{}, {}]",
                    bin.lower_usd, bin.upper_usd
                ),
            });
        }
        if let Some(prev) = prev_upper
            && bin.lower_usd != prev
        {
            return Err(LegacyMatchingError::IncompatibleBinGrids {
                detail: format!(
                    "{label} curve bins are non-contiguous at bin {idx}: lower {} != prev upper {prev}",
                    bin.lower_usd
                ),
            });
        }
        prev_upper = Some(bin.upper_usd);
        let expected_inclusive = idx == last_idx;
        if bin.upper_inclusive != expected_inclusive {
            return Err(LegacyMatchingError::IncompatibleBinGrids {
                detail: format!(
                    "{label} curve upper_inclusive mismatch at bin {idx}: expected {expected_inclusive}, found {}",
                    bin.upper_inclusive
                ),
            });
        }
        if bin.conditional_mean.is_some() != (bin.sample_count > 0) {
            return Err(LegacyMatchingError::IncompatibleBinGrids {
                detail: format!(
                    "{label} curve has inconsistent sample_count and conditional_mean at bin {idx}"
                ),
            });
        }
        if let Some(mean) = bin.conditional_mean
            && !mean.is_finite()
        {
            return Err(LegacyMatchingError::IncompatibleBinGrids {
                detail: format!("{label} curve has non-finite conditional mean at bin {idx}"),
            });
        }
        total_count = total_count.checked_add(bin.sample_count).ok_or_else(|| {
            LegacyMatchingError::IncompatibleBinGrids {
                detail: format!("{label} curve sample_count sum overflows usize"),
            }
        })?;
    }
    if total_count != curve.in_grid_count {
        return Err(LegacyMatchingError::IncompatibleBinGrids {
            detail: format!(
                "{label} curve in_grid_count {} does not equal bin sample_count sum {total_count}",
                curve.in_grid_count
            ),
        });
    }
    Ok(())
}

/// Compares two binned conditional curves strictly on jointly populated bins with zero
/// interpolation of unvisited bins.
///
/// `mean_signed_difference` uses Neumaier compensated summation and switches to `max_abs`
/// rescaling only when unscaled sums could overflow `f64::MAX` (under which mixed-scale terms
/// underflowing `diff / max_abs` round to zero in binary64).
///
/// # Errors
///
/// Returns [`LegacyMatchingError::IncompatibleBinGrids`] if either curve fails structural
/// validation, bin metadata differ, or counts/means are inconsistent,
/// [`LegacyMatchingError::NoMatchedPopulatedBins`] if zero bins are jointly populated, or
/// [`LegacyMatchingError::ArithmeticOverflow`] if a difference or RMSE overflows binary64.
pub fn compare_binned_conditional_curves(
    candidate: &BinnedConditionalCurve,
    reference: &BinnedConditionalCurve,
) -> Result<MatchedBinnedCurveComparison, LegacyMatchingError> {
    validate_binned_curve(candidate, "candidate")?;
    validate_binned_curve(reference, "reference")?;
    if candidate.bins.len() != reference.bins.len() {
        return Err(LegacyMatchingError::IncompatibleBinGrids {
            detail: format!(
                "bin count mismatch: candidate has {}, reference has {}",
                candidate.bins.len(),
                reference.bins.len()
            ),
        });
    }
    let mut matched_bins = Vec::new();
    let mut rank_pairs = Vec::new();
    let mut diffs = Vec::new();
    let mut ref_weights = Vec::new();
    let mut skipped_candidate_only_bins = 0_usize;
    let mut skipped_reference_only_bins = 0_usize;
    let mut skipped_both_empty_bins = 0_usize;

    for (cand, refb) in candidate.bins.iter().zip(reference.bins.iter()) {
        // Validation fixes the index and upper inclusivity by position and length.
        if cand.lower_usd != refb.lower_usd || cand.upper_usd != refb.upper_usd {
            return Err(LegacyMatchingError::IncompatibleBinGrids {
                detail: format!("bin definition mismatch at index {}", cand.bin_index),
            });
        }
        match (cand.conditional_mean, refb.conditional_mean) {
            (None, None) => skipped_both_empty_bins += 1,
            (Some(_), None) => skipped_candidate_only_bins += 1,
            (None, Some(_)) => skipped_reference_only_bins += 1,
            (Some(cand_mean), Some(ref_mean)) => {
                let cand_mean = normalize_zero(cand_mean);
                let ref_mean = normalize_zero(ref_mean);
                let diff = cand_mean - ref_mean;
                if !diff.is_finite() {
                    return Err(LegacyMatchingError::ArithmeticOverflow {
                        detail: format!("bin {} difference overflows binary64", cand.bin_index),
                    });
                }
                let signed_difference = normalize_zero(diff);
                matched_bins.push(MatchedPriceBin {
                    bin_index: cand.bin_index,
                    lower_usd: normalize_zero(cand.lower_usd),
                    upper_usd: normalize_zero(cand.upper_usd),
                    upper_inclusive: cand.upper_inclusive,
                    candidate_count: cand.sample_count,
                    reference_count: refb.sample_count,
                    candidate_mean: cand_mean,
                    reference_mean: ref_mean,
                    signed_difference,
                });
                rank_pairs.push((cand_mean, ref_mean));
                diffs.push(signed_difference);
                ref_weights.push(refb.sample_count as f64);
            }
        }
    }

    if matched_bins.is_empty() {
        return Err(LegacyMatchingError::NoMatchedPopulatedBins);
    }
    let mean_signed_difference = compensated_mean(&diffs);
    let (equal_bin_rmse, max_abs_difference) = rmse_checked(diffs.iter().copied(), None)?;
    let (reference_weighted_rmse, _) = rmse_checked(diffs.iter().copied(), Some(&ref_weights))?;
    let spearman = spearman_checked(&rank_pairs, "curve comparison")?;

    Ok(MatchedBinnedCurveComparison {
        matched_bin_count: matched_bins.len(),
        matched_bins,
        skipped_candidate_only_bins,
        skipped_reference_only_bins,
        skipped_both_empty_bins,
        equal_bin_rmse,
        reference_weighted_rmse,
        mean_signed_difference: normalize_zero(mean_signed_difference),
        max_abs_difference: normalize_zero(max_abs_difference),
        spearman_rank_agreement: spearman,
    })
}

/// One matched firm row pairing a model capitulation probability with a released SEC XBRL filing.
#[derive(Debug, Clone, PartialEq)]
pub struct MatchedMinerFilingContrastRow {
    /// Matched `v1.2.0` named miner.
    pub miner: LegacyNamedMiner,
    /// Reporting period end date (`YYYY-MM-DD`).
    pub period_end_date_utc: String,
    /// SEC EDGAR accession number of the matched filing.
    pub accession_number: String,
    /// SEC acceptance timestamp in UTC Unix milliseconds.
    pub released_at_ms: i64,
    /// Caller-supplied capitulation probability in `[0.0, 1.0]`.
    pub model_capitulation_prob: f64,
    /// Disclosed total financial debt in USD, or `None` when undisclosed.
    pub total_debt_usd: Option<f64>,
    /// Disclosed unrestricted cash and equivalents in USD, or `None` when undisclosed.
    pub cash_and_equivalents_usd: Option<f64>,
    /// Disclosed unrestricted BTC treasury holdings, or `None` when undisclosed.
    pub btc_treasury: Option<f64>,
    /// `total_debt_usd - cash_and_equivalents_usd`, or `None` when either component is undisclosed.
    pub net_debt_ex_btc_usd: Option<f64>,
    /// `total_debt_usd - (cash_and_equivalents_usd + btc_treasury * btc_mark_usd)` when all
    /// inputs are provided and finite.
    pub net_debt_after_btc_mark_usd: Option<f64>,
    /// `total_debt_usd / cash_and_equivalents_usd` when `cash > 0.0`, or `None` when `cash == 0.0`
    /// or either component is undisclosed.
    pub gross_debt_to_cash_ratio: Option<f64>,
    /// Disclosed operating hashrate in `EH/s` (`None` when unstandardized/undisclosed in SEC XBRL).
    pub active_hashrate_ehs: Option<f64>,
    /// Whether the issuer belongs to the active AI/HPC colocation pivot cohort.
    pub is_ai_pivot_cohort: bool,
}

/// Cross-firm balance-sheet distress contrast for Row 10 without inventing undisclosed `EH/s`.
#[derive(Debug, Clone, PartialEq)]
pub struct MatchedMinerFilingContrast {
    /// Target reporting period end date (`YYYY-MM-DD`).
    pub period_end_date_utc: String,
    /// Evaluation release cutoff in UTC Unix milliseconds.
    pub evaluation_as_of_ms: i64,
    /// Optional BTC spot mark price used for `net_debt_after_btc_mark_usd`.
    pub btc_mark_usd: Option<f64>,
    /// Matched firm rows ordered according to the input `firm_scores` slice.
    pub rows: Vec<MatchedMinerFilingContrastRow>,
    /// Miners present in `firm_scores` without an eligible released filing for the period.
    pub unmatched_miners: Vec<LegacyNamedMiner>,
    /// Spearman rank agreement between `model_capitulation_prob` and `net_debt_ex_btc_usd`.
    pub spearman_vs_net_debt_ex_btc: Option<f64>,
    /// Spearman rank agreement between `model_capitulation_prob` and `net_debt_after_btc_mark_usd`.
    pub spearman_vs_net_debt_after_btc_mark: Option<f64>,
    /// Spearman rank agreement between `model_capitulation_prob` and `gross_debt_to_cash_ratio`.
    pub spearman_vs_debt_to_cash_ratio: Option<f64>,
    /// Number of matched filings disclosing `active_hashrate_ehs`.
    pub operational_ehs_disclosed_count: usize,
    /// Spearman rank agreement against disclosed `active_hashrate_ehs` (`None` when `< 2` disclosed).
    pub operational_ehs_spearman: Option<f64>,
}

fn validate_opt_nonneg_balance(
    miner: LegacyNamedMiner,
    metric: &'static str,
    value: Option<f64>,
) -> Result<Option<f64>, LegacyMatchingError> {
    match value {
        None => Ok(None),
        Some(v) if v.is_finite() && v >= 0.0 => Ok(Some(normalize_zero(v))),
        Some(_) => Err(LegacyMatchingError::NonFiniteBalanceSheetMetric { miner, metric }),
    }
}

fn spearman_over_present(
    rows: &[MatchedMinerFilingContrastRow],
    extract: impl Fn(&MatchedMinerFilingContrastRow) -> Option<f64>,
) -> Result<Option<f64>, LegacyMatchingError> {
    let pairs: Vec<(f64, f64)> = rows
        .iter()
        .filter_map(|row| extract(row).map(|val| (row.model_capitulation_prob, val)))
        .collect();
    spearman_checked(&pairs, "miner filing contrast")
}

/// Pairs named miner capitulation probabilities against causally released SEC XBRL filings for
/// a single reporting period end date (`CONCEPT.md` Table 3 Row 10).
///
/// # Errors
///
/// Rejects malformed `period_end_date_utc`, empty or duplicate `firm_scores`, probabilities
/// outside `[0.0, 1.0]`, invalid `btc_mark_usd`, duplicate eligible filings for the same
/// `(miner, period_end_date_utc)`, non-finite balance-sheet metrics, or zero matched filings.
pub fn match_legacy_miners_to_released_filings(
    firm_scores: &[(LegacyNamedMiner, f64)],
    filings: &[MinerFilingDisclosure],
    period_end_date_utc: &str,
    evaluation_as_of_ms: i64,
    btc_mark_usd: Option<f64>,
) -> Result<MatchedMinerFilingContrast, LegacyMatchingError> {
    if parse_utc_civil_day(period_end_date_utc).is_none() {
        return Err(LegacyMatchingError::InvalidEvaluationPeriodDate {
            period_end_date_utc: String::from(period_end_date_utc),
        });
    }
    if firm_scores.is_empty() {
        return Err(LegacyMatchingError::EmptyFirmScores);
    }
    if let Some(mark) = btc_mark_usd
        && (!mark.is_finite() || mark <= 0.0)
    {
        return Err(LegacyMatchingError::InvalidBtcMarkPrice { btc_mark_usd: mark });
    }

    let mut seen_miners = BTreeSet::new();
    for &(miner, probability) in firm_scores {
        if !seen_miners.insert(miner) {
            return Err(LegacyMatchingError::DuplicateFirmScore { miner });
        }
        if !probability.is_finite() || !(0.0..=1.0).contains(&probability) {
            return Err(LegacyMatchingError::InvalidFirmProbability { miner, probability });
        }
    }

    let mut eligible: BTreeMap<LegacyNamedMiner, &MinerFilingDisclosure> = BTreeMap::new();
    for filing in filings {
        if filing.released_at_ms > evaluation_as_of_ms
            || filing.period.period_end_date_utc != period_end_date_utc
        {
            continue;
        }
        let Some(miner) = LegacyNamedMiner::from_miner_ticker(filing.ticker) else {
            continue;
        };
        if eligible.insert(miner, filing).is_some() {
            return Err(LegacyMatchingError::DuplicateEligibleMinerFiling {
                miner,
                period_end_date_utc: String::from(period_end_date_utc),
            });
        }
    }

    let mut rows = Vec::new();
    let mut unmatched_miners = Vec::new();
    for &(miner, model_capitulation_prob) in firm_scores {
        let Some(filing) = eligible.get(&miner) else {
            unmatched_miners.push(miner);
            continue;
        };
        let total_debt_usd =
            validate_opt_nonneg_balance(miner, "total_debt_usd", filing.total_debt_usd)?;
        let cash_and_equivalents_usd = validate_opt_nonneg_balance(
            miner,
            "cash_and_equivalents_usd",
            filing.cash_and_equivalents_usd,
        )?;
        let btc_treasury = validate_opt_nonneg_balance(miner, "btc_treasury", filing.btc_treasury)?;
        let active_hashrate_ehs =
            validate_opt_nonneg_balance(miner, "active_hashrate_ehs", filing.active_hashrate_ehs)?;

        let net_debt_ex_btc_usd = match (total_debt_usd, cash_and_equivalents_usd) {
            (Some(debt), Some(cash)) => {
                let net = debt - cash;
                if !net.is_finite() {
                    return Err(LegacyMatchingError::NonFiniteBalanceSheetMetric {
                        miner,
                        metric: "net_debt_ex_btc_usd",
                    });
                }
                Some(normalize_zero(net))
            }
            _ => None,
        };

        let net_debt_after_btc_mark_usd = match (
            total_debt_usd,
            cash_and_equivalents_usd,
            btc_treasury,
            btc_mark_usd,
        ) {
            (Some(debt), Some(cash), Some(btc), Some(mark)) => {
                let btc_val = btc * mark;
                let liquidity = cash + btc_val;
                let net_after = debt - liquidity;
                // With finite cash and debt, overflow in either intermediate
                // propagates through the addition and subtraction to net_after.
                if !net_after.is_finite() {
                    return Err(LegacyMatchingError::NonFiniteBalanceSheetMetric {
                        miner,
                        metric: "net_debt_after_btc_mark_usd",
                    });
                }
                Some(normalize_zero(net_after))
            }
            _ => None,
        };

        let gross_debt_to_cash_ratio = match (total_debt_usd, cash_and_equivalents_usd) {
            (Some(debt), Some(cash)) if cash > 0.0 => {
                let ratio = debt / cash;
                if !ratio.is_finite() {
                    return Err(LegacyMatchingError::NonFiniteBalanceSheetMetric {
                        miner,
                        metric: "gross_debt_to_cash_ratio",
                    });
                }
                Some(normalize_zero(ratio))
            }
            _ => None,
        };

        rows.push(MatchedMinerFilingContrastRow {
            miner,
            period_end_date_utc: filing.period.period_end_date_utc.clone(),
            accession_number: filing.accession_number.clone(),
            released_at_ms: filing.released_at_ms,
            model_capitulation_prob: normalize_zero(model_capitulation_prob),
            total_debt_usd,
            cash_and_equivalents_usd,
            btc_treasury,
            net_debt_ex_btc_usd,
            net_debt_after_btc_mark_usd,
            gross_debt_to_cash_ratio,
            active_hashrate_ehs,
            is_ai_pivot_cohort: filing.is_ai_pivot_cohort,
        });
    }

    if rows.is_empty() {
        return Err(LegacyMatchingError::NoMatchedMinerFilings);
    }

    let spearman_vs_net_debt_ex_btc = spearman_over_present(&rows, |r| r.net_debt_ex_btc_usd)?;
    let spearman_vs_net_debt_after_btc_mark = match btc_mark_usd {
        Some(_) => spearman_over_present(&rows, |r| r.net_debt_after_btc_mark_usd)?,
        None => None,
    };
    let spearman_vs_debt_to_cash_ratio =
        spearman_over_present(&rows, |r| r.gross_debt_to_cash_ratio)?;
    let operational_ehs_disclosed_count = rows
        .iter()
        .filter(|r| r.active_hashrate_ehs.is_some())
        .count();
    let operational_ehs_spearman = spearman_over_present(&rows, |r| r.active_hashrate_ehs)?;

    Ok(MatchedMinerFilingContrast {
        period_end_date_utc: String::from(period_end_date_utc),
        evaluation_as_of_ms,
        btc_mark_usd,
        rows,
        unmatched_miners,
        spearman_vs_net_debt_ex_btc,
        spearman_vs_net_debt_after_btc_mark,
        spearman_vs_debt_to_cash_ratio,
        operational_ehs_disclosed_count,
        operational_ehs_spearman,
    })
}

/// Candidate metrics keyed to an archived `v1.2.0` hashrate concentration scenario label.
#[derive(Debug, Clone, PartialEq)]
pub struct ConcentrationScenarioCandidate {
    /// Exact scenario label matching `LegacyHashrateConcentrationRow::scenario`.
    pub scenario: String,
    /// Candidate 51% Nakamoto coefficient (`>= 1.0`, finite).
    pub nakamoto_coeff_51: f64,
    /// Candidate lower-bound beneficial-entity HHI in `[0.0, 1.0]`.
    pub hhi_entity_lower_bound: f64,
    /// Candidate upper-bound beneficial-entity HHI in `[hhi_entity_lower_bound, 1.0]`.
    pub hhi_entity_upper_bound: f64,
    /// Optional BIP-110 signaling share in `[0.0, 1.0]`; `v1.2.0` has no equivalent (`None`).
    pub bip110_signaling_share: Option<f64>,
}

/// One matched concentration scenario row ordered canonically by `legacy_rows`.
#[derive(Debug, Clone, PartialEq)]
pub struct MatchedConcentrationScenarioRow {
    /// Exact scenario label.
    pub scenario: String,
    /// Archived top-entity share in `(0.0, 1.0]`.
    pub legacy_top_entity_share: f64,
    /// Archived Nakamoto coefficient (`>= 1`).
    pub legacy_nakamoto_coeff: u32,
    /// Archived HHI converted to unit scale (`hhi_points * 1e-4`).
    pub legacy_hhi_unit: f64,
    /// Archived concentration resilience score in `[0.0, 100.0]`.
    pub legacy_cr_score: f64,
    /// Always `None` because `v1.2.0` did not model BIP-110 signaling shares.
    pub legacy_bip110_signaling_share: Option<f64>,
    /// Candidate 51% Nakamoto coefficient.
    pub candidate_nakamoto_coeff_51: f64,
    /// Candidate lower-bound beneficial-entity HHI.
    pub candidate_hhi_entity_lower_bound: f64,
    /// Candidate upper-bound beneficial-entity HHI.
    pub candidate_hhi_entity_upper_bound: f64,
    /// Optional candidate BIP-110 signaling share.
    pub candidate_bip110_signaling_share: Option<f64>,
    /// Signed difference (`candidate_hhi_entity_lower_bound - legacy_hhi_unit`).
    pub hhi_lower_signed_difference: f64,
    /// Signed difference (`candidate_hhi_entity_upper_bound - legacy_hhi_unit`).
    pub hhi_upper_signed_difference: f64,
}

/// Matched `v1.2.0` vs candidate hashrate concentration comparison (`CONCEPT.md` Table 3 Row 11).
#[derive(Debug, Clone, PartialEq)]
pub struct MatchedConcentrationScenarios {
    /// Matched scenario rows in canonical `legacy_rows` order.
    pub rows: Vec<MatchedConcentrationScenarioRow>,
    /// Spearman rank agreement between candidate and legacy Nakamoto coefficients.
    pub nakamoto_coeff_spearman: Option<f64>,
    /// Spearman rank agreement between candidate lower-bound HHI and legacy unit-scale HHI.
    pub hhi_lower_bound_spearman: Option<f64>,
    /// Spearman rank agreement between candidate upper-bound HHI and legacy unit-scale HHI.
    pub hhi_upper_bound_spearman: Option<f64>,
    /// Equal-scenario RMSE of candidate lower-bound HHI vs legacy unit-scale HHI.
    pub hhi_lower_bound_rmse: f64,
    /// Equal-scenario RMSE of candidate upper-bound HHI vs legacy unit-scale HHI.
    pub hhi_upper_bound_rmse: f64,
}

/// Matches candidate concentration metrics one-for-one against archived `v1.2.0` scenarios in
/// canonical `legacy_rows` order (`CONCEPT.md` Table 3 Row 11).
///
/// # Errors
///
/// Rejects empty or malformed `legacy_rows`, duplicate/unknown/missing scenario labels, or
/// candidate metrics outside their finite domain bounds.
pub fn match_hashrate_concentration_scenarios(
    legacy_rows: &[LegacyHashrateConcentrationRow],
    candidates: &[ConcentrationScenarioCandidate],
) -> Result<MatchedConcentrationScenarios, LegacyMatchingError> {
    if legacy_rows.is_empty() {
        return Err(LegacyMatchingError::EmptyLegacyConcentrationRows);
    }

    let mut legacy_keys = BTreeSet::new();
    let mut prev_top_share: Option<f64> = None;
    for (row_index, row) in legacy_rows.iter().enumerate() {
        if row.scenario.is_empty() || row.scenario.trim() != row.scenario {
            return Err(LegacyMatchingError::InvalidLegacyConcentrationRow {
                row_index,
                detail: String::from("scenario label must be non-empty and trimmed"),
            });
        }
        if !legacy_keys.insert(row.scenario.as_str()) {
            return Err(LegacyMatchingError::InvalidLegacyConcentrationRow {
                row_index,
                detail: format!("duplicate legacy scenario label {:?}", row.scenario),
            });
        }
        if !row.top_entity_share.is_finite()
            || row.top_entity_share <= 0.0
            || row.top_entity_share > 1.0
        {
            return Err(LegacyMatchingError::InvalidLegacyConcentrationRow {
                row_index,
                detail: String::from("top_entity_share must be finite and in (0.0, 1.0]"),
            });
        }
        if let Some(prev) = prev_top_share
            && row.top_entity_share <= prev
        {
            return Err(LegacyMatchingError::InvalidLegacyConcentrationRow {
                row_index,
                detail: String::from("top_entity_share must be strictly ascending"),
            });
        }
        prev_top_share = Some(row.top_entity_share);
        if row.nakamoto_coeff == 0 {
            return Err(LegacyMatchingError::InvalidLegacyConcentrationRow {
                row_index,
                detail: String::from("nakamoto_coeff must be >= 1"),
            });
        }
        let hhi_unit = row.hhi_unit_scale();
        if !hhi_unit.is_finite() || hhi_unit <= 0.0 || hhi_unit > 1.0 {
            return Err(LegacyMatchingError::InvalidLegacyConcentrationRow {
                row_index,
                detail: String::from("hhi_unit_scale must be finite and in (0.0, 1.0]"),
            });
        }
        if !row.cr_score.is_finite() || !(0.0..=100.0).contains(&row.cr_score) {
            return Err(LegacyMatchingError::InvalidLegacyConcentrationRow {
                row_index,
                detail: String::from("cr_score must be finite and in [0.0, 100.0]"),
            });
        }
    }

    let mut cand_map: BTreeMap<&str, &ConcentrationScenarioCandidate> = BTreeMap::new();
    for cand in candidates {
        if !cand_map.is_empty() && cand_map.contains_key(cand.scenario.as_str()) {
            return Err(LegacyMatchingError::DuplicateScenarioKey {
                scenario: cand.scenario.clone(),
            });
        }
        if !legacy_keys.contains(cand.scenario.as_str()) {
            return Err(LegacyMatchingError::UnknownScenarioKey {
                scenario: cand.scenario.clone(),
            });
        }
        if !cand.nakamoto_coeff_51.is_finite() || cand.nakamoto_coeff_51 < 1.0 {
            return Err(LegacyMatchingError::InvalidConcentrationCandidate {
                scenario: cand.scenario.clone(),
                detail: String::from("nakamoto_coeff_51 must be finite and >= 1.0"),
            });
        }
        if !cand.hhi_entity_lower_bound.is_finite()
            || !cand.hhi_entity_upper_bound.is_finite()
            || cand.hhi_entity_lower_bound < 0.0
            || cand.hhi_entity_upper_bound > 1.0
            || cand.hhi_entity_lower_bound > cand.hhi_entity_upper_bound
        {
            return Err(LegacyMatchingError::InvalidConcentrationCandidate {
                scenario: cand.scenario.clone(),
                detail: String::from("HHI bounds must be finite with 0.0 <= lower <= upper <= 1.0"),
            });
        }
        if let Some(share) = cand.bip110_signaling_share
            && (!share.is_finite() || !(0.0..=1.0).contains(&share))
        {
            return Err(LegacyMatchingError::InvalidConcentrationCandidate {
                scenario: cand.scenario.clone(),
                detail: String::from("bip110_signaling_share must be finite and in [0.0, 1.0]"),
            });
        }
        cand_map.insert(cand.scenario.as_str(), cand);
    }

    let mut rows = Vec::with_capacity(legacy_rows.len());
    let mut nak_pairs = Vec::with_capacity(legacy_rows.len());
    let mut hhi_lo_pairs = Vec::with_capacity(legacy_rows.len());
    let mut hhi_hi_pairs = Vec::with_capacity(legacy_rows.len());
    let mut hhi_lo_diffs = Vec::with_capacity(legacy_rows.len());
    let mut hhi_hi_diffs = Vec::with_capacity(legacy_rows.len());

    for legacy in legacy_rows {
        let Some(cand) = cand_map.get(legacy.scenario.as_str()) else {
            return Err(LegacyMatchingError::MissingScenarioKey {
                scenario: legacy.scenario.clone(),
            });
        };
        let legacy_hhi_unit = legacy.hhi_unit_scale();
        let lo_diff = normalize_zero(cand.hhi_entity_lower_bound - legacy_hhi_unit);
        let hi_diff = normalize_zero(cand.hhi_entity_upper_bound - legacy_hhi_unit);
        nak_pairs.push((cand.nakamoto_coeff_51, f64::from(legacy.nakamoto_coeff)));
        hhi_lo_pairs.push((cand.hhi_entity_lower_bound, legacy_hhi_unit));
        hhi_hi_pairs.push((cand.hhi_entity_upper_bound, legacy_hhi_unit));
        hhi_lo_diffs.push(lo_diff);
        hhi_hi_diffs.push(hi_diff);
        rows.push(MatchedConcentrationScenarioRow {
            scenario: legacy.scenario.clone(),
            legacy_top_entity_share: legacy.top_entity_share,
            legacy_nakamoto_coeff: legacy.nakamoto_coeff,
            legacy_hhi_unit,
            legacy_cr_score: normalize_zero(legacy.cr_score),
            legacy_bip110_signaling_share: None,
            candidate_nakamoto_coeff_51: cand.nakamoto_coeff_51,
            candidate_hhi_entity_lower_bound: normalize_zero(cand.hhi_entity_lower_bound),
            candidate_hhi_entity_upper_bound: normalize_zero(cand.hhi_entity_upper_bound),
            candidate_bip110_signaling_share: cand.bip110_signaling_share.map(normalize_zero),
            hhi_lower_signed_difference: lo_diff,
            hhi_upper_signed_difference: hi_diff,
        });
    }

    let (hhi_lower_bound_rmse, _) = rmse_checked(hhi_lo_diffs.into_iter(), None)?;
    let (hhi_upper_bound_rmse, _) = rmse_checked(hhi_hi_diffs.into_iter(), None)?;

    let nakamoto_coeff_spearman = spearman_checked(&nak_pairs, "Nakamoto rank pair")?;
    let hhi_lower_bound_spearman = spearman_checked(&hhi_lo_pairs, "lower-bound HHI")?;
    let hhi_upper_bound_spearman = spearman_checked(&hhi_hi_pairs, "upper-bound HHI")?;

    Ok(MatchedConcentrationScenarios {
        rows,
        nakamoto_coeff_spearman,
        hhi_lower_bound_spearman,
        hhi_upper_bound_spearman,
        hhi_lower_bound_rmse,
        hhi_upper_bound_rmse,
    })
}

/// Candidate elapsed-month BTC outflow observation (`outflow_btc > 0` = net outflow, `< 0` = net
/// inflow) matched against an undated `v1.2.0` institutional exit cascade month.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct ExitCascadeMonthCandidate {
    /// Zero-based elapsed month index (`0..=max_month`).
    pub month: u32,
    /// Net BTC outflow for the elapsed month (negative permitted for net inflows).
    pub outflow_btc: f64,
}

/// One matched elapsed month in an institutional exit cascade contrast.
#[derive(Debug, Clone, PartialEq)]
pub struct MatchedExitCascadeMonthRow {
    /// Zero-based elapsed month index.
    pub month: u32,
    /// Archived pollution rate at this elapsed month.
    pub legacy_pollution_rate: f64,
    /// Archived BTC price in USD at this elapsed month.
    pub legacy_btc_price_usd: f64,
    /// Tickers exiting during this elapsed month in the legacy ledger.
    pub legacy_exits_this_month: Vec<String>,
    /// Legacy BTC sold during this elapsed month.
    pub legacy_btc_sold_this_month: f64,
    /// Running cumulative legacy BTC sold through `month`.
    pub legacy_cumulative_btc_sold: f64,
    /// Running cumulative count of triggered legacy holders through `month`.
    pub legacy_triggered_holder_count: usize,
    /// Archived closing institutional BTC balance.
    pub legacy_remaining_institutional_btc: f64,
    /// Candidate net BTC outflow during this elapsed month.
    pub candidate_outflow_btc: f64,
    /// Running cumulative candidate net BTC outflow through `month`.
    pub candidate_cumulative_outflow_btc: f64,
    /// Monthly signed difference (`candidate_outflow_btc - legacy_btc_sold_this_month`).
    pub monthly_signed_difference_btc: f64,
    /// Cumulative signed difference (`candidate_cumulative_outflow_btc - legacy_cumulative_btc_sold`).
    pub cumulative_signed_difference_btc: f64,
}

/// Matched undated institutional exit cascade contrast (`CONCEPT.md` Table 3 Row 12).
#[derive(Debug, Clone, PartialEq)]
pub struct MatchedInstitutionalExitCascade {
    /// Matched elapsed-month rows ordered `0..=terminal_month`.
    pub rows: Vec<MatchedExitCascadeMonthRow>,
    /// Opening sum of BTC holdings across `legacy_risk`.
    pub opening_institutional_btc: f64,
    /// Final elapsed month covered by the contiguous candidate prefix.
    pub terminal_month: u32,
    /// Cumulative legacy BTC sold through `terminal_month`.
    pub terminal_legacy_cumulative_btc_sold: f64,
    /// Cumulative triggered legacy holders through `terminal_month`.
    pub terminal_legacy_triggered_holder_count: usize,
    /// Cumulative candidate net BTC outflow through `terminal_month`.
    pub terminal_candidate_cumulative_outflow_btc: f64,
    /// Terminal cumulative signed difference (`candidate - legacy`).
    pub terminal_cumulative_signed_difference_btc: f64,
    /// Spearman rank agreement between monthly candidate outflow and legacy monthly BTC sold.
    pub monthly_outflow_spearman: Option<f64>,
    /// Spearman rank agreement between cumulative candidate outflow and legacy cumulative BTC sold.
    pub cumulative_outflow_spearman: Option<f64>,
}

fn is_valid_uppercase_ticker(ticker: &str) -> bool {
    !ticker.is_empty()
        && ticker
            .bytes()
            .all(|b| b.is_ascii_uppercase() || b.is_ascii_digit())
}

/// Reconciles `legacy_cascade` against `legacy_risk` and matches a contiguous elapsed-month
/// prefix `0..=max_month` of candidate BTC outflows (`CONCEPT.md` Table 3 Row 12).
///
/// # Errors
///
/// Rejects invalid tolerance, empty or malformed legacy rows, cascade/risk inventory or trigger
/// timing mismatches, duplicate/unknown candidate months, non-finite outflows, or gaps in the
/// elapsed-month prefix `0..=max_month`.
pub fn match_institutional_exit_cascade_months(
    legacy_cascade: &[LegacyInstitutionalExitCascadeRow],
    legacy_risk: &[LegacyInstitutionalExitRiskRow],
    candidates: &[ExitCascadeMonthCandidate],
    cascade_conservation_abs_tol: f64,
) -> Result<MatchedInstitutionalExitCascade, LegacyMatchingError> {
    if !cascade_conservation_abs_tol.is_finite()
        || !(0.0..1.0).contains(&cascade_conservation_abs_tol)
    {
        return Err(LegacyMatchingError::InvalidCascadeTolerance);
    }
    if legacy_cascade.is_empty() {
        return Err(LegacyMatchingError::EmptyLegacyCascadeRows);
    }
    if legacy_risk.is_empty() {
        return Err(LegacyMatchingError::EmptyLegacyRiskRows);
    }

    let mut risk_map: BTreeMap<&str, &LegacyInstitutionalExitRiskRow> = BTreeMap::new();
    let mut opening_institutional_btc = 0.0_f64;
    for (row_index, risk) in legacy_risk.iter().enumerate() {
        if !is_valid_uppercase_ticker(&risk.ticker) {
            return Err(LegacyMatchingError::InvalidLegacyRiskRow {
                row_index,
                detail: format!("invalid uppercase ticker {:?}", risk.ticker),
            });
        }
        if risk_map.insert(risk.ticker.as_str(), risk).is_some() {
            return Err(LegacyMatchingError::InvalidLegacyRiskRow {
                row_index,
                detail: format!("duplicate risk ticker {:?}", risk.ticker),
            });
        }
        if !risk.btc_holdings.is_finite() || risk.btc_holdings <= 0.0 {
            return Err(LegacyMatchingError::InvalidLegacyRiskRow {
                row_index,
                detail: String::from("btc_holdings must be finite and > 0.0"),
            });
        }
        if !risk.usd_at_risk.is_finite() || risk.usd_at_risk <= 0.0 {
            return Err(LegacyMatchingError::InvalidLegacyRiskRow {
                row_index,
                detail: String::from("usd_at_risk must be finite and > 0.0"),
            });
        }
        if !risk.compliance_strictness.is_finite()
            || !(0.0..=1.0).contains(&risk.compliance_strictness)
        {
            return Err(LegacyMatchingError::InvalidLegacyRiskRow {
                row_index,
                detail: String::from("compliance_strictness must be finite and in [0.0, 1.0]"),
            });
        }
        if !risk.pollution_threshold.is_finite()
            || risk.pollution_threshold <= 0.0
            || risk.pollution_threshold > 1.0
        {
            return Err(LegacyMatchingError::InvalidLegacyRiskRow {
                row_index,
                detail: String::from("pollution_threshold must be finite and in (0.0, 1.0]"),
            });
        }
        if !risk.months_to_trigger.is_finite() || risk.months_to_trigger < 0.0 {
            return Err(LegacyMatchingError::InvalidLegacyRiskRow {
                row_index,
                detail: String::from("months_to_trigger must be finite and >= 0.0"),
            });
        }
        if !risk.trigger_prob_24m.is_finite() || !(0.0..=1.0).contains(&risk.trigger_prob_24m) {
            return Err(LegacyMatchingError::InvalidLegacyRiskRow {
                row_index,
                detail: String::from("trigger_prob_24m must be finite and in [0.0, 1.0]"),
            });
        }
        if !risk.price_impact_pct.is_finite() || risk.price_impact_pct < 0.0 {
            return Err(LegacyMatchingError::InvalidLegacyRiskRow {
                row_index,
                detail: String::from("price_impact_pct must be finite and >= 0.0"),
            });
        }
        opening_institutional_btc += risk.btc_holdings;
    }
    if !opening_institutional_btc.is_finite() {
        return Err(LegacyMatchingError::ArithmeticOverflow {
            detail: String::from("opening institutional BTC holdings overflow"),
        });
    }

    let mut remaining_tickers: BTreeMap<&str, &LegacyInstitutionalExitRiskRow> = risk_map.clone();
    let mut expected_remaining = opening_institutional_btc;
    let first = &legacy_cascade[0];
    let opening_ledger = first.remaining_institutional_btc + first.btc_sold_this_month;
    if !opening_ledger.is_finite()
        || (opening_institutional_btc - opening_ledger).abs() > cascade_conservation_abs_tol
    {
        return Err(LegacyMatchingError::CascadeRiskReconciliation {
            month: first.month,
            detail: format!(
                "opening inventory {opening_institutional_btc} BTC disagrees with ledger {opening_ledger} BTC"
            ),
        });
    }

    for (row_index, row) in legacy_cascade.iter().enumerate() {
        if row.month as usize != row_index {
            return Err(LegacyMatchingError::InvalidLegacyCascadeRow {
                row_index,
                detail: format!("expected contiguous month {row_index}, found {}", row.month),
            });
        }
        if !row.pollution_rate.is_finite() || !(0.0..=1.0).contains(&row.pollution_rate) {
            return Err(LegacyMatchingError::InvalidLegacyCascadeRow {
                row_index,
                detail: String::from("pollution_rate must be finite and in [0.0, 1.0]"),
            });
        }
        if !row.btc_price_usd.is_finite() || row.btc_price_usd <= 0.0 {
            return Err(LegacyMatchingError::InvalidLegacyCascadeRow {
                row_index,
                detail: String::from("btc_price_usd must be finite and > 0.0"),
            });
        }
        if !row.btc_sold_this_month.is_finite() || row.btc_sold_this_month < 0.0 {
            return Err(LegacyMatchingError::InvalidLegacyCascadeRow {
                row_index,
                detail: String::from("btc_sold_this_month must be finite and >= 0.0"),
            });
        }
        if !row.remaining_institutional_btc.is_finite() || row.remaining_institutional_btc < 0.0 {
            return Err(LegacyMatchingError::InvalidLegacyCascadeRow {
                row_index,
                detail: String::from("remaining_institutional_btc must be finite and >= 0.0"),
            });
        }
        if !row.institutional_pct_remaining.is_finite()
            || !(0.0..=100.0).contains(&row.institutional_pct_remaining)
        {
            return Err(LegacyMatchingError::InvalidLegacyCascadeRow {
                row_index,
                detail: String::from(
                    "institutional_pct_remaining must be finite and in [0.0, 100.0]",
                ),
            });
        }
        if row.exits_this_month.is_empty() && row.btc_sold_this_month != 0.0 {
            return Err(LegacyMatchingError::CascadeRiskReconciliation {
                month: row.month,
                detail: format!(
                    "zero exiting holders cannot sell {} BTC",
                    row.btc_sold_this_month
                ),
            });
        }
        let mut expected_sold = 0.0_f64;
        for ticker in &row.exits_this_month {
            let Some(risk) = remaining_tickers.remove(ticker.as_str()) else {
                return Err(LegacyMatchingError::CascadeRiskReconciliation {
                    month: row.month,
                    detail: format!("unknown or duplicate exiting ticker {ticker:?}"),
                });
            };
            if (risk.months_to_trigger - f64::from(row.month)).abs() != 0.0 {
                return Err(LegacyMatchingError::CascadeRiskReconciliation {
                    month: row.month,
                    detail: format!(
                        "ticker {ticker} months_to_trigger {} disagrees with exit month {}",
                        risk.months_to_trigger, row.month
                    ),
                });
            }
            expected_sold += risk.btc_holdings;
        }
        // Positive finite holdings can only overflow to +infinity, which still
        // exceeds the finite tolerance after subtracting the finite ledger sale.
        if (expected_sold - row.btc_sold_this_month).abs() > cascade_conservation_abs_tol {
            return Err(LegacyMatchingError::CascadeRiskReconciliation {
                month: row.month,
                detail: format!(
                    "exiting holders sum to {expected_sold} BTC, ledger reports {} BTC",
                    row.btc_sold_this_month
                ),
            });
        }
        if (expected_remaining - row.btc_sold_this_month - row.remaining_institutional_btc).abs()
            > cascade_conservation_abs_tol
        {
            return Err(LegacyMatchingError::CascadeRiskReconciliation {
                month: row.month,
                detail: format!(
                    "remaining balance mismatch: expected {}, found {}",
                    expected_remaining - row.btc_sold_this_month,
                    row.remaining_institutional_btc
                ),
            });
        }
        expected_remaining = row.remaining_institutional_btc;
    }

    let last_cascade_month = legacy_cascade[legacy_cascade.len() - 1].month;
    for (ticker, risk) in &remaining_tickers {
        if risk.months_to_trigger <= f64::from(last_cascade_month) {
            return Err(LegacyMatchingError::CascadeRiskReconciliation {
                month: last_cascade_month,
                detail: format!(
                    "ticker {ticker} has months_to_trigger {} <= last month {last_cascade_month} but never exited",
                    risk.months_to_trigger
                ),
            });
        }
    }

    if candidates.is_empty() {
        return Err(LegacyMatchingError::EmptyCascadeCandidates);
    }
    let mut cand_map: BTreeMap<u32, f64> = BTreeMap::new();
    for cand in candidates {
        if !cand.outflow_btc.is_finite() {
            return Err(LegacyMatchingError::InvalidCascadeCandidate {
                month: cand.month,
                detail: String::from("outflow_btc must be finite"),
            });
        }
        if cand.month > last_cascade_month {
            return Err(LegacyMatchingError::UnknownCascadeMonth { month: cand.month });
        }
        if cand_map
            .insert(cand.month, normalize_zero(cand.outflow_btc))
            .is_some()
        {
            return Err(LegacyMatchingError::DuplicateCascadeMonth { month: cand.month });
        }
    }

    let mut rows = Vec::with_capacity(cand_map.len());
    let mut monthly_pairs = Vec::with_capacity(cand_map.len());
    let mut cumulative_pairs = Vec::with_capacity(cand_map.len());
    let mut legacy_cum_sold = 0.0_f64;
    let mut legacy_triggered_count = 0_usize;
    let mut cand_cum_outflow = 0.0_f64;

    for (expected_month_idx, (&month, &candidate_outflow_btc)) in cand_map.iter().enumerate() {
        let expected_month = expected_month_idx as u32;
        if month != expected_month {
            return Err(LegacyMatchingError::NonContiguousCascadePrefix {
                expected_month,
                found_month: month,
            });
        }
        let legacy = &legacy_cascade[month as usize];
        legacy_cum_sold += legacy.btc_sold_this_month;
        legacy_triggered_count += legacy.exits_this_month.len();
        cand_cum_outflow += candidate_outflow_btc;
        if !legacy_cum_sold.is_finite() || !cand_cum_outflow.is_finite() {
            return Err(LegacyMatchingError::ArithmeticOverflow {
                detail: format!("cumulative BTC total overflows at month {month}"),
            });
        }
        let monthly_diff = candidate_outflow_btc - legacy.btc_sold_this_month;
        let cumulative_diff = cand_cum_outflow - legacy_cum_sold;
        if !monthly_diff.is_finite() || !cumulative_diff.is_finite() {
            return Err(LegacyMatchingError::ArithmeticOverflow {
                detail: format!("monthly or cumulative difference overflows at month {month}"),
            });
        }
        monthly_pairs.push((candidate_outflow_btc, legacy.btc_sold_this_month));
        cumulative_pairs.push((cand_cum_outflow, legacy_cum_sold));
        rows.push(MatchedExitCascadeMonthRow {
            month,
            legacy_pollution_rate: normalize_zero(legacy.pollution_rate),
            legacy_btc_price_usd: legacy.btc_price_usd,
            legacy_exits_this_month: legacy.exits_this_month.clone(),
            legacy_btc_sold_this_month: normalize_zero(legacy.btc_sold_this_month),
            legacy_cumulative_btc_sold: normalize_zero(legacy_cum_sold),
            legacy_triggered_holder_count: legacy_triggered_count,
            legacy_remaining_institutional_btc: normalize_zero(legacy.remaining_institutional_btc),
            candidate_outflow_btc: normalize_zero(candidate_outflow_btc),
            candidate_cumulative_outflow_btc: normalize_zero(cand_cum_outflow),
            monthly_signed_difference_btc: normalize_zero(monthly_diff),
            cumulative_signed_difference_btc: normalize_zero(cumulative_diff),
        });
    }

    let monthly_outflow_spearman = spearman_checked(&monthly_pairs, "monthly outflow")?;
    let cumulative_outflow_spearman = spearman_checked(&cumulative_pairs, "cumulative outflow")?;

    let terminal_month = rows[rows.len() - 1].month;
    Ok(MatchedInstitutionalExitCascade {
        rows,
        opening_institutional_btc: normalize_zero(opening_institutional_btc),
        terminal_month,
        terminal_legacy_cumulative_btc_sold: normalize_zero(legacy_cum_sold),
        terminal_legacy_triggered_holder_count: legacy_triggered_count,
        terminal_candidate_cumulative_outflow_btc: normalize_zero(cand_cum_outflow),
        terminal_cumulative_signed_difference_btc: normalize_zero(
            cand_cum_outflow - legacy_cum_sold,
        ),
        monthly_outflow_spearman,
        cumulative_outflow_spearman,
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::dataset::{MinerFilingPeriodKey, MinerSecFormType};

    fn std_grid() -> Result<PriceBinGrid, LegacyMatchingError> {
        PriceBinGrid::from_policy(PriceBinGridPolicy {
            lower_bound_usd: 20_000.0,
            bin_width_usd: 5_000.0,
            bin_count: 16,
        })
    }

    fn sample_stress_row(price: f64, diff: f64, cap: f64, deg: f64) -> LegacyStressTestRow {
        LegacyStressTestRow {
            btc_price_usd: price,
            difficulty_factor: diff,
            cap_wulf: cap,
            cap_cifr: cap,
            cap_corz: cap,
            cap_mara: cap,
            cap_riot: cap,
            cap_clsk: cap,
            security_degradation: deg,
        }
    }

    fn sample_filing(
        ticker: MinerTicker,
        released_at_ms: i64,
        debt: Option<f64>,
        cash: Option<f64>,
        btc: Option<f64>,
        ehs: Option<f64>,
        ai_pivot: bool,
    ) -> MinerFilingDisclosure {
        MinerFilingDisclosure {
            ticker,
            period: MinerFilingPeriodKey {
                issuer_cik: String::from("0001000001"),
                period_end_date_utc: String::from("2026-09-30"),
            },
            form_type: MinerSecFormType::Form10Q,
            accession_number: String::from("0001000001-26-000001"),
            released_at_ms,
            primary_source_uri: String::from("https://www.sec.gov/Archives/edgar/data/1/1/a.htm"),
            fleet_efficiency_j_per_th: None,
            installed_hashrate_ehs: None,
            active_hashrate_ehs: ehs,
            cash_and_equivalents_usd: cash,
            btc_treasury: btc,
            total_debt_usd: debt,
            revolver_drawn_usd: None,
            revolver_limit_usd: None,
            weighted_avg_coupon_pct: None,
            nearest_debt_maturity_utc: None,
            debt_covenant_notes: None,
            fixed_opex_usd_per_day: None,
            power_tariff_usd_per_mwh: None,
            curtailment_credit_usd_per_mwh: None,
            ai_hpc_contracted_revenue_usd_per_day: None,
            ai_hpc_gross_margin_fraction: None,
            is_ai_pivot_cohort: ai_pivot,
        }
    }

    fn sample_conc_rows() -> Vec<LegacyHashrateConcentrationRow> {
        vec![
            LegacyHashrateConcentrationRow {
                scenario: String::from("Base"),
                top_entity_share: 0.30,
                nakamoto_coeff: 3,
                hhi_points: 1600.0,
                cr_score: 50.0,
            },
            LegacyHashrateConcentrationRow {
                scenario: String::from("High"),
                top_entity_share: 0.50,
                nakamoto_coeff: 2,
                hhi_points: 2800.0,
                cr_score: 35.0,
            },
        ]
    }

    fn sample_cascade_and_risk() -> (
        Vec<LegacyInstitutionalExitCascadeRow>,
        Vec<LegacyInstitutionalExitRiskRow>,
    ) {
        let risk = vec![
            LegacyInstitutionalExitRiskRow {
                holder: String::from("Fund A"),
                ticker: String::from("FNDA"),
                btc_holdings: 100.0,
                usd_at_risk: 1000.0,
                compliance_strictness: 0.9,
                pollution_threshold: 0.1,
                months_to_trigger: 1.0,
                trigger_prob_24m: 1.0,
                price_impact_pct: 1.0,
                jurisdiction: String::from("US"),
            },
            LegacyInstitutionalExitRiskRow {
                holder: String::from("Fund B"),
                ticker: String::from("FNDB"),
                btc_holdings: 200.0,
                usd_at_risk: 2000.0,
                compliance_strictness: 0.5,
                pollution_threshold: 0.2,
                months_to_trigger: 5.0,
                trigger_prob_24m: 0.5,
                price_impact_pct: 2.0,
                jurisdiction: String::from("US"),
            },
        ];
        let cascade = vec![
            LegacyInstitutionalExitCascadeRow {
                month: 0,
                pollution_rate: 0.05,
                btc_price_usd: 90_000.0,
                exits_this_month: vec![],
                btc_sold_this_month: 0.0,
                remaining_institutional_btc: 300.0,
                institutional_pct_remaining: 100.0,
            },
            LegacyInstitutionalExitCascadeRow {
                month: 1,
                pollution_rate: 0.12,
                btc_price_usd: 85_000.0,
                exits_this_month: vec![String::from("FNDA")],
                btc_sold_this_month: 100.0,
                remaining_institutional_btc: 200.0,
                institutional_pct_remaining: 200.0 / 3.0,
            },
            LegacyInstitutionalExitCascadeRow {
                month: 2,
                pollution_rate: 0.14,
                btc_price_usd: 80_000.0,
                exits_this_month: vec![],
                btc_sold_this_month: 0.0,
                remaining_institutional_btc: 200.0,
                institutional_pct_remaining: 200.0 / 3.0,
            },
        ];
        (cascade, risk)
    }

    #[test]
    fn compensated_mean_retains_residuals_in_both_orders_and_scales() {
        for large in [1.0, f64::MAX] {
            let tiny = large * (f64::EPSILON / 16.0);
            for (values, expected) in [
                ([large, tiny, tiny, -large], tiny / 2.0),
                ([-tiny, large, -tiny, -large], -tiny / 2.0),
            ] {
                // Both small terms disappear in naive summation. The second order
                // loses one before the large addend and one after it.
                assert_eq!(values.iter().sum::<f64>(), 0.0);
                assert_eq!(compensated_mean(&values).to_bits(), expected.to_bits());
            }
        }
        // Rescaling is necessary for the first input but would underflow both
        // small terms of the second, whose unscaled intermediate sums are safe.
        let limit = f64::MAX / 8.0;
        assert_eq!(compensated_mean(&[limit, 1e-300, -limit, 1e-300]), 5e-301);
        assert_eq!(compensated_mean(&[f64::MAX; 2]), f64::MAX);
        assert_eq!(compensated_mean(&[1e100, 1e-300, -1e100, 1e-300]), 5e-301);
    }

    #[test]
    fn invalid_width_is_rejected_before_edge_construction() {
        for bin_width_usd in [0.0, f64::INFINITY] {
            let policy = PriceBinGridPolicy {
                lower_bound_usd: 0.0,
                bin_width_usd,
                bin_count: 1,
            };
            assert_eq!(
                PriceBinGrid::from_policy(policy),
                Err(LegacyMatchingError::InvalidBinGridPolicy {
                    detail: String::from("bin_width_usd must be finite and > 0.0"),
                })
            );
        }
    }

    #[test]
    fn grid_policy_validation_and_ulp_boundaries() -> Result<(), LegacyMatchingError> {
        let grid = std_grid()?;
        assert_eq!(grid.policy().bin_count, 16);
        assert_eq!(grid.edges().len(), 17);
        assert_eq!(grid.edges()[0], 20_000.0);
        assert_eq!(grid.edges()[16], 100_000.0);

        let below_20k = f64::from_bits(20_000.0_f64.to_bits() - 1);
        let below_25k = f64::from_bits(25_000.0_f64.to_bits() - 1);
        let below_95k = f64::from_bits(95_000.0_f64.to_bits() - 1);
        let above_100k = f64::from_bits(100_000.0_f64.to_bits() + 1);

        assert_eq!(
            grid.classify_price(below_20k)?,
            PriceBinPlacement::BelowGrid
        );
        assert_eq!(grid.classify_price(20_000.0)?, PriceBinPlacement::InBin(0));
        assert_eq!(grid.classify_price(below_25k)?, PriceBinPlacement::InBin(0));
        assert_eq!(grid.classify_price(25_000.0)?, PriceBinPlacement::InBin(1));
        assert_eq!(
            grid.classify_price(below_95k)?,
            PriceBinPlacement::InBin(14)
        );
        assert_eq!(grid.classify_price(95_000.0)?, PriceBinPlacement::InBin(15));
        assert_eq!(
            grid.classify_price(100_000.0)?,
            PriceBinPlacement::InBin(15)
        );
        assert_eq!(
            grid.classify_price(above_100k)?,
            PriceBinPlacement::AboveGrid
        );
        assert!(matches!(
            grid.classify_price(f64::NAN),
            Err(LegacyMatchingError::NonFinitePrice { .. })
        ));
        assert!(matches!(
            grid.classify_price(f64::INFINITY),
            Err(LegacyMatchingError::NonFinitePrice { .. })
        ));

        for bad in [
            PriceBinGridPolicy {
                lower_bound_usd: -1.0,
                bin_width_usd: 1.0,
                bin_count: 1,
            },
            PriceBinGridPolicy {
                lower_bound_usd: f64::NAN,
                bin_width_usd: 1.0,
                bin_count: 1,
            },
            PriceBinGridPolicy {
                lower_bound_usd: 0.0,
                bin_width_usd: 1.0,
                bin_count: 0,
            },
            PriceBinGridPolicy {
                lower_bound_usd: 0.0,
                bin_width_usd: 1.0e308,
                bin_count: 2,
            },
            PriceBinGridPolicy {
                lower_bound_usd: 1.0e20,
                bin_width_usd: 1.0,
                bin_count: 2,
            },
            PriceBinGridPolicy {
                lower_bound_usd: 0.0,
                bin_width_usd: 1.0,
                bin_count: usize::MAX,
            },
            PriceBinGridPolicy {
                lower_bound_usd: 0.0,
                bin_width_usd: 1.0,
                bin_count: usize::MAX - 1,
            },
            PriceBinGridPolicy {
                lower_bound_usd: 0.0,
                bin_width_usd: 1.0,
                bin_count: (isize::MAX as usize) / core::mem::size_of::<f64>() + 1,
            },
        ] {
            assert!(matches!(
                PriceBinGrid::from_policy(bad),
                Err(LegacyMatchingError::InvalidBinGridPolicy { .. })
            ));
        }

        // Single-bin grid has upper_inclusive == true on bin 0 and canonicalizes -0.0 policy.
        let one = PriceBinGrid::from_policy(PriceBinGridPolicy {
            lower_bound_usd: -0.0,
            bin_width_usd: 10.0,
            bin_count: 1,
        })?;
        assert_eq!(one.policy().lower_bound_usd.to_bits(), 0.0_f64.to_bits());
        assert_eq!(one.edges()[0].to_bits(), 0.0_f64.to_bits());
        assert_eq!(one.classify_price(0.0)?, PriceBinPlacement::InBin(0));
        assert_eq!(one.classify_price(10.0)?, PriceBinPlacement::InBin(0));
        Ok(())
    }

    #[test]
    fn binning_tracks_out_of_grid_without_clamping_and_handles_extreme_means()
    -> Result<(), LegacyMatchingError> {
        let grid = std_grid()?;
        let samples = vec![
            PriceOutcomeSample {
                btc_price_usd: 10_000.0,
                outcome: 1.0,
            },
            PriceOutcomeSample {
                btc_price_usd: 22_000.0,
                outcome: -0.0,
            },
            PriceOutcomeSample {
                btc_price_usd: 22_500.0,
                outcome: 0.0,
            },
            PriceOutcomeSample {
                btc_price_usd: 50_000.0,
                outcome: 1.0e308,
            },
            PriceOutcomeSample {
                btc_price_usd: 50_100.0,
                outcome: -1.0e308,
            },
            PriceOutcomeSample {
                btc_price_usd: 150_000.0,
                outcome: 2.0,
            },
        ];
        let curve = bin_conditional_means(&grid, &samples)?;
        assert_eq!(curve.below_grid_count, 1);
        assert_eq!(curve.above_grid_count, 1);
        assert_eq!(curve.in_grid_count, 4);
        assert_eq!(curve.bins[0].sample_count, 2);
        let b0 = curve.bins[0].conditional_mean.unwrap_or(-1.0);
        assert!(b0 == 0.0 && b0.is_sign_positive());
        assert_eq!(curve.bins[6].conditional_mean, Some(0.0));
        assert_eq!(curve.bins[15].sample_count, 0);
        assert_eq!(curve.bins[15].conditional_mean, None);

        assert_eq!(
            bin_conditional_means(
                &grid,
                &[PriceOutcomeSample {
                    btc_price_usd: f64::NAN,
                    outcome: 1.0,
                }]
            ),
            Err(LegacyMatchingError::NonFiniteSample { index: 0 })
        );
        assert_eq!(
            bin_conditional_means(
                &grid,
                &[PriceOutcomeSample {
                    btc_price_usd: 50_000.0,
                    outcome: f64::NEG_INFINITY,
                }]
            ),
            Err(LegacyMatchingError::NonFiniteSample { index: 0 })
        );

        // Compensated + overflow-rescaled mean probes (subnormal, cancellation, near-MAX).
        let u = f64::from_bits(1);
        assert_eq!(compensated_mean(&[]), 0.0);
        assert_eq!(compensated_mean(&[0.0, u, u]), u);
        assert_eq!(compensated_mean(&[u, u, 0.0]), u);
        assert!((compensated_mean(&[1.0e16, 1.0, -1.0e16]) - (1.0 / 3.0)).abs() < 1.0e-15);
        assert_eq!(
            compensated_mean(&[f64::MAX, -f64::MAX]).to_bits(),
            0.0_f64.to_bits()
        );
        assert_eq!(compensated_mean(&[f64::MAX, f64::MAX]), f64::MAX);
        // Same probes through bin_conditional_means.
        let sub_curve = bin_conditional_means(
            &grid,
            &[
                PriceOutcomeSample {
                    btc_price_usd: 22_000.0,
                    outcome: 0.0,
                },
                PriceOutcomeSample {
                    btc_price_usd: 22_000.0,
                    outcome: u,
                },
                PriceOutcomeSample {
                    btc_price_usd: 22_000.0,
                    outcome: u,
                },
                PriceOutcomeSample {
                    btc_price_usd: 27_000.0,
                    outcome: 1.0e16,
                },
                PriceOutcomeSample {
                    btc_price_usd: 27_000.0,
                    outcome: 1.0,
                },
                PriceOutcomeSample {
                    btc_price_usd: 27_000.0,
                    outcome: -1.0e16,
                },
            ],
        )?;
        assert_eq!(sub_curve.bins[0].conditional_mean, Some(u));
        let cancel_mean = sub_curve.bins[1].conditional_mean.unwrap_or(0.0);
        assert!((cancel_mean - (1.0 / 3.0)).abs() < 1.0e-15);
        Ok(())
    }

    #[test]
    fn miner_enum_roundtrip_and_stress_curve_validation() -> Result<(), LegacyMatchingError> {
        for miner in LegacyNamedMiner::ALL {
            let ticker = miner.to_miner_ticker();
            assert_eq!(LegacyNamedMiner::from_miner_ticker(ticker), Some(miner));
            assert_eq!(miner.to_string(), ticker.as_str());
        }
        assert_eq!(LegacyNamedMiner::from_miner_ticker(MinerTicker::Iren), None);
        assert_eq!(LegacyNamedMiner::from_miner_ticker(MinerTicker::Bitf), None);
        assert_eq!(LegacyNamedMiner::from_miner_ticker(MinerTicker::Hut), None);

        let grid = std_grid()?;
        assert_eq!(
            bin_legacy_stress_test_curves(&grid, &[]),
            Err(LegacyMatchingError::EmptyLegacyStressRows)
        );
        assert!(matches!(
            bin_legacy_stress_test_curves(&grid, &[sample_stress_row(0.0, 1.0, 0.2, 0.1)]),
            Err(LegacyMatchingError::InvalidLegacyStressRow { row_index: 0, .. })
        ));
        assert!(matches!(
            bin_legacy_stress_test_curves(&grid, &[sample_stress_row(50_000.0, 0.0, 0.2, 0.1)]),
            Err(LegacyMatchingError::InvalidLegacyStressRow { row_index: 0, .. })
        ));
        assert!(matches!(
            bin_legacy_stress_test_curves(&grid, &[sample_stress_row(50_000.0, 1.0, 0.2, 1.1)]),
            Err(LegacyMatchingError::InvalidLegacyStressRow { row_index: 0, .. })
        ));
        assert!(matches!(
            bin_legacy_stress_test_curves(&grid, &[sample_stress_row(50_000.0, 1.0, 1.2, 0.1)]),
            Err(LegacyMatchingError::InvalidLegacyStressRow { row_index: 0, .. })
        ));
        assert!(matches!(
            bin_legacy_stress_test_curves(&grid, &[sample_stress_row(19_999.0, 1.0, 0.2, 0.1)]),
            Err(LegacyMatchingError::LegacyStressPriceOutsideGrid { row_index: 0, .. })
        ));
        assert!(matches!(
            bin_legacy_stress_test_curves(&grid, &[sample_stress_row(100_001.0, 1.0, 0.2, 0.1)]),
            Err(LegacyMatchingError::LegacyStressPriceOutsideGrid { row_index: 0, .. })
        ));

        let ok = bin_legacy_stress_test_curves(
            &grid,
            &[
                sample_stress_row(20_000.0, 0.8, 0.9, 0.5),
                sample_stress_row(100_000.0, 1.0, 0.1, 0.0),
            ],
        )?;
        assert_eq!(ok.difficulty_factor.in_grid_count, 2);
        assert_eq!(ok.miner_capitulation.len(), 6);
        Ok(())
    }

    #[test]
    fn curve_bounds_are_validated_independently_of_grid_equality() -> Result<(), LegacyMatchingError>
    {
        let grid = PriceBinGrid::from_policy(PriceBinGridPolicy {
            lower_bound_usd: 0.0,
            bin_width_usd: 10.0,
            bin_count: 1,
        })?;
        let reference = bin_conditional_means(&grid, &[])?;
        let mut candidate = reference.clone();
        for (lower, upper) in [
            (f64::NAN, 10.0),
            (0.0, f64::NAN),
            (-1.0, 10.0),
            (10.0, 10.0),
        ] {
            candidate.bins[0].lower_usd = lower;
            candidate.bins[0].upper_usd = upper;
            assert!(matches!(validate_binned_curve(&candidate, "candidate"),
                Err(LegacyMatchingError::IncompatibleBinGrids { detail }) if detail.contains("invalid bounds")));
        }
        for (lower, upper) in [(1.0, 10.0), (0.0, 11.0)] {
            candidate.bins[0].lower_usd = lower;
            candidate.bins[0].upper_usd = upper;
            assert_eq!(
                compare_binned_conditional_curves(&candidate, &reference),
                Err(LegacyMatchingError::IncompatibleBinGrids {
                    detail: String::from("bin definition mismatch at index 0")
                })
            );
        }
        Ok(())
    }

    #[test]
    fn compare_curves_skips_unvisited_bins_and_checks_compatibility()
    -> Result<(), LegacyMatchingError> {
        let grid = PriceBinGrid::from_policy(PriceBinGridPolicy {
            lower_bound_usd: 0.0,
            bin_width_usd: 10.0,
            bin_count: 4,
        })?;
        let cand = bin_conditional_means(
            &grid,
            &[
                PriceOutcomeSample {
                    btc_price_usd: 5.0,
                    outcome: 2.0,
                },
                PriceOutcomeSample {
                    btc_price_usd: 15.0,
                    outcome: 4.0,
                },
                PriceOutcomeSample {
                    btc_price_usd: 25.0,
                    outcome: 9.0,
                },
            ],
        )?;
        let refc = bin_conditional_means(
            &grid,
            &[
                PriceOutcomeSample {
                    btc_price_usd: 5.0,
                    outcome: 1.0,
                },
                PriceOutcomeSample {
                    btc_price_usd: 15.0,
                    outcome: 1.0,
                },
                PriceOutcomeSample {
                    btc_price_usd: 16.0,
                    outcome: 1.0,
                },
                PriceOutcomeSample {
                    btc_price_usd: 17.0,
                    outcome: 1.0,
                },
            ],
        )?;
        let cmp = compare_binned_conditional_curves(&cand, &refc)?;
        assert_eq!(cmp.matched_bin_count, 2);
        assert_eq!(cmp.skipped_candidate_only_bins, 1);
        assert_eq!(cmp.skipped_reference_only_bins, 0);
        let reversed = compare_binned_conditional_curves(&refc, &cand)?;
        assert_eq!(reversed.skipped_reference_only_bins, 1);
        assert_eq!(cmp.skipped_both_empty_bins, 1);
        assert!((cmp.mean_signed_difference - 2.0).abs() < 1.0e-12);
        assert!((cmp.max_abs_difference - 3.0).abs() < 1.0e-12);
        // equal_bin_rmse = sqrt((1 + 9) / 2) = sqrt(5)
        assert!((cmp.equal_bin_rmse - libm::sqrt(5.0)).abs() < 1.0e-12);
        // ref_weighted_rmse = sqrt((1*1 + 3*9) / 4) = sqrt(7)
        assert!((cmp.reference_weighted_rmse - libm::sqrt(7.0)).abs() < 1.0e-12);
        // constant reference margin -> None Spearman
        assert_eq!(cmp.spearman_rank_agreement, None);

        // Identical curves yield zero RMSE without dividing by zero.
        let self_cmp = compare_binned_conditional_curves(&cand, &cand)?;
        assert_eq!(self_cmp.equal_bin_rmse, 0.0);
        assert_eq!(self_cmp.reference_weighted_rmse, 0.0);
        assert_eq!(self_cmp.max_abs_difference, 0.0);
        assert_eq!(self_cmp.spearman_rank_agreement, Some(1.0));

        // Disjoint populated bins -> NoMatchedPopulatedBins.
        let only_b3 = bin_conditional_means(
            &grid,
            &[PriceOutcomeSample {
                btc_price_usd: 35.0,
                outcome: 5.0,
            }],
        )?;
        let err = compare_binned_conditional_curves(&cand, &only_b3);
        assert_eq!(err, Err(LegacyMatchingError::NoMatchedPopulatedBins));

        // Incompatible length / bounds / count-mean consistency / non-finite / overflow.
        let grid2 = PriceBinGrid::from_policy(PriceBinGridPolicy {
            lower_bound_usd: 0.0,
            bin_width_usd: 10.0,
            bin_count: 2,
        })?;
        let short = bin_conditional_means(&grid2, &[])?;
        assert!(matches!(
            compare_binned_conditional_curves(&cand, &short),
            Err(LegacyMatchingError::IncompatibleBinGrids { .. })
        ));
        let mut shifted = cand.clone();
        shifted.bins[0].upper_usd = 11.0;
        assert!(matches!(
            compare_binned_conditional_curves(&cand, &shifted),
            Err(LegacyMatchingError::IncompatibleBinGrids { .. })
        ));
        let mut bad_count = cand.clone();
        bad_count.bins[0].sample_count = 0;
        assert!(matches!(
            compare_binned_conditional_curves(&cand, &bad_count),
            Err(LegacyMatchingError::IncompatibleBinGrids { .. })
        ));
        let mut nan_mean = cand.clone();
        nan_mean.bins[0].conditional_mean = Some(f64::NAN);
        assert!(matches!(
            compare_binned_conditional_curves(&cand, &nan_mean),
            Err(LegacyMatchingError::IncompatibleBinGrids { .. })
        ));
        let mut huge_a = cand.clone();
        let mut huge_b = cand.clone();
        huge_a.bins[0].conditional_mean = Some(1.0e308);
        huge_b.bins[0].conditional_mean = Some(-1.0e308);
        assert!(matches!(
            compare_binned_conditional_curves(&huge_a, &huge_b),
            Err(LegacyMatchingError::ArithmeticOverflow { .. })
        ));

        // Independent curve structural validation (empty, one-sided NaN, duplicate/non-contiguous,
        // wrong upper_inclusive, stale in_grid_count).
        let empty_curve = BinnedConditionalCurve {
            bins: Vec::new(),
            in_grid_count: 0,
            below_grid_count: 0,
            above_grid_count: 0,
        };
        assert!(matches!(
            compare_binned_conditional_curves(&empty_curve, &cand),
            Err(LegacyMatchingError::IncompatibleBinGrids { .. })
        ));
        let mut one_sided_nan = cand.clone();
        // Bin 2 is populated only in candidate (skipped in intersection if not validated first).
        one_sided_nan.bins[2].conditional_mean = Some(f64::NAN);
        assert!(matches!(
            compare_binned_conditional_curves(&one_sided_nan, &refc),
            Err(LegacyMatchingError::IncompatibleBinGrids { .. })
        ));
        let mut dup_idx = cand.clone();
        dup_idx.bins[1].bin_index = 0;
        assert!(matches!(
            compare_binned_conditional_curves(&dup_idx, &refc),
            Err(LegacyMatchingError::IncompatibleBinGrids { .. })
        ));
        let mut non_contig = cand.clone();
        non_contig.bins[1].lower_usd = 11.0;
        assert!(matches!(
            compare_binned_conditional_curves(&non_contig, &refc),
            Err(LegacyMatchingError::IncompatibleBinGrids { .. })
        ));
        let mut bad_incl = cand.clone();
        bad_incl.bins[0].upper_inclusive = true;
        assert!(matches!(
            compare_binned_conditional_curves(&bad_incl, &refc),
            Err(LegacyMatchingError::IncompatibleBinGrids { .. })
        ));
        let mut stale_total = cand.clone();
        stale_total.in_grid_count += 1;
        assert!(matches!(
            compare_binned_conditional_curves(&stale_total, &refc),
            Err(LegacyMatchingError::IncompatibleBinGrids { .. })
        ));
        let mut bad_bounds = cand.clone();
        bad_bounds.bins[0].lower_usd = 10.0;
        bad_bounds.bins[0].upper_usd = 10.0;
        assert!(matches!(
            compare_binned_conditional_curves(&bad_bounds, &refc),
            Err(LegacyMatchingError::IncompatibleBinGrids { .. })
        ));

        // Signed -0.0 canonicalization in MatchedPriceBin and nonzero subnormal/near-MAX RMSE.
        let mut neg_zero_cand = cand.clone();
        neg_zero_cand.bins[0].conditional_mean = Some(-0.0);
        let mut neg_zero_ref = refc.clone();
        neg_zero_ref.bins[0].conditional_mean = Some(-0.0);
        let nz_cmp = compare_binned_conditional_curves(&neg_zero_cand, &neg_zero_ref)?;
        assert_eq!(
            nz_cmp.matched_bins[0].candidate_mean.to_bits(),
            0.0_f64.to_bits()
        );
        assert_eq!(
            nz_cmp.matched_bins[0].reference_mean.to_bits(),
            0.0_f64.to_bits()
        );

        let u = f64::from_bits(1);
        let (tiny_rmse, tiny_max) = rescaled_rmse_from_pairs([u, u].into_iter(), None)
            .map_err(|detail| LegacyMatchingError::ArithmeticOverflow { detail })?;
        assert_eq!(tiny_rmse, u);
        assert_eq!(tiny_max, u);
        let (huge_rmse, huge_max) =
            rescaled_rmse_from_pairs([f64::MAX, -f64::MAX].into_iter(), None)
                .map_err(|detail| LegacyMatchingError::ArithmeticOverflow { detail })?;
        assert_eq!(huge_rmse, f64::MAX);
        assert_eq!(huge_max, f64::MAX);
        Ok(())
    }

    #[test]
    fn miner_filing_contrast_validates_duplicates_missing_ehs_and_mark()
    -> Result<(), LegacyMatchingError> {
        let filings = vec![
            sample_filing(
                MinerTicker::Wulf,
                100,
                Some(500.0),
                Some(100.0),
                Some(2.0),
                None,
                true,
            ),
            sample_filing(
                MinerTicker::Mara,
                100,
                Some(300.0),
                Some(0.0),
                Some(10.0),
                None,
                false,
            ),
            // Released after evaluation cutoff -> ignored.
            sample_filing(
                MinerTicker::Riot,
                500,
                Some(100.0),
                Some(50.0),
                Some(5.0),
                None,
                false,
            ),
            // Non-legacy miner -> ignored.
            sample_filing(
                MinerTicker::Iren,
                100,
                Some(100.0),
                Some(50.0),
                Some(5.0),
                None,
                true,
            ),
        ];
        let scores = [
            (LegacyNamedMiner::Wulf, 0.8),
            (LegacyNamedMiner::Mara, 0.4),
            (LegacyNamedMiner::Riot, 0.2),
        ];
        let res = match_legacy_miners_to_released_filings(
            &scores,
            &filings,
            "2026-09-30",
            200,
            Some(10.0),
        )?;
        assert_eq!(res.rows.len(), 2);
        assert_eq!(res.unmatched_miners, vec![LegacyNamedMiner::Riot]);
        assert_eq!(res.rows[0].net_debt_ex_btc_usd, Some(400.0));
        assert_eq!(res.rows[0].net_debt_after_btc_mark_usd, Some(380.0));
        assert_eq!(res.rows[0].gross_debt_to_cash_ratio, Some(5.0));
        assert_eq!(res.rows[1].net_debt_ex_btc_usd, Some(300.0));
        assert_eq!(res.rows[1].net_debt_after_btc_mark_usd, Some(200.0));
        assert_eq!(res.rows[1].gross_debt_to_cash_ratio, None);
        assert_eq!(res.spearman_vs_net_debt_ex_btc, Some(1.0));
        assert_eq!(res.spearman_vs_net_debt_after_btc_mark, Some(1.0));
        assert_eq!(res.spearman_vs_debt_to_cash_ratio, None);
        assert_eq!(res.operational_ehs_disclosed_count, 0);
        assert_eq!(res.operational_ehs_spearman, None);

        let no_mark =
            match_legacy_miners_to_released_filings(&scores, &filings, "2026-09-30", 200, None)?;
        assert_eq!(no_mark.spearman_vs_net_debt_after_btc_mark, None);

        // Error paths.
        assert!(matches!(
            match_legacy_miners_to_released_filings(&scores, &filings, "2026-13-01", 200, None),
            Err(LegacyMatchingError::InvalidEvaluationPeriodDate { .. })
        ));
        assert_eq!(
            match_legacy_miners_to_released_filings(&[], &filings, "2026-09-30", 200, None),
            Err(LegacyMatchingError::EmptyFirmScores)
        );
        assert!(matches!(
            match_legacy_miners_to_released_filings(
                &scores,
                &filings,
                "2026-09-30",
                200,
                Some(0.0)
            ),
            Err(LegacyMatchingError::InvalidBtcMarkPrice { .. })
        ));
        assert!(matches!(
            match_legacy_miners_to_released_filings(
                &[(LegacyNamedMiner::Wulf, 0.5), (LegacyNamedMiner::Wulf, 0.6)],
                &filings,
                "2026-09-30",
                200,
                None
            ),
            Err(LegacyMatchingError::DuplicateFirmScore { .. })
        ));
        assert!(matches!(
            match_legacy_miners_to_released_filings(
                &[(LegacyNamedMiner::Wulf, 1.5)],
                &filings,
                "2026-09-30",
                200,
                None
            ),
            Err(LegacyMatchingError::InvalidFirmProbability { .. })
        ));
        assert_eq!(
            match_legacy_miners_to_released_filings(&scores, &filings, "2026-09-30", 50, None),
            Err(LegacyMatchingError::NoMatchedMinerFilings)
        );
        let mut dup = filings.clone();
        dup.push(sample_filing(
            MinerTicker::Wulf,
            150,
            Some(500.0),
            Some(100.0),
            Some(2.0),
            None,
            true,
        ));
        assert!(matches!(
            match_legacy_miners_to_released_filings(&scores, &dup, "2026-09-30", 200, None),
            Err(LegacyMatchingError::DuplicateEligibleMinerFiling { .. })
        ));
        let bad_metric = vec![sample_filing(
            MinerTicker::Wulf,
            100,
            Some(-1.0),
            Some(100.0),
            Some(2.0),
            None,
            true,
        )];
        assert!(matches!(
            match_legacy_miners_to_released_filings(
                &[(LegacyNamedMiner::Wulf, 0.5)],
                &bad_metric,
                "2026-09-30",
                200,
                None
            ),
            Err(LegacyMatchingError::NonFiniteBalanceSheetMetric { .. })
        ));
        // Overflow first in BTC valuation, then only in cash plus marked BTC.
        for (cash, mark) in [(0.0, 2.0), (f64::MAX, 1.0)] {
            let filing = sample_filing(
                MinerTicker::Wulf,
                100,
                Some(100.0),
                Some(cash),
                Some(f64::MAX),
                None,
                true,
            );
            assert_eq!(
                match_legacy_miners_to_released_filings(
                    &[(LegacyNamedMiner::Wulf, 0.5)],
                    &[filing],
                    "2026-09-30",
                    200,
                    Some(mark)
                ),
                Err(LegacyMatchingError::NonFiniteBalanceSheetMetric {
                    miner: LegacyNamedMiner::Wulf,
                    metric: "net_debt_after_btc_mark_usd",
                })
            );
        }
        let overflow_ratio = vec![sample_filing(
            MinerTicker::Wulf,
            100,
            Some(1.0e308),
            Some(1.0e-10),
            Some(0.0),
            None,
            true,
        )];
        assert!(matches!(
            match_legacy_miners_to_released_filings(
                &[(LegacyNamedMiner::Wulf, 0.5)],
                &overflow_ratio,
                "2026-09-30",
                200,
                None
            ),
            Err(LegacyMatchingError::NonFiniteBalanceSheetMetric { .. })
        ));
        let missing_debt = vec![sample_filing(
            MinerTicker::Wulf,
            100,
            None,
            Some(100.0),
            Some(1.0),
            None,
            true,
        )];
        let missing_res = match_legacy_miners_to_released_filings(
            &[(LegacyNamedMiner::Wulf, 0.5)],
            &missing_debt,
            "2026-09-30",
            200,
            Some(10.0),
        )?;
        assert_eq!(missing_res.rows[0].net_debt_ex_btc_usd, None);
        assert_eq!(missing_res.rows[0].net_debt_after_btc_mark_usd, None);
        assert_eq!(missing_res.rows[0].gross_debt_to_cash_ratio, None);

        // Exact cutoff boundary: released_at_ms == evaluation_as_of_ms and - 1 accepted,
        // while a restatement at evaluation_as_of_ms + 1 is ignored (no false duplicate error).
        let cutoff_ms = 1_000_i64;
        let boundary_filings = vec![
            sample_filing(
                MinerTicker::Wulf,
                cutoff_ms,
                Some(200.0),
                Some(100.0),
                Some(0.0),
                None,
                true,
            ),
            sample_filing(
                MinerTicker::Wulf,
                cutoff_ms + 1,
                Some(999.0),
                Some(100.0),
                Some(0.0),
                None,
                true,
            ),
            sample_filing(
                MinerTicker::Mara,
                cutoff_ms - 1,
                Some(150.0),
                Some(50.0),
                Some(-0.0),
                Some(-0.0),
                false,
            ),
        ];
        let boundary = match_legacy_miners_to_released_filings(
            &[
                (LegacyNamedMiner::Wulf, -0.0),
                (LegacyNamedMiner::Mara, 0.5),
            ],
            &boundary_filings,
            "2026-09-30",
            cutoff_ms,
            Some(10.0),
        )?;
        assert_eq!(boundary.rows.len(), 2);
        assert_eq!(boundary.rows[0].released_at_ms, cutoff_ms);
        assert_eq!(boundary.rows[0].total_debt_usd, Some(200.0));
        assert_eq!(
            boundary.rows[0].model_capitulation_prob.to_bits(),
            0.0_f64.to_bits()
        );
        assert_eq!(
            boundary.rows[0].btc_treasury.map(f64::to_bits),
            Some(0.0_f64.to_bits())
        );
        assert_eq!(boundary.rows[1].released_at_ms, cutoff_ms - 1);
        assert_eq!(
            boundary.rows[1].btc_treasury.map(f64::to_bits),
            Some(0.0_f64.to_bits())
        );
        assert_eq!(
            boundary.rows[1].active_hashrate_ehs.map(f64::to_bits),
            Some(0.0_f64.to_bits())
        );
        Ok(())
    }

    #[test]
    fn concentration_endpoints_and_signed_hhi_gaps() -> Result<(), LegacyMatchingError> {
        let legacy = [LegacyHashrateConcentrationRow {
            scenario: String::from("Single"),
            top_entity_share: 1.0,
            nakamoto_coeff: 1,
            hhi_points: 10_000.0,
            cr_score: 100.0,
        }];
        let candidate = [ConcentrationScenarioCandidate {
            scenario: String::from("Single"),
            nakamoto_coeff_51: 1.0,
            hhi_entity_lower_bound: 0.25,
            hhi_entity_upper_bound: 1.0,
            bip110_signaling_share: None,
        }];
        let result = match_hashrate_concentration_scenarios(&legacy, &candidate)?;
        assert_eq!(result.rows[0].hhi_lower_signed_difference, -0.75);
        assert_eq!(result.rows[0].hhi_upper_signed_difference, 0.0);

        for (share, points, score) in [
            (f64::NAN, 10_000.0, 100.0),
            (0.0, 10_000.0, 100.0),
            (1.0_f64.next_up(), 10_000.0, 100.0),
            (1.0, 10_001.0, 100.0),
            (1.0, 10_000.0, 101.0),
        ] {
            let mut bad = legacy.clone();
            bad[0].top_entity_share = share;
            bad[0].hhi_points = points;
            bad[0].cr_score = score;
            assert!(matches!(
                match_hashrate_concentration_scenarios(&bad, &candidate),
                Err(LegacyMatchingError::InvalidLegacyConcentrationRow { row_index: 0, .. })
            ));
        }
        for (lower, upper) in [
            (f64::NAN, 1.0),
            (0.25, f64::NAN),
            (-0.25, 1.0),
            (0.25, 1.0_f64.next_up()),
            (0.25, 0.0),
        ] {
            let mut bad = candidate.clone();
            bad[0].hhi_entity_lower_bound = lower;
            bad[0].hhi_entity_upper_bound = upper;
            assert!(matches!(
                match_hashrate_concentration_scenarios(&legacy, &bad),
                Err(LegacyMatchingError::InvalidConcentrationCandidate { .. })
            ));
        }
        Ok(())
    }

    #[test]
    fn concentration_matching_validates_keys_ordering_and_bounds() -> Result<(), LegacyMatchingError>
    {
        let legacy = sample_conc_rows();
        let cands = vec![
            ConcentrationScenarioCandidate {
                scenario: String::from("High"),
                nakamoto_coeff_51: 2.0,
                hhi_entity_lower_bound: 0.25,
                hhi_entity_upper_bound: 0.31,
                bip110_signaling_share: Some(0.4),
            },
            ConcentrationScenarioCandidate {
                scenario: String::from("Base"),
                nakamoto_coeff_51: 3.0,
                hhi_entity_lower_bound: 0.15,
                hhi_entity_upper_bound: 0.19,
                bip110_signaling_share: None,
            },
        ];
        let matched = match_hashrate_concentration_scenarios(&legacy, &cands)?;
        assert_eq!(matched.rows[0].scenario, "Base");
        assert_eq!(matched.rows[1].scenario, "High");
        assert_eq!(matched.rows[0].legacy_bip110_signaling_share, None);
        assert_eq!(matched.nakamoto_coeff_spearman, Some(1.0));
        assert_eq!(matched.hhi_lower_bound_spearman, Some(1.0));
        assert_eq!(matched.hhi_upper_bound_spearman, Some(1.0));

        assert_eq!(
            match_hashrate_concentration_scenarios(&[], &cands),
            Err(LegacyMatchingError::EmptyLegacyConcentrationRows)
        );
        let mut bad_leg = legacy.clone();
        bad_leg[0].scenario = String::from(" Base");
        assert!(matches!(
            match_hashrate_concentration_scenarios(&bad_leg, &cands),
            Err(LegacyMatchingError::InvalidLegacyConcentrationRow { .. })
        ));
        let mut dup_leg = legacy.clone();
        dup_leg[1].scenario = String::from("Base");
        assert!(matches!(
            match_hashrate_concentration_scenarios(&dup_leg, &cands),
            Err(LegacyMatchingError::InvalidLegacyConcentrationRow { .. })
        ));
        let mut bad_order = legacy.clone();
        bad_order[1].top_entity_share = 0.25;
        assert!(matches!(
            match_hashrate_concentration_scenarios(&bad_order, &cands),
            Err(LegacyMatchingError::InvalidLegacyConcentrationRow { .. })
        ));
        let mut zero_nak = legacy.clone();
        zero_nak[0].nakamoto_coeff = 0;
        assert!(matches!(
            match_hashrate_concentration_scenarios(&zero_nak, &cands),
            Err(LegacyMatchingError::InvalidLegacyConcentrationRow { .. })
        ));
        let mut bad_hhi = legacy.clone();
        bad_hhi[0].hhi_points = 0.0;
        assert!(matches!(
            match_hashrate_concentration_scenarios(&bad_hhi, &cands),
            Err(LegacyMatchingError::InvalidLegacyConcentrationRow { .. })
        ));
        let mut bad_cr = legacy.clone();
        bad_cr[0].cr_score = f64::NAN;
        assert!(matches!(
            match_hashrate_concentration_scenarios(&bad_cr, &cands),
            Err(LegacyMatchingError::InvalidLegacyConcentrationRow { .. })
        ));

        // Signed -0.0 canonicalization on concentration outputs.
        let mut nz_leg = legacy.clone();
        nz_leg[0].cr_score = -0.0;
        let nz_cands = vec![
            ConcentrationScenarioCandidate {
                scenario: String::from("Base"),
                nakamoto_coeff_51: 3.0,
                hhi_entity_lower_bound: -0.0,
                hhi_entity_upper_bound: -0.0,
                bip110_signaling_share: Some(-0.0),
            },
            ConcentrationScenarioCandidate {
                scenario: String::from("High"),
                nakamoto_coeff_51: 2.0,
                hhi_entity_lower_bound: 0.25,
                hhi_entity_upper_bound: 0.31,
                bip110_signaling_share: Some(0.4),
            },
        ];
        let nz_matched = match_hashrate_concentration_scenarios(&nz_leg, &nz_cands)?;
        assert_eq!(
            nz_matched.rows[0].legacy_cr_score.to_bits(),
            0.0_f64.to_bits()
        );
        assert_eq!(
            nz_matched.rows[0]
                .candidate_hhi_entity_lower_bound
                .to_bits(),
            0.0_f64.to_bits()
        );
        assert_eq!(
            nz_matched.rows[0]
                .candidate_hhi_entity_upper_bound
                .to_bits(),
            0.0_f64.to_bits()
        );
        assert_eq!(
            nz_matched.rows[0]
                .candidate_bip110_signaling_share
                .map(f64::to_bits),
            Some(0.0_f64.to_bits())
        );

        let mut dup_cand = cands.clone();
        dup_cand.push(cands[0].clone());
        assert!(matches!(
            match_hashrate_concentration_scenarios(&legacy, &dup_cand),
            Err(LegacyMatchingError::DuplicateScenarioKey { .. })
        ));
        let mut unk_cand = cands.clone();
        unk_cand[0].scenario = String::from("Unknown");
        assert!(matches!(
            match_hashrate_concentration_scenarios(&legacy, &unk_cand),
            Err(LegacyMatchingError::UnknownScenarioKey { .. })
        ));
        assert!(matches!(
            match_hashrate_concentration_scenarios(&legacy, &cands[..1]),
            Err(LegacyMatchingError::MissingScenarioKey { .. })
        ));
        let mut bad_nak_cand = cands.clone();
        bad_nak_cand[0].nakamoto_coeff_51 = 0.5;
        assert!(matches!(
            match_hashrate_concentration_scenarios(&legacy, &bad_nak_cand),
            Err(LegacyMatchingError::InvalidConcentrationCandidate { .. })
        ));
        let mut crossed_hhi = cands.clone();
        crossed_hhi[0].hhi_entity_lower_bound = 0.4;
        crossed_hhi[0].hhi_entity_upper_bound = 0.3;
        assert!(matches!(
            match_hashrate_concentration_scenarios(&legacy, &crossed_hhi),
            Err(LegacyMatchingError::InvalidConcentrationCandidate { .. })
        ));
        let mut bad_sig = cands.clone();
        bad_sig[0].bip110_signaling_share = Some(1.5);
        assert!(matches!(
            match_hashrate_concentration_scenarios(&legacy, &bad_sig),
            Err(LegacyMatchingError::InvalidConcentrationCandidate { .. })
        ));
        Ok(())
    }

    #[test]
    fn cascade_validates_risk_and_pollution_endpoints() -> Result<(), LegacyMatchingError> {
        let (mut cascade, mut risk) = sample_cascade_and_risk();
        let candidates = [ExitCascadeMonthCandidate {
            month: 0,
            outflow_btc: 0.0,
        }];
        risk[0].pollution_threshold = 1.0;
        risk[0].price_impact_pct = 0.0;
        cascade[0].pollution_rate = 1.0;
        match_institutional_exit_cascade_months(&cascade, &risk, &candidates, 0.0)?;
        for (threshold, impact) in [(1.0_f64.next_up(), 0.0), (1.0, -0.5)] {
            let mut bad = risk.clone();
            bad[0].pollution_threshold = threshold;
            bad[0].price_impact_pct = impact;
            assert!(matches!(
                match_institutional_exit_cascade_months(&cascade, &bad, &candidates, 0.0),
                Err(LegacyMatchingError::InvalidLegacyRiskRow { row_index: 0, .. })
            ));
        }
        for rate in [1.0_f64.next_up(), f64::NAN] {
            cascade[0].pollution_rate = rate;
            assert!(matches!(
                match_institutional_exit_cascade_months(&cascade, &risk, &candidates, 0.0),
                Err(LegacyMatchingError::InvalidLegacyCascadeRow { row_index: 0, .. })
            ));
        }
        Ok(())
    }

    #[test]
    fn cascade_reconciliation_accepts_exact_tolerance_only_up_to_the_boundary()
    -> Result<(), LegacyMatchingError> {
        let (cascade, risk) = sample_cascade_and_risk();
        let candidates = [ExitCascadeMonthCandidate {
            month: 0,
            outflow_btc: 0.0,
        }];
        let check = |rows: &[LegacyInstitutionalExitCascadeRow]| {
            match_institutional_exit_cascade_months(rows, &risk, &candidates, 0.25)
        };
        let mut opening = cascade.clone();
        opening[0].remaining_institutional_btc = 300.25;
        check(&opening)?;
        for remaining in [300.25_f64.next_up(), f64::NAN] {
            opening[0].remaining_institutional_btc = remaining;
            assert!(
                matches!(check(&opening), Err(LegacyMatchingError::CascadeRiskReconciliation { month: 0, detail })
                if detail.starts_with("opening inventory"))
            );
        }

        // Offset the sale in both closing balances so only the exit sum differs.
        let mut sold = cascade.clone();
        sold[1].btc_sold_this_month = 100.25;
        sold[1].remaining_institutional_btc = 199.75;
        sold[2].remaining_institutional_btc = 199.75;
        check(&sold)?;
        sold[1].btc_sold_this_month = 100.25_f64.next_up();
        assert!(
            matches!(check(&sold), Err(LegacyMatchingError::CascadeRiskReconciliation { month: 1, detail })
            if detail.starts_with("exiting holders"))
        );

        let mut closing = cascade;
        closing[2].remaining_institutional_btc = 200.25;
        check(&closing)?;
        closing[2].remaining_institutional_btc = 200.25_f64.next_up();
        assert!(
            matches!(check(&closing), Err(LegacyMatchingError::CascadeRiskReconciliation { month: 2, detail })
            if detail.starts_with("remaining balance"))
        );
        Ok(())
    }

    #[test]
    fn cascade_detects_independent_candidate_total_and_difference_overflows() {
        let (mut cascade, mut risk) = sample_cascade_and_risk();
        risk.truncate(1);
        risk[0].btc_holdings = f64::MAX;
        cascade[0].remaining_institutional_btc = f64::MAX;
        cascade[1].btc_sold_this_month = f64::MAX;
        cascade[1].remaining_institutional_btc = 0.0;
        let difference_error = "monthly or cumulative difference overflows at month 1";
        for (first, second, detail) in [
            (
                f64::MAX,
                f64::MAX,
                "cumulative BTC total overflows at month 1",
            ),
            // Monthly difference alone overflows: candidate cumulative total is zero.
            (f64::MAX, -f64::MAX, difference_error),
            // Cumulative difference alone overflows: monthly difference is -MAX.
            (-f64::MAX, 0.0, difference_error),
        ] {
            let candidates = [
                ExitCascadeMonthCandidate {
                    month: 0,
                    outflow_btc: first,
                },
                ExitCascadeMonthCandidate {
                    month: 1,
                    outflow_btc: second,
                },
            ];
            assert_eq!(
                match_institutional_exit_cascade_months(&cascade[..2], &risk, &candidates, 0.0),
                Err(LegacyMatchingError::ArithmeticOverflow {
                    detail: String::from(detail)
                })
            );
        }
    }

    #[test]
    fn cascade_detects_legacy_overflow_when_sale_order_differs_from_inventory_order() {
        let (mut cascade, mut risk) = sample_cascade_and_risk();
        let mut third = risk[1].clone();
        third.ticker = String::from("FNDC");
        risk.push(third);
        // Each quarter-ULP is absorbed when added to MAX separately. Together,
        // the two early sales reach the overflow midpoint on the final sale.
        let small = 2.0_f64.powi(969);
        let mut candidates = Vec::new();
        for (month, holder, amount, remaining) in [
            (0, 1, small, f64::MAX),
            (1, 2, small, f64::MAX),
            (2, 0, f64::MAX, 0.0),
        ] {
            risk[holder].months_to_trigger = f64::from(month);
            risk[holder].btc_holdings = amount;
            let row = &mut cascade[month as usize];
            row.exits_this_month = vec![risk[holder].ticker.clone()];
            row.btc_sold_this_month = amount;
            row.remaining_institutional_btc = remaining;
            candidates.push(ExitCascadeMonthCandidate {
                month,
                outflow_btc: 0.0,
            });
        }
        assert_eq!(
            match_institutional_exit_cascade_months(&cascade, &risk, &candidates, 0.0),
            Err(LegacyMatchingError::ArithmeticOverflow {
                detail: String::from("cumulative BTC total overflows at month 2")
            })
        );
    }

    #[test]
    fn exit_cascade_matching_reconciles_inventory_prefix_and_inflows()
    -> Result<(), LegacyMatchingError> {
        let (cascade, risk) = sample_cascade_and_risk();
        let cands = vec![
            ExitCascadeMonthCandidate {
                month: 2,
                outflow_btc: -50.0,
            },
            ExitCascadeMonthCandidate {
                month: 0,
                outflow_btc: 20.0,
            },
            ExitCascadeMonthCandidate {
                month: 1,
                outflow_btc: 80.0,
            },
        ];
        let matched = match_institutional_exit_cascade_months(&cascade, &risk, &cands, 1.0e-9)?;
        assert_eq!(matched.terminal_month, 2);
        assert_eq!(matched.opening_institutional_btc, 300.0);
        assert_eq!(matched.terminal_legacy_cumulative_btc_sold, 100.0);
        assert_eq!(matched.terminal_legacy_triggered_holder_count, 1);
        assert_eq!(matched.terminal_candidate_cumulative_outflow_btc, 50.0);
        assert_eq!(matched.terminal_cumulative_signed_difference_btc, -50.0);
        assert_eq!(matched.rows[2].candidate_outflow_btc, -50.0);
        assert_eq!(matched.rows[1].monthly_signed_difference_btc, -20.0);
        assert_eq!(matched.rows[2].cumulative_signed_difference_btc, -50.0);

        // Error checks.
        assert_eq!(
            match_institutional_exit_cascade_months(&cascade, &risk, &cands, 1.0),
            Err(LegacyMatchingError::InvalidCascadeTolerance)
        );
        assert_eq!(
            match_institutional_exit_cascade_months(&[], &risk, &cands, 1.0e-9),
            Err(LegacyMatchingError::EmptyLegacyCascadeRows)
        );
        assert_eq!(
            match_institutional_exit_cascade_months(&cascade, &[], &cands, 1.0e-9),
            Err(LegacyMatchingError::EmptyLegacyRiskRows)
        );
        assert_eq!(
            match_institutional_exit_cascade_months(&cascade, &risk, &[], 1.0e-9),
            Err(LegacyMatchingError::EmptyCascadeCandidates)
        );
        let mut bad_ticker = risk.clone();
        bad_ticker[0].ticker = String::from("bad");
        assert!(matches!(
            match_institutional_exit_cascade_months(&cascade, &bad_ticker, &cands, 1.0e-9),
            Err(LegacyMatchingError::InvalidLegacyRiskRow { .. })
        ));
        let mut bad_timing = risk.clone();
        bad_timing[0].months_to_trigger = 2.0;
        assert!(matches!(
            match_institutional_exit_cascade_months(&cascade, &bad_timing, &cands, 1.0e-9),
            Err(LegacyMatchingError::CascadeRiskReconciliation { .. })
        ));
        let mut missed_exit = risk.clone();
        missed_exit[1].months_to_trigger = 2.0;
        assert!(matches!(
            match_institutional_exit_cascade_months(&cascade, &missed_exit, &cands, 1.0e-9),
            Err(LegacyMatchingError::CascadeRiskReconciliation { .. })
        ));
        let mut bad_opening = cascade.clone();
        bad_opening[0].remaining_institutional_btc = 299.0;
        assert!(matches!(
            match_institutional_exit_cascade_months(&bad_opening, &risk, &cands, 1.0e-9),
            Err(LegacyMatchingError::CascadeRiskReconciliation { .. })
        ));
        let mut bad_sold = cascade.clone();
        bad_sold[1].btc_sold_this_month = 99.0;
        assert!(matches!(
            match_institutional_exit_cascade_months(&bad_sold, &risk, &cands, 1.0e-9),
            Err(LegacyMatchingError::CascadeRiskReconciliation { .. })
        ));
        let mut gap_cands = cands.clone();
        gap_cands.remove(2); // remove month 1 -> [0, 2]
        assert!(matches!(
            match_institutional_exit_cascade_months(&cascade, &risk, &gap_cands, 1.0e-9),
            Err(LegacyMatchingError::NonContiguousCascadePrefix {
                expected_month: 1,
                found_month: 2
            })
        ));
        assert!(matches!(
            match_institutional_exit_cascade_months(
                &cascade,
                &risk,
                &[ExitCascadeMonthCandidate {
                    month: 3,
                    outflow_btc: 0.0
                }],
                1.0e-9
            ),
            Err(LegacyMatchingError::UnknownCascadeMonth { month: 3 })
        ));
        assert!(matches!(
            match_institutional_exit_cascade_months(
                &cascade,
                &risk,
                &[
                    ExitCascadeMonthCandidate {
                        month: 0,
                        outflow_btc: 0.0
                    },
                    ExitCascadeMonthCandidate {
                        month: 0,
                        outflow_btc: 1.0
                    }
                ],
                1.0e-9
            ),
            Err(LegacyMatchingError::DuplicateCascadeMonth { month: 0 })
        ));
        assert!(matches!(
            match_institutional_exit_cascade_months(
                &cascade,
                &risk,
                &[ExitCascadeMonthCandidate {
                    month: 0,
                    outflow_btc: f64::NAN
                }],
                1.0e-9
            ),
            Err(LegacyMatchingError::InvalidCascadeCandidate { month: 0, .. })
        ));
        let mut dup_risk = risk.clone();
        dup_risk[1].ticker = dup_risk[0].ticker.clone();
        assert!(matches!(
            match_institutional_exit_cascade_months(&cascade, &dup_risk, &cands, 1.0e-9),
            Err(LegacyMatchingError::InvalidLegacyRiskRow { .. })
        ));
        let mut zero_hold = risk.clone();
        zero_hold[0].btc_holdings = 0.0;
        assert!(matches!(
            match_institutional_exit_cascade_months(&cascade, &zero_hold, &cands, 1.0e-9),
            Err(LegacyMatchingError::InvalidLegacyRiskRow { .. })
        ));
        let mut neg_trig = risk.clone();
        neg_trig[0].months_to_trigger = -1.0;
        assert!(matches!(
            match_institutional_exit_cascade_months(&cascade, &neg_trig, &cands, 1.0e-9),
            Err(LegacyMatchingError::InvalidLegacyRiskRow { .. })
        ));
        let mut huge_risk = risk.clone();
        huge_risk[0].btc_holdings = 1.0e308;
        huge_risk[1].btc_holdings = 1.0e308;
        assert!(matches!(
            match_institutional_exit_cascade_months(&cascade, &huge_risk, &cands, 1.0e-9),
            Err(LegacyMatchingError::ArithmeticOverflow { .. })
        ));
        let mut bad_month = cascade.clone();
        bad_month[1].month = 9;
        assert!(matches!(
            match_institutional_exit_cascade_months(&bad_month, &risk, &cands, 1.0e-9),
            Err(LegacyMatchingError::InvalidLegacyCascadeRow { .. })
        ));
        let mut neg_sold = cascade.clone();
        neg_sold[1].btc_sold_this_month = -1.0;
        assert!(matches!(
            match_institutional_exit_cascade_months(&neg_sold, &risk, &cands, 1.0e-9),
            Err(LegacyMatchingError::InvalidLegacyCascadeRow { .. })
        ));
        let mut neg_rem = cascade.clone();
        neg_rem[1].remaining_institutional_btc = -1.0;
        assert!(matches!(
            match_institutional_exit_cascade_months(&neg_rem, &risk, &cands, 1.0e-9),
            Err(LegacyMatchingError::InvalidLegacyCascadeRow { .. })
        ));
        let mut unk_exit = cascade.clone();
        unk_exit[1].exits_this_month = vec![String::from("NOPE")];
        assert!(matches!(
            match_institutional_exit_cascade_months(&unk_exit, &risk, &cands, 1.0e-9),
            Err(LegacyMatchingError::CascadeRiskReconciliation { .. })
        ));
        let mut bad_rem = cascade.clone();
        bad_rem[2].remaining_institutional_btc = 190.0;
        assert!(matches!(
            match_institutional_exit_cascade_months(&bad_rem, &risk, &cands, 1.0e-9),
            Err(LegacyMatchingError::CascadeRiskReconciliation { .. })
        ));
        assert!(matches!(
            match_institutional_exit_cascade_months(
                &cascade,
                &risk,
                &[
                    ExitCascadeMonthCandidate {
                        month: 0,
                        outflow_btc: 1.0e308
                    },
                    ExitCascadeMonthCandidate {
                        month: 1,
                        outflow_btc: 1.0e308
                    }
                ],
                1.0e-9
            ),
            Err(LegacyMatchingError::ArithmeticOverflow { .. })
        ));
        let huge_single_risk = vec![LegacyInstitutionalExitRiskRow {
            holder: String::from("Whale"),
            ticker: String::from("FUND"),
            btc_holdings: 1.0e308,
            usd_at_risk: 1.0,
            compliance_strictness: 1.0,
            pollution_threshold: 0.1,
            months_to_trigger: 0.0,
            trigger_prob_24m: 1.0,
            price_impact_pct: 1.0,
            jurisdiction: String::from("US"),
        }];
        let huge_single_cascade = vec![LegacyInstitutionalExitCascadeRow {
            month: 0,
            pollution_rate: 0.2,
            btc_price_usd: 50_000.0,
            exits_this_month: vec![String::from("FUND")],
            btc_sold_this_month: 1.0e308,
            remaining_institutional_btc: 0.0,
            institutional_pct_remaining: 0.0,
        }];
        assert!(matches!(
            match_institutional_exit_cascade_months(
                &huge_single_cascade,
                &huge_single_risk,
                &[ExitCascadeMonthCandidate {
                    month: 0,
                    outflow_btc: -1.0e308
                }],
                1.0e-9
            ),
            Err(LegacyMatchingError::ArithmeticOverflow { .. })
        ));

        // Within-tolerance phantom sale rejected when exits_this_month is empty; true zeros tie.
        let mut phantom_sale = cascade.clone();
        phantom_sale[0].btc_sold_this_month = 2.0_f64.powi(-31);
        assert!(matches!(
            match_institutional_exit_cascade_months(&phantom_sale, &risk, &cands, 1.0e-9),
            Err(LegacyMatchingError::CascadeRiskReconciliation { month: 0, .. })
        ));
        let zero_tie_matched =
            match_institutional_exit_cascade_months(&cascade, &risk, &cands, 1.0e-9)?;
        assert_eq!(zero_tie_matched.rows[0].legacy_btc_sold_this_month, 0.0);
        assert_eq!(zero_tie_matched.rows[2].legacy_btc_sold_this_month, 0.0);
        // Months [0, 1, 2] have legacy sold [0, 100, 0] -> tied ranks [1.5, 3, 1.5]
        // and candidate [0, 100, -50] -> ranks [2, 3, 1]; Spearman = 0.8660254037844386.
        let rho = zero_tie_matched.monthly_outflow_spearman.ok_or_else(|| {
            LegacyMatchingError::ArithmeticOverflow {
                detail: String::from("expected defined Spearman rank agreement"),
            }
        })?;
        assert!((rho - 0.866_025_403_784_438_6).abs() < 1.0e-12);

        // Domain validation for forwarded legacy cascade and risk fields.
        let mut bad_poll = cascade.clone();
        bad_poll[0].pollution_rate = f64::NAN;
        assert!(matches!(
            match_institutional_exit_cascade_months(&bad_poll, &risk, &cands, 1.0e-9),
            Err(LegacyMatchingError::InvalidLegacyCascadeRow { .. })
        ));
        let mut bad_price = cascade.clone();
        bad_price[0].btc_price_usd = 0.0;
        assert!(matches!(
            match_institutional_exit_cascade_months(&bad_price, &risk, &cands, 1.0e-9),
            Err(LegacyMatchingError::InvalidLegacyCascadeRow { .. })
        ));
        let mut bad_pct = cascade.clone();
        bad_pct[0].institutional_pct_remaining = 101.0;
        assert!(matches!(
            match_institutional_exit_cascade_months(&bad_pct, &risk, &cands, 1.0e-9),
            Err(LegacyMatchingError::InvalidLegacyCascadeRow { .. })
        ));
        let mut bad_usd = risk.clone();
        bad_usd[0].usd_at_risk = 0.0;
        assert!(matches!(
            match_institutional_exit_cascade_months(&cascade, &bad_usd, &cands, 1.0e-9),
            Err(LegacyMatchingError::InvalidLegacyRiskRow { .. })
        ));
        let mut bad_strict = risk.clone();
        bad_strict[0].compliance_strictness = 1.5;
        assert!(matches!(
            match_institutional_exit_cascade_months(&cascade, &bad_strict, &cands, 1.0e-9),
            Err(LegacyMatchingError::InvalidLegacyRiskRow { .. })
        ));
        let mut bad_thresh = risk.clone();
        bad_thresh[0].pollution_threshold = 0.0;
        assert!(matches!(
            match_institutional_exit_cascade_months(&cascade, &bad_thresh, &cands, 1.0e-9),
            Err(LegacyMatchingError::InvalidLegacyRiskRow { .. })
        ));
        let mut bad_prob = risk.clone();
        bad_prob[0].trigger_prob_24m = -0.1;
        assert!(matches!(
            match_institutional_exit_cascade_months(&cascade, &bad_prob, &cands, 1.0e-9),
            Err(LegacyMatchingError::InvalidLegacyRiskRow { .. })
        ));
        let mut bad_impact = risk.clone();
        bad_impact[0].price_impact_pct = -0.1;
        assert!(matches!(
            match_institutional_exit_cascade_months(&cascade, &bad_impact, &cands, 1.0e-9),
            Err(LegacyMatchingError::InvalidLegacyRiskRow { .. })
        ));

        // Signed -0.0 canonicalization on cascade outputs.
        let mut nz_cascade = cascade.clone();
        nz_cascade[0].pollution_rate = -0.0;
        nz_cascade[0].btc_sold_this_month = -0.0;
        nz_cascade[2].remaining_institutional_btc = 200.0;
        let nz_cands = vec![
            ExitCascadeMonthCandidate {
                month: 0,
                outflow_btc: -0.0,
            },
            ExitCascadeMonthCandidate {
                month: 1,
                outflow_btc: 100.0,
            },
        ];
        let nz_out =
            match_institutional_exit_cascade_months(&nz_cascade, &risk, &nz_cands, 1.0e-9)?;
        assert_eq!(
            nz_out.rows[0].legacy_pollution_rate.to_bits(),
            0.0_f64.to_bits()
        );
        assert_eq!(
            nz_out.rows[0].legacy_btc_sold_this_month.to_bits(),
            0.0_f64.to_bits()
        );
        assert_eq!(
            nz_out.rows[0].candidate_outflow_btc.to_bits(),
            0.0_f64.to_bits()
        );
        Ok(())
    }

    #[test]
    fn rescaled_rmse_helper_rejects_invalid_inputs() {
        assert!(rescaled_rmse_from_pairs(std::iter::empty(), None).is_err());
        assert!(rescaled_rmse_from_pairs([f64::NAN].into_iter(), None).is_err());
        assert!(rescaled_rmse_from_pairs([1.0].into_iter(), Some(&[])).is_err());
        for weight in [0.0, f64::NAN] {
            assert_eq!(
                rescaled_rmse_from_pairs([1.0].into_iter(), Some(&[weight])),
                Err(String::from("RMSE weights must be finite and positive"))
            );
        }
        // Only the weight total overflows: the second squared residual is zero.
        assert_eq!(
            rescaled_rmse_from_pairs([1.0, 0.0].into_iter(), Some(&[f64::MAX; 2])),
            Err(String::from("RMSE weighted sum overflow"))
        );
    }

    #[test]
    fn error_display_messages_are_non_empty() {
        let samples = vec![
            LegacyMatchingError::InvalidBinGridPolicy {
                detail: String::from("d"),
            },
            LegacyMatchingError::NonFinitePrice {
                btc_price_usd: f64::NAN,
            },
            LegacyMatchingError::NonFiniteSample { index: 0 },
            LegacyMatchingError::EmptyLegacyStressRows,
            LegacyMatchingError::InvalidLegacyStressRow {
                row_index: 0,
                detail: String::from("d"),
            },
            LegacyMatchingError::LegacyStressPriceOutsideGrid {
                row_index: 0,
                btc_price_usd: 1.0,
            },
            LegacyMatchingError::IncompatibleBinGrids {
                detail: String::from("d"),
            },
            LegacyMatchingError::NoMatchedPopulatedBins,
            LegacyMatchingError::InvalidEvaluationPeriodDate {
                period_end_date_utc: String::from("bad"),
            },
            LegacyMatchingError::EmptyFirmScores,
            LegacyMatchingError::DuplicateFirmScore {
                miner: LegacyNamedMiner::Wulf,
            },
            LegacyMatchingError::InvalidFirmProbability {
                miner: LegacyNamedMiner::Wulf,
                probability: 2.0,
            },
            LegacyMatchingError::InvalidBtcMarkPrice { btc_mark_usd: -1.0 },
            LegacyMatchingError::DuplicateEligibleMinerFiling {
                miner: LegacyNamedMiner::Wulf,
                period_end_date_utc: String::from("2026-09-30"),
            },
            LegacyMatchingError::NoMatchedMinerFilings,
            LegacyMatchingError::NonFiniteBalanceSheetMetric {
                miner: LegacyNamedMiner::Wulf,
                metric: "m",
            },
            LegacyMatchingError::EmptyLegacyConcentrationRows,
            LegacyMatchingError::InvalidLegacyConcentrationRow {
                row_index: 0,
                detail: String::from("d"),
            },
            LegacyMatchingError::DuplicateScenarioKey {
                scenario: String::from("s"),
            },
            LegacyMatchingError::UnknownScenarioKey {
                scenario: String::from("s"),
            },
            LegacyMatchingError::MissingScenarioKey {
                scenario: String::from("s"),
            },
            LegacyMatchingError::InvalidConcentrationCandidate {
                scenario: String::from("s"),
                detail: String::from("d"),
            },
            LegacyMatchingError::InvalidCascadeTolerance,
            LegacyMatchingError::EmptyLegacyCascadeRows,
            LegacyMatchingError::EmptyLegacyRiskRows,
            LegacyMatchingError::InvalidLegacyCascadeRow {
                row_index: 0,
                detail: String::from("d"),
            },
            LegacyMatchingError::InvalidLegacyRiskRow {
                row_index: 0,
                detail: String::from("d"),
            },
            LegacyMatchingError::CascadeRiskReconciliation {
                month: 0,
                detail: String::from("d"),
            },
            LegacyMatchingError::EmptyCascadeCandidates,
            LegacyMatchingError::DuplicateCascadeMonth { month: 0 },
            LegacyMatchingError::UnknownCascadeMonth { month: 0 },
            LegacyMatchingError::InvalidCascadeCandidate {
                month: 0,
                detail: String::from("d"),
            },
            LegacyMatchingError::NonContiguousCascadePrefix {
                expected_month: 0,
                found_month: 1,
            },
            LegacyMatchingError::ArithmeticOverflow {
                detail: String::from("d"),
            },
        ];
        crate::tests::assert_distinct_diagnostics(&samples);
    }
}
