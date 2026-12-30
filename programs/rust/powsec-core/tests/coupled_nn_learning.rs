// Contract source: research/round-20-coupled-rust/PLAN.txt
//! Independent arithmetic and train/test boundary checks for the coupled learner.
//! Set `POWSEC_ROUND20_PANELS` to the external output of `prepare_data20.py` to also
//! exercise both archived panels and all three seeds in the boundary test.

use powsec_core::cadence::parse_utc_civil_day;
use powsec_core::coupled_nn::{
    first_market_targets, run, run_with_architecture_snapshot, two_synapse_snapshots,
};
use powsec_core::sha256::sha256_hex;
use powsec_core::wire_json::parse_wire_json;
use std::fmt::Write;
use std::path::Path;

type Result<T> = std::result::Result<T, Box<dyn std::error::Error>>;
const SMALL: &str = include_str!("../../../../configuration/fixtures/coupled-nn-small.json");
const CSV: &str = include_str!("../../../../configuration/fixtures/coupled-nn.csv");
const POLICY: &str = include_str!("../../../../configuration/coupled-nn-policy.json");
const BOUNDARY: &str = "2019-12-31";
const END: &str = "2026-12-23";
const CUTOFFS: [&str; 2] = ["2021-12-31", "2022-12-30"];

fn weights(snapshot: &str) -> Result<[f32; 2]> {
    let graph = parse_wire_json(snapshot, 16)?;
    let edges = graph.as_object()?["synapses"].as_object()?;
    let single = |key: &str| -> Result<f32> {
        let edge = edges[key].as_object()?;
        assert_eq!(edge["count"].as_u64_exact()?, 1);
        Ok(edge["signed_weight_mean"].as_f64_finite()? as f32)
    };
    Ok([
        single("recurrent_hidden_to_hidden")?,
        single("readout_hidden_to_output")?,
    ])
}

#[test]
fn one_active_cell_updates_its_self_loop_and_readout_exactly() -> Result<()> {
    // One unnormalized tick from rest: activity = bias = 1. No random quantity
    // enters the update except the three known seed-01, network-1, fold-0 draws.
    let cfg = SMALL
        .replace("saturating_divisive", "unnormalized")
        .replace(
            "\"min_propagation_ticks\": 2",
            "\"min_propagation_ticks\": 1",
        )
        .replace(
            "\"max_propagation_ticks\": 24",
            "\"max_propagation_ticks\": 1",
        )
        .replace("\"leak_alpha\": 0.7", "\"leak_alpha\": 1")
        .replace("\"initial_bias\": 0.01", "\"initial_bias\": 1")
        .replace(
            "\"initial_weight_scale\": 0.025",
            "\"initial_weight_scale\": 1",
        )
        .replace("\"feedback_scale\": 0.02", "\"feedback_scale\": 1")
        .replace("\"weight_decay\": 0.0005", "\"weight_decay\": 0.125")
        .replace(
            "\"nn1_learning_rate\": 0.004",
            "\"nn1_learning_rate\": 0.25",
        );
    let [before, after] = two_synapse_snapshots(&cfg, 0.5)?;
    let [w, v, b] = [-6_026_189.0_f32, 2_895_026.0, -249_073.0].map(|n| n / 8_388_608.0);
    assert_eq!(weights(&before)?, [w, v]);
    // Target minus prediction is 1/2. Feedback applies only to the loop;
    // decay subtracts w/8. The direct readout gains (1/4)(1/2) = 1/8.
    let delta = (b / 2.0 - w / 8.0) / 4.0;
    let learned = weights(&after)?;
    assert_eq!(learned, [w + delta, v + 0.125]);
    assert_ne!(learned[0], w - delta, "reversed feedback update");
    assert_ne!(learned[0], w, "no learning");
    Ok(())
}

#[test]
fn nn1_targets_include_relative_log_returns_net_winner_and_dispersion() -> Result<()> {
    // First holdout: BTC falls 107 -> 102; MSCI rises 200 -> 201; bills stay flat.
    // NN1 predicts centered intraday logs, not portfolio drawdown (an NN2 input).
    let btc = (102.0_f64 / 107.0).ln();
    let msci = (201.0_f64 / 200.0).ln();
    let mean = (btc + msci) / 3.0;
    let [x, y, z] = [btc - mean, msci - mean, -mean].map(|r| r as f32 * 20.0);
    // Selling bills costs 2 bp and buying MSCI costs 5 bp. Net gain clears 2 bp.
    let net = (msci + (0.9998_f64 * 0.9995).ln()) as f32 * 20.0;
    let spread = (x * x + y * y + z * z).sqrt();
    assert_eq!(
        first_market_targets(SMALL, CSV)?,
        [x, y, z, net, 0.0, net, 0.0, spread]
    );
    Ok(())
}

fn synthetic_panel() -> Result<String> {
    let mut panel = format!("{}\n", CSV.lines().next().ok_or("missing header")?);
    // Four warmup rows, a sparse five-year training panel, and holdout endpoints.
    let dates = [
        "2014-12-24",
        "2014-12-26",
        "2014-12-29",
        "2014-12-31",
        "2015-01-02",
        "2015-12-31",
        "2016-01-04",
        "2016-12-30",
        "2017-01-03",
        "2017-12-29",
        "2018-01-02",
        "2018-12-31",
        "2019-01-02",
        BOUNDARY,
        "2020-01-02",
        "2020-01-03",
        "2020-01-06",
        "2021-12-31",
        "2022-12-30",
        END,
    ];
    for (i, date) in dates.iter().enumerate() {
        let t = parse_utc_civil_day(date).ok_or("invalid date")? * 86400;
        let close = 100 + i;
        writeln!(
            panel,
            "{date},{t},{},{},{},100,{close},100,120,99,10,200,201,200,203,199,50,100,100,100,100,100,20,{i}",
            t + 1,
            t + 2,
            t + 3
        )?;
    }
    Ok(panel)
}

/// Factor applied after the cutoff to the value in column `index` (date excluded).
type Shock = fn(usize) -> f64;

fn hundredfold(_: usize) -> f64 {
    100.0
}

fn variants(panel: &str, cut: &str, shock: Shock) -> Result<(String, String)> {
    let (header, rows) = panel.split_once('\n').ok_or("missing rows")?;
    let mut prefix = format!("{header}\n");
    let mut corrupt = prefix.clone();
    for row in rows.lines() {
        let mut cols = row.split(',');
        let date = cols.next().ok_or("missing date")?;
        if date <= cut {
            writeln!(prefix, "{row}")?;
            writeln!(corrupt, "{row}")?;
        } else {
            corrupt.push_str(date);
            for (index, value) in cols.enumerate() {
                // Preserve clocks and missingness. Keep the first BTC fill fixed
                // so the 100x shock changes a label, not just the units of prices.
                if index < 4 || value.is_empty() || (date == "2020-01-02" && index == 4) {
                    write!(corrupt, ",{value}")?;
                } else {
                    write!(corrupt, ",{}", shock(index) * value.parse::<f64>()?)?;
                }
            }
            corrupt.push('\n');
        }
    }
    assert_ne!(corrupt, panel);
    Ok((prefix, corrupt))
}

fn pre_test(cfg: &str, panel: &str) -> Result<String> {
    let receipt = parse_wire_json(&run(cfg, panel)?, 32)?;
    let test = receipt.as_object()?["test"].as_object()?;
    let hash = test["model_state_sha256_pre_test"].as_str()?;
    assert_eq!(hash.len(), 64);
    Ok(hash.to_owned())
}

fn check_boundary(cfg: &str, panel: &str) -> Result<()> {
    let (mut prefix, corrupt) = variants(panel, BOUNDARY, hundredfold)?;
    assert!(!prefix.contains("2020-01-02,"));
    // The receipt API requires a nonempty test partition. Supply one constant
    // evaluation row independent of every holdout observation. The compared
    // digest is taken before test_walk processes this row or any online update.
    let width = prefix
        .lines()
        .next()
        .ok_or("missing header")?
        .split(',')
        .count();
    writeln!(
        prefix,
        "2020-01-02,1577923200,1577923201,1577923202,1577923203{}",
        ",1".repeat(width - 5)
    )?;
    let full = pre_test(cfg, panel)?;
    assert_eq!(pre_test(&cfg.replace(END, "2020-01-02"), &prefix)?, full);
    assert_eq!(pre_test(cfg, &corrupt)?, full);
    multi_cutoff_complete_daily_records(cfg, panel, &[hundredfold])
}

fn small_oof() -> String {
    SMALL
        .replace("2019-12-27", "2015-01-02")
        .replace("2020-01-07", END)
        .replace("\"oof_folds\": 0", "\"oof_folds\": 2")
        .replace("\"oof_embargo_sessions\": 0", "\"oof_embargo_sessions\": 1")
}

fn multi_cutoff_complete_daily_records(cfg: &str, panel: &str, shocks: &[Shock]) -> Result<()> {
    let full_val = parse_wire_json(&run(cfg, panel)?, 32)?;
    let full_obj = full_val.as_object()?;
    let full_pre_sha = full_obj["test"].as_object()?["model_state_sha256_pre_test"].as_str()?;
    let full_daily = full_obj["daily"].as_array()?;
    for cut in CUTOFFS {
        for &shock in shocks {
            let (prefix, corrupt) = variants(panel, cut, shock)?;
            let trunc_val = parse_wire_json(&run(&cfg.replace(END, cut), &prefix)?, 32)?;
            let corrupt_val = parse_wire_json(&run(cfg, &corrupt)?, 32)?;
            let trunc_obj = trunc_val.as_object()?;
            let corrupt_obj = corrupt_val.as_object()?;
            assert_eq!(
                trunc_obj["cycles"], full_obj["cycles"],
                "cycles diverged at {cut}"
            );
            assert_eq!(
                corrupt_obj["cycles"], full_obj["cycles"],
                "corrupt cycles diverged at {cut}"
            );
            assert_eq!(
                trunc_obj["test"].as_object()?["model_state_sha256_pre_test"].as_str()?,
                full_pre_sha,
                "trunc pre-test SHA-256 diverged at {cut}"
            );
            assert_eq!(
                corrupt_obj["test"].as_object()?["model_state_sha256_pre_test"].as_str()?,
                full_pre_sha,
                "corrupt pre-test SHA-256 diverged at {cut}"
            );
            let trunc_daily = trunc_obj["daily"].as_array()?;
            let corrupt_daily = corrupt_obj["daily"].as_array()?;
            assert!(!trunc_daily.is_empty() && trunc_daily.len() < full_daily.len());
            for i in 0..trunc_daily.len() {
                let rec = full_daily[i].as_object()?;
                for required_key in ["forecast", "policy", "target", "wealth", "mistake"] {
                    assert!(
                        rec.contains_key(required_key),
                        "missing daily record field {required_key} at {cut}[{i}]"
                    );
                }
                assert_eq!(
                    trunc_daily[i], full_daily[i],
                    "truncated daily record diverged at cutoff {cut} session {i}"
                );
                assert_eq!(
                    corrupt_daily[i], full_daily[i],
                    "post-cutoff corrupted daily record diverged at cutoff {cut} session {i}"
                );
            }
            assert_ne!(
                &corrupt_daily[trunc_daily.len()..],
                &full_daily[trunc_daily.len()..],
                "post-cutoff corruption did not change post-cutoff records after {cut}"
            );
        }
    }
    Ok(())
}

#[test]
fn pre_test_state_is_independent_of_every_holdout_observation() -> Result<()> {
    let panel = synthetic_panel()?;
    let cfg = small_oof();
    check_boundary(&cfg, &panel)?;
    if let Some(dir) = std::env::var_os("POWSEC_ROUND20_PANELS") {
        let results = parse_wire_json(
            include_str!("../../../../research/round-20-coupled-rust/results20.json"),
            32,
        )?;
        let hashes = results.as_object()?["sources"].as_object()?["panels_sha256"].as_object()?;
        for name in ["standard.csv", "proxy.csv"] {
            let panel = std::fs::read_to_string(Path::new(&dir).join(name))?;
            assert_eq!(sha256_hex(panel.as_bytes()), hashes[name].as_str()?);
            for seed in ["01", "02", "03"] {
                check_boundary(&POLICY.replace(&"01".repeat(32), &seed.repeat(32)), &panel)?;
            }
        }
    }
    Ok(())
}

#[test]
fn training_on_two_holdout_days_is_detected_only_at_the_2019_cut() -> Result<()> {
    let panel = synthetic_panel()?;
    let clean = small_oof();
    let leaked = clean
        .replace(BOUNDARY, "2020-01-03")
        .replace("2020-01-02", "2020-01-06");
    let state = pre_test(&leaked, &panel)?;
    let (prefix, corrupt) = variants(&panel, BOUNDARY, hundredfold)?;
    assert_ne!(state, pre_test(&clean, &panel)?);
    assert_ne!(state, pre_test(&leaked, &corrupt)?);
    assert!(run(&leaked, &prefix).is_err());
    for cut in CUTOFFS {
        let (prefix, corrupt) = variants(&panel, cut, hundredfold)?;
        assert_eq!(state, pre_test(&leaked.replace(END, cut), &prefix)?);
        assert_eq!(state, pre_test(&leaked, &corrupt)?);
    }
    Ok(())
}

fn state_digests(cfg: &str, panel: &str) -> Result<[String; 4]> {
    let receipt = parse_wire_json(&run(cfg, panel)?, 32)?;
    let obj = receipt.as_object()?;
    let cycles = obj["cycles"].as_array()?;
    let last_cycle = cycles.last().ok_or("missing cycle")?.as_object()?;
    let nn1_sha = last_cycle["nn1"].as_object()?["state_sha256"]
        .as_str()?
        .to_owned();
    let nn2_sha = last_cycle["nn2"].as_object()?["state_sha256"]
        .as_str()?
        .to_owned();
    let test = obj["test"].as_object()?;
    let pre_sha = test["model_state_sha256_pre_test"].as_str()?.to_owned();
    let post_sha = test["model_state_sha256_post_test"].as_str()?.to_owned();
    for digest in [&nn1_sha, &nn2_sha, &pre_sha, &post_sha] {
        assert_eq!(digest.len(), 64);
    }
    Ok([nn1_sha, nn2_sha, pre_sha, post_sha])
}

fn learnable_panel() -> Result<String> {
    let mut panel = format!("{}\n", CSV.lines().next().ok_or("missing header")?);
    let dates = [
        // 4 warmup sessions
        "2014-12-24",
        "2014-12-26",
        "2014-12-29",
        "2014-12-31",
        // 32 stationary training sessions across 2015..2019
        "2015-01-02",
        "2015-03-02",
        "2015-05-04",
        "2015-07-01",
        "2015-09-01",
        "2015-11-02",
        "2015-12-31",
        "2016-03-01",
        "2016-05-02",
        "2016-07-01",
        "2016-09-01",
        "2016-11-01",
        "2016-12-30",
        "2017-03-01",
        "2017-05-01",
        "2017-07-03",
        "2017-09-01",
        "2017-11-01",
        "2017-12-29",
        "2018-03-01",
        "2018-05-01",
        "2018-07-02",
        "2018-09-04",
        "2018-11-01",
        "2018-12-31",
        "2019-02-15",
        "2019-04-15",
        "2019-06-17",
        "2019-08-15",
        "2019-10-15",
        "2019-11-29",
        BOUNDARY,
        // 8 stationary evaluation sessions
        "2020-01-02",
        "2020-01-03",
        "2020-01-06",
        "2020-01-07",
        "2020-01-08",
        "2020-01-09",
        "2020-01-10",
        END,
    ];
    for (i, date) in dates.iter().enumerate() {
        let t = parse_utc_civil_day(date).ok_or("invalid date")? * 86400;
        let btc_m = 100.0 * 1.01_f64.powi(i as i32);
        let btc_e = btc_m * 1.08;
        let btc_h = btc_m * 1.09;
        let btc_l = btc_m * 0.99;
        writeln!(
            panel,
            "{date},{t},{},{},{},{btc_m:.6},{btc_e:.6},{btc_m:.6},{btc_h:.6},{btc_l:.6},10,200,200,200,201,199,50,100,100,100,100,100,20,1",
            t + 1,
            t + 2,
            t + 3
        )?;
    }
    Ok(panel)
}

fn first_day_utility_targets() -> [f32; 4] {
    // From initial uninvested state (weights = [0, 0, 0], default anchor hold_idx = 2 TBILL):
    // costs = [20 bps, 5 bps, 2 bps], intraday = [1.08, 1.0, 1.0], utility_scale = 20.
    let net_btc = 1.08_f64.ln() + (1.0 - 0.0020_f64).ln();
    let net_msci = (1.0 - 0.0005_f64).ln();
    let net_bil = (1.0 - 0.0002_f64).ln();
    [
        0.0,
        ((net_btc - net_bil) * 20.0) as f32,
        ((net_msci - net_bil) * 20.0) as f32,
        0.0,
    ]
}

fn mean_squared_error(
    targets: &[f32],
    preds: &[powsec_core::wire_json::WireJsonValue],
) -> Result<f64> {
    assert_eq!(targets.len(), preds.len());
    let mut sum = 0.0_f64;
    for (&t, pred) in targets.iter().zip(preds) {
        let d = f64::from(t) - pred.as_f64_finite()?;
        sum += d * d;
    }
    Ok(sum / targets.len() as f64)
}

fn eval_network_errors(cfg: &str, panel: &str) -> Result<(f64, f64)> {
    let target_nn1 = first_market_targets(cfg, panel)?;
    let target_nn2 = first_day_utility_targets();
    let receipt = parse_wire_json(&run(cfg, panel)?, 32)?;
    let first_day = receipt.as_object()?["daily"].as_array()?[0].as_object()?;
    let pred_nn1 = first_day["forecast"].as_array()?;
    let pred_nn2 = first_day["policy"].as_array()?;
    Ok((
        mean_squared_error(&target_nn1, pred_nn1)?,
        mean_squared_error(&target_nn2, pred_nn2)?,
    ))
}

#[test]
fn end_to_end_training_pins_default_and_static_reservoir_states_for_both_networks() -> Result<()> {
    let panel = synthetic_panel()?;
    let oof_default = small_oof();
    let oof_static =
        oof_default.replace("\"static_reservoir\": false", "\"static_reservoir\": true");
    let joint_static = SMALL.replace("\"static_reservoir\": false", "\"static_reservoir\": true");

    assert_eq!(
        state_digests(&oof_default, &panel)?,
        [
            "cd28cee96cae6006647152a90488600540c6183b39744d4f846d392bde9156e0",
            "8235902271e3222fb47075498b0a3ab249f3617290e56882442937b1a0a5b942",
            "e9e07cd79ae6200686c865269ee621467aee34a254dbd264b4228a5c7da7ce08",
            "bd37f45dd845ba52548dc72e1fb5bfc84d86d25f5d689382a584eca6f4556984",
        ]
    );
    assert_eq!(
        state_digests(&oof_static, &panel)?,
        [
            "fdf5fed4e0007ab9e8671e29d62ee2235f33f0d18b37c204c65973c0dd4e160b",
            "08643e5226170a4369a803cb91c7d3ec0b438d355081dea6c401c60687f13893",
            "8602241a64e0f4e267c0186a235b1a62bda81b96c3e918748ce9cbcd2d3998a0",
            "725ffe011d0a9d1ac19d1c0cf25e74c9956b91f58b558dd1574e71c6b5f169fc",
        ]
    );
    assert_eq!(
        state_digests(SMALL, CSV)?,
        [
            "a8bb031af84884b31eadc3e7f813f469249a5a18fcd5bb4f9df5cdd0d7e633a2",
            "cafb5548ba70d5248d98b98fab18e6d2252843504438578ed173fe8c40762eb2",
            "5ec9f23e4a0fe06e0ceee25d5d0ca9d7f8034ecb65f5b8803b6570fa426b7dde",
            "7442bea4929ea4dceef4fe03148904a3ebce033180f07ca18667539e63073dcc",
        ]
    );
    assert_eq!(
        state_digests(&joint_static, CSV)?,
        [
            "5dfa051ba5b3f87714c0274843589072990cfbfdfbf8e298517834525acf184e",
            "fada051a3c7a8d39dd7d8547bfc7a471fd3aaa8f4720fd972fca728dbf03f4a6",
            "b848402ddb1a7543b4b86e18ecd3cb37b4f117707b4e38b9d7c4ec7b7e2ef892",
            "b927111a37eb6ef4c7e3e007f6c36ed1e77c2a6b7f7be44329ec4a40c06096d1",
        ]
    );

    // Under static_reservoir, sparse input/recurrent weights remain exact invariants
    // across training and online test walks while linear readouts train on both networks.
    let (_, snap_raw) = run_with_architecture_snapshot(&oof_static, &panel)?;
    let snap = parse_wire_json(&snap_raw, 32)?;
    let obj = snap.as_object()?;
    for net in ["nn1", "nn2"] {
        let init_syn = obj["initial"].as_object()?[net].as_object()?["synapses"].as_object()?;
        let pre_syn =
            obj["trained_pre_test"].as_object()?[net].as_object()?["synapses"].as_object()?;
        let post_syn =
            obj["post_test_online"].as_object()?[net].as_object()?["synapses"].as_object()?;
        for sparse_group in ["input_to_hidden", "recurrent_hidden_to_hidden"] {
            assert_eq!(init_syn[sparse_group], pre_syn[sparse_group]);
            assert_eq!(init_syn[sparse_group], post_syn[sparse_group]);
        }
        assert_ne!(
            init_syn["readout_hidden_to_output"],
            pre_syn["readout_hidden_to_output"]
        );
    }
    Ok(())
}

#[test]
fn end_to_end_training_strictly_reduces_error_for_both_networks() -> Result<()> {
    let oof_default = small_oof();
    let oof_static =
        oof_default.replace("\"static_reservoir\": false", "\"static_reservoir\": true");
    let joint_default = oof_default
        .replace("\"oof_folds\": 2", "\"oof_folds\": 0")
        .replace("\"oof_embargo_sessions\": 1", "\"oof_embargo_sessions\": 0");
    let joint_static =
        joint_default.replace("\"static_reservoir\": false", "\"static_reservoir\": true");

    let lpanel = learnable_panel()?;
    for (label, base_cfg) in [
        ("oof_default", oof_default.as_str()),
        ("oof_static", oof_static.as_str()),
        ("joint_default", joint_default.as_str()),
        ("joint_static", joint_static.as_str()),
    ] {
        let frozen = base_cfg.replace(
            "\"online_test_learning_scale\": 0.1",
            "\"online_test_learning_scale\": 0.0",
        );
        let untrained = frozen
            .replace(
                "\"nn1_learning_rate\": 0.004",
                "\"nn1_learning_rate\": 1e-12",
            )
            .replace(
                "\"nn2_learning_rate\": 0.02",
                "\"nn2_learning_rate\": 1e-12",
            );
        let c1 = frozen.replace("\"train_cycles\": 2", "\"train_cycles\": 1");
        let c4 = frozen.replace("\"train_cycles\": 2", "\"train_cycles\": 4");
        let e0 = eval_network_errors(&untrained, &lpanel)?;
        let e1 = eval_network_errors(&c1, &lpanel)?;
        let e2 = eval_network_errors(&frozen, &lpanel)?;
        let e4 = eval_network_errors(&c4, &lpanel)?;
        assert!(
            e1.0 < e0.0 && e2.0 < e1.0 && e4.0 < e2.0,
            "{label} net1 (NN1) error did not strictly decrease: {e0:?} -> {e1:?} -> {e2:?} -> {e4:?}"
        );
        assert!(
            e1.1 < e0.1 && e2.1 < e1.1 && e4.1 < e2.1,
            "{label} net2 (NN2) error did not strictly decrease: {e0:?} -> {e1:?} -> {e2:?} -> {e4:?}"
        );
    }

    // Also verify online prequential updates in test_walk strictly reduce net1 forecast error.
    let online_cfg = oof_default
        .replace("\"train_cycles\": 2", "\"train_cycles\": 1")
        .replace(
            "\"online_feedback_mode\": \"relative_hold_regret\"",
            "\"online_feedback_mode\": \"loss_only\"",
        )
        .replace(
            "\"online_test_learning_scale\": 0.1",
            "\"online_test_learning_scale\": 0.5",
        );
    let target_nn1 = first_market_targets(&online_cfg, &lpanel)?;
    let online_rec = parse_wire_json(&run(&online_cfg, &lpanel)?, 32)?;
    let daily = online_rec.as_object()?["daily"].as_array()?;
    let day_nn1_mse = |idx: usize| -> Result<f64> {
        let pred = daily[idx].as_object()?["forecast"].as_array()?;
        mean_squared_error(&target_nn1, pred)
    };
    let start_mse = day_nn1_mse(0)?;
    let end_mse = day_nn1_mse(daily.len() - 1)?;
    assert!(
        end_mse < start_mse,
        "online test_walk net1 error did not strictly decrease: {start_mse} -> {end_mse}"
    );
    Ok(())
}

fn regime_panel() -> Result<String> {
    let mut panel = format!("{}\n", CSV.lines().next().ok_or("missing header")?);
    let dates = [
        // 4 warmup sessions
        "2014-12-24",
        "2014-12-26",
        "2014-12-29",
        "2014-12-31",
        // 32 training sessions across 2015..2019 with alternating asset winners & overnight gaps
        "2015-01-02",
        "2015-03-02",
        "2015-05-04",
        "2015-07-01",
        "2015-09-01",
        "2015-11-02",
        "2015-12-31",
        "2016-03-01",
        "2016-05-02",
        "2016-07-01",
        "2016-09-01",
        "2016-11-01",
        "2016-12-30",
        "2017-03-01",
        "2017-05-01",
        "2017-07-03",
        "2017-09-01",
        "2017-11-01",
        "2017-12-29",
        "2018-03-01",
        "2018-05-01",
        "2018-07-02",
        "2018-09-04",
        "2018-11-01",
        "2018-12-31",
        "2019-02-15",
        "2019-04-15",
        "2019-06-17",
        "2019-08-15",
        "2019-10-15",
        "2019-11-29",
        BOUNDARY,
        // 8 evaluation sessions
        "2020-01-02",
        "2020-01-03",
        "2020-01-06",
        "2020-01-07",
        "2020-01-08",
        "2020-01-09",
        "2020-01-10",
        END,
    ];
    let mut btc_prev_close = 100.0_f64;
    let mut msci_prev_close = 200.0_f64;
    for (i, date) in dates.iter().enumerate() {
        let t = parse_utc_civil_day(date).ok_or("invalid date")? * 86400;
        let (btc_on, btc_intra, msci_on, msci_intra, vix) = match i % 4 {
            0 => (1.02, 1.07, 0.99, 0.97, 16.0),
            1 => (1.01, 1.05, 1.00, 0.99, 18.0),
            2 => (0.98, 0.93, 1.01, 1.06, 26.0),
            _ => (0.97, 0.94, 0.99, 0.95, 34.0),
        };
        let btc_m = btc_prev_close * btc_on;
        let btc_e = btc_m * btc_intra;
        let btc_h = btc_m.max(btc_e) * 1.01;
        let btc_l = btc_m.min(btc_e) * 0.99;
        btc_prev_close = btc_e;

        let msci_m = msci_prev_close * msci_on;
        let msci_e = msci_m * msci_intra;
        let msci_h = msci_m.max(msci_e) * 1.005;
        let msci_l = msci_m.min(msci_e) * 0.995;
        msci_prev_close = msci_e;

        let bil_m = 100.0 + 0.02 * i as f64;
        let bil_e = bil_m * 1.0004;
        let vol = 10 + (i % 7) * 3;
        let macro_val = 1.0 + (i % 5) as f64 * 0.5;
        writeln!(
            panel,
            "{date},{t},{},{},{},{btc_m:.6},{btc_e:.6},{btc_m:.6},{btc_h:.6},{btc_l:.6},{vol},{msci_m:.6},{msci_e:.6},{msci_m:.6},{msci_h:.6},{msci_l:.6},50,{bil_m:.6},{bil_e:.6},{bil_m:.6},{bil_e:.6},{bil_m:.6},{vix},{macro_val}",
            t + 1,
            t + 2,
            t + 3
        )?;
    }
    Ok(panel)
}

#[test]
fn bellman_teacher_and_discount_pin_deterministic_states() -> Result<()> {
    let panel = regime_panel()?;
    let oof_single = small_oof();
    let oof_bellman = oof_single.replace(
        "\"teacher_mode\": \"single_day\"",
        "\"teacher_mode\": \"bellman_dp\"",
    );
    let joint_single = oof_single
        .replace("\"oof_folds\": 2", "\"oof_folds\": 0")
        .replace("\"oof_embargo_sessions\": 1", "\"oof_embargo_sessions\": 0");
    let joint_bellman = joint_single.replace(
        "\"teacher_mode\": \"single_day\"",
        "\"teacher_mode\": \"bellman_dp\"",
    );

    let d_oof_single = state_digests(&oof_single, &panel)?;
    let d_oof_bellman = state_digests(&oof_bellman, &panel)?;
    let d_joint_single = state_digests(&joint_single, &panel)?;
    let d_joint_bellman = state_digests(&joint_bellman, &panel)?;

    assert_eq!(
        d_oof_bellman,
        [
            "2adf38b4914dd629b0d3bdc7368338fa7c86287476b3a764b31e1481b311acb8",
            "8d643869032acbc82b42dcda7c60500bed075cecd89ee47ec96364d178dd9415",
            "6c956bcf118a4852e03c2883aa93fb66c8e77c4e984699251bfa8cf00b19af6b",
            "1ceb84d76de0cb2c780323ef3e4774b0131d7f1a668223ea24134a15b2f283e3",
        ]
    );
    assert_eq!(
        d_joint_bellman,
        [
            "68a5f5b6000cdfbeefc0fa70e1c6d8c7f806c07890402da1fcc317bf8ba19972",
            "4cb6e19660c44389e248f4edba4d16611cb5792cbde1f9f548a1ad9c2e0839d2",
            "0e4bc8388444c82161bca5e517ce0328c127f25c01718687502ecd33bf01e402",
            "98aebe5535a0985e89b28126ea30a7a81ab08196226e81453b1c239b9d29ded6",
        ]
    );

    // NN1 trains strictly on market forecast targets in OOF mode; NN2 trains on Bellman Q targets.
    assert_eq!(d_oof_bellman[0], d_oof_single[0]);
    for idx in 1..4 {
        assert_ne!(
            d_oof_bellman[idx], d_oof_single[idx],
            "OOF Bellman digest[{idx}] matched single_day"
        );
        assert_ne!(
            d_joint_bellman[idx], d_joint_single[idx],
            "Joint Bellman digest[{idx}] matched single_day"
        );
    }

    // Discount factor and multi-day horizon must both actively shape Bellman Q targets.
    for (label, mutated) in [
        (
            "oof_discount_0.5",
            oof_bellman.replace("\"bellman_discount\": 0.95", "\"bellman_discount\": 0.5"),
        ),
        (
            "oof_discount_1.0",
            oof_bellman.replace("\"bellman_discount\": 0.95", "\"bellman_discount\": 1.0"),
        ),
        (
            "oof_discount_0.0",
            oof_bellman.replace("\"bellman_discount\": 0.95", "\"bellman_discount\": 0.0"),
        ),
        (
            "oof_horizon_1",
            oof_bellman.replace(
                "\"bellman_horizon_sessions\": 5",
                "\"bellman_horizon_sessions\": 1",
            ),
        ),
        (
            "joint_discount_0.5",
            joint_bellman.replace("\"bellman_discount\": 0.95", "\"bellman_discount\": 0.5"),
        ),
        (
            "joint_horizon_1",
            joint_bellman.replace(
                "\"bellman_horizon_sessions\": 5",
                "\"bellman_horizon_sessions\": 1",
            ),
        ),
    ] {
        let base = if label.starts_with("oof_") {
            &d_oof_bellman
        } else {
            &d_joint_bellman
        };
        let d_mut = state_digests(&mutated, &panel)?;
        assert_ne!(
            d_mut[1], base[1],
            "{label} failed to alter NN2 trained Bellman state"
        );
        assert_ne!(d_mut[2], base[2], "{label} failed to alter pre-test state");
    }
    Ok(())
}

#[test]
fn per_network_target_permutation_is_verified_for_nn1_and_nn2_separately() -> Result<()> {
    let panel = regime_panel()?;
    let oof_base = small_oof();
    let oof_perm = oof_base.replace("\"permute_targets\": false", "\"permute_targets\": true");
    let oof_bellman_base = oof_base.replace(
        "\"teacher_mode\": \"single_day\"",
        "\"teacher_mode\": \"bellman_dp\"",
    );
    let oof_bellman_perm =
        oof_bellman_base.replace("\"permute_targets\": false", "\"permute_targets\": true");
    let joint_base = oof_base
        .replace("\"oof_folds\": 2", "\"oof_folds\": 0")
        .replace("\"oof_embargo_sessions\": 1", "\"oof_embargo_sessions\": 0");
    let joint_perm = joint_base.replace("\"permute_targets\": false", "\"permute_targets\": true");

    let d_oof_perm = state_digests(&oof_perm, &panel)?;
    let d_oof_bellman_perm = state_digests(&oof_bellman_perm, &panel)?;
    let d_joint_perm = state_digests(&joint_perm, &panel)?;
    assert_eq!(
        d_oof_perm,
        [
            "678c5e7a0439a05c9dda1e63de0455fa5943fa67c1c44d15f3d3cc31d7ba7fa5",
            "bca42532d8af08f034d2badb35a84199494dd5c783d490034eaf25b7720e3605",
            "4dd3c8eb8b5fad19fc4c547d5f42491dcdf67926bdce1de43e432e12793ec008",
            "ce150f6b78f7ec3b3f835beb681914603adafe022ee1b19019f58e60278f2ec1",
        ]
    );
    assert_eq!(
        d_oof_bellman_perm,
        [
            "678c5e7a0439a05c9dda1e63de0455fa5943fa67c1c44d15f3d3cc31d7ba7fa5",
            "8b856fdcd8430a4141f006aac5dbef619772727df517ddd1b2604b35185f736e",
            "37ae0a4ce7534db6872e698782b3d5c61d21ae2977e5a695dbe08bd1dc0114c4",
            "5966bf63434c19d626771928ae3f4368a62dda0e740d5acc9413fe6a5ce5d461",
        ]
    );
    assert_eq!(
        d_joint_perm,
        [
            "36f934bcb9ce995cc15e5666aa852a09915fda935137cb44357a6535b07368cf",
            "42cbf9f02bcfc5b834737f4a35ffebad273040670ad73b76f4a605321bf9ed0c",
            "28733abe195a198794a5f29e46c76e21e3d60a1775f96590ec6e1b1378b5ce47",
            "d31d283e4a8562887a752f50244df64a6b3c42935a7617eb4ebd69b7b221e92f",
        ]
    );

    // 1. Isolate NN1 target permutation alone (NN2 frozen at sub-ULP 1e-12 learning rate).
    let nn1_only_base = oof_base
        .replace("\"static_reservoir\": false", "\"static_reservoir\": true")
        .replace(
            "\"initial_weight_scale\": 0.025",
            "\"initial_weight_scale\": 0.5",
        )
        .replace(
            "\"nn1_learning_rate\": 0.004",
            "\"nn1_learning_rate\": 0.25",
        )
        .replace(
            "\"nn2_learning_rate\": 0.02",
            "\"nn2_learning_rate\": 1e-12",
        )
        .replace(
            "\"online_test_learning_scale\": 0.1",
            "\"online_test_learning_scale\": 0.0",
        );
    let nn1_only_perm =
        nn1_only_base.replace("\"permute_targets\": false", "\"permute_targets\": true");
    let d_nn1_base = state_digests(&nn1_only_base, &panel)?;
    let d_nn1_perm = state_digests(&nn1_only_perm, &panel)?;
    assert_ne!(
        d_nn1_base[0], d_nn1_perm[0],
        "NN1 target permutation alone must alter NN1 state"
    );
    assert_eq!(
        d_nn1_base[1], d_nn1_perm[1],
        "frozen NN2 must stay bit-identical when only NN1 learns"
    );

    // 2. Isolate NN2 target permutation alone (NN1 frozen bit-identically across OOF & Joint,
    //    so OOF signals into NN2 are identical and any NN2 state change comes strictly from NN2's
    //    own permuted targets, tested for both single_day and bellman_dp teachers).
    for (mode_label, base_template) in [
        ("oof_single", oof_base.as_str()),
        ("oof_bellman", oof_bellman_base.as_str()),
        ("joint_single", joint_base.as_str()),
    ] {
        let nn2_only_base = base_template
            .replace("\"static_reservoir\": false", "\"static_reservoir\": true")
            .replace(
                "\"initial_weight_scale\": 0.025",
                "\"initial_weight_scale\": 0.5",
            )
            .replace(
                "\"nn1_learning_rate\": 0.004",
                "\"nn1_learning_rate\": 1e-12",
            )
            .replace("\"nn2_learning_rate\": 0.02", "\"nn2_learning_rate\": 0.25")
            .replace(
                "\"online_test_learning_scale\": 0.1",
                "\"online_test_learning_scale\": 0.0",
            );
        let nn2_only_perm =
            nn2_only_base.replace("\"permute_targets\": false", "\"permute_targets\": true");
        let d2_base = state_digests(&nn2_only_base, &panel)?;
        let d2_perm = state_digests(&nn2_only_perm, &panel)?;
        assert_eq!(
            d2_base[0], d2_perm[0],
            "{mode_label}: frozen NN1 must remain bit-identical so NN2 permutation is isolated"
        );
        assert_ne!(
            d2_base[1], d2_perm[1],
            "{mode_label}: NN2 target permutation alone failed to alter NN2 state"
        );
    }
    Ok(())
}

fn row_l1_config() -> String {
    small_oof()
        .replace(
            "\"propagation_mode\": \"saturating_divisive\"",
            "\"propagation_mode\": \"row_l1_contraction\"",
        )
        .replace("\"contraction_rho\": 0.85", "\"contraction_rho\": 0.25")
        .replace(
            "\"initial_weight_scale\": 0.025",
            "\"initial_weight_scale\": 0.5",
        )
        .replace("\"feedback_scale\": 0.02", "\"feedback_scale\": 0.5")
        .replace("\"nn1_learning_rate\": 0.004", "\"nn1_learning_rate\": 0.1")
        .replace("\"nn2_learning_rate\": 0.02", "\"nn2_learning_rate\": 0.1")
        .replace(
            "\"online_feedback_mode\": \"relative_hold_regret\"",
            "\"online_feedback_mode\": \"loss_only\"",
        )
        .replace(
            "\"online_test_learning_scale\": 0.1",
            "\"online_test_learning_scale\": 0.5",
        )
}

#[test]
fn row_l1_contraction_pins_final_states_and_recurrent_contraction_bound() -> Result<()> {
    let panel = regime_panel()?;
    let row_l1_cfg = row_l1_config();

    let d_row_l1 = state_digests(&row_l1_cfg, &panel)?;
    assert_eq!(
        d_row_l1,
        [
            "a3b2c11fadd3793dcab2179b43ad76d5845e2451e44ec7150f688cb49d22f799",
            "acdb358bb5f5a7184670ba3dd79edac18314d380997c09f4c9eac4580aafc10e",
            "43ff1ee18a23a76c0e5dd8f7960e384bd39759c6efc86582bddade488000d671",
            "a1efa21c78e4436528cd072c2e3687bc4547cb7e99f097e8eac2c01e56d2dcc4",
        ]
    );
    assert_ne!(d_row_l1[2], d_row_l1[3], "online updates must run");

    // Without row-L1 contraction, the identical initial_weight_scale=0.5 configuration
    // overflows recurrent drive; changing contraction_rho or disabling clamping at a finite
    // weight scale changes every network digest.
    assert!(
        run(
            &row_l1_cfg.replace(
                "\"propagation_mode\": \"row_l1_contraction\"",
                "\"propagation_mode\": \"unnormalized\"",
            ),
            &panel,
        )
        .is_err()
    );
    let d_rho_020 = state_digests(
        &row_l1_cfg.replace("\"contraction_rho\": 0.25", "\"contraction_rho\": 0.2"),
        &panel,
    )?;
    let mild_row_l1 = small_oof()
        .replace(
            "\"propagation_mode\": \"saturating_divisive\"",
            "\"propagation_mode\": \"row_l1_contraction\"",
        )
        .replace(
            "\"max_propagation_ticks\": 24",
            "\"max_propagation_ticks\": 4",
        )
        .replace("\"contraction_rho\": 0.85", "\"contraction_rho\": 0.01");
    let d_mild_row_l1 = state_digests(&mild_row_l1, &panel)?;
    let d_mild_unnorm = state_digests(
        &mild_row_l1.replace(
            "\"propagation_mode\": \"row_l1_contraction\"",
            "\"propagation_mode\": \"unnormalized\"",
        ),
        &panel,
    )?;
    for idx in 0..4 {
        assert_ne!(d_row_l1[idx], d_rho_020[idx], "rho sensitivity[{idx}]");
        assert_ne!(
            d_mild_row_l1[idx], d_mild_unnorm[idx],
            "unnormalized parity[{idx}]"
        );
    }

    let (receipt_raw, snap_raw) = run_with_architecture_snapshot(&row_l1_cfg, &panel)?;
    let rec = parse_wire_json(&receipt_raw, 32)?;
    for day in rec.as_object()?["daily"].as_array()? {
        let d = day.as_object()?;
        let settled = d["settled"].as_array()?;
        assert!(settled[0].as_bool()? && settled[1].as_bool()?);
        for r in d["residual"].as_array()? {
            assert!(r.as_f64_finite()? <= 1e-4);
        }
    }

    // Verify recurrent hidden-to-hidden weights obey row-L1 contraction (max_abs_weight <= 0.25
    // and abs_weight_sum <= hidden * 0.25) across initial, trained_pre_test, and post_test_online
    // snapshots while input_to_hidden weights remain unclamped.
    let snap = parse_wire_json(&snap_raw, 32)?;
    let snap_obj = snap.as_object()?;
    for stage in ["initial", "trained_pre_test", "post_test_online"] {
        for net in ["nn1", "nn2"] {
            let net_obj = snap_obj[stage].as_object()?[net].as_object()?;
            let hidden = net_obj["hidden"].as_u64_exact()? as f64;
            let syn = net_obj["synapses"].as_object()?;
            let rec_syn = syn["recurrent_hidden_to_hidden"].as_object()?;
            let rec_max = rec_syn["max_abs_weight"].as_f64_finite()?;
            let rec_sum = rec_syn["abs_weight_sum"].as_f64_finite()?;
            let inp_max = syn["input_to_hidden"].as_object()?["max_abs_weight"].as_f64_finite()?;
            assert!(
                rec_max <= 0.25 + 1e-6,
                "{stage}.{net} recurrent max_abs_weight {rec_max} exceeded contraction_rho 0.25"
            );
            assert!(
                rec_sum <= hidden * 0.25 + 1e-4,
                "{stage}.{net} recurrent abs_weight_sum {rec_sum} exceeded hidden*rho {}",
                hidden * 0.25
            );
            assert!(
                inp_max > 0.25,
                "{stage}.{net} input max_abs_weight {inp_max} was unexpectedly clamped by recurrent rho"
            );
        }
    }
    Ok(())
}

#[test]
fn settling_tolerances_unsettled_hold_fallback_and_min_ticks_are_enforced() -> Result<()> {
    let panel = regime_panel()?;

    // 1. min_propagation_ticks enforcement even at exact zero residual (with stability_epsilon = 0).
    let zero_drive_min5 = small_oof()
        .replace(
            "\"propagation_mode\": \"saturating_divisive\"",
            "\"propagation_mode\": \"unnormalized\"",
        )
        .replace("\"initial_bias\": 0.01", "\"initial_bias\": 0.0")
        .replace(
            "\"initial_weight_scale\": 0.025",
            "\"initial_weight_scale\": 1e-12",
        )
        .replace("\"leak_alpha\": 0.7", "\"leak_alpha\": 1.0")
        .replace(
            "\"min_propagation_ticks\": 2",
            "\"min_propagation_ticks\": 5",
        )
        .replace(
            "\"max_propagation_ticks\": 24",
            "\"max_propagation_ticks\": 12",
        )
        .replace(
            "\"stability_epsilon\": 0.0001",
            "\"stability_epsilon\": 0.0",
        )
        .replace(
            "\"online_test_learning_scale\": 0.1",
            "\"online_test_learning_scale\": 0.0",
        );
    let min_rec = parse_wire_json(&run(&zero_drive_min5, &panel)?, 32)?;
    let min_obj = min_rec.as_object()?;
    assert_eq!(
        min_obj["test"].as_object()?["unsettled_hold_fallbacks"].as_u64_exact()?,
        0
    );
    for day in min_obj["daily"].as_array()? {
        let d = day.as_object()?;
        let ticks = d["ticks"].as_array()?;
        let settled = d["settled"].as_array()?;
        let osc = d["oscillating"].as_array()?;
        let res = d["residual"].as_array()?;
        let hres = d["hidden_residual"].as_array()?;
        assert_eq!(
            [ticks[0].as_u64_exact()?, ticks[1].as_u64_exact()?],
            [5, 5],
            "must run at least min_propagation_ticks=5 even at zero residual"
        );
        assert_eq!([settled[0].as_bool()?, settled[1].as_bool()?], [true, true]);
        assert_eq!([osc[0].as_bool()?, osc[1].as_bool()?], [false, false]);
        assert_eq!(
            [res[0].as_f64_finite()?, res[1].as_f64_finite()?],
            [0.0, 0.0]
        );
        assert_eq!(
            [hres[0].as_f64_finite()?, hres[1].as_f64_finite()?],
            [0.0, 0.0]
        );
    }

    // 2. Settling tolerance rules: BOTH output_residual <= eps AND hidden_residual <= eps must hold.
    //    (a) Small readout weights give tiny output_residual (< 0.05) while hidden_residual > 0.05.
    let hidden_unsettled_cfg = small_oof()
        .replace(
            "\"propagation_mode\": \"saturating_divisive\"",
            "\"propagation_mode\": \"unnormalized\"",
        )
        .replace("\"static_reservoir\": false", "\"static_reservoir\": true")
        .replace(
            "\"initial_weight_scale\": 0.025",
            "\"initial_weight_scale\": 0.0001",
        )
        .replace("\"initial_bias\": 0.01", "\"initial_bias\": 1.0")
        .replace("\"leak_alpha\": 0.7", "\"leak_alpha\": 0.5")
        .replace(
            "\"nn1_learning_rate\": 0.004",
            "\"nn1_learning_rate\": 1e-12",
        )
        .replace(
            "\"nn2_learning_rate\": 0.02",
            "\"nn2_learning_rate\": 1e-12",
        )
        .replace(
            "\"max_propagation_ticks\": 24",
            "\"max_propagation_ticks\": 2",
        )
        .replace(
            "\"stability_epsilon\": 0.0001",
            "\"stability_epsilon\": 0.05",
        )
        .replace(
            "\"online_test_learning_scale\": 0.1",
            "\"online_test_learning_scale\": 0.0",
        );
    let hu_rec = parse_wire_json(&run(&hidden_unsettled_cfg, &panel)?, 32)?;
    for day in hu_rec.as_object()?["daily"].as_array()? {
        let d = day.as_object()?;
        let settled = d["settled"].as_array()?;
        let hres = d["hidden_residual"].as_array()?;
        assert!(hres[0].as_f64_finite()? > 0.05 && hres[1].as_f64_finite()? > 0.05);
        assert_eq!(
            [settled[0].as_bool()?, settled[1].as_bool()?],
            [false, false]
        );
    }
    let hu_relaxed = parse_wire_json(
        &run(
            &hidden_unsettled_cfg
                .replace("\"stability_epsilon\": 0.05", "\"stability_epsilon\": 0.5"),
            &panel,
        )?,
        32,
    )?;
    for day in hu_relaxed.as_object()?["daily"].as_array()? {
        let settled = day.as_object()?["settled"].as_array()?;
        assert_eq!([settled[0].as_bool()?, settled[1].as_bool()?], [true, true]);
    }

    //    (b) Large readout scale gives hidden_residual < output_residual, so an intermediate
    //        stability_epsilon rejects settling even though hidden_residual <= stability_epsilon.
    let output_probe_cfg = small_oof()
        .replace("\"static_reservoir\": false", "\"static_reservoir\": true")
        .replace(
            "\"nn1_initial_neurons\": 32",
            "\"nn1_initial_neurons\": 200",
        )
        .replace(
            "\"nn1_initial_synapses\": 600",
            "\"nn1_initial_synapses\": 1800",
        )
        .replace(
            "\"nn2_initial_neurons\": 24",
            "\"nn2_initial_neurons\": 200",
        )
        .replace(
            "\"nn2_initial_synapses\": 384",
            "\"nn2_initial_synapses\": 1000",
        )
        .replace(
            "\"initial_weight_scale\": 0.025",
            "\"initial_weight_scale\": 10.0",
        )
        .replace("\"initial_bias\": 0.01", "\"initial_bias\": 1.0")
        .replace("\"leak_alpha\": 0.7", "\"leak_alpha\": 0.5")
        .replace(
            "\"target_total_activation\": 2.0",
            "\"target_total_activation\": 1.0",
        )
        .replace(
            "\"nn2_target_total_activation\": 1.5",
            "\"nn2_target_total_activation\": 1.0",
        )
        .replace(
            "\"nn1_learning_rate\": 0.004",
            "\"nn1_learning_rate\": 1e-12",
        )
        .replace(
            "\"nn2_learning_rate\": 0.02",
            "\"nn2_learning_rate\": 1e-12",
        )
        .replace(
            "\"max_propagation_ticks\": 24",
            "\"max_propagation_ticks\": 2",
        )
        .replace(
            "\"stability_epsilon\": 0.0001",
            "\"stability_epsilon\": 0.0",
        )
        .replace(
            "\"online_test_learning_scale\": 0.1",
            "\"online_test_learning_scale\": 0.0",
        );
    let probe_rec = parse_wire_json(&run(&output_probe_cfg, &panel)?, 32)?;
    let day0 = probe_rec.as_object()?["daily"].as_array()?[0].as_object()?;
    let h0 = day0["hidden_residual"].as_array()?[0].as_f64_finite()?;
    let r0 = day0["residual"].as_array()?[0].as_f64_finite()?;
    assert!(
        h0 > 0.0 && r0 > h0 * 2.0,
        "expected output residual > 2 * hidden residual on day 0, got h0={h0}, r0={r0}"
    );
    let mid_eps = 0.5 * (h0 + r0);
    let ou_cfg = output_probe_cfg.replace(
        "\"stability_epsilon\": 0.0",
        &format!("\"stability_epsilon\": {mid_eps:.8}"),
    );
    let ou_rec = parse_wire_json(&run(&ou_cfg, &panel)?, 32)?;
    let ou_day0 = ou_rec.as_object()?["daily"].as_array()?[0].as_object()?;
    assert!(ou_day0["hidden_residual"].as_array()?[0].as_f64_finite()? <= mid_eps);
    assert!(ou_day0["residual"].as_array()?[0].as_f64_finite()? > mid_eps);
    assert!(!ou_day0["settled"].as_array()?[0].as_bool()?);

    // 3. Unsettled HOLD fallback tested separately when NN1 alone fails to settle ([false, true])
    //    and when NN2 alone fails to settle ([true, false]), comparing hold_on_unsettled true vs false.
    let trend_panel = learnable_panel()?;
    for (label, a1, a2, expected_settled) in [
        ("nn1_unsettled_only", "1000.0", "0.05", [false, true]),
        ("nn2_unsettled_only", "0.05", "1000.0", [true, false]),
    ] {
        let hold_cfg = small_oof()
            .replace("\"initial_bias\": 0.01", "\"initial_bias\": 1.0")
            .replace("\"leak_alpha\": 0.7", "\"leak_alpha\": 0.5")
            .replace(
                "\"target_total_activation\": 2.0",
                &format!("\"target_total_activation\": {a1}"),
            )
            .replace(
                "\"nn2_target_total_activation\": 1.5",
                &format!("\"nn2_target_total_activation\": {a2}"),
            )
            .replace(
                "\"max_propagation_ticks\": 24",
                "\"max_propagation_ticks\": 2",
            )
            .replace(
                "\"stability_epsilon\": 0.0001",
                "\"stability_epsilon\": 0.05",
            )
            .replace("\"signal_margin_bps\": 2.0", "\"signal_margin_bps\": 0.0")
            .replace("\"nn2_learning_rate\": 0.02", "\"nn2_learning_rate\": 0.2");
        let no_hold_cfg = hold_cfg.replace(
            "\"hold_on_unsettled\": true",
            "\"hold_on_unsettled\": false",
        );

        let hold_rec = parse_wire_json(&run(&hold_cfg, &trend_panel)?, 32)?;
        let no_hold_rec = parse_wire_json(&run(&no_hold_cfg, &trend_panel)?, 32)?;
        let hold_days = hold_rec.as_object()?["daily"].as_array()?;
        let no_hold_days = no_hold_rec.as_object()?["daily"].as_array()?;
        assert_eq!(
            hold_rec.as_object()?["test"].as_object()?["unsettled_hold_fallbacks"]
                .as_u64_exact()?,
            hold_days.len() as u64,
            "{label}: expected every unsettled test day to trigger hold fallback"
        );
        assert_eq!(
            no_hold_rec.as_object()?["test"].as_object()?["unsettled_hold_fallbacks"]
                .as_u64_exact()?,
            0,
            "{label}: hold_on_unsettled=false must record 0 fallbacks"
        );
        let mut saw_non_hold_without_fallback = false;
        for (hd, nhd) in hold_days.iter().zip(no_hold_days) {
            let h_settled = hd.as_object()?["settled"].as_array()?;
            assert_eq!(
                [h_settled[0].as_bool()?, h_settled[1].as_bool()?],
                expected_settled,
                "{label}"
            );
            assert_eq!(
                hd.as_object()?["target"].as_u64_exact()?,
                2,
                "{label}: unsettled hold fallback must hold default TBILL anchor (2)"
            );
            if nhd.as_object()?["target"].as_u64_exact()? != 2 {
                saw_non_hold_without_fallback = true;
            }
        }
        assert!(
            saw_non_hold_without_fallback,
            "{label}: without hold_on_unsettled fallback, policy must take a non-hold action"
        );
    }
    Ok(())
}

/// Sessions of the second prefix panel that carry no BTC volume: each cutoff and
/// the session before it.
const NO_VOLUME: [&str; 4] = ["2021-12-30", CUTOFFS[0], "2022-12-29", CUTOFFS[1]];

/// The regime panel with its eight evaluation rows moved next to the two cutoffs.
/// Prices are unchanged.
fn trading_panel() -> Result<String> {
    let dates = [
        "2020-01-02",
        "2021-12-29",
        NO_VOLUME[0],
        NO_VOLUME[1],
        "2022-12-28",
        NO_VOLUME[2],
        NO_VOLUME[3],
        END,
    ];
    let source = regime_panel()?;
    let rows: Vec<_> = source.lines().collect();
    let (head, evaluation) = rows.split_at(rows.len() - dates.len());
    let mut panel = head.join("\n") + "\n";
    for (row, date) in evaluation.iter().zip(dates) {
        let mut cols: Vec<_> = row.split(',').map(str::to_owned).collect();
        let t = parse_utc_civil_day(date).ok_or("invalid date")? * 86400;
        date.clone_into(&mut cols[0]);
        for (offset, clock) in cols[1..5].iter_mut().enumerate() {
            *clock = (t + i64::try_from(offset)?).to_string();
        }
        if NO_VOLUME.contains(&date) {
            cols[10].clear();
        }
        writeln!(panel, "{}", cols.join(","))?;
    }
    Ok(panel)
}

/// Column indices count from the first clock: 5, 11 and 17 are evening prices.
fn evening_column(index: usize) -> bool {
    matches!(index, 5 | 11 | 17)
}

/// The first later morning jumps a hundredfold; every later intraday factor doubles.
fn surge(index: usize) -> f64 {
    if evening_column(index) { 200.0 } else { 100.0 }
}

/// The first later session falls by half overnight and by half again within the day.
fn crash(index: usize) -> f64 {
    if evening_column(index) { 0.25 } else { 0.5 }
}

#[test]
fn trading_prefix_records_are_independent_of_later_rows() -> Result<()> {
    let panel = trading_panel()?;
    let cfg = row_l1_config();
    // Without a risky position on a cutoff day, later prices cannot show up in that record.
    let receipt = parse_wire_json(&run(&cfg, &panel)?, 32)?;
    let daily = receipt.as_object()?["daily"].as_array()?;
    let mut risky_cutoffs = 0;
    for record in daily {
        let record = record.as_object()?;
        if CUTOFFS.contains(&record["date"].as_str()?) && record["target"].as_u64_exact()? != 2 {
            risky_cutoffs += 1;
        }
    }
    assert!(risky_cutoffs > 0, "no risky position on any cutoff day");
    multi_cutoff_complete_daily_records(&cfg, &panel, &[surge, crash])
}

#[test]
fn daily_ledger_books_the_held_asset_overnight_and_the_target_intraday() -> Result<()> {
    let panel = regime_panel()?;
    let cfg = row_l1_config();
    let receipt = parse_wire_json(&run(&cfg, &panel)?, 32)?;
    let daily = receipt.as_object()?["daily"].as_array()?;
    let rows: Vec<_> = panel
        .lines()
        .skip(1)
        .filter(|row| &row[..10] > BOUNDARY)
        .collect();
    assert_eq!(
        daily.len(),
        rows.len(),
        "expected one ledger entry per test session"
    );
    let mut wealth = parse_wire_json(&cfg, 32)?.as_object()?["initial_wealth"].as_f64_finite()?;
    let mut held: Option<(usize, f64)> = None;
    let mut switched = false;
    for (record, row) in daily.iter().zip(rows) {
        let fields: Vec<_> = row.split(',').collect();
        let date = fields[0];
        let rec = record.as_object()?;
        assert_eq!(
            rec["date"].as_str()?,
            date,
            "ledger date must match the price row"
        );
        let target = usize::try_from(rec["target"].as_u64_exact()?)?;
        // Four clocks precede the six columns for each asset, starting with morning and evening.
        let morning = |asset: usize| fields[5 + 6 * asset].parse::<f64>();
        let evening = fields[6 + 6 * target].parse::<f64>()?;
        let overnight = if let Some((asset, previous_evening)) = held {
            switched |= asset != target;
            morning(asset)? / previous_evening
        } else {
            1.0
        };
        let intraday = evening / morning(target)?;
        let retention = rec["retention"].as_f64_finite()?;
        // Recalculate the fee factor from the policy, so a fee charged twice fails here.
        let costs = parse_wire_json(&cfg, 32)?;
        let costs = costs.as_object()?["asset_transaction_costs_bps"].as_object()?;
        let fee = |asset: usize| {
            costs[["BTC", "MSCI", "TBILL"][asset]]
                .as_f64_finite()
                .map(|bps| bps / 10_000.0)
        };
        let expected = match held {
            Some((asset, _)) if asset == target => 1.0,
            Some((asset, _)) => (1.0 - fee(target)?) * (1.0 - fee(asset)?),
            None => 1.0 - fee(target)?,
        };
        assert!(
            (retention - expected).abs() <= 1e-12,
            "{date}: trading fees must be charged once on the sale and once on the purchase, expected {expected}, got {retention}"
        );
        assert_eq!(
            rec["overnight"].as_f64_finite()?,
            overnight,
            "{date}: overnight must use the previously held asset's morning divided by its previous evening"
        );
        assert_eq!(
            rec["intraday"].as_f64_finite()?,
            intraday,
            "{date}: intraday must use the target asset's evening divided by its morning"
        );
        assert_eq!(
            retention == 1.0,
            held.is_some_and(|(asset, _)| asset == target),
            "{date}: only an unchanged position should avoid trading fees"
        );
        wealth *= overnight * retention * intraday;
        let booked = rec["wealth"].as_f64_finite()?;
        assert!(
            (booked - wealth).abs() <= 1e-9 * wealth,
            "{date}: expected wealth {wealth} after overnight return, trading fees and intraday return, got {booked}"
        );
        held = Some((target, evening));
    }
    assert!(
        switched,
        "ledger check must exercise at least one asset switch"
    );
    Ok(())
}

#[test]
fn own_row_every_value() -> Result<()> {
    let panel = trading_panel()?;
    let cfg = row_l1_config();
    let dates: Vec<_> = panel
        .lines()
        .skip(1)
        .map(|row| &row[..10])
        .filter(|date| *date > BOUNDARY)
        .collect();
    let day = |receipt: &str, k: usize| -> Result<Vec<String>> {
        let receipt = parse_wire_json(receipt, 32)?;
        let record = receipt.as_object()?["daily"].as_array()?[k].as_object()?;
        Ok(["forecast", "policy", "target"]
            .map(|key| format!("{:?}", record[key]))
            .to_vec())
    };
    let full = run(&cfg, &panel)?;
    for (k, date) in dates.iter().enumerate() {
        let original = day(&full, k)?;
        // Four clocks and a date precede the three asset bars and the macro value.
        for column in 5..24 {
            for factor in [0.9, 1.1] {
                let mut corrupt = String::new();
                for row in panel.lines() {
                    let mut cols: Vec<_> = row.split(',').map(str::to_owned).collect();
                    if cols[0] == *date && !cols[column].is_empty() {
                        cols[column] = (cols[column].parse::<f64>()? * factor).to_string();
                    }
                    writeln!(corrupt, "{}", cols.join(","))?;
                }
                assert_eq!(
                    day(&run(&cfg, &corrupt)?, k)?,
                    original,
                    "{date}: own-session column {column} scaled by {factor} changed a decision"
                );
            }
        }
    }
    Ok(())
}

/// Receipt and architecture snapshot digests of four small runs, without the two
/// build-specific fields.
const REPORTS: [[&str; 2]; 4] = [
    [
        "7d1372fa2ca6d2d8512731802cb82c5452751ce96d8cd501c3fe171ec3508c68",
        "27d5f85f64fb1c93589aa8fbe4f6e9ece76c48f3a08349ebc94345550d6db6d6",
    ],
    [
        "02ff4da90c213f5889f1603e700a95da920ed5977c5ee5c08ff75002c62c763e",
        "c858537d9bb069c7f73d514ee226cf0fb2e5f8ab10bd2069e8671a8f86740131",
    ],
    [
        "261c07c056c17b18a1846841e45d99a22ebe8934a067ac29f07b5819c385f8f2",
        "e766552c7fd88b78872d4846b445228ea5010bf1244209b1fdcf78e232156504",
    ],
    [
        "702028803e77cd8cc14cea1eb22d42c0175f670e0a83924148e28964ba60001b",
        "d5801372890737cebfdb705ab856cd4aeb1198bfe78afe151cccec17491c9dfa",
    ],
];

/// Pin every reported number, not only the network state.
#[test]
fn receipt_and_architecture_snapshot_values_are_pinned() -> Result<()> {
    let seal = |raw: &str| -> Result<String> {
        let mut map = parse_wire_json(raw, 32)?.as_object()?.clone();
        for build_field in ["crate_version", "target_triple"] {
            map.remove(build_field);
        }
        let text = powsec_core::wire_json::WireJsonValue::Object(map).to_pretty_json()?;
        Ok(sha256_hex(text.as_bytes()))
    };
    let oof = small_oof();
    let bellman = oof.replace("\"single_day\"", "\"bellman_dp\"");
    let zero_bias = row_l1_config().replace("\"initial_bias\": 0.01", "\"initial_bias\": 0.0");
    let mut got = Vec::new();
    for (cfg, panel) in [
        (SMALL, CSV.to_owned()),
        (oof.as_str(), synthetic_panel()?),
        (bellman.as_str(), trading_panel()?),
        (zero_bias.as_str(), regime_panel()?),
    ] {
        let (receipt, snapshot) = run_with_architecture_snapshot(cfg, &panel)?;
        got.push([seal(&receipt)?, seal(&snapshot)?]);
    }
    assert_eq!(got, REPORTS);
    Ok(())
}

#[test]
fn an_unreadable_configuration_reports_the_reader_error() -> Result<()> {
    let expected = parse_wire_json("{", 32).unwrap_err().to_string();
    assert_eq!(run("{", CSV).unwrap_err().to_string(), expected);
    Ok(())
}

#[test]
fn exact_retention_for_all_six_switches_and_three_initial_purchases() -> Result<()> {
    let panel = trading_panel()?;
    // Distinct seeds give each possible opening position and all directed switches.
    let mut purchases = [false; 3];
    let mut switches = [[false; 3]; 3];
    let net = [0.998, 0.9995, 0.9998]; // 20, 5 and 2 bp, respectively
    for seed in [1, 4, 8, 9, 14] {
        let cfg = row_l1_config().replace(&"01".repeat(32), &format!("{seed:02x}").repeat(32));
        let mut held: Option<usize> = None;
        let receipt = parse_wire_json(&run(&cfg, &panel)?, 32)?;
        for entry in receipt.as_object()?["daily"].as_array()? {
            let rec = entry.as_object()?;
            let to = usize::try_from(rec["target"].as_u64_exact()?)?;
            let expected = match held {
                Some(from) if from == to => 1.0,
                Some(from) => {
                    switches[from][to] = true;
                    net[from] * net[to]
                }
                None => {
                    purchases[to] = true;
                    net[to]
                }
            };
            assert_eq!(
                rec["retention"].as_f64_finite()?,
                expected,
                "{held:?} -> {to}"
            );
            held = Some(to);
        }
    }
    assert_eq!(purchases, [true; 3]);
    assert_eq!(
        switches,
        [
            [false, true, true],
            [true, false, true],
            [true, true, false]
        ]
    );
    Ok(())
}
