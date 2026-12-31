//! Clocked recurrent graph for the coupled policy. Inputs are clamped, hidden
//! cells communicate through `u16`-indexed incoming CSR rows (`6` bytes per
//! sparse synapse), and every hidden cell has a linear synapse to each output.
//! Feedback coefficients are fixed learning signals, not forward synapses.
//! Topology/growth and weights use separate domain-separated `ChaCha20Rng` streams.

use crate::coupled_nn_config::{Policy, PropagationMode};
use crate::rng::{NeuralStreamRole, neural_role_stream};
use crate::sha256::sha256_hex;
use rand_chacha::ChaCha20Rng;
use rand_chacha::rand_core::Rng;
use std::cmp::Ordering;
use std::collections::{BinaryHeap, VecDeque};

#[derive(Clone, Copy)]
struct WidestPathState {
    bot: f32,
    dist: usize,
    edge: usize,
    node: usize,
}

impl PartialEq for WidestPathState {
    fn eq(&self, other: &Self) -> bool {
        self.cmp(other) == Ordering::Equal
    }
}

impl Eq for WidestPathState {}

impl PartialOrd for WidestPathState {
    fn partial_cmp(&self, other: &Self) -> Option<Ordering> {
        Some(self.cmp(other))
    }
}

impl Ord for WidestPathState {
    fn cmp(&self, other: &Self) -> Ordering {
        self.bot
            .total_cmp(&other.bot)
            .then_with(|| other.dist.cmp(&self.dist))
            .then_with(|| other.edge.cmp(&self.edge))
            .then_with(|| other.node.cmp(&self.node))
    }
}

/// The two hot CSR arrays cost `6` bytes per sparse synapse (`u16` source + `f32` weight).
/// Sources index a single activation buffer (inputs first); rows index hidden cells only.
#[derive(Clone)]
struct Incoming {
    start: Vec<usize>,
    source: Vec<u16>,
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

    fn push(&mut self, source: usize, weight: f32) -> Result<(), String> {
        let idx = u16::try_from(source)
            .map_err(|_| "synapse source index exceeds u16 CSR capacity".to_owned())?;
        self.source.push(idx);
        self.weight.push(weight);
        Ok(())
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
                partial[k] += state[usize::from(src[k])] * w[k];
            }
        }
        let mut sum = (partial[0] + partial[1]) + (partial[2] + partial[3]);
        for (&src, &w) in tail.iter().zip(tail_w) {
            sum += state[usize::from(src)] * w;
        }
        sum
    }
}

/// Choose an index without modulo bias. The caller supplies a nonempty
/// population fitting `u32`.
pub(crate) fn unbiased_index(rng: &mut ChaCha20Rng, count: usize) -> usize {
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

/// Exact byte-level working-set footprint for cache analysis against L2 budgets.
#[derive(Clone, Copy, Debug, PartialEq)]
pub(crate) struct MemoryFootprint {
    pub(crate) sparse_synapses: usize,
    pub(crate) csr_row_ptr_bytes: usize,
    pub(crate) csr_source_bytes: usize,
    pub(crate) csr_weight_bytes: usize,
    pub(crate) forward_csr_bytes: usize,
    pub(crate) readout_bytes: usize,
    pub(crate) feedback_bytes: usize,
    pub(crate) node_buffers_bytes: usize,
    pub(crate) adjoint_workspace_bytes: usize,
    pub(crate) total_bytes: usize,
    pub(crate) bytes_per_sparse_synapse_hot: f64,
}

impl MemoryFootprint {
    pub(crate) fn to_json(self, l2_budget_bytes: usize) -> String {
        let l2_fraction = self.total_bytes as f64 / l2_budget_bytes as f64;
        format!(
            r#"{{"sparse_synapses":{},"csr_row_ptr_bytes":{},"csr_source_bytes":{},"csr_weight_bytes":{},"forward_csr_bytes":{},"readout_bytes":{},"feedback_bytes":{},"node_buffers_bytes":{},"adjoint_workspace_bytes":{},"total_bytes":{},"bytes_per_sparse_synapse_hot":{},"l2_fraction":{l2_fraction}}}"#,
            self.sparse_synapses,
            self.csr_row_ptr_bytes,
            self.csr_source_bytes,
            self.csr_weight_bytes,
            self.forward_csr_bytes,
            self.readout_bytes,
            self.feedback_bytes,
            self.node_buffers_bytes,
            self.adjoint_workspace_bytes,
            self.total_bytes,
            self.bytes_per_sparse_synapse_hot,
        )
    }
}

/// Diagnostics from one synchronous cyclic settling pass.
#[derive(Clone, Debug, PartialEq)]
pub(crate) struct SettleOutcome {
    pub(crate) output: Vec<f32>,
    pub(crate) ticks: usize,
    pub(crate) output_residual: f32,
    pub(crate) hidden_residual: f32,
    pub(crate) residual: f32,
    pub(crate) period2_residual: f32,
    pub(crate) settled: bool,
    pub(crate) oscillating: bool,
}

/// Diagnostics from one prune pass.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) struct PruneStats {
    pub(crate) pruned_edges: usize,
    pub(crate) isolated_deaths: usize,
    pub(crate) protected_grace_neurons: usize,
}

/// Optional structural constraints for [`Graph::prune_with_constraints`].
///
/// The Round 20 default [`Graph::prune`] uses [`PruneConstraints::unconstrained`],
/// preserving sealed Round 20 behavior and provenance digests bit-for-bit.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) struct PruneConstraints<'a> {
    /// Input channel indices (`< self.inputs`) that must retain at least one
    /// outgoing synapse to a surviving hidden neuron whenever one exists before pruning.
    /// Before ranking, lock one widest path to a readout if one exists. Each hidden
    /// unit keeps its widest remaining path; the input edge uses the whole path's
    /// bottleneck. Both break ties by fewer hops, then lower edge index. This need
    /// not select the shortest of all equally wide paths.
    pub(crate) protected_inputs: &'a [usize],
    /// When `true`, pruning rejects candidate edge deletions that would disconnect
    /// any surviving hidden neuron from all input channels and peels any pre-existing
    /// input-unreachable hidden islands.
    pub(crate) enforce_input_reachability: bool,
}

impl PruneConstraints<'static> {
    /// Unconstrained Round 20 default pruning behavior.
    pub(crate) const fn unconstrained() -> Self {
        Self {
            protected_inputs: &[],
            enforce_input_reachability: false,
        }
    }
}

/// Structural topology diagnostics including cyclicity and I/O reachability.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) struct GraphStats {
    pub(crate) hidden: usize,
    pub(crate) edges: usize,
    pub(crate) cyclic: bool,
    pub(crate) input_reachable: usize,
    pub(crate) output_reachable: usize,
    pub(crate) min_neuron_id: u64,
    pub(crate) max_neuron_id: u64,
}

/// Exact Almeida-Pineda equilibrium alignment diagnostic for one settled sample.
#[derive(Clone, Copy, Debug, PartialEq)]
pub(crate) struct AlmeidaPinedaSample {
    pub(crate) converged: bool,
    pub(crate) adjoint_ticks: usize,
    pub(crate) adjoint_residual: f64,
    pub(crate) cosine_alignment: f64,
    pub(crate) local_norm: f64,
    pub(crate) ap_norm: f64,
}

/// Grouping labels for read-only architectural snapshot serialization.
pub(crate) struct GraphSnapshotSpec<'a> {
    pub(crate) initial_hidden: usize,
    pub(crate) n_core_pops: usize,
    pub(crate) pop_labels: &'a [&'a str],
    pub(crate) input_group_of: &'a [usize],
    pub(crate) input_group_labels: &'a [&'a str],
    pub(crate) input_channel_names: Option<&'a [&'a str]>,
    pub(crate) output_labels: &'a [&'a str],
}

#[derive(Clone, Copy, Default)]
struct BundleAcc {
    count: usize,
    self_loops: usize,
    abs_sum: f64,
    signed_sum: f64,
    max_abs: f64,
}

impl BundleAcc {
    fn record(&mut self, w: f32, is_self_loop: bool) {
        let wf = f64::from(w);
        let aw = wf.abs();
        self.count += 1;
        self.self_loops += usize::from(is_self_loop);
        self.abs_sum += aw;
        self.signed_sum += wf;
        self.max_abs = self.max_abs.max(aw);
    }

    fn abs_mean(self) -> f64 {
        if self.count > 0 {
            self.abs_sum / self.count as f64
        } else {
            0.0
        }
    }

    fn signed_mean(self) -> f64 {
        if self.count > 0 {
            self.signed_sum / self.count as f64
        } else {
            0.0
        }
    }
}

fn sorted_quantile(sorted: &[f32], q_num: usize, q_den: usize) -> f64 {
    if sorted.is_empty() {
        return 0.0;
    }
    let last = sorted.len() - 1;
    let pos = (last * q_num) as f64 / q_den.max(1) as f64;
    let lo = pos as usize;
    let hi = (lo + 1).min(last);
    let frac = pos - lo as f64;
    f64::from(sorted[lo]) * (1.0 - frac) + f64::from(sorted[hi]) * frac
}

#[derive(Clone)]
pub(crate) struct Graph {
    topology_rng: ChaCha20Rng,
    weight_rng: ChaCha20Rng,
    inputs: usize,
    outputs: usize,
    incoming: Incoming,
    // Dense matrices are hidden-major, with one contiguous row per cell.
    readout: Vec<f32>,
    feedback: Vec<f32>,
    theta: Vec<f32>,
    age_cycles: Vec<usize>,
    neuron_ids: Vec<u64>,
    next_neuron_id: u64,
    state: Vec<f32>,
    next: Vec<f32>,
    prev_hidden: Vec<f32>,
    prev2_hidden: Vec<f32>,
    last_active_mask: Vec<bool>,
    last_raw_total: f32,
    activity_sum: Vec<f32>,
    samples: usize,
}

impl Graph {
    /// A shuffled directed ring gives every initial cell a predecessor and
    /// successor. Remaining sparse sources are sampled with replacement on
    /// Stream 1 (`TopologyAndGrowth`), while all weights draw from Stream 2
    /// (`InitialWeights`). Input and output channels remain structurally protected.
    pub(crate) fn new(
        p: &Policy,
        inputs: usize,
        hidden: usize,
        edges: usize,
        outputs: usize,
        network_id: u64,
        fold_id: u64,
    ) -> Result<Self, String> {
        if inputs == 0
            || hidden == 0
            || outputs == 0
            || inputs.saturating_add(hidden) > usize::from(u16::MAX)
            || edges / hidden <= outputs
        {
            return Err(
                "invalid graph dimensions, u16 CSR overflow, or insufficient synapses for ring and readout"
                    .into(),
            );
        }
        let mut topology_rng = neural_role_stream(
            p.seed,
            network_id,
            fold_id,
            NeuralStreamRole::TopologyAndGrowth,
        );
        let mut weight_rng = neural_role_stream(
            p.seed,
            network_id,
            fold_id,
            NeuralStreamRole::InitialWeights,
        );
        let mut ring: Vec<_> = (0..hidden).collect();
        for i in (1..hidden).rev() {
            ring.swap(i, unbiased_index(&mut topology_rng, i + 1));
        }
        let mut predecessor = vec![0; hidden];
        for (i, &cell) in ring.iter().enumerate() {
            predecessor[ring[(i + 1) % hidden]] = inputs + cell;
        }
        let sparse = edges - hidden * outputs;
        let mut incoming = Incoming::with_capacity(sparse);
        for (cell, pre) in predecessor.into_iter().enumerate() {
            incoming.push(pre, signed(&mut weight_rng, p.initial_weight_scale))?;
            let degree = sparse / hidden + usize::from(cell < sparse % hidden);
            for _ in 1..degree {
                let src = unbiased_index(&mut topology_rng, inputs + hidden);
                incoming.push(src, signed(&mut weight_rng, p.initial_weight_scale))?;
            }
            incoming.end_row();
        }
        let mut graph = Self {
            topology_rng,
            weight_rng,
            inputs,
            outputs,
            incoming,
            readout: Vec::with_capacity(hidden * outputs),
            feedback: Vec::with_capacity(hidden * outputs),
            theta: Vec::new(),
            age_cycles: Vec::new(),
            neuron_ids: Vec::new(),
            next_neuron_id: 0,
            state: Vec::new(),
            next: Vec::new(),
            prev_hidden: Vec::new(),
            prev2_hidden: Vec::new(),
            last_active_mask: Vec::new(),
            last_raw_total: 0.0,
            activity_sum: Vec::new(),
            samples: 0,
        };
        // Initial hidden neurons start mature (`age = grace_cycles`); newly born cells start at 0.
        graph.add_cells(p, hidden, p.grace_cycles);
        if p.propagation_mode == PropagationMode::RowL1Contraction {
            graph.enforce_row_l1_contraction(p.contraction_rho);
        }
        Ok(graph)
    }

    fn add_cells(&mut self, p: &Policy, count: usize, initial_age: usize) {
        for _ in 0..count * self.outputs {
            self.readout
                .push(signed(&mut self.weight_rng, p.initial_weight_scale));
            self.feedback
                .push(signed(&mut self.weight_rng, p.feedback_scale));
        }
        self.theta.resize(self.theta.len() + count, 0.0);
        self.age_cycles
            .resize(self.age_cycles.len() + count, initial_age);
        for _ in 0..count {
            self.neuron_ids.push(self.next_neuron_id);
            self.next_neuron_id += 1;
        }
        let hidden = self.theta.len();
        let size = self.inputs + hidden;
        self.state.resize(size, 0.0);
        self.next.resize(size, 0.0);
        self.prev_hidden.resize(hidden, 0.0);
        self.prev2_hidden.resize(hidden, 0.0);
        self.last_active_mask.resize(hidden, false);
        self.activity_sum.resize(size, 0.0);
    }

    /// Enforce strict recurrent row-L1 contraction `sum_{j in hidden} |w_ij| <= rho < 1`
    /// so Banach's fixed-point theorem guarantees a unique global fixed point without rescaling.
    fn enforce_row_l1_contraction(&mut self, rho: f32) {
        let hidden = self.theta.len();
        for cell in 0..hidden {
            let range = self.incoming.row(cell);
            let mut l1 = 0.0_f64;
            for (&src, &w) in self.incoming.source[range.clone()]
                .iter()
                .zip(&self.incoming.weight[range.clone()])
            {
                if usize::from(src) >= self.inputs {
                    l1 += f64::from(w.abs());
                }
            }
            let rho64 = f64::from(rho);
            // Clamping the denominator at `rho64` yields `factor == 1.0_f32` when `l1 <= rho64`,
            // eliminating the equivalent `l1 > rho64` vs `l1 >= rho64` boundary branch.
            let factor = (rho64 / l1.max(rho64)) as f32;
            for (&src, w) in self.incoming.source[range.clone()]
                .iter()
                .zip(&mut self.incoming.weight[range])
            {
                if usize::from(src) >= self.inputs {
                    *w *= factor;
                }
            }
        }
    }

    /// Add independently sampled incoming and outgoing synapses using Stream 1
    /// (`topology_rng`) for wiring and Stream 2 (`weight_rng`) for weights.
    /// Newly grown cells start at `age_cycles = 0` to receive `grace_cycles` protection.
    pub(crate) fn grow(&mut self, p: &Policy) -> Result<usize, String> {
        let old = self.theta.len();
        let births = (old as f32 * p.neurogenesis_fraction).round() as usize;
        if p.static_reservoir || births == 0 {
            return Ok(0);
        }
        let hidden = old.saturating_add(births);
        if self.inputs.saturating_add(hidden) > usize::from(u16::MAX) {
            return Err("neurogenesis exceeds u16 CSR node capacity".into());
        }
        let mut additions = vec![Vec::new(); hidden];
        for cell in old..hidden {
            for _ in 0..p.growth_edges_per_direction {
                let pre = unbiased_index(&mut self.topology_rng, self.inputs + hidden);
                let post = unbiased_index(&mut self.topology_rng, hidden);
                additions[cell].push(pre);
                additions[post].push(self.inputs + cell);
            }
        }
        let mut rows = Incoming::with_capacity(self.incoming.source.len());
        for (cell, sources) in additions.into_iter().enumerate() {
            if cell < old {
                let range = self.incoming.row(cell);
                rows.source
                    .extend_from_slice(&self.incoming.source[range.clone()]);
                rows.weight.extend_from_slice(&self.incoming.weight[range]);
            }
            for src in sources {
                rows.push(src, signed(&mut self.weight_rng, p.initial_weight_scale))?;
            }
            rows.end_row();
        }
        self.incoming = rows;
        self.add_cells(p, births, 0);
        if p.propagation_mode == PropagationMode::RowL1Contraction {
            self.enforce_row_l1_contraction(p.contraction_rho);
        }
        Ok(births)
    }

    /// Recompute a fixed point synchronously from zero hidden state using double
    /// buffering. Checks BOTH output residual and full hidden-state residual plus
    /// period-2 oscillation detection (`||h^(t) - h^(t-2)||_inf`).
    pub(crate) fn settle(
        &mut self,
        p: &Policy,
        input: &[f32],
        training: bool,
    ) -> Result<SettleOutcome, String> {
        if input.len() != self.inputs
            || self.theta.is_empty()
            || input.iter().any(|x| !x.is_finite())
        {
            return Err("invalid graph input or empty hidden layer".into());
        }
        self.state[..self.inputs].copy_from_slice(input);
        self.next[..self.inputs].copy_from_slice(input);
        self.state[self.inputs..].fill(0.0);
        self.prev_hidden.fill(0.0);
        self.prev2_hidden.fill(0.0);
        let mut output = vec![0.0; self.outputs];
        let mut previous_output = output.clone();
        let mut output_residual = 0.0_f32;
        let mut hidden_residual = 0.0_f32;
        let mut period2_residual = f32::INFINITY;
        let mut settled = false;
        let mut oscillating = false;
        let mut used = 0;

        for tick in 1..=p.max_propagation_ticks {
            self.prev2_hidden.copy_from_slice(&self.prev_hidden);
            self.prev_hidden.copy_from_slice(&self.state[self.inputs..]);
            let mut total = 0.0_f32;
            for ((i, slot), active) in self.next[self.inputs..]
                .iter_mut()
                .enumerate()
                .zip(self.last_active_mask.iter_mut())
            {
                let drive = p.initial_bias + self.incoming.input(i, &self.state) - self.theta[i];
                let z = (1.0 - p.leak_alpha) * self.state[self.inputs + i] + p.leak_alpha * drive;
                if !z.is_finite() {
                    return Err("non-finite recurrent drive".into());
                }
                *active = z > 0.0;
                let u = z.max(0.0);
                *slot = u;
                total += u;
            }
            if !total.is_finite() {
                return Err("non-finite activation sum".into());
            }
            self.last_raw_total = total;
            let scale = match p.propagation_mode {
                PropagationMode::SaturatingDivisive => {
                    1.0 / (1.0 + total / p.target_total_activation)
                }
                PropagationMode::ConstantSum => {
                    p.target_total_activation / (total + p.normalization_epsilon)
                }
                PropagationMode::RowL1Contraction | PropagationMode::Unnormalized => 1.0,
            };
            std::mem::swap(&mut self.state, &mut self.next);
            std::mem::swap(&mut output, &mut previous_output);
            output.fill(0.0);
            hidden_residual = 0.0_f32;
            period2_residual = if tick >= 3 { 0.0_f32 } else { f32::INFINITY };
            for (((a, prev), prev2), row) in self.state[self.inputs..]
                .iter_mut()
                .zip(&self.prev_hidden)
                .zip(&self.prev2_hidden)
                .zip(self.readout.chunks_exact(self.outputs))
            {
                *a *= scale;
                let dh = (*a - *prev).abs();
                if !dh.is_finite() {
                    return Err("non-finite hidden activation".into());
                }
                hidden_residual = hidden_residual.max(dh);
                if tick >= 3 {
                    period2_residual = period2_residual.max((*a - *prev2).abs());
                }
                for (y, w) in output.iter_mut().zip(row) {
                    *y += *a * w;
                }
            }
            output_residual = 0.0_f32;
            for (a, b) in output.iter().zip(&previous_output) {
                let delta = (a - b).abs();
                if !delta.is_finite() {
                    return Err("non-finite readout".into());
                }
                output_residual = output_residual.max(delta);
            }
            used = tick;
            if tick >= p.min_propagation_ticks {
                if output_residual <= p.stability_epsilon && hidden_residual <= p.stability_epsilon
                {
                    settled = true;
                    break;
                }
                if tick >= 3 && period2_residual <= p.stability_epsilon {
                    oscillating = true;
                    break;
                }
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
        Ok(SettleOutcome {
            output,
            ticks: used,
            output_residual,
            hidden_residual,
            residual: output_residual.max(hidden_residual),
            period2_residual,
            settled,
            oscillating,
        })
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
                let activity = self.state[usize::from(pre)];
                if activity > 0.0 {
                    *w += lr * (delta * activity - p.weight_decay * *w);
                }
            }
        }
        if !p.static_reservoir && p.propagation_mode == PropagationMode::RowL1Contraction {
            self.enforce_row_l1_contraction(p.contraction_rho);
        }
    }

    /// Exact Almeida-Pineda equilibrium adjoint solve `(I - J^T) z = d` using zero
    /// transpose-CSR memory and zero per-tick trajectory storage. Returns the exact
    /// implicit weight ascent vector `-dL/dw` along every sparse synapse.
    pub(crate) fn almeida_pineda_gradients(
        &self,
        p: &Policy,
        error: &[f32],
    ) -> Result<(Vec<f64>, bool, usize, f64), String> {
        if error.len() != self.outputs {
            return Err("invalid error dimension for Almeida-Pineda solve".into());
        }
        let hidden = self.theta.len();
        let mut direct = vec![0.0_f64; hidden];
        for (i, d_i) in direct.iter_mut().enumerate() {
            let row = &self.readout[i * self.outputs..(i + 1) * self.outputs];
            let mut acc = 0.0_f64;
            for (&w, &e) in row.iter().zip(error) {
                acc += f64::from(w) * f64::from(e);
            }
            *d_i = acc;
        }
        let mut z = direct.clone();
        let mut next_z = vec![0.0_f64; hidden];
        let mut g_tilde = vec![0.0_f64; hidden];
        let alpha = f64::from(p.leak_alpha);
        let one_minus_alpha = 1.0 - alpha;
        let raw_total = f64::from(self.last_raw_total);
        let target_a = f64::from(p.target_total_activation);
        let norm_eps = f64::from(p.normalization_epsilon);
        let tol = f64::from(p.stability_epsilon);
        let mut converged = false;
        let mut used = 0;
        let mut residual = f64::INFINITY;

        let compute_g_tilde = |v: &[f64], out: &mut [f64]| match p.propagation_mode {
            PropagationMode::SaturatingDivisive => {
                let denom = 1.0 + raw_total / target_a;
                let mut hv = 0.0_f64;
                for (i, &vi) in v.iter().enumerate() {
                    hv += f64::from(self.state[self.inputs + i]) * vi;
                }
                let shift = hv / target_a;
                for i in 0..hidden {
                    out[i] = if self.last_active_mask[i] {
                        (v[i] - shift) / denom
                    } else {
                        0.0
                    };
                }
            }
            PropagationMode::ConstantSum => {
                let s = raw_total + norm_eps;
                let mut hv = 0.0_f64;
                for (i, &vi) in v.iter().enumerate() {
                    hv += f64::from(self.state[self.inputs + i]) * vi;
                }
                for i in 0..hidden {
                    out[i] = if self.last_active_mask[i] {
                        (target_a * v[i] - hv) / s
                    } else {
                        0.0
                    };
                }
            }
            PropagationMode::RowL1Contraction | PropagationMode::Unnormalized => {
                for i in 0..hidden {
                    out[i] = if self.last_active_mask[i] { v[i] } else { 0.0 };
                }
            }
        };

        for tick in 1..=p.almeida_pineda_max_ticks {
            compute_g_tilde(&z, &mut g_tilde);
            for i in 0..hidden {
                next_z[i] = direct[i] + one_minus_alpha * g_tilde[i];
            }
            // Scatter-add J^T contribution directly over forward CSR (zero transpose CSR).
            for (post, &g) in g_tilde.iter().enumerate() {
                if g == 0.0 {
                    continue;
                }
                let coeff = alpha * g;
                let range = self.incoming.row(post);
                for (&src, &w) in self.incoming.source[range.clone()]
                    .iter()
                    .zip(&self.incoming.weight[range])
                {
                    let s = usize::from(src);
                    if s >= self.inputs {
                        next_z[s - self.inputs] += coeff * f64::from(w);
                    }
                }
            }
            residual = 0.0_f64;
            let mut max_mag = 0.0_f64;
            for i in 0..hidden {
                let diff = (next_z[i] - z[i]).abs();
                if !diff.is_finite() {
                    return Ok((
                        vec![0.0; self.incoming.source.len()],
                        false,
                        tick,
                        f64::INFINITY,
                    ));
                }
                residual = residual.max(diff);
                max_mag = max_mag.max(next_z[i].abs());
            }
            std::mem::swap(&mut z, &mut next_z);
            used = tick;
            if residual <= tol {
                converged = true;
                break;
            }
            if max_mag > 1.0e12 {
                break;
            }
        }
        compute_g_tilde(&z, &mut g_tilde);
        let mut grad = Vec::with_capacity(self.incoming.source.len());
        for (post, &gt) in g_tilde.iter().enumerate() {
            let g = alpha * gt;
            let range = self.incoming.row(post);
            for &src in &self.incoming.source[range] {
                grad.push(g * f64::from(self.state[usize::from(src)]));
            }
        }
        Ok((grad, converged, used, residual))
    }

    /// Measure empirical cosine directional alignment between the local 3-factor
    /// feedback-alignment update and the exact Almeida-Pineda implicit fixed-point gradient.
    pub(crate) fn almeida_pineda_alignment(
        &self,
        p: &Policy,
        error: &[f32],
    ) -> Result<AlmeidaPinedaSample, String> {
        let (ap_grad, converged, adjoint_ticks, adjoint_residual) =
            self.almeida_pineda_gradients(p, error)?;
        let hidden = self.theta.len();
        let mut dot = 0.0_f64;
        let mut local_sq = 0.0_f64;
        let mut ap_sq = 0.0_f64;
        for post in 0..hidden {
            let a = self.state[self.inputs + post];
            let delta = if a > 0.0 {
                let row = &self.feedback[post * self.outputs..(post + 1) * self.outputs];
                let mut d = 0.0_f64;
                for (&b, &e) in row.iter().zip(error) {
                    d += f64::from(b) * f64::from(e);
                }
                d
            } else {
                0.0
            };
            let range = self.incoming.row(post);
            for (e_idx, &src) in range.clone().zip(&self.incoming.source[range]) {
                let pre = f64::from(self.state[usize::from(src)]).max(0.0);
                // `delta` is already zero whenever `a <= 0.0`, avoiding a redundant second `a > 0.0` check.
                let local = delta * pre;
                let ap = ap_grad[e_idx];
                dot += local * ap;
                local_sq += local * local;
                ap_sq += ap * ap;
            }
        }
        let local_norm = local_sq.sqrt();
        let ap_norm = ap_sq.sqrt();
        let cosine_alignment = if local_norm > 0.0 && ap_norm > 0.0 {
            (dot / (local_norm * ap_norm)).clamp(-1.0, 1.0)
        } else {
            0.0
        };
        Ok(AlmeidaPinedaSample {
            converged,
            adjoint_ticks,
            adjoint_residual,
            cosine_alignment,
            local_norm,
            ap_norm,
        })
    }

    /// Peel zero-in/zero-out hidden vertices to a fixed point. Inputs and
    /// readouts cannot keep an isolated recurrent vertex alive. A finite
    /// directed graph contains a cycle iff its peeled core is nonempty.
    fn recurrent_core(&self, keep: &[bool]) -> Vec<bool> {
        let hidden = self.theta.len();
        self.constrained_core_on_allowed(
            keep,
            &vec![true; hidden],
            &vec![false; hidden],
            PruneConstraints::unconstrained(),
        )
    }

    /// Hidden vertices that can reach at least one output channel via a non-zero
    /// readout weight or directed path of kept hidden edges to one.
    fn output_reachable(&self, keep: &[bool]) -> Vec<bool> {
        let hidden = self.theta.len();
        let all_live = vec![true; hidden];
        self.output_reachable_on_live(keep, &all_live)
    }

    /// Hidden vertices in `live` that can reach at least one output channel via a
    /// non-zero readout weight or a directed path of kept hidden edges through `live`.
    fn output_reachable_on_live(&self, keep: &[bool], live: &[bool]) -> Vec<bool> {
        let hidden = self.theta.len();
        let mut reach = vec![false; hidden];
        let mut queue = VecDeque::new();
        for (i, r) in reach.iter_mut().enumerate() {
            if !live[i] {
                continue;
            }
            let row = &self.readout[i * self.outputs..(i + 1) * self.outputs];
            if row.iter().any(|w| *w != 0.0) {
                *r = true;
                queue.push_back(i);
            }
        }
        let mut pops = 0usize;
        while let Some(post) = queue.pop_front() {
            // Every live hidden vertex is enqueued at most once, so this sweep pops at
            // most `hidden` items; a runaway worklist fails fast in debug builds.
            pops = pops.saturating_add(1);
            debug_assert!(
                pops <= hidden,
                "output reachability must pop each hidden vertex at most once"
            );
            for e in self.incoming.row(post) {
                if !keep[e] {
                    continue;
                }
                let src = usize::from(self.incoming.source[e]);
                if src >= self.inputs {
                    let u = src - self.inputs;
                    if live[u] && !reach[u] {
                        reach[u] = true;
                        queue.push_back(u);
                    }
                }
            }
        }
        reach
    }

    /// Hidden vertices reachable from at least one input channel via kept edges.
    fn input_reachable(&self, keep: &[bool]) -> Vec<bool> {
        let hidden = self.theta.len();
        let all_live = vec![true; hidden];
        self.input_reachable_on_live(keep, &all_live)
    }

    /// Hidden vertices in `live` reachable from at least one input channel via kept edges
    /// whose endpoints remain in `live`.
    fn input_reachable_on_live(&self, keep: &[bool], live: &[bool]) -> Vec<bool> {
        let hidden = self.theta.len();
        let mut reach = vec![false; hidden];
        let mut outgoing = vec![Vec::new(); hidden];
        let mut queue = VecDeque::new();
        for (post, r_post) in reach.iter_mut().enumerate() {
            if !live[post] {
                continue;
            }
            for e in self.incoming.row(post) {
                if !keep[e] {
                    continue;
                }
                let src = usize::from(self.incoming.source[e]);
                if src < self.inputs {
                    if !*r_post {
                        *r_post = true;
                        queue.push_back(post);
                    }
                } else {
                    let pre = src - self.inputs;
                    if live[pre] {
                        outgoing[pre].push(post);
                    }
                }
            }
        }
        let mut pops = 0usize;
        while let Some(u) = queue.pop_front() {
            // Every live hidden vertex is enqueued at most once, so this sweep pops at
            // most `hidden` items; a runaway worklist fails fast in debug builds.
            pops = pops.saturating_add(1);
            debug_assert!(
                pops <= hidden,
                "input reachability must pop each hidden vertex at most once"
            );
            for &v in &outgoing[u] {
                if !reach[v] {
                    reach[v] = true;
                    queue.push_back(v);
                }
            }
        }
        reach
    }

    fn protected_input_satisfied(
        &self,
        keep: &[bool],
        live: &[bool],
        out_reach: &[bool],
        input_idx: usize,
        need_output_path: bool,
    ) -> bool {
        for (post, &alive) in live.iter().enumerate() {
            if !alive || (need_output_path && !out_reach[post]) {
                continue;
            }
            for e in self.incoming.row(post) {
                if keep[e] && usize::from(self.incoming.source[e]) == input_idx {
                    return true;
                }
            }
        }
        false
    }

    /// Constrained survival core on `allowed`: non-grace hidden vertices must have at
    /// least one outgoing kept synapse to a surviving hidden vertex and at least one
    /// incoming kept synapse from a surviving hidden vertex (or from an active/protected
    /// input channel when constrained reachability or input protection is active).
    fn constrained_core_on_allowed(
        &self,
        keep: &[bool],
        allowed: &[bool],
        grace: &[bool],
        constraints: PruneConstraints<'_>,
    ) -> Vec<bool> {
        let hidden = self.theta.len();
        let mut live = allowed.to_vec();
        // Every round but the last removes at least one cell.
        for _ in 0..=hidden {
            let mut has_in = vec![false; hidden];
            let mut has_out = vec![false; hidden];
            for post in 0..hidden {
                if !live[post] {
                    continue;
                }
                for e in self.incoming.row(post) {
                    if !keep[e] {
                        continue;
                    }
                    let src = usize::from(self.incoming.source[e]);
                    if src >= self.inputs {
                        let pre = src - self.inputs;
                        if live[pre] {
                            has_in[post] = true;
                            has_out[pre] = true;
                        }
                    } else if constraints.enforce_input_reachability
                        || constraints.protected_inputs.contains(&src)
                    {
                        has_in[post] = true;
                    }
                }
            }
            let mut changed = false;
            for i in 0..hidden {
                if live[i] && !grace[i] && !(has_in[i] && has_out[i]) {
                    live[i] = false;
                    changed = true;
                }
            }
            if !changed {
                break;
            }
        }
        live
    }

    /// Peel `allowed_init` to the joint fixed point of [`Self::constrained_core_on_allowed`]
    /// and (when `enforce_input_reachability` is enabled) [`Self::input_reachable_on_live`].
    fn peel_constrained_live(
        &self,
        keep: &[bool],
        allowed_init: &[bool],
        grace: &[bool],
        constraints: PruneConstraints<'_>,
    ) -> Vec<bool> {
        let hidden = self.theta.len();
        let mut live = self.constrained_core_on_allowed(keep, allowed_init, grace, constraints);
        if constraints.enforce_input_reachability {
            for _ in 0..=hidden {
                let reach = self.input_reachable_on_live(keep, &live);
                let allowed: Vec<bool> = (0..hidden).map(|i| live[i] && reach[i]).collect();
                let next_live =
                    self.constrained_core_on_allowed(keep, &allowed, grace, constraints);
                if next_live == live {
                    break;
                }
                live = next_live;
            }
        }
        live
    }

    /// For each hidden unit, keep the path to a readout with the largest minimum
    /// `|weight|`. Choose the input edge by the whole path's bottleneck. At both
    /// steps prefer fewer hops, then a lower edge index, on ties. A narrow input
    /// edge can hide a difference in the remaining widths, so the locked path is
    /// widest but not necessarily the shortest among equally wide paths.
    /// If no readout is reachable, lock the largest-`|weight|` direct synapse.
    /// Locked synapses are kept and hidden units on locked paths are exempted from
    /// isolated-unit removal in every subsequent check, just as grace-period units are.
    fn lock_protected_input_paths(
        &self,
        protected_inputs: &[usize],
        locked_edge: &mut [bool],
        shielded_hidden: &mut [bool],
    ) -> Vec<(usize, bool)> {
        let hidden = self.theta.len();
        let mut active_protected = Vec::new();
        // When `hidden == 0`, the loops below already execute zero iterations and return empty.
        if protected_inputs.is_empty() {
            return active_protected;
        }

        let mut rev_adj: Vec<Vec<(usize, usize, f32)>> = vec![Vec::new(); hidden];
        for (post, rev_post) in rev_adj.iter_mut().enumerate() {
            for e in self.incoming.row(post) {
                let src = usize::from(self.incoming.source[e]);
                if src >= self.inputs {
                    rev_post.push((src - self.inputs, e, self.incoming.weight[e].abs()));
                }
            }
        }

        let mut best_to_out: Vec<Option<(f32, usize, usize)>> = vec![None; hidden];
        let mut next_hop: Vec<Option<(usize, usize)>> = vec![None; hidden];
        let mut heap = BinaryHeap::new();
        for (i, slot) in best_to_out.iter_mut().enumerate() {
            let has_direct_readout = self.readout[i * self.outputs..(i + 1) * self.outputs]
                .iter()
                .any(|&w| w != 0.0);
            if has_direct_readout {
                *slot = Some((f32::INFINITY, 0, 0));
                heap.push(WidestPathState {
                    bot: f32::INFINITY,
                    dist: 0,
                    edge: 0,
                    node: i,
                });
            }
        }

        while let Some(cur) = heap.pop() {
            if best_to_out[cur.node] != Some((cur.bot, cur.dist, cur.edge)) {
                continue;
            }
            let cand_dist = cur.dist.saturating_add(1);
            for &(pre, e, w) in &rev_adj[cur.node] {
                let cand_bot = cur.bot.min(w);
                let better = best_to_out[pre].is_none_or(|(b_bot, b_dist, b_e)| {
                    cand_bot
                        .total_cmp(&b_bot)
                        .then(b_dist.cmp(&cand_dist))
                        .then(b_e.cmp(&e))
                        .is_gt()
                });
                if better {
                    best_to_out[pre] = Some((cand_bot, cand_dist, e));
                    next_hop[pre] = Some((e, cur.node));
                    heap.push(WidestPathState {
                        bot: cand_bot,
                        dist: cand_dist,
                        edge: e,
                        node: pre,
                    });
                }
            }
        }

        for &inp in protected_inputs {
            if inp >= self.inputs || active_protected.iter().any(|&(seen, _)| seen == inp) {
                continue;
            }
            let mut best_out: Option<(f32, usize, usize, usize)> = None;
            for (post, &to_out) in best_to_out.iter().enumerate() {
                let Some((post_bot, post_dist, _)) = to_out else {
                    continue;
                };
                for e in self.incoming.row(post) {
                    if usize::from(self.incoming.source[e]) == inp {
                        let path_bot = post_bot.min(self.incoming.weight[e].abs());
                        let take = best_out.is_none_or(|(b_bot, b_dist, b_e, _)| {
                            path_bot
                                .total_cmp(&b_bot)
                                .then(b_dist.cmp(&post_dist))
                                .then(b_e.cmp(&e))
                                .is_gt()
                        });
                        if take {
                            best_out = Some((path_bot, post_dist, e, post));
                        }
                    }
                }
            }
            if let Some((_, _, e0, start_post)) = best_out {
                locked_edge[e0] = true;
                shielded_hidden[start_post] = true;
                let mut cur = start_post;
                while let Some((edge_next, succ)) = next_hop[cur] {
                    locked_edge[edge_next] = true;
                    shielded_hidden[succ] = true;
                    cur = succ;
                }
                active_protected.push((inp, true));
                continue;
            }

            let mut best_direct: Option<(f32, usize, usize)> = None;
            for post in 0..hidden {
                for e in self.incoming.row(post) {
                    if usize::from(self.incoming.source[e]) == inp {
                        let w = self.incoming.weight[e].abs();
                        let take = best_direct
                            .is_none_or(|(bw, be, _)| w.total_cmp(&bw).then(be.cmp(&e)).is_gt());
                        if take {
                            best_direct = Some((w, e, post));
                        }
                    }
                }
            }
            if let Some((_, e0, post)) = best_direct {
                locked_edge[e0] = true;
                shielded_hidden[post] = true;
                active_protected.push((inp, false));
            }
        }
        active_protected
    }

    /// Rank non-grace sparse edges by `|w| * mean_activity(pre)` and prune a quota of
    /// `round(sparse_edges * synapse_prune_fraction)` edges plus any below
    /// `min_synapse_utility`. Newly grown hidden neurons inside their `grace_cycles`
    /// window (`age_cycles < grace_cycles`) are shielded from pruning and isolation
    /// culling; surviving neurons advance `age_cycles += 1`.
    ///
    /// Default Round 20 behavior reports (rather than enforces) input reachability and
    /// does not shield individual input channels from losing all outgoing synapses;
    /// opt-in enforcement is provided by [`Graph::prune_with_constraints`].
    pub(crate) fn prune(&mut self, p: &Policy) -> PruneStats {
        self.prune_with_constraints(p, PruneConstraints::unconstrained())
    }

    /// Prune sparse synapses with optional protected-input and input-reachability
    /// constraints. When `constraints == PruneConstraints::unconstrained()`, executes
    /// the exact Round 20 default algorithm bit-for-bit.
    pub(crate) fn prune_with_constraints(
        &mut self,
        p: &Policy,
        constraints: PruneConstraints<'_>,
    ) -> PruneStats {
        if p.static_reservoir {
            return PruneStats {
                pruned_edges: 0,
                isolated_deaths: 0,
                protected_grace_neurons: 0,
            };
        }
        let hidden = self.theta.len();
        let before = self.incoming.source.len() + self.readout.len();
        let count = self.incoming.source.len();
        let grace: Vec<bool> = self
            .age_cycles
            .iter()
            .map(|&age| age < p.grace_cycles)
            .collect();
        let protected_grace_neurons = grace.iter().filter(|&&g| g).count();
        let mut keep = vec![true; count];
        let quota = (count as f32 * p.synapse_prune_fraction).round() as usize;
        let constrained =
            !constraints.protected_inputs.is_empty() || constraints.enforce_input_reachability;

        let live: Vec<bool> = if !constrained {
            if quota > 0 || p.min_synapse_utility > 0.0 {
                let samples = self.samples.max(1) as f32;
                let mut rank = Vec::with_capacity(count);
                for post in 0..hidden {
                    for e in self.incoming.row(post) {
                        let src = usize::from(self.incoming.source[e]);
                        let edge_in_grace =
                            grace[post] || (src >= self.inputs && grace[src - self.inputs]);
                        if edge_in_grace {
                            continue;
                        }
                        let utility =
                            self.incoming.weight[e].abs() * (self.activity_sum[src] / samples);
                        keep[e] = utility >= p.min_synapse_utility;
                        rank.push((utility, e));
                    }
                }
                let effective_quota = quota.min(rank.len());
                if effective_quota < rank.len() {
                    rank.select_nth_unstable_by(effective_quota, |a, b| {
                        a.0.total_cmp(&b.0).then(a.1.cmp(&b.1))
                    });
                }
                for &(_, e) in rank.iter().take(effective_quota) {
                    keep[e] = false;
                }
            }
            self.recurrent_core(&keep)
                .into_iter()
                .zip(&grace)
                .map(|(in_core, &in_grace)| in_core || in_grace)
                .collect()
        } else {
            let mut locked_edge = vec![false; count];
            let mut shielded = grace.clone();
            let active_protected = self.lock_protected_input_paths(
                constraints.protected_inputs,
                &mut locked_edge,
                &mut shielded,
            );
            let all_hidden = vec![true; hidden];
            let live_init = self.peel_constrained_live(&keep, &all_hidden, &shielded, constraints);
            let reach_init = if constraints.enforce_input_reachability {
                self.input_reachable_on_live(&keep, &live_init)
            } else {
                Vec::new()
            };
            if quota > 0 || p.min_synapse_utility > 0.0 {
                let samples = self.samples.max(1) as f32;
                let mut rank = Vec::with_capacity(count);
                for post in 0..hidden {
                    if !live_init[post] {
                        continue;
                    }
                    for e in self.incoming.row(post) {
                        let src = usize::from(self.incoming.source[e]);
                        if src >= self.inputs && !live_init[src - self.inputs] {
                            continue;
                        }
                        let edge_in_grace =
                            grace[post] || (src >= self.inputs && grace[src - self.inputs]);
                        if edge_in_grace || locked_edge[e] {
                            continue;
                        }
                        let utility =
                            self.incoming.weight[e].abs() * (self.activity_sum[src] / samples);
                        rank.push((utility, e));
                    }
                }
                rank.sort_by(|a, b| a.0.total_cmp(&b.0).then(a.1.cmp(&b.1)));
                let effective_quota = quota.min(rank.len());
                let mut dropped = 0usize;
                for &(utility, e) in &rank {
                    let below_min = utility < p.min_synapse_utility;
                    if !below_min && dropped >= effective_quota {
                        break;
                    }
                    keep[e] = false;
                    let live_after =
                        self.constrained_core_on_allowed(&keep, &live_init, &shielded, constraints);
                    let out_after = self.output_reachable_on_live(&keep, &live_after);
                    let protected_ok = active_protected.iter().all(|&(inp, need_out)| {
                        self.protected_input_satisfied(
                            &keep,
                            &live_after,
                            &out_after,
                            inp,
                            need_out,
                        )
                    });
                    let reach_ok = if constraints.enforce_input_reachability {
                        let reach_after = self.input_reachable_on_live(&keep, &live_after);
                        (0..hidden).all(|i| !(live_after[i] && reach_init[i]) || reach_after[i])
                    } else {
                        true
                    };
                    if protected_ok && reach_ok {
                        dropped += 1;
                    } else {
                        keep[e] = true;
                    }
                }
            }
            let live_final =
                self.constrained_core_on_allowed(&keep, &live_init, &shielded, constraints);
            let out_final = self.output_reachable_on_live(&keep, &live_final);
            debug_assert!(active_protected.iter().all(|&(inp, need_out)| {
                self.protected_input_satisfied(&keep, &live_final, &out_final, inp, need_out)
            }));
            live_final
        };
        let mut remap: Vec<_> = (0..self.inputs).collect();
        let mut rows = Incoming::with_capacity(count);
        let mut survivors = 0;
        for (i, &alive) in live.iter().enumerate() {
            remap.push(self.inputs + survivors);
            if alive {
                self.theta[survivors] = self.theta[i];
                self.age_cycles[survivors] = self.age_cycles[i].saturating_add(1);
                self.neuron_ids[survivors] = self.neuron_ids[i];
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
                    let src = usize::from(self.incoming.source[e]);
                    if keep[e] && (src < self.inputs || live[src - self.inputs]) {
                        // Remapped indices are strictly <= original u16 indices.
                        let _ = rows.push(remap[src], self.incoming.weight[e]);
                    }
                }
                rows.end_row();
            }
        }
        self.incoming = rows;
        self.theta.truncate(survivors);
        self.age_cycles.truncate(survivors);
        self.neuron_ids.truncate(survivors);
        self.readout.truncate(survivors * self.outputs);
        self.feedback.truncate(survivors * self.outputs);
        self.state.truncate(self.inputs + survivors);
        self.next.truncate(self.inputs + survivors);
        self.prev_hidden.truncate(survivors);
        self.prev2_hidden.truncate(survivors);
        self.last_active_mask.truncate(survivors);
        self.activity_sum.truncate(self.inputs + survivors);
        self.activity_sum.fill(0.0);
        self.samples = 0;
        let after = self.incoming.source.len() + self.readout.len();
        PruneStats {
            pruned_edges: before - after,
            isolated_deaths: live.len() - survivors,
            protected_grace_neurons,
        }
    }

    pub(crate) fn memory_footprint(&self) -> MemoryFootprint {
        let sparse = self.incoming.source.len();
        let csr_row_ptr_bytes = self.incoming.start.len() * std::mem::size_of::<usize>();
        let csr_source_bytes = sparse * std::mem::size_of::<u16>();
        let csr_weight_bytes = sparse * std::mem::size_of::<f32>();
        let forward_csr_bytes = csr_row_ptr_bytes + csr_source_bytes + csr_weight_bytes;
        let readout_bytes = self.readout.len() * std::mem::size_of::<f32>();
        let feedback_bytes = self.feedback.len() * std::mem::size_of::<f32>();
        let node_buffers_bytes = self.theta.len() * std::mem::size_of::<f32>()
            + self.age_cycles.len() * std::mem::size_of::<usize>()
            + self.neuron_ids.len() * std::mem::size_of::<u64>()
            + (self.state.len() + self.next.len() + self.activity_sum.len())
                * std::mem::size_of::<f32>()
            + (self.prev_hidden.len() + self.prev2_hidden.len()) * std::mem::size_of::<f32>()
            // `bool` is one byte wide, so the slice size is the element count itself.
            + std::mem::size_of_val(self.last_active_mask.as_slice());
        // Adjoint solve uses three f64 vectors of length `hidden` (zero transpose CSR).
        let adjoint_workspace_bytes = 3 * self.theta.len() * std::mem::size_of::<f64>();
        let total_bytes = forward_csr_bytes + readout_bytes + feedback_bytes + node_buffers_bytes;
        let bytes_per_sparse_synapse_hot = if sparse > 0 {
            (csr_source_bytes + csr_weight_bytes) as f64 / sparse as f64
        } else {
            0.0
        };
        MemoryFootprint {
            sparse_synapses: sparse,
            csr_row_ptr_bytes,
            csr_source_bytes,
            csr_weight_bytes,
            forward_csr_bytes,
            readout_bytes,
            feedback_bytes,
            node_buffers_bytes,
            adjoint_workspace_bytes,
            total_bytes,
            bytes_per_sparse_synapse_hot,
        }
    }

    pub(crate) fn stats(&self) -> GraphStats {
        let sparse = self.incoming.source.len();
        let all_kept = vec![true; sparse];
        let cyclic = self.recurrent_core(&all_kept).contains(&true);
        let input_reachable = self
            .input_reachable(&all_kept)
            .into_iter()
            .filter(|&x| x)
            .count();
        let output_reachable = self
            .output_reachable(&all_kept)
            .into_iter()
            .filter(|&x| x)
            .count();
        let min_neuron_id = self.neuron_ids.iter().copied().min().unwrap_or(0);
        let max_neuron_id = self.neuron_ids.iter().copied().max().unwrap_or(0);
        GraphStats {
            hidden: self.theta.len(),
            edges: sparse + self.readout.len(),
            cyclic,
            input_reachable,
            output_reachable,
            min_neuron_id,
            max_neuron_id,
        }
    }

    /// Deterministic cryptographic digest of the entire parameter, threshold,
    /// and topology state for exact mutation-freedom and replay proofs.
    pub(crate) fn state_sha256(&self) -> String {
        let mut bytes = Vec::with_capacity(
            32 + self.incoming.start.len() * 8
                + self.incoming.source.len() * 2
                + self.incoming.weight.len() * 4
                + self.readout.len() * 4
                + self.feedback.len() * 4
                + self.theta.len() * 4,
        );
        bytes.extend_from_slice(&(self.inputs as u64).to_le_bytes());
        bytes.extend_from_slice(&(self.outputs as u64).to_le_bytes());
        bytes.extend_from_slice(&(self.samples as u64).to_le_bytes());
        for &s in &self.incoming.start {
            bytes.extend_from_slice(&(s as u64).to_le_bytes());
        }
        for &src in &self.incoming.source {
            bytes.extend_from_slice(&src.to_le_bytes());
        }
        for &w in &self.incoming.weight {
            bytes.extend_from_slice(&w.to_bits().to_le_bytes());
        }
        for &w in &self.readout {
            bytes.extend_from_slice(&w.to_bits().to_le_bytes());
        }
        for &w in &self.feedback {
            bytes.extend_from_slice(&w.to_bits().to_le_bytes());
        }
        for &t in &self.theta {
            bytes.extend_from_slice(&t.to_bits().to_le_bytes());
        }
        for &age in &self.age_cycles {
            bytes.extend_from_slice(&(age as u64).to_le_bytes());
        }
        for &id in &self.neuron_ids {
            bytes.extend_from_slice(&id.to_le_bytes());
        }
        sha256_hex(&bytes)
    }

    /// Maps a permanent `neuron_id` to its read-only display subpopulation index
    /// (`0..n_core_pops` for initial cells, `n_core_pops` for constructively grown cells).
    #[inline]
    pub(crate) fn hidden_pop_index(
        neuron_id: u64,
        initial_hidden: usize,
        n_core_pops: usize,
    ) -> usize {
        if initial_hidden == 0 {
            return n_core_pops;
        }
        let core_index = (neuron_id as usize).min(initial_hidden);
        core_index * n_core_pops / initial_hidden
    }

    /// Iterative Tarjan strongly-connected-components scan over hidden-to-hidden edges.
    /// Returns `(largest_scc_neurons, nontrivial_scc_count)`, where a component is nontrivial
    /// if it contains at least two hidden neurons or a single hidden neuron with a self-loop.
    pub(crate) fn scc_stats(&self) -> (usize, usize) {
        let hidden = self.theta.len();
        if hidden == 0 {
            return (0, 0);
        }
        let mut adj = vec![Vec::new(); hidden];
        let mut has_self_loop = vec![false; hidden];
        for post in 0..hidden {
            for e in self.incoming.row(post) {
                let src = usize::from(self.incoming.source[e]);
                if src >= self.inputs {
                    let pre = src - self.inputs;
                    adj[pre].push(post);
                    if pre == post {
                        has_self_loop[pre] = true;
                    }
                }
            }
        }
        let mut index_counter = 1usize;
        let mut indices = vec![0usize; hidden];
        let mut lowlink = vec![0usize; hidden];
        let mut on_stack = vec![false; hidden];
        let mut tarjan_stack = Vec::with_capacity(hidden);
        let mut call_stack: Vec<(usize, std::slice::Iter<'_, usize>)> = Vec::with_capacity(hidden);
        let mut largest_scc = 0usize;
        let mut nontrivial_count = 0usize;

        for start in 0..hidden {
            if indices[start] != 0 {
                continue;
            }
            indices[start] = index_counter;
            lowlink[start] = index_counter;
            index_counter += 1;
            on_stack[start] = true;
            tarjan_stack.push(start);
            call_stack.push((start, adj[start].iter()));

            while let Some((u, edges)) = call_stack.last_mut() {
                let u = *u;
                if let Some(&v) = edges.next() {
                    if indices[v] == 0 {
                        indices[v] = index_counter;
                        lowlink[v] = index_counter;
                        index_counter += 1;
                        on_stack[v] = true;
                        tarjan_stack.push(v);
                        call_stack.push((v, adj[v].iter()));
                        // Every hidden vertex is indexed exactly once, so a counter beyond
                        // `hidden + 1` reveals a runaway traversal in debug builds.
                        debug_assert!(
                            index_counter <= hidden + 1,
                            "Tarjan indexing must visit each hidden vertex at most once"
                        );
                    } else if on_stack[v] {
                        lowlink[u] = lowlink[u].min(indices[v]);
                    }
                } else {
                    call_stack.pop();
                    if lowlink[u] == indices[u] {
                        let mut comp_size = 0usize;
                        let mut single_node = u;
                        while let Some(w) = tarjan_stack.pop() {
                            on_stack[w] = false;
                            single_node = w;
                            comp_size += 1;
                            if w == u {
                                break;
                            }
                        }
                        largest_scc = largest_scc.max(comp_size);
                        if comp_size >= 2 || (comp_size == 1 && has_self_loop[single_node]) {
                            nontrivial_count += 1;
                        }
                    }
                    if let Some((parent, _)) = call_stack.last() {
                        lowlink[*parent] = lowlink[*parent].min(lowlink[u]);
                    }
                }
            }
        }
        (largest_scc, nontrivial_count)
    }

    /// Read-only inspection of settled equilibrium hidden activations (`h* > 0`).
    pub(crate) fn active_hidden_stats(
        &self,
        initial_hidden: usize,
        n_core_pops: usize,
    ) -> (usize, f64, Vec<usize>, Vec<f64>) {
        let n_pops = n_core_pops + 1;
        let mut active_total = 0usize;
        let mut act_sum = 0.0_f64;
        let mut pop_active = vec![0usize; n_pops];
        let mut pop_sum = vec![0.0_f64; n_pops];
        for (&a, &id) in self.state[self.inputs..].iter().zip(&self.neuron_ids) {
            let pop = Self::hidden_pop_index(id, initial_hidden, n_core_pops);
            let af = f64::from(a);
            if a > 0.0 {
                active_total += 1;
                pop_active[pop] += 1;
            }
            act_sum += af;
            pop_sum[pop] += af;
        }
        (active_total, act_sum, pop_active, pop_sum)
    }

    /// Read-only inspection of instantaneous input-to-hidden absolute synaptic drive
    /// `sum_{(src in I_g) -> post} |w * x_src|` for the most recently settled input vector.
    pub(crate) fn input_group_drive(
        &self,
        input_group_of: &[usize],
        n_input_groups: usize,
    ) -> Vec<f64> {
        let mut flux = vec![0.0_f64; n_input_groups];
        let hidden = self.theta.len();
        for post in 0..hidden {
            let range = self.incoming.row(post);
            for (&src, &w) in self.incoming.source[range.clone()]
                .iter()
                .zip(&self.incoming.weight[range])
            {
                let s = usize::from(src);
                if s < self.inputs {
                    let g = input_group_of[s];
                    flux[g] += f64::from(w.abs()) * f64::from(self.state[s].abs());
                }
            }
        }
        flux
    }

    /// Compact read-only per-cycle structural and synaptic ledger entry.
    #[allow(clippy::too_many_arguments)]
    pub(crate) fn cycle_ledger_json(
        &self,
        cycle: usize,
        births: usize,
        pruned_edges: usize,
        isolated_deaths: usize,
        initial_hidden: usize,
        input_group_of: &[usize],
        n_input_groups: usize,
    ) -> String {
        let hidden = self.theta.len();
        let core_survivors = self
            .neuron_ids
            .iter()
            .filter(|&&id| (id as usize) < initial_hidden)
            .count();
        let newborn_survivors = hidden.saturating_sub(core_survivors);
        let mut in_acc = BundleAcc::default();
        let mut rec_acc = BundleAcc::default();
        let mut group_abs = vec![0.0_f64; n_input_groups];
        let mut group_cnt = vec![0usize; n_input_groups];
        for post in 0..hidden {
            let range = self.incoming.row(post);
            for (&src, &w) in self.incoming.source[range.clone()]
                .iter()
                .zip(&self.incoming.weight[range])
            {
                let s = usize::from(src);
                if s < self.inputs {
                    in_acc.record(w, false);
                    let g = input_group_of[s];
                    group_abs[g] += f64::from(w.abs());
                    group_cnt[g] += 1;
                } else {
                    rec_acc.record(w, s - self.inputs == post);
                }
            }
        }
        let mut read_acc = BundleAcc::default();
        for &w in &self.readout {
            read_acc.record(w, false);
        }
        let sparse = self.incoming.source.len();
        let all_kept = vec![true; sparse];
        let peeled_core = self
            .recurrent_core(&all_kept)
            .into_iter()
            .filter(|&b| b)
            .count();
        let (largest_scc, _) = self.scc_stats();
        let mut sorted_theta = self.theta.clone();
        sorted_theta.sort_by(f32::total_cmp);
        let theta_min = sorted_theta.first().map_or(0.0, |&v| f64::from(v));
        let theta_max = sorted_theta.last().map_or(0.0, |&v| f64::from(v));
        let theta_mean = if hidden > 0 {
            self.theta.iter().map(|&v| f64::from(v)).sum::<f64>() / hidden as f64
        } else {
            0.0
        };
        let grp_abs_json: Vec<String> = group_abs.iter().map(|v| format!("{v}")).collect();
        let grp_cnt_json: Vec<String> = group_cnt.iter().map(|v| format!("{v}")).collect();
        format!(
            r#"{{"cycle":{cycle},"hidden":{hidden},"core_survivors":{core_survivors},"newborn_survivors":{newborn_survivors},"births":{births},"pruned_edges":{pruned_edges},"isolated_deaths":{isolated_deaths},"input_to_hidden_synapses":{},"recurrent_synapses":{},"self_loops":{},"readout_synapses":{},"total_forward_synapses":{},"input_abs_weight_sum":{},"recurrent_abs_weight_sum":{},"readout_abs_weight_sum":{},"peeled_cyclic_core_neurons":{peeled_core},"largest_scc_neurons":{largest_scc},"theta_min":{theta_min},"theta_mean":{theta_mean},"theta_max":{theta_max},"input_group_synapses":[{}],"input_group_abs_weight_sum":[{}]}}"#,
            in_acc.count,
            rec_acc.count,
            rec_acc.self_loops,
            read_acc.count,
            sparse + self.readout.len(),
            in_acc.abs_sum,
            rec_acc.abs_sum,
            read_acc.abs_sum,
            grp_cnt_json.join(","),
            grp_abs_json.join(","),
        )
    }

    /// Read-only grouped architectural snapshot capturing exact node populations,
    /// bundle synapse matrices, weight norms, cyclic SCC core size, and threshold stats.
    pub(crate) fn architecture_snapshot_json(
        &self,
        spec: &GraphSnapshotSpec<'_>,
        cumulative_pruned_edges: usize,
    ) -> String {
        let hidden = self.theta.len();
        let n_in_groups = spec.input_group_labels.len();
        let n_pops = spec.n_core_pops + 1;
        let st = self.stats();
        let sparse = self.incoming.source.len();
        let all_kept = vec![true; sparse];
        let peeled_core = self
            .recurrent_core(&all_kept)
            .into_iter()
            .filter(|&b| b)
            .count();
        let (largest_scc, nontrivial_sccs) = self.scc_stats();

        let pop_of: Vec<usize> = self
            .neuron_ids
            .iter()
            .map(|&id| Self::hidden_pop_index(id, spec.initial_hidden, spec.n_core_pops))
            .collect();
        let core_survivors = self
            .neuron_ids
            .iter()
            .filter(|&&id| (id as usize) < spec.initial_hidden)
            .count();
        let newborn_survivors = hidden.saturating_sub(core_survivors);
        let cumulative_births = (self.next_neuron_id as usize).saturating_sub(spec.initial_hidden);
        let cumulative_deaths = (self.next_neuron_id as usize).saturating_sub(hidden);

        let mut in_group_channels = vec![0usize; n_in_groups];
        for &g in spec.input_group_of {
            in_group_channels[g] += 1;
        }

        let mut in_total = BundleAcc::default();
        let mut rec_total = BundleAcc::default();
        let mut intra_pop_rec = 0usize;
        let mut inter_pop_rec = 0usize;
        let mut in_group_acc = vec![BundleAcc::default(); n_in_groups];
        let mut per_input_acc = vec![BundleAcc::default(); self.inputs];
        let mut in_to_pop = vec![vec![BundleAcc::default(); n_pops]; n_in_groups];
        let mut pop_to_pop = vec![vec![BundleAcc::default(); n_pops]; n_pops];
        let mut pop_in_from_input = vec![0usize; n_pops];
        let mut pop_in_rec = vec![0usize; n_pops];
        let mut pop_out_rec = vec![0usize; n_pops];
        let mut pop_self_loops = vec![0usize; n_pops];

        for post in 0..hidden {
            let dst_pop = pop_of[post];
            let range = self.incoming.row(post);
            for (&src, &w) in self.incoming.source[range.clone()]
                .iter()
                .zip(&self.incoming.weight[range])
            {
                let s = usize::from(src);
                if s < self.inputs {
                    let g = spec.input_group_of[s];
                    in_total.record(w, false);
                    in_group_acc[g].record(w, false);
                    per_input_acc[s].record(w, false);
                    in_to_pop[g][dst_pop].record(w, false);
                    pop_in_from_input[dst_pop] += 1;
                } else {
                    let pre = s - self.inputs;
                    let src_pop = pop_of[pre];
                    let is_self = pre == post;
                    rec_total.record(w, is_self);
                    pop_to_pop[src_pop][dst_pop].record(w, is_self);
                    pop_in_rec[dst_pop] += 1;
                    pop_out_rec[src_pop] += 1;
                    if is_self {
                        pop_self_loops[dst_pop] += 1;
                    }
                    if src_pop == dst_pop {
                        intra_pop_rec += 1;
                    } else {
                        inter_pop_rec += 1;
                    }
                }
            }
        }

        let mut read_total = BundleAcc::default();
        let mut out_acc = vec![BundleAcc::default(); self.outputs];
        let mut pop_to_out = vec![vec![BundleAcc::default(); self.outputs]; n_pops];
        let mut pop_out_read = vec![0usize; n_pops];
        for (cell, row) in self.readout.chunks_exact(self.outputs).enumerate() {
            let src_pop = pop_of[cell];
            for (c, &w) in row.iter().enumerate() {
                read_total.record(w, false);
                out_acc[c].record(w, false);
                pop_to_out[src_pop][c].record(w, false);
                pop_out_read[src_pop] += 1;
            }
        }

        let mut fb_total = BundleAcc::default();
        for &b in &self.feedback {
            fb_total.record(b, false);
        }

        let mut sorted_theta = self.theta.clone();
        sorted_theta.sort_by(f32::total_cmp);
        let theta_min = sorted_theta.first().map_or(0.0, |&v| f64::from(v));
        let theta_max = sorted_theta.last().map_or(0.0, |&v| f64::from(v));
        let theta_p10 = sorted_quantile(&sorted_theta, 1, 10);
        let theta_med = sorted_quantile(&sorted_theta, 1, 2);
        let theta_p90 = sorted_quantile(&sorted_theta, 9, 10);
        let theta_mean = if hidden > 0 {
            self.theta.iter().map(|&v| f64::from(v)).sum::<f64>() / hidden as f64
        } else {
            0.0
        };
        let theta_pos = self.theta.iter().filter(|&&t| t > 0.0).count();
        let theta_neg = self.theta.iter().filter(|&&t| t < 0.0).count();
        let theta_zero = hidden.saturating_sub(theta_pos + theta_neg);

        let mut in_groups_json = Vec::with_capacity(n_in_groups);
        for g in 0..n_in_groups {
            let ch = in_group_channels[g];
            let acc = in_group_acc[g];
            let per_ch = if ch > 0 { acc.abs_sum / ch as f64 } else { 0.0 };
            in_groups_json.push(format!(
                r#"{{"id":{g},"label":"{}","channels":{ch},"out_synapses":{},"abs_weight_sum":{},"abs_weight_mean":{},"abs_weight_per_channel":{per_ch},"signed_weight_mean":{},"max_abs_weight":{}}}"#,
                spec.input_group_labels[g],
                acc.count,
                acc.abs_sum,
                acc.abs_mean(),
                acc.signed_mean(),
                acc.max_abs
            ));
        }

        let mut pops_json = Vec::with_capacity(n_pops);
        for p_idx in 0..n_pops {
            let mut count = 0usize;
            let mut min_id = u64::MAX;
            let mut max_id = 0u64;
            let mut t_min = f64::INFINITY;
            let mut t_max = f64::NEG_INFINITY;
            let mut t_sum = 0.0_f64;
            for (cell, &pop) in pop_of.iter().enumerate() {
                if pop == p_idx {
                    count += 1;
                    let nid = self.neuron_ids[cell];
                    min_id = min_id.min(nid);
                    max_id = max_id.max(nid);
                    let tv = f64::from(self.theta[cell]);
                    t_min = t_min.min(tv);
                    t_max = t_max.max(tv);
                    t_sum += tv;
                }
            }
            let (id_lo, id_hi, tm_lo, tm_mean, tm_hi) = if count > 0 {
                (
                    format!("{min_id}"),
                    format!("{max_id}"),
                    t_min,
                    t_sum / count as f64,
                    t_max,
                )
            } else {
                ("null".into(), "null".into(), 0.0, 0.0, 0.0)
            };
            pops_json.push(format!(
                r#"{{"id":{p_idx},"label":"{}","is_newborn":{},"neurons":{count},"min_neuron_id":{id_lo},"max_neuron_id":{id_hi},"in_synapses_from_input":{},"in_synapses_recurrent":{},"out_synapses_recurrent":{},"out_synapses_readout":{},"self_loops":{},"theta_min":{tm_lo},"theta_mean":{tm_mean},"theta_max":{tm_hi}}}"#,
                spec.pop_labels[p_idx],
                p_idx == spec.n_core_pops,
                pop_in_from_input[p_idx],
                pop_in_rec[p_idx],
                pop_out_rec[p_idx],
                pop_out_read[p_idx],
                pop_self_loops[p_idx],
            ));
        }

        let mut outs_json = Vec::with_capacity(self.outputs);
        for (c, acc) in out_acc.iter().copied().enumerate() {
            outs_json.push(format!(
                r#"{{"id":{c},"label":"{}","in_synapses":{},"abs_weight_sum":{},"abs_weight_mean":{},"signed_weight_mean":{},"max_abs_weight":{}}}"#,
                spec.output_labels[c],
                acc.count,
                acc.abs_sum,
                acc.abs_mean(),
                acc.signed_mean(),
                acc.max_abs
            ));
        }

        let mut b_in_json = Vec::with_capacity(n_in_groups * n_pops);
        for (g, row) in in_to_pop.iter().enumerate() {
            for (b, acc) in row.iter().copied().enumerate() {
                b_in_json.push(format!(
                    r#"{{"src_input_group":{g},"dst_hidden_pop":{b},"count":{},"abs_weight_sum":{},"abs_weight_mean":{},"signed_weight_mean":{},"max_abs_weight":{}}}"#,
                    acc.count,
                    acc.abs_sum,
                    acc.abs_mean(),
                    acc.signed_mean(),
                    acc.max_abs
                ));
            }
        }

        let mut b_rec_json = Vec::with_capacity(n_pops * n_pops);
        for (a, row) in pop_to_pop.iter().enumerate() {
            for (b, acc) in row.iter().copied().enumerate() {
                b_rec_json.push(format!(
                    r#"{{"src_hidden_pop":{a},"dst_hidden_pop":{b},"count":{},"self_loops":{},"abs_weight_sum":{},"abs_weight_mean":{},"signed_weight_mean":{},"max_abs_weight":{}}}"#,
                    acc.count,
                    acc.self_loops,
                    acc.abs_sum,
                    acc.abs_mean(),
                    acc.signed_mean(),
                    acc.max_abs
                ));
            }
        }

        let mut b_out_json = Vec::with_capacity(n_pops * self.outputs);
        for (b, row) in pop_to_out.iter().enumerate() {
            for (c, acc) in row.iter().copied().enumerate() {
                b_out_json.push(format!(
                    r#"{{"src_hidden_pop":{b},"dst_output":{c},"count":{},"abs_weight_sum":{},"abs_weight_mean":{},"signed_weight_mean":{},"max_abs_weight":{}}}"#,
                    acc.count,
                    acc.abs_sum,
                    acc.abs_mean(),
                    acc.signed_mean(),
                    acc.max_abs
                ));
            }
        }

        let per_channel_field = if let Some(names) = spec.input_channel_names {
            let items: Vec<String> = per_input_acc
                .iter()
                .copied()
                .enumerate()
                .map(|(ch, acc)| {
                    format!(
                        r#"{{"channel":{ch},"name":"{}","group":{},"out_synapses":{},"abs_weight_sum":{},"abs_weight_mean":{},"signed_weight_mean":{},"max_abs_weight":{}}}"#,
                        names[ch],
                        spec.input_group_of[ch],
                        acc.count,
                        acc.abs_sum,
                        acc.abs_mean(),
                        acc.signed_mean(),
                        acc.max_abs
                    )
                })
                .collect();
            format!(r#","per_input_channel":[{}]"#, items.join(","))
        } else {
            String::new()
        };

        let fp = self.memory_footprint();
        format!(
            r#"{{"state_sha256":"{}","inputs":{},"initial_hidden":{},"hidden":{hidden},"core_survivors":{core_survivors},"newborn_survivors":{newborn_survivors},"cumulative_births":{cumulative_births},"cumulative_isolated_deaths":{cumulative_deaths},"cumulative_pruned_synapses":{cumulative_pruned_edges},"outputs":{},"total_neurons":{},"cyclic":{},"peeled_cyclic_core_neurons":{peeled_core},"largest_scc_neurons":{largest_scc},"nontrivial_scc_count":{nontrivial_sccs},"input_reachable_neurons":{},"output_reachable_neurons":{},"memory_footprint_bytes":{},"synapses":{{"total_forward":{},"sparse_csr":{sparse},"input_to_hidden":{{"count":{},"abs_weight_sum":{},"abs_weight_mean":{},"signed_weight_mean":{},"max_abs_weight":{}}},"recurrent_hidden_to_hidden":{{"count":{},"self_loops":{},"intra_pop":{intra_pop_rec},"inter_pop":{inter_pop_rec},"abs_weight_sum":{},"abs_weight_mean":{},"signed_weight_mean":{},"max_abs_weight":{}}},"readout_hidden_to_output":{{"count":{},"abs_weight_sum":{},"abs_weight_mean":{},"signed_weight_mean":{},"max_abs_weight":{}}},"feedback_alignment_links":{{"count":{},"abs_weight_sum":{},"abs_weight_mean":{}}}}},"theta":{{"min":{theta_min},"p10":{theta_p10},"median":{theta_med},"mean":{theta_mean},"p90":{theta_p90},"max":{theta_max},"positive_count":{theta_pos},"negative_count":{theta_neg},"zero_count":{theta_zero}}},"input_groups":[{}],"hidden_populations":[{}],"output_neurons":[{}],"bundles":{{"input_to_hidden":[{}],"recurrent_hidden_to_hidden":[{}],"hidden_to_output":[{}]}}{per_channel_field}}}"#,
            self.state_sha256(),
            self.inputs,
            spec.initial_hidden,
            self.outputs,
            self.inputs + hidden + self.outputs,
            st.cyclic,
            st.input_reachable,
            st.output_reachable,
            fp.total_bytes,
            st.edges,
            in_total.count,
            in_total.abs_sum,
            in_total.abs_mean(),
            in_total.signed_mean(),
            in_total.max_abs,
            rec_total.count,
            rec_total.self_loops,
            rec_total.abs_sum,
            rec_total.abs_mean(),
            rec_total.signed_mean(),
            rec_total.max_abs,
            read_total.count,
            read_total.abs_sum,
            read_total.abs_mean(),
            read_total.signed_mean(),
            read_total.max_abs,
            fb_total.count,
            fb_total.abs_sum,
            fb_total.abs_mean(),
            in_groups_json.join(","),
            pops_json.join(","),
            outs_json.join(","),
            b_in_json.join(","),
            b_rec_json.join(","),
            b_out_json.join(","),
        )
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
    fn invalid_budgets_u16_overflow_signals_and_divergence_fail_closed() -> Result<(), String> {
        let p = policy()?;
        for (i, h, e, o) in [
            (0, 2, 8, 2),
            (1, 0, 8, 2),
            (1, 2, 8, 0),
            (1, 2, 5, 2),
            (usize::from(u16::MAX), 1, 8, 2),
        ] {
            assert!(Graph::new(&p, i, h, e, o, 1, 0).is_err());
        }
        let mut g = Graph::new(&p, 1, 1, 2, 1, 1, 0)?;
        assert!(g.settle(&p, &[], false).is_err());
        assert!(g.settle(&p, &[f32::NAN], true).is_err());
        assert!(g.settle(&p, &[f32::INFINITY], false).is_err());
        g.incoming.weight[0] = f32::INFINITY;
        assert!(g.settle(&p, &[0.0], false).is_err());
        g.incoming.weight[0] = 0.0;
        g.readout[0] = f32::INFINITY;
        assert!(g.settle(&p, &[0.0], false).is_err());
        assert_eq!(g.samples, 0);
        // u16 CSR push guard
        let mut inc = Incoming::with_capacity(1);
        assert!(inc.push(usize::from(u16::MAX) + 1, 1.0).is_err());
        Ok(())
    }

    #[test]
    fn u16_csr_footprint_uses_six_bytes_per_sparse_synapse() -> Result<(), String> {
        let p = policy()?;
        let g = Graph::new(&p, 16, 100, 10_800, 8, 1, 0)?;
        let fp = g.memory_footprint();
        assert_eq!(fp.sparse_synapses, 10_000);
        assert_eq!(fp.csr_source_bytes, 20_000);
        assert_eq!(fp.csr_weight_bytes, 40_000);
        assert!((fp.bytes_per_sparse_synapse_hot - 6.0).abs() < 1e-12);
        // One `usize` row pointer per hidden row plus the terminating sentinel.
        let row_ptr_bytes = g.incoming.start.len() * std::mem::size_of::<usize>();
        assert_eq!(g.incoming.start.len(), 100 + 1);
        assert_eq!(fp.csr_row_ptr_bytes, row_ptr_bytes);
        assert_eq!(row_ptr_bytes, 808);
        assert_eq!(
            fp.forward_csr_bytes,
            row_ptr_bytes + fp.csr_source_bytes + fp.csr_weight_bytes
        );
        assert_eq!(fp.forward_csr_bytes, 60_808);
        // Readout, feedback, node buffers, and the three-vector adjoint workspace are pinned exactly.
        assert_eq!(
            (fp.readout_bytes, fp.feedback_bytes),
            (100 * 8 * 4, 100 * 8 * 4)
        );
        assert_eq!(
            fp.adjoint_workspace_bytes,
            3 * 100 * std::mem::size_of::<f64>()
        );
        let node_buffers = g.theta.len() * 4
            + g.age_cycles.len() * 8
            + g.neuron_ids.len() * 8
            + (g.state.len() + g.next.len() + g.activity_sum.len()) * 4
            + (g.prev_hidden.len() + g.prev2_hidden.len()) * 4
            + g.last_active_mask.len();
        assert_eq!(fp.node_buffers_bytes, node_buffers);
        assert_eq!(
            fp.total_bytes,
            fp.forward_csr_bytes + fp.readout_bytes + fp.feedback_bytes + fp.node_buffers_bytes
        );
        assert!(
            fp.to_json(p.l2_cache_budget_bytes)
                .contains("\"bytes_per_sparse_synapse_hot\":6")
        );
        Ok(())
    }

    #[test]
    fn zero_activity_and_extreme_inputs_behave_cleanly_across_modes() -> Result<(), String> {
        for mode in [
            PropagationMode::SaturatingDivisive,
            PropagationMode::ConstantSum,
            PropagationMode::RowL1Contraction,
        ] {
            let mut p = policy()?;
            p.propagation_mode = mode;
            p.initial_bias = 0.0;
            p.max_propagation_ticks = 32;
            let mut g = Graph::new(&p, 4, 16, 256, 3, 1, 0)?;
            // Zero activity input with zero bias stays exactly zero without NaN or div-by-zero.
            let zero = g.settle(&p, &[0.0; 4], false)?;
            assert!(zero.settled);
            assert_eq!(zero.output, vec![0.0; 3]);
            assert!(g.state[4..].iter().all(|&x| x == 0.0));
            // Extreme inputs remain finite and bounded under divisive/saturating modes.
            let extreme = g.settle(&p, &[1.0e6, -1.0e6, 5.0e5, -5.0e5], false)?;
            assert!(extreme.output.iter().all(|v| v.is_finite()));
            let total_act: f32 = g.state[4..].iter().sum();
            assert!(total_act.is_finite() && total_act >= 0.0);
            if mode == PropagationMode::SaturatingDivisive {
                assert!(total_act <= p.target_total_activation + 1e-3);
            }
        }
        Ok(())
    }

    #[test]
    fn three_neuron_cyclic_oscillator_detects_period2_limit_cycle() -> Result<(), String> {
        let mut p = policy()?;
        p.propagation_mode = PropagationMode::Unnormalized;
        p.initial_bias = 1.0;
        p.leak_alpha = 1.0;
        p.stability_epsilon = 1e-4;
        p.min_propagation_ticks = 2;
        p.max_propagation_ticks = 20;
        let mut g = Graph::new(&p, 1, 3, 6, 1, 1, 0)?;
        // Inhibitory 3-neuron ring: 0 <- 2, 1 <- 0, 2 <- 1 with w = -2.0, bias = 1.0, alpha = 1.0.
        // State alternates [0,0,0] -> [1,1,1] -> [0,0,0] -> [1,1,1] with exact period 2.
        g.incoming = Incoming {
            start: vec![0, 1, 2, 3],
            source: vec![3, 1, 2],
            weight: vec![-2.0, -2.0, -2.0],
        };
        g.theta = vec![0.0; 3];
        g.readout = vec![1.0, 0.0, 0.0];
        let res = g.settle(&p, &[0.0], false)?;
        assert!(!res.settled);
        assert!(res.oscillating);
        assert_eq!(res.ticks, 3);
        assert!(res.hidden_residual > p.stability_epsilon);
        assert!(res.period2_residual <= p.stability_epsilon);
        Ok(())
    }

    #[test]
    fn row_l1_contraction_enforces_spectral_bound_and_guarantees_settling() -> Result<(), String> {
        let mut p = policy()?;
        p.propagation_mode = PropagationMode::RowL1Contraction;
        p.contraction_rho = 0.75;
        p.initial_weight_scale = 0.5;
        p.neurogenesis_fraction = 0.1;
        p.max_propagation_ticks = 48;
        p.stability_epsilon = 1e-5;
        let mut g = Graph::new(&p, 4, 24, 480, 4, 1, 0)?;
        let check_rows = |graph: &Graph| {
            for cell in 0..graph.theta.len() {
                let range = graph.incoming.row(cell);
                let l1: f32 = graph.incoming.source[range.clone()]
                    .iter()
                    .zip(&graph.incoming.weight[range])
                    .filter(|(src, _)| usize::from(**src) >= graph.inputs)
                    .map(|(_, w)| w.abs())
                    .sum();
                assert!(l1 <= 0.75 + 1e-5, "row {cell} l1={l1}");
            }
        };
        check_rows(&g);
        let s = g.settle(&p, &[1.0, -0.5, 0.25, 0.75], true)?;
        assert!(s.settled, "row-L1 contraction must settle: {s:?}");
        assert!(!s.oscillating);
        g.learn(&p, &[2.0, -2.0, 1.5, -1.0], 0.5);
        check_rows(&g);
        let births = g.grow(&p)?;
        assert!(births > 0);
        check_rows(&g);
        Ok(())
    }

    #[test]
    fn grace_period_protects_newborn_neurons_and_io_channels_remain_protected() -> Result<(), String>
    {
        let mut p = policy()?;
        p.grace_cycles = 2;
        p.neurogenesis_fraction = 0.1;
        p.growth_edges_per_direction = 2;
        p.synapse_prune_fraction = 0.5;
        let mut g = Graph::new(&p, 3, 10, 80, 2, 1, 0)?;
        let births = g.grow(&p)?;
        assert_eq!(births, 1);
        let newborn_id = *g.neuron_ids.last().unwrap();
        // Even with zero activity on newborn edges and heavy pruning, grace_cycles=2 protects it.
        g.activity_sum.fill(1.0);
        g.activity_sum[3 + 10] = 0.0;
        g.samples = 1;
        let pr1 = g.prune(&p);
        assert_eq!(pr1.protected_grace_neurons, 1);
        assert!(g.neuron_ids.contains(&newborn_id));
        assert_eq!(g.inputs, 3);
        assert_eq!(g.outputs, 2);
        // Second prune cycle: newborn age is now 1 < 2, still protected.
        let pr2 = g.prune(&p);
        assert_eq!(pr2.protected_grace_neurons, 1);
        assert!(g.neuron_ids.contains(&newborn_id));
        // Third prune cycle: newborn age is now 2 == grace_cycles, no longer in grace.
        let pr3 = g.prune(&p);
        assert_eq!(pr3.protected_grace_neurons, 0);
        Ok(())
    }

    #[test]
    fn almeida_pineda_matches_central_finite_differences_across_all_modes() -> Result<(), String> {
        for mode in [
            PropagationMode::SaturatingDivisive,
            PropagationMode::ConstantSum,
            PropagationMode::RowL1Contraction,
        ] {
            let mut p = policy()?;
            p.propagation_mode = mode;
            p.contraction_rho = 0.6;
            p.initial_weight_scale = 0.08;
            p.initial_bias = 0.25;
            p.target_total_activation = 4.0;
            p.leak_alpha = 0.7;
            p.stability_epsilon = 1e-7;
            p.min_propagation_ticks = 2;
            p.max_propagation_ticks = 200;
            p.almeida_pineda_max_ticks = 300;
            let mut g = Graph::new(&p, 3, 6, 42, 2, 1, 0)?;
            let input = [0.6_f32, -0.4, 0.9];
            let target = [0.5_f32, -0.3];
            let base = g.settle(&p, &input, false)?;
            assert!(base.settled, "mode={mode:?} did not settle: {base:?}");
            let error = [target[0] - base.output[0], target[1] - base.output[1]];
            let (ap_grad, converged, _, _) = g.almeida_pineda_gradients(&p, &error)?;
            assert!(
                converged,
                "Almeida-Pineda adjoint did not converge for {mode:?}"
            );

            // Check central finite differences on every sparse weight (with f32 perturbation).
            let eps = 2.0e-3_f32;
            let mut checked = 0usize;
            for e_idx in 0..g.incoming.weight.len() {
                let orig = g.incoming.weight[e_idx];
                g.incoming.weight[e_idx] = orig + eps;
                let plus = g.settle(&p, &input, false)?;
                g.incoming.weight[e_idx] = orig - eps;
                let minus = g.settle(&p, &input, false)?;
                g.incoming.weight[e_idx] = orig;
                if !(plus.settled && minus.settled) {
                    continue;
                }
                let loss = |y: &[f32]| -> f64 {
                    0.5 * ((f64::from(target[0] - y[0])).powi(2)
                        + (f64::from(target[1] - y[1])).powi(2))
                };
                // Ascent direction `-dL/dw = (L(w-eps) - L(w+eps)) / (2*eps)`.
                let fd = (loss(&minus.output) - loss(&plus.output)) / (2.0 * f64::from(eps));
                let ap = ap_grad[e_idx];
                let scale = fd.abs().max(ap.abs()).max(1e-3);
                assert!(
                    (fd - ap).abs() / scale < 1.0e-2,
                    "mode={mode:?} edge={e_idx}: fd={fd:.6}, ap={ap:.6}"
                );
                checked += 1;
            }
            assert!(checked >= 10, "mode={mode:?} checked={checked}");
            // Alignment summary is finite and in [-1, 1].
            let align = g.almeida_pineda_alignment(&p, &error)?;
            assert!(align.converged);
            assert!((-1.0..=1.0).contains(&align.cosine_alignment));
        }
        Ok(())
    }

    #[test]
    fn cascade_peels_dangling_chain_preserves_ids_and_reports_reachability() -> Result<(), String> {
        let mut p = policy()?;
        p.grace_cycles = 0;
        p.synapse_prune_fraction = 0.0;
        p.min_synapse_utility = 0.5;
        let mut g = Graph::new(&p, 1, 5, 11, 1, 1, 0)?;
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
        let before = g.stats();
        assert_eq!((before.hidden, before.edges, before.cyclic), (5, 11, true));
        assert_eq!(before.input_reachable, 2);
        assert_eq!(before.output_reachable, 2);
        let pr = g.prune(&p);
        assert_eq!((pr.pruned_edges, pr.isolated_deaths), (6, 3));
        let after = g.stats();
        assert_eq!((after.hidden, after.edges, after.cyclic), (2, 5, true));
        assert_eq!((after.min_neuron_id, after.max_neuron_id), (3, 4));
        assert_eq!(g.theta, [4.0, 5.0]);
        assert_eq!(g.readout, [2.0, 3.0]);
        assert_eq!(g.feedback, [-2.0, -3.0]);
        assert_eq!(g.activity_sum.len(), g.inputs + g.theta.len());
        Ok(())
    }

    #[test]
    fn stream_separation_and_replay_cover_growth_and_state_digest() -> Result<(), String> {
        let mut p = policy()?;
        p.neurogenesis_fraction = 0.05;
        let mut g = Graph::new(&p, 10, 25, 400, 4, 1, 0)?;
        let mut same = Graph::new(&p, 10, 25, 400, 4, 1, 0)?;
        let other = Graph::new(&p, 10, 25, 400, 4, 2, 0)?;
        assert_eq!(g.state_sha256(), same.state_sha256());
        assert_ne!(g.state_sha256(), other.state_sha256());
        assert_eq!(g.grow(&p)?, 1);
        assert_eq!(same.grow(&p)?, 1);
        assert_eq!(g.state_sha256(), same.state_sha256());
        assert_eq!(
            g.settle(&p, &[1.0; 10], true)?,
            same.settle(&p, &[1.0; 10], true)?
        );
        p.neurogenesis_fraction = 0.0;
        assert_eq!(g.grow(&p)?, 0);
        Ok(())
    }

    proptest! {
        #[test]
        fn topology_and_normalization_invariants(
            seed in any::<[u8;32]>(),
            n in 10usize..60,
            fan in 1usize..12,
            k in 1usize..6,
            out in 1usize..8,
            signal in -1.0_f32..1.0,
            fraction in 0.0_f32..0.7,
            mode_idx in 0usize..3,
        ) {
            let mut p = policy().map_err(TestCaseError::fail)?;
            p.seed = seed;
            p.propagation_mode = [
                PropagationMode::SaturatingDivisive,
                PropagationMode::ConstantSum,
                PropagationMode::RowL1Contraction,
            ][mode_idx];
            p.grace_cycles = 0;
            p.target_total_activation = n as f32 * 0.05;
            p.initial_bias = 0.05;
            p.neurogenesis_fraction = 0.1;
            p.growth_edges_per_direction = k;
            p.synapse_prune_fraction = fraction;
            let edges = n * (fan + out);
            let mut g = Graph::new(&p, 3, n, edges, out, 1, 0).map_err(TestCaseError::fail)?;
            let st0 = g.stats();
            prop_assert_eq!((st0.hidden, st0.edges, st0.cyclic), (n, edges, true));
            let births = g.grow(&p).map_err(TestCaseError::fail)?;
            let grown = edges + births * (out + 2 * k);
            let st1 = g.stats();
            prop_assert_eq!((st1.hidden, st1.edges, st1.cyclic), (n + births, grown, true));
            let res = g.settle(&p, &[signal, 0.0, -signal], true).map_err(TestCaseError::fail)?;
            prop_assert!(res.ticks >= p.min_propagation_ticks && res.ticks <= p.max_propagation_ticks);
            prop_assert_eq!(res.output.len(), out);
            prop_assert!(g.state[3..].iter().all(|a| *a >= 0.0 && a.is_finite()));
            if p.propagation_mode == PropagationMode::SaturatingDivisive {
                let total: f32 = g.state[3..].iter().sum();
                prop_assert!(total <= p.target_total_activation + 1e-4);
            }
            g.learn(&p, &res.output, p.nn1_learning_rate);
            let pr = g.prune(&p);
            let st2 = g.stats();
            prop_assert_eq!(st2.hidden + pr.isolated_deaths, n + births);
            prop_assert_eq!(st2.edges + pr.pruned_edges, grown);
            prop_assert_eq!(st2.cyclic, st2.hidden > 0);
            prop_assert!(g.incoming.source.iter().all(|&src| usize::from(src) < st2.hidden + 3));
        }
    }

    #[test]
    fn architecture_snapshot_and_scc_conserve_synapses_without_mutating_state() -> Result<(), String>
    {
        use crate::wire_json::parse_wire_json;
        let mut p = policy()?;
        p.neurogenesis_fraction = 0.25;
        p.growth_edges_per_direction = 3;
        let mut g = Graph::new(&p, 4, 8, 56, 2, 1, 0)?;
        // Initial Hamiltonian ring spans all 8 hidden cells -> largest SCC is 8.
        assert_eq!(g.scc_stats(), (8, 1));
        let sha_before = g.state_sha256();

        let in_grp = [0usize, 0, 1, 1];
        let in_lbls = ["G0", "G1"];
        let pop_lbls = ["H1", "H2", "H_new"];
        let out_lbls = ["Y0", "Y1"];
        let ch_names = ["c0", "c1", "c2", "c3"];
        let spec = GraphSnapshotSpec {
            initial_hidden: 8,
            n_core_pops: 2,
            pop_labels: &pop_lbls,
            input_group_of: &in_grp,
            input_group_labels: &in_lbls,
            input_channel_names: Some(&ch_names),
            output_labels: &out_lbls,
        };

        let snap0 = parse_wire_json(&g.architecture_snapshot_json(&spec, 0), 24)
            .map_err(|e| e.to_string())?;
        assert_eq!(g.state_sha256(), sha_before);
        let s0 = snap0.as_object().map_err(|e| e.to_string())?;
        assert_eq!(s0["hidden"].as_u64_exact().unwrap(), 8);
        assert_eq!(s0["newborn_survivors"].as_u64_exact().unwrap(), 0);

        let births = g.grow(&p)?;
        assert_eq!(births, 2);
        let _ = g.settle(&p, &[0.5, -0.2, 0.8, 0.1], true)?;
        let (act, tot, pop_act, _) = g.active_hidden_stats(8, 2);
        assert!(act <= 10 && tot >= 0.0);
        assert_eq!(pop_act.iter().sum::<usize>(), act);
        let drv = g.input_group_drive(&in_grp, 2);
        assert_eq!(drv.len(), 2);
        let pr = g.prune(&p);

        let snap1 = parse_wire_json(&g.architecture_snapshot_json(&spec, pr.pruned_edges), 24)
            .map_err(|e| e.to_string())?;
        let s1 = snap1.as_object().map_err(|e| e.to_string())?;
        let syn = s1["synapses"].as_object().unwrap();
        let in_cnt = syn["input_to_hidden"].as_object().unwrap()["count"]
            .as_u64_exact()
            .unwrap();
        let rec_cnt = syn["recurrent_hidden_to_hidden"].as_object().unwrap()["count"]
            .as_u64_exact()
            .unwrap();
        let read_cnt = syn["readout_hidden_to_output"].as_object().unwrap()["count"]
            .as_u64_exact()
            .unwrap();
        assert_eq!(in_cnt + rec_cnt, syn["sparse_csr"].as_u64_exact().unwrap());
        assert_eq!(
            in_cnt + rec_cnt + read_cnt,
            syn["total_forward"].as_u64_exact().unwrap()
        );

        let bundles = s1["bundles"].as_object().unwrap();
        let sum_b = |key: &str| -> u64 {
            bundles[key]
                .as_array()
                .unwrap()
                .iter()
                .map(|v| v.as_object().unwrap()["count"].as_u64_exact().unwrap())
                .sum()
        };
        assert_eq!(sum_b("input_to_hidden"), in_cnt);
        assert_eq!(sum_b("recurrent_hidden_to_hidden"), rec_cnt);
        assert_eq!(sum_b("hidden_to_output"), read_cnt);

        // Verify DAG vs single self-loop SCC classification.
        g.incoming = Incoming {
            start: vec![0, 0, 1, 2],
            source: vec![4, 5],
            weight: vec![0.5, 0.5],
        };
        g.theta.truncate(3);
        assert_eq!(g.scc_stats(), (1, 0));
        g.incoming = Incoming {
            start: vec![0, 1, 2],
            source: vec![4, 4],
            weight: vec![0.5, 0.5],
        };
        g.theta.truncate(2);
        assert_eq!(g.scc_stats(), (1, 1));
        Ok(())
    }

    #[test]
    fn opt_in_protected_input_retains_constant_zero_channel_while_default_prunes_it()
    -> Result<(), String> {
        let mut p = policy()?;
        p.grace_cycles = 0;
        p.synapse_prune_fraction = 0.25;
        p.min_synapse_utility = 0.0;

        // 2 inputs (input 0 active, input 1 constant-zero like an unheld asset),
        // 4 hidden cells in a directed 4-cycle (indices 2..6).
        let mut base = Graph::new(&p, 2, 4, 14, 1, 1, 0)?;
        base.incoming = Incoming {
            // h0 (node 2) <- h3(5), inp0(0), inp1(1)
            // h1 (node 3) <- h0(2), inp1(1)
            // h2 (node 4) <- h1(3), inp0(0)
            // h3 (node 5) <- h2(4), inp0(0), inp1(1)
            start: vec![0, 3, 5, 7, 10],
            source: vec![5, 0, 1, 2, 1, 3, 0, 4, 0, 1],
            weight: vec![1.0, 0.8, 0.2, 1.0, 0.15, 1.0, 0.9, 1.0, 0.7, 0.1],
        };
        base.activity_sum = vec![1.0, 0.0, 1.0, 1.0, 1.0, 1.0];
        base.samples = 1;

        let count_input_outgoing = |g: &Graph, inp: usize| -> usize {
            g.incoming
                .source
                .iter()
                .filter(|&&src| usize::from(src) == inp)
                .count()
        };
        assert_eq!(count_input_outgoing(&base, 1), 3);

        // Negative case: default unconstrained prune drops all 3 zero-activity synapses from input 1.
        let mut default_graph = base.clone();
        let default_stats = default_graph.prune(&p);
        assert_eq!(default_stats.isolated_deaths, 0);
        assert_eq!(count_input_outgoing(&default_graph, 1), 0);

        // Positive case: protecting input 1 keeps at least one outgoing synapse from input 1
        // while still pruning unprotected low-utility edges.
        let mut protected_graph = base.clone();
        let protected_stats = protected_graph.prune_with_constraints(
            &p,
            PruneConstraints {
                protected_inputs: &[1],
                enforce_input_reachability: false,
            },
        );
        assert_eq!(protected_stats.isolated_deaths, 0);
        assert!(
            count_input_outgoing(&protected_graph, 1) >= 1,
            "protected constant-zero input must retain at least one outgoing synapse"
        );
        assert_eq!(
            protected_stats.pruned_edges, 3,
            "quota of 3 edges should still prune from remaining unprotected candidates"
        );
        Ok(())
    }

    #[test]
    fn opt_in_reachability_enforcement_guards_two_neuron_cycle_while_default_disconnects_it()
    -> Result<(), String> {
        let mut p = policy()?;
        p.grace_cycles = 0;
        p.synapse_prune_fraction = 0.0;
        p.min_synapse_utility = 0.5;

        // Two-neuron counterexample: 1 input (0), 2 hidden neurons in a 2-cycle (1 <-> 2),
        // with a single low-utility input edge (0 -> h0).
        let mut base = Graph::new(&p, 1, 2, 5, 1, 1, 0)?;
        base.incoming = Incoming {
            start: vec![0, 2, 3],
            source: vec![0, 2, 1],
            weight: vec![0.1, 1.0, 1.0],
        };
        base.activity_sum = vec![1.0, 1.0, 1.0];
        base.samples = 1;

        let st_before = base.stats();
        assert_eq!(
            (
                st_before.hidden,
                st_before.cyclic,
                st_before.input_reachable
            ),
            (2, true, 2)
        );

        // Negative case: default reporting-only prune() drops `0 -> h0`, leaving both
        // surviving hidden units unreachable from any input.
        let mut default_graph = base.clone();
        let default_pr = default_graph.prune(&p);
        let default_st = default_graph.stats();
        assert_eq!(
            (default_pr.pruned_edges, default_pr.isolated_deaths),
            (1, 0)
        );
        assert_eq!((default_st.hidden, default_st.cyclic), (2, true));
        assert_eq!(
            default_st.input_reachable, 0,
            "default reporting-only prune() can leave hidden units without input paths"
        );

        // Positive case: opt-in input-reachability enforcement refuses to drop `0 -> h0`,
        // keeping every surviving hidden unit reachable from at least one input.
        let mut enforced_graph = base.clone();
        let enforced_pr = enforced_graph.prune_with_constraints(
            &p,
            PruneConstraints {
                protected_inputs: &[],
                enforce_input_reachability: true,
            },
        );
        let enforced_st = enforced_graph.stats();
        assert_eq!(
            (enforced_pr.pruned_edges, enforced_pr.isolated_deaths),
            (0, 0)
        );
        assert_eq!(
            (
                enforced_st.hidden,
                enforced_st.cyclic,
                enforced_st.input_reachable
            ),
            (2, true, 2)
        );

        // Unconstrained helper parity with default prune().
        let mut parity_graph = base;
        let parity_pr = parity_graph.prune_with_constraints(&p, PruneConstraints::unconstrained());
        assert_eq!(parity_pr, default_pr);
        assert_eq!(parity_graph.state_sha256(), default_graph.state_sha256());
        Ok(())
    }

    #[test]
    fn protected_input_and_reachability_preserve_relay_and_peel_disconnected_island()
    -> Result<(), String> {
        let mut p = policy()?;
        p.grace_cycles = 0;
        p.synapse_prune_fraction = 0.0;
        p.min_synapse_utility = 0.0;

        // Exact 1-input, 5-hidden-unit graph:
        //   h0(1) <- input0(0), h3(4)
        //   h1(2) <- h0(1), h2(3)
        //   h2(3) <- h1(2)
        //   h3(4) <- h4(5)
        //   h4(5) <- h3(4)
        // Hidden units h3 <-> h4 receive no signal from input 0; h0 relays input 0 into h1 <-> h2.
        let mut base = Graph::new(&p, 1, 5, 12, 1, 1, 0)?;
        base.incoming = Incoming {
            start: vec![0, 2, 4, 5, 6, 7],
            source: vec![0, 4, 1, 3, 2, 5, 4],
            weight: vec![1.0; 7],
        };
        base.readout = vec![0.4, 0.5, -0.3, 0.2, -0.1];
        base.activity_sum = vec![0.0, 1.0, 1.0, 1.0, 1.0, 1.0];
        base.samples = 1;

        let count_input_outgoing = |g: &Graph, inp: usize| -> usize {
            g.incoming
                .source
                .iter()
                .filter(|&&src| usize::from(src) == inp)
                .count()
        };

        let st_before = base.stats();
        assert_eq!(
            (
                st_before.hidden,
                st_before.edges,
                st_before.input_reachable,
                st_before.output_reachable
            ),
            (5, 12, 3, 5)
        );
        assert_eq!(count_input_outgoing(&base, 0), 1);

        // Default unconstrained prune leaves all 5 hidden units (including the 2 unreachable ones).
        let mut default_g = base.clone();
        let default_pr = default_g.prune(&p);
        assert_eq!(
            (default_pr.pruned_edges, default_pr.isolated_deaths),
            (0, 0)
        );
        assert_eq!(default_g.stats().input_reachable, 3);

        // With protected_inputs=[0] and enforce_input_reachability=true, the 2 unreachable units
        // (h3, h4) are peeled while input 0 retains its locked output-reaching synapse 0 -> h0,
        // and the active h1 <-> h2 cycle survives utility-threshold pruning (0.0, 0.5).
        for (frac, min_util) in [(0.0, 0.0), (0.0, 0.5)] {
            p.synapse_prune_fraction = frac;
            p.min_synapse_utility = min_util;
            let mut constrained_g = base.clone();
            let pr = constrained_g.prune_with_constraints(
                &p,
                PruneConstraints {
                    protected_inputs: &[0],
                    enforce_input_reachability: true,
                },
            );
            let st = constrained_g.stats();
            assert!(
                count_input_outgoing(&constrained_g, 0) >= 1,
                "protected input 0 lost all synapses under frac={frac}, min_util={min_util}"
            );
            assert_eq!(
                st.hidden, 3,
                "expected 3 reachable hidden units after peeling 2 disconnected units"
            );
            assert_eq!(
                st.input_reachable, st.hidden,
                "all surviving hidden units must be reachable from inputs"
            );
            assert_eq!(
                st.output_reachable, st.hidden,
                "all surviving hidden units must reach outputs"
            );
            assert!(st.cyclic);
            assert_eq!((pr.isolated_deaths, pr.pruned_edges), (2, 5));
        }

        // Under a 50% synapse quota (quota = 4), locking 0 -> h0 does not block quota pruning
        // of the non-protected h1 <-> h2 synapses, leaving h0 reachable and output-connected.
        p.synapse_prune_fraction = 0.5;
        p.min_synapse_utility = 0.5;
        let mut quota_g = base.clone();
        let quota_pr = quota_g.prune_with_constraints(
            &p,
            PruneConstraints {
                protected_inputs: &[0],
                enforce_input_reachability: true,
            },
        );
        let quota_st = quota_g.stats();
        assert_eq!(count_input_outgoing(&quota_g, 0), 1);
        assert_eq!(quota_st.hidden, 1);
        assert_eq!(quota_st.input_reachable, 1);
        assert_eq!(quota_st.output_reachable, 1);
        assert_eq!((quota_pr.isolated_deaths, quota_pr.pruned_edges), (4, 10));
        Ok(())
    }

    #[test]
    fn constrained_pruning_locks_best_output_path_and_shields_reachable_grace_unit()
    -> Result<(), String> {
        let mut p = policy()?;
        p.grace_cycles = 1;
        p.synapse_prune_fraction = 0.5;
        p.min_synapse_utility = 0.5;

        // 2 inputs (0 protected, 1 unprotected), 5 hidden units (nodes 2..7):
        //   h0(2): non-cyclic weaker path from input 0 (w=0.2, direct readout 1.0)
        //   h1(3): non-cyclic stronger 2-hop path from input 0 (0 -> h1 w=0.9, readout 0.0)
        //   h2(4): second hop of stronger path (h1 -> h2 w=0.8, readout 1.0)
        //   h3(5) <-> h4(6): recurrent 2-cycle driven by input 1 (h4 is age 0 in grace with zero activity)
        let mut g = Graph::new(&p, 2, 5, 13, 1, 1, 0)?;
        g.incoming = Incoming {
            start: vec![0, 1, 2, 3, 5, 6],
            source: vec![0, 0, 3, 1, 6, 5],
            weight: vec![0.2, 0.9, 0.8, 1.0, 1.0, 1.0],
        };
        g.readout = vec![1.0, 0.0, 1.0, 1.0, 1.0];
        g.age_cycles = vec![2, 2, 2, 2, 0];
        g.activity_sum = vec![0.0, 1.0, 0.0, 0.0, 0.0, 1.0, 0.0];
        g.samples = 1;

        let pr = g.prune_with_constraints(
            &p,
            PruneConstraints {
                protected_inputs: &[0],
                enforce_input_reachability: true,
            },
        );
        assert_eq!(pr.protected_grace_neurons, 1);
        let st = g.stats();
        assert_eq!(st.input_reachable, st.hidden);
        assert_eq!(st.output_reachable, st.hidden);
        // Wider bottleneck path 0 -> h1 -> h2 (bottleneck 0.8 > 0.2) is locked for input 0 before
        // ranking, and grace unit h4 (original neuron_id 4) survives despite zero activity.
        let kept_in0_weights: Vec<f32> = g
            .incoming
            .source
            .iter()
            .zip(&g.incoming.weight)
            .filter(|(src, _)| usize::from(**src) == 0)
            .map(|(_, w)| *w)
            .collect();
        assert_eq!(kept_in0_weights, vec![0.9]);
        assert!(g.neuron_ids.contains(&4), "grace neuron must survive");
        // Both synapses between h3 and the grace unit h4 survive, also the one without activity.
        assert_eq!(g.neuron_ids, [1, 2, 3, 4]);
        assert!(g.incoming.source[g.incoming.row(2)].contains(&5));
        assert!(g.incoming.source[g.incoming.row(3)].contains(&4));
        Ok(())
    }

    #[test]
    fn protected_input_keeps_both_edges_of_the_widest_path_despite_low_activity()
    -> Result<(), String> {
        let mut p = policy()?;
        p.grace_cycles = 0;
        p.synapse_prune_fraction = 1.0;
        p.min_synapse_utility = 0.0;

        // The silent relay h0 makes the tail of input -> h0 -> h1 cheap to prune.
        // The weaker direct path to h2 would still satisfy reachability alone.
        let mut graph = Graph::new(&p, 1, 3, 11, 1, 1, 0)?;
        graph.incoming = Incoming {
            start: vec![0, 1, 2, 4],
            source: vec![0, 1, 0, 3],
            weight: vec![0.8, 0.8, 0.3, 0.1],
        };
        graph.readout = vec![0.0, 1.0, 1.0];
        graph.activity_sum = vec![1.0, 0.0, 1.0, 1.0];
        graph.samples = 1;
        graph.prune_with_constraints(
            &p,
            PruneConstraints {
                protected_inputs: &[0],
                enforce_input_reachability: false,
            },
        );
        assert_eq!(
            graph.incoming.weight,
            [0.8, 0.8],
            "pruning must keep both edges of the protected input's widest path to a readout"
        );
        assert_eq!(
            graph.neuron_ids,
            [0, 1],
            "only the protected relay and its readout unit should survive"
        );
        Ok(())
    }

    #[test]
    fn protected_input_locks_path_before_ranking_without_blocking_other_pruning()
    -> Result<(), String> {
        let mut p = policy()?;
        p.grace_cycles = 0;
        p.synapse_prune_fraction = 1.0;
        p.min_synapse_utility = 0.0;

        // 1 input (0) and 4 hidden units (nodes 1..=4):
        //   h0(1) <- input0(0)
        //   h1(2) <- h2(3), h3(4)
        //   h2(3) <- h1(2), h3(4)
        //   h3(4) <- h1(2), h2(3)
        // All 4 hidden units have nonzero readouts; total sparse synapses = 7.
        let mut base = Graph::new(&p, 1, 4, 11, 1, 1, 0)?;
        base.incoming = Incoming {
            start: vec![0, 1, 3, 5, 7],
            source: vec![0, 3, 4, 2, 4, 2, 3],
            weight: vec![0.5, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4],
        };
        base.readout = vec![1.0, 1.0, 1.0, 1.0];
        base.activity_sum = vec![1.0, 1.0, 1.0, 1.0, 1.0];
        base.samples = 1;
        assert_eq!(base.incoming.source.len(), 7);

        // Without protection, all 7 sparse synapses (and all 4 isolated units) are deleted,
        // and prune_with_constraints(unconstrained) matches published default prune() identically.
        let mut unprot_default = base.clone();
        let default_stats = unprot_default.prune(&p);
        let mut unprot_constrained = base.clone();
        let unconstrained_stats =
            unprot_constrained.prune_with_constraints(&p, PruneConstraints::unconstrained());
        assert_eq!(default_stats, unconstrained_stats);
        assert_eq!(
            unprot_default.state_sha256(),
            unprot_constrained.state_sha256()
        );
        assert_eq!(unprot_default.incoming.source.len(), 0);
        assert_eq!(
            (default_stats.isolated_deaths, default_stats.pruned_edges),
            (4, 11)
        );

        // With input 0 protected, all 6 synapses among units 1..3 are deleted while the
        // single synapse from input 0 to unit 0 remains.
        for enforce_reach in [false, true] {
            let mut prot = base.clone();
            let stats = prot.prune_with_constraints(
                &p,
                PruneConstraints {
                    protected_inputs: &[0],
                    enforce_input_reachability: enforce_reach,
                },
            );
            assert_eq!(
                prot.incoming.source,
                vec![0],
                "expected only input 0 synapse to remain (enforce_reach={enforce_reach}), got {:?}",
                prot.incoming.source
            );
            assert_eq!(prot.theta.len(), 1);
            assert_eq!(prot.neuron_ids, vec![0]);
            assert_eq!((stats.isolated_deaths, stats.pruned_edges), (3, 9));
        }
        Ok(())
    }

    #[test]
    fn multiple_protected_inputs_each_retain_live_readout_path_while_redundant_synapses_prune()
    -> Result<(), String> {
        let mut p = policy()?;
        p.propagation_mode = PropagationMode::Unnormalized;
        p.initial_bias = 0.0;
        p.leak_alpha = 1.0;
        p.min_propagation_ticks = 3;
        p.max_propagation_ticks = 6;
        p.grace_cycles = 0;
        p.synapse_prune_fraction = 1.0;
        p.min_synapse_utility = 0.0;

        // 4 inputs (0, 2, 3 protected; 1 unprotected) and 9 hidden units (node IDs 4..=12):
        //   h0(4)  <- in0(0, w=0.15), in2(2, w=0.10)              readout = 1.0 (weaker 1-hop)
        //   h1(5)  <- in0(0, w=0.85)                              readout = 0.0
        //   h2(6)  <- h1(5, w=0.80), in3(3, w=0.05)               readout = 1.0 (best 2-hop for in0)
        //   h3(7)  <- in2(2, w=0.70)                              readout = 0.0
        //   h4(8)  <- h3(7, w=0.75)                               readout = 1.0 (best 2-hop for in2)
        //   h5(9)  <- in3(3, w=0.60)                              readout = 1.0 (best 1-hop for in3)
        //   h6(10) <- in1(1, w=0.50), h7(11, w=0.40), h8(12, w=0.40) readout = 1.0 (unprotected clique)
        //   h7(11) <- h6(10, w=0.40), h8(12, w=0.40)              readout = 1.0
        //   h8(12) <- h6(10, w=0.40), h7(11, w=0.40)              readout = 1.0
        let mut base = Graph::new(&p, 4, 9, 81, 1, 1, 0)?;
        base.incoming = Incoming {
            start: vec![0, 2, 3, 5, 6, 7, 8, 11, 13, 15],
            source: vec![0, 2, 0, 5, 3, 2, 7, 3, 1, 11, 12, 10, 12, 10, 11],
            weight: vec![
                0.15, 0.10, 0.85, 0.80, 0.05, 0.70, 0.75, 0.60, 0.50, 0.40, 0.40, 0.40, 0.40, 0.40,
                0.40,
            ],
        };
        base.theta = vec![0.0; 9];
        base.readout = vec![1.0, 0.0, 1.0, 0.0, 1.0, 1.0, 1.0, 1.0, 1.0];
        // Protected inputs 0, 2, 3 have zero historical activity so unconstrained pruning drops them.
        base.activity_sum = vec![
            0.0, 1.0, 0.0, 0.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0,
        ];
        base.samples = 1;
        assert_eq!(base.incoming.source.len(), 15);

        // Unconstrained pruning removes all 15 sparse synapses and all 9 hidden units (24 edges).
        let mut unprot = base.clone();
        let unprot_stats = unprot.prune(&p);
        assert_eq!(unprot.theta.len(), 0);
        assert_eq!(
            (unprot_stats.isolated_deaths, unprot_stats.pruned_edges),
            (9, 24)
        );

        // Protecting only input 0 preserves only 0 -> h1 -> h2 and drops inputs 1, 2, and 3.
        let mut single_prot = base.clone();
        let single_stats = single_prot.prune_with_constraints(
            &p,
            PruneConstraints {
                protected_inputs: &[0],
                enforce_input_reachability: false,
            },
        );
        assert_eq!(single_prot.neuron_ids, vec![1, 2]);
        assert_eq!(single_prot.incoming.source, vec![0, 4]);
        assert_eq!(
            (single_stats.isolated_deaths, single_stats.pruned_edges),
            (7, 20)
        );

        // Protecting inputs [0, 2, 3] simultaneously (including a duplicate entry) preserves
        // the widest-bottleneck readout path for every protected input (0 -> h1 -> h2,
        // 2 -> h3 -> h4, 3 -> h5) while pruning redundant protected edges and the unprotected clique.
        for enforce_reach in [false, true] {
            let mut multi = base.clone();
            let stats = multi.prune_with_constraints(
                &p,
                PruneConstraints {
                    protected_inputs: &[0, 2, 3, 0],
                    enforce_input_reachability: enforce_reach,
                },
            );
            assert_eq!(
                multi.neuron_ids,
                vec![1, 2, 3, 4, 5],
                "surviving hidden units mismatch (enforce_reach={enforce_reach})"
            );
            // Remapped hidden nodes are h1->4, h2->5, h3->6, h4->7, h5->8.
            assert_eq!(multi.incoming.source, vec![0, 4, 2, 6, 3]);
            assert_eq!(multi.incoming.weight, vec![0.85, 0.80, 0.70, 0.75, 0.60]);
            assert_eq!((stats.isolated_deaths, stats.pruned_edges), (4, 14));
            let st = multi.stats();
            assert_eq!(
                (st.hidden, st.input_reachable, st.output_reachable),
                (5, 5, 5)
            );

            let out_0 = multi.settle(&p, &[1.0, 0.0, 0.0, 0.0], false)?.output[0];
            let out_1 = multi.settle(&p, &[0.0, 1.0, 0.0, 0.0], false)?.output[0];
            let out_2 = multi.settle(&p, &[0.0, 0.0, 1.0, 0.0], false)?.output[0];
            let out_3 = multi.settle(&p, &[0.0, 0.0, 0.0, 1.0], false)?.output[0];
            assert!((out_0 - 0.85 * 0.80).abs() < 1e-6, "out_0={out_0}");
            assert_eq!(out_1, 0.0, "unprotected input 1 must be pruned");
            assert!((out_2 - 0.70 * 0.75).abs() < 1e-6, "out_2={out_2}");
            assert!((out_3 - 0.60).abs() < 1e-6, "out_3={out_3}");
        }
        Ok(())
    }

    #[test]
    fn disabled_synapse_pruning_keeps_nan_weights_without_ranking() -> Result<(), String> {
        let mut p = policy()?;
        p.synapse_prune_fraction = 0.0;
        p.min_synapse_utility = 0.0;
        for enforce_input_reachability in [false, true] {
            let mut g = Graph::new(&p, 3, 1, 5, 1, 1, 0)?;
            g.incoming = Incoming {
                start: vec![0, 4],
                source: vec![0, 1, 2, 3],
                weight: vec![f32::NAN, 1.0, 1.0, 1.0],
            };
            // NaN fails the default >= check but not the constrained < check.
            // A negative sentinel on a redundant input detects either ranking pass.
            g.activity_sum = vec![1.0, -1.0, 1.0, 1.0];
            g.samples = 1;
            let stats = g.prune_with_constraints(
                &p,
                PruneConstraints {
                    protected_inputs: &[],
                    enforce_input_reachability,
                },
            );
            assert_eq!((stats.pruned_edges, stats.isolated_deaths), (0, 0));
            assert_eq!(g.incoming.source, [0, 1, 2, 3]);
            assert!(g.incoming.weight[0].is_nan());
        }
        Ok(())
    }

    #[test]
    fn quota_and_minimum_utility_each_enable_synapse_pruning() -> Result<(), String> {
        let mut p = policy()?;
        // Three input edges and a self-loop: the quota removes the weakest input,
        // while the threshold alone removes both inputs below 0.5.
        let mut base = Graph::new(&p, 3, 1, 5, 1, 1, 0)?;
        base.incoming = Incoming {
            start: vec![0, 4],
            source: vec![0, 1, 2, 3],
            weight: vec![0.1, 0.2, 0.8, 1.0],
        };
        base.activity_sum.fill(1.0);
        base.samples = 1;
        for (fraction, minimum, removed) in [(0.25, 0.0, 1), (0.0, 0.5, 2)] {
            p.synapse_prune_fraction = fraction;
            p.min_synapse_utility = minimum;
            for enforce_input_reachability in [false, true] {
                let mut g = base.clone();
                let stats = g.prune_with_constraints(
                    &p,
                    PruneConstraints {
                        protected_inputs: &[],
                        enforce_input_reachability,
                    },
                );
                assert_eq!((stats.pruned_edges, stats.isolated_deaths), (removed, 0));
                assert_eq!(g.incoming.source, base.incoming.source[removed..]);
            }
        }
        Ok(())
    }

    #[test]
    fn pruning_quota_can_equal_the_number_of_candidates() -> Result<(), String> {
        let mut p = policy()?;
        p.synapse_prune_fraction = 1.0;
        p.grace_cycles = 0;
        let mut g = Graph::new(&p, 2, 4, 16, 1, 1, 0)?;
        let stats = g.prune(&p);
        assert_eq!((stats.pruned_edges, stats.isolated_deaths), (16, 4));
        assert!(g.incoming.source.is_empty());
        assert!(g.theta.is_empty());
        Ok(())
    }

    #[test]
    fn alignment_matches_learning_step() -> Result<(), String> {
        let mut p = policy()?;
        p.propagation_mode = PropagationMode::Unnormalized;
        p.initial_weight_scale = 0.08;
        p.initial_bias = 0.25;
        p.feedback_scale = 0.5;
        p.weight_decay = 0.0;
        p.max_propagation_ticks = 200;
        p.stability_epsilon = 1e-6;
        p.almeida_pineda_max_ticks = 300;
        let mut g = Graph::new(&p, 3, 6, 42, 2, 1, 0)?;
        g.settle(&p, &[0.6, -0.4, 0.9], false)?;
        let error = [0.5_f32, -0.3];
        let (ap, _, _, _) = g.almeida_pineda_gradients(&p, &error)?;
        let got = g.almeida_pineda_alignment(&p, &error)?;
        let mut h = g.clone();
        h.learn(&p, &error, 1.0);
        let local: Vec<f64> = h
            .incoming
            .weight
            .iter()
            .zip(&g.incoming.weight)
            .map(|(a, b)| f64::from(*a) - f64::from(*b))
            .collect();
        let dot = |a: &[f64], b: &[f64]| a.iter().zip(b).map(|(x, y)| x * y).sum::<f64>();
        let (l, a) = (dot(&local, &local).sqrt(), dot(&ap, &ap).sqrt());
        assert!(l > 0.0 && a > 0.0);
        assert!((got.local_norm / l - 1.0).abs() < 1e-3 && (got.ap_norm / a - 1.0).abs() < 1e-9);
        let expected = dot(&local, &ap) / (l * a);
        assert!(expected.abs() < 0.99, "{expected}");
        assert!(
            (got.cosine_alignment - expected).abs() < 1e-3,
            "{got:?} {expected}"
        );
        Ok(())
    }

    #[test]
    fn two_cell_drive_threshold_and_diverging_adjoint() -> Result<(), String> {
        let mut p = policy()?;
        p.propagation_mode = PropagationMode::Unnormalized;
        p.leak_alpha = 1.0;
        p.max_propagation_ticks = 1;
        p.min_propagation_ticks = 1;
        p.initial_bias = 1.0;
        let mut g = Graph::new(&p, 2, 2, 8, 1, 1, 0)?;
        g.incoming = Incoming::with_capacity(4);
        g.incoming.push(0, -0.5)?;
        g.incoming.push(2, 10.0)?;
        g.incoming.end_row();
        g.incoming.push(1, 0.25)?;
        g.incoming.push(3, 10.0)?;
        g.incoming.end_row();
        g.readout = vec![1.0, 1.0];
        g.theta = vec![0.25, 0.75];
        g.settle(&p, &[0.5, -2.0], false)?;
        assert_eq!(g.input_group_drive(&[0, 1], 2), [0.25, 0.5]);
        assert!(
            g.cycle_ledger_json(1, 0, 0, 0, 2, &[0, 1], 2)
                .contains(r#""theta_mean":0.5,"#)
        );
        let (_, converged, ticks, _) = g.almeida_pineda_gradients(&p, &[1.0])?;
        assert!(
            !converged && ticks < 20,
            "a diverging adjoint must stop early, got {ticks}"
        );
        Ok(())
    }

    #[test]
    fn widest_path_grow_settle_samples_and_empty_snapshot_boundaries() -> Result<(), String> {
        // 1. WidestPathState PartialEq / PartialOrd consistency with Ord::cmp.
        let s_hi = WidestPathState {
            bot: 0.8,
            dist: 1,
            edge: 2,
            node: 3,
        };
        let s_lo = WidestPathState {
            bot: 0.5,
            dist: 1,
            edge: 2,
            node: 3,
        };
        assert!(s_hi == s_hi);
        assert!(s_hi != s_lo);
        assert_eq!(s_hi.partial_cmp(&s_lo), Some(Ordering::Greater));
        assert_eq!(s_lo.partial_cmp(&s_hi), Some(Ordering::Less));
        assert_eq!(s_hi.partial_cmp(&s_hi), Some(Ordering::Equal));

        // 2. Graph::grow u16 CSR node capacity exact boundary (`inputs + hidden == u16::MAX` ok, `> u16::MAX` err).
        let mut p = policy()?;
        p.neurogenesis_fraction = 0.1;
        p.growth_edges_per_direction = 1;
        let mut g_fit = Graph::new(&p, 1, 10, 90, 1, 1, 0)?;
        g_fit.inputs = usize::from(u16::MAX) - 11; // 65524 + (10 + 1) == 65535
        g_fit.state.resize(g_fit.inputs + 10, 0.0);
        g_fit.next.resize(g_fit.inputs + 10, 0.0);
        g_fit.activity_sum.resize(g_fit.inputs + 10, 0.0);
        assert_eq!(g_fit.grow(&p)?, 1);

        let mut g_over = Graph::new(&p, 1, 10, 90, 1, 1, 0)?;
        g_over.inputs = usize::from(u16::MAX) - 9; // 65526 + (10 + 1) == 65537 > 65535
        g_over.state.resize(g_over.inputs + 10, 0.0);
        g_over.next.resize(g_over.inputs + 10, 0.0);
        g_over.activity_sum.resize(g_over.inputs + 10, 0.0);
        assert_eq!(
            g_over.grow(&p).err().as_deref(),
            Some("neurogenesis exceeds u16 CSR node capacity")
        );

        // 3. Graph::settle exact `z == 0.0` active-mask boundary: ReLU subgradient at 0 must be 0.0.
        let mut p_zero = policy()?;
        p_zero.propagation_mode = PropagationMode::Unnormalized;
        p_zero.initial_bias = 1.0;
        p_zero.leak_alpha = 1.0;
        p_zero.min_propagation_ticks = 1;
        p_zero.max_propagation_ticks = 4;
        let mut g_zero = Graph::new(&p_zero, 1, 1, 2, 1, 1, 0)?;
        // Input 0 has x = 1.0 with w = -1.0 and bias = +1.0 => drive == 0.0 => z == 0.0.
        g_zero.incoming = Incoming {
            start: vec![0, 1],
            source: vec![0],
            weight: vec![-1.0],
        };
        g_zero.theta = vec![0.0];
        g_zero.readout = vec![1.0];
        g_zero.feedback = vec![1.0];
        let out_zero = g_zero.settle(&p_zero, &[1.0], false)?;
        assert!(out_zero.settled);
        assert!(!g_zero.last_active_mask[0]);
        let (ap_grad, ap_conv, _, _) = g_zero.almeida_pineda_gradients(&p_zero, &[1.0])?;
        assert!(ap_conv);
        assert_eq!(ap_grad, vec![0.0]);
        let align_zero = g_zero.almeida_pineda_alignment(&p_zero, &[1.0])?;
        assert_eq!(align_zero.local_norm, 0.0);
        assert_eq!(align_zero.ap_norm, 0.0);
        assert_eq!(align_zero.cosine_alignment, 0.0);
        assert_eq!(
            g_zero.active_hidden_stats(1, 1),
            (0, 0.0, vec![0, 0], vec![0.0, 0.0])
        );

        // 3b. `almeida_pineda_alignment` zero-norm guards when only `local_norm == 0` or only `ap_norm == 0`.
        g_zero.settle(&p_zero, &[-1.0], false)?;
        let align_ap_only = g_zero.almeida_pineda_alignment(&p_zero, &[1.0])?;
        assert_eq!(align_ap_only.local_norm, 0.0);
        assert!(align_ap_only.ap_norm > 0.0);
        assert_eq!(align_ap_only.cosine_alignment, 0.0);
        g_zero.incoming.weight[0] = 1.0;
        g_zero.readout[0] = 0.0;
        g_zero.settle(&p_zero, &[1.0], false)?;
        let align_local_only = g_zero.almeida_pineda_alignment(&p_zero, &[1.0])?;
        assert!(align_local_only.local_norm > 0.0);
        assert_eq!(align_local_only.ap_norm, 0.0);
        assert_eq!(align_local_only.cosine_alignment, 0.0);

        // 4. Graph::settle & almeida_pineda_gradients `ConstantSum` `total + normalization_epsilon`
        // when `total == normalization_epsilon` (2 active cells so `target_a * v_0 - hv != 0`).
        let mut p_cs = policy()?;
        p_cs.propagation_mode = PropagationMode::ConstantSum;
        p_cs.normalization_epsilon = 0.25;
        p_cs.initial_bias = 0.0;
        p_cs.target_total_activation = 2.0;
        p_cs.leak_alpha = 1.0;
        p_cs.min_propagation_ticks = 1;
        p_cs.max_propagation_ticks = 4;
        let mut g_cs = Graph::new(&p_cs, 1, 2, 4, 1, 1, 0)?;
        g_cs.incoming = Incoming {
            start: vec![0, 1, 2],
            source: vec![0, 0],
            weight: vec![0.125, 0.125],
        };
        g_cs.theta = vec![0.0, 0.0];
        g_cs.readout = vec![1.0, 0.0];
        let out_cs = g_cs.settle(&p_cs, &[1.0], false)?;
        // raw_total == 0.25, scale == 2.0 / (0.25 + 0.25) == 4.0 => hidden == [0.5, 0.5], readout == 0.5.
        assert!((out_cs.output[0] - 0.5).abs() < 1.0e-6, "out_cs={out_cs:?}");
        let (cs_ap, cs_conv, _, _) = g_cs.almeida_pineda_gradients(&p_cs, &[1.0])?;
        assert!(cs_conv);
        // z = [1.0, 0.0], hv = 0.5 => g_tilde = [(2.0 - 0.5)/0.5, (0.0 - 0.5)/0.5] = [3.0, -1.0].
        assert!((cs_ap[0] - 3.0).abs() < 1.0e-9 && (cs_ap[1] + 1.0).abs() < 1.0e-9);

        // 4b. `almeida_pineda_gradients` exact `max_mag == 1.0e12` (`1e6_f32 * 1e6_f32`) converges on tick 2.
        let mut p_mag = policy()?;
        p_mag.propagation_mode = PropagationMode::Unnormalized;
        p_mag.initial_bias = 1.0;
        p_mag.leak_alpha = 1.0;
        p_mag.min_propagation_ticks = 1;
        p_mag.max_propagation_ticks = 4;
        p_mag.almeida_pineda_max_ticks = 4;
        let mut g_mag = Graph::new(&p_mag, 1, 2, 4, 1, 1, 0)?;
        // Feedforward hidden 0 -> hidden 1 (`source = inputs + 0 = 1`, `w = 1.0`); readout = [0, 1e6].
        g_mag.incoming = Incoming {
            start: vec![0, 0, 1],
            source: vec![1],
            weight: vec![1.0],
        };
        g_mag.theta = vec![0.0, 0.0];
        g_mag.readout = vec![0.0, 1_000_000.0];
        g_mag.settle(&p_mag, &[1.0], false)?;
        let (_, mag_conv, mag_ticks, _) = g_mag.almeida_pineda_gradients(&p_mag, &[1_000_000.0])?;
        assert!(
            mag_conv && mag_ticks == 2,
            "mag_conv={mag_conv}, mag_ticks={mag_ticks}"
        );

        // 5. Graph::settle `self.samples += 1` mean-activity normalization across 2 training samples.
        let mut p_smp = policy()?;
        p_smp.propagation_mode = PropagationMode::Unnormalized;
        p_smp.initial_bias = 0.0;
        p_smp.leak_alpha = 1.0;
        p_smp.homeostatic_threshold_rate = 0.0;
        p_smp.grace_cycles = 0;
        p_smp.synapse_prune_fraction = 0.0;
        p_smp.min_synapse_utility = 0.75;
        p_smp.min_propagation_ticks = 1;
        p_smp.max_propagation_ticks = 4;
        let mut g_smp = Graph::new(&p_smp, 1, 2, 6, 1, 1, 0)?;
        // 2-cycle between hidden 0 (id 2) and hidden 1 (id 1) plus weak input edge 0 -> hidden 0 (w = 1.0):
        // input x = 1.0 on sample 1, x = 0.0 on sample 2 => activity_sum[0] == 1.0 across samples == 2
        // => utility == 1.0 * (1.0 / 2.0) == 0.5 < 0.75 => input edge MUST be pruned!
        g_smp.incoming = Incoming {
            start: vec![0, 2, 3],
            source: vec![0, 2, 1],
            weight: vec![1.0, 2.0, 2.0],
        };
        g_smp.theta = vec![0.0, 0.0];
        g_smp.readout = vec![1.0, 1.0];
        g_smp.settle(&p_smp, &[1.0], true)?;
        g_smp.settle(&p_smp, &[0.0], true)?;
        assert_eq!(g_smp.samples, 2);
        let pr_smp = g_smp.prune(&p_smp);
        assert_eq!(pr_smp.pruned_edges, 1);

        // Also exercise constrained `prune_with_constraints` utility (`|w| * (sum / samples)`) and `< min_synapse_utility`:
        // - input 0 -> cell 0 (`w = 2.0`, protected)
        // - input 1 -> cell 0 (`w = 1.0`, mean_act = 0.5 => utility = 0.50 < 0.75 => pruned)
        // - input 1 -> cell 1 (`w = 1.5`, mean_act = 0.5 => utility = 0.75 == 0.75 => kept!)
        let mut g_smp_c = Graph::new(&p_smp, 2, 2, 7, 1, 1, 0)?;
        g_smp_c.incoming = Incoming {
            start: vec![0, 3, 5],
            source: vec![0, 1, 3, 1, 2],
            weight: vec![2.0, 1.0, 2.0, 1.5, 2.0],
        };
        g_smp_c.theta = vec![0.0, 0.0];
        g_smp_c.readout = vec![1.0, 1.0];
        g_smp_c.settle(&p_smp, &[1.0, 1.0], true)?;
        g_smp_c.settle(&p_smp, &[1.0, 0.0], true)?;
        let pr_smp_c = g_smp_c.prune_with_constraints(
            &p_smp,
            PruneConstraints {
                protected_inputs: &[0],
                enforce_input_reachability: true,
            },
        );
        assert_eq!(pr_smp_c.pruned_edges, 1);

        // 6. Empty/zero-sparse graph footprint, SCC, BundleAcc, quantile, ledger, and snapshot invariants.
        assert_eq!(BundleAcc::default().abs_mean(), 0.0);
        assert_eq!(BundleAcc::default().signed_mean(), 0.0);
        assert_eq!(sorted_quantile(&[], 1, 2), 0.0);
        assert_eq!(Graph::hidden_pop_index(3, 0, 4), 4);

        let mut p_empty = policy()?;
        p_empty.grace_cycles = 0;
        p_empty.synapse_prune_fraction = 1.0;
        let mut g_empty = Graph::new(&p_empty, 2, 2, 6, 1, 1, 0)?;
        let _ = g_empty.prune(&p_empty);
        assert_eq!(g_empty.theta.len(), 0);
        assert_eq!(g_empty.scc_stats(), (0, 0));
        assert_eq!(g_empty.memory_footprint().bytes_per_sparse_synapse_hot, 0.0);
        let ledger_raw = g_empty.cycle_ledger_json(1, 0, 6, 2, 2, &[0, 0], 2);
        let ledger_val =
            crate::wire_json::parse_wire_json(&ledger_raw, 16).map_err(|e| e.to_string())?;
        assert_eq!(
            ledger_val.as_object().map_err(|e| e.to_string())?["theta_mean"]
                .as_f64_finite()
                .map_err(|e| e.to_string())?,
            0.0
        );
        let empty_spec = GraphSnapshotSpec {
            initial_hidden: 2,
            n_core_pops: 2,
            pop_labels: &["p0", "p1", "born"],
            input_group_of: &[0, 0],
            input_group_labels: &["g0_used", "g1_empty"],
            input_channel_names: Some(&["ch0", "ch1"]),
            output_labels: &["out0"],
        };
        let snap_raw = g_empty.architecture_snapshot_json(&empty_spec, 6);
        let snap_val =
            crate::wire_json::parse_wire_json(&snap_raw, 32).map_err(|e| e.to_string())?;
        assert_eq!(
            snap_val.as_object().map_err(|e| e.to_string())?["hidden"]
                .as_u64_exact()
                .map_err(|e| e.to_string())?,
            0
        );

        // 7. Multi-output (`outputs == 2`) `output_reachable_on_live`, `lock_protected_input_paths`,
        // and `readout` / `feedback` compaction when earlier hidden cells die.
        let mut p_mo = policy()?;
        p_mo.grace_cycles = 0;
        p_mo.synapse_prune_fraction = 1.0;
        p_mo.min_synapse_utility = 0.0;
        let mut g_mo = Graph::new(&p_mo, 1, 3, 9, 2, 1, 0)?;
        // Cell 0 (readout [1,0], isolated from input 0), Cell 1 (readout [0,0], input 0 w=0.9),
        // Cell 2 (readout [0,1], input 0 w=0.5). Only cells 0 and 2 reach outputs; protecting input 0
        // must lock `0 -> cell 2` and compact cell 2's 2-element readout/feedback slice into slot 0.
        g_mo.incoming = Incoming {
            start: vec![0, 0, 1, 2],
            source: vec![0, 0],
            weight: vec![0.9, 0.5],
        };
        g_mo.theta = vec![0.0; 3];
        g_mo.readout = vec![1.0, 0.0, 0.0, 0.0, 0.0, 1.0];
        g_mo.feedback = vec![2.0, 3.0, 4.0, 5.0, 6.0, 7.0];
        g_mo.activity_sum = vec![0.0; 4];
        g_mo.samples = 1;
        assert_eq!(g_mo.stats().output_reachable, 2);
        let pr_mo = g_mo.prune_with_constraints(
            &p_mo,
            PruneConstraints {
                protected_inputs: &[0],
                enforce_input_reachability: false,
            },
        );
        assert_eq!(
            (pr_mo.isolated_deaths, g_mo.neuron_ids.as_slice()),
            (2, &[2][..])
        );
        assert_eq!(g_mo.incoming.weight, vec![0.5]);
        assert_eq!(g_mo.readout, vec![0.0, 1.0]);
        assert_eq!(g_mo.feedback, vec![6.0, 7.0]);

        // 8. `protected_input_satisfied` truth-table across `live`, `out_reach`, `keep`, `src`, and `need_output_path`.
        let mut g_sat = Graph::new(&p_mo, 2, 1, 3, 1, 1, 0)?;
        g_sat.incoming = Incoming {
            start: vec![0, 1],
            source: vec![0],
            weight: vec![0.5],
        };
        assert!(g_sat.protected_input_satisfied(&[true], &[true], &[true], 0, true));
        assert!(g_sat.protected_input_satisfied(&[true], &[true], &[false], 0, false));
        assert!(!g_sat.protected_input_satisfied(&[true], &[false], &[true], 0, false));
        assert!(!g_sat.protected_input_satisfied(&[true], &[true], &[false], 0, true));
        assert!(!g_sat.protected_input_satisfied(&[false], &[true], &[true], 0, true));
        assert!(!g_sat.protected_input_satisfied(&[true], &[true], &[true], 1, true));

        // 9. `constrained_core_on_allowed` input-inflow disjunction (`enforce_input_reachability || protected_inputs`)
        // and `lock_protected_input_paths` out-of-range `inp >= self.inputs` rejection (`inp == self.inputs` must not
        // collide with hidden node 0's CSR source index `self.inputs`).
        let mut g_core = Graph::new(&p_mo, 1, 2, 5, 1, 1, 0)?;
        // Input 0 -> cell 0 (id 1); cell 0 -> cell 1 (id 2); cell 1 <-> cell 1 (self-loop source = 2).
        g_core.incoming = Incoming {
            start: vec![0, 1, 3],
            source: vec![0, 1, 2],
            weight: vec![0.5, 0.5, 0.5],
        };
        assert_eq!(
            g_core.constrained_core_on_allowed(
                &[true, true, true],
                &[true, true],
                &[false, false],
                PruneConstraints {
                    protected_inputs: &[0],
                    enforce_input_reachability: false,
                },
            ),
            vec![true, true]
        );
        assert_eq!(
            g_core.constrained_core_on_allowed(
                &[true, true, true],
                &[true, true],
                &[false, false],
                PruneConstraints {
                    protected_inputs: &[],
                    enforce_input_reachability: true,
                },
            ),
            vec![true, true]
        );
        // Out-of-range `protected_inputs: &[1]` (`== self.inputs`) must be ignored, allowing full pruning.
        let mut g_oob = Graph::new(&p_mo, 1, 1, 2, 1, 1, 0)?;
        g_oob.incoming = Incoming {
            start: vec![0, 1],
            source: vec![1], // self-loop on hidden cell 0 (`source == self.inputs == 1`)
            weight: vec![0.5],
        };
        g_oob.theta = vec![0.0];
        g_oob.readout = vec![1.0];
        g_oob.activity_sum = vec![0.0, 0.0];
        g_oob.samples = 1;
        let _ = g_oob.prune_with_constraints(
            &p_mo,
            PruneConstraints {
                protected_inputs: &[1],
                enforce_input_reachability: false,
            },
        );
        assert_eq!(g_oob.theta.len(), 0);

        // 10. Zero-readout `best_direct` fallback locks the protected input's direct synapse (`0`), not unprotected input `1`.
        let mut g_dir = Graph::new(&p_mo, 2, 2, 4, 1, 1, 0)?;
        g_dir.incoming = Incoming {
            start: vec![0, 1, 2],
            source: vec![1, 0],
            weight: vec![0.9, 0.5],
        };
        g_dir.theta = vec![0.0, 0.0];
        g_dir.readout = vec![0.0, 0.0];
        g_dir.activity_sum = vec![0.0; 4];
        g_dir.samples = 1;
        let _ = g_dir.prune_with_constraints(
            &p_mo,
            PruneConstraints {
                protected_inputs: &[0],
                enforce_input_reachability: false,
            },
        );
        assert_eq!(g_dir.incoming.source, vec![0]);
        assert_eq!(g_dir.neuron_ids, vec![1]);

        // 11. Compaction must drop an edge whose source is the first hidden cell (`src == self.inputs`)
        // once that cell is dead: `src < self.inputs` classifies it as hidden (`live[src - inputs]`),
        // never as an input channel.
        let mut g_dead0 = Graph::new(&p_mo, 1, 2, 4, 1, 1, 0)?;
        // Cell 0 (no readout, no input) -> cell 1 (readout 1.0, locked input 0 synapse).
        g_dead0.incoming = Incoming {
            start: vec![0, 0, 2],
            source: vec![0, 1],
            weight: vec![0.5, 0.25],
        };
        g_dead0.theta = vec![0.0, 0.0];
        g_dead0.readout = vec![0.0, 1.0];
        g_dead0.activity_sum = vec![0.0; 3];
        g_dead0.samples = 1;
        let pr_dead0 = g_dead0.prune_with_constraints(
            &p_mo,
            PruneConstraints {
                protected_inputs: &[0],
                enforce_input_reachability: false,
            },
        );
        // One dropped synapse plus the dead cell's readout entry (`before - after`).
        assert_eq!((pr_dead0.isolated_deaths, pr_dead0.pruned_edges), (1, 2));
        assert_eq!(g_dead0.theta.len(), 1);
        assert_eq!(g_dead0.incoming.source, vec![0]);
        assert_eq!(g_dead0.incoming.start, vec![0, 1]);
        Ok(())
    }
}
