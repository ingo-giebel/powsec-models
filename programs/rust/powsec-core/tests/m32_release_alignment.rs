// Contract source: concept/CONCEPT.md
//! Gate M3.2 disclosure boundaries and exact observation identity.

use powsec_core::alignment::{
    AlignmentError, KeyedForecast, ReleasedObservation, align_released_observations,
};
use powsec_core::consensus::parse_rfc3339_utc_seconds;
use powsec_core::scoring::ForecastPair;

fn forecast<K>(key: K) -> KeyedForecast<K> {
    KeyedForecast {
        key,
        point: 20.0,
        quantiles: [10.0, 20.0, 30.0],
    }
}

fn pair(observed: f64) -> Option<ForecastPair> {
    Some(ForecastPair {
        observed,
        point: 20.0,
        quantiles: [10.0, 20.0, 30.0],
    })
}

#[test]
fn cftc_report_date_is_not_the_delayed_portal_release() -> Result<(), Box<dyn std::error::Error>> {
    // Table 5: both contract rows for the December 23 report appeared at 20:30:46.627Z.
    let release = parse_rfc3339_utc_seconds("2025-12-31T20:30:46Z")? * 1000 + 627;
    let forecasts = [forecast("2025-12-23"), forecast("2025-12-31")];
    let observations = [ReleasedObservation {
        key: "2025-12-23",
        released_at_ms: release,
        value: Some(113_023.0),
    }];
    assert_eq!(
        align_released_observations(&forecasts, &observations, release - 1)?,
        [None, None]
    );
    assert_eq!(
        align_released_observations(&forecasts, &observations, release)?,
        [pair(113_023.0), None]
    );
    Ok(())
}

#[test]
fn sec_acceptance_releases_exact_sale_windows_not_daily_values()
-> Result<(), Box<dyn std::error::Error>> {
    // Table 6: the July 6 Form 8-K separately discloses two adjacent windows.
    let release = parse_rfc3339_utc_seconds("2026-07-06T12:00:15Z")? * 1000;
    let june = ("2026-06-29", "2026-06-30");
    let july = ("2026-07-01", "2026-07-05");
    let forecasts = [forecast(june), forecast((july.0, july.0)), forecast(july)];
    let observations = [
        ReleasedObservation {
            key: july,
            released_at_ms: release,
            value: Some(2_225.0),
        },
        ReleasedObservation {
            key: june,
            released_at_ms: release,
            value: Some(1_363.0),
        },
    ];
    assert_eq!(
        align_released_observations(&forecasts, &observations, release - 1)?,
        [None, None, None]
    );
    assert_eq!(
        align_released_observations(&forecasts, &observations, release)?,
        [pair(1_363.0), None, pair(2_225.0)]
    );
    Ok(())
}

#[test]
fn preserves_missing_slots_and_an_observed_zero() -> Result<(), AlignmentError> {
    let forecasts = [forecast(3), forecast(2), forecast(1), forecast(4)];
    let observations = [
        ReleasedObservation {
            key: 1,
            released_at_ms: 10,
            value: None,
        },
        ReleasedObservation {
            key: 3,
            released_at_ms: 11,
            value: Some(8.0),
        },
        ReleasedObservation {
            key: 4,
            released_at_ms: 9,
            value: Some(0.0),
        },
    ];
    assert_eq!(
        align_released_observations(&forecasts, &observations, 10)?,
        [None, None, None, pair(0.0)]
    );
    assert!(align_released_observations(&[], &observations, 10)?.is_empty());
    Ok(())
}

#[test]
fn duplicate_diagnostics_do_not_consult_future_revisions() -> Result<(), AlignmentError> {
    let forecasts = [forecast(1), forecast(1)];
    let observations = [
        ReleasedObservation {
            key: 1,
            released_at_ms: 6,
            value: Some(12.0),
        },
        ReleasedObservation {
            key: 1,
            released_at_ms: 5,
            value: None,
        },
    ];
    assert_eq!(
        align_released_observations(&forecasts, &observations, 5),
        Err(AlignmentError::DuplicateForecast(1))
    );
    assert_eq!(
        align_released_observations(&forecasts[..1], &observations, 5)?,
        [None]
    );
    assert_eq!(
        align_released_observations(&forecasts[..1], &observations, 6),
        Err(AlignmentError::DuplicateReleasedObservation(1))
    );
    assert_eq!(
        AlignmentError::DuplicateForecast(1).to_string(),
        "duplicate forecast key at index 1"
    );
    assert_eq!(
        AlignmentError::DuplicateReleasedObservation(1).to_string(),
        "duplicate released observation key at index 1"
    );
    Ok(())
}

#[test]
fn verified_treasury_vintages_preserve_all_reported_sale_windows()
-> Result<(), Box<dyn std::error::Error>> {
    use powsec_core::dataset::{
        DatasetError, DatasetVerificationPolicy, TreasurySaleWindowKey,
        load_verified_treasury_sale_windows,
    };
    use std::path::Path;

    let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../..");
    let policy = DatasetVerificationPolicy {
        max_json_depth: 32,
        signaling_share_abs_tol: 1.0e-6,
    };
    let evaluation = load_verified_treasury_sale_windows(
        &root,
        "data/empirical-m3-eval-20261206-r2-manifest.json",
        &policy,
    )?;
    let ex_ante = load_verified_treasury_sale_windows(
        &root,
        "data/empirical-v1-cutoff-20260217-manifest.json",
        &policy,
    )?;
    assert!(matches!(
        load_verified_treasury_sale_windows(
            &root,
            "data/synthetic-baseline-manifest.json",
            &policy
        ),
        Err(DatasetError::InvalidManifestSources { .. })
    ));
    assert_eq!(ex_ante, evaluation[..1]);
    let key = |start: &str, end: &str| TreasurySaleWindowKey {
        issuer_cik: String::from("0001050446"),
        start_date_utc: String::from(start),
        end_date_utc: String::from(end),
    };
    let actual: Vec<_> = evaluation
        .iter()
        .map(|row| {
            let obs = &row.observation;
            (
                row.accession_number.as_str(),
                obs.key.clone(),
                obs.released_at_ms,
                obs.value,
            )
        })
        .collect();
    assert_eq!(
        actual,
        [
            (
                "0001193125-22-313098",
                key("2022-12-22", "2022-12-22"),
                1_672_232_516_000,
                Some(704.0)
            ),
            (
                "0001193125-26-249768",
                key("2026-05-26", "2026-05-31"),
                1_780_315_216_000,
                Some(32.0)
            ),
            (
                "0001193125-26-295586",
                key("2026-06-29", "2026-06-30"),
                1_783_339_215_000,
                Some(1_363.0)
            ),
            (
                "0001193125-26-295586",
                key("2026-07-01", "2026-07-05"),
                1_783_339_215_000,
                Some(2_225.0)
            ),
            (
                "0001193125-26-329565",
                key("2026-07-27", "2026-08-02"),
                1_785_758_416_000,
                Some(1_638.0)
            ),
            (
                "0001193125-26-341297",
                key("2026-08-03", "2026-08-09"),
                1_786_363_215_000,
                Some(1_690.0)
            ),
        ]
    );
    let forecasts = [
        forecast(key("2026-06-29", "2026-06-30")),
        forecast(key("2026-07-01", "2026-07-01")),
        forecast(key("2026-07-01", "2026-07-05")),
    ];
    let observations: Vec<_> = evaluation.into_iter().map(|row| row.observation).collect();
    let release = 1_783_339_215_000;
    assert_eq!(
        align_released_observations(&forecasts, &observations, release - 1)?,
        [None; 3]
    );
    assert_eq!(
        align_released_observations(&forecasts, &observations, release)?,
        [pair(1_363.0), None, pair(2_225.0)]
    );
    Ok(())
}

#[test]
fn verified_miner_vintages_preserve_native_periods_zeros_and_null_hashrate()
-> Result<(), Box<dyn std::error::Error>> {
    use powsec_core::dataset::{
        DatasetError, DatasetVerificationPolicy, MinerFilingMeasure, MinerFilingPeriodKey,
        MinerSecFormType, MinerTicker, load_verified_public_miner_filings,
    };
    use std::collections::BTreeSet;
    use std::path::Path;

    let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../..");
    let policy = DatasetVerificationPolicy {
        max_json_depth: 32,
        signaling_share_abs_tol: 1.0e-6,
    };
    assert!(matches!(
        load_verified_public_miner_filings(&root, "data/synthetic-baseline-manifest.json", &policy),
        Err(DatasetError::InvalidManifestSources { .. })
    ));

    let ex_ante = load_verified_public_miner_filings(
        &root,
        "data/empirical-v1-cutoff-20260217-manifest.json",
        &policy,
    )?;
    let evaluation = load_verified_public_miner_filings(
        &root,
        "data/empirical-m3-eval-20261206-r2-manifest.json",
        &policy,
    )?;
    let cutoff_ms = parse_rfc3339_utc_seconds("2026-02-17T23:59:59Z")? * 1000;
    assert_eq!(ex_ante.len(), 96);
    assert_eq!(evaluation.len(), 130);

    let pre_cutoff: Vec<_> = evaluation
        .iter()
        .filter(|row| row.released_at_ms <= cutoff_ms)
        .cloned()
        .collect();
    let post_cutoff: Vec<_> = evaluation
        .iter()
        .filter(|row| row.released_at_ms > cutoff_ms)
        .collect();
    assert_eq!(pre_cutoff, ex_ante);
    assert_eq!(post_cutoff.len(), 34);

    let tickers: BTreeSet<_> = evaluation.iter().map(|row| row.ticker).collect();
    let ciks: BTreeSet<_> = evaluation
        .iter()
        .map(|row| row.period.issuer_cik.as_str())
        .collect();
    assert_eq!(tickers.len(), 9);
    // HUT spans predecessor Canadian MJDS registrant 0001731805 (40-F) and US registrant 0001964789.
    assert_eq!(ciks.len(), 10);
    assert!(evaluation.iter().any(|row| {
        row.ticker == MinerTicker::Hut
            && row.form_type == MinerSecFormType::Form40F
            && row.period.issuer_cik == "0001731805"
            && row.cash_and_equivalents_usd.is_none()
            && row.total_debt_usd.is_none()
            && row.btc_treasury == Some(9_086.0)
    }));

    // Standardized operating/installed EH/s and J/TH are unobservable in both SEC XBRL vintages.
    for measure in [
        MinerFilingMeasure::FleetEfficiencyJPerTh,
        MinerFilingMeasure::InstalledHashrateEhs,
        MinerFilingMeasure::ActiveHashrateEhs,
    ] {
        assert!(
            evaluation
                .iter()
                .all(|row| row.measure_value(measure).is_none())
        );
    }

    let period_key = |cik: &str, date: &str| MinerFilingPeriodKey {
        issuer_cik: String::from(cik),
        period_end_date_utc: String::from(date),
    };

    // CleanSpark June 30, 2026 10-Q (0001193125-26-338382): unrestricted 12,205 BTC on hand
    // releases at 2026-08-06T21:00:52Z, while an intra-quarter date remains unpaired and
    // active_hashrate_ehs stays None even after acceptance.
    let clsk_release = parse_rfc3339_utc_seconds("2026-08-06T21:00:52Z")? * 1000;
    let clsk_q3 = period_key("0000827876", "2026-06-30");
    let clsk_intra_day = period_key("0000827876", "2026-06-15");
    let btc_obs: Vec<_> = evaluation
        .iter()
        .map(|row| row.released_observation(MinerFilingMeasure::BtcTreasury))
        .collect();
    let ehs_obs: Vec<_> = evaluation
        .iter()
        .map(|row| row.released_observation(MinerFilingMeasure::ActiveHashrateEhs))
        .collect();

    let clsk_forecasts = [forecast(clsk_q3.clone()), forecast(clsk_intra_day)];
    assert_eq!(
        align_released_observations(&clsk_forecasts, &btc_obs, clsk_release - 1)?,
        [None, None]
    );
    assert_eq!(
        align_released_observations(&clsk_forecasts, &btc_obs, clsk_release)?,
        [pair(12_205.0), None]
    );
    assert_eq!(
        align_released_observations(&clsk_forecasts[..1], &ehs_obs, clsk_release)?,
        [None]
    );

    // November 5, 2026 Q3 filings distinguish BITF's undisclosed null BTC count (12:02:18Z)
    // from IREN's disclosed 0.0 BTC balance (21:06:52Z).
    let bitf_q3 = period_key("0001812477", "2026-09-30");
    let iren_q3 = period_key("0001878848", "2026-09-30");
    let nov5_end = parse_rfc3339_utc_seconds("2026-11-05T21:06:52Z")? * 1000;
    assert_eq!(
        align_released_observations(&[forecast(bitf_q3), forecast(iren_q3)], &btc_obs, nov5_end)?,
        [None, pair(0.0)]
    );
    Ok(())
}

#[test]
fn verified_cftc_cot_releases_reconcile_table5_and_gate_millisecond_cutoffs()
-> Result<(), Box<dyn std::error::Error>> {
    use powsec_core::dataset::{
        CftcCotIntervalKey, CftcCotReportKey, CmeObservationStatus, DatasetError,
        DatasetVerificationPolicy, load_verified_cftc_cot_releases,
        load_verified_etf_and_cme_flows, verify_table5_cftc_settlement_join,
    };
    use std::path::Path;

    let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../..");
    let policy = DatasetVerificationPolicy {
        max_json_depth: 32,
        signaling_share_abs_tol: 1.0e-6,
    };

    assert!(matches!(
        load_verified_cftc_cot_releases(&root, "data/synthetic-baseline-manifest.json", &policy,),
        Err(DatasetError::InvalidManifestSources { .. })
    ));
    assert!(matches!(
        load_verified_etf_and_cme_flows(&root, "data/synthetic-baseline-manifest.json", &policy,),
        Err(DatasetError::InvalidManifestSources { .. })
    ));

    let cftc_ex_ante = load_verified_cftc_cot_releases(
        &root,
        "data/empirical-cftc-cot-v1-cutoff-20260217-manifest.json",
        &policy,
    )?;
    let cftc_eval = load_verified_cftc_cot_releases(
        &root,
        "data/empirical-cftc-cot-m3-eval-20261206-manifest.json",
        &policy,
    )?;
    assert_eq!(cftc_ex_ante.len(), 115);
    assert_eq!(cftc_eval.len(), 157);
    assert_eq!(&cftc_eval[..115], cftc_ex_ante.as_slice());

    let flows_ex_ante = load_verified_etf_and_cme_flows(
        &root,
        "data/empirical-v1-cutoff-20260217-manifest.json",
        &policy,
    )?;
    let flows_eval = load_verified_etf_and_cme_flows(
        &root,
        "data/empirical-m3-eval-20261206-r2-manifest.json",
        &policy,
    )?;
    assert_eq!(flows_ex_ante.len(), 769);
    assert_eq!(flows_eval.len(), 1_061);
    assert_eq!(&flows_eval[..769], flows_ex_ante.as_slice());

    // Every single open CME settlement session in both frozen Table 5 vintages (527 ex-ante,
    // 729 evaluation) reconciles bit-for-bit against the dated CFTC release series.
    verify_table5_cftc_settlement_join(&flows_ex_ante, &cftc_ex_ante)?;
    verify_table5_cftc_settlement_join(&flows_eval, &cftc_eval)?;

    // Out-of-sample Table 5 window (2026-02-18..2026-12-06): 292 calendar days with 202 NYSE
    // ETF-flow sessions, 193 observed CME basis sessions, 9 unarchived expiry rolls (basis None),
    // and 90 non-settlement days (all CME fields None).
    let oos_flows = &flows_eval[769..];
    assert_eq!(oos_flows.len(), 292);
    assert_eq!(
        oos_flows.first().map(|r| r.date_utc.as_str()),
        Some("2026-02-18")
    );
    assert_eq!(
        oos_flows.last().map(|r| r.date_utc.as_str()),
        Some("2026-12-06")
    );
    assert_eq!(oos_flows.iter().filter(|r| r.nyse_market_open).count(), 202);
    assert_eq!(
        oos_flows
            .iter()
            .filter(|r| r.cme_observation_status == CmeObservationStatus::Observed)
            .count(),
        193
    );
    assert_eq!(
        oos_flows
            .iter()
            .filter(|r| r.cme_observation_status == CmeObservationStatus::UnarchivedExpiryRoll)
            .count(),
        9
    );
    assert_eq!(
        oos_flows
            .iter()
            .filter(|r| r.cme_observation_status == CmeObservationStatus::NoSettlementSession)
            .count(),
        90
    );

    // Millisecond release gating on the real CFTC series:
    // 1) Dec 23, 2025 report appeared at 2025-12-31T20:30:46.627Z (113,023.0 BTC, -12,876.4 BTC).
    // 2) Feb 17, 2026 cutoff-day report appeared at 2026-02-20T20:31:07.090Z (119,877.4 BTC, -4,250.5 BTC),
    //    so it is strictly excluded at the 2026-02-17T23:59:59Z ex-ante cutoff.
    let oi_obs: Vec<_> = cftc_eval
        .iter()
        .map(|r| r.released_open_interest_observation())
        .collect();
    let delta_obs: Vec<_> = cftc_eval
        .iter()
        .filter_map(|r| r.released_interval_change_observation())
        .collect();
    assert_eq!(delta_obs.len(), 156);

    let dec23_release_ms = parse_rfc3339_utc_seconds("2025-12-31T20:30:46Z")? * 1000 + 627;
    let feb17_cutoff_ms = parse_rfc3339_utc_seconds("2026-02-17T23:59:59Z")? * 1000;
    let feb17_release_ms = parse_rfc3339_utc_seconds("2026-02-20T20:31:07Z")? * 1000 + 90;

    let dec23_key = CftcCotReportKey {
        report_date_utc: String::from("2025-12-23"),
    };
    let feb17_key = CftcCotReportKey {
        report_date_utc: String::from("2026-02-17"),
    };
    let non_report_day = CftcCotReportKey {
        report_date_utc: String::from("2026-02-18"),
    };

    assert_eq!(
        align_released_observations(
            &[forecast(dec23_key.clone())],
            &oi_obs,
            dec23_release_ms - 1
        )?,
        [None]
    );
    assert_eq!(
        align_released_observations(&[forecast(dec23_key)], &oi_obs, dec23_release_ms)?,
        [pair(113_023.0)]
    );
    assert_eq!(
        align_released_observations(&[forecast(feb17_key.clone())], &oi_obs, feb17_cutoff_ms)?,
        [None]
    );
    assert_eq!(
        align_released_observations(
            &[forecast(feb17_key.clone())],
            &oi_obs,
            feb17_release_ms - 1
        )?,
        [None]
    );
    assert_eq!(
        align_released_observations(
            &[forecast(feb17_key), forecast(non_report_day)],
            &oi_obs,
            feb17_release_ms
        )?,
        [pair(119_877.4), None]
    );

    let feb17_interval = CftcCotIntervalKey {
        previous_report_date_utc: String::from("2026-02-10"),
        report_date_utc: String::from("2026-02-17"),
    };
    assert_eq!(
        align_released_observations(
            &[forecast(feb17_interval.clone())],
            &delta_obs,
            feb17_release_ms - 1
        )?,
        [None]
    );
    assert_eq!(
        align_released_observations(&[forecast(feb17_interval)], &delta_obs, feb17_release_ms)?,
        [pair(-4_250.5)]
    );

    // Table 5 daily basis projection preserves unarchived expiry rolls and weekends as None.
    let basis_obs: Vec<_> = oos_flows
        .iter()
        .map(|r| r.released_cme_annualized_basis_pct_observation())
        .collect();
    let eval_end_ms = parse_rfc3339_utc_seconds("2026-12-06T23:59:59Z")? * 1000;
    let unarchived_day = oos_flows
        .iter()
        .find(|r| r.cme_observation_status == CmeObservationStatus::UnarchivedExpiryRoll)
        .expect("at least one unarchived expiry roll in OOS window")
        .date_utc
        .clone();
    let thanksgiving_friday = String::from("2026-11-27");
    let weekend_day = String::from("2026-11-28");
    assert_eq!(
        align_released_observations(
            &[
                forecast(unarchived_day),
                forecast(thanksgiving_friday),
                forecast(weekend_day)
            ],
            &basis_obs,
            eval_end_ms
        )?,
        [None, pair(0.8674), None]
    );

    Ok(())
}
