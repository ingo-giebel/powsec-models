// Contract source: concept/CONCEPT.md
//! M3.2 loss cadence, including the frozen December evaluation vintage.

use std::path::PathBuf;

use powsec_core::alignment::{KeyedForecast, align_released_observations};
use powsec_core::cadence::{
    CadenceError, CadenceKind, OrdinalStepSlot, SessionCalendarSlot, UtcDailyGridSlot,
    parse_utc_civil_day, verify_active_session_cadence, verify_ordinal_step_cadence,
    verify_utc_daily_cadence,
};
use powsec_core::consensus::{
    Bip54TimewarpPolicy, Bip110DeploymentParams, ConsensusReplayVerificationPolicy,
    PowConsensusParams, parse_rfc3339_utc_seconds, replay_and_verify_manifest_consensus,
};
use powsec_core::dataset::{
    CmeObservationStatus, DatasetVerificationPolicy, EtfAndCmeFlowRecord,
    load_verified_cftc_cot_releases, load_verified_etf_and_cme_flows,
};
use powsec_core::inference::{
    InferenceError, StationaryBootstrap, newey_west_cadence_mean_se, newey_west_mean_se,
    stationary_bootstrap_cadence_mean_se, stationary_bootstrap_mean_se,
};
use powsec_core::scoring::{
    ForecastPair, MeanLossMetric, PairLossError, evaluate_optional_paired_loss_difference,
    evaluate_pair_loss, evaluate_paired_loss_difference, score_forecasts,
};

type TestResult = Result<(), Box<dyn std::error::Error>>;
const BOOTSTRAP: StationaryBootstrap = StationaryBootstrap {
    mean_block_length: 3,
    replications: 256,
    seed: [17; 32],
};

#[test]
fn utc_civil_day_uses_gregorian_dates_and_unix_origin() -> TestResult {
    for (date, day) in [
        ("0001-01-01", -719162),
        ("1969-12-31", -1),
        ("1970-01-01", 0),
        ("1900-02-28", -25509),
        ("1900-03-01", -25508),
        ("2000-02-28", 11015),
        ("2000-02-29", 11016),
        ("2000-03-01", 11017),
        ("2024-02-29", 19782),
        ("9999-12-31", 2932896),
    ] {
        assert_eq!(parse_utc_civil_day(date), Some(day), "{date}");
    }
    let mut expected = 0;
    for (i, length) in [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
        .into_iter()
        .enumerate()
    {
        let month = i + 1;
        for day in 1..=length {
            let date = format!("1970-{month:02}-{day:02}");
            assert_eq!(
                parse_utc_civil_day(&date).ok_or("valid day rejected")?,
                expected,
                "{date}"
            );
            expected += 1;
        }
        assert_eq!(
            parse_utc_civil_day(&format!("1970-{month:02}-{}", length + 1)),
            None
        );
    }
    assert_eq!(parse_utc_civil_day("1971-01-01"), Some(expected));
    Ok(())
}

#[test]
fn malformed_and_impossible_dates_are_not_normalized() {
    for date in [
        "",
        "0000-01-01",
        "1900-02-29",
        "2026-02-29",
        "2000-02-30",
        "2026-13-01",
        "2026-00-01",
        "2026-01-00",
        "2026-2-18",
        "2026-02-18Z",
        "2026/02-18",
        "2026-02/18",
        "+026-02-18",
        "2026-+2-18",
        "2026-02- 8",
        "2é6-02-18",
        "2026-02-é",
        "2026-0x-18",
        "2026-02-1x",
    ] {
        assert_eq!(parse_utc_civil_day(date), None, "{date}");
    }
}

fn daily(date_utc: &str, loss: Option<f64>) -> UtcDailyGridSlot<&str> {
    UtcDailyGridSlot { date_utc, loss }
}

fn session(date_utc: &str, session_open: bool, loss: Option<f64>) -> SessionCalendarSlot<&str> {
    SessionCalendarSlot {
        date_utc,
        session_open,
        loss,
    }
}

fn step(step_index: u64, loss: Option<f64>) -> OrdinalStepSlot {
    OrdinalStepSlot { step_index, loss }
}

#[test]
fn daily_and_session_bounds_retain_original_dates_and_order() -> TestResult {
    let days = [
        daily("2000-02-28", Some(-2.0)),
        daily("2000-02-29", Some(0.0)),
        daily("2000-03-01", Some(3.0)),
    ];
    let series = verify_utc_daily_cadence(&days)?;
    assert_eq!(
        series.kind(),
        &CadenceKind::UtcCalendarDay {
            start_date_utc: "2000-02-28".into(),
            end_date_utc: "2000-03-01".into(),
        }
    );
    assert_eq!(series.losses(), [-2.0, 0.0, 3.0]);
    assert_eq!(series.step_count(), 3);
    let sessions = [
        session("2024-02-27", false, None),
        session("2024-02-28", true, Some(-2.0)),
        session("2024-02-29", false, None),
        session("2024-03-01", true, Some(0.0)),
        session("2024-03-02", false, None),
    ];
    let active = verify_active_session_cadence(&sessions)?;
    assert_eq!(
        active.kind(),
        &CadenceKind::ActiveMarketSession {
            start_date_utc: "2024-02-27".into(),
            end_date_utc: "2024-03-02".into(),
            calendar_days: 5,
            inactive_days: 3,
        }
    );
    assert_eq!(active.losses(), [-2.0, 0.0]);
    assert_eq!(
        newey_west_cadence_mean_se(&active, 2),
        Err(InferenceError::InvalidLag)
    );
    assert_eq!(
        stationary_bootstrap_cadence_mean_se(
            &active,
            StationaryBootstrap {
                mean_block_length: 0,
                ..BOOTSTRAP
            }
        ),
        Err(InferenceError::InvalidBlockLength)
    );
    Ok(())
}

#[test]
fn short_grids_validate_every_slot_before_length() {
    use CadenceError::*;
    let day = "2026-02-18";
    assert_eq!(
        verify_utc_daily_cadence::<&str>(&[]),
        Err(TooFewObservations)
    );
    assert_eq!(
        verify_active_session_cadence::<&str>(&[]),
        Err(TooFewObservations)
    );
    assert_eq!(verify_ordinal_step_cadence(&[]), Err(TooFewObservations));
    assert_eq!(
        verify_utc_daily_cadence(&[daily(day, Some(0.0))]),
        Err(TooFewObservations)
    );
    assert_eq!(
        verify_ordinal_step_cadence(&[step(1, Some(0.0))]),
        Err(TooFewObservations)
    );
    let sessions: Vec<_> = (1..=11)
        .map(|d| SessionCalendarSlot {
            date_utc: format!("2026-03-{d:02}"),
            session_open: d == 5,
            loss: (d == 5).then_some(1.0),
        })
        .collect();
    assert_eq!(
        verify_active_session_cadence(&sessions),
        Err(TooFewObservations)
    );
    assert_eq!(
        verify_utc_daily_cadence(&[daily("invalid", None)]),
        Err(InvalidUtcDate { index: 0 })
    );
    assert_eq!(
        verify_active_session_cadence(&[session("invalid", false, None)]),
        Err(InvalidUtcDate { index: 0 })
    );
    assert_eq!(
        verify_utc_daily_cadence(&[daily(day, None)]),
        Err(MissingGridObservation { index: 0 })
    );
    assert_eq!(
        verify_ordinal_step_cadence(&[step(0, None)]),
        Err(MissingGridObservation { index: 0 })
    );
    assert_eq!(
        verify_active_session_cadence(&[session(day, false, Some(0.0))]),
        Err(UnexpectedClosedSessionObservation { index: 0 })
    );
    assert_eq!(
        verify_active_session_cadence(&[session(day, true, None)]),
        Err(MissingActiveSessionObservation { index: 0 })
    );
    for value in [f64::NAN, f64::INFINITY, f64::NEG_INFINITY] {
        let error = Err(NonFiniteLoss { index: 0 });
        assert_eq!(verify_utc_daily_cadence(&[daily(day, Some(value))]), error);
        assert_eq!(
            verify_active_session_cadence(&[session(day, true, Some(value))]),
            error
        );
        assert_eq!(verify_ordinal_step_cadence(&[step(0, Some(value))]), error);
    }
}

#[test]
fn gaps_and_reversals_are_indexed_before_filtering() -> TestResult {
    use CadenceError::*;
    let first = daily("2026-02-18", Some(1.0));
    for next in ["2026-02-18", "2026-02-17"] {
        assert_eq!(
            verify_utc_daily_cadence(&[first, daily(next, None)]),
            Err(NonIncreasingUtcDate { index: 1 })
        );
    }
    assert_eq!(
        verify_utc_daily_cadence(&[first, daily("2026-03-01", None)]),
        Err(CalendarDayGap {
            index: 1,
            missing_days: 10
        })
    );
    let closed = session(first.date_utc, false, None);
    assert_eq!(
        verify_active_session_cadence(&[closed, closed]),
        Err(NonIncreasingUtcDate { index: 1 })
    );
    assert_eq!(
        verify_active_session_cadence(&[closed, session("2026-02-20", false, None)]),
        Err(CalendarDayGap {
            index: 1,
            missing_days: 1
        })
    );
    assert_eq!(
        verify_active_session_cadence(&[
            closed,
            session("2026-02-19", true, Some(f64::NAN)),
            closed
        ]),
        Err(NonFiniteLoss { index: 1 })
    );
    let last = step(u64::MAX, Some(1.0));
    for next in [u64::MAX, 0] {
        assert_eq!(
            verify_ordinal_step_cadence(&[last, step(next, None)]),
            Err(NonIncreasingStep { index: 1 })
        );
    }
    assert_eq!(
        verify_ordinal_step_cadence(&[step(0, Some(0.0)), last]),
        Err(StepGap {
            index: 1,
            missing_steps: u64::MAX - 1
        })
    );
    let ordinals = verify_ordinal_step_cadence(&[step(u64::MAX - 1, Some(-10.0)), last])?;
    assert_eq!(ordinals.losses(), [-10.0, 1.0]);
    Ok(())
}

#[test]
fn cadence_errors_report_the_original_slot_and_gap_size() {
    use CadenceError::*;
    for (error, message) in [
        (
            TooFewObservations,
            "cadence requires at least two active observations",
        ),
        (InvalidUtcDate { index: 1 }, "invalid UTC date at slot 1"),
        (
            NonIncreasingUtcDate { index: 2 },
            "non-increasing UTC date at slot 2",
        ),
        (
            CalendarDayGap {
                index: 3,
                missing_days: 6,
            },
            "calendar gap before slot 3: 6 missing days",
        ),
        (
            NonIncreasingStep { index: 4 },
            "non-increasing step at slot 4",
        ),
        (
            StepGap {
                index: 5,
                missing_steps: 8,
            },
            "step gap before slot 5: 8 missing steps",
        ),
        (
            UnexpectedClosedSessionObservation { index: 6 },
            "unexpected closed-session observation at slot 6",
        ),
        (
            MissingGridObservation { index: 7 },
            "missing grid observation at slot 7",
        ),
        (
            MissingActiveSessionObservation { index: 8 },
            "missing active-session observation at slot 8",
        ),
        (NonFiniteLoss { index: 9 }, "nonfinite loss at slot 9"),
    ] {
        assert_eq!(error.to_string(), message);
    }
}

const METRICS: [MeanLossMetric; 4] = [
    MeanLossMetric::SquaredError,
    MeanLossMetric::Pinball05,
    MeanLossMetric::Pinball50,
    MeanLossMetric::Pinball95,
];

fn pair(observed: f64, point: f64, quantiles: [f64; 3]) -> ForecastPair {
    ForecastPair {
        observed,
        point,
        quantiles,
    }
}

#[test]
fn per_observation_losses_reproduce_calendar_scores() -> TestResult {
    let pairs = [
        pair(40.0, 38.0, [0.0, 20.0, 20.0]),
        pair(0.0, 2.0, [20.0, 30.0, 40.0]),
    ];
    let scores = score_forecasts(&pairs)?;
    let [low, median, high] = scores.mean_pinball;
    for ((metric, mean), expected) in METRICS
        .into_iter()
        .zip([scores.rmse * scores.rmse, low, median, high])
        .zip([4.0, 2.0, 10.0, 19.0])
    {
        let a = evaluate_pair_loss(&pairs[0], metric)?;
        let b = evaluate_pair_loss(&pairs[1], metric)?;
        assert_eq!(a, expected);
        assert_eq!((a + b) / 2.0, mean);
        assert_eq!(
            evaluate_pair_loss(&pair(0.0, 0.0, [0.0; 3]), metric)?.to_bits(),
            0.0_f64.to_bits()
        );
    }
    Ok(())
}

#[test]
fn every_metric_checks_all_fields_and_residuals() -> TestResult {
    use PairLossError::*;
    for metric in METRICS {
        for invalid in [
            pair(f64::NAN, 1.0, [0.0; 3]),
            pair(0.0, f64::INFINITY, [0.0; 3]),
            pair(0.0, 0.0, [f64::NEG_INFINITY, 0.0, 0.0]),
            pair(0.0, 0.0, [0.0, f64::NAN, 0.0]),
            pair(0.0, 0.0, [0.0, 0.0, f64::INFINITY]),
        ] {
            assert_eq!(evaluate_pair_loss(&invalid, metric), Err(NonFinite));
        }
        for crossed in [[2.0, 1.0, 2.0], [1.0, 2.0, 1.0]] {
            assert_eq!(
                evaluate_pair_loss(&pair(1.0, 1.0, crossed), metric),
                Err(CrossedQuantiles)
            );
        }
        for overflow in [
            pair(f64::MAX, f64::MIN, [0.0; 3]),
            pair(f64::MAX, f64::MAX, [f64::MIN, 0.0, 0.0]),
        ] {
            assert_eq!(evaluate_pair_loss(&overflow, metric), Err(ResidualOverflow));
        }
    }
    let huge = pair(1.0e200, 0.0, [0.0; 3]);
    assert_eq!(
        evaluate_pair_loss(&huge, MeanLossMetric::SquaredError),
        Err(LossOverflow)
    );
    assert_eq!(
        evaluate_pair_loss(&huge, MeanLossMetric::Pinball50)?,
        5.0e199
    );
    assert_eq!(score_forecasts(&[huge])?.rmse, 1.0e200);
    for (error, message) in [
        (NonFinite, "nonfinite observation or forecast"),
        (CrossedQuantiles, "crossed forecast quantiles"),
        (ResidualOverflow, "forecast residual overflows"),
        (LossOverflow, "forecast loss overflows"),
        (
            ObservedMismatch,
            "paired forecasts disagree on the observation",
        ),
        (
            AvailabilityMismatch,
            "paired forecasts disagree on availability",
        ),
    ] {
        assert_eq!(error.to_string(), message);
    }
    Ok(())
}

#[test]
fn paired_losses_preserve_sign_availability_and_observation_identity() {
    use PairLossError::*;
    let candidate = pair(-0.0, 1.0, [0.0; 3]);
    let benchmark = pair(0.0, 3.0, [2.0; 3]);
    let metric = MeanLossMetric::SquaredError;
    assert_eq!(
        evaluate_paired_loss_difference(&candidate, &benchmark, metric),
        Ok(-8.0)
    );
    assert_eq!(
        evaluate_optional_paired_loss_difference(Some(&benchmark), Some(&candidate), metric),
        Ok(Some(8.0))
    );
    assert_eq!(
        evaluate_paired_loss_difference(&candidate, &benchmark, MeanLossMetric::Pinball50),
        Ok(-1.0)
    );
    let different = pair(f64::EPSILON, 1.0, [0.0; 3]);
    assert_eq!(
        evaluate_optional_paired_loss_difference(Some(&candidate), Some(&different), metric),
        Err(ObservedMismatch)
    );
    let invalid = pair(1.0, f64::NAN, [0.0; 3]);
    assert_eq!(
        evaluate_paired_loss_difference(&invalid, &benchmark, metric),
        Err(NonFinite)
    );
    assert_eq!(
        evaluate_paired_loss_difference(&candidate, &invalid, metric),
        Err(NonFinite)
    );
    assert_eq!(
        evaluate_optional_paired_loss_difference(None, None, metric),
        Ok(None)
    );
    for (c, b) in [(Some(&candidate), None), (None, Some(&benchmark))] {
        assert_eq!(
            evaluate_optional_paired_loss_difference(c, b, metric),
            Err(AvailabilityMismatch)
        );
    }
}

const EVAL: &str = "data/empirical-m3-eval-20261206-r2-manifest.json";
const EVAL_COT: &str = "data/empirical-cftc-cot-m3-eval-20261206-manifest.json";
const START: &str = "2026-02-18";
const END: &str = "2026-12-06";
const DATA_POLICY: DatasetVerificationPolicy = DatasetVerificationPolicy {
    max_json_depth: 32,
    signaling_share_abs_tol: 1.0e-6,
};

fn root() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../..")
}

fn evaluation_flows() -> Result<Vec<EtfAndCmeFlowRecord>, Box<dyn std::error::Error>> {
    let mut flows = load_verified_etf_and_cme_flows(&root(), EVAL, &DATA_POLICY)?;
    flows.retain(|row| (START..=END).contains(&row.date_utc.as_str()));
    assert_eq!(flows.len(), 292);
    assert_eq!(flows[0].date_utc, START);
    assert_eq!(flows[291].date_utc, END);
    Ok(flows)
}

// Constant fixture forecasts exercise matching and loss computation, not model performance.
fn forecasts(flows: &[EtfAndCmeFlowRecord], point: f64) -> Vec<KeyedForecast<String>> {
    flows
        .iter()
        .map(|row| KeyedForecast {
            key: row.date_utc.clone(),
            point,
            quantiles: [point; 3],
        })
        .collect()
}

#[test]
fn table5_etf_differences_are_session_steps_not_daily_steps() -> TestResult {
    let flows = evaluation_flows()?;
    let observations: Vec<_> = flows
        .iter()
        .map(EtfAndCmeFlowRecord::released_etf_net_flow_btc_observation)
        .collect();
    let cutoff = parse_rfc3339_utc_seconds("2026-12-06T23:59:59Z")? * 1000;
    let candidates = align_released_observations(&forecasts(&flows, 0.0), &observations, cutoff)?;
    let benchmarks = align_released_observations(&forecasts(&flows, 1.0), &observations, cutoff)?;
    let mut sessions = Vec::new();
    let mut days = Vec::new();
    let mut reference = Vec::new();
    for (i, row) in flows.iter().enumerate() {
        let loss = evaluate_optional_paired_loss_difference(
            candidates[i].as_ref(),
            benchmarks[i].as_ref(),
            MeanLossMetric::SquaredError,
        )?;
        sessions.push(session(&row.date_utc, row.nyse_market_open, loss));
        days.push(daily(&row.date_utc, loss));
        if let Some(y) = row.etf_net_flow_btc {
            reference.push(y * y - (y - 1.0) * (y - 1.0));
        }
    }
    let series = verify_active_session_cadence(&sessions)?;
    assert_eq!(
        series.kind(),
        &CadenceKind::ActiveMarketSession {
            start_date_utc: START.into(),
            end_date_utc: END.into(),
            calendar_days: 292,
            inactive_days: 90,
        }
    );
    assert_eq!(series.step_count(), 202);
    assert_eq!(series.losses(), reference);
    assert_eq!(
        newey_west_cadence_mean_se(&series, 4)?.to_bits(),
        newey_west_mean_se(&reference, 4)?.to_bits()
    );
    assert_eq!(
        stationary_bootstrap_cadence_mean_se(&series, BOOTSTRAP)?.to_bits(),
        stationary_bootstrap_mean_se(&reference, BOOTSTRAP)?.to_bits()
    );
    assert_eq!(days[3].date_utc, "2026-02-21");
    assert_eq!(
        verify_utc_daily_cadence(&days),
        Err(CadenceError::MissingGridObservation { index: 3 })
    );
    Ok(())
}

#[test]
fn table5_cme_observed_scores_do_not_justify_compressing_expiry_rolls() -> TestResult {
    let flows = evaluation_flows()?;
    let observations: Vec<_> = flows
        .iter()
        .map(EtfAndCmeFlowRecord::released_cme_annualized_basis_pct_observation)
        .collect();
    let cutoff = parse_rfc3339_utc_seconds("2026-12-06T23:59:59Z")? * 1000;
    let pairs = align_released_observations(&forecasts(&flows, 0.0), &observations, cutoff)?;
    let mut sessions = Vec::new();
    for (row, pair) in flows.iter().zip(&pairs) {
        assert_eq!(
            pair.is_some(),
            row.cme_observation_status == CmeObservationStatus::Observed
        );
        let loss = pair
            .as_ref()
            .map(|p| evaluate_pair_loss(p, MeanLossMetric::Pinball50))
            .transpose()?;
        sessions.push(session(&row.date_utc, row.cme_market_open, loss));
    }
    let observed: Vec<_> = pairs.into_iter().flatten().collect();
    let scores = score_forecasts(&observed)?;
    assert_eq!(scores.count, 193);
    assert!(scores.rmse.is_finite());
    assert_eq!(sessions.len(), 292);
    assert_eq!(flows[9].date_utc, "2026-02-27");
    assert_eq!(
        flows[9].cme_observation_status,
        CmeObservationStatus::UnarchivedExpiryRoll
    );
    assert!(flows[9].cme_market_open);
    assert_eq!(
        verify_active_session_cadence(&sessions),
        Err(CadenceError::MissingActiveSessionObservation { index: 9 })
    );
    Ok(())
}

#[test]
fn supplemental_cot_report_dates_cannot_be_treated_as_daily() -> TestResult {
    let reports = load_verified_cftc_cot_releases(&root(), EVAL_COT, &DATA_POLICY)?;
    let mut days = Vec::new();
    for report in reports
        .iter()
        .filter(|r| (START..=END).contains(&r.report_date_utc.as_str()))
    {
        let fixture = pair(report.futures_open_interest_btc, 0.0, [0.0; 3]);
        let loss = evaluate_pair_loss(&fixture, MeanLossMetric::SquaredError)?;
        days.push(daily(&report.report_date_utc, Some(loss)));
    }
    assert_eq!(days.len(), 41);
    assert_eq!(days[0].date_utc, "2026-02-24");
    assert_eq!(days[1].date_utc, "2026-03-03");
    assert_eq!(
        verify_utc_daily_cadence(&days),
        Err(CadenceError::CalendarDayGap {
            index: 1,
            missing_days: 6
        })
    );
    Ok(())
}

#[test]
fn date_verifiers_evaluate_stateful_as_ref_once_per_slot() -> TestResult {
    struct SingleReadDate<'a> {
        valid: &'a str,
        read: core::cell::Cell<bool>,
    }
    impl AsRef<str> for SingleReadDate<'_> {
        fn as_ref(&self) -> &str {
            if self.read.replace(true) {
                "invalid-second-read"
            } else {
                self.valid
            }
        }
    }
    let daily_slots = [
        UtcDailyGridSlot {
            date_utc: SingleReadDate {
                valid: "2026-02-18",
                read: core::cell::Cell::new(false),
            },
            loss: Some(1.0),
        },
        UtcDailyGridSlot {
            date_utc: SingleReadDate {
                valid: "2026-02-19",
                read: core::cell::Cell::new(false),
            },
            loss: Some(2.0),
        },
    ];
    let verified_daily = verify_utc_daily_cadence(&daily_slots)?;
    assert_eq!(
        verified_daily.kind(),
        &CadenceKind::UtcCalendarDay {
            start_date_utc: "2026-02-18".into(),
            end_date_utc: "2026-02-19".into(),
        }
    );
    let session_slots = [
        SessionCalendarSlot {
            date_utc: SingleReadDate {
                valid: "2026-02-18",
                read: core::cell::Cell::new(false),
            },
            session_open: true,
            loss: Some(1.0),
        },
        SessionCalendarSlot {
            date_utc: SingleReadDate {
                valid: "2026-02-19",
                read: core::cell::Cell::new(false),
            },
            session_open: true,
            loss: Some(2.0),
        },
    ];
    let verified_sessions = verify_active_session_cadence(&session_slots)?;
    assert_eq!(
        verified_sessions.kind(),
        &CadenceKind::ActiveMarketSession {
            start_date_utc: "2026-02-18".into(),
            end_date_utc: "2026-02-19".into(),
            calendar_days: 2,
            inactive_days: 0,
        }
    );
    Ok(())
}

fn policy() -> ConsensusReplayVerificationPolicy {
    ConsensusReplayVerificationPolicy {
        dataset_policy: DATA_POLICY,
        pow_params: PowConsensusParams {
            pow_limit_nbits: 0x1d00ffff,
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
        difficulty_rel_tol: 1e-15,
        activation_threshold_abs_tol: 1e-6,
    }
}

#[test]
fn table1_completed_retarget_epochs_are_consecutive_ordinal_steps() -> TestResult {
    let policy = policy();
    let replay = replay_and_verify_manifest_consensus(&root(), EVAL, &policy)?;
    let mut epochs = Vec::new();
    for epoch in replay
        .epochs
        .iter()
        .filter(|r| r.is_complete_epoch && r.as_of_utc.as_str() > "2026-02-17T23:59:59Z")
    {
        assert_eq!(epoch.observed_blocks, 2016);
        let target = policy.pow_params.target_timespan_seconds as f64;
        let fixture = pair(epoch.realized_duration_seconds as f64, target, [target; 3]);
        let loss = evaluate_pair_loss(&fixture, MeanLossMetric::SquaredError)?;
        epochs.push(step(u64::from(epoch.epoch_index), Some(loss)));
    }
    let series = verify_ordinal_step_cadence(&epochs)?;
    assert_eq!(
        series.kind(),
        &CadenceKind::OrdinalStep {
            start_step: 464,
            end_step: 484
        }
    );
    assert_eq!(series.step_count(), 21);
    assert!(newey_west_cadence_mean_se(&series, 2)?.is_finite());
    assert!(stationary_bootstrap_cadence_mean_se(&series, BOOTSTRAP)?.is_finite());
    epochs.retain(|slot| slot.step_index != 470);
    assert_eq!(
        verify_ordinal_step_cadence(&epochs),
        Err(CadenceError::StepGap {
            index: 6,
            missing_steps: 1
        })
    );
    Ok(())
}
