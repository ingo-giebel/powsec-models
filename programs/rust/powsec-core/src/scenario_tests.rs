use std::fs;
use std::path::{Path, PathBuf};

use crate::dataset::{DatasetMode, DatasetTableKind, DatasetVerificationPolicy};
use crate::scenario::{
    CurtailmentPayoffMode, ScenarioError, ScenarioLoaderPolicy, SobolEstimand, SobolTransformKind,
    load_verified_ex_ante_scenario_file, load_verified_scenario_file, log_poisson_upper_tail,
    parse_and_validate_scenario_bytes, verify_ex_ante_calibration_scenario,
};
use crate::scenario_schema::ScenarioSchemaContract;
use crate::wire_json::{WireJsonNumber, WireJsonValue, parse_wire_json_bytes};

fn repo_root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR"))
        .join("../../..")
        .canonicalize()
        .unwrap()
}

fn test_policy() -> ScenarioLoaderPolicy {
    ScenarioLoaderPolicy {
        schema_rel_path: String::from("configuration/scenario.schema.json"),
        dataset_policy: DatasetVerificationPolicy {
            max_json_depth: 16,
            signaling_share_abs_tol: 1.0e-6,
        },
    }
}

fn load_schema() -> ScenarioSchemaContract {
    let root = repo_root();
    let policy = test_policy();
    ScenarioSchemaContract::from_file(
        &root,
        &policy.schema_rel_path,
        policy.dataset_policy.max_json_depth,
    )
    .unwrap()
}

fn load_baseline_wire() -> WireJsonValue {
    let raw = fs::read(repo_root().join("configuration/baseline-bitcoin-2026.json")).unwrap();
    parse_wire_json_bytes(&raw, 16).unwrap()
}

fn serialize_wire_json(val: &WireJsonValue) -> String {
    match val {
        WireJsonValue::Null => String::from("null"),
        WireJsonValue::Bool(b) => {
            if *b {
                String::from("true")
            } else {
                String::from("false")
            }
        }
        WireJsonValue::Number(num) => match num {
            WireJsonNumber::UnsignedInt(u) => u.to_string(),
            WireJsonNumber::SignedInt(i) => i.to_string(),
            WireJsonNumber::Float { value, .. } => {
                let s = format!("{value:?}");
                s
            }
        },
        WireJsonValue::String(s) => {
            let mut out = String::with_capacity(s.len() + 2);
            out.push('"');
            for ch in s.chars() {
                match ch {
                    '"' => out.push_str("\\\""),
                    '\\' => out.push_str("\\\\"),
                    '\n' => out.push_str("\\n"),
                    '\r' => out.push_str("\\r"),
                    '\t' => out.push_str("\\t"),
                    c => out.push(c),
                }
            }
            out.push('"');
            out
        }
        WireJsonValue::Array(items) => {
            let parts: Vec<String> = items.iter().map(serialize_wire_json).collect();
            format!("[{}]", parts.join(","))
        }
        WireJsonValue::Object(map) => {
            let parts: Vec<String> = map
                .iter()
                .map(|(k, v)| {
                    format!(
                        "{}:{}",
                        serialize_wire_json(&WireJsonValue::String(k.clone())),
                        serialize_wire_json(v)
                    )
                })
                .collect();
            format!("{{{}}}", parts.join(","))
        }
    }
}

fn set_path(root: &mut WireJsonValue, segments: &[&str], new_val: WireJsonValue) {
    let mut cur = root;
    for &seg in &segments[..segments.len() - 1] {
        cur = match cur {
            WireJsonValue::Object(map) => map.get_mut(seg).unwrap(),
            WireJsonValue::Array(arr) => {
                let idx: usize = seg.parse().unwrap();
                &mut arr[idx]
            }
            _ => panic!("expected container at {seg}"),
        };
    }
    let last = segments[segments.len() - 1];
    match cur {
        WireJsonValue::Object(map) => {
            map.insert(String::from(last), new_val);
        }
        WireJsonValue::Array(arr) => {
            let idx: usize = last.parse().unwrap();
            arr[idx] = new_val;
        }
        _ => panic!("expected container for leaf {last}"),
    }
}

fn wire_float(v: f64) -> WireJsonValue {
    WireJsonValue::Number(WireJsonNumber::Float {
        value: v,
        has_fraction_or_exponent: true,
    })
}

fn wire_uint(v: u64) -> WireJsonValue {
    WireJsonValue::Number(WireJsonNumber::UnsignedInt(v))
}

#[test]
fn loads_and_verifies_baseline_and_calm_fixture_end_to_end() {
    let root = repo_root();
    let policy = test_policy();

    let baseline =
        load_verified_scenario_file(&root, "configuration/baseline-bitcoin-2026.json", &policy)
            .unwrap();
    assert_eq!(baseline.config.schema_version, "0.5.0");
    assert_eq!(baseline.config.scenario_id, "baseline-bitcoin-dec-2026");
    assert_eq!(baseline.config.simulation.total_steps, 4_320);
    assert_eq!(baseline.config.simulation.final_step_hours, 1.0);
    assert_eq!(baseline.config.simulation.mc_step_evaluations, 43_200_000);
    assert_eq!(
        baseline.config.simulation.sobol_step_evaluations,
        283_115_520
    );
    assert_eq!(
        baseline.config.simulation.sobol_estimand,
        SobolEstimand::HashrateSurvivalExceedance
    );
    assert_eq!(baseline.config.simulation.master_seed[0], 0x20);
    assert_eq!(baseline.config.simulation.master_seed[31], 0x01);
    assert!(
        (baseline
            .config
            .engine2_miners
            .initial_active_fleet_hashrate_ehs
            - 980.0)
            .abs()
            < 1.0e-12
    );
    assert_eq!(
        baseline
            .config
            .engine4_fee_thermostat
            .effective_block_weight_wu,
        3_996_000
    );
    assert_eq!(
        baseline.config.engine1_daa.protocol_schedule().epoch_blocks,
        2_016
    );
    assert_eq!(baseline.config_sha256.len(), 64);
    assert_eq!(baseline.schema_sha256.len(), 64);
    assert_eq!(
        baseline.dataset_manifest.manifest_sha256,
        baseline.config.simulation.dataset_manifest_sha256
    );

    let calm = load_verified_scenario_file(
        &root,
        "configuration/fixtures/valid-calm-stationary-no-treasury.json",
        &policy,
    )
    .unwrap();
    assert_eq!(calm.config.simulation.total_steps, 84);
    assert_eq!(calm.config.simulation.final_step_hours, 4.0);
    assert_eq!(calm.config.simulation.mc_step_evaluations, 21_504);
    assert_eq!(calm.config.simulation.sobol_step_evaluations, 258_048);
    assert!(
        calm.config
            .engine5_liquidity_cascade
            .corporate_treasuries
            .is_empty()
    );
}

#[test]
fn verifies_scenario_pinned_to_both_frozen_empirical_manifests() {
    let root = repo_root();
    let policy = test_policy();
    let schema = load_schema();

    for manifest_rel in [
        "data/empirical-v1-cutoff-20260217-manifest.json",
        "data/empirical-m3-eval-20261206-r2-manifest.json",
    ] {
        let manifest_bytes = fs::read(root.join(manifest_rel)).unwrap();
        let manifest_sha = crate::sha256::sha256_hex(&manifest_bytes);
        let mut w = load_baseline_wire();
        set_path(
            &mut w,
            &["simulation", "dataset_manifest_path"],
            WireJsonValue::String(String::from(manifest_rel)),
        );
        set_path(
            &mut w,
            &["simulation", "dataset_manifest_sha256"],
            WireJsonValue::String(manifest_sha.clone()),
        );
        let cfg =
            parse_and_validate_scenario_bytes(serialize_wire_json(&w).as_bytes(), &schema, 16)
                .unwrap();
        let verified = crate::dataset::verify_dataset_manifest_file(
            &root,
            &cfg.simulation.dataset_manifest_path,
            &policy.dataset_policy,
        )
        .unwrap();
        assert_eq!(verified.manifest_sha256, manifest_sha);
        assert_eq!(verified.sources.len(), 6);
    }
}

#[test]
fn rejects_all_negative_eng036_scenario_fixtures() {
    let root = repo_root();
    let policy = test_policy();
    let invalid_fixtures = [
        "configuration/fixtures/invalid-negative-miner-band.json",
        "configuration/fixtures/invalid-negative-etf-inflow.json",
        "configuration/fixtures/invalid-all-cohorts-inactive.json",
        "configuration/fixtures/invalid-avoided-tariff-with-credit.json",
        "configuration/fixtures/invalid-epoch-blocks-u32-overflow.json",
        "configuration/fixtures/invalid-eviction-below-block-weight.json",
        "configuration/fixtures/invalid-scenario-id-trailing-newline.json",
        "configuration/fixtures/invalid-seed-trailing-newline.json",
        "configuration/fixtures/invalid-signaling-window-too-large.json",
        "configuration/fixtures/invalid-sobol-non-power-of-two.json",
        "configuration/fixtures/invalid-unknown-cohort-property.json",
        "configuration/fixtures/invalid-wrong-schema-id.json",
    ];
    for rel in invalid_fixtures {
        let res = load_verified_scenario_file(&root, rel, &policy);
        assert!(
            matches!(res, Err(ScenarioError::SchemaViolation { .. })),
            "expected SchemaViolation for {rel}, got {res:?}"
        );
    }
}

#[test]
fn rejects_duplicate_wire_keys_fractional_integers_and_bad_paths() {
    let root = repo_root();
    let schema = load_schema();
    let raw_str =
        fs::read_to_string(root.join("configuration/baseline-bitcoin-2026.json")).unwrap();

    // Fractional float token `2016.0` on exact integer `epoch_blocks` must fail.
    let fractional_int =
        raw_str.replacen("\"epoch_blocks\": 2016,", "\"epoch_blocks\": 2016.0,", 1);
    assert!(matches!(
        parse_and_validate_scenario_bytes(fractional_int.as_bytes(), &schema, 16),
        Err(ScenarioError::SchemaViolation { pointer, .. }) if pointer == "/engine1_daa/epoch_blocks"
    ));

    // Scientific notation `1e4` on exact integer `monte_carlo_paths` must fail.
    let exp_int = raw_str.replacen(
        "\"monte_carlo_paths\": 10000,",
        "\"monte_carlo_paths\": 1e4,",
        1,
    );
    assert!(matches!(
        parse_and_validate_scenario_bytes(exp_int.as_bytes(), &schema, 16),
        Err(ScenarioError::SchemaViolation { pointer, .. }) if pointer == "/simulation/monte_carlo_paths"
    ));

    // Duplicate object key in wire JSON must fail before silent overwrite.
    let dup_key = raw_str.replacen(
        "\"epoch_blocks\": 2016,",
        "\"epoch_blocks\": 2016, \"epoch_blocks\": 2016,",
        1,
    );
    assert!(matches!(
        parse_and_validate_scenario_bytes(dup_key.as_bytes(), &schema, 16),
        Err(ScenarioError::WireJson { .. })
    ));

    // Policy and path traversal checks.
    let mut bad_policy = test_policy();
    bad_policy.dataset_policy.max_json_depth = 0;
    assert_eq!(
        load_verified_scenario_file(
            &root,
            "configuration/baseline-bitcoin-2026.json",
            &bad_policy
        ),
        Err(ScenarioError::InvalidLoaderPolicy)
    );
    assert!(matches!(
        load_verified_scenario_file(&root, "../escape.json", &test_policy()),
        Err(ScenarioError::UnsafeRelativePath { .. })
    ));
    assert_eq!(
        parse_and_validate_scenario_bytes(raw_str.as_bytes(), &schema, 0),
        Err(ScenarioError::InvalidLoaderPolicy)
    );
}

#[test]
fn canonically_normalizes_tolerance_perturbed_routing_and_nominal_shares() {
    let schema = load_schema();
    let mut w = load_baseline_wire();

    // Scale every cohort's `pool_routing_weights` and every pool's `nominal_share` by `1 + 5e-7`
    // (strictly inside the declared `1e-6` tolerance), and also perturb a single entry by `+5e-7`.
    let scale = 1.0 + 5.0e-7;
    if let WireJsonValue::Object(root) = &mut w {
        let eng2 = root.get_mut("engine2_miners").unwrap();
        if let WireJsonValue::Object(e2) = eng2
            && let Some(WireJsonValue::Array(cohorts)) = e2.get_mut("cohorts")
        {
            for cohort in cohorts {
                if let WireJsonValue::Object(c_map) = cohort
                    && let Some(WireJsonValue::Object(weights)) =
                        c_map.get_mut("pool_routing_weights")
                {
                    for val in weights.values_mut() {
                        let old = val.as_f64_finite().unwrap();
                        *val = wire_float(old * scale);
                    }
                }
            }
        }
        let eng3 = root.get_mut("engine3_pool_governance").unwrap();
        if let WireJsonValue::Object(e3) = eng3
            && let Some(WireJsonValue::Array(pools)) = e3.get_mut("pools")
        {
            for pool in pools {
                if let WireJsonValue::Object(p_map) = pool
                    && let Some(ns) = p_map.get_mut("nominal_share")
                {
                    let old = ns.as_f64_finite().unwrap();
                    *ns = wire_float(old * scale);
                }
            }
        }
    }

    let cfg =
        parse_and_validate_scenario_bytes(serialize_wire_json(&w).as_bytes(), &schema, 16).unwrap();

    // Verify canonical loader normalization to unit sum (`1.0` up to IEEE-754 precision).
    let norm_nominal_sum: f64 = cfg
        .engine3_pool_governance
        .pools
        .iter()
        .map(|p| p.nominal_share)
        .sum();
    assert!(
        (norm_nominal_sum - 1.0).abs() <= 1.0e-15,
        "normalized nominal_share sum = {norm_nominal_sum}"
    );
    assert!((cfg.engine3_pool_governance.pools[0].nominal_share - 0.31).abs() <= 1.0e-15);
    for cohort in &cfg.engine2_miners.cohorts {
        let row_sum: f64 = cohort.pool_routing_weights.values().sum();
        assert!(
            (row_sum - 1.0).abs() <= 1.0e-15,
            "normalized row sum for {} = {row_sum}",
            cohort.cohort_id
        );
    }

    // Perturb above `1e-6` (`+2e-6`) -> rejected deterministically.
    let mut bad_row = load_baseline_wire();
    set_path(
        &mut bad_row,
        &[
            "engine2_miners",
            "cohorts",
            "0",
            "pool_routing_weights",
            "foundry-usa",
        ],
        wire_float(0.4 + 2.0e-6),
    );
    assert!(matches!(
        parse_and_validate_scenario_bytes(serialize_wire_json(&bad_row).as_bytes(), &schema, 16),
        Err(ScenarioError::PoolRoutingRowSumOutOfTolerance { .. })
    ));

    let mut bad_nom = load_baseline_wire();
    set_path(
        &mut bad_nom,
        &["engine3_pool_governance", "pools", "0", "nominal_share"],
        wire_float(0.31 + 2.0e-6),
    );
    assert!(matches!(
        parse_and_validate_scenario_bytes(serialize_wire_json(&bad_nom).as_bytes(), &schema, 16),
        Err(ScenarioError::NominalShareSumOutOfTolerance { .. })
    ));

    // Swap two pool nominal shares (sum stays 1.0, but step-0 routed parity fails).
    let mut bad_parity = load_baseline_wire();
    set_path(
        &mut bad_parity,
        &["engine3_pool_governance", "pools", "0", "nominal_share"],
        wire_float(0.24),
    );
    set_path(
        &mut bad_parity,
        &["engine3_pool_governance", "pools", "1", "nominal_share"],
        wire_float(0.31),
    );
    assert!(matches!(
        parse_and_validate_scenario_bytes(serialize_wire_json(&bad_parity).as_bytes(), &schema, 16),
        Err(ScenarioError::StepZeroRoutedShareMismatch { .. })
    ));
}

#[test]
fn enforces_step_grid_budgets_and_log_space_poisson_tail() {
    let schema = load_schema();

    // Non-integer horizon step coverage (`24.0 h / 10.0 h` -> `3` steps, final residual `4.0 h`).
    let mut non_int = load_baseline_wire();
    set_path(
        &mut non_int,
        &["simulation", "horizon_days"],
        wire_float(1.0),
    );
    set_path(
        &mut non_int,
        &["simulation", "time_step_hours"],
        wire_float(10.0),
    );
    let cfg =
        parse_and_validate_scenario_bytes(serialize_wire_json(&non_int).as_bytes(), &schema, 16)
            .unwrap();
    assert_eq!(cfg.simulation.total_steps, 3);
    assert!((cfg.simulation.final_step_hours - 4.0).abs() <= 1.0e-12);

    // MC budget exceeded.
    let mut bad_mc = load_baseline_wire();
    set_path(
        &mut bad_mc,
        &["simulation", "max_mc_step_evaluations"],
        wire_uint(43_199_999),
    );
    assert!(matches!(
        parse_and_validate_scenario_bytes(serialize_wire_json(&bad_mc).as_bytes(), &schema, 16),
        Err(ScenarioError::McStepBudgetExceeded {
            evaluated: 43_200_000,
            max_allowed: 43_199_999
        })
    ));

    // Sobol budget exceeded.
    let mut bad_sobol = load_baseline_wire();
    set_path(
        &mut bad_sobol,
        &["simulation", "max_sobol_step_evaluations"],
        wire_uint(283_115_519),
    );
    assert!(matches!(
        parse_and_validate_scenario_bytes(serialize_wire_json(&bad_sobol).as_bytes(), &schema, 16),
        Err(ScenarioError::SobolStepBudgetExceeded {
            evaluated: 283_115_520,
            max_allowed: 283_115_519
        })
    ));

    // Log-space Poisson tail edge cases and truncation overflow.
    assert_eq!(log_poisson_upper_tail(0.0, 16), Ok(f64::NEG_INFINITY));
    assert!(log_poisson_upper_tail(-1.0, 16).is_err());
    // When mean >= n_max + 1, tail probability exceeds 0.5 (ln P > -ln 2).
    let high_tail = log_poisson_upper_tail(20.0, 16).unwrap();
    assert!(high_tail > -0.7);

    // Within schema bounds: `jump_intensity_per_year = 100.0`, `time_step_hours = 24.0`
    // (`Lambda = 2400 / 8760 = 0.27397`), `max_posterior_jump_count = 16`,
    // `posterior_jump_tail_mass_tol = 1e-30` -> log tail ~ -50.2, whereas with `tol = 1e-60` it fails!
    let mut tight_tail = load_baseline_wire();
    set_path(
        &mut tight_tail,
        &["simulation", "horizon_days"],
        wire_float(10.0),
    );
    set_path(
        &mut tight_tail,
        &["simulation", "time_step_hours"],
        wire_float(24.0),
    );
    set_path(
        &mut tight_tail,
        &["exogenous_factors", "jump_intensity_per_year"],
        wire_float(100.0),
    );
    set_path(
        &mut tight_tail,
        &["exogenous_factors", "max_posterior_jump_count"],
        wire_uint(16),
    );
    set_path(
        &mut tight_tail,
        &["exogenous_factors", "posterior_jump_tail_mass_tol"],
        wire_float(1.0e-60),
    );
    assert!(matches!(
        parse_and_validate_scenario_bytes(serialize_wire_json(&tight_tail).as_bytes(), &schema, 16),
        Err(ScenarioError::PoissonTailTruncationExceeded { .. })
    ));
}

#[test]
fn enforces_all_engine1_through_engine5_cross_field_invariants() {
    let schema = load_schema();

    // Engine 1: initial_difficulty < minimum_difficulty_floor.
    let mut d_floor = load_baseline_wire();
    set_path(
        &mut d_floor,
        &["engine1_daa", "minimum_difficulty_floor"],
        wire_float(1.0e15),
    );
    assert!(matches!(
        parse_and_validate_scenario_bytes(serialize_wire_json(&d_floor).as_bytes(), &schema, 16),
        Err(ScenarioError::InitialDifficultyBelowFloor { .. })
    ));

    // Engine 1: initial_intra_epoch_blocks >= epoch_blocks.
    let mut intra = load_baseline_wire();
    set_path(
        &mut intra,
        &["engine1_daa", "initial_intra_epoch_blocks"],
        wire_uint(2_016),
    );
    set_path(
        &mut intra,
        &["engine1_daa", "initial_epoch_elapsed_seconds"],
        wire_float(600.0),
    );
    assert!(matches!(
        parse_and_validate_scenario_bytes(serialize_wire_json(&intra).as_bytes(), &schema, 16),
        Err(ScenarioError::IntraEpochBlocksOutOfBounds { .. })
    ));

    // Engine 1: equilibrium hashrate mismatch.
    let mut bad_eq = load_baseline_wire();
    set_path(
        &mut bad_eq,
        &["engine1_daa", "initial_equilibrium_hashrate_ehs"],
        wire_float(990.0),
    );
    assert!(matches!(
        parse_and_validate_scenario_bytes(serialize_wire_json(&bad_eq).as_bytes(), &schema, 16),
        Err(ScenarioError::EquilibriumHashrateMismatch { .. })
    ));

    // Engine 2: duplicate cohort_id, revolver debt > max facility, routing key mismatch.
    let mut dup_cohort = load_baseline_wire();
    set_path(
        &mut dup_cohort,
        &["engine2_miners", "cohorts", "1", "cohort_id"],
        WireJsonValue::String(String::from("tier1-hydro-ppa-pureplay")),
    );
    assert!(matches!(
        parse_and_validate_scenario_bytes(serialize_wire_json(&dup_cohort).as_bytes(), &schema, 16),
        Err(ScenarioError::DuplicateIdentifier {
            collection: "engine2_miners.cohorts",
            ..
        })
    ));

    let mut bad_rev = load_baseline_wire();
    set_path(
        &mut bad_rev,
        &[
            "engine2_miners",
            "cohorts",
            "0",
            "initial_revolver_debt_usd",
        ],
        wire_float(90_000_000.0),
    );
    assert!(matches!(
        parse_and_validate_scenario_bytes(serialize_wire_json(&bad_rev).as_bytes(), &schema, 16),
        Err(ScenarioError::RevolverDebtExceedsFacility { .. })
    ));

    let mut bad_routing_key = load_baseline_wire();
    if let WireJsonValue::Object(root) = &mut bad_routing_key
        && let Some(WireJsonValue::Object(e2)) = root.get_mut("engine2_miners")
        && let Some(WireJsonValue::Array(cohorts)) = e2.get_mut("cohorts")
        && let WireJsonValue::Object(c0) = &mut cohorts[0]
        && let Some(WireJsonValue::Object(weights)) = c0.get_mut("pool_routing_weights")
    {
        weights.remove("ocean-filtering-niche");
        weights.insert(String::from("unknown-pool"), wire_float(0.03));
    }
    assert!(matches!(
        parse_and_validate_scenario_bytes(
            serialize_wire_json(&bad_routing_key).as_bytes(),
            &schema,
            16
        ),
        Err(ScenarioError::PoolRoutingKeyMismatch { .. })
    ));

    // Engine 3: duplicate pool_id and initial_signaled_blocks_in_window > signaling_window_blocks.
    let mut dup_pool = load_baseline_wire();
    set_path(
        &mut dup_pool,
        &["engine3_pool_governance", "pools", "1", "pool_id"],
        WireJsonValue::String(String::from("foundry-usa")),
    );
    assert!(matches!(
        parse_and_validate_scenario_bytes(serialize_wire_json(&dup_pool).as_bytes(), &schema, 16),
        Err(ScenarioError::DuplicateIdentifier {
            collection: "engine3_pool_governance.pools",
            ..
        })
    ));

    let mut bad_sig = load_baseline_wire();
    set_path(
        &mut bad_sig,
        &[
            "engine3_pool_governance",
            "soft_fork_signaling",
            "initial_signaled_blocks_in_window",
        ],
        wire_uint(2_017),
    );
    assert!(matches!(
        parse_and_validate_scenario_bytes(serialize_wire_json(&bad_sig).as_bytes(), &schema, 16),
        Err(ScenarioError::InitialSignaledBlocksExceedWindow { .. })
    ));

    // Engine 4: general eviction < block_weight (below 4,000,000 schema allOf threshold),
    // tx weight > W_eff, clearing fee < min relay, inscription fee > total fee, elasticity order.
    let mut bad_evict = load_baseline_wire();
    set_path(
        &mut bad_evict,
        &["engine4_fee_thermostat", "block_weight_limit_wu"],
        wire_uint(100_000),
    );
    set_path(
        &mut bad_evict,
        &["engine4_fee_thermostat", "mempool_eviction_limit_wu"],
        wire_uint(50_000),
    );
    assert!(matches!(
        parse_and_validate_scenario_bytes(serialize_wire_json(&bad_evict).as_bytes(), &schema, 16),
        Err(ScenarioError::EvictionLimitBelowBlockWeight { .. })
    ));

    let mut bad_tx_wu = load_baseline_wire();
    set_path(
        &mut bad_tx_wu,
        &["engine4_fee_thermostat", "block_weight_limit_wu"],
        wire_uint(8_000),
    );
    set_path(
        &mut bad_tx_wu,
        &["engine4_fee_thermostat", "reserved_header_coinbase_wu"],
        wire_uint(4_000),
    );
    set_path(
        &mut bad_tx_wu,
        &["engine4_fee_thermostat", "inscription_tx_weight_wu"],
        wire_uint(5_000),
    );
    assert!(matches!(
        parse_and_validate_scenario_bytes(serialize_wire_json(&bad_tx_wu).as_bytes(), &schema, 16),
        Err(ScenarioError::TransactionWeightExceedsEffectiveBlock {
            field: "inscription_tx_weight_wu",
            ..
        })
    ));

    let mut bad_clear = load_baseline_wire();
    set_path(
        &mut bad_clear,
        &["engine4_fee_thermostat", "min_relay_fee_sat_per_vb"],
        wire_float(10.0),
    );
    assert!(matches!(
        parse_and_validate_scenario_bytes(serialize_wire_json(&bad_clear).as_bytes(), &schema, 16),
        Err(ScenarioError::ClearingFeeBelowMinRelay { .. })
    ));

    let mut bad_ins_fee = load_baseline_wire();
    set_path(
        &mut bad_ins_fee,
        &[
            "engine4_fee_thermostat",
            "initial_expected_inscription_fee_btc_per_block",
        ],
        wire_float(0.10),
    );
    assert!(matches!(
        parse_and_validate_scenario_bytes(
            serialize_wire_json(&bad_ins_fee).as_bytes(),
            &schema,
            16
        ),
        Err(ScenarioError::InscriptionFeeExceedsTotalFee { .. })
    ));

    let mut bad_elast = load_baseline_wire();
    set_path(
        &mut bad_elast,
        &["engine4_fee_thermostat", "inscription_fee_elasticity"],
        wire_float(0.35),
    );
    assert!(matches!(
        parse_and_validate_scenario_bytes(serialize_wire_json(&bad_elast).as_bytes(), &schema, 16),
        Err(ScenarioError::InvalidFeeElasticityOrdering { .. })
    ));

    // Engine 5: log-price clamps, OTC inventory, duplicate corporate treasury entity_id.
    let mut bad_price = load_baseline_wire();
    set_path(
        &mut bad_price,
        &["engine5_liquidity_cascade", "initial_btc_price_usd"],
        wire_float(50.0),
    );
    assert!(matches!(
        parse_and_validate_scenario_bytes(serialize_wire_json(&bad_price).as_bytes(), &schema, 16),
        Err(ScenarioError::InitialLogPriceOutsideClamps { .. })
    ));

    let mut bad_otc = load_baseline_wire();
    set_path(
        &mut bad_otc,
        &[
            "engine5_liquidity_cascade",
            "otc_initial_inventory_used_btc",
        ],
        wire_float(50_000.0),
    );
    assert!(matches!(
        parse_and_validate_scenario_bytes(serialize_wire_json(&bad_otc).as_bytes(), &schema, 16),
        Err(ScenarioError::OtcInitialInventoryExceedsMax { .. })
    ));

    let mut dup_corp = load_baseline_wire();
    if let WireJsonValue::Object(root) = &mut dup_corp
        && let Some(WireJsonValue::Object(e5)) = root.get_mut("engine5_liquidity_cascade")
        && let Some(WireJsonValue::Array(corps)) = e5.get_mut("corporate_treasuries")
    {
        let cloned = corps[0].clone();
        corps.push(cloned);
    }
    assert!(matches!(
        parse_and_validate_scenario_bytes(serialize_wire_json(&dup_corp).as_bytes(), &schema, 16),
        Err(ScenarioError::DuplicateIdentifier {
            collection: "engine5_liquidity_cascade.corporate_treasuries",
            ..
        })
    ));
}

#[test]
fn enforces_sobol_rfc6901_resolution_bijectivity_and_image_validity() {
    let root = repo_root();
    let schema = load_schema();

    // Valid transform evaluation and endpoint fidelity on baseline.
    let baseline_bytes = fs::read(root.join("configuration/baseline-bitcoin-2026.json")).unwrap();
    let cfg = parse_and_validate_scenario_bytes(&baseline_bytes, &schema, 16).unwrap();
    let low_cfg = cfg.transform_sobol_point(&[0.0; 6], &schema).unwrap();
    let high_cfg = cfg.transform_sobol_point(&[1.0; 6], &schema).unwrap();
    assert_eq!(low_cfg.exogenous_factors.btc_vol_annual, 0.3);
    assert_eq!(high_cfg.exogenous_factors.btc_vol_annual, 1.2);
    assert!((high_cfg.engine4_fee_thermostat.inscription_fee_elasticity - 2.8).abs() <= 1.0e-12);
    assert!(matches!(
        cfg.evaluate_sobol_coordinates(&[0.5; 3]),
        Err(ScenarioError::InvalidSobolUnitCoordinates { .. })
    ));
    assert!(matches!(
        cfg.evaluate_sobol_coordinates(&[1.2, 0.5, 0.5, 0.5, 0.5, 0.5]),
        Err(ScenarioError::InvalidSobolUnitCoordinates { .. })
    ));

    // `j == 0` with `positive_increment_above_previous` must fail.
    let mut bad_j0 = load_baseline_wire();
    set_path(
        &mut bad_j0,
        &["simulation", "sobol_dimensions", "0", "transform_kind"],
        WireJsonValue::String(String::from("positive_increment_above_previous")),
    );
    assert!(matches!(
        parse_and_validate_scenario_bytes(serialize_wire_json(&bad_j0).as_bytes(), &schema, 16),
        Err(ScenarioError::PositiveIncrementAtFirstSobolDimension { .. })
    ));

    // `lower_bound >= upper_bound` must fail.
    let mut bad_bounds = load_baseline_wire();
    set_path(
        &mut bad_bounds,
        &["simulation", "sobol_dimensions", "0", "lower_bound"],
        wire_float(1.5),
    );
    assert!(matches!(
        parse_and_validate_scenario_bytes(serialize_wire_json(&bad_bounds).as_bytes(), &schema, 16),
        Err(ScenarioError::InvalidSobolInterval { .. })
    ));

    // Duplicate `target_pointer` must fail.
    let mut dup_ptr = load_baseline_wire();
    set_path(
        &mut dup_ptr,
        &["simulation", "sobol_dimensions", "1", "target_pointer"],
        WireJsonValue::String(String::from("/exogenous_factors/btc_vol_annual")),
    );
    set_path(
        &mut dup_ptr,
        &["simulation", "sobol_dimensions", "1", "lower_bound"],
        wire_float(0.2),
    );
    assert!(matches!(
        parse_and_validate_scenario_bytes(serialize_wire_json(&dup_ptr).as_bytes(), &schema, 16),
        Err(ScenarioError::DuplicateSobolTargetPointer { .. })
    ));

    // Targeting an `integer` field (`/engine1_daa/epoch_blocks`) must fail RFC 6901 float-leaf check.
    let mut int_ptr = load_baseline_wire();
    set_path(
        &mut int_ptr,
        &["simulation", "sobol_dimensions", "1", "target_pointer"],
        WireJsonValue::String(String::from("/engine1_daa/epoch_blocks")),
    );
    set_path(
        &mut int_ptr,
        &["simulation", "sobol_dimensions", "1", "lower_bound"],
        wire_float(100.0),
    );
    set_path(
        &mut int_ptr,
        &["simulation", "sobol_dimensions", "1", "upper_bound"],
        wire_float(200.0),
    );
    assert!(matches!(
        parse_and_validate_scenario_bytes(serialize_wire_json(&int_ptr).as_bytes(), &schema, 16),
        Err(ScenarioError::InvalidSobolTargetPointer { .. })
    ));

    // Out-of-bounds array index (`/corporate_treasuries/5/...`) must fail RFC 6901 resolution.
    let mut oob_ptr = load_baseline_wire();
    set_path(
        &mut oob_ptr,
        &["simulation", "sobol_dimensions", "5", "target_pointer"],
        WireJsonValue::String(String::from(
            "/engine5_liquidity_cascade/corporate_treasuries/5/forced_sale_rate_per_day",
        )),
    );
    assert!(matches!(
        parse_and_validate_scenario_bytes(serialize_wire_json(&oob_ptr).as_bytes(), &schema, 16),
        Err(ScenarioError::InvalidSobolTargetPointer { .. })
    ));

    // Leading-zero non-canonical RFC 6901 array index (`/corporate_treasuries/00/...`) must fail.
    let mut leading_zero_ptr = load_baseline_wire();
    set_path(
        &mut leading_zero_ptr,
        &["simulation", "sobol_dimensions", "5", "target_pointer"],
        WireJsonValue::String(String::from(
            "/engine5_liquidity_cascade/corporate_treasuries/00/forced_sale_rate_per_day",
        )),
    );
    assert!(matches!(
        parse_and_validate_scenario_bytes(
            serialize_wire_json(&leading_zero_ptr).as_bytes(),
            &schema,
            16
        ),
        Err(ScenarioError::InvalidSobolTargetPointer { .. })
    ));

    // Sobol image violation: `positive_increment_above_previous` pushing `inscription_fee_elasticity`
    // to `0.8 + 19.5 = 20.3 > 20.0` (schema `maximum`) at `u = (1, 1)` must fail image validity!
    let mut bad_image_max = load_baseline_wire();
    set_path(
        &mut bad_image_max,
        &["simulation", "sobol_dimensions", "3", "upper_bound"],
        wire_float(19.5),
    );
    assert!(matches!(
        parse_and_validate_scenario_bytes(
            serialize_wire_json(&bad_image_max).as_bytes(),
            &schema,
            16
        ),
        Err(ScenarioError::InvalidSobolTransformedImage { .. })
    ));

    // Opposing pairwise Sobol image violation: uncoupled `uniform_interval` on `inscription_fee_elasticity`
    // `[0.6, 2.0]` overlaps `monetary_fee_elasticity` `[0.1, 0.8]` at `(u_2 = 1.0, u_3 = 0.0)` (`0.8 >= 0.6`).
    let mut bad_image_pair = load_baseline_wire();
    set_path(
        &mut bad_image_pair,
        &["simulation", "sobol_dimensions", "3", "transform_kind"],
        WireJsonValue::String(String::from("uniform_interval")),
    );
    set_path(
        &mut bad_image_pair,
        &["simulation", "sobol_dimensions", "3", "lower_bound"],
        wire_float(0.6),
    );
    set_path(
        &mut bad_image_pair,
        &["simulation", "sobol_dimensions", "3", "upper_bound"],
        wire_float(2.0),
    );
    assert!(matches!(
        parse_and_validate_scenario_bytes(
            serialize_wire_json(&bad_image_pair).as_bytes(),
            &schema,
            16
        ),
        Err(ScenarioError::InvalidSobolTransformedImage { .. })
    ));
}

#[test]
fn certifies_sobol_positive_increment_binary64_strict_ordering() -> Result<(), ScenarioError> {
    let baseline = load_baseline_wire();
    let load_chain = |schema: &ScenarioSchemaContract, chain: &[(&str, f64, f64)]| {
        let dims = chain
            .iter()
            .enumerate()
            .map(|(index, &(pointer, lower, upper))| {
                let kind = if index == 0 {
                    "uniform_interval"
                } else {
                    "positive_increment_above_previous"
                };
                WireJsonValue::Object(std::collections::BTreeMap::from([
                    (
                        "dimension_id".into(),
                        WireJsonValue::String(format!("d{index}")),
                    ),
                    (
                        "target_pointer".into(),
                        WireJsonValue::String(pointer.into()),
                    ),
                    ("transform_kind".into(), WireJsonValue::String(kind.into())),
                    ("lower_bound".into(), wire_float(lower)),
                    ("upper_bound".into(), wire_float(upper)),
                ]))
            })
            .collect();
        let mut wire = baseline.clone();
        set_path(
            &mut wire,
            &["simulation", "sobol_dimensions"],
            WireJsonValue::Array(dims),
        );
        parse_and_validate_scenario_bytes(serialize_wire_json(&wire).as_bytes(), schema, 16)
    };
    let schema = load_schema();
    let monetary = "/engine4_fee_thermostat/monetary_fee_elasticity";
    let inscription = "/engine4_fee_thermostat/inscription_fee_elasticity";
    let btc = "/exogenous_factors/btc_drift_annual";
    let ai = "/exogenous_factors/ai_equity_drift_annual";
    let ulp = f64::EPSILON;
    let half = ulp * 0.5;

    // Both endpoints advance at a half-ULP tie, but an even interior predecessor stalls.
    let odd = 1.25_f64.next_up();
    let elasticities = |a, b| load_chain(&schema, &[(monetary, 0.5, odd), (inscription, a, b)]);
    assert_eq!(
        elasticities(half, half.next_up()),
        Err(ScenarioError::NonRepresentableSobolPositiveIncrement {
            dimension_id: "d1".into(),
            predecessor_min: 0.5,
            predecessor_max: odd,
            lower_bound: half,
            upper_bound: half.next_up(),
            half_max_upward_ulp: half,
        })
    );
    assert!(matches!(
        elasticities(half * 0.5, half),
        Err(ScenarioError::NonRepresentableSobolPositiveIncrement { .. })
    ));
    let mut config = elasticities(ulp, ulp.next_up())?;
    let even = f64::from_bits(0x3ff0_04e1_0daa_0000);
    let u_interior = (even - 0.5) / (odd - 0.5);
    assert_eq!(even + half, even);
    assert_eq!(
        config.evaluate_sobol_coordinates(&[u_interior, 0.0])?[0],
        even
    );
    for point in [[0.0, 0.0], [1.0, 0.0], [0.5, 0.5], [u_interior, 0.0]] {
        let fees = config
            .transform_sobol_point(&point, &schema)?
            .engine4_fee_thermostat;
        assert!(fees.inscription_fee_elasticity > fees.monetary_fee_elasticity);
    }

    // On a negative interval the lower endpoint has the wider upward spacing.
    let drifts = |a| load_chain(&schema, &[(btc, -2.0, -0.5), (ai, a, ulp)]);
    assert!(matches!(
        drifts(half),
        Err(ScenarioError::NonRepresentableSobolPositiveIncrement { half_max_upward_ulp, .. })
            if half_max_upward_ulp == half
    ));
    drifts(half.next_up())?;

    // Crossing 1.0 doubles the spacing at the propagated maximum; crossing -1.0
    // halves it at the propagated minimum. Test the third link against both changes.
    let arrivals = |a, b| {
        load_chain(
            &schema,
            &[
                (monetary, 0.5, 0.75),
                (
                    "/engine4_fee_thermostat/base_monetary_arrival_tx_per_sec",
                    0.2,
                    0.3,
                ),
                (
                    "/engine4_fee_thermostat/base_inscription_arrival_tx_per_sec",
                    a,
                    b,
                ),
            ],
        )
    };
    assert_eq!(
        arrivals(half, ulp),
        Err(ScenarioError::NonRepresentableSobolPositiveIncrement {
            dimension_id: "d2".into(),
            predecessor_min: 0.7,
            predecessor_max: 1.05,
            lower_bound: half,
            upper_bound: ulp,
            half_max_upward_ulp: half,
        })
    );
    arrivals(ulp, 2.0 * ulp)?;
    load_chain(
        &schema,
        &[
            (btc, -1.5, -1.25),
            (ai, 0.75, 0.8),
            ("/exogenous_factors/jump_mean_log_btc", half, ulp),
        ],
    )?;

    // Remove the drift caps to isolate overflow of the upper sum, not its product.
    let permissive = ScenarioSchemaContract::from_json_bytes(
        br#"{
            "$id": "urn:powsec-models:schema:scenario:2",
            "type": "object", "additionalProperties": true,
            "properties": {"exogenous_factors": {"type": "object", "properties": {
                "btc_drift_annual": {"type": "number"},
                "ai_equity_drift_annual": {"type": "number"}
            }}}
        }"#,
        16,
    )?;
    assert!(matches!(
        load_chain(&permissive, &[(btc, 1.0, 1e308), (ai, 1e292, 1e308)]),
        Err(ScenarioError::NonRepresentableSobolPositiveIncrement { .. })
    ));
    load_chain(&permissive, &[(btc, 1.0, 2.0), (ai, 1.0, 1e308)])?;

    // In-memory edits can bypass load-time certification. Guard each evaluated sum too.
    let dims = &mut config.simulation.sobol_dimensions;
    dims[0].lower_bound = 1.0;
    dims[1].lower_bound = half;
    dims[1].upper_bound = ulp;
    assert_eq!(
        config.evaluate_sobol_coordinates(&[0.0, 0.0]),
        Err(ScenarioError::NonRepresentableSobolPositiveIncrement {
            dimension_id: "d1".into(),
            predecessor_min: 1.0,
            predecessor_max: 1.0,
            lower_bound: half,
            upper_bound: ulp,
            half_max_upward_ulp: half,
        })
    );
    let dims = &mut config.simulation.sobol_dimensions;
    dims[1].lower_bound = -0.25;
    dims[1].upper_bound = -0.1;
    assert!(matches!(
        config.evaluate_sobol_coordinates(&[0.0, 0.0]),
        Err(ScenarioError::NonRepresentableSobolPositiveIncrement { .. })
    ));
    let dims = &mut config.simulation.sobol_dimensions;
    dims[0].upper_bound = 1e308;
    dims[1].lower_bound = 1e308;
    dims[1].upper_bound = 1.5e308;
    assert!(matches!(
        config.evaluate_sobol_coordinates(&[1.0, 1.0]),
        Err(ScenarioError::NonRepresentableSobolPositiveIncrement { .. })
    ));
    Ok(())
}

#[test]
fn detects_dataset_manifest_sha256_mismatch_and_formats_errors() {
    let root = repo_root();
    let policy = test_policy();
    let tmp = std::env::temp_dir().join(format!("powsec-m21-test-{}", std::process::id()));
    let _ = fs::remove_dir_all(&tmp);
    fs::create_dir_all(tmp.join("configuration")).unwrap();
    fs::create_dir_all(tmp.join("data")).unwrap();

    fs::copy(
        root.join("configuration/scenario.schema.json"),
        tmp.join("configuration/scenario.schema.json"),
    )
    .unwrap();
    fs::copy(
        root.join("data/synthetic-baseline-manifest.json"),
        tmp.join("data/synthetic-baseline-manifest.json"),
    )
    .unwrap();

    let mut wrong_pin = load_baseline_wire();
    set_path(
        &mut wrong_pin,
        &["simulation", "dataset_manifest_sha256"],
        WireJsonValue::String("0".repeat(64)),
    );
    fs::write(
        tmp.join("configuration/bad-pin.json"),
        serialize_wire_json(&wrong_pin),
    )
    .unwrap();

    let err = load_verified_scenario_file(&tmp, "configuration/bad-pin.json", &policy).unwrap_err();
    assert!(matches!(
        err,
        ScenarioError::DatasetManifestSha256Mismatch { .. }
    ));

    fs::remove_file(tmp.join("data/synthetic-baseline-manifest.json")).unwrap();
    let ds_err =
        load_verified_scenario_file(&tmp, "configuration/bad-pin.json", &policy).unwrap_err();
    assert!(matches!(ds_err, ScenarioError::DatasetVerification(_)));
    assert!(!ds_err.to_string().is_empty());
    let _ = fs::remove_dir_all(&tmp);

    // Exercise Display formatting across representative typed error variants.
    let samples = [
        ScenarioError::InvalidLoaderPolicy,
        ScenarioError::UnsafeRelativePath {
            path: String::from("../x.json"),
        },
        ScenarioError::IoError {
            path: String::from("a.json"),
            detail: String::from("missing"),
        },
        ScenarioError::InvalidSchemaDocument {
            detail: String::from("bad id"),
        },
        ScenarioError::StepGridOverflow {
            horizon_days: 10.0,
            time_step_hours: 0.0,
        },
        ScenarioError::StepGridUnderflow {
            horizon_days: 1.0e-320,
            time_step_hours: 24.0,
        },
        ScenarioError::McStepBudgetExceeded {
            evaluated: 100,
            max_allowed: 50,
        },
        ScenarioError::SobolStepBudgetExceeded {
            evaluated: 200,
            max_allowed: 100,
        },
        ScenarioError::DuplicateIdentifier {
            collection: "pools",
            id: String::from("p1"),
        },
        ScenarioError::InvalidCorrelation { correlation: 1.2 },
        ScenarioError::ExogenousCompensatorOverflow,
        ScenarioError::PoissonTailTruncationExceeded {
            log_tail_mass: -10.0,
            log_max_allowed: -20.0,
            max_posterior_jump_count: 16,
        },
        ScenarioError::InitialDifficultyBelowFloor {
            initial_difficulty: 1.0,
            minimum_difficulty_floor: 2.0,
        },
        ScenarioError::IntraEpochBlocksOutOfBounds {
            initial_intra_epoch_blocks: 2016,
            epoch_blocks: 2016,
        },
        ScenarioError::EpochBoundaryElapsedMismatch {
            initial_intra_epoch_blocks: 0,
            initial_epoch_elapsed_seconds: 10.0,
        },
        ScenarioError::EquilibriumHashrateMismatch {
            declared_ehs: 100.0,
            derived_ehs: 90.0,
            rel_diff: 0.11,
            max_rel_tol: 0.0001,
        },
        ScenarioError::CurtailmentPayoffCreditMismatch {
            cohort_id: String::from("c1"),
            mode: CurtailmentPayoffMode::AvoidedTariffOnly,
            credit_usd_per_mwh: 5.0,
        },
        ScenarioError::RevolverDebtExceedsFacility {
            cohort_id: String::from("c1"),
            initial_usd: 10.0,
            max_usd: 5.0,
        },
        ScenarioError::PoolRoutingKeyMismatch {
            cohort_id: String::from("c1"),
            detail: String::from("missing"),
        },
        ScenarioError::PoolRoutingRowSumOutOfTolerance {
            cohort_id: String::from("c1"),
            raw_sum: 1.1,
            tolerance: 1.0e-6,
        },
        ScenarioError::NonPositiveInitialFleetHashrate {
            total_active_ehs: 0.0,
        },
        ScenarioError::NominalShareSumOutOfTolerance {
            raw_sum: 1.1,
            tolerance: 1.0e-6,
        },
        ScenarioError::StepZeroRoutedShareMismatch {
            pool_id: String::from("p1"),
            routed_share: 0.4,
            nominal_share: 0.3,
            max_abs_tol: 1.0e-6,
        },
        ScenarioError::InitialSignaledBlocksExceedWindow {
            initial_signaled: 10,
            window_blocks: 5,
        },
        ScenarioError::NonPositiveEffectiveBlockWeight {
            block_weight_limit_wu: 4000,
            reserved_header_coinbase_wu: 4000,
        },
        ScenarioError::EvictionLimitBelowBlockWeight {
            mempool_eviction_limit_wu: 8000,
            block_weight_limit_wu: 10000,
        },
        ScenarioError::TransactionWeightExceedsEffectiveBlock {
            field: "monetary_tx_weight_wu",
            tx_weight_wu: 5000,
            effective_block_weight_wu: 4000,
        },
        ScenarioError::ClearingFeeBelowMinRelay {
            initial_clearing_fee_sat_per_vb: 0.5,
            min_relay_fee_sat_per_vb: 1.0,
        },
        ScenarioError::InscriptionFeeExceedsTotalFee {
            initial_inscription_fee_btc: 0.2,
            initial_total_fee_btc: 0.1,
        },
        ScenarioError::InvalidFeeElasticityOrdering {
            monetary_fee_elasticity: 1.0,
            inscription_fee_elasticity: 0.5,
        },
        ScenarioError::InitialLogPriceOutsideClamps {
            ln_initial_price: 3.0,
            min_log_price_clamp: 4.0,
            max_log_price_clamp: 16.0,
        },
        ScenarioError::OtcInitialInventoryExceedsMax {
            initial_used_btc: 10.0,
            max_inventory_btc: 5.0,
        },
        ScenarioError::InvalidSobolInterval {
            dimension_id: String::from("d1"),
            transform_kind: SobolTransformKind::UniformInterval,
            lower_bound: 2.0,
            upper_bound: 1.0,
        },
        ScenarioError::PositiveIncrementAtFirstSobolDimension {
            dimension_id: String::from("d1"),
        },
        ScenarioError::NonRepresentableSobolPositiveIncrement {
            dimension_id: String::from("d1"),
            predecessor_min: 0.5,
            predecessor_max: 1.0,
            lower_bound: f64::EPSILON * 0.5,
            upper_bound: f64::EPSILON,
            half_max_upward_ulp: f64::EPSILON * 0.5,
        },
        ScenarioError::DuplicateSobolTargetPointer {
            target_pointer: String::from("/exogenous_factors/btc_vol_annual"),
        },
        ScenarioError::InvalidSobolTargetPointer {
            dimension_id: String::from("d1"),
            target_pointer: String::from("/bad"),
            detail: String::from("missing"),
        },
        ScenarioError::InvalidSobolUnitCoordinates {
            expected_len: 4,
            actual_len: 2,
            detail: String::from("len"),
        },
        ScenarioError::DatasetManifestSha256Mismatch {
            path: String::from("data/x.json"),
            expected: String::from("a"),
            actual: String::from("b"),
        },
        err,
    ];
    for item in samples {
        assert!(!item.to_string().is_empty());
    }
}

#[test]
fn exercises_schema_contract_and_pointer_error_branches() {
    let root = repo_root();
    let policy = test_policy();
    let schema = load_schema();
    let base = load_baseline_wire();

    assert_eq!(
        ScenarioSchemaContract::from_file(&root, "configuration/scenario.schema.json", 0),
        Err(ScenarioError::InvalidLoaderPolicy)
    );
    assert!(matches!(
        ScenarioSchemaContract::from_file(&root, "configuration/does-not-exist.json", 8),
        Err(ScenarioError::IoError { .. })
    ));
    assert!(matches!(
        load_verified_scenario_file(&root, "configuration/does-not-exist.json", &policy),
        Err(ScenarioError::IoError { .. })
    ));

    // Malformed schema contract variants.
    assert_eq!(
        ScenarioSchemaContract::from_json_bytes(b"{}", 0),
        Err(ScenarioError::InvalidLoaderPolicy)
    );
    assert!(matches!(
        ScenarioSchemaContract::from_json_bytes(b"not-json", 4),
        Err(ScenarioError::WireJson { .. })
    ));
    assert!(matches!(
        ScenarioSchemaContract::from_json_bytes(b"{}", 4),
        Err(ScenarioError::InvalidSchemaDocument { .. })
    ));
    assert!(matches!(
        ScenarioSchemaContract::from_json_bytes(br#"{"$id":"urn:wrong"}"#, 4),
        Err(ScenarioError::InvalidSchemaDocument { .. })
    ));
    assert!(matches!(
        ScenarioSchemaContract::from_json_bytes(
            br#"{"$id":"urn:powsec-models:schema:scenario:2","$defs":[]}"#,
            4
        ),
        Err(ScenarioError::InvalidSchemaDocument { .. })
    ));

    // Custom minimal schema exercising minLength, maxLength, minItems, maxItems, minProperties,
    // exclusiveMinimum, exclusiveMaximum, type errors, unknown pattern, and bad $ref.
    let custom_schema = ScenarioSchemaContract::from_json_bytes(
        br#"{
          "$id": "urn:powsec-models:schema:scenario:2",
          "type": "object",
          "minProperties": 2,
          "additionalProperties": true,
          "required": ["s", "arr", "x"],
          "properties": {
            "s": { "type": "string", "minLength": 2, "maxLength": 4 },
            "arr": { "type": "array", "minItems": 1, "maxItems": 2, "items": { "type": "boolean" } },
            "x": { "type": "number", "exclusiveMinimum": 0.0, "exclusiveMaximum": 1.0 }
          }
        }"#,
        8,
    )
    .unwrap();
    for bad_json in [
        r#"[]"#,
        r#"{"s":"ab"}"#,
        r#"{"s":"ab","arr":[]}"#,
        r#"{"s":"a","arr":[true],"x":0.5}"#,
        r#"{"s":"abcde","arr":[true],"x":0.5}"#,
        r#"{"s":"ab","arr":[],"x":0.5}"#,
        r#"{"s":"ab","arr":[true,false,true],"x":0.5}"#,
        r#"{"s":"ab","arr":[1],"x":0.5}"#,
        r#"{"s":"ab","arr":[true],"x":0.0}"#,
        r#"{"s":"ab","arr":[true],"x":1.0}"#,
        r#"{"s":"ab","arr":[true],"x":"nan"}"#,
    ] {
        let parsed = crate::wire_json::parse_wire_json(bad_json, 8).unwrap();
        assert!(
            matches!(
                custom_schema.validate_scenario_wire(&parsed),
                Err(ScenarioError::SchemaViolation { .. })
            ),
            "expected SchemaViolation on {bad_json}"
        );
    }

    // RFC 6901 pointer edge cases: missing leading `/`, empty token `//`, bad tilde `~2`,
    // valid `~0` / `~1` unescaping (which then cleanly reports missing member), disallowed
    // `/simulation/...` scope, non-container traversal, and map `additionalProperties` lookup.
    for bad_ptr in [
        "exogenous_factors/btc_vol_annual",
        "/exogenous_factors//btc_vol_annual",
        "/exogenous_factors/btc~2vol",
        "/exogenous_factors/btc~0~1vol",
        "/simulation/horizon_days",
        "/exogenous_factors/btc_vol_annual/sub",
    ] {
        assert!(matches!(
            schema.resolve_number_pointer("d0", bad_ptr, &base),
            Err(ScenarioError::InvalidSobolTargetPointer { .. })
        ));
    }
    let routing_val = schema
        .resolve_number_pointer(
            "d0",
            "/engine2_miners/cohorts/0/pool_routing_weights/antpool",
            &base,
        )
        .unwrap();
    assert!((routing_val - 0.2).abs() <= 1.0e-12);
}

#[test]
fn ex_ante_calibration_guard_accepts_pre_cutoff_and_rejects_lookahead_or_synthetic() {
    let root = repo_root();
    let policy = ScenarioLoaderPolicy {
        schema_rel_path: String::from("configuration/scenario.schema.json"),
        dataset_policy: DatasetVerificationPolicy {
            max_json_depth: 32,
            signaling_share_abs_tol: 1.0e-6,
        },
    };

    // 1. Malformed max_cutoff_utc fails fast before or after scenario load.
    for bad_cutoff in [
        "",
        "2026-02-17",
        "2026-02-29T23:59:59Z",
        "2026-02-17 23:59:59Z",
    ] {
        let err = load_verified_ex_ante_scenario_file(
            &root,
            "configuration/ex-ante-bitcoin-20260217.json",
            &policy,
            bad_cutoff,
        )
        .unwrap_err();
        assert!(matches!(
            err,
            ScenarioError::InvalidCalibrationCutoffTimestamp { .. }
        ));
        assert!(
            err.to_string()
                .contains("Invalid ex-ante calibration cutoff timestamp")
        );
    }

    // 2. Live ex-ante configuration passes at exact boundary 2026-02-17T23:59:59Z and later,
    //    and fails 1 second earlier (2026-02-17T23:59:58Z).
    let ex_ante = load_verified_ex_ante_scenario_file(
        &root,
        "configuration/ex-ante-bitcoin-20260217.json",
        &policy,
        "2026-02-17T23:59:59Z",
    )
    .unwrap();
    assert_eq!(
        ex_ante.config.scenario_id,
        "ex-ante-bitcoin-cutoff-20260217"
    );
    assert_eq!(ex_ante.config.simulation.total_steps, 7_008);
    assert_eq!(
        ex_ante.dataset_manifest.dataset_mode,
        DatasetMode::Empirical
    );
    assert_eq!(ex_ante.dataset_manifest.cutoff_utc, "2026-02-17T23:59:59Z");
    assert_eq!(ex_ante.dataset_manifest.sources.len(), 6);
    assert_eq!(
        verify_ex_ante_calibration_scenario(&ex_ante, "2026-02-18T00:00:00Z"),
        Ok(())
    );

    let one_sec_early =
        verify_ex_ante_calibration_scenario(&ex_ante, "2026-02-17T23:59:58Z").unwrap_err();
    assert_eq!(
        one_sec_early,
        ScenarioError::CalibrationCutoffExceeded {
            manifest_id: String::from("empirical-v1-cutoff-20260217"),
            manifest_cutoff_utc: String::from("2026-02-17T23:59:59Z"),
            max_cutoff_utc: String::from("2026-02-17T23:59:58Z"),
        }
    );
    assert!(
        one_sec_early
            .to_string()
            .contains("exceeds ex-ante calibration cutoff")
    );

    // 3. Synthetic baseline scenario is rejected for empirical M3 calibration.
    let synth_err = load_verified_ex_ante_scenario_file(
        &root,
        "configuration/baseline-bitcoin-2026.json",
        &policy,
        "2026-12-06T23:59:59Z",
    )
    .unwrap_err();
    assert_eq!(
        synth_err,
        ScenarioError::NonEmpiricalCalibrationDataset {
            manifest_id: String::from("synthetic-baseline-dec-2026"),
            dataset_mode: DatasetMode::Synthetic,
        }
    );
    assert!(
        synth_err
            .to_string()
            .contains("requires an empirical dataset manifest")
    );

    // 4. Incomplete or duplicate table families in manifest sources are rejected, covering all 6
    //    canonical table names.
    for (idx, kind) in DatasetTableKind::ALL.iter().copied().enumerate() {
        let mut missing = ex_ante.clone();
        missing
            .dataset_manifest
            .sources
            .retain(|s| s.table_kind != kind);
        let err =
            verify_ex_ante_calibration_scenario(&missing, "2026-02-17T23:59:59Z").unwrap_err();
        assert!(matches!(
            err,
            ScenarioError::IncompleteCalibrationDatasetTables { .. }
        ));
        assert!(
            err.to_string().contains(kind.canonical_name()),
            "missing table {idx} message `{err}` did not include `{}`",
            kind.canonical_name()
        );
    }

    let mut duplicated = ex_ante.clone();
    let dup_source = duplicated.dataset_manifest.sources[0].clone();
    duplicated.dataset_manifest.sources.push(dup_source);
    let dup_err =
        verify_ex_ante_calibration_scenario(&duplicated, "2026-02-17T23:59:59Z").unwrap_err();
    assert!(matches!(
        dup_err,
        ScenarioError::IncompleteCalibrationDatasetTables { .. }
    ));
    assert!(
        dup_err
            .to_string()
            .contains("duplicate empirical table family")
    );
}

#[test]
fn canonical_effective_config_sha256_covers_all_string_fields_boundaries_and_primitives() {
    let root = repo_root();
    let policy = test_policy();
    let base_verified =
        load_verified_scenario_file(&root, "configuration/baseline-bitcoin-2026.json", &policy)
            .unwrap();
    let base = &base_verified.config;
    let base_digest = base.canonical_effective_config_sha256();
    assert_eq!(base_digest.len(), 64);
    assert_eq!(base_digest, base.canonical_effective_config_sha256());

    assert_eq!(base_verified.verify_untampered(), Ok(()));
    let mut tampered = base_verified.clone();
    tampered.config.exogenous_factors.btc_vol_annual += 0.01;
    assert!(tampered.verify_untampered().is_err());

    let mut tampered_cfg_sha = base_verified.clone();
    tampered_cfg_sha.config_sha256.push('x');
    assert!(tampered_cfg_sha.verify_untampered().is_err());

    let mut tampered_schema_sha = base_verified.clone();
    tampered_schema_sha.schema_sha256.push('x');
    assert!(tampered_schema_sha.verify_untampered().is_err());

    let mut tampered_manifest = base_verified.clone();
    tampered_manifest.dataset_manifest.manifest_id.push('x');
    assert!(tampered_manifest.verify_untampered().is_err());

    // Length-prefix boundary collision check (catches dropping s.len() in push_str)
    // and same-length content check (catches dropping s.as_bytes() in push_str).
    let mut split_ab_c = base.clone();
    split_ab_c.scenario_id = String::from("ab");
    split_ab_c.description = String::from("c");
    let mut split_a_bc = base.clone();
    split_a_bc.scenario_id = String::from("a");
    split_a_bc.description = String::from("bc");
    let mut split_ac_c = base.clone();
    split_ac_c.scenario_id = String::from("ac");
    split_ac_c.description = String::from("c");
    assert_ne!(
        split_ab_c.canonical_effective_config_sha256(),
        split_a_bc.canonical_effective_config_sha256(),
        "push_str must encode length prefix to prevent adjacent-string boundary collisions"
    );
    assert_ne!(
        split_ab_c.canonical_effective_config_sha256(),
        split_ac_c.canonical_effective_config_sha256(),
        "push_str must encode string bytes, not only length"
    );

    // Mutate every string field serialized via push_str.
    assert!(!base.simulation.sobol_dimensions.is_empty());
    assert!(!base.engine2_miners.cohorts.is_empty());
    assert!(
        !base.engine2_miners.cohorts[0]
            .pool_routing_weights
            .is_empty()
    );
    assert!(!base.engine3_pool_governance.pools.is_empty());
    assert!(
        !base
            .engine3_pool_governance
            .initial_routed_pool_shares
            .is_empty()
    );
    assert!(
        !base
            .engine5_liquidity_cascade
            .corporate_treasuries
            .is_empty()
    );

    type ConfigMutator = fn(&mut crate::scenario::ScenarioConfig);
    let string_mutations: [(&str, ConfigMutator); 16] = [
        ("schema_id", |c| c.schema_id.push('x')),
        ("schema_version", |c| c.schema_version.push('x')),
        ("scenario_id", |c| c.scenario_id.push('x')),
        ("description", |c| c.description.push('x')),
        ("simulation.seed_hex", |c| c.simulation.seed_hex.push('x')),
        ("simulation.sobol_dimensions[0].dimension_id", |c| {
            c.simulation.sobol_dimensions[0].dimension_id.push('x')
        }),
        ("simulation.sobol_dimensions[0].target_pointer", |c| {
            c.simulation.sobol_dimensions[0].target_pointer.push('x')
        }),
        ("simulation.dataset_manifest_path", |c| {
            c.simulation.dataset_manifest_path.push('x')
        }),
        ("simulation.dataset_manifest_sha256", |c| {
            c.simulation.dataset_manifest_sha256.push('x')
        }),
        ("engine2_miners.cohorts[0].cohort_id", |c| {
            c.engine2_miners.cohorts[0].cohort_id.push('x')
        }),
        ("engine2_miners.cohorts[0].template_entity_id", |c| {
            c.engine2_miners.cohorts[0].template_entity_id.push('x')
        }),
        ("engine2_miners.cohorts[0].pool_routing_weights.key", |c| {
            let map = &mut c.engine2_miners.cohorts[0].pool_routing_weights;
            let (k, v) = map.pop_first().unwrap();
            map.insert(format!("{k}x"), v);
        }),
        ("engine3_pool_governance.pools[0].pool_id", |c| {
            c.engine3_pool_governance.pools[0].pool_id.push('x')
        }),
        (
            "engine3_pool_governance.pools[0].beneficial_entity_id",
            |c| {
                c.engine3_pool_governance.pools[0]
                    .beneficial_entity_id
                    .push('x')
            },
        ),
        (
            "engine3_pool_governance.initial_routed_pool_shares.key",
            |c| {
                let map = &mut c.engine3_pool_governance.initial_routed_pool_shares;
                let (k, v) = map.pop_first().unwrap();
                map.insert(format!("{k}x"), v);
            },
        ),
        (
            "engine5_liquidity_cascade.corporate_treasuries[0].entity_id",
            |c| {
                c.engine5_liquidity_cascade.corporate_treasuries[0]
                    .entity_id
                    .push('x')
            },
        ),
    ];

    for (field, mutate) in string_mutations {
        let mut cfg = base.clone();
        mutate(&mut cfg);
        assert_ne!(
            cfg.canonical_effective_config_sha256(),
            base_digest,
            "mutating {field} must change canonical_effective_config_sha256"
        );
    }

    // Primitive helpers: push_f64, push_u32, push_u64.
    let mut cfg_f64 = base.clone();
    cfg_f64.exogenous_factors.btc_vol_annual += 0.01;
    assert_ne!(cfg_f64.canonical_effective_config_sha256(), base_digest);

    let mut cfg_u32 = base.clone();
    cfg_u32.simulation.monte_carlo_paths += 1;
    assert_ne!(cfg_u32.canonical_effective_config_sha256(), base_digest);

    let mut cfg_u64 = base.clone();
    cfg_u64.simulation.total_steps += 1;
    assert_ne!(cfg_u64.canonical_effective_config_sha256(), base_digest);
}

#[test]
fn signed_etf_and_tariff_schema_checks_cross_field_constraints() {
    let schema = load_schema();
    let text = include_str!("../../../../configuration/fixtures/valid-signed-etf-miner-band.json");
    let parse = |s: &str| parse_and_validate_scenario_bytes(s.as_bytes(), &schema, 16);
    let cfg = parse(text).unwrap();
    assert!(cfg.engine5_liquidity_cascade.etf_proportional_outflow_mode);
    for (from, to) in [
        ("2160000.0", "1079999.99"),
        (
            "half_width_usd_per_mwh\": 2.0",
            "half_width_usd_per_mwh\": 100.0",
        ),
        (
            "half_width_usd_per_mwh\": 2.0",
            "half_width_usd_per_mwh\": 40.0",
        ),
        ("outflow_mode\": true", "outflow_mode\": 1"),
        (
            "inflow_return_sensitivity\": 0.04",
            "inflow_return_sensitivity\": null",
        ),
    ] {
        assert!(parse(&text.replacen(from, to, 1)).is_err(), "{to}");
    }
    // Exercise the StrikeReplacement dispatch-cutoff branch independently while half_width < tariff.
    let strike_cutoff_violation = text
        .replacen(
            "\"curtailment_credit_usd_per_mwh\": 55.0",
            "\"curtailment_credit_usd_per_mwh\": 20.0",
            1,
        )
        .replacen(
            "\"power_tariff_half_width_usd_per_mwh\": 2.0",
            "\"power_tariff_half_width_usd_per_mwh\": 20.0",
            1,
        );
    assert!(
        matches!(
            parse(&strike_cutoff_violation),
            Err(ScenarioError::SchemaViolation { ref pointer, .. })
                if pointer == "/engine2_miners/cohorts/0/power_tariff_half_width_usd_per_mwh"
        ),
        "expected StrikeReplacement half_width >= curtailment_credit violation"
    );
    let legacy = include_str!("../../../../configuration/ex-ante-bitcoin-20260217.json");
    let explicit = legacy.replace("\"etf_momentum_window_days\":", r#""etf_max_aum_btc":1263641.4898,"etf_inflow_return_sensitivity":0.0,"etf_proportional_outflow_mode":false,"etf_momentum_window_days":"#)
        .replace("\"power_tariff_usd_per_mwh\":", r#""power_tariff_half_width_usd_per_mwh":0.0,"power_tariff_usd_per_mwh":"#);
    let original = parse(legacy).unwrap();
    let mut extended = parse(&explicit).unwrap();
    assert_eq!(original.engine2_miners, extended.engine2_miners);
    assert_eq!(
        original.engine5_liquidity_cascade,
        extended.engine5_liquidity_cascade
    );
    let digest = original.canonical_effective_config_sha256();
    assert_eq!(digest, extended.canonical_effective_config_sha256());

    // Distinct non-default values for each extension guard must enter the extension block
    // independently and produce distinct digests even when all other extension fields stay at default.
    let mut sens_a = extended.clone();
    sens_a
        .engine5_liquidity_cascade
        .etf_inflow_return_sensitivity = 0.05;
    let mut sens_b = extended.clone();
    sens_b
        .engine5_liquidity_cascade
        .etf_inflow_return_sensitivity = 0.10;
    assert_ne!(digest, sens_a.canonical_effective_config_sha256());
    assert_ne!(
        sens_a.canonical_effective_config_sha256(),
        sens_b.canonical_effective_config_sha256()
    );

    let mut max_aum_a = extended.clone();
    max_aum_a.engine5_liquidity_cascade.etf_max_aum_btc += 10_000.0;
    let mut max_aum_b = extended.clone();
    max_aum_b.engine5_liquidity_cascade.etf_max_aum_btc += 20_000.0;
    assert_ne!(digest, max_aum_a.canonical_effective_config_sha256());
    assert_ne!(
        max_aum_a.canonical_effective_config_sha256(),
        max_aum_b.canonical_effective_config_sha256()
    );

    let mut band_all_one = extended.clone();
    for cohort in &mut band_all_one.engine2_miners.cohorts {
        cohort.power_tariff_half_width_usd_per_mwh = 1.0;
    }
    let mut band_all_two = extended.clone();
    for cohort in &mut band_all_two.engine2_miners.cohorts {
        cohort.power_tariff_half_width_usd_per_mwh = 2.0;
    }
    assert_ne!(digest, band_all_one.canonical_effective_config_sha256());
    assert_ne!(
        band_all_one.canonical_effective_config_sha256(),
        band_all_two.canonical_effective_config_sha256()
    );

    extended.engine2_miners.cohorts[0].power_tariff_half_width_usd_per_mwh = 1.0;
    assert_ne!(digest, extended.canonical_effective_config_sha256());
    extended.engine2_miners.cohorts[0].power_tariff_half_width_usd_per_mwh = 0.0;
    extended
        .engine5_liquidity_cascade
        .etf_proportional_outflow_mode = true;
    assert_ne!(digest, extended.canonical_effective_config_sha256());
}
