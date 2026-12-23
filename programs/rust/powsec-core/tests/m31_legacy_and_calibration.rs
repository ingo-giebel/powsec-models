// Contract source: legacy/PROVENANCE.md
//! Gate `M3.1` Slice `1b` integration and provenance tamper-resistance suite for the immutable
//! SHA-256-verified `v1.2.0` (`DOI: 10.5281/zenodo.18675186`) legacy CSV reader and the strict
//! pre-cutoff (`<= 2026-02-17T23:59:59Z`) ex-ante scenario calibration configuration and guard
//! (`CONCEPT.md` §§4.1–4.2; `MILESTONES.md` §2.5; `legacy/PROVENANCE.md` §§1–3).

use std::fs;
use std::os::unix::fs::symlink;
use std::path::{Path, PathBuf};

use powsec_core::dataset::{DatasetMode, DatasetVerificationPolicy, verify_dataset_manifest_file};
use powsec_core::legacy_v1::{
    LEGACY_CONTENT_POLLUTION_CSV_PATH, LEGACY_CONTENT_POLLUTION_CSV_SHA256,
    LEGACY_HASHRATE_CONCENTRATION_CSV_PATH, LEGACY_HASHRATE_CONCENTRATION_CSV_SHA256,
    LEGACY_INSTITUTIONAL_EXIT_CASCADE_CSV_PATH, LEGACY_INSTITUTIONAL_EXIT_CASCADE_CSV_SHA256,
    LEGACY_INSTITUTIONAL_EXIT_RISK_CSV_PATH, LEGACY_INSTITUTIONAL_EXIT_RISK_CSV_SHA256,
    LEGACY_PROVENANCE_TABLE1_MIN_ARTIFACTS, LEGACY_STRESS_TEST_CSV_PATH,
    LEGACY_STRESS_TEST_CSV_SHA256, LegacyV1Error, LegacyV1VerificationPolicy,
    load_verified_legacy_v1_baseline, verify_provenance_table1_files,
};
use powsec_core::orchestrator::ConservationTolerancePolicy;
use powsec_core::rng::{RngStageId, StepStageRng};
use powsec_core::runner::{MonteCarloExecutionPolicy, execute_monte_carlo};
use powsec_core::scenario::{
    ScenarioError, ScenarioLoaderPolicy, load_verified_ex_ante_scenario_file,
    load_verified_scenario_file, verify_ex_ante_calibration_scenario,
};
use powsec_core::sha256::sha256_hex;
use powsec_core::stage0::{Stage0State, advance_stage0_conditioned_step};
use powsec_core::wire_json::parse_wire_json_bytes;

fn repo_root() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../..")
}

fn copy_dir_recursive(src: &Path, dst: &Path) -> std::io::Result<()> {
    fs::create_dir_all(dst)?;
    for entry in fs::read_dir(src)? {
        let entry = entry?;
        let ty = entry.file_type()?;
        let dst_path = dst.join(entry.file_name());
        if ty.is_dir() {
            copy_dir_recursive(&entry.path(), &dst_path)?;
        } else if ty.is_file() {
            fs::copy(entry.path(), dst_path)?;
        }
    }
    Ok(())
}

#[test]
fn live_legacy_v1_archive_verifies_all_19_pins_and_parses_all_5_tables() {
    let root = repo_root();
    let all_table1 =
        verify_provenance_table1_files(&root, "legacy/PROVENANCE.md").expect("19 Table 1 files");
    assert_eq!(all_table1.len(), LEGACY_PROVENANCE_TABLE1_MIN_ARTIFACTS);

    let policy = LegacyV1VerificationPolicy {
        provenance_rel_path: String::from("legacy/PROVENANCE.md"),
        cascade_conservation_abs_tol: 1.0e-9,
    };
    let bundle = load_verified_legacy_v1_baseline(&root, &policy).expect("legacy v1.2.0 bundle");

    assert_eq!(
        bundle.stress_test_artifact.rel_path,
        LEGACY_STRESS_TEST_CSV_PATH
    );
    assert_eq!(
        bundle.stress_test_artifact.sha256,
        LEGACY_STRESS_TEST_CSV_SHA256
    );
    assert_eq!(
        bundle.content_pollution_artifact.rel_path,
        LEGACY_CONTENT_POLLUTION_CSV_PATH
    );
    assert_eq!(
        bundle.content_pollution_artifact.sha256,
        LEGACY_CONTENT_POLLUTION_CSV_SHA256
    );
    assert_eq!(
        bundle.hashrate_concentration_artifact.rel_path,
        LEGACY_HASHRATE_CONCENTRATION_CSV_PATH
    );
    assert_eq!(
        bundle.hashrate_concentration_artifact.sha256,
        LEGACY_HASHRATE_CONCENTRATION_CSV_SHA256
    );
    assert_eq!(
        bundle.institutional_exit_cascade_artifact.rel_path,
        LEGACY_INSTITUTIONAL_EXIT_CASCADE_CSV_PATH
    );
    assert_eq!(
        bundle.institutional_exit_cascade_artifact.sha256,
        LEGACY_INSTITUTIONAL_EXIT_CASCADE_CSV_SHA256
    );
    assert_eq!(
        bundle.institutional_exit_risk_artifact.rel_path,
        LEGACY_INSTITUTIONAL_EXIT_RISK_CSV_PATH
    );
    assert_eq!(
        bundle.institutional_exit_risk_artifact.sha256,
        LEGACY_INSTITUTIONAL_EXIT_RISK_CSV_SHA256
    );

    // Table 3 row 9 & row 10: stress-test curve grid and named-miner capitulation lookup.
    assert_eq!(bundle.stress_test.len(), 50);
    let top_row = &bundle.stress_test[0];
    let bottom_row = &bundle.stress_test[49];
    assert_eq!(top_row.btc_price_usd, 100_000.0);
    assert_eq!(bottom_row.btc_price_usd, 20_000.0);
    for ticker in ["WULF", "CIFR", "CORZ", "MARA", "RIOT", "CLSK"] {
        let p_top = top_row
            .capitulation_by_ticker(ticker)
            .expect("known ticker");
        let p_bot = bottom_row
            .capitulation_by_ticker(ticker)
            .expect("known ticker");
        assert!(
            p_bot > p_top,
            "capitulation probability must rise at $20k for {ticker}"
        );
    }
    assert_eq!(top_row.capitulation_by_ticker("UNKNOWN"), None);

    // Table 3 row 11: hashrate concentration unit-scale HHI conversion (`hhi * 1e-4`).
    assert_eq!(bundle.hashrate_concentration.len(), 5);
    assert!((bundle.hashrate_concentration[0].hhi_unit_scale() - 0.1612).abs() < 1.0e-12);
    assert!(
        (bundle.hashrate_concentration[4].hhi_unit_scale() - 0.286_326_530_612_244_9).abs()
            < 1.0e-12
    );

    // Table 3 row 12: institutional exit cascade and risk inventory conservation.
    assert_eq!(bundle.content_pollution.len(), 12);
    assert_eq!(bundle.institutional_exit_risk.len(), 10);
    assert_eq!(bundle.institutional_exit_cascade.len(), 36);
    let total_sold: f64 = bundle
        .institutional_exit_cascade
        .iter()
        .map(|r| r.btc_sold_this_month)
        .sum();
    assert!((total_sold - 1_150_500.0).abs() < 1.0e-9);
}

#[test]
fn legacy_v1_rejects_csv_tampering_coordinated_provenance_edits_and_symlinks() {
    let root = repo_root();
    let scratch = std::env::temp_dir().join(format!(
        "powsec-m31b-legacy-tamper-{}-{}",
        std::process::id(),
        std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .expect("clock")
            .as_nanos()
    ));
    copy_dir_recursive(&root.join("legacy"), &scratch.join("legacy")).expect("copy legacy dir");

    let policy = LegacyV1VerificationPolicy {
        provenance_rel_path: String::from("legacy/PROVENANCE.md"),
        cascade_conservation_abs_tol: 1.0e-9,
    };

    // 1. Untampered scratch copy passes identically.
    assert!(load_verified_legacy_v1_baseline(&scratch, &policy).is_ok());

    // Dropping one non-CSV row preserves every pinned CSV but leaves only 18 artifacts.
    let prov_file = scratch.join(&policy.provenance_rel_path);
    let orig_prov = fs::read_to_string(&prov_file).expect("read provenance");
    let short = orig_prov
        .lines()
        .filter(|line| !line.starts_with("| legacy/python-v1/__init__.py |"))
        .collect::<Vec<_>>()
        .join("\n");
    fs::write(scratch.join("legacy/short.md"), short).expect("write shortened guide");
    assert!(matches!(
        verify_provenance_table1_files(&scratch, "legacy/short.md"),
        Err(LegacyV1Error::InvalidTable1(detail)) if detail == "fewer than 19 archived artifacts"
    ));

    // 2. Single-byte CSV edit fails raw-byte SHA-256 verification before CSV parsing.
    let stress_file = scratch.join(LEGACY_STRESS_TEST_CSV_PATH);
    let orig_stress = fs::read(&stress_file).expect("read stress csv");
    let mut tampered_stress = orig_stress.clone();
    let last_idx = tampered_stress.len() - 2;
    tampered_stress[last_idx] = if tampered_stress[last_idx] == b'1' {
        b'2'
    } else {
        b'1'
    };
    let tampered_sha = sha256_hex(&tampered_stress);
    fs::write(&stress_file, &tampered_stress).expect("write tampered csv");

    let err = load_verified_legacy_v1_baseline(&scratch, &policy).expect_err("must reject tamper");
    assert!(matches!(
        err,
        LegacyV1Error::CsvSha256Mismatch {
            ref path,
            ref expected,
            ref actual,
        } if path == LEGACY_STRESS_TEST_CSV_PATH
            && expected == LEGACY_STRESS_TEST_CSV_SHA256
            && actual == &tampered_sha
    ));

    // 3. Coordinated edit to BOTH `stress_test_data.csv` AND `legacy/PROVENANCE.md` still fails
    //    because `CSV_PINS` authenticates Table 1 against the immutable Git tag `v1.2.0` (`dc836b1`) / Zenodo preprint `v1.1.0` (`DOI: 10.5281/zenodo.18675186`) CSV digests.
    let rewritten_prov = orig_prov.replace(LEGACY_STRESS_TEST_CSV_SHA256, &tampered_sha);
    fs::write(&prov_file, rewritten_prov).expect("write rewritten provenance");

    let coord_err = load_verified_legacy_v1_baseline(&scratch, &policy)
        .expect_err("coordinated PROVENANCE.md + CSV rewrite must fail");
    assert!(matches!(
        coord_err,
        LegacyV1Error::ProvenancePinMismatch {
            ref path,
            ref expected,
            actual: Some(ref actual),
        } if path == LEGACY_STRESS_TEST_CSV_PATH
            && expected == LEGACY_STRESS_TEST_CSV_SHA256
            && actual == &tampered_sha
    ));

    // Restore PROVENANCE.md, then replace `stress_test_data.csv` with a symlink -> UnsafePath.
    fs::write(&prov_file, orig_prov).expect("restore provenance");
    let outside_target = scratch.join("outside.csv");
    fs::write(&outside_target, &orig_stress).expect("write outside target");
    fs::remove_file(&stress_file).expect("remove stress file");
    symlink(&outside_target, &stress_file).expect("create symlink");

    let sym_err =
        load_verified_legacy_v1_baseline(&scratch, &policy).expect_err("symlink must fail");
    assert!(
        matches!(sym_err, LegacyV1Error::UnsafePath(ref p) if p == LEGACY_STRESS_TEST_CSV_PATH)
    );

    fs::remove_dir_all(&scratch).expect("cleanup temp dir");
}

#[test]
fn ex_ante_20260217_scenario_passes_cutoff_runs_coupled_and_conditioned_stage0_and_blocks_eval_leakage()
 {
    let root = repo_root();
    let loader_policy = ScenarioLoaderPolicy {
        schema_rel_path: String::from("configuration/scenario.schema.json"),
        dataset_policy: DatasetVerificationPolicy {
            max_json_depth: 32,
            signaling_share_abs_tol: 1.0e-6,
        },
    };

    let verified = load_verified_ex_ante_scenario_file(
        &root,
        "configuration/ex-ante-bitcoin-20260217.json",
        &loader_policy,
        "2026-02-17T23:59:59Z",
    )
    .expect("ex-ante-bitcoin-20260217.json must pass strict <= 2026-02-17T23:59:59Z check");

    assert_eq!(
        verified.dataset_manifest.dataset_mode,
        DatasetMode::Empirical
    );
    assert_eq!(
        verified.dataset_manifest.manifest_id,
        "empirical-v1-cutoff-20260217"
    );
    assert_eq!(verified.dataset_manifest.cutoff_utc, "2026-02-17T23:59:59Z");
    assert_eq!(verified.config.simulation.total_steps, 7_008);
    assert_eq!(
        verified.config.engine1_daa.initial_intra_epoch_blocks,
        1_732
    );
    assert!((verified.config.engine1_daa.initial_epoch_elapsed_seconds - 900_813.0).abs() < 1.0e-9);
    assert!(
        (verified
            .config
            .engine5_liquidity_cascade
            .initial_btc_price_usd
            - 67_466.7)
            .abs()
            < 1.0e-9
    );
    assert_eq!(
        verified
            .config
            .engine5_liquidity_cascade
            .corporate_treasuries[0]
            .index_exclusion_equity_outflow_usd,
        0.0
    );

    // Execute a bounded multi-path coupled Monte Carlo run on the verified ex-ante baseline.
    let mc_policy = MonteCarloExecutionPolicy {
        rayon_threads: 2,
        override_paths: Some(8),
        override_max_steps: Some(48),
        conservation_policy: ConservationTolerancePolicy {
            btc_abs_tol: 1.0e-9,
            btc_rel_tol: 1.0e-12,
            usd_abs_tol: 1.0e-4,
            usd_rel_tol: 1.0e-12,
        },
    };
    let receipt = execute_monte_carlo(&verified, &mc_policy).expect("coupled ex-ante MC execution");
    assert_eq!(receipt.aggregate.executed_paths, 8);
    assert_eq!(receipt.aggregate.steps_per_path, 48);
    assert_eq!(
        receipt.provenance.dataset_manifest_path,
        "data/empirical-v1-cutoff-20260217-manifest.json"
    );

    // Replay conditioned Regime 2 Stage 0 across the first 5 post-cutoff open-market AI/HPC
    // equity log-returns (2026-02-18 onward) from the evaluation snapshot using the strictly
    // pre-cutoff calibrated exogenous parameters.
    let spot_eval_raw = fs::read(root.join("data/btc-spot-and-ai-index-daily-2023-2026-r2.json"))
        .expect("eval spot");
    let spot_eval = parse_wire_json_bytes(&spot_eval_raw, 32).expect("parse eval spot");
    let obs_arr = spot_eval
        .as_object()
        .expect("root obj")
        .get("daily_observations")
        .expect("daily_observations")
        .as_array()
        .expect("array");

    let mut post_cutoff_ai_returns = Vec::new();
    for item in obs_arr {
        let obj = item.as_object().expect("row obj");
        let date_utc = obj
            .get("date_utc")
            .expect("date_utc")
            .as_str()
            .expect("str");
        let open_flag = obj
            .get("ai_market_open")
            .expect("ai_market_open")
            .as_bool()
            .expect("bool");
        if date_utc > "2026-02-17" && open_flag {
            let ret = obj
                .get("ai_index_log_return")
                .expect("ai_index_log_return")
                .as_f64_finite()
                .expect("finite return");
            post_cutoff_ai_returns.push((String::from(date_utc), ret));
            if post_cutoff_ai_returns.len() == 5 {
                break;
            }
        }
    }
    assert_eq!(post_cutoff_ai_returns.len(), 5);
    assert_eq!(post_cutoff_ai_returns[0].0, "2026-02-18");

    let mut st0 = Stage0State::new();
    let mut btc_price = verified
        .config
        .engine5_liquidity_cascade
        .initial_btc_price_usd;
    for (step_idx, (_date, y_obs)) in post_cutoff_ai_returns.iter().enumerate() {
        let mut rng = StepStageRng::new(
            &verified.config.simulation.master_seed,
            0,
            RngStageId::Stage0Exogenous,
            step_idx as u64,
            verified.config.simulation.max_step_rng_words,
        );
        let out = advance_stage0_conditioned_step(
            &verified.config.exogenous_factors,
            &mut st0,
            btc_price,
            btc_price,
            24.0,
            *y_obs,
            &mut rng,
        )
        .expect("conditioned Stage 0 daily step");
        assert!((out.ai_equity_log_return - *y_obs).abs() < 1.0e-15);
        assert!(out.exo_btc_price_usd.is_finite() && out.exo_btc_price_usd > 0.0);
        btc_price = out.exo_btc_price_usd;
    }

    // Prove that binding the post-cutoff 2026-12-06T23:59:59Z evaluation manifest is rejected by
    // the strict ex-ante calibration guard even though the manifest itself is cryptographically valid.
    let eval_manifest = verify_dataset_manifest_file(
        &root,
        "data/empirical-m3-eval-20261206-r2-manifest.json",
        &loader_policy.dataset_policy,
    )
    .expect("eval manifest valid");
    let mut lookahead_candidate = load_verified_scenario_file(
        &root,
        "configuration/ex-ante-bitcoin-20260217.json",
        &loader_policy,
    )
    .expect("general loader valid");
    lookahead_candidate.dataset_manifest = eval_manifest;

    let leak_err =
        verify_ex_ante_calibration_scenario(&lookahead_candidate, "2026-02-17T23:59:59Z")
            .expect_err("must reject 2026-12-06 evaluation manifest in ex-ante calibration");
    assert_eq!(
        leak_err,
        ScenarioError::CalibrationCutoffExceeded {
            manifest_id: String::from("empirical-m3-eval-20261206-r2"),
            manifest_cutoff_utc: String::from("2026-12-06T23:59:59Z"),
            max_cutoff_utc: String::from("2026-02-17T23:59:59Z"),
        }
    );
}
