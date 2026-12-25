//! `M3.2` Table 3 empirical scorecard evaluation harness (`CONCEPT.md` §§4.1–4.2 Rows 1–12;
//! `PSM-REQ-002`, `PSM-REQ-008`).
//!
//! This module scores a verified [`Regime2HindcastReport`] against SHA-256-pinned empirical
//! evaluation vintages, the replayed consensus history, the CFTC Commitments of Traders release
//! log, and the frozen `v1.2.0` archive (`legacy_v1`). Every policy parameter, cohort assignment,
//! ticker grouping, lag, bootstrap configuration, and tolerance is supplied explicitly by the
//! caller via [`Table3ScorecardPolicy`]; there are no `Default` constructors or hard-coded domain
//! tuning or calendar literals (`PSM-REQ-002`).
//!
//! Static/undated `v1.2.0` CSV outputs are never scored with calendar RMSE, pinball loss,
//! exceedance rates, or HAC/bootstrap standard errors (`CONCEPT.md` §4.2). Missing active market
//! observations are never silently compressed into lag-1 steps, unvisited price bins are never
//! interpolated, and undisclosed operational `EH/s` or daily treasury sales are never invented.

use core::cmp::Ordering;
use core::fmt;
use std::collections::{BTreeMap, BTreeSet};
use std::path::Path;

use rand_chacha::ChaCha20Rng;
use rand_chacha::rand_core::{Rng, SeedableRng};

use crate::RunProvenance;
use crate::alignment::{
    AlignmentError, KeyedForecast, ReleasedObservation, align_released_observations,
};
use crate::cadence::{
    CadenceError, CadenceKind, OrdinalStepSlot, SessionCalendarSlot, UtcDailyGridSlot,
    VerifiedCadenceLosses, parse_utc_civil_day, verify_active_session_cadence,
    verify_ordinal_step_cadence, verify_utc_daily_cadence,
};
use crate::consensus::{
    Bip110DeploymentState, ConsensusEpochRecord, ConsensusError, ConsensusReplayVerificationPolicy,
    calculate_next_work_required, difficulty_from_nbits, parse_rfc3339_utc_seconds,
    replay_and_verify_manifest_consensus,
};
use crate::dataset::{
    CftcCotReportRelease, DatasetError, DatasetMode, DatasetTableKind, EtfAndCmeFlowRecord,
    MinerFilingDisclosure, MinerFilingMeasure, MinerTicker, TreasurySaleDisclosure,
    VerifiedDatasetManifest, load_verified_cftc_cot_releases, load_verified_empirical_table_value,
    load_verified_etf_and_cme_flows, load_verified_public_miner_filings,
    load_verified_treasury_sale_windows, verify_dataset_manifest_file,
    verify_table5_cftc_settlement_join,
};
use crate::dataset_series::{
    CorporateTreasuryDailyMnavRecord, DailyPoolSnapshotRecord,
    load_verified_btc_spot_and_ai_index_daily, load_verified_corporate_treasury_daily_mnav,
    load_verified_daily_chain_stats, load_verified_daily_pool_snapshots,
    load_verified_public_miner_equity_series,
};
use crate::engine3::evaluate_entity_concentration;
use crate::hindcast::{
    EnsembleSummary, HindcastConditioningProvenance, HindcastExecutionPolicy,
    Regime2ExperimentBoundary, Regime2HindcastReport, VerifiedConditioningSchedule,
    WindowCorporateSaleSummary, load_verified_regime2_conditioning_schedule,
    verify_regime2_producer_binding,
};
use crate::inference::{
    InferenceError, StationaryBootstrap, newey_west_cadence_mean_se,
    stationary_bootstrap_cadence_mean_se,
};
use crate::legacy_matching::{
    BinnedConditionalCurve, ConcentrationScenarioCandidate, ExitCascadeMonthCandidate,
    LegacyMatchingError, LegacyNamedMiner, MatchedBinnedCurveComparison,
    MatchedConcentrationScenarios, MatchedInstitutionalExitCascade, MatchedMinerFilingContrast,
    PriceBinGrid, PriceBinPlacement, PriceOutcomeSample, bin_conditional_means,
    bin_legacy_stress_test_curves, compare_binned_conditional_curves,
    match_hashrate_concentration_scenarios, match_institutional_exit_cascade_months,
    match_legacy_miners_to_released_filings,
};
use crate::legacy_v1::{
    LegacyV1BaselineBundle, LegacyV1Error, LegacyV1VerificationPolicy,
    load_verified_legacy_v1_baseline,
};
use crate::scenario::{VerifiedScenario, verify_ex_ante_calibration_scenario};
use crate::scoring::{
    ForecastPair, ForecastScores, MeanLossMetric, PairLossError, RankError, ScoringError,
    evaluate_pair_loss, score_forecasts, spearman_rank_agreement,
};
use crate::sha256::Sha256Stream;

const SCORECARD_POLICY_DIGEST_DOMAIN: &[u8] = b"powsec:m3:table3-scorecard-policy:v1\0";
const SCORECARD_REPORT_DIGEST_DOMAIN: &[u8] = b"powsec:m3:table3-scorecard-report:v1\0";
const MILLIS_PER_SECOND: i64 = 1_000;
const STRICT_MAJORITY_SHARE_FLOOR: f64 = 0.5;
const MAX_BINOMIAL_CI_ABS_TOL: f64 = 1.0e-6;
const MAX_BASELINE_DIFFICULTY_REL_TOL: f64 = 1.0e-6;
const LEGACY_CALENDAR_NA_REASON: &str = "legacy v1.2.0 outputs are static or undated CSV grids and are never scored on calendar metrics";

fn normalize_zero(value: f64) -> f64 {
    if value == 0.0 { 0.0 } else { value }
}

fn hash_str(h: &mut Sha256Stream, s: &str) {
    h.update(&(s.len() as u64).to_le_bytes());
    h.update(s.as_bytes());
}

fn hash_f64(h: &mut Sha256Stream, value: f64) {
    h.update(&normalize_zero(value).to_bits().to_le_bytes());
}

fn hash_opt_f64(h: &mut Sha256Stream, value: Option<f64>) {
    match value {
        None => h.update(&[0]),
        Some(v) => {
            h.update(&[1]);
            hash_f64(h, v);
        }
    }
}

fn hash_usize(h: &mut Sha256Stream, value: usize) {
    h.update(&(value as u64).to_le_bytes());
}

fn hash_u32(h: &mut Sha256Stream, value: u32) {
    h.update(&value.to_le_bytes());
}

fn hash_bool(h: &mut Sha256Stream, value: bool) {
    h.update(&[u8::from(value)]);
}

fn parse_rfc3339_utc_ms(ts: &str) -> Result<i64, ScorecardError> {
    let secs = parse_rfc3339_utc_seconds(ts).map_err(ScorecardError::Consensus)?;
    secs.checked_mul(MILLIS_PER_SECOND)
        .ok_or_else(|| ScorecardError::InvalidPolicy {
            detail: format!("UTC timestamp `{ts}` overflows millisecond range"),
        })
}

fn is_valid_sec_cik(cik: &str) -> bool {
    cik.len() == 10 && cik.bytes().all(|b| b.is_ascii_digit())
}

fn miner_ticker_order_key(ticker: MinerTicker) -> u8 {
    match ticker {
        MinerTicker::Mara => 0,
        MinerTicker::Clsk => 1,
        MinerTicker::Riot => 2,
        MinerTicker::Corz => 3,
        MinerTicker::Iren => 4,
        MinerTicker::Cifr => 5,
        MinerTicker::Wulf => 6,
        MinerTicker::Bitf => 7,
        MinerTicker::Hut => 8,
    }
}

/// Typed errors raised while validating policy, verifying provenance, or scoring Table 3 rows.
#[derive(Debug)]
#[non_exhaustive]
pub enum ScorecardError {
    /// Policy failed domain, uniqueness, ordering, or coverage validation.
    InvalidPolicy {
        /// Human-readable validation failure detail.
        detail: String,
    },
    /// Scenario, policy, manifest, or hindcast provenance digests disagreed.
    TamperedProvenance {
        /// Human-readable digest mismatch detail.
        detail: String,
    },
    /// Clock ordering violated causal separation between calibration and evaluation.
    CausalBoundaryViolation {
        /// Human-readable boundary violation detail.
        detail: String,
    },
    /// A declared Row 5 ticker's latest pre-cutoff filing disagreed with its cohort assignment.
    PreCutoffTickerCohortMismatch {
        /// Offending listed-miner ticker symbol.
        ticker: MinerTicker,
        /// Human-readable explanation of the mismatch.
        detail: String,
    },
    /// Scenario initial difficulty disagreed with calibration Table 1's closing origin difficulty.
    BaselineDifficultyMismatch {
        /// Difficulty configured in `scenario.engine1_daa.initial_difficulty`.
        scenario_initial_difficulty: f64,
        /// Closing difficulty in calibration Table 1 on the origin UTC date.
        dataset_origin_difficulty: f64,
        /// Relative difference `|scenario - dataset| / dataset`.
        rel_diff: f64,
        /// Maximum allowed relative tolerance from policy.
        max_rel_tol: f64,
    },
    /// Calibration or evaluation retarget epoch boundary disagreed with scenario state.
    EpochBoundaryMismatch {
        /// Human-readable epoch alignment failure detail.
        detail: String,
    },
    /// A causally released post-cutoff Form 8-K sale window lacked a matching hindcast forecast.
    MissingSaleWindowForecast {
        /// Configured corporate treasury entity identifier.
        entity_id: String,
        /// Inclusive start UTC date (`YYYY-MM-DD`).
        start_date_utc: String,
        /// Inclusive end UTC date (`YYYY-MM-DD`).
        end_date_utc: String,
    },
    /// A policy `(entity_id, cik)` mapping disagreed with Table 6 filing identities.
    TreasuryEntityCikMismatch {
        /// Corporate treasury entity identifier.
        entity_id: String,
        /// CIK supplied by policy.
        policy_cik: String,
        /// CIK recorded in Table 6 filings when known.
        expected_cik: Option<String>,
        /// Human-readable explanation of the mismatch.
        detail: String,
    },
    /// An active session or required observation key lacked a released empirical value.
    MissingActiveObservation {
        /// Scorecard row or table context.
        context: String,
        /// Missing target identity key.
        key: String,
    },
    /// Underlying empirical dataset manifest or table loader failed.
    Dataset(DatasetError),
    /// Underlying Bitcoin consensus replay verification failed.
    Consensus(ConsensusError),
    /// Underlying frozen `v1.2.0` baseline verification failed.
    LegacyV1(LegacyV1Error),
    /// Underlying legacy curve or row matching failed.
    LegacyMatching(LegacyMatchingError),
    /// Release-gated identity alignment failed.
    Alignment {
        /// Scorecard row context.
        context: String,
        /// Underlying alignment error.
        source: AlignmentError,
    },
    /// Forecast scoring failed.
    Scoring {
        /// Scorecard row context.
        context: String,
        /// Underlying scoring error.
        source: ScoringError,
    },
    /// Per-observation loss evaluation failed.
    PairLoss {
        /// Scorecard row context.
        context: String,
        /// Underlying pair-loss error.
        source: PairLossError,
    },
    /// Cadence verification failed on a series requiring strict step continuity.
    Cadence {
        /// Scorecard row context.
        context: String,
        /// Underlying cadence error.
        source: CadenceError,
    },
    /// Dependence-aware standard error estimation failed.
    Inference {
        /// Scorecard row context.
        context: String,
        /// Underlying inference error.
        source: InferenceError,
    },
    /// Spearman rank agreement failed.
    Rank {
        /// Scorecard row context.
        context: String,
        /// Underlying rank error.
        source: RankError,
    },
    /// Perturbing the top named entity share pushed it outside `[0.0, 1.0]`.
    ConcentrationPerturbationOutOfBounds {
        /// Legacy concentration scenario label.
        scenario: String,
        /// Resulting shifted top named entity share.
        shifted_top_share: f64,
    },
    /// Invalid domain argument passed to [`clopper_pearson_binomial_ci`].
    BinomialDomain {
        /// Human-readable domain error detail.
        detail: String,
    },
}

impl fmt::Display for ScorecardError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::InvalidPolicy { detail } => write!(f, "invalid scorecard policy: {detail}"),
            Self::TamperedProvenance { detail } => write!(f, "tampered provenance: {detail}"),
            Self::CausalBoundaryViolation { detail } => {
                write!(f, "causal boundary violation: {detail}")
            }
            Self::PreCutoffTickerCohortMismatch { ticker, detail } => {
                write!(
                    f,
                    "pre-cutoff ticker cohort mismatch for {ticker}: {detail}"
                )
            }
            Self::BaselineDifficultyMismatch {
                scenario_initial_difficulty,
                dataset_origin_difficulty,
                rel_diff,
                max_rel_tol,
            } => write!(
                f,
                "baseline difficulty mismatch: scenario={scenario_initial_difficulty} vs dataset={dataset_origin_difficulty} (rel_diff={rel_diff} > {max_rel_tol})"
            ),
            Self::EpochBoundaryMismatch { detail } => {
                write!(f, "epoch boundary mismatch: {detail}")
            }
            Self::MissingSaleWindowForecast {
                entity_id,
                start_date_utc,
                end_date_utc,
            } => write!(
                f,
                "missing corporate sale window forecast for {entity_id} [{start_date_utc}, {end_date_utc}]"
            ),
            Self::TreasuryEntityCikMismatch {
                entity_id,
                policy_cik,
                expected_cik,
                detail,
            } => write!(
                f,
                "treasury entity/CIK mismatch for `{entity_id}` (policy_cik=`{policy_cik}`, expected_cik={expected_cik:?}): {detail}"
            ),
            Self::MissingActiveObservation { context, key } => {
                write!(f, "missing active observation in {context} for `{key}`")
            }
            Self::Dataset(err) => write!(f, "dataset error: {err}"),
            Self::Consensus(err) => write!(f, "consensus error: {err}"),
            Self::LegacyV1(err) => write!(f, "legacy v1 error: {err}"),
            Self::LegacyMatching(err) => write!(f, "legacy matching error: {err}"),
            Self::Alignment { context, source } => {
                write!(f, "alignment error in {context}: {source}")
            }
            Self::Scoring { context, source } => write!(f, "scoring error in {context}: {source}"),
            Self::PairLoss { context, source } => {
                write!(f, "pair loss error in {context}: {source}")
            }
            Self::Cadence { context, source } => write!(f, "cadence error in {context}: {source}"),
            Self::Inference { context, source } => {
                write!(f, "inference error in {context}: {source}")
            }
            Self::Rank { context, source } => write!(f, "rank error in {context}: {source}"),
            Self::ConcentrationPerturbationOutOfBounds {
                scenario,
                shifted_top_share,
            } => write!(
                f,
                "concentration perturbation out of bounds for `{scenario}`: shifted_top_share={shifted_top_share}"
            ),
            Self::BinomialDomain { detail } => write!(f, "binomial CI domain error: {detail}"),
        }
    }
}

impl std::error::Error for ScorecardError {
    fn source(&self) -> Option<&(dyn std::error::Error + 'static)> {
        match self {
            Self::Dataset(err) => Some(err),
            Self::Consensus(err) => Some(err),
            Self::LegacyV1(err) => Some(err),
            Self::LegacyMatching(err) => Some(err),
            Self::Alignment { source, .. } => Some(source),
            Self::Scoring { source, .. } => Some(source),
            Self::PairLoss { source, .. } => Some(source),
            Self::Cadence { source, .. } => Some(source),
            Self::Inference { source, .. } => Some(source),
            Self::Rank { source, .. } => Some(source),
            _ => None,
        }
    }
}

/// Explicit caller-supplied policy governing `M3.2` Table 3 empirical scorecard evaluation
/// (`PSM-REQ-002`; zero `Default` implementations).
#[derive(Debug, Clone, PartialEq)]
pub struct Table3ScorecardPolicy {
    /// Repository-relative path to the empirical evaluation dataset manifest.
    pub evaluation_manifest_rel_path: String,
    /// Repository-relative path to the CFTC Commitments of Traders evaluation manifest.
    pub cftc_cot_manifest_rel_path: String,
    /// Inclusive RFC 3339 UTC evaluation release cutoff (`YYYY-MM-DDTHH:MM:SSZ`).
    pub evaluation_as_of_utc: String,
    /// Consensus replay verification policy for calibration and evaluation manifests.
    pub consensus_replay_policy: ConsensusReplayVerificationPolicy,
    /// Verification policy for the frozen `v1.2.0` archival bundle.
    pub legacy_policy: LegacyV1VerificationPolicy,
    /// Newey–West Bartlett maximum lag for contiguous UTC daily series.
    pub hac_max_lag_daily: usize,
    /// Newey–West Bartlett maximum lag for active market-session series.
    pub hac_max_lag_sessions: usize,
    /// Newey–West Bartlett maximum lag for consecutive retarget epochs.
    pub hac_max_lag_epochs: usize,
    /// Newey–West Bartlett maximum lag for uniform contiguous CFTC weekly intervals.
    pub hac_max_lag_cftc_weeks: usize,
    /// Stationary block bootstrap configuration for UTC daily series.
    pub bootstrap_daily: StationaryBootstrap,
    /// Stationary block bootstrap configuration for active market-session series.
    pub bootstrap_sessions: StationaryBootstrap,
    /// Stationary block bootstrap configuration for consecutive retarget epochs.
    pub bootstrap_epochs: StationaryBootstrap,
    /// Stationary block bootstrap configuration for uniform contiguous CFTC weekly intervals.
    pub bootstrap_cftc_weeks: StationaryBootstrap,
    /// Two-sided significance level `alpha` in `(0.0, 1.0)` for equal-tailed bootstrap percentile CIs.
    pub bootstrap_ci_alpha: f64,
    /// Explicit upper bound (`>= 2`) on every bootstrap `replications` setting before allocation.
    pub max_bootstrap_replications: usize,
    /// Non-empty, duplicate-free list of Table 3 tickers classified as AI/HPC pivot miners.
    pub ai_pivot_tickers: Vec<MinerTicker>,
    /// Non-empty, duplicate-free list of Table 3 tickers classified as pure-play miners.
    pub pure_play_tickers: Vec<MinerTicker>,
    /// Mapping of configured corporate treasury `(entity_id, issuer_cik)` pairs.
    pub treasury_entity_ciks: Vec<(String, String)>,
    /// Maps each [`LegacyNamedMiner`] firm to one valid scenario cohort index; multiple firms may share a cohort index.
    pub legacy_miner_cohort_indices: Vec<(LegacyNamedMiner, usize)>,
    /// Strictly ascending valid `YYYY-MM-DD` quarterly filing period end dates for Row 10.
    pub row10_filing_period_end_dates_utc: Vec<String>,
    /// Inclusive UTC start date (`YYYY-MM-DD`) of the Row 11 focus window.
    pub row11_focus_window_start_utc: String,
    /// Inclusive UTC end date (`YYYY-MM-DD`) of the Row 11 focus window.
    pub row11_focus_window_end_utc: String,
    /// Two-sided significance level `alpha` in `(0.0, 1.0)` for exact Clopper–Pearson CIs.
    pub binomial_ci_alpha: f64,
    /// Target bisection width tolerance in `(0.0, 1.0e-6]` for exact Clopper–Pearson CIs.
    pub binomial_ci_abs_tol: f64,
    /// Maximum permitted binomial trial count (`>= 1`).
    pub max_binomial_window_blocks: u32,
    /// Maximum relative tolerance in `(0.0, 1.0e-6]` between scenario and origin difficulties.
    pub baseline_difficulty_rel_tol: f64,
}

impl Table3ScorecardPolicy {
    /// Validates all nested policies, ticker partitions, CIK mappings, cohort mappings, dates,
    /// and numerical tolerances before accessing files or scoring forecasts.
    ///
    /// # Errors
    ///
    /// Returns [`ScorecardError::InvalidPolicy`] (or nested [`ScorecardError::Consensus`] /
    /// [`ScorecardError::LegacyV1`]) on any violated precondition.
    pub fn validate(&self) -> Result<(), ScorecardError> {
        if self.evaluation_manifest_rel_path.trim().is_empty()
            || self.evaluation_manifest_rel_path.trim() != self.evaluation_manifest_rel_path
        {
            return Err(ScorecardError::InvalidPolicy {
                detail: String::from("evaluation_manifest_rel_path must be non-empty and trimmed"),
            });
        }
        if self.cftc_cot_manifest_rel_path.trim().is_empty()
            || self.cftc_cot_manifest_rel_path.trim() != self.cftc_cot_manifest_rel_path
        {
            return Err(ScorecardError::InvalidPolicy {
                detail: String::from("cftc_cot_manifest_rel_path must be non-empty and trimmed"),
            });
        }
        parse_rfc3339_utc_ms(&self.evaluation_as_of_utc)?;
        self.consensus_replay_policy
            .validate()
            .map_err(ScorecardError::Consensus)?;
        self.legacy_policy
            .validate()
            .map_err(ScorecardError::LegacyV1)?;

        if !self.bootstrap_ci_alpha.is_finite()
            || self.bootstrap_ci_alpha <= 0.0
            || self.bootstrap_ci_alpha >= 1.0
        {
            return Err(ScorecardError::InvalidPolicy {
                detail: String::from("bootstrap_ci_alpha must be finite and in (0.0, 1.0)"),
            });
        }
        if self.max_bootstrap_replications < 2 {
            return Err(ScorecardError::InvalidPolicy {
                detail: String::from("max_bootstrap_replications must be >= 2"),
            });
        }
        if core::alloc::Layout::array::<f64>(self.max_bootstrap_replications).is_err() {
            return Err(ScorecardError::InvalidPolicy {
                detail: format!(
                    "max_bootstrap_replications ({}) exceeds f64 buffer byte layout",
                    self.max_bootstrap_replications
                ),
            });
        }
        for (label, bs, produces_percentile_ci) in [
            ("bootstrap_daily", self.bootstrap_daily, true),
            ("bootstrap_sessions", self.bootstrap_sessions, true),
            ("bootstrap_epochs", self.bootstrap_epochs, false),
            ("bootstrap_cftc_weeks", self.bootstrap_cftc_weeks, false),
        ] {
            if bs.mean_block_length == 0 {
                return Err(ScorecardError::InvalidPolicy {
                    detail: format!("{label}.mean_block_length must be >= 1"),
                });
            }
            if bs.replications < 2 {
                return Err(ScorecardError::InvalidPolicy {
                    detail: format!("{label}.replications must be >= 2"),
                });
            }
            if bs.replications > self.max_bootstrap_replications {
                return Err(ScorecardError::InvalidPolicy {
                    detail: format!(
                        "{label}.replications ({}) exceeds max_bootstrap_replications ({})",
                        bs.replications, self.max_bootstrap_replications
                    ),
                });
            }
            if core::alloc::Layout::array::<f64>(bs.replications).is_err() {
                return Err(ScorecardError::InvalidPolicy {
                    detail: format!(
                        "{label}.replications ({}) exceeds f64 buffer byte layout",
                        bs.replications
                    ),
                });
            }
            if produces_percentile_ci
                && (bs.replications as f64) * (self.bootstrap_ci_alpha / 2.0) < 1.0
            {
                return Err(ScorecardError::InvalidPolicy {
                    detail: format!(
                        "{label}.replications ({}) is too small for bootstrap_ci_alpha ({}): require replications * (alpha / 2) >= 1.0",
                        bs.replications, self.bootstrap_ci_alpha
                    ),
                });
            }
        }

        if self.ai_pivot_tickers.is_empty() {
            return Err(ScorecardError::InvalidPolicy {
                detail: String::from("ai_pivot_tickers cannot be empty"),
            });
        }
        if self.pure_play_tickers.is_empty() {
            return Err(ScorecardError::InvalidPolicy {
                detail: String::from("pure_play_tickers cannot be empty"),
            });
        }
        let mut ai_set = BTreeSet::new();
        for &ticker in &self.ai_pivot_tickers {
            if !ai_set.insert(miner_ticker_order_key(ticker)) {
                return Err(ScorecardError::InvalidPolicy {
                    detail: format!("duplicate ticker `{ticker}` in ai_pivot_tickers"),
                });
            }
        }
        let mut pure_set = BTreeSet::new();
        for &ticker in &self.pure_play_tickers {
            let key = miner_ticker_order_key(ticker);
            if !pure_set.insert(key) {
                return Err(ScorecardError::InvalidPolicy {
                    detail: format!("duplicate ticker `{ticker}` in pure_play_tickers"),
                });
            }
            if ai_set.contains(&key) {
                return Err(ScorecardError::InvalidPolicy {
                    detail: format!(
                        "ticker `{ticker}` cannot appear in both ai_pivot_tickers and pure_play_tickers"
                    ),
                });
            }
        }

        if self.treasury_entity_ciks.is_empty() {
            return Err(ScorecardError::InvalidPolicy {
                detail: String::from("treasury_entity_ciks cannot be empty"),
            });
        }
        let mut seen_entities = BTreeSet::new();
        let mut seen_ciks = BTreeSet::new();
        for (entity_id, cik) in &self.treasury_entity_ciks {
            if entity_id.is_empty() || entity_id.trim() != entity_id {
                return Err(ScorecardError::InvalidPolicy {
                    detail: format!(
                        "treasury entity_id `{entity_id}` must be non-empty and trimmed"
                    ),
                });
            }
            if !is_valid_sec_cik(cik) {
                return Err(ScorecardError::InvalidPolicy {
                    detail: format!(
                        "treasury issuer_cik `{cik}` for `{entity_id}` must be 10 ASCII digits"
                    ),
                });
            }
            if !seen_entities.insert(entity_id.as_str()) {
                return Err(ScorecardError::InvalidPolicy {
                    detail: format!("duplicate treasury entity_id `{entity_id}`"),
                });
            }
            if !seen_ciks.insert(cik.as_str()) {
                return Err(ScorecardError::InvalidPolicy {
                    detail: format!("duplicate treasury issuer_cik `{cik}`"),
                });
            }
        }

        if self.legacy_miner_cohort_indices.len() != LegacyNamedMiner::ALL.len() {
            return Err(ScorecardError::InvalidPolicy {
                detail: format!(
                    "legacy_miner_cohort_indices must contain all {} LegacyNamedMiner entries once each",
                    LegacyNamedMiner::ALL.len()
                ),
            });
        }
        let mut seen_legacy = BTreeSet::new();
        for &(miner, _idx) in &self.legacy_miner_cohort_indices {
            if !seen_legacy.insert(miner) {
                return Err(ScorecardError::InvalidPolicy {
                    detail: format!(
                        "duplicate LegacyNamedMiner `{miner}` in legacy_miner_cohort_indices"
                    ),
                });
            }
        }
        for miner in LegacyNamedMiner::ALL {
            if !seen_legacy.contains(&miner) {
                return Err(ScorecardError::InvalidPolicy {
                    detail: format!(
                        "missing LegacyNamedMiner `{miner}` in legacy_miner_cohort_indices"
                    ),
                });
            }
        }

        if self.row10_filing_period_end_dates_utc.is_empty() {
            return Err(ScorecardError::InvalidPolicy {
                detail: String::from("row10_filing_period_end_dates_utc cannot be empty"),
            });
        }
        let mut prev_period_day: Option<i64> = None;
        for date in &self.row10_filing_period_end_dates_utc {
            let day = parse_utc_civil_day(date).ok_or_else(|| ScorecardError::InvalidPolicy {
                detail: format!("invalid Row 10 period end date `{date}`"),
            })?;
            if let Some(prev) = prev_period_day
                && day <= prev
            {
                return Err(ScorecardError::InvalidPolicy {
                    detail: format!(
                        "row10_filing_period_end_dates_utc must be strictly ascending (saw `{date}`)"
                    ),
                });
            }
            prev_period_day = Some(day);
        }

        let focus_start =
            parse_utc_civil_day(&self.row11_focus_window_start_utc).ok_or_else(|| {
                ScorecardError::InvalidPolicy {
                    detail: format!(
                        "invalid row11_focus_window_start_utc `{}`",
                        self.row11_focus_window_start_utc
                    ),
                }
            })?;
        let focus_end = parse_utc_civil_day(&self.row11_focus_window_end_utc).ok_or_else(|| {
            ScorecardError::InvalidPolicy {
                detail: format!(
                    "invalid row11_focus_window_end_utc `{}`",
                    self.row11_focus_window_end_utc
                ),
            }
        })?;
        if focus_start > focus_end {
            return Err(ScorecardError::InvalidPolicy {
                detail: format!(
                    "row11_focus_window_start_utc `{}` exceeds row11_focus_window_end_utc `{}`",
                    self.row11_focus_window_start_utc, self.row11_focus_window_end_utc
                ),
            });
        }

        if !self.binomial_ci_alpha.is_finite()
            || self.binomial_ci_alpha <= 0.0
            || self.binomial_ci_alpha >= 1.0
        {
            return Err(ScorecardError::InvalidPolicy {
                detail: String::from("binomial_ci_alpha must be finite and in (0.0, 1.0)"),
            });
        }
        if !self.binomial_ci_abs_tol.is_finite()
            || self.binomial_ci_abs_tol <= 0.0
            || self.binomial_ci_abs_tol > MAX_BINOMIAL_CI_ABS_TOL
        {
            return Err(ScorecardError::InvalidPolicy {
                detail: format!(
                    "binomial_ci_abs_tol must be finite and in (0.0, {MAX_BINOMIAL_CI_ABS_TOL}]"
                ),
            });
        }
        if self.max_binomial_window_blocks == 0 {
            return Err(ScorecardError::InvalidPolicy {
                detail: String::from("max_binomial_window_blocks must be >= 1"),
            });
        }
        if !self.baseline_difficulty_rel_tol.is_finite()
            || self.baseline_difficulty_rel_tol <= 0.0
            || self.baseline_difficulty_rel_tol > MAX_BASELINE_DIFFICULTY_REL_TOL
        {
            return Err(ScorecardError::InvalidPolicy {
                detail: format!(
                    "baseline_difficulty_rel_tol must be finite and in (0.0, {MAX_BASELINE_DIFFICULTY_REL_TOL}]"
                ),
            });
        }
        Ok(())
    }

    /// Computes a deterministic domain-separated SHA-256 digest over all fields of this policy.
    #[must_use]
    pub fn effective_scorecard_policy_sha256(&self) -> String {
        fn hash_bs(h: &mut Sha256Stream, bs: StationaryBootstrap) {
            hash_usize(h, bs.mean_block_length);
            hash_usize(h, bs.replications);
            h.update(&bs.seed);
        }

        let mut h = Sha256Stream::new();
        h.update(SCORECARD_POLICY_DIGEST_DOMAIN);
        hash_str(&mut h, &self.evaluation_manifest_rel_path);
        hash_str(&mut h, &self.cftc_cot_manifest_rel_path);
        hash_str(&mut h, &self.evaluation_as_of_utc);

        let cr = &self.consensus_replay_policy;
        hash_usize(&mut h, cr.dataset_policy.max_json_depth);
        hash_f64(&mut h, cr.dataset_policy.signaling_share_abs_tol);
        hash_u32(&mut h, cr.pow_params.pow_limit_nbits);
        h.update(&cr.pow_params.target_timespan_seconds.to_le_bytes());
        hash_u32(&mut h, cr.pow_params.retarget_interval_blocks);
        h.update(&cr.pow_params.min_timespan_divisor.to_le_bytes());
        h.update(&cr.pow_params.max_timespan_multiplier.to_le_bytes());
        hash_bool(&mut h, cr.pow_params.no_retargeting);
        match cr.pow_params.bip54_timewarp {
            None => h.update(&[0]),
            Some(p) => {
                h.update(&[1]);
                h.update(&p.max_period_start_backwarp_seconds.to_le_bytes());
                hash_bool(&mut h, p.enforce_period_end_monotonicity);
            }
        }
        match cr.pow_params.bip94_boundary_grace_seconds {
            None => h.update(&[0]),
            Some(s) => {
                h.update(&[1]);
                h.update(&s.to_le_bytes());
            }
        }
        let bp = &cr.bip110_params;
        hash_u32(&mut h, bp.period_blocks);
        hash_u32(&mut h, bp.started_start_height);
        hash_u32(&mut h, bp.lock_in_threshold_blocks);
        hash_u32(&mut h, bp.max_activation_height);
        hash_u32(&mut h, bp.active_duration_blocks);
        hash_u32(&mut h, bp.version_top_bits_mask);
        hash_u32(&mut h, bp.version_top_bits_expected);
        h.update(&[bp.signal_bit]);
        hash_f64(&mut h, cr.difficulty_rel_tol);
        hash_f64(&mut h, cr.activation_threshold_abs_tol);

        hash_str(&mut h, &self.legacy_policy.provenance_rel_path);
        hash_f64(&mut h, self.legacy_policy.cascade_conservation_abs_tol);

        hash_usize(&mut h, self.hac_max_lag_daily);
        hash_usize(&mut h, self.hac_max_lag_sessions);
        hash_usize(&mut h, self.hac_max_lag_epochs);
        hash_usize(&mut h, self.hac_max_lag_cftc_weeks);
        hash_bs(&mut h, self.bootstrap_daily);
        hash_bs(&mut h, self.bootstrap_sessions);
        hash_bs(&mut h, self.bootstrap_epochs);
        hash_bs(&mut h, self.bootstrap_cftc_weeks);
        hash_f64(&mut h, self.bootstrap_ci_alpha);
        hash_usize(&mut h, self.max_bootstrap_replications);

        hash_usize(&mut h, self.ai_pivot_tickers.len());
        for &ticker in &self.ai_pivot_tickers {
            hash_str(&mut h, ticker.as_str());
        }
        hash_usize(&mut h, self.pure_play_tickers.len());
        for &ticker in &self.pure_play_tickers {
            hash_str(&mut h, ticker.as_str());
        }
        hash_usize(&mut h, self.treasury_entity_ciks.len());
        for (entity_id, cik) in &self.treasury_entity_ciks {
            hash_str(&mut h, entity_id);
            hash_str(&mut h, cik);
        }
        hash_usize(&mut h, self.legacy_miner_cohort_indices.len());
        for &(miner, idx) in &self.legacy_miner_cohort_indices {
            hash_str(&mut h, miner.as_str());
            hash_usize(&mut h, idx);
        }
        hash_usize(&mut h, self.row10_filing_period_end_dates_utc.len());
        for d in &self.row10_filing_period_end_dates_utc {
            hash_str(&mut h, d);
        }
        hash_str(&mut h, &self.row11_focus_window_start_utc);
        hash_str(&mut h, &self.row11_focus_window_end_utc);
        hash_f64(&mut h, self.binomial_ci_alpha);
        hash_f64(&mut h, self.binomial_ci_abs_tol);
        hash_u32(&mut h, self.max_binomial_window_blocks);
        hash_f64(&mut h, self.baseline_difficulty_rel_tol);
        h.finalize_hex()
    }
}

/// Strictly non-negative extended-range binary float `mant * 2^exp2`.
/// When `mant == 0.0`, `exp2` is normalized to `0`.
/// When `mant > 0.0`, `mant` is normalized via `libm::frexp` to `[0.5, 1.0)`.
#[derive(Debug, Clone, Copy, PartialEq)]
struct ExtFloat {
    mant: f64,
    exp2: i64,
}

impl ExtFloat {
    const ZERO: Self = Self { mant: 0.0, exp2: 0 };
    const ONE: Self = Self { mant: 0.5, exp2: 1 };

    fn is_zero(self) -> bool {
        self.mant == 0.0
    }

    fn from_scaled(value: f64, exp2: i64) -> Self {
        if value <= 0.0 {
            return Self::ZERO;
        }
        let (m, e) = libm::frexp(value);
        Self {
            mant: m,
            exp2: exp2 + i64::from(e),
        }
    }

    fn from_f64(value: f64) -> Self {
        Self::from_scaled(value, 0)
    }

    fn half_of(value: f64) -> Self {
        if value <= 0.0 {
            return Self::ZERO;
        }
        let (m, e) = libm::frexp(value);
        Self {
            mant: m,
            exp2: i64::from(e) - 1,
        }
    }

    fn cmp_exact(self, other: Self) -> Ordering {
        match (self.is_zero(), other.is_zero()) {
            (true, true) => Ordering::Equal,
            (true, false) => Ordering::Less,
            (false, true) => Ordering::Greater,
            (false, false) => self
                .exp2
                .cmp(&other.exp2)
                .then_with(|| self.mant.total_cmp(&other.mant)),
        }
    }

    fn mul_down(self, other: Self) -> Self {
        let lo = (self.mant * other.mant).next_down().max(0.0);
        Self::from_scaled(lo, self.exp2 + other.exp2)
    }

    fn mul_up(self, other: Self) -> Self {
        if self.is_zero() || other.is_zero() {
            return Self::ZERO;
        }
        let hi = (self.mant * other.mant).next_up();
        Self::from_scaled(hi, self.exp2 + other.exp2)
    }

    fn div_down(self, other: Self) -> Self {
        if self.is_zero() {
            return Self::ZERO;
        }
        let lo = (self.mant / other.mant).next_down().max(0.0);
        Self::from_scaled(lo, self.exp2 - other.exp2)
    }

    fn div_up(self, other: Self) -> Self {
        if self.is_zero() {
            return Self::ZERO;
        }
        let hi = (self.mant / other.mant).next_up();
        Self::from_scaled(hi, self.exp2 - other.exp2)
    }

    fn add_down(self, other: Self) -> Self {
        if self.is_zero() {
            return other;
        }
        if other.is_zero() {
            return self;
        }
        let (hi, lo) = if self.exp2 >= other.exp2 {
            (self, other)
        } else {
            (other, self)
        };
        let diff = hi.exp2.saturating_sub(lo.exp2);
        if diff > 54 {
            return hi;
        }
        let lo_scaled = libm::ldexp(lo.mant, -(diff as i32));
        let s = (hi.mant + lo_scaled).next_down().max(0.0);
        Self::from_scaled(s, hi.exp2)
    }

    fn add_up(self, other: Self) -> Self {
        if self.is_zero() {
            return other;
        }
        if other.is_zero() {
            return self;
        }
        let (hi, lo) = if self.exp2 >= other.exp2 {
            (self, other)
        } else {
            (other, self)
        };
        let diff = hi.exp2.saturating_sub(lo.exp2);
        if diff > 53 {
            return Self::from_scaled(hi.mant.next_up(), hi.exp2);
        }
        let lo_scaled = libm::ldexp(lo.mant, -(diff as i32));
        let s = (hi.mant + lo_scaled).next_up();
        Self::from_scaled(s, hi.exp2)
    }

    fn pow_down(mut self, mut exp: u32) -> Self {
        let mut acc = Self::ONE;
        for _ in exp.leading_zeros()..u32::BITS {
            if (exp & 1) == 1 {
                acc = acc.mul_down(self);
            }
            exp >>= 1;
            self = self.mul_down(self);
        }
        acc
    }

    fn pow_up(mut self, mut exp: u32) -> Self {
        let mut acc = Self::ONE;
        for _ in exp.leading_zeros()..u32::BITS {
            if (exp & 1) == 1 {
                acc = acc.mul_up(self);
            }
            exp >>= 1;
            self = self.mul_up(self);
        }
        acc
    }
}

#[derive(Debug, Clone, Copy, PartialEq)]
struct ExtInterval {
    lo: ExtFloat,
    hi: ExtFloat,
}

fn complement_interval(p: f64) -> ExtInterval {
    let q = 1.0 - p;
    if p >= 0.5 {
        // Sterbenz's lemma: 1.0 - p is exact for p in [0.5, 1.0].
        let qf = ExtFloat::from_f64(q);
        ExtInterval { lo: qf, hi: qf }
    } else {
        ExtInterval {
            lo: ExtFloat::from_f64(q.next_down().max(0.0)),
            hi: ExtFloat::from_f64(q.next_up()),
        }
    }
}

fn binom_mode_pivot(n: u32, p: f64) -> u32 {
    (((f64::from(n) + 1.0) * p).floor() as u32).min(n)
}

/// Computes certified outward-rounded bounds `(lo, hi)` enclosing the exact binomial tail
/// probability `P_p[X >= k]` (when `upper == true`) or `P_p[X <= k]` (when `upper == false`)
/// so that `lo <= exact_tail <= hi`.
fn binom_tail_bounds(k: u32, n: u32, p: f64, upper: bool) -> (ExtFloat, ExtFloat) {
    if upper && k == 0 {
        return (ExtFloat::ONE, ExtFloat::ONE);
    }
    if !upper && k >= n {
        return (ExtFloat::ONE, ExtFloat::ONE);
    }
    if p <= 0.0 {
        return if upper {
            (ExtFloat::ZERO, ExtFloat::ZERO)
        } else {
            (ExtFloat::ONE, ExtFloat::ONE)
        };
    }
    if p >= 1.0 {
        return if upper {
            (ExtFloat::ONE, ExtFloat::ONE)
        } else {
            (ExtFloat::ZERO, ExtFloat::ZERO)
        };
    }
    let pf = ExtFloat::from_f64(p);
    let q = complement_interval(p);
    if upper && k == n {
        return (pf.pow_down(n), pf.pow_up(n));
    }
    if k == 0 {
        return (q.lo.pow_down(n), q.hi.pow_up(n));
    }

    let mode = binom_mode_pivot(n, p);
    let mut s_lt_lo = ExtFloat::ZERO;
    let mut s_lt_hi = ExtFloat::ZERO;
    let mut s_ge_lo = ExtFloat::ZERO;
    let mut s_ge_hi = ExtFloat::ZERO;
    let mut s_le_lo = ExtFloat::ZERO;
    let mut s_le_hi = ExtFloat::ZERO;
    let mut s_gt_lo = ExtFloat::ZERO;
    let mut s_gt_hi = ExtFloat::ZERO;

    let accumulate = |j: u32,
                      w: ExtInterval,
                      s_lt_lo: &mut ExtFloat,
                      s_lt_hi: &mut ExtFloat,
                      s_ge_lo: &mut ExtFloat,
                      s_ge_hi: &mut ExtFloat,
                      s_le_lo: &mut ExtFloat,
                      s_le_hi: &mut ExtFloat,
                      s_gt_lo: &mut ExtFloat,
                      s_gt_hi: &mut ExtFloat| {
        if j < k {
            *s_lt_lo = s_lt_lo.add_down(w.lo);
            *s_lt_hi = s_lt_hi.add_up(w.hi);
        } else {
            *s_ge_lo = s_ge_lo.add_down(w.lo);
            *s_ge_hi = s_ge_hi.add_up(w.hi);
        }
        if j <= k {
            *s_le_lo = s_le_lo.add_down(w.lo);
            *s_le_hi = s_le_hi.add_up(w.hi);
        } else {
            *s_gt_lo = s_gt_lo.add_down(w.lo);
            *s_gt_hi = s_gt_hi.add_up(w.hi);
        }
    };

    let unit = ExtInterval {
        lo: ExtFloat::ONE,
        hi: ExtFloat::ONE,
    };
    accumulate(
        mode,
        unit,
        &mut s_lt_lo,
        &mut s_lt_hi,
        &mut s_ge_lo,
        &mut s_ge_hi,
        &mut s_le_lo,
        &mut s_le_hi,
        &mut s_gt_lo,
        &mut s_gt_hi,
    );

    let mut w_up = unit;
    for j in mode..n {
        let num = ExtFloat::from_f64(f64::from(n - j));
        let den = ExtFloat::from_f64(f64::from(j + 1));
        w_up = ExtInterval {
            lo: w_up
                .lo
                .mul_down(num)
                .mul_down(pf)
                .div_down(den)
                .div_down(q.hi),
            hi: w_up.hi.mul_up(num).mul_up(pf).div_up(den).div_up(q.lo),
        };
        accumulate(
            j + 1,
            w_up,
            &mut s_lt_lo,
            &mut s_lt_hi,
            &mut s_ge_lo,
            &mut s_ge_hi,
            &mut s_le_lo,
            &mut s_le_hi,
            &mut s_gt_lo,
            &mut s_gt_hi,
        );
    }

    let mut w_dn = unit;
    for j in (1..=mode).rev() {
        let num = ExtFloat::from_f64(f64::from(j));
        let den = ExtFloat::from_f64(f64::from(n - j + 1));
        w_dn = ExtInterval {
            lo: w_dn
                .lo
                .mul_down(num)
                .mul_down(q.lo)
                .div_down(den)
                .div_down(pf),
            hi: w_dn.hi.mul_up(num).mul_up(q.hi).div_up(den).div_up(pf),
        };
        accumulate(
            j - 1,
            w_dn,
            &mut s_lt_lo,
            &mut s_lt_hi,
            &mut s_ge_lo,
            &mut s_ge_hi,
            &mut s_le_lo,
            &mut s_le_hi,
            &mut s_gt_lo,
            &mut s_gt_hi,
        );
    }

    if upper {
        let lo = if s_ge_lo.is_zero() {
            ExtFloat::ZERO
        } else {
            let denom_hi = s_ge_lo.add_up(s_lt_hi);
            s_ge_lo.div_down(denom_hi)
        };
        let hi = if s_ge_hi.is_zero() {
            ExtFloat::ZERO
        } else {
            let denom_lo = s_lt_lo.add_down(s_ge_hi);
            if denom_lo.is_zero() {
                ExtFloat::ONE
            } else {
                s_ge_hi.div_up(denom_lo)
            }
        };
        (lo, hi)
    } else {
        let lo = if s_le_lo.is_zero() {
            ExtFloat::ZERO
        } else {
            let denom_hi = s_le_lo.add_up(s_gt_hi);
            s_le_lo.div_down(denom_hi)
        };
        let hi = if s_le_hi.is_zero() {
            ExtFloat::ZERO
        } else {
            let denom_lo = s_le_hi.add_down(s_gt_lo);
            if denom_lo.is_zero() {
                ExtFloat::ONE
            } else {
                s_le_hi.div_up(denom_lo)
            }
        };
        (lo, hi)
    }
}

#[cfg(test)]
fn binom_tail_upper_bound(k: u32, n: u32, p: f64, upper: bool) -> ExtFloat {
    binom_tail_bounds(k, n, p, upper).1
}

// A unit interval needs 1074 halvings to reach the smallest binary64 subnormal.
// Allow the entire binary64 exponent span for rounding and fail closed on nonprogress.
fn bisect_probability(
    mut lo: f64,
    mut hi: f64,
    move_lo: impl Fn(f64) -> bool,
) -> Result<(f64, f64), ScorecardError> {
    for _ in f64::MIN_EXP..f64::MAX_EXP {
        let mid = lo + 0.5 * (hi - lo);
        if mid == lo || mid == hi {
            return Ok((lo, hi));
        }
        if move_lo(mid) {
            lo = mid;
        } else {
            hi = mid;
        }
    }
    Err(ScorecardError::BinomialDomain {
        detail: String::from("probability bisection did not converge"),
    })
}

/// Computes a rigorous, outward-rounded two-sided Clopper–Pearson `(1 - alpha)` binomial
/// confidence interval using pure-Rust directed-rounding extended-exponent interval arithmetic
/// (`unsafe_code = "forbid"`, zero `lgamma` rounding ambiguity, zero `alpha / 2` subnormal
/// underflow).
///
/// Guarantees `0.0 <= lo <= successes / trials <= hi <= 1.0` with conservative tail inequalities:
/// - for `successes > 0`, `P_{lo}[X >= successes] <= alpha / 2` (while `lo == 0.0` at `successes == 0`),
/// - for `successes < trials`, `P_{hi}[X <= successes] <= alpha / 2` (while `hi == 1.0` at `successes == trials`).
///
/// # Errors
///
/// Returns [`ScorecardError::BinomialDomain`] if `max_trials == 0`, `trials == 0`,
/// `trials > max_trials`, `successes > trials`, `alpha` is outside `(0.0, 1.0)`, `abs_tol` is
/// outside `(0.0, 1.0e-6]`, or `abs_tol` is tighter than the finest achievable `f64` bracket.
pub fn clopper_pearson_binomial_ci(
    successes: u32,
    trials: u32,
    alpha: f64,
    abs_tol: f64,
    max_trials: u32,
) -> Result<(f64, f64), ScorecardError> {
    if max_trials == 0 {
        return Err(ScorecardError::BinomialDomain {
            detail: String::from("max_trials must be >= 1"),
        });
    }
    if trials == 0 || trials > max_trials {
        return Err(ScorecardError::BinomialDomain {
            detail: format!("trials ({trials}) must lie in 1..={max_trials}"),
        });
    }
    if successes > trials {
        return Err(ScorecardError::BinomialDomain {
            detail: format!("successes ({successes}) cannot exceed trials ({trials})"),
        });
    }
    if !alpha.is_finite() || alpha <= 0.0 || alpha >= 1.0 {
        return Err(ScorecardError::BinomialDomain {
            detail: String::from("alpha must be finite and in (0.0, 1.0)"),
        });
    }
    if !abs_tol.is_finite() || abs_tol <= 0.0 || abs_tol > MAX_BINOMIAL_CI_ABS_TOL {
        return Err(ScorecardError::BinomialDomain {
            detail: format!("abs_tol must be finite and in (0.0, {MAX_BINOMIAL_CI_ABS_TOL}]"),
        });
    }

    let half_alpha = ExtFloat::half_of(alpha);
    let p_hat = f64::from(successes) / f64::from(trials);

    let lo = if successes == 0 {
        0.0
    } else {
        // First bisection: largest `cert_lo` where T_>=k^+(cert_lo) <= alpha/2 (cert_lo <= p*).
        let (cert_lo, _) = bisect_probability(0.0, 1.0, |mid| {
            binom_tail_bounds(successes, trials, mid, true)
                .1
                .cmp_exact(half_alpha)
                != Ordering::Greater
        })?;

        // Second bisection: smallest `cert_hi` where T_>=k^-(cert_hi) > alpha/2 (p* < cert_hi).
        let (_, cert_hi) = bisect_probability(cert_lo, 1.0, |mid| {
            binom_tail_bounds(successes, trials, mid, true)
                .0
                .cmp_exact(half_alpha)
                != Ordering::Greater
        })?;
        let certified_width = (cert_hi - cert_lo).next_up();
        if certified_width > abs_tol {
            return Err(ScorecardError::BinomialDomain {
                detail: format!(
                    "requested abs_tol ({abs_tol}) unachievable for certified lower endpoint enclosure [{cert_lo}, {cert_hi}] (width upper bound {certified_width})"
                ),
            });
        }
        cert_lo
    };

    let hi = if successes == trials {
        1.0
    } else {
        // First bisection: smallest `cert_hi` where T_<=k^+(cert_hi) <= alpha/2 (p* <= cert_hi).
        let (_, cert_hi) = bisect_probability(0.0, 1.0, |mid| {
            binom_tail_bounds(successes, trials, mid, false)
                .1
                .cmp_exact(half_alpha)
                == Ordering::Greater
        })?;

        // Second bisection: largest `cert_lo` where T_<=k^-(cert_lo) > alpha/2 (cert_lo < p*).
        let (cert_lo, _) = bisect_probability(0.0, cert_hi, |mid| {
            binom_tail_bounds(successes, trials, mid, false)
                .0
                .cmp_exact(half_alpha)
                == Ordering::Greater
        })?;
        let certified_width = (cert_hi - cert_lo).next_up();
        if certified_width > abs_tol {
            return Err(ScorecardError::BinomialDomain {
                detail: format!(
                    "requested abs_tol ({abs_tol}) unachievable for certified upper endpoint enclosure [{cert_lo}, {cert_hi}] (width upper bound {certified_width})"
                ),
            });
        }
        cert_hi
    };

    Ok((
        normalize_zero(lo.clamp(0.0, p_hat)),
        normalize_zero(hi.clamp(p_hat, 1.0)),
    ))
}

/// Explicit non-applicability marker preventing static/undated `v1.2.0` outputs from receiving
/// calendar RMSE, pinball, exceedance, or HAC/bootstrap standard errors (`CONCEPT.md` §4.2).
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum LegacyCalendarStatus {
    /// Static or undated legacy CSV grid; calendar metrics are undefined.
    NotApplicable {
        /// Human-readable reason explaining non-applicability.
        reason: &'static str,
    },
}

impl LegacyCalendarStatus {
    fn not_applicable() -> Self {
        Self::NotApplicable {
            reason: LEGACY_CALENDAR_NA_REASON,
        }
    }
}

/// Dependence-aware standard errors of the arithmetic mean across all four Table 3 losses.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct MeanLossStandardErrors {
    /// Standard error of mean squared point error (MSE, not nonlinear RMSE).
    pub squared_error: f64,
    /// Standard error of mean pinball loss at `q = 0.05`.
    pub pinball_05: f64,
    /// Standard error of mean pinball loss at `q = 0.50`.
    pub pinball_50: f64,
    /// Standard error of mean pinball loss at `q = 0.95`.
    pub pinball_95: f64,
}

/// Dependence-aware inference status for a scored series.
#[derive(Debug, Clone, PartialEq)]
pub enum CadenceInferenceReport {
    /// Unbroken observation cadence verified; HAC and stationary bootstrap SEs are populated.
    Verified {
        /// Verified cadence unit and inclusive bounds.
        cadence: CadenceKind,
        /// Number of verified active observation steps.
        step_count: usize,
        /// Newey–West Bartlett standard errors of mean losses.
        newey_west_se: MeanLossStandardErrors,
        /// Stationary circular block-bootstrap standard errors of mean losses.
        stationary_bootstrap_se: MeanLossStandardErrors,
    },
    /// At least one active slot was missing or invalid; gaps are never silently compressed.
    BrokenCadence {
        /// First cadence error reported by the cadence verifier.
        error: CadenceError,
        /// Total count of active slots missing an aligned observation.
        missing_active_slots: usize,
        /// Human-readable diagnostic detail.
        detail: String,
    },
    /// Irregular filing/disclosure intervals; HAC and block-bootstrap SEs are not applicable.
    IrregularDisclosureIntervals {
        /// Number of scored disclosure intervals.
        interval_count: usize,
        /// Human-readable diagnostic detail.
        detail: String,
    },
}

/// Paired forecast scores paired with cadence-verified dependence-aware inference.
#[derive(Debug, Clone, PartialEq)]
pub struct CalendarSeriesEvaluation {
    /// Number of paired observations passed to [`score_forecasts`].
    pub evaluated_pairs: usize,
    /// Point RMSE, mean pinball losses, and exceedance fractions.
    pub scores: ForecastScores,
    /// Cadence verification and mean-loss standard-error report.
    pub inference: CadenceInferenceReport,
}

/// Equal-tailed two-sided percentile confidence interval from the stationary circular block bootstrap.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct BootstrapConfidenceInterval {
    /// Lower endpoint (`alpha / 2` conservative quantile of bootstrap replicates).
    pub lower: f64,
    /// Upper endpoint (`1 - alpha / 2` conservative quantile of bootstrap replicates).
    pub upper: f64,
}

/// Stationary circular block-bootstrap percentile CIs for Table 3 forecast scores.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct ForecastBootstrapConfidenceIntervals {
    /// Bootstrap percentile CI for RMSE (in native RMSE units via `libm::sqrt` of replicate MSE).
    pub rmse: BootstrapConfidenceInterval,
    /// Bootstrap percentile CIs for mean pinball losses in `[0.05, 0.50, 0.95]` order.
    pub mean_pinball: [BootstrapConfidenceInterval; 3],
    /// Bootstrap percentile CIs for empirical exceedance fractions in `[0.05, 0.50, 0.95]` order.
    pub exceedance: [BootstrapConfidenceInterval; 3],
}

/// Stationary circular block-bootstrap percentile CIs for concentration RMSE and mean pinball losses.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct ConcentrationBootstrapConfidenceIntervals {
    /// Bootstrap percentile CI for RMSE (in native metric units via `libm::sqrt` of replicate MSE).
    pub rmse: BootstrapConfidenceInterval,
    /// Bootstrap percentile CIs for mean pinball losses in `[0.05, 0.50, 0.95]` order.
    pub mean_pinball: [BootstrapConfidenceInterval; 3],
}

/// Evaluation status for quarterly SEC XBRL disclosures unmapped to aggregated miner cohorts.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum QuarterlyCohortUnmappedDisclosureStatus {
    /// Zero eligible post-cutoff filings disclosed the measure.
    UnavailableInReleasedPrimaryDisclosures {
        /// Number of eligible post-cutoff filings inspected.
        eligible_filings_checked: usize,
    },
    /// At least one eligible post-cutoff filing disclosed the measure, unmapped to aggregated cohorts.
    DisclosedInQuarterlyFilingsUnmappedToAggregatedCohorts {
        /// Number of eligible post-cutoff filings inspected.
        eligible_filings_checked: usize,
        /// Number of eligible filings containing a non-null disclosed value.
        disclosed_filings_count: usize,
    },
}

/// Evaluation status for disclosed daily corporate BTC sales (Table 3 Row 8).
#[derive(Debug, Clone, PartialEq)]
pub enum DailyDisclosureEvaluation {
    /// At least one eligible non-null post-cutoff daily disclosure was aligned and scored.
    Scored {
        /// Number of paired daily observations scored.
        evaluated_pairs: usize,
        /// Point RMSE, mean pinball losses, and exceedance fractions.
        scores: ForecastScores,
    },
    /// Zero eligible non-null post-cutoff daily disclosures existed in the evaluation window.
    UnavailableInReleasedPrimaryDisclosures {
        /// Number of release-gated records inspected (`released_at_ms <= evaluation_as_of_ms`).
        eligible_records_checked: usize,
    },
}

/// Result of applying legacy concentration perturbations to an entity share distribution.
#[derive(Debug, Clone, PartialEq)]
pub enum ConcentrationPerturbationEvaluation {
    /// Every perturbed scenario achieved a strict named-entity majority coalition (`> 0.5`).
    Matched(MatchedConcentrationScenarios),
    /// At least one perturbed scenario lacked a strict named-entity majority (`sum <= 0.5`).
    UnrankableNoNamedMajority {
        /// First scenario label where no named-entity majority existed.
        scenario: String,
        /// Total normalized named-entity share in that scenario.
        named_total_share: f64,
    },
}

/// Explicit disclosure-availability wrapper preventing synthetic interpolation of missing fields.
#[derive(Debug, Clone, PartialEq)]
pub enum DisclosureScoringStatus<T> {
    /// Primary disclosures populated the measure and scoring succeeded.
    Scored(T),
    /// Zero eligible primary disclosures populated the measure.
    UnavailableInPrimaryDisclosures {
        /// Number of post-cutoff primary records inspected.
        checked_records: usize,
        /// Human-readable explanation.
        detail: String,
    },
}

/// Explicit price-bin lookup result at a BTC spot mark (zero bin interpolation).
#[derive(Debug, Clone, PartialEq)]
pub enum PriceBinAtMarkStatus<T> {
    /// Mark price mapped to a populated bin and evaluation succeeded.
    Evaluated(T),
    /// Mark price mapped to an unvisited bin; no neighboring bin was interpolated.
    UnpopulatedMarkBin {
        /// Zero-based bin index containing `mark_btc_usd`.
        bin_index: usize,
        /// Spot BTC mark price in USD.
        mark_btc_usd: f64,
    },
}

/// Table 3 Row 1: spot BTC price close forecast evaluation.
#[derive(Debug, Clone, PartialEq)]
pub struct Row1SpotBtcScore {
    /// Legacy `v1.2.0` calendar metric status (always not applicable).
    pub legacy_calendar_status: LegacyCalendarStatus,
    /// Daily `v2.0` spot BTC close forecast evaluation.
    pub v2_spot_btc_close_usd: CalendarSeriesEvaluation,
}

/// Table 3 Row 2: active network hashrate, daily difficulty, retarget difficulty, and operational `EH/s`.
#[derive(Debug, Clone, PartialEq)]
pub struct Row2HashrateAndDifficultyScore {
    /// Legacy `v1.2.0` calendar metric status (always not applicable).
    pub legacy_calendar_status: LegacyCalendarStatus,
    /// Daily closing active network hashrate (`EH/s`).
    pub v2_daily_active_hashrate_ehs: CalendarSeriesEvaluation,
    /// Daily closing consensus difficulty.
    pub v2_daily_difficulty_close: CalendarSeriesEvaluation,
    /// Completed post-cutoff epoch retarget difficulty evaluated on ordinal epoch steps.
    pub v2_epoch_retarget_difficulty: CalendarSeriesEvaluation,
    /// Listed-miner disclosed operational `EH/s` check across post-cutoff Table 3 filings.
    pub listed_miner_operational_ehs: QuarterlyCohortUnmappedDisclosureStatus,
}

/// Table 3 Row 3: completed post-cutoff epoch durations.
#[derive(Debug, Clone, PartialEq)]
pub struct Row3EpochDurationScore {
    /// Legacy `v1.2.0` calendar metric status (always not applicable).
    pub legacy_calendar_status: LegacyCalendarStatus,
    /// First post-cutoff epoch index aligned with `epoch_ordinal == 1`.
    pub first_post_cutoff_epoch_index: u32,
    /// Last completed post-cutoff epoch index included in scoring.
    pub last_completed_epoch_index: u32,
    /// Whether the evaluation cutoff truncated an open tail epoch.
    pub uncompleted_tail_epoch_censored: bool,
    /// Extra simulated completed epochs in `hindcast` beyond the evaluation cutoff.
    pub simulated_extra_epochs_beyond_cutoff: usize,
    /// Realized post-cutoff completed epochs inside the evaluation window that no simulated path reached.
    pub unreached_realized_epochs_within_cutoff: usize,
    /// Minimum path completion fraction across scored post-cutoff epochs.
    pub min_completion_fraction_across_scored_epochs: f64,
    /// Realized vs forecast epoch duration scores on ordinal epoch steps.
    pub v2_epoch_duration_seconds: CalendarSeriesEvaluation,
}

/// Table 3 Row 4: inscription fee share and clearing fee rate.
#[derive(Debug, Clone, PartialEq)]
pub struct Row4FeeAndFeerateScore {
    /// Legacy `v1.2.0` calendar metric status (always not applicable).
    pub legacy_calendar_status: LegacyCalendarStatus,
    /// Daily inscription fee share (`inscription_fee_btc / total_fee_btc`).
    pub v2_inscription_fee_share: CalendarSeriesEvaluation,
    /// Daily closing clearing fee rate (`sat/vB`).
    pub v2_clearing_fee_sat_per_vb: CalendarSeriesEvaluation,
}

/// Table 3 Row 5: open-session AI-pivot minus pure-play miner equity log-return spread.
#[derive(Debug, Clone, PartialEq)]
pub struct Row5AiEquitySpreadScore {
    /// Legacy `v1.2.0` calendar metric status (always not applicable).
    pub legacy_calendar_status: LegacyCalendarStatus,
    /// Pre-cutoff verified AI-pivot ticker cohort.
    pub ai_pivot_tickers: Vec<MinerTicker>,
    /// Pre-cutoff verified pure-play ticker cohort.
    pub pure_play_tickers: Vec<MinerTicker>,
    /// Active-session evaluation of the equal-weighted log-return spread.
    pub v2_equity_spread_log_return: CalendarSeriesEvaluation,
    /// Seeded stationary circular block-bootstrap percentile CIs over the active-session pairs.
    pub v2_equity_spread_bootstrap_ci: ForecastBootstrapConfidenceIntervals,
}

/// Table 3 Row 6: spot BTC ETF daily net redemption flows.
#[derive(Debug, Clone, PartialEq)]
pub struct Row6SpotEtfRedemptionScore {
    /// Legacy `v1.2.0` calendar metric status (always not applicable).
    pub legacy_calendar_status: LegacyCalendarStatus,
    /// Active-session evaluation against positive-part net redemptions `(-flow).max(0.0)`.
    pub v2_positive_part_redemption_btc: CalendarSeriesEvaluation,
    /// Active-session evaluation against signed net outflows `-flow`.
    pub v2_signed_net_outflow_btc: CalendarSeriesEvaluation,
}

/// Point-forecast contrast for uniform contiguous weekly CFTC futures open-interest changes.
#[derive(Debug, Clone, PartialEq)]
pub struct CftcIntervalTargetScore {
    /// Point RMSE in `BTC`.
    pub point_rmse_btc: f64,
    /// Mean signed difference (`forecast - realized`) in `BTC`.
    pub mean_signed_difference_btc: f64,
    /// Tie-aware Spearman rank agreement between forecast and realized interval values.
    pub spearman_rank_agreement: Option<f64>,
    /// Newey–West Bartlett SE of mean squared point error when intervals are uniform & contiguous.
    pub newey_west_mse_se: Option<f64>,
    /// Stationary bootstrap SE of mean squared point error when intervals are uniform & contiguous.
    pub stationary_bootstrap_mse_se: Option<f64>,
}

/// Table 3 Row 7 weekly CFTC open-interest interval unwind contrast.
#[derive(Debug, Clone, PartialEq)]
pub struct CftcIntervalUnwindContrast {
    /// Number of scored `(previous_report_date_utc, report_date_utc]` intervals.
    pub interval_count: usize,
    /// First included interval key.
    pub first_interval: Option<(String, String)>,
    /// Last included interval key.
    pub last_interval: Option<(String, String)>,
    /// Whether intervals were contiguous and shared a uniform calendar day span.
    pub uniform_contiguous_cadence: bool,
    /// Uniform span in UTC days when `uniform_contiguous_cadence` is `true`.
    pub uniform_span_days: Option<i64>,
    /// Contrast against positive-part net OI decline `(-report_change_btc).max(0.0)`.
    pub positive_part_unwind: CftcIntervalTargetScore,
    /// Contrast against signed net OI decline `-report_change_btc`.
    pub signed_net_outflow: CftcIntervalTargetScore,
}

/// Table 3 Row 7: CME annualized basis, daily unwind availability, and weekly CFTC contrast.
#[derive(Debug, Clone, PartialEq)]
pub struct Row7CmeBasisAndUnwindScore {
    /// Legacy `v1.2.0` calendar metric status (always not applicable).
    pub legacy_calendar_status: LegacyCalendarStatus,
    /// Total open CME settlement sessions in the evaluation window.
    pub open_cme_sessions: usize,
    /// Open CME sessions with `unarchived-expiry-roll` status.
    pub unarchived_expiry_roll_sessions: usize,
    /// Evaluation of CME annualized front-month basis (broken cadence when rolls are missing).
    pub v2_cme_annualized_basis_pct: CalendarSeriesEvaluation,
    /// Availability check for daily observed basis unwind disclosures.
    pub daily_basis_unwind_disclosure: DisclosureScoringStatus<usize>,
    /// Weekly CFTC Commitments of Traders open-interest unwind contrast.
    pub cftc_interval_unwind: CftcIntervalUnwindContrast,
}

/// Per-entity daily gross `mNAV` evaluation for Table 3 Row 8.
#[derive(Debug, Clone, PartialEq)]
pub struct TreasuryDailyMnavScore {
    /// Configured corporate treasury entity identifier.
    pub entity_id: String,
    /// Active-session evaluation of daily gross `mNAV`.
    pub gross_mnav: CalendarSeriesEvaluation,
}

/// Table 3 Row 8: corporate treasury daily gross `mNAV`, daily sales availability, and 8-K windows.
#[derive(Debug, Clone, PartialEq)]
pub struct Row8CorporateTreasuryScore {
    /// Legacy `v1.2.0` calendar metric status (always not applicable).
    pub legacy_calendar_status: LegacyCalendarStatus,
    /// Per-treasury active-session daily gross `mNAV` evaluations.
    pub daily_gross_mnav: Vec<TreasuryDailyMnavScore>,
    /// Availability and release-gated scoring status for disclosed daily BTC sales in Table 6.
    pub daily_btc_sales_disclosure: DailyDisclosureEvaluation,
    /// Released post-cutoff Form 8-K BTC sale window evaluations.
    pub form_8k_sale_windows: DisclosureScoringStatus<CalendarSeriesEvaluation>,
}

/// Common 3-way intersection comparison of `v1.2.0`, `v2.0`, and realized difficulty-ratio curves.
#[derive(Debug, Clone, PartialEq)]
pub struct ThreeWayBinnedCurveComparison {
    /// Ascending bin indices populated in all three curves (`v1.2.0`, `v2.0`, realized).
    pub joint_bin_indices: Vec<usize>,
    /// Equal-bin RMSE of `v1.2.0` vs realized on `joint_bin_indices`.
    pub legacy_equal_bin_rmse: f64,
    /// Equal-bin RMSE of `v2.0` vs realized on `joint_bin_indices`.
    pub v2_equal_bin_rmse: f64,
    /// Signed difference `v2_equal_bin_rmse - legacy_equal_bin_rmse`.
    pub equal_bin_rmse_diff_v2_minus_legacy: f64,
    /// Realized-count-weighted RMSE of `v1.2.0` vs realized on `joint_bin_indices`.
    pub legacy_realized_weighted_rmse: f64,
    /// Realized-count-weighted RMSE of `v2.0` vs realized on `joint_bin_indices`.
    pub v2_realized_weighted_rmse: f64,
    /// Signed difference `v2_realized_weighted_rmse - legacy_realized_weighted_rmse`.
    pub realized_weighted_rmse_diff_v2_minus_legacy: f64,
    /// Tie-aware Spearman rank agreement of `v1.2.0` vs realized on `joint_bin_indices`.
    pub legacy_spearman_rank_agreement: Option<f64>,
    /// Tie-aware Spearman rank agreement of `v2.0` vs realized on `joint_bin_indices`.
    pub v2_spearman_rank_agreement: Option<f64>,
}

/// Table 3 Row 9: price-binned difficulty ratio curve comparison.
#[derive(Debug, Clone, PartialEq)]
pub struct Row9BinnedDifficultyCurveScore {
    /// Count of post-cutoff realized `(price, d_t / d_0)` samples binned.
    pub realized_sample_count: usize,
    /// Ascending realized populated bin indices.
    pub realized_populated_bin_indices: Vec<usize>,
    /// Realized post-cutoff binned conditional curve.
    pub realized_curve: BinnedConditionalCurve,
    /// `v1.2.0` vs realized on their pairwise bin intersection.
    pub legacy_v1_vs_realized: MatchedBinnedCurveComparison,
    /// `v2.0` vs realized on their pairwise bin intersection.
    pub v2_hindcast_vs_realized: MatchedBinnedCurveComparison,
    /// Strict 3-way intersection comparison of `v1.2.0`, `v2.0`, and realized curves.
    pub three_way_comparison: ThreeWayBinnedCurveComparison,
}

/// Per-firm binned curve comparison between a `v2.0` cohort and its `v1.2.0` named miner.
#[derive(Debug, Clone, PartialEq)]
pub struct LegacyMinerCohortCurveContrast {
    /// Archived `v1.2.0` named miner.
    pub miner: LegacyNamedMiner,
    /// Scenario cohort index mapped to `miner`.
    pub cohort_index: usize,
    /// Scenario cohort identifier.
    pub cohort_id: String,
    /// `v2.0` permanent insolvency curve vs `v1.2.0` capitulation curve.
    pub permanent_insolvency_vs_legacy: MatchedBinnedCurveComparison,
    /// `v2.0` inactive hashrate fraction curve vs `v1.2.0` capitulation curve.
    pub inactive_hashrate_fraction_vs_legacy: MatchedBinnedCurveComparison,
}

/// Period-end cross-firm SEC XBRL contrast for Table 3 Row 10.
#[derive(Debug, Clone, PartialEq)]
pub struct Row10PeriodFilingEvaluation {
    /// Filing period end UTC date (`YYYY-MM-DD`).
    pub period_end_date_utc: String,
    /// Release-gated BTC spot mark on `period_end_date_utc`.
    pub mark_btc_usd: f64,
    /// Price-bin index classifying `mark_btc_usd`.
    pub mark_bin_index: usize,
    /// `v1.2.0` firm capitulation curve evaluated strictly at `mark_bin_index`.
    pub legacy_v1_at_mark: PriceBinAtMarkStatus<MatchedMinerFilingContrast>,
    /// `v2.0` permanent insolvency curve evaluated strictly at `mark_bin_index`.
    pub v2_insolvency_curve_at_mark: PriceBinAtMarkStatus<MatchedMinerFilingContrast>,
    /// `v2.0` inactive hashrate curve evaluated strictly at `mark_bin_index`.
    pub v2_inactive_curve_at_mark: PriceBinAtMarkStatus<MatchedMinerFilingContrast>,
    /// `v2.0` date-matched permanent insolvency fraction on `period_end_date_utc`.
    pub v2_date_matched_insolvency: MatchedMinerFilingContrast,
    /// `v2.0` date-matched inactive hashrate fraction on `period_end_date_utc`.
    pub v2_date_matched_inactive_fraction: MatchedMinerFilingContrast,
}

/// Table 3 Row 10: miner capitulation curve and SEC XBRL balance-sheet distress contrast.
#[derive(Debug, Clone, PartialEq)]
pub struct Row10MinerCapitulationScore {
    /// Pairwise binned curve comparisons for all six `v1.2.0` named miners.
    pub miner_curve_contrasts: Vec<LegacyMinerCohortCurveContrast>,
    /// Period-end cross-firm SEC XBRL filing evaluations.
    pub period_evaluations: Vec<Row10PeriodFilingEvaluation>,
}

/// Daily concentration metric trio evaluated over one UTC calendar window.
#[derive(Debug, Clone, PartialEq)]
pub struct ConcentrationWindowScores {
    /// Inclusive UTC start date.
    pub start_date_utc: String,
    /// Inclusive UTC end date.
    pub end_date_utc: String,
    /// Daily lower-bound beneficial-entity HHI evaluation.
    pub hhi_entity_lb: CalendarSeriesEvaluation,
    /// Stationary circular block-bootstrap CIs for `hhi_entity_lb` when cadence is unbroken.
    pub hhi_entity_lb_bootstrap_ci: Option<ConcentrationBootstrapConfidenceIntervals>,
    /// Daily upper-bound beneficial-entity HHI evaluation.
    pub hhi_entity_ub: CalendarSeriesEvaluation,
    /// Stationary circular block-bootstrap CIs for `hhi_entity_ub` when cadence is unbroken.
    pub hhi_entity_ub_bootstrap_ci: Option<ConcentrationBootstrapConfidenceIntervals>,
    /// Daily 51% entity Nakamoto coefficient evaluation.
    pub nakamoto_coefficient_51: CalendarSeriesEvaluation,
    /// Stationary circular block-bootstrap CIs for `nakamoto_coefficient_51` when cadence is unbroken.
    pub nakamoto_coefficient_51_bootstrap_ci: Option<ConcentrationBootstrapConfidenceIntervals>,
}

/// One post-cutoff `BIP-110` signaling window with exact Clopper–Pearson CI.
#[derive(Debug, Clone, PartialEq)]
pub struct Bip110WindowSignalingResult {
    /// Consensus epoch index of the signaling window.
    pub epoch_index: u32,
    /// Inclusive starting block height.
    pub start_height: u32,
    /// Inclusive ending block height.
    pub end_height: u32,
    /// UTC completion date (`YYYY-MM-DD`).
    pub completion_date_utc: String,
    /// Replayed deployment state governing the window.
    pub deployment_state: Bip110DeploymentState,
    /// Whether the mainnet chain remained valid under BIP-110 through this window.
    pub chain_valid_under_bip110: bool,
    /// Observed signaling block count inside the window.
    pub signaling_blocks: u32,
    /// Total blocks inside the window.
    pub period_blocks: u32,
    /// Observed signaling share `signaling_blocks / period_blocks`.
    pub signaling_share: f64,
    /// Outward-rounded lower bound of the exact `(1 - alpha)` Clopper–Pearson CI.
    pub clopper_pearson_lower: f64,
    /// Outward-rounded upper bound of the exact `(1 - alpha)` Clopper–Pearson CI.
    pub clopper_pearson_upper: f64,
    /// Always `None`: `v1.2.0` did not model BIP-110 signaling shares.
    pub legacy_v1_signaling_share: Option<f64>,
    /// Paired `v2.0` rolling window signaling share on `completion_date_utc`.
    pub v2_window_signaling_share: EnsembleSummary,
}

/// Table 3 Row 11: pool concentration, legacy perturbations, and BIP-110 signaling evaluation.
#[derive(Debug, Clone, PartialEq)]
pub struct Row11PoolConcentrationAndBip110Score {
    /// Legacy `v1.2.0` calendar metric status (always not applicable).
    pub legacy_calendar_status: LegacyCalendarStatus,
    /// Full evaluation-window daily concentration scores.
    pub full_window_daily: ConcentrationWindowScores,
    /// Focus-window daily concentration scores.
    pub focus_window_daily: ConcentrationWindowScores,
    /// Focus-window empirical entity shares perturbed across the 5 legacy scenarios.
    pub empirical_focus_perturbation_match: ConcentrationPerturbationEvaluation,
    /// Initial `v2.0` scenario entity shares perturbed across the 5 legacy scenarios.
    pub v2_initial_perturbation_match: ConcentrationPerturbationEvaluation,
    /// Post-cutoff BIP-110 signaling windows with exact Clopper–Pearson CIs.
    pub bip110_windows: Vec<Bip110WindowSignalingResult>,
    /// `v2.0` window signaling share forecast scores across post-cutoff completed windows.
    pub bip110_window_scores: ForecastScores,
    /// Stationary block-bootstrap SE of `v2.0` focus-window daily `window_signaling_share`.
    pub focus_window_v2_signaling_bootstrap_se: f64,
    /// Stationary circular block-bootstrap percentile CI on mean `v2.0` full-window daily `window_signaling_share`.
    pub full_window_v2_signaling_bootstrap_ci: BootstrapConfidenceInterval,
    /// Stationary circular block-bootstrap percentile CI on mean `v2.0` focus-window daily `window_signaling_share`.
    pub focus_window_v2_signaling_bootstrap_ci: BootstrapConfidenceInterval,
}

/// Table 3 Row 12: institutional exit cascade windows and Table 5 outflow contrasts.
#[derive(Debug, Clone, PartialEq)]
pub struct Row12ComplianceExitCascadeScore {
    /// Number of complete contiguous `exit_cascade_window_days` windows evaluated.
    pub complete_window_count: usize,
    /// Trailing evaluation days omitted after the last complete window.
    pub omitted_trailing_remainder_days: usize,
    /// Legacy `v1.2.0` matched against `v2.0` combined exit (`etf + basis_unwind`) BTC.
    pub v2_combined_exit_vs_legacy: MatchedInstitutionalExitCascade,
    /// Legacy `v1.2.0` matched against `v2.0` ETF redemption BTC.
    pub v2_etf_redemption_vs_legacy: MatchedInstitutionalExitCascade,
    /// Legacy `v1.2.0` matched against realized Table 5 positive-day net redemption sums.
    pub realized_positive_etf_vs_legacy: MatchedInstitutionalExitCascade,
    /// Legacy `v1.2.0` matched against realized Table 5 signed net outflow sums.
    pub realized_signed_etf_vs_legacy: MatchedInstitutionalExitCascade,
    /// Direct forecast score of `v2.0` window ETF redemptions vs realized positive-day outflows.
    pub v2_etf_vs_realized_positive_scores: ForecastScores,
    /// Monthly Spearman rank agreement (`v2.0` ETF vs realized positive-day outflows).
    pub v2_etf_vs_realized_positive_monthly_spearman: Option<f64>,
    /// Cumulative Spearman rank agreement (`v2.0` ETF vs realized positive-day outflows).
    pub v2_etf_vs_realized_positive_cumulative_spearman: Option<f64>,
    /// Direct forecast score of `v2.0` window combined exits vs realized positive-day outflows.
    pub v2_combined_vs_realized_positive_scores: ForecastScores,
    /// Monthly Spearman rank agreement (`v2.0` combined vs realized positive-day outflows).
    pub v2_combined_vs_realized_positive_monthly_spearman: Option<f64>,
    /// Cumulative Spearman rank agreement (`v2.0` combined vs realized positive-day outflows).
    pub v2_combined_vs_realized_positive_cumulative_spearman: Option<f64>,
}

/// Complete verified `M3.2` Table 3 empirical scorecard report covering Rows 1–12.
#[derive(Debug, Clone, PartialEq)]
pub struct Table3ScorecardReport {
    /// Scenario identifier.
    pub scenario_id: String,
    /// SHA-256 digest of raw scenario JSON bytes.
    pub config_sha256: String,
    /// Canonical SHA-256 digest of effective in-memory scenario parameters.
    pub effective_config_sha256: String,
    /// SHA-256 digest of effective `HindcastExecutionPolicy`.
    pub effective_policy_sha256: String,
    /// SHA-256 digest of effective `Table3ScorecardPolicy`.
    pub scorecard_policy_sha256: String,
    /// SHA-256 digest of the calibration dataset manifest.
    pub calibration_manifest_sha256: String,
    /// SHA-256 digest of the evaluation dataset manifest.
    pub evaluation_manifest_sha256: String,
    /// SHA-256 digest of the CFTC COT evaluation dataset manifest.
    pub cftc_cot_manifest_sha256: String,
    /// SHA-256 digest of the frozen `v1.2.0` provenance document.
    pub legacy_provenance_sha256: String,
    /// Evaluation release cutoff timestamp (`YYYY-MM-DDTHH:MM:SSZ`).
    pub evaluation_as_of_utc: String,
    /// Full `PSM-REQ-008` provenance metadata from the verified hindcast run.
    pub hindcast_provenance: RunProvenance,
    /// Full reconstructed conditioning schedule provenance metadata.
    pub conditioning_provenance: HindcastConditioningProvenance,
    /// Exact `powsec-core` crate version recorded at evaluation time.
    pub crate_version: String,
    /// Exact Rust compiler target triple recorded at evaluation time.
    pub target_triple: String,
    /// Two-sided significance level for equal-tailed bootstrap percentile CIs.
    pub bootstrap_ci_alpha: f64,
    /// Explicit upper bound on bootstrap `replications` enforced prior to allocation.
    pub max_bootstrap_replications: usize,
    /// Stationary block bootstrap configuration used for UTC daily series.
    pub bootstrap_daily: StationaryBootstrap,
    /// Stationary block bootstrap configuration used for active market-session series.
    pub bootstrap_sessions: StationaryBootstrap,
    /// Stationary block bootstrap configuration used for consecutive retarget epochs.
    pub bootstrap_epochs: StationaryBootstrap,
    /// Stationary block bootstrap configuration used for uniform contiguous CFTC weekly intervals.
    pub bootstrap_cftc_weeks: StationaryBootstrap,
    /// Newey–West Bartlett maximum lag used for contiguous UTC daily series.
    pub hac_max_lag_daily: usize,
    /// Newey–West Bartlett maximum lag used for active market-session series.
    pub hac_max_lag_sessions: usize,
    /// Newey–West Bartlett maximum lag used for consecutive retarget epochs.
    pub hac_max_lag_epochs: usize,
    /// Newey–West Bartlett maximum lag used for uniform contiguous CFTC weekly intervals.
    pub hac_max_lag_cftc_weeks: usize,
    /// Table 3 Row 1.
    pub row1_spot_btc: Row1SpotBtcScore,
    /// Table 3 Row 2.
    pub row2_hashrate_and_difficulty: Row2HashrateAndDifficultyScore,
    /// Table 3 Row 3.
    pub row3_epoch_duration: Row3EpochDurationScore,
    /// Table 3 Row 4.
    pub row4_fee_and_feerate: Row4FeeAndFeerateScore,
    /// Table 3 Row 5.
    pub row5_ai_equity_spread: Row5AiEquitySpreadScore,
    /// Table 3 Row 6.
    pub row6_spot_etf_redemption: Row6SpotEtfRedemptionScore,
    /// Table 3 Row 7.
    pub row7_cme_basis_and_unwind: Row7CmeBasisAndUnwindScore,
    /// Table 3 Row 8.
    pub row8_corporate_treasury: Row8CorporateTreasuryScore,
    /// Table 3 Row 9.
    pub row9_binned_difficulty_curve: Row9BinnedDifficultyCurveScore,
    /// Table 3 Row 10.
    pub row10_miner_capitulation: Row10MinerCapitulationScore,
    /// Table 3 Row 11.
    pub row11_pool_concentration_and_bip110: Row11PoolConcentrationAndBip110Score,
    /// Table 3 Row 12.
    pub row12_compliance_exit_cascade: Row12ComplianceExitCascadeScore,
    /// Domain-separated SHA-256 digest committing to all provenance digests and key row scores.
    pub scorecard_digest_sha256: String,
}

fn compute_mean_loss_se(
    pairs: &[ForecastPair],
    build_series: impl Fn(Vec<Option<f64>>) -> Result<VerifiedCadenceLosses, ScorecardError>,
    max_lag: usize,
    bootstrap: StationaryBootstrap,
    context: &str,
) -> Result<
    (
        MeanLossStandardErrors,
        MeanLossStandardErrors,
        CadenceKind,
        usize,
    ),
    ScorecardError,
> {
    let metrics = [
        MeanLossMetric::SquaredError,
        MeanLossMetric::Pinball05,
        MeanLossMetric::Pinball50,
        MeanLossMetric::Pinball95,
    ];
    let mut nw = [0.0_f64; 4];
    let mut sb = [0.0_f64; 4];
    let mut out_kind: Option<CadenceKind> = None;
    let mut out_steps = 0_usize;

    for (i, metric) in metrics.into_iter().enumerate() {
        let mut losses = Vec::with_capacity(pairs.len());
        for pair in pairs {
            let loss =
                evaluate_pair_loss(pair, metric).map_err(|source| ScorecardError::PairLoss {
                    context: String::from(context),
                    source,
                })?;
            losses.push(Some(loss));
        }
        let verified = build_series(losses)?;
        if out_kind.is_none() {
            out_kind = Some(verified.kind().clone());
            out_steps = verified.step_count();
        }
        nw[i] = newey_west_cadence_mean_se(&verified, max_lag).map_err(|source| {
            ScorecardError::Inference {
                context: String::from(context),
                source,
            }
        })?;
        sb[i] = stationary_bootstrap_cadence_mean_se(&verified, bootstrap).map_err(|source| {
            ScorecardError::Inference {
                context: String::from(context),
                source,
            }
        })?;
    }

    let kind = out_kind.ok_or_else(|| ScorecardError::InvalidPolicy {
        detail: format!("internal error: no cadence kind produced for {context}"),
    })?;
    Ok((
        MeanLossStandardErrors {
            squared_error: normalize_zero(nw[0]),
            pinball_05: normalize_zero(nw[1]),
            pinball_50: normalize_zero(nw[2]),
            pinball_95: normalize_zero(nw[3]),
        },
        MeanLossStandardErrors {
            squared_error: normalize_zero(sb[0]),
            pinball_05: normalize_zero(sb[1]),
            pinball_50: normalize_zero(sb[2]),
            pinball_95: normalize_zero(sb[3]),
        },
        kind,
        out_steps,
    ))
}

fn evaluate_daily_series(
    dates: &[&str],
    aligned: &[Option<ForecastPair>],
    max_lag: usize,
    bootstrap: StationaryBootstrap,
    context: &str,
) -> Result<CalendarSeriesEvaluation, ScorecardError> {
    let pairs: Vec<ForecastPair> = aligned.iter().filter_map(|p| *p).collect();
    let scores = score_forecasts(&pairs).map_err(|source| ScorecardError::Scoring {
        context: String::from(context),
        source,
    })?;

    let mut sq_slots = Vec::with_capacity(dates.len());
    let mut missing_active_slots = 0_usize;
    for (&date_utc, slot) in dates.iter().zip(aligned.iter()) {
        let loss = match slot {
            Some(pair) => Some(
                evaluate_pair_loss(pair, MeanLossMetric::SquaredError).map_err(|source| {
                    ScorecardError::PairLoss {
                        context: String::from(context),
                        source,
                    }
                })?,
            ),
            None => {
                missing_active_slots += 1;
                None
            }
        };
        sq_slots.push(UtcDailyGridSlot { date_utc, loss });
    }

    let inference = match verify_utc_daily_cadence(&sq_slots) {
        Err(error) => CadenceInferenceReport::BrokenCadence {
            error,
            missing_active_slots,
            detail: format!(
                "{context}: daily cadence broken ({missing_active_slots} missing slots)"
            ),
        },
        Ok(_) => {
            let (newey_west_se, stationary_bootstrap_se, cadence, step_count) =
                compute_mean_loss_se(
                    &pairs,
                    |losses| {
                        let slots: Vec<UtcDailyGridSlot<&str>> = dates
                            .iter()
                            .zip(losses)
                            .map(|(&date_utc, loss)| UtcDailyGridSlot { date_utc, loss })
                            .collect();
                        verify_utc_daily_cadence(&slots).map_err(|source| ScorecardError::Cadence {
                            context: String::from(context),
                            source,
                        })
                    },
                    max_lag,
                    bootstrap,
                    context,
                )?;
            CadenceInferenceReport::Verified {
                cadence,
                step_count,
                newey_west_se,
                stationary_bootstrap_se,
            }
        }
    };

    Ok(CalendarSeriesEvaluation {
        evaluated_pairs: pairs.len(),
        scores,
        inference,
    })
}

fn evaluate_session_series(
    dates: &[&str],
    open_flags: &[bool],
    aligned: &[Option<ForecastPair>],
    max_lag: usize,
    bootstrap: StationaryBootstrap,
    context: &str,
) -> Result<CalendarSeriesEvaluation, ScorecardError> {
    let pairs: Vec<ForecastPair> = aligned
        .iter()
        .zip(open_flags.iter())
        .filter_map(|(slot, &open)| if open { *slot } else { None })
        .collect();
    let scores = score_forecasts(&pairs).map_err(|source| ScorecardError::Scoring {
        context: String::from(context),
        source,
    })?;

    let mut sq_slots = Vec::with_capacity(dates.len());
    let mut missing_active_slots = 0_usize;
    for ((&date_utc, &session_open), slot) in
        dates.iter().zip(open_flags.iter()).zip(aligned.iter())
    {
        let loss = match slot {
            Some(pair) => Some(
                evaluate_pair_loss(pair, MeanLossMetric::SquaredError).map_err(|source| {
                    ScorecardError::PairLoss {
                        context: String::from(context),
                        source,
                    }
                })?,
            ),
            None => {
                if session_open {
                    missing_active_slots += 1;
                }
                None
            }
        };
        sq_slots.push(SessionCalendarSlot {
            date_utc,
            session_open,
            loss,
        });
    }

    let inference = match verify_active_session_cadence(&sq_slots) {
        Err(error) => CadenceInferenceReport::BrokenCadence {
            error,
            missing_active_slots,
            detail: format!(
                "{context}: active-session cadence broken ({missing_active_slots} missing active sessions)"
            ),
        },
        Ok(_) => {
            let (newey_west_se, stationary_bootstrap_se, cadence, step_count) =
                compute_mean_loss_se(
                    &pairs,
                    |active_losses| {
                        let mut iter = active_losses.into_iter();
                        let slots: Vec<SessionCalendarSlot<&str>> = dates
                            .iter()
                            .zip(open_flags.iter())
                            .map(|(&date_utc, &session_open)| SessionCalendarSlot {
                                date_utc,
                                session_open,
                                loss: if session_open {
                                    iter.next().flatten()
                                } else {
                                    None
                                },
                            })
                            .collect();
                        verify_active_session_cadence(&slots).map_err(|source| {
                            ScorecardError::Cadence {
                                context: String::from(context),
                                source,
                            }
                        })
                    },
                    max_lag,
                    bootstrap,
                    context,
                )?;
            CadenceInferenceReport::Verified {
                cadence,
                step_count,
                newey_west_se,
                stationary_bootstrap_se,
            }
        }
    };

    Ok(CalendarSeriesEvaluation {
        evaluated_pairs: pairs.len(),
        scores,
        inference,
    })
}

fn evaluate_ordinal_series(
    step_indices: &[u64],
    aligned: &[Option<ForecastPair>],
    max_lag: usize,
    bootstrap: StationaryBootstrap,
    context: &str,
) -> Result<CalendarSeriesEvaluation, ScorecardError> {
    let pairs: Vec<ForecastPair> = aligned.iter().filter_map(|p| *p).collect();
    let scores = score_forecasts(&pairs).map_err(|source| ScorecardError::Scoring {
        context: String::from(context),
        source,
    })?;

    let mut sq_slots = Vec::with_capacity(step_indices.len());
    let mut missing_active_slots = 0_usize;
    for (&step_index, slot) in step_indices.iter().zip(aligned.iter()) {
        let loss = match slot {
            Some(pair) => Some(
                evaluate_pair_loss(pair, MeanLossMetric::SquaredError).map_err(|source| {
                    ScorecardError::PairLoss {
                        context: String::from(context),
                        source,
                    }
                })?,
            ),
            None => {
                missing_active_slots += 1;
                None
            }
        };
        sq_slots.push(OrdinalStepSlot { step_index, loss });
    }

    let inference = match verify_ordinal_step_cadence(&sq_slots) {
        Err(error) => CadenceInferenceReport::BrokenCadence {
            error,
            missing_active_slots,
            detail: format!(
                "{context}: ordinal cadence broken ({missing_active_slots} missing steps)"
            ),
        },
        Ok(_) => {
            let (newey_west_se, stationary_bootstrap_se, cadence, step_count) =
                compute_mean_loss_se(
                    &pairs,
                    |losses| {
                        let slots: Vec<OrdinalStepSlot> = step_indices
                            .iter()
                            .zip(losses)
                            .map(|(&step_index, loss)| OrdinalStepSlot { step_index, loss })
                            .collect();
                        verify_ordinal_step_cadence(&slots).map_err(|source| {
                            ScorecardError::Cadence {
                                context: String::from(context),
                                source,
                            }
                        })
                    },
                    max_lag,
                    bootstrap,
                    context,
                )?;
            CadenceInferenceReport::Verified {
                cadence,
                step_count,
                newey_west_se,
                stationary_bootstrap_se,
            }
        }
    };

    Ok(CalendarSeriesEvaluation {
        evaluated_pairs: pairs.len(),
        scores,
        inference,
    })
}

fn check_pre_cutoff_ticker_cohorts(
    cal_filings: &[MinerFilingDisclosure],
    origin_cutoff_ms: i64,
    tickers: &[MinerTicker],
    expected_ai_pivot: bool,
) -> Result<(), ScorecardError> {
    for &ticker in tickers {
        let mut latest: Option<(&str, i64, &str, bool)> = None;
        for f in cal_filings {
            if f.ticker != ticker || f.released_at_ms > origin_cutoff_ms {
                continue;
            }
            let cand_key = (
                f.period.period_end_date_utc.as_str(),
                f.released_at_ms,
                f.accession_number.as_str(),
            );
            match latest {
                None => latest = Some((cand_key.0, cand_key.1, cand_key.2, f.is_ai_pivot_cohort)),
                Some(prev) => {
                    let prev_key = (prev.0, prev.1, prev.2);
                    if cand_key > prev_key {
                        latest = Some((cand_key.0, cand_key.1, cand_key.2, f.is_ai_pivot_cohort));
                    } else if cand_key == prev_key && f.is_ai_pivot_cohort != prev.3 {
                        return Err(ScorecardError::PreCutoffTickerCohortMismatch {
                            ticker,
                            detail: format!(
                                "conflicting is_ai_pivot_cohort flags within filing {}",
                                f.accession_number
                            ),
                        });
                    }
                }
            }
        }
        let Some((period_end, _rel_ms, accession, actual_flag)) = latest else {
            return Err(ScorecardError::PreCutoffTickerCohortMismatch {
                ticker,
                detail: String::from("no pre-cutoff Table 3 filing available"),
            });
        };
        if actual_flag != expected_ai_pivot {
            return Err(ScorecardError::PreCutoffTickerCohortMismatch {
                ticker,
                detail: format!(
                    "latest pre-cutoff filing {accession} (period {period_end}) has is_ai_pivot_cohort={actual_flag}, expected {expected_ai_pivot}"
                ),
            });
        }
    }
    Ok(())
}

fn bootstrap_sampler(
    seed: [u8; 32],
    context: &str,
) -> impl FnMut(usize) -> Result<usize, ScorecardError> + '_ {
    let mut rng = ChaCha20Rng::from_seed(seed);
    move |bound| {
        crate::inference::uniform_below(|| rng.next_u64(), bound).map_err(|source| {
            ScorecardError::Inference {
                context: context.into(),
                source,
            }
        })
    }
}

fn equal_tailed_percentile_ci(
    mut draws: Vec<f64>,
    alpha: f64,
    context: &str,
) -> Result<BootstrapConfidenceInterval, ScorecardError> {
    if draws.len() < 2 {
        return Err(ScorecardError::Inference {
            context: String::from(context),
            source: InferenceError::TooFewReplications,
        });
    }
    if !alpha.is_finite() || alpha <= 0.0 || alpha >= 1.0 {
        return Err(ScorecardError::InvalidPolicy {
            detail: format!("{context}: bootstrap_ci_alpha must be finite and in (0.0, 1.0)"),
        });
    }
    if (draws.len() as f64) * (alpha / 2.0) < 1.0 {
        return Err(ScorecardError::InvalidPolicy {
            detail: format!(
                "{context}: replications ({}) too small for alpha ({alpha})",
                draws.len()
            ),
        });
    }
    for (idx, v) in draws.iter().enumerate() {
        if !v.is_finite() {
            return Err(ScorecardError::Inference {
                context: String::from(context),
                source: InferenceError::NonFinite(idx),
            });
        }
    }
    draws.sort_unstable_by(f64::total_cmp);
    let n = draws.len();
    let max_idx = (n - 1) as f64;
    let p_lo = alpha / 2.0;
    let p_hi = 1.0 - p_lo;
    let lo_idx = (p_lo * max_idx).floor() as usize;
    let hi_idx = (p_hi * max_idx).ceil() as usize;
    let lower = normalize_zero(draws[lo_idx]);
    let upper = normalize_zero(draws[hi_idx]);
    Ok(BootstrapConfidenceInterval { lower, upper })
}

fn binary_power_scale(values: &[f64]) -> f64 {
    let mut largest = 0.0_f64;
    for &v in values {
        largest = largest.max(v.abs());
    }
    let exponent_mask = f64::INFINITY.to_bits();
    f64::from_bits((largest.to_bits() & exponent_mask).max(f64::MIN_POSITIVE.to_bits()))
}

fn try_reserve_scorecard_vec<T>(
    cap: usize,
    context: &str,
    label: &str,
) -> Result<Vec<T>, ScorecardError> {
    let mut v = Vec::new();
    v.try_reserve_exact(cap)
        .map_err(|err| ScorecardError::InvalidPolicy {
            detail: format!("{context}: allocation failed for {label} (capacity {cap}): {err}"),
        })?;
    Ok(v)
}

fn stationary_bootstrap_forecast_cis(
    pairs: &[ForecastPair],
    settings: StationaryBootstrap,
    alpha: f64,
    context: &str,
) -> Result<ForecastBootstrapConfidenceIntervals, ScorecardError> {
    if pairs.len() < 2 {
        return Err(ScorecardError::Inference {
            context: String::from(context),
            source: InferenceError::TooFewObservations,
        });
    }
    if settings.mean_block_length == 0 {
        return Err(ScorecardError::Inference {
            context: String::from(context),
            source: InferenceError::InvalidBlockLength,
        });
    }
    if settings.replications < 2 {
        return Err(ScorecardError::Inference {
            context: String::from(context),
            source: InferenceError::TooFewReplications,
        });
    }
    let reps = settings.replications;
    if core::alloc::Layout::array::<f64>(reps).is_err() {
        return Err(ScorecardError::InvalidPolicy {
            detail: format!("{context}: replications ({reps}) exceeds f64 buffer byte layout"),
        });
    }

    let n = pairs.len();
    let mut point_errors = try_reserve_scorecard_vec(n, context, "point_errors")?;
    let mut pb_losses = [
        try_reserve_scorecard_vec(n, context, "pb05_losses")?,
        try_reserve_scorecard_vec(n, context, "pb50_losses")?,
        try_reserve_scorecard_vec(n, context, "pb95_losses")?,
    ];
    let mut ex_flags = [
        try_reserve_scorecard_vec(n, context, "ex05_flags")?,
        try_reserve_scorecard_vec(n, context, "ex50_flags")?,
        try_reserve_scorecard_vec(n, context, "ex95_flags")?,
    ];

    for (idx, pair) in pairs.iter().enumerate() {
        if !pair.observed.is_finite() || !pair.point.is_finite() {
            return Err(ScorecardError::PairLoss {
                context: String::from(context),
                source: PairLossError::NonFinite,
            });
        }
        let point_error = pair.observed - pair.point;
        if !point_error.is_finite() {
            return Err(ScorecardError::Scoring {
                context: String::from(context),
                source: ScoringError::ResidualOverflow(idx),
            });
        }
        point_errors.push(point_error);
        for (k, metric) in [
            MeanLossMetric::Pinball05,
            MeanLossMetric::Pinball50,
            MeanLossMetric::Pinball95,
        ]
        .into_iter()
        .enumerate()
        {
            pb_losses[k].push(evaluate_pair_loss(pair, metric).map_err(|source| {
                ScorecardError::PairLoss {
                    context: String::from(context),
                    source,
                }
            })?);
            ex_flags[k].push(if pair.observed > pair.quantiles[k] {
                1.0
            } else {
                0.0
            });
        }
    }

    let pb_scales = [
        binary_power_scale(&pb_losses[0]),
        binary_power_scale(&pb_losses[1]),
        binary_power_scale(&pb_losses[2]),
    ];
    let mut pb_scaled: [Vec<f64>; 3] = [
        try_reserve_scorecard_vec(n, context, "pb05_scaled")?,
        try_reserve_scorecard_vec(n, context, "pb50_scaled")?,
        try_reserve_scorecard_vec(n, context, "pb95_scaled")?,
    ];
    for k in 0..3 {
        let scale = pb_scales[k];
        for &v in &pb_losses[k] {
            pb_scaled[k].push(v / scale);
        }
    }
    drop(pb_losses);

    let mut sample = bootstrap_sampler(settings.seed, context);
    let mut draw_indices = try_reserve_scorecard_vec(n, context, "draw_indices")?;
    let mut rmse_draws = try_reserve_scorecard_vec(reps, context, "rmse_draws")?;
    let mut pb_draws = [
        try_reserve_scorecard_vec(reps, context, "pb05_draws")?,
        try_reserve_scorecard_vec(reps, context, "pb50_draws")?,
        try_reserve_scorecard_vec(reps, context, "pb95_draws")?,
    ];
    let mut ex_draws = [
        try_reserve_scorecard_vec(reps, context, "ex05_draws")?,
        try_reserve_scorecard_vec(reps, context, "ex50_draws")?,
        try_reserve_scorecard_vec(reps, context, "ex95_draws")?,
    ];
    let n_f = n as f64;

    for _ in 0..reps {
        draw_indices.clear();
        let mut index = sample(n)?;
        draw_indices.push(index);
        let mut draw_max_abs = point_errors[index].abs();
        let mut pb_sum = [
            pb_scaled[0][index],
            pb_scaled[1][index],
            pb_scaled[2][index],
        ];
        let mut ex_sum = [ex_flags[0][index], ex_flags[1][index], ex_flags[2][index]];

        for _ in 1..n {
            index = if sample(settings.mean_block_length)? == 0 {
                sample(n)?
            } else {
                (index + 1) % n
            };
            draw_indices.push(index);
            draw_max_abs = draw_max_abs.max(point_errors[index].abs());
            for k in 0..3 {
                pb_sum[k] += pb_scaled[k][index];
                ex_sum[k] += ex_flags[k][index];
            }
        }

        // Per-draw max-abs residual rescaling matching scoring::score_forecasts exactly
        // (avoids pre-squaring underflow at 1e-200 and overflow at 1e200).
        let rmse_rep = if draw_max_abs == 0.0 {
            0.0
        } else {
            let mut normalized_squares = 0.0_f64;
            for &idx in &draw_indices {
                let r = point_errors[idx] / draw_max_abs;
                normalized_squares += r * r;
            }
            draw_max_abs * libm::sqrt(normalized_squares / n_f)
        };
        if !rmse_rep.is_finite() {
            return Err(ScorecardError::Inference {
                context: String::from(context),
                source: InferenceError::StandardErrorOverflow,
            });
        }
        rmse_draws.push(rmse_rep);
        for k in 0..3 {
            let pb_rep = (pb_sum[k] / n_f) * pb_scales[k];
            if !pb_rep.is_finite() {
                return Err(ScorecardError::Inference {
                    context: String::from(context),
                    source: InferenceError::StandardErrorOverflow,
                });
            }
            pb_draws[k].push(pb_rep);
            ex_draws[k].push(ex_sum[k] / n_f);
        }
    }

    let [pb0, pb1, pb2] = pb_draws;
    let [ex0, ex1, ex2] = ex_draws;
    let rmse = equal_tailed_percentile_ci(rmse_draws, alpha, context)?;
    let mean_pinball = [
        equal_tailed_percentile_ci(pb0, alpha, context)?,
        equal_tailed_percentile_ci(pb1, alpha, context)?,
        equal_tailed_percentile_ci(pb2, alpha, context)?,
    ];
    let exceedance = [
        equal_tailed_percentile_ci(ex0, alpha, context)?,
        equal_tailed_percentile_ci(ex1, alpha, context)?,
        equal_tailed_percentile_ci(ex2, alpha, context)?,
    ];
    Ok(ForecastBootstrapConfidenceIntervals {
        rmse,
        mean_pinball,
        exceedance,
    })
}

fn stationary_bootstrap_mean_ci(
    values: &[f64],
    settings: StationaryBootstrap,
    alpha: f64,
    context: &str,
) -> Result<BootstrapConfidenceInterval, ScorecardError> {
    if values.len() < 2 {
        return Err(ScorecardError::Inference {
            context: String::from(context),
            source: InferenceError::TooFewObservations,
        });
    }
    if settings.mean_block_length == 0 {
        return Err(ScorecardError::Inference {
            context: String::from(context),
            source: InferenceError::InvalidBlockLength,
        });
    }
    if settings.replications < 2 {
        return Err(ScorecardError::Inference {
            context: String::from(context),
            source: InferenceError::TooFewReplications,
        });
    }
    if core::alloc::Layout::array::<f64>(settings.replications).is_err() {
        return Err(ScorecardError::InvalidPolicy {
            detail: format!(
                "{context}: replications ({}) exceeds f64 buffer byte layout",
                settings.replications
            ),
        });
    }
    for (idx, v) in values.iter().enumerate() {
        if !v.is_finite() {
            return Err(ScorecardError::Inference {
                context: String::from(context),
                source: InferenceError::NonFinite(idx),
            });
        }
    }

    let n = values.len();
    let n_f = n as f64;
    let scale = binary_power_scale(values);
    let origin = values[0] / scale;
    let mut centered = try_reserve_scorecard_vec(n, context, "centered")?;
    for v in values {
        centered.push(v / scale - origin);
    }
    let centered_mean = centered.iter().sum::<f64>() / n_f;
    for v in &mut centered {
        *v -= centered_mean;
    }
    let sample_mean = (origin + centered_mean) * scale;

    let mut sample = bootstrap_sampler(settings.seed, context);
    let mut draws = try_reserve_scorecard_vec(settings.replications, context, "mean_draws")?;
    for _ in 0..settings.replications {
        let mut index = sample(n)?;
        let mut sum = centered[index];
        for _ in 1..n {
            index = if sample(settings.mean_block_length)? == 0 {
                sample(n)?
            } else {
                (index + 1) % n
            };
            sum += centered[index];
        }
        let draw = sample_mean + (sum / n_f) * scale;
        if !draw.is_finite() {
            return Err(ScorecardError::Inference {
                context: String::from(context),
                source: InferenceError::StandardErrorOverflow,
            });
        }
        draws.push(draw);
    }
    equal_tailed_percentile_ci(draws, alpha, context)
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum ShareInputKind {
    UnnormalizedCounts,
    AlreadyNormalizedEngineOutput,
}

enum PerturbationOutcome {
    Matched(ConcentrationScenarioCandidate),
    Unrankable { named_total_share: f64 },
}

fn compute_perturbed_distribution(
    named_shares: &BTreeMap<String, f64>,
    residual_share: f64,
    input_kind: ShareInputKind,
    scenario: &str,
    delta: f64,
) -> Result<PerturbationOutcome, ScorecardError> {
    if named_shares.is_empty() {
        return Err(ScorecardError::InvalidPolicy {
            detail: format!("no named entities available for perturbation scenario `{scenario}`"),
        });
    }
    if !residual_share.is_finite() || residual_share < 0.0 {
        return Err(ScorecardError::InvalidPolicy {
            detail: format!(
                "invalid residual_share ({residual_share}) for perturbation scenario `{scenario}`"
            ),
        });
    }
    if !delta.is_finite() {
        return Err(ScorecardError::ConcentrationPerturbationOutOfBounds {
            scenario: String::from(scenario),
            shifted_top_share: f64::NAN,
        });
    }
    for (k, &v) in named_shares {
        if !v.is_finite() || v < 0.0 {
            return Err(ScorecardError::InvalidPolicy {
                detail: format!(
                    "invalid named entity share ({v}) for `{k}` in scenario `{scenario}`"
                ),
            });
        }
    }
    let mass_before: f64 = named_shares.values().copied().sum::<f64>() + residual_share;
    if !mass_before.is_finite() || mass_before <= 0.0 {
        return Err(ScorecardError::InvalidPolicy {
            detail: format!(
                "entity share mass must be positive and finite for perturbation scenario `{scenario}`"
            ),
        });
    }
    // Preserve ascending BTreeMap entity-key order so HHI summation matches engine3.rs bit-for-bit.
    let mut norm_named: Vec<(&str, f64)> = Vec::with_capacity(named_shares.len());
    let normalize_input =
        matches!(input_kind, ShareInputKind::UnnormalizedCounts) && mass_before != 1.0;
    for (k, &v) in named_shares {
        let nv = if normalize_input { v / mass_before } else { v };
        norm_named.push((k.as_str(), nv));
    }
    let norm_residual = if normalize_input {
        residual_share / mass_before
    } else {
        residual_share
    };

    // Identify the highest-share named entity (lowest original key index on ties).
    let mut top_idx = 0_usize;
    for (idx, (_, share)) in norm_named.iter().enumerate().skip(1) {
        if share.total_cmp(&norm_named[top_idx].1).is_gt() {
            top_idx = idx;
        }
    }

    let (final_named, final_residual) = if delta == 0.0 {
        // Already-normalized engine outputs are not re-divided; counts were normalized once above.
        (norm_named, norm_residual)
    } else {
        let e_max = norm_named[top_idx].1;
        let shifted_top = e_max + delta;
        if !shifted_top.is_finite() || !(0.0..=1.0).contains(&shifted_top) {
            return Err(ScorecardError::ConcentrationPerturbationOutOfBounds {
                scenario: String::from(scenario),
                shifted_top_share: shifted_top,
            });
        }
        let other_total: f64 = norm_named
            .iter()
            .enumerate()
            .filter_map(|(idx, (_, v))| (idx != top_idx).then_some(*v))
            .sum::<f64>()
            + norm_residual;
        let rem_before = (1.0 - e_max).max(0.0);
        if other_total <= 0.0 || rem_before <= 0.0 {
            return Err(ScorecardError::ConcentrationPerturbationOutOfBounds {
                scenario: String::from(scenario),
                shifted_top_share: shifted_top,
            });
        }
        let rem_after = (1.0 - shifted_top).max(0.0);
        let scale = rem_after / rem_before;

        // Update and normalize once in original entity-key order.
        let mut perturbed_named: Vec<(&str, f64)> = Vec::with_capacity(norm_named.len());
        for (idx, (k, v)) in norm_named.into_iter().enumerate() {
            let new_share = if idx == top_idx {
                shifted_top
            } else {
                v * scale
            };
            perturbed_named.push((k, new_share));
        }
        let mut perturbed_residual = (norm_residual * scale).clamp(0.0, 1.0);

        let mass_after: f64 =
            perturbed_named.iter().map(|(_, s)| *s).sum::<f64>() + perturbed_residual;
        if mass_after != 1.0 {
            for (_, s) in &mut perturbed_named {
                *s /= mass_after;
            }
            perturbed_residual /= mass_after;
        }
        (perturbed_named, perturbed_residual)
    };

    // Sum HHI lower bound in original entity-key order, matching engine3::evaluate_entity_concentration.
    let hhi_lb: f64 = final_named.iter().map(|(_, s)| s * s).sum();
    let mut ranked = final_named;
    ranked.sort_by(|a, b| b.1.total_cmp(&a.1).then_with(|| a.0.cmp(b.0)));
    let new_max = ranked[0].1;
    let hhi_ub_disjoint = (hhi_lb + final_residual * final_residual).min(1.0);
    let hhi_ub = (hhi_ub_disjoint + 2.0 * new_max * final_residual).min(1.0);

    let mut cum = 0.0_f64;
    let mut nakamoto: Option<u32> = None;
    for (idx, (_, share)) in ranked.iter().enumerate() {
        cum += *share;
        if cum > STRICT_MAJORITY_SHARE_FLOOR {
            let count = u32::try_from(idx + 1).map_err(|_| ScorecardError::InvalidPolicy {
                detail: format!("coalition cardinality overflows u32 in scenario `{scenario}`"),
            })?;
            nakamoto = Some(count);
            break;
        }
    }
    let Some(nc) = nakamoto else {
        let named_total_share: f64 = ranked.into_iter().map(|(_, s)| s).sum();
        return Ok(PerturbationOutcome::Unrankable {
            named_total_share: normalize_zero(named_total_share),
        });
    };

    Ok(PerturbationOutcome::Matched(
        ConcentrationScenarioCandidate {
            scenario: String::from(scenario),
            nakamoto_coeff_51: f64::from(nc),
            hhi_entity_lower_bound: normalize_zero(hhi_lb.clamp(0.0, 1.0)),
            hhi_entity_upper_bound: normalize_zero(hhi_ub.clamp(hhi_lb, 1.0)),
            bip110_signaling_share: None,
        },
    ))
}

#[cfg(test)]
fn perturb_entity_distribution(
    named_shares: &BTreeMap<String, f64>,
    residual_share: f64,
    scenario: &str,
    delta: f64,
) -> Result<Option<ConcentrationScenarioCandidate>, ScorecardError> {
    perturb_entity_distribution_with_kind(
        named_shares,
        residual_share,
        ShareInputKind::UnnormalizedCounts,
        scenario,
        delta,
    )
}

#[cfg(test)]
fn perturb_entity_distribution_with_kind(
    named_shares: &BTreeMap<String, f64>,
    residual_share: f64,
    input_kind: ShareInputKind,
    scenario: &str,
    delta: f64,
) -> Result<Option<ConcentrationScenarioCandidate>, ScorecardError> {
    match compute_perturbed_distribution(named_shares, residual_share, input_kind, scenario, delta)?
    {
        PerturbationOutcome::Matched(c) => Ok(Some(c)),
        PerturbationOutcome::Unrankable { .. } => Ok(None),
    }
}

fn evaluate_perturbation_series(
    legacy_rows: &[crate::legacy_v1::LegacyHashrateConcentrationRow],
    named_shares: &BTreeMap<String, f64>,
    residual_share: f64,
    input_kind: ShareInputKind,
) -> Result<ConcentrationPerturbationEvaluation, ScorecardError> {
    let baseline_top_share = legacy_rows[0].top_entity_share;
    let mut cands = Vec::with_capacity(legacy_rows.len());
    for row in legacy_rows {
        let delta = row.top_entity_share - baseline_top_share;
        match compute_perturbed_distribution(
            named_shares,
            residual_share,
            input_kind,
            &row.scenario,
            delta,
        )? {
            PerturbationOutcome::Matched(cand) => cands.push(cand),
            PerturbationOutcome::Unrankable { named_total_share } => {
                return Ok(
                    ConcentrationPerturbationEvaluation::UnrankableNoNamedMajority {
                        scenario: row.scenario.clone(),
                        named_total_share,
                    },
                );
            }
        }
    }
    let matched = match_hashrate_concentration_scenarios(legacy_rows, &cands)
        .map_err(ScorecardError::LegacyMatching)?;
    Ok(ConcentrationPerturbationEvaluation::Matched(matched))
}

fn rescaled_rmse_and_msd(
    pairs: &[(f64, f64)],
    context: &str,
) -> Result<(f64, f64), ScorecardError> {
    if pairs.is_empty() {
        return Err(ScorecardError::InvalidPolicy {
            detail: format!("cannot compute RMSE on empty slice for {context}"),
        });
    }
    let mut max_abs = 0.0_f64;
    for &(forecast, realized) in pairs {
        let diff = forecast - realized;
        if !diff.is_finite() {
            return Err(ScorecardError::PairLoss {
                context: String::from(context),
                source: if forecast.is_finite() && realized.is_finite() {
                    PairLossError::ResidualOverflow
                } else {
                    PairLossError::NonFinite
                },
            });
        }
        max_abs = max_abs.max(diff.abs());
    }
    if max_abs == 0.0 {
        return Ok((0.0, 0.0));
    }
    let mut sum_scaled_diff = 0.0_f64;
    let mut sum_sq = 0.0_f64;
    for &(forecast, realized) in pairs {
        let s = (forecast - realized) / max_abs;
        sum_scaled_diff += s;
        sum_sq += s * s;
    }
    let n_f = pairs.len() as f64;
    let mean_signed = normalize_zero(max_abs * (sum_scaled_diff / n_f));
    let rmse = normalize_zero(max_abs * libm::sqrt(sum_sq / n_f));
    Ok((rmse, mean_signed))
}

fn weighted_rescaled_rmse(diffs: &[f64], weights: &[f64]) -> f64 {
    let mut max_abs = 0.0_f64;
    for &d in diffs {
        max_abs = max_abs.max(d.abs());
    }
    if max_abs == 0.0 {
        return 0.0;
    }
    let mut w_sum = 0.0_f64;
    let mut w_sq = 0.0_f64;
    for (&d, &w) in diffs.iter().zip(weights.iter()) {
        let s = d / max_abs;
        w_sum += w;
        w_sq += w * s * s;
    }
    normalize_zero(max_abs * libm::sqrt(w_sq / w_sum))
}

fn compute_three_way_comparison(
    legacy_curve: &BinnedConditionalCurve,
    v2_curve: &BinnedConditionalCurve,
    realized_curve: &BinnedConditionalCurve,
) -> Result<ThreeWayBinnedCurveComparison, ScorecardError> {
    let mut joint_bin_indices = Vec::new();
    let mut leg_diffs = Vec::new();
    let mut v2_diffs = Vec::new();
    let mut weights = Vec::new();
    let mut leg_pairs = Vec::new();
    let mut v2_pairs = Vec::new();

    for ((lb, vb), rb) in legacy_curve
        .bins
        .iter()
        .zip(v2_curve.bins.iter())
        .zip(realized_curve.bins.iter())
    {
        if let (Some(lm), Some(vm), Some(rm)) = (
            lb.conditional_mean,
            vb.conditional_mean,
            rb.conditional_mean,
        ) {
            joint_bin_indices.push(rb.bin_index);
            leg_diffs.push(lm - rm);
            v2_diffs.push(vm - rm);
            weights.push(rb.sample_count as f64);
            leg_pairs.push((lm, rm));
            v2_pairs.push((vm, rm));
        }
    }

    if joint_bin_indices.is_empty() {
        return Err(ScorecardError::LegacyMatching(
            LegacyMatchingError::NoMatchedPopulatedBins,
        ));
    }
    let unit_weights = vec![1.0_f64; joint_bin_indices.len()];
    let legacy_equal_bin_rmse = weighted_rescaled_rmse(&leg_diffs, &unit_weights);
    let v2_equal_bin_rmse = weighted_rescaled_rmse(&v2_diffs, &unit_weights);
    let legacy_realized_weighted_rmse = weighted_rescaled_rmse(&leg_diffs, &weights);
    let v2_realized_weighted_rmse = weighted_rescaled_rmse(&v2_diffs, &weights);
    let legacy_spearman_rank_agreement =
        spearman_rank_agreement(&leg_pairs).map_err(|source| ScorecardError::Rank {
            context: String::from("row9_three_way_legacy"),
            source,
        })?;
    let v2_spearman_rank_agreement =
        spearman_rank_agreement(&v2_pairs).map_err(|source| ScorecardError::Rank {
            context: String::from("row9_three_way_v2"),
            source,
        })?;

    Ok(ThreeWayBinnedCurveComparison {
        joint_bin_indices,
        legacy_equal_bin_rmse,
        v2_equal_bin_rmse,
        equal_bin_rmse_diff_v2_minus_legacy: normalize_zero(
            v2_equal_bin_rmse - legacy_equal_bin_rmse,
        ),
        legacy_realized_weighted_rmse,
        v2_realized_weighted_rmse,
        realized_weighted_rmse_diff_v2_minus_legacy: normalize_zero(
            v2_realized_weighted_rmse - legacy_realized_weighted_rmse,
        ),
        legacy_spearman_rank_agreement,
        v2_spearman_rank_agreement,
    })
}

fn evaluate_cftc_target(
    pairs: &[(f64, f64)],
    uniform_contiguous: bool,
    max_lag: usize,
    bootstrap: StationaryBootstrap,
    context: &str,
) -> Result<CftcIntervalTargetScore, ScorecardError> {
    let (point_rmse_btc, mean_signed_difference_btc) = rescaled_rmse_and_msd(pairs, context)?;
    let spearman = spearman_rank_agreement(pairs).map_err(|source| ScorecardError::Rank {
        context: String::from(context),
        source,
    })?;
    let (newey_west_mse_se, stationary_bootstrap_mse_se) = if uniform_contiguous {
        let mut slots = Vec::with_capacity(pairs.len());
        for (i, &(forecast, realized)) in pairs.iter().enumerate() {
            let d = forecast - realized;
            let d_sq = d * d;
            if !d_sq.is_finite() {
                return Err(ScorecardError::PairLoss {
                    context: String::from(context),
                    source: PairLossError::LossOverflow,
                });
            }
            slots.push(OrdinalStepSlot {
                step_index: i as u64,
                loss: Some(d_sq),
            });
        }
        let verified =
            verify_ordinal_step_cadence(&slots).map_err(|source| ScorecardError::Cadence {
                context: String::from(context),
                source,
            })?;
        let nw = newey_west_cadence_mean_se(&verified, max_lag).map_err(|source| {
            ScorecardError::Inference {
                context: String::from(context),
                source,
            }
        })?;
        let sb = stationary_bootstrap_cadence_mean_se(&verified, bootstrap).map_err(|source| {
            ScorecardError::Inference {
                context: String::from(context),
                source,
            }
        })?;
        (Some(normalize_zero(nw)), Some(normalize_zero(sb)))
    } else {
        (None, None)
    };
    Ok(CftcIntervalTargetScore {
        point_rmse_btc,
        mean_signed_difference_btc,
        spearman_rank_agreement: spearman,
        newey_west_mse_se,
        stationary_bootstrap_mse_se,
    })
}

struct EvaluationWindowBounds {
    origin_day: i64,
    end_day: i64,
    origin_cutoff_ms: i64,
    evaluation_as_of_ms: i64,
}

fn evaluate_cftc_interval_contrast(
    cftc_releases: &[CftcCotReportRelease],
    hindcast: &Regime2HindcastReport,
    day_index_by_civil_day: &BTreeMap<i64, usize>,
    bounds: EvaluationWindowBounds,
    policy: &Table3ScorecardPolicy,
) -> Result<CftcIntervalUnwindContrast, ScorecardError> {
    let EvaluationWindowBounds {
        origin_day,
        end_day,
        origin_cutoff_ms,
        evaluation_as_of_ms,
    } = bounds;
    let mut intervals: Vec<(&str, &str, i64, i64, f64)> = Vec::new();
    for rel in cftc_releases {
        let (Some(prev_date), Some(chg)) = (
            rel.previous_report_date_utc.as_deref(),
            rel.report_change_btc,
        ) else {
            continue;
        };
        if rel.released_at_ms <= origin_cutoff_ms || rel.released_at_ms > evaluation_as_of_ms {
            continue;
        }
        let prev_day =
            parse_utc_civil_day(prev_date).ok_or_else(|| ScorecardError::InvalidPolicy {
                detail: format!("invalid CFTC previous_report_date_utc `{prev_date}`"),
            })?;
        let report_day = parse_utc_civil_day(&rel.report_date_utc).ok_or_else(|| {
            ScorecardError::InvalidPolicy {
                detail: format!("invalid CFTC report_date_utc `{}`", rel.report_date_utc),
            }
        })?;
        // Half-open interval (prev_date, report_date] lies inside [origin_day + 1, end_day]
        // iff prev_day >= origin_day and report_day <= end_day.
        if prev_day >= origin_day && report_day <= end_day {
            intervals.push((
                prev_date,
                rel.report_date_utc.as_str(),
                prev_day,
                report_day,
                chg,
            ));
        }
    }

    if intervals.is_empty() {
        return Err(ScorecardError::MissingActiveObservation {
            context: String::from("row7_cftc_interval_unwind"),
            key: String::from("no released post-cutoff CFTC intervals inside evaluation window"),
        });
    }

    let mut pos_pairs = Vec::with_capacity(intervals.len());
    let mut signed_pairs = Vec::with_capacity(intervals.len());
    let mut uniform_contiguous = true;
    let first_span = intervals[0].3 - intervals[0].2;
    let mut prev_report_day: Option<i64> = None;

    for &(prev_date, report_date, prev_day, report_day, chg) in &intervals {
        let span = report_day - prev_day;
        if span <= 0 || span != first_span {
            uniform_contiguous = false;
        }
        if let Some(prev_end) = prev_report_day
            && prev_day != prev_end
        {
            uniform_contiguous = false;
        }
        prev_report_day = Some(report_day);

        let mut forecast_sum = 0.0_f64;
        for d in (prev_day + 1)..=report_day {
            let idx = *day_index_by_civil_day.get(&d).ok_or_else(|| {
                ScorecardError::MissingActiveObservation {
                    context: String::from("row7_cftc_interval_unwind"),
                    key: format!("civil day {d} in ({prev_date}, {report_date}]"),
                }
            })?;
            // Exact sum of daily point means by linearity of expectation; do NOT sum quantiles.
            let day =
                hindcast
                    .daily
                    .get(idx)
                    .ok_or_else(|| ScorecardError::TamperedProvenance {
                        detail: format!("CFTC civil day index {idx} out of bounds"),
                    })?;
            forecast_sum += day.basis_unwind_btc.point_mean;
        }
        pos_pairs.push((forecast_sum, (-chg).max(0.0)));
        signed_pairs.push((forecast_sum, -chg));
    }

    let positive_part_unwind = evaluate_cftc_target(
        &pos_pairs,
        uniform_contiguous,
        policy.hac_max_lag_cftc_weeks,
        policy.bootstrap_cftc_weeks,
        "row7_cftc_positive_part",
    )?;
    let signed_net_outflow = evaluate_cftc_target(
        &signed_pairs,
        uniform_contiguous,
        policy.hac_max_lag_cftc_weeks,
        policy.bootstrap_cftc_weeks,
        "row7_cftc_signed_outflow",
    )?;

    Ok(CftcIntervalUnwindContrast {
        interval_count: intervals.len(),
        first_interval: intervals
            .first()
            .map(|x| (String::from(x.0), String::from(x.1))),
        last_interval: intervals
            .last()
            .map(|x| (String::from(x.0), String::from(x.1))),
        uniform_contiguous_cadence: uniform_contiguous,
        uniform_span_days: uniform_contiguous.then_some(first_span),
        positive_part_unwind,
        signed_net_outflow,
    })
}

fn check_epoch_boundary(
    cal_epochs: &[ConsensusEpochRecord],
    eval_epochs: &[ConsensusEpochRecord],
    origin_cutoff_ms: i64,
    initial_intra_epoch_blocks: u32,
) -> Result<u32, ScorecardError> {
    let cal_last = cal_epochs
        .last()
        .ok_or_else(|| ScorecardError::EpochBoundaryMismatch {
            detail: String::from("calibration Table 1 has no epochs"),
        })?;
    let (first_post_idx, expected_intra) = if cal_last.is_complete_epoch {
        (cal_last.epoch_index + 1, 0)
    } else {
        (cal_last.epoch_index, cal_last.observed_blocks)
    };
    if expected_intra != initial_intra_epoch_blocks {
        return Err(ScorecardError::EpochBoundaryMismatch {
            detail: format!(
                "scenario initial_intra_epoch_blocks ({initial_intra_epoch_blocks}) != calibration Table 1 terminal epoch {} observed blocks ({expected_intra})",
                cal_last.epoch_index
            ),
        });
    }
    let first_eval_completed = eval_epochs
        .iter()
        .find(|e| {
            e.is_complete_epoch
                && parse_rfc3339_utc_ms(&e.as_of_utc).is_ok_and(|ms| ms > origin_cutoff_ms)
        })
        .ok_or_else(|| ScorecardError::EpochBoundaryMismatch {
            detail: String::from("no post-cutoff completed epoch found in evaluation Table 1"),
        })?;
    if first_eval_completed.epoch_index != first_post_idx {
        return Err(ScorecardError::EpochBoundaryMismatch {
            detail: format!(
                "first post-cutoff completed epoch in evaluation Table 1 is {}, expected {first_post_idx}",
                first_eval_completed.epoch_index
            ),
        });
    }
    Ok(first_post_idx)
}

fn hash_legacy_calendar_status(h: &mut Sha256Stream, status: &LegacyCalendarStatus) {
    match status {
        LegacyCalendarStatus::NotApplicable { reason } => {
            h.update(&[0]);
            hash_str(h, reason);
        }
    }
}

fn hash_scores_digest(h: &mut Sha256Stream, s: &ForecastScores) {
    hash_usize(h, s.count);
    hash_f64(h, s.rmse);
    for v in s.mean_pinball {
        hash_f64(h, v);
    }
    for v in s.exceedance {
        hash_f64(h, v);
    }
}

fn hash_cadence_kind_digest(h: &mut Sha256Stream, kind: &CadenceKind) {
    match kind {
        CadenceKind::UtcCalendarDay {
            start_date_utc,
            end_date_utc,
        } => {
            h.update(&[1]);
            hash_str(h, start_date_utc);
            hash_str(h, end_date_utc);
        }
        CadenceKind::ActiveMarketSession {
            start_date_utc,
            end_date_utc,
            calendar_days,
            inactive_days,
        } => {
            h.update(&[2]);
            hash_str(h, start_date_utc);
            hash_str(h, end_date_utc);
            hash_usize(h, *calendar_days);
            hash_usize(h, *inactive_days);
        }
        CadenceKind::OrdinalStep {
            start_step,
            end_step,
        } => {
            h.update(&[3]);
            h.update(&start_step.to_le_bytes());
            h.update(&end_step.to_le_bytes());
        }
    }
}

fn hash_cadence_error_digest(h: &mut Sha256Stream, err: CadenceError) {
    match err {
        CadenceError::TooFewObservations => h.update(&[0]),
        CadenceError::InvalidUtcDate { index } => {
            h.update(&[1]);
            hash_usize(h, index);
        }
        CadenceError::NonIncreasingUtcDate { index } => {
            h.update(&[2]);
            hash_usize(h, index);
        }
        CadenceError::CalendarDayGap {
            index,
            missing_days,
        } => {
            h.update(&[3]);
            hash_usize(h, index);
            h.update(&missing_days.to_le_bytes());
        }
        CadenceError::NonIncreasingStep { index } => {
            h.update(&[4]);
            hash_usize(h, index);
        }
        CadenceError::StepGap {
            index,
            missing_steps,
        } => {
            h.update(&[5]);
            hash_usize(h, index);
            h.update(&missing_steps.to_le_bytes());
        }
        CadenceError::UnexpectedClosedSessionObservation { index } => {
            h.update(&[6]);
            hash_usize(h, index);
        }
        CadenceError::MissingGridObservation { index } => {
            h.update(&[7]);
            hash_usize(h, index);
        }
        CadenceError::MissingActiveSessionObservation { index } => {
            h.update(&[8]);
            hash_usize(h, index);
        }
        CadenceError::NonFiniteLoss { index } => {
            h.update(&[9]);
            hash_usize(h, index);
        }
    }
}

fn hash_inference_digest(h: &mut Sha256Stream, inf: &CadenceInferenceReport) {
    match inf {
        CadenceInferenceReport::Verified {
            cadence,
            step_count,
            newey_west_se,
            stationary_bootstrap_se,
        } => {
            h.update(&[1]);
            hash_cadence_kind_digest(h, cadence);
            hash_usize(h, *step_count);
            hash_f64(h, newey_west_se.squared_error);
            hash_f64(h, newey_west_se.pinball_05);
            hash_f64(h, newey_west_se.pinball_50);
            hash_f64(h, newey_west_se.pinball_95);
            hash_f64(h, stationary_bootstrap_se.squared_error);
            hash_f64(h, stationary_bootstrap_se.pinball_05);
            hash_f64(h, stationary_bootstrap_se.pinball_50);
            hash_f64(h, stationary_bootstrap_se.pinball_95);
        }
        CadenceInferenceReport::BrokenCadence {
            error,
            missing_active_slots,
            detail,
        } => {
            h.update(&[2]);
            hash_cadence_error_digest(h, *error);
            hash_usize(h, *missing_active_slots);
            hash_str(h, detail);
        }
        CadenceInferenceReport::IrregularDisclosureIntervals {
            interval_count,
            detail,
        } => {
            h.update(&[3]);
            hash_usize(h, *interval_count);
            hash_str(h, detail);
        }
    }
}

fn hash_cal_eval_digest(h: &mut Sha256Stream, e: &CalendarSeriesEvaluation) {
    hash_usize(h, e.evaluated_pairs);
    hash_scores_digest(h, &e.scores);
    hash_inference_digest(h, &e.inference);
}

fn hash_bs_digest(h: &mut Sha256Stream, bs: StationaryBootstrap) {
    hash_usize(h, bs.mean_block_length);
    hash_usize(h, bs.replications);
    h.update(&bs.seed);
}

fn hash_ci_digest(h: &mut Sha256Stream, ci: BootstrapConfidenceInterval) {
    hash_f64(h, ci.lower);
    hash_f64(h, ci.upper);
}

fn hash_ensemble_digest(h: &mut Sha256Stream, e: EnsembleSummary) {
    hash_usize(h, e.sample_count);
    hash_f64(h, e.point_mean);
    for q in e.quantiles {
        hash_f64(h, q);
    }
}

fn hash_binned_curve_digest(h: &mut Sha256Stream, c: &BinnedConditionalCurve) {
    hash_usize(h, c.in_grid_count);
    hash_usize(h, c.below_grid_count);
    hash_usize(h, c.above_grid_count);
    hash_usize(h, c.bins.len());
    for b in &c.bins {
        hash_usize(h, b.bin_index);
        hash_f64(h, b.lower_usd);
        hash_f64(h, b.upper_usd);
        hash_bool(h, b.upper_inclusive);
        hash_usize(h, b.sample_count);
        hash_opt_f64(h, b.conditional_mean);
    }
}

fn hash_conc_ci_digest(
    h: &mut Sha256Stream,
    ci: &Option<ConcentrationBootstrapConfidenceIntervals>,
) {
    match ci {
        None => h.update(&[0]),
        Some(c) => {
            h.update(&[1]);
            hash_ci_digest(h, c.rmse);
            for p in c.mean_pinball {
                hash_ci_digest(h, p);
            }
        }
    }
}

fn hash_matched_curve_digest(h: &mut Sha256Stream, m: &MatchedBinnedCurveComparison) {
    hash_usize(h, m.matched_bin_count);
    hash_usize(h, m.skipped_candidate_only_bins);
    hash_usize(h, m.skipped_reference_only_bins);
    hash_usize(h, m.skipped_both_empty_bins);
    hash_f64(h, m.equal_bin_rmse);
    hash_f64(h, m.reference_weighted_rmse);
    hash_f64(h, m.mean_signed_difference);
    hash_f64(h, m.max_abs_difference);
    hash_opt_f64(h, m.spearman_rank_agreement);
    hash_usize(h, m.matched_bins.len());
    for b in &m.matched_bins {
        hash_usize(h, b.bin_index);
        hash_f64(h, b.lower_usd);
        hash_f64(h, b.upper_usd);
        hash_bool(h, b.upper_inclusive);
        hash_usize(h, b.candidate_count);
        hash_usize(h, b.reference_count);
        hash_f64(h, b.candidate_mean);
        hash_f64(h, b.reference_mean);
        hash_f64(h, b.signed_difference);
    }
}

fn hash_filing_contrast_digest(h: &mut Sha256Stream, c: &MatchedMinerFilingContrast) {
    hash_str(h, &c.period_end_date_utc);
    h.update(&c.evaluation_as_of_ms.to_le_bytes());
    hash_opt_f64(h, c.btc_mark_usd);
    hash_usize(h, c.rows.len());
    for row in &c.rows {
        hash_str(h, row.miner.as_str());
        hash_str(h, &row.period_end_date_utc);
        hash_str(h, &row.accession_number);
        h.update(&row.released_at_ms.to_le_bytes());
        hash_f64(h, row.model_capitulation_prob);
        hash_opt_f64(h, row.total_debt_usd);
        hash_opt_f64(h, row.cash_and_equivalents_usd);
        hash_opt_f64(h, row.btc_treasury);
        hash_opt_f64(h, row.net_debt_ex_btc_usd);
        hash_opt_f64(h, row.net_debt_after_btc_mark_usd);
        hash_opt_f64(h, row.gross_debt_to_cash_ratio);
        hash_opt_f64(h, row.active_hashrate_ehs);
        hash_bool(h, row.is_ai_pivot_cohort);
    }
    hash_usize(h, c.unmatched_miners.len());
    for miner in &c.unmatched_miners {
        hash_str(h, miner.as_str());
    }
    hash_opt_f64(h, c.spearman_vs_net_debt_ex_btc);
    hash_opt_f64(h, c.spearman_vs_net_debt_after_btc_mark);
    hash_opt_f64(h, c.spearman_vs_debt_to_cash_ratio);
    hash_usize(h, c.operational_ehs_disclosed_count);
    hash_opt_f64(h, c.operational_ehs_spearman);
}

fn hash_price_bin_status_digest(
    h: &mut Sha256Stream,
    s: &PriceBinAtMarkStatus<MatchedMinerFilingContrast>,
) {
    match s {
        PriceBinAtMarkStatus::Evaluated(c) => {
            h.update(&[1]);
            hash_filing_contrast_digest(h, c);
        }
        PriceBinAtMarkStatus::UnpopulatedMarkBin {
            bin_index,
            mark_btc_usd,
        } => {
            h.update(&[0]);
            hash_usize(h, *bin_index);
            hash_f64(h, *mark_btc_usd);
        }
    }
}

fn hash_perturbation_digest(h: &mut Sha256Stream, p: &ConcentrationPerturbationEvaluation) {
    match p {
        ConcentrationPerturbationEvaluation::Matched(m) => {
            h.update(&[1]);
            hash_usize(h, m.rows.len());
            for row in &m.rows {
                hash_str(h, &row.scenario);
                hash_f64(h, row.legacy_top_entity_share);
                hash_u32(h, row.legacy_nakamoto_coeff);
                hash_f64(h, row.legacy_hhi_unit);
                hash_f64(h, row.legacy_cr_score);
                hash_opt_f64(h, row.legacy_bip110_signaling_share);
                hash_f64(h, row.candidate_nakamoto_coeff_51);
                hash_f64(h, row.candidate_hhi_entity_lower_bound);
                hash_f64(h, row.candidate_hhi_entity_upper_bound);
                hash_opt_f64(h, row.candidate_bip110_signaling_share);
                hash_f64(h, row.hhi_lower_signed_difference);
                hash_f64(h, row.hhi_upper_signed_difference);
            }
            hash_opt_f64(h, m.nakamoto_coeff_spearman);
            hash_opt_f64(h, m.hhi_lower_bound_spearman);
            hash_opt_f64(h, m.hhi_upper_bound_spearman);
            hash_f64(h, m.hhi_lower_bound_rmse);
            hash_f64(h, m.hhi_upper_bound_rmse);
        }
        ConcentrationPerturbationEvaluation::UnrankableNoNamedMajority {
            scenario,
            named_total_share,
        } => {
            h.update(&[2]);
            hash_str(h, scenario);
            hash_f64(h, *named_total_share);
        }
    }
}

fn hash_exit_cascade_digest(h: &mut Sha256Stream, c: &MatchedInstitutionalExitCascade) {
    hash_usize(h, c.rows.len());
    for row in &c.rows {
        hash_u32(h, row.month);
        hash_f64(h, row.legacy_pollution_rate);
        hash_f64(h, row.legacy_btc_price_usd);
        hash_usize(h, row.legacy_exits_this_month.len());
        for ticker in &row.legacy_exits_this_month {
            hash_str(h, ticker);
        }
        hash_f64(h, row.legacy_btc_sold_this_month);
        hash_f64(h, row.legacy_cumulative_btc_sold);
        hash_usize(h, row.legacy_triggered_holder_count);
        hash_f64(h, row.legacy_remaining_institutional_btc);
        hash_f64(h, row.candidate_outflow_btc);
        hash_f64(h, row.candidate_cumulative_outflow_btc);
        hash_f64(h, row.monthly_signed_difference_btc);
        hash_f64(h, row.cumulative_signed_difference_btc);
    }
    hash_f64(h, c.opening_institutional_btc);
    hash_u32(h, c.terminal_month);
    hash_f64(h, c.terminal_legacy_cumulative_btc_sold);
    hash_usize(h, c.terminal_legacy_triggered_holder_count);
    hash_f64(h, c.terminal_candidate_cumulative_outflow_btc);
    hash_f64(h, c.terminal_cumulative_signed_difference_btc);
    hash_opt_f64(h, c.monthly_outflow_spearman);
    hash_opt_f64(h, c.cumulative_outflow_spearman);
}

fn hash_opt_str(h: &mut Sha256Stream, s: &Option<String>) {
    match s {
        None => h.update(&[0]),
        Some(v) => {
            h.update(&[1]);
            hash_str(h, v);
        }
    }
}

fn compute_report_digest(report: &Table3ScorecardReport) -> String {
    let mut h = Sha256Stream::new();
    h.update(SCORECARD_REPORT_DIGEST_DOMAIN);
    hash_str(&mut h, &report.scenario_id);
    hash_str(&mut h, &report.config_sha256);
    hash_str(&mut h, &report.effective_config_sha256);
    hash_str(&mut h, &report.effective_policy_sha256);
    hash_str(&mut h, &report.scorecard_policy_sha256);
    hash_str(&mut h, &report.calibration_manifest_sha256);
    hash_str(&mut h, &report.evaluation_manifest_sha256);
    hash_str(&mut h, &report.cftc_cot_manifest_sha256);
    hash_str(&mut h, &report.legacy_provenance_sha256);
    hash_str(&mut h, &report.evaluation_as_of_utc);

    let hp = &report.hindcast_provenance;
    hash_str(&mut h, &hp.scenario_id);
    hash_str(&mut h, &hp.config_sha256);
    hash_opt_str(&mut h, &hp.policy_sha256);
    hash_str(&mut h, &hp.schema_sha256);
    hash_str(&mut h, &hp.schema_version);
    hash_str(&mut h, &hp.dataset_manifest_path);
    hash_str(&mut h, &hp.dataset_manifest_sha256);
    hash_str(&mut h, &hp.seed_hex);
    hash_str(&mut h, &hp.crate_version);
    hash_str(&mut h, &hp.target_triple);

    let cp = &report.conditioning_provenance;
    hash_str(&mut h, &cp.origin_cutoff_utc);
    hash_str(&mut h, &cp.evaluation_manifest_path);
    hash_str(&mut h, &cp.evaluation_manifest_sha256);
    hash_str(&mut h, &cp.evaluation_table2_path);
    hash_str(&mut h, &cp.evaluation_table2_sha256);
    hash_str(&mut h, &cp.start_date_utc);
    hash_str(&mut h, &cp.end_date_utc);
    hash_usize(&mut h, cp.schedule_days);
    hash_usize(&mut h, cp.open_equity_sessions);
    hash_usize(&mut h, cp.closed_equity_days);
    hash_str(&mut h, &cp.schedule_sha256);

    hash_str(&mut h, &report.crate_version);
    hash_str(&mut h, &report.target_triple);
    hash_f64(&mut h, report.bootstrap_ci_alpha);
    hash_usize(&mut h, report.max_bootstrap_replications);
    hash_bs_digest(&mut h, report.bootstrap_daily);
    hash_bs_digest(&mut h, report.bootstrap_sessions);
    hash_bs_digest(&mut h, report.bootstrap_epochs);
    hash_bs_digest(&mut h, report.bootstrap_cftc_weeks);
    hash_usize(&mut h, report.hac_max_lag_daily);
    hash_usize(&mut h, report.hac_max_lag_sessions);
    hash_usize(&mut h, report.hac_max_lag_epochs);
    hash_usize(&mut h, report.hac_max_lag_cftc_weeks);

    hash_legacy_calendar_status(&mut h, &report.row1_spot_btc.legacy_calendar_status);
    hash_cal_eval_digest(&mut h, &report.row1_spot_btc.v2_spot_btc_close_usd);
    hash_legacy_calendar_status(
        &mut h,
        &report.row2_hashrate_and_difficulty.legacy_calendar_status,
    );
    hash_cal_eval_digest(
        &mut h,
        &report
            .row2_hashrate_and_difficulty
            .v2_daily_active_hashrate_ehs,
    );
    hash_cal_eval_digest(
        &mut h,
        &report
            .row2_hashrate_and_difficulty
            .v2_daily_difficulty_close,
    );
    hash_cal_eval_digest(
        &mut h,
        &report
            .row2_hashrate_and_difficulty
            .v2_epoch_retarget_difficulty,
    );
    match &report
        .row2_hashrate_and_difficulty
        .listed_miner_operational_ehs
    {
        QuarterlyCohortUnmappedDisclosureStatus::UnavailableInReleasedPrimaryDisclosures {
            eligible_filings_checked,
        } => {
            h.update(&[0]);
            hash_usize(&mut h, *eligible_filings_checked);
        }
        QuarterlyCohortUnmappedDisclosureStatus::DisclosedInQuarterlyFilingsUnmappedToAggregatedCohorts {
            eligible_filings_checked,
            disclosed_filings_count,
        } => {
            h.update(&[1]);
            hash_usize(&mut h, *eligible_filings_checked);
            hash_usize(&mut h, *disclosed_filings_count);
        }
    }

    hash_legacy_calendar_status(&mut h, &report.row3_epoch_duration.legacy_calendar_status);
    hash_u32(
        &mut h,
        report.row3_epoch_duration.first_post_cutoff_epoch_index,
    );
    hash_u32(
        &mut h,
        report.row3_epoch_duration.last_completed_epoch_index,
    );
    hash_bool(
        &mut h,
        report.row3_epoch_duration.uncompleted_tail_epoch_censored,
    );
    hash_usize(
        &mut h,
        report
            .row3_epoch_duration
            .simulated_extra_epochs_beyond_cutoff,
    );
    hash_usize(
        &mut h,
        report
            .row3_epoch_duration
            .unreached_realized_epochs_within_cutoff,
    );
    hash_f64(
        &mut h,
        report
            .row3_epoch_duration
            .min_completion_fraction_across_scored_epochs,
    );
    hash_cal_eval_digest(
        &mut h,
        &report.row3_epoch_duration.v2_epoch_duration_seconds,
    );
    hash_legacy_calendar_status(&mut h, &report.row4_fee_and_feerate.legacy_calendar_status);
    hash_cal_eval_digest(
        &mut h,
        &report.row4_fee_and_feerate.v2_inscription_fee_share,
    );
    hash_cal_eval_digest(
        &mut h,
        &report.row4_fee_and_feerate.v2_clearing_fee_sat_per_vb,
    );
    hash_legacy_calendar_status(&mut h, &report.row5_ai_equity_spread.legacy_calendar_status);
    hash_usize(&mut h, report.row5_ai_equity_spread.ai_pivot_tickers.len());
    for &t in &report.row5_ai_equity_spread.ai_pivot_tickers {
        hash_str(&mut h, t.as_str());
    }
    hash_usize(&mut h, report.row5_ai_equity_spread.pure_play_tickers.len());
    for &t in &report.row5_ai_equity_spread.pure_play_tickers {
        hash_str(&mut h, t.as_str());
    }
    hash_cal_eval_digest(
        &mut h,
        &report.row5_ai_equity_spread.v2_equity_spread_log_return,
    );
    let r5_ci = &report.row5_ai_equity_spread.v2_equity_spread_bootstrap_ci;
    hash_ci_digest(&mut h, r5_ci.rmse);
    for p in r5_ci.mean_pinball {
        hash_ci_digest(&mut h, p);
    }
    for e in r5_ci.exceedance {
        hash_ci_digest(&mut h, e);
    }

    hash_legacy_calendar_status(
        &mut h,
        &report.row6_spot_etf_redemption.legacy_calendar_status,
    );
    hash_cal_eval_digest(
        &mut h,
        &report
            .row6_spot_etf_redemption
            .v2_positive_part_redemption_btc,
    );
    hash_cal_eval_digest(
        &mut h,
        &report.row6_spot_etf_redemption.v2_signed_net_outflow_btc,
    );
    hash_legacy_calendar_status(
        &mut h,
        &report.row7_cme_basis_and_unwind.legacy_calendar_status,
    );
    hash_usize(&mut h, report.row7_cme_basis_and_unwind.open_cme_sessions);
    hash_usize(
        &mut h,
        report
            .row7_cme_basis_and_unwind
            .unarchived_expiry_roll_sessions,
    );
    hash_cal_eval_digest(
        &mut h,
        &report.row7_cme_basis_and_unwind.v2_cme_annualized_basis_pct,
    );
    match &report
        .row7_cme_basis_and_unwind
        .daily_basis_unwind_disclosure
    {
        DisclosureScoringStatus::UnavailableInPrimaryDisclosures {
            checked_records,
            detail,
        } => {
            h.update(&[0]);
            hash_usize(&mut h, *checked_records);
            hash_str(&mut h, detail);
        }
        DisclosureScoringStatus::Scored(v) => {
            h.update(&[1]);
            hash_usize(&mut h, *v);
        }
    }
    let cftc = &report.row7_cme_basis_and_unwind.cftc_interval_unwind;
    hash_usize(&mut h, cftc.interval_count);
    match &cftc.first_interval {
        None => h.update(&[0]),
        Some((a, b)) => {
            h.update(&[1]);
            hash_str(&mut h, a);
            hash_str(&mut h, b);
        }
    }
    match &cftc.last_interval {
        None => h.update(&[0]),
        Some((a, b)) => {
            h.update(&[1]);
            hash_str(&mut h, a);
            hash_str(&mut h, b);
        }
    }
    hash_bool(&mut h, cftc.uniform_contiguous_cadence);
    match cftc.uniform_span_days {
        None => h.update(&[0]),
        Some(d) => {
            h.update(&[1]);
            h.update(&d.to_le_bytes());
        }
    }
    hash_f64(&mut h, cftc.positive_part_unwind.point_rmse_btc);
    hash_f64(&mut h, cftc.positive_part_unwind.mean_signed_difference_btc);
    hash_opt_f64(&mut h, cftc.positive_part_unwind.spearman_rank_agreement);
    hash_opt_f64(&mut h, cftc.positive_part_unwind.newey_west_mse_se);
    hash_opt_f64(
        &mut h,
        cftc.positive_part_unwind.stationary_bootstrap_mse_se,
    );
    hash_f64(&mut h, cftc.signed_net_outflow.point_rmse_btc);
    hash_f64(&mut h, cftc.signed_net_outflow.mean_signed_difference_btc);
    hash_opt_f64(&mut h, cftc.signed_net_outflow.spearman_rank_agreement);
    hash_opt_f64(&mut h, cftc.signed_net_outflow.newey_west_mse_se);
    hash_opt_f64(&mut h, cftc.signed_net_outflow.stationary_bootstrap_mse_se);

    hash_legacy_calendar_status(
        &mut h,
        &report.row8_corporate_treasury.legacy_calendar_status,
    );
    hash_usize(
        &mut h,
        report.row8_corporate_treasury.daily_gross_mnav.len(),
    );
    for m in &report.row8_corporate_treasury.daily_gross_mnav {
        hash_str(&mut h, &m.entity_id);
        hash_cal_eval_digest(&mut h, &m.gross_mnav);
    }
    match &report.row8_corporate_treasury.daily_btc_sales_disclosure {
        DailyDisclosureEvaluation::UnavailableInReleasedPrimaryDisclosures {
            eligible_records_checked,
        } => {
            h.update(&[0]);
            hash_usize(&mut h, *eligible_records_checked);
        }
        DailyDisclosureEvaluation::Scored {
            evaluated_pairs,
            scores,
        } => {
            h.update(&[1]);
            hash_usize(&mut h, *evaluated_pairs);
            hash_scores_digest(&mut h, scores);
        }
    }
    match &report.row8_corporate_treasury.form_8k_sale_windows {
        DisclosureScoringStatus::Scored(eval) => {
            h.update(&[1]);
            hash_cal_eval_digest(&mut h, eval);
        }
        DisclosureScoringStatus::UnavailableInPrimaryDisclosures {
            checked_records,
            detail,
        } => {
            h.update(&[0]);
            hash_usize(&mut h, *checked_records);
            hash_str(&mut h, detail);
        }
    }

    let r9 = &report.row9_binned_difficulty_curve;
    hash_usize(&mut h, r9.realized_sample_count);
    hash_usize(&mut h, r9.realized_populated_bin_indices.len());
    for &idx in &r9.realized_populated_bin_indices {
        hash_usize(&mut h, idx);
    }
    hash_binned_curve_digest(&mut h, &r9.realized_curve);
    hash_matched_curve_digest(&mut h, &r9.legacy_v1_vs_realized);
    hash_matched_curve_digest(&mut h, &r9.v2_hindcast_vs_realized);
    let tw = &r9.three_way_comparison;
    hash_usize(&mut h, tw.joint_bin_indices.len());
    for &idx in &tw.joint_bin_indices {
        hash_usize(&mut h, idx);
    }
    hash_f64(&mut h, tw.legacy_equal_bin_rmse);
    hash_f64(&mut h, tw.v2_equal_bin_rmse);
    hash_f64(&mut h, tw.equal_bin_rmse_diff_v2_minus_legacy);
    hash_f64(&mut h, tw.legacy_realized_weighted_rmse);
    hash_f64(&mut h, tw.v2_realized_weighted_rmse);
    hash_f64(&mut h, tw.realized_weighted_rmse_diff_v2_minus_legacy);
    hash_opt_f64(&mut h, tw.legacy_spearman_rank_agreement);
    hash_opt_f64(&mut h, tw.v2_spearman_rank_agreement);

    hash_usize(
        &mut h,
        report.row10_miner_capitulation.miner_curve_contrasts.len(),
    );
    for mc in &report.row10_miner_capitulation.miner_curve_contrasts {
        hash_str(&mut h, mc.miner.as_str());
        hash_usize(&mut h, mc.cohort_index);
        hash_str(&mut h, &mc.cohort_id);
        hash_matched_curve_digest(&mut h, &mc.permanent_insolvency_vs_legacy);
        hash_matched_curve_digest(&mut h, &mc.inactive_hashrate_fraction_vs_legacy);
    }
    hash_usize(
        &mut h,
        report.row10_miner_capitulation.period_evaluations.len(),
    );
    for pe in &report.row10_miner_capitulation.period_evaluations {
        hash_str(&mut h, &pe.period_end_date_utc);
        hash_f64(&mut h, pe.mark_btc_usd);
        hash_usize(&mut h, pe.mark_bin_index);
        hash_price_bin_status_digest(&mut h, &pe.legacy_v1_at_mark);
        hash_price_bin_status_digest(&mut h, &pe.v2_insolvency_curve_at_mark);
        hash_price_bin_status_digest(&mut h, &pe.v2_inactive_curve_at_mark);
        hash_filing_contrast_digest(&mut h, &pe.v2_date_matched_insolvency);
        hash_filing_contrast_digest(&mut h, &pe.v2_date_matched_inactive_fraction);
    }

    let r11 = &report.row11_pool_concentration_and_bip110;
    hash_legacy_calendar_status(&mut h, &r11.legacy_calendar_status);
    for win in [&r11.full_window_daily, &r11.focus_window_daily] {
        hash_str(&mut h, &win.start_date_utc);
        hash_str(&mut h, &win.end_date_utc);
        hash_cal_eval_digest(&mut h, &win.hhi_entity_lb);
        hash_conc_ci_digest(&mut h, &win.hhi_entity_lb_bootstrap_ci);
        hash_cal_eval_digest(&mut h, &win.hhi_entity_ub);
        hash_conc_ci_digest(&mut h, &win.hhi_entity_ub_bootstrap_ci);
        hash_cal_eval_digest(&mut h, &win.nakamoto_coefficient_51);
        hash_conc_ci_digest(&mut h, &win.nakamoto_coefficient_51_bootstrap_ci);
    }
    hash_perturbation_digest(&mut h, &r11.empirical_focus_perturbation_match);
    hash_perturbation_digest(&mut h, &r11.v2_initial_perturbation_match);
    hash_usize(&mut h, r11.bip110_windows.len());
    for bw in &r11.bip110_windows {
        hash_u32(&mut h, bw.epoch_index);
        hash_u32(&mut h, bw.start_height);
        hash_u32(&mut h, bw.end_height);
        hash_str(&mut h, &bw.completion_date_utc);
        hash_str(&mut h, bw.deployment_state.as_dataset_str());
        hash_bool(&mut h, bw.chain_valid_under_bip110);
        hash_u32(&mut h, bw.signaling_blocks);
        hash_u32(&mut h, bw.period_blocks);
        hash_f64(&mut h, bw.signaling_share);
        hash_f64(&mut h, bw.clopper_pearson_lower);
        hash_f64(&mut h, bw.clopper_pearson_upper);
        hash_opt_f64(&mut h, bw.legacy_v1_signaling_share);
        hash_ensemble_digest(&mut h, bw.v2_window_signaling_share);
    }
    hash_scores_digest(&mut h, &r11.bip110_window_scores);
    hash_f64(&mut h, r11.focus_window_v2_signaling_bootstrap_se);
    hash_ci_digest(&mut h, r11.full_window_v2_signaling_bootstrap_ci);
    hash_ci_digest(&mut h, r11.focus_window_v2_signaling_bootstrap_ci);

    let r12 = &report.row12_compliance_exit_cascade;
    hash_usize(&mut h, r12.complete_window_count);
    hash_usize(&mut h, r12.omitted_trailing_remainder_days);
    hash_exit_cascade_digest(&mut h, &r12.v2_combined_exit_vs_legacy);
    hash_exit_cascade_digest(&mut h, &r12.v2_etf_redemption_vs_legacy);
    hash_exit_cascade_digest(&mut h, &r12.realized_positive_etf_vs_legacy);
    hash_exit_cascade_digest(&mut h, &r12.realized_signed_etf_vs_legacy);
    hash_scores_digest(&mut h, &r12.v2_etf_vs_realized_positive_scores);
    hash_opt_f64(&mut h, r12.v2_etf_vs_realized_positive_monthly_spearman);
    hash_opt_f64(&mut h, r12.v2_etf_vs_realized_positive_cumulative_spearman);
    hash_scores_digest(&mut h, &r12.v2_combined_vs_realized_positive_scores);
    hash_opt_f64(
        &mut h,
        r12.v2_combined_vs_realized_positive_monthly_spearman,
    );
    hash_opt_f64(
        &mut h,
        r12.v2_combined_vs_realized_positive_cumulative_spearman,
    );

    h.finalize_hex()
}

/// Recomputes the canonical domain-separated SHA-256 digest over all provenance fields and
/// Table 3 Row 1–12 outcomes in `report` for independent replay verification (`PSM-REQ-008`).
#[must_use]
pub fn canonical_report_digest(report: &Table3ScorecardReport) -> String {
    compute_report_digest(report)
}

fn check_baseline_difficulty(
    scenario_d0: f64,
    dataset_d0: f64,
    max_rel_tol: f64,
) -> Result<(), ScorecardError> {
    let rel_diff = (scenario_d0 - dataset_d0).abs() / dataset_d0;
    if !rel_diff.is_finite() || rel_diff > max_rel_tol {
        return Err(ScorecardError::BaselineDifficultyMismatch {
            scenario_initial_difficulty: scenario_d0,
            dataset_origin_difficulty: dataset_d0,
            rel_diff,
            max_rel_tol,
        });
    }
    Ok(())
}

fn verify_table6_entity_cik_bindings(
    repo_root: &Path,
    manifest_rel_path: &str,
    dp: &crate::dataset::DatasetVerificationPolicy,
    policy_ciks: &[(String, String)],
    label: &str,
) -> Result<(), ScorecardError> {
    let (source_path, table) = load_verified_empirical_table_value(
        repo_root,
        manifest_rel_path,
        dp,
        DatasetTableKind::CorporateTreasuriesMnav,
        "Table 6",
    )
    .map_err(ScorecardError::Dataset)?;
    let obj = table.as_object().map_err(|err| {
        ScorecardError::Dataset(DatasetError::SchemaStructure {
            context: format!("{label}:{source_path}"),
            detail: err.to_string(),
        })
    })?;
    let filings = obj
        .get("filings")
        .and_then(|v| v.as_array().ok())
        .ok_or_else(|| {
            ScorecardError::Dataset(DatasetError::SchemaStructure {
                context: format!("{label}:{source_path}"),
                detail: String::from("Table 6 missing filings array"),
            })
        })?;
    let mut cik_by_entity: BTreeMap<String, String> = BTreeMap::new();
    let mut entity_by_cik: BTreeMap<String, String> = BTreeMap::new();
    for (idx, filing) in filings.iter().enumerate() {
        let fobj = filing.as_object().map_err(|err| {
            ScorecardError::Dataset(DatasetError::SchemaStructure {
                context: format!("{label}:{source_path}:filings[{idx}]"),
                detail: err.to_string(),
            })
        })?;
        let entity_id = fobj
            .get("entity_id")
            .and_then(|v| v.as_str().ok())
            .ok_or_else(|| {
                ScorecardError::Dataset(DatasetError::SchemaStructure {
                    context: format!("{label}:{source_path}:filings[{idx}]"),
                    detail: String::from("filing missing entity_id string"),
                })
            })?;
        let cik = fobj
            .get("cik")
            .and_then(|v| v.as_str().ok())
            .ok_or_else(|| {
                ScorecardError::Dataset(DatasetError::SchemaStructure {
                    context: format!("{label}:{source_path}:filings[{idx}]"),
                    detail: String::from("filing missing cik string"),
                })
            })?;
        if let Some(prev) = cik_by_entity.get(entity_id) {
            if prev != cik {
                return Err(ScorecardError::TreasuryEntityCikMismatch {
                    entity_id: String::from(entity_id),
                    policy_cik: String::from(cik),
                    expected_cik: Some(prev.clone()),
                    detail: format!(
                        "{label} Table 6 filings disagree on CIK for `{entity_id}`: `{prev}` vs `{cik}`"
                    ),
                });
            }
        } else {
            cik_by_entity.insert(String::from(entity_id), String::from(cik));
        }
        if let Some(prev_ent) = entity_by_cik.get(cik) {
            if prev_ent != entity_id {
                return Err(ScorecardError::TreasuryEntityCikMismatch {
                    entity_id: String::from(entity_id),
                    policy_cik: String::from(cik),
                    expected_cik: None,
                    detail: format!(
                        "{label} Table 6 filings bind CIK `{cik}` to multiple entities: `{prev_ent}` and `{entity_id}`"
                    ),
                });
            }
        } else {
            entity_by_cik.insert(String::from(cik), String::from(entity_id));
        }
    }
    check_policy_ciks_against_table6_map(&cik_by_entity, policy_ciks, label)
}

fn check_policy_ciks_against_table6_map(
    table6_cik_by_entity: &BTreeMap<String, String>,
    policy_ciks: &[(String, String)],
    label: &str,
) -> Result<(), ScorecardError> {
    for (entity_id, policy_cik) in policy_ciks {
        let Some(expected_cik) = table6_cik_by_entity.get(entity_id) else {
            return Err(ScorecardError::TreasuryEntityCikMismatch {
                entity_id: entity_id.clone(),
                policy_cik: policy_cik.clone(),
                expected_cik: None,
                detail: format!(
                    "{label} Table 6 filings contain no record for entity `{entity_id}`"
                ),
            });
        };
        if expected_cik != policy_cik {
            return Err(ScorecardError::TreasuryEntityCikMismatch {
                entity_id: entity_id.clone(),
                policy_cik: policy_cik.clone(),
                expected_cik: Some(expected_cik.clone()),
                detail: format!(
                    "{label} Table 6 binds `{entity_id}` to CIK `{expected_cik}`, not policy CIK `{policy_cik}`"
                ),
            });
        }
    }
    Ok(())
}

fn check_full_ensemble_support(
    summary: &EnsembleSummary,
    paths_usize: usize,
    label: &str,
) -> Result<(), ScorecardError> {
    if summary.sample_count != paths_usize {
        return Err(ScorecardError::TamperedProvenance {
            detail: format!(
                "{label} sample_count ({}) != paths_executed ({paths_usize})",
                summary.sample_count
            ),
        });
    }
    Ok(())
}

fn check_conditional_ensemble_support(
    summary: Option<&EnsembleSummary>,
    paths_usize: usize,
    label: &str,
) -> Result<(), ScorecardError> {
    if let Some(s) = summary
        && (s.sample_count == 0 || s.sample_count > paths_usize)
    {
        return Err(ScorecardError::TamperedProvenance {
            detail: format!(
                "{label} conditional sample_count ({}) must lie in 1..={paths_usize}",
                s.sample_count
            ),
        });
    }
    Ok(())
}

fn check_curve_support(
    curve: &BinnedConditionalCurve,
    expected_total: usize,
    label: &str,
) -> Result<(), ScorecardError> {
    let bin_sum = curve
        .bins
        .iter()
        .try_fold(0_usize, |acc, b| acc.checked_add(b.sample_count))
        .ok_or_else(|| ScorecardError::TamperedProvenance {
            detail: format!("{label} bin sample_count sum overflow"),
        })?;
    if bin_sum != curve.in_grid_count {
        return Err(ScorecardError::TamperedProvenance {
            detail: format!(
                "{label} bin sample_count sum ({bin_sum}) != in_grid_count ({})",
                curve.in_grid_count
            ),
        });
    }
    let total = curve
        .in_grid_count
        .checked_add(curve.below_grid_count)
        .and_then(|v| v.checked_add(curve.above_grid_count))
        .ok_or_else(|| ScorecardError::TamperedProvenance {
            detail: format!("{label} total sample count overflow"),
        })?;
    if total != expected_total {
        return Err(ScorecardError::TamperedProvenance {
            detail: format!(
                "{label} total count ({total}) != paths_executed * daily.len() ({expected_total})"
            ),
        });
    }
    Ok(())
}

fn check_shared_curve_support(
    curve: &BinnedConditionalCurve,
    reference: &BinnedConditionalCurve,
    label: &str,
) -> Result<(), ScorecardError> {
    if curve.below_grid_count != reference.below_grid_count
        || curve.above_grid_count != reference.above_grid_count
        || curve.in_grid_count != reference.in_grid_count
        || curve.bins.len() != reference.bins.len()
    {
        return Err(ScorecardError::TamperedProvenance {
            detail: format!("{label} grid totals/len disagree with binned_difficulty_ratio"),
        });
    }
    for (idx, (b, rb)) in curve.bins.iter().zip(reference.bins.iter()).enumerate() {
        if b.bin_index != rb.bin_index
            || b.lower_usd.to_bits() != rb.lower_usd.to_bits()
            || b.upper_usd.to_bits() != rb.upper_usd.to_bits()
            || b.upper_inclusive != rb.upper_inclusive
            || b.sample_count != rb.sample_count
        {
            return Err(ScorecardError::TamperedProvenance {
                detail: format!(
                    "{label}.bins[{idx}] support disagrees with binned_difficulty_ratio"
                ),
            });
        }
    }
    Ok(())
}

fn preflight_hindcast_structure(
    verified_scenario: &VerifiedScenario,
    rebuilt_schedule: &VerifiedConditioningSchedule,
    hindcast: &Regime2HindcastReport,
) -> Result<(), ScorecardError> {
    let paths_usize = usize::try_from(hindcast.paths_executed).map_err(|_| {
        ScorecardError::TamperedProvenance {
            detail: format!(
                "paths_executed ({}) overflows usize",
                hindcast.paths_executed
            ),
        }
    })?;
    if paths_usize == 0 {
        return Err(ScorecardError::TamperedProvenance {
            detail: String::from("hindcast.paths_executed must be >= 1"),
        });
    }
    let slots = rebuilt_schedule.slots();
    if hindcast.daily.is_empty() || hindcast.daily.len() != slots.len() {
        return Err(ScorecardError::TamperedProvenance {
            detail: format!(
                "hindcast.daily length ({}) disagrees with verified schedule ({})",
                hindcast.daily.len(),
                slots.len()
            ),
        });
    }
    let expected_cohorts: Vec<&str> = verified_scenario
        .config
        .engine2_miners
        .cohorts
        .iter()
        .map(|c| c.cohort_id.as_str())
        .collect();
    let expected_entities: Vec<&str> = verified_scenario
        .config
        .engine5_liquidity_cascade
        .corporate_treasuries
        .iter()
        .map(|t| t.entity_id.as_str())
        .collect();

    for (idx, (day, slot)) in hindcast.daily.iter().zip(slots.iter()).enumerate() {
        if day.date_utc != slot.date_utc {
            return Err(ScorecardError::TamperedProvenance {
                detail: format!(
                    "hindcast.daily[{idx}] date `{}` != schedule date `{}`",
                    day.date_utc, slot.date_utc
                ),
            });
        }
        if day.ai_market_open != slot.ai_market_open {
            return Err(ScorecardError::TamperedProvenance {
                detail: format!(
                    "hindcast.daily[{idx}] ai_market_open ({}) != schedule ({})",
                    day.ai_market_open, slot.ai_market_open
                ),
            });
        }
        if day.open_session_equity_spread_log_return.is_some() != day.ai_market_open {
            return Err(ScorecardError::TamperedProvenance {
                detail: format!(
                    "hindcast.daily[{idx}] open_session_equity_spread_log_return presence disagrees with ai_market_open={}",
                    day.ai_market_open
                ),
            });
        }
        check_full_ensemble_support(
            &day.spot_btc_close_usd,
            paths_usize,
            "daily.spot_btc_close_usd",
        )?;
        check_full_ensemble_support(
            &day.active_hashrate_ehs,
            paths_usize,
            "daily.active_hashrate_ehs",
        )?;
        check_full_ensemble_support(&day.difficulty_close, paths_usize, "daily.difficulty_close")?;
        check_full_ensemble_support(&day.blocks_mined, paths_usize, "daily.blocks_mined")?;
        check_full_ensemble_support(&day.total_fee_btc, paths_usize, "daily.total_fee_btc")?;
        check_full_ensemble_support(
            &day.inscription_fee_btc,
            paths_usize,
            "daily.inscription_fee_btc",
        )?;
        check_conditional_ensemble_support(
            day.inscription_fee_share.as_ref(),
            paths_usize,
            "daily.inscription_fee_share",
        )?;
        check_full_ensemble_support(
            &day.clearing_fee_sat_per_vb,
            paths_usize,
            "daily.clearing_fee_sat_per_vb",
        )?;
        check_full_ensemble_support(&day.ai_equity_factor, paths_usize, "daily.ai_equity_factor")?;
        check_conditional_ensemble_support(
            day.open_session_equity_spread_log_return.as_ref(),
            paths_usize,
            "daily.open_session_equity_spread_log_return",
        )?;
        check_full_ensemble_support(
            &day.etf_redemption_btc,
            paths_usize,
            "daily.etf_redemption_btc",
        )?;
        check_full_ensemble_support(&day.etf_aum_btc, paths_usize, "daily.etf_aum_btc")?;
        check_full_ensemble_support(
            &day.futures_basis_annual_pct,
            paths_usize,
            "daily.futures_basis_annual_pct",
        )?;
        check_full_ensemble_support(&day.basis_unwind_btc, paths_usize, "daily.basis_unwind_btc")?;
        check_conditional_ensemble_support(
            day.governance.nakamoto_coefficient_51.as_ref(),
            paths_usize,
            "daily.governance.nakamoto_coefficient_51",
        )?;
        check_conditional_ensemble_support(
            day.governance.hhi_entity_lb.as_ref(),
            paths_usize,
            "daily.governance.hhi_entity_lb",
        )?;
        check_conditional_ensemble_support(
            day.governance.hhi_entity_ub_disjoint.as_ref(),
            paths_usize,
            "daily.governance.hhi_entity_ub_disjoint",
        )?;
        check_conditional_ensemble_support(
            day.governance.hhi_entity_ub.as_ref(),
            paths_usize,
            "daily.governance.hhi_entity_ub",
        )?;
        check_conditional_ensemble_support(
            day.governance.max_named_entity_share.as_ref(),
            paths_usize,
            "daily.governance.max_named_entity_share",
        )?;
        check_full_ensemble_support(
            &day.governance.window_signaling_share,
            paths_usize,
            "daily.governance.window_signaling_share",
        )?;

        if day.cohorts.len() != expected_cohorts.len() {
            return Err(ScorecardError::TamperedProvenance {
                detail: format!(
                    "hindcast.daily[{idx}] cohorts len ({}) != scenario ({})",
                    day.cohorts.len(),
                    expected_cohorts.len()
                ),
            });
        }
        for (c_idx, (c, &exp_id)) in day.cohorts.iter().zip(expected_cohorts.iter()).enumerate() {
            if c.cohort_id != exp_id {
                return Err(ScorecardError::TamperedProvenance {
                    detail: format!(
                        "hindcast.daily[{idx}].cohorts[{c_idx}] id `{}` != scenario `{exp_id}`",
                        c.cohort_id
                    ),
                });
            }
            check_full_ensemble_support(
                &c.active_hashrate_ehs,
                paths_usize,
                "daily.cohorts.active_hashrate_ehs",
            )?;
            check_full_ensemble_support(
                &c.equity_index,
                paths_usize,
                "daily.cohorts.equity_index",
            )?;
        }
        if day.corporate_treasuries.len() != expected_entities.len() {
            return Err(ScorecardError::TamperedProvenance {
                detail: format!(
                    "hindcast.daily[{idx}] corporate_treasuries len ({}) != scenario ({})",
                    day.corporate_treasuries.len(),
                    expected_entities.len()
                ),
            });
        }
        for (t_idx, (t, &exp_id)) in day
            .corporate_treasuries
            .iter()
            .zip(expected_entities.iter())
            .enumerate()
        {
            if t.entity_id != exp_id {
                return Err(ScorecardError::TamperedProvenance {
                    detail: format!(
                        "hindcast.daily[{idx}].corporate_treasuries[{t_idx}] id `{}` != scenario `{exp_id}`",
                        t.entity_id
                    ),
                });
            }
            check_full_ensemble_support(&t.btc_sold, paths_usize, "daily.corp.btc_sold")?;
            check_full_ensemble_support(&t.gross_mnav, paths_usize, "daily.corp.gross_mnav")?;
            check_full_ensemble_support(&t.net_ltv, paths_usize, "daily.corp.net_ltv")?;
            check_full_ensemble_support(&t.secured_ltv, paths_usize, "daily.corp.secured_ltv")?;
        }
    }

    for (idx, w) in hindcast.corporate_sale_windows.iter().enumerate() {
        check_full_ensemble_support(
            &w.btc_sold,
            paths_usize,
            &format!("corporate_sale_windows[{idx}].btc_sold"),
        )?;
    }

    for (idx, m) in hindcast.exit_cascade_months.iter().enumerate() {
        check_full_ensemble_support(
            &m.etf_redemption_btc,
            paths_usize,
            &format!("exit_cascade_months[{idx}].etf_redemption_btc"),
        )?;
        check_full_ensemble_support(
            &m.basis_unwind_btc,
            paths_usize,
            &format!("exit_cascade_months[{idx}].basis_unwind_btc"),
        )?;
        check_full_ensemble_support(
            &m.combined_exit_btc,
            paths_usize,
            &format!("exit_cascade_months[{idx}].combined_exit_btc"),
        )?;
    }

    let expected_curve_total = paths_usize
        .checked_mul(hindcast.daily.len())
        .ok_or_else(|| ScorecardError::TamperedProvenance {
            detail: String::from("paths_executed * daily.len() overflows usize"),
        })?;
    check_curve_support(
        &hindcast.binned_difficulty_ratio,
        expected_curve_total,
        "binned_difficulty_ratio",
    )?;

    if hindcast.binned_cohort_capitulation.len() != expected_cohorts.len() {
        return Err(ScorecardError::TamperedProvenance {
            detail: format!(
                "hindcast.binned_cohort_capitulation len ({}) != scenario ({})",
                hindcast.binned_cohort_capitulation.len(),
                expected_cohorts.len()
            ),
        });
    }
    for (c_idx, (bc, &exp_id)) in hindcast
        .binned_cohort_capitulation
        .iter()
        .zip(expected_cohorts.iter())
        .enumerate()
    {
        if bc.cohort_id != exp_id {
            return Err(ScorecardError::TamperedProvenance {
                detail: format!(
                    "hindcast.binned_cohort_capitulation[{c_idx}] id `{}` != scenario `{exp_id}`",
                    bc.cohort_id
                ),
            });
        }
        check_curve_support(
            &bc.permanent_insolvency_curve,
            expected_curve_total,
            &format!("binned_cohort_capitulation[{c_idx}].permanent_insolvency_curve"),
        )?;
        check_shared_curve_support(
            &bc.permanent_insolvency_curve,
            &hindcast.binned_difficulty_ratio,
            &format!("binned_cohort_capitulation[{c_idx}].permanent_insolvency_curve"),
        )?;
        check_curve_support(
            &bc.inactive_hashrate_fraction_curve,
            expected_curve_total,
            &format!("binned_cohort_capitulation[{c_idx}].inactive_hashrate_fraction_curve"),
        )?;
        check_shared_curve_support(
            &bc.inactive_hashrate_fraction_curve,
            &hindcast.binned_difficulty_ratio,
            &format!("binned_cohort_capitulation[{c_idx}].inactive_hashrate_fraction_curve"),
        )?;
    }

    check_completed_epochs_support(&hindcast.completed_epochs, paths_usize)
}

fn check_completed_epochs_support(
    completed_epochs: &[crate::hindcast::EpochHindcastSummary],
    paths_usize: usize,
) -> Result<(), ScorecardError> {
    let mut prev_count: Option<usize> = None;
    let paths_f64 = paths_usize as f64;
    for (idx, ep) in completed_epochs.iter().enumerate() {
        let expected_ordinal =
            u64::try_from(idx + 1).map_err(|_| ScorecardError::InvalidPolicy {
                detail: String::from("epoch ordinal overflow"),
            })?;
        if ep.epoch_ordinal != expected_ordinal {
            return Err(ScorecardError::TamperedProvenance {
                detail: format!(
                    "hindcast.completed_epochs[{idx}] epoch_ordinal ({}) != expected ({expected_ordinal})",
                    ep.epoch_ordinal
                ),
            });
        }
        let count = ep.realized_epoch_seconds.sample_count;
        if count == 0 || count > paths_usize {
            return Err(ScorecardError::TamperedProvenance {
                detail: format!(
                    "hindcast.completed_epochs[{idx}] realized_epoch_seconds.sample_count ({count}) must lie in 1..={paths_usize}"
                ),
            });
        }
        if ep.new_difficulty.sample_count != count {
            return Err(ScorecardError::TamperedProvenance {
                detail: format!(
                    "hindcast.completed_epochs[{idx}] new_difficulty.sample_count ({}) != realized_epoch_seconds.sample_count ({count})",
                    ep.new_difficulty.sample_count
                ),
            });
        }
        if let Some(prev) = prev_count
            && count > prev
        {
            return Err(ScorecardError::TamperedProvenance {
                detail: format!(
                    "hindcast.completed_epochs[{idx}] sample_count ({count}) exceeds prior ({prev})"
                ),
            });
        }
        let expected_fraction = (count as f64) / paths_f64;
        if ep.completion_fraction.to_bits() != expected_fraction.to_bits() {
            return Err(ScorecardError::TamperedProvenance {
                detail: format!(
                    "hindcast.completed_epochs[{idx}] completion_fraction ({}) != exact count/paths ({expected_fraction})",
                    ep.completion_fraction
                ),
            });
        }
        prev_count = Some(count);
    }
    Ok(())
}

fn verify_row12_windows(
    hindcast: &Regime2HindcastReport,
    window_days: usize,
) -> Result<(), ScorecardError> {
    if window_days == 0 {
        return Err(ScorecardError::InvalidPolicy {
            detail: String::from("exit_cascade_window_days must be >= 1"),
        });
    }
    let schedule_days = hindcast.daily.len();
    let expected_windows = schedule_days / window_days;
    let expected_rem = schedule_days % window_days;
    if hindcast.exit_cascade_months.len() != expected_windows {
        return Err(ScorecardError::TamperedProvenance {
            detail: format!(
                "Row 12 exit_cascade_months len ({}) != expected ({expected_windows})",
                hindcast.exit_cascade_months.len()
            ),
        });
    }
    if hindcast.exit_cascade_trailing_remainder_days != expected_rem {
        return Err(ScorecardError::TamperedProvenance {
            detail: format!(
                "Row 12 exit_cascade_trailing_remainder_days ({}) != expected ({expected_rem})",
                hindcast.exit_cascade_trailing_remainder_days
            ),
        });
    }
    for (idx, win) in hindcast.exit_cascade_months.iter().enumerate() {
        if win.month_index != idx {
            return Err(ScorecardError::TamperedProvenance {
                detail: format!(
                    "Row 12 window[{idx}] month_index ({}) != expected ({idx})",
                    win.month_index
                ),
            });
        }
        let start_idx =
            idx.checked_mul(window_days)
                .ok_or_else(|| ScorecardError::InvalidPolicy {
                    detail: String::from("Row 12 start index overflow"),
                })?;
        let end_idx = (idx + 1)
            .checked_mul(window_days)
            .and_then(|v| v.checked_sub(1))
            .ok_or_else(|| ScorecardError::InvalidPolicy {
                detail: String::from("Row 12 end index overflow"),
            })?;
        let start_day =
            hindcast
                .daily
                .get(start_idx)
                .ok_or_else(|| ScorecardError::TamperedProvenance {
                    detail: format!("Row 12 window[{idx}] start index {start_idx} out of bounds"),
                })?;
        let end_day =
            hindcast
                .daily
                .get(end_idx)
                .ok_or_else(|| ScorecardError::TamperedProvenance {
                    detail: format!("Row 12 window[{idx}] end index {end_idx} out of bounds"),
                })?;
        if win.start_date_utc != start_day.date_utc {
            return Err(ScorecardError::TamperedProvenance {
                detail: format!(
                    "Row 12 window[{idx}] start_date_utc `{}` != expected `{}`",
                    win.start_date_utc, start_day.date_utc
                ),
            });
        }
        if win.end_date_utc != end_day.date_utc {
            return Err(ScorecardError::TamperedProvenance {
                detail: format!(
                    "Row 12 window[{idx}] end_date_utc `{}` != expected `{}`",
                    win.end_date_utc, end_day.date_utc
                ),
            });
        }
    }
    Ok(())
}

// Disclosures, completed epochs and signaling windows use the same (origin, as-of] clock.
fn outside_release_window(released_ms: i64, origin_ms: i64, as_of_ms: i64) -> bool {
    released_ms <= origin_ms || released_ms > as_of_ms
}

fn evaluate_listed_miner_operational_ehs_status(
    filings: &[MinerFilingDisclosure],
    origin_day: i64,
    origin_cutoff_ms: i64,
    evaluation_as_of_ms: i64,
) -> Result<QuarterlyCohortUnmappedDisclosureStatus, ScorecardError> {
    let mut eligible_filings_checked = 0_usize;
    let mut disclosed_filings_count = 0_usize;
    for f in filings {
        if outside_release_window(f.released_at_ms, origin_cutoff_ms, evaluation_as_of_ms) {
            continue;
        }
        let period_end_day =
            parse_utc_civil_day(&f.period.period_end_date_utc).ok_or_else(|| {
                ScorecardError::InvalidPolicy {
                    detail: format!(
                        "invalid miner filing period_end_date_utc `{}`",
                        f.period.period_end_date_utc
                    ),
                }
            })?;
        if period_end_day <= origin_day {
            continue;
        }
        eligible_filings_checked += 1;
        if f.released_observation(MinerFilingMeasure::ActiveHashrateEhs)
            .value
            .is_some()
        {
            disclosed_filings_count += 1;
        }
    }
    if disclosed_filings_count == 0 {
        Ok(
            QuarterlyCohortUnmappedDisclosureStatus::UnavailableInReleasedPrimaryDisclosures {
                eligible_filings_checked,
            },
        )
    } else {
        Ok(
            QuarterlyCohortUnmappedDisclosureStatus::DisclosedInQuarterlyFilingsUnmappedToAggregatedCohorts {
                eligible_filings_checked,
                disclosed_filings_count,
            },
        )
    }
}

fn evaluate_daily_btc_sales_disclosures(
    records: &[CorporateTreasuryDailyMnavRecord],
    daily_forecasts: &[KeyedForecast<(String, String)>],
    evaluation_as_of_ms: i64,
    valid_keys: &BTreeSet<(String, String)>,
) -> Result<DailyDisclosureEvaluation, ScorecardError> {
    let mut sales_obs = Vec::new();
    let mut eligible_records_checked = 0_usize;
    for rec in records {
        let obs = rec.released_daily_btc_sales_observation();
        let key_tuple = (obs.key.entity_id.clone(), obs.key.date_utc.clone());
        if !valid_keys.contains(&key_tuple) {
            continue;
        }
        if obs.released_at_ms <= evaluation_as_of_ms {
            eligible_records_checked += 1;
        }
        sales_obs.push(ReleasedObservation {
            key: key_tuple,
            released_at_ms: obs.released_at_ms,
            value: obs.value,
        });
    }
    let aligned = align_released_observations(daily_forecasts, &sales_obs, evaluation_as_of_ms)
        .map_err(|source| ScorecardError::Alignment {
            context: String::from("row8_daily_btc_sales"),
            source,
        })?;
    let pairs: Vec<ForecastPair> = aligned.into_iter().flatten().collect();
    if pairs.is_empty() {
        Ok(
            DailyDisclosureEvaluation::UnavailableInReleasedPrimaryDisclosures {
                eligible_records_checked,
            },
        )
    } else {
        let scores = score_forecasts(&pairs).map_err(|source| ScorecardError::Scoring {
            context: String::from("row8_daily_btc_sales"),
            source,
        })?;
        Ok(DailyDisclosureEvaluation::Scored {
            evaluated_pairs: pairs.len(),
            scores,
        })
    }
}

fn evaluate_form_8k_sale_windows(
    sale_forecasts_slice: &[WindowCorporateSaleSummary],
    eval_t6_sales: &[TreasurySaleDisclosure],
    entity_by_cik: &BTreeMap<&str, &str>,
    start_day: i64,
    end_day: i64,
    origin_cutoff_ms: i64,
    evaluation_as_of_ms: i64,
) -> Result<DisclosureScoringStatus<CalendarSeriesEvaluation>, ScorecardError> {
    let mut sale_forecast_map: BTreeMap<(&str, &str, &str), &WindowCorporateSaleSummary> =
        BTreeMap::new();
    let mut keyed_forecasts: Vec<KeyedForecast<(String, String, String)>> =
        Vec::with_capacity(sale_forecasts_slice.len());
    for (idx, w) in sale_forecasts_slice.iter().enumerate() {
        let key = (
            w.entity_id.as_str(),
            w.start_date_utc.as_str(),
            w.end_date_utc.as_str(),
        );
        if sale_forecast_map.insert(key, w).is_some() {
            return Err(ScorecardError::Alignment {
                context: String::from("row8_form_8k_sale_windows"),
                source: AlignmentError::DuplicateForecast(idx),
            });
        }
        keyed_forecasts.push(KeyedForecast {
            key: (
                w.entity_id.clone(),
                w.start_date_utc.clone(),
                w.end_date_utc.clone(),
            ),
            point: w.btc_sold.point_mean,
            quantiles: w.btc_sold.quantiles,
        });
    }

    let mut covered_obs: Vec<ReleasedObservation<(String, String, String)>> = Vec::new();
    for w in eval_t6_sales {
        if outside_release_window(
            w.observation.released_at_ms,
            origin_cutoff_ms,
            evaluation_as_of_ms,
        ) {
            continue;
        }
        let Some(&entity_id) = entity_by_cik.get(w.observation.key.issuer_cik.as_str()) else {
            continue;
        };
        let ws = parse_utc_civil_day(&w.observation.key.start_date_utc).ok_or_else(|| {
            ScorecardError::InvalidPolicy {
                detail: format!(
                    "invalid 8-K sale window start_date_utc `{}`",
                    w.observation.key.start_date_utc
                ),
            }
        })?;
        let we = parse_utc_civil_day(&w.observation.key.end_date_utc).ok_or_else(|| {
            ScorecardError::InvalidPolicy {
                detail: format!(
                    "invalid 8-K sale window end_date_utc `{}`",
                    w.observation.key.end_date_utc
                ),
            }
        })?;
        if ws >= start_day && we <= end_day {
            let key_ref = (
                entity_id,
                w.observation.key.start_date_utc.as_str(),
                w.observation.key.end_date_utc.as_str(),
            );
            if !sale_forecast_map.contains_key(&key_ref) {
                return Err(ScorecardError::MissingSaleWindowForecast {
                    entity_id: String::from(entity_id),
                    start_date_utc: w.observation.key.start_date_utc.clone(),
                    end_date_utc: w.observation.key.end_date_utc.clone(),
                });
            }
            covered_obs.push(ReleasedObservation {
                key: (
                    String::from(entity_id),
                    w.observation.key.start_date_utc.clone(),
                    w.observation.key.end_date_utc.clone(),
                ),
                released_at_ms: w.observation.released_at_ms,
                value: w.observation.value,
            });
        } else if ws <= end_day && we >= start_day {
            return Err(ScorecardError::CausalBoundaryViolation {
                detail: format!(
                    "released Form 8-K sale window [{}, {}] for `{entity_id}` straddles evaluation window boundary",
                    w.observation.key.start_date_utc, w.observation.key.end_date_utc
                ),
            });
        }
    }

    let aligned = align_released_observations(&keyed_forecasts, &covered_obs, evaluation_as_of_ms)
        .map_err(|source| ScorecardError::Alignment {
            context: String::from("row8_form_8k_sale_windows"),
            source,
        })?;
    let sale_pairs: Vec<ForecastPair> = aligned.into_iter().flatten().collect();
    if sale_pairs.is_empty() {
        Ok(DisclosureScoringStatus::UnavailableInPrimaryDisclosures {
            checked_records: covered_obs.len(),
            detail: String::from("zero released post-cutoff Form 8-K sale windows matched"),
        })
    } else {
        let scores = score_forecasts(&sale_pairs).map_err(|source| ScorecardError::Scoring {
            context: String::from("row8_form_8k_sale_windows"),
            source,
        })?;
        Ok(DisclosureScoringStatus::Scored(CalendarSeriesEvaluation {
            evaluated_pairs: sale_pairs.len(),
            scores,
            inference: CadenceInferenceReport::IrregularDisclosureIntervals {
                interval_count: sale_pairs.len(),
                detail: String::from(
                    "Form 8-K sale windows occur at irregular filing intervals; HAC and block-bootstrap SEs are not applicable",
                ),
            },
        }))
    }
}

fn check_provenance_parity(
    verified_scenario: &VerifiedScenario,
    hindcast_policy: &HindcastExecutionPolicy,
    hindcast: &Regime2HindcastReport,
    policy: &Table3ScorecardPolicy,
) -> Result<(), ScorecardError> {
    verified_scenario
        .verify_untampered()
        .map_err(|detail| ScorecardError::TamperedProvenance { detail })?;
    verify_ex_ante_calibration_scenario(
        verified_scenario,
        &hindcast_policy.max_calibration_cutoff_utc,
    )
    .map_err(|err| ScorecardError::TamperedProvenance {
        detail: err.to_string(),
    })?;
    let mut expected_prov = RunProvenance::from_verified_scenario(verified_scenario);
    if let Some(ref ps) = hindcast_policy.policy_sha256 {
        expected_prov = expected_prov.with_policy_sha256(ps);
    }
    if hindcast.provenance != expected_prov {
        return Err(ScorecardError::TamperedProvenance {
            detail: String::from("hindcast.provenance disagrees with expected RunProvenance"),
        });
    }
    if hindcast.override_paths_configured != hindcast_policy.override_paths {
        return Err(ScorecardError::TamperedProvenance {
            detail: String::from(
                "hindcast.override_paths_configured disagrees with hindcast_policy.override_paths",
            ),
        });
    }
    let expected_paths = hindcast_policy
        .override_paths
        .unwrap_or(verified_scenario.config.simulation.monte_carlo_paths);
    if hindcast.paths_executed != expected_paths {
        return Err(ScorecardError::TamperedProvenance {
            detail: format!(
                "hindcast.paths_executed ({}) != expected ({expected_paths})",
                hindcast.paths_executed
            ),
        });
    }
    if verified_scenario.config.canonical_effective_config_sha256()
        != hindcast.effective_config_sha256
    {
        return Err(ScorecardError::TamperedProvenance {
            detail: String::from("effective_config_sha256 mismatch between scenario and hindcast"),
        });
    }
    if verified_scenario.config.scenario_id != hindcast.scenario_id {
        return Err(ScorecardError::TamperedProvenance {
            detail: format!(
                "scenario_id mismatch: `{}` vs `{}`",
                verified_scenario.config.scenario_id, hindcast.scenario_id
            ),
        });
    }
    if hindcast_policy.effective_policy_sha256() != hindcast.effective_policy_sha256 {
        return Err(ScorecardError::TamperedProvenance {
            detail: String::from("effective_policy_sha256 mismatch between policy and hindcast"),
        });
    }
    if policy.evaluation_manifest_rel_path
        != hindcast.conditioning_provenance.evaluation_manifest_path
    {
        return Err(ScorecardError::TamperedProvenance {
            detail: String::from("evaluation_manifest_rel_path mismatch against hindcast"),
        });
    }
    Ok(())
}

fn check_calibration_pin(
    cal_manifest: &VerifiedDatasetManifest,
    scenario_pin: &str,
    verified: &VerifiedDatasetManifest,
) -> Result<(), ScorecardError> {
    if cal_manifest.manifest_sha256 != scenario_pin
        || cal_manifest.manifest_sha256 != verified.manifest_sha256
        || cal_manifest.cutoff_utc != verified.cutoff_utc
    {
        return Err(ScorecardError::TamperedProvenance {
            detail: String::from(
                "reloaded calibration manifest disagrees with scenario pin or verified manifest",
            ),
        });
    }
    Ok(())
}

fn check_experiment_boundary(
    boundary: &Regime2ExperimentBoundary,
    cal_manifest: &VerifiedDatasetManifest,
    eval_manifest: &VerifiedDatasetManifest,
    start_date_utc: &str,
    end_date_utc: &str,
) -> Result<(), ScorecardError> {
    if boundary.expected_calibration_manifest_sha256 != cal_manifest.manifest_sha256
        || boundary.expected_evaluation_manifest_sha256 != eval_manifest.manifest_sha256
        || boundary.expected_origin_cutoff_utc != cal_manifest.cutoff_utc
        || boundary.expected_start_date_utc != start_date_utc
        || boundary.expected_end_date_utc != end_date_utc
    {
        return Err(ScorecardError::TamperedProvenance {
            detail: String::from(
                "expected_experiment_boundary disagrees with verified calibration/evaluation manifests or schedule",
            ),
        });
    }
    Ok(())
}

fn check_evaluation_clock(
    origin_cutoff_utc: &str,
    evaluation_as_of_utc: &str,
    eval_cutoff_utc: &str,
    cftc_cutoff_utc: &str,
) -> Result<(i64, i64), ScorecardError> {
    let origin_cutoff_ms = parse_rfc3339_utc_ms(origin_cutoff_utc)?;
    let evaluation_as_of_ms = parse_rfc3339_utc_ms(evaluation_as_of_utc)?;
    let eval_manifest_cutoff_ms = parse_rfc3339_utc_ms(eval_cutoff_utc)?;
    let cftc_manifest_cutoff_ms = parse_rfc3339_utc_ms(cftc_cutoff_utc)?;
    if origin_cutoff_ms >= evaluation_as_of_ms {
        return Err(ScorecardError::CausalBoundaryViolation {
            detail: format!(
                "origin_cutoff_utc `{origin_cutoff_utc}` must precede evaluation_as_of_utc `{evaluation_as_of_utc}`"
            ),
        });
    }
    if evaluation_as_of_ms > eval_manifest_cutoff_ms {
        return Err(ScorecardError::CausalBoundaryViolation {
            detail: format!(
                "evaluation_as_of_utc `{evaluation_as_of_utc}` exceeds evaluation manifest cutoff `{eval_cutoff_utc}`"
            ),
        });
    }
    if evaluation_as_of_ms > cftc_manifest_cutoff_ms {
        return Err(ScorecardError::CausalBoundaryViolation {
            detail: format!(
                "evaluation_as_of_utc `{evaluation_as_of_utc}` exceeds CFTC manifest cutoff `{cftc_cutoff_utc}`"
            ),
        });
    }
    Ok((origin_cutoff_ms, evaluation_as_of_ms))
}

fn check_scorecard_dates(
    start_date_utc: &str,
    end_date_utc: &str,
    origin_cutoff_utc: &str,
    policy: &Table3ScorecardPolicy,
) -> Result<(i64, i64, i64), ScorecardError> {
    let start_day =
        parse_utc_civil_day(start_date_utc).ok_or_else(|| ScorecardError::InvalidPolicy {
            detail: format!("invalid hindcast start_date_utc `{start_date_utc}`"),
        })?;
    let end_day =
        parse_utc_civil_day(end_date_utc).ok_or_else(|| ScorecardError::InvalidPolicy {
            detail: format!("invalid hindcast end_date_utc `{end_date_utc}`"),
        })?;
    let origin_day = parse_utc_civil_day(&origin_cutoff_utc[..10]).ok_or_else(|| {
        ScorecardError::InvalidPolicy {
            detail: format!("invalid origin_cutoff_utc date `{origin_cutoff_utc}`"),
        }
    })?;

    for pdate in &policy.row10_filing_period_end_dates_utc {
        let pd = parse_utc_civil_day(pdate).ok_or_else(|| ScorecardError::InvalidPolicy {
            detail: format!("invalid Row 10 period date `{pdate}`"),
        })?;
        if pd < start_day || pd > end_day {
            return Err(ScorecardError::InvalidPolicy {
                detail: format!(
                    "Row 10 period end date `{pdate}` outside [{start_date_utc}, {end_date_utc}]"
                ),
            });
        }
    }
    let focus_start_day =
        parse_utc_civil_day(&policy.row11_focus_window_start_utc).ok_or_else(|| {
            ScorecardError::InvalidPolicy {
                detail: String::from("invalid focus window start date"),
            }
        })?;
    let focus_end_day =
        parse_utc_civil_day(&policy.row11_focus_window_end_utc).ok_or_else(|| {
            ScorecardError::InvalidPolicy {
                detail: String::from("invalid focus window end date"),
            }
        })?;
    if focus_start_day < start_day || focus_end_day > end_day {
        return Err(ScorecardError::InvalidPolicy {
            detail: format!(
                "Row 11 focus window [{}, {}] outside [{start_date_utc}, {end_date_utc}]",
                policy.row11_focus_window_start_utc, policy.row11_focus_window_end_utc
            ),
        });
    }
    Ok((start_day, end_day, origin_day))
}

fn epoch_ordinal(epoch_index: u32, first_post_cutoff_epoch_index: u32) -> u64 {
    u64::from(epoch_index - first_post_cutoff_epoch_index + 1)
}

fn check_retarget_difficulty(
    epoch_index: u32,
    next_diff: f64,
    next_epoch_index: u32,
    recorded: f64,
    tolerance: f64,
) -> Result<(), ScorecardError> {
    let diff_rel = (next_diff - recorded).abs() / recorded;
    if diff_rel > tolerance {
        return Err(ScorecardError::EpochBoundaryMismatch {
            detail: format!(
                "epoch {epoch_index} retarget difficulty {next_diff} != next epoch {next_epoch_index} difficulty {recorded} (rel_err={diff_rel})"
            ),
        });
    }
    Ok(())
}

fn realized_equity_spread(
    ai_returns: &[Vec<Option<f64>>],
    pure_returns: &[Vec<Option<f64>>],
    idx: usize,
) -> f64 {
    let ai_sum: f64 = ai_returns.iter().filter_map(|v| v[idx]).sum();
    let pure_sum: f64 = pure_returns.iter().filter_map(|v| v[idx]).sum();
    (ai_sum / ai_returns.len() as f64) - (pure_sum / pure_returns.len() as f64)
}

fn inactive_hashrate_fraction(active: f64, installed: f64) -> f64 {
    if installed > 0.0 {
        (1.0 - active / installed).clamp(0.0, 1.0)
    } else {
        0.0
    }
}

fn focus_window_block_counts(
    snapshots: &[DailyPoolSnapshotRecord],
    policy: &Table3ScorecardPolicy,
    evaluation_as_of_ms: i64,
) -> Result<(BTreeMap<String, f64>, f64), ScorecardError> {
    let mut emp_named_blocks: BTreeMap<String, u64> = BTreeMap::new();
    let mut emp_residual_blocks = 0_u64;
    let mut emp_total_blocks = 0_u64;
    for snap in snapshots {
        if snap.date_utc.as_str() < policy.row11_focus_window_start_utc.as_str()
            || snap.date_utc.as_str() > policy.row11_focus_window_end_utc.as_str()
            || snap.released_at_ms > evaluation_as_of_ms
        {
            continue;
        }
        for pool in &snap.pools {
            let b = u64::from(pool.blocks_mined);
            emp_total_blocks += b;
            if pool.is_residual_bucket {
                emp_residual_blocks += b;
            } else {
                *emp_named_blocks
                    .entry(pool.beneficial_entity_id.clone())
                    .or_insert(0) += b;
            }
        }
    }
    if emp_total_blocks == 0 {
        return Err(ScorecardError::MissingActiveObservation {
            context: String::from("row11_focus_window_blocks"),
            key: format!(
                "{}..={}",
                policy.row11_focus_window_start_utc, policy.row11_focus_window_end_utc
            ),
        });
    }
    // Pass raw integer block counts directly into the concentration perturbation reducer so
    // zero-shift normalization occurs exactly once (matching engine3::evaluate_entity_concentration).
    let emp_named_counts: BTreeMap<String, f64> = emp_named_blocks
        .into_iter()
        .map(|(k, v)| (k, v as f64))
        .collect();
    let emp_residual_count = emp_residual_blocks as f64;
    Ok((emp_named_counts, emp_residual_count))
}

// Rows 6 and 12 measure redemptions with the opposite sign from reported net flows.
#[derive(Default)]
struct EtfRedemptions {
    positive: f64,
    signed: f64,
}

impl EtfRedemptions {
    fn from_flow(flow: f64) -> Self {
        let signed = -flow;
        Self {
            positive: signed.max(0.0),
            signed,
        }
    }

    fn add_day(
        &mut self,
        row: &EtfAndCmeFlowRecord,
        evaluation_as_of_ms: i64,
    ) -> Result<(), ScorecardError> {
        if row.released_at_ms > evaluation_as_of_ms {
            return Err(ScorecardError::MissingActiveObservation {
                context: String::from("row12_table5_unreleased"),
                key: row.date_utc.clone(),
            });
        }
        if row.nyse_market_open {
            let flow =
                row.etf_net_flow_btc
                    .ok_or_else(|| ScorecardError::MissingActiveObservation {
                        context: String::from("row12_etf_net_flow_btc"),
                        key: row.date_utc.clone(),
                    })?;
            let daily = Self::from_flow(flow);
            self.positive += daily.positive;
            self.signed += daily.signed;
        }
        Ok(())
    }
}

#[derive(Default)]
struct CumulativeExits {
    v2_etf: f64,
    v2_combined: f64,
    realized_positive: f64,
}

impl CumulativeExits {
    fn add_month(&mut self, v2_etf: f64, v2_combined: f64, realized_positive: f64) {
        self.v2_etf += v2_etf;
        self.v2_combined += v2_combined;
        self.realized_positive += realized_positive;
    }
}

/// Evaluates all twelve rows of `CONCEPT.md` §§4.1–4.2 Table 3 against verified empirical
/// evaluation datasets, consensus replay state, CFTC COT releases, and the frozen `v1.2.0` archive.
///
/// # Errors
///
/// Returns [`ScorecardError`] on invalid policy, tampered provenance, causal boundary violations,
/// pre-cutoff ticker cohort look-ahead, baseline difficulty or epoch boundary mismatches, missing
/// Form 8-K sale window forecasts, missing active observations, out-of-bounds concentration
/// perturbations, or underlying dataset/consensus/cadence/scoring/inference failures.
pub fn evaluate_table3_scorecard(
    repo_root: &Path,
    verified_scenario: &VerifiedScenario,
    hindcast_policy: &HindcastExecutionPolicy,
    hindcast: &Regime2HindcastReport,
    policy: &Table3ScorecardPolicy,
) -> Result<Table3ScorecardReport, ScorecardError> {
    policy.validate()?;
    check_provenance_parity(verified_scenario, hindcast_policy, hindcast, policy)?;

    let dp = &policy.consensus_replay_policy.dataset_policy;
    let eval_manifest =
        verify_dataset_manifest_file(repo_root, &policy.evaluation_manifest_rel_path, dp)
            .map_err(ScorecardError::Dataset)?;
    if eval_manifest.dataset_mode != DatasetMode::Empirical {
        return Err(ScorecardError::InvalidPolicy {
            detail: String::from("evaluation manifest must have dataset_mode=empirical"),
        });
    }
    if eval_manifest.manifest_sha256 != hindcast.conditioning_provenance.evaluation_manifest_sha256
    {
        return Err(ScorecardError::TamperedProvenance {
            detail: String::from("evaluation_manifest_sha256 mismatch against hindcast"),
        });
    }
    let cftc_manifest =
        verify_dataset_manifest_file(repo_root, &policy.cftc_cot_manifest_rel_path, dp)
            .map_err(ScorecardError::Dataset)?;
    if cftc_manifest.dataset_mode != DatasetMode::Empirical {
        return Err(ScorecardError::InvalidPolicy {
            detail: String::from("CFTC COT manifest must have dataset_mode=empirical"),
        });
    }

    let cal_manifest_rel = &verified_scenario.config.simulation.dataset_manifest_path;
    let cal_manifest = verify_dataset_manifest_file(repo_root, cal_manifest_rel, dp)
        .map_err(ScorecardError::Dataset)?;
    if cal_manifest.dataset_mode != DatasetMode::Empirical {
        return Err(ScorecardError::InvalidPolicy {
            detail: String::from("calibration manifest must have dataset_mode=empirical"),
        });
    }
    check_calibration_pin(
        &cal_manifest,
        &verified_scenario.config.simulation.dataset_manifest_sha256,
        &verified_scenario.dataset_manifest,
    )?;

    let rebuilt_schedule = load_verified_regime2_conditioning_schedule(
        repo_root,
        &policy.evaluation_manifest_rel_path,
        dp,
        &cal_manifest.cutoff_utc,
        &hindcast.conditioning_provenance.end_date_utc,
    )
    .map_err(|err| ScorecardError::TamperedProvenance {
        detail: format!("failed to rebuild conditioning schedule: {err}"),
    })?;
    let rebuilt_prov = rebuilt_schedule.provenance();
    if rebuilt_prov != hindcast.conditioning_provenance {
        return Err(ScorecardError::TamperedProvenance {
            detail: String::from(
                "rebuilt conditioning schedule provenance disagrees with hindcast.conditioning_provenance",
            ),
        });
    }
    if let Some(boundary) = &hindcast_policy.expected_experiment_boundary {
        check_experiment_boundary(
            boundary,
            &cal_manifest,
            &eval_manifest,
            &rebuilt_prov.start_date_utc,
            &rebuilt_prov.end_date_utc,
        )?;
    }
    verify_regime2_producer_binding(
        verified_scenario,
        &rebuilt_schedule,
        hindcast_policy,
        hindcast,
    )
    .map_err(|err| ScorecardError::TamperedProvenance {
        detail: format!("producer binding verification failed: {err}"),
    })?;
    // Provenance equality binds schedule_days to the rebuilt slot count. Preflight
    // requires an exact, nonempty daily series against those same slots.
    preflight_hindcast_structure(verified_scenario, &rebuilt_schedule, hindcast)?;
    verify_row12_windows(hindcast, hindcast_policy.exit_cascade_window_days)?;

    let origin_cutoff_utc = &rebuilt_prov.origin_cutoff_utc;
    let (origin_cutoff_ms, evaluation_as_of_ms) = check_evaluation_clock(
        origin_cutoff_utc,
        &policy.evaluation_as_of_utc,
        &eval_manifest.cutoff_utc,
        &cftc_manifest.cutoff_utc,
    )?;

    let start_date_utc = hindcast.conditioning_provenance.start_date_utc.as_str();
    let end_date_utc = hindcast.conditioning_provenance.end_date_utc.as_str();
    let (start_day, end_day, origin_day) =
        check_scorecard_dates(start_date_utc, end_date_utc, origin_cutoff_utc, policy)?;

    let cohort_count = verified_scenario.config.engine2_miners.cohorts.len();
    for &(miner, idx) in &policy.legacy_miner_cohort_indices {
        if idx >= cohort_count {
            return Err(ScorecardError::InvalidPolicy {
                detail: format!(
                    "legacy miner `{miner}` cohort index {idx} out of bounds for {cohort_count} cohorts"
                ),
            });
        }
    }

    let cik_by_entity: BTreeMap<&str, &str> = policy
        .treasury_entity_ciks
        .iter()
        .map(|(e, c)| (e.as_str(), c.as_str()))
        .collect();
    let entity_by_cik: BTreeMap<&str, &str> = policy
        .treasury_entity_ciks
        .iter()
        .map(|(e, c)| (c.as_str(), e.as_str()))
        .collect();
    let scenario_entities: BTreeSet<&str> = verified_scenario
        .config
        .engine5_liquidity_cascade
        .corporate_treasuries
        .iter()
        .map(|t| t.entity_id.as_str())
        .collect();
    for &entity_id in &scenario_entities {
        if !cik_by_entity.contains_key(entity_id) {
            return Err(ScorecardError::InvalidPolicy {
                detail: format!(
                    "configured corporate treasury `{entity_id}` missing from treasury_entity_ciks"
                ),
            });
        }
    }
    for (entity_id, _) in &policy.treasury_entity_ciks {
        if !scenario_entities.contains(entity_id.as_str()) {
            return Err(ScorecardError::InvalidPolicy {
                detail: format!(
                    "treasury_entity_ciks contains unconfigured entity `{entity_id}` not present in scenario"
                ),
            });
        }
    }

    // Verify exact (entity_id, cik) bindings against both calibration and evaluation Table 6 filings.
    verify_table6_entity_cik_bindings(
        repo_root,
        cal_manifest_rel,
        dp,
        &policy.treasury_entity_ciks,
        "calibration",
    )?;
    verify_table6_entity_cik_bindings(
        repo_root,
        &policy.evaluation_manifest_rel_path,
        dp,
        &policy.treasury_entity_ciks,
        "evaluation",
    )?;

    // Anti-look-ahead check on Row 5 miner tickers against calibration Table 3 filings.
    let cal_t3_filings = load_verified_public_miner_filings(repo_root, cal_manifest_rel, dp)
        .map_err(ScorecardError::Dataset)?;
    check_pre_cutoff_ticker_cohorts(
        &cal_t3_filings,
        origin_cutoff_ms,
        &policy.ai_pivot_tickers,
        true,
    )?;
    check_pre_cutoff_ticker_cohorts(
        &cal_t3_filings,
        origin_cutoff_ms,
        &policy.pure_play_tickers,
        false,
    )?;

    // Load all verified calibration & evaluation sources.
    let cal_t1_daily = load_verified_daily_chain_stats(repo_root, cal_manifest_rel, dp)
        .map_err(ScorecardError::Dataset)?;
    let origin_date_utc = &origin_cutoff_utc[..10];
    let origin_t1 = cal_t1_daily
        .iter()
        .find(|r| r.date_utc == origin_date_utc)
        .ok_or_else(|| ScorecardError::MissingActiveObservation {
            context: String::from("calibration_table1_origin"),
            key: String::from(origin_date_utc),
        })?;
    let scenario_d0 = verified_scenario.config.engine1_daa.initial_difficulty;
    check_baseline_difficulty(
        scenario_d0,
        origin_t1.difficulty_close,
        policy.baseline_difficulty_rel_tol,
    )?;

    let cal_consensus = replay_and_verify_manifest_consensus(
        repo_root,
        cal_manifest_rel,
        &policy.consensus_replay_policy,
    )
    .map_err(ScorecardError::Consensus)?;
    let eval_consensus = replay_and_verify_manifest_consensus(
        repo_root,
        &policy.evaluation_manifest_rel_path,
        &policy.consensus_replay_policy,
    )
    .map_err(ScorecardError::Consensus)?;
    let first_post_cutoff_epoch_index = check_epoch_boundary(
        &cal_consensus.epochs,
        &eval_consensus.epochs,
        origin_cutoff_ms,
        verified_scenario
            .config
            .engine1_daa
            .initial_intra_epoch_blocks,
    )?;

    let eval_t1_daily =
        load_verified_daily_chain_stats(repo_root, &policy.evaluation_manifest_rel_path, dp)
            .map_err(ScorecardError::Dataset)?;
    let eval_t2 = load_verified_btc_spot_and_ai_index_daily(
        repo_root,
        &policy.evaluation_manifest_rel_path,
        dp,
    )
    .map_err(ScorecardError::Dataset)?;
    let eval_t3_filings =
        load_verified_public_miner_filings(repo_root, &policy.evaluation_manifest_rel_path, dp)
            .map_err(ScorecardError::Dataset)?;
    let eval_t3_equity = load_verified_public_miner_equity_series(
        repo_root,
        &policy.evaluation_manifest_rel_path,
        dp,
    )
    .map_err(ScorecardError::Dataset)?;
    let eval_t4 =
        load_verified_daily_pool_snapshots(repo_root, &policy.evaluation_manifest_rel_path, dp)
            .map_err(ScorecardError::Dataset)?;
    let eval_t5 =
        load_verified_etf_and_cme_flows(repo_root, &policy.evaluation_manifest_rel_path, dp)
            .map_err(ScorecardError::Dataset)?;
    let cftc_releases =
        load_verified_cftc_cot_releases(repo_root, &policy.cftc_cot_manifest_rel_path, dp)
            .map_err(ScorecardError::Dataset)?;
    verify_table5_cftc_settlement_join(&eval_t5, &cftc_releases)
        .map_err(ScorecardError::Dataset)?;
    let eval_t6_mnav = load_verified_corporate_treasury_daily_mnav(
        repo_root,
        &policy.evaluation_manifest_rel_path,
        dp,
    )
    .map_err(ScorecardError::Dataset)?;
    let eval_t6_sales =
        load_verified_treasury_sale_windows(repo_root, &policy.evaluation_manifest_rel_path, dp)
            .map_err(ScorecardError::Dataset)?;
    let legacy_v1: LegacyV1BaselineBundle =
        load_verified_legacy_v1_baseline(repo_root, &policy.legacy_policy)
            .map_err(ScorecardError::LegacyV1)?;

    // Build shared daily date index maps.
    let daily_dates: Vec<&str> = hindcast.daily.iter().map(|d| d.date_utc.as_str()).collect();
    let mut day_index_by_date: BTreeMap<&str, usize> = BTreeMap::new();
    let mut day_index_by_civil_day: BTreeMap<i64, usize> = BTreeMap::new();
    for (idx, d) in hindcast.daily.iter().enumerate() {
        let civil =
            parse_utc_civil_day(&d.date_utc).ok_or_else(|| ScorecardError::InvalidPolicy {
                detail: format!("invalid hindcast daily date `{}`", d.date_utc),
            })?;
        day_index_by_date.insert(d.date_utc.as_str(), idx);
        day_index_by_civil_day.insert(civil, idx);
    }

    // === Row 1: Spot BTC close USD ===
    let t2_btc_obs: Vec<ReleasedObservation<String>> = eval_t2
        .daily_observations
        .iter()
        .map(|r| r.released_btc_close_usd_observation())
        .collect();
    let r1_forecasts: Vec<KeyedForecast<String>> = hindcast
        .daily
        .iter()
        .map(|d| KeyedForecast {
            key: d.date_utc.clone(),
            point: d.spot_btc_close_usd.point_mean,
            quantiles: d.spot_btc_close_usd.quantiles,
        })
        .collect();
    let r1_aligned = align_released_observations(&r1_forecasts, &t2_btc_obs, evaluation_as_of_ms)
        .map_err(|source| ScorecardError::Alignment {
        context: String::from("row1_spot_btc"),
        source,
    })?;
    let row1_spot_btc = Row1SpotBtcScore {
        legacy_calendar_status: LegacyCalendarStatus::not_applicable(),
        v2_spot_btc_close_usd: evaluate_daily_series(
            &daily_dates,
            &r1_aligned,
            policy.hac_max_lag_daily,
            policy.bootstrap_daily,
            "row1_spot_btc_close_usd",
        )?,
    };

    // === Row 2: Active hashrate, daily difficulty, epoch retarget difficulty, operational EH/s ===
    let t1_hr_obs: Vec<ReleasedObservation<String>> = eval_t1_daily
        .iter()
        .map(|r| r.released_active_hashrate_ehs_observation())
        .collect();
    let t1_diff_obs: Vec<ReleasedObservation<String>> = eval_t1_daily
        .iter()
        .map(|r| r.released_difficulty_close_observation())
        .collect();
    let r2_hr_forecasts: Vec<KeyedForecast<String>> = hindcast
        .daily
        .iter()
        .map(|d| KeyedForecast {
            key: d.date_utc.clone(),
            point: d.active_hashrate_ehs.point_mean,
            quantiles: d.active_hashrate_ehs.quantiles,
        })
        .collect();
    let r2_diff_forecasts: Vec<KeyedForecast<String>> = hindcast
        .daily
        .iter()
        .map(|d| KeyedForecast {
            key: d.date_utc.clone(),
            point: d.difficulty_close.point_mean,
            quantiles: d.difficulty_close.quantiles,
        })
        .collect();
    let r2_hr_aligned =
        align_released_observations(&r2_hr_forecasts, &t1_hr_obs, evaluation_as_of_ms).map_err(
            |source| ScorecardError::Alignment {
                context: String::from("row2_active_hashrate_ehs"),
                source,
            },
        )?;
    let r2_diff_aligned =
        align_released_observations(&r2_diff_forecasts, &t1_diff_obs, evaluation_as_of_ms)
            .map_err(|source| ScorecardError::Alignment {
                context: String::from("row2_difficulty_close"),
                source,
            })?;

    // Post-cutoff completed epochs
    let eval_epoch_by_idx: BTreeMap<u32, &ConsensusEpochRecord> = eval_consensus
        .epochs
        .iter()
        .map(|e| (e.epoch_index, e))
        .collect();
    let mut post_cutoff_completed_epochs: Vec<&ConsensusEpochRecord> = Vec::new();
    let mut uncompleted_tail_epoch_censored = false;
    for e in &eval_consensus.epochs {
        if e.epoch_index < first_post_cutoff_epoch_index {
            continue;
        }
        let as_of_ms = parse_rfc3339_utc_ms(&e.as_of_utc)?;
        if outside_release_window(as_of_ms, origin_cutoff_ms, evaluation_as_of_ms) {
            continue;
        }
        if e.is_complete_epoch {
            post_cutoff_completed_epochs.push(e);
        } else {
            uncompleted_tail_epoch_censored = true;
        }
    }
    if post_cutoff_completed_epochs.is_empty() {
        return Err(ScorecardError::EpochBoundaryMismatch {
            detail: String::from("no post-cutoff completed epochs eligible for scoring"),
        });
    }

    let mut r2_epoch_obs = Vec::with_capacity(post_cutoff_completed_epochs.len());
    let mut r3_epoch_obs = Vec::with_capacity(post_cutoff_completed_epochs.len());
    let mut r2_epoch_forecasts = Vec::with_capacity(post_cutoff_completed_epochs.len());
    let mut r3_epoch_forecasts = Vec::with_capacity(post_cutoff_completed_epochs.len());
    let mut epoch_step_indices = Vec::with_capacity(post_cutoff_completed_epochs.len());
    let mut unreached_realized_epochs_within_cutoff = 0_usize;
    let mut min_completion_fraction = f64::INFINITY;

    for e in &post_cutoff_completed_epochs {
        let ordinal = epoch_ordinal(e.epoch_index, first_post_cutoff_epoch_index);
        let as_of_ms = parse_rfc3339_utc_ms(&e.as_of_utc)?;
        let first_t = parse_rfc3339_utc_seconds(&e.start_block_header_utc)
            .map_err(ScorecardError::Consensus)?;
        let last_t = parse_rfc3339_utc_seconds(&e.end_block_header_utc)
            .map_err(ScorecardError::Consensus)?;
        let next_nbits = calculate_next_work_required(
            e.nbits,
            first_t,
            last_t,
            &policy.consensus_replay_policy.pow_params,
        )
        .map_err(ScorecardError::Consensus)?;
        let next_diff = difficulty_from_nbits(
            next_nbits,
            policy.consensus_replay_policy.pow_params.pow_limit_nbits,
        )
        .map_err(ScorecardError::Consensus)?;
        if let Some(next_ep) = eval_epoch_by_idx.get(&(e.epoch_index + 1)) {
            if next_ep.nbits != next_nbits {
                return Err(ScorecardError::EpochBoundaryMismatch {
                    detail: format!(
                        "epoch {} retarget nbits {next_nbits:08x} != next epoch {} nbits {:08x}",
                        e.epoch_index, next_ep.epoch_index, next_ep.nbits
                    ),
                });
            }
            check_retarget_difficulty(
                e.epoch_index,
                next_diff,
                next_ep.epoch_index,
                next_ep.difficulty,
                policy.consensus_replay_policy.difficulty_rel_tol,
            )?;
        }
        epoch_step_indices.push(u64::from(e.epoch_index));
        r2_epoch_obs.push(ReleasedObservation {
            key: e.epoch_index,
            released_at_ms: as_of_ms,
            value: Some(next_diff),
        });
        r3_epoch_obs.push(ReleasedObservation {
            key: e.epoch_index,
            released_at_ms: as_of_ms,
            value: Some(e.realized_duration_seconds as f64),
        });
        if let Some(sim_ep) = hindcast
            .completed_epochs
            .iter()
            .find(|s| s.epoch_ordinal == ordinal)
        {
            min_completion_fraction = min_completion_fraction.min(sim_ep.completion_fraction);
            r2_epoch_forecasts.push(KeyedForecast {
                key: e.epoch_index,
                point: sim_ep.new_difficulty.point_mean,
                quantiles: sim_ep.new_difficulty.quantiles,
            });
            r3_epoch_forecasts.push(KeyedForecast {
                key: e.epoch_index,
                point: sim_ep.realized_epoch_seconds.point_mean,
                quantiles: sim_ep.realized_epoch_seconds.quantiles,
            });
        } else {
            unreached_realized_epochs_within_cutoff += 1;
        }
    }

    if r2_epoch_forecasts.is_empty() {
        return Err(ScorecardError::EpochBoundaryMismatch {
            detail: String::from(
                "hindcast completed zero post-cutoff epochs matching evaluation Table 1",
            ),
        });
    }

    let r2_epoch_aligned_present =
        align_released_observations(&r2_epoch_forecasts, &r2_epoch_obs, evaluation_as_of_ms)
            .map_err(|source| ScorecardError::Alignment {
                context: String::from("row2_epoch_retarget_difficulty"),
                source,
            })?;
    let r3_epoch_aligned_present =
        align_released_observations(&r3_epoch_forecasts, &r3_epoch_obs, evaluation_as_of_ms)
            .map_err(|source| ScorecardError::Alignment {
                context: String::from("row3_epoch_duration"),
                source,
            })?;
    let r2_epoch_map: BTreeMap<u32, Option<ForecastPair>> = r2_epoch_forecasts
        .iter()
        .zip(r2_epoch_aligned_present)
        .map(|(fc, pair)| (fc.key, pair))
        .collect();
    let r3_epoch_map: BTreeMap<u32, Option<ForecastPair>> = r3_epoch_forecasts
        .iter()
        .zip(r3_epoch_aligned_present)
        .map(|(fc, pair)| (fc.key, pair))
        .collect();
    let r2_epoch_aligned: Vec<Option<ForecastPair>> = epoch_step_indices
        .iter()
        .map(|&idx| r2_epoch_map.get(&(idx as u32)).copied().flatten())
        .collect();
    let r3_epoch_aligned: Vec<Option<ForecastPair>> = epoch_step_indices
        .iter()
        .map(|&idx| r3_epoch_map.get(&(idx as u32)).copied().flatten())
        .collect();

    let listed_miner_operational_ehs = evaluate_listed_miner_operational_ehs_status(
        &eval_t3_filings,
        origin_day,
        origin_cutoff_ms,
        evaluation_as_of_ms,
    )?;

    let row2_hashrate_and_difficulty = Row2HashrateAndDifficultyScore {
        legacy_calendar_status: LegacyCalendarStatus::not_applicable(),
        v2_daily_active_hashrate_ehs: evaluate_daily_series(
            &daily_dates,
            &r2_hr_aligned,
            policy.hac_max_lag_daily,
            policy.bootstrap_daily,
            "row2_daily_active_hashrate_ehs",
        )?,
        v2_daily_difficulty_close: evaluate_daily_series(
            &daily_dates,
            &r2_diff_aligned,
            policy.hac_max_lag_daily,
            policy.bootstrap_daily,
            "row2_daily_difficulty_close",
        )?,
        v2_epoch_retarget_difficulty: evaluate_ordinal_series(
            &epoch_step_indices,
            &r2_epoch_aligned,
            policy.hac_max_lag_epochs,
            policy.bootstrap_epochs,
            "row2_epoch_retarget_difficulty",
        )?,
        listed_miner_operational_ehs,
    };

    // === Row 3: Epoch durations ===
    let last_completed_epoch_index = post_cutoff_completed_epochs
        .last()
        .map_or(first_post_cutoff_epoch_index, |e| e.epoch_index);
    let simulated_extra_epochs_beyond_cutoff = hindcast
        .completed_epochs
        .len()
        .saturating_sub(post_cutoff_completed_epochs.len());
    let row3_epoch_duration = Row3EpochDurationScore {
        legacy_calendar_status: LegacyCalendarStatus::not_applicable(),
        first_post_cutoff_epoch_index,
        last_completed_epoch_index,
        uncompleted_tail_epoch_censored,
        simulated_extra_epochs_beyond_cutoff,
        unreached_realized_epochs_within_cutoff,
        min_completion_fraction_across_scored_epochs: normalize_zero(min_completion_fraction),
        v2_epoch_duration_seconds: evaluate_ordinal_series(
            &epoch_step_indices,
            &r3_epoch_aligned,
            policy.hac_max_lag_epochs,
            policy.bootstrap_epochs,
            "row3_epoch_duration_seconds",
        )?,
    };

    // === Row 4: Inscription fee share & clearing fee rate ===
    let t1_insc_obs: Vec<ReleasedObservation<String>> = eval_t1_daily
        .iter()
        .map(|r| r.released_inscription_fee_share_observation())
        .collect();
    let t1_fee_obs: Vec<ReleasedObservation<String>> = eval_t1_daily
        .iter()
        .map(|r| r.released_median_feerate_sat_per_vb_observation())
        .collect();
    let mut r4_insc_forecasts = Vec::with_capacity(hindcast.daily.len());
    let mut r4_fee_forecasts = Vec::with_capacity(hindcast.daily.len());
    for d in &hindcast.daily {
        if let Some(insc) = d.inscription_fee_share {
            r4_insc_forecasts.push(KeyedForecast {
                key: d.date_utc.clone(),
                point: insc.point_mean,
                quantiles: insc.quantiles,
            });
        }
        r4_fee_forecasts.push(KeyedForecast {
            key: d.date_utc.clone(),
            point: d.clearing_fee_sat_per_vb.point_mean,
            quantiles: d.clearing_fee_sat_per_vb.quantiles,
        });
    }
    let r4_insc_aligned_present =
        align_released_observations(&r4_insc_forecasts, &t1_insc_obs, evaluation_as_of_ms)
            .map_err(|source| ScorecardError::Alignment {
                context: String::from("row4_inscription_fee_share"),
                source,
            })?;
    let r4_insc_map: BTreeMap<&str, Option<ForecastPair>> = r4_insc_forecasts
        .iter()
        .zip(r4_insc_aligned_present)
        .map(|(fc, pair)| (fc.key.as_str(), pair))
        .collect();
    let r4_insc_aligned: Vec<Option<ForecastPair>> = daily_dates
        .iter()
        .map(|&d| r4_insc_map.get(d).copied().flatten())
        .collect();
    let r4_fee_aligned =
        align_released_observations(&r4_fee_forecasts, &t1_fee_obs, evaluation_as_of_ms).map_err(
            |source| ScorecardError::Alignment {
                context: String::from("row4_clearing_fee_sat_per_vb"),
                source,
            },
        )?;
    let row4_fee_and_feerate = Row4FeeAndFeerateScore {
        legacy_calendar_status: LegacyCalendarStatus::not_applicable(),
        v2_inscription_fee_share: evaluate_daily_series(
            &daily_dates,
            &r4_insc_aligned,
            policy.hac_max_lag_daily,
            policy.bootstrap_daily,
            "row4_inscription_fee_share",
        )?,
        v2_clearing_fee_sat_per_vb: evaluate_daily_series(
            &daily_dates,
            &r4_fee_aligned,
            policy.hac_max_lag_daily,
            policy.bootstrap_daily,
            "row4_clearing_fee_sat_per_vb",
        )?,
    };

    // === Row 5: Open-session AI-pivot minus pure-play equity log-return spread ===
    let t2_open_by_date: BTreeMap<&str, bool> = eval_t2
        .daily_observations
        .iter()
        .map(|r| (r.date_utc.as_str(), r.ai_market_open))
        .collect();
    let eq_obs_by_ticker: BTreeMap<u8, Vec<ReleasedObservation<String>>> = {
        let mut map: BTreeMap<u8, Vec<ReleasedObservation<String>>> = BTreeMap::new();
        for rec in &eval_t3_equity.daily_equity_returns {
            let obs = rec.released_equity_log_return_observation();
            map.entry(miner_ticker_order_key(rec.key.ticker))
                .or_default()
                .push(ReleasedObservation {
                    key: obs.key.date_utc,
                    released_at_ms: obs.released_at_ms,
                    value: obs.value,
                });
        }
        map
    };

    let open_flags: Vec<bool> = hindcast.daily.iter().map(|d| d.ai_market_open).collect();
    for d in &hindcast.daily {
        let t2_open = t2_open_by_date
            .get(d.date_utc.as_str())
            .copied()
            .ok_or_else(|| ScorecardError::MissingActiveObservation {
                context: String::from("row5_table2_session_parity"),
                key: d.date_utc.clone(),
            })?;
        if t2_open != d.ai_market_open {
            return Err(ScorecardError::InvalidPolicy {
                detail: format!(
                    "Row 5 session open mismatch on `{}`: Table 2={t2_open} vs hindcast={}",
                    d.date_utc, d.ai_market_open
                ),
            });
        }
        if d.open_session_equity_spread_log_return.is_some() != d.ai_market_open {
            return Err(ScorecardError::MissingActiveObservation {
                context: String::from("row5_hindcast_equity_spread"),
                key: d.date_utc.clone(),
            });
        }
    }

    let align_ticker_group =
        |tickers: &[MinerTicker]| -> Result<Vec<Vec<Option<f64>>>, ScorecardError> {
            let mut out = Vec::with_capacity(tickers.len());
            let dummy_forecasts: Vec<KeyedForecast<String>> = hindcast
                .daily
                .iter()
                .map(|d| KeyedForecast {
                    key: d.date_utc.clone(),
                    point: 0.0,
                    quantiles: [0.0; 3],
                })
                .collect();
            for &ticker in tickers {
                let obs = eq_obs_by_ticker
                    .get(&miner_ticker_order_key(ticker))
                    .ok_or_else(|| ScorecardError::MissingActiveObservation {
                        context: String::from("row5_equity_returns"),
                        key: String::from(ticker.as_str()),
                    })?;
                let aligned =
                    align_released_observations(&dummy_forecasts, obs, evaluation_as_of_ms)
                        .map_err(|source| ScorecardError::Alignment {
                            context: format!("row5_ticker_{ticker}"),
                            source,
                        })?;
                let mut vals = Vec::with_capacity(hindcast.daily.len());
                for (idx, (d, slot)) in hindcast.daily.iter().zip(aligned).enumerate() {
                    match (d.ai_market_open, slot.map(|p| p.observed)) {
                        (true, Some(v)) => vals.push(Some(v)),
                        (true, None) => {
                            return Err(ScorecardError::MissingActiveObservation {
                                context: format!("row5_ticker_{ticker}"),
                                key: d.date_utc.clone(),
                            });
                        }
                        (false, None) => vals.push(None),
                        (false, Some(_)) => {
                            return Err(ScorecardError::Cadence {
                                context: format!("row5_ticker_{ticker}"),
                                source: CadenceError::UnexpectedClosedSessionObservation {
                                    index: idx,
                                },
                            });
                        }
                    }
                }
                out.push(vals);
            }
            Ok(out)
        };

    let ai_returns = align_ticker_group(&policy.ai_pivot_tickers)?;
    let pure_returns = align_ticker_group(&policy.pure_play_tickers)?;
    let mut r5_aligned = Vec::with_capacity(hindcast.daily.len());
    for (idx, d) in hindcast.daily.iter().enumerate() {
        if !d.ai_market_open {
            r5_aligned.push(None);
            continue;
        }
        let realized_spread = realized_equity_spread(&ai_returns, &pure_returns, idx);
        let fc = d.open_session_equity_spread_log_return.ok_or_else(|| {
            ScorecardError::MissingActiveObservation {
                context: String::from("row5_hindcast_equity_spread"),
                key: d.date_utc.clone(),
            }
        })?;
        r5_aligned.push(Some(ForecastPair {
            observed: realized_spread,
            point: fc.point_mean,
            quantiles: fc.quantiles,
        }));
    }
    let r5_active_pairs: Vec<ForecastPair> = r5_aligned
        .iter()
        .zip(open_flags.iter())
        .filter_map(|(slot, &open)| if open { *slot } else { None })
        .collect();
    let v2_equity_spread_bootstrap_ci = stationary_bootstrap_forecast_cis(
        &r5_active_pairs,
        policy.bootstrap_sessions,
        policy.bootstrap_ci_alpha,
        "row5_equity_spread_bootstrap_ci",
    )?;
    let row5_ai_equity_spread = Row5AiEquitySpreadScore {
        legacy_calendar_status: LegacyCalendarStatus::not_applicable(),
        ai_pivot_tickers: policy.ai_pivot_tickers.clone(),
        pure_play_tickers: policy.pure_play_tickers.clone(),
        v2_equity_spread_log_return: evaluate_session_series(
            &daily_dates,
            &open_flags,
            &r5_aligned,
            policy.hac_max_lag_sessions,
            policy.bootstrap_sessions,
            "row5_equity_spread_log_return",
        )?,
        v2_equity_spread_bootstrap_ci,
    };

    // === Row 6: Spot BTC ETF net redemption flows ===
    let t5_by_date: BTreeMap<&str, &EtfAndCmeFlowRecord> =
        eval_t5.iter().map(|r| (r.date_utc.as_str(), r)).collect();
    let t5_etf_obs: Vec<ReleasedObservation<String>> = eval_t5
        .iter()
        .map(|r| r.released_etf_net_flow_btc_observation())
        .collect();
    let r6_forecasts: Vec<KeyedForecast<String>> = hindcast
        .daily
        .iter()
        .map(|d| KeyedForecast {
            key: d.date_utc.clone(),
            point: d.etf_redemption_btc.point_mean,
            quantiles: d.etf_redemption_btc.quantiles,
        })
        .collect();
    let r6_raw = align_released_observations(&r6_forecasts, &t5_etf_obs, evaluation_as_of_ms)
        .map_err(|source| ScorecardError::Alignment {
            context: String::from("row6_etf_net_flow"),
            source,
        })?;
    let mut r6_nyse_open = Vec::with_capacity(hindcast.daily.len());
    let mut r6_pos_aligned = Vec::with_capacity(hindcast.daily.len());
    let mut r6_signed_aligned = Vec::with_capacity(hindcast.daily.len());
    for (d, slot) in hindcast.daily.iter().zip(r6_raw) {
        let t5_row = t5_by_date.get(d.date_utc.as_str()).ok_or_else(|| {
            ScorecardError::MissingActiveObservation {
                context: String::from("row6_table5_parity"),
                key: d.date_utc.clone(),
            }
        })?;
        if t5_row.nyse_market_open != d.ai_market_open {
            return Err(ScorecardError::InvalidPolicy {
                detail: format!("Row 6 NYSE session parity mismatch on `{}`", d.date_utc),
            });
        }
        r6_nyse_open.push(t5_row.nyse_market_open);
        let (positive, signed) = slot
            .map(|p| {
                let r = EtfRedemptions::from_flow(p.observed);
                (
                    ForecastPair {
                        observed: r.positive,
                        point: p.point,
                        quantiles: p.quantiles,
                    },
                    ForecastPair {
                        observed: r.signed,
                        point: p.point,
                        quantiles: p.quantiles,
                    },
                )
            })
            .unzip();
        r6_pos_aligned.push(positive);
        r6_signed_aligned.push(signed);
    }
    let row6_spot_etf_redemption = Row6SpotEtfRedemptionScore {
        legacy_calendar_status: LegacyCalendarStatus::not_applicable(),
        v2_positive_part_redemption_btc: evaluate_session_series(
            &daily_dates,
            &r6_nyse_open,
            &r6_pos_aligned,
            policy.hac_max_lag_sessions,
            policy.bootstrap_sessions,
            "row6_etf_positive_part_redemption",
        )?,
        v2_signed_net_outflow_btc: evaluate_session_series(
            &daily_dates,
            &r6_nyse_open,
            &r6_signed_aligned,
            policy.hac_max_lag_sessions,
            policy.bootstrap_sessions,
            "row6_etf_signed_net_outflow",
        )?,
    };

    // === Row 7: CME annualized basis & weekly CFTC interval unwind ===
    let t5_cme_obs: Vec<ReleasedObservation<String>> = eval_t5
        .iter()
        .map(|r| r.released_cme_annualized_basis_pct_observation())
        .collect();
    let r7_forecasts: Vec<KeyedForecast<String>> = hindcast
        .daily
        .iter()
        .map(|d| KeyedForecast {
            key: d.date_utc.clone(),
            point: d.futures_basis_annual_pct.point_mean,
            quantiles: d.futures_basis_annual_pct.quantiles,
        })
        .collect();
    let r7_aligned = align_released_observations(&r7_forecasts, &t5_cme_obs, evaluation_as_of_ms)
        .map_err(|source| ScorecardError::Alignment {
        context: String::from("row7_cme_basis"),
        source,
    })?;
    let mut cme_open_flags = Vec::with_capacity(hindcast.daily.len());
    let mut open_cme_sessions = 0_usize;
    let mut unarchived_expiry_roll_sessions = 0_usize;
    for d in &hindcast.daily {
        let t5_row = t5_by_date.get(d.date_utc.as_str()).ok_or_else(|| {
            ScorecardError::MissingActiveObservation {
                context: String::from("row7_table5_cme_parity"),
                key: d.date_utc.clone(),
            }
        })?;
        cme_open_flags.push(t5_row.cme_market_open);
        if t5_row.cme_market_open {
            open_cme_sessions += 1;
            if t5_row.cme_observation_status
                == crate::dataset::CmeObservationStatus::UnarchivedExpiryRoll
            {
                unarchived_expiry_roll_sessions += 1;
            }
        }
    }
    let cftc_interval_unwind = evaluate_cftc_interval_contrast(
        &cftc_releases,
        hindcast,
        &day_index_by_civil_day,
        EvaluationWindowBounds {
            origin_day,
            end_day,
            origin_cutoff_ms,
            evaluation_as_of_ms,
        },
        policy,
    )?;
    let row7_cme_basis_and_unwind = Row7CmeBasisAndUnwindScore {
        legacy_calendar_status: LegacyCalendarStatus::not_applicable(),
        open_cme_sessions,
        unarchived_expiry_roll_sessions,
        v2_cme_annualized_basis_pct: evaluate_session_series(
            &daily_dates,
            &cme_open_flags,
            &r7_aligned,
            policy.hac_max_lag_sessions,
            policy.bootstrap_sessions,
            "row7_cme_annualized_basis_pct",
        )?,
        daily_basis_unwind_disclosure: DisclosureScoringStatus::UnavailableInPrimaryDisclosures {
            checked_records: hindcast.daily.len(),
            detail: String::from(
                "daily basis unwind is not directly observed; weekly CFTC COT is never interpolated to daily",
            ),
        },
        cftc_interval_unwind,
    };

    // === Row 8: Corporate treasury daily gross mNAV, daily sales, and 8-K sale windows ===
    let mut daily_gross_mnav = Vec::new();
    let mut valid_daily_sales_keys: BTreeSet<(String, String)> = BTreeSet::new();
    let mut daily_sales_forecasts: Vec<KeyedForecast<(String, String)>> = Vec::new();
    for (t_idx, t_cfg) in verified_scenario
        .config
        .engine5_liquidity_cascade
        .corporate_treasuries
        .iter()
        .enumerate()
    {
        let mut t6_obs = Vec::new();
        let mut t6_open_by_date: BTreeMap<&str, bool> = BTreeMap::new();
        for rec in &eval_t6_mnav.daily_mnav {
            if rec.key.entity_id != t_cfg.entity_id {
                continue;
            }
            if day_index_by_date.contains_key(rec.key.date_utc.as_str()) {
                t6_open_by_date.insert(rec.key.date_utc.as_str(), rec.equity_market_open);
            }
            let obs = rec.released_gross_mnav_observation();
            t6_obs.push(ReleasedObservation {
                key: obs.key.date_utc,
                released_at_ms: obs.released_at_ms,
                value: obs.value,
            });
        }
        let mut forecasts: Vec<KeyedForecast<String>> = Vec::with_capacity(hindcast.daily.len());
        for d in &hindcast.daily {
            let ts = d.corporate_treasuries.get(t_idx).ok_or_else(|| {
                ScorecardError::TamperedProvenance {
                    detail: format!("missing treasury index {t_idx} on `{}`", d.date_utc),
                }
            })?;
            valid_daily_sales_keys.insert((t_cfg.entity_id.clone(), d.date_utc.clone()));
            daily_sales_forecasts.push(KeyedForecast {
                key: (t_cfg.entity_id.clone(), d.date_utc.clone()),
                point: ts.btc_sold.point_mean,
                quantiles: ts.btc_sold.quantiles,
            });
            forecasts.push(KeyedForecast {
                key: d.date_utc.clone(),
                point: ts.gross_mnav.point_mean,
                quantiles: ts.gross_mnav.quantiles,
            });
        }
        let aligned = align_released_observations(&forecasts, &t6_obs, evaluation_as_of_ms)
            .map_err(|source| ScorecardError::Alignment {
                context: format!("row8_gross_mnav_{}", t_cfg.entity_id),
                source,
            })?;
        let mut mnav_open_flags = Vec::with_capacity(hindcast.daily.len());
        for d in &hindcast.daily {
            let open = t6_open_by_date
                .get(d.date_utc.as_str())
                .copied()
                .ok_or_else(|| ScorecardError::MissingActiveObservation {
                    context: format!("row8_mnav_calendar_{}", t_cfg.entity_id),
                    key: d.date_utc.clone(),
                })?;
            mnav_open_flags.push(open);
        }
        daily_gross_mnav.push(TreasuryDailyMnavScore {
            entity_id: t_cfg.entity_id.clone(),
            gross_mnav: evaluate_session_series(
                &daily_dates,
                &mnav_open_flags,
                &aligned,
                policy.hac_max_lag_sessions,
                policy.bootstrap_sessions,
                &format!("row8_gross_mnav_{}", t_cfg.entity_id),
            )?,
        });
    }

    let daily_btc_sales_disclosure = evaluate_daily_btc_sales_disclosures(
        &eval_t6_mnav.daily_mnav,
        &daily_sales_forecasts,
        evaluation_as_of_ms,
        &valid_daily_sales_keys,
    )?;

    let form_8k_sale_windows = evaluate_form_8k_sale_windows(
        &hindcast.corporate_sale_windows,
        &eval_t6_sales,
        &entity_by_cik,
        start_day,
        end_day,
        origin_cutoff_ms,
        evaluation_as_of_ms,
    )?;
    let row8_corporate_treasury = Row8CorporateTreasuryScore {
        legacy_calendar_status: LegacyCalendarStatus::not_applicable(),
        daily_gross_mnav,
        daily_btc_sales_disclosure,
        form_8k_sale_windows,
    };

    // === Row 9: Price-binned difficulty ratio curve ===
    let grid = PriceBinGrid::from_policy(hindcast_policy.price_bin_grid_policy)
        .map_err(ScorecardError::LegacyMatching)?;
    let legacy_curves = bin_legacy_stress_test_curves(&grid, &legacy_v1.stress_test)
        .map_err(ScorecardError::LegacyMatching)?;
    let dummy_daily_forecasts: Vec<KeyedForecast<String>> = hindcast
        .daily
        .iter()
        .map(|d| KeyedForecast {
            key: d.date_utc.clone(),
            point: 0.0,
            quantiles: [0.0; 3],
        })
        .collect();
    let t1_diff_aligned =
        align_released_observations(&dummy_daily_forecasts, &t1_diff_obs, evaluation_as_of_ms)
            .map_err(|source| ScorecardError::Alignment {
                context: String::from("row9_realized_difficulty"),
                source,
            })?;
    let t2_btc_aligned =
        align_released_observations(&dummy_daily_forecasts, &t2_btc_obs, evaluation_as_of_ms)
            .map_err(|source| ScorecardError::Alignment {
                context: String::from("row9_realized_btc_price"),
                source,
            })?;
    let mut realized_samples = Vec::with_capacity(hindcast.daily.len());
    let mut btc_mark_by_date: BTreeMap<&str, f64> = BTreeMap::new();
    for ((d, diff_slot), btc_slot) in hindcast
        .daily
        .iter()
        .zip(t1_diff_aligned.iter())
        .zip(t2_btc_aligned.iter())
    {
        let (Some(dpair), Some(bpair)) = (diff_slot, btc_slot) else {
            return Err(ScorecardError::MissingActiveObservation {
                context: String::from("row9_realized_curve"),
                key: d.date_utc.clone(),
            });
        };
        btc_mark_by_date.insert(d.date_utc.as_str(), bpair.observed);
        realized_samples.push(PriceOutcomeSample {
            btc_price_usd: bpair.observed,
            outcome: dpair.observed / scenario_d0,
        });
    }
    let realized_curve =
        bin_conditional_means(&grid, &realized_samples).map_err(ScorecardError::LegacyMatching)?;
    let realized_populated_bin_indices: Vec<usize> = realized_curve
        .bins
        .iter()
        .filter(|b| b.sample_count > 0)
        .map(|b| b.bin_index)
        .collect();
    let legacy_v1_vs_realized =
        compare_binned_conditional_curves(&legacy_curves.difficulty_factor, &realized_curve)
            .map_err(ScorecardError::LegacyMatching)?;
    let v2_hindcast_vs_realized =
        compare_binned_conditional_curves(&hindcast.binned_difficulty_ratio, &realized_curve)
            .map_err(ScorecardError::LegacyMatching)?;
    let three_way_comparison = compute_three_way_comparison(
        &legacy_curves.difficulty_factor,
        &hindcast.binned_difficulty_ratio,
        &realized_curve,
    )?;
    let row9_binned_difficulty_curve = Row9BinnedDifficultyCurveScore {
        realized_sample_count: realized_samples.len(),
        realized_populated_bin_indices,
        realized_curve,
        legacy_v1_vs_realized,
        v2_hindcast_vs_realized,
        three_way_comparison,
    };

    // === Row 10: Miner capitulation curves & SEC XBRL filing contrasts ===
    let mut miner_curve_contrasts = Vec::with_capacity(LegacyNamedMiner::ALL.len());
    for &(miner, cohort_index) in &policy.legacy_miner_cohort_indices {
        let leg_curve = legacy_curves
            .miner_capitulation
            .get(&miner)
            .ok_or_else(|| ScorecardError::InvalidPolicy {
                detail: format!("missing legacy capitulation curve for `{miner}`"),
            })?;
        let v2_cohort = hindcast
            .binned_cohort_capitulation
            .get(cohort_index)
            .ok_or_else(|| ScorecardError::InvalidPolicy {
                detail: format!("cohort index {cohort_index} missing from hindcast output"),
            })?;
        miner_curve_contrasts.push(LegacyMinerCohortCurveContrast {
            miner,
            cohort_index,
            cohort_id: v2_cohort.cohort_id.clone(),
            permanent_insolvency_vs_legacy: compare_binned_conditional_curves(
                &v2_cohort.permanent_insolvency_curve,
                leg_curve,
            )
            .map_err(ScorecardError::LegacyMatching)?,
            inactive_hashrate_fraction_vs_legacy: compare_binned_conditional_curves(
                &v2_cohort.inactive_hashrate_fraction_curve,
                leg_curve,
            )
            .map_err(ScorecardError::LegacyMatching)?,
        });
    }

    let mut period_evaluations = Vec::with_capacity(policy.row10_filing_period_end_dates_utc.len());
    for pdate in &policy.row10_filing_period_end_dates_utc {
        let mark_btc_usd = *btc_mark_by_date.get(pdate.as_str()).ok_or_else(|| {
            ScorecardError::MissingActiveObservation {
                context: String::from("row10_btc_mark"),
                key: pdate.clone(),
            }
        })?;
        let mark_bin_index = match grid
            .classify_price(mark_btc_usd)
            .map_err(ScorecardError::LegacyMatching)?
        {
            PriceBinPlacement::InBin(idx) => idx,
            other => {
                return Err(ScorecardError::InvalidPolicy {
                    detail: format!(
                        "Row 10 mark price {mark_btc_usd} on `{pdate}` placed outside grid: {other:?}"
                    ),
                });
            }
        };

        let mut leg_scores = Vec::with_capacity(policy.legacy_miner_cohort_indices.len());
        let mut v2_ins_curve_scores = Vec::with_capacity(policy.legacy_miner_cohort_indices.len());
        let mut v2_inact_curve_scores =
            Vec::with_capacity(policy.legacy_miner_cohort_indices.len());
        let mut leg_populated = true;
        let mut v2_ins_populated = true;
        let mut v2_inact_populated = true;

        let day_idx = *day_index_by_date.get(pdate.as_str()).ok_or_else(|| {
            ScorecardError::MissingActiveObservation {
                context: String::from("row10_date_matched_day"),
                key: pdate.clone(),
            }
        })?;
        let mut v2_dm_ins_scores = Vec::with_capacity(policy.legacy_miner_cohort_indices.len());
        let mut v2_dm_inact_scores = Vec::with_capacity(policy.legacy_miner_cohort_indices.len());

        for &(miner, cohort_index) in &policy.legacy_miner_cohort_indices {
            if let Some(m) = legacy_curves
                .miner_capitulation
                .get(&miner)
                .and_then(|c| c.bins.get(mark_bin_index))
                .and_then(|b| b.conditional_mean)
            {
                leg_scores.push((miner, m));
            } else {
                leg_populated = false;
            }
            let cc = hindcast
                .binned_cohort_capitulation
                .get(cohort_index)
                .ok_or_else(|| ScorecardError::TamperedProvenance {
                    detail: format!(
                        "cohort index {cohort_index} missing from binned_cohort_capitulation"
                    ),
                })?;
            if let Some(m) = cc
                .permanent_insolvency_curve
                .bins
                .get(mark_bin_index)
                .and_then(|b| b.conditional_mean)
            {
                v2_ins_curve_scores.push((miner, m));
            } else {
                v2_ins_populated = false;
            }
            if let Some(m) = cc
                .inactive_hashrate_fraction_curve
                .bins
                .get(mark_bin_index)
                .and_then(|b| b.conditional_mean)
            {
                v2_inact_curve_scores.push((miner, m));
            } else {
                v2_inact_populated = false;
            }

            let daily_day =
                hindcast
                    .daily
                    .get(day_idx)
                    .ok_or_else(|| ScorecardError::TamperedProvenance {
                        detail: format!("missing hindcast day index {day_idx}"),
                    })?;
            let daily_cohort = daily_day.cohorts.get(cohort_index).ok_or_else(|| {
                ScorecardError::TamperedProvenance {
                    detail: format!(
                        "missing cohort index {cohort_index} on `{}`",
                        daily_day.date_utc
                    ),
                }
            })?;
            let installed = verified_scenario
                .config
                .engine2_miners
                .cohorts
                .get(cohort_index)
                .ok_or_else(|| ScorecardError::InvalidPolicy {
                    detail: format!("missing scenario cohort index {cohort_index}"),
                })?
                .installed_hashrate_ehs;
            let inactive_frac =
                inactive_hashrate_fraction(daily_cohort.active_hashrate_ehs.point_mean, installed);
            v2_dm_ins_scores.push((miner, daily_cohort.permanently_insolvent_fraction));
            v2_dm_inact_scores.push((miner, inactive_frac));
        }

        let legacy_v1_at_mark = if leg_populated {
            PriceBinAtMarkStatus::Evaluated(
                match_legacy_miners_to_released_filings(
                    &leg_scores,
                    &eval_t3_filings,
                    pdate,
                    evaluation_as_of_ms,
                    Some(mark_btc_usd),
                )
                .map_err(ScorecardError::LegacyMatching)?,
            )
        } else {
            PriceBinAtMarkStatus::UnpopulatedMarkBin {
                bin_index: mark_bin_index,
                mark_btc_usd,
            }
        };
        let v2_insolvency_curve_at_mark = if v2_ins_populated {
            PriceBinAtMarkStatus::Evaluated(
                match_legacy_miners_to_released_filings(
                    &v2_ins_curve_scores,
                    &eval_t3_filings,
                    pdate,
                    evaluation_as_of_ms,
                    Some(mark_btc_usd),
                )
                .map_err(ScorecardError::LegacyMatching)?,
            )
        } else {
            PriceBinAtMarkStatus::UnpopulatedMarkBin {
                bin_index: mark_bin_index,
                mark_btc_usd,
            }
        };
        let v2_inactive_curve_at_mark = if v2_inact_populated {
            PriceBinAtMarkStatus::Evaluated(
                match_legacy_miners_to_released_filings(
                    &v2_inact_curve_scores,
                    &eval_t3_filings,
                    pdate,
                    evaluation_as_of_ms,
                    Some(mark_btc_usd),
                )
                .map_err(ScorecardError::LegacyMatching)?,
            )
        } else {
            PriceBinAtMarkStatus::UnpopulatedMarkBin {
                bin_index: mark_bin_index,
                mark_btc_usd,
            }
        };
        let v2_date_matched_insolvency = match_legacy_miners_to_released_filings(
            &v2_dm_ins_scores,
            &eval_t3_filings,
            pdate,
            evaluation_as_of_ms,
            Some(mark_btc_usd),
        )
        .map_err(ScorecardError::LegacyMatching)?;
        let v2_date_matched_inactive_fraction = match_legacy_miners_to_released_filings(
            &v2_dm_inact_scores,
            &eval_t3_filings,
            pdate,
            evaluation_as_of_ms,
            Some(mark_btc_usd),
        )
        .map_err(ScorecardError::LegacyMatching)?;

        period_evaluations.push(Row10PeriodFilingEvaluation {
            period_end_date_utc: pdate.clone(),
            mark_btc_usd,
            mark_bin_index,
            legacy_v1_at_mark,
            v2_insolvency_curve_at_mark,
            v2_inactive_curve_at_mark,
            v2_date_matched_insolvency,
            v2_date_matched_inactive_fraction,
        });
    }
    let row10_miner_capitulation = Row10MinerCapitulationScore {
        miner_curve_contrasts,
        period_evaluations,
    };

    // === Row 11: Pool concentration, legacy perturbations, and BIP-110 signaling ===
    let t4_hhi_lb_obs: Vec<ReleasedObservation<String>> = eval_t4
        .daily_pool_snapshots
        .iter()
        .map(|s| s.released_hhi_lower_bound_observation())
        .collect();
    let t4_hhi_ub_obs: Vec<ReleasedObservation<String>> = eval_t4
        .daily_pool_snapshots
        .iter()
        .map(|s| s.released_hhi_upper_bound_observation())
        .collect();
    let t4_nc_obs: Vec<ReleasedObservation<String>> = eval_t4
        .daily_pool_snapshots
        .iter()
        .map(|s| s.released_nakamoto_coefficient_51_observation())
        .collect();

    let mut r11_lb_fc = Vec::with_capacity(hindcast.daily.len());
    let mut r11_ub_fc = Vec::with_capacity(hindcast.daily.len());
    let mut r11_nc_fc = Vec::with_capacity(hindcast.daily.len());
    for d in &hindcast.daily {
        if let Some(lb) = d.governance.hhi_entity_lb {
            r11_lb_fc.push(KeyedForecast {
                key: d.date_utc.clone(),
                point: lb.point_mean,
                quantiles: lb.quantiles,
            });
        }
        if let Some(ub) = d.governance.hhi_entity_ub {
            r11_ub_fc.push(KeyedForecast {
                key: d.date_utc.clone(),
                point: ub.point_mean,
                quantiles: ub.quantiles,
            });
        }
        if let Some(nc) = d.governance.nakamoto_coefficient_51 {
            r11_nc_fc.push(KeyedForecast {
                key: d.date_utc.clone(),
                point: nc.point_mean,
                quantiles: nc.quantiles,
            });
        }
    }
    let r11_lb_present =
        align_released_observations(&r11_lb_fc, &t4_hhi_lb_obs, evaluation_as_of_ms).map_err(
            |source| ScorecardError::Alignment {
                context: String::from("row11_hhi_entity_lb"),
                source,
            },
        )?;
    let r11_ub_present =
        align_released_observations(&r11_ub_fc, &t4_hhi_ub_obs, evaluation_as_of_ms).map_err(
            |source| ScorecardError::Alignment {
                context: String::from("row11_hhi_entity_ub"),
                source,
            },
        )?;
    let r11_nc_present = align_released_observations(&r11_nc_fc, &t4_nc_obs, evaluation_as_of_ms)
        .map_err(|source| ScorecardError::Alignment {
        context: String::from("row11_nakamoto_coefficient_51"),
        source,
    })?;
    let r11_lb_map: BTreeMap<&str, Option<ForecastPair>> = r11_lb_fc
        .iter()
        .zip(r11_lb_present)
        .map(|(fc, pair)| (fc.key.as_str(), pair))
        .collect();
    let r11_ub_map: BTreeMap<&str, Option<ForecastPair>> = r11_ub_fc
        .iter()
        .zip(r11_ub_present)
        .map(|(fc, pair)| (fc.key.as_str(), pair))
        .collect();
    let r11_nc_map: BTreeMap<&str, Option<ForecastPair>> = r11_nc_fc
        .iter()
        .zip(r11_nc_present)
        .map(|(fc, pair)| (fc.key.as_str(), pair))
        .collect();
    let r11_lb_aligned: Vec<Option<ForecastPair>> = daily_dates
        .iter()
        .map(|&d| r11_lb_map.get(d).copied().flatten())
        .collect();
    let r11_ub_aligned: Vec<Option<ForecastPair>> = daily_dates
        .iter()
        .map(|&d| r11_ub_map.get(d).copied().flatten())
        .collect();
    let r11_nc_aligned: Vec<Option<ForecastPair>> = daily_dates
        .iter()
        .map(|&d| r11_nc_map.get(d).copied().flatten())
        .collect();

    let conc_ci_if_verified =
        |eval: &CalendarSeriesEvaluation,
         aligned: &[Option<ForecastPair>],
         ctx: &str|
         -> Result<Option<ConcentrationBootstrapConfidenceIntervals>, ScorecardError> {
            if matches!(eval.inference, CadenceInferenceReport::Verified { .. }) {
                let pairs: Vec<ForecastPair> = aligned.iter().filter_map(|p| *p).collect();
                let cis = stationary_bootstrap_forecast_cis(
                    &pairs,
                    policy.bootstrap_daily,
                    policy.bootstrap_ci_alpha,
                    ctx,
                )?;
                Ok(Some(ConcentrationBootstrapConfidenceIntervals {
                    rmse: cis.rmse,
                    mean_pinball: cis.mean_pinball,
                }))
            } else {
                Ok(None)
            }
        };

    let full_hhi_lb = evaluate_daily_series(
        &daily_dates,
        &r11_lb_aligned,
        policy.hac_max_lag_daily,
        policy.bootstrap_daily,
        "row11_full_hhi_entity_lb",
    )?;
    let full_hhi_lb_ci =
        conc_ci_if_verified(&full_hhi_lb, &r11_lb_aligned, "row11_full_hhi_lb_ci")?;
    let full_hhi_ub = evaluate_daily_series(
        &daily_dates,
        &r11_ub_aligned,
        policy.hac_max_lag_daily,
        policy.bootstrap_daily,
        "row11_full_hhi_entity_ub",
    )?;
    let full_hhi_ub_ci =
        conc_ci_if_verified(&full_hhi_ub, &r11_ub_aligned, "row11_full_hhi_ub_ci")?;
    let full_nc = evaluate_daily_series(
        &daily_dates,
        &r11_nc_aligned,
        policy.hac_max_lag_daily,
        policy.bootstrap_daily,
        "row11_full_nakamoto_coefficient_51",
    )?;
    let full_nc_ci = conc_ci_if_verified(&full_nc, &r11_nc_aligned, "row11_full_nc_ci")?;

    let full_window_daily = ConcentrationWindowScores {
        start_date_utc: String::from(start_date_utc),
        end_date_utc: String::from(end_date_utc),
        hhi_entity_lb: full_hhi_lb,
        hhi_entity_lb_bootstrap_ci: full_hhi_lb_ci,
        hhi_entity_ub: full_hhi_ub,
        hhi_entity_ub_bootstrap_ci: full_hhi_ub_ci,
        nakamoto_coefficient_51: full_nc,
        nakamoto_coefficient_51_bootstrap_ci: full_nc_ci,
    };

    let focus_start_idx = *day_index_by_date
        .get(policy.row11_focus_window_start_utc.as_str())
        .ok_or_else(|| ScorecardError::MissingActiveObservation {
            context: String::from("row11_focus_window"),
            key: policy.row11_focus_window_start_utc.clone(),
        })?;
    let focus_end_idx = *day_index_by_date
        .get(policy.row11_focus_window_end_utc.as_str())
        .ok_or_else(|| ScorecardError::MissingActiveObservation {
            context: String::from("row11_focus_window"),
            key: policy.row11_focus_window_end_utc.clone(),
        })?;
    let focus_dates = &daily_dates[focus_start_idx..=focus_end_idx];
    let focus_lag = policy
        .hac_max_lag_daily
        .min(focus_dates.len().saturating_sub(1));
    let focus_lb_slice = &r11_lb_aligned[focus_start_idx..=focus_end_idx];
    let focus_ub_slice = &r11_ub_aligned[focus_start_idx..=focus_end_idx];
    let focus_nc_slice = &r11_nc_aligned[focus_start_idx..=focus_end_idx];

    let focus_hhi_lb = evaluate_daily_series(
        focus_dates,
        focus_lb_slice,
        focus_lag,
        policy.bootstrap_daily,
        "row11_focus_hhi_entity_lb",
    )?;
    let focus_hhi_lb_ci =
        conc_ci_if_verified(&focus_hhi_lb, focus_lb_slice, "row11_focus_hhi_lb_ci")?;
    let focus_hhi_ub = evaluate_daily_series(
        focus_dates,
        focus_ub_slice,
        focus_lag,
        policy.bootstrap_daily,
        "row11_focus_hhi_entity_ub",
    )?;
    let focus_hhi_ub_ci =
        conc_ci_if_verified(&focus_hhi_ub, focus_ub_slice, "row11_focus_hhi_ub_ci")?;
    let focus_nc = evaluate_daily_series(
        focus_dates,
        focus_nc_slice,
        focus_lag,
        policy.bootstrap_daily,
        "row11_focus_nakamoto_coefficient_51",
    )?;
    let focus_nc_ci = conc_ci_if_verified(&focus_nc, focus_nc_slice, "row11_focus_nc_ci")?;

    let focus_window_daily = ConcentrationWindowScores {
        start_date_utc: policy.row11_focus_window_start_utc.clone(),
        end_date_utc: policy.row11_focus_window_end_utc.clone(),
        hhi_entity_lb: focus_hhi_lb,
        hhi_entity_lb_bootstrap_ci: focus_hhi_lb_ci,
        hhi_entity_ub: focus_hhi_ub,
        hhi_entity_ub_bootstrap_ci: focus_hhi_ub_ci,
        nakamoto_coefficient_51: focus_nc,
        nakamoto_coefficient_51_bootstrap_ci: focus_nc_ci,
    };

    // Empirical focus-window aggregate entity block-count distribution
    let (emp_named_counts, emp_residual_count) =
        focus_window_block_counts(&eval_t4.daily_pool_snapshots, policy, evaluation_as_of_ms)?;

    // Initial v2.0 scenario entity attribution
    let e2 = &verified_scenario.config.engine2_miners;
    let e3 = &verified_scenario.config.engine3_pool_governance;
    let init_active_ehs: Vec<f64> = e2
        .cohorts
        .iter()
        .map(|c| c.initial_active_hashrate_ehs())
        .collect();
    let init_pool_shares: Vec<f64> = e3.pools.iter().map(|p| p.nominal_share).collect();
    let v2_init_conc = evaluate_entity_concentration(e2, e3, &init_active_ehs, &init_pool_shares)
        .map_err(|err| ScorecardError::InvalidPolicy {
        detail: format!("failed to evaluate initial v2.0 entity concentration: {err}"),
    })?;

    let empirical_focus_perturbation_match = evaluate_perturbation_series(
        &legacy_v1.hashrate_concentration,
        &emp_named_counts,
        emp_residual_count,
        ShareInputKind::UnnormalizedCounts,
    )?;
    let v2_initial_perturbation_match = evaluate_perturbation_series(
        &legacy_v1.hashrate_concentration,
        &v2_init_conc.named_entity_shares,
        v2_init_conc.residual_entity_share,
        ShareInputKind::AlreadyNormalizedEngineOutput,
    )?;

    // Post-cutoff BIP-110 signaling windows
    let epoch_by_start_height: BTreeMap<u32, &ConsensusEpochRecord> = eval_consensus
        .epochs
        .iter()
        .map(|e| (e.start_height, e))
        .collect();
    let period_blocks = policy.consensus_replay_policy.bip110_params.period_blocks;
    let mut bip110_windows = Vec::new();
    let mut bip110_pairs = Vec::new();
    for win in &eval_consensus.evaluated_bip110_windows {
        let epoch = epoch_by_start_height
            .get(&win.start_height)
            .ok_or_else(|| ScorecardError::EpochBoundaryMismatch {
                detail: format!(
                    "BIP-110 window start_height {} missing from Table 1 epochs",
                    win.start_height
                ),
            })?;
        let as_of_ms = parse_rfc3339_utc_ms(&epoch.as_of_utc)?;
        if outside_release_window(as_of_ms, origin_cutoff_ms, evaluation_as_of_ms) {
            continue;
        }
        let completion_date_utc = &epoch.as_of_utc[..10];
        let day_idx = *day_index_by_date.get(completion_date_utc).ok_or_else(|| {
            ScorecardError::MissingActiveObservation {
                context: String::from("row11_bip110_completion_day"),
                key: String::from(completion_date_utc),
            }
        })?;
        let (lo, hi) = clopper_pearson_binomial_ci(
            win.signaling_blocks,
            period_blocks,
            policy.binomial_ci_alpha,
            policy.binomial_ci_abs_tol,
            policy.max_binomial_window_blocks,
        )?;
        let v2_sig = hindcast
            .daily
            .get(day_idx)
            .ok_or_else(|| ScorecardError::TamperedProvenance {
                detail: format!("BIP-110 day index {day_idx} out of bounds"),
            })?
            .governance
            .window_signaling_share;
        bip110_pairs.push(ForecastPair {
            observed: win.signaling_share,
            point: v2_sig.point_mean,
            quantiles: v2_sig.quantiles,
        });
        bip110_windows.push(Bip110WindowSignalingResult {
            epoch_index: epoch.epoch_index,
            start_height: win.start_height,
            end_height: win.end_height,
            completion_date_utc: String::from(completion_date_utc),
            deployment_state: win.deployment_state,
            chain_valid_under_bip110: win.chain_valid_under_bip110,
            signaling_blocks: win.signaling_blocks,
            period_blocks,
            signaling_share: win.signaling_share,
            clopper_pearson_lower: lo,
            clopper_pearson_upper: hi,
            legacy_v1_signaling_share: None,
            v2_window_signaling_share: v2_sig,
        });
    }
    let bip110_window_scores =
        score_forecasts(&bip110_pairs).map_err(|source| ScorecardError::Scoring {
            context: String::from("row11_bip110_window_scores"),
            source,
        })?;
    let focus_days = hindcast
        .daily
        .get(focus_start_idx..=focus_end_idx)
        .ok_or_else(|| ScorecardError::InvalidPolicy {
            detail: String::from("Row 11 focus window indices out of bounds"),
        })?;
    let focus_sig_slots: Vec<UtcDailyGridSlot<&str>> = focus_days
        .iter()
        .map(|d| UtcDailyGridSlot {
            date_utc: d.date_utc.as_str(),
            loss: Some(d.governance.window_signaling_share.point_mean),
        })
        .collect();
    let focus_sig_verified =
        verify_utc_daily_cadence(&focus_sig_slots).map_err(|source| ScorecardError::Cadence {
            context: String::from("row11_focus_window_v2_signaling"),
            source,
        })?;
    let focus_window_v2_signaling_bootstrap_se =
        stationary_bootstrap_cadence_mean_se(&focus_sig_verified, policy.bootstrap_daily).map_err(
            |source| ScorecardError::Inference {
                context: String::from("row11_focus_window_v2_signaling"),
                source,
            },
        )?;
    let full_sig_values: Vec<f64> = hindcast
        .daily
        .iter()
        .map(|d| d.governance.window_signaling_share.point_mean)
        .collect();
    let full_window_v2_signaling_bootstrap_ci = stationary_bootstrap_mean_ci(
        &full_sig_values,
        policy.bootstrap_daily,
        policy.bootstrap_ci_alpha,
        "row11_full_window_v2_signaling_ci",
    )?;
    let focus_sig_values: Vec<f64> = focus_days
        .iter()
        .map(|d| d.governance.window_signaling_share.point_mean)
        .collect();
    let focus_window_v2_signaling_bootstrap_ci = stationary_bootstrap_mean_ci(
        &focus_sig_values,
        policy.bootstrap_daily,
        policy.bootstrap_ci_alpha,
        "row11_focus_window_v2_signaling_ci",
    )?;
    let row11_pool_concentration_and_bip110 = Row11PoolConcentrationAndBip110Score {
        legacy_calendar_status: LegacyCalendarStatus::not_applicable(),
        full_window_daily,
        focus_window_daily,
        empirical_focus_perturbation_match,
        v2_initial_perturbation_match,
        bip110_windows,
        bip110_window_scores,
        focus_window_v2_signaling_bootstrap_se: normalize_zero(
            focus_window_v2_signaling_bootstrap_se,
        ),
        full_window_v2_signaling_bootstrap_ci,
        focus_window_v2_signaling_bootstrap_ci,
    };

    // === Row 12: Institutional exit cascade windows ===
    let complete_window_count = hindcast.exit_cascade_months.len();
    let omitted_trailing_remainder_days = hindcast.exit_cascade_trailing_remainder_days;
    let mut v2_comb_cands = Vec::with_capacity(complete_window_count);
    let mut v2_etf_cands = Vec::with_capacity(complete_window_count);
    let mut real_pos_cands = Vec::with_capacity(complete_window_count);
    let mut real_signed_cands = Vec::with_capacity(complete_window_count);
    let mut etf_vs_real_pos_pairs = Vec::with_capacity(complete_window_count);
    let mut comb_vs_real_pos_pairs = Vec::with_capacity(complete_window_count);
    let mut etf_monthly_rank_pairs = Vec::with_capacity(complete_window_count);
    let mut etf_cum_rank_pairs = Vec::with_capacity(complete_window_count);
    let mut comb_monthly_rank_pairs = Vec::with_capacity(complete_window_count);
    let mut comb_cum_rank_pairs = Vec::with_capacity(complete_window_count);
    let mut cumulative = CumulativeExits::default();

    for w in &hindcast.exit_cascade_months {
        let ws_day = parse_utc_civil_day(&w.start_date_utc).ok_or_else(|| {
            ScorecardError::InvalidPolicy {
                detail: format!("invalid Row 12 window start date `{}`", w.start_date_utc),
            }
        })?;
        let we_day =
            parse_utc_civil_day(&w.end_date_utc).ok_or_else(|| ScorecardError::InvalidPolicy {
                detail: format!("invalid Row 12 window end date `{}`", w.end_date_utc),
            })?;
        let mut realized = EtfRedemptions::default();
        for d in ws_day..=we_day {
            let idx = *day_index_by_civil_day.get(&d).ok_or_else(|| {
                ScorecardError::MissingActiveObservation {
                    context: String::from("row12_exit_cascade_window"),
                    key: format!("civil day {d}"),
                }
            })?;
            let date_str = hindcast
                .daily
                .get(idx)
                .ok_or_else(|| ScorecardError::TamperedProvenance {
                    detail: format!("Row 12 day index {idx} out of bounds"),
                })?
                .date_utc
                .as_str();
            let t5_row = t5_by_date.get(date_str).ok_or_else(|| {
                ScorecardError::MissingActiveObservation {
                    context: String::from("row12_table5"),
                    key: String::from(date_str),
                }
            })?;
            realized.add_day(t5_row, evaluation_as_of_ms)?;
        }
        let EtfRedemptions {
            positive: real_pos_sum,
            signed: real_signed_sum,
        } = realized;
        let month = u32::try_from(w.month_index).map_err(|_| ScorecardError::InvalidPolicy {
            detail: format!("Row 12 month_index {} overflows u32", w.month_index),
        })?;
        v2_comb_cands.push(ExitCascadeMonthCandidate {
            month,
            outflow_btc: w.combined_exit_btc.point_mean,
        });
        v2_etf_cands.push(ExitCascadeMonthCandidate {
            month,
            outflow_btc: w.etf_redemption_btc.point_mean,
        });
        real_pos_cands.push(ExitCascadeMonthCandidate {
            month,
            outflow_btc: real_pos_sum,
        });
        real_signed_cands.push(ExitCascadeMonthCandidate {
            month,
            outflow_btc: real_signed_sum,
        });
        etf_vs_real_pos_pairs.push(ForecastPair {
            observed: real_pos_sum,
            point: w.etf_redemption_btc.point_mean,
            quantiles: w.etf_redemption_btc.quantiles,
        });
        comb_vs_real_pos_pairs.push(ForecastPair {
            observed: real_pos_sum,
            point: w.combined_exit_btc.point_mean,
            quantiles: w.combined_exit_btc.quantiles,
        });
        cumulative.add_month(
            w.etf_redemption_btc.point_mean,
            w.combined_exit_btc.point_mean,
            real_pos_sum,
        );
        etf_monthly_rank_pairs.push((w.etf_redemption_btc.point_mean, real_pos_sum));
        etf_cum_rank_pairs.push((cumulative.v2_etf, cumulative.realized_positive));
        comb_monthly_rank_pairs.push((w.combined_exit_btc.point_mean, real_pos_sum));
        comb_cum_rank_pairs.push((cumulative.v2_combined, cumulative.realized_positive));
    }

    let tol = policy.legacy_policy.cascade_conservation_abs_tol;
    let v2_combined_exit_vs_legacy = match_institutional_exit_cascade_months(
        &legacy_v1.institutional_exit_cascade,
        &legacy_v1.institutional_exit_risk,
        &v2_comb_cands,
        tol,
    )
    .map_err(ScorecardError::LegacyMatching)?;
    let v2_etf_redemption_vs_legacy = match_institutional_exit_cascade_months(
        &legacy_v1.institutional_exit_cascade,
        &legacy_v1.institutional_exit_risk,
        &v2_etf_cands,
        tol,
    )
    .map_err(ScorecardError::LegacyMatching)?;
    let realized_positive_etf_vs_legacy = match_institutional_exit_cascade_months(
        &legacy_v1.institutional_exit_cascade,
        &legacy_v1.institutional_exit_risk,
        &real_pos_cands,
        tol,
    )
    .map_err(ScorecardError::LegacyMatching)?;
    let realized_signed_etf_vs_legacy = match_institutional_exit_cascade_months(
        &legacy_v1.institutional_exit_cascade,
        &legacy_v1.institutional_exit_risk,
        &real_signed_cands,
        tol,
    )
    .map_err(ScorecardError::LegacyMatching)?;

    let v2_etf_vs_realized_positive_scores =
        score_forecasts(&etf_vs_real_pos_pairs).map_err(|source| ScorecardError::Scoring {
            context: String::from("row12_v2_etf_vs_realized_positive"),
            source,
        })?;
    let v2_combined_vs_realized_positive_scores = score_forecasts(&comb_vs_real_pos_pairs)
        .map_err(|source| ScorecardError::Scoring {
            context: String::from("row12_v2_combined_vs_realized_positive"),
            source,
        })?;
    let row12_compliance_exit_cascade = Row12ComplianceExitCascadeScore {
        complete_window_count,
        omitted_trailing_remainder_days,
        v2_combined_exit_vs_legacy,
        v2_etf_redemption_vs_legacy,
        realized_positive_etf_vs_legacy,
        realized_signed_etf_vs_legacy,
        v2_etf_vs_realized_positive_scores,
        v2_etf_vs_realized_positive_monthly_spearman: spearman_rank_agreement(
            &etf_monthly_rank_pairs,
        )
        .map_err(|source| ScorecardError::Rank {
            context: String::from("row12_etf_monthly_spearman"),
            source,
        })?,
        v2_etf_vs_realized_positive_cumulative_spearman: spearman_rank_agreement(
            &etf_cum_rank_pairs,
        )
        .map_err(|source| ScorecardError::Rank {
            context: String::from("row12_etf_cumulative_spearman"),
            source,
        })?,
        v2_combined_vs_realized_positive_scores,
        v2_combined_vs_realized_positive_monthly_spearman: spearman_rank_agreement(
            &comb_monthly_rank_pairs,
        )
        .map_err(|source| ScorecardError::Rank {
            context: String::from("row12_combined_monthly_spearman"),
            source,
        })?,
        v2_combined_vs_realized_positive_cumulative_spearman: spearman_rank_agreement(
            &comb_cum_rank_pairs,
        )
        .map_err(|source| ScorecardError::Rank {
            context: String::from("row12_combined_cumulative_spearman"),
            source,
        })?,
    };

    let mut report = Table3ScorecardReport {
        scenario_id: hindcast.scenario_id.clone(),
        config_sha256: hindcast.provenance.config_sha256.clone(),
        effective_config_sha256: hindcast.effective_config_sha256.clone(),
        effective_policy_sha256: hindcast.effective_policy_sha256.clone(),
        scorecard_policy_sha256: policy.effective_scorecard_policy_sha256(),
        calibration_manifest_sha256: hindcast.provenance.dataset_manifest_sha256.clone(),
        evaluation_manifest_sha256: eval_manifest.manifest_sha256,
        cftc_cot_manifest_sha256: cftc_manifest.manifest_sha256,
        legacy_provenance_sha256: legacy_v1.provenance_sha256,
        evaluation_as_of_utc: policy.evaluation_as_of_utc.clone(),
        hindcast_provenance: hindcast.provenance.clone(),
        conditioning_provenance: rebuilt_prov,
        crate_version: String::from(crate::crate_version()),
        target_triple: String::from(crate::crate_target_triple()),
        bootstrap_ci_alpha: policy.bootstrap_ci_alpha,
        max_bootstrap_replications: policy.max_bootstrap_replications,
        bootstrap_daily: policy.bootstrap_daily,
        bootstrap_sessions: policy.bootstrap_sessions,
        bootstrap_epochs: policy.bootstrap_epochs,
        bootstrap_cftc_weeks: policy.bootstrap_cftc_weeks,
        hac_max_lag_daily: policy.hac_max_lag_daily,
        hac_max_lag_sessions: policy.hac_max_lag_sessions,
        hac_max_lag_epochs: policy.hac_max_lag_epochs,
        hac_max_lag_cftc_weeks: policy.hac_max_lag_cftc_weeks,
        row1_spot_btc,
        row2_hashrate_and_difficulty,
        row3_epoch_duration,
        row4_fee_and_feerate,
        row5_ai_equity_spread,
        row6_spot_etf_redemption,
        row7_cme_basis_and_unwind,
        row8_corporate_treasury,
        row9_binned_difficulty_curve,
        row10_miner_capitulation,
        row11_pool_concentration_and_bip110,
        row12_compliance_exit_cascade,
        scorecard_digest_sha256: String::new(),
    };
    report.scorecard_digest_sha256 = compute_report_digest(&report);
    Ok(report)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::consensus::{Bip54TimewarpPolicy, Bip110DeploymentParams, PowConsensusParams};
    use crate::dataset::DatasetVerificationPolicy;

    fn sample_policy() -> Table3ScorecardPolicy {
        Table3ScorecardPolicy {
            evaluation_manifest_rel_path: String::from(
                "data/empirical-m3-eval-20261206-r2-manifest.json",
            ),
            cftc_cot_manifest_rel_path: String::from(
                "data/empirical-cftc-cot-m3-eval-20261206-manifest.json",
            ),
            evaluation_as_of_utc: String::from("2026-12-06T23:59:59Z"),
            consensus_replay_policy: ConsensusReplayVerificationPolicy {
                dataset_policy: DatasetVerificationPolicy {
                    max_json_depth: 32,
                    signaling_share_abs_tol: 1.0e-6,
                },
                pow_params: PowConsensusParams {
                    pow_limit_nbits: 0x1d00_ffff,
                    target_timespan_seconds: 1_209_600,
                    retarget_interval_blocks: 2016,
                    min_timespan_divisor: 4,
                    max_timespan_multiplier: 4,
                    no_retargeting: false,
                    bip54_timewarp: Some(Bip54TimewarpPolicy {
                        max_period_start_backwarp_seconds: 7200,
                        enforce_period_end_monotonicity: true,
                    }),
                    bip94_boundary_grace_seconds: Some(600),
                },
                bip110_params: Bip110DeploymentParams {
                    period_blocks: 2016,
                    started_start_height: 927_360,
                    lock_in_threshold_blocks: 1109,
                    max_activation_height: 965_664,
                    active_duration_blocks: 52_416,
                    version_top_bits_mask: 0xe000_0000,
                    version_top_bits_expected: 0x2000_0000,
                    signal_bit: 4,
                },
                difficulty_rel_tol: 1.0e-15,
                activation_threshold_abs_tol: 1.0e-6,
            },
            legacy_policy: LegacyV1VerificationPolicy {
                provenance_rel_path: String::from("legacy/PROVENANCE.md"),
                cascade_conservation_abs_tol: 1.0e-4,
            },
            hac_max_lag_daily: 14,
            hac_max_lag_sessions: 10,
            hac_max_lag_epochs: 4,
            hac_max_lag_cftc_weeks: 4,
            bootstrap_daily: StationaryBootstrap {
                mean_block_length: 14,
                replications: 64,
                seed: [1_u8; 32],
            },
            bootstrap_sessions: StationaryBootstrap {
                mean_block_length: 10,
                replications: 64,
                seed: [2_u8; 32],
            },
            bootstrap_epochs: StationaryBootstrap {
                mean_block_length: 3,
                replications: 64,
                seed: [3_u8; 32],
            },
            bootstrap_cftc_weeks: StationaryBootstrap {
                mean_block_length: 4,
                replications: 64,
                seed: [4_u8; 32],
            },
            bootstrap_ci_alpha: 0.05,
            max_bootstrap_replications: 100_000,
            ai_pivot_tickers: vec![
                MinerTicker::Cifr,
                MinerTicker::Corz,
                MinerTicker::Hut,
                MinerTicker::Iren,
                MinerTicker::Wulf,
            ],
            pure_play_tickers: vec![
                MinerTicker::Bitf,
                MinerTicker::Clsk,
                MinerTicker::Mara,
                MinerTicker::Riot,
            ],
            treasury_entity_ciks: vec![(String::from("mstr-strategy"), String::from("0001050446"))],
            legacy_miner_cohort_indices: vec![
                (LegacyNamedMiner::Wulf, 1),
                (LegacyNamedMiner::Cifr, 1),
                (LegacyNamedMiner::Corz, 1),
                (LegacyNamedMiner::Mara, 0),
                (LegacyNamedMiner::Riot, 0),
                (LegacyNamedMiner::Clsk, 0),
            ],
            row10_filing_period_end_dates_utc: vec![
                String::from("2026-03-31"),
                String::from("2026-06-30"),
                String::from("2026-09-30"),
            ],
            row11_focus_window_start_utc: String::from("2026-08-01"),
            row11_focus_window_end_utc: String::from("2026-08-31"),
            binomial_ci_alpha: 0.05,
            binomial_ci_abs_tol: 1.0e-12,
            max_binomial_window_blocks: 4096,
            baseline_difficulty_rel_tol: 1.0e-12,
        }
    }

    #[test]
    fn calibration_and_experiment_pins_fail_independently() -> Result<(), ScorecardError> {
        let cal = VerifiedDatasetManifest {
            manifest_id: "calibration".into(),
            manifest_version: "0.1.0".into(),
            dataset_mode: DatasetMode::Empirical,
            cutoff_utc: "2026-02-17T23:59:59Z".into(),
            manifest_sha256: "a".repeat(64),
            sources: Vec::new(),
        };
        let eval = VerifiedDatasetManifest {
            manifest_id: "evaluation".into(),
            cutoff_utc: "2026-12-06T23:59:59Z".into(),
            manifest_sha256: "b".repeat(64),
            ..cal.clone()
        };
        let pin = &cal.manifest_sha256;
        check_calibration_pin(&cal, pin, &cal)?;
        let wrong_digest = VerifiedDatasetManifest {
            manifest_sha256: eval.manifest_sha256.clone(),
            ..cal.clone()
        };
        let wrong_cutoff = VerifiedDatasetManifest {
            cutoff_utc: eval.cutoff_utc.clone(),
            ..cal.clone()
        };
        for (scenario_pin, verified) in [
            (&eval.manifest_sha256, &cal),
            (pin, &wrong_digest),
            (pin, &wrong_cutoff),
        ] {
            assert!(matches!(
                check_calibration_pin(&cal, scenario_pin, verified),
                Err(ScorecardError::TamperedProvenance { .. })
            ));
        }

        let start = "2026-02-18";
        let end = "2026-12-06";
        let expected = Regime2ExperimentBoundary {
            expected_calibration_manifest_sha256: pin.clone(),
            expected_evaluation_manifest_sha256: eval.manifest_sha256.clone(),
            expected_origin_cutoff_utc: cal.cutoff_utc.clone(),
            expected_start_date_utc: start.into(),
            expected_end_date_utc: end.into(),
        };
        check_experiment_boundary(&expected, &cal, &eval, start, end)?;
        for (calibration, evaluation, first, last) in [
            (&wrong_digest, &eval, start, end),
            (&cal, &cal, start, end),
            (&wrong_cutoff, &eval, start, end),
            (&cal, &eval, "2026-02-19", end),
            (&cal, &eval, start, "2026-12-05"),
        ] {
            assert!(matches!(
                check_experiment_boundary(&expected, calibration, evaluation, first, last),
                Err(ScorecardError::TamperedProvenance { .. })
            ));
        }
        Ok(())
    }

    #[test]
    fn evaluation_clock_is_open_at_origin_and_closed_at_both_manifest_cutoffs()
    -> Result<(), ScorecardError> {
        let origin = "2026-02-17T23:59:59Z";
        let as_of = "2026-12-05T23:59:59Z";
        let later = "2026-12-06T23:59:59Z";
        let bounds = (parse_rfc3339_utc_ms(origin)?, parse_rfc3339_utc_ms(as_of)?);
        for cutoff in [as_of, later] {
            assert_eq!(
                check_evaluation_clock(origin, as_of, cutoff, cutoff)?,
                bounds
            );
        }
        for (eval, manifest, cftc, reason) in [
            (origin, later, later, "must precede"),
            (later, as_of, later, "evaluation manifest"),
            (later, later, as_of, "CFTC manifest"),
        ] {
            assert!(
                matches!(check_evaluation_clock(origin, eval, manifest, cftc),
                Err(ScorecardError::CausalBoundaryViolation { detail }) if detail.contains(reason))
            );
        }
        for (release, outside) in [(9, true), (10, true), (11, false), (20, false), (21, true)] {
            assert_eq!(outside_release_window(release, 10, 20), outside);
        }
        Ok(())
    }

    #[test]
    fn filing_dates_and_focus_window_include_both_schedule_endpoints() -> Result<(), ScorecardError>
    {
        let mut policy = sample_policy();
        let start = "2026-08-01";
        let end = "2026-08-31";
        policy.row10_filing_period_end_dates_utc = vec![start.into(), end.into()];
        policy.row11_focus_window_start_utc = start.into();
        policy.row11_focus_window_end_utc = end.into();
        let check = |p: &Table3ScorecardPolicy| {
            check_scorecard_dates(start, end, "2026-07-31T23:59:59Z", p)
        };
        let (first, last, origin) = check(&policy)?;
        assert_eq!((first - origin, last - first), (1, 30));
        for date in ["2026-07-31", "2026-09-01"] {
            let mut bad = policy.clone();
            bad.row10_filing_period_end_dates_utc = vec![date.into()];
            assert!(
                matches!(check(&bad), Err(ScorecardError::InvalidPolicy { detail }) if detail.contains("Row 10"))
            );
        }
        for (first, last) in [("2026-07-31", end), (start, "2026-09-01")] {
            let mut bad = policy.clone();
            bad.row11_focus_window_start_utc = first.into();
            bad.row11_focus_window_end_utc = last.into();
            assert!(
                matches!(check(&bad), Err(ScorecardError::InvalidPolicy { detail }) if detail.contains("Row 11"))
            );
        }
        Ok(())
    }

    #[test]
    fn completed_epoch_ordinals_and_retarget_tolerance_are_exact() -> Result<(), ScorecardError> {
        assert_eq!(epoch_ordinal(464, 464), 1);
        assert_eq!(epoch_ordinal(467, 464), 4);
        for predicted in [7.0, 9.0] {
            check_retarget_difficulty(464, predicted, 465, 8.0, 0.125)?;
            assert!(
                matches!(check_retarget_difficulty(464, predicted, 465, 8.0, 0.125_f64.next_down()),
                Err(ScorecardError::EpochBoundaryMismatch { detail }) if detail.contains("rel_err=0.125"))
            );
        }
        Ok(())
    }

    #[test]
    fn spread_uses_separate_cohort_means_and_inactivity_uses_installed_capacity() {
        let ai = [vec![Some(0.25)], vec![Some(0.5)]];
        let pure = [vec![Some(0.5)], vec![Some(0.125)], vec![Some(-0.25)]];
        assert_eq!(realized_equity_spread(&ai, &pure, 0), 0.25);
        assert_eq!(realized_equity_spread(&pure, &ai, 0), -0.25);
        assert_eq!(inactive_hashrate_fraction(3.0, 8.0), 0.625);
        assert_eq!(inactive_hashrate_fraction(0.0, 0.0), 0.0);
        assert_eq!(inactive_hashrate_fraction(0.0, 8.0), 1.0);
        assert_eq!(inactive_hashrate_fraction(9.0, 8.0), 0.0);
    }

    #[test]
    fn focus_blocks_include_released_endpoints_and_sum_residuals() -> Result<(), ScorecardError> {
        let policy = sample_policy();
        let pool = |id: &str, residual, blocks| crate::dataset_series::PoolShareRecord {
            pool_id: id.into(),
            beneficial_entity_id: id.into(),
            is_residual_bucket: residual,
            blocks_mined: blocks,
            pool_block_share: f64::from(blocks) / 8.0,
            template_protocol: None,
        };
        let snap = |date: &str, released_at_ms, height| DailyPoolSnapshotRecord {
            date_utc: date.into(),
            released_at_ms,
            block_height_start: height,
            block_height_end: height + 7,
            total_blocks: 8,
            pools: vec![pool("named", false, 6), pool("unknown", true, 2)],
            hhi_entity_lower_bound: 0.5625,
            hhi_entity_upper_bound_disjoint: 0.625,
            hhi_entity_upper_bound: 1.0,
            entity_nakamoto_coefficient_51: Some(1),
            no_entity_majority: false,
        };
        let snapshots = [
            snap("2026-07-31", 10, 0),
            snap("2026-08-01", 20, 8),
            snap("2026-08-31", 30, 16),
            snap("2026-09-01", 40, 24),
        ];
        for (as_of, days) in [(20, 1.0), (29, 1.0), (30, 2.0), (41, 2.0)] {
            let (named, residual) = focus_window_block_counts(&snapshots, &policy, as_of)?;
            assert_eq!(named, BTreeMap::from([("named".into(), days * 6.0)]));
            assert_eq!(residual, days * 2.0);
        }
        assert!(
            matches!(focus_window_block_counts(&snapshots, &policy, 19), Err(ScorecardError::MissingActiveObservation {context, ..}) if context == "row11_focus_window_blocks")
        );
        Ok(())
    }

    #[test]
    fn etf_outflows_keep_signed_and_positive_totals_separate() -> Result<(), ScorecardError> {
        let day = |flow| EtfAndCmeFlowRecord {
            date_utc: "2026-08-03".into(),
            released_at_ms: 20,
            nyse_market_open: true,
            estimated_etf_total_aum_btc: None,
            etf_net_flow_btc: flow,
            etf_net_flow_usd: None,
            cme_market_open: false,
            cme_observation_status: crate::dataset::CmeObservationStatus::NoSettlementSession,
            cme_spot_ref_usd: None,
            cme_front_month_futures_usd: None,
            cme_front_month_days_to_expiry: None,
            cme_annualized_basis_pct: None,
            cme_settlement_visible_cftc_oi_btc: None,
            cme_settlement_oi_step_change_btc: None,
        };
        let mut realized = EtfRedemptions::default();
        assert!(
            matches!(realized.add_day(&day(Some(-8.0)), 19), Err(ScorecardError::MissingActiveObservation {context, ..}) if context == "row12_table5_unreleased")
        );
        assert!(
            matches!(realized.add_day(&day(None), 20), Err(ScorecardError::MissingActiveObservation {context, ..}) if context == "row12_etf_net_flow_btc")
        );
        realized.add_day(
            &EtfAndCmeFlowRecord {
                nyse_market_open: false,
                ..day(None)
            },
            20,
        )?;
        for (flow, positive, signed) in [(-8.0, 8.0, 8.0), (3.0, 0.0, -3.0), (-2.0, 2.0, 2.0)] {
            let r = EtfRedemptions::from_flow(flow);
            assert_eq!((r.positive, r.signed), (positive, signed));
            realized.add_day(&day(Some(flow)), 20)?;
        }
        assert_eq!((realized.positive, realized.signed), (10.0, 7.0));
        let mut cumulative = CumulativeExits::default();
        cumulative.add_month(3.0, 7.0, realized.positive);
        cumulative.add_month(2.0, 4.0, 6.0);
        assert_eq!(
            (
                cumulative.v2_etf,
                cumulative.v2_combined,
                cumulative.realized_positive
            ),
            (5.0, 11.0, 16.0)
        );
        Ok(())
    }

    #[test]
    fn clopper_pearson_closed_forms_symmetry_and_conservative_tails()
    -> Result<(), Box<dyn std::error::Error>> {
        // Exact decimal oracle for (0, 1, 0.05): binary64 0.975 < 39/40, so exact 1 - hi <= 0.025
        // requires hi == 0.975_f64.next_up().
        let (lo_01, hi_01) = clopper_pearson_binomial_ci(0, 1, 0.05, 1.0e-12, 10)?;
        assert_eq!(lo_01, 0.0);
        assert!(hi_01 >= 0.975);
        assert_eq!(hi_01.to_bits(), 0.975_f64.next_up().to_bits());
        assert!(1.0 - hi_01 <= 0.05 / 2.0);

        let (lo0, hi0) = clopper_pearson_binomial_ci(0, 2016, 0.05, 1.0e-12, 4096)?;
        assert_eq!(lo0, 0.0);
        assert!((hi0 - 0.001_828_128_250_711).abs() < 1.0e-12);

        let (lo1, hi1) = clopper_pearson_binomial_ci(1, 2016, 0.05, 1.0e-12, 4096)?;
        assert!((lo1 - 0.000_012_558_357_643).abs() < 1.0e-12);
        assert!((hi1 - 0.002_760_580_427_693).abs() < 1.0e-12);

        let (lon, hin) = clopper_pearson_binomial_ci(2016, 2016, 0.05, 1.0e-12, 4096)?;
        assert_eq!(hin, 1.0);
        assert!((lon - 0.998_171_871_749_289).abs() < 1.0e-12);

        let (lo51, hi51) = clopper_pearson_binomial_ci(51, 2016, 0.05, 1.0e-12, 4096)?;
        let p51 = 51.0 / 2016.0;
        assert!(0.0 <= lo51 && lo51 <= p51 && p51 <= hi51 && hi51 <= 1.0);
        assert!((lo51 - 0.018_892_410_329_533).abs() < 1.0e-12);
        assert!((hi51 - 0.033_128_789_672_096).abs() < 1.0e-12);
        let half = ExtFloat::half_of(0.05);
        assert!(binom_tail_upper_bound(51, 2016, lo51, true).cmp_exact(half) != Ordering::Greater);
        assert!(binom_tail_upper_bound(51, 2016, hi51, false).cmp_exact(half) != Ordering::Greater);

        let (loh, hih) = clopper_pearson_binomial_ci(1008, 2016, 0.05, 1.0e-12, 4096)?;
        assert!((loh - 0.477_939_505_008_791).abs() < 1.0e-12);
        assert!((hih - 0.522_060_494_991_209).abs() < 1.0e-12);
        assert!((loh + hih - 1.0).abs() <= 2.0e-12);

        // Subnormal alpha = 2^-1074: alpha / 2 = 2^-1075 must NOT underflow.
        let sub_alpha = f64::from_bits(1);
        let (lo_sub, hi_sub) = clopper_pearson_binomial_ci(2016, 2016, sub_alpha, 1.0e-12, 4096)?;
        assert_eq!(hi_sub, 1.0);
        // Exact 2^(-1075/2016) = 0.6910039549616174316...
        assert!((lo_sub - 0.691_003_954_961_617_4).abs() < 1.0e-12);
        assert!(
            binom_tail_upper_bound(2016, 2016, lo_sub, true)
                .cmp_exact(ExtFloat::half_of(sub_alpha))
                != Ordering::Greater
        );
        Ok(())
    }

    #[test]
    fn clopper_pearson_sub_ulp_tol_fails_closed() -> Result<(), Box<dyn std::error::Error>> {
        let err = clopper_pearson_binomial_ci(0, 1, 0.05, f64::from_bits(1), 10);
        assert!(matches!(err, Err(ScorecardError::BinomialDomain { .. })));

        // Certified two-sided enclosure regression: k=n=2016, alpha=0.05, abs_tol=1.2e-16.
        // True 60-digit root is 0.9981718717492892806962126190337...; the solver must fail closed
        // with BinomialDomain rather than returning an uncertified binary64 neighbor.
        assert!(matches!(
            clopper_pearson_binomial_ci(2016, 2016, 0.05, 1.2e-16_f64, 4096),
            Err(ScorecardError::BinomialDomain { .. })
        ));
        Ok(())
    }

    #[test]
    fn clopper_pearson_domain_errors() {
        assert!(matches!(
            clopper_pearson_binomial_ci(0, 10, 0.05, 1.0e-12, 0),
            Err(ScorecardError::BinomialDomain { .. })
        ));
        assert!(matches!(
            clopper_pearson_binomial_ci(0, 0, 0.05, 1.0e-12, 10),
            Err(ScorecardError::BinomialDomain { .. })
        ));
        assert!(matches!(
            clopper_pearson_binomial_ci(0, 11, 0.05, 1.0e-12, 10),
            Err(ScorecardError::BinomialDomain { .. })
        ));
        assert!(matches!(
            clopper_pearson_binomial_ci(11, 10, 0.05, 1.0e-12, 10),
            Err(ScorecardError::BinomialDomain { .. })
        ));
        assert!(matches!(
            clopper_pearson_binomial_ci(1, 10, 0.0, 1.0e-12, 10),
            Err(ScorecardError::BinomialDomain { .. })
        ));
        assert!(matches!(
            clopper_pearson_binomial_ci(1, 10, 1.0, 1.0e-12, 10),
            Err(ScorecardError::BinomialDomain { .. })
        ));
        assert!(matches!(
            clopper_pearson_binomial_ci(1, 10, 0.05, 0.0, 10),
            Err(ScorecardError::BinomialDomain { .. })
        ));
        assert!(matches!(
            clopper_pearson_binomial_ci(1, 10, 0.05, 1.0e-5, 10),
            Err(ScorecardError::BinomialDomain { .. })
        ));
    }

    #[test]
    fn policy_validation_matrix_and_digest_sensitivity() {
        let base = sample_policy();
        assert!(base.validate().is_ok());
        let d0 = base.effective_scorecard_policy_sha256();
        assert_eq!(d0.len(), 64);

        let mut p = base.clone();
        p.hac_max_lag_daily += 1;
        assert_ne!(p.effective_scorecard_policy_sha256(), d0);

        let mut bad = base.clone();
        bad.evaluation_manifest_rel_path = String::from("  ");
        assert!(matches!(
            bad.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));

        let mut bad = base.clone();
        bad.cftc_cot_manifest_rel_path = String::from(" data/x.json");
        assert!(matches!(
            bad.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));

        let mut bad = base.clone();
        bad.bootstrap_daily.mean_block_length = 0;
        assert!(matches!(
            bad.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));

        let mut bad = base.clone();
        bad.bootstrap_sessions.replications = 1;
        assert!(matches!(
            bad.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));

        let mut bad = base.clone();
        bad.ai_pivot_tickers.clear();
        assert!(matches!(
            bad.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));

        let mut bad = base.clone();
        bad.pure_play_tickers.clear();
        assert!(matches!(
            bad.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));

        let mut bad = base.clone();
        bad.ai_pivot_tickers.push(MinerTicker::Cifr);
        assert!(matches!(
            bad.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));

        let mut bad = base.clone();
        bad.pure_play_tickers.push(MinerTicker::Mara);
        assert!(matches!(
            bad.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));

        let mut bad = base.clone();
        bad.pure_play_tickers.push(MinerTicker::Wulf);
        assert!(matches!(
            bad.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));

        let mut bad = base.clone();
        bad.treasury_entity_ciks.clear();
        assert!(matches!(
            bad.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));

        let mut bad = base.clone();
        bad.treasury_entity_ciks = vec![(String::from("bad "), String::from("0001050446"))];
        assert!(matches!(
            bad.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));

        let mut bad = base.clone();
        bad.treasury_entity_ciks = vec![(String::from("ok"), String::from("12345"))];
        assert!(matches!(
            bad.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));

        let mut bad = base.clone();
        bad.treasury_entity_ciks
            .push((String::from("ok2"), String::from("0001050446")));
        assert!(matches!(
            bad.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));

        let mut bad = base.clone();
        bad.treasury_entity_ciks
            .push((String::from("mstr-strategy"), String::from("0009999999")));
        assert!(matches!(
            bad.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));

        let mut bad = base.clone();
        bad.legacy_miner_cohort_indices.pop();
        assert!(matches!(
            bad.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));

        let mut bad = base.clone();
        bad.legacy_miner_cohort_indices[5].0 = LegacyNamedMiner::Wulf;
        assert!(matches!(
            bad.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));

        let mut bad = base.clone();
        bad.row10_filing_period_end_dates_utc.clear();
        assert!(matches!(
            bad.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));

        let mut bad = base.clone();
        bad.row10_filing_period_end_dates_utc =
            vec![String::from("2026-06-30"), String::from("2026-03-31")];
        assert!(matches!(
            bad.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));

        let mut bad = base.clone();
        bad.row10_filing_period_end_dates_utc = vec![String::from("2026-02-30")];
        assert!(matches!(
            bad.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));

        let mut bad = base.clone();
        bad.row11_focus_window_start_utc = String::from("2026-09-01");
        bad.row11_focus_window_end_utc = String::from("2026-08-31");
        assert!(matches!(
            bad.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));

        let mut bad = base.clone();
        bad.binomial_ci_alpha = f64::NAN;
        assert!(matches!(
            bad.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));

        let mut bad = base.clone();
        bad.binomial_ci_abs_tol = 1.0e-5;
        assert!(matches!(
            bad.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));

        let mut bad = base.clone();
        bad.max_binomial_window_blocks = 0;
        assert!(matches!(
            bad.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));

        let mut bad = base.clone();
        bad.bootstrap_ci_alpha = 0.0;
        assert!(matches!(
            bad.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));

        let mut bad = base.clone();
        bad.bootstrap_ci_alpha = 1.0;
        assert!(matches!(
            bad.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));

        let mut bad = base.clone();
        bad.bootstrap_daily.replications = 16; // 16 * 0.025 = 0.4 < 1.0
        assert!(matches!(
            bad.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));

        let mut diff_alpha = base.clone();
        diff_alpha.bootstrap_ci_alpha = 0.10;
        assert_ne!(diff_alpha.effective_scorecard_policy_sha256(), d0);

        let mut bad = base;
        bad.baseline_difficulty_rel_tol = 1.0e-5;
        assert!(matches!(
            bad.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));
    }

    #[test]
    fn baseline_difficulty_and_epoch_boundary_helpers_fail_closed() {
        assert!(check_baseline_difficulty(100.0, 100.0, 1.0e-12).is_ok());
        assert!(matches!(
            check_baseline_difficulty(100.1, 100.0, 1.0e-12),
            Err(ScorecardError::BaselineDifficultyMismatch { .. })
        ));
        assert!(matches!(
            check_epoch_boundary(&[], &[], 0, 0),
            Err(ScorecardError::EpochBoundaryMismatch { .. })
        ));
    }

    #[test]
    fn perturbation_normalization_majority_and_tie_breaking()
    -> Result<(), Box<dyn std::error::Error>> {
        // Raw integer block counts 3, 2, 2, 2 + residual 1 (single normalization: mass = 10.0):
        // IEEE 754 0.3 + 0.2 == 0.5 (not strictly > 0.5), so exact single-normalization parity
        // yields NC_51 == 3.0.
        let mut named_counts = BTreeMap::new();
        named_counts.insert(String::from("ent-a"), 3.0);
        named_counts.insert(String::from("ent-b"), 2.0);
        named_counts.insert(String::from("ent-c"), 2.0);
        named_counts.insert(String::from("ent-d"), 2.0);
        let cand = perturb_entity_distribution(&named_counts, 1.0, "base-counts", 0.0)?
            .ok_or("expected named majority")?;
        assert_eq!(cand.nakamoto_coeff_51, 3.0);
        let expected_lb = 0.3 * 0.3 + 3.0 * (0.2 * 0.2);
        assert!((cand.hhi_entity_lower_bound - expected_lb).abs() < 1.0e-15);
        let expected_ub = expected_lb + 0.1 * 0.1 + 2.0 * 0.3 * 0.1;
        assert!((cand.hhi_entity_upper_bound - expected_ub).abs() < 1.0e-15);

        // Pre-divided fractions 0.3, 0.2, 0.2, 0.2 + residual 0.1 at delta == 0.0:
        // sequential sum mass = 0.9999999999999999, single normalization yields
        // 0.30000000000000004 + 0.20000000000000004 = 0.5000000000000001 > 0.5, matching
        // engine3::evaluate_entity_concentration (NC_51 == 2.0, NOT 3.0 from double normalization).
        let mut named_fracs = BTreeMap::new();
        named_fracs.insert(String::from("ent-a"), 0.3);
        named_fracs.insert(String::from("ent-b"), 0.2);
        named_fracs.insert(String::from("ent-c"), 0.2);
        named_fracs.insert(String::from("ent-d"), 0.2);
        let cand_frac = perturb_entity_distribution(&named_fracs, 0.1, "base-fracs", 0.0)?
            .ok_or("expected named majority")?;
        assert_eq!(cand_frac.nakamoto_coeff_51, 2.0);

        // Exact 0.50 named total yields UnrankableNoNamedMajority (None).
        let mut split = BTreeMap::new();
        split.insert(String::from("a"), 0.25);
        split.insert(String::from("b"), 0.25);
        let res = perturb_entity_distribution(&split, 0.50, "half", 0.0)?;
        assert!(res.is_none());

        // Zero recipient mass (100% top entity) with nonzero delta must fail closed.
        let mut monopoly = BTreeMap::new();
        monopoly.insert(String::from("solo"), 1.0);
        assert!(matches!(
            perturb_entity_distribution(&monopoly, 0.0, "monopoly -10%", -0.10),
            Err(ScorecardError::ConcentrationPerturbationOutOfBounds { .. })
        ));

        // Tie-breaking is deterministic by ascending entity_id.
        let mut tied = BTreeMap::new();
        tied.insert(String::from("z-pool"), 0.40);
        tied.insert(String::from("a-pool"), 0.40);
        let c1 = perturb_entity_distribution(&tied, 0.20, "tie +10%", 0.10)?
            .ok_or("expected named majority")?;
        assert_eq!(c1.nakamoto_coeff_51, 2.0);
        assert!(c1.hhi_entity_lower_bound > 0.34);

        // Engine 3 baseline parity regression (no double-normalization and key-order HHI sum).
        let build_engine_pair = |shares: [f64; 4], residual: Option<f64>| {
            use crate::scenario::{
                CurtailmentPayoffMode, Engine2MinersConfig, Engine3PoolGovernanceConfig,
                MinerCohortConfig, MiningPoolConfig, SoftForkSignalingConfig,
            };
            let mut pool_ids = vec![
                ("p-a", "A", shares[0], false),
                ("p-b", "B", shares[1], false),
                ("p-c", "C", shares[2], false),
                ("p-d", "D", shares[3], false),
            ];
            if let Some(r) = residual {
                pool_ids.push(("p-res", "residual", r, true));
            }
            let mut routing = BTreeMap::new();
            let mut pools = Vec::new();
            for (pid, eid, s, is_res) in pool_ids {
                routing.insert(String::from(pid), s);
                pools.push(MiningPoolConfig {
                    pool_id: String::from(pid),
                    nominal_share: s,
                    beneficial_entity_id: String::from(eid),
                    is_residual_bucket: is_res,
                    stratum_v2_job_negotiation_share: 0.0,
                    pre_activation_filters_inscriptions: false,
                    ideological_utility_btc_per_block: 0.0,
                });
            }
            let e2 = Engine2MinersConfig {
                pool_routing_row_sum_tol: 1.0e-6,
                cohorts: vec![MinerCohortConfig {
                    cohort_id: String::from("c0"),
                    template_entity_id: String::from("A"),
                    is_dispersed_fleet_bucket: false,
                    installed_hashrate_ehs: 1_000.0,
                    initial_active_fraction: 1.0,
                    efficiency_j_per_th: 16.0,
                    curtailment_payoff_mode: CurtailmentPayoffMode::AvoidedTariffOnly,
                    power_tariff_usd_per_mwh: 40.0,
                    power_tariff_half_width_usd_per_mwh: 0.0,
                    curtailment_credit_usd_per_mwh: 0.0,
                    restart_hysteresis_usd_per_mwh: 2.0,
                    operating_btc_liquidation_fraction: 0.8,
                    fixed_opex_usd_per_day: 0.0,
                    debt_service_usd_per_day: 0.0,
                    min_cash_covenant_usd: 0.0,
                    initial_cash_usd: 10_000_000.0,
                    initial_btc_treasury: 100.0,
                    initial_revolver_debt_usd: 0.0,
                    max_revolver_debt_usd: 0.0,
                    ai_hpc_revenue_usd_per_day: 0.0,
                    ai_counterparty_factor_threshold: 0.7,
                    ai_counterparty_haircut: 0.0,
                    equity_beta_btc: 1.2,
                    equity_beta_ai: 0.1,
                    refinancing_max_equity_drawdown: 0.5,
                    pool_routing_weights: routing,
                }],
                initial_active_fleet_hashrate_ehs: 1_000.0,
            };
            let e3 = Engine3PoolGovernanceConfig {
                censorship_horizon_blocks: 6,
                nominal_share_sum_tol: 1.0e-6,
                soft_fork_signaling: SoftForkSignalingConfig {
                    activation_threshold: 0.80,
                    signaling_window_blocks: 10,
                    initial_signaled_blocks_in_window: 0,
                    inscription_fee_loss_fraction: 0.85,
                    miner_switching_penalty_btc_per_block: 0.005,
                },
                pools,
                initial_routed_pool_shares: BTreeMap::new(),
            };
            let raw_shares: Vec<f64> = e3.pools.iter().map(|p| p.nominal_share).collect();
            (e2, e3, raw_shares)
        };

        // Case (a): [0.25, 0.25, 1/6, 1/6] + residual 1/6 with zero SV2 job-negotiation shares,
        // after canonical loader normalization (`s_p /= raw_sum`, matching scenario loading).
        let raw_a = [0.25, 0.25, 1.0 / 6.0, 1.0 / 6.0, 1.0 / 6.0];
        let raw_sum_a: f64 = raw_a.iter().copied().sum();
        let (e2_a, e3_a, shares_a) = build_engine_pair(
            [
                raw_a[0] / raw_sum_a,
                raw_a[1] / raw_sum_a,
                raw_a[2] / raw_sum_a,
                raw_a[3] / raw_sum_a,
            ],
            Some(raw_a[4] / raw_sum_a),
        );
        let metrics_a = evaluate_entity_concentration(&e2_a, &e3_a, &[1_000.0], &shares_a)?;
        assert_eq!(metrics_a.nakamoto_coefficient_51, Some(2));
        let engine_mass_a = metrics_a.named_entity_shares.values().copied().sum::<f64>()
            + metrics_a.residual_entity_share;
        assert_eq!(engine_mass_a, 1.000_000_000_000_000_2_f64);
        let cand_a = perturb_entity_distribution_with_kind(
            &metrics_a.named_entity_shares,
            metrics_a.residual_entity_share,
            ShareInputKind::AlreadyNormalizedEngineOutput,
            "engine3-case-a",
            0.0,
        )?
        .ok_or("expected named majority")?;
        assert_eq!(cand_a.nakamoto_coeff_51, 2.0);
        assert_eq!(
            cand_a.hhi_entity_lower_bound.to_bits(),
            metrics_a.hhi_entity_lb.to_bits()
        );
        assert_eq!(
            cand_a.hhi_entity_upper_bound.to_bits(),
            metrics_a.hhi_entity_ub.to_bits()
        );
        // Confirm re-normalizing the already-normalized Engine 3 output would have flipped NC to 3.
        let double_norm_a = perturb_entity_distribution_with_kind(
            &metrics_a.named_entity_shares,
            metrics_a.residual_entity_share,
            ShareInputKind::UnnormalizedCounts,
            "engine3-case-a-double-norm",
            0.0,
        )?
        .ok_or("expected named majority")?;
        assert_eq!(double_norm_a.nakamoto_coeff_51, 3.0);

        // Case (b): key-ordered [0.10, 0.15, 0.25, 0.50], residual 0.0 (0.345 exact bit pattern).
        let (e2_b, e3_b, shares_b) = build_engine_pair([0.10, 0.15, 0.25, 0.50], None);
        let metrics_b = evaluate_entity_concentration(&e2_b, &e3_b, &[1_000.0], &shares_b)?;
        assert_eq!(metrics_b.hhi_entity_lb.to_bits(), 0.345_f64.to_bits());
        let cand_b = perturb_entity_distribution_with_kind(
            &metrics_b.named_entity_shares,
            metrics_b.residual_entity_share,
            ShareInputKind::AlreadyNormalizedEngineOutput,
            "engine3-case-b",
            0.0,
        )?
        .ok_or("expected named majority")?;
        assert_eq!(
            cand_b.hhi_entity_lower_bound.to_bits(),
            metrics_b.hhi_entity_lb.to_bits()
        );
        assert_eq!(
            cand_b.hhi_entity_upper_bound.to_bits(),
            metrics_b.hhi_entity_ub.to_bits()
        );
        assert_eq!(
            cand_b.nakamoto_coeff_51,
            f64::from(metrics_b.nakamoto_coefficient_51.ok_or("expected NC_51")?)
        );
        Ok(())
    }

    #[test]
    fn bootstrap_policy_limits_and_se_only_floor() -> Result<(), Box<dyn std::error::Error>> {
        // Unrepresentable replication count rejected before any allocation.
        let mut p_huge = sample_policy();
        p_huge.bootstrap_sessions.replications = usize::MAX;
        assert!(matches!(
            p_huge.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));

        // Exceeding Vec/Layout isize::MAX byte cap rejected immediately with zero allocation.
        let over_isize_reps = (isize::MAX as usize / core::mem::size_of::<f64>()) + 1;
        let mut p_over_isize = sample_policy();
        p_over_isize.max_bootstrap_replications = over_isize_reps;
        p_over_isize.bootstrap_sessions.replications = over_isize_reps;
        assert!(matches!(
            p_over_isize.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));

        // SE-only settings (epochs, cftc_weeks) allow replications=32 at alpha=0.05.
        let mut p_se = sample_policy();
        p_se.bootstrap_epochs.replications = 32;
        p_se.bootstrap_cftc_weeks.replications = 32;
        p_se.validate()?;

        // Percentile-CI settings (daily, sessions) still enforce replications * (alpha/2) >= 1.
        let mut p_ci = sample_policy();
        p_ci.bootstrap_daily.replications = 32;
        assert!(matches!(
            p_ci.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));
        let mut p_sess = sample_policy();
        p_sess.bootstrap_sessions.replications = 32;
        assert!(matches!(
            p_sess.validate(),
            Err(ScorecardError::InvalidPolicy { .. })
        ));
        Ok(())
    }

    #[test]
    fn bootstrap_rmse_rescaling_and_seeded_oracle() -> Result<(), Box<dyn std::error::Error>> {
        let settings = StationaryBootstrap {
            mean_block_length: 2,
            replications: 64,
            seed: [7_u8; 32],
        };
        // Tiny constant residuals 1e-200 must NOT collapse to zero.
        let tiny_pairs = vec![
            ForecastPair {
                observed: 0.0,
                point: 1.0e-200,
                quantiles: [0.0, 0.0, 0.0],
            };
            4
        ];
        let tiny_ci = stationary_bootstrap_forecast_cis(&tiny_pairs, settings, 0.05, "tiny")?;
        assert_eq!(tiny_ci.rmse.lower, 1.0e-200);
        assert_eq!(tiny_ci.rmse.upper, 1.0e-200);

        // Huge constant residuals 1e200 must NOT overflow.
        let huge_pairs = vec![
            ForecastPair {
                observed: 0.0,
                point: 1.0e200,
                quantiles: [0.0, 0.0, 0.0],
            };
            4
        ];
        let huge_ci = stationary_bootstrap_forecast_cis(&huge_pairs, settings, 0.05, "huge")?;
        assert_eq!(huge_ci.rmse.lower, 1.0e200);
        assert_eq!(huge_ci.rmse.upper, 1.0e200);

        // Seeded serial series matched bit-for-bit against independent resampled score_forecasts.
        let series = vec![
            ForecastPair {
                observed: 1.0,
                point: 0.5,
                quantiles: [0.2, 0.5, 0.9],
            },
            ForecastPair {
                observed: 2.5,
                point: 2.0,
                quantiles: [1.5, 2.0, 2.8],
            },
            ForecastPair {
                observed: -1.0,
                point: 0.25,
                quantiles: [-0.5, 0.25, 0.75],
            },
            ForecastPair {
                observed: 3.0,
                point: 1.0,
                quantiles: [0.5, 1.0, 2.0],
            },
            ForecastPair {
                observed: 0.0,
                point: 0.0,
                quantiles: [-0.5, 0.0, 0.5],
            },
        ];
        let got = stationary_bootstrap_forecast_cis(&series, settings, 0.05, "oracle")?;
        let mut sample = bootstrap_sampler(settings.seed, "oracle");
        let n = series.len();
        let mut oracle_rmse = Vec::with_capacity(settings.replications);
        for _ in 0..settings.replications {
            let mut resampled = Vec::with_capacity(n);
            let mut idx = sample(n)?;
            resampled.push(series[idx]);
            for _ in 1..n {
                idx = if sample(settings.mean_block_length)? == 0 {
                    sample(n)?
                } else {
                    (idx + 1) % n
                };
                resampled.push(series[idx]);
            }
            oracle_rmse.push(score_forecasts(&resampled)?.rmse);
        }
        let expected_rmse_ci = equal_tailed_percentile_ci(oracle_rmse, 0.05, "oracle")?;
        assert_eq!(got.rmse.lower.to_bits(), expected_rmse_ci.lower.to_bits());
        assert_eq!(got.rmse.upper.to_bits(), expected_rmse_ci.upper.to_bits());
        Ok(())
    }

    #[test]
    fn support_preflight_rejects_completion_fraction_and_curve_mismatches() {
        let mk_summary = |n: usize| EnsembleSummary {
            sample_count: n,
            point_mean: 1.0,
            quantiles: [1.0, 1.0, 1.0],
        };
        let ep_ok = crate::hindcast::EpochHindcastSummary {
            epoch_ordinal: 1,
            completion_fraction: 12.0 / 16.0,
            realized_epoch_seconds: mk_summary(12),
            new_difficulty: mk_summary(12),
        };
        assert!(check_completed_epochs_support(core::slice::from_ref(&ep_ok), 16).is_ok());

        // Mismatched completion_fraction vs count/paths must fail closed.
        let mut ep_bad_frac = ep_ok.clone();
        ep_bad_frac.completion_fraction = 0.1;
        assert!(matches!(
            check_completed_epochs_support(&[ep_bad_frac], 16),
            Err(ScorecardError::TamperedProvenance { .. })
        ));

        // Mismatched new_difficulty sample_count must fail closed.
        let mut ep_bad_diff = ep_ok;
        ep_bad_diff.new_difficulty.sample_count = 11;
        assert!(matches!(
            check_completed_epochs_support(&[ep_bad_diff], 16),
            Err(ScorecardError::TamperedProvenance { .. })
        ));

        let mk_curve = |c0: usize, c1: usize, below: usize, above: usize| BinnedConditionalCurve {
            bins: vec![
                crate::legacy_matching::PriceBinSummary {
                    bin_index: 0,
                    lower_usd: 20_000.0,
                    upper_usd: 30_000.0,
                    upper_inclusive: false,
                    sample_count: c0,
                    conditional_mean: (c0 > 0).then_some(1.0),
                },
                crate::legacy_matching::PriceBinSummary {
                    bin_index: 1,
                    lower_usd: 30_000.0,
                    upper_usd: 40_000.0,
                    upper_inclusive: true,
                    sample_count: c1,
                    conditional_mean: (c1 > 0).then_some(0.5),
                },
            ],
            in_grid_count: c0 + c1,
            below_grid_count: below,
            above_grid_count: above,
        };

        let ref_curve = mk_curve(6, 4, 1, 1);
        assert!(check_curve_support(&ref_curve, 12, "ref").is_ok());
        assert!(check_curve_support(&ref_curve, 13, "ref").is_err());

        assert!(check_shared_curve_support(&ref_curve, &ref_curve, "cohort").is_ok());
        // Vary only one field at a time: support agreement includes exact bin edges.
        for change in [
            |c: &mut BinnedConditionalCurve| c.below_grid_count += 1,
            |c: &mut BinnedConditionalCurve| c.above_grid_count += 1,
            |c: &mut BinnedConditionalCurve| c.in_grid_count += 1,
            |c: &mut BinnedConditionalCurve| c.bins.truncate(1),
            |c: &mut BinnedConditionalCurve| c.bins[0].bin_index += 1,
            |c: &mut BinnedConditionalCurve| c.bins[0].lower_usd += 1.0,
            |c: &mut BinnedConditionalCurve| c.bins[0].upper_usd += 1.0,
            |c: &mut BinnedConditionalCurve| c.bins[0].upper_inclusive = true,
            |c: &mut BinnedConditionalCurve| c.bins[0].sample_count += 1,
        ] {
            let mut curve = ref_curve.clone();
            change(&mut curve);
            assert!(
                matches!(
                    check_shared_curve_support(&curve, &ref_curve, "cohort"),
                    Err(ScorecardError::TamperedProvenance { .. })
                ),
                "{curve:?}"
            );
        }

        // Same total (12), different bin distribution -> must fail shared support check.
        let bad_cohort = mk_curve(5, 5, 1, 1);
        assert!(check_curve_support(&bad_cohort, 12, "cohort").is_ok());
        assert!(matches!(
            check_shared_curve_support(&bad_cohort, &ref_curve, "cohort"),
            Err(ScorecardError::TamperedProvenance { .. })
        ));

        // Same bin counts, shifted out-of-grid split -> must fail shared support check.
        let bad_oob = mk_curve(6, 4, 0, 2);
        assert!(matches!(
            check_shared_curve_support(&bad_oob, &ref_curve, "cohort"),
            Err(ScorecardError::TamperedProvenance { .. })
        ));
    }

    #[test]
    fn table6_cik_binding_and_sale_window_edge_cases() -> Result<(), Box<dyn std::error::Error>> {
        let mut map = BTreeMap::new();
        map.insert(String::from("ent-a"), String::from("0001000001"));
        map.insert(String::from("ent-b"), String::from("0001000002"));

        // Wrong CIK
        assert!(matches!(
            check_policy_ciks_against_table6_map(
                &map,
                &[(String::from("ent-a"), String::from("0009999999"))],
                "test",
            ),
            Err(ScorecardError::TreasuryEntityCikMismatch { .. })
        ));
        // Swapped CIKs
        assert!(matches!(
            check_policy_ciks_against_table6_map(
                &map,
                &[
                    (String::from("ent-a"), String::from("0001000002")),
                    (String::from("ent-b"), String::from("0001000001")),
                ],
                "test",
            ),
            Err(ScorecardError::TreasuryEntityCikMismatch { .. })
        ));
        // Unknown entity
        assert!(matches!(
            check_policy_ciks_against_table6_map(
                &map,
                &[(String::from("ent-x"), String::from("0001000001"))],
                "test",
            ),
            Err(ScorecardError::TreasuryEntityCikMismatch { .. })
        ));

        // Sale window edge cases: duplicate forecast, duplicate released obs, boundary straddle
        let mk_summary = |ent: &str, s: &str, e: &str, val: f64| WindowCorporateSaleSummary {
            entity_id: String::from(ent),
            start_date_utc: String::from(s),
            end_date_utc: String::from(e),
            btc_sold: EnsembleSummary {
                sample_count: 1,
                point_mean: val,
                quantiles: [val, val, val],
            },
        };
        let mk_disc = |acc: &str, cik: &str, s: &str, e: &str, rel_ms: i64, val: f64| {
            TreasurySaleDisclosure {
                accession_number: String::from(acc),
                observation: ReleasedObservation {
                    key: crate::dataset::TreasurySaleWindowKey {
                        issuer_cik: String::from(cik),
                        start_date_utc: String::from(s),
                        end_date_utc: String::from(e),
                    },
                    released_at_ms: rel_ms,
                    value: Some(val),
                },
            }
        };
        let mut entity_by_cik = BTreeMap::new();
        entity_by_cik.insert("0001000001", "ent-a");
        let start_day = parse_utc_civil_day("2026-03-01").ok_or("invalid date")?;
        let end_day = parse_utc_civil_day("2026-03-31").ok_or("invalid date")?;
        let origin_ms = 1_000_i64;
        let eval_ms = 5_000_i64;

        // A missing forecast matters only for a released, in-window sale.
        let without_forecast = |start, end, release| {
            let sale = mk_disc(
                "0001000001-26-000001",
                "0001000001",
                start,
                end,
                release,
                5.0,
            );
            evaluate_form_8k_sale_windows(
                &[],
                &[sale],
                &entity_by_cik,
                start_day,
                end_day,
                origin_ms,
                eval_ms,
            )
        };
        for (start, end, release) in [
            ("2026-03-01", "2026-03-31", origin_ms),
            ("2026-03-01", "2026-03-31", eval_ms + 1),
            ("2026-02-27", "2026-02-28", eval_ms),
            ("2026-04-01", "2026-04-02", eval_ms),
        ] {
            assert!(matches!(
                without_forecast(start, end, release)?,
                DisclosureScoringStatus::UnavailableInPrimaryDisclosures {
                    checked_records: 0,
                    ..
                }
            ));
        }
        assert!(matches!(
            without_forecast("2026-03-01", "2026-03-31", eval_ms),
            Err(ScorecardError::MissingSaleWindowForecast { .. })
        ));

        // Duplicate forecast key fails closed
        let dup_fc = vec![
            mk_summary("ent-a", "2026-03-05", "2026-03-10", 10.0),
            mk_summary("ent-a", "2026-03-05", "2026-03-10", 12.0),
        ];
        assert!(matches!(
            evaluate_form_8k_sale_windows(
                &dup_fc,
                &[],
                &entity_by_cik,
                start_day,
                end_day,
                origin_ms,
                eval_ms
            ),
            Err(ScorecardError::Alignment {
                source: AlignmentError::DuplicateForecast(1),
                ..
            })
        ));

        // Duplicate released observation across distinct accessions fails closed
        let single_fc = vec![mk_summary("ent-a", "2026-03-05", "2026-03-10", 10.0)];
        let dup_obs = vec![
            mk_disc(
                "0001000001-26-000001",
                "0001000001",
                "2026-03-05",
                "2026-03-10",
                2_000,
                10.0,
            ),
            mk_disc(
                "0001000001-26-000002",
                "0001000001",
                "2026-03-05",
                "2026-03-10",
                3_000,
                11.0,
            ),
        ];
        assert!(matches!(
            evaluate_form_8k_sale_windows(
                &single_fc,
                &dup_obs,
                &entity_by_cik,
                start_day,
                end_day,
                origin_ms,
                eval_ms
            ),
            Err(ScorecardError::Alignment {
                source: AlignmentError::DuplicateReleasedObservation(1),
                ..
            })
        ));

        // Boundary-straddling window fails closed with CausalBoundaryViolation
        let straddle_obs = vec![mk_disc(
            "0001000001-26-000003",
            "0001000001",
            "2026-02-27",
            "2026-03-02",
            2_000,
            5.0,
        )];
        assert!(matches!(
            evaluate_form_8k_sale_windows(
                &[],
                &straddle_obs,
                &entity_by_cik,
                start_day,
                end_day,
                origin_ms,
                eval_ms
            ),
            Err(ScorecardError::CausalBoundaryViolation { .. })
        ));

        // Positive two-issuer same-dates sale-window join: each issuer aligns strictly to its
        // own CIK without cross-talk (zero error for ent-a, exact +4.0 error for ent-b).
        let mut two_issuers = BTreeMap::new();
        two_issuers.insert("0001000001", "ent-a");
        two_issuers.insert("0001000002", "ent-b");
        let two_fc = vec![
            mk_summary("ent-a", "2026-03-05", "2026-03-10", 10.0),
            mk_summary("ent-b", "2026-03-05", "2026-03-10", 24.0),
        ];
        let two_obs = vec![
            mk_disc(
                "0001000002-26-000010",
                "0001000002",
                "2026-03-05",
                "2026-03-10",
                2_100,
                20.0,
            ),
            mk_disc(
                "0001000001-26-000010",
                "0001000001",
                "2026-03-05",
                "2026-03-10",
                2_200,
                10.0,
            ),
        ];
        match evaluate_form_8k_sale_windows(
            &two_fc,
            &two_obs,
            &two_issuers,
            start_day,
            end_day,
            origin_ms,
            eval_ms,
        )? {
            DisclosureScoringStatus::Scored(eval) => {
                assert_eq!(eval.evaluated_pairs, 2);
                // Errors are [0.0, 4.0] -> RMSE = sqrt((0 + 16) / 2) = sqrt(8).
                assert!((eval.scores.rmse - 8.0_f64.sqrt()).abs() < 1.0e-12);
            }
            other => {
                return Err(format!("expected Scored for two-issuer join, got {other:?}").into());
            }
        }
        Ok(())
    }

    #[test]
    fn disclosure_gating_zero_and_late_records() -> Result<(), Box<dyn std::error::Error>> {
        let mut valid_keys = BTreeSet::new();
        valid_keys.insert((String::from("ent-a"), String::from("2026-03-01")));
        let forecasts = vec![KeyedForecast {
            key: (String::from("ent-a"), String::from("2026-03-01")),
            point: 1.0,
            quantiles: [0.0, 1.0, 2.0],
        }];
        // Zero-valued released disclosure MUST be scored; late disclosure MUST be ignored.
        let recs_zero = vec![CorporateTreasuryDailyMnavRecord {
            key: crate::dataset_series::CorporateTreasuryDailyKey {
                entity_id: String::from("ent-a"),
                date_utc: String::from("2026-03-01"),
            },
            released_at_ms: 2_000,
            equity_market_open: true,
            equity_close_usd: Some(10.0),
            diluted_market_cap_usd: Some(100.0),
            gross_mnav_multiple: Some(1.2),
            net_ltv_ratio: Some(0.1),
            disclosed_btc_sales_btc_per_day: Some(0.0),
        }];
        match evaluate_daily_btc_sales_disclosures(&recs_zero, &forecasts, 5_000, &valid_keys)? {
            DailyDisclosureEvaluation::Scored {
                evaluated_pairs,
                scores,
            } => {
                assert_eq!(evaluated_pairs, 1);
                assert_eq!(scores.rmse, 1.0);
            }
            other => return Err(format!("expected Scored, got {other:?}").into()),
        }
        // When evaluation_as_of_ms is before release, it must be Unavailable.
        assert!(matches!(
            evaluate_daily_btc_sales_disclosures(&recs_zero, &forecasts, 1_500, &valid_keys)?,
            DailyDisclosureEvaluation::UnavailableInReleasedPrimaryDisclosures {
                eligible_records_checked: 0
            }
        ));

        // Listed-miner operational EH/s: late or pre-origin ignored; non-null returns unmapped status.
        let mk_filing = |period_end: &str, rel_ms: i64, ehs: Option<f64>| MinerFilingDisclosure {
            ticker: MinerTicker::Mara,
            period: crate::dataset::MinerFilingPeriodKey {
                issuer_cik: String::from("0001507605"),
                period_end_date_utc: String::from(period_end),
            },
            form_type: crate::dataset::MinerSecFormType::Form10Q,
            accession_number: String::from("0001507605-26-000001"),
            released_at_ms: rel_ms,
            primary_source_uri: String::from(
                "https://www.sec.gov/Archives/edgar/data/1507605/000150760526000001/index.htm",
            ),
            fleet_efficiency_j_per_th: None,
            installed_hashrate_ehs: None,
            active_hashrate_ehs: ehs,
            cash_and_equivalents_usd: None,
            btc_treasury: None,
            total_debt_usd: None,
            revolver_drawn_usd: None,
            revolver_limit_usd: None,
            weighted_avg_coupon_pct: None,
            nearest_debt_maturity_utc: None,
            debt_covenant_notes: None,
            fixed_opex_usd_per_day: None,
            power_tariff_usd_per_mwh: None,
            curtailment_credit_usd_per_mwh: None,
            is_ai_pivot_cohort: false,
            ai_hpc_contracted_revenue_usd_per_day: None,
            ai_hpc_gross_margin_fraction: None,
        };
        let origin_day = parse_utc_civil_day("2026-02-17").ok_or("invalid date")?;
        let filings = vec![
            mk_filing("2025-12-31", 2_000, Some(50.0)), // pre-origin period -> ignored
            mk_filing("2026-03-31", 6_000, Some(55.0)), // late release -> ignored
            mk_filing("2026-03-31", 5_000, Some(52.0)), // eligible at the as-of instant
        ];
        assert_eq!(
            evaluate_listed_miner_operational_ehs_status(&filings, origin_day, 1_000, 5_000)?,
            QuarterlyCohortUnmappedDisclosureStatus::DisclosedInQuarterlyFilingsUnmappedToAggregatedCohorts {
                eligible_filings_checked: 1,
                disclosed_filings_count: 1,
            }
        );
        Ok(())
    }

    #[test]
    fn cftc_extreme_values_do_not_overflow_rmse_and_fail_closed_on_sq_loss()
    -> Result<(), Box<dyn std::error::Error>> {
        let extreme = vec![(2.0e200, 1.0e200), (3.0e200, 1.0e200)];
        let (rmse, msd) = rescaled_rmse_and_msd(&extreme, "extreme")?;
        assert!((msd - 1.5e200).abs() / 1.5e200 < 1.0e-12);
        assert!(rmse.is_finite() && rmse > 1.5e200);

        let bs = StationaryBootstrap {
            mean_block_length: 1,
            replications: 64,
            seed: [7_u8; 32],
        };
        // Non-uniform skips SEs and succeeds cleanly.
        assert!(evaluate_cftc_target(&extreme, false, 1, bs, "extreme_nonuniform").is_ok());
        // Uniform computes squared errors and fails closed on overflow.
        assert!(matches!(
            evaluate_cftc_target(&extreme, true, 1, bs, "extreme_uniform"),
            Err(ScorecardError::PairLoss {
                source: PairLossError::LossOverflow,
                ..
            })
        ));
        Ok(())
    }

    #[test]
    fn perturbation_bounds_and_error_display_and_source() {
        let mut named = BTreeMap::new();
        named.insert(String::from("a"), 0.85);
        named.insert(String::from("b"), 0.10);
        assert!(matches!(
            perturb_entity_distribution(&named, 0.05, "top +20%", 0.20),
            Err(ScorecardError::ConcentrationPerturbationOutOfBounds { .. })
        ));

        let errs: Vec<ScorecardError> = vec![
            ScorecardError::InvalidPolicy {
                detail: String::from("d"),
            },
            ScorecardError::TamperedProvenance {
                detail: String::from("d"),
            },
            ScorecardError::CausalBoundaryViolation {
                detail: String::from("d"),
            },
            ScorecardError::PreCutoffTickerCohortMismatch {
                ticker: MinerTicker::Bitf,
                detail: String::from("d"),
            },
            ScorecardError::BaselineDifficultyMismatch {
                scenario_initial_difficulty: 1.0,
                dataset_origin_difficulty: 2.0,
                rel_diff: 0.5,
                max_rel_tol: 1.0e-9,
            },
            ScorecardError::EpochBoundaryMismatch {
                detail: String::from("d"),
            },
            ScorecardError::MissingSaleWindowForecast {
                entity_id: String::from("e"),
                start_date_utc: String::from("2026-03-01"),
                end_date_utc: String::from("2026-03-07"),
            },
            ScorecardError::TreasuryEntityCikMismatch {
                entity_id: String::from("e"),
                policy_cik: String::from("0001050447"),
                expected_cik: Some(String::from("0001050446")),
                detail: String::from("d"),
            },
            ScorecardError::MissingActiveObservation {
                context: String::from("c"),
                key: String::from("k"),
            },
            ScorecardError::Dataset(DatasetError::InvalidVerificationPolicy),
            ScorecardError::Consensus(ConsensusError::InvalidHex),
            ScorecardError::LegacyV1(LegacyV1Error::InvalidTolerance),
            ScorecardError::LegacyMatching(LegacyMatchingError::NoMatchedPopulatedBins),
            ScorecardError::Alignment {
                context: String::from("c"),
                source: AlignmentError::DuplicateForecast(0),
            },
            ScorecardError::Scoring {
                context: String::from("c"),
                source: ScoringError::Empty,
            },
            ScorecardError::PairLoss {
                context: String::from("c"),
                source: PairLossError::NonFinite,
            },
            ScorecardError::Cadence {
                context: String::from("c"),
                source: CadenceError::TooFewObservations,
            },
            ScorecardError::Inference {
                context: String::from("c"),
                source: InferenceError::InvalidLag,
            },
            ScorecardError::Rank {
                context: String::from("c"),
                source: RankError { index: 0 },
            },
            ScorecardError::ConcentrationPerturbationOutOfBounds {
                scenario: String::from("s"),
                shifted_top_share: 1.1,
            },
            ScorecardError::BinomialDomain {
                detail: String::from("d"),
            },
        ];
        crate::tests::assert_distinct_diagnostics(&errs);
        assert!(std::error::Error::source(&errs[0]).is_none());
        assert!(std::error::Error::source(&errs[7]).is_none());
        assert!(std::error::Error::source(&errs[8]).is_none());
        assert!(std::error::Error::source(&errs[9]).is_some());
        assert!(std::error::Error::source(&errs[10]).is_some());
        assert!(std::error::Error::source(&errs[11]).is_some());
        assert!(std::error::Error::source(&errs[12]).is_some());
        assert!(std::error::Error::source(&errs[13]).is_some());
        assert!(std::error::Error::source(&errs[14]).is_some());
        assert!(std::error::Error::source(&errs[15]).is_some());
        assert!(std::error::Error::source(&errs[16]).is_some());
        assert!(std::error::Error::source(&errs[17]).is_some());
        assert!(std::error::Error::source(&errs[18]).is_some());
    }
    #[test]
    fn preflight_checks_daily_identity_support_and_row12_offsets_independently()
    -> Result<(), Box<dyn std::error::Error>> {
        let (verified, schedule, mut policy) = crate::hindcast::verified_fixture()?;
        policy
            .corporate_sale_windows
            .push(crate::hindcast::HindcastSaleWindowSpec {
                entity_id: verified
                    .config
                    .engine5_liquidity_cascade
                    .corporate_treasuries[0]
                    .entity_id
                    .clone(),
                start_date_utc: schedule.start_date_utc().into(),
                end_date_utc: schedule.start_date_utc().into(),
            });
        let report = crate::hindcast::execute_regime2_hindcast(&verified, &schedule, &policy)?;
        let preflight =
            |r: &Regime2HindcastReport| preflight_hindcast_structure(&verified, &schedule, r);
        preflight(&report)?;
        let reject = |change: fn(&mut Regime2HindcastReport), reason: &str| {
            let mut r = report.clone();
            change(&mut r);
            let result = preflight(&r);
            assert!(
                matches!(&result,Err(ScorecardError::TamperedProvenance{detail}) if detail.contains(reason)),
                "{reason}: {result:?}"
            );
        };
        reject(|r| r.paths_executed = 0, "paths_executed");
        reject(|r| r.daily.truncate(1), "daily length");
        reject(|r| r.daily[1].date_utc.clear(), "daily[1] date");
        reject(|r| r.daily[0].ai_market_open ^= true, "ai_market_open");
        reject(
            |r| r.daily[0].open_session_equity_spread_log_return = None,
            "presence",
        );
        reject(
            |r| r.daily[1].spot_btc_close_usd.sample_count = 1,
            "spot_btc_close_usd",
        );
        reject(|r| r.daily[0].cohorts.clear(), "cohorts len");
        reject(|r| r.daily[0].cohorts[1].cohort_id.clear(), "cohorts[1] id");
        reject(
            |r| r.daily[0].corporate_treasuries.clear(),
            "corporate_treasuries len",
        );
        reject(
            |r| r.daily[0].corporate_treasuries[0].entity_id.clear(),
            "corporate_treasuries[0] id",
        );
        reject(
            |r| r.corporate_sale_windows[0].btc_sold.sample_count = 0,
            "corporate_sale_windows[0].btc_sold",
        );
        reject(
            |r| r.exit_cascade_months[1].combined_exit_btc.sample_count = 0,
            "combined_exit_btc",
        );
        reject(
            |r| r.binned_cohort_capitulation.clear(),
            "binned_cohort_capitulation len",
        );
        reject(
            |r| r.binned_cohort_capitulation[1].cohort_id.clear(),
            "binned_cohort_capitulation[1] id",
        );
        reject(
            |r| {
                r.binned_cohort_capitulation[1]
                    .inactive_hashrate_fraction_curve
                    .bins[0]
                    .upper_inclusive ^= true
            },
            "inactive_hashrate_fraction_curve.bins[0]",
        );
        reject(
            |r| r.binned_difficulty_ratio.in_grid_count += 1,
            "bin sample_count sum",
        );
        reject(
            |r| r.binned_difficulty_ratio.above_grid_count = usize::MAX,
            "total sample count overflow",
        );
        reject(
            |r| {
                r.binned_difficulty_ratio.bins[0].sample_count = usize::MAX;
                r.binned_difficulty_ratio.bins[1].sample_count = 1;
            },
            "sum overflow",
        );
        let days = policy.exit_cascade_window_days;
        verify_row12_windows(&report, days)?;
        assert!(matches!(
            verify_row12_windows(&report, 0),
            Err(ScorecardError::InvalidPolicy { .. })
        ));
        let reject_window = |change: fn(&mut Regime2HindcastReport), why: &str| {
            let mut r = report.clone();
            change(&mut r);
            assert!(
                matches!(verify_row12_windows(&r,days),Err(ScorecardError::TamperedProvenance{detail}) if detail.contains(why)),
                "{why}"
            );
        };
        reject_window(|r| r.exit_cascade_months.clear(), "len");
        reject_window(|r| r.exit_cascade_trailing_remainder_days = 0, "remainder");
        reject_window(|r| r.exit_cascade_months[1].month_index = 0, "month_index");
        reject_window(
            |r| r.exit_cascade_months[1].start_date_utc.clear(),
            "start_date",
        );
        reject_window(
            |r| r.exit_cascade_months[1].end_date_utc.clear(),
            "end_date",
        );
        Ok(())
    }

    #[test]
    fn epoch_counts_can_plateau_or_decrease_but_never_recover() -> Result<(), ScorecardError> {
        let summary = |n| EnsembleSummary {
            sample_count: n,
            point_mean: 2.0,
            quantiles: [1.0, 2.0, 3.0],
        };
        let epoch = |ordinal, n| crate::hindcast::EpochHindcastSummary {
            epoch_ordinal: ordinal,
            completion_fraction: n as f64 / 4.0,
            realized_epoch_seconds: summary(n),
            new_difficulty: summary(n),
        };
        check_completed_epochs_support(&[epoch(1, 4), epoch(2, 4), epoch(3, 1)], 4)?;
        for invalid in [epoch(1, 2), epoch(2, 0), epoch(2, 5), epoch(2, 3)] {
            assert!(matches!(
                check_completed_epochs_support(&[epoch(1, 2), invalid], 4),
                Err(ScorecardError::TamperedProvenance { .. })
            ));
        }
        check_conditional_ensemble_support(None, 4, "optional")?;
        for n in 0..=5 {
            assert_eq!(
                check_conditional_ensemble_support(Some(&summary(n)), 4, "optional").is_ok(),
                (1..=4).contains(&n)
            );
            assert_eq!(
                check_full_ensemble_support(&summary(n), 4, "full").is_ok(),
                n == 4
            );
        }
        Ok(())
    }

    #[test]
    fn extended_probability_operators_round_outward_and_preserve_zero() {
        let z = ExtFloat::ZERO;
        let x = ExtFloat::from_f64(6.0);
        let y = ExtFloat::from_f64(0.5);
        assert_eq!(ExtFloat::from_scaled(-1.0, 2), z);
        assert_eq!(ExtFloat::half_of(-1.0), z);
        assert_eq!(
            ExtFloat::half_of(f64::from_bits(1)),
            ExtFloat {
                mant: 0.5,
                exp2: -1074
            }
        );
        assert_eq!(z.cmp_exact(z), Ordering::Equal);
        assert_eq!(z.cmp_exact(x), Ordering::Less);
        assert_eq!(x.cmp_exact(z), Ordering::Greater);
        assert_eq!(y.cmp_exact(x), Ordering::Less);
        for (a, b) in [(x, z), (z, x)] {
            assert_eq!(a.add_down(b), x);
            assert_eq!(a.add_up(b), x);
            assert_eq!(a.mul_down(b), z);
            assert_eq!(a.mul_up(b), z);
        }
        assert_eq!(z.div_down(x), z);
        assert_eq!(z.div_up(x), z);
        for (lo, hi, exact) in [
            (x.mul_down(y), x.mul_up(y), 3.0_f64),
            (x.div_down(y), x.div_up(y), 12.0),
            (x.add_down(y), x.add_up(y), 6.5),
            (y.add_down(x), y.add_up(x), 6.5),
        ] {
            assert_eq!(lo, ExtFloat::from_f64(exact.next_down()));
            assert_eq!(hi, ExtFloat::from_f64(exact.next_up()));
        }
        let unit = ExtFloat::ONE;
        let edge = ExtFloat::from_scaled(1.0, -54);
        let small = ExtFloat::from_scaled(1.0, -55);
        assert_eq!(unit.add_down(edge), ExtFloat::from_f64(1.0_f64.next_down()));
        assert_eq!(small.add_down(unit), unit);
        assert_eq!(unit.add_up(small), ExtFloat::from_f64(1.0_f64.next_up()));
        assert_eq!(y.pow_down(0), unit);
        assert_eq!(y.pow_up(0), unit);
        let half = complement_interval(0.5);
        assert_eq!((half.lo, half.hi), (y, y));
        let below = complement_interval(0.5_f64.next_down());
        assert_eq!(below.lo, ExtFloat::from_f64(0.5_f64.next_down()));
        assert_eq!(below.hi, ExtFloat::from_f64(0.5_f64.next_up()));
    }

    #[test]
    fn binomial_inclusive_tails_match_exact_small_distributions() -> Result<(), ScorecardError> {
        // Four independent trials: integer probability masses with denominator 4^4.
        for (p, mass) in [
            (0.0, [256, 0, 0, 0, 0]),
            (0.25, [81, 108, 54, 12, 1]),
            (0.5, [16, 64, 96, 64, 16]),
            (0.75, [1, 12, 54, 108, 81]),
            (1.0, [0, 0, 0, 0, 256]),
        ] {
            for k in 0..=4 {
                for upper in [false, true] {
                    let terms = if upper { &mass[k..] } else { &mass[..=k] };
                    let exact = f64::from(terms.iter().sum::<i32>()) / 256.0;
                    let (lo, hi) = binom_tail_bounds(k as u32, 4, p, upper);
                    let as_f64 = |x: ExtFloat| libm::ldexp(x.mant, x.exp2 as i32);
                    assert!(as_f64(lo) <= exact && exact <= as_f64(hi));
                    assert!(as_f64(hi) - as_f64(lo) < 1.0e-13);
                    if exact == 0.0 || exact == 1.0 {
                        assert_eq!(lo, hi);
                    }
                }
            }
        }
        assert_eq!(
            bisect_probability(0.0, 1.0, |p| p <= 0.25)?,
            (0.25, 0.25_f64.next_up())
        );
        assert_eq!(
            bisect_probability(0.0, 1.0, |_| false)?,
            (0.0, f64::from_bits(1))
        );
        let tol = MAX_BINOMIAL_CI_ABS_TOL;
        let (lo, hi) = clopper_pearson_binomial_ci(1, 2, 0.5, tol, 2)?;
        let exact = libm::sqrt(0.75);
        assert!(lo <= 1.0 - exact && hi >= exact);
        assert!(1.0 - exact - lo < 1.0e-14 && hi - exact < 1.0e-14);
        assert!(clopper_pearson_binomial_ci(1, 2, 0.5, tol.next_up(), 2).is_err());
        for (k, side) in [(0, "upper"), (2, "lower")] {
            assert!(
                matches!(clopper_pearson_binomial_ci(k,2,0.5,f64::from_bits(1),2),Err(ScorecardError::BinomialDomain{detail}) if detail.contains(side))
            );
        }
        Ok(())
    }
    #[test]
    fn binary_power_scale_floors_subnormals_and_tracks_largest_absolute_exponent() {
        for value in [0.0, f64::from_bits(1), f64::MIN_POSITIVE.next_down()] {
            assert_eq!(binary_power_scale(&[-value]), f64::MIN_POSITIVE);
        }
        for power in [f64::MIN_POSITIVE, 0.125, 8.0, libm::scalbn(1.0, 1023)] {
            for value in [power, power.next_up()] {
                assert_eq!(binary_power_scale(&[power / 4.0, -value, 0.0]), power);
            }
            let prev = (power / 2.0).max(f64::MIN_POSITIVE);
            assert_eq!(binary_power_scale(&[power.next_down()]), prev);
        }
    }

    #[test]
    fn scaled_row_losses_distinguish_signed_errors_weights_and_overflow()
    -> Result<(), ScorecardError> {
        for scale in [1.0, libm::scalbn(1.0, -800), libm::scalbn(1.0, 800)] {
            let pairs = [(scale, 5.0 * scale), (3.0 * scale, scale)];
            let (rmse, signed) = rescaled_rmse_and_msd(&pairs, "rows")?;
            assert_eq!(rmse, libm::sqrt(10.0) * scale);
            assert_eq!(signed, -scale);
            assert_eq!(
                weighted_rescaled_rmse(&[-4.0 * scale, 2.0 * scale], &[1.0, 3.0]),
                libm::sqrt(7.0) * scale
            );
        }
        assert_eq!(weighted_rescaled_rmse(&[-0.0], &[2.0]).to_bits(), 0);
        assert!(rescaled_rmse_and_msd(&[], "empty").is_err());
        for (pair, expected) in [
            ((f64::MAX, -f64::MAX), PairLossError::ResidualOverflow),
            ((f64::NAN, 1.0), PairLossError::NonFinite),
            ((1.0, f64::INFINITY), PairLossError::NonFinite),
        ] {
            assert!(matches!(
                rescaled_rmse_and_msd(&[pair], "invalid"),
                Err(ScorecardError::PairLoss { source, .. }) if source == expected
            ));
        }
        Ok(())
    }

    #[test]
    fn percentile_ci_changes_at_integer_tail_ranks() -> Result<(), ScorecardError> {
        // Nine draws put the two ranks exactly at 2 and 6 for alpha = 1/2.
        let draws = vec![6.0, 5.0, 7.0, -0.0, 4.0, 2.0, 1.0, 8.0, 3.0];
        for (alpha, lower, upper) in [
            (0.5_f64.next_down(), 1.0, 6.0),
            (0.5, 2.0, 6.0),
            (0.5_f64.next_up(), 2.0, 6.0),
            (0.5 - f64::EPSILON, 1.0, 7.0),
        ] {
            assert_eq!(
                equal_tailed_percentile_ci(draws.clone(), alpha, "ranks")?,
                BootstrapConfidenceInterval { lower, upper }
            );
        }
        Ok(())
    }

    #[test]
    fn bootstrap_percentile_indices_ties_and_replication_floor() -> Result<(), ScorecardError> {
        let ci = |draws, alpha| equal_tailed_percentile_ci(draws, alpha, "draws");
        let draws = vec![7.0, 2.0, 5.0, 1.0, 4.0, 3.0, 6.0, 8.0];
        assert_eq!(
            ci(draws.clone(), 0.5)?,
            BootstrapConfidenceInterval {
                lower: 2.0,
                upper: 7.0
            }
        );
        assert_eq!(
            ci(draws.clone(), 0.25)?,
            BootstrapConfidenceInterval {
                lower: 1.0,
                upper: 8.0
            }
        );
        for alpha in [0.0, 0.25_f64.next_down(), 1.0, f64::NAN] {
            assert!(matches!(
                ci(draws.clone(), alpha),
                Err(ScorecardError::InvalidPolicy { .. })
            ));
        }
        assert!(matches!(
            ci(vec![1.0], 0.5),
            Err(ScorecardError::Inference {
                source: InferenceError::TooFewReplications,
                ..
            })
        ));
        assert!(matches!(
            ci(vec![1.0, 2.0, f64::NAN, 4.0], 0.5),
            Err(ScorecardError::Inference {
                source: InferenceError::NonFinite(2),
                ..
            })
        ));
        let settings = StationaryBootstrap {
            seed: [3; 32],
            mean_block_length: 1,
            replications: 4,
        };
        let tied = ForecastPair {
            point: -1.0,
            observed: 2.0,
            quantiles: [1.0, 2.0, 3.0],
        };
        let result = stationary_bootstrap_forecast_cis(&[tied; 2], settings, 0.5, "tie")?;
        let constant = |x| BootstrapConfidenceInterval { lower: x, upper: x };
        assert_eq!(result.rmse, constant(3.0));
        assert_eq!(
            result.exceedance,
            [constant(1.0), constant(0.0), constant(0.0)]
        );
        assert_eq!(
            result.mean_pinball,
            [constant(0.05), constant(0.0), constant(1.0 - 0.95)]
        );
        // With this seed the circular blocks span all three values. Each rotation
        // sums to one, and centering must recover the correctly rounded third.
        assert_eq!(
            stationary_bootstrap_mean_ci(
                &[1.0, 1.0, -1.0],
                StationaryBootstrap {
                    mean_block_length: 1_000_000,
                    ..settings
                },
                0.5,
                "rotations"
            )?,
            constant(1.0 / 3.0)
        );
        for value in [-1.0e200, -1.0e-200, 0.0, 4.5] {
            assert_eq!(
                stationary_bootstrap_mean_ci(&[value; 2], settings, 0.5, "constant")?,
                constant(value)
            );
        }
        assert_eq!(
            binary_power_scale(&[0.0, f64::from_bits(1)]),
            f64::MIN_POSITIVE
        );
        assert_eq!(binary_power_scale(&[2.0, -7.0]), 4.0);
        assert!(
            matches!(try_reserve_scorecard_vec::<f64>(usize::MAX,"mean","draws"),Err(ScorecardError::InvalidPolicy{detail}) if detail.contains("mean: allocation failed for draws"))
        );
        Ok(())
    }

    #[test]
    fn bootstrap_rejects_bad_inputs_before_resampling() {
        let pair = ForecastPair {
            point: 1.0,
            observed: 2.0,
            quantiles: [0.0, 1.0, 2.0],
        };
        let settings = StationaryBootstrap {
            seed: [7; 32],
            mean_block_length: 1,
            replications: 4,
        };
        for (n, block, reps, source) in [
            (1, 1, 4, InferenceError::TooFewObservations),
            (2, 0, 4, InferenceError::InvalidBlockLength),
            (2, 1, 1, InferenceError::TooFewReplications),
        ] {
            let bs = StationaryBootstrap {
                mean_block_length: block,
                replications: reps,
                ..settings
            };
            for err in [
                stationary_bootstrap_forecast_cis(&[pair; 2][..n], bs, 0.5, "test").err(),
                stationary_bootstrap_mean_ci(&[0.0; 2][..n], bs, 0.5, "test").err(),
            ] {
                assert!(
                    matches!(err,Some(ScorecardError::Inference{source:actual,context}) if actual==source && context=="test")
                );
            }
        }
        let huge = StationaryBootstrap {
            replications: usize::MAX,
            ..settings
        };
        assert!(
            matches!(stationary_bootstrap_forecast_cis(&[pair;2],huge,0.5,"layout"),Err(ScorecardError::InvalidPolicy{detail}) if detail.contains("byte layout"))
        );
        assert!(
            matches!(stationary_bootstrap_mean_ci(&[1.0;2],huge,0.5,"layout"),Err(ScorecardError::InvalidPolicy{detail}) if detail.contains("byte layout"))
        );
        assert!(matches!(
            stationary_bootstrap_mean_ci(&[1.0, f64::INFINITY], settings, 0.5, "mean"),
            Err(ScorecardError::Inference {
                source: InferenceError::NonFinite(1),
                ..
            })
        ));
        let check = |p| stationary_bootstrap_forecast_cis(&[pair, p], settings, 0.5, "forecast");
        for invalid in [
            ForecastPair {
                point: f64::NAN,
                ..pair
            },
            ForecastPair {
                observed: f64::INFINITY,
                ..pair
            },
            ForecastPair {
                quantiles: [1.0, f64::NAN, 2.0],
                ..pair
            },
        ] {
            assert!(matches!(
                check(invalid),
                Err(ScorecardError::PairLoss {
                    source: PairLossError::NonFinite,
                    ..
                })
            ));
        }
        assert!(matches!(
            check(ForecastPair {
                point: f64::MAX,
                observed: -f64::MAX,
                ..pair
            }),
            Err(ScorecardError::Scoring {
                source: ScoringError::ResidualOverflow(1),
                ..
            })
        ));
    }

    #[test]
    fn three_way_comparison_counts_only_joint_bins_and_weights_realized_counts()
    -> Result<(), ScorecardError> {
        let curve = |values: [Option<f64>; 5], counts: [usize; 5]| BinnedConditionalCurve {
            bins: values
                .into_iter()
                .enumerate()
                .map(|(i, m)| crate::legacy_matching::PriceBinSummary {
                    bin_index: i,
                    lower_usd: i as f64,
                    upper_usd: (i + 1) as f64,
                    upper_inclusive: i == 4,
                    sample_count: counts[i],
                    conditional_mean: m,
                })
                .collect(),
            in_grid_count: counts.iter().sum(),
            below_grid_count: 0,
            above_grid_count: 0,
        };
        let legacy = curve(
            [None, Some(4.0), Some(8.0), Some(5.0), Some(2.0)],
            [0, 2, 2, 2, 2],
        );
        let model = curve(
            [Some(8.0), Some(1.0), None, Some(5.0), Some(4.0)],
            [2, 2, 0, 2, 2],
        );
        let mut observed = curve(
            [Some(8.0), Some(1.0), Some(8.0), None, Some(4.0)],
            [1, 1, 1, 0, 3],
        );
        let result = compute_three_way_comparison(&legacy, &model, &observed)?;
        assert_eq!(result.joint_bin_indices, vec![1, 4]);
        assert_eq!(result.legacy_spearman_rank_agreement, Some(-1.0));
        assert_eq!(result.v2_spearman_rank_agreement, Some(1.0));
        assert_eq!(result.v2_equal_bin_rmse, 0.0);
        assert_eq!(result.v2_realized_weighted_rmse, 0.0);
        assert!((result.legacy_equal_bin_rmse - libm::sqrt(6.5)).abs() < 1.0e-14);
        assert!((result.legacy_realized_weighted_rmse - libm::sqrt(5.25)).abs() < 1.0e-14);
        assert_eq!(
            result.equal_bin_rmse_diff_v2_minus_legacy,
            -result.legacy_equal_bin_rmse
        );
        assert_eq!(
            result.realized_weighted_rmse_diff_v2_minus_legacy,
            -result.legacy_realized_weighted_rmse
        );
        observed.bins[1].conditional_mean = None;
        let one = compute_three_way_comparison(&legacy, &model, &observed)?;
        assert_eq!(one.joint_bin_indices, vec![4]);
        assert_eq!(one.v2_spearman_rank_agreement, None);
        observed.bins[4].conditional_mean = None;
        assert!(matches!(
            compute_three_way_comparison(&legacy, &model, &observed),
            Err(ScorecardError::LegacyMatching(
                LegacyMatchingError::NoMatchedPopulatedBins
            ))
        ));
        assert_eq!(rescaled_rmse_and_msd(&[(3.0, 3.0)], "row")?, (0.0, 0.0));
        let (rmse, bias) = rescaled_rmse_and_msd(&[(1.0, 4.0), (3.0, 2.0)], "row")?;
        assert!((rmse - libm::sqrt(5.0)).abs() < 1.0e-14);
        assert_eq!(bias, -1.0);
        assert!(rescaled_rmse_and_msd(&[], "row").is_err());
        assert!(matches!(
            rescaled_rmse_and_msd(&[(f64::MAX, -f64::MAX)], "row"),
            Err(ScorecardError::PairLoss {
                source: PairLossError::ResidualOverflow,
                ..
            })
        ));
        assert!(matches!(
            rescaled_rmse_and_msd(&[(0.0, f64::NAN)], "row"),
            Err(ScorecardError::PairLoss {
                source: PairLossError::NonFinite,
                ..
            })
        ));
        Ok(())
    }

    #[test]
    fn missing_active_slots_break_cadence_but_closures_do_not() -> Result<(), ScorecardError> {
        let dates = ["2026-03-01", "2026-03-02", "2026-03-03"];
        let bs = StationaryBootstrap {
            seed: [7; 32],
            mean_block_length: 1,
            replications: 16,
        };
        let pair = |observed| {
            Some(ForecastPair {
                observed,
                point: 0.0,
                quantiles: [0.0, 1.0, 2.0],
            })
        };
        let slots = [pair(1.0), None, pair(3.0)];
        let open = [true; 3];
        for out in [
            evaluate_daily_series(&dates, &slots, 0, bs, "daily")?,
            evaluate_session_series(&dates, &open, &slots, 0, bs, "open")?,
            evaluate_ordinal_series(&[7, 8, 9], &slots, 0, bs, "ordinal")?,
        ] {
            assert_eq!(out.evaluated_pairs, 2);
            assert_eq!(out.scores.rmse, libm::sqrt(5.0));
            assert!(matches!(
                out.inference,
                CadenceInferenceReport::BrokenCadence {
                    missing_active_slots: 1,
                    ..
                }
            ));
        }
        let sessions =
            evaluate_session_series(&dates, &[true, false, true], &slots, 0, bs, "sessions")?;
        let ordinal = evaluate_ordinal_series(&[7, 8], &[slots[0], slots[2]], 0, bs, "steps")?;
        for report in [sessions, ordinal] {
            assert!(
                matches!(report.inference,CadenceInferenceReport::Verified{step_count:2,newey_west_se,stationary_bootstrap_se,..} if newey_west_se.squared_error>0.0 && stationary_bootstrap_se.squared_error>0.0)
            );
        }
        for err in [
            evaluate_daily_series(&dates, &[None; 3], 0, bs, "empty"),
            evaluate_session_series(&dates, &[false; 3], &slots, 0, bs, "empty"),
            evaluate_ordinal_series(&[1], &[None], 0, bs, "empty"),
        ] {
            assert!(matches!(err,Err(ScorecardError::Scoring{context,..}) if context=="empty"));
        }
        assert!(
            matches!(evaluate_ordinal_series(&[1,2],&[slots[0],slots[2]],2,bs,"lag"),Err(ScorecardError::Inference{context,..}) if context=="lag")
        );
        Ok(())
    }
    #[test]
    fn cutoff_includes_same_time_filing_but_excludes_same_time_completed_epoch()
    -> Result<(), Box<dyn std::error::Error>> {
        let root = Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../../..")
            .canonicalize()?;
        let policy = sample_policy();
        let manifest = &policy.evaluation_manifest_rel_path;
        let replay = &policy.consensus_replay_policy;
        let filings = load_verified_public_miner_filings(&root, manifest, &replay.dataset_policy)?;
        let mut current = filings[0].clone();
        let ticker = current.ticker;
        current.is_ai_pivot_cohort = true;
        let cutoff = current.released_at_ms;
        let mut later = current.clone();
        later.released_at_ms += 1;
        later.is_ai_pivot_cohort = false;
        let mut earlier = later.clone();
        earlier.released_at_ms -= 2;
        check_pre_cutoff_ticker_cohorts(
            &[earlier, current.clone(), later.clone()],
            cutoff,
            &[ticker],
            true,
        )?;
        assert!(
            matches!(check_pre_cutoff_ticker_cohorts(&[later],cutoff,&[ticker],false),Err(ScorecardError::PreCutoffTickerCohortMismatch{detail,..}) if detail.contains("no pre-cutoff"))
        );
        let mut conflict = current.clone();
        conflict.is_ai_pivot_cohort = false;
        assert!(
            matches!(check_pre_cutoff_ticker_cohorts(&[current.clone(),conflict],cutoff,&[ticker],true),Err(ScorecardError::PreCutoffTickerCohortMismatch{detail,..}) if detail.contains("conflicting"))
        );
        let mut after = current.clone();
        after.accession_number.push('1');
        after.is_ai_pivot_cohort = false;
        check_pre_cutoff_ticker_cohorts(
            &[current.clone(), after.clone()],
            cutoff,
            &[ticker],
            false,
        )?;
        // Older filing visited after newer filing with opposite flag must not trigger conflict,
        // and duplicate identical filing with matching flag must also succeed.
        check_pre_cutoff_ticker_cohorts(&[after.clone(), current], cutoff, &[ticker], false)?;
        check_pre_cutoff_ticker_cohorts(&[after.clone(), after], cutoff, &[ticker], false)?;

        let records = replay_and_verify_manifest_consensus(&root, manifest, replay)?.epochs;
        let first = records
            .iter()
            .position(|e| e.is_complete_epoch)
            .ok_or("no complete epoch")?;
        let cal = &records[first];
        let ms = parse_rfc3339_utc_ms(&cal.as_of_utc)?;
        let eval = &records[first..=first + 1];
        let complete = core::slice::from_ref(cal);
        assert_eq!(
            check_epoch_boundary(complete, eval, ms, 0)?,
            cal.epoch_index + 1
        );
        for (candidates, blocks) in [(complete, 0), (eval, 1)] {
            assert!(matches!(
                check_epoch_boundary(complete, candidates, ms, blocks),
                Err(ScorecardError::EpochBoundaryMismatch { .. })
            ));
        }
        assert!(check_epoch_boundary(complete, eval, ms - 1, 0).is_err());
        let mut partial = cal.clone();
        partial.is_complete_epoch = false;
        partial.observed_blocks = 1;
        assert_eq!(
            check_epoch_boundary(&[partial], eval, ms - 1, 1)?,
            cal.epoch_index
        );
        Ok(())
    }

    #[test]
    fn cftc_intervals_use_open_left_closed_right_days_and_release_times()
    -> Result<(), Box<dyn std::error::Error>> {
        let (verified, schedule, run) = crate::hindcast::verified_fixture()?;
        let mut report = crate::hindcast::execute_regime2_hindcast(&verified, &schedule, &run)?;
        report.daily.truncate(6);
        let mut policy = sample_policy();
        policy.hac_max_lag_cftc_weeks = 0;
        let origin = parse_utc_civil_day("2026-02-17").ok_or("invalid origin")?;
        let mut day_map = BTreeMap::new();
        for (i, d) in report.daily.iter_mut().enumerate() {
            d.basis_unwind_btc.point_mean = (i + 1) as f64;
            day_map.insert(origin + 1 + i as i64, i);
        }
        let release = |prev: &str, end: &str, ms, change| CftcCotReportRelease {
            report_date_utc: end.into(),
            previous_report_date_utc: Some(prev.into()),
            released_at_ms: ms,
            report_change_btc: Some(change),
            scheduled_released_at_ms: ms,
            standard_133741_created_at_ms: ms,
            standard_133741_updated_at_ms: ms,
            standard_133741_open_interest_contracts: 0,
            micro_133742_created_at_ms: ms,
            micro_133742_updated_at_ms: ms,
            micro_133742_open_interest_contracts: 0,
            futures_open_interest_tenths_btc: 0,
            futures_open_interest_btc: 0.0,
        };
        let evaluate = |rels: &[CftcCotReportRelease], map: &BTreeMap<i64, usize>| {
            evaluate_cftc_interval_contrast(
                rels,
                &report,
                map,
                EvaluationWindowBounds {
                    origin_day: origin,
                    end_day: origin + 4,
                    origin_cutoff_ms: 10,
                    evaluation_as_of_ms: 20,
                },
                &policy,
            )
        };
        let a = release("2026-02-17", "2026-02-19", 11, -3.0);
        let b = release("2026-02-19", "2026-02-21", 20, 1.0);
        let mut excluded = vec![
            release("2026-02-16", "2026-02-18", 11, 1.0),
            release("2026-02-20", "2026-02-22", 20, 1.0),
            release("bad", "bad", 10, 1.0),
            release("bad", "bad", 21, 1.0),
        ];
        assert!(matches!(
            evaluate(&excluded, &day_map),
            Err(ScorecardError::MissingActiveObservation { .. })
        ));
        excluded.extend([a.clone(), b.clone()]);
        let result = evaluate(&excluded, &day_map)?;
        assert_eq!(result.interval_count, 2);
        assert_eq!(result.uniform_span_days, Some(2));
        assert!(result.uniform_contiguous_cadence);
        // Daily sums are 1+2 and 3+4. Signed outflows are 3 and -1.
        assert_eq!(result.signed_net_outflow.mean_signed_difference_btc, 4.0);
        assert_eq!(result.positive_part_unwind.mean_signed_difference_btc, 3.5);
        assert!(result.signed_net_outflow.newey_west_mse_se.is_some());
        for second in [
            release("2026-02-19", "2026-02-20", 20, 1.0),
            release("2026-02-18", "2026-02-20", 20, 1.0),
        ] {
            let irregular = evaluate(&[a.clone(), second], &day_map)?;
            assert!(!irregular.uniform_contiguous_cadence);
            assert_eq!(irregular.uniform_span_days, None);
            assert_eq!(irregular.positive_part_unwind.newey_west_mse_se, None);
            assert_eq!(
                irregular.signed_net_outflow.stationary_bootstrap_mse_se,
                None
            );
        }
        for bad in [
            release("bad", "2026-02-19", 11, 1.0),
            release("2026-02-17", "bad", 11, 1.0),
        ] {
            assert!(matches!(
                evaluate(&[bad], &day_map),
                Err(ScorecardError::InvalidPolicy { .. })
            ));
        }
        day_map.remove(&(origin + 1));
        assert!(matches!(
            evaluate(&excluded, &day_map),
            Err(ScorecardError::MissingActiveObservation { .. })
        ));
        day_map.insert(origin + 1, 6);
        assert!(matches!(
            evaluate(&excluded, &day_map),
            Err(ScorecardError::TamperedProvenance { .. })
        ));
        Ok(())
    }

    #[test]
    fn scorecard_policy_accepts_exact_caps_but_not_invalid_dates_or_probabilities()
    -> Result<(), ScorecardError> {
        let mut base = sample_policy();
        base.binomial_ci_abs_tol = MAX_BINOMIAL_CI_ABS_TOL;
        base.baseline_difficulty_rel_tol = MAX_BASELINE_DIFFICULTY_REL_TOL;
        base.row11_focus_window_end_utc = base.row11_focus_window_start_utc.clone();
        base.max_bootstrap_replications = 64;
        base.validate()?;
        for bad in [0.0, 1.0, f64::INFINITY, f64::NAN] {
            let mut p = base.clone();
            p.bootstrap_ci_alpha = bad;
            assert!(p.validate().is_err());
            p = base.clone();
            p.binomial_ci_alpha = bad;
            assert!(p.validate().is_err());
        }
        let reject = |change: fn(&mut Table3ScorecardPolicy)| {
            let mut p = base.clone();
            change(&mut p);
            assert!(p.validate().is_err());
        };
        reject(|p| p.max_bootstrap_replications = 1);
        reject(|p| p.max_bootstrap_replications = 63);
        reject(|p| p.binomial_ci_abs_tol = MAX_BINOMIAL_CI_ABS_TOL.next_up());
        reject(|p| p.baseline_difficulty_rel_tol = MAX_BASELINE_DIFFICULTY_REL_TOL.next_up());
        reject(|p| p.row11_focus_window_start_utc.clear());
        reject(|p| p.row11_focus_window_end_utc.clear());
        reject(|p| p.row11_focus_window_end_utc = "2026-07-31".into());
        reject(|p| p.row10_filing_period_end_dates_utc[0] = "2026-02-29".into());
        reject(|p| {
            p.row10_filing_period_end_dates_utc[0] = p.row10_filing_period_end_dates_utc[1].clone()
        });
        reject(|p| p.evaluation_as_of_utc.clear());
        reject(|p| p.consensus_replay_policy.difficulty_rel_tol = -1.0);
        for scenario in [7.0, 9.0] {
            check_baseline_difficulty(scenario, 8.0, 0.125)?;
            assert!(check_baseline_difficulty(scenario, 8.0, 0.125_f64.next_down()).is_err());
        }
        assert_eq!(parse_rfc3339_utc_ms("1970-01-01T00:00:01Z")?, 1_000);
        Ok(())
    }

    #[test]
    fn scorecard_mutation_boundaries_and_hash_helpers_are_exact()
    -> Result<(), Box<dyn std::error::Error>> {
        // 1. Table3ScorecardPolicy::validate max_bootstrap_replications < 2 vs == 2 detail checks.
        let mut p1 = sample_policy();
        p1.max_bootstrap_replications = 1;
        match p1.validate() {
            Err(ScorecardError::InvalidPolicy { detail }) => {
                assert!(detail.contains("max_bootstrap_replications must be >= 2"));
            }
            other => return Err(format!("expected >= 2 error, got {other:?}").into()),
        }
        let mut p2 = sample_policy();
        p2.bootstrap_ci_alpha = 0.8;
        p2.bootstrap_daily.replications = 3;
        p2.bootstrap_sessions.replications = 3;
        p2.bootstrap_epochs.replications = 2;
        p2.bootstrap_cftc_weeks.replications = 2;
        p2.max_bootstrap_replications = 2;
        match p2.validate() {
            Err(ScorecardError::InvalidPolicy { detail }) => {
                assert!(detail.contains("exceeds max_bootstrap_replications"));
            }
            other => return Err(format!("expected exceeds max error, got {other:?}").into()),
        }

        // 2. ExtFloat::add_up boundary at diff == 53 vs diff == 54 vs huge diff > i32::MAX.
        let hi = ExtFloat {
            mant: 0.75,
            exp2: 100,
        };
        let lo_53 = ExtFloat {
            mant: 0.75,
            exp2: 47,
        }; // diff == 53 -> +2 ULP
        let lo_54 = ExtFloat {
            mant: 0.75,
            exp2: 46,
        }; // diff == 54 -> +1 ULP
        let lo_huge = ExtFloat {
            mant: 0.75,
            exp2: 100 - (i64::from(i32::MAX) + 77),
        };
        let sum_53 = hi.add_up(lo_53);
        let sum_54 = hi.add_up(lo_54);
        let sum_huge = hi.add_up(lo_huge);
        assert_eq!(sum_54, ExtFloat::from_scaled(hi.mant.next_up(), hi.exp2));
        assert_eq!(sum_huge, sum_54);
        assert_eq!(
            sum_53,
            ExtFloat::from_scaled(hi.mant.next_up().next_up(), hi.exp2)
        );
        assert_eq!(ExtFloat::ZERO.mul_down(hi), ExtFloat::ZERO);
        assert_eq!(hi.mul_down(ExtFloat::ZERO), ExtFloat::ZERO);

        // 3. binom_mode_pivot and binom_tail_bounds k == 0 lower tail & mode tightness.
        assert_eq!(binom_mode_pivot(10, 0.5), 5);
        assert_eq!(binom_mode_pivot(9, 0.3), 3);
        assert_eq!(binom_mode_pivot(10, 1.0), 10);
        assert_eq!(binom_mode_pivot(7, 0.0), 0);
        let q03 = complement_interval(0.3);
        assert_eq!(
            binom_tail_bounds(0, 10, 0.3, false),
            (q03.lo.pow_down(10), q03.hi.pow_up(10))
        );

        // 4. clopper_pearson_binomial_ci exact certified_width boundary (lo at k=n and hi at k=0).
        let half_alpha = ExtFloat::half_of(0.05);
        let (lo_c0, _) = bisect_probability(0.0, 1.0, |mid| {
            binom_tail_bounds(4, 4, mid, true).1.cmp_exact(half_alpha) != Ordering::Greater
        })?;
        let (_, lo_c1) = bisect_probability(lo_c0, 1.0, |mid| {
            binom_tail_bounds(4, 4, mid, true).0.cmp_exact(half_alpha) != Ordering::Greater
        })?;
        let lo_width = (lo_c1 - lo_c0).next_up();
        let (_, hi_c1) = bisect_probability(0.0, 1.0, |mid| {
            binom_tail_bounds(0, 4, mid, false).1.cmp_exact(half_alpha) == Ordering::Greater
        })?;
        let (hi_c0, _) = bisect_probability(0.0, hi_c1, |mid| {
            binom_tail_bounds(0, 4, mid, false).0.cmp_exact(half_alpha) == Ordering::Greater
        })?;
        let hi_width = (hi_c1 - hi_c0).next_up();
        assert!(clopper_pearson_binomial_ci(4, 4, 0.05, lo_width, 4).is_ok());
        assert!(matches!(
            clopper_pearson_binomial_ci(4, 4, 0.05, lo_width.next_down(), 4),
            Err(ScorecardError::BinomialDomain { .. })
        ));
        assert!(clopper_pearson_binomial_ci(0, 4, 0.05, hi_width, 4).is_ok());
        assert!(matches!(
            clopper_pearson_binomial_ci(0, 4, 0.05, hi_width.next_down(), 4),
            Err(ScorecardError::BinomialDomain { .. })
        ));

        // 5. equal_tailed_percentile_ci, stationary_bootstrap_forecast_cis, and stationary_bootstrap_mean_ci.
        assert!(matches!(
            equal_tailed_percentile_ci(vec![1.0], 0.5, "len1"),
            Err(ScorecardError::Inference {
                source: InferenceError::TooFewReplications,
                ..
            })
        ));
        assert!(matches!(
            equal_tailed_percentile_ci(vec![1.0, 2.0], 0.5, "len2"),
            Err(ScorecardError::InvalidPolicy { .. })
        ));
        let pair_a = ForecastPair {
            observed: 10.0,
            point: 11.0,
            quantiles: [9.0, 11.0, 13.0],
        };
        let pair_b = ForecastPair {
            observed: 20.0,
            point: 18.0,
            quantiles: [16.0, 18.0, 22.0],
        };
        let bs_1 = StationaryBootstrap {
            mean_block_length: 2,
            replications: 1,
            seed: [7_u8; 32],
        };
        let bs_2 = StationaryBootstrap {
            mean_block_length: 2,
            replications: 2,
            seed: [7_u8; 32],
        };
        assert!(matches!(
            stationary_bootstrap_forecast_cis(&[pair_a, pair_b], bs_1, 0.5, "f_r1"),
            Err(ScorecardError::Inference {
                source: InferenceError::TooFewReplications,
                ..
            })
        ));
        assert!(matches!(
            stationary_bootstrap_forecast_cis(&[pair_a, pair_b], bs_2, 0.5, "f_r2"),
            Err(ScorecardError::InvalidPolicy { .. })
        ));
        assert!(matches!(
            stationary_bootstrap_mean_ci(&[10.0, 20.0], bs_1, 0.5, "m_r1"),
            Err(ScorecardError::Inference {
                source: InferenceError::TooFewReplications,
                ..
            })
        ));
        assert!(matches!(
            stationary_bootstrap_mean_ci(&[10.0, 20.0], bs_2, 0.5, "m_r2"),
            Err(ScorecardError::InvalidPolicy { .. })
        ));
        let series_vals = [10.0_f64, 20.0, 35.0, 75.0];
        let bs_64 = StationaryBootstrap {
            mean_block_length: 2,
            replications: 64,
            seed: [9_u8; 32],
        };
        let got_mean_ci = stationary_bootstrap_mean_ci(&series_vals, bs_64, 0.25, "nonconst")?;
        let mut oracle_sampler = bootstrap_sampler(bs_64.seed, "nonconst");
        let mut oracle_means = Vec::with_capacity(bs_64.replications);
        for _ in 0..bs_64.replications {
            let mut idx = oracle_sampler(series_vals.len())?;
            let mut acc = series_vals[idx];
            for _ in 1..series_vals.len() {
                idx = if oracle_sampler(bs_64.mean_block_length)? == 0 {
                    oracle_sampler(series_vals.len())?
                } else {
                    (idx + 1) % series_vals.len()
                };
                acc += series_vals[idx];
            }
            oracle_means.push(acc / (series_vals.len() as f64));
        }
        let expected_mean_ci = equal_tailed_percentile_ci(oracle_means, 0.25, "nonconst")?;
        assert!((got_mean_ci.lower - expected_mean_ci.lower).abs() <= 1.0e-12);
        assert!((got_mean_ci.upper - expected_mean_ci.upper).abs() <= 1.0e-12);
        assert!(got_mean_ci.lower < got_mean_ci.upper);

        // 6. compute_perturbed_distribution validation and AlreadyNormalizedEngineOutput scaling.
        let mut shares = BTreeMap::from([(String::from("a"), 0.6), (String::from("b"), 0.4)]);
        for bad_res in [-0.1, f64::INFINITY] {
            match compute_perturbed_distribution(
                &shares,
                bad_res,
                ShareInputKind::UnnormalizedCounts,
                "s",
                0.0,
            ) {
                Err(ScorecardError::InvalidPolicy { detail }) => {
                    assert!(detail.contains("invalid residual_share"));
                }
                Err(other) => {
                    return Err(format!("expected invalid residual_share, got {other:?}").into());
                }
                Ok(_) => return Err("expected invalid residual_share error, got Ok".into()),
            }
        }
        for bad_val in [-0.1, f64::INFINITY, f64::NAN] {
            let bad_map = BTreeMap::from([(String::from("a"), bad_val)]);
            match compute_perturbed_distribution(
                &bad_map,
                0.1,
                ShareInputKind::UnnormalizedCounts,
                "s",
                0.0,
            ) {
                Err(ScorecardError::InvalidPolicy { detail }) => {
                    assert!(detail.contains("invalid named entity share"));
                }
                Err(other) => {
                    return Err(format!("expected invalid named share, got {other:?}").into());
                }
                Ok(_) => return Err("expected invalid named share error, got Ok".into()),
            }
        }
        for (zero_or_overflow, res) in [
            (BTreeMap::from([(String::from("a"), 0.0)]), 0.0),
            (
                BTreeMap::from([(String::from("a"), f64::MAX), (String::from("b"), f64::MAX)]),
                0.0,
            ),
        ] {
            match compute_perturbed_distribution(
                &zero_or_overflow,
                res,
                ShareInputKind::UnnormalizedCounts,
                "s",
                0.0,
            ) {
                Err(ScorecardError::InvalidPolicy { detail }) => {
                    assert!(detail.contains("entity share mass must be positive and finite"));
                }
                Err(other) => {
                    return Err(format!("expected entity share mass err, got {other:?}").into());
                }
                Ok(_) => return Err("expected entity share mass err, got Ok".into()),
            }
        }
        shares.insert(String::from("zero"), 0.0);
        assert!(
            compute_perturbed_distribution(
                &shares,
                0.0,
                ShareInputKind::UnnormalizedCounts,
                "with_zero",
                0.05,
            )
            .is_ok()
        );

        let only_top = BTreeMap::from([(String::from("top"), 0.8), (String::from("z"), 0.0)]);
        assert!(matches!(
            compute_perturbed_distribution(
                &only_top,
                0.0,
                ShareInputKind::AlreadyNormalizedEngineOutput,
                "no_other",
                0.1,
            ),
            Err(ScorecardError::ConcentrationPerturbationOutOfBounds { .. })
        ));
        let top_one = BTreeMap::from([(String::from("top"), 1.0), (String::from("o"), 0.2)]);
        assert!(matches!(
            compute_perturbed_distribution(
                &top_one,
                0.0,
                ShareInputKind::AlreadyNormalizedEngineOutput,
                "rem_zero",
                -0.1,
            ),
            Err(ScorecardError::ConcentrationPerturbationOutOfBounds { .. })
        ));
        let top_with_res = BTreeMap::from([(String::from("top"), 0.8)]);
        assert!(
            compute_perturbed_distribution(
                &top_with_res,
                0.2,
                ShareInputKind::AlreadyNormalizedEngineOutput,
                "res_only_other",
                0.1,
            )
            .is_ok()
        );
        let unnorm_engine = BTreeMap::from([(String::from("a"), 0.5), (String::from("b"), 0.5)]);
        match compute_perturbed_distribution(
            &unnorm_engine,
            0.5,
            ShareInputKind::AlreadyNormalizedEngineOutput,
            "renorm_after",
            0.25,
        )? {
            PerturbationOutcome::Matched(cand) => {
                // Before post-normalization: a=0.75, b=0.25, res=0.25 (mass_after=1.25).
                // Normalized: a=0.60, b=0.20, res=0.20 -> hhi_lb = 0.36 + 0.04 = 0.40.
                assert!((cand.hhi_entity_lower_bound - 0.40).abs() <= 1.0e-12);
                assert!((cand.hhi_entity_upper_bound - 0.68).abs() <= 1.0e-12);
            }
            PerturbationOutcome::Unrankable { .. } => {
                return Err("expected Matched for renorm_after".into());
            }
        }

        // 7. evaluate_cftc_target non-zero forecast & realized squared residuals + overflow.
        let cftc_pairs = [(10.0, 9.0), (20.0, 17.0), (30.0, 25.0), (40.0, 38.0)];
        let cftc_score = evaluate_cftc_target(&cftc_pairs, true, 1, bs_64, "cftc_nonzero")?;
        let cftc_slots: Vec<OrdinalStepSlot> = [1.0, 9.0, 25.0, 4.0]
            .into_iter()
            .enumerate()
            .map(|(i, loss)| OrdinalStepSlot {
                step_index: i as u64,
                loss: Some(loss),
            })
            .collect();
        let verified_cftc = verify_ordinal_step_cadence(&cftc_slots)?;
        let expected_nw = newey_west_cadence_mean_se(&verified_cftc, 1)?;
        assert_eq!(
            cftc_score.newey_west_mse_se,
            Some(normalize_zero(expected_nw))
        );
        assert!(matches!(
            evaluate_cftc_target(&[(1.0e200, 0.0), (0.0, 0.0)], true, 1, bs_64, "cftc_ovf"),
            Err(ScorecardError::PairLoss {
                source: PairLossError::LossOverflow,
                ..
            })
        ));

        // 8. Direct hash_* and hash_*_digest non-emptiness and distinctness checks.
        let empty_hex = Sha256Stream::new().finalize_hex();
        let digest_of = |f: &dyn Fn(&mut Sha256Stream)| {
            let mut h = Sha256Stream::new();
            f(&mut h);
            h.finalize_hex()
        };
        let d_u32_a = digest_of(&|h| hash_u32(h, 7));
        let d_u32_b = digest_of(&|h| hash_u32(h, 8));
        assert_ne!(d_u32_a, empty_hex);
        assert_ne!(d_u32_a, d_u32_b);

        let d_bool_t = digest_of(&|h| hash_bool(h, true));
        let d_bool_f = digest_of(&|h| hash_bool(h, false));
        assert_ne!(d_bool_t, empty_hex);
        assert_ne!(d_bool_t, d_bool_f);

        let scores_sample = ForecastScores {
            count: 3,
            rmse: 1.5,
            mean_pinball: [0.1, 0.5, 0.2],
            exceedance: [0.05, 0.50, 0.95],
        };
        assert_ne!(
            digest_of(&|h| hash_scores_digest(h, &scores_sample)),
            empty_hex
        );
        assert_ne!(digest_of(&|h| hash_bs_digest(h, bs_64)), empty_hex);
        let ci_sample = BootstrapConfidenceInterval {
            lower: 0.2,
            upper: 0.8,
        };
        assert_ne!(digest_of(&|h| hash_ci_digest(h, ci_sample)), empty_hex);
        let conc_ci_some = Some(ConcentrationBootstrapConfidenceIntervals {
            rmse: ci_sample,
            mean_pinball: [ci_sample, ci_sample, ci_sample],
        });
        let d_conc_none = digest_of(&|h| hash_conc_ci_digest(h, &None));
        let d_conc_some = digest_of(&|h| hash_conc_ci_digest(h, &conc_ci_some));
        assert_ne!(d_conc_none, empty_hex);
        assert_ne!(d_conc_some, d_conc_none);

        assert_ne!(
            digest_of(&|h| hash_legacy_calendar_status(
                h,
                &LegacyCalendarStatus::NotApplicable { reason: "r" }
            )),
            empty_hex
        );
        assert_ne!(digest_of(&|h| hash_opt_str(h, &None)), empty_hex);
        assert_ne!(
            digest_of(&|h| hash_opt_str(h, &Some(String::from("x")))),
            digest_of(&|h| hash_opt_str(h, &None))
        );
        let ck_day = CadenceKind::UtcCalendarDay {
            start_date_utc: String::from("2026-02-18"),
            end_date_utc: String::from("2026-02-19"),
        };
        assert_ne!(
            digest_of(&|h| hash_cadence_kind_digest(h, &ck_day)),
            empty_hex
        );
        assert_ne!(
            digest_of(&|h| hash_cadence_error_digest(h, CadenceError::TooFewObservations)),
            empty_hex
        );
        let inf_broken = CadenceInferenceReport::BrokenCadence {
            error: CadenceError::TooFewObservations,
            missing_active_slots: 1,
            detail: String::from("gap"),
        };
        assert_ne!(
            digest_of(&|h| hash_inference_digest(h, &inf_broken)),
            empty_hex
        );
        let cal_eval = CalendarSeriesEvaluation {
            evaluated_pairs: 3,
            scores: scores_sample,
            inference: inf_broken,
        };
        assert_ne!(
            digest_of(&|h| hash_cal_eval_digest(h, &cal_eval)),
            empty_hex
        );
        let ens_sample = EnsembleSummary {
            sample_count: 4,
            point_mean: 1.0,
            quantiles: [0.5, 1.0, 1.5],
        };
        assert_ne!(
            digest_of(&|h| hash_ensemble_digest(h, ens_sample)),
            empty_hex
        );
        let curve_sample = BinnedConditionalCurve {
            in_grid_count: 1,
            below_grid_count: 0,
            above_grid_count: 0,
            bins: Vec::new(),
        };
        assert_ne!(
            digest_of(&|h| hash_binned_curve_digest(h, &curve_sample)),
            empty_hex
        );
        let matched_curve_sample = MatchedBinnedCurveComparison {
            matched_bin_count: 0,
            skipped_candidate_only_bins: 0,
            skipped_reference_only_bins: 0,
            skipped_both_empty_bins: 0,
            equal_bin_rmse: 0.0,
            reference_weighted_rmse: 0.0,
            mean_signed_difference: 0.0,
            max_abs_difference: 0.0,
            spearman_rank_agreement: None,
            matched_bins: Vec::new(),
        };
        assert_ne!(
            digest_of(&|h| hash_matched_curve_digest(h, &matched_curve_sample)),
            empty_hex
        );
        let filing_contrast_sample = MatchedMinerFilingContrast {
            period_end_date_utc: String::from("2026-09-30"),
            evaluation_as_of_ms: 1,
            btc_mark_usd: Some(80_000.0),
            rows: Vec::new(),
            unmatched_miners: Vec::new(),
            spearman_vs_net_debt_ex_btc: None,
            spearman_vs_net_debt_after_btc_mark: None,
            spearman_vs_debt_to_cash_ratio: None,
            operational_ehs_disclosed_count: 0,
            operational_ehs_spearman: None,
        };
        assert_ne!(
            digest_of(&|h| hash_filing_contrast_digest(h, &filing_contrast_sample)),
            empty_hex
        );
        assert_ne!(
            digest_of(&|h| hash_price_bin_status_digest(
                h,
                &PriceBinAtMarkStatus::Evaluated(filing_contrast_sample.clone())
            )),
            empty_hex
        );
        assert_ne!(
            digest_of(&|h| hash_perturbation_digest(
                h,
                &ConcentrationPerturbationEvaluation::UnrankableNoNamedMajority {
                    scenario: String::from("s"),
                    named_total_share: 0.4,
                }
            )),
            empty_hex
        );
        let cascade_sample = MatchedInstitutionalExitCascade {
            rows: Vec::new(),
            opening_institutional_btc: 100.0,
            terminal_month: 8,
            terminal_legacy_cumulative_btc_sold: 10.0,
            terminal_legacy_triggered_holder_count: 1,
            terminal_candidate_cumulative_outflow_btc: 12.0,
            terminal_cumulative_signed_difference_btc: 2.0,
            monthly_outflow_spearman: None,
            cumulative_outflow_spearman: None,
        };
        assert_ne!(
            digest_of(&|h| hash_exit_cascade_digest(h, &cascade_sample)),
            empty_hex
        );
        Ok(())
    }
}
