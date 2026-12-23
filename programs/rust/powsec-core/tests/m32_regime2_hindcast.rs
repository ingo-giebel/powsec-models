// Contract source: concept/CONCEPT.md
//! Gate `M3.2` Slice `2b-part1` integration suite for the deterministic parallel Regime 2
//! conditioned coupled hindcast runner (`powsec_core::hindcast`) and multi-substep conditioned
//! Stage 0/orchestrator hooks (`CONCEPT.md` §§4.1–4.2; `PSM-REQ-002`, `PSM-REQ-008`).

use std::path::PathBuf;

use powsec_core::cadence::CadenceError;
use powsec_core::dataset::{
    DatasetVerificationPolicy, load_verified_treasury_sale_windows, verify_dataset_manifest_file,
};
use powsec_core::dataset_series::load_verified_btc_spot_and_ai_index_daily;
use powsec_core::hindcast::{
    DailyAiConditioningSlot, EnsembleSummary, HindcastError, HindcastExecutionPolicy,
    HindcastSaleWindowSpec, Regime2ExperimentBoundary, SyntheticHindcastProvenance,
    VerifiedConditioningSchedule, build_daily_ai_conditioning_schedule, execute_regime2_hindcast,
    execute_synthetic_conditioned_hindcast, load_verified_regime2_conditioning_schedule,
};
use powsec_core::legacy_matching::PriceBinGridPolicy;
use powsec_core::orchestrator::{
    ConservationTolerancePolicy, CoupledPathState, advance_coupled_closed_equity_step,
    advance_coupled_conditioned_step, advance_coupled_precomputed_stage0_step,
    advance_coupled_precomputed_stage0_step_with_window_open,
};
use powsec_core::rng::{RngStageId, SimulationError, StageId, StepStageRng};
use powsec_core::scenario::{
    ExogenousFactorsConfig, ScenarioError, ScenarioLoaderPolicy, VerifiedScenario,
    load_verified_scenario_file, log_poisson_upper_tail,
};
use powsec_core::stage0::{
    ConditionedWindowSamplingPolicy, Stage0State, advance_stage0_step,
    sample_conditioned_window_substeps,
};

const EX_ANTE_SCENARIO_PATH: &str = "configuration/ex-ante-bitcoin-20260217.json";
const EVAL_MANIFEST_PATH: &str = "data/empirical-m3-eval-20261206-r2-manifest.json";
const CUTOFF_UTC: &str = "2026-02-17T23:59:59Z";
const HINDCAST_START_DATE: &str = "2026-02-18";
const HINDCAST_END_DATE: &str = "2026-12-06";
const SAMPLE_POLICY_SHA256: &str =
    "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef";
const DEFAULT_MAX_WORKSPACE_BYTES: usize = 64 * 1024 * 1024;
const EVAL_SNAPSHOT_FILES: [&str; 6] = [
    "data/btc-consensus-epochs-2023-2026.json",
    "data/btc-spot-and-ai-index-daily-2023-2026-r2.json",
    "data/public-miners-filings-2023-2026.json",
    "data/mining-pools-and-bip110-2023-2026.json",
    "data/etf-and-cme-flows-2024-2026.json",
    "data/corporate-treasuries-mnav-2023-2026.json",
];
const EX_ANTE_TABLE2_PATH: &str = "data/btc-spot-and-ai-index-daily-2023-20260217.json";
const EVAL_TABLE2_PATH: &str = "data/btc-spot-and-ai-index-daily-2023-2026-r2.json";

type TestResult = Result<(), Box<dyn std::error::Error>>;

struct TempDirGuard(PathBuf);

impl Drop for TempDirGuard {
    fn drop(&mut self) {
        let _ = std::fs::remove_dir_all(&self.0);
    }
}

fn is_lower_sha256_hex(s: &str) -> bool {
    s.len() == 64
        && s.bytes()
            .all(|b| b.is_ascii_digit() || (b'a'..=b'f').contains(&b))
}

fn encode_lower_hex(bytes: &[u8]) -> String {
    const HEX: &[u8; 16] = b"0123456789abcdef";
    let mut out = String::with_capacity(bytes.len() * 2);
    for &b in bytes {
        out.push(HEX[(b >> 4) as usize] as char);
        out.push(HEX[(b & 0x0f) as usize] as char);
    }
    out
}

fn assert_summary_bit_eq(lhs: &EnsembleSummary, rhs: &EnsembleSummary, ctx: &str) {
    assert_eq!(lhs.sample_count, rhs.sample_count, "{ctx}: sample_count");
    assert_eq!(
        lhs.point_mean.to_bits(),
        rhs.point_mean.to_bits(),
        "{ctx}: point_mean bits ({} vs {})",
        lhs.point_mean,
        rhs.point_mean
    );
    for q in 0..3 {
        assert_eq!(
            lhs.quantiles[q].to_bits(),
            rhs.quantiles[q].to_bits(),
            "{ctx}: quantile[{q}] bits ({} vs {})",
            lhs.quantiles[q],
            rhs.quantiles[q]
        );
    }
}

fn assert_opt_summary_bit_eq(
    lhs: &Option<EnsembleSummary>,
    rhs: &Option<EnsembleSummary>,
    ctx: &str,
) {
    assert_eq!(
        lhs.is_some(),
        rhs.is_some(),
        "{ctx}: Option<EnsembleSummary> presence mismatch"
    );
    if let (Some(a), Some(b)) = (lhs, rhs) {
        assert_summary_bit_eq(a, b, ctx);
    }
}

fn assert_curve_bit_eq(
    lhs: &powsec_core::legacy_matching::BinnedConditionalCurve,
    rhs: &powsec_core::legacy_matching::BinnedConditionalCurve,
    ctx: &str,
) {
    assert_eq!(lhs.in_grid_count, rhs.in_grid_count, "{ctx}: in_grid_count");
    assert_eq!(
        lhs.below_grid_count, rhs.below_grid_count,
        "{ctx}: below_grid_count"
    );
    assert_eq!(
        lhs.above_grid_count, rhs.above_grid_count,
        "{ctx}: above_grid_count"
    );
    assert_eq!(lhs.bins.len(), rhs.bins.len(), "{ctx}: bins.len()");
    for (idx, (a, b)) in lhs.bins.iter().zip(rhs.bins.iter()).enumerate() {
        assert_eq!(a.bin_index, b.bin_index, "{ctx}: bin[{idx}].bin_index");
        assert_eq!(
            a.lower_usd.to_bits(),
            b.lower_usd.to_bits(),
            "{ctx}: bin[{idx}].lower_usd bits"
        );
        assert_eq!(
            a.upper_usd.to_bits(),
            b.upper_usd.to_bits(),
            "{ctx}: bin[{idx}].upper_usd bits"
        );
        assert_eq!(
            a.upper_inclusive, b.upper_inclusive,
            "{ctx}: bin[{idx}].upper_inclusive"
        );
        assert_eq!(
            a.sample_count, b.sample_count,
            "{ctx}: bin[{idx}].sample_count"
        );
        assert_eq!(
            a.conditional_mean.map(f64::to_bits),
            b.conditional_mean.map(f64::to_bits),
            "{ctx}: bin[{idx}].conditional_mean bits"
        );
    }
}

fn assert_report_all_f64_leaves_bit_eq(
    lhs: &powsec_core::hindcast::Regime2HindcastReport,
    rhs: &powsec_core::hindcast::Regime2HindcastReport,
    label: &str,
) {
    assert_eq!(
        lhs.time_step_hours.to_bits(),
        rhs.time_step_hours.to_bits(),
        "{label} time_step_hours bits"
    );
    assert_eq!(
        lhs.max_btc_conservation_residual.to_bits(),
        rhs.max_btc_conservation_residual.to_bits(),
        "{label} max_btc_conservation_residual bits"
    );
    assert_eq!(
        lhs.max_otc_conservation_residual.to_bits(),
        rhs.max_otc_conservation_residual.to_bits(),
        "{label} max_otc_conservation_residual bits"
    );
    assert_eq!(
        lhs.max_usd_conservation_residual.to_bits(),
        rhs.max_usd_conservation_residual.to_bits(),
        "{label} max_usd_conservation_residual bits"
    );

    for (d, (a, b)) in lhs.daily.iter().zip(rhs.daily.iter()).enumerate() {
        assert_summary_bit_eq(
            &a.spot_btc_close_usd,
            &b.spot_btc_close_usd,
            &format!("{label} day[{d}].spot_btc_close_usd"),
        );
        assert_summary_bit_eq(
            &a.active_hashrate_ehs,
            &b.active_hashrate_ehs,
            &format!("{label} day[{d}].active_hashrate_ehs"),
        );
        assert_summary_bit_eq(
            &a.difficulty_close,
            &b.difficulty_close,
            &format!("{label} day[{d}].difficulty_close"),
        );
        assert_summary_bit_eq(
            &a.blocks_mined,
            &b.blocks_mined,
            &format!("{label} day[{d}].blocks_mined"),
        );
        assert_summary_bit_eq(
            &a.total_fee_btc,
            &b.total_fee_btc,
            &format!("{label} day[{d}].total_fee_btc"),
        );
        assert_summary_bit_eq(
            &a.inscription_fee_btc,
            &b.inscription_fee_btc,
            &format!("{label} day[{d}].inscription_fee_btc"),
        );
        assert_opt_summary_bit_eq(
            &a.inscription_fee_share,
            &b.inscription_fee_share,
            &format!("{label} day[{d}].inscription_fee_share"),
        );
        assert_summary_bit_eq(
            &a.clearing_fee_sat_per_vb,
            &b.clearing_fee_sat_per_vb,
            &format!("{label} day[{d}].clearing_fee_sat_per_vb"),
        );
        assert_summary_bit_eq(
            &a.ai_equity_factor,
            &b.ai_equity_factor,
            &format!("{label} day[{d}].ai_equity_factor"),
        );
        assert_opt_summary_bit_eq(
            &a.open_session_equity_spread_log_return,
            &b.open_session_equity_spread_log_return,
            &format!("{label} day[{d}].open_session_equity_spread_log_return"),
        );
        assert_summary_bit_eq(
            &a.etf_redemption_btc,
            &b.etf_redemption_btc,
            &format!("{label} day[{d}].etf_redemption_btc"),
        );
        assert_summary_bit_eq(
            &a.etf_aum_btc,
            &b.etf_aum_btc,
            &format!("{label} day[{d}].etf_aum_btc"),
        );
        assert_summary_bit_eq(
            &a.futures_basis_annual_pct,
            &b.futures_basis_annual_pct,
            &format!("{label} day[{d}].futures_basis_annual_pct"),
        );
        assert_summary_bit_eq(
            &a.basis_unwind_btc,
            &b.basis_unwind_btc,
            &format!("{label} day[{d}].basis_unwind_btc"),
        );
        for (ci, (ca, cb)) in a.cohorts.iter().zip(b.cohorts.iter()).enumerate() {
            assert_summary_bit_eq(
                &ca.active_hashrate_ehs,
                &cb.active_hashrate_ehs,
                &format!("{label} day[{d}].cohorts[{ci}].active_hashrate_ehs"),
            );
            assert_summary_bit_eq(
                &ca.equity_index,
                &cb.equity_index,
                &format!("{label} day[{d}].cohorts[{ci}].equity_index"),
            );
            assert_eq!(
                ca.permanently_insolvent_fraction.to_bits(),
                cb.permanently_insolvent_fraction.to_bits(),
                "{label} day[{d}].cohorts[{ci}].permanently_insolvent_fraction bits"
            );
        }
        for (ti, (ta, tb)) in a
            .corporate_treasuries
            .iter()
            .zip(b.corporate_treasuries.iter())
            .enumerate()
        {
            assert_summary_bit_eq(
                &ta.btc_sold,
                &tb.btc_sold,
                &format!("{label} day[{d}].treasuries[{ti}].btc_sold"),
            );
            assert_summary_bit_eq(
                &ta.gross_mnav,
                &tb.gross_mnav,
                &format!("{label} day[{d}].treasuries[{ti}].gross_mnav"),
            );
            assert_summary_bit_eq(
                &ta.net_ltv,
                &tb.net_ltv,
                &format!("{label} day[{d}].treasuries[{ti}].net_ltv"),
            );
            assert_summary_bit_eq(
                &ta.secured_ltv,
                &tb.secured_ltv,
                &format!("{label} day[{d}].treasuries[{ti}].secured_ltv"),
            );
            assert_eq!(
                ta.wiped_out_fraction.to_bits(),
                tb.wiped_out_fraction.to_bits(),
                "{label} day[{d}].treasuries[{ti}].wiped_out_fraction bits"
            );
        }
        let (ga, gb) = (&a.governance, &b.governance);
        assert_opt_summary_bit_eq(
            &ga.nakamoto_coefficient_51,
            &gb.nakamoto_coefficient_51,
            &format!("{label} day[{d}].governance.nakamoto_coefficient_51"),
        );
        assert_eq!(
            ga.no_entity_majority_fraction.to_bits(),
            gb.no_entity_majority_fraction.to_bits(),
            "{label} day[{d}].governance.no_entity_majority_fraction bits"
        );
        assert_opt_summary_bit_eq(
            &ga.hhi_entity_lb,
            &gb.hhi_entity_lb,
            &format!("{label} day[{d}].governance.hhi_entity_lb"),
        );
        assert_opt_summary_bit_eq(
            &ga.hhi_entity_ub_disjoint,
            &gb.hhi_entity_ub_disjoint,
            &format!("{label} day[{d}].governance.hhi_entity_ub_disjoint"),
        );
        assert_opt_summary_bit_eq(
            &ga.hhi_entity_ub,
            &gb.hhi_entity_ub,
            &format!("{label} day[{d}].governance.hhi_entity_ub"),
        );
        assert_opt_summary_bit_eq(
            &ga.max_named_entity_share,
            &gb.max_named_entity_share,
            &format!("{label} day[{d}].governance.max_named_entity_share"),
        );
        assert_summary_bit_eq(
            &ga.window_signaling_share,
            &gb.window_signaling_share,
            &format!("{label} day[{d}].governance.window_signaling_share"),
        );
        assert_eq!(
            ga.soft_fork_active_fraction.to_bits(),
            gb.soft_fork_active_fraction.to_bits(),
            "{label} day[{d}].governance.soft_fork_active_fraction bits"
        );
    }

    for (idx, (a, b)) in lhs
        .completed_epochs
        .iter()
        .zip(rhs.completed_epochs.iter())
        .enumerate()
    {
        assert_eq!(
            a.completion_fraction.to_bits(),
            b.completion_fraction.to_bits(),
            "{label} epoch[{idx}].completion_fraction bits"
        );
        assert_summary_bit_eq(
            &a.realized_epoch_seconds,
            &b.realized_epoch_seconds,
            &format!("{label} epoch[{idx}].realized_epoch_seconds"),
        );
        assert_summary_bit_eq(
            &a.new_difficulty,
            &b.new_difficulty,
            &format!("{label} epoch[{idx}].new_difficulty"),
        );
    }
    for (idx, (a, b)) in lhs
        .corporate_sale_windows
        .iter()
        .zip(rhs.corporate_sale_windows.iter())
        .enumerate()
    {
        assert_summary_bit_eq(
            &a.btc_sold,
            &b.btc_sold,
            &format!("{label} window[{idx}].btc_sold"),
        );
    }
    assert_curve_bit_eq(
        &lhs.binned_difficulty_ratio,
        &rhs.binned_difficulty_ratio,
        &format!("{label} binned_difficulty_ratio"),
    );
    for (ci, (a, b)) in lhs
        .binned_cohort_capitulation
        .iter()
        .zip(rhs.binned_cohort_capitulation.iter())
        .enumerate()
    {
        assert_curve_bit_eq(
            &a.permanent_insolvency_curve,
            &b.permanent_insolvency_curve,
            &format!("{label} cohort_cap[{ci}].permanent_insolvency_curve"),
        );
        assert_curve_bit_eq(
            &a.inactive_hashrate_fraction_curve,
            &b.inactive_hashrate_fraction_curve,
            &format!("{label} cohort_cap[{ci}].inactive_hashrate_fraction_curve"),
        );
    }
    for (idx, (a, b)) in lhs
        .exit_cascade_months
        .iter()
        .zip(rhs.exit_cascade_months.iter())
        .enumerate()
    {
        assert_summary_bit_eq(
            &a.etf_redemption_btc,
            &b.etf_redemption_btc,
            &format!("{label} exit_month[{idx}].etf_redemption_btc"),
        );
        assert_summary_bit_eq(
            &a.basis_unwind_btc,
            &b.basis_unwind_btc,
            &format!("{label} exit_month[{idx}].basis_unwind_btc"),
        );
        assert_summary_bit_eq(
            &a.combined_exit_btc,
            &b.combined_exit_btc,
            &format!("{label} exit_month[{idx}].combined_exit_btc"),
        );
    }
}

fn canonical_experiment_boundary(
    _verified: &VerifiedScenario,
    _schedule: &VerifiedConditioningSchedule,
) -> Regime2ExperimentBoundary {
    Regime2ExperimentBoundary {
        expected_calibration_manifest_sha256: String::from(
            "f0207d84680acd1e7dfba7b410aada4b792554f49fc482cee9db564afe4f469a",
        ),
        expected_evaluation_manifest_sha256: String::from(
            "2c26438361dcbc65cfe612e66957e8b02bc302a74ecd5fdbc289117cee0212c7",
        ),
        expected_origin_cutoff_utc: String::from(CUTOFF_UTC),
        expected_start_date_utc: String::from(HINDCAST_START_DATE),
        expected_end_date_utc: String::from(HINDCAST_END_DATE),
    }
}

fn sampling_policy(
    max_substeps_in_window: u32,
    max_step_rng_words: u32,
) -> ConditionedWindowSamplingPolicy {
    ConditionedWindowSamplingPolicy {
        max_substeps_in_window,
        max_step_rng_words,
    }
}

fn repo_root() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../..")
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

fn conservation_policy() -> ConservationTolerancePolicy {
    ConservationTolerancePolicy {
        btc_abs_tol: 1.0e-9,
        btc_rel_tol: 1.0e-12,
        usd_abs_tol: 1.0e-4,
        usd_rel_tol: 1.0e-12,
    }
}

fn load_ex_ante_scenario() -> Result<VerifiedScenario, Box<dyn std::error::Error>> {
    Ok(load_verified_scenario_file(
        &repo_root(),
        EX_ANTE_SCENARIO_PATH,
        &loader_policy(),
    )?)
}

fn load_live_verified_schedule_and_windows()
-> Result<(VerifiedConditioningSchedule, Vec<HindcastSaleWindowSpec>), Box<dyn std::error::Error>> {
    let root = repo_root();
    let dp = dataset_policy();
    let schedule = load_verified_regime2_conditioning_schedule(
        &root,
        EVAL_MANIFEST_PATH,
        &dp,
        CUTOFF_UTC,
        HINDCAST_END_DATE,
    )?;

    let filings = load_verified_treasury_sale_windows(&root, EVAL_MANIFEST_PATH, &dp)?;
    let mut windows = Vec::new();
    for disclosure in filings {
        let key = disclosure.observation.key;
        if key.start_date_utc.as_str() >= HINDCAST_START_DATE
            && key.end_date_utc.as_str() <= HINDCAST_END_DATE
        {
            windows.push(HindcastSaleWindowSpec {
                entity_id: String::from("mstr-strategy"),
                start_date_utc: key.start_date_utc,
                end_date_utc: key.end_date_utc,
            });
        }
    }
    Ok((schedule, windows))
}

fn default_test_policy(
    rayon_threads: usize,
    override_paths: Option<u32>,
    windows: Vec<HindcastSaleWindowSpec>,
) -> HindcastExecutionPolicy {
    HindcastExecutionPolicy {
        rayon_threads,
        override_paths,
        policy_sha256: Some(String::from(SAMPLE_POLICY_SHA256)),
        max_calibration_cutoff_utc: String::from(CUTOFF_UTC),
        expected_experiment_boundary: None,
        max_substeps_per_day: 24,
        max_completed_epochs_per_path: 128,
        max_retained_path_day_records: 100_000,
        max_workspace_bytes: DEFAULT_MAX_WORKSPACE_BYTES,
        conservation_policy: conservation_policy(),
        ai_pivot_cohort_indices: vec![1],
        pure_play_cohort_indices: vec![0, 2, 3],
        corporate_sale_windows: windows,
        price_bin_grid_policy: PriceBinGridPolicy {
            lower_bound_usd: 25_000.0,
            bin_width_usd: 5_000.0,
            bin_count: 16,
        },
        exit_cascade_window_days: 30,
    }
}

#[test]
fn live_ex_ante_regime2_hindcast_is_thread_count_bit_identical_and_carries_provenance() -> TestResult
{
    let verified = load_ex_ante_scenario()?;
    let (schedule, windows) = load_live_verified_schedule_and_windows()?;

    assert_eq!(schedule.origin_cutoff_utc(), CUTOFF_UTC);
    assert_eq!(schedule.start_date_utc(), HINDCAST_START_DATE);
    assert_eq!(schedule.end_date_utc(), HINDCAST_END_DATE);
    assert_eq!(schedule.len(), 292);
    assert!(!schedule.is_empty());
    assert_eq!(schedule.open_equity_sessions(), 202);
    assert_eq!(schedule.closed_equity_days(), 90);
    assert_eq!(schedule.evaluation_manifest_path(), EVAL_MANIFEST_PATH);
    assert_eq!(schedule.evaluation_table2_path(), EVAL_TABLE2_PATH);
    // Independent pins from the manifest, Table 2 bytes, and ordered daily observations.
    assert_eq!(
        schedule.evaluation_manifest_sha256(),
        "2c26438361dcbc65cfe612e66957e8b02bc302a74ecd5fdbc289117cee0212c7"
    );
    assert_eq!(
        schedule.evaluation_table2_sha256(),
        "f4e6cf888f4f8bf84b9c7a4eede914467f325fe2b602ff396ce1231fb2bad31a"
    );
    assert_eq!(
        schedule.schedule_sha256(),
        "6c1b09a078364ebe9f56adc8bee5b035105008cb6f6ad9d7a15f14d87765f3bb"
    );
    assert_eq!(windows.len(), 5);

    // Distinct evaluation window slice produces a distinct schedule replay digest.
    let shorter_schedule = load_verified_regime2_conditioning_schedule(
        &repo_root(),
        EVAL_MANIFEST_PATH,
        &dataset_policy(),
        CUTOFF_UTC,
        "2026-03-01",
    )?;
    assert_ne!(
        shorter_schedule.schedule_sha256(),
        schedule.schedule_sha256()
    );

    let boundary = canonical_experiment_boundary(&verified, &schedule);
    let mut policy_t1 = default_test_policy(1, Some(16), windows.clone());
    policy_t1.expected_experiment_boundary = Some(boundary.clone());
    let mut policy_t2 = default_test_policy(2, Some(16), windows.clone());
    policy_t2.expected_experiment_boundary = Some(boundary.clone());
    let mut policy_t0 = default_test_policy(0, Some(16), windows);
    policy_t0.expected_experiment_boundary = Some(boundary);

    let report_t1 = execute_regime2_hindcast(&verified, &schedule, &policy_t1)?;
    let report_t2 = execute_regime2_hindcast(&verified, &schedule, &policy_t2)?;
    let report_t0 = execute_regime2_hindcast(&verified, &schedule, &policy_t0)?;

    assert_eq!(report_t1.rayon_threads_configured, 1);
    assert_eq!(report_t2.rayon_threads_configured, 2);
    assert_eq!(report_t0.rayon_threads_configured, 0);

    // Effective config and policy replay digests are lowercase 64-hex and invariant to thread count.
    assert!(is_lower_sha256_hex(&report_t1.effective_config_sha256));
    assert!(is_lower_sha256_hex(&report_t1.effective_policy_sha256));
    assert_eq!(
        report_t1.effective_policy_sha256,
        report_t2.effective_policy_sha256
    );
    assert_eq!(
        report_t1.effective_policy_sha256,
        report_t0.effective_policy_sha256
    );

    // Every single output field apart from rayon_threads_configured matches bit-for-bit across
    // dedicated pools (1, 2) and ambient pool (0), checked with to_bits() so -0.0 vs +0.0 cannot
    // hide behind PartialEq.
    let mut normalized_t2 = report_t2.clone();
    normalized_t2.rayon_threads_configured = report_t1.rayon_threads_configured;
    assert_eq!(report_t1, normalized_t2);

    let mut normalized_t0 = report_t0.clone();
    normalized_t0.rayon_threads_configured = report_t1.rayon_threads_configured;
    assert_eq!(report_t1, normalized_t0);

    for (label, rhs) in [("t2", &normalized_t2), ("t0", &normalized_t0)] {
        assert_report_all_f64_leaves_bit_eq(&report_t1, rhs, label);
    }

    // PSM-REQ-008 replay provenance matches verified loader outputs verbatim.
    assert_eq!(
        report_t1.provenance.scenario_id,
        verified.config.scenario_id
    );
    assert_eq!(report_t1.provenance.config_sha256, verified.config_sha256);
    assert_eq!(
        report_t1.provenance.dataset_manifest_sha256,
        verified.dataset_manifest.manifest_sha256
    );
    assert_eq!(report_t1.provenance.schema_sha256, verified.schema_sha256);
    assert_eq!(
        report_t1.provenance.seed_hex,
        verified.config.simulation.seed_hex
    );
    assert_eq!(
        report_t1.provenance.policy_sha256.as_deref(),
        Some(SAMPLE_POLICY_SHA256)
    );
    assert_eq!(
        report_t1.provenance.crate_version,
        powsec_core::crate_version()
    );
    assert_eq!(report_t1.override_paths_configured, Some(16));
    assert_eq!(report_t1.conditioning_provenance, schedule.provenance());
    assert_ne!(
        report_t1.provenance.dataset_manifest_sha256,
        report_t1.conditioning_provenance.evaluation_manifest_sha256
    );

    assert_eq!(report_t1.paths_executed, 16);
    assert_eq!(report_t1.steps_per_day, 24);
    assert_eq!(report_t1.total_steps_per_path, 7_008);
    assert_eq!(report_t1.daily.len(), 292);

    // Exact AI equity factor tracking across all 292 days (bitwise match via terminal pinning).
    let mut expected_factor = 1.0_f64;
    let mut open_spread_days = 0_usize;
    let mut closed_spread_none_days = 0_usize;
    for (day, slot) in report_t1.daily.iter().zip(schedule.slots().iter()) {
        assert_eq!(day.date_utc, slot.date_utc);
        assert_eq!(day.ai_market_open, slot.ai_market_open);
        if let Some(y) = slot.observed_ai_log_return {
            expected_factor *= libm::exp(y);
            assert!(day.open_session_equity_spread_log_return.is_some());
            open_spread_days += 1;
        } else {
            assert!(day.open_session_equity_spread_log_return.is_none());
            closed_spread_none_days += 1;
        }
        assert_eq!(
            day.ai_equity_factor.quantiles[0].to_bits(),
            expected_factor.to_bits(),
            "date={} actual={} expected={expected_factor}",
            day.date_utc,
            day.ai_equity_factor.quantiles[0]
        );
        assert_eq!(
            day.ai_equity_factor.quantiles[2].to_bits(),
            expected_factor.to_bits()
        );
        assert_eq!(day.cohorts.len(), 4);
        assert_eq!(day.corporate_treasuries.len(), 1);
    }
    assert_eq!(open_spread_days, 202);
    assert_eq!(closed_spread_none_days, 90);

    // Terminal Dec 4–6 factor matches identically across the weekend.
    for day in &report_t1.daily[289..292] {
        assert_eq!(
            day.ai_equity_factor.quantiles[0].to_bits(),
            expected_factor.to_bits()
        );
    }

    // All 5 post-cutoff MSTR SEC 8-K sale windows present.
    assert_eq!(report_t1.corporate_sale_windows.len(), 5);
    for w in &report_t1.corporate_sale_windows {
        assert_eq!(w.entity_id, "mstr-strategy");
        assert_eq!(w.btc_sold.sample_count, 16);
        assert!(w.btc_sold.point_mean >= 0.0);
    }

    // 292 days / 30 days = 9 contiguous complete windows + 22 trailing remainder days.
    assert_eq!(report_t1.exit_cascade_months.len(), 9);
    assert_eq!(report_t1.exit_cascade_trailing_remainder_days, 22);
    for (idx, month) in report_t1.exit_cascade_months.iter().enumerate() {
        assert_eq!(month.month_index, idx);
        assert_eq!(month.combined_exit_btc.sample_count, 16);
        assert!(
            (month.combined_exit_btc.point_mean
                - (month.etf_redemption_btc.point_mean + month.basis_unwind_btc.point_mean))
                .abs()
                <= 1.0e-9
        );
    }

    // 16-bin $5k difficulty ratio and 4-cohort capitulation curves cover all 16 * 292 samples.
    assert_eq!(report_t1.binned_difficulty_ratio.bins.len(), 16);
    assert_eq!(
        report_t1.binned_difficulty_ratio.in_grid_count
            + report_t1.binned_difficulty_ratio.below_grid_count
            + report_t1.binned_difficulty_ratio.above_grid_count,
        16 * 292
    );
    assert_eq!(report_t1.binned_cohort_capitulation.len(), 4);
    for curve in &report_t1.binned_cohort_capitulation {
        assert_eq!(curve.permanent_insolvency_curve.bins.len(), 16);
        assert_eq!(curve.inactive_hashrate_fraction_curve.bins.len(), 16);
        assert_eq!(
            curve.permanent_insolvency_curve.in_grid_count
                + curve.permanent_insolvency_curve.below_grid_count
                + curve.permanent_insolvency_curve.above_grid_count,
            16 * 292
        );
    }

    assert!(!report_t1.completed_epochs.is_empty());
    assert_eq!(report_t1.completed_epochs[0].epoch_ordinal, 1);
    for (idx, ep) in report_t1.completed_epochs.iter().enumerate() {
        assert_eq!(ep.epoch_ordinal, (idx as u64) + 1);
        assert!(ep.completion_fraction > 0.0 && ep.completion_fraction <= 1.0);
        assert!(ep.realized_epoch_seconds.point_mean > 0.0);
        assert!(ep.new_difficulty.point_mean > 0.0);
    }

    let tol = conservation_policy();
    assert!(report_t1.max_btc_conservation_residual <= tol.btc_abs_tol + 1.0e-6);
    assert!(report_t1.max_usd_conservation_residual <= tol.usd_abs_tol + 1.0);
    Ok(())
}

#[test]
fn ex_ante_manifest_digest_and_schedule_binding_guards_reject_tampering() -> TestResult {
    let verified = load_ex_ante_scenario()?;
    let (schedule, _) = load_live_verified_schedule_and_windows()?;

    // 1. Post-cutoff manifest fails ex-ante guard FIRST even with override_paths = Some(0).
    let mut post_cutoff = verified.clone();
    post_cutoff.dataset_manifest =
        verify_dataset_manifest_file(&repo_root(), EVAL_MANIFEST_PATH, &dataset_policy())?;
    let policy_zero = default_test_policy(1, Some(0), Vec::new());
    assert!(matches!(
        execute_regime2_hindcast(&post_cutoff, &schedule, &policy_zero),
        Err(HindcastError::ExAnteCalibration(
            ScenarioError::CalibrationCutoffExceeded { .. }
        ))
    ));

    // 2. Stale/mutated calibration manifest digest fails ScenarioManifestDigestMismatch.
    let mut stale_digest = verified.clone();
    stale_digest.dataset_manifest.manifest_sha256 = String::from("0").repeat(64);
    let p_ok = default_test_policy(1, Some(1), Vec::new());
    assert!(matches!(
        execute_regime2_hindcast(&stale_digest, &schedule, &p_ok),
        Err(HindcastError::ScenarioManifestDigestMismatch { .. })
    ));

    // 3. Post-load mutations of VerifiedScenario manifest fields, seed bytes, exogenous parameters,
    //    or recorded digests fail tamper sealing before schedule-binding checks.
    let mut wrong_origin = verified.clone();
    wrong_origin.dataset_manifest.cutoff_utc = String::from("2026-02-16T23:59:59Z");
    assert!(matches!(
        execute_regime2_hindcast(&wrong_origin, &schedule, &p_ok),
        Err(HindcastError::TamperedVerifiedScenario { .. })
    ));

    let mut same_eval = verified.clone();
    same_eval.config.simulation.dataset_manifest_sha256 =
        schedule.evaluation_manifest_sha256().to_string();
    same_eval.dataset_manifest.manifest_sha256 = schedule.evaluation_manifest_sha256().to_string();
    assert!(matches!(
        execute_regime2_hindcast(&same_eval, &schedule, &p_ok),
        Err(HindcastError::TamperedVerifiedScenario { .. })
    ));

    let mut bad_seed = verified.clone();
    bad_seed.config.simulation.master_seed[0] ^= 0x01;
    assert!(matches!(
        execute_regime2_hindcast(&bad_seed, &schedule, &p_ok),
        Err(HindcastError::TamperedVerifiedScenario { .. })
    ));

    let mut bad_vol = verified.clone();
    bad_vol.config.exogenous_factors.btc_vol_annual += 0.05;
    assert!(matches!(
        execute_regime2_hindcast(&bad_vol, &schedule, &p_ok),
        Err(HindcastError::TamperedVerifiedScenario { .. })
    ));

    let mut bad_cfg_sha = verified.clone();
    bad_cfg_sha.config_sha256 = String::from("f").repeat(64);
    assert!(matches!(
        execute_regime2_hindcast(&bad_cfg_sha, &schedule, &p_ok),
        Err(HindcastError::TamperedVerifiedScenario { .. })
    ));

    let mut bad_schema_sha = verified.clone();
    bad_schema_sha.schema_sha256 = String::from("e").repeat(64);
    assert!(matches!(
        execute_regime2_hindcast(&bad_schema_sha, &schedule, &p_ok),
        Err(HindcastError::TamperedVerifiedScenario { .. })
    ));

    // Untampered VerifiedScenario vs untampered VerifiedConditioningSchedule with shifted origin
    // cutoff fails exact origin-cutoff binding (`InvalidConditioningSchedule`).
    let shifted_origin_schedule = load_verified_regime2_conditioning_schedule(
        &repo_root(),
        EVAL_MANIFEST_PATH,
        &dataset_policy(),
        "2026-02-18T23:59:59Z",
        HINDCAST_END_DATE,
    )?;
    let mut p_wide_cutoff = p_ok.clone();
    p_wide_cutoff.max_calibration_cutoff_utc = String::from("2026-02-18T23:59:59Z");
    assert!(matches!(
        execute_regime2_hindcast(&verified, &shifted_origin_schedule, &p_wide_cutoff),
        Err(HindcastError::InvalidConditioningSchedule { .. })
    ));

    // 4. Declared canonical experiment boundary rejects shortened schedules and mismatched
    //    calibration/evaluation manifest digests.
    let mut p_bound = p_ok.clone();
    p_bound.expected_experiment_boundary =
        Some(canonical_experiment_boundary(&verified, &schedule));
    let shorter_schedule = load_verified_regime2_conditioning_schedule(
        &repo_root(),
        EVAL_MANIFEST_PATH,
        &dataset_policy(),
        CUTOFF_UTC,
        "2026-03-01",
    )?;
    assert_eq!(shorter_schedule.len(), 12);
    assert!(matches!(
        execute_regime2_hindcast(&verified, &shorter_schedule, &p_bound),
        Err(HindcastError::ExperimentBoundaryMismatch { .. })
    ));
    let mut p_bad_cal_sha = p_bound.clone();
    if let Some(ref mut b) = p_bad_cal_sha.expected_experiment_boundary {
        b.expected_calibration_manifest_sha256 = String::from("a").repeat(64);
    }
    assert!(matches!(
        execute_regime2_hindcast(&verified, &schedule, &p_bad_cal_sha),
        Err(HindcastError::ExperimentBoundaryMismatch { .. })
    ));
    for case in 0..5 {
        let mut bad = canonical_experiment_boundary(&verified, &schedule);
        match case {
            0 => bad.expected_calibration_manifest_sha256.clear(),
            1 => bad.expected_evaluation_manifest_sha256 = "F".repeat(64),
            2 => {
                bad.expected_evaluation_manifest_sha256 =
                    bad.expected_calibration_manifest_sha256.clone()
            }
            3 => bad.expected_origin_cutoff_utc = "2026-02-17T00:00:00Z".into(),
            _ => bad.expected_start_date_utc = "2026-02-17".into(),
        }
        let mut p = p_bound.clone();
        p.expected_experiment_boundary = Some(bad);
        assert!(
            matches!(
                execute_regime2_hindcast(&verified, &schedule, &p),
                Err(HindcastError::InvalidExecutionPolicy { .. })
            ),
            "boundary case {case}"
        );
    }
    // A later permitted calibration cutoff does not change the declared experiment origin.
    let mut later = p_bound.clone();
    later.max_calibration_cutoff_utc = "2026-02-18T23:59:59Z".into();
    assert!(
        matches!(execute_regime2_hindcast(&verified,&schedule,&later),Err(HindcastError::ExperimentBoundaryMismatch{detail}) if detail.contains("policy.max_calibration_cutoff_utc"))
    );
    let boundary = later
        .expected_experiment_boundary
        .as_mut()
        .ok_or("missing boundary")?;
    boundary.expected_origin_cutoff_utc = later.max_calibration_cutoff_utc.clone();
    boundary.expected_start_date_utc = "2026-02-19".into();
    assert!(
        matches!(execute_regime2_hindcast(&verified,&schedule,&later),Err(HindcastError::ExperimentBoundaryMismatch{detail}) if detail.contains("calibration manifest cutoff"))
    );

    let mut p_bad_eval_sha = p_bound;
    if let Some(ref mut b) = p_bad_eval_sha.expected_experiment_boundary {
        b.expected_evaluation_manifest_sha256 = String::from("b").repeat(64);
    }
    assert!(matches!(
        execute_regime2_hindcast(&verified, &schedule, &p_bad_eval_sha),
        Err(HindcastError::ExperimentBoundaryMismatch { .. })
    ));

    // 5. Verified schedule loader rejects non-EOD cutoff, reversed bounds, and post-cutoff end.
    let dp = dataset_policy();
    let root = repo_root();
    assert!(matches!(
        load_verified_regime2_conditioning_schedule(
            &root,
            EVAL_MANIFEST_PATH,
            &dp,
            "2026-02-17T12:00:00Z",
            HINDCAST_END_DATE,
        ),
        Err(HindcastError::InvalidConditioningSchedule { .. })
    ));
    assert!(matches!(
        load_verified_regime2_conditioning_schedule(
            &root,
            EVAL_MANIFEST_PATH,
            &dp,
            "2026-02-17T23:59:59Z",
            "2026-02-17",
        ),
        Err(HindcastError::InvalidConditioningSchedule { .. })
    ));
    assert!(matches!(
        load_verified_regime2_conditioning_schedule(
            &root,
            EVAL_MANIFEST_PATH,
            &dp,
            "2026-02-17T23:59:59Z",
            "2026-12-07",
        ),
        Err(HindcastError::InvalidConditioningSchedule { .. })
    ));
    assert!(matches!(
        load_verified_regime2_conditioning_schedule(
            &root,
            EVAL_MANIFEST_PATH,
            &dp,
            "2026-12-06T23:59:59Z",
            "2026-12-07",
        ),
        Err(HindcastError::InvalidConditioningSchedule { .. })
    ));

    // 6. Substituting the ex-ante Table 2 snapshot for the pinned evaluation Table 2 file fails
    //    manifest digest verification inside load_verified_regime2_conditioning_schedule.
    let tmp = std::env::temp_dir().join(format!(
        "powsec-m32-table2-substitution-{}",
        std::process::id()
    ));
    let _ = std::fs::remove_dir_all(&tmp);
    let _guard = TempDirGuard(tmp.clone());
    std::fs::create_dir_all(tmp.join("data"))?;
    std::fs::copy(root.join(EVAL_MANIFEST_PATH), tmp.join(EVAL_MANIFEST_PATH))?;
    for rel in EVAL_SNAPSHOT_FILES {
        std::fs::copy(root.join(rel), tmp.join(rel))?;
    }
    let ex_ante_table2_bytes = std::fs::read(root.join(EX_ANTE_TABLE2_PATH))?;
    std::fs::write(tmp.join(EVAL_TABLE2_PATH), ex_ante_table2_bytes)?;
    assert!(matches!(
        load_verified_regime2_conditioning_schedule(
            &tmp,
            EVAL_MANIFEST_PATH,
            &dp,
            CUTOFF_UTC,
            HINDCAST_END_DATE,
        ),
        Err(HindcastError::Dataset(_))
    ));
    let _ = std::fs::remove_dir_all(&tmp);
    Ok(())
}

#[test]
fn cohort_swap_changes_effective_policy_identity_when_policy_sha256_is_none() -> TestResult {
    let verified = load_ex_ante_scenario()?;
    let (schedule, _) = load_live_verified_schedule_and_windows()?;

    let mut p_base = default_test_policy(1, Some(1), Vec::new());
    p_base.policy_sha256 = None;
    let mut p_swap = p_base.clone();
    std::mem::swap(
        &mut p_swap.ai_pivot_cohort_indices,
        &mut p_swap.pure_play_cohort_indices,
    );

    let r_base = execute_regime2_hindcast(&verified, &schedule, &p_base)?;
    let r_swap = execute_regime2_hindcast(&verified, &schedule, &p_swap)?;
    assert!(r_base.provenance.policy_sha256.is_none());
    assert!(r_swap.provenance.policy_sha256.is_none());
    assert!(is_lower_sha256_hex(&r_base.effective_policy_sha256));
    assert!(is_lower_sha256_hex(&r_swap.effective_policy_sha256));
    assert_ne!(
        r_base.effective_policy_sha256,
        r_swap.effective_policy_sha256
    );

    let mut cfg = verified.config.clone();
    cfg.simulation.time_step_hours = 24.0;
    cfg.simulation.final_step_hours = 24.0;
    cfg.simulation.horizon_days = 1.0;
    cfg.simulation.total_steps = 1;
    let one_day = vec![DailyAiConditioningSlot {
        date_utc: String::from("2026-02-18"),
        ai_market_open: true,
        observed_ai_log_return: Some(0.01),
    }];
    let s_base = execute_synthetic_conditioned_hindcast(&cfg, &one_day, &p_base)?;
    let s_swap = execute_synthetic_conditioned_hindcast(&cfg, &one_day, &p_swap)?;
    assert!(s_base.provenance.policy_sha256.is_none());
    assert!(s_swap.provenance.policy_sha256.is_none());
    assert_ne!(
        s_base.provenance.effective_policy_sha256,
        s_swap.provenance.effective_policy_sha256
    );
    Ok(())
}

#[test]
fn synthetic_runner_provenance_and_seed_tampering_checks() -> TestResult {
    let verified = load_ex_ante_scenario()?;
    let mut cfg = verified.config.clone();
    cfg.simulation.time_step_hours = 24.0;
    cfg.simulation.final_step_hours = 24.0;
    cfg.simulation.horizon_days = 1.0;
    cfg.simulation.total_steps = 1;
    let schedule = vec![DailyAiConditioningSlot {
        date_utc: String::from("2026-02-18"),
        ai_market_open: true,
        observed_ai_log_return: Some(-0.015),
    }];
    let policy = default_test_policy(1, Some(1), Vec::new());

    let report = execute_synthetic_conditioned_hindcast(&cfg, &schedule, &policy)?;
    let prov: &SyntheticHindcastProvenance = &report.provenance;
    assert_eq!(prov.scenario_id, cfg.scenario_id);
    assert_eq!(prov.schema_version, cfg.schema_version);
    assert!(is_lower_sha256_hex(&prov.effective_config_sha256));
    assert!(is_lower_sha256_hex(&prov.dataset_manifest_sha256));
    assert!(is_lower_sha256_hex(&prov.seed_hex));
    assert!(is_lower_sha256_hex(&prov.effective_policy_sha256));
    assert!(is_lower_sha256_hex(&prov.synthetic_schedule_sha256));
    assert_eq!(prov.seed_hex, cfg.simulation.seed_hex);
    assert_eq!(prov.policy_sha256.as_deref(), Some(SAMPLE_POLICY_SHA256));
    assert_eq!(prov.override_paths_configured, Some(1));
    assert_eq!(prov.crate_version, powsec_core::crate_version());
    assert_eq!(prov.target_triple, powsec_core::crate_target_triple());

    // Mutating a Stage 0 parameter changes effective_config_sha256.
    let mut cfg_vol = cfg.clone();
    cfg_vol.exogenous_factors.btc_vol_annual += 0.01;
    let report_vol = execute_synthetic_conditioned_hindcast(&cfg_vol, &schedule, &policy)?;
    assert_ne!(
        report_vol.provenance.effective_config_sha256,
        prov.effective_config_sha256
    );

    // Mutating master_seed without updating seed_hex is rejected before execution.
    let mut cfg_bad_seed = cfg;
    cfg_bad_seed.simulation.master_seed[0] ^= 1;
    assert!(matches!(
        execute_synthetic_conditioned_hindcast(&cfg_bad_seed, &schedule, &policy),
        Err(HindcastError::InconsistentScenarioMetadata { .. })
    ));
    Ok(())
}

#[test]
fn k1_precomputed_coupled_step_is_bit_identical_and_rejects_mismatched_replay_binding() -> TestResult
{
    let verified = load_ex_ante_scenario()?;
    let mut cfg = verified.config.clone();
    cfg.simulation.time_step_hours = 24.0;
    cfg.simulation.final_step_hours = 24.0;
    cfg.simulation.horizon_days = 1.0;
    cfg.simulation.total_steps = 1;
    let tol = conservation_policy();
    let y_obs = -0.025_f64;

    for path in 0..8_u64 {
        let mut s_ref = CoupledPathState::from_scenario(&cfg)?;
        let mut s_pre = CoupledPathState::from_scenario(&cfg)?;
        let (rep_ref, post_ref) =
            advance_coupled_conditioned_step(&cfg, &mut s_ref, path, 0, y_obs, &tol)?;
        let (shocks, post_pre) = sample_conditioned_window_substeps(
            &cfg.exogenous_factors,
            &cfg.simulation.master_seed,
            path,
            0,
            1,
            24.0,
            y_obs,
            sampling_policy(24, cfg.simulation.max_step_rng_words),
        )?;
        assert_eq!(shocks.len(), 1);
        assert_eq!(post_pre, post_ref);
        let rep_pre =
            advance_coupled_precomputed_stage0_step(&cfg, &mut s_pre, path, 0, &shocks[0], &tol)?;
        assert_eq!(rep_pre, rep_ref);
        assert_eq!(s_pre, s_ref);
    }

    // Replay-binding tamper rejections before any state mutation.
    let (shocks, _) = sample_conditioned_window_substeps(
        &cfg.exogenous_factors,
        &cfg.simulation.master_seed,
        0,
        0,
        1,
        24.0,
        y_obs,
        sampling_policy(24, cfg.simulation.max_step_rng_words),
    )?;
    let shock = &shocks[0];
    let mut s_check = CoupledPathState::from_scenario(&cfg)?;
    let s_orig = s_check.clone();

    // Wrong path_index.
    assert!(matches!(
        advance_coupled_precomputed_stage0_step(&cfg, &mut s_check, 1, 0, shock, &tol),
        Err(SimulationError::InvalidExogenousState { .. })
    ));
    assert_eq!(s_check, s_orig);

    // Wrong step_index (on a 2-step scenario).
    let mut cfg_2 = cfg.clone();
    cfg_2.simulation.total_steps = 2;
    cfg_2.simulation.horizon_days = 2.0;
    assert!(matches!(
        advance_coupled_precomputed_stage0_step(&cfg_2, &mut s_check, 0, 1, shock, &tol),
        Err(SimulationError::InvalidExogenousState { .. })
    ));
    assert_eq!(s_check, s_orig);

    // Wrong master_seed.
    let mut cfg_seed = cfg.clone();
    cfg_seed.simulation.master_seed[0] ^= 0xFF;
    assert!(matches!(
        advance_coupled_precomputed_stage0_step(&cfg_seed, &mut s_check, 0, 0, shock, &tol),
        Err(SimulationError::InvalidExogenousState { .. })
    ));
    assert_eq!(s_check, s_orig);

    // Reject an invalid duration before testing the shock's replay binding.
    let mut cfg_dt = cfg.clone();
    for hours in [0.0, -1.0, 24.0_f64.next_up(), f64::INFINITY, f64::NAN] {
        cfg_dt.simulation.final_step_hours = hours;
        assert!(matches!(
            advance_coupled_precomputed_stage0_step(&cfg_dt, &mut s_check, 0, 0, shock, &tol),
            Err(SimulationError::InvalidStepDurationHours { step_hours })
                if step_hours.to_bits() == hours.to_bits()
        ));
        assert_eq!(s_check, s_orig);
    }

    // Valid duration, but wrong step_hours.
    cfg_dt.simulation.time_step_hours = 12.0;
    cfg_dt.simulation.final_step_hours = 12.0;
    assert!(matches!(
        advance_coupled_precomputed_stage0_step(&cfg_dt, &mut s_check, 0, 0, shock, &tol),
        Err(SimulationError::InvalidExogenousState { .. })
    ));
    assert_eq!(s_check, s_orig);

    // Same seed/path/step/dt but different Stage 0 law parameters are rejected without mutating state.
    let mut cfg_vol = cfg.clone();
    cfg_vol.exogenous_factors.btc_vol_annual += 0.10;
    assert!(matches!(
        advance_coupled_precomputed_stage0_step(&cfg_vol, &mut s_check, 0, 0, shock, &tol),
        Err(SimulationError::InvalidExogenousState { .. })
    ));
    assert_eq!(s_check, s_orig);

    let mut cfg_rho = cfg.clone();
    cfg_rho.exogenous_factors.correlation_btc_ai_equity = 0.123;
    assert!(matches!(
        advance_coupled_precomputed_stage0_step(&cfg_rho, &mut s_check, 0, 0, shock, &tol),
        Err(SimulationError::InvalidExogenousState { .. })
    ));
    assert_eq!(s_check, s_orig);

    // Non-Stage-0 mutations remain accepted because the replay binding covers only the Stage 0 law.
    let mut cfg_e5 = cfg.clone();
    cfg_e5.engine5_liquidity_cascade.permanent_impact_gamma *= 0.5;
    let mut s_e5 = CoupledPathState::from_scenario(&cfg_e5)?;
    assert!(advance_coupled_precomputed_stage0_step(&cfg_e5, &mut s_e5, 0, 0, shock, &tol).is_ok());

    // One word short rejects the shock itself. At equality Stage 0 must succeed;
    // the same small per-stage budget is insufficient for a full day of blocks.
    let mut cfg_words = cfg.clone();
    let words = u32::try_from(shock.rng_words_consumed())?;
    cfg_words.simulation.max_step_rng_words = words - 1;
    assert!(matches!(
        advance_coupled_precomputed_stage0_step(&cfg_words, &mut s_check, 0, 0, shock, &tol),
        Err(SimulationError::StepRngWordBudgetExceeded {
            stage: StageId::Stage0Exogenous,
            ..
        })
    ));
    assert_eq!(s_check, s_orig);
    cfg_words.simulation.max_step_rng_words = words;
    assert!(matches!(
        advance_coupled_precomputed_stage0_step(&cfg_words, &mut s_check, 0, 0, shock, &tol),
        Err(SimulationError::StepRngWordBudgetExceeded {
            stage: StageId::Stage1Engine1Daa,
            ..
        })
    ));

    // Window-open wrapper matches terminal factor bitwise.
    let mut s_win = CoupledPathState::from_scenario(&cfg)?;
    let win_open = s_win.stage0.ai_equity_factor;
    let rep_win = advance_coupled_precomputed_stage0_step_with_window_open(
        &cfg,
        &mut s_win,
        0,
        0,
        shock,
        Some(win_open),
        &tol,
    )?;
    assert_eq!(
        rep_win.stage0.closing_ai_equity_factor.to_bits(),
        (win_open * libm::exp(y_obs)).to_bits()
    );
    Ok(())
}

#[test]
fn k6_tower_property_and_fixed_y_no_jump_substep_covariance() -> TestResult {
    let verified = load_ex_ante_scenario()?;
    let exog = &verified.config.exogenous_factors;
    let m_samples = 4_000_usize;
    let draw_seed = [0xA5_u8; 32];
    let cond_seed = [0x5A_u8; 32];
    let mut sum_btc = 0.0_f64;
    let mut sum_btc_sq = 0.0_f64;
    let mut sum_jumps = 0.0_f64;

    for m in 0..(m_samples as u64) {
        let mut s_u = Stage0State::new();
        let mut rng_u = StepStageRng::new(&draw_seed, m, RngStageId::Stage0Exogenous, 0, 1024);
        let uncond = advance_stage0_step(exog, &mut s_u, 100.0, 100.0, 24.0, &mut rng_u)?;
        let (shocks, _) = sample_conditioned_window_substeps(
            exog,
            &cond_seed,
            m,
            0,
            6,
            4.0,
            uncond.ai_equity_log_return,
            sampling_policy(24, 1024),
        )?;
        let ai_sum: f64 = shocks.iter().map(|s| s.ai_equity_log_return()).sum();
        assert!((ai_sum - uncond.ai_equity_log_return).abs() <= 1.0e-14);
        let btc_24h: f64 = shocks.iter().map(|s| s.exo_btc_log_return()).sum();
        let jumps_24h: u64 = shocks.iter().map(|s| s.jump_count()).sum();
        sum_btc += btc_24h;
        sum_btc_sq += btc_24h * btc_24h;
        sum_jumps += jumps_24h as f64;
    }

    let n = m_samples as f64;
    let sample_mean = sum_btc / n;
    let sample_var = (sum_btc_sq / n) - sample_mean * sample_mean;
    let sample_jump_rate = sum_jumps / n;

    let dt = 24.0 / 8_760.0;
    let kappa_j =
        libm::expm1(exog.jump_mean_log_btc + 0.5 * exog.jump_std_log_btc * exog.jump_std_log_btc);
    let theory_mean = (exog.btc_drift_annual
        - 0.5 * exog.btc_vol_annual * exog.btc_vol_annual
        - exog.jump_intensity_per_year * kappa_j
        + exog.jump_intensity_per_year * exog.jump_mean_log_btc)
        * dt;
    let theory_var = (exog.btc_vol_annual * exog.btc_vol_annual
        + exog.jump_intensity_per_year
            * (exog.jump_mean_log_btc * exog.jump_mean_log_btc
                + exog.jump_std_log_btc * exog.jump_std_log_btc))
        * dt;
    let theory_jump_rate = exog.jump_intensity_per_year * dt;

    let mean_se = libm::sqrt(theory_var / n);
    assert!((sample_mean - theory_mean).abs() <= 4.5 * mean_se);
    assert!(sample_var > 0.70 * theory_var && sample_var < 1.35 * theory_var);
    let jump_se = libm::sqrt(theory_jump_rate / n);
    assert!((sample_jump_rate - theory_jump_rate).abs() <= 4.5 * jump_se);

    // Fixed-y no-jump K = 4 Gaussian bridge covariance check:
    // Var(Z_P[h]) = 1 - rho^2 / K, Var(Z_F[h]) = 1 - 1/K, Cov(Z_P[h], Z_F[h]) = rho * (1 - 1/K).
    let rho = 0.6_f64;
    let sigma_p = 0.8_f64;
    let sigma_f = 0.7_f64;
    let nj_cfg = ExogenousFactorsConfig {
        btc_drift_annual: 0.0,
        btc_vol_annual: sigma_p,
        ai_equity_drift_annual: 0.0,
        ai_equity_vol_annual: sigma_f,
        correlation_btc_ai_equity: rho,
        jump_intensity_per_year: 0.0,
        jump_mean_log_btc: 0.0,
        jump_std_log_btc: 0.0,
        ai_cojump_beta: 0.0,
        max_posterior_jump_count: 8,
        posterior_jump_tail_mass_tol: 1.0e-12,
        unconditional_poisson_log_tail: f64::NEG_INFINITY,
    };
    let k = 4_u32;
    let step_h = 6.0_f64;
    let step_yr = step_h / 8_760.0;
    let scale_p = sigma_p * libm::sqrt(step_yr);
    let scale_f = sigma_f * libm::sqrt(step_yr);
    let drift_p = -0.5 * sigma_p * sigma_p * step_yr;
    let drift_f = -0.5 * sigma_f * sigma_f * step_yr;
    let y_fixed = 0.02_f64;
    let trials = 4_000_usize;
    let mut sp = 0.0;
    let mut sf = 0.0;
    let mut spp = 0.0;
    let mut sff = 0.0;
    let mut spf = 0.0;
    for m in 0..(trials as u64) {
        let (shocks, _) = sample_conditioned_window_substeps(
            &nj_cfg,
            &cond_seed,
            m,
            0,
            k,
            step_h,
            y_fixed,
            sampling_policy(24, 1024),
        )?;
        let zp = (shocks[0].diffusive_btc_log_increment() - drift_p) / scale_p;
        let zf = (shocks[0].ai_equity_log_return() - drift_f) / scale_f;
        sp += zp;
        sf += zf;
        spp += zp * zp;
        sff += zf * zf;
        spf += zp * zf;
    }
    let nf = trials as f64;
    let mp = sp / nf;
    let mf = sf / nf;
    let vp = spp / nf - mp * mp;
    let vf = sff / nf - mf * mf;
    let cov = spf / nf - mp * mf;
    let exp_vp = 1.0 - rho * rho / f64::from(k);
    let exp_vf = 1.0 - 1.0 / f64::from(k);
    let exp_cov = rho * (1.0 - 1.0 / f64::from(k));
    assert!((vp - exp_vp).abs() < 0.08, "vp={vp} exp={exp_vp}");
    assert!((vf - exp_vf).abs() < 0.08, "vf={vf} exp={exp_vf}");
    assert!((cov - exp_cov).abs() < 0.08, "cov={cov} exp={exp_cov}");
    Ok(())
}

#[test]
fn policy_grid_memory_tail_preflight_and_lowest_index_failure_checks() -> TestResult {
    let verified = load_ex_ante_scenario()?;
    let two_day_schedule = vec![
        DailyAiConditioningSlot {
            date_utc: String::from("2026-02-18"),
            ai_market_open: true,
            observed_ai_log_return: Some(0.01),
        },
        DailyAiConditioningSlot {
            date_utc: String::from("2026-02-19"),
            ai_market_open: true,
            observed_ai_log_return: Some(-0.005),
        },
    ];

    let mut cfg = verified.config.clone();
    cfg.simulation.time_step_hours = 24.0;
    cfg.simulation.final_step_hours = 24.0;
    cfg.simulation.horizon_days = 2.0;
    cfg.simulation.total_steps = 2;
    let p_ok = default_test_policy(1, Some(1), Vec::new());

    // 1. Missing calendar day gap.
    let gap_schedule = vec![
        DailyAiConditioningSlot {
            date_utc: String::from("2026-02-18"),
            ai_market_open: true,
            observed_ai_log_return: Some(0.01),
        },
        DailyAiConditioningSlot {
            date_utc: String::from("2026-02-20"),
            ai_market_open: true,
            observed_ai_log_return: Some(-0.01),
        },
    ];
    assert!(matches!(
        execute_synthetic_conditioned_hindcast(&cfg, &gap_schedule, &p_ok),
        Err(HindcastError::Cadence(CadenceError::CalendarDayGap { .. }))
    ));

    // 2. Open with None, Closed with Some, non-finite open return.
    let open_none = vec![
        DailyAiConditioningSlot {
            date_utc: String::from("2026-02-18"),
            ai_market_open: true,
            observed_ai_log_return: None,
        },
        two_day_schedule[1].clone(),
    ];
    assert!(matches!(
        execute_synthetic_conditioned_hindcast(&cfg, &open_none, &p_ok),
        Err(HindcastError::InvalidConditioningSchedule { .. })
    ));
    let closed_some = vec![
        two_day_schedule[0].clone(),
        DailyAiConditioningSlot {
            date_utc: String::from("2026-02-19"),
            ai_market_open: false,
            observed_ai_log_return: Some(0.0),
        },
    ];
    assert!(matches!(
        execute_synthetic_conditioned_hindcast(&cfg, &closed_some, &p_ok),
        Err(HindcastError::InvalidConditioningSchedule { .. })
    ));
    let open_nan = vec![
        DailyAiConditioningSlot {
            date_utc: String::from("2026-02-18"),
            ai_market_open: true,
            observed_ai_log_return: Some(f64::NAN),
        },
        two_day_schedule[1].clone(),
    ];
    assert!(matches!(
        execute_synthetic_conditioned_hindcast(&cfg, &open_nan, &p_ok),
        Err(HindcastError::InvalidConditioningSchedule { .. })
    ));

    // 3. Exact uniform grid rejects next_up(1.0), mismatched final_dt, horizon_days, remainder.
    let mut cfg_next_up = cfg.clone();
    cfg_next_up.simulation.time_step_hours = 1.0_f64.next_up();
    cfg_next_up.simulation.final_step_hours = 24.0 - 23.0 * 1.0_f64.next_up();
    cfg_next_up.simulation.total_steps = 48;
    assert!(matches!(
        execute_synthetic_conditioned_hindcast(&cfg_next_up, &two_day_schedule, &p_ok),
        Err(HindcastError::StepGridMismatch { .. })
    ));
    let mut cfg_bad_horizon = cfg.clone();
    cfg_bad_horizon.simulation.horizon_days = 3.0;
    assert!(matches!(
        execute_synthetic_conditioned_hindcast(&cfg_bad_horizon, &two_day_schedule, &p_ok),
        Err(HindcastError::StepGridMismatch { .. })
    ));
    let mut cfg_bad_final = cfg.clone();
    cfg_bad_final.simulation.final_step_hours = 23.5;
    assert!(matches!(
        execute_synthetic_conditioned_hindcast(&cfg_bad_final, &two_day_schedule, &p_ok),
        Err(HindcastError::StepGridMismatch { .. })
    ));
    let mut cfg_rem = cfg.clone();
    cfg_rem.simulation.total_steps = 3;
    assert!(matches!(
        execute_synthetic_conditioned_hindcast(&cfg_rem, &two_day_schedule, &p_ok),
        Err(HindcastError::StepGridMismatch { .. })
    ));

    // 4. Explicit work/memory bounds reject oversized requests without allocating.
    let mut bad_substeps = p_ok.clone();
    bad_substeps.max_substeps_per_day = 0;
    assert!(matches!(
        execute_synthetic_conditioned_hindcast(&cfg, &two_day_schedule, &bad_substeps),
        Err(HindcastError::InvalidExecutionPolicy { .. })
    ));
    let mut bad_epochs_cap = p_ok.clone();
    bad_epochs_cap.max_completed_epochs_per_path = 0;
    assert!(matches!(
        execute_synthetic_conditioned_hindcast(&cfg, &two_day_schedule, &bad_epochs_cap),
        Err(HindcastError::InvalidExecutionPolicy { .. })
    ));
    let mut cfg_fast_epochs = cfg.clone();
    cfg_fast_epochs.engine1_daa.epoch_blocks = 2;
    cfg_fast_epochs.engine1_daa.initial_intra_epoch_blocks = 1;
    let mut p_one_epoch = p_ok.clone();
    p_one_epoch.max_completed_epochs_per_path = 1;
    assert!(matches!(
        execute_synthetic_conditioned_hindcast(&cfg_fast_epochs, &two_day_schedule, &p_one_epoch),
        Err(HindcastError::PathSimulation {
            path_index: 0,
            step_index: Some(_),
            source: SimulationError::InvalidExogenousState { .. },
        })
    ));
    let mut zero_workspace = p_ok.clone();
    zero_workspace.max_workspace_bytes = 0;
    assert!(matches!(
        execute_synthetic_conditioned_hindcast(&cfg, &two_day_schedule, &zero_workspace),
        Err(HindcastError::InvalidExecutionPolicy { .. })
    ));
    let mut huge_grid = p_ok.clone();
    huge_grid.price_bin_grid_policy.bin_count = 100_000_000;
    huge_grid.max_workspace_bytes = 64 * 1024 * 1024;
    assert!(matches!(
        execute_synthetic_conditioned_hindcast(&cfg, &two_day_schedule, &huge_grid),
        Err(HindcastError::WorkMemoryBudgetExceeded { .. })
    ));
    let mut low_substeps = p_ok.clone();
    low_substeps.max_substeps_per_day = 12;
    let mut cfg_k24 = cfg.clone();
    cfg_k24.simulation.time_step_hours = 1.0;
    cfg_k24.simulation.final_step_hours = 1.0;
    cfg_k24.simulation.total_steps = 48;
    assert!(matches!(
        execute_synthetic_conditioned_hindcast(&cfg_k24, &two_day_schedule, &low_substeps),
        Err(HindcastError::WorkMemoryBudgetExceeded { .. })
    ));
    let mut low_mem = p_ok.clone();
    low_mem.override_paths = Some(10_000);
    low_mem.max_retained_path_day_records = 1_000;
    assert!(matches!(
        execute_synthetic_conditioned_hindcast(&cfg, &two_day_schedule, &low_mem),
        Err(HindcastError::WorkMemoryBudgetExceeded { .. })
    ));

    // Phase-A worker substep sizing catches K = 2^16 under a 22 MiB ceiling without running a path
    // (65,536 * sizeof(StepStageRng + ConditionedSubstepShock + scratch) > 30 MiB > 22 MiB).
    let one_open_day = vec![two_day_schedule[0].clone()];
    let k_large = 1_u32 << 16;
    let mut cfg_k_large = cfg.clone();
    cfg_k_large.simulation.horizon_days = 1.0;
    cfg_k_large.simulation.time_step_hours = 24.0 / f64::from(k_large);
    cfg_k_large.simulation.final_step_hours = 24.0 / f64::from(k_large);
    cfg_k_large.simulation.total_steps = u64::from(k_large);
    cfg_k_large.simulation.max_mc_step_evaluations = u64::from(k_large);
    let mut p_22mib = p_ok.clone();
    p_22mib.rayon_threads = 1;
    p_22mib.override_paths = Some(1);
    p_22mib.max_substeps_per_day = k_large;
    p_22mib.max_workspace_bytes = 22 * 1024 * 1024;
    assert!(matches!(
        execute_synthetic_conditioned_hindcast(&cfg_k_large, &one_open_day, &p_22mib),
        Err(HindcastError::WorkMemoryBudgetExceeded { .. })
    ));

    // Per-worker Engine 5 ETF-momentum and realized-volatility history buffers (`365d` each at
    // `K = 65,536` -> `365 MiB + 32 bytes` / ~382.7 MB requested capacity) are charged before path
    // dispatch and rejected under a 128 MiB workspace ceiling without allocating the histories.
    let mut cfg_e5_365 = cfg_k_large.clone();
    cfg_e5_365
        .engine5_liquidity_cascade
        .etf_momentum_window_days = 365.0;
    cfg_e5_365
        .engine5_liquidity_cascade
        .realized_vol_window_days = 365.0;
    let mut p_128mib = p_22mib;
    p_128mib.max_workspace_bytes = 128 * 1024 * 1024;
    assert!(matches!(
        execute_synthetic_conditioned_hindcast(&cfg_e5_365, &one_open_day, &p_128mib),
        Err(HindcastError::WorkMemoryBudgetExceeded { .. })
    ));

    // At fixed K = 24 (dt = 1.0h), raising ONLY Engine 5 lookbacks from (10d, 14d) to (365d, 365d)
    // adds (355 + 351) * 24 * 8 = 135,552 bytes per worker: find a ceiling where (10d, 14d) passes
    // preflight and runs cleanly while (365d, 365d) is rejected before dispatch.
    let mut cfg_k24_base = cfg.clone();
    cfg_k24_base.simulation.time_step_hours = 1.0;
    cfg_k24_base.simulation.final_step_hours = 1.0;
    cfg_k24_base.simulation.total_steps = 48;
    let mut cfg_k24_365 = cfg_k24_base.clone();
    cfg_k24_365
        .engine5_liquidity_cascade
        .etf_momentum_window_days = 365.0;
    cfg_k24_365
        .engine5_liquidity_cascade
        .realized_vol_window_days = 365.0;
    let mut p_bracket = p_ok.clone();
    p_bracket.rayon_threads = 1;
    p_bracket.override_paths = Some(1);
    p_bracket.max_workspace_bytes = 90_000;
    assert!(
        execute_synthetic_conditioned_hindcast(&cfg_k24_base, &two_day_schedule, &p_bracket)
            .is_ok()
    );
    assert!(matches!(
        execute_synthetic_conditioned_hindcast(&cfg_k24_365, &two_day_schedule, &p_bracket),
        Err(HindcastError::WorkMemoryBudgetExceeded { .. })
    ));

    // Large corporate_sale_windows vectors are charged before window cloning/resolution.
    let mut p_many_windows = p_ok.clone();
    p_many_windows.max_workspace_bytes = 256 * 1024;
    p_many_windows.corporate_sale_windows = (0..2_000_usize)
        .map(|idx| HindcastSaleWindowSpec {
            entity_id: format!("unknown-entity-{idx}"),
            start_date_utc: String::from("2026-02-18"),
            end_date_utc: String::from("2026-02-19"),
        })
        .collect();
    assert!(matches!(
        execute_synthetic_conditioned_hindcast(&cfg, &two_day_schedule, &p_many_windows),
        Err(HindcastError::WorkMemoryBudgetExceeded { .. })
    ));

    // 5. Policy validation errors: invalid hex policy_sha256, overlapping cohorts, out-of-range
    // window, zero paths, MC step budget exceeded.
    let mut bad_hex = p_ok.clone();
    bad_hex.policy_sha256 = Some(String::from("NOT_LOWERCASE_HEX"));
    assert!(matches!(
        execute_synthetic_conditioned_hindcast(&cfg, &two_day_schedule, &bad_hex),
        Err(HindcastError::InvalidExecutionPolicy { .. })
    ));
    let mut overlap = p_ok.clone();
    overlap.pure_play_cohort_indices = vec![0, 1, 2];
    assert!(matches!(
        execute_synthetic_conditioned_hindcast(&cfg, &two_day_schedule, &overlap),
        Err(HindcastError::InvalidExecutionPolicy { .. })
    ));
    let out_of_range = default_test_policy(
        1,
        Some(1),
        vec![HindcastSaleWindowSpec {
            entity_id: String::from("mstr-strategy"),
            start_date_utc: String::from("2026-02-18"),
            end_date_utc: String::from("2026-02-25"),
        }],
    );
    assert!(matches!(
        execute_synthetic_conditioned_hindcast(&cfg, &two_day_schedule, &out_of_range),
        Err(HindcastError::InvalidExecutionPolicy { .. })
    ));
    let p_zero = default_test_policy(1, Some(0), Vec::new());
    assert!(matches!(
        execute_synthetic_conditioned_hindcast(&cfg, &two_day_schedule, &p_zero),
        Err(HindcastError::ZeroPathsRequested)
    ));
    let mut cfg_budget = cfg.clone();
    cfg_budget.simulation.max_mc_step_evaluations = 1;
    assert!(matches!(
        execute_synthetic_conditioned_hindcast(&cfg_budget, &two_day_schedule, &p_ok),
        Err(HindcastError::McStepBudgetExceeded { .. })
    ));

    // 6. 24-hour window unconditional Poisson prior tail preflight catches lambda=100, cap=16,
    // tol=1e-30 where hourly 1.0h passes scenario load (2.64e-48 <= 1e-30) while 24h fails (5.99e-25 > 1e-30).
    let hourly_tail = log_poisson_upper_tail(100.0 * (1.0 / 8_760.0), 16)?;
    let daily_tail = log_poisson_upper_tail(100.0 * (24.0 / 8_760.0), 16)?;
    let log_tol = libm::log(1.0e-30);
    assert!(hourly_tail <= log_tol);
    assert!(daily_tail > log_tol);
    let mut cfg_tail = cfg.clone();
    cfg_tail.exogenous_factors.jump_intensity_per_year = 100.0;
    cfg_tail.exogenous_factors.max_posterior_jump_count = 16;
    cfg_tail.exogenous_factors.posterior_jump_tail_mass_tol = 1.0e-30;
    assert!(matches!(
        execute_synthetic_conditioned_hindcast(&cfg_tail, &two_day_schedule, &p_ok),
        Err(HindcastError::WindowPriorJumpTailExceedsTolerance {
            window_hours: 24.0,
            source: ScenarioError::PoissonTailTruncationExceeded { .. },
        })
    ));

    // 7. Lowest-index path failure selection across parallel workers (rayon_threads = 2).
    let mut cfg_fail = cfg.clone();
    cfg_fail.simulation.max_step_rng_words = 2;
    let p_multi_fail = default_test_policy(2, Some(8), Vec::new());
    assert!(matches!(
        execute_synthetic_conditioned_hindcast(&cfg_fail, &two_day_schedule, &p_multi_fail),
        Err(HindcastError::PathSimulation {
            path_index: 0,
            step_index: Some(0),
            source: SimulationError::StepRngWordBudgetExceeded { step_index: 0, .. },
        })
    ));
    Ok(())
}

#[test]
fn single_path_reaggregation_matches_leading_closure_fri_mon_spread_and_zero_collateral()
-> TestResult {
    let verified = load_ex_ante_scenario()?;
    let t2 = load_verified_btc_spot_and_ai_index_daily(
        &repo_root(),
        EVAL_MANIFEST_PATH,
        &dataset_policy(),
    )?;
    // Friday 2026-02-20, Sat/Sun closed, Monday 2026-02-23 open; prepend Sat 2026-02-21..=Tue 2026-02-24
    // so day 0 is a leading closure accruing from S_0 and days 1..=2 include the weekend closure.
    let schedule =
        build_daily_ai_conditioning_schedule(&t2.daily_observations, "2026-02-21", "2026-02-24")?;
    assert_eq!(schedule.len(), 4);
    assert!(!schedule[0].ai_market_open);
    assert!(!schedule[1].ai_market_open);
    assert!(schedule[2].ai_market_open);
    assert!(schedule[3].ai_market_open);

    let mut cfg = verified.config.clone();
    cfg.simulation.time_step_hours = 24.0;
    cfg.simulation.final_step_hours = 24.0;
    cfg.simulation.horizon_days = 4.0;
    cfg.simulation.total_steps = 4;
    // Treasury 0 triggers strictly positive multi-day sales; Treasury 1 liquidates 100% of its
    // 10 BTC on day 0 (-expm1(-1000.0) == 1.0) so closing btc_holdings == 0.0 exercises the exact
    // zero-collateral +0.0 mNAV/LTV branch across all 4 days.
    cfg.engine5_liquidity_cascade.corporate_treasuries[0].initial_mnav_multiple = 0.50;
    cfg.engine5_liquidity_cascade.corporate_treasuries[0].covenant_mnav_threshold = 0.70;
    cfg.engine5_liquidity_cascade.corporate_treasuries[0].liquidation_ltv_threshold = 0.10;
    cfg.engine5_liquidity_cascade.corporate_treasuries[0].forced_sale_rate_per_day = 0.05;
    let mut exhausted = cfg.engine5_liquidity_cascade.corporate_treasuries[0].clone();
    exhausted.entity_id = String::from("exhausted-treasury");
    exhausted.btc_holdings = 10.0;
    exhausted.secured_debt_usd = 10_000_000.0;
    exhausted.convertible_debt_usd = 0.0;
    exhausted.initial_corporate_cash_usd = 0.0;
    exhausted.secured_ltv_liquidation_threshold = 0.50;
    exhausted.forced_sale_rate_per_day = 1_000.0;
    cfg.engine5_liquidity_cascade
        .corporate_treasuries
        .push(exhausted);

    let windows = vec![HindcastSaleWindowSpec {
        entity_id: String::from("mstr-strategy"),
        start_date_utc: String::from("2026-02-22"),
        end_date_utc: String::from("2026-02-24"),
    }];
    let mut policy = default_test_policy(1, Some(1), windows);
    policy.exit_cascade_window_days = 2;

    let report = execute_synthetic_conditioned_hindcast(&cfg, &schedule, &policy)?;

    // Independently replay the single path step-by-step.
    let tol = conservation_policy();
    let mut state = CoupledPathState::from_scenario(&cfg)?;
    let mut prev_open_eq: Vec<f64> = vec![1.0; cfg.engine2_miners.cohorts.len()];
    let mut expected_sale_sum = 0.0_f64;
    let mut expected_etf = [0.0_f64; 4];
    let mut expected_basis = [0.0_f64; 4];
    let mut expected_spreads = [None; 4];

    for (d, slot) in schedule.iter().enumerate() {
        let rep = if slot.ai_market_open {
            let y = slot.observed_ai_log_return.ok_or("missing y")?;
            let (shocks, _) = sample_conditioned_window_substeps(
                &cfg.exogenous_factors,
                &cfg.simulation.master_seed,
                0,
                d as u64,
                1,
                24.0,
                y,
                sampling_policy(24, cfg.simulation.max_step_rng_words),
            )?;
            let win_open = state.stage0.ai_equity_factor;
            advance_coupled_precomputed_stage0_step_with_window_open(
                &cfg,
                &mut state,
                0,
                d as u64,
                &shocks[0],
                Some(win_open),
                &tol,
            )?
        } else {
            advance_coupled_closed_equity_step(&cfg, &mut state, 0, d as u64, &tol)?
        };
        expected_etf[d] = rep.stage5_engine5.q_etf_spot_btc;
        expected_basis[d] = rep.stage5_engine5.q_basis_btc;
        if d >= 1 {
            expected_sale_sum += rep.stage5_engine5.treasuries[0].btc_sold;
        }
        if slot.ai_market_open {
            let cur_eq: Vec<f64> = state
                .engine2_stage3
                .cohorts
                .iter()
                .map(|c| c.equity_index)
                .collect();
            let ai_r = libm::log(cur_eq[1] / prev_open_eq[1]);
            let pure_r = (libm::log(cur_eq[0] / prev_open_eq[0])
                + libm::log(cur_eq[2] / prev_open_eq[2])
                + libm::log(cur_eq[3] / prev_open_eq[3]))
                / 3.0;
            expected_spreads[d] = Some(ai_r - pure_r);
            prev_open_eq = cur_eq;
        }
        // Exhausted treasury 1 has closing btc_holdings == 0.0 -> exact +0.0 mNAV and LTVs.
        assert_eq!(state.engine5.corporate_treasuries[1].btc_holdings, 0.0);
        let t_out = &report.daily[d].corporate_treasuries[1];
        assert_eq!(t_out.gross_mnav.point_mean.to_bits(), 0.0_f64.to_bits());
        assert_eq!(t_out.net_ltv.point_mean.to_bits(), 0.0_f64.to_bits());
        assert_eq!(t_out.secured_ltv.point_mean.to_bits(), 0.0_f64.to_bits());
    }
    assert!(expected_sale_sum > 0.0, "expected nonzero window sales");

    for (d, exp_s) in expected_spreads.iter().enumerate() {
        let actual_s = report.daily[d]
            .open_session_equity_spread_log_return
            .map(|s| s.point_mean);
        assert_eq!(
            actual_s.map(f64::to_bits),
            exp_s.map(f64::to_bits),
            "spread mismatch on day {d}"
        );
    }
    assert_eq!(
        report.corporate_sale_windows[0]
            .btc_sold
            .point_mean
            .to_bits(),
        expected_sale_sum.to_bits()
    );
    assert_eq!(report.exit_cascade_months.len(), 2);
    assert_eq!(report.exit_cascade_trailing_remainder_days, 0);
    assert_eq!(
        report.exit_cascade_months[0]
            .combined_exit_btc
            .point_mean
            .to_bits(),
        ((expected_etf[0] + expected_etf[1]) + (expected_basis[0] + expected_basis[1])).to_bits()
    );
    assert_eq!(
        report.exit_cascade_months[1]
            .combined_exit_btc
            .point_mean
            .to_bits(),
        ((expected_etf[2] + expected_etf[3]) + (expected_basis[2] + expected_basis[3])).to_bits()
    );
    Ok(())
}

#[test]
fn later_substep_stage0_rng_budget_failure_reports_exact_step_index() -> TestResult {
    let verified = load_ex_ante_scenario()?;
    let mut cfg = verified.config.clone();
    cfg.simulation.time_step_hours = 6.0;
    cfg.simulation.final_step_hours = 6.0;
    cfg.simulation.horizon_days = 1.0;
    cfg.simulation.total_steps = 4;
    cfg.exogenous_factors.jump_intensity_per_year = 200.0;
    cfg.exogenous_factors.max_posterior_jump_count = 64;
    cfg.exogenous_factors.posterior_jump_tail_mass_tol = 1.0e-12;
    let one_day_schedule = vec![DailyAiConditioningSlot {
        date_utc: String::from("2026-02-18"),
        ai_market_open: true,
        observed_ai_log_return: Some(-0.08),
    }];

    // Find a deterministic master_seed where path 0 has some substep h > 0 whose Stage 0 RNG word
    // consumption strictly exceeds every earlier substep 0..h.
    let mut found: Option<([u8; 32], usize, u32)> = None;
    for seed_idx in 0..4_096_u32 {
        let mut seed = [0x3C_u8; 32];
        seed[..4].copy_from_slice(&seed_idx.to_le_bytes());
        let (shocks, _) = sample_conditioned_window_substeps(
            &cfg.exogenous_factors,
            &seed,
            0,
            0,
            4,
            6.0,
            -0.08,
            sampling_policy(4, 100_000),
        )?;
        let max_earlier = shocks[0].rng_words_consumed();
        for (h, shock) in shocks.iter().enumerate().skip(1) {
            let w = shock.rng_words_consumed();
            if w > max_earlier {
                let w_u32 = u32::try_from(w)?;
                found = Some((seed, h, w_u32));
                break;
            }
        }
        if found.is_some() {
            break;
        }
    }
    let (seed, target_h, words_h) =
        found.ok_or("could not find deterministic seed with later-substep peak RNG word count")?;
    assert!(target_h > 0);
    assert!(words_h > 1);

    cfg.simulation.master_seed = seed;
    cfg.simulation.seed_hex = encode_lower_hex(&seed);
    cfg.simulation.max_step_rng_words = words_h - 1;
    let policy = default_test_policy(1, Some(1), Vec::new());

    match execute_synthetic_conditioned_hindcast(&cfg, &one_day_schedule, &policy) {
        Err(HindcastError::PathSimulation {
            path_index: 0,
            step_index: Some(s_out),
            source:
                SimulationError::StepRngWordBudgetExceeded {
                    step_index: s_in, ..
                },
        }) => {
            assert_eq!(s_out, s_in);
            assert!(s_out > 0);
            assert_eq!(s_out, target_h as u64);
            Ok(())
        }
        other => Err(format!(
            "expected PathSimulation StepRngWordBudgetExceeded at substep {target_h}, got {other:?}"
        )
        .into()),
    }
}

#[test]
fn friday_inclusive_weekend_resets_monday_equity_spread_from_friday_close() -> TestResult {
    let verified = load_ex_ante_scenario()?;
    let t2 = load_verified_btc_spot_and_ai_index_daily(
        &repo_root(),
        EVAL_MANIFEST_PATH,
        &dataset_policy(),
    )?;
    let schedule =
        build_daily_ai_conditioning_schedule(&t2.daily_observations, "2026-02-20", "2026-02-23")?;
    assert_eq!(schedule.len(), 4);
    assert!(schedule[0].ai_market_open);
    assert!(!schedule[1].ai_market_open);
    assert!(!schedule[2].ai_market_open);
    assert!(schedule[3].ai_market_open);

    let mut cfg = verified.config.clone();
    cfg.simulation.time_step_hours = 24.0;
    cfg.simulation.final_step_hours = 24.0;
    cfg.simulation.horizon_days = 4.0;
    cfg.simulation.total_steps = 4;
    let policy = default_test_policy(1, Some(1), Vec::new());
    let report = execute_synthetic_conditioned_hindcast(&cfg, &schedule, &policy)?;

    let tol = conservation_policy();
    let mut state = CoupledPathState::from_scenario(&cfg)?;
    let init_eq: Vec<f64> = state
        .engine2_stage3
        .cohorts
        .iter()
        .map(|c| c.equity_index)
        .collect();
    let mut fri_close_eq: Vec<f64> = Vec::new();
    let mut sun_close_eq: Vec<f64> = Vec::new();
    let mut mon_close_eq: Vec<f64> = Vec::new();

    for (d, slot) in schedule.iter().enumerate() {
        if slot.ai_market_open {
            let y = slot.observed_ai_log_return.ok_or("missing y")?;
            let (shocks, _) = sample_conditioned_window_substeps(
                &cfg.exogenous_factors,
                &cfg.simulation.master_seed,
                0,
                d as u64,
                1,
                24.0,
                y,
                sampling_policy(24, cfg.simulation.max_step_rng_words),
            )?;
            let win_open = state.stage0.ai_equity_factor;
            advance_coupled_precomputed_stage0_step_with_window_open(
                &cfg,
                &mut state,
                0,
                d as u64,
                &shocks[0],
                Some(win_open),
                &tol,
            )?;
        } else {
            advance_coupled_closed_equity_step(&cfg, &mut state, 0, d as u64, &tol)?;
        }
        let cur_eq: Vec<f64> = state
            .engine2_stage3
            .cohorts
            .iter()
            .map(|c| c.equity_index)
            .collect();
        match d {
            0 => fri_close_eq = cur_eq,
            2 => sun_close_eq = cur_eq,
            3 => mon_close_eq = cur_eq,
            _ => {}
        }
    }

    let spread = |cur: &[f64], base: &[f64]| -> f64 {
        let ai_r = libm::log(cur[1] / base[1]);
        let pure_r = (libm::log(cur[0] / base[0])
            + libm::log(cur[2] / base[2])
            + libm::log(cur[3] / base[3]))
            / 3.0;
        ai_r - pure_r
    };

    let expected_fri = spread(&fri_close_eq, &init_eq);
    let expected_mon_from_fri = spread(&mon_close_eq, &fri_close_eq);
    let naive_mon_from_s0 = spread(&mon_close_eq, &init_eq);
    let naive_mon_from_sun = spread(&mon_close_eq, &sun_close_eq);

    assert_eq!(
        report.daily[0]
            .open_session_equity_spread_log_return
            .map(|s| s.point_mean.to_bits()),
        Some(expected_fri.to_bits())
    );
    assert!(
        report.daily[1]
            .open_session_equity_spread_log_return
            .is_none()
    );
    assert!(
        report.daily[2]
            .open_session_equity_spread_log_return
            .is_none()
    );
    assert_eq!(
        report.daily[3]
            .open_session_equity_spread_log_return
            .map(|s| s.point_mean.to_bits()),
        Some(expected_mon_from_fri.to_bits())
    );
    assert_ne!(
        expected_mon_from_fri.to_bits(),
        naive_mon_from_s0.to_bits(),
        "Monday spread must reset from Friday close, not S_0"
    );
    assert_ne!(
        expected_mon_from_fri.to_bits(),
        naive_mon_from_sun.to_bits(),
        "Monday spread must reset from Friday close, not Sunday close"
    );
    Ok(())
}

#[test]
fn ensemble_type7_asymmetric_weights_integer_ranks_and_signed_cancellation() -> TestResult {
    // Six observations give fractional zero-based ranks 0.25, 2.5 and 4.75.
    let mixed = EnsembleSummary::from_samples(&[17.0, -31.0, 9.0, 57.0, -7.0, -3.0], "mixed")?;
    assert_eq!(mixed.sample_count, 6);
    assert_eq!(mixed.point_mean, 7.0);
    assert_eq!(mixed.quantiles, [-25.0, 3.0, 47.0]);
    let squares: Vec<_> = (0..=20).rev().map(|n| f64::from(n * n)).collect();
    let ranks = EnsembleSummary::from_samples(&squares, "squares")?;
    assert_eq!(ranks.quantiles, [1.0, 100.0, 361.0]);
    for tiny in [f64::from_bits(5), -f64::from_bits(5)] {
        let values = [f64::MAX, tiny, -f64::MAX, -0.0, 0.0];
        let summary = EnsembleSummary::from_samples(&values, "residual")?;
        assert_eq!(summary.point_mean.to_bits(), (tiny / 5.0).to_bits());
        assert_eq!(summary.quantiles[1].to_bits(), 0);
    }
    Ok(())
}

fn short_hindcast_grid() -> Result<
    (
        powsec_core::scenario::ScenarioConfig,
        Vec<DailyAiConditioningSlot>,
    ),
    Box<dyn std::error::Error>,
> {
    let mut cfg = load_ex_ante_scenario()?.config;
    cfg.simulation.horizon_days = 5.0;
    cfg.simulation.time_step_hours = 6.0;
    cfg.simulation.final_step_hours = 6.0;
    cfg.simulation.total_steps = 20;
    let schedule = [Some(0.013), Some(-0.027), None, None, Some(0.004)]
        .into_iter()
        .enumerate()
        .map(|(i, observed_ai_log_return)| DailyAiConditioningSlot {
            date_utc: format!("2026-02-{}", 19 + i),
            ai_market_open: observed_ai_log_return.is_some(),
            observed_ai_log_return,
        })
        .collect();
    Ok((cfg, schedule))
}

#[test]
fn synthetic_grid_accepts_exact_step_and_retention_budgets_and_rejects_one_less() -> TestResult {
    let (mut cfg, schedule) = short_hindcast_grid()?;
    let mut p = default_test_policy(1, Some(3), Vec::new());
    p.max_retained_path_day_records = 15;
    p.max_substeps_per_day = 4;
    cfg.simulation.max_mc_step_evaluations = 60;
    let report = execute_synthetic_conditioned_hindcast(&cfg, &schedule, &p)?;
    assert_eq!(
        report.provenance.synthetic_schedule_sha256,
        "e7f6905fe583242593c0075312ff311ebbe98ecde612712116fee304f388a928"
    );
    assert_eq!(report.steps_per_day, 4);
    assert_eq!(report.total_steps_per_path, 20);
    assert_eq!(report.paths_executed, 3);
    assert_eq!(report.daily.len(), 5);
    for (records, steps, label) in [(14, 4, "retained path-day"), (15, 3, "steps_per_day")] {
        let mut bad = p.clone();
        bad.max_retained_path_day_records = records;
        bad.max_substeps_per_day = steps;
        assert!(
            matches!(execute_synthetic_conditioned_hindcast(&cfg, &schedule, &bad),
            Err(HindcastError::WorkMemoryBudgetExceeded { detail }) if detail.contains(label))
        );
    }
    cfg.simulation.max_mc_step_evaluations = 59;
    assert!(matches!(
        execute_synthetic_conditioned_hindcast(&cfg, &schedule, &p),
        Err(HindcastError::McStepBudgetExceeded {
            requested_step_evaluations: 60,
            max_mc_step_evaluations: 59,
        })
    ));
    Ok(())
}

#[test]
fn synthetic_grid_rejects_one_ulp_drift_in_each_duration() -> TestResult {
    let (mut cfg, schedule) = short_hindcast_grid()?;
    let p = default_test_policy(1, Some(1), Vec::new());
    for (dt, last, days) in [
        (6.0_f64.next_down(), 6.0, 5.0),
        (6.0, 6.0_f64.next_up(), 5.0),
        (6.0, 6.0, 5.0_f64.next_down()),
        (6.0, 6.0, 5.0_f64.next_up()),
    ] {
        cfg.simulation.time_step_hours = dt;
        cfg.simulation.final_step_hours = last;
        cfg.simulation.horizon_days = days;
        assert!(matches!(
            execute_synthetic_conditioned_hindcast(&cfg, &schedule, &p),
            Err(HindcastError::StepGridMismatch { .. })
        ));
    }
    Ok(())
}

fn february_sale(start: u8, end: u8) -> HindcastSaleWindowSpec {
    HindcastSaleWindowSpec {
        entity_id: "mstr-strategy".into(),
        start_date_utc: format!("2026-02-{start}"),
        end_date_utc: format!("2026-02-{end}"),
    }
}

#[test]
fn sale_windows_include_both_endpoints_but_exit_windows_drop_partial_tails() -> TestResult {
    let (mut cfg, schedule) = short_hindcast_grid()?;
    let treasury = &mut cfg.engine5_liquidity_cascade.corporate_treasuries[0];
    // Keep secured LTV above the trigger throughout the window, independent of cash proceeds.
    treasury.btc_holdings = 100.0;
    treasury.secured_debt_usd = 10_000_000.0;
    treasury.secured_ltv_liquidation_threshold = 0.5;
    treasury.forced_sale_rate_per_day = 0.05;
    let windows = vec![
        february_sale(19, 19),
        february_sale(23, 23),
        february_sale(19, 23),
    ];
    let mut p = default_test_policy(1, Some(1), windows);
    p.exit_cascade_window_days = 3;
    let report = execute_synthetic_conditioned_hindcast(&cfg, &schedule, &p)?;
    let sales: Vec<_> = report
        .daily
        .iter()
        .map(|d| d.corporate_treasuries[0].btc_sold.point_mean)
        .collect();
    assert!(sales.iter().all(|&s| s > 0.0));
    let totals = &report.corporate_sale_windows;
    assert_eq!(totals[0].btc_sold.point_mean, sales[0]);
    assert_eq!(totals[1].btc_sold.point_mean, sales[4]);
    assert_eq!(totals[2].btc_sold.point_mean, sales.iter().sum::<f64>());
    assert_eq!(report.exit_cascade_trailing_remainder_days, 2);
    assert_eq!(report.exit_cascade_months.len(), 1);
    let first = &report.exit_cascade_months[0];
    assert_eq!(first.start_date_utc, "2026-02-19");
    assert_eq!(first.end_date_utc, "2026-02-21");
    Ok(())
}

#[test]
fn sale_window_preflight_checks_each_bound_order_and_duplicate_identity() -> TestResult {
    let (cfg, schedule) = short_hindcast_grid()?;
    for (start, end, reason) in [
        (18, 23, "start_date_utc"),
        (19, 24, "end_date_utc"),
        (21, 20, " > "),
        (19, 23, "duplicate"),
        (29, 23, "invalid start"),
        (19, 29, "invalid end"),
    ] {
        let windows = vec![february_sale(19, 23), february_sale(start, end)];
        let p = default_test_policy(1, Some(1), windows);
        assert!(
            matches!(execute_synthetic_conditioned_hindcast(&cfg, &schedule, &p),
            Err(HindcastError::InvalidExecutionPolicy { detail }) if detail.contains(reason))
        );
    }
    Ok(())
}

#[test]
fn hindcast_errors_preserve_typed_causes_and_failed_step_identity() -> TestResult {
    use powsec_core::dataset::DatasetError;
    use powsec_core::legacy_matching::LegacyMatchingError;
    use std::error::Error;
    fn check<T: Error + 'static>(error: HindcastError, label: &str) -> TestResult {
        let source = error.source().ok_or("missing error source")?;
        assert!(source.is::<T>());
        assert_eq!(error.to_string(), format!("{label}: {source}"));
        Ok(())
    }
    check::<ScenarioError>(
        HindcastError::ExAnteCalibration(ScenarioError::InvalidLoaderPolicy),
        "ex-ante calibration verification failed",
    )?;
    check::<DatasetError>(
        HindcastError::Dataset(DatasetError::InvalidVerificationPolicy),
        "evaluation dataset verification failed",
    )?;
    check::<CadenceError>(
        HindcastError::Cadence(CadenceError::InvalidUtcDate { index: 3 }),
        "daily conditioning cadence error",
    )?;
    check::<LegacyMatchingError>(
        HindcastError::PriceBinGrid(LegacyMatchingError::NoMatchedPopulatedBins),
        "price-bin grid error",
    )?;
    check::<ScenarioError>(
        HindcastError::WindowPriorJumpTailExceedsTolerance {
            window_hours: 24.0,
            source: ScenarioError::InvalidLoaderPolicy,
        },
        "prior jump tail over 24h window exceeded tolerance",
    )?;
    for (step_index, label) in [
        (Some(9), "hindcast path 4 failed at step 9"),
        (None, "hindcast path 4 failed before step 0"),
    ] {
        check::<SimulationError>(
            HindcastError::PathSimulation {
                path_index: 4,
                step_index,
                source: SimulationError::StepBlockBudgetExceeded {
                    path_index: 4,
                    step_index: 9,
                    max_blocks_per_step: 32,
                },
            },
            label,
        )?;
    }
    assert!(HindcastError::ZeroPathsRequested.source().is_none());
    Ok(())
}

#[test]
fn schedule_loader_rejects_impossible_dates_before_opening_the_manifest() {
    let load = |origin, end| {
        load_verified_regime2_conditioning_schedule(
            &repo_root(),
            "absent.json",
            &dataset_policy(),
            origin,
            end,
        )
    };
    for (origin, end, reason) in [
        (CUTOFF_UTC, "2026-02-29", "invalid end_date_utc"),
        (
            "2100-02-29T23:59:59Z",
            "2100-03-01",
            "expected_origin_cutoff_utc",
        ),
        (
            "2024-02-29T23:59:59Z",
            "2024-02-29",
            "derived start_date_utc `2024-03-01`",
        ),
        (
            "2026-12-31T23:59:59Z",
            "2026-12-31",
            "derived start_date_utc `2027-01-01`",
        ),
    ] {
        assert!(
            matches!(load(origin,end),Err(HindcastError::InvalidConditioningSchedule{detail}) if detail.contains(reason)),
            "{origin} / {end}"
        );
    }
    assert!(matches!(
        load("2000-02-29T23:59:59Z", "2000-03-01"),
        Err(HindcastError::Dataset(_))
    ));
}

#[test]
fn synthetic_schedule_identifies_each_bad_slot_before_running_paths() -> TestResult {
    let (cfg, schedule) = short_hindcast_grid()?;
    let p = default_test_policy(1, Some(1), Vec::new());
    for (i, value, reason) in [
        (1, None, "is missing"),
        (1, Some(f64::NAN), "non-finite"),
        (2, Some(0.0), "must not carry"),
    ] {
        let mut bad = schedule.clone();
        bad[i].observed_ai_log_return = value;
        assert!(
            matches!(execute_synthetic_conditioned_hindcast(&cfg,&bad,&p),Err(HindcastError::InvalidConditioningSchedule{detail}) if detail.contains(reason) && detail.contains(&format!("slot {i}")) && detail.contains(&bad[i].date_utc))
        );
    }
    for (date, expected) in [
        ("2026-02-29", CadenceError::InvalidUtcDate { index: 4 }),
        (
            "2026-02-22",
            CadenceError::NonIncreasingUtcDate { index: 4 },
        ),
        (
            "2026-02-25",
            CadenceError::CalendarDayGap {
                index: 4,
                missing_days: 2,
            },
        ),
    ] {
        let mut bad = schedule.clone();
        bad[4].date_utc = date.into();
        assert!(
            matches!(execute_synthetic_conditioned_hindcast(&cfg,&bad,&p),Err(HindcastError::Cadence(error)) if error==expected)
        );
    }
    Ok(())
}

#[test]
fn keyed_forecast_projects_mean_and_all_three_quantiles_without_rounding() -> TestResult {
    let summary = EnsembleSummary::from_samples(&[8.0, 4.0, 32.0, 16.0, 2.0], "price")?;
    let forecast = summary.to_keyed_forecast("close");
    assert_eq!(forecast.key, "close");
    assert_eq!(forecast.point, 12.4);
    assert_eq!(forecast.quantiles, summary.quantiles);
    assert_eq!(forecast.quantiles[1], 8.0);
    assert!(forecast.quantiles[0] < 4.0 && forecast.quantiles[2] > 16.0);
    Ok(())
}
