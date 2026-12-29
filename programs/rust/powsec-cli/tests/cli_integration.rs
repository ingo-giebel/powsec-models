// Contract source: concept/CONCEPT.md
//! End-to-end CLI binary and library integration tests for `powsec-cli` (Gate `M2.4`).

use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;

use powsec_cli::{
    BacktestPolicy, CliError, CliRuntimePolicy, DEFAULT_BACKTEST_POLICY_REL_PATH,
    DEFAULT_POLICY_REL_PATH, backtest, backtest_svg, parse_cli_args,
    reject_backtest_output_collision, run_cli_with_writer,
};
use powsec_core::sha256::sha256_hex;
use powsec_core::wire_json::{parse_wire_json, parse_wire_json_bytes};

fn repo_root() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../..")
}

#[test]
fn cli_runtime_policy_validates_positive_and_rejects_negative_fixtures() {
    let root = repo_root();
    let default_policy =
        CliRuntimePolicy::load_from_repo(&root, DEFAULT_POLICY_REL_PATH).expect("default policy");
    assert_eq!(default_policy.policy_id, "default-powsec-cli-policy");
    assert_eq!(default_policy.policy_sha256.len(), 64);

    let valid_fixture = CliRuntimePolicy::load_from_repo(
        &root,
        "configuration/fixtures/valid-cli-runtime-policy.json",
    )
    .expect("valid policy fixture");
    assert_eq!(valid_fixture.rayon_threads, 2);

    assert!(
        CliRuntimePolicy::load_from_repo(
            &root,
            "configuration/fixtures/invalid-cli-runtime-policy-bad-confidence.json",
        )
        .is_err()
    );
    assert!(
        CliRuntimePolicy::load_from_repo(
            &root,
            "configuration/fixtures/invalid-cli-runtime-policy-unknown-property.json",
        )
        .is_err()
    );
}

#[test]
fn cli_help_and_version_execute_cleanly() {
    let mut help_buf = Vec::new();
    run_cli_with_writer(&[String::from("--help")], &mut help_buf).expect("help");
    let help_text = String::from_utf8(help_buf).expect("utf8");
    assert!(help_text.contains("COMMANDS:"));
    assert!(help_text.contains("validate"));
    assert!(help_text.contains("simulate"));
    assert!(help_text.contains("sobol"));

    let mut ver_buf = Vec::new();
    run_cli_with_writer(&[String::from("--version")], &mut ver_buf).expect("version");
    let ver_text = String::from_utf8(ver_buf).expect("utf8");
    assert!(ver_text.starts_with("powsec-cli "));
}

#[test]
fn cli_validate_simulate_and_sobol_emit_bit_identical_multi_thread_receipts()
-> Result<(), Box<dyn std::error::Error>> {
    let root = repo_root();
    let digest = sha256_hex(&fs::read(
        root.join("configuration/cli-runtime-policy.json"),
    )?);
    assert_eq!(digest.len(), 64);
    let root_str = root.to_str().expect("utf8 root").to_owned();

    // 1. Validate baseline scenario.
    let mut val_buf = Vec::new();
    run_cli_with_writer(
        &[
            String::from("validate"),
            String::from("--repo-root"),
            root_str.clone(),
            String::from("--scenario"),
            String::from("configuration/baseline-bitcoin-2026.json"),
        ],
        &mut val_buf,
    )
    .expect("validate baseline");
    let val_json = String::from_utf8(val_buf).expect("utf8");
    let val_parsed = parse_wire_json(&val_json, 32).expect("valid json");
    let val_obj = val_parsed.as_object().expect("object");
    assert_eq!(val_obj["policy_sha256"].as_str()?, digest);
    assert_eq!(
        val_obj.get("receipt_kind").and_then(|v| v.as_str().ok()),
        Some("validation")
    );

    // 2. Simulate with 1 thread vs 3 threads and verify bit-identical JSON output.
    let mut sim_t1 = Vec::new();
    run_cli_with_writer(
        &[
            String::from("simulate"),
            String::from("--repo-root"),
            root_str.clone(),
            String::from(
                "--scenario=configuration/fixtures/valid-calm-stationary-no-treasury.json",
            ),
            String::from("--threads"),
            String::from("1"),
            String::from("--paths"),
            String::from("6"),
            String::from("--max-steps"),
            String::from("8"),
            String::from("--include-paths"),
        ],
        &mut sim_t1,
    )
    .expect("simulate t1");

    let mut sim_t3 = Vec::new();
    run_cli_with_writer(
        &[
            String::from("simulate"),
            String::from("--repo-root"),
            root_str.clone(),
            String::from("--scenario"),
            String::from("configuration/fixtures/valid-calm-stationary-no-treasury.json"),
            String::from("--threads"),
            String::from("3"),
            String::from("--paths"),
            String::from("6"),
            String::from("--max-steps"),
            String::from("8"),
            String::from("--include-paths"),
        ],
        &mut sim_t3,
    )
    .expect("simulate t3");

    // Only `rayon_threads_configured` differs; verify aggregate & paths match identically when both use same config or parse both.
    let sim1_str = String::from_utf8(sim_t1).expect("utf8");
    let sim3_str = String::from_utf8(sim_t3).expect("utf8");
    let sim1_wire = parse_wire_json(&sim1_str, 32).expect("json 1");
    let sim3_wire = parse_wire_json(&sim3_str, 32).expect("json 3");
    assert_eq!(
        sim1_wire.as_object().expect("o1").get("aggregate"),
        sim3_wire.as_object().expect("o3").get("aggregate")
    );
    assert_eq!(
        sim1_wire.as_object().expect("o1").get("paths"),
        sim3_wire.as_object().expect("o3").get("paths")
    );

    // 3. Sobol with 1 thread vs 3 threads and verify identical report object.
    let mut sob_t1 = Vec::new();
    run_cli_with_writer(
        &[
            String::from("sobol"),
            String::from("--repo-root"),
            root_str.clone(),
            String::from("--scenario"),
            String::from("configuration/fixtures/valid-calm-stationary-no-treasury.json"),
            String::from("--threads=1"),
            String::from("--replicates=2"),
            String::from("--samples=16"),
            String::from("--inner-paths=2"),
            String::from("--max-steps=4"),
        ],
        &mut sob_t1,
    )
    .expect("sobol t1");

    let mut sob_t3 = Vec::new();
    run_cli_with_writer(
        &[
            String::from("sobol"),
            String::from("--repo-root"),
            root_str,
            String::from("--scenario"),
            String::from("configuration/fixtures/valid-calm-stationary-no-treasury.json"),
            String::from("--threads=3"),
            String::from("--replicates=2"),
            String::from("--samples=16"),
            String::from("--inner-paths=2"),
            String::from("--max-steps=4"),
        ],
        &mut sob_t3,
    )
    .expect("sobol t3");

    let sob1_wire = parse_wire_json(&String::from_utf8(sob_t1).expect("u8"), 32).expect("j1");
    let sob3_wire = parse_wire_json(&String::from_utf8(sob_t3).expect("u8"), 32).expect("j3");
    assert_eq!(
        sob1_wire.as_object().expect("o1").get("report"),
        sob3_wire.as_object().expect("o3").get("report")
    );
    for receipt in [&val_parsed, &sim1_wire, &sim3_wire, &sob1_wire, &sob3_wire] {
        let provenance = receipt.as_object()?["provenance"].as_object()?;
        assert_eq!(provenance["policy_sha256"].as_str()?, digest);
    }
    Ok(())
}

#[test]
fn full_horizon_baseline_simulation_and_sobol_conserve_every_step()
-> Result<(), Box<dyn std::error::Error>> {
    let root = repo_root();
    let policy = CliRuntimePolicy::load_from_repo(&root, DEFAULT_POLICY_REL_PATH)?;
    let tol = policy.conservation_tolerances;
    // Both commands fail on any per-step BTC, OTC or USD policy violation.
    // Only the Monte Carlo aggregate also reports the worst absolute residuals.
    for (command, args, trajectories) in [
        ("simulate", &["--paths=64", "--include-paths"][..], 64_u64),
        // The smallest admissible Sobol base net has 16 samples; six
        // dimensions yield eight design blocks per replicate.
        (
            "sobol",
            &["--replicates=2", "--samples=16", "--inner-paths=4"][..],
            2 * 16 * 8 * 4,
        ),
    ] {
        let output = Command::new(env!("CARGO_BIN_EXE_powsec-cli"))
            .arg(command)
            .arg("--repo-root")
            .arg(&root)
            .args([
                "--scenario=configuration/baseline-bitcoin-2026.json",
                "--threads=4",
            ])
            .args(args)
            .output()?;
        assert_eq!(
            output.status.code(),
            Some(0),
            "{command}: {}",
            String::from_utf8_lossy(&output.stderr)
        );
        let wire = parse_wire_json(std::str::from_utf8(&output.stdout)?, 32)?;
        let receipt = wire.as_object()?;
        assert_eq!(
            receipt["provenance"].as_object()?["policy_sha256"].as_str()?,
            policy.policy_sha256
        );
        let (report, diagnostics) = if command == "simulate" {
            let agg = receipt["aggregate"].as_object()?;
            for (key, bound) in [
                ("worst_btc_conservation_residual", tol.btc_abs_tol),
                ("worst_otc_conservation_residual", tol.btc_abs_tol),
                ("worst_usd_conservation_residual", tol.usd_abs_tol),
            ] {
                assert!((0.0..=bound).contains(&agg[key].as_f64_finite()?), "{key}");
            }
            let paths = receipt["paths"].as_array()?;
            assert_eq!(paths.len(), 64);
            assert_eq!(
                paths[0].as_object()?["wiped_out_corporate_treasuries"].as_u64_exact()?,
                0
            );
            assert_eq!(
                paths[3].as_object()?["wiped_out_corporate_treasuries"].as_u64_exact()?,
                1
            );
            let mut count = 0;
            for (index, path) in (0..).zip(paths) {
                let path = path.as_object()?;
                assert_eq!(path["path_index"].as_u64_exact()?, index);
                assert_eq!(path["steps_executed"].as_u64_exact()?, 4320);
                count += u64::from(path["wiped_out_corporate_treasuries"].as_u64_exact()? > 0);
            }
            assert_eq!(agg["corporate_equity_wipeout_count"].as_u64_exact()?, count);
            (agg, agg)
        } else {
            (receipt["report"].as_object()?, receipt)
        };
        assert_eq!(report["steps_per_path"].as_u64_exact()?, 4320);
        assert_eq!(
            report["total_step_evaluations"].as_u64_exact()?,
            trajectories * 4320
        );
        let count = diagnostics["corporate_equity_wipeout_count"].as_u64_exact()?;
        assert!(count > 0 && count < trajectories);
        assert_eq!(
            diagnostics["corporate_equity_wipeout_rate"].as_f64_finite()?,
            count as f64 / trajectories as f64
        );
    }
    Ok(())
}

#[test]
fn cli_binary_subprocess_handles_output_file_and_exit_codes() {
    let bin = env!("CARGO_BIN_EXE_powsec-cli");
    let root = repo_root();
    let tmp_dir = std::env::temp_dir().join(format!("powsec-cli-test-{}", std::process::id()));
    let _ = fs::remove_dir_all(&tmp_dir);
    fs::create_dir_all(&tmp_dir).expect("mkdir");
    let out_file = tmp_dir.join("validate-receipt.json");

    let status = Command::new(bin)
        .arg("validate")
        .arg("--repo-root")
        .arg(&root)
        .arg("--scenario")
        .arg("configuration/baseline-bitcoin-2026.json")
        .arg("--output")
        .arg(&out_file)
        .status()
        .expect("spawn powsec-cli");
    assert!(status.success());

    let written = fs::read_to_string(&out_file).expect("read receipt");
    let parsed = parse_wire_json(&written, 32).expect("valid receipt json");
    assert_eq!(
        parsed
            .as_object()
            .expect("obj")
            .get("provenance")
            .and_then(|p| p.as_object().ok())
            .and_then(|p| p.get("scenario_id"))
            .and_then(|v| v.as_str().ok()),
        Some("baseline-bitcoin-dec-2026")
    );

    // Invalid CLI flag exits with code 2.
    let bad_usage = Command::new(bin)
        .arg("unknown-subcommand")
        .status()
        .expect("spawn bad usage");
    assert_eq!(bad_usage.code(), Some(2));

    // Invalid scenario fixture exits with code 1.
    let bad_scenario = Command::new(bin)
        .arg("validate")
        .arg("--repo-root")
        .arg(&root)
        .arg("--scenario")
        .arg("configuration/fixtures/invalid-sobol-non-power-of-two.json")
        .status()
        .expect("spawn bad scenario");
    assert_eq!(bad_scenario.code(), Some(1));

    let _ = fs::remove_dir_all(&tmp_dir);
}

#[test]
fn backtest_policy_validates_positive_and_rejects_negative_fixtures() {
    let root = repo_root();
    let default_bt = BacktestPolicy::load_from_repo(&root, DEFAULT_BACKTEST_POLICY_REL_PATH)
        .expect("default backtest policy");
    assert_eq!(default_bt.policy_id, "default-powsec-backtest-policy");
    assert_eq!(default_bt.default_hindcast_paths, 256);
    assert_eq!(default_bt.default_ablation_paths, 64);
    assert_eq!(default_bt.scorecard.bootstrap_daily.replications, 1000);
    assert_eq!(default_bt.policy_sha256.len(), 64);

    let valid_fixture =
        BacktestPolicy::load_from_repo(&root, "configuration/fixtures/valid-backtest-policy.json")
            .expect("valid backtest policy fixture");
    assert_eq!(valid_fixture.policy_id, "fast-ci-backtest-policy");

    assert!(
        BacktestPolicy::load_from_repo(
            &root,
            "configuration/fixtures/invalid-backtest-policy-unknown-property.json",
        )
        .is_err()
    );
    assert!(
        BacktestPolicy::load_from_repo(
            &root,
            "configuration/fixtures/invalid-backtest-policy-bad-alpha.json",
        )
        .is_err()
    );
}

#[test]
fn backtest_cli_arg_parser_rejects_malformed_and_missing_flags() {
    let mut help_buf = Vec::new();
    run_cli_with_writer(&[String::from("--help")], &mut help_buf).expect("help");
    let help = String::from_utf8(help_buf).expect("utf8");
    assert!(help.contains("backtest"));
    assert!(help.contains("--output-dir"));
    assert!(help.contains("--ablation-paths"));

    let bad_cases: &[&[&str]] = &[
        // Missing required --output-dir
        &["backtest"],
        // Duplicate --output-dir
        &["backtest", "--output-dir", "a", "--output-dir", "b"],
        // Malformed integer flags
        &["backtest", "--output-dir", "a", "--threads", "nope"],
        &["backtest", "--output-dir", "a", "--paths", "-1"],
        &["backtest", "--output-dir", "a", "--ablation-paths", "abc"],
        // Unknown flag
        &["backtest", "--output-dir", "a", "--unknown-flag", "1"],
    ];
    for case in bad_cases {
        let args: Vec<String> = case.iter().map(|s| String::from(*s)).collect();
        assert!(
            parse_cli_args(&args).is_err(),
            "expected usage error for {case:?}"
        );
    }
}

fn validate_csv_rectangle(text: &str, file_name: &str) {
    let lines: Vec<&str> = text.lines().filter(|l| !l.is_empty()).collect();
    assert!(
        lines.len() >= 2,
        "{file_name} must contain header + data rows"
    );
    let expected_cols = lines[0].split(',').count();
    assert!(expected_cols >= 2, "{file_name} must have >= 2 columns");
    for (idx, line) in lines.iter().enumerate() {
        let mut cols = 1_usize;
        let mut in_quotes = false;
        for ch in line.chars() {
            match ch {
                '"' => in_quotes = !in_quotes,
                ',' if !in_quotes => cols += 1,
                _ => {}
            }
        }
        assert_eq!(
            cols, expected_cols,
            "{file_name} row {idx} column count {cols} != header {expected_cols}"
        );
    }
}

#[test]
fn backtest_emits_bit_identical_artifacts_across_threads_and_valid_json_csv_svg()
-> Result<(), Box<dyn std::error::Error>> {
    let root = repo_root();
    let root_str = root.to_str().ok_or("non-utf8 repo root")?.to_owned();
    let base_tmp =
        std::env::temp_dir().join(format!("powsec-cli-backtest-det-{}", std::process::id()));
    let _ = fs::remove_dir_all(&base_tmp);
    fs::create_dir_all(&base_tmp)?;
    let out_t1 = base_tmp.join("t1");
    let out_t2 = base_tmp.join("t2");

    let mut manifest_t1 = Vec::new();
    run_cli_with_writer(
        &[
            String::from("backtest"),
            String::from("--repo-root"),
            root_str.clone(),
            String::from("--backtest-policy"),
            String::from("configuration/fixtures/valid-backtest-policy.json"),
            String::from("--threads"),
            String::from("1"),
            String::from("--paths"),
            String::from("8"),
            String::from("--ablation-paths"),
            String::from("4"),
            String::from("--output-dir"),
            out_t1.to_str().ok_or("non-utf8 out_t1")?.to_owned(),
        ],
        &mut manifest_t1,
    )?;

    let copy_path = base_tmp.join("manifest-copy.json");
    let mut stdout_t2 = Vec::new();
    run_cli_with_writer(
        &[
            String::from("backtest"),
            String::from("--repo-root"),
            root_str,
            String::from("--backtest-policy"),
            String::from("configuration/fixtures/valid-backtest-policy.json"),
            String::from("--threads"),
            String::from("2"),
            String::from("--paths"),
            String::from("8"),
            String::from("--ablation-paths"),
            String::from("4"),
            String::from("--output-dir"),
            out_t2.to_str().ok_or("non-utf8 out_t2")?.to_owned(),
            String::from("--output"),
            copy_path.to_str().ok_or("non-utf8 copy")?.to_owned(),
        ],
        &mut stdout_t2,
    )?;
    assert!(stdout_t2.is_empty());
    let manifest_t2 = fs::read(&copy_path)?;
    assert_eq!(
        manifest_t2,
        fs::read(out_t2.join("backtest-manifest.json"))?
    );

    assert_eq!(
        manifest_t1, manifest_t2,
        "backtest-manifest.json must be bit-identical across --threads 1 and --threads 2"
    );

    let expected_files = [
        "backtest-manifest.json",
        "table3-scorecard.json",
        "table3-scorecard.csv",
        "engine-ablation-shapley.json",
        "engine-ablation-shapley.csv",
        "engine-ablation-coalitions.csv",
        "early-warning-indicators.json",
        "early-warning-indicators.csv",
        "hindcast-daily-summary.csv",
        "fig1-hindcast-trajectories.svg",
        "fig2-table3-scorecard-comparison.svg",
        "fig3-engine-shapley-attribution.svg",
        "fig4-early-warning-timeline.svg",
    ];
    let expected_set: std::collections::BTreeSet<&str> = expected_files.into_iter().collect();
    for (label, dir) in [("t1", &out_t1), ("t2", &out_t2)] {
        let mut actual = std::collections::BTreeSet::new();
        for entry in fs::read_dir(dir)? {
            let entry = entry?;
            let name = entry
                .file_name()
                .into_string()
                .map_err(|_| format!("non-utf8 filename in {label} output dir"))?;
            actual.insert(name);
        }
        let actual_refs: std::collections::BTreeSet<&str> =
            actual.iter().map(String::as_str).collect();
        assert_eq!(
            actual_refs, expected_set,
            "unexpected artifact inventory in {label} output dir"
        );
    }
    for file in expected_files {
        let b1 = fs::read(out_t1.join(file))?;
        let b2 = fs::read(out_t2.join(file))?;
        assert_eq!(b1, b2, "artifact {file} differed between --threads 1 and 2");
        assert_eq!(
            sha256_hex(&b1),
            sha256_hex(&b2),
            "artifact {file} sha256 differed between --threads 1 and 2"
        );
        assert!(!b1.is_empty(), "artifact {file} is empty");

        if file.ends_with(".json") {
            let parsed = parse_wire_json_bytes(&b1, 32)?;
            assert!(
                parsed.as_object().is_ok(),
                "{file} root must be JSON object"
            );
        } else if file.ends_with(".csv") {
            let text = std::str::from_utf8(&b1)?;
            validate_csv_rectangle(text, file);
            let lower = text.to_ascii_lowercase();
            assert!(!lower.contains(",nan,"), "{file} contains nan token");
            assert!(!lower.contains(",inf,"), "{file} contains inf token");
            assert!(!lower.contains(",-inf,"), "{file} contains -inf token");
            assert!(!text.contains(",-0,"), "{file} contains -0 token");
        } else if file.ends_with(".svg") {
            let svg = std::str::from_utf8(&b1)?;
            assert!(svg.starts_with("<svg "), "{file} must start with <svg");
            assert!(
                svg.trim_end().ends_with("</svg>"),
                "{file} must end with </svg>"
            );
            assert!(svg.contains("<title "), "{file} missing <title>");
            assert!(svg.contains("<desc "), "{file} missing <desc>");
            assert!(!svg.contains("NaN"), "{file} contains NaN");
            assert!(!svg.contains("Infinity"), "{file} contains Infinity");
            assert!(!svg.contains("-inf"), "{file} contains -inf");
            assert!(!svg.contains("=inf"), "{file} contains =inf");
            assert!(!svg.contains(" inf "), "{file} contains inf token");
            assert!(!svg.contains(">-0.000<"), "{file} contains -0.000 tick");
            assert!(!svg.contains(">-0.00<"), "{file} contains -0.00 tick");
            assert!(!svg.contains(">-0.0<"), "{file} contains -0.0 tick");
            let stripped = svg.replace("http://www.w3.org/2000/svg", "");
            assert!(
                !stripped.contains("http://"),
                "{file} contains external http URL"
            );
            assert!(
                !stripped.contains("https://"),
                "{file} contains external https URL"
            );
        }
    }

    let manifest_wire = parse_wire_json_bytes(&manifest_t1, 32)?;
    let manifest_obj = manifest_wire.as_object()?;
    let artifacts = manifest_obj["artifacts"].as_array()?;
    assert_eq!(artifacts.len(), 11);
    for art in artifacts {
        let aobj = art.as_object()?;
        let fname = aobj["file"].as_str()?;
        let recorded_sha = aobj["sha256"].as_str()?;
        let recorded_bytes = aobj["bytes"].as_u64_exact()?;
        let raw = fs::read(out_t1.join(fname))?;
        assert_eq!(
            raw.len() as u64,
            recorded_bytes,
            "size mismatch for {fname}"
        );
        assert_eq!(
            sha256_hex(&raw),
            recorded_sha,
            "sha256 mismatch for {fname}"
        );
    }

    // P3-1: direct digest inventory in backtest-manifest.json.
    for key in [
        "legacy_provenance_sha256",
        "effective_hindcast_config_sha256",
        "scorecard_policy_digest",
        "ablation_config_sha256",
        "ablation_boundary_sha256",
        "early_warning_policy_digest",
    ] {
        assert_eq!(
            manifest_obj[key].as_str()?.len(),
            64,
            "missing top-level digest {key}"
        );
        assert_eq!(
            manifest_obj["digests"].as_object()?[key].as_str()?.len(),
            64,
            "missing digests.{key}"
        );
    }

    // P1-3 & P1-4: all 12 Table 3 rows and full inference/CI preserved in JSON and CSV.
    let sc_wire = parse_wire_json_bytes(&fs::read(out_t1.join("table3-scorecard.json"))?, 32)?;
    let sc_rows = sc_wire.as_object()?["rows"].as_object()?;
    let required_sc_rows = [
        "row1_spot_btc",
        "row2_hashrate_and_difficulty",
        "row3_epoch_duration",
        "row4_fee_and_feerate",
        "row5_ai_equity_spread",
        "row6_spot_etf_redemption",
        "row7_cme_basis_and_unwind",
        "row8_corporate_treasury",
        "row9_binned_difficulty_curve",
        "row10_miner_capitulation",
        "row11_pool_concentration_and_bip110",
        "row12_compliance_exit_cascade",
    ];
    for key in required_sc_rows {
        assert!(
            sc_rows.contains_key(key),
            "missing {key} in table3-scorecard.json"
        );
    }
    let r1_inf =
        sc_rows["row1_spot_btc"].as_object()?["v2_spot_btc_close_usd"].as_object()?["inference"]
            .as_object()?;
    assert_eq!(r1_inf["status"].as_str()?, "verified");
    assert!(
        r1_inf["newey_west_se"]
            .as_object()?
            .contains_key("pinball_q05")
    );
    assert!(
        r1_inf["stationary_bootstrap_se"]
            .as_object()?
            .contains_key("pinball_q05")
    );
    let r5_ci = sc_rows["row5_ai_equity_spread"].as_object()?["v2_equity_spread_bootstrap_ci"]
        .as_object()?;
    assert!(r5_ci.contains_key("confidence_level"));
    assert!(r5_ci.contains_key("rmse"));
    let r7_cftc =
        sc_rows["row7_cme_basis_and_unwind"].as_object()?["cftc_interval_unwind"].as_object()?;
    assert!(r7_cftc.contains_key("positive_part_unwind"));
    assert!(r7_cftc.contains_key("signed_net_outflow"));
    let r8 = sc_rows["row8_corporate_treasury"].as_object()?;
    assert!(r8.contains_key("daily_btc_sales_disclosure"));
    assert!(r8.contains_key("form_8k_sale_windows"));
    let r10 = sc_rows["row10_miner_capitulation"].as_object()?;
    assert!(r10.contains_key("miner_curve_contrasts"));
    assert_eq!(r10["miner_curve_contrasts"].as_array()?.len(), 6);
    let first_mc = r10["miner_curve_contrasts"].as_array()?[0].as_object()?;
    let first_ins = first_mc["permanent_insolvency_vs_legacy"].as_object()?;
    assert!(first_ins.contains_key("matched_bins"));
    assert!(!first_ins["matched_bins"].as_array()?.is_empty());
    assert!(!r10["period_evaluations"].as_array()?.is_empty());
    let first_pe = r10["period_evaluations"].as_array()?[0].as_object()?;
    let first_dm = first_pe["v2_date_matched_insolvency"].as_object()?;
    assert!(first_dm.contains_key("rows"));
    assert_eq!(
        first_dm["rows"].as_array()?.len(),
        match &first_dm["matched_rows_count"] {
            powsec_core::wire_json::WireJsonValue::Number(
                powsec_core::wire_json::WireJsonNumber::UnsignedInt(n),
            ) => *n as usize,
            _ => panic!("matched_rows_count must be unsigned int"),
        }
    );
    let r9_json = sc_rows["row9_binned_difficulty_curve"].as_object()?;
    assert!(r9_json.contains_key("realized_curve"));
    assert!(
        r9_json["three_way_comparison"]
            .as_object()?
            .contains_key("joint_populated_bin_indices")
    );
    let r11 = sc_rows["row11_pool_concentration_and_bip110"].as_object()?;
    assert!(r11.contains_key("binomial_confidence_level"));
    assert!(r11.contains_key("bootstrap_confidence_level"));
    let r11_focus = r11["focus_window_daily"].as_object()?;
    assert!(r11_focus.contains_key("hhi_entity_ub"));
    assert!(r11_focus.contains_key("hhi_entity_lb_bootstrap_ci"));
    assert!(r11.contains_key("empirical_focus_perturbation_match"));
    assert!(r11.contains_key("v2_initial_perturbation_match"));
    assert!(r11.contains_key("focus_window_v2_signaling_bootstrap_se"));
    if let Some(first_bip) = r11["bip110_windows"].as_array()?.first() {
        let bip_obj = first_bip.as_object()?;
        let ens = bip_obj["v2_window_signaling_share"].as_object()?;
        for k in ["sample_count", "mean", "q05", "q50", "q95"] {
            assert!(ens.contains_key(k), "bip110 ensemble missing {k}");
        }
    }
    let r12 = sc_rows["row12_compliance_exit_cascade"].as_object()?;
    for key in [
        "v2_combined_exit_vs_legacy",
        "v2_etf_redemption_vs_legacy",
        "realized_positive_etf_vs_legacy",
        "realized_signed_etf_vs_legacy",
        "v2_etf_only_vs_realized_positive",
        "v2_combined_etf_and_basis_vs_realized_positive",
    ] {
        assert!(r12.contains_key(key), "missing {key} in Row 12 JSON");
    }

    let sc_csv = fs::read_to_string(out_t1.join("table3-scorecard.csv"))?;
    assert!(sc_csv.contains("nw_pinball_q05_se"));
    assert!(sc_csv.contains("bs_mean_se"));
    assert!(sc_csv.contains("stationary_bootstrap_mean_se"));
    assert!(!sc_csv.contains("stationary_bootstrap_mean_se_and_ci"));
    assert!(sc_csv.contains("ci_confidence_level"));
    assert!(sc_csv.contains("spearman_net_debt_after_btc_mark"));
    assert!(sc_csv.contains("spearman_debt_to_cash_ratio"));
    assert!(sc_csv.contains("spearman_operational_ehs"));
    assert!(sc_csv.contains("matched_filing"));
    assert!(sc_csv.contains("matched_bin"));
    assert!(sc_csv.contains("realized_bin"));
    let epoch_row = sc_csv
        .lines()
        .find(|line| line.starts_with("R3,epoch_duration_seconds,"))
        .ok_or("missing R3 epoch duration row")?;
    assert!(
        epoch_row.contains("completed epochs 464..=484; open tail 485 censored"),
        "{epoch_row}"
    );
    // Verify R10 operational EH/s rank rows report 0 disclosed observations (not matched filing count).
    let mut saw_r10_ehs_rank = false;
    for line in sc_csv.lines().skip(1) {
        let cols: Vec<&str> = line.split(',').collect();
        if cols[0] == "R10" && cols[1].ends_with("_spearman_operational_ehs") {
            saw_r10_ehs_rank = true;
            assert_eq!(
                cols[4], "0",
                "expected 0 operational EH/s sample count for undisclosed 2026 filings, got line: {line}"
            );
        }
    }
    assert!(saw_r10_ehs_rank, "expected R10 operational EH/s rank rows");
    for rid in 1..=12 {
        assert!(
            sc_csv.contains(&format!("\r\nR{rid},")),
            "table3-scorecard.csv missing R{rid}"
        );
    }
    assert!(sc_csv.contains("cftc_weekly_oi_signed_net_outflow_btc"));
    assert!(sc_csv.contains("v2_combined_exit_vs_legacy_monthly"));
    assert!(sc_csv.contains("miner_curve_WULF_permanent_insolvency_vs_legacy"));

    // P2-3: full ablation interaction export in JSON and CSV.
    let ab_wire =
        parse_wire_json_bytes(&fs::read(out_t1.join("engine-ablation-shapley.json"))?, 32)?;
    let ab_obj = ab_wire.as_object()?;
    assert_eq!(ab_obj["design_mode"].as_str()?, "full_factorial_32");
    let first_analysis = ab_obj["analyses"].as_array()?[0].as_object()?;
    assert_eq!(
        first_analysis["pairwise_leave_two_out"].as_array()?.len(),
        10
    );
    assert_eq!(first_analysis["shapley_interactions"].as_array()?.len(), 10);
    assert!(
        first_analysis["interaction_summary"]
            .as_object()?
            .contains_key("max_shapley_interaction")
    );
    let ab_csv = fs::read_to_string(out_t1.join("engine-ablation-shapley.csv"))?;
    assert!(ab_csv.contains("\r\nmain_effect,"));
    assert!(ab_csv.contains("\r\npairwise_interaction,"));

    // Peak duration separates E2 from E1 on all three means, and every pair is distinct.
    let mut effects = std::collections::BTreeMap::new();
    let mut interactions = std::collections::BTreeMap::new();
    for analysis in ab_obj["analyses"].as_array()? {
        let a = analysis.as_object()?;
        if a["estimand"].as_str()? != "peak_epoch_duration_seconds" {
            continue;
        }
        for engine in a["engines"].as_array()? {
            let e = engine.as_object()?;
            effects.insert(
                e["engine"].as_str()?,
                [
                    e["loo_mean"].as_f64_finite()?,
                    e["add_one_mean"].as_f64_finite()?,
                    e["shapley_mean"].as_f64_finite()?,
                ],
            );
        }
        for pair in a["shapley_interactions"].as_array()? {
            let p = pair.as_object()?;
            interactions.insert(
                (p["engine_a"].as_str()?, p["engine_b"].as_str()?),
                p["interaction_mean"].as_f64_finite()?,
            );
        }
    }
    assert_eq!((effects.len(), interactions.len()), (5, 10));
    // The main-effect lookup is shared by both serializers, so check E2 independently.
    let [loo, add_one, shapley] = effects["e2_ai_equity_beta"];
    let [e1_loo, e1_add_one, e1_shapley] = effects["e1_discrete_daa"];
    assert_eq!(loo, 0.0);
    assert!((-642.0..-640.0).contains(&add_one), "e2 add_one={add_one}");
    assert!(
        shapley.is_finite() && shapley != loo && shapley != add_one,
        "e2 shapley={shapley}"
    );
    assert!(e1_loo > 1.0e6 && e1_add_one > 1.0e6 && e1_shapley > 1.0e6);
    for line in ab_csv.lines().skip(1) {
        let cols: Vec<_> = line.split(',').collect();
        if cols[1] != "peak_epoch_duration_seconds" {
            continue;
        }
        match cols[0] {
            "main_effect" => assert_eq!(
                effects.remove(cols[2]),
                Some([cols[10].parse()?, cols[12].parse()?, cols[14].parse()?]),
                "{line}"
            ),
            "pairwise_interaction" => assert_eq!(
                interactions.remove(&(cols[2], cols[3])),
                Some(cols[22].parse()?),
                "{line}"
            ),
            _ => panic!("unexpected ablation row: {line}"),
        }
    }
    assert!(effects.is_empty() && interactions.is_empty());

    // P2-4: predictive + coincident early-warning export in JSON and CSV.
    let ew_wire =
        parse_wire_json_bytes(&fs::read(out_t1.join("early-warning-indicators.json"))?, 32)?;
    let ew_obj = ew_wire.as_object()?;
    assert!(
        ew_obj["pillar1_hashprice"]
            .as_object()?
            .contains_key("predictive_forward_horizon_evaluation")
    );
    assert!(
        ew_obj["pillar1_hashprice"]
            .as_object()?
            .contains_key("predictive_episode_onset_lead")
    );
    let ew_p2 = ew_obj["pillar2_epoch_dilation_attack"].as_object()?;
    assert!(ew_p2.contains_key("predictive_epoch_dilation_warning_classification"));
    assert!(ew_p2.contains_key("predictive_downward_retarget_warning_classification"));
    assert!(ew_p2.contains_key("predictive_daily_forward_retarget_evaluation"));
    let ew_p3 = ew_obj["pillar3_cascade_triggers"].as_object()?;
    assert!(
        ew_p3["etf_channel"]
            .as_object()?
            .contains_key("predictive_forward_session_acute_outflow_evaluation")
    );
    assert!(
        ew_p3["cme_basis_channel"]
            .as_object()?
            .contains_key("shortfall_vs_unwind_spearman")
    );
    let first_ent = ew_p3["corporate_treasuries"].as_array()?[0].as_object()?;
    assert!(first_ent.contains_key("entity_id"));
    assert!(first_ent.contains_key("issuer_cik"));
    assert!(first_ent.contains_key("covenant_volume_weighted_recall"));
    assert!(
        ew_obj["composite"]
            .as_object()?
            .contains_key("predictive_forward_horizon_evaluation")
    );
    let ew_csv = fs::read_to_string(out_t1.join("early-warning-indicators.csv"))?;
    let ew_header = ew_csv.lines().next().ok_or("missing EW header")?;
    for col in [
        "p3_active",
        "min_lead_steps",
        "max_lead_steps",
        "parity_warned_windows",
        "covenant_window_recall",
        "parity_volume_recall",
    ] {
        assert!(ew_header.contains(col), "EW CSV header missing {col}");
    }
    assert!(ew_csv.contains("\r\nforward_horizon_predictive,"));
    assert!(ew_csv.contains("\r\ntreasury_entity_summary,"));
    assert!(ew_csv.contains("\r\ndaily,"));
    for line in ew_csv.lines().skip(1) {
        let cols: Vec<&str> = line.split(',').collect();
        assert_eq!(cols.len(), 41, "expected 41 EW CSV cols in {line}");
        if cols[0] == "daily" {
            assert_eq!((cols[2], cols[3]), ("mstr-strategy", "0001050446"));
        } else if cols[0] == "onset_lead" {
            assert_eq!(cols[23], "", "onset_lead must not populate ci_lower");
            assert_eq!(cols[24], "", "onset_lead must not populate ci_upper");
        } else if cols[0] == "treasury_entity_summary" {
            assert_eq!(cols[19], "", "treasury summary must not populate fp");
            assert_eq!(cols[23], "", "treasury summary must not populate ci_lower");
            assert_eq!(cols[24], "", "treasury summary must not populate ci_upper");
        }
    }
    backtest::verify_published_bundle(&out_t1)?;

    // P3-2, P3-3, P2-9: SVG panel counts, legend, descriptions, and entity binding.
    let fig1 = fs::read_to_string(out_t1.join("fig1-hindcast-trajectories.svg"))?;
    for panel in ["Panel A:", "Panel B:", "Panel C:", "Panel D:"] {
        assert!(fig1.contains(panel), "fig1 missing {panel}");
    }
    assert!(fig1.contains("v2.0 Fee/blk"));
    let fig2 = fs::read_to_string(out_t1.join("fig2-table3-scorecard-comparison.svg"))?;
    assert!(!fig2.contains("Row 11/12 structural matching"));
    let fig4 = fs::read_to_string(out_t1.join("fig4-early-warning-timeline.svg"))?;
    assert!(fig4.contains("mstr-strategy (CIK 0001050446)"));

    let _ = fs::remove_dir_all(&base_tmp);
    Ok(())
}

#[test]
fn backtest_rejects_output_collisions_and_preserves_bundle_atomically()
-> Result<(), Box<dyn std::error::Error>> {
    let base_tmp = std::env::temp_dir().join(format!("powsec-cli-atomic-{}", std::process::id()));
    let _ = fs::remove_dir_all(&base_tmp);
    fs::create_dir_all(&base_tmp)?;
    let out_dir = base_tmp.join("out");
    fs::create_dir_all(&out_dir)?;
    let existing_sub = out_dir.join("sub");
    fs::create_dir_all(&existing_sub)?;

    // P1-5: reject --output aliasing ANY reserved file inside --output-dir (incl. ./ and .. aliases).
    for reserved in backtest::BACKTEST_ALL_ARTIFACT_FILES {
        let direct = out_dir.join(reserved);
        assert!(
            matches!(
                reject_backtest_output_collision(&out_dir, &direct),
                Err(CliError::Usage { .. })
            ),
            "expected collision error for {reserved}"
        );
        let rel_alias = existing_sub.join("..").join(reserved);
        assert!(
            matches!(
                reject_backtest_output_collision(&out_dir, &rel_alias),
                Err(CliError::Usage { .. })
            ),
            "expected relative-alias collision error for {reserved}"
        );
        let upper_alias = out_dir.join(reserved.to_ascii_uppercase());
        assert!(
            matches!(
                reject_backtest_output_collision(&out_dir, &upper_alias),
                Err(CliError::Usage { .. })
            ),
            "expected case-alias collision error for {reserved}"
        );
    }
    fs::remove_dir(&existing_sub)?;

    // `..` after a non-existent directory must be rejected as Usage.
    assert!(matches!(
        reject_backtest_output_collision(
            &out_dir,
            &out_dir.join("missing_dir").join("..").join("copy.json")
        ),
        Err(CliError::Usage { .. })
    ));

    // First-run absent output directory + uppercase alias must also be rejected.
    let absent_dir = base_tmp.join("never-created-dir");
    assert!(
        matches!(
            reject_backtest_output_collision(
                &absent_dir,
                &absent_dir.join("TABLE3-SCORECARD.JSON")
            ),
            Err(CliError::Usage { .. })
        ),
        "expected first-run absent-dir case-alias collision rejection"
    );
    // Distinct path outside reserved filenames is permitted.
    assert!(reject_backtest_output_collision(&out_dir, &out_dir.join("copy.json")).is_ok());

    let gen1_payloads: Vec<(&str, &[u8])> = backtest::BACKTEST_ARTIFACT_FILES
        .iter()
        .map(|&f| (f, b"gen1" as &[u8]))
        .collect();
    let gen2_payloads: Vec<(&str, &[u8])> = backtest::BACKTEST_ARTIFACT_FILES
        .iter()
        .map(|&f| (f, b"gen2" as &[u8]))
        .collect();

    // Symlink + .. traversal on BOTH --output and --output-dir sides must resolve symlinks
    // before popping `..` (`A/link -> B/child` => `A/link/../out` targets `B/out`, never `A/out`).
    #[cfg(unix)]
    {
        let dir_a = base_tmp.join("dir_a");
        let dir_b = base_tmp.join("dir_b");
        let dir_b_child = dir_b.join("child");
        fs::create_dir_all(&dir_a)?;
        fs::create_dir_all(&dir_b_child)?;
        let link_to_b_child = dir_a.join("link");
        std::os::unix::fs::symlink(&dir_b_child, &link_to_b_child)?;
        let via_link_out = link_to_b_child.join("..").join("out");
        let b_out = dir_b.join("out");
        let a_out = dir_a.join("out");

        // Collision check catches B/out/table3-scorecard.json (and case-folded variant).
        assert!(
            matches!(
                reject_backtest_output_collision(
                    &via_link_out,
                    &b_out.join("table3-scorecard.json")
                ),
                Err(CliError::Usage { .. })
            ),
            "expected symlink + .. dir-side collision rejection on B/out"
        );
        assert!(
            matches!(
                reject_backtest_output_collision(
                    &via_link_out,
                    &b_out.join("TABLE3-SCORECARD.JSON")
                ),
                Err(CliError::Usage { .. })
            ),
            "expected case-folded dir-side collision rejection on B/out"
        );
        // A/out/table3-scorecard.json does NOT collide with A/link/../out (= B/out).
        assert!(
            reject_backtest_output_collision(&via_link_out, &a_out.join("table3-scorecard.json"))
                .is_ok()
        );

        // Actual bundle publication via A/link/../out writes to B/out and leaves A/out absent.
        let mut a_sentinel = dir_a.join("out");
        fs::create_dir_all(&a_sentinel)?;
        a_sentinel.push("untouched.txt");
        fs::write(&a_sentinel, b"keep-a")?;
        backtest::publish_backtest_bundle_atomic(&via_link_out, &gen1_payloads, "{\"gen\":1}\n")?;
        assert!(b_out.join("backtest-manifest.json").is_file());
        assert_eq!(fs::read(&a_sentinel)?, b"keep-a");
        assert!(!a_out.join("backtest-manifest.json").exists());

        // Symlink directly used as --output-dir (even targeting an empty dir or dangling) is refused.
        let empty_target = base_tmp.join("empty_target");
        fs::create_dir_all(&empty_target)?;
        let link_to_empty = base_tmp.join("link_to_empty");
        std::os::unix::fs::symlink(&empty_target, &link_to_empty)?;
        assert!(matches!(
            backtest::publish_backtest_bundle_atomic(
                &link_to_empty,
                &gen1_payloads,
                "{\"gen\":1}\n"
            ),
            Err(CliError::OutputIo { .. })
        ));
        let dangling_link = base_tmp.join("dangling_link");
        std::os::unix::fs::symlink(base_tmp.join("does_not_exist"), &dangling_link)?;
        assert!(matches!(
            backtest::publish_backtest_bundle_atomic(
                &dangling_link,
                &gen1_payloads,
                "{\"gen\":1}\n"
            ),
            Err(CliError::OutputIo { .. })
        ));
    }

    // P0/P2-1: Fresh non-existent path succeeds; existing EMPTY directory succeeds.
    let fresh_dir = base_tmp.join("fresh_install");
    backtest::publish_backtest_bundle_atomic(&fresh_dir, &gen1_payloads, "{\"gen\":1}\n")?;
    assert_eq!(
        fs::read_to_string(fresh_dir.join("backtest-manifest.json"))?,
        "{\"gen\":1}\n"
    );

    backtest::publish_backtest_bundle_atomic(&out_dir, &gen1_payloads, "{\"gen\":1}\n")?;
    assert_eq!(
        fs::read_to_string(out_dir.join("backtest-manifest.json"))?,
        "{\"gen\":1}\n"
    );

    // Re-running into an already-published bundle directory MUST be refused and leave gen1 intact.
    assert!(matches!(
        backtest::publish_backtest_bundle_atomic(&out_dir, &gen2_payloads, "{\"gen\":2}\n"),
        Err(CliError::OutputIo { .. })
    ));
    assert_eq!(
        fs::read_to_string(out_dir.join("backtest-manifest.json"))?,
        "{\"gen\":1}\n"
    );
    assert_eq!(fs::read(out_dir.join("table3-scorecard.json"))?, b"gen1");

    // Existing file, `.`, dir with notes.txt, dir with subdir, and prior bundle + extra sentinel
    // file/subdir are ALL refused and leave every file and subdirectory untouched.
    let plain_file = base_tmp.join("regular_file");
    fs::write(&plain_file, b"keep-file")?;
    assert!(matches!(
        backtest::publish_backtest_bundle_atomic(&plain_file, &gen2_payloads, "{\"gen\":2}\n"),
        Err(CliError::OutputIo { .. })
    ));
    assert_eq!(fs::read(&plain_file)?, b"keep-file");

    assert!(matches!(
        backtest::publish_backtest_bundle_atomic(Path::new("."), &gen2_payloads, "{\"gen\":2}\n"),
        Err(CliError::Usage { .. })
    ));

    let notes_dir = base_tmp.join("notes_dir");
    fs::create_dir_all(&notes_dir)?;
    fs::write(notes_dir.join("notes.txt"), b"important-notes")?;
    assert!(matches!(
        backtest::publish_backtest_bundle_atomic(&notes_dir, &gen2_payloads, "{\"gen\":2}\n"),
        Err(CliError::OutputIo { .. })
    ));
    assert_eq!(fs::read(notes_dir.join("notes.txt"))?, b"important-notes");

    let subdir_only = base_tmp.join("subdir_only");
    fs::create_dir_all(subdir_only.join("nested"))?;
    fs::write(subdir_only.join("nested").join("keep.txt"), b"nested-data")?;
    assert!(matches!(
        backtest::publish_backtest_bundle_atomic(&subdir_only, &gen2_payloads, "{\"gen\":2}\n"),
        Err(CliError::OutputIo { .. })
    ));
    assert_eq!(
        fs::read(subdir_only.join("nested").join("keep.txt"))?,
        b"nested-data"
    );

    let mixed_dir = base_tmp.join("bundle_plus_extras");
    fs::create_dir_all(&mixed_dir)?;
    backtest::publish_backtest_bundle_atomic(&mixed_dir, &gen1_payloads, "{\"gen\":1}\n")?;
    fs::write(mixed_dir.join("sentinel.txt"), b"sentinel")?;
    fs::create_dir_all(mixed_dir.join("extra_sub"))?;
    fs::write(mixed_dir.join("extra_sub").join("sub.txt"), b"sub")?;
    assert!(matches!(
        backtest::publish_backtest_bundle_atomic(&mixed_dir, &gen2_payloads, "{\"gen\":2}\n"),
        Err(CliError::OutputIo { .. })
    ));
    assert_eq!(fs::read(mixed_dir.join("sentinel.txt"))?, b"sentinel");
    assert_eq!(
        fs::read(mixed_dir.join("extra_sub").join("sub.txt"))?,
        b"sub"
    );
    assert_eq!(
        fs::read_to_string(mixed_dir.join("backtest-manifest.json"))?,
        "{\"gen\":1}\n"
    );

    // Non-empty directory with directory collision at artifact #2 leaves file #1 and manifest untouched.
    let conflict_dir = base_tmp.join("conflict");
    fs::create_dir_all(&conflict_dir)?;
    fs::write(conflict_dir.join("table3-scorecard.json"), b"old1")?;
    fs::write(
        conflict_dir.join("backtest-manifest.json"),
        b"{\"old\":true}\n",
    )?;
    fs::create_dir(conflict_dir.join("table3-scorecard.csv"))?;
    assert!(
        backtest::publish_backtest_bundle_atomic(&conflict_dir, &gen2_payloads, "{\"gen\":2}\n")
            .is_err()
    );
    assert_eq!(
        fs::read(conflict_dir.join("table3-scorecard.json"))?,
        b"old1"
    );
    assert_eq!(
        fs::read_to_string(conflict_dir.join("backtest-manifest.json"))?,
        "{\"old\":true}\n"
    );

    // Concurrent publishers racing on the same target serialize cleanly:
    // exactly one succeeds with a full verified 12-file bundle; the others fail cleanly because
    // destination is now non-empty; readers never observe a partial bundle.
    let conc_parent = base_tmp.join("conc_parent");
    fs::create_dir_all(&conc_parent)?;
    let conc_dir = conc_parent.join("concurrent");
    let ok_count = std::sync::atomic::AtomicUsize::new(0);
    let err_count = std::sync::atomic::AtomicUsize::new(0);
    std::thread::scope(|s| {
        let reader_dir = &conc_dir;
        let reader_handle = s.spawn(move || {
            // Bound concurrent sampling even if every publisher fails. The final state is
            // independently verified after all publisher threads have joined.
            for _ in 0..4096 {
                if reader_dir.exists() {
                    let count = fs::read_dir(reader_dir).map(|it| it.count()).unwrap_or(0);
                    assert!(
                        count == 0 || count == backtest::BACKTEST_ALL_ARTIFACT_FILES.len(),
                        "reader observed partial bundle with {count} entries"
                    );
                    if count == backtest::BACKTEST_ALL_ARTIFACT_FILES.len() {
                        backtest::verify_published_bundle(reader_dir)
                            .expect("visible bundle must verify completely");
                        break;
                    }
                }
                std::thread::yield_now();
            }
        });

        for g in 0..4_u8 {
            let dir_ref = &conc_dir;
            let ok_ref = &ok_count;
            let err_ref = &err_count;
            s.spawn(move || {
                let body = format!("gen-{g}");
                let mut art_entries = Vec::with_capacity(backtest::BACKTEST_ARTIFACT_FILES.len());
                let mut payloads: Vec<(&str, &[u8])> = backtest::BACKTEST_ARTIFACT_FILES
                    .iter()
                    .map(|&f| {
                        let b = body.as_bytes();
                        art_entries.push(format!(
                            "{{\"file\":\"{f}\",\"bytes\":{},\"sha256\":\"{}\"}}",
                            b.len(),
                            powsec_core::sha256::sha256_hex(b),
                        ));
                        (f, b)
                    })
                    .collect();
                let manifest = format!(
                    "{{\"gen\":{g},\"artifacts\":[{}]}}\n",
                    art_entries.join(",")
                );
                payloads.push(("engine-ablation-coalitions.csv", body.as_bytes()));
                match backtest::publish_backtest_bundle_atomic(dir_ref, &payloads, &manifest) {
                    Ok(()) => {
                        ok_ref.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
                    }
                    Err(CliError::OutputIo { .. }) => {
                        err_ref.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
                    }
                    Err(other) => panic!("unexpected concurrent publish error: {other:?}"),
                }
            });
        }
        reader_handle.join().expect("reader thread");
    });
    assert_eq!(ok_count.load(std::sync::atomic::Ordering::Relaxed), 1);
    assert_eq!(err_count.load(std::sync::atomic::Ordering::Relaxed), 3);
    assert!(conc_dir.join("backtest-manifest.json").is_file());
    backtest::verify_published_bundle(&conc_dir)?;
    for entry in fs::read_dir(&conc_parent)? {
        let name = entry?.file_name().to_string_lossy().into_owned();
        assert!(
            !name.starts_with(".powsec-staging-") && !name.starts_with(".powsec-backup-"),
            "leftover temp dir {name} in parent"
        );
    }

    let _ = fs::remove_dir_all(&base_tmp);
    Ok(())
}

#[test]
fn public_svg_renderer_rejects_invalid_palette_color_and_geometry()
-> Result<(), Box<dyn std::error::Error>> {
    let root = repo_root();
    let policy =
        BacktestPolicy::load_from_repo(&root, "configuration/fixtures/valid-backtest-policy.json")?;

    // P2-10: invalid color attribute injection string must be rejected at public API boundary.
    let mut bad_color_policy = policy.svg_render.clone();
    bad_color_policy.palette.background = String::from("#000000\" onload=\"alert(1)");
    let pts = [backtest_svg::DailyTrajectoryPoint {
        date_utc: String::from("2026-02-18"),
        realized_hashrate_ehs: Some(800.0),
        hindcast_hashrate_q: [750.0, 800.0, 850.0],
        realized_difficulty_t: Some(100.0),
        hindcast_difficulty_q50_t: 100.0,
        realized_hashprice: Some(50.0),
        hindcast_hashprice: Some(50.0),
        realized_fee_per_block_btc: Some(0.1),
        hindcast_fee_per_block_btc: Some(0.1),
    }];
    let runtime_policy = CliRuntimePolicy::load_from_repo(&root, DEFAULT_POLICY_REL_PATH)?;
    let dataset_policy = runtime_policy.scenario_loader_policy().dataset_policy;
    let scenario = powsec_core::scenario::load_verified_scenario_file(
        &root,
        &policy.ex_ante_scenario_rel_path,
        &runtime_policy.scenario_loader_policy(),
    )?;
    let eval_manifest = powsec_core::dataset::verify_dataset_manifest_file(
        &root,
        &policy.evaluation_manifest_rel_path,
        &dataset_policy,
    )?;
    let boundary = policy.experiment_boundary(
        scenario.dataset_manifest.manifest_sha256.clone(),
        eval_manifest.manifest_sha256,
    );
    let sales = powsec_core::dataset::load_verified_treasury_sale_windows(
        &root,
        &policy.evaluation_manifest_rel_path,
        &dataset_policy,
    )?;
    let cik_to_entity: std::collections::BTreeMap<&str, &str> = policy
        .scorecard
        .treasury_entity_ciks
        .iter()
        .map(|(entity, cik)| (cik.as_str(), entity.as_str()))
        .collect();
    let sale_windows: Vec<powsec_core::hindcast::HindcastSaleWindowSpec> = sales
        .iter()
        .filter_map(|s| {
            let entity = cik_to_entity.get(s.observation.key.issuer_cik.as_str())?;
            if s.observation.key.start_date_utc.as_str() >= policy.hindcast_start_date_utc.as_str()
                && s.observation.key.end_date_utc.as_str() <= policy.hindcast_end_date_utc.as_str()
            {
                Some(powsec_core::hindcast::HindcastSaleWindowSpec {
                    entity_id: String::from(*entity),
                    start_date_utc: s.observation.key.start_date_utc.clone(),
                    end_date_utc: s.observation.key.end_date_utc.clone(),
                })
            } else {
                None
            }
        })
        .collect();
    let hc_pol = policy.hindcast_execution_policy(1, Some(4), boundary.clone(), sale_windows);
    let sched = powsec_core::hindcast::load_verified_regime2_conditioning_schedule(
        &root,
        &policy.evaluation_manifest_rel_path,
        &dataset_policy,
        &policy.origin_cutoff_utc,
        &policy.hindcast_end_date_utc,
    )?;
    let hc = powsec_core::hindcast::execute_regime2_hindcast(&scenario, &sched, &hc_pol)?;

    let render = |points: &[backtest_svg::DailyTrajectoryPoint]| {
        backtest_svg::render_fig1_hindcast_trajectories(points, &hc, &policy.svg_render)
    };
    assert!(matches!(render(&[]), Err(CliError::Backtest { .. })));
    // A wide, single-row legend keeps the four-panel geometry independent of wrapping.
    let mut exact = policy.svg_render.clone();
    exact.width_px = 1612.0;
    exact.panel_height_px = 224.0;
    exact.margin_top_px = 67.0;
    exact.panel_gap_px = 33.0;
    exact.band_opacity = 0.375;
    let mut three = vec![pts[0].clone(); 3];
    three[1].date_utc = "2026-02-19".into();
    three[2].date_utc = "2026-02-20".into();
    let svg = backtest_svg::render_fig1_hindcast_trajectories(&three, &hc, &exact)?;
    // 67 + 4*224 + 3*33 + 48; the padded range [744,856] maps 850 and 750 to y=79,279.
    assert!(svg.contains(r#"viewBox="0 0 1612.00 1110.00" width="1612.00" height="1110.00""#));
    assert!(svg.contains(concat!(
        "<polygon points=\"78.00,79.00 828.00,79.00 1578.00,79.00 ",
        "1578.00,279.00 828.00,279.00 78.00,279.00\" ",
        "fill=\"#56B4E9\" fill-opacity=\"0.375\" stroke=\"none\""
    )));
    // Both traces run through each panel's midpoint. C and D allow gaps in both series.
    for (y, paths) in [(179, 1), (436, 1), (693, 2), (950, 2)] {
        if paths == 1 {
            assert!(svg.contains(&format!(
                r#"<polyline points="78.00,{y}.00 828.00,{y}.00 1578.00,{y}.00""#
            )));
        }
        let trace = format!(r#"<path d="M 78.00 {y}.00 L 828.00 {y}.00 L 1578.00 {y}.00""#);
        assert_eq!(svg.matches(&trace).count(), paths, "{trace}");
    }
    let reject = |change: fn(&mut powsec_cli::backtest_policy::SvgRenderPolicy), reason: &str| {
        let mut bad = exact.clone();
        change(&mut bad);
        assert!(
            matches!(backtest_svg::render_fig1_hindcast_trajectories(&three, &hc, &bad),
            Err(CliError::InvalidRuntimePolicy { detail, .. }) if detail.contains(reason))
        );
    };
    reject(|s| s.margin_top_px = 67.0_f64.next_down(), "margin_top_px");
    reject(|s| s.panel_gap_px = 33.0_f64.next_down(), "panel_gap_px");
    reject(
        |s| s.panel_height_px = 120.0_f64.next_down(),
        "panel_height_px",
    );
    reject(|s| s.band_opacity = 1.0_f64.next_up(), "opacities");
    reject(|s| s.highlight_opacity = 1.0_f64.next_up(), "opacities");
    reject(|s| s.band_opacity = 0.0, "opacities");
    reject(|s| s.highlight_opacity = 0.0, "opacities");
    reject(|s| s.x_ticks = 1, "ticks");
    reject(|s| s.y_ticks = 1, "ticks");
    reject(|s| s.coordinate_decimals = 7, "coordinate_decimals");
    reject(|s| s.primary_stroke_px = 0.0, "primary_stroke_px");
    reject(|s| s.margin_left_px = -0.5, "non-negative");
    reject(|s| s.margin_right_px = -0.5, "non-negative");
    reject(|s| s.margin_bottom_px = -0.5, "non-negative");
    let single = render(&pts)?;
    assert!(single.contains("1 UTC days, 2026-02-18 to 2026-02-18"));
    assert!(!single.contains("<polygon"));
    assert!(single.contains("<circle"));
    let mut invalid = pts.clone();
    invalid[0].realized_hashrate_ehs = Some(f64::INFINITY);
    assert!(matches!(render(&invalid), Err(CliError::Backtest { .. })));

    let err = backtest_svg::render_fig1_hindcast_trajectories(&pts, &hc, &bad_color_policy);
    assert!(
        matches!(err, Err(CliError::InvalidRuntimePolicy { .. })),
        "expected InvalidRuntimePolicy for injected color, got {err:?}"
    );

    // P2-7: invalid geometry (negative plot width, <360px plot width, overlapping header margin).
    let mut bad_geom_policy = policy.svg_render.clone();
    bad_geom_policy.width_px = 320.0;
    bad_geom_policy.margin_left_px = 200.0;
    bad_geom_policy.margin_right_px = 200.0;
    let geom_err = backtest_svg::render_fig1_hindcast_trajectories(&pts, &hc, &bad_geom_policy);
    assert!(
        matches!(geom_err, Err(CliError::InvalidRuntimePolicy { .. })),
        "expected InvalidRuntimePolicy for negative plot width, got {geom_err:?}"
    );
    let mut narrow_policy = policy.svg_render.clone();
    narrow_policy.width_px = 320.0; // 320 - 78 - 34 = 208 < 360
    let narrow_err = backtest_svg::render_fig1_hindcast_trajectories(&pts, &hc, &narrow_policy);
    assert!(
        matches!(narrow_err, Err(CliError::InvalidRuntimePolicy { .. })),
        "expected InvalidRuntimePolicy for plot width < 360px, got {narrow_err:?}"
    );
    let mut overlap_policy = policy.svg_render.clone();
    overlap_policy.margin_top_px = 50.0; // collides subtitle & first panel title
    let overlap_err = backtest_svg::render_fig1_hindcast_trajectories(&pts, &hc, &overlap_policy);
    assert!(
        matches!(overlap_err, Err(CliError::InvalidRuntimePolicy { .. })),
        "expected InvalidRuntimePolicy for overlapping header margin_top_px, got {overlap_err:?}"
    );
    let mut huge_legend_policy = policy.svg_render.clone();
    huge_legend_policy.width_px = 480.0; // 480 - 78 - 34 = 368 >= 360
    huge_legend_policy.x_ticks = 4; // ensure tick check passes so legend check is exercised
    huge_legend_policy.legend_font_px = 40.0; // single legend item wider than 368px
    let leg_err = backtest_svg::render_fig1_hindcast_trajectories(&pts, &hc, &huge_legend_policy);
    assert!(
        matches!(leg_err, Err(CliError::InvalidRuntimePolicy { ref detail, .. }) if detail.contains("legend item")),
        "expected InvalidRuntimePolicy for oversized single legend item, got {leg_err:?}"
    );
    // P2-7 Delta-3: width_px=472, x_ticks=24 must be rejected by policy validation.
    let mut dense_ticks_policy = policy.svg_render.clone();
    dense_ticks_policy.width_px = 472.0; // plot_w = 360 px
    dense_ticks_policy.x_ticks = 24;
    let dense_err = backtest_svg::render_fig1_hindcast_trajectories(&pts, &hc, &dense_ticks_policy);
    assert!(
        matches!(dense_err, Err(CliError::InvalidRuntimePolicy { ref detail, .. }) if detail.contains("YYYY-MM-DD")),
        "expected InvalidRuntimePolicy for width_px=472, x_ticks=24, got {dense_err:?}"
    );
    // Narrowest accepted geometry (width_px=472 => plot_w=360, max accepted x_ticks=5) across Figs 1-4.
    let mut narrow_ok_policy = policy.svg_render.clone();
    narrow_ok_policy.width_px = 472.0;
    narrow_ok_policy.x_ticks = 5;
    let fig1_pts: Vec<backtest_svg::DailyTrajectoryPoint> = (0..10_u32)
        .map(|i| backtest_svg::DailyTrajectoryPoint {
            date_utc: format!("2026-02-{:02}", 18 + i),
            realized_hashrate_ehs: Some(800.0 + i as f64),
            hindcast_hashrate_q: [750.0, 800.0, 850.0],
            realized_difficulty_t: Some(100.0),
            hindcast_difficulty_q50_t: 100.0,
            realized_hashprice: Some(50.0),
            hindcast_hashprice: Some(50.0),
            realized_fee_per_block_btc: Some(0.1),
            hindcast_fee_per_block_btc: Some(0.1),
        })
        .collect();
    let fig1_narrow =
        backtest_svg::render_fig1_hindcast_trajectories(&fig1_pts, &hc, &narrow_ok_policy)?;
    let sc_pol = policy.table3_scorecard_policy(dataset_policy);
    let scorecard =
        powsec_core::scorecard::evaluate_table3_scorecard(&root, &scenario, &hc_pol, &hc, &sc_pol)?;
    let fig2_narrow =
        backtest_svg::render_fig2_table3_scorecard_comparison(&scorecard, &narrow_ok_policy)?;
    assert!(fig2_narrow.contains("Nominal Targets (0.95, 0.50, 0.05)"));
    assert!(fig2_narrow.contains("q05 exc. (target 0.95)"));
    assert!(fig2_narrow.contains("q95 exc. (target 0.05)"));
    let mut bars = fig2_narrow
        .lines()
        .filter(|line| line.contains("<rect ") && !line.contains("stroke="))
        .skip(1); // canvas background
    for x in ["120.80", "172.00"] {
        let bar = bars.next().ok_or("missing RMSE bar")?;
        assert_eq!(xml_attr(bar, "x"), Some(x));
        assert_eq!(xml_attr(bar, "width"), Some("43.20"));
    }
    let ab_pol = policy.ablation_execution_policy(1, Some(4));
    let ab_boundary = policy.ablation_boundary_policy(boundary);
    let ablation = powsec_core::ablation::execute_regime2_conditioned_ablation(
        &scenario,
        &sched,
        &ab_boundary,
        &ab_pol,
    )?;
    let fig3_narrow =
        backtest_svg::render_fig3_engine_shapley_attribution(&ablation, &narrow_ok_policy)?;
    {
        use powsec_core::ablation::{AblationEngineId, AblationEstimand};

        let reject = |report, reason: &str| {
            let err =
                backtest_svg::render_fig3_engine_shapley_attribution(report, &narrow_ok_policy)
                    .unwrap_err();
            assert!(matches!(err, CliError::Backtest { ref detail } if detail.contains(reason)));
        };
        let panel = ablation
            .analyses
            .iter()
            .position(|a| a.estimand == AblationEstimand::MinActiveHashrateFraction)
            .ok_or("missing panel A")?;
        let e1 = AblationEngineId::Engine1DiscreteDaa;
        let mut missing = ablation.clone();
        missing.analyses.remove(panel);
        reject(&missing, "missing ablation analysis");

        let mut missing = ablation.clone();
        missing.analyses[panel]
            .shapley_effects
            .as_mut()
            .ok_or("missing Shapley effects")?
            .retain(|e| e.engine != e1);
        reject(&missing, "missing Shapley effect");

        let mut missing = ablation.clone();
        missing.analyses[panel]
            .leave_one_out
            .retain(|e| e.engine != e1);
        reject(&missing, "missing leave-one-out effect");

        let mut invalid = ablation.clone();
        invalid.analyses[panel]
            .shapley_effects
            .as_mut()
            .ok_or("missing Shapley effects")?
            .iter_mut()
            .find(|e| e.engine == e1)
            .ok_or("missing E1")?
            .shapley_mean = f64::NAN;
        reject(&invalid, "non-finite ablation effect");
    }
    let ew_pol = policy.early_warning_policy(dataset_policy);
    let ew = powsec_core::early_warning::evaluate_early_warning_indicators(
        &root, &scenario, &hc_pol, &hc, &ew_pol,
    )?;
    let fig4_narrow = backtest_svg::render_fig4_early_warning_timeline(&ew, &narrow_ok_policy)?;
    let mut single_day = ew.clone();
    let first = &single_day.pillar1_hashprice_compression.daily_records[0].date_utc;
    let windows = &mut single_day
        .pillar3_cascade_triggers
        .corporate_treasury_channel
        .entities[0]
        .sale_windows;
    windows.truncate(1);
    windows[0].start_date_utc.clone_from(first);
    windows[0].end_date_utc.clone_from(first);
    let shaded = backtest_svg::render_fig4_early_warning_timeline(&single_day, &narrow_ok_policy)?;
    let mut highlights = shaded
        .lines()
        .filter(|line| line.contains("<rect ") && line.contains("fill-opacity="));
    let rect = highlights
        .next()
        .ok_or("missing single-day sale highlight")?;
    assert_eq!(xml_attr(rect, "x"), Some("78.00"));
    assert_eq!(xml_attr(rect, "width"), Some("3.00"));
    assert!(highlights.next().is_none());

    fn xml_attr<'a>(tag: &'a str, name: &str) -> Option<&'a str> {
        let needle = format!("{name}=\"");
        let start = tag.find(&needle)? + needle.len();
        let rest = &tag[start..];
        let end = rest.find('"')?;
        Some(&rest[..end])
    }
    fn xml_unescape(s: &str) -> String {
        s.replace("&lt;", "<")
            .replace("&gt;", ">")
            .replace("&quot;", "\"")
            .replace("&apos;", "'")
            .replace("&amp;", "&")
    }
    fn assert_svg_layout_and_date_bounds(
        name: &str,
        svg: &str,
        render_policy: &powsec_cli::backtest_policy::SvgRenderPolicy,
        check_date_ticks: bool,
        expect_clamped_endpoints: bool,
    ) -> Result<(), Box<dyn std::error::Error>> {
        let plot_w =
            render_policy.width_px - render_policy.margin_left_px - render_policy.margin_right_px;
        let mut tick_rows: std::collections::BTreeMap<i64, Vec<(f64, f64, String)>> =
            std::collections::BTreeMap::new(); // y_key -> (left_x, right_x, anchor)
        let mut header_bottom = 0.0_f64;
        let mut panel_a_top: Option<f64> = None;
        for line in svg.lines() {
            let trimmed = line.trim();
            if !trimmed.starts_with("<text ") {
                continue;
            }
            let Some(close_open) = trimmed.find('>') else {
                continue;
            };
            let Some(end_tag) = trimmed.rfind("</text>") else {
                continue;
            };
            let attrs = &trimmed[..close_open];
            let content = xml_unescape(&trimmed[close_open + 1..end_tag]);
            let x: f64 = xml_attr(attrs, "x").unwrap().parse()?;
            let y: f64 = xml_attr(attrs, "y").unwrap().parse()?;
            let font_sz: f64 = xml_attr(attrs, "font-size").unwrap().parse()?;
            let est_w = (content.chars().count() as f64) * (font_sz * 0.56).max(4.0);
            if content.starts_with("Panel A:") {
                panel_a_top = Some(y - font_sz);
            } else if content.starts_with("Panel ") || attrs.contains("transform=") {
                continue;
            } else if (font_sz - render_policy.title_font_px).abs() < 1e-6
                || (font_sz - render_policy.subtitle_font_px).abs() < 1e-6
            {
                assert!(
                    est_w <= plot_w + 1e-6,
                    "{name}: header line `{content}` width {est_w:.2} exceeds plot_w {plot_w:.2}"
                );
                header_bottom = header_bottom.max(y);
            } else if check_date_ticks
                && content.len() == 10
                && content.as_bytes()[4] == b'-'
                && content.as_bytes()[7] == b'-'
            {
                let anchor = xml_attr(attrs, "text-anchor").unwrap_or("start");
                let (left_edge, right_edge) = match anchor {
                    "start" => (x, x + est_w),
                    "middle" => (x - est_w * 0.5, x + est_w * 0.5),
                    "end" => (x - est_w, x),
                    other => panic!("{name}: unexpected text-anchor `{other}`"),
                };
                assert!(
                    left_edge >= 0.0,
                    "{name}: date tick `{content}` clips left edge ({left_edge:.2} < 0.0, anchor={anchor}, x={x:.2})"
                );
                assert!(
                    right_edge <= render_policy.width_px,
                    "{name}: date tick `{content}` clips right edge ({right_edge:.2} > {:.2}, anchor={anchor}, x={x:.2})",
                    render_policy.width_px
                );
                let y_key = (y * 100.0).round() as i64;
                tick_rows.entry(y_key).or_default().push((
                    left_edge,
                    right_edge,
                    String::from(anchor),
                ));
            }
        }
        if let Some(pa_top) = panel_a_top {
            assert!(
                pa_top > header_bottom,
                "{name}: Panel A title top ({pa_top:.2}) overlaps wrapped header bottom ({header_bottom:.2})"
            );
        }
        if check_date_ticks {
            assert!(!tick_rows.is_empty(), "{name}: expected date ticks");
            for (y_key, mut row_ticks) in tick_rows {
                row_ticks.sort_by(|a, b| a.0.total_cmp(&b.0));
                assert!(
                    row_ticks.len() >= 2,
                    "{name} (y={y_key}): expected >= 2 x-ticks"
                );
                if expect_clamped_endpoints {
                    assert_eq!(
                        row_ticks.first().unwrap().2,
                        "start",
                        "{name}: expected left endpoint anchored start at narrow margin"
                    );
                    assert_eq!(
                        row_ticks.last().unwrap().2,
                        "end",
                        "{name}: expected right endpoint anchored end at narrow margin"
                    );
                }
                for pair in row_ticks.windows(2) {
                    let gap = pair[1].0 - pair[0].1;
                    assert!(
                        gap >= 8.0 - 1e-3,
                        "{name} (y={y_key}): adjacent x-tick gap {gap:.2} px < MIN_SVG_X_TICK_GAP_PX (8.0 px)"
                    );
                }
            }
        }
        Ok(())
    }

    for (name, svg, check_date_ticks) in [
        ("fig1", fig1_narrow.as_str(), true),
        ("fig2", fig2_narrow.as_str(), false),
        ("fig3", fig3_narrow.as_str(), false),
        ("fig4", fig4_narrow.as_str(), true),
    ] {
        assert_svg_layout_and_date_bounds(name, svg, &narrow_ok_policy, check_date_ticks, false)?;
    }

    // Narrow public-API margins (margin_left_px=10, margin_right_px=10, width_px=472, x_ticks=5;
    // note JSON schema enforces >= 20/10 on CLI policy files, while public Rust API accepts >= 10/10):
    // date endpoints must anchor inward (`start`/`end`) and stay inside [0, 472] with >= 8 px gap.
    let mut min_margin_policy = policy.svg_render.clone();
    min_margin_policy.width_px = 472.0;
    min_margin_policy.x_ticks = 5;
    min_margin_policy.margin_left_px = 10.0;
    min_margin_policy.margin_right_px = 10.0;
    let fig1_min =
        backtest_svg::render_fig1_hindcast_trajectories(&fig1_pts, &hc, &min_margin_policy)?;
    let fig2_min =
        backtest_svg::render_fig2_table3_scorecard_comparison(&scorecard, &min_margin_policy)?;
    let fig3_min =
        backtest_svg::render_fig3_engine_shapley_attribution(&ablation, &min_margin_policy)?;
    let fig4_min = backtest_svg::render_fig4_early_warning_timeline(&ew, &min_margin_policy)?;
    for (name, svg, check_date_ticks) in [
        ("fig1-min-margin", fig1_min.as_str(), true),
        ("fig2-min-margin", fig2_min.as_str(), false),
        ("fig3-min-margin", fig3_min.as_str(), false),
        ("fig4-min-margin", fig4_min.as_str(), true),
    ] {
        assert_svg_layout_and_date_bounds(name, svg, &min_margin_policy, check_date_ticks, true)?;
    }

    // Quantized integer coordinates (`coordinate_decimals = 0`, `tick_font_px = 11.7`,
    // `width_px = 472`, `x_ticks = 5`, `margin_left_px = 20`, `margin_right_px = 28`):
    // unrounded gap is ~8.084 px while serialized integer x reduces unthinned gap to 7.72 px;
    // thinning must evaluate quantized coordinates so every serialized XML gap remains >= 8.0 px.
    let mut quant0_policy = policy.svg_render.clone();
    quant0_policy.width_px = 472.0;
    quant0_policy.x_ticks = 5;
    quant0_policy.margin_left_px = 20.0;
    quant0_policy.margin_right_px = 28.0;
    quant0_policy.tick_font_px = 11.7;
    quant0_policy.coordinate_decimals = 0;
    let fig1_q0 = backtest_svg::render_fig1_hindcast_trajectories(&fig1_pts, &hc, &quant0_policy)?;
    let fig4_q0 = backtest_svg::render_fig4_early_warning_timeline(&ew, &quant0_policy)?;
    for (name, svg) in [
        ("fig1-quant0", fig1_q0.as_str()),
        ("fig4-quant0", fig4_q0.as_str()),
    ] {
        assert_svg_layout_and_date_bounds(name, svg, &quant0_policy, true, true)?;
    }

    let missing = backtest_svg::render_fig4_early_warning_timeline_for_entity(
        &ew,
        Some("missing-entity"),
        &policy.svg_render,
    )
    .unwrap_err();
    assert!(missing.to_string().contains("`missing-entity` not found"));
    let mut empty = ew.clone();
    empty
        .pillar2_epoch_dilation_and_attack
        .daily_records
        .clear();
    assert!(matches!(
        backtest_svg::render_fig4_early_warning_timeline(&empty, &policy.svg_render),
        Err(CliError::Backtest { .. })
    ));

    // Additional P2: misaligned Fig. 4 P1 vector returns InvalidRuntimePolicy without panicking.
    let mut ew_short = ew;
    assert!(ew_short.pillar1_hashprice_compression.daily_records.len() >= 2);
    ew_short.pillar1_hashprice_compression.daily_records.pop();
    let align_err = backtest_svg::render_fig4_early_warning_timeline(&ew_short, &policy.svg_render);
    assert!(
        matches!(align_err, Err(CliError::InvalidRuntimePolicy { .. })),
        "expected InvalidRuntimePolicy for shortened Fig. 4 P1 series, got {align_err:?}"
    );
    ew_short.pillar1_hashprice_compression.daily_records.clear();
    assert!(matches!(
        backtest_svg::render_fig4_early_warning_timeline(&ew_short, &policy.svg_render),
        Err(CliError::Backtest { .. })
    ));
    Ok(())
}

#[test]
fn backtest_separates_binomial_and_bootstrap_confidence_levels()
-> Result<(), Box<dyn std::error::Error>> {
    let root = repo_root();
    let scratch = BacktestScratch::new("cli-unequal-alpha")?;
    // Exercise a linked temporary-directory parent even on systems without one.
    #[cfg(unix)]
    let base_tmp = {
        let parent = scratch.0.join("alias");
        std::os::unix::fs::symlink(".", &parent)?;
        parent.join("checkout")
    };
    #[cfg(not(unix))]
    let base_tmp = scratch.0.join("checkout");
    let cfg_dir = base_tmp.join("configuration");
    fs::create_dir_all(&cfg_dir)?;
    fn copy_dir_all(src: &std::path::Path, dst: &std::path::Path) -> std::io::Result<()> {
        fs::create_dir_all(dst)?;
        for entry in fs::read_dir(src)? {
            let entry = entry?;
            let ty = entry.file_type()?;
            let to = dst.join(entry.file_name());
            if ty.is_dir() {
                copy_dir_all(&entry.path(), &to)?;
            } else {
                fs::copy(entry.path(), to)?;
            }
        }
        Ok(())
    }

    copy_dir_all(&root.join("configuration"), &cfg_dir)?;
    copy_dir_all(&root.join("data"), &base_tmp.join("data"))?;
    copy_dir_all(&root.join("legacy"), &base_tmp.join("legacy"))?;
    let policy_text =
        fs::read_to_string(root.join("configuration/fixtures/valid-backtest-policy.json"))?;
    let modified = policy_text.replacen(
        "\"binomial_ci_alpha\": 0.05",
        "\"binomial_ci_alpha\": 0.1",
        1,
    );
    assert!(
        modified.contains("\"binomial_ci_alpha\": 0.1"),
        "expected fixture replacement for binomial_ci_alpha"
    );
    let custom_policy_rel = "configuration/unequal-alpha-policy.json";
    fs::write(base_tmp.join(custom_policy_rel), modified)?;

    let out_dir = base_tmp.join("out");
    let mut stdout = Vec::new();
    run_cli_with_writer(
        &[
            String::from("backtest"),
            String::from("--repo-root"),
            base_tmp.to_str().ok_or("utf8")?.to_owned(),
            String::from("--backtest-policy"),
            String::from(custom_policy_rel),
            String::from("--threads"),
            String::from("1"),
            String::from("--paths"),
            String::from("4"),
            String::from("--ablation-paths"),
            String::from("4"),
            String::from("--output-dir"),
            out_dir.to_str().ok_or("utf8")?.to_owned(),
        ],
        &mut stdout,
    )?;

    let sc_wire = parse_wire_json_bytes(&fs::read(out_dir.join("table3-scorecard.json"))?, 32)?;
    let r11 = sc_wire.as_object()?["rows"].as_object()?["row11_pool_concentration_and_bip110"]
        .as_object()?;
    let bin_lvl = match &r11["binomial_confidence_level"] {
        powsec_core::wire_json::WireJsonValue::Number(
            powsec_core::wire_json::WireJsonNumber::Float { value, .. },
        ) => *value,
        other => panic!("unexpected binomial_confidence_level: {other:?}"),
    };
    let bs_lvl = match &r11["bootstrap_confidence_level"] {
        powsec_core::wire_json::WireJsonValue::Number(
            powsec_core::wire_json::WireJsonNumber::Float { value, .. },
        ) => *value,
        other => panic!("unexpected bootstrap_confidence_level: {other:?}"),
    };
    assert!(
        (bin_lvl - 0.90).abs() < 1e-12,
        "expected 0.90, got {bin_lvl}"
    );
    assert!((bs_lvl - 0.95).abs() < 1e-12, "expected 0.95, got {bs_lvl}");
    if let Some(w0) = r11["bip110_windows"].as_array()?.first() {
        let cp_lvl = match &w0.as_object()?["clopper_pearson_confidence_level"] {
            powsec_core::wire_json::WireJsonValue::Number(
                powsec_core::wire_json::WireJsonNumber::Float { value, .. },
            ) => *value,
            other => panic!("unexpected clopper_pearson_confidence_level: {other:?}"),
        };
        assert!(
            (cp_lvl - 0.90).abs() < 1e-12,
            "expected Clopper-Pearson level 0.90, got {cp_lvl}"
        );
    }

    let sc_csv = fs::read_to_string(out_dir.join("table3-scorecard.csv"))?;
    let mut saw_bip_row = false;
    let mut saw_sig_se = false;
    for line in sc_csv.lines().skip(1) {
        let cols: Vec<&str> = line.split(',').collect();
        if cols[0] == "R11"
            && cols[1].starts_with("bip110_epoch_")
            && cols[1].ends_with("_signaling")
        {
            saw_bip_row = true;
            assert_eq!(
                cols[24], "0.9",
                "CSV Clopper-Pearson confidence level must be 0.9"
            );
        }
        if cols[0] == "R11" && cols[1] == "focus_window_v2_signaling_bootstrap_se" {
            saw_sig_se = true;
            assert_eq!(cols[3], "stationary_bootstrap_mean_se");
            let obs_count: usize = cols[4].parse()?;
            assert_eq!(obs_count, 31, "August 1–31 must include both endpoints");
            assert_eq!(cols[19], "", "R11 share SE must not be placed in bs_mse_se");
            assert!(
                !cols[20].is_empty(),
                "R11 share SE must populate bs_mean_se"
            );
        }
    }
    assert!(
        saw_bip_row,
        "expected at least one R11 BIP-110 signaling row"
    );
    assert!(saw_sig_se, "expected R11 signaling bootstrap SE row");
    Ok(())
}

#[test]
fn backtest_cli_always_validates_ex_ante_scenario_rel_path_even_with_override()
-> Result<(), Box<dyn std::error::Error>> {
    let root = repo_root();
    let base_tmp =
        std::env::temp_dir().join(format!("powsec-cli-bad-exante-{}", std::process::id()));
    let _ = fs::remove_dir_all(&base_tmp);
    let cfg_dir = base_tmp.join("configuration");
    fs::create_dir_all(&cfg_dir)?;
    let policy_text = fs::read_to_string(root.join(DEFAULT_BACKTEST_POLICY_REL_PATH))?;
    let bad_policy = policy_text.replace(
        "configuration/ex-ante-bitcoin-20260217.json",
        "config/my bad scenario.json",
    );
    let bad_policy_path = cfg_dir.join("bad-backtest-policy.json");
    fs::write(&bad_policy_path, bad_policy)?;
    fs::copy(
        root.join("configuration/backtest-policy.schema.json"),
        cfg_dir.join("backtest-policy.schema.json"),
    )?;
    fs::copy(
        root.join("configuration/cli-runtime-policy.json"),
        cfg_dir.join("cli-runtime-policy.json"),
    )?;
    fs::copy(
        root.join("configuration/cli-runtime-policy.schema.json"),
        cfg_dir.join("cli-runtime-policy.schema.json"),
    )?;

    let mut out = Vec::new();
    let res = run_cli_with_writer(
        &[
            String::from("backtest"),
            String::from("--repo-root"),
            base_tmp.to_str().ok_or("utf8")?.to_owned(),
            String::from("--backtest-policy"),
            String::from("configuration/bad-backtest-policy.json"),
            String::from("--scenario"),
            String::from("configuration/ex-ante-bitcoin-20260217.json"),
            String::from("--output-dir"),
            base_tmp.join("out").to_str().ok_or("utf8")?.to_owned(),
        ],
        &mut out,
    );
    assert!(
        matches!(res, Err(CliError::InvalidBacktestPolicy { .. })),
        "expected InvalidBacktestPolicy even when --scenario overrides ex_ante_scenario_rel_path, got {res:?}"
    );
    let _ = fs::remove_dir_all(&base_tmp);
    Ok(())
}

#[test]
fn backtest_cli_rejects_enotdir_terminal_syntax_and_unicode_aliases_before_execution()
-> Result<(), Box<dyn std::error::Error>> {
    let root = repo_root();
    let base_tmp =
        std::env::temp_dir().join(format!("powsec-cli-rem4-preflight-{}", std::process::id()));
    let _ = fs::remove_dir_all(&base_tmp);
    fs::create_dir_all(&base_tmp)?;

    let regular = base_tmp.join("regular");
    fs::write(&regular, b"regular-file")?;
    let victim = base_tmp.join("victim");
    fs::write(&victim, b"scratch sentinel")?;
    let copy_sentinel = base_tmp.join("copy.json");
    fs::write(&copy_sentinel, b"keep-sentinel")?;
    let dir_a = base_tmp.join("A");
    let dir_b_child = base_tmp.join("B").join("child");
    fs::create_dir_all(&dir_a)?;
    fs::create_dir_all(&dir_b_child)?;
    #[cfg(unix)]
    let (
        via_link_out,
        terminal_victim_dot_link,
        chained_victim_dot_link,
        badslash_absent_link,
        baddot_absent_link,
        plain_victim_link,
        inter_victim_dot_dir,
    ) = {
        let link = dir_a.join("link");
        std::os::unix::fs::symlink(&dir_b_child, &link)?;
        let term = base_tmp.join("terminal_victim_dot");
        std::os::unix::fs::symlink("victim/.", &term)?;
        let chain = base_tmp.join("chain_victim_dot");
        std::os::unix::fs::symlink("terminal_victim_dot", &chain)?;
        let badslash = base_tmp.join("badslash_absent");
        std::os::unix::fs::symlink("absent_copy.json/", &badslash)?;
        let baddot = base_tmp.join("baddot_absent");
        std::os::unix::fs::symlink("absent_copy.json/.", &baddot)?;
        let plain_link = base_tmp.join("plain_victim_link");
        std::os::unix::fs::symlink("victim", &plain_link)?;
        (
            link.join("..").join("out"),
            Some(term),
            Some(chain),
            Some(badslash),
            Some(baddot),
            Some(plain_link),
            Some(base_tmp.join("terminal_victim_dot").join("out")),
        )
    };
    #[cfg(not(unix))]
    let (
        via_link_out,
        terminal_victim_dot_link,
        chained_victim_dot_link,
        badslash_absent_link,
        baddot_absent_link,
        plain_victim_link,
        inter_victim_dot_dir,
    ): (
        PathBuf,
        Option<PathBuf>,
        Option<PathBuf>,
        Option<PathBuf>,
        Option<PathBuf>,
        Option<PathBuf>,
        Option<PathBuf>,
    ) = (
        base_tmp.join("B").join("out"),
        None,
        None,
        None,
        None,
        None,
        None,
    );

    let b_out = base_tmp.join("B").join("out");
    let out_plain = base_tmp.join("out");
    let nfc_dir = base_tmp.join("café");
    let nfd_dir = base_tmp.join("cafe\u{0301}");
    let nfd_upper_dir = base_tmp.join("CAFE\u{0301}");

    let root_s = root.to_str().ok_or("utf8")?;
    let cases: Vec<(&str, String, Option<String>)> = vec![
        (
            "enotdir --output regular/../copy.json",
            via_link_out.to_str().ok_or("utf8")?.to_owned(),
            Some(
                regular
                    .join("..")
                    .join("copy.json")
                    .to_str()
                    .ok_or("utf8")?
                    .to_owned(),
            ),
        ),
        (
            "enotdir --output-dir regular/../out",
            regular
                .join("..")
                .join("out")
                .to_str()
                .ok_or("utf8")?
                .to_owned(),
            None,
        ),
        (
            "trailing dot --output-dir out/.",
            format!("{}/.", out_plain.to_str().ok_or("utf8")?),
            None,
        ),
        (
            "trailing slash --output copy.json/",
            via_link_out.to_str().ok_or("utf8")?.to_owned(),
            Some(format!("{}/", copy_sentinel.to_str().ok_or("utf8")?)),
        ),
        (
            "trailing dot --output copy.json/.",
            via_link_out.to_str().ok_or("utf8")?.to_owned(),
            Some(format!("{}/.", copy_sentinel.to_str().ok_or("utf8")?)),
        ),
        (
            "first-install NFC vs NFD reserved artifact",
            nfc_dir.to_str().ok_or("utf8")?.to_owned(),
            Some(
                nfd_dir
                    .join("table3-scorecard.json")
                    .to_str()
                    .ok_or("utf8")?
                    .to_owned(),
            ),
        ),
        (
            "first-install NFC vs uppercase NFD reserved artifact",
            nfc_dir.to_str().ok_or("utf8")?.to_owned(),
            Some(
                nfd_upper_dir
                    .join("TABLE3-SCORECARD.JSON")
                    .to_str()
                    .ok_or("utf8")?
                    .to_owned(),
            ),
        ),
        (
            "first-install NFC vs NFD direct dir collision",
            nfc_dir.to_str().ok_or("utf8")?.to_owned(),
            Some(nfd_dir.to_str().ok_or("utf8")?.to_owned()),
        ),
    ];
    let mut cases = cases;
    for (label, link_opt) in [
        ("terminal symlink -> victim/.", &terminal_victim_dot_link),
        (
            "chained symlink -> terminal -> victim/.",
            &chained_victim_dot_link,
        ),
        (
            "terminal symlink -> absent_copy.json/",
            &badslash_absent_link,
        ),
        (
            "terminal symlink -> absent_copy.json/.",
            &baddot_absent_link,
        ),
        ("terminal symlink -> victim", &plain_victim_link),
    ] {
        if let Some(p) = link_opt {
            cases.push((
                label,
                via_link_out.to_str().ok_or("utf8")?.to_owned(),
                Some(p.to_str().ok_or("utf8")?.to_owned()),
            ));
        }
    }
    if let Some(p) = &inter_victim_dot_dir {
        cases.push((
            "intermediate symlink -> victim/. on --output-dir",
            p.to_str().ok_or("utf8")?.to_owned(),
            None,
        ));
    }

    // Intentionally missing scenario ensures every case fails at preflight BEFORE scenario loading.
    for (label, out_dir_s, out_file_opt) in cases {
        let mut args = vec![
            String::from("backtest"),
            String::from("--repo-root"),
            String::from(root_s),
            String::from("--scenario"),
            String::from("configuration/does-not-exist.json"),
            String::from("--output-dir"),
            out_dir_s,
        ];
        if let Some(f) = out_file_opt {
            args.push(String::from("--output"));
            args.push(f);
        }
        let mut stdout = Vec::new();
        let res = run_cli_with_writer(&args, &mut stdout);
        assert!(
            matches!(res, Err(CliError::Usage { .. })),
            "{label}: expected preflight CliError::Usage before scenario load, got {res:?}"
        );
    }

    assert_eq!(fs::read(&copy_sentinel)?, b"keep-sentinel");
    assert_eq!(fs::read(&regular)?, b"regular-file");
    assert_eq!(fs::read(&victim)?, b"scratch sentinel");
    assert!(
        !b_out.exists(),
        "bundle dir B/out must not have been created"
    );
    assert!(!out_plain.exists(), "dir out must not have been created");
    assert!(
        fs::symlink_metadata(&nfc_dir).is_err(),
        "NFC dir must not have been created"
    );
    assert!(
        fs::symlink_metadata(&nfd_dir).is_err(),
        "NFD dir must not have been created"
    );
    assert!(
        fs::symlink_metadata(&nfd_upper_dir).is_err(),
        "uppercase NFD dir must not have been created"
    );
    for entry in fs::read_dir(&base_tmp)? {
        let name = entry?.file_name().to_string_lossy().into_owned();
        assert!(
            !name.starts_with(".powsec-alias-probe-"),
            "leftover alias probe directory `{name}`"
        );
    }

    let _ = fs::remove_dir_all(&base_tmp);
    Ok(())
}

#[cfg(unix)]
#[test]
fn cli_rejects_non_utf8_arguments_as_usage_errors() -> std::io::Result<()> {
    use std::ffi::OsString;
    use std::os::unix::ffi::OsStringExt;

    let output = Command::new(env!("CARGO_BIN_EXE_powsec-cli"))
        .arg(OsString::from_vec(vec![0xff]))
        .output()?;
    assert_eq!(output.status.code(), Some(2));
    assert!(output.stdout.is_empty());
    assert!(String::from_utf8_lossy(&output.stderr).contains("non-UTF-8"));
    Ok(())
}

#[test]
fn backtest_process_distinguishes_help_usage_and_policy_errors() -> std::io::Result<()> {
    let root = repo_root();
    let dir = std::env::temp_dir().join(format!("powsec-exit-{}", std::process::id()));
    fs::create_dir(&dir)?;
    let output = dir.join("out");
    let run = |args: &[&str]| {
        Command::new(env!("CARGO_BIN_EXE_powsec-cli"))
            .current_dir(&root)
            .arg("backtest")
            .arg("--output-dir")
            .arg(&output)
            .args(args)
            .output()
    };
    let help = run(&["--help"])?;
    assert_eq!(help.status.code(), Some(0));
    assert!(help.stderr.is_empty());
    assert!(String::from_utf8_lossy(&help.stdout).contains("--backtest-policy"));
    for (args, code, reason) in [
        (["--paths", "4294967296"], 2, "requires a u32"),
        (["--output-dir", "other"], 2, "duplicate option"),
        (["--threads", "-1"], 2, "non-negative integer"),
        (
            ["--backtest-policy", "../bad.json"],
            1,
            "Invalid backtest policy",
        ),
        (
            ["--backtest-policy", "configuration/not-present.json"],
            1,
            "failed reading backtest policy",
        ),
        (
            ["--policy", "configuration/not-present.json"],
            1,
            "Invalid CLI runtime policy",
        ),
    ] {
        let result = run(&args)?;
        assert_eq!(result.status.code(), Some(code), "{args:?}");
        assert!(result.stdout.is_empty());
        let err = String::from_utf8_lossy(&result.stderr);
        assert!(err.contains(reason), "{err}");
        assert!(!output.exists());
    }
    fs::remove_dir_all(dir)
}

#[test]
fn backtest_split_flags_preserve_equals_and_distinct_numeric_limits() -> Result<(), CliError> {
    let input = [
        "backtest",
        "--output-dir=bundle=one",
        "--output",
        "receipt=two.json",
        "--threads=0",
        "--paths=4294967295",
        "--ablation-paths=37",
    ]
    .map(String::from);
    assert!(
        matches!(parse_cli_args(&input)?, powsec_cli::CliCommand::Backtest {
        threads: Some(0), paths: Some(u32::MAX), ablation_paths: Some(37),
        output_dir, output_path: Some(path), ..
    } if output_dir == Path::new("bundle=one") && path == Path::new("receipt=two.json"))
    );
    for flag in ["--paths", "--ablation-paths"] {
        let args = [
            "backtest".into(),
            "--output-dir=b".into(),
            format!("{flag}=4294967296"),
        ];
        assert!(
            matches!(parse_cli_args(&args), Err(CliError::Usage { detail }) if detail.contains(flag) && detail.contains("u32"))
        );
    }
    Ok(())
}

#[test]
fn backtest_each_flag_rejects_empty_missing_and_mixed_syntax_duplicates() {
    for flag in [
        "--repo-root",
        "--policy",
        "--backtest-policy",
        "--scenario",
        "--threads",
        "--paths",
        "--ablation-paths",
        "--output-dir",
        "--output",
    ] {
        let mut args = vec![String::from("backtest")];
        if flag != "--output-dir" {
            args.push("--output-dir=bundle".into());
        }
        args.push(flag.into());
        let reject = |args: &[String], reason: &str| {
            assert!(
                matches!(parse_cli_args(args), Err(CliError::Usage { detail }) if detail.contains(flag) && detail.contains(reason)),
                "{args:?}"
            );
        };
        reject(&args, "requires a value");
        args.push(String::new());
        reject(&args, "cannot be empty");
        args.pop();
        args.extend(["7".into(), format!("{flag}=11")]);
        reject(&args, "duplicate");
    }
}

struct BacktestScratch(PathBuf);

impl BacktestScratch {
    fn new(label: &str) -> std::io::Result<Self> {
        let path = std::env::temp_dir().join(format!("powsec-{label}-{}", std::process::id()));
        fs::create_dir(&path)?;
        Ok(Self(path))
    }
}

impl Drop for BacktestScratch {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.0);
    }
}

#[test]
fn backtest_schema_bounds_reject_single_field_violations_at_load_time()
-> Result<(), Box<dyn std::error::Error>> {
    let tmp = BacktestScratch::new("policy-bounds")?;
    let schema = "configuration/backtest-policy.schema.json";
    fs::create_dir(tmp.0.join("configuration"))?;
    fs::copy(repo_root().join(schema), tmp.0.join(schema))?;
    let template =
        fs::read_to_string(repo_root().join("configuration/fixtures/valid-backtest-policy.json"))?;
    let check = |key: &str,
                 value: &str,
                 reason: Option<&str>|
     -> Result<(), Box<dyn std::error::Error>> {
        let prefix = format!("\"{key}\": ");
        let (head, rest) = template.split_once(&prefix).ok_or("missing field")?;
        let tail = &rest[rest.find([',', '\n']).ok_or("missing separator")?..];
        let text = format!("{head}{prefix}{value}{tail}");
        fs::write(tmp.0.join("policy.json"), text)?;
        let result = BacktestPolicy::load_from_repo(&tmp.0, "policy.json");
        if let Some(reason) = reason {
            assert!(
                matches!(result, Err(CliError::InvalidBacktestPolicy { ref detail, .. }) if detail.contains(key) && detail.contains(reason)),
                "{key}={value}: {result:?}"
            );
        } else {
            result?;
        }
        Ok(())
    };
    check(
        "bip110_lock_in_threshold_blocks",
        "52561",
        Some("exceeds maximum 52560"),
    )?;
    for (field, min, max) in [
        ("retarget_interval_blocks", 2, 100_000),
        ("default_hindcast_paths", 1, 100_000),
        ("default_ablation_paths", 1, 100_000),
        ("exit_cascade_window_days", 1, 366),
        ("composite_min_active_pillars_warning", 1, 3),
        ("binomial_max_trials", 1, 1_000_000),
        ("y_ticks", 2, 20),
    ] {
        check(field, &min.to_string(), None)?;
        check(field, &max.to_string(), None)?;
        check(field, &(min - 1).to_string(), Some("below minimum"))?;
        check(field, &(max + 1).to_string(), Some("exceeds maximum"))?;
    }
    for key in [
        "hashrate_retreat_phi_threshold",
        "daily_phi_dilation_warning_threshold",
        "binomial_confidence_alpha",
    ] {
        check(key, "0.0", Some("strictly above"))?;
        check(key, "1.0", Some("strictly below"))?;
        check(key, "0.9999999999999999", None)?;
    }
    for key in [
        "band_opacity",
        "highlight_opacity",
        "min_sub_marginal_fleet_share_warning",
    ] {
        check(key, "0.0", Some("strictly above"))?;
        check(key, "1.0", None)?;
        check(key, "1.0000000000000002", Some("exceeds maximum"))?;
    }
    check(
        "evaluation_as_of_utc",
        "\"2026-02-17T23:59:59Z\"",
        Some("strictly after"),
    )?;
    check("evaluation_as_of_utc", "\"2026-02-18T00:00:00Z\"", None)?;
    check("hindcast_end_date_utc", "\"2026-02-18\"", None)?;
    check(
        "hindcast_end_date_utc",
        "\"2026-02-17\"",
        Some("must not exceed"),
    )?;
    Ok(())
}

#[test]
fn bundle_verification_distinguishes_wrong_size_from_equal_size_substitution()
-> Result<(), Box<dyn std::error::Error>> {
    let tmp = BacktestScratch::new("bundle-check")?;
    let mut entries = Vec::new();
    for &file in backtest::BACKTEST_ARTIFACT_FILES {
        fs::write(tmp.0.join(file), b"abcde")?;
        entries.push(format!(
            r#"{{"file":"{file}","bytes":5,"sha256":"{}"}}"#,
            sha256_hex(b"abcde")
        ));
    }
    let manifest = tmp.0.join(backtest::BACKTEST_MANIFEST_FILE);
    let save = |rows: &[String]| {
        fs::write(
            &manifest,
            format!(r#"{{"artifacts":[{}]}}"#, rows.join(",")),
        )
    };
    save(&entries)?;
    backtest::verify_published_bundle(&tmp.0)?;
    let last = tmp.0.join(
        backtest::BACKTEST_ARTIFACT_FILES
            .last()
            .ok_or("empty inventory")?,
    );
    for (contents, reason) in [("abcd", "size"), ("abcdef", "size"), ("abcdf", "SHA-256")] {
        fs::write(&last, contents)?;
        assert!(
            matches!(backtest::verify_published_bundle(&tmp.0), Err(CliError::Backtest { detail }) if detail.contains(reason))
        );
    }
    fs::write(last, b"abcde")?;
    let n = entries.len();
    entries.push(entries[0].clone());
    for count in [n - 1, n + 1] {
        save(&entries[..count])?;
        assert!(
            matches!(backtest::verify_published_bundle(&tmp.0), Err(CliError::Backtest { detail }) if detail.contains("count mismatch"))
        );
    }
    Ok(())
}

#[test]
fn backtest_execution_policies_keep_distinct_defaults_overrides_and_boundaries()
-> Result<(), Box<dyn std::error::Error>> {
    use powsec_core::hindcast::HindcastSaleWindowSpec;
    let root = repo_root();
    let p = BacktestPolicy::load_from_repo(&root, DEFAULT_BACKTEST_POLICY_REL_PATH)?;
    let digest = sha256_hex(&fs::read(root.join(DEFAULT_BACKTEST_POLICY_REL_PATH))?);
    assert_eq!(p.policy_sha256, digest);
    let boundary = p.experiment_boundary("1".repeat(64), "2".repeat(64));
    assert_eq!(
        boundary.expected_calibration_manifest_sha256,
        "1".repeat(64)
    );
    assert_eq!(boundary.expected_evaluation_manifest_sha256, "2".repeat(64));
    assert_eq!(boundary.expected_origin_cutoff_utc, "2026-02-17T23:59:59Z");
    assert_eq!(boundary.expected_start_date_utc, "2026-02-18");
    assert_eq!(boundary.expected_end_date_utc, "2026-12-06");
    let windows = vec![HindcastSaleWindowSpec {
        entity_id: "mstr-strategy".into(),
        start_date_utc: "2026-06-29".into(),
        end_date_utc: "2026-06-30".into(),
    }];
    let h = p.hindcast_execution_policy(3, None, boundary.clone(), windows.clone());
    assert_eq!(h.override_paths, Some(256));
    assert_eq!(h.rayon_threads, 3);
    assert_eq!(h.policy_sha256.as_deref(), Some(digest.as_str()));
    assert_eq!(h.expected_experiment_boundary.as_ref(), Some(&boundary));
    assert_eq!(h.corporate_sale_windows, windows);
    assert_eq!(h.ai_pivot_cohort_indices, [1]);
    assert_eq!(h.pure_play_cohort_indices, [0, 2, 3]);
    assert_eq!(h.max_substeps_per_day, 24);
    assert_eq!(h.max_completed_epochs_per_path, 128);
    assert_eq!(h.max_retained_path_day_records, 200_000);
    assert_eq!(h.max_workspace_bytes, 268_435_456);
    assert_eq!(h.price_bin_grid_policy.lower_bound_usd, 20_000.0);
    assert_eq!(h.exit_cascade_window_days, 30);
    assert_eq!(
        p.hindcast_execution_policy(2, Some(7), boundary.clone(), vec![])
            .override_paths,
        Some(7)
    );
    let a = p.ablation_execution_policy(5, None);
    assert_eq!(a.rayon_threads, 5);
    assert_eq!(a.override_paths, Some(64));
    assert_eq!(a.override_max_steps, None);
    assert_eq!(a.policy_sha256.as_deref(), Some(digest.as_str()));
    assert_eq!(a.max_total_step_evaluations, 50_000_000);
    assert_eq!(a.max_workspace_bytes, 536_870_912);
    assert_eq!(a.continuous_daa_policy.adjustment_rate_per_day, 0.25);
    assert_eq!(
        p.ablation_execution_policy(2, Some(9)).override_paths,
        Some(9)
    );
    let ab = p.ablation_boundary_policy(boundary.clone());
    assert_eq!(ab.max_calibration_cutoff_utc, "2026-02-17T23:59:59Z");
    assert_eq!(ab.max_substeps_per_day, 24);
    assert_eq!(ab.expected_experiment_boundary, Some(boundary));
    Ok(())
}

#[test]
fn backtest_scoring_and_warning_projections_share_inputs_but_not_inference_settings()
-> Result<(), Box<dyn std::error::Error>> {
    let p = BacktestPolicy::load_from_repo(&repo_root(), DEFAULT_BACKTEST_POLICY_REL_PATH)?;
    let dp = powsec_core::dataset::DatasetVerificationPolicy {
        max_json_depth: 47,
        signaling_share_abs_tol: 1e-7,
    };
    let s = p.table3_scorecard_policy(dp);
    let w = p.early_warning_policy(dp);
    s.validate()?;
    w.validate()?;
    let replay = p.consensus_replay.to_policy(dp);
    assert_eq!(replay.dataset_policy, dp);
    assert_eq!(replay.pow_params.pow_limit_nbits, 0x1d00_ffff);
    assert_eq!(replay.pow_params.target_timespan_seconds, 1_209_600);
    assert_eq!(replay.bip110_params.version_top_bits_mask, 0xe000_0000);
    assert_eq!(replay.bip110_params.version_top_bits_expected, 0x2000_0000);
    assert_eq!(replay.bip110_params.signal_bit, 4);
    assert_eq!(s.consensus_replay_policy, replay);
    assert_eq!(w.consensus_replay_policy, replay);
    assert_eq!(s.evaluation_as_of_utc, "2026-12-06T23:59:59Z");
    assert_eq!(w.evaluation_as_of_utc, s.evaluation_as_of_utc);
    assert_eq!(w.cftc_cot_manifest_rel_path, s.cftc_cot_manifest_rel_path);
    assert_eq!(
        w.evaluation_manifest_rel_path,
        s.evaluation_manifest_rel_path
    );
    assert_eq!(s.legacy_policy.provenance_rel_path, "legacy/PROVENANCE.md");
    assert_eq!(
        s.treasury_entity_ciks,
        [("mstr-strategy".to_owned(), "0001050446".to_owned())]
    );
    assert_eq!(
        w.corporate_treasury_cik_by_entity_id,
        s.treasury_entity_ciks.into_iter().collect()
    );
    assert_eq!(s.hac_max_lag_daily, 14);
    assert_eq!(s.hac_max_lag_sessions, 10);
    assert_eq!(s.bootstrap_epochs.mean_block_length, 3);
    assert_eq!(s.bootstrap_cftc_weeks.mean_block_length, 4);
    assert_eq!(s.bootstrap_daily.replications, 1000);
    assert_eq!(s.binomial_ci_abs_tol, 1e-12);
    assert_eq!(w.binomial_ci_abs_tol, 1e-9);
    assert_eq!(w.newey_west_max_lag, 7);
    assert_eq!(w.stationary_bootstrap.mean_block_length, 7);
    assert_eq!(w.daily_dilation_forward_horizon_days, 14);
    assert_eq!(w.etf_acute_outflow_event_btc, 3000.0);
    assert_eq!(w.cme_acute_oi_unwind_btc, 2500.0);
    assert_eq!(w.composite_min_active_pillars_warning, 2);
    Ok(())
}

#[test]
fn backtest_policy_loader_attributes_missing_and_malformed_inputs_to_the_right_file()
-> Result<(), Box<dyn std::error::Error>> {
    let tmp = BacktestScratch::new("policy-wire")?;
    let schema = "configuration/backtest-policy.schema.json";
    let policy = "policy.json";
    let reject = |path: &str, reason: &str| {
        let result = BacktestPolicy::load_from_repo(&tmp.0, policy);
        assert!(
            matches!(&result,Err(CliError::InvalidBacktestPolicy{path:p,detail}) if p==path && !detail.is_empty() && detail.contains(reason)),
            "{result:?}"
        );
    };
    reject(schema, "failed reading backtest policy schema");
    fs::create_dir(tmp.0.join("configuration"))?;
    fs::write(tmp.0.join(schema), b"{")?;
    reject(schema, "");
    let schema_text = fs::read_to_string(repo_root().join(schema))?;
    fs::write(tmp.0.join(schema), &schema_text)?;
    reject(policy, "failed reading backtest policy:");
    fs::write(tmp.0.join(policy), br#"{"policy_id":1,"policy_id":2}"#)?;
    reject(policy, "Duplicate JSON object member name `policy_id`");
    // Even a matching schema constant cannot enable an unsupported ablation design.
    let template = fs::read_to_string(repo_root().join(DEFAULT_BACKTEST_POLICY_REL_PATH))?;
    fs::write(
        tmp.0.join(schema),
        schema_text.replace("full_factorial_32", "reduced"),
    )?;
    fs::write(
        tmp.0.join(policy),
        template.replace("full_factorial_32", "reduced"),
    )?;
    reject(policy, "unsupported `ablation.design_mode`");
    Ok(())
}

#[test]
fn backtest_policy_path_grammar_checks_each_suffix_stem_and_segment()
-> Result<(), Box<dyn std::error::Error>> {
    let tmp = BacktestScratch::new("policy-paths")?;
    let schema = "configuration/backtest-policy.schema.json";
    fs::create_dir(tmp.0.join("configuration"))?;
    fs::copy(repo_root().join(schema), tmp.0.join(schema))?;
    let template = fs::read_to_string(repo_root().join(DEFAULT_BACKTEST_POLICY_REL_PATH))?;
    let load = |path: &str| -> Result<BacktestPolicy, Box<dyn std::error::Error>> {
        let text = template.replace("configuration/ex-ante-bitcoin-20260217.json", path);
        fs::write(tmp.0.join("policy.json"), text)?;
        Ok(BacktestPolicy::load_from_repo(&tmp.0, "policy.json")?)
    };
    for path in [
        "abc.json",
        "0-x.json",
        "a/b_c-d.2.json",
        &format!("{}.json", "a".repeat(128)),
    ] {
        assert_eq!(load(path)?.ex_ante_scenario_rel_path, path);
    }
    for path in [
        "ab.json",
        "abc.JSON",
        "abc.md",
        "Abc.json",
        "abc/Def.json",
        "abc/.json",
        "abc//def.json",
        "abc/./def.json",
        "abc/../def.json",
        "abc..def.json",
        "abc+def.json",
        "abc/é.json",
        &format!("{}.json", "a".repeat(129)),
    ] {
        let result = load(path);
        assert!(
            matches!(result,Err(ref err) if err.to_string().contains("ex_ante_scenario_rel_path")),
            "{path}: {result:?}"
        );
    }
    Ok(())
}

#[test]
fn backtest_cli_reports_destination_errors_before_reading_any_policy()
-> Result<(), Box<dyn std::error::Error>> {
    let tmp = BacktestScratch::new("output-preflight")?;
    let run = |dir: &Path, file: Option<&Path>| {
        let mut args = vec![
            "backtest".into(),
            format!("--repo-root={}", tmp.0.display()),
            format!("--output-dir={}", dir.display()),
        ];
        if let Some(path) = file {
            args.push(format!("--output={}", path.display()));
        }
        let mut stdout = Vec::new();
        let result = run_cli_with_writer(&args, &mut stdout);
        assert!(stdout.is_empty());
        result
    };
    let bundle = tmp.0.join("bundle");
    let regular = tmp.0.join("regular");
    fs::write(&regular, "untouched")?;
    for (path, reason) in [
        (tmp.0.join("missing/child"), "does not exist"),
        (regular.clone(), "exists and is not a directory"),
        (tmp.0.clone(), "non-empty directory"),
        (std::env::current_dir()?, "current working directory"),
    ] {
        let result = run(&path, None);
        assert!(
            matches!(&result,Err(CliError::OutputIo{detail,..}) if detail.contains(reason)),
            "{result:?}"
        );
    }
    assert!(
        matches!(run(&bundle,Some(&tmp.0)),Err(CliError::Usage{detail}) if detail.contains("resolves to an existing directory"))
    );
    assert!(
        matches!(run(&tmp.0.join("missing/../bundle"),None),Err(CliError::Usage{detail}) if detail.contains("non-existent path component"))
    );
    assert!(
        matches!(reject_backtest_output_collision(Path::new(""),&regular),Err(CliError::Usage{detail}) if detail=="path must not be empty")
    );
    assert!(matches!(
        reject_backtest_output_collision(
            Path::new("bundle"),
            Path::new("./bundle/table3-scorecard.json")
        ),
        Err(CliError::Usage { .. })
    ));
    assert!(!bundle.exists());
    assert_eq!(fs::read_to_string(regular)?, "untouched");
    assert_eq!(fs::read_dir(&tmp.0)?.count(), 1);
    Ok(())
}

#[cfg(unix)]
#[test]
fn backtest_output_rejects_cyclic_links_and_missing_directory_targets()
-> Result<(), Box<dyn std::error::Error>> {
    use std::os::unix::fs::symlink;
    let tmp = BacktestScratch::new("link-preflight")?;
    symlink("second", tmp.0.join("first"))?;
    symlink("first", tmp.0.join("second"))?;
    symlink("missing/.", tmp.0.join("dangling"))?;
    for (name, reason) in [
        ("first", "exceeded symlink resolution limit (32)"),
        ("dangling", "requires an existing directory"),
    ] {
        let result = reject_backtest_output_collision(
            &tmp.0.join("bundle"),
            &tmp.0.join(name).join("receipt.json"),
        );
        assert!(
            matches!(&result,Err(CliError::Usage{detail}) if detail.contains(reason)),
            "{result:?}"
        );
    }
    assert!(!tmp.0.join("missing").exists());
    Ok(())
}

#[test]
fn cli_coupled_nn_emits_deterministic_wave2_receipt_with_footprint_and_ap()
-> Result<(), Box<dyn std::error::Error>> {
    let root = repo_root();
    let cfg = root.join("configuration/fixtures/coupled-nn-small.json");
    let panel = root.join("configuration/fixtures/coupled-nn.csv");
    let mut out1 = Vec::new();
    let mut out2 = Vec::new();
    let args = [
        String::from("coupled-nn"),
        String::from("--config"),
        cfg.to_string_lossy().into_owned(),
        String::from("--panel"),
        panel.to_string_lossy().into_owned(),
    ];
    run_cli_with_writer(&args, &mut out1)?;
    run_cli_with_writer(&args, &mut out2)?;
    assert_eq!(out1, out2);
    let parsed = parse_wire_json_bytes(&out1, 16)?;
    let obj = parsed.as_object()?;
    assert_eq!(obj["propagation_mode"].as_str()?, "saturating_divisive");
    assert_eq!(obj["teacher_mode"].as_str()?, "single_day");
    assert_eq!(obj["nn2_inputs"].as_u64_exact()?, 17);
    let fp = obj["memory_footprint"].as_object()?;
    assert_eq!(fp["l2_cache_budget_bytes"].as_u64_exact()?, 16_777_216);
    assert_eq!(
        fp["nn1"].as_object()?["bytes_per_sparse_synapse_hot"].as_f64_finite()?,
        6.0
    );
    let ap1 = obj["almeida_pineda"].as_object()?["nn1"].as_object()?;
    assert!(ap1["samples"].as_u64_exact()? > 0);
    Ok(())
}
