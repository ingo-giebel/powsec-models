// Contract source: concept/CONCEPT.md
//! Gate `M3.1` integration, Bayesian tower-property, and `proptest` invariant suite for the
//! Regime 2 conditioned Stage 0 conjugate Poisson-Gaussian jump-posterior driver (`CONCEPT.md`
//! §§3.1 Table 2, 4.1; `MILESTONES.md` §2.5).

use std::path::PathBuf;

use proptest::prelude::*;

use powsec_core::dataset::DatasetVerificationPolicy;
use powsec_core::rng::{RngStageId, SimulationError, StepStageRng};
use powsec_core::scenario::{
    ExogenousFactorsConfig, ScenarioLoaderPolicy, load_verified_scenario_file,
};
use powsec_core::stage0::{
    Stage0State, advance_stage0_conditioned_step, advance_stage0_conditioned_step_with_posterior,
    advance_stage0_step, evaluate_conditioned_jump_posterior,
};

fn repo_root() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../..")
}

#[test]
fn live_baseline_scenario_matches_normative_m31_benchmarks() {
    let policy = ScenarioLoaderPolicy {
        schema_rel_path: String::from("configuration/scenario.schema.json"),
        dataset_policy: DatasetVerificationPolicy {
            max_json_depth: 32,
            signaling_share_abs_tol: 1.0e-6,
        },
    };
    let verified = load_verified_scenario_file(
        &repo_root(),
        "configuration/baseline-bitcoin-2026.json",
        &policy,
    )
    .expect("baseline-bitcoin-2026.json must validate");
    let cfg = verified.config.exogenous_factors;

    // Normative benchmark (a): baseline-bitcoin-2026.json at dt_h = 1, y_t = -0.03.
    let post = evaluate_conditioned_jump_posterior(&cfg, 1.0, -0.03, 0, 0)
        .expect("baseline y_t = -0.03 posterior must certify");
    assert_eq!(post.certified_max_jumps, 4);
    assert!((post.prior_jump_ge_1_prob - 0.000_456_5).abs() < 5.0e-7);
    assert!((post.posterior_jump_ge_1_prob - 0.948_16).abs() < 5.0e-6);
    assert!(post.omitted_tail_mass_upper_bound <= cfg.posterior_jump_tail_mass_tol);

    // Normative benchmark (b): rare observation with posterior mode n = 17 > 16.
    let dt_yr = 1.0 / 8_760.0;
    let a_f = 0.04 - 0.5 * (0.01 * 0.01) - 4.0 * libm::expm1(-0.002);
    let y_rare = a_f * dt_yr - 0.034;

    let mut cfg_16 = ExogenousFactorsConfig {
        ai_equity_drift_annual: 0.04,
        ai_equity_vol_annual: 0.01,
        jump_intensity_per_year: 4.0,
        jump_mean_log_btc: -0.002,
        jump_std_log_btc: 0.0,
        ai_cojump_beta: 1.0,
        max_posterior_jump_count: 16,
        posterior_jump_tail_mass_tol: 1.0e-12,
        ..cfg
    };
    let mut rng_fail = StepStageRng::new(&[0x31; 32], 5, RngStageId::Stage0Exogenous, 12, 4096);
    let mut state_fail = Stage0State::new();
    let err = advance_stage0_conditioned_step_with_posterior(
        &cfg_16,
        &mut state_fail,
        90_000.0,
        90_000.0,
        1.0,
        y_rare,
        &mut rng_fail,
    )
    .expect_err("N_{J,max} = 16 must fail closed on mode 17 posterior");
    assert_eq!(
        err,
        SimulationError::PosteriorJumpTruncationExceeded {
            path_index: 5,
            step_index: 12,
            max_posterior_jump_count: 16,
        }
    );
    assert_eq!(rng_fail.words_consumed(), 0);
    assert_eq!(state_fail.ai_equity_factor, 1.0);

    cfg_16.max_posterior_jump_count = 64;
    let mut rng_ok = StepStageRng::new(&[0x31; 32], 5, RngStageId::Stage0Exogenous, 12, 4096);
    let mut state_ok = Stage0State::new();
    let (step_b, post_b) = advance_stage0_conditioned_step_with_posterior(
        &cfg_16,
        &mut state_ok,
        90_000.0,
        90_000.0,
        1.0,
        y_rare,
        &mut rng_ok,
    )
    .expect("N_{J,max} = 64 must adaptively expand to N_t = 19");
    assert_eq!(post_b.certified_max_jumps, 19);
    assert_eq!(post_b.mode_jump_count(), 17);
    assert!(post_b.omitted_tail_mass_upper_bound <= 1.40e-14);
    assert!(step_b.jump_count >= 2 && step_b.jump_count <= 19);
    assert_eq!(
        step_b.rng_words_consumed,
        12 + 12 * u128::from(step_b.jump_count)
    );
    assert!(
        (step_b.cumulative_btc_log_jump - (step_b.jump_count as f64) * (-0.002)).abs() < 1.0e-15
    );
    assert!(step_b.intra_step_log_minimum <= 0.0_f64.min(step_b.exo_btc_log_return));
}

#[test]
fn bayesian_tower_property_recovers_unconditional_marginal_moments_and_covariance() {
    let cfg = ExogenousFactorsConfig {
        btc_drift_annual: 0.18,
        btc_vol_annual: 0.64,
        ai_equity_drift_annual: -0.10,
        ai_equity_vol_annual: 0.52,
        correlation_btc_ai_equity: 0.60,
        jump_intensity_per_year: 54.75,
        jump_mean_log_btc: -0.08,
        jump_std_log_btc: 0.05,
        ai_cojump_beta: 0.85,
        max_posterior_jump_count: 64,
        posterior_jump_tail_mass_tol: 1.0e-12,
        unconditional_poisson_log_tail: -200.0,
    };
    let step_hours = 24.0;
    let dt_yr = step_hours / 8_760.0;
    let paths = 16_384_u64;

    let mut sum_btc_ratio = 0.0;
    let mut sum_btc_ratio_sq = 0.0;
    let mut sum_jumps = 0.0;
    let mut sum_jump_log = 0.0;
    let mut sum_ret_p = 0.0;
    let mut sum_ret_f = 0.0;
    let mut sum_ret_pf = 0.0;
    let mut sum_ret_p_sq = 0.0;
    let mut sum_ret_f_sq = 0.0;

    let seed_forward = [0xA5_u8; 32];
    let seed_cond = [0x5A_u8; 32];

    for path in 0..paths {
        let mut rng_fwd =
            StepStageRng::new(&seed_forward, path, RngStageId::Stage0Exogenous, 0, 4096);
        let fwd = advance_stage0_step(
            &cfg,
            &mut Stage0State::new(),
            1.0,
            1.0,
            step_hours,
            &mut rng_fwd,
        )
        .expect("forward Stage 0 draw must succeed");

        let mut rng_cond =
            StepStageRng::new(&seed_cond, path, RngStageId::Stage0Exogenous, 0, 4096);
        let cond = advance_stage0_conditioned_step(
            &cfg,
            &mut Stage0State::new(),
            1.0,
            1.0,
            step_hours,
            fwd.ai_equity_log_return,
            &mut rng_cond,
        )
        .expect("conditioned Stage 0 draw must succeed");

        sum_btc_ratio += cond.exo_btc_price_usd;
        sum_btc_ratio_sq += cond.exo_btc_price_usd * cond.exo_btc_price_usd;
        sum_jumps += cond.jump_count as f64;
        sum_jump_log += cond.cumulative_btc_log_jump;
        sum_ret_p += cond.exo_btc_log_return;
        sum_ret_f += cond.ai_equity_log_return;
        sum_ret_pf += cond.exo_btc_log_return * cond.ai_equity_log_return;
        sum_ret_p_sq += cond.exo_btc_log_return * cond.exo_btc_log_return;
        sum_ret_f_sq += cond.ai_equity_log_return * cond.ai_equity_log_return;
    }

    let n = paths as f64;
    let mean_btc_ratio = sum_btc_ratio / n;
    let var_btc_ratio = (sum_btc_ratio_sq / n - mean_btc_ratio * mean_btc_ratio).max(1.0e-12);
    let expected_btc_ratio = libm::exp(cfg.btc_drift_annual * dt_yr);
    assert!(
        (mean_btc_ratio - expected_btc_ratio).abs() < 5.0 * libm::sqrt(var_btc_ratio / n),
        "tower mean BTC level {mean_btc_ratio} diverged from {expected_btc_ratio}"
    );

    let lambda_step = cfg.jump_intensity_per_year * dt_yr;
    let mean_jumps = sum_jumps / n;
    assert!(
        (mean_jumps - lambda_step).abs() < 5.0 * libm::sqrt(lambda_step / n),
        "tower mean jump count {mean_jumps} diverged from {lambda_step}"
    );

    let mean_jump_log = sum_jump_log / n;
    let expected_jump_log = lambda_step * cfg.jump_mean_log_btc;
    let var_jump_log = lambda_step * (cfg.jump_mean_log_btc.powi(2) + cfg.jump_std_log_btc.powi(2));
    assert!(
        (mean_jump_log - expected_jump_log).abs() < 5.0 * libm::sqrt(var_jump_log / n),
        "tower mean BTC jump sum {mean_jump_log} diverged from {expected_jump_log}"
    );

    let mean_p = sum_ret_p / n;
    let mean_f = sum_ret_f / n;
    let sample_cov = sum_ret_pf / n - mean_p * mean_f;
    let expected_cov =
        (cfg.correlation_btc_ai_equity * cfg.btc_vol_annual * cfg.ai_equity_vol_annual
            + cfg.jump_intensity_per_year
                * cfg.ai_cojump_beta
                * (cfg.jump_mean_log_btc.powi(2) + cfg.jump_std_log_btc.powi(2)))
            * dt_yr;
    let var_p = (sum_ret_p_sq / n - mean_p * mean_p).max(1.0e-12);
    let var_f = (sum_ret_f_sq / n - mean_f * mean_f).max(1.0e-12);
    let cov_se = libm::sqrt((var_p * var_f + sample_cov * sample_cov) / n);
    assert!(
        (sample_cov - expected_cov).abs() < 5.0 * cov_se,
        "tower covariance {sample_cov} diverged from {expected_cov}"
    );
}

#[test]
fn extreme_substep_ai_shock_exceeding_truncation_cap_aborts_with_typed_error() {
    let cfg = ExogenousFactorsConfig {
        btc_drift_annual: 0.0,
        btc_vol_annual: 0.15,
        ai_equity_drift_annual: 0.0,
        ai_equity_vol_annual: 0.15,
        correlation_btc_ai_equity: 0.0,
        jump_intensity_per_year: 17.744_015_884_809_766,
        jump_mean_log_btc: 0.0,
        jump_std_log_btc: 0.0,
        ai_cojump_beta: 0.0,
        max_posterior_jump_count: 128,
        posterior_jump_tail_mass_tol: 1.0e-12,
        unconditional_poisson_log_tail: -100.0,
    };
    let mut rng = StepStageRng::new(&[0x7E; 32], 0, RngStageId::Stage0Exogenous, 0, 8192);
    let mut state = Stage0State::new();
    let err = advance_stage0_conditioned_step_with_posterior(
        &cfg,
        &mut state,
        85_000.0,
        84_000.0,
        0.25,
        -0.149_501_861_318_940_58,
        &mut rng,
    )
    .expect_err("186-sigma 15-minute diffusive shock must exceed N_max=128 posterior tail budget");
    assert_eq!(
        err,
        SimulationError::PosteriorJumpTruncationExceeded {
            path_index: 0,
            step_index: 0,
            max_posterior_jump_count: 128,
        }
    );
}

proptest! {
    #![proptest_config(ProptestConfig::with_cases(64))]

    #[test]
    fn conditioned_posterior_and_step_satisfy_conservation_and_budget_invariants(
        btc_drift in -0.5_f64..0.5,
        btc_vol in 0.15_f64..1.2,
        ai_drift in -0.5_f64..0.5,
        ai_vol in 0.15_f64..1.2,
        rho in -1.0_f64..=1.0,
        lambda_j in 0.0_f64..25.0,
        mu_j in -0.20_f64..0.10,
        sigma_j in 0.0_f64..0.15,
        beta_ai in -2.0_f64..2.0,
        step_hours in 0.25_f64..=24.0,
        obs_ai_z in -12.0_f64..12.0,
        path_idx in 0_u64..1000,
        step_idx in 0_u64..1000,
    ) {
        let step_years = step_hours / 8_760.0;
        let kappa_j_ai = libm::expm1(beta_ai * mu_j + 0.5 * (beta_ai * sigma_j).powi(2));
        let m_f0 = (ai_drift - 0.5 * ai_vol * ai_vol - lambda_j * kappa_j_ai) * step_years;
        let obs_ai_ret = m_f0 + obs_ai_z * ai_vol * libm::sqrt(step_years);

        let cfg = ExogenousFactorsConfig {
            btc_drift_annual: btc_drift,
            btc_vol_annual: btc_vol,
            ai_equity_drift_annual: ai_drift,
            ai_equity_vol_annual: ai_vol,
            correlation_btc_ai_equity: rho,
            jump_intensity_per_year: lambda_j,
            jump_mean_log_btc: mu_j,
            jump_std_log_btc: sigma_j,
            ai_cojump_beta: beta_ai,
            max_posterior_jump_count: 128,
            posterior_jump_tail_mass_tol: 1.0e-12,
            unconditional_poisson_log_tail: -100.0,
        };

        let mut rng = StepStageRng::new(
            &[0x7E; 32],
            path_idx,
            RngStageId::Stage0Exogenous,
            step_idx,
            8192,
        );
        let mut state = Stage0State::new();
        let (step, post) = advance_stage0_conditioned_step_with_posterior(
            &cfg,
            &mut state,
            85_000.0,
            84_000.0,
            step_hours,
            obs_ai_ret,
            &mut rng,
        )
        .expect("randomized in-domain conditioned Stage 0 step must succeed");

        prop_assert_eq!(post.probabilities.len(), (post.certified_max_jumps as usize) + 1);
        let prob_sum: f64 = post.probabilities.iter().sum();
        prop_assert!((prob_sum - 1.0).abs() < 1.0e-12);
        prop_assert!(post.omitted_tail_mass_upper_bound <= cfg.posterior_jump_tail_mass_tol);
        prop_assert!(step.jump_count <= u64::from(post.certified_max_jumps));
        prop_assert_eq!(step.ai_equity_log_return, obs_ai_ret);
        prop_assert!(step.exo_btc_price_usd.is_finite() && step.exo_btc_price_usd > 0.0);
        prop_assert!(step.closing_ai_equity_factor.is_finite() && step.closing_ai_equity_factor > 0.0);
        prop_assert!(step.intra_step_log_minimum <= 0.0_f64.min(step.exo_btc_log_return));
        prop_assert!((0.0..=1.0).contains(&step.intra_step_relative_drawdown));

        let expected_words = match step.jump_count {
            0 => 8,
            1 => 20,
            n => 12 + 12 * u128::from(n),
        };
        prop_assert_eq!(step.rng_words_consumed, expected_words);
    }
}
