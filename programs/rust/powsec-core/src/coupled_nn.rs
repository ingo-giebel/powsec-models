//! Coupled next-session forecast and net-utility policy (PSM-REQ-001/002/008).
//! Supports purged expanding walk-forward OOF NN1->NN2 coupling, single-day and
//! multi-day Bellman DP cost-amortized teachers, three cyclic settling modes,
//! Almeida-Pineda fixed-point gradient alignment diagnostics, and exact
//! zero-mutation verification when `online_test_learning_scale == 0.0`.

use crate::coupled_nn_config::{OnlineFeedbackMode, Policy, SCHEMA, TeacherMode};
pub use crate::coupled_nn_data::bar_volume_weighted_price_proxy;
use crate::coupled_nn_data::{Session, prepare};
use crate::coupled_nn_graph::{
    AlmeidaPinedaSample, Graph, PruneStats, SettleOutcome, unbiased_index,
};
use crate::rng::{NeuralStreamRole, neural_role_stream};
use crate::{crate_target_triple, crate_version, sha256::sha256_hex};

/// Fixed NN2 input channel count:
/// 8 NN1 outputs + tick_frac + residual + unsettled_flag + forecast_spread
/// + 3 holding weights + smoothed_turnover + drawdown = 17.
pub(crate) const NN2_INPUTS: usize = 17;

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
            cost += if d > 0.0 {
                d * fees[i] / (1.0 - fees[i])
            } else {
                -d * fees[i]
            };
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
                    if q_val > v_curr[prev_s] {
                        v_curr[prev_s] = q_val;
                    }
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
    // Symmetric relative-to-HOLD regret: missed switch upside OR costly failed switch downside.
    let missed_upside = utility[win] - utility[chosen + 1] > margin;
    let costly_switch = chosen != hold_idx && utility[chosen + 1] < -margin;
    let mistake = missed_upside || costly_switch;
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

/// Train a single NN1 graph on `slice[0..slice.len()]` for `p.train_cycles` using
/// Stream 3 (`SampleOrder`) shuffled visit order and optional target permutation.
fn train_nn1_standalone(
    p: &Policy,
    slice: &[Session],
    nn1: &mut Graph,
    fold_id: u64,
    record_cycles: bool,
) -> Result<Vec<(String, String)>, String> {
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
            cycle_rows.push((stats, topology_json(nn1, births, pruned)));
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
        train_nn1_standalone(p, &train[..fit_end], &mut fold_nn1, fold as u64, false)?;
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

        let ap_stride = days
            .len()
            .checked_div(p.almeida_pineda_eval_samples)
            .map_or(usize::MAX, |s| s.max(1));
        let mut ap1 = ApAccumulator::default();
        let mut ap2 = ApAccumulator::default();

        for (i, d) in days.iter().enumerate() {
            if let Some(f) = pending.take() {
                self.learn_both(p, &f, p.online_test_learning_scale);
                updates += 1;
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

            if p.almeida_pineda_eval_samples > 0 && i % ap_stride == 0 {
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

/// Train both networks and return a deterministic JSON receipt and daily trace.
/// The panel itself is the run's single-file dataset manifest. The schema is
/// embedded so a caller cannot silently widen parameter bounds at runtime.
///
/// # Errors
/// Returns a diagnostic for malformed input, insufficient history, u16 CSR
/// overflow, collapsed graph, invalid timestamps, or non-finite arithmetic.
pub fn run(policy: &str, panel: &str) -> Result<String, String> {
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
    let mut pair = Pair::new(&p, inputs)?;
    pair.last_training_outcome = train
        .last()
        .ok_or_else(|| "empty training partition".to_owned())?
        .times[3];

    let mut cycles = Vec::new();
    let oof_json = if p.oof_folds >= 2 {
        let (oof_start, oof_signals, oof_diag) = generate_oof_nn1_signals(&p, &train, inputs)?;
        let oof_days = &train[oof_start..];
        let bellman_oof =
            (p.teacher_mode == TeacherMode::BellmanDp).then(|| bellman_dp_table(&p, oof_days));
        let perm_oof = p
            .permute_targets
            .then(|| shuffled_indices(oof_days.len(), p.seed, 202, 0));
        let nn1_cycles = train_nn1_standalone(&p, &train, &mut pair.first, 0, true)?;
        for (cycle_idx, (nn1_train_stats, nn1_topo)) in nn1_cycles.into_iter().enumerate() {
            let births2 = pair.second.grow(&pair.p2)?;
            let nn2_train_stats = pair.train_nn2_on_oof(
                &p,
                oof_days,
                &oof_signals,
                bellman_oof.as_deref(),
                perm_oof.as_deref(),
            )?;
            let died2 = pair.second.prune(&pair.p2);
            cycles.push(format!(
                r#"{{"cycle":{},"nn1_training":{nn1_train_stats},"nn2_training":{nn2_train_stats},"nn1":{nn1_topo},"nn2":{}}}"#,
                cycle_idx + 1,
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

    let (test_stats, ap_json, records) = pair.test_walk(&p, &test)?;
    Ok(format!(
        r#"{{"config_sha256":"{}","dataset_manifest_sha256":"{}","schema_sha256":"{}","seed_hex":"{}","crate_version":"{}","target_triple":"{}","propagation_mode":"{}","teacher_mode":"{}","online_feedback_mode":"{}","inputs":{inputs},"nn2_inputs":{NN2_INPUTS},"memory_footprint":{footprint_json},"oof":{oof_json},"almeida_pineda":{ap_json},"cycles":[{}],"test":{test_stats},"daily":[{records}]}}"#,
        sha256_hex(policy.as_bytes()),
        sha256_hex(panel.as_bytes()),
        sha256_hex(SCHEMA.as_bytes()),
        p.seed_hex,
        crate_version(),
        crate_target_triple(),
        p.propagation_mode.as_str(),
        p.teacher_mode.as_str(),
        p.online_feedback_mode.as_str(),
        cycles.join(",")
    ))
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
}
