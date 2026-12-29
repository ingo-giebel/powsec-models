// Contract source: concept/CONCEPT.md
//! Property-based (`proptest`) invariant suite for Gate `M3.4`:
//! 1. Forecast scoring (`powsec_core::scoring::score_forecasts`): non-negativity, exact zero loss on
//!    identical targets, simultaneous additive translation invariance, positive scale equivariance,
//!    and ordered quantile exceedance monotonicity;
//! 2. Dependence-aware inference & rank agreement (`powsec_core::inference`, `powsec_core::scoring`):
//!    non-negativity, finiteness, positive scale equivariance, deterministic seed reproducibility,
//!    and Spearman rank correlation bounds and monotone-transform invariance;
//! 3. Regime 2 conditioned Stage 0 (`powsec_core::stage0`): conjugate Poisson-Gaussian jump
//!    posterior normalization, certified tail-mass upper bound, zero-beta recovery of truncated
//!    Poisson prior, CDF inversion validity, and intra-step log-minimum bounds;
//! 4. Consensus arithmetic (`powsec_core::consensus`): canonical compact `nBits` round-trip
//!    idempotence and `[1/4, 4x]` epoch timespan retarget clamping bounded by `pow_limit`;
//! 5. Matched-stream 5-player ablation (`powsec_core::ablation`): exact Shapley efficiency,
//!    interaction symmetry, dummy-player invariance, and short `FullFactorial32` Stage 0
//!    matched-step bit-identity;
//! 6. Early-warning binary classification (`powsec_core::early_warning`): recall, false-alarm,
//!    precision, Hanssen-Kuipers skill bounds, and exact Clopper-Pearson interval containment.

use std::fs;
use std::io::Write as _;
use std::path::PathBuf;

use proptest::prelude::*;

use powsec_core::ablation::{
    AblationDesignMode, AblationExecutionPolicy, ContinuousDaaProxyPolicy, compute_exact_shapley_5,
    execute_matched_stream_ablation,
};
use powsec_core::consensus::{
    PowConsensusParams, Uint256, calculate_next_work_required, parse_nbits_lower_hex8,
};
use powsec_core::dataset::DatasetVerificationPolicy;
use powsec_core::early_warning::compute_binary_classification;
use powsec_core::inference::{
    StationaryBootstrap, newey_west_mean_se, stationary_bootstrap_mean_se,
};
use powsec_core::orchestrator::ConservationTolerancePolicy;
use powsec_core::rng::{RngStageId, StepStageRng};
use powsec_core::scenario::{
    ExogenousFactorsConfig, ScenarioLoaderPolicy, VerifiedScenario, load_verified_scenario_file,
};
use powsec_core::scoring::{ForecastPair, score_forecasts, spearman_rank_agreement};
use powsec_core::stage0::{
    Stage0State, advance_stage0_conditioned_step, evaluate_conditioned_jump_posterior,
};
use powsec_core::wire_json::parse_wire_json_bytes;

type PropertyLoaderResult<T> = Result<T, Box<dyn std::error::Error>>;

fn repo_root() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../..")
}

#[test]
#[cfg(unix)]
fn deep_plan_accepts_an_empty_lib_catalog() -> PropertyLoaderResult<()> {
    use std::process::Command;

    let root = repo_root();
    // Release history is absent in mutation sandboxes and source archives.
    if !root.join(".git").exists()
        || !Command::new("git")
            .current_dir(&root)
            .args(["rev-parse", "--verify", "refs/tags/v2.0.0"])
            .output()?
            .status
            .success()
        || Command::new("cargo-mutants")
            .arg("--version")
            .output()
            .is_err()
    {
        writeln!(
            std::io::stderr().lock(),
            "SKIPPED deep lane plan: needs the v2.0.0 tag and cargo-mutants"
        )?;
        return Ok(());
    }
    let output = Command::new(root.join("programs/shell/check-deep.sh"))
        .current_dir(&root)
        .args(["--plan", "--scope", "lib"])
        .output()?;
    assert!(
        output.status.success(),
        "{}",
        String::from_utf8_lossy(&output.stderr)
    );
    let plan = String::from_utf8(output.stdout)?;
    for field in ["mode=plan", "scope=lib", "total_mutants=0"] {
        assert!(
            plan.split_whitespace().any(|token| token == field),
            "{plan}"
        );
    }
    Ok(())
}

fn load_runtime_scenario_loader_policy() -> PropertyLoaderResult<ScenarioLoaderPolicy> {
    let raw = fs::read(repo_root().join("configuration/cli-runtime-policy.json"))?;
    let wire = parse_wire_json_bytes(&raw, 32)?;
    let root = wire.as_object()?;
    let schema_rel_path = root["scenario_schema_rel_path"].as_str()?.to_owned();
    let max_json_depth = usize::try_from(root["max_json_depth"].as_u64_exact()?)?;
    let signaling_share_abs_tol = root["signaling_share_abs_tol"].as_f64_finite()?;
    Ok(ScenarioLoaderPolicy {
        schema_rel_path,
        dataset_policy: DatasetVerificationPolicy {
            max_json_depth,
            signaling_share_abs_tol,
        },
    })
}

fn load_ex_ante_scenario() -> PropertyLoaderResult<VerifiedScenario> {
    let policy = load_runtime_scenario_loader_policy()?;
    Ok(load_verified_scenario_file(
        &repo_root(),
        "configuration/ex-ante-bitcoin-20260217.json",
        &policy,
    )?)
}

fn load_baseline_scenario() -> PropertyLoaderResult<VerifiedScenario> {
    let policy = load_runtime_scenario_loader_policy()?;
    Ok(load_verified_scenario_file(
        &repo_root(),
        "configuration/baseline-bitcoin-2026.json",
        &policy,
    )?)
}

struct BacktestTestPolicies {
    consensus: PowConsensusParams,
    ew_alpha: f64,
    ew_abs_tol: f64,
    ew_max_trials: u32,
    ablation_daa: ContinuousDaaProxyPolicy,
    ablation_tol: ConservationTolerancePolicy,
}

fn load_backtest_policies() -> PropertyLoaderResult<BacktestTestPolicies> {
    let raw = fs::read(repo_root().join("configuration/backtest-policy.json"))?;
    let wire = parse_wire_json_bytes(&raw, 32)?;
    let root = wire.as_object()?;
    let cr = root["consensus_replay"].as_object()?;
    let ew = root["early_warning"].as_object()?;
    let ab = root["ablation"].as_object()?;
    let tol = ab["conservation_tolerances"].as_object()?;

    let consensus = PowConsensusParams {
        pow_limit_nbits: parse_nbits_lower_hex8(cr["pow_limit_nbits_hex"].as_str()?)?,
        target_timespan_seconds: cr["target_timespan_seconds"].as_i64_exact()?,
        retarget_interval_blocks: u32::try_from(cr["retarget_interval_blocks"].as_u64_exact()?)?,
        min_timespan_divisor: cr["min_timespan_divisor"].as_i64_exact()?,
        max_timespan_multiplier: cr["max_timespan_multiplier"].as_i64_exact()?,
        no_retargeting: cr["no_retargeting"].as_bool()?,
        bip54_timewarp: None,
        bip94_boundary_grace_seconds: None,
    };
    consensus.validate()?;

    Ok(BacktestTestPolicies {
        consensus,
        ew_alpha: ew["binomial_confidence_alpha"].as_f64_finite()?,
        ew_abs_tol: ew["binomial_ci_abs_tol"].as_f64_finite()?,
        ew_max_trials: u32::try_from(ew["binomial_max_trials"].as_u64_exact()?)?,
        ablation_daa: ContinuousDaaProxyPolicy {
            adjustment_rate_per_day: ab["continuous_daa_adjustment_rate_per_day"]
                .as_f64_finite()?,
            min_difficulty_factor: ab["continuous_daa_min_difficulty_factor"].as_f64_finite()?,
        },
        ablation_tol: ConservationTolerancePolicy {
            btc_abs_tol: tol["btc_abs_tol"].as_f64_finite()?,
            btc_rel_tol: tol["btc_rel_tol"].as_f64_finite()?,
            usd_abs_tol: tol["usd_abs_tol"].as_f64_finite()?,
            usd_rel_tol: tol["usd_rel_tol"].as_f64_finite()?,
        },
    })
}

fn forecast_pair_strategy() -> impl Strategy<Value = ForecastPair> {
    (
        -500.0_f64..500.0_f64,
        -500.0_f64..500.0_f64,
        -500.0_f64..500.0_f64,
        0.0_f64..200.0_f64,
        0.0_f64..200.0_f64,
    )
        .prop_map(|(observed, point, q05, d1, d2)| ForecastPair {
            observed,
            point,
            quantiles: [q05, q05 + d1, q05 + d1 + d2],
        })
}

proptest! {
    #![proptest_config(ProptestConfig::with_cases(24))]

    #[test]
    fn prop_score_forecasts_loss_translation_scale_and_exceedance_invariants(
        pairs in prop::collection::vec(forecast_pair_strategy(), 1..=32),
        shift in -250.0_f64..250.0_f64,
        scale in 0.05_f64..20.0_f64,
        dyadic_exp in -6_i32..=6_i32,
    ) {
        let base = score_forecasts(&pairs)
            .map_err(|err| TestCaseError::fail(err.to_string()))?;
        prop_assert_eq!(base.count, pairs.len());
        prop_assert!(base.rmse.is_finite() && base.rmse >= 0.0);
        for (idx, &pb) in base.mean_pinball.iter().enumerate() {
            prop_assert!(pb.is_finite() && pb >= 0.0, "pinball[{idx}]={pb}");
        }
        prop_assert!(
            0.0 <= base.exceedance[2]
                && base.exceedance[2] <= base.exceedance[1]
                && base.exceedance[1] <= base.exceedance[0]
                && base.exceedance[0] <= 1.0,
            "exceedance ordering violated: {:?}",
            base.exceedance
        );

        let exact_pairs: Vec<ForecastPair> = pairs
            .iter()
            .map(|p| ForecastPair {
                observed: p.observed,
                point: p.observed,
                quantiles: [p.observed, p.observed, p.observed],
            })
            .collect();
        let exact = score_forecasts(&exact_pairs)
            .map_err(|err| TestCaseError::fail(err.to_string()))?;
        prop_assert_eq!(exact.rmse, 0.0);
        prop_assert_eq!(exact.mean_pinball, [0.0, 0.0, 0.0]);
        prop_assert_eq!(exact.exceedance, [0.0, 0.0, 0.0]);

        let shifted_pairs: Vec<ForecastPair> = pairs
            .iter()
            .map(|p| ForecastPair {
                observed: p.observed + shift,
                point: p.point + shift,
                quantiles: p.quantiles.map(|q| q + shift),
            })
            .collect();
        let shifted = score_forecasts(&shifted_pairs)
            .map_err(|err| TestCaseError::fail(err.to_string()))?;
        let rmse_tol = 1.0e-10 * (1.0 + base.rmse + shift.abs());
        prop_assert!(
            (shifted.rmse - base.rmse).abs() <= rmse_tol,
            "rmse shift drift: base={} shifted={} tol={}",
            base.rmse,
            shifted.rmse,
            rmse_tol
        );
        for k in 0..3 {
            let pb_tol = 1.0e-10 * (1.0 + base.mean_pinball[k] + shift.abs());
            prop_assert!(
                (shifted.mean_pinball[k] - base.mean_pinball[k]).abs() <= pb_tol,
                "pinball[{k}] shift drift: base={} shifted={} tol={}",
                base.mean_pinball[k],
                shifted.mean_pinball[k],
                pb_tol
            );
        }

        let scaled_pairs: Vec<ForecastPair> = pairs
            .iter()
            .map(|p| ForecastPair {
                observed: p.observed * scale,
                point: p.point * scale,
                quantiles: p.quantiles.map(|q| q * scale),
            })
            .collect();
        let scaled = score_forecasts(&scaled_pairs)
            .map_err(|err| TestCaseError::fail(err.to_string()))?;
        let s_rmse_tol = 1.0e-10 * (1.0 + scale * base.rmse);
        prop_assert!(
            (scaled.rmse - scale * base.rmse).abs() <= s_rmse_tol,
            "rmse scale drift: expected={} got={}",
            scale * base.rmse,
            scaled.rmse
        );
        for k in 0..3 {
            let s_pb_tol = 1.0e-10 * (1.0 + scale * base.mean_pinball[k]);
            prop_assert!(
                (scaled.mean_pinball[k] - scale * base.mean_pinball[k]).abs() <= s_pb_tol,
                "pinball[{k}] scale drift: expected={} got={}",
                scale * base.mean_pinball[k],
                scaled.mean_pinball[k]
            );
        }
        let dyadic_scale = 2.0_f64.powi(dyadic_exp);
        let dyadic_pairs: Vec<ForecastPair> = pairs
            .iter()
            .map(|p| ForecastPair {
                observed: p.observed * dyadic_scale,
                point: p.point * dyadic_scale,
                quantiles: p.quantiles.map(|q| q * dyadic_scale),
            })
            .collect();
        let dyadic_scaled = score_forecasts(&dyadic_pairs)
            .map_err(|err| TestCaseError::fail(err.to_string()))?;
        prop_assert_eq!(dyadic_scaled.exceedance, base.exceedance);
    }

    #[test]
    fn prop_inference_se_scale_seed_and_spearman_monotone_invariants(
        losses in prop::collection::vec(-100.0_f64..100.0_f64, 4..=24),
        max_lag_raw in 0_usize..10_usize,
        scale in 0.1_f64..10.0_f64,
        seed_byte in any::<u8>(),
        block_len in 1_usize..=5_usize,
        replications in 4_usize..=20_usize,
        xs in prop::collection::vec(-50.0_f64..50.0_f64, 3..=20),
        ys in prop::collection::vec(-50.0_f64..50.0_f64, 3..=20),
        mono_scale in 0.1_f64..5.0_f64,
        mono_shift in -10.0_f64..10.0_f64,
    ) {
        let max_lag = max_lag_raw % losses.len();
        let nw = newey_west_mean_se(&losses, max_lag)
            .map_err(|err| TestCaseError::fail(err.to_string()))?;
        prop_assert!(nw.is_finite() && nw >= 0.0);

        let scaled_losses: Vec<f64> = losses.iter().map(|v| v * scale).collect();
        let nw_scaled = newey_west_mean_se(&scaled_losses, max_lag)
            .map_err(|err| TestCaseError::fail(err.to_string()))?;
        let nw_tol = 1.0e-11 * (1.0 + scale * nw);
        prop_assert!(
            (nw_scaled - scale * nw).abs() <= nw_tol,
            "newey-west scale drift: expected={} got={}",
            scale * nw,
            nw_scaled
        );

        let settings = StationaryBootstrap {
            mean_block_length: block_len,
            replications,
            seed: [seed_byte; 32],
        };
        let sb1 = stationary_bootstrap_mean_se(&losses, settings)
            .map_err(|err| TestCaseError::fail(err.to_string()))?;
        let sb2 = stationary_bootstrap_mean_se(&losses, settings)
            .map_err(|err| TestCaseError::fail(err.to_string()))?;
        prop_assert!(sb1.is_finite() && sb1 >= 0.0);
        prop_assert_eq!(sb1.to_bits(), sb2.to_bits());

        let sb_scaled = stationary_bootstrap_mean_se(&scaled_losses, settings)
            .map_err(|err| TestCaseError::fail(err.to_string()))?;
        let sb_tol = 1.0e-11 * (1.0 + scale * sb1);
        prop_assert!(
            (sb_scaled - scale * sb1).abs() <= sb_tol,
            "bootstrap scale drift: expected={} got={}",
            scale * sb1,
            sb_scaled
        );

        let n = xs.len().min(ys.len());
        let paired: Vec<(f64, f64)> = xs.iter().copied().zip(ys.iter().copied()).take(n).collect();
        if let Some(rho) = spearman_rank_agreement(&paired)
            .map_err(|err| TestCaseError::fail(err.to_string()))?
        {
            prop_assert!((-1.0..=1.0).contains(&rho), "rho out of range: {rho}");
        }

        // Distinct values guarantee non-constant margins for strict monotone transforms.
        let distinct_inc: Vec<(f64, f64)> = (0..n)
            .map(|i| {
                let x = i as f64 + 0.01 * (xs[i].abs());
                (x, mono_scale * x + mono_shift + 0.05 * x * x)
            })
            .collect();
        let rho_inc = spearman_rank_agreement(&distinct_inc)
            .map_err(|err| TestCaseError::fail(err.to_string()))?
            .ok_or_else(|| TestCaseError::fail("expected Some(rho) for strictly increasing"))?;
        prop_assert!((rho_inc - 1.0).abs() <= 1.0e-12, "rho_inc={rho_inc}");

        let distinct_dec: Vec<(f64, f64)> = (0..n)
            .map(|i| {
                let x = i as f64 + 0.01 * (xs[i].abs());
                (x, -(mono_scale * x + 0.05 * x * x) + mono_shift)
            })
            .collect();
        let rho_dec = spearman_rank_agreement(&distinct_dec)
            .map_err(|err| TestCaseError::fail(err.to_string()))?
            .ok_or_else(|| TestCaseError::fail("expected Some(rho) for strictly decreasing"))?;
        prop_assert!((rho_dec + 1.0).abs() <= 1.0e-12, "rho_dec={rho_dec}");
    }

    #[test]
    fn prop_stage0_conditioned_posterior_and_step_invariants(
        y_t in -0.20_f64..=0.20_f64,
        u_raw in 1.0e-9_f64..1.0_f64,
        seed_byte in any::<u8>(),
        step_index in 0_u64..128_u64,
    ) {
        let verified = load_ex_ante_scenario()
            .map_err(|err| TestCaseError::fail(err.to_string()))?;
        let cfg = verified.config.exogenous_factors;
        let step_hours = verified.config.simulation.time_step_hours;
        let opening_price = verified
            .config
            .engine5_liquidity_cascade
            .initial_btc_price_usd;

        let post = evaluate_conditioned_jump_posterior(&cfg, step_hours, y_t, 0, step_index)
            .map_err(|err| TestCaseError::fail(err.to_string()))?;
        prop_assert_eq!(post.probabilities.len(), (post.certified_max_jumps as usize) + 1);
        let mut sum = 0.0_f64;
        for &p in &post.probabilities {
            prop_assert!(p.is_finite() && p >= 0.0, "negative/nonfinite prob: {p}");
            sum += p;
        }
        prop_assert!((sum - 1.0).abs() <= 1.0e-12, "posterior sum={sum}");
        prop_assert!(
            post.omitted_tail_mass_upper_bound >= 0.0
                && post.omitted_tail_mass_upper_bound <= cfg.posterior_jump_tail_mass_tol,
            "tail bound {} > tol {}",
            post.omitted_tail_mass_upper_bound,
            cfg.posterior_jump_tail_mass_tol
        );
        let sampled_jumps = post
            .invert_cdf(u_raw)
            .map_err(|err| TestCaseError::fail(err.to_string()))?;
        prop_assert!(sampled_jumps <= post.certified_max_jumps);

        // Zero co-jump beta decouples jumps from the observation, so evaluate on a diffusive-scale
        // shock (up to +/-0.02, ~6 sigma hourly) where the conservative Gaussian-peak tail bound
        // certifies within the scenario's max_posterior_jump_count.
        let cfg_zero_beta = ExogenousFactorsConfig {
            ai_cojump_beta: 0.0,
            ..cfg
        };
        let prior_post =
            evaluate_conditioned_jump_posterior(&cfg_zero_beta, step_hours, y_t * 0.1, 0, step_index)
                .map_err(|err| TestCaseError::fail(err.to_string()))?;
        let lambda = cfg.jump_intensity_per_year * (step_hours / 8_760.0);
        let n_max = prior_post.certified_max_jumps as usize;
        let mut raw_poisson = Vec::with_capacity(n_max + 1);
        let mut term = (-lambda).exp();
        raw_poisson.push(term);
        for k in 1..=n_max {
            term *= lambda / (k as f64);
            raw_poisson.push(term);
        }
        let z: f64 = raw_poisson.iter().sum();
        for (k, (&got, &raw_p)) in prior_post.probabilities.iter().zip(&raw_poisson).enumerate() {
            let expected = raw_p / z;
            prop_assert!(
                (got - expected).abs() <= 1.0e-12,
                "zero-beta posterior[{k}]={got} expected={expected}"
            );
        }

        let mut rng = StepStageRng::new(
            &[seed_byte; 32],
            0,
            RngStageId::Stage0Exogenous,
            step_index,
            verified.config.simulation.max_step_rng_words,
        );
        let mut state = Stage0State::new();
        let step = advance_stage0_conditioned_step(
            &cfg,
            &mut state,
            opening_price,
            opening_price,
            step_hours,
            y_t,
            &mut rng,
        )
        .map_err(|err| TestCaseError::fail(err.to_string()))?;
        prop_assert!(step.intra_step_log_minimum.is_finite());
        prop_assert!(
            step.intra_step_log_minimum <= 0.0,
            "m_exo={} > 0.0",
            step.intra_step_log_minimum
        );
        prop_assert!(
            step.intra_step_log_minimum <= step.exo_btc_log_return + 1.0e-15,
            "m_exo={} > delta_ln_p_exo={}",
            step.intra_step_log_minimum,
            step.exo_btc_log_return
        );
        prop_assert!(
            (0.0..=1.0).contains(&step.intra_step_relative_drawdown),
            "relative drawdown out of bounds: {}",
            step.intra_step_relative_drawdown
        );
    }

    #[test]
    fn prop_consensus_compact_roundtrip_and_retarget_clamping(
        exp_byte in 4_u8..=29_u8,
        mantissa in 1_u32..=0x007f_ffff_u32,
        span_delta in -10_000_000_i64..=10_000_000_i64,
    ) {
        let policies = load_backtest_policies()
            .map_err(|err| TestCaseError::fail(err.to_string()))?;
        let params = policies.consensus;
        let limit = Uint256::from_compact(params.pow_limit_nbits).target;

        let raw_nbits = (u32::from(exp_byte) << 24) | mantissa;
        let decoded = Uint256::from_compact(raw_nbits);
        if !decoded.is_negative && !decoded.is_overflow && !decoded.target.is_zero() {
            let canonical = decoded.target.to_compact(false);
            let redecoded = Uint256::from_compact(canonical);
            prop_assert!(!redecoded.is_negative && !redecoded.is_overflow);
            prop_assert_eq!(redecoded.target, decoded.target);
            prop_assert_eq!(redecoded.target.to_compact(false), canonical);
        }

        // Clamp retarget check using a valid difficulty target comfortably below pow_limit.
        let base_nbits = 0x1703_a0a8_u32;
        let min_span = params.target_timespan_seconds / params.min_timespan_divisor;
        let max_span = params.target_timespan_seconds * params.max_timespan_multiplier;
        let first_t = 1_700_000_000_i64;
        let actual_span = span_delta.max(1);
        let last_t = first_t + actual_span;

        let next_nbits = calculate_next_work_required(base_nbits, first_t, last_t, &params)
            .map_err(|err| TestCaseError::fail(err.to_string()))?;
        let min_nbits =
            calculate_next_work_required(base_nbits, first_t, first_t + min_span, &params)
                .map_err(|err| TestCaseError::fail(err.to_string()))?;
        let max_nbits =
            calculate_next_work_required(base_nbits, first_t, first_t + max_span, &params)
                .map_err(|err| TestCaseError::fail(err.to_string()))?;

        let next_target = Uint256::from_compact(next_nbits).target;
        let min_target = Uint256::from_compact(min_nbits).target;
        let max_target = Uint256::from_compact(max_nbits).target;

        prop_assert!(next_target <= limit);
        prop_assert!(next_target >= min_target && next_target <= max_target);
        if actual_span < min_span {
            prop_assert_eq!(next_nbits, min_nbits);
        } else if actual_span > max_span {
            prop_assert_eq!(next_nbits, max_nbits);
        }
    }

    #[test]
    fn prop_exact_shapley_5_efficiency_symmetry_and_dummy_invariance(
        values in prop::collection::vec(-1_000.0_f64..1_000.0_f64, 32..=32),
        dummy_idx in 0_usize..5_usize,
    ) {
        let mut v = [0.0_f64; 32];
        v.copy_from_slice(&values);
        let (phi, inter) = compute_exact_shapley_5(&v)
            .map_err(|err| TestCaseError::fail(err.to_string()))?;
        let phi_sum: f64 = phi.iter().sum();
        let total = v[31] - v[0];
        let tol = 1.0e-12 * 1.0_f64.max(v[31].abs() + v[0].abs());
        prop_assert!(
            (phi_sum - total).abs() <= tol,
            "efficiency violation: sum={phi_sum} total={total} tol={tol}"
        );
        for a in 0..5 {
            prop_assert_eq!(inter[a][a], 0.0);
            for b in 0..5 {
                prop_assert_eq!(inter[a][b], inter[b][a]);
            }
        }

        // Force player `dummy_idx` to contribute zero marginal gain in every coalition.
        let bit = 1_usize << dummy_idx;
        let mut v_dummy = v;
        for mask in 0..32_usize {
            if (mask & bit) != 0 {
                v_dummy[mask] = v_dummy[mask & !bit];
            }
        }
        let (phi_d, inter_d) = compute_exact_shapley_5(&v_dummy)
            .map_err(|err| TestCaseError::fail(err.to_string()))?;
        prop_assert_eq!(phi_d[dummy_idx], 0.0);
        for other in 0..5 {
            prop_assert_eq!(inter_d[dummy_idx][other], 0.0);
            prop_assert_eq!(inter_d[other][dummy_idx], 0.0);
        }
    }

    #[test]
    fn prop_early_warning_binary_classification_bounds_and_ci_containment(
        pairs in prop::collection::vec((any::<bool>(), any::<bool>()), 0..=64),
    ) {
        let policies = load_backtest_policies()
            .map_err(|err| TestCaseError::fail(err.to_string()))?;
        let summary = compute_binary_classification(
            &pairs,
            policies.ew_alpha,
            policies.ew_abs_tol,
            policies.ew_max_trials,
        )
        .map_err(|err| TestCaseError::fail(err.to_string()))?;

        prop_assert_eq!(summary.sample_count, pairs.len());
        let total = usize::try_from(summary.true_positives)
            .ok()
            .and_then(|x| x.checked_add(usize::try_from(summary.false_positives).ok()?))
            .and_then(|x| x.checked_add(usize::try_from(summary.false_negatives).ok()?))
            .and_then(|x| x.checked_add(usize::try_from(summary.true_negatives).ok()?));
        prop_assert_eq!(total, Some(pairs.len()));

        if let Some(recall) = summary.hit_rate_recall {
            prop_assert!((0.0..=1.0).contains(&recall));
            let (lo, hi) = summary
                .hit_rate_clopper_pearson_ci
                .ok_or_else(|| TestCaseError::fail("missing hit-rate CI"))?;
            prop_assert!(
                0.0 <= lo && lo <= recall && recall <= hi && hi <= 1.0,
                "recall CI ordering violated: lo={lo} recall={recall} hi={hi}"
            );
        } else {
            prop_assert!(summary.hit_rate_clopper_pearson_ci.is_none());
        }

        if let Some(fa) = summary.false_alarm_rate {
            prop_assert!((0.0..=1.0).contains(&fa));
            let (lo, hi) = summary
                .false_alarm_clopper_pearson_ci
                .ok_or_else(|| TestCaseError::fail("missing false-alarm CI"))?;
            prop_assert!(
                0.0 <= lo && lo <= fa && fa <= hi && hi <= 1.0,
                "false-alarm CI ordering violated: lo={lo} fa={fa} hi={hi}"
            );
        } else {
            prop_assert!(summary.false_alarm_clopper_pearson_ci.is_none());
        }

        if let Some(prec) = summary.precision {
            prop_assert!((0.0..=1.0).contains(&prec));
        }

        if let Some(hk) = summary.hanssen_kuipers_skill_score {
            prop_assert!((-1.0..=1.0).contains(&hk), "hk={hk}");
        }
    }
}

#[test]
fn full_factorial_32_short_run_preserves_shapley_efficiency_and_stage0_matching()
-> PropertyLoaderResult<()> {
    let verified = load_baseline_scenario()?;
    let policies = load_backtest_policies()?;
    let policy = AblationExecutionPolicy {
        design_mode: AblationDesignMode::FullFactorial32,
        rayon_threads: 1,
        override_paths: Some(2),
        override_max_steps: Some(2),
        policy_sha256: None,
        continuous_daa_policy: policies.ablation_daa,
        conservation_policy: policies.ablation_tol,
        max_total_step_evaluations: 1_000_000,
        max_workspace_bytes: 64 * 1024 * 1024,
    };
    let report = execute_matched_stream_ablation(&verified, &policy)?;
    report.verify_untampered()?;
    assert_eq!(report.coalitions_executed, 32);
    assert_eq!(report.verified_stage0_matched_steps, 4);

    for analysis in &report.analyses {
        let residual = analysis
            .shapley_efficiency_residual
            .ok_or("missing shapley_efficiency_residual in FullFactorial32")?;
        let tol = 1.0e-12 * 1.0_f64.max(analysis.all_enabled_mean.abs());
        assert!(
            residual <= tol,
            "estimand {:?}: shapley efficiency residual {residual} > {tol}",
            analysis.estimand
        );
    }
    Ok(())
}

#[test]
#[cfg(unix)]
fn deep_plan_prints_skipped_line_when_cargo_mutants_is_missing() -> PropertyLoaderResult<()> {
    use std::os::unix::fs::symlink;
    use std::process::Command;

    struct TempBinDir(PathBuf);
    impl Drop for TempBinDir {
        fn drop(&mut self) {
            let _ = fs::remove_dir_all(&self.0);
        }
    }

    let tmp_bin =
        TempBinDir(std::env::temp_dir().join(format!("powsec-no-mutants-{}", std::process::id())));
    let _ = fs::remove_dir_all(&tmp_bin.0);
    fs::create_dir_all(&tmp_bin.0)?;

    let path_var = std::env::var_os("PATH").ok_or("PATH is unset")?;
    let git_exe = std::env::split_paths(&path_var)
        .map(|dir| dir.join("git"))
        .find(|candidate| candidate.is_file())
        .ok_or("git binary not found on PATH")?;
    symlink(git_exe, tmp_bin.0.join("git"))?;

    let root = repo_root();
    if root.join(".git").exists()
        && Command::new("git")
            .current_dir(&root)
            .args(["rev-parse", "--verify", "refs/tags/v2.0.0"])
            .output()?
            .status
            .success()
    {
        assert!(
            Command::new("git")
                .env("PATH", &tmp_bin.0)
                .current_dir(&root)
                .args(["rev-parse", "--verify", "refs/tags/v2.0.0"])
                .output()?
                .status
                .success()
        );
    }

    let output = Command::new(std::env::current_exe()?)
        .env("PATH", &tmp_bin.0)
        .args([
            "--exact",
            "deep_plan_accepts_an_empty_lib_catalog",
            "--nocapture",
        ])
        .output()?;
    assert!(
        output.status.success(),
        "child test failed: {}",
        String::from_utf8_lossy(&output.stderr)
    );
    let stderr = String::from_utf8(output.stderr)?;
    assert!(
        stderr.contains("SKIPPED deep lane plan: needs the v2.0.0 tag and cargo-mutants"),
        "missing SKIPPED line in stderr: {stderr}"
    );
    Ok(())
}
