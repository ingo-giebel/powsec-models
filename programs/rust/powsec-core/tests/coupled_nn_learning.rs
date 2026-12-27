// Contract source: research/round-20-coupled-rust/PLAN.txt
//! Independent arithmetic and train/test boundary checks for the coupled learner.
//! Set `POWSEC_ROUND20_PANELS` to the external output of `prepare_data20.py` to also
//! exercise both archived panels and all three seeds in the boundary test.

use powsec_core::cadence::parse_utc_civil_day;
use powsec_core::coupled_nn::{first_market_targets, run, two_synapse_snapshots};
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

fn variants(panel: &str, cut: &str) -> Result<(String, String)> {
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
                    write!(corrupt, ",{}", 100.0 * value.parse::<f64>()?)?;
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
    let (mut prefix, corrupt) = variants(panel, BOUNDARY)?;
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
    Ok(())
}

fn small_oof() -> String {
    SMALL
        .replace("2019-12-27", "2015-01-02")
        .replace("2020-01-07", END)
        .replace("\"oof_folds\": 0", "\"oof_folds\": 2")
        .replace("\"oof_embargo_sessions\": 0", "\"oof_embargo_sessions\": 1")
}

#[test]
fn pre_test_state_is_independent_of_every_holdout_observation() -> Result<()> {
    check_boundary(&small_oof(), &synthetic_panel()?)?;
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
    let (prefix, corrupt) = variants(&panel, BOUNDARY)?;
    assert_ne!(state, pre_test(&clean, &panel)?);
    assert_ne!(state, pre_test(&leaked, &corrupt)?);
    assert!(run(&leaked, &prefix).is_err());
    for cut in ["2021-12-31", "2022-12-30"] {
        let (prefix, corrupt) = variants(&panel, cut)?;
        assert_eq!(state, pre_test(&leaked.replace(END, cut), &prefix)?);
        assert_eq!(state, pre_test(&leaked, &corrupt)?);
    }
    Ok(())
}
