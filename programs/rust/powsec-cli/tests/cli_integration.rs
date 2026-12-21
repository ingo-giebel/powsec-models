// Contract source: concept/CONCEPT.md
//! End-to-end CLI binary and library integration tests for `powsec-cli` (Gate `M2.4`).

use std::fs;
use std::path::PathBuf;
use std::process::Command;

use powsec_cli::{
    BacktestPolicy, CliRuntimePolicy, DEFAULT_BACKTEST_POLICY_REL_PATH, DEFAULT_POLICY_REL_PATH,
    parse_cli_args, run_cli_with_writer,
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

    let mut manifest_t2 = Vec::new();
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
        ],
        &mut manifest_t2,
    )?;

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
        "early-warning-indicators.json",
        "early-warning-indicators.csv",
        "hindcast-daily-summary.csv",
        "fig1-hindcast-trajectories.svg",
        "fig2-table3-scorecard-comparison.svg",
        "fig3-engine-shapley-attribution.svg",
        "fig4-early-warning-timeline.svg",
    ];
    for file in expected_files {
        let b1 = fs::read(out_t1.join(file))?;
        let b2 = fs::read(out_t2.join(file))?;
        assert_eq!(b1, b2, "artifact {file} differed between --threads 1 and 2");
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

    let _ = fs::remove_dir_all(&base_tmp);
    Ok(())
}
