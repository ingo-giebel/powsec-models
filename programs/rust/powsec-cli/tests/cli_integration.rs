// Contract source: concept/CONCEPT.md
//! End-to-end CLI binary and library integration tests for `powsec-cli` (Gate `M2.4`).

use std::fs;
use std::path::PathBuf;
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
    assert_eq!(r10["miner_curve_contrasts"].as_array()?.len(), 6);
    assert!(!r10["period_evaluations"].as_array()?.is_empty());
    let r11 = sc_rows["row11_pool_concentration_and_bip110"].as_object()?;
    let r11_focus = r11["focus_window_daily"].as_object()?;
    assert!(r11_focus.contains_key("hhi_entity_ub"));
    assert!(r11_focus.contains_key("hhi_entity_lb_bootstrap_ci"));
    assert!(r11.contains_key("empirical_focus_perturbation_match"));
    assert!(r11.contains_key("v2_initial_perturbation_match"));
    assert!(r11.contains_key("focus_window_v2_signaling_bootstrap_se"));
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
    assert!(sc_csv.contains("ci_confidence_level"));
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
    assert!(ew_csv.contains("p3_active"));
    assert!(ew_csv.contains("\r\nforward_horizon_predictive,"));
    assert!(ew_csv.contains("\r\ntreasury_entity_summary,"));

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
        let rel_alias = out_dir.join("sub").join("..").join(reserved);
        assert!(
            matches!(
                reject_backtest_output_collision(&out_dir, &rel_alias),
                Err(CliError::Usage { .. })
            ),
            "expected relative-alias collision error for {reserved}"
        );
    }
    // Distinct path outside reserved filenames is permitted.
    assert!(reject_backtest_output_collision(&out_dir, &out_dir.join("copy.json")).is_ok());

    // P2-1: directory at second artifact blocks publication without mutating file #1 or prior manifest.
    let gen1_payloads: Vec<(&str, &[u8])> = backtest::BACKTEST_ARTIFACT_FILES
        .iter()
        .map(|&f| (f, b"gen1" as &[u8]))
        .collect();
    backtest::publish_backtest_bundle_atomic(&out_dir, &gen1_payloads, "{\"gen\":1}\n")?;
    assert_eq!(
        fs::read_to_string(out_dir.join("backtest-manifest.json"))?,
        "{\"gen\":1}\n"
    );

    let conflict_dir = base_tmp.join("conflict");
    fs::create_dir_all(&conflict_dir)?;
    fs::write(conflict_dir.join("table3-scorecard.json"), b"old1")?;
    fs::write(
        conflict_dir.join("backtest-manifest.json"),
        b"{\"old\":true}\n",
    )?;
    fs::create_dir(conflict_dir.join("table3-scorecard.csv"))?;
    let gen2_payloads: Vec<(&str, &[u8])> = backtest::BACKTEST_ARTIFACT_FILES
        .iter()
        .map(|&f| (f, b"gen2" as &[u8]))
        .collect();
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

    // Concurrent publication produces a complete generation with zero leftover staging dirs.
    let conc_dir = base_tmp.join("concurrent");
    std::thread::scope(|s| {
        for g in 0..4_u8 {
            let dir_ref = &conc_dir;
            s.spawn(move || {
                let body = format!("gen-{g}");
                let manifest = format!("{{\"gen\":{g}}}\n");
                let payloads: Vec<(&str, &[u8])> = backtest::BACKTEST_ARTIFACT_FILES
                    .iter()
                    .map(|&f| (f, body.as_bytes()))
                    .collect();
                backtest::publish_backtest_bundle_atomic(dir_ref, &payloads, &manifest)
                    .expect("concurrent publish");
            });
        }
    });
    assert!(conc_dir.join("backtest-manifest.json").is_file());
    for entry in fs::read_dir(&conc_dir)? {
        let name = entry?.file_name().to_string_lossy().into_owned();
        assert!(
            !name.starts_with(".powsec-staging-"),
            "leftover staging dir {name}"
        );
    }

    let _ = fs::remove_dir_all(&base_tmp);
    Ok(())
}

#[test]
fn public_svg_renderer_rejects_invalid_palette_color_and_geometry()
-> Result<(), Box<dyn std::error::Error>> {
    let root = repo_root();
    let policy = BacktestPolicy::load_from_repo(&root, DEFAULT_BACKTEST_POLICY_REL_PATH)?;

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
    let hc_pol = policy.hindcast_execution_policy(1, Some(1), boundary, Vec::new());
    let sched = powsec_core::hindcast::load_verified_regime2_conditioning_schedule(
        &root,
        &policy.evaluation_manifest_rel_path,
        &dataset_policy,
        &policy.origin_cutoff_utc,
        &policy.hindcast_end_date_utc,
    )?;
    let hc = powsec_core::hindcast::execute_regime2_hindcast(&scenario, &sched, &hc_pol)?;

    let err = backtest_svg::render_fig1_hindcast_trajectories(&pts, &hc, &bad_color_policy);
    assert!(
        matches!(err, Err(CliError::InvalidRuntimePolicy { .. })),
        "expected InvalidRuntimePolicy for injected color, got {err:?}"
    );

    // P2-7: invalid geometry (negative plot width) rejected at public API boundary.
    let mut bad_geom_policy = policy.svg_render.clone();
    bad_geom_policy.width_px = 320.0;
    bad_geom_policy.margin_left_px = 200.0;
    bad_geom_policy.margin_right_px = 200.0;
    let geom_err = backtest_svg::render_fig1_hindcast_trajectories(&pts, &hc, &bad_geom_policy);
    assert!(
        matches!(geom_err, Err(CliError::InvalidRuntimePolicy { .. })),
        "expected InvalidRuntimePolicy for negative plot width, got {geom_err:?}"
    );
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
