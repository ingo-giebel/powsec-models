// Contract source: concept/CONCEPT.md
//! Paired calendar losses and exceedance checks for Table 3.

use powsec_core::scoring::{ForecastPair, QUANTILE_LEVELS, ScoringError, score_forecasts};

fn assert_close(actual: f64, expected: f64) {
    assert!(
        (actual - expected).abs() <= 1.0e-14,
        "{actual} != {expected}"
    );
}

#[test]
fn scores_asymmetric_losses_with_strict_exceedance() -> Result<(), ScoringError> {
    let scores = score_forecasts(&[
        ForecastPair {
            observed: 1.0,
            point: 5.0,
            quantiles: [1.0, 3.0, 5.0],
        },
        ForecastPair {
            observed: 5.0,
            point: 5.0,
            quantiles: [1.0, 3.0, 5.0],
        },
        ForecastPair {
            observed: 6.0,
            point: 4.0,
            quantiles: [1.0, 3.0, 5.0],
        },
    ])?;
    assert_eq!(QUANTILE_LEVELS, [0.05, 0.50, 0.95]);
    assert_eq!(scores.count, 3);
    assert_close(scores.rmse, (20.0_f64 / 3.0).sqrt());
    for (actual, total) in scores.mean_pinball.into_iter().zip([0.45, 3.5, 1.15]) {
        assert_close(actual, total / 3.0);
    }
    assert_eq!(scores.exceedance, [2.0 / 3.0, 2.0 / 3.0, 1.0 / 3.0]);
    Ok(())
}

#[test]
fn perfect_forecasts_allow_equal_quantiles_and_signed_zero() -> Result<(), ScoringError> {
    let scores = score_forecasts(&[ForecastPair {
        observed: -0.0,
        point: 0.0,
        quantiles: [-0.0, 0.0, 0.0],
    }])?;
    assert_eq!(scores.count, 1);
    assert_eq!(scores.rmse.to_bits(), 0);
    assert_eq!(scores.mean_pinball.map(f64::to_bits), [0; 3]);
    assert_eq!(scores.exceedance, [0.0; 3]);
    Ok(())
}

#[test]
fn finite_extremes_do_not_overflow_or_underflow_when_squared() -> Result<(), ScoringError> {
    for observed in [f64::MAX, f64::MIN_POSITIVE] {
        let pair = ForecastPair {
            observed,
            point: 0.0,
            quantiles: [0.0; 3],
        };
        let scores = score_forecasts(&[pair; 4])?;
        assert_eq!(scores.rmse, observed);
        assert_eq!(scores.mean_pinball, QUANTILE_LEVELS.map(|q| observed * q));
        assert_eq!(scores.exceedance, [1.0; 3]);
    }
    Ok(())
}

#[test]
fn rejects_empty_or_invalid_pairs_without_dropping_them() {
    let valid = ForecastPair {
        observed: 1.0,
        point: 1.0,
        quantiles: [0.0, 1.0, 2.0],
    };
    assert_eq!(score_forecasts(&[]), Err(ScoringError::Empty));
    for invalid in [
        ForecastPair {
            observed: f64::NAN,
            ..valid
        },
        ForecastPair {
            point: f64::INFINITY,
            ..valid
        },
        ForecastPair {
            quantiles: [f64::NEG_INFINITY, 0.0, 1.0],
            ..valid
        },
    ] {
        assert_eq!(
            score_forecasts(&[valid, invalid]),
            Err(ScoringError::NonFinite(1))
        );
    }
    for quantiles in [[1.0, 0.0, 2.0], [0.0, 2.0, 1.0]] {
        assert_eq!(
            score_forecasts(&[valid, ForecastPair { quantiles, ..valid }]),
            Err(ScoringError::CrossedQuantiles(1))
        );
    }
    for invalid in [
        ForecastPair {
            observed: f64::MAX,
            point: -f64::MAX,
            ..valid
        },
        ForecastPair {
            observed: -f64::MAX,
            quantiles: [f64::MAX; 3],
            ..valid
        },
    ] {
        assert_eq!(
            score_forecasts(&[valid, invalid]),
            Err(ScoringError::ResidualOverflow(1))
        );
    }
}
