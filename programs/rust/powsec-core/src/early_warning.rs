//! Operational early-warning indicator validation (`CONCEPT.md` §§2.3, 2.5, 2.7, 4.1–4.2;
//! `PSM-REQ-001`, `PSM-REQ-002`, `PSM-REQ-004`, `PSM-REQ-005`, `PSM-REQ-007`, `PSM-REQ-008`;
//! Gate `M3.3` Slice `3b`).
//!
//! Evaluates the three operational early-warning pillars against SHA-256-pinned empirical
//! calibration/evaluation vintages, Bitcoin consensus replay state, CFTC Commitments of Traders
//! releases, and a verified [`Regime2HindcastReport`]:
//!
//! 1. **Pillar 1 — Hashprice breakeven compression:** derives each miner cohort's marginal
//!    curtailment cutoff, restart threshold, and all-in cash breakeven directly from
//!    `ScenarioConfig`, tracking daily sub-marginal and deficit fleet shares against realized
//!    active-to-equilibrium curtailment stress.
//! 2. **Pillar 2 — `2016`-block epoch dilation and transient attack-cost windows:** replays
//!    completed post-cutoff consensus epochs through `calculate_next_work_required` and evaluates
//!    strictly pre-close intra-epoch daily throughput dilation warnings, confirmation-latency
//!    expansion, and instantaneous majority-attack barrier discounts.
//! 3. **Pillar 3 — Spot ETF, CME basis, and corporate-treasury `mNAV` cascade triggers:** audits
//!    strictly causal pre-cutoff warm-up price parity for ETF momentum triggers, preserves closed
//!    NYSE/CME sessions and unarchived expiry rolls without imputation, tests CME basis hurdle
//!    breaches against weekly CFTC futures-only open-interest intervals, and validates corporate
//!    treasury covenant/`mNAV`/LTV and index-deletion warnings strictly prior to disclosed SEC
//!    Form `8-K` sale windows.
//!
//! Every threshold, horizon, lag, tolerance, significance level, bootstrap configuration, and
//! issuer CIK mapping is supplied explicitly via `VerifiedScenario.config` or
//! [`EarlyWarningPolicy`]. There are no `Default` constructors or hard-coded domain tuning or
//! calendar literals (`PSM-REQ-002`).

use core::fmt;
use std::collections::{BTreeMap, BTreeSet};
use std::path::Path;

use crate::RunProvenance;
use crate::cadence::{
    SessionCalendarSlot, UtcDailyGridSlot, parse_utc_civil_day, verify_active_session_cadence,
    verify_utc_daily_cadence,
};
use crate::consensus::{
    ConsensusError, ConsensusReplayVerificationPolicy, calculate_next_work_required,
    difficulty_from_nbits, parse_nbits_lower_hex8, parse_rfc3339_utc_seconds,
    replay_and_verify_manifest_consensus,
};
use crate::dataset::{
    CftcCotReportRelease, CmeObservationStatus, DatasetError, DatasetMode, DatasetTableKind,
    DatasetVerificationPolicy, EtfAndCmeFlowRecord, TreasurySaleDisclosure,
    load_verified_cftc_cot_releases, load_verified_empirical_table_value,
    load_verified_etf_and_cme_flows, load_verified_treasury_sale_windows,
    verify_dataset_manifest_file, verify_table5_cftc_settlement_join,
};
use crate::dataset_series::{
    BtcSpotAndAiIndexRecord, CorporateTreasuryDailyMnavRecord, DailyChainStatRecord,
    TreasuryIndexEvent, load_verified_btc_spot_and_ai_index_daily,
    load_verified_corporate_treasury_daily_mnav, load_verified_daily_chain_stats,
};
use crate::engine1::derive_equilibrium_hashrate_ehs;
use crate::hindcast::{
    HindcastExecutionPolicy, Regime2HindcastReport, load_verified_regime2_conditioning_schedule,
    verify_regime2_producer_binding,
};
use crate::inference::{
    InferenceError, StationaryBootstrap, newey_west_cadence_mean_se,
    stationary_bootstrap_cadence_mean_se,
};
use crate::scenario::{
    CurtailmentPayoffMode, VerifiedScenario, verify_ex_ante_calibration_scenario,
};
use crate::scorecard::{ScorecardError, clopper_pearson_binomial_ci};
use crate::scoring::{
    ForecastPair, ForecastScores, MeanLossMetric, RankError, ScoringError, evaluate_pair_loss,
    score_forecasts, spearman_rank_agreement,
};
use crate::sha256::Sha256Stream;

/// Seconds per UTC calendar day (`24 * 3600 s`, SI/calendar unit conversion).
const SECONDS_PER_DAY: f64 = 86_400.0;
/// Milliseconds per second (`10^3 ms/s`, SI unit conversion).
const MILLIS_PER_SECOND: i64 = 1_000;
/// Milliseconds per UTC calendar day (`24 * 3600 * 1000 ms`, calendar unit conversion).
const MILLIS_PER_DAY: i64 = 86_400_000;
/// Petahashes per second in one exahash per second (`1 EH/s = 10^3 PH/s`, SI prefix conversion).
const PH_PER_EH: f64 = 1_000.0;
/// Hashes in one exahash (`1 EH = 10^18 hashes`, SI prefix conversion).
const HASHES_PER_EH: f64 = 1.0e18;
/// Daily energy consumption in MWh per PH/s per J/TH (`1 PH/s * 1 J/TH = 1 kW; 24 h = 0.024 MWh`).
const MWH_PER_PH_DAY_PER_J_TH: f64 = 24.0 / 1_000.0;
/// Upper contract tolerance bound for `scorecard::clopper_pearson_binomial_ci`.
const MAX_BINOMIAL_CI_ABS_TOL: f64 = 1.0e-6;

const POLICY_DIGEST_DOMAIN: &[u8] = b"powsec:m3:early-warning-policy:v1\0";
const REPORT_SEAL_DOMAIN: &[u8] = b"powsec:m3:early-warning-report-seal:v1\0";

fn normalize_zero(value: f64) -> f64 {
    if value == 0.0 { 0.0 } else { value }
}

fn checked_finite(value: f64, context: &str, detail: &str) -> Result<f64, EarlyWarningError> {
    if !value.is_finite() {
        return Err(EarlyWarningError::NonFiniteMetric {
            context: String::from(context),
            detail: format!("{detail} produced non-finite value {value}"),
        });
    }
    Ok(normalize_zero(value))
}

fn check_opt_finite(
    value: Option<f64>,
    context: &str,
    detail: &str,
) -> Result<(), EarlyWarningError> {
    if let Some(v) = value {
        let _ = checked_finite(v, context, detail)?;
    }
    Ok(())
}

fn check_opt_pair_finite(
    value: Option<(f64, f64)>,
    context: &str,
    detail: &str,
) -> Result<(), EarlyWarningError> {
    if let Some((lo, hi)) = value {
        let _ = checked_finite(lo, context, detail)?;
        let _ = checked_finite(hi, context, detail)?;
    }
    Ok(())
}

fn validate_positive_i64_horizon(field_name: &str, value: usize) -> Result<(), EarlyWarningError> {
    if value < 1 {
        return Err(EarlyWarningError::InvalidPolicy {
            detail: format!("{field_name} must be >= 1"),
        });
    }
    i64::try_from(value).map_err(|_| EarlyWarningError::InvalidPolicy {
        detail: format!("{field_name}={value} exceeds signed i64 calendar range"),
    })?;
    Ok(())
}

fn is_valid_event_type_label(s: &str) -> bool {
    !s.is_empty() && s.trim() == s && s.is_ascii() && !s.bytes().any(|b| b.is_ascii_control())
}

fn hash_str(h: &mut Sha256Stream, s: &str) {
    h.update(&(s.len() as u64).to_le_bytes());
    h.update(s.as_bytes());
}

fn hash_opt_str(h: &mut Sha256Stream, value: &Option<String>) {
    match value {
        None => h.update(&[0]),
        Some(s) => {
            h.update(&[1]);
            hash_str(h, s);
        }
    }
}

fn hash_bool(h: &mut Sha256Stream, value: bool) {
    h.update(&[u8::from(value)]);
}

fn hash_opt_bool(h: &mut Sha256Stream, value: Option<bool>) {
    match value {
        None => h.update(&[0]),
        Some(v) => {
            h.update(&[1]);
            hash_bool(h, v);
        }
    }
}

fn hash_u8(h: &mut Sha256Stream, value: u8) {
    h.update(&[value]);
}

fn hash_u32(h: &mut Sha256Stream, value: u32) {
    h.update(&value.to_le_bytes());
}

fn hash_opt_u32(h: &mut Sha256Stream, value: Option<u32>) {
    match value {
        None => h.update(&[0]),
        Some(v) => {
            h.update(&[1]);
            hash_u32(h, v);
        }
    }
}

fn hash_i64(h: &mut Sha256Stream, value: i64) {
    h.update(&value.to_le_bytes());
}

fn hash_opt_i64(h: &mut Sha256Stream, value: Option<i64>) {
    match value {
        None => h.update(&[0]),
        Some(v) => {
            h.update(&[1]);
            hash_i64(h, v);
        }
    }
}

fn hash_usize(h: &mut Sha256Stream, value: usize) {
    h.update(&(value as u64).to_le_bytes());
}

fn hash_opt_usize(h: &mut Sha256Stream, value: Option<usize>) {
    match value {
        None => h.update(&[0]),
        Some(v) => {
            h.update(&[1]);
            hash_usize(h, v);
        }
    }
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

fn hash_opt_f64_pair(h: &mut Sha256Stream, value: Option<(f64, f64)>) {
    match value {
        None => h.update(&[0]),
        Some((lo, hi)) => {
            h.update(&[1]);
            hash_f64(h, lo);
            hash_f64(h, hi);
        }
    }
}

fn hash_run_provenance(h: &mut Sha256Stream, p: &RunProvenance) {
    hash_str(h, &p.scenario_id);
    hash_str(h, &p.config_sha256);
    hash_opt_str(h, &p.policy_sha256);
    hash_str(h, &p.schema_sha256);
    hash_str(h, &p.schema_version);
    hash_str(h, &p.dataset_manifest_path);
    hash_str(h, &p.dataset_manifest_sha256);
    hash_str(h, &p.seed_hex);
    hash_str(h, &p.crate_version);
    hash_str(h, &p.target_triple);
}

fn hash_dataset_policy(h: &mut Sha256Stream, p: &DatasetVerificationPolicy) {
    hash_usize(h, p.max_json_depth);
    hash_f64(h, p.signaling_share_abs_tol);
}

fn hash_consensus_replay_policy(h: &mut Sha256Stream, p: &ConsensusReplayVerificationPolicy) {
    hash_dataset_policy(h, &p.dataset_policy);
    hash_u32(h, p.pow_params.pow_limit_nbits);
    hash_i64(h, p.pow_params.target_timespan_seconds);
    hash_u32(h, p.pow_params.retarget_interval_blocks);
    hash_i64(h, p.pow_params.min_timespan_divisor);
    hash_i64(h, p.pow_params.max_timespan_multiplier);
    hash_bool(h, p.pow_params.no_retargeting);
    match p.pow_params.bip54_timewarp {
        None => h.update(&[0]),
        Some(ref b54) => {
            h.update(&[1]);
            hash_i64(h, b54.max_period_start_backwarp_seconds);
            hash_bool(h, b54.enforce_period_end_monotonicity);
        }
    }
    hash_opt_i64(h, p.pow_params.bip94_boundary_grace_seconds);
    hash_u32(h, p.bip110_params.period_blocks);
    hash_u32(h, p.bip110_params.started_start_height);
    hash_u32(h, p.bip110_params.lock_in_threshold_blocks);
    hash_u32(h, p.bip110_params.max_activation_height);
    hash_u32(h, p.bip110_params.active_duration_blocks);
    hash_u32(h, p.bip110_params.version_top_bits_mask);
    hash_u32(h, p.bip110_params.version_top_bits_expected);
    hash_u8(h, p.bip110_params.signal_bit);
    hash_f64(h, p.difficulty_rel_tol);
    hash_f64(h, p.activation_threshold_abs_tol);
}

fn format_utc_civil_day(days_since_epoch: i64) -> String {
    // Howard Hinnant's civil_from_days (exact Gregorian inverse of parse_utc_civil_day).
    let z = days_since_epoch + 719_468;
    let era = z.div_euclid(146_097);
    let doe = z.rem_euclid(146_097);
    let yoe = (doe - doe / 1_460 + doe / 36_524 - doe / 146_096) / 365;
    let y = yoe + era * 400;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let d = doy - (153 * mp + 2) / 5 + 1;
    let m = if mp < 10 { mp + 3 } else { mp - 9 };
    let year = y + i64::from(m <= 2);
    format!("{year:04}-{m:02}-{d:02}")
}

fn parse_rfc3339_utc_ms(ts: &str) -> Result<i64, EarlyWarningError> {
    let secs = parse_rfc3339_utc_seconds(ts).map_err(EarlyWarningError::Consensus)?;
    secs.checked_mul(MILLIS_PER_SECOND)
        .ok_or_else(|| EarlyWarningError::InvalidPolicy {
            detail: format!("UTC timestamp `{ts}` overflows millisecond range"),
        })
}

fn utc_day_start_ms(date_utc: &str, context: &str) -> Result<i64, EarlyWarningError> {
    let day = parse_utc_civil_day(date_utc).ok_or_else(|| EarlyWarningError::InvalidPolicy {
        detail: format!("{context}: invalid UTC date `{date_utc}`"),
    })?;
    day.checked_mul(MILLIS_PER_DAY)
        .ok_or_else(|| EarlyWarningError::InvalidPolicy {
            detail: format!("{context}: UTC date `{date_utc}` overflows millisecond range"),
        })
}

fn utc_day_end_ms(date_utc: &str, context: &str) -> Result<i64, EarlyWarningError> {
    let day = parse_utc_civil_day(date_utc).ok_or_else(|| EarlyWarningError::InvalidPolicy {
        detail: format!("{context}: invalid UTC date `{date_utc}`"),
    })?;
    day.checked_add(1)
        .and_then(|next_day| next_day.checked_mul(MILLIS_PER_DAY))
        .and_then(|next_start_ms| next_start_ms.checked_sub(1))
        .ok_or_else(|| EarlyWarningError::InvalidPolicy {
            detail: format!("{context}: UTC date `{date_utc}` overflows day-end millisecond range"),
        })
}

fn is_valid_sec_cik(cik: &str) -> bool {
    cik.len() == 10 && cik.bytes().all(|b| b.is_ascii_digit())
}

fn is_trimmed_non_empty(s: &str) -> bool {
    !s.is_empty() && s.trim() == s
}

/// Typed errors raised while validating policy, verifying causal provenance, or evaluating
/// operational early-warning indicators.
#[derive(Debug)]
#[non_exhaustive]
pub enum EarlyWarningError {
    /// Policy failed domain, format, range, or coverage validation.
    InvalidPolicy {
        /// Human-readable validation failure detail.
        detail: String,
    },
    /// Scenario, manifest, schedule, or hindcast provenance digests disagreed.
    TamperedProvenance {
        /// Human-readable digest mismatch detail.
        detail: String,
    },
    /// Report integrity check failed after mutation or tampering.
    TamperedReport {
        /// Human-readable seal mismatch detail.
        detail: String,
    },
    /// Timestamp or window ordering violated causal separation between calibration and evaluation.
    CausalBoundaryViolation {
        /// Human-readable boundary violation detail.
        detail: String,
    },
    /// Pre-cutoff Table 2 warm-up price disagreed between calibration and evaluation vintages.
    WarmupParityMismatch {
        /// Offending UTC calendar date (`YYYY-MM-DD`).
        date_utc: String,
        /// Human-readable discrepancy detail.
        detail: String,
    },
    /// Corporate treasury `(entity_id, cik)` mapping disagreed with scenario or Table 6 filings.
    TreasuryEntityCikMismatch {
        /// Corporate treasury entity identifier.
        entity_id: String,
        /// SEC CIK supplied by policy.
        policy_cik: String,
        /// SEC CIK expected from Table 6 filings when known.
        expected_cik: Option<String>,
        /// Human-readable explanation of the mismatch.
        detail: String,
    },
    /// A required empirical observation or forecast row was absent.
    MissingObservation {
        /// Indicator channel or table context.
        context: String,
        /// Missing observation key.
        key: String,
    },
    /// An intermediate or reported metric became non-finite.
    NonFiniteMetric {
        /// Indicator channel or calculation context.
        context: String,
        /// Human-readable detail.
        detail: String,
    },
    /// Underlying empirical dataset manifest or table loader failed.
    Dataset(DatasetError),
    /// Underlying Bitcoin consensus replay verification failed.
    Consensus(ConsensusError),
    /// Underlying cadence verifier rejected a series grid.
    Cadence(crate::cadence::CadenceError),
    /// Underlying forecast scoring failed.
    Scoring(ScoringError),
    /// Underlying Spearman rank agreement failed.
    Rank(RankError),
    /// Underlying dependence-aware inference failed.
    Inference(InferenceError),
    /// Underlying Clopper–Pearson binomial CI computation failed.
    Scorecard(ScorecardError),
}

impl fmt::Display for EarlyWarningError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::InvalidPolicy { detail } => write!(f, "invalid early-warning policy: {detail}"),
            Self::TamperedProvenance { detail } => write!(f, "tampered provenance: {detail}"),
            Self::TamperedReport { detail } => write!(f, "tampered early-warning report: {detail}"),
            Self::CausalBoundaryViolation { detail } => {
                write!(f, "causal boundary violation: {detail}")
            }
            Self::WarmupParityMismatch { date_utc, detail } => {
                write!(f, "warm-up parity mismatch on `{date_utc}`: {detail}")
            }
            Self::TreasuryEntityCikMismatch {
                entity_id,
                policy_cik,
                expected_cik,
                detail,
            } => write!(
                f,
                "treasury entity/CIK mismatch for `{entity_id}` (policy_cik=`{policy_cik}`, expected_cik={expected_cik:?}): {detail}"
            ),
            Self::MissingObservation { context, key } => {
                write!(f, "missing observation in {context} for `{key}`")
            }
            Self::NonFiniteMetric { context, detail } => {
                write!(f, "non-finite metric in {context}: {detail}")
            }
            Self::Dataset(err) => write!(f, "dataset error: {err}"),
            Self::Consensus(err) => write!(f, "consensus error: {err}"),
            Self::Cadence(err) => write!(f, "cadence error: {err}"),
            Self::Scoring(err) => write!(f, "scoring error: {err}"),
            Self::Rank(err) => write!(f, "rank error: {err}"),
            Self::Inference(err) => write!(f, "inference error: {err}"),
            Self::Scorecard(err) => write!(f, "scorecard error: {err}"),
        }
    }
}

impl std::error::Error for EarlyWarningError {
    fn source(&self) -> Option<&(dyn std::error::Error + 'static)> {
        match self {
            Self::Dataset(err) => Some(err),
            Self::Consensus(err) => Some(err),
            Self::Cadence(err) => Some(err),
            Self::Scoring(err) => Some(err),
            Self::Rank(err) => Some(err),
            Self::Inference(err) => Some(err),
            Self::Scorecard(err) => Some(err),
            Self::InvalidPolicy { .. }
            | Self::TamperedProvenance { .. }
            | Self::TamperedReport { .. }
            | Self::CausalBoundaryViolation { .. }
            | Self::WarmupParityMismatch { .. }
            | Self::TreasuryEntityCikMismatch { .. }
            | Self::MissingObservation { .. }
            | Self::NonFiniteMetric { .. } => None,
        }
    }
}

/// Caller-supplied policy governing all operational early-warning thresholds, lookback/forward
/// windows, CIK bindings, and statistical inference settings (`PSM-REQ-002`).
#[derive(Debug, Clone, PartialEq)]
pub struct EarlyWarningPolicy {
    /// Repository-relative path to the SHA-256-pinned empirical evaluation manifest.
    pub evaluation_manifest_rel_path: String,
    /// Repository-relative path to the SHA-256-pinned empirical CFTC COT release manifest.
    pub cftc_cot_manifest_rel_path: String,
    /// Evaluation information cutoff timestamp (`RFC 3339` UTC ending in `Z`).
    pub evaluation_as_of_utc: String,
    /// Consensus replay verification policy for Pillar 2 epoch checks.
    pub consensus_replay_policy: ConsensusReplayVerificationPolicy,
    /// Explicit mapping from corporate treasury `entity_id` to 10-digit SEC issuer CIK.
    pub corporate_treasury_cik_by_entity_id: BTreeMap<String, String>,
    /// Explicit set of recognized index event-type identifiers representing approved index deletions.
    pub approved_index_deletion_event_types: BTreeSet<String>,
    /// Minimum sub-marginal installed fleet share in `(0.0, 1.0]` activating Pillar 1 warnings.
    pub min_sub_marginal_fleet_share_warning: f64,
    /// Realized active-to-equilibrium hashrate ratio threshold in `(0.0, 1.0)` defining retreat stress.
    pub hashrate_retreat_phi_threshold: f64,
    /// Strictly forward UTC-day horizon (`>= 1`) for Pillar 1 uncensored evaluation.
    pub hashprice_forward_horizon_days: usize,
    /// Intra-epoch daily active-to-equilibrium ratio threshold in `(0.0, 1.0)` activating Pillar 2 warnings.
    pub daily_phi_dilation_warning_threshold: f64,
    /// Strictly forward UTC-day horizon (`>= 1`) predicting downward-retarget epoch closures.
    pub daily_dilation_forward_horizon_days: usize,
    /// Completed-epoch duration dilation multiple (`> 1.0`) defining an epoch dilation event.
    pub epoch_dilation_event_threshold: f64,
    /// Trailing negative BTC log-return magnitude (`>= 0.0`) activating ETF momentum warnings.
    pub etf_negative_momentum_warning_threshold: f64,
    /// Daily net redemption magnitude (`> 0.0`, `BTC/day`) defining an acute ETF outflow event.
    pub etf_acute_outflow_event_btc: f64,
    /// Strictly forward active NYSE session horizon (`>= 1`) for ETF uncensored evaluation.
    pub etf_forward_horizon_sessions: usize,
    /// Observed CME session lookback count (`>= 1`) strictly up to the prior CFTC report date.
    pub cme_pre_interval_lookback_sessions: usize,
    /// Tuesday-to-Tuesday futures-only OI contraction (`> 0.0`, `BTC`) defining an acute unwind event.
    pub cme_acute_oi_unwind_btc: f64,
    /// Gross `mNAV` parity compression warning threshold (`> 0.0`).
    pub mnav_parity_warning_threshold: f64,
    /// UTC-day lookback window (`>= 1`) strictly before a Form `8-K` sale window start date.
    pub treasury_sale_pre_window_lookback_days: usize,
    /// Minimum number of simultaneously active pillars (`1..=3`) activating composite warnings.
    pub composite_min_active_pillars_warning: u8,
    /// Daily BTC log-return drop magnitude (`> 0.0`) defining an acute systemic drop event.
    pub acute_btc_daily_drop_log_threshold: f64,
    /// Strictly forward UTC-day horizon (`>= 1`) for composite uncensored evaluation.
    pub composite_forward_horizon_days: usize,
    /// Two-sided significance level `alpha` in `(0.0, 1.0)` for exact Clopper–Pearson CIs.
    pub binomial_confidence_alpha: f64,
    /// Target bisection width tolerance in `(0.0, 1.0e-6]` for exact Clopper–Pearson CIs.
    pub binomial_ci_abs_tol: f64,
    /// Maximum permitted trial count (`>= 1`) for exact Clopper–Pearson CIs.
    pub binomial_max_trials: u32,
    /// Maximum Bartlett lag for Newey–West mean-squared-error standard errors.
    pub newey_west_max_lag: usize,
    /// Stationary circular block-bootstrap parameters for mean-squared-error standard errors.
    pub stationary_bootstrap: StationaryBootstrap,
}

impl EarlyWarningPolicy {
    /// Validates every threshold, horizon, lag, CIK format, significance level, and nested policy.
    ///
    /// # Errors
    ///
    /// Returns [`EarlyWarningError::InvalidPolicy`] or [`EarlyWarningError::Consensus`] on any
    /// invalid parameter.
    pub fn validate(&self) -> Result<(), EarlyWarningError> {
        if !is_trimmed_non_empty(&self.evaluation_manifest_rel_path) {
            return Err(EarlyWarningError::InvalidPolicy {
                detail: String::from("evaluation_manifest_rel_path must be non-empty and trimmed"),
            });
        }
        if !is_trimmed_non_empty(&self.cftc_cot_manifest_rel_path) {
            return Err(EarlyWarningError::InvalidPolicy {
                detail: String::from("cftc_cot_manifest_rel_path must be non-empty and trimmed"),
            });
        }
        parse_rfc3339_utc_ms(&self.evaluation_as_of_utc)?;
        self.consensus_replay_policy
            .validate()
            .map_err(EarlyWarningError::Consensus)?;

        let mut seen_ciks = BTreeSet::new();
        for (entity_id, cik) in &self.corporate_treasury_cik_by_entity_id {
            if !is_trimmed_non_empty(entity_id) {
                return Err(EarlyWarningError::InvalidPolicy {
                    detail: String::from(
                        "corporate_treasury_cik_by_entity_id keys must be non-empty and trimmed",
                    ),
                });
            }
            if !is_valid_sec_cik(cik) {
                return Err(EarlyWarningError::InvalidPolicy {
                    detail: format!("invalid 10-digit SEC CIK `{cik}` for entity `{entity_id}`"),
                });
            }
            if !seen_ciks.insert(cik.as_str()) {
                return Err(EarlyWarningError::InvalidPolicy {
                    detail: format!(
                        "duplicate SEC CIK `{cik}` mapped in corporate_treasury_cik_by_entity_id"
                    ),
                });
            }
        }
        for event_type in &self.approved_index_deletion_event_types {
            if !is_valid_event_type_label(event_type) {
                return Err(EarlyWarningError::InvalidPolicy {
                    detail: format!(
                        "approved_index_deletion_event_types entry `{event_type}` must be non-empty, ASCII trimmed, and free of control characters"
                    ),
                });
            }
        }

        if !self.min_sub_marginal_fleet_share_warning.is_finite()
            || self.min_sub_marginal_fleet_share_warning <= 0.0
            || self.min_sub_marginal_fleet_share_warning > 1.0
        {
            return Err(EarlyWarningError::InvalidPolicy {
                detail: String::from(
                    "min_sub_marginal_fleet_share_warning must be finite and in (0.0, 1.0]",
                ),
            });
        }
        if !self.hashrate_retreat_phi_threshold.is_finite()
            || self.hashrate_retreat_phi_threshold <= 0.0
            || self.hashrate_retreat_phi_threshold >= 1.0
        {
            return Err(EarlyWarningError::InvalidPolicy {
                detail: String::from(
                    "hashrate_retreat_phi_threshold must be finite and in (0.0, 1.0)",
                ),
            });
        }
        validate_positive_i64_horizon(
            "hashprice_forward_horizon_days",
            self.hashprice_forward_horizon_days,
        )?;
        if !self.daily_phi_dilation_warning_threshold.is_finite()
            || self.daily_phi_dilation_warning_threshold <= 0.0
            || self.daily_phi_dilation_warning_threshold >= 1.0
        {
            return Err(EarlyWarningError::InvalidPolicy {
                detail: String::from(
                    "daily_phi_dilation_warning_threshold must be finite and in (0.0, 1.0)",
                ),
            });
        }
        validate_positive_i64_horizon(
            "daily_dilation_forward_horizon_days",
            self.daily_dilation_forward_horizon_days,
        )?;
        if !self.epoch_dilation_event_threshold.is_finite()
            || self.epoch_dilation_event_threshold <= 1.0
        {
            return Err(EarlyWarningError::InvalidPolicy {
                detail: String::from("epoch_dilation_event_threshold must be finite and > 1.0"),
            });
        }
        if !self.etf_negative_momentum_warning_threshold.is_finite()
            || self.etf_negative_momentum_warning_threshold < 0.0
        {
            return Err(EarlyWarningError::InvalidPolicy {
                detail: String::from(
                    "etf_negative_momentum_warning_threshold must be finite and >= 0.0",
                ),
            });
        }
        if !self.etf_acute_outflow_event_btc.is_finite() || self.etf_acute_outflow_event_btc <= 0.0
        {
            return Err(EarlyWarningError::InvalidPolicy {
                detail: String::from("etf_acute_outflow_event_btc must be finite and > 0.0"),
            });
        }
        validate_positive_i64_horizon(
            "etf_forward_horizon_sessions",
            self.etf_forward_horizon_sessions,
        )?;
        validate_positive_i64_horizon(
            "cme_pre_interval_lookback_sessions",
            self.cme_pre_interval_lookback_sessions,
        )?;
        if !self.cme_acute_oi_unwind_btc.is_finite() || self.cme_acute_oi_unwind_btc <= 0.0 {
            return Err(EarlyWarningError::InvalidPolicy {
                detail: String::from("cme_acute_oi_unwind_btc must be finite and > 0.0"),
            });
        }
        if !self.mnav_parity_warning_threshold.is_finite()
            || self.mnav_parity_warning_threshold <= 0.0
        {
            return Err(EarlyWarningError::InvalidPolicy {
                detail: String::from("mnav_parity_warning_threshold must be finite and > 0.0"),
            });
        }
        validate_positive_i64_horizon(
            "treasury_sale_pre_window_lookback_days",
            self.treasury_sale_pre_window_lookback_days,
        )?;
        if !(1..=3).contains(&self.composite_min_active_pillars_warning) {
            return Err(EarlyWarningError::InvalidPolicy {
                detail: String::from("composite_min_active_pillars_warning must be in 1..=3"),
            });
        }
        if !self.acute_btc_daily_drop_log_threshold.is_finite()
            || self.acute_btc_daily_drop_log_threshold <= 0.0
        {
            return Err(EarlyWarningError::InvalidPolicy {
                detail: String::from("acute_btc_daily_drop_log_threshold must be finite and > 0.0"),
            });
        }
        validate_positive_i64_horizon(
            "composite_forward_horizon_days",
            self.composite_forward_horizon_days,
        )?;
        if !self.binomial_confidence_alpha.is_finite()
            || self.binomial_confidence_alpha <= 0.0
            || self.binomial_confidence_alpha >= 1.0
        {
            return Err(EarlyWarningError::InvalidPolicy {
                detail: String::from("binomial_confidence_alpha must be finite and in (0.0, 1.0)"),
            });
        }
        if !self.binomial_ci_abs_tol.is_finite()
            || self.binomial_ci_abs_tol <= 0.0
            || self.binomial_ci_abs_tol > MAX_BINOMIAL_CI_ABS_TOL
        {
            return Err(EarlyWarningError::InvalidPolicy {
                detail: format!(
                    "binomial_ci_abs_tol must be finite and in (0.0, {MAX_BINOMIAL_CI_ABS_TOL}]"
                ),
            });
        }
        if self.binomial_max_trials < 1 {
            return Err(EarlyWarningError::InvalidPolicy {
                detail: String::from("binomial_max_trials must be >= 1"),
            });
        }
        if self.stationary_bootstrap.mean_block_length < 1 {
            return Err(EarlyWarningError::InvalidPolicy {
                detail: String::from("stationary_bootstrap.mean_block_length must be >= 1"),
            });
        }
        if self.stationary_bootstrap.replications < 2 {
            return Err(EarlyWarningError::InvalidPolicy {
                detail: String::from("stationary_bootstrap.replications must be >= 2"),
            });
        }
        Ok(())
    }

    /// Computes a deterministic domain-separated SHA-256 digest over all effective policy fields,
    /// normalizing `-0.0` to `0.0`.
    #[must_use]
    pub fn effective_policy_sha256(&self) -> String {
        let mut h = Sha256Stream::new();
        h.update(POLICY_DIGEST_DOMAIN);
        hash_str(&mut h, &self.evaluation_manifest_rel_path);
        hash_str(&mut h, &self.cftc_cot_manifest_rel_path);
        hash_str(&mut h, &self.evaluation_as_of_utc);
        hash_consensus_replay_policy(&mut h, &self.consensus_replay_policy);
        hash_usize(&mut h, self.corporate_treasury_cik_by_entity_id.len());
        for (entity_id, cik) in &self.corporate_treasury_cik_by_entity_id {
            hash_str(&mut h, entity_id);
            hash_str(&mut h, cik);
        }
        hash_usize(&mut h, self.approved_index_deletion_event_types.len());
        for event_type in &self.approved_index_deletion_event_types {
            hash_str(&mut h, event_type);
        }
        hash_f64(&mut h, self.min_sub_marginal_fleet_share_warning);
        hash_f64(&mut h, self.hashrate_retreat_phi_threshold);
        hash_usize(&mut h, self.hashprice_forward_horizon_days);
        hash_f64(&mut h, self.daily_phi_dilation_warning_threshold);
        hash_usize(&mut h, self.daily_dilation_forward_horizon_days);
        hash_f64(&mut h, self.epoch_dilation_event_threshold);
        hash_f64(&mut h, self.etf_negative_momentum_warning_threshold);
        hash_f64(&mut h, self.etf_acute_outflow_event_btc);
        hash_usize(&mut h, self.etf_forward_horizon_sessions);
        hash_usize(&mut h, self.cme_pre_interval_lookback_sessions);
        hash_f64(&mut h, self.cme_acute_oi_unwind_btc);
        hash_f64(&mut h, self.mnav_parity_warning_threshold);
        hash_usize(&mut h, self.treasury_sale_pre_window_lookback_days);
        hash_u8(&mut h, self.composite_min_active_pillars_warning);
        hash_f64(&mut h, self.acute_btc_daily_drop_log_threshold);
        hash_usize(&mut h, self.composite_forward_horizon_days);
        hash_f64(&mut h, self.binomial_confidence_alpha);
        hash_f64(&mut h, self.binomial_ci_abs_tol);
        hash_u32(&mut h, self.binomial_max_trials);
        hash_usize(&mut h, self.newey_west_max_lag);
        hash_usize(&mut h, self.stationary_bootstrap.mean_block_length);
        hash_usize(&mut h, self.stationary_bootstrap.replications);
        h.update(&self.stationary_bootstrap.seed);
        h.finalize_hex()
    }
}

/// Binary warning-vs-event contingency summary with exact two-sided Clopper–Pearson i.i.d.
/// binomial reference intervals.
///
/// The Clopper–Pearson intervals are exact for i.i.d. binomial trials matching the observed
/// class counts, **not** guaranteed-coverage time-series intervals under serially correlated or
/// overlapping forward evaluation horizons. Continuous mean-squared-error uncertainty uses
/// dependence-aware Newey–West HAC and stationary circular block-bootstrap standard errors
/// (`CONCEPT.md` §4.2).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct BinaryClassificationSummary {
    /// Total evaluated `(warning, event)` pairs (`TP + FP + FN + TN`).
    pub sample_count: usize,
    /// True positives (`warning && event`).
    pub true_positives: u32,
    /// False positives (`warning && !event`).
    pub false_positives: u32,
    /// False negatives (`!warning && event`).
    pub false_negatives: u32,
    /// True negatives (`!warning && !event`).
    pub true_negatives: u32,
    /// Hit rate / recall `TP / (TP + FN)` when `TP + FN > 0`.
    pub hit_rate_recall: Option<f64>,
    /// Exact two-sided Clopper–Pearson i.i.d. binomial reference interval for `hit_rate_recall`
    /// when `TP + FN > 0` (not guaranteed-coverage under overlapping forward horizons; continuous
    /// MSE uncertainty uses Newey–West HAC and stationary circular block-bootstrap SEs).
    pub hit_rate_clopper_pearson_ci: Option<(f64, f64)>,
    /// False-alarm rate `FP / (FP + TN)` when `FP + TN > 0`.
    pub false_alarm_rate: Option<f64>,
    /// Exact two-sided Clopper–Pearson i.i.d. binomial reference interval for `false_alarm_rate`
    /// when `FP + TN > 0` (not guaranteed-coverage under overlapping forward horizons; continuous
    /// MSE uncertainty uses Newey–West HAC and stationary circular block-bootstrap SEs).
    pub false_alarm_clopper_pearson_ci: Option<(f64, f64)>,
    /// Positive predictive value `TP / (TP + FP)` when `TP + FP > 0`.
    pub precision: Option<f64>,
    /// Hanssen–Kuipers skill score `hit_rate_recall - false_alarm_rate` when both classes exist.
    pub hanssen_kuipers_skill_score: Option<f64>,
}

/// Computes binary classification metrics and exact two-sided Clopper–Pearson i.i.d. binomial
/// reference intervals over `(warning, event)` pairs.
///
/// The returned intervals assume i.i.d. binomial trials for the observed class counts and are
/// not guaranteed-coverage time-series intervals under overlapping forward horizons. Continuous
/// MSE uncertainty is evaluated separately with Newey–West HAC and stationary circular
/// block-bootstrap SEs (`CONCEPT.md` §4.2).
///
/// # Errors
///
/// Returns [`EarlyWarningError::InvalidPolicy`] if counts exceed `u32` range, or propagates
/// [`EarlyWarningError::Scorecard`] on invalid Clopper–Pearson domain arguments.
pub fn compute_binary_classification(
    pairs: &[(bool, bool)],
    alpha: f64,
    abs_tol: f64,
    max_trials: u32,
) -> Result<BinaryClassificationSummary, EarlyWarningError> {
    let mut tp = 0_u32;
    let mut fp = 0_u32;
    let mut fn_count = 0_u32;
    let mut tn = 0_u32;
    for &(warning, event) in pairs {
        match (warning, event) {
            (true, true) => {
                tp = tp
                    .checked_add(1)
                    .ok_or_else(|| EarlyWarningError::InvalidPolicy {
                        detail: String::from("true_positives overflowed u32"),
                    })?;
            }
            (true, false) => {
                fp = fp
                    .checked_add(1)
                    .ok_or_else(|| EarlyWarningError::InvalidPolicy {
                        detail: String::from("false_positives overflowed u32"),
                    })?;
            }
            (false, true) => {
                fn_count =
                    fn_count
                        .checked_add(1)
                        .ok_or_else(|| EarlyWarningError::InvalidPolicy {
                            detail: String::from("false_negatives overflowed u32"),
                        })?;
            }
            (false, false) => {
                tn = tn
                    .checked_add(1)
                    .ok_or_else(|| EarlyWarningError::InvalidPolicy {
                        detail: String::from("true_negatives overflowed u32"),
                    })?;
            }
        }
    }
    let pos_total = tp
        .checked_add(fn_count)
        .ok_or_else(|| EarlyWarningError::InvalidPolicy {
            detail: String::from("positive class count overflowed u32"),
        })?;
    let neg_total = fp
        .checked_add(tn)
        .ok_or_else(|| EarlyWarningError::InvalidPolicy {
            detail: String::from("negative class count overflowed u32"),
        })?;
    let warn_total = tp
        .checked_add(fp)
        .ok_or_else(|| EarlyWarningError::InvalidPolicy {
            detail: String::from("warning count overflowed u32"),
        })?;

    let (hit_rate_recall, hit_rate_clopper_pearson_ci) = if pos_total > 0 {
        let rate = normalize_zero(f64::from(tp) / f64::from(pos_total));
        let (lo, hi) = clopper_pearson_binomial_ci(tp, pos_total, alpha, abs_tol, max_trials)
            .map_err(EarlyWarningError::Scorecard)?;
        (Some(rate), Some((normalize_zero(lo), normalize_zero(hi))))
    } else {
        (None, None)
    };
    let (false_alarm_rate, false_alarm_clopper_pearson_ci) = if neg_total > 0 {
        let rate = normalize_zero(f64::from(fp) / f64::from(neg_total));
        let (lo, hi) = clopper_pearson_binomial_ci(fp, neg_total, alpha, abs_tol, max_trials)
            .map_err(EarlyWarningError::Scorecard)?;
        (Some(rate), Some((normalize_zero(lo), normalize_zero(hi))))
    } else {
        (None, None)
    };
    let precision = (warn_total > 0).then(|| normalize_zero(f64::from(tp) / f64::from(warn_total)));
    let hanssen_kuipers_skill_score = match (hit_rate_recall, false_alarm_rate) {
        (Some(h), Some(f)) => Some(normalize_zero(h - f)),
        _ => None,
    };

    Ok(BinaryClassificationSummary {
        sample_count: pairs.len(),
        true_positives: tp,
        false_positives: fp,
        false_negatives: fn_count,
        true_negatives: tn,
        hit_rate_recall,
        hit_rate_clopper_pearson_ci,
        false_alarm_rate,
        false_alarm_clopper_pearson_ci,
        precision,
        hanssen_kuipers_skill_score,
    })
}

/// Strictly forward binary evaluation excluding right-censored tail origins.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct UncensoredForwardHorizonSummary {
    /// Forward window length in observation steps (`>= 1`).
    pub horizon_steps: usize,
    /// Total ordered observations supplied before tail exclusion.
    pub total_observations: usize,
    /// Number of trailing observations excluded to avoid right-censoring (`min(total, horizon)`).
    pub right_censored_tail_excluded: usize,
    /// Classification metrics across all uncensored origin indices `0..(total - horizon)`.
    pub classification: BinaryClassificationSummary,
}

/// Evaluates whether `warnings[i]` predicts at least one `events[j]` for `j in (i + 1)..=(i + horizon_steps)`,
/// strictly excluding trailing origins with fewer than `horizon_steps` future observations.
///
/// # Errors
///
/// Returns [`EarlyWarningError::InvalidPolicy`] when slice lengths differ or `horizon_steps == 0`,
/// or propagates [`EarlyWarningError::Scorecard`] from classification CIs.
pub fn compute_uncensored_forward_horizon(
    warnings: &[bool],
    events: &[bool],
    horizon_steps: usize,
    alpha: f64,
    abs_tol: f64,
    max_trials: u32,
) -> Result<UncensoredForwardHorizonSummary, EarlyWarningError> {
    if warnings.len() != events.len() {
        return Err(EarlyWarningError::InvalidPolicy {
            detail: format!(
                "forward horizon input length mismatch: warnings={} vs events={}",
                warnings.len(),
                events.len()
            ),
        });
    }
    if horizon_steps < 1 {
        return Err(EarlyWarningError::InvalidPolicy {
            detail: String::from("horizon_steps must be >= 1"),
        });
    }
    let total = warnings.len();
    let excluded = total.min(horizon_steps);
    let pairs: Vec<(bool, bool)> = if total <= horizon_steps {
        Vec::new()
    } else {
        let mut out = Vec::with_capacity(total - horizon_steps);
        for (i, &warning) in warnings.iter().enumerate().take(total - horizon_steps) {
            let forward_event = events
                .get((i + 1)..=(i + horizon_steps))
                .is_some_and(|slice| slice.iter().any(|&e| e));
            out.push((warning, forward_event));
        }
        out
    };
    let classification = compute_binary_classification(&pairs, alpha, abs_tol, max_trials)?;
    Ok(UncensoredForwardHorizonSummary {
        horizon_steps,
        total_observations: total,
        right_censored_tail_excluded: excluded,
        classification,
    })
}

/// Episode-onset lead-time summary counting contiguous event clusters once.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct EpisodeOnsetLeadSummary {
    /// Strict ex-ante lookback steps (`>= 1`) checked prior to each verifiable onset.
    pub lookback_steps: usize,
    /// Total distinct episode onsets across the sequence (`event[i] && (i == 0 || !event[i - 1])`).
    pub total_episode_onsets: usize,
    /// Distinct episode onsets with at least one prior observation (`i >= 1`).
    pub verifiable_post_origin_onsets: usize,
    /// Verifiable onsets preceded by at least one warning within `[i - lookback, i - 1]`.
    pub warned_onsets: usize,
    /// Fraction `warned_onsets / verifiable_post_origin_onsets` when verifiable onsets exist.
    pub onset_recall: Option<f64>,
    /// Minimum earliest lead time (in steps) among warned verifiable onsets.
    pub min_earliest_lead_steps: Option<usize>,
    /// Maximum earliest lead time (in steps) among warned verifiable onsets.
    pub max_earliest_lead_steps: Option<usize>,
}

/// Counts contiguous event episode onsets and evaluates strictly prior warning lead times.
///
/// # Errors
///
/// Returns [`EarlyWarningError::InvalidPolicy`] when slice lengths differ or `lookback_steps == 0`.
pub fn compute_episode_onset_lead(
    warnings: &[bool],
    events: &[bool],
    lookback_steps: usize,
) -> Result<EpisodeOnsetLeadSummary, EarlyWarningError> {
    if warnings.len() != events.len() {
        return Err(EarlyWarningError::InvalidPolicy {
            detail: format!(
                "episode onset input length mismatch: warnings={} vs events={}",
                warnings.len(),
                events.len()
            ),
        });
    }
    if lookback_steps < 1 {
        return Err(EarlyWarningError::InvalidPolicy {
            detail: String::from("lookback_steps must be >= 1"),
        });
    }
    let mut total_episode_onsets = 0_usize;
    let mut verifiable_post_origin_onsets = 0_usize;
    let mut warned_onsets = 0_usize;
    let mut min_lead: Option<usize> = None;
    let mut max_lead: Option<usize> = None;

    for (i, &event) in events.iter().enumerate() {
        let is_onset = event && (i == 0 || !events.get(i - 1).copied().unwrap_or(false));
        if !is_onset {
            continue;
        }
        total_episode_onsets += 1;
        if i == 0 {
            continue;
        }
        verifiable_post_origin_onsets += 1;
        let start = i.saturating_sub(lookback_steps);
        if let Some(window) = warnings.get(start..i)
            && let Some(offset) = window.iter().position(|&w| w)
        {
            let earliest_idx = start + offset;
            let lead = i - earliest_idx;
            warned_onsets += 1;
            min_lead = Some(min_lead.map_or(lead, |cur| cur.min(lead)));
            max_lead = Some(max_lead.map_or(lead, |cur| cur.max(lead)));
        }
    }

    let onset_recall = (verifiable_post_origin_onsets > 0)
        .then(|| normalize_zero(warned_onsets as f64 / verifiable_post_origin_onsets as f64));

    Ok(EpisodeOnsetLeadSummary {
        lookback_steps,
        total_episode_onsets,
        verifiable_post_origin_onsets,
        warned_onsets,
        onset_recall,
        min_earliest_lead_steps: min_lead,
        max_earliest_lead_steps: max_lead,
    })
}

/// Comparison between hindcast forecasts and realized early-warning indicator observations.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct ContinuousSeriesComparison {
    /// Number of paired `(forecast, observed)` observations evaluated.
    pub pair_count: usize,
    /// Full quantile and exceedance forecast scores when quantile forecasts are available.
    pub quantile_scores: Option<ForecastScores>,
    /// Root-mean-square point error in the indicator's native units (`None` when `pair_count == 0`).
    pub point_rmse: Option<f64>,
    /// Arithmetic mean signed error `mean(forecast - observed)` in the indicator's native units (`None` when `pair_count == 0`).
    pub mean_signed_error: Option<f64>,
    /// Spearman rank correlation across paired `(forecast, observed)` values when defined.
    pub spearman_rank_agreement: Option<f64>,
    /// Newey–West standard error of mean squared error when cadence is unbroken and `max_lag < n`.
    pub newey_west_mse_se: Option<f64>,
    /// Stationary circular block-bootstrap SE of mean squared error when cadence is unbroken.
    pub stationary_bootstrap_mse_se: Option<f64>,
}

fn compute_point_comparison_stats(
    points: &[(f64, f64)],
    context: &str,
) -> Result<(f64, f64, Option<f64>), EarlyWarningError> {
    if points.is_empty() {
        return Err(EarlyWarningError::MissingObservation {
            context: String::from(context),
            key: String::from("empty comparison series"),
        });
    }
    let mut scale = 0.0_f64;
    let mut mean_signed_error = 0.0_f64;
    for (idx, &(forecast, observed)) in points.iter().enumerate() {
        let f_val = checked_finite(forecast, context, "forecast")?;
        let o_val = checked_finite(observed, context, "observed")?;
        let err = checked_finite(f_val - o_val, context, "signed error")?;
        scale = scale.max(err.abs());
        mean_signed_error += (err - mean_signed_error) / (idx + 1) as f64;
    }
    let rmse = if scale == 0.0 {
        0.0
    } else {
        let sum_sq: f64 = points
            .iter()
            .map(|&(forecast, observed)| {
                let r = (forecast - observed) / scale;
                r * r
            })
            .sum();
        checked_finite(
            scale * libm::sqrt(sum_sq / points.len() as f64),
            context,
            "rmse",
        )?
    };
    let spearman = spearman_rank_agreement(points)
        .map_err(EarlyWarningError::Rank)?
        .map(normalize_zero);
    Ok((
        normalize_zero(rmse),
        checked_finite(mean_signed_error, context, "mean_signed_error")?,
        spearman,
    ))
}

fn compute_cadence_mse_ses(
    verified: Option<&crate::cadence::VerifiedCadenceLosses>,
    max_lag: usize,
    bootstrap: StationaryBootstrap,
) -> Result<(Option<f64>, Option<f64>), EarlyWarningError> {
    let Some(series) = verified else {
        return Ok((None, None));
    };
    let n = series.losses().len();
    if n < 2 {
        return Ok((None, None));
    }
    let nw_se = if max_lag < n {
        Some(normalize_zero(
            newey_west_cadence_mean_se(series, max_lag).map_err(EarlyWarningError::Inference)?,
        ))
    } else {
        None
    };
    let bs_se = Some(normalize_zero(
        stationary_bootstrap_cadence_mean_se(series, bootstrap)
            .map_err(EarlyWarningError::Inference)?,
    ));
    Ok((nw_se, bs_se))
}

fn build_daily_point_comparison(
    dates: &[&str],
    points: &[(f64, f64)],
    max_lag: usize,
    bootstrap: StationaryBootstrap,
    context: &str,
) -> Result<ContinuousSeriesComparison, EarlyWarningError> {
    let (point_rmse, mean_signed_error, spearman) =
        compute_point_comparison_stats(points, context)?;
    let mut slots: Vec<UtcDailyGridSlot<&str>> = Vec::with_capacity(dates.len());
    for (&date_utc, &(forecast, observed)) in dates.iter().zip(points.iter()) {
        let err = checked_finite(forecast - observed, context, "daily error")?;
        let sq = checked_finite(err * err, context, "daily squared error")?;
        slots.push(UtcDailyGridSlot {
            date_utc,
            loss: Some(sq),
        });
    }
    let verified = if slots.len() >= 2 {
        Some(verify_utc_daily_cadence(&slots).map_err(EarlyWarningError::Cadence)?)
    } else {
        None
    };
    let (nw_se, bs_se) = compute_cadence_mse_ses(verified.as_ref(), max_lag, bootstrap)?;
    Ok(ContinuousSeriesComparison {
        pair_count: points.len(),
        quantile_scores: None,
        point_rmse: Some(point_rmse),
        mean_signed_error: Some(mean_signed_error),
        spearman_rank_agreement: spearman,
        newey_west_mse_se: nw_se,
        stationary_bootstrap_mse_se: bs_se,
    })
}

fn build_session_quantile_comparison(
    slots_meta: &[(&str, bool, Option<ForecastPair>)],
    max_lag: usize,
    bootstrap: StationaryBootstrap,
    context: &str,
) -> Result<ContinuousSeriesComparison, EarlyWarningError> {
    let mut pairs = Vec::new();
    let mut points = Vec::new();
    let mut cadence_slots = Vec::with_capacity(slots_meta.len());
    let mut has_missing_open = false;

    for &(date_utc, session_open, maybe_pair) in slots_meta {
        let loss = match maybe_pair {
            Some(pair) => {
                let sq =
                    evaluate_pair_loss(&pair, MeanLossMetric::SquaredError).map_err(|err| {
                        EarlyWarningError::NonFiniteMetric {
                            context: String::from(context),
                            detail: err.to_string(),
                        }
                    })?;
                pairs.push(pair);
                points.push((pair.point, pair.observed));
                Some(normalize_zero(sq))
            }
            None => {
                if session_open {
                    has_missing_open = true;
                }
                None
            }
        };
        cadence_slots.push(SessionCalendarSlot {
            date_utc,
            session_open,
            loss,
        });
    }

    if pairs.is_empty() {
        return Ok(ContinuousSeriesComparison {
            pair_count: 0,
            quantile_scores: None,
            point_rmse: None,
            mean_signed_error: None,
            spearman_rank_agreement: None,
            newey_west_mse_se: None,
            stationary_bootstrap_mse_se: None,
        });
    }

    let scores = score_forecasts(&pairs).map_err(EarlyWarningError::Scoring)?;
    let (_, mean_signed_error, spearman) = compute_point_comparison_stats(&points, context)?;
    let verified = if !has_missing_open && pairs.len() >= 2 {
        Some(verify_active_session_cadence(&cadence_slots).map_err(EarlyWarningError::Cadence)?)
    } else {
        None
    };
    let (nw_se, bs_se) = compute_cadence_mse_ses(verified.as_ref(), max_lag, bootstrap)?;

    Ok(ContinuousSeriesComparison {
        pair_count: pairs.len(),
        quantile_scores: Some(ForecastScores {
            count: scores.count,
            rmse: normalize_zero(scores.rmse),
            mean_pinball: scores.mean_pinball.map(normalize_zero),
            exceedance: scores.exceedance.map(normalize_zero),
        }),
        point_rmse: Some(normalize_zero(scores.rmse)),
        mean_signed_error: Some(mean_signed_error),
        spearman_rank_agreement: spearman,
        newey_west_mse_se: nw_se,
        stationary_bootstrap_mse_se: bs_se,
    })
}

/// Scenario-derived miner cohort energy breakeven and fleet-share profile (Pillar 1).
#[derive(Debug, Clone, PartialEq)]
pub struct CohortBreakevenProfile {
    /// Configured miner cohort identifier.
    pub cohort_id: String,
    /// Installed fleet capacity (`EH/s`).
    pub installed_hashrate_ehs: f64,
    /// Fraction of total scenario installed capacity in `(0.0, 1.0]`.
    pub installed_fleet_share: f64,
    /// Effective marginal curtailment cutoff power price (`USD/MWh`).
    pub marginal_cutoff_usd_per_mwh: f64,
    /// Restart power price including hysteresis deadband (`USD/MWh`).
    pub restart_usd_per_mwh: f64,
    /// Marginal curtailment hashprice cutoff (`USD/PH/day`).
    pub marginal_cutoff_usd_per_ph_day: f64,
    /// Restart hashprice threshold including hysteresis (`USD/PH/day`).
    pub restart_usd_per_ph_day: f64,
    /// Daily fixed opex plus debt service minus AI/HPC revenue, floored at `0.0` (`USD/day`).
    pub net_non_energy_daily_burn_usd: f64,
    /// All-in cash breakeven hashprice (`USD/PH/day`).
    pub all_in_cash_breakeven_usd_per_ph_day: f64,
}

/// Daily Pillar 1 hashprice breakeven compression and curtailment-stress observation.
#[derive(Debug, Clone, PartialEq)]
pub struct DailyHashpriceCompressionRecord {
    /// UTC calendar date (`YYYY-MM-DD`).
    pub date_utc: String,
    /// Difficulty-implied equilibrium network hashrate (`EH/s`).
    pub equilibrium_hashrate_ehs: f64,
    /// Realized daily average fee per block (`BTC/block`).
    pub realized_fee_per_block_btc: f64,
    /// Equilibrium hashprice at closing difficulty and BTC spot (`USD/PH/day`).
    pub observed_equilibrium_hashprice_usd_per_ph_day: f64,
    /// Realized active-hashrate hashprice (`USD/PH/day`), or `None` on zero-block halt days.
    pub observed_realized_hashprice_usd_per_ph_day: Option<f64>,
    /// Installed fleet share with marginal cutoff strictly above equilibrium hashprice.
    pub observed_sub_marginal_fleet_share: f64,
    /// Installed fleet share with all-in cash breakeven strictly above equilibrium hashprice.
    pub observed_all_in_deficit_fleet_share: f64,
    /// Ratio of equilibrium hashprice to the lowest cohort marginal cutoff.
    pub lowest_cutoff_headroom_ratio: f64,
    /// Observed active-to-equilibrium hashrate ratio `phi`, or `None` on zero-block halt days.
    pub observed_active_to_equilibrium_phi: Option<f64>,
    /// Whether Table 1 and Table 2 observations for `date_utc` were released at or before UTC day close.
    pub available_at_day_close: bool,
    /// Whether `available_at_day_close` and `observed_sub_marginal_fleet_share >= min_sub_marginal_fleet_share_warning`.
    pub warning_active: bool,
    /// Whether realized `phi <= hashrate_retreat_phi_threshold` (or chain halt).
    pub retreat_stress_event: bool,
    /// Hindcast equilibrium network hashrate (`EH/s`) from mean closing difficulty.
    pub hindcast_equilibrium_hashrate_ehs: f64,
    /// Hindcast mean fee per block (`BTC/block`).
    pub hindcast_fee_per_block_btc: f64,
    /// Hindcast equilibrium hashprice (`USD/PH/day`).
    pub hindcast_equilibrium_hashprice_usd_per_ph_day: f64,
    /// Installed fleet share below marginal cutoff at the hindcast equilibrium hashprice.
    pub hindcast_sub_marginal_fleet_share: f64,
    /// Hindcast inactive fraction of total installed fleet capacity in `[0.0, 1.0]`.
    pub hindcast_inactive_fleet_share: f64,
}

/// Complete Pillar 1 hashprice breakeven compression evaluation report.
#[derive(Debug, Clone, PartialEq)]
pub struct HashpriceCompressionReport {
    /// Scenario-derived cohort breakeven ladder in configuration order.
    pub cohort_ladder: Vec<CohortBreakevenProfile>,
    /// Daily Pillar 1 records across the contiguous evaluation UTC grid.
    pub daily_records: Vec<DailyHashpriceCompressionRecord>,
    /// Minimum observed equilibrium hashprice (`USD/PH/day`) over the evaluation window.
    pub min_observed_equilibrium_hashprice_usd_per_ph_day: f64,
    /// UTC date attaining `min_observed_equilibrium_hashprice_usd_per_ph_day`.
    pub min_observed_hashprice_date_utc: String,
    /// Maximum observed sub-marginal installed fleet share over the evaluation window.
    pub max_observed_sub_marginal_fleet_share: f64,
    /// Total evaluation days with `warning_active == true`.
    pub warning_days_count: usize,
    /// Total evaluation days with `retreat_stress_event == true`.
    pub retreat_event_days_count: usize,
    /// Evaluation days where Table 1 or Table 2 arrived strictly after day-`d` UTC close.
    pub late_after_day_close_count: usize,
    /// Coincident classification of `warning_active` vs `retreat_stress_event`.
    pub coincident_classification: BinaryClassificationSummary,
    /// Strictly forward uncensored classification at `hashprice_forward_horizon_days`.
    pub forward_horizon_evaluation: UncensoredForwardHorizonSummary,
    /// Episode-onset lead time summary for retreat-stress episodes.
    pub episode_onset_lead: EpisodeOnsetLeadSummary,
    /// Hindcast vs observed equilibrium hashprice comparison with daily cadence SEs.
    pub hindcast_hashprice_comparison: ContinuousSeriesComparison,
}

/// Daily Pillar 2 throughput dilation and transient attack-cost window observation.
#[derive(Debug, Clone, PartialEq)]
pub struct DailyDilationAttackRecord {
    /// UTC calendar date (`YYYY-MM-DD`).
    pub date_utc: String,
    /// Difficulty-implied equilibrium network hashrate (`EH/s`).
    pub equilibrium_hashrate_ehs: f64,
    /// Observed active hashrate (`EH/s`), or `None` on zero-block halt days.
    pub observed_active_hashrate_ehs: Option<f64>,
    /// Observed active-to-equilibrium ratio `phi`, or `None` on zero-block halt days.
    pub active_to_equilibrium_phi: Option<f64>,
    /// Throughput dilation factor `1 / phi`, or `None` on zero-block halt days.
    pub throughput_dilation_factor: Option<f64>,
    /// Realized daily block-interval dilation `expected_blocks / blocks_mined`, or `None` if halted.
    pub realized_block_interval_dilation: Option<f64>,
    /// Expected confirmation latency `z * tau_0 / phi` in seconds (`CONCEPT.md` §2.3), or `None`.
    pub expected_confirmation_latency_seconds: Option<f64>,
    /// Minimum majority-attack hashrate `(1 + eps) * H_act` (`EH/s`; `0.0` when halted).
    pub min_majority_attack_hashrate_ehs: f64,
    /// Pre-retarget equilibrium majority-attack hashrate `(1 + eps) * H_eq` (`EH/s`).
    pub pre_retarget_equilibrium_attack_hashrate_ehs: f64,
    /// Fractional transient drop in majority-attack physical barrier `max(0, 1 - phi)` (`1.0` if halted).
    pub transient_attack_barrier_discount: f64,
    /// Single-regime expected attack work in hashes (`CONCEPT.md` §2.3 `W_att(z)`).
    pub single_regime_expected_attack_hashes: f64,
    /// Hindcast mean active-to-equilibrium ratio `phi`.
    pub hindcast_active_to_equilibrium_phi: f64,
    /// Hindcast mean minimum majority-attack hashrate (`EH/s`).
    pub hindcast_min_majority_attack_hashrate_ehs: f64,
    /// Hindcast idle solvent fleet capacity (`EH/s`).
    pub hindcast_idle_solvent_hashrate_ehs: f64,
    /// Whether the Table 1 observation for `date_utc` was released at or before UTC day close.
    pub available_at_day_close: bool,
    /// Whether `available_at_day_close` and `active_to_equilibrium_phi <= daily_phi_dilation_warning_threshold` (or halted).
    pub dilation_warning_active: bool,
}

/// Completed post-cutoff consensus retarget epoch evaluation (Pillar 2).
#[derive(Debug, Clone, PartialEq)]
pub struct EpochDilationWindowEvaluation {
    /// One-based post-cutoff completed epoch ordinal (`1, 2, ...`).
    pub post_cutoff_ordinal: usize,
    /// Chain zero-based epoch index from Table 1.
    pub epoch_index: u32,
    /// Opening block height of the epoch.
    pub start_height: u32,
    /// Closing block height of the epoch.
    pub end_height: u32,
    /// Timestamp of the closing block header (`RFC 3339` UTC).
    pub end_block_header_utc: String,
    /// Elapsed seconds since the previous epoch's closing block.
    pub realized_duration_seconds: i64,
    /// Ratio `realized_duration_seconds / nominal_epoch_seconds`.
    pub dilation_ratio: f64,
    /// Epoch difficulty before retarget.
    pub difficulty: f64,
    /// Replayed `pow.cpp` difficulty for the next epoch.
    pub next_difficulty: f64,
    /// Multiplicative retarget ratio `next_difficulty / difficulty`.
    pub difficulty_retarget_ratio: f64,
    /// Whether `next_difficulty < difficulty`.
    pub is_downward_retarget: bool,
    /// Whether `dilation_ratio >= epoch_dilation_event_threshold`.
    pub is_dilated_epoch_event: bool,
    /// Evaluation UTC days strictly inside `(prev_epoch_end_ms, end_block_header_ms)`.
    pub eligible_pre_close_eval_days: usize,
    /// Minimum observed daily `phi` among strictly pre-close evaluation days.
    pub intra_epoch_min_phi: Option<f64>,
    /// Whether any strictly pre-close evaluation day triggered `dilation_warning_active`.
    pub preceded_by_daily_dilation_warning: bool,
    /// Lead time in seconds from the earliest pre-close warning release to `end_block_header_ms`.
    pub earliest_warning_lead_seconds: Option<i64>,
    /// Matched hindcast mean realized duration in seconds at `epoch_ordinal == post_cutoff_ordinal`.
    pub hindcast_realized_epoch_seconds_mean: Option<f64>,
}

/// Complete Pillar 2 epoch dilation and transient attack-cost evaluation report.
#[derive(Debug, Clone, PartialEq)]
pub struct EpochDilationAndAttackWindowReport {
    /// Nominal consensus epoch duration `epoch_blocks * target_block_seconds`.
    pub nominal_epoch_seconds: f64,
    /// Daily Pillar 2 records across the contiguous evaluation UTC grid.
    pub daily_records: Vec<DailyDilationAttackRecord>,
    /// All completed post-cutoff consensus epochs replayed through `pow.cpp`.
    pub completed_epoch_windows: Vec<EpochDilationWindowEvaluation>,
    /// Maximum transient attack barrier discount across evaluation days.
    pub max_transient_attack_barrier_discount: f64,
    /// UTC date attaining `max_transient_attack_barrier_discount`.
    pub max_transient_discount_date_utc: String,
    /// Number of completed post-cutoff epochs meeting `epoch_dilation_event_threshold`.
    pub dilated_epochs_count: usize,
    /// Number of completed post-cutoff epochs retargeting strictly downward.
    pub downward_retarget_epochs_count: usize,
    /// Evaluation days where Table 1 arrived strictly after day-`d` UTC close.
    pub late_after_day_close_count: usize,
    /// Classification of strictly pre-close warnings vs dilated epochs (`eligible_pre_close >= 1`).
    pub epoch_dilation_warning_classification: BinaryClassificationSummary,
    /// Classification of strictly pre-close warnings vs downward retargets (`eligible_pre_close >= 1`).
    pub downward_retarget_warning_classification: BinaryClassificationSummary,
    /// Forward UTC-day evaluation predicting downward-retarget epoch closures.
    pub daily_forward_retarget_evaluation: UncensoredForwardHorizonSummary,
    /// Spearman rank correlation between hindcast mean epoch durations and realized durations.
    pub hindcast_epoch_duration_spearman: Option<f64>,
}

/// Daily Pillar 3 Channel 1a Spot BTC ETF negative-momentum and outflow record.
#[derive(Debug, Clone, PartialEq)]
pub struct DailyEtfCascadeRecord {
    /// UTC calendar date (`YYYY-MM-DD`).
    pub date_utc: String,
    /// Whether NYSE/NASDAQ equity markets operated on `date_utc`.
    pub nyse_market_open: bool,
    /// Causal trailing `momentum_window_days` BTC log return `ln(P_t / P_{t-W})`.
    pub trailing_btc_log_return: f64,
    /// Nonnegative negative-momentum magnitude `max(0, -trailing_btc_log_return)`.
    pub negative_momentum_signal: f64,
    /// Whether Table 2 and Table 5 records for `date_utc` were released at or before UTC day close.
    pub available_at_day_close: bool,
    /// Whether `available_at_day_close` and `negative_momentum_signal >= etf_negative_momentum_warning_threshold`.
    pub momentum_warning_active: bool,
    /// Whether `available_at_day_close` and zero-threshold Engine 5 hazard is active (`negative_momentum_signal > 0.0`).
    pub zero_threshold_hazard_active: bool,
    /// Signed net Spot BTC ETF flow (`BTC/day`), `None` on closed NYSE days (never zero-filled).
    pub etf_net_flow_btc: Option<f64>,
    /// Whether `etf_net_flow_btc < 0.0` on an open NYSE session (`None` when closed).
    pub net_outflow_event: Option<bool>,
    /// Whether `-etf_net_flow_btc >= etf_acute_outflow_event_btc` on an open session (`None` when closed).
    pub acute_outflow_event: Option<bool>,
    /// Hindcast mean daily ETF redemptions (`BTC/day`).
    pub hindcast_etf_redemption_btc_mean: f64,
}

/// Complete Pillar 3 Channel 1a Spot ETF evaluation report.
#[derive(Debug, Clone, PartialEq)]
pub struct EtfCascadeChannelEvaluation {
    /// Integer trailing momentum lookback window derived from `ScenarioConfig`.
    pub momentum_window_days: usize,
    /// Number of pre-cutoff calibration Table 2 warm-up days verified bit-identical.
    pub warmup_days_verified: usize,
    /// Number of open NYSE trading sessions in the evaluation window.
    pub open_nyse_sessions: usize,
    /// Number of closed NYSE calendar days preserved as `None`.
    pub closed_nyse_days: usize,
    /// Evaluation days where Table 2 or Table 5 arrived strictly after day-`d` UTC close.
    pub late_after_day_close_count: usize,
    /// All daily evaluation records in chronological UTC order.
    pub daily_records: Vec<DailyEtfCascadeRecord>,
    /// Coincident classification of `momentum_warning_active` vs `net_outflow_event` on open sessions.
    pub coincident_net_outflow_classification: BinaryClassificationSummary,
    /// Coincident classification of `momentum_warning_active` vs `acute_outflow_event` on open sessions.
    pub coincident_acute_outflow_classification: BinaryClassificationSummary,
    /// Forward uncensored classification over active NYSE sessions (`etf_forward_horizon_sessions`).
    pub forward_session_acute_outflow_evaluation: UncensoredForwardHorizonSummary,
    /// Episode-onset lead-time summary across active NYSE sessions for acute outflow clusters.
    pub acute_outflow_onset_lead: EpisodeOnsetLeadSummary,
    /// Hindcast ETF redemption forecast comparison across active NYSE sessions.
    pub hindcast_etf_redemption_comparison: ContinuousSeriesComparison,
}

/// Daily Pillar 3 Channel 1b CME futures basis observation preserving three-state status.
#[derive(Debug, Clone, PartialEq)]
pub struct DailyCmeBasisRecord {
    /// UTC calendar date (`YYYY-MM-DD`).
    pub date_utc: String,
    /// Three-state Table 5 CME front-month observation status.
    pub observation_status: CmeObservationStatus,
    /// Annualized CME front-month futures basis (`%/yr`) when `Observed`, else `None`.
    pub cme_annualized_basis_pct: Option<f64>,
    /// Whether `basis < basis_hurdle_annual_pct` on an `Observed` session, else `None`.
    pub hurdle_breach_active: Option<bool>,
    /// Whether the Table 5 record for `date_utc` was released at or before UTC day close.
    pub available_at_day_close: bool,
    /// Day-`d` UTC close hurdle breach status (`Some` iff `Observed` and `available_at_day_close`, else `None`).
    pub hurdle_breach_active_at_day_close: Option<bool>,
    /// Nonnegative shortfall `max(0, basis_hurdle_annual_pct - basis)` on `Observed` sessions.
    pub hurdle_shortfall_annual_pct: Option<f64>,
    /// Hindcast mean annualized futures basis (`%/yr`).
    pub hindcast_basis_annual_pct_mean: f64,
}

/// Weekly CFTC Commitments of Traders Tuesday-to-Tuesday futures-only OI interval check.
#[derive(Debug, Clone, PartialEq)]
pub struct CftcBasisUnwindIntervalEvaluation {
    /// Preceding CFTC report date (`YYYY-MM-DD`).
    pub previous_report_date_utc: String,
    /// Current CFTC report date (`YYYY-MM-DD`).
    pub report_date_utc: String,
    /// Effective portal release timestamp in UTC Unix milliseconds.
    pub released_at_ms: i64,
    /// Signed Tuesday-to-Tuesday futures-only OI change (`BTC`).
    pub report_change_btc: f64,
    /// Nonnegative OI unwind magnitude `max(0, -report_change_btc)` (`BTC`).
    pub oi_unwind_btc: f64,
    /// Whether `report_change_btc < 0.0`.
    pub net_oi_contraction: bool,
    /// Whether `oi_unwind_btc >= cme_acute_oi_unwind_btc`.
    pub acute_oi_unwind: bool,
    /// Observed pre-interval CME sessions inspected (`<= cme_pre_interval_lookback_sessions`).
    pub pre_interval_observed_sessions: usize,
    /// Eligible pre-interval CME sessions causally available before `previous_report_date_utc` UTC close.
    pub eligible_pre_interval_cme_sessions: usize,
    /// Strictly ex-ante hurdle breach warning up to `previous_report_date_utc`, or `None` when no eligible session exists.
    pub pre_interval_hurdle_breach: Option<bool>,
    /// Observed in-interval CME sessions strictly released before `released_at_ms`.
    pub in_interval_observed_sessions: usize,
    /// Eligible in-interval CME sessions strictly released before `released_at_ms`.
    pub eligible_in_interval_pre_release_cme_sessions: usize,
    /// Real-time pre-release hurdle breach inside `(prev_date, report_date]`, or `None` when no eligible session exists.
    pub in_interval_pre_release_hurdle_breach: Option<bool>,
    /// Minimum annualized basis observed inside `(prev_date, report_date]` prior to release.
    pub in_interval_min_basis_pct: Option<f64>,
    /// Maximum hurdle shortfall observed inside `(prev_date, report_date]` prior to release.
    pub in_interval_max_hurdle_shortfall_pct: Option<f64>,
}

/// Complete Pillar 3 Channel 1b CME futures basis and weekly CFTC unwind evaluation report.
#[derive(Debug, Clone, PartialEq)]
pub struct CmeBasisChannelEvaluation {
    /// Scenario basis unwind hurdle rate (`%/yr`).
    pub basis_hurdle_annual_pct: f64,
    /// Always `false`: primary disclosures report weekly CFTC OI rather than daily CME unwinds.
    pub daily_unwind_disclosure_available: bool,
    /// Evaluation days with `CmeObservationStatus::Observed`.
    pub observed_cme_sessions: usize,
    /// Open CME expiry days preserved as `CmeObservationStatus::UnarchivedExpiryRoll`.
    pub unarchived_expiry_roll_sessions: usize,
    /// Calendar days without a CME settlement session (`CmeObservationStatus::NoSettlementSession`).
    pub closed_cme_days: usize,
    /// Evaluation days where Table 5 arrived strictly after day-`d` UTC close.
    pub late_after_day_close_count: usize,
    /// CFTC intervals excluded from `pre_interval_contraction_classification` due to zero eligible pre-interval CME sessions.
    pub excluded_unobserved_pre_intervals: usize,
    /// CFTC intervals excluded from nowcast/acute classifications due to zero eligible in-interval pre-release CME sessions.
    pub excluded_unobserved_nowcast_intervals: usize,
    /// Daily CME basis records across the evaluation window.
    pub daily_records: Vec<DailyCmeBasisRecord>,
    /// Post-cutoff weekly CFTC COT futures-only OI interval evaluations.
    pub cftc_intervals: Vec<CftcBasisUnwindIntervalEvaluation>,
    /// Classification of strictly ex-ante pre-interval breach vs net OI contraction.
    pub pre_interval_contraction_classification: BinaryClassificationSummary,
    /// Classification of in-interval pre-release breach vs net OI contraction.
    pub in_interval_nowcast_contraction_classification: BinaryClassificationSummary,
    /// Classification of in-interval pre-release breach vs acute OI unwind.
    pub in_interval_acute_unwind_classification: BinaryClassificationSummary,
    /// Spearman rank correlation between in-interval max shortfall and weekly OI unwind BTC.
    pub shortfall_vs_unwind_spearman: Option<f64>,
    /// Hindcast basis forecast comparison across `Observed` CME sessions.
    pub hindcast_basis_comparison: ContinuousSeriesComparison,
}

/// Daily corporate-treasury `mNAV`, `LTV`, and causally released index-event record.
#[derive(Debug, Clone, PartialEq)]
pub struct DailyTreasuryCascadeRecord {
    /// UTC calendar date (`YYYY-MM-DD`).
    pub date_utc: String,
    /// Whether US equity markets traded on `date_utc`.
    pub equity_market_open: bool,
    /// Gross `mNAV` multiple on open equity sessions, else `None`.
    pub gross_mnav_multiple: Option<f64>,
    /// Nonnegative net LTV ratio when holdings are positive, else `None`.
    pub net_ltv_ratio: Option<f64>,
    /// Whether `gross_mnav_multiple < covenant_mnav_threshold` on open sessions.
    pub covenant_mnav_breach: Option<bool>,
    /// Whether the Table 6 record for `date_utc` was released at or before UTC day close.
    pub available_at_day_close: bool,
    /// Day-`d` UTC close covenant `mNAV` breach (`Some` iff `available_at_day_close` and `gross_mnav_multiple.is_some()`).
    pub covenant_mnav_breach_at_day_close: Option<bool>,
    /// Whether `gross_mnav_multiple < mnav_parity_warning_threshold` on open sessions.
    pub parity_mnav_warning: Option<bool>,
    /// Whether `net_ltv_ratio > liquidation_ltv_threshold`.
    pub net_ltv_liquidation_breach: Option<bool>,
    /// Whether both `mNAV < covenant` and `net_ltv > liquidation` hold on open sessions.
    pub conjunctive_engine5_mnav_and_ltv_breach: Option<bool>,
    /// Count of index events causally released at or before this day's `released_at_ms`.
    pub known_index_events_count: usize,
    /// Whether an approved index deletion notice has been announced and is not yet effective.
    pub pending_approved_deletion: bool,
    /// Whether an approved index deletion notice has reached its effective boundary.
    pub effective_approved_deletion: bool,
    /// Maximum `assumed_passive_outflow_usd` across causally released index notices.
    pub max_known_assumed_passive_outflow_usd: Option<f64>,
    /// Hindcast mean closing gross `mNAV`.
    pub hindcast_gross_mnav_mean: f64,
}

/// Strictly causal pre-window check for one post-cutoff SEC Form `8-K` BTC sale window.
#[derive(Debug, Clone, PartialEq)]
pub struct TreasurySaleWindowEarlyWarning {
    /// SEC Form `8-K` accession number.
    pub accession_number: String,
    /// Inclusive window start UTC date (`YYYY-MM-DD`).
    pub start_date_utc: String,
    /// Inclusive window end UTC date (`YYYY-MM-DD`).
    pub end_date_utc: String,
    /// SEC acceptance/release timestamp in UTC Unix milliseconds.
    pub filing_released_at_ms: i64,
    /// Disclosed BTC sold across `[start_date_utc, end_date_utc]`.
    pub disclosed_btc_sold: f64,
    /// Eligible open equity sessions in the strictly prior lookback window.
    pub eligible_pre_window_open_sessions: usize,
    /// Minimum gross `mNAV` observed in the strictly prior lookback window.
    pub pre_window_min_gross_mnav: Option<f64>,
    /// Maximum net LTV observed in the strictly prior lookback window.
    pub pre_window_max_net_ltv: Option<f64>,
    /// Whether a strictly prior `mNAV < covenant_mnav_threshold` breach occurred.
    pub preceded_by_covenant_mnav_breach: bool,
    /// Earliest lead time in calendar days from covenant breach date to `start_date_utc`.
    pub covenant_breach_earliest_lead_days: Option<u32>,
    /// Whether a strictly prior `mNAV < mnav_parity_warning_threshold` warning occurred.
    pub preceded_by_parity_mnav_warning: bool,
    /// Whether a strictly prior conjunctive `mNAV < covenant && net_ltv > liquidation` breach occurred.
    pub preceded_by_conjunctive_mnav_and_ltv_breach: bool,
    /// Matched hindcast mean cumulative BTC sold across this window, if present.
    pub hindcast_window_btc_sold_mean: Option<f64>,
}

/// Complete corporate-treasury evaluation for one configured entity.
#[derive(Debug, Clone, PartialEq)]
pub struct CorporateTreasuryEntityEvaluation {
    /// Configured entity slug (`entity_id`).
    pub entity_id: String,
    /// Verified 10-digit SEC Central Index Key (`issuer_cik`).
    pub issuer_cik: String,
    /// Scenario covenant `mNAV` threshold.
    pub covenant_mnav_threshold: f64,
    /// Scenario net LTV liquidation threshold.
    pub liquidation_ltv_threshold: f64,
    /// Scenario hard secured LTV liquidation threshold.
    pub secured_ltv_liquidation_threshold: f64,
    /// Number of evaluation open US equity sessions counted strictly from `equity_market_open`.
    pub open_equity_sessions: usize,
    /// Number of closed US equity days counted strictly from `!equity_market_open`.
    pub closed_equity_days: usize,
    /// Number of open US equity sessions with non-null `gross_mnav_multiple`.
    pub observed_gross_mnav_open_sessions: usize,
    /// Number of open US equity sessions missing `gross_mnav_multiple` (e.g., zero holdings).
    pub missing_open_session_gross_mnav_count: usize,
    /// Evaluation days where Table 6 arrived strictly after day-`d` UTC close.
    pub late_after_day_close_count: usize,
    /// Number of daily records carrying disclosed same-day BTC sales (`Some`).
    pub daily_sale_disclosures_present_count: usize,
    /// Daily corporate-treasury records across the evaluation window.
    pub daily_records: Vec<DailyTreasuryCascadeRecord>,
    /// Post-cutoff SEC Form `8-K` sale window early-warning audits.
    pub sale_windows: Vec<TreasurySaleWindowEarlyWarning>,
    /// Total disclosed post-cutoff sale windows for this entity.
    pub disclosed_windows_count: usize,
    /// Total disclosed BTC sold across `sale_windows`.
    pub total_disclosed_btc_sold: f64,
    /// Number of sale windows preceded by a covenant `mNAV` breach.
    pub covenant_warned_windows_count: usize,
    /// Total disclosed BTC sold in covenant-warned windows.
    pub covenant_warned_btc_sold: f64,
    /// Window-count recall for covenant `mNAV` breach warnings.
    pub covenant_window_recall: Option<f64>,
    /// Volume-weighted recall for covenant `mNAV` breach warnings.
    pub covenant_volume_weighted_recall: Option<f64>,
    /// Number of sale windows preceded by a parity `mNAV` warning.
    pub parity_warned_windows_count: usize,
    /// Total disclosed BTC sold in parity-warned windows.
    pub parity_warned_btc_sold: f64,
    /// Volume-weighted recall for parity `mNAV` warnings.
    pub parity_volume_weighted_recall: Option<f64>,
    /// Number of sale windows preceded by conjunctive `mNAV && LTV` breach.
    pub conjunctive_ltv_warned_windows_count: usize,
    /// Minimum observed gross `mNAV` multiple on open equity sessions.
    pub min_observed_gross_mnav: Option<f64>,
    /// UTC date attaining `min_observed_gross_mnav`.
    pub min_observed_gross_mnav_date_utc: Option<String>,
    /// Maximum observed net LTV ratio across the evaluation window.
    pub max_observed_net_ltv: Option<f64>,
    /// UTC date attaining `max_observed_net_ltv`.
    pub max_observed_net_ltv_date_utc: Option<String>,
    /// Hindcast gross `mNAV` forecast comparison across open US equity sessions.
    pub hindcast_gross_mnav_comparison: ContinuousSeriesComparison,
}

/// Complete Pillar 3 Channel 2 corporate-treasury evaluation report.
#[derive(Debug, Clone, PartialEq)]
pub struct CorporateTreasuryCascadeEvaluation {
    /// Per-entity evaluations in `verified_scenario.config.engine5_liquidity_cascade.corporate_treasuries` order.
    pub entities: Vec<CorporateTreasuryEntityEvaluation>,
}

/// Complete Pillar 3 cascade-trigger evaluation bundling ETF, CME basis, and corporate treasury channels.
#[derive(Debug, Clone, PartialEq)]
pub struct Pillar3CascadeTriggersReport {
    /// Channel 1a: Spot BTC ETF negative-momentum and redemption surge evaluation.
    pub etf_channel: EtfCascadeChannelEvaluation,
    /// Channel 1b: CME futures basis hurdle compression and weekly CFTC unwind evaluation.
    pub cme_basis_channel: CmeBasisChannelEvaluation,
    /// Channel 2: Corporate-treasury `mNAV`, `LTV`, index-deletion, and Form `8-K` sale windows.
    pub corporate_treasury_channel: CorporateTreasuryCascadeEvaluation,
}

/// Daily multi-pillar active indicator snapshot without forward-filling closed sessions.
#[derive(Debug, Clone, PartialEq)]
pub struct DailyCompositeWarningRecord {
    /// UTC calendar date (`YYYY-MM-DD`).
    pub date_utc: String,
    /// Whether Pillar 1 hashprice compression warning was active on `date_utc`.
    pub pillar1_hashprice_active: bool,
    /// Whether Pillar 2 epoch dilation warning was active on `date_utc`.
    pub pillar2_dilation_active: bool,
    /// Whether any observed Pillar 3 trigger fired on `date_utc` (no forward-fill across closures).
    pub pillar3_cascade_active: bool,
    /// Number of simultaneously active pillars in `0..=3`.
    pub active_pillar_count: u8,
    /// Whether `active_pillar_count >= composite_min_active_pillars_warning`.
    pub composite_warning_active: bool,
    /// Realized daily BTC log return when available from Table 2.
    pub btc_log_return: Option<f64>,
    /// Whether `btc_log_return <= -acute_btc_daily_drop_log_threshold`.
    pub acute_btc_drop_event: bool,
}

/// Composite multi-pillar co-movement and systemic tail-event validation summary.
#[derive(Debug, Clone, PartialEq)]
pub struct CompositeEarlyWarningSummary {
    /// Daily composite snapshots across the contiguous evaluation UTC grid.
    pub daily_records: Vec<DailyCompositeWarningRecord>,
    /// Evaluation days with `composite_warning_active == true`.
    pub multi_pillar_warning_days: usize,
    /// Evaluation days with `acute_btc_drop_event == true`.
    pub acute_btc_drop_days: usize,
    /// Coincident classification of `composite_warning_active` vs `acute_btc_drop_event`.
    pub coincident_classification: BinaryClassificationSummary,
    /// Forward uncensored classification at `composite_forward_horizon_days`.
    pub forward_horizon_evaluation: UncensoredForwardHorizonSummary,
    /// Episode-onset lead-time summary for acute daily BTC drop clusters.
    pub episode_onset_lead: EpisodeOnsetLeadSummary,
}

/// Complete deterministic Gate `M3.3` Slice `3b` early-warning validation report sealed by
/// a private SHA-256 digest (`PSM-REQ-008`).
///
/// The private `seal_sha256` field prevents external safe-Rust callers from reassigning the
/// seal directly or forging struct literals.
#[derive(Debug, Clone, PartialEq)]
pub struct EarlyWarningReport {
    /// Complete `PSM-REQ-008` provenance of the evaluated hindcast run.
    pub provenance: RunProvenance,
    /// SHA-256 digest of the effective in-memory `ScenarioConfig`.
    pub effective_config_sha256: String,
    /// SHA-256 digest of the effective `HindcastExecutionPolicy`.
    pub hindcast_effective_policy_sha256: String,
    /// SHA-256 digest of the effective [`EarlyWarningPolicy`].
    pub effective_policy_sha256: String,
    /// Evaluation manifest SHA-256 digest.
    pub evaluation_manifest_sha256: String,
    /// CFTC COT manifest SHA-256 digest.
    pub cftc_cot_manifest_sha256: String,
    /// Evaluation information cutoff (`RFC 3339` UTC).
    pub evaluation_as_of_utc: String,
    /// Calibration origin cutoff (`RFC 3339` UTC).
    pub origin_cutoff_utc: String,
    /// First evaluation UTC date (`YYYY-MM-DD`).
    pub start_date_utc: String,
    /// Last evaluation UTC date (`YYYY-MM-DD`).
    pub end_date_utc: String,
    /// Pillar 1: hashprice breakeven compression report.
    pub pillar1_hashprice_compression: HashpriceCompressionReport,
    /// Pillar 2: `2016`-block epoch dilation and transient attack-cost window report.
    pub pillar2_epoch_dilation_and_attack: EpochDilationAndAttackWindowReport,
    /// Pillar 3: Spot ETF, CME basis, and corporate-treasury `mNAV` cascade triggers report.
    pub pillar3_cascade_triggers: Pillar3CascadeTriggersReport,
    /// Composite multi-pillar co-movement evaluation.
    pub composite: CompositeEarlyWarningSummary,
    /// Producer-computed SHA-256 seal over all fields except `seal_sha256`.
    seal_sha256: String,
}

impl EarlyWarningReport {
    /// Returns the producer-computed 64-character lowercase hexadecimal SHA-256 seal.
    ///
    /// External crates cannot mutate or construct the private `seal_sha256` field directly:
    ///
    /// ```compile_fail
    /// use powsec_core::early_warning::EarlyWarningReport;
    ///
    /// fn tamper(mut report: EarlyWarningReport) {
    ///     report.seal_sha256 = String::new();
    /// }
    /// ```
    #[must_use]
    pub fn seal_sha256(&self) -> &str {
        &self.seal_sha256
    }

    /// Recomputes the canonical domain-separated SHA-256 digest over every report field except
    /// `seal_sha256`, normalizing `-0.0` to `0.0`.
    #[must_use]
    pub fn canonical_report_digest(&self) -> String {
        let mut h = Sha256Stream::new();
        h.update(REPORT_SEAL_DOMAIN);
        hash_run_provenance(&mut h, &self.provenance);
        hash_str(&mut h, &self.effective_config_sha256);
        hash_str(&mut h, &self.hindcast_effective_policy_sha256);
        hash_str(&mut h, &self.effective_policy_sha256);
        hash_str(&mut h, &self.evaluation_manifest_sha256);
        hash_str(&mut h, &self.cftc_cot_manifest_sha256);
        hash_str(&mut h, &self.evaluation_as_of_utc);
        hash_str(&mut h, &self.origin_cutoff_utc);
        hash_str(&mut h, &self.start_date_utc);
        hash_str(&mut h, &self.end_date_utc);
        hash_pillar1(&mut h, &self.pillar1_hashprice_compression);
        hash_pillar2(&mut h, &self.pillar2_epoch_dilation_and_attack);
        hash_pillar3(&mut h, &self.pillar3_cascade_triggers);
        hash_composite(&mut h, &self.composite);
        h.finalize_hex()
    }

    /// Verifies that every floating-point leaf is finite and that the stored `seal_sha256`
    /// matches [`Self::canonical_report_digest`].
    ///
    /// # Errors
    ///
    /// Returns [`EarlyWarningError::TamperedReport`] if any field changed after production, or
    /// [`EarlyWarningError::NonFiniteMetric`] if any floating-point leaf is `NaN` or infinite.
    pub fn verify_seal(&self) -> Result<(), EarlyWarningError> {
        let recomputed = self.canonical_report_digest();
        if self.seal_sha256 != recomputed {
            return Err(EarlyWarningError::TamperedReport {
                detail: format!(
                    "seal mismatch: stored=`{}` vs recomputed=`{recomputed}`",
                    self.seal_sha256
                ),
            });
        }
        verify_all_report_floats_finite(self)?;
        Ok(())
    }
}

fn verify_classification_floats_finite(
    c: &BinaryClassificationSummary,
    context: &str,
) -> Result<(), EarlyWarningError> {
    check_opt_finite(c.hit_rate_recall, context, "hit_rate_recall")?;
    check_opt_pair_finite(
        c.hit_rate_clopper_pearson_ci,
        context,
        "hit_rate_clopper_pearson_ci",
    )?;
    check_opt_finite(c.false_alarm_rate, context, "false_alarm_rate")?;
    check_opt_pair_finite(
        c.false_alarm_clopper_pearson_ci,
        context,
        "false_alarm_clopper_pearson_ci",
    )?;
    check_opt_finite(c.precision, context, "precision")?;
    check_opt_finite(
        c.hanssen_kuipers_skill_score,
        context,
        "hanssen_kuipers_skill_score",
    )?;
    Ok(())
}

fn verify_series_comparison_floats_finite(
    s: &ContinuousSeriesComparison,
    context: &str,
) -> Result<(), EarlyWarningError> {
    if let Some(ref q) = s.quantile_scores {
        let _ = checked_finite(q.rmse, context, "quantile_scores.rmse")?;
        for (i, &v) in q.mean_pinball.iter().enumerate() {
            let _ = checked_finite(v, context, &format!("quantile_scores.mean_pinball[{i}]"))?;
        }
        for (i, &v) in q.exceedance.iter().enumerate() {
            let _ = checked_finite(v, context, &format!("quantile_scores.exceedance[{i}]"))?;
        }
    }
    check_opt_finite(s.point_rmse, context, "point_rmse")?;
    check_opt_finite(s.mean_signed_error, context, "mean_signed_error")?;
    check_opt_finite(
        s.spearman_rank_agreement,
        context,
        "spearman_rank_agreement",
    )?;
    check_opt_finite(s.newey_west_mse_se, context, "newey_west_mse_se")?;
    check_opt_finite(
        s.stationary_bootstrap_mse_se,
        context,
        "stationary_bootstrap_mse_se",
    )?;
    Ok(())
}

fn verify_all_report_floats_finite(report: &EarlyWarningReport) -> Result<(), EarlyWarningError> {
    let p1 = &report.pillar1_hashprice_compression;
    for c in &p1.cohort_ladder {
        let _ = checked_finite(
            c.installed_hashrate_ehs,
            "p1.cohort",
            "installed_hashrate_ehs",
        )?;
        let _ = checked_finite(
            c.installed_fleet_share,
            "p1.cohort",
            "installed_fleet_share",
        )?;
        let _ = checked_finite(
            c.marginal_cutoff_usd_per_mwh,
            "p1.cohort",
            "marginal_cutoff_usd_per_mwh",
        )?;
        let _ = checked_finite(c.restart_usd_per_mwh, "p1.cohort", "restart_usd_per_mwh")?;
        let _ = checked_finite(
            c.marginal_cutoff_usd_per_ph_day,
            "p1.cohort",
            "marginal_cutoff_usd_per_ph_day",
        )?;
        let _ = checked_finite(
            c.restart_usd_per_ph_day,
            "p1.cohort",
            "restart_usd_per_ph_day",
        )?;
        let _ = checked_finite(
            c.net_non_energy_daily_burn_usd,
            "p1.cohort",
            "net_non_energy_daily_burn_usd",
        )?;
        let _ = checked_finite(
            c.all_in_cash_breakeven_usd_per_ph_day,
            "p1.cohort",
            "all_in_cash_breakeven_usd_per_ph_day",
        )?;
    }
    for d in &p1.daily_records {
        let _ = checked_finite(
            d.equilibrium_hashrate_ehs,
            "p1.daily",
            "equilibrium_hashrate_ehs",
        )?;
        let _ = checked_finite(
            d.realized_fee_per_block_btc,
            "p1.daily",
            "realized_fee_per_block_btc",
        )?;
        let _ = checked_finite(
            d.observed_equilibrium_hashprice_usd_per_ph_day,
            "p1.daily",
            "observed_equilibrium_hashprice_usd_per_ph_day",
        )?;
        check_opt_finite(
            d.observed_realized_hashprice_usd_per_ph_day,
            "p1.daily",
            "observed_realized_hashprice_usd_per_ph_day",
        )?;
        let _ = checked_finite(
            d.observed_sub_marginal_fleet_share,
            "p1.daily",
            "observed_sub_marginal_fleet_share",
        )?;
        let _ = checked_finite(
            d.observed_all_in_deficit_fleet_share,
            "p1.daily",
            "observed_all_in_deficit_fleet_share",
        )?;
        let _ = checked_finite(
            d.lowest_cutoff_headroom_ratio,
            "p1.daily",
            "lowest_cutoff_headroom_ratio",
        )?;
        check_opt_finite(
            d.observed_active_to_equilibrium_phi,
            "p1.daily",
            "observed_active_to_equilibrium_phi",
        )?;
        let _ = checked_finite(
            d.hindcast_equilibrium_hashrate_ehs,
            "p1.daily",
            "hindcast_equilibrium_hashrate_ehs",
        )?;
        let _ = checked_finite(
            d.hindcast_fee_per_block_btc,
            "p1.daily",
            "hindcast_fee_per_block_btc",
        )?;
        let _ = checked_finite(
            d.hindcast_equilibrium_hashprice_usd_per_ph_day,
            "p1.daily",
            "hindcast_equilibrium_hashprice_usd_per_ph_day",
        )?;
        let _ = checked_finite(
            d.hindcast_sub_marginal_fleet_share,
            "p1.daily",
            "hindcast_sub_marginal_fleet_share",
        )?;
        let _ = checked_finite(
            d.hindcast_inactive_fleet_share,
            "p1.daily",
            "hindcast_inactive_fleet_share",
        )?;
    }
    let _ = checked_finite(
        p1.min_observed_equilibrium_hashprice_usd_per_ph_day,
        "p1.summary",
        "min_observed_equilibrium_hashprice_usd_per_ph_day",
    )?;
    let _ = checked_finite(
        p1.max_observed_sub_marginal_fleet_share,
        "p1.summary",
        "max_observed_sub_marginal_fleet_share",
    )?;
    verify_classification_floats_finite(&p1.coincident_classification, "p1.coincident")?;
    verify_classification_floats_finite(
        &p1.forward_horizon_evaluation.classification,
        "p1.forward",
    )?;
    check_opt_finite(
        p1.episode_onset_lead.onset_recall,
        "p1.onset",
        "onset_recall",
    )?;
    verify_series_comparison_floats_finite(&p1.hindcast_hashprice_comparison, "p1.comparison")?;

    let p2 = &report.pillar2_epoch_dilation_and_attack;
    let _ = checked_finite(
        p2.nominal_epoch_seconds,
        "p2.summary",
        "nominal_epoch_seconds",
    )?;
    for d in &p2.daily_records {
        let _ = checked_finite(
            d.equilibrium_hashrate_ehs,
            "p2.daily",
            "equilibrium_hashrate_ehs",
        )?;
        check_opt_finite(
            d.observed_active_hashrate_ehs,
            "p2.daily",
            "observed_active_hashrate_ehs",
        )?;
        check_opt_finite(
            d.active_to_equilibrium_phi,
            "p2.daily",
            "active_to_equilibrium_phi",
        )?;
        check_opt_finite(
            d.throughput_dilation_factor,
            "p2.daily",
            "throughput_dilation_factor",
        )?;
        check_opt_finite(
            d.realized_block_interval_dilation,
            "p2.daily",
            "realized_block_interval_dilation",
        )?;
        check_opt_finite(
            d.expected_confirmation_latency_seconds,
            "p2.daily",
            "expected_confirmation_latency_seconds",
        )?;
        let _ = checked_finite(
            d.min_majority_attack_hashrate_ehs,
            "p2.daily",
            "min_majority_attack_hashrate_ehs",
        )?;
        let _ = checked_finite(
            d.pre_retarget_equilibrium_attack_hashrate_ehs,
            "p2.daily",
            "pre_retarget_equilibrium_attack_hashrate_ehs",
        )?;
        let _ = checked_finite(
            d.transient_attack_barrier_discount,
            "p2.daily",
            "transient_attack_barrier_discount",
        )?;
        let _ = checked_finite(
            d.single_regime_expected_attack_hashes,
            "p2.daily",
            "single_regime_expected_attack_hashes",
        )?;
        let _ = checked_finite(
            d.hindcast_active_to_equilibrium_phi,
            "p2.daily",
            "hindcast_active_to_equilibrium_phi",
        )?;
        let _ = checked_finite(
            d.hindcast_min_majority_attack_hashrate_ehs,
            "p2.daily",
            "hindcast_min_majority_attack_hashrate_ehs",
        )?;
        let _ = checked_finite(
            d.hindcast_idle_solvent_hashrate_ehs,
            "p2.daily",
            "hindcast_idle_solvent_hashrate_ehs",
        )?;
    }
    for ep in &p2.completed_epoch_windows {
        let _ = checked_finite(ep.dilation_ratio, "p2.epoch", "dilation_ratio")?;
        let _ = checked_finite(ep.difficulty, "p2.epoch", "difficulty")?;
        let _ = checked_finite(ep.next_difficulty, "p2.epoch", "next_difficulty")?;
        let _ = checked_finite(
            ep.difficulty_retarget_ratio,
            "p2.epoch",
            "difficulty_retarget_ratio",
        )?;
        check_opt_finite(ep.intra_epoch_min_phi, "p2.epoch", "intra_epoch_min_phi")?;
        check_opt_finite(
            ep.hindcast_realized_epoch_seconds_mean,
            "p2.epoch",
            "hindcast_realized_epoch_seconds_mean",
        )?;
    }
    let _ = checked_finite(
        p2.max_transient_attack_barrier_discount,
        "p2.summary",
        "max_transient_attack_barrier_discount",
    )?;
    verify_classification_floats_finite(
        &p2.epoch_dilation_warning_classification,
        "p2.dilation_cls",
    )?;
    verify_classification_floats_finite(
        &p2.downward_retarget_warning_classification,
        "p2.downward_cls",
    )?;
    verify_classification_floats_finite(
        &p2.daily_forward_retarget_evaluation.classification,
        "p2.daily_forward",
    )?;
    check_opt_finite(
        p2.hindcast_epoch_duration_spearman,
        "p2.summary",
        "hindcast_epoch_duration_spearman",
    )?;

    let etf = &report.pillar3_cascade_triggers.etf_channel;
    for d in &etf.daily_records {
        let _ = checked_finite(
            d.trailing_btc_log_return,
            "p3.etf.daily",
            "trailing_btc_log_return",
        )?;
        let _ = checked_finite(
            d.negative_momentum_signal,
            "p3.etf.daily",
            "negative_momentum_signal",
        )?;
        check_opt_finite(d.etf_net_flow_btc, "p3.etf.daily", "etf_net_flow_btc")?;
        let _ = checked_finite(
            d.hindcast_etf_redemption_btc_mean,
            "p3.etf.daily",
            "hindcast_etf_redemption_btc_mean",
        )?;
    }
    verify_classification_floats_finite(
        &etf.coincident_net_outflow_classification,
        "p3.etf.coincident_net",
    )?;
    verify_classification_floats_finite(
        &etf.coincident_acute_outflow_classification,
        "p3.etf.coincident_acute",
    )?;
    verify_classification_floats_finite(
        &etf.forward_session_acute_outflow_evaluation.classification,
        "p3.etf.forward_acute",
    )?;
    check_opt_finite(
        etf.acute_outflow_onset_lead.onset_recall,
        "p3.etf.onset",
        "onset_recall",
    )?;
    verify_series_comparison_floats_finite(
        &etf.hindcast_etf_redemption_comparison,
        "p3.etf.comparison",
    )?;

    let cme = &report.pillar3_cascade_triggers.cme_basis_channel;
    let _ = checked_finite(
        cme.basis_hurdle_annual_pct,
        "p3.cme.summary",
        "basis_hurdle_annual_pct",
    )?;
    for d in &cme.daily_records {
        check_opt_finite(
            d.cme_annualized_basis_pct,
            "p3.cme.daily",
            "cme_annualized_basis_pct",
        )?;
        check_opt_finite(
            d.hurdle_shortfall_annual_pct,
            "p3.cme.daily",
            "hurdle_shortfall_annual_pct",
        )?;
        let _ = checked_finite(
            d.hindcast_basis_annual_pct_mean,
            "p3.cme.daily",
            "hindcast_basis_annual_pct_mean",
        )?;
    }
    for iv in &cme.cftc_intervals {
        let _ = checked_finite(iv.report_change_btc, "p3.cme.interval", "report_change_btc")?;
        let _ = checked_finite(iv.oi_unwind_btc, "p3.cme.interval", "oi_unwind_btc")?;
        check_opt_finite(
            iv.in_interval_min_basis_pct,
            "p3.cme.interval",
            "in_interval_min_basis_pct",
        )?;
        check_opt_finite(
            iv.in_interval_max_hurdle_shortfall_pct,
            "p3.cme.interval",
            "in_interval_max_hurdle_shortfall_pct",
        )?;
    }
    verify_classification_floats_finite(
        &cme.pre_interval_contraction_classification,
        "p3.cme.pre_cls",
    )?;
    verify_classification_floats_finite(
        &cme.in_interval_nowcast_contraction_classification,
        "p3.cme.in_cls",
    )?;
    verify_classification_floats_finite(
        &cme.in_interval_acute_unwind_classification,
        "p3.cme.in_acute_cls",
    )?;
    check_opt_finite(
        cme.shortfall_vs_unwind_spearman,
        "p3.cme.summary",
        "shortfall_vs_unwind_spearman",
    )?;
    verify_series_comparison_floats_finite(&cme.hindcast_basis_comparison, "p3.cme.comparison")?;

    for ent in &report
        .pillar3_cascade_triggers
        .corporate_treasury_channel
        .entities
    {
        let _ = checked_finite(
            ent.covenant_mnav_threshold,
            "p3.corp.entity",
            "covenant_mnav_threshold",
        )?;
        let _ = checked_finite(
            ent.liquidation_ltv_threshold,
            "p3.corp.entity",
            "liquidation_ltv_threshold",
        )?;
        let _ = checked_finite(
            ent.secured_ltv_liquidation_threshold,
            "p3.corp.entity",
            "secured_ltv_liquidation_threshold",
        )?;
        for d in &ent.daily_records {
            check_opt_finite(
                d.gross_mnav_multiple,
                "p3.corp.daily",
                "gross_mnav_multiple",
            )?;
            check_opt_finite(d.net_ltv_ratio, "p3.corp.daily", "net_ltv_ratio")?;
            check_opt_finite(
                d.max_known_assumed_passive_outflow_usd,
                "p3.corp.daily",
                "max_known_assumed_passive_outflow_usd",
            )?;
            let _ = checked_finite(
                d.hindcast_gross_mnav_mean,
                "p3.corp.daily",
                "hindcast_gross_mnav_mean",
            )?;
        }
        for w in &ent.sale_windows {
            let _ = checked_finite(w.disclosed_btc_sold, "p3.corp.window", "disclosed_btc_sold")?;
            check_opt_finite(
                w.pre_window_min_gross_mnav,
                "p3.corp.window",
                "pre_window_min_gross_mnav",
            )?;
            check_opt_finite(
                w.pre_window_max_net_ltv,
                "p3.corp.window",
                "pre_window_max_net_ltv",
            )?;
            check_opt_finite(
                w.hindcast_window_btc_sold_mean,
                "p3.corp.window",
                "hindcast_window_btc_sold_mean",
            )?;
        }
        let _ = checked_finite(
            ent.total_disclosed_btc_sold,
            "p3.corp.summary",
            "total_disclosed_btc_sold",
        )?;
        let _ = checked_finite(
            ent.covenant_warned_btc_sold,
            "p3.corp.summary",
            "covenant_warned_btc_sold",
        )?;
        check_opt_finite(
            ent.covenant_window_recall,
            "p3.corp.summary",
            "covenant_window_recall",
        )?;
        check_opt_finite(
            ent.covenant_volume_weighted_recall,
            "p3.corp.summary",
            "covenant_volume_weighted_recall",
        )?;
        let _ = checked_finite(
            ent.parity_warned_btc_sold,
            "p3.corp.summary",
            "parity_warned_btc_sold",
        )?;
        check_opt_finite(
            ent.parity_volume_weighted_recall,
            "p3.corp.summary",
            "parity_volume_weighted_recall",
        )?;
        check_opt_finite(
            ent.min_observed_gross_mnav,
            "p3.corp.summary",
            "min_observed_gross_mnav",
        )?;
        check_opt_finite(
            ent.max_observed_net_ltv,
            "p3.corp.summary",
            "max_observed_net_ltv",
        )?;
        verify_series_comparison_floats_finite(
            &ent.hindcast_gross_mnav_comparison,
            "p3.corp.comparison",
        )?;
    }

    let comp = &report.composite;
    for d in &comp.daily_records {
        check_opt_finite(d.btc_log_return, "composite.daily", "btc_log_return")?;
    }
    verify_classification_floats_finite(&comp.coincident_classification, "composite.coincident")?;
    verify_classification_floats_finite(
        &comp.forward_horizon_evaluation.classification,
        "composite.forward",
    )?;
    check_opt_finite(
        comp.episode_onset_lead.onset_recall,
        "composite.onset",
        "onset_recall",
    )?;
    Ok(())
}

fn hash_classification(h: &mut Sha256Stream, c: &BinaryClassificationSummary) {
    hash_usize(h, c.sample_count);
    hash_u32(h, c.true_positives);
    hash_u32(h, c.false_positives);
    hash_u32(h, c.false_negatives);
    hash_u32(h, c.true_negatives);
    hash_opt_f64(h, c.hit_rate_recall);
    hash_opt_f64_pair(h, c.hit_rate_clopper_pearson_ci);
    hash_opt_f64(h, c.false_alarm_rate);
    hash_opt_f64_pair(h, c.false_alarm_clopper_pearson_ci);
    hash_opt_f64(h, c.precision);
    hash_opt_f64(h, c.hanssen_kuipers_skill_score);
}

fn hash_forward_horizon(h: &mut Sha256Stream, f: &UncensoredForwardHorizonSummary) {
    hash_usize(h, f.horizon_steps);
    hash_usize(h, f.total_observations);
    hash_usize(h, f.right_censored_tail_excluded);
    hash_classification(h, &f.classification);
}

fn hash_episode_lead(h: &mut Sha256Stream, e: &EpisodeOnsetLeadSummary) {
    hash_usize(h, e.lookback_steps);
    hash_usize(h, e.total_episode_onsets);
    hash_usize(h, e.verifiable_post_origin_onsets);
    hash_usize(h, e.warned_onsets);
    hash_opt_f64(h, e.onset_recall);
    hash_opt_usize(h, e.min_earliest_lead_steps);
    hash_opt_usize(h, e.max_earliest_lead_steps);
}

fn hash_series_comparison(h: &mut Sha256Stream, s: &ContinuousSeriesComparison) {
    hash_usize(h, s.pair_count);
    match s.quantile_scores {
        None => h.update(&[0]),
        Some(ref q) => {
            h.update(&[1]);
            hash_usize(h, q.count);
            hash_f64(h, q.rmse);
            for v in q.mean_pinball {
                hash_f64(h, v);
            }
            for v in q.exceedance {
                hash_f64(h, v);
            }
        }
    }
    hash_opt_f64(h, s.point_rmse);
    hash_opt_f64(h, s.mean_signed_error);
    hash_opt_f64(h, s.spearman_rank_agreement);
    hash_opt_f64(h, s.newey_west_mse_se);
    hash_opt_f64(h, s.stationary_bootstrap_mse_se);
}

fn hash_pillar1(h: &mut Sha256Stream, p: &HashpriceCompressionReport) {
    hash_usize(h, p.cohort_ladder.len());
    for c in &p.cohort_ladder {
        hash_str(h, &c.cohort_id);
        hash_f64(h, c.installed_hashrate_ehs);
        hash_f64(h, c.installed_fleet_share);
        hash_f64(h, c.marginal_cutoff_usd_per_mwh);
        hash_f64(h, c.restart_usd_per_mwh);
        hash_f64(h, c.marginal_cutoff_usd_per_ph_day);
        hash_f64(h, c.restart_usd_per_ph_day);
        hash_f64(h, c.net_non_energy_daily_burn_usd);
        hash_f64(h, c.all_in_cash_breakeven_usd_per_ph_day);
    }
    hash_usize(h, p.daily_records.len());
    for d in &p.daily_records {
        hash_str(h, &d.date_utc);
        hash_f64(h, d.equilibrium_hashrate_ehs);
        hash_f64(h, d.realized_fee_per_block_btc);
        hash_f64(h, d.observed_equilibrium_hashprice_usd_per_ph_day);
        hash_opt_f64(h, d.observed_realized_hashprice_usd_per_ph_day);
        hash_f64(h, d.observed_sub_marginal_fleet_share);
        hash_f64(h, d.observed_all_in_deficit_fleet_share);
        hash_f64(h, d.lowest_cutoff_headroom_ratio);
        hash_opt_f64(h, d.observed_active_to_equilibrium_phi);
        hash_bool(h, d.available_at_day_close);
        hash_bool(h, d.warning_active);
        hash_bool(h, d.retreat_stress_event);
        hash_f64(h, d.hindcast_equilibrium_hashrate_ehs);
        hash_f64(h, d.hindcast_fee_per_block_btc);
        hash_f64(h, d.hindcast_equilibrium_hashprice_usd_per_ph_day);
        hash_f64(h, d.hindcast_sub_marginal_fleet_share);
        hash_f64(h, d.hindcast_inactive_fleet_share);
    }
    hash_f64(h, p.min_observed_equilibrium_hashprice_usd_per_ph_day);
    hash_str(h, &p.min_observed_hashprice_date_utc);
    hash_f64(h, p.max_observed_sub_marginal_fleet_share);
    hash_usize(h, p.warning_days_count);
    hash_usize(h, p.retreat_event_days_count);
    hash_usize(h, p.late_after_day_close_count);
    hash_classification(h, &p.coincident_classification);
    hash_forward_horizon(h, &p.forward_horizon_evaluation);
    hash_episode_lead(h, &p.episode_onset_lead);
    hash_series_comparison(h, &p.hindcast_hashprice_comparison);
}

fn hash_pillar2(h: &mut Sha256Stream, p: &EpochDilationAndAttackWindowReport) {
    hash_f64(h, p.nominal_epoch_seconds);
    hash_usize(h, p.daily_records.len());
    for d in &p.daily_records {
        hash_str(h, &d.date_utc);
        hash_f64(h, d.equilibrium_hashrate_ehs);
        hash_opt_f64(h, d.observed_active_hashrate_ehs);
        hash_opt_f64(h, d.active_to_equilibrium_phi);
        hash_opt_f64(h, d.throughput_dilation_factor);
        hash_opt_f64(h, d.realized_block_interval_dilation);
        hash_opt_f64(h, d.expected_confirmation_latency_seconds);
        hash_f64(h, d.min_majority_attack_hashrate_ehs);
        hash_f64(h, d.pre_retarget_equilibrium_attack_hashrate_ehs);
        hash_f64(h, d.transient_attack_barrier_discount);
        hash_f64(h, d.single_regime_expected_attack_hashes);
        hash_f64(h, d.hindcast_active_to_equilibrium_phi);
        hash_f64(h, d.hindcast_min_majority_attack_hashrate_ehs);
        hash_f64(h, d.hindcast_idle_solvent_hashrate_ehs);
        hash_bool(h, d.available_at_day_close);
        hash_bool(h, d.dilation_warning_active);
    }
    hash_usize(h, p.completed_epoch_windows.len());
    for ep in &p.completed_epoch_windows {
        hash_usize(h, ep.post_cutoff_ordinal);
        hash_u32(h, ep.epoch_index);
        hash_u32(h, ep.start_height);
        hash_u32(h, ep.end_height);
        hash_str(h, &ep.end_block_header_utc);
        hash_i64(h, ep.realized_duration_seconds);
        hash_f64(h, ep.dilation_ratio);
        hash_f64(h, ep.difficulty);
        hash_f64(h, ep.next_difficulty);
        hash_f64(h, ep.difficulty_retarget_ratio);
        hash_bool(h, ep.is_downward_retarget);
        hash_bool(h, ep.is_dilated_epoch_event);
        hash_usize(h, ep.eligible_pre_close_eval_days);
        hash_opt_f64(h, ep.intra_epoch_min_phi);
        hash_bool(h, ep.preceded_by_daily_dilation_warning);
        hash_opt_i64(h, ep.earliest_warning_lead_seconds);
        hash_opt_f64(h, ep.hindcast_realized_epoch_seconds_mean);
    }
    hash_f64(h, p.max_transient_attack_barrier_discount);
    hash_str(h, &p.max_transient_discount_date_utc);
    hash_usize(h, p.dilated_epochs_count);
    hash_usize(h, p.downward_retarget_epochs_count);
    hash_usize(h, p.late_after_day_close_count);
    hash_classification(h, &p.epoch_dilation_warning_classification);
    hash_classification(h, &p.downward_retarget_warning_classification);
    hash_forward_horizon(h, &p.daily_forward_retarget_evaluation);
    hash_opt_f64(h, p.hindcast_epoch_duration_spearman);
}

fn hash_pillar3(h: &mut Sha256Stream, p: &Pillar3CascadeTriggersReport) {
    let etf = &p.etf_channel;
    hash_usize(h, etf.momentum_window_days);
    hash_usize(h, etf.warmup_days_verified);
    hash_usize(h, etf.open_nyse_sessions);
    hash_usize(h, etf.closed_nyse_days);
    hash_usize(h, etf.late_after_day_close_count);
    hash_usize(h, etf.daily_records.len());
    for d in &etf.daily_records {
        hash_str(h, &d.date_utc);
        hash_bool(h, d.nyse_market_open);
        hash_f64(h, d.trailing_btc_log_return);
        hash_f64(h, d.negative_momentum_signal);
        hash_bool(h, d.available_at_day_close);
        hash_bool(h, d.momentum_warning_active);
        hash_bool(h, d.zero_threshold_hazard_active);
        hash_opt_f64(h, d.etf_net_flow_btc);
        hash_opt_bool(h, d.net_outflow_event);
        hash_opt_bool(h, d.acute_outflow_event);
        hash_f64(h, d.hindcast_etf_redemption_btc_mean);
    }
    hash_classification(h, &etf.coincident_net_outflow_classification);
    hash_classification(h, &etf.coincident_acute_outflow_classification);
    hash_forward_horizon(h, &etf.forward_session_acute_outflow_evaluation);
    hash_episode_lead(h, &etf.acute_outflow_onset_lead);
    hash_series_comparison(h, &etf.hindcast_etf_redemption_comparison);

    let cme = &p.cme_basis_channel;
    hash_f64(h, cme.basis_hurdle_annual_pct);
    hash_bool(h, cme.daily_unwind_disclosure_available);
    hash_usize(h, cme.observed_cme_sessions);
    hash_usize(h, cme.unarchived_expiry_roll_sessions);
    hash_usize(h, cme.closed_cme_days);
    hash_usize(h, cme.late_after_day_close_count);
    hash_usize(h, cme.excluded_unobserved_pre_intervals);
    hash_usize(h, cme.excluded_unobserved_nowcast_intervals);
    hash_usize(h, cme.daily_records.len());
    for d in &cme.daily_records {
        hash_str(h, &d.date_utc);
        hash_str(h, d.observation_status.as_str());
        hash_opt_f64(h, d.cme_annualized_basis_pct);
        hash_opt_bool(h, d.hurdle_breach_active);
        hash_bool(h, d.available_at_day_close);
        hash_opt_bool(h, d.hurdle_breach_active_at_day_close);
        hash_opt_f64(h, d.hurdle_shortfall_annual_pct);
        hash_f64(h, d.hindcast_basis_annual_pct_mean);
    }
    hash_usize(h, cme.cftc_intervals.len());
    for iv in &cme.cftc_intervals {
        hash_str(h, &iv.previous_report_date_utc);
        hash_str(h, &iv.report_date_utc);
        hash_i64(h, iv.released_at_ms);
        hash_f64(h, iv.report_change_btc);
        hash_f64(h, iv.oi_unwind_btc);
        hash_bool(h, iv.net_oi_contraction);
        hash_bool(h, iv.acute_oi_unwind);
        hash_usize(h, iv.pre_interval_observed_sessions);
        hash_usize(h, iv.eligible_pre_interval_cme_sessions);
        hash_opt_bool(h, iv.pre_interval_hurdle_breach);
        hash_usize(h, iv.in_interval_observed_sessions);
        hash_usize(h, iv.eligible_in_interval_pre_release_cme_sessions);
        hash_opt_bool(h, iv.in_interval_pre_release_hurdle_breach);
        hash_opt_f64(h, iv.in_interval_min_basis_pct);
        hash_opt_f64(h, iv.in_interval_max_hurdle_shortfall_pct);
    }
    hash_classification(h, &cme.pre_interval_contraction_classification);
    hash_classification(h, &cme.in_interval_nowcast_contraction_classification);
    hash_classification(h, &cme.in_interval_acute_unwind_classification);
    hash_opt_f64(h, cme.shortfall_vs_unwind_spearman);
    hash_series_comparison(h, &cme.hindcast_basis_comparison);

    let corp = &p.corporate_treasury_channel;
    hash_usize(h, corp.entities.len());
    for ent in &corp.entities {
        hash_str(h, &ent.entity_id);
        hash_str(h, &ent.issuer_cik);
        hash_f64(h, ent.covenant_mnav_threshold);
        hash_f64(h, ent.liquidation_ltv_threshold);
        hash_f64(h, ent.secured_ltv_liquidation_threshold);
        hash_usize(h, ent.open_equity_sessions);
        hash_usize(h, ent.closed_equity_days);
        hash_usize(h, ent.observed_gross_mnav_open_sessions);
        hash_usize(h, ent.missing_open_session_gross_mnav_count);
        hash_usize(h, ent.late_after_day_close_count);
        hash_usize(h, ent.daily_sale_disclosures_present_count);
        hash_usize(h, ent.daily_records.len());
        for d in &ent.daily_records {
            hash_str(h, &d.date_utc);
            hash_bool(h, d.equity_market_open);
            hash_opt_f64(h, d.gross_mnav_multiple);
            hash_opt_f64(h, d.net_ltv_ratio);
            hash_opt_bool(h, d.covenant_mnav_breach);
            hash_bool(h, d.available_at_day_close);
            hash_opt_bool(h, d.covenant_mnav_breach_at_day_close);
            hash_opt_bool(h, d.parity_mnav_warning);
            hash_opt_bool(h, d.net_ltv_liquidation_breach);
            hash_opt_bool(h, d.conjunctive_engine5_mnav_and_ltv_breach);
            hash_usize(h, d.known_index_events_count);
            hash_bool(h, d.pending_approved_deletion);
            hash_bool(h, d.effective_approved_deletion);
            hash_opt_f64(h, d.max_known_assumed_passive_outflow_usd);
            hash_f64(h, d.hindcast_gross_mnav_mean);
        }
        hash_usize(h, ent.sale_windows.len());
        for w in &ent.sale_windows {
            hash_str(h, &w.accession_number);
            hash_str(h, &w.start_date_utc);
            hash_str(h, &w.end_date_utc);
            hash_i64(h, w.filing_released_at_ms);
            hash_f64(h, w.disclosed_btc_sold);
            hash_usize(h, w.eligible_pre_window_open_sessions);
            hash_opt_f64(h, w.pre_window_min_gross_mnav);
            hash_opt_f64(h, w.pre_window_max_net_ltv);
            hash_bool(h, w.preceded_by_covenant_mnav_breach);
            hash_opt_u32(h, w.covenant_breach_earliest_lead_days);
            hash_bool(h, w.preceded_by_parity_mnav_warning);
            hash_bool(h, w.preceded_by_conjunctive_mnav_and_ltv_breach);
            hash_opt_f64(h, w.hindcast_window_btc_sold_mean);
        }
        hash_usize(h, ent.disclosed_windows_count);
        hash_f64(h, ent.total_disclosed_btc_sold);
        hash_usize(h, ent.covenant_warned_windows_count);
        hash_f64(h, ent.covenant_warned_btc_sold);
        hash_opt_f64(h, ent.covenant_window_recall);
        hash_opt_f64(h, ent.covenant_volume_weighted_recall);
        hash_usize(h, ent.parity_warned_windows_count);
        hash_f64(h, ent.parity_warned_btc_sold);
        hash_opt_f64(h, ent.parity_volume_weighted_recall);
        hash_usize(h, ent.conjunctive_ltv_warned_windows_count);
        hash_opt_f64(h, ent.min_observed_gross_mnav);
        hash_opt_str(h, &ent.min_observed_gross_mnav_date_utc);
        hash_opt_f64(h, ent.max_observed_net_ltv);
        hash_opt_str(h, &ent.max_observed_net_ltv_date_utc);
        hash_series_comparison(h, &ent.hindcast_gross_mnav_comparison);
    }
}

fn hash_composite(h: &mut Sha256Stream, c: &CompositeEarlyWarningSummary) {
    hash_usize(h, c.daily_records.len());
    for d in &c.daily_records {
        hash_str(h, &d.date_utc);
        hash_bool(h, d.pillar1_hashprice_active);
        hash_bool(h, d.pillar2_dilation_active);
        hash_bool(h, d.pillar3_cascade_active);
        hash_u8(h, d.active_pillar_count);
        hash_bool(h, d.composite_warning_active);
        hash_opt_f64(h, d.btc_log_return);
        hash_bool(h, d.acute_btc_drop_event);
    }
    hash_usize(h, c.multi_pillar_warning_days);
    hash_usize(h, c.acute_btc_drop_days);
    hash_classification(h, &c.coincident_classification);
    hash_forward_horizon(h, &c.forward_horizon_evaluation);
    hash_episode_lead(h, &c.episode_onset_lead);
}

struct VerifiedEvalContext {
    evaluation_manifest_sha256: String,
    cftc_cot_manifest_sha256: String,
    origin_cutoff_ms: i64,
    evaluation_as_of_ms: i64,
    origin_cutoff_utc: String,
    start_date_utc: String,
    end_date_utc: String,
}

fn verify_calibration_pins(
    verified_scenario: &VerifiedScenario,
    cal_manifest: &crate::dataset::VerifiedDatasetManifest,
) -> Result<(), EarlyWarningError> {
    if cal_manifest.manifest_sha256 != verified_scenario.config.simulation.dataset_manifest_sha256
        || cal_manifest.manifest_sha256 != verified_scenario.dataset_manifest.manifest_sha256
        || cal_manifest.cutoff_utc != verified_scenario.dataset_manifest.cutoff_utc
    {
        return Err(EarlyWarningError::TamperedProvenance {
            detail: String::from(
                "reloaded calibration manifest disagrees with scenario pin or verified manifest",
            ),
        });
    }

    Ok(())
}

fn verify_daily_span(
    hindcast: &Regime2HindcastReport,
    rebuilt_prov: &crate::hindcast::HindcastConditioningProvenance,
) -> Result<(), EarlyWarningError> {
    if hindcast.daily.is_empty() {
        return Err(EarlyWarningError::MissingObservation {
            context: String::from("hindcast.daily"),
            key: String::from("empty daily schedule"),
        });
    }
    let grid_slots: Vec<UtcDailyGridSlot<&str>> = hindcast
        .daily
        .iter()
        .map(|d| UtcDailyGridSlot {
            date_utc: d.date_utc.as_str(),
            loss: Some(0.0),
        })
        .collect();
    if grid_slots.len() >= 2 {
        verify_utc_daily_cadence(&grid_slots).map_err(EarlyWarningError::Cadence)?;
    }
    let first_date = hindcast
        .daily
        .first()
        .map(|d| d.date_utc.as_str())
        .unwrap_or("");
    let last_date = hindcast
        .daily
        .last()
        .map(|d| d.date_utc.as_str())
        .unwrap_or("");
    if first_date != rebuilt_prov.start_date_utc || last_date != rebuilt_prov.end_date_utc {
        return Err(EarlyWarningError::TamperedProvenance {
            detail: format!(
                "hindcast.daily span [{first_date}, {last_date}] != schedule span [{}, {}]",
                rebuilt_prov.start_date_utc, rebuilt_prov.end_date_utc
            ),
        });
    }

    Ok(())
}

fn verify_provenance_and_manifests(
    repo_root: &Path,
    verified_scenario: &VerifiedScenario,
    hindcast_policy: &HindcastExecutionPolicy,
    hindcast: &Regime2HindcastReport,
    policy: &EarlyWarningPolicy,
) -> Result<VerifiedEvalContext, EarlyWarningError> {
    verified_scenario
        .verify_untampered()
        .map_err(|detail| EarlyWarningError::TamperedProvenance { detail })?;
    verify_ex_ante_calibration_scenario(
        verified_scenario,
        &hindcast_policy.max_calibration_cutoff_utc,
    )
    .map_err(|err| EarlyWarningError::TamperedProvenance {
        detail: err.to_string(),
    })?;

    let mut expected_prov = RunProvenance::from_verified_scenario(verified_scenario);
    if let Some(ref ps) = hindcast_policy.policy_sha256 {
        expected_prov = expected_prov.with_policy_sha256(ps);
    }
    if hindcast.provenance != expected_prov {
        return Err(EarlyWarningError::TamperedProvenance {
            detail: String::from("hindcast.provenance disagrees with expected RunProvenance"),
        });
    }
    if hindcast.override_paths_configured != hindcast_policy.override_paths {
        return Err(EarlyWarningError::TamperedProvenance {
            detail: String::from("hindcast.override_paths_configured disagrees with policy"),
        });
    }
    let expected_paths = hindcast_policy
        .override_paths
        .unwrap_or(verified_scenario.config.simulation.monte_carlo_paths);
    if hindcast.paths_executed != expected_paths {
        return Err(EarlyWarningError::TamperedProvenance {
            detail: format!(
                "hindcast.paths_executed ({}) != expected ({expected_paths})",
                hindcast.paths_executed
            ),
        });
    }
    if verified_scenario.config.canonical_effective_config_sha256()
        != hindcast.effective_config_sha256
    {
        return Err(EarlyWarningError::TamperedProvenance {
            detail: String::from("effective_config_sha256 mismatch between scenario and hindcast"),
        });
    }
    if verified_scenario.config.scenario_id != hindcast.scenario_id {
        return Err(EarlyWarningError::TamperedProvenance {
            detail: format!(
                "scenario_id mismatch: `{}` vs `{}`",
                verified_scenario.config.scenario_id, hindcast.scenario_id
            ),
        });
    }
    if hindcast_policy.effective_policy_sha256() != hindcast.effective_policy_sha256 {
        return Err(EarlyWarningError::TamperedProvenance {
            detail: String::from("effective_policy_sha256 mismatch between policy and hindcast"),
        });
    }
    if policy.evaluation_manifest_rel_path
        != hindcast.conditioning_provenance.evaluation_manifest_path
    {
        return Err(EarlyWarningError::TamperedProvenance {
            detail: String::from("evaluation_manifest_rel_path mismatch against hindcast"),
        });
    }

    let dp = &policy.consensus_replay_policy.dataset_policy;
    let eval_manifest =
        verify_dataset_manifest_file(repo_root, &policy.evaluation_manifest_rel_path, dp)
            .map_err(EarlyWarningError::Dataset)?;
    if eval_manifest.dataset_mode != DatasetMode::Empirical {
        return Err(EarlyWarningError::InvalidPolicy {
            detail: String::from("evaluation manifest must have dataset_mode=empirical"),
        });
    }
    if eval_manifest.manifest_sha256 != hindcast.conditioning_provenance.evaluation_manifest_sha256
    {
        return Err(EarlyWarningError::TamperedProvenance {
            detail: String::from("evaluation_manifest_sha256 mismatch against hindcast"),
        });
    }

    let cftc_manifest =
        verify_dataset_manifest_file(repo_root, &policy.cftc_cot_manifest_rel_path, dp)
            .map_err(EarlyWarningError::Dataset)?;
    if cftc_manifest.dataset_mode != DatasetMode::Empirical {
        return Err(EarlyWarningError::InvalidPolicy {
            detail: String::from("CFTC COT manifest must have dataset_mode=empirical"),
        });
    }

    let cal_manifest_rel = &verified_scenario.config.simulation.dataset_manifest_path;
    let cal_manifest = verify_dataset_manifest_file(repo_root, cal_manifest_rel, dp)
        .map_err(EarlyWarningError::Dataset)?;
    if cal_manifest.dataset_mode != DatasetMode::Empirical {
        return Err(EarlyWarningError::InvalidPolicy {
            detail: String::from("calibration manifest must have dataset_mode=empirical"),
        });
    }
    verify_calibration_pins(verified_scenario, &cal_manifest)?;

    let rebuilt_schedule = load_verified_regime2_conditioning_schedule(
        repo_root,
        &policy.evaluation_manifest_rel_path,
        dp,
        &cal_manifest.cutoff_utc,
        &hindcast.conditioning_provenance.end_date_utc,
    )
    .map_err(|err| EarlyWarningError::TamperedProvenance {
        detail: format!("failed to rebuild conditioning schedule: {err}"),
    })?;
    let rebuilt_prov = rebuilt_schedule.provenance();
    if rebuilt_prov != hindcast.conditioning_provenance {
        return Err(EarlyWarningError::TamperedProvenance {
            detail: String::from(
                "rebuilt conditioning schedule provenance disagrees with hindcast.conditioning_provenance",
            ),
        });
    }
    if let Some(ref boundary) = hindcast_policy.expected_experiment_boundary
        && (boundary.expected_calibration_manifest_sha256 != cal_manifest.manifest_sha256
            || boundary.expected_evaluation_manifest_sha256 != eval_manifest.manifest_sha256
            || boundary.expected_origin_cutoff_utc != cal_manifest.cutoff_utc
            || boundary.expected_start_date_utc != rebuilt_prov.start_date_utc
            || boundary.expected_end_date_utc != rebuilt_prov.end_date_utc)
    {
        return Err(EarlyWarningError::TamperedProvenance {
            detail: String::from(
                "expected_experiment_boundary disagrees with verified manifests or schedule",
            ),
        });
    }
    verify_regime2_producer_binding(
        verified_scenario,
        &rebuilt_schedule,
        hindcast_policy,
        hindcast,
    )
    .map_err(|err| EarlyWarningError::TamperedProvenance {
        detail: format!("producer binding verification failed: {err}"),
    })?;

    let origin_cutoff_utc = &rebuilt_prov.origin_cutoff_utc;
    let origin_cutoff_ms = parse_rfc3339_utc_ms(origin_cutoff_utc)?;
    let evaluation_as_of_ms = parse_rfc3339_utc_ms(&policy.evaluation_as_of_utc)?;
    let eval_manifest_cutoff_ms = parse_rfc3339_utc_ms(&eval_manifest.cutoff_utc)?;
    let cftc_manifest_cutoff_ms = parse_rfc3339_utc_ms(&cftc_manifest.cutoff_utc)?;
    let min_manifest_cutoff_ms = eval_manifest_cutoff_ms.min(cftc_manifest_cutoff_ms);
    if origin_cutoff_ms >= evaluation_as_of_ms || evaluation_as_of_ms > min_manifest_cutoff_ms {
        return Err(EarlyWarningError::CausalBoundaryViolation {
            detail: format!(
                "require origin_cutoff_ms ({origin_cutoff_ms}) < evaluation_as_of_ms ({evaluation_as_of_ms}) <= min_manifest_cutoff_ms ({min_manifest_cutoff_ms})"
            ),
        });
    }

    verify_daily_span(hindcast, &rebuilt_prov)?;

    Ok(VerifiedEvalContext {
        evaluation_manifest_sha256: eval_manifest.manifest_sha256,
        cftc_cot_manifest_sha256: cftc_manifest.manifest_sha256,
        origin_cutoff_ms,
        evaluation_as_of_ms,
        origin_cutoff_utc: rebuilt_prov.origin_cutoff_utc,
        start_date_utc: rebuilt_prov.start_date_utc,
        end_date_utc: rebuilt_prov.end_date_utc,
    })
}

fn verify_table6_entity_ciks(
    repo_root: &Path,
    manifest_rel_path: &str,
    dp: &DatasetVerificationPolicy,
    verified_scenario: &VerifiedScenario,
    policy_ciks: &BTreeMap<String, String>,
) -> Result<(), EarlyWarningError> {
    let scenario_entities: BTreeSet<&str> = verified_scenario
        .config
        .engine5_liquidity_cascade
        .corporate_treasuries
        .iter()
        .map(|t| t.entity_id.as_str())
        .collect();
    for entity_id in &scenario_entities {
        if !policy_ciks.contains_key(*entity_id) {
            return Err(EarlyWarningError::TreasuryEntityCikMismatch {
                entity_id: String::from(*entity_id),
                policy_cik: String::new(),
                expected_cik: None,
                detail: String::from(
                    "configured scenario treasury entity is missing from policy.corporate_treasury_cik_by_entity_id",
                ),
            });
        }
    }
    for (entity_id, cik) in policy_ciks {
        if !scenario_entities.contains(entity_id.as_str()) {
            return Err(EarlyWarningError::TreasuryEntityCikMismatch {
                entity_id: entity_id.clone(),
                policy_cik: cik.clone(),
                expected_cik: None,
                detail: String::from(
                    "policy.corporate_treasury_cik_by_entity_id contains entity not configured in scenario",
                ),
            });
        }
    }
    if scenario_entities.is_empty() {
        return Ok(());
    }

    let (source_path, table) = load_verified_empirical_table_value(
        repo_root,
        manifest_rel_path,
        dp,
        DatasetTableKind::CorporateTreasuriesMnav,
        "Table 6",
    )
    .map_err(EarlyWarningError::Dataset)?;
    let obj = table.as_object().map_err(|err| {
        EarlyWarningError::Dataset(DatasetError::SchemaStructure {
            context: source_path.clone(),
            detail: err.to_string(),
        })
    })?;
    let filings = obj
        .get("filings")
        .and_then(|v| v.as_array().ok())
        .ok_or_else(|| {
            EarlyWarningError::Dataset(DatasetError::SchemaStructure {
                context: source_path.clone(),
                detail: String::from("Table 6 missing filings array"),
            })
        })?;
    let mut cik_by_entity: BTreeMap<String, String> = BTreeMap::new();
    let mut entity_by_cik: BTreeMap<String, String> = BTreeMap::new();
    for (idx, filing) in filings.iter().enumerate() {
        let fobj = filing.as_object().map_err(|err| {
            EarlyWarningError::Dataset(DatasetError::SchemaStructure {
                context: format!("{source_path}:filings[{idx}]"),
                detail: err.to_string(),
            })
        })?;
        let entity_id = fobj
            .get("entity_id")
            .and_then(|v| v.as_str().ok())
            .ok_or_else(|| {
                EarlyWarningError::Dataset(DatasetError::SchemaStructure {
                    context: format!("{source_path}:filings[{idx}]"),
                    detail: String::from("filing missing entity_id string"),
                })
            })?;
        let cik = fobj
            .get("cik")
            .and_then(|v| v.as_str().ok())
            .ok_or_else(|| {
                EarlyWarningError::Dataset(DatasetError::SchemaStructure {
                    context: format!("{source_path}:filings[{idx}]"),
                    detail: String::from("filing missing cik string"),
                })
            })?;
        if let Some(prev) = cik_by_entity.get(entity_id) {
            if prev != cik {
                return Err(EarlyWarningError::TreasuryEntityCikMismatch {
                    entity_id: String::from(entity_id),
                    policy_cik: String::from(cik),
                    expected_cik: Some(prev.clone()),
                    detail: format!(
                        "Table 6 filings disagree on CIK for `{entity_id}`: `{prev}` vs `{cik}`"
                    ),
                });
            }
        } else {
            cik_by_entity.insert(String::from(entity_id), String::from(cik));
        }
        if let Some(prev_ent) = entity_by_cik.get(cik) {
            if prev_ent != entity_id {
                return Err(EarlyWarningError::TreasuryEntityCikMismatch {
                    entity_id: String::from(entity_id),
                    policy_cik: String::from(cik),
                    expected_cik: None,
                    detail: format!(
                        "Table 6 filings bind CIK `{cik}` to multiple entities: `{prev_ent}` and `{entity_id}`"
                    ),
                });
            }
        } else {
            entity_by_cik.insert(String::from(cik), String::from(entity_id));
        }
    }

    for (entity_id, policy_cik) in policy_ciks {
        let Some(expected_cik) = cik_by_entity.get(entity_id) else {
            return Err(EarlyWarningError::TreasuryEntityCikMismatch {
                entity_id: entity_id.clone(),
                policy_cik: policy_cik.clone(),
                expected_cik: None,
                detail: format!("Table 6 filings contain no record for entity `{entity_id}`"),
            });
        };
        if expected_cik != policy_cik {
            return Err(EarlyWarningError::TreasuryEntityCikMismatch {
                entity_id: entity_id.clone(),
                policy_cik: policy_cik.clone(),
                expected_cik: Some(expected_cik.clone()),
                detail: format!(
                    "Table 6 binds `{entity_id}` to CIK `{expected_cik}`, not policy CIK `{policy_cik}`"
                ),
            });
        }
    }
    Ok(())
}

fn build_cohort_ladder(
    verified_scenario: &VerifiedScenario,
) -> Result<(Vec<CohortBreakevenProfile>, f64, f64), EarlyWarningError> {
    let cohorts = &verified_scenario.config.engine2_miners.cohorts;
    let total_installed_ehs: f64 = cohorts.iter().map(|c| c.installed_hashrate_ehs).sum();
    if !total_installed_ehs.is_finite() || total_installed_ehs <= 0.0 {
        return Err(EarlyWarningError::NonFiniteMetric {
            context: String::from("pillar1.cohort_ladder"),
            detail: format!("total_installed_ehs={total_installed_ehs} must be finite and > 0"),
        });
    }
    let mut ladder = Vec::with_capacity(cohorts.len());
    let mut min_cutoff = f64::INFINITY;
    for c in cohorts {
        let marginal_cutoff_usd_per_mwh = match c.curtailment_payoff_mode {
            CurtailmentPayoffMode::AvoidedTariffOnly => c.power_tariff_usd_per_mwh,
            CurtailmentPayoffMode::AdditiveCredit => {
                c.power_tariff_usd_per_mwh + c.curtailment_credit_usd_per_mwh
            }
            CurtailmentPayoffMode::StrikeReplacement => c.curtailment_credit_usd_per_mwh,
        };
        let restart_usd_per_mwh = marginal_cutoff_usd_per_mwh + c.restart_hysteresis_usd_per_mwh;
        let marginal_cutoff_usd_per_ph_day = checked_finite(
            MWH_PER_PH_DAY_PER_J_TH * c.efficiency_j_per_th * marginal_cutoff_usd_per_mwh,
            "pillar1.cohort_ladder",
            "marginal_cutoff_usd_per_ph_day",
        )?;
        let restart_usd_per_ph_day = checked_finite(
            MWH_PER_PH_DAY_PER_J_TH * c.efficiency_j_per_th * restart_usd_per_mwh,
            "pillar1.cohort_ladder",
            "restart_usd_per_ph_day",
        )?;
        let net_non_energy_daily_burn_usd = checked_finite(
            (c.fixed_opex_usd_per_day + c.debt_service_usd_per_day - c.ai_hpc_revenue_usd_per_day)
                .max(0.0),
            "pillar1.cohort_ladder",
            "net_non_energy_daily_burn_usd",
        )?;
        let non_energy_per_ph_day = checked_finite(
            checked_finite(
                net_non_energy_daily_burn_usd / c.installed_hashrate_ehs,
                "pillar1.cohort_ladder",
                "non_energy_burn_per_eh_day",
            )? / PH_PER_EH,
            "pillar1.cohort_ladder",
            "non_energy_burn_per_ph_day",
        )?;
        let all_in_cash_breakeven_usd_per_ph_day = checked_finite(
            marginal_cutoff_usd_per_ph_day + non_energy_per_ph_day,
            "pillar1.cohort_ladder",
            "all_in_cash_breakeven_usd_per_ph_day",
        )?;
        let installed_fleet_share = checked_finite(
            c.installed_hashrate_ehs / total_installed_ehs,
            "pillar1.cohort_ladder",
            "installed_fleet_share",
        )?;
        min_cutoff = min_cutoff.min(marginal_cutoff_usd_per_ph_day);
        ladder.push(CohortBreakevenProfile {
            cohort_id: c.cohort_id.clone(),
            installed_hashrate_ehs: normalize_zero(c.installed_hashrate_ehs),
            installed_fleet_share,
            marginal_cutoff_usd_per_mwh: normalize_zero(marginal_cutoff_usd_per_mwh),
            restart_usd_per_mwh: normalize_zero(restart_usd_per_mwh),
            marginal_cutoff_usd_per_ph_day,
            restart_usd_per_ph_day,
            net_non_energy_daily_burn_usd,
            all_in_cash_breakeven_usd_per_ph_day,
        });
    }
    if !min_cutoff.is_finite() || min_cutoff <= 0.0 {
        return Err(EarlyWarningError::NonFiniteMetric {
            context: String::from("pillar1.cohort_ladder"),
            detail: format!(
                "min_marginal_cutoff_usd_per_ph_day={min_cutoff} must be finite and > 0"
            ),
        });
    }
    Ok((ladder, total_installed_ehs, min_cutoff))
}

fn evaluate_pillar1<'a>(
    verified_scenario: &VerifiedScenario,
    hindcast: &'a Regime2HindcastReport,
    policy: &EarlyWarningPolicy,
    chain_by_date: &BTreeMap<&str, &DailyChainStatRecord>,
    spot_by_date: &BTreeMap<&str, &BtcSpotAndAiIndexRecord>,
    eval_dates: &[&'a str],
) -> Result<(HashpriceCompressionReport, Vec<f64>), EarlyWarningError> {
    let (cohort_ladder, total_installed_ehs, min_marginal_cutoff) =
        build_cohort_ladder(verified_scenario)?;
    let daa = &verified_scenario.config.engine1_daa;
    let expected_blocks_per_day = SECONDS_PER_DAY / daa.target_block_seconds;
    let block_subsidy_btc = daa.block_subsidy_btc;

    let mut daily_records = Vec::with_capacity(hindcast.daily.len());
    let mut warnings = Vec::with_capacity(hindcast.daily.len());
    let mut events = Vec::with_capacity(hindcast.daily.len());
    let mut hc_points = Vec::with_capacity(hindcast.daily.len());
    let mut eq_hashrates = Vec::with_capacity(hindcast.daily.len());

    let mut min_hp = f64::INFINITY;
    let mut min_hp_date = String::new();
    let mut max_sub_share = 0.0_f64;
    let mut warning_days_count = 0_usize;
    let mut retreat_event_days_count = 0_usize;
    let mut late_after_day_close_count = 0_usize;

    for hc in &hindcast.daily {
        let date = hc.date_utc.as_str();
        let day_end_ms = utc_day_end_ms(date, "pillar1.day_end")?;
        let chain =
            chain_by_date
                .get(date)
                .ok_or_else(|| EarlyWarningError::MissingObservation {
                    context: String::from("pillar1.table1"),
                    key: String::from(date),
                })?;
        let spot = spot_by_date
            .get(date)
            .ok_or_else(|| EarlyWarningError::MissingObservation {
                context: String::from("pillar1.table2"),
                key: String::from(date),
            })?;
        let available_at_day_close =
            chain.released_at_ms <= day_end_ms && spot.released_at_ms <= day_end_ms;
        if !available_at_day_close {
            late_after_day_close_count += 1;
        }

        let eq_h =
            derive_equilibrium_hashrate_ehs(chain.difficulty_close, daa.target_block_seconds)
                .map_err(|err| EarlyWarningError::NonFiniteMetric {
                    context: String::from("pillar1.eq_hashrate"),
                    detail: err.to_string(),
                })?;
        let eq_h = checked_finite(eq_h, "pillar1.eq_hashrate", "equilibrium_hashrate_ehs")?;
        eq_hashrates.push(eq_h);

        let realized_fee_per_block_btc = if chain.blocks_mined > 0 {
            checked_finite(
                chain.total_fee_btc / f64::from(chain.blocks_mined),
                "pillar1.hashprice",
                "realized_fee_per_block_btc",
            )?
        } else {
            0.0
        };
        let eq_gross_usd = checked_finite(
            expected_blocks_per_day
                * checked_finite(
                    block_subsidy_btc + realized_fee_per_block_btc,
                    "pillar1.hashprice",
                    "eq_reward_per_block_btc",
                )?
                * spot.btc_close_usd,
            "pillar1.hashprice",
            "eq_gross_usd",
        )?;
        let obs_eq_hp = checked_finite(
            checked_finite(
                eq_gross_usd / eq_h,
                "pillar1.hashprice",
                "observed_eq_hashprice_per_eh_day",
            )? / PH_PER_EH,
            "pillar1.hashprice",
            "observed_equilibrium_hashprice_usd_per_ph_day",
        )?;
        let obs_realized_hp = match chain.estimated_active_hashrate_ehs {
            Some(h_act) if h_act > 0.0 => {
                let gross_btc = checked_finite(
                    f64::from(chain.blocks_mined) * block_subsidy_btc + chain.total_fee_btc,
                    "pillar1.hashprice",
                    "realized_gross_btc",
                )?;
                let gross_usd = checked_finite(
                    gross_btc * spot.btc_close_usd,
                    "pillar1.hashprice",
                    "realized_gross_usd",
                )?;
                let per_eh = checked_finite(
                    gross_usd / h_act,
                    "pillar1.hashprice",
                    "realized_hashprice_per_eh_day",
                )?;
                Some(checked_finite(
                    per_eh / PH_PER_EH,
                    "pillar1.hashprice",
                    "observed_realized_hashprice_usd_per_ph_day",
                )?)
            }
            _ => None,
        };

        let mut sub_inst_ehs = 0.0_f64;
        let mut deficit_inst_ehs = 0.0_f64;
        for c in &cohort_ladder {
            if obs_eq_hp < c.marginal_cutoff_usd_per_ph_day {
                sub_inst_ehs = checked_finite(
                    sub_inst_ehs + c.installed_hashrate_ehs,
                    "pillar1.hashprice",
                    "sub_marginal_installed_ehs",
                )?;
            }
            if obs_eq_hp < c.all_in_cash_breakeven_usd_per_ph_day {
                deficit_inst_ehs = checked_finite(
                    deficit_inst_ehs + c.installed_hashrate_ehs,
                    "pillar1.hashprice",
                    "deficit_installed_ehs",
                )?;
            }
        }
        let obs_sub_share = checked_finite(
            sub_inst_ehs / total_installed_ehs,
            "pillar1.hashprice",
            "observed_sub_marginal_fleet_share",
        )?;
        let obs_deficit_share = checked_finite(
            deficit_inst_ehs / total_installed_ehs,
            "pillar1.hashprice",
            "observed_all_in_deficit_fleet_share",
        )?;
        let headroom = checked_finite(
            obs_eq_hp / min_marginal_cutoff,
            "pillar1.hashprice",
            "lowest_cutoff_headroom_ratio",
        )?;
        let obs_phi = match chain.estimated_active_hashrate_ehs {
            Some(h) => Some(checked_finite(
                h / eq_h,
                "pillar1.hashprice",
                "observed_active_to_equilibrium_phi",
            )?),
            None => None,
        };

        let warning_active =
            available_at_day_close && obs_sub_share >= policy.min_sub_marginal_fleet_share_warning;
        let retreat_stress_event =
            obs_phi.is_none_or(|phi| phi <= policy.hashrate_retreat_phi_threshold);

        let hc_eq_h = derive_equilibrium_hashrate_ehs(
            hc.difficulty_close.point_mean,
            daa.target_block_seconds,
        )
        .map_err(|err| EarlyWarningError::NonFiniteMetric {
            context: String::from("pillar1.hc_eq_hashrate"),
            detail: err.to_string(),
        })?;
        let hc_fee_per_block = if hc.blocks_mined.point_mean > 0.0 {
            checked_finite(
                hc.total_fee_btc.point_mean / hc.blocks_mined.point_mean,
                "pillar1.hashprice",
                "hindcast_fee_per_block_btc",
            )?
        } else {
            0.0
        };
        let hc_eq_gross_usd = checked_finite(
            expected_blocks_per_day
                * checked_finite(
                    block_subsidy_btc + hc_fee_per_block,
                    "pillar1.hashprice",
                    "hc_reward_per_block_btc",
                )?
                * hc.spot_btc_close_usd.point_mean,
            "pillar1.hashprice",
            "hc_eq_gross_usd",
        )?;
        let hc_eq_hp = checked_finite(
            checked_finite(
                hc_eq_gross_usd / hc_eq_h,
                "pillar1.hashprice",
                "hc_eq_hashprice_per_eh_day",
            )? / PH_PER_EH,
            "pillar1.hashprice",
            "hindcast_equilibrium_hashprice_usd_per_ph_day",
        )?;
        let mut hc_sub_inst_ehs = 0.0_f64;
        for c in &cohort_ladder {
            if hc_eq_hp < c.marginal_cutoff_usd_per_ph_day {
                hc_sub_inst_ehs = checked_finite(
                    hc_sub_inst_ehs + c.installed_hashrate_ehs,
                    "pillar1.hashprice",
                    "hc_sub_marginal_installed_ehs",
                )?;
            }
        }
        let hc_sub_share = checked_finite(
            hc_sub_inst_ehs / total_installed_ehs,
            "pillar1.hashprice",
            "hindcast_sub_marginal_fleet_share",
        )?;
        let hc_inactive_share = checked_finite(
            (1.0 - hc.active_hashrate_ehs.point_mean / total_installed_ehs).clamp(0.0, 1.0),
            "pillar1.hashprice",
            "hindcast_inactive_fleet_share",
        )?;

        if obs_eq_hp < min_hp {
            min_hp = obs_eq_hp;
            min_hp_date = String::from(date);
        }
        max_sub_share = max_sub_share.max(obs_sub_share);
        if warning_active {
            warning_days_count += 1;
        }
        if retreat_stress_event {
            retreat_event_days_count += 1;
        }
        warnings.push(warning_active);
        events.push(retreat_stress_event);
        hc_points.push((hc_eq_hp, obs_eq_hp));

        daily_records.push(DailyHashpriceCompressionRecord {
            date_utc: String::from(date),
            equilibrium_hashrate_ehs: eq_h,
            realized_fee_per_block_btc: normalize_zero(realized_fee_per_block_btc),
            observed_equilibrium_hashprice_usd_per_ph_day: obs_eq_hp,
            observed_realized_hashprice_usd_per_ph_day: obs_realized_hp,
            observed_sub_marginal_fleet_share: obs_sub_share,
            observed_all_in_deficit_fleet_share: obs_deficit_share,
            lowest_cutoff_headroom_ratio: headroom,
            observed_active_to_equilibrium_phi: obs_phi,
            available_at_day_close,
            warning_active,
            retreat_stress_event,
            hindcast_equilibrium_hashrate_ehs: normalize_zero(hc_eq_h),
            hindcast_fee_per_block_btc: normalize_zero(hc_fee_per_block),
            hindcast_equilibrium_hashprice_usd_per_ph_day: hc_eq_hp,
            hindcast_sub_marginal_fleet_share: hc_sub_share,
            hindcast_inactive_fleet_share: hc_inactive_share,
        });
    }

    let pairs: Vec<(bool, bool)> = warnings
        .iter()
        .copied()
        .zip(events.iter().copied())
        .collect();
    let coincident_classification = compute_binary_classification(
        &pairs,
        policy.binomial_confidence_alpha,
        policy.binomial_ci_abs_tol,
        policy.binomial_max_trials,
    )?;
    let forward_horizon_evaluation = compute_uncensored_forward_horizon(
        &warnings,
        &events,
        policy.hashprice_forward_horizon_days,
        policy.binomial_confidence_alpha,
        policy.binomial_ci_abs_tol,
        policy.binomial_max_trials,
    )?;
    let episode_onset_lead =
        compute_episode_onset_lead(&warnings, &events, policy.hashprice_forward_horizon_days)?;
    let hindcast_hashprice_comparison = build_daily_point_comparison(
        eval_dates,
        &hc_points,
        policy.newey_west_max_lag,
        policy.stationary_bootstrap,
        "pillar1.hindcast_hashprice",
    )?;

    Ok((
        HashpriceCompressionReport {
            cohort_ladder,
            daily_records,
            min_observed_equilibrium_hashprice_usd_per_ph_day: normalize_zero(min_hp),
            min_observed_hashprice_date_utc: min_hp_date,
            max_observed_sub_marginal_fleet_share: normalize_zero(max_sub_share),
            warning_days_count,
            retreat_event_days_count,
            late_after_day_close_count,
            coincident_classification,
            forward_horizon_evaluation,
            episode_onset_lead,
            hindcast_hashprice_comparison,
        },
        eq_hashrates,
    ))
}

struct Pillar2DailyAttackMetrics {
    phi: Option<f64>,
    throughput_dilation: Option<f64>,
    confirm_latency: Option<f64>,
    block_interval_dilation: Option<f64>,
    min_majority_attack_hashrate_ehs: f64,
    pre_retarget_equilibrium_attack_hashrate_ehs: f64,
    transient_attack_barrier_discount: f64,
    single_regime_expected_attack_hashes: f64,
}

fn compute_pillar2_daily_attack_metrics(
    eq_h: f64,
    obs_act: Option<f64>,
    blocks_mined: u32,
    expected_blocks_per_day: f64,
    attacker_margin_epsilon: f64,
    confirmation_depth_blocks: u32,
    target_block_seconds: f64,
) -> Result<Pillar2DailyAttackMetrics, EarlyWarningError> {
    let eq_h = checked_finite(eq_h, "pillar2.daily", "equilibrium_hashrate_ehs")?;
    let phi = match obs_act {
        Some(h) => Some(checked_finite(
            h / eq_h,
            "pillar2.daily",
            "active_to_equilibrium_phi",
        )?),
        None => None,
    };
    let (throughput_dilation, confirm_latency) = match phi {
        Some(p) if p > 0.0 => (
            Some(checked_finite(
                1.0 / p,
                "pillar2.daily",
                "throughput_dilation_factor",
            )?),
            Some(checked_finite(
                f64::from(confirmation_depth_blocks) * target_block_seconds / p,
                "pillar2.daily",
                "expected_confirmation_latency_seconds",
            )?),
        ),
        _ => (None, None),
    };
    let block_interval_dilation = if blocks_mined > 0 {
        Some(checked_finite(
            expected_blocks_per_day / f64::from(blocks_mined),
            "pillar2.daily",
            "realized_block_interval_dilation",
        )?)
    } else {
        None
    };
    let h_act_or_zero = obs_act.unwrap_or(0.0);
    let min_majority_attack_hashrate_ehs = checked_finite(
        (1.0 + attacker_margin_epsilon) * h_act_or_zero,
        "pillar2.daily",
        "min_majority_attack_hashrate_ehs",
    )?;
    let pre_retarget_equilibrium_attack_hashrate_ehs = checked_finite(
        (1.0 + attacker_margin_epsilon) * eq_h,
        "pillar2.daily",
        "pre_retarget_equilibrium_attack_hashrate_ehs",
    )?;
    let transient_attack_barrier_discount = checked_finite(
        phi.map_or(1.0, |p| (1.0 - p).max(0.0)),
        "pillar2.daily",
        "transient_attack_barrier_discount",
    )?;
    let single_regime_expected_attack_hashes = checked_finite(
        (1.0 + attacker_margin_epsilon)
            * f64::from(confirmation_depth_blocks)
            * eq_h
            * HASHES_PER_EH
            * target_block_seconds,
        "pillar2.daily",
        "single_regime_expected_attack_hashes",
    )?;
    Ok(Pillar2DailyAttackMetrics {
        phi,
        throughput_dilation,
        confirm_latency,
        block_interval_dilation,
        min_majority_attack_hashrate_ehs,
        pre_retarget_equilibrium_attack_hashrate_ehs,
        transient_attack_barrier_discount,
        single_regime_expected_attack_hashes,
    })
}

fn evaluate_pillar2(
    repo_root: &Path,
    verified_scenario: &VerifiedScenario,
    hindcast: &Regime2HindcastReport,
    policy: &EarlyWarningPolicy,
    chain_by_date: &BTreeMap<&str, &DailyChainStatRecord>,
    eq_hashrates: &[f64],
    ctx: &VerifiedEvalContext,
) -> Result<EpochDilationAndAttackWindowReport, EarlyWarningError> {
    let consensus_summary = replay_and_verify_manifest_consensus(
        repo_root,
        &policy.evaluation_manifest_rel_path,
        &policy.consensus_replay_policy,
    )
    .map_err(EarlyWarningError::Consensus)?;

    evaluate_pillar2_from_records(
        verified_scenario,
        hindcast,
        policy,
        chain_by_date,
        eq_hashrates,
        ctx,
        &consensus_summary.epochs,
    )
}

fn evaluate_pillar2_from_records(
    verified_scenario: &VerifiedScenario,
    hindcast: &Regime2HindcastReport,
    policy: &EarlyWarningPolicy,
    chain_by_date: &BTreeMap<&str, &DailyChainStatRecord>,
    eq_hashrates: &[f64],
    ctx: &VerifiedEvalContext,
    epochs: &[crate::consensus::ConsensusEpochRecord],
) -> Result<EpochDilationAndAttackWindowReport, EarlyWarningError> {
    let origin_cutoff_ms = ctx.origin_cutoff_ms;
    let evaluation_as_of_ms = ctx.evaluation_as_of_ms;
    let daa = &verified_scenario.config.engine1_daa;
    let nominal_epoch_seconds = checked_finite(
        f64::from(daa.epoch_blocks) * daa.target_block_seconds,
        "pillar2.summary",
        "nominal_epoch_seconds",
    )?;
    let expected_blocks_per_day = SECONDS_PER_DAY / daa.target_block_seconds;
    let cohorts = &verified_scenario.config.engine2_miners.cohorts;

    let mut daily_records = Vec::with_capacity(hindcast.daily.len());
    let mut daily_warnings = Vec::with_capacity(hindcast.daily.len());
    let mut daily_release_phi_warn: Vec<(i64, Option<f64>, bool)> =
        Vec::with_capacity(hindcast.daily.len());
    let mut max_discount = 0.0_f64;
    let mut max_discount_date = String::new();
    let mut late_after_day_close_count = 0_usize;

    for (idx, hc) in hindcast.daily.iter().enumerate() {
        let date = hc.date_utc.as_str();
        let day_end_ms = utc_day_end_ms(date, "pillar2.day_end")?;
        let chain =
            chain_by_date
                .get(date)
                .ok_or_else(|| EarlyWarningError::MissingObservation {
                    context: String::from("pillar2.table1"),
                    key: String::from(date),
                })?;
        let available_at_day_close = chain.released_at_ms <= day_end_ms;
        if !available_at_day_close {
            late_after_day_close_count += 1;
        }
        let eq_h = eq_hashrates.get(idx).copied().ok_or_else(|| {
            EarlyWarningError::MissingObservation {
                context: String::from("pillar2.eq_hashrate"),
                key: String::from(date),
            }
        })?;
        let obs_act = chain.estimated_active_hashrate_ehs.map(normalize_zero);
        let dm = compute_pillar2_daily_attack_metrics(
            eq_h,
            obs_act,
            chain.blocks_mined,
            expected_blocks_per_day,
            daa.attacker_margin_epsilon,
            daa.confirmation_depth_blocks,
            daa.target_block_seconds,
        )?;
        let phi = dm.phi;
        let throughput_dilation = dm.throughput_dilation;
        let confirm_latency = dm.confirm_latency;
        let block_interval_dilation = dm.block_interval_dilation;
        let min_att = dm.min_majority_attack_hashrate_ehs;
        let pre_ret_att = dm.pre_retarget_equilibrium_attack_hashrate_ehs;
        let discount = dm.transient_attack_barrier_discount;
        let single_regime_hashes = dm.single_regime_expected_attack_hashes;
        let hc_eq_h = derive_equilibrium_hashrate_ehs(
            hc.difficulty_close.point_mean,
            daa.target_block_seconds,
        )
        .map_err(|err| EarlyWarningError::NonFiniteMetric {
            context: String::from("pillar2.hc_eq_hashrate"),
            detail: err.to_string(),
        })?;
        let hc_phi = checked_finite(
            hc.active_hashrate_ehs.point_mean / hc_eq_h,
            "pillar2.daily",
            "hindcast_active_to_equilibrium_phi",
        )?;
        let hc_min_att = checked_finite(
            (1.0 + daa.attacker_margin_epsilon) * hc.active_hashrate_ehs.point_mean,
            "pillar2.daily",
            "hindcast_min_majority_attack_hashrate_ehs",
        )?;
        let mut solvent_installed_ehs = 0.0_f64;
        for (cfg, hc_c) in cohorts.iter().zip(hc.cohorts.iter()) {
            solvent_installed_ehs = checked_finite(
                solvent_installed_ehs
                    + (1.0 - hc_c.permanently_insolvent_fraction) * cfg.installed_hashrate_ehs,
                "pillar2.daily",
                "solvent_installed_ehs",
            )?;
        }
        let hc_idle_solvent = checked_finite(
            (solvent_installed_ehs - hc.active_hashrate_ehs.point_mean).max(0.0),
            "pillar2.daily",
            "hindcast_idle_solvent_hashrate_ehs",
        )?;
        let raw_warning_active =
            phi.is_none_or(|p| p <= policy.daily_phi_dilation_warning_threshold);
        let warning_active = available_at_day_close && raw_warning_active;

        if discount > max_discount || max_discount_date.is_empty() {
            max_discount = discount;
            max_discount_date = String::from(date);
        }
        daily_warnings.push(warning_active);
        daily_release_phi_warn.push((chain.released_at_ms, phi, raw_warning_active));
        daily_records.push(DailyDilationAttackRecord {
            date_utc: String::from(date),
            equilibrium_hashrate_ehs: eq_h,
            observed_active_hashrate_ehs: obs_act,
            active_to_equilibrium_phi: phi,
            throughput_dilation_factor: throughput_dilation,
            realized_block_interval_dilation: block_interval_dilation,
            expected_confirmation_latency_seconds: confirm_latency,
            min_majority_attack_hashrate_ehs: min_att,
            pre_retarget_equilibrium_attack_hashrate_ehs: pre_ret_att,
            transient_attack_barrier_discount: discount,
            single_regime_expected_attack_hashes: single_regime_hashes,
            hindcast_active_to_equilibrium_phi: hc_phi,
            hindcast_min_majority_attack_hashrate_ehs: hc_min_att,
            hindcast_idle_solvent_hashrate_ehs: hc_idle_solvent,
            available_at_day_close,
            dilation_warning_active: warning_active,
        });
    }

    let hc_epochs_by_ord: BTreeMap<u64, f64> = hindcast
        .completed_epochs
        .iter()
        .map(|ep| (ep.epoch_ordinal, ep.realized_epoch_seconds.point_mean))
        .collect();

    let mut completed_epoch_windows = Vec::new();
    let mut dilated_epochs_count = 0_usize;
    let mut downward_retarget_epochs_count = 0_usize;
    let mut dilation_cls_pairs = Vec::new();
    let mut downward_cls_pairs = Vec::new();
    let mut downward_close_dates = BTreeSet::new();
    let mut ep_duration_rank_pairs = Vec::new();

    for ep in epochs {
        if !ep.is_complete_epoch {
            continue;
        }
        let end_ms = parse_rfc3339_utc_ms(&ep.end_block_header_utc)?;
        let as_of_ms = parse_rfc3339_utc_ms(&ep.as_of_utc)?;
        if end_ms <= origin_cutoff_ms || end_ms > evaluation_as_of_ms {
            continue;
        }
        if as_of_ms > evaluation_as_of_ms {
            return Err(EarlyWarningError::CausalBoundaryViolation {
                detail: format!(
                    "completed epoch {} as_of_utc `{}` exceeds evaluation_as_of_utc `{}`",
                    ep.epoch_index, ep.as_of_utc, policy.evaluation_as_of_utc
                ),
            });
        }
        let prev_end_ms = parse_rfc3339_utc_ms(&ep.prev_epoch_end_header_utc)?;
        let first_s = parse_rfc3339_utc_seconds(&ep.start_block_header_utc)
            .map_err(EarlyWarningError::Consensus)?;
        let last_s = parse_rfc3339_utc_seconds(&ep.end_block_header_utc)
            .map_err(EarlyWarningError::Consensus)?;
        let parsed_nbits =
            parse_nbits_lower_hex8(&ep.nbits_hex).map_err(EarlyWarningError::Consensus)?;
        let next_nbits = calculate_next_work_required(
            parsed_nbits,
            first_s,
            last_s,
            &policy.consensus_replay_policy.pow_params,
        )
        .map_err(EarlyWarningError::Consensus)?;
        let next_difficulty = normalize_zero(
            difficulty_from_nbits(
                next_nbits,
                policy.consensus_replay_policy.pow_params.pow_limit_nbits,
            )
            .map_err(EarlyWarningError::Consensus)?,
        );
        let dilation_ratio = checked_finite(
            ep.realized_duration_seconds as f64 / nominal_epoch_seconds,
            "pillar2.epoch",
            "dilation_ratio",
        )?;
        let retarget_ratio = checked_finite(
            next_difficulty / ep.difficulty,
            "pillar2.epoch",
            "difficulty_retarget_ratio",
        )?;
        let is_downward_retarget = next_difficulty < ep.difficulty;
        let is_dilated_epoch_event = dilation_ratio >= policy.epoch_dilation_event_threshold;

        let mut eligible_days = 0_usize;
        let mut min_phi: Option<f64> = None;
        let mut earliest_warn_ms: Option<i64> = None;
        for &(rel_ms, phi_opt, warn) in &daily_release_phi_warn {
            if rel_ms > prev_end_ms && rel_ms < end_ms {
                eligible_days += 1;
                if let Some(p) = phi_opt {
                    min_phi = Some(min_phi.map_or(p, |cur| cur.min(p)));
                }
                if warn {
                    earliest_warn_ms = Some(earliest_warn_ms.map_or(rel_ms, |cur| cur.min(rel_ms)));
                }
            }
        }
        let preceded = earliest_warn_ms.is_some();
        let lead_seconds = earliest_warn_ms.map(|t| (end_ms - t) / MILLIS_PER_SECOND);
        let post_cutoff_ordinal = completed_epoch_windows.len() + 1;
        let hc_dur = hc_epochs_by_ord
            .get(&(post_cutoff_ordinal as u64))
            .copied()
            .map(normalize_zero);
        if let Some(hc_s) = hc_dur {
            ep_duration_rank_pairs.push((hc_s, ep.realized_duration_seconds as f64));
        }

        if is_dilated_epoch_event {
            dilated_epochs_count += 1;
        }
        if is_downward_retarget {
            downward_retarget_epochs_count += 1;
            if let Some(date_prefix) = ep.end_block_header_utc.get(..10) {
                downward_close_dates.insert(String::from(date_prefix));
            }
        }
        if eligible_days >= 1 {
            dilation_cls_pairs.push((preceded, is_dilated_epoch_event));
            downward_cls_pairs.push((preceded, is_downward_retarget));
        }

        completed_epoch_windows.push(EpochDilationWindowEvaluation {
            post_cutoff_ordinal,
            epoch_index: ep.epoch_index,
            start_height: ep.start_height,
            end_height: ep.end_height,
            end_block_header_utc: ep.end_block_header_utc.clone(),
            realized_duration_seconds: ep.realized_duration_seconds,
            dilation_ratio,
            difficulty: normalize_zero(ep.difficulty),
            next_difficulty,
            difficulty_retarget_ratio: retarget_ratio,
            is_downward_retarget,
            is_dilated_epoch_event,
            eligible_pre_close_eval_days: eligible_days,
            intra_epoch_min_phi: min_phi.map(normalize_zero),
            preceded_by_daily_dilation_warning: preceded,
            earliest_warning_lead_seconds: lead_seconds,
            hindcast_realized_epoch_seconds_mean: hc_dur,
        });
    }

    let epoch_dilation_warning_classification = compute_binary_classification(
        &dilation_cls_pairs,
        policy.binomial_confidence_alpha,
        policy.binomial_ci_abs_tol,
        policy.binomial_max_trials,
    )?;
    let downward_retarget_warning_classification = compute_binary_classification(
        &downward_cls_pairs,
        policy.binomial_confidence_alpha,
        policy.binomial_ci_abs_tol,
        policy.binomial_max_trials,
    )?;
    let downward_close_events: Vec<bool> = hindcast
        .daily
        .iter()
        .map(|d| downward_close_dates.contains(d.date_utc.as_str()))
        .collect();
    let daily_forward_retarget_evaluation = compute_uncensored_forward_horizon(
        &daily_warnings,
        &downward_close_events,
        policy.daily_dilation_forward_horizon_days,
        policy.binomial_confidence_alpha,
        policy.binomial_ci_abs_tol,
        policy.binomial_max_trials,
    )?;
    let hindcast_epoch_duration_spearman = if ep_duration_rank_pairs.is_empty() {
        None
    } else {
        spearman_rank_agreement(&ep_duration_rank_pairs)
            .map_err(EarlyWarningError::Rank)?
            .map(normalize_zero)
    };

    Ok(EpochDilationAndAttackWindowReport {
        nominal_epoch_seconds,
        daily_records,
        completed_epoch_windows,
        max_transient_attack_barrier_discount: normalize_zero(max_discount),
        max_transient_discount_date_utc: max_discount_date,
        dilated_epochs_count,
        downward_retarget_epochs_count,
        late_after_day_close_count,
        epoch_dilation_warning_classification,
        downward_retarget_warning_classification,
        daily_forward_retarget_evaluation,
        hindcast_epoch_duration_spearman,
    })
}

pub(crate) fn verify_etf_warmup_parity(
    cal_spot_by_date: &BTreeMap<&str, &BtcSpotAndAiIndexRecord>,
    eval_spot_by_date: &BTreeMap<&str, &BtcSpotAndAiIndexRecord>,
    start_day: i64,
    momentum_window_days: usize,
    origin_cutoff_ms: i64,
) -> Result<BTreeMap<i64, f64>, EarlyWarningError> {
    let mut price_by_day: BTreeMap<i64, f64> = BTreeMap::new();
    for offset in 1..=momentum_window_days {
        let offset_i64 = i64::try_from(offset).map_err(|_| EarlyWarningError::InvalidPolicy {
            detail: format!("momentum_window_days offset {offset} exceeds i64"),
        })?;
        let day_idx =
            start_day
                .checked_sub(offset_i64)
                .ok_or_else(|| EarlyWarningError::InvalidPolicy {
                    detail: String::from("warm-up day index underflowed i64"),
                })?;
        let date_str = format_utc_civil_day(day_idx);
        let cal_rec = cal_spot_by_date.get(date_str.as_str()).ok_or_else(|| {
            EarlyWarningError::WarmupParityMismatch {
                date_utc: date_str.clone(),
                detail: String::from("missing from calibration Table 2"),
            }
        })?;
        if cal_rec.released_at_ms > origin_cutoff_ms {
            return Err(EarlyWarningError::WarmupParityMismatch {
                date_utc: date_str.clone(),
                detail: format!(
                    "calibration warm-up released_at_ms ({}) > origin_cutoff_ms ({origin_cutoff_ms})",
                    cal_rec.released_at_ms
                ),
            });
        }
        let eval_rec = eval_spot_by_date.get(date_str.as_str()).ok_or_else(|| {
            EarlyWarningError::WarmupParityMismatch {
                date_utc: date_str.clone(),
                detail: String::from("missing from evaluation Table 2"),
            }
        })?;
        if cal_rec.btc_close_usd.to_bits() != eval_rec.btc_close_usd.to_bits() {
            return Err(EarlyWarningError::WarmupParityMismatch {
                date_utc: date_str,
                detail: format!(
                    "btc_close_usd mismatch: cal={} vs eval={}",
                    cal_rec.btc_close_usd, eval_rec.btc_close_usd
                ),
            });
        }
        price_by_day.insert(day_idx, eval_rec.btc_close_usd);
    }
    Ok(price_by_day)
}

fn evaluate_pillar3_etf<'a>(
    repo_root: &Path,
    verified_scenario: &VerifiedScenario,
    hindcast: &'a Regime2HindcastReport,
    policy: &EarlyWarningPolicy,
    eval_spot_by_date: &BTreeMap<&str, &BtcSpotAndAiIndexRecord>,
    flow_by_date: &BTreeMap<&'a str, &'a EtfAndCmeFlowRecord>,
    ctx: &VerifiedEvalContext,
) -> Result<EtfCascadeChannelEvaluation, EarlyWarningError> {
    let origin_cutoff_ms = ctx.origin_cutoff_ms;
    let start_date_utc = ctx.start_date_utc.as_str();
    let raw_window = verified_scenario
        .config
        .engine5_liquidity_cascade
        .etf_momentum_window_days;
    if !raw_window.is_finite() || raw_window <= 0.0 {
        return Err(EarlyWarningError::InvalidPolicy {
            detail: format!(
                "scenario etf_momentum_window_days={raw_window} must be finite and > 0"
            ),
        });
    }
    let momentum_window_days = libm::ceil(raw_window) as usize;
    validate_positive_i64_horizon("momentum_window_days", momentum_window_days)?;
    let window_i64 =
        i64::try_from(momentum_window_days).map_err(|_| EarlyWarningError::InvalidPolicy {
            detail: String::from("derived momentum_window_days exceeds i64"),
        })?;

    let dp = &policy.consensus_replay_policy.dataset_policy;
    let cal_spot = load_verified_btc_spot_and_ai_index_daily(
        repo_root,
        &verified_scenario.config.simulation.dataset_manifest_path,
        dp,
    )
    .map_err(EarlyWarningError::Dataset)?;
    let cal_spot_by_date: BTreeMap<&str, &BtcSpotAndAiIndexRecord> = cal_spot
        .daily_observations
        .iter()
        .map(|r| (r.date_utc.as_str(), r))
        .collect();

    let start_day =
        parse_utc_civil_day(start_date_utc).ok_or_else(|| EarlyWarningError::InvalidPolicy {
            detail: format!("invalid start_date_utc `{start_date_utc}`"),
        })?;
    let mut price_by_day = verify_etf_warmup_parity(
        &cal_spot_by_date,
        eval_spot_by_date,
        start_day,
        momentum_window_days,
        origin_cutoff_ms,
    )?;

    for hc in &hindcast.daily {
        let date = hc.date_utc.as_str();
        let spot =
            eval_spot_by_date
                .get(date)
                .ok_or_else(|| EarlyWarningError::MissingObservation {
                    context: String::from("pillar3.etf.table2"),
                    key: String::from(date),
                })?;
        let day_idx =
            parse_utc_civil_day(date).ok_or_else(|| EarlyWarningError::InvalidPolicy {
                detail: format!("invalid UTC date `{date}`"),
            })?;
        price_by_day.insert(day_idx, spot.btc_close_usd);
    }

    let eval_daily_inputs: Vec<(&str, f64, [f64; 3])> = hindcast
        .daily
        .iter()
        .map(|hc| {
            (
                hc.date_utc.as_str(),
                hc.etf_redemption_btc.point_mean,
                hc.etf_redemption_btc.quantiles,
            )
        })
        .collect();
    evaluate_etf_cascade_from_records(
        momentum_window_days,
        window_i64,
        &price_by_day,
        &eval_daily_inputs,
        eval_spot_by_date,
        flow_by_date,
        policy,
    )
}

#[allow(clippy::too_many_arguments)]
fn evaluate_etf_cascade_from_records(
    momentum_window_days: usize,
    window_i64: i64,
    price_by_day: &BTreeMap<i64, f64>,
    eval_daily_inputs: &[(&str, f64, [f64; 3])],
    eval_spot_by_date: &BTreeMap<&str, &BtcSpotAndAiIndexRecord>,
    flow_by_date: &BTreeMap<&str, &EtfAndCmeFlowRecord>,
    policy: &EarlyWarningPolicy,
) -> Result<EtfCascadeChannelEvaluation, EarlyWarningError> {
    let mut daily_records = Vec::with_capacity(eval_daily_inputs.len());
    let mut open_nyse_sessions = 0_usize;
    let mut closed_nyse_days = 0_usize;
    let mut late_after_day_close_count = 0_usize;
    let mut net_outflow_pairs = Vec::new();
    let mut acute_outflow_pairs = Vec::new();
    let mut session_warnings = Vec::new();
    let mut session_acute_events = Vec::new();
    let mut session_slots: Vec<(&str, bool, Option<ForecastPair>)> =
        Vec::with_capacity(eval_daily_inputs.len());

    for &(date, hc_redemption_mean, hc_redemption_quantiles) in eval_daily_inputs {
        let day_end_ms = utc_day_end_ms(date, "pillar3.etf.day_end")?;
        let spot =
            eval_spot_by_date
                .get(date)
                .ok_or_else(|| EarlyWarningError::MissingObservation {
                    context: String::from("pillar3.etf.table2"),
                    key: String::from(date),
                })?;
        let flow = flow_by_date
            .get(date)
            .ok_or_else(|| EarlyWarningError::MissingObservation {
                context: String::from("pillar3.etf.table5"),
                key: String::from(date),
            })?;
        let spot_available = spot.released_at_ms <= day_end_ms;
        let available_at_day_close = spot_available && flow.released_at_ms <= day_end_ms;
        if !available_at_day_close {
            late_after_day_close_count += 1;
        }
        let day_idx =
            parse_utc_civil_day(date).ok_or_else(|| EarlyWarningError::InvalidPolicy {
                detail: format!("invalid UTC date `{date}`"),
            })?;
        let p_today = price_by_day.get(&day_idx).copied().ok_or_else(|| {
            EarlyWarningError::MissingObservation {
                context: String::from("pillar3.etf.spot"),
                key: String::from(date),
            }
        })?;
        let lag_idx =
            day_idx
                .checked_sub(window_i64)
                .ok_or_else(|| EarlyWarningError::InvalidPolicy {
                    detail: format!("pillar3.etf lag day index underflowed for `{date}`"),
                })?;
        let p_lag = price_by_day.get(&lag_idx).copied().ok_or_else(|| {
            EarlyWarningError::MissingObservation {
                context: String::from("pillar3.etf.lag_spot"),
                key: format_utc_civil_day(lag_idx),
            }
        })?;
        let trailing_ret = checked_finite(
            libm::log(p_today / p_lag),
            "pillar3.etf",
            "trailing_btc_log_return",
        )?;
        let neg_mom = normalize_zero((-trailing_ret).max(0.0));
        let warn_active =
            available_at_day_close && neg_mom >= policy.etf_negative_momentum_warning_threshold;
        let zero_hazard = available_at_day_close && neg_mom > 0.0;

        let (net_outflow_event, acute_outflow_event, forecast_pair) = if flow.nyse_market_open {
            let etf_flow =
                flow.etf_net_flow_btc
                    .ok_or_else(|| EarlyWarningError::MissingObservation {
                        context: String::from("pillar3.etf.open_session"),
                        key: String::from(date),
                    })?;
            open_nyse_sessions += 1;
            let net_out = etf_flow < 0.0;
            let acute_out = (-etf_flow) >= policy.etf_acute_outflow_event_btc;
            net_outflow_pairs.push((warn_active, net_out));
            acute_outflow_pairs.push((warn_active, acute_out));
            session_warnings.push(warn_active);
            session_acute_events.push(acute_out);
            let observed_redemption = normalize_zero((-etf_flow).max(0.0));
            (
                Some(net_out),
                Some(acute_out),
                Some(ForecastPair {
                    observed: observed_redemption,
                    point: normalize_zero(hc_redemption_mean),
                    quantiles: hc_redemption_quantiles.map(normalize_zero),
                }),
            )
        } else {
            closed_nyse_days += 1;
            (None, None, None)
        };
        session_slots.push((date, flow.nyse_market_open, forecast_pair));

        daily_records.push(DailyEtfCascadeRecord {
            date_utc: String::from(date),
            nyse_market_open: flow.nyse_market_open,
            trailing_btc_log_return: trailing_ret,
            negative_momentum_signal: neg_mom,
            available_at_day_close,
            momentum_warning_active: warn_active,
            zero_threshold_hazard_active: zero_hazard,
            etf_net_flow_btc: flow.etf_net_flow_btc.map(normalize_zero),
            net_outflow_event,
            acute_outflow_event,
            hindcast_etf_redemption_btc_mean: normalize_zero(hc_redemption_mean),
        });
    }

    let coincident_net_outflow_classification = compute_binary_classification(
        &net_outflow_pairs,
        policy.binomial_confidence_alpha,
        policy.binomial_ci_abs_tol,
        policy.binomial_max_trials,
    )?;
    let coincident_acute_outflow_classification = compute_binary_classification(
        &acute_outflow_pairs,
        policy.binomial_confidence_alpha,
        policy.binomial_ci_abs_tol,
        policy.binomial_max_trials,
    )?;
    let forward_session_acute_outflow_evaluation = compute_uncensored_forward_horizon(
        &session_warnings,
        &session_acute_events,
        policy.etf_forward_horizon_sessions,
        policy.binomial_confidence_alpha,
        policy.binomial_ci_abs_tol,
        policy.binomial_max_trials,
    )?;
    let acute_outflow_onset_lead = compute_episode_onset_lead(
        &session_warnings,
        &session_acute_events,
        policy.etf_forward_horizon_sessions,
    )?;
    let hindcast_etf_redemption_comparison = build_session_quantile_comparison(
        &session_slots,
        policy.newey_west_max_lag,
        policy.stationary_bootstrap,
        "pillar3.etf.hindcast_redemption",
    )?;

    Ok(EtfCascadeChannelEvaluation {
        momentum_window_days,
        warmup_days_verified: momentum_window_days,
        open_nyse_sessions,
        closed_nyse_days,
        late_after_day_close_count,
        daily_records,
        coincident_net_outflow_classification,
        coincident_acute_outflow_classification,
        forward_session_acute_outflow_evaluation,
        acute_outflow_onset_lead,
        hindcast_etf_redemption_comparison,
    })
}

#[allow(clippy::too_many_arguments)]
pub(crate) fn evaluate_cme_basis_from_records(
    basis_hurdle: f64,
    eval_dates_and_hc_basis: &[(&str, f64, [f64; 3])],
    cal_flows: &[EtfAndCmeFlowRecord],
    eval_flows: &[EtfAndCmeFlowRecord],
    cftc_releases: &[CftcCotReportRelease],
    policy: &EarlyWarningPolicy,
    origin_cutoff_ms: i64,
    evaluation_as_of_ms: i64,
    start_date_utc: &str,
    end_date_utc: &str,
) -> Result<CmeBasisChannelEvaluation, EarlyWarningError> {
    let basis_hurdle = checked_finite(basis_hurdle, "pillar3.cme", "basis_hurdle_annual_pct")?;
    let flow_by_date: BTreeMap<&str, &EtfAndCmeFlowRecord> = eval_flows
        .iter()
        .map(|r| (r.date_utc.as_str(), r))
        .collect();

    // Build chronologically merged observed CME session list: pre-cutoff from calibration
    // Table 5 (released <= origin_cutoff_ms) and post-cutoff from evaluation Table 5
    // (released <= evaluation_as_of_ms).
    let mut observed_cme_all: BTreeMap<&str, (i64, f64)> = BTreeMap::new();
    for r in cal_flows {
        if r.cme_observation_status == CmeObservationStatus::Observed
            && r.released_at_ms <= origin_cutoff_ms
            && r.date_utc.as_str() < start_date_utc
            && let Some(b) = r.cme_annualized_basis_pct
        {
            observed_cme_all.insert(
                r.date_utc.as_str(),
                (
                    r.released_at_ms,
                    checked_finite(b, "pillar3.cme", "cal_cme_annualized_basis_pct")?,
                ),
            );
        }
    }
    for r in eval_flows {
        if r.cme_observation_status == CmeObservationStatus::Observed
            && r.released_at_ms <= evaluation_as_of_ms
            && r.date_utc.as_str() >= start_date_utc
            && r.date_utc.as_str() <= end_date_utc
            && let Some(b) = r.cme_annualized_basis_pct
        {
            observed_cme_all.insert(
                r.date_utc.as_str(),
                (
                    r.released_at_ms,
                    checked_finite(b, "pillar3.cme", "eval_cme_annualized_basis_pct")?,
                ),
            );
        }
    }

    let mut observed_cme_sessions = 0_usize;
    let mut unarchived_expiry_roll_sessions = 0_usize;
    let mut closed_cme_days = 0_usize;
    let mut late_after_day_close_count = 0_usize;
    let mut daily_records = Vec::with_capacity(eval_dates_and_hc_basis.len());
    let mut session_slots: Vec<(&str, bool, Option<ForecastPair>)> =
        Vec::with_capacity(eval_dates_and_hc_basis.len());

    for &(date, hc_mean, hc_quantiles) in eval_dates_and_hc_basis {
        let day_end_ms = utc_day_end_ms(date, "pillar3.cme.day_end")?;
        let flow = flow_by_date
            .get(date)
            .ok_or_else(|| EarlyWarningError::MissingObservation {
                context: String::from("pillar3.cme.table5"),
                key: String::from(date),
            })?;
        let available_at_day_close = flow.released_at_ms <= day_end_ms;
        if !available_at_day_close {
            late_after_day_close_count += 1;
        }
        let (breach, shortfall, pair) = match flow.cme_observation_status {
            CmeObservationStatus::Observed => {
                let b = flow.cme_annualized_basis_pct.ok_or_else(|| {
                    EarlyWarningError::MissingObservation {
                        context: String::from("pillar3.cme.observed"),
                        key: String::from(date),
                    }
                })?;
                observed_cme_sessions += 1;
                (
                    Some(b < basis_hurdle),
                    Some(checked_finite(
                        (basis_hurdle - b).max(0.0),
                        "pillar3.cme",
                        "hurdle_shortfall_annual_pct",
                    )?),
                    Some(ForecastPair {
                        observed: normalize_zero(b),
                        point: normalize_zero(hc_mean),
                        quantiles: hc_quantiles.map(normalize_zero),
                    }),
                )
            }
            CmeObservationStatus::UnarchivedExpiryRoll => {
                unarchived_expiry_roll_sessions += 1;
                (None, None, None)
            }
            CmeObservationStatus::NoSettlementSession => {
                closed_cme_days += 1;
                (None, None, None)
            }
        };
        let hurdle_breach_active_at_day_close = if available_at_day_close { breach } else { None };
        session_slots.push((date, flow.cme_market_open, pair));
        daily_records.push(DailyCmeBasisRecord {
            date_utc: String::from(date),
            observation_status: flow.cme_observation_status,
            cme_annualized_basis_pct: flow.cme_annualized_basis_pct.map(normalize_zero),
            hurdle_breach_active: breach,
            available_at_day_close,
            hurdle_breach_active_at_day_close,
            hurdle_shortfall_annual_pct: shortfall,
            hindcast_basis_annual_pct_mean: normalize_zero(hc_mean),
        });
    }

    let mut cftc_intervals = Vec::new();
    let mut pre_pairs = Vec::new();
    let mut in_contraction_pairs = Vec::new();
    let mut in_acute_pairs = Vec::new();
    let mut shortfall_unwind_pairs = Vec::new();
    let mut excluded_unobserved_pre_intervals = 0_usize;
    let mut excluded_unobserved_nowcast_intervals = 0_usize;

    for cftc in cftc_releases {
        let (Some(prev_date), Some(delta_btc)) = (
            cftc.previous_report_date_utc.as_deref(),
            cftc.report_change_btc,
        ) else {
            continue;
        };
        if cftc.report_date_utc.as_str() < start_date_utc
            || cftc.report_date_utc.as_str() > end_date_utc
            || cftc.released_at_ms > evaluation_as_of_ms
        {
            continue;
        }
        let oi_unwind_btc =
            checked_finite((-delta_btc).max(0.0), "pillar3.cme.cftc", "oi_unwind_btc")?;
        let net_contraction = delta_btc < 0.0;
        let acute_unwind = oi_unwind_btc >= policy.cme_acute_oi_unwind_btc;

        let prev_day_end_ms = utc_day_start_ms(prev_date, "cftc.prev_date")?
            .checked_add(MILLIS_PER_DAY)
            .ok_or_else(|| EarlyWarningError::InvalidPolicy {
                detail: format!("CFTC prev_date `{prev_date}` overflows day boundary"),
            })?;
        let pre_sessions: Vec<f64> = observed_cme_all
            .range(..=prev_date)
            .rev()
            .filter(|&(_, &(rel_ms, _))| rel_ms < prev_day_end_ms)
            .take(policy.cme_pre_interval_lookback_sessions)
            .map(|(_, &(_, basis))| basis)
            .collect();
        let pre_breach = if pre_sessions.is_empty() {
            excluded_unobserved_pre_intervals += 1;
            None
        } else {
            let warn = pre_sessions.iter().any(|&b| b < basis_hurdle);
            pre_pairs.push((warn, net_contraction));
            Some(warn)
        };

        let mut in_count = 0_usize;
        let mut in_any_breach = false;
        let mut in_min_basis: Option<f64> = None;
        let mut in_max_shortfall: Option<f64> = None;
        for (&date_key, &(rel_ms, basis)) in
            observed_cme_all.range(..=cftc.report_date_utc.as_str())
        {
            if date_key <= prev_date || rel_ms >= cftc.released_at_ms {
                continue;
            }
            in_count += 1;
            if basis < basis_hurdle {
                in_any_breach = true;
            }
            in_min_basis = Some(in_min_basis.map_or(basis, |cur| cur.min(basis)));
            let shortfall = checked_finite(
                (basis_hurdle - basis).max(0.0),
                "pillar3.cme.cftc",
                "in_interval_shortfall",
            )?;
            in_max_shortfall = Some(in_max_shortfall.map_or(shortfall, |cur| cur.max(shortfall)));
        }

        let in_breach = if in_count == 0 {
            excluded_unobserved_nowcast_intervals += 1;
            None
        } else {
            in_contraction_pairs.push((in_any_breach, net_contraction));
            in_acute_pairs.push((in_any_breach, acute_unwind));
            Some(in_any_breach)
        };
        if let Some(sf) = in_max_shortfall {
            shortfall_unwind_pairs.push((sf, oi_unwind_btc));
        }

        cftc_intervals.push(CftcBasisUnwindIntervalEvaluation {
            previous_report_date_utc: String::from(prev_date),
            report_date_utc: cftc.report_date_utc.clone(),
            released_at_ms: cftc.released_at_ms,
            report_change_btc: checked_finite(delta_btc, "pillar3.cme.cftc", "report_change_btc")?,
            oi_unwind_btc,
            net_oi_contraction: net_contraction,
            acute_oi_unwind: acute_unwind,
            pre_interval_observed_sessions: pre_sessions.len(),
            eligible_pre_interval_cme_sessions: pre_sessions.len(),
            pre_interval_hurdle_breach: pre_breach,
            in_interval_observed_sessions: in_count,
            eligible_in_interval_pre_release_cme_sessions: in_count,
            in_interval_pre_release_hurdle_breach: in_breach,
            in_interval_min_basis_pct: in_min_basis.map(normalize_zero),
            in_interval_max_hurdle_shortfall_pct: in_max_shortfall.map(normalize_zero),
        });
    }

    let pre_interval_contraction_classification = compute_binary_classification(
        &pre_pairs,
        policy.binomial_confidence_alpha,
        policy.binomial_ci_abs_tol,
        policy.binomial_max_trials,
    )?;
    let in_interval_nowcast_contraction_classification = compute_binary_classification(
        &in_contraction_pairs,
        policy.binomial_confidence_alpha,
        policy.binomial_ci_abs_tol,
        policy.binomial_max_trials,
    )?;
    let in_interval_acute_unwind_classification = compute_binary_classification(
        &in_acute_pairs,
        policy.binomial_confidence_alpha,
        policy.binomial_ci_abs_tol,
        policy.binomial_max_trials,
    )?;
    let shortfall_vs_unwind_spearman = if shortfall_unwind_pairs.is_empty() {
        None
    } else {
        spearman_rank_agreement(&shortfall_unwind_pairs)
            .map_err(EarlyWarningError::Rank)?
            .map(normalize_zero)
    };
    let hindcast_basis_comparison = build_session_quantile_comparison(
        &session_slots,
        policy.newey_west_max_lag,
        policy.stationary_bootstrap,
        "pillar3.cme.hindcast_basis",
    )?;

    Ok(CmeBasisChannelEvaluation {
        basis_hurdle_annual_pct: basis_hurdle,
        daily_unwind_disclosure_available: false,
        observed_cme_sessions,
        unarchived_expiry_roll_sessions,
        closed_cme_days,
        late_after_day_close_count,
        excluded_unobserved_pre_intervals,
        excluded_unobserved_nowcast_intervals,
        daily_records,
        cftc_intervals,
        pre_interval_contraction_classification,
        in_interval_nowcast_contraction_classification,
        in_interval_acute_unwind_classification,
        shortfall_vs_unwind_spearman,
        hindcast_basis_comparison,
    })
}

fn evaluate_pillar3_cme<'a>(
    repo_root: &Path,
    verified_scenario: &VerifiedScenario,
    hindcast: &'a Regime2HindcastReport,
    policy: &EarlyWarningPolicy,
    eval_flows: &'a [EtfAndCmeFlowRecord],
    _flow_by_date: &BTreeMap<&'a str, &'a EtfAndCmeFlowRecord>,
    ctx: &VerifiedEvalContext,
) -> Result<CmeBasisChannelEvaluation, EarlyWarningError> {
    let dp = &policy.consensus_replay_policy.dataset_policy;
    let cftc_releases: Vec<CftcCotReportRelease> =
        load_verified_cftc_cot_releases(repo_root, &policy.cftc_cot_manifest_rel_path, dp)
            .map_err(EarlyWarningError::Dataset)?;
    verify_table5_cftc_settlement_join(eval_flows, &cftc_releases)
        .map_err(EarlyWarningError::Dataset)?;

    let cal_flows = load_verified_etf_and_cme_flows(
        repo_root,
        &verified_scenario.config.simulation.dataset_manifest_path,
        dp,
    )
    .map_err(EarlyWarningError::Dataset)?;

    let eval_dates_and_hc_basis: Vec<(&str, f64, [f64; 3])> = hindcast
        .daily
        .iter()
        .map(|hc| {
            (
                hc.date_utc.as_str(),
                hc.futures_basis_annual_pct.point_mean,
                hc.futures_basis_annual_pct.quantiles,
            )
        })
        .collect();

    evaluate_cme_basis_from_records(
        verified_scenario
            .config
            .engine5_liquidity_cascade
            .basis_hurdle_annual_pct,
        &eval_dates_and_hc_basis,
        &cal_flows,
        eval_flows,
        &cftc_releases,
        policy,
        ctx.origin_cutoff_ms,
        ctx.evaluation_as_of_ms,
        ctx.start_date_utc.as_str(),
        ctx.end_date_utc.as_str(),
    )
}

fn treasury_pre_window_bounds(
    w_start_day: i64,
    lookback_days: usize,
) -> Result<(i64, i64), EarlyWarningError> {
    let lookback_i64 =
        i64::try_from(lookback_days).map_err(|_| EarlyWarningError::InvalidPolicy {
            detail: format!(
                "treasury_sale_pre_window_lookback_days={lookback_days} exceeds signed i64 range"
            ),
        })?;
    let lower_day = w_start_day.saturating_sub(lookback_i64);
    Ok((lower_day, w_start_day))
}

#[allow(clippy::too_many_arguments)]
pub(crate) fn evaluate_treasury_entity_from_records(
    entity_id: &str,
    issuer_cik: String,
    covenant_mnav_threshold: f64,
    liquidation_ltv_threshold: f64,
    secured_ltv_liquidation_threshold: f64,
    eval_dates_and_hc_mnav: &[(&str, f64, [f64; 3])],
    table6_daily_mnav: &[CorporateTreasuryDailyMnavRecord],
    ent_events: &[&TreasuryIndexEvent],
    sale_disclosures: &[TreasurySaleDisclosure],
    hc_sale_by_key: &BTreeMap<(&str, &str, &str), f64>,
    policy: &EarlyWarningPolicy,
    origin_cutoff_ms: i64,
    evaluation_as_of_ms: i64,
    start_date_utc: &str,
    end_date_utc: &str,
) -> Result<CorporateTreasuryEntityEvaluation, EarlyWarningError> {
    let mnav_by_date: BTreeMap<&str, &CorporateTreasuryDailyMnavRecord> = table6_daily_mnav
        .iter()
        .filter(|rec| rec.key.entity_id == entity_id)
        .map(|rec| (rec.key.date_utc.as_str(), rec))
        .collect();

    let mut daily_records = Vec::with_capacity(eval_dates_and_hc_mnav.len());
    let mut session_slots: Vec<(&str, bool, Option<ForecastPair>)> =
        Vec::with_capacity(eval_dates_and_hc_mnav.len());
    let mut open_equity_sessions = 0_usize;
    let mut closed_equity_days = 0_usize;
    let mut observed_gross_mnav_open_sessions = 0_usize;
    let mut missing_open_session_gross_mnav_count = 0_usize;
    let mut late_after_day_close_count = 0_usize;
    let mut daily_sale_disclosures_present_count = 0_usize;
    let mut min_mnav: Option<f64> = None;
    let mut min_mnav_date: Option<String> = None;
    let mut max_ltv: Option<f64> = None;
    let mut max_ltv_date: Option<String> = None;
    let mut rec_by_day_idx: BTreeMap<i64, (&CorporateTreasuryDailyMnavRecord, &str)> =
        BTreeMap::new();

    for &(date, hc_mnav_mean, hc_mnav_quantiles) in eval_dates_and_hc_mnav {
        let day_end_ms = utc_day_end_ms(date, "pillar3.treasury.day_end")?;
        let rec = mnav_by_date.get(date).copied().ok_or_else(|| {
            EarlyWarningError::MissingObservation {
                context: String::from("pillar3.treasury.table6"),
                key: format!("{entity_id}:{date}"),
            }
        })?;
        let available_at_day_close = rec.released_at_ms <= day_end_ms;
        if !available_at_day_close {
            late_after_day_close_count += 1;
        }
        if let Some(day_idx) = parse_utc_civil_day(date) {
            rec_by_day_idx.insert(day_idx, (rec, date));
        }
        if rec.disclosed_btc_sales_btc_per_day.is_some() {
            daily_sale_disclosures_present_count += 1;
        }
        let covenant_breach = rec.gross_mnav_multiple.map(|m| m < covenant_mnav_threshold);
        let covenant_mnav_breach_at_day_close = if available_at_day_close {
            covenant_breach
        } else {
            None
        };
        let parity_warn = rec
            .gross_mnav_multiple
            .map(|m| m < policy.mnav_parity_warning_threshold);
        let ltv_breach = rec.net_ltv_ratio.map(|l| l > liquidation_ltv_threshold);
        let conjunctive = match (rec.gross_mnav_multiple, rec.net_ltv_ratio) {
            (Some(m), Some(l)) => {
                Some(m < covenant_mnav_threshold && l > liquidation_ltv_threshold)
            }
            _ => None,
        };

        let pair = if rec.equity_market_open {
            open_equity_sessions += 1;
            if let Some(m) = rec.gross_mnav_multiple {
                observed_gross_mnav_open_sessions += 1;
                if min_mnav.is_none_or(|cur| m < cur) {
                    min_mnav = Some(checked_finite(
                        m,
                        "pillar3.treasury",
                        "min_observed_gross_mnav",
                    )?);
                    min_mnav_date = Some(String::from(date));
                }
                Some(ForecastPair {
                    observed: normalize_zero(m),
                    point: normalize_zero(hc_mnav_mean),
                    quantiles: hc_mnav_quantiles.map(normalize_zero),
                })
            } else {
                missing_open_session_gross_mnav_count += 1;
                None
            }
        } else {
            closed_equity_days += 1;
            None
        };
        if let Some(l) = rec.net_ltv_ratio
            && max_ltv.is_none_or(|cur| l > cur)
        {
            max_ltv = Some(checked_finite(
                l,
                "pillar3.treasury",
                "max_observed_net_ltv",
            )?);
            max_ltv_date = Some(String::from(date));
        }
        session_slots.push((date, rec.equity_market_open, pair));

        let mut known_events = 0_usize;
        let mut pending_deletion = false;
        let mut effective_deletion = false;
        let mut max_outflow: Option<f64> = None;
        for &ev in ent_events {
            if ev.released_at_ms > rec.released_at_ms {
                continue;
            }
            known_events += 1;
            if let Some(out) = ev.assumed_passive_outflow_usd {
                let norm = checked_finite(
                    out,
                    "pillar3.treasury",
                    "max_known_assumed_passive_outflow_usd",
                )?;
                max_outflow = Some(max_outflow.map_or(norm, |cur| cur.max(norm)));
            }
            if policy
                .approved_index_deletion_event_types
                .contains(&ev.event_type)
                && let Some(eff_ms) = ev.effective_ms
            {
                if rec.released_at_ms >= ev.announcement_ms && rec.released_at_ms < eff_ms {
                    pending_deletion = true;
                } else if rec.released_at_ms >= eff_ms {
                    effective_deletion = true;
                }
            }
        }

        daily_records.push(DailyTreasuryCascadeRecord {
            date_utc: String::from(date),
            equity_market_open: rec.equity_market_open,
            gross_mnav_multiple: rec.gross_mnav_multiple.map(normalize_zero),
            net_ltv_ratio: rec.net_ltv_ratio.map(normalize_zero),
            covenant_mnav_breach: covenant_breach,
            available_at_day_close,
            covenant_mnav_breach_at_day_close,
            parity_mnav_warning: parity_warn,
            net_ltv_liquidation_breach: ltv_breach,
            conjunctive_engine5_mnav_and_ltv_breach: conjunctive,
            known_index_events_count: known_events,
            pending_approved_deletion: pending_deletion,
            effective_approved_deletion: effective_deletion,
            max_known_assumed_passive_outflow_usd: max_outflow,
            hindcast_gross_mnav_mean: normalize_zero(hc_mnav_mean),
        });
    }

    // Also include pre-cutoff Table 6 rows strictly released before sale window start
    // so early evaluation windows have causal lookbacks.
    for rec in table6_daily_mnav {
        if rec.key.entity_id == entity_id
            && rec.key.date_utc.as_str() < start_date_utc
            && rec.released_at_ms <= origin_cutoff_ms
            && let Some(day_idx) = parse_utc_civil_day(&rec.key.date_utc)
        {
            rec_by_day_idx.insert(day_idx, (rec, rec.key.date_utc.as_str()));
        }
    }

    let mut sale_windows = Vec::new();
    let mut total_btc_sold = 0.0_f64;
    let mut cov_warn_count = 0_usize;
    let mut cov_warn_btc = 0.0_f64;
    let mut par_warn_count = 0_usize;
    let mut par_warn_btc = 0.0_f64;
    let mut conj_warn_count = 0_usize;

    for sale in sale_disclosures {
        if sale.observation.key.issuer_cik != issuer_cik {
            continue;
        }
        if sale.observation.released_at_ms <= origin_cutoff_ms
            || sale.observation.released_at_ms > evaluation_as_of_ms
        {
            continue;
        }
        let ws = sale.observation.key.start_date_utc.as_str();
        let we = sale.observation.key.end_date_utc.as_str();
        if ws < start_date_utc || we > end_date_utc {
            continue;
        }
        let disclosed_btc = checked_finite(
            sale.observation
                .value
                .ok_or_else(|| EarlyWarningError::MissingObservation {
                    context: String::from("pillar3.treasury.sale_window"),
                    key: sale.accession_number.clone(),
                })?,
            "pillar3.treasury",
            "disclosed_btc_sold",
        )?;
        let w_start_day =
            parse_utc_civil_day(ws).ok_or_else(|| EarlyWarningError::InvalidPolicy {
                detail: format!("invalid sale window start_date_utc `{ws}`"),
            })?;
        let w_start_ms = utc_day_start_ms(ws, "treasury_sale.start_date_utc")?;
        let (lower_day, upper_day) =
            treasury_pre_window_bounds(w_start_day, policy.treasury_sale_pre_window_lookback_days)?;

        let mut eligible_sessions = 0_usize;
        let mut pre_min_mnav: Option<f64> = None;
        let mut pre_max_ltv: Option<f64> = None;
        let mut cov_lead: Option<u32> = None;
        let mut par_warn = false;
        let mut conj_warn = false;

        for (&d_idx, &(rec, _)) in rec_by_day_idx.range(lower_day..upper_day) {
            if rec.released_at_ms >= w_start_ms {
                continue;
            }
            if let Some(l) = rec.net_ltv_ratio {
                pre_max_ltv = Some(pre_max_ltv.map_or(l, |cur| cur.max(l)));
            }
            if let Some(m) = rec.gross_mnav_multiple {
                eligible_sessions += 1;
                pre_min_mnav = Some(pre_min_mnav.map_or(m, |cur| cur.min(m)));
                if m < covenant_mnav_threshold {
                    let lead = u32::try_from(w_start_day - d_idx).unwrap_or(u32::MAX);
                    cov_lead = Some(cov_lead.map_or(lead, |cur| cur.max(lead)));
                }
                if m < policy.mnav_parity_warning_threshold {
                    par_warn = true;
                }
                if let Some(l) = rec.net_ltv_ratio
                    && m < covenant_mnav_threshold
                    && l > liquidation_ltv_threshold
                {
                    conj_warn = true;
                }
            }
        }

        let cov_warn = cov_lead.is_some();
        total_btc_sold = checked_finite(
            total_btc_sold + disclosed_btc,
            "pillar3.treasury",
            "total_disclosed_btc_sold",
        )?;
        if cov_warn {
            cov_warn_count += 1;
            cov_warn_btc = checked_finite(
                cov_warn_btc + disclosed_btc,
                "pillar3.treasury",
                "covenant_warned_btc_sold",
            )?;
        }
        if par_warn {
            par_warn_count += 1;
            par_warn_btc = checked_finite(
                par_warn_btc + disclosed_btc,
                "pillar3.treasury",
                "parity_warned_btc_sold",
            )?;
        }
        if conj_warn {
            conj_warn_count += 1;
        }

        let hc_mean = hc_sale_by_key.get(&(entity_id, ws, we)).copied();
        sale_windows.push(TreasurySaleWindowEarlyWarning {
            accession_number: sale.accession_number.clone(),
            start_date_utc: String::from(ws),
            end_date_utc: String::from(we),
            filing_released_at_ms: sale.observation.released_at_ms,
            disclosed_btc_sold: disclosed_btc,
            eligible_pre_window_open_sessions: eligible_sessions,
            pre_window_min_gross_mnav: pre_min_mnav.map(normalize_zero),
            pre_window_max_net_ltv: pre_max_ltv.map(normalize_zero),
            preceded_by_covenant_mnav_breach: cov_warn,
            covenant_breach_earliest_lead_days: cov_lead,
            preceded_by_parity_mnav_warning: par_warn,
            preceded_by_conjunctive_mnav_and_ltv_breach: conj_warn,
            hindcast_window_btc_sold_mean: hc_mean,
        });
    }

    let n_win = sale_windows.len();
    let cov_win_recall = if n_win > 0 {
        Some(checked_finite(
            cov_warn_count as f64 / n_win as f64,
            "pillar3.treasury",
            "covenant_window_recall",
        )?)
    } else {
        None
    };
    let cov_vol_recall = if total_btc_sold > 0.0 {
        Some(checked_finite(
            cov_warn_btc / total_btc_sold,
            "pillar3.treasury",
            "covenant_volume_weighted_recall",
        )?)
    } else {
        None
    };
    let par_vol_recall = if total_btc_sold > 0.0 {
        Some(checked_finite(
            par_warn_btc / total_btc_sold,
            "pillar3.treasury",
            "parity_volume_weighted_recall",
        )?)
    } else {
        None
    };
    let hindcast_gross_mnav_comparison = build_session_quantile_comparison(
        &session_slots,
        policy.newey_west_max_lag,
        policy.stationary_bootstrap,
        &format!("pillar3.treasury.{entity_id}.gross_mnav"),
    )?;

    Ok(CorporateTreasuryEntityEvaluation {
        entity_id: String::from(entity_id),
        issuer_cik,
        covenant_mnav_threshold: checked_finite(
            covenant_mnav_threshold,
            "pillar3.treasury",
            "covenant_mnav_threshold",
        )?,
        liquidation_ltv_threshold: checked_finite(
            liquidation_ltv_threshold,
            "pillar3.treasury",
            "liquidation_ltv_threshold",
        )?,
        secured_ltv_liquidation_threshold: checked_finite(
            secured_ltv_liquidation_threshold,
            "pillar3.treasury",
            "secured_ltv_liquidation_threshold",
        )?,
        open_equity_sessions,
        closed_equity_days,
        observed_gross_mnav_open_sessions,
        missing_open_session_gross_mnav_count,
        late_after_day_close_count,
        daily_sale_disclosures_present_count,
        daily_records,
        sale_windows,
        disclosed_windows_count: n_win,
        total_disclosed_btc_sold: total_btc_sold,
        covenant_warned_windows_count: cov_warn_count,
        covenant_warned_btc_sold: cov_warn_btc,
        covenant_window_recall: cov_win_recall,
        covenant_volume_weighted_recall: cov_vol_recall,
        parity_warned_windows_count: par_warn_count,
        parity_warned_btc_sold: par_warn_btc,
        parity_volume_weighted_recall: par_vol_recall,
        conjunctive_ltv_warned_windows_count: conj_warn_count,
        min_observed_gross_mnav: min_mnav,
        min_observed_gross_mnav_date_utc: min_mnav_date,
        max_observed_net_ltv: max_ltv,
        max_observed_net_ltv_date_utc: max_ltv_date,
        hindcast_gross_mnav_comparison,
    })
}

fn evaluate_pillar3_treasuries(
    repo_root: &Path,
    verified_scenario: &VerifiedScenario,
    hindcast: &Regime2HindcastReport,
    policy: &EarlyWarningPolicy,
    ctx: &VerifiedEvalContext,
) -> Result<CorporateTreasuryCascadeEvaluation, EarlyWarningError> {
    let origin_cutoff_ms = ctx.origin_cutoff_ms;
    let evaluation_as_of_ms = ctx.evaluation_as_of_ms;
    let start_date_utc = ctx.start_date_utc.as_str();
    let end_date_utc = ctx.end_date_utc.as_str();
    let dp = &policy.consensus_replay_policy.dataset_policy;
    verify_table6_entity_ciks(
        repo_root,
        &policy.evaluation_manifest_rel_path,
        dp,
        verified_scenario,
        &policy.corporate_treasury_cik_by_entity_id,
    )?;
    let table6 = load_verified_corporate_treasury_daily_mnav(
        repo_root,
        &policy.evaluation_manifest_rel_path,
        dp,
    )
    .map_err(EarlyWarningError::Dataset)?;
    let sale_disclosures: Vec<TreasurySaleDisclosure> =
        load_verified_treasury_sale_windows(repo_root, &policy.evaluation_manifest_rel_path, dp)
            .map_err(EarlyWarningError::Dataset)?;

    let mut events_by_entity: BTreeMap<&str, Vec<&TreasuryIndexEvent>> = BTreeMap::new();
    for ev in &table6.index_events {
        events_by_entity
            .entry(ev.entity_id.as_str())
            .or_default()
            .push(ev);
    }
    let mut hc_sale_by_key: BTreeMap<(&str, &str, &str), f64> = BTreeMap::new();
    for sw in &hindcast.corporate_sale_windows {
        hc_sale_by_key.insert(
            (
                sw.entity_id.as_str(),
                sw.start_date_utc.as_str(),
                sw.end_date_utc.as_str(),
            ),
            normalize_zero(sw.btc_sold.point_mean),
        );
    }

    let mut entities = Vec::with_capacity(
        verified_scenario
            .config
            .engine5_liquidity_cascade
            .corporate_treasuries
            .len(),
    );
    for (ent_idx, cfg) in verified_scenario
        .config
        .engine5_liquidity_cascade
        .corporate_treasuries
        .iter()
        .enumerate()
    {
        let entity_id = cfg.entity_id.as_str();
        let issuer_cik = policy
            .corporate_treasury_cik_by_entity_id
            .get(entity_id)
            .cloned()
            .ok_or_else(|| EarlyWarningError::TreasuryEntityCikMismatch {
                entity_id: String::from(entity_id),
                policy_cik: String::new(),
                expected_cik: None,
                detail: String::from("missing entity CIK mapping"),
            })?;
        let ent_events = events_by_entity
            .get(entity_id)
            .map(Vec::as_slice)
            .unwrap_or(&[]);
        let mut eval_dates_and_hc_mnav = Vec::with_capacity(hindcast.daily.len());
        for hc in &hindcast.daily {
            let date = hc.date_utc.as_str();
            let hc_t = hc.corporate_treasuries.get(ent_idx).ok_or_else(|| {
                EarlyWarningError::MissingObservation {
                    context: String::from("pillar3.treasury.hindcast"),
                    key: format!("{entity_id}:{date}"),
                }
            })?;
            eval_dates_and_hc_mnav.push((
                date,
                hc_t.gross_mnav.point_mean,
                hc_t.gross_mnav.quantiles,
            ));
        }

        entities.push(evaluate_treasury_entity_from_records(
            entity_id,
            issuer_cik,
            cfg.covenant_mnav_threshold,
            cfg.liquidation_ltv_threshold,
            cfg.secured_ltv_liquidation_threshold,
            &eval_dates_and_hc_mnav,
            &table6.daily_mnav,
            ent_events,
            &sale_disclosures,
            &hc_sale_by_key,
            policy,
            origin_cutoff_ms,
            evaluation_as_of_ms,
            start_date_utc,
            end_date_utc,
        )?);
    }

    Ok(CorporateTreasuryCascadeEvaluation { entities })
}

fn evaluate_composite(
    policy: &EarlyWarningPolicy,
    spot_by_date: &BTreeMap<&str, &BtcSpotAndAiIndexRecord>,
    pillar1: &HashpriceCompressionReport,
    pillar2: &EpochDilationAndAttackWindowReport,
    pillar3: &Pillar3CascadeTriggersReport,
) -> Result<CompositeEarlyWarningSummary, EarlyWarningError> {
    let n = pillar1.daily_records.len();
    let mut daily_records = Vec::with_capacity(n);
    let mut warnings = Vec::with_capacity(n);
    let mut events = Vec::with_capacity(n);
    let mut multi_pillar_warning_days = 0_usize;
    let mut acute_btc_drop_days = 0_usize;

    for i in 0..n {
        let p1 =
            pillar1
                .daily_records
                .get(i)
                .ok_or_else(|| EarlyWarningError::MissingObservation {
                    context: String::from("composite.p1"),
                    key: i.to_string(),
                })?;
        let p2 =
            pillar2
                .daily_records
                .get(i)
                .ok_or_else(|| EarlyWarningError::MissingObservation {
                    context: String::from("composite.p2"),
                    key: i.to_string(),
                })?;
        let etf = pillar3.etf_channel.daily_records.get(i).ok_or_else(|| {
            EarlyWarningError::MissingObservation {
                context: String::from("composite.etf"),
                key: i.to_string(),
            }
        })?;
        let cme = pillar3
            .cme_basis_channel
            .daily_records
            .get(i)
            .ok_or_else(|| EarlyWarningError::MissingObservation {
                context: String::from("composite.cme"),
                key: i.to_string(),
            })?;
        let date = p1.date_utc.as_str();
        let spot = spot_by_date
            .get(date)
            .ok_or_else(|| EarlyWarningError::MissingObservation {
                context: String::from("composite.spot"),
                key: String::from(date),
            })?;

        let etf_warn_today =
            etf.available_at_day_close && etf.nyse_market_open && etf.momentum_warning_active;
        let cme_breach_today = cme.hurdle_breach_active_at_day_close == Some(true);
        let any_treasury_covenant_today =
            pillar3
                .corporate_treasury_channel
                .entities
                .iter()
                .any(|ent| {
                    ent.daily_records
                        .get(i)
                        .is_some_and(|d| d.covenant_mnav_breach_at_day_close == Some(true))
                });
        let p1_active = p1.available_at_day_close && p1.warning_active;
        let p2_active = p2.available_at_day_close && p2.dilation_warning_active;
        let p3_active = etf_warn_today || cme_breach_today || any_treasury_covenant_today;
        let active_count = u8::from(p1_active) + u8::from(p2_active) + u8::from(p3_active);
        let comp_warn = active_count >= policy.composite_min_active_pillars_warning;
        let acute_drop = spot
            .btc_log_return
            .is_some_and(|r| r <= -policy.acute_btc_daily_drop_log_threshold);

        if comp_warn {
            multi_pillar_warning_days += 1;
        }
        if acute_drop {
            acute_btc_drop_days += 1;
        }
        warnings.push(comp_warn);
        events.push(acute_drop);
        daily_records.push(DailyCompositeWarningRecord {
            date_utc: String::from(date),
            pillar1_hashprice_active: p1_active,
            pillar2_dilation_active: p2_active,
            pillar3_cascade_active: p3_active,
            active_pillar_count: active_count,
            composite_warning_active: comp_warn,
            btc_log_return: spot.btc_log_return.map(normalize_zero),
            acute_btc_drop_event: acute_drop,
        });
    }

    let pairs: Vec<(bool, bool)> = warnings
        .iter()
        .copied()
        .zip(events.iter().copied())
        .collect();
    let coincident_classification = compute_binary_classification(
        &pairs,
        policy.binomial_confidence_alpha,
        policy.binomial_ci_abs_tol,
        policy.binomial_max_trials,
    )?;
    let forward_horizon_evaluation = compute_uncensored_forward_horizon(
        &warnings,
        &events,
        policy.composite_forward_horizon_days,
        policy.binomial_confidence_alpha,
        policy.binomial_ci_abs_tol,
        policy.binomial_max_trials,
    )?;
    let episode_onset_lead =
        compute_episode_onset_lead(&warnings, &events, policy.composite_forward_horizon_days)?;

    Ok(CompositeEarlyWarningSummary {
        daily_records,
        multi_pillar_warning_days,
        acute_btc_drop_days,
        coincident_classification,
        forward_horizon_evaluation,
        episode_onset_lead,
    })
}

/// Evaluates all three operational early-warning pillars and composite multi-pillar co-movement
/// against verified empirical vintages, consensus replay state, CFTC COT releases, and a
/// producer-bound [`Regime2HindcastReport`].
///
/// # Errors
///
/// Returns [`EarlyWarningError`] on invalid policy, tampered provenance, causal boundary
/// violations, warm-up parity discrepancies, treasury entity/CIK mismatches, missing required
/// observations, non-finite metrics, or underlying dataset/consensus/cadence/scoring errors.
pub fn evaluate_early_warning_indicators(
    repo_root: &Path,
    verified_scenario: &VerifiedScenario,
    hindcast_policy: &HindcastExecutionPolicy,
    hindcast: &Regime2HindcastReport,
    policy: &EarlyWarningPolicy,
) -> Result<EarlyWarningReport, EarlyWarningError> {
    policy.validate()?;
    let ctx = verify_provenance_and_manifests(
        repo_root,
        verified_scenario,
        hindcast_policy,
        hindcast,
        policy,
    )?;
    let evaluation_as_of_ms = ctx.evaluation_as_of_ms;

    let dp = &policy.consensus_replay_policy.dataset_policy;
    let chain_stats =
        load_verified_daily_chain_stats(repo_root, &policy.evaluation_manifest_rel_path, dp)
            .map_err(EarlyWarningError::Dataset)?;
    let eval_spot = load_verified_btc_spot_and_ai_index_daily(
        repo_root,
        &policy.evaluation_manifest_rel_path,
        dp,
    )
    .map_err(EarlyWarningError::Dataset)?;
    let eval_flows =
        load_verified_etf_and_cme_flows(repo_root, &policy.evaluation_manifest_rel_path, dp)
            .map_err(EarlyWarningError::Dataset)?;

    let chain_by_date: BTreeMap<&str, &DailyChainStatRecord> = chain_stats
        .iter()
        .map(|r| (r.date_utc.as_str(), r))
        .collect();
    let spot_by_date: BTreeMap<&str, &BtcSpotAndAiIndexRecord> = eval_spot
        .daily_observations
        .iter()
        .map(|r| (r.date_utc.as_str(), r))
        .collect();
    let flow_by_date: BTreeMap<&str, &EtfAndCmeFlowRecord> = eval_flows
        .iter()
        .map(|r| (r.date_utc.as_str(), r))
        .collect();

    // Enforce causal release ceiling on every evaluation-window Table 1, Table 2, Table 5 record.
    let eval_dates: Vec<&str> = hindcast.daily.iter().map(|d| d.date_utc.as_str()).collect();
    for &date in &eval_dates {
        let c = chain_by_date
            .get(date)
            .ok_or_else(|| EarlyWarningError::MissingObservation {
                context: String::from("eval.table1"),
                key: String::from(date),
            })?;
        if c.released_at_ms > evaluation_as_of_ms {
            return Err(EarlyWarningError::CausalBoundaryViolation {
                detail: format!("Table 1 `{date}` released_at_ms exceeds evaluation_as_of_ms"),
            });
        }
        let s = spot_by_date
            .get(date)
            .ok_or_else(|| EarlyWarningError::MissingObservation {
                context: String::from("eval.table2"),
                key: String::from(date),
            })?;
        if s.released_at_ms > evaluation_as_of_ms {
            return Err(EarlyWarningError::CausalBoundaryViolation {
                detail: format!("Table 2 `{date}` released_at_ms exceeds evaluation_as_of_ms"),
            });
        }
        let f = flow_by_date
            .get(date)
            .ok_or_else(|| EarlyWarningError::MissingObservation {
                context: String::from("eval.table5"),
                key: String::from(date),
            })?;
        if f.released_at_ms > evaluation_as_of_ms {
            return Err(EarlyWarningError::CausalBoundaryViolation {
                detail: format!("Table 5 `{date}` released_at_ms exceeds evaluation_as_of_ms"),
            });
        }
    }

    let (pillar1, eq_hashrates) = evaluate_pillar1(
        verified_scenario,
        hindcast,
        policy,
        &chain_by_date,
        &spot_by_date,
        &eval_dates,
    )?;
    let pillar2 = evaluate_pillar2(
        repo_root,
        verified_scenario,
        hindcast,
        policy,
        &chain_by_date,
        &eq_hashrates,
        &ctx,
    )?;
    let etf_channel = evaluate_pillar3_etf(
        repo_root,
        verified_scenario,
        hindcast,
        policy,
        &spot_by_date,
        &flow_by_date,
        &ctx,
    )?;
    let cme_basis_channel = evaluate_pillar3_cme(
        repo_root,
        verified_scenario,
        hindcast,
        policy,
        &eval_flows,
        &flow_by_date,
        &ctx,
    )?;
    let corporate_treasury_channel =
        evaluate_pillar3_treasuries(repo_root, verified_scenario, hindcast, policy, &ctx)?;
    let pillar3 = Pillar3CascadeTriggersReport {
        etf_channel,
        cme_basis_channel,
        corporate_treasury_channel,
    };
    let composite = evaluate_composite(policy, &spot_by_date, &pillar1, &pillar2, &pillar3)?;

    let mut report = EarlyWarningReport {
        provenance: hindcast.provenance.clone(),
        effective_config_sha256: hindcast.effective_config_sha256.clone(),
        hindcast_effective_policy_sha256: hindcast.effective_policy_sha256.clone(),
        effective_policy_sha256: policy.effective_policy_sha256(),
        evaluation_manifest_sha256: ctx.evaluation_manifest_sha256,
        cftc_cot_manifest_sha256: ctx.cftc_cot_manifest_sha256,
        evaluation_as_of_utc: policy.evaluation_as_of_utc.clone(),
        origin_cutoff_utc: ctx.origin_cutoff_utc,
        start_date_utc: ctx.start_date_utc,
        end_date_utc: ctx.end_date_utc,
        pillar1_hashprice_compression: pillar1,
        pillar2_epoch_dilation_and_attack: pillar2,
        pillar3_cascade_triggers: pillar3,
        composite,
        seal_sha256: String::new(),
    };
    verify_all_report_floats_finite(&report)?;
    report.seal_sha256 = report.canonical_report_digest();
    Ok(report)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::consensus::{Bip54TimewarpPolicy, Bip110DeploymentParams, PowConsensusParams};

    type TestResult = Result<(), Box<dyn std::error::Error>>;

    fn sample_policy() -> EarlyWarningPolicy {
        let mut ciks = BTreeMap::new();
        ciks.insert(String::from("mstr-strategy"), String::from("0001050446"));
        EarlyWarningPolicy {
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
            corporate_treasury_cik_by_entity_id: ciks,
            approved_index_deletion_event_types: BTreeSet::from([String::from(
                "msci-global-standard-index-deletion",
            )]),
            min_sub_marginal_fleet_share_warning: 0.20,
            hashrate_retreat_phi_threshold: 0.92,
            hashprice_forward_horizon_days: 7,
            daily_phi_dilation_warning_threshold: 0.90,
            daily_dilation_forward_horizon_days: 14,
            epoch_dilation_event_threshold: 1.04,
            etf_negative_momentum_warning_threshold: 0.05,
            etf_acute_outflow_event_btc: 3_000.0,
            etf_forward_horizon_sessions: 5,
            cme_pre_interval_lookback_sessions: 5,
            cme_acute_oi_unwind_btc: 2_500.0,
            mnav_parity_warning_threshold: 1.0,
            treasury_sale_pre_window_lookback_days: 7,
            composite_min_active_pillars_warning: 2,
            acute_btc_daily_drop_log_threshold: 0.04,
            composite_forward_horizon_days: 5,
            binomial_confidence_alpha: 0.05,
            binomial_ci_abs_tol: 1.0e-9,
            binomial_max_trials: 100_000,
            newey_west_max_lag: 7,
            stationary_bootstrap: StationaryBootstrap {
                mean_block_length: 7,
                replications: 64,
                seed: [7_u8; 32],
            },
        }
    }

    #[test]
    fn error_diagnostics_distinguish_all_variants() {
        use EarlyWarningError as E;
        let errors = [
            E::InvalidPolicy {
                detail: "invalid".into(),
            },
            E::TamperedProvenance {
                detail: "invalid".into(),
            },
            E::TamperedReport {
                detail: "invalid".into(),
            },
            E::CausalBoundaryViolation {
                detail: "invalid".into(),
            },
            E::WarmupParityMismatch {
                date_utc: "2026-03-01".into(),
                detail: "invalid".into(),
            },
            E::TreasuryEntityCikMismatch {
                entity_id: "firm".into(),
                policy_cik: "1".into(),
                expected_cik: None,
                detail: "invalid".into(),
            },
            E::MissingObservation {
                context: "c".into(),
                key: "k".into(),
            },
            E::NonFiniteMetric {
                context: "c".into(),
                detail: "invalid".into(),
            },
            E::Dataset(DatasetError::InvalidVerificationPolicy),
            E::Consensus(ConsensusError::InvalidHex),
            E::Cadence(crate::cadence::CadenceError::TooFewObservations),
            E::Scoring(ScoringError::Empty),
            E::Rank(RankError { index: 3 }),
            E::Inference(InferenceError::InvalidLag),
            E::Scorecard(ScorecardError::InvalidPolicy {
                detail: "invalid".into(),
            }),
        ];
        crate::tests::assert_distinct_diagnostics(&errors);
        for (i, error) in errors.iter().enumerate() {
            assert_eq!(std::error::Error::source(error).is_some(), i >= 8);
        }
    }

    #[test]
    fn policy_validation_rejects_invalid_fields() -> TestResult {
        sample_policy().validate()?;

        let mut p = sample_policy();
        p.evaluation_manifest_rel_path = String::from("  data/bad.json ");
        assert!(matches!(
            p.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));

        let mut p = sample_policy();
        p.cftc_cot_manifest_rel_path = String::new();
        assert!(matches!(
            p.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));

        let mut p = sample_policy();
        p.evaluation_as_of_utc = String::from("not-a-timestamp");
        assert!(matches!(p.validate(), Err(EarlyWarningError::Consensus(_))));

        let mut p = sample_policy();
        p.corporate_treasury_cik_by_entity_id
            .insert(String::from("bad"), String::from("12345"));
        assert!(matches!(
            p.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));

        let mut p = sample_policy();
        p.corporate_treasury_cik_by_entity_id
            .insert(String::from("dup"), String::from("0001050446"));
        assert!(matches!(
            p.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));

        let mut p = sample_policy();
        p.min_sub_marginal_fleet_share_warning = 0.0;
        assert!(matches!(
            p.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));
        p.min_sub_marginal_fleet_share_warning = 1.01;
        assert!(matches!(
            p.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));

        let mut p = sample_policy();
        p.hashrate_retreat_phi_threshold = 1.0;
        assert!(matches!(
            p.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));

        let mut p = sample_policy();
        p.hashprice_forward_horizon_days = 0;
        assert!(matches!(
            p.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));

        let mut p = sample_policy();
        p.daily_phi_dilation_warning_threshold = 0.0;
        assert!(matches!(
            p.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));

        let mut p = sample_policy();
        p.daily_dilation_forward_horizon_days = 0;
        assert!(matches!(
            p.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));

        let mut p = sample_policy();
        p.epoch_dilation_event_threshold = 1.0;
        assert!(matches!(
            p.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));

        let mut p = sample_policy();
        p.etf_negative_momentum_warning_threshold = -0.01;
        assert!(matches!(
            p.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));

        let mut p = sample_policy();
        p.etf_acute_outflow_event_btc = 0.0;
        assert!(matches!(
            p.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));

        let mut p = sample_policy();
        p.etf_forward_horizon_sessions = 0;
        assert!(matches!(
            p.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));

        let mut p = sample_policy();
        p.cme_pre_interval_lookback_sessions = 0;
        assert!(matches!(
            p.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));

        let mut p = sample_policy();
        p.cme_acute_oi_unwind_btc = -1.0;
        assert!(matches!(
            p.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));

        let mut p = sample_policy();
        p.mnav_parity_warning_threshold = 0.0;
        assert!(matches!(
            p.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));

        let mut p = sample_policy();
        p.treasury_sale_pre_window_lookback_days = 0;
        assert!(matches!(
            p.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));

        let mut p = sample_policy();
        p.composite_min_active_pillars_warning = 4;
        assert!(matches!(
            p.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));
        p.composite_min_active_pillars_warning = 0;
        assert!(matches!(
            p.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));

        let mut p = sample_policy();
        p.acute_btc_daily_drop_log_threshold = 0.0;
        assert!(matches!(
            p.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));

        let mut p = sample_policy();
        p.composite_forward_horizon_days = 0;
        assert!(matches!(
            p.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));

        let mut p = sample_policy();
        p.binomial_confidence_alpha = 1.0;
        assert!(matches!(
            p.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));

        let mut p = sample_policy();
        p.binomial_ci_abs_tol = 1.0e-5;
        assert!(matches!(
            p.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));

        let mut p = sample_policy();
        p.binomial_max_trials = 0;
        assert!(matches!(
            p.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));

        let mut p = sample_policy();
        p.stationary_bootstrap.mean_block_length = 0;
        assert!(matches!(
            p.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));

        let mut p = sample_policy();
        p.stationary_bootstrap.replications = 1;
        assert!(matches!(
            p.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));

        Ok(())
    }

    #[test]
    fn policy_endpoint_and_identity_contracts() -> TestResult {
        let mut policy = sample_policy();
        policy.min_sub_marginal_fleet_share_warning = 1.0;
        policy.etf_negative_momentum_warning_threshold = 0.0;
        policy.binomial_ci_abs_tol = MAX_BINOMIAL_CI_ABS_TOL;
        policy.composite_min_active_pillars_warning = 3;
        policy.validate()?;
        let digest = policy.effective_policy_sha256();
        policy.consensus_replay_policy.pow_params.bip54_timewarp = None;
        policy.validate()?;
        assert_ne!(digest, policy.effective_policy_sha256());
        for key in ["", " firm", "firm "] {
            let mut bad = policy.clone();
            bad.corporate_treasury_cik_by_entity_id
                .insert(key.into(), "0000000001".into());
            assert!(
                matches!(bad.validate(), Err(EarlyWarningError::InvalidPolicy { detail }) if detail.contains("keys"))
            );
        }
        policy
            .consensus_replay_policy
            .pow_params
            .retarget_interval_blocks = 0;
        assert!(matches!(
            policy.validate(),
            Err(EarlyWarningError::Consensus(_))
        ));
        for bad in ["ABCDEFGHIJ", "000000000", "00000000000", "000000000x"] {
            assert!(!is_valid_sec_cik(bad));
        }
        for bad in ["", " label", "label ", "x\ty", "café"] {
            assert!(!is_valid_event_type_label(bad));
        }
        Ok(())
    }

    #[test]
    fn gregorian_centuries_and_millisecond_edges() -> TestResult {
        for date in [
            "1600-02-29",
            "1900-02-28",
            "1900-03-01",
            "1969-12-31",
            "2000-02-29",
            "2000-03-01",
            "2100-03-01",
            "2400-02-29",
        ] {
            let day = parse_utc_civil_day(date).ok_or("bad day")?;
            assert_eq!(format_utc_civil_day(day), date);
            let start = utc_day_start_ms(date, "start")?;
            assert_eq!(utc_day_end_ms(date, "end")?, start + 86_399_999);
        }
        assert_eq!(utc_day_end_ms("1969-12-31", "epoch")?, -1);
        assert_eq!(parse_rfc3339_utc_ms("1970-01-02T00:00:03Z")?, 86_403_000);
        for bad in ["", "1900-02-29", "2026-04-31"] {
            assert!(utc_day_start_ms(bad, "start").is_err());
            assert!(utc_day_end_ms(bad, "end").is_err());
        }
        Ok(())
    }

    #[test]
    fn asymmetric_classification_denominators_and_undefined_classes() -> TestResult {
        let pairs = [
            (true, true),
            (false, true),
            (true, false),
            (true, false),
            (false, false),
            (false, false),
            (false, false),
        ];
        let c = compute_binary_classification(&pairs, 0.05, 1e-9, 5)?;
        assert_eq!(
            (
                c.true_positives,
                c.false_positives,
                c.false_negatives,
                c.true_negatives
            ),
            (1, 2, 1, 3)
        );
        assert_eq!(c.hit_rate_recall, Some(0.5));
        assert_eq!(c.false_alarm_rate, Some(0.4));
        assert_eq!(c.precision, Some(1.0 / 3.0));
        assert_eq!(c.hanssen_kuipers_skill_score, Some(0.5 - 0.4));
        assert_eq!(
            c.hit_rate_clopper_pearson_ci,
            Some(clopper_pearson_binomial_ci(1, 2, 0.05, 1e-9, 5)?)
        );
        assert_eq!(
            c.false_alarm_clopper_pearson_ci,
            Some(clopper_pearson_binomial_ci(2, 5, 0.05, 1e-9, 5)?)
        );
        for event in [true, false] {
            let one = [(false, event); 2];
            let summary = compute_binary_classification(&one, 0.05, 1e-9, 2)?;
            assert_eq!(summary.precision, None);
            assert_eq!(summary.hanssen_kuipers_skill_score, None);
            assert_eq!(summary.hit_rate_recall, event.then_some(0.0));
            assert_eq!(summary.false_alarm_rate, (!event).then_some(0.0));
            assert!(matches!(
                compute_binary_classification(&one, 0.05, 1e-9, 1),
                Err(EarlyWarningError::Scorecard(_))
            ));
        }
        for invalid in [Some((f64::NAN, 0.0)), Some((0.0, f64::INFINITY))] {
            let mut bad = c;
            bad.false_alarm_clopper_pearson_ci = invalid;
            assert!(matches!(
                verify_classification_floats_finite(&bad, "test"),
                Err(EarlyWarningError::NonFiniteMetric { .. })
            ));
        }
        Ok(())
    }

    #[test]
    fn isolated_warning_hits_only_strictly_future_events_through_the_horizon() -> TestResult {
        let warnings = [true, false, false, false];
        for day in 0..4 {
            let mut events = [false; 4];
            events[day] = true;
            let c = compute_uncensored_forward_horizon(&warnings, &events, 2, 0.05, 1e-9, 2)?;
            assert_eq!(c.right_censored_tail_excluded, 2);
            let c = c.classification;
            let hit = day == 1 || day == 2;
            let missed = day == 2 || day == 3;
            assert_eq!(c.sample_count, 2);
            assert_eq!(c.true_positives, u32::from(hit));
            assert_eq!(c.false_positives, u32::from(!hit));
            assert_eq!(c.false_negatives, u32::from(missed));
            assert_eq!(c.true_negatives, u32::from(!missed));
            let lead = compute_episode_onset_lead(&warnings, &events, 2)?;
            assert_eq!(lead.total_episode_onsets, 1);
            assert_eq!(lead.verifiable_post_origin_onsets, usize::from(day != 0));
            assert_eq!(lead.warned_onsets, usize::from(hit));
            assert_eq!(lead.min_earliest_lead_steps, hit.then_some(day));
            assert_eq!(lead.max_earliest_lead_steps, hit.then_some(day));
        }
        Ok(())
    }

    #[test]
    fn episode_seal_encodes_offset_leads_and_missing_values_in_order() -> TestResult {
        let mut h = Sha256Stream::new();
        let events = [true, false, false, true, true, false, true];
        let warnings = [false, true, true, true, false, true, false];
        let lead = compute_episode_onset_lead(&warnings, &events, 3)?;
        assert_eq!(lead.min_earliest_lead_steps, Some(2));
        assert_eq!(lead.max_earliest_lead_steps, Some(3));
        hash_episode_lead(&mut h, &lead);
        hash_episode_lead(&mut h, &compute_episode_onset_lead(&[], &[], 1)?);
        let mut expected = Vec::new();
        for value in [3_u64, 3, 2, 2] {
            expected.extend(value.to_le_bytes());
        }
        for payload in [
            1.0_f64.to_le_bytes(),
            2_u64.to_le_bytes(),
            3_u64.to_le_bytes(),
        ] {
            expected.push(1);
            expected.extend(payload);
        }
        expected.extend(1_u64.to_le_bytes());
        expected.extend([0; 3 * 8 + 3]);
        assert_eq!(h.finalize_bytes(), crate::sha256::sha256_bytes(&expected));
        Ok(())
    }

    #[test]
    fn forward_and_episode_windows_are_directional() -> TestResult {
        for (warnings, events, horizon) in
            [(&[true][..], &[false, false][..], 1), (&[true], &[true], 0)]
        {
            assert!(
                compute_uncensored_forward_horizon(warnings, events, horizon, 0.05, 1e-9, 10)
                    .is_err()
            );
            assert!(compute_episode_onset_lead(warnings, events, horizon).is_err());
        }
        let warnings = [
            true, true, false, false, false, true, false, false, false, true,
        ];
        let events = [
            false, false, true, true, false, false, true, false, false, true,
        ];
        let leads = compute_episode_onset_lead(&warnings, &events, 2)?;
        assert_eq!(leads.total_episode_onsets, 3);
        assert_eq!(leads.warned_onsets, 2);
        assert_eq!(leads.onset_recall, Some(2.0 / 3.0));
        assert_eq!(leads.min_earliest_lead_steps, Some(1));
        assert_eq!(leads.max_earliest_lead_steps, Some(2));
        let c = compute_uncensored_forward_horizon(&warnings, &events, 2, 0.05, 1e-9, 10)?
            .classification;
        assert_eq!(
            (
                c.true_positives,
                c.false_positives,
                c.false_negatives,
                c.true_negatives
            ),
            (3, 0, 3, 2)
        );
        assert_eq!(
            compute_episode_onset_lead(&[true], &[true], 1)?.onset_recall,
            None
        );
        Ok(())
    }

    #[test]
    fn nonzero_signed_errors_cadence_and_missing_pairs() -> TestResult {
        let bootstrap = sample_policy().stationary_bootstrap;
        let points = [(7.0, 4.0), (1.0, 5.0)];
        let dates = ["2026-03-10", "2026-03-11"];
        let comparison = build_daily_point_comparison(&dates, &points, 2, bootstrap, "daily")?;
        assert_eq!(comparison.point_rmse, Some(libm::sqrt(12.5)));
        assert_eq!(comparison.mean_signed_error, Some(-0.5));
        assert_eq!(comparison.spearman_rank_agreement, Some(-1.0));
        assert_eq!(comparison.newey_west_mse_se, None);
        assert!(
            comparison
                .stationary_bootstrap_mse_se
                .is_some_and(|se| se > 0.0)
        );
        let single = build_daily_point_comparison(&dates[..1], &points[..1], 0, bootstrap, "one")?;
        assert_eq!(single.mean_signed_error, Some(3.0));
        assert_eq!(single.stationary_bootstrap_mse_se, None);
        assert!(matches!(
            compute_point_comparison_stats(&[], "none"),
            Err(EarlyWarningError::MissingObservation { .. })
        ));
        for pair in [(f64::NAN, 1.0), (1.0, f64::INFINITY), (f64::MAX, -f64::MAX)] {
            assert!(matches!(
                compute_point_comparison_stats(&[pair], "bad"),
                Err(EarlyWarningError::NonFiniteMetric { .. })
            ));
        }
        assert!(matches!(
            build_daily_point_comparison(&[dates[0], dates[0]], &points, 1, bootstrap, "duplicate"),
            Err(EarlyWarningError::Cadence(_))
        ));
        let pair = ForecastPair {
            observed: 1.0,
            point: 3.0,
            quantiles: [1.0, 2.0, 3.0],
        };
        let slots = [(dates[0], true, Some(pair)), (dates[1], true, Some(pair))];
        let cmp = build_session_quantile_comparison(&slots, 1, bootstrap, "session")?;
        assert_eq!(cmp.newey_west_mse_se, Some(0.0));
        let invalid = ForecastPair {
            point: f64::NAN,
            ..pair
        };
        assert!(matches!(
            build_session_quantile_comparison(
                &[(dates[0], true, Some(invalid))],
                1,
                bootstrap,
                "bad"
            ),
            Err(EarlyWarningError::NonFiniteMetric { .. })
        ));
        Ok(())
    }

    #[test]
    fn cohort_ladder_prices_distinct_curtailment_contracts() -> TestResult {
        let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../../..");
        let mut scenario = crate::scenario::load_verified_scenario_file(
            &root,
            "configuration/baseline-bitcoin-2026.json",
            &crate::scenario::ScenarioLoaderPolicy {
                schema_rel_path: "configuration/scenario.schema.json".into(),
                dataset_policy: sample_policy().consensus_replay_policy.dataset_policy,
            },
        )?;
        let cohorts = &mut scenario.config.engine2_miners.cohorts;
        cohorts.truncate(3);
        for (c, mode) in cohorts.iter_mut().zip([
            CurtailmentPayoffMode::AvoidedTariffOnly,
            CurtailmentPayoffMode::AdditiveCredit,
            CurtailmentPayoffMode::StrikeReplacement,
        ]) {
            c.installed_hashrate_ehs = 2.0;
            c.curtailment_payoff_mode = mode;
            c.power_tariff_usd_per_mwh = 40.0;
            c.curtailment_credit_usd_per_mwh = 10.0;
            c.restart_hysteresis_usd_per_mwh = 5.0;
            c.efficiency_j_per_th = 25.0;
            c.fixed_opex_usd_per_day = 4000.0;
            c.debt_service_usd_per_day = 3000.0;
            c.ai_hpc_revenue_usd_per_day = 1000.0;
        }
        cohorts[2].ai_hpc_revenue_usd_per_day = 8000.0;
        let (profiles, total, minimum) = build_cohort_ladder(&scenario)?;
        assert_eq!((profiles.len(), total, minimum), (3, 6.0, 6.0));
        for (profile, (marginal, all_in)) in
            profiles
                .iter()
                .zip([(24.0, 27.0), (30.0, 33.0), (6.0, 6.0)])
        {
            assert_eq!(profile.installed_fleet_share, 1.0 / 3.0);
            assert_eq!(profile.marginal_cutoff_usd_per_ph_day, marginal);
            assert_eq!(profile.restart_usd_per_ph_day, marginal + 3.0);
            assert_eq!(profile.all_in_cash_breakeven_usd_per_ph_day, all_in);
        }
        scenario.config.engine2_miners.cohorts[0].power_tariff_usd_per_mwh = 0.0;
        assert!(matches!(
            build_cohort_ladder(&scenario),
            Err(EarlyWarningError::NonFiniteMetric { .. })
        ));
        scenario.config.engine2_miners.cohorts.clear();
        assert!(matches!(
            build_cohort_ladder(&scenario),
            Err(EarlyWarningError::NonFiniteMetric { .. })
        ));
        Ok(())
    }

    #[test]
    fn pillar2_attack_dimensions_and_zero_activity() -> TestResult {
        let metrics = |active, blocks| {
            compute_pillar2_daily_attack_metrics(16.0, active, blocks, 144.0, 0.25, 6, 600.0)
        };
        let m = metrics(Some(4.0), 72)?;
        assert_eq!(m.phi, Some(0.25));
        assert_eq!(m.throughput_dilation, Some(4.0));
        assert_eq!(m.confirm_latency, Some(14_400.0));
        assert_eq!(m.block_interval_dilation, Some(2.0));
        assert_eq!(m.min_majority_attack_hashrate_ehs, 5.0);
        assert_eq!(m.pre_retarget_equilibrium_attack_hashrate_ehs, 20.0);
        assert_eq!(m.transient_attack_barrier_discount, 0.75);
        assert_eq!(m.single_regime_expected_attack_hashes, 7.2e22);
        for active in [Some(0.0), None] {
            let m = metrics(active, 0)?;
            assert_eq!(m.phi, active);
            assert_eq!(m.throughput_dilation, None);
            assert_eq!(m.confirm_latency, None);
            assert_eq!(m.block_interval_dilation, None);
            assert_eq!(m.min_majority_attack_hashrate_ehs, 0.0);
            assert_eq!(m.transient_attack_barrier_discount, 1.0);
        }
        assert_eq!(
            metrics(Some(20.0), 1)?.transient_attack_barrier_discount,
            0.0
        );
        assert!(metrics(Some(f64::INFINITY), 1).is_err());
        Ok(())
    }

    #[test]
    fn policy_digest_normalizes_negative_zero() {
        let mut p1 = sample_policy();
        let mut p2 = sample_policy();
        p1.etf_negative_momentum_warning_threshold = 0.0;
        p2.etf_negative_momentum_warning_threshold = -0.0;
        assert_eq!(p1.effective_policy_sha256(), p2.effective_policy_sha256());
    }

    #[test]
    fn forward_horizon_excludes_right_censored_tail() -> TestResult {
        // Short sequence: total_observations <= horizon_steps -> zero uncensored origins.
        let short = compute_uncensored_forward_horizon(
            &[true, false, true],
            &[false, true, false],
            3,
            0.05,
            1.0e-9,
            1_000,
        )?;
        assert_eq!(short.total_observations, 3);
        assert_eq!(short.right_censored_tail_excluded, 3);
        assert_eq!(short.classification.sample_count, 0);
        assert_eq!(short.classification.hit_rate_recall, None);

        // Partial tail exclusion: 6 observations, horizon 2 -> 4 uncensored origins (0..4).
        let warn = [true, false, false, true, true, true];
        let ev = [false, true, false, false, false, true];
        let res = compute_uncensored_forward_horizon(&warn, &ev, 2, 0.05, 1.0e-9, 1_000)?;
        assert_eq!(res.right_censored_tail_excluded, 2);
        assert_eq!(res.classification.sample_count, 4);
        // i=0: warn=T, ev[1..=2]=[T,F]->T (TP)
        // i=1: warn=F, ev[2..=3]=[F,F]->F (TN)
        // i=2: warn=F, ev[3..=4]=[F,F]->F (TN)
        // i=3: warn=T, ev[4..=5]=[F,T]->T (TP)
        assert_eq!(res.classification.true_positives, 2);
        assert_eq!(res.classification.true_negatives, 2);
        assert_eq!(res.classification.false_positives, 0);
        assert_eq!(res.classification.false_negatives, 0);
        assert_eq!(res.classification.hanssen_kuipers_skill_score, Some(1.0));
        Ok(())
    }

    #[test]
    fn episode_onset_clusters_and_excludes_day_zero_from_verifiable() -> TestResult {
        let events = [true, true, false, false, true, true, false, true];
        let warnings = [false, false, true, false, false, false, false, false];
        // Onsets at indices: 0 (unverifiable), 4 (warned at 2 -> lead 2), 7 (unwarned within 3).
        let lead = compute_episode_onset_lead(&warnings, &events, 3)?;
        assert_eq!(lead.total_episode_onsets, 3);
        assert_eq!(lead.verifiable_post_origin_onsets, 2);
        assert_eq!(lead.warned_onsets, 1);
        assert_eq!(lead.onset_recall, Some(0.5));
        assert_eq!(lead.min_earliest_lead_steps, Some(2));
        assert_eq!(lead.max_earliest_lead_steps, Some(2));
        Ok(())
    }

    #[test]
    fn civil_day_round_trip() -> TestResult {
        for date in [
            "2026-02-17",
            "2026-02-18",
            "2026-11-11",
            "2026-11-30",
            "2026-12-06",
        ] {
            let day = parse_utc_civil_day(date).ok_or_else(|| format!("failed to parse {date}"))?;
            assert_eq!(format_utc_civil_day(day), date);
        }
        Ok(())
    }

    #[test]
    fn p1_1_horizon_validation_and_safe_treasury_lookback_range() -> TestResult {
        // (a) 0 is always rejected; on 64-bit targets values > i64::MAX are rejected across all 6 fields.
        for set_field in [
            (|p: &mut EarlyWarningPolicy, v| p.hashprice_forward_horizon_days = v)
                as fn(&mut EarlyWarningPolicy, usize),
            |p, v| p.daily_dilation_forward_horizon_days = v,
            |p, v| p.etf_forward_horizon_sessions = v,
            |p, v| p.cme_pre_interval_lookback_sessions = v,
            |p, v| p.treasury_sale_pre_window_lookback_days = v,
            |p, v| p.composite_forward_horizon_days = v,
        ] {
            let mut p = sample_policy();
            set_field(&mut p, 0);
            assert!(matches!(
                p.validate(),
                Err(EarlyWarningError::InvalidPolicy { .. })
            ));
        }

        #[cfg(target_pointer_width = "64")]
        {
            let over_i64_max =
                usize::try_from((i64::MAX as u64) + 1).map_err(|_| "u64->usize overflow")?;
            for extreme in [usize::MAX, over_i64_max] {
                let mut p = sample_policy();
                p.hashprice_forward_horizon_days = extreme;
                assert!(matches!(
                    p.validate(),
                    Err(EarlyWarningError::InvalidPolicy { .. })
                ));

                let mut p = sample_policy();
                p.daily_dilation_forward_horizon_days = extreme;
                assert!(matches!(
                    p.validate(),
                    Err(EarlyWarningError::InvalidPolicy { .. })
                ));

                let mut p = sample_policy();
                p.etf_forward_horizon_sessions = extreme;
                assert!(matches!(
                    p.validate(),
                    Err(EarlyWarningError::InvalidPolicy { .. })
                ));

                let mut p = sample_policy();
                p.cme_pre_interval_lookback_sessions = extreme;
                assert!(matches!(
                    p.validate(),
                    Err(EarlyWarningError::InvalidPolicy { .. })
                ));

                let mut p = sample_policy();
                p.treasury_sale_pre_window_lookback_days = extreme;
                assert!(matches!(
                    p.validate(),
                    Err(EarlyWarningError::InvalidPolicy { .. })
                ));

                let mut p = sample_policy();
                p.composite_forward_horizon_days = extreme;
                assert!(matches!(
                    p.validate(),
                    Err(EarlyWarningError::InvalidPolicy { .. })
                ));
            }
        }

        // (b) max representable usize (<= i64::MAX) passes validate and executes BTreeMap::range safely without panicking.
        let max_representable = usize::try_from(i64::MAX).unwrap_or(usize::MAX);
        let mut p_max = sample_policy();
        p_max.treasury_sale_pre_window_lookback_days = max_representable;
        p_max.validate()?;

        let may26_day = parse_utc_civil_day("2026-05-26").ok_or("bad date")?;
        let (lo, hi) = treasury_pre_window_bounds(may26_day, max_representable)?;
        assert!(lo < hi);
        let mut map = BTreeMap::new();
        map.insert(may26_day - 1, 1_u32);
        let count = map.range(lo..hi).count();
        assert_eq!(count, 1);

        // (c) 7-day lookback produces [may26 - 7, may26).
        let (lo7, hi7) = treasury_pre_window_bounds(may26_day, 7)?;
        assert_eq!(hi7 - lo7, 7);

        // (d) invalid approved_index_deletion_event_types rejected.
        let mut p_bad = sample_policy();
        p_bad
            .approved_index_deletion_event_types
            .insert(String::from(" trailing-space "));
        assert!(matches!(
            p_bad.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));
        let mut p_ctrl = sample_policy();
        p_ctrl
            .approved_index_deletion_event_types
            .insert(String::from("bad\nevent"));
        assert!(matches!(
            p_ctrl.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));
        let mut p_non_ascii = sample_policy();
        p_non_ascii
            .approved_index_deletion_event_types
            .insert(String::from("délétion"));
        assert!(matches!(
            p_non_ascii.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));
        Ok(())
    }

    fn sample_flow(
        date_utc: &str,
        released_at_utc: &str,
        status: CmeObservationStatus,
        basis_pct: Option<f64>,
    ) -> Result<EtfAndCmeFlowRecord, Box<dyn std::error::Error>> {
        let market_open = status != CmeObservationStatus::NoSettlementSession;
        Ok(EtfAndCmeFlowRecord {
            date_utc: String::from(date_utc),
            released_at_ms: parse_rfc3339_utc_ms(released_at_utc)?,
            nyse_market_open: market_open,
            estimated_etf_total_aum_btc: Some(1_000_000.0),
            etf_net_flow_btc: market_open.then_some(0.0),
            etf_net_flow_usd: market_open.then_some(0.0),
            cme_market_open: market_open,
            cme_observation_status: status,
            cme_spot_ref_usd: market_open.then_some(70_000.0),
            cme_front_month_futures_usd: basis_pct.map(|_| 70_100.0),
            cme_front_month_days_to_expiry: market_open.then_some(3),
            cme_annualized_basis_pct: basis_pct,
            cme_settlement_visible_cftc_oi_btc: market_open.then_some(120_000.0),
            cme_settlement_oi_step_change_btc: market_open.then_some(0.0),
        })
    }

    fn sample_cftc_release(
        prev_date: &str,
        report_date: &str,
        released_at_utc: &str,
        delta_btc: f64,
    ) -> Result<CftcCotReportRelease, Box<dyn std::error::Error>> {
        let rel_ms = parse_rfc3339_utc_ms(released_at_utc)?;
        Ok(CftcCotReportRelease {
            report_date_utc: String::from(report_date),
            scheduled_released_at_ms: rel_ms,
            standard_133741_created_at_ms: rel_ms,
            standard_133741_updated_at_ms: rel_ms,
            standard_133741_open_interest_contracts: 20_000,
            micro_133742_created_at_ms: rel_ms,
            micro_133742_updated_at_ms: rel_ms,
            micro_133742_open_interest_contracts: 1_000,
            released_at_ms: rel_ms,
            futures_open_interest_tenths_btc: 1_001_000,
            futures_open_interest_btc: 100_100.0,
            previous_report_date_utc: Some(String::from(prev_date)),
            report_change_btc: Some(delta_btc),
        })
    }

    #[test]
    fn cme_hurdle_and_cftc_release_boundaries() -> TestResult {
        let policy = sample_policy();
        let date = "2026-03-24";
        let prev = "2026-03-17";
        let cutoff = "2026-03-17T23:59:59Z";
        let release = "2026-03-27T18:00:00Z";
        let origin = parse_rfc3339_utc_ms(cutoff)?;
        let as_of = parse_rfc3339_utc_ms(release)?;
        let observed = CmeObservationStatus::Observed;
        let cal = [sample_flow(prev, cutoff, observed, Some(4.0))?];
        let mut row = sample_flow(date, release, observed, Some(4.0))?;
        row.released_at_ms = utc_day_end_ms(date, "close")?;
        let cftc = sample_cftc_release(prev, date, release, -policy.cme_acute_oi_unwind_btc)?;
        let evaluate = |flows: &[EtfAndCmeFlowRecord], reports: &[CftcCotReportRelease]| {
            evaluate_cme_basis_from_records(
                4.0,
                &[(date, 5.0, [5.0; 3])],
                &cal,
                flows,
                reports,
                &policy,
                origin,
                as_of,
                date,
                date,
            )
        };
        let result = evaluate(std::slice::from_ref(&row), std::slice::from_ref(&cftc))?;
        assert_eq!(
            result.daily_records[0].hurdle_breach_active_at_day_close,
            Some(false)
        );
        let iv = &result.cftc_intervals[0];
        assert_eq!(iv.pre_interval_hurdle_breach, Some(false));
        assert_eq!(iv.in_interval_pre_release_hurdle_breach, Some(false));
        assert_eq!(iv.in_interval_max_hurdle_shortfall_pct, Some(0.0));
        assert!(iv.net_oi_contraction && iv.acute_oi_unwind);
        assert_eq!(iv.oi_unwind_btc, 2500.0);
        row.cme_annualized_basis_pct = Some(2.5);
        row.released_at_ms = as_of;
        let at_release = evaluate(std::slice::from_ref(&row), std::slice::from_ref(&cftc))?;
        assert_eq!(
            at_release.cftc_intervals[0].in_interval_observed_sessions,
            0
        );
        row.released_at_ms -= 1;
        let mut flat = cftc.clone();
        flat.report_change_btc = Some(0.0);
        let mut future = cftc;
        future.released_at_ms += 1;
        let before = evaluate(std::slice::from_ref(&row), &[flat, future])?;
        assert_eq!(before.cftc_intervals.len(), 1);
        let iv = &before.cftc_intervals[0];
        assert_eq!(iv.in_interval_min_basis_pct, Some(2.5));
        assert_eq!(iv.in_interval_max_hurdle_shortfall_pct, Some(1.5));
        assert_eq!(iv.in_interval_pre_release_hurdle_breach, Some(true));
        assert!(!iv.net_oi_contraction && !iv.acute_oi_unwind);
        row.cme_annualized_basis_pct = None;
        for flows in [&[row][..], &[]] {
            assert!(matches!(
                evaluate(flows, &[]),
                Err(EarlyWarningError::MissingObservation { .. })
            ));
        }
        Ok(())
    }

    #[test]
    fn treasury_strict_lookback_and_volume_weighting() -> TestResult {
        let mut policy = sample_policy();
        policy.treasury_sale_pre_window_lookback_days = 2;
        let dates = [
            "2026-03-09",
            "2026-03-10",
            "2026-03-11",
            "2026-03-12",
            "2026-03-13",
        ];
        let eval = dates.map(|date| (date, 1.0, [1.0; 3]));
        let origin = utc_day_start_ms(dates[0], "origin")? - 1;
        let as_of = utc_day_end_ms(dates[4], "as_of")?;
        let mut rows = Vec::new();
        for (date, (mnav, ltv)) in
            dates
                .into_iter()
                .zip([(0.6, 0.8), (0.5, 0.65), (0.7, 0.7), (1.0, 0.65), (0.5, 0.9)])
        {
            rows.push(CorporateTreasuryDailyMnavRecord {
                key: crate::dataset_series::CorporateTreasuryDailyKey {
                    entity_id: "firm".into(),
                    date_utc: date.into(),
                },
                released_at_ms: utc_day_end_ms(date, "day")?,
                equity_market_open: true,
                equity_close_usd: Some(10.0),
                diluted_market_cap_usd: Some(1000.0),
                gross_mnav_multiple: Some(mnav),
                net_ltv_ratio: Some(ltv),
                disclosed_btc_sales_btc_per_day: Some(0.0),
            });
        }
        // The last pre-window row is not observable until the window opens.
        rows[3].released_at_ms += 1;
        let sale = |date: &str, value, released_at_ms| TreasurySaleDisclosure {
            accession_number: date.into(),
            observation: crate::alignment::ReleasedObservation {
                key: crate::dataset::TreasurySaleWindowKey {
                    issuer_cik: "0000000001".into(),
                    start_date_utc: date.into(),
                    end_date_utc: date.into(),
                },
                released_at_ms,
                value,
            },
        };
        let evaluate = |sales: &[TreasurySaleDisclosure]| {
            evaluate_treasury_entity_from_records(
                "firm",
                "0000000001".into(),
                0.7,
                0.65,
                0.85,
                &eval,
                &rows,
                &[],
                sales,
                &BTreeMap::new(),
                &policy,
                origin,
                as_of,
                dates[0],
                dates[4],
            )
        };
        let mut other = sale(dates[2], None, as_of);
        other.observation.key.issuer_cik = "0000000002".into();
        let result = evaluate(&[
            sale(dates[2], Some(3.0), as_of),
            sale(dates[4], Some(1.0), as_of),
            other,
            sale(dates[1], None, origin),
            sale(dates[3], None, as_of + 1),
            sale("2026-03-08", None, as_of),
            sale("2026-03-14", None, as_of),
        ])?;
        assert_eq!(result.disclosed_windows_count, 2);
        assert_eq!(result.daily_sale_disclosures_present_count, 5);
        assert_eq!(result.late_after_day_close_count, 1);
        assert_eq!(
            result.daily_records[3].covenant_mnav_breach_at_day_close,
            None
        );
        assert_eq!(result.daily_records[3].parity_mnav_warning, Some(false));
        assert_eq!(
            result.daily_records[1].net_ltv_liquidation_breach,
            Some(false)
        );
        assert_eq!(result.daily_records[2].covenant_mnav_breach, Some(false));
        assert_eq!(
            result.daily_records[0].conjunctive_engine5_mnav_and_ltv_breach,
            Some(true)
        );
        for day in &result.daily_records[1..=3] {
            assert_eq!(day.conjunctive_engine5_mnav_and_ltv_breach, Some(false));
        }
        assert_eq!(
            result.min_observed_gross_mnav_date_utc.as_deref(),
            Some(dates[1])
        );
        let first = &result.sale_windows[0];
        assert_eq!(first.covenant_breach_earliest_lead_days, Some(2));
        assert_eq!(first.pre_window_min_gross_mnav, Some(0.5));
        assert_eq!(first.pre_window_max_net_ltv, Some(0.8));
        assert!(first.preceded_by_conjunctive_mnav_and_ltv_breach);
        let last = &result.sale_windows[1];
        assert_eq!(last.eligible_pre_window_open_sessions, 1);
        assert!(!last.preceded_by_conjunctive_mnav_and_ltv_breach);
        assert_eq!(result.covenant_window_recall, Some(0.5));
        assert_eq!(result.covenant_volume_weighted_recall, Some(0.75));
        assert_eq!(result.parity_volume_weighted_recall, Some(1.0));
        assert_eq!(result.conjunctive_ltv_warned_windows_count, 1);
        assert!(matches!(
            evaluate(&[sale(dates[2], None, as_of)]),
            Err(EarlyWarningError::MissingObservation { .. })
        ));
        Ok(())
    }

    #[test]
    fn p1_2_late_cme_basis_excluded_from_day_close_and_composite() -> TestResult {
        // Exact March 24 witness: observed basis 3.6851% (< 4.5% hurdle) delayed to 2026-03-25T00:01:00Z.
        let policy = sample_policy();
        let origin_ms = parse_rfc3339_utc_ms("2026-02-17T23:59:59Z")?;
        let as_of_ms = parse_rfc3339_utc_ms("2026-12-06T23:59:59Z")?;
        let cal_flows = vec![sample_flow(
            "2026-03-17",
            "2026-03-17T23:30:00Z",
            CmeObservationStatus::Observed,
            Some(6.0),
        )?];
        let eval_flows = vec![
            sample_flow(
                "2026-03-24",
                "2026-03-25T00:01:00Z",
                CmeObservationStatus::Observed,
                Some(3.6851),
            )?,
            sample_flow(
                "2026-03-25",
                "2026-03-25T23:30:00Z",
                CmeObservationStatus::Observed,
                Some(5.0),
            )?,
        ];
        let cftc = vec![sample_cftc_release(
            "2026-03-17",
            "2026-03-24",
            "2026-03-27T19:30:00Z",
            -1_000.0,
        )?];
        let eval_meta = [("2026-03-24", 4.0, [4.0; 3]), ("2026-03-25", 5.0, [5.0; 3])];
        let cme = evaluate_cme_basis_from_records(
            4.5,
            &eval_meta,
            &cal_flows,
            &eval_flows,
            &cftc,
            &policy,
            origin_ms,
            as_of_ms,
            "2026-03-24",
            "2026-03-25",
        )?;
        assert_eq!(cme.late_after_day_close_count, 1);
        let mar24 = &cme.daily_records[0];
        let mar25 = &cme.daily_records[1];
        assert!(!mar24.available_at_day_close);
        assert_eq!(mar24.hurdle_breach_active, Some(true));
        assert_eq!(mar24.hurdle_breach_active_at_day_close, None);
        assert!(mar25.available_at_day_close);
        assert_eq!(mar25.hurdle_breach_active_at_day_close, Some(false));

        // COT nowcast released 2026-03-27T19:30:00Z STILL sees March 24 (released 2026-03-25T00:01:00Z).
        assert_eq!(cme.cftc_intervals.len(), 1);
        assert_eq!(
            cme.cftc_intervals[0].eligible_in_interval_pre_release_cme_sessions,
            1
        );
        assert_eq!(
            cme.cftc_intervals[0].in_interval_pre_release_hurdle_breach,
            Some(true)
        );

        // Verify composite Pillar 3 does NOT fire on March 24 when only the late CME row breached.
        let zero_cls = compute_binary_classification(&[], 0.05, 1.0e-9, 1_000)?;
        let zero_fwd = compute_uncensored_forward_horizon(&[], &[], 5, 0.05, 1.0e-9, 1_000)?;
        let zero_lead = compute_episode_onset_lead(&[], &[], 5)?;
        let zero_cmp = ContinuousSeriesComparison {
            pair_count: 0,
            quantile_scores: None,
            point_rmse: None,
            mean_signed_error: None,
            spearman_rank_agreement: None,
            newey_west_mse_se: None,
            stationary_bootstrap_mse_se: None,
        };
        let p1 = HashpriceCompressionReport {
            cohort_ladder: Vec::new(),
            daily_records: vec![DailyHashpriceCompressionRecord {
                date_utc: String::from("2026-03-24"),
                equilibrium_hashrate_ehs: 800.0,
                realized_fee_per_block_btc: 0.01,
                observed_equilibrium_hashprice_usd_per_ph_day: 40.0,
                observed_realized_hashprice_usd_per_ph_day: Some(40.0),
                observed_sub_marginal_fleet_share: 0.0,
                observed_all_in_deficit_fleet_share: 0.0,
                lowest_cutoff_headroom_ratio: 1.5,
                observed_active_to_equilibrium_phi: Some(0.86806),
                available_at_day_close: true,
                warning_active: false,
                retreat_stress_event: true,
                hindcast_equilibrium_hashrate_ehs: 800.0,
                hindcast_fee_per_block_btc: 0.01,
                hindcast_equilibrium_hashprice_usd_per_ph_day: 40.0,
                hindcast_sub_marginal_fleet_share: 0.0,
                hindcast_inactive_fleet_share: 0.1,
            }],
            min_observed_equilibrium_hashprice_usd_per_ph_day: 40.0,
            min_observed_hashprice_date_utc: String::from("2026-03-24"),
            max_observed_sub_marginal_fleet_share: 0.0,
            warning_days_count: 0,
            retreat_event_days_count: 1,
            late_after_day_close_count: 0,
            coincident_classification: zero_cls,
            forward_horizon_evaluation: zero_fwd,
            episode_onset_lead: zero_lead,
            hindcast_hashprice_comparison: zero_cmp,
        };
        let p2 = EpochDilationAndAttackWindowReport {
            nominal_epoch_seconds: 1_209_600.0,
            daily_records: vec![DailyDilationAttackRecord {
                date_utc: String::from("2026-03-24"),
                equilibrium_hashrate_ehs: 800.0,
                observed_active_hashrate_ehs: Some(694.45),
                active_to_equilibrium_phi: Some(0.86806),
                throughput_dilation_factor: Some(1.152),
                realized_block_interval_dilation: Some(1.1),
                expected_confirmation_latency_seconds: Some(4147.0),
                min_majority_attack_hashrate_ehs: 708.3,
                pre_retarget_equilibrium_attack_hashrate_ehs: 816.0,
                transient_attack_barrier_discount: 0.132,
                single_regime_expected_attack_hashes: 1.0e24,
                hindcast_active_to_equilibrium_phi: 0.95,
                hindcast_min_majority_attack_hashrate_ehs: 775.0,
                hindcast_idle_solvent_hashrate_ehs: 40.0,
                available_at_day_close: true,
                dilation_warning_active: true,
            }],
            completed_epoch_windows: Vec::new(),
            max_transient_attack_barrier_discount: 0.132,
            max_transient_discount_date_utc: String::from("2026-03-24"),
            dilated_epochs_count: 0,
            downward_retarget_epochs_count: 0,
            late_after_day_close_count: 0,
            epoch_dilation_warning_classification: zero_cls,
            downward_retarget_warning_classification: zero_cls,
            daily_forward_retarget_evaluation: zero_fwd,
            hindcast_epoch_duration_spearman: None,
        };
        let p3 = Pillar3CascadeTriggersReport {
            etf_channel: EtfCascadeChannelEvaluation {
                momentum_window_days: 10,
                warmup_days_verified: 10,
                open_nyse_sessions: 1,
                closed_nyse_days: 0,
                late_after_day_close_count: 0,
                daily_records: vec![DailyEtfCascadeRecord {
                    date_utc: String::from("2026-03-24"),
                    nyse_market_open: true,
                    trailing_btc_log_return: -0.01,
                    negative_momentum_signal: 0.01,
                    available_at_day_close: true,
                    momentum_warning_active: false,
                    zero_threshold_hazard_active: true,
                    etf_net_flow_btc: Some(-100.0),
                    net_outflow_event: Some(true),
                    acute_outflow_event: Some(false),
                    hindcast_etf_redemption_btc_mean: 100.0,
                }],
                coincident_net_outflow_classification: zero_cls,
                coincident_acute_outflow_classification: zero_cls,
                forward_session_acute_outflow_evaluation: zero_fwd,
                acute_outflow_onset_lead: zero_lead,
                hindcast_etf_redemption_comparison: zero_cmp,
            },
            cme_basis_channel: cme,
            corporate_treasury_channel: CorporateTreasuryCascadeEvaluation {
                entities: vec![CorporateTreasuryEntityEvaluation {
                    entity_id: String::from("mstr-strategy"),
                    issuer_cik: String::from("0001050446"),
                    covenant_mnav_threshold: 0.7,
                    liquidation_ltv_threshold: 0.65,
                    secured_ltv_liquidation_threshold: 0.85,
                    open_equity_sessions: 1,
                    closed_equity_days: 0,
                    observed_gross_mnav_open_sessions: 1,
                    missing_open_session_gross_mnav_count: 0,
                    late_after_day_close_count: 0,
                    daily_sale_disclosures_present_count: 0,
                    daily_records: vec![DailyTreasuryCascadeRecord {
                        date_utc: String::from("2026-03-24"),
                        equity_market_open: true,
                        gross_mnav_multiple: Some(0.860605),
                        net_ltv_ratio: Some(0.15),
                        covenant_mnav_breach: Some(false),
                        available_at_day_close: true,
                        covenant_mnav_breach_at_day_close: Some(false),
                        parity_mnav_warning: Some(true),
                        net_ltv_liquidation_breach: Some(false),
                        conjunctive_engine5_mnav_and_ltv_breach: Some(false),
                        known_index_events_count: 0,
                        pending_approved_deletion: false,
                        effective_approved_deletion: false,
                        max_known_assumed_passive_outflow_usd: None,
                        hindcast_gross_mnav_mean: 0.9,
                    }],
                    sale_windows: Vec::new(),
                    disclosed_windows_count: 0,
                    total_disclosed_btc_sold: 0.0,
                    covenant_warned_windows_count: 0,
                    covenant_warned_btc_sold: 0.0,
                    covenant_window_recall: None,
                    covenant_volume_weighted_recall: None,
                    parity_warned_windows_count: 0,
                    parity_warned_btc_sold: 0.0,
                    parity_volume_weighted_recall: None,
                    conjunctive_ltv_warned_windows_count: 0,
                    min_observed_gross_mnav: Some(0.860605),
                    min_observed_gross_mnav_date_utc: Some(String::from("2026-03-24")),
                    max_observed_net_ltv: Some(0.15),
                    max_observed_net_ltv_date_utc: Some(String::from("2026-03-24")),
                    hindcast_gross_mnav_comparison: zero_cmp,
                }],
            },
        };
        let spot_mar24 = BtcSpotAndAiIndexRecord {
            date_utc: String::from("2026-03-24"),
            btc_observation_ms: parse_rfc3339_utc_ms("2026-03-24T23:59:59Z")?,
            ai_observation_ms: None,
            released_at_ms: parse_rfc3339_utc_ms("2026-03-24T23:59:59Z")?,
            btc_open_usd: 70_000.0,
            btc_high_usd: 71_000.0,
            btc_low_usd: 69_000.0,
            btc_close_usd: 69_500.0,
            btc_log_return: Some(-0.01),
            btc_spot_adv_usd: 1.0e9,
            btc_trading_halt_flag: false,
            ai_market_open: true,
            ai_index_close: Some(100.0),
            ai_index_log_return: Some(0.0),
            ai_constituent_count: Some(5),
        };
        let mut spot_map = BTreeMap::new();
        spot_map.insert("2026-03-24", &spot_mar24);
        let comp = evaluate_composite(&policy, &spot_map, &p1, &p2, &p3)?;
        assert!(!comp.daily_records[0].pillar3_cascade_active);
        assert_eq!(comp.daily_records[0].active_pillar_count, 1);
        assert!(!comp.daily_records[0].composite_warning_active);
        let mut p1 = p1;
        let mut p2 = p2;
        let mut p3 = p3;
        p1.daily_records[0].warning_active = true;
        let spot = BtcSpotAndAiIndexRecord {
            btc_log_return: Some(-policy.acute_btc_daily_drop_log_threshold),
            ..spot_mar24
        };
        let spot_map = BTreeMap::from([("2026-03-24", &spot)]);
        let at_threshold = evaluate_composite(&policy, &spot_map, &p1, &p2, &p3)?;
        assert_eq!(at_threshold.multi_pillar_warning_days, 1);
        assert_eq!(at_threshold.acute_btc_drop_days, 1);
        assert_eq!(at_threshold.coincident_classification.true_positives, 1);
        p1.daily_records[0].available_at_day_close = false;
        p2.daily_records[0].available_at_day_close = false;
        for (available, open, active) in [(true, true, 1), (false, true, 0), (true, false, 0)] {
            let etf = &mut p3.etf_channel.daily_records[0];
            etf.momentum_warning_active = true;
            etf.available_at_day_close = available;
            etf.nyse_market_open = open;
            let result = evaluate_composite(&policy, &spot_map, &p1, &p2, &p3)?;
            assert_eq!(result.daily_records[0].active_pillar_count, active);
        }
        p3.corporate_treasury_channel.entities[0].daily_records[0]
            .covenant_mnav_breach_at_day_close = Some(true);
        assert!(
            evaluate_composite(&policy, &spot_map, &p1, &p2, &p3)?.daily_records[0]
                .pillar3_cascade_active
        );
        assert!(matches!(
            evaluate_composite(&policy, &BTreeMap::new(), &p1, &p2, &p3),
            Err(EarlyWarningError::MissingObservation { .. })
        ));
        Ok(())
    }

    #[test]
    fn p2_1_extreme_finite_inputs_return_non_finite_metric() -> TestResult {
        // h_act = f64::MAX in Pillar 2 triggers NonFiniteMetric on (1 + eps) * h_act.
        let err =
            compute_pillar2_daily_attack_metrics(800.0, Some(f64::MAX), 144, 144.0, 0.02, 6, 600.0);
        assert!(matches!(
            err,
            Err(EarlyWarningError::NonFiniteMetric { .. })
        ));

        // Two 1.0e308 sale-window BTC volumes overflow running sum -> NonFiniteMetric.
        let policy = sample_policy();
        let origin_ms = parse_rfc3339_utc_ms("2026-02-17T23:59:59Z")?;
        let as_of_ms = parse_rfc3339_utc_ms("2026-12-06T23:59:59Z")?;
        let mnav = vec![CorporateTreasuryDailyMnavRecord {
            key: crate::dataset_series::CorporateTreasuryDailyKey {
                entity_id: String::from("mstr-strategy"),
                date_utc: String::from("2026-03-10"),
            },
            released_at_ms: parse_rfc3339_utc_ms("2026-03-10T22:00:00Z")?,
            equity_market_open: true,
            equity_close_usd: Some(200.0),
            diluted_market_cap_usd: Some(1.0e10),
            gross_mnav_multiple: Some(0.6),
            net_ltv_ratio: Some(0.1),
            disclosed_btc_sales_btc_per_day: None,
        }];
        let sales = vec![
            TreasurySaleDisclosure {
                accession_number: String::from("0001050446-26-000001"),
                observation: crate::alignment::ReleasedObservation {
                    key: crate::dataset::TreasurySaleWindowKey {
                        issuer_cik: String::from("0001050446"),
                        start_date_utc: String::from("2026-03-10"),
                        end_date_utc: String::from("2026-03-10"),
                    },
                    released_at_ms: parse_rfc3339_utc_ms("2026-03-11T12:00:00Z")?,
                    value: Some(1.0e308),
                },
            },
            TreasurySaleDisclosure {
                accession_number: String::from("0001050446-26-000002"),
                observation: crate::alignment::ReleasedObservation {
                    key: crate::dataset::TreasurySaleWindowKey {
                        issuer_cik: String::from("0001050446"),
                        start_date_utc: String::from("2026-03-10"),
                        end_date_utc: String::from("2026-03-10"),
                    },
                    released_at_ms: parse_rfc3339_utc_ms("2026-03-12T12:00:00Z")?,
                    value: Some(1.0e308),
                },
            },
        ];
        let eval_meta = [("2026-03-10", 0.65, [0.65; 3])];
        let hc_sale = BTreeMap::new();
        let res = evaluate_treasury_entity_from_records(
            "mstr-strategy",
            String::from("0001050446"),
            0.7,
            0.65,
            0.85,
            &eval_meta,
            &mnav,
            &[],
            &sales,
            &hc_sale,
            &policy,
            origin_ms,
            as_of_ms,
            "2026-03-10",
            "2026-03-10",
        );
        assert!(matches!(
            res,
            Err(EarlyWarningError::NonFiniteMetric { .. })
        ));
        Ok(())
    }

    #[test]
    fn p2_2_open_equity_session_missing_mnav_counted_separately() -> TestResult {
        let policy = sample_policy();
        let origin_ms = parse_rfc3339_utc_ms("2026-02-17T23:59:59Z")?;
        let as_of_ms = parse_rfc3339_utc_ms("2026-12-06T23:59:59Z")?;
        let mnav = vec![CorporateTreasuryDailyMnavRecord {
            key: crate::dataset_series::CorporateTreasuryDailyKey {
                entity_id: String::from("mstr-strategy"),
                date_utc: String::from("2026-03-10"),
            },
            released_at_ms: parse_rfc3339_utc_ms("2026-03-10T22:00:00Z")?,
            equity_market_open: true,
            equity_close_usd: Some(200.0),
            diluted_market_cap_usd: Some(1.0e10),
            gross_mnav_multiple: None,
            net_ltv_ratio: None,
            disclosed_btc_sales_btc_per_day: None,
        }];
        let eval_meta = [("2026-03-10", 1.0, [1.0; 3])];
        let hc_sale = BTreeMap::new();
        let ent = evaluate_treasury_entity_from_records(
            "mstr-strategy",
            String::from("0001050446"),
            0.7,
            0.65,
            0.85,
            &eval_meta,
            &mnav,
            &[],
            &[],
            &hc_sale,
            &policy,
            origin_ms,
            as_of_ms,
            "2026-03-10",
            "2026-03-10",
        )?;
        assert_eq!(ent.open_equity_sessions, 1);
        assert_eq!(ent.closed_equity_days, 0);
        assert_eq!(ent.observed_gross_mnav_open_sessions, 0);
        assert_eq!(ent.missing_open_session_gross_mnav_count, 1);
        assert_eq!(ent.hindcast_gross_mnav_comparison.pair_count, 0);
        assert_eq!(ent.hindcast_gross_mnav_comparison.quantile_scores, None);
        assert_eq!(ent.hindcast_gross_mnav_comparison.point_rmse, None);
        assert_eq!(ent.hindcast_gross_mnav_comparison.mean_signed_error, None);
        assert_eq!(ent.hindcast_gross_mnav_comparison.newey_west_mse_se, None);
        assert_eq!(
            ent.hindcast_gross_mnav_comparison
                .stationary_bootstrap_mse_se,
            None
        );

        // Also verify 3 open sessions (2 observed + 1 missing mNAV) skips cadence SEs rather than gap-compressing.
        let mnav_3 = vec![
            CorporateTreasuryDailyMnavRecord {
                key: crate::dataset_series::CorporateTreasuryDailyKey {
                    entity_id: String::from("mstr-strategy"),
                    date_utc: String::from("2026-03-09"),
                },
                released_at_ms: parse_rfc3339_utc_ms("2026-03-09T22:00:00Z")?,
                equity_market_open: true,
                equity_close_usd: Some(200.0),
                diluted_market_cap_usd: Some(1.0e10),
                gross_mnav_multiple: Some(0.9),
                net_ltv_ratio: Some(0.1),
                disclosed_btc_sales_btc_per_day: None,
            },
            mnav[0].clone(),
            CorporateTreasuryDailyMnavRecord {
                key: crate::dataset_series::CorporateTreasuryDailyKey {
                    entity_id: String::from("mstr-strategy"),
                    date_utc: String::from("2026-03-11"),
                },
                released_at_ms: parse_rfc3339_utc_ms("2026-03-11T22:00:00Z")?,
                equity_market_open: true,
                equity_close_usd: Some(200.0),
                diluted_market_cap_usd: Some(1.0e10),
                gross_mnav_multiple: Some(0.95),
                net_ltv_ratio: Some(0.1),
                disclosed_btc_sales_btc_per_day: None,
            },
        ];
        let eval_meta_3 = [
            ("2026-03-09", 0.9, [0.9; 3]),
            ("2026-03-10", 1.0, [1.0; 3]),
            ("2026-03-11", 0.95, [0.95; 3]),
        ];
        let ent3 = evaluate_treasury_entity_from_records(
            "mstr-strategy",
            String::from("0001050446"),
            0.7,
            0.65,
            0.85,
            &eval_meta_3,
            &mnav_3,
            &[],
            &[],
            &hc_sale,
            &policy,
            origin_ms,
            as_of_ms,
            "2026-03-09",
            "2026-03-11",
        )?;
        assert_eq!(ent3.open_equity_sessions, 3);
        assert_eq!(ent3.closed_equity_days, 0);
        assert_eq!(ent3.observed_gross_mnav_open_sessions, 2);
        assert_eq!(ent3.missing_open_session_gross_mnav_count, 1);
        assert_eq!(ent3.hindcast_gross_mnav_comparison.pair_count, 2);
        assert_eq!(ent3.hindcast_gross_mnav_comparison.newey_west_mse_se, None);
        assert_eq!(
            ent3.hindcast_gross_mnav_comparison
                .stationary_bootstrap_mse_se,
            None
        );
        Ok(())
    }

    #[test]
    fn p2_3_cftc_zero_observation_intervals_excluded_from_classification() -> TestResult {
        let policy = sample_policy();
        let origin_ms = parse_rfc3339_utc_ms("2026-02-17T23:59:59Z")?;
        let as_of_ms = parse_rfc3339_utc_ms("2026-12-06T23:59:59Z")?;

        // Pre-only gap: eligible_pre == 0, eligible_in > 0.
        let eval_pre_gap = vec![sample_flow(
            "2026-03-23",
            "2026-03-23T23:30:00Z",
            CmeObservationStatus::Observed,
            Some(3.0),
        )?];
        let cftc = vec![sample_cftc_release(
            "2026-03-17",
            "2026-03-24",
            "2026-03-27T19:30:00Z",
            -500.0,
        )?];
        let meta_pre = [("2026-03-23", 4.0, [4.0; 3])];
        let cme_pre_gap = evaluate_cme_basis_from_records(
            4.5,
            &meta_pre,
            &[],
            &eval_pre_gap,
            &cftc,
            &policy,
            origin_ms,
            as_of_ms,
            "2026-03-23",
            "2026-03-24",
        )?;
        assert_eq!(cme_pre_gap.excluded_unobserved_pre_intervals, 1);
        assert_eq!(cme_pre_gap.excluded_unobserved_nowcast_intervals, 0);
        assert_eq!(
            cme_pre_gap.cftc_intervals[0].eligible_pre_interval_cme_sessions,
            0
        );
        assert_eq!(
            cme_pre_gap.cftc_intervals[0].pre_interval_hurdle_breach,
            None
        );
        assert_eq!(
            cme_pre_gap.cftc_intervals[0].eligible_in_interval_pre_release_cme_sessions,
            1
        );
        assert_eq!(
            cme_pre_gap.cftc_intervals[0].in_interval_pre_release_hurdle_breach,
            Some(true)
        );
        assert_eq!(
            cme_pre_gap
                .pre_interval_contraction_classification
                .sample_count,
            0
        );
        assert_eq!(
            cme_pre_gap
                .in_interval_nowcast_contraction_classification
                .sample_count,
            1
        );

        // Nowcast-only gap: eligible_pre > 0, eligible_in == 0.
        let cal_nowcast_gap = vec![sample_flow(
            "2026-03-17",
            "2026-03-17T23:30:00Z",
            CmeObservationStatus::Observed,
            Some(6.0),
        )?];
        let eval_nowcast_gap = vec![sample_flow(
            "2026-03-23",
            "2026-03-23T23:30:00Z",
            CmeObservationStatus::UnarchivedExpiryRoll,
            None,
        )?];
        let meta_nc = [("2026-03-23", 4.0, [4.0; 3])];
        let cme_nc_gap = evaluate_cme_basis_from_records(
            4.5,
            &meta_nc,
            &cal_nowcast_gap,
            &eval_nowcast_gap,
            &cftc,
            &policy,
            parse_rfc3339_utc_ms("2026-03-17T23:59:59Z")?,
            as_of_ms,
            "2026-03-23",
            "2026-03-24",
        )?;
        assert_eq!(cme_nc_gap.excluded_unobserved_pre_intervals, 0);
        assert_eq!(cme_nc_gap.excluded_unobserved_nowcast_intervals, 1);
        assert_eq!(
            cme_nc_gap.cftc_intervals[0].eligible_pre_interval_cme_sessions,
            1
        );
        assert_eq!(
            cme_nc_gap.cftc_intervals[0].pre_interval_hurdle_breach,
            Some(false)
        );
        assert_eq!(
            cme_nc_gap.cftc_intervals[0].eligible_in_interval_pre_release_cme_sessions,
            0
        );
        assert_eq!(
            cme_nc_gap.cftc_intervals[0].in_interval_pre_release_hurdle_breach,
            None
        );
        assert_eq!(
            cme_nc_gap
                .pre_interval_contraction_classification
                .sample_count,
            1
        );
        assert_eq!(
            cme_nc_gap
                .in_interval_nowcast_contraction_classification
                .sample_count,
            0
        );
        Ok(())
    }

    #[test]
    fn p2_4_non_approved_deletion_notice_not_classified_as_approved() -> TestResult {
        let policy = sample_policy();
        let origin_ms = parse_rfc3339_utc_ms("2026-02-17T23:59:59Z")?;
        let as_of_ms = parse_rfc3339_utc_ms("2026-12-06T23:59:59Z")?;
        let mnav = vec![CorporateTreasuryDailyMnavRecord {
            key: crate::dataset_series::CorporateTreasuryDailyKey {
                entity_id: String::from("mstr-strategy"),
                date_utc: String::from("2026-11-12"),
            },
            released_at_ms: parse_rfc3339_utc_ms("2026-11-12T22:00:00Z")?,
            equity_market_open: true,
            equity_close_usd: Some(200.0),
            diluted_market_cap_usd: Some(1.0e10),
            gross_mnav_multiple: Some(0.95),
            net_ltv_ratio: Some(0.1),
            disclosed_btc_sales_btc_per_day: None,
        }];
        let withdrawn = TreasuryIndexEvent {
            entity_id: String::from("mstr-strategy"),
            index_provider: String::from("MSCI"),
            event_type: String::from("deletion-proposal-withdrawn"),
            announcement_ms: parse_rfc3339_utc_ms("2026-11-11T22:23:00Z")?,
            effective_ms: Some(parse_rfc3339_utc_ms("2026-11-30T21:00:00Z")?),
            released_at_ms: parse_rfc3339_utc_ms("2026-11-11T22:23:00Z")?,
            primary_source_uri: String::from("https://example.org/notice"),
            threshold_rule: String::from("proposal withdrawn"),
            assumed_passive_outflow_usd: None,
        };
        let eval_meta = [("2026-11-12", 0.95, [0.95; 3])];
        let hc_sale = BTreeMap::new();
        let ent = evaluate_treasury_entity_from_records(
            "mstr-strategy",
            String::from("0001050446"),
            0.7,
            0.65,
            0.85,
            &eval_meta,
            &mnav,
            &[&withdrawn],
            &[],
            &hc_sale,
            &policy,
            origin_ms,
            as_of_ms,
            "2026-11-12",
            "2026-11-12",
        )?;
        assert_eq!(ent.daily_records[0].known_index_events_count, 1);
        assert!(!ent.daily_records[0].pending_approved_deletion);
        assert!(!ent.daily_records[0].effective_approved_deletion);

        // Now include the explicitly approved event type and confirm pending_approved_deletion is true.
        let approved = TreasuryIndexEvent {
            event_type: String::from("msci-global-standard-index-deletion"),
            ..withdrawn.clone()
        };
        let ent2 = evaluate_treasury_entity_from_records(
            "mstr-strategy",
            String::from("0001050446"),
            0.7,
            0.65,
            0.85,
            &eval_meta,
            &mnav,
            &[&withdrawn, &approved],
            &[],
            &hc_sale,
            &policy,
            origin_ms,
            as_of_ms,
            "2026-11-12",
            "2026-11-12",
        )?;
        assert_eq!(ent2.daily_records[0].known_index_events_count, 2);
        assert!(ent2.daily_records[0].pending_approved_deletion);
        assert!(!ent2.daily_records[0].effective_approved_deletion);
        let now = mnav[0].released_at_ms;
        let effective = TreasuryIndexEvent {
            released_at_ms: now,
            effective_ms: Some(now),
            assumed_passive_outflow_usd: Some(40.0),
            ..approved.clone()
        };
        let pending = TreasuryIndexEvent {
            announcement_ms: now,
            released_at_ms: now,
            assumed_passive_outflow_usd: Some(30.0),
            ..approved.clone()
        };
        let future = TreasuryIndexEvent {
            released_at_ms: now + 1,
            assumed_passive_outflow_usd: Some(50.0),
            ..approved
        };
        let result = evaluate_treasury_entity_from_records(
            "mstr-strategy",
            "0001050446".into(),
            0.7,
            0.65,
            0.85,
            &eval_meta,
            &mnav,
            &[&effective, &pending, &future],
            &[],
            &hc_sale,
            &policy,
            origin_ms,
            as_of_ms,
            "2026-11-12",
            "2026-11-12",
        )?;
        let record = &result.daily_records[0];
        assert_eq!(record.known_index_events_count, 2);
        assert!(record.pending_approved_deletion && record.effective_approved_deletion);
        assert_eq!(record.max_known_assumed_passive_outflow_usd, Some(40.0));
        Ok(())
    }

    #[test]
    fn p2_5_warmup_parity_mismatch_covers_missing_late_and_one_ulp() -> TestResult {
        let start_day = parse_utc_civil_day("2026-02-18").ok_or("bad date")?;
        let origin_ms = parse_rfc3339_utc_ms("2026-02-17T23:59:59Z")?;
        let base_rec = BtcSpotAndAiIndexRecord {
            date_utc: String::from("2026-02-17"),
            btc_observation_ms: origin_ms,
            ai_observation_ms: None,
            released_at_ms: origin_ms,
            btc_open_usd: 70_000.0,
            btc_high_usd: 70_000.0,
            btc_low_usd: 70_000.0,
            btc_close_usd: 70_000.0,
            btc_log_return: Some(0.0),
            btc_spot_adv_usd: 1.0e9,
            btc_trading_halt_flag: false,
            ai_market_open: true,
            ai_index_close: Some(100.0),
            ai_index_log_return: Some(0.0),
            ai_constituent_count: Some(5),
        };
        let mut cal = BTreeMap::new();
        let mut eval = BTreeMap::new();
        cal.insert("2026-02-17", &base_rec);
        eval.insert("2026-02-17", &base_rec);
        assert_eq!(
            verify_etf_warmup_parity(&cal, &eval, start_day, 1, origin_ms)?.len(),
            1
        );

        // Missing warm-up date.
        let empty: BTreeMap<&str, &BtcSpotAndAiIndexRecord> = BTreeMap::new();
        assert!(matches!(
            verify_etf_warmup_parity(&empty, &eval, start_day, 1, origin_ms),
            Err(EarlyWarningError::WarmupParityMismatch { .. })
        ));
        assert!(matches!(
            verify_etf_warmup_parity(&cal, &empty, start_day, 1, origin_ms),
            Err(EarlyWarningError::WarmupParityMismatch { .. })
        ));

        // Late released_at_ms > origin_cutoff_ms.
        let late_rec = BtcSpotAndAiIndexRecord {
            released_at_ms: origin_ms + 1,
            ..base_rec.clone()
        };
        let mut cal_late = BTreeMap::new();
        cal_late.insert("2026-02-17", &late_rec);
        assert!(matches!(
            verify_etf_warmup_parity(&cal_late, &eval, start_day, 1, origin_ms),
            Err(EarlyWarningError::WarmupParityMismatch { .. })
        ));

        // 1-ULP btc_close_usd difference.
        let one_ulp = BtcSpotAndAiIndexRecord {
            btc_close_usd: f64::from_bits(base_rec.btc_close_usd.to_bits() + 1),
            ..base_rec.clone()
        };
        let mut eval_ulp = BTreeMap::new();
        eval_ulp.insert("2026-02-17", &one_ulp);
        assert!(matches!(
            verify_etf_warmup_parity(&cal, &eval_ulp, start_day, 1, origin_ms),
            Err(EarlyWarningError::WarmupParityMismatch { .. })
        ));
        Ok(())
    }

    #[test]
    fn d2_p2_1_late_etf_flow_suppresses_operational_momentum_warning_and_forward_tp() -> TestResult
    {
        let mut policy = sample_policy();
        policy.etf_forward_horizon_sessions = 1;
        policy.etf_negative_momentum_warning_threshold = 0.05;
        policy.etf_acute_outflow_event_btc = 3_000.0;

        let make_spot = |date: &str,
                         close: f64,
                         rel: &str|
         -> Result<BtcSpotAndAiIndexRecord, Box<dyn std::error::Error>> {
            let obs_ms = parse_rfc3339_utc_ms(rel)?;
            Ok(BtcSpotAndAiIndexRecord {
                date_utc: String::from(date),
                btc_observation_ms: obs_ms,
                ai_observation_ms: None,
                released_at_ms: obs_ms,
                btc_open_usd: close,
                btc_high_usd: close,
                btc_low_usd: close,
                btc_close_usd: close,
                btc_log_return: Some(0.0),
                btc_spot_adv_usd: 1.0e9,
                btc_trading_halt_flag: false,
                ai_market_open: true,
                ai_index_close: Some(100.0),
                ai_index_log_return: Some(0.0),
                ai_constituent_count: Some(5),
            })
        };

        // Day 0 (2026-03-09) warm-up price 100k; Day 1 (2026-03-10) drops to 90k (neg_mom = ln(10/9) ~= 0.1054 >= 0.05);
        // Day 2 (2026-03-11) acute outflow (-3500 BTC) within 1-session forward horizon; Day 3 (2026-03-12) quiet open session.
        let s_d1 = make_spot("2026-03-10", 90_000.0, "2026-03-10T22:00:00Z")?;
        let s_d2 = make_spot("2026-03-11", 92_000.0, "2026-03-11T22:00:00Z")?;
        let s_d3 = make_spot("2026-03-12", 95_000.0, "2026-03-12T22:00:00Z")?;

        let mut price_by_day = BTreeMap::new();
        price_by_day.insert(
            parse_utc_civil_day("2026-03-09").ok_or("bad date")?,
            100_000.0,
        );
        price_by_day.insert(
            parse_utc_civil_day("2026-03-10").ok_or("bad date")?,
            90_000.0,
        );
        price_by_day.insert(
            parse_utc_civil_day("2026-03-11").ok_or("bad date")?,
            92_000.0,
        );
        price_by_day.insert(
            parse_utc_civil_day("2026-03-12").ok_or("bad date")?,
            95_000.0,
        );

        let mut spot_map = BTreeMap::new();
        spot_map.insert("2026-03-10", &s_d1);
        spot_map.insert("2026-03-11", &s_d2);
        spot_map.insert("2026-03-12", &s_d3);

        let f_d1_ontime = EtfAndCmeFlowRecord {
            etf_net_flow_btc: Some(100.0),
            ..sample_flow(
                "2026-03-10",
                "2026-03-10T22:00:00Z",
                CmeObservationStatus::Observed,
                Some(6.0),
            )?
        };
        let f_d1_late = EtfAndCmeFlowRecord {
            released_at_ms: parse_rfc3339_utc_ms("2026-03-11T00:01:00Z")?,
            ..f_d1_ontime.clone()
        };
        let f_d2_acute = EtfAndCmeFlowRecord {
            etf_net_flow_btc: Some(-3_500.0),
            ..sample_flow(
                "2026-03-11",
                "2026-03-11T22:00:00Z",
                CmeObservationStatus::Observed,
                Some(6.0),
            )?
        };
        let f_d3_quiet = EtfAndCmeFlowRecord {
            etf_net_flow_btc: Some(0.0),
            ..sample_flow(
                "2026-03-12",
                "2026-03-12T22:00:00Z",
                CmeObservationStatus::Observed,
                Some(6.0),
            )?
        };

        let eval_daily_inputs = [
            ("2026-03-10", 0.0, [0.0; 3]),
            ("2026-03-11", 3_500.0, [3_500.0; 3]),
            ("2026-03-12", 0.0, [0.0; 3]),
        ];

        let mut flows_ontime = BTreeMap::new();
        flows_ontime.insert("2026-03-10", &f_d1_ontime);
        flows_ontime.insert("2026-03-11", &f_d2_acute);
        flows_ontime.insert("2026-03-12", &f_d3_quiet);

        let mut flows_late = flows_ontime.clone();
        flows_late.insert("2026-03-10", &f_d1_late);

        let ontime = evaluate_etf_cascade_from_records(
            1,
            1,
            &price_by_day,
            &eval_daily_inputs,
            &spot_map,
            &flows_ontime,
            &policy,
        )?;
        let late = evaluate_etf_cascade_from_records(
            1,
            1,
            &price_by_day,
            &eval_daily_inputs,
            &spot_map,
            &flows_late,
            &policy,
        )?;

        let mut exact = policy.clone();
        exact.etf_negative_momentum_warning_threshold = -libm::log(0.9);
        exact.etf_acute_outflow_event_btc = 3500.0;
        let edge = evaluate_etf_cascade_from_records(
            1,
            1,
            &price_by_day,
            &eval_daily_inputs,
            &spot_map,
            &flows_ontime,
            &exact,
        )?;
        assert!(edge.daily_records[0].momentum_warning_active);
        assert_eq!(
            edge.daily_records[0].trailing_btc_log_return,
            libm::log(0.9)
        );
        assert_eq!(edge.daily_records[1].acute_outflow_event, Some(true));
        assert!(!edge.daily_records[1].zero_threshold_hazard_active);
        assert_eq!(edge.daily_records[2].net_outflow_event, Some(false));
        let mut missing = f_d1_ontime.clone();
        missing.etf_net_flow_btc = None;
        let mut no_value = flows_ontime.clone();
        no_value.insert("2026-03-10", &missing);
        for (prices, spots, flows) in [
            (&price_by_day, &spot_map, &no_value),
            (&BTreeMap::new(), &spot_map, &flows_ontime),
            (&price_by_day, &BTreeMap::new(), &flows_ontime),
            (&price_by_day, &spot_map, &BTreeMap::new()),
        ] {
            assert!(matches!(
                evaluate_etf_cascade_from_records(
                    1,
                    1,
                    prices,
                    &eval_daily_inputs,
                    spots,
                    flows,
                    &exact
                ),
                Err(EarlyWarningError::MissingObservation { .. })
            ));
        }
        assert_eq!(ontime.late_after_day_close_count, 0);
        assert!(ontime.daily_records[0].available_at_day_close);
        assert!(ontime.daily_records[0].momentum_warning_active);
        assert!(ontime.daily_records[0].zero_threshold_hazard_active);
        assert_eq!(
            ontime
                .forward_session_acute_outflow_evaluation
                .classification
                .true_positives,
            1
        );
        assert_eq!(
            ontime
                .forward_session_acute_outflow_evaluation
                .classification
                .false_negatives,
            0
        );

        assert_eq!(late.late_after_day_close_count, 1);
        assert!(!late.daily_records[0].available_at_day_close);
        assert!(!late.daily_records[0].momentum_warning_active);
        assert!(!late.daily_records[0].zero_threshold_hazard_active);
        // Raw price momentum and retrospective realized outflow flags stay intact.
        assert_eq!(
            late.daily_records[0].trailing_btc_log_return.to_bits(),
            ontime.daily_records[0].trailing_btc_log_return.to_bits()
        );
        assert_eq!(
            late.daily_records[0].negative_momentum_signal.to_bits(),
            ontime.daily_records[0].negative_momentum_signal.to_bits()
        );
        assert_eq!(late.daily_records[1].net_outflow_event, Some(true));
        assert_eq!(late.daily_records[1].acute_outflow_event, Some(true));
        assert_eq!(
            late.forward_session_acute_outflow_evaluation
                .classification
                .true_positives,
            0
        );
        assert_eq!(
            late.forward_session_acute_outflow_evaluation
                .classification
                .false_negatives,
            1
        );
        assert_eq!(
            late.forward_session_acute_outflow_evaluation
                .classification
                .true_positives
                + 1,
            ontime
                .forward_session_acute_outflow_evaluation
                .classification
                .true_positives
        );
        assert_eq!(
            late.forward_session_acute_outflow_evaluation
                .classification
                .false_negatives,
            ontime
                .forward_session_acute_outflow_evaluation
                .classification
                .false_negatives
                + 1
        );
        Ok(())
    }

    #[test]
    fn d2_p2_2_zero_pairs_vs_nonempty_exact_fit_point_scores() -> TestResult {
        let policy = sample_policy();
        let closed_only = [("2026-03-08", false, None)];
        let zero_cmp = build_session_quantile_comparison(
            &closed_only,
            policy.newey_west_max_lag,
            policy.stationary_bootstrap,
            "test.zero_pairs",
        )?;
        assert_eq!(zero_cmp.pair_count, 0);
        assert_eq!(zero_cmp.quantile_scores, None);
        assert_eq!(zero_cmp.point_rmse, None);
        assert_eq!(zero_cmp.mean_signed_error, None);
        assert_eq!(zero_cmp.spearman_rank_agreement, None);
        assert_eq!(zero_cmp.newey_west_mse_se, None);
        assert_eq!(zero_cmp.stationary_bootstrap_mse_se, None);

        let exact_slots = [
            (
                "2026-03-09",
                true,
                Some(ForecastPair {
                    observed: 10.0,
                    point: 10.0,
                    quantiles: [10.0; 3],
                }),
            ),
            (
                "2026-03-10",
                true,
                Some(ForecastPair {
                    observed: 20.0,
                    point: 20.0,
                    quantiles: [20.0; 3],
                }),
            ),
        ];
        let exact_cmp = build_session_quantile_comparison(
            &exact_slots,
            policy.newey_west_max_lag,
            policy.stationary_bootstrap,
            "test.exact_fit",
        )?;
        assert_eq!(exact_cmp.pair_count, 2);
        assert!(exact_cmp.quantile_scores.is_some());
        assert_eq!(exact_cmp.point_rmse, Some(0.0));
        assert_eq!(exact_cmp.mean_signed_error, Some(0.0));

        let daily_exact = build_daily_point_comparison(
            &["2026-03-09", "2026-03-10"],
            &[(10.0, 10.0), (20.0, 20.0)],
            policy.newey_west_max_lag,
            policy.stationary_bootstrap,
            "test.daily_exact_fit",
        )?;
        assert_eq!(daily_exact.pair_count, 2);
        assert_eq!(daily_exact.point_rmse, Some(0.0));
        assert_eq!(daily_exact.mean_signed_error, Some(0.0));

        // Verify Sha256Stream seal distinguishes None from Some(0.0).
        let zero_with_fake_zero = ContinuousSeriesComparison {
            point_rmse: Some(0.0),
            mean_signed_error: Some(0.0),
            ..zero_cmp
        };
        let mut h_none = Sha256Stream::new();
        hash_series_comparison(&mut h_none, &zero_cmp);
        let mut h_some_zero = Sha256Stream::new();
        hash_series_comparison(&mut h_some_zero, &zero_with_fake_zero);
        assert_ne!(h_none.finalize_hex(), h_some_zero.finalize_hex());

        verify_series_comparison_floats_finite(&zero_cmp, "test.zero_pairs")?;
        verify_series_comparison_floats_finite(&exact_cmp, "test.exact_fit")?;
        Ok(())
    }

    #[test]
    fn error_messages_identify_both_ciks_and_wrapped_causes() -> TestResult {
        use EarlyWarningError as E;
        let mismatch = E::TreasuryEntityCikMismatch {
            entity_id: "firm".into(),
            policy_cik: "0000000001".into(),
            expected_cik: Some("0000000002".into()),
            detail: "wrong issuer".into(),
        };
        assert_eq!(
            mismatch.to_string(),
            r#"treasury entity/CIK mismatch for `firm` (policy_cik=`0000000001`, expected_cik=Some("0000000002")): wrong issuer"#
        );
        for (error, domain) in [
            (
                E::Dataset(DatasetError::InvalidVerificationPolicy),
                "dataset",
            ),
            (E::Consensus(ConsensusError::InvalidHex), "consensus"),
            (
                E::Cadence(crate::cadence::CadenceError::TooFewObservations),
                "cadence",
            ),
            (E::Scoring(ScoringError::Empty), "scoring"),
            (E::Rank(RankError { index: 7 }), "rank"),
            (E::Inference(InferenceError::InvalidLag), "inference"),
            (
                E::Scorecard(ScorecardError::InvalidPolicy {
                    detail: "bad alpha".into(),
                }),
                "scorecard",
            ),
        ] {
            let cause = std::error::Error::source(&error).ok_or("missing cause")?;
            assert_eq!(error.to_string(), format!("{domain} error: {cause}"));
        }
        Ok(())
    }

    #[test]
    fn warning_policy_accepts_only_the_declared_float_intervals() -> TestResult {
        let tiny = f64::from_bits(1);
        let below_one = 1.0_f64.next_down();
        macro_rules! interval {
            ($field:ident, $min:expr, $max:expr) => {{
                let mut p = sample_policy();
                let (min, max): (f64,f64) = ($min, $max);
                for valid in [min, max] {
                    p.$field = valid;
                    p.validate()?;
                }
                for bad in [min.next_down(), max.next_up(), -tiny, f64::NAN, f64::NEG_INFINITY, f64::INFINITY] {
                    p.$field = bad;
                    assert!(matches!(p.validate(), Err(EarlyWarningError::InvalidPolicy { detail }) if detail.starts_with(stringify!($field))), "{}: {bad}", stringify!($field));
                }
            }};
        }
        interval!(min_sub_marginal_fleet_share_warning, tiny, 1.0);
        interval!(hashrate_retreat_phi_threshold, tiny, below_one);
        interval!(daily_phi_dilation_warning_threshold, tiny, below_one);
        interval!(epoch_dilation_event_threshold, 1.0_f64.next_up(), f64::MAX);
        interval!(etf_negative_momentum_warning_threshold, 0.0, f64::MAX);
        interval!(etf_acute_outflow_event_btc, tiny, f64::MAX);
        interval!(cme_acute_oi_unwind_btc, tiny, f64::MAX);
        interval!(mnav_parity_warning_threshold, tiny, f64::MAX);
        interval!(acute_btc_daily_drop_log_threshold, tiny, f64::MAX);
        interval!(binomial_confidence_alpha, tiny, below_one);
        interval!(binomial_ci_abs_tol, tiny, MAX_BINOMIAL_CI_ABS_TOL);
        Ok(())
    }

    #[test]
    fn single_trial_exact_intervals_distinguish_zero_hits_from_absent_classes() -> TestResult {
        let classify = |pairs: &[(bool, bool)]| compute_binary_classification(pairs, 0.25, 1e-9, 1);
        let empty = classify(&[])?;
        assert_eq!(empty.sample_count, 0);
        assert_eq!(empty.hit_rate_clopper_pearson_ci, None);
        assert_eq!(empty.false_alarm_clopper_pearson_ci, None);
        assert_eq!(empty.precision, None);
        assert!(matches!(
            clopper_pearson_binomial_ci(0, 0, 0.25, 1e-9, 1),
            Err(ScorecardError::BinomialDomain { .. })
        ));
        for warning in [false, true] {
            let positive = classify(&[(warning, true)])?;
            let negative = classify(&[(warning, false)])?;
            assert_eq!(positive.false_alarm_clopper_pearson_ci, None);
            assert_eq!(negative.hit_rate_clopper_pearson_ci, None);
            assert_eq!(positive.precision, warning.then_some(1.0));
            assert_eq!(negative.precision, warning.then_some(0.0));
            let (lo, hi) = positive
                .hit_rate_clopper_pearson_ci
                .ok_or("absent interval")?;
            assert_eq!(negative.false_alarm_clopper_pearson_ci, Some((lo, hi)));
            // With n = 1 the nontrivial bound is alpha/2 or 1 - alpha/2.
            if warning {
                assert_eq!(hi, 1.0);
                assert!((0.125 - 1e-9..=0.125).contains(&lo));
            } else {
                assert_eq!(lo, 0.0);
                assert!((0.875..=0.875 + 1e-9).contains(&hi));
            }
        }
        Ok(())
    }

    #[test]
    fn all_censored_and_origin_only_episodes_have_no_verifiable_rate() -> TestResult {
        for n in 0..=2 {
            let data = vec![true; n];
            let horizon = compute_uncensored_forward_horizon(&data, &data, 2, 0.05, 1e-9, 1)?;
            assert_eq!(horizon.total_observations, n);
            assert_eq!(horizon.right_censored_tail_excluded, n);
            assert_eq!(horizon.classification.sample_count, 0);
            let onset = compute_episode_onset_lead(&data, &data, 1)?;
            assert_eq!(onset.total_episode_onsets, usize::from(n > 0));
            assert_eq!(onset.verifiable_post_origin_onsets, 0);
            assert_eq!(onset.onset_recall, None);
            assert_eq!(onset.min_earliest_lead_steps, None);
            assert_eq!(onset.max_earliest_lead_steps, None);
        }
        let warnings = [true, false, true];
        let events = [false, false, true];
        for (steps, expected) in [(1, 0), (2, 1), (3, 1)] {
            let onset = compute_episode_onset_lead(&warnings, &events, steps)?;
            assert_eq!(onset.warned_onsets, expected);
            assert_eq!(onset.onset_recall, Some(expected as f64));
            assert_eq!(onset.min_earliest_lead_steps, (expected == 1).then_some(2));
        }
        Ok(())
    }

    #[test]
    fn report_checks_every_optional_rate_and_quantile_component() -> TestResult {
        let c = compute_binary_classification(&[(true, true), (false, false)], 0.05, 1e-9, 1)?;
        verify_classification_floats_finite(&c, "rates")?;
        macro_rules! reject_metric {
            ($base:expr, $check:ident, $field:ident, $bad:expr) => {{
                let mut changed = $base;
                changed.$field = Some($bad);
                assert!(matches!($check(&changed, "test"), Err(EarlyWarningError::NonFiniteMetric {context, detail}) if context == "test" && detail.starts_with(stringify!($field))));
            }};
        }
        reject_metric!(
            c,
            verify_classification_floats_finite,
            hit_rate_recall,
            f64::NAN
        );
        reject_metric!(
            c,
            verify_classification_floats_finite,
            false_alarm_rate,
            f64::INFINITY
        );
        reject_metric!(
            c,
            verify_classification_floats_finite,
            precision,
            f64::NEG_INFINITY
        );
        reject_metric!(
            c,
            verify_classification_floats_finite,
            hanssen_kuipers_skill_score,
            f64::NAN
        );
        for pair in [(f64::NAN, 1.0), (0.0, f64::INFINITY)] {
            reject_metric!(
                c,
                verify_classification_floats_finite,
                hit_rate_clopper_pearson_ci,
                pair
            );
            reject_metric!(
                c,
                verify_classification_floats_finite,
                false_alarm_clopper_pearson_ci,
                pair
            );
        }
        let mut s = build_daily_point_comparison(
            &["2026-03-10"],
            &[(1.0, 1.0)],
            0,
            sample_policy().stationary_bootstrap,
            "daily",
        )?;
        verify_series_comparison_floats_finite(&s, "daily")?;
        reject_metric!(
            s,
            verify_series_comparison_floats_finite,
            point_rmse,
            f64::NAN
        );
        reject_metric!(
            s,
            verify_series_comparison_floats_finite,
            mean_signed_error,
            f64::INFINITY
        );
        reject_metric!(
            s,
            verify_series_comparison_floats_finite,
            spearman_rank_agreement,
            f64::NAN
        );
        reject_metric!(
            s,
            verify_series_comparison_floats_finite,
            newey_west_mse_se,
            f64::NAN
        );
        reject_metric!(
            s,
            verify_series_comparison_floats_finite,
            stationary_bootstrap_mse_se,
            f64::NAN
        );
        let scores = ForecastScores {
            count: 1,
            rmse: 0.0,
            mean_pinball: [0.0; 3],
            exceedance: [0.0; 3],
        };
        reject_metric!(
            s,
            verify_series_comparison_floats_finite,
            quantile_scores,
            ForecastScores {
                rmse: f64::NAN,
                ..scores
            }
        );
        for i in 0..3 {
            for field in ["mean_pinball", "exceedance"] {
                let mut bad = scores;
                if field == "mean_pinball" {
                    bad.mean_pinball[i] = f64::NAN;
                } else {
                    bad.exceedance[i] = f64::INFINITY;
                }
                s.quantile_scores = Some(bad);
                assert!(
                    matches!(verify_series_comparison_floats_finite(&s, "daily"), Err(EarlyWarningError::NonFiniteMetric {detail,..}) if detail.starts_with(&format!("quantile_scores.{field}[{i}]")))
                );
            }
        }
        Ok(())
    }

    #[test]
    fn etf_day_close_and_threshold_ties_are_inclusive_except_zero_hazard() -> TestResult {
        let date = "2026-03-10";
        let day = parse_utc_civil_day(date).ok_or("invalid date")?;
        let close = utc_day_end_ms(date, "test")?;
        let spot = BtcSpotAndAiIndexRecord {
            date_utc: date.into(),
            btc_observation_ms: close,
            ai_observation_ms: None,
            released_at_ms: close,
            btc_open_usd: 100.0,
            btc_high_usd: 100.0,
            btc_low_usd: 100.0,
            btc_close_usd: 100.0,
            btc_log_return: Some(0.0),
            btc_spot_adv_usd: 1e9,
            btc_trading_halt_flag: false,
            ai_market_open: false,
            ai_index_close: None,
            ai_index_log_return: None,
            ai_constituent_count: None,
        };
        let mut policy = sample_policy();
        policy.etf_negative_momentum_warning_threshold = 0.0;
        policy.etf_acute_outflow_event_btc = 100.0;
        let mut flow = sample_flow(
            date,
            "2026-03-10T22:00:00Z",
            CmeObservationStatus::Observed,
            Some(4.0),
        )?;
        for (lag, threshold, amount, delay, warning, acute) in [
            (100.0, 0.0, -0.0, 0, true, false),
            (200.0, libm::log(2.0), -100.0, 0, true, true),
            (
                200.0,
                libm::log(2.0).next_up(),
                -100.0_f64.next_down(),
                0,
                false,
                false,
            ),
            (200.0, 0.0, -100.0, 1, false, true),
        ] {
            policy.etf_negative_momentum_warning_threshold = threshold;
            flow.etf_net_flow_btc = Some(amount);
            flow.released_at_ms = close + delay;
            let eval = evaluate_etf_cascade_from_records(
                1,
                1,
                &BTreeMap::from([(day - 1, lag), (day, 100.0)]),
                &[(date, 0.0, [0.0; 3])],
                &BTreeMap::from([(date, &spot)]),
                &BTreeMap::from([(date, &flow)]),
                &policy,
            )?;
            let row = &eval.daily_records[0];
            assert_eq!(row.available_at_day_close, delay == 0);
            assert_eq!(row.momentum_warning_active, warning);
            assert_eq!(row.zero_threshold_hazard_active, lag > 100.0 && delay == 0);
            assert_eq!(row.net_outflow_event, Some(amount < 0.0));
            assert_eq!(row.acute_outflow_event, Some(acute));
        }
        Ok(())
    }

    #[test]
    fn optional_seal_fields_have_independent_tags_and_little_endian_payloads() {
        let mut h = Sha256Stream::new();
        hash_opt_str(&mut h, &None);
        hash_opt_bool(&mut h, None);
        hash_opt_u32(&mut h, None);
        hash_opt_i64(&mut h, None);
        hash_opt_usize(&mut h, None);
        hash_opt_f64(&mut h, None);
        hash_opt_f64_pair(&mut h, None);
        hash_opt_str(&mut h, &Some("µ".into()));
        hash_opt_bool(&mut h, Some(false));
        hash_opt_bool(&mut h, Some(true));
        hash_opt_u32(&mut h, Some(0x0403_0201));
        hash_opt_i64(&mut h, Some(-2));
        hash_opt_usize(&mut h, Some(257));
        hash_opt_f64(&mut h, Some(-0.0));
        hash_opt_f64_pair(&mut h, Some((-1.5, 2.25)));
        let mut bytes = vec![0; 7];
        bytes.push(1);
        bytes.extend(2_u64.to_le_bytes());
        bytes.extend("µ".as_bytes());
        bytes.extend([1, 0, 1, 1, 1, 1, 2, 3, 4]);
        for value in [
            (-2_i64).to_le_bytes(),
            257_u64.to_le_bytes(),
            [0; 8],
            (-1.5_f64).to_le_bytes(),
        ] {
            bytes.push(1);
            bytes.extend(value);
        }
        bytes.extend(2.25_f64.to_le_bytes());
        assert_eq!(h.finalize_bytes(), crate::sha256::sha256_bytes(&bytes));
    }

    #[test]
    fn utc_parsing_keeps_context_and_calendar_horizons_saturate_only_at_the_lower_limit()
    -> TestResult {
        for bad in ["2026-02-29", "2000-13-01", "1970-01-01Z", ""] {
            for result in [utc_day_start_ms(bad, "slot"), utc_day_end_ms(bad, "slot")] {
                assert!(
                    matches!(result, Err(EarlyWarningError::InvalidPolicy{detail}) if detail == format!("slot: invalid UTC date `{bad}`"))
                );
            }
            assert!(matches!(
                parse_rfc3339_utc_ms(&format!("{bad}T00:00:00Z")),
                Err(EarlyWarningError::Consensus(_))
            ));
        }
        assert_eq!(parse_rfc3339_utc_ms("1969-12-31T23:59:59Z")?, -1000);
        assert_eq!(utc_day_end_ms("9999-12-31", "slot")?, 253_402_300_799_999);
        assert!(
            matches!(validate_positive_i64_horizon("days",0), Err(EarlyWarningError::InvalidPolicy{detail}) if detail=="days must be >= 1")
        );
        validate_positive_i64_horizon("days", 1)?;
        assert_eq!(
            treasury_pre_window_bounds(i64::MIN + 1, 2)?,
            (i64::MIN, i64::MIN + 1)
        );
        if let Ok(limit) = usize::try_from(i64::MAX) {
            validate_positive_i64_horizon("days", limit)?;
            assert!(
                matches!(validate_positive_i64_horizon("days",limit+1), Err(EarlyWarningError::InvalidPolicy{detail}) if detail.contains("days=") && detail.contains("signed i64"))
            );
            assert!(matches!(
                treasury_pre_window_bounds(0, limit + 1),
                Err(EarlyWarningError::InvalidPolicy { .. })
            ));
        }
        Ok(())
    }

    #[test]
    fn class_caps_are_independent_and_equal_rates_have_positive_zero_skill() -> TestResult {
        let classify = |pairs: &[(bool, bool)]| compute_binary_classification(pairs, 0.05, 1e-9, 2);
        let tied = classify(&[(true, true), (false, true), (true, false), (false, false)])?;
        assert_eq!(
            (tied.hit_rate_recall, tied.false_alarm_rate, tied.precision),
            (Some(0.5), Some(0.5), Some(0.5))
        );
        assert_eq!(tied.hanssen_kuipers_skill_score.map(f64::to_bits), Some(0));
        for event in [true, false] {
            let single = classify(&[(false, event); 2])?;
            assert_eq!(single.hit_rate_recall, event.then_some(0.0));
            assert_eq!(single.false_alarm_rate, (!event).then_some(0.0));
            assert_eq!(single.precision, None);
            assert_eq!(single.hanssen_kuipers_skill_score, None);
            assert!(matches!(
                classify(&[(true, event); 3]),
                Err(EarlyWarningError::Scorecard(_))
            ));
        }
        Ok(())
    }

    #[test]
    fn empirical_report_binds_provenance_and_optional_observations_independently() -> TestResult {
        let report = &warning_fixture()?.report;
        let policy = sample_policy();
        report.verify_seal()?;
        let check = |edit: fn(&mut EarlyWarningReport), field: &str| {
            let mut changed = report.clone();
            edit(&mut changed);
            assert_ne!(
                changed.canonical_report_digest(),
                report.seal_sha256(),
                "{field}"
            );
        };
        macro_rules! strings {
            ($($field:ident),+) => {$(check(|r| r.provenance.$field.push('!'),stringify!($field));)+};
        }
        strings!(
            scenario_id,
            config_sha256,
            schema_sha256,
            schema_version,
            dataset_manifest_path,
            dataset_manifest_sha256,
            seed_hex,
            crate_version,
            target_triple
        );
        fn toggle<T: Default>(field: &mut Option<T>) {
            *field = field.is_none().then(T::default);
        }
        macro_rules! options {
            ($r:ident => $base:expr, $($field:ident),+ $(,)?) => {$(check(|$r| toggle(&mut ($base).$field),stringify!($field));)+};
        }
        check(|r| toggle(&mut r.provenance.policy_sha256), "policy_sha256");
        options!(r => r.pillar1_hashprice_compression.daily_records[0],
            observed_realized_hashprice_usd_per_ph_day, observed_active_to_equilibrium_phi);
        options!(r => r.pillar1_hashprice_compression.hindcast_hashprice_comparison,
            point_rmse, mean_signed_error, spearman_rank_agreement, newey_west_mse_se, stationary_bootstrap_mse_se);
        check(
            |r| {
                r.pillar1_hashprice_compression
                    .hindcast_hashprice_comparison
                    .quantile_scores = Some(ForecastScores {
                    count: 1,
                    rmse: 1.0,
                    mean_pinball: [0.5; 3],
                    exceedance: [0.0; 3],
                })
            },
            "quantiles",
        );
        options!(r => r.pillar2_epoch_dilation_and_attack.daily_records[0],
            observed_active_hashrate_ehs, active_to_equilibrium_phi, throughput_dilation_factor,
            realized_block_interval_dilation, expected_confirmation_latency_seconds);
        options!(r => r.pillar2_epoch_dilation_and_attack.completed_epoch_windows[0],
            intra_epoch_min_phi, earliest_warning_lead_seconds, hindcast_realized_epoch_seconds_mean);
        check(
            |r| {
                toggle(
                    &mut r
                        .pillar2_epoch_dilation_and_attack
                        .hindcast_epoch_duration_spearman,
                )
            },
            "duration",
        );
        options!(r => r.pillar3_cascade_triggers.etf_channel.daily_records[0],
            etf_net_flow_btc, net_outflow_event, acute_outflow_event);
        options!(r => r.pillar3_cascade_triggers.cme_basis_channel.daily_records[0],
            cme_annualized_basis_pct, hurdle_breach_active, hurdle_breach_active_at_day_close, hurdle_shortfall_annual_pct);
        options!(r => r.pillar3_cascade_triggers.cme_basis_channel.cftc_intervals[0],
            pre_interval_hurdle_breach, in_interval_pre_release_hurdle_breach, in_interval_min_basis_pct, in_interval_max_hurdle_shortfall_pct);
        check(
            |r| {
                toggle(
                    &mut r
                        .pillar3_cascade_triggers
                        .cme_basis_channel
                        .shortfall_vs_unwind_spearman,
                )
            },
            "unwind",
        );
        options!(r => r.pillar3_cascade_triggers.corporate_treasury_channel.entities[0].daily_records[0],
            gross_mnav_multiple, net_ltv_ratio, covenant_mnav_breach, covenant_mnav_breach_at_day_close, parity_mnav_warning,
            net_ltv_liquidation_breach, conjunctive_engine5_mnav_and_ltv_breach, max_known_assumed_passive_outflow_usd);
        options!(r => r.pillar3_cascade_triggers.corporate_treasury_channel.entities[0].sale_windows[0],
            pre_window_min_gross_mnav, pre_window_max_net_ltv, covenant_breach_earliest_lead_days, hindcast_window_btc_sold_mean);
        options!(r => r.pillar3_cascade_triggers.corporate_treasury_channel.entities[0],
            covenant_window_recall, covenant_volume_weighted_recall, parity_volume_weighted_recall, min_observed_gross_mnav,
            min_observed_gross_mnav_date_utc, max_observed_net_ltv, max_observed_net_ltv_date_utc);
        options!(r => r.composite.daily_records[0], btc_log_return);
        options!(r => r.composite.forward_horizon_evaluation.classification,
            hit_rate_recall, hit_rate_clopper_pearson_ci, false_alarm_rate, false_alarm_clopper_pearson_ci, precision, hanssen_kuipers_skill_score);
        options!(r => r.composite.episode_onset_lead, onset_recall, min_earliest_lead_steps, max_earliest_lead_steps);
        let p1 = &report.pillar1_hashprice_compression;
        for missing in ["p2", "etf", "cme", "spot"] {
            let mut p2 = report.pillar2_epoch_dilation_and_attack.clone();
            let mut p3 = report.pillar3_cascade_triggers.clone();
            match missing {
                "p2" => p2.daily_records.clear(),
                "etf" => p3.etf_channel.daily_records.clear(),
                "cme" => p3.cme_basis_channel.daily_records.clear(),
                _ => {}
            }
            assert!(
                matches!(evaluate_composite(&policy,&BTreeMap::new(), p1,&p2,&p3),Err(EarlyWarningError::MissingObservation{context,..}) if context==format!("composite.{missing}"))
            );
        }
        Ok(())
    }

    #[test]
    fn policy_seal_binds_replay_options_and_accepts_minimum_trial_counts() -> TestResult {
        let mut policy = sample_policy();
        policy.binomial_max_trials = 1;
        policy.stationary_bootstrap.mean_block_length = 1;
        policy.stationary_bootstrap.replications = 2;
        policy.validate()?;
        let expected = policy.effective_policy_sha256();
        for field in [
            "depth",
            "share",
            "signal",
            "retarget",
            "bip54",
            "bip94",
            "difficulty",
        ] {
            let mut changed = policy.clone();
            let replay = &mut changed.consensus_replay_policy;
            match field {
                "depth" => replay.dataset_policy.max_json_depth += 1,
                "share" => replay.dataset_policy.signaling_share_abs_tol *= 2.,
                "signal" => replay.bip110_params.signal_bit += 1,
                "retarget" => replay.pow_params.no_retargeting ^= true,
                "bip54" => replay.pow_params.bip54_timewarp = None,
                "bip94" => replay.pow_params.bip94_boundary_grace_seconds = None,
                _ => replay.difficulty_rel_tol *= 2.,
            }
            assert_ne!(changed.effective_policy_sha256(), expected, "{field}");
        }
        policy.stationary_bootstrap.replications = 1;
        assert_eq!(
            policy.validate().unwrap_err().to_string(),
            "invalid early-warning policy: stationary_bootstrap.replications must be >= 2"
        );
        Ok(())
    }

    #[test]
    fn january_boundary_and_daily_loss_uncertainty() -> TestResult {
        assert_eq!(format_utc_civil_day(0), "1970-01-01");
        assert_eq!(format_utc_civil_day(-1), "1969-12-31");
        // Both absolute errors are three; the signs and price levels differ.
        let comparison = build_daily_point_comparison(
            &["2026-01-01", "2026-01-02"],
            &[(7.0, 4.0), (2.0, 5.0)],
            0,
            sample_policy().stationary_bootstrap,
            "daily",
        )?;
        assert_eq!(comparison.point_rmse, Some(3.0));
        assert_eq!(comparison.newey_west_mse_se, Some(0.0));
        assert_eq!(comparison.stationary_bootstrap_mse_se, Some(0.0));
        Ok(())
    }

    struct WarningFixture {
        root: std::path::PathBuf,
        scenario: VerifiedScenario,
        execution: HindcastExecutionPolicy,
        hindcast: Regime2HindcastReport,
        report: EarlyWarningReport,
    }

    impl WarningFixture {
        fn load() -> Result<Self, Box<dyn std::error::Error>> {
            let root = Path::new(env!("CARGO_MANIFEST_DIR"))
                .join("../../..")
                .canonicalize()?;
            let (scenario, schedule, execution) = crate::hindcast::verified_fixture()?;
            let hindcast =
                crate::hindcast::execute_regime2_hindcast(&scenario, &schedule, &execution)?;
            let report = evaluate_early_warning_indicators(
                &root,
                &scenario,
                &execution,
                &hindcast,
                &sample_policy(),
            )?;
            Ok(Self {
                root,
                scenario,
                execution,
                hindcast,
                report,
            })
        }

        fn context(&self) -> Result<VerifiedEvalContext, EarlyWarningError> {
            let r = &self.report;
            Ok(VerifiedEvalContext {
                evaluation_manifest_sha256: r.evaluation_manifest_sha256.clone(),
                cftc_cot_manifest_sha256: r.cftc_cot_manifest_sha256.clone(),
                origin_cutoff_ms: parse_rfc3339_utc_ms(&r.origin_cutoff_utc)?,
                evaluation_as_of_ms: parse_rfc3339_utc_ms(&r.evaluation_as_of_utc)?,
                origin_cutoff_utc: r.origin_cutoff_utc.clone(),
                start_date_utc: r.start_date_utc.clone(),
                end_date_utc: r.end_date_utc.clone(),
            })
        }
    }

    // Share the two-path empirical replay; all synthetic edits apply to owned copies.
    fn warning_fixture() -> Result<&'static WarningFixture, Box<dyn std::error::Error>> {
        static FIXTURE: std::sync::OnceLock<Result<WarningFixture, String>> =
            std::sync::OnceLock::new();
        FIXTURE
            .get_or_init(|| WarningFixture::load().map_err(|e| e.to_string()))
            .as_ref()
            .map_err(|e| e.clone().into())
    }

    #[test]
    fn independent_calibration_pins_and_daily_schedule_checks() -> TestResult {
        let f = warning_fixture()?;
        let manifest = &f.scenario.dataset_manifest;
        for field in ["config", "digest", "cutoff"] {
            let mut scenario = f.scenario.clone();
            match field {
                "config" => scenario.config.simulation.dataset_manifest_sha256.clear(),
                "digest" => scenario.dataset_manifest.manifest_sha256.clear(),
                _ => scenario.dataset_manifest.cutoff_utc.clear(),
            }
            assert!(
                matches!(
                    verify_calibration_pins(&scenario, manifest),
                    Err(EarlyWarningError::TamperedProvenance { .. })
                ),
                "{field}"
            );
        }
        let mut hc = f.hindcast.clone();
        let prov = &f.hindcast.conditioning_provenance;
        hc.daily.truncate(1);
        assert!(matches!(
            verify_daily_span(&hc, prov),
            Err(EarlyWarningError::TamperedProvenance { detail })
                if detail.starts_with("hindcast.daily span")
        ));
        let mut day = prov.clone();
        day.end_date_utc.clone_from(&day.start_date_utc);
        verify_daily_span(&hc, &day)?;
        day.start_date_utc = "2026-02-17".into();
        assert!(matches!(
            verify_daily_span(&hc, &day),
            Err(EarlyWarningError::TamperedProvenance { .. })
        ));
        hc.daily.push(f.hindcast.daily[2].clone());
        assert!(matches!(
            verify_daily_span(&hc, prov),
            Err(EarlyWarningError::Cadence(_))
        ));
        Ok(())
    }

    #[test]
    fn experiment_boundary_rejects_each_independent_mismatch() -> TestResult {
        let f = warning_fixture()?;
        let r = &f.report;
        for field in ["calibration", "evaluation", "origin", "start", "end"] {
            let mut bound = crate::hindcast::Regime2ExperimentBoundary {
                expected_calibration_manifest_sha256: f
                    .scenario
                    .dataset_manifest
                    .manifest_sha256
                    .clone(),
                expected_evaluation_manifest_sha256: r.evaluation_manifest_sha256.clone(),
                expected_origin_cutoff_utc: r.origin_cutoff_utc.clone(),
                expected_start_date_utc: r.start_date_utc.clone(),
                expected_end_date_utc: r.end_date_utc.clone(),
            };
            match field {
                "calibration" => bound.expected_calibration_manifest_sha256.clear(),
                "evaluation" => bound.expected_evaluation_manifest_sha256.clear(),
                "origin" => bound.expected_origin_cutoff_utc.clear(),
                "start" => bound.expected_start_date_utc.clear(),
                _ => bound.expected_end_date_utc.clear(),
            }
            let mut execution = f.execution.clone();
            execution.expected_experiment_boundary = Some(bound);
            let mut hc = f.hindcast.clone();
            hc.effective_policy_sha256 = execution.effective_policy_sha256();
            assert!(
                matches!(
                    verify_provenance_and_manifests(
                        &f.root,
                        &f.scenario,
                        &execution,
                        &hc,
                        &sample_policy(),
                    ),
                    Err(EarlyWarningError::TamperedProvenance { detail })
                        if detail.starts_with("expected_experiment_boundary")
                ),
                "{field}"
            );
        }
        Ok(())
    }

    #[test]
    fn report_rejects_nonfinite_metrics_before_sealing() -> TestResult {
        let f = warning_fixture()?;
        for bad in [f64::NAN, f64::INFINITY, f64::NEG_INFINITY] {
            let mut r = f.report.clone();
            r.pillar1_hashprice_compression.cohort_ladder[0].installed_hashrate_ehs = bad;
            assert!(matches!(
                verify_all_report_floats_finite(&r),
                Err(EarlyWarningError::NonFiniteMetric { context, .. })
                    if context == "p1.cohort"
            ));
            let mut r = f.report.clone();
            r.composite.daily_records[0].btc_log_return = Some(bad);
            assert!(matches!(
                verify_all_report_floats_finite(&r),
                Err(EarlyWarningError::NonFiniteMetric { .. })
            ));
        }
        Ok(())
    }

    #[test]
    fn invalid_fleet_and_momentum_windows_fail_at_input_guards() -> TestResult {
        let f = warning_fixture()?;
        let mut scenario = f.scenario.clone();
        for value in [0.0, -1.0, f64::NAN, f64::INFINITY] {
            scenario.config.engine2_miners.cohorts.truncate(1);
            scenario.config.engine2_miners.cohorts[0].installed_hashrate_ehs = value;
            assert!(matches!(
                build_cohort_ladder(&scenario),
                Err(EarlyWarningError::NonFiniteMetric { detail, .. })
                    if detail.starts_with("total_installed_ehs=")
            ));
            scenario
                .config
                .engine5_liquidity_cascade
                .etf_momentum_window_days = value;
            assert!(matches!(
                evaluate_pillar3_etf(
                    &f.root,
                    &scenario,
                    &f.hindcast,
                    &sample_policy(),
                    &BTreeMap::new(),
                    &BTreeMap::new(),
                    &f.context()?,
                ),
                Err(EarlyWarningError::InvalidPolicy { detail })
                    if detail.starts_with("scenario etf_momentum_window_days=")
            ));
        }
        Ok(())
    }

    fn spot_row(date: &str, price: f64) -> Result<BtcSpotAndAiIndexRecord, EarlyWarningError> {
        let close = utc_day_end_ms(date, "close")?;
        Ok(BtcSpotAndAiIndexRecord {
            date_utc: date.into(),
            btc_observation_ms: close,
            ai_observation_ms: None,
            released_at_ms: close,
            btc_open_usd: price,
            btc_high_usd: price,
            btc_low_usd: price,
            btc_close_usd: price,
            btc_log_return: None,
            btc_spot_adv_usd: 1e9,
            btc_trading_halt_flag: false,
            ai_market_open: false,
            ai_index_close: None,
            ai_index_log_return: None,
            ai_constituent_count: None,
        })
    }

    const EIGHT_EHS_DIFFICULTY: f64 = 8.0 * 600.0 * 1e18 / 4_294_967_296.0;

    fn chain_row(date: &str, released_at_ms: i64, active: f64) -> DailyChainStatRecord {
        DailyChainStatRecord {
            date_utc: date.into(),
            released_at_ms,
            blocks_mined: 72,
            difficulty_close: EIGHT_EHS_DIFFICULTY,
            estimated_active_hashrate_ehs: Some(active),
            total_fee_btc: 36.0,
            inscription_fee_btc: 0.0,
            inscription_fee_share: None,
            median_feerate_sat_per_vb: None,
        }
    }

    fn mining_inputs()
    -> Result<(VerifiedScenario, Regime2HindcastReport), Box<dyn std::error::Error>> {
        let f = warning_fixture()?;
        let mut scenario = f.scenario.clone();
        let daa = &mut scenario.config.engine1_daa;
        daa.target_block_seconds = 600.0;
        daa.attacker_margin_epsilon = 0.25;
        daa.block_subsidy_btc = 2.5;
        let cohorts = &mut scenario.config.engine2_miners.cohorts;
        cohorts.truncate(3);
        // At 25 J/TH these tariffs give cutoffs of 54, 60 and 48 USD/PH/day.
        for (c, (size, tariff)) in cohorts
            .iter_mut()
            .zip([(2.0, 90.0), (4.0, 100.0), (2.0, 80.0)])
        {
            c.installed_hashrate_ehs = size;
            c.curtailment_payoff_mode = CurtailmentPayoffMode::AvoidedTariffOnly;
            c.efficiency_j_per_th = 25.0;
            c.power_tariff_usd_per_mwh = tariff;
            c.fixed_opex_usd_per_day = 0.0;
            c.debt_service_usd_per_day = 0.0;
            c.ai_hpc_revenue_usd_per_day = 0.0;
        }
        let mut hc = f.hindcast.clone();
        hc.daily.truncate(4);
        for d in &mut hc.daily {
            d.difficulty_close.point_mean = EIGHT_EHS_DIFFICULTY;
            d.blocks_mined.point_mean = 72.0;
            d.total_fee_btc.point_mean = 36.0;
            d.spot_btc_close_usd.point_mean = 1000.0;
            d.active_hashrate_ehs.point_mean = 3.0;
            for (c, fraction) in d.cohorts.iter_mut().zip([0.0, 0.5, 0.25]) {
                c.permanently_insolvent_fraction = fraction;
            }
        }
        Ok((scenario, hc))
    }

    #[test]
    fn hashprice_cutoff_ties_fee_units_and_independent_late_inputs() -> TestResult {
        let (scenario, hc) = mining_inputs()?;
        let dates: Vec<_> = hc.daily.iter().map(|d| d.date_utc.as_str()).collect();
        let mut chain = Vec::new();
        let mut spots = Vec::new();
        for (date, (active, price)) in
            dates
                .iter()
                .zip([(3.0, 1000.0), (0.0, 1200.0), (8.0, 2000.0), (4.0, 1000.0)])
        {
            let spot = spot_row(date, price)?;
            chain.push(chain_row(date, spot.released_at_ms, active));
            spots.push(spot);
        }
        chain[1].blocks_mined = 0;
        chain[1].total_fee_btc = 0.0;
        chain[1].released_at_ms += 1;
        spots[3].released_at_ms += 1;
        let chains = chain.iter().map(|d| (d.date_utc.as_str(), d)).collect();
        let spot_map = spots.iter().map(|d| (d.date_utc.as_str(), d)).collect();
        let mut policy = sample_policy();
        policy.min_sub_marginal_fleet_share_warning = 0.5;
        let (r, eq) = evaluate_pillar1(&scenario, &hc, &policy, &chains, &spot_map, &dates)?;
        assert_eq!(eq, [8.0; 4]);
        let d = &r.daily_records[0];
        assert_eq!(d.observed_equilibrium_hashprice_usd_per_ph_day, 54.0);
        assert_eq!(d.observed_realized_hashprice_usd_per_ph_day, Some(72.0));
        assert_eq!(d.observed_sub_marginal_fleet_share, 0.5);
        assert_eq!(d.observed_all_in_deficit_fleet_share, 0.5);
        assert_eq!(d.hindcast_fee_per_block_btc, 0.5);
        assert_eq!(d.hindcast_equilibrium_hashprice_usd_per_ph_day, 54.0);
        assert_eq!(d.hindcast_sub_marginal_fleet_share, 0.5);
        assert_eq!(d.hindcast_inactive_fleet_share, 0.625);
        assert!(d.warning_active);
        assert_eq!(
            r.daily_records[1].observed_realized_hashprice_usd_per_ph_day,
            None
        );
        assert_eq!(r.daily_records[1].realized_fee_per_block_btc, 0.0);
        assert_eq!(r.daily_records[2].observed_all_in_deficit_fleet_share, 0.0);
        assert_eq!(r.min_observed_hashprice_date_utc, dates[0]);
        assert_eq!(r.warning_days_count, 1);
        assert_eq!(r.retreat_event_days_count, 3);
        assert_eq!(r.late_after_day_close_count, 2);
        Ok(())
    }

    #[test]
    fn epoch_open_interval_lead_and_retarget_ties() -> TestResult {
        let (scenario, hc) = mining_inputs()?;
        let policy = sample_policy();
        let mut ctx = warning_fixture()?.context()?;
        let mut epoch = crate::consensus::ConsensusEpochRecord {
            epoch_index: 1,
            start_height: 2016,
            end_height: 4031,
            is_complete_epoch: true,
            observed_blocks: 2016,
            prev_epoch_end_block_hash: String::new(),
            start_block_hash: String::new(),
            end_block_hash: String::new(),
            prev_epoch_end_header_utc: "2026-02-18T00:00:00Z".into(),
            start_block_header_utc: "2026-02-18T00:10:00Z".into(),
            end_block_header_utc: "2026-03-05T00:10:00Z".into(),
            as_of_utc: "2026-03-05T00:10:00Z".into(),
            realized_duration_seconds: 1_296_600,
            pow_cpp_timespan_seconds: Some(1_296_000),
            nbits_hex: "1c00ffff".into(),
            nbits: 0x1c00ffff,
            difficulty: 256.0,
            implied_equilibrium_hashrate_ehs: 8.0,
            estimated_active_hashrate_ehs: 4.0,
            block_subsidy_btc: 2.5,
            total_fee_btc: 0.0,
            inscription_fee_btc: 0.0,
            inscription_fee_share: None,
            median_feerate_sat_per_vb: 0.0,
        };
        let end = parse_rfc3339_utc_ms(&epoch.end_block_header_utc)?;
        ctx.evaluation_as_of_ms = end;
        let prev = parse_rfc3339_utc_ms(&epoch.prev_epoch_end_header_utc)?;
        let releases = [
            (prev, 6.0),
            (prev + 86_400_000, 4.0),
            (prev + 172_800_000, 4.0),
            (end, 6.0),
        ];
        let rows: Vec<_> = hc
            .daily
            .iter()
            .zip(releases)
            .map(|(d, (t, h))| chain_row(&d.date_utc, t, h))
            .collect();
        let chains = rows.iter().map(|d| (d.date_utc.as_str(), d)).collect();
        let evaluate = |ep: &crate::consensus::ConsensusEpochRecord,
                        context: &VerifiedEvalContext| {
            evaluate_pillar2_from_records(
                &scenario,
                &hc,
                &policy,
                &chains,
                &[8.0; 4],
                context,
                std::slice::from_ref(ep),
            )
        };
        let result = evaluate(&epoch, &ctx)?;
        let daily = &result.daily_records[1];
        assert_eq!(daily.realized_block_interval_dilation, Some(2.0));
        assert_eq!(daily.hindcast_active_to_equilibrium_phi, 0.375);
        assert_eq!(daily.hindcast_min_majority_attack_hashrate_ehs, 3.75);
        // Solvent capacity is 2 + 2 + 1.5 EH/s; 3 EH/s are active.
        assert_eq!(daily.hindcast_idle_solvent_hashrate_ehs, 2.5);
        assert_eq!(result.late_after_day_close_count, 1);
        assert_eq!(result.max_transient_attack_barrier_discount, 0.5);
        assert_eq!(result.max_transient_discount_date_utc, hc.daily[1].date_utc);
        assert_eq!(result.completed_epoch_windows.len(), 1);
        let window = &result.completed_epoch_windows[0];
        assert_eq!(window.eligible_pre_close_eval_days, 2);
        assert_eq!(window.intra_epoch_min_phi, Some(0.5));
        assert_eq!(window.earliest_warning_lead_seconds, Some(1_210_200));
        assert_eq!(result.dilated_epochs_count, 1);
        assert_eq!(result.downward_retarget_epochs_count, 1);
        assert_eq!(
            result.epoch_dilation_warning_classification.true_positives,
            1
        );
        assert_eq!(
            result
                .downward_retarget_warning_classification
                .true_positives,
            1
        );
        ctx.evaluation_as_of_ms = end - 1;
        assert!(evaluate(&epoch, &ctx)?.completed_epoch_windows.is_empty());
        ctx.evaluation_as_of_ms = end;
        epoch.as_of_utc = "2026-03-05T00:10:01Z".into();
        assert!(matches!(
            evaluate(&epoch, &ctx),
            Err(EarlyWarningError::CausalBoundaryViolation { .. })
        ));
        epoch.as_of_utc.clone_from(&epoch.end_block_header_utc);
        epoch.start_block_header_utc = "2026-02-19T00:10:00Z".into();
        epoch.prev_epoch_end_header_utc = "2026-02-19T00:00:00Z".into();
        epoch.realized_duration_seconds = 1_210_200;
        epoch.pow_cpp_timespan_seconds = Some(1_209_600);
        let flat = evaluate(&epoch, &ctx)?;
        assert_eq!(
            flat.completed_epoch_windows[0].difficulty_retarget_ratio,
            1.0
        );
        assert_eq!(flat.downward_retarget_epochs_count, 0);
        assert_eq!(flat.dilated_epochs_count, 0);
        assert_eq!(
            flat.completed_epoch_windows[0].eligible_pre_close_eval_days,
            1
        );
        assert_eq!(
            flat.epoch_dilation_warning_classification.false_positives,
            1
        );
        Ok(())
    }

    #[test]
    fn etf_closed_session_and_late_spot_keep_realized_flow_separate() -> TestResult {
        let policy = sample_policy();
        let dates = ["2026-03-08", "2026-03-09", "2026-03-10"];
        let day = parse_utc_civil_day(dates[0]).ok_or("date")?;
        let mut prices = BTreeMap::from([(day - 1, 800.0)]);
        let mut spots = Vec::new();
        let mut flows = Vec::new();
        for (i, (date, price)) in dates.into_iter().zip([400.0, 200.0, 100.0]).enumerate() {
            let mut spot = spot_row(date, price)?;
            prices.insert(day + i as i64, price);
            let status = if i == 0 {
                CmeObservationStatus::NoSettlementSession
            } else {
                CmeObservationStatus::Observed
            };
            let mut flow = sample_flow(date, &format!("{date}T20:00:00Z"), status, None)?;
            if i == 1 {
                spot.released_at_ms += 1;
                flow.etf_net_flow_btc = Some(-4000.0);
            }
            if i == 2 {
                flow.etf_net_flow_btc = Some(200.0);
            }
            spots.push(spot);
            flows.push(flow);
        }
        let spots = spots.iter().map(|r| (r.date_utc.as_str(), r)).collect();
        let inputs = dates.map(|date| (date, 0.0, [0.0; 3]));
        let evaluate = |prices: &BTreeMap<i64, f64>, rows: &[EtfAndCmeFlowRecord]| {
            let flows = rows.iter().map(|r| (r.date_utc.as_str(), r)).collect();
            evaluate_etf_cascade_from_records(1, 1, prices, &inputs, &spots, &flows, &policy)
        };
        let r = evaluate(&prices, &flows)?;
        assert_eq!(
            (
                r.open_nyse_sessions,
                r.closed_nyse_days,
                r.late_after_day_close_count
            ),
            (2, 1, 1)
        );
        assert_eq!(r.daily_records[0].acute_outflow_event, None);
        assert_eq!(r.daily_records[1].negative_momentum_signal, libm::log(2.0));
        assert!(!r.daily_records[1].momentum_warning_active);
        assert!(!r.daily_records[1].zero_threshold_hazard_active);
        assert_eq!(r.coincident_acute_outflow_classification.false_negatives, 1);
        assert_eq!(r.coincident_net_outflow_classification.false_positives, 1);
        assert_eq!(
            r.hindcast_etf_redemption_comparison.point_rmse,
            Some(libm::sqrt(8_000_000.0))
        );
        flows[1].etf_net_flow_btc = None;
        assert!(matches!(
            evaluate(&prices, &flows),
            Err(EarlyWarningError::MissingObservation { context, .. })
                if context == "pillar3.etf.open_session"
        ));
        prices.remove(&(day - 1));
        assert!(matches!(
            evaluate(&prices, &flows),
            Err(EarlyWarningError::MissingObservation { context, key })
                if context == "pillar3.etf.lag_spot" && key == "2026-03-07"
        ));
        prices.remove(&day);
        assert!(matches!(
            evaluate(&prices, &flows),
            Err(EarlyWarningError::MissingObservation { context, .. })
                if context == "pillar3.etf.spot"
        ));
        Ok(())
    }

    #[test]
    fn cme_merges_only_released_sessions_and_respects_calendar_edges() -> TestResult {
        use CmeObservationStatus::{NoSettlementSession, Observed, UnarchivedExpiryRoll};
        let mut policy = sample_policy();
        policy.cme_pre_interval_lookback_sessions = 1;
        let dates = ["2026-02-18", "2026-02-19", "2026-02-20", "2026-02-21"];
        let origin = "2026-02-17T23:59:59Z";
        let release = "2026-02-22T00:00:00Z";
        let cal = [
            sample_flow("2026-02-16", origin, Observed, Some(9.0))?,
            sample_flow("2026-02-17", origin, Observed, Some(2.0))?,
        ];
        let eval = [
            sample_flow("2026-02-17", release, Observed, Some(10.0))?,
            sample_flow(dates[0], "2026-02-18T20:00:00Z", Observed, Some(3.0))?,
            sample_flow(dates[1], "2026-02-19T20:00:00Z", Observed, Some(1.0))?,
            sample_flow(dates[2], "2026-02-20T20:00:00Z", UnarchivedExpiryRoll, None)?,
            sample_flow(dates[3], "2026-02-21T20:00:00Z", NoSettlementSession, None)?,
        ];
        let reports = [
            sample_cftc_release("2026-02-16", "2026-02-17", release, -1.0)?,
            sample_cftc_release("2026-02-17", dates[0], release, 100.0)?,
            sample_cftc_release("2026-02-17", dates[3], release, -3000.0)?,
            sample_cftc_release(dates[3], "2026-02-22", release, -3000.0)?,
        ];
        let inputs = dates.map(|date| (date, 2.0, [2.0; 3]));
        let r = evaluate_cme_basis_from_records(
            4.0,
            &inputs,
            &cal,
            &eval,
            &reports,
            &policy,
            parse_rfc3339_utc_ms(origin)?,
            parse_rfc3339_utc_ms(release)?,
            dates[0],
            dates[3],
        )?;
        assert_eq!(
            (
                r.observed_cme_sessions,
                r.unarchived_expiry_roll_sessions,
                r.closed_cme_days
            ),
            (2, 1, 1)
        );
        assert_eq!(r.cftc_intervals.len(), 2);
        assert_eq!(r.cftc_intervals[0].oi_unwind_btc, 0.0);
        assert_eq!(r.cftc_intervals[0].in_interval_observed_sessions, 1);
        let iv = &r.cftc_intervals[1];
        assert_eq!(iv.pre_interval_observed_sessions, 1);
        assert_eq!(iv.pre_interval_hurdle_breach, Some(true));
        assert_eq!(iv.in_interval_observed_sessions, 2);
        assert_eq!(iv.in_interval_min_basis_pct, Some(1.0));
        assert_eq!(iv.in_interval_max_hurdle_shortfall_pct, Some(3.0));
        assert_eq!(r.shortfall_vs_unwind_spearman, Some(1.0));
        assert_eq!(r.hindcast_basis_comparison.point_rmse, Some(1.0));
        Ok(())
    }

    #[test]
    fn treasury_lookback_uses_only_released_history_and_known_events() -> TestResult {
        assert_eq!(treasury_pre_window_bounds(1, 3)?, (-2, 1));
        assert_eq!(
            treasury_pre_window_bounds(i64::MIN + 1, 2)?,
            (i64::MIN, i64::MIN + 1)
        );
        let mut policy = sample_policy();
        policy.treasury_sale_pre_window_lookback_days = 3;
        let dates = [
            "2026-02-16",
            "2026-02-17",
            "2026-02-18",
            "2026-02-19",
            "2026-02-20",
        ];
        let cutoff = utc_day_end_ms(dates[1], "origin")?;
        let as_of = utc_day_end_ms(dates[4], "end")?;
        let mut rows = Vec::new();
        for (date, (m, l)) in dates.into_iter().zip([
            (0.1, 0.99),
            (0.5, 0.75),
            (0.7, 0.65),
            (0.7, 0.65),
            (0.9, 0.4),
        ]) {
            rows.push(CorporateTreasuryDailyMnavRecord {
                key: crate::dataset_series::CorporateTreasuryDailyKey {
                    entity_id: "firm".into(),
                    date_utc: date.into(),
                },
                released_at_ms: utc_day_end_ms(date, "close")?,
                equity_market_open: true,
                equity_close_usd: Some(10.0),
                diluted_market_cap_usd: Some(1000.0),
                gross_mnav_multiple: Some(m),
                net_ltv_ratio: Some(l),
                disclosed_btc_sales_btc_per_day: None,
            });
        }
        rows[0].released_at_ms = cutoff + 1;
        let announcement = rows[3].released_at_ms;
        let event = TreasuryIndexEvent {
            entity_id: "firm".into(),
            index_provider: "MSCI".into(),
            event_type: "msci-global-standard-index-deletion".into(),
            announcement_ms: announcement,
            effective_ms: Some(as_of),
            released_at_ms: announcement,
            primary_source_uri: "https://example.org/notice".into(),
            threshold_rule: "rule".into(),
            assumed_passive_outflow_usd: Some(50.0),
        };
        let mut other = event.clone();
        other.event_type = "other".into();
        other.assumed_passive_outflow_usd = Some(75.0);
        let sale = TreasurySaleDisclosure {
            accession_number: "sale".into(),
            observation: crate::alignment::ReleasedObservation {
                key: crate::dataset::TreasurySaleWindowKey {
                    issuer_cik: "0000000001".into(),
                    start_date_utc: dates[2].into(),
                    end_date_utc: dates[4].into(),
                },
                released_at_ms: as_of,
                value: Some(12.0),
            },
        };
        let inputs = dates[2..]
            .iter()
            .map(|&date| (date, 1.0, [1.0; 3]))
            .collect::<Vec<_>>();
        let r = evaluate_treasury_entity_from_records(
            "firm",
            "0000000001".into(),
            0.7,
            0.65,
            0.85,
            &inputs,
            &rows,
            &[&event, &other],
            &[sale],
            &BTreeMap::from([(("firm", dates[2], dates[4]), 4.5)]),
            &policy,
            cutoff,
            as_of,
            dates[2],
            dates[4],
        )?;
        let d = &r.daily_records;
        assert_eq!(d[0].known_index_events_count, 0);
        assert_eq!(d[0].max_known_assumed_passive_outflow_usd, None);
        assert_eq!(d[1].known_index_events_count, 2);
        assert_eq!(d[1].max_known_assumed_passive_outflow_usd, Some(75.0));
        assert!(d[1].pending_approved_deletion && !d[1].effective_approved_deletion);
        assert!(!d[2].pending_approved_deletion && d[2].effective_approved_deletion);
        assert_eq!(
            r.min_observed_gross_mnav_date_utc.as_deref(),
            Some(dates[2])
        );
        assert_eq!(r.max_observed_net_ltv_date_utc.as_deref(), Some(dates[2]));
        let w = &r.sale_windows[0];
        assert_eq!(w.eligible_pre_window_open_sessions, 1);
        assert_eq!(w.pre_window_min_gross_mnav, Some(0.5));
        assert_eq!(w.pre_window_max_net_ltv, Some(0.75));
        assert_eq!(w.covenant_breach_earliest_lead_days, Some(1));
        assert_eq!(w.hindcast_window_btc_sold_mean, Some(4.5));
        assert_eq!(r.covenant_warned_btc_sold, 12.0);
        assert_eq!(r.parity_warned_btc_sold, 12.0);
        assert_eq!(r.parity_warned_windows_count, 1);
        assert_eq!(r.conjunctive_ltv_warned_windows_count, 1);
        Ok(())
    }

    #[test]
    fn channel_loaders_reject_bad_settlement_and_join_sale_forecasts() -> TestResult {
        let f = warning_fixture()?;
        let policy = sample_policy();
        let ctx = f.context()?;
        let flows = [sample_flow(
            "2026-02-18",
            "2026-02-18T21:00:00Z",
            CmeObservationStatus::Observed,
            Some(2.0),
        )?];
        assert!(matches!(
            evaluate_pillar3_cme(
                &f.root,
                &f.scenario,
                &f.hindcast,
                &policy,
                &flows,
                &BTreeMap::new(),
                &ctx
            ),
            Err(EarlyWarningError::Dataset(
                DatasetError::CrossRecordInvariant { .. }
            ))
        ));
        let mut hc = f.hindcast.clone();
        let entity = &f
            .report
            .pillar3_cascade_triggers
            .corporate_treasury_channel
            .entities[0];
        let sale = &entity.sale_windows[0];
        let mut sold = hc.daily[0].corporate_treasuries[0].btc_sold;
        sold.point_mean = 123.25;
        hc.corporate_sale_windows
            .push(crate::hindcast::WindowCorporateSaleSummary {
                entity_id: entity.entity_id.clone(),
                start_date_utc: sale.start_date_utc.clone(),
                end_date_utc: sale.end_date_utc.clone(),
                btc_sold: sold,
            });
        let r = evaluate_pillar3_treasuries(&f.root, &f.scenario, &hc, &policy, &ctx)?;
        assert_eq!(
            r.entities[0].sale_windows[0].hindcast_window_btc_sold_mean,
            Some(123.25)
        );
        hc.daily[0].corporate_treasuries.clear();
        assert!(matches!(
            evaluate_pillar3_treasuries(&f.root, &f.scenario, &hc, &policy, &ctx),
            Err(EarlyWarningError::MissingObservation { context, .. })
                if context == "pillar3.treasury.hindcast"
        ));
        Ok(())
    }

    #[test]
    fn composite_counts_channels_once_and_gates_each_pillar_at_close() -> TestResult {
        let f = warning_fixture()?;
        let policy = sample_policy();
        let mut p1 = f.report.pillar1_hashprice_compression.clone();
        let mut p2 = f.report.pillar2_epoch_dilation_and_attack.clone();
        let mut p3 = f.report.pillar3_cascade_triggers.clone();
        p1.daily_records.truncate(6);
        let mut spots = Vec::new();
        for (i, d) in p1.daily_records.iter_mut().enumerate() {
            let mut spot = spot_row(&d.date_utc, 100.0)?;
            spot.btc_log_return = match i {
                0 => Some(-0.04),
                1 => Some(-0.05),
                2 => Some(-0.039),
                _ => None,
            };
            spots.push(spot);
            d.warning_active = i != 2;
            d.available_at_day_close = i != 3;
            p2.daily_records[i].dilation_warning_active = i <= 2;
            p2.daily_records[i].available_at_day_close = i != 1;
            let etf = &mut p3.etf_channel.daily_records[i];
            etf.momentum_warning_active = i != 5;
            etf.nyse_market_open = i != 3;
            etf.available_at_day_close = i != 4;
            p3.cme_basis_channel.daily_records[i].hurdle_breach_active_at_day_close =
                Some(i == 0 || i == 4);
            p3.corporate_treasury_channel.entities[0].daily_records[i]
                .covenant_mnav_breach_at_day_close = Some(i == 0 || i == 5);
        }
        let map = spots.iter().map(|s| (s.date_utc.as_str(), s)).collect();
        let r = evaluate_composite(&policy, &map, &p1, &p2, &p3)?;
        for (d, count) in r.daily_records.iter().zip([3, 2, 2, 0, 2, 2]) {
            assert_eq!(d.active_pillar_count, count);
            assert_eq!(d.composite_warning_active, count >= 2);
        }
        assert_eq!(r.multi_pillar_warning_days, 5);
        assert_eq!(r.acute_btc_drop_days, 2);
        assert_eq!(r.coincident_classification.true_positives, 2);
        assert_eq!(r.coincident_classification.false_positives, 3);
        Ok(())
    }

    #[test]
    fn evaluation_rejects_bad_policy_provenance_and_early_as_of() -> TestResult {
        let f = warning_fixture()?;
        let evaluate = |hc: &Regime2HindcastReport, policy: &EarlyWarningPolicy| {
            evaluate_early_warning_indicators(&f.root, &f.scenario, &f.execution, hc, policy)
        };
        let mut policy = sample_policy();
        policy.composite_min_active_pillars_warning = 4;
        assert!(matches!(
            evaluate(&f.hindcast, &policy),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));
        let mut hc = f.hindcast.clone();
        hc.effective_config_sha256.clear();
        assert!(matches!(
            evaluate(&hc, &sample_policy()),
            Err(EarlyWarningError::TamperedProvenance { detail })
                if detail.starts_with("effective_config_sha256")
        ));
        let mut policy = sample_policy();
        policy.evaluation_as_of_utc = "2026-02-18T00:00:00Z".into();
        assert!(matches!(
            evaluate(&f.hindcast, &policy),
            Err(EarlyWarningError::CausalBoundaryViolation { detail })
                if detail.starts_with("Table 1")
        ));
        Ok(())
    }

    #[test]
    fn cme_exact_equality_boundaries_for_hurdle_release_and_cftc_unwind() -> TestResult {
        use CmeObservationStatus::Observed;
        let mut policy = sample_policy();
        policy.cme_pre_interval_lookback_sessions = 1;
        policy.cme_acute_oi_unwind_btc = 100.0;
        let origin_str = "2026-02-17T23:59:59Z";
        let d0 = "2026-02-18";
        let d1 = "2026-02-19";
        let origin = parse_rfc3339_utc_ms(origin_str)?;
        let d0_end = utc_day_end_ms(d0, "d0")?;
        let d1_end = utc_day_end_ms(d1, "d1")?;

        let cal = [
            // Exact origin release boundary must be accepted; d0 excluded by date_utc < start_date_utc.
            sample_flow("2026-02-17", origin_str, Observed, Some(4.0))?,
            // Invalid values must never be read on the wrong side of the calibration boundary.
            sample_flow(d0, origin_str, Observed, Some(f64::NAN))?,
            sample_flow(
                "2026-02-16",
                "2026-02-18T00:00:00Z",
                Observed,
                Some(f64::NAN),
            )?,
        ];
        let mut f0 = sample_flow(d0, origin_str, Observed, Some(4.0))?;
        f0.released_at_ms = d0_end; // exact close boundary -> available_at_day_close == true
        let mut f1 = sample_flow(d1, origin_str, Observed, Some(3.99))?;
        f1.released_at_ms = d1_end;
        let eval = [
            f0,
            f1,
            sample_flow("2026-02-20", origin_str, Observed, Some(f64::NAN))?,
        ];

        let mut cftc_exact_tie = sample_cftc_release("2026-02-17", d0, origin_str, -100.0)?;
        cftc_exact_tie.released_at_ms = d1_end; // exact evaluation_as_of_ms -> included
        let mut cftc_late = sample_cftc_release(d0, d1, origin_str, -500.0)?;
        cftc_late.released_at_ms = d1_end + 1; // 1 ms past as_of -> excluded
        let mut cftc_zero = sample_cftc_release("2026-02-17", d1, origin_str, 0.0)?;
        cftc_zero.released_at_ms = d1_end;

        let inputs = [(d0, 4.0, [4.0; 3]), (d1, 4.0, [4.0; 3])];
        let r = evaluate_cme_basis_from_records(
            4.0,
            &inputs,
            &cal,
            &eval,
            &[cftc_exact_tie, cftc_late, cftc_zero],
            &policy,
            origin,
            d1_end,
            d0,
            d1,
        )?;
        // Exact hurdle tie (4.0 == 4.0) must NOT breach; 3.99 < 4.0 must breach.
        assert_eq!(
            r.daily_records[0].hurdle_breach_active_at_day_close,
            Some(false)
        );
        assert_eq!(
            r.daily_records[1].hurdle_breach_active_at_day_close,
            Some(true)
        );
        assert_eq!(r.daily_records[0].hurdle_shortfall_annual_pct, Some(0.0));
        assert_eq!(
            r.daily_records[1].hurdle_shortfall_annual_pct,
            Some(4.0 - 3.99)
        );
        // Late CFTC release excluded; exact-tie -100.0 is acute unwind, 0.0 is neither contraction nor acute.
        assert_eq!(r.cftc_intervals.len(), 2);
        assert_eq!(r.cftc_intervals[0].oi_unwind_btc, 100.0);
        assert!(r.cftc_intervals[0].net_oi_contraction);
        assert!(r.cftc_intervals[0].acute_oi_unwind);
        assert!(!r.cftc_intervals[1].net_oi_contraction);
        assert!(!r.cftc_intervals[1].acute_oi_unwind);
        let first = &r.cftc_intervals[0];
        assert_eq!(first.pre_interval_hurdle_breach, Some(false));
        assert_eq!(first.in_interval_observed_sessions, 1);
        assert_eq!(first.in_interval_pre_release_hurdle_breach, Some(false));
        assert_eq!(first.in_interval_max_hurdle_shortfall_pct, Some(0.0));
        // The second session is released simultaneously with the report, not before it.
        assert_eq!(r.cftc_intervals[1].in_interval_observed_sessions, 1);
        assert_eq!(r.cftc_intervals[1].in_interval_min_basis_pct, Some(4.0));

        // The pre-interval cutoff is exclusive midnight, one millisecond after day close.
        let mut next = sample_cftc_release(d0, d1, origin_str, -99.0)?;
        next.released_at_ms = d1_end;
        let mut delayed = eval.clone();
        delayed[0].released_at_ms += 1;
        let r = evaluate_cme_basis_from_records(
            4.0,
            &inputs,
            &[],
            &delayed,
            &[next],
            &policy,
            origin,
            d1_end,
            d0,
            d1,
        )?;
        assert_eq!(r.daily_records[0].hurdle_breach_active_at_day_close, None);
        let interval = &r.cftc_intervals[0];
        assert_eq!(interval.pre_interval_observed_sessions, 0);
        assert_eq!(interval.in_interval_observed_sessions, 0);
        assert_eq!(interval.in_interval_pre_release_hurdle_breach, None);
        assert!(!interval.acute_oi_unwind);
        Ok(())
    }

    #[test]
    fn treasury_exact_ties_conjunctive_single_true_and_zero_sales_recall() -> TestResult {
        let mut policy = sample_policy();
        policy.mnav_parity_warning_threshold = 1.0;
        policy.treasury_sale_pre_window_lookback_days = 2;
        let d0 = "2026-02-17";
        let d1 = "2026-02-18";
        let d2 = "2026-02-19";
        let cutoff = utc_day_end_ms(d0, "origin")?;
        let as_of = utc_day_end_ms(d2, "end")?;
        let mk_row = |date: &str,
                      m: f64,
                      l: f64|
         -> Result<CorporateTreasuryDailyMnavRecord, EarlyWarningError> {
            Ok(CorporateTreasuryDailyMnavRecord {
                key: crate::dataset_series::CorporateTreasuryDailyKey {
                    entity_id: "firm".into(),
                    date_utc: date.into(),
                },
                released_at_ms: utc_day_end_ms(date, "close")?,
                equity_market_open: true,
                equity_close_usd: Some(10.0),
                diluted_market_cap_usd: Some(1000.0),
                gross_mnav_multiple: Some(m),
                net_ltv_ratio: Some(l),
                disclosed_btc_sales_btc_per_day: None,
            })
        };
        // d1: exact covenant tie (m == 0.70) & exact LTV tie (l == 0.65) -> both false.
        // d2: m < 0.70 ONLY (l == 0.65 exact tie) -> covenant true, ltv false, conjunctive FALSE.
        let mut rows = [
            mk_row(d0, 1.0, 0.50)?,
            mk_row(d1, 0.70, 0.65)?,
            mk_row(d2, 0.69, 0.65)?,
        ];
        let inputs = [(d1, 1.0, [1.0; 3]), (d2, 1.0, [1.0; 3])];
        let mut zero_sale = TreasurySaleDisclosure {
            accession_number: "zero-sale".into(),
            observation: crate::alignment::ReleasedObservation {
                key: crate::dataset::TreasurySaleWindowKey {
                    issuer_cik: "0000000001".into(),
                    start_date_utc: d1.into(),
                    end_date_utc: d2.into(),
                },
                released_at_ms: as_of,
                value: Some(0.0),
            },
        };
        // Sale released at exact origin_cutoff_ms must be excluded.
        let mut at_origin = zero_sale.clone();
        at_origin.accession_number = "at-origin".into();
        at_origin.observation.released_at_ms = cutoff;
        at_origin.observation.value = Some(99.0);

        let event = TreasuryIndexEvent {
            entity_id: "firm".into(),
            index_provider: "MSCI".into(),
            event_type: "msci-global-standard-index-deletion".into(),
            announcement_ms: rows[1].released_at_ms,
            effective_ms: Some(rows[1].released_at_ms + 1),
            released_at_ms: rows[1].released_at_ms,
            primary_source_uri: "https://example.org/notice".into(),
            threshold_rule: "rule".into(),
            assumed_passive_outflow_usd: None,
        };
        let evaluate = |rows: &[CorporateTreasuryDailyMnavRecord],
                        sales: &[TreasurySaleDisclosure]| {
            evaluate_treasury_entity_from_records(
                "firm",
                "0000000001".into(),
                0.70,
                0.65,
                0.85,
                &inputs,
                rows,
                &[&event],
                sales,
                &BTreeMap::new(),
                &policy,
                cutoff,
                as_of,
                d1,
                d2,
            )
        };
        let mut late = zero_sale.clone();
        late.observation.released_at_ms += 1;
        let mut early_start = zero_sale.clone();
        early_start.observation.key.start_date_utc = d0.into();
        let mut late_end = zero_sale.clone();
        late_end.observation.key.end_date_utc = "2026-02-20".into();
        let r = evaluate(
            &rows,
            &[zero_sale.clone(), at_origin, late, early_start, late_end],
        )?;
        assert_eq!(r.disclosed_windows_count, 1);
        assert_eq!(r.covenant_window_recall, Some(0.0));
        assert!(r.daily_records[0].pending_approved_deletion);
        assert!(!r.daily_records[0].effective_approved_deletion);
        assert_eq!(
            r.daily_records[0].covenant_mnav_breach_at_day_close,
            Some(false)
        );
        assert_eq!(r.daily_records[0].covenant_mnav_breach, Some(false));
        assert_eq!(r.daily_records[0].parity_mnav_warning, Some(true));
        assert_eq!(r.daily_records[0].net_ltv_liquidation_breach, Some(false));
        assert_eq!(
            r.daily_records[0].conjunctive_engine5_mnav_and_ltv_breach,
            Some(false)
        );
        assert_eq!(r.daily_records[1].covenant_mnav_breach, Some(true));
        assert_eq!(r.daily_records[1].net_ltv_liquidation_breach, Some(false));
        assert_eq!(
            r.daily_records[1].conjunctive_engine5_mnav_and_ltv_breach,
            Some(false)
        );
        assert_eq!(r.total_disclosed_btc_sold, 0.0);
        assert_eq!(r.covenant_volume_weighted_recall, None);
        assert_eq!(r.parity_volume_weighted_recall, None);
        rows[1].gross_mnav_multiple = Some(1.0);
        rows[1].net_ltv_ratio = Some(0.66);
        rows[1].released_at_ms += 1;
        let r = evaluate(&rows, &[])?;
        assert_eq!(r.covenant_window_recall, None);
        let day = &r.daily_records[0];
        assert!(day.effective_approved_deletion && !day.pending_approved_deletion);
        assert_eq!(day.parity_mnav_warning, Some(false));
        assert_eq!(day.net_ltv_liquidation_breach, Some(true));
        assert_eq!(day.conjunctive_engine5_mnav_and_ltv_breach, Some(false));
        assert_eq!(day.covenant_mnav_breach_at_day_close, None);
        zero_sale.observation.key.start_date_utc = d2.into();
        rows[1].gross_mnav_multiple = Some(0.5);
        let r = evaluate(&rows, std::slice::from_ref(&zero_sale))?;
        assert!(!r.sale_windows[0].preceded_by_covenant_mnav_breach);
        rows[1].released_at_ms -= 1;
        let r = evaluate(&rows, std::slice::from_ref(&zero_sale))?;
        assert!(r.sale_windows[0].preceded_by_conjunctive_mnav_and_ltv_breach);

        // Exact LTV threshold tie (0.65 == 0.65) in pre-sale-window lookback must NOT trigger conjunctive warning.
        rows[1].net_ltv_ratio = Some(0.65);
        let r = evaluate(&rows, std::slice::from_ref(&zero_sale))?;
        assert!(r.sale_windows[0].preceded_by_covenant_mnav_breach);
        assert!(!r.sale_windows[0].preceded_by_conjunctive_mnav_and_ltv_breach);

        // Pre-cutoff loader must admit strictly `< start_date_utc`, never `== start_date_utc`.
        rows[1].released_at_ms = cutoff;
        let r = evaluate_treasury_entity_from_records(
            "firm",
            "0000000001".into(),
            0.70,
            0.65,
            0.85,
            &[(d2, 1.0, [1.0; 3])],
            &rows[1..],
            &[&event],
            &[zero_sale],
            &BTreeMap::new(),
            &policy,
            cutoff,
            as_of,
            d1,
            d2,
        )?;
        assert_eq!(r.sale_windows[0].eligible_pre_window_open_sessions, 0);
        assert!(!r.sale_windows[0].preceded_by_covenant_mnav_breach);
        Ok(())
    }

    #[test]
    fn composite_rejects_missing_rows_and_single_active_pillar_below_threshold() -> TestResult {
        let f = warning_fixture()?;
        let mut policy = sample_policy();
        policy.composite_min_active_pillars_warning = 2;
        let mut p1 = f.report.pillar1_hashprice_compression.clone();
        let mut p2 = f.report.pillar2_epoch_dilation_and_attack.clone();
        let mut p3 = f.report.pillar3_cascade_triggers.clone();
        p1.daily_records.truncate(1);
        let d = p1.daily_records[0].date_utc.clone();
        let spot = spot_row(&d, 100.0)?;
        let map = BTreeMap::from([(spot.date_utc.as_str(), &spot)]);
        p1.daily_records[0].available_at_day_close = true;
        p1.daily_records[0].warning_active = true;
        p2.daily_records[0].dilation_warning_active = false;
        p3.etf_channel.daily_records[0].momentum_warning_active = false;
        p3.cme_basis_channel.daily_records[0].hurdle_breach_active_at_day_close = Some(false);
        p3.corporate_treasury_channel.entities[0].daily_records[0]
            .covenant_mnav_breach_at_day_close = Some(false);
        let r = evaluate_composite(&policy, &map, &p1, &p2, &p3)?;
        assert_eq!(r.daily_records[0].active_pillar_count, 1);
        assert!(!r.daily_records[0].composite_warning_active);

        for entity in &mut p3.corporate_treasury_channel.entities {
            entity.daily_records.clear();
        }
        p2.daily_records[0].available_at_day_close = true;
        p2.daily_records[0].dilation_warning_active = true;
        let r = evaluate_composite(&policy, &map, &p1, &p2, &p3)?;
        assert_eq!(r.daily_records[0].active_pillar_count, 2);
        assert!(r.daily_records[0].composite_warning_active);
        let check = |result, expected: &str| {
            assert!(
                matches!(result,Err(EarlyWarningError::MissingObservation{context,..}) if context==expected)
            )
        };
        check(
            evaluate_composite(&policy, &BTreeMap::new(), &p1, &p2, &p3),
            "composite.spot",
        );
        p3.cme_basis_channel.daily_records.clear();
        check(
            evaluate_composite(&policy, &map, &p1, &p2, &p3),
            "composite.cme",
        );
        p3.etf_channel.daily_records.clear();
        check(
            evaluate_composite(&policy, &map, &p1, &p2, &p3),
            "composite.etf",
        );
        p2.daily_records.clear();
        check(
            evaluate_composite(&policy, &map, &p1, &p2, &p3),
            "composite.p2",
        );
        Ok(())
    }

    #[test]
    fn etf_threshold_ties_keep_forecast_errors_separate_from_warning_availability() -> TestResult {
        let mut policy = sample_policy();
        policy.etf_negative_momentum_warning_threshold = libm::log(2.0);
        policy.etf_acute_outflow_event_btc = 100.0;
        let date = "2026-02-18";
        let day = parse_utc_civil_day(date).ok_or("date")?;
        let mut spot = spot_row(date, 100.0)?;
        let mut flow = sample_flow(
            date,
            "2026-02-18T23:59:59Z",
            CmeObservationStatus::Observed,
            Some(4.0),
        )?;
        flow.released_at_ms = utc_day_end_ms(date, "close")?;
        for (lag, amount, delay, warning, hazard, net, acute, loss) in [
            (200.0, -100.0, 0, true, true, true, true, 75.0),
            (200.0, -100.0, 1, false, false, true, true, 75.0),
            (150.0, -1.0, 0, false, true, true, false, 24.0),
            (100.0, 0.0, 0, false, false, false, false, 25.0),
            (50.0, 100.0, 0, false, false, false, false, 25.0),
        ] {
            spot.released_at_ms = flow.released_at_ms + delay;
            flow.etf_net_flow_btc = Some(amount);
            let r = evaluate_etf_cascade_from_records(
                1,
                1,
                &BTreeMap::from([(day - 1, lag), (day, 100.0)]),
                &[(date, 25.0, [25.0; 3])],
                &BTreeMap::from([(date, &spot)]),
                &BTreeMap::from([(date, &flow)]),
                &policy,
            )?;
            let row = &r.daily_records[0];
            assert_eq!(row.momentum_warning_active, warning);
            assert_eq!(row.zero_threshold_hazard_active, hazard);
            assert_eq!(row.net_outflow_event, Some(net));
            assert_eq!(row.acute_outflow_event, Some(acute));
            assert_eq!(r.hindcast_etf_redemption_comparison.point_rmse, Some(loss));
        }
        Ok(())
    }

    #[test]
    fn evaluation_accepts_simultaneous_final_chain_spot_and_flow_releases() -> TestResult {
        let f = warning_fixture()?;
        let mut policy = sample_policy();
        policy.evaluation_as_of_utc = "2026-12-06T23:59:59Z".into();
        let report = evaluate_early_warning_indicators(
            &f.root,
            &f.scenario,
            &f.execution,
            &f.hindcast,
            &policy,
        )?;
        assert_eq!(
            report
                .pillar3_cascade_triggers
                .etf_channel
                .daily_records
                .last()
                .ok_or("final flow")?
                .date_utc,
            "2026-12-06"
        );
        Ok(())
    }
}
