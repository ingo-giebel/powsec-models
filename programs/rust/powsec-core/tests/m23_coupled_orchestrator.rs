// Contract source: concept/CONCEPT.md
//! Coupled Gate `M2.3` integration tests verifying the full six-stage single-path orchestrator
//! (`Stage 0 -> Stage 5`), exact runtime cash, BTC inventory, and OTC buffer conservation, and all
//! six mandatory `M2.3` mathematical boundary and edge-case specifications.

use std::error::Error;
use std::path::PathBuf;

use powsec_core::dataset::DatasetVerificationPolicy;
use powsec_core::engine2::{Engine2SettlementState, Engine2Stage3State, advance_engine2_step};
use powsec_core::engine3::{Engine3RoutingState, Engine3SignalingState};
use powsec_core::engine5::{Engine5State, advance_engine5_step};
use powsec_core::orchestrator::{
    ConservationTolerancePolicy, CoupledPathState, advance_coupled_step, simulate_single_path,
};
use powsec_core::rng::{RngStageId, StepStageRng};
use powsec_core::scenario::{ScenarioLoaderPolicy, SobolEstimand, load_verified_scenario_file};
use powsec_core::scenario_schema::ScenarioSchemaContract;
use powsec_core::stage0::evaluate_jump_segmented_brownian_bridge;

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

fn strict_conservation_policy() -> ConservationTolerancePolicy {
    ConservationTolerancePolicy {
        btc_abs_tol: 1.0e-9,
        btc_rel_tol: 1.0e-12,
        usd_abs_tol: 1.0e-4,
        usd_rel_tol: 1.0e-12,
    }
}

#[test]
fn replays_full_six_stage_coupled_orchestrator_with_exact_conservation_on_both_scenarios()
-> Result<(), Box<dyn Error>> {
    let root = repo_root()?;
    let loader_policy = default_loader_policy();
    let conservation_policy = strict_conservation_policy();

    // 1. Calm stationary scenario: execute the full configured horizon across multiple paths.
    let calm = load_verified_scenario_file(
        &root,
        "configuration/fixtures/valid-calm-stationary-no-treasury.json",
        &loader_policy,
    )?;
    let (calm_state_a, calm_summary_a) =
        simulate_single_path(&calm.config, 0, None, &conservation_policy)?;
    let (calm_state_b, calm_summary_b) =
        simulate_single_path(&calm.config, 0, None, &conservation_policy)?;
    assert_eq!(calm_state_a, calm_state_b);
    assert_eq!(calm_summary_a, calm_summary_b);
    assert_eq!(
        calm_summary_a.steps_executed,
        calm.config.simulation.total_steps
    );
    assert!(calm_summary_a.max_btc_conservation_residual <= 1.0e-10);
    assert!(calm_summary_a.max_otc_conservation_residual <= 1.0e-10);
    assert!(calm_summary_a.max_usd_conservation_residual <= 1.0e-4);

    // Distinct path index yields an independent trajectory while conserving all balances.
    let (_calm_p1_state, calm_p1_summary) =
        simulate_single_path(&calm.config, 1, None, &conservation_policy)?;
    assert_ne!(
        calm_summary_a.terminal_log_btc_price,
        calm_p1_summary.terminal_log_btc_price
    );

    // 2. Late-2026 baseline scenario (with leveraged corporate treasury and 4 miner cohorts).
    let baseline = load_verified_scenario_file(
        &root,
        "configuration/baseline-bitcoin-2026.json",
        &loader_policy,
    )?;
    let (base_state_a, base_summary_a) =
        simulate_single_path(&baseline.config, 0, Some(168), &conservation_policy)?;
    let (base_state_b, base_summary_b) =
        simulate_single_path(&baseline.config, 0, Some(168), &conservation_policy)?;
    assert_eq!(base_state_a, base_state_b);
    assert_eq!(base_summary_a, base_summary_b);
    assert_eq!(base_summary_a.steps_executed, 168);
    assert!(base_summary_a.total_blocks_mined > 0);
    assert!(base_summary_a.sobol_estimand_value(SobolEstimand::PeakEpochDurationSeconds) > 0.0);
    assert!(base_summary_a.sobol_estimand_value(SobolEstimand::MaxLogPriceDrawdown) >= 0.0);
    let exceed_val = base_summary_a.sobol_estimand_value(SobolEstimand::HashrateSurvivalExceedance);
    assert!(exceed_val == 0.0 || exceed_val == 1.0);

    // 3. Sobol-transformed scenario point runs cleanly through the coupled orchestrator.
    let schema_contract = ScenarioSchemaContract::from_file(
        &root,
        &loader_policy.schema_rel_path,
        loader_policy.dataset_policy.max_json_depth,
    )?;
    let unit_mid = vec![0.5; baseline.config.simulation.sobol_dimensions.len()];
    let transformed = baseline
        .config
        .transform_sobol_point(&unit_mid, &schema_contract)?;
    let (_sobol_state, sobol_summary) =
        simulate_single_path(&transformed, 2, Some(48), &conservation_policy)?;
    assert_eq!(sobol_summary.steps_executed, 48);
    Ok(())
}

#[test]
fn verifies_opposite_jump_order_liquidation_asymmetry_across_stage0_and_engine5()
-> Result<(), Box<dyn Error>> {
    let root = repo_root()?;
    let verified = load_verified_scenario_file(
        &root,
        "configuration/baseline-bitcoin-2026.json",
        &default_loader_policy(),
    )?;
    let mut cfg = verified.config;
    // Isolate derivatives margin cascade from random narrative shocks and other channels.
    cfg.engine5_liquidity_cascade
        .narrative_shock_intensity_per_year = 0.0;
    cfg.engine5_liquidity_cascade
        .initial_futures_basis_annual_pct =
        cfg.engine5_liquidity_cascade.basis_hurdle_annual_pct + 2.0;

    let step_hours = 1.0;
    let step_years = step_hours / 8_760.0;

    // Two paths with identical terminal log-return (0.0), identical jump multiset {-0.20, +0.20},
    // zero diffusive noise (sigma_P = 0.0 in the pure bridge kernel), and identical jump times:
    // Order A: (-0.20 at u=0.25, +0.20 at u=0.75) -> dips to -0.20 mid-step!
    // Order B: (+0.20 at u=0.25, -0.20 at u=0.75) -> rises to +0.20 then returns to 0.0!
    let jumps_down_then_up = [(0.25, -0.20), (0.75, 0.20)];
    let jumps_up_then_down = [(0.25, 0.20), (0.75, -0.20)];
    let interior_z = [0.0, 0.0];
    let seg_u = [1.0, 1.0, 1.0];

    let m_down_up = evaluate_jump_segmented_brownian_bridge(
        0.0,
        0.0,
        step_years,
        &jumps_down_then_up,
        &interior_z,
        &seg_u,
    )?;
    let m_up_down = evaluate_jump_segmented_brownian_bridge(
        0.0,
        0.0,
        step_years,
        &jumps_up_then_down,
        &interior_z,
        &seg_u,
    )?;
    assert!((m_down_up - (-0.20)).abs() < 1.0e-15);
    assert_eq!(m_up_down, 0.0);

    let dd_down_up = -libm::expm1(m_down_up);
    let dd_up_down = -libm::expm1(m_up_down);
    assert!(
        dd_down_up
            > cfg
                .engine5_liquidity_cascade
                .derivatives_cascade_drawdown_trigger
    );
    assert_eq!(dd_up_down, 0.0);

    // Feed both identical-endpoint excursions (exo_btc_price_usd == P_0, step log-return == 0.0)
    // into Engine 5 and verify strict derivatives liquidation & price impact asymmetry.
    let run_engine5_with_drawdown = |intra_dd: f64| -> Result<_, Box<dyn Error>> {
        let mut e2_s3 = Engine2Stage3State::from_config(&cfg.engine2_miners)?;
        let mut e2_settle = Engine2SettlementState::from_config(&cfg.engine2_miners)?;
        // Abundant initial cash so zero distressed miner sales occur.
        for c in &mut e2_settle.cohorts {
            c.cash_usd = 1.0e10;
        }
        let e2_out = advance_engine2_step(
            &cfg.engine2_miners,
            &cfg.engine1_daa,
            &mut e2_s3,
            &e2_settle,
            step_hours,
            6,
            cfg.engine1_daa.derived_initial_equilibrium_hashrate_ehs,
            0.4,
            0.07,
            cfg.engine5_liquidity_cascade.initial_btc_price_usd,
            0.0,
            1.0,
            0.0,
        )?;
        assert_eq!(e2_out.total_distressed_btc_sales, 0.0);

        let e3_sig = Engine3SignalingState::from_config(&cfg.engine3_pool_governance)?;
        let mut e3_routing = Engine3RoutingState::initial_from_config(
            &cfg.engine2_miners,
            &cfg.engine3_pool_governance,
            e3_sig.soft_fork_active,
        )?;
        let mut e5_state = Engine5State::from_config(
            &cfg.engine5_liquidity_cascade,
            cfg.simulation.time_step_hours,
            cfg.exogenous_factors.btc_vol_annual,
        )?;
        let mut rng_s5 = StepStageRng::new(
            &cfg.simulation.master_seed,
            0,
            RngStageId::Stage5Engine5Cascade,
            0,
            cfg.simulation.max_step_rng_words,
        );
        let out5 = advance_engine5_step(
            &cfg.engine5_liquidity_cascade,
            &cfg.engine2_miners,
            &cfg.engine3_pool_governance,
            cfg.exogenous_factors.btc_vol_annual,
            &mut e5_state,
            &e2_s3,
            &e2_out,
            &mut e2_settle,
            e3_sig.soft_fork_active,
            &mut e3_routing,
            0,
            step_hours,
            cfg.engine5_liquidity_cascade.initial_btc_price_usd,
            0.0,
            intra_dd,
            &mut rng_s5,
        )?;
        Ok((e5_state, out5))
    };

    let (state_down_up, out_down_up) = run_engine5_with_drawdown(dd_down_up)?;
    let (state_up_down, out_up_down) = run_engine5_with_drawdown(dd_up_down)?;

    assert!(out_down_up.q_margin_btc > 100_000.0);
    assert_eq!(out_up_down.q_margin_btc, 0.0);
    assert_eq!(out_up_down.q_lit_btc, 0.0);
    assert_eq!(out_up_down.permanent_log_impact, 0.0);
    assert!(out_down_up.closing_spot_btc_price_usd < out_up_down.closing_spot_btc_price_usd);
    let expected_flat_log_price = libm::log(cfg.engine5_liquidity_cascade.initial_btc_price_usd);
    assert_eq!(out_up_down.closing_log_btc_price, expected_flat_log_price);
    assert_eq!(
        out_up_down.closing_spot_btc_price_usd,
        libm::exp(expected_flat_log_price)
    );
    assert_eq!(
        out_up_down.execution_btc_price_usd,
        cfg.engine5_liquidity_cascade.initial_btc_price_usd
    );
    assert!(
        state_down_up.derivatives_open_interest_btc < state_up_down.derivatives_open_interest_btc
    );
    Ok(())
}

#[test]
fn verifies_post_retarget_expected_revenue_dispatch_and_restart_from_zero_hashrate()
-> Result<(), Box<dyn Error>> {
    let root = repo_root()?;
    let verified = load_verified_scenario_file(
        &root,
        "configuration/fixtures/valid-calm-stationary-no-treasury.json",
        &default_loader_policy(),
    )?;
    let cfg = &verified.config;
    let mut e2_s3 = Engine2Stage3State::from_config(&cfg.engine2_miners)?;
    let mut e2_settle = Engine2SettlementState::from_config(&cfg.engine2_miners)?;

    // 1. Severe post-exogenous price crash below every cohort's marginal PPA cutoff -> total curtailment.
    let low_price = 5_000.0;
    let out_curtail = advance_engine2_step(
        &cfg.engine2_miners,
        &cfg.engine1_daa,
        &mut e2_s3,
        &e2_settle,
        1.0,
        6,
        cfg.engine1_daa.derived_initial_equilibrium_hashrate_ehs,
        0.0,
        0.05,
        low_price,
        libm::log(low_price / cfg.engine5_liquidity_cascade.initial_btc_price_usd),
        1.0,
        0.0,
    )?;
    assert_eq!(out_curtail.total_proposed_active_hashrate_ehs, 0.0);

    // Commit total network shutdown H_t = 0.0 (all cohorts solvent, iota = false).
    for c in &mut e2_settle.cohorts {
        c.active_hashrate_ehs = 0.0;
    }
    assert_eq!(e2_settle.total_active_hashrate_ehs(), 0.0);

    // 2. Inside hysteresis deadband [p_cutoff, p_cutoff + h_hyst) for cohort 0 while H_t = 0:
    // Cohort 0 stays idle at 0.0 rather than chattering.
    let c0 = &cfg.engine2_miners.cohorts[0];
    let c0_cutoff = match c0.curtailment_payoff_mode {
        powsec_core::scenario::CurtailmentPayoffMode::AvoidedTariffOnly => {
            c0.power_tariff_usd_per_mwh
        }
        powsec_core::scenario::CurtailmentPayoffMode::AdditiveCredit => {
            c0.power_tariff_usd_per_mwh + c0.curtailment_credit_usd_per_mwh
        }
        powsec_core::scenario::CurtailmentPayoffMode::StrikeReplacement => {
            c0.curtailment_credit_usd_per_mwh
        }
    };
    // Solve for price yielding expected revenue right at c0_cutoff + 0.5 * hysteresis after a 4x downward DAA retarget!
    let post_retarget_eq_ehs = cfg.engine1_daa.derived_initial_equilibrium_hashrate_ehs * 0.25;
    let expected_fee = 0.05;
    let target_rev_deadband = c0_cutoff + 0.5 * c0.restart_hysteresis_usd_per_mwh;
    let deadband_price = (target_rev_deadband
        * cfg.engine1_daa.target_block_seconds
        * post_retarget_eq_ehs
        * c0.efficiency_j_per_th)
        / (3_600.0 * (cfg.engine1_daa.block_subsidy_btc + expected_fee));

    let out_deadband = advance_engine2_step(
        &cfg.engine2_miners,
        &cfg.engine1_daa,
        &mut e2_s3,
        &e2_settle,
        1.0,
        0,
        post_retarget_eq_ehs,
        0.0,
        expected_fee,
        deadband_price,
        0.0,
        1.0,
        0.0,
    )?;
    assert_eq!(out_deadband.cohorts[0].proposed_active_hashrate_ehs, 0.0);

    // 3. Post-retarget expected revenue exceeds p_cutoff + h_hyst even while K_t = 0 and H_t = 0:
    // Cohort 0 cleanly restarts to full installed capacity!
    let restart_rev = c0_cutoff + c0.restart_hysteresis_usd_per_mwh + 1.0;
    let restart_price = (restart_rev
        * cfg.engine1_daa.target_block_seconds
        * post_retarget_eq_ehs
        * c0.efficiency_j_per_th)
        / (3_600.0 * (cfg.engine1_daa.block_subsidy_btc + expected_fee));

    let out_restart = advance_engine2_step(
        &cfg.engine2_miners,
        &cfg.engine1_daa,
        &mut e2_s3,
        &e2_settle,
        1.0,
        0,
        post_retarget_eq_ehs,
        0.0,
        expected_fee,
        restart_price,
        0.0,
        1.0,
        0.0,
    )?;
    assert_eq!(
        out_restart.cohorts[0].proposed_active_hashrate_ehs,
        c0.installed_hashrate_ehs
    );
    assert!(out_restart.total_proposed_active_hashrate_ehs >= c0.installed_hashrate_ehs);
    Ok(())
}

#[test]
fn verifies_credit_ineligible_zero_draw_and_zero_eligible_volume_execution_price()
-> Result<(), Box<dyn Error>> {
    let root = repo_root()?;
    let verified = load_verified_scenario_file(
        &root,
        "configuration/baseline-bitcoin-2026.json",
        &default_loader_policy(),
    )?;
    let mut cfg = verified.config;

    // 1. Credit-ineligible zero-draw test:
    // Cohort 0 has C^pre < C^min and unused revolver headroom (L_0 < L^max),
    // yet equity drawdown d^eq > delta_refi blocks credit access -> Delta L == 0, debt unchanged!
    let mut e2_s3 = Engine2Stage3State::from_config(&cfg.engine2_miners)?;
    let mut e2_settle = Engine2SettlementState::from_config(&cfg.engine2_miners)?;
    let initial_debt_0 = 10_000_000.0;
    e2_s3.cohorts[0].revolver_debt_usd = initial_debt_0;
    assert!(initial_debt_0 < cfg.engine2_miners.cohorts[0].max_revolver_debt_usd);
    // Force C^pre < C^min on cohort 0:
    e2_settle.cohorts[0].cash_usd =
        cfg.engine2_miners.cohorts[0].min_cash_covenant_usd - 5_000_000.0;
    // Severe negative step log-return pushes equity drawdown d^eq_0 > refinancing_max_equity_drawdown:
    let severe_step_log_ret = -0.80;

    let e2_out = advance_engine2_step(
        &cfg.engine2_miners,
        &cfg.engine1_daa,
        &mut e2_s3,
        &e2_settle,
        1.0,
        0,
        cfg.engine1_daa.derived_initial_equilibrium_hashrate_ehs,
        0.0,
        0.05,
        50_000.0,
        severe_step_log_ret,
        1.0,
        0.0,
    )?;
    assert!(
        e2_out.cohorts[0].pre_financing_cash_usd
            < cfg.engine2_miners.cohorts[0].min_cash_covenant_usd
    );
    assert!(
        e2_out.cohorts[0].closing_equity_log_drawdown
            > cfg.engine2_miners.cohorts[0].refinancing_max_equity_drawdown
    );
    assert_eq!(e2_out.cohorts[0].revolver_draw_usd, 0.0);
    assert_eq!(e2_s3.cohorts[0].revolver_debt_usd, initial_debt_0);
    assert!(e2_out.cohorts[0].distressed_btc_sale > 0.0);

    // 2. Zero-eligible-volume execution-price test (Q^elig == 0 => P^exec == P^exo):
    // Disable ETF, basis, corporate, and miner sales while triggering large derivatives liquidation!
    cfg.engine5_liquidity_cascade.etf_initial_aum_btc = 0.0;
    cfg.engine5_liquidity_cascade.basis_initial_stock_btc = 0.0;
    cfg.engine5_liquidity_cascade.corporate_treasuries.clear();

    let mut e2_s3_calm = Engine2Stage3State::from_config(&cfg.engine2_miners)?;
    let mut e2_settle_calm = Engine2SettlementState::from_config(&cfg.engine2_miners)?;
    for c in &mut e2_settle_calm.cohorts {
        c.cash_usd = 1.0e10;
    }
    let exo_price = 82_000.0;
    let e2_out_zero_sales = advance_engine2_step(
        &cfg.engine2_miners,
        &cfg.engine1_daa,
        &mut e2_s3_calm,
        &e2_settle_calm,
        1.0,
        6,
        cfg.engine1_daa.derived_initial_equilibrium_hashrate_ehs,
        0.3,
        0.07,
        exo_price,
        0.0,
        1.0,
        0.0,
    )?;
    assert_eq!(e2_out_zero_sales.total_distressed_btc_sales, 0.0);

    let e3_sig = Engine3SignalingState::from_config(&cfg.engine3_pool_governance)?;
    let mut e3_routing = Engine3RoutingState::initial_from_config(
        &cfg.engine2_miners,
        &cfg.engine3_pool_governance,
        e3_sig.soft_fork_active,
    )?;
    let mut e5_state = Engine5State::from_config(
        &cfg.engine5_liquidity_cascade,
        cfg.simulation.time_step_hours,
        cfg.exogenous_factors.btc_vol_annual,
    )?;
    let mut rng_s5 = StepStageRng::new(
        &cfg.simulation.master_seed,
        0,
        RngStageId::Stage5Engine5Cascade,
        0,
        cfg.simulation.max_step_rng_words,
    );

    // Intra-step drawdown 0.25 > trigger 0.08 forces large Q^margin > 0 while Q^elig == 0!
    let out5 = advance_engine5_step(
        &cfg.engine5_liquidity_cascade,
        &cfg.engine2_miners,
        &cfg.engine3_pool_governance,
        cfg.exogenous_factors.btc_vol_annual,
        &mut e5_state,
        &e2_s3_calm,
        &e2_out_zero_sales,
        &mut e2_settle_calm,
        e3_sig.soft_fork_active,
        &mut e3_routing,
        0,
        1.0,
        exo_price,
        0.0,
        0.25,
        &mut rng_s5,
    )?;
    assert_eq!(out5.q_eligible_btc, 0.0);
    assert!(out5.q_deriv_total_btc > 0.0);
    assert!(out5.closing_spot_btc_price_usd < exo_price);
    assert_eq!(out5.execution_btc_price_usd, exo_price);
    Ok(())
}

#[test]
fn verifies_step_zero_warmup_non_overlapping_returns_and_execution_shortfall_permanent_insolvency()
-> Result<(), Box<dyn Error>> {
    let root = repo_root()?;
    let verified = load_verified_scenario_file(
        &root,
        "configuration/baseline-bitcoin-2026.json",
        &default_loader_policy(),
    )?;
    let mut cfg = verified.config;
    let tol = strict_conservation_policy();

    // 1. Step-zero warm-up and non-overlapping step-return verification (no negative-step indexing).
    let mut state = CoupledPathState::from_scenario(&cfg)?;
    let p0 = cfg.engine5_liquidity_cascade.initial_btc_price_usd;
    assert_eq!(state.engine5.prev_exo_btc_price_usd, p0);
    assert_eq!(
        state.engine5.realized_vol_annual,
        cfg.exogenous_factors.btc_vol_annual
    );
    let expected_corp_eq0 = cfg.engine5_liquidity_cascade.corporate_treasuries[0]
        .initial_mnav_multiple
        * cfg.engine5_liquidity_cascade.corporate_treasuries[0].btc_holdings
        * p0;
    assert!(
        (state.engine5.corporate_treasuries[0].corporate_equity_usd - expected_corp_eq0).abs()
            < 1.0e-2
    );

    let step0 = advance_coupled_step(&cfg, &mut state, 0, 0, &tol)?;
    assert_eq!(
        step0.stage0.non_overlapping_exo_btc_log_return,
        libm::log(step0.stage0.exo_btc_price_usd / p0)
    );
    assert_eq!(
        state.engine5.prev_exo_btc_price_usd,
        step0.stage0.exo_btc_price_usd
    );

    let step1 = advance_coupled_step(&cfg, &mut state, 0, 1, &tol)?;
    assert!(
        (step1.stage0.non_overlapping_exo_btc_log_return
            - libm::log(step1.stage0.exo_btc_price_usd / step0.stage0.exo_btc_price_usd))
        .abs()
            < 1.0e-15
    );

    // 2. Execution-shortfall permanent insolvency + senior-secured-first corporate waterfall:
    // Construct a cohort 0 state that is solvent at pre-impact P^exo ($100k * 110 BTC - $10M = +$1M > 0),
    // exhausts its revolver, sells all 110 BTC to restore C^min = $15M, and becomes permanently
    // insolvent solely because coupled liquidity cascade impact depresses P^exec below $90,909.09!
    cfg.engine5_liquidity_cascade.otc_eligible_flow_fraction = 0.0;
    cfg.engine5_liquidity_cascade.permanent_impact_gamma = 3.5;
    cfg.engine5_liquidity_cascade.temporary_impact_eta = 4.0;
    // Configure corporate treasury to trigger forced sale simultaneously and pay down senior secured debt first.
    cfg.engine5_liquidity_cascade.corporate_treasuries[0].secured_debt_usd = 50_000_000.0;
    cfg.engine5_liquidity_cascade.corporate_treasuries[0].convertible_debt_usd = 200_000_000.0;
    cfg.engine5_liquidity_cascade.corporate_treasuries[0].secured_ltv_liquidation_threshold =
        0.0001;
    cfg.engine5_liquidity_cascade.corporate_treasuries[0].forced_sale_rate_per_day = 2.0;

    let mut e2_s3 = Engine2Stage3State::from_config(&cfg.engine2_miners)?;
    let mut e2_settle = Engine2SettlementState::from_config(&cfg.engine2_miners)?;
    // Cohort 0 starts with maxed-out revolver, 110 BTC treasury, and cash giving C^pre ~ -$10M.
    e2_s3.cohorts[0].revolver_debt_usd = cfg.engine2_miners.cohorts[0].max_revolver_debt_usd;
    e2_s3.cohorts[0].btc_treasury = 110.0;
    e2_settle.cohorts[0].cash_usd = -9_900_000.0;

    let exo_price = 100_000.0;
    let e2_out = advance_engine2_step(
        &cfg.engine2_miners,
        &cfg.engine1_daa,
        &mut e2_s3,
        &e2_settle,
        1.0,
        0,
        cfg.engine1_daa.derived_initial_equilibrium_hashrate_ehs,
        0.0,
        0.05,
        exo_price,
        0.0,
        1.0,
        0.0,
    )?;
    // Verify pre-impact mark value of treasury exceeds negative C^pre, yet entire 110 BTC is sold toward C^min!
    assert!(e2_out.cohorts[0].pre_financing_cash_usd < -9_900_000.0);
    assert!(
        e2_out.cohorts[0].pre_financing_cash_usd + 110.0 * exo_price > 500_000.0,
        "cohort 0 is solvent when valued at pre-impact P^exo"
    );
    assert_eq!(e2_out.cohorts[0].revolver_draw_usd, 0.0);
    assert_eq!(e2_out.cohorts[0].distressed_btc_sale, 110.0);
    assert_eq!(e2_s3.cohorts[0].btc_treasury, 0.0);

    let e3_sig = Engine3SignalingState::from_config(&cfg.engine3_pool_governance)?;
    let mut e3_routing = Engine3RoutingState::initial_from_config(
        &cfg.engine2_miners,
        &cfg.engine3_pool_governance,
        e3_sig.soft_fork_active,
    )?;
    let mut e5_state = Engine5State::from_config(
        &cfg.engine5_liquidity_cascade,
        cfg.simulation.time_step_hours,
        cfg.exogenous_factors.btc_vol_annual,
    )?;
    let mut rng_s5 = StepStageRng::new(
        &cfg.simulation.master_seed,
        0,
        RngStageId::Stage5Engine5Cascade,
        0,
        cfg.simulation.max_step_rng_words,
    );
    let out5 = advance_engine5_step(
        &cfg.engine5_liquidity_cascade,
        &cfg.engine2_miners,
        &cfg.engine3_pool_governance,
        cfg.exogenous_factors.btc_vol_annual,
        &mut e5_state,
        &e2_s3,
        &e2_out,
        &mut e2_settle,
        e3_sig.soft_fork_active,
        &mut e3_routing,
        0,
        1.0,
        exo_price,
        0.0,
        0.25,
        &mut rng_s5,
    )?;

    // Slippage drove P^exec low enough that settled cash C_{0,t+dt} < 0 with B_{0,t+dt} == 0 -> permanent insolvency!
    assert!(out5.execution_btc_price_usd < 90_000.0);
    assert!(e2_settle.cohorts[0].cash_usd < 0.0);
    assert!(e2_settle.cohorts[0].permanently_insolvent);
    assert!(out5.miner_settlements[0].newly_insolvent);
    assert_eq!(e2_settle.cohorts[0].active_hashrate_ehs, 0.0);

    // Senior-secured-first corporate waterfall repaid the entire $50M senior secured tranche first,
    // then paid down convertible debt, before retaining any corporate cash!
    let corp_out = &out5.treasuries[0];
    assert!(corp_out.forced_sale_triggered);
    assert!((corp_out.secured_debt_repaid_usd - 50_000_000.0).abs() < 1.0e-6);
    assert_eq!(e5_state.corporate_treasuries[0].secured_debt_usd, 0.0);
    assert!(corp_out.convertible_debt_repaid_usd > 0.0);
    assert!(
        (corp_out.secured_debt_repaid_usd
            + corp_out.convertible_debt_repaid_usd
            + corp_out.cash_retained_usd
            - corp_out.sale_proceeds_usd)
            .abs()
            < 1.0e-4
    );

    // Even when BTC rebounds to $250,000 on the next step, permanently insolvent cohort 0 never restarts!
    let frozen_cash_0 = e2_settle.cohorts[0].cash_usd;
    let e2_rebound = advance_engine2_step(
        &cfg.engine2_miners,
        &cfg.engine1_daa,
        &mut e2_s3,
        &e2_settle,
        1.0,
        6,
        cfg.engine1_daa.derived_initial_equilibrium_hashrate_ehs,
        0.5,
        0.10,
        250_000.0,
        libm::log(2.5),
        1.2,
        libm::log(1.2),
    )?;
    assert_eq!(e2_rebound.cohorts[0].proposed_active_hashrate_ehs, 0.0);
    assert_eq!(e2_rebound.cohorts[0].pre_financing_cash_usd, frozen_cash_0);
    assert_eq!(e2_rebound.cohorts[0].revolver_draw_usd, 0.0);
    assert_eq!(e2_rebound.cohorts[0].distressed_btc_sale, 0.0);
    Ok(())
}
