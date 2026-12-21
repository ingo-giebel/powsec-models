// Contract source: concept/CONCEPT.md
//! Paired calendar losses, exceedance, and rank-agreement checks for Table 3.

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

#[test]
fn spearman_uses_average_ranks_for_asymmetric_ties() {
    use powsec_core::scoring::spearman_rank_agreement;

    let pairs = [(1.0, 1.0), (1.0, 3.0), (1.0, 2.0), (4.0, 3.0), (5.0, 4.0)];
    // Ranked columns [2, 2, 2, 4, 5] and [1, 3.5, 2, 3.5, 5].
    let expected = 7.0 / 76.0_f64.sqrt();
    let permuted = [pairs[3], pairs[1], pairs[4], pairs[0], pairs[2]];
    let swapped = pairs.map(|(x, y)| (y, x));
    let negated = pairs.map(|(x, y)| (x, -y));
    for (input, want) in [
        (pairs, expected),
        (permuted, expected),
        (swapped, expected),
        (negated, -expected),
    ] {
        assert!(
            spearman_rank_agreement(&input)
                .is_ok_and(|value| value.is_some_and(|rank| (rank - want).abs() <= 1e-14))
        );
    }
}

#[test]
fn spearman_handles_signed_zero_extreme_values_and_perfect_agreement() {
    use powsec_core::scoring::spearman_rank_agreement;

    let pairs = [
        (-f64::MAX, -10.0),
        (-0.0, 1.0),
        (0.0, 1.0),
        (f64::MAX, 10.0),
    ];
    assert_eq!(spearman_rank_agreement(&pairs), Ok(Some(1.0)));
    assert_eq!(
        spearman_rank_agreement(&pairs.map(|(x, y)| (x, -y))),
        Ok(Some(-1.0))
    );
    assert_eq!(
        spearman_rank_agreement(&[(2.0, 7.0), (1.0, 8.0)]),
        Ok(Some(-1.0))
    );
}

#[test]
fn spearman_marks_undefined_without_silently_discarding_nonfinite_pairs() {
    use powsec_core::scoring::{RankError, spearman_rank_agreement};

    for pairs in [
        &[][..],
        &[(1.0, 2.0)],
        &[(-0.0, 2.0), (0.0, 3.0)],
        &[(1.0, 3.0), (2.0, 3.0)],
    ] {
        assert_eq!(spearman_rank_agreement(pairs), Ok(None));
    }
    assert_eq!(
        spearman_rank_agreement(&[(f64::NAN, 1.0)]),
        Err(RankError { index: 0 })
    );
    assert_eq!(
        spearman_rank_agreement(&[(1.0, 2.0), (1.0, f64::INFINITY), (f64::NEG_INFINITY, 2.0)]),
        Err(RankError { index: 1 })
    );
    assert_eq!(
        RankError { index: 1 }.to_string(),
        "nonfinite value at rank pair 1"
    );
}

#[test]
fn scoring_diagnostics_identify_each_failure() {
    use powsec_core::scoring::{PairLossError, RankError};
    for (error, expected) in [
        (ScoringError::Empty, "cannot score an empty forecast series"),
        (
            ScoringError::NonFinite(7),
            "nonfinite observation or forecast at pair 7",
        ),
        (
            ScoringError::CrossedQuantiles(7),
            "crossed forecast quantiles at pair 7",
        ),
        (
            ScoringError::ResidualOverflow(7),
            "forecast residual overflows at pair 7",
        ),
    ] {
        assert_eq!(error.to_string(), expected);
    }
    for (error, expected) in [
        (
            PairLossError::NonFinite,
            "nonfinite observation or forecast",
        ),
        (
            PairLossError::CrossedQuantiles,
            "crossed forecast quantiles",
        ),
        (
            PairLossError::ResidualOverflow,
            "forecast residual overflows",
        ),
        (PairLossError::LossOverflow, "forecast loss overflows"),
        (
            PairLossError::ObservedMismatch,
            "paired forecasts disagree on the observation",
        ),
        (
            PairLossError::AvailabilityMismatch,
            "paired forecasts disagree on availability",
        ),
    ] {
        assert_eq!(error.to_string(), expected);
    }
    assert_eq!(
        RankError { index: 7 }.to_string(),
        "nonfinite value at rank pair 7"
    );
}
