//! Zero-magic-number policy loader and Draft 2020-12 schema validator for `powsec-cli backtest`
//! (`PSM-REQ-002`, `PSM-REQ-008`).
//!
//! Validates `configuration/backtest-policy.json` (or an alternate repository-relative policy file)
//! against `configuration/backtest-policy.schema.json` using pure-Rust `powsec_core::wire_json`
//! before any empirical dataset loading, hindcast execution, scorecard evaluation, ablation run,
//! early-warning validation, or vector SVG figure rendering proceeds.

use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::path::Path;

use powsec_core::ablation::{
    AblationDesignMode, AblationExecutionPolicy, ContinuousDaaProxyPolicy,
    Regime2AblationBoundaryPolicy,
};
use powsec_core::consensus::{
    Bip54TimewarpPolicy, Bip110DeploymentParams, ConsensusReplayVerificationPolicy,
    PowConsensusParams,
};
use powsec_core::dataset::{DatasetVerificationPolicy, MinerTicker};
use powsec_core::early_warning::EarlyWarningPolicy;
use powsec_core::hindcast::{
    HindcastExecutionPolicy, HindcastSaleWindowSpec, Regime2ExperimentBoundary,
};
use powsec_core::inference::StationaryBootstrap;
use powsec_core::legacy_matching::{LegacyNamedMiner, PriceBinGridPolicy};
use powsec_core::legacy_v1::LegacyV1VerificationPolicy;
use powsec_core::orchestrator::ConservationTolerancePolicy;
use powsec_core::scenario_schema::validate_safe_rel_json_path;
use powsec_core::scorecard::Table3ScorecardPolicy;
use powsec_core::sha256::sha256_hex;
use powsec_core::wire_json::{WireJsonNumber, WireJsonValue, parse_wire_json_bytes};

use crate::CliError;

/// Structural AST nesting ceiling sufficient to parse `configuration/backtest-policy.schema.json`
/// and matching policy instances.
const BACKTEST_POLICY_AST_MAX_DEPTH: usize = 24;

/// Canonical repository-relative path to the backtest policy Draft 2020-12 JSON Schema.
pub const DEFAULT_BACKTEST_POLICY_SCHEMA_REL_PATH: &str =
    "configuration/backtest-policy.schema.json";

/// Canonical repository-relative path to the default backtest execution and SVG rendering policy.
pub const DEFAULT_BACKTEST_POLICY_REL_PATH: &str = "configuration/backtest-policy.json";

/// Okabe-Ito colorblind-safe hexadecimal palette loaded from `svg_render.palette`.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SvgPalette {
    /// Canvas background color (`#RRGGBB`).
    pub background: String,
    /// Plot area panel surface fill (`#RRGGBB`).
    pub surface: String,
    /// Primary title and foreground text color (`#RRGGBB`).
    pub text: String,
    /// Subtitle, axis tick, and secondary annotation color (`#RRGGBB`).
    pub muted_text: String,
    /// Gridline stroke color (`#RRGGBB`).
    pub grid: String,
    /// Axis border and tick mark stroke color (`#RRGGBB`).
    pub axis: String,
    /// Realized empirical reference series color (`#RRGGBB`).
    pub realized: String,
    /// Primary `v2.0` coupled hindcast series color (`#RRGGBB`).
    pub v2_primary: String,
    /// Secondary `v2.0` quantile/companion series color (`#RRGGBB`).
    pub v2_secondary: String,
    /// Frozen `v1.2.0` baseline comparison color (`#RRGGBB`).
    pub legacy_v1: String,
    /// Warning/threshold highlight color (`#RRGGBB`).
    pub warning: String,
    /// Positive/solvent/calibration-target accent color (`#RRGGBB`).
    pub positive: String,
    /// Secondary categorical accent color (`#RRGGBB`).
    pub accent_pink: String,
    /// Light categorical accent color (`#RRGGBB`).
    pub accent_yellow: String,
}

/// Deterministic vector SVG layout, typography, stroke, and palette parameters (`PSM-REQ-002`).
#[derive(Debug, Clone, PartialEq)]
pub struct SvgRenderPolicy {
    /// Total SVG canvas width in user pixels.
    pub width_px: f64,
    /// Height of each plot panel in user pixels.
    pub panel_height_px: f64,
    /// Left plot margin in user pixels.
    pub margin_left_px: f64,
    /// Right plot margin in user pixels.
    pub margin_right_px: f64,
    /// Top canvas margin (title + subtitle + legend) in user pixels.
    pub margin_top_px: f64,
    /// Bottom canvas margin (x-axis tick labels + caption) in user pixels.
    pub margin_bottom_px: f64,
    /// Vertical gap between stacked panels in user pixels.
    pub panel_gap_px: f64,
    /// Target number of x-axis ticks per panel.
    pub x_ticks: usize,
    /// Target number of y-axis ticks per panel.
    pub y_ticks: usize,
    /// Title font size in pixels.
    pub title_font_px: f64,
    /// Subtitle font size in pixels.
    pub subtitle_font_px: f64,
    /// Axis label font size in pixels.
    pub axis_label_font_px: f64,
    /// Tick label font size in pixels.
    pub tick_font_px: f64,
    /// Legend item font size in pixels.
    pub legend_font_px: f64,
    /// In-plot annotation font size in pixels.
    pub annotation_font_px: f64,
    /// Primary data line stroke width in pixels.
    pub primary_stroke_px: f64,
    /// Secondary/reference line stroke width in pixels.
    pub secondary_stroke_px: f64,
    /// Gridline stroke width in pixels.
    pub grid_stroke_px: f64,
    /// Translucent opacity for `q05`–`q95` quantile bands.
    pub band_opacity: f64,
    /// Translucent opacity for highlighted stress/sale event windows.
    pub highlight_opacity: f64,
    /// Fixed decimal precision for SVG numeric coordinates.
    pub coordinate_decimals: usize,
    /// Colorblind-safe Okabe-Ito color palette.
    pub palette: SvgPalette,
}

/// Hindcast execution parameters loaded from `backtest-policy.json`.
#[derive(Debug, Clone, PartialEq)]
pub struct HindcastPolicyConfig {
    /// Maximum substeps per 24-hour UTC day.
    pub max_substeps_per_day: u32,
    /// Maximum completed retarget epochs retained per path.
    pub max_completed_epochs_per_path: usize,
    /// Maximum retained `paths * schedule_days` path-day records.
    pub max_retained_path_day_records: usize,
    /// Maximum modeled workspace memory budget in bytes.
    pub max_workspace_bytes: usize,
    /// Step-level conservation tolerances.
    pub conservation_tolerances: ConservationTolerancePolicy,
    /// Cohort indices classified as AI/HPC pivot miners.
    pub ai_pivot_cohort_indices: Vec<usize>,
    /// Cohort indices classified as pure-play miners.
    pub pure_play_cohort_indices: Vec<usize>,
    /// BTC price-bin grid definition for Table 3 Rows 9–10.
    pub price_bin_grid: PriceBinGridPolicy,
    /// Exit-cascade window width in UTC calendar days for Table 3 Row 12.
    pub exit_cascade_window_days: usize,
}

/// Consensus replay verification parameters loaded from `backtest-policy.json`.
#[derive(Debug, Clone, PartialEq)]
pub struct ConsensusReplayConfig {
    /// Bitcoin proof-of-work consensus parameters.
    pub pow_params: PowConsensusParams,
    /// BIP-110 deployment parameters.
    pub bip110_params: Bip110DeploymentParams,
    /// Relative tolerance for difficulty replay checks.
    pub difficulty_rel_tol: f64,
    /// Absolute tolerance for signaling threshold checks.
    pub activation_threshold_abs_tol: f64,
}

impl ConsensusReplayConfig {
    /// Builds a [`ConsensusReplayVerificationPolicy`] using `dataset_policy`.
    #[must_use]
    pub fn to_policy(
        &self,
        dataset_policy: DatasetVerificationPolicy,
    ) -> ConsensusReplayVerificationPolicy {
        ConsensusReplayVerificationPolicy {
            dataset_policy,
            pow_params: self.pow_params,
            bip110_params: self.bip110_params,
            difficulty_rel_tol: self.difficulty_rel_tol,
            activation_threshold_abs_tol: self.activation_threshold_abs_tol,
        }
    }
}

/// Table 3 scorecard parameters loaded from `backtest-policy.json`.
#[derive(Debug, Clone, PartialEq)]
pub struct ScorecardPolicyConfig {
    /// Conservation absolute tolerance for legacy `v1.2.0` cascade verification.
    pub legacy_cascade_conservation_abs_tol: f64,
    /// Newey-West Bartlett maximum lag for contiguous UTC daily series.
    pub hac_max_lag_daily: usize,
    /// Newey-West Bartlett maximum lag for active market-session series.
    pub hac_max_lag_sessions: usize,
    /// Newey-West Bartlett maximum lag for consecutive retarget epochs.
    pub hac_max_lag_epochs: usize,
    /// Newey-West Bartlett maximum lag for weekly CFTC intervals.
    pub hac_max_lag_cftc_weeks: usize,
    /// Stationary bootstrap parameters for daily series.
    pub bootstrap_daily: StationaryBootstrap,
    /// Stationary bootstrap parameters for active market-session series.
    pub bootstrap_sessions: StationaryBootstrap,
    /// Stationary bootstrap parameters for consecutive retarget epochs.
    pub bootstrap_epochs: StationaryBootstrap,
    /// Stationary bootstrap parameters for weekly CFTC intervals.
    pub bootstrap_cftc_weeks: StationaryBootstrap,
    /// Two-sided significance level for equal-tailed bootstrap percentile CIs.
    pub bootstrap_ci_alpha: f64,
    /// Upper bound on bootstrap replications before allocation.
    pub max_bootstrap_replications: usize,
    /// AI/HPC pivot miner ticker cohort.
    pub ai_pivot_tickers: Vec<MinerTicker>,
    /// Pure-play miner ticker cohort.
    pub pure_play_tickers: Vec<MinerTicker>,
    /// Mapping of configured corporate treasury `(entity_id, issuer_cik)` pairs.
    pub treasury_entity_ciks: Vec<(String, String)>,
    /// Mapping of legacy named miners to scenario cohort indices.
    pub legacy_miner_cohort_indices: Vec<(LegacyNamedMiner, usize)>,
    /// Strictly ascending quarterly filing period end dates for Row 10.
    pub row10_filing_period_end_dates_utc: Vec<String>,
    /// Inclusive UTC start date of Row 11 focus window.
    pub row11_focus_window_start_utc: String,
    /// Inclusive UTC end date of Row 11 focus window.
    pub row11_focus_window_end_utc: String,
    /// Two-sided significance level for exact Clopper-Pearson CIs.
    pub binomial_ci_alpha: f64,
    /// Target bisection width tolerance for exact Clopper-Pearson CIs.
    pub binomial_ci_abs_tol: f64,
    /// Maximum permitted binomial trial count.
    pub max_binomial_window_blocks: u32,
    /// Relative tolerance between scenario and origin difficulties.
    pub baseline_difficulty_rel_tol: f64,
}

/// Matched-stream Engine 1–5 ablation parameters loaded from `backtest-policy.json`.
#[derive(Debug, Clone, PartialEq)]
pub struct AblationPolicyConfig {
    /// Coalition experimental design mode.
    pub design_mode: AblationDesignMode,
    /// Continuous `v1` DAA proxy parameters used when Engine 1 is disabled.
    pub continuous_daa_policy: ContinuousDaaProxyPolicy,
    /// Step-level conservation tolerances enforced on every coalition step.
    pub conservation_tolerances: ConservationTolerancePolicy,
    /// Ceiling on total coalition-step evaluations.
    pub max_total_step_evaluations: u64,
    /// Ceiling on modeled live workspace memory in bytes.
    pub max_workspace_bytes: usize,
    /// Maximum allowed substeps per 24-hour UTC day.
    pub max_substeps_per_day: u32,
}

/// Three-pillar operational early-warning parameters loaded from `backtest-policy.json`.
#[derive(Debug, Clone, PartialEq)]
pub struct EarlyWarningPolicyConfig {
    /// Approved index event-type identifiers representing index deletions.
    pub approved_index_deletion_event_types: BTreeSet<String>,
    /// Minimum sub-marginal fleet share activating Pillar 1 warnings.
    pub min_sub_marginal_fleet_share_warning: f64,
    /// Realized active-to-equilibrium ratio defining retreat stress.
    pub hashrate_retreat_phi_threshold: f64,
    /// Strictly forward UTC-day horizon for Pillar 1.
    pub hashprice_forward_horizon_days: usize,
    /// Intra-epoch daily active-to-equilibrium ratio activating Pillar 2 warnings.
    pub daily_phi_dilation_warning_threshold: f64,
    /// Strictly forward UTC-day horizon predicting downward retarget closures.
    pub daily_dilation_forward_horizon_days: usize,
    /// Completed-epoch duration dilation multiple defining an epoch dilation event.
    pub epoch_dilation_event_threshold: f64,
    /// Trailing negative BTC log-return magnitude activating ETF warnings.
    pub etf_negative_momentum_warning_threshold: f64,
    /// Daily net redemption magnitude defining an acute ETF outflow event (`BTC/day`).
    pub etf_acute_outflow_event_btc: f64,
    /// Strictly forward NYSE session horizon for ETF uncensored evaluation.
    pub etf_forward_horizon_sessions: usize,
    /// Observed CME session lookback count prior to CFTC report date.
    pub cme_pre_interval_lookback_sessions: usize,
    /// Tuesday-to-Tuesday OI contraction defining an acute unwind (`BTC`).
    pub cme_acute_oi_unwind_btc: f64,
    /// Gross `mNAV` parity compression warning threshold.
    pub mnav_parity_warning_threshold: f64,
    /// UTC-day lookback window strictly prior to Form `8-K` sale windows.
    pub treasury_sale_pre_window_lookback_days: usize,
    /// Minimum simultaneously active pillars activating composite warnings.
    pub composite_min_active_pillars_warning: u8,
    /// Daily BTC log-return drop magnitude defining an acute systemic drop event.
    pub acute_btc_daily_drop_log_threshold: f64,
    /// Strictly forward UTC-day horizon for composite uncensored evaluation.
    pub composite_forward_horizon_days: usize,
    /// Two-sided significance level for exact Clopper-Pearson CIs.
    pub binomial_confidence_alpha: f64,
    /// Target bisection width tolerance for exact Clopper-Pearson CIs.
    pub binomial_ci_abs_tol: f64,
    /// Maximum permitted trial count for exact Clopper-Pearson CIs.
    pub binomial_max_trials: u32,
    /// Maximum Bartlett lag for Newey-West MSE standard errors.
    pub newey_west_max_lag: usize,
    /// Stationary circular block-bootstrap parameters for MSE standard errors.
    pub stationary_bootstrap: StationaryBootstrap,
}

/// Complete validated backtest execution and SVG rendering policy (`PSM-REQ-002`).
#[derive(Debug, Clone, PartialEq)]
pub struct BacktestPolicy {
    /// Policy identifier slug.
    pub policy_id: String,
    /// SHA-256 hex digest of the raw policy JSON file.
    pub policy_sha256: String,
    /// Repository-relative path to the ex-ante calibration scenario JSON.
    pub ex_ante_scenario_rel_path: String,
    /// Repository-relative path to the empirical evaluation dataset manifest JSON.
    pub evaluation_manifest_rel_path: String,
    /// Repository-relative path to the CFTC COT evaluation dataset manifest JSON.
    pub cftc_cot_manifest_rel_path: String,
    /// Repository-relative path to the frozen `v1.2.0` archival provenance Markdown file.
    pub legacy_provenance_rel_path: String,
    /// Inclusive RFC 3339 UTC calibration origin cutoff.
    pub origin_cutoff_utc: String,
    /// First evaluated UTC calendar date (`YYYY-MM-DD`).
    pub hindcast_start_date_utc: String,
    /// Final inclusive evaluated UTC calendar date (`YYYY-MM-DD`).
    pub hindcast_end_date_utc: String,
    /// Inclusive RFC 3339 UTC evaluation release cutoff.
    pub evaluation_as_of_utc: String,
    /// Default Monte Carlo path count for Regime 2 hindcast execution.
    pub default_hindcast_paths: u32,
    /// Default Monte Carlo path count per coalition for Regime 2 ablation.
    pub default_ablation_paths: u32,
    /// Hindcast execution parameters.
    pub hindcast: HindcastPolicyConfig,
    /// Consensus replay verification parameters.
    pub consensus_replay: ConsensusReplayConfig,
    /// Table 3 scorecard parameters.
    pub scorecard: ScorecardPolicyConfig,
    /// Matched-stream ablation parameters.
    pub ablation: AblationPolicyConfig,
    /// Three-pillar early-warning parameters.
    pub early_warning: EarlyWarningPolicyConfig,
    /// Deterministic vector SVG rendering parameters.
    pub svg_render: SvgRenderPolicy,
}

impl BacktestPolicy {
    /// Loads and strictly validates a backtest policy JSON document against
    /// `configuration/backtest-policy.schema.json` inside `repo_root`.
    ///
    /// # Guarantees
    ///
    /// - Enforces closed-object (`additionalProperties: false`), required-key, type, enum/const,
    ///   inclusive/exclusive numeric bounds, string syntax (including newline rejection), and
    ///   cross-field consistency checks before returning.
    /// - Records the raw-file lowercase SHA-256 hex digest in `policy_sha256`.
    ///
    /// # Caller requirements
    ///
    /// - `repo_root` must contain `configuration/backtest-policy.schema.json` and `policy_rel_path`.
    /// - `policy_rel_path` must be a safe repository-relative `.json` path with no `..` segments.
    ///
    /// # Errors
    ///
    /// Returns [`CliError::InvalidBacktestPolicy`] if path validation, file reading, JSON parsing,
    /// or schema/invariant verification fails.
    pub fn load_from_repo(repo_root: &Path, policy_rel_path: &str) -> Result<Self, CliError> {
        validate_safe_rel_json_path(policy_rel_path).map_err(|err| {
            CliError::InvalidBacktestPolicy {
                path: String::from(policy_rel_path),
                detail: err.to_string(),
            }
        })?;
        let schema_path = repo_root.join(DEFAULT_BACKTEST_POLICY_SCHEMA_REL_PATH);
        let schema_bytes =
            fs::read(&schema_path).map_err(|err| CliError::InvalidBacktestPolicy {
                path: String::from(DEFAULT_BACKTEST_POLICY_SCHEMA_REL_PATH),
                detail: format!("failed reading backtest policy schema: {err}"),
            })?;
        let schema_wire = parse_wire_json_bytes(&schema_bytes, BACKTEST_POLICY_AST_MAX_DEPTH)
            .map_err(|err| CliError::InvalidBacktestPolicy {
                path: String::from(DEFAULT_BACKTEST_POLICY_SCHEMA_REL_PATH),
                detail: err.to_string(),
            })?;

        let policy_path = repo_root.join(policy_rel_path);
        let policy_bytes =
            fs::read(&policy_path).map_err(|err| CliError::InvalidBacktestPolicy {
                path: String::from(policy_rel_path),
                detail: format!("failed reading backtest policy: {err}"),
            })?;
        let digest = sha256_hex(&policy_bytes);
        let policy_wire = parse_wire_json_bytes(&policy_bytes, BACKTEST_POLICY_AST_MAX_DEPTH)
            .map_err(|err| CliError::InvalidBacktestPolicy {
                path: String::from(policy_rel_path),
                detail: err.to_string(),
            })?;

        validate_and_decode_backtest_policy(&schema_wire, &policy_wire, policy_rel_path, digest)
    }

    /// Builds the [`Regime2ExperimentBoundary`] pinning this policy's calibration and evaluation
    /// manifests and date range.
    #[must_use]
    pub fn experiment_boundary(
        &self,
        calibration_manifest_sha256: String,
        evaluation_manifest_sha256: String,
    ) -> Regime2ExperimentBoundary {
        Regime2ExperimentBoundary {
            expected_calibration_manifest_sha256: calibration_manifest_sha256,
            expected_evaluation_manifest_sha256: evaluation_manifest_sha256,
            expected_origin_cutoff_utc: self.origin_cutoff_utc.clone(),
            expected_start_date_utc: self.hindcast_start_date_utc.clone(),
            expected_end_date_utc: self.hindcast_end_date_utc.clone(),
        }
    }

    /// Builds a [`HindcastExecutionPolicy`] for the given thread count, optional path override,
    /// experiment boundary, and dynamically loaded Form `8-K` sale windows.
    #[must_use]
    pub fn hindcast_execution_policy(
        &self,
        rayon_threads: usize,
        override_paths: Option<u32>,
        boundary: Regime2ExperimentBoundary,
        corporate_sale_windows: Vec<HindcastSaleWindowSpec>,
    ) -> HindcastExecutionPolicy {
        let resolved_paths = override_paths.unwrap_or(self.default_hindcast_paths);
        HindcastExecutionPolicy {
            rayon_threads,
            override_paths: Some(resolved_paths),
            policy_sha256: Some(self.policy_sha256.clone()),
            max_calibration_cutoff_utc: self.origin_cutoff_utc.clone(),
            expected_experiment_boundary: Some(boundary),
            max_substeps_per_day: self.hindcast.max_substeps_per_day,
            max_completed_epochs_per_path: self.hindcast.max_completed_epochs_per_path,
            max_retained_path_day_records: self.hindcast.max_retained_path_day_records,
            max_workspace_bytes: self.hindcast.max_workspace_bytes,
            conservation_policy: self.hindcast.conservation_tolerances,
            ai_pivot_cohort_indices: self.hindcast.ai_pivot_cohort_indices.clone(),
            pure_play_cohort_indices: self.hindcast.pure_play_cohort_indices.clone(),
            corporate_sale_windows,
            price_bin_grid_policy: self.hindcast.price_bin_grid,
            exit_cascade_window_days: self.hindcast.exit_cascade_window_days,
        }
    }

    /// Builds the [`Table3ScorecardPolicy`] governed by this backtest policy.
    #[must_use]
    pub fn table3_scorecard_policy(
        &self,
        dataset_policy: DatasetVerificationPolicy,
    ) -> Table3ScorecardPolicy {
        Table3ScorecardPolicy {
            evaluation_manifest_rel_path: self.evaluation_manifest_rel_path.clone(),
            cftc_cot_manifest_rel_path: self.cftc_cot_manifest_rel_path.clone(),
            evaluation_as_of_utc: self.evaluation_as_of_utc.clone(),
            consensus_replay_policy: self.consensus_replay.to_policy(dataset_policy),
            legacy_policy: LegacyV1VerificationPolicy {
                provenance_rel_path: self.legacy_provenance_rel_path.clone(),
                cascade_conservation_abs_tol: self.scorecard.legacy_cascade_conservation_abs_tol,
            },
            hac_max_lag_daily: self.scorecard.hac_max_lag_daily,
            hac_max_lag_sessions: self.scorecard.hac_max_lag_sessions,
            hac_max_lag_epochs: self.scorecard.hac_max_lag_epochs,
            hac_max_lag_cftc_weeks: self.scorecard.hac_max_lag_cftc_weeks,
            bootstrap_daily: self.scorecard.bootstrap_daily,
            bootstrap_sessions: self.scorecard.bootstrap_sessions,
            bootstrap_epochs: self.scorecard.bootstrap_epochs,
            bootstrap_cftc_weeks: self.scorecard.bootstrap_cftc_weeks,
            bootstrap_ci_alpha: self.scorecard.bootstrap_ci_alpha,
            max_bootstrap_replications: self.scorecard.max_bootstrap_replications,
            ai_pivot_tickers: self.scorecard.ai_pivot_tickers.clone(),
            pure_play_tickers: self.scorecard.pure_play_tickers.clone(),
            treasury_entity_ciks: self.scorecard.treasury_entity_ciks.clone(),
            legacy_miner_cohort_indices: self.scorecard.legacy_miner_cohort_indices.clone(),
            row10_filing_period_end_dates_utc: self
                .scorecard
                .row10_filing_period_end_dates_utc
                .clone(),
            row11_focus_window_start_utc: self.scorecard.row11_focus_window_start_utc.clone(),
            row11_focus_window_end_utc: self.scorecard.row11_focus_window_end_utc.clone(),
            binomial_ci_alpha: self.scorecard.binomial_ci_alpha,
            binomial_ci_abs_tol: self.scorecard.binomial_ci_abs_tol,
            max_binomial_window_blocks: self.scorecard.max_binomial_window_blocks,
            baseline_difficulty_rel_tol: self.scorecard.baseline_difficulty_rel_tol,
        }
    }

    /// Builds an [`AblationExecutionPolicy`] for Regime 2 conditioned ablation.
    #[must_use]
    pub fn ablation_execution_policy(
        &self,
        rayon_threads: usize,
        override_ablation_paths: Option<u32>,
    ) -> AblationExecutionPolicy {
        let resolved_paths = override_ablation_paths.unwrap_or(self.default_ablation_paths);
        AblationExecutionPolicy {
            design_mode: self.ablation.design_mode,
            rayon_threads,
            override_paths: Some(resolved_paths),
            override_max_steps: None,
            policy_sha256: Some(self.policy_sha256.clone()),
            continuous_daa_policy: self.ablation.continuous_daa_policy,
            conservation_policy: self.ablation.conservation_tolerances,
            max_total_step_evaluations: self.ablation.max_total_step_evaluations,
            max_workspace_bytes: self.ablation.max_workspace_bytes,
        }
    }

    /// Builds the [`Regime2AblationBoundaryPolicy`] binding ablation execution to this boundary.
    #[must_use]
    pub fn ablation_boundary_policy(
        &self,
        boundary: Regime2ExperimentBoundary,
    ) -> Regime2AblationBoundaryPolicy {
        Regime2AblationBoundaryPolicy {
            max_calibration_cutoff_utc: self.origin_cutoff_utc.clone(),
            expected_experiment_boundary: Some(boundary),
            max_substeps_per_day: self.ablation.max_substeps_per_day,
        }
    }

    /// Builds the [`EarlyWarningPolicy`] governed by this backtest policy.
    #[must_use]
    pub fn early_warning_policy(
        &self,
        dataset_policy: DatasetVerificationPolicy,
    ) -> EarlyWarningPolicy {
        let cik_map: BTreeMap<String, String> = self
            .scorecard
            .treasury_entity_ciks
            .iter()
            .cloned()
            .collect();
        EarlyWarningPolicy {
            evaluation_manifest_rel_path: self.evaluation_manifest_rel_path.clone(),
            cftc_cot_manifest_rel_path: self.cftc_cot_manifest_rel_path.clone(),
            evaluation_as_of_utc: self.evaluation_as_of_utc.clone(),
            consensus_replay_policy: self.consensus_replay.to_policy(dataset_policy),
            corporate_treasury_cik_by_entity_id: cik_map,
            approved_index_deletion_event_types: self
                .early_warning
                .approved_index_deletion_event_types
                .clone(),
            min_sub_marginal_fleet_share_warning: self
                .early_warning
                .min_sub_marginal_fleet_share_warning,
            hashrate_retreat_phi_threshold: self.early_warning.hashrate_retreat_phi_threshold,
            hashprice_forward_horizon_days: self.early_warning.hashprice_forward_horizon_days,
            daily_phi_dilation_warning_threshold: self
                .early_warning
                .daily_phi_dilation_warning_threshold,
            daily_dilation_forward_horizon_days: self
                .early_warning
                .daily_dilation_forward_horizon_days,
            epoch_dilation_event_threshold: self.early_warning.epoch_dilation_event_threshold,
            etf_negative_momentum_warning_threshold: self
                .early_warning
                .etf_negative_momentum_warning_threshold,
            etf_acute_outflow_event_btc: self.early_warning.etf_acute_outflow_event_btc,
            etf_forward_horizon_sessions: self.early_warning.etf_forward_horizon_sessions,
            cme_pre_interval_lookback_sessions: self
                .early_warning
                .cme_pre_interval_lookback_sessions,
            cme_acute_oi_unwind_btc: self.early_warning.cme_acute_oi_unwind_btc,
            mnav_parity_warning_threshold: self.early_warning.mnav_parity_warning_threshold,
            treasury_sale_pre_window_lookback_days: self
                .early_warning
                .treasury_sale_pre_window_lookback_days,
            composite_min_active_pillars_warning: self
                .early_warning
                .composite_min_active_pillars_warning,
            acute_btc_daily_drop_log_threshold: self
                .early_warning
                .acute_btc_daily_drop_log_threshold,
            composite_forward_horizon_days: self.early_warning.composite_forward_horizon_days,
            binomial_confidence_alpha: self.early_warning.binomial_confidence_alpha,
            binomial_ci_abs_tol: self.early_warning.binomial_ci_abs_tol,
            binomial_max_trials: self.early_warning.binomial_max_trials,
            newey_west_max_lag: self.early_warning.newey_west_max_lag,
            stationary_bootstrap: self.early_warning.stationary_bootstrap,
        }
    }
}

type JsonMap = BTreeMap<String, WireJsonValue>;

#[derive(Debug, Clone, Copy)]
struct NumericBounds {
    min_inc: Option<f64>,
    min_exc: Option<f64>,
    max_inc: Option<f64>,
    max_exc: Option<f64>,
}

impl NumericBounds {
    fn from_schema(prop: &JsonMap, path: &str) -> Result<Self, CliError> {
        let get = |k: &str| -> Result<Option<f64>, CliError> {
            match prop.get(k) {
                None => Ok(None),
                Some(v) => v.as_f64_finite().map(Some).map_err(|err| {
                    policy_err(
                        path,
                        format!("schema bound `{k}` must be finite number: {err}"),
                    )
                }),
            }
        };
        Ok(Self {
            min_inc: get("minimum")?,
            min_exc: get("exclusiveMinimum")?,
            max_inc: get("maximum")?,
            max_exc: get("exclusiveMaximum")?,
        })
    }

    fn check(self, value: f64, label: &str, path: &str) -> Result<(), CliError> {
        if !value.is_finite() {
            return Err(policy_err(path, format!("`{label}` must be finite")));
        }
        if let Some(lo) = self.min_inc
            && value < lo
        {
            return Err(policy_err(
                path,
                format!("`{label}` ({value}) is below minimum {lo}"),
            ));
        }
        if let Some(lo) = self.min_exc
            && value <= lo
        {
            return Err(policy_err(
                path,
                format!("`{label}` ({value}) must be strictly above {lo}"),
            ));
        }
        if let Some(hi) = self.max_inc
            && value > hi
        {
            return Err(policy_err(
                path,
                format!("`{label}` ({value}) exceeds maximum {hi}"),
            ));
        }
        if let Some(hi) = self.max_exc
            && value >= hi
        {
            return Err(policy_err(
                path,
                format!("`{label}` ({value}) must be strictly below {hi}"),
            ));
        }
        Ok(())
    }
}

fn policy_err(path: &str, detail: impl Into<String>) -> CliError {
    CliError::InvalidBacktestPolicy {
        path: String::from(path),
        detail: detail.into(),
    }
}

fn resolve_schema_node<'a>(
    root_schema: &'a JsonMap,
    node: &'a JsonMap,
) -> Result<&'a JsonMap, CliError> {
    if let Some(ref_val) = node.get("$ref") {
        let ref_str = ref_val.as_str().map_err(|err| {
            policy_err(
                DEFAULT_BACKTEST_POLICY_SCHEMA_REL_PATH,
                format!("`$ref` must be string: {err}"),
            )
        })?;
        let Some(def_name) = ref_str.strip_prefix("#/$defs/") else {
            return Err(policy_err(
                DEFAULT_BACKTEST_POLICY_SCHEMA_REL_PATH,
                format!("unsupported schema `$ref`: `{ref_str}`"),
            ));
        };
        let defs = root_schema
            .get("$defs")
            .and_then(|v| v.as_object().ok())
            .ok_or_else(|| {
                policy_err(
                    DEFAULT_BACKTEST_POLICY_SCHEMA_REL_PATH,
                    "schema missing `$defs` object",
                )
            })?;
        defs.get(def_name)
            .and_then(|v| v.as_object().ok())
            .ok_or_else(|| {
                policy_err(
                    DEFAULT_BACKTEST_POLICY_SCHEMA_REL_PATH,
                    format!("schema `$defs` missing `{def_name}`"),
                )
            })
    } else {
        Ok(node)
    }
}

fn check_closed_object<'a>(
    root_schema: &'a JsonMap,
    schema_obj: &'a JsonMap,
    instance: &'a WireJsonValue,
    path: &str,
    label: &str,
) -> Result<(&'a JsonMap, &'a JsonMap), CliError> {
    let resolved = resolve_schema_node(root_schema, schema_obj)?;
    let inst_map = instance
        .as_object()
        .map_err(|err| policy_err(path, format!("{label} must be an object: {err}")))?;
    let props = resolved
        .get("properties")
        .and_then(|v| v.as_object().ok())
        .ok_or_else(|| {
            policy_err(
                DEFAULT_BACKTEST_POLICY_SCHEMA_REL_PATH,
                format!("schema missing `properties` on {label}"),
            )
        })?;
    let req = resolved
        .get("required")
        .and_then(|v| v.as_array().ok())
        .ok_or_else(|| {
            policy_err(
                DEFAULT_BACKTEST_POLICY_SCHEMA_REL_PATH,
                format!("schema missing `required` on {label}"),
            )
        })?;
    for req_item in req {
        let key = req_item
            .as_str()
            .map_err(|err| policy_err(DEFAULT_BACKTEST_POLICY_SCHEMA_REL_PATH, err.to_string()))?;
        if !inst_map.contains_key(key) {
            return Err(policy_err(
                path,
                format!("missing required property `{key}` in {label}"),
            ));
        }
    }
    for key in inst_map.keys() {
        if !props.contains_key(key) {
            return Err(policy_err(
                path,
                format!("unknown property `{key}` in {label} (additionalProperties is false)"),
            ));
        }
    }
    Ok((props, inst_map))
}

fn prop_map<'a>(
    root_schema: &'a JsonMap,
    props: &'a JsonMap,
    key: &str,
) -> Result<&'a JsonMap, CliError> {
    let raw = props
        .get(key)
        .and_then(|v| v.as_object().ok())
        .ok_or_else(|| {
            policy_err(
                DEFAULT_BACKTEST_POLICY_SCHEMA_REL_PATH,
                format!("schema property `{key}` missing"),
            )
        })?;
    resolve_schema_node(root_schema, raw)
}

fn req_value<'a>(
    obj: &'a JsonMap,
    key: &str,
    path: &str,
    label: &str,
) -> Result<&'a WireJsonValue, CliError> {
    obj.get(key)
        .ok_or_else(|| policy_err(path, format!("missing required key `{key}` in {label}")))
}

fn decode_f64(
    root_schema: &JsonMap,
    props: &JsonMap,
    obj: &JsonMap,
    key: &str,
    path: &str,
    label: &str,
) -> Result<f64, CliError> {
    let prop_schema = prop_map(root_schema, props, key)?;
    let bounds = NumericBounds::from_schema(prop_schema, DEFAULT_BACKTEST_POLICY_SCHEMA_REL_PATH)?;
    let val = req_value(obj, key, path, label)?
        .as_f64_finite()
        .map_err(|err| {
            policy_err(
                path,
                format!("`{label}.{key}` must be finite number: {err}"),
            )
        })?;
    bounds.check(val, &format!("{label}.{key}"), path)?;
    Ok(val)
}

fn decode_u64(
    root_schema: &JsonMap,
    props: &JsonMap,
    obj: &JsonMap,
    key: &str,
    path: &str,
    label: &str,
) -> Result<u64, CliError> {
    let prop_schema = prop_map(root_schema, props, key)?;
    let bounds = NumericBounds::from_schema(prop_schema, DEFAULT_BACKTEST_POLICY_SCHEMA_REL_PATH)?;
    let raw = req_value(obj, key, path, label)?;
    let val = match raw {
        WireJsonValue::Number(WireJsonNumber::UnsignedInt(u)) => *u,
        _ => {
            return Err(policy_err(
                path,
                format!("`{label}.{key}` must be an exact non-negative integer"),
            ));
        }
    };
    bounds.check(val as f64, &format!("{label}.{key}"), path)?;
    Ok(val)
}

fn decode_i64(
    root_schema: &JsonMap,
    props: &JsonMap,
    obj: &JsonMap,
    key: &str,
    path: &str,
    label: &str,
) -> Result<i64, CliError> {
    let u = decode_u64(root_schema, props, obj, key, path, label)?;
    i64::try_from(u)
        .map_err(|_| policy_err(path, format!("`{label}.{key}` ({u}) exceeds i64::MAX")))
}

fn decode_u32(
    root_schema: &JsonMap,
    props: &JsonMap,
    obj: &JsonMap,
    key: &str,
    path: &str,
    label: &str,
) -> Result<u32, CliError> {
    let u = decode_u64(root_schema, props, obj, key, path, label)?;
    u32::try_from(u)
        .map_err(|_| policy_err(path, format!("`{label}.{key}` ({u}) exceeds u32::MAX")))
}

fn decode_usize(
    root_schema: &JsonMap,
    props: &JsonMap,
    obj: &JsonMap,
    key: &str,
    path: &str,
    label: &str,
) -> Result<usize, CliError> {
    let u = decode_u64(root_schema, props, obj, key, path, label)?;
    usize::try_from(u)
        .map_err(|_| policy_err(path, format!("`{label}.{key}` ({u}) exceeds usize::MAX")))
}

fn decode_bool(obj: &JsonMap, key: &str, path: &str, label: &str) -> Result<bool, CliError> {
    match req_value(obj, key, path, label)? {
        WireJsonValue::Bool(b) => Ok(*b),
        _ => Err(policy_err(path, format!("`{label}.{key}` must be boolean"))),
    }
}

fn decode_clean_str(obj: &JsonMap, key: &str, path: &str, label: &str) -> Result<String, CliError> {
    let s = req_value(obj, key, path, label)?
        .as_str()
        .map_err(|err| policy_err(path, format!("`{label}.{key}` must be string: {err}")))?;
    if s.is_empty() || s.contains('\n') || s.contains('\r') || s.trim() != s {
        return Err(policy_err(
            path,
            format!("`{label}.{key}` must be non-empty, trimmed, and free of newlines"),
        ));
    }
    Ok(String::from(s))
}

fn is_valid_slug(s: &str) -> bool {
    let bytes = s.as_bytes();
    (3..=64).contains(&bytes.len())
        && (bytes[0].is_ascii_lowercase() || bytes[0].is_ascii_digit())
        && bytes
            .iter()
            .all(|b| b.is_ascii_lowercase() || b.is_ascii_digit() || *b == b'-')
}

fn is_valid_utc_date_bytes(b: &[u8]) -> bool {
    if b.len() != 10 || b[4] != b'-' || b[7] != b'-' {
        return false;
    }
    if !b
        .iter()
        .enumerate()
        .all(|(i, c)| i == 4 || i == 7 || c.is_ascii_digit())
    {
        return false;
    }
    let year = u32::from(b[0] - b'0') * 1000
        + u32::from(b[1] - b'0') * 100
        + u32::from(b[2] - b'0') * 10
        + u32::from(b[3] - b'0');
    let month = u32::from(b[5] - b'0') * 10 + u32::from(b[6] - b'0');
    let day = u32::from(b[8] - b'0') * 10 + u32::from(b[9] - b'0');
    if year == 0 || !(1..=12).contains(&month) || day == 0 {
        return false;
    }
    let is_leap = (year.is_multiple_of(4) && !year.is_multiple_of(100)) || year.is_multiple_of(400);
    let max_day = match month {
        1 | 3 | 5 | 7 | 8 | 10 | 12 => 31,
        4 | 6 | 9 | 11 => 30,
        2 if is_leap => 29,
        2 => 28,
        _ => return false,
    };
    day <= max_day
}

fn is_valid_utc_date(s: &str) -> bool {
    s.is_ascii() && is_valid_utc_date_bytes(s.as_bytes())
}

fn is_valid_utc_timestamp(s: &str) -> bool {
    if !s.is_ascii() {
        return false;
    }
    let b = s.as_bytes();
    if b.len() != 20
        || !is_valid_utc_date_bytes(&b[0..10])
        || b[10] != b'T'
        || b[13] != b':'
        || b[16] != b':'
        || b[19] != b'Z'
        || ![11, 12, 14, 15, 17, 18]
            .into_iter()
            .all(|i| b[i].is_ascii_digit())
    {
        return false;
    }
    let Ok(hour) = s[11..13].parse::<u8>() else {
        return false;
    };
    let Ok(minute) = s[14..16].parse::<u8>() else {
        return false;
    };
    let Ok(second) = s[17..19].parse::<u8>() else {
        return false;
    };
    hour <= 23 && minute <= 59 && second <= 59
}

fn decode_hex_exact(
    s: &str,
    expected_len: usize,
    label: &str,
    path: &str,
) -> Result<Vec<u8>, CliError> {
    if s.len() != expected_len
        || !s
            .bytes()
            .all(|b| b.is_ascii_digit() || (b'a'..=b'f').contains(&b))
    {
        return Err(policy_err(
            path,
            format!("`{label}` must be exactly {expected_len} lowercase hex characters"),
        ));
    }
    let mut out = Vec::with_capacity(expected_len / 2);
    for pair in s.as_bytes().as_chunks::<2>().0 {
        let hi = hex_nibble(pair[0])
            .ok_or_else(|| policy_err(path, format!("invalid hex in `{label}`")))?;
        let lo = hex_nibble(pair[1])
            .ok_or_else(|| policy_err(path, format!("invalid hex in `{label}`")))?;
        out.push(hi * 16 + lo);
    }
    Ok(out)
}

fn hex_nibble(b: u8) -> Option<u8> {
    match b {
        b'0'..=b'9' => Some(b - b'0'),
        b'a'..=b'f' => Some(b - b'a' + 10),
        _ => None,
    }
}

fn decode_hex_u32(s: &str, label: &str, path: &str) -> Result<u32, CliError> {
    let bytes = decode_hex_exact(s, 8, label, path)?;
    let arr: [u8; 4] = bytes
        .try_into()
        .map_err(|_| policy_err(path, format!("`{label}` must decode to 4 bytes")))?;
    Ok(u32::from_be_bytes(arr))
}

/// Minimum usable SVG plot width after subtracting left and right margins.
pub(crate) const MIN_SVG_PLOT_WIDTH_PX: f64 = 360.0;

/// Minimum usable SVG plot height per panel.
pub(crate) const MIN_SVG_PLOT_HEIGHT_PX: f64 = 120.0;

/// Estimated average character width factor (fraction of font size in px).
pub(crate) const SVG_CHAR_WIDTH_FACTOR: f64 = 0.56;

/// Minimum horizontal clearance (px) between adjacent formatted X-axis tick labels.
pub(crate) const MIN_SVG_X_TICK_GAP_PX: f64 = 8.0;

/// Character count of an ISO-8601 UTC date tick label (`YYYY-MM-DD`).
pub(crate) const SVG_DATE_TICK_CHARS: f64 = 10.0;

/// Quantizes a finite coordinate or font size to `decimals` fractional digits matching SVG
/// decimal formatting (`{val:.decimals$}`).
pub(crate) fn quantize_svg_f64(val: f64, decimals: usize) -> f64 {
    if !val.is_finite() {
        return val;
    }
    let clean = if val == 0.0 { 0.0 } else { val };
    format!("{clean:.decimals$}")
        .parse::<f64>()
        .unwrap_or(clean)
}

/// Minimum usable plot width (px) required to fit `x_ticks` full `YYYY-MM-DD` labels at
/// serialized 1-decimal `tick_font_px` without horizontal overlap after coordinate quantization.
pub(crate) fn required_svg_plot_width_for_ticks_px(policy: &SvgRenderPolicy) -> f64 {
    let q_font = quantize_svg_f64(policy.tick_font_px, 1);
    let char_w = (q_font * SVG_CHAR_WIDTH_FACTOR).max(4.0);
    let label_w = SVG_DATE_TICK_CHARS * char_w;
    (policy.x_ticks as f64) * (label_w + MIN_SVG_X_TICK_GAP_PX) + 2.0
}

/// Computes the minimum top margin (px) required so the rendered title, subtitle, and first
/// panel title never overlap vertically.
pub(crate) fn required_svg_margin_top_px(policy: &SvgRenderPolicy) -> f64 {
    // Title baseline sits at `title_font_px + 10.0`.
    // Subtitle baseline sits at `title_font_px + subtitle_font_px + 16.0`.
    // First panel title baseline sits at `margin_top_px - 8.0`; its ascent extends by
    // `axis_label_font_px` above that baseline. Require >= 6.0 px vertical clearance between
    // subtitle baseline and first panel title top.
    let subtitle_baseline = policy.title_font_px + policy.subtitle_font_px + 16.0;
    subtitle_baseline + 6.0 + policy.axis_label_font_px + 8.0
}

pub(crate) fn is_valid_hex_color(s: &str) -> bool {
    let b = s.as_bytes();
    b.len() == 7 && b[0] == b'#' && b[1..].iter().all(u8::is_ascii_hexdigit)
}

pub(crate) fn validate_svg_render_policy_invariants(
    policy: &SvgRenderPolicy,
) -> Result<(), String> {
    let fields: &[(&str, f64)] = &[
        ("width_px", policy.width_px),
        ("panel_height_px", policy.panel_height_px),
        ("margin_left_px", policy.margin_left_px),
        ("margin_right_px", policy.margin_right_px),
        ("margin_top_px", policy.margin_top_px),
        ("margin_bottom_px", policy.margin_bottom_px),
        ("panel_gap_px", policy.panel_gap_px),
        ("title_font_px", policy.title_font_px),
        ("subtitle_font_px", policy.subtitle_font_px),
        ("axis_label_font_px", policy.axis_label_font_px),
        ("tick_font_px", policy.tick_font_px),
        ("legend_font_px", policy.legend_font_px),
        ("annotation_font_px", policy.annotation_font_px),
        ("primary_stroke_px", policy.primary_stroke_px),
        ("secondary_stroke_px", policy.secondary_stroke_px),
        ("grid_stroke_px", policy.grid_stroke_px),
        ("band_opacity", policy.band_opacity),
        ("highlight_opacity", policy.highlight_opacity),
    ];
    for &(name, val) in fields {
        if !val.is_finite() {
            return Err(format!("`svg_render.{name}` must be finite"));
        }
    }
    if policy.margin_left_px < 0.0
        || policy.margin_right_px < 0.0
        || policy.margin_top_px < 0.0
        || policy.margin_bottom_px < 0.0
        || policy.panel_gap_px < 0.0
    {
        return Err(String::from(
            "`svg_render` margins and panel gap must be non-negative",
        ));
    }
    let fonts = [
        ("title_font_px", policy.title_font_px),
        ("subtitle_font_px", policy.subtitle_font_px),
        ("axis_label_font_px", policy.axis_label_font_px),
        ("tick_font_px", policy.tick_font_px),
        ("legend_font_px", policy.legend_font_px),
        ("annotation_font_px", policy.annotation_font_px),
        ("primary_stroke_px", policy.primary_stroke_px),
        ("secondary_stroke_px", policy.secondary_stroke_px),
        ("grid_stroke_px", policy.grid_stroke_px),
    ];
    for (name, val) in fonts {
        if val <= 0.0 {
            return Err(format!("`svg_render.{name}` must be strictly positive"));
        }
    }
    if !(policy.band_opacity > 0.0 && policy.band_opacity <= 1.0)
        || !(policy.highlight_opacity > 0.0 && policy.highlight_opacity <= 1.0)
    {
        return Err(String::from("`svg_render` opacities must lie in (0, 1]"));
    }
    if policy.x_ticks < 2 || policy.y_ticks < 2 {
        return Err(String::from("`svg_render.{x,y}_ticks` must be >= 2"));
    }
    if policy.coordinate_decimals > 6 {
        return Err(String::from(
            "`svg_render.coordinate_decimals` must be <= 6",
        ));
    }
    let req_margin_top = required_svg_margin_top_px(policy);
    if !req_margin_top.is_finite() || policy.margin_top_px < req_margin_top {
        return Err(format!(
            "`svg_render.margin_top_px` ({:.2} px) must be >= {req_margin_top:.2} px to keep header/subtitle clear of first panel title",
            policy.margin_top_px
        ));
    }
    let req_panel_gap = policy.axis_label_font_px + policy.tick_font_px + 12.0;
    if !req_panel_gap.is_finite() || policy.panel_gap_px < req_panel_gap {
        return Err(format!(
            "`svg_render.panel_gap_px` ({:.2} px) must be >= {req_panel_gap:.2} px to keep panel titles clear of prior x-axis ticks",
            policy.panel_gap_px
        ));
    }
    let plot_w = policy.width_px - policy.margin_left_px - policy.margin_right_px;
    if !plot_w.is_finite() || plot_w < MIN_SVG_PLOT_WIDTH_PX {
        return Err(format!(
            "`svg_render` usable plot width ({plot_w:.2} px) must be >= {MIN_SVG_PLOT_WIDTH_PX:.1} px (width_px - margin_left_px - margin_right_px)"
        ));
    }
    let req_tick_plot_w = required_svg_plot_width_for_ticks_px(policy);
    if !req_tick_plot_w.is_finite() || plot_w < req_tick_plot_w {
        return Err(format!(
            "`svg_render` usable plot width ({plot_w:.2} px) must be >= {req_tick_plot_w:.2} px to fit {} full YYYY-MM-DD tick labels at {:.1} px without overlap",
            policy.x_ticks, policy.tick_font_px
        ));
    }
    if policy.panel_height_px < MIN_SVG_PLOT_HEIGHT_PX {
        return Err(format!(
            "`svg_render.panel_height_px` ({:.2} px) must be >= {MIN_SVG_PLOT_HEIGHT_PX:.1} px",
            policy.panel_height_px
        ));
    }
    let total_single_panel_h =
        policy.margin_top_px + policy.panel_height_px + policy.margin_bottom_px;
    if !total_single_panel_h.is_finite()
        || total_single_panel_h
            <= policy.margin_top_px + policy.margin_bottom_px + (MIN_SVG_PLOT_HEIGHT_PX - 1.0)
    {
        return Err(String::from(
            "`svg_render` canvas height must exceed margins plus minimum plot height",
        ));
    }
    let palette = &policy.palette;
    let colors: &[(&str, &str)] = &[
        ("background", &palette.background),
        ("surface", &palette.surface),
        ("text", &palette.text),
        ("muted_text", &palette.muted_text),
        ("grid", &palette.grid),
        ("axis", &palette.axis),
        ("realized", &palette.realized),
        ("v2_primary", &palette.v2_primary),
        ("v2_secondary", &palette.v2_secondary),
        ("legacy_v1", &palette.legacy_v1),
        ("warning", &palette.warning),
        ("positive", &palette.positive),
        ("accent_pink", &palette.accent_pink),
        ("accent_yellow", &palette.accent_yellow),
    ];
    for &(name, val) in colors {
        if !is_valid_hex_color(val) {
            return Err(format!(
                "`svg_render.palette.{name}` must be a #RRGGBB hex color, found `{val}`"
            ));
        }
    }
    Ok(())
}

fn decode_hex_color(obj: &JsonMap, key: &str, path: &str, label: &str) -> Result<String, CliError> {
    let s = decode_clean_str(obj, key, path, label)?;
    if !is_valid_hex_color(&s) {
        return Err(policy_err(
            path,
            format!("`{label}.{key}` must be a #RRGGBB hex color, found `{s}`"),
        ));
    }
    Ok(s)
}

fn decode_conservation(
    root_schema: &JsonMap,
    schema_obj: &JsonMap,
    val: &WireJsonValue,
    path: &str,
    label: &str,
) -> Result<ConservationTolerancePolicy, CliError> {
    let (props, map) = check_closed_object(root_schema, schema_obj, val, path, label)?;
    Ok(ConservationTolerancePolicy {
        btc_abs_tol: decode_f64(root_schema, props, map, "btc_abs_tol", path, label)?,
        btc_rel_tol: decode_f64(root_schema, props, map, "btc_rel_tol", path, label)?,
        usd_abs_tol: decode_f64(root_schema, props, map, "usd_abs_tol", path, label)?,
        usd_rel_tol: decode_f64(root_schema, props, map, "usd_rel_tol", path, label)?,
    })
}

fn decode_bootstrap(
    root_schema: &JsonMap,
    schema_obj: &JsonMap,
    val: &WireJsonValue,
    path: &str,
    label: &str,
) -> Result<StationaryBootstrap, CliError> {
    let (props, map) = check_closed_object(root_schema, schema_obj, val, path, label)?;
    let mean_block_length =
        decode_usize(root_schema, props, map, "mean_block_length", path, label)?;
    let replications = decode_usize(root_schema, props, map, "replications", path, label)?;
    let seed_hex = decode_clean_str(map, "seed_hex", path, label)?;
    let seed_bytes = decode_hex_exact(&seed_hex, 64, &format!("{label}.seed_hex"), path)?;
    let seed: [u8; 32] = seed_bytes
        .try_into()
        .map_err(|_| policy_err(path, format!("`{label}.seed_hex` must decode to 32 bytes")))?;
    Ok(StationaryBootstrap {
        mean_block_length,
        replications,
        seed,
    })
}

fn is_valid_rel_path_grammar(s: &str, suffix: &str, allow_uppercase: bool) -> bool {
    if s.contains("..") {
        return false;
    }
    let Some(stem) = s.strip_suffix(suffix) else {
        return false;
    };
    let b = stem.as_bytes();
    // Exact schema grammar: ^[a-z0-9][a-z0-9._/-]{2,127}\.json$ (or [a-zA-Z0-9] for .md)
    // Total stem length before suffix is 1 + [2..=127] = 3..=128 bytes.
    if !(3..=128).contains(&b.len()) {
        return false;
    }
    let valid_first = |c: u8| {
        c.is_ascii_lowercase() || c.is_ascii_digit() || (allow_uppercase && c.is_ascii_uppercase())
    };
    let valid_rest = |c: u8| valid_first(c) || matches!(c, b'.' | b'_' | b'/' | b'-');
    if !valid_first(b[0]) || !b[1..].iter().all(|&c| valid_rest(c)) {
        return false;
    }
    stem.split('/').all(|seg| !seg.is_empty() && seg != ".")
}

fn decode_rel_path_checked(
    obj: &JsonMap,
    key: &str,
    suffix: &str,
    path: &str,
) -> Result<String, CliError> {
    let s = decode_clean_str(obj, key, path, "root")?;
    let allow_uppercase = suffix == ".md";
    if !is_valid_rel_path_grammar(&s, suffix, allow_uppercase) {
        return Err(policy_err(
            path,
            format!(
                "`{key}` (`{s}`) does not match required schema relative `{suffix}` path grammar"
            ),
        ));
    }
    if suffix == ".json" {
        validate_safe_rel_json_path(&s)
            .map_err(|err| policy_err(path, format!("invalid `{key}` path: {err}")))?;
    }
    Ok(s)
}

fn decode_unique_cohort_indices(
    root_schema: &JsonMap,
    props: &JsonMap,
    obj: &JsonMap,
    key: &str,
    label: &str,
    path: &str,
) -> Result<Vec<usize>, CliError> {
    let prop_schema = prop_map(root_schema, props, key)?;
    let items_schema = prop_schema
        .get("items")
        .and_then(|v| v.as_object().ok())
        .ok_or_else(|| {
            policy_err(
                DEFAULT_BACKTEST_POLICY_SCHEMA_REL_PATH,
                format!("schema property `{key}` missing `items` object"),
            )
        })?;
    let bounds = NumericBounds::from_schema(items_schema, DEFAULT_BACKTEST_POLICY_SCHEMA_REL_PATH)?;
    let arr_val = req_value(obj, key, path, label)?;
    let items = arr_val
        .as_array()
        .map_err(|err| policy_err(path, format!("`{label}.{key}` must be an array: {err}")))?;
    if items.is_empty() {
        return Err(policy_err(
            path,
            format!("`{label}.{key}` must be non-empty"),
        ));
    }
    let mut seen = BTreeSet::new();
    let mut out = Vec::with_capacity(items.len());
    for item in items {
        let WireJsonValue::Number(WireJsonNumber::UnsignedInt(u)) = item else {
            return Err(policy_err(
                path,
                format!("`{label}.{key}` elements must be non-negative integers"),
            ));
        };
        bounds.check(*u as f64, &format!("{label}.{key}[]"), path)?;
        let idx = usize::try_from(*u)
            .map_err(|_| policy_err(path, format!("`{label}.{key}` element exceeds usize")))?;
        if !seen.insert(idx) {
            return Err(policy_err(
                path,
                format!("duplicate cohort index {idx} in `{label}.{key}`"),
            ));
        }
        out.push(idx);
    }
    Ok(out)
}

fn validate_and_decode_backtest_policy(
    schema_wire: &WireJsonValue,
    policy_wire: &WireJsonValue,
    path: &str,
    policy_sha256: String,
) -> Result<BacktestPolicy, CliError> {
    let root_schema = schema_wire.as_object().map_err(|err| {
        policy_err(
            DEFAULT_BACKTEST_POLICY_SCHEMA_REL_PATH,
            format!("schema root must be an object: {err}"),
        )
    })?;
    let (props, obj) = check_closed_object(root_schema, root_schema, policy_wire, path, "root")?;

    let schema_id = decode_clean_str(obj, "$schema", path, "root")?;
    let allowed_schema_ids = prop_map(root_schema, props, "$schema")?
        .get("enum")
        .and_then(|v| v.as_array().ok())
        .ok_or_else(|| {
            policy_err(
                DEFAULT_BACKTEST_POLICY_SCHEMA_REL_PATH,
                "schema `$schema.enum` missing",
            )
        })?;
    let schema_id_ok = allowed_schema_ids
        .iter()
        .any(|v| v.as_str().ok() == Some(schema_id.as_str()));
    if !schema_id_ok {
        return Err(policy_err(
            path,
            format!("`$schema` value `{schema_id}` is not permitted"),
        ));
    }

    let expected_ver = prop_map(root_schema, props, "schema_version")?
        .get("const")
        .and_then(|v| v.as_str().ok())
        .ok_or_else(|| {
            policy_err(
                DEFAULT_BACKTEST_POLICY_SCHEMA_REL_PATH,
                "schema `schema_version.const` missing",
            )
        })?;
    let schema_version = decode_clean_str(obj, "schema_version", path, "root")?;
    if schema_version != expected_ver {
        return Err(policy_err(
            path,
            format!("`schema_version` must be `{expected_ver}`, found `{schema_version}`"),
        ));
    }

    let policy_id = decode_clean_str(obj, "policy_id", path, "root")?;
    if !is_valid_slug(&policy_id) {
        return Err(policy_err(
            path,
            format!("`policy_id` `{policy_id}` must match slug pattern"),
        ));
    }

    let ex_ante_scenario_rel_path =
        decode_rel_path_checked(obj, "ex_ante_scenario_rel_path", ".json", path)?;
    let evaluation_manifest_rel_path =
        decode_rel_path_checked(obj, "evaluation_manifest_rel_path", ".json", path)?;
    let cftc_cot_manifest_rel_path =
        decode_rel_path_checked(obj, "cftc_cot_manifest_rel_path", ".json", path)?;
    let legacy_provenance_rel_path =
        decode_rel_path_checked(obj, "legacy_provenance_rel_path", ".md", path)?;

    let origin_cutoff_utc = decode_clean_str(obj, "origin_cutoff_utc", path, "root")?;
    if !is_valid_utc_timestamp(&origin_cutoff_utc) {
        return Err(policy_err(
            path,
            "`origin_cutoff_utc` must be YYYY-MM-DDTHH:MM:SSZ",
        ));
    }
    let hindcast_start_date_utc = decode_clean_str(obj, "hindcast_start_date_utc", path, "root")?;
    if !is_valid_utc_date(&hindcast_start_date_utc) {
        return Err(policy_err(
            path,
            "`hindcast_start_date_utc` must be YYYY-MM-DD",
        ));
    }
    let hindcast_end_date_utc = decode_clean_str(obj, "hindcast_end_date_utc", path, "root")?;
    if !is_valid_utc_date(&hindcast_end_date_utc) {
        return Err(policy_err(
            path,
            "`hindcast_end_date_utc` must be YYYY-MM-DD",
        ));
    }
    if hindcast_start_date_utc > hindcast_end_date_utc {
        return Err(policy_err(
            path,
            "`hindcast_start_date_utc` must not exceed `hindcast_end_date_utc`",
        ));
    }
    let evaluation_as_of_utc = decode_clean_str(obj, "evaluation_as_of_utc", path, "root")?;
    if !is_valid_utc_timestamp(&evaluation_as_of_utc) {
        return Err(policy_err(
            path,
            "`evaluation_as_of_utc` must be YYYY-MM-DDTHH:MM:SSZ",
        ));
    }
    if evaluation_as_of_utc <= origin_cutoff_utc {
        return Err(policy_err(
            path,
            "`evaluation_as_of_utc` must be strictly after `origin_cutoff_utc`",
        ));
    }

    let default_hindcast_paths = decode_u32(
        root_schema,
        props,
        obj,
        "default_hindcast_paths",
        path,
        "root",
    )?;
    let default_ablation_paths = decode_u32(
        root_schema,
        props,
        obj,
        "default_ablation_paths",
        path,
        "root",
    )?;

    let hindcast = decode_hindcast_config(
        root_schema,
        prop_map(root_schema, props, "hindcast")?,
        req_value(obj, "hindcast", path, "root")?,
        path,
    )?;
    let consensus_replay = decode_consensus_replay_config(
        root_schema,
        prop_map(root_schema, props, "consensus_replay")?,
        req_value(obj, "consensus_replay", path, "root")?,
        path,
    )?;
    let scorecard = decode_scorecard_config(
        root_schema,
        prop_map(root_schema, props, "scorecard")?,
        req_value(obj, "scorecard", path, "root")?,
        path,
    )?;
    let ablation = decode_ablation_config(
        root_schema,
        prop_map(root_schema, props, "ablation")?,
        req_value(obj, "ablation", path, "root")?,
        path,
    )?;
    let early_warning = decode_early_warning_config(
        root_schema,
        prop_map(root_schema, props, "early_warning")?,
        req_value(obj, "early_warning", path, "root")?,
        path,
    )?;
    let svg_render = decode_svg_render_config(
        root_schema,
        prop_map(root_schema, props, "svg_render")?,
        req_value(obj, "svg_render", path, "root")?,
        path,
    )?;

    Ok(BacktestPolicy {
        policy_id,
        policy_sha256,
        ex_ante_scenario_rel_path,
        evaluation_manifest_rel_path,
        cftc_cot_manifest_rel_path,
        legacy_provenance_rel_path,
        origin_cutoff_utc,
        hindcast_start_date_utc,
        hindcast_end_date_utc,
        evaluation_as_of_utc,
        default_hindcast_paths,
        default_ablation_paths,
        hindcast,
        consensus_replay,
        scorecard,
        ablation,
        early_warning,
        svg_render,
    })
}

fn decode_hindcast_config(
    root_schema: &JsonMap,
    schema_obj: &JsonMap,
    val: &WireJsonValue,
    path: &str,
) -> Result<HindcastPolicyConfig, CliError> {
    let label = "hindcast";
    let (props, obj) = check_closed_object(root_schema, schema_obj, val, path, label)?;
    let ai_pivot_cohort_indices = decode_unique_cohort_indices(
        root_schema,
        props,
        obj,
        "ai_pivot_cohort_indices",
        label,
        path,
    )?;
    let pure_play_cohort_indices = decode_unique_cohort_indices(
        root_schema,
        props,
        obj,
        "pure_play_cohort_indices",
        label,
        path,
    )?;
    let ai_set: BTreeSet<usize> = ai_pivot_cohort_indices.iter().copied().collect();
    if pure_play_cohort_indices.iter().any(|i| ai_set.contains(i)) {
        return Err(policy_err(
            path,
            "`hindcast.ai_pivot_cohort_indices` and `pure_play_cohort_indices` must be disjoint",
        ));
    }
    let (grid_props, grid_obj) = check_closed_object(
        root_schema,
        prop_map(root_schema, props, "price_bin_grid")?,
        req_value(obj, "price_bin_grid", path, label)?,
        path,
        "hindcast.price_bin_grid",
    )?;
    Ok(HindcastPolicyConfig {
        max_substeps_per_day: decode_u32(
            root_schema,
            props,
            obj,
            "max_substeps_per_day",
            path,
            label,
        )?,
        max_completed_epochs_per_path: decode_usize(
            root_schema,
            props,
            obj,
            "max_completed_epochs_per_path",
            path,
            label,
        )?,
        max_retained_path_day_records: decode_usize(
            root_schema,
            props,
            obj,
            "max_retained_path_day_records",
            path,
            label,
        )?,
        max_workspace_bytes: decode_usize(
            root_schema,
            props,
            obj,
            "max_workspace_bytes",
            path,
            label,
        )?,
        conservation_tolerances: decode_conservation(
            root_schema,
            prop_map(root_schema, props, "conservation_tolerances")?,
            req_value(obj, "conservation_tolerances", path, label)?,
            path,
            "hindcast.conservation_tolerances",
        )?,
        ai_pivot_cohort_indices,
        pure_play_cohort_indices,
        price_bin_grid: PriceBinGridPolicy {
            lower_bound_usd: decode_f64(
                root_schema,
                grid_props,
                grid_obj,
                "lower_bound_usd",
                path,
                "hindcast.price_bin_grid",
            )?,
            bin_width_usd: decode_f64(
                root_schema,
                grid_props,
                grid_obj,
                "bin_width_usd",
                path,
                "hindcast.price_bin_grid",
            )?,
            bin_count: decode_usize(
                root_schema,
                grid_props,
                grid_obj,
                "bin_count",
                path,
                "hindcast.price_bin_grid",
            )?,
        },
        exit_cascade_window_days: decode_usize(
            root_schema,
            props,
            obj,
            "exit_cascade_window_days",
            path,
            label,
        )?,
    })
}

fn decode_consensus_replay_config(
    root_schema: &JsonMap,
    schema_obj: &JsonMap,
    val: &WireJsonValue,
    path: &str,
) -> Result<ConsensusReplayConfig, CliError> {
    let label = "consensus_replay";
    let (props, obj) = check_closed_object(root_schema, schema_obj, val, path, label)?;
    let pow_limit_nbits = decode_hex_u32(
        &decode_clean_str(obj, "pow_limit_nbits_hex", path, label)?,
        "consensus_replay.pow_limit_nbits_hex",
        path,
    )?;
    let version_top_bits_mask = decode_hex_u32(
        &decode_clean_str(obj, "bip110_version_top_bits_mask_hex", path, label)?,
        "consensus_replay.bip110_version_top_bits_mask_hex",
        path,
    )?;
    let version_top_bits_expected = decode_hex_u32(
        &decode_clean_str(obj, "bip110_version_top_bits_expected_hex", path, label)?,
        "consensus_replay.bip110_version_top_bits_expected_hex",
        path,
    )?;
    let signal_bit = decode_u64(root_schema, props, obj, "bip110_signal_bit", path, label)?;
    let signal_bit_u8 = u8::try_from(signal_bit)
        .map_err(|_| policy_err(path, "`consensus_replay.bip110_signal_bit` exceeds u8"))?;
    Ok(ConsensusReplayConfig {
        pow_params: PowConsensusParams {
            pow_limit_nbits,
            target_timespan_seconds: decode_i64(
                root_schema,
                props,
                obj,
                "target_timespan_seconds",
                path,
                label,
            )?,
            retarget_interval_blocks: decode_u32(
                root_schema,
                props,
                obj,
                "retarget_interval_blocks",
                path,
                label,
            )?,
            min_timespan_divisor: decode_i64(
                root_schema,
                props,
                obj,
                "min_timespan_divisor",
                path,
                label,
            )?,
            max_timespan_multiplier: decode_i64(
                root_schema,
                props,
                obj,
                "max_timespan_multiplier",
                path,
                label,
            )?,
            no_retargeting: decode_bool(obj, "no_retargeting", path, label)?,
            bip54_timewarp: Some(Bip54TimewarpPolicy {
                max_period_start_backwarp_seconds: decode_i64(
                    root_schema,
                    props,
                    obj,
                    "bip54_max_period_start_backwarp_seconds",
                    path,
                    label,
                )?,
                enforce_period_end_monotonicity: decode_bool(
                    obj,
                    "bip54_enforce_period_end_monotonicity",
                    path,
                    label,
                )?,
            }),
            bip94_boundary_grace_seconds: Some(decode_i64(
                root_schema,
                props,
                obj,
                "bip94_boundary_grace_seconds",
                path,
                label,
            )?),
        },
        bip110_params: Bip110DeploymentParams {
            period_blocks: decode_u32(
                root_schema,
                props,
                obj,
                "bip110_period_blocks",
                path,
                label,
            )?,
            started_start_height: decode_u32(
                root_schema,
                props,
                obj,
                "bip110_started_start_height",
                path,
                label,
            )?,
            lock_in_threshold_blocks: decode_u32(
                root_schema,
                props,
                obj,
                "bip110_lock_in_threshold_blocks",
                path,
                label,
            )?,
            max_activation_height: decode_u32(
                root_schema,
                props,
                obj,
                "bip110_max_activation_height",
                path,
                label,
            )?,
            active_duration_blocks: decode_u32(
                root_schema,
                props,
                obj,
                "bip110_active_duration_blocks",
                path,
                label,
            )?,
            version_top_bits_mask,
            version_top_bits_expected,
            signal_bit: signal_bit_u8,
        },
        difficulty_rel_tol: decode_f64(root_schema, props, obj, "difficulty_rel_tol", path, label)?,
        activation_threshold_abs_tol: decode_f64(
            root_schema,
            props,
            obj,
            "activation_threshold_abs_tol",
            path,
            label,
        )?,
    })
}

fn decode_miner_ticker_list(
    arr_val: &WireJsonValue,
    label: &str,
    path: &str,
) -> Result<Vec<MinerTicker>, CliError> {
    let items = arr_val
        .as_array()
        .map_err(|err| policy_err(path, format!("`{label}` must be an array: {err}")))?;
    if items.is_empty() {
        return Err(policy_err(path, format!("`{label}` must be non-empty")));
    }
    let mut seen = BTreeSet::new();
    let mut out = Vec::with_capacity(items.len());
    for item in items {
        let s = item
            .as_str()
            .map_err(|err| policy_err(path, format!("`{label}` element must be string: {err}")))?;
        let ticker = MinerTicker::parse(s)
            .ok_or_else(|| policy_err(path, format!("unknown miner ticker `{s}` in `{label}`")))?;
        if !seen.insert(s) {
            return Err(policy_err(
                path,
                format!("duplicate ticker `{s}` in `{label}`"),
            ));
        }
        out.push(ticker);
    }
    Ok(out)
}

fn parse_legacy_miner(s: &str) -> Option<LegacyNamedMiner> {
    match s {
        "WULF" => Some(LegacyNamedMiner::Wulf),
        "CIFR" => Some(LegacyNamedMiner::Cifr),
        "CORZ" => Some(LegacyNamedMiner::Corz),
        "MARA" => Some(LegacyNamedMiner::Mara),
        "RIOT" => Some(LegacyNamedMiner::Riot),
        "CLSK" => Some(LegacyNamedMiner::Clsk),
        _ => None,
    }
}

fn decode_scorecard_config(
    root_schema: &JsonMap,
    schema_obj: &JsonMap,
    val: &WireJsonValue,
    path: &str,
) -> Result<ScorecardPolicyConfig, CliError> {
    let label = "scorecard";
    let (props, obj) = check_closed_object(root_schema, schema_obj, val, path, label)?;
    let ai_pivot_tickers = decode_miner_ticker_list(
        req_value(obj, "ai_pivot_tickers", path, label)?,
        "scorecard.ai_pivot_tickers",
        path,
    )?;
    let pure_play_tickers = decode_miner_ticker_list(
        req_value(obj, "pure_play_tickers", path, label)?,
        "scorecard.pure_play_tickers",
        path,
    )?;

    let cik_schema = prop_map(root_schema, props, "treasury_entity_ciks")?
        .get("items")
        .and_then(|v| v.as_object().ok())
        .ok_or_else(|| {
            policy_err(
                DEFAULT_BACKTEST_POLICY_SCHEMA_REL_PATH,
                "missing items on treasury_entity_ciks",
            )
        })?;
    let cik_items = req_value(obj, "treasury_entity_ciks", path, label)?
        .as_array()
        .map_err(|err| {
            policy_err(
                path,
                format!("`scorecard.treasury_entity_ciks` must be array: {err}"),
            )
        })?;
    if cik_items.is_empty() {
        return Err(policy_err(
            path,
            "`scorecard.treasury_entity_ciks` must be non-empty",
        ));
    }
    let mut treasury_entity_ciks = Vec::with_capacity(cik_items.len());
    for item in cik_items {
        let (_, entry) = check_closed_object(
            root_schema,
            cik_schema,
            item,
            path,
            "scorecard.treasury_entity_ciks[]",
        )?;
        let entity_id =
            decode_clean_str(entry, "entity_id", path, "scorecard.treasury_entity_ciks[]")?;
        if !is_valid_slug(&entity_id) {
            return Err(policy_err(
                path,
                format!("invalid entity_id slug `{entity_id}`"),
            ));
        }
        let issuer_cik = decode_clean_str(
            entry,
            "issuer_cik",
            path,
            "scorecard.treasury_entity_ciks[]",
        )?;
        if issuer_cik.len() != 10 || !issuer_cik.bytes().all(|b| b.is_ascii_digit()) {
            return Err(policy_err(
                path,
                format!("invalid 10-digit SEC CIK `{issuer_cik}`"),
            ));
        }
        treasury_entity_ciks.push((entity_id, issuer_cik));
    }

    let lm_schema = prop_map(root_schema, props, "legacy_miner_cohort_indices")?
        .get("items")
        .and_then(|v| v.as_object().ok())
        .ok_or_else(|| {
            policy_err(
                DEFAULT_BACKTEST_POLICY_SCHEMA_REL_PATH,
                "missing items on legacy_miner_cohort_indices",
            )
        })?;
    let lm_items = req_value(obj, "legacy_miner_cohort_indices", path, label)?
        .as_array()
        .map_err(|err| {
            policy_err(
                path,
                format!("`scorecard.legacy_miner_cohort_indices` must be array: {err}"),
            )
        })?;
    if lm_items.len() != 6 {
        return Err(policy_err(
            path,
            "`scorecard.legacy_miner_cohort_indices` must contain all 6 named miners",
        ));
    }
    let mut legacy_miner_cohort_indices = Vec::with_capacity(6);
    let mut seen_miners = BTreeSet::new();
    for item in lm_items {
        let (item_props, entry) = check_closed_object(
            root_schema,
            lm_schema,
            item,
            path,
            "scorecard.legacy_miner_cohort_indices[]",
        )?;
        let miner_str = decode_clean_str(
            entry,
            "miner",
            path,
            "scorecard.legacy_miner_cohort_indices[]",
        )?;
        let miner = parse_legacy_miner(&miner_str)
            .ok_or_else(|| policy_err(path, format!("unknown legacy miner `{miner_str}`")))?;
        if !seen_miners.insert(miner_str) {
            return Err(policy_err(
                path,
                "duplicate miner in `scorecard.legacy_miner_cohort_indices`",
            ));
        }
        let cohort_index = decode_usize(
            root_schema,
            item_props,
            entry,
            "cohort_index",
            path,
            "scorecard.legacy_miner_cohort_indices[]",
        )?;
        legacy_miner_cohort_indices.push((miner, cohort_index));
    }

    let r10_items = req_value(obj, "row10_filing_period_end_dates_utc", path, label)?
        .as_array()
        .map_err(|err| {
            policy_err(
                path,
                format!("`scorecard.row10_filing_period_end_dates_utc` must be array: {err}"),
            )
        })?;
    if r10_items.is_empty() {
        return Err(policy_err(
            path,
            "`scorecard.row10_filing_period_end_dates_utc` must be non-empty",
        ));
    }
    let mut row10_filing_period_end_dates_utc = Vec::with_capacity(r10_items.len());
    let mut seen_dates = BTreeSet::new();
    for item in r10_items {
        let s = item
            .as_str()
            .map_err(|err| policy_err(path, format!("row10 date must be string: {err}")))?;
        if !is_valid_utc_date(s) || !seen_dates.insert(s) {
            return Err(policy_err(
                path,
                format!("invalid or duplicate row10 date `{s}`"),
            ));
        }
        row10_filing_period_end_dates_utc.push(String::from(s));
    }

    let row11_focus_window_start_utc =
        decode_clean_str(obj, "row11_focus_window_start_utc", path, label)?;
    let row11_focus_window_end_utc =
        decode_clean_str(obj, "row11_focus_window_end_utc", path, label)?;
    if !is_valid_utc_date(&row11_focus_window_start_utc)
        || !is_valid_utc_date(&row11_focus_window_end_utc)
        || row11_focus_window_start_utc > row11_focus_window_end_utc
    {
        return Err(policy_err(
            path,
            "invalid `scorecard.row11_focus_window_{start,end}_utc` dates",
        ));
    }

    Ok(ScorecardPolicyConfig {
        legacy_cascade_conservation_abs_tol: decode_f64(
            root_schema,
            props,
            obj,
            "legacy_cascade_conservation_abs_tol",
            path,
            label,
        )?,
        hac_max_lag_daily: decode_usize(root_schema, props, obj, "hac_max_lag_daily", path, label)?,
        hac_max_lag_sessions: decode_usize(
            root_schema,
            props,
            obj,
            "hac_max_lag_sessions",
            path,
            label,
        )?,
        hac_max_lag_epochs: decode_usize(
            root_schema,
            props,
            obj,
            "hac_max_lag_epochs",
            path,
            label,
        )?,
        hac_max_lag_cftc_weeks: decode_usize(
            root_schema,
            props,
            obj,
            "hac_max_lag_cftc_weeks",
            path,
            label,
        )?,
        bootstrap_daily: decode_bootstrap(
            root_schema,
            prop_map(root_schema, props, "bootstrap_daily")?,
            req_value(obj, "bootstrap_daily", path, label)?,
            path,
            "scorecard.bootstrap_daily",
        )?,
        bootstrap_sessions: decode_bootstrap(
            root_schema,
            prop_map(root_schema, props, "bootstrap_sessions")?,
            req_value(obj, "bootstrap_sessions", path, label)?,
            path,
            "scorecard.bootstrap_sessions",
        )?,
        bootstrap_epochs: decode_bootstrap(
            root_schema,
            prop_map(root_schema, props, "bootstrap_epochs")?,
            req_value(obj, "bootstrap_epochs", path, label)?,
            path,
            "scorecard.bootstrap_epochs",
        )?,
        bootstrap_cftc_weeks: decode_bootstrap(
            root_schema,
            prop_map(root_schema, props, "bootstrap_cftc_weeks")?,
            req_value(obj, "bootstrap_cftc_weeks", path, label)?,
            path,
            "scorecard.bootstrap_cftc_weeks",
        )?,
        bootstrap_ci_alpha: decode_f64(root_schema, props, obj, "bootstrap_ci_alpha", path, label)?,
        max_bootstrap_replications: decode_usize(
            root_schema,
            props,
            obj,
            "max_bootstrap_replications",
            path,
            label,
        )?,
        ai_pivot_tickers,
        pure_play_tickers,
        treasury_entity_ciks,
        legacy_miner_cohort_indices,
        row10_filing_period_end_dates_utc,
        row11_focus_window_start_utc,
        row11_focus_window_end_utc,
        binomial_ci_alpha: decode_f64(root_schema, props, obj, "binomial_ci_alpha", path, label)?,
        binomial_ci_abs_tol: decode_f64(
            root_schema,
            props,
            obj,
            "binomial_ci_abs_tol",
            path,
            label,
        )?,
        max_binomial_window_blocks: decode_u32(
            root_schema,
            props,
            obj,
            "max_binomial_window_blocks",
            path,
            label,
        )?,
        baseline_difficulty_rel_tol: decode_f64(
            root_schema,
            props,
            obj,
            "baseline_difficulty_rel_tol",
            path,
            label,
        )?,
    })
}

fn decode_ablation_config(
    root_schema: &JsonMap,
    schema_obj: &JsonMap,
    val: &WireJsonValue,
    path: &str,
) -> Result<AblationPolicyConfig, CliError> {
    let label = "ablation";
    let (props, obj) = check_closed_object(root_schema, schema_obj, val, path, label)?;
    let expected_design = prop_map(root_schema, props, "design_mode")?
        .get("const")
        .and_then(|v| v.as_str().ok())
        .ok_or_else(|| {
            policy_err(
                DEFAULT_BACKTEST_POLICY_SCHEMA_REL_PATH,
                "schema `ablation.design_mode.const` missing",
            )
        })?;
    let design_str = decode_clean_str(obj, "design_mode", path, label)?;
    if design_str != expected_design {
        return Err(policy_err(
            path,
            format!("`ablation.design_mode` must be `{expected_design}`, found `{design_str}`"),
        ));
    }
    let design_mode = match design_str.as_str() {
        "full_factorial_32" => AblationDesignMode::FullFactorial32,
        other => {
            return Err(policy_err(
                path,
                format!("unsupported `ablation.design_mode`: `{other}`"),
            ));
        }
    };
    Ok(AblationPolicyConfig {
        design_mode,
        continuous_daa_policy: ContinuousDaaProxyPolicy {
            adjustment_rate_per_day: decode_f64(
                root_schema,
                props,
                obj,
                "continuous_daa_adjustment_rate_per_day",
                path,
                label,
            )?,
            min_difficulty_factor: decode_f64(
                root_schema,
                props,
                obj,
                "continuous_daa_min_difficulty_factor",
                path,
                label,
            )?,
        },
        conservation_tolerances: decode_conservation(
            root_schema,
            prop_map(root_schema, props, "conservation_tolerances")?,
            req_value(obj, "conservation_tolerances", path, label)?,
            path,
            "ablation.conservation_tolerances",
        )?,
        max_total_step_evaluations: decode_u64(
            root_schema,
            props,
            obj,
            "max_total_step_evaluations",
            path,
            label,
        )?,
        max_workspace_bytes: decode_usize(
            root_schema,
            props,
            obj,
            "max_workspace_bytes",
            path,
            label,
        )?,
        max_substeps_per_day: decode_u32(
            root_schema,
            props,
            obj,
            "max_substeps_per_day",
            path,
            label,
        )?,
    })
}

fn decode_early_warning_config(
    root_schema: &JsonMap,
    schema_obj: &JsonMap,
    val: &WireJsonValue,
    path: &str,
) -> Result<EarlyWarningPolicyConfig, CliError> {
    let label = "early_warning";
    let (props, obj) = check_closed_object(root_schema, schema_obj, val, path, label)?;
    let event_items = req_value(obj, "approved_index_deletion_event_types", path, label)?
        .as_array()
        .map_err(|err| {
            policy_err(
                path,
                format!("`early_warning.approved_index_deletion_event_types` must be array: {err}"),
            )
        })?;
    if event_items.is_empty() {
        return Err(policy_err(
            path,
            "`early_warning.approved_index_deletion_event_types` must be non-empty",
        ));
    }
    let mut approved_index_deletion_event_types = BTreeSet::new();
    for item in event_items {
        let s = item
            .as_str()
            .map_err(|err| policy_err(path, format!("event type must be string: {err}")))?;
        if !is_valid_slug(s) || !approved_index_deletion_event_types.insert(String::from(s)) {
            return Err(policy_err(
                path,
                format!("invalid or duplicate event type `{s}`"),
            ));
        }
    }
    let min_pillars_u64 = decode_u64(
        root_schema,
        props,
        obj,
        "composite_min_active_pillars_warning",
        path,
        label,
    )?;
    let composite_min_active_pillars_warning = u8::try_from(min_pillars_u64).map_err(|_| {
        policy_err(
            path,
            "`early_warning.composite_min_active_pillars_warning` exceeds u8",
        )
    })?;
    Ok(EarlyWarningPolicyConfig {
        approved_index_deletion_event_types,
        min_sub_marginal_fleet_share_warning: decode_f64(
            root_schema,
            props,
            obj,
            "min_sub_marginal_fleet_share_warning",
            path,
            label,
        )?,
        hashrate_retreat_phi_threshold: decode_f64(
            root_schema,
            props,
            obj,
            "hashrate_retreat_phi_threshold",
            path,
            label,
        )?,
        hashprice_forward_horizon_days: decode_usize(
            root_schema,
            props,
            obj,
            "hashprice_forward_horizon_days",
            path,
            label,
        )?,
        daily_phi_dilation_warning_threshold: decode_f64(
            root_schema,
            props,
            obj,
            "daily_phi_dilation_warning_threshold",
            path,
            label,
        )?,
        daily_dilation_forward_horizon_days: decode_usize(
            root_schema,
            props,
            obj,
            "daily_dilation_forward_horizon_days",
            path,
            label,
        )?,
        epoch_dilation_event_threshold: decode_f64(
            root_schema,
            props,
            obj,
            "epoch_dilation_event_threshold",
            path,
            label,
        )?,
        etf_negative_momentum_warning_threshold: decode_f64(
            root_schema,
            props,
            obj,
            "etf_negative_momentum_warning_threshold",
            path,
            label,
        )?,
        etf_acute_outflow_event_btc: decode_f64(
            root_schema,
            props,
            obj,
            "etf_acute_outflow_event_btc",
            path,
            label,
        )?,
        etf_forward_horizon_sessions: decode_usize(
            root_schema,
            props,
            obj,
            "etf_forward_horizon_sessions",
            path,
            label,
        )?,
        cme_pre_interval_lookback_sessions: decode_usize(
            root_schema,
            props,
            obj,
            "cme_pre_interval_lookback_sessions",
            path,
            label,
        )?,
        cme_acute_oi_unwind_btc: decode_f64(
            root_schema,
            props,
            obj,
            "cme_acute_oi_unwind_btc",
            path,
            label,
        )?,
        mnav_parity_warning_threshold: decode_f64(
            root_schema,
            props,
            obj,
            "mnav_parity_warning_threshold",
            path,
            label,
        )?,
        treasury_sale_pre_window_lookback_days: decode_usize(
            root_schema,
            props,
            obj,
            "treasury_sale_pre_window_lookback_days",
            path,
            label,
        )?,
        composite_min_active_pillars_warning,
        acute_btc_daily_drop_log_threshold: decode_f64(
            root_schema,
            props,
            obj,
            "acute_btc_daily_drop_log_threshold",
            path,
            label,
        )?,
        composite_forward_horizon_days: decode_usize(
            root_schema,
            props,
            obj,
            "composite_forward_horizon_days",
            path,
            label,
        )?,
        binomial_confidence_alpha: decode_f64(
            root_schema,
            props,
            obj,
            "binomial_confidence_alpha",
            path,
            label,
        )?,
        binomial_ci_abs_tol: decode_f64(
            root_schema,
            props,
            obj,
            "binomial_ci_abs_tol",
            path,
            label,
        )?,
        binomial_max_trials: decode_u32(
            root_schema,
            props,
            obj,
            "binomial_max_trials",
            path,
            label,
        )?,
        newey_west_max_lag: decode_usize(
            root_schema,
            props,
            obj,
            "newey_west_max_lag",
            path,
            label,
        )?,
        stationary_bootstrap: decode_bootstrap(
            root_schema,
            prop_map(root_schema, props, "stationary_bootstrap")?,
            req_value(obj, "stationary_bootstrap", path, label)?,
            path,
            "early_warning.stationary_bootstrap",
        )?,
    })
}

fn decode_svg_render_config(
    root_schema: &JsonMap,
    schema_obj: &JsonMap,
    val: &WireJsonValue,
    path: &str,
) -> Result<SvgRenderPolicy, CliError> {
    let label = "svg_render";
    let (props, obj) = check_closed_object(root_schema, schema_obj, val, path, label)?;
    let (_, pal) = check_closed_object(
        root_schema,
        prop_map(root_schema, props, "palette")?,
        req_value(obj, "palette", path, label)?,
        path,
        "svg_render.palette",
    )?;
    let p_label = "svg_render.palette";
    let palette = SvgPalette {
        background: decode_hex_color(pal, "background", path, p_label)?,
        surface: decode_hex_color(pal, "surface", path, p_label)?,
        text: decode_hex_color(pal, "text", path, p_label)?,
        muted_text: decode_hex_color(pal, "muted_text", path, p_label)?,
        grid: decode_hex_color(pal, "grid", path, p_label)?,
        axis: decode_hex_color(pal, "axis", path, p_label)?,
        realized: decode_hex_color(pal, "realized", path, p_label)?,
        v2_primary: decode_hex_color(pal, "v2_primary", path, p_label)?,
        v2_secondary: decode_hex_color(pal, "v2_secondary", path, p_label)?,
        legacy_v1: decode_hex_color(pal, "legacy_v1", path, p_label)?,
        warning: decode_hex_color(pal, "warning", path, p_label)?,
        positive: decode_hex_color(pal, "positive", path, p_label)?,
        accent_pink: decode_hex_color(pal, "accent_pink", path, p_label)?,
        accent_yellow: decode_hex_color(pal, "accent_yellow", path, p_label)?,
    };
    let svg_render = SvgRenderPolicy {
        width_px: decode_f64(root_schema, props, obj, "width_px", path, label)?,
        panel_height_px: decode_f64(root_schema, props, obj, "panel_height_px", path, label)?,
        margin_left_px: decode_f64(root_schema, props, obj, "margin_left_px", path, label)?,
        margin_right_px: decode_f64(root_schema, props, obj, "margin_right_px", path, label)?,
        margin_top_px: decode_f64(root_schema, props, obj, "margin_top_px", path, label)?,
        margin_bottom_px: decode_f64(root_schema, props, obj, "margin_bottom_px", path, label)?,
        panel_gap_px: decode_f64(root_schema, props, obj, "panel_gap_px", path, label)?,
        x_ticks: decode_usize(root_schema, props, obj, "x_ticks", path, label)?,
        y_ticks: decode_usize(root_schema, props, obj, "y_ticks", path, label)?,
        title_font_px: decode_f64(root_schema, props, obj, "title_font_px", path, label)?,
        subtitle_font_px: decode_f64(root_schema, props, obj, "subtitle_font_px", path, label)?,
        axis_label_font_px: decode_f64(root_schema, props, obj, "axis_label_font_px", path, label)?,
        tick_font_px: decode_f64(root_schema, props, obj, "tick_font_px", path, label)?,
        legend_font_px: decode_f64(root_schema, props, obj, "legend_font_px", path, label)?,
        annotation_font_px: decode_f64(root_schema, props, obj, "annotation_font_px", path, label)?,
        primary_stroke_px: decode_f64(root_schema, props, obj, "primary_stroke_px", path, label)?,
        secondary_stroke_px: decode_f64(
            root_schema,
            props,
            obj,
            "secondary_stroke_px",
            path,
            label,
        )?,
        grid_stroke_px: decode_f64(root_schema, props, obj, "grid_stroke_px", path, label)?,
        band_opacity: decode_f64(root_schema, props, obj, "band_opacity", path, label)?,
        highlight_opacity: decode_f64(root_schema, props, obj, "highlight_opacity", path, label)?,
        coordinate_decimals: decode_usize(
            root_schema,
            props,
            obj,
            "coordinate_decimals",
            path,
            label,
        )?,
        palette,
    };
    validate_svg_render_policy_invariants(&svg_render)
        .map_err(|detail| policy_err(path, detail))?;
    Ok(svg_render)
}

#[cfg(test)]
mod tests {
    use std::path::PathBuf;

    use super::*;

    fn load_default_schema_and_policy() -> (WireJsonValue, String) {
        let root = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../..");
        let schema_bytes =
            fs::read(root.join(DEFAULT_BACKTEST_POLICY_SCHEMA_REL_PATH)).expect("schema bytes");
        let schema = parse_wire_json_bytes(&schema_bytes, BACKTEST_POLICY_AST_MAX_DEPTH)
            .expect("schema wire json");
        let policy_text =
            fs::read_to_string(root.join(DEFAULT_BACKTEST_POLICY_REL_PATH)).expect("policy text");
        (schema, policy_text)
    }

    #[test]
    fn path_grammar_rejects_schema_invalid_and_accepts_boundary_lengths() {
        // Reject leading dot, uppercase in .json, spaces, traversal, backslash, newline, too short/long stems.
        let bad_json = [
            "A.json",
            "ab.json",
            "config/my policy.json",
            "./configuration/foo.json",
            "configuration/Foo.json",
            "/configuration/foo.json",
            "configuration/../foo.json",
            "configuration\\foo.json",
            "configuration/foo.json\n",
            "configuration/./foo.json",
            "configuration//foo.json",
        ];
        for p in bad_json {
            assert!(
                !is_valid_rel_path_grammar(p, ".json", false),
                "expected invalid json path `{p}` to be rejected"
            );
        }
        let too_long_json = format!("{}.json", "a".repeat(129));
        assert!(!is_valid_rel_path_grammar(&too_long_json, ".json", false));
        assert!(is_valid_rel_path_grammar("abc.json", ".json", false));
        let max_len_json = format!("{}.json", "a".repeat(128));
        assert!(is_valid_rel_path_grammar(&max_len_json, ".json", false));

        // .md permits ASCII uppercase but still rejects leading ./, spaces, traversal, too short/long stems.
        assert!(is_valid_rel_path_grammar(
            "legacy/PROVENANCE.md",
            ".md",
            true
        ));
        assert!(is_valid_rel_path_grammar("A12.md", ".md", true));
        assert!(!is_valid_rel_path_grammar(
            "./legacy/PROVENANCE.md",
            ".md",
            true
        ));
        assert!(!is_valid_rel_path_grammar("legacy/my doc.md", ".md", true));
        assert!(!is_valid_rel_path_grammar("ab.md", ".md", true));
        let too_long_md = format!("{}.md", "A".repeat(129));
        assert!(!is_valid_rel_path_grammar(&too_long_md, ".md", true));
        let max_len_md = format!("{}.md", "A".repeat(128));
        assert!(is_valid_rel_path_grammar(&max_len_md, ".md", true));
    }

    #[test]
    fn utc_validators_reject_multibyte_utf8_boundaries_without_panicking() {
        // Exact 20 UTF-8 bytes with multibyte `é` straddling byte index 10.
        let bad_ts_20b = "2026-02-1é00:00:00Z";
        assert_eq!(bad_ts_20b.len(), 20);
        assert!(!is_valid_utc_timestamp(bad_ts_20b));

        // Exact 10 UTF-8 bytes with multibyte `é`.
        let bad_date_10b = "2026-02-é";
        assert_eq!(bad_date_10b.len(), 10);
        assert!(!is_valid_utc_date(bad_date_10b));

        // Calendar bounds.
        assert!(is_valid_utc_date("2024-02-29"));
        assert!(!is_valid_utc_date("2026-02-29"));
        assert!(!is_valid_utc_date("2026-02-30"));
        assert!(!is_valid_utc_date("2026-13-01"));
        assert!(!is_valid_utc_date("2026-00-10"));
        assert!(is_valid_utc_timestamp("2026-02-18T23:59:59Z"));
        assert!(!is_valid_utc_timestamp("2026-02-18T24:00:00Z"));
        assert!(!is_valid_utc_timestamp("2026-02-18T12:60:00Z"));
        assert!(!is_valid_utc_timestamp("2026-02-18T12:00:60Z"));
        assert!(!is_valid_utc_timestamp("2026-02-18T12:61:00Z"));
        assert!(!is_valid_utc_timestamp("2026-02-18T12:00:61Z"));

        // Verify full policy decoder rejects multibyte UTF-8 timestamps cleanly (no panic).
        let (schema, base_policy) = load_default_schema_and_policy();
        for (old, new) in [
            (
                "\"origin_cutoff_utc\": \"2026-02-17T23:59:59Z\"",
                "\"origin_cutoff_utc\": \"2026-02-1é00:00:00Z\"",
            ),
            (
                "\"evaluation_as_of_utc\": \"2026-12-06T23:59:59Z\"",
                "\"evaluation_as_of_utc\": \"2026-12-0é00:00:00Z\"",
            ),
            (
                "\"hindcast_start_date_utc\": \"2026-02-18\"",
                "\"hindcast_start_date_utc\": \"2026-02-é\"",
            ),
            (
                "\"hindcast_end_date_utc\": \"2026-12-06\"",
                "\"hindcast_end_date_utc\": \"2026-12-é\"",
            ),
            (
                "\"row11_focus_window_start_utc\": \"2026-08-01\"",
                "\"row11_focus_window_start_utc\": \"2026-08-é\"",
            ),
            (
                "\"row11_focus_window_end_utc\": \"2026-08-31\"",
                "\"row11_focus_window_end_utc\": \"2026-08-é\"",
            ),
        ] {
            let mutated = base_policy.replace(old, new);
            assert_ne!(mutated, base_policy, "replacement target `{old}` missing");
            let wire = parse_wire_json_bytes(mutated.as_bytes(), BACKTEST_POLICY_AST_MAX_DEPTH)
                .expect("valid UTF-8 JSON");
            assert!(
                validate_and_decode_backtest_policy(
                    &schema,
                    &wire,
                    "test.json",
                    String::from("00")
                )
                .is_err(),
                "expected Err for `{new}`"
            );
        }
    }

    #[test]
    fn policy_rejects_reduced_ablation_design_invalid_svg_geometry_and_honors_schema_cohort_max() {
        let (schema, base_policy) = load_default_schema_and_policy();

        // P2-2: reduced 17-coalition design rejected up front.
        let bad_design = base_policy.replace(
            "\"design_mode\": \"full_factorial_32\"",
            "\"design_mode\": \"leave_one_and_two_out_17\"",
        );
        let wire = parse_wire_json_bytes(bad_design.as_bytes(), BACKTEST_POLICY_AST_MAX_DEPTH)
            .expect("wire");
        assert!(
            validate_and_decode_backtest_policy(&schema, &wire, "test.json", String::from("00"))
                .is_err()
        );

        // P1-1: invalid ex_ante_scenario_rel_path rejected at policy decode.
        for bad_path in [
            "A.json",
            "config/my policy.json",
            "./configuration/ex-ante-bitcoin-20260217.json",
        ] {
            let mutated =
                base_policy.replace("configuration/ex-ante-bitcoin-20260217.json", bad_path);
            let wire = parse_wire_json_bytes(mutated.as_bytes(), BACKTEST_POLICY_AST_MAX_DEPTH)
                .expect("wire");
            assert!(
                validate_and_decode_backtest_policy(
                    &schema,
                    &wire,
                    "test.json",
                    String::from("00")
                )
                .is_err(),
                "expected invalid scenario path `{bad_path}` to be rejected"
            );
        }

        // P2-7: schema-valid margins that yield negative plot width rejected.
        let bad_geom = base_policy
            .replace("\"width_px\": 960.0", "\"width_px\": 320.0")
            .replace("\"margin_left_px\": 78.0", "\"margin_left_px\": 200.0")
            .replace("\"margin_right_px\": 34.0", "\"margin_right_px\": 200.0");
        let wire = parse_wire_json_bytes(bad_geom.as_bytes(), BACKTEST_POLICY_AST_MAX_DEPTH)
            .expect("wire");
        assert!(
            validate_and_decode_backtest_policy(&schema, &wire, "test.json", String::from("00"))
                .is_err()
        );

        // P2-7: schema-valid narrow width with dense X-ticks (472px, 24 ticks) must be rejected.
        let dense_ticks = base_policy
            .replace("\"width_px\": 960.0", "\"width_px\": 472.0")
            .replace("\"x_ticks\": 6", "\"x_ticks\": 24");
        let dense_wire =
            parse_wire_json_bytes(dense_ticks.as_bytes(), BACKTEST_POLICY_AST_MAX_DEPTH)
                .expect("dense wire");
        assert!(
            validate_and_decode_backtest_policy(
                &schema,
                &dense_wire,
                "test.json",
                String::from("00")
            )
            .is_err(),
            "expected width_px=472, x_ticks=24 to be rejected"
        );
        let narrow_ok = base_policy
            .replace("\"width_px\": 960.0", "\"width_px\": 472.0")
            .replace("\"x_ticks\": 6", "\"x_ticks\": 5");
        let narrow_wire =
            parse_wire_json_bytes(narrow_ok.as_bytes(), BACKTEST_POLICY_AST_MAX_DEPTH)
                .expect("narrow wire");
        assert!(
            validate_and_decode_backtest_policy(
                &schema,
                &narrow_wire,
                "test.json",
                String::from("00")
            )
            .is_ok(),
            "expected width_px=472, x_ticks=5 to be accepted"
        );

        // P2-5: cohort index ceiling comes dynamically from schema items.maximum, not hardcoded 1024.
        let root = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../..");
        let schema_text = fs::read_to_string(root.join(DEFAULT_BACKTEST_POLICY_SCHEMA_REL_PATH))
            .expect("schema text");
        let tightened_schema_text = schema_text.replace(
            "\"items\": { \"type\": \"integer\", \"minimum\": 0, \"maximum\": 1024 }",
            "\"items\": { \"type\": \"integer\", \"minimum\": 0, \"maximum\": 2 }",
        );
        let tightened_schema = parse_wire_json_bytes(
            tightened_schema_text.as_bytes(),
            BACKTEST_POLICY_AST_MAX_DEPTH,
        )
        .expect("tightened schema");
        let default_wire =
            parse_wire_json_bytes(base_policy.as_bytes(), BACKTEST_POLICY_AST_MAX_DEPTH)
                .expect("default wire");
        // Default policy has pure_play_cohort_indices: [0, 2, 3], so index 3 exceeds tightened maximum 2!
        assert!(
            validate_and_decode_backtest_policy(
                &tightened_schema,
                &default_wire,
                "test.json",
                String::from("00"),
            )
            .is_err()
        );
    }

    fn wire(text: &str) -> WireJsonValue {
        parse_wire_json_bytes(text.as_bytes(), BACKTEST_POLICY_AST_MAX_DEPTH).expect("test JSON")
    }

    #[test]
    fn schema_references_closed_objects_and_bounds_fail_at_the_right_layer() {
        let root = wire(r##"{"$defs":{"node":{"properties":{"id":{}},"required":["id"]}}}"##);
        let schema = root.as_object().unwrap();
        let node = wire(r##"{"$ref":"#/$defs/node"}"##);
        let reference = node.as_object().unwrap();
        for (text, reason) in [
            (r#"{"$ref":null}"#, "must be string"),
            (r#"{"$ref":"other.json"}"#, "unsupported"),
            (r##"{"$ref":"#/$defs/missing"}"##, "missing `missing`"),
            ("{}", "missing `properties`"),
            (r#"{"properties":{}}"#, "missing `required`"),
            (r#"{"properties":{},"required":[42]}"#, "string"),
        ] {
            let bad = wire(text);
            let err =
                check_closed_object(schema, bad.as_object().unwrap(), &wire("{}"), "p", "entry")
                    .unwrap_err();
            assert!(err.to_string().contains(reason), "{err}");
            assert!(
                matches!(err, CliError::InvalidBacktestPolicy { path, .. } if path == DEFAULT_BACKTEST_POLICY_SCHEMA_REL_PATH)
            );
        }
        assert!(
            resolve_schema_node(&JsonMap::new(), reference)
                .unwrap_err()
                .to_string()
                .contains("missing `$defs`")
        );
        for (text, reason) in [
            ("null", "must be an object"),
            ("{}", "missing required property `id`"),
            (r#"{"id":1,"x":2}"#, "unknown property `x`"),
        ] {
            let err =
                check_closed_object(schema, reference, &wire(text), "p", "entry").unwrap_err();
            assert!(
                matches!(err, CliError::InvalidBacktestPolicy { path, detail } if path == "p" && detail.contains(reason))
            );
        }
        let value = wire(r#"{"id":17}"#);
        let (props, obj) = check_closed_object(schema, reference, &value, "p", "entry").unwrap();
        assert_eq!(
            decode_u32(schema, props, obj, "id", "p", "entry").unwrap(),
            17
        );
        assert!(prop_map(schema, props, "x").is_err());
        assert!(req_value(obj, "x", "p", "entry").is_err());
        assert!(decode_unique_cohort_indices(schema, props, obj, "id", "entry", "p").is_err());
        let large = wire(r#"{"id":18446744073709551615}"#);
        let obj = large.as_object().unwrap();
        assert!(
            decode_u32(schema, props, obj, "id", "p", "entry")
                .unwrap_err()
                .to_string()
                .contains("u32::MAX")
        );
        assert!(
            decode_i64(schema, props, obj, "id", "p", "entry")
                .unwrap_err()
                .to_string()
                .contains("i64::MAX")
        );
    }

    #[test]
    fn integer_decoders_reject_lossy_coercions_and_overflow_after_schema_checks() {
        let schema = wire(r#"{"n":{}}"#);
        let props = schema.as_object().unwrap();
        for limit in [u64::from(u32::MAX), i64::MAX as u64] {
            for n in [limit - 1, limit, limit + 1] {
                let obj = wire(&format!(r#"{{"n":{n}}}"#));
                let obj = obj.as_object().unwrap();
                assert_eq!(decode_u64(props, props, obj, "n", "p", "x").unwrap(), n);
                assert_eq!(
                    decode_u32(props, props, obj, "n", "p", "x").ok(),
                    u32::try_from(n).ok()
                );
                assert_eq!(
                    decode_i64(props, props, obj, "n", "p", "x").ok(),
                    i64::try_from(n).ok()
                );
            }
        }
        for value in ["-1", "1.0", "1.5", "true", "null", r#""2""#] {
            let obj = wire(&format!(r#"{{"n":{value}}}"#));
            assert!(decode_u64(props, props, obj.as_object().unwrap(), "n", "p", "x").is_err());
        }
    }

    #[test]
    fn cohort_indices_keep_input_order_and_enforce_both_item_bounds() {
        let schema = wire(r#"{"ids":{"items":{"minimum":2,"maximum":4}}}"#);
        let props = schema.as_object().unwrap();
        let decode = |values: &str| {
            let obj = wire(&format!(r#"{{"ids":{values}}}"#));
            decode_unique_cohort_indices(props, props, obj.as_object().unwrap(), "ids", "x", "p")
        };
        assert_eq!(decode("[4,2,3]").unwrap(), [4, 2, 3]);
        assert_eq!(decode("[3]").unwrap(), [3]);
        for invalid in ["[]", "[1]", "[5]", "[2,3,2]", "[-1]", "[3.5]", "2"] {
            assert!(decode(invalid).is_err(), "{invalid}");
        }
    }

    #[test]
    fn numeric_schema_limits_distinguish_equality_from_adjacent_floats() {
        for (key, lower, inclusive) in [
            ("minimum", true, true),
            ("maximum", false, true),
            ("exclusiveMinimum", true, false),
            ("exclusiveMaximum", false, false),
        ] {
            let schema = wire(&format!(r#"{{"{key}":2}}"#));
            let bounds = NumericBounds::from_schema(schema.as_object().unwrap(), "schema").unwrap();
            for (v, ok) in [
                (2.0_f64.next_down(), !lower),
                (2.0, inclusive),
                (2.0_f64.next_up(), lower),
                (f64::NAN, false),
                (f64::INFINITY, false),
            ] {
                assert_eq!(bounds.check(v, "x", "policy").is_ok(), ok, "{key}: {v}");
            }
            let invalid = wire(&format!(r#"{{"{key}":"2"}}"#));
            assert!(NumericBounds::from_schema(invalid.as_object().unwrap(), "schema").is_err());
        }
    }

    #[test]
    fn date_and_clock_grammar_respects_centuries_and_field_boundaries() {
        for year in [
            1, 4, 100, 400, 1000, 1600, 1900, 1996, 2000, 2024, 2100, 2400, 9999,
        ] {
            let leap = matches!(year, 4 | 400 | 1600 | 1996 | 2000 | 2024 | 2400);
            for (i, last) in [
                31,
                if leap { 29 } else { 28 },
                31,
                30,
                31,
                30,
                31,
                31,
                30,
                31,
                30,
                31,
            ]
            .into_iter()
            .enumerate()
            {
                for day in [0, 1, last, last + 1] {
                    let date = format!("{year:04}-{:02}-{day:02}", i + 1);
                    assert_eq!(
                        is_valid_utc_date(&date),
                        (1..=last).contains(&day),
                        "{date}"
                    );
                }
            }
        }
        for date in [
            "0000-01-01",
            "2026-00-01",
            "2026-13-01",
            "2026/01-01",
            "2026-01/01",
            "202x-01-01",
            "2026-01-1",
        ] {
            assert!(!is_valid_utc_date(date), "{date}");
        }
        for time in ["00:00:00Z", "23:59:59Z", "12:34:56Z"] {
            assert!(is_valid_utc_timestamp(&format!("2024-02-29T{time}")));
        }
        for suffix in [
            "T24:00:00Z",
            "T00:60:00Z",
            "T00:00:60Z",
            " 00:00:00Z",
            "T00.00:00Z",
            "T00:00.00Z",
            "T00:00:00z",
            "T00:0x:00Z",
            "T00:00:00",
        ] {
            assert!(
                !is_valid_utc_timestamp(&format!("2024-02-29{suffix}")),
                "{suffix}"
            );
        }
        assert!(!is_valid_utc_timestamp("2023-02-29T00:00:00Z"));
    }

    #[test]
    fn slugs_paths_and_hex_decoders_preserve_exact_grammar_and_byte_order() {
        for slug in ["ab1", "1-z", &"a".repeat(64)] {
            assert!(is_valid_slug(slug));
        }
        for slug in ["", "aa", "-aa", "aA1", "a_a", &"a".repeat(65)] {
            assert!(!is_valid_slug(slug));
        }
        for stem in [
            "/ab", "abc/", "a//b", "a/./b", "a..b", "a\\b", "a\nb", "a\rb", "aλb", "_bc", "a$b",
            "aBc",
        ] {
            assert!(
                !is_valid_rel_path_grammar(&format!("{stem}.json"), ".json", false),
                "{stem}"
            );
        }
        assert!(is_valid_rel_path_grammar("1_a/b.c-d.json", ".json", false));
        assert!(is_valid_rel_path_grammar("ABC.md", ".md", true));
        assert_eq!(decode_hex_u32("09af1e80", "x", "p").unwrap(), 0x09af1e80);
        for s in ["0123456", "012345678", "0123456F", "0123456g"] {
            assert!(decode_hex_u32(s, "x", "p").is_err());
        }
        assert_eq!(hex_nibble(b'A'), None);
        assert!(is_valid_hex_color("#aBc123"));
        for color in ["", "#12345", "#1234567", "!123456", "#fg1234"] {
            assert!(!is_valid_hex_color(color));
        }
    }

    #[test]
    fn policy_semantics_reject_single_field_corruption_and_accept_equal_date_windows() {
        let (schema, text) = load_default_schema_and_policy();
        let base = wire(&text);
        let decode = |key: &str, replacement: &str| {
            decode_with_field(&schema, &base, key, wire(replacement))
        };
        for (key, bad, reason) in [
            ("$schema", r#""unknown""#, "not permitted"),
            ("schema_version", r#""0""#, "must be `0.1.0`"),
            ("policy_id", "null", "must be string"),
            ("policy_id", r#""""#, "non-empty"),
            ("policy_id", r#""abc ""#, "trimmed"),
            ("policy_id", r#""a\nb""#, "newlines"),
            ("policy_id", r#""a\rb""#, "newlines"),
            ("policy_id", r#""Bad""#, "slug"),
            ("origin_cutoff_utc", r#""2026-02-17""#, "YYYY"),
            ("hindcast_start_date_utc", r#""2026-02-29""#, "YYYY"),
            ("hindcast_end_date_utc", r#""2026-02-29""#, "YYYY"),
            (
                "hindcast_end_date_utc",
                r#""2026-02-17""#,
                "must not exceed",
            ),
            ("evaluation_as_of_utc", r#""2026-12-06""#, "YYYY"),
            (
                "evaluation_as_of_utc",
                r#""2026-02-17T23:59:59Z""#,
                "strictly after",
            ),
            (
                "evaluation_as_of_utc",
                r#""2026-02-17T23:59:58Z""#,
                "strictly after",
            ),
            ("default_hindcast_paths", "2.0", "exact non-negative"),
            (
                "hindcast.ai_pivot_cohort_indices",
                "false",
                "must be an array",
            ),
            ("hindcast.ai_pivot_cohort_indices", "[]", "non-empty"),
            ("hindcast.ai_pivot_cohort_indices", "[-1]", "non-negative"),
            (
                "hindcast.ai_pivot_cohort_indices",
                "[1,1]",
                "duplicate cohort",
            ),
            ("hindcast.ai_pivot_cohort_indices", "[1,2]", "disjoint"),
            ("consensus_replay.no_retargeting", "0", "boolean"),
            ("scorecard.ai_pivot_tickers", "null", "array"),
            ("scorecard.ai_pivot_tickers", "[]", "non-empty"),
            ("scorecard.ai_pivot_tickers", "[1]", "string"),
            ("scorecard.ai_pivot_tickers", r#"["XYZ"]"#, "unknown miner"),
            (
                "scorecard.ai_pivot_tickers",
                r#"["HUT","HUT"]"#,
                "duplicate ticker",
            ),
            ("scorecard.treasury_entity_ciks", "null", "array"),
            ("scorecard.treasury_entity_ciks", "[]", "non-empty"),
            (
                "scorecard.treasury_entity_ciks.0.entity_id",
                r#""a""#,
                "invalid entity",
            ),
            (
                "scorecard.treasury_entity_ciks.0.issuer_cik",
                r#""000000000""#,
                "10-digit",
            ),
            (
                "scorecard.treasury_entity_ciks.0.issuer_cik",
                r#""000000000a""#,
                "10-digit",
            ),
            ("scorecard.legacy_miner_cohort_indices", "null", "array"),
            ("scorecard.legacy_miner_cohort_indices", "[]", "all 6"),
            (
                "scorecard.legacy_miner_cohort_indices.0.miner",
                r#""XYZ""#,
                "unknown legacy",
            ),
            (
                "scorecard.legacy_miner_cohort_indices.0.miner",
                r#""CIFR""#,
                "duplicate",
            ),
            (
                "scorecard.row10_filing_period_end_dates_utc",
                "null",
                "array",
            ),
            (
                "scorecard.row10_filing_period_end_dates_utc",
                "[]",
                "non-empty",
            ),
            (
                "scorecard.row10_filing_period_end_dates_utc",
                "[0]",
                "string",
            ),
            (
                "scorecard.row10_filing_period_end_dates_utc.0",
                r#""2026-04-31""#,
                "invalid or duplicate",
            ),
            (
                "scorecard.row10_filing_period_end_dates_utc.0",
                r#""2026-06-30""#,
                "invalid or duplicate",
            ),
            (
                "scorecard.row11_focus_window_start_utc",
                r#""2026-08-00""#,
                "invalid",
            ),
            (
                "scorecard.row11_focus_window_end_utc",
                r#""2026-08-32""#,
                "invalid",
            ),
            (
                "scorecard.row11_focus_window_end_utc",
                r#""2026-07-31""#,
                "invalid",
            ),
            (
                "early_warning.approved_index_deletion_event_types",
                "null",
                "array",
            ),
            (
                "early_warning.approved_index_deletion_event_types",
                "[]",
                "non-empty",
            ),
            (
                "early_warning.approved_index_deletion_event_types",
                "[5]",
                "string",
            ),
            (
                "early_warning.approved_index_deletion_event_types",
                r#"["x"]"#,
                "invalid or duplicate",
            ),
            (
                "early_warning.approved_index_deletion_event_types",
                r#"["abc","abc"]"#,
                "invalid or duplicate",
            ),
            ("svg_render.width_px", "false", "finite number"),
            ("svg_render.palette.text", r##""#12345x""##, "#RRGGBB"),
        ] {
            let err = decode(key, bad).unwrap_err();
            assert!(err.to_string().contains(reason), "{key}={bad}: {err}");
            assert!(
                matches!(err,CliError::InvalidBacktestPolicy { path,.. } if path == "test.json")
            );
        }
        assert!(decode("hindcast_end_date_utc", r#""2026-02-18""#).is_ok());
        assert!(decode("scorecard.row11_focus_window_end_utc", r#""2026-08-01""#).is_ok());
    }

    fn decode_with_field(
        schema: &WireJsonValue,
        base: &WireJsonValue,
        key: &str,
        replacement: WireJsonValue,
    ) -> Result<BacktestPolicy, CliError> {
        let mut policy = base.clone();
        let mut slot = &mut policy;
        for part in key.split('.') {
            slot = match slot {
                WireJsonValue::Object(map) => map.get_mut(part).expect("existing key"),
                WireJsonValue::Array(items) => &mut items[part.parse::<usize>().unwrap()],
                _ => panic!("invalid field path: {key}"),
            };
        }
        *slot = replacement;
        validate_and_decode_backtest_policy(schema, &policy, "test.json", String::from("digest"))
    }

    #[test]
    fn loader_attributes_read_and_parse_errors_to_the_correct_input()
    -> Result<(), Box<dyn std::error::Error>> {
        let root = std::env::temp_dir().join(format!("powsec-policy-test-{}", std::process::id()));
        fs::create_dir(&root)?;
        fs::create_dir(root.join("configuration"))?;
        let schema = DEFAULT_BACKTEST_POLICY_SCHEMA_REL_PATH;
        let policy = DEFAULT_BACKTEST_POLICY_REL_PATH;
        let load = |name| BacktestPolicy::load_from_repo(&root, name);
        let reject = |name, expected, reason: &str| {
            let err = load(name).unwrap_err();
            assert!(
                matches!(&err, CliError::InvalidBacktestPolicy {path, detail} if path == expected && !detail.is_empty() && detail.contains(reason)),
                "{err}"
            );
        };
        reject("../policy.json", "../policy.json", "");
        reject(policy, schema, "failed reading backtest policy schema");
        fs::write(root.join(schema), b"{")?;
        reject(policy, schema, "");
        let repo = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../..");
        fs::copy(repo.join(schema), root.join(schema))?;
        reject(policy, policy, "failed reading backtest policy:");
        for invalid in ["[", "NaN", r#"{"key":1,"key":2}"#] {
            fs::write(root.join(policy), invalid)?;
            reject(policy, policy, "");
        }
        let (_, text) = load_default_schema_and_policy();
        for body in [text.clone(), format!("{text}\n")] {
            fs::write(root.join(policy), &body)?;
            assert_eq!(load(policy)?.policy_sha256, sha256_hex(body.as_bytes()));
        }
        fs::remove_dir_all(root)?;
        Ok(())
    }

    #[test]
    fn policy_integer_limits_apply_to_nested_and_top_level_fields() {
        let (schema, text) = load_default_schema_and_policy();
        let base = wire(&text);
        for (field, lo, hi) in [
            ("default_hindcast_paths", 1, 100000),
            ("default_ablation_paths", 1, 100000),
            ("hindcast.max_substeps_per_day", 1, 1440),
            ("hindcast.price_bin_grid.bin_count", 1, 1024),
            ("consensus_replay.bip110_signal_bit", 0, 28),
            ("scorecard.bootstrap_daily.replications", 2, 100000),
            (
                "scorecard.legacy_miner_cohort_indices.0.cohort_index",
                0,
                1024,
            ),
            ("ablation.max_substeps_per_day", 1, 1440),
            ("early_warning.binomial_max_trials", 1, 1000000),
            ("early_warning.composite_min_active_pillars_warning", 1, 3),
            ("early_warning.hashprice_forward_horizon_days", 1, 365),
            ("svg_render.y_ticks", 2, 20),
            ("svg_render.coordinate_decimals", 0, 6),
        ] {
            for n in [lo - 1, lo, hi, hi + 1] {
                let result = decode_with_field(&schema, &base, field, wire(&n.to_string()));
                assert_eq!(
                    result.is_ok(),
                    (lo..=hi).contains(&n),
                    "{field}={n}: {:?}",
                    result.err()
                );
            }
        }
    }

    #[test]
    fn policy_fraction_bounds_reject_nonfinite_and_adjacent_outside_values() {
        let (schema, text) = load_default_schema_and_policy();
        let base = wire(&text);
        let tiny = f64::from_bits(1);
        let below_one = 1.0_f64.next_down();
        for (field, min, max) in [
            ("scorecard.bootstrap_ci_alpha", tiny, below_one),
            ("scorecard.binomial_ci_alpha", tiny, below_one),
            ("early_warning.binomial_confidence_alpha", tiny, below_one),
            ("scorecard.binomial_ci_abs_tol", tiny, 1e-6),
            ("early_warning.binomial_ci_abs_tol", tiny, 1e-6),
            ("hindcast.conservation_tolerances.btc_abs_tol", 0.0, 1e-3),
            ("ablation.conservation_tolerances.usd_abs_tol", 0.0, 1.0),
            ("hindcast.price_bin_grid.bin_width_usd", tiny, 1000000.0),
            ("hindcast.price_bin_grid.lower_bound_usd", 0.0, 10000000.0),
            ("consensus_replay.difficulty_rel_tol", tiny, 1e-6),
            ("svg_render.panel_height_px", 120.0, 2048.0),
        ] {
            for value in [
                min.next_down(),
                min,
                max,
                max.next_up(),
                -1.0,
                f64::NAN,
                f64::INFINITY,
                f64::NEG_INFINITY,
            ] {
                let replacement = WireJsonValue::Number(WireJsonNumber::Float {
                    value,
                    has_fraction_or_exponent: true,
                });
                let result = decode_with_field(&schema, &base, field, replacement);
                assert_eq!(
                    result.is_ok(),
                    (min..=max).contains(&value),
                    "{field}={value}: {:?}",
                    result.err()
                );
            }
        }
    }

    #[test]
    fn policy_rejects_bad_nested_keys_empty_strings_and_duplicate_lists() {
        let (schema, text) = load_default_schema_and_policy();
        let base = wire(&text);
        for (field, replacement, reason) in [
            (
                "scorecard.treasury_entity_ciks.0.issuer_cik",
                r#""""#,
                "non-empty",
            ),
            (
                "scorecard.treasury_entity_ciks.0.entity_id",
                r#"" issuer""#,
                "trimmed",
            ),
            (
                "scorecard.legacy_miner_cohort_indices.0.miner",
                r#""""#,
                "non-empty",
            ),
            (
                "scorecard.pure_play_tickers",
                r#"["RIOT","RIOT"]"#,
                "duplicate ticker",
            ),
            ("scorecard.pure_play_tickers", r#"[""]"#, "unknown miner"),
            (
                "hindcast.pure_play_cohort_indices",
                "[0,2,0]",
                "duplicate cohort",
            ),
            (
                "scorecard.row10_filing_period_end_dates_utc",
                r#"[""]"#,
                "invalid or duplicate",
            ),
            (
                "early_warning.approved_index_deletion_event_types",
                r#"[""]"#,
                "invalid or duplicate",
            ),
            (
                "consensus_replay.pow_limit_nbits_hex",
                r#""1D00ffff""#,
                "8 lowercase hex",
            ),
            (
                "consensus_replay.bip110_version_top_bits_mask_hex",
                r#""0abcdef""#,
                "8 lowercase hex",
            ),
            ("svg_render.palette.text", r##""#1234567""##, "#RRGGBB"),
        ] {
            let err = decode_with_field(&schema, &base, field, wire(replacement)).unwrap_err();
            assert!(err.to_string().contains(reason), "{field}: {err}");
        }
        for seed in [
            "a".repeat(63),
            "f".repeat(65),
            "F".repeat(64),
            format!("{}g", "0".repeat(63)),
        ] {
            let err = decode_with_field(
                &schema,
                &base,
                "scorecard.bootstrap_daily.seed_hex",
                WireJsonValue::String(seed),
            )
            .unwrap_err();
            assert!(err.to_string().contains("64 lowercase hex"));
        }
    }

    #[test]
    fn svg_direct_validation_checks_usable_geometry_and_opacity_at_equality()
    -> Result<(), Box<dyn std::error::Error>> {
        let (schema, text) = load_default_schema_and_policy();
        let mut p = validate_and_decode_backtest_policy(
            &schema,
            &wire(&text),
            "test.json",
            "digest".into(),
        )?
        .svg_render;
        p.margin_left_px = 0.0;
        p.margin_right_px = 0.0;
        p.margin_bottom_px = 0.0;
        p.x_ticks = 2;
        p.y_ticks = 2;
        p.coordinate_decimals = 6;
        p.width_px = 360.0;
        p.panel_height_px = 120.0;
        p.margin_top_px = p.title_font_px + p.subtitle_font_px + p.axis_label_font_px + 30.0;
        p.panel_gap_px = p.axis_label_font_px + p.tick_font_px + 12.0;
        p.band_opacity = 1.0;
        p.highlight_opacity = 1.0;
        validate_svg_render_policy_invariants(&p)?;
        macro_rules! reject {
            ($field:ident, $bad:expr, $reason:expr) => {{
                let mut changed = p.clone();
                changed.$field = $bad;
                let reason = validate_svg_render_policy_invariants(&changed).unwrap_err();
                assert!(reason.contains($reason), "{}: {reason}", stringify!($field));
            }};
        }
        reject!(width_px, p.width_px.next_down(), "usable plot width");
        reject!(
            panel_height_px,
            p.panel_height_px.next_down(),
            "panel_height_px"
        );
        reject!(margin_top_px, p.margin_top_px.next_down(), "margin_top_px");
        reject!(panel_gap_px, p.panel_gap_px.next_down(), "panel_gap_px");
        reject!(margin_top_px, 0.0, "svg_render.margin_top_px");
        reject!(panel_gap_px, 0.0, "svg_render.panel_gap_px");
        reject!(margin_left_px, -1.0, "non-negative");
        reject!(margin_right_px, -1.0, "non-negative");
        reject!(margin_bottom_px, -1.0, "non-negative");
        reject!(x_ticks, 1, "ticks");
        reject!(y_ticks, 1, "ticks");
        reject!(coordinate_decimals, 7, "decimals");
        reject!(tick_font_px, 0.0, "strictly positive");
        reject!(grid_stroke_px, -0.0, "strictly positive");
        reject!(width_px, f64::NAN, "finite");
        reject!(panel_height_px, f64::INFINITY, "finite");
        for bad in [0.0, 1.0_f64.next_up()] {
            reject!(band_opacity, bad, "opacities");
            reject!(highlight_opacity, bad, "opacities");
        }
        p.tick_font_px = 5.0;
        p.x_ticks = 10;
        p.width_px = 482.0; // 10 dates, 4px minimum character width, 8px gap and 2px padding.
        validate_svg_render_policy_invariants(&p)?;
        reject!(width_px, p.width_px.next_down(), "without overlap");
        Ok(())
    }

    fn altered_schema(
        schema: &WireJsonValue,
        key: &str,
        replacement: WireJsonValue,
    ) -> WireJsonValue {
        let mut changed = schema.clone();
        let mut slot = &mut changed;
        for part in key.split('.') {
            let WireJsonValue::Object(map) = slot else {
                panic!("invalid schema path {key}")
            };
            slot = map.get_mut(part).expect("existing schema key");
        }
        *slot = replacement;
        changed
    }

    #[test]
    fn broken_backtest_definitions_name_the_schema_not_the_instance() {
        let (schema, text) = load_default_schema_and_policy();
        let policy = wire(&text);
        for (field, reason) in [
            ("", "schema root must be an object"),
            ("properties.$schema.enum", "$schema.enum"),
            ("properties.schema_version.const", "schema_version.const"),
            (
                "properties.scorecard.properties.treasury_entity_ciks.items",
                "missing items on treasury_entity_ciks",
            ),
            (
                "properties.scorecard.properties.legacy_miner_cohort_indices.items",
                "missing items on legacy_miner_cohort_indices",
            ),
            (
                "properties.ablation.properties.design_mode.const",
                "ablation.design_mode.const",
            ),
        ] {
            let bad = if field.is_empty() {
                WireJsonValue::Null
            } else {
                altered_schema(&schema, field, WireJsonValue::Null)
            };
            let err =
                validate_and_decode_backtest_policy(&bad, &policy, "test.json", String::new())
                    .unwrap_err();
            assert!(
                matches!(&err,CliError::InvalidBacktestPolicy{path,detail} if path==DEFAULT_BACKTEST_POLICY_SCHEMA_REL_PATH && detail.contains(reason)),
                "{field}: {err}"
            );
        }
    }

    #[test]
    fn widened_schema_cannot_bypass_narrow_policy_integer_conversions() {
        let (schema, text) = load_default_schema_and_policy();
        let base = wire(&text);
        for (section, field) in [
            ("consensus_replay", "bip110_signal_bit"),
            ("early_warning", "composite_min_active_pillars_warning"),
        ] {
            let schema = altered_schema(
                &schema,
                &format!("properties.{section}.properties.{field}.maximum"),
                wire("256"),
            );
            let key = format!("{section}.{field}");
            let err = decode_with_field(&schema, &base, &key, wire("256")).unwrap_err();
            assert!(
                matches!(&err,CliError::InvalidBacktestPolicy{path,detail} if path=="test.json" && detail==&format!("`{key}` exceeds u8")),
                "{err}"
            );
            assert!(decode_with_field(&schema, &base, &key, wire("255")).is_ok());
        }
    }

    #[test]
    fn scorecard_bootstrap_decoders_reject_bad_seeds_at_each_cadence() {
        let (schema, text) = load_default_schema_and_policy();
        let policy = wire(&text);
        for cadence in ["daily", "sessions", "epochs", "cftc_weeks"] {
            let key = format!("scorecard.bootstrap_{cadence}.seed_hex");
            let err = decode_with_field(
                &schema,
                &policy,
                &key,
                WireJsonValue::String("f".repeat(63)),
            )
            .unwrap_err();
            assert!(
                matches!(&err,CliError::InvalidBacktestPolicy{path,detail} if path=="test.json" && detail.contains("seed_hex") && detail.contains("64")),
                "{key}: {err}"
            );
        }
    }

    #[test]
    fn policy_conversions_preserve_explicit_overrides_and_experiment_boundary()
    -> Result<(), CliError> {
        let (schema, text) = load_default_schema_and_policy();
        let policy =
            validate_and_decode_backtest_policy(&schema, &wire(&text), "p", "digest".into())?;
        let boundary = policy.experiment_boundary("calibration".into(), "evaluation".into());
        assert_eq!(boundary.expected_calibration_manifest_sha256, "calibration");
        assert_eq!(boundary.expected_evaluation_manifest_sha256, "evaluation");
        assert_eq!(
            boundary.expected_start_date_utc,
            policy.hindcast_start_date_utc
        );
        assert_eq!(boundary.expected_end_date_utc, policy.hindcast_end_date_utc);
        assert_eq!(
            boundary.expected_origin_cutoff_utc,
            policy.origin_cutoff_utc
        );
        for paths in [None, Some(0), Some(1)] {
            let hindcast = policy.hindcast_execution_policy(3, paths, boundary.clone(), vec![]);
            let ablation = policy.ablation_execution_policy(5, paths);
            assert_eq!(
                hindcast.override_paths,
                paths.or(Some(policy.default_hindcast_paths))
            );
            assert_eq!(
                ablation.override_paths,
                paths.or(Some(policy.default_ablation_paths))
            );
            assert_eq!(
                hindcast.expected_experiment_boundary.as_ref(),
                Some(&boundary)
            );
            assert_eq!((hindcast.rayon_threads, ablation.rayon_threads), (3, 5));
            assert_eq!(hindcast.policy_sha256.as_deref(), Some("digest"));
            assert_eq!(ablation.policy_sha256.as_deref(), Some("digest"));
        }
        Ok(())
    }

    #[test]
    fn svg_palette_checks_each_channel_independently() {
        let (schema, body) = load_default_schema_and_policy();
        let base = wire(&body);
        for name in [
            "background",
            "surface",
            "text",
            "muted_text",
            "grid",
            "axis",
            "realized",
            "v2_primary",
            "v2_secondary",
            "legacy_v1",
            "warning",
            "positive",
            "accent_pink",
            "accent_yellow",
        ] {
            let key = format!("svg_render.palette.{name}");
            let err = decode_with_field(
                &schema,
                &base,
                &key,
                WireJsonValue::String("#abcdef0".into()),
            )
            .unwrap_err();
            assert!(err.to_string().contains(&key), "{err}");
        }
    }

    #[test]
    fn svg_strictly_positive_fields_reject_signed_zero_and_accept_small_positive_values()
    -> Result<(), Box<dyn std::error::Error>> {
        let root = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../..");
        let p = BacktestPolicy::load_from_repo(&root, DEFAULT_BACKTEST_POLICY_REL_PATH)?.svg_render;
        macro_rules! check { ($($field:ident),+) => { $( {
            let mut changed=p.clone();
            changed.$field=-0.;
            assert!(validate_svg_render_policy_invariants(&changed).unwrap_err().contains(stringify!($field)));
            changed.$field=f64::MIN_POSITIVE;
            validate_svg_render_policy_invariants(&changed)?;
            changed.$field=f64::NEG_INFINITY;
            assert!(validate_svg_render_policy_invariants(&changed).unwrap_err().contains("finite"));
        } )+ }; }
        check!(
            title_font_px,
            subtitle_font_px,
            axis_label_font_px,
            tick_font_px,
            legend_font_px,
            annotation_font_px,
            primary_stroke_px,
            secondary_stroke_px,
            grid_stroke_px
        );
        Ok(())
    }

    #[test]
    fn svg_canvas_must_retain_panel_height_after_margin_rounding()
    -> Result<(), Box<dyn std::error::Error>> {
        let root = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../..");
        let mut p =
            BacktestPolicy::load_from_repo(&root, DEFAULT_BACKTEST_POLICY_REL_PATH)?.svg_render;
        // At this magnitude the distance to the next representable height is 256 px.
        p.margin_top_px = 2_f64.powi(60);
        p.margin_bottom_px = 0.0;
        p.panel_height_px = 128.0;
        assert_eq!(p.margin_top_px + p.panel_height_px, p.margin_top_px);
        assert!(
            validate_svg_render_policy_invariants(&p)
                .unwrap_err()
                .contains("canvas height")
        );
        p.panel_height_px = p.panel_height_px.next_up();
        validate_svg_render_policy_invariants(&p)?;
        Ok(())
    }

    #[test]
    fn svg_gaps_and_overflow_fail_at_the_first_invalid_dimension()
    -> Result<(), Box<dyn std::error::Error>> {
        let root = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../..");
        let mut p =
            BacktestPolicy::load_from_repo(&root, DEFAULT_BACKTEST_POLICY_REL_PATH)?.svg_render;
        p.band_opacity = 0_f64.next_up();
        p.highlight_opacity = 0_f64.next_up();
        validate_svg_render_policy_invariants(&p)?;
        for (bad, reason) in [
            (
                SvgRenderPolicy {
                    margin_top_px: -f64::MIN_POSITIVE,
                    ..p.clone()
                },
                "non-negative",
            ),
            (
                SvgRenderPolicy {
                    panel_gap_px: -f64::MIN_POSITIVE,
                    ..p.clone()
                },
                "non-negative",
            ),
            (
                SvgRenderPolicy {
                    title_font_px: f64::MAX,
                    subtitle_font_px: f64::MAX,
                    margin_top_px: f64::MAX,
                    ..p.clone()
                },
                "margin_top_px",
            ),
            (
                SvgRenderPolicy {
                    panel_height_px: f64::MAX,
                    margin_bottom_px: f64::MAX,
                    ..p.clone()
                },
                "canvas height",
            ),
            (
                SvgRenderPolicy {
                    width_px: f64::MAX,
                    tick_font_px: f64::MAX,
                    panel_gap_px: f64::MAX,
                    ..p.clone()
                },
                "tick labels",
            ),
        ] {
            assert!(
                validate_svg_render_policy_invariants(&bad)
                    .unwrap_err()
                    .contains(reason)
            );
        }
        Ok(())
    }

    #[test]
    fn issuer_cik_is_ten_ascii_digits_with_leading_zeroes_retained() {
        let (schema, body) = load_default_schema_and_policy();
        let base = wire(&body);
        let decode = |s: &str| {
            decode_with_field(
                &schema,
                &base,
                "scorecard.treasury_entity_ciks.0.issuer_cik",
                WireJsonValue::String(s.into()),
            )
        };
        for invalid in ["000000001", "00000000001", "000000000x", "00000000é"] {
            assert!(
                decode(invalid)
                    .unwrap_err()
                    .to_string()
                    .contains("10-digit SEC CIK")
            );
        }
        assert_eq!(
            decode("0000000001").unwrap().scorecard.treasury_entity_ciks[0].1,
            "0000000001"
        );
    }

    #[test]
    fn utc_date_timestamp_hex_and_svg_helper_boundaries() {
        for ok in [
            "0001-01-01",
            "0010-01-01",
            "0100-01-01",
            "0020-02-29",
            "0400-02-29",
            "2000-02-29",
            "2024-02-29",
            "2026-01-31",
            "2026-04-30",
        ] {
            assert!(is_valid_utc_date_bytes(ok.as_bytes()), "{ok}");
        }
        for bad in [
            "0000-01-01",
            "0010-02-29",
            "0100-02-29",
            "1900-02-29",
            "2023-02-29",
            "2026-00-10",
            "2026-13-10",
            "2026-01-00",
            "2026-04-31",
            "2026-01-32",
            "2026/01/01",
            "2026-01-1",
        ] {
            assert!(!is_valid_utc_date_bytes(bad.as_bytes()), "{bad}");
        }
        assert!(is_valid_utc_timestamp("2026-12-22T23:59:59Z"));
        for bad in [
            "2026-12-22T24:00:00Z",
            "2026-12-22T23:60:00Z",
            "2026-12-22T23:59:60Z",
            "2026-12-22 23:59:59Z",
            "2026-12-22T23:59:59+00:00",
            "2026-12-22T23:59:59é",
        ] {
            assert!(!is_valid_utc_timestamp(bad), "{bad}");
        }
        assert_eq!(
            decode_hex_exact("0a1f", 4, "h", "p").unwrap(),
            vec![0x0a, 0x1f]
        );
        for bad in ["0A1f", "0a1", "0a1g"] {
            assert!(decode_hex_exact(bad, 4, "h", "p").is_err(), "{bad}");
        }
        assert!(quantize_svg_f64(-0.0, 2).is_sign_positive());
        assert!(quantize_svg_f64(f64::NAN, 2).is_nan());
        assert_eq!(quantize_svg_f64(1.375, 2), 1.38);
        assert_eq!(quantize_svg_f64(1.125, 2), 1.12);
        assert_eq!(quantize_svg_f64(f64::NEG_INFINITY, 2), f64::NEG_INFINITY);
        assert_eq!(parse_legacy_miner("WULF"), Some(LegacyNamedMiner::Wulf));
        assert_eq!(parse_legacy_miner("CIFR"), Some(LegacyNamedMiner::Cifr));
        assert_eq!(parse_legacy_miner("CORZ"), Some(LegacyNamedMiner::Corz));
        assert_eq!(parse_legacy_miner("MARA"), Some(LegacyNamedMiner::Mara));
        assert_eq!(parse_legacy_miner("RIOT"), Some(LegacyNamedMiner::Riot));
        assert_eq!(parse_legacy_miner("CLSK"), Some(LegacyNamedMiner::Clsk));
        assert_eq!(parse_legacy_miner("UNKNOWN"), None);
    }

    #[test]
    fn svg_width_and_margin_top_helpers_pin_floor_and_clearance() -> Result<(), CliError> {
        let (schema, text) = load_default_schema_and_policy();
        let original = validate_and_decode_backtest_policy(
            &schema,
            &wire(&text),
            "test.json",
            "digest".into(),
        )?
        .svg_render;
        let mut p = SvgRenderPolicy {
            tick_font_px: 2.0, // forces max(4.0) char_w floor
            x_ticks: 3,
            title_font_px: 18.0,
            subtitle_font_px: 12.0,
            axis_label_font_px: 10.0,
            ..original
        };
        let min_w = required_svg_plot_width_for_ticks_px(&p);
        let expected_label_w = SVG_DATE_TICK_CHARS * 4.0;
        assert_eq!(
            min_w,
            3.0 * (expected_label_w + MIN_SVG_X_TICK_GAP_PX) + 2.0
        );
        p.tick_font_px = 10.04;
        assert_eq!(
            required_svg_plot_width_for_ticks_px(&p),
            3.0 * (10.0 * (10.0 * 0.56) + MIN_SVG_X_TICK_GAP_PX) + 2.0
        );
        p.title_font_px = 20.0;
        assert_eq!(
            required_svg_margin_top_px(&p),
            20.0 + 12.0 + 16.0 + 6.0 + 10.0 + 8.0
        );
        p.margin_top_px = 100.0;
        p.x_ticks = 2;
        p.tick_font_px = 2.0;
        p.margin_left_px = 50.0;
        p.margin_right_px = 40.0;
        p.width_px = MIN_SVG_PLOT_WIDTH_PX + 50.0 + 40.0 - 0.5;
        assert!(
            validate_svg_render_policy_invariants(&p)
                .unwrap_err()
                .contains("usable plot width")
        );
        p.width_px = MIN_SVG_PLOT_WIDTH_PX + 50.0 + 40.0;
        validate_svg_render_policy_invariants(&p).expect("exact minimum plot width must pass");
        Ok(())
    }
}
