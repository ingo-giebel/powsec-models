// Contract source: concept/CONCEPT.md
//! Gate `M3.3` Slice `3a` integration suite for the matched-stream leave-one-out, pairwise, and
//! exact 5-player Shapley Engine 1-5 ablation runner (`powsec_core::ablation`,
//! `CONCEPT.md` §4.1 Regime 3, `PSM-REQ-002`, `PSM-REQ-008`).

use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicU64, Ordering};

use powsec_core::ablation::{
    AblationDesignMode, AblationEngineId, AblationError, AblationEstimand, AblationExecutionPolicy,
    ContinuousDaaProxyPolicy, EngineAblationMask, MatchedStreamAblationMode,
    Regime2AblationBoundaryPolicy, compute_exact_shapley_5, execute_matched_stream_ablation,
    execute_regime2_conditioned_ablation,
};
use powsec_core::dataset::DatasetVerificationPolicy;
use powsec_core::engine3::{Engine3RoutingState, evaluate_entity_concentration};
use powsec_core::hindcast::{
    EnsembleSummary, HindcastError, HindcastExecutionPolicy, Regime2ExperimentBoundary,
    execute_regime2_hindcast, load_verified_regime2_conditioning_schedule,
};
use powsec_core::legacy_matching::PriceBinGridPolicy;
use powsec_core::orchestrator::{
    ConservationTolerancePolicy, CoupledPathState, advance_coupled_step,
    simulate_single_path_detailed,
};
use powsec_core::runner::{MonteCarloExecutionPolicy, execute_monte_carlo};
use powsec_core::scenario::{ScenarioLoaderPolicy, VerifiedScenario, load_verified_scenario_file};
use powsec_core::sha256::sha256_hex;

static TEMP_DIR_COUNTER: AtomicU64 = AtomicU64::new(0);

const BASELINE_SCENARIO_PATH: &str = "configuration/baseline-bitcoin-2026.json";
const EX_ANTE_SCENARIO_PATH: &str = "configuration/ex-ante-bitcoin-20260217.json";
const EVAL_MANIFEST_PATH: &str = "data/empirical-m3-eval-20261206-r2-manifest.json";
const CUTOFF_UTC: &str = "2026-02-17T23:59:59Z";
const HINDCAST_END_DATE: &str = "2026-12-06";

type TestResult = Result<(), Box<dyn std::error::Error>>;

fn repo_root() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .join("..")
        .join("..")
        .join("..")
}

fn dataset_policy() -> DatasetVerificationPolicy {
    DatasetVerificationPolicy {
        max_json_depth: 32,
        signaling_share_abs_tol: 1.0e-6,
    }
}

fn loader_policy() -> ScenarioLoaderPolicy {
    ScenarioLoaderPolicy {
        schema_rel_path: String::from("configuration/scenario.schema.json"),
        dataset_policy: dataset_policy(),
    }
}

fn tol_policy() -> ConservationTolerancePolicy {
    ConservationTolerancePolicy {
        btc_abs_tol: 1.0e-9,
        btc_rel_tol: 1.0e-12,
        usd_abs_tol: 1.0e-4,
        usd_rel_tol: 1.0e-12,
    }
}

fn daa_proxy_policy() -> ContinuousDaaProxyPolicy {
    ContinuousDaaProxyPolicy {
        adjustment_rate_per_day: 0.25,
        min_difficulty_factor: 0.25,
    }
}

fn load_scenario(rel_path: &str) -> Result<VerifiedScenario, Box<dyn std::error::Error>> {
    Ok(load_verified_scenario_file(
        &repo_root(),
        rel_path,
        &loader_policy(),
    )?)
}

fn base_ablation_policy(
    design_mode: AblationDesignMode,
    rayon_threads: usize,
    override_paths: Option<u32>,
    override_max_steps: Option<u64>,
) -> AblationExecutionPolicy {
    AblationExecutionPolicy {
        design_mode,
        rayon_threads,
        override_paths,
        override_max_steps,
        policy_sha256: None,
        continuous_daa_policy: daa_proxy_policy(),
        conservation_policy: tol_policy(),
        max_total_step_evaluations: 10_000_000,
        max_workspace_bytes: 256 * 1024 * 1024,
    }
}

fn find_coalition(
    report: &powsec_core::ablation::MatchedStreamAblationReport,
    mask: EngineAblationMask,
) -> Result<&powsec_core::ablation::CoalitionAblationSummary, &'static str> {
    report
        .coalitions
        .iter()
        .find(|c| c.mask == mask)
        .ok_or("expected coalition mask present in report")
}

fn find_estimand(
    coalition: &powsec_core::ablation::CoalitionAblationSummary,
    estimand: AblationEstimand,
) -> Result<powsec_core::ablation::CoalitionEstimandSummary, &'static str> {
    coalition
        .estimands
        .iter()
        .copied()
        .find(|e| e.estimand == estimand)
        .ok_or("expected estimand present in coalition")
}

fn find_analysis(
    report: &powsec_core::ablation::MatchedStreamAblationReport,
    estimand: AblationEstimand,
) -> Result<&powsec_core::ablation::EstimandAblationAnalysis, &'static str> {
    report
        .analyses
        .iter()
        .find(|a| a.estimand == estimand)
        .ok_or("expected analysis present in report")
}

#[test]
fn forward_all_enabled_matches_monte_carlo_runner_bit_for_bit() -> TestResult {
    let verified = load_scenario(BASELINE_SCENARIO_PATH)?;
    let paths = 4_u32;
    let steps = 48_u64;

    let mc_policy = MonteCarloExecutionPolicy {
        rayon_threads: 1,
        override_paths: Some(paths),
        override_max_steps: Some(steps),
        conservation_policy: tol_policy(),
    };
    let mc_receipt = execute_monte_carlo(&verified, &mc_policy)?;

    let ab_policy = base_ablation_policy(
        AblationDesignMode::LeaveOneAndTwoOut17,
        1,
        Some(paths),
        Some(steps),
    );
    let report = execute_matched_stream_ablation(&verified, &ab_policy)?;
    report.verify_untampered()?;
    assert_eq!(report.mode, MatchedStreamAblationMode::ForwardUnconditional);
    assert_eq!(
        report.verified_stage0_matched_steps,
        u64::from(paths) * steps
    );
    assert_eq!(report.coalitions_executed, 17);

    let all = find_coalition(&report, EngineAblationMask::ALL_ENABLED)?;
    assert_eq!(
        find_estimand(all, AblationEstimand::HashrateSurvivalExceedance)?
            .point_mean
            .to_bits(),
        mc_receipt
            .aggregate
            .hashrate_survival_exceedance_rate
            .to_bits()
    );
    assert_eq!(
        find_estimand(all, AblationEstimand::MinActiveHashrateFraction)?
            .point_mean
            .to_bits(),
        mc_receipt
            .aggregate
            .mean_min_active_hashrate_fraction
            .to_bits()
    );
    // `runner.rs` uses naive `sum / path_count` whereas `ablation.rs` uses exact exponent-banded
    // Shewchuk expansion mean (`EnsembleSummary::from_samples`): verify <= 1 ULP vs runner.rs AND
    // 0-ULP bit-for-bit equality against exact Shewchuk reduction of `simulate_single_path_detailed`.
    let peak_epoch_bits = find_estimand(all, AblationEstimand::PeakEpochDurationSeconds)?
        .point_mean
        .to_bits();
    let runner_peak_bits = mc_receipt
        .aggregate
        .mean_peak_epoch_duration_seconds
        .to_bits();
    assert!(
        peak_epoch_bits.abs_diff(runner_peak_bits) <= 1,
        "peak epoch mean drifted more than 1 ULP ({peak_epoch_bits} vs {runner_peak_bits})"
    );
    let mut ref_peak_epochs = Vec::new();
    let mut ref_max_dds = Vec::new();
    let mut ref_term_logs = Vec::new();
    let mut ref_fees = Vec::new();
    for m in 0..u64::from(paths) {
        let (_, summary) =
            simulate_single_path_detailed(&verified.config, m, Some(steps), &tol_policy())?;
        ref_peak_epochs.push(summary.peak_epoch_duration_seconds);
        ref_max_dds.push(summary.max_log_price_drawdown);
        ref_term_logs.push(summary.terminal_log_btc_price);
        ref_fees.push(summary.total_fee_revenue_btc);
    }
    assert_eq!(
        peak_epoch_bits,
        EnsembleSummary::from_samples(&ref_peak_epochs, "ref_peak")?
            .point_mean
            .to_bits()
    );
    assert_eq!(
        find_estimand(all, AblationEstimand::MaxLogPriceDrawdown)?
            .point_mean
            .to_bits(),
        EnsembleSummary::from_samples(&ref_max_dds, "ref_dd")?
            .point_mean
            .to_bits()
    );
    assert_eq!(
        find_estimand(all, AblationEstimand::TerminalLogBtcPrice)?
            .point_mean
            .to_bits(),
        EnsembleSummary::from_samples(&ref_term_logs, "ref_term")?
            .point_mean
            .to_bits()
    );
    assert_eq!(
        find_estimand(all, AblationEstimand::TotalFeeRevenueBtc)?
            .point_mean
            .to_bits(),
        EnsembleSummary::from_samples(&ref_fees, "ref_fees")?
            .point_mean
            .to_bits()
    );
    assert_eq!(
        all.max_btc_conservation_residual.to_bits(),
        mc_receipt
            .aggregate
            .worst_btc_conservation_residual
            .to_bits()
    );
    assert_eq!(
        all.max_otc_conservation_residual.to_bits(),
        mc_receipt
            .aggregate
            .worst_otc_conservation_residual
            .to_bits()
    );
    assert_eq!(
        all.max_usd_conservation_residual.to_bits(),
        mc_receipt
            .aggregate
            .worst_usd_conservation_residual
            .to_bits()
    );
    Ok(())
}

#[test]
fn regime2_all_enabled_matches_hindcast_runner_bit_for_bit() -> TestResult {
    let root = repo_root();
    let verified = load_scenario(EX_ANTE_SCENARIO_PATH)?;
    let schedule = load_verified_regime2_conditioning_schedule(
        &root,
        EVAL_MANIFEST_PATH,
        &dataset_policy(),
        CUTOFF_UTC,
        HINDCAST_END_DATE,
    )?;

    // Part A: Single-path (M = 1) exact mark-for-mark parity against Regime2HindcastReport.
    let h_policy = HindcastExecutionPolicy {
        rayon_threads: 1,
        override_paths: Some(1),
        policy_sha256: None,
        max_calibration_cutoff_utc: String::from(CUTOFF_UTC),
        expected_experiment_boundary: None,
        max_substeps_per_day: 24,
        max_completed_epochs_per_path: 64,
        max_retained_path_day_records: 4_096,
        max_workspace_bytes: 256 * 1024 * 1024,
        conservation_policy: tol_policy(),
        ai_pivot_cohort_indices: vec![1],
        pure_play_cohort_indices: vec![0, 2, 3],
        corporate_sale_windows: Vec::new(),
        price_bin_grid_policy: PriceBinGridPolicy {
            lower_bound_usd: 25_000.0,
            bin_width_usd: 5_000.0,
            bin_count: 16,
        },
        exit_cascade_window_days: 30,
    };
    let hindcast = execute_regime2_hindcast(&verified, &schedule, &h_policy)?;

    let boundary = Regime2AblationBoundaryPolicy {
        max_calibration_cutoff_utc: String::from(CUTOFF_UTC),
        expected_experiment_boundary: None,
        max_substeps_per_day: 24,
    };
    let ab_policy = base_ablation_policy(AblationDesignMode::LeaveOneAndTwoOut17, 1, Some(1), None);
    let report = execute_regime2_conditioned_ablation(&verified, &schedule, &boundary, &ab_policy)?;
    report.verify_untampered()?;
    assert_eq!(report.mode, MatchedStreamAblationMode::Regime2Conditioned);
    assert_eq!(report.steps_per_path, hindcast.total_steps_per_path);
    assert_eq!(
        report.verified_stage0_matched_steps,
        hindcast.total_steps_per_path
    );

    let all = find_coalition(&report, EngineAblationMask::ALL_ENABLED)?;
    assert_eq!(
        all.max_btc_conservation_residual.to_bits(),
        hindcast.max_btc_conservation_residual.to_bits()
    );
    assert_eq!(
        all.max_otc_conservation_residual.to_bits(),
        hindcast.max_otc_conservation_residual.to_bits()
    );
    assert_eq!(
        all.max_usd_conservation_residual.to_bits(),
        hindcast.max_usd_conservation_residual.to_bits()
    );

    // Single path: libm::exp(terminal_log_btc_price) matches closing spot USD within <= 1 ULP.
    let last_day = hindcast.daily.last().ok_or("non-empty daily series")?;
    let term_log_mean = find_estimand(all, AblationEstimand::TerminalLogBtcPrice)?.point_mean;
    let ab_term_spot = libm::exp(term_log_mean);
    let h_term_spot = last_day.spot_btc_close_usd.point_mean;
    let spot_ulps = ab_term_spot.to_bits().abs_diff(h_term_spot.to_bits());
    assert!(
        spot_ulps <= 1,
        "terminal spot mismatch: ab={ab_term_spot} vs h={h_term_spot} ({spot_ulps} ULPs)"
    );

    // Verify min_active_hashrate_fraction matches the minimum daily active hashrate / initial H0.
    let h0 = verified
        .config
        .engine2_miners
        .initial_active_fleet_hashrate_ehs;
    let hindcast_min_active_frac = hindcast
        .daily
        .iter()
        .map(|d| d.active_hashrate_ehs.point_mean / h0)
        .fold(f64::INFINITY, f64::min);
    let ab_min_active_frac =
        find_estimand(all, AblationEstimand::MinActiveHashrateFraction)?.point_mean;
    assert!(
        ab_min_active_frac <= hindcast_min_active_frac + 1.0e-12,
        "ab_min_active_frac={ab_min_active_frac} vs daily_min={hindcast_min_active_frac}"
    );

    // Cumulative daily total fees match coalition cumulative total fee mean within summation bound.
    let hindcast_fee_sum: f64 = hindcast
        .daily
        .iter()
        .map(|d| d.total_fee_btc.point_mean)
        .sum();
    let ab_fee_mean = find_estimand(all, AblationEstimand::TotalFeeRevenueBtc)?.point_mean;
    assert!(
        (ab_fee_mean - hindcast_fee_sum).abs() <= 1.0e-11 * hindcast_fee_sum.max(1.0),
        "ab_fee_mean={ab_fee_mean} vs hindcast_fee_sum={hindcast_fee_sum}"
    );

    // Part B: Multi-path (M = 4) FullFactorial32 on a 6-day schedule spanning BOTH open and
    // closed US equity sessions (2026-02-18..=2026-02-23 includes a weekend).
    let mixed_temp = TempDirGuard::create_exclusive("powsec-m33-r2-mixed")?;
    std::fs::create_dir_all(mixed_temp.0.join("configuration"))?;
    std::os::unix::fs::symlink(root.join("data"), mixed_temp.0.join("data"))?;
    std::fs::copy(
        root.join("configuration/scenario.schema.json"),
        mixed_temp.0.join("configuration/scenario.schema.json"),
    )?;
    let ex_ante_json = std::fs::read_to_string(root.join(EX_ANTE_SCENARIO_PATH))?;
    let mixed_json = ex_ante_json.replace("\"horizon_days\": 292.0", "\"horizon_days\": 6.0");
    if mixed_json == ex_ante_json {
        return Err("expected horizon_days needle in ex-ante scenario".into());
    }
    std::fs::write(
        mixed_temp.0.join("configuration/ex-ante-mixed.json"),
        &mixed_json,
    )?;
    let mixed_verified = load_verified_scenario_file(
        &mixed_temp.0,
        "configuration/ex-ante-mixed.json",
        &loader_policy(),
    )?;

    let mixed_schedule = load_verified_regime2_conditioning_schedule(
        &root,
        EVAL_MANIFEST_PATH,
        &dataset_policy(),
        CUTOFF_UTC,
        "2026-02-23",
    )?;
    let mixed_prov = mixed_schedule.provenance();
    assert!(mixed_prov.open_equity_sessions > 0);
    assert!(mixed_prov.closed_equity_days > 0);

    let full_r2_policy =
        base_ablation_policy(AblationDesignMode::FullFactorial32, 2, Some(4), None);
    let full_r2_unpinned = execute_regime2_conditioned_ablation(
        &mixed_verified,
        &mixed_schedule,
        &boundary,
        &full_r2_policy,
    )?;
    full_r2_unpinned.verify_untampered()?;
    assert_eq!(full_r2_unpinned.coalitions_executed, 32);
    assert_eq!(
        full_r2_unpinned.verified_stage0_matched_steps,
        4 * mixed_prov.schedule_days as u64 * 24
    );

    // Compare unpinned vs matching pinned Regime2ExperimentBoundary (identical numerical results,
    // distinct boundary-policy evidence and report seal).
    let valid_pins = Regime2ExperimentBoundary {
        expected_calibration_manifest_sha256: mixed_verified
            .dataset_manifest
            .manifest_sha256
            .clone(),
        expected_evaluation_manifest_sha256: mixed_schedule.evaluation_manifest_sha256().to_owned(),
        expected_origin_cutoff_utc: mixed_schedule.origin_cutoff_utc().to_owned(),
        expected_start_date_utc: mixed_schedule.start_date_utc().to_owned(),
        expected_end_date_utc: mixed_schedule.end_date_utc().to_owned(),
    };
    let pinned_boundary = Regime2AblationBoundaryPolicy {
        max_calibration_cutoff_utc: String::from(CUTOFF_UTC),
        expected_experiment_boundary: Some(valid_pins.clone()),
        max_substeps_per_day: 24,
    };
    let full_r2_pinned = execute_regime2_conditioned_ablation(
        &mixed_verified,
        &mixed_schedule,
        &pinned_boundary,
        &full_r2_policy,
    )?;
    full_r2_pinned.verify_untampered()?;
    assert_eq!(full_r2_unpinned.coalitions, full_r2_pinned.coalitions);
    assert_eq!(full_r2_unpinned.analyses, full_r2_pinned.analyses);
    assert_ne!(
        full_r2_unpinned.regime2_boundary_policy,
        full_r2_pinned.regime2_boundary_policy
    );
    assert_ne!(
        full_r2_unpinned.effective_boundary_policy_sha256,
        full_r2_pinned.effective_boundary_policy_sha256
    );
    assert_ne!(full_r2_unpinned.seal_sha256(), full_r2_pinned.seal_sha256());
    assert_ne!(
        full_r2_unpinned.canonical_report_digest(),
        full_r2_pinned.canonical_report_digest()
    );

    // Changing any of the five boundary pins must fail closed.
    let bad_mismatch_pins = [
        Regime2ExperimentBoundary {
            expected_calibration_manifest_sha256: "0".repeat(64),
            ..valid_pins.clone()
        },
        Regime2ExperimentBoundary {
            expected_evaluation_manifest_sha256: "1".repeat(64),
            ..valid_pins.clone()
        },
        Regime2ExperimentBoundary {
            expected_origin_cutoff_utc: String::from("2026-02-16T23:59:59Z"),
            expected_start_date_utc: String::from("2026-02-17"),
            ..valid_pins.clone()
        },
        Regime2ExperimentBoundary {
            expected_end_date_utc: String::from("2026-02-22"),
            ..valid_pins.clone()
        },
    ];
    for bp in bad_mismatch_pins {
        let bad_boundary = Regime2AblationBoundaryPolicy {
            max_calibration_cutoff_utc: String::from(CUTOFF_UTC),
            expected_experiment_boundary: Some(bp),
            max_substeps_per_day: 24,
        };
        assert!(matches!(
            execute_regime2_conditioned_ablation(
                &mixed_verified,
                &mixed_schedule,
                &bad_boundary,
                &full_r2_policy
            ),
            Err(AblationError::HindcastPreflight(
                HindcastError::ExperimentBoundaryMismatch { .. }
            ))
        ));
    }
    let bad_start_pin = Regime2ExperimentBoundary {
        expected_start_date_utc: String::from("2026-02-19"),
        ..valid_pins
    };
    let bad_start_boundary = Regime2AblationBoundaryPolicy {
        max_calibration_cutoff_utc: String::from(CUTOFF_UTC),
        expected_experiment_boundary: Some(bad_start_pin),
        max_substeps_per_day: 24,
    };
    assert!(matches!(
        execute_regime2_conditioned_ablation(
            &mixed_verified,
            &mixed_schedule,
            &bad_start_boundary,
            &full_r2_policy
        ),
        Err(AblationError::HindcastPreflight(
            HindcastError::InvalidExecutionPolicy { .. }
        ))
    ));
    Ok(())
}

#[test]
fn full_factorial_32_exercises_all_5_channels_interactions_and_thread_invariance() -> TestResult {
    let verified = load_scenario(EX_ANTE_SCENARIO_PATH)?;
    let paths = 4_u32;
    let steps = 120_u64;

    let policy_t1 = base_ablation_policy(
        AblationDesignMode::FullFactorial32,
        1,
        Some(paths),
        Some(steps),
    );
    let policy_t2 = base_ablation_policy(
        AblationDesignMode::FullFactorial32,
        2,
        Some(paths),
        Some(steps),
    );
    let policy_17 = base_ablation_policy(
        AblationDesignMode::LeaveOneAndTwoOut17,
        1,
        Some(paths),
        Some(steps),
    );

    let r1 = execute_matched_stream_ablation(&verified, &policy_t1)?;
    let r2 = execute_matched_stream_ablation(&verified, &policy_t2)?;
    let r17 = execute_matched_stream_ablation(&verified, &policy_17)?;

    r1.verify_untampered()?;
    r2.verify_untampered()?;
    r17.verify_untampered()?;

    // 1. Thread-count bit-identity on canonical_report_digest() and seal_sha256().
    assert_eq!(r1.canonical_report_digest(), r2.canonical_report_digest());
    assert_eq!(r1.seal_sha256(), r2.seal_sha256());
    assert_eq!(r1.rayon_threads_configured, 1);
    assert_eq!(r2.rayon_threads_configured, 2);

    // 2. All 32 coalitions executed, verified Stage 0 steps exact, conservation residuals finite.
    assert_eq!(r1.coalitions_executed, 32);
    assert_eq!(r1.verified_stage0_matched_steps, u64::from(paths) * steps);
    assert!(r1.max_btc_conservation_residual <= 1.0e-6);
    assert!(r1.max_otc_conservation_residual <= 1.0e-6);
    assert!(r1.max_usd_conservation_residual <= 1.0e-1);

    // 3. Exact Shapley efficiency across every estimand.
    for analysis in &r1.analyses {
        let eff_res = analysis
            .shapley_efficiency_residual
            .ok_or("FullFactorial32 must emit shapley_efficiency_residual")?;
        assert!(
            eff_res <= 1.0e-10 * analysis.total_coupling_effect_mean.abs().max(1.0),
            "estimand {:?} efficiency residual {eff_res}",
            analysis.estimand
        );
        assert_eq!(analysis.leave_one_out.len(), 5);
        assert_eq!(analysis.pairwise_leave_two_out.len(), 10);
        assert_eq!(analysis.add_one_in.as_ref().map(Vec::len), Some(5));
        assert_eq!(analysis.shapley_effects.as_ref().map(Vec::len), Some(5));
        assert_eq!(
            analysis.shapley_interactions.as_ref().map(Vec::len),
            Some(10)
        );
    }

    // 4. LeaveOneAndTwoOut17 exact bit-identical agreement on shared 17 masks, LOO, and L2O.
    assert_eq!(r17.coalitions_executed, 17);
    for c17 in &r17.coalitions {
        let c32 = find_coalition(&r1, c17.mask)?;
        assert_eq!(c17.estimands, c32.estimands);
        assert_eq!(
            c17.max_btc_conservation_residual.to_bits(),
            c32.max_btc_conservation_residual.to_bits()
        );
    }
    for (a17, a32) in r17.analyses.iter().zip(&r1.analyses) {
        assert_eq!(a17.estimand, a32.estimand);
        assert_eq!(a17.leave_one_out, a32.leave_one_out);
        assert_eq!(a17.pairwise_leave_two_out, a32.pairwise_leave_two_out);
        assert_eq!(
            a17.non_additivity_gap_loo.to_bits(),
            a32.non_additivity_gap_loo.to_bits()
        );
        assert!(a17.add_one_in.is_none());
        assert!(a17.non_additivity_gap_add_one.is_none());
        assert!(a17.shapley_effects.is_none());
        assert!(a17.shapley_efficiency_residual.is_none());
        assert!(a17.shapley_interactions.is_none());
    }

    // 5. Verify direct physical channel contrasts & independent recomputation on ex-ante scenario.
    let fee_analysis = find_analysis(&r1, AblationEstimand::TotalFeeRevenueBtc)?;
    let e4_loo = fee_analysis
        .leave_one_out
        .iter()
        .find(|l| l.engine == AblationEngineId::Engine4ElasticFeeEviction)
        .ok_or("E4 LOO present")?;
    assert!(
        e4_loo.marginal_contribution_mean.abs() > 0.0,
        "Engine 4 elasticity/eviction must shift TotalFeeRevenueBtc"
    );
    // Bounded switched-off fee counterfactual (D-02 Option A): across all 32 coalitions, mean
    // daily fee revenue must stay strictly below the historical daily fee record (1,257.7 BTC/day).
    let days_r1 = (steps as f64) * verified.config.simulation.time_step_hours / 24.0;
    for coalition in &r1.coalitions {
        let total_fee_btc =
            find_estimand(coalition, AblationEstimand::TotalFeeRevenueBtc)?.point_mean;
        let mean_daily_fee_btc = total_fee_btc / days_r1;
        assert!(
            (0.0..1_257.7).contains(&mean_daily_fee_btc),
            "coalition {} mean daily fee revenue {mean_daily_fee_btc} BTC/day exceeded 1,257.7 BTC/day",
            coalition.canonical_slug
        );
    }
    // Independently verify signed LOO, pairwise L2O, top-coalition interaction, and Shapley
    // efficiency from coalition summary means.
    let v_all = find_estimand(
        find_coalition(&r1, EngineAblationMask::ALL_ENABLED)?,
        AblationEstimand::TotalFeeRevenueBtc,
    )?
    .point_mean;
    let v_zero = find_estimand(
        find_coalition(&r1, EngineAblationMask::ALL_DISABLED)?,
        AblationEstimand::TotalFeeRevenueBtc,
    )?
    .point_mean;
    let v_no_e4 = find_estimand(
        find_coalition(&r1, e4_loo.ablated_mask)?,
        AblationEstimand::TotalFeeRevenueBtc,
    )?
    .point_mean;
    assert!(
        ((v_all - v_no_e4) - e4_loo.marginal_contribution_mean).abs()
            <= 1.0e-12 * v_all.abs().max(1.0)
    );
    let e3_e4_pair = fee_analysis
        .pairwise_leave_two_out
        .iter()
        .find(|p| {
            p.engine_a == AblationEngineId::Engine3CohortPoolRoutingAndFiltering
                && p.engine_b == AblationEngineId::Engine4ElasticFeeEviction
        })
        .ok_or("E3/E4 L2O pair present")?;
    let v_no_e3 = find_estimand(
        find_coalition(
            &r1,
            EngineAblationMask::ALL_ENABLED
                .without(AblationEngineId::Engine3CohortPoolRoutingAndFiltering),
        )?,
        AblationEstimand::TotalFeeRevenueBtc,
    )?
    .point_mean;
    let v_no_e3_e4 = find_estimand(
        find_coalition(&r1, e3_e4_pair.ablated_mask)?,
        AblationEstimand::TotalFeeRevenueBtc,
    )?
    .point_mean;
    let indep_top_inter = (v_all - v_no_e3) - (v_no_e4 - v_no_e3_e4);
    assert!(
        (indep_top_inter - e3_e4_pair.top_coalition_interaction_mean).abs()
            <= 1.0e-12 * v_all.abs().max(1.0)
    );
    assert!(
        ((v_all - v_no_e3_e4) - e3_e4_pair.joint_removal_effect_mean).abs()
            <= 1.0e-12 * v_all.abs().max(1.0)
    );
    let indep_phi_sum: f64 = fee_analysis
        .shapley_effects
        .as_ref()
        .ok_or("shapley effects present")?
        .iter()
        .map(|s| s.shapley_mean)
        .sum();
    let indep_eff = (indep_phi_sum - (v_all - v_zero)).abs();
    assert!(indep_eff <= 1.0e-10 * (v_all - v_zero).abs().max(1.0));
    assert!(
        (indep_eff - fee_analysis.shapley_efficiency_residual.ok_or("eff res")?).abs()
            <= 1.0e-10 * (v_all - v_zero).abs().max(1.0)
    );

    // Verify marginal coalition SE on ALL_ENABLED TerminalLogBtcPrice matches single-path runs.
    let mut ref_term_logs = Vec::new();
    for m in 0..u64::from(paths) {
        let (_, s) =
            simulate_single_path_detailed(&verified.config, m, Some(steps), &tol_policy())?;
        ref_term_logs.push(s.terminal_log_btc_price);
    }
    let ref_mean: f64 = ref_term_logs.iter().sum::<f64>() / f64::from(paths);
    let ref_var: f64 = ref_term_logs
        .iter()
        .map(|x| (x - ref_mean) * (x - ref_mean))
        .sum::<f64>()
        / (f64::from(paths) * f64::from(paths - 1));
    let ref_se = libm::sqrt(ref_var);
    let rep_se = find_estimand(
        find_coalition(&r1, EngineAblationMask::ALL_ENABLED)?,
        AblationEstimand::TerminalLogBtcPrice,
    )?
    .standard_error
    .ok_or("terminal log SE present")?;
    assert!(
        (ref_se - rep_se).abs() <= 1.0e-13 * ref_se.max(1.0),
        "ref_se={ref_se} vs rep_se={rep_se}"
    );

    let e3_mask_off = EngineAblationMask::ALL_ENABLED
        .without(AblationEngineId::Engine3CohortPoolRoutingAndFiltering);
    let e3_off_coalition = find_coalition(&r1, e3_mask_off)?;
    let e3_off_hhi = find_estimand(e3_off_coalition, AblationEstimand::PeakEntityHhiLb)?;
    // When Engine 3 is disabled, PeakEntityHhiLb is constant at step-zero HHI across all paths.
    assert_eq!(e3_off_hhi.standard_error, Some(0.0));

    // Independently verify paired contrast SE for ALL_ENABLED minus E3-off PeakEntityHhiLb
    // against standalone coupled steps minus the constant step-zero E3-off HHI.
    let mut ref_hhi_diffs = Vec::new();
    for m in 0..u64::from(paths) {
        let mut st = CoupledPathState::from_scenario(&verified.config)?;
        let init_cohorts = st.engine2_settlement.active_hashrates_vec();
        let init_shares = st
            .engine3_routing
            .pool_shares
            .as_deref()
            .ok_or("initial pool shares")?;
        let mut peak_hhi = evaluate_entity_concentration(
            &verified.config.engine2_miners,
            &verified.config.engine3_pool_governance,
            &init_cohorts,
            init_shares,
        )?
        .hhi_entity_lb;
        for step_idx in 0..steps {
            let _ = advance_coupled_step(&verified.config, &mut st, m, step_idx, &tol_policy())?;
            if st.engine3_routing.active_fleet_hashrate_ehs > 0.0
                && let Some(shares) = st.engine3_routing.pool_shares.as_deref()
            {
                let cohorts = st.engine2_settlement.active_hashrates_vec();
                let hhi = evaluate_entity_concentration(
                    &verified.config.engine2_miners,
                    &verified.config.engine3_pool_governance,
                    &cohorts,
                    shares,
                )?
                .hhi_entity_lb;
                peak_hhi = peak_hhi.max(hhi);
            }
        }
        ref_hhi_diffs.push(peak_hhi - e3_off_hhi.point_mean);
    }
    let ref_d_mean = ref_hhi_diffs.iter().sum::<f64>() / f64::from(paths);
    let ref_d_var = ref_hhi_diffs
        .iter()
        .map(|d| (d - ref_d_mean) * (d - ref_d_mean))
        .sum::<f64>()
        / (f64::from(paths) * f64::from(paths - 1));
    let ref_d_se = libm::sqrt(ref_d_var);
    let hhi_analysis = r1
        .analyses
        .iter()
        .find(|a| a.estimand == AblationEstimand::PeakEntityHhiLb)
        .ok_or("PeakEntityHhiLb analysis missing")?;
    let hhi_loo_e3 = hhi_analysis
        .leave_one_out
        .iter()
        .find(|e| e.engine == AblationEngineId::Engine3CohortPoolRoutingAndFiltering)
        .ok_or("E3 LOO missing")?;
    let rep_d_se = hhi_loo_e3
        .marginal_contribution_se
        .ok_or("E3 paired contrast SE missing")?;
    assert!(
        (ref_d_mean - hhi_loo_e3.marginal_contribution_mean).abs()
            <= 1.0e-13 * ref_d_mean.abs().max(1.0),
        "ref_d_mean={ref_d_mean} vs rep_d_mean={}",
        hhi_loo_e3.marginal_contribution_mean
    );
    assert!(
        (ref_d_se - rep_d_se).abs() <= 1.0e-13 * ref_d_se.max(1.0),
        "ref_d_se={ref_d_se} vs rep_d_se={rep_d_se}"
    );

    // Also verify analytic public entry point compute_exact_shapley_5 directly.
    let mut additive = [0.0_f64; 32];
    for (m, slot) in additive.iter_mut().enumerate() {
        *slot = f64::from(m.count_ones());
    }
    let (phi, inter) = compute_exact_shapley_5(&additive)?;
    assert_eq!(phi, [1.0; 5]);
    assert!(inter.iter().flatten().all(|&x| x == 0.0));
    Ok(())
}

#[test]
fn negative_tamper_budget_and_policy_guards_fail_closed() -> TestResult {
    let root = repo_root();
    let verified = load_scenario(EX_ANTE_SCENARIO_PATH)?;
    let schedule = load_verified_regime2_conditioning_schedule(
        &root,
        EVAL_MANIFEST_PATH,
        &dataset_policy(),
        CUTOFF_UTC,
        HINDCAST_END_DATE,
    )?;

    let mut policy =
        base_ablation_policy(AblationDesignMode::LeaveOneAndTwoOut17, 0, Some(1), None);
    policy.max_total_step_evaluations = 17;
    assert!(
        matches!(execute_matched_stream_ablation(&verified, &policy),
        Err(AblationError::TotalStepBudgetExceeded {requested_step_evaluations, ..}) if requested_step_evaluations == 17 * verified.config.simulation.total_steps)
    );
    let mut boundary = Regime2AblationBoundaryPolicy {
        max_calibration_cutoff_utc: CUTOFF_UTC.into(),
        expected_experiment_boundary: None,
        max_substeps_per_day: 0,
    };
    assert!(
        matches!(execute_regime2_conditioned_ablation(&verified, &schedule, &boundary, &policy),
        Err(AblationError::InvalidExecutionPolicy { detail }) if detail.contains("max_substeps"))
    );
    boundary.max_substeps_per_day = 1;
    assert!(matches!(
        execute_regime2_conditioned_ablation(&verified, &schedule, &boundary, &policy),
        Err(AblationError::HindcastPreflight(_))
    ));
    boundary.max_substeps_per_day = 24;
    assert!(matches!(
        execute_regime2_conditioned_ablation(&verified, &schedule, &boundary, &policy),
        Err(AblationError::TotalStepBudgetExceeded { .. })
    ));
    policy.override_max_steps = Some(1);
    policy.policy_sha256 = Some("ab".repeat(32));
    let one = execute_matched_stream_ablation(&verified, &policy)?;
    assert_eq!(one.verified_stage0_matched_steps, 1);
    assert_eq!(
        one.effective_policy_sha256,
        policy.effective_policy_sha256()
    );
    assert_eq!(one.canonical_report_digest(), one.seal_sha256());
    assert!(matches!(
        execute_matched_stream_ablation(
            &verified,
            &AblationExecutionPolicy {
                override_paths: Some(0),
                ..policy.clone()
            }
        ),
        Err(AblationError::ZeroPathsRequested)
    ));
    let mut bad_tol = policy.clone();
    bad_tol.conservation_policy.usd_rel_tol = -1.0;
    for invalid in [
        bad_tol,
        AblationExecutionPolicy {
            policy_sha256: Some("A".repeat(64)),
            ..policy.clone()
        },
        AblationExecutionPolicy {
            policy_sha256: Some("0".repeat(63)),
            ..policy.clone()
        },
        AblationExecutionPolicy {
            max_workspace_bytes: 0,
            ..policy.clone()
        },
        AblationExecutionPolicy {
            max_total_step_evaluations: 0,
            ..policy
        },
    ] {
        assert!(matches!(
            execute_matched_stream_ablation(&verified, &invalid),
            Err(AblationError::InvalidExecutionPolicy { .. })
        ));
    }

    // 1. Report tamper detection (top-level and nested leaf mutations).
    let ok_policy =
        base_ablation_policy(AblationDesignMode::LeaveOneAndTwoOut17, 1, Some(1), Some(4));
    let mut report = execute_matched_stream_ablation(&verified, &ok_policy)?;
    report.verify_untampered()?;
    let original_seal = report.seal_sha256().to_owned();
    assert_eq!(original_seal.len(), 64);

    report.verified_stage0_matched_steps += 1;
    assert!(matches!(
        report.verify_untampered(),
        Err(AblationError::TamperedReport { .. })
    ));
    report.verified_stage0_matched_steps -= 1;
    report.verify_untampered()?;

    // Nested leaf mutation in coalition estimand summary.
    report.coalitions[0].estimands[0].point_mean += 1.0e-9;
    assert!(matches!(
        report.verify_untampered(),
        Err(AblationError::TamperedReport { .. })
    ));
    report.coalitions[0].estimands[0].point_mean -= 1.0e-9;
    report.verify_untampered()?;

    // Nested leaf mutation in analysis LOO summary.
    report.analyses[0].leave_one_out[0].marginal_contribution_mean += 1.0e-9;
    assert!(matches!(
        report.verify_untampered(),
        Err(AblationError::TamperedReport { .. })
    ));
    report.analyses[0].leave_one_out[0].marginal_contribution_mean -= 1.0e-9;
    report.verify_untampered()?;

    // 2. Tampered VerifiedScenario rejected.
    let mut tampered = verified.clone();
    tampered.config.simulation.monte_carlo_paths = tampered
        .config
        .simulation
        .monte_carlo_paths
        .saturating_add(1);
    assert!(matches!(
        execute_matched_stream_ablation(&tampered, &ok_policy),
        Err(AblationError::TamperedVerifiedScenario { .. })
    ));

    // 3. override_max_steps rejected in Regime 2 mode.
    let boundary = Regime2AblationBoundaryPolicy {
        max_calibration_cutoff_utc: String::from(CUTOFF_UTC),
        expected_experiment_boundary: None,
        max_substeps_per_day: 24,
    };
    let bad_r2_policy =
        base_ablation_policy(AblationDesignMode::LeaveOneAndTwoOut17, 1, Some(1), Some(4));
    assert!(matches!(
        execute_regime2_conditioned_ablation(&verified, &schedule, &boundary, &bad_r2_policy),
        Err(AblationError::InvalidExecutionPolicy { .. })
    ));

    // 4. override_max_steps == Some(0) rejected in forward mode.
    let zero_steps =
        base_ablation_policy(AblationDesignMode::LeaveOneAndTwoOut17, 1, Some(1), Some(0));
    assert!(matches!(
        execute_matched_stream_ablation(&verified, &zero_steps),
        Err(AblationError::InvalidExecutionPolicy { .. })
    ));

    // 5. Invalid ContinuousDaaProxyPolicy rejected.
    let mut bad_daa = ok_policy.clone();
    bad_daa.continuous_daa_policy.min_difficulty_factor = 0.0;
    assert!(matches!(
        execute_matched_stream_ablation(&verified, &bad_daa),
        Err(AblationError::InvalidExecutionPolicy { .. })
    ));

    // 6. Total step budget exceeded rejected before dispatch.
    let mut tiny_budget = ok_policy.clone();
    tiny_budget.max_total_step_evaluations = 10;
    assert!(matches!(
        execute_matched_stream_ablation(&verified, &tiny_budget),
        Err(AblationError::TotalStepBudgetExceeded { .. })
    ));

    // 7. Workspace byte budget exceeded rejected before allocation.
    let mut tiny_mem = ok_policy.clone();
    tiny_mem.max_workspace_bytes = 64;
    assert!(matches!(
        execute_matched_stream_ablation(&verified, &tiny_mem),
        Err(AblationError::WorkMemoryBudgetExceeded { .. })
    ));

    Ok(())
}

struct TempDirGuard(PathBuf);

impl TempDirGuard {
    fn create_exclusive(prefix: &str) -> std::io::Result<Self> {
        Self::create_exclusive_in(&std::env::temp_dir(), prefix, &TEMP_DIR_COUNTER)
    }

    fn create_exclusive_in(
        parent: &Path,
        prefix: &str,
        counter: &AtomicU64,
    ) -> std::io::Result<Self> {
        let pid = std::process::id();
        for _ in 0..128 {
            let seq = counter.fetch_add(1, Ordering::Relaxed);
            let candidate = parent.join(format!("{prefix}-{pid}-{seq}"));
            match std::fs::create_dir(&candidate) {
                Ok(()) => return Ok(Self(candidate)),
                Err(err) if err.kind() == std::io::ErrorKind::AlreadyExists => continue,
                Err(err) => return Err(err),
            }
        }
        Err(std::io::ErrorKind::AlreadyExists.into())
    }
}

impl Drop for TempDirGuard {
    fn drop(&mut self) {
        let _ = std::fs::remove_dir_all(&self.0);
    }
}

#[test]
fn temp_dir_guard_skips_colliding_directory_without_deleting_sentinel() -> TestResult {
    let parent = TempDirGuard::create_exclusive("powsec_collision_parent")?;
    let counter = AtomicU64::new(0);
    let pid = std::process::id();
    let colliding = parent.0.join(format!("slot-{pid}-0"));
    std::fs::create_dir(&colliding)?;
    let sentinel = colliding.join("sentinel.txt");
    std::fs::write(&sentinel, b"do-not-delete")?;

    let guard = TempDirGuard::create_exclusive_in(&parent.0, "slot", &counter)?;
    assert_eq!(guard.0, parent.0.join(format!("slot-{pid}-1")));
    assert_ne!(guard.0, colliding);
    assert!(sentinel.exists());
    assert_eq!(std::fs::read(&sentinel)?, b"do-not-delete");
    drop(guard);
    assert!(sentinel.exists());
    assert_eq!(std::fs::read(&sentinel)?, b"do-not-delete");
    Ok(())
}

#[test]
fn all_5_channels_show_directional_sensitivity_and_nonzero_interaction_on_stressed_json()
-> TestResult {
    let root = repo_root();
    let temp = TempDirGuard::create_exclusive("powsec-m33-stressed")?;
    std::fs::create_dir_all(temp.0.join("configuration"))?;
    std::fs::create_dir_all(temp.0.join("data"))?;

    // Copy frozen schema + synthetic manifest (sources: []) so VerifiedScenario stays untampered.
    std::fs::copy(
        root.join("configuration/scenario.schema.json"),
        temp.0.join("configuration/scenario.schema.json"),
    )?;
    let synth_manifest_bytes = std::fs::read(root.join("data/synthetic-baseline-manifest.json"))?;
    let synth_manifest_sha = sha256_hex(&synth_manifest_bytes);
    std::fs::write(
        temp.0.join("data/synthetic-baseline-manifest.json"),
        &synth_manifest_bytes,
    )?;

    // Start from the real ex-ante scenario JSON and apply deterministic stress adjustments so
    // every single one of Engines 1-5 visibly fires within a fast 48-step window.
    let mut json = std::fs::read_to_string(root.join(EX_ANTE_SCENARIO_PATH))?;
    let replacements: &[(&str, String)] = &[
        (
            "\"dataset_manifest_path\": \"data/empirical-v1-cutoff-20260217-manifest.json\"",
            String::from("\"dataset_manifest_path\": \"data/synthetic-baseline-manifest.json\""),
        ),
        (
            "\"dataset_manifest_sha256\": \"f0207d84680acd1e7dfba7b410aada4b792554f49fc482cee9db564afe4f469a\"",
            format!("\"dataset_manifest_sha256\": \"{synth_manifest_sha}\""),
        ),
        // Strong negative BTC & AI drift + high vol + frequent negative jumps.
        (
            "\"btc_drift_annual\": 0.0",
            String::from("\"btc_drift_annual\": -4.0"),
        ),
        (
            "\"ai_equity_drift_annual\": 0.04",
            String::from("\"ai_equity_drift_annual\": -5.0"),
        ),
        (
            "\"jump_intensity_per_year\": 3.5",
            String::from("\"jump_intensity_per_year\": 20.0"),
        ),
        // Engine 1: short 24-block epoch so discrete retarget executes inside 48 hourly steps.
        (
            "\"epoch_blocks\": 2016",
            String::from("\"epoch_blocks\": 24"),
        ),
        (
            "\"initial_intra_epoch_blocks\": 1732",
            String::from("\"initial_intra_epoch_blocks\": 0"),
        ),
        (
            "\"initial_epoch_elapsed_seconds\": 900813.0",
            String::from("\"initial_epoch_elapsed_seconds\": 0.0"),
        ),
        // Engine 2: force AI counterparty distress haircut and tight cash covenant on tier2-ai-pivot.
        (
            "\"ai_counterparty_factor_threshold\": 0.72",
            String::from("\"ai_counterparty_factor_threshold\": 0.99"),
        ),
        (
            "\"ai_counterparty_haircut\": 0.3",
            String::from("\"ai_counterparty_haircut\": 0.95"),
        ),
        (
            "\"ai_hpc_revenue_usd_per_day\": 1950000.0",
            String::from("\"ai_hpc_revenue_usd_per_day\": 30000000.0"),
        ),
        (
            "\"fixed_opex_usd_per_day\": 2218847.83",
            String::from("\"fixed_opex_usd_per_day\": 25000000.0"),
        ),
        (
            "\"initial_cash_usd\": 260000000.0",
            String::from("\"initial_cash_usd\": 500000.0"),
        ),
        (
            "\"min_cash_covenant_usd\": 90000000.0",
            String::from("\"min_cash_covenant_usd\": 1000000.0"),
        ),
        (
            "\"initial_btc_treasury\": 8191.0",
            String::from("\"initial_btc_treasury\": 0.0"),
        ),
        (
            "\"max_revolver_debt_usd\": 120000000.0",
            String::from("\"max_revolver_debt_usd\": 15000000.0"),
        ),
        // Engine 3: enable pre-activation filtering & high signaling utility on a large pool so
        // dynamic routing and E3->E4 filtering/purge feedback visibly move fees and HHI.
        (
            "\"signaling_window_blocks\": 2016",
            String::from("\"signaling_window_blocks\": 16"),
        ),
        (
            "\"initial_signaled_blocks_in_window\": 0",
            String::from("\"initial_signaled_blocks_in_window\": 8"),
        ),
        (
            "\"inscription_fee_loss_fraction\": 0.084108",
            String::from("\"inscription_fee_loss_fraction\": 0.75"),
        ),
        (
            "\"ideological_utility_btc_per_block\": 0.05",
            String::from("\"ideological_utility_btc_per_block\": 5.0"),
        ),
        // Engine 4: tight mempool limit and high base arrival rate so elasticity & eviction fire.
        (
            "\"mempool_eviction_limit_wu\": 1200000000",
            String::from("\"mempool_eviction_limit_wu\": 8000000"),
        ),
        (
            "\"base_inscription_arrival_tx_per_sec\": 1.1",
            String::from("\"base_inscription_arrival_tx_per_sec\": 3.0"),
        ),
        (
            "\"initial_inscription_backlog_wu\": 120000.0",
            String::from("\"initial_inscription_backlog_wu\": 6000000.0"),
        ),
        // Engine 5: strong depth evaporation & immediate corporate forced-sale trigger.
        (
            "\"volatility_depth_decay_alpha\": 0.75",
            String::from("\"volatility_depth_decay_alpha\": 3.0"),
        ),
        (
            "\"velocity_depth_decay_beta\": 2.0",
            String::from("\"velocity_depth_decay_beta\": 4.0"),
        ),
        (
            "\"depth_floor_fraction\": 0.12",
            String::from("\"depth_floor_fraction\": 0.05"),
        ),
        (
            "\"covenant_mnav_threshold\": 0.7",
            String::from("\"covenant_mnav_threshold\": 5.0"),
        ),
        (
            "\"liquidation_ltv_threshold\": 0.65",
            String::from("\"liquidation_ltv_threshold\": 0.05"),
        ),
        (
            "\"forced_sale_rate_per_day\": 0.04",
            String::from("\"forced_sale_rate_per_day\": 0.25"),
        ),
    ];
    for (needle, replacement) in replacements {
        let updated = json.replace(needle, replacement);
        if updated == json {
            return Err(format!("expected JSON needle not found: {needle}").into());
        }
        json = updated;
    }
    // Remove sobol_dimensions so the test focuses purely on the stressed ablation fixture without
    // re-running unrelated Sobol range constraints on the stressed overrides.
    if let Some(start) = json.find("\"sobol_dimensions\":")
        && let Some(rel_end) = json[start..].find("],")
    {
        let end = start + rel_end + 1;
        json.replace_range(
            start..end,
            "\"sobol_dimensions\": [{\"dimension_id\": \"btc-vol\", \"target_pointer\": \"/exogenous_factors/btc_vol_annual\", \"transform_kind\": \"log_uniform_interval\", \"lower_bound\": 0.3, \"upper_bound\": 0.9}]",
        );
    }

    std::fs::write(temp.0.join("configuration/stressed-ablation.json"), &json)?;
    let verified = load_verified_scenario_file(
        &temp.0,
        "configuration/stressed-ablation.json",
        &loader_policy(),
    )?;

    let policy = base_ablation_policy(AblationDesignMode::FullFactorial32, 2, Some(4), Some(48));
    let report = execute_matched_stream_ablation(&verified, &policy)?;
    report.verify_untampered()?;
    assert_eq!(report.coalitions_executed, 32);
    assert_eq!(report.verified_stage0_matched_steps, 4 * 48);

    // Every coalition passes all 11 BTC/OTC/USD conservation identities.
    for c in &report.coalitions {
        assert!(c.max_btc_conservation_residual.is_finite());
        assert!(c.max_otc_conservation_residual.is_finite());
        assert!(c.max_usd_conservation_residual.is_finite());
    }

    // Check individual LOO signal on each engine's physical estimand.
    let loo_mean = |est: AblationEstimand, eng: AblationEngineId| -> Result<f64, &'static str> {
        Ok(find_analysis(&report, est)?
            .leave_one_out
            .iter()
            .find(|l| l.engine == eng)
            .ok_or("LOO present")?
            .marginal_contribution_mean)
    };

    // Engine 1: discrete DAA vs continuous proxy shifts PeakEpochDurationSeconds.
    let e1_epoch_shift = loo_mean(
        AblationEstimand::PeakEpochDurationSeconds,
        AblationEngineId::Engine1DiscreteDaa,
    )?;
    assert!(
        e1_epoch_shift.abs() > 0.0,
        "expected Engine 1 discrete DAA to shift PeakEpochDurationSeconds, got {e1_epoch_shift}"
    );

    // Engine 2: AI beta & counterparty haircut reduces miner survival (negative shift on MinActiveHashrateFraction
    // or positive shift on PermanentlyInsolventCohortFraction).
    let e2_insolv_shift = loo_mean(
        AblationEstimand::PermanentlyInsolventCohortFraction,
        AblationEngineId::Engine2AiEquityAndCounterpartyBeta,
    )?;
    let e2_hr_shift = loo_mean(
        AblationEstimand::MinActiveHashrateFraction,
        AblationEngineId::Engine2AiEquityAndCounterpartyBeta,
    )?;
    assert!(
        e2_hr_shift < 0.0 || e2_insolv_shift > 0.0,
        "expected Engine 2 AI distress to degrade miner survival (insolv={e2_insolv_shift}, hr={e2_hr_shift})"
    );

    // Engine 3: static step-0 shares hold PeakEntityHhiLb constant (SE == 0.0) & shift fees.
    let e3_off = find_coalition(
        &report,
        EngineAblationMask::ALL_ENABLED
            .without(AblationEngineId::Engine3CohortPoolRoutingAndFiltering),
    )?;
    assert_eq!(
        find_estimand(e3_off, AblationEstimand::PeakEntityHhiLb)?.standard_error,
        Some(0.0)
    );
    let e3_fee_shift = loo_mean(
        AblationEstimand::TotalFeeRevenueBtc,
        AblationEngineId::Engine3CohortPoolRoutingAndFiltering,
    )?;
    assert!(
        e3_fee_shift.abs() > 0.0,
        "expected Engine 3 filtering/purge feedback to shift TotalFeeRevenueBtc, got {e3_fee_shift}"
    );

    // Engine 4: fee-elastic arrivals & eviction shift TotalFeeRevenueBtc.
    let e4_fee_shift = loo_mean(
        AblationEstimand::TotalFeeRevenueBtc,
        AblationEngineId::Engine4ElasticFeeEviction,
    )?;
    assert!(
        e4_fee_shift.abs() > 0.0,
        "expected Engine 4 elasticity/eviction to shift TotalFeeRevenueBtc, got {e4_fee_shift}"
    );

    // Engine 5: depth evaporation & corporate gate amplifies MaxLogPriceDrawdown.
    let e5_dd_shift = loo_mean(
        AblationEstimand::MaxLogPriceDrawdown,
        AblationEngineId::Engine5DepthEvaporationAndCorporateGate,
    )?;
    assert!(
        e5_dd_shift > 0.0,
        "expected Engine 5 depth evaporation & corporate gate to amplify MaxLogPriceDrawdown, got {e5_dd_shift}"
    );

    // Non-zero cross-engine interaction well above floating-point rounding noise.
    let fee_analysis = find_analysis(&report, AblationEstimand::TotalFeeRevenueBtc)?;
    let max_fee_inter = fee_analysis
        .pairwise_leave_two_out
        .iter()
        .map(|p| p.top_coalition_interaction_mean.abs())
        .fold(0.0_f64, f64::max);
    let fee_scale = fee_analysis.all_enabled_mean.abs().max(1.0);
    let dd_analysis = find_analysis(&report, AblationEstimand::MaxLogPriceDrawdown)?;
    let max_dd_inter = dd_analysis
        .pairwise_leave_two_out
        .iter()
        .map(|p| p.top_coalition_interaction_mean.abs())
        .fold(0.0_f64, f64::max);
    let dd_scale = dd_analysis.all_enabled_mean.abs().max(1.0);
    assert!(
        max_fee_inter > 1.0e-9 * fee_scale || max_dd_inter > 1.0e-9 * dd_scale,
        "expected significant pairwise interaction (max_fee_inter={max_fee_inter}, max_dd_inter={max_dd_inter})"
    );
    Ok(())
}

#[test]
fn static_engine3_concentration_preserves_step_zero_hhi_and_nakamoto_exactly() -> TestResult {
    // Reproduce the 3-cohort [6.0, 2.0, 4.0] full-SV2 pool counterexample where naive
    // H_t * (h_i0 / H_0) rescaling at H_t = 7.0 pushes entity A above 0.50 and drops NC_51
    // from 2 to 1.
    let root = repo_root();
    let temp = TempDirGuard::create_exclusive("powsec-m33-e3-static")?;
    std::fs::create_dir_all(temp.0.join("configuration"))?;
    std::fs::create_dir_all(temp.0.join("data"))?;
    std::fs::copy(
        root.join("configuration/scenario.schema.json"),
        temp.0.join("configuration/scenario.schema.json"),
    )?;
    let synth_bytes = std::fs::read(root.join("data/synthetic-baseline-manifest.json"))?;
    std::fs::write(
        temp.0.join("data/synthetic-baseline-manifest.json"),
        &synth_bytes,
    )?;

    let mut json = std::fs::read_to_string(root.join(BASELINE_SCENARIO_PATH))?;
    let cohort_json = |id: &str, h: f64, entity: &str, tariff: f64| {
        format!(
            r#"      {{
        "cohort_id": "{id}",
        "template_entity_id": "{entity}",
        "is_dispersed_fleet_bucket": false,
        "installed_hashrate_ehs": {h:.1},
        "initial_active_fraction": 1.0,
        "efficiency_j_per_th": 20.0,
        "curtailment_payoff_mode": "avoided_tariff_only",
        "power_tariff_usd_per_mwh": {tariff:.1},
        "curtailment_credit_usd_per_mwh": 0.0,
        "restart_hysteresis_usd_per_mwh": 3.0,
        "operating_btc_liquidation_fraction": 1.0,
        "fixed_opex_usd_per_day": 1000.0,
        "debt_service_usd_per_day": 0.0,
        "min_cash_covenant_usd": 1000.0,
        "initial_cash_usd": 100000000.0,
        "initial_btc_treasury": 0.0,
        "initial_revolver_debt_usd": 0.0,
        "max_revolver_debt_usd": 0.0,
        "ai_hpc_revenue_usd_per_day": 0.0,
        "ai_counterparty_factor_threshold": 0.7,
        "ai_counterparty_haircut": 0.0,
        "equity_beta_btc": 1.0,
        "equity_beta_ai": 0.0,
        "refinancing_max_equity_drawdown": 0.5,
        "pool_routing_weights": {{
          "pool-sv2": 1.0
        }}
      }}"#
        )
    };
    let cohorts_block = format!(
        "\"cohorts\": [\n{},\n{},\n{}\n    ]",
        cohort_json("cohort-a", 6.0, "entity-a", 30.0),
        cohort_json("cohort-b", 2.0, "entity-b", 30.0),
        cohort_json("cohort-c", 4.0, "entity-c", 300.0),
    );
    let pools_block = r#""pools": [
      {
        "pool_id": "pool-sv2",
        "nominal_share": 1.0,
        "beneficial_entity_id": "pool-operator",
        "is_residual_bucket": false,
        "stratum_v2_job_negotiation_share": 1.0,
        "pre_activation_filters_inscriptions": true,
        "ideological_utility_btc_per_block": 0.0
      }
    ]"#;
    let c_start = json.find("\"cohorts\": [").ok_or("cohorts array start")?;
    let c_end = json[c_start..]
        .find("\n    ]\n  },")
        .map(|off| c_start + off + "\n    ]".len())
        .ok_or("cohorts array end")?;
    json.replace_range(c_start..c_end, &cohorts_block);

    let p_start = json.find("\"pools\": [").ok_or("pools array start")?;
    let p_end = json[p_start..]
        .find("\n    ]\n  },")
        .map(|off| p_start + off + "\n    ]".len())
        .ok_or("pools array end")?;
    json.replace_range(p_start..p_end, pools_block);

    let target_d = 12.0_f64 * 1.0e18 * 600.0 / libm::scalbn(1.0, 32);
    let target_eq = powsec_core::engine1::derive_equilibrium_hashrate_ehs(target_d, 600.0)?;
    for (needle, repl) in [
        (
            "\"initial_difficulty\": 136900000000000.0",
            format!("\"initial_difficulty\": {target_d:.6}"),
        ),
        (
            "\"initial_equilibrium_hashrate_ehs\": 979.968371370667",
            format!("\"initial_equilibrium_hashrate_ehs\": {target_eq:.12}"),
        ),
        (
            "\"inscription_fee_loss_fraction\": 0.28",
            String::from("\"inscription_fee_loss_fraction\": 0.75"),
        ),
    ] {
        let updated = json.replace(needle, &repl);
        if updated == json {
            return Err(format!("expected JSON needle not found: {needle}").into());
        }
        json = updated;
    }
    std::fs::write(temp.0.join("configuration/e3-static.json"), &json)?;

    let verified =
        load_verified_scenario_file(&temp.0, "configuration/e3-static.json", &loader_policy())?;
    let init_cohorts = [6.0_f64, 2.0, 4.0];
    let routing0 = Engine3RoutingState::compute_from_active_hashrates(
        &verified.config.engine2_miners,
        &verified.config.engine3_pool_governance,
        &init_cohorts,
        false,
    )?;
    let shares0 = routing0.pool_shares.as_deref().ok_or("pool shares")?;
    let conc0 = evaluate_entity_concentration(
        &verified.config.engine2_miners,
        &verified.config.engine3_pool_governance,
        &init_cohorts,
        shares0,
    )?;
    assert_eq!(conc0.nakamoto_coefficient_51, Some(2));

    // Demonstrate that naive rescaling at H_t = 7.0 breaks NC_51 (drops from 2 to 1).
    let naive_scaled: Vec<f64> = init_cohorts.iter().map(|&h| 7.0 * (h / 12.0)).collect();
    let conc_naive = evaluate_entity_concentration(
        &verified.config.engine2_miners,
        &verified.config.engine3_pool_governance,
        &naive_scaled,
        shares0,
    )?;
    assert_eq!(conc_naive.nakamoto_coefficient_51, Some(1));
    assert_ne!(
        conc_naive.hhi_entity_lb.to_bits(),
        conc0.hhi_entity_lb.to_bits()
    );

    // Run ablation with Engine 3 disabled across changing positive totals and confirm bitwise HHI parity.
    let policy = base_ablation_policy(
        AblationDesignMode::LeaveOneAndTwoOut17,
        1,
        Some(2),
        Some(12),
    );
    let report = execute_matched_stream_ablation(&verified, &policy)?;
    report.verify_untampered()?;
    let e3_off = find_coalition(
        &report,
        EngineAblationMask::ALL_ENABLED
            .without(AblationEngineId::Engine3CohortPoolRoutingAndFiltering),
    )?;
    let hhi_est = find_estimand(e3_off, AblationEstimand::PeakEntityHhiLb)?;
    assert_eq!(hhi_est.point_mean.to_bits(), conc0.hhi_entity_lb.to_bits());
    assert_eq!(hhi_est.standard_error, Some(0.0));

    // Verify H_t = 0.0 yields None routing shares.
    let halted_routing = Engine3RoutingState::compute_from_active_hashrates(
        &verified.config.engine2_miners,
        &verified.config.engine3_pool_governance,
        &[0.0, 0.0, 0.0],
        false,
    )?;
    assert!(halted_routing.pool_shares.is_none());

    // Verify zero pre-activation filtering and zero activation purge occur from step 0 when
    // Engine 3 is disabled on a non-SV2 (theta = 0.0) filtering pool:
    // (1) pre_activation_filters_inscriptions = true with E3-only vs none reduces serviced
    //     inscription weight at the fixed opening clearing fee (under D-02 Option A);
    // (2) soft_fork_active = true at step 0 (initial_signaled_blocks_in_window = 2016) produces
    //     bitwise-identical E3-off results to initial_signaled_blocks_in_window = 0 (no purge).
    let non_sv2_json = json.replace(
        "\"stratum_v2_job_negotiation_share\": 1.0",
        "\"stratum_v2_job_negotiation_share\": 0.0",
    );
    std::fs::write(temp.0.join("configuration/e3-filter.json"), &non_sv2_json)?;
    let filter_verified =
        load_verified_scenario_file(&temp.0, "configuration/e3-filter.json", &loader_policy())?;
    let filter_policy =
        base_ablation_policy(AblationDesignMode::FullFactorial32, 1, Some(2), Some(12));
    let filter_report = execute_matched_stream_ablation(&filter_verified, &filter_policy)?;
    filter_report.verify_untampered()?;
    let f_e3_only = find_coalition(
        &filter_report,
        EngineAblationMask::ALL_DISABLED
            .with(AblationEngineId::Engine3CohortPoolRoutingAndFiltering),
    )?;
    let f_none = find_coalition(&filter_report, EngineAblationMask::ALL_DISABLED)?;
    let fee_e3_only = find_estimand(f_e3_only, AblationEstimand::TotalFeeRevenueBtc)?.point_mean;
    let fee_none = find_estimand(f_none, AblationEstimand::TotalFeeRevenueBtc)?.point_mean;
    assert!(
        fee_e3_only < fee_none,
        "expected E3 pre-activation filtering at fixed ablated feerate to reduce serviced fee revenue vs unfiltered E3-off (fee_none={fee_none}, fee_e3_only={fee_e3_only})"
    );

    let active_sf_json = non_sv2_json.replace(
        "\"initial_signaled_blocks_in_window\": 0",
        "\"initial_signaled_blocks_in_window\": 2016",
    );
    std::fs::write(
        temp.0.join("configuration/e3-active-sf.json"),
        &active_sf_json,
    )?;
    let active_sf_verified =
        load_verified_scenario_file(&temp.0, "configuration/e3-active-sf.json", &loader_policy())?;
    let active_sf_report = execute_matched_stream_ablation(&active_sf_verified, &filter_policy)?;
    active_sf_report.verify_untampered()?;
    let sf_none = find_coalition(&active_sf_report, EngineAblationMask::ALL_DISABLED)?;
    let sf_e3_only = find_coalition(
        &active_sf_report,
        EngineAblationMask::ALL_DISABLED
            .with(AblationEngineId::Engine3CohortPoolRoutingAndFiltering),
    )?;
    // With E3 disabled, soft_fork_active=true at step 0 performs ZERO purge (bitwise identical to non-active).
    assert_eq!(
        find_estimand(sf_none, AblationEstimand::TotalFeeRevenueBtc)?
            .point_mean
            .to_bits(),
        fee_none.to_bits()
    );
    // With E3 enabled, soft_fork_active=true at step 0 triggers the one-time purge and changes fees.
    assert_ne!(
        find_estimand(sf_e3_only, AblationEstimand::TotalFeeRevenueBtc)?
            .point_mean
            .to_bits(),
        fee_none.to_bits()
    );
    Ok(())
}
