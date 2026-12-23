// Contract source: concept/CONCEPT.md
//! Gate `M3.3` Slice `3b` integration suite for operational early-warning indicator validation
//! (`powsec_core::early_warning`, `CONCEPT.md` §§2.3, 2.5, 2.7, 4.1–4.2; `PSM-REQ-001`,
//! `PSM-REQ-002`, `PSM-REQ-004`, `PSM-REQ-005`, `PSM-REQ-007`, `PSM-REQ-008`).

use std::collections::{BTreeMap, BTreeSet};
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicU64, Ordering};

static TEMP_DIR_COUNTER: AtomicU64 = AtomicU64::new(0);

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

use powsec_core::consensus::{
    Bip54TimewarpPolicy, Bip110DeploymentParams, ConsensusReplayVerificationPolicy,
    PowConsensusParams,
};
use powsec_core::dataset::{
    CmeObservationStatus, DatasetVerificationPolicy, load_verified_treasury_sale_windows,
    verify_dataset_manifest_file,
};
use powsec_core::early_warning::{
    EarlyWarningError, EarlyWarningPolicy, evaluate_early_warning_indicators,
};
use powsec_core::hindcast::{
    HindcastExecutionPolicy, HindcastSaleWindowSpec, Regime2ExperimentBoundary,
    Regime2HindcastReport, execute_regime2_hindcast, load_verified_regime2_conditioning_schedule,
};
use powsec_core::inference::StationaryBootstrap;
use powsec_core::legacy_matching::PriceBinGridPolicy;
use powsec_core::orchestrator::ConservationTolerancePolicy;
use powsec_core::scenario::{ScenarioLoaderPolicy, VerifiedScenario, load_verified_scenario_file};

const EX_ANTE_SCENARIO_PATH: &str = "configuration/ex-ante-bitcoin-20260217.json";
const EVAL_MANIFEST_PATH: &str = "data/empirical-m3-eval-20261206-r2-manifest.json";
const CFTC_MANIFEST_PATH: &str = "data/empirical-cftc-cot-m3-eval-20261206-manifest.json";
const CUTOFF_UTC: &str = "2026-02-17T23:59:59Z";
const EVAL_AS_OF_UTC: &str = "2026-12-06T23:59:59Z";
const HINDCAST_START_DATE: &str = "2026-02-18";
const HINDCAST_END_DATE: &str = "2026-12-06";
const MAX_WORKSPACE_BYTES: usize = 64 * 1024 * 1024;

type TestResult = Result<(), Box<dyn std::error::Error>>;

fn repo_root() -> Result<PathBuf, Box<dyn std::error::Error>> {
    Ok(Path::new(env!("CARGO_MANIFEST_DIR"))
        .join("../../..")
        .canonicalize()?)
}

fn dataset_policy() -> DatasetVerificationPolicy {
    DatasetVerificationPolicy {
        max_json_depth: 32,
        signaling_share_abs_tol: 1.0e-6,
    }
}

fn load_base_fixture(
    root: &Path,
    rayon_threads: usize,
) -> Result<
    (
        VerifiedScenario,
        HindcastExecutionPolicy,
        Regime2HindcastReport,
    ),
    Box<dyn std::error::Error>,
> {
    let dp = dataset_policy();
    let loader_policy = ScenarioLoaderPolicy {
        schema_rel_path: String::from("configuration/scenario.schema.json"),
        dataset_policy: dp,
    };
    let verified = load_verified_scenario_file(root, EX_ANTE_SCENARIO_PATH, &loader_policy)?;
    let eval_manifest = verify_dataset_manifest_file(root, EVAL_MANIFEST_PATH, &dp)?;
    let sales = load_verified_treasury_sale_windows(root, EVAL_MANIFEST_PATH, &dp)?;
    let windows: Vec<HindcastSaleWindowSpec> = sales
        .iter()
        .filter(|s| {
            s.observation.key.issuer_cik == "0001050446"
                && s.observation.key.start_date_utc.as_str() >= HINDCAST_START_DATE
                && s.observation.key.end_date_utc.as_str() <= HINDCAST_END_DATE
        })
        .map(|s| HindcastSaleWindowSpec {
            entity_id: String::from("mstr-strategy"),
            start_date_utc: s.observation.key.start_date_utc.clone(),
            end_date_utc: s.observation.key.end_date_utc.clone(),
        })
        .collect();

    let hindcast_policy = HindcastExecutionPolicy {
        rayon_threads,
        override_paths: Some(16),
        policy_sha256: None,
        max_calibration_cutoff_utc: String::from(CUTOFF_UTC),
        expected_experiment_boundary: Some(Regime2ExperimentBoundary {
            expected_calibration_manifest_sha256: verified.dataset_manifest.manifest_sha256.clone(),
            expected_evaluation_manifest_sha256: eval_manifest.manifest_sha256,
            expected_origin_cutoff_utc: String::from(CUTOFF_UTC),
            expected_start_date_utc: String::from(HINDCAST_START_DATE),
            expected_end_date_utc: String::from(HINDCAST_END_DATE),
        }),
        max_substeps_per_day: 24,
        max_completed_epochs_per_path: 128,
        max_retained_path_day_records: 100_000,
        max_workspace_bytes: MAX_WORKSPACE_BYTES,
        conservation_policy: ConservationTolerancePolicy {
            btc_abs_tol: 1.0e-7,
            btc_rel_tol: 1.0e-10,
            usd_abs_tol: 1.0e-2,
            usd_rel_tol: 1.0e-10,
        },
        ai_pivot_cohort_indices: vec![1],
        pure_play_cohort_indices: vec![0, 2, 3],
        corporate_sale_windows: windows,
        price_bin_grid_policy: PriceBinGridPolicy {
            lower_bound_usd: 20_000.0,
            bin_width_usd: 5_000.0,
            bin_count: 16,
        },
        exit_cascade_window_days: 30,
    };
    let schedule = load_verified_regime2_conditioning_schedule(
        root,
        EVAL_MANIFEST_PATH,
        &dp,
        CUTOFF_UTC,
        HINDCAST_END_DATE,
    )?;
    let report = execute_regime2_hindcast(&verified, &schedule, &hindcast_policy)?;
    Ok((verified, hindcast_policy, report))
}

fn early_warning_policy() -> EarlyWarningPolicy {
    let mut ciks = BTreeMap::new();
    ciks.insert(String::from("mstr-strategy"), String::from("0001050446"));
    EarlyWarningPolicy {
        evaluation_manifest_rel_path: String::from(EVAL_MANIFEST_PATH),
        cftc_cot_manifest_rel_path: String::from(CFTC_MANIFEST_PATH),
        evaluation_as_of_utc: String::from(EVAL_AS_OF_UTC),
        consensus_replay_policy: ConsensusReplayVerificationPolicy {
            dataset_policy: dataset_policy(),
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
            replications: 128,
            seed: [42_u8; 32],
        },
    }
}

#[test]
fn full_292_day_empirical_early_warning_evaluation() -> TestResult {
    let root = repo_root()?;
    let (scenario1, hc_policy1, hc1) = load_base_fixture(&root, 1)?;
    let (scenario2, hc_policy2, hc2) = load_base_fixture(&root, 2)?;
    let policy = early_warning_policy();

    let report1 = evaluate_early_warning_indicators(&root, &scenario1, &hc_policy1, &hc1, &policy)?;
    let report2 = evaluate_early_warning_indicators(&root, &scenario2, &hc_policy2, &hc2, &policy)?;
    report1.verify_seal()?;
    report2.verify_seal()?;
    assert_eq!(report1.seal_sha256().len(), 64);
    assert_eq!(
        report1.effective_policy_sha256,
        policy.effective_policy_sha256()
    );
    assert_eq!(
        report1.hindcast_effective_policy_sha256,
        hc_policy1.effective_policy_sha256()
    );
    assert_eq!(report1.seal_sha256(), report2.seal_sha256());
    assert_eq!(report1.start_date_utc, HINDCAST_START_DATE);
    assert_eq!(report1.end_date_utc, HINDCAST_END_DATE);
    assert_eq!(
        report1.pillar1_hashprice_compression.daily_records.len(),
        292
    );

    // Pillar 1: exact cohort breakeven ladder & December 2026 compression.
    let ladder = &report1.pillar1_hashprice_compression.cohort_ladder;
    assert_eq!(ladder.len(), 4);
    let expected_cutoffs = [20.856, 22.2144, 23.4624, 39.168];
    for (profile, expected) in ladder.iter().zip(expected_cutoffs.iter()) {
        assert!(
            (profile.marginal_cutoff_usd_per_ph_day - expected).abs() < 1.0e-9,
            "cohort `{}` cutoff {} != {expected}",
            profile.cohort_id,
            profile.marginal_cutoff_usd_per_ph_day
        );
    }
    assert!(ladder[0].marginal_cutoff_usd_per_ph_day < ladder[1].marginal_cutoff_usd_per_ph_day);
    assert!(ladder[1].marginal_cutoff_usd_per_ph_day < ladder[2].marginal_cutoff_usd_per_ph_day);
    assert!(ladder[2].marginal_cutoff_usd_per_ph_day < ladder[3].marginal_cutoff_usd_per_ph_day);

    let p1 = &report1.pillar1_hashprice_compression;
    assert_eq!(p1.late_after_day_close_count, 0);
    assert_eq!(p1.min_observed_hashprice_date_utc, "2026-12-05");
    assert!(
        (p1.min_observed_equilibrium_hashprice_usd_per_ph_day - 19.10).abs() < 0.05,
        "unexpected min hashprice: {}",
        p1.min_observed_equilibrium_hashprice_usd_per_ph_day
    );
    for date in ["2026-12-04", "2026-12-05", "2026-12-06"] {
        let rec = p1
            .daily_records
            .iter()
            .find(|r| r.date_utc == date)
            .ok_or_else(|| format!("missing Pillar 1 record for {date}"))?;
        assert!(
            (rec.observed_sub_marginal_fleet_share - 1.0).abs() < 1.0e-12,
            "expected full-fleet sub-marginal share on {date}, got {}",
            rec.observed_sub_marginal_fleet_share
        );
    }

    // Pillar 2: all 21 completed post-cutoff epochs (464..=484) replayed; epoch 485 is still open
    // at 2026-12-06T23:46:05Z (22 post-cutoff epochs total). Epochs 472 & 483 dilated & warned pre-close.
    let p2 = &report1.pillar2_epoch_dilation_and_attack;
    assert_eq!(report1.canonical_report_digest(), report1.seal_sha256());
    assert_eq!(p1.daily_records.len(), p2.daily_records.len());
    for (compression, attack) in p1.daily_records.iter().zip(&p2.daily_records) {
        assert_eq!(compression.date_utc, attack.date_utc);
        let phi = attack
            .observed_active_hashrate_ehs
            .map(|h| h / compression.equilibrium_hashrate_ehs);
        assert_eq!(compression.observed_active_to_equilibrium_phi, phi);
        assert_eq!(attack.active_to_equilibrium_phi, phi);
        assert_eq!(
            compression.retreat_stress_event,
            phi.is_none_or(|p| p <= policy.hashrate_retreat_phi_threshold)
        );
        assert_eq!(
            attack.dilation_warning_active,
            phi.is_none_or(|p| p <= policy.daily_phi_dilation_warning_threshold)
        );
        let hp = compression.observed_equilibrium_hashprice_usd_per_ph_day;
        let share: f64 = ladder
            .iter()
            .filter(|c| c.marginal_cutoff_usd_per_ph_day > hp)
            .map(|c| c.installed_fleet_share)
            .sum();
        assert!((share - compression.observed_sub_marginal_fleet_share).abs() < 1e-12);
        assert_eq!(
            compression.warning_active,
            compression.observed_sub_marginal_fleet_share
                >= policy.min_sub_marginal_fleet_share_warning
        );
        assert_eq!(
            compression.lowest_cutoff_headroom_ratio,
            hp / ladder[0].marginal_cutoff_usd_per_ph_day
        );
    }
    for (idx, epoch) in p2.completed_epoch_windows.iter().enumerate() {
        assert_eq!(epoch.post_cutoff_ordinal, idx + 1);
        assert_eq!(
            epoch.dilation_ratio,
            epoch.realized_duration_seconds as f64 / p2.nominal_epoch_seconds
        );
        assert_eq!(
            epoch.difficulty_retarget_ratio,
            epoch.next_difficulty / epoch.difficulty
        );
        assert_eq!(
            epoch.is_downward_retarget,
            epoch.difficulty_retarget_ratio < 1.0
        );
        assert_eq!(
            epoch.is_dilated_epoch_event,
            epoch.dilation_ratio >= policy.epoch_dilation_event_threshold
        );
    }
    assert_eq!(p2.late_after_day_close_count, 0);
    assert_eq!(p2.completed_epoch_windows.len(), 21);
    for (idx, approx_dilation) in [(472_u32, 1.1127_f64), (483_u32, 1.1012_f64)] {
        let ep = p2
            .completed_epoch_windows
            .iter()
            .find(|e| e.epoch_index == idx)
            .ok_or_else(|| format!("missing epoch {idx}"))?;
        assert!(
            (ep.dilation_ratio - approx_dilation).abs() < 1.0e-3,
            "epoch {idx} dilation {} != ~{approx_dilation}",
            ep.dilation_ratio
        );
        assert!(ep.is_dilated_epoch_event);
        assert!(ep.is_downward_retarget);
        assert!(ep.preceded_by_daily_dilation_warning);
        assert!(ep.earliest_warning_lead_seconds.is_some_and(|s| s > 0));
    }

    // Pillar 3 ETF: 202 open NYSE sessions, 90 closed days preserved as None.
    let etf = &report1.pillar3_cascade_triggers.etf_channel;
    assert_eq!(etf.open_nyse_sessions, 202);
    assert_eq!(etf.closed_nyse_days, 90);
    assert_eq!(etf.late_after_day_close_count, 0);
    assert_eq!(etf.momentum_window_days, 10);
    assert_eq!(etf.warmup_days_verified, 10);
    assert!(
        etf.daily_records
            .iter()
            .filter(|r| !r.nyse_market_open)
            .all(|r| r.etf_net_flow_btc.is_none()
                && r.net_outflow_event.is_none()
                && r.acute_outflow_event.is_none())
    );
    assert!(
        etf.hindcast_etf_redemption_comparison
            .quantile_scores
            .is_some()
    );
    assert!(
        etf.hindcast_etf_redemption_comparison
            .newey_west_mse_se
            .is_some()
    );

    // Pillar 3 CME: 193 observed, 9 unarchived expiry rolls, 90 closed days preserved as None.
    let cme = &report1.pillar3_cascade_triggers.cme_basis_channel;
    assert!(!cme.daily_unwind_disclosure_available);
    assert_eq!(cme.observed_cme_sessions, 193);
    assert_eq!(cme.unarchived_expiry_roll_sessions, 9);
    assert_eq!(cme.closed_cme_days, 90);
    assert_eq!(cme.late_after_day_close_count, 0);
    assert_eq!(cme.excluded_unobserved_pre_intervals, 0);
    assert_eq!(cme.excluded_unobserved_nowcast_intervals, 0);
    assert_eq!(cme.cftc_intervals.len(), 41);
    let pre_cls = &cme.pre_interval_contraction_classification;
    assert_eq!(
        (
            pre_cls.sample_count,
            pre_cls.true_positives,
            pre_cls.false_positives,
            pre_cls.false_negatives,
            pre_cls.true_negatives,
        ),
        (41, 17, 15, 5, 4)
    );
    let now_cls = &cme.in_interval_nowcast_contraction_classification;
    assert_eq!(
        (
            now_cls.sample_count,
            now_cls.true_positives,
            now_cls.false_positives,
            now_cls.false_negatives,
            now_cls.true_negatives,
        ),
        (41, 19, 13, 3, 6)
    );
    let rho = cme
        .shortfall_vs_unwind_spearman
        .ok_or("missing shortfall_vs_unwind_spearman")?;
    assert!(
        (rho - 0.532_017).abs() < 1.0e-5,
        "unexpected CFTC shortfall vs unwind Spearman: {rho}"
    );
    assert!(
        cme.daily_records
            .iter()
            .filter(|r| r.observation_status != CmeObservationStatus::Observed)
            .all(|r| r.cme_annualized_basis_pct.is_none()
                && r.hurdle_breach_active.is_none()
                && r.hurdle_breach_active_at_day_close.is_none()
                && r.hurdle_shortfall_annual_pct.is_none())
    );
    assert!(cme.hindcast_basis_comparison.newey_west_mse_se.is_none());

    // Pillar 3 Corporate Treasury: 5 Form 8-K windows totaling 6,948 BTC.
    let corp = &report1.pillar3_cascade_triggers.corporate_treasury_channel;
    assert_eq!(corp.entities.len(), 1);
    let mstr = &corp.entities[0];
    assert_eq!(mstr.entity_id, "mstr-strategy");
    assert_eq!(mstr.open_equity_sessions, 202);
    assert_eq!(mstr.closed_equity_days, 90);
    assert_eq!(mstr.observed_gross_mnav_open_sessions, 202);
    assert_eq!(mstr.missing_open_session_gross_mnav_count, 0);
    assert_eq!(mstr.late_after_day_close_count, 0);
    assert_eq!(mstr.daily_sale_disclosures_present_count, 0);
    assert_eq!(mstr.disclosed_windows_count, 5);
    assert!((mstr.total_disclosed_btc_sold - 6_948.0).abs() < 1.0e-9);
    assert_eq!(mstr.covenant_warned_windows_count, 4);
    assert!((mstr.covenant_warned_btc_sold - 6_916.0).abs() < 1.0e-9);
    let cov_vol_recall = mstr
        .covenant_volume_weighted_recall
        .ok_or("missing covenant_volume_weighted_recall")?;
    assert!((cov_vol_recall - (6_916.0 / 6_948.0)).abs() < 1.0e-12);
    assert_eq!(mstr.parity_warned_windows_count, 5);
    assert!((mstr.parity_volume_weighted_recall.unwrap_or(0.0) - 1.0).abs() < 1.0e-12);
    assert_eq!(mstr.conjunctive_ltv_warned_windows_count, 0);
    assert!(mstr.max_observed_net_ltv.is_some_and(|l| l < 0.65));

    // MSCI 2026-11-11 deletion causal visibility check.
    let find_day = |date: &str| {
        mstr.daily_records
            .iter()
            .find(|r| r.date_utc == date)
            .ok_or_else(|| format!("missing treasury record for {date}"))
    };
    let nov10 = find_day("2026-11-10")?;
    assert!(!nov10.pending_approved_deletion);
    assert!(!nov10.effective_approved_deletion);
    assert_eq!(nov10.max_known_assumed_passive_outflow_usd, None);

    for rec in mstr
        .daily_records
        .iter()
        .filter(|r| r.date_utc.as_str() >= "2026-11-12" && r.date_utc.as_str() <= "2026-11-29")
    {
        assert!(
            rec.pending_approved_deletion && !rec.effective_approved_deletion,
            "expected pending deletion on {}",
            rec.date_utc
        );
        assert_eq!(
            rec.max_known_assumed_passive_outflow_usd,
            Some(2_800_000_000.0)
        );
    }
    let nov30 = find_day("2026-11-30")?;
    assert!(!nov30.pending_approved_deletion);
    assert!(nov30.effective_approved_deletion);
    assert_eq!(
        nov30.max_known_assumed_passive_outflow_usd,
        Some(2_800_000_000.0)
    );

    // Composite exact counts & contingency matrices.
    let comp = &report1.composite;
    assert_eq!(comp.multi_pillar_warning_days, 26);
    assert_eq!(comp.acute_btc_drop_days, 12);
    assert_eq!(
        (
            comp.coincident_classification.true_positives,
            comp.coincident_classification.false_positives,
            comp.coincident_classification.false_negatives,
            comp.coincident_classification.true_negatives,
        ),
        (5, 21, 7, 259)
    );
    let comp_fwd = &comp.forward_horizon_evaluation.classification;
    assert_eq!(
        (
            comp_fwd.true_positives,
            comp_fwd.false_positives,
            comp_fwd.false_negatives,
            comp_fwd.true_negatives,
        ),
        (6, 18, 32, 231)
    );
    assert_eq!(comp.episode_onset_lead.warned_onsets, 4);
    assert_eq!(comp.episode_onset_lead.verifiable_post_origin_onsets, 8);

    // Tamper detection across report fields.
    let mut tampered = report1.clone();
    tampered.pillar1_hashprice_compression.warning_days_count += 1;
    assert!(matches!(
        tampered.verify_seal(),
        Err(EarlyWarningError::TamperedReport { .. })
    ));

    let mut tampered2 = report1.clone();
    tampered2.composite.multi_pillar_warning_days += 1;
    assert!(matches!(
        tampered2.verify_seal(),
        Err(EarlyWarningError::TamperedReport { .. })
    ));

    // Print empirical receipt summary for inspection (--nocapture).
    eprintln!("=== M3.3 Slice 3b Empirical Early-Warning Summary ===");
    eprintln!("seal_sha256: {}", report1.seal_sha256());
    eprintln!(
        "P1: min_hp={:.6} ({}), max_sub_share={:.4}, warn_days={}, retreat_days={}, fwd_hk={:?}, onset={}/{}, hc_rmse={:.4}, spearman={:?}, nw_se={:?}, bs_se={:?}",
        p1.min_observed_equilibrium_hashprice_usd_per_ph_day,
        p1.min_observed_hashprice_date_utc,
        p1.max_observed_sub_marginal_fleet_share,
        p1.warning_days_count,
        p1.retreat_event_days_count,
        p1.forward_horizon_evaluation
            .classification
            .hanssen_kuipers_skill_score,
        p1.episode_onset_lead.warned_onsets,
        p1.episode_onset_lead.verifiable_post_origin_onsets,
        p1.hindcast_hashprice_comparison
            .point_rmse
            .ok_or("expected nonempty Pillar 1 hashprice RMSE")?,
        p1.hindcast_hashprice_comparison.spearman_rank_agreement,
        p1.hindcast_hashprice_comparison.newey_west_mse_se,
        p1.hindcast_hashprice_comparison.stationary_bootstrap_mse_se,
    );
    eprintln!(
        "P2: epochs={}, dilated={}, downward={}, max_barrier_discount={:.4} ({}), dil_cls=TP{}/FP{}/FN{}/TN{}, down_cls=TP{}/FP{}/FN{}/TN{}, hc_ep_spearman={:?}",
        p2.completed_epoch_windows.len(),
        p2.dilated_epochs_count,
        p2.downward_retarget_epochs_count,
        p2.max_transient_attack_barrier_discount,
        p2.max_transient_discount_date_utc,
        p2.epoch_dilation_warning_classification.true_positives,
        p2.epoch_dilation_warning_classification.false_positives,
        p2.epoch_dilation_warning_classification.false_negatives,
        p2.epoch_dilation_warning_classification.true_negatives,
        p2.downward_retarget_warning_classification.true_positives,
        p2.downward_retarget_warning_classification.false_positives,
        p2.downward_retarget_warning_classification.false_negatives,
        p2.downward_retarget_warning_classification.true_negatives,
        p2.hindcast_epoch_duration_spearman,
    );
    eprintln!(
        "P3-ETF: open={}, closed={}, acute_cls=TP{}/FP{}/FN{}/TN{}, fwd_recall={:?}, onset={}/{}, hc_rmse={:.4}, nw_se={:?}",
        etf.open_nyse_sessions,
        etf.closed_nyse_days,
        etf.coincident_acute_outflow_classification.true_positives,
        etf.coincident_acute_outflow_classification.false_positives,
        etf.coincident_acute_outflow_classification.false_negatives,
        etf.coincident_acute_outflow_classification.true_negatives,
        etf.forward_session_acute_outflow_evaluation
            .classification
            .hit_rate_recall,
        etf.acute_outflow_onset_lead.warned_onsets,
        etf.acute_outflow_onset_lead.verifiable_post_origin_onsets,
        etf.hindcast_etf_redemption_comparison
            .point_rmse
            .ok_or("expected nonempty ETF redemption RMSE")?,
        etf.hindcast_etf_redemption_comparison.newey_west_mse_se,
    );
    eprintln!(
        "P3-CME: obs={}, roll={}, closed={}, cftc_intervals={}, pre_cls=TP{}/FP{}/FN{}/TN{}, in_cls=TP{}/FP{}/FN{}/TN{}, spearman={:?}, hc_rmse={:.4}",
        cme.observed_cme_sessions,
        cme.unarchived_expiry_roll_sessions,
        cme.closed_cme_days,
        cme.cftc_intervals.len(),
        cme.pre_interval_contraction_classification.true_positives,
        cme.pre_interval_contraction_classification.false_positives,
        cme.pre_interval_contraction_classification.false_negatives,
        cme.pre_interval_contraction_classification.true_negatives,
        cme.in_interval_nowcast_contraction_classification
            .true_positives,
        cme.in_interval_nowcast_contraction_classification
            .false_positives,
        cme.in_interval_nowcast_contraction_classification
            .false_negatives,
        cme.in_interval_nowcast_contraction_classification
            .true_negatives,
        cme.shortfall_vs_unwind_spearman,
        cme.hindcast_basis_comparison
            .point_rmse
            .ok_or("expected nonempty CME basis RMSE")?,
    );
    eprintln!(
        "P3-CORP: windows={}, btc_sold={:.1}, cov_warn={}/{} ({:.4}%), par_warn={}/{}, conj={}, min_mnav={:?} ({:?}), max_ltv={:?} ({:?}), hc_mnav_rmse={:.4}",
        mstr.disclosed_windows_count,
        mstr.total_disclosed_btc_sold,
        mstr.covenant_warned_windows_count,
        mstr.disclosed_windows_count,
        cov_vol_recall * 100.0,
        mstr.parity_warned_windows_count,
        mstr.disclosed_windows_count,
        mstr.conjunctive_ltv_warned_windows_count,
        mstr.min_observed_gross_mnav,
        mstr.min_observed_gross_mnav_date_utc,
        mstr.max_observed_net_ltv,
        mstr.max_observed_net_ltv_date_utc,
        mstr.hindcast_gross_mnav_comparison
            .point_rmse
            .ok_or("expected nonempty corporate mNAV RMSE")?,
    );
    eprintln!(
        "COMP: warn_days={}, drop_days={}, coin=TP{}/FP{}/FN{}/TN{}, fwd_hk={:?}, onset={}/{}",
        report1.composite.multi_pillar_warning_days,
        report1.composite.acute_btc_drop_days,
        report1.composite.coincident_classification.true_positives,
        report1.composite.coincident_classification.false_positives,
        report1.composite.coincident_classification.false_negatives,
        report1.composite.coincident_classification.true_negatives,
        report1
            .composite
            .forward_horizon_evaluation
            .classification
            .hanssen_kuipers_skill_score,
        report1.composite.episode_onset_lead.warned_onsets,
        report1
            .composite
            .episode_onset_lead
            .verifiable_post_origin_onsets,
    );
    Ok(())
}

#[test]
fn negative_provenance_causal_and_cik_checks() -> TestResult {
    let root = repo_root()?;
    let (scenario, hc_policy, hc) = load_base_fixture(&root, 1)?;
    let base_policy = early_warning_policy();

    // 1. Causal boundary: evaluation_as_of_utc past manifest cutoff.
    let mut bad_as_of = base_policy.clone();
    bad_as_of.evaluation_as_of_utc = String::from("2026-12-07T00:00:00Z");
    assert!(matches!(
        evaluate_early_warning_indicators(&root, &scenario, &hc_policy, &hc, &bad_as_of),
        Err(EarlyWarningError::CausalBoundaryViolation { .. })
    ));

    // 2. Causal boundary: evaluation_as_of_utc <= origin_cutoff_utc.
    let mut pre_cutoff = base_policy.clone();
    pre_cutoff.evaluation_as_of_utc = String::from(CUTOFF_UTC);
    assert!(matches!(
        evaluate_early_warning_indicators(&root, &scenario, &hc_policy, &hc, &pre_cutoff),
        Err(EarlyWarningError::CausalBoundaryViolation { .. })
    ));

    // 3. Mismatched corporate treasury CIK.
    let mut bad_cik = base_policy.clone();
    bad_cik
        .corporate_treasury_cik_by_entity_id
        .insert(String::from("mstr-strategy"), String::from("0000000001"));
    assert!(matches!(
        evaluate_early_warning_indicators(&root, &scenario, &hc_policy, &hc, &bad_cik),
        Err(EarlyWarningError::TreasuryEntityCikMismatch { .. })
    ));

    // 4. Missing corporate treasury CIK mapping.
    let mut missing_cik = base_policy.clone();
    missing_cik.corporate_treasury_cik_by_entity_id.clear();
    assert!(matches!(
        evaluate_early_warning_indicators(&root, &scenario, &hc_policy, &hc, &missing_cik),
        Err(EarlyWarningError::TreasuryEntityCikMismatch { .. })
    ));

    // 5. Extra unconfigured treasury entity CIK mapping.
    let mut extra_cik = base_policy.clone();
    extra_cik
        .corporate_treasury_cik_by_entity_id
        .insert(String::from("unknown-entity"), String::from("0000000002"));
    assert!(matches!(
        evaluate_early_warning_indicators(&root, &scenario, &hc_policy, &hc, &extra_cik),
        Err(EarlyWarningError::TreasuryEntityCikMismatch { .. })
    ));

    let reject_header = |label: &str, change: fn(&mut Regime2HindcastReport)| {
        let mut bad = hc.clone();
        change(&mut bad);
        let result =
            evaluate_early_warning_indicators(&root, &scenario, &hc_policy, &bad, &base_policy);
        assert!(
            matches!(result,Err(EarlyWarningError::TamperedProvenance{detail}) if detail.contains(label)),
            "{label}"
        );
    };
    reject_header("RunProvenance", |h| h.provenance.seed_hex = "f".repeat(64));
    reject_header("paths_executed", |h| h.paths_executed += 1);
    reject_header("effective_policy_sha256", |h| {
        h.effective_policy_sha256 = "f".repeat(64)
    });
    reject_header("evaluation_manifest_sha256", |h| {
        h.conditioning_provenance.evaluation_manifest_sha256 = "f".repeat(64)
    });
    reject_header("rebuilt conditioning schedule", |h| {
        h.conditioning_provenance.schedule_sha256 = "f".repeat(64)
    });
    reject_header("failed to rebuild", |h| {
        h.conditioning_provenance.end_date_utc = "2026-02-29".into()
    });
    let mut shifted = hc_policy.clone();
    shifted
        .expected_experiment_boundary
        .as_mut()
        .ok_or("missing fixture boundary")?
        .expected_start_date_utc = "2026-02-19".into();
    let mut rebound = hc.clone();
    rebound.effective_policy_sha256 = shifted.effective_policy_sha256();
    assert!(
        matches!(evaluate_early_warning_indicators(&root,&scenario,&shifted,&rebound,&base_policy),Err(EarlyWarningError::TamperedProvenance{detail}) if detail.contains("expected_experiment_boundary"))
    );

    // 6. Tampered hindcast scenario_id.
    let mut bad_hc = hc.clone();
    bad_hc.scenario_id = String::from("tampered-scenario-id");
    assert!(matches!(
        evaluate_early_warning_indicators(&root, &scenario, &hc_policy, &bad_hc, &base_policy),
        Err(EarlyWarningError::TamperedProvenance { .. })
    ));

    // 7. Tampered hindcast effective_config_sha256.
    let mut bad_cfg_sha = hc.clone();
    bad_cfg_sha.effective_config_sha256 = "0".repeat(64);
    assert!(matches!(
        evaluate_early_warning_indicators(&root, &scenario, &hc_policy, &bad_cfg_sha, &base_policy),
        Err(EarlyWarningError::TamperedProvenance { .. })
    ));

    // 8. Wrong evaluation_manifest_rel_path.
    let mut bad_manifest = base_policy.clone();
    bad_manifest.evaluation_manifest_rel_path =
        String::from("data/empirical-v1-cutoff-20260217-manifest.json");
    assert!(matches!(
        evaluate_early_warning_indicators(&root, &scenario, &hc_policy, &hc, &bad_manifest),
        Err(EarlyWarningError::TamperedProvenance { .. })
    ));

    // 9. Wrong hindcast_policy override_paths.
    let mut bad_hc_policy = hc_policy.clone();
    bad_hc_policy.override_paths = Some(32);
    assert!(matches!(
        evaluate_early_warning_indicators(&root, &scenario, &bad_hc_policy, &hc, &base_policy),
        Err(EarlyWarningError::TamperedProvenance { .. })
    ));

    // 10. In-memory post-load mutation of VerifiedScenario -> TamperedProvenance from verify_untampered().
    let mut mutated_scenario = scenario.clone();
    mutated_scenario.config.engine1_daa.attacker_margin_epsilon += 0.01;
    let err_scen =
        evaluate_early_warning_indicators(&root, &mutated_scenario, &hc_policy, &hc, &base_policy);
    assert!(matches!(
        err_scen,
        Err(EarlyWarningError::TamperedProvenance { .. })
    ));

    // 11. Sealed metric-only mutation of Regime2HindcastReport preserving all headers/provenance
    //     -> caught by verify_regime2_producer_binding!
    let mut mutated_hc = hc.clone();
    mutated_hc.daily[0].spot_btc_close_usd.point_mean += 1.0;
    assert_eq!(mutated_hc.provenance, hc.provenance);
    assert_eq!(
        mutated_hc.effective_config_sha256,
        hc.effective_config_sha256
    );
    assert_eq!(
        mutated_hc.effective_policy_sha256,
        hc.effective_policy_sha256
    );
    assert_eq!(
        mutated_hc.conditioning_provenance,
        hc.conditioning_provenance
    );
    let err_metric =
        evaluate_early_warning_indicators(&root, &scenario, &hc_policy, &mutated_hc, &base_policy);
    assert!(
        matches!(
            &err_metric,
            Err(EarlyWarningError::TamperedProvenance { detail })
                if detail.contains("producer binding verification failed")
        ),
        "expected producer binding failure, got {err_metric:?}"
    );

    // 12. Stale/mismatched manifest SHA-256 pin rejection in a collision-safe exclusive temp dir.
    let tmp_dir_guard = TempDirGuard::create_exclusive("powsec-m33-bad-manifest")?;
    let tmp_dir = &tmp_dir_guard.0;
    let data_dir = tmp_dir.join("data");
    std::fs::create_dir_all(&data_dir)?;
    let manifest_bytes = std::fs::read(root.join(EVAL_MANIFEST_PATH))?;
    let manifest_text = String::from_utf8(manifest_bytes)?;
    // Copy referenced files from the real repo so only the corrupted pin fails.
    let cal_manifest_src = &scenario.config.simulation.dataset_manifest_path;
    let cal_manifest_text = String::from_utf8(std::fs::read(root.join(cal_manifest_src))?)?;
    std::fs::write(tmp_dir.join(cal_manifest_src), &cal_manifest_text)?;
    // Parse manifest JSON loosely via serde_json-free string flip on a source sha256 inside eval manifest.
    let needle = "\"sha256\": \"";
    let pos = manifest_text
        .find(needle)
        .ok_or("could not locate sha256 pin in eval manifest")?
        + needle.len();
    let orig_ch = manifest_text.as_bytes()[pos];
    let flipped_ch = if orig_ch == b'0' { '1' } else { '0' };
    let mut bad_manifest_text = String::with_capacity(manifest_text.len());
    bad_manifest_text.push_str(&manifest_text[..pos]);
    bad_manifest_text.push(flipped_ch);
    bad_manifest_text.push_str(&manifest_text[pos + 1..]);
    std::fs::write(tmp_dir.join(EVAL_MANIFEST_PATH), bad_manifest_text)?;
    std::fs::write(
        tmp_dir.join(CFTC_MANIFEST_PATH),
        std::fs::read(root.join(CFTC_MANIFEST_PATH))?,
    )?;
    // Copy the single first referenced data file (actually all files named in manifest).
    let repo_data = root.join("data");
    for entry in std::fs::read_dir(&repo_data)? {
        let entry = entry?;
        let name = entry.file_name();
        let name_str = name.to_string_lossy();
        if name_str.ends_with(".json") && !name_str.contains("manifest") {
            let dst = data_dir.join(&name);
            if !dst.exists() {
                std::fs::copy(entry.path(), dst)?;
            }
        }
    }
    let err_pin =
        evaluate_early_warning_indicators(tmp_dir, &scenario, &hc_policy, &hc, &base_policy);
    assert!(
        matches!(
            &err_pin,
            Err(EarlyWarningError::Dataset(err))
                if err.to_string().contains("SHA-256 digest mismatch")
        ),
        "expected Dataset SHA-256 pin-mismatch error, got {err_pin:?}"
    );

    Ok(())
}

#[test]
fn exclusive_temp_dir_guard_preserves_preexisting_collision_sentinel() -> TestResult {
    let parent = TempDirGuard::create_exclusive("powsec-ew-collision-parent")?;
    let counter = AtomicU64::new(0);
    let pid = std::process::id();
    let colliding = parent.0.join(format!("slot-{pid}-0"));
    std::fs::create_dir(&colliding)?;
    let sentinel = colliding.join("sentinel.txt");
    std::fs::write(&sentinel, b"preserve-me")?;

    let guard = TempDirGuard::create_exclusive_in(&parent.0, "slot", &counter)?;
    assert_eq!(guard.0, parent.0.join(format!("slot-{pid}-1")));
    assert_ne!(guard.0, colliding);
    assert!(sentinel.exists());
    assert_eq!(std::fs::read(&sentinel)?, b"preserve-me");
    drop(guard);
    assert!(sentinel.exists());
    assert_eq!(std::fs::read(&sentinel)?, b"preserve-me");
    Ok(())
}

#[test]
fn empirical_warning_thresholds_distinguish_contact_from_crossing() -> TestResult {
    let root = repo_root()?;
    let (scenario, hc_policy, hc) = load_base_fixture(&root, 1)?;
    let evaluate = |p: &EarlyWarningPolicy| {
        evaluate_early_warning_indicators(&root, &scenario, &hc_policy, &hc, p)
    };
    let mut p = early_warning_policy();
    let baseline = evaluate(&p)?;
    let compression = &baseline.pillar1_hashprice_compression.daily_records;
    let phi = compression
        .iter()
        .position(|r| {
            r.observed_active_to_equilibrium_phi
                .is_some_and(|x| x > 0.0 && x < 1.0)
        })
        .ok_or("no retreat")?;
    let share = compression
        .iter()
        .position(|r| {
            r.observed_sub_marginal_fleet_share > 0.0 && r.observed_sub_marginal_fleet_share < 1.0
        })
        .ok_or("no partial compression")?;
    let epochs = &baseline
        .pillar2_epoch_dilation_and_attack
        .completed_epoch_windows;
    let epoch = epochs
        .iter()
        .position(|e| e.dilation_ratio > 1.0)
        .ok_or("no dilation")?;
    let triggers = &baseline.pillar3_cascade_triggers;
    let etf = &triggers.etf_channel.daily_records;
    let momentum = etf
        .iter()
        .position(|d| d.negative_momentum_signal > 0.0)
        .ok_or("no momentum")?;
    let outflow = etf
        .iter()
        .position(|d| d.etf_net_flow_btc.is_some_and(|x| x < 0.0))
        .ok_or("no outflow")?;
    let intervals = &triggers.cme_basis_channel.cftc_intervals;
    let unwind = intervals
        .iter()
        .position(|i| i.oi_unwind_btc > 0.0)
        .ok_or("no unwind")?;
    let treasury = &triggers.corporate_treasury_channel.entities[0];
    let mnav = treasury.sale_windows[0]
        .pre_window_min_gross_mnav
        .ok_or("no mNAV")?;
    let session = treasury
        .daily_records
        .iter()
        .position(|d| d.gross_mnav_multiple == Some(mnav))
        .ok_or("no matching mNAV")?;
    let days = &baseline.composite.daily_records;
    let drop = days
        .iter()
        .position(|d| d.btc_log_return.is_some_and(|x| x < 0.0))
        .ok_or("no drop")?;

    // Move the configured threshold, never the sealed inputs, by one representable value.
    for offset in [-1, 0, 1] {
        let threshold = |x: f64| match offset {
            -1 => x.next_down(),
            0 => x,
            _ => x.next_up(),
        };
        p.min_sub_marginal_fleet_share_warning =
            threshold(compression[share].observed_sub_marginal_fleet_share);
        p.hashrate_retreat_phi_threshold = threshold(
            compression[phi]
                .observed_active_to_equilibrium_phi
                .ok_or("phi")?,
        );
        p.daily_phi_dilation_warning_threshold = p.hashrate_retreat_phi_threshold;
        p.epoch_dilation_event_threshold = threshold(epochs[epoch].dilation_ratio);
        p.etf_negative_momentum_warning_threshold =
            threshold(etf[momentum].negative_momentum_signal);
        p.etf_acute_outflow_event_btc = threshold(-etf[outflow].etf_net_flow_btc.ok_or("flow")?);
        p.cme_acute_oi_unwind_btc = threshold(intervals[unwind].oi_unwind_btc);
        p.mnav_parity_warning_threshold = threshold(mnav);
        p.acute_btc_daily_drop_log_threshold =
            threshold(-days[drop].btc_log_return.ok_or("return")?);
        let report = evaluate(&p)?;
        let p1 = &report.pillar1_hashprice_compression.daily_records;
        let p2 = &report.pillar2_epoch_dilation_and_attack;
        let p3 = &report.pillar3_cascade_triggers;
        assert_eq!(p1[share].warning_active, offset <= 0);
        assert_eq!(p1[phi].retreat_stress_event, offset >= 0);
        assert_eq!(p2.daily_records[phi].dilation_warning_active, offset >= 0);
        assert_eq!(
            p2.completed_epoch_windows[epoch].is_dilated_epoch_event,
            offset <= 0
        );
        assert_eq!(
            p3.etf_channel.daily_records[momentum].momentum_warning_active,
            offset <= 0
        );
        assert_eq!(
            p3.etf_channel.daily_records[outflow].acute_outflow_event,
            Some(offset <= 0)
        );
        assert_eq!(
            p3.cme_basis_channel.cftc_intervals[unwind].acute_oi_unwind,
            offset <= 0
        );
        let company = &p3.corporate_treasury_channel.entities[0];
        assert_eq!(
            company.daily_records[session].parity_mnav_warning,
            Some(offset > 0)
        );
        assert_eq!(
            company.sale_windows[0].preceded_by_parity_mnav_warning,
            offset > 0
        );
        assert_eq!(
            report.composite.daily_records[drop].acute_btc_drop_event,
            offset <= 0
        );
        for d in &report.composite.daily_records {
            let count = u8::from(d.pillar1_hashprice_active)
                + u8::from(d.pillar2_dilation_active)
                + u8::from(d.pillar3_cascade_active);
            assert_eq!(d.active_pillar_count, count);
            assert_eq!(d.composite_warning_active, count >= 2);
        }
    }
    Ok(())
}

#[test]
fn warning_policy_distinguishes_open_and_closed_unit_endpoints() -> TestResult {
    let mut base = early_warning_policy();
    base.min_sub_marginal_fleet_share_warning = 1.0;
    base.hashrate_retreat_phi_threshold = 1.0_f64.next_down();
    base.daily_phi_dilation_warning_threshold = 0.0_f64.next_up();
    base.epoch_dilation_event_threshold = 1.0_f64.next_up();
    base.etf_negative_momentum_warning_threshold = 0.0;
    base.stationary_bootstrap.mean_block_length = 1;
    base.stationary_bootstrap.replications = 2;
    base.binomial_max_trials = 1;
    base.validate()?;
    let reject = |change: fn(&mut EarlyWarningPolicy)| {
        let mut p = base.clone();
        change(&mut p);
        assert!(matches!(
            p.validate(),
            Err(EarlyWarningError::InvalidPolicy { .. })
        ));
    };
    reject(|p| p.min_sub_marginal_fleet_share_warning = 1.0_f64.next_up());
    reject(|p| p.min_sub_marginal_fleet_share_warning = 0.0);
    reject(|p| p.hashrate_retreat_phi_threshold = 1.0);
    reject(|p| p.hashrate_retreat_phi_threshold = 0.0);
    reject(|p| p.daily_phi_dilation_warning_threshold = 1.0);
    reject(|p| p.daily_phi_dilation_warning_threshold = 0.0);
    reject(|p| p.epoch_dilation_event_threshold = 1.0);
    reject(|p| p.etf_negative_momentum_warning_threshold = 0.0_f64.next_down());
    reject(|p| p.stationary_bootstrap.mean_block_length = 0);
    reject(|p| p.stationary_bootstrap.replications = 1);
    reject(|p| p.binomial_max_trials = 0);
    Ok(())
}

#[test]
fn classification_trial_cap_is_per_class_and_skill_can_be_negative() -> TestResult {
    use powsec_core::early_warning::compute_binary_classification;
    let mut pairs = vec![(true, true); 3];
    pairs.extend([(false, true); 5]);
    pairs.extend([(true, false); 7]);
    pairs.extend([(false, false); 4]);
    let result = compute_binary_classification(&pairs, 0.125, 1.0e-9, 11)?;
    assert_eq!(result.sample_count, 19);
    assert_eq!(result.hit_rate_recall, Some(3.0 / 8.0));
    assert_eq!(result.precision, Some(3.0 / 10.0));
    assert_eq!(result.false_alarm_rate, Some(7.0 / 11.0));
    assert_eq!(
        result.hanssen_kuipers_skill_score,
        Some(3.0 / 8.0 - 7.0 / 11.0)
    );
    assert!(matches!(
        compute_binary_classification(&pairs, 0.125, 1.0e-9, 10),
        Err(EarlyWarningError::Scorecard(_))
    ));
    Ok(())
}

#[test]
fn forward_horizon_excludes_today_and_censored_origins_at_exact_length() -> TestResult {
    use powsec_core::early_warning::compute_uncensored_forward_horizon;
    let run = |events: &[bool], h| {
        compute_uncensored_forward_horizon(&[true; 5], events, h, 0.05, 1.0e-9, 5)
    };
    let events = [true, false, false, false, true];
    for h in [5, 6] {
        let empty = run(&events, h)?;
        assert_eq!(empty.right_censored_tail_excluded, 5);
        assert_eq!(empty.classification.sample_count, 0);
        assert_eq!(empty.classification.precision, None);
    }
    let last = run(&events, 4)?;
    assert_eq!(last.classification.true_positives, 1);
    assert_eq!(last.classification.sample_count, 1);
    let shorter = run(&events, 3)?;
    assert_eq!(shorter.classification.false_positives, 1);
    assert_eq!(shorter.classification.true_positives, 1);
    assert!(run(&events, 0).is_err());
    assert!(run(&events[..4], 3).is_err());
    Ok(())
}

#[test]
fn onset_lead_uses_earliest_inclusive_lookback_but_not_same_day() -> TestResult {
    use powsec_core::early_warning::compute_episode_onset_lead;
    let mut warnings = [false; 16];
    let mut events = [false; 16];
    for i in [1, 3, 8, 10, 15] {
        warnings[i] = true;
    }
    for i in [0, 1, 5, 6, 10, 15] {
        events[i] = true;
    }
    let summary = compute_episode_onset_lead(&warnings, &events, 4)?;
    assert_eq!(summary.total_episode_onsets, 4);
    assert_eq!(summary.verifiable_post_origin_onsets, 3);
    assert_eq!(summary.warned_onsets, 2);
    assert_eq!(summary.onset_recall, Some(2.0 / 3.0));
    assert_eq!(summary.min_earliest_lead_steps, Some(2));
    assert_eq!(summary.max_earliest_lead_steps, Some(4));
    let shorter = compute_episode_onset_lead(&warnings, &events, 3)?;
    assert_eq!(shorter.max_earliest_lead_steps, Some(2));
    assert_eq!(
        compute_episode_onset_lead(&warnings, &events, 5)?.warned_onsets,
        3
    );
    Ok(())
}

#[test]
fn warning_diagnostics_include_timestamp_identity_and_metric_context() {
    use EarlyWarningError as E;
    use std::error::Error;
    for (error, message) in [
        (
            E::InvalidPolicy {
                detail: "lag".into(),
            },
            "invalid early-warning policy: lag",
        ),
        (
            E::TamperedProvenance {
                detail: "seed".into(),
            },
            "tampered provenance: seed",
        ),
        (
            E::TamperedReport {
                detail: "seal".into(),
            },
            "tampered early-warning report: seal",
        ),
        (
            E::CausalBoundaryViolation {
                detail: "late".into(),
            },
            "causal boundary violation: late",
        ),
        (
            E::WarmupParityMismatch {
                date_utc: "2026-02-16".into(),
                detail: "price".into(),
            },
            "warm-up parity mismatch on `2026-02-16`: price",
        ),
        (
            E::TreasuryEntityCikMismatch {
                entity_id: "firm".into(),
                policy_cik: "0000000001".into(),
                expected_cik: None,
                detail: "unknown".into(),
            },
            "treasury entity/CIK mismatch for `firm` (policy_cik=`0000000001`, expected_cik=None): unknown",
        ),
        (
            E::MissingObservation {
                context: "basis".into(),
                key: "session".into(),
            },
            "missing observation in basis for `session`",
        ),
        (
            E::NonFiniteMetric {
                context: "ETF".into(),
                detail: "precision".into(),
            },
            "non-finite metric in ETF: precision",
        ),
    ] {
        assert_eq!(error.to_string(), message);
        assert!(error.source().is_none());
    }
}

#[test]
fn warning_wrappers_propagate_typed_errors_including_binomial_domain() {
    use EarlyWarningError as E;
    use powsec_core::{
        cadence::CadenceError,
        consensus::ConsensusError,
        dataset::DatasetError,
        inference::InferenceError,
        scorecard::ScorecardError,
        scoring::{RankError, ScoringError},
    };
    use std::error::Error;
    fn check<T: Error + 'static>(inner: T, wrap: impl FnOnce(T) -> EarlyWarningError, label: &str) {
        let message = inner.to_string();
        let error = wrap(inner);
        assert_eq!(error.to_string(), format!("{label} error: {message}"));
        assert!(
            error
                .source()
                .is_some_and(|s| s.is::<T>() && s.to_string() == message)
        );
    }
    check(
        DatasetError::InvalidVerificationPolicy,
        E::Dataset,
        "dataset",
    );
    check(ConsensusError::InvalidTimestamp, E::Consensus, "consensus");
    check(
        CadenceError::MissingActiveSessionObservation { index: 4 },
        E::Cadence,
        "cadence",
    );
    check(ScoringError::CrossedQuantiles(2), E::Scoring, "scoring");
    check(RankError { index: 5 }, E::Rank, "rank");
    check(InferenceError::InvalidLag, E::Inference, "inference");
    check(
        ScorecardError::BinomialDomain {
            detail: "trial cap".into(),
        },
        E::Scorecard,
        "scorecard",
    );
}

#[test]
fn warning_policy_rejects_nonfinite_thresholds_and_noncanonical_labels() -> TestResult {
    let base = early_warning_policy();
    base.validate()?;
    for label in [
        "",
        " leading",
        "trailing ",
        "inside\tcontrol",
        "del\u{7f}",
        "non\u{2011}ascii",
    ] {
        let mut p = base.clone();
        p.approved_index_deletion_event_types.insert(label.into());
        assert!(
            matches!(p.validate(),Err(EarlyWarningError::InvalidPolicy{detail}) if detail.contains("approved_index_deletion_event_types")),
            "{label:?}"
        );
    }
    let reject = |field: &str, change: fn(&mut EarlyWarningPolicy)| {
        let mut p = base.clone();
        change(&mut p);
        let result = p.validate();
        assert!(
            matches!(&result,Err(EarlyWarningError::InvalidPolicy{detail}) if detail.contains(field)),
            "{field}: {result:?}"
        );
    };
    reject("min_sub_marginal_fleet_share_warning", |p| {
        p.min_sub_marginal_fleet_share_warning = f64::NAN
    });
    reject("hashrate_retreat_phi_threshold", |p| {
        p.hashrate_retreat_phi_threshold = f64::NAN
    });
    reject("daily_phi_dilation_warning_threshold", |p| {
        p.daily_phi_dilation_warning_threshold = f64::NAN
    });
    reject("epoch_dilation_event_threshold", |p| {
        p.epoch_dilation_event_threshold = f64::INFINITY
    });
    reject("etf_negative_momentum_warning_threshold", |p| {
        p.etf_negative_momentum_warning_threshold = f64::INFINITY
    });
    reject("etf_acute_outflow_event_btc", |p| {
        p.etf_acute_outflow_event_btc = f64::INFINITY
    });
    reject("cme_acute_oi_unwind_btc", |p| {
        p.cme_acute_oi_unwind_btc = f64::INFINITY
    });
    reject("mnav_parity_warning_threshold", |p| {
        p.mnav_parity_warning_threshold = f64::INFINITY
    });
    reject("acute_btc_daily_drop_log_threshold", |p| {
        p.acute_btc_daily_drop_log_threshold = f64::INFINITY
    });
    reject("binomial_confidence_alpha", |p| {
        p.binomial_confidence_alpha = f64::NAN
    });
    reject("binomial_ci_abs_tol", |p| p.binomial_ci_abs_tol = f64::NAN);
    reject("binomial_ci_abs_tol", |p| {
        p.binomial_ci_abs_tol = 1.0e-6_f64.next_up()
    });
    reject("composite_min_active_pillars_warning", |p| {
        p.composite_min_active_pillars_warning = 0
    });
    reject("composite_min_active_pillars_warning", |p| {
        p.composite_min_active_pillars_warning = 4
    });
    Ok(())
}

#[test]
fn warning_policy_digest_normalizes_zero_but_binds_thresholds_and_horizons() {
    let mut base = early_warning_policy();
    base.etf_negative_momentum_warning_threshold = -0.0;
    let digest = base.effective_policy_sha256();
    assert_eq!(digest.len(), 64);
    base.etf_negative_momentum_warning_threshold = 0.0;
    assert_eq!(digest, base.effective_policy_sha256());
    let mut seen = BTreeSet::from([digest]);
    let mut distinct = |change: fn(&mut EarlyWarningPolicy)| {
        let mut p = base.clone();
        change(&mut p);
        assert!(seen.insert(p.effective_policy_sha256()));
    };
    distinct(|p| p.etf_negative_momentum_warning_threshold = f64::MIN_POSITIVE);
    distinct(|p| p.hashprice_forward_horizon_days += 1);
    distinct(|p| p.daily_dilation_forward_horizon_days += 1);
    distinct(|p| p.etf_forward_horizon_sessions += 1);
    distinct(|p| p.cme_pre_interval_lookback_sessions += 1);
    distinct(|p| p.treasury_sale_pre_window_lookback_days += 1);
    distinct(|p| p.composite_forward_horizon_days += 1);
    distinct(|p| p.composite_min_active_pillars_warning = 3);
    distinct(|p| p.stationary_bootstrap.seed[31] ^= 1);
    distinct(|p| p.newey_west_max_lag += 1);
    distinct(|p| p.approved_index_deletion_event_types.clear());
    distinct(|p| p.corporate_treasury_cik_by_entity_id.clear());
    distinct(|p| p.consensus_replay_policy.pow_params.bip54_timewarp = None);
    distinct(|p| {
        p.consensus_replay_policy
            .pow_params
            .bip94_boundary_grace_seconds = None
    });
}

#[test]
fn forward_classification_propagates_each_class_limit_and_exact_undefined_rates() -> TestResult {
    use powsec_core::early_warning::compute_uncensored_forward_horizon;
    use powsec_core::scorecard::ScorecardError;
    for event in [true, false] {
        let events = [!event, event, event, event];
        let run = |cap| {
            compute_uncensored_forward_horizon(
                &[true, false, true, false],
                &events,
                1,
                0.05,
                1e-9,
                cap,
            )
        };
        assert!(matches!(
            run(2),
            Err(EarlyWarningError::Scorecard(
                ScorecardError::BinomialDomain { .. }
            ))
        ));
        let c = run(3)?.classification;
        assert_eq!(c.sample_count, 3);
        assert_eq!(c.precision, Some(if event { 1.0 } else { 0.0 }));
        assert_eq!(c.hit_rate_recall, event.then_some(2.0 / 3.0));
        assert_eq!(c.false_alarm_rate, (!event).then_some(2.0 / 3.0));
        assert_eq!(c.hit_rate_clopper_pearson_ci.is_some(), event);
        assert_eq!(c.false_alarm_clopper_pearson_ci.is_some(), !event);
        assert_eq!(c.hanssen_kuipers_skill_score, None);
    }
    Ok(())
}
