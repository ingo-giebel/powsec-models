// Contract source: concept/CONCEPT.md
//! Gate `M3.2` integration suite matching the immutable SHA-256-verified `v1.2.0` (`legacy_v1`)
//! stress-curve bins and scenario rows against the SHA-256-verified `empirical-m3-eval-20261206-r2`
//! evaluation corpus (`CONCEPT.md` §§4.1–4.2 Table 3 Rows 9–12, `PSM-REQ-002`).

use std::collections::BTreeMap;
use std::path::{Path, PathBuf};

use powsec_core::dataset::{
    DatasetVerificationPolicy, load_verified_btc_spot_and_ai_index_daily,
    load_verified_daily_chain_stats, load_verified_daily_pool_snapshots,
    load_verified_etf_and_cme_flows, load_verified_public_miner_filings,
};
use powsec_core::legacy_matching::{
    ConcentrationScenarioCandidate, ExitCascadeMonthCandidate, LegacyNamedMiner, PriceBinGrid,
    PriceBinGridPolicy, PriceBinPlacement, PriceOutcomeSample, bin_conditional_means,
    bin_legacy_stress_test_curves, compare_binned_conditional_curves,
    match_hashrate_concentration_scenarios, match_institutional_exit_cascade_months,
    match_legacy_miners_to_released_filings,
};
use powsec_core::legacy_v1::{
    LEGACY_V1_RELEASE_DATE_UTC, LegacyV1VerificationPolicy, load_verified_legacy_v1_baseline,
};

const EVAL_MANIFEST: &str = "data/empirical-m3-eval-20261206-r2-manifest.json";
const POST_CUTOFF_START: &str = "2026-02-18";
const EVAL_END: &str = "2026-12-06";
const EVAL_CUTOFF_MS: i64 = 1_796_601_599_000;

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

fn legacy_policy() -> LegacyV1VerificationPolicy {
    LegacyV1VerificationPolicy {
        provenance_rel_path: String::from("legacy/PROVENANCE.md"),
        cascade_conservation_abs_tol: 1.0e-9,
    }
}

fn stress_grid() -> Result<PriceBinGrid, Box<dyn std::error::Error>> {
    Ok(PriceBinGrid::from_policy(PriceBinGridPolicy {
        lower_bound_usd: 20_000.0,
        bin_width_usd: 5_000.0,
        bin_count: 16,
    })?)
}

fn is_post_cutoff(date_utc: &str) -> bool {
    (POST_CUTOFF_START..=EVAL_END).contains(&date_utc)
}

#[test]
fn legacy_stress_grid_partitions_50_rows_and_matches_row9_difficulty_ratio()
-> Result<(), Box<dyn std::error::Error>> {
    let root = repo_root()?;
    let legacy = load_verified_legacy_v1_baseline(&root, &legacy_policy())?;
    let grid = stress_grid()?;
    let binned_legacy = bin_legacy_stress_test_curves(&grid, &legacy.stress_test)?;

    // Exact 50 = 4 + 14*3 + 4 row partition across 16 $5k bins [20k, 100k].
    assert_eq!(binned_legacy.difficulty_factor.in_grid_count, 50);
    assert_eq!(binned_legacy.difficulty_factor.below_grid_count, 0);
    assert_eq!(binned_legacy.difficulty_factor.above_grid_count, 0);
    assert_eq!(binned_legacy.difficulty_factor.bins[0].sample_count, 4);
    assert!(!binned_legacy.difficulty_factor.bins[0].upper_inclusive);
    for bin in &binned_legacy.difficulty_factor.bins[1..15] {
        assert_eq!(bin.sample_count, 3);
        assert!(!bin.upper_inclusive);
    }
    assert_eq!(binned_legacy.difficulty_factor.bins[15].sample_count, 4);
    assert!(binned_legacy.difficulty_factor.bins[15].upper_inclusive);

    let policy = dataset_policy();
    let t1 = load_verified_daily_chain_stats(&root, EVAL_MANIFEST, &policy)?;
    let t2 = load_verified_btc_spot_and_ai_index_daily(&root, EVAL_MANIFEST, &policy)?;

    let d0 = t1
        .iter()
        .find(|row| row.date_utc == LEGACY_V1_RELEASE_DATE_UTC)
        .map(|row| row.difficulty_close)
        .ok_or("missing 2026-02-17 baseline difficulty_close")?;
    assert!(d0.is_finite() && d0 > 0.0);

    let diff_by_date: BTreeMap<&str, f64> = t1
        .iter()
        .map(|row| (row.date_utc.as_str(), row.difficulty_close))
        .collect();

    let mut samples = Vec::new();
    for obs in &t2.daily_observations {
        if !is_post_cutoff(&obs.date_utc) {
            continue;
        }
        let price = obs.btc_close_usd;
        let d_t = *diff_by_date
            .get(obs.date_utc.as_str())
            .ok_or("missing post-cutoff difficulty_close")?;
        samples.push(PriceOutcomeSample {
            btc_price_usd: price,
            outcome: d_t / d0,
        });
    }
    assert_eq!(samples.len(), 292);

    let realized = bin_conditional_means(&grid, &samples)?;
    assert_eq!(realized.in_grid_count, 292);
    assert_eq!(realized.below_grid_count, 0);
    assert_eq!(realized.above_grid_count, 0);

    // Orient the frozen v1.2.0 model as candidate and empirical observations as reference so
    // reference_weighted_rmse weights by the observed sample counts across the 292 days.
    let cmp = compare_binned_conditional_curves(&binned_legacy.difficulty_factor, &realized)?;
    assert_eq!(cmp.matched_bin_count, 10);
    assert_eq!(cmp.skipped_candidate_only_bins, 6);
    assert_eq!(cmp.skipped_reference_only_bins, 0);
    assert_eq!(cmp.skipped_both_empty_bins, 0);
    // Populated bins are strictly [40k, 90k), i.e., indices 4..=13.
    let bin_indices: Vec<usize> = cmp.matched_bins.iter().map(|b| b.bin_index).collect();
    assert_eq!(bin_indices, (4..=13).collect::<Vec<_>>());
    let ref_counts: Vec<usize> = cmp.matched_bins.iter().map(|b| b.reference_count).collect();
    assert_eq!(ref_counts, vec![1, 2, 1, 13, 76, 44, 35, 66, 49, 5]);
    assert_eq!(ref_counts.iter().sum::<usize>(), 292);
    assert!((cmp.reference_weighted_rmse - 0.276_742_871_133_935).abs() < 1.0e-12);
    assert!((cmp.equal_bin_rmse - 0.365_638_121_846_335).abs() < 1.0e-12);
    assert!((cmp.mean_signed_difference - (-0.342_793_932_221_901)).abs() < 1.0e-12);
    let rho = cmp
        .spearman_rank_agreement
        .ok_or("expected defined Row 9 Spearman rank agreement")?;
    assert!((rho - (-0.742_387_174_159_217)).abs() < 1.0e-12);
    Ok(())
}

#[test]
fn row10_six_firm_sec_xbrl_contrast_preserves_missing_operational_ehs()
-> Result<(), Box<dyn std::error::Error>> {
    let root = repo_root()?;
    let legacy = load_verified_legacy_v1_baseline(&root, &legacy_policy())?;
    let grid = stress_grid()?;
    let binned_legacy = bin_legacy_stress_test_curves(&grid, &legacy.stress_test)?;
    let policy = dataset_policy();
    let filings = load_verified_public_miner_filings(&root, EVAL_MANIFEST, &policy)?;
    let t2 = load_verified_btc_spot_and_ai_index_daily(&root, EVAL_MANIFEST, &policy)?;

    let mark_2026_09_30 = t2
        .daily_observations
        .iter()
        .find(|row| row.date_utc == "2026-09-30")
        .map(|row| row.btc_close_usd)
        .ok_or("missing 2026-09-30 BTC spot mark")?;

    // Classify the observed 2026-09-30 BTC spot mark ($83,556.14) into bin 12 ([$80k, $85k)).
    let mark_bin = match grid.classify_price(mark_2026_09_30)? {
        PriceBinPlacement::InBin(idx) => idx,
        other => return Err(format!("expected 2026-09-30 mark inside grid, got {other:?}").into()),
    };
    assert_eq!(mark_bin, 12);

    let mut firm_scores = Vec::with_capacity(LegacyNamedMiner::ALL.len());
    for miner in LegacyNamedMiner::ALL {
        let curve = binned_legacy
            .miner_capitulation
            .get(&miner)
            .ok_or("missing legacy miner curve")?;
        let prob = curve.bins[mark_bin]
            .conditional_mean
            .ok_or("missing legacy bin 12 mean")?;
        if miner == LegacyNamedMiner::Cifr {
            assert!((prob - 0.410_470_174_904_648).abs() < 1.0e-12);
        }
        firm_scores.push((miner, prob));
    }

    let contrast = match_legacy_miners_to_released_filings(
        &firm_scores,
        &filings,
        "2026-09-30",
        EVAL_CUTOFF_MS,
        Some(mark_2026_09_30),
    )?;
    assert_eq!(contrast.rows.len(), 6);
    assert!(contrast.unmatched_miners.is_empty());
    assert_eq!(contrast.operational_ehs_disclosed_count, 0);
    assert_eq!(contrast.operational_ehs_spearman, None);
    for row in &contrast.rows {
        assert!(row.net_debt_ex_btc_usd.is_some());
        assert!(row.net_debt_after_btc_mark_usd.is_some());
        assert!(row.gross_debt_to_cash_ratio.is_some());
        assert_eq!(row.active_hashrate_ehs, None);
    }
    assert!(contrast.spearman_vs_net_debt_ex_btc.is_some());
    assert!(contrast.spearman_vs_net_debt_after_btc_mark.is_some());
    assert!(contrast.spearman_vs_debt_to_cash_ratio.is_some());
    Ok(())
}

#[test]
fn row11_five_concentration_scenarios_match_real_pool_bounds()
-> Result<(), Box<dyn std::error::Error>> {
    let root = repo_root()?;
    let legacy = load_verified_legacy_v1_baseline(&root, &legacy_policy())?;
    let policy = dataset_policy();
    let t4 = load_verified_daily_pool_snapshots(&root, EVAL_MANIFEST, &policy)?;

    let post_cutoff: Vec<_> = t4
        .daily_pool_snapshots
        .iter()
        .filter(|row| is_post_cutoff(&row.date_utc))
        .collect();
    assert_eq!(post_cutoff.len(), 292);

    let mean_lo: f64 = post_cutoff
        .iter()
        .map(|r| r.hhi_entity_lower_bound)
        .sum::<f64>()
        / post_cutoff.len() as f64;
    let mean_hi: f64 = post_cutoff
        .iter()
        .map(|r| r.hhi_entity_upper_bound)
        .sum::<f64>()
        / post_cutoff.len() as f64;
    let nak_samples: Vec<u32> = post_cutoff
        .iter()
        .filter_map(|r| r.entity_nakamoto_coefficient_51)
        .collect();
    assert!(!nak_samples.is_empty());
    let mean_nak: f64 =
        nak_samples.iter().map(|&n| f64::from(n)).sum::<f64>() / nak_samples.len() as f64;

    // Supply all 5 legacy scenario keys in reverse order to verify canonical reordering.
    let candidates: Vec<ConcentrationScenarioCandidate> = legacy
        .hashrate_concentration
        .iter()
        .rev()
        .map(|row| ConcentrationScenarioCandidate {
            scenario: row.scenario.clone(),
            nakamoto_coeff_51: mean_nak,
            hhi_entity_lower_bound: mean_lo,
            hhi_entity_upper_bound: mean_hi,
            bip110_signaling_share: None,
        })
        .collect();

    let matched =
        match_hashrate_concentration_scenarios(&legacy.hashrate_concentration, &candidates)?;
    assert_eq!(matched.rows.len(), 5);
    assert_eq!(matched.rows[0].scenario, "Current (Baseline)");
    assert_eq!(matched.rows[4].scenario, "Top entity +20%");
    for row in &matched.rows {
        assert_eq!(row.legacy_bip110_signaling_share, None);
    }
    // Constant candidate margin across scenarios yields None Spearman rather than fabricated 0.0.
    assert_eq!(matched.nakamoto_coeff_spearman, None);
    assert_eq!(matched.hhi_lower_bound_spearman, None);
    assert_eq!(matched.hhi_upper_bound_spearman, None);
    assert!(matched.hhi_lower_bound_rmse.is_finite() && matched.hhi_lower_bound_rmse > 0.0);
    assert!(matched.hhi_upper_bound_rmse.is_finite() && matched.hhi_upper_bound_rmse > 0.0);

    // Nonconstant reversed-key 5-scenario probe verifying canonical reordering, numeric HHI scale,
    // and non-None Spearman rank agreements (distinct from the constant pooled smoke test above;
    // August-only empirical scenario-specific comparison remains pending full Table 3 integration).
    let expected_labels: Vec<&str> = legacy
        .hashrate_concentration
        .iter()
        .map(|row| row.scenario.as_str())
        .collect();
    let nonconstant_candidates: Vec<ConcentrationScenarioCandidate> = legacy
        .hashrate_concentration
        .iter()
        .enumerate()
        .rev()
        .map(|(idx, row)| ConcentrationScenarioCandidate {
            scenario: row.scenario.clone(),
            nakamoto_coeff_51: 5.0 - (idx as f64) * 0.5,
            hhi_entity_lower_bound: 0.14 + (idx as f64) * 0.03,
            hhi_entity_upper_bound: 0.18 + (idx as f64) * 0.03,
            bip110_signaling_share: Some(0.05 * (idx as f64)),
        })
        .collect();
    let nc_matched = match_hashrate_concentration_scenarios(
        &legacy.hashrate_concentration,
        &nonconstant_candidates,
    )?;
    let got_labels: Vec<&str> = nc_matched
        .rows
        .iter()
        .map(|r| r.scenario.as_str())
        .collect();
    assert_eq!(got_labels, expected_labels);
    for row in &nc_matched.rows {
        let input = nonconstant_candidates
            .iter()
            .find(|cand| cand.scenario == row.scenario)
            .ok_or("missing candidate for matched scenario")?;
        assert_eq!(row.candidate_nakamoto_coeff_51, input.nakamoto_coeff_51);
        assert_eq!(
            row.candidate_hhi_entity_lower_bound,
            input.hhi_entity_lower_bound
        );
        assert_eq!(
            row.candidate_hhi_entity_upper_bound,
            input.hhi_entity_upper_bound
        );
        assert_eq!(
            row.candidate_bip110_signaling_share,
            input.bip110_signaling_share
        );
    }
    assert_eq!(nc_matched.rows[0].legacy_hhi_unit, 0.1612);
    assert!((nc_matched.rows[4].legacy_hhi_unit - 0.286_326_530_612_244_9).abs() < 1.0e-15);
    assert!(nc_matched.nakamoto_coeff_spearman.is_some());
    assert!(nc_matched.hhi_lower_bound_spearman.is_some());
    assert!(nc_matched.hhi_upper_bound_spearman.is_some());
    Ok(())
}

#[test]
fn row12_complete_30day_etf_only_contrasts_and_month9_ledger_fixture()
-> Result<(), Box<dyn std::error::Error>> {
    let root = repo_root()?;
    let legacy = load_verified_legacy_v1_baseline(&root, &legacy_policy())?;
    let policy = dataset_policy();
    let t5 = load_verified_etf_and_cme_flows(&root, EVAL_MANIFEST, &policy)?;

    let post_cutoff: Vec<_> = t5
        .iter()
        .filter(|row| is_post_cutoff(&row.date_utc))
        .collect();
    assert_eq!(post_cutoff.len(), 292);

    // Use strictly complete 30-day windows (9 * 30 = 270 days -> elapsed months 0..=8) so the
    // trailing 22-day remainder is never compared against a full 30-day legacy month.
    // Note: this is a Table 5 ETF-only empirical fixture, distinct from the full v2.0
    // ETF-plus-basis hindcast; sum(max(-etf_net_flow_btc, 0)) measures negative-day net ETF
    // outflow magnitude rather than intraday gross creations/redemptions.
    let (windows, remainder) = post_cutoff.as_chunks::<30>();
    assert_eq!(remainder.len(), 22);

    let mut neg_day_outflow_cands = Vec::with_capacity(9);
    let mut net_outflow_cands = Vec::with_capacity(9);
    for (month, chunk) in windows.iter().enumerate() {
        let mut neg_day_out = 0.0_f64;
        let mut net_out = 0.0_f64;
        for row in chunk {
            if let Some(flow) = row.etf_net_flow_btc {
                net_out += -flow;
                if flow < 0.0 {
                    neg_day_out += -flow;
                }
            }
        }
        neg_day_outflow_cands.push(ExitCascadeMonthCandidate {
            month: month as u32,
            outflow_btc: neg_day_out,
        });
        net_outflow_cands.push(ExitCascadeMonthCandidate {
            month: month as u32,
            outflow_btc: net_out,
        });
    }
    assert_eq!(neg_day_outflow_cands.len(), 9);

    let neg_day_matched = match_institutional_exit_cascade_months(
        &legacy.institutional_exit_cascade,
        &legacy.institutional_exit_risk,
        &neg_day_outflow_cands,
        1.0e-9,
    )?;
    assert_eq!(neg_day_matched.terminal_month, 8);
    assert!((neg_day_matched.terminal_legacy_cumulative_btc_sold - 70_000.0).abs() < 1.0e-9);
    assert_eq!(neg_day_matched.terminal_legacy_triggered_holder_count, 3);
    assert!(
        (neg_day_matched.terminal_candidate_cumulative_outflow_btc - 294_446.631_8).abs() < 1.0e-3
    );
    assert!(neg_day_matched.monthly_outflow_spearman.is_some());
    assert!(neg_day_matched.cumulative_outflow_spearman.is_some());

    let net_matched = match_institutional_exit_cascade_months(
        &legacy.institutional_exit_cascade,
        &legacy.institutional_exit_risk,
        &net_outflow_cands,
        1.0e-9,
    )?;
    assert_eq!(net_matched.terminal_month, 8);
    assert!((net_matched.terminal_legacy_cumulative_btc_sold - 70_000.0).abs() < 1.0e-9);
    assert_eq!(net_matched.terminal_legacy_triggered_holder_count, 3);
    assert!((net_matched.terminal_candidate_cumulative_outflow_btc - 8_133.171_5).abs() < 1.0e-3);
    assert!(
        net_matched
            .rows
            .iter()
            .any(|r| r.candidate_outflow_btc < 0.0)
    );
    assert!(
        (net_matched.terminal_cumulative_signed_difference_btc
            - (net_matched.terminal_candidate_cumulative_outflow_btc - 70_000.0))
            .abs()
            < 1.0e-9
    );

    // Separate synthetic 10-month (0..=9) complete-window fixture verifying month-9 FBTC exit
    // (275,000 BTC cumulative sold across 4 triggered holders).
    let synthetic_10m: Vec<ExitCascadeMonthCandidate> = (0..=9)
        .map(|month| ExitCascadeMonthCandidate {
            month,
            outflow_btc: legacy.institutional_exit_cascade[month as usize].btc_sold_this_month,
        })
        .collect();
    let ten_month = match_institutional_exit_cascade_months(
        &legacy.institutional_exit_cascade,
        &legacy.institutional_exit_risk,
        &synthetic_10m,
        1.0e-9,
    )?;
    assert_eq!(ten_month.terminal_month, 9);
    assert_eq!(ten_month.rows[9].legacy_exits_this_month, vec!["FBTC"]);
    assert!((ten_month.terminal_legacy_cumulative_btc_sold - 275_000.0).abs() < 1.0e-9);
    assert_eq!(ten_month.terminal_legacy_triggered_holder_count, 4);
    Ok(())
}
