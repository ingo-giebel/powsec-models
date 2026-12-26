//! Clocked recurrent graph for the coupled policy. Inputs are clamped, hidden
//! cells communicate through incoming CSR rows, and every hidden cell has a
//! linear synapse to each output. Feedback coefficients are fixed learning
//! signals, not forward synapses. All randomness belongs to the graph stream.

use crate::coupled_nn_config::Policy;
use rand_chacha::ChaCha20Rng;
use rand_chacha::rand_core::Rng;

/// The two hot arrays cost eight bytes per synapse. Sources index a single
/// activation buffer (inputs first); row numbers index hidden cells only.
struct Incoming {
    start: Vec<usize>,
    source: Vec<u32>,
    weight: Vec<f32>,
}

impl Incoming {
    fn with_capacity(count: usize) -> Self {
        Self {
            start: vec![0],
            source: Vec::with_capacity(count),
            weight: Vec::with_capacity(count),
        }
    }

    fn push(&mut self, source: usize, weight: f32) {
        self.source.push(source as u32);
        self.weight.push(weight);
    }

    fn end_row(&mut self) {
        self.start.push(self.source.len());
    }

    fn row(&self, cell: usize) -> std::ops::Range<usize> {
        self.start[cell]..self.start[cell + 1]
    }

    /// Four independent accumulators shorten the dependency chain. The
    /// summation order is fixed across runs and independent of thread count.
    #[inline]
    fn input(&self, cell: usize, state: &[f32]) -> f32 {
        let row = self.row(cell);
        let (sources, tail) = self.source[row.clone()].as_chunks::<4>();
        let (weights, tail_w) = self.weight[row].as_chunks::<4>();
        let mut partial = [0.0; 4];
        for (src, w) in sources.iter().zip(weights) {
            for k in 0..4 {
                partial[k] += state[src[k] as usize] * w[k];
            }
        }
        let mut sum = (partial[0] + partial[1]) + (partial[2] + partial[3]);
        for (&src, &w) in tail.iter().zip(tail_w) {
            sum += state[src as usize] * w;
        }
        sum
    }
}

/// Choose an index without modulo bias. The caller supplies a nonempty
/// population fitting the source index type.
fn index(rng: &mut ChaCha20Rng, count: usize) -> usize {
    let bound = count as u32;
    let threshold = bound.wrapping_neg() % bound;
    loop {
        let product = u64::from(rng.next_u32()) * u64::from(bound);
        if product as u32 >= threshold {
            return (product >> u32::BITS) as usize;
        }
    }
}

fn signed(rng: &mut ChaCha20Rng, scale: f32) -> f32 {
    let bits = rng.next_u32() >> (u32::BITS - f32::MANTISSA_DIGITS);
    let unit = bits as f32 / (1_u32 << f32::MANTISSA_DIGITS) as f32;
    (2.0 * unit - 1.0) * scale
}

pub(crate) struct Graph {
    rng: ChaCha20Rng,
    inputs: usize,
    outputs: usize,
    incoming: Incoming,
    // Dense matrices are hidden-major, with one contiguous row per cell.
    readout: Vec<f32>,
    feedback: Vec<f32>,
    theta: Vec<f32>,
    state: Vec<f32>,
    next: Vec<f32>,
    activity_sum: Vec<f32>,
    samples: usize,
}

impl Graph {
    /// A shuffled directed ring gives every initial cell a predecessor and
    /// successor. All remaining sources are sampled with replacement: parallel
    /// synapses and self-loops are allowed and have independent weights.
    pub(crate) fn new(
        p: &Policy,
        inputs: usize,
        hidden: usize,
        edges: usize,
        outputs: usize,
        stream: u64,
    ) -> Result<Self, String> {
        if inputs == 0
            || hidden == 0
            || outputs == 0
            || inputs.saturating_add(hidden) > u32::MAX as usize
            || edges / hidden <= outputs
        {
            return Err(
                "invalid graph dimensions or insufficient synapses for ring and readout".into(),
            );
        }
        let mut rng = crate::rng::neural_stream(p.seed, stream);
        let mut ring: Vec<_> = (0..hidden).collect();
        for i in (1..hidden).rev() {
            ring.swap(i, index(&mut rng, i + 1));
        }
        let mut predecessor = vec![0; hidden];
        for (i, &cell) in ring.iter().enumerate() {
            predecessor[ring[(i + 1) % hidden]] = inputs + cell;
        }
        let sparse = edges - hidden * outputs;
        let mut incoming = Incoming::with_capacity(sparse);
        for (cell, pre) in predecessor.into_iter().enumerate() {
            incoming.push(pre, signed(&mut rng, p.initial_weight_scale));
            let degree = sparse / hidden + usize::from(cell < sparse % hidden);
            for _ in 1..degree {
                let src = index(&mut rng, inputs + hidden);
                incoming.push(src, signed(&mut rng, p.initial_weight_scale));
            }
            incoming.end_row();
        }
        let mut graph = Self {
            rng,
            inputs,
            outputs,
            incoming,
            readout: Vec::with_capacity(hidden * outputs),
            feedback: Vec::with_capacity(hidden * outputs),
            theta: Vec::new(),
            state: Vec::new(),
            next: Vec::new(),
            activity_sum: Vec::new(),
            samples: 0,
        };
        graph.add_cells(p, hidden);
        Ok(graph)
    }

    fn add_cells(&mut self, p: &Policy, count: usize) {
        for _ in 0..count * self.outputs {
            self.readout
                .push(signed(&mut self.rng, p.initial_weight_scale));
            self.feedback.push(signed(&mut self.rng, p.feedback_scale));
        }
        self.theta.resize(self.theta.len() + count, 0.0);
        let size = self.inputs + self.theta.len();
        self.state.resize(size, 0.0);
        self.next.resize(size, 0.0);
        self.activity_sum.resize(size, 0.0);
    }

    /// Add independently sampled incoming and outgoing synapses. Existing
    /// coefficients survive row reconstruction without reinitialization.
    pub(crate) fn grow(&mut self, p: &Policy) -> usize {
        let old = self.theta.len();
        let births = (old as f32 * p.neurogenesis_fraction).round() as usize;
        if p.static_reservoir || births == 0 {
            return 0;
        }
        let hidden = old + births;
        let mut additions = vec![Vec::new(); hidden];
        for cell in old..hidden {
            for _ in 0..p.growth_edges_per_direction {
                let pre = index(&mut self.rng, self.inputs + hidden);
                let post = index(&mut self.rng, hidden);
                additions[cell].push(pre);
                additions[post].push(self.inputs + cell);
            }
        }
        let extra = 2 * births * p.growth_edges_per_direction;
        let mut rows = Incoming::with_capacity(self.incoming.source.len() + extra);
        for (cell, sources) in additions.into_iter().enumerate() {
            if cell < old {
                let range = self.incoming.row(cell);
                rows.source
                    .extend_from_slice(&self.incoming.source[range.clone()]);
                rows.weight.extend_from_slice(&self.incoming.weight[range]);
            }
            for src in sources {
                rows.push(src, signed(&mut self.rng, p.initial_weight_scale));
            }
            rows.end_row();
        }
        self.incoming = rows;
        self.add_cells(p, births);
        births
    }

    /// Recompute a fixed point from zero hidden state, never from another
    /// session's solution. Only training advances the thresholds and utility
    /// accumulators; `learn` can still consume the final state in either mode.
    pub(crate) fn settle(
        &mut self,
        p: &Policy,
        input: &[f32],
        training: bool,
    ) -> Result<(Vec<f32>, usize, f32), String> {
        if input.len() != self.inputs
            || self.theta.is_empty()
            || input.iter().any(|x| !x.is_finite())
        {
            return Err("invalid graph input or empty hidden layer".into());
        }
        self.state[..self.inputs].copy_from_slice(input);
        self.next[..self.inputs].copy_from_slice(input);
        self.state[self.inputs..].fill(0.0);
        let mut output = vec![0.0; self.outputs];
        let mut previous = output.clone();
        let mut residual = 0.0;
        let mut used = 0;
        for tick in 1..=p.max_propagation_ticks {
            let mut total = 0.0;
            for (i, slot) in self.next[self.inputs..].iter_mut().enumerate() {
                let drive = p.initial_bias + self.incoming.input(i, &self.state) - self.theta[i];
                let z = (1.0 - p.leak_alpha) * self.state[self.inputs + i] + p.leak_alpha * drive;
                if !z.is_finite() {
                    return Err("non-finite recurrent drive".into());
                }
                *slot = z.max(0.0);
                total += *slot;
            }
            let scale = if p.normalize {
                p.target_total_activation / (total + p.normalization_epsilon)
            } else {
                1.0
            };
            std::mem::swap(&mut self.state, &mut self.next);
            std::mem::swap(&mut output, &mut previous);
            output.fill(0.0);
            for (a, row) in self.state[self.inputs..]
                .iter_mut()
                .zip(self.readout.chunks_exact(self.outputs))
            {
                *a *= scale;
                for (y, w) in output.iter_mut().zip(row) {
                    *y += *a * w;
                }
            }
            residual = 0.0_f32;
            for (a, b) in output.iter().zip(&previous) {
                let delta = (a - b).abs();
                if !delta.is_finite() || !total.is_finite() {
                    return Err("non-finite readout or activation sum".into());
                }
                residual = residual.max(delta);
            }
            used = tick;
            if tick >= p.min_propagation_ticks && residual <= p.stability_epsilon {
                break;
            }
        }
        if training && !p.static_reservoir {
            self.samples += 1;
            for (sum, a) in self.activity_sum.iter_mut().zip(&self.state) {
                *sum += a.abs();
            }
            let target = p.target_total_activation / self.theta.len() as f32;
            for (theta, a) in self.theta.iter_mut().zip(&self.state[self.inputs..]) {
                *theta += p.homeostatic_threshold_rate * (a - target);
            }
        }
        Ok((output, used, residual))
    }

    /// Exact linear readout delta; fixed random feedback alignment for active
    /// internal pre/post pairs. The error convention is target minus output.
    pub(crate) fn learn(&mut self, p: &Policy, error: &[f32], lr: f32) {
        debug_assert_eq!(error.len(), self.outputs);
        for (cell, &a) in self.state[self.inputs..].iter().enumerate() {
            if a <= 0.0 {
                continue;
            }
            let start = cell * self.outputs;
            let row = start..start + self.outputs;
            let mut delta = 0.0;
            for ((w, b), e) in self.readout[row.clone()]
                .iter_mut()
                .zip(&self.feedback[row])
                .zip(error)
            {
                *w += lr * (e * a);
                delta += b * e;
            }
            if p.static_reservoir {
                continue;
            }
            let range = self.incoming.row(cell);
            let weights = &mut self.incoming.weight[range.clone()];
            for (w, &pre) in weights.iter_mut().zip(&self.incoming.source[range]) {
                let activity = self.state[pre as usize];
                if activity > 0.0 {
                    *w += lr * (delta * activity - p.weight_decay * *w);
                }
            }
        }
    }

    /// Peel zero-in/zero-out hidden vertices to a fixed point. Inputs and
    /// readouts cannot keep an isolated recurrent vertex alive. A finite
    /// directed graph contains a cycle iff its peeled core is nonempty.
    fn recurrent_core(&self, keep: &[bool]) -> Vec<bool> {
        let hidden = self.theta.len();
        let mut live = vec![true; hidden];
        loop {
            let mut has_in = vec![false; hidden];
            let mut has_out = vec![false; hidden];
            for post in 0..hidden {
                if !live[post] {
                    continue;
                }
                for e in self.incoming.row(post) {
                    let src = self.incoming.source[e] as usize;
                    if keep[e] && src >= self.inputs && live[src - self.inputs] {
                        has_in[post] = true;
                        has_out[src - self.inputs] = true;
                    }
                }
            }
            let mut changed = false;
            for i in 0..hidden {
                if live[i] && !(has_in[i] && has_out[i]) {
                    live[i] = false;
                    changed = true;
                }
            }
            if !changed {
                return live;
            }
        }
    }

    /// Rank sparse edges by final absolute weight times cycle-mean absolute
    /// presynaptic activity. Break exact ties by CSR position. Return *all*
    /// deleted forward synapses (including those lost to isolation) and deaths.
    pub(crate) fn prune(&mut self, p: &Policy) -> (usize, usize) {
        if p.static_reservoir {
            return (0, 0);
        }
        let before = self.incoming.source.len() + self.readout.len();
        let count = self.incoming.source.len();
        let quota = (count as f32 * p.synapse_prune_fraction).round() as usize;
        let mut keep = vec![true; count];
        if quota > 0 || p.min_synapse_utility > 0.0 {
            let samples = self.samples.max(1) as f32;
            let mut rank = Vec::with_capacity(count);
            for (e, (&src, &w)) in self
                .incoming
                .source
                .iter()
                .zip(&self.incoming.weight)
                .enumerate()
            {
                let utility = w.abs() * (self.activity_sum[src as usize] / samples);
                keep[e] = utility >= p.min_synapse_utility;
                rank.push((utility, e));
            }
            if quota < count {
                rank.select_nth_unstable_by(quota, |a, b| a.0.total_cmp(&b.0).then(a.1.cmp(&b.1)));
            }
            for &(_, e) in rank.iter().take(quota) {
                keep[e] = false;
            }
        }
        let live = self.recurrent_core(&keep);
        let mut remap: Vec<_> = (0..self.inputs).collect();
        let mut rows = Incoming::with_capacity(count);
        let mut survivors = 0;
        for (i, &alive) in live.iter().enumerate() {
            remap.push(self.inputs + survivors);
            if alive {
                self.theta[survivors] = self.theta[i];
                let src = i * self.outputs;
                let dst = survivors * self.outputs;
                self.readout.copy_within(src..src + self.outputs, dst);
                self.feedback.copy_within(src..src + self.outputs, dst);
                survivors += 1;
            }
        }
        for (post, &alive) in live.iter().enumerate() {
            if alive {
                for e in self.incoming.row(post) {
                    let src = self.incoming.source[e] as usize;
                    if keep[e] && (src < self.inputs || live[src - self.inputs]) {
                        rows.push(remap[src], self.incoming.weight[e]);
                    }
                }
                rows.end_row();
            }
        }
        self.incoming = rows;
        self.theta.truncate(survivors);
        self.readout.truncate(survivors * self.outputs);
        self.feedback.truncate(survivors * self.outputs);
        self.state.truncate(self.inputs + survivors);
        self.next.truncate(self.inputs + survivors);
        self.activity_sum.truncate(self.inputs + survivors);
        self.activity_sum.fill(0.0);
        self.samples = 0;
        let after = self.incoming.source.len() + self.readout.len();
        (before - after, live.len() - survivors)
    }

    pub(crate) fn stats(&self) -> (usize, usize, bool) {
        let sparse = self.incoming.source.len();
        let cyclic = self.recurrent_core(&vec![true; sparse]).contains(&true);
        (self.theta.len(), sparse + self.readout.len(), cyclic)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use proptest::prelude::*;

    fn policy() -> Result<Policy, String> {
        Policy::parse(include_str!(
            "../../../../configuration/coupled-nn-policy.json"
        ))
    }

    #[test]
    fn invalid_budgets_signals_and_divergence_fail_closed() -> Result<(), String> {
        let p = policy()?;
        for (i, h, e, o) in [
            (0, 2, 8, 2),
            (1, 0, 8, 2),
            (1, 2, 8, 0),
            (1, 2, 5, 2),
            (usize::MAX, 1, 8, 2),
        ] {
            assert!(Graph::new(&p, i, h, e, o, 0).is_err());
        }
        let mut g = Graph::new(&p, 1, 1, 2, 1, 0)?;
        assert!(g.settle(&p, &[], false).is_err());
        assert!(g.settle(&p, &[f32::NAN], true).is_err());
        g.incoming.weight[0] = f32::INFINITY;
        assert!(g.settle(&p, &[0.0], false).is_err());
        g.incoming.weight[0] = 0.0;
        g.readout[0] = f32::INFINITY;
        assert!(g.settle(&p, &[0.0], false).is_err());
        assert_eq!(g.samples, 0);
        Ok(())
    }

    #[test]
    fn synchronous_ticks_clamp_inputs_and_stop_on_maximum_output_delta() -> Result<(), String> {
        let mut p = policy()?;
        p.normalize = false;
        p.initial_bias = 0.0;
        p.leak_alpha = 0.5;
        p.stability_epsilon = 0.0;
        p.min_propagation_ticks = 2;
        p.max_propagation_ticks = 2;
        let mut g = Graph::new(&p, 1, 2, 7, 2, 0)?;
        // u -> a, a -> b, b -> a. At t=1 only a fires. At t=2
        // b depends on a(t=1), never on its just-computed a(t=2).
        g.incoming = Incoming {
            start: vec![0, 2, 3],
            source: vec![0, 2, 1],
            weight: vec![1.0; 3],
        };
        g.readout = vec![1.0, 0.0, 0.0, 4.0];
        let first = g.settle(&p, &[2.0], false)?;
        assert_eq!(first, (vec![1.5, 2.0], 2, 2.0));
        assert_eq!(g.state, [2.0, 1.5, 0.5]);
        g.settle(&p, &[-1.0], false)?;
        assert_eq!(g.state, [-1.0, 0.0, 0.0]);
        assert_eq!(g.settle(&p, &[2.0], false)?, first);
        assert_eq!(g.samples, 0);
        assert_eq!(g.theta, vec![0.0; 2]);
        p.max_propagation_ticks = 6;
        p.stability_epsilon = 2.0;
        assert_eq!(g.settle(&p, &[2.0], false)?, first);
        p.min_propagation_ticks = 3;
        assert_eq!(g.settle(&p, &[0.0], false)?, (vec![0.0; 2], 3, 0.0));
        Ok(())
    }

    #[test]
    fn divisive_scaling_and_slow_thresholds_are_distinct_updates() -> Result<(), String> {
        let mut p = policy()?;
        p.normalize = true;
        p.target_total_activation = 8.0;
        p.normalization_epsilon = 1.0;
        p.homeostatic_threshold_rate = 0.25;
        p.leak_alpha = 1.0;
        p.initial_bias = 0.0;
        p.min_propagation_ticks = 1;
        p.max_propagation_ticks = 1;
        let mut g = Graph::new(&p, 1, 2, 4, 1, 0)?;
        g.incoming.source = vec![0, 0];
        g.incoming.weight = vec![6.0, 1.0];
        g.readout = vec![1.0, -1.0];
        assert_eq!(g.settle(&p, &[1.0], true)?, (vec![5.0], 1, 5.0));
        assert_eq!(g.state, [1.0, 6.0, 1.0]);
        assert_eq!(g.theta, [0.5, -0.75]);
        assert_eq!(g.activity_sum, [1.0, 6.0, 1.0]);
        let (y, _, _) = g.settle(&p, &[1.0], false)?;
        assert!((y[0] - (5.5 - 1.75) * 8.0 / 8.25).abs() < 1e-6);
        assert_eq!(g.theta, [0.5, -0.75]);
        assert_eq!(g.activity_sum, [1.0, 6.0, 1.0]);
        assert_eq!(g.samples, 1);
        Ok(())
    }

    #[test]
    fn exact_readout_delta_and_active_pair_feedback_alignment() -> Result<(), String> {
        let mut p = policy()?;
        p.weight_decay = 0.5;
        let mut g = Graph::new(&p, 2, 2, 8, 2, 0)?;
        g.incoming.source = vec![0, 1, 2, 2];
        g.incoming.start = vec![0, 3, 4];
        g.incoming.weight = vec![2.0; 4];
        g.feedback = vec![0.5, 1.0, 1.0, 1.0];
        g.readout = vec![1.0; 4];
        g.state = vec![2.0, -1.0, 4.0, 0.0];
        // delta = 0.5 * 2 + 1 * 1 = 2. Neither negative presynaptic
        // activity nor an inactive postsynaptic unit should incur decay.
        g.learn(&p, &[2.0, 1.0], 0.25);
        assert_eq!(g.readout, [3.0, 2.0, 1.0, 1.0]);
        assert_eq!(g.incoming.weight, [2.75, 2.0, 3.75, 2.0]);
        assert_eq!(g.feedback, [0.5, 1.0, 1.0, 1.0]);
        Ok(())
    }

    #[test]
    fn static_reservoir_trains_readout_only() -> Result<(), String> {
        let mut p = policy()?;
        p.static_reservoir = true;
        p.neurogenesis_fraction = 0.1;
        p.min_synapse_utility = 999.0;
        let mut g = Graph::new(&p, 2, 16, 128, 2, 4)?;
        let readout = g.readout.clone();
        let weights = g.incoming.weight.clone();
        assert_eq!(g.grow(&p), 0);
        g.settle(&p, &[0.0, 0.0], true)?;
        g.learn(&p, &[0.25, -0.5], 0.01);
        assert_eq!(g.prune(&p), (0, 0));
        assert_eq!(g.incoming.weight, weights);
        assert_ne!(g.readout, readout);
        assert_eq!(g.theta, [0.0; 16]);
        Ok(())
    }

    #[test]
    fn activity_not_weight_alone_decides_pruning_and_ties_are_stable() -> Result<(), String> {
        let mut p = policy()?;
        p.synapse_prune_fraction = 0.25;
        p.min_synapse_utility = 0.0;
        let mut g = Graph::new(&p, 2, 1, 5, 1, 4)?;
        g.incoming.source = vec![0, 1, 2, 0];
        g.incoming.weight = vec![100.0, 0.1, 1.0, 50.0];
        g.activity_sum = vec![0.0, 2.0, 2.0];
        g.samples = 2;
        assert_eq!(g.prune(&p), (1, 0));
        assert_eq!(g.incoming.weight, [0.1, 1.0, 50.0]);
        assert_eq!(g.incoming.source, [1, 2, 0]);
        assert_eq!(g.activity_sum, [0.0; 3]);
        assert_eq!(g.samples, 0);
        p.synapse_prune_fraction = 0.0;
        p.min_synapse_utility = 0.1;
        g.activity_sum = vec![0.0, 2.0, 2.0];
        g.samples = 2;
        assert_eq!(g.prune(&p), (1, 0));
        assert_eq!(g.incoming.weight, [0.1, 1.0]);
        Ok(())
    }

    #[test]
    fn cascade_peels_dangling_chain_and_preserves_surviving_cell_identity() -> Result<(), String> {
        let mut p = policy()?;
        p.synapse_prune_fraction = 0.0;
        p.min_synapse_utility = 0.5;
        let mut g = Graph::new(&p, 1, 5, 11, 1, 0)?;
        // 1 <- 3 <- 2 <- 1 breaks at 3 -> 1. 4 <-> 5 survives, with
        // an external input arriving at 5. All three doomed cells are peeled.
        g.incoming = Incoming {
            start: vec![0, 1, 2, 3, 4, 6],
            source: vec![3, 1, 2, 5, 4, 0],
            weight: vec![0.1, 1.0, 1.0, 1.0, 1.0, 1.0],
        };
        g.theta = vec![1.0, 2.0, 3.0, 4.0, 5.0];
        g.readout = vec![0.0, 0.0, 0.0, 2.0, 3.0];
        g.feedback = vec![0.0, 0.0, 0.0, -2.0, -3.0];
        g.activity_sum.fill(1.0);
        g.samples = 1;
        assert_eq!(g.stats(), (5, 11, true));
        assert_eq!(g.prune(&p), (6, 3));
        assert_eq!(g.stats(), (2, 5, true));
        assert_eq!(g.theta, [4.0, 5.0]);
        assert_eq!(g.readout, [2.0, 3.0]);
        assert_eq!(g.feedback, [-2.0, -3.0]);
        assert_eq!(g.incoming.start, [0, 1, 3]);
        assert_eq!(g.incoming.source, [2, 1, 0]);
        g.incoming.source[0] = 0;
        assert_eq!(g.stats(), (2, 5, false));
        p.min_synapse_utility = 0.0;
        assert_eq!(g.prune(&p), (5, 2));
        assert_eq!(g.stats(), (0, 0, false));
        assert!(g.settle(&p, &[1.0], false).is_err());
        Ok(())
    }

    #[test]
    fn stream_separation_and_replay_cover_growth() -> Result<(), String> {
        let mut p = policy()?;
        p.neurogenesis_fraction = 0.02;
        let mut g = Graph::new(&p, 10, 25, 400, 4, 10)?;
        let mut same = Graph::new(&p, 10, 25, 400, 4, 10)?;
        let other = Graph::new(&p, 10, 25, 400, 4, 11)?;
        assert_ne!(g.incoming.source, other.incoming.source);
        assert_ne!(g.readout, other.readout);
        assert_eq!(g.grow(&p), 1);
        assert_eq!(same.grow(&p), 1);
        assert_eq!(g.incoming.source, same.incoming.source);
        assert_eq!(g.incoming.weight, same.incoming.weight);
        assert_eq!(g.feedback, same.feedback);
        assert_eq!(
            g.settle(&p, &[1.0; 10], true)?,
            same.settle(&p, &[1.0; 10], true)?
        );
        p.neurogenesis_fraction = 0.0;
        assert_eq!(g.grow(&p), 0);
        Ok(())
    }

    proptest! {
        #[test]
        fn topology_and_normalization_invariants(seed in any::<[u8;32]>(), n in 10usize..70, fan in 1usize..13,
            k in 1usize..8, out in 1usize..9, signal in -1.0_f32..1.0, fraction in 0.0_f32..0.8) {
            let mut p = policy().map_err(TestCaseError::fail)?;
            p.seed = seed;
            p.target_total_activation = n as f32 * 0.01;
            p.initial_bias = 0.05;
            p.neurogenesis_fraction = 0.1;
            p.growth_edges_per_direction = k;
            p.synapse_prune_fraction = fraction;
            let edges = n * (fan + out);
            let mut g = Graph::new(&p,3,n,edges,out,0).map_err(TestCaseError::fail)?;
            prop_assert_eq!(g.stats(),(n,edges,true));
            let births = g.grow(&p);
            let grown = edges + births * (out + 2*k);
            prop_assert_eq!(g.stats(),(n+births,grown,true));
            let (output,ticks,residual) = g.settle(&p,&[signal,0.0,-signal],true).map_err(TestCaseError::fail)?;
            prop_assert!(ticks >= p.min_propagation_ticks && ticks <= p.max_propagation_ticks);
            prop_assert!(ticks == p.max_propagation_ticks || residual <= p.stability_epsilon);
            prop_assert_eq!(output.len(),out);
            let total: f32 = g.state[3..].iter().sum();
            prop_assert!((total-p.target_total_activation).abs() < 1e-5);
            prop_assert!(g.state[3..].iter().all(|a| *a >= 0.0));
            g.learn(&p,&output,p.nn1_learning_rate);
            let (removed,dead) = g.prune(&p);
            let (survivors,remaining,cyclic) = g.stats();
            prop_assert_eq!(survivors+dead,n+births);
            prop_assert_eq!(remaining+removed,grown);
            prop_assert_eq!(cyclic,survivors>0);
            prop_assert_eq!(g.incoming.start.len(),survivors+1);
            prop_assert_eq!(g.incoming.source.len(),g.incoming.weight.len());
            prop_assert!(g.incoming.source.iter().all(|&src| (src as usize) < survivors + 3));
            prop_assert_eq!(g.readout.len(),survivors*out);
            prop_assert_eq!(g.feedback.len(),survivors*out);
            p.synapse_prune_fraction = 0.0;
            prop_assert_eq!(g.prune(&p),(0,0));
        }
    }
}
