// Contract source: concept/CONCEPT.md
//! Property-based (`proptest`) invariant suite for Gate `M2.4`:
//! 1. Elementary dyadic `(0, q, 1)` stratification bijection of stateless cryptographic Owen
//!    scrambling across randomized seeds, replicates, columns, and sample powers $q \in \{4, 5, 6\}$;
//! 2. Bijective Sobol coordinate transform validity ($T(\mathbf{u}) \in \Theta_{\text{valid}}$) across
//!    randomized latent unit hypercube points $\mathbf{u} \in [0, 1]^d$;
//! 3. Exact bit-identical floating-point reductions across `rayon` thread counts (`1` vs `4`) under
//!    randomized seeds and Sobol parameter points;
//! 4. Mixed-null replicate aggregation invariants ($R_{\text{valid}} = 0, 1, \ge 2$) and non-negative
//!    Jansen total-effect bounds ($\hat{S}_{T_j,r} \ge 0$).

use std::path::PathBuf;

use proptest::prelude::*;

use powsec_core::dataset::DatasetVerificationPolicy;
use powsec_core::orchestrator::ConservationTolerancePolicy;
use powsec_core::runner::{MonteCarloExecutionPolicy, execute_monte_carlo};
use powsec_core::scenario::{
    ScenarioError, ScenarioLoaderPolicy, SobolEstimand, VerifiedScenario,
    load_verified_scenario_file,
};
use powsec_core::scenario_schema::ScenarioSchemaContract;
use powsec_core::sobol::{
    evaluate_sobol_with_oracle, generate_scrambled_sobol_ab_matrices, student_t_upper_quantile,
};

fn repo_root() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../..")
}

fn load_baseline_and_schema() -> Result<(VerifiedScenario, ScenarioSchemaContract), ScenarioError> {
    let root = repo_root();
    let policy = ScenarioLoaderPolicy {
        schema_rel_path: String::from("configuration/scenario.schema.json"),
        dataset_policy: DatasetVerificationPolicy {
            max_json_depth: 32,
            signaling_share_abs_tol: 1.0e-6,
        },
    };
    let schema = ScenarioSchemaContract::from_file(&root, &policy.schema_rel_path, 32)?;
    let verified =
        load_verified_scenario_file(&root, "configuration/baseline-bitcoin-2026.json", &policy)?;
    Ok((verified, schema))
}

proptest! {
    #![proptest_config(ProptestConfig::with_cases(24))]

    #[test]
    fn prop_owen_scrambled_sobol_preserves_elementary_dyadic_stratification(
        seed_byte in any::<u8>(),
        replicate in 1_u32..=32_u32,
        dims in 1_usize..=8_usize,
        q in 4_u32..=6_u32,
    ) {
        let samples = 1_u32 << q;
        let master_seed = [seed_byte; 32];
        let (mat_a, mat_b) = generate_scrambled_sobol_ab_matrices(&master_seed, replicate, dims, samples)
            .map_err(|err| TestCaseError::fail(err.to_string()))?;
        prop_assert_eq!(mat_a.len(), samples as usize);
        prop_assert_eq!(mat_b.len(), samples as usize);

        let grid_n = f64::from(samples);
        for col in 0..dims {
            let mut seen_a = vec![false; samples as usize];
            let mut seen_b = vec![false; samples as usize];
            for row in 0..(samples as usize) {
                let ua = mat_a[row][col];
                let ub = mat_b[row][col];
                prop_assert!(ua > 0.0 && ua < 1.0);
                prop_assert!(ub > 0.0 && ub < 1.0);
                let bucket_a = (ua * grid_n) as usize;
                let bucket_b = (ub * grid_n) as usize;
                prop_assert!(bucket_a < samples as usize);
                prop_assert!(bucket_b < samples as usize);
                seen_a[bucket_a] = true;
                seen_b[bucket_b] = true;
            }
            prop_assert!(seen_a.into_iter().all(|hit| hit));
            prop_assert!(seen_b.into_iter().all(|hit| hit));
        }
    }

    #[test]
    fn prop_bijective_sobol_transform_maps_unit_cube_to_valid_scenarios_and_conserves_balances(
        u0 in 0.0_f64..=1.0_f64,
        u1 in 0.0_f64..=1.0_f64,
        u2 in 0.0_f64..=1.0_f64,
        u3 in 0.0_f64..=1.0_f64,
        u4 in 0.0_f64..=1.0_f64,
        u5 in 0.0_f64..=1.0_f64,
    ) {
        let (mut verified, schema) = load_baseline_and_schema()
            .map_err(|err| TestCaseError::fail(err.to_string()))?;
        let coords = [u0, u1, u2, u3, u4, u5];
        let transformed = verified
            .config
            .transform_sobol_point(&coords, &schema)
            .map_err(|err| TestCaseError::fail(err.to_string()))?;
        verified.config = transformed;

        let tol = ConservationTolerancePolicy {
            btc_abs_tol: 1.0e-9,
            btc_rel_tol: 1.0e-12,
            usd_abs_tol: 1.0e-4,
            usd_rel_tol: 1.0e-12,
        };
        let policy_t1 = MonteCarloExecutionPolicy {
            rayon_threads: 1,
            override_paths: Some(4),
            override_max_steps: Some(6),
            conservation_policy: tol,
        };
        let policy_t4 = MonteCarloExecutionPolicy {
            rayon_threads: 4,
            ..policy_t1
        };
        let run1 = execute_monte_carlo(&verified, &policy_t1)
            .map_err(|err| TestCaseError::fail(err.to_string()))?;
        let run4 = execute_monte_carlo(&verified, &policy_t4)
            .map_err(|err| TestCaseError::fail(err.to_string()))?;
        prop_assert_eq!(run1.aggregate, run4.aggregate);
        prop_assert_eq!(run1.path_summaries, run4.path_summaries);
    }

    #[test]
    fn prop_mixed_null_sobol_aggregation_and_jansen_nonnegativity_invariants(
        active_mask in 0_u8..16_u8,
        w1 in 0.1_f64..5.0_f64,
        w2 in 0.1_f64..5.0_f64,
        seed_byte in any::<u8>(),
    ) {
        let master_seed = [seed_byte; 32];
        let meta = vec![
            (String::from("dim-a"), String::from("/exogenous_factors/btc_vol_annual")),
            (String::from("dim-b"), String::from("/exogenous_factors/correlation_btc_ai_equity")),
        ];
        let report = evaluate_sobol_with_oracle(
            &master_seed,
            &meta,
            4,
            16,
            1,
            1,
            4 * 16 * 4,
            SobolEstimand::MaxLogPriceDrawdown,
            1.0e-12,
            0.95,
            2,
            |rep_one_based, u| {
                let bit = (active_mask >> (rep_one_based - 1)) & 1;
                if bit == 0 {
                    Ok(42.0)
                } else {
                    Ok(w1 * u[0] + w2 * u[1] * u[1])
                }
            },
        )
        .map_err(|err| TestCaseError::fail(err.to_string()))?;

        let expected_valid = active_mask.count_ones();
        prop_assert_eq!(report.valid_replicates, expected_valid);
        prop_assert_eq!(report.constant_estimand, expected_valid == 0);

        for dim in &report.dimensions {
            prop_assert_eq!(dim.first_order.valid_replicates, expected_valid);
            prop_assert_eq!(dim.total_effect.valid_replicates, expected_valid);
            prop_assert_eq!(dim.first_order.constant_estimand, expected_valid == 0);
            prop_assert_eq!(dim.total_effect.constant_estimand, expected_valid == 0);

            match expected_valid {
                0 => {
                    prop_assert!(dim.first_order.point.is_none());
                    prop_assert!(dim.first_order.ci95_half_width.is_none());
                    prop_assert!(dim.total_effect.point.is_none());
                    prop_assert!(dim.total_effect.ci95_half_width.is_none());
                }
                1 => {
                    prop_assert!(dim.first_order.point.is_some());
                    prop_assert!(dim.first_order.ci95_half_width.is_none());
                    let tot = dim
                        .total_effect
                        .point
                        .ok_or_else(|| TestCaseError::fail("missing total_effect point"))?;
                    prop_assert!(tot >= 0.0);
                    prop_assert!(dim.total_effect.ci95_half_width.is_none());
                }
                _ => {
                    prop_assert!(dim.first_order.point.is_some());
                    let hw1 = dim
                        .first_order
                        .ci95_half_width
                        .ok_or_else(|| TestCaseError::fail("missing ci95_half_width"))?;
                    prop_assert!(hw1 >= 0.0);
                    let tot = dim
                        .total_effect
                        .point
                        .ok_or_else(|| TestCaseError::fail("missing total_effect point"))?;
                    prop_assert!(tot >= 0.0);
                    let hwt = dim
                        .total_effect
                        .ci95_half_width
                        .ok_or_else(|| TestCaseError::fail("missing total ci95_half_width"))?;
                    prop_assert!(hwt >= 0.0);
                }
            }
        }
    }

    #[test]
    fn prop_student_t_quantile_is_monotone_in_confidence_and_decreasing_in_df(
        c_low in 0.60_f64..0.85_f64,
        c_delta in 0.01_f64..0.13_f64,
        df in 1_u32..120_u32,
    ) {
        let c_high = c_low + c_delta;
        let q_low = student_t_upper_quantile(c_low, df)
            .map_err(|err| TestCaseError::fail(err.to_string()))?;
        let q_high = student_t_upper_quantile(c_high, df)
            .map_err(|err| TestCaseError::fail(err.to_string()))?;
        let q_more_df = student_t_upper_quantile(c_low, df + 1)
            .map_err(|err| TestCaseError::fail(err.to_string()))?;
        prop_assert!(q_high > q_low);
        prop_assert!(q_low > q_more_df);
    }
}
