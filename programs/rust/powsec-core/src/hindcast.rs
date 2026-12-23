//! Deterministic parallel `M3` Regime 2 conditioned structural hindcast runner and pathwise
//! daily, epoch, window, and price-bin ensemble collector (`CONCEPT.md` §§4.1–4.2; `PSM-REQ-002`,
//! `PSM-REQ-008`).
//!
//! Every empirical trajectory $m \in \{0, \dots, M - 1\}$ runs under strict pre-cutoff calibration
//! verification ([`verify_ex_ante_calibration_scenario`]), pinned calibration manifest digest
//! parity, and an opaque SHA-256-verified evaluation conditioning schedule
//! ([`VerifiedConditioningSchedule`]). Open US equity sessions condition on realized AI/HPC index
//! log returns via [`sample_conditioned_window_substeps`], closed US equity sessions hold
//! `ai_equity_factor` constant while BTC spot evolves 24/7 under its unconditional Merton law, and
//! all cross-path summaries reduce on the calling thread in strictly ascending path order so
//! outputs are bit-identical across Rayon worker thread counts.
//!
//! There are no production `Default` implementations or hard-coded tuning literals (`PSM-REQ-002`).

use core::cmp::Ordering;
use core::fmt;
use std::collections::{BTreeMap, BTreeSet};
use std::path::Path;

use rayon::iter::{IndexedParallelIterator, IntoParallelRefMutIterator, ParallelIterator};

use crate::RunProvenance;
use crate::alignment::KeyedForecast;
use crate::cadence::{
    CadenceError, UtcDailyGridSlot, parse_utc_civil_day, verify_utc_daily_cadence,
};
use crate::dataset::{
    DatasetError, DatasetMode, DatasetTableKind, DatasetVerificationPolicy,
    load_verified_empirical_table_from_manifest, verify_dataset_manifest_file,
};
use crate::dataset_series::{BtcSpotAndAiIndexRecord, parse_btc_spot_and_ai_index_daily};
use crate::engine3::evaluate_entity_concentration;
use crate::legacy_matching::{
    BinnedConditionalCurve, LegacyMatchingError, PriceBinGrid, PriceBinGridPolicy, PriceBinSummary,
    PriceOutcomeSample, bin_conditional_means,
};
use crate::orchestrator::{
    ConservationTolerancePolicy, CoupledPathState, advance_coupled_closed_equity_step,
    advance_coupled_precomputed_stage0_step_with_window_open,
};
use crate::rng::{SimulationError, StepStageRng};
use crate::scenario::{
    ScenarioConfig, ScenarioError, VerifiedScenario, log_poisson_upper_tail,
    verify_ex_ante_calibration_scenario,
};
use crate::sha256::{Sha256Stream, sha256_hex};
use crate::stage0::{
    ConditionedSubstepShock, ConditionedWindowSamplingPolicy, compress_expansion, grow_expansion,
    safe_log_ratio, sample_conditioned_window_substeps, two_sum,
};

const HOURS_PER_DAY: f64 = 24.0;
const HOURS_PER_YEAR: f64 = 8_760.0;
const SCHEDULE_DIGEST_DOMAIN: &[u8] = b"powsec:m3:regime2-conditioning-schedule:v1\0";
const SYNTHETIC_SCHEDULE_DIGEST_DOMAIN: &[u8] = b"powsec:m3:synthetic-conditioning-schedule:v1\0";
const EFFECTIVE_POLICY_DIGEST_DOMAIN: &[u8] = b"powsec:m3:hindcast-effective-policy:v1\0";
const REPORT_SEAL_DIGEST_DOMAIN: &[u8] = b"powsec:m3:regime2-hindcast-report-seal:v1\0";
const QUANTILE_NUMERATORS: [u128; 3] = [1, 10, 19];
const QUANTILE_DENOM: u128 = 20;
const BAND_HIGH_MIN_EXP: i32 = 512;
const BAND_LOW_MAX_EXP: i32 = -512;
const BAND_SHIFT: i32 = 600;
const HIGH_PROMOTE_MAX_EXP: i32 = 420;
const LOW_PROMOTE_MIN_EXP: i32 = -422;

fn normalize_zero(value: f64) -> f64 {
    if value == 0.0 { 0.0 } else { value }
}

pub(crate) fn is_lower_sha256_hex(s: &str) -> bool {
    s.len() == 64
        && s.bytes()
            .all(|b| b.is_ascii_digit() || (b'a'..=b'f').contains(&b))
}

fn format_utc_civil_day(days_since_epoch: i64) -> String {
    // Howard Hinnant's civil_from_days (exact Gregorian inverse of parse_utc_civil_day).
    let z = days_since_epoch + 719_468;
    let era = z.div_euclid(146_097);
    let doe = (z - era * 146_097) as u64;
    let yoe = (doe - doe / 1_460 + doe / 36_524 - doe / 146_096) / 365;
    let y = (yoe as i64) + era * 400;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let d = doy - (153 * mp + 2) / 5 + 1;
    let m = if mp < 10 { mp + 3 } else { mp - 9 };
    let year = y + i64::from(m <= 2);
    format!("{year:04}-{m:02}-{d:02}")
}

fn parse_eod_utc_cutoff_day(timestamp_utc: &str) -> Option<i64> {
    if timestamp_utc.len() != 20 || !timestamp_utc.ends_with("T23:59:59Z") {
        return None;
    }
    parse_utc_civil_day(&timestamp_utc[..10])
}

fn try_reserve_vec<T>(cap: usize, label: &str) -> Result<Vec<T>, HindcastError> {
    let mut v = Vec::new();
    v.try_reserve_exact(cap)
        .map_err(|err| HindcastError::WorkMemoryBudgetExceeded {
            detail: format!("allocation failed for {label} (capacity {cap}): {err}"),
        })?;
    Ok(v)
}

fn try_reserve_vec_path<T>(
    cap: usize,
    path_index: u64,
    label: &'static str,
) -> Result<Vec<T>, PathFailure> {
    let mut v = Vec::new();
    v.try_reserve_exact(cap).map_err(|_| PathFailure {
        path_index,
        step_index: None,
        source: SimulationError::InvalidExogenousState { detail: label },
    })?;
    Ok(v)
}

/// Typed errors returned by `M3` Regime 2 conditioned hindcast validation, execution, and
/// ensemble aggregation.
#[non_exhaustive]
#[derive(Debug, Clone, PartialEq)]
pub enum HindcastError {
    /// Post-load in-memory mutation of [`VerifiedScenario`] fields was detected.
    TamperedVerifiedScenario {
        /// Human-readable description of the tampered provenance or configuration field.
        detail: String,
    },
    /// Scenario `simulation.seed_hex` and `simulation.master_seed` bytes do not agree, or
    /// `dataset_manifest_sha256` / `dataset_manifest_path` is malformed.
    InconsistentScenarioMetadata {
        /// Human-readable explanation of the metadata discrepancy.
        detail: String,
    },
    /// Loaded calibration/evaluation vintages or schedule dates do not match the caller-declared
    /// [`Regime2ExperimentBoundary`].
    ExperimentBoundaryMismatch {
        /// Human-readable explanation of the mismatched vintage pin or calendar boundary.
        detail: String,
    },
    /// Scenario failed strict ex-ante empirical calibration cutoff verification.
    ExAnteCalibration(ScenarioError),
    /// Loaded calibration manifest SHA-256 differed from the digest pinned in scenario config.
    ScenarioManifestDigestMismatch {
        /// SHA-256 digest pinned in `scenario.simulation.dataset_manifest_sha256`.
        config_pinned_sha256: String,
        /// Actual SHA-256 digest of the loaded `verified.dataset_manifest`.
        loaded_manifest_sha256: String,
    },
    /// Evaluation dataset manifest or pinned Table 2 snapshot verification failed.
    Dataset(DatasetError),
    /// Caller-supplied [`HindcastExecutionPolicy`] violated a validation precondition.
    InvalidExecutionPolicy {
        /// Human-readable description of the violated precondition.
        detail: String,
    },
    /// Resolved Monte Carlo path count $M$ was zero.
    ZeroPathsRequested,
    /// Requested `paths * total_steps` overflowed `u64` or exceeded `max_mc_step_evaluations`.
    McStepBudgetExceeded {
        /// Requested `paths * total_steps` evaluations (`u64::MAX` on overflow).
        requested_step_evaluations: u64,
        /// Configured `simulation.max_mc_step_evaluations` ceiling.
        max_mc_step_evaluations: u64,
    },
    /// Explicit work or resident-memory ceiling in [`HindcastExecutionPolicy`] was exceeded or
    /// fallible vector reservation failed.
    WorkMemoryBudgetExceeded {
        /// Human-readable description of the breached ceiling or failed reservation.
        detail: String,
    },
    /// Daily AI conditioning schedule failed bounds, authenticity, completeness, or consistency.
    InvalidConditioningSchedule {
        /// Human-readable validation failure detail.
        detail: String,
    },
    /// Daily UTC calendar verification failed.
    Cadence(CadenceError),
    /// Scenario step grid does not exactly and uniformly partition each 24-hour UTC day.
    StepGridMismatch {
        /// Number of UTC calendar days in the conditioning schedule.
        schedule_days: usize,
        /// Scenario regular step size in hours.
        time_step_hours: f64,
        /// Scenario total step count.
        total_steps: u64,
        /// Scenario final step size in hours.
        final_step_hours: f64,
    },
    /// Unconditional Poisson prior upper tail over the 24-hour conditioning window exceeded
    /// `posterior_jump_tail_mass_tol`.
    WindowPriorJumpTailExceedsTolerance {
        /// Duration of the conditioning window in hours (`24.0`).
        window_hours: f64,
        /// Underlying scenario tail-truncation or parameter error.
        source: ScenarioError,
    },
    /// Configured price-bin grid policy or conditional binning failed.
    PriceBinGrid(LegacyMatchingError),
    /// Construction of the dedicated Rayon thread pool failed.
    ThreadPoolBuild {
        /// Underlying thread-pool builder error string.
        detail: String,
    },
    /// Lowest-index trajectory failed during initialization or coupled step execution.
    PathSimulation {
        /// Zero-based path index.
        path_index: u64,
        /// Exact zero-based failing step index, or `None` if initialization failed before step 0.
        step_index: Option<u64>,
        /// Original simulation error.
        source: SimulationError,
    },
    /// Attempted to summarize an empty ensemble sample vector.
    EmptyEnsembleSample {
        /// Diagnostic label identifying the summarized metric.
        context: String,
    },
    /// Encountered a non-finite value, overflow, or invalid quantile bound while summarizing.
    NonFiniteEnsembleSample {
        /// Diagnostic label identifying the summarized metric.
        context: String,
    },
}

impl fmt::Display for HindcastError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::TamperedVerifiedScenario { detail } => {
                write!(f, "tampered VerifiedScenario rejected: {detail}")
            }
            Self::InconsistentScenarioMetadata { detail } => {
                write!(f, "inconsistent scenario replay metadata: {detail}")
            }
            Self::ExperimentBoundaryMismatch { detail } => {
                write!(f, "experiment boundary mismatch: {detail}")
            }
            Self::ExAnteCalibration(err) => {
                write!(f, "ex-ante calibration verification failed: {err}")
            }
            Self::ScenarioManifestDigestMismatch {
                config_pinned_sha256,
                loaded_manifest_sha256,
            } => write!(
                f,
                "calibration manifest digest mismatch: config pins {config_pinned_sha256}, loaded manifest is {loaded_manifest_sha256}"
            ),
            Self::Dataset(err) => write!(f, "evaluation dataset verification failed: {err}"),
            Self::InvalidExecutionPolicy { detail } => {
                write!(f, "invalid hindcast execution policy: {detail}")
            }
            Self::ZeroPathsRequested => {
                f.write_str("hindcast execution requires at least one Monte Carlo path")
            }
            Self::McStepBudgetExceeded {
                requested_step_evaluations,
                max_mc_step_evaluations,
            } => write!(
                f,
                "hindcast step evaluations ({requested_step_evaluations}) exceed max_mc_step_evaluations ({max_mc_step_evaluations})"
            ),
            Self::WorkMemoryBudgetExceeded { detail } => {
                write!(f, "hindcast work/memory budget exceeded: {detail}")
            }
            Self::InvalidConditioningSchedule { detail } => {
                write!(f, "invalid daily AI conditioning schedule: {detail}")
            }
            Self::Cadence(err) => write!(f, "daily conditioning cadence error: {err}"),
            Self::StepGridMismatch {
                schedule_days,
                time_step_hours,
                total_steps,
                final_step_hours,
            } => write!(
                f,
                "step grid mismatch for {schedule_days} schedule days: time_step_hours={time_step_hours}, total_steps={total_steps}, final_step_hours={final_step_hours}"
            ),
            Self::WindowPriorJumpTailExceedsTolerance {
                window_hours,
                source,
            } => write!(
                f,
                "prior jump tail over {window_hours}h window exceeded tolerance: {source}"
            ),
            Self::PriceBinGrid(err) => write!(f, "price-bin grid error: {err}"),
            Self::ThreadPoolBuild { detail } => {
                write!(f, "dedicated Rayon thread pool build failed: {detail}")
            }
            Self::PathSimulation {
                path_index,
                step_index,
                source,
            } => {
                write!(f, "hindcast path {path_index} failed ")?;
                match step_index {
                    Some(step) => write!(f, "at step {step}: {source}"),
                    None => write!(f, "before step 0: {source}"),
                }
            }
            Self::EmptyEnsembleSample { context } => {
                write!(f, "cannot summarize empty ensemble sample for {context}")
            }
            Self::NonFiniteEnsembleSample { context } => {
                write!(f, "non-finite ensemble sample or mean for {context}")
            }
        }
    }
}

impl std::error::Error for HindcastError {
    fn source(&self) -> Option<&(dyn std::error::Error + 'static)> {
        match self {
            Self::ExAnteCalibration(err) => Some(err),
            Self::Dataset(err) => Some(err),
            Self::Cadence(err) => Some(err),
            Self::WindowPriorJumpTailExceedsTolerance { source, .. } => Some(source),
            Self::PriceBinGrid(err) => Some(err),
            Self::PathSimulation { source, .. } => Some(source),
            _ => None,
        }
    }
}

/// One UTC calendar day in the `M3` Regime 2 AI/HPC equity conditioning schedule.
#[derive(Debug, Clone, PartialEq)]
pub struct DailyAiConditioningSlot {
    /// Strict ASCII UTC calendar date (`YYYY-MM-DD`).
    pub date_utc: String,
    /// Whether NYSE/NASDAQ equity markets traded on `date_utc`.
    pub ai_market_open: bool,
    /// Observed AI/HPC benchmark log return (`Some(finite)` iff `ai_market_open == true`).
    pub observed_ai_log_return: Option<f64>,
}

fn validate_conditioning_schedule(
    schedule: &[DailyAiConditioningSlot],
) -> Result<(), HindcastError> {
    if schedule.is_empty() {
        return Err(HindcastError::InvalidConditioningSchedule {
            detail: String::from("conditioning schedule cannot be empty"),
        });
    }
    for (index, slot) in schedule.iter().enumerate() {
        if parse_utc_civil_day(&slot.date_utc).is_none() {
            return Err(HindcastError::Cadence(CadenceError::InvalidUtcDate {
                index,
            }));
        }
        match (slot.ai_market_open, slot.observed_ai_log_return) {
            (true, Some(y)) => {
                if !y.is_finite() {
                    return Err(HindcastError::InvalidConditioningSchedule {
                        detail: format!(
                            "non-finite observed AI log return on open session {} (slot {index})",
                            slot.date_utc
                        ),
                    });
                }
            }
            (true, None) => {
                return Err(HindcastError::InvalidConditioningSchedule {
                    detail: format!(
                        "open equity session {} (slot {index}) is missing observed_ai_log_return",
                        slot.date_utc
                    ),
                });
            }
            (false, Some(_)) => {
                return Err(HindcastError::InvalidConditioningSchedule {
                    detail: format!(
                        "closed equity session {} (slot {index}) must not carry observed_ai_log_return",
                        slot.date_utc
                    ),
                });
            }
            (false, None) => {}
        }
    }
    if schedule.len() > 1 {
        let cadence_slots: Vec<UtcDailyGridSlot<&str>> = schedule
            .iter()
            .map(|slot| UtcDailyGridSlot {
                date_utc: slot.date_utc.as_str(),
                loss: Some(0.0),
            })
            .collect();
        verify_utc_daily_cadence(&cadence_slots).map_err(HindcastError::Cadence)?;
    }
    Ok(())
}

/// Builds a validated contiguous UTC daily AI/HPC conditioning schedule from Table 2
/// observations covering `[start_date_utc, end_date_utc]` inclusive.
///
/// This helper validates boundary alignment, contiguity, and open/closed nullability only; it does
/// **not** authenticate empirical provenance against a manifest. Use
/// [`load_verified_regime2_conditioning_schedule`] for [`execute_regime2_hindcast`].
///
/// # Errors
///
/// Returns [`HindcastError`] if either boundary date is invalid or reversed, boundary dates are
/// missing from the filtered observations, any calendar day is skipped or duplicated, or any row
/// violates `ai_market_open == ai_index_log_return.is_some()` or finiteness.
pub fn build_daily_ai_conditioning_schedule(
    observations: &[BtcSpotAndAiIndexRecord],
    start_date_utc: &str,
    end_date_utc: &str,
) -> Result<Vec<DailyAiConditioningSlot>, HindcastError> {
    let start_day = parse_utc_civil_day(start_date_utc).ok_or_else(|| {
        HindcastError::InvalidConditioningSchedule {
            detail: format!("invalid start_date_utc `{start_date_utc}`"),
        }
    })?;
    let end_day = parse_utc_civil_day(end_date_utc).ok_or_else(|| {
        HindcastError::InvalidConditioningSchedule {
            detail: format!("invalid end_date_utc `{end_date_utc}`"),
        }
    })?;
    if start_day > end_day {
        return Err(HindcastError::InvalidConditioningSchedule {
            detail: format!(
                "start_date_utc `{start_date_utc}` exceeds end_date_utc `{end_date_utc}`"
            ),
        });
    }

    let mut schedule = Vec::new();
    for (index, obs) in observations.iter().enumerate() {
        let obs_day = parse_utc_civil_day(&obs.date_utc).ok_or(HindcastError::Cadence(
            CadenceError::InvalidUtcDate { index },
        ))?;
        if obs_day >= start_day && obs_day <= end_day {
            schedule.push(DailyAiConditioningSlot {
                date_utc: obs.date_utc.clone(),
                ai_market_open: obs.ai_market_open,
                observed_ai_log_return: obs.ai_index_log_return,
            });
        }
    }

    let (Some(first), Some(last)) = (schedule.first(), schedule.last()) else {
        return Err(HindcastError::InvalidConditioningSchedule {
            detail: format!("no Table 2 observations found in [{start_date_utc}, {end_date_utc}]"),
        });
    };
    if first.date_utc != start_date_utc || last.date_utc != end_date_utc {
        return Err(HindcastError::InvalidConditioningSchedule {
            detail: format!(
                "filtered schedule bounds [{}, {}] do not match requested [{start_date_utc}, {end_date_utc}]",
                first.date_utc, last.date_utc
            ),
        });
    }

    validate_conditioning_schedule(&schedule)?;
    Ok(schedule)
}

/// Replay provenance metadata binding the conditioning calendar and observed AI/HPC returns to an
/// empirical evaluation manifest and SHA-256-pinned Table 2 snapshot (`PSM-REQ-008`).
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct HindcastConditioningProvenance {
    /// Expected end-of-day UTC calibration origin cutoff (`YYYY-MM-DDT23:59:59Z`).
    pub origin_cutoff_utc: String,
    /// Repository-relative path to the empirical evaluation dataset manifest.
    pub evaluation_manifest_path: String,
    /// Exact 64-char lowercase hex SHA-256 digest of the evaluation manifest bytes.
    pub evaluation_manifest_sha256: String,
    /// Repository-relative path to the pinned Table 2 snapshot inside the evaluation manifest.
    pub evaluation_table2_path: String,
    /// Exact 64-char lowercase hex SHA-256 digest of the raw Table 2 snapshot bytes.
    pub evaluation_table2_sha256: String,
    /// First evaluated UTC date (`origin_day + 1`).
    pub start_date_utc: String,
    /// Last evaluated UTC date (inclusive).
    pub end_date_utc: String,
    /// Total contiguous UTC calendar days in the evaluation window.
    pub schedule_days: usize,
    /// Number of open US equity sessions in the evaluation window.
    pub open_equity_sessions: usize,
    /// Number of closed US equity days in the evaluation window.
    pub closed_equity_days: usize,
    /// Deterministic SHA-256 digest over `(origin_cutoff_utc, eval_manifest_sha256, eval_table2_sha256, slots)`.
    pub schedule_sha256: String,
}

/// Opaque SHA-256-verified empirical `M3` Regime 2 conditioning schedule bound to an exact
/// calibration origin cutoff and evaluation manifest vintage.
///
/// Constructed exclusively via [`load_verified_regime2_conditioning_schedule`].
#[derive(Debug, Clone, PartialEq)]
pub struct VerifiedConditioningSchedule {
    origin_cutoff_utc: String,
    evaluation_manifest_path: String,
    evaluation_manifest_sha256: String,
    evaluation_table2_path: String,
    evaluation_table2_sha256: String,
    start_date_utc: String,
    end_date_utc: String,
    open_equity_sessions: usize,
    closed_equity_days: usize,
    schedule_sha256: String,
    slots: Vec<DailyAiConditioningSlot>,
}

impl VerifiedConditioningSchedule {
    /// Returns the expected end-of-day UTC calibration origin cutoff (`YYYY-MM-DDT23:59:59Z`).
    #[must_use]
    pub fn origin_cutoff_utc(&self) -> &str {
        &self.origin_cutoff_utc
    }

    /// Returns the repository-relative path of the verified empirical evaluation manifest.
    #[must_use]
    pub fn evaluation_manifest_path(&self) -> &str {
        &self.evaluation_manifest_path
    }

    /// Returns the lowercase SHA-256 digest of the evaluation manifest raw bytes.
    #[must_use]
    pub fn evaluation_manifest_sha256(&self) -> &str {
        &self.evaluation_manifest_sha256
    }

    /// Returns the repository-relative path of the pinned Table 2 snapshot.
    #[must_use]
    pub fn evaluation_table2_path(&self) -> &str {
        &self.evaluation_table2_path
    }

    /// Returns the lowercase SHA-256 digest of the raw Table 2 snapshot bytes.
    #[must_use]
    pub fn evaluation_table2_sha256(&self) -> &str {
        &self.evaluation_table2_sha256
    }

    /// Returns the automatically derived first evaluated UTC date (`origin_day + 1`).
    #[must_use]
    pub fn start_date_utc(&self) -> &str {
        &self.start_date_utc
    }

    /// Returns the inclusive final evaluated UTC date.
    #[must_use]
    pub fn end_date_utc(&self) -> &str {
        &self.end_date_utc
    }

    /// Returns the number of open US equity sessions in the schedule.
    #[must_use]
    pub const fn open_equity_sessions(&self) -> usize {
        self.open_equity_sessions
    }

    /// Returns the number of closed US equity days in the schedule.
    #[must_use]
    pub const fn closed_equity_days(&self) -> usize {
        self.closed_equity_days
    }

    /// Returns the deterministic SHA-256 digest of the schedule provenance and slots.
    #[must_use]
    pub fn schedule_sha256(&self) -> &str {
        &self.schedule_sha256
    }

    /// Returns the read-only slice of verified contiguous UTC daily conditioning slots.
    #[must_use]
    pub fn slots(&self) -> &[DailyAiConditioningSlot] {
        &self.slots
    }

    /// Returns the total number of UTC calendar days in the verified schedule.
    #[must_use]
    pub const fn len(&self) -> usize {
        self.slots.len()
    }

    /// Returns `true` if the schedule contains zero days (never true for valid instances).
    #[must_use]
    pub const fn is_empty(&self) -> bool {
        self.slots.is_empty()
    }

    /// Projects this verified schedule's cryptographic provenance into
    /// [`HindcastConditioningProvenance`].
    #[must_use]
    pub fn provenance(&self) -> HindcastConditioningProvenance {
        HindcastConditioningProvenance {
            origin_cutoff_utc: self.origin_cutoff_utc.clone(),
            evaluation_manifest_path: self.evaluation_manifest_path.clone(),
            evaluation_manifest_sha256: self.evaluation_manifest_sha256.clone(),
            evaluation_table2_path: self.evaluation_table2_path.clone(),
            evaluation_table2_sha256: self.evaluation_table2_sha256.clone(),
            start_date_utc: self.start_date_utc.clone(),
            end_date_utc: self.end_date_utc.clone(),
            schedule_days: self.slots.len(),
            open_equity_sessions: self.open_equity_sessions,
            closed_equity_days: self.closed_equity_days,
            schedule_sha256: self.schedule_sha256.clone(),
        }
    }
}

fn compute_schedule_sha256(
    origin_cutoff_utc: &str,
    evaluation_manifest_sha256: &str,
    evaluation_table2_sha256: &str,
    slots: &[DailyAiConditioningSlot],
) -> String {
    let mut preimage = Vec::new();
    preimage.extend_from_slice(SCHEDULE_DIGEST_DOMAIN);
    preimage.extend_from_slice(origin_cutoff_utc.as_bytes());
    preimage.push(0);
    preimage.extend_from_slice(evaluation_manifest_sha256.as_bytes());
    preimage.push(0);
    preimage.extend_from_slice(evaluation_table2_sha256.as_bytes());
    preimage.push(0);
    preimage.extend_from_slice(&(slots.len() as u64).to_le_bytes());
    for slot in slots {
        preimage.extend_from_slice(slot.date_utc.as_bytes());
        preimage.push(0);
        preimage.push(u8::from(slot.ai_market_open));
        match slot.observed_ai_log_return {
            None => preimage.push(0),
            Some(y) => {
                preimage.push(1);
                preimage.extend_from_slice(&y.to_bits().to_le_bytes());
            }
        }
    }
    sha256_hex(&preimage)
}

/// Loads and cryptographically authenticates an empirical `M3` Regime 2 conditioning schedule from
/// an empirical evaluation manifest's sole SHA-256-pinned Table 2 snapshot.
///
/// # Guarantees
///
/// - Verifies `evaluation_manifest_rel_path` via [`verify_dataset_manifest_file`] and requires
///   `DatasetMode::Empirical` with exactly one `DatasetTableKind::BtcSpotAndAiIndexDaily` source.
/// - Requires `expected_origin_cutoff_utc` to end with exact `T23:59:59Z` and a valid Gregorian
///   civil date `origin_day`, and automatically derives `start_date_utc = origin_day + 1` so
///   callers cannot shift the window backward onto `origin_day` or forward skipping unsimulated days.
/// - Requires `eval_manifest.cutoff_utc > expected_origin_cutoff_utc` and
///   `end_date_utc <= eval_manifest.cutoff_utc[..10]`.
/// - Builds and validates the contiguous UTC daily slots directly from the SHA-256-verified
///   Table 2 rows and computes a deterministic `schedule_sha256` digest over
///   `(origin_cutoff_utc, eval_manifest_sha256, eval_table2_sha256, slots)`.
///
/// # Caller requirements
///
/// Supply the repository root directory containing `data/`, a safe repository-relative empirical
/// evaluation manifest path, a valid [`DatasetVerificationPolicy`], the exact end-of-day UTC
/// calibration origin cutoff (`YYYY-MM-DDT23:59:59Z`), and inclusive `end_date_utc` (`YYYY-MM-DD`).
///
/// # Errors
///
/// Returns [`HindcastError::Dataset`] on manifest/pin/Table 2 failures,
/// [`HindcastError::InvalidConditioningSchedule`] on non-empirical mode, missing/duplicate Table 2
/// sources, invalid/malformed origin cutoff or end date, non-causal vintage ordering, or missing
/// boundary rows, and [`HindcastError::Cadence`] on any calendar gap or duplicate date.
///
/// # Cancellation and commit point
///
/// Read-only filesystem verification; performs no repository writes and returns a fully validated
/// value only on `Ok`.
///
/// # Non-guarantees
///
/// Does not verify that a particular scenario config matches `expected_origin_cutoff_utc`; that
/// parity check is enforced by [`execute_regime2_hindcast`].
///
/// # Examples
///
/// ```no_run
/// use std::path::Path;
/// use powsec_core::dataset::DatasetVerificationPolicy;
/// use powsec_core::hindcast::load_verified_regime2_conditioning_schedule;
///
/// # fn main() -> Result<(), Box<dyn std::error::Error>> {
/// let dp = DatasetVerificationPolicy {
///     max_json_depth: 32,
///     signaling_share_abs_tol: 1.0e-6,
/// };
/// let schedule = load_verified_regime2_conditioning_schedule(
///     Path::new("../../.."),
///     "data/empirical-m3-eval-20261206-r2-manifest.json",
///     &dp,
///     "2026-02-17T23:59:59Z",
///     "2026-12-06",
/// )?;
/// assert_eq!(schedule.start_date_utc(), "2026-02-18");
/// assert_eq!(schedule.len(), 292);
/// # Ok(())
/// # }
/// ```
pub fn load_verified_regime2_conditioning_schedule(
    repo_root: &Path,
    evaluation_manifest_rel_path: &str,
    dataset_policy: &DatasetVerificationPolicy,
    expected_origin_cutoff_utc: &str,
    end_date_utc: &str,
) -> Result<VerifiedConditioningSchedule, HindcastError> {
    let origin_day = parse_eod_utc_cutoff_day(expected_origin_cutoff_utc).ok_or_else(|| {
        HindcastError::InvalidConditioningSchedule {
            detail: format!(
                "expected_origin_cutoff_utc `{expected_origin_cutoff_utc}` must be a valid UTC date ending with T23:59:59Z"
            ),
        }
    })?;
    let end_day = parse_utc_civil_day(end_date_utc).ok_or_else(|| {
        HindcastError::InvalidConditioningSchedule {
            detail: format!("invalid end_date_utc `{end_date_utc}`"),
        }
    })?;
    let start_day =
        origin_day
            .checked_add(1)
            .ok_or_else(|| HindcastError::InvalidConditioningSchedule {
                detail: String::from("origin_day + 1 overflows civil day range"),
            })?;
    let start_date_utc = format_utc_civil_day(start_day);
    if start_day > end_day {
        return Err(HindcastError::InvalidConditioningSchedule {
            detail: format!(
                "derived start_date_utc `{start_date_utc}` exceeds end_date_utc `{end_date_utc}`"
            ),
        });
    }

    let eval_manifest =
        verify_dataset_manifest_file(repo_root, evaluation_manifest_rel_path, dataset_policy)
            .map_err(HindcastError::Dataset)?;
    if eval_manifest.dataset_mode != DatasetMode::Empirical {
        return Err(HindcastError::InvalidConditioningSchedule {
            detail: format!(
                "evaluation manifest `{evaluation_manifest_rel_path}` must have dataset_mode=empirical"
            ),
        });
    }
    if eval_manifest.cutoff_utc.as_str() <= expected_origin_cutoff_utc {
        return Err(HindcastError::InvalidConditioningSchedule {
            detail: format!(
                "evaluation manifest cutoff `{}` must be strictly after origin cutoff `{expected_origin_cutoff_utc}`",
                eval_manifest.cutoff_utc
            ),
        });
    }
    let Some(cutoff_date) = eval_manifest.cutoff_utc.get(..10) else {
        return Err(HindcastError::InvalidConditioningSchedule {
            detail: format!(
                "malformed evaluation manifest cutoff `{}`",
                eval_manifest.cutoff_utc
            ),
        });
    };
    let eval_cutoff_day = parse_utc_civil_day(cutoff_date).ok_or_else(|| {
        HindcastError::InvalidConditioningSchedule {
            detail: format!(
                "malformed evaluation manifest cutoff date `{}`",
                eval_manifest.cutoff_utc
            ),
        }
    })?;
    if end_day > eval_cutoff_day {
        return Err(HindcastError::InvalidConditioningSchedule {
            detail: format!(
                "end_date_utc `{end_date_utc}` exceeds evaluation manifest cutoff date `{cutoff_date}`"
            ),
        });
    }

    let (t2_source, t2_wire) = load_verified_empirical_table_from_manifest(
        repo_root,
        &eval_manifest,
        dataset_policy,
        DatasetTableKind::BtcSpotAndAiIndexDaily,
        "Table 2",
    )
    .map_err(HindcastError::Dataset)?;
    let t2 = parse_btc_spot_and_ai_index_daily(&t2_wire, &t2_source.path)
        .map_err(HindcastError::Dataset)?;
    let evaluation_table2_path = t2_source.path;
    let evaluation_table2_sha256 = t2_source.sha256;

    let slots = build_daily_ai_conditioning_schedule(
        &t2.daily_observations,
        &start_date_utc,
        end_date_utc,
    )?;
    let open_equity_sessions = slots.iter().filter(|s| s.ai_market_open).count();
    let closed_equity_days = slots.len() - open_equity_sessions;
    let schedule_sha256 = compute_schedule_sha256(
        expected_origin_cutoff_utc,
        &eval_manifest.manifest_sha256,
        &evaluation_table2_sha256,
        &slots,
    );

    Ok(VerifiedConditioningSchedule {
        origin_cutoff_utc: String::from(expected_origin_cutoff_utc),
        evaluation_manifest_path: String::from(evaluation_manifest_rel_path),
        evaluation_manifest_sha256: eval_manifest.manifest_sha256,
        evaluation_table2_path,
        evaluation_table2_sha256,
        start_date_utc,
        end_date_utc: String::from(end_date_utc),
        open_equity_sessions,
        closed_equity_days,
        schedule_sha256,
        slots,
    })
}

/// Inclusive UTC date interval identifying a disclosed corporate BTC sale window (e.g., Form 8-K).
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct HindcastSaleWindowSpec {
    /// Configured corporate treasury identifier (`scenario.engine5_liquidity_cascade.corporate_treasuries[j].entity_id`).
    pub entity_id: String,
    /// First included UTC date (`YYYY-MM-DD`).
    pub start_date_utc: String,
    /// Last included UTC date (`YYYY-MM-DD`).
    pub end_date_utc: String,
}

/// Caller-declared cryptographic and calendar experiment contract binding an empirical `M3`
/// Regime 2 hindcast to exact calibration and evaluation dataset vintages and date bounds
/// (`PSM-REQ-002`, `PSM-REQ-008`; no hard-coded calendar literals inside `powsec-core`).
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Regime2ExperimentBoundary {
    /// Expected 64-character lowercase hex SHA-256 digest of the ex-ante calibration manifest.
    pub expected_calibration_manifest_sha256: String,
    /// Expected 64-character lowercase hex SHA-256 digest of the evaluation dataset manifest.
    pub expected_evaluation_manifest_sha256: String,
    /// Expected exact end-of-day UTC calibration origin cutoff (`YYYY-MM-DDT23:59:59Z`).
    pub expected_origin_cutoff_utc: String,
    /// Expected first evaluated UTC date (`YYYY-MM-DD`, must equal `origin_day + 1`).
    pub expected_start_date_utc: String,
    /// Expected inclusive final evaluated UTC date (`YYYY-MM-DD`).
    pub expected_end_date_utc: String,
}

/// Explicit caller-supplied execution policy for `M3` Regime 2 hindcasts (`PSM-REQ-002`; no
/// `Default` implementation).
#[derive(Debug, Clone, PartialEq)]
pub struct HindcastExecutionPolicy {
    /// Rayon worker thread count (`0` uses the ambient global pool; `>= 1` builds a dedicated pool).
    pub rayon_threads: usize,
    /// Optional path-count override replacing `scenario.simulation.monte_carlo_paths`.
    pub override_paths: Option<u32>,
    /// Optional 64-character lowercase hex SHA-256 digest of the governing runtime policy file.
    pub policy_sha256: Option<String>,
    /// Inclusive RFC 3339 UTC ex-ante calibration cutoff timestamp (`YYYY-MM-DDTHH:MM:SSZ`).
    pub max_calibration_cutoff_utc: String,
    /// Optional declared empirical experiment boundary enforced by [`execute_regime2_hindcast`] so
    /// shifted matching vintages cannot masquerade as the canonical experiment.
    pub expected_experiment_boundary: Option<Regime2ExperimentBoundary>,
    /// Explicit maximum allowed substeps per 24-hour UTC day (`>= 1`).
    pub max_substeps_per_day: u32,
    /// Explicit maximum allowed completed retarget epochs retained per trajectory (`>= 1`).
    pub max_completed_epochs_per_path: usize,
    /// Explicit maximum allowed retained `paths * schedule_days` daily path records (`>= 1`).
    pub max_retained_path_day_records: usize,
    /// Explicit maximum allowed retained + concurrent workspace memory estimate in bytes (`>= 1`),
    /// checked before price-bin grid construction or worker slot allocation.
    pub max_workspace_bytes: usize,
    /// Per-step cash, BTC inventory, and OTC buffer conservation tolerances.
    pub conservation_policy: ConservationTolerancePolicy,
    /// Non-empty, duplicate-free cohort indices classified as AI/HPC pivot miners.
    pub ai_pivot_cohort_indices: Vec<usize>,
    /// Non-empty, duplicate-free cohort indices classified as pure-play miners (disjoint from AI pivot).
    pub pure_play_cohort_indices: Vec<usize>,
    /// Disclosed corporate BTC sale windows aggregated as true pathwise daily sums.
    pub corporate_sale_windows: Vec<HindcastSaleWindowSpec>,
    /// Explicit BTC price-bin grid definition for Table 3 Rows 9–10 conditional curves.
    pub price_bin_grid_policy: PriceBinGridPolicy,
    /// Number of consecutive UTC calendar days per exit-cascade window (Table 3 Row 12, `>= 1`).
    pub exit_cascade_window_days: usize,
}

impl HindcastExecutionPolicy {
    /// Computes a deterministic SHA-256 digest over all resolved mathematical and budget fields of
    /// this execution policy (excluding `rayon_threads`, which is recorded separately and does not
    /// alter numerical outputs) so in-memory policy mutations (such as cohort-group swaps) have a
    /// distinct replay identity even when `policy_sha256` is `None`.
    ///
    /// # Guarantees
    ///
    /// - Commits to `override_paths`, `policy_sha256`, `max_calibration_cutoff_utc`,
    ///   `expected_experiment_boundary`, `max_substeps_per_day`,
    ///   `max_completed_epochs_per_path`, `max_retained_path_day_records`,
    ///   `max_workspace_bytes`, `conservation_policy` (via `f64::to_bits()`),
    ///   `ai_pivot_cohort_indices`, `pure_play_cohort_indices`, `corporate_sale_windows`,
    ///   `price_bin_grid_policy` (via `f64::to_bits()`), and `exit_cascade_window_days`.
    /// - Intentionally excludes `rayon_threads` so thread-count-invariant runs share the same
    ///   resolved mathematical policy digest.
    /// - Returns a 64-character lowercase hexadecimal SHA-256 digest and never fails or panics.
    ///
    /// # Caller requirements
    ///
    /// Can be called on any [`HindcastExecutionPolicy`] value; does not require prior policy
    /// validation.
    ///
    /// # Cancellation and commit point
    ///
    /// Pure synchronous in-memory hashing with no side effects or I/O.
    ///
    /// # Non-guarantees
    ///
    /// - Computes an in-memory structural identity of the Rust struct fields, not a verified file
    ///   digest of an external CLI JSON policy file (`policy_sha256` remains a separate optional
    ///   caller-supplied file digest).
    /// - Does not validate that cohort indices, tolerances, or window dates are legal for a
    ///   particular scenario.
    ///
    /// # Examples
    ///
    /// ```
    /// use powsec_core::hindcast::HindcastExecutionPolicy;
    /// use powsec_core::legacy_matching::PriceBinGridPolicy;
    /// use powsec_core::orchestrator::ConservationTolerancePolicy;
    ///
    /// let mut p = HindcastExecutionPolicy {
    ///     rayon_threads: 1,
    ///     override_paths: Some(8),
    ///     policy_sha256: None,
    ///     max_calibration_cutoff_utc: String::from("2026-02-17T23:59:59Z"),
    ///     expected_experiment_boundary: None,
    ///     max_substeps_per_day: 24,
    ///     max_completed_epochs_per_path: 128,
    ///     max_retained_path_day_records: 10_000,
    ///     max_workspace_bytes: 16 * 1024 * 1024,
    ///     conservation_policy: ConservationTolerancePolicy {
    ///         btc_abs_tol: 1.0e-9,
    ///         btc_rel_tol: 1.0e-12,
    ///         usd_abs_tol: 1.0e-4,
    ///         usd_rel_tol: 1.0e-12,
    ///     },
    ///     ai_pivot_cohort_indices: vec![1],
    ///     pure_play_cohort_indices: vec![0, 2, 3],
    ///     corporate_sale_windows: Vec::new(),
    ///     price_bin_grid_policy: PriceBinGridPolicy {
    ///         lower_bound_usd: 25_000.0,
    ///         bin_width_usd: 5_000.0,
    ///         bin_count: 16,
    ///     },
    ///     exit_cascade_window_days: 30,
    /// };
    /// let d1 = p.effective_policy_sha256();
    /// p.rayon_threads = 4;
    /// assert_eq!(d1, p.effective_policy_sha256());
    /// std::mem::swap(&mut p.ai_pivot_cohort_indices, &mut p.pure_play_cohort_indices);
    /// assert_ne!(d1, p.effective_policy_sha256());
    /// ```
    #[must_use]
    pub fn effective_policy_sha256(&self) -> String {
        fn push_str(buf: &mut Vec<u8>, s: &str) {
            buf.extend_from_slice(&(s.len() as u64).to_le_bytes());
            buf.extend_from_slice(s.as_bytes());
        }
        fn push_f64(buf: &mut Vec<u8>, v: f64) {
            buf.extend_from_slice(&v.to_bits().to_le_bytes());
        }

        let mut buf = Vec::with_capacity(512);
        buf.extend_from_slice(EFFECTIVE_POLICY_DIGEST_DOMAIN);
        match self.override_paths {
            None => buf.push(0),
            Some(p) => {
                buf.push(1);
                buf.extend_from_slice(&p.to_le_bytes());
            }
        }
        match &self.policy_sha256 {
            None => buf.push(0),
            Some(s) => {
                buf.push(1);
                push_str(&mut buf, s);
            }
        }
        push_str(&mut buf, &self.max_calibration_cutoff_utc);
        match &self.expected_experiment_boundary {
            None => buf.push(0),
            Some(b) => {
                buf.push(1);
                push_str(&mut buf, &b.expected_calibration_manifest_sha256);
                push_str(&mut buf, &b.expected_evaluation_manifest_sha256);
                push_str(&mut buf, &b.expected_origin_cutoff_utc);
                push_str(&mut buf, &b.expected_start_date_utc);
                push_str(&mut buf, &b.expected_end_date_utc);
            }
        }
        buf.extend_from_slice(&self.max_substeps_per_day.to_le_bytes());
        buf.extend_from_slice(&(self.max_completed_epochs_per_path as u64).to_le_bytes());
        buf.extend_from_slice(&(self.max_retained_path_day_records as u64).to_le_bytes());
        buf.extend_from_slice(&(self.max_workspace_bytes as u64).to_le_bytes());
        push_f64(&mut buf, self.conservation_policy.btc_abs_tol);
        push_f64(&mut buf, self.conservation_policy.btc_rel_tol);
        push_f64(&mut buf, self.conservation_policy.usd_abs_tol);
        push_f64(&mut buf, self.conservation_policy.usd_rel_tol);
        buf.extend_from_slice(&(self.ai_pivot_cohort_indices.len() as u64).to_le_bytes());
        for &idx in &self.ai_pivot_cohort_indices {
            buf.extend_from_slice(&(idx as u64).to_le_bytes());
        }
        buf.extend_from_slice(&(self.pure_play_cohort_indices.len() as u64).to_le_bytes());
        for &idx in &self.pure_play_cohort_indices {
            buf.extend_from_slice(&(idx as u64).to_le_bytes());
        }
        buf.extend_from_slice(&(self.corporate_sale_windows.len() as u64).to_le_bytes());
        for win in &self.corporate_sale_windows {
            push_str(&mut buf, &win.entity_id);
            push_str(&mut buf, &win.start_date_utc);
            push_str(&mut buf, &win.end_date_utc);
        }
        push_f64(&mut buf, self.price_bin_grid_policy.lower_bound_usd);
        push_f64(&mut buf, self.price_bin_grid_policy.bin_width_usd);
        buf.extend_from_slice(&(self.price_bin_grid_policy.bin_count as u64).to_le_bytes());
        buf.extend_from_slice(&(self.exit_cascade_window_days as u64).to_le_bytes());
        sha256_hex(&buf)
    }
}

/// Empirical point mean and Hyndman-Fan Type 7 quantiles at [`crate::scoring::QUANTILE_LEVELS`] (`[0.05, 0.50, 0.95]`).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct EnsembleSummary {
    /// Number of observations included in the summary (`>= 1`).
    pub sample_count: usize,
    /// Residual-corrected exponent-banded Shewchuk expansion arithmetic sample mean.
    pub point_mean: f64,
    /// Empirical continuous quantiles at `[0.05, 0.50, 0.95]` (`QUANTILE_LEVELS`).
    pub quantiles: [f64; 3],
}

pub(crate) fn two_prod_fma(a: f64, b: f64) -> (f64, f64) {
    let prod = a * b;
    let err = libm::fma(a, b, -prod);
    (prod, err)
}

fn eval_expansion_quotient(e: &mut Vec<f64>, denom: f64, scale_exp: i32) -> f64 {
    compress_expansion(e);
    let Some((&top, prefix)) = e.split_last() else {
        return 0.0;
    };
    let q0 = top / denom;
    let r0 = libm::fma(-q0, denom, top);
    let mut rem_exp = prefix.to_vec();
    grow_expansion(&mut rem_exp, r0);
    compress_expansion(&mut rem_exp);
    let Some((&r_top, rem_prefix)) = rem_exp.split_last() else {
        return libm::scalbn(q0, scale_exp);
    };
    let dq1 = r_top / denom;
    let r1 = libm::fma(-dq1, denom, r_top);
    let mut rem2 = rem_prefix.to_vec();
    grow_expansion(&mut rem2, r1);
    compress_expansion(&mut rem2);
    let r2_top = rem2.last().copied().unwrap_or(0.0);

    let (q_hi, q_lo) = two_sum(q0, dq1);
    let q = q_hi + (q_lo + (r2_top / denom));
    libm::scalbn(q, scale_exp)
}

fn finish_banded_quotient(
    mut high: Vec<f64>,
    mut mid: Vec<f64>,
    mut low: Vec<f64>,
    denom: f64,
) -> Result<f64, &'static str> {
    compress_expansion(&mut high);
    compress_expansion(&mut mid);
    compress_expansion(&mut low);

    let mut high_kept = Vec::new();
    for h in high {
        let he = libm::ilogb(h);
        if he > HIGH_PROMOTE_MAX_EXP {
            grow_expansion(&mut high_kept, h);
        } else {
            // Even the smallest subnormal becomes normal after shifting up 600 bits.
            grow_expansion(&mut mid, libm::scalbn(h, BAND_SHIFT));
        }
    }
    high = high_kept;

    let mut low_kept = Vec::new();
    for l in low {
        let le = libm::ilogb(l);
        if le >= LOW_PROMOTE_MIN_EXP {
            grow_expansion(&mut mid, libm::scalbn(l, -BAND_SHIFT));
        } else {
            grow_expansion(&mut low_kept, l);
        }
    }
    low = low_kept;

    compress_expansion(&mut high);
    compress_expansion(&mut mid);
    compress_expansion(&mut low);

    let raw = if !high.is_empty() {
        for m in mid {
            grow_expansion(&mut high, libm::scalbn(m, -BAND_SHIFT));
        }
        // Remaining low terms would all round to zero at the high band's scale.
        eval_expansion_quotient(&mut high, denom, BAND_SHIFT)
    } else if let Some(&top_mid) = mid.last() {
        if libm::ilogb(top_mid) <= LOW_PROMOTE_MIN_EXP {
            for m in mid {
                grow_expansion(&mut low, libm::scalbn(m, BAND_SHIFT));
            }
            eval_expansion_quotient(&mut low, denom, -BAND_SHIFT)
        } else {
            for l in low {
                grow_expansion(&mut mid, libm::scalbn(l, -BAND_SHIFT));
            }
            eval_expansion_quotient(&mut mid, denom, 0)
        }
    } else if !low.is_empty() {
        eval_expansion_quotient(&mut low, denom, -BAND_SHIFT)
    } else {
        0.0
    };

    if !raw.is_finite() {
        return Err("non-finite quotient");
    }
    Ok(normalize_zero(raw))
}

pub(crate) fn exact_banded_mean(samples: &[f64]) -> Result<f64, &'static str> {
    let mut high = Vec::new();
    let mut mid = Vec::new();
    let mut low = Vec::new();

    for &value in samples {
        if value == 0.0 {
            continue;
        }
        let exp = libm::ilogb(value);
        if exp >= BAND_HIGH_MIN_EXP {
            grow_expansion(&mut high, libm::scalbn(value, -BAND_SHIFT));
        } else if exp <= BAND_LOW_MAX_EXP {
            grow_expansion(&mut low, libm::scalbn(value, BAND_SHIFT));
        } else {
            grow_expansion(&mut mid, value);
        }
    }

    finish_banded_quotient(high, mid, low, samples.len() as f64)
}

const EXACT_SUM_E_MIN: i32 = -2_148;
const EXACT_SUM_WORDS: usize = 68;
const EXACT_SUM_MAX_TERMS: usize = 1_usize << 30;

/// Decomposes a finite IEEE-754 `f64` into `(neg, mantissa, exponent)` such that
/// `x == (-1)^neg * mantissa * 2^exponent` exactly, with `mantissa < 2^53` and
/// `-1074 <= exponent <= 971` (`mantissa == 0` iff `x == +-0.0`).
fn decompose_finite_f64(x: f64) -> Result<(bool, u64, i32), &'static str> {
    if !x.is_finite() {
        return Err("non-finite f64 operand");
    }
    let bits = x.to_bits();
    let neg = (bits >> 63) != 0;
    let raw_exp = ((bits >> 52) & 0x7ff) as i32;
    let frac = bits & ((1_u64 << 52) - 1);
    if raw_exp == 0 {
        Ok((neg, frac, -1_074))
    } else {
        Ok((neg, (1_u64 << 52) + frac, raw_exp - 1_075))
    }
}

fn exact_word(words: &[u64; EXACT_SUM_WORDS], idx: usize) -> u64 {
    words.get(idx).copied().unwrap_or(0)
}

fn exact_cmp_ge_shifted(words: &[u64; EXACT_SUM_WORDS], md: u64, s: i32) -> bool {
    let Ok(su) = usize::try_from(s) else {
        return ((words[0] as u128) << ((-s) as u32)) >= (md as u128);
    };
    let wi = su / 64;
    let bo = (su % 64) as u32;
    let d_lo = md << bo;
    let d_hi = if bo == 0 { 0 } else { md >> (64 - bo) };
    for i in (0..EXACT_SUM_WORDS).rev() {
        let rhs = if i == wi {
            d_lo
        } else if i == wi + 1 {
            d_hi
        } else {
            0
        };
        let lhs = words[i];
        match lhs.cmp(&rhs) {
            Ordering::Less => return false,
            Ordering::Greater => return true,
            Ordering::Equal => continue,
        }
    }
    true
}

fn exact_extract_u128_shr(words: &[u64; EXACT_SUM_WORDS], r: usize) -> u128 {
    let wi = r / 64;
    let bo = (r % 64) as u32;
    let lo128 = u128::from(exact_word(words, wi)) + (u128::from(exact_word(words, wi + 1)) << 64);
    if bo == 0 {
        lo128
    } else {
        (lo128 >> bo) + (u128::from(exact_word(words, wi + 2)) << (128 - bo))
    }
}

fn exact_get_bit(words: &[u64; EXACT_SUM_WORDS], bit_idx: usize) -> u64 {
    let wi = bit_idx / 64;
    let bo = (bit_idx % 64) as u32;
    (exact_word(words, wi) >> bo) & 1
}

fn exact_any_bit_below(words: &[u64; EXACT_SUM_WORDS], bit_idx: usize) -> bool {
    let wi = bit_idx / 64;
    let bo = (bit_idx % 64) as u32;
    let word_limit = wi.min(EXACT_SUM_WORDS);
    for &w in &words[..word_limit] {
        if w != 0 {
            return true;
        }
    }
    let mask = (1_u64 << bo) - 1;
    (exact_word(words, wi) & mask) != 0
}

/// Zero-heap-allocation `4,352`-bit (`[u64; 68]`, base `2^-2148`) signed two's-complement exact
/// fixed-point dyadic accumulator supporting arbitrary finite IEEE-754 `f64` products followed by
/// a single binary64 `RoundTiesToEven` quotient rounding at exit.
///
/// Every finite product `weight * value` lies on the exact lattice `2^-2148 * Z` with magnitude
/// strictly below `2^4196`. Limiting accumulation to fewer than `2^30` terms guarantees magnitude
/// strictly below `2^4226 << 2^4351`, so signed two's-complement arithmetic never overflows.
pub(crate) struct ExactWeightedSum68 {
    words: [u64; EXACT_SUM_WORDS],
    term_count: usize,
}

impl ExactWeightedSum68 {
    /// Constructs a zero-initialized accumulator on the stack without heap allocation.
    pub(crate) const fn new() -> Self {
        Self {
            words: [0_u64; EXACT_SUM_WORDS],
            term_count: 0,
        }
    }

    /// Adds the exact product `weight * value` to the accumulator.
    pub(crate) fn add_product(&mut self, weight: f64, value: f64) -> Result<(), &'static str> {
        if !weight.is_finite() || !value.is_finite() {
            return Err("non-finite weighted term operand");
        }
        if self.term_count >= EXACT_SUM_MAX_TERMS {
            return Err("exact weighted sum term limit exceeded");
        }
        let (neg_w, mant_w, exp_w) = decompose_finite_f64(weight)?;
        let (neg_v, mant_v, exp_v) = decompose_finite_f64(value)?;
        if mant_w == 0 || mant_v == 0 {
            return Ok(());
        }
        self.term_count += 1;

        let mag128 = (mant_w as u128) * (mant_v as u128);
        let shift = ((exp_w + exp_v) - EXACT_SUM_E_MIN) as usize;
        let word_idx = shift / 64;
        let bit_off = (shift % 64) as u32;
        let (lo, mid, hi) = if bit_off == 0 {
            (mag128 as u64, (mag128 >> 64) as u64, 0_u64)
        } else {
            (
                (mag128 << bit_off) as u64,
                (mag128 >> (64 - bit_off)) as u64,
                (mag128 >> (128 - bit_off)) as u64,
            )
        };
        let limbs = [lo, mid, hi];

        if !(neg_w ^ neg_v) {
            let mut carry = false;
            for (offset, &limb) in limbs.iter().enumerate() {
                if let Some(slot) = self.words.get_mut(word_idx + offset) {
                    let (s1, c1) = slot.overflowing_add(limb);
                    let (s2, c2) = s1.overflowing_add(u64::from(carry));
                    *slot = s2;
                    carry = c1 || c2;
                }
            }
            for word in self.words.iter_mut().skip(word_idx + limbs.len()) {
                if !carry {
                    break;
                }
                (*word, carry) = word.overflowing_add(1);
            }
        } else {
            let mut borrow = false;
            for (offset, &limb) in limbs.iter().enumerate() {
                if let Some(slot) = self.words.get_mut(word_idx + offset) {
                    let (d1, b1) = slot.overflowing_sub(limb);
                    let (d2, b2) = d1.overflowing_sub(u64::from(borrow));
                    *slot = d2;
                    borrow = b1 || b2;
                }
            }
            for word in self.words.iter_mut().skip(word_idx + limbs.len()) {
                if !borrow {
                    break;
                }
                (*word, borrow) = word.overflowing_sub(1);
            }
        }
        Ok(())
    }

    /// Divides the exact accumulated sum by finite nonzero `denom` and rounds once to the nearest
    /// IEEE-754 binary64 value (`RoundTiesToEven`), returning `+0.0` on exact zero or underflow
    /// and `Err` on overflow beyond finite `f64`.
    pub(crate) fn finish_quotient(mut self, denom: f64) -> Result<f64, &'static str> {
        if !denom.is_finite() || denom == 0.0 {
            return Err("non-finite or zero denominator");
        }
        let (neg_d, md, ed) = decompose_finite_f64(denom)?;
        let neg_s = (self.words[EXACT_SUM_WORDS - 1] as i64).is_negative();
        if neg_s {
            let mut carry = true;
            for w in &mut self.words {
                let inv = !*w;
                let (s, c) = inv.overflowing_add(u64::from(carry));
                *w = s;
                carry = c;
            }
        }
        let res_neg = neg_s ^ neg_d;
        let cap_e = EXACT_SUM_E_MIN - ed;

        let Some(top_w) = self.words.iter().rposition(|&w| w != 0) else {
            return Ok(0.0);
        };
        let b_m = (top_w * 64) as i32 + (63 - self.words[top_w].leading_zeros() as i32);
        let b_d = 63 - md.leading_zeros() as i32;
        let s = b_m - b_d;
        let log2_ratio = if exact_cmp_ge_shifted(&self.words, md, s) {
            s
        } else {
            s - 1
        };
        let e = log2_ratio + cap_e;
        if e > 1_023 {
            return Err("quotient overflowed finite f64");
        }
        if e < -1_075 {
            return Ok(0.0);
        }

        let u_exp = (e - 52).max(-1_074);
        let k = cap_e - u_exp;
        let md128 = md as u128;
        let (q, round_up) = if k == 0 {
            let num = u128::from(self.words[0]) + (u128::from(self.words[1]) << 64);
            let q = (num / md128) as u64;
            let rem = (num % md128) as u64;
            let two_rem = rem.wrapping_mul(2);
            let up = (two_rem > md) || (two_rem == md && (q & 1) == 1);
            (q, up)
        } else {
            let r = (-k) as usize;
            let m_hi = exact_extract_u128_shr(&self.words, r);
            let q = (m_hi / md128) as u64;
            let rem_hi = (m_hi % md128) as u64;
            let top_bit = exact_get_bit(&self.words, r - 1);
            let has_lower = exact_any_bit_below(&self.words, r - 1);
            let lhs = 2 * rem_hi + top_bit;
            let up = if lhs > md {
                true
            } else if lhs < md {
                false
            } else if has_lower {
                true
            } else {
                (q & 1) == 1
            };
            (q, up)
        };

        let q_rnd = q + u64::from(round_up);
        if q_rnd == 0 {
            return Ok(0.0);
        }
        // In units of 2^-1074 the rounded magnitude is its own encoding through 2^53,
        // including the smallest normal binade and its carry into the next binade.
        let mut bits = if u_exp == -1_074 {
            q_rnd
        } else if q_rnd == (1_u64 << 53) {
            if e == 1_023 {
                return Err("quotient overflowed finite f64");
            }
            ((e + 1 + 1_023) as u64) << 52
        } else {
            (((e + 1_023) as u64) << 52) + (q_rnd - (1_u64 << 52))
        };
        if res_neg {
            bits |= 1_u64 << 63;
        }
        Ok(f64::from_bits(bits))
    }
}

/// Evaluates `(sum_k w_k * v_k) / denom` exactly in [`ExactWeightedSum68`] on the stack with
/// zero heap allocation and a single binary64 `RoundTiesToEven` rounding at exit.
pub(crate) fn exact_weighted_quotient(
    terms: &[(f64, f64)],
    denom: f64,
) -> Result<f64, &'static str> {
    let mut acc = ExactWeightedSum68::new();
    for &(weight, value) in terms {
        acc.add_product(weight, value)?;
    }
    acc.finish_quotient(denom)
}

fn exact_banded_type7_quantile(
    lo_val: f64,
    hi_val: f64,
    w_lo: f64,
    w_hi: f64,
) -> Result<f64, &'static str> {
    let mut high = Vec::new();
    let mut mid = Vec::new();
    let mut low = Vec::new();

    for (w, value) in [(w_lo, lo_val), (w_hi, hi_val)] {
        if value == 0.0 {
            continue;
        }
        let exp = libm::ilogb(value);
        if exp >= BAND_HIGH_MIN_EXP {
            let (ph, pl) = two_prod_fma(w, libm::scalbn(value, -BAND_SHIFT));
            grow_expansion(&mut high, pl);
            grow_expansion(&mut high, ph);
        } else if exp <= BAND_LOW_MAX_EXP {
            let (ph, pl) = two_prod_fma(w, libm::scalbn(value, BAND_SHIFT));
            grow_expansion(&mut low, pl);
            grow_expansion(&mut low, ph);
        } else {
            let (ph, pl) = two_prod_fma(w, value);
            grow_expansion(&mut mid, pl);
            grow_expansion(&mut mid, ph);
        }
    }

    finish_banded_quotient(high, mid, low, QUANTILE_DENOM as f64)
}

impl EnsembleSummary {
    /// Computes the residual-corrected exponent-banded Shewchuk expansion mean and Hyndman-Fan
    /// Type 7 empirical quantiles `[0.05, 0.50, 0.95]` of `samples`.
    ///
    /// # Guarantees
    ///
    /// - Accumulates sample sums across three power-of-two `libm::scalbn` bands (`exp >= 512`
    ///   shifted `-600`, `-512 < exp < 512` unscaled, `exp <= -512` shifted `+600`) using exact
    ///   Knuth `two_sum` / Shewchuk expansion compression and two-stage FMA residual-corrected
    ///   division, preserving precision across extreme cancellations and adjacent ULP means without
    ///   `max_abs` division loss.
    /// - Evaluates Type 7 quantiles at `[0.05, 0.50, 0.95]` using exact `u128` rational rank
    ///   arithmetic `((n - 1) * {1, 10, 19}) / 20`, exact FMA `two_prod` weighted products across
    ///   the three exponent bands, and residual-corrected division by `20.0`, verifying finiteness
    ///   and `lo_val <= q <= hi_val`.
    /// - Normalizes `-0.0` to `+0.0` in both `point_mean` and all quantiles.
    ///
    /// # Caller requirements
    ///
    /// Supply a non-empty slice of finite `f64` observations and a diagnostic `context` label.
    ///
    /// # Errors
    ///
    /// Returns [`HindcastError::EmptyEnsembleSample`] if `samples` is empty or
    /// [`HindcastError::NonFiniteEnsembleSample`] if any input, mean, or quantile is non-finite or
    /// violates monotonicity/endpoint bounds.
    ///
    /// # Cancellation and commit point
    ///
    /// Pure in-memory computation with no side effects.
    ///
    /// # Non-guarantees
    ///
    /// Does not modify or reject duplicate values or heavy-tailed empirical outliers.
    ///
    /// # Examples
    ///
    /// ```
    /// use powsec_core::hindcast::EnsembleSummary;
    ///
    /// # fn main() -> Result<(), Box<dyn std::error::Error>> {
    /// let summary = EnsembleSummary::from_samples(&[1.0, 2.0, 3.0, 4.0], "demo")?;
    /// assert_eq!(summary.sample_count, 4);
    /// assert_eq!(summary.point_mean, 2.5);
    /// assert_eq!(summary.quantiles[1], 2.5);
    /// # Ok(())
    /// # }
    /// ```
    pub fn from_samples(samples: &[f64], context: &str) -> Result<Self, HindcastError> {
        if samples.is_empty() {
            return Err(HindcastError::EmptyEnsembleSample {
                context: String::from(context),
            });
        }
        for &value in samples {
            if !value.is_finite() {
                return Err(HindcastError::NonFiniteEnsembleSample {
                    context: String::from(context),
                });
            }
        }

        let point_mean =
            exact_banded_mean(samples).map_err(|_| HindcastError::NonFiniteEnsembleSample {
                context: String::from(context),
            })?;

        let mut sorted = try_reserve_vec(samples.len(), context)?;
        sorted.extend_from_slice(samples);
        sorted.sort_by(f64::total_cmp);

        let n_minus_1 = (sorted.len() - 1) as u128;
        let eval_q = |numerator: u128| -> Result<f64, HindcastError> {
            let prod = n_minus_1 * numerator;
            let lo = (prod / QUANTILE_DENOM) as usize;
            let rem = (prod % QUANTILE_DENOM) as u32;
            let lo_val = sorted[lo];
            if rem == 0 {
                return Ok(normalize_zero(lo_val));
            }
            let hi_val = sorted[lo + 1];
            if lo_val == hi_val {
                return Ok(normalize_zero(lo_val));
            }
            let w_lo = (QUANTILE_DENOM as u32 - rem) as f64;
            let w_hi = rem as f64;
            let q = exact_banded_type7_quantile(lo_val, hi_val, w_lo, w_hi).map_err(|_| {
                HindcastError::NonFiniteEnsembleSample {
                    context: String::from(context),
                }
            })?;
            if !(lo_val..=hi_val).contains(&q) {
                return Err(HindcastError::NonFiniteEnsembleSample {
                    context: String::from(context),
                });
            }
            Ok(normalize_zero(q))
        };

        let quantiles = [
            eval_q(QUANTILE_NUMERATORS[0])?,
            eval_q(QUANTILE_NUMERATORS[1])?,
            eval_q(QUANTILE_NUMERATORS[2])?,
        ];
        if !quantiles.is_sorted() {
            return Err(HindcastError::NonFiniteEnsembleSample {
                context: String::from(context),
            });
        }

        Ok(Self {
            sample_count: sorted.len(),
            point_mean,
            quantiles,
        })
    }

    /// Projects this summary into a [`KeyedForecast`] at [`crate::scoring::QUANTILE_LEVELS`].
    #[must_use]
    pub const fn to_keyed_forecast<K>(&self, key: K) -> KeyedForecast<K> {
        KeyedForecast {
            key,
            point: self.point_mean,
            quantiles: self.quantiles,
        }
    }
}

/// Daily ensemble forecast summary for a single miner cohort.
#[derive(Debug, Clone, PartialEq)]
pub struct DailyCohortHindcastSummary {
    /// Configured cohort identifier (`cohort_id`).
    pub cohort_id: String,
    /// Active fleet hashrate in `EH/s`.
    pub active_hashrate_ehs: EnsembleSummary,
    /// Cohort equity index relative to `1.0` at path origin.
    pub equity_index: EnsembleSummary,
    /// Fraction of paths in absorbing permanent insolvency (`[0.0, 1.0]`).
    pub permanently_insolvent_fraction: f64,
}

/// Daily ensemble forecast summary for a single corporate BTC treasury.
#[derive(Debug, Clone, PartialEq)]
pub struct DailyCorporateTreasuryHindcastSummary {
    /// Configured treasury identifier (`entity_id`).
    pub entity_id: String,
    /// Daily aggregate BTC sold across all substeps of this UTC day (`BTC/day`).
    pub btc_sold: EnsembleSummary,
    /// Closing gross `mNAV` multiple (`0.0` when closing `btc_holdings == 0.0`).
    pub gross_mnav: EnsembleSummary,
    /// Closing positive net debt divided by gross BTC value (`0.0` when `btc_holdings == 0.0`).
    pub net_ltv: EnsembleSummary,
    /// Closing senior secured debt divided by gross BTC value (`0.0` when `btc_holdings == 0.0`).
    pub secured_ltv: EnsembleSummary,
    /// Fraction of paths with zero closing corporate equity (`corporate_equity_usd == 0.0`).
    pub wiped_out_fraction: f64,
}

/// Daily ensemble governance concentration and soft-fork signaling summary (Table 3 Row 11).
#[derive(Debug, Clone, PartialEq)]
pub struct DailyGovernanceHindcastSummary {
    /// Minimal named-entity coalition cardinality exceeding `50%`, summarized over paths where defined.
    pub nakamoto_coefficient_51: Option<EnsembleSummary>,
    /// Fraction of paths where no named-entity coalition holds a strict majority (or chain halted).
    pub no_entity_majority_fraction: f64,
    /// Atomized-residual lower bound `HHI_LB` in `[0, 1]`, summarized over active-hashrate paths.
    pub hhi_entity_lb: Option<EnsembleSummary>,
    /// Disjoint-residual upper bound `HHI_UB_disj` in `[0, 1]`, summarized over active-hashrate paths.
    pub hhi_entity_ub_disjoint: Option<EnsembleSummary>,
    /// Unrestricted adversarial upper bound `HHI_UB` in `[0, 1]`, summarized over active-hashrate paths.
    pub hhi_entity_ub: Option<EnsembleSummary>,
    /// Largest single named entity template share in `[0, 1]`, summarized over active-hashrate paths.
    pub max_named_entity_share: Option<EnsembleSummary>,
    /// Rolling version-bit signaling share in `[0, 1]`.
    pub window_signaling_share: EnsembleSummary,
    /// Fraction of paths with absorbing soft-fork activation latched.
    pub soft_fork_active_fraction: f64,
}

/// Complete daily ensemble forecast summary for one UTC calendar day.
#[derive(Debug, Clone, PartialEq)]
pub struct DailyHindcastSummary {
    /// UTC calendar date (`YYYY-MM-DD`).
    pub date_utc: String,
    /// Whether US equity markets were open on this UTC date.
    pub ai_market_open: bool,
    /// Closing spot BTC price in `USD` (Row 1).
    pub spot_btc_close_usd: EnsembleSummary,
    /// Total closing active network hashrate in `EH/s` (Row 2).
    pub active_hashrate_ehs: EnsembleSummary,
    /// Closing consensus difficulty (Row 3 daily state).
    pub difficulty_close: EnsembleSummary,
    /// Total blocks mined on this UTC day (Row 4).
    pub blocks_mined: EnsembleSummary,
    /// Total fee revenue in `BTC` (Row 4).
    pub total_fee_btc: EnsembleSummary,
    /// Inscription/non-monetary fee revenue in `BTC` (Row 4).
    pub inscription_fee_btc: EnsembleSummary,
    /// Inscription fee share `inscription_fee_btc / total_fee_btc` over positive-fee paths (Row 4).
    pub inscription_fee_share: Option<EnsembleSummary>,
    /// Closing clearing mempool fee rate in `sat/vB` (Row 4).
    pub clearing_fee_sat_per_vb: EnsembleSummary,
    /// Closing Stage 0 AI/HPC equity factor (Row 5 check).
    pub ai_equity_factor: EnsembleSummary,
    /// Equal-weighted AI-pivot minus pure-play log equity return relative to previous open session
    /// (Row 5; `None` on closed US equity days).
    pub open_session_equity_spread_log_return: Option<EnsembleSummary>,
    /// Daily aggregate spot ETF redemptions in `BTC/day` (Row 6).
    pub etf_redemption_btc: EnsembleSummary,
    /// Closing spot ETF assets under management in `BTC` (Row 6).
    pub etf_aum_btc: EnsembleSummary,
    /// Closing annualized CME futures basis in percent (Row 7).
    pub futures_basis_annual_pct: EnsembleSummary,
    /// Daily aggregate basis-trade unwind flow in `BTC/day` (Row 7).
    pub basis_unwind_btc: EnsembleSummary,
    /// Per-cohort daily summaries in scenario configuration order.
    pub cohorts: Vec<DailyCohortHindcastSummary>,
    /// Per-treasury daily summaries in scenario configuration order (Row 8 daily).
    pub corporate_treasuries: Vec<DailyCorporateTreasuryHindcastSummary>,
    /// Governance concentration and signaling summary (Row 11).
    pub governance: DailyGovernanceHindcastSummary,
}

/// Ensemble forecast summary for one completed post-cutoff difficulty retarget epoch (Table 3 Row 3).
#[derive(Debug, Clone, PartialEq)]
pub struct EpochHindcastSummary {
    /// One-based post-cutoff completed epoch ordinal (`1, 2, ...`).
    pub epoch_ordinal: u64,
    /// Fraction of simulated paths completing at least `epoch_ordinal` post-cutoff epochs.
    pub completion_fraction: f64,
    /// Realized wall-clock epoch duration in seconds across completing paths.
    pub realized_epoch_seconds: EnsembleSummary,
    /// Post-retarget consensus difficulty across completing paths.
    pub new_difficulty: EnsembleSummary,
}

/// Ensemble forecast summary for true pathwise corporate BTC sales across one filing window (Row 8).
#[derive(Debug, Clone, PartialEq)]
pub struct WindowCorporateSaleSummary {
    /// Configured corporate treasury identifier (`entity_id`).
    pub entity_id: String,
    /// First included UTC date (`YYYY-MM-DD`).
    pub start_date_utc: String,
    /// Last included UTC date (`YYYY-MM-DD`).
    pub end_date_utc: String,
    /// True pathwise cumulative BTC sold over `[start_date_utc, end_date_utc]`.
    pub btc_sold: EnsembleSummary,
}

/// Pooled price-binned capitulation curves for a single miner cohort (Table 3 Row 10).
#[derive(Debug, Clone, PartialEq)]
pub struct CohortBinnedCapitulationCurves {
    /// Configured cohort identifier (`cohort_id`).
    pub cohort_id: String,
    /// Pooled `P[insolvent == 1 | spot_btc_close in bin]` across all paths and days.
    pub permanent_insolvency_curve: BinnedConditionalCurve,
    /// Pooled `E[clamp(1 - active / installed, 0, 1) | spot_btc_close in bin]` across all paths and days.
    pub inactive_hashrate_fraction_curve: BinnedConditionalCurve,
}

/// Ensemble forecast summary for one contiguous exit-cascade window (Table 3 Row 12).
#[derive(Debug, Clone, PartialEq)]
pub struct HindcastExitCascadeMonthSummary {
    /// Zero-based contiguous window index (`0, 1, ...`).
    pub month_index: usize,
    /// First included UTC date (`YYYY-MM-DD`).
    pub start_date_utc: String,
    /// Last included UTC date (`YYYY-MM-DD`).
    pub end_date_utc: String,
    /// True pathwise cumulative spot ETF redemptions in `BTC`.
    pub etf_redemption_btc: EnsembleSummary,
    /// True pathwise cumulative basis-trade hedge unwinds in `BTC`.
    pub basis_unwind_btc: EnsembleSummary,
    /// True pathwise cumulative `etf_redemption_btc + basis_unwind_btc`.
    pub combined_exit_btc: EnsembleSummary,
}

/// Complete deterministic `M3` Regime 2 empirical conditioned structural hindcast report with full
/// `PSM-REQ-008` replay provenance.
#[derive(Debug, Clone, PartialEq)]
pub struct Regime2HindcastReport {
    /// Complete `PSM-REQ-008` scenario/manifest/seed/policy/build provenance metadata.
    pub provenance: RunProvenance,
    /// Deterministic SHA-256 digest of all 171 effective in-memory `ScenarioConfig` parameters.
    pub effective_config_sha256: String,
    /// Deterministic SHA-256 digest of all resolved `HindcastExecutionPolicy` mathematical and
    /// budget parameters (including miner cohort group assignments and price-bin grid policy).
    pub effective_policy_sha256: String,
    /// Optional explicit path-count override applied by the execution policy (`None` = scenario default).
    pub override_paths_configured: Option<u32>,
    /// Cryptographic provenance binding the empirical evaluation manifest and Table 2 schedule.
    pub conditioning_provenance: HindcastConditioningProvenance,
    /// Scenario identifier (`scenario_id`).
    pub scenario_id: String,
    /// Executed Monte Carlo trajectory count $M$.
    pub paths_executed: u32,
    /// Rayon worker threads requested by the execution policy (`0` = ambient pool).
    pub rayon_threads_configured: usize,
    /// Regular step duration in hours.
    pub time_step_hours: f64,
    /// Exact integer number of substeps executed per 24-hour UTC calendar day.
    pub steps_per_day: u32,
    /// Total executed steps per trajectory (`daily.len() * steps_per_day`).
    pub total_steps_per_path: u64,
    /// Daily ensemble summaries in chronological UTC order.
    pub daily: Vec<DailyHindcastSummary>,
    /// Post-cutoff completed epoch summaries in ordinal order (`1, 2, ...`).
    pub completed_epochs: Vec<EpochHindcastSummary>,
    /// True pathwise corporate BTC sale window summaries in policy order.
    pub corporate_sale_windows: Vec<WindowCorporateSaleSummary>,
    /// Pooled price-binned difficulty ratio `D_close / D_0` across all paths and days (Row 9).
    pub binned_difficulty_ratio: BinnedConditionalCurve,
    /// Per-cohort pooled price-binned capitulation curves across all paths and days (Row 10).
    pub binned_cohort_capitulation: Vec<CohortBinnedCapitulationCurves>,
    /// Contiguous complete exit-cascade window summaries (Row 12).
    pub exit_cascade_months: Vec<HindcastExitCascadeMonthSummary>,
    /// Trailing schedule days omitted after the last complete `exit_cascade_window_days` window.
    pub exit_cascade_trailing_remainder_days: usize,
    /// Maximum BTC conservation residual observed across all paths and steps.
    pub max_btc_conservation_residual: f64,
    /// Maximum OTC buffer conservation residual observed across all paths and steps.
    pub max_otc_conservation_residual: f64,
    /// Maximum USD conservation residual observed across all paths and steps.
    pub max_usd_conservation_residual: f64,
    /// Producer-computed SHA-256 seal over all fields except `rayon_threads_configured` and
    /// `seal_sha256`. The seal itself is identical across `rayon_threads_configured`, while
    /// [`Regime2HindcastReport`]'s derived `PartialEq` still compares `rayon_threads_configured`.
    seal_sha256: String,
}

fn seal_push_str(h: &mut Sha256Stream, s: &str) {
    h.update(&(s.len() as u64).to_le_bytes());
    h.update(s.as_bytes());
}

fn seal_push_opt_str(h: &mut Sha256Stream, s: &Option<String>) {
    match s {
        None => h.update(&[0]),
        Some(v) => {
            h.update(&[1]);
            seal_push_str(h, v);
        }
    }
}

fn seal_push_bool(h: &mut Sha256Stream, v: bool) {
    h.update(&[u8::from(v)]);
}

fn seal_push_u32(h: &mut Sha256Stream, v: u32) {
    h.update(&v.to_le_bytes());
}

fn seal_push_opt_u32(h: &mut Sha256Stream, v: Option<u32>) {
    match v {
        None => h.update(&[0]),
        Some(x) => {
            h.update(&[1]);
            seal_push_u32(h, x);
        }
    }
}

fn seal_push_u64(h: &mut Sha256Stream, v: u64) {
    h.update(&v.to_le_bytes());
}

fn seal_push_usize(h: &mut Sha256Stream, v: usize) {
    h.update(&(v as u64).to_le_bytes());
}

fn seal_push_f64(h: &mut Sha256Stream, v: f64) {
    h.update(&normalize_zero(v).to_bits().to_le_bytes());
}

fn seal_push_opt_f64(h: &mut Sha256Stream, v: Option<f64>) {
    match v {
        None => h.update(&[0]),
        Some(x) => {
            h.update(&[1]);
            seal_push_f64(h, x);
        }
    }
}

fn seal_push_ensemble(h: &mut Sha256Stream, e: &EnsembleSummary) {
    seal_push_usize(h, e.sample_count);
    seal_push_f64(h, e.point_mean);
    for q in e.quantiles {
        seal_push_f64(h, q);
    }
}

fn seal_push_opt_ensemble(h: &mut Sha256Stream, e: &Option<EnsembleSummary>) {
    match e {
        None => h.update(&[0]),
        Some(x) => {
            h.update(&[1]);
            seal_push_ensemble(h, x);
        }
    }
}

fn seal_push_binned_curve(h: &mut Sha256Stream, c: &BinnedConditionalCurve) {
    seal_push_usize(h, c.in_grid_count);
    seal_push_usize(h, c.below_grid_count);
    seal_push_usize(h, c.above_grid_count);
    seal_push_usize(h, c.bins.len());
    for b in &c.bins {
        seal_push_usize(h, b.bin_index);
        seal_push_f64(h, b.lower_usd);
        seal_push_f64(h, b.upper_usd);
        seal_push_bool(h, b.upper_inclusive);
        seal_push_usize(h, b.sample_count);
        seal_push_opt_f64(h, b.conditional_mean);
    }
}

fn compute_hindcast_report_seal(report: &Regime2HindcastReport) -> String {
    let mut h = Sha256Stream::new();
    h.update(REPORT_SEAL_DIGEST_DOMAIN);

    let p = &report.provenance;
    seal_push_str(&mut h, &p.scenario_id);
    seal_push_str(&mut h, &p.config_sha256);
    seal_push_opt_str(&mut h, &p.policy_sha256);
    seal_push_str(&mut h, &p.schema_sha256);
    seal_push_str(&mut h, &p.schema_version);
    seal_push_str(&mut h, &p.dataset_manifest_path);
    seal_push_str(&mut h, &p.dataset_manifest_sha256);
    seal_push_str(&mut h, &p.seed_hex);
    seal_push_str(&mut h, &p.crate_version);
    seal_push_str(&mut h, &p.target_triple);

    seal_push_str(&mut h, &report.effective_config_sha256);
    seal_push_str(&mut h, &report.effective_policy_sha256);
    seal_push_opt_u32(&mut h, report.override_paths_configured);

    let cp = &report.conditioning_provenance;
    seal_push_str(&mut h, &cp.origin_cutoff_utc);
    seal_push_str(&mut h, &cp.evaluation_manifest_path);
    seal_push_str(&mut h, &cp.evaluation_manifest_sha256);
    seal_push_str(&mut h, &cp.evaluation_table2_path);
    seal_push_str(&mut h, &cp.evaluation_table2_sha256);
    seal_push_str(&mut h, &cp.start_date_utc);
    seal_push_str(&mut h, &cp.end_date_utc);
    seal_push_usize(&mut h, cp.schedule_days);
    seal_push_usize(&mut h, cp.open_equity_sessions);
    seal_push_usize(&mut h, cp.closed_equity_days);
    seal_push_str(&mut h, &cp.schedule_sha256);

    seal_push_str(&mut h, &report.scenario_id);
    seal_push_u32(&mut h, report.paths_executed);
    // `rayon_threads_configured` is intentionally excluded so `seal_sha256` itself is identical
    // across thread counts; `Regime2HindcastReport`'s derived `PartialEq` still compares
    // `rayon_threads_configured`.
    seal_push_f64(&mut h, report.time_step_hours);
    seal_push_u32(&mut h, report.steps_per_day);
    seal_push_u64(&mut h, report.total_steps_per_path);

    seal_push_usize(&mut h, report.daily.len());
    for d in &report.daily {
        seal_push_str(&mut h, &d.date_utc);
        seal_push_bool(&mut h, d.ai_market_open);
        seal_push_ensemble(&mut h, &d.spot_btc_close_usd);
        seal_push_ensemble(&mut h, &d.active_hashrate_ehs);
        seal_push_ensemble(&mut h, &d.difficulty_close);
        seal_push_ensemble(&mut h, &d.blocks_mined);
        seal_push_ensemble(&mut h, &d.total_fee_btc);
        seal_push_ensemble(&mut h, &d.inscription_fee_btc);
        seal_push_opt_ensemble(&mut h, &d.inscription_fee_share);
        seal_push_ensemble(&mut h, &d.clearing_fee_sat_per_vb);
        seal_push_ensemble(&mut h, &d.ai_equity_factor);
        seal_push_opt_ensemble(&mut h, &d.open_session_equity_spread_log_return);
        seal_push_ensemble(&mut h, &d.etf_redemption_btc);
        seal_push_ensemble(&mut h, &d.etf_aum_btc);
        seal_push_ensemble(&mut h, &d.futures_basis_annual_pct);
        seal_push_ensemble(&mut h, &d.basis_unwind_btc);
        seal_push_usize(&mut h, d.cohorts.len());
        for c in &d.cohorts {
            seal_push_str(&mut h, &c.cohort_id);
            seal_push_ensemble(&mut h, &c.active_hashrate_ehs);
            seal_push_ensemble(&mut h, &c.equity_index);
            seal_push_f64(&mut h, c.permanently_insolvent_fraction);
        }
        seal_push_usize(&mut h, d.corporate_treasuries.len());
        for t in &d.corporate_treasuries {
            seal_push_str(&mut h, &t.entity_id);
            seal_push_ensemble(&mut h, &t.btc_sold);
            seal_push_ensemble(&mut h, &t.gross_mnav);
            seal_push_ensemble(&mut h, &t.net_ltv);
            seal_push_ensemble(&mut h, &t.secured_ltv);
            seal_push_f64(&mut h, t.wiped_out_fraction);
        }
        let g = &d.governance;
        seal_push_opt_ensemble(&mut h, &g.nakamoto_coefficient_51);
        seal_push_f64(&mut h, g.no_entity_majority_fraction);
        seal_push_opt_ensemble(&mut h, &g.hhi_entity_lb);
        seal_push_opt_ensemble(&mut h, &g.hhi_entity_ub_disjoint);
        seal_push_opt_ensemble(&mut h, &g.hhi_entity_ub);
        seal_push_opt_ensemble(&mut h, &g.max_named_entity_share);
        seal_push_ensemble(&mut h, &g.window_signaling_share);
        seal_push_f64(&mut h, g.soft_fork_active_fraction);
    }

    seal_push_usize(&mut h, report.completed_epochs.len());
    for ep in &report.completed_epochs {
        seal_push_u64(&mut h, ep.epoch_ordinal);
        seal_push_f64(&mut h, ep.completion_fraction);
        seal_push_ensemble(&mut h, &ep.realized_epoch_seconds);
        seal_push_ensemble(&mut h, &ep.new_difficulty);
    }

    seal_push_usize(&mut h, report.corporate_sale_windows.len());
    for w in &report.corporate_sale_windows {
        seal_push_str(&mut h, &w.entity_id);
        seal_push_str(&mut h, &w.start_date_utc);
        seal_push_str(&mut h, &w.end_date_utc);
        seal_push_ensemble(&mut h, &w.btc_sold);
    }

    seal_push_binned_curve(&mut h, &report.binned_difficulty_ratio);

    seal_push_usize(&mut h, report.binned_cohort_capitulation.len());
    for bc in &report.binned_cohort_capitulation {
        seal_push_str(&mut h, &bc.cohort_id);
        seal_push_binned_curve(&mut h, &bc.permanent_insolvency_curve);
        seal_push_binned_curve(&mut h, &bc.inactive_hashrate_fraction_curve);
    }

    seal_push_usize(&mut h, report.exit_cascade_months.len());
    for m in &report.exit_cascade_months {
        seal_push_usize(&mut h, m.month_index);
        seal_push_str(&mut h, &m.start_date_utc);
        seal_push_str(&mut h, &m.end_date_utc);
        seal_push_ensemble(&mut h, &m.etf_redemption_btc);
        seal_push_ensemble(&mut h, &m.basis_unwind_btc);
        seal_push_ensemble(&mut h, &m.combined_exit_btc);
    }

    seal_push_usize(&mut h, report.exit_cascade_trailing_remainder_days);
    seal_push_f64(&mut h, report.max_btc_conservation_residual);
    seal_push_f64(&mut h, report.max_otc_conservation_residual);
    seal_push_f64(&mut h, report.max_usd_conservation_residual);

    h.finalize_hex()
}

impl Regime2HindcastReport {
    /// Verifies that no field of this report (outside `rayon_threads_configured`) was mutated
    /// after production by [`execute_regime2_hindcast`].
    pub(crate) fn verify_untampered(&self) -> Result<(), String> {
        let recomputed = compute_hindcast_report_seal(self);
        if self.seal_sha256 != recomputed {
            return Err(String::from(
                "Regime2HindcastReport seal_sha256 verification failed: report was modified after production",
            ));
        }
        Ok(())
    }
}

/// Shared crate-internal producer-binding validator ensuring a [`Regime2HindcastReport`] is
/// untampered and strictly consistent with the verified scenario, conditioning schedule, and
/// execution policy (including step-grid parity, declared experiment boundary exact cutoff, and
/// sale-window sequence).
pub(crate) fn verify_regime2_producer_binding(
    verified: &VerifiedScenario,
    schedule: &VerifiedConditioningSchedule,
    policy: &HindcastExecutionPolicy,
    report: &Regime2HindcastReport,
) -> Result<(), HindcastError> {
    report
        .verify_untampered()
        .map_err(|detail| HindcastError::TamperedVerifiedScenario { detail })?;
    validate_policy_scalars(&verified.config, policy)?;
    let steps_per_day = validate_step_grid_alignment(
        &verified.config,
        schedule.len(),
        policy.max_substeps_per_day,
    )?;
    if report.time_step_hours.to_bits() != verified.config.simulation.time_step_hours.to_bits()
        || report.steps_per_day != steps_per_day
        || report.total_steps_per_path != verified.config.simulation.total_steps
    {
        return Err(HindcastError::StepGridMismatch {
            schedule_days: schedule.len(),
            time_step_hours: report.time_step_hours,
            total_steps: report.total_steps_per_path,
            final_step_hours: verified.config.simulation.final_step_hours,
        });
    }
    if let Some(boundary) = &policy.expected_experiment_boundary {
        verify_declared_experiment_boundary(
            verified,
            schedule,
            boundary,
            &policy.max_calibration_cutoff_utc,
        )?;
    }
    resolve_corporate_sale_windows(&verified.config, schedule.slots(), policy)?;
    if report.corporate_sale_windows.len() != policy.corporate_sale_windows.len() {
        return Err(HindcastError::InvalidExecutionPolicy {
            detail: format!(
                "report.corporate_sale_windows len ({}) disagrees with policy.corporate_sale_windows len ({})",
                report.corporate_sale_windows.len(),
                policy.corporate_sale_windows.len()
            ),
        });
    }
    for (idx, (rep_w, pol_w)) in report
        .corporate_sale_windows
        .iter()
        .zip(policy.corporate_sale_windows.iter())
        .enumerate()
    {
        if rep_w.entity_id != pol_w.entity_id
            || rep_w.start_date_utc != pol_w.start_date_utc
            || rep_w.end_date_utc != pol_w.end_date_utc
        {
            return Err(HindcastError::InvalidExecutionPolicy {
                detail: format!(
                    "report.corporate_sale_windows[{idx}] ({}, {}, {}) disagrees with policy ({}, {}, {})",
                    rep_w.entity_id,
                    rep_w.start_date_utc,
                    rep_w.end_date_utc,
                    pol_w.entity_id,
                    pol_w.start_date_utc,
                    pol_w.end_date_utc
                ),
            });
        }
    }
    Ok(())
}

/// Complete `PSM-REQ-008` effective replay provenance recorded on every
/// [`SyntheticConditionedHindcastReport`].
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SyntheticHindcastProvenance {
    /// Unique scenario identifier slug (`scenario_id`).
    pub scenario_id: String,
    /// Scenario schema contract version (`schema_version`).
    pub schema_version: String,
    /// Deterministic SHA-256 digest over all effective in-memory [`ScenarioConfig`] parameters.
    pub effective_config_sha256: String,
    /// Repository-relative dataset manifest path declared on `scenario.simulation`.
    pub dataset_manifest_path: String,
    /// 64-character lowercase hex SHA-256 digest pinned on `scenario.simulation.dataset_manifest_sha256`.
    pub dataset_manifest_sha256: String,
    /// Verified 64-character lowercase hex encoding of `scenario.simulation.master_seed`.
    pub seed_hex: String,
    /// Deterministic SHA-256 digest over all resolved [`HindcastExecutionPolicy`] parameters.
    pub effective_policy_sha256: String,
    /// Optional external runtime policy file SHA-256 supplied on `policy.policy_sha256`.
    pub policy_sha256: Option<String>,
    /// Deterministic SHA-256 digest over the synthetic conditioning schedule slots.
    pub synthetic_schedule_sha256: String,
    /// Optional path-count override applied by `policy.override_paths`.
    pub override_paths_configured: Option<u32>,
    /// Exact `powsec-core` crate version (`CARGO_PKG_VERSION`).
    pub crate_version: String,
    /// Exact Rust compiler target triple (`POWSEC_TARGET_TRIPLE`).
    pub target_triple: String,
}

/// Output of [`execute_synthetic_conditioned_hindcast`], carrying complete `PSM-REQ-008` effective
/// replay metadata ([`SyntheticHindcastProvenance`]) while remaining type-distinct from
/// [`Regime2HindcastReport`] so unauthenticated synthetic runs can never claim empirical `M3`
/// evaluation-vintage certification.
#[derive(Debug, Clone, PartialEq)]
pub struct SyntheticConditionedHindcastReport {
    /// Complete effective configuration, seed, manifest-pin, policy, schedule, and build provenance.
    pub provenance: SyntheticHindcastProvenance,
    /// Scenario identifier (`scenario_id`).
    pub scenario_id: String,
    /// Executed Monte Carlo trajectory count $M$.
    pub paths_executed: u32,
    /// Rayon worker threads requested by the execution policy (`0` = ambient pool).
    pub rayon_threads_configured: usize,
    /// Regular step duration in hours.
    pub time_step_hours: f64,
    /// Exact integer number of substeps executed per 24-hour UTC calendar day.
    pub steps_per_day: u32,
    /// Total executed steps per trajectory (`daily.len() * steps_per_day`).
    pub total_steps_per_path: u64,
    /// Daily ensemble summaries in chronological UTC order.
    pub daily: Vec<DailyHindcastSummary>,
    /// Post-cutoff completed epoch summaries in ordinal order (`1, 2, ...`).
    pub completed_epochs: Vec<EpochHindcastSummary>,
    /// True pathwise corporate BTC sale window summaries in policy order.
    pub corporate_sale_windows: Vec<WindowCorporateSaleSummary>,
    /// Pooled price-binned difficulty ratio `D_close / D_0` across all paths and days.
    pub binned_difficulty_ratio: BinnedConditionalCurve,
    /// Per-cohort pooled price-binned capitulation curves across all paths and days.
    pub binned_cohort_capitulation: Vec<CohortBinnedCapitulationCurves>,
    /// Contiguous complete exit-cascade window summaries.
    pub exit_cascade_months: Vec<HindcastExitCascadeMonthSummary>,
    /// Trailing schedule days omitted after the last complete `exit_cascade_window_days` window.
    pub exit_cascade_trailing_remainder_days: usize,
    /// Maximum BTC conservation residual observed across all paths and steps.
    pub max_btc_conservation_residual: f64,
    /// Maximum OTC buffer conservation residual observed across all paths and steps.
    pub max_otc_conservation_residual: f64,
    /// Maximum USD conservation residual observed across all paths and steps.
    pub max_usd_conservation_residual: f64,
}

struct ResolvedSaleWindow {
    spec: HindcastSaleWindowSpec,
    treasury_index: usize,
    start_day_idx: usize,
    end_day_idx: usize,
}

// Flat structure-of-arrays per-path daily storage: O(1) heap allocations per trajectory rather
// than 8 Vec headers per day per path.
struct PathHindcastData {
    spot_btc_close_usd: Vec<f64>,
    active_hashrate_ehs: Vec<f64>,
    difficulty_close: Vec<f64>,
    blocks_mined: Vec<u64>,
    total_fee_btc: Vec<f64>,
    inscription_fee_btc: Vec<f64>,
    clearing_fee_sat_per_vb: Vec<f64>,
    ai_equity_factor: Vec<f64>,
    open_session_equity_spread: Vec<Option<f64>>,
    etf_redemption_btc: Vec<f64>,
    etf_aum_btc: Vec<f64>,
    futures_basis_annual_pct: Vec<f64>,
    basis_unwind_btc: Vec<f64>,
    nakamoto_coefficient_51: Vec<Option<u32>>,
    no_entity_majority: Vec<bool>,
    hhi_entity_lb: Vec<Option<f64>>,
    hhi_entity_ub_disjoint: Vec<Option<f64>>,
    hhi_entity_ub: Vec<Option<f64>>,
    max_named_entity_share: Vec<Option<f64>>,
    window_signaling_share: Vec<f64>,
    soft_fork_active: Vec<bool>,
    cohort_active_ehs: Vec<f64>,
    cohort_equity_index: Vec<f64>,
    cohort_insolvent: Vec<bool>,
    corp_btc_sold: Vec<f64>,
    corp_gross_mnav: Vec<f64>,
    corp_net_ltv: Vec<f64>,
    corp_secured_ltv: Vec<f64>,
    corp_wiped_out: Vec<bool>,
    completed_epochs: Vec<(f64, f64)>,
    max_btc_conservation_residual: f64,
    max_otc_conservation_residual: f64,
    max_usd_conservation_residual: f64,
}

struct PathFailure {
    path_index: u64,
    step_index: Option<u64>,
    source: SimulationError,
}

struct CoreHindcastOutput {
    paths_executed: u32,
    steps_per_day: u32,
    total_steps_per_path: u64,
    daily: Vec<DailyHindcastSummary>,
    completed_epochs: Vec<EpochHindcastSummary>,
    corporate_sale_windows: Vec<WindowCorporateSaleSummary>,
    binned_difficulty_ratio: BinnedConditionalCurve,
    binned_cohort_capitulation: Vec<CohortBinnedCapitulationCurves>,
    exit_cascade_months: Vec<HindcastExitCascadeMonthSummary>,
    exit_cascade_trailing_remainder_days: usize,
    max_btc_conservation_residual: f64,
    max_otc_conservation_residual: f64,
    max_usd_conservation_residual: f64,
}

fn validate_cohort_index_group(
    indices: &[usize],
    cohort_count: usize,
    label: &str,
) -> Result<BTreeSet<usize>, HindcastError> {
    if indices.is_empty() {
        return Err(HindcastError::InvalidExecutionPolicy {
            detail: format!("{label} cannot be empty"),
        });
    }
    let mut seen = BTreeSet::new();
    for &idx in indices {
        if idx >= cohort_count {
            return Err(HindcastError::InvalidExecutionPolicy {
                detail: format!("{label} index {idx} out of bounds for {cohort_count} cohorts"),
            });
        }
        if !seen.insert(idx) {
            return Err(HindcastError::InvalidExecutionPolicy {
                detail: format!("duplicate cohort index {idx} in {label}"),
            });
        }
    }
    Ok(seen)
}

fn validate_policy_scalars(
    scenario: &ScenarioConfig,
    policy: &HindcastExecutionPolicy,
) -> Result<(), HindcastError> {
    if let Some(digest) = &policy.policy_sha256
        && !is_lower_sha256_hex(digest)
    {
        return Err(HindcastError::InvalidExecutionPolicy {
            detail: String::from(
                "policy_sha256 must be exactly 64 lowercase hexadecimal characters",
            ),
        });
    }
    if policy.max_substeps_per_day == 0 {
        return Err(HindcastError::InvalidExecutionPolicy {
            detail: String::from("max_substeps_per_day must be >= 1"),
        });
    }
    if policy.max_completed_epochs_per_path == 0 {
        return Err(HindcastError::InvalidExecutionPolicy {
            detail: String::from("max_completed_epochs_per_path must be >= 1"),
        });
    }
    if policy.max_retained_path_day_records == 0 {
        return Err(HindcastError::InvalidExecutionPolicy {
            detail: String::from("max_retained_path_day_records must be >= 1"),
        });
    }
    if policy.max_workspace_bytes == 0 {
        return Err(HindcastError::InvalidExecutionPolicy {
            detail: String::from("max_workspace_bytes must be >= 1"),
        });
    }
    policy
        .conservation_policy
        .validate()
        .map_err(|err| HindcastError::InvalidExecutionPolicy {
            detail: err.to_string(),
        })?;
    if policy.exit_cascade_window_days == 0 {
        return Err(HindcastError::InvalidExecutionPolicy {
            detail: String::from("exit_cascade_window_days must be >= 1"),
        });
    }
    if policy.price_bin_grid_policy.bin_count == 0 {
        return Err(HindcastError::PriceBinGrid(
            LegacyMatchingError::InvalidBinGridPolicy {
                detail: String::from("bin_count must be >= 1"),
            },
        ));
    }
    PriceBinGrid::from_policy(PriceBinGridPolicy {
        lower_bound_usd: policy.price_bin_grid_policy.lower_bound_usd,
        bin_width_usd: policy.price_bin_grid_policy.bin_width_usd,
        bin_count: 1,
    })
    .map_err(HindcastError::PriceBinGrid)?;

    let cohort_count = scenario.engine2_miners.cohorts.len();
    let ai_set = validate_cohort_index_group(
        &policy.ai_pivot_cohort_indices,
        cohort_count,
        "ai_pivot_cohort_indices",
    )?;
    let pure_set = validate_cohort_index_group(
        &policy.pure_play_cohort_indices,
        cohort_count,
        "pure_play_cohort_indices",
    )?;
    if !ai_set.is_disjoint(&pure_set) {
        return Err(HindcastError::InvalidExecutionPolicy {
            detail: String::from(
                "ai_pivot_cohort_indices and pure_play_cohort_indices must be disjoint",
            ),
        });
    }
    Ok(())
}

fn resolve_corporate_sale_windows(
    scenario: &ScenarioConfig,
    schedule: &[DailyAiConditioningSlot],
    policy: &HindcastExecutionPolicy,
) -> Result<Vec<ResolvedSaleWindow>, HindcastError> {
    if policy.corporate_sale_windows.is_empty() {
        return Ok(Vec::new());
    }
    let treasury_index_by_id: BTreeMap<&str, usize> = scenario
        .engine5_liquidity_cascade
        .corporate_treasuries
        .iter()
        .enumerate()
        .map(|(idx, cfg)| (cfg.entity_id.as_str(), idx))
        .collect();
    let day_index_by_date: BTreeMap<&str, usize> = schedule
        .iter()
        .enumerate()
        .map(|(idx, slot)| (slot.date_utc.as_str(), idx))
        .collect();

    let mut seen_windows = BTreeSet::new();
    let mut resolved = try_reserve_vec(policy.corporate_sale_windows.len(), "sale windows")?;
    for spec in &policy.corporate_sale_windows {
        let Some(&treasury_index) = treasury_index_by_id.get(spec.entity_id.as_str()) else {
            return Err(HindcastError::InvalidExecutionPolicy {
                detail: format!(
                    "unknown corporate treasury entity_id `{}` in corporate_sale_windows",
                    spec.entity_id
                ),
            });
        };
        let Some(start_day) = parse_utc_civil_day(&spec.start_date_utc) else {
            return Err(HindcastError::InvalidExecutionPolicy {
                detail: format!(
                    "invalid start_date_utc `{}` in corporate_sale_windows",
                    spec.start_date_utc
                ),
            });
        };
        let Some(end_day) = parse_utc_civil_day(&spec.end_date_utc) else {
            return Err(HindcastError::InvalidExecutionPolicy {
                detail: format!(
                    "invalid end_date_utc `{}` in corporate_sale_windows",
                    spec.end_date_utc
                ),
            });
        };
        if start_day > end_day {
            return Err(HindcastError::InvalidExecutionPolicy {
                detail: format!(
                    "corporate sale window for `{}` has start_date_utc `{}` > end_date_utc `{}`",
                    spec.entity_id, spec.start_date_utc, spec.end_date_utc
                ),
            });
        }
        let Some(&start_day_idx) = day_index_by_date.get(spec.start_date_utc.as_str()) else {
            return Err(HindcastError::InvalidExecutionPolicy {
                detail: format!(
                    "corporate sale window start_date_utc `{}` is outside schedule",
                    spec.start_date_utc
                ),
            });
        };
        let Some(&end_day_idx) = day_index_by_date.get(spec.end_date_utc.as_str()) else {
            return Err(HindcastError::InvalidExecutionPolicy {
                detail: format!(
                    "corporate sale window end_date_utc `{}` is outside schedule",
                    spec.end_date_utc
                ),
            });
        };
        let key = (
            spec.entity_id.as_str(),
            spec.start_date_utc.as_str(),
            spec.end_date_utc.as_str(),
        );
        if !seen_windows.insert(key) {
            return Err(HindcastError::InvalidExecutionPolicy {
                detail: format!(
                    "duplicate corporate sale window ({}, {}, {})",
                    spec.entity_id, spec.start_date_utc, spec.end_date_utc
                ),
            });
        }
        resolved.push(ResolvedSaleWindow {
            spec: spec.clone(),
            treasury_index,
            start_day_idx,
            end_day_idx,
        });
    }

    Ok(resolved)
}

fn estimate_hindcast_workspace_bytes(
    scenario: &ScenarioConfig,
    days_count: usize,
    steps_per_day: u32,
    paths_usize: usize,
    policy: &HindcastExecutionPolicy,
) -> Result<usize, HindcastError> {
    use core::mem::size_of;

    let err_overflow = |label: &str| HindcastError::WorkMemoryBudgetExceeded {
        detail: format!("workspace byte estimate overflowed usize at {label}"),
    };
    let mul = |a: usize, b: usize, label: &str| a.checked_mul(b).ok_or_else(|| err_overflow(label));
    let add = |a: usize, b: usize, label: &str| a.checked_add(b).ok_or_else(|| err_overflow(label));

    let cohort_count = scenario.engine2_miners.cohorts.len();
    let pool_count = scenario.engine3_pool_governance.pools.len();
    let treasury_count = scenario
        .engine5_liquidity_cascade
        .corporate_treasuries
        .len();
    let bin_count = policy.price_bin_grid_policy.bin_count;
    let window_count = policy.corporate_sale_windows.len();
    let max_epochs_per_path = policy.max_completed_epochs_per_path;

    // 1. Sale-window resolution metadata + cloned strings + output WindowCorporateSaleSummary
    //    (budgeted BEFORE cloning/resolving policy.corporate_sale_windows).
    let mut window_string_bytes = 0_usize;
    for spec in &policy.corporate_sale_windows {
        let s_len = add(
            spec.entity_id.len(),
            add(
                spec.start_date_utc.len(),
                spec.end_date_utc.len(),
                "window_date_strings",
            )?,
            "window_spec_strings",
        )?;
        window_string_bytes = add(
            window_string_bytes,
            mul(s_len, 2, "window_string_clones")?,
            "window_string_total",
        )?;
    }
    let per_window_struct = add(
        add(
            size_of::<ResolvedSaleWindow>(),
            size_of::<WindowCorporateSaleSummary>(),
            "window_structs",
        )?,
        64,
        "per_window_total",
    )?;
    let window_bytes = add(
        mul(window_count, per_window_struct, "window_struct_bytes")?,
        add(
            window_string_bytes,
            add(
                mul(days_count, 24, "day_index_map")?,
                mul(treasury_count, 24, "treasury_index_map")?,
                "lookup_maps",
            )?,
            "window_aux_bytes",
        )?,
        "window_bytes",
    )?;

    // 2. Price-bin grid edge array (`(bin_count + 1) * f64`), live from pre-dispatch to return.
    let grid_edge_bytes = mul(
        add(bin_count, 1, "bin_edges")?,
        size_of::<f64>(),
        "grid_edge_bytes",
    )?;

    // 3. Retained per-path heap buffers inside PathHindcastData, using exact `size_of` per element.
    let retained_records = mul(paths_usize, days_count, "retained_records")?;
    let per_path_day_fixed_elem = 12 * size_of::<f64>()
        + size_of::<u64>()
        + 5 * size_of::<Option<f64>>()
        + size_of::<Option<u32>>()
        + size_of::<[bool; 2]>();
    let fixed_path_day_bytes = mul(
        retained_records,
        per_path_day_fixed_elem,
        "fixed_path_day_bytes",
    )?;
    let cohort_records = mul(retained_records, cohort_count, "cohort_records")?;
    let per_cohort_day_elem = 2 * size_of::<f64>() + size_of::<bool>();
    let cohort_path_bytes = mul(cohort_records, per_cohort_day_elem, "cohort_path_bytes")?;
    let treasury_records = mul(retained_records, treasury_count, "treasury_records")?;
    let per_treasury_day_elem = 4 * size_of::<f64>() + size_of::<bool>();
    let treasury_path_bytes = mul(
        treasury_records,
        per_treasury_day_elem,
        "treasury_path_bytes",
    )?;
    let per_path_epoch_cap = mul(
        max_epochs_per_path,
        size_of::<(f64, f64)>(),
        "per_path_epoch_cap",
    )?;
    let all_path_epochs_bytes = mul(paths_usize, per_path_epoch_cap, "all_path_epochs_bytes")?;
    let retained_heap_bytes = add(
        add(fixed_path_day_bytes, cohort_path_bytes, "retained_part1")?,
        add(treasury_path_bytes, all_path_epochs_bytes, "retained_part2")?,
        "retained_heap_bytes",
    )?;

    let slot_vec_bytes = mul(
        paths_usize,
        size_of::<Option<Result<PathHindcastData, PathFailure>>>(),
        "slot_vec_bytes",
    )?;
    let path_data_vec_bytes = mul(
        paths_usize,
        size_of::<PathHindcastData>(),
        "path_data_vec_bytes",
    )?;

    // Phase A peak (parallel worker execution): `slots` + `effective_workers` concurrent workspaces
    // where `rngs[0..K]`, `substep_marks[0..K]`, `eps1`, `eps2`, `u_bridge`, `ai_residual_exp`,
    // `shocks[0..K]`, jump posterior/marks/bucket elements, and `CoupledPathState` coexist.
    let raw_workers = if policy.rayon_threads == 0 {
        rayon::current_num_threads().max(1)
    } else {
        policy.rayon_threads
    };
    let effective_workers = raw_workers.min(paths_usize.max(1));
    let k_usize = steps_per_day as usize;
    let per_k_sampler_elem = size_of::<StepStageRng>()
        + size_of::<Vec<f64>>()
        + 4 * size_of::<f64>()
        + size_of::<ConditionedSubstepShock>();
    let per_worker_substeps = mul(k_usize, per_k_sampler_elem, "per_worker_substeps")?;
    let max_jumps =
        (scenario.exogenous_factors.max_posterior_jump_count as usize).saturating_add(1);
    let per_worker_jump_tables = mul(max_jumps, 8 * size_of::<f64>(), "per_worker_jump_tables")?;
    let sig_win = scenario
        .engine3_pool_governance
        .soft_fork_signaling
        .signaling_window_blocks as usize;
    let e5 = &scenario.engine5_liquidity_cascade;
    let dt_hours = scenario.simulation.time_step_hours;
    if !(dt_hours.is_finite() && dt_hours > 0.0)
        || !(e5.etf_momentum_window_days.is_finite() && e5.etf_momentum_window_days >= 0.0)
        || !(e5.realized_vol_window_days.is_finite() && e5.realized_vol_window_days >= 0.0)
    {
        return Err(HindcastError::WorkMemoryBudgetExceeded {
            detail: String::from("invalid time step or Engine 5 history lookback window"),
        });
    }
    let e5_lag_f = libm::floor(HOURS_PER_DAY * e5.etf_momentum_window_days / dt_hours);
    let e5_vol_f = libm::ceil(HOURS_PER_DAY * e5.realized_vol_window_days / dt_hours).max(1.0);
    let max_f64_elems = (isize::MAX as usize / size_of::<f64>()) as f64;
    if !(e5_lag_f < max_f64_elems && e5_vol_f < max_f64_elems) {
        return Err(HindcastError::WorkMemoryBudgetExceeded {
            detail: String::from("Engine 5 history window exceeds addressable storage"),
        });
    }
    // Matches `engine5::window_lengths` + `filled_window` (`try_reserve_exact(len + 1)`):
    // `floor(24 * W_mom / dt) + 3` and `max(1, ceil(24 * W_vol / dt)) + 1` f64 elements.
    let e5_mom_cap = add(e5_lag_f as usize, 3, "e5_mom_cap")?;
    let e5_vol_cap = add(e5_vol_f as usize, 1, "e5_vol_cap")?;
    let e5_history_bytes = mul(
        add(e5_mom_cap, e5_vol_cap, "e5_history_elems")?,
        size_of::<f64>(),
        "e5_history_bytes",
    )?;
    let per_worker_state_heap = add(
        add(
            mul(cohort_count, 160, "state_cohorts")?,
            mul(pool_count, 128, "state_pools")?,
            "state_cp",
        )?,
        add(
            mul(treasury_count, 160, "state_treasuries")?,
            add(
                add(sig_win, 512, "state_rings")?,
                e5_history_bytes,
                "state_rings_and_e5_histories",
            )?,
            "state_tr",
        )?,
        "per_worker_state_heap",
    )?;
    let per_worker_day_scratch = add(
        mul(cohort_count, 2 * size_of::<f64>(), "worker_cohort_scratch")?,
        mul(treasury_count, size_of::<f64>(), "worker_treasury_scratch")?,
        "per_worker_day_scratch",
    )?;
    let per_worker_total = add(
        add(
            per_worker_substeps,
            add(
                per_worker_jump_tables,
                size_of::<CoupledPathState>(),
                "worker_jump_and_state",
            )?,
            "worker_sampler_and_state",
        )?,
        add(
            per_worker_state_heap,
            per_worker_day_scratch,
            "worker_heap_and_scratch",
        )?,
        "per_worker_total",
    )?;
    let phase_a_peak = add(
        slot_vec_bytes,
        mul(effective_workers, per_worker_total, "all_workers_bytes")?,
        "phase_a_peak",
    )?;

    // Phase B peak (collection): `slots` and `path_data` headers simultaneously reserved.
    let phase_b_peak = add(slot_vec_bytes, path_data_vec_bytes, "phase_b_peak")?;

    // Phase C peak (reduction): `path_data` headers + output report vectors + two simultaneous
    // `PriceOutcomeSample` pools + `bin_conditional_means` internal `Vec<Vec<f64>>` buckets +
    // sample scratch vectors.
    let curve_count = add(1, mul(2, cohort_count, "cohort_curves")?, "curve_count")?;
    let per_curve_bytes = add(
        size_of::<BinnedConditionalCurve>(),
        mul(
            bin_count,
            size_of::<PriceBinSummary>(),
            "per_curve_bins_bytes",
        )?,
        "per_curve_bytes",
    )?;
    let mut all_output_curves_bytes = mul(curve_count, per_curve_bytes, "all_output_curves_bytes")?;
    for c in &scenario.engine2_miners.cohorts {
        let cohort_curve_id_bytes = add(
            size_of::<String>(),
            c.cohort_id.len(),
            "cohort_curve_id_bytes",
        )?;
        all_output_curves_bytes = add(
            all_output_curves_bytes,
            cohort_curve_id_bytes,
            "all_output_curves_with_cohort_ids",
        )?;
    }
    let mut per_day_string_payload_bytes = 16_usize; // YYYY-MM-DD date_utc
    for c in &scenario.engine2_miners.cohorts {
        per_day_string_payload_bytes = add(
            per_day_string_payload_bytes,
            c.cohort_id.len(),
            "day_cohort_id_str",
        )?;
    }
    for t in &scenario.engine5_liquidity_cascade.corporate_treasuries {
        per_day_string_payload_bytes = add(
            per_day_string_payload_bytes,
            t.entity_id.len(),
            "day_treasury_id_str",
        )?;
    }
    let per_day_output_bytes = add(
        add(
            size_of::<DailyHindcastSummary>(),
            per_day_string_payload_bytes,
            "day_summary_with_strings",
        )?,
        add(
            mul(
                cohort_count,
                size_of::<DailyCohortHindcastSummary>(),
                "day_cohort_out",
            )?,
            mul(
                treasury_count,
                size_of::<DailyCorporateTreasuryHindcastSummary>(),
                "day_treasury_out",
            )?,
            "day_nested_out",
        )?,
        "per_day_output_bytes",
    )?;
    let daily_output_bytes = mul(days_count, per_day_output_bytes, "daily_output_bytes")?;
    let epoch_output_bytes = mul(
        max_epochs_per_path,
        size_of::<EpochHindcastSummary>(),
        "epoch_output_bytes",
    )?;
    let exit_months_count = days_count / policy.exit_cascade_window_days;
    let exit_output_bytes = mul(
        exit_months_count,
        add(
            size_of::<HindcastExitCascadeMonthSummary>(),
            32,
            "exit_month_with_date_strings",
        )?,
        "exit_output_bytes",
    )?;
    let pooling_samples_bytes = mul(
        mul(retained_records, 2, "two_sample_pools")?,
        size_of::<PriceOutcomeSample>(),
        "pooling_samples_bytes",
    )?;
    // Charge 2x geometric Vec::push growth factor for `bin_conditional_means` per-bin sample vectors.
    let binner_internal_bytes = add(
        mul(bin_count, size_of::<Vec<f64>>(), "binner_bucket_headers")?,
        mul(
            mul(retained_records, 2, "binner_2x_push_slack")?,
            size_of::<f64>(),
            "binner_bucket_values",
        )?,
        "binner_internal_bytes",
    )?;
    let reduction_bufs_bytes = mul(paths_usize, 4 * size_of::<f64>(), "reduction_bufs_bytes")?;

    let mut phase_c_peak = add(path_data_vec_bytes, all_output_curves_bytes, "c1")?;
    phase_c_peak = add(phase_c_peak, daily_output_bytes, "c2")?;
    phase_c_peak = add(phase_c_peak, epoch_output_bytes, "c3")?;
    phase_c_peak = add(phase_c_peak, exit_output_bytes, "c4")?;
    phase_c_peak = add(phase_c_peak, pooling_samples_bytes, "c5")?;
    phase_c_peak = add(phase_c_peak, binner_internal_bytes, "c6")?;
    phase_c_peak = add(phase_c_peak, reduction_bufs_bytes, "c7")?;

    let transient_peak = phase_a_peak.max(phase_b_peak).max(phase_c_peak);
    let persistent_base = add(
        window_bytes,
        add(grid_edge_bytes, retained_heap_bytes, "grid_and_retained")?,
        "persistent_base",
    )?;
    add(persistent_base, transient_peak, "total_workspace_bytes")
}

fn preflight_workspace_bytes(
    scenario: &ScenarioConfig,
    days_count: usize,
    steps_per_day: u32,
    paths_usize: usize,
    policy: &HindcastExecutionPolicy,
) -> Result<(), HindcastError> {
    let total_bytes = estimate_hindcast_workspace_bytes(
        scenario,
        days_count,
        steps_per_day,
        paths_usize,
        policy,
    )?;
    if total_bytes > policy.max_workspace_bytes {
        return Err(HindcastError::WorkMemoryBudgetExceeded {
            detail: format!(
                "estimated workspace bytes ({total_bytes}) exceed max_workspace_bytes ({})",
                policy.max_workspace_bytes
            ),
        });
    }
    Ok(())
}

pub(crate) fn validate_step_grid_alignment(
    scenario: &ScenarioConfig,
    schedule_days: usize,
    max_substeps_per_day: u32,
) -> Result<u32, HindcastError> {
    let dt = scenario.simulation.time_step_hours;
    let final_dt = scenario.simulation.final_step_hours;
    let horizon_days = scenario.simulation.horizon_days;
    let total_steps = scenario.simulation.total_steps;
    let schedule_days_u64 = schedule_days as u64;
    if schedule_days == 0 || !total_steps.is_multiple_of(schedule_days_u64) {
        return Err(HindcastError::StepGridMismatch {
            schedule_days,
            time_step_hours: dt,
            total_steps,
            final_step_hours: final_dt,
        });
    }
    let k_u64 = total_steps / schedule_days_u64;
    if k_u64 < 1 {
        return Err(HindcastError::StepGridMismatch {
            schedule_days,
            time_step_hours: dt,
            total_steps,
            final_step_hours: final_dt,
        });
    }
    if k_u64 > u64::from(max_substeps_per_day) {
        return Err(HindcastError::WorkMemoryBudgetExceeded {
            detail: format!(
                "steps_per_day ({k_u64}) exceeds max_substeps_per_day ({max_substeps_per_day})"
            ),
        });
    }
    let steps_per_day = k_u64 as u32;
    let kf = f64::from(steps_per_day);
    let expected_dt = HOURS_PER_DAY / kf;
    if horizon_days != (schedule_days as f64)
        || dt != expected_dt
        || dt * kf != HOURS_PER_DAY
        || final_dt != dt
    {
        return Err(HindcastError::StepGridMismatch {
            schedule_days,
            time_step_hours: dt,
            total_steps,
            final_step_hours: final_dt,
        });
    }
    Ok(steps_per_day)
}

pub(crate) fn preflight_window_prior_jump_tail(
    scenario: &ScenarioConfig,
    schedule: &[DailyAiConditioningSlot],
) -> Result<(), HindcastError> {
    if !schedule.iter().any(|slot| slot.ai_market_open) {
        return Ok(());
    }
    let exog = &scenario.exogenous_factors;
    let lambda_window = exog.jump_intensity_per_year * (HOURS_PER_DAY / HOURS_PER_YEAR);
    let log_tail =
        log_poisson_upper_tail(lambda_window, exog.max_posterior_jump_count).map_err(|source| {
            HindcastError::WindowPriorJumpTailExceedsTolerance {
                window_hours: HOURS_PER_DAY,
                source,
            }
        })?;
    let log_tol = libm::log(exog.posterior_jump_tail_mass_tol);
    if !log_tol.is_finite() || log_tail > log_tol {
        return Err(HindcastError::WindowPriorJumpTailExceedsTolerance {
            window_hours: HOURS_PER_DAY,
            source: ScenarioError::PoissonTailTruncationExceeded {
                log_tail_mass: log_tail,
                log_max_allowed: log_tol,
                max_posterior_jump_count: exog.max_posterior_jump_count,
            },
        });
    }
    Ok(())
}

#[allow(clippy::too_many_arguments)]
fn compute_corporate_day_ratios(
    btc_holdings: f64,
    convertible_debt_usd: f64,
    secured_debt_usd: f64,
    corporate_cash_usd: f64,
    corporate_equity_usd: f64,
    closing_spot: f64,
    path_index: u64,
    day_start_step: u64,
    k_u64: u64,
) -> Result<(f64, f64, f64), PathFailure> {
    if btc_holdings == 0.0 {
        return Ok((0.0, 0.0, 0.0));
    }
    let gross_btc_usd = btc_holdings * closing_spot;
    if !gross_btc_usd.is_finite() || gross_btc_usd <= 0.0 {
        return Err(PathFailure {
            path_index,
            step_index: Some(day_start_step + k_u64 - 1),
            source: SimulationError::NonFiniteArithmetic {
                stage: crate::rng::StageId::Stage5Engine5Cascade,
                detail: "corporate gross BTC value non-finite or non-positive",
            },
        });
    }
    let net_debt = (convertible_debt_usd + secured_debt_usd - corporate_cash_usd).max(0.0);
    Ok((
        corporate_equity_usd / gross_btc_usd,
        net_debt / gross_btc_usd,
        secured_debt_usd / gross_btc_usd,
    ))
}

type DayClosingConcentration = (
    Option<u32>,
    bool,
    Option<f64>,
    Option<f64>,
    Option<f64>,
    Option<f64>,
);

fn evaluate_day_closing_concentration(
    scenario: &ScenarioConfig,
    closing_active_total: f64,
    cohort_active: &[f64],
    pool_shares: Option<&[f64]>,
    path_index: u64,
    day_start_step: u64,
    k_u64: u64,
) -> Result<DayClosingConcentration, PathFailure> {
    Ok(
        if closing_active_total > 0.0
            && let Some(pool_shares) = pool_shares
        {
            let metrics = evaluate_entity_concentration(
                &scenario.engine2_miners,
                &scenario.engine3_pool_governance,
                cohort_active,
                pool_shares,
            )
            .map_err(|source| PathFailure {
                path_index,
                step_index: Some(day_start_step + k_u64 - 1),
                source,
            })?;
            (
                metrics.nakamoto_coefficient_51,
                metrics.no_entity_majority,
                Some(metrics.hhi_entity_lb),
                Some(metrics.hhi_entity_ub_disjoint),
                Some(metrics.hhi_entity_ub),
                Some(metrics.max_named_entity_share),
            )
        } else {
            (None, true, None, None, None, None)
        },
    )
}

fn run_single_hindcast_path(
    scenario: &ScenarioConfig,
    schedule: &[DailyAiConditioningSlot],
    steps_per_day: u32,
    policy: &HindcastExecutionPolicy,
    path_index: u64,
) -> Result<PathHindcastData, PathFailure> {
    let mut state = CoupledPathState::from_scenario(scenario).map_err(|source| PathFailure {
        path_index,
        step_index: None,
        source,
    })?;
    let days_count = schedule.len();
    let cohort_count = scenario.engine2_miners.cohorts.len();
    let treasury_count = scenario
        .engine5_liquidity_cascade
        .corporate_treasuries
        .len();
    let cohort_total = days_count.checked_mul(cohort_count).ok_or(PathFailure {
        path_index,
        step_index: None,
        source: SimulationError::InvalidExogenousState {
            detail: "path cohort buffer length overflow",
        },
    })?;
    let treasury_total = days_count.checked_mul(treasury_count).ok_or(PathFailure {
        path_index,
        step_index: None,
        source: SimulationError::InvalidExogenousState {
            detail: "path treasury buffer length overflow",
        },
    })?;

    let mut spot_btc_close_usd = try_reserve_vec_path(days_count, path_index, "spot buffer")?;
    let mut active_hashrate_ehs = try_reserve_vec_path(days_count, path_index, "hashrate buffer")?;
    let mut difficulty_close = try_reserve_vec_path(days_count, path_index, "difficulty buffer")?;
    let mut blocks_mined = try_reserve_vec_path(days_count, path_index, "blocks buffer")?;
    let mut total_fee_btc = try_reserve_vec_path(days_count, path_index, "fee buffer")?;
    let mut inscription_fee_btc =
        try_reserve_vec_path(days_count, path_index, "inscription fee buffer")?;
    let mut clearing_fee_sat_per_vb =
        try_reserve_vec_path(days_count, path_index, "clearing fee buffer")?;
    let mut ai_equity_factor = try_reserve_vec_path(days_count, path_index, "AI factor buffer")?;
    let mut open_session_equity_spread =
        try_reserve_vec_path(days_count, path_index, "equity spread buffer")?;
    let mut etf_redemption_btc = try_reserve_vec_path(days_count, path_index, "ETF flow buffer")?;
    let mut etf_aum_btc = try_reserve_vec_path(days_count, path_index, "ETF AUM buffer")?;
    let mut futures_basis_annual_pct =
        try_reserve_vec_path(days_count, path_index, "basis pct buffer")?;
    let mut basis_unwind_btc = try_reserve_vec_path(days_count, path_index, "basis unwind buffer")?;
    let mut nakamoto_coefficient_51 =
        try_reserve_vec_path(days_count, path_index, "nakamoto buffer")?;
    let mut no_entity_majority =
        try_reserve_vec_path(days_count, path_index, "majority flag buffer")?;
    let mut hhi_entity_lb = try_reserve_vec_path(days_count, path_index, "HHI lb buffer")?;
    let mut hhi_entity_ub_disjoint =
        try_reserve_vec_path(days_count, path_index, "HHI ub disjoint buffer")?;
    let mut hhi_entity_ub = try_reserve_vec_path(days_count, path_index, "HHI ub buffer")?;
    let mut max_named_entity_share =
        try_reserve_vec_path(days_count, path_index, "max share buffer")?;
    let mut window_signaling_share =
        try_reserve_vec_path(days_count, path_index, "signaling buffer")?;
    let mut soft_fork_active = try_reserve_vec_path(days_count, path_index, "soft fork buffer")?;

    let mut cohort_active_ehs =
        try_reserve_vec_path(cohort_total, path_index, "flat cohort active buffer")?;
    let mut cohort_equity_index =
        try_reserve_vec_path(cohort_total, path_index, "flat cohort equity buffer")?;
    let mut cohort_insolvent =
        try_reserve_vec_path(cohort_total, path_index, "flat cohort insolvent buffer")?;

    let mut corp_btc_sold =
        try_reserve_vec_path(treasury_total, path_index, "flat corp sold buffer")?;
    let mut corp_gross_mnav =
        try_reserve_vec_path(treasury_total, path_index, "flat corp mNAV buffer")?;
    let mut corp_net_ltv =
        try_reserve_vec_path(treasury_total, path_index, "flat corp net LTV buffer")?;
    let mut corp_secured_ltv =
        try_reserve_vec_path(treasury_total, path_index, "flat corp secured LTV buffer")?;
    let mut corp_wiped_out =
        try_reserve_vec_path(treasury_total, path_index, "flat corp wiped-out buffer")?;

    let max_epochs_cap = policy.max_completed_epochs_per_path;
    let mut prev_open_equity = vec![1.0_f64; cohort_count];
    let mut daily_corp_btc_sold = vec![0.0_f64; treasury_count];
    let mut day_cohort_active_scratch = vec![0.0_f64; cohort_count];
    let mut completed_epochs =
        try_reserve_vec_path(max_epochs_cap, path_index, "completed epochs buffer")?;
    let mut max_btc_res = 0.0_f64;
    let mut max_otc_res = 0.0_f64;
    let mut max_usd_res = 0.0_f64;

    let step_hours = scenario.simulation.time_step_hours;
    let k_u64 = u64::from(steps_per_day);
    let k_usize = steps_per_day as usize;
    let ai_pivot = &policy.ai_pivot_cohort_indices;
    let pure_play = &policy.pure_play_cohort_indices;

    for (day_idx, slot) in schedule.iter().enumerate() {
        let day_start_step = (day_idx as u64) * k_u64;
        let mut daily_blocks_mined = 0_u64;
        let mut daily_total_fee_btc = 0.0_f64;
        let mut daily_inscription_fee_btc = 0.0_f64;
        let mut daily_etf_redemption_btc = 0.0_f64;
        let mut daily_basis_unwind_btc = 0.0_f64;
        daily_corp_btc_sold.fill(0.0);

        let mut accumulate_report = |report: &crate::orchestrator::CoupledStepReport,
                                     step_idx: u64|
         -> Result<(), PathFailure> {
            daily_blocks_mined += u64::from(report.stage1_engine1.blocks_mined);
            daily_total_fee_btc += report.stage2_engine4.total_fee_revenue_btc;
            daily_inscription_fee_btc += report.stage2_engine4.inscription_fee_revenue_btc;
            daily_etf_redemption_btc += report.stage5_engine5.q_etf_spot_btc;
            daily_basis_unwind_btc += report.stage5_engine5.q_basis_btc;
            for (acc, out) in daily_corp_btc_sold
                .iter_mut()
                .zip(report.stage5_engine5.treasuries.iter())
            {
                *acc += out.btc_sold;
            }
            for retarget in &report.stage1_engine1.retargets {
                if completed_epochs.len() >= max_epochs_cap {
                    return Err(PathFailure {
                        path_index,
                        step_index: Some(step_idx),
                        source: SimulationError::InvalidExogenousState {
                            detail: "completed epochs exceeded preflight capacity bound",
                        },
                    });
                }
                completed_epochs.push((retarget.realized_epoch_seconds, retarget.new_difficulty));
            }
            max_btc_res = max_btc_res.max(report.conservation.max_btc_residual());
            max_otc_res = max_otc_res.max(report.conservation.otc_buffer_residual);
            max_usd_res = max_usd_res.max(report.conservation.max_usd_residual());
            Ok(())
        };

        if slot.ai_market_open {
            let observed_y = slot.observed_ai_log_return.ok_or(PathFailure {
                path_index,
                step_index: Some(day_start_step),
                source: SimulationError::InvalidExogenousState {
                    detail: "open equity session missing observed_ai_log_return",
                },
            })?;
            let window_opening_ai_factor = state.stage0.ai_equity_factor;
            let (shocks, _posterior) = sample_conditioned_window_substeps(
                &scenario.exogenous_factors,
                &scenario.simulation.master_seed,
                path_index,
                day_start_step,
                steps_per_day,
                step_hours,
                observed_y,
                ConditionedWindowSamplingPolicy {
                    max_substeps_in_window: policy.max_substeps_per_day,
                    max_step_rng_words: scenario.simulation.max_step_rng_words,
                },
            )
            .map_err(|source| {
                let exact_step = match &source {
                    SimulationError::StepRngWordBudgetExceeded { step_index, .. } => *step_index,
                    // Posterior truncation is evaluated at the window start.
                    _ => day_start_step,
                };
                PathFailure {
                    path_index,
                    step_index: Some(exact_step),
                    source,
                }
            })?;
            for (h, shock) in shocks.iter().enumerate().take(k_usize) {
                let step_index = day_start_step + (h as u64);
                let report = advance_coupled_precomputed_stage0_step_with_window_open(
                    scenario,
                    &mut state,
                    path_index,
                    step_index,
                    shock,
                    Some(window_opening_ai_factor),
                    &policy.conservation_policy,
                )
                .map_err(|source| PathFailure {
                    path_index,
                    step_index: Some(step_index),
                    source,
                })?;
                accumulate_report(&report, step_index)?;
            }
        } else {
            for h in 0..k_usize {
                let step_index = day_start_step + (h as u64);
                let report = advance_coupled_closed_equity_step(
                    scenario,
                    &mut state,
                    path_index,
                    step_index,
                    &policy.conservation_policy,
                )
                .map_err(|source| PathFailure {
                    path_index,
                    step_index: Some(step_index),
                    source,
                })?;
                accumulate_report(&report, step_index)?;
            }
        }

        let closing_spot = state.engine5.spot_btc_price_usd;
        let cohort_base = day_idx * cohort_count;
        for i in 0..cohort_count {
            let active = state.engine2_settlement.cohorts[i].active_hashrate_ehs;
            day_cohort_active_scratch[i] = active;
            cohort_active_ehs.push(active);
            cohort_equity_index.push(state.engine2_stage3.cohorts[i].equity_index);
            cohort_insolvent.push(state.engine2_settlement.cohorts[i].permanently_insolvent);
        }
        let day_equity = &cohort_equity_index[cohort_base..cohort_base + cohort_count];

        let spread_opt = if slot.ai_market_open {
            // Engine 2 admits only positive finite closes. The previous open starts at
            // one and only advances to such closes; safe_log_ratio handles extreme ratios.
            let group_mean = |indices: &[usize]| {
                let mut sum = 0.0_f64;
                for &idx in indices {
                    sum += safe_log_ratio(day_equity[idx], prev_open_equity[idx]);
                }
                sum / (indices.len() as f64)
            };
            let spread = group_mean(ai_pivot) - group_mean(pure_play);
            prev_open_equity.copy_from_slice(day_equity);
            Some(normalize_zero(spread))
        } else {
            None
        };

        for (j, t) in state.engine5.corporate_treasuries.iter().enumerate() {
            corp_btc_sold.push(daily_corp_btc_sold[j]);
            let (gross_mnav, net_ltv, secured_ltv) = compute_corporate_day_ratios(
                t.btc_holdings,
                t.convertible_debt_usd,
                t.secured_debt_usd,
                t.corporate_cash_usd,
                t.corporate_equity_usd,
                closing_spot,
                path_index,
                day_start_step,
                k_u64,
            )?;
            corp_gross_mnav.push(gross_mnav);
            corp_net_ltv.push(net_ltv);
            corp_secured_ltv.push(secured_ltv);

            corp_wiped_out.push(t.corporate_equity_usd == 0.0);
        }

        let closing_active_total = state.engine2_settlement.total_active_hashrate_ehs();
        let (nak_51, no_maj, hhi_lb, hhi_ub_disj, hhi_ub, max_share) =
            evaluate_day_closing_concentration(
                scenario,
                closing_active_total,
                &day_cohort_active_scratch,
                state.engine3_routing.pool_shares.as_deref(),
                path_index,
                day_start_step,
                k_u64,
            )?;

        spot_btc_close_usd.push(closing_spot);
        active_hashrate_ehs.push(closing_active_total);
        difficulty_close.push(state.engine1.difficulty);
        blocks_mined.push(daily_blocks_mined);
        total_fee_btc.push(daily_total_fee_btc);
        inscription_fee_btc.push(daily_inscription_fee_btc);
        clearing_fee_sat_per_vb.push(state.engine4.clearing_fee_sat_per_vb);
        ai_equity_factor.push(state.stage0.ai_equity_factor);
        open_session_equity_spread.push(spread_opt);
        etf_redemption_btc.push(daily_etf_redemption_btc);
        etf_aum_btc.push(state.engine5.etf_aum_btc);
        futures_basis_annual_pct.push(state.engine5.futures_basis_annual_pct);
        basis_unwind_btc.push(daily_basis_unwind_btc);
        nakamoto_coefficient_51.push(nak_51);
        no_entity_majority.push(no_maj);
        hhi_entity_lb.push(hhi_lb);
        hhi_entity_ub_disjoint.push(hhi_ub_disj);
        hhi_entity_ub.push(hhi_ub);
        max_named_entity_share.push(max_share);
        window_signaling_share.push(state.engine3_signaling.window_signaling_share());
        soft_fork_active.push(state.engine3_signaling.soft_fork_active);
    }

    Ok(PathHindcastData {
        spot_btc_close_usd,
        active_hashrate_ehs,
        difficulty_close,
        blocks_mined,
        total_fee_btc,
        inscription_fee_btc,
        clearing_fee_sat_per_vb,
        ai_equity_factor,
        open_session_equity_spread,
        etf_redemption_btc,
        etf_aum_btc,
        futures_basis_annual_pct,
        basis_unwind_btc,
        nakamoto_coefficient_51,
        no_entity_majority,
        hhi_entity_lb,
        hhi_entity_ub_disjoint,
        hhi_entity_ub,
        max_named_entity_share,
        window_signaling_share,
        soft_fork_active,
        cohort_active_ehs,
        cohort_equity_index,
        cohort_insolvent,
        corp_btc_sold,
        corp_gross_mnav,
        corp_net_ltv,
        corp_secured_ltv,
        corp_wiped_out,
        completed_epochs,
        max_btc_conservation_residual: max_btc_res,
        max_otc_conservation_residual: max_otc_res,
        max_usd_conservation_residual: max_usd_res,
    })
}

fn summarize_optional(
    samples: &[f64],
    context: &str,
) -> Result<Option<EnsembleSummary>, HindcastError> {
    if samples.is_empty() {
        Ok(None)
    } else {
        EnsembleSummary::from_samples(samples, context).map(Some)
    }
}

fn path_fraction(count: usize, paths: usize) -> f64 {
    count as f64 / paths as f64
}

fn run_hindcast_paths_parallel<T: Send, F: Fn(usize) -> T + Sync>(
    paths_usize: usize,
    rayon_threads: usize,
    f: F,
) -> Result<Vec<Option<T>>, HindcastError> {
    let mut slots = try_reserve_vec(paths_usize, "worker result slots")?;
    slots.resize_with(paths_usize, || None);
    let mut execute = || {
        slots.par_iter_mut().enumerate().for_each(|(m, slot)| {
            *slot = Some(f(m));
        });
    };
    if rayon_threads == 0 {
        execute();
    } else {
        let pool = rayon::ThreadPoolBuilder::new()
            .num_threads(rayon_threads)
            .build()
            .map_err(|err| HindcastError::ThreadPoolBuild {
                detail: err.to_string(),
            })?;
        pool.install(execute);
    }
    Ok(slots)
}

fn execute_conditioned_hindcast_core(
    scenario: &ScenarioConfig,
    schedule: &[DailyAiConditioningSlot],
    policy: &HindcastExecutionPolicy,
) -> Result<CoreHindcastOutput, HindcastError> {
    validate_conditioning_schedule(schedule)?;
    validate_policy_scalars(scenario, policy)?;
    let steps_per_day =
        validate_step_grid_alignment(scenario, schedule.len(), policy.max_substeps_per_day)?;
    preflight_window_prior_jump_tail(scenario, schedule)?;

    let paths = policy
        .override_paths
        .unwrap_or(scenario.simulation.monte_carlo_paths);
    if paths == 0 {
        return Err(HindcastError::ZeroPathsRequested);
    }
    let total_steps = scenario.simulation.total_steps;
    let requested_evals = u64::from(paths).checked_mul(total_steps);
    let max_evals = scenario.simulation.max_mc_step_evaluations;
    match requested_evals {
        Some(evals) if evals <= max_evals => {}
        Some(evals) => {
            return Err(HindcastError::McStepBudgetExceeded {
                requested_step_evaluations: evals,
                max_mc_step_evaluations: max_evals,
            });
        }
        None => {
            return Err(HindcastError::McStepBudgetExceeded {
                requested_step_evaluations: u64::MAX,
                max_mc_step_evaluations: max_evals,
            });
        }
    }

    let paths_usize = paths as usize;
    let days_count = schedule.len();
    let retained_records = paths_usize.checked_mul(days_count).ok_or_else(|| {
        HindcastError::WorkMemoryBudgetExceeded {
            detail: format!("paths * schedule_days overflows usize ({paths_usize} * {days_count})"),
        }
    })?;
    if retained_records > policy.max_retained_path_day_records {
        return Err(HindcastError::WorkMemoryBudgetExceeded {
            detail: format!(
                "retained path-day records ({retained_records}) exceed max_retained_path_day_records ({})",
                policy.max_retained_path_day_records
            ),
        });
    }
    preflight_workspace_bytes(scenario, days_count, steps_per_day, paths_usize, policy)?;
    let resolved_windows = resolve_corporate_sale_windows(scenario, schedule, policy)?;
    let price_grid = PriceBinGrid::from_policy(policy.price_bin_grid_policy)
        .map_err(HindcastError::PriceBinGrid)?;

    let slots = run_hindcast_paths_parallel(paths_usize, policy.rayon_threads, |m| {
        run_single_hindcast_path(scenario, schedule, steps_per_day, policy, m as u64)
    })?;

    let mut path_data = try_reserve_vec(paths_usize, "collected path data")?;
    let mut max_btc_res = 0.0_f64;
    let mut max_otc_res = 0.0_f64;
    let mut max_usd_res = 0.0_f64;
    for (m, slot) in slots.into_iter().enumerate() {
        let outcome = slot.ok_or_else(|| HindcastError::InvalidExecutionPolicy {
            detail: format!("missing worker result slot for path {m}"),
        })?;
        match outcome {
            Ok(data) => {
                max_btc_res = max_btc_res.max(data.max_btc_conservation_residual);
                max_otc_res = max_otc_res.max(data.max_otc_conservation_residual);
                max_usd_res = max_usd_res.max(data.max_usd_conservation_residual);
                path_data.push(data);
            }
            Err(failure) => {
                return Err(HindcastError::PathSimulation {
                    path_index: failure.path_index,
                    step_index: failure.step_index,
                    source: failure.source,
                });
            }
        }
    }

    let cohort_count = scenario.engine2_miners.cohorts.len();
    let treasury_count = scenario
        .engine5_liquidity_cascade
        .corporate_treasuries
        .len();

    // Daily ensemble summaries (Rows 1, 2, 4, 5, 6, 7, 8-daily, 11).
    let mut daily_summaries = try_reserve_vec(days_count, "daily summaries")?;
    let mut buf = try_reserve_vec(paths_usize, "daily summary buffer")?;
    let mut opt_buf = try_reserve_vec(paths_usize, "daily optional summary buffer")?;
    for (d, slot) in schedule.iter().enumerate() {
        let date = &slot.date_utc;

        buf.clear();
        for p in &path_data {
            buf.push(p.spot_btc_close_usd[d]);
        }
        let spot_btc_close_usd = EnsembleSummary::from_samples(&buf, &format!("{date}:spot_btc"))?;

        buf.clear();
        for p in &path_data {
            buf.push(p.active_hashrate_ehs[d]);
        }
        let active_hashrate_ehs =
            EnsembleSummary::from_samples(&buf, &format!("{date}:active_hashrate_ehs"))?;

        buf.clear();
        for p in &path_data {
            buf.push(p.difficulty_close[d]);
        }
        let difficulty_close =
            EnsembleSummary::from_samples(&buf, &format!("{date}:difficulty_close"))?;

        buf.clear();
        for p in &path_data {
            buf.push(p.blocks_mined[d] as f64);
        }
        let blocks_mined = EnsembleSummary::from_samples(&buf, &format!("{date}:blocks_mined"))?;

        buf.clear();
        for p in &path_data {
            buf.push(p.total_fee_btc[d]);
        }
        let total_fee_btc = EnsembleSummary::from_samples(&buf, &format!("{date}:total_fee_btc"))?;

        buf.clear();
        for p in &path_data {
            buf.push(p.inscription_fee_btc[d]);
        }
        let inscription_fee_btc =
            EnsembleSummary::from_samples(&buf, &format!("{date}:inscription_fee_btc"))?;

        opt_buf.clear();
        for p in &path_data {
            if p.total_fee_btc[d] > 0.0 {
                opt_buf.push(p.inscription_fee_btc[d] / p.total_fee_btc[d]);
            }
        }
        let inscription_fee_share =
            summarize_optional(&opt_buf, &format!("{date}:inscription_fee_share"))?;

        buf.clear();
        for p in &path_data {
            buf.push(p.clearing_fee_sat_per_vb[d]);
        }
        let clearing_fee_sat_per_vb =
            EnsembleSummary::from_samples(&buf, &format!("{date}:clearing_fee_sat_per_vb"))?;

        buf.clear();
        for p in &path_data {
            buf.push(p.ai_equity_factor[d]);
        }
        let ai_equity_factor =
            EnsembleSummary::from_samples(&buf, &format!("{date}:ai_equity_factor"))?;

        let open_session_equity_spread_log_return = if slot.ai_market_open {
            opt_buf.clear();
            for p in &path_data {
                if let Some(spread) = p.open_session_equity_spread[d] {
                    opt_buf.push(spread);
                }
            }
            summarize_optional(&opt_buf, &format!("{date}:equity_spread"))?
        } else {
            None
        };

        buf.clear();
        for p in &path_data {
            buf.push(p.etf_redemption_btc[d]);
        }
        let etf_redemption_btc =
            EnsembleSummary::from_samples(&buf, &format!("{date}:etf_redemption_btc"))?;

        buf.clear();
        for p in &path_data {
            buf.push(p.etf_aum_btc[d]);
        }
        let etf_aum_btc = EnsembleSummary::from_samples(&buf, &format!("{date}:etf_aum_btc"))?;

        buf.clear();
        for p in &path_data {
            buf.push(p.futures_basis_annual_pct[d]);
        }
        let futures_basis_annual_pct =
            EnsembleSummary::from_samples(&buf, &format!("{date}:futures_basis_annual_pct"))?;

        buf.clear();
        for p in &path_data {
            buf.push(p.basis_unwind_btc[d]);
        }
        let basis_unwind_btc =
            EnsembleSummary::from_samples(&buf, &format!("{date}:basis_unwind_btc"))?;

        let cohort_base = d * cohort_count;
        let mut cohorts = try_reserve_vec(cohort_count, "daily cohort summaries")?;
        for (i, cfg) in scenario.engine2_miners.cohorts.iter().enumerate() {
            let flat_idx = cohort_base + i;
            buf.clear();
            for p in &path_data {
                buf.push(p.cohort_active_ehs[flat_idx]);
            }
            let active_s = EnsembleSummary::from_samples(
                &buf,
                &format!("{date}:cohort[{}]:active_ehs", cfg.cohort_id),
            )?;

            buf.clear();
            for p in &path_data {
                buf.push(p.cohort_equity_index[flat_idx]);
            }
            let equity_s = EnsembleSummary::from_samples(
                &buf,
                &format!("{date}:cohort[{}]:equity_index", cfg.cohort_id),
            )?;

            let insolv_count = path_data
                .iter()
                .filter(|p| p.cohort_insolvent[flat_idx])
                .count();
            cohorts.push(DailyCohortHindcastSummary {
                cohort_id: cfg.cohort_id.clone(),
                active_hashrate_ehs: active_s,
                equity_index: equity_s,
                permanently_insolvent_fraction: path_fraction(insolv_count, paths_usize),
            });
        }

        let corp_base = d * treasury_count;
        let mut corporate_treasuries =
            try_reserve_vec(treasury_count, "daily corporate summaries")?;
        for (j, cfg) in scenario
            .engine5_liquidity_cascade
            .corporate_treasuries
            .iter()
            .enumerate()
        {
            let flat_idx = corp_base + j;
            buf.clear();
            for p in &path_data {
                buf.push(p.corp_btc_sold[flat_idx]);
            }
            let sold_s = EnsembleSummary::from_samples(
                &buf,
                &format!("{date}:corp[{}]:btc_sold", cfg.entity_id),
            )?;

            buf.clear();
            for p in &path_data {
                buf.push(p.corp_gross_mnav[flat_idx]);
            }
            let mnav_s = EnsembleSummary::from_samples(
                &buf,
                &format!("{date}:corp[{}]:gross_mnav", cfg.entity_id),
            )?;

            buf.clear();
            for p in &path_data {
                buf.push(p.corp_net_ltv[flat_idx]);
            }
            let net_ltv_s = EnsembleSummary::from_samples(
                &buf,
                &format!("{date}:corp[{}]:net_ltv", cfg.entity_id),
            )?;

            buf.clear();
            for p in &path_data {
                buf.push(p.corp_secured_ltv[flat_idx]);
            }
            let sec_ltv_s = EnsembleSummary::from_samples(
                &buf,
                &format!("{date}:corp[{}]:secured_ltv", cfg.entity_id),
            )?;

            let wiped_count = path_data
                .iter()
                .filter(|p| p.corp_wiped_out[flat_idx])
                .count();
            corporate_treasuries.push(DailyCorporateTreasuryHindcastSummary {
                entity_id: cfg.entity_id.clone(),
                btc_sold: sold_s,
                gross_mnav: mnav_s,
                net_ltv: net_ltv_s,
                secured_ltv: sec_ltv_s,
                wiped_out_fraction: path_fraction(wiped_count, paths_usize),
            });
        }

        opt_buf.clear();
        for p in &path_data {
            if let Some(n) = p.nakamoto_coefficient_51[d] {
                opt_buf.push(f64::from(n));
            }
        }
        let nakamoto_coefficient_51 =
            summarize_optional(&opt_buf, &format!("{date}:nakamoto_coefficient_51"))?;
        let no_maj_count = path_data.iter().filter(|p| p.no_entity_majority[d]).count();

        opt_buf.clear();
        for p in &path_data {
            if let Some(v) = p.hhi_entity_lb[d] {
                opt_buf.push(v);
            }
        }
        let hhi_entity_lb = summarize_optional(&opt_buf, &format!("{date}:hhi_entity_lb"))?;

        opt_buf.clear();
        for p in &path_data {
            if let Some(v) = p.hhi_entity_ub_disjoint[d] {
                opt_buf.push(v);
            }
        }
        let hhi_entity_ub_disjoint =
            summarize_optional(&opt_buf, &format!("{date}:hhi_entity_ub_disjoint"))?;

        opt_buf.clear();
        for p in &path_data {
            if let Some(v) = p.hhi_entity_ub[d] {
                opt_buf.push(v);
            }
        }
        let hhi_entity_ub = summarize_optional(&opt_buf, &format!("{date}:hhi_entity_ub"))?;

        opt_buf.clear();
        for p in &path_data {
            if let Some(v) = p.max_named_entity_share[d] {
                opt_buf.push(v);
            }
        }
        let max_named_entity_share =
            summarize_optional(&opt_buf, &format!("{date}:max_named_entity_share"))?;

        buf.clear();
        for p in &path_data {
            buf.push(p.window_signaling_share[d]);
        }
        let window_signaling_share =
            EnsembleSummary::from_samples(&buf, &format!("{date}:window_signaling_share"))?;
        let sf_count = path_data.iter().filter(|p| p.soft_fork_active[d]).count();

        daily_summaries.push(DailyHindcastSummary {
            date_utc: date.clone(),
            ai_market_open: slot.ai_market_open,
            spot_btc_close_usd,
            active_hashrate_ehs,
            difficulty_close,
            blocks_mined,
            total_fee_btc,
            inscription_fee_btc,
            inscription_fee_share,
            clearing_fee_sat_per_vb,
            ai_equity_factor,
            open_session_equity_spread_log_return,
            etf_redemption_btc,
            etf_aum_btc,
            futures_basis_annual_pct,
            basis_unwind_btc,
            cohorts,
            corporate_treasuries,
            governance: DailyGovernanceHindcastSummary {
                nakamoto_coefficient_51,
                no_entity_majority_fraction: path_fraction(no_maj_count, paths_usize),
                hhi_entity_lb,
                hhi_entity_ub_disjoint,
                hhi_entity_ub,
                max_named_entity_share,
                window_signaling_share,
                soft_fork_active_fraction: path_fraction(sf_count, paths_usize),
            },
        });
    }

    // Completed post-cutoff retarget epochs (Row 3).
    let max_epochs = path_data
        .iter()
        .map(|p| p.completed_epochs.len())
        .max()
        .unwrap_or(0);
    let mut completed_epochs = try_reserve_vec(max_epochs, "epoch summaries")?;
    let mut diff_buf = try_reserve_vec(paths_usize, "epoch difficulty buffer")?;
    for k in 0..max_epochs {
        buf.clear();
        diff_buf.clear();
        for p in &path_data {
            if let Some(&(dur_s, new_diff)) = p.completed_epochs.get(k) {
                buf.push(dur_s);
                diff_buf.push(new_diff);
            }
        }
        let ordinal = (k as u64) + 1;
        completed_epochs.push(EpochHindcastSummary {
            epoch_ordinal: ordinal,
            completion_fraction: path_fraction(buf.len(), paths_usize),
            realized_epoch_seconds: EnsembleSummary::from_samples(
                &buf,
                &format!("epoch[{ordinal}]:realized_epoch_seconds"),
            )?,
            new_difficulty: EnsembleSummary::from_samples(
                &diff_buf,
                &format!("epoch[{ordinal}]:new_difficulty"),
            )?,
        });
    }
    drop(diff_buf);

    // True pathwise corporate BTC sale window sums (Row 8).
    let mut corporate_sale_windows =
        try_reserve_vec(resolved_windows.len(), "corporate sale window summaries")?;
    for rw in &resolved_windows {
        buf.clear();
        for p in &path_data {
            let mut sum = 0.0_f64;
            for d in rw.start_day_idx..=rw.end_day_idx {
                sum += p.corp_btc_sold[d * treasury_count + rw.treasury_index];
            }
            buf.push(sum);
        }
        corporate_sale_windows.push(WindowCorporateSaleSummary {
            entity_id: rw.spec.entity_id.clone(),
            start_date_utc: rw.spec.start_date_utc.clone(),
            end_date_utc: rw.spec.end_date_utc.clone(),
            btc_sold: EnsembleSummary::from_samples(
                &buf,
                &format!(
                    "sale_window[{}:{}:{}]",
                    rw.spec.entity_id, rw.spec.start_date_utc, rw.spec.end_date_utc
                ),
            )?,
        });
    }

    // Pooled price-binned difficulty ratio (Row 9), dropping buffer before Row 10 allocations.
    let initial_difficulty = scenario.engine1_daa.initial_difficulty;
    let binned_difficulty_ratio = {
        let mut diff_ratio_samples = try_reserve_vec(retained_records, "difficulty ratio pool")?;
        for p in &path_data {
            for d in 0..days_count {
                diff_ratio_samples.push(PriceOutcomeSample {
                    btc_price_usd: p.spot_btc_close_usd[d],
                    outcome: p.difficulty_close[d] / initial_difficulty,
                });
            }
        }
        bin_conditional_means(&price_grid, &diff_ratio_samples)
            .map_err(HindcastError::PriceBinGrid)?
    };

    // Pooled per-cohort price-binned capitulation curves (Row 10).
    let mut binned_cohort_capitulation =
        try_reserve_vec(cohort_count, "cohort capitulation curves")?;
    let mut insolv_samples = try_reserve_vec(retained_records, "insolvency pool")?;
    let mut inactive_samples = try_reserve_vec(retained_records, "inactive fraction pool")?;
    for (i, cfg) in scenario.engine2_miners.cohorts.iter().enumerate() {
        insolv_samples.clear();
        inactive_samples.clear();
        let installed = cfg.installed_hashrate_ehs;
        for p in &path_data {
            for d in 0..days_count {
                let flat_idx = d * cohort_count + i;
                let btc_price_usd = p.spot_btc_close_usd[d];
                insolv_samples.push(PriceOutcomeSample {
                    btc_price_usd,
                    outcome: if p.cohort_insolvent[flat_idx] {
                        1.0
                    } else {
                        0.0
                    },
                });
                // Engine 2 validates positive installed capacity before any path runs.
                let inactive_frac =
                    (1.0 - p.cohort_active_ehs[flat_idx] / installed).clamp(0.0, 1.0);
                inactive_samples.push(PriceOutcomeSample {
                    btc_price_usd,
                    outcome: inactive_frac,
                });
            }
        }
        binned_cohort_capitulation.push(CohortBinnedCapitulationCurves {
            cohort_id: cfg.cohort_id.clone(),
            permanent_insolvency_curve: bin_conditional_means(&price_grid, &insolv_samples)
                .map_err(HindcastError::PriceBinGrid)?,
            inactive_hashrate_fraction_curve: bin_conditional_means(&price_grid, &inactive_samples)
                .map_err(HindcastError::PriceBinGrid)?,
        });
    }
    drop(insolv_samples);
    drop(inactive_samples);

    // Contiguous complete exit-cascade windows (Row 12).
    let window_days = policy.exit_cascade_window_days;
    let complete_windows = days_count / window_days;
    let exit_cascade_trailing_remainder_days = days_count % window_days;
    let mut exit_cascade_months = try_reserve_vec(complete_windows, "exit cascade windows")?;
    let mut etf_buf = try_reserve_vec(paths_usize, "exit cascade ETF buffer")?;
    let mut basis_buf = try_reserve_vec(paths_usize, "exit cascade basis buffer")?;
    let mut comb_buf = try_reserve_vec(paths_usize, "exit cascade combined buffer")?;
    for month_index in 0..complete_windows {
        let start_day = month_index * window_days;
        let end_day_excl = start_day + window_days;
        etf_buf.clear();
        basis_buf.clear();
        comb_buf.clear();
        for p in &path_data {
            let mut etf_sum = 0.0_f64;
            let mut basis_sum = 0.0_f64;
            for d in start_day..end_day_excl {
                etf_sum += p.etf_redemption_btc[d];
                basis_sum += p.basis_unwind_btc[d];
            }
            etf_buf.push(etf_sum);
            basis_buf.push(basis_sum);
            comb_buf.push(etf_sum + basis_sum);
        }
        exit_cascade_months.push(HindcastExitCascadeMonthSummary {
            month_index,
            start_date_utc: schedule[start_day].date_utc.clone(),
            end_date_utc: schedule[end_day_excl - 1].date_utc.clone(),
            etf_redemption_btc: EnsembleSummary::from_samples(
                &etf_buf,
                &format!("exit_cascade[{month_index}]:etf_redemption_btc"),
            )?,
            basis_unwind_btc: EnsembleSummary::from_samples(
                &basis_buf,
                &format!("exit_cascade[{month_index}]:basis_unwind_btc"),
            )?,
            combined_exit_btc: EnsembleSummary::from_samples(
                &comb_buf,
                &format!("exit_cascade[{month_index}]:combined_exit_btc"),
            )?,
        });
    }

    Ok(CoreHindcastOutput {
        paths_executed: paths,
        steps_per_day,
        total_steps_per_path: total_steps,
        daily: daily_summaries,
        completed_epochs,
        corporate_sale_windows,
        binned_difficulty_ratio,
        binned_cohort_capitulation,
        exit_cascade_months,
        exit_cascade_trailing_remainder_days,
        max_btc_conservation_residual: max_btc_res,
        max_otc_conservation_residual: max_otc_res,
        max_usd_conservation_residual: max_usd_res,
    })
}

fn encode_lower_hex_32(bytes: &[u8; 32]) -> String {
    const HEX: &[u8; 16] = b"0123456789abcdef";
    let mut out = String::with_capacity(64);
    for &b in bytes {
        out.push(char::from(HEX[usize::from(b >> 4)]));
        out.push(char::from(HEX[usize::from(b & 0x0f)]));
    }
    out
}

pub(crate) fn verify_scenario_replay_metadata(
    scenario: &ScenarioConfig,
) -> Result<String, HindcastError> {
    let actual_seed_hex = encode_lower_hex_32(&scenario.simulation.master_seed);
    if scenario.simulation.seed_hex != actual_seed_hex {
        return Err(HindcastError::InconsistentScenarioMetadata {
            detail: format!(
                "simulation.seed_hex `{}` does not match simulation.master_seed (`{actual_seed_hex}`)",
                scenario.simulation.seed_hex
            ),
        });
    }
    if scenario.simulation.dataset_manifest_path.trim().is_empty() {
        return Err(HindcastError::InconsistentScenarioMetadata {
            detail: String::from("simulation.dataset_manifest_path cannot be empty"),
        });
    }
    if !is_lower_sha256_hex(&scenario.simulation.dataset_manifest_sha256) {
        return Err(HindcastError::InconsistentScenarioMetadata {
            detail: String::from(
                "simulation.dataset_manifest_sha256 must be 64 lowercase hexadecimal characters",
            ),
        });
    }
    Ok(actual_seed_hex)
}

fn compute_synthetic_schedule_sha256(slots: &[DailyAiConditioningSlot]) -> String {
    let mut preimage = Vec::new();
    preimage.extend_from_slice(SYNTHETIC_SCHEDULE_DIGEST_DOMAIN);
    preimage.extend_from_slice(&(slots.len() as u64).to_le_bytes());
    for slot in slots {
        preimage.extend_from_slice(slot.date_utc.as_bytes());
        preimage.push(0);
        preimage.push(u8::from(slot.ai_market_open));
        match slot.observed_ai_log_return {
            None => preimage.push(0),
            Some(y) => {
                preimage.push(1);
                preimage.extend_from_slice(&y.to_bits().to_le_bytes());
            }
        }
    }
    sha256_hex(&preimage)
}

pub(crate) fn verify_declared_experiment_boundary(
    verified: &VerifiedScenario,
    schedule: &VerifiedConditioningSchedule,
    boundary: &Regime2ExperimentBoundary,
    policy_max_cutoff_utc: &str,
) -> Result<(), HindcastError> {
    if !is_lower_sha256_hex(&boundary.expected_calibration_manifest_sha256) {
        return Err(HindcastError::InvalidExecutionPolicy {
            detail: String::from(
                "expected_calibration_manifest_sha256 must be 64 lowercase hexadecimal characters",
            ),
        });
    }
    if !is_lower_sha256_hex(&boundary.expected_evaluation_manifest_sha256) {
        return Err(HindcastError::InvalidExecutionPolicy {
            detail: String::from(
                "expected_evaluation_manifest_sha256 must be 64 lowercase hexadecimal characters",
            ),
        });
    }
    if boundary.expected_calibration_manifest_sha256 == boundary.expected_evaluation_manifest_sha256
    {
        return Err(HindcastError::InvalidExecutionPolicy {
            detail: String::from(
                "expected_calibration_manifest_sha256 and expected_evaluation_manifest_sha256 must differ",
            ),
        });
    }
    let Some(origin_day) = parse_eod_utc_cutoff_day(&boundary.expected_origin_cutoff_utc) else {
        return Err(HindcastError::InvalidExecutionPolicy {
            detail: format!(
                "expected_origin_cutoff_utc `{}` must end with T23:59:59Z on a valid UTC date",
                boundary.expected_origin_cutoff_utc
            ),
        });
    };
    let derived_start = format_utc_civil_day(origin_day + 1);
    if boundary.expected_start_date_utc != derived_start {
        return Err(HindcastError::InvalidExecutionPolicy {
            detail: format!(
                "expected_start_date_utc `{}` must equal origin_day + 1 (`{derived_start}`)",
                boundary.expected_start_date_utc
            ),
        });
    }
    if boundary.expected_origin_cutoff_utc != policy_max_cutoff_utc {
        return Err(HindcastError::ExperimentBoundaryMismatch {
            detail: format!(
                "policy.max_calibration_cutoff_utc `{policy_max_cutoff_utc}` differs from expected_origin_cutoff_utc `{}`",
                boundary.expected_origin_cutoff_utc
            ),
        });
    }
    if verified.dataset_manifest.manifest_sha256 != boundary.expected_calibration_manifest_sha256 {
        return Err(HindcastError::ExperimentBoundaryMismatch {
            detail: format!(
                "calibration manifest SHA-256 `{}` differs from expected `{}`",
                verified.dataset_manifest.manifest_sha256,
                boundary.expected_calibration_manifest_sha256
            ),
        });
    }
    if verified.dataset_manifest.cutoff_utc != boundary.expected_origin_cutoff_utc {
        return Err(HindcastError::ExperimentBoundaryMismatch {
            detail: format!(
                "calibration manifest cutoff `{}` differs from expected `{}`",
                verified.dataset_manifest.cutoff_utc, boundary.expected_origin_cutoff_utc
            ),
        });
    }
    if schedule.evaluation_manifest_sha256() != boundary.expected_evaluation_manifest_sha256 {
        return Err(HindcastError::ExperimentBoundaryMismatch {
            detail: format!(
                "evaluation manifest SHA-256 `{}` differs from expected `{}`",
                schedule.evaluation_manifest_sha256(),
                boundary.expected_evaluation_manifest_sha256
            ),
        });
    }
    if schedule.start_date_utc() != boundary.expected_start_date_utc
        || schedule.end_date_utc() != boundary.expected_end_date_utc
    {
        return Err(HindcastError::ExperimentBoundaryMismatch {
            detail: format!(
                "schedule window [{}..={}] differs from expected [{}..={}]",
                schedule.start_date_utc(),
                schedule.end_date_utc(),
                boundary.expected_start_date_utc,
                boundary.expected_end_date_utc
            ),
        });
    }
    Ok(())
}

/// Executes the deterministic parallel `M3` Regime 2 empirical conditioned structural hindcast
/// ensemble and returns the complete [`Regime2HindcastReport`] with replay provenance
/// (`CONCEPT.md` §§4.1–4.2, `PSM-REQ-002`, `PSM-REQ-008`).
///
/// # Guarantees
///
/// - Rejects any post-load in-memory mutation of `verified` (`config`, `master_seed`,
///   `config_sha256`, `schema_sha256`, or `dataset_manifest`) via loader-seal verification before
///   any simulation work.
/// - Enforces [`verify_ex_ante_calibration_scenario`] **before** schedule/grid checks, rejecting
///   non-empirical, incomplete, or post-cutoff scenarios.
/// - Verifies `verified.dataset_manifest.manifest_sha256 == verified.config.simulation.dataset_manifest_sha256`,
///   `verified.dataset_manifest.cutoff_utc == schedule.origin_cutoff_utc()`,
///   `verified.dataset_manifest.manifest_sha256 != schedule.evaluation_manifest_sha256()`, and, when
///   `policy.expected_experiment_boundary` is `Some`, exact cryptographic and calendar conformance
///   against the declared experiment boundary (preventing shifted matching vintages from passing).
/// - Enforces exact uniform daily step-grid parity (`total_steps % schedule_days == 0`,
///   `horizon_days == schedule_days as f64`, `dt == 24.0 / K`, `dt * K == 24.0`, `final_dt == dt`),
///   24-hour window unconditional Poisson prior tail preflight, and explicit
///   `max_substeps_per_day`, `max_retained_path_day_records`, and `max_workspace_bytes` ceilings
///   before constructing the price-bin grid or allocating worker slots.
/// - Runs all trajectories into indexed Rayon slots and reduces every summary on the calling
///   thread in strictly ascending path order `0..paths`, guaranteeing bit-identical results across
///   Rayon thread counts (apart from `rayon_threads_configured`).
/// - Populates [`RunProvenance`], `effective_config_sha256`, `effective_policy_sha256`,
///   `override_paths_configured`, and [`HindcastConditioningProvenance`].
///
/// # Caller requirements
///
/// - `verified` must be an unmodified [`VerifiedScenario`] returned by `load_verified_scenario_file`
///   against an empirical pre-cutoff calibration manifest matching `schedule.origin_cutoff_utc()`.
/// - `schedule` must come from [`load_verified_regime2_conditioning_schedule`] against a strictly
///   later empirical evaluation manifest.
/// - `policy` must specify explicit non-zero work/memory/workspace-byte bounds, conservation
///   tolerances, disjoint miner cohort groups, price-bin grid policy, and exit-cascade window width
///   (plus `Some(expected_experiment_boundary)` when certifying a fixed experiment vintage).
///
/// # Errors
///
/// Returns [`HindcastError`] on post-load `VerifiedScenario` tampering, ex-ante cutoff failure,
/// calibration manifest digest mismatch, experiment boundary mismatch, origin/evaluation vintage
/// binding failure, invalid policy/window/schedule/cadence, exact grid mismatch, 24-hour window
/// prior jump tail breach, zero paths, MC step-budget exceedance, work/memory/workspace-byte budget
/// exceedance or reservation failure, Rayon pool build failure, lowest-index trajectory simulation
/// failure, or non-finite ensemble summary values.
///
/// # Cancellation and commit point
///
/// All dispatched Rayon worker tasks run to completion before the calling thread inspects slots in
/// ascending path order `0..paths`. If any path fails, the lowest-index failing path's
/// [`HindcastError::PathSimulation`] is returned and no partial report escapes. Performs no
/// filesystem writes or external I/O.
///
/// # Non-guarantees
///
/// Does not write reports to disk, run `M3` statistical loss scoring, measure OS/allocator/stack
/// resident memory or `VecDeque` ring power-of-two spare capacity outside the modeled
/// data-structure workspace estimate, or attest external CLI file provenance beyond
/// `policy.policy_sha256` format checking and `effective_policy_sha256` commitment. When
/// `policy.expected_experiment_boundary` is `None`, certifies valid paired origin/evaluation
/// vintages rather than a specific canonical calendar experiment.
///
/// # Examples
///
/// ```no_run
/// use std::path::Path;
/// use powsec_core::dataset::DatasetVerificationPolicy;
/// use powsec_core::hindcast::{
///     HindcastExecutionPolicy, execute_regime2_hindcast,
///     load_verified_regime2_conditioning_schedule,
/// };
/// use powsec_core::legacy_matching::PriceBinGridPolicy;
/// use powsec_core::orchestrator::ConservationTolerancePolicy;
/// use powsec_core::scenario::{ScenarioLoaderPolicy, load_verified_scenario_file};
///
/// # fn main() -> Result<(), Box<dyn std::error::Error>> {
/// let root = Path::new("../../..");
/// let dp = DatasetVerificationPolicy {
///     max_json_depth: 32,
///     signaling_share_abs_tol: 1.0e-6,
/// };
/// let loader = ScenarioLoaderPolicy {
///     schema_rel_path: String::from("configuration/scenario.schema.json"),
///     dataset_policy: dp.clone(),
/// };
/// let verified = load_verified_scenario_file(
///     root,
///     "configuration/ex-ante-bitcoin-20260217.json",
///     &loader,
/// )?;
/// let schedule = load_verified_regime2_conditioning_schedule(
///     root,
///     "data/empirical-m3-eval-20261206-r2-manifest.json",
///     &dp,
///     "2026-02-17T23:59:59Z",
///     "2026-12-06",
/// )?;
/// let policy = HindcastExecutionPolicy {
///     rayon_threads: 1,
///     override_paths: Some(4),
///     policy_sha256: None,
///     max_calibration_cutoff_utc: String::from("2026-02-17T23:59:59Z"),
///     expected_experiment_boundary: None,
///     max_substeps_per_day: 24,
///     max_completed_epochs_per_path: 128,
///     max_retained_path_day_records: 100_000,
///     max_workspace_bytes: 64 * 1024 * 1024,
///     conservation_policy: ConservationTolerancePolicy {
///         btc_abs_tol: 1.0e-9,
///         btc_rel_tol: 1.0e-12,
///         usd_abs_tol: 1.0e-4,
///         usd_rel_tol: 1.0e-12,
///     },
///     ai_pivot_cohort_indices: vec![1],
///     pure_play_cohort_indices: vec![0, 2, 3],
///     corporate_sale_windows: Vec::new(),
///     price_bin_grid_policy: PriceBinGridPolicy {
///         lower_bound_usd: 25_000.0,
///         bin_width_usd: 5_000.0,
///         bin_count: 16,
///     },
///     exit_cascade_window_days: 30,
/// };
/// let report = execute_regime2_hindcast(&verified, &schedule, &policy)?;
/// assert_eq!(report.daily.len(), 292);
/// # Ok(())
/// # }
/// ```
pub fn execute_regime2_hindcast(
    verified: &VerifiedScenario,
    schedule: &VerifiedConditioningSchedule,
    policy: &HindcastExecutionPolicy,
) -> Result<Regime2HindcastReport, HindcastError> {
    // 1. Enforce strict pre-cutoff ex-ante empirical calibration boundary FIRST.
    verify_ex_ante_calibration_scenario(verified, &policy.max_calibration_cutoff_utc)
        .map_err(HindcastError::ExAnteCalibration)?;

    // 2. Enforce calibration manifest SHA-256 parity against the scenario config pin.
    let config_pinned = &verified.config.simulation.dataset_manifest_sha256;
    let loaded_sha = &verified.dataset_manifest.manifest_sha256;
    if loaded_sha != config_pinned {
        return Err(HindcastError::ScenarioManifestDigestMismatch {
            config_pinned_sha256: config_pinned.clone(),
            loaded_manifest_sha256: loaded_sha.clone(),
        });
    }

    // 3. Reject any post-load in-memory mutation of VerifiedScenario fields or seed bytes.
    verified
        .verify_untampered()
        .map_err(|detail| HindcastError::TamperedVerifiedScenario { detail })?;
    verify_scenario_replay_metadata(&verified.config)?;

    // 4. Enforce exact origin-cutoff binding, distinct evaluation vintage, and optional
    //    caller-declared experiment boundary.
    if verified.dataset_manifest.cutoff_utc != schedule.origin_cutoff_utc() {
        return Err(HindcastError::InvalidConditioningSchedule {
            detail: format!(
                "calibration manifest cutoff `{}` does not match conditioning schedule origin_cutoff_utc `{}`",
                verified.dataset_manifest.cutoff_utc,
                schedule.origin_cutoff_utc()
            ),
        });
    }
    if loaded_sha == schedule.evaluation_manifest_sha256() {
        return Err(HindcastError::InvalidConditioningSchedule {
            detail: String::from(
                "evaluation manifest SHA-256 must differ from calibration manifest SHA-256",
            ),
        });
    }
    if let Some(boundary) = &policy.expected_experiment_boundary {
        verify_declared_experiment_boundary(
            verified,
            schedule,
            boundary,
            &policy.max_calibration_cutoff_utc,
        )?;
    }

    let core = execute_conditioned_hindcast_core(&verified.config, schedule.slots(), policy)?;

    let mut provenance = RunProvenance::from_verified_scenario(verified);
    if let Some(policy_sha) = &policy.policy_sha256 {
        provenance = provenance.with_policy_sha256(policy_sha.clone());
    }

    let mut report = Regime2HindcastReport {
        provenance,
        effective_config_sha256: verified.config.canonical_effective_config_sha256(),
        effective_policy_sha256: policy.effective_policy_sha256(),
        override_paths_configured: policy.override_paths,
        conditioning_provenance: schedule.provenance(),
        scenario_id: verified.config.scenario_id.clone(),
        paths_executed: core.paths_executed,
        rayon_threads_configured: policy.rayon_threads,
        time_step_hours: verified.config.simulation.time_step_hours,
        steps_per_day: core.steps_per_day,
        total_steps_per_path: core.total_steps_per_path,
        daily: core.daily,
        completed_epochs: core.completed_epochs,
        corporate_sale_windows: core.corporate_sale_windows,
        binned_difficulty_ratio: core.binned_difficulty_ratio,
        binned_cohort_capitulation: core.binned_cohort_capitulation,
        exit_cascade_months: core.exit_cascade_months,
        exit_cascade_trailing_remainder_days: core.exit_cascade_trailing_remainder_days,
        max_btc_conservation_residual: core.max_btc_conservation_residual,
        max_otc_conservation_residual: core.max_otc_conservation_residual,
        max_usd_conservation_residual: core.max_usd_conservation_residual,
        seal_sha256: String::new(),
    };
    report.seal_sha256 = compute_hindcast_report_seal(&report);
    Ok(report)
}

/// Executes the deterministic parallel conditioned hindcast core on an in-memory
/// [`ScenarioConfig`] and explicit [`DailyAiConditioningSlot`] slice for controlled synthetic
/// experiments and ablation checks, emitting complete effective replay metadata
/// ([`SyntheticHindcastProvenance`], `PSM-REQ-008`).
///
/// # Guarantees
///
/// - Verifies `scenario.simulation.seed_hex` equals the lowercase hexadecimal encoding of
///   `scenario.simulation.master_seed` and validates `dataset_manifest_path` and
///   `dataset_manifest_sha256` format before dispatching workers.
/// - Enforces all schedule contiguity, exact uniform daily step-grid parity, 24-hour Poisson
///   prior-tail preflight, MC step-evaluation budget, `max_substeps_per_day`,
///   `max_retained_path_day_records`, and `max_workspace_bytes` checks before price-bin grid or
///   worker slot allocation.
/// - Executes trajectories in indexed Rayon slots and reduces all summaries on the calling thread
///   in strictly ascending path order `0..paths`, guaranteeing thread-count bit-identity (apart
///   from `rayon_threads_configured`).
/// - Records [`SyntheticHindcastProvenance`] committing to `effective_config_sha256`,
///   `dataset_manifest_path`, `dataset_manifest_sha256`, `seed_hex`, `effective_policy_sha256`,
///   `synthetic_schedule_sha256`, `crate_version`, and `target_triple`.
///
/// # Caller requirements
///
/// - Supply a valid [`ScenarioConfig`] whose `horizon_days`, `time_step_hours`, `final_step_hours`,
///   and `total_steps` form an exact uniform partition of `schedule.len()` 24-hour UTC days.
/// - Supply a non-empty contiguous UTC daily `schedule` where open sessions carry finite
///   `Some(log_return)` and closed days carry `None`.
/// - Supply a valid [`HindcastExecutionPolicy`] with explicit non-zero work and workspace-byte
///   ceilings.
///
/// # Errors
///
/// Returns [`HindcastError`] on inconsistent `seed_hex`/`master_seed` or manifest metadata,
/// invalid schedule/cadence/policy/sale-window/grid parameters, 24-hour prior-tail truncation
/// breach, zero paths, MC step-budget or workspace-memory budget exceedance, Rayon pool build
/// failure, lowest-index path simulation failure, or non-finite summary values.
///
/// # Cancellation and commit point
///
/// All dispatched Rayon worker tasks run to completion before the calling thread inspects slots in
/// ascending path order `0..paths`. If any path fails, the lowest-index failing path's
/// [`HindcastError::PathSimulation`] is returned and no partial report escapes. Performs no
/// filesystem I/O or global state mutation.
///
/// # Non-guarantees
///
/// Does **not** verify empirical pre-cutoff calibration files or evaluation dataset manifests on
/// disk, and therefore returns [`SyntheticConditionedHindcastReport`] rather than
/// [`Regime2HindcastReport`]. `max_workspace_bytes` bounds the deterministic modeled live
/// data-structure peak rather than OS allocator metadata, `VecDeque` ring power-of-two rounding, or
/// thread stack RSS. Use [`execute_regime2_hindcast`] for empirical `M3` backtests.
///
/// # Examples
///
/// ```no_run
/// use std::path::Path;
/// use powsec_core::dataset::DatasetVerificationPolicy;
/// use powsec_core::hindcast::{
///     DailyAiConditioningSlot, HindcastExecutionPolicy, execute_synthetic_conditioned_hindcast,
/// };
/// use powsec_core::legacy_matching::PriceBinGridPolicy;
/// use powsec_core::orchestrator::ConservationTolerancePolicy;
/// use powsec_core::scenario::{ScenarioLoaderPolicy, load_verified_scenario_file};
///
/// # fn main() -> Result<(), Box<dyn std::error::Error>> {
/// let loader = ScenarioLoaderPolicy {
///     schema_rel_path: String::from("configuration/scenario.schema.json"),
///     dataset_policy: DatasetVerificationPolicy {
///         max_json_depth: 16,
///         signaling_share_abs_tol: 1.0e-6,
///     },
/// };
/// let mut cfg = load_verified_scenario_file(
///     Path::new("../../.."),
///     "configuration/baseline-bitcoin-2026.json",
///     &loader,
/// )?
/// .config;
/// cfg.simulation.horizon_days = 2.0;
/// cfg.simulation.time_step_hours = 24.0;
/// cfg.simulation.final_step_hours = 24.0;
/// cfg.simulation.total_steps = 2;
/// let schedule = [
///     DailyAiConditioningSlot {
///         date_utc: String::from("2026-02-20"),
///         ai_market_open: true,
///         observed_ai_log_return: Some(-0.01),
///     },
///     DailyAiConditioningSlot {
///         date_utc: String::from("2026-02-21"),
///         ai_market_open: false,
///         observed_ai_log_return: None,
///     },
/// ];
/// let policy = HindcastExecutionPolicy {
///     rayon_threads: 1,
///     override_paths: Some(2),
///     policy_sha256: None,
///     max_calibration_cutoff_utc: String::from("2026-02-17T23:59:59Z"),
///     expected_experiment_boundary: None,
///     max_substeps_per_day: 24,
///     max_completed_epochs_per_path: 128,
///     max_retained_path_day_records: 1_024,
///     max_workspace_bytes: 8 * 1024 * 1024,
///     conservation_policy: ConservationTolerancePolicy {
///         btc_abs_tol: 1.0e-9,
///         btc_rel_tol: 1.0e-12,
///         usd_abs_tol: 1.0e-4,
///         usd_rel_tol: 1.0e-12,
///     },
///     ai_pivot_cohort_indices: vec![1],
///     pure_play_cohort_indices: vec![0, 2, 3],
///     corporate_sale_windows: Vec::new(),
///     price_bin_grid_policy: PriceBinGridPolicy {
///         lower_bound_usd: 25_000.0,
///         bin_width_usd: 5_000.0,
///         bin_count: 16,
///     },
///     exit_cascade_window_days: 30,
/// };
/// let report = execute_synthetic_conditioned_hindcast(&cfg, &schedule, &policy)?;
/// assert_eq!(report.provenance.effective_config_sha256.len(), 64);
/// assert_eq!(report.daily.len(), 2);
/// # Ok(())
/// # }
/// ```
pub fn execute_synthetic_conditioned_hindcast(
    scenario: &ScenarioConfig,
    schedule: &[DailyAiConditioningSlot],
    policy: &HindcastExecutionPolicy,
) -> Result<SyntheticConditionedHindcastReport, HindcastError> {
    let actual_seed_hex = verify_scenario_replay_metadata(scenario)?;
    let core = execute_conditioned_hindcast_core(scenario, schedule, policy)?;
    let provenance = SyntheticHindcastProvenance {
        scenario_id: scenario.scenario_id.clone(),
        schema_version: scenario.schema_version.clone(),
        effective_config_sha256: scenario.canonical_effective_config_sha256(),
        dataset_manifest_path: scenario.simulation.dataset_manifest_path.clone(),
        dataset_manifest_sha256: scenario.simulation.dataset_manifest_sha256.clone(),
        seed_hex: actual_seed_hex,
        effective_policy_sha256: policy.effective_policy_sha256(),
        policy_sha256: policy.policy_sha256.clone(),
        synthetic_schedule_sha256: compute_synthetic_schedule_sha256(schedule),
        override_paths_configured: policy.override_paths,
        crate_version: String::from(crate::crate_version()),
        target_triple: String::from(crate::crate_target_triple()),
    };
    Ok(SyntheticConditionedHindcastReport {
        provenance,
        scenario_id: scenario.scenario_id.clone(),
        paths_executed: core.paths_executed,
        rayon_threads_configured: policy.rayon_threads,
        time_step_hours: scenario.simulation.time_step_hours,
        steps_per_day: core.steps_per_day,
        total_steps_per_path: core.total_steps_per_path,
        daily: core.daily,
        completed_epochs: core.completed_epochs,
        corporate_sale_windows: core.corporate_sale_windows,
        binned_difficulty_ratio: core.binned_difficulty_ratio,
        binned_cohort_capitulation: core.binned_cohort_capitulation,
        exit_cascade_months: core.exit_cascade_months,
        exit_cascade_trailing_remainder_days: core.exit_cascade_trailing_remainder_days,
        max_btc_conservation_residual: core.max_btc_conservation_residual,
        max_otc_conservation_residual: core.max_otc_conservation_residual,
        max_usd_conservation_residual: core.max_usd_conservation_residual,
    })
}

#[cfg(test)]
pub(crate) use tests::verified_fixture;

#[cfg(test)]
mod tests {
    use super::*;
    use std::error::Error;

    #[test]
    fn band_promotion_preserves_cancellation_and_extreme_quotients() {
        use libm::scalbn;
        assert_eq!(
            finish_banded_quotient(vec![], vec![scalbn(1.5, 422)], vec![], 0.25),
            Ok(scalbn(1.5, 424))
        );
        assert_eq!(
            finish_banded_quotient(
                vec![scalbn(1.0, 420)],
                vec![-scalbn(1.0, 1020)],
                vec![1.0],
                1.0
            ),
            Ok(scalbn(1.0, -600))
        );
        assert_eq!(
            finish_banded_quotient(vec![], vec![], vec![scalbn(1.0, -500)], scalbn(1.0, -100)),
            Ok(scalbn(1.0, -1000))
        );
        assert_eq!(
            exact_banded_mean(&[scalbn(1.0, 450), scalbn(3.0, 450)]),
            Ok(scalbn(1.0, 451))
        );
    }

    #[test]
    fn expansion_last_residual_scales_before_breaking_a_tie() {
        for denom in [1.0, 2.0] {
            // At 2^-106 the correction itself ties and rounds back to 2^-53.
            // One full ULP of the correction survives the inner addition.
            for (exp, expected) in [(-106, 1.0), (-105, 1.0 + f64::EPSILON)] {
                let mut expansion = vec![libm::scalbn(denom, exp), libm::scalbn(denom, -53), denom];
                assert_eq!(eval_expansion_quotient(&mut expansion, denom, 0), expected);
            }
        }
        // Division by three leaves a nonzero second remainder opposing q_lo.
        let mut expansion = vec![libm::scalbn(5.0, -106), libm::scalbn(3.0, -53), 3.0];
        assert_eq!(
            eval_expansion_quotient(&mut expansion, 3.0, 0),
            1.0 + f64::EPSILON
        );
    }

    #[test]
    fn exact_quotient_resolves_halfway_and_sticky_bits() -> Result<(), &'static str> {
        let ulp = f64::EPSILON;
        let half = ulp / 2.0;
        for (base, first, tail, expected) in [
            (1.0, half, 0.0, 1.0),
            (1.0 + ulp, half, 0.0, 1.0 + 2.0 * ulp),
            (1.0, half, ulp / 4.0, 1.0 + ulp),
            (1.0, half, libm::scalbn(1.0, -106), 1.0 + ulp),
            (1.0, half, libm::scalbn(1.0, -200), 1.0 + ulp),
            (1.0 + ulp, ulp / 4.0, ulp / 8.0, 1.0 + ulp),
        ] {
            assert_eq!(
                exact_weighted_quotient(&[(1.0, base), (1.0, first), (1.0, tail)], 1.0)?,
                expected
            );
        }

        let tiny = f64::from_bits(1);
        let min = f64::MIN_POSITIVE;
        // k = 0 with nonzero numerator bits in both low words.
        assert_eq!(
            exact_weighted_quotient(
                &[
                    (libm::scalbn(1.0, -1000), libm::scalbn(1.5, -1044)),
                    (tiny, tiny)
                ],
                min
            )?,
            1.5 * min
        );
        // Odd divisors put the half-ULP bit exactly at r - 1. Vary the two
        // adjacent high bits independently of the parity of the quotient.
        for md in [3, 5] {
            let denom = f64::from_bits(md);
            for r in [1, 2] {
                let base = libm::scalbn(min, r);
                let next = f64::from_bits(base.to_bits() + 1);
                let half_ulp = libm::scalbn(tiny, r - 1);
                for (value, expected) in [(base, base), (next, f64::from_bits(base.to_bits() + 2))]
                {
                    assert_eq!(
                        exact_weighted_quotient(&[(denom, value), (denom, half_ulp)], denom)?,
                        expected
                    );
                }
                if r == 2 {
                    assert_eq!(
                        exact_weighted_quotient(
                            &[(denom, base), (denom, half_ulp), (tiny, tiny)],
                            denom
                        )?,
                        next
                    );
                }
            }
        }
        Ok(())
    }

    #[test]
    fn exact_extraction_keeps_distinct_words_at_aligned_and_split_offsets() {
        let mut words = [0; EXACT_SUM_WORDS];
        words[1] = 0x1234_5678_9abc_def0;
        words[2] = 0xfedc_ba98_7654_3210;
        words[3] = 0x3_4567;
        assert_eq!(
            exact_extract_u128_shr(&words, 64),
            0xfedc_ba98_7654_3210_1234_5678_9abc_def0
        );
        assert_eq!(
            exact_extract_u128_shr(&words, 64 + 17),
            0xa2b3_ff6e_5d4c_3b2a_1908_091a_2b3c_4d5e
        );
    }

    #[test]
    fn closing_ratios_distinguish_zero_holdings_from_invalid_collateral() {
        let ratios =
            |btc, spot| compute_corporate_day_ratios(btc, 13.0, 3.0, 6.0, 40.0, spot, 7, 4, 2);
        assert_eq!(ratios(0.0, 1.0).ok(), Some((0.0, 0.0, 0.0)));
        assert_eq!(ratios(4.0, 2.0).ok(), Some((5.0, 1.25, 0.375)));
        for magnitude in [1e300, 1e-300] {
            assert!(matches!(
                ratios(magnitude, magnitude),
                Err(PathFailure {
                    path_index: 7,
                    step_index: Some(5),
                    source: SimulationError::NonFiniteArithmetic { .. }
                })
            ));
        }
    }

    #[test]
    fn closing_concentration_skips_halts_and_locates_invalid_shares() -> Result<(), Box<dyn Error>>
    {
        let (verified, _, _) = verified_fixture()?;
        let close = |total, shares: &[f64]| {
            evaluate_day_closing_concentration(
                &verified.config,
                total,
                &[25.0; 4],
                Some(shares),
                7,
                4,
                2,
            )
        };
        assert_eq!(
            close(0.0, &[0.5, 0.5]).ok(),
            Some((None, true, None, None, None, None))
        );
        assert!(matches!(
            close(100.0, &[]),
            Err(PathFailure {
                path_index: 7,
                step_index: Some(5),
                ..
            })
        ));
        Ok(())
    }

    #[test]
    fn parallel_paths_use_ambient_or_requested_pool() -> Result<(), Box<dyn Error>> {
        let ambient = rayon::ThreadPoolBuilder::new().num_threads(2).build()?;
        for (threads, expected) in [(0, 2), (1, 1)] {
            let slots = ambient.install(|| {
                run_hindcast_paths_parallel(2, threads, |_| rayon::current_num_threads())
            })?;
            assert_eq!(slots, vec![Some(expected); 2]);
        }
        Ok(())
    }

    #[test]
    fn type7_weights_cross_both_exponent_bands_without_losing_scale() {
        for exponent in [-513, -512, -511, 511, 512, 513] {
            let x = libm::scalbn(1.0, exponent);
            // Endpoints differ by 20 units, so each twentieth advances by one unit.
            for weight in [0.0, 1.0, 9.0, 10.0, 11.0, 19.0, 20.0] {
                assert_eq!(
                    exact_banded_type7_quantile(-x, 19.0 * x, 20.0 - weight, weight),
                    Ok((weight - 1.0) * x)
                );
            }
        }
    }

    #[test]
    fn optional_ensembles_preserve_missing_empty_and_nonfinite_distinctions()
    -> Result<(), HindcastError> {
        assert_eq!(summarize_optional(&[], "empty")?, None);
        assert!(summarize_optional(&[f64::NAN], "bad").is_err());
        let summary = summarize_optional(&[3.0, -1.0], "two")?;
        assert_eq!(
            summary,
            Some(EnsembleSummary {
                sample_count: 2,
                point_mean: 1.0,
                quantiles: [-0.8, 1.0, 2.8],
            })
        );
        let mut h = Sha256Stream::new();
        seal_push_opt_ensemble(&mut h, &None);
        seal_push_opt_ensemble(&mut h, &summary);
        let mut bytes = vec![0, 1];
        bytes.extend(2_u64.to_le_bytes());
        for value in [1.0_f64, -0.8, 1.0, 2.8] {
            bytes.extend(value.to_le_bytes());
        }
        assert_eq!(h.finalize_bytes(), crate::sha256::sha256_bytes(&bytes));
        Ok(())
    }

    #[test]
    fn replay_seed_hex_keeps_leading_zeroes_and_high_nibbles() {
        let bytes = core::array::from_fn(|i| (i as u8).wrapping_mul(17));
        assert_eq!(
            encode_lower_hex_32(&bytes),
            "00112233445566778899aabbccddeeff102132435465768798a9bacbdcedfe0f"
        );
    }

    #[test]
    fn ensemble_summary_handles_full_range_cancellations_quantiles_and_errors()
    -> Result<(), HindcastError> {
        let m = f64::MAX;
        let a = 0.75 * m;
        let b = m - a;
        let s_zero = EnsembleSummary::from_samples(&[m, -a, -b], "zero-cancel")?;
        assert_eq!(s_zero.point_mean.to_bits(), 0.0_f64.to_bits());

        let s_tiny = EnsembleSummary::from_samples(&[m, 1.0e-20, -m], "tiny-survives")?;
        assert!(
            (s_tiny.point_mean - (1.0e-20 / 3.0)).abs() <= 1.0e-35,
            "got {}",
            s_tiny.point_mean
        );

        let s_max = EnsembleSummary::from_samples(&[m, m], "max-max")?;
        assert_eq!(s_max.point_mean, m);

        let s_opp = EnsembleSummary::from_samples(&[-m, m], "neg-max-max")?;
        assert_eq!(s_opp.point_mean.to_bits(), 0.0_f64.to_bits());

        // Type 7 exact q05 = 0.0 for [-2^1018, 19 * 2^1018].
        let v = libm::scalbn(1.0, 1018);
        let s_q05 = EnsembleSummary::from_samples(&[-v, 19.0 * v], "exact-q05")?;
        assert_eq!(s_q05.quantiles[0].to_bits(), 0.0_f64.to_bits());
        assert_eq!(s_q05.quantiles[1], 9.0 * v);

        // Signed zero canonicalization.
        let s_nz = EnsembleSummary::from_samples(&[-0.0, -0.0, -0.0], "neg-zeros")?;
        assert_eq!(s_nz.point_mean.to_bits(), 0.0_f64.to_bits());
        for q in s_nz.quantiles {
            assert_eq!(q.to_bits(), 0.0_f64.to_bits());
        }

        // Subnormal values preserve full precision.
        let tiny = f64::from_bits(1);
        let s_sub = EnsembleSummary::from_samples(&[tiny, tiny, tiny], "subnormal")?;
        assert_eq!(s_sub.point_mean.to_bits(), tiny.to_bits());

        // Adjacent ULP Type 7 quantile witnesses ([1+8u, 1+9u] and sign reflection)
        // and residual-corrected expansion mean witnesses ([1.5+2u, 1.5+2u, 1.5+3u] and reflection).
        let u = f64::EPSILON;
        let s_adj_pos = EnsembleSummary::from_samples(&[1.0 + 8.0 * u, 1.0 + 9.0 * u], "adj-pos")?;
        assert_eq!(s_adj_pos.quantiles[2].to_bits(), (1.0 + 9.0 * u).to_bits());
        assert_eq!(s_adj_pos.quantiles[0].to_bits(), (1.0 + 8.0 * u).to_bits());
        let s_adj_neg =
            EnsembleSummary::from_samples(&[-(1.0 + 9.0 * u), -(1.0 + 8.0 * u)], "adj-neg")?;
        assert_eq!(
            s_adj_neg.quantiles[0].to_bits(),
            (-(1.0 + 9.0 * u)).to_bits()
        );
        assert_eq!(
            s_adj_neg.quantiles[2].to_bits(),
            (-(1.0 + 8.0 * u)).to_bits()
        );

        let s_res_pos = EnsembleSummary::from_samples(
            &[1.5 + 2.0 * u, 1.5 + 2.0 * u, 1.5 + 3.0 * u],
            "res-pos",
        )?;
        assert_eq!(s_res_pos.point_mean.to_bits(), (1.5 + 2.0 * u).to_bits());
        let s_res_neg = EnsembleSummary::from_samples(
            &[-(1.5 + 3.0 * u), -(1.5 + 2.0 * u), -(1.5 + 2.0 * u)],
            "res-neg",
        )?;
        assert_eq!(s_res_neg.point_mean.to_bits(), (-(1.5 + 2.0 * u)).to_bits());

        // Keyed forecast projection.
        let kf = s_max.to_keyed_forecast("k");
        assert_eq!(kf.key, "k");
        assert_eq!(kf.point, m);

        // Error paths.
        assert!(matches!(
            EnsembleSummary::from_samples(&[], "empty"),
            Err(HindcastError::EmptyEnsembleSample { .. })
        ));
        for bad in [f64::NAN, f64::INFINITY, f64::NEG_INFINITY] {
            assert!(matches!(
                EnsembleSummary::from_samples(&[1.0, bad], "bad"),
                Err(HindcastError::NonFiniteEnsembleSample { .. })
            ));
        }
        Ok(())
    }

    #[test]
    fn civil_day_roundtrip_and_eod_cutoff_and_error_display() -> Result<(), HindcastError> {
        for date in [
            "2000-02-29",
            "2024-02-28",
            "2024-02-29",
            "2026-02-17",
            "2026-12-31",
            "2100-03-01",
            "2100-12-31",
            "2399-12-31",
        ] {
            let d = parse_utc_civil_day(date).ok_or_else(|| {
                HindcastError::InvalidConditioningSchedule {
                    detail: format!("invalid date fixture {date}"),
                }
            })?;
            assert_eq!(format_utc_civil_day(d), date);
        }
        let origin = parse_utc_civil_day("2026-02-17").ok_or_else(|| {
            HindcastError::InvalidConditioningSchedule {
                detail: String::from("invalid origin date fixture"),
            }
        })?;
        assert_eq!(format_utc_civil_day(origin + 1), "2026-02-18");
        assert!(parse_eod_utc_cutoff_day("2026-02-17T23:59:59Z").is_some());
        assert!(parse_eod_utc_cutoff_day("2026-02-17T12:00:00Z").is_none());
        assert!(parse_eod_utc_cutoff_day("2026-02-17").is_none());

        let errs: Vec<HindcastError> = vec![
            HindcastError::TamperedVerifiedScenario {
                detail: String::from("tampered"),
            },
            HindcastError::InconsistentScenarioMetadata {
                detail: String::from("seed"),
            },
            HindcastError::ExperimentBoundaryMismatch {
                detail: String::from("boundary"),
            },
            HindcastError::ScenarioManifestDigestMismatch {
                config_pinned_sha256: String::from("a"),
                loaded_manifest_sha256: String::from("b"),
            },
            HindcastError::InvalidExecutionPolicy {
                detail: String::from("bad"),
            },
            HindcastError::ZeroPathsRequested,
            HindcastError::McStepBudgetExceeded {
                requested_step_evaluations: 10,
                max_mc_step_evaluations: 5,
            },
            HindcastError::WorkMemoryBudgetExceeded {
                detail: String::from("mem"),
            },
            HindcastError::InvalidConditioningSchedule {
                detail: String::from("sched"),
            },
            HindcastError::StepGridMismatch {
                schedule_days: 2,
                time_step_hours: 1.0,
                total_steps: 3,
                final_step_hours: 1.0,
            },
            HindcastError::WindowPriorJumpTailExceedsTolerance {
                window_hours: 24.0,
                source: ScenarioError::PoissonTailTruncationExceeded {
                    log_tail_mass: -10.0,
                    log_max_allowed: -20.0,
                    max_posterior_jump_count: 16,
                },
            },
            HindcastError::ThreadPoolBuild {
                detail: String::from("pool"),
            },
            HindcastError::PathSimulation {
                path_index: 2,
                step_index: None,
                source: SimulationError::InvalidExogenousState { detail: "init" },
            },
            HindcastError::PathSimulation {
                path_index: 2,
                step_index: Some(7),
                source: SimulationError::InvalidExogenousState { detail: "step" },
            },
            HindcastError::EmptyEnsembleSample {
                context: String::from("x"),
            },
            HindcastError::NonFiniteEnsembleSample {
                context: String::from("y"),
            },
            HindcastError::ExAnteCalibration(ScenarioError::InvalidLoaderPolicy),
            HindcastError::Dataset(DatasetError::InvalidVerificationPolicy),
            HindcastError::Cadence(CadenceError::TooFewObservations),
            HindcastError::PriceBinGrid(LegacyMatchingError::NoMatchedPopulatedBins),
        ];
        crate::tests::assert_distinct_diagnostics(&errs);
        assert!(errs[10].source().is_some());
        assert!(errs[12].source().is_some());
        assert!(errs[5].source().is_none());
        Ok(())
    }

    pub(crate) fn verified_fixture() -> Result<
        (
            VerifiedScenario,
            VerifiedConditioningSchedule,
            HindcastExecutionPolicy,
        ),
        Box<dyn Error>,
    > {
        let root = Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../../..")
            .canonicalize()?;
        let dp = DatasetVerificationPolicy {
            max_json_depth: 32,
            signaling_share_abs_tol: 1.0e-6,
        };
        let loader_policy = crate::scenario::ScenarioLoaderPolicy {
            schema_rel_path: String::from("configuration/scenario.schema.json"),
            dataset_policy: dp,
        };
        let verified = crate::scenario::load_verified_scenario_file(
            &root,
            "configuration/ex-ante-bitcoin-20260217.json",
            &loader_policy,
        )?;
        let schedule = load_verified_regime2_conditioning_schedule(
            &root,
            "data/empirical-m3-eval-20261206-r2-manifest.json",
            &dp,
            "2026-02-17T23:59:59Z",
            "2026-12-06",
        )?;
        let policy = HindcastExecutionPolicy {
            rayon_threads: 1,
            override_paths: Some(2),
            policy_sha256: None,
            max_calibration_cutoff_utc: String::from("2026-02-17T23:59:59Z"),
            expected_experiment_boundary: None,
            max_substeps_per_day: 24,
            max_completed_epochs_per_path: 128,
            max_retained_path_day_records: 100_000,
            max_workspace_bytes: usize::MAX,
            conservation_policy: ConservationTolerancePolicy {
                btc_abs_tol: 1.0e-7,
                btc_rel_tol: 1.0e-10,
                usd_abs_tol: 1.0e-2,
                usd_rel_tol: 1.0e-10,
            },
            ai_pivot_cohort_indices: vec![1],
            pure_play_cohort_indices: vec![0, 2, 3],
            corporate_sale_windows: Vec::new(),
            price_bin_grid_policy: PriceBinGridPolicy {
                lower_bound_usd: 20_000.0,
                bin_width_usd: 5_000.0,
                bin_count: 16,
            },
            exit_cascade_window_days: 30,
        };
        Ok((verified, schedule, policy))
    }

    #[test]
    fn streaming_seal_fits_tight_workspace_budget_for_large_grid()
    -> Result<(), Box<dyn std::error::Error>> {
        let (verified, schedule, mut policy) = verified_fixture()?;
        let bin_count = 16_384_usize;
        policy.price_bin_grid_policy.bin_count = bin_count;
        policy.price_bin_grid_policy.bin_width_usd = 5.0;
        let steps_per_day = validate_step_grid_alignment(
            &verified.config,
            schedule.len(),
            policy.max_substeps_per_day,
        )?;
        let estimated_peak = estimate_hindcast_workspace_bytes(
            &verified.config,
            schedule.len(),
            steps_per_day,
            2,
            &policy,
        )?;
        policy.max_workspace_bytes = estimated_peak;

        let curve_count = 1 + 2 * verified.config.engine2_miners.cohorts.len();
        let report_curves_bytes = curve_count * bin_count * core::mem::size_of::<PriceBinSummary>();
        // Each empty bin encodes 8+8+8+1+8+1 = 34 bytes before any optional mean payload.
        let seal_buf_lower_bound = curve_count * bin_count * 34;
        assert!(
            report_curves_bytes + seal_buf_lower_bound > policy.max_workspace_bytes,
            "test grid must exceed max_workspace_bytes if a full seal Vec<u8> were allocated"
        );

        let report = execute_regime2_hindcast(&verified, &schedule, &policy)?;
        report
            .verify_untampered()
            .map_err(|detail| format!("streaming seal verification failed: {detail}"))?;
        assert_eq!(report.binned_difficulty_ratio.bins.len(), bin_count);
        assert_eq!(
            report.binned_cohort_capitulation.len(),
            verified.config.engine2_miners.cohorts.len()
        );
        Ok(())
    }

    #[test]
    fn daily_schedule_bounds_are_inclusive_and_missing_days_are_not_compressed()
    -> Result<(), HindcastError> {
        let record = |date: &str, y: Option<f64>| BtcSpotAndAiIndexRecord {
            date_utc: date.into(),
            btc_observation_ms: 0,
            ai_observation_ms: y.map(|_| 0),
            released_at_ms: 0,
            btc_open_usd: 1.0,
            btc_high_usd: 1.0,
            btc_low_usd: 1.0,
            btc_close_usd: 1.0,
            btc_log_return: None,
            btc_spot_adv_usd: 1.0,
            btc_trading_halt_flag: false,
            ai_market_open: y.is_some(),
            ai_index_close: y.map(|_| 1.0),
            ai_index_log_return: y,
            ai_constituent_count: y.map(|_| 1),
        };
        let a = "2024-02-28";
        let b = "2024-02-29";
        let c = "2024-03-01";
        let observations = [
            record(a, None),
            record(b, Some(-0.25)),
            record(c, Some(0.5)),
        ];
        let build = |lo, hi| build_daily_ai_conditioning_schedule(&observations, lo, hi);
        let mut slots = build(a, c)?;
        assert_eq!(slots.len(), 3);
        assert_eq!(slots[1].observed_ai_log_return, Some(-0.25));
        assert_eq!(build(b, b)?, slots[1..2]);
        assert_eq!(build(a, b)?, slots[..2]);
        assert_eq!(build(b, c)?, slots[1..]);
        for (lo, hi, detail) in [
            ("bad", b, "invalid start"),
            (a, "bad", "invalid end"),
            (c, a, "exceeds"),
            ("2024-02-27", a, "bounds"),
            (c, "2024-03-02", "bounds"),
            ("2024-03-02", "2024-03-02", "no Table 2"),
        ] {
            assert!(
                matches!(build(lo, hi), Err(HindcastError::InvalidConditioningSchedule {detail: msg}) if msg.contains(detail))
            );
        }
        assert!(matches!(
            build_daily_ai_conditioning_schedule(&[record("invalid", None)], a, c),
            Err(HindcastError::Cadence(CadenceError::InvalidUtcDate {
                index: 0
            }))
        ));
        assert!(validate_conditioning_schedule(&[]).is_err());
        slots.remove(1);
        assert!(
            matches!(validate_conditioning_schedule(&slots),Err(err @ HindcastError::Cadence(_)) if err.source().is_some())
        );
        slots[1].date_utc = "2023-02-29".into();
        assert!(matches!(
            validate_conditioning_schedule(&slots),
            Err(HindcastError::Cadence(CadenceError::InvalidUtcDate {
                index: 1
            }))
        ));
        Ok(())
    }

    #[test]
    fn subnormal_divisors_round_unshifted_quotients_to_even() -> Result<(), &'static str> {
        let t = f64::from_bits(1);
        // A divisor in units of t keeps the exact product on the unshifted (k = 0) path.
        for (a, b, want) in [
            (3.0, 4.0, 1),
            (3.0, 2.0, 2),
            (5.0, 2.0, 2),
            (4.0, 3.0, 1),
            (5.0, 3.0, 2),
        ] {
            let result = exact_weighted_quotient(&[(t, a * t)], b * t)?;
            assert_eq!(result.to_bits(), want, "{a}/{b} units");
        }
        // A tie at the top of the smallest normal binade carries into the next one.
        let next = 2.0 * f64::MIN_POSITIVE;
        assert_eq!(
            exact_weighted_quotient(&[(1.0, next.next_down()), (0.5, t)], 1.0)?,
            next
        );
        Ok(())
    }

    #[test]
    fn exact_products_cover_sign_subnormal_rounding_and_word_boundaries() -> Result<(), &'static str>
    {
        let tiny = f64::from_bits(1);
        for (a, b, d, want) in [
            (tiny, tiny, tiny, tiny),
            (tiny, tiny, 1.0, 0.0),
            (tiny, 1.0, 2.0, 0.0),
            (tiny, 3.0, 2.0, 2.0 * tiny),
            (tiny, 5.0, 2.0, 2.0 * tiny),
            (-3.0, 5.0, -2.0, 7.5),
            (3.0, 5.0, -2.0, -7.5),
            (tiny, -1.0, 1.0, -tiny),
            (f64::MAX, f64::MAX, f64::MAX, f64::MAX),
        ] {
            assert_eq!(
                exact_weighted_quotient(&[(a, b)], d)?.to_bits(),
                want.to_bits()
            );
        }
        let half_ulp = f64::EPSILON / 2.0;
        assert_eq!(
            exact_weighted_quotient(&[(1.0, 1.0), (1.0, half_ulp), (tiny, tiny)], 1.0)?,
            1.0_f64.next_up()
        );
        assert_eq!(
            exact_weighted_quotient(&[(1.0, 1.0_f64.next_down()), (0.5, half_ulp)], 1.0)?,
            1.0
        );
        assert_eq!(
            exact_weighted_quotient(&[(1.0, f64::MIN_POSITIVE.next_down()), (0.5, tiny)], 1.0)?,
            f64::MIN_POSITIVE
        );
        for d in [0.0, -0.0, f64::INFINITY, f64::NAN] {
            assert_eq!(
                exact_weighted_quotient(&[], d),
                Err("non-finite or zero denominator")
            );
        }
        for pair in [(f64::MAX, 2.0), (1.0, f64::INFINITY), (f64::NAN, 1.0)] {
            assert!(exact_weighted_quotient(&[pair], 1.0).is_err());
        }
        assert!(
            exact_weighted_quotient(&[(f64::MAX, 1.0), (libm::scalbn(1.0, 970), 1.0)], 1.0)
                .is_err()
        );
        let mut words = [0; EXACT_SUM_WORDS];
        words[..3].copy_from_slice(&[3, 5, 7]);
        assert!(exact_cmp_ge_shifted(&words, 6, -1));
        assert!(!exact_cmp_ge_shifted(&words, 7, -1));
        assert_eq!(exact_extract_u128_shr(&words, 64), (7_u128 << 64) | 5);
        assert_eq!(exact_extract_u128_shr(&words, 63), (7_u128 << 65) | 10);
        assert_eq!(exact_get_bit(&words, 66), 1);
        assert_eq!(exact_get_bit(&words, 65), 0);
        words[0] = 0;
        assert!(!exact_any_bit_below(&words, 64));
        assert!(exact_any_bit_below(&words, 65));
        assert!(exact_any_bit_below(&words, 128));
        Ok(())
    }

    #[test]
    fn banded_quotient_cancellation_and_impossible_reservations_fail_safely()
    -> Result<(), &'static str> {
        let tiny = f64::from_bits(1);
        assert_eq!(eval_expansion_quotient(&mut Vec::new(), 1.0, 1), 0.0);
        let x = libm::scalbn(1.0, 998);
        assert_eq!(
            eval_expansion_quotient(&mut vec![4.0 * x], 3.0 * x, 0),
            4.0 / 3.0
        );
        for e in [
            LOW_PROMOTE_MIN_EXP - 1,
            LOW_PROMOTE_MIN_EXP,
            LOW_PROMOTE_MIN_EXP + 1,
            0,
            960,
        ] {
            let x = libm::scalbn(1.0, e);
            assert_eq!(exact_banded_mean(&[x, tiny, -x, 7.0 * tiny])?, 2.0 * tiny);
            assert_eq!(exact_banded_mean(&[x, tiny])?, x / 2.0);
        }
        assert_eq!(
            finish_banded_quotient(vec![], vec![f64::MAX], vec![], 0.5),
            Err("non-finite quotient")
        );
        assert!(
            matches!(try_reserve_vec::<f64>(usize::MAX,"samples"),Err(HindcastError::WorkMemoryBudgetExceeded{detail}) if detail.contains("samples"))
        );
        assert!(matches!(
            try_reserve_vec_path::<f64>(usize::MAX, 7, "path"),
            Err(PathFailure {
                path_index: 7,
                step_index: None,
                source: SimulationError::InvalidExogenousState { detail: "path" }
            })
        ));
        Ok(())
    }
    #[test]
    fn producer_binding_rechecks_grid_and_inclusive_window_keys() -> Result<(), Box<dyn Error>> {
        let (verified, schedule, mut policy) = verified_fixture()?;
        let date = |idx: usize| schedule.slots()[idx].date_utc.clone();
        let window = HindcastSaleWindowSpec {
            entity_id: verified
                .config
                .engine5_liquidity_cascade
                .corporate_treasuries[0]
                .entity_id
                .clone(),
            start_date_utc: date(0),
            end_date_utc: date(2),
        };
        policy.corporate_sale_windows.push(window.clone());
        let report = execute_regime2_hindcast(&verified, &schedule, &policy)?;
        let check = |p: &HindcastExecutionPolicy, r: &Regime2HindcastReport| {
            verify_regime2_producer_binding(&verified, &schedule, p, r)
        };
        check(&policy, &report)?;
        for field in 0..3 {
            let mut r = report.clone();
            match field {
                0 => r.time_step_hours = r.time_step_hours.next_up(),
                1 => r.steps_per_day += 1,
                _ => r.total_steps_per_path += 1,
            }
            assert!(matches!(
                check(&policy, &r),
                Err(HindcastError::TamperedVerifiedScenario { .. })
            ));
            // Isolate semantic checks from integrity verification.
            r.seal_sha256 = compute_hindcast_report_seal(&r);
            assert!(matches!(
                check(&policy, &r),
                Err(HindcastError::StepGridMismatch { .. })
            ));
        }
        let mut r = report.clone();
        r.corporate_sale_windows[0].entity_id.clear();
        r.seal_sha256 = compute_hindcast_report_seal(&r);
        assert!(
            matches!(check(&policy,&r),Err(HindcastError::InvalidExecutionPolicy{detail}) if detail.contains("[0]"))
        );
        for windows in [
            vec![],
            vec![HindcastSaleWindowSpec {
                start_date_utc: date(1),
                ..window.clone()
            }],
            vec![HindcastSaleWindowSpec {
                end_date_utc: date(1),
                ..window.clone()
            }],
        ] {
            let mut changed = policy.clone();
            changed.corporate_sale_windows = windows;
            assert!(
                matches!(check(&changed,&report),Err(HindcastError::InvalidExecutionPolicy{detail}) if detail.starts_with("report.corporate_sale_windows"))
            );
        }
        let resolve = |windows| {
            let mut changed = policy.clone();
            changed.corporate_sale_windows = windows;
            resolve_corporate_sale_windows(&verified.config, schedule.slots(), &changed)
        };
        let last = date(schedule.len() - 1);
        let single = HindcastSaleWindowSpec {
            start_date_utc: last.clone(),
            end_date_utc: last,
            ..window.clone()
        };
        let valid = resolve(vec![window.clone(), single])?;
        assert_eq!((valid[0].start_day_idx, valid[0].end_day_idx), (0, 2));
        assert_eq!(
            (valid[1].start_day_idx, valid[1].end_day_idx),
            (schedule.len() - 1, schedule.len() - 1)
        );
        for (start, end, reason) in [
            ("bad", &date(2)[..], "invalid start"),
            (&date(0), "bad", "invalid end"),
            (&date(2), &date(1), " > "),
            ("2026-02-17", &date(1), "outside schedule"),
            (&date(1), "2026-12-07", "outside schedule"),
        ] {
            let w = HindcastSaleWindowSpec {
                start_date_utc: start.into(),
                end_date_utc: end.into(),
                ..window.clone()
            };
            assert!(
                matches!(resolve(vec![w]),Err(HindcastError::InvalidExecutionPolicy{detail}) if detail.contains(reason))
            );
        }
        assert!(
            matches!(resolve(vec![window.clone(),window.clone()]),Err(HindcastError::InvalidExecutionPolicy{detail}) if detail.contains("duplicate"))
        );
        assert!(
            matches!(resolve(vec![HindcastSaleWindowSpec{entity_id:String::new(),..window}]),Err(HindcastError::InvalidExecutionPolicy{detail}) if detail.contains("unknown"))
        );
        Ok(())
    }

    #[test]
    fn cohort_partition_policy_and_grid_validate_each_independent_limit()
    -> Result<(), Box<dyn Error>> {
        let (verified, schedule, policy) = verified_fixture()?;
        let mut scenario = verified.config;
        let n = scenario.engine2_miners.cohorts.len();
        let check = |p: &HindcastExecutionPolicy| validate_policy_scalars(&scenario, p);
        check(&policy)?;
        for (idx, reason) in [
            "max_substeps",
            "max_completed",
            "max_retained",
            "max_workspace",
            "exit_cascade",
            "cannot be empty",
            "duplicate",
            "out of bounds",
            "disjoint",
            "policy_sha256",
            "policy_sha256",
        ]
        .iter()
        .enumerate()
        {
            let mut p = policy.clone();
            match idx {
                0 => p.max_substeps_per_day = 0,
                1 => p.max_completed_epochs_per_path = 0,
                2 => p.max_retained_path_day_records = 0,
                3 => p.max_workspace_bytes = 0,
                4 => p.exit_cascade_window_days = 0,
                5 => p.ai_pivot_cohort_indices.clear(),
                6 => p.pure_play_cohort_indices.push(0),
                7 => p.ai_pivot_cohort_indices = vec![n],
                8 => p.pure_play_cohort_indices.push(1),
                9 => p.policy_sha256 = Some("A".repeat(64)),
                _ => p.policy_sha256 = Some("f".repeat(63)),
            }
            assert!(
                matches!(check(&p),Err(HindcastError::InvalidExecutionPolicy{detail}) if detail.contains(reason)),
                "{reason}"
            );
        }
        let mut p = policy.clone();
        p.price_bin_grid_policy.bin_count = 0;
        assert!(
            matches!(check(&p),Err(e @ HindcastError::PriceBinGrid(_)) if e.source().is_some())
        );
        p.price_bin_grid_policy.bin_count = usize::MAX;
        check(&p)?;
        p.price_bin_grid_policy.bin_width_usd = -1.0;
        assert!(matches!(check(&p), Err(HindcastError::PriceBinGrid(_))));
        let days = schedule.len();
        assert_eq!(validate_step_grid_alignment(&scenario, days, 24)?, 24);
        assert!(matches!(
            validate_step_grid_alignment(&scenario, days, 23),
            Err(HindcastError::WorkMemoryBudgetExceeded { .. })
        ));
        for d in [0, days - 1, days + 1] {
            assert!(matches!(
                validate_step_grid_alignment(&scenario, d, 24),
                Err(HindcastError::StepGridMismatch { .. })
            ));
        }
        scenario.simulation.total_steps = 0;
        assert!(validate_step_grid_alignment(&scenario, days, 24).is_err());
        scenario.simulation.total_steps = days as u64;
        scenario.simulation.time_step_hours = 24.0;
        scenario.simulation.final_step_hours = 24.0;
        assert_eq!(validate_step_grid_alignment(&scenario, days, 1)?, 1);
        for (dt, last, horizon) in [
            (24.0, 23.0, days as f64),
            (23.0, 23.0, days as f64),
            (24.0, 24.0, (days + 1) as f64),
        ] {
            scenario.simulation.time_step_hours = dt;
            scenario.simulation.final_step_hours = last;
            scenario.simulation.horizon_days = horizon;
            assert!(validate_step_grid_alignment(&scenario, days, 1).is_err());
        }
        scenario.exogenous_factors.jump_intensity_per_year = -1.0;
        let closed = DailyAiConditioningSlot {
            date_utc: schedule.start_date_utc().into(),
            ai_market_open: false,
            observed_ai_log_return: None,
        };
        preflight_window_prior_jump_tail(&scenario, &[closed])?;
        assert!(
            matches!(preflight_window_prior_jump_tail(&scenario,schedule.slots()),Err(e @ HindcastError::WindowPriorJumpTailExceedsTolerance{..}) if e.source().is_some())
        );
        Ok(())
    }

    #[test]
    fn worker_peak_charges_retained_days_substeps_jumps_and_cohorts() -> Result<(), Box<dyn Error>>
    {
        let (verified, _, mut policy) = verified_fixture()?;
        let mut cfg = verified.config;
        policy.price_bin_grid_policy.bin_count = 1;
        policy.max_completed_epochs_per_path = 1;
        // Large worker histories keep phase A dominant even on the two-day grid.
        cfg.engine5_liquidity_cascade.etf_momentum_window_days = 365.0;
        cfg.engine5_liquidity_cascade.realized_vol_window_days = 365.0;
        let estimate = |cfg: &ScenarioConfig, days, k| {
            estimate_hindcast_workspace_bytes(cfg, days, k, 1, &policy)
        };
        let base = estimate(&cfg, 1, 24)?;
        // Date lookup, fixed record, four cohorts, one treasury.
        assert_eq!(estimate(&cfg, 2, 24)? - base, 24 + 194 + 4 * 17 + 33);
        assert_eq!(
            estimate(&cfg, 1, 25)? - base,
            size_of::<StepStageRng>()
                + size_of::<Vec<f64>>()
                + 32
                + size_of::<ConditionedSubstepShock>()
        );
        cfg.exogenous_factors.max_posterior_jump_count += 1;
        let extra_jump = estimate(&cfg, 1, 24)?;
        assert_eq!(extra_jump - base, 64);
        let cohorts = &mut cfg.engine2_miners.cohorts;
        cohorts.push(cohorts[0].clone());
        assert_eq!(estimate(&cfg, 1, 24)? - extra_jump, 17 + 160 + 16);
        Ok(())
    }

    #[test]
    fn reduction_peak_charges_complete_exit_windows_and_path_buffers() -> Result<(), Box<dyn Error>>
    {
        let (verified, _, mut policy) = verified_fixture()?;
        // A large grid makes phase C dominant without running any paths.
        policy.price_bin_grid_policy.bin_count = 16_384;
        let estimate = |p: &HindcastExecutionPolicy, paths| {
            estimate_hindcast_workspace_bytes(&verified.config, 5, 24, paths, p)
        };
        policy.exit_cascade_window_days = 6;
        let base = estimate(&policy, 1)?;
        // Each day retains 295 bytes plus two price samples and binner growth slack.
        assert_eq!(
            estimate(&policy, 2)? - base,
            size_of::<PathHindcastData>()
                + 5 * (295 + 2 * size_of::<PriceOutcomeSample>() + 16)
                + 16 * policy.max_completed_epochs_per_path
                + 32
        );
        policy.exit_cascade_window_days = 2;
        assert_eq!(
            estimate(&policy, 1)? - base,
            2 * (size_of::<HindcastExitCascadeMonthSummary>() + 32)
        );
        Ok(())
    }

    #[test]
    fn workspace_guards_history_rounding_and_exact_byte_limit() -> Result<(), Box<dyn Error>> {
        let (verified, _, mut policy) = verified_fixture()?;
        let mut cfg = verified.config;
        let estimate = |c: &ScenarioConfig, p: &HindcastExecutionPolicy| {
            estimate_hindcast_workspace_bytes(c, 1, 24, 2, p)
        };
        let bytes = estimate(&cfg, &policy)?;
        policy.max_workspace_bytes = bytes;
        preflight_workspace_bytes(&cfg, 1, 24, 2, &policy)?;
        policy.max_workspace_bytes -= 1;
        assert!(
            matches!(preflight_workspace_bytes(&cfg,1,24,2,&policy),Err(HindcastError::WorkMemoryBudgetExceeded{detail}) if detail.contains(&bytes.to_string()))
        );
        for (days, paths) in [(usize::MAX, 1), (2, usize::MAX)] {
            assert!(
                matches!(estimate_hindcast_workspace_bytes(&cfg,days,24,paths,&policy),Err(HindcastError::WorkMemoryBudgetExceeded{detail}) if detail.contains("overflow"))
            );
        }
        policy.price_bin_grid_policy.bin_count = usize::MAX;
        assert!(
            matches!(estimate(&cfg,&policy),Err(HindcastError::WorkMemoryBudgetExceeded{detail}) if detail.contains("bin_edges"))
        );
        policy.price_bin_grid_policy.bin_count = 1;
        policy.max_completed_epochs_per_path = 1;
        cfg.simulation.time_step_hours = 24.0;
        let history = |cfg: &mut ScenarioConfig, m, v| {
            cfg.engine5_liquidity_cascade.etf_momentum_window_days = m;
            cfg.engine5_liquidity_cascade.realized_vol_window_days = v;
            estimate(cfg, &policy)
        };
        let base = history(&mut cfg, 0.0, 0.0)?;
        assert_eq!(history(&mut cfg, 0.5, 1.0)?, base);
        assert_eq!(history(&mut cfg, 1.0, 1.5)?, base + 2 * size_of::<f64>());
        let limit = (isize::MAX as usize / size_of::<f64>()) as f64;
        let invalid_input = "invalid time step or Engine 5 history lookback window";
        let oversized = "Engine 5 history window exceeds addressable storage";
        for (invalid, expected) in [
            (-1.0, invalid_input),
            (f64::INFINITY, invalid_input),
            (f64::NAN, invalid_input),
            (limit, oversized),
            (f64::MAX, oversized),
        ] {
            for (m, v) in [(invalid, 1.0), (1.0, invalid)] {
                assert!(matches!(
                    history(&mut cfg, m, v),
                    Err(HindcastError::WorkMemoryBudgetExceeded { detail }) if detail == expected
                ));
            }
        }
        for dt in [0.0, -1.0, f64::INFINITY] {
            cfg.simulation.time_step_hours = dt;
            assert!(matches!(
                history(&mut cfg, 1.0, 1.0),
                Err(HindcastError::WorkMemoryBudgetExceeded { detail }) if detail == invalid_input
            ));
        }
        Ok(())
    }

    #[test]
    fn sha256_requires_exactly_64_lowercase_hex_bytes() {
        assert!(is_lower_sha256_hex(&"0123456789abcdef".repeat(4)));
        for n in [63, 65] {
            assert!(!is_lower_sha256_hex(&"0".repeat(n)));
        }
        for c in ['A', '/', ':', '`', 'g'] {
            assert!(!is_lower_sha256_hex(&format!("{}{c}", "f".repeat(63))));
        }
    }

    #[test]
    fn product_tail_survives_cancellation_and_breaks_a_half_ulp_tie() -> Result<(), &'static str> {
        assert_eq!(two_prod_fma(-1.5, 4.0), (-6.0, 0.0));
        let eps = f64::EPSILON;
        let x = 1.0 + eps;
        let (rounded, residual) = two_prod_fma(x, x);
        assert_eq!((rounded, residual), (1.0 + 2.0 * eps, eps * eps));
        assert_eq!(two_prod_fma(-x, x), (-rounded, -residual));
        let mut terms = vec![(x, x), (-1.0, rounded)];
        assert_eq!(exact_weighted_quotient(&terms, -2.0)?, -residual / 2.0);
        terms.extend([(1.0, 1.0), (0.5, eps)]);
        assert_eq!(exact_weighted_quotient(&terms, 1.0)?, x);
        terms.reverse();
        assert_eq!(exact_weighted_quotient(&terms, 1.0)?, x);
        Ok(())
    }

    #[test]
    fn weighted_sum_rejects_bad_operands_before_zero_and_enforces_term_limit()
    -> Result<(), &'static str> {
        let mut sum = ExactWeightedSum68::new();
        for bad in [f64::NAN, f64::INFINITY, f64::NEG_INFINITY] {
            for pair in [(bad, 0.0), (-0.0, bad)] {
                assert_eq!(
                    sum.add_product(pair.0, pair.1),
                    Err("non-finite weighted term operand")
                );
                assert_eq!(
                    exact_weighted_quotient(&[(1.0, 2.0), pair], 1.0),
                    Err("non-finite weighted term operand")
                );
            }
        }
        for d in [0.0, -0.0, f64::NAN, f64::INFINITY, f64::NEG_INFINITY] {
            assert_eq!(
                exact_weighted_quotient(&[(2.0, 3.0)], d),
                Err("non-finite or zero denominator")
            );
        }
        assert_eq!(exact_weighted_quotient(&[], -1.0)?.to_bits(), 0);
        assert_eq!(
            exact_weighted_quotient(&[(2.0, -3.0), (3.0, 2.0)], -1.0)?.to_bits(),
            0
        );
        sum.add_product(0.0, 1.0)?;
        sum.add_product(1.0, -0.0)?;
        assert_eq!(sum.term_count, 0);
        sum.term_count = EXACT_SUM_MAX_TERMS - 1;
        sum.add_product(-3.0, 4.0)?;
        assert_eq!(sum.term_count, EXACT_SUM_MAX_TERMS);
        assert_eq!(
            sum.add_product(1.0, 1.0),
            Err("exact weighted sum term limit exceeded")
        );
        assert_eq!(sum.finish_quotient(-3.0)?, 4.0);
        Ok(())
    }

    #[test]
    fn replay_metadata_and_loader_seal_reject_independent_changes() -> Result<(), Box<dyn Error>> {
        let (verified, schedule, policy) = verified_fixture()?;
        verified.verify_untampered()?;
        assert_eq!(
            verify_scenario_replay_metadata(&verified.config)?,
            verified.config.simulation.seed_hex
        );
        let mut changed = verified.clone();
        changed.config.scenario_id.push('x');
        assert!(changed.verify_untampered().is_err());
        assert!(matches!(
            execute_regime2_hindcast(&changed, &schedule, &policy),
            Err(HindcastError::TamperedVerifiedScenario { .. })
        ));
        let mut changed = verified.clone();
        changed.config.simulation.dataset_manifest_sha256 = "a".repeat(64);
        assert!(matches!(
            execute_regime2_hindcast(&changed, &schedule, &policy),
            Err(HindcastError::ScenarioManifestDigestMismatch { .. })
        ));
        for field in [
            "seed_hex",
            "dataset_manifest_path",
            "dataset_manifest_sha256",
        ] {
            let mut cfg = verified.config.clone();
            match field {
                "seed_hex" => cfg.simulation.master_seed[31] ^= 1,
                "dataset_manifest_path" => cfg.simulation.dataset_manifest_path = " \t".into(),
                _ => cfg.simulation.dataset_manifest_sha256 = "A".repeat(64),
            }
            assert!(
                matches!(verify_scenario_replay_metadata(&cfg), Err(HindcastError::InconsistentScenarioMetadata { detail }) if detail.contains(field))
            );
        }
        Ok(())
    }

    #[test]
    fn experiment_binding_separates_malformed_declarations_from_vintage_mismatches()
    -> Result<(), Box<dyn Error>> {
        let (verified, schedule, mut policy) = verified_fixture()?;
        let boundary = Regime2ExperimentBoundary {
            expected_calibration_manifest_sha256: verified.dataset_manifest.manifest_sha256.clone(),
            expected_evaluation_manifest_sha256: schedule.evaluation_manifest_sha256.clone(),
            expected_origin_cutoff_utc: schedule.origin_cutoff_utc.clone(),
            expected_start_date_utc: schedule.start_date_utc.clone(),
            expected_end_date_utc: schedule.end_date_utc.clone(),
        };
        let cutoff = &boundary.expected_origin_cutoff_utc;
        let check = verify_declared_experiment_boundary;
        check(&verified, &schedule, &boundary, cutoff)?;
        for (field, reason) in [
            "expected_calibration_manifest_sha256",
            "expected_evaluation_manifest_sha256",
            "must differ",
            "must end",
            "origin_day + 1",
        ]
        .iter()
        .enumerate()
        {
            let mut b = boundary.clone();
            match field {
                0 => b.expected_calibration_manifest_sha256.clear(),
                1 => b.expected_evaluation_manifest_sha256.clear(),
                2 => b
                    .expected_evaluation_manifest_sha256
                    .clone_from(&b.expected_calibration_manifest_sha256),
                3 => b.expected_origin_cutoff_utc = "2026-02-17T23:59:58Z".into(),
                _ => b.expected_start_date_utc = "2026-02-17".into(),
            }
            assert!(
                matches!(check(&verified, &schedule, &b, cutoff), Err(HindcastError::InvalidExecutionPolicy { detail }) if detail.contains(reason))
            );
        }
        for (field, reason) in [
            "policy.max_calibration_cutoff_utc",
            "calibration manifest SHA-256",
            "calibration manifest cutoff",
            "evaluation manifest SHA-256",
            "schedule window",
            "schedule window",
        ]
        .iter()
        .enumerate()
        {
            let mut v = verified.clone();
            let mut s = schedule.clone();
            let mut c = cutoff.clone();
            match field {
                0 => c.clear(),
                1 => v.dataset_manifest.manifest_sha256 = "f".repeat(64),
                2 => v.dataset_manifest.cutoff_utc.clear(),
                3 => s.evaluation_manifest_sha256 = "0".repeat(64),
                4 => s.start_date_utc = "2026-02-19".into(),
                _ => s.end_date_utc = "2026-12-05".into(),
            }
            assert!(
                matches!(check(&v, &s, &boundary, &c), Err(HindcastError::ExperimentBoundaryMismatch { detail }) if detail.contains(reason))
            );
        }
        policy.expected_experiment_boundary = Some(boundary.clone());
        let mut report = execute_regime2_hindcast(&verified, &schedule, &policy)?;
        report.verify_untampered()?;
        verify_regime2_producer_binding(&verified, &schedule, &policy, &report)?;
        policy.expected_experiment_boundary = Some(Regime2ExperimentBoundary {
            expected_end_date_utc: "2026-12-05".into(),
            ..boundary
        });
        assert!(matches!(
            verify_regime2_producer_binding(&verified, &schedule, &policy, &report),
            Err(HindcastError::ExperimentBoundaryMismatch { .. })
        ));
        report.scenario_id.push('x');
        assert!(report.verify_untampered().is_err());
        assert!(matches!(
            verify_regime2_producer_binding(&verified, &schedule, &policy, &report),
            Err(HindcastError::TamperedVerifiedScenario { .. })
        ));
        Ok(())
    }

    #[test]
    fn exact_grid_and_one_day_poisson_tail_accept_equality_only_at_the_limit()
    -> Result<(), Box<dyn Error>> {
        let (verified, schedule, _) = verified_fixture()?;
        let mut cfg = verified.config;
        let days = schedule.len();
        assert_eq!(validate_step_grid_alignment(&cfg, days, 24)?, 24);
        assert!(matches!(
            validate_step_grid_alignment(&cfg, days, 23),
            Err(HindcastError::WorkMemoryBudgetExceeded { .. })
        ));
        // 47 equal binary64 substeps do not multiply back to exactly 24 hours.
        for (k, dt, last, horizon) in [
            (47, 24.0 / 47.0, 24.0 / 47.0, days as f64),
            (24, f64::NAN, 1.0, days as f64),
            (24, 1.0, f64::INFINITY, days as f64),
            (24, 1.0, 1.0, f64::NAN),
            (24, 1.0, 1.0_f64.next_down(), days as f64),
        ] {
            cfg.simulation.total_steps = days as u64 * k;
            cfg.simulation.time_step_hours = dt;
            cfg.simulation.final_step_hours = last;
            cfg.simulation.horizon_days = horizon;
            assert!(matches!(
                validate_step_grid_alignment(&cfg, days, 47),
                Err(HindcastError::StepGridMismatch { .. })
            ));
        }
        // At one expected jump per day P(N > 0) = 1 - exp(-1).
        cfg.exogenous_factors.jump_intensity_per_year = 365.0;
        cfg.exogenous_factors.max_posterior_jump_count = 0;
        let prob = -libm::expm1(-1.0);
        cfg.exogenous_factors.posterior_jump_tail_mass_tol = prob;
        preflight_window_prior_jump_tail(&cfg, schedule.slots())?;
        for tol in [prob.next_down(), 0.0, -1.0, f64::NAN, f64::INFINITY] {
            cfg.exogenous_factors.posterior_jump_tail_mass_tol = tol;
            preflight_window_prior_jump_tail(&cfg, &[])?;
            assert!(
                matches!(preflight_window_prior_jump_tail(&cfg, schedule.slots()), Err(HindcastError::WindowPriorJumpTailExceedsTolerance {window_hours: 24.0, source: ScenarioError::PoissonTailTruncationExceeded { log_tail_mass, max_posterior_jump_count: 0, .. }}) if log_tail_mass == libm::log(prob))
            );
        }
        Ok(())
    }

    #[test]
    fn hindcast_diagnostics_keep_nested_causes_and_path_locations() -> Result<(), Box<dyn Error>> {
        for (error, prefix) in [
            (
                HindcastError::ExAnteCalibration(ScenarioError::InvalidLoaderPolicy),
                "ex-ante calibration verification failed",
            ),
            (
                HindcastError::Dataset(DatasetError::InvalidVerificationPolicy),
                "evaluation dataset verification failed",
            ),
            (
                HindcastError::PathSimulation {
                    path_index: 17,
                    step_index: Some(0),
                    source: SimulationError::InvalidExogenousState { detail: "bad" },
                },
                "hindcast path 17 failed at step 0",
            ),
            (
                HindcastError::PathSimulation {
                    path_index: 17,
                    step_index: None,
                    source: SimulationError::InvalidExogenousState { detail: "bad" },
                },
                "hindcast path 17 failed before step 0",
            ),
        ] {
            let source = error.source().ok_or("missing cause")?;
            assert_eq!(error.to_string(), format!("{prefix}: {source}"));
        }
        Ok(())
    }

    #[test]
    fn streaming_seal_preserves_tags_widths_and_ensemble_order() -> Result<(), HindcastError> {
        let mut h = Sha256Stream::new();
        seal_push_opt_str(&mut h, &None);
        seal_push_opt_u32(&mut h, None);
        seal_push_opt_f64(&mut h, None);
        seal_push_opt_ensemble(&mut h, &None);
        seal_push_opt_str(&mut h, &Some("ab".into()));
        seal_push_opt_u32(&mut h, Some(0x0403_0201));
        seal_push_opt_f64(&mut h, Some(-0.0));
        let sample = EnsembleSummary::from_samples(&[1., 3., 5., 7., 9.], "spread")?;
        seal_push_opt_ensemble(&mut h, &Some(sample));
        let mut bytes = vec![0, 0, 0, 0, 1];
        bytes.extend(2_u64.to_le_bytes());
        bytes.extend(b"ab");
        bytes.extend([1, 1, 2, 3, 4, 1]);
        bytes.extend([0; 8]);
        bytes.push(1);
        bytes.extend(5_u64.to_le_bytes());
        bytes.extend(5_f64.to_le_bytes());
        for q in sample.quantiles {
            bytes.extend(q.to_le_bytes());
        }
        assert_eq!(h.finalize_bytes(), crate::sha256::sha256_bytes(&bytes));
        Ok(())
    }

    #[test]
    fn report_seal_binds_observation_flags_bins_and_both_provenance_records()
    -> Result<(), Box<dyn Error>> {
        let (scenario, schedule, policy) = verified_fixture()?;
        let report = execute_regime2_hindcast(&scenario, &schedule, &policy)?;
        report.verify_untampered()?;
        let mut other = report.clone();
        other.rayon_threads_configured += 1;
        other.verify_untampered()?;
        macro_rules! altered {
            ($r:ident => $($edit:expr),+ $(,)?) => {$( {
                let mut $r = report.clone();
                $edit;
                assert!($r.verify_untampered().is_err(),stringify!($edit));
            } )+};
        }
        altered!(r =>
            r.provenance.policy_sha256 = Some(String::new()),
            r.provenance.target_triple.push('x'),
            r.override_paths_configured = None,
            r.conditioning_provenance.evaluation_table2_sha256.clear(),
            r.conditioning_provenance.schedule_sha256.clear(),
            r.conditioning_provenance.closed_equity_days += 1,
            r.daily[0].ai_market_open ^= true,
            r.daily[0].spot_btc_close_usd.quantiles[2] += 1.,
            r.daily[0].inscription_fee_share = None,
            r.daily[0].cohorts[0].active_hashrate_ehs.sample_count += 1,
            r.completed_epochs[0].epoch_ordinal += 1,
            r.binned_difficulty_ratio.bins[0].upper_inclusive ^= true,
            r.binned_difficulty_ratio.bins[0].conditional_mean = Some(-1.),
            r.binned_cohort_capitulation[0].permanent_insolvency_curve.in_grid_count += 1,
            r.exit_cascade_months[0].combined_exit_btc.point_mean += 1.,
            r.max_usd_conservation_residual += 1.
        );
        Ok(())
    }

    #[test]
    fn retained_records_and_step_budgets_admit_equality_and_reject_one_less()
    -> Result<(), Box<dyn Error>> {
        let (verified, mut schedule, mut policy) = verified_fixture()?;
        let mut config = verified.config.clone();
        let steps = config.simulation.total_steps * 2;
        config.simulation.max_mc_step_evaluations = steps;
        policy.max_retained_path_day_records = 2 * schedule.len();
        execute_conditioned_hindcast_core(&config, schedule.slots(), &policy)?;
        policy.max_retained_path_day_records -= 1;
        assert!(
            matches!(execute_conditioned_hindcast_core(&config,schedule.slots(),&policy),Err(HindcastError::WorkMemoryBudgetExceeded{detail}) if detail.contains("retained path-day"))
        );
        config.simulation.max_mc_step_evaluations -= 1;
        assert!(
            matches!(execute_conditioned_hindcast_core(&config,schedule.slots(),&policy),Err(HindcastError::McStepBudgetExceeded{requested_step_evaluations,max_mc_step_evaluations}) if requested_step_evaluations==steps && max_mc_step_evaluations==steps-1)
        );
        policy.conservation_policy.btc_abs_tol = f64::NAN;
        let cause = policy
            .conservation_policy
            .validate()
            .err()
            .ok_or("expected invalid tolerance")?;
        assert!(
            matches!(validate_policy_scalars(&config,&policy),Err(HindcastError::InvalidExecutionPolicy{detail}) if detail==cause.to_string())
        );
        schedule
            .evaluation_manifest_sha256
            .clone_from(&verified.dataset_manifest.manifest_sha256);
        assert!(
            matches!(execute_regime2_hindcast(&verified,&schedule,&policy),Err(HindcastError::InvalidConditioningSchedule{detail}) if detail.contains("must differ"))
        );
        Ok(())
    }

    #[test]
    fn conditioning_loader_checks_vintage_and_one_day_endpoints() -> Result<(), Box<dyn Error>> {
        let root = Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../../..")
            .canonicalize()?;
        let dp = DatasetVerificationPolicy {
            max_json_depth: 32,
            signaling_share_abs_tol: 1e-6,
        };
        let load = |manifest, origin, end| {
            load_verified_regime2_conditioning_schedule(&root, manifest, &dp, origin, end)
        };
        let eval = "data/empirical-m3-eval-20261206-r2-manifest.json";
        let origin = "2026-02-17T23:59:59Z";
        for (manifest, cutoff, end, reason) in [
            (eval, origin, "2026-02-17", "exceeds end_date_utc"),
            (eval, origin, "2026-12-07", "exceeds evaluation manifest"),
            (eval, "2026-12-06T23:59:59Z", "2026-12-07", "strictly after"),
            (
                "data/synthetic-baseline-manifest.json",
                origin,
                "2026-02-18",
                "dataset_mode=empirical",
            ),
        ] {
            assert!(
                matches!(load(manifest,cutoff,end),Err(HindcastError::InvalidConditioningSchedule{detail}) if detail.contains(reason)),
                "{reason}"
            );
        }
        let schedule = load(eval, origin, "2026-02-18")?;
        assert_eq!(schedule.len(), 1);
        assert_eq!(schedule.start_date_utc(), schedule.end_date_utc());
        assert_eq!(
            (
                schedule.open_equity_sessions(),
                schedule.closed_equity_days()
            ),
            (1, 0)
        );
        assert!(!schedule.is_empty());
        Ok(())
    }

    #[test]
    fn schedule_digests_bind_each_slot_and_separate_provenance_fields() {
        let slots = [
            DailyAiConditioningSlot {
                date_utc: "2026-02-20".into(),
                ai_market_open: true,
                observed_ai_log_return: Some(0.),
            },
            DailyAiConditioningSlot {
                date_utc: "2026-02-21".into(),
                ai_market_open: false,
                observed_ai_log_return: None,
            },
        ];
        let empirical =
            |days: &[DailyAiConditioningSlot]| compute_schedule_sha256("a", "bc", "d", days);
        let base = empirical(&slots);
        let synthetic = compute_synthetic_schedule_sha256(&slots);
        assert_ne!(base, synthetic);
        for (origin, manifest, table) in [
            ("x", "bc", "d"),
            ("a", "x", "d"),
            ("a", "bc", "x"),
            ("ab", "c", "d"),
            ("a", "b", "cd"),
        ] {
            assert_ne!(
                compute_schedule_sha256(origin, manifest, table, &slots),
                base
            );
        }
        let check = |changed: &[DailyAiConditioningSlot]| {
            assert_ne!(empirical(changed), base);
            assert_ne!(compute_synthetic_schedule_sha256(changed), synthetic);
        };
        check(&slots[..1]);
        for i in 0..slots.len() {
            let mut days = slots.clone();
            days[i].date_utc.push('x');
            check(&days);
            let mut days = slots.clone();
            days[i].ai_market_open = !days[i].ai_market_open;
            check(&days);
            let mut days = slots.clone();
            days[i].observed_ai_log_return = if i == 0 { None } else { Some(0.) };
            check(&days);
        }
        let mut days = slots;
        days[0].observed_ai_log_return = Some(-0.);
        check(&days);
        days.swap(0, 1);
        days[1].observed_ai_log_return = Some(0.);
        check(&days);
    }

    #[test]
    fn effective_policy_digest_binds_each_execution_input_but_not_worker_count()
    -> Result<(), Box<dyn Error>> {
        let (verified, schedule, mut policy) = verified_fixture()?;
        policy.policy_sha256 = Some("a".repeat(64));
        policy.expected_experiment_boundary = Some(Regime2ExperimentBoundary {
            expected_calibration_manifest_sha256: verified.dataset_manifest.manifest_sha256,
            expected_evaluation_manifest_sha256: schedule.evaluation_manifest_sha256,
            expected_origin_cutoff_utc: schedule.origin_cutoff_utc,
            expected_start_date_utc: schedule.start_date_utc,
            expected_end_date_utc: schedule.end_date_utc,
        });
        policy.corporate_sale_windows.push(HindcastSaleWindowSpec {
            entity_id: "issuer".into(),
            start_date_utc: "2026-02-19".into(),
            end_date_utc: "2026-02-23".into(),
        });
        let baseline = policy.effective_policy_sha256();
        policy.rayon_threads = 9;
        assert_eq!(baseline, policy.effective_policy_sha256());
        macro_rules! changes {
            ($p:ident, $($edit:expr),+ $(,)?) => { $( {
                let mut $p=policy.clone();
                $edit;
                assert_ne!(baseline,$p.effective_policy_sha256(),"{}",stringify!($edit));
            } )+ };
        }
        changes!(
            p,
            p.override_paths = None,
            p.override_paths = Some(3),
            p.policy_sha256 = None,
            p.policy_sha256 = Some("b".repeat(64)),
            p.max_calibration_cutoff_utc.clear(),
            p.expected_experiment_boundary = None,
            p.expected_experiment_boundary
                .as_mut()
                .unwrap()
                .expected_calibration_manifest_sha256
                .clear(),
            p.expected_experiment_boundary
                .as_mut()
                .unwrap()
                .expected_evaluation_manifest_sha256
                .clear(),
            p.expected_experiment_boundary
                .as_mut()
                .unwrap()
                .expected_origin_cutoff_utc
                .clear(),
            p.expected_experiment_boundary
                .as_mut()
                .unwrap()
                .expected_start_date_utc
                .clear(),
            p.expected_experiment_boundary
                .as_mut()
                .unwrap()
                .expected_end_date_utc
                .clear(),
            p.max_substeps_per_day += 1,
            p.max_completed_epochs_per_path += 1,
            p.max_retained_path_day_records += 1,
            p.max_workspace_bytes -= 1,
            p.conservation_policy.btc_abs_tol = 0.,
            p.conservation_policy.btc_rel_tol = 0.,
            p.conservation_policy.usd_abs_tol = 0.,
            p.conservation_policy.usd_rel_tol = 0.,
            p.ai_pivot_cohort_indices[0] = 0,
            p.pure_play_cohort_indices.swap(0, 2),
            p.corporate_sale_windows.clear(),
            p.corporate_sale_windows[0].entity_id.clear(),
            p.corporate_sale_windows[0].start_date_utc.clear(),
            p.corporate_sale_windows[0].end_date_utc.clear(),
            p.price_bin_grid_policy.lower_bound_usd += 1.,
            p.price_bin_grid_policy.bin_width_usd += 1.,
            p.price_bin_grid_policy.bin_count += 1,
            p.exit_cascade_window_days += 1,
        );
        Ok(())
    }

    #[test]
    fn shifted_comparisons_and_extraction_cross_two_word_boundaries() {
        let mut words = [0; EXACT_SUM_WORDS];
        // 13 * 2^126 spans words one and two, with one low bit and two high bits.
        words[1] = 1 << 62;
        words[2] = 3;
        for (md, want) in [(12, true), (13, true), (14, false), (17, false)] {
            assert_eq!(exact_cmp_ge_shifted(&words, md, 126), want);
        }
        words[1] -= 1;
        assert!(!exact_cmp_ge_shifted(&words, 13, 126));
        words[1] += 2;
        assert!(exact_cmp_ge_shifted(&words, 13, 126));
        words[3] = 0x1234;
        assert_eq!(
            exact_extract_u128_shr(&words, 126),
            (0x1234_u128 << 66) | 13
        );
        assert_eq!(exact_extract_u128_shr(&words, 128), (0x1234_u128 << 64) | 3);
    }

    #[test]
    fn sticky_bit_excludes_the_current_bit_and_zero_extends_past_last_word() {
        let end = EXACT_SUM_WORDS * 64;
        assert!(!exact_any_bit_below(&[0; EXACT_SUM_WORDS], end + 1));
        for i in [0, 1, 62, 63, 64, 65, 127, 128, end - 2, end - 1] {
            let mut words = [0; EXACT_SUM_WORDS];
            words[i / 64] = 1 << (i % 64);
            assert_eq!(exact_get_bit(&words, i), 1);
            assert_eq!(exact_get_bit(&words, i + 1), 0);
            assert!(!exact_any_bit_below(&words, i));
            assert!(exact_any_bit_below(&words, i + 1));
            assert_eq!(exact_extract_u128_shr(&words, i), 1);
            assert_eq!(exact_extract_u128_shr(&words, end), 0);
        }
    }

    #[test]
    fn conservation_tolerances_allow_zero_and_reject_each_invalid_field()
    -> Result<(), Box<dyn Error>> {
        let (verified, _, mut policy) = verified_fixture()?;
        let zero = ConservationTolerancePolicy {
            btc_abs_tol: 0.,
            btc_rel_tol: 0.,
            usd_abs_tol: 0.,
            usd_rel_tol: 0.,
        };
        policy.conservation_policy = zero;
        validate_policy_scalars(&verified.config, &policy)?;
        for bad in [-f64::MIN_POSITIVE, f64::INFINITY, f64::NAN] {
            for tol in [
                ConservationTolerancePolicy {
                    btc_abs_tol: bad,
                    ..zero
                },
                ConservationTolerancePolicy {
                    btc_rel_tol: bad,
                    ..zero
                },
                ConservationTolerancePolicy {
                    usd_abs_tol: bad,
                    ..zero
                },
                ConservationTolerancePolicy {
                    usd_rel_tol: bad,
                    ..zero
                },
            ] {
                policy.conservation_policy = tol;
                assert!(
                    matches!(validate_policy_scalars(&verified.config,&policy),Err(HindcastError::InvalidExecutionPolicy { detail }) if detail.contains("conservation tolerance"))
                );
            }
        }
        Ok(())
    }

    #[test]
    fn closed_weekend_daily_totals_match_individual_hourly_steps() -> Result<(), Box<dyn Error>> {
        let (verified, schedule, policy) = verified_fixture()?;
        let config = &verified.config;
        let weekend = &schedule.slots()[3..5];
        assert!(weekend.iter().all(|slot| !slot.ai_market_open));
        let path =
            run_single_hindcast_path(config, weekend, 24, &policy, 1).map_err(|e| e.source)?;
        let mut state = CoupledPathState::from_scenario(config)?;
        let initial = state.stage0.ai_equity_factor;
        assert_eq!(path.ai_equity_factor, [initial; 2]);
        assert_eq!(path.open_session_equity_spread, [None; 2]);
        for (day, steps) in [(0, 0..24), (1, 24..48)] {
            let mut blocks = 0_u64;
            let mut fees = 0.;
            let mut inscriptions = 0.;
            let mut redemptions = 0.;
            let mut basis = 0.;
            for step in steps {
                let r = advance_coupled_closed_equity_step(
                    config,
                    &mut state,
                    1,
                    step,
                    &policy.conservation_policy,
                )?;
                blocks += u64::from(r.stage1_engine1.blocks_mined);
                fees += r.stage2_engine4.total_fee_revenue_btc;
                inscriptions += r.stage2_engine4.inscription_fee_revenue_btc;
                redemptions += r.stage5_engine5.q_etf_spot_btc;
                basis += r.stage5_engine5.q_basis_btc;
            }
            assert!(blocks > 1 && fees > 0.);
            assert_eq!(path.blocks_mined[day], blocks);
            assert_eq!(path.total_fee_btc[day], fees);
            assert_eq!(path.inscription_fee_btc[day], inscriptions);
            assert_eq!(path.etf_redemption_btc[day], redemptions);
            assert_eq!(path.basis_unwind_btc[day], basis);
            assert_eq!(
                path.spot_btc_close_usd[day],
                state.engine5.spot_btc_price_usd
            );
            if day == 0 {
                let t = &state.engine5.corporate_treasuries[0];
                assert!(t.btc_holdings > 0.0 && t.corporate_equity_usd > 0.0);
                assert!(t.convertible_debt_usd > 0.0 && t.secured_debt_usd > 0.0);
                let gross = t.btc_holdings * state.engine5.spot_btc_price_usd;
                let net = t.convertible_debt_usd + t.secured_debt_usd - t.corporate_cash_usd;
                assert!(t.corporate_cash_usd > 0.0 && net > 0.0);
                assert_eq!(path.corp_gross_mnav[0], t.corporate_equity_usd / gross);
                assert_eq!(path.corp_net_ltv[0], net / gross);
                assert_eq!(path.corp_secured_ltv[0], t.secured_debt_usd / gross);
            }
        }
        Ok(())
    }

    #[test]
    fn monday_spread_uses_previous_open_close_and_all_pure_play_cohorts()
    -> Result<(), Box<dyn Error>> {
        let (verified, schedule, policy) = verified_fixture()?;
        let config = &verified.config;
        let days = &schedule.slots()[2..6];
        let path = run_single_hindcast_path(config, days, 24, &policy, 0).map_err(|e| e.source)?;
        assert!(path.open_session_equity_spread[0].is_some());
        assert_eq!(&path.open_session_equity_spread[1..3], &[None, None]);
        assert_eq!(path.ai_equity_factor[..3], [path.ai_equity_factor[0]; 3]);
        let mut closes = path
            .cohort_equity_index
            .chunks_exact(config.engine2_miners.cohorts.len());
        let friday = closes.next().unwrap();
        let monday = closes.nth(2).unwrap();
        let ret = |i: usize| safe_log_ratio(monday[i], friday[i]);
        let expected = ret(1) - (ret(0) + ret(2) + ret(3)) / 3.;
        assert_ne!(expected, 0.);
        assert_eq!(path.open_session_equity_spread[3], Some(expected));
        Ok(())
    }

    #[test]
    fn path_failures_identify_first_substep_after_closed_days() -> Result<(), Box<dyn Error>> {
        let (verified, schedule, policy) = verified_fixture()?;
        let mut config = verified.config;
        let mut days = schedule.slots()[3..6].to_vec();
        days[2].observed_ai_log_return = None;
        assert!(matches!(
            run_single_hindcast_path(&config, &days, 24, &policy, 1),
            Err(PathFailure {
                path_index: 1,
                step_index: Some(48),
                source: SimulationError::InvalidExogenousState {
                    detail: "open equity session missing observed_ai_log_return"
                }
            })
        ));
        config.simulation.max_step_rng_words = 0;
        for start in [0, 3] {
            assert!(matches!(
                run_single_hindcast_path(&config, &schedule.slots()[start..=start], 24, &policy, 1),
                Err(PathFailure {
                    path_index: 1,
                    step_index: Some(0),
                    source: SimulationError::StepRngWordBudgetExceeded { step_index: 0, .. }
                })
            ));
        }
        Ok(())
    }

    #[test]
    fn schedule_getters_and_provenance_match_verified_fields() -> Result<(), Box<dyn Error>> {
        let (_verified, schedule, _policy) = verified_fixture()?;
        assert!(!schedule.is_empty());
        let mut empty = schedule.clone();
        empty.slots.clear();
        assert!(empty.is_empty());
        assert_eq!(schedule.len(), schedule.slots().len());
        assert_eq!(
            schedule.open_equity_sessions() + schedule.closed_equity_days(),
            schedule.len()
        );
        let prov = schedule.provenance();
        assert_eq!(prov.origin_cutoff_utc, schedule.origin_cutoff_utc());
        assert_eq!(
            prov.evaluation_manifest_path,
            schedule.evaluation_manifest_path()
        );
        assert_eq!(
            prov.evaluation_manifest_sha256,
            schedule.evaluation_manifest_sha256()
        );
        assert_eq!(
            prov.evaluation_table2_path,
            schedule.evaluation_table2_path()
        );
        assert_eq!(
            prov.evaluation_table2_sha256,
            schedule.evaluation_table2_sha256()
        );
        assert_eq!(prov.start_date_utc, schedule.start_date_utc());
        assert_eq!(prov.end_date_utc, schedule.end_date_utc());
        assert_eq!(prov.open_equity_sessions, schedule.open_equity_sessions());
        assert_eq!(prov.closed_equity_days, schedule.closed_equity_days());
        assert_eq!(prov.schedule_sha256, schedule.schedule_sha256());
        assert_eq!(prov.schedule_days, schedule.len());
        assert_eq!(
            prov.evaluation_manifest_path,
            "data/empirical-m3-eval-20261206-r2-manifest.json"
        );
        assert_eq!(
            prov.evaluation_table2_path,
            "data/btc-spot-and-ai-index-daily-2023-2026-r2.json"
        );
        Ok(())
    }

    #[test]
    fn corporate_sale_windows_validate_every_branch_and_single_day_tie()
    -> Result<(), Box<dyn Error>> {
        let (verified, schedule, mut policy) = verified_fixture()?;
        let scenario = &verified.config;
        let entity_id = scenario.engine5_liquidity_cascade.corporate_treasuries[0]
            .entity_id
            .clone();
        let d0 = schedule.slots()[0].date_utc.clone();
        let d1 = schedule.slots()[1].date_utc.clone();
        let spec = |ent: &str, s: &str, e: &str| HindcastSaleWindowSpec {
            entity_id: ent.into(),
            start_date_utc: s.into(),
            end_date_utc: e.into(),
        };

        // Single-day inclusive boundary (start_day == end_day) must pass.
        policy.corporate_sale_windows = vec![spec(&entity_id, &d0, &d0)];
        let ok = resolve_corporate_sale_windows(scenario, schedule.slots(), &policy)?;
        assert_eq!(ok.len(), 1);
        assert_eq!(ok[0].start_day_idx, 0);
        assert_eq!(ok[0].end_day_idx, 0);
        assert_eq!(ok[0].treasury_index, 0);

        let cases = [
            (
                vec![spec("no-such-treasury", &d0, &d0)],
                "unknown corporate treasury",
            ),
            (
                vec![spec(&entity_id, "2026-02-30", &d1)],
                "invalid start_date_utc",
            ),
            (
                vec![spec(&entity_id, &d0, "2026-13-01")],
                "invalid end_date_utc",
            ),
            (vec![spec(&entity_id, &d1, &d0)], "> end_date_utc"),
            (
                vec![spec(&entity_id, "2020-01-01", &d0)],
                "start_date_utc `2020-01-01` is outside",
            ),
            (
                vec![spec(&entity_id, &d0, "2099-01-01")],
                "end_date_utc `2099-01-01` is outside",
            ),
            (
                vec![spec(&entity_id, &d0, &d1), spec(&entity_id, &d0, &d1)],
                "duplicate corporate sale window",
            ),
        ];
        for (windows, needle) in cases {
            policy.corporate_sale_windows = windows;
            let err = resolve_corporate_sale_windows(scenario, schedule.slots(), &policy)
                .err()
                .ok_or(needle)?;
            assert!(
                matches!(&err, HindcastError::InvalidExecutionPolicy { detail } if detail.contains(needle)),
                "expected `{needle}`, got {err}"
            );
        }
        Ok(())
    }

    #[test]
    fn synthetic_conditioned_hindcast_smoke_binds_provenance_and_schedule()
    -> Result<(), Box<dyn Error>> {
        let (mut verified, schedule, mut policy) = verified_fixture()?;
        verified.config.simulation.total_steps = 6 * 24;
        verified.config.simulation.horizon_days = 6.0;
        policy.override_paths = Some(1);
        let schedule = &schedule.slots()[..6];
        policy.max_workspace_bytes =
            estimate_hindcast_workspace_bytes(&verified.config, schedule.len(), 24, 1, &policy)?;
        let report = execute_synthetic_conditioned_hindcast(&verified.config, schedule, &policy)?;
        assert_eq!(report.paths_executed, 1);
        assert_eq!(report.scenario_id, verified.config.scenario_id);
        assert_eq!(report.provenance.scenario_id, verified.config.scenario_id);
        assert_eq!(
            report.provenance.effective_policy_sha256,
            policy.effective_policy_sha256()
        );
        assert_eq!(
            report.provenance.synthetic_schedule_sha256,
            compute_synthetic_schedule_sha256(schedule)
        );
        assert_eq!(report.provenance.override_paths_configured, Some(1));
        assert_eq!(report.daily.len(), schedule.len());
        assert_eq!(
            report.total_steps_per_path,
            (schedule.len() as u64) * u64::from(report.steps_per_day)
        );
        for (day, slot) in report.daily.iter().zip(schedule) {
            assert_eq!(day.date_utc, slot.date_utc);
            assert_eq!(day.ai_market_open, slot.ai_market_open);
            assert!(day.total_fee_btc.point_mean > 0.0);
            assert_eq!(
                day.inscription_fee_share.ok_or("missing share")?.point_mean,
                day.inscription_fee_btc.point_mean / day.total_fee_btc.point_mean
            );
            assert!(day.governance.hhi_entity_lb.is_some());
            let firm = &day.corporate_treasuries[0];
            assert!(firm.gross_mnav.point_mean > 0.0);
            assert_eq!(firm.wiped_out_fraction, 0.0);
        }
        let mut alt = schedule.to_vec();
        alt[0].observed_ai_log_return = Some(alt[0].observed_ai_log_return.ok_or("open")? + 0.01);
        assert_ne!(
            report.provenance.synthetic_schedule_sha256,
            compute_synthetic_schedule_sha256(&alt)
        );
        alt[0] = schedule[0].clone();
        alt[3].observed_ai_log_return = Some(0.0);
        assert_ne!(
            report.provenance.synthetic_schedule_sha256,
            compute_synthetic_schedule_sha256(&alt)
        );
        policy.max_workspace_bytes -= 1;
        assert!(matches!(
            execute_synthetic_conditioned_hindcast(&verified.config, schedule, &policy),
            Err(HindcastError::WorkMemoryBudgetExceeded { .. })
        ));
        Ok(())
    }

    #[test]
    fn schedule_rejects_bad_dates_gaps_and_inconsistent_session_data() -> Result<(), HindcastError>
    {
        let slot = |date: &str, open, observation| DailyAiConditioningSlot {
            date_utc: date.into(),
            ai_market_open: open,
            observed_ai_log_return: observation,
        };
        let first = slot("2026-02-20", true, Some(0.0));
        validate_conditioning_schedule(std::slice::from_ref(&first))?;
        assert!(
            matches!(validate_conditioning_schedule(&[]),Err(HindcastError::InvalidConditioningSchedule{detail}) if detail.contains("empty"))
        );
        for (open, value, reason) in [
            (true, Some(f64::NAN), "non-finite"),
            (true, Some(f64::INFINITY), "non-finite"),
            (true, None, "missing"),
            (false, Some(0.0), "must not carry"),
        ] {
            assert!(
                matches!(validate_conditioning_schedule(&[first.clone(),slot("2026-02-21",open,value)]), Err(HindcastError::InvalidConditioningSchedule{detail}) if detail.contains(reason) && detail.contains("slot 1"))
            );
        }
        let error =
            validate_conditioning_schedule(&[first.clone(), slot("2026-02-30", false, None)])
                .unwrap_err();
        assert!(matches!(
            error
                .source()
                .and_then(|e| e.downcast_ref::<CadenceError>()),
            Some(CadenceError::InvalidUtcDate { index: 1 })
        ));
        assert!(matches!(
            validate_conditioning_schedule(&[first, slot("2026-02-22", false, None)]),
            Err(HindcastError::Cadence(_))
        ));
        Ok(())
    }

    #[test]
    fn path_fractions_use_all_executed_paths() {
        assert_eq!(path_fraction(0, 4), 0.0);
        assert_eq!(path_fraction(1, 4), 0.25);
        assert_eq!(path_fraction(4, 4), 1.0);
    }

    #[test]
    fn epoch_completion_counts_duration_and_difficulty_samples() -> Result<(), Box<dyn Error>> {
        let (verified, schedule, mut policy) = verified_fixture()?;
        let mut cfg = verified.config;
        cfg.simulation.horizon_days = 2.0;
        cfg.simulation.total_steps = 48;
        policy.override_paths = Some(16);
        let report = execute_synthetic_conditioned_hindcast(&cfg, &schedule.slots()[..2], &policy)?;
        assert_eq!(report.paths_executed, 16);
        assert!(!report.completed_epochs.is_empty());
        for epoch in report.completed_epochs {
            let count = epoch.realized_epoch_seconds.sample_count;
            assert_eq!(count, epoch.new_difficulty.sample_count);
            assert_eq!(epoch.completion_fraction, count as f64 / 16.0);
        }
        Ok(())
    }

    #[test]
    fn epoch_capacity_stops_at_first_unretainable_retarget() -> Result<(), Box<dyn Error>> {
        let (verified, schedule, mut policy) = verified_fixture()?;
        let slots = &schedule.slots()[..32];
        let path = run_single_hindcast_path(&verified.config, slots, 24, &policy, 0)
            .map_err(|e| e.source)?;
        assert!(path.completed_epochs.len() >= 2);
        let mut previous = None;
        for limit in [0, 1] {
            policy.max_completed_epochs_per_path = limit;
            let failure = run_single_hindcast_path(&verified.config, slots, 24, &policy, 0)
                .err()
                .ok_or("expected epoch cap")?;
            assert!(matches!(
                failure.source,
                SimulationError::InvalidExogenousState {
                    detail: "completed epochs exceeded preflight capacity bound"
                }
            ));
            assert!(failure.step_index > previous);
            previous = failure.step_index;
        }
        Ok(())
    }

    #[test]
    fn two_day_hindcast_keeps_cohort_treasury_and_basis_windows_aligned()
    -> Result<(), Box<dyn Error>> {
        let (verified, schedule, mut policy) = verified_fixture()?;
        let mut cfg = verified.config;
        let days = &schedule.slots()[..2];
        cfg.simulation.horizon_days = 2.0;
        cfg.simulation.total_steps = 2;
        cfg.simulation.time_step_hours = 24.0;
        cfg.simulation.final_step_hours = 24.0;
        policy.override_paths = Some(2);
        policy.pure_play_cohort_indices = vec![0];
        policy.exit_cascade_window_days = 1;
        policy.price_bin_grid_policy = PriceBinGridPolicy {
            lower_bound_usd: 0.0,
            bin_width_usd: 1_000_000.0,
            bin_count: 1,
        };

        // Keep both fleets inside the dispatch hysteresis band. Only the first
        // exhausts its cash on day two, changing both its active and solvent flags.
        let cohorts = &mut cfg.engine2_miners.cohorts;
        cohorts.truncate(2);
        for (c, installed) in cohorts.iter_mut().zip([200.0, 80.0]) {
            c.installed_hashrate_ehs = installed;
            c.initial_active_fraction = 0.5;
            c.curtailment_credit_usd_per_mwh = 1.0;
            c.restart_hysteresis_usd_per_mwh = 1_000.0;
        }
        let first = &mut cohorts[0];
        first.initial_cash_usd = 150_000_000.0;
        first.fixed_opex_usd_per_day = 100_000_000.0;
        first.initial_btc_treasury = 0.0;
        first.operating_btc_liquidation_fraction = 1.0;
        first.max_revolver_debt_usd = 0.0;

        let cascade = &mut cfg.engine5_liquidity_cascade;
        cascade.initial_futures_basis_annual_pct = 1.0;
        cascade.equilibrium_futures_basis_annual_pct = 1.0;
        cascade.basis_return_sensitivity_pct = 0.0;
        cascade.basis_hurdle_annual_pct = 2.0;
        cascade.basis_unwind_btc_per_annual_pct = 10.0;
        let mut second = cascade.corporate_treasuries[0].clone();
        second.entity_id = String::from("second-treasury");
        second.btc_holdings = 10.0;
        second.secured_debt_usd = 10_000_000.0;
        second.secured_ltv_liquidation_threshold = 0.5;
        second.forced_sale_rate_per_day = libm::log(2.0);
        policy.corporate_sale_windows.push(HindcastSaleWindowSpec {
            entity_id: second.entity_id.clone(),
            start_date_utc: days[1].date_utc.clone(),
            end_date_utc: days[1].date_utc.clone(),
        });
        cascade.corporate_treasuries.push(second);

        let r = execute_synthetic_conditioned_hindcast(&cfg, days, &policy)?;
        assert_eq!(r.paths_executed, 2);
        assert_eq!(r.daily.len(), 2);
        assert_eq!(r.exit_cascade_months.len(), 2);
        for (d, (day, window)) in r.daily.iter().zip(&r.exit_cascade_months).enumerate() {
            assert_eq!(
                day.cohorts[0].active_hashrate_ehs.point_mean,
                [100.0, 0.0][d]
            );
            assert_eq!(day.cohorts[1].active_hashrate_ehs.point_mean, 40.0);
            assert_eq!(
                day.corporate_treasuries[1].btc_sold.point_mean,
                [5.0, 2.5][d]
            );
            assert_eq!(day.basis_unwind_btc.point_mean, 10.0);
            assert_eq!(window.basis_unwind_btc.point_mean, 10.0);
            assert_eq!(
                window.combined_exit_btc.point_mean,
                window.etf_redemption_btc.point_mean + window.basis_unwind_btc.point_mean
            );
        }
        assert_eq!(r.corporate_sale_windows[0].btc_sold.point_mean, 2.5);
        for (curve, inactive) in r.binned_cohort_capitulation.iter().zip([0.75, 0.5]) {
            assert_eq!(
                curve.inactive_hashrate_fraction_curve.bins[0].conditional_mean,
                Some(inactive)
            );
        }
        Ok(())
    }

    #[test]
    fn synthetic_zero_fee_capacity_and_collateral_keep_distinct_denominators()
    -> Result<(), Box<dyn Error>> {
        let (verified, schedule, mut policy) = verified_fixture()?;
        let mut cfg = verified.config;
        cfg.simulation.horizon_days = 1.0;
        cfg.simulation.total_steps = 1;
        cfg.simulation.time_step_hours = 24.0;
        cfg.simulation.final_step_hours = 24.0;
        policy.override_paths = Some(1);
        let fees = &mut cfg.engine4_fee_thermostat;
        fees.initial_monetary_backlog_wu = 0.0;
        fees.initial_inscription_backlog_wu = 0.0;
        fees.base_monetary_arrival_tx_per_sec = 0.0;
        fees.base_inscription_arrival_tx_per_sec = 0.0;
        let installed = cfg.engine2_miners.cohorts[0].installed_hashrate_ehs;
        cfg.engine2_miners.cohorts[0].installed_hashrate_ehs = 0.0;
        let firm = &mut cfg.engine5_liquidity_cascade.corporate_treasuries[0];
        firm.btc_holdings = 10.0;
        firm.secured_debt_usd = 10_000_000.0;
        firm.convertible_debt_usd = 0.0;
        firm.initial_corporate_cash_usd = 0.0;
        firm.secured_ltv_liquidation_threshold = 0.5;
        firm.forced_sale_rate_per_day = 1000.0;
        let day = &schedule.slots()[3];
        policy.corporate_sale_windows.push(HindcastSaleWindowSpec {
            entity_id: firm.entity_id.clone(),
            start_date_utc: day.date_utc.clone(),
            end_date_utc: day.date_utc.clone(),
        });
        assert!(matches!(
            execute_synthetic_conditioned_hindcast(&cfg, std::slice::from_ref(day), &policy),
            Err(HindcastError::PathSimulation {
                step_index: None,
                source: SimulationError::InvalidMinerState { .. },
                ..
            })
        ));
        cfg.engine2_miners.cohorts[0].installed_hashrate_ehs = installed;
        let r = execute_synthetic_conditioned_hindcast(&cfg, std::slice::from_ref(day), &policy)?;
        let d = &r.daily[0];
        let mut means = r
            .binned_difficulty_ratio
            .bins
            .iter()
            .filter_map(|b| b.conditional_mean);
        assert_eq!(
            means.next(),
            Some(d.difficulty_close.point_mean / cfg.engine1_daa.initial_difficulty)
        );
        assert_eq!(means.next(), None);
        assert_eq!(d.total_fee_btc.point_mean, 0.0);
        assert!(d.inscription_fee_share.is_none());
        assert_eq!(r.corporate_sale_windows[0].btc_sold.point_mean, 10.0);
        let t = &d.corporate_treasuries[0];
        assert_eq!(
            [
                t.gross_mnav.point_mean,
                t.net_ltv.point_mean,
                t.secured_ltv.point_mean
            ],
            [0.0; 3]
        );
        let curve = &r.binned_cohort_capitulation[0].inactive_hashrate_fraction_curve;
        assert_eq!(curve.in_grid_count, 1);
        assert_eq!(
            curve.bins.iter().find_map(|b| b.conditional_mean),
            Some(1.0 - d.cohorts[0].active_hashrate_ehs.point_mean / installed)
        );
        Ok(())
    }
}
