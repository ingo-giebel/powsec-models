// Contract source: concept/CONCEPT.md
//! Gate M3.2 statistical checks independent of forecast alignment.

use powsec_core::inference::{
    InferenceError, StationaryBootstrap, newey_west_mean_se, stationary_bootstrap_mean_se,
};

fn bootstrap(mean_block_length: usize, replications: usize) -> StationaryBootstrap {
    StationaryBootstrap {
        mean_block_length,
        replications,
        seed: [37; 32],
    }
}

#[test]
fn bartlett_weights_and_sample_denominators_match_the_direct_quadratic_form()
-> Result<(), InferenceError> {
    let losses = [1.0, 2.0, 4.0, 8.0];
    for (lag, expected_var) in [115.0 / 64.0, 547.0 / 256.0, 367.0 / 192.0, 367.0 / 256.0]
        .into_iter()
        .enumerate()
    {
        let se = newey_west_mean_se(&losses, lag)?;
        assert!((se * se - expected_var).abs() < 1e-12);
    }
    let alternating = [-1.0, 1.0, -1.0, 1.0];
    assert!((newey_west_mean_se(&alternating, 1)? - 0.25).abs() < 1e-12);
    Ok(())
}

#[test]
fn circular_bootstrap_matches_exact_conditional_variance() -> Result<(), InferenceError> {
    let losses = [1.0, 2.0, 4.0, 8.0];
    // The sample's circular autocovariances are [115, -25, -65, -25] / 16.
    // A restart breaks dependence: lag-k covariance is multiplied by (1 - 1/L)^k.
    for (block, expected_var, tolerance) in [(1, 115.0 / 64.0, 0.038), (2, 1255.0 / 1024.0, 0.028)]
    {
        let settings = bootstrap(block, 100_000);
        let se = stationary_bootstrap_mean_se(&losses, settings)?;
        assert!((se * se - expected_var).abs() < tolerance);
        assert_eq!(se, stationary_bootstrap_mean_se(&losses, settings)?);
    }
    Ok(())
}

#[test]
fn losses_preserve_units_under_shift_and_rescaling() -> Result<(), InferenceError> {
    let losses = [-1.0, 0.0, 3.0, -2.0];
    let transformed = losses.map(|x| 4096.0 - 8.0 * x);
    let settings = bootstrap(3, 21);
    let hac = newey_west_mean_se(&losses, 3)?;
    assert!((newey_west_mean_se(&transformed, 3)? - 8.0 * hac).abs() < 1e-12);
    let stationary = stationary_bootstrap_mean_se(&losses, settings)?;
    assert!(
        (stationary_bootstrap_mean_se(&transformed, settings)? - 8.0 * stationary).abs() < 1e-12
    );
    Ok(())
}

#[test]
fn constant_and_extreme_losses_remain_representable() -> Result<(), InferenceError> {
    let settings = bootstrap(2, 128);
    assert_eq!(newey_west_mean_se(&[f64::MAX; 4], 3)?, 0.0);
    assert_eq!(stationary_bootstrap_mean_se(&[f64::MAX; 4], settings)?, 0.0);
    let almost_max = f64::MAX.next_down();
    let adjacent = [f64::MAX, almost_max];
    let gap = f64::MAX - almost_max;
    assert!((newey_west_mean_se(&adjacent, 0)? / gap - libm::sqrt(0.125)).abs() < 1e-12);
    assert!(stationary_bootstrap_mean_se(&adjacent, settings)? > 0.0);
    assert!(newey_west_mean_se(&[-f64::MAX, f64::MAX], 0)?.is_finite());
    let subnormal = f64::from_bits(256);
    assert!(newey_west_mean_se(&[-subnormal, subnormal], 1)? > 0.0);
    assert!(stationary_bootstrap_mean_se(&[-subnormal, subnormal], settings)? > 0.0);
    Ok(())
}

#[test]
fn invalid_inputs_are_not_silently_removed_or_repaired() {
    let losses = [0.0, 2.0];
    assert_eq!(
        newey_west_mean_se(&[], 0),
        Err(InferenceError::TooFewObservations)
    );
    assert_eq!(
        newey_west_mean_se(&losses, 2),
        Err(InferenceError::InvalidLag)
    );
    assert_eq!(
        newey_west_mean_se(&[1.0, f64::NAN, 2.0], 1),
        Err(InferenceError::NonFinite(1))
    );
    assert_eq!(
        stationary_bootstrap_mean_se(&[9.0], bootstrap(1, 2)),
        Err(InferenceError::TooFewObservations)
    );
    assert_eq!(
        stationary_bootstrap_mean_se(&[f64::NEG_INFINITY, 2.0], bootstrap(1, 2)),
        Err(InferenceError::NonFinite(0))
    );
    assert_eq!(
        stationary_bootstrap_mean_se(&losses, bootstrap(0, 2)),
        Err(InferenceError::InvalidBlockLength)
    );
    assert_eq!(
        stationary_bootstrap_mean_se(&losses, bootstrap(1, 1)),
        Err(InferenceError::TooFewReplications)
    );
}

#[test]
fn inference_diagnostics_identify_each_failure() {
    use InferenceError::*;
    for (error, expected) in [
        (
            TooFewObservations,
            "inference requires at least two observations",
        ),
        (NonFinite(7), "nonfinite loss at observation 7"),
        (InvalidLag, "HAC lag must be smaller than the sample size"),
        (InvalidBlockLength, "mean block length must be at least one"),
        (
            TooFewReplications,
            "bootstrap requires at least two replications",
        ),
        (
            StandardErrorOverflow,
            "standard error overflows in loss units",
        ),
        (
            RejectionLimitExceeded,
            "bootstrap uniform draw exceeded the rejection limit",
        ),
    ] {
        assert_eq!(error.to_string(), expected);
    }
}

#[test]
fn two_and_five_bootstrap_means_match_two_pass_sample_sd() -> Result<(), InferenceError> {
    use rand_chacha::{
        ChaCha20Rng,
        rand_core::{Rng, SeedableRng},
    };
    let losses = [10.0, 20.0, 30.0, 40.0];
    // With unit blocks, every transition consumes a restart word and then an
    // independent index. Four divides 2^64, so the low two bits suffice.
    let mut rng = ChaCha20Rng::from_seed(bootstrap(1, 5).seed);
    let means: [f64; 5] = std::array::from_fn(|_| {
        let mut sum = losses[(rng.next_u64() & 3) as usize];
        for _ in 1..4 {
            let _restart = rng.next_u64();
            sum += losses[(rng.next_u64() & 3) as usize];
        }
        sum / 4.0
    });
    assert_ne!(means[0], means[1]);
    for b in [2, 5] {
        let mean = means[..b].iter().sum::<f64>() / b as f64;
        let ss = means[..b]
            .iter()
            .map(|m| (m - mean) * (m - mean))
            .sum::<f64>();
        let expected = libm::sqrt(ss / (b - 1) as f64);
        let se = stationary_bootstrap_mean_se(&losses, bootstrap(1, b))?;
        assert!(
            (se - expected).abs() <= 1e-13,
            "B={b}: {se} vs {expected}, means={means:?}"
        );
    }
    Ok(())
}
