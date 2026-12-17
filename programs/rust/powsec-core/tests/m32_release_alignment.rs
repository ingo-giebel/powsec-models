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
