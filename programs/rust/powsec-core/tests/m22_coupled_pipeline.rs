// Contract source: concept/CONCEPT.md
//! Coupled Gate `M2.2` pipeline integration tests verifying Stage 1 (`Engine 1`), Stage 2
//! (`Engine 4`), Stage 4 (`Engine 3`), and post-settlement routing/filter commits against
//! validated repository scenario configurations.

use std::error::Error;
use std::path::PathBuf;

use powsec_core::dataset::DatasetVerificationPolicy;
use powsec_core::engine1::{Engine1State, advance_engine1_step};
use powsec_core::engine3::{Engine3RoutingState, Engine3SignalingState, advance_engine3_step};
use powsec_core::engine4::{Engine4State, advance_engine4_step};
use powsec_core::rng::{RngStageId, StepStageRng};
use powsec_core::scenario::{ScenarioLoaderPolicy, load_verified_scenario_file};

fn repo_root() -> Result<PathBuf, &'static str> {
    let manifest_dir = PathBuf::from(env!("CARGO_MANIFEST_DIR"));
    manifest_dir
        .parent()
        .and_then(|p| p.parent())
        .and_then(|p| p.parent())
        .map(std::path::Path::to_path_buf)
        .ok_or("repository root three levels above powsec-core not found")
}

fn default_loader_policy() -> ScenarioLoaderPolicy {
    ScenarioLoaderPolicy {
        schema_rel_path: String::from("configuration/scenario.schema.json"),
        dataset_policy: DatasetVerificationPolicy {
            max_json_depth: 16,
            signaling_share_abs_tol: 1.0e-6,
        },
    }
}

#[test]
fn replays_coupled_stages_1_2_4_deterministically_on_both_valid_repository_scenarios()
-> Result<(), Box<dyn Error>> {
    let root = repo_root()?;
    let policy = default_loader_policy();

    for rel_scenario in [
        "configuration/baseline-bitcoin-2026.json",
        "configuration/fixtures/valid-calm-stationary-no-treasury.json",
    ] {
        let verified = load_verified_scenario_file(&root, rel_scenario, &policy)?;
        let cfg = &verified.config;

        let active_cohort_hashrates: Vec<f64> = cfg
            .engine2_miners
            .cohorts
            .iter()
            .map(powsec_core::scenario::MinerCohortConfig::initial_active_hashrate_ehs)
            .collect();
        let active_total_ehs: f64 = active_cohort_hashrates.iter().copied().sum();
        let idle_total_ehs: f64 = cfg
            .engine2_miners
            .cohorts
            .iter()
            .zip(active_cohort_hashrates.iter())
            .map(|(c, &act)| c.installed_hashrate_ehs - act)
            .sum();

        let run_trajectory = || -> Result<_, Box<dyn Error>> {
            let mut e1_state = Engine1State::from_config(&cfg.engine1_daa)?;
            let mut e3_sig = Engine3SignalingState::from_config(&cfg.engine3_pool_governance)?;
            let mut e3_routing = Engine3RoutingState::initial_from_config(
                &cfg.engine2_miners,
                &cfg.engine3_pool_governance,
                e3_sig.soft_fork_active,
            )?;
            let mut e4_state =
                Engine4State::from_config(&cfg.engine4_fee_thermostat, e3_sig.soft_fork_active)?;

            let steps_to_run = cfg.simulation.total_steps.min(24);
            let mut total_blocks: u64 = 0;
            let mut total_fees_btc = 0.0_f64;

            for step_idx in 0..steps_to_run {
                let step_hours = if step_idx + 1 == cfg.simulation.total_steps {
                    cfg.simulation.final_step_hours
                } else {
                    cfg.simulation.time_step_hours
                };
                let step_seconds = step_hours * 3_600.0;

                let mut rng_s1 = StepStageRng::new(
                    &cfg.simulation.master_seed,
                    0,
                    RngStageId::Stage1Engine1Daa,
                    step_idx,
                    cfg.simulation.max_step_rng_words,
                );
                let out1 = advance_engine1_step(
                    &cfg.engine1_daa,
                    &mut e1_state,
                    active_total_ehs,
                    idle_total_ehs,
                    step_seconds,
                    cfg.simulation.max_blocks_per_step,
                    &mut rng_s1,
                )?;

                let mut rng_s2 = StepStageRng::new(
                    &cfg.simulation.master_seed,
                    0,
                    RngStageId::Stage2Engine4Fees,
                    step_idx,
                    cfg.simulation.max_step_rng_words,
                );
                let out2 = advance_engine4_step(
                    &cfg.engine4_fee_thermostat,
                    &mut e4_state,
                    out1.blocks_mined,
                    e3_sig.soft_fork_active,
                    cfg.engine3_pool_governance
                        .soft_fork_signaling
                        .inscription_fee_loss_fraction,
                    e3_routing.pre_activation_filter_share,
                    step_seconds,
                    &mut rng_s2,
                )?;

                let mut rng_s4 = StepStageRng::new(
                    &cfg.simulation.master_seed,
                    0,
                    RngStageId::Stage4Engine3Governance,
                    step_idx,
                    cfg.simulation.max_step_rng_words,
                );
                let out4 = advance_engine3_step(
                    &cfg.engine2_miners,
                    &cfg.engine3_pool_governance,
                    &mut e3_sig,
                    &active_cohort_hashrates,
                    e3_routing.pool_shares.as_deref(),
                    out1.blocks_mined,
                    e4_state.expected_inscription_fee_btc_per_block,
                    &mut rng_s4,
                )?;

                let conc = out4
                    .concentration
                    .as_ref()
                    .ok_or("expected concentration metrics at H_t > 0")?;
                let named_sum: f64 = conc.named_entity_shares.values().copied().sum();
                assert!((named_sum + conc.residual_entity_share - 1.0).abs() < 1.0e-12);
                assert!(conc.hhi_entity_lb <= conc.hhi_entity_ub_disjoint);
                assert!(conc.hhi_entity_ub_disjoint <= conc.hhi_entity_ub);

                e3_routing = Engine3RoutingState::compute_from_active_hashrates(
                    &cfg.engine2_miners,
                    &cfg.engine3_pool_governance,
                    &active_cohort_hashrates,
                    e3_sig.soft_fork_active,
                )?;

                total_blocks += u64::from(out1.blocks_mined);
                total_fees_btc += out2.total_fee_revenue_btc;
            }
            Ok((total_blocks, total_fees_btc, e1_state, e3_sig, e4_state))
        };

        let run_a = run_trajectory()?;
        let run_b = run_trajectory()?;
        assert_eq!(run_a, run_b, "coupled replay mismatch for {rel_scenario}");
        assert!(run_a.0 > 0, "expected blocks mined across 24 steps");
        assert!(run_a.1 > 0.0, "expected positive fee revenue");
    }
    Ok(())
}

#[test]
fn couples_soft_fork_lock_in_to_next_step_filter_zeroing_and_single_purge_plus_halt_recovery()
-> Result<(), Box<dyn Error>> {
    let root = repo_root()?;
    let policy = default_loader_policy();
    let mut cfg =
        load_verified_scenario_file(&root, "configuration/baseline-bitcoin-2026.json", &policy)?
            .config;

    cfg.engine3_pool_governance
        .soft_fork_signaling
        .signaling_window_blocks = 4;
    cfg.engine3_pool_governance
        .soft_fork_signaling
        .initial_signaled_blocks_in_window = 3;
    cfg.engine3_pool_governance
        .soft_fork_signaling
        .activation_threshold = 0.90;
    for pool in &mut cfg.engine3_pool_governance.pools {
        pool.ideological_utility_btc_per_block = 1.0;
    }

    let active_cohorts: Vec<f64> = cfg
        .engine2_miners
        .cohorts
        .iter()
        .map(powsec_core::scenario::MinerCohortConfig::initial_active_hashrate_ehs)
        .collect();
    let active_total: f64 = active_cohorts.iter().copied().sum();
    let halted_cohorts = vec![0.0; active_cohorts.len()];

    let mut e1_state = Engine1State::from_config(&cfg.engine1_daa)?;
    let mut e3_sig = Engine3SignalingState::from_config(&cfg.engine3_pool_governance)?;
    assert!(!e3_sig.soft_fork_active);
    let mut e3_routing = Engine3RoutingState::initial_from_config(
        &cfg.engine2_miners,
        &cfg.engine3_pool_governance,
        e3_sig.soft_fork_active,
    )?;
    assert!(e3_routing.pre_activation_filter_share > 0.0);
    let mut e4_state =
        Engine4State::from_config(&cfg.engine4_fee_thermostat, e3_sig.soft_fork_active)?;

    // Step 0: Stage 2 pre-activation (no purge), Stage 4 locks in!
    let mut r1_0 = StepStageRng::new(
        &cfg.simulation.master_seed,
        0,
        RngStageId::Stage1Engine1Daa,
        0,
        4_096,
    );
    let out1_0 = advance_engine1_step(
        &cfg.engine1_daa,
        &mut e1_state,
        active_total,
        170.0,
        14_400.0,
        1_000,
        &mut r1_0,
    )?;
    assert!(out1_0.blocks_mined >= 1);

    let mut r2_0 = StepStageRng::new(
        &cfg.simulation.master_seed,
        0,
        RngStageId::Stage2Engine4Fees,
        0,
        4_096,
    );
    let out2_0 = advance_engine4_step(
        &cfg.engine4_fee_thermostat,
        &mut e4_state,
        out1_0.blocks_mined,
        e3_sig.soft_fork_active,
        cfg.engine3_pool_governance
            .soft_fork_signaling
            .inscription_fee_loss_fraction,
        e3_routing.pre_activation_filter_share,
        14_400.0,
        &mut r2_0,
    )?;
    assert!(!out2_0.purged_this_step);

    let mut r4_0 = StepStageRng::new(
        &cfg.simulation.master_seed,
        0,
        RngStageId::Stage4Engine3Governance,
        0,
        4_096,
    );
    let out4_0 = advance_engine3_step(
        &cfg.engine2_miners,
        &cfg.engine3_pool_governance,
        &mut e3_sig,
        &active_cohorts,
        e3_routing.pool_shares.as_deref(),
        out1_0.blocks_mined,
        e4_state.expected_inscription_fee_btc_per_block,
        &mut r4_0,
    )?;
    assert!(out4_0.locked_in_this_step);
    assert!(e3_sig.soft_fork_active);

    e3_routing = Engine3RoutingState::compute_from_active_hashrates(
        &cfg.engine2_miners,
        &cfg.engine3_pool_governance,
        &active_cohorts,
        e3_sig.soft_fork_active,
    )?;
    assert_eq!(e3_routing.pre_activation_filter_share, 0.0);

    // Step 1: Stage 2 observes Lambda^sf == true with pi^purged == false -> purges ONCE!
    e4_state.inscription_backlog_wu = 1_000_000.0;
    let mut r1_1 = StepStageRng::new(
        &cfg.simulation.master_seed,
        0,
        RngStageId::Stage1Engine1Daa,
        1,
        4_096,
    );
    let out1_1 = advance_engine1_step(
        &cfg.engine1_daa,
        &mut e1_state,
        active_total,
        170.0,
        3_600.0,
        1_000,
        &mut r1_1,
    )?;
    let mut r2_1 = StepStageRng::new(
        &cfg.simulation.master_seed,
        0,
        RngStageId::Stage2Engine4Fees,
        1,
        4_096,
    );
    let out2_1 = advance_engine4_step(
        &cfg.engine4_fee_thermostat,
        &mut e4_state,
        out1_1.blocks_mined,
        e3_sig.soft_fork_active,
        cfg.engine3_pool_governance
            .soft_fork_signaling
            .inscription_fee_loss_fraction,
        e3_routing.pre_activation_filter_share,
        3_600.0,
        &mut r2_1,
    )?;
    assert!(out2_1.purged_this_step);
    assert!(e4_state.disallowed_inscriptions_purged);

    // Commit total fleet curtailment H_t = 0 for Step 2.
    e3_routing = Engine3RoutingState::compute_from_active_hashrates(
        &cfg.engine2_miners,
        &cfg.engine3_pool_governance,
        &halted_cohorts,
        e3_sig.soft_fork_active,
    )?;
    assert_eq!(e3_routing.pool_shares, None);

    let pre_halt_total_ema = e4_state.expected_total_fee_btc_per_block;
    let pre_halt_ins_ema = e4_state.expected_inscription_fee_btc_per_block;

    // Step 2 (H_t = 0): Stage 1 & Stage 4 consume 0 RNG words; Stage 2 skips second purge & holds EMAs!
    let mut r1_2 = StepStageRng::new(
        &cfg.simulation.master_seed,
        0,
        RngStageId::Stage1Engine1Daa,
        2,
        64,
    );
    let out1_2 = advance_engine1_step(
        &cfg.engine1_daa,
        &mut e1_state,
        0.0,
        1_150.0,
        3_600.0,
        1_000,
        &mut r1_2,
    )?;
    assert_eq!(out1_2.blocks_mined, 0);
    assert_eq!(out1_2.rng_words_consumed, 0);
    assert!(out1_2.security.chain_halted);

    let mut r2_2 = StepStageRng::new(
        &cfg.simulation.master_seed,
        0,
        RngStageId::Stage2Engine4Fees,
        2,
        256,
    );
    let out2_2 = advance_engine4_step(
        &cfg.engine4_fee_thermostat,
        &mut e4_state,
        0,
        e3_sig.soft_fork_active,
        cfg.engine3_pool_governance
            .soft_fork_signaling
            .inscription_fee_loss_fraction,
        e3_routing.pre_activation_filter_share,
        3_600.0,
        &mut r2_2,
    )?;
    assert!(!out2_2.purged_this_step);
    assert_eq!(
        e4_state.expected_total_fee_btc_per_block,
        pre_halt_total_ema
    );
    assert_eq!(
        e4_state.expected_inscription_fee_btc_per_block,
        pre_halt_ins_ema
    );

    let mut r4_2 = StepStageRng::new(
        &cfg.simulation.master_seed,
        0,
        RngStageId::Stage4Engine3Governance,
        2,
        64,
    );
    let out4_2 = advance_engine3_step(
        &cfg.engine2_miners,
        &cfg.engine3_pool_governance,
        &mut e3_sig,
        &halted_cohorts,
        e3_routing.pool_shares.as_deref(),
        0,
        e4_state.expected_inscription_fee_btc_per_block,
        &mut r4_2,
    )?;
    assert!(out4_2.concentration.is_none());
    assert_eq!(out4_2.rng_words_consumed, 0);
    assert!(out4_2.closing_soft_fork_active);

    // Step 3: fleet restarts cleanly from H_t = 0 back to active_total > 0!
    e3_routing = Engine3RoutingState::compute_from_active_hashrates(
        &cfg.engine2_miners,
        &cfg.engine3_pool_governance,
        &active_cohorts,
        e3_sig.soft_fork_active,
    )?;
    assert!(e3_routing.pool_shares.is_some());
    let mut r1_3 = StepStageRng::new(
        &cfg.simulation.master_seed,
        0,
        RngStageId::Stage1Engine1Daa,
        3,
        4_096,
    );
    let out1_3 = advance_engine1_step(
        &cfg.engine1_daa,
        &mut e1_state,
        active_total,
        170.0,
        3_600.0,
        1_000,
        &mut r1_3,
    )?;
    assert!(!out1_3.security.chain_halted);
    Ok(())
}
