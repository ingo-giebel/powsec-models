//! End-to-end Gate `M3.4` backtest orchestration, deterministic JSON/RFC-4180 CSV serialization,
//! SHA-256 artifact sealing, and vector SVG figure emission for `powsec-cli backtest`
//! (`PSM-REQ-001`, `PSM-REQ-002`, `PSM-REQ-008`).

use std::collections::BTreeMap;
use std::fs;
use std::path::Path;

use powsec_core::ablation::{
    AblationEngineId, AblationEstimand, MatchedStreamAblationReport,
    execute_regime2_conditioned_ablation,
};
use powsec_core::dataset::{load_verified_treasury_sale_windows, verify_dataset_manifest_file};
use powsec_core::dataset_series::{
    load_verified_btc_spot_and_ai_index_daily, load_verified_daily_chain_stats,
};
use powsec_core::early_warning::{
    BinaryClassificationSummary, ContinuousSeriesComparison, EarlyWarningReport,
    evaluate_early_warning_indicators,
};
use powsec_core::hindcast::{
    HindcastSaleWindowSpec, Regime2HindcastReport, execute_regime2_hindcast,
    load_verified_regime2_conditioning_schedule,
};
use powsec_core::scenario::load_verified_scenario_file;
use powsec_core::scorecard::{
    CadenceInferenceReport, CalendarSeriesEvaluation, DisclosureScoringStatus,
    LegacyCalendarStatus, Table3ScorecardReport, canonical_report_digest,
    evaluate_table3_scorecard,
};
use powsec_core::scoring::ForecastScores;
use powsec_core::sha256::sha256_hex;
use powsec_core::wire_json::{WireJsonNumber, WireJsonValue};

use crate::backtest_policy::BacktestPolicy;
use crate::backtest_svg::{
    DailyTrajectoryPoint, render_fig1_hindcast_trajectories,
    render_fig2_table3_scorecard_comparison, render_fig3_engine_shapley_attribution,
    render_fig4_early_warning_timeline,
};
use crate::{CliError, CliRuntimePolicy};

/// Inputs controlling one `powsec-cli backtest` execution.
#[derive(Debug, Clone)]
pub struct BacktestRequest<'a> {
    /// Repository root containing policies, schemas, scenarios, and pinned empirical datasets.
    pub repo_root: &'a Path,
    /// Repository-relative path to `cli-runtime-policy.json`.
    pub policy_rel_path: &'a str,
    /// Repository-relative path to `backtest-policy.json`.
    pub backtest_policy_rel_path: &'a str,
    /// Optional override for `ex_ante_scenario_rel_path`.
    pub scenario_override_rel_path: Option<&'a str>,
    /// Optional override for `CliRuntimePolicy.rayon_threads`.
    pub threads_override: Option<usize>,
    /// Optional override for `default_hindcast_paths`.
    pub paths_override: Option<u32>,
    /// Optional override for `default_ablation_paths`.
    pub ablation_paths_override: Option<u32>,
    /// Destination directory where all deterministic JSON, CSV, and SVG artifacts are written.
    pub output_dir: &'a Path,
}

/// Emitted artifact record included in `backtest-manifest.json`.
#[derive(Debug, Clone, PartialEq, Eq)]
struct EmittedArtifact {
    file: String,
    bytes: u64,
    sha256: String,
}

fn bt_err(detail: impl Into<String>) -> CliError {
    CliError::Backtest {
        detail: detail.into(),
    }
}

fn json_num_f64(val: f64) -> Result<WireJsonValue, CliError> {
    if !val.is_finite() {
        return Err(bt_err(format!(
            "non-finite float `{val}` cannot be serialized to JSON"
        )));
    }
    let clean = if val == 0.0 { 0.0 } else { val };
    Ok(WireJsonValue::Number(WireJsonNumber::Float {
        value: clean,
        has_fraction_or_exponent: true,
    }))
}

fn json_opt_f64(val: Option<f64>) -> Result<WireJsonValue, CliError> {
    match val {
        Some(v) => json_num_f64(v),
        None => Ok(WireJsonValue::Null),
    }
}

fn json_u64(val: u64) -> WireJsonValue {
    WireJsonValue::Number(WireJsonNumber::UnsignedInt(val))
}

fn json_str(val: impl Into<String>) -> WireJsonValue {
    WireJsonValue::String(val.into())
}

fn csv_escape(raw: &str) -> String {
    if raw.contains(',') || raw.contains('"') || raw.contains('\n') || raw.contains('\r') {
        let mut out = String::with_capacity(raw.len() + 2);
        out.push('"');
        for ch in raw.chars() {
            if ch == '"' {
                out.push('"');
            }
            out.push(ch);
        }
        out.push('"');
        out
    } else {
        String::from(raw)
    }
}

fn fmt_csv_f64(val: f64) -> String {
    if !val.is_finite() {
        String::from("nan")
    } else {
        let clean = if val == 0.0 { 0.0 } else { val };
        if clean.abs() >= 1.0e9 || (clean != 0.0 && clean.abs() < 1.0e-4) {
            format!("{clean:.8e}")
        } else {
            let s = format!("{clean:.10}");
            let trimmed = s.trim_end_matches('0').trim_end_matches('.');
            if trimmed.is_empty() || trimmed == "-0" {
                String::from("0")
            } else {
                String::from(trimmed)
            }
        }
    }
}

fn fmt_csv_opt_f64(val: Option<f64>) -> String {
    val.map(fmt_csv_f64).unwrap_or_default()
}

fn write_artifact_atomic(
    output_dir: &Path,
    file_name: &str,
    content: &[u8],
) -> Result<EmittedArtifact, CliError> {
    let dest = output_dir.join(file_name);
    let tmp = output_dir.join(format!(".{file_name}.tmp.{}", std::process::id()));
    fs::write(&tmp, content).map_err(|err| CliError::OutputIo {
        destination: tmp.display().to_string(),
        detail: err.to_string(),
    })?;
    fs::rename(&tmp, &dest).map_err(|err| {
        let _ = fs::remove_file(&tmp);
        CliError::OutputIo {
            destination: dest.display().to_string(),
            detail: err.to_string(),
        }
    })?;
    Ok(EmittedArtifact {
        file: String::from(file_name),
        bytes: content.len() as u64,
        sha256: sha256_hex(content),
    })
}

fn serialize_pretty_json(val: &WireJsonValue) -> Result<String, CliError> {
    val.to_pretty_json()
        .map_err(|err| bt_err(format!("JSON serialization failed: {err}")))
}

fn engine_slug(eng: AblationEngineId) -> &'static str {
    match eng {
        AblationEngineId::Engine1DiscreteDaa => "e1_discrete_daa",
        AblationEngineId::Engine2AiEquityAndCounterpartyBeta => "e2_ai_equity_beta",
        AblationEngineId::Engine3CohortPoolRoutingAndFiltering => "e3_cohort_pool_routing",
        AblationEngineId::Engine4ElasticFeeEviction => "e4_elastic_fee_eviction",
        AblationEngineId::Engine5DepthEvaporationAndCorporateGate => "e5_depth_and_corporate_gate",
    }
}

fn estimand_slug(est: AblationEstimand) -> &'static str {
    match est {
        AblationEstimand::HashrateSurvivalExceedance => "hashrate_survival_exceedance",
        AblationEstimand::MinActiveHashrateFraction => "min_active_hashrate_fraction",
        AblationEstimand::PeakEpochDurationSeconds => "peak_epoch_duration_seconds",
        AblationEstimand::MaxLogPriceDrawdown => "max_log_price_drawdown",
        AblationEstimand::TerminalLogBtcPrice => "terminal_log_btc_price",
        AblationEstimand::TotalFeeRevenueBtc => "total_fee_revenue_btc",
        AblationEstimand::PermanentlyInsolventCohortFraction => {
            "permanently_insolvent_cohort_fraction"
        }
        AblationEstimand::CorporateEquityWipeoutRate => "corporate_equity_wipeout_rate",
        AblationEstimand::PeakEntityHhiLb => "peak_entity_hhi_lb",
    }
}

fn scores_to_json(scores: &ForecastScores) -> Result<WireJsonValue, CliError> {
    let mut m = BTreeMap::new();
    m.insert(String::from("count"), json_u64(scores.count as u64));
    m.insert(String::from("rmse"), json_num_f64(scores.rmse)?);
    m.insert(
        String::from("mean_pinball_q05"),
        json_num_f64(scores.mean_pinball[0])?,
    );
    m.insert(
        String::from("mean_pinball_q50"),
        json_num_f64(scores.mean_pinball[1])?,
    );
    m.insert(
        String::from("mean_pinball_q95"),
        json_num_f64(scores.mean_pinball[2])?,
    );
    m.insert(
        String::from("exceedance_q05"),
        json_num_f64(scores.exceedance[0])?,
    );
    m.insert(
        String::from("exceedance_q50"),
        json_num_f64(scores.exceedance[1])?,
    );
    m.insert(
        String::from("exceedance_q95"),
        json_num_f64(scores.exceedance[2])?,
    );
    Ok(WireJsonValue::Object(m))
}

struct InferenceFields {
    status: &'static str,
    nw_mse: Option<f64>,
    nw_p50: Option<f64>,
    nw_p95: Option<f64>,
    bs_mse: Option<f64>,
    bs_p50: Option<f64>,
    bs_p95: Option<f64>,
}

fn extract_inference_fields(inf: &CadenceInferenceReport) -> InferenceFields {
    match inf {
        CadenceInferenceReport::Verified {
            newey_west_se,
            stationary_bootstrap_se,
            ..
        } => InferenceFields {
            status: "verified",
            nw_mse: Some(newey_west_se.squared_error),
            nw_p50: Some(newey_west_se.pinball_50),
            nw_p95: Some(newey_west_se.pinball_95),
            bs_mse: Some(stationary_bootstrap_se.squared_error),
            bs_p50: Some(stationary_bootstrap_se.pinball_50),
            bs_p95: Some(stationary_bootstrap_se.pinball_95),
        },
        CadenceInferenceReport::BrokenCadence { .. } => InferenceFields {
            status: "broken_cadence",
            nw_mse: None,
            nw_p50: None,
            nw_p95: None,
            bs_mse: None,
            bs_p50: None,
            bs_p95: None,
        },
        CadenceInferenceReport::IrregularDisclosureIntervals { .. } => InferenceFields {
            status: "irregular_intervals",
            nw_mse: None,
            nw_p50: None,
            nw_p95: None,
            bs_mse: None,
            bs_p50: None,
            bs_p95: None,
        },
    }
}

fn series_eval_to_json(eval: &CalendarSeriesEvaluation) -> Result<WireJsonValue, CliError> {
    let mut m = BTreeMap::new();
    m.insert(
        String::from("evaluated_pairs"),
        json_u64(eval.evaluated_pairs as u64),
    );
    m.insert(String::from("scores"), scores_to_json(&eval.scores)?);
    let f = extract_inference_fields(&eval.inference);
    m.insert(String::from("cadence_status"), json_str(f.status));
    m.insert(String::from("newey_west_mse_se"), json_opt_f64(f.nw_mse)?);
    m.insert(
        String::from("newey_west_pinball_q50_se"),
        json_opt_f64(f.nw_p50)?,
    );
    m.insert(
        String::from("newey_west_pinball_q95_se"),
        json_opt_f64(f.nw_p95)?,
    );
    m.insert(String::from("bootstrap_mse_se"), json_opt_f64(f.bs_mse)?);
    m.insert(
        String::from("bootstrap_pinball_q50_se"),
        json_opt_f64(f.bs_p50)?,
    );
    m.insert(
        String::from("bootstrap_pinball_q95_se"),
        json_opt_f64(f.bs_p95)?,
    );
    Ok(WireJsonValue::Object(m))
}

struct ScorecardRowCsv {
    row_id: &'static str,
    metric: &'static str,
    model_version: &'static str,
    sample_count: usize,
    rmse: Option<f64>,
    pinball_q05: Option<f64>,
    pinball_q50: Option<f64>,
    pinball_q95: Option<f64>,
    exceedance_q05: Option<f64>,
    exceedance_q50: Option<f64>,
    exceedance_q95: Option<f64>,
    cadence_status: &'static str,
    nw_mse_se: Option<f64>,
    bs_mse_se: Option<f64>,
    spearman: Option<f64>,
    note: String,
}

fn push_eval_row(
    rows: &mut Vec<ScorecardRowCsv>,
    row_id: &'static str,
    metric: &'static str,
    eval: &CalendarSeriesEvaluation,
    note: &str,
) {
    let f = extract_inference_fields(&eval.inference);
    rows.push(ScorecardRowCsv {
        row_id,
        metric,
        model_version: "v2.0.0",
        sample_count: eval.evaluated_pairs,
        rmse: Some(eval.scores.rmse),
        pinball_q05: Some(eval.scores.mean_pinball[0]),
        pinball_q50: Some(eval.scores.mean_pinball[1]),
        pinball_q95: Some(eval.scores.mean_pinball[2]),
        exceedance_q05: Some(eval.scores.exceedance[0]),
        exceedance_q50: Some(eval.scores.exceedance[1]),
        exceedance_q95: Some(eval.scores.exceedance[2]),
        cadence_status: f.status,
        nw_mse_se: f.nw_mse,
        bs_mse_se: f.bs_mse,
        spearman: None,
        note: String::from(note),
    });
}

fn legacy_status_str(st: &LegacyCalendarStatus) -> &'static str {
    match st {
        LegacyCalendarStatus::NotApplicable { .. } => "not_applicable",
    }
}

fn build_scorecard_artifacts(
    scorecard: &Table3ScorecardReport,
) -> Result<(String, String), CliError> {
    let mut rows = Vec::new();
    push_eval_row(
        &mut rows,
        "R1",
        "spot_btc_close_usd",
        &scorecard.row1_spot_btc.v2_spot_btc_close_usd,
        legacy_status_str(&scorecard.row1_spot_btc.legacy_calendar_status),
    );
    push_eval_row(
        &mut rows,
        "R2",
        "daily_active_hashrate_ehs",
        &scorecard
            .row2_hashrate_and_difficulty
            .v2_daily_active_hashrate_ehs,
        "daily active hashrate",
    );
    push_eval_row(
        &mut rows,
        "R2",
        "daily_difficulty_close",
        &scorecard
            .row2_hashrate_and_difficulty
            .v2_daily_difficulty_close,
        "daily difficulty close",
    );
    push_eval_row(
        &mut rows,
        "R2",
        "epoch_retarget_difficulty",
        &scorecard
            .row2_hashrate_and_difficulty
            .v2_epoch_retarget_difficulty,
        "completed retarget epochs",
    );
    push_eval_row(
        &mut rows,
        "R3",
        "epoch_duration_seconds",
        &scorecard.row3_epoch_duration.v2_epoch_duration_seconds,
        "completed epochs 464..=484; open tail 485 censored",
    );
    push_eval_row(
        &mut rows,
        "R4",
        "inscription_fee_share",
        &scorecard.row4_fee_and_feerate.v2_inscription_fee_share,
        "daily inscription fee share",
    );
    push_eval_row(
        &mut rows,
        "R4",
        "clearing_fee_sat_per_vb",
        &scorecard.row4_fee_and_feerate.v2_clearing_fee_sat_per_vb,
        "daily closing fee rate",
    );
    push_eval_row(
        &mut rows,
        "R5",
        "ai_pivot_vs_pureplay_equity_spread",
        &scorecard.row5_ai_equity_spread.v2_equity_spread_log_return,
        "open US equity sessions",
    );
    push_eval_row(
        &mut rows,
        "R6",
        "etf_positive_part_redemption_btc",
        &scorecard
            .row6_spot_etf_redemption
            .v2_positive_part_redemption_btc,
        "open NYSE sessions",
    );
    push_eval_row(
        &mut rows,
        "R6",
        "etf_signed_net_outflow_btc",
        &scorecard.row6_spot_etf_redemption.v2_signed_net_outflow_btc,
        "open NYSE sessions",
    );
    push_eval_row(
        &mut rows,
        "R7",
        "cme_annualized_basis_pct",
        &scorecard
            .row7_cme_basis_and_unwind
            .v2_cme_annualized_basis_pct,
        "observed CME sessions excluding expiry rolls",
    );
    let cftc = &scorecard.row7_cme_basis_and_unwind.cftc_interval_unwind;
    rows.push(ScorecardRowCsv {
        row_id: "R7",
        metric: "cftc_weekly_oi_unwind_btc",
        model_version: "v2.0.0",
        sample_count: cftc.interval_count,
        rmse: Some(cftc.positive_part_unwind.point_rmse_btc),
        pinball_q05: None,
        pinball_q50: None,
        pinball_q95: None,
        exceedance_q05: None,
        exceedance_q50: None,
        exceedance_q95: None,
        cadence_status: if cftc.uniform_contiguous_cadence {
            "verified"
        } else {
            "irregular_intervals"
        },
        nw_mse_se: cftc.positive_part_unwind.newey_west_mse_se,
        bs_mse_se: cftc.positive_part_unwind.stationary_bootstrap_mse_se,
        spearman: cftc.positive_part_unwind.spearman_rank_agreement,
        note: String::from("positive-part weekly CFTC COT unwind"),
    });
    for ent in &scorecard.row8_corporate_treasury.daily_gross_mnav {
        push_eval_row(
            &mut rows,
            "R8",
            "treasury_daily_gross_mnav",
            &ent.gross_mnav,
            &ent.entity_id,
        );
    }
    if let DisclosureScoringStatus::Scored(eval) =
        &scorecard.row8_corporate_treasury.form_8k_sale_windows
    {
        push_eval_row(
            &mut rows,
            "R8",
            "form_8k_sale_windows_btc",
            eval,
            "released post-cutoff Form 8-K sale windows",
        );
    }
    let r9 = &scorecard.row9_binned_difficulty_curve.three_way_comparison;
    rows.push(ScorecardRowCsv {
        row_id: "R9",
        metric: "binned_difficulty_ratio_equal_bin",
        model_version: "v1.2.0",
        sample_count: r9.joint_bin_indices.len(),
        rmse: Some(r9.legacy_equal_bin_rmse),
        pinball_q05: None,
        pinball_q50: None,
        pinball_q95: None,
        exceedance_q05: None,
        exceedance_q50: None,
        exceedance_q95: None,
        cadence_status: "price_bins",
        nw_mse_se: None,
        bs_mse_se: None,
        spearman: r9.legacy_spearman_rank_agreement,
        note: String::from("3-way joint populated bins"),
    });
    rows.push(ScorecardRowCsv {
        row_id: "R9",
        metric: "binned_difficulty_ratio_equal_bin",
        model_version: "v2.0.0",
        sample_count: r9.joint_bin_indices.len(),
        rmse: Some(r9.v2_equal_bin_rmse),
        pinball_q05: None,
        pinball_q50: None,
        pinball_q95: None,
        exceedance_q05: None,
        exceedance_q50: None,
        exceedance_q95: None,
        cadence_status: "price_bins",
        nw_mse_se: None,
        bs_mse_se: None,
        spearman: r9.v2_spearman_rank_agreement,
        note: String::from("3-way joint populated bins"),
    });
    rows.push(ScorecardRowCsv {
        row_id: "R9",
        metric: "binned_difficulty_ratio_weighted",
        model_version: "v1.2.0",
        sample_count: r9.joint_bin_indices.len(),
        rmse: Some(r9.legacy_realized_weighted_rmse),
        pinball_q05: None,
        pinball_q50: None,
        pinball_q95: None,
        exceedance_q05: None,
        exceedance_q50: None,
        exceedance_q95: None,
        cadence_status: "price_bins",
        nw_mse_se: None,
        bs_mse_se: None,
        spearman: r9.legacy_spearman_rank_agreement,
        note: String::from("3-way realized-count weighted"),
    });
    rows.push(ScorecardRowCsv {
        row_id: "R9",
        metric: "binned_difficulty_ratio_weighted",
        model_version: "v2.0.0",
        sample_count: r9.joint_bin_indices.len(),
        rmse: Some(r9.v2_realized_weighted_rmse),
        pinball_q05: None,
        pinball_q50: None,
        pinball_q95: None,
        exceedance_q05: None,
        exceedance_q50: None,
        exceedance_q95: None,
        cadence_status: "price_bins",
        nw_mse_se: None,
        bs_mse_se: None,
        spearman: r9.v2_spearman_rank_agreement,
        note: String::from("3-way realized-count weighted"),
    });
    rows.push(ScorecardRowCsv {
        row_id: "R10",
        metric: "miner_capitulation_curves",
        model_version: "v2.0.0",
        sample_count: scorecard
            .row10_miner_capitulation
            .miner_curve_contrasts
            .len(),
        rmse: None,
        pinball_q05: None,
        pinball_q50: None,
        pinball_q95: None,
        exceedance_q05: None,
        exceedance_q50: None,
        exceedance_q95: None,
        cadence_status: "quarterly_filings",
        nw_mse_se: None,
        bs_mse_se: None,
        spearman: None,
        note: format!(
            "{} period-end SEC XBRL evaluations",
            scorecard.row10_miner_capitulation.period_evaluations.len()
        ),
    });
    push_eval_row(
        &mut rows,
        "R11",
        "hhi_entity_lb_full_window",
        &scorecard
            .row11_pool_concentration_and_bip110
            .full_window_daily
            .hhi_entity_lb,
        "full window beneficial-entity HHI lower bound",
    );
    push_eval_row(
        &mut rows,
        "R11",
        "nakamoto_51_full_window",
        &scorecard
            .row11_pool_concentration_and_bip110
            .full_window_daily
            .nakamoto_coefficient_51,
        "full window 51% Nakamoto coefficient",
    );
    let r12 = &scorecard.row12_compliance_exit_cascade;
    rows.push(ScorecardRowCsv {
        row_id: "R12",
        metric: "exit_cascade_v2_etf_vs_realized_pos_btc",
        model_version: "v2.0.0",
        sample_count: r12.complete_window_count,
        rmse: Some(r12.v2_etf_vs_realized_positive_scores.rmse),
        pinball_q05: Some(r12.v2_etf_vs_realized_positive_scores.mean_pinball[0]),
        pinball_q50: Some(r12.v2_etf_vs_realized_positive_scores.mean_pinball[1]),
        pinball_q95: Some(r12.v2_etf_vs_realized_positive_scores.mean_pinball[2]),
        exceedance_q05: Some(r12.v2_etf_vs_realized_positive_scores.exceedance[0]),
        exceedance_q50: Some(r12.v2_etf_vs_realized_positive_scores.exceedance[1]),
        exceedance_q95: Some(r12.v2_etf_vs_realized_positive_scores.exceedance[2]),
        cadence_status: "monthly_windows",
        nw_mse_se: None,
        bs_mse_se: None,
        spearman: r12.v2_etf_vs_realized_positive_monthly_spearman,
        note: String::from("complete 30-day windows vs positive-day ETF outflows"),
    });
    rows.push(ScorecardRowCsv {
        row_id: "R12",
        metric: "exit_cascade_v2_combined_vs_realized_pos_btc",
        model_version: "v2.0.0",
        sample_count: r12.complete_window_count,
        rmse: Some(r12.v2_combined_vs_realized_positive_scores.rmse),
        pinball_q05: Some(r12.v2_combined_vs_realized_positive_scores.mean_pinball[0]),
        pinball_q50: Some(r12.v2_combined_vs_realized_positive_scores.mean_pinball[1]),
        pinball_q95: Some(r12.v2_combined_vs_realized_positive_scores.mean_pinball[2]),
        exceedance_q05: Some(r12.v2_combined_vs_realized_positive_scores.exceedance[0]),
        exceedance_q50: Some(r12.v2_combined_vs_realized_positive_scores.exceedance[1]),
        exceedance_q95: Some(r12.v2_combined_vs_realized_positive_scores.exceedance[2]),
        cadence_status: "monthly_windows",
        nw_mse_se: None,
        bs_mse_se: None,
        spearman: r12.v2_combined_vs_realized_positive_monthly_spearman,
        note: String::from("complete 30-day windows ETF+basis vs positive-day ETF outflows"),
    });

    let mut csv = String::from(
        "row_id,metric,model_version,sample_count,rmse,mean_pinball_q05,mean_pinball_q50,mean_pinball_q95,exceedance_q05,exceedance_q50,exceedance_q95,cadence_status,newey_west_mse_se,bootstrap_mse_se,spearman_rank,note\r\n",
    );
    for r in &rows {
        csv.push_str(&format!(
            "{},{},{},{},{},{},{},{},{},{},{},{},{},{},{},{}\r\n",
            r.row_id,
            r.metric,
            r.model_version,
            r.sample_count,
            fmt_csv_opt_f64(r.rmse),
            fmt_csv_opt_f64(r.pinball_q05),
            fmt_csv_opt_f64(r.pinball_q50),
            fmt_csv_opt_f64(r.pinball_q95),
            fmt_csv_opt_f64(r.exceedance_q05),
            fmt_csv_opt_f64(r.exceedance_q50),
            fmt_csv_opt_f64(r.exceedance_q95),
            r.cadence_status,
            fmt_csv_opt_f64(r.nw_mse_se),
            fmt_csv_opt_f64(r.bs_mse_se),
            fmt_csv_opt_f64(r.spearman),
            csv_escape(&r.note),
        ));
    }

    let mut root = BTreeMap::new();
    root.insert(
        String::from("report_sha256"),
        json_str(scorecard.scorecard_digest_sha256.clone()),
    );
    root.insert(
        String::from("scenario_id"),
        json_str(scorecard.scenario_id.clone()),
    );
    root.insert(
        String::from("evaluation_as_of_utc"),
        json_str(scorecard.evaluation_as_of_utc.clone()),
    );
    root.insert(
        String::from("config_sha256"),
        json_str(scorecard.config_sha256.clone()),
    );
    root.insert(
        String::from("effective_config_sha256"),
        json_str(scorecard.effective_config_sha256.clone()),
    );
    root.insert(
        String::from("effective_policy_sha256"),
        json_str(scorecard.effective_policy_sha256.clone()),
    );
    root.insert(
        String::from("scorecard_policy_sha256"),
        json_str(scorecard.scorecard_policy_sha256.clone()),
    );
    root.insert(
        String::from("calibration_manifest_sha256"),
        json_str(scorecard.calibration_manifest_sha256.clone()),
    );
    root.insert(
        String::from("evaluation_manifest_sha256"),
        json_str(scorecard.evaluation_manifest_sha256.clone()),
    );
    root.insert(
        String::from("cftc_cot_manifest_sha256"),
        json_str(scorecard.cftc_cot_manifest_sha256.clone()),
    );
    root.insert(
        String::from("legacy_provenance_sha256"),
        json_str(scorecard.legacy_provenance_sha256.clone()),
    );
    root.insert(
        String::from("bootstrap_ci_alpha"),
        json_num_f64(scorecard.bootstrap_ci_alpha)?,
    );

    let mut r_map = BTreeMap::new();
    r_map.insert(
        String::from("row1_spot_btc_close_usd"),
        series_eval_to_json(&scorecard.row1_spot_btc.v2_spot_btc_close_usd)?,
    );
    r_map.insert(
        String::from("row2_daily_active_hashrate_ehs"),
        series_eval_to_json(
            &scorecard
                .row2_hashrate_and_difficulty
                .v2_daily_active_hashrate_ehs,
        )?,
    );
    r_map.insert(
        String::from("row2_daily_difficulty_close"),
        series_eval_to_json(
            &scorecard
                .row2_hashrate_and_difficulty
                .v2_daily_difficulty_close,
        )?,
    );
    r_map.insert(
        String::from("row2_epoch_retarget_difficulty"),
        series_eval_to_json(
            &scorecard
                .row2_hashrate_and_difficulty
                .v2_epoch_retarget_difficulty,
        )?,
    );
    r_map.insert(
        String::from("row3_epoch_duration_seconds"),
        series_eval_to_json(&scorecard.row3_epoch_duration.v2_epoch_duration_seconds)?,
    );
    r_map.insert(
        String::from("row4_inscription_fee_share"),
        series_eval_to_json(&scorecard.row4_fee_and_feerate.v2_inscription_fee_share)?,
    );
    r_map.insert(
        String::from("row4_clearing_fee_sat_per_vb"),
        series_eval_to_json(&scorecard.row4_fee_and_feerate.v2_clearing_fee_sat_per_vb)?,
    );
    r_map.insert(
        String::from("row5_ai_equity_spread"),
        series_eval_to_json(&scorecard.row5_ai_equity_spread.v2_equity_spread_log_return)?,
    );
    r_map.insert(
        String::from("row6_etf_positive_part_redemption_btc"),
        series_eval_to_json(
            &scorecard
                .row6_spot_etf_redemption
                .v2_positive_part_redemption_btc,
        )?,
    );
    r_map.insert(
        String::from("row6_etf_signed_net_outflow_btc"),
        series_eval_to_json(&scorecard.row6_spot_etf_redemption.v2_signed_net_outflow_btc)?,
    );
    r_map.insert(
        String::from("row7_cme_annualized_basis_pct"),
        series_eval_to_json(
            &scorecard
                .row7_cme_basis_and_unwind
                .v2_cme_annualized_basis_pct,
        )?,
    );

    let mut r9_obj = BTreeMap::new();
    r9_obj.insert(
        String::from("joint_bin_count"),
        json_u64(r9.joint_bin_indices.len() as u64),
    );
    r9_obj.insert(
        String::from("legacy_equal_bin_rmse"),
        json_num_f64(r9.legacy_equal_bin_rmse)?,
    );
    r9_obj.insert(
        String::from("v2_equal_bin_rmse"),
        json_num_f64(r9.v2_equal_bin_rmse)?,
    );
    r9_obj.insert(
        String::from("equal_bin_rmse_diff_v2_minus_legacy"),
        json_num_f64(r9.equal_bin_rmse_diff_v2_minus_legacy)?,
    );
    r9_obj.insert(
        String::from("legacy_realized_weighted_rmse"),
        json_num_f64(r9.legacy_realized_weighted_rmse)?,
    );
    r9_obj.insert(
        String::from("v2_realized_weighted_rmse"),
        json_num_f64(r9.v2_realized_weighted_rmse)?,
    );
    r9_obj.insert(
        String::from("legacy_spearman_rank_agreement"),
        json_opt_f64(r9.legacy_spearman_rank_agreement)?,
    );
    r9_obj.insert(
        String::from("v2_spearman_rank_agreement"),
        json_opt_f64(r9.v2_spearman_rank_agreement)?,
    );
    r_map.insert(
        String::from("row9_three_way_difficulty_ratio"),
        WireJsonValue::Object(r9_obj),
    );

    let mut bip_arr = Vec::new();
    for w in &scorecard.row11_pool_concentration_and_bip110.bip110_windows {
        let mut bm = BTreeMap::new();
        bm.insert(
            String::from("epoch_index"),
            json_u64(u64::from(w.epoch_index)),
        );
        bm.insert(
            String::from("completion_date_utc"),
            json_str(w.completion_date_utc.clone()),
        );
        bm.insert(
            String::from("signaling_share"),
            json_num_f64(w.signaling_share)?,
        );
        bm.insert(
            String::from("clopper_pearson_lower"),
            json_num_f64(w.clopper_pearson_lower)?,
        );
        bm.insert(
            String::from("clopper_pearson_upper"),
            json_num_f64(w.clopper_pearson_upper)?,
        );
        bm.insert(
            String::from("v2_window_signaling_share_mean"),
            json_num_f64(w.v2_window_signaling_share.point_mean)?,
        );
        bip_arr.push(WireJsonValue::Object(bm));
    }
    r_map.insert(
        String::from("row11_bip110_windows"),
        WireJsonValue::Array(bip_arr),
    );
    r_map.insert(
        String::from("row11_hhi_entity_lb_full_window"),
        series_eval_to_json(
            &scorecard
                .row11_pool_concentration_and_bip110
                .full_window_daily
                .hhi_entity_lb,
        )?,
    );
    r_map.insert(
        String::from("row12_v2_etf_vs_realized_positive"),
        scores_to_json(&r12.v2_etf_vs_realized_positive_scores)?,
    );
    r_map.insert(
        String::from("row12_v2_combined_vs_realized_positive"),
        scores_to_json(&r12.v2_combined_vs_realized_positive_scores)?,
    );

    root.insert(String::from("rows"), WireJsonValue::Object(r_map));
    Ok((serialize_pretty_json(&WireJsonValue::Object(root))?, csv))
}

fn build_ablation_artifacts(
    ablation: &MatchedStreamAblationReport,
) -> Result<(String, String), CliError> {
    let mut csv = String::from(
        "estimand,engine,all_disabled_mean,all_enabled_mean,total_coupling_effect_mean,loo_mean,loo_se,add_one_mean,add_one_se,shapley_mean,shapley_se,shapley_efficiency_residual\r\n",
    );
    let mut analyses_json = Vec::with_capacity(ablation.analyses.len());
    for a in &ablation.analyses {
        let est_name = estimand_slug(a.estimand);
        let mut am = BTreeMap::new();
        am.insert(String::from("estimand"), json_str(est_name));
        am.insert(
            String::from("all_disabled_mean"),
            json_num_f64(a.all_disabled_mean)?,
        );
        am.insert(
            String::from("all_enabled_mean"),
            json_num_f64(a.all_enabled_mean)?,
        );
        am.insert(
            String::from("total_coupling_effect_mean"),
            json_num_f64(a.total_coupling_effect_mean)?,
        );
        am.insert(
            String::from("total_coupling_effect_se"),
            json_opt_f64(a.total_coupling_effect_se)?,
        );
        am.insert(
            String::from("non_additivity_gap_loo"),
            json_num_f64(a.non_additivity_gap_loo)?,
        );
        am.insert(
            String::from("shapley_efficiency_residual"),
            json_opt_f64(a.shapley_efficiency_residual)?,
        );
        let mut eng_arr = Vec::with_capacity(5);
        for eng in AblationEngineId::ALL {
            let loo = a.leave_one_out.iter().find(|x| x.engine == eng);
            let add_one = a
                .add_one_in
                .as_ref()
                .and_then(|v| v.iter().find(|x| x.engine == eng));
            let sh = a
                .shapley_effects
                .as_ref()
                .and_then(|v| v.iter().find(|x| x.engine == eng));
            let mut em = BTreeMap::new();
            em.insert(String::from("engine"), json_str(engine_slug(eng)));
            em.insert(
                String::from("loo_mean"),
                json_opt_f64(loo.map(|x| x.marginal_contribution_mean))?,
            );
            em.insert(
                String::from("loo_se"),
                json_opt_f64(loo.and_then(|x| x.marginal_contribution_se))?,
            );
            em.insert(
                String::from("add_one_mean"),
                json_opt_f64(add_one.map(|x| x.marginal_contribution_mean))?,
            );
            em.insert(
                String::from("add_one_se"),
                json_opt_f64(add_one.and_then(|x| x.marginal_contribution_se))?,
            );
            em.insert(
                String::from("shapley_mean"),
                json_opt_f64(sh.map(|x| x.shapley_mean))?,
            );
            em.insert(
                String::from("shapley_se"),
                json_opt_f64(sh.and_then(|x| x.shapley_se))?,
            );
            eng_arr.push(WireJsonValue::Object(em));

            csv.push_str(&format!(
                "{},{},{},{},{},{},{},{},{},{},{},{}\r\n",
                est_name,
                engine_slug(eng),
                fmt_csv_f64(a.all_disabled_mean),
                fmt_csv_f64(a.all_enabled_mean),
                fmt_csv_f64(a.total_coupling_effect_mean),
                fmt_csv_opt_f64(loo.map(|x| x.marginal_contribution_mean)),
                fmt_csv_opt_f64(loo.and_then(|x| x.marginal_contribution_se)),
                fmt_csv_opt_f64(add_one.map(|x| x.marginal_contribution_mean)),
                fmt_csv_opt_f64(add_one.and_then(|x| x.marginal_contribution_se)),
                fmt_csv_opt_f64(sh.map(|x| x.shapley_mean)),
                fmt_csv_opt_f64(sh.and_then(|x| x.shapley_se)),
                fmt_csv_opt_f64(a.shapley_efficiency_residual),
            ));
        }
        am.insert(String::from("engines"), WireJsonValue::Array(eng_arr));

        let mut pairs_arr = Vec::with_capacity(a.pairwise_leave_two_out.len());
        for p in &a.pairwise_leave_two_out {
            let mut pm = BTreeMap::new();
            pm.insert(String::from("engine_a"), json_str(engine_slug(p.engine_a)));
            pm.insert(String::from("engine_b"), json_str(engine_slug(p.engine_b)));
            pm.insert(
                String::from("joint_removal_effect_mean"),
                json_num_f64(p.joint_removal_effect_mean)?,
            );
            pm.insert(
                String::from("top_coalition_interaction_mean"),
                json_num_f64(p.top_coalition_interaction_mean)?,
            );
            pairs_arr.push(WireJsonValue::Object(pm));
        }
        am.insert(
            String::from("pairwise_leave_two_out"),
            WireJsonValue::Array(pairs_arr),
        );
        analyses_json.push(WireJsonValue::Object(am));
    }

    let mut root = BTreeMap::new();
    root.insert(
        String::from("report_sha256"),
        json_str(ablation.seal_sha256()),
    );
    root.insert(
        String::from("scenario_id"),
        json_str(ablation.scenario_id.clone()),
    );
    root.insert(
        String::from("paths_executed"),
        json_u64(u64::from(ablation.paths_executed)),
    );
    root.insert(
        String::from("steps_per_path"),
        json_u64(ablation.steps_per_path),
    );
    root.insert(
        String::from("coalitions_executed"),
        json_u64(ablation.coalitions_executed as u64),
    );
    root.insert(
        String::from("verified_stage0_matched_steps"),
        json_u64(ablation.verified_stage0_matched_steps),
    );
    root.insert(
        String::from("max_btc_conservation_residual"),
        json_num_f64(ablation.max_btc_conservation_residual)?,
    );
    root.insert(
        String::from("max_otc_conservation_residual"),
        json_num_f64(ablation.max_otc_conservation_residual)?,
    );
    root.insert(
        String::from("max_usd_conservation_residual"),
        json_num_f64(ablation.max_usd_conservation_residual)?,
    );
    root.insert(
        String::from("analyses"),
        WireJsonValue::Array(analyses_json),
    );
    Ok((serialize_pretty_json(&WireJsonValue::Object(root))?, csv))
}

fn classification_to_json(cls: &BinaryClassificationSummary) -> Result<WireJsonValue, CliError> {
    let mut m = BTreeMap::new();
    m.insert(
        String::from("sample_count"),
        json_u64(cls.sample_count as u64),
    );
    m.insert(String::from("tp"), json_u64(u64::from(cls.true_positives)));
    m.insert(String::from("fp"), json_u64(u64::from(cls.false_positives)));
    m.insert(String::from("fn"), json_u64(u64::from(cls.false_negatives)));
    m.insert(String::from("tn"), json_u64(u64::from(cls.true_negatives)));
    m.insert(
        String::from("hit_rate_recall"),
        json_opt_f64(cls.hit_rate_recall)?,
    );
    m.insert(
        String::from("false_alarm_rate"),
        json_opt_f64(cls.false_alarm_rate)?,
    );
    m.insert(
        String::from("hanssen_kuipers_skill_score"),
        json_opt_f64(cls.hanssen_kuipers_skill_score)?,
    );
    Ok(WireJsonValue::Object(m))
}

fn comparison_to_json(cmp: &ContinuousSeriesComparison) -> Result<WireJsonValue, CliError> {
    let mut m = BTreeMap::new();
    m.insert(String::from("pair_count"), json_u64(cmp.pair_count as u64));
    m.insert(String::from("point_rmse"), json_opt_f64(cmp.point_rmse)?);
    m.insert(
        String::from("mean_signed_error"),
        json_opt_f64(cmp.mean_signed_error)?,
    );
    m.insert(
        String::from("spearman_rank_agreement"),
        json_opt_f64(cmp.spearman_rank_agreement)?,
    );
    m.insert(
        String::from("newey_west_mse_se"),
        json_opt_f64(cmp.newey_west_mse_se)?,
    );
    m.insert(
        String::from("stationary_bootstrap_mse_se"),
        json_opt_f64(cmp.stationary_bootstrap_mse_se)?,
    );
    Ok(WireJsonValue::Object(m))
}

fn build_early_warning_artifacts(ew: &EarlyWarningReport) -> Result<(String, String), CliError> {
    let p1 = &ew.pillar1_hashprice_compression;
    let p2 = &ew.pillar2_epoch_dilation_and_attack;
    let etf = &ew.pillar3_cascade_triggers.etf_channel;
    let cme = &ew.pillar3_cascade_triggers.cme_basis_channel;
    let entities = &ew
        .pillar3_cascade_triggers
        .corporate_treasury_channel
        .entities;
    let comp = &ew.composite;

    let mut csv = String::from(
        "date_utc,p1_obs_hashprice_usd_ph_day,p1_sub_marginal_share,p1_warning,p2_phi,p2_attack_discount,p2_warning,p3_etf_flow_btc,p3_cme_basis_pct,p3_mnav,active_pillars,composite_warning,acute_btc_drop\r\n",
    );
    let mnav_entity = entities.first();
    for i in 0..p1.daily_records.len() {
        let r1 = &p1.daily_records[i];
        let r2 = &p2.daily_records[i];
        let re = &etf.daily_records[i];
        let rc = &cme.daily_records[i];
        let rm = mnav_entity.and_then(|e| e.daily_records.get(i));
        let rcomp = &comp.daily_records[i];
        csv.push_str(&format!(
            "{},{},{},{},{},{},{},{},{},{},{},{},{}\r\n",
            r1.date_utc,
            fmt_csv_f64(r1.observed_equilibrium_hashprice_usd_per_ph_day),
            fmt_csv_f64(r1.observed_sub_marginal_fleet_share),
            r1.warning_active,
            fmt_csv_opt_f64(r2.active_to_equilibrium_phi),
            fmt_csv_f64(r2.transient_attack_barrier_discount),
            r2.dilation_warning_active,
            fmt_csv_opt_f64(re.etf_net_flow_btc),
            fmt_csv_opt_f64(rc.cme_annualized_basis_pct),
            fmt_csv_opt_f64(rm.and_then(|x| x.gross_mnav_multiple)),
            rcomp.active_pillar_count,
            rcomp.composite_warning_active,
            rcomp.acute_btc_drop_event,
        ));
    }

    let mut root = BTreeMap::new();
    root.insert(String::from("report_sha256"), json_str(ew.seal_sha256()));
    root.insert(
        String::from("start_date_utc"),
        json_str(ew.start_date_utc.clone()),
    );
    root.insert(
        String::from("end_date_utc"),
        json_str(ew.end_date_utc.clone()),
    );
    root.insert(
        String::from("evaluation_as_of_utc"),
        json_str(ew.evaluation_as_of_utc.clone()),
    );

    let mut p1_obj = BTreeMap::new();
    p1_obj.insert(
        String::from("min_observed_hashprice_usd_per_ph_day"),
        json_num_f64(p1.min_observed_equilibrium_hashprice_usd_per_ph_day)?,
    );
    p1_obj.insert(
        String::from("min_observed_hashprice_date_utc"),
        json_str(p1.min_observed_hashprice_date_utc.clone()),
    );
    p1_obj.insert(
        String::from("max_observed_sub_marginal_fleet_share"),
        json_num_f64(p1.max_observed_sub_marginal_fleet_share)?,
    );
    p1_obj.insert(
        String::from("warning_days_count"),
        json_u64(p1.warning_days_count as u64),
    );
    p1_obj.insert(
        String::from("coincident_classification"),
        classification_to_json(&p1.coincident_classification)?,
    );
    p1_obj.insert(
        String::from("hindcast_hashprice_comparison"),
        comparison_to_json(&p1.hindcast_hashprice_comparison)?,
    );
    root.insert(
        String::from("pillar1_hashprice"),
        WireJsonValue::Object(p1_obj),
    );

    let mut p2_obj = BTreeMap::new();
    p2_obj.insert(
        String::from("completed_epochs_count"),
        json_u64(p2.completed_epoch_windows.len() as u64),
    );
    p2_obj.insert(
        String::from("dilated_epochs_count"),
        json_u64(p2.dilated_epochs_count as u64),
    );
    p2_obj.insert(
        String::from("downward_retarget_epochs_count"),
        json_u64(p2.downward_retarget_epochs_count as u64),
    );
    p2_obj.insert(
        String::from("max_transient_attack_barrier_discount"),
        json_num_f64(p2.max_transient_attack_barrier_discount)?,
    );
    p2_obj.insert(
        String::from("max_transient_discount_date_utc"),
        json_str(p2.max_transient_discount_date_utc.clone()),
    );
    p2_obj.insert(
        String::from("hindcast_epoch_duration_spearman"),
        json_opt_f64(p2.hindcast_epoch_duration_spearman)?,
    );
    root.insert(
        String::from("pillar2_epoch_dilation_attack"),
        WireJsonValue::Object(p2_obj),
    );

    let mut p3_obj = BTreeMap::new();
    let mut etf_obj = BTreeMap::new();
    etf_obj.insert(
        String::from("open_nyse_sessions"),
        json_u64(etf.open_nyse_sessions as u64),
    );
    etf_obj.insert(
        String::from("closed_nyse_days"),
        json_u64(etf.closed_nyse_days as u64),
    );
    etf_obj.insert(
        String::from("hindcast_etf_redemption_comparison"),
        comparison_to_json(&etf.hindcast_etf_redemption_comparison)?,
    );
    p3_obj.insert(String::from("etf_channel"), WireJsonValue::Object(etf_obj));

    let mut cme_obj = BTreeMap::new();
    cme_obj.insert(
        String::from("observed_cme_sessions"),
        json_u64(cme.observed_cme_sessions as u64),
    );
    cme_obj.insert(
        String::from("unarchived_expiry_roll_sessions"),
        json_u64(cme.unarchived_expiry_roll_sessions as u64),
    );
    cme_obj.insert(
        String::from("cftc_intervals_count"),
        json_u64(cme.cftc_intervals.len() as u64),
    );
    cme_obj.insert(
        String::from("pre_interval_contraction_classification"),
        classification_to_json(&cme.pre_interval_contraction_classification)?,
    );
    p3_obj.insert(
        String::from("cme_basis_channel"),
        WireJsonValue::Object(cme_obj),
    );

    let mut ent_arr = Vec::with_capacity(entities.len());
    for ent in entities {
        let mut em = BTreeMap::new();
        em.insert(String::from("entity_id"), json_str(ent.entity_id.clone()));
        em.insert(String::from("issuer_cik"), json_str(ent.issuer_cik.clone()));
        em.insert(
            String::from("disclosed_sale_windows_count"),
            json_u64(ent.disclosed_windows_count as u64),
        );
        em.insert(
            String::from("total_disclosed_btc_sold"),
            json_num_f64(ent.total_disclosed_btc_sold)?,
        );
        em.insert(
            String::from("min_observed_gross_mnav"),
            json_opt_f64(ent.min_observed_gross_mnav)?,
        );
        em.insert(
            String::from("parity_window_warned_count"),
            json_u64(ent.parity_warned_windows_count as u64),
        );
        em.insert(
            String::from("covenant_window_warned_count"),
            json_u64(ent.covenant_warned_windows_count as u64),
        );
        ent_arr.push(WireJsonValue::Object(em));
    }
    p3_obj.insert(
        String::from("corporate_treasuries"),
        WireJsonValue::Array(ent_arr),
    );
    root.insert(
        String::from("pillar3_cascade_triggers"),
        WireJsonValue::Object(p3_obj),
    );

    let mut comp_obj = BTreeMap::new();
    comp_obj.insert(
        String::from("multi_pillar_warning_days"),
        json_u64(comp.multi_pillar_warning_days as u64),
    );
    comp_obj.insert(
        String::from("acute_btc_drop_days"),
        json_u64(comp.acute_btc_drop_days as u64),
    );
    comp_obj.insert(
        String::from("coincident_classification"),
        classification_to_json(&comp.coincident_classification)?,
    );
    root.insert(String::from("composite"), WireJsonValue::Object(comp_obj));

    Ok((serialize_pretty_json(&WireJsonValue::Object(root))?, csv))
}

fn build_daily_summary_and_points(
    hindcast: &Regime2HindcastReport,
    ew: &EarlyWarningReport,
    spot_by_date: &BTreeMap<String, f64>,
    chain_by_date: &BTreeMap<String, (f64, f64, Option<f64>)>,
) -> Result<(String, Vec<DailyTrajectoryPoint>), CliError> {
    let mut csv = String::from(
        "date_utc,realized_spot_btc_usd,hc_spot_q05,hc_spot_q50,hc_spot_q95,realized_hashrate_ehs,hc_hr_q05,hc_hr_q50,hc_hr_q95,realized_difficulty,hc_diff_q05,hc_diff_q50,hc_diff_q95,realized_total_fee_btc,hc_fee_q05,hc_fee_q50,hc_fee_q95,realized_hashprice_usd_ph_day,hc_hashprice_usd_ph_day\r\n",
    );
    let mut points = Vec::with_capacity(hindcast.daily.len());
    let p1_recs = &ew.pillar1_hashprice_compression.daily_records;
    let p2_recs = &ew.pillar2_epoch_dilation_and_attack.daily_records;

    for (i, d) in hindcast.daily.iter().enumerate() {
        let spot_obs = spot_by_date.get(&d.date_utc).copied();
        let (diff_obs, fee_obs, hr_chain_obs) = chain_by_date
            .get(&d.date_utc)
            .copied()
            .unwrap_or((f64::NAN, f64::NAN, None));
        let hr_obs = p2_recs
            .get(i)
            .and_then(|r| r.observed_active_hashrate_ehs)
            .or(hr_chain_obs);
        let hp_obs = p1_recs
            .get(i)
            .map(|r| r.observed_equilibrium_hashprice_usd_per_ph_day)
            .unwrap_or(0.0);
        let hp_hc = p1_recs
            .get(i)
            .map(|r| r.hindcast_equilibrium_hashprice_usd_per_ph_day)
            .unwrap_or(0.0);
        let fee_blk_obs = p1_recs
            .get(i)
            .map(|r| r.realized_fee_per_block_btc)
            .unwrap_or(0.0);
        let fee_blk_hc = p1_recs
            .get(i)
            .map(|r| r.hindcast_fee_per_block_btc)
            .unwrap_or(0.0);

        csv.push_str(&format!(
            "{},{},{},{},{},{},{},{},{},{},{},{},{},{},{},{},{},{},{}\r\n",
            d.date_utc,
            fmt_csv_opt_f64(spot_obs),
            fmt_csv_f64(d.spot_btc_close_usd.quantiles[0]),
            fmt_csv_f64(d.spot_btc_close_usd.quantiles[1]),
            fmt_csv_f64(d.spot_btc_close_usd.quantiles[2]),
            fmt_csv_opt_f64(hr_obs),
            fmt_csv_f64(d.active_hashrate_ehs.quantiles[0]),
            fmt_csv_f64(d.active_hashrate_ehs.quantiles[1]),
            fmt_csv_f64(d.active_hashrate_ehs.quantiles[2]),
            fmt_csv_f64(diff_obs),
            fmt_csv_f64(d.difficulty_close.quantiles[0]),
            fmt_csv_f64(d.difficulty_close.quantiles[1]),
            fmt_csv_f64(d.difficulty_close.quantiles[2]),
            fmt_csv_f64(fee_obs),
            fmt_csv_f64(d.total_fee_btc.quantiles[0]),
            fmt_csv_f64(d.total_fee_btc.quantiles[1]),
            fmt_csv_f64(d.total_fee_btc.quantiles[2]),
            fmt_csv_f64(hp_obs),
            fmt_csv_f64(hp_hc),
        ));

        points.push(DailyTrajectoryPoint {
            date_utc: d.date_utc.clone(),
            realized_hashrate_ehs: hr_obs,
            hindcast_hashrate_q: d.active_hashrate_ehs.quantiles,
            realized_difficulty_t: if diff_obs.is_finite() {
                diff_obs / 1.0e12
            } else {
                d.difficulty_close.quantiles[1] / 1.0e12
            },
            hindcast_difficulty_q50_t: d.difficulty_close.quantiles[1] / 1.0e12,
            realized_hashprice: hp_obs,
            hindcast_hashprice: hp_hc,
            realized_fee_per_block_btc: fee_blk_obs,
            hindcast_fee_per_block_btc: fee_blk_hc,
        });
    }

    Ok((csv, points))
}

/// Executes the complete Gate `M3.4` backtest pipeline, writes all SHA-256-sealed JSON, CSV, and
/// SVG artifacts atomically into `request.output_dir`, and returns the pretty-printed
/// `backtest-manifest.json` receipt.
///
/// # Guarantees
///
/// - Verifies runtime policy, backtest policy, scenario schema, dataset manifest SHA-256 pins,
///   scorecard canonical digest, ablation tamper seal, and early-warning report seal before
///   writing any output artifact.
/// - Emits bit-for-bit identical output artifacts across `--threads` settings for identical policy
///   and path counts.
///
/// # Caller requirements
///
/// - `request.repo_root` must contain valid policy, schema, scenario, and pinned empirical data.
/// - `request.output_dir` must be writable (created if absent).
///
/// # Errors
///
/// Returns [`CliError`] if policy/scenario validation, simulation, seal verification, SVG
/// rendering, or atomic file writing fails.
pub fn execute_backtest_pipeline(request: &BacktestRequest<'_>) -> Result<String, CliError> {
    let runtime_policy =
        CliRuntimePolicy::load_from_repo(request.repo_root, request.policy_rel_path)?;
    let bt_policy =
        BacktestPolicy::load_from_repo(request.repo_root, request.backtest_policy_rel_path)?;
    let dataset_policy = runtime_policy.scenario_loader_policy().dataset_policy;
    let scenario_rel = request
        .scenario_override_rel_path
        .unwrap_or(bt_policy.ex_ante_scenario_rel_path.as_str());
    let verified_scenario = load_verified_scenario_file(
        request.repo_root,
        scenario_rel,
        &runtime_policy.scenario_loader_policy(),
    )?;

    let eval_manifest = verify_dataset_manifest_file(
        request.repo_root,
        &bt_policy.evaluation_manifest_rel_path,
        &dataset_policy,
    )
    .map_err(|err| bt_err(format!("evaluation manifest verification failed: {err}")))?;

    let sales = load_verified_treasury_sale_windows(
        request.repo_root,
        &bt_policy.evaluation_manifest_rel_path,
        &dataset_policy,
    )
    .map_err(|err| bt_err(format!("failed loading treasury sale windows: {err}")))?;

    let cik_to_entity: BTreeMap<&str, &str> = bt_policy
        .scorecard
        .treasury_entity_ciks
        .iter()
        .map(|(entity, cik)| (cik.as_str(), entity.as_str()))
        .collect();
    let sale_windows: Vec<HindcastSaleWindowSpec> = sales
        .iter()
        .filter_map(|s| {
            let entity = cik_to_entity.get(s.observation.key.issuer_cik.as_str())?;
            if s.observation.key.start_date_utc.as_str()
                >= bt_policy.hindcast_start_date_utc.as_str()
                && s.observation.key.end_date_utc.as_str()
                    <= bt_policy.hindcast_end_date_utc.as_str()
            {
                Some(HindcastSaleWindowSpec {
                    entity_id: String::from(*entity),
                    start_date_utc: s.observation.key.start_date_utc.clone(),
                    end_date_utc: s.observation.key.end_date_utc.clone(),
                })
            } else {
                None
            }
        })
        .collect();

    let threads = request
        .threads_override
        .unwrap_or(runtime_policy.rayon_threads);
    let boundary = bt_policy.experiment_boundary(
        verified_scenario.dataset_manifest.manifest_sha256.clone(),
        eval_manifest.manifest_sha256.clone(),
    );
    let hindcast_policy = bt_policy.hindcast_execution_policy(
        threads,
        request.paths_override,
        boundary.clone(),
        sale_windows,
    );
    let schedule = load_verified_regime2_conditioning_schedule(
        request.repo_root,
        &bt_policy.evaluation_manifest_rel_path,
        &dataset_policy,
        &bt_policy.origin_cutoff_utc,
        &bt_policy.hindcast_end_date_utc,
    )
    .map_err(|err| bt_err(format!("failed loading conditioning schedule: {err}")))?;

    let hindcast = execute_regime2_hindcast(&verified_scenario, &schedule, &hindcast_policy)
        .map_err(|err| bt_err(format!("Regime 2 hindcast execution failed: {err}")))?;

    let scorecard_policy = bt_policy.table3_scorecard_policy(dataset_policy);
    let scorecard = evaluate_table3_scorecard(
        request.repo_root,
        &verified_scenario,
        &hindcast_policy,
        &hindcast,
        &scorecard_policy,
    )
    .map_err(|err| bt_err(format!("Table 3 scorecard evaluation failed: {err}")))?;
    let recomputed_sc_digest = canonical_report_digest(&scorecard);
    if recomputed_sc_digest != scorecard.scorecard_digest_sha256 {
        return Err(bt_err(
            "Table 3 scorecard canonical SHA-256 digest mismatch",
        ));
    }

    let ablation_policy =
        bt_policy.ablation_execution_policy(threads, request.ablation_paths_override);
    let ablation_boundary = bt_policy.ablation_boundary_policy(boundary);
    let ablation = execute_regime2_conditioned_ablation(
        &verified_scenario,
        &schedule,
        &ablation_boundary,
        &ablation_policy,
    )
    .map_err(|err| bt_err(format!("Engine 1-5 ablation execution failed: {err}")))?;
    ablation
        .verify_untampered()
        .map_err(|err| bt_err(format!("ablation report seal verification failed: {err}")))?;

    let ew_policy = bt_policy.early_warning_policy(dataset_policy);
    let ew = evaluate_early_warning_indicators(
        request.repo_root,
        &verified_scenario,
        &hindcast_policy,
        &hindcast,
        &ew_policy,
    )
    .map_err(|err| bt_err(format!("early-warning indicator evaluation failed: {err}")))?;
    ew.verify_seal().map_err(|err| {
        bt_err(format!(
            "early-warning report seal verification failed: {err}"
        ))
    })?;

    let spot_series = load_verified_btc_spot_and_ai_index_daily(
        request.repo_root,
        &bt_policy.evaluation_manifest_rel_path,
        &dataset_policy,
    )
    .map_err(|err| bt_err(format!("failed loading Table 2 spot series: {err}")))?;
    let spot_by_date: BTreeMap<String, f64> = spot_series
        .daily_observations
        .into_iter()
        .map(|r| (r.date_utc, r.btc_close_usd))
        .collect();

    let chain_stats = load_verified_daily_chain_stats(
        request.repo_root,
        &bt_policy.evaluation_manifest_rel_path,
        &dataset_policy,
    )
    .map_err(|err| bt_err(format!("failed loading Table 1 chain stats: {err}")))?;
    let chain_by_date: BTreeMap<String, (f64, f64, Option<f64>)> = chain_stats
        .into_iter()
        .map(|r| {
            (
                r.date_utc,
                (
                    r.difficulty_close,
                    r.total_fee_btc,
                    r.estimated_active_hashrate_ehs,
                ),
            )
        })
        .collect();

    let (sc_json, sc_csv) = build_scorecard_artifacts(&scorecard)?;
    let (ab_json, ab_csv) = build_ablation_artifacts(&ablation)?;
    let (ew_json, ew_csv) = build_early_warning_artifacts(&ew)?;
    let (daily_csv, traj_points) =
        build_daily_summary_and_points(&hindcast, &ew, &spot_by_date, &chain_by_date)?;

    let fig1_svg =
        render_fig1_hindcast_trajectories(&traj_points, &hindcast, &bt_policy.svg_render)?;
    let fig2_svg = render_fig2_table3_scorecard_comparison(&scorecard, &bt_policy.svg_render)?;
    let fig3_svg = render_fig3_engine_shapley_attribution(&ablation, &bt_policy.svg_render)?;
    let fig4_svg = render_fig4_early_warning_timeline(&ew, &bt_policy.svg_render)?;

    fs::create_dir_all(request.output_dir).map_err(|err| CliError::OutputIo {
        destination: request.output_dir.display().to_string(),
        detail: err.to_string(),
    })?;

    let artifacts = vec![
        write_artifact_atomic(
            request.output_dir,
            "table3-scorecard.json",
            sc_json.as_bytes(),
        )?,
        write_artifact_atomic(
            request.output_dir,
            "table3-scorecard.csv",
            sc_csv.as_bytes(),
        )?,
        write_artifact_atomic(
            request.output_dir,
            "engine-ablation-shapley.json",
            ab_json.as_bytes(),
        )?,
        write_artifact_atomic(
            request.output_dir,
            "engine-ablation-shapley.csv",
            ab_csv.as_bytes(),
        )?,
        write_artifact_atomic(
            request.output_dir,
            "early-warning-indicators.json",
            ew_json.as_bytes(),
        )?,
        write_artifact_atomic(
            request.output_dir,
            "early-warning-indicators.csv",
            ew_csv.as_bytes(),
        )?,
        write_artifact_atomic(
            request.output_dir,
            "hindcast-daily-summary.csv",
            daily_csv.as_bytes(),
        )?,
        write_artifact_atomic(
            request.output_dir,
            "fig1-hindcast-trajectories.svg",
            fig1_svg.as_bytes(),
        )?,
        write_artifact_atomic(
            request.output_dir,
            "fig2-table3-scorecard-comparison.svg",
            fig2_svg.as_bytes(),
        )?,
        write_artifact_atomic(
            request.output_dir,
            "fig3-engine-shapley-attribution.svg",
            fig3_svg.as_bytes(),
        )?,
        write_artifact_atomic(
            request.output_dir,
            "fig4-early-warning-timeline.svg",
            fig4_svg.as_bytes(),
        )?,
    ];

    let mut manifest = BTreeMap::new();
    manifest.insert(String::from("receipt_kind"), json_str("backtest_manifest"));
    manifest.insert(
        String::from("backtest_policy_id"),
        json_str(bt_policy.policy_id.clone()),
    );
    manifest.insert(
        String::from("backtest_policy_sha256"),
        json_str(bt_policy.policy_sha256.clone()),
    );
    manifest.insert(
        String::from("runtime_policy_id"),
        json_str(runtime_policy.policy_id.clone()),
    );
    manifest.insert(
        String::from("runtime_policy_sha256"),
        json_str(runtime_policy.policy_sha256.clone()),
    );
    let prov = hindcast
        .provenance
        .clone()
        .with_policy_sha256(runtime_policy.policy_sha256);
    manifest.insert(String::from("run_provenance"), prov.to_wire_json());
    manifest.insert(
        String::from("scenario_sha256"),
        json_str(scorecard.config_sha256.clone()),
    );
    manifest.insert(
        String::from("calibration_manifest_sha256"),
        json_str(scorecard.calibration_manifest_sha256.clone()),
    );
    manifest.insert(
        String::from("evaluation_manifest_sha256"),
        json_str(scorecard.evaluation_manifest_sha256.clone()),
    );
    manifest.insert(
        String::from("cftc_cot_manifest_sha256"),
        json_str(scorecard.cftc_cot_manifest_sha256.clone()),
    );
    let mut seals = BTreeMap::new();
    seals.insert(
        String::from("table3_scorecard_sha256"),
        json_str(scorecard.scorecard_digest_sha256.clone()),
    );
    seals.insert(
        String::from("engine_ablation_sha256"),
        json_str(ablation.seal_sha256()),
    );
    seals.insert(
        String::from("early_warning_sha256"),
        json_str(ew.seal_sha256()),
    );
    manifest.insert(String::from("report_seals"), WireJsonValue::Object(seals));

    let mut summary = BTreeMap::new();
    summary.insert(
        String::from("hindcast_paths"),
        json_u64(u64::from(hindcast.paths_executed)),
    );
    summary.insert(
        String::from("ablation_paths_per_coalition"),
        json_u64(u64::from(ablation.paths_executed)),
    );
    summary.insert(
        String::from("ablation_coalitions"),
        json_u64(ablation.coalitions_executed as u64),
    );
    summary.insert(
        String::from("evaluation_days"),
        json_u64(hindcast.daily.len() as u64),
    );
    summary.insert(
        String::from("completed_epochs"),
        json_u64(
            ew.pillar2_epoch_dilation_and_attack
                .completed_epoch_windows
                .len() as u64,
        ),
    );
    summary.insert(
        String::from("row9_legacy_equal_bin_rmse"),
        json_num_f64(
            scorecard
                .row9_binned_difficulty_curve
                .three_way_comparison
                .legacy_equal_bin_rmse,
        )?,
    );
    summary.insert(
        String::from("row9_v2_equal_bin_rmse"),
        json_num_f64(
            scorecard
                .row9_binned_difficulty_curve
                .three_way_comparison
                .v2_equal_bin_rmse,
        )?,
    );
    summary.insert(
        String::from("max_transient_attack_barrier_discount"),
        json_num_f64(
            ew.pillar2_epoch_dilation_and_attack
                .max_transient_attack_barrier_discount,
        )?,
    );
    summary.insert(
        String::from("max_transient_discount_date_utc"),
        json_str(
            ew.pillar2_epoch_dilation_and_attack
                .max_transient_discount_date_utc
                .clone(),
        ),
    );
    summary.insert(
        String::from("min_observed_hashprice_usd_per_ph_day"),
        json_num_f64(
            ew.pillar1_hashprice_compression
                .min_observed_equilibrium_hashprice_usd_per_ph_day,
        )?,
    );
    manifest.insert(
        String::from("headline_summary"),
        WireJsonValue::Object(summary),
    );

    let art_json: Vec<WireJsonValue> = artifacts
        .into_iter()
        .map(|a| {
            let mut am = BTreeMap::new();
            am.insert(String::from("file"), json_str(a.file));
            am.insert(String::from("bytes"), json_u64(a.bytes));
            am.insert(String::from("sha256"), json_str(a.sha256));
            WireJsonValue::Object(am)
        })
        .collect();
    manifest.insert(String::from("artifacts"), WireJsonValue::Array(art_json));

    let manifest_text = serialize_pretty_json(&WireJsonValue::Object(manifest))?;
    write_artifact_atomic(
        request.output_dir,
        "backtest-manifest.json",
        manifest_text.as_bytes(),
    )?;
    Ok(manifest_text)
}
