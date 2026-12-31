//! Coupled next-session forecast and net-utility policy (PSM-REQ-001/002/008).
//! Supports purged expanding walk-forward OOF NN1->NN2 coupling, single-day and
//! multi-day Bellman DP cost-amortized teachers, three cyclic settling modes,
//! Almeida-Pineda fixed-point gradient alignment diagnostics, and exact
//! zero-mutation verification when `online_test_learning_scale == 0.0`.

use crate::coupled_nn_config::{OnlineFeedbackMode, Policy, SCHEMA, TeacherMode};
pub use crate::coupled_nn_data::bar_volume_weighted_price_proxy;
use crate::coupled_nn_data::{Session, prepare};
use crate::coupled_nn_graph::{
    AlmeidaPinedaSample, Graph, GraphSnapshotSpec, PruneStats, SettleOutcome, unbiased_index,
};
use crate::rng::{NeuralStreamRole, neural_role_stream};
use crate::wire_json::parse_wire_json;
use crate::{crate_target_triple, crate_version, sha256::sha256_hex};

/// Fixed NN2 input channel count:
/// 8 NN1 outputs + tick_frac + residual + unsettled_flag + forecast_spread
/// + 3 holding weights + smoothed_turnover + drawdown = 17.
pub(crate) const NN2_INPUTS: usize = 17;

/// Read-only display subpopulation counts used exclusively by the optional
/// `--architecture-snapshot` report serializer (never enters training or inference).
const NN1_REPORT_CORE_POPS: usize = 4;
const NN2_REPORT_CORE_POPS: usize = 3;

const NN1_POP_LABELS: [&str; 5] = ["H1", "H2", "H3", "H4", "H_new"];
const NN2_POP_LABELS: [&str; 4] = ["D1", "D2", "D3", "D_new"];

const NN1_INPUT_GROUP_LABELS: [&str; 5] = [
    "I1_fast_returns_vol_range",
    "I2_medium_returns_trend_vol",
    "I3_slow_cycle_drawdown",
    "I4_volume_corr_macro_diffs",
    "I5_masks_ages_source_ids",
];

const NN2_INPUT_GROUP_LABELS: [&str; 3] = [
    "J1_nn1_oof_sensory_and_settling",
    "J2_portfolio_holding_state",
    "J3_friction_turnover_drawdown",
];

const NN2_INPUT_GROUP_OF: [usize; NN2_INPUTS] = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 2, 2];

const NN2_CHANNEL_NAMES: [&str; NN2_INPUTS] = [
    "nn1_y0_btc_ret",
    "nn1_y1_msci_ret",
    "nn1_y2_bil_ret",
    "nn1_y3_best_net_rel",
    "nn1_y4_btc_margin_adv",
    "nn1_y5_msci_margin_adv",
    "nn1_y6_bil_margin_adv",
    "nn1_y7_forecast_disp",
    "nn1_tick_fraction",
    "nn1_residual",
    "nn1_unsettled_flag",
    "nn1_top2_spread",
    "pos_weight_btc",
    "pos_weight_msci",
    "pos_weight_bil",
    "smoothed_turnover",
    "portfolio_drawdown",
];

const NN1_OUTPUT_LABELS: [&str; 8] = [
    "y0_btc_ret",
    "y1_msci_ret",
    "y2_bil_ret",
    "y3_best_net_rel",
    "y4_btc_margin_adv",
    "y5_msci_margin_adv",
    "y6_bil_margin_adv",
    "y7_forecast_disp",
];

const NN2_OUTPUT_LABELS: [&str; 4] = ["q0_hold", "q1_btc", "q2_msci", "q3_bil"];

/// Net post-trade capital as a fraction of pre-trade wealth. Buys are charged on
/// the amount spent, sales on gross proceeds. A full switch costs `(1-a)(1-b)`,
/// and `HOLD` (`old == target`) pays zero fee (`1.0`). Strictly step-local and
/// prefix-invariant: future allocations never enter earlier wealth steps.
fn retention(old: [f64; 3], target: [f64; 3], fees: [f64; 3]) -> f64 {
    if old == target {
        return 1.0;
    }
    if let Some(to) = target.iter().position(|v| *v == 1.0) {
        return (1.0 - fees[to]) * (1.0 - old.iter().zip(fees).map(|(x, c)| x * c).sum::<f64>());
    }
    let (mut lo, mut hi) = (0.0, 1.0);
    for _ in 0..f64::MANTISSA_DIGITS {
        let scale = (lo + hi) / 2.0;
        let mut cost = 0.0;
        for i in 0..3 {
            let d = target[i] * scale - old[i];
            // Piecewise buy/sell fee without a redundant zero-boundary comparison.
            cost += d.max(0.0) * fees[i] / (1.0 - fees[i]) + (-d).max(0.0) * fees[i];
        }
        if scale + cost > 1.0 {
            hi = scale;
        } else {
            lo = scale;
        }
    }
    lo
}

fn one_hot(i: usize) -> [f64; 3] {
    std::array::from_fn(|j| f64::from(j == i))
}

fn best(x: &[f32]) -> usize {
    (1..x.len()).fold(0, |i, j| if x[j] > x[i] { j } else { i })
}

struct Ledger {
    position: Option<usize>,
    wealth: f64,
    peak: f64,
    turnover: f32,
}

impl Ledger {
    fn start(p: &Policy) -> Self {
        Self {
            position: None,
            wealth: p.initial_wealth,
            peak: p.initial_wealth,
            turnover: 0.0,
        }
    }

    fn weights(&self) -> [f64; 3] {
        self.position.map_or([0.0; 3], one_hot)
    }

    fn mark(&mut self, p: &Policy, d: &Session, chosen: usize) -> Result<[f64; 3], String> {
        let overnight = self.position.map_or(1.0, |i| d.overnight[i]);
        let fee = retention(self.weights(), one_hot(chosen), p.costs);
        let intraday = d.intraday[chosen];
        self.wealth *= overnight * fee * intraday;
        if !self.wealth.is_finite() || self.wealth <= 0.0 {
            return Err("invalid portfolio wealth".into());
        }
        self.peak = self.peak.max(self.wealth);
        self.turnover +=
            p.state_smoothing * (f32::from(self.position != Some(chosen)) - self.turnover);
        self.position = Some(chosen);
        Ok([overnight, fee, intraday])
    }
}

/// Pure market targets for NN1 relative to the default bills anchor so OOF fold
/// forecasters are independent of NN2's transient portfolio trajectory.
fn nn1_market_targets(p: &Policy, d: &Session) -> [f32; 8] {
    let anchor = one_hot(2);
    let net: [f64; 3] =
        std::array::from_fn(|a| d.intraday[a].ln() + retention(anchor, one_hot(a), p.costs).ln());
    let hold = net[2];
    let mut rel = [0.0_f32; 4];
    let mut forecast = [0.0_f32; 8];
    let logs = d.intraday.map(f64::ln);
    let mean = logs.iter().sum::<f64>() / logs.len() as f64;
    for a in 0..3 {
        forecast[a] = (logs[a] - mean) as f32 * p.utility_scale;
        rel[a + 1] = (net[a] - hold) as f32 * p.utility_scale;
    }
    let win = best(&rel);
    let margin = (p.signal_margin_bps / 10_000.0) as f32 * p.utility_scale;
    forecast[3] = rel[win];
    if win != 0 && rel[win] > margin {
        forecast[3 + win] = rel[win];
    }
    forecast[7] = forecast[..3].iter().map(|x| x * x).sum::<f32>().sqrt();
    forecast
}

/// Finite-horizon discounted backward Bellman DP strictly inside `days[0..days.len()]`
/// (never crossing fold or train/test boundaries). Returns `q_table[t][prev_s][a]` =
/// total discounted log wealth gain from day `t` onward starting in `prev_s` and choosing `a`.
fn bellman_dp_table(p: &Policy, days: &[Session]) -> Vec<[[f64; 3]; 3]> {
    let n = days.len();
    let mut table = vec![[[0.0_f64; 3]; 3]; n];
    let mut switch_log_ret = [[0.0_f64; 3]; 3];
    for (prev_s, row) in switch_log_ret.iter_mut().enumerate() {
        let w_old = one_hot(prev_s);
        for (a, slot) in row.iter_mut().enumerate() {
            *slot = retention(w_old, one_hot(a), p.costs).ln();
        }
    }
    for (t, dst) in table.iter_mut().enumerate() {
        let end = (t + p.bellman_horizon_sessions).min(n);
        let mut v_next = [0.0_f64; 3];
        let mut q_day = [[0.0_f64; 3]; 3];
        for k in (t..end).rev() {
            let cont = if k + 1 < end {
                std::array::from_fn(|a| {
                    days[k + 1].overnight[a].ln() + p.bellman_discount * v_next[a]
                })
            } else {
                [0.0; 3]
            };
            let mut v_curr = [f64::NEG_INFINITY; 3];
            for prev_s in 0..3 {
                for a in 0..3 {
                    let q_val = switch_log_ret[prev_s][a] + days[k].intraday[a].ln() + cont[a];
                    q_day[prev_s][a] = q_val;
                    v_curr[prev_s] = v_curr[prev_s].max(q_val);
                }
            }
            v_next = v_curr;
        }
        *dst = q_day;
    }
    table
}

struct Feedback {
    forecast: [f32; 8],
    utility: [f32; 4],
    mistake: bool,
}

fn build_feedback(
    p: &Policy,
    ledger: &Ledger,
    d: &Session,
    bellman_q: Option<&[[f64; 3]; 3]>,
    chosen: usize,
    y: &[f32],
    q: &[f32],
) -> Feedback {
    let mut forecast = nn1_market_targets(p, d);
    let hold_idx = ledger.position.unwrap_or(2);
    let mut utility = [0.0_f32; 4];
    if let Some(q_mat) = bellman_q {
        let hold_val = q_mat[hold_idx][hold_idx];
        for a in 0..3 {
            utility[a + 1] = (q_mat[hold_idx][a] - hold_val) as f32 * p.utility_scale;
        }
    } else {
        let weights = ledger.weights();
        let net: [f64; 3] = std::array::from_fn(|a| {
            d.intraday[a].ln() + retention(weights, one_hot(a), p.costs).ln()
        });
        let hold = net[hold_idx];
        for a in 0..3 {
            utility[a + 1] = (net[a] - hold) as f32 * p.utility_scale;
        }
    }
    let win = best(&utility);
    let margin = (p.signal_margin_bps / 10_000.0) as f32 * p.utility_scale;
    // Symmetric relative-to-HOLD regret: because `utility[0] == 0.0` represents HOLD,
    // `utility[win] >= 0.0` always holds, so `utility[win] - utility[chosen + 1] > margin`
    // captures both missed switch upside (`win != 0`) and costly failed switches (`utility[chosen + 1] < -margin`).
    let mistake = utility[win] - utility[chosen + 1] > margin;
    for (e, v) in forecast.iter_mut().zip(y) {
        *e -= v;
    }
    for (e, v) in utility.iter_mut().zip(q) {
        *e -= v;
    }
    Feedback {
        forecast,
        utility,
        mistake,
    }
}

fn build_nn2_input(p: &Policy, s1: &SettleOutcome, ledger: &Ledger) -> [f32; NN2_INPUTS] {
    let naive = best(&s1.output[..3]);
    let runner = (0..3)
        .filter(|a| *a != naive)
        .map(|a| s1.output[a])
        .fold(f32::NEG_INFINITY, f32::max);
    let w = ledger.weights();
    let mut state = [0.0_f32; NN2_INPUTS];
    state[..8].copy_from_slice(&s1.output[..8]);
    state[8] = s1.ticks as f32 / p.max_propagation_ticks as f32;
    state[9] = s1.residual.clamp(0.0, p.feature_limit as f32);
    state[10] = if s1.settled { 0.0 } else { 1.0 };
    state[11] = (s1.output[naive] - runner).clamp(-p.feature_limit as f32, p.feature_limit as f32);
    state[12] = w[0] as f32;
    state[13] = w[1] as f32;
    state[14] = w[2] as f32;
    state[15] = ledger.turnover;
    state[16] = (1.0 - ledger.wealth / ledger.peak) as f32;
    state
}

fn choose_action(
    p: &Policy,
    s1: &SettleOutcome,
    s2: &SettleOutcome,
    ledger: &Ledger,
    unsettled_fallbacks: &mut usize,
) -> usize {
    if p.hold_on_unsettled && (!s1.settled || !s2.settled) {
        *unsettled_fallbacks += 1;
        return ledger.position.unwrap_or(2);
    }
    if p.naive {
        return best(&s1.output[..3]);
    }
    let action = best(&s2.output);
    let margin = (p.signal_margin_bps / 10_000.0) as f32 * p.utility_scale;
    if action != 0 && s2.output[action] - s2.output[0] > margin {
        action - 1
    } else {
        ledger.position.unwrap_or(2)
    }
}

fn shuffled_indices(len: usize, seed: [u8; 32], network_id: u64, fold_id: u64) -> Vec<usize> {
    let mut rng = neural_role_stream(seed, network_id, fold_id, NeuralStreamRole::SampleOrder);
    let mut order: Vec<usize> = (0..len).collect();
    for i in (1..len).rev() {
        let j = unbiased_index(&mut rng, i + 1);
        order.swap(i, j);
    }
    order
}

fn combined_state_sha256(first: &Graph, second: &Graph) -> String {
    let mut combined = Vec::with_capacity(128);
    combined.extend_from_slice(first.state_sha256().as_bytes());
    combined.extend_from_slice(second.state_sha256().as_bytes());
    sha256_hex(&combined)
}

fn topology_json(graph: &Graph, births: usize, pruned: PruneStats) -> String {
    let st = graph.stats();
    format!(
        r#"{{"hidden":{},"edges":{},"cyclic":{},"input_reachable":{},"output_reachable":{},"births":{births},"pruned":{},"isolated":{},"protected_grace_neurons":{},"min_neuron_id":{},"max_neuron_id":{},"state_sha256":"{}"}}"#,
        st.hidden,
        st.edges,
        st.cyclic,
        st.input_reachable,
        st.output_reachable,
        pruned.pruned_edges,
        pruned.isolated_deaths,
        pruned.protected_grace_neurons,
        st.min_neuron_id,
        st.max_neuron_id,
        graph.state_sha256()
    )
}

#[derive(Default)]
struct ApAccumulator {
    samples: Vec<AlmeidaPinedaSample>,
}

impl ApAccumulator {
    fn push(&mut self, s: AlmeidaPinedaSample) {
        self.samples.push(s);
    }

    fn summary_json(&self) -> String {
        let n = self.samples.len();
        if n == 0 {
            return r#"{"samples":0,"converged":0,"mean_cosine":0.0,"median_cosine":0.0,"mean_adjoint_ticks":0.0}"#.into();
        }
        let converged = self.samples.iter().filter(|s| s.converged).count();
        let mut cosines: Vec<f64> = self.samples.iter().map(|s| s.cosine_alignment).collect();
        cosines.sort_by(f64::total_cmp);
        let mean_cosine = cosines.iter().sum::<f64>() / n as f64;
        let median_cosine = if n % 2 == 1 {
            cosines[n / 2]
        } else {
            0.5 * (cosines[n / 2 - 1] + cosines[n / 2])
        };
        let mean_adjoint_ticks = self
            .samples
            .iter()
            .map(|s| s.adjoint_ticks as f64)
            .sum::<f64>()
            / n as f64;
        format!(
            r#"{{"samples":{n},"converged":{converged},"mean_cosine":{mean_cosine},"median_cosine":{median_cosine},"mean_adjoint_ticks":{mean_adjoint_ticks}}}"#
        )
    }
}

struct StandaloneCycleOut {
    train_stats_json: String,
    topo_json: String,
    pruned: PruneStats,
    ledger_json: Option<String>,
}

/// Train a single NN1 graph on `slice[0..slice.len()]` for `p.train_cycles` using
/// Stream 3 (`SampleOrder`) shuffled visit order and optional target permutation.
fn train_nn1_standalone(
    p: &Policy,
    slice: &[Session],
    nn1: &mut Graph,
    fold_id: u64,
    record_cycles: bool,
    nn1_input_groups: Option<&[usize]>,
) -> Result<Vec<StandaloneCycleOut>, String> {
    let perm = if p.permute_targets {
        Some(shuffled_indices(slice.len(), p.seed, 101, fold_id))
    } else {
        None
    };
    let mut cycle_rows = Vec::new();
    for cycle in 0..p.train_cycles {
        let births = nn1.grow(p)?;
        let order = shuffled_indices(slice.len(), p.seed, 1, fold_id * 32 + cycle as u64 + 1);
        let mut ticks = 0usize;
        let mut stable = 0usize;
        let mut oscillating = 0usize;
        for &idx in &order {
            let s = nn1.settle(p, &slice[idx].x, true)?;
            ticks += s.ticks;
            stable += usize::from(s.settled);
            oscillating += usize::from(s.oscillating);
            let outcome_idx = perm.as_ref().map_or(idx, |m| m[idx]);
            let mut err = nn1_market_targets(p, &slice[outcome_idx]);
            for (e, v) in err.iter_mut().zip(&s.output) {
                *e -= v;
            }
            nn1.learn(p, &err, p.nn1_learning_rate);
        }
        let pruned = nn1.prune(p);
        if record_cycles {
            let stats = format!(
                r#"{{"sessions":{},"ticks":{ticks},"stable":{stable},"oscillating":{oscillating},"updates":{}}}"#,
                slice.len(),
                slice.len()
            );
            let ledger_json = nn1_input_groups.map(|grp| {
                nn1.cycle_ledger_json(
                    cycle + 1,
                    births,
                    pruned.pruned_edges,
                    pruned.isolated_deaths,
                    p.nn1_initial_neurons,
                    grp,
                    NN1_INPUT_GROUP_LABELS.len(),
                )
            });
            cycle_rows.push(StandaloneCycleOut {
                train_stats_json: stats,
                topo_json: topology_json(nn1, births, pruned),
                pruned,
                ledger_json,
            });
        }
    }
    Ok(cycle_rows)
}

/// Generate strictly causal expanding walk-forward OOF NN1 signals for `train[b1..N]`
/// with purge/embargo `p.oof_embargo_sessions`.
fn generate_oof_nn1_signals(
    p: &Policy,
    train: &[Session],
    inputs: usize,
) -> Result<(usize, Vec<SettleOutcome>, String), String> {
    let n = train.len();
    let k = p.oof_folds;
    let mut bounds = Vec::with_capacity(k + 1);
    for i in 0..=k {
        bounds.push(i * n / k);
    }
    let start_idx = bounds[1];
    if start_idx == 0 || start_idx >= n {
        return Err("insufficient training sessions for OOF partition".into());
    }
    let mut signals = Vec::with_capacity(n - start_idx);
    let mut settled_count = 0usize;
    let mut oscillating_count = 0usize;
    let mut ticks_total = 0usize;
    for fold in 1..k {
        let pred_start = bounds[fold];
        let pred_end = bounds[fold + 1];
        let fit_end = pred_start.saturating_sub(p.oof_embargo_sessions);
        if fit_end == 0 || pred_start >= pred_end {
            return Err("oof_embargo_sessions leaves empty fold training prefix".into());
        }
        let mut fold_nn1 = Graph::new(
            p,
            inputs,
            p.nn1_initial_neurons,
            p.nn1_initial_synapses,
            8,
            1,
            fold as u64,
        )?;
        train_nn1_standalone(
            p,
            &train[..fit_end],
            &mut fold_nn1,
            fold as u64,
            false,
            None,
        )?;
        for d in &train[pred_start..pred_end] {
            let outcome = fold_nn1.settle(p, &d.x, false)?;
            ticks_total += outcome.ticks;
            settled_count += usize::from(outcome.settled);
            oscillating_count += usize::from(outcome.oscillating);
            signals.push(outcome);
        }
    }
    let oof_n = signals.len();
    let oof_json = format!(
        r#"{{"enabled":true,"folds":{k},"embargo_sessions":{},"oof_start_index":{start_idx},"oof_sessions":{oof_n},"oof_nn1_settled":{settled_count},"oof_nn1_oscillating":{oscillating_count},"oof_nn1_mean_ticks":{}}}"#,
        p.oof_embargo_sessions,
        ticks_total as f64 / oof_n.max(1) as f64
    );
    Ok((start_idx, signals, oof_json))
}

#[derive(Clone)]
struct Pair {
    first: Graph,
    second: Graph,
    p2: Policy,
    last_training_outcome: i64,
}

impl Pair {
    fn new(p: &Policy, inputs: usize) -> Result<Self, String> {
        let mut p2 = p.clone();
        p2.target_total_activation = p.nn2_target_total_activation;
        Ok(Self {
            first: Graph::new(
                p,
                inputs,
                p.nn1_initial_neurons,
                p.nn1_initial_synapses,
                8,
                1,
                0,
            )?,
            second: Graph::new(
                &p2,
                NN2_INPUTS,
                p.nn2_initial_neurons,
                p.nn2_initial_synapses,
                4,
                2,
                0,
            )?,
            p2,
            last_training_outcome: 0,
        })
    }

    fn learn_both(&mut self, p: &Policy, f: &Feedback, scale: f32) {
        self.first
            .learn(p, &f.forecast, p.nn1_learning_rate * scale);
        self.second
            .learn(&self.p2, &f.utility, p.nn2_learning_rate * scale);
    }

    /// Chronological training pass for NN2 using strictly precomputed OOF NN1 signals.
    fn train_nn2_on_oof(
        &mut self,
        p: &Policy,
        oof_days: &[Session],
        oof_signals: &[SettleOutcome],
        bellman_table: Option<&[[[f64; 3]; 3]]>,
        perm: Option<&[usize]>,
    ) -> Result<String, String> {
        let mut ledger = Ledger::start(p);
        let mut ticks = 0usize;
        let mut stable = 0usize;
        let mut oscillating = 0usize;
        let mut fallbacks = 0usize;
        for (i, (d, s1)) in oof_days.iter().zip(oof_signals).enumerate() {
            let state2 = build_nn2_input(p, s1, &ledger);
            let s2 = self.second.settle(&self.p2, &state2, true)?;
            ticks += s2.ticks;
            stable += usize::from(s2.settled);
            oscillating += usize::from(s2.oscillating);
            let chosen = choose_action(p, s1, &s2, &ledger, &mut fallbacks);
            let out_idx = perm.map_or(i, |m| m[i]);
            let q_day = bellman_table.map(|tb| &tb[out_idx]);
            let f = build_feedback(
                p,
                &ledger,
                &oof_days[out_idx],
                q_day,
                chosen,
                &s1.output,
                &s2.output,
            );
            let _ = ledger.mark(p, d, chosen)?;
            self.second.learn(&self.p2, &f.utility, p.nn2_learning_rate);
        }
        Ok(format!(
            r#"{{"sessions":{},"ticks":{ticks},"stable":{stable},"oscillating":{oscillating},"unsettled_hold_fallbacks":{fallbacks},"updates":{}}}"#,
            oof_days.len(),
            oof_days.len()
        ))
    }

    /// Joint in-sample training pass (used when `oof_folds == 0` ablation).
    fn train_joint_walk(
        &mut self,
        p: &Policy,
        days: &[Session],
        bellman_table: Option<&[[[f64; 3]; 3]]>,
        perm: Option<&[usize]>,
    ) -> Result<String, String> {
        let mut ledger = Ledger::start(p);
        let mut ticks = [0usize; 2];
        let mut stable = [0usize; 2];
        let mut oscillating = [0usize; 2];
        let mut fallbacks = 0usize;
        for (i, d) in days.iter().enumerate() {
            let s1 = self.first.settle(p, &d.x, true)?;
            let state2 = build_nn2_input(p, &s1, &ledger);
            let s2 = self.second.settle(&self.p2, &state2, true)?;
            for (j, s) in [&s1, &s2].into_iter().enumerate() {
                ticks[j] += s.ticks;
                stable[j] += usize::from(s.settled);
                oscillating[j] += usize::from(s.oscillating);
            }
            let chosen = choose_action(p, &s1, &s2, &ledger, &mut fallbacks);
            let out_idx = perm.map_or(i, |m| m[i]);
            let q_day = bellman_table.map(|tb| &tb[out_idx]);
            let f = build_feedback(
                p,
                &ledger,
                &days[out_idx],
                q_day,
                chosen,
                &s1.output,
                &s2.output,
            );
            let _ = ledger.mark(p, d, chosen)?;
            self.learn_both(p, &f, 1.0);
            self.last_training_outcome = d.times[3];
        }
        Ok(format!(
            r#"{{"sessions":{},"ticks":{ticks:?},"stable":{stable:?},"oscillating":{oscillating:?},"unsettled_hold_fallbacks":{fallbacks},"updates":{}}}"#,
            days.len(),
            days.len()
        ))
    }

    /// Strict prequential test walk: apply delayed prior-day update (if `kappa > 0`) ->
    /// predict -> book fill/PnL -> measure read-only Almeida-Pineda alignment -> queue update.
    fn test_walk(
        &mut self,
        p: &Policy,
        days: &[Session],
        mut observer: Option<&mut WalkDiagCollector>,
    ) -> Result<(String, String, String), String> {
        let pre_test_sha = combined_state_sha256(&self.first, &self.second);
        let mut ledger = Ledger::start(p);
        let mut records = Vec::with_capacity(days.len());
        let mut pending: Option<Feedback> = None;
        let mut ticks = [0usize; 2];
        let mut stable = [0usize; 2];
        let mut oscillating = [0usize; 2];
        let mut fallbacks = 0usize;
        let mut updates = 0usize;
        let mut last_update = self.last_training_outcome;
        let mut prev_chosen: Option<usize> = None;

        let ap_stride = days
            .len()
            .checked_div(p.almeida_pineda_eval_samples)
            .map_or(usize::MAX, |s| s.max(1));
        let mut ap1 = ApAccumulator::default();
        let mut ap2 = ApAccumulator::default();

        for (i, d) in days.iter().enumerate() {
            let mut applied_update_today = false;
            if let Some(f) = pending.take() {
                self.learn_both(p, &f, p.online_test_learning_scale);
                updates += 1;
                applied_update_today = true;
                last_update = days[i - 1].times[3];
            }
            let s1 = self.first.settle(p, &d.x, false)?;
            let state2 = build_nn2_input(p, &s1, &ledger);
            let s2 = self.second.settle(&self.p2, &state2, false)?;
            for (j, s) in [&s1, &s2].into_iter().enumerate() {
                ticks[j] += s.ticks;
                stable[j] += usize::from(s.settled);
                oscillating[j] += usize::from(s.oscillating);
            }
            let chosen = choose_action(p, &s1, &s2, &ledger, &mut fallbacks);
            // No prices or realized labels from this session are read above this line.
            let f = build_feedback(p, &ledger, d, None, chosen, &s1.output, &s2.output);
            let [night, fee, day] = ledger.mark(p, d, chosen)?;
            let switched_today = prev_chosen.is_some_and(|prev| prev != chosen);
            prev_chosen = Some(chosen);

            if let Some(obs) = observer.as_deref_mut() {
                obs.observe_day(
                    p,
                    &self.first,
                    &self.second,
                    &d.date,
                    &s2.output,
                    chosen,
                    switched_today,
                    applied_update_today,
                    ledger.wealth,
                );
            }

            // Inner `< p.almeida_pineda_eval_samples` already blocks sampling when eval_samples == 0.
            if i % ap_stride == 0 {
                if s1.settled && ap1.samples.len() < p.almeida_pineda_eval_samples {
                    ap1.push(self.first.almeida_pineda_alignment(p, &f.forecast)?);
                }
                if s2.settled && ap2.samples.len() < p.almeida_pineda_eval_samples {
                    ap2.push(self.second.almeida_pineda_alignment(&self.p2, &f.utility)?);
                }
            }

            records.push(format!(
                r#"{{"date":"{}","times":{:?},"last_update":{last_update},"target":{chosen},"wealth":{},"overnight":{night},"retention":{fee},"intraday":{day},"ticks":[{},{}],"residual":[{},{}],"hidden_residual":[{},{}],"settled":[{},{}],"oscillating":[{},{}],"forecast":{:?},"policy":{:?},"mistake":{}}}"#,
                d.date,
                d.times,
                ledger.wealth,
                s1.ticks,
                s2.ticks,
                s1.residual,
                s2.residual,
                s1.hidden_residual,
                s2.hidden_residual,
                s1.settled,
                s2.settled,
                s1.oscillating,
                s2.oscillating,
                s1.output,
                s2.output,
                f.mistake
            ));

            if p.online_test_learning_scale > 0.0 {
                let trigger = match p.online_feedback_mode {
                    OnlineFeedbackMode::RelativeHoldRegret => f.mistake,
                    OnlineFeedbackMode::LossOnly => true,
                };
                if trigger {
                    pending = Some(f);
                }
            }
        }
        let post_test_sha = combined_state_sha256(&self.first, &self.second);
        let test_json = format!(
            r#"{{"sessions":{},"ticks":{ticks:?},"stable":{stable:?},"oscillating":{oscillating:?},"unsettled_hold_fallbacks":{fallbacks},"updates":{updates},"model_state_sha256_pre_test":"{pre_test_sha}","model_state_sha256_post_test":"{post_test_sha}"}}"#,
            days.len()
        );
        let ap_json = format!(
            r#"{{"nn1":{},"nn2":{}}}"#,
            ap1.summary_json(),
            ap2.summary_json()
        );
        Ok((test_json, ap_json, records.join(",\n")))
    }
}

fn sorted_f64_quantile(sorted: &[f64], q_num: usize, q_den: usize) -> f64 {
    if sorted.is_empty() {
        return 0.0;
    }
    let last = sorted.len() - 1;
    let pos = (last * q_num) as f64 / q_den.max(1) as f64;
    let lo = pos as usize;
    let hi = (lo + 1).min(last);
    let frac = pos - lo as f64;
    sorted[lo] * (1.0 - frac) + sorted[hi] * frac
}

struct WalkDiagCollector {
    nn1_input_groups: Vec<usize>,
    sessions: usize,
    nn1_active_counts: Vec<usize>,
    nn1_total_act_sum: f64,
    nn1_pop_active_sum: Vec<usize>,
    nn1_pop_act_sum: Vec<f64>,
    nn1_group_drive_sum: Vec<f64>,
    nn2_active_counts: Vec<usize>,
    nn2_total_act_sum: f64,
    nn2_pop_active_sum: Vec<usize>,
    nn2_pop_act_sum: Vec<f64>,
    nn2_group_drive_sum: Vec<f64>,
    nn2_q_sum: [f64; 4],
    nn2_q_max: [f64; 4],
    nn2_q_min: [f64; 4],
    dates: Vec<String>,
    best_margins: Vec<f64>,
    per_asset_margins: [Vec<f64>; 3],
    daily_switched: Vec<bool>,
    daily_updated: Vec<bool>,
    sessions_above_gate: usize,
    switches: usize,
    updates: usize,
    sessions_by_asset: [usize; 3],
    terminal_wealth: f64,
    switch_gate: f64,
}

impl WalkDiagCollector {
    fn new(p: &Policy, nn1_input_groups: Vec<usize>, capacity: usize) -> Self {
        let switch_gate = (p.signal_margin_bps / 10_000.0) * f64::from(p.utility_scale);
        Self {
            nn1_input_groups,
            sessions: 0,
            nn1_active_counts: Vec::with_capacity(capacity),
            nn1_total_act_sum: 0.0,
            nn1_pop_active_sum: vec![0; NN1_REPORT_CORE_POPS + 1],
            nn1_pop_act_sum: vec![0.0; NN1_REPORT_CORE_POPS + 1],
            nn1_group_drive_sum: vec![0.0; NN1_INPUT_GROUP_LABELS.len()],
            nn2_active_counts: Vec::with_capacity(capacity),
            nn2_total_act_sum: 0.0,
            nn2_pop_active_sum: vec![0; NN2_REPORT_CORE_POPS + 1],
            nn2_pop_act_sum: vec![0.0; NN2_REPORT_CORE_POPS + 1],
            nn2_group_drive_sum: vec![0.0; NN2_INPUT_GROUP_LABELS.len()],
            nn2_q_sum: [0.0; 4],
            nn2_q_max: [f64::NEG_INFINITY; 4],
            nn2_q_min: [f64::INFINITY; 4],
            dates: Vec::with_capacity(capacity),
            best_margins: Vec::with_capacity(capacity),
            per_asset_margins: [
                Vec::with_capacity(capacity),
                Vec::with_capacity(capacity),
                Vec::with_capacity(capacity),
            ],
            daily_switched: Vec::with_capacity(capacity),
            daily_updated: Vec::with_capacity(capacity),
            sessions_above_gate: 0,
            switches: 0,
            updates: 0,
            sessions_by_asset: [0; 3],
            terminal_wealth: p.initial_wealth,
            switch_gate,
        }
    }

    #[allow(clippy::too_many_arguments)]
    fn observe_day(
        &mut self,
        p: &Policy,
        nn1: &Graph,
        nn2: &Graph,
        date: &str,
        q_out: &[f32],
        chosen: usize,
        switched_today: bool,
        updated_today: bool,
        wealth: f64,
    ) {
        self.sessions += 1;
        let (act1, sum1, pop_c1, pop_s1) =
            nn1.active_hidden_stats(p.nn1_initial_neurons, NN1_REPORT_CORE_POPS);
        self.nn1_active_counts.push(act1);
        self.nn1_total_act_sum += sum1;
        for (dst, &v) in self.nn1_pop_active_sum.iter_mut().zip(&pop_c1) {
            *dst += v;
        }
        for (dst, &v) in self.nn1_pop_act_sum.iter_mut().zip(&pop_s1) {
            *dst += v;
        }
        let drv1 = nn1.input_group_drive(&self.nn1_input_groups, NN1_INPUT_GROUP_LABELS.len());
        for (dst, &v) in self.nn1_group_drive_sum.iter_mut().zip(&drv1) {
            *dst += v;
        }

        let (act2, sum2, pop_c2, pop_s2) =
            nn2.active_hidden_stats(p.nn2_initial_neurons, NN2_REPORT_CORE_POPS);
        self.nn2_active_counts.push(act2);
        self.nn2_total_act_sum += sum2;
        for (dst, &v) in self.nn2_pop_active_sum.iter_mut().zip(&pop_c2) {
            *dst += v;
        }
        for (dst, &v) in self.nn2_pop_act_sum.iter_mut().zip(&pop_s2) {
            *dst += v;
        }
        let drv2 = nn2.input_group_drive(&NN2_INPUT_GROUP_OF, NN2_INPUT_GROUP_LABELS.len());
        for (dst, &v) in self.nn2_group_drive_sum.iter_mut().zip(&drv2) {
            *dst += v;
        }

        for k in 0..4 {
            let qv = f64::from(q_out[k]);
            self.nn2_q_sum[k] += qv;
            self.nn2_q_max[k] = self.nn2_q_max[k].max(qv);
            self.nn2_q_min[k] = self.nn2_q_min[k].min(qv);
        }
        let q_hold = f64::from(q_out[0]);
        let mut best_margin = f64::NEG_INFINITY;
        for a in 0..3 {
            let m = f64::from(q_out[a + 1]) - q_hold;
            self.per_asset_margins[a].push(m);
            best_margin = best_margin.max(m);
        }
        if best_margin > self.switch_gate {
            self.sessions_above_gate += 1;
        }
        self.dates.push(date.to_owned());
        self.best_margins.push(best_margin);
        self.daily_switched.push(switched_today);
        self.daily_updated.push(updated_today);
        self.switches += usize::from(switched_today);
        self.updates += usize::from(updated_today);
        if chosen < 3 {
            self.sessions_by_asset[chosen] += 1;
        }
        self.terminal_wealth = wealth;
    }

    fn summary_json(&self, window_bins: usize) -> String {
        let n = self.sessions.max(1) as f64;
        let fmt_active = |counts: &[usize],
                          act_sum: f64,
                          pop_c: &[usize],
                          pop_s: &[f64],
                          drv: &[f64]| {
            let min_c = counts.iter().copied().min().unwrap_or(0);
            let max_c = counts.iter().copied().max().unwrap_or(0);
            let mean_c = counts.iter().sum::<usize>() as f64 / n;
            let mean_tot = act_sum / n;
            let pc: Vec<String> = pop_c.iter().map(|&c| format!("{}", c as f64 / n)).collect();
            let ps: Vec<String> = pop_s.iter().map(|&s| format!("{}", s / n)).collect();
            let dr: Vec<String> = drv.iter().map(|&d| format!("{}", d / n)).collect();
            format!(
                r#"{{"min_active_neurons":{min_c},"mean_active_neurons":{mean_c},"max_active_neurons":{max_c},"mean_total_activation":{mean_tot},"pop_mean_active_neurons":[{}],"pop_mean_activation":[{}],"input_group_mean_abs_drive":[{}]}}"#,
                pc.join(","),
                ps.join(","),
                dr.join(","),
            )
        };

        let nn1_act_json = fmt_active(
            &self.nn1_active_counts,
            self.nn1_total_act_sum,
            &self.nn1_pop_active_sum,
            &self.nn1_pop_act_sum,
            &self.nn1_group_drive_sum,
        );
        let nn2_act_json = fmt_active(
            &self.nn2_active_counts,
            self.nn2_total_act_sum,
            &self.nn2_pop_active_sum,
            &self.nn2_pop_act_sum,
            &self.nn2_group_drive_sum,
        );

        let mut sorted_m = self.best_margins.clone();
        sorted_m.sort_by(f64::total_cmp);
        let m_min = sorted_m.first().copied().unwrap_or(0.0);
        let m_max = sorted_m.last().copied().unwrap_or(0.0);
        // Empty f64 sums produce -0.0. Preserve the original JSON spelling `0` for empty walks.
        let margin_mean = |values: &[f64]| {
            if values.is_empty() {
                0.0
            } else {
                values.iter().sum::<f64>() / n
            }
        };
        let m_mean = margin_mean(&self.best_margins);
        let m_p05 = sorted_f64_quantile(&sorted_m, 5, 100);
        let m_p25 = sorted_f64_quantile(&sorted_m, 25, 100);
        let m_med = sorted_f64_quantile(&sorted_m, 50, 100);
        let m_p75 = sorted_f64_quantile(&sorted_m, 75, 100);
        let m_p95 = sorted_f64_quantile(&sorted_m, 95, 100);

        let mut asset_m_json = Vec::with_capacity(3);
        for (a, name) in ["BTC", "MSCI", "BIL"].iter().enumerate() {
            let mut sm = self.per_asset_margins[a].clone();
            sm.sort_by(f64::total_cmp);
            let amin = sm.first().copied().unwrap_or(0.0);
            let amax = sm.last().copied().unwrap_or(0.0);
            let amean = margin_mean(&self.per_asset_margins[a]);
            let ap95 = sorted_f64_quantile(&sm, 95, 100);
            let above = self.per_asset_margins[a]
                .iter()
                .filter(|&&v| v > self.switch_gate)
                .count();
            asset_m_json.push(format!(
                r#"{{"asset":"{name}","min":{amin},"mean":{amean},"p95":{ap95},"max":{amax},"sessions_above_gate":{above}}}"#
            ));
        }

        let q_mean: Vec<String> = self
            .nn2_q_sum
            .iter()
            .map(|&v| format!("{}", v / n))
            .collect();
        let q_min: Vec<String> = self
            .nn2_q_min
            .iter()
            .map(|&v| format!("{}", if v.is_finite() { v } else { 0.0 }))
            .collect();
        let q_max: Vec<String> = self
            .nn2_q_max
            .iter()
            .map(|&v| format!("{}", if v.is_finite() { v } else { 0.0 }))
            .collect();

        let bins = self.sessions.min(window_bins.max(1));
        let mut windows_json = Vec::with_capacity(bins);
        for b in 0..bins {
            let lo = b * self.sessions / bins;
            let hi = (b + 1) * self.sessions / bins;
            if lo >= hi {
                continue;
            }
            let mut wm = self.best_margins[lo..hi].to_vec();
            wm.sort_by(f64::total_cmp);
            let wmin = wm.first().copied().unwrap_or(0.0);
            let wmax = wm.last().copied().unwrap_or(0.0);
            let wmed = sorted_f64_quantile(&wm, 50, 100);
            let wp90 = sorted_f64_quantile(&wm, 90, 100);
            let w_above = self.best_margins[lo..hi]
                .iter()
                .filter(|&&v| v > self.switch_gate)
                .count();
            let w_sw = self.daily_switched[lo..hi].iter().filter(|&&s| s).count();
            let w_up = self.daily_updated[lo..hi].iter().filter(|&&u| u).count();
            windows_json.push(format!(
                r#"{{"window":{b},"start_date":"{}","end_date":"{}","sessions":{},"min_margin":{wmin},"median_margin":{wmed},"p90_margin":{wp90},"max_margin":{wmax},"sessions_above_gate":{w_above},"switches":{w_sw},"updates":{w_up}}}"#,
                self.dates[lo],
                self.dates[hi - 1],
                hi - lo
            ));
        }

        format!(
            r#"{{"sessions":{},"updates":{},"switches":{},"terminal_wealth":{},"sessions_by_asset":[{},{},{}],"switch_gate":{},"nn1_equilibrium":{nn1_act_json},"nn2_equilibrium":{nn2_act_json},"nn2_action_scores":{{"labels":["q0_hold","q1_btc","q2_msci","q3_bil"],"min":[{}],"mean":[{}],"max":[{}]}},"nn2_decision_margin":{{"min":{m_min},"p05":{m_p05},"p25":{m_p25},"median":{m_med},"mean":{m_mean},"p75":{m_p75},"p95":{m_p95},"max":{m_max},"sessions_above_gate":{},"by_asset":[{}],"windows":[{}]}}"#,
            self.sessions,
            self.updates,
            self.switches,
            self.terminal_wealth,
            self.sessions_by_asset[0],
            self.sessions_by_asset[1],
            self.sessions_by_asset[2],
            self.switch_gate,
            q_min.join(","),
            q_mean.join(","),
            q_max.join(","),
            self.sessions_above_gate,
            asset_m_json.join(","),
            windows_json.join(","),
        ) + "}"
    }
}

fn build_nn1_input_group_map(
    panel: &str,
    p: &Policy,
    expected_inputs: usize,
) -> Result<(Vec<usize>, String), String> {
    let header = panel.lines().next().ok_or("empty panel")?;
    let names: Vec<&str> = header.split(',').collect();
    if names.len() < 23 {
        return Err("invalid panel header".into());
    }
    let aux_names = &names[23..];
    let fast_max = (p.volume_lookback / 4).max(1);
    let med_max = (p.drawdown_lookback / 4).max(fast_max.saturating_add(1));

    let mut group_of = Vec::with_capacity(expected_inputs);
    let mut signal_channels = 0usize;
    let mut mask_age_src_channels = 0usize;
    let mut fast_buckets = 0usize;
    let mut med_buckets = 0usize;
    let mut slow_buckets = 0usize;

    for &len in &p.bucket_lengths_sessions {
        let price_grp = if len <= fast_max {
            fast_buckets += 1;
            0
        } else if len <= med_max {
            med_buckets += 1;
            1
        } else {
            slow_buckets += 1;
            2
        };
        for _asset in 0..3 {
            // [mean_return, rms_vol, downside_rms, log_rel_vol, vol_x_ret, hl_range, drawdown, ret_avail, vol_avail, ret_age]
            group_of.extend_from_slice(&[
                price_grp, price_grp, price_grp, 3, 3, price_grp, price_grp, 4, 4, 4,
            ]);
            signal_channels += 7;
            mask_age_src_channels += 3;
        }
        // 3 pairwise return correlations: (BTC,MSCI), (BTC,BIL), (MSCI,BIL)
        group_of.extend_from_slice(&[3, 3, 3]);
        signal_channels += 3;
        for &aux_col in aux_names {
            if aux_col.starts_with("src_") {
                group_of.extend_from_slice(&[4, 4, 4]);
                mask_age_src_channels += 3;
            } else {
                group_of.extend_from_slice(&[3, 4, 4]);
                signal_channels += 1;
                mask_age_src_channels += 2;
            }
        }
    }
    if group_of.len() != expected_inputs {
        return Err("input group classification length mismatch".into());
    }
    let mut grp_counts = [0usize; 5];
    for &g in &group_of {
        grp_counts[g] += 1;
    }
    let src_cols: Vec<String> = aux_names
        .iter()
        .filter(|n| n.starts_with("src_"))
        .map(|n| format!(r#""{n}""#))
        .collect();
    let macro_cols: Vec<String> = aux_names
        .iter()
        .filter(|n| !n.starts_with("src_"))
        .map(|n| format!(r#""{n}""#))
        .collect();
    let buckets_str: Vec<String> = p
        .bucket_lengths_sessions
        .iter()
        .map(|b| format!("{b}"))
        .collect();
    let lookback: usize = p.bucket_lengths_sessions.iter().sum();
    let per_bucket = expected_inputs / p.bucket_lengths_sessions.len().max(1);

    let schema_json = format!(
        r#"{{"total_channels":{expected_inputs},"bucket_count":{},"bucket_lengths_sessions":[{}],"lookback_sessions":{lookback},"channels_per_bucket":{per_bucket},"fast_max_sessions":{fast_max},"medium_max_sessions":{med_max},"bucket_split":[{fast_buckets},{med_buckets},{slow_buckets}],"signal_channels":{signal_channels},"mask_age_source_id_channels":{mask_age_src_channels},"macro_diff_columns":[{}],"source_id_columns":[{}],"super_nodes":[{{"id":0,"label":"{}","channels":{},"description":"Fast 1..={fast_max}d asset returns, RMS vol, downside RMS, Parkinson HL range, and 252d drawdown"}},{{"id":1,"label":"{}","channels":{},"description":"Medium {}..={med_max}d asset returns, trend, RMS/downside vol, HL range, and drawdown"}},{{"id":2,"label":"{}","channels":{},"description":"Slow >{med_max}d multi-quarter/annual cycle returns, range, and 252d drawdown"}},{{"id":3,"label":"{}","channels":{},"description":"Log relative volume, volume-return co-movement, 3 cross-asset correlations, and macro/liquidity asinh diffs"}},{{"id":4,"label":"{}","channels":{},"description":"Observation-availability fractions, trailing staleness ages, and explicit src_* source-ID channels (100% of mask_only inputs)"}}]}}"#,
        p.bucket_lengths_sessions.len(),
        buckets_str.join(","),
        macro_cols.join(","),
        src_cols.join(","),
        NN1_INPUT_GROUP_LABELS[0],
        grp_counts[0],
        NN1_INPUT_GROUP_LABELS[1],
        grp_counts[1],
        fast_max + 1,
        NN1_INPUT_GROUP_LABELS[2],
        grp_counts[2],
        NN1_INPUT_GROUP_LABELS[3],
        grp_counts[3],
        NN1_INPUT_GROUP_LABELS[4],
        grp_counts[4],
    );
    Ok((group_of, schema_json))
}

fn build_nn2_input_schema_json() -> String {
    let ch_items: Vec<String> = NN2_CHANNEL_NAMES
        .iter()
        .enumerate()
        .map(|(idx, name)| {
            let g = NN2_INPUT_GROUP_OF[idx];
            format!(
                r#"{{"channel":{idx},"name":"{name}","group":{g},"group_label":"{}"}}"#,
                NN2_INPUT_GROUP_LABELS[g]
            )
        })
        .collect();
    format!(
        r#"{{"total_channels":{NN2_INPUTS},"channels":[{}],"super_nodes":[{{"id":0,"label":"{}","channels":12,"description":"8 purged-OOF NN1 sensory forecasts/advantages + 4 NN1 settling & conviction diagnostics (tick_frac, residual, unsettled_flag, top2_spread)"}},{{"id":1,"label":"{}","channels":3,"description":"Current one-hot portfolio holding weights (w_BTC, w_MSCI, w_BIL)"}},{{"id":2,"label":"{}","channels":2,"description":"Exponentially smoothed switching turnover (alpha=0.05) and current portfolio drawdown from peak"}}]}}"#,
        ch_items.join(","),
        NN2_INPUT_GROUP_LABELS[0],
        NN2_INPUT_GROUP_LABELS[1],
        NN2_INPUT_GROUP_LABELS[2],
    )
}

fn make_snapshot_specs<'a>(
    p: &Policy,
    nn1_grp: &'a [usize],
) -> (GraphSnapshotSpec<'a>, GraphSnapshotSpec<'static>) {
    (
        GraphSnapshotSpec {
            initial_hidden: p.nn1_initial_neurons,
            n_core_pops: NN1_REPORT_CORE_POPS,
            pop_labels: &NN1_POP_LABELS,
            input_group_of: nn1_grp,
            input_group_labels: &NN1_INPUT_GROUP_LABELS,
            input_channel_names: None,
            output_labels: &NN1_OUTPUT_LABELS,
        },
        GraphSnapshotSpec {
            initial_hidden: p.nn2_initial_neurons,
            n_core_pops: NN2_REPORT_CORE_POPS,
            pop_labels: &NN2_POP_LABELS,
            input_group_of: &NN2_INPUT_GROUP_OF,
            input_group_labels: &NN2_INPUT_GROUP_LABELS,
            input_channel_names: Some(&NN2_CHANNEL_NAMES),
            output_labels: &NN2_OUTPUT_LABELS,
        },
    )
}

fn run_internal(
    policy: &str,
    panel: &str,
    capture_snapshot: bool,
) -> Result<(String, Option<String>), String> {
    let p = Policy::parse(policy)?;
    let (train, test) = prepare(panel, &p)?;
    let inputs = train[0].x.len();
    let max_h1 = p.max_hidden_after_growth(p.nn1_initial_neurons);
    let max_h2 = p.max_hidden_after_growth(p.nn2_initial_neurons);
    if inputs.saturating_add(max_h1) > usize::from(u16::MAX)
        || NN2_INPUTS.saturating_add(max_h2) > usize::from(u16::MAX)
    {
        return Err("inputs plus max hidden neurons exceeds u16 CSR capacity".into());
    }
    let snap_ctx = if capture_snapshot {
        Some(build_nn1_input_group_map(panel, &p, inputs)?)
    } else {
        None
    };

    let mut pair = Pair::new(&p, inputs)?;
    pair.last_training_outcome = train
        .last()
        .ok_or_else(|| "empty training partition".to_owned())?
        .times[3];

    let mut cycle_ledger_entries: Vec<String> = Vec::new();
    let initial_snapshot_json = if let Some((ref nn1_grp, _)) = snap_ctx {
        let (spec1, spec2) = make_snapshot_specs(&p, nn1_grp);
        let init_sha = combined_state_sha256(&pair.first, &pair.second);
        let l1 = pair.first.cycle_ledger_json(
            0,
            0,
            0,
            0,
            p.nn1_initial_neurons,
            nn1_grp,
            NN1_INPUT_GROUP_LABELS.len(),
        );
        let l2 = pair.second.cycle_ledger_json(
            0,
            0,
            0,
            0,
            p.nn2_initial_neurons,
            &NN2_INPUT_GROUP_OF,
            NN2_INPUT_GROUP_LABELS.len(),
        );
        cycle_ledger_entries.push(format!(r#"{{"cycle":0,"nn1":{l1},"nn2":{l2}}}"#));
        Some(format!(
            r#"{{"cycle":0,"combined_state_sha256":"{init_sha}","nn1":{},"nn2":{}}}"#,
            pair.first.architecture_snapshot_json(&spec1, 0),
            pair.second.architecture_snapshot_json(&spec2, 0),
        ))
    } else {
        None
    };

    let mut cum_pruned_nn1 = 0usize;
    let mut cum_pruned_nn2 = 0usize;
    let mut cycles = Vec::new();
    let oof_json = if p.oof_folds >= 2 {
        let (oof_start, oof_signals, oof_diag) = generate_oof_nn1_signals(&p, &train, inputs)?;
        let oof_days = &train[oof_start..];
        let bellman_oof =
            (p.teacher_mode == TeacherMode::BellmanDp).then(|| bellman_dp_table(&p, oof_days));
        let perm_oof = p
            .permute_targets
            .then(|| shuffled_indices(oof_days.len(), p.seed, 202, 0));
        let nn1_cycles = train_nn1_standalone(
            &p,
            &train,
            &mut pair.first,
            0,
            true,
            snap_ctx.as_ref().map(|(g, _)| g.as_slice()),
        )?;
        for (cycle_idx, c1) in nn1_cycles.into_iter().enumerate() {
            cum_pruned_nn1 += c1.pruned.pruned_edges;
            let births2 = pair.second.grow(&pair.p2)?;
            let nn2_train_stats = pair.train_nn2_on_oof(
                &p,
                oof_days,
                &oof_signals,
                bellman_oof.as_deref(),
                perm_oof.as_deref(),
            )?;
            let died2 = pair.second.prune(&pair.p2);
            cum_pruned_nn2 += died2.pruned_edges;
            if let Some(l1) = c1.ledger_json {
                let l2 = pair.second.cycle_ledger_json(
                    cycle_idx + 1,
                    births2,
                    died2.pruned_edges,
                    died2.isolated_deaths,
                    p.nn2_initial_neurons,
                    &NN2_INPUT_GROUP_OF,
                    NN2_INPUT_GROUP_LABELS.len(),
                );
                cycle_ledger_entries.push(format!(
                    r#"{{"cycle":{},"nn1":{l1},"nn2":{l2}}}"#,
                    cycle_idx + 1
                ));
            }
            cycles.push(format!(
                r#"{{"cycle":{},"nn1_training":{},"nn2_training":{nn2_train_stats},"nn1":{},"nn2":{}}}"#,
                cycle_idx + 1,
                c1.train_stats_json,
                c1.topo_json,
                topology_json(&pair.second, births2, died2)
            ));
        }
        oof_diag
    } else {
        let bellman_all =
            (p.teacher_mode == TeacherMode::BellmanDp).then(|| bellman_dp_table(&p, &train));
        let perm_all = p
            .permute_targets
            .then(|| shuffled_indices(train.len(), p.seed, 202, 0));
        for cycle_idx in 0..p.train_cycles {
            let births1 = pair.first.grow(&p)?;
            let births2 = pair.second.grow(&pair.p2)?;
            let stats =
                pair.train_joint_walk(&p, &train, bellman_all.as_deref(), perm_all.as_deref())?;
            let died1 = pair.first.prune(&p);
            let died2 = pair.second.prune(&pair.p2);
            cum_pruned_nn1 += died1.pruned_edges;
            cum_pruned_nn2 += died2.pruned_edges;
            if let Some((ref nn1_grp, _)) = snap_ctx {
                let l1 = pair.first.cycle_ledger_json(
                    cycle_idx + 1,
                    births1,
                    died1.pruned_edges,
                    died1.isolated_deaths,
                    p.nn1_initial_neurons,
                    nn1_grp,
                    NN1_INPUT_GROUP_LABELS.len(),
                );
                let l2 = pair.second.cycle_ledger_json(
                    cycle_idx + 1,
                    births2,
                    died2.pruned_edges,
                    died2.isolated_deaths,
                    p.nn2_initial_neurons,
                    &NN2_INPUT_GROUP_OF,
                    NN2_INPUT_GROUP_LABELS.len(),
                );
                cycle_ledger_entries.push(format!(
                    r#"{{"cycle":{},"nn1":{l1},"nn2":{l2}}}"#,
                    cycle_idx + 1
                ));
            }
            cycles.push(format!(
                r#"{{"cycle":{},"training":{stats},"nn1":{},"nn2":{}}}"#,
                cycle_idx + 1,
                topology_json(&pair.first, births1, died1),
                topology_json(&pair.second, births2, died2)
            ));
        }
        r#"{"enabled":false,"folds":0,"embargo_sessions":0,"oof_start_index":0,"oof_sessions":0,"oof_nn1_settled":0,"oof_nn1_oscillating":0,"oof_nn1_mean_ticks":0.0}"#.into()
    };

    let fp1 = pair.first.memory_footprint();
    let fp2 = pair.second.memory_footprint();
    let combined_bytes = fp1.total_bytes + fp2.total_bytes;
    let combined_l2_fraction = combined_bytes as f64 / p.l2_cache_budget_bytes as f64;
    let footprint_json = format!(
        r#"{{"l2_cache_budget_bytes":{},"combined_bytes":{combined_bytes},"combined_l2_fraction":{combined_l2_fraction},"nn1":{},"nn2":{}}}"#,
        p.l2_cache_budget_bytes,
        fp1.to_json(p.l2_cache_budget_bytes),
        fp2.to_json(p.l2_cache_budget_bytes)
    );

    const SNAPSHOT_TIMELINE_WINDOWS: usize = 28;
    let trained_pre_test_json = if let Some((ref nn1_grp, _)) = snap_ctx {
        let (spec1, spec2) = make_snapshot_specs(&p, nn1_grp);
        let pre_sha = combined_state_sha256(&pair.first, &pair.second);

        let mut frozen_pair = pair.clone();
        let mut frozen_p = p.clone();
        frozen_p.online_test_learning_scale = 0.0;
        let mut frozen_obs = WalkDiagCollector::new(&frozen_p, nn1_grp.clone(), test.len());
        let _ = frozen_pair.test_walk(&frozen_p, &test, Some(&mut frozen_obs))?;

        let mut loss_only_pair = pair.clone();
        let mut loss_only_p = p.clone();
        loss_only_p.online_feedback_mode = OnlineFeedbackMode::LossOnly;
        let mut loss_only_obs = WalkDiagCollector::new(&loss_only_p, nn1_grp.clone(), test.len());
        let _ = loss_only_pair.test_walk(&loss_only_p, &test, Some(&mut loss_only_obs))?;

        Some(format!(
            r#"{{"cycle":{},"combined_state_sha256":"{pre_sha}","nn1":{},"nn2":{},"frozen_test_diagnostics":{},"loss_only_test_diagnostics":{}}}"#,
            p.train_cycles,
            pair.first
                .architecture_snapshot_json(&spec1, cum_pruned_nn1),
            pair.second
                .architecture_snapshot_json(&spec2, cum_pruned_nn2),
            frozen_obs.summary_json(SNAPSHOT_TIMELINE_WINDOWS),
            loss_only_obs.summary_json(SNAPSHOT_TIMELINE_WINDOWS),
        ))
    } else {
        None
    };

    let mut online_obs = snap_ctx
        .as_ref()
        .map(|(nn1_grp, _)| WalkDiagCollector::new(&p, nn1_grp.clone(), test.len()));
    let (test_stats, ap_json, records) = pair.test_walk(&p, &test, online_obs.as_mut())?;

    let config_sha = sha256_hex(policy.as_bytes());
    let dataset_sha = sha256_hex(panel.as_bytes());
    let schema_sha = sha256_hex(SCHEMA.as_bytes());

    let snapshot_out = if let (
        Some((nn1_grp, nn1_schema_json)),
        Some(init_json),
        Some(pre_json),
        Some(obs),
    ) = (
        &snap_ctx,
        initial_snapshot_json,
        trained_pre_test_json,
        online_obs,
    ) {
        let (spec1, spec2) = make_snapshot_specs(&p, nn1_grp);
        let post_sha = combined_state_sha256(&pair.first, &pair.second);
        let post_json = format!(
            r#"{{"end_date":"{}","combined_state_sha256":"{post_sha}","nn1":{},"nn2":{},"online_test_diagnostics":{}}}"#,
            test.last().map_or("", |d| d.date.as_str()),
            pair.first
                .architecture_snapshot_json(&spec1, cum_pruned_nn1),
            pair.second
                .architecture_snapshot_json(&spec2, cum_pruned_nn2),
            obs.summary_json(SNAPSHOT_TIMELINE_WINDOWS),
        );
        let switch_gate = (p.signal_margin_bps / 10_000.0) * f64::from(p.utility_scale);
        let raw_snap = format!(
            r#"{{"snapshot_schema_version":"1.0.0","config_sha256":"{config_sha}","dataset_manifest_sha256":"{dataset_sha}","schema_sha256":"{schema_sha}","seed_hex":"{}","crate_version":"{}","target_triple":"{}","policy_summary":{{"propagation_mode":"{}","teacher_mode":"{}","online_feedback_mode":"{}","nn1_initial_neurons":{},"nn1_initial_synapses":{},"nn2_initial_neurons":{},"nn2_initial_synapses":{},"neurogenesis_fraction":{},"growth_edges_per_direction":{},"synapse_prune_fraction":{},"grace_cycles":{},"min_propagation_ticks":{},"max_propagation_ticks":{},"leak_alpha":{},"stability_epsilon":{},"target_total_activation":{},"nn2_target_total_activation":{},"homeostatic_threshold_rate":{},"initial_weight_scale":{},"initial_bias":{},"feedback_scale":{},"train_cycles":{},"oof_folds":{},"oof_embargo_sessions":{},"nn1_learning_rate":{},"nn2_learning_rate":{},"weight_decay":{},"online_test_learning_scale":{},"signal_margin_bps":{},"utility_scale":{},"scaled_switch_gate":{switch_gate},"train_sessions":{},"test_sessions":{}}},"nn1_input_schema":{nn1_schema_json},"nn2_input_schema":{},"memory_footprint":{footprint_json},"oof":{oof_json},"almeida_pineda":{ap_json},"initial":{init_json},"cycle_ledger":[{}],"trained_pre_test":{pre_json},"post_test_online":{post_json}}}"#,
            p.seed_hex,
            crate_version(),
            crate_target_triple(),
            p.propagation_mode.as_str(),
            p.teacher_mode.as_str(),
            p.online_feedback_mode.as_str(),
            p.nn1_initial_neurons,
            p.nn1_initial_synapses,
            p.nn2_initial_neurons,
            p.nn2_initial_synapses,
            p.neurogenesis_fraction,
            p.growth_edges_per_direction,
            p.synapse_prune_fraction,
            p.grace_cycles,
            p.min_propagation_ticks,
            p.max_propagation_ticks,
            p.leak_alpha,
            p.stability_epsilon,
            p.target_total_activation,
            p.nn2_target_total_activation,
            p.homeostatic_threshold_rate,
            p.initial_weight_scale,
            p.initial_bias,
            p.feedback_scale,
            p.train_cycles,
            p.oof_folds,
            p.oof_embargo_sessions,
            p.nn1_learning_rate,
            p.nn2_learning_rate,
            p.weight_decay,
            p.online_test_learning_scale,
            p.signal_margin_bps,
            p.utility_scale,
            train.len(),
            test.len(),
            build_nn2_input_schema_json(),
            cycle_ledger_entries.join(","),
        );
        let parsed = parse_wire_json(&raw_snap, 32).map_err(|e| e.to_string())?;
        Some(parsed.to_pretty_json().map_err(|e| e.to_string())?)
    } else {
        None
    };

    let receipt = format!(
        r#"{{"config_sha256":"{config_sha}","dataset_manifest_sha256":"{dataset_sha}","schema_sha256":"{schema_sha}","seed_hex":"{}","crate_version":"{}","target_triple":"{}","propagation_mode":"{}","teacher_mode":"{}","online_feedback_mode":"{}","inputs":{inputs},"nn2_inputs":{NN2_INPUTS},"memory_footprint":{footprint_json},"oof":{oof_json},"almeida_pineda":{ap_json},"cycles":[{}],"test":{test_stats},"daily":[{records}]}}"#,
        p.seed_hex,
        crate_version(),
        crate_target_triple(),
        p.propagation_mode.as_str(),
        p.teacher_mode.as_str(),
        p.online_feedback_mode.as_str(),
        cycles.join(",")
    );
    Ok((receipt, snapshot_out))
}

/// Train both networks and return a deterministic JSON receipt and daily trace.
/// The panel itself is the run's single-file dataset manifest. The schema is
/// embedded so a caller cannot silently widen parameter bounds at runtime.
///
/// # Errors
/// Returns a diagnostic for malformed input, insufficient history, u16 CSR
/// overflow, collapsed graph, invalid timestamps, or non-finite arithmetic.
pub fn run(policy: &str, panel: &str) -> Result<String, String> {
    run_internal(policy, panel, false).map(|(receipt, _)| receipt)
}

/// Train both networks identically to [`run`] while also capturing read-only
/// grouped architectural graph snapshots at `Cycle 0` (`initial`), `Cycle N`
/// (`trained_pre_test`, including frozen and loss-only shadow margin audits),
/// and the end of the online prequential test walk (`post_test_online`).
///
/// The emitted `(receipt_json, architecture_snapshot_json)` pair guarantees that
/// `receipt_json` is byte-for-byte identical to [`run`].
///
/// # Errors
/// Returns a diagnostic for malformed input, insufficient history, u16 CSR
/// overflow, collapsed graph, invalid timestamps, non-finite arithmetic, or
/// wire-JSON validation failure.
pub fn run_with_architecture_snapshot(
    policy: &str,
    panel: &str,
) -> Result<(String, String), String> {
    let (receipt, snapshot) = run_internal(policy, panel, true)?;
    let snapshot = snapshot.ok_or_else(|| "missing architecture snapshot payload".to_owned())?;
    Ok((receipt, snapshot))
}

/// Observe one self-loop and one readout before and after the production learning step.
/// Kept separate from experiment runs so integration tests need no mutable graph access.
///
/// # Errors
/// Returns a diagnostic for an invalid policy, graph, or activation.
#[doc(hidden)]
pub fn two_synapse_snapshots(policy: &str, error: f32) -> Result<[String; 2], String> {
    let p = Policy::parse(policy)?;
    let mut graph = Graph::new(&p, 1, 1, 2, 1, 1, 0)?;
    let spec = GraphSnapshotSpec {
        initial_hidden: 1,
        n_core_pops: 1,
        pop_labels: &["cell", "new"],
        input_group_of: &[0],
        input_group_labels: &["input"],
        input_channel_names: None,
        output_labels: &["readout"],
    };
    graph.settle(&p, &[0.0], false)?;
    let before = graph.architecture_snapshot_json(&spec, 0);
    graph.learn(&p, &[error], p.nn1_learning_rate);
    Ok([before, graph.architecture_snapshot_json(&spec, 0)])
}

/// Return the NN1 targets for the first holdout session without training either graph.
///
/// # Errors
/// Returns a diagnostic for an invalid policy or panel.
#[doc(hidden)]
pub fn first_market_targets(policy: &str, panel: &str) -> Result<[f32; 8], String> {
    let p = Policy::parse(policy)?;
    let (_, test) = prepare(panel, &p)?;
    Ok(nn1_market_targets(&p, &test[0]))
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::wire_json::{WireJsonValue as Value, parse_wire_json};
    use proptest::prelude::*;

    const CFG: &str = include_str!("../../../../configuration/fixtures/coupled-nn-small.json");
    const CSV: &str = include_str!("../../../../configuration/fixtures/coupled-nn.csv");

    fn receipt(c: &str, csv: &str) -> Value {
        parse_wire_json(&run(c, csv).unwrap(), 16).unwrap()
    }

    #[test]
    fn prefix_invariant_step2_fee_ledger_matches_exact_usd_with_zero_hold_fee() {
        let p = Policy::parse(CFG).unwrap();
        let btc = one_hot(0);
        let world = one_hot(1);
        let replay = |terminal| {
            let mut holding = [0.0; 3];
            let mut wealth = p.initial_wealth;
            [btc, world, terminal].map(|new| {
                wealth *= retention(holding, new, p.costs);
                holding = new;
                wealth
            })
        };
        let discrete_path = replay(world);
        let fractional_path = replay([0.5, 0.5, 0.0]);
        // Exact step-2 prefix invariance: 0.0 USD difference regardless of step-3 mix.
        assert_eq!(discrete_path[1] - fractional_path[1], 0.0);
        // Step 0: $100,000 * (1 - 0.0020) = $99,800.00.
        assert!((discrete_path[0] - 99_800.0).abs() < 1e-10);
        // Step 1: $99,800 * (1 - 0.0020) * (1 - 0.0005) = $99,550.5998 exact two-side self-financing.
        let expected_step1 = 100_000.0 * 0.998 * 0.998 * 0.9995;
        assert!((discrete_path[1] - expected_step1).abs() < 1e-10);
        // HOLD on step 2 mutates zero shares and charges exactly zero fee.
        assert_eq!(discrete_path[2], discrete_path[1]);
        assert!(fractional_path[2] < discrete_path[2]);
    }

    #[test]
    fn overnight_plus_ten_intraday_minus_ten_loses_one_percent() {
        let p = Policy::parse(CFG).unwrap();
        let (_, mut days) = prepare(CSV, &p).unwrap();
        let mut ledger = Ledger::start(&p);
        ledger.position = Some(0);
        days[0].overnight[0] = 1.1;
        days[0].intraday[0] = 0.9;
        ledger.mark(&p, &days[0], 0).unwrap();
        assert!((ledger.wealth / p.initial_wealth - 0.99).abs() < 1e-12);
        ledger.wealth = f64::INFINITY;
        assert!(ledger.mark(&p, &days[0], 0).is_err());
    }

    #[test]
    fn a_regret_equal_to_the_margin_is_not_a_mistake() {
        let mut p = Policy::parse(CFG).unwrap();
        p.signal_margin_bps = 0.0;
        p.costs = [0.0; 3];
        let (_, mut days) = prepare(CSV, &p).unwrap();
        days[0].intraday = [1.0; 3];
        let ledger = Ledger::start(&p);
        // Without fees and price moves every action is worth exactly as much as holding.
        for chosen in 0..3 {
            let f = build_feedback(&p, &ledger, &days[0], None, chosen, &[0.0; 8], &[0.0; 4]);
            assert_eq!(f.utility, [0.0; 4]);
            assert!(!f.mistake);
        }
    }

    #[test]
    fn bellman_dp_amortizes_switching_cost_over_two_day_trend() {
        let mut p = Policy::parse(CFG).unwrap();
        p.teacher_mode = TeacherMode::BellmanDp;
        p.bellman_discount = 1.0;
        p.bellman_horizon_sessions = 5;
        let (_, mut days) = prepare(CSV, &p).unwrap();
        // BTC rises +15 bps/day intraday for 2 consecutive days; TBILL is flat (1.0).
        // Single-day net switch from TBILL -> BTC costs ~22 bps > +15 bps (single-day holds).
        // Two-day Bellman DP earns +30 bps > ~22 bps and recommends switching on day 0!
        for d in &mut days[..2] {
            d.overnight = [1.0, 1.0, 1.0];
            d.intraday = [1.0015, 1.0, 1.0];
        }
        let mut ledger = Ledger::start(&p);
        ledger.position = Some(2);
        let single = build_feedback(&p, &ledger, &days[0], None, 2, &[0.0; 8], &[0.0; 4]);
        let table = bellman_dp_table(&p, &days[..2]);
        let dp = build_feedback(
            &p,
            &ledger,
            &days[0],
            Some(&table[0]),
            2,
            &[0.0; 8],
            &[0.0; 4],
        );
        assert!(single.utility[1] < 0.0, "single-day should prefer HOLD");
        assert!(
            dp.utility[1] > 0.0,
            "Bellman DP should switch to amortize fee"
        );
    }

    #[test]
    fn kappa_zero_performs_exact_zero_parameter_and_topology_mutation() {
        let frozen_cfg = CFG.replace(
            "\"online_test_learning_scale\": 0.1",
            "\"online_test_learning_scale\": 0.0",
        );
        let frozen = receipt(&frozen_cfg, CSV);
        let test = frozen.as_object().unwrap()["test"].as_object().unwrap();
        assert_eq!(test["updates"].as_u64_exact().unwrap(), 0);
        assert_eq!(
            test["model_state_sha256_pre_test"].as_str().unwrap(),
            test["model_state_sha256_post_test"].as_str().unwrap()
        );

        // Compare against loss_only online mode (updates every session except final).
        let loss_only_cfg = CFG.replace(
            "\"online_feedback_mode\": \"relative_hold_regret\"",
            "\"online_feedback_mode\": \"loss_only\"",
        );
        let online = receipt(&loss_only_cfg, CSV);
        let online_test = online.as_object().unwrap()["test"].as_object().unwrap();
        assert_eq!(online_test["updates"].as_u64_exact().unwrap(), 3);
        assert_ne!(
            online_test["model_state_sha256_pre_test"].as_str().unwrap(),
            online_test["model_state_sha256_post_test"]
                .as_str()
                .unwrap()
        );
    }

    #[test]
    fn multi_cutoff_truncation_and_post_cutoff_corruption_are_bit_identical() {
        // Cutoff after 2020-01-03 (2nd test session; 2020-01-06 and 2020-01-07 are post-cutoff).
        let full = receipt(CFG, CSV);
        let full_obj = full.as_object().unwrap();
        let full_daily = full_obj["daily"].as_array().unwrap();

        // 1. Raw-data truncation: drop all lines after 2020-01-03.
        let truncated_csv: String = CSV
            .lines()
            .filter(|l| !l.starts_with("2020-01-06") && !l.starts_with("2020-01-07"))
            .collect::<Vec<_>>()
            .join("\n");
        let cut_cfg = CFG.replace(
            "\"test_end_date\": \"2020-01-07\"",
            "\"test_end_date\": \"2020-01-03\"",
        );
        let trunc = receipt(&cut_cfg, &truncated_csv);
        let trunc_obj = trunc.as_object().unwrap();
        assert_eq!(trunc_obj["cycles"], full_obj["cycles"]);
        assert_eq!(
            trunc_obj["test"].as_object().unwrap()["model_state_sha256_pre_test"],
            full_obj["test"].as_object().unwrap()["model_state_sha256_pre_test"]
        );
        assert_eq!(trunc_obj["daily"].as_array().unwrap(), &full_daily[..2]);

        // 2. Massive post-cutoff corruption on 2020-01-06 and 2020-01-07.
        let corrupted_csv = CSV
            .replace("109,104,109,119,99,9", "9900,12,9900,9999,10,90000")
            .replace("110,115,110,120,100,10", "5,8800,5,9000,4,50000");
        let corr = receipt(CFG, &corrupted_csv);
        let corr_obj = corr.as_object().unwrap();
        let corr_daily = corr_obj["daily"].as_array().unwrap();
        assert_eq!(corr_obj["cycles"], full_obj["cycles"]);
        assert_eq!(&corr_daily[..2], &full_daily[..2]);
        // Confirm post-cutoff features on 2020-01-07 genuinely diverged under 2020-01-06 corruption.
        assert_ne!(corr_daily[3], full_daily[3]);
    }

    #[test]
    fn oof_coupling_bellman_mode_and_permuted_targets_execute_deterministically() {
        let oof_cfg = CFG.replace("\"oof_folds\": 0", "\"oof_folds\": 2").replace(
            "\"teacher_mode\": \"single_day\"",
            "\"teacher_mode\": \"bellman_dp\"",
        );
        let r = receipt(&oof_cfg, CSV);
        let obj = r.as_object().unwrap();
        assert!(
            obj["oof"].as_object().unwrap()["enabled"]
                .as_bool()
                .unwrap()
        );
        assert_eq!(obj["teacher_mode"].as_str().unwrap(), "bellman_dp");
        assert_eq!(r, receipt(&oof_cfg, CSV));
        // Permuted targets changes training deterministically.
        let perm_cfg = oof_cfg.replace("\"permute_targets\": false", "\"permute_targets\": true");
        let p_res = receipt(&perm_cfg, CSV);
        assert_ne!(p_res.as_object().unwrap()["cycles"], obj["cycles"]);
        // Embargo larger than fold prefix fails closed.
        let bad_embargo = oof_cfg.replace(
            "\"oof_embargo_sessions\": 0",
            "\"oof_embargo_sessions\": 10",
        );
        assert!(run(&bad_embargo, CSV).is_err());
    }

    #[test]
    fn delayed_update_order_symmetric_regret_and_naive_mode() {
        let result = receipt(CFG, CSV);
        let days = result.as_object().unwrap()["daily"].as_array().unwrap();
        let mut prior = 1577824400;
        let mut count = 0;
        for row in days {
            let d = row.as_object().unwrap();
            let times = d["times"].as_array().unwrap();
            assert_eq!(d["last_update"].as_u64_exact().unwrap(), prior);
            assert!(prior <= times[0].as_u64_exact().unwrap());
            if d["mistake"].as_bool().unwrap() {
                prior = times[3].as_u64_exact().unwrap();
                count += 1;
            }
        }
        assert!(count > 0);
        let n = receipt(&CFG.replace("\"naive\": false", "\"naive\": true"), CSV);
        for row in n.as_object().unwrap()["daily"].as_array().unwrap() {
            let r = row.as_object().unwrap();
            let y: Vec<_> = r["forecast"]
                .as_array()
                .unwrap()
                .iter()
                .map(|x| x.as_f64_finite().unwrap() as f32)
                .collect();
            assert_eq!(r["target"].as_u64_exact().unwrap() as usize, best(&y[..3]));
        }
    }

    proptest! {
        #[test]
        fn arbitrary_split_balances_exactly(a in 0.0..1.0f64, b in 0.0..1.0f64, c in 0.0..0.1f64) {
            let old = [a, 1.0 - a, 0.0];
            let target = [b, 1.0 - b, 0.0];
            let fees = [c, c / 2.0, 0.0];
            let z = retention(old, target, fees);
            let net: f64 = (0..3).map(|i| {
                let d = z * target[i] - old[i];
                if d >= 0.0 { d / (1.0 - fees[i]) } else { d * (1.0 - fees[i]) }
            }).sum();
            prop_assert!(net.abs() < 1e-12);
            prop_assert!((0.0..=1.0).contains(&z));
        }
    }

    #[test]
    fn architecture_snapshot_preserves_exact_receipt_across_joint_and_oof_modes() {
        for oof_folds in [0, 2] {
            let cfg = CFG.replace("\"oof_folds\": 0", &format!("\"oof_folds\": {oof_folds}"));
            let mut panel_with_src = String::new();
            for (idx, line) in CSV.lines().enumerate() {
                panel_with_src.push_str(line);
                panel_with_src.push_str(if idx == 0 { ",src_msci\n" } else { ",3\n" });
            }
            let plain = run(&cfg, &panel_with_src).unwrap();
            let (with_snap_receipt, snap_json) =
                run_with_architecture_snapshot(&cfg, &panel_with_src).unwrap();
            assert_eq!(with_snap_receipt, plain);

            let rec_val = parse_wire_json(&plain, 24).unwrap();
            let rec_obj = rec_val.as_object().unwrap();
            let snap_val = parse_wire_json(&snap_json, 32).unwrap();
            let snap_obj = snap_val.as_object().unwrap();

            assert_eq!(snap_obj["config_sha256"], rec_obj["config_sha256"]);
            assert_eq!(
                snap_obj["dataset_manifest_sha256"],
                rec_obj["dataset_manifest_sha256"]
            );
            let ledger = snap_obj["cycle_ledger"].as_array().unwrap();
            assert_eq!(ledger.len(), 3); // Cycle 0 + 2 training cycles

            let pre = snap_obj["trained_pre_test"].as_object().unwrap();
            let post = snap_obj["post_test_online"].as_object().unwrap();
            let rec_test = rec_obj["test"].as_object().unwrap();
            assert_eq!(
                pre["combined_state_sha256"],
                rec_test["model_state_sha256_pre_test"]
            );
            assert_eq!(
                post["combined_state_sha256"],
                rec_test["model_state_sha256_post_test"]
            );
            let frozen_diag = pre["frozen_test_diagnostics"].as_object().unwrap();
            assert_eq!(frozen_diag["updates"].as_u64_exact().unwrap(), 0);

            let in_schema = snap_obj["nn1_input_schema"].as_object().unwrap();
            let sig = in_schema["signal_channels"].as_u64_exact().unwrap();
            let meta = in_schema["mask_age_source_id_channels"]
                .as_u64_exact()
                .unwrap();
            assert_eq!(
                sig + meta,
                in_schema["total_channels"].as_u64_exact().unwrap()
            );
        }
    }

    #[test]
    fn best_chooses_first_on_ties() {
        assert_eq!(best(&[1.0, 1.0, 0.5]), 0);
    }

    #[test]
    fn gain_at_or_below_margin_is_not_a_signal() {
        let mut p = Policy::parse(CFG).unwrap();
        let (_, mut days) = prepare(CSV, &p).unwrap();
        days[0].intraday = [1.01, 1.0, 1.0];
        let gain = nn1_market_targets(&p, &days[0])[3];
        p.signal_margin_bps = f64::from(gain / p.utility_scale) * 10_000.0;
        assert_eq!(
            (p.signal_margin_bps / 10_000.0) as f32 * p.utility_scale,
            gain
        );
        let y = nn1_market_targets(&p, &days[0]);
        assert!(gain > 0.0);
        assert_eq!(
            (y[3], y[4]),
            (gain, 0.0),
            "a gain equal to the margin is no signal"
        );
        p.signal_margin_bps += 1.0;
        let y = nn1_market_targets(&p, &days[0]);
        assert_eq!(
            (y[3], y[4]),
            (gain, 0.0),
            "a gain below the margin is no signal"
        );
    }

    #[test]
    fn adjoint_summary_uses_sample_counts_and_interpolated_medians() {
        let sample = |c: f64, t: usize| AlmeidaPinedaSample {
            converged: c > 0.0,
            adjoint_ticks: t,
            adjoint_residual: 0.0,
            cosine_alignment: c,
            local_norm: 1.0,
            ap_norm: 1.0,
        };
        let mut a = ApAccumulator::default();
        for (c, t) in [(1.0, 2), (0.25, 4), (-0.5, 9)] {
            a.push(sample(c, t));
        }
        assert_eq!(
            a.summary_json(),
            r#"{"samples":3,"converged":2,"mean_cosine":0.25,"median_cosine":0.25,"mean_adjoint_ticks":5}"#
        );
        a.push(sample(0.75, 1));
        assert_eq!(
            a.summary_json(),
            r#"{"samples":4,"converged":3,"mean_cosine":0.375,"median_cosine":0.5,"mean_adjoint_ticks":4}"#
        );
    }

    #[test]
    fn receipt_counts_ticks_cache_fraction_and_adjoint_samples() {
        let cfg = CFG.replace("\"oof_folds\": 0", "\"oof_folds\": 2");
        let r = receipt(&cfg, CSV);
        let o = r.as_object().unwrap();
        let mean = o["oof"].as_object().unwrap()["oof_nn1_mean_ticks"]
            .as_f64_finite()
            .unwrap();
        assert!((2.0..=24.0).contains(&mean), "{mean}");
        let m = o["memory_footprint"].as_object().unwrap();
        let bytes = m["combined_bytes"].as_f64_finite().unwrap();
        assert_eq!(
            m["combined_l2_fraction"].as_f64_finite().unwrap(),
            bytes / 16_777_216.0
        );
        let ap = o["almeida_pineda"].as_object().unwrap()["nn1"]
            .as_object()
            .unwrap();
        assert_eq!(ap["samples"].as_u64_exact().unwrap(), 4);
    }

    #[test]
    fn quantile_interpolates_between_neighbors() {
        let x = [1.0, 2.0, 4.0];
        for (q, v) in [(0, 1.0), (25, 1.5), (50, 2.0), (75, 3.0), (100, 4.0)] {
            assert_eq!(sorted_f64_quantile(&x, q, 100), v);
        }
    }

    #[test]
    fn small_loss_is_no_mistake() {
        let p = Policy::parse(CFG).unwrap();
        let (_, days) = prepare(CSV, &p).unwrap();
        let ledger = Ledger {
            position: Some(2),
            ..Ledger::start(&p)
        };
        // One basis point below HOLD is inside the two-basis-point margin.
        let table = [[0.0, -0.0001, 0.0]; 3];
        let f = build_feedback(&p, &ledger, &days[0], Some(&table), 1, &[0.0; 8], &[0.0; 4]);
        assert!(!f.mistake);
    }

    #[test]
    fn retention_bisection_feedback_regret_and_choose_action_exact_boundaries() {
        // Exact dyadic bisection hit (`scale = 0.75`, `cost = 0.25`, `scale + cost == 1.0`).
        assert_eq!(
            retention([0.0, 0.0, 0.0], [0.5, 0.5, 0.0], [0.25, 0.25, 0.0]),
            0.75
        );
        // Mixed buy + sell fractional rebalance: s + (1 - 0.5*s)*0.2 + (0.5*s)*(0.5/0.5) = 1 => 1.4*s = 0.8 => s = 4/7.
        let mixed = retention([1.0, 0.0, 0.0], [0.5, 0.5, 0.0], [0.2, 0.5, 0.0]);
        assert!((mixed - 4.0 / 7.0).abs() < 1.0e-14, "mixed={mixed}");

        let mut p = Policy::parse(CFG).unwrap();
        p.signal_margin_bps = 100.0;
        p.utility_scale = 25.0; // exact dyadic margin = 0.25
        let (_, days) = prepare(CSV, &p).unwrap();
        let ledger = Ledger {
            position: Some(0),
            ..Ledger::start(&p)
        };
        // Choosing the winning switch (`chosen = 2`, `+0.50` over HOLD) while action 1 loses (`-0.50`) is NOT a mistake.
        let table_win = [[0.0, -0.02, 0.02]; 3];
        let f_win = build_feedback(
            &p,
            &ledger,
            &days[0],
            Some(&table_win),
            2,
            &[0.0; 8],
            &[0.0; 4],
        );
        assert!(!f_win.mistake);
        // Choosing a costly losing switch (`chosen = 1`, `-0.50` below HOLD when HOLD is best) IS a mistake.
        let table_loss = [[0.0, -0.02, -0.005]; 3];
        let f_loss = build_feedback(
            &p,
            &ledger,
            &days[0],
            Some(&table_loss),
            1,
            &[0.0; 8],
            &[0.0; 4],
        );
        assert!(f_loss.mistake);

        // `choose_action` holds when `s2.output[action] - s2.output[0] == margin` (`0.25`), switches above `0.25`.
        let s1_ok = SettleOutcome {
            output: vec![0.0; 8],
            ticks: 2,
            output_residual: 0.0,
            hidden_residual: 0.0,
            residual: 0.0,
            period2_residual: 0.0,
            settled: true,
            oscillating: false,
        };
        let mut s2_eq = SettleOutcome {
            output: vec![0.5, 0.75, 0.0, 0.0],
            ..s1_ok.clone()
        };
        let mut fallbacks = 0usize;
        let hold_ledger = Ledger {
            position: Some(2),
            ..Ledger::start(&p)
        };
        assert_eq!(
            choose_action(&p, &s1_ok, &s2_eq, &hold_ledger, &mut fallbacks),
            2
        );
        s2_eq.output[1] = 0.751;
        assert_eq!(
            choose_action(&p, &s1_ok, &s2_eq, &hold_ledger, &mut fallbacks),
            0
        );
        assert_eq!(fallbacks, 0);
    }

    #[test]
    fn oscillating_counts_oof_bounds_walk_diag_group_map_and_csr_capacity() {
        // 1. OOF start_idx == 0 (`n < k`) and start_idx >= n (`k == 1`) both report exact partition diagnostic.
        let mut p_oof = Policy::parse(CFG).unwrap();
        let (train, _) = prepare(CSV, &p_oof).unwrap();
        let inputs = train[0].x.len();
        p_oof.oof_folds = 3;
        assert_eq!(
            generate_oof_nn1_signals(&p_oof, &train[..2], inputs)
                .err()
                .as_deref(),
            Some("insufficient training sessions for OOF partition")
        );
        p_oof.oof_folds = 1;
        assert_eq!(
            generate_oof_nn1_signals(&p_oof, &train[..2], inputs)
                .err()
                .as_deref(),
            Some("insufficient training sessions for OOF partition")
        );

        // 2. Period-2 1-neuron constant-sum oscillator exercises oscillating counters across
        // standalone NN1, OOF NN1, OOF NN2, joint walk, and test walk, plus `almeida_pineda_eval_samples == 0`.
        let mut osc_seed_hex = None;
        for byte in 0..=255_u8 {
            let hex = format!("{byte:02x}").repeat(32);
            let probe_cfg = CFG
                .replace(
                    "0101010101010101010101010101010101010101010101010101010101010101",
                    &hex,
                )
                .replace("\"nn1_initial_neurons\": 32", "\"nn1_initial_neurons\": 1")
                .replace(
                    "\"nn1_initial_synapses\": 600",
                    "\"nn1_initial_synapses\": 9",
                )
                .replace("\"nn2_initial_neurons\": 24", "\"nn2_initial_neurons\": 1")
                .replace(
                    "\"nn2_initial_synapses\": 384",
                    "\"nn2_initial_synapses\": 5",
                )
                .replace(
                    "\"propagation_mode\": \"saturating_divisive\"",
                    "\"propagation_mode\": \"constant_sum\"",
                )
                .replace("\"leak_alpha\": 0.7", "\"leak_alpha\": 1.0")
                .replace(
                    "\"initial_weight_scale\": 0.025",
                    "\"initial_weight_scale\": 10.0",
                )
                .replace(
                    "\"target_total_activation\": 2.0",
                    "\"target_total_activation\": 10.0",
                )
                .replace(
                    "\"nn2_target_total_activation\": 1.5",
                    "\"nn2_target_total_activation\": 10.0",
                )
                .replace("\"static_reservoir\": false", "\"static_reservoir\": true")
                .replace("\"train_cycles\": 2", "\"train_cycles\": 1")
                .replace(
                    "\"almeida_pineda_eval_samples\": 4",
                    "\"almeida_pineda_eval_samples\": 0",
                );
            let oof2_cfg = probe_cfg.replace("\"oof_folds\": 0", "\"oof_folds\": 2");
            let r_oof = receipt(&oof2_cfg, CSV);
            let o = r_oof.as_object().unwrap();
            let oof_osc = o["oof"].as_object().unwrap()["oof_nn1_oscillating"]
                .as_u64_exact()
                .unwrap();
            let cyc0 = o["cycles"].as_array().unwrap()[0].as_object().unwrap();
            let nn1_osc = cyc0["nn1_training"].as_object().unwrap()["oscillating"]
                .as_u64_exact()
                .unwrap();
            let nn2_osc = cyc0["nn2_training"].as_object().unwrap()["oscillating"]
                .as_u64_exact()
                .unwrap();
            let test_osc = o["test"].as_object().unwrap()["oscillating"]
                .as_array()
                .unwrap();
            let t1 = test_osc[0].as_u64_exact().unwrap();
            let t2 = test_osc[1].as_u64_exact().unwrap();
            if oof_osc == 2 && nn1_osc == 3 && nn2_osc == 2 && t1 == 4 && t2 == 4 {
                let ap_obj = o["almeida_pineda"].as_object().unwrap();
                assert_eq!(
                    ap_obj["nn1"].as_object().unwrap()["samples"]
                        .as_u64_exact()
                        .unwrap(),
                    0
                );
                assert_eq!(
                    ap_obj["nn2"].as_object().unwrap()["samples"]
                        .as_u64_exact()
                        .unwrap(),
                    0
                );
                let r_joint = receipt(&probe_cfg, CSV);
                let j_obj = r_joint.as_object().unwrap();
                let j_osc = j_obj["cycles"].as_array().unwrap()[0].as_object().unwrap()["training"]
                    .as_object()
                    .unwrap()["oscillating"]
                    .as_array()
                    .unwrap();
                assert_eq!(j_osc[0].as_u64_exact().unwrap(), 3);
                assert_eq!(j_osc[1].as_u64_exact().unwrap(), 3);
                let jt_osc = j_obj["test"].as_object().unwrap()["oscillating"]
                    .as_array()
                    .unwrap();
                assert_eq!(jt_osc[0].as_u64_exact().unwrap(), 4);
                assert_eq!(jt_osc[1].as_u64_exact().unwrap(), 4);
                osc_seed_hex = Some(hex);
                break;
            }
        }
        assert!(
            osc_seed_hex.is_some(),
            "must find a 1-neuron constant-sum period-2 oscillator seed"
        );

        // 3. `WalkDiagCollector`: empty summary, exact `switch_gate` strict `>` boundary, and `chosen >= 3` guard.
        let mut p_diag = Policy::parse(CFG).unwrap();
        p_diag.signal_margin_bps = 100.0;
        p_diag.utility_scale = 25.0; // exact switch_gate = 0.25
        let (grp, _) = build_nn1_input_group_map(CSV, &p_diag, inputs).unwrap();
        let pair = Pair::new(&p_diag, inputs).unwrap();
        let empty_obs = WalkDiagCollector::new(&p_diag, grp.clone(), 0);
        let empty_wire = empty_obs.summary_json(4);
        assert_eq!(empty_wire.matches(r#""mean":0,"#).count(), 4);
        let empty_json = parse_wire_json(&empty_wire, 16).unwrap();
        assert_eq!(
            empty_json.as_object().unwrap()["nn2_decision_margin"]
                .as_object()
                .unwrap()["mean"]
                .as_f64_finite()
                .unwrap(),
            0.0
        );

        let mut obs = WalkDiagCollector::new(&p_diag, grp, 2);
        // Day 0: best_margin == 0.75 - 0.50 == 0.25 == switch_gate (must NOT count as above gate); chosen == 3 ignored.
        obs.observe_day(
            &p_diag,
            &pair.first,
            &pair.second,
            "2020-01-02",
            &[0.5, 0.75, 0.5, 0.5],
            3,
            false,
            false,
            100_000.0,
        );
        let diag_eq = parse_wire_json(&obs.summary_json(4), 16).unwrap();
        let dm_eq = diag_eq.as_object().unwrap()["nn2_decision_margin"]
            .as_object()
            .unwrap();
        assert_eq!(dm_eq["sessions_above_gate"].as_u64_exact().unwrap(), 0);
        assert_eq!(
            dm_eq["by_asset"].as_array().unwrap()[0]
                .as_object()
                .unwrap()["sessions_above_gate"]
                .as_u64_exact()
                .unwrap(),
            0
        );
        assert_eq!(
            dm_eq["windows"].as_array().unwrap()[0].as_object().unwrap()["sessions_above_gate"]
                .as_u64_exact()
                .unwrap(),
            0
        );
        assert_eq!(
            diag_eq.as_object().unwrap()["sessions_by_asset"]
                .as_array()
                .unwrap()
                .iter()
                .map(|v| v.as_u64_exact().unwrap())
                .sum::<u64>(),
            0
        );

        obs.observe_day(
            &p_diag,
            &pair.first,
            &pair.second,
            "2020-01-03",
            &[0.5, 0.0, 1.0, 0.25],
            1,
            true,
            false,
            100_000.0,
        );
        let two_days = parse_wire_json(&obs.summary_json(4), 16).unwrap();
        let margins = two_days.as_object().unwrap()["nn2_decision_margin"]
            .as_object()
            .unwrap();
        assert_eq!(margins["mean"].as_f64_finite().unwrap(), 0.375);
        for (asset, expected) in margins["by_asset"]
            .as_array()
            .unwrap()
            .iter()
            .zip([-0.125, 0.25, -0.125])
        {
            assert_eq!(
                asset.as_object().unwrap()["mean"].as_f64_finite().unwrap(),
                expected
            );
        }

        // 4. `build_nn1_input_group_map`: < 23 cols err, exact 23 cols ok, and [fast, med, med_max, slow, slow] split.
        assert_eq!(
            build_nn1_input_group_map("a,b,c\n", &p_diag, 33).err(),
            Some(String::from("invalid panel header"))
        );
        let header_23: String = CSV
            .lines()
            .next()
            .unwrap()
            .split(',')
            .take(23)
            .collect::<Vec<_>>()
            .join(",");
        let mut p_b1 = Policy::parse(CFG).unwrap();
        p_b1.bucket_lengths_sessions = vec![1];
        let (grp_23, _) = build_nn1_input_group_map(&header_23, &p_b1, 33).unwrap();
        assert_eq!(grp_23.len(), 33);

        let mut p_split = Policy::parse(CFG).unwrap();
        // fast_max = 21 / 4 = 5; med_max = 252 / 4 = 63.
        p_split.bucket_lengths_sessions = vec![1, 10, 63, 84, 252];
        let (grp_split, split_schema_raw) =
            build_nn1_input_group_map(CSV, &p_split, 36 * 5).unwrap();
        assert_eq!(grp_split[0], 0);
        assert_eq!(grp_split[36], 1);
        assert_eq!(grp_split[72], 1);
        assert_eq!(grp_split[108], 2);
        assert_eq!(grp_split[144], 2);
        let split_schema = parse_wire_json(&split_schema_raw, 16).unwrap();
        let b_split: Vec<u64> = split_schema.as_object().unwrap()["bucket_split"]
            .as_array()
            .unwrap()
            .iter()
            .map(|v| v.as_u64_exact().unwrap())
            .collect();
        assert_eq!(b_split, vec![1, 2, 2]);

        // 5. `run_internal` u16 CSR capacity boundary (`inputs + max_h1 <= 65535` and `NN2_INPUTS + max_h2 <= 65535`).
        // With `bucket_lengths_sessions = [1]` (`inputs = 36`), `neurogenesis_fraction = 0.0625`, `train_cycles = 5`:
        // 48372 -> max_h1 = 65499 (`36 + 65499 == 65535` ok), 48398 -> max_h1 = 65535 (`36 + 65535 == 65571` err);
        // 48386 -> max_h2 = 65518 (`17 + 65518 == 65535` ok), 48398 -> max_h2 = 65535 (`17 + 65535 == 65552` err).
        let csr_cfg = |h1: usize, s1: usize, h2: usize, s2: usize| {
            CFG.replace(
                "\"nn1_initial_neurons\": 32",
                &format!("\"nn1_initial_neurons\": {h1}"),
            )
            .replace(
                "\"nn1_initial_synapses\": 600",
                &format!("\"nn1_initial_synapses\": {s1}"),
            )
            .replace(
                "\"nn2_initial_neurons\": 24",
                &format!("\"nn2_initial_neurons\": {h2}"),
            )
            .replace(
                "\"nn2_initial_synapses\": 384",
                &format!("\"nn2_initial_synapses\": {s2}"),
            )
            .replace(
                "\"neurogenesis_fraction\": 0.1",
                "\"neurogenesis_fraction\": 0.0625",
            )
            .replace(
                "\"growth_edges_per_direction\": 4",
                "\"growth_edges_per_direction\": 1",
            )
            .replace(
                "\"synapse_prune_fraction\": 0.025",
                "\"synapse_prune_fraction\": 0.0",
            )
            .replace(
                "\"min_propagation_ticks\": 2",
                "\"min_propagation_ticks\": 1",
            )
            .replace(
                "\"max_propagation_ticks\": 24",
                "\"max_propagation_ticks\": 1",
            )
            .replace("\"train_cycles\": 2", "\"train_cycles\": 5")
            .replace(
                "\"bucket_lengths_sessions\": [\n    1,\n    2\n  ]",
                "\"bucket_lengths_sessions\": [1]",
            )
            .replace(
                "\"almeida_pineda_eval_samples\": 4",
                "\"almeida_pineda_eval_samples\": 0",
            )
        };
        assert_eq!(
            run(&csr_cfg(48_398, 435_582, 24, 384), CSV)
                .err()
                .as_deref(),
            Some("inputs plus max hidden neurons exceeds u16 CSR capacity")
        );
        assert_eq!(
            run(&csr_cfg(32, 600, 48_398, 241_990), CSV)
                .err()
                .as_deref(),
            Some("inputs plus max hidden neurons exceeds u16 CSR capacity")
        );
        assert!(run(&csr_cfg(48_372, 435_348, 24, 384), CSV).is_ok());
        assert!(run(&csr_cfg(32, 600, 48_386, 241_930), CSV).is_ok());
    }
}
