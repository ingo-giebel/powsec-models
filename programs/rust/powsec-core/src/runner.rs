//! Deterministic parallel Monte Carlo runner and run-receipt encoder (`CONCEPT.md` §§3.1–3.2;
//! `PSM-REQ-002`, `PSM-REQ-008`; Gate `M2.4`).
//!
//! The runner evaluates $M$ independent trajectories of the six-stage coupled orchestrator on a
//! `rayon` thread pool. Every trajectory $m$ derives its `ChaCha20Rng` streams solely from the
//! `(path, stage, step)` key $K_{m,s,n}$, each worker writes only the preallocated slot of its own
//! path index, and every cross-path reduction runs afterwards on the calling thread in strictly
//! ascending path order. The resulting [`MonteCarloRunReceipt`] therefore does not depend on the
//! number of worker threads or on their scheduling, apart from the recorded
//! `rayon_threads_configured` value itself.
//!
//! All execution parameters arrive through the caller-supplied [`MonteCarloExecutionPolicy`] and
//! the verified scenario configuration; this module has no `Default` constructors and no
//! hard-coded tuning literals (`PSM-REQ-002`).

use core::fmt;
use std::collections::BTreeMap;

use rayon::iter::{IndexedParallelIterator, IntoParallelRefMutIterator, ParallelIterator};

use crate::RunProvenance;
use crate::orchestrator::{
    ConservationTolerancePolicy, PathSimulationFailure, PathTrajectorySummary,
    simulate_single_path_detailed,
};
use crate::rng::SimulationError;
use crate::scenario::{ScenarioConfig, VerifiedScenario};
use crate::wire_json::{WireJsonError, WireJsonNumber, WireJsonValue};

/// Result slot of one Monte Carlo trajectory, written by exactly one worker.
type PathSlot = Option<Result<PathTrajectorySummary, PathSimulationFailure>>;

/// Typed errors returned by Monte Carlo execution and run-receipt encoding (`ENG-019`).
#[non_exhaustive]
#[derive(Debug, Clone, PartialEq)]
pub enum RunnerError {
    /// Caller-supplied [`MonteCarloExecutionPolicy`] violated a policy precondition.
    InvalidExecutionPolicy {
        /// Static description of the violated policy precondition.
        detail: &'static str,
    },
    /// The resolved Monte Carlo path count $M$ was zero.
    ZeroPathsRequested,
    /// The resolved per-path step count was zero.
    ZeroStepsRequested,
    /// The resolved `paths * steps` evaluation count overflowed `u64` or exceeded the scenario
    /// ceiling `simulation.max_mc_step_evaluations`.
    McStepBudgetExceeded {
        /// Requested `paths * steps` evaluation count (`u64::MAX` when the product overflowed).
        requested_step_evaluations: u64,
        /// Configured `simulation.max_mc_step_evaluations` ceiling.
        max_mc_step_evaluations: u64,
    },
    /// Construction of the dedicated `rayon` thread pool failed.
    ThreadPoolBuild {
        /// Rendered message of the underlying thread-pool construction error.
        detail: String,
    },
    /// The lowest-index failing trajectory returned a simulation error.
    PathSimulation {
        /// Zero-based trajectory index.
        path_index: u64,
        /// Zero-based step, or `None` if the path failed during initialization.
        step_index: Option<u64>,
        /// Original simulation error.
        source: SimulationError,
    },
    /// A simulation error outside trajectory execution, such as a policy validation error.
    Simulation(SimulationError),
    /// Run-receipt JSON encoding rejected a non-finite or out-of-range value.
    JsonEncode(WireJsonError),
}

impl fmt::Display for RunnerError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::InvalidExecutionPolicy { detail } => {
                write!(f, "Invalid Monte Carlo execution policy: {detail}.")
            }
            Self::ZeroPathsRequested => {
                f.write_str("Monte Carlo execution requires at least one path.")
            }
            Self::ZeroStepsRequested => {
                f.write_str("Monte Carlo execution requires at least one step per path.")
            }
            Self::McStepBudgetExceeded {
                requested_step_evaluations,
                max_mc_step_evaluations,
            } => write!(
                f,
                "Monte Carlo step evaluations ({requested_step_evaluations}) exceed max_mc_step_evaluations ({max_mc_step_evaluations})."
            ),
            Self::ThreadPoolBuild { detail } => {
                write!(
                    f,
                    "Dedicated Rayon thread pool construction failed: {detail}"
                )
            }
            Self::PathSimulation {
                path_index,
                step_index,
                source,
            } => {
                write!(f, "Monte Carlo path {path_index} failed ")?;
                match step_index {
                    Some(step) => write!(f, "at step {step}: {source}"),
                    None => write!(f, "before step 0: {source}"),
                }
            }
            Self::Simulation(err) => write!(f, "Monte Carlo path simulation failed: {err}"),
            Self::JsonEncode(err) => write!(f, "Monte Carlo receipt JSON encoding failed: {err}"),
        }
    }
}

impl std::error::Error for RunnerError {
    fn source(&self) -> Option<&(dyn std::error::Error + 'static)> {
        match self {
            Self::PathSimulation { source, .. } | Self::Simulation(source) => Some(source),
            Self::JsonEncode(err) => Some(err),
            Self::InvalidExecutionPolicy { .. }
            | Self::ZeroPathsRequested
            | Self::ZeroStepsRequested
            | Self::McStepBudgetExceeded { .. }
            | Self::ThreadPoolBuild { .. } => None,
        }
    }
}

impl From<SimulationError> for RunnerError {
    fn from(value: SimulationError) -> Self {
        Self::Simulation(value)
    }
}

impl From<WireJsonError> for RunnerError {
    fn from(value: WireJsonError) -> Self {
        Self::JsonEncode(value)
    }
}

/// Caller-supplied Monte Carlo execution policy (`PSM-REQ-002`; no `Default` implementation).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct MonteCarloExecutionPolicy {
    /// Worker thread count: `0` runs on the ambient `rayon` pool (the global pool unless the
    /// caller already executes inside another pool), `>= 1` builds a dedicated pool with exactly
    /// that many threads for this run.
    pub rayon_threads: usize,
    /// Path count override: `None` uses `simulation.monte_carlo_paths`; `Some(0)` is rejected.
    pub override_paths: Option<u32>,
    /// Per-path step cap: `None` uses `simulation.total_steps`; `Some(0)` is rejected; `Some(cap)`
    /// executes `cap.min(total_steps)` steps.
    pub override_max_steps: Option<u64>,
    /// Conservation tolerance policy verified on every step of every path.
    pub conservation_policy: ConservationTolerancePolicy,
}

impl MonteCarloExecutionPolicy {
    /// Validates the caller-supplied conservation tolerances of this policy.
    ///
    /// Path and step overrides are resolved against the scenario by [`execute_monte_carlo`],
    /// because their validity depends on the scenario evaluation budget.
    ///
    /// # Errors
    ///
    /// Returns [`RunnerError::InvalidExecutionPolicy`] if any conservation tolerance is negative
    /// or non-finite.
    pub fn validate(&self) -> Result<(), RunnerError> {
        self.conservation_policy
            .validate()
            .map_err(|err| match err {
                SimulationError::ConservationViolation { detail, .. } => {
                    RunnerError::InvalidExecutionPolicy { detail }
                }
                other => RunnerError::Simulation(other),
            })
    }
}

/// Cross-path Monte Carlo aggregate reduced in strictly ascending path order (`CONCEPT.md` §3.2).
///
/// Every mean divides the left-to-right sum over paths `0 .. M - 1` by $M$; every rate divides
/// its count by $M$.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct MonteCarloAggregateSummary {
    /// Number of executed trajectories $M \ge 1$.
    pub executed_paths: u32,
    /// Number of steps executed on every trajectory.
    pub steps_per_path: u64,
    /// Total step evaluations `executed_paths * steps_per_path`.
    pub total_step_evaluations: u64,
    /// Number of paths whose minimum active-to-initial hashrate ratio fell below
    /// `sobol_critical_hashrate_fraction`.
    pub hashrate_survival_exceedance_count: u32,
    /// Fraction of paths counted in `hashrate_survival_exceedance_count`.
    pub hashrate_survival_exceedance_rate: f64,
    /// Mean over paths of $\min_t (H_t / H_0)$.
    pub mean_min_active_hashrate_fraction: f64,
    /// Minimum over paths of $\min_t (H_t / H_0)$.
    pub min_active_hashrate_fraction: f64,
    /// Mean terminal committed active fleet hashrate (`EH/s`).
    pub mean_terminal_active_hashrate_ehs: f64,
    /// Mean over paths of the peak epoch duration (seconds).
    pub mean_peak_epoch_duration_seconds: f64,
    /// Maximum over paths of the peak epoch duration (seconds).
    pub max_peak_epoch_duration_seconds: f64,
    /// Mean over paths of the maximum closing log-price drawdown.
    pub mean_max_log_price_drawdown: f64,
    /// Maximum over paths of the maximum closing log-price drawdown.
    pub max_log_price_drawdown: f64,
    /// Maximum over paths of the log-price drawdown including intra-step excursions.
    pub max_intrastep_exogenous_log_drawdown: f64,
    /// Mean terminal closing spot BTC price (`USD/BTC`).
    pub mean_terminal_spot_btc_price_usd: f64,
    /// Number of paths that ended with the soft fork activated.
    pub soft_fork_activation_count: u32,
    /// Fraction of paths counted in `soft_fork_activation_count`.
    pub soft_fork_activation_rate: f64,
    /// Number of paths that ended with at least one permanently insolvent miner cohort.
    pub any_cohort_insolvency_count: u32,
    /// Fraction of paths counted in `any_cohort_insolvency_count`.
    pub any_cohort_insolvency_rate: f64,
    /// Paths ending with at least one corporate equity wipeout, counted once per path.
    pub corporate_equity_wipeout_count: u32,
    /// Fraction of executed paths with a corporate equity wipeout.
    pub corporate_equity_wipeout_rate: f64,
    /// Worst BTC conservation residual over all paths and steps (`BTC`).
    pub worst_btc_conservation_residual: f64,
    /// Worst OTC buffer conservation residual over all paths and steps (`BTC`).
    pub worst_otc_conservation_residual: f64,
    /// Worst USD cash/debt conservation residual over all paths and steps (`USD`).
    pub worst_usd_conservation_residual: f64,
}

impl MonteCarloAggregateSummary {
    /// Encodes this aggregate as a deterministic RFC 8259 JSON object keyed by field name.
    ///
    /// # Errors
    ///
    /// Returns [`RunnerError::JsonEncode`] if any floating-point field is `NaN` or infinite.
    pub fn to_wire_json(&self) -> Result<WireJsonValue, RunnerError> {
        let integers = [
            ("executed_paths", u64::from(self.executed_paths)),
            ("steps_per_path", self.steps_per_path),
            ("total_step_evaluations", self.total_step_evaluations),
            (
                "hashrate_survival_exceedance_count",
                u64::from(self.hashrate_survival_exceedance_count),
            ),
            (
                "soft_fork_activation_count",
                u64::from(self.soft_fork_activation_count),
            ),
            (
                "any_cohort_insolvency_count",
                u64::from(self.any_cohort_insolvency_count),
            ),
            (
                "corporate_equity_wipeout_count",
                u64::from(self.corporate_equity_wipeout_count),
            ),
        ];
        let floats = [
            (
                "hashrate_survival_exceedance_rate",
                self.hashrate_survival_exceedance_rate,
            ),
            (
                "mean_min_active_hashrate_fraction",
                self.mean_min_active_hashrate_fraction,
            ),
            (
                "min_active_hashrate_fraction",
                self.min_active_hashrate_fraction,
            ),
            (
                "mean_terminal_active_hashrate_ehs",
                self.mean_terminal_active_hashrate_ehs,
            ),
            (
                "mean_peak_epoch_duration_seconds",
                self.mean_peak_epoch_duration_seconds,
            ),
            (
                "max_peak_epoch_duration_seconds",
                self.max_peak_epoch_duration_seconds,
            ),
            (
                "mean_max_log_price_drawdown",
                self.mean_max_log_price_drawdown,
            ),
            ("max_log_price_drawdown", self.max_log_price_drawdown),
            (
                "max_intrastep_exogenous_log_drawdown",
                self.max_intrastep_exogenous_log_drawdown,
            ),
            (
                "mean_terminal_spot_btc_price_usd",
                self.mean_terminal_spot_btc_price_usd,
            ),
            ("soft_fork_activation_rate", self.soft_fork_activation_rate),
            (
                "any_cohort_insolvency_rate",
                self.any_cohort_insolvency_rate,
            ),
            (
                "corporate_equity_wipeout_rate",
                self.corporate_equity_wipeout_rate,
            ),
            (
                "worst_btc_conservation_residual",
                self.worst_btc_conservation_residual,
            ),
            (
                "worst_otc_conservation_residual",
                self.worst_otc_conservation_residual,
            ),
            (
                "worst_usd_conservation_residual",
                self.worst_usd_conservation_residual,
            ),
        ];
        let mut map = BTreeMap::new();
        for (key, value) in integers {
            map.insert(String::from(key), json_u64(value));
        }
        for (key, value) in floats {
            map.insert(String::from(key), WireJsonValue::float_finite(value)?);
        }
        Ok(WireJsonValue::Object(map))
    }
}

/// Complete Monte Carlo run receipt: provenance, aggregate, and per-path scalar summaries
/// (`CONCEPT.md` §3.1, `PSM-REQ-008`).
#[derive(Debug, Clone, PartialEq)]
pub struct MonteCarloRunReceipt {
    /// Cryptographic and build provenance of the executed scenario.
    pub provenance: RunProvenance,
    /// Caller-configured `rayon_threads` policy value (`0` = ambient pool). This is the only
    /// receipt field that varies with the worker thread count.
    pub rayon_threads_configured: usize,
    /// Cross-path aggregate reduced in ascending path order.
    pub aggregate: MonteCarloAggregateSummary,
    /// Per-path scalar summaries; entry `m` holds the trajectory with `path_index == m`.
    pub path_summaries: Vec<PathTrajectorySummary>,
}

impl MonteCarloRunReceipt {
    /// Encodes this receipt as a deterministic RFC 8259 JSON object with the members
    /// `"receipt_kind": "monte_carlo"`, `"provenance"`, `"rayon_threads_configured"`,
    /// `"aggregate"`, and, when `include_paths` is `true`, a `"paths"` array holding one object
    /// per trajectory in ascending path order.
    ///
    /// # Errors
    ///
    /// Returns [`RunnerError::JsonEncode`] if any floating-point value is `NaN` or infinite or if
    /// a platform-width count does not fit `u64`.
    pub fn to_wire_json(&self, include_paths: bool) -> Result<WireJsonValue, RunnerError> {
        let mut map = BTreeMap::new();
        map.insert(
            String::from("receipt_kind"),
            WireJsonValue::String(String::from("monte_carlo")),
        );
        map.insert(String::from("provenance"), self.provenance.to_wire_json());
        map.insert(
            String::from("rayon_threads_configured"),
            json_usize(self.rayon_threads_configured)?,
        );
        map.insert(String::from("aggregate"), self.aggregate.to_wire_json()?);
        if include_paths {
            let mut paths = Vec::with_capacity(self.path_summaries.len());
            for summary in &self.path_summaries {
                paths.push(path_summary_to_wire_json(summary)?);
            }
            map.insert(String::from("paths"), WireJsonValue::Array(paths));
        }
        Ok(WireJsonValue::Object(map))
    }

    /// Formats this receipt as deterministic two-space-indented JSON with a trailing newline.
    ///
    /// # Errors
    ///
    /// Returns [`RunnerError::JsonEncode`] under the conditions of [`Self::to_wire_json`].
    pub fn to_pretty_json(&self, include_paths: bool) -> Result<String, RunnerError> {
        Ok(self.to_wire_json(include_paths)?.to_pretty_json()?)
    }
}

fn json_u64(value: u64) -> WireJsonValue {
    WireJsonValue::Number(WireJsonNumber::UnsignedInt(value))
}

fn json_usize(value: usize) -> Result<WireJsonValue, WireJsonError> {
    u64::try_from(value)
        .map(json_u64)
        .map_err(|_| WireJsonError::IntegerOutOfRange)
}

/// Encodes one per-path summary as a JSON object keyed by field name.
fn path_summary_to_wire_json(
    summary: &PathTrajectorySummary,
) -> Result<WireJsonValue, WireJsonError> {
    let integers = [
        ("path_index", summary.path_index),
        ("steps_executed", summary.steps_executed),
        ("completed_epochs_count", summary.completed_epochs_count),
        ("total_blocks_mined", summary.total_blocks_mined),
    ];
    let floats = [
        (
            "initial_active_hashrate_ehs",
            summary.initial_active_hashrate_ehs,
        ),
        (
            "terminal_active_hashrate_ehs",
            summary.terminal_active_hashrate_ehs,
        ),
        ("min_active_hashrate_ehs", summary.min_active_hashrate_ehs),
        (
            "min_active_hashrate_fraction",
            summary.min_active_hashrate_fraction,
        ),
        (
            "peak_epoch_duration_seconds",
            summary.peak_epoch_duration_seconds,
        ),
        ("initial_log_btc_price", summary.initial_log_btc_price),
        ("terminal_log_btc_price", summary.terminal_log_btc_price),
        (
            "terminal_spot_btc_price_usd",
            summary.terminal_spot_btc_price_usd,
        ),
        ("peak_log_btc_price", summary.peak_log_btc_price),
        ("max_log_price_drawdown", summary.max_log_price_drawdown),
        (
            "max_intrastep_exogenous_log_drawdown",
            summary.max_intrastep_exogenous_log_drawdown,
        ),
        ("total_fee_revenue_btc", summary.total_fee_revenue_btc),
        (
            "max_btc_conservation_residual",
            summary.max_btc_conservation_residual,
        ),
        (
            "max_otc_conservation_residual",
            summary.max_otc_conservation_residual,
        ),
        (
            "max_usd_conservation_residual",
            summary.max_usd_conservation_residual,
        ),
    ];
    let booleans = [
        (
            "hashrate_survival_exceeded",
            summary.hashrate_survival_exceeded,
        ),
        ("soft_fork_activated", summary.soft_fork_activated),
    ];
    let mut map = BTreeMap::new();
    for (key, value) in integers {
        map.insert(String::from(key), json_u64(value));
    }
    for (key, value) in floats {
        map.insert(String::from(key), WireJsonValue::float_finite(value)?);
    }
    for (key, value) in booleans {
        map.insert(String::from(key), WireJsonValue::Bool(value));
    }
    map.insert(
        String::from("permanently_insolvent_cohorts"),
        json_usize(summary.permanently_insolvent_cohorts)?,
    );
    map.insert(
        String::from("wiped_out_corporate_treasuries"),
        json_usize(summary.wiped_out_corporate_treasuries)?,
    );
    let max_completed_epoch = match summary.max_completed_epoch_duration_seconds {
        Some(seconds) => WireJsonValue::float_finite(seconds)?,
        None => WireJsonValue::Null,
    };
    map.insert(
        String::from("max_completed_epoch_duration_seconds"),
        max_completed_epoch,
    );
    Ok(WireJsonValue::Object(map))
}

/// Simulates trajectory `path_index` and keeps only its scalar summary, dropping the full Markov
/// state inside the calling worker.
fn simulate_path_summary(
    config: &ScenarioConfig,
    path_index: u64,
    steps_per_path: u64,
    conservation_policy: &ConservationTolerancePolicy,
) -> Result<PathTrajectorySummary, PathSimulationFailure> {
    simulate_single_path_detailed(
        config,
        path_index,
        Some(steps_per_path),
        conservation_policy,
    )
    .map(|(final_state, summary)| {
        drop(final_state);
        summary
    })
}

fn run_in_rayon_pool<T, F>(rayon_threads: usize, op: F) -> Result<T, RunnerError>
where
    T: Send,
    F: FnOnce() -> T + Send,
{
    if rayon_threads == 0 {
        Ok(op())
    } else {
        let pool = rayon::ThreadPoolBuilder::new()
            .num_threads(rayon_threads)
            .build()
            .map_err(|err| RunnerError::ThreadPoolBuild {
                detail: err.to_string(),
            })?;
        Ok(pool.install(op))
    }
}
/// Evaluates paths `0 .. executed_paths - 1` on the current `rayon` pool, writing slot `m` from
/// the worker that simulated path `m`.
fn fill_slots_in_parallel(
    slots: &mut [PathSlot],
    executed_paths: u32,
    config: &ScenarioConfig,
    steps_per_path: u64,
    conservation_policy: &ConservationTolerancePolicy,
) {
    slots
        .par_iter_mut()
        .zip(0..executed_paths)
        .for_each(|(slot, path)| {
            *slot = Some(simulate_path_summary(
                config,
                u64::from(path),
                steps_per_path,
                conservation_policy,
            ));
        });
}

/// Unpacks `slots` in strictly ascending path order and returns the lowest-index error first.
///
/// A slot that no worker wrote is evaluated here through `evaluate_missing`, so the outcome of
/// every path is independent of the parallel schedule.
fn collect_in_path_order<F>(
    slots: Vec<PathSlot>,
    executed_paths: u32,
    mut evaluate_missing: F,
) -> Result<Vec<PathTrajectorySummary>, PathSimulationFailure>
where
    F: FnMut(u64) -> Result<PathTrajectorySummary, PathSimulationFailure>,
{
    let mut path_summaries = Vec::with_capacity(slots.len());
    let mut remaining = slots.into_iter();
    for path in 0..executed_paths {
        let outcome = remaining
            .next()
            .flatten()
            .unwrap_or_else(|| evaluate_missing(u64::from(path)));
        path_summaries.push(outcome?);
    }
    Ok(path_summaries)
}

/// Reduces `path_summaries` left to right in ascending path order.
///
/// The caller supplies a non-empty slice whose length equals `executed_paths`.
fn aggregate_in_path_order(
    path_summaries: &[PathTrajectorySummary],
    executed_paths: u32,
    steps_per_path: u64,
    total_step_evaluations: u64,
) -> MonteCarloAggregateSummary {
    let mut hashrate_survival_exceedance_count = 0_u32;
    let mut soft_fork_activation_count = 0_u32;
    let mut any_cohort_insolvency_count = 0_u32;
    let mut corporate_equity_wipeout_count = 0_u32;

    let mut sum_min_active_hashrate_fraction = 0.0_f64;
    let mut sum_terminal_active_hashrate_ehs = 0.0_f64;
    let mut sum_peak_epoch_duration_seconds = 0.0_f64;
    let mut sum_max_log_price_drawdown = 0.0_f64;
    let mut sum_terminal_spot_btc_price_usd = 0.0_f64;

    let mut min_active_hashrate_fraction = f64::INFINITY;
    let mut max_peak_epoch_duration_seconds = f64::NEG_INFINITY;
    let mut max_log_price_drawdown = f64::NEG_INFINITY;
    let mut max_intrastep_exogenous_log_drawdown = f64::NEG_INFINITY;
    let mut worst_btc_conservation_residual = f64::NEG_INFINITY;
    let mut worst_otc_conservation_residual = f64::NEG_INFINITY;
    let mut worst_usd_conservation_residual = f64::NEG_INFINITY;

    for summary in path_summaries {
        if summary.hashrate_survival_exceeded {
            hashrate_survival_exceedance_count =
                hashrate_survival_exceedance_count.saturating_add(1);
        }
        if summary.soft_fork_activated {
            soft_fork_activation_count = soft_fork_activation_count.saturating_add(1);
        }
        if summary.permanently_insolvent_cohorts > 0 {
            any_cohort_insolvency_count = any_cohort_insolvency_count.saturating_add(1);
        }
        if summary.wiped_out_corporate_treasuries > 0 {
            corporate_equity_wipeout_count = corporate_equity_wipeout_count.saturating_add(1);
        }

        sum_min_active_hashrate_fraction += summary.min_active_hashrate_fraction;
        sum_terminal_active_hashrate_ehs += summary.terminal_active_hashrate_ehs;
        sum_peak_epoch_duration_seconds += summary.peak_epoch_duration_seconds;
        sum_max_log_price_drawdown += summary.max_log_price_drawdown;
        sum_terminal_spot_btc_price_usd += summary.terminal_spot_btc_price_usd;

        min_active_hashrate_fraction =
            min_active_hashrate_fraction.min(summary.min_active_hashrate_fraction);
        max_peak_epoch_duration_seconds =
            max_peak_epoch_duration_seconds.max(summary.peak_epoch_duration_seconds);
        max_log_price_drawdown = max_log_price_drawdown.max(summary.max_log_price_drawdown);
        max_intrastep_exogenous_log_drawdown =
            max_intrastep_exogenous_log_drawdown.max(summary.max_intrastep_exogenous_log_drawdown);
        worst_btc_conservation_residual =
            worst_btc_conservation_residual.max(summary.max_btc_conservation_residual);
        worst_otc_conservation_residual =
            worst_otc_conservation_residual.max(summary.max_otc_conservation_residual);
        worst_usd_conservation_residual =
            worst_usd_conservation_residual.max(summary.max_usd_conservation_residual);
    }

    let path_count = f64::from(executed_paths);
    MonteCarloAggregateSummary {
        executed_paths,
        steps_per_path,
        total_step_evaluations,
        hashrate_survival_exceedance_count,
        hashrate_survival_exceedance_rate: f64::from(hashrate_survival_exceedance_count)
            / path_count,
        mean_min_active_hashrate_fraction: sum_min_active_hashrate_fraction / path_count,
        min_active_hashrate_fraction,
        mean_terminal_active_hashrate_ehs: sum_terminal_active_hashrate_ehs / path_count,
        mean_peak_epoch_duration_seconds: sum_peak_epoch_duration_seconds / path_count,
        max_peak_epoch_duration_seconds,
        mean_max_log_price_drawdown: sum_max_log_price_drawdown / path_count,
        max_log_price_drawdown,
        max_intrastep_exogenous_log_drawdown,
        mean_terminal_spot_btc_price_usd: sum_terminal_spot_btc_price_usd / path_count,
        soft_fork_activation_count,
        soft_fork_activation_rate: f64::from(soft_fork_activation_count) / path_count,
        any_cohort_insolvency_count,
        any_cohort_insolvency_rate: f64::from(any_cohort_insolvency_count) / path_count,
        corporate_equity_wipeout_count,
        corporate_equity_wipeout_rate: f64::from(corporate_equity_wipeout_count) / path_count,
        worst_btc_conservation_residual,
        worst_otc_conservation_residual,
        worst_usd_conservation_residual,
    }
}

/// Executes the Monte Carlo ensemble of `verified` on a `rayon` thread pool and returns a
/// thread-count-invariant [`MonteCarloRunReceipt`] (`CONCEPT.md` §§3.1–3.2; Gate `M2.4`).
///
/// # Guarantees
///
/// - Resolves the path count $M$ from `policy.override_paths` (otherwise
///   `simulation.monte_carlo_paths`) and the per-path step count from
///   `policy.override_max_steps` capped at `simulation.total_steps` (otherwise
///   `simulation.total_steps`), and admits the run only if the checked product
///   `paths * steps` stays within `simulation.max_mc_step_evaluations`. No trajectory starts and
///   no per-path storage is allocated before this check passes.
/// - Simulates every path `m` in `0 .. M - 1` from freshly reset state through
///   [`simulate_single_path_detailed`] with path index `m`, so each trajectory depends only on the
///   scenario, `m`, the step count, and the conservation policy.
/// - Keeps $O(M)$ scalar summaries: each worker drops the full Markov state of its trajectory
///   before it stores the summary.
/// - Unpacks results and reduces every sum, minimum, and maximum on the calling thread in
///   strictly ascending path order. For one build of this crate on one target, `aggregate` and
///   `path_summaries` are bit-for-bit identical for every `policy.rayon_threads` value; receipts
///   of different thread counts differ only in `rayon_threads_configured`.
/// - `path_summaries` holds exactly $M$ entries and entry `m` carries `path_index == m`.
/// - If several paths fail, the error of the lowest failing path index is returned, independent
///   of scheduling.
///
/// # Caller requirements
///
/// - `verified` must come from the verified scenario loader, unmodified.
/// - `policy.conservation_policy` must hold finite, non-negative tolerances.
/// - With `policy.rayon_threads >= 1` the host must be able to start that many threads.
/// - The host must provide memory for $M$ result slots and $M$ summaries.
///
/// # Errors
///
/// Checked in this order:
///
/// - [`RunnerError::InvalidExecutionPolicy`] if the conservation tolerances are invalid or the
///   resolved path count does not fit the address width of the target.
/// - [`RunnerError::ZeroPathsRequested`] if the resolved path count is zero.
/// - [`RunnerError::ZeroStepsRequested`] if the resolved step count is zero.
/// - [`RunnerError::McStepBudgetExceeded`] if `paths * steps` overflows `u64` (reported as
///   `u64::MAX`) or exceeds `simulation.max_mc_step_evaluations`.
/// - [`RunnerError::ThreadPoolBuild`] if the dedicated thread pool cannot be constructed.
/// - [`RunnerError::PathSimulation`] with the lowest failing path, step, and original error.
///
/// # Cancellation and commit point
///
/// Pure in-memory computation without external I/O and without a cancellation point: once
/// admitted, all $M$ paths run to completion or to their own error, including when another path
/// has already failed. Nothing is committed outside the returned value; an `Err` result discards
/// all per-path results.
///
/// # Non-guarantees
///
/// - Does not perform RQMC Sobol sampling or sensitivity decomposition.
/// - Does not promise identical floating-point results across different targets, compiler
///   versions, or crate versions; `provenance` records the crate version and target triple.
/// - Does not check aggregate values for finiteness; a non-finite value surfaces as
///   [`RunnerError::JsonEncode`] when the receipt is encoded.
/// - Does not bound wall-clock time, and does not recover from allocation failure or from a
///   panic inside a worker.
///
/// # Examples
///
/// ```no_run
/// use std::path::Path;
/// use powsec_core::dataset::DatasetVerificationPolicy;
/// use powsec_core::orchestrator::ConservationTolerancePolicy;
/// use powsec_core::runner::{MonteCarloExecutionPolicy, execute_monte_carlo};
/// use powsec_core::scenario::{ScenarioLoaderPolicy, load_verified_scenario_file};
///
/// # fn main() -> Result<(), Box<dyn std::error::Error>> {
/// let loader_policy = ScenarioLoaderPolicy {
///     schema_rel_path: String::from("configuration/scenario.schema.json"),
///     dataset_policy: DatasetVerificationPolicy {
///         max_json_depth: 16,
///         signaling_share_abs_tol: 1.0e-6,
///     },
/// };
/// let verified = load_verified_scenario_file(
///     Path::new("../../.."),
///     "configuration/fixtures/valid-calm-stationary-no-treasury.json",
///     &loader_policy,
/// )?;
/// let policy = MonteCarloExecutionPolicy {
///     rayon_threads: 2,
///     override_paths: Some(8),
///     override_max_steps: Some(12),
///     conservation_policy: ConservationTolerancePolicy {
///         btc_abs_tol: 1.0e-9,
///         btc_rel_tol: 1.0e-12,
///         usd_abs_tol: 1.0e-4,
///         usd_rel_tol: 1.0e-12,
///     },
/// };
/// let receipt = execute_monte_carlo(&verified, &policy)?;
/// assert_eq!(receipt.aggregate.executed_paths, 8);
/// assert_eq!(receipt.aggregate.steps_per_path, 12);
/// assert_eq!(receipt.path_summaries.len(), 8);
/// print!("{}", receipt.to_pretty_json(false)?);
/// # Ok(())
/// # }
/// ```
pub fn execute_monte_carlo(
    verified: &VerifiedScenario,
    policy: &MonteCarloExecutionPolicy,
) -> Result<MonteCarloRunReceipt, RunnerError> {
    policy.validate()?;
    let config = &verified.config;
    let simulation = &config.simulation;

    let executed_paths = policy
        .override_paths
        .unwrap_or(simulation.monte_carlo_paths);
    if executed_paths == 0 {
        return Err(RunnerError::ZeroPathsRequested);
    }
    let steps_per_path = policy
        .override_max_steps
        .map_or(simulation.total_steps, |cap| {
            cap.min(simulation.total_steps)
        });
    if steps_per_path == 0 {
        return Err(RunnerError::ZeroStepsRequested);
    }

    let max_mc_step_evaluations = simulation.max_mc_step_evaluations;
    let total_step_evaluations = match u64::from(executed_paths).checked_mul(steps_per_path) {
        Some(total) if total <= max_mc_step_evaluations => total,
        overflowed_or_excessive => {
            return Err(RunnerError::McStepBudgetExceeded {
                requested_step_evaluations: overflowed_or_excessive.unwrap_or(u64::MAX),
                max_mc_step_evaluations,
            });
        }
    };

    let executed_paths_usize =
        usize::try_from(executed_paths).map_err(|_| RunnerError::InvalidExecutionPolicy {
            detail: "resolved Monte Carlo path count exceeds the address width of this target",
        })?;

    let conservation_policy = &policy.conservation_policy;
    let mut slots: Vec<PathSlot> = vec![None; executed_paths_usize];
    run_in_rayon_pool(policy.rayon_threads, || {
        fill_slots_in_parallel(
            &mut slots,
            executed_paths,
            config,
            steps_per_path,
            conservation_policy,
        );
    })?;

    let path_summaries = collect_in_path_order(slots, executed_paths, |path_index| {
        simulate_path_summary(config, path_index, steps_per_path, conservation_policy)
    })
    .map_err(|err| RunnerError::PathSimulation {
        path_index: err.path_index,
        step_index: err.step_index,
        source: err.source,
    })?;
    let aggregate = aggregate_in_path_order(
        &path_summaries,
        executed_paths,
        steps_per_path,
        total_step_evaluations,
    );

    Ok(MonteCarloRunReceipt {
        provenance: RunProvenance::from_verified_scenario(verified),
        rayon_threads_configured: policy.rayon_threads,
        aggregate,
        path_summaries,
    })
}

#[cfg(test)]
mod tests {
    use std::error::Error;
    use std::path::{Path, PathBuf};

    use super::*;
    use crate::dataset::DatasetVerificationPolicy;
    use crate::orchestrator::simulate_single_path;
    use crate::scenario::{ScenarioLoaderPolicy, load_verified_scenario_file};
    use crate::wire_json::parse_wire_json;

    type TestResult = Result<(), Box<dyn Error>>;

    const CALM_FIXTURE: &str = "configuration/fixtures/valid-calm-stationary-no-treasury.json";
    const BASELINE_SCENARIO: &str = "configuration/baseline-bitcoin-2026.json";

    fn repo_root() -> Result<PathBuf, Box<dyn Error>> {
        Ok(Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../../..")
            .canonicalize()?)
    }

    fn load(scenario_rel_path: &str) -> Result<VerifiedScenario, Box<dyn Error>> {
        let loader_policy = ScenarioLoaderPolicy {
            schema_rel_path: String::from("configuration/scenario.schema.json"),
            dataset_policy: DatasetVerificationPolicy {
                max_json_depth: 16,
                signaling_share_abs_tol: 1.0e-6,
            },
        };
        Ok(load_verified_scenario_file(
            &repo_root()?,
            scenario_rel_path,
            &loader_policy,
        )?)
    }

    fn strict_tolerances() -> ConservationTolerancePolicy {
        ConservationTolerancePolicy {
            btc_abs_tol: 1.0e-9,
            btc_rel_tol: 1.0e-12,
            usd_abs_tol: 1.0e-4,
            usd_rel_tol: 1.0e-12,
        }
    }

    fn policy(
        rayon_threads: usize,
        override_paths: Option<u32>,
        override_max_steps: Option<u64>,
    ) -> MonteCarloExecutionPolicy {
        MonteCarloExecutionPolicy {
            rayon_threads,
            override_paths,
            override_max_steps,
            conservation_policy: strict_tolerances(),
        }
    }

    /// Every aggregate field as raw bits, so comparisons distinguish `-0.0` and `NaN` payloads.
    fn aggregate_bits(aggregate: &MonteCarloAggregateSummary) -> [u64; 23] {
        [
            u64::from(aggregate.executed_paths),
            aggregate.steps_per_path,
            aggregate.total_step_evaluations,
            u64::from(aggregate.hashrate_survival_exceedance_count),
            aggregate.hashrate_survival_exceedance_rate.to_bits(),
            aggregate.mean_min_active_hashrate_fraction.to_bits(),
            aggregate.min_active_hashrate_fraction.to_bits(),
            aggregate.mean_terminal_active_hashrate_ehs.to_bits(),
            aggregate.mean_peak_epoch_duration_seconds.to_bits(),
            aggregate.max_peak_epoch_duration_seconds.to_bits(),
            aggregate.mean_max_log_price_drawdown.to_bits(),
            aggregate.max_log_price_drawdown.to_bits(),
            aggregate.max_intrastep_exogenous_log_drawdown.to_bits(),
            aggregate.mean_terminal_spot_btc_price_usd.to_bits(),
            u64::from(aggregate.soft_fork_activation_count),
            aggregate.soft_fork_activation_rate.to_bits(),
            u64::from(aggregate.any_cohort_insolvency_count),
            aggregate.any_cohort_insolvency_rate.to_bits(),
            u64::from(aggregate.corporate_equity_wipeout_count),
            aggregate.corporate_equity_wipeout_rate.to_bits(),
            aggregate.worst_btc_conservation_residual.to_bits(),
            aggregate.worst_otc_conservation_residual.to_bits(),
            aggregate.worst_usd_conservation_residual.to_bits(),
        ]
    }

    /// Runs the single-thread reference and asserts that every other thread count reproduces its
    /// aggregate, per-path summaries, and JSON exactly. The recorded thread count is the one
    /// receipt field that legitimately differs, so it is aligned before whole-receipt comparison.
    fn assert_thread_count_invariance(
        verified: &VerifiedScenario,
        override_paths: Option<u32>,
        override_max_steps: Option<u64>,
        thread_counts: &[usize],
    ) -> Result<MonteCarloRunReceipt, Box<dyn Error>> {
        let reference =
            execute_monte_carlo(verified, &policy(1, override_paths, override_max_steps))?;
        assert_eq!(reference.rayon_threads_configured, 1);
        let reference_json = reference.to_pretty_json(true)?;
        let reference_aggregate_json = reference.aggregate.to_wire_json()?.to_pretty_json()?;

        for &threads in thread_counts {
            let receipt = execute_monte_carlo(
                verified,
                &policy(threads, override_paths, override_max_steps),
            )?;
            assert_eq!(receipt.rayon_threads_configured, threads);
            assert_eq!(
                aggregate_bits(&receipt.aggregate),
                aggregate_bits(&reference.aggregate),
                "aggregate bits differ at {threads} threads"
            );
            assert_eq!(
                receipt.aggregate.to_wire_json()?.to_pretty_json()?,
                reference_aggregate_json,
                "aggregate JSON differs at {threads} threads"
            );
            assert_eq!(receipt.path_summaries, reference.path_summaries);

            let aligned = MonteCarloRunReceipt {
                rayon_threads_configured: reference.rayon_threads_configured,
                ..receipt
            };
            assert_eq!(
                aligned.to_pretty_json(true)?,
                reference_json,
                "receipt JSON differs at {threads} threads"
            );
            assert_eq!(aligned, reference);
        }
        Ok(reference)
    }

    fn synthetic_summary(path_index: u64) -> PathTrajectorySummary {
        PathTrajectorySummary {
            path_index,
            steps_executed: 4,
            initial_active_hashrate_ehs: 100.0,
            terminal_active_hashrate_ehs: 100.0,
            min_active_hashrate_ehs: 100.0,
            min_active_hashrate_fraction: 1.0,
            hashrate_survival_exceeded: false,
            completed_epochs_count: 0,
            max_completed_epoch_duration_seconds: None,
            peak_epoch_duration_seconds: 1_000.0,
            initial_log_btc_price: 11.0,
            terminal_log_btc_price: 11.0,
            terminal_spot_btc_price_usd: 60_000.0,
            peak_log_btc_price: 11.0,
            max_log_price_drawdown: 0.0,
            max_intrastep_exogenous_log_drawdown: 0.0,
            total_blocks_mined: 96,
            total_fee_revenue_btc: 1.5,
            permanently_insolvent_cohorts: 0,
            wiped_out_corporate_treasuries: 0,
            soft_fork_activated: false,
            max_btc_conservation_residual: 0.0,
            max_otc_conservation_residual: 0.0,
            max_usd_conservation_residual: 0.0,
        }
    }

    fn synthetic_failure(path_index: u64) -> PathSimulationFailure {
        PathSimulationFailure {
            path_index,
            step_index: Some(0),
            source: synthetic_source(path_index),
        }
    }

    fn synthetic_source(path_index: u64) -> SimulationError {
        SimulationError::StepBlockBudgetExceeded {
            path_index,
            step_index: 0,
            max_blocks_per_step: 1,
        }
    }

    fn three_synthetic_summaries() -> Vec<PathTrajectorySummary> {
        let mut first = synthetic_summary(0);
        first.min_active_hashrate_fraction = 1.0;
        first.terminal_active_hashrate_ehs = 100.0;
        first.peak_epoch_duration_seconds = 1_000.0;
        first.max_log_price_drawdown = 0.0;
        first.max_intrastep_exogenous_log_drawdown = 0.125;
        first.terminal_spot_btc_price_usd = 90_000.0;
        first.soft_fork_activated = true;
        first.wiped_out_corporate_treasuries = 2;
        first.max_btc_conservation_residual = 1.0e-12;
        first.max_otc_conservation_residual = 3.0e-12;
        first.max_usd_conservation_residual = 2.0e-6;

        let mut second = synthetic_summary(1);
        second.min_active_hashrate_fraction = 0.5;
        second.terminal_active_hashrate_ehs = 50.0;
        second.peak_epoch_duration_seconds = 3_000.0;
        second.max_log_price_drawdown = 0.5;
        second.max_intrastep_exogenous_log_drawdown = 0.75;
        second.terminal_spot_btc_price_usd = 60_000.0;
        second.soft_fork_activated = true;
        second.permanently_insolvent_cohorts = 2;
        second.max_btc_conservation_residual = 3.0e-12;
        second.max_otc_conservation_residual = 1.0e-12;
        second.max_usd_conservation_residual = 3.0e-6;

        let mut third = synthetic_summary(2);
        third.min_active_hashrate_fraction = 0.25;
        third.hashrate_survival_exceeded = true;
        third.terminal_active_hashrate_ehs = 30.0;
        third.peak_epoch_duration_seconds = 2_000.0;
        third.max_log_price_drawdown = 0.25;
        third.max_intrastep_exogenous_log_drawdown = 0.5;
        third.terminal_spot_btc_price_usd = 30_000.0;
        third.permanently_insolvent_cohorts = 1;
        third.max_btc_conservation_residual = 2.0e-12;
        third.max_otc_conservation_residual = 2.0e-12;
        third.max_usd_conservation_residual = 1.0e-6;

        vec![first, second, third]
    }

    fn synthetic_receipt() -> MonteCarloRunReceipt {
        let path_summaries = three_synthetic_summaries();
        let aggregate = aggregate_in_path_order(&path_summaries, 3, 4, 12);
        MonteCarloRunReceipt {
            provenance: RunProvenance {
                scenario_id: String::from("synthetic-scenario"),
                config_sha256: "a".repeat(64),
                policy_sha256: None,
                schema_sha256: "b".repeat(64),
                schema_version: String::from("0.5.0"),
                dataset_manifest_path: String::from("data/synthetic-manifest.json"),
                dataset_manifest_sha256: "c".repeat(64),
                seed_hex: "0".repeat(64),
                crate_version: String::from(crate::crate_version()),
                target_triple: String::from(crate::crate_target_triple()),
            },
            rayon_threads_configured: 3,
            aggregate,
            path_summaries,
        }
    }

    fn member<'a>(
        object: &'a BTreeMap<String, WireJsonValue>,
        key: &'static str,
    ) -> Result<&'a WireJsonValue, Box<dyn Error>> {
        object.get(key).ok_or_else(|| Box::<dyn Error>::from(key))
    }

    #[test]
    fn calm_fixture_is_bit_identical_across_one_two_and_four_threads() -> TestResult {
        let calm = load(CALM_FIXTURE)?;
        let simulation = &calm.config.simulation;
        let receipt = assert_thread_count_invariance(&calm, None, None, &[2, 4])?;

        assert_eq!(
            receipt.aggregate.executed_paths,
            simulation.monte_carlo_paths
        );
        assert_eq!(receipt.aggregate.steps_per_path, simulation.total_steps);
        assert_eq!(
            receipt.aggregate.total_step_evaluations,
            simulation.mc_step_evaluations
        );
        assert_eq!(
            receipt.provenance,
            RunProvenance::from_verified_scenario(&calm)
        );
        assert_eq!(
            u64::try_from(receipt.path_summaries.len())?,
            u64::from(simulation.monte_carlo_paths)
        );
        for (path_index, summary) in (0_u64..).zip(&receipt.path_summaries) {
            assert_eq!(summary.path_index, path_index);
            assert_eq!(summary.steps_executed, simulation.total_steps);
        }
        Ok(())
    }

    #[test]
    fn baseline_scenario_is_bit_identical_across_one_two_and_four_threads() -> TestResult {
        let baseline = load(BASELINE_SCENARIO)?;
        let receipt = assert_thread_count_invariance(&baseline, Some(12), Some(48), &[2, 4])?;

        assert_eq!(receipt.aggregate.executed_paths, 12);
        assert_eq!(receipt.aggregate.steps_per_path, 48);
        assert_eq!(receipt.aggregate.total_step_evaluations, 576);
        assert_eq!(receipt.path_summaries.len(), 12);
        assert_eq!(
            receipt.provenance,
            RunProvenance::from_verified_scenario(&baseline)
        );
        Ok(())
    }

    #[test]
    fn ambient_pool_and_eight_threads_match_the_sequential_reference() -> TestResult {
        let calm = load(CALM_FIXTURE)?;
        let tolerances = strict_tolerances();
        let receipt = assert_thread_count_invariance(&calm, Some(16), Some(24), &[0, 8])?;

        // Each slot holds exactly the trajectory a direct single-path call produces.
        for (path_index, summary) in (0_u64..).zip(&receipt.path_summaries) {
            let (_final_state, expected) =
                simulate_single_path(&calm.config, path_index, Some(24), &tolerances)?;
            assert_eq!(*summary, expected);
        }

        // Independent ascending reduction over the per-path summaries.
        let mut sum_terminal_price = 0.0_f64;
        let mut min_fraction = f64::INFINITY;
        let mut exceedances = 0_u32;
        for summary in &receipt.path_summaries {
            sum_terminal_price += summary.terminal_spot_btc_price_usd;
            min_fraction = min_fraction.min(summary.min_active_hashrate_fraction);
            if summary.hashrate_survival_exceeded {
                exceedances += 1;
            }
        }
        assert_eq!(
            receipt.aggregate.mean_terminal_spot_btc_price_usd.to_bits(),
            (sum_terminal_price / 16.0).to_bits()
        );
        assert_eq!(
            receipt.aggregate.min_active_hashrate_fraction.to_bits(),
            min_fraction.to_bits()
        );
        assert_eq!(
            receipt.aggregate.hashrate_survival_exceedance_count,
            exceedances
        );
        Ok(())
    }

    #[test]
    fn aggregate_reduces_synthetic_summaries_exactly() {
        let summaries = three_synthetic_summaries();
        let aggregate = aggregate_in_path_order(&summaries, 3, 4, 12);

        assert_eq!(aggregate.executed_paths, 3);
        assert_eq!(aggregate.steps_per_path, 4);
        assert_eq!(aggregate.total_step_evaluations, 12);
        assert_eq!(aggregate.hashrate_survival_exceedance_count, 1);
        assert_eq!(
            aggregate.hashrate_survival_exceedance_rate.to_bits(),
            (1.0_f64 / 3.0).to_bits()
        );
        assert_eq!(
            aggregate.mean_min_active_hashrate_fraction.to_bits(),
            (1.75_f64 / 3.0).to_bits()
        );
        assert_eq!(aggregate.min_active_hashrate_fraction, 0.25);
        assert_eq!(aggregate.mean_terminal_active_hashrate_ehs, 60.0);
        assert_eq!(aggregate.mean_peak_epoch_duration_seconds, 2_000.0);
        assert_eq!(aggregate.max_peak_epoch_duration_seconds, 3_000.0);
        assert_eq!(aggregate.mean_max_log_price_drawdown, 0.25);
        assert_eq!(aggregate.max_log_price_drawdown, 0.5);
        assert_eq!(aggregate.max_intrastep_exogenous_log_drawdown, 0.75);
        assert_eq!(aggregate.mean_terminal_spot_btc_price_usd, 60_000.0);
        assert_eq!(aggregate.soft_fork_activation_count, 2);
        assert_eq!(
            aggregate.soft_fork_activation_rate.to_bits(),
            (2.0_f64 / 3.0).to_bits()
        );
        assert_eq!(aggregate.corporate_equity_wipeout_count, 1);
        assert_eq!(aggregate.corporate_equity_wipeout_rate, 1.0 / 3.0);
        assert_eq!(aggregate.any_cohort_insolvency_count, 2);
        assert_eq!(
            aggregate.any_cohort_insolvency_rate.to_bits(),
            (2.0_f64 / 3.0).to_bits()
        );
        assert_eq!(aggregate.worst_btc_conservation_residual, 3.0e-12);
        assert_eq!(aggregate.worst_otc_conservation_residual, 3.0e-12);
        assert_eq!(aggregate.worst_usd_conservation_residual, 3.0e-6);
    }

    #[test]
    fn rejects_zero_paths() -> TestResult {
        let calm = load(CALM_FIXTURE)?;
        assert_eq!(
            execute_monte_carlo(&calm, &policy(1, Some(0), Some(4))),
            Err(RunnerError::ZeroPathsRequested)
        );

        let mut zero_configured = calm.clone();
        zero_configured.config.simulation.monte_carlo_paths = 0;
        assert_eq!(
            execute_monte_carlo(&zero_configured, &policy(1, None, Some(4))),
            Err(RunnerError::ZeroPathsRequested)
        );
        Ok(())
    }

    #[test]
    fn rejects_zero_steps_and_caps_steps_at_the_scenario_horizon() -> TestResult {
        let calm = load(CALM_FIXTURE)?;
        assert_eq!(
            execute_monte_carlo(&calm, &policy(1, Some(2), Some(0))),
            Err(RunnerError::ZeroStepsRequested)
        );

        let mut zero_configured = calm.clone();
        zero_configured.config.simulation.total_steps = 0;
        assert_eq!(
            execute_monte_carlo(&zero_configured, &policy(1, Some(2), None)),
            Err(RunnerError::ZeroStepsRequested)
        );

        // A cap above the horizon executes exactly the scenario horizon.
        let capped = execute_monte_carlo(&calm, &policy(2, Some(2), Some(u64::MAX)))?;
        assert_eq!(
            capped.aggregate.steps_per_path,
            calm.config.simulation.total_steps
        );
        for summary in &capped.path_summaries {
            assert_eq!(summary.steps_executed, calm.config.simulation.total_steps);
        }
        Ok(())
    }

    #[test]
    fn enforces_the_step_evaluation_budget_including_overflow() -> TestResult {
        let calm = load(CALM_FIXTURE)?;

        // Exactly at the ceiling: admitted.
        let mut at_ceiling = calm.clone();
        at_ceiling.config.simulation.max_mc_step_evaluations = 15;
        let receipt = execute_monte_carlo(&at_ceiling, &policy(1, Some(3), Some(5)))?;
        assert_eq!(receipt.aggregate.total_step_evaluations, 15);

        // One evaluation above the ceiling: rejected with the exact request.
        let mut below_request = calm.clone();
        below_request.config.simulation.max_mc_step_evaluations = 14;
        assert_eq!(
            execute_monte_carlo(&below_request, &policy(1, Some(3), Some(5))),
            Err(RunnerError::McStepBudgetExceeded {
                requested_step_evaluations: 15,
                max_mc_step_evaluations: 14,
            })
        );

        // The unmodified configured ensemble is rejected as soon as the ceiling drops below it.
        let configured = calm.config.simulation.mc_step_evaluations;
        let mut tightened = calm.clone();
        tightened.config.simulation.max_mc_step_evaluations = configured - 1;
        assert_eq!(
            execute_monte_carlo(&tightened, &policy(1, None, None)),
            Err(RunnerError::McStepBudgetExceeded {
                requested_step_evaluations: configured,
                max_mc_step_evaluations: configured - 1,
            })
        );

        // A `u64` overflow is rejected even when the ceiling itself is `u64::MAX`.
        let mut overflowing = calm.clone();
        overflowing.config.simulation.total_steps = u64::MAX;
        overflowing.config.simulation.max_mc_step_evaluations = u64::MAX;
        assert_eq!(
            execute_monte_carlo(&overflowing, &policy(1, Some(2), None)),
            Err(RunnerError::McStepBudgetExceeded {
                requested_step_evaluations: u64::MAX,
                max_mc_step_evaluations: u64::MAX,
            })
        );
        Ok(())
    }

    #[test]
    fn rejects_invalid_conservation_policies_before_any_other_check() -> TestResult {
        let calm = load(CALM_FIXTURE)?;
        let valid = policy(1, Some(2), Some(2));
        assert_eq!(valid.validate(), Ok(()));

        for bad in [-1.0, f64::NAN, f64::INFINITY, f64::NEG_INFINITY] {
            let mut candidates = [valid; 4];
            candidates[0].conservation_policy.btc_abs_tol = bad;
            candidates[1].conservation_policy.btc_rel_tol = bad;
            candidates[2].conservation_policy.usd_abs_tol = bad;
            candidates[3].conservation_policy.usd_rel_tol = bad;
            for candidate in candidates {
                assert!(
                    matches!(
                        candidate.validate(),
                        Err(RunnerError::InvalidExecutionPolicy { detail }) if !detail.is_empty()
                    ),
                    "tolerance {bad}"
                );
                assert!(matches!(
                    execute_monte_carlo(&calm, &candidate),
                    Err(RunnerError::InvalidExecutionPolicy { .. })
                ));
            }
        }

        // Policy validation precedes path, step, and budget resolution.
        let mut invalid_and_empty = policy(1, Some(0), Some(0));
        invalid_and_empty.conservation_policy.usd_abs_tol = -1.0;
        assert!(matches!(
            execute_monte_carlo(&calm, &invalid_and_empty),
            Err(RunnerError::InvalidExecutionPolicy { .. })
        ));
        Ok(())
    }

    #[test]
    fn path_failures_distinguish_initialization_from_the_first_step() -> TestResult {
        let mut calm = load(CALM_FIXTURE)?;
        let tolerances = strict_tolerances();
        let invalid = ConservationTolerancePolicy {
            btc_abs_tol: -1.0,
            ..tolerances
        };
        let before = simulate_single_path_detailed(&calm.config, 7, None, &invalid)
            .err()
            .ok_or("invalid policy must fail before step 0")?;
        assert_eq!(before.path_index, 7);
        assert_eq!(before.step_index, None);
        assert_eq!(
            before.to_string(),
            format!("path 7 failed before step 0: {}", before.source)
        );
        assert_eq!(
            before
                .source()
                .and_then(|e| e.downcast_ref::<SimulationError>()),
            Some(&before.source)
        );
        assert_eq!(
            simulate_single_path(&calm.config, 7, None, &invalid).err(),
            Some(before.source)
        );

        calm.config.engine1_daa.initial_difficulty = 0.0;
        let failure = execute_monte_carlo(&calm, &policy(2, Some(2), Some(1)))
            .err()
            .ok_or("invalid difficulty must fail during state initialization")?;
        let RunnerError::PathSimulation {
            path_index: 0,
            step_index: None,
            source,
        } = &failure
        else {
            return Err("initialization attributed to the wrong path or step".into());
        };
        assert_eq!(
            failure.to_string(),
            format!("Monte Carlo path 0 failed before step 0: {source}")
        );
        assert_eq!(
            failure
                .source()
                .and_then(|e| e.downcast_ref::<SimulationError>()),
            Some(source)
        );
        Ok(())
    }

    #[test]
    fn returns_the_error_of_path_zero_when_every_path_fails() -> TestResult {
        let mut starved = load(CALM_FIXTURE)?;
        starved.config.simulation.max_step_rng_words = 0;
        let tolerances = strict_tolerances();

        let Some(expected) = simulate_single_path(&starved.config, 0, Some(3), &tolerances).err()
        else {
            return Err("path 0 must fail without any RNG word budget".into());
        };
        assert!(matches!(
            &expected,
            SimulationError::StepRngWordBudgetExceeded { path_index: 0, .. }
        ));
        let Some(later) = simulate_single_path(&starved.config, 5, Some(3), &tolerances).err()
        else {
            return Err("path 5 must fail without any RNG word budget".into());
        };
        assert_ne!(later, expected);

        for threads in [0, 1, 2, 4, 8] {
            assert_eq!(
                execute_monte_carlo(&starved, &policy(threads, Some(6), Some(3))),
                Err(RunnerError::PathSimulation {
                    path_index: 0,
                    step_index: Some(0),
                    source: expected.clone()
                }),
                "threads {threads}"
            );
        }
        Ok(())
    }

    #[test]
    fn returns_the_lowest_failing_path_when_only_some_paths_fail() -> TestResult {
        let calm = load(CALM_FIXTURE)?;
        let tolerances = strict_tolerances();
        let paths = 16_u32;
        let steps = 6_u64;

        // Sweep the per-step block ceiling and record, per ceiling, how many paths fail and which
        // failing path has the lowest index, using direct sequential single-path calls.
        let mut patterns: Vec<(u32, usize, u64, SimulationError)> = Vec::new();
        for ceiling in 1_u32..=96 {
            let mut candidate = calm.clone();
            candidate.config.simulation.max_blocks_per_step = ceiling;
            let mut failures = 0_usize;
            let mut lowest: Option<(u64, SimulationError)> = None;
            for path_index in 0..u64::from(paths) {
                if let Err(err) =
                    simulate_single_path(&candidate.config, path_index, Some(steps), &tolerances)
                {
                    failures += 1;
                    if lowest.is_none() {
                        lowest = Some((path_index, err));
                    }
                }
            }
            if let Some((lowest_index, lowest_error)) = lowest {
                patterns.push((ceiling, failures, lowest_index, lowest_error));
            }
        }

        // A nonzero path and step distinguish the selected failure from initialization and step 0.
        let path_count = usize::try_from(paths)?;
        let Some((ceiling, _, lowest_index, lowest_error)) =
            patterns.iter().find(|(_, failures, lowest_index, error)| {
                (2..path_count).contains(failures)
                    && *lowest_index >= 1
                    && matches!(
                        error,
                        SimulationError::StepBlockBudgetExceeded {
                            step_index: 1..,
                            ..
                        }
                    )
            })
        else {
            return Err(
                "no mixed block ceiling produced a later-step failure on a nonzero path".into(),
            );
        };
        let SimulationError::StepBlockBudgetExceeded {
            path_index,
            step_index,
            ..
        } = lowest_error
        else {
            return Err("wrong simulation error".into());
        };
        assert_eq!(path_index, lowest_index);
        let expected = RunnerError::PathSimulation {
            path_index: *lowest_index,
            step_index: Some(*step_index),
            source: lowest_error.clone(),
        };
        assert_eq!(
            expected.to_string(),
            format!("Monte Carlo path {lowest_index} failed at step {step_index}: {lowest_error}")
        );
        assert_eq!(
            expected
                .source()
                .and_then(|e| e.downcast_ref::<SimulationError>()),
            Some(lowest_error)
        );

        let mut scenario = calm.clone();
        scenario.config.simulation.max_blocks_per_step = *ceiling;
        let detailed = simulate_single_path_detailed(
            &scenario.config,
            *lowest_index,
            Some(steps),
            &tolerances,
        )
        .err()
        .ok_or("block ceiling must fail")?;
        assert_eq!(
            detailed.to_string(),
            format!("path {lowest_index} failed at step {step_index}: {lowest_error}")
        );
        assert_eq!(
            detailed
                .source()
                .and_then(|e| e.downcast_ref::<SimulationError>()),
            Some(lowest_error)
        );
        for threads in [0, 1, 2, 4, 8] {
            assert_eq!(
                execute_monte_carlo(&scenario, &policy(threads, Some(paths), Some(steps))),
                Err(expected.clone()),
                "threads {threads}, ceiling {ceiling}"
            );
        }
        Ok(())
    }

    #[test]
    fn slot_unpacking_is_ascending_and_reevaluates_unwritten_slots() {
        // An unwritten slot is evaluated on the calling thread, for its own path index only.
        let slots = vec![
            Some(Ok(synthetic_summary(0))),
            None,
            Some(Ok(synthetic_summary(2))),
        ];
        let mut reevaluated = Vec::new();
        let collected = collect_in_path_order(slots, 3, |path_index| {
            reevaluated.push(path_index);
            Ok(synthetic_summary(path_index))
        });
        assert_eq!(
            collected,
            Ok(vec![
                synthetic_summary(0),
                synthetic_summary(1),
                synthetic_summary(2),
            ])
        );
        assert_eq!(reevaluated, [1_u64]);

        // Two failing slots: the lower path index wins.
        let slots = vec![
            Some(Ok(synthetic_summary(0))),
            Some(Err(synthetic_failure(1))),
            Some(Ok(synthetic_summary(2))),
            Some(Err(synthetic_failure(3))),
        ];
        assert_eq!(
            collect_in_path_order(slots, 4, |path_index| Err(synthetic_failure(path_index))),
            Err(synthetic_failure(1))
        );

        // A later written failure does not mask an earlier re-evaluated failure.
        let slots = vec![None, Some(Err(synthetic_failure(1)))];
        assert_eq!(
            collect_in_path_order(slots, 2, |path_index| Err(synthetic_failure(path_index))),
            Err(synthetic_failure(0))
        );

        // A slot vector shorter than the path count still yields one outcome per path.
        let slots = vec![Some(Ok(synthetic_summary(0)))];
        assert_eq!(
            collect_in_path_order(slots, 2, |path_index| Ok(synthetic_summary(path_index))),
            Ok(vec![synthetic_summary(0), synthetic_summary(1)])
        );
    }

    #[test]
    fn receipt_json_round_trips_through_the_strict_wire_parser() -> TestResult {
        let calm = load(CALM_FIXTURE)?;
        let receipt = execute_monte_carlo(&calm, &policy(2, Some(5), Some(9)))?;

        let wire = receipt.to_wire_json(true)?;
        let pretty = receipt.to_pretty_json(true)?;
        assert!(pretty.ends_with('\n'));
        assert_eq!(pretty, wire.to_pretty_json()?);
        let parsed = parse_wire_json(&pretty, 8)?;
        assert_eq!(parsed, wire);

        let root = parsed.as_object()?;
        let keys: Vec<&str> = root.keys().map(String::as_str).collect();
        assert_eq!(
            keys,
            [
                "aggregate",
                "paths",
                "provenance",
                "rayon_threads_configured",
                "receipt_kind",
            ]
        );
        assert_eq!(member(root, "receipt_kind")?.as_str()?, "monte_carlo");
        assert_eq!(member(root, "rayon_threads_configured")?.as_u64_exact()?, 2);
        assert_eq!(
            member(root, "provenance")?,
            &receipt.provenance.to_wire_json()
        );
        assert_eq!(receipt.provenance.policy_sha256, None);
        assert_eq!(
            member(root, "provenance")?.as_object()?["policy_sha256"],
            WireJsonValue::Null
        );
        let mut governed = receipt.clone();
        let digest = "d".repeat(64);
        governed.provenance = governed.provenance.with_policy_sha256(&digest);
        let governed_json = governed.to_wire_json(false)?;
        assert_eq!(
            governed_json.as_object()?["provenance"].as_object()?["policy_sha256"].as_str()?,
            digest
        );

        let aggregate = member(root, "aggregate")?.as_object()?;
        assert_eq!(aggregate.len(), 23);
        assert_eq!(
            aggregate["corporate_equity_wipeout_count"].as_u32_exact()?,
            0
        );
        assert_eq!(
            aggregate["corporate_equity_wipeout_rate"].as_f64_finite()?,
            0.0
        );
        assert_eq!(member(aggregate, "executed_paths")?.as_u32_exact()?, 5);
        assert_eq!(member(aggregate, "steps_per_path")?.as_u64_exact()?, 9);
        assert_eq!(
            member(aggregate, "total_step_evaluations")?.as_u64_exact()?,
            45
        );
        assert_eq!(
            member(aggregate, "mean_terminal_spot_btc_price_usd")?
                .as_f64_finite()?
                .to_bits(),
            receipt.aggregate.mean_terminal_spot_btc_price_usd.to_bits()
        );
        assert_eq!(
            member(aggregate, "worst_usd_conservation_residual")?
                .as_f64_finite()?
                .to_bits(),
            receipt.aggregate.worst_usd_conservation_residual.to_bits()
        );

        let paths = member(root, "paths")?.as_array()?;
        assert_eq!(paths.len(), 5);
        for ((path_index, entry), summary) in (0_u64..).zip(paths).zip(&receipt.path_summaries) {
            let object = entry.as_object()?;
            assert_eq!(object.len(), 24);
            assert_eq!(object["wiped_out_corporate_treasuries"].as_u64_exact()?, 0);
            assert_eq!(member(object, "path_index")?.as_u64_exact()?, path_index);
            assert_eq!(member(object, "steps_executed")?.as_u64_exact()?, 9);
            assert_eq!(
                member(object, "total_blocks_mined")?.as_u64_exact()?,
                summary.total_blocks_mined
            );
            assert_eq!(
                member(object, "hashrate_survival_exceeded")?.as_bool()?,
                summary.hashrate_survival_exceeded
            );
            assert_eq!(
                member(object, "terminal_spot_btc_price_usd")?
                    .as_f64_finite()?
                    .to_bits(),
                summary.terminal_spot_btc_price_usd.to_bits()
            );
        }

        // Without per-path objects the `paths` member is absent, not null.
        let compact = receipt.to_pretty_json(false)?;
        let compact_parsed = parse_wire_json(&compact, 8)?;
        assert_eq!(compact_parsed, receipt.to_wire_json(false)?);
        let compact_root = compact_parsed.as_object()?;
        assert_eq!(compact_root.len(), 4);
        assert!(!compact_root.contains_key("paths"));
        assert_eq!(
            member(compact_root, "aggregate")?,
            member(root, "aggregate")?
        );
        Ok(())
    }

    #[test]
    fn wire_counts_each_wiped_out_path_only_once() -> TestResult {
        let summaries = three_synthetic_summaries();
        let aggregate = aggregate_in_path_order(&summaries, 3, 4, 12).to_wire_json()?;
        let obj = aggregate.as_object()?;
        assert_eq!(obj["corporate_equity_wipeout_count"].as_u32_exact()?, 1);
        assert_eq!(
            obj["corporate_equity_wipeout_rate"].as_f64_finite()?,
            1.0 / 3.0
        );
        for (summary, expected) in summaries.iter().zip([2, 0, 0]) {
            let path = path_summary_to_wire_json(summary)?;
            assert_eq!(
                path.as_object()?["wiped_out_corporate_treasuries"].as_u64_exact()?,
                expected
            );
        }
        Ok(())
    }

    #[test]
    fn path_json_encodes_optional_epoch_duration_and_canonical_zero() -> TestResult {
        let mut summary = synthetic_summary(7);
        summary.max_log_price_drawdown = -0.0;
        let without_epoch = path_summary_to_wire_json(&summary)?;
        let object = without_epoch.as_object()?;
        assert!(member(object, "max_completed_epoch_duration_seconds")?.is_null());
        assert_eq!(
            member(object, "max_log_price_drawdown")?
                .as_f64_finite()?
                .to_bits(),
            0.0_f64.to_bits()
        );
        assert_eq!(
            member(object, "permanently_insolvent_cohorts")?.as_u64_exact()?,
            0
        );
        assert!(!member(object, "soft_fork_activated")?.as_bool()?);

        summary.max_completed_epoch_duration_seconds = Some(1_209_600.5);
        let with_epoch = path_summary_to_wire_json(&summary)?;
        assert_eq!(
            member(
                with_epoch.as_object()?,
                "max_completed_epoch_duration_seconds"
            )?
            .as_f64_finite()?,
            1_209_600.5
        );

        // Synthetic receipts round-trip as well, including the canonicalized zero.
        let mut receipt = synthetic_receipt();
        receipt.aggregate.mean_max_log_price_drawdown = -0.0;
        let pretty = receipt.to_pretty_json(true)?;
        assert!(!pretty.contains("-0.0"));
        assert_eq!(parse_wire_json(&pretty, 4)?, receipt.to_wire_json(true)?);
        Ok(())
    }

    #[test]
    fn json_encoding_rejects_non_finite_values() {
        let non_finite = RunnerError::JsonEncode(WireJsonError::InvalidNumber { offset: 0 });

        for bad in [f64::NAN, f64::INFINITY, f64::NEG_INFINITY] {
            let mut receipt = synthetic_receipt();
            receipt.aggregate.worst_usd_conservation_residual = bad;
            assert_eq!(receipt.aggregate.to_wire_json(), Err(non_finite.clone()));
            assert_eq!(receipt.to_wire_json(false), Err(non_finite.clone()));
            assert_eq!(receipt.to_pretty_json(false), Err(non_finite.clone()));

            let mut receipt = synthetic_receipt();
            receipt.path_summaries[1].terminal_log_btc_price = bad;
            assert!(receipt.to_wire_json(false).is_ok());
            assert_eq!(receipt.to_wire_json(true), Err(non_finite.clone()));
            assert_eq!(receipt.to_pretty_json(true), Err(non_finite.clone()));

            let mut receipt = synthetic_receipt();
            receipt.path_summaries[2].max_completed_epoch_duration_seconds = Some(bad);
            assert_eq!(receipt.to_wire_json(true), Err(non_finite.clone()));
        }
    }

    #[test]
    fn errors_display_messages_convert_and_expose_sources() {
        let simulation = synthetic_source(3);
        let wire = WireJsonError::IntegerOutOfRange;
        assert_eq!(
            RunnerError::from(simulation.clone()),
            RunnerError::Simulation(simulation.clone())
        );
        assert_eq!(
            RunnerError::from(wire.clone()),
            RunnerError::JsonEncode(wire.clone())
        );

        let without_source = [
            (
                RunnerError::InvalidExecutionPolicy {
                    detail: "tolerances must be finite",
                },
                "Invalid Monte Carlo execution policy: tolerances must be finite.",
            ),
            (
                RunnerError::ZeroPathsRequested,
                "Monte Carlo execution requires at least one path.",
            ),
            (
                RunnerError::ZeroStepsRequested,
                "Monte Carlo execution requires at least one step per path.",
            ),
            (
                RunnerError::McStepBudgetExceeded {
                    requested_step_evaluations: 15,
                    max_mc_step_evaluations: 14,
                },
                "Monte Carlo step evaluations (15) exceed max_mc_step_evaluations (14).",
            ),
            (
                RunnerError::ThreadPoolBuild {
                    detail: String::from("spawn failed"),
                },
                "Dedicated Rayon thread pool construction failed: spawn failed",
            ),
        ];
        for (error, message) in &without_source {
            assert_eq!(error.to_string(), *message);
            assert!(std::error::Error::source(error).is_none());
        }

        let wrapped_simulation = RunnerError::Simulation(simulation.clone());
        assert_eq!(
            wrapped_simulation.to_string(),
            format!("Monte Carlo path simulation failed: {simulation}")
        );
        assert_eq!(
            std::error::Error::source(&wrapped_simulation).map(|source| source.to_string()),
            Some(simulation.to_string())
        );

        let wrapped_wire = RunnerError::JsonEncode(wire.clone());
        assert_eq!(
            wrapped_wire.to_string(),
            format!("Monte Carlo receipt JSON encoding failed: {wire}")
        );
        assert_eq!(
            std::error::Error::source(&wrapped_wire).map(|source| source.to_string()),
            Some(wire.to_string())
        );
    }

    #[test]
    fn parallel_slot_writer_and_pool_selector_respect_thread_configuration() -> TestResult {
        let calm = load(CALM_FIXTURE)?;
        let tolerances = strict_tolerances();
        let mut slots: Vec<PathSlot> = vec![None; 3];
        fill_slots_in_parallel(&mut slots, 3, &calm.config, 4, &tolerances);
        assert!(slots.iter().all(Option::is_some));

        let outer_pool = rayon::ThreadPoolBuilder::new().num_threads(5).build()?;
        let (ambient_threads, dedicated_threads) =
            outer_pool.install(|| -> Result<_, RunnerError> {
                let ambient = run_in_rayon_pool(0, rayon::current_num_threads)?;
                let dedicated = run_in_rayon_pool(2, rayon::current_num_threads)?;
                Ok((ambient, dedicated))
            })?;
        assert_eq!(ambient_threads, 5);
        assert_eq!(dedicated_threads, 2);
        Ok(())
    }
}
