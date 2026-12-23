// Contract source: concept/CONCEPT.md
//! Gate `M3.2` integration suite for the Table 3 Rows 1–12 empirical scorecard harness
//! (`powsec_core::scorecard`, `CONCEPT.md` §§4.1–4.2; `PSM-REQ-002`, `PSM-REQ-008`).

use std::path::{Path, PathBuf};

use powsec_core::cadence::CadenceKind;
use powsec_core::consensus::{
    Bip54TimewarpPolicy, Bip110DeploymentParams, Bip110DeploymentState,
    ConsensusReplayVerificationPolicy, PowConsensusParams,
};
use powsec_core::dataset::{
    DatasetVerificationPolicy, MinerTicker, load_verified_treasury_sale_windows,
    verify_dataset_manifest_file,
};
use powsec_core::hindcast::{
    HindcastExecutionPolicy, HindcastSaleWindowSpec, Regime2ExperimentBoundary,
    Regime2HindcastReport, execute_regime2_hindcast, load_verified_regime2_conditioning_schedule,
};
use powsec_core::inference::StationaryBootstrap;
use powsec_core::legacy_matching::{LegacyNamedMiner, PriceBinGridPolicy};
use powsec_core::legacy_v1::LegacyV1VerificationPolicy;
use powsec_core::orchestrator::ConservationTolerancePolicy;
use powsec_core::scenario::{ScenarioLoaderPolicy, VerifiedScenario, load_verified_scenario_file};
use powsec_core::scorecard::{
    CadenceInferenceReport, ConcentrationPerturbationEvaluation, DailyDisclosureEvaluation,
    DisclosureScoringStatus, LegacyCalendarStatus, PriceBinAtMarkStatus,
    QuarterlyCohortUnmappedDisclosureStatus, ScorecardError, Table3ScorecardPolicy,
    canonical_report_digest, clopper_pearson_binomial_ci, evaluate_table3_scorecard,
};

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

fn scorecard_policy() -> Table3ScorecardPolicy {
    Table3ScorecardPolicy {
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
            replications: 128,
            seed: [11_u8; 32],
        },
        bootstrap_sessions: StationaryBootstrap {
            mean_block_length: 10,
            replications: 128,
            seed: [22_u8; 32],
        },
        bootstrap_epochs: StationaryBootstrap {
            mean_block_length: 3,
            replications: 128,
            seed: [33_u8; 32],
        },
        bootstrap_cftc_weeks: StationaryBootstrap {
            mean_block_length: 4,
            replications: 128,
            seed: [44_u8; 32],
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
fn empirical_table3_scorecard_is_bit_reproducible_across_threads_and_matches_frozen_counts()
-> TestResult {
    let root = repo_root()?;
    let (v1, hp1, h1) = load_base_fixture(&root, 1)?;
    let (v2, hp2, h2) = load_base_fixture(&root, 2)?;
    let sp = scorecard_policy();

    let r1 = evaluate_table3_scorecard(&root, &v1, &hp1, &h1, &sp)?;
    let r2 = evaluate_table3_scorecard(&root, &v2, &hp2, &h2, &sp)?;

    assert_eq!(
        r1.scorecard_policy_sha256,
        sp.effective_scorecard_policy_sha256()
    );
    assert_eq!(r1.scorecard_digest_sha256.len(), 64);
    assert_eq!(r1.scorecard_digest_sha256, r2.scorecard_digest_sha256);
    assert_eq!(r1, r2);
    // Replay metadata parity (PSM-REQ-008)
    assert_eq!(r1.hindcast_provenance, h1.provenance);
    assert_eq!(r1.conditioning_provenance, h1.conditioning_provenance);
    assert_eq!(r1.crate_version, powsec_core::crate_version());
    assert_eq!(r1.target_triple, powsec_core::crate_target_triple());
    assert_eq!(r1.bootstrap_ci_alpha, sp.bootstrap_ci_alpha);
    assert_eq!(r1.bootstrap_daily, sp.bootstrap_daily);
    assert_eq!(r1.bootstrap_sessions, sp.bootstrap_sessions);
    assert_eq!(r1.bootstrap_epochs, sp.bootstrap_epochs);
    assert_eq!(r1.bootstrap_cftc_weeks, sp.bootstrap_cftc_weeks);
    assert_eq!(r1.hac_max_lag_daily, sp.hac_max_lag_daily);
    assert_eq!(r1.hac_max_lag_sessions, sp.hac_max_lag_sessions);
    assert_eq!(r1.hac_max_lag_epochs, sp.hac_max_lag_epochs);
    assert_eq!(r1.hac_max_lag_cftc_weeks, sp.hac_max_lag_cftc_weeks);
    assert_eq!(canonical_report_digest(&r1), r1.scorecard_digest_sha256);

    // Row 1: Spot BTC close USD (292 UTC days)
    assert!(matches!(
        r1.row1_spot_btc.legacy_calendar_status,
        LegacyCalendarStatus::NotApplicable { .. }
    ));
    assert_eq!(r1.row1_spot_btc.v2_spot_btc_close_usd.evaluated_pairs, 292);
    assert!(matches!(
        r1.row1_spot_btc.v2_spot_btc_close_usd.inference,
        CadenceInferenceReport::Verified {
            cadence: CadenceKind::UtcCalendarDay { .. },
            step_count: 292,
            ..
        }
    ));

    // Row 2: Hashrate & difficulty + 21 epoch retargets + 0 disclosed operational EH/s
    assert_eq!(
        r1.row2_hashrate_and_difficulty
            .v2_daily_active_hashrate_ehs
            .evaluated_pairs,
        292
    );
    assert_eq!(
        r1.row2_hashrate_and_difficulty
            .v2_daily_difficulty_close
            .evaluated_pairs,
        292
    );
    assert_eq!(
        r1.row2_hashrate_and_difficulty
            .v2_epoch_retarget_difficulty
            .evaluated_pairs,
        h1.completed_epochs.len().min(21)
    );
    let unreached = 21_usize.saturating_sub(h1.completed_epochs.len());
    if unreached == 0 {
        assert!(matches!(
            r1.row2_hashrate_and_difficulty
                .v2_epoch_retarget_difficulty
                .inference,
            CadenceInferenceReport::Verified {
                cadence: CadenceKind::OrdinalStep {
                    start_step: 464,
                    end_step: 484
                },
                step_count: 21,
                ..
            }
        ));
    } else {
        assert!(matches!(
            r1.row2_hashrate_and_difficulty
                .v2_epoch_retarget_difficulty
                .inference,
            CadenceInferenceReport::BrokenCadence {
                missing_active_slots,
                ..
            } if missing_active_slots == unreached
        ));
    }
    assert!(matches!(
        r1.row2_hashrate_and_difficulty.listed_miner_operational_ehs,
        QuarterlyCohortUnmappedDisclosureStatus::UnavailableInReleasedPrimaryDisclosures {
            eligible_filings_checked: 27,
        }
    ));

    // Row 3: 21 realized completed epochs (464..=484), censored open tail epoch 485
    assert_eq!(r1.row3_epoch_duration.first_post_cutoff_epoch_index, 464);
    assert_eq!(r1.row3_epoch_duration.last_completed_epoch_index, 484);
    assert!(r1.row3_epoch_duration.uncompleted_tail_epoch_censored);
    assert_eq!(
        r1.row3_epoch_duration
            .unreached_realized_epochs_within_cutoff,
        unreached
    );
    assert_eq!(
        r1.row3_epoch_duration
            .v2_epoch_duration_seconds
            .evaluated_pairs,
        h1.completed_epochs.len().min(21)
    );
    assert!(
        r1.row3_epoch_duration
            .min_completion_fraction_across_scored_epochs
            > 0.0
    );

    // Row 4: Fee share & clearing fee rate (292 UTC days; days with zero total fee on all paths stay None)
    let r4_insc = &r1.row4_fee_and_feerate.v2_inscription_fee_share;
    let r4_insc_expected = h1
        .daily
        .iter()
        .filter(|d| d.inscription_fee_share.is_some())
        .count();
    assert_eq!(r4_insc.evaluated_pairs, r4_insc_expected);
    if r4_insc_expected == 292 {
        assert!(matches!(
            r4_insc.inference,
            CadenceInferenceReport::Verified {
                step_count: 292,
                ..
            }
        ));
    } else {
        assert!(matches!(
            r4_insc.inference,
            CadenceInferenceReport::BrokenCadence {
                missing_active_slots,
                ..
            } if missing_active_slots == 292 - r4_insc_expected
        ));
    }
    assert_eq!(
        r1.row4_fee_and_feerate
            .v2_clearing_fee_sat_per_vb
            .evaluated_pairs,
        292
    );

    // Row 5: AI-pivot vs pure-play open-session equity spread (202 active sessions)
    assert_eq!(
        r1.row5_ai_equity_spread
            .v2_equity_spread_log_return
            .evaluated_pairs,
        202
    );
    assert!(matches!(
        r1.row5_ai_equity_spread
            .v2_equity_spread_log_return
            .inference,
        CadenceInferenceReport::Verified {
            cadence: CadenceKind::ActiveMarketSession {
                calendar_days: 292,
                inactive_days: 90,
                ..
            },
            step_count: 202,
            ..
        }
    ));

    let r5_ci = &r1.row5_ai_equity_spread.v2_equity_spread_bootstrap_ci;
    assert!(r5_ci.rmse.lower.is_finite() && r5_ci.rmse.upper.is_finite());
    assert!(r5_ci.rmse.lower <= r5_ci.rmse.upper);
    for k in 0..3 {
        assert!(r5_ci.mean_pinball[k].lower <= r5_ci.mean_pinball[k].upper);
        assert!(r5_ci.exceedance[k].lower <= r5_ci.exceedance[k].upper);
        assert!(0.0 <= r5_ci.exceedance[k].lower && r5_ci.exceedance[k].upper <= 1.0);
    }

    // Row 6: Spot ETF redemptions (202 open NYSE sessions)
    assert_eq!(
        r1.row6_spot_etf_redemption
            .v2_positive_part_redemption_btc
            .evaluated_pairs,
        202
    );
    assert_eq!(
        r1.row6_spot_etf_redemption
            .v2_signed_net_outflow_btc
            .evaluated_pairs,
        202
    );
    let r6_pos_rmse = r1
        .row6_spot_etf_redemption
        .v2_positive_part_redemption_btc
        .scores
        .rmse;
    let r6_signed_rmse = r1
        .row6_spot_etf_redemption
        .v2_signed_net_outflow_btc
        .scores
        .rmse;
    assert!(
        (r6_pos_rmse - 9_623.690_587_095_325).abs() < 1e-9
            && (r6_signed_rmse - 10_429.473_922_850_453).abs() < 1e-9,
        "unexpected Row 6 RMSEs: pos={r6_pos_rmse}, signed={r6_signed_rmse}"
    );

    // Row 7: 193 observed CME sessions + 9 unarchived expiry rolls => BrokenCadence; 41 CFTC weeks
    assert_eq!(r1.row7_cme_basis_and_unwind.open_cme_sessions, 202);
    assert_eq!(
        r1.row7_cme_basis_and_unwind.unarchived_expiry_roll_sessions,
        9
    );
    assert_eq!(
        r1.row7_cme_basis_and_unwind
            .v2_cme_annualized_basis_pct
            .evaluated_pairs,
        193
    );
    assert!(matches!(
        r1.row7_cme_basis_and_unwind
            .v2_cme_annualized_basis_pct
            .inference,
        CadenceInferenceReport::BrokenCadence {
            missing_active_slots: 9,
            ..
        }
    ));
    assert!(matches!(
        r1.row7_cme_basis_and_unwind.daily_basis_unwind_disclosure,
        DisclosureScoringStatus::UnavailableInPrimaryDisclosures { .. }
    ));
    let cftc = &r1.row7_cme_basis_and_unwind.cftc_interval_unwind;
    assert_eq!(cftc.interval_count, 41);
    assert!(cftc.uniform_contiguous_cadence);
    assert_eq!(cftc.uniform_span_days, Some(7));
    assert!(cftc.positive_part_unwind.newey_west_mse_se.is_some());
    assert!(
        cftc.positive_part_unwind
            .stationary_bootstrap_mse_se
            .is_some()
    );
    assert!(cftc.signed_net_outflow.newey_west_mse_se.is_some());
    assert!(
        cftc.signed_net_outflow
            .stationary_bootstrap_mse_se
            .is_some()
    );

    // Row 8: Corporate treasury gross mNAV (202 sessions), 0 daily sales, 5 Form 8-K windows
    assert_eq!(r1.row8_corporate_treasury.daily_gross_mnav.len(), 1);
    assert_eq!(
        r1.row8_corporate_treasury.daily_gross_mnav[0]
            .gross_mnav
            .evaluated_pairs,
        202
    );
    assert!(matches!(
        r1.row8_corporate_treasury.daily_btc_sales_disclosure,
        DailyDisclosureEvaluation::UnavailableInReleasedPrimaryDisclosures {
            eligible_records_checked: 292,
        }
    ));
    match &r1.row8_corporate_treasury.form_8k_sale_windows {
        DisclosureScoringStatus::Scored(eval) => {
            assert_eq!(eval.evaluated_pairs, 5);
            assert!(matches!(
                eval.inference,
                CadenceInferenceReport::IrregularDisclosureIntervals {
                    interval_count: 5,
                    ..
                }
            ));
        }
        other => return Err(format!("expected Scored 8-K windows, got {other:?}").into()),
    }

    // Row 9: 10 realized price bins 4..=13 on [20k, 100k] grid with orientation-sensitive oracles
    assert_eq!(r1.row9_binned_difficulty_curve.realized_sample_count, 292);
    assert_eq!(
        r1.row9_binned_difficulty_curve
            .realized_populated_bin_indices,
        (4..=13).collect::<Vec<_>>()
    );
    let expected_bin_counts = [1_usize, 2, 1, 13, 76, 44, 35, 66, 49, 5];
    let actual_bin_counts: Vec<usize> = (4..=13)
        .map(|i| r1.row9_binned_difficulty_curve.realized_curve.bins[i].sample_count)
        .collect();
    assert_eq!(actual_bin_counts, expected_bin_counts);
    assert!(
        (r1.row9_binned_difficulty_curve
            .legacy_v1_vs_realized
            .equal_bin_rmse
            - 0.365_638_121_846_335_3)
            .abs()
            < 1.0e-12
    );
    assert!(
        (r1.row9_binned_difficulty_curve
            .legacy_v1_vs_realized
            .reference_weighted_rmse
            - 0.276_742_871_133_935)
            .abs()
            < 1.0e-12
    );
    assert!(
        !r1.row9_binned_difficulty_curve
            .three_way_comparison
            .joint_bin_indices
            .is_empty()
    );

    // Row 10: 6 legacy miner curves, 3 post-cutoff quarterly periods, 0 operational EH/s
    assert_eq!(r1.row10_miner_capitulation.miner_curve_contrasts.len(), 6);
    assert_eq!(r1.row10_miner_capitulation.period_evaluations.len(), 3);
    let expected_periods = ["2026-03-31", "2026-06-30", "2026-09-30"];
    for (pe, exp_date) in r1
        .row10_miner_capitulation
        .period_evaluations
        .iter()
        .zip(expected_periods)
    {
        assert_eq!(pe.period_end_date_utc, exp_date);
        assert_eq!(
            pe.v2_date_matched_insolvency
                .operational_ehs_disclosed_count,
            0
        );
        assert_eq!(pe.v2_date_matched_insolvency.operational_ehs_spearman, None);
        assert_eq!(
            pe.v2_date_matched_inactive_fraction
                .operational_ehs_disclosed_count,
            0
        );
        assert_eq!(
            pe.v2_date_matched_inactive_fraction
                .operational_ehs_spearman,
            None
        );
        assert!(matches!(
            pe.legacy_v1_at_mark,
            PriceBinAtMarkStatus::Evaluated(_)
        ));
    }

    // Row 11: full days (up to 292 active-hashrate days), 31 August focus days, NC_51 3->2, 15 BIP-110 windows (464..=478)
    let r11 = &r1.row11_pool_concentration_and_bip110;
    let full_lb_expected = h1
        .daily
        .iter()
        .filter(|d| d.governance.hhi_entity_lb.is_some())
        .count();
    assert_eq!(
        r11.full_window_daily.hhi_entity_lb.evaluated_pairs,
        full_lb_expected
    );
    assert_eq!(r11.focus_window_daily.start_date_utc, "2026-08-01");
    assert_eq!(r11.focus_window_daily.end_date_utc, "2026-08-31");
    assert_eq!(r11.focus_window_daily.hhi_entity_lb.evaluated_pairs, 31);
    assert_eq!(r11.focus_window_daily.hhi_entity_ub.evaluated_pairs, 31);
    assert_eq!(
        r11.focus_window_daily
            .nakamoto_coefficient_51
            .evaluated_pairs,
        31
    );
    let emp_rows = match &r11.empirical_focus_perturbation_match {
        ConcentrationPerturbationEvaluation::Matched(m) => &m.rows,
        other => {
            return Err(format!("expected Matched empirical perturbations, got {other:?}").into());
        }
    };
    assert_eq!(emp_rows.len(), 5);
    assert_eq!(emp_rows[0].candidate_nakamoto_coeff_51, 3.0);
    assert_eq!(emp_rows[1].candidate_nakamoto_coeff_51, 2.0);
    match &r11.v2_initial_perturbation_match {
        ConcentrationPerturbationEvaluation::Matched(m) => assert_eq!(m.rows.len(), 5),
        ConcentrationPerturbationEvaluation::UnrankableNoNamedMajority {
            named_total_share,
            ..
        } => {
            assert!(*named_total_share <= 0.5);
        }
    }
    assert!(
        r11.full_window_v2_signaling_bootstrap_ci.lower
            <= r11.full_window_v2_signaling_bootstrap_ci.upper
    );
    assert!(
        r11.focus_window_v2_signaling_bootstrap_ci.lower
            <= r11.focus_window_v2_signaling_bootstrap_ci.upper
    );
    assert!(r11.focus_window_daily.hhi_entity_lb_bootstrap_ci.is_some());
    assert!(r11.focus_window_daily.hhi_entity_ub_bootstrap_ci.is_some());
    assert!(
        r11.focus_window_daily
            .nakamoto_coefficient_51_bootstrap_ci
            .is_some()
    );
    assert_eq!(r11.bip110_windows.len(), 15);
    assert_eq!(r11.bip110_windows[0].epoch_index, 464);
    assert_eq!(r11.bip110_windows[14].epoch_index, 478);
    let w476 = r11
        .bip110_windows
        .iter()
        .find(|w| w.epoch_index == 476)
        .ok_or("missing epoch 476")?;
    assert_eq!(w476.signaling_blocks, 51);
    assert_eq!(w476.period_blocks, 2016);
    assert_eq!(w476.deployment_state, Bip110DeploymentState::Started);
    assert!(w476.chain_valid_under_bip110);
    assert_eq!(w476.legacy_v1_signaling_share, None);
    let (cp_lo, cp_hi) = clopper_pearson_binomial_ci(51, 2016, 0.05, 1.0e-12, 4096)?;
    assert_eq!(w476.clopper_pearson_lower, cp_lo);
    assert_eq!(w476.clopper_pearson_upper, cp_hi);
    let w477 = r11
        .bip110_windows
        .iter()
        .find(|w| w.epoch_index == 477)
        .ok_or("missing epoch 477")?;
    assert_eq!(w477.signaling_blocks, 0);
    assert_eq!(w477.deployment_state, Bip110DeploymentState::MustSignal);
    assert!(!w477.chain_valid_under_bip110);
    assert!(r11.focus_window_v2_signaling_bootstrap_se.is_finite());

    // Row 12: 9 complete 30-day windows + 22 omitted trailing days
    let r12 = &r1.row12_compliance_exit_cascade;
    assert_eq!(r12.complete_window_count, 9);
    assert_eq!(r12.omitted_trailing_remainder_days, 22);
    assert_eq!(r12.v2_combined_exit_vs_legacy.rows.len(), 9);
    assert_eq!(r12.v2_etf_redemption_vs_legacy.rows.len(), 9);
    assert_eq!(r12.realized_positive_etf_vs_legacy.rows.len(), 9);
    assert_eq!(r12.realized_signed_etf_vs_legacy.rows.len(), 9);
    assert_eq!(r12.v2_etf_vs_realized_positive_scores.count, 9);
    assert_eq!(r12.v2_combined_vs_realized_positive_scores.count, 9);

    println!("scorecard_digest_sha256={}", r1.scorecard_digest_sha256);
    println!(
        "row1_spot_btc_rmse={:.2}",
        r1.row1_spot_btc.v2_spot_btc_close_usd.scores.rmse
    );
    println!(
        "row2_hr_rmse={:.4} row2_diff_rmse={:.4e} row2_epoch_diff_rmse={:.4e}",
        r1.row2_hashrate_and_difficulty
            .v2_daily_active_hashrate_ehs
            .scores
            .rmse,
        r1.row2_hashrate_and_difficulty
            .v2_daily_difficulty_close
            .scores
            .rmse,
        r1.row2_hashrate_and_difficulty
            .v2_epoch_retarget_difficulty
            .scores
            .rmse
    );
    println!(
        "row3_epoch_sec_rmse={:.2}",
        r1.row3_epoch_duration.v2_epoch_duration_seconds.scores.rmse
    );
    println!(
        "row4_insc_share_rmse={:.6} row4_feerate_rmse={:.4}",
        r1.row4_fee_and_feerate.v2_inscription_fee_share.scores.rmse,
        r1.row4_fee_and_feerate
            .v2_clearing_fee_sat_per_vb
            .scores
            .rmse
    );
    println!(
        "row5_eq_spread_rmse={:.6}",
        r1.row5_ai_equity_spread
            .v2_equity_spread_log_return
            .scores
            .rmse
    );
    println!(
        "row6_etf_pos_rmse={:.2} row6_etf_signed_rmse={:.2}",
        r1.row6_spot_etf_redemption
            .v2_positive_part_redemption_btc
            .scores
            .rmse,
        r1.row6_spot_etf_redemption
            .v2_signed_net_outflow_btc
            .scores
            .rmse
    );
    println!(
        "row7_cme_basis_rmse={:.4} cftc_pos_rmse={:.2} cftc_signed_rmse={:.2}",
        r1.row7_cme_basis_and_unwind
            .v2_cme_annualized_basis_pct
            .scores
            .rmse,
        cftc.positive_part_unwind.point_rmse_btc,
        cftc.signed_net_outflow.point_rmse_btc
    );
    println!(
        "row8_mnav_rmse={:.4}",
        r1.row8_corporate_treasury.daily_gross_mnav[0]
            .gross_mnav
            .scores
            .rmse
    );
    if let DisclosureScoringStatus::Scored(ref ev) = r1.row8_corporate_treasury.form_8k_sale_windows
    {
        println!("row8_8k_rmse={:.2}", ev.scores.rmse);
    }
    let tw = &r1.row9_binned_difficulty_curve.three_way_comparison;
    println!(
        "row9_joint_bins={:?} leg_eq_rmse={:.6} v2_eq_rmse={:.6} leg_w_rmse={:.6} v2_w_rmse={:.6}",
        tw.joint_bin_indices,
        tw.legacy_equal_bin_rmse,
        tw.v2_equal_bin_rmse,
        tw.legacy_realized_weighted_rmse,
        tw.v2_realized_weighted_rmse
    );
    println!(
        "row11_full_hhi_lb_rmse={:.6} row11_focus_hhi_lb_rmse={:.6} row11_bip110_476_ci=[{:.6}, {:.6}] row11_bip110_rmse={:.6}",
        r11.full_window_daily.hhi_entity_lb.scores.rmse,
        r11.focus_window_daily.hhi_entity_lb.scores.rmse,
        w476.clopper_pearson_lower,
        w476.clopper_pearson_upper,
        r11.bip110_window_scores.rmse
    );
    println!(
        "row12_v2_etf_vs_real_pos_rmse={:.2} row12_v2_comb_vs_real_pos_rmse={:.2}",
        r12.v2_etf_vs_realized_positive_scores.rmse,
        r12.v2_combined_vs_realized_positive_scores.rmse
    );
    Ok(())
}

#[test]
fn anti_look_ahead_rejects_bitf_in_ai_pivot_tickers() -> TestResult {
    let root = repo_root()?;
    let (v, hp, h) = load_base_fixture(&root, 1)?;
    let mut sp = scorecard_policy();
    sp.pure_play_tickers.retain(|&t| t != MinerTicker::Bitf);
    sp.ai_pivot_tickers.push(MinerTicker::Bitf);
    let err = match evaluate_table3_scorecard(&root, &v, &hp, &h, &sp) {
        Err(e) => e,
        Ok(_) => {
            return Err(
                "BITF was pure-play pre-cutoff and must be rejected in ai_pivot_tickers".into(),
            );
        }
    };
    assert!(matches!(
        err,
        ScorecardError::PreCutoffTickerCohortMismatch {
            ticker: MinerTicker::Bitf,
            ..
        }
    ));
    Ok(())
}

#[test]
fn tampered_provenance_and_missing_sale_window_fail_closed() -> TestResult {
    let root = repo_root()?;
    let (v, hp, h) = load_base_fixture(&root, 1)?;
    let sp = scorecard_policy();

    let mut wrong_manifest = sp.clone();
    wrong_manifest.evaluation_manifest_rel_path = CFTC_MANIFEST_PATH.into();
    assert!(
        matches!(evaluate_table3_scorecard(&root, &v, &hp, &h, &wrong_manifest),
        Err(ScorecardError::TamperedProvenance {detail}) if detail.contains("evaluation_manifest_rel_path"))
    );
    let mut wrong_pin = h.clone();
    wrong_pin.conditioning_provenance.evaluation_manifest_sha256 = "f".repeat(64);
    assert!(
        matches!(evaluate_table3_scorecard(&root, &v, &hp, &wrong_pin, &sp),
        Err(ScorecardError::TamperedProvenance {detail}) if detail.contains("evaluation_manifest_sha256"))
    );

    // 1. Tampered effective_config_sha256
    let mut h_bad = h.clone();
    h_bad.effective_config_sha256 = "0".repeat(64);
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v, &hp, &h_bad, &sp),
        Err(ScorecardError::TamperedProvenance { .. })
    ));

    // 2. Tampered scenario_id
    let mut h_bad = h.clone();
    h_bad.scenario_id = String::from("other-scenario");
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v, &hp, &h_bad, &sp),
        Err(ScorecardError::TamperedProvenance { .. })
    ));

    // 3. Tampered effective_policy_sha256
    let mut hp_bad = hp.clone();
    hp_bad.exit_cascade_window_days = 28;
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v, &hp_bad, &h, &sp),
        Err(ScorecardError::TamperedProvenance { .. })
    ));

    // 4. Causal boundary violation: evaluation_as_of_utc <= origin_cutoff_utc
    let mut sp_bad = sp.clone();
    sp_bad.evaluation_as_of_utc = String::from(CUTOFF_UTC);
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v, &hp, &h, &sp_bad),
        Err(ScorecardError::CausalBoundaryViolation { .. })
    ));

    // 5. Causal boundary violation: evaluation_as_of_utc > eval manifest cutoff
    let mut sp_bad = sp.clone();
    sp_bad.evaluation_as_of_utc = String::from("2026-12-07T00:00:00Z");
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v, &hp, &h, &sp_bad),
        Err(ScorecardError::CausalBoundaryViolation { .. })
    ));

    // 6. Missing 8-K sale window forecast in a genuinely sealed hindcast —
    // omitting EACH of the two windows in the July 6, 2026 filing!
    let dp = dataset_policy();
    let schedule_for_missing = load_verified_regime2_conditioning_schedule(
        &root,
        EVAL_MANIFEST_PATH,
        &dp,
        CUTOFF_UTC,
        HINDCAST_END_DATE,
    )?;
    for (label, target_start, target_end) in [
        ("first window", "2026-06-29", "2026-06-30"),
        ("second window", "2026-07-01", "2026-07-05"),
    ] {
        let mut hp_missing = hp.clone();
        hp_missing.override_paths = Some(2);
        let pos = hp_missing
            .corporate_sale_windows
            .iter()
            .position(|w| w.start_date_utc == target_start && w.end_date_utc == target_end)
            .ok_or_else(|| format!("missing July 6 {label} in fixture"))?;
        hp_missing.corporate_sale_windows.remove(pos);
        let h_missing = execute_regime2_hindcast(&v, &schedule_for_missing, &hp_missing)?;
        let err = match evaluate_table3_scorecard(&root, &v, &hp_missing, &h_missing, &sp) {
            Err(e) => e,
            Ok(_) => {
                return Err(format!(
                    "omitting July 6 {label} [{target_start}, {target_end}] must fail closed"
                )
                .into());
            }
        };
        assert!(matches!(
            err,
            ScorecardError::MissingSaleWindowForecast {
                ref entity_id,
                ref start_date_utc,
                ref end_date_utc,
            } if entity_id == "mstr-strategy"
                && start_date_utc == target_start
                && end_date_utc == target_end
        ));
    }

    // 7. Independent upstream verification and producer-binding boundary mutations
    let mut v_bad_cfg = v.clone();
    v_bad_cfg.config.engine1_daa.initial_difficulty *= 1.001;
    let mut h_match_cfg = h.clone();
    h_match_cfg.effective_config_sha256 = v_bad_cfg.config.canonical_effective_config_sha256();
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v_bad_cfg, &hp, &h_match_cfg, &sp),
        Err(ScorecardError::TamperedProvenance { .. })
    ));

    let mut v_bad_cutoff = v.clone();
    v_bad_cutoff.dataset_manifest.cutoff_utc = String::from("2026-02-16T23:59:59Z");
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v_bad_cutoff, &hp, &h, &sp),
        Err(ScorecardError::TamperedProvenance { .. })
    ));

    let mut h_bad_seed = h.clone();
    h_bad_seed.provenance.seed_hex = "a".repeat(64);
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v, &hp, &h_bad_seed, &sp),
        Err(ScorecardError::TamperedProvenance { .. })
    ));

    let mut h_bad_sched = h.clone();
    h_bad_sched.conditioning_provenance.schedule_sha256 = "b".repeat(64);
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v, &hp, &h_bad_sched, &sp),
        Err(ScorecardError::TamperedProvenance { .. })
    ));

    let mut h_bad_paths = h.clone();
    h_bad_paths.paths_executed += 1;
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v, &hp, &h_bad_paths, &sp),
        Err(ScorecardError::TamperedProvenance { .. })
    ));

    let mut h_bad_override = h.clone();
    h_bad_override.override_paths_configured = Some(32);
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v, &hp, &h_bad_override, &sp),
        Err(ScorecardError::TamperedProvenance { .. })
    ));

    let mut hp_bad_bound = hp.clone();
    if let Some(ref mut b) = hp_bad_bound.expected_experiment_boundary {
        b.expected_end_date_utc = String::from("2026-12-05");
    }
    let mut h_match_bound = h.clone();
    h_match_bound.effective_policy_sha256 = hp_bad_bound.effective_policy_sha256();
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v, &hp_bad_bound, &h_match_bound, &sp),
        Err(ScorecardError::TamperedProvenance { .. })
    ));

    // Later max_calibration_cutoff_utc than declared origin cutoff (even with refreshed hash)
    let mut hp_later_cutoff = hp.clone();
    hp_later_cutoff.max_calibration_cutoff_utc = String::from("2026-02-18T23:59:59Z");
    let mut h_later_cutoff = h.clone();
    h_later_cutoff.effective_policy_sha256 = hp_later_cutoff.effective_policy_sha256();
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v, &hp_later_cutoff, &h_later_cutoff, &sp),
        Err(ScorecardError::TamperedProvenance { .. })
    ));

    // Swapped cohort indices (even with refreshed effective_policy_sha256)
    let mut hp_swapped = hp.clone();
    core::mem::swap(
        &mut hp_swapped.ai_pivot_cohort_indices,
        &mut hp_swapped.pure_play_cohort_indices,
    );
    let mut h_swapped = h.clone();
    h_swapped.effective_policy_sha256 = hp_swapped.effective_policy_sha256();
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v, &hp_swapped, &h_swapped, &sp),
        Err(ScorecardError::TamperedProvenance { .. })
    ));

    // Tampered step-grid metadata and tampered forecast value rejected by producer seal
    let mut h_bad_dt = h.clone();
    h_bad_dt.time_step_hours *= 2.0;
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v, &hp, &h_bad_dt, &sp),
        Err(ScorecardError::TamperedProvenance { .. })
    ));

    let mut h_bad_spd = h.clone();
    h_bad_spd.steps_per_day += 1;
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v, &hp, &h_bad_spd, &sp),
        Err(ScorecardError::TamperedProvenance { .. })
    ));

    let mut h_bad_steps = h.clone();
    h_bad_steps.total_steps_per_path += 1;
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v, &hp, &h_bad_steps, &sp),
        Err(ScorecardError::TamperedProvenance { .. })
    ));

    let mut h_bad_fc = h.clone();
    h_bad_fc.daily[0].spot_btc_close_usd.point_mean += 1.0;
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v, &hp, &h_bad_fc, &sp),
        Err(ScorecardError::TamperedProvenance { .. })
    ));

    // Unrepresentable bootstrap replication count rejected immediately without panicking
    let mut sp_huge_reps = sp.clone();
    sp_huge_reps.bootstrap_sessions.replications = usize::MAX;
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v, &hp, &h, &sp_huge_reps),
        Err(ScorecardError::InvalidPolicy { .. })
    ));

    // 8. Wrong CIK, extra unconfigured treasury, and post-production duplicated forecast key
    let mut sp_wrong_cik = sp.clone();
    sp_wrong_cik.treasury_entity_ciks =
        vec![(String::from("mstr-strategy"), String::from("0001050447"))];
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v, &hp, &h, &sp_wrong_cik),
        Err(ScorecardError::TreasuryEntityCikMismatch { .. })
    ));

    let mut sp_extra_ent = sp.clone();
    sp_extra_ent
        .treasury_entity_ciks
        .push((String::from("extra-entity"), String::from("0009999999")));
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v, &hp, &h, &sp_extra_ent),
        Err(ScorecardError::InvalidPolicy { .. })
    ));

    let mut h_dup_fc = h.clone();
    let dup = h_dup_fc.corporate_sale_windows[0].clone();
    h_dup_fc.corporate_sale_windows.push(dup);
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v, &hp, &h_dup_fc, &sp),
        Err(ScorecardError::TamperedProvenance { .. })
    ));

    // 9. Contiguous Row 12 exit-cascade window geometry checks
    let mut h_r12_omit = h.clone();
    h_r12_omit.exit_cascade_months.pop();
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v, &hp, &h_r12_omit, &sp),
        Err(ScorecardError::TamperedProvenance { .. })
    ));

    let mut h_r12_short = h.clone();
    h_r12_short.exit_cascade_months[0].end_date_utc =
        h_r12_short.exit_cascade_months[0].start_date_utc.clone();
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v, &hp, &h_r12_short, &sp),
        Err(ScorecardError::TamperedProvenance { .. })
    ));

    let mut h_r12_rev = h.clone();
    let s0 = h_r12_rev.exit_cascade_months[0].start_date_utc.clone();
    let e0 = h_r12_rev.exit_cascade_months[0].end_date_utc.clone();
    h_r12_rev.exit_cascade_months[0].start_date_utc = e0;
    h_r12_rev.exit_cascade_months[0].end_date_utc = s0;
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v, &hp, &h_r12_rev, &sp),
        Err(ScorecardError::TamperedProvenance { .. })
    ));

    let mut h_r12_rem = h.clone();
    h_r12_rem.exit_cascade_trailing_remainder_days += 1;
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v, &hp, &h_r12_rem, &sp),
        Err(ScorecardError::TamperedProvenance { .. })
    ));

    // 10. Structural integrity checks (removed treasury, swapped cohorts, bad epoch ordinal, increasing completion)
    let mut h_no_tr = h.clone();
    h_no_tr.daily[0].corporate_treasuries.clear();
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v, &hp, &h_no_tr, &sp),
        Err(ScorecardError::TamperedProvenance { .. })
    ));

    let mut h_swap_c = h.clone();
    h_swap_c.daily[0].cohorts.swap(0, 1);
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v, &hp, &h_swap_c, &sp),
        Err(ScorecardError::TamperedProvenance { .. })
    ));

    if !h.completed_epochs.is_empty() {
        let mut h_bad_ord = h.clone();
        h_bad_ord.completed_epochs[0].epoch_ordinal = 2;
        assert!(matches!(
            evaluate_table3_scorecard(&root, &v, &hp, &h_bad_ord, &sp),
            Err(ScorecardError::TamperedProvenance { .. })
        ));
    }
    if h.completed_epochs.len() >= 2 {
        let mut h_inc_frac = h.clone();
        h_inc_frac.completed_epochs[0].completion_fraction = 0.5;
        h_inc_frac.completed_epochs[1].completion_fraction = 0.75;
        assert!(matches!(
            evaluate_table3_scorecard(&root, &v, &hp, &h_inc_frac, &sp),
            Err(ScorecardError::TamperedProvenance { .. })
        ));
    }

    // 11. Focus window outside hindcast window
    let mut sp_bad = sp.clone();
    sp_bad.row11_focus_window_end_utc = String::from("2026-12-07");
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v, &hp, &h, &sp_bad),
        Err(ScorecardError::InvalidPolicy { .. })
    ));

    // 12. Row 10 period outside hindcast window
    let mut sp_bad = sp.clone();
    sp_bad.row10_filing_period_end_dates_utc = vec![String::from("2026-01-31")];
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v, &hp, &h, &sp_bad),
        Err(ScorecardError::InvalidPolicy { .. })
    ));

    // 13. Configured treasury missing from treasury_entity_ciks
    let mut sp_bad = sp;
    sp_bad.treasury_entity_ciks = vec![(String::from("other-entity"), String::from("0001050446"))];
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v, &hp, &h, &sp_bad),
        Err(ScorecardError::InvalidPolicy { .. })
    ));

    Ok(())
}

#[test]
fn producer_seal_rejects_mutated_outputs_and_digest_covers_all_normative_leaves() -> TestResult {
    let root = repo_root()?;
    let (v, hp, mut h) = load_base_fixture(&root, 1)?;
    let sp = scorecard_policy();

    let base_rep = evaluate_table3_scorecard(&root, &v, &hp, &h, &sp)?;
    let mark_bin = base_rep.row10_miner_capitulation.period_evaluations[0].mark_bin_index;

    // Post-production mutations to epoch forecasts or cohort price bins must fail the producer seal.
    if !h.completed_epochs.is_empty() {
        let mut h_tampered_epoch = h.clone();
        h_tampered_epoch.completed_epochs[0]
            .new_difficulty
            .point_mean = 144_398_401_518_100.9;
        assert!(matches!(
            evaluate_table3_scorecard(&root, &v, &hp, &h_tampered_epoch, &sp),
            Err(ScorecardError::TamperedProvenance { .. })
        ));
    }

    let curve = &mut h.binned_cohort_capitulation[0].permanent_insolvency_curve;
    let removed = curve.bins[mark_bin].sample_count;
    curve.bins[mark_bin].sample_count = 0;
    curve.bins[mark_bin].conditional_mean = None;
    curve.in_grid_count -= removed;
    assert!(matches!(
        evaluate_table3_scorecard(&root, &v, &hp, &h, &sp),
        Err(ScorecardError::TamperedProvenance { .. })
    ));

    // canonical_report_digest changes when any nested normative outcome or metadata field changes.
    let d0 = base_rep.scorecard_digest_sha256.clone();
    assert_eq!(canonical_report_digest(&base_rep), d0);

    // Keep every cadence failure distinguishable even with identical human-readable detail.
    use powsec_core::cadence::CadenceError as C;
    let mut broken = base_rep.clone();
    let mut seen = std::collections::BTreeSet::from([d0.clone()]);
    for error in [
        C::TooFewObservations,
        C::InvalidUtcDate { index: 3 },
        C::NonIncreasingUtcDate { index: 3 },
        C::CalendarDayGap {
            index: 3,
            missing_days: 1,
        },
        C::CalendarDayGap {
            index: 3,
            missing_days: 2,
        },
        C::NonIncreasingStep { index: 3 },
        C::StepGap {
            index: 3,
            missing_steps: 1,
        },
        C::StepGap {
            index: 3,
            missing_steps: 2,
        },
        C::UnexpectedClosedSessionObservation { index: 3 },
        C::MissingGridObservation { index: 3 },
        C::MissingActiveSessionObservation { index: 3 },
        C::NonFiniteLoss { index: 3 },
        C::NonFiniteLoss { index: 4 },
    ] {
        broken.row1_spot_btc.v2_spot_btc_close_usd.inference =
            CadenceInferenceReport::BrokenCadence {
                error,
                missing_active_slots: 1,
                detail: "cadence failure".into(),
            };
        assert!(seen.insert(canonical_report_digest(&broken)), "{error:?}");
    }

    let mut m = base_rep.clone();
    m.row5_ai_equity_spread
        .v2_equity_spread_bootstrap_ci
        .rmse
        .upper += 1.0e-6;
    assert_ne!(canonical_report_digest(&m), d0);

    let mut m = base_rep.clone();
    m.row5_ai_equity_spread.ai_pivot_tickers.pop();
    assert_ne!(canonical_report_digest(&m), d0);

    let mut m = base_rep.clone();
    m.row9_binned_difficulty_curve
        .legacy_v1_vs_realized
        .equal_bin_rmse += 1.0e-6;
    assert_ne!(canonical_report_digest(&m), d0);

    let mut m = base_rep.clone();
    m.row9_binned_difficulty_curve
        .realized_curve
        .above_grid_count += 1;
    assert_ne!(canonical_report_digest(&m), d0);

    let mut m = base_rep.clone();
    m.row10_miner_capitulation.period_evaluations[0].v2_insolvency_curve_at_mark =
        PriceBinAtMarkStatus::UnpopulatedMarkBin {
            bin_index: mark_bin,
            mark_btc_usd: 50_000.0,
        };
    assert_ne!(canonical_report_digest(&m), d0);

    // Row 10 leaf mutation: rows[0].model_capitulation_prob
    let mut m = base_rep.clone();
    m.row10_miner_capitulation.period_evaluations[0]
        .v2_date_matched_insolvency
        .rows[0]
        .model_capitulation_prob += 1.0e-6;
    assert_ne!(canonical_report_digest(&m), d0);

    // Row 10 leaf mutation: unmatched_miners
    let mut m = base_rep.clone();
    m.row10_miner_capitulation.period_evaluations[0]
        .v2_date_matched_insolvency
        .unmatched_miners
        .push(LegacyNamedMiner::Mara);
    assert_ne!(canonical_report_digest(&m), d0);

    let mut m = base_rep.clone();
    if let ConcentrationPerturbationEvaluation::Matched(ref mut mc) = m
        .row11_pool_concentration_and_bip110
        .empirical_focus_perturbation_match
    {
        mc.nakamoto_coeff_spearman = Some(0.123456);
    }
    assert_ne!(canonical_report_digest(&m), d0);

    // Row 11 leaf mutation: bip110_windows[0].v2_window_signaling_share.sample_count
    let mut m = base_rep.clone();
    m.row11_pool_concentration_and_bip110.bip110_windows[0]
        .v2_window_signaling_share
        .sample_count += 1;
    assert_ne!(canonical_report_digest(&m), d0);

    // Row 12 leaf mutation: v2_combined_exit_vs_legacy.rows[0].monthly_signed_difference_btc
    let mut m = base_rep.clone();
    m.row12_compliance_exit_cascade
        .v2_combined_exit_vs_legacy
        .rows[0]
        .monthly_signed_difference_btc += 1.0;
    assert_ne!(canonical_report_digest(&m), d0);

    // CadenceKind bound mutation on Row 1 verified inference metadata
    let mut m = base_rep.clone();
    if let CadenceInferenceReport::Verified {
        cadence: CadenceKind::UtcCalendarDay { end_date_utc, .. },
        ..
    } = &mut m.row1_spot_btc.v2_spot_btc_close_usd.inference
    {
        *end_date_utc = String::from("2026-12-05");
    }
    assert_ne!(canonical_report_digest(&m), d0);

    // LegacyCalendarStatus reason string mutation on Row 1
    let mut m = base_rep.clone();
    let LegacyCalendarStatus::NotApplicable { ref mut reason } =
        m.row1_spot_btc.legacy_calendar_status;
    *reason = "modified legacy calendar reason";
    assert_ne!(canonical_report_digest(&m), d0);

    // DisclosureScoringStatus::UnavailableInPrimaryDisclosures detail string mutation on Row 7
    let mut m = base_rep.clone();
    if let DisclosureScoringStatus::UnavailableInPrimaryDisclosures { ref mut detail, .. } =
        m.row7_cme_basis_and_unwind.daily_basis_unwind_disclosure
    {
        detail.push_str(" (modified)");
    } else {
        return Err("expected Row 7 daily basis unwind to be unavailable".into());
    }
    assert_ne!(canonical_report_digest(&m), d0);

    let mut m = base_rep.clone();
    m.row2_hashrate_and_difficulty.listed_miner_operational_ehs =
        QuarterlyCohortUnmappedDisclosureStatus::DisclosedInQuarterlyFilingsUnmappedToAggregatedCohorts {
            eligible_filings_checked: 27,
            disclosed_filings_count: 1,
        };
    assert_ne!(canonical_report_digest(&m), d0);

    let mut m = base_rep;
    m.row8_corporate_treasury.daily_btc_sales_disclosure =
        DailyDisclosureEvaluation::UnavailableInReleasedPrimaryDisclosures {
            eligible_records_checked: 291,
        };
    assert_ne!(canonical_report_digest(&m), d0);

    Ok(())
}

#[test]
fn bootstrap_percentile_floor_is_inclusive_and_specific_to_daily_and_session_cadences() -> TestResult
{
    let mut policy = scorecard_policy();
    policy.bootstrap_ci_alpha = 0.125;
    policy.max_bootstrap_replications = 16;
    policy.bootstrap_daily.replications = 16;
    policy.bootstrap_sessions.replications = 16;
    policy.bootstrap_epochs.replications = 2;
    policy.bootstrap_cftc_weeks.replications = 2;
    policy.validate()?;
    for (label, count) in [
        ("bootstrap_daily", 15),
        ("bootstrap_sessions", 15),
        ("bootstrap_epochs", 1),
        ("bootstrap_cftc_weeks", 1),
    ] {
        for invalid in [count, 17] {
            let mut p = policy.clone();
            let cadence = match label {
                "bootstrap_daily" => &mut p.bootstrap_daily,
                "bootstrap_sessions" => &mut p.bootstrap_sessions,
                "bootstrap_epochs" => &mut p.bootstrap_epochs,
                _ => &mut p.bootstrap_cftc_weeks,
            };
            cadence.replications = invalid;
            assert!(
                matches!(p.validate(), Err(ScorecardError::InvalidPolicy { detail })
                if detail.starts_with(label) && detail.contains("replications"))
            );
        }
    }
    policy.bootstrap_ci_alpha = 0.125_f64.next_down();
    assert!(policy.validate().is_err());
    Ok(())
}

#[test]
fn issuer_bindings_reject_either_duplicate_and_require_exact_ascii_ciks() -> TestResult {
    for (entity, cik, reason) in [
        ("", "0000000007", "trimmed"),
        (" other", "0000000007", "trimmed"),
        ("other", "000000007", "10 ASCII"),
        ("other", "00000000007", "10 ASCII"),
        ("other", "00000000a7", "10 ASCII"),
        ("mstr-strategy", "0000000007", "duplicate treasury entity"),
        ("other", "0001050446", "duplicate treasury issuer"),
    ] {
        let mut p = scorecard_policy();
        p.treasury_entity_ciks.push((entity.into(), cik.into()));
        assert!(
            matches!(p.validate(), Err(ScorecardError::InvalidPolicy { detail })
            if detail.contains(reason))
        );
    }
    let mut p = scorecard_policy();
    p.treasury_entity_ciks
        .push(("other".into(), "0000000007".into()));
    p.validate()?;
    Ok(())
}

#[test]
fn scorecard_manifest_and_ticker_guards_reject_one_invalid_field_at_a_time() {
    let reject = |change: fn(&mut Table3ScorecardPolicy), label: &str| {
        let mut p = scorecard_policy();
        change(&mut p);
        assert!(
            matches!(p.validate(), Err(ScorecardError::InvalidPolicy { detail })
            if detail.contains(label))
        );
    };
    reject(
        |p| p.evaluation_manifest_rel_path.clear(),
        "evaluation_manifest",
    );
    reject(
        |p| p.evaluation_manifest_rel_path.push(' '),
        "evaluation_manifest",
    );
    reject(
        |p| p.cftc_cot_manifest_rel_path.clear(),
        "cftc_cot_manifest",
    );
    reject(
        |p| p.cftc_cot_manifest_rel_path.push(' '),
        "cftc_cot_manifest",
    );
    reject(|p| p.ai_pivot_tickers.push(MinerTicker::Cifr), "duplicate");
    reject(|p| p.pure_play_tickers.push(MinerTicker::Mara), "duplicate");
    reject(|p| p.pure_play_tickers.push(MinerTicker::Cifr), "both");
}

#[test]
fn binomial_exact_interior_and_extreme_tails_are_enclosed_at_the_trial_cap() -> TestResult {
    // At p=1/4, P(X>=2) for four trials is (54+12+1)/256; reflect for the upper tail.
    let tol = 1.0e-10;
    let (lo, hi) = clopper_pearson_binomial_ci(2, 4, 134.0 / 256.0, tol, 4)?;
    assert!((0.25 - tol..=0.25).contains(&lo));
    assert!((0.75..=0.75 + tol).contains(&hi));
    let (lo, hi) = clopper_pearson_binomial_ci(5, 5, 1.0 / 16.0, tol, 5)?;
    assert!((0.5 - tol..=0.5).contains(&lo));
    assert_eq!(hi, 1.0);
    let (lo, hi) = clopper_pearson_binomial_ci(0, 5, 1.0 / 16.0, tol, 5)?;
    assert_eq!(lo, 0.0);
    assert!((0.5..=0.5 + tol).contains(&hi));
    Ok(())
}

#[test]
fn binomial_single_domain_violations_identify_the_offending_parameter() -> TestResult {
    let tol = 1.0e-6_f64;
    clopper_pearson_binomial_ci(3, 7, 0.1, tol, 7)?;
    for (k, n, alpha, width, cap, reason) in [
        (0, 0, 0.1, tol, 7, "trials"),
        (3, 8, 0.1, tol, 7, "trials"),
        (8, 7, 0.1, tol, 7, "successes"),
        (3, 7, 0.0, tol, 7, "alpha"),
        (3, 7, 1.0, tol, 7, "alpha"),
        (3, 7, f64::NAN, tol, 7, "alpha"),
        (3, 7, 0.1, 0.0, 7, "abs_tol"),
        (3, 7, 0.1, tol.next_up(), 7, "abs_tol"),
        (3, 7, 0.1, f64::NAN, 7, "abs_tol"),
    ] {
        assert!(
            matches!(clopper_pearson_binomial_ci(k, n, alpha, width, cap),
            Err(ScorecardError::BinomialDomain { detail }) if detail.starts_with(reason))
        );
    }
    Ok(())
}

#[test]
fn scorecard_row_diagnostics_keep_context_without_inventing_sources() {
    use ScorecardError as E;
    use std::error::Error;
    let cases = [
        (
            E::InvalidPolicy {
                detail: "limit".into(),
            },
            "invalid scorecard policy: limit",
        ),
        (
            E::TamperedProvenance {
                detail: "seed".into(),
            },
            "tampered provenance: seed",
        ),
        (
            E::CausalBoundaryViolation {
                detail: "late".into(),
            },
            "causal boundary violation: late",
        ),
        (
            E::PreCutoffTickerCohortMismatch {
                ticker: MinerTicker::Mara,
                detail: "pivot".into(),
            },
            "pre-cutoff ticker cohort mismatch for MARA: pivot",
        ),
        (
            E::BaselineDifficultyMismatch {
                scenario_initial_difficulty: 9.0,
                dataset_origin_difficulty: 8.0,
                rel_diff: 0.125,
                max_rel_tol: 0.1,
            },
            "baseline difficulty mismatch: scenario=9 vs dataset=8 (rel_diff=0.125 > 0.1)",
        ),
        (
            E::EpochBoundaryMismatch {
                detail: "height".into(),
            },
            "epoch boundary mismatch: height",
        ),
        (
            E::MissingSaleWindowForecast {
                entity_id: "firm".into(),
                start_date_utc: "2026-03-01".into(),
                end_date_utc: "2026-03-05".into(),
            },
            "missing corporate sale window forecast for firm [2026-03-01, 2026-03-05]",
        ),
        (
            E::TreasuryEntityCikMismatch {
                entity_id: "firm".into(),
                policy_cik: "0000000001".into(),
                expected_cik: Some("0000000002".into()),
                detail: "wrong issuer".into(),
            },
            "treasury entity/CIK mismatch for `firm` (policy_cik=`0000000001`, expected_cik=Some(\"0000000002\")): wrong issuer",
        ),
        (
            E::MissingActiveObservation {
                context: "row 5".into(),
                key: "session".into(),
            },
            "missing active observation in row 5 for `session`",
        ),
        (
            E::ConcentrationPerturbationOutOfBounds {
                scenario: "shift".into(),
                shifted_top_share: 1.25,
            },
            "concentration perturbation out of bounds for `shift`: shifted_top_share=1.25",
        ),
        (
            E::BinomialDomain {
                detail: "trials".into(),
            },
            "binomial CI domain error: trials",
        ),
    ];
    for (error, message) in cases {
        assert_eq!(error.to_string(), message);
        assert!(error.source().is_none());
    }
}

#[test]
fn scorecard_wrappers_preserve_typed_sources_and_row_labels() {
    use ScorecardError as E;
    use powsec_core::{
        alignment::AlignmentError,
        cadence::CadenceError,
        consensus::ConsensusError,
        dataset::DatasetError,
        inference::InferenceError,
        legacy_matching::LegacyMatchingError,
        legacy_v1::LegacyV1Error,
        scoring::{PairLossError, RankError, ScoringError},
    };
    use std::error::Error;
    fn check<T: Error + 'static>(inner: T, wrap: impl FnOnce(T) -> ScorecardError, label: &str) {
        let message = inner.to_string();
        let error = wrap(inner);
        assert_eq!(error.to_string(), format!("{label}: {message}"));
        assert!(
            error
                .source()
                .is_some_and(|s| s.is::<T>() && s.to_string() == message)
        );
    }
    check(
        DatasetError::InvalidVerificationPolicy,
        E::Dataset,
        "dataset error",
    );
    check(ConsensusError::InvalidHex, E::Consensus, "consensus error");
    check(
        LegacyV1Error::InvalidTolerance,
        E::LegacyV1,
        "legacy v1 error",
    );
    check(
        LegacyMatchingError::NoMatchedPopulatedBins,
        E::LegacyMatching,
        "legacy matching error",
    );
    check(
        AlignmentError::DuplicateForecast(3),
        |source| E::Alignment {
            context: "spot".into(),
            source,
        },
        "alignment error in spot",
    );
    check(
        ScoringError::NonFinite(4),
        |source| E::Scoring {
            context: "fees".into(),
            source,
        },
        "scoring error in fees",
    );
    check(
        PairLossError::ObservedMismatch,
        |source| E::PairLoss {
            context: "basis".into(),
            source,
        },
        "pair loss error in basis",
    );
    check(
        CadenceError::MissingGridObservation { index: 5 },
        |source| E::Cadence {
            context: "sessions".into(),
            source,
        },
        "cadence error in sessions",
    );
    check(
        InferenceError::InvalidLag,
        |source| E::Inference {
            context: "epochs".into(),
            source,
        },
        "inference error in epochs",
    );
    check(
        RankError { index: 6 },
        |source| E::Rank {
            context: "bins".into(),
            source,
        },
        "rank error in bins",
    );
}

#[test]
fn scorecard_policy_rejects_incomplete_legacy_bindings_and_invalid_limits() -> TestResult {
    let base = scorecard_policy();
    base.validate()?;
    let reject = |field: &str, change: fn(&mut Table3ScorecardPolicy)| {
        let mut p = base.clone();
        change(&mut p);
        let result = p.validate();
        assert!(
            matches!(&result, Err(ScorecardError::InvalidPolicy{detail}) if detail.contains(field)),
            "{field}: {result:?}"
        );
    };
    reject("legacy_miner_cohort_indices", |p| {
        p.legacy_miner_cohort_indices.pop();
    });
    reject("duplicate LegacyNamedMiner", |p| {
        p.legacy_miner_cohort_indices[5].0 = LegacyNamedMiner::Mara
    });
    reject("row10_filing_period_end_dates_utc", |p| {
        p.row10_filing_period_end_dates_utc.clear()
    });
    reject("strictly ascending", |p| {
        p.row10_filing_period_end_dates_utc.swap(1, 2)
    });
    reject("max_binomial_window_blocks", |p| {
        p.max_binomial_window_blocks = 0
    });
    reject("binomial_ci_abs_tol", |p| p.binomial_ci_abs_tol = 0.0);
    reject("binomial_ci_abs_tol", |p| p.binomial_ci_abs_tol = f64::NAN);
    reject("baseline_difficulty_rel_tol", |p| {
        p.baseline_difficulty_rel_tol = -0.0
    });
    reject("baseline_difficulty_rel_tol", |p| {
        p.baseline_difficulty_rel_tol = f64::NAN
    });
    reject("max_bootstrap_replications", |p| {
        p.max_bootstrap_replications = usize::MAX
    });
    reject("bootstrap_epochs.mean_block_length", |p| {
        p.bootstrap_epochs.mean_block_length = 0
    });
    reject("bootstrap_cftc_weeks.replications", |p| {
        p.bootstrap_cftc_weeks.replications = 1
    });
    let mut minimal = base;
    minimal.max_binomial_window_blocks = 1;
    minimal.bootstrap_ci_alpha = 0.5;
    minimal.max_bootstrap_replications = 4;
    minimal.bootstrap_daily.replications = 4;
    minimal.bootstrap_sessions.replications = 4;
    minimal.bootstrap_epochs.replications = 2;
    minimal.bootstrap_cftc_weeks.replications = 2;
    minimal.validate()?;
    minimal.legacy_policy.cascade_conservation_abs_tol = f64::NAN;
    assert!(matches!(
        minimal.validate(),
        Err(ScorecardError::LegacyV1(
            powsec_core::legacy_v1::LegacyV1Error::InvalidTolerance
        ))
    ));
    Ok(())
}

#[test]
fn scorecard_policy_digest_distinguishes_cadence_seed_lag_and_issuer_identity() {
    let base = scorecard_policy();
    let digest = base.effective_scorecard_policy_sha256();
    assert_eq!(digest.len(), 64);
    let mut digests = std::collections::BTreeSet::from([digest]);
    let mut distinct = |change: fn(&mut Table3ScorecardPolicy)| {
        let mut p = base.clone();
        change(&mut p);
        assert!(digests.insert(p.effective_scorecard_policy_sha256()));
    };
    distinct(|p| p.bootstrap_daily.seed[31] ^= 1);
    distinct(|p| p.bootstrap_sessions.mean_block_length += 1);
    distinct(|p| p.bootstrap_epochs.replications += 1);
    distinct(|p| p.bootstrap_cftc_weeks.seed[0] ^= 1);
    distinct(|p| p.hac_max_lag_daily += 1);
    distinct(|p| p.hac_max_lag_sessions += 1);
    distinct(|p| p.hac_max_lag_epochs += 1);
    distinct(|p| p.hac_max_lag_cftc_weeks += 1);
    distinct(|p| p.treasury_entity_ciks[0].1 = "0001050447".into());
    distinct(|p| p.legacy_miner_cohort_indices[0].1 = 0);
    distinct(|p| p.row10_filing_period_end_dates_utc[0] = "2026-03-30".into());
    distinct(|p| p.consensus_replay_policy.pow_params.bip54_timewarp = None);
    distinct(|p| {
        p.consensus_replay_policy
            .pow_params
            .bip94_boundary_grace_seconds = None
    });
    distinct(|p| p.binomial_ci_abs_tol = p.binomial_ci_abs_tol.next_up());
}
