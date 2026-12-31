//! Stage 4 — Engine 3 dynamic cohort-to-pool routing, all-template Stratum V2 + pool entity
//! HHI bounds, Nakamoto Coefficient, censorship probability, unit-simplex-clamped signaling,
//! and absorbing multi-block soft-fork lock-in (`CONCEPT.md` §2.1 Table 1, §2.6, §3.1 Table 2;
//! `PSM-REQ-001`, `PSM-REQ-002`, `PSM-REQ-006`; Gate `M2.2`).
//!
//! Deterministic reductions use scenario order for routing and lexicographic entity order
//! for HHI. Coalitions rank larger shares first, breaking ties by ascending entity slug.

use std::collections::{BTreeMap, VecDeque};

use crate::rng::{RngStageId, SimulationError, StageId, StepStageRng};
use crate::scenario::{Engine2MinersConfig, Engine3PoolGovernanceConfig};

/// Mathematical definition of strict majority ($1/2 = 50\%$) for $\operatorname{NC}_{51\%}$
/// (`CONCEPT.md` §2.6: $\sum_{g \in A} e_{g,t} > 0.50$).
const STRICT_MAJORITY_SHARE_FLOOR: f64 = 0.5;

/// Standard Herfindahl-Hirschman Index 10,000-point scale conversion
/// (`CONCEPT.md` §2.6: $\operatorname{HHI}_{10k} = 10{,}000 \cdot \operatorname{HHI}$).
const LEGACY_HHI_BASIS_POINTS_SCALE: f64 = 10_000.0;

/// Markov signaling state slice $(\mathcal{G}_t, \Lambda^{\text{sf}}_t)$ owned exclusively by
/// Stage 4 (`CONCEPT.md` §2.1 Table 1, §2.6).
#[derive(Debug, Clone, PartialEq)]
pub struct Engine3SignalingState {
    fifo_bits: VecDeque<bool>,
    signaled_count: u32,
    /// Absorbing soft-fork activation state $\Lambda^{\text{sf}}_t \in \{\text{false}, \text{true}\}$.
    pub soft_fork_active: bool,
}

impl Engine3SignalingState {
    /// Resets the path-zero signaling ring $\mathcal{G}_0 = (0_{1..W_{\text{sig}}-g_0}, 1_{1..g_0})$
    /// and initial activation state $\Lambda^{\text{sf}}_0 = \mathbb{I}[g_0 / W_{\text{sig}} \ge \theta_{\text{act}}]$
    /// (`CONCEPT.md` §2.1).
    ///
    /// # Errors
    ///
    /// Returns [`SimulationError::InvalidGovernanceState`] if `signaling_window_blocks == 0`,
    /// `initial_signaled_blocks_in_window > signaling_window_blocks`, or signaling thresholds
    /// violate mathematical bounds.
    pub fn from_config(config: &Engine3PoolGovernanceConfig) -> Result<Self, SimulationError> {
        validate_engine3_config(config)?;
        let sig = &config.soft_fork_signaling;
        let w_sig = sig.signaling_window_blocks;
        let g_0 = sig.initial_signaled_blocks_in_window;
        let mut fifo_bits = VecDeque::with_capacity(w_sig as usize);
        fifo_bits.resize((w_sig - g_0) as usize, false);
        fifo_bits.resize(w_sig as usize, true);
        Ok(Self {
            fifo_bits,
            signaled_count: g_0,
            soft_fork_active: f64::from(g_0) / f64::from(w_sig) >= sig.activation_threshold,
        })
    }

    /// Returns the configured rolling signaling window length $W_{\text{sig}}$ in blocks.
    #[must_use]
    pub fn window_len(&self) -> u32 {
        self.fifo_bits.len() as u32
    }

    /// Returns the number of signaled (`true`) blocks currently inside $\mathcal{G}_t$.
    #[must_use]
    pub const fn signaled_blocks_in_window(&self) -> u32 {
        self.signaled_count
    }

    /// Returns the rolling signaling share $\frac{1}{W_{\text{sig}}}\sum \mathcal{G}_t \in [0, 1]$.
    #[must_use]
    pub fn window_signaling_share(&self) -> f64 {
        f64::from(self.signaled_count) / f64::from(self.window_len())
    }

    /// Borrows the underlying FIFO ring buffer $\mathcal{G}_t$ (`front` = oldest block,
    /// `back` = most recent block).
    #[must_use]
    pub const fn fifo_bits(&self) -> &VecDeque<bool> {
        &self.fifo_bits
    }

    /// Validates that internal FIFO length, running signaled count, and configuration bounds match.
    ///
    /// # Errors
    ///
    /// Returns [`SimulationError::InvalidGovernanceState`] if ring length or count consistency fails.
    pub fn validate(&self, config: &Engine3PoolGovernanceConfig) -> Result<(), SimulationError> {
        validate_engine3_config(config)?;
        let expected_len = config.soft_fork_signaling.signaling_window_blocks as usize;
        if self.fifo_bits.len() != expected_len {
            return Err(SimulationError::InvalidGovernanceState {
                detail: "signaling FIFO ring length does not match signaling_window_blocks",
            });
        }
        let counted = self.fifo_bits.iter().filter(|&&b| b).count() as u32;
        if counted != self.signaled_count {
            return Err(SimulationError::InvalidGovernanceState {
                detail: "signaling FIFO running count disagrees with ring contents",
            });
        }
        // The inverse implication is false: lock-in survives subsequent drops.
        if !self.soft_fork_active
            && self.window_signaling_share() >= config.soft_fork_signaling.activation_threshold
        {
            return Err(SimulationError::InvalidGovernanceState {
                detail: "inactive soft fork with signaling threshold already met",
            });
        }
        Ok(())
    }

    fn push_block_signal(&mut self, signaled: bool, activation_threshold: f64) {
        if self.fifo_bits.pop_front() == Some(true) {
            self.signaled_count -= 1;
        }
        if signaled {
            self.signaled_count += 1;
        }
        self.fifo_bits.push_back(signaled);
        if self.window_signaling_share() >= activation_threshold {
            self.soft_fork_active = true;
        }
    }
}

/// Post-settlement pool-share and pre-activation template-filtering state slice
/// $(\{s_{p,t}\}_{p=1}^{P_{\text{pool}}}, \Phi^{\text{filter}}_t)$, initialized at step zero and
/// committed at the close of Stage 5 (`CONCEPT.md` §2.1 Table 1, §2.6).
#[derive(Debug, Clone, PartialEq)]
pub struct Engine3RoutingState {
    /// Total active network hashrate $H_t = \sum_{i=1}^N h^{\text{act}}_{i,t}$ (`EH/s`).
    pub active_fleet_hashrate_ehs: f64,
    /// Fleet-routed pool shares $s_{p,t}$ ordered parallel to `engine3.pools` (`None` / JSON `null`
    /// when $H_t = 0$).
    pub pool_shares: Option<Vec<f64>>,
    /// Outbound Engine 4 pre-activation template-filtering share $\Phi^{\text{filter}}_t \in [0, 1)$
    /// (`0.0` whenever $H_t = 0$ or $\Lambda^{\text{sf}}_t = \text{true}$).
    pub pre_activation_filter_share: f64,
}

impl Engine3RoutingState {
    /// Computes routed pool shares $s_{p}$ and outbound pre-activation filtering share
    /// $\Phi^{\text{filter}}$ from cohort active hashrates $h^{\text{act}}_i$ and soft-fork state
    /// $\Lambda^{\text{sf}}$ (`CONCEPT.md` §2.6).
    ///
    /// # Errors
    ///
    /// Returns [`SimulationError::InvalidGovernanceState`], [`SimulationError::InvalidActiveHashrate`],
    /// or [`SimulationError::NonFiniteArithmetic`] if cohort lengths, routing keys, or hashrates
    /// violate configuration invariants.
    pub fn compute_from_active_hashrates(
        engine2: &Engine2MinersConfig,
        engine3: &Engine3PoolGovernanceConfig,
        active_cohort_hashrates_ehs: &[f64],
        soft_fork_active: bool,
    ) -> Result<Self, SimulationError> {
        validate_engine3_config(engine3)?;
        let total_active_ehs = fleet_hashrate(engine2, active_cohort_hashrates_ehs)?;
        if total_active_ehs == 0.0 {
            return Ok(Self {
                active_fleet_hashrate_ehs: 0.0,
                pool_shares: None,
                pre_activation_filter_share: 0.0,
            });
        }

        let mut raw_pool_weights = vec![0.0_f64; engine3.pools.len()];
        for (cohort, &h_i) in engine2.cohorts.iter().zip(active_cohort_hashrates_ehs) {
            for (weight, pool) in raw_pool_weights.iter_mut().zip(&engine3.pools) {
                *weight += h_i * routing_weight(cohort, &pool.pool_id)?;
            }
        }

        let raw_weight_sum: f64 = raw_pool_weights.iter().copied().sum();
        if !raw_weight_sum.is_finite() || raw_weight_sum <= 0.0 {
            return Err(SimulationError::InvalidGovernanceState {
                detail: "positive active hashrate produced zero or non-finite routed pool weight sum",
            });
        }

        let mut normalized_shares = raw_pool_weights;
        for weight in &mut normalized_shares {
            *weight /= raw_weight_sum;
        }

        let psi_filter = engine3.soft_fork_signaling.inscription_fee_loss_fraction;
        let pre_activation_filter_share = if soft_fork_active {
            0.0
        } else {
            let mut sum_filter = 0.0_f64;
            for (pool, &s_p) in engine3.pools.iter().zip(normalized_shares.iter()) {
                if pool.pre_activation_filters_inscriptions {
                    sum_filter += s_p * (1.0 - pool.stratum_v2_job_negotiation_share) * psi_filter;
                }
            }
            if !(0.0..1.0).contains(&sum_filter) {
                return Err(SimulationError::InvalidGovernanceState {
                    detail: "pre-activation filtering must leave positive unfiltered capacity",
                });
            }
            sum_filter
        };

        Ok(Self {
            active_fleet_hashrate_ehs: total_active_ehs,
            pool_shares: Some(normalized_shares),
            pre_activation_filter_share,
        })
    }

    /// Initializes the path-zero routing state $(s_{p,0}, \Phi^{\text{filter}}_0)$ from step-zero
    /// active cohort hashrates $h^{\text{act}}_{i,0} = \alpha^{\text{init}}_i h^{\text{inst}}_i$
    /// (`CONCEPT.md` §2.1 Table 1).
    ///
    /// # Errors
    ///
    /// Returns [`SimulationError`] if configuration or initial active hashrates are invalid.
    pub fn initial_from_config(
        engine2: &Engine2MinersConfig,
        engine3: &Engine3PoolGovernanceConfig,
        initial_soft_fork_active: bool,
    ) -> Result<Self, SimulationError> {
        let initial_hashrates: Vec<f64> = engine2
            .cohorts
            .iter()
            .map(crate::scenario::MinerCohortConfig::initial_active_hashrate_ehs)
            .collect();
        Self::compute_from_active_hashrates(
            engine2,
            engine3,
            &initial_hashrates,
            initial_soft_fork_active,
        )
    }

    /// Projects `pool_shares` into a deterministic `pool_id -> share` [`BTreeMap`] (`None` when
    /// $H_t = 0$ or the supplied pool count does not match).
    #[must_use]
    pub fn pool_shares_by_id(
        &self,
        engine3: &Engine3PoolGovernanceConfig,
    ) -> Option<BTreeMap<String, f64>> {
        let shares = self.pool_shares.as_ref()?;
        if shares.len() != engine3.pools.len() {
            return None;
        }
        let mut map = BTreeMap::new();
        for (pool, &s_p) in engine3.pools.iter().zip(shares.iter()) {
            map.insert(pool.pool_id.clone(), s_p);
        }
        Some(map)
    }
}

/// All-template Stratum V2 + pool entity concentration, Nakamoto Coefficient, and censorship
/// metrics evaluated at positive active network hashrate ($H_t > 0$, `CONCEPT.md` §2.6).
#[derive(Debug, Clone, PartialEq)]
pub struct Engine3ConcentrationMetrics {
    /// Named template-controlling entity shares $e_{g,t}$ across $g \in \{1, \dots, G\}$.
    pub named_entity_shares: BTreeMap<String, f64>,
    /// Residual/dispersed template share $e_{\text{res},t}$ ($\sum_g e_{g,t} + e_{\text{res},t} = 1$).
    pub residual_entity_share: f64,
    /// Largest single named entity template share $e_{\max,t} = \max(\{0\} \cup \{e_{g,t}\})$.
    pub max_named_entity_share: f64,
    /// Atomized-residual lower bound $\operatorname{HHI}^{\text{LB}}_{\text{entity},t} = \sum_{g=1}^G e_{g,t}^2$.
    pub hhi_entity_lb: f64,
    /// Single-disjoint-residual-coalition bound $\operatorname{HHI}^{\text{UB,disj}}_{\text{entity},t} = \sum_g e_{g,t}^2 + e_{\text{res},t}^2$.
    pub hhi_entity_ub_disjoint: f64,
    /// Unrestricted adversarial bound $\operatorname{HHI}^{\text{UB}}_{\text{entity},t} = \sum_g e_{g,t}^2 + e_{\text{res},t}^2 + 2 e_{\max,t} e_{\text{res},t}$.
    pub hhi_entity_ub: f64,
    /// True iff $\sum_{g=1}^G e_{g,t} \le 0.50$ so no named entity coalition holds a strict majority.
    pub no_entity_majority: bool,
    /// Minimal named-entity coalition cardinality $\operatorname{NC}_{51\%,t}$ exceeding `0.50`
    /// (`None` / JSON `null` when `no_entity_majority == true`).
    pub nakamoto_coefficient_51: Option<u32>,
    /// Ordered entity slugs comprising the minimal strict-majority coalition $A^*$ (`None` if none).
    pub majority_coalition_entities: Option<Vec<String>>,
    /// Combined template share $\sum_{g \in A^*} e_{g,t}$ of minimal majority coalition $A^*$ (`None` if none).
    pub majority_coalition_share: Option<f64>,
    /// $k_{\text{cens}}$-block consecutive censorship probability $(\sum_{g \in A^*} e_{g,t})^{k_{\text{cens}}}$
    /// (`None` if `no_entity_majority == true`).
    pub majority_coalition_censorship_prob: Option<f64>,
    /// Largest single named entity $k_{\text{cens}}$-block consecutive censorship probability
    /// $e_{\max,t}^{k_{\text{cens}}}$.
    pub top_entity_censorship_prob: f64,
}

impl Engine3ConcentrationMetrics {
    /// Returns $\operatorname{HHI}^{\text{LB}}_{\text{entity},t}$ on the legacy `0..10,000` scale.
    #[must_use]
    pub fn hhi_lb_10k(&self) -> f64 {
        self.hhi_entity_lb * LEGACY_HHI_BASIS_POINTS_SCALE
    }

    /// Returns $\operatorname{HHI}^{\text{UB,disj}}_{\text{entity},t}$ on the legacy `0..10,000` scale.
    #[must_use]
    pub fn hhi_ub_disjoint_10k(&self) -> f64 {
        self.hhi_entity_ub_disjoint * LEGACY_HHI_BASIS_POINTS_SCALE
    }

    /// Returns $\operatorname{HHI}^{\text{UB}}_{\text{entity},t}$ on the legacy `0..10,000` scale.
    #[must_use]
    pub fn hhi_ub_10k(&self) -> f64 {
        self.hhi_entity_ub * LEGACY_HHI_BASIS_POINTS_SCALE
    }
}

/// Evaluates conditional i.i.d. $k_{\text{cens}}$-block censorship probability
/// $P_{\text{cens}}(A, k_{\text{cens}}) = \bigl(\sum_{g \in A} e_{g,t}\bigr)^{k_{\text{cens}}}$
/// (`CONCEPT.md` §2.6).
///
/// # Errors
///
/// Returns [`SimulationError::InvalidGovernanceState`] if `coalition_share` lies outside `[0.0, 1.0]`
/// or `censorship_horizon_blocks == 0`.
pub fn coalition_censorship_probability(
    coalition_share: f64,
    censorship_horizon_blocks: u32,
) -> Result<f64, SimulationError> {
    if !coalition_share.is_finite() || !(0.0..=1.0).contains(&coalition_share) {
        return Err(SimulationError::InvalidGovernanceState {
            detail: "coalition_share must be finite in [0.0, 1.0]",
        });
    }
    if censorship_horizon_blocks == 0 {
        return Err(SimulationError::InvalidGovernanceState {
            detail: "censorship_horizon_blocks must be >= 1",
        });
    }
    Ok(libm::pow(
        coalition_share,
        f64::from(censorship_horizon_blocks),
    ))
}

fn fleet_hashrate(engine2: &Engine2MinersConfig, rates: &[f64]) -> Result<f64, SimulationError> {
    if rates.is_empty() || rates.len() != engine2.cohorts.len() {
        return Err(SimulationError::InvalidGovernanceState {
            detail: "expected one active hashrate per configured cohort",
        });
    }
    if !engine2.pool_routing_row_sum_tol.is_finite() || engine2.pool_routing_row_sum_tol < 0.0 {
        return Err(SimulationError::InvalidGovernanceState {
            detail: "pool_routing_row_sum_tol must be finite and non-negative",
        });
    }
    let mut total = 0.0;
    for &rate in rates {
        if !rate.is_finite() || rate < 0.0 {
            return Err(SimulationError::InvalidActiveHashrate { hashrate_ehs: rate });
        }
        total += rate;
    }
    if !total.is_finite() {
        return Err(SimulationError::NonFiniteArithmetic {
            stage: StageId::Stage4Engine3Governance,
            detail: "aggregate active fleet hashrate overflowed finite f64",
        });
    }
    Ok(total)
}

fn routing_weight(
    cohort: &crate::scenario::MinerCohortConfig,
    pool_id: &str,
) -> Result<f64, SimulationError> {
    cohort
        .pool_routing_weights
        .get(pool_id)
        .copied()
        .filter(|w| (0.0..=1.0).contains(w))
        .ok_or(SimulationError::InvalidGovernanceState {
            detail: "missing or invalid normalized cohort-to-pool routing weight",
        })
}

/// Evaluates all-template Stratum V2 + pool entity shares, `HHI` bounds, $\operatorname{NC}_{51\%,t}$,
/// and censorship probabilities for positive active fleet hashrate ($H_t > 0$, `CONCEPT.md` §2.6).
///
/// # Errors
///
/// Returns [`SimulationError::InvalidGovernanceState`], [`SimulationError::InvalidActiveHashrate`],
/// or [`SimulationError::NonFiniteArithmetic`] if inputs violate governance invariants.
pub fn evaluate_entity_concentration(
    engine2: &Engine2MinersConfig,
    engine3: &Engine3PoolGovernanceConfig,
    opening_active_cohort_hashrates_ehs: &[f64],
    opening_pool_shares: &[f64],
) -> Result<Engine3ConcentrationMetrics, SimulationError> {
    validate_engine3_config(engine3)?;
    let total_active_ehs = fleet_hashrate(engine2, opening_active_cohort_hashrates_ehs)?;
    concentration_for_fleet(
        engine2,
        engine3,
        opening_active_cohort_hashrates_ehs,
        opening_pool_shares,
        total_active_ehs,
    )
}

fn concentration_for_fleet(
    engine2: &Engine2MinersConfig,
    engine3: &Engine3PoolGovernanceConfig,
    opening_active_cohort_hashrates_ehs: &[f64],
    opening_pool_shares: &[f64],
    total_active_ehs: f64,
) -> Result<Engine3ConcentrationMetrics, SimulationError> {
    if total_active_ehs == 0.0 || opening_pool_shares.len() != engine3.pools.len() {
        return Err(SimulationError::InvalidGovernanceState {
            detail: "concentration requires positive hashrate and one share per pool",
        });
    }

    let share_tol = engine3
        .nominal_share_sum_tol
        .max(engine2.pool_routing_row_sum_tol);
    let mut pool_share_sum = 0.0_f64;
    for &s_p in opening_pool_shares {
        if !s_p.is_finite() || s_p < 0.0 {
            return Err(SimulationError::InvalidGovernanceState {
                detail: "opening pool share must be finite and non-negative",
            });
        }
        pool_share_sum += s_p;
    }
    if pool_share_sum <= 0.0 || libm::fabs(pool_share_sum - 1.0) > share_tol {
        return Err(SimulationError::InvalidGovernanceState {
            detail: "sum of opening_pool_shares deviates from 1.0 beyond configured tolerance",
        });
    }

    // Pre-seed all named entities g in {1..G} across non-residual pools and non-dispersed cohorts.
    let mut named_entity_shares: BTreeMap<String, f64> = BTreeMap::new();
    for pool in &engine3.pools {
        if !pool.is_residual_bucket {
            named_entity_shares
                .entry(pool.beneficial_entity_id.clone())
                .or_insert(0.0);
        }
    }
    for cohort in &engine2.cohorts {
        if !cohort.is_dispersed_fleet_bucket {
            named_entity_shares
                .entry(cohort.template_entity_id.clone())
                .or_insert(0.0);
        }
    }

    let mut residual_entity_share = 0.0_f64;

    // 1. Pool-operated template share s_{p,t} * (1 - theta^{SV2}_p), normalized by pool_share_sum
    // so tolerance-perturbed opening share vectors preserve exact 100% template accounting.
    for (pool, &raw_s_p) in engine3.pools.iter().zip(opening_pool_shares.iter()) {
        let s_p = raw_s_p / pool_share_sum;
        let pool_operated = s_p * (1.0 - pool.stratum_v2_job_negotiation_share);
        if pool.is_residual_bucket {
            residual_entity_share += pool_operated;
        } else if let Some(slot) = named_entity_shares.get_mut(&pool.beneficial_entity_id) {
            *slot += pool_operated;
        }
    }

    // 2. Miner-cohort-negotiated Stratum V2 share w^{mine}_{i,t} * sum_p W_{i,p} * theta^{SV2}_p.
    for (cohort, &h_i) in engine2
        .cohorts
        .iter()
        .zip(opening_active_cohort_hashrates_ehs.iter())
    {
        let w_mine_i = h_i / total_active_ehs;
        let mut sv2_weight = 0.0_f64;
        for pool in &engine3.pools {
            let w_ip = routing_weight(cohort, &pool.pool_id)?;
            sv2_weight += w_ip * pool.stratum_v2_job_negotiation_share;
        }
        let cohort_sv2_share = w_mine_i * sv2_weight;
        if cohort.is_dispersed_fleet_bucket {
            residual_entity_share += cohort_sv2_share;
        } else if let Some(slot) = named_entity_shares.get_mut(&cohort.template_entity_id) {
            *slot += cohort_sv2_share;
        }
    }

    // With nonuniform SV2 adoption, a tolerance-sized perturbation of a single pool
    // changes the mass attributed to pool operators but not that attributed to miners.
    // Remove this drift before computing bounds. Never rescale signaling inputs.
    let mass = named_entity_shares.values().sum::<f64>() + residual_entity_share;
    if !mass.is_finite() || mass <= 0.0 {
        return Err(SimulationError::InvalidGovernanceState {
            detail: "template attribution requires positive finite mass",
        });
    }
    if mass != 1.0 {
        for share in named_entity_shares.values_mut() {
            *share /= mass;
        }
        residual_entity_share /= mass;
    }
    let mut ranked_entities: Vec<_> = named_entity_shares.iter().collect();
    ranked_entities.sort_by(|a, b| b.1.total_cmp(a.1).then_with(|| a.0.cmp(b.0)));
    let max_named_entity_share = ranked_entities.first().map_or(0.0, |(_, share)| **share);
    let hhi_entity_lb: f64 = named_entity_shares
        .values()
        .map(|share| share * share)
        .sum();
    let hhi_entity_ub_disjoint =
        (hhi_entity_lb + residual_entity_share * residual_entity_share).min(1.0);
    let hhi_entity_ub =
        (hhi_entity_ub_disjoint + 2.0 * max_named_entity_share * residual_entity_share).min(1.0);

    let mut cum_share = 0.0_f64;
    let mut coalition_ids = Vec::new();
    let mut majority_found: Option<(u32, Vec<String>, f64)> = None;
    for (idx, (entity_id, share)) in ranked_entities.into_iter().enumerate() {
        cum_share += *share;
        coalition_ids.push(entity_id.clone());
        if cum_share > STRICT_MAJORITY_SHARE_FLOOR {
            majority_found = Some(((idx + 1) as u32, coalition_ids, cum_share.min(1.0)));
            break;
        }
    }

    let k_cens = engine3.censorship_horizon_blocks;
    let top_entity_censorship_prob =
        coalition_censorship_probability(max_named_entity_share, k_cens)?;

    let (
        no_entity_majority,
        nakamoto_coefficient_51,
        majority_coalition_entities,
        majority_coalition_share,
        majority_coalition_censorship_prob,
    ) = if let Some((nc, ids, maj_share)) = majority_found {
        let cens = coalition_censorship_probability(maj_share, k_cens)?;
        (false, Some(nc), Some(ids), Some(maj_share), Some(cens))
    } else {
        (true, None, None, None, None)
    };

    Ok(Engine3ConcentrationMetrics {
        named_entity_shares,
        residual_entity_share,
        max_named_entity_share,
        hhi_entity_lb,
        hhi_entity_ub_disjoint,
        hhi_entity_ub,
        no_entity_majority,
        nakamoto_coefficient_51,
        majority_coalition_entities,
        majority_coalition_share,
        majority_coalition_censorship_prob,
        top_entity_censorship_prob,
    })
}

/// Per-step output emitted by Stage 4 (`Engine 3`, `CONCEPT.md` §2.6).
#[derive(Debug, Clone, PartialEq)]
pub struct Engine3StepOutput {
    /// Opening all-template entity concentration metrics (`None` when $H_t = 0$).
    pub concentration: Option<Engine3ConcentrationMetrics>,
    /// Per-pool signaling decisions $\sigma^{\text{sig}}_{p,t}$ ordered parallel to `engine3.pools`.
    pub signaling_pools: Vec<bool>,
    /// Unclamped signaling pool share sum $\sum_{p=1}^{P_{\text{pool}}} s_{p,t}\sigma^{\text{sig}}_{p,t}$.
    pub raw_signaling_share: f64,
    /// Unit-simplex-clamped signaling probability $S^{\text{sig}}_t \in [0, 1]$.
    pub clamped_signaling_share: f64,
    /// Number of newly mined blocks in this step that signaled version-bit support.
    pub signaled_blocks_mined: u32,
    /// Ordered sequence of $K_t$ Bernoulli block signaling draws (`empty` when $K_t = 0$).
    pub block_signals: Vec<bool>,
    /// Closing signaled blocks inside rolling window $\mathcal{G}_{t+\Delta t}$.
    pub closing_signaled_blocks_in_window: u32,
    /// Closing rolling window signaling share $\frac{1}{W_{\text{sig}}}\sum \mathcal{G}_{t+\Delta t}$.
    pub closing_window_signaling_share: f64,
    /// True iff $\Lambda^{\text{sf}}$ transitioned from `false` to `true` during this step.
    pub locked_in_this_step: bool,
    /// Closing absorbing soft-fork lock-in indicator $\Lambda^{\text{sf}}_{t+\Delta t}$.
    pub closing_soft_fork_active: bool,
    /// Number of 32-bit `ChaCha20Rng` words consumed by this call on stream $K_{m,4,n}$.
    pub rng_words_consumed: u128,
}

/// Advances Stage 4 (`Engine 3`) across one step given opening active cohort hashrates, opening
/// pool shares, Stage 1 `blocks_mined` ($K_t$), and post-Stage-2 expected inscription fee EMA
/// $\hat{r}_{\text{ins},t+\Delta t}$ (`CONCEPT.md` §2.6, §3.1 Table 2).
///
/// # Guarantees
///
/// - Clamps $S^{\text{sig}}_t = \min(1.0, \max(0.0, \sum_p s_{p,t}\sigma^{\text{sig}}_{p,t}))$
///   to `[0.0, 1.0]` before Bernoulli sampling so tolerance-perturbed share sums (`1 + 5e-7`) or
///   IEEE-754 rounding when all pools signal never produce $S^{\text{sig}}_t > 1.0$.
/// - Consumes zero PRNG words when $K_t = 0$ (including total network shutdown $H_t = 0$).
/// - Evaluates soft-fork activation threshold $\theta_{\text{act}}$ sequentially after each of the
///   $K_t$ block shifts into FIFO ring $\mathcal{G}$, preserving absorbing lock-in
///   ($\Lambda^{\text{sf}} = \text{true}$) even if subsequent blocks in the same step drop the
///   rolling window share back below $\theta_{\text{act}}$.
///
/// # Caller requirements
///
/// `rng` must be constructed for [`RngStageId::Stage4Engine3Governance`] on the current `(path, step)`.
/// Use loader-normalized cohort routing and pool shares from the same opening fleet,
/// in configuration order. Pass the post-Stage-2 expected inscription fee in BTC per block.
/// When $H_t = 0$, pass `opening_pool_shares = None` and `blocks_mined = 0`.
///
/// # Errors
///
/// Returns [`SimulationError::StageRngMismatch`], [`SimulationError::InvalidGovernanceState`],
/// [`SimulationError::InvalidActiveHashrate`], [`SimulationError::StepRngWordBudgetExceeded`],
/// or [`SimulationError::NonFiniteArithmetic`].
///
/// # Cancellation and commit point
///
/// Atomic on `state`: FIFO ring shifts occur on a local clone and commit to `*state` only on `Ok`.
/// The RNG is not rolled back after budget exhaustion; replay requires a fresh stage stream.
///
/// # Non-guarantees
///
/// Does not mutate next-step routed pool shares $s_{p,t+\Delta t}$ or $\Phi^{\text{filter}}_{t+\Delta t}$
/// directly; call [`Engine3RoutingState::compute_from_active_hashrates`] at the close of Stage 5
/// once post-settlement active hashrates $h^{\text{act}}_{i,t+\Delta t}$ are committed.
///
/// # Examples
///
/// ```
/// use std::collections::BTreeMap;
/// use powsec_core::engine3::{
///     Engine3RoutingState, Engine3SignalingState, advance_engine3_step,
/// };
/// use powsec_core::rng::{RngStageId, StepStageRng};
/// use powsec_core::scenario::{
///     CurtailmentPayoffMode, Engine2MinersConfig, Engine3PoolGovernanceConfig,
///     MinerCohortConfig, MiningPoolConfig, SoftForkSignalingConfig,
/// };
///
/// # fn main() -> Result<(), powsec_core::rng::SimulationError> {
/// let mut routing = BTreeMap::new();
/// routing.insert(String::from("pool-a"), 0.6);
/// routing.insert(String::from("pool-b"), 0.4);
/// let e2 = Engine2MinersConfig {
///     pool_routing_row_sum_tol: 1.0e-6,
///     cohorts: vec![MinerCohortConfig {
///         cohort_id: String::from("c1"),
///         template_entity_id: String::from("miner-c1"),
///         is_dispersed_fleet_bucket: false,
///         installed_hashrate_ehs: 100.0,
///         initial_active_fraction: 1.0,
///         efficiency_j_per_th: 16.0,
///         curtailment_payoff_mode: CurtailmentPayoffMode::AvoidedTariffOnly,
///         power_tariff_usd_per_mwh: 40.0,
///         power_tariff_half_width_usd_per_mwh: 0.0,
///         curtailment_credit_usd_per_mwh: 0.0,
///         restart_hysteresis_usd_per_mwh: 2.0,
///         operating_btc_liquidation_fraction: 1.0,
///         fixed_opex_usd_per_day: 0.0,
///         debt_service_usd_per_day: 0.0,
///         min_cash_covenant_usd: 0.0,
///         initial_cash_usd: 1_000_000.0,
///         initial_btc_treasury: 0.0,
///         initial_revolver_debt_usd: 0.0,
///         max_revolver_debt_usd: 0.0,
///         ai_hpc_revenue_usd_per_day: 0.0,
///         ai_counterparty_factor_threshold: 0.5,
///         ai_counterparty_haircut: 0.0,
///         equity_beta_btc: 1.0,
///         equity_beta_ai: 0.0,
///         refinancing_max_equity_drawdown: 0.5,
///         pool_routing_weights: routing,
///     }],
///     initial_active_fleet_hashrate_ehs: 100.0,
/// };
/// let e3 = Engine3PoolGovernanceConfig {
///     censorship_horizon_blocks: 6,
///     nominal_share_sum_tol: 1.0e-6,
///     soft_fork_signaling: SoftForkSignalingConfig {
///         activation_threshold: 0.55,
///         signaling_window_blocks: 10,
///         initial_signaled_blocks_in_window: 0,
///         inscription_fee_loss_fraction: 0.85,
///         miner_switching_penalty_btc_per_block: 0.005,
///     },
///     pools: vec![
///         MiningPoolConfig {
///             pool_id: String::from("pool-a"),
///             nominal_share: 0.6,
///             beneficial_entity_id: String::from("entity-a"),
///             is_residual_bucket: false,
///             stratum_v2_job_negotiation_share: 0.1,
///             pre_activation_filters_inscriptions: false,
///             ideological_utility_btc_per_block: 0.0,
///         },
///         MiningPoolConfig {
///             pool_id: String::from("pool-b"),
///             nominal_share: 0.4,
///             beneficial_entity_id: String::from("entity-b"),
///             is_residual_bucket: false,
///             stratum_v2_job_negotiation_share: 0.2,
///             pre_activation_filters_inscriptions: true,
///             ideological_utility_btc_per_block: 0.10,
///         },
///     ],
///     initial_routed_pool_shares: BTreeMap::new(),
/// };
/// let mut sig_state = Engine3SignalingState::from_config(&e3)?;
/// let routing_state =
///     Engine3RoutingState::initial_from_config(&e2, &e3, sig_state.soft_fork_active)?;
/// let mut rng =
///     StepStageRng::new(&[0x33_u8; 32], 0, RngStageId::Stage4Engine3Governance, 0, 128);
/// let out = advance_engine3_step(
///     &e2,
///     &e3,
///     &mut sig_state,
///     &[100.0],
///     routing_state.pool_shares.as_deref(),
///     4,
///     0.02,
///     &mut rng,
/// )?;
/// assert!(out.concentration.is_some());
/// assert_eq!(out.rng_words_consumed, 8);
/// # Ok(())
/// # }
/// ```
#[allow(clippy::too_many_arguments)]
pub fn advance_engine3_step(
    engine2: &Engine2MinersConfig,
    engine3: &Engine3PoolGovernanceConfig,
    state: &mut Engine3SignalingState,
    opening_active_cohort_hashrates_ehs: &[f64],
    opening_pool_shares: Option<&[f64]>,
    blocks_mined: u32,
    post_stage2_expected_inscription_fee_btc_per_block: f64,
    rng: &mut StepStageRng,
) -> Result<Engine3StepOutput, SimulationError> {
    rng.ensure_stage(RngStageId::Stage4Engine3Governance)?;
    state.validate(engine3)?;
    let total_active_ehs = fleet_hashrate(engine2, opening_active_cohort_hashrates_ehs)?;
    if !post_stage2_expected_inscription_fee_btc_per_block.is_finite()
        || post_stage2_expected_inscription_fee_btc_per_block < 0.0
    {
        return Err(SimulationError::InvalidGovernanceState {
            detail: "post_stage2_expected_inscription_fee_btc_per_block must be finite and >= 0.0",
        });
    }

    let sig_cfg = &engine3.soft_fork_signaling;
    let signaling_hurdle_btc = sig_cfg.inscription_fee_loss_fraction
        * post_stage2_expected_inscription_fee_btc_per_block
        + sig_cfg.miner_switching_penalty_btc_per_block;
    if !signaling_hurdle_btc.is_finite() {
        return Err(SimulationError::NonFiniteArithmetic {
            stage: StageId::Stage4Engine3Governance,
            detail: "pool signaling hurdle overflowed finite f64",
        });
    }
    let signaling_pools: Vec<bool> = engine3
        .pools
        .iter()
        .map(|pool| pool.ideological_utility_btc_per_block > signaling_hurdle_btc)
        .collect();

    let (concentration, raw_signaling_share) = match (total_active_ehs == 0.0, opening_pool_shares)
    {
        (true, None) if blocks_mined == 0 => (None, 0.0),
        (false, Some(shares)) => {
            let metrics = concentration_for_fleet(
                engine2,
                engine3,
                opening_active_cohort_hashrates_ehs,
                shares,
                total_active_ehs,
            )?;
            let raw = signaling_pools
                .iter()
                .zip(shares)
                .filter_map(|(&signals, &share)| signals.then_some(share))
                .sum::<f64>();
            (Some(metrics), raw)
        }
        _ => {
            return Err(SimulationError::InvalidGovernanceState {
                detail: "pool shares required iff hashrate is positive; idle fleets cannot mine blocks",
            });
        }
    };
    let clamped_signaling_share = raw_signaling_share.clamp(0.0, 1.0);

    let starting_words = rng.words_consumed();
    let mut working = state.clone();
    let opening_active = working.soft_fork_active;
    let mut block_signals = Vec::with_capacity(blocks_mined as usize);
    let mut signaled_blocks_mined: u32 = 0;

    for _ in 0..blocks_mined {
        let sig = rng.sample_bernoulli(clamped_signaling_share)?;
        if sig {
            signaled_blocks_mined += 1;
        }
        block_signals.push(sig);
        working.push_block_signal(sig, sig_cfg.activation_threshold);
    }

    let locked_in_this_step = !opening_active && working.soft_fork_active;
    let closing_signaled_blocks_in_window = working.signaled_blocks_in_window();
    let closing_window_signaling_share = working.window_signaling_share();
    let closing_soft_fork_active = working.soft_fork_active;

    *state = working;
    Ok(Engine3StepOutput {
        concentration,
        signaling_pools,
        raw_signaling_share,
        clamped_signaling_share,
        signaled_blocks_mined,
        block_signals,
        closing_signaled_blocks_in_window,
        closing_window_signaling_share,
        locked_in_this_step,
        closing_soft_fork_active,
        rng_words_consumed: rng.words_consumed() - starting_words,
    })
}

fn validate_engine3_config(config: &Engine3PoolGovernanceConfig) -> Result<(), SimulationError> {
    if config.censorship_horizon_blocks == 0 {
        return Err(SimulationError::InvalidGovernanceState {
            detail: "censorship_horizon_blocks must be >= 1",
        });
    }
    if !config.nominal_share_sum_tol.is_finite() || config.nominal_share_sum_tol < 0.0 {
        return Err(SimulationError::InvalidGovernanceState {
            detail: "nominal_share_sum_tol must be finite and non-negative",
        });
    }
    if config.pools.is_empty() {
        return Err(SimulationError::InvalidGovernanceState {
            detail: "engine3_pool_governance.pools must be non-empty",
        });
    }
    let sig = &config.soft_fork_signaling;
    if sig.signaling_window_blocks == 0
        || sig.signaling_window_blocks > crate::consensus::MAX_SIGNALING_WINDOW_BLOCKS
        || sig.initial_signaled_blocks_in_window > sig.signaling_window_blocks
    {
        return Err(SimulationError::InvalidGovernanceState {
            detail: "signaling_window_blocks must lie in 1..=52560 and >= initial_signaled_blocks_in_window",
        });
    }
    if !sig.activation_threshold.is_finite()
        || sig.activation_threshold <= 0.0
        || sig.activation_threshold > 1.0
    {
        return Err(SimulationError::InvalidGovernanceState {
            detail: "activation_threshold must be finite in (0.0, 1.0]",
        });
    }
    if !sig.inscription_fee_loss_fraction.is_finite()
        || !(0.0..=1.0).contains(&sig.inscription_fee_loss_fraction)
    {
        return Err(SimulationError::InvalidGovernanceState {
            detail: "inscription_fee_loss_fraction must be finite in [0.0, 1.0]",
        });
    }
    if !sig.miner_switching_penalty_btc_per_block.is_finite()
        || sig.miner_switching_penalty_btc_per_block < 0.0
    {
        return Err(SimulationError::InvalidGovernanceState {
            detail: "miner_switching_penalty_btc_per_block must be finite and non-negative",
        });
    }
    for pool in &config.pools {
        if !pool.stratum_v2_job_negotiation_share.is_finite()
            || !(0.0..=1.0).contains(&pool.stratum_v2_job_negotiation_share)
            || !pool.ideological_utility_btc_per_block.is_finite()
            || pool.ideological_utility_btc_per_block < 0.0
        {
            return Err(SimulationError::InvalidGovernanceState {
                detail: "pool SV2 share or ideological utility out of bounds",
            });
        }
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::scenario::{
        CurtailmentPayoffMode, MinerCohortConfig, MiningPoolConfig, SoftForkSignalingConfig,
    };

    fn make_cohort(
        id: &str,
        entity: &str,
        dispersed: bool,
        installed_ehs: f64,
        routing: &[(&str, f64)],
    ) -> MinerCohortConfig {
        let mut weights = BTreeMap::new();
        for &(pool_id, w) in routing {
            weights.insert(String::from(pool_id), w);
        }
        MinerCohortConfig {
            cohort_id: String::from(id),
            template_entity_id: String::from(entity),
            is_dispersed_fleet_bucket: dispersed,
            installed_hashrate_ehs: installed_ehs,
            initial_active_fraction: 1.0,
            efficiency_j_per_th: 16.0,
            curtailment_payoff_mode: CurtailmentPayoffMode::AvoidedTariffOnly,
            power_tariff_usd_per_mwh: 40.0,
            power_tariff_half_width_usd_per_mwh: 0.0,
            curtailment_credit_usd_per_mwh: 0.0,
            restart_hysteresis_usd_per_mwh: 2.0,
            operating_btc_liquidation_fraction: 0.8,
            fixed_opex_usd_per_day: 0.0,
            debt_service_usd_per_day: 0.0,
            min_cash_covenant_usd: 0.0,
            initial_cash_usd: 10_000_000.0,
            initial_btc_treasury: 100.0,
            initial_revolver_debt_usd: 0.0,
            max_revolver_debt_usd: 0.0,
            ai_hpc_revenue_usd_per_day: 0.0,
            ai_counterparty_factor_threshold: 0.7,
            ai_counterparty_haircut: 0.0,
            equity_beta_btc: 1.2,
            equity_beta_ai: 0.1,
            refinancing_max_equity_drawdown: 0.5,
            pool_routing_weights: weights,
        }
    }

    fn sample_governance_pair() -> (Engine2MinersConfig, Engine3PoolGovernanceConfig) {
        let routing = [
            ("foundry-usa", 0.32),
            ("antpool", 0.24),
            ("viabtc", 0.14),
            ("residual-others", 0.25),
            ("ocean-niche", 0.05),
        ];
        let e2 = Engine2MinersConfig {
            pool_routing_row_sum_tol: 1.0e-6,
            cohorts: vec![
                make_cohort("c-named", "miner-alpha", false, 600.0, &routing),
                make_cohort("c-dispersed", "anon-bucket", true, 400.0, &routing),
            ],
            initial_active_fleet_hashrate_ehs: 1_000.0,
        };
        let e3 = Engine3PoolGovernanceConfig {
            censorship_horizon_blocks: 6,
            nominal_share_sum_tol: 1.0e-6,
            soft_fork_signaling: SoftForkSignalingConfig {
                activation_threshold: 0.80,
                signaling_window_blocks: 10,
                initial_signaled_blocks_in_window: 7,
                inscription_fee_loss_fraction: 0.85,
                miner_switching_penalty_btc_per_block: 0.005,
            },
            pools: vec![
                MiningPoolConfig {
                    pool_id: String::from("foundry-usa"),
                    nominal_share: 0.32,
                    beneficial_entity_id: String::from("dcg-foundry"),
                    is_residual_bucket: false,
                    stratum_v2_job_negotiation_share: 0.10,
                    pre_activation_filters_inscriptions: false,
                    ideological_utility_btc_per_block: 0.0,
                },
                MiningPoolConfig {
                    pool_id: String::from("antpool"),
                    nominal_share: 0.24,
                    beneficial_entity_id: String::from("bitmain-group"),
                    is_residual_bucket: false,
                    stratum_v2_job_negotiation_share: 0.05,
                    pre_activation_filters_inscriptions: false,
                    ideological_utility_btc_per_block: 0.0,
                },
                MiningPoolConfig {
                    pool_id: String::from("viabtc"),
                    nominal_share: 0.14,
                    beneficial_entity_id: String::from("viabtc-group"),
                    is_residual_bucket: false,
                    stratum_v2_job_negotiation_share: 0.05,
                    pre_activation_filters_inscriptions: false,
                    ideological_utility_btc_per_block: 0.0,
                },
                MiningPoolConfig {
                    pool_id: String::from("residual-others"),
                    nominal_share: 0.25,
                    beneficial_entity_id: String::from("dispersed-pools"),
                    is_residual_bucket: true,
                    stratum_v2_job_negotiation_share: 0.20,
                    pre_activation_filters_inscriptions: false,
                    ideological_utility_btc_per_block: 0.01,
                },
                MiningPoolConfig {
                    pool_id: String::from("ocean-niche"),
                    nominal_share: 0.05,
                    beneficial_entity_id: String::from("ocean-group"),
                    is_residual_bucket: false,
                    stratum_v2_job_negotiation_share: 0.60,
                    pre_activation_filters_inscriptions: true,
                    ideological_utility_btc_per_block: 0.12,
                },
            ],
            initial_routed_pool_shares: BTreeMap::new(),
        };
        (e2, e3)
    }

    #[test]
    fn evaluates_all_template_sv2_and_pool_entity_hhi_bounds_and_nc51_boundaries() {
        let (e2, mut e3) = sample_governance_pair();
        let routing = Engine3RoutingState::initial_from_config(&e2, &e3, false).unwrap();
        let shares = routing.pool_shares.as_ref().unwrap();

        // Check pre-activation filter share: only ocean-niche filters (0.05 * (1 - 0.60) * 0.85 = 0.017).
        assert!((routing.pre_activation_filter_share - 0.017).abs() < 1.0e-12);
        let active_routing = Engine3RoutingState::initial_from_config(&e2, &e3, true).unwrap();
        assert_eq!(active_routing.pre_activation_filter_share, 0.0);

        let conc = evaluate_entity_concentration(&e2, &e3, &[600.0, 400.0], shares).unwrap();
        let named_sum: f64 = conc.named_entity_shares.values().copied().sum();
        // 100% template conservation: sum_g e_g + e_res == 1.0.
        assert!((named_sum + conc.residual_entity_share - 1.0).abs() < 1.0e-12);

        // Exact HHI bound ordering: 0 < HHI_LB < HHI_UB,disj < HHI_UB <= 1.0.
        assert!(conc.hhi_entity_lb > 0.0);
        assert!(conc.hhi_entity_lb < conc.hhi_entity_ub_disjoint);
        assert!(conc.hhi_entity_ub_disjoint < conc.hhi_entity_ub);
        assert!(conc.hhi_entity_ub <= 1.0);
        assert!((conc.hhi_lb_10k() - conc.hhi_entity_lb * 10_000.0).abs() < 1.0e-9);
        assert!(
            (conc.hhi_ub_disjoint_10k() - conc.hhi_entity_ub_disjoint * 10_000.0).abs() < 1.0e-9
        );
        assert!((conc.hhi_ub_10k() - conc.hhi_entity_ub * 10_000.0).abs() < 1.0e-9);

        // dcg-foundry = 0.32 * 0.90 = 0.288, bitmain-group = 0.24 * 0.95 = 0.228 -> top 2 sum = 0.516 > 0.50 -> NC_51% = 2!
        assert!(!conc.no_entity_majority);
        assert_eq!(conc.nakamoto_coefficient_51, Some(2));
        assert_eq!(
            conc.majority_coalition_entities,
            Some(vec![
                String::from("dcg-foundry"),
                String::from("bitmain-group"),
            ])
        );
        let maj_share = conc.majority_coalition_share.unwrap();
        assert!((maj_share - 0.516).abs() < 1.0e-12);
        assert!(
            (conc.majority_coalition_censorship_prob.unwrap() - libm::pow(0.516, 6.0)).abs()
                < 1.0e-12
        );

        // Exact 0.50 boundary test: if all named entities sum to EXACTLY 0.50 (not strictly > 0.50),
        // NC_51% MUST be None with no_entity_majority = true!
        for p in &mut e3.pools {
            p.stratum_v2_job_negotiation_share = 0.0;
        }
        // Set non-residual shares: 0.30 + 0.20 + 0.0 + 0.0 = 0.50, residual = 0.50!
        let exact_half_shares = [0.30, 0.20, 0.0, 0.50, 0.0];
        let half_conc =
            evaluate_entity_concentration(&e2, &e3, &[600.0, 400.0], &exact_half_shares).unwrap();
        assert!(half_conc.no_entity_majority);
        assert_eq!(half_conc.nakamoto_coefficient_51, None);
        assert_eq!(half_conc.majority_coalition_censorship_prob, None);
    }

    #[test]
    fn clamps_all_signaling_tolerance_perturbed_routing_share_to_unity() {
        // Mandatory Gate M2.2 test: all pools signal under accepted tolerance slack `1 + 5e-7`
        // (`nominal_share_sum_tol = 1e-6`), verifying raw_signaling_share > 1.0 clamps cleanly to
        // S^{sig}_t = 1.0 <= 1.0 and every drawn block signals `true`.
        let (e2, mut e3) = sample_governance_pair();
        for pool in &mut e3.pools {
            pool.ideological_utility_btc_per_block = 0.50; // strictly above psi*r_hat_ins + c_switch
        }
        let perturbed_shares = [0.320_000_5, 0.24, 0.14, 0.25, 0.05];
        let raw_sum: f64 = perturbed_shares.iter().copied().sum();
        assert!((raw_sum - 1.000_000_5).abs() < 1.0e-12);

        let mut sig_state = Engine3SignalingState::from_config(&e3).unwrap();
        let mut rng = StepStageRng::new(
            &[0x61_u8; 32],
            0,
            RngStageId::Stage4Engine3Governance,
            0,
            256,
        );
        let out = advance_engine3_step(
            &e2,
            &e3,
            &mut sig_state,
            &[600.0, 400.0],
            Some(&perturbed_shares),
            12,
            0.02,
            &mut rng,
        )
        .unwrap();

        assert!(out.signaling_pools.iter().all(|&b| b));
        assert!(out.raw_signaling_share > 1.0);
        assert_eq!(out.raw_signaling_share, raw_sum);
        assert_eq!(out.rng_words_consumed, 24);
        let metrics = out.concentration.unwrap();
        assert!(
            (metrics.named_entity_shares.values().sum::<f64>() + metrics.residual_entity_share
                - 1.0)
                .abs()
                < 1e-12
        );
        assert_eq!(out.clamped_signaling_share, 1.0);
        assert_eq!(out.signaled_blocks_mined, 12);
        assert!(out.block_signals.iter().all(|&b| b));
        assert!(out.closing_soft_fork_active);
    }

    #[test]
    fn preserves_absorbing_soft_fork_lock_in_across_intra_step_cross_and_drop() {
        let (e2, mut e3) = sample_governance_pair();
        e3.pools[0].ideological_utility_btc_per_block = 0.50;
        let routing = Engine3RoutingState::initial_from_config(&e2, &e3, false).unwrap();
        let mut state = Engine3SignalingState::from_config(&e3).unwrap();
        assert_eq!(state.window_len(), 10);
        assert_eq!(
            state.fifo_bits(),
            &VecDeque::from([
                false, false, false, true, true, true, true, true, true, true,
            ])
        );
        assert!(!state.soft_fork_active);
        // At p = 0.37 this stream evicts 0,0,0,1 and inserts 1,0,0,0.
        // The first block reaches 8/10 exactly; the fourth drops back to 7/10.
        let mut rng = StepStageRng::new(&[0xA5; 32], 0, RngStageId::Stage4Engine3Governance, 3, 8);
        let out = advance_engine3_step(
            &e2,
            &e3,
            &mut state,
            &[600.0, 400.0],
            routing.pool_shares.as_deref(),
            4,
            0.02,
            &mut rng,
        )
        .unwrap();
        assert_eq!(out.block_signals, [true, false, false, false]);
        assert_eq!(out.rng_words_consumed, 8);
        assert_eq!(out.closing_window_signaling_share, 0.7);
        assert_eq!(out.closing_signaled_blocks_in_window, 7);
        assert!(out.locked_in_this_step && out.closing_soft_fork_active && state.soft_fork_active);
        state.validate(&e3).unwrap();
        let mut next =
            StepStageRng::new(&[0xA5; 32], 0, RngStageId::Stage4Engine3Governance, 4, 20);
        let later = advance_engine3_step(
            &e2,
            &e3,
            &mut state,
            &[600.0, 400.0],
            routing.pool_shares.as_deref(),
            10,
            1.0,
            &mut next,
        )
        .unwrap();
        assert_eq!(later.closing_signaled_blocks_in_window, 0);
        assert!(later.closing_soft_fork_active && !later.locked_in_this_step);
    }

    #[test]
    fn overlapping_pool_and_miner_entities_merge_before_hhi() {
        let (mut e2, mut e3) = sample_governance_pair();
        e2.cohorts[0].template_entity_id = e3.pools[0].beneficial_entity_id.clone();
        for pool in &mut e3.pools {
            pool.stratum_v2_job_negotiation_share = 0.5;
        }
        let routing = Engine3RoutingState::initial_from_config(&e2, &e3, false).unwrap();
        let metrics = evaluate_entity_concentration(
            &e2,
            &e3,
            &[600.0, 400.0],
            routing.pool_shares.as_deref().unwrap(),
        )
        .unwrap();
        // 0.16 pool + 0.30 miner, 0.125 residual pool + 0.20 dispersed miner.
        assert_eq!(metrics.named_entity_shares.len(), 4);
        assert!((metrics.max_named_entity_share - 0.46).abs() < 1e-12);
        assert!((metrics.residual_entity_share - 0.325).abs() < 1e-12);
        let lb = 0.46 * 0.46 + 0.12 * 0.12 + 0.07 * 0.07 + 0.025 * 0.025;
        let disjoint = lb + 0.325 * 0.325;
        assert!((metrics.hhi_entity_lb - lb).abs() < 1e-12);
        assert!((metrics.hhi_entity_ub_disjoint - disjoint).abs() < 1e-12);
        assert!((metrics.hhi_entity_ub - (disjoint + 2.0 * 0.46 * 0.325)).abs() < 1e-12);
        assert!((metrics.top_entity_censorship_prob - libm::pow(0.46, 6.0)).abs() < 1e-12);
    }

    #[test]
    fn strict_three_entity_majority_uses_slug_ties_and_disappears_under_sv2() {
        let (e2, mut e3) = sample_governance_pair();
        for pool in &mut e3.pools {
            pool.stratum_v2_job_negotiation_share = 0.0;
        }
        let shares = [0.25, 0.25, 0.25, 0.25, 0.0];
        let three = evaluate_entity_concentration(&e2, &e3, &[0.0, 400.0], &shares).unwrap();
        assert_eq!(three.nakamoto_coefficient_51, Some(3));
        assert_eq!(
            three.majority_coalition_entities.unwrap(),
            ["bitmain-group", "dcg-foundry", "viabtc-group"]
        );
        assert_eq!(three.majority_coalition_share, Some(0.75));
        assert_eq!(
            three.majority_coalition_censorship_prob,
            Some(libm::pow(0.75, 6.0))
        );
        assert_eq!(three.named_entity_shares["miner-alpha"], 0.0);
        for pool in &mut e3.pools {
            pool.stratum_v2_job_negotiation_share = 1.0;
        }
        let dispersed = evaluate_entity_concentration(&e2, &e3, &[0.0, 400.0], &shares).unwrap();
        assert_eq!(
            dispersed.named_entity_shares,
            three
                .named_entity_shares
                .into_keys()
                .map(|id| (id, 0.0))
                .collect()
        );
        assert_eq!(dispersed.residual_entity_share, 1.0);
        assert_eq!(dispersed.top_entity_censorship_prob, 0.0);
        assert_eq!(dispersed.hhi_entity_lb, 0.0);
        assert_eq!(dispersed.hhi_entity_ub, 1.0);
        assert!(dispersed.no_entity_majority);
        assert_eq!(dispersed.nakamoto_coefficient_51, None);
        assert_eq!(dispersed.majority_coalition_entities, None);
        assert_eq!(dispersed.majority_coalition_share, None);
    }

    #[test]
    fn closing_fleet_mix_changes_pool_shares_and_filter_capacity() {
        let (mut e2, e3) = sample_governance_pair();
        for weight in e2.cohorts[1].pool_routing_weights.values_mut() {
            *weight = 0.0;
        }
        e2.cohorts[1]
            .pool_routing_weights
            .insert("ocean-niche".into(), 1.0);
        let mixed = Engine3RoutingState::initial_from_config(&e2, &e3, false).unwrap();
        assert_eq!(mixed.active_fleet_hashrate_ehs, 1000.0);
        assert_eq!(mixed.pool_shares_by_id(&e3).unwrap()["ocean-niche"], 0.43);
        let closing =
            Engine3RoutingState::compute_from_active_hashrates(&e2, &e3, &[0.0, 400.0], false)
                .unwrap();
        assert_eq!(closing.active_fleet_hashrate_ehs, 400.0);
        assert_eq!(closing.pool_shares_by_id(&e3).unwrap()["ocean-niche"], 1.0);
        assert!((closing.pre_activation_filter_share - 0.34).abs() < 1e-12);
        let active =
            Engine3RoutingState::compute_from_active_hashrates(&e2, &e3, &[0.0, 400.0], true)
                .unwrap();
        assert_eq!(active.pool_shares, closing.pool_shares);
        assert_eq!(active.pre_activation_filter_share, 0.0);
    }

    #[test]
    fn handles_zero_hashrate_zero_blocks_rng_budget_and_invalid_inputs() {
        let (e2, e3) = sample_governance_pair();
        let initial_sig = Engine3SignalingState::from_config(&e3).unwrap();

        // Zero active fleet hashrate -> pool_shares = None, blocks_mined = 0, 0 RNG words consumed.
        let halt_routing =
            Engine3RoutingState::compute_from_active_hashrates(&e2, &e3, &[0.0, 0.0], false)
                .unwrap();
        assert_eq!(halt_routing.pool_shares, None);
        assert_eq!(halt_routing.pre_activation_filter_share, 0.0);
        assert_eq!(halt_routing.pool_shares_by_id(&e3), None);

        let mut sig_halt = initial_sig.clone();
        let mut rng_halt = StepStageRng::new(
            &[0x12_u8; 32],
            0,
            RngStageId::Stage4Engine3Governance,
            0,
            64,
        );
        let out_halt = advance_engine3_step(
            &e2,
            &e3,
            &mut sig_halt,
            &[0.0, 0.0],
            None,
            0,
            0.02,
            &mut rng_halt,
        )
        .unwrap();
        assert!(out_halt.concentration.is_none());
        assert_eq!(out_halt.rng_words_consumed, 0);
        assert_eq!(sig_halt, initial_sig);

        // Positive hashrate with K_t = 0 blocks -> evaluates concentration, consumes 0 RNG words.
        let routing = Engine3RoutingState::initial_from_config(&e2, &e3, false).unwrap();
        assert_eq!(routing.pool_shares_by_id(&e3).unwrap().len(), 5);
        let mut sig_zero_blk = initial_sig.clone();
        let mut rng_zero_blk = StepStageRng::new(
            &[0x12_u8; 32],
            0,
            RngStageId::Stage4Engine3Governance,
            1,
            64,
        );
        let out_zero_blk = advance_engine3_step(
            &e2,
            &e3,
            &mut sig_zero_blk,
            &[600.0, 400.0],
            routing.pool_shares.as_deref(),
            0,
            0.02,
            &mut rng_zero_blk,
        )
        .unwrap();
        assert!(out_zero_blk.concentration.is_some());
        assert_eq!(out_zero_blk.rng_words_consumed, 0);

        // Tight RNG word budget (4 words = 2 blocks, while blocks_mined = 5 needs 10 words) ->
        // deterministic StepRngWordBudgetExceeded and atomic rollback of signaling FIFO state!
        let mut sig_tight = initial_sig.clone();
        let mut rng_tight =
            StepStageRng::new(&[0x12_u8; 32], 3, RngStageId::Stage4Engine3Governance, 9, 4);
        let err = advance_engine3_step(
            &e2,
            &e3,
            &mut sig_tight,
            &[600.0, 400.0],
            routing.pool_shares.as_deref(),
            5,
            0.02,
            &mut rng_tight,
        )
        .unwrap_err();
        assert_eq!(
            err,
            SimulationError::StepRngWordBudgetExceeded {
                path_index: 3,
                stage: StageId::Stage4Engine3Governance,
                step_index: 9,
                words_consumed: 6,
                max_step_rng_words: 4,
            }
        );
        assert_eq!(sig_tight, initial_sig);
        assert_eq!(rng_tight.words_consumed(), 4);

        // Stage mismatch and precondition rejections.
        let mut wrong_rng =
            StepStageRng::new(&[0x12_u8; 32], 0, RngStageId::Stage1Engine1Daa, 0, 64);
        assert!(matches!(
            advance_engine3_step(
                &e2,
                &e3,
                &mut sig_tight,
                &[600.0, 400.0],
                routing.pool_shares.as_deref(),
                1,
                0.02,
                &mut wrong_rng,
            ),
            Err(SimulationError::StageRngMismatch { .. })
        ));
        assert!(matches!(
            coalition_censorship_probability(1.2, 6),
            Err(SimulationError::InvalidGovernanceState { .. })
        ));
        assert!(matches!(
            coalition_censorship_probability(0.5, 0),
            Err(SimulationError::InvalidGovernanceState { .. })
        ));
    }

    #[test]
    fn validates_signaling_domains_and_fifo_consistency() {
        let (_, mut e3) = sample_governance_pair();
        let sig = e3.soft_fork_signaling;
        for invalid in [
            SoftForkSignalingConfig {
                signaling_window_blocks: 0,
                ..sig
            },
            SoftForkSignalingConfig {
                signaling_window_blocks: crate::consensus::MAX_SIGNALING_WINDOW_BLOCKS + 1,
                ..sig
            },
            SoftForkSignalingConfig {
                initial_signaled_blocks_in_window: 11,
                ..sig
            },
            SoftForkSignalingConfig {
                activation_threshold: 0.0,
                ..sig
            },
            SoftForkSignalingConfig {
                activation_threshold: 1.01,
                ..sig
            },
            SoftForkSignalingConfig {
                activation_threshold: f64::NAN,
                ..sig
            },
            SoftForkSignalingConfig {
                inscription_fee_loss_fraction: 1.01,
                ..sig
            },
            SoftForkSignalingConfig {
                inscription_fee_loss_fraction: f64::INFINITY,
                ..sig
            },
            SoftForkSignalingConfig {
                miner_switching_penalty_btc_per_block: -1.0,
                ..sig
            },
            SoftForkSignalingConfig {
                miner_switching_penalty_btc_per_block: f64::NAN,
                ..sig
            },
        ] {
            e3.soft_fork_signaling = invalid;
            assert!(matches!(
                Engine3SignalingState::from_config(&e3),
                Err(SimulationError::InvalidGovernanceState { .. })
            ));
        }
        e3.soft_fork_signaling = SoftForkSignalingConfig {
            initial_signaled_blocks_in_window: 8,
            ..sig
        };
        let mut state = Engine3SignalingState::from_config(&e3).unwrap();
        assert!(state.soft_fork_active);
        state.soft_fork_active = false;
        assert!(state.validate(&e3).is_err());
        state.soft_fork_active = true;
        state.signaled_count = 0;
        assert!(state.validate(&e3).is_err());
        state.fifo_bits.clear();
        assert!(state.validate(&e3).is_err());
        e3.censorship_horizon_blocks = 0;
        assert!(Engine3SignalingState::from_config(&e3).is_err());
        e3.censorship_horizon_blocks = 1;
        e3.nominal_share_sum_tol = -1.0;
        assert!(Engine3SignalingState::from_config(&e3).is_err());
        e3.nominal_share_sum_tol = 0.0;
        e3.pools[0].stratum_v2_job_negotiation_share = 1.1;
        assert!(Engine3SignalingState::from_config(&e3).is_err());
        e3.pools.clear();
        assert!(Engine3SignalingState::from_config(&e3).is_err());
    }

    #[test]
    fn invalid_openings_do_not_commit_state_or_consume_rng() {
        let (e2, mut e3) = sample_governance_pair();
        let mut state = Engine3SignalingState::from_config(&e3).unwrap();
        let initial = state.clone();
        let mut rng = StepStageRng::new(&[1; 32], 0, RngStageId::Stage4Engine3Governance, 0, 32);
        let h = &[600.0, 400.0][..];
        let s = Some(&[0.32, 0.24, 0.14, 0.25, 0.05][..]);
        for (rates, shares, blocks, fee) in [
            (h, None, 1, 0.0),
            (&[0.0, 0.0], s, 0, 0.0),
            (&[0.0, 0.0], None, 1, 0.0),
            (&[1.0], s, 1, 0.0),
            (&[-1.0, 2.0], s, 1, 0.0),
            (&[f64::NAN, 1.0], s, 1, 0.0),
            (&[f64::MAX, f64::MAX], s, 1, 0.0),
            (h, Some(&[1.0]), 1, 0.0),
            (h, Some(&[0.0, 0.0, 1.1, -0.1, 0.0]), 1, 0.0),
            (h, Some(&[0.0, 0.0, 1.0, f64::NAN, 0.0]), 1, 0.0),
            (h, Some(&[0.32, 0.24, 0.14, 0.25, 0.051]), 1, 0.0),
            (h, s, 1, f64::INFINITY),
            (h, s, 1, -0.01),
        ] {
            assert!(
                advance_engine3_step(&e2, &e3, &mut state, rates, shares, blocks, fee, &mut rng)
                    .is_err()
            );
        }
        e3.soft_fork_signaling.miner_switching_penalty_btc_per_block = f64::MAX;
        assert!(matches!(
            advance_engine3_step(&e2, &e3, &mut state, h, s, 1, f64::MAX, &mut rng),
            Err(SimulationError::NonFiniteArithmetic { .. })
        ));
        assert_eq!(state, initial);
        assert_eq!(rng.words_consumed(), 0);
    }

    #[test]
    fn rejects_missing_routing_and_full_filtering() {
        let (mut e2, mut e3) = sample_governance_pair();
        for pool in &mut e3.pools {
            pool.stratum_v2_job_negotiation_share = 0.0;
            pool.pre_activation_filters_inscriptions = true;
        }
        e3.soft_fork_signaling.inscription_fee_loss_fraction = 1.0;
        assert!(Engine3RoutingState::initial_from_config(&e2, &e3, false).is_err());
        let routing = Engine3RoutingState::initial_from_config(&e2, &e3, true).unwrap();
        assert!(evaluate_entity_concentration(&e2, &e3, &[0.0, 0.0], &[]).is_err());
        e2.cohorts[0].pool_routing_weights.clear();
        assert!(Engine3RoutingState::initial_from_config(&e2, &e3, true).is_err());
        assert!(
            evaluate_entity_concentration(
                &e2,
                &e3,
                &[600.0, 400.0],
                routing.pool_shares.as_deref().unwrap()
            )
            .is_err()
        );
        e2.pool_routing_row_sum_tol = f64::NAN;
        assert!(Engine3RoutingState::initial_from_config(&e2, &e3, true).is_err());
    }

    #[test]
    fn signaling_requires_strict_utility_advantage_even_at_full_sv2() {
        let (e2, mut e3) = sample_governance_pair();
        e3.soft_fork_signaling.inscription_fee_loss_fraction = 0.5;
        e3.soft_fork_signaling.miner_switching_penalty_btc_per_block = 0.125;
        e3.pools[0].ideological_utility_btc_per_block = 0.25;
        e3.pools[1].ideological_utility_btc_per_block = 0.5;
        e3.pools[1].stratum_v2_job_negotiation_share = 1.0;
        let mut state = Engine3SignalingState::from_config(&e3).unwrap();
        let mut rng = StepStageRng::new(&[1; 32], 0, RngStageId::Stage4Engine3Governance, 0, 32);
        let routing = Engine3RoutingState::initial_from_config(&e2, &e3, false).unwrap();
        let out = advance_engine3_step(
            &e2,
            &e3,
            &mut state,
            &[600.0, 400.0],
            routing.pool_shares.as_deref(),
            0,
            0.25,
            &mut rng,
        )
        .unwrap();
        assert_eq!(out.signaling_pools, [false, true, false, false, false]);
        assert_eq!(out.raw_signaling_share, 0.24);
    }

    #[test]
    fn rejects_zero_and_infinite_raw_routing_weight_sums_and_bad_row_tol() {
        let mut zero_routing = BTreeMap::new();
        zero_routing.insert(String::from("pool-a"), 0.0);
        zero_routing.insert(String::from("pool-b"), 0.0);
        let e2_zero = Engine2MinersConfig {
            pool_routing_row_sum_tol: 0.0,
            cohorts: vec![MinerCohortConfig {
                pool_routing_weights: zero_routing,
                ..make_cohort("c1", "miner-1", false, 10.0, &[])
            }],
            initial_active_fleet_hashrate_ehs: 10.0,
        };
        let e3_two_pools = Engine3PoolGovernanceConfig {
            censorship_horizon_blocks: 6,
            nominal_share_sum_tol: 1.0e-6,
            soft_fork_signaling: SoftForkSignalingConfig {
                activation_threshold: 0.55,
                signaling_window_blocks: 10,
                initial_signaled_blocks_in_window: 0,
                inscription_fee_loss_fraction: 0.85,
                miner_switching_penalty_btc_per_block: 0.005,
            },
            pools: vec![
                MiningPoolConfig {
                    pool_id: String::from("pool-a"),
                    nominal_share: 0.5,
                    beneficial_entity_id: String::from("entity-a"),
                    is_residual_bucket: false,
                    stratum_v2_job_negotiation_share: 0.0,
                    pre_activation_filters_inscriptions: false,
                    ideological_utility_btc_per_block: 0.0,
                },
                MiningPoolConfig {
                    pool_id: String::from("pool-b"),
                    nominal_share: 0.5,
                    beneficial_entity_id: String::from("entity-b"),
                    is_residual_bucket: false,
                    stratum_v2_job_negotiation_share: 0.0,
                    pre_activation_filters_inscriptions: false,
                    ideological_utility_btc_per_block: 0.0,
                },
            ],
            initial_routed_pool_shares: BTreeMap::new(),
        };

        // Finite zero raw_weight_sum with positive active_hashrate -> InvalidGovernanceState.
        assert_eq!(
            Engine3RoutingState::compute_from_active_hashrates(
                &e2_zero,
                &e3_two_pools,
                &[10.0],
                true,
            )
            .unwrap_err(),
            SimulationError::InvalidGovernanceState {
                detail: "positive active hashrate produced zero or non-finite routed pool weight sum",
            }
        );

        // +INFINITY raw_weight_sum with finite fleet_hashrate (1.0e308) -> InvalidGovernanceState.
        let mut unit_routing = BTreeMap::new();
        unit_routing.insert(String::from("pool-a"), 1.0);
        unit_routing.insert(String::from("pool-b"), 1.0);
        let mut e2_inf = e2_zero;
        e2_inf.cohorts[0].pool_routing_weights = unit_routing;
        assert_eq!(
            Engine3RoutingState::compute_from_active_hashrates(
                &e2_inf,
                &e3_two_pools,
                &[1.0e308],
                true,
            )
            .unwrap_err(),
            SimulationError::InvalidGovernanceState {
                detail: "positive active hashrate produced zero or non-finite routed pool weight sum",
            }
        );

        // pool_routing_row_sum_tol exact boundary (0.0 Ok, -1e-6/NaN/Inf Err).
        let (mut e2, e3) = sample_governance_pair();
        e2.pool_routing_row_sum_tol = 0.0;
        assert!(Engine3RoutingState::initial_from_config(&e2, &e3, false).is_ok());

        for bad_tol in [-1.0e-6, f64::NAN, f64::INFINITY] {
            e2.pool_routing_row_sum_tol = bad_tol;
            assert_eq!(
                Engine3RoutingState::initial_from_config(&e2, &e3, false).unwrap_err(),
                SimulationError::InvalidGovernanceState {
                    detail: "pool_routing_row_sum_tol must be finite and non-negative",
                }
            );
        }
    }

    #[test]
    fn concentration_enforces_share_sum_bounds_exact_tolerance_and_positive_mass() {
        let mut routing = BTreeMap::new();
        routing.insert(String::from("pool-a"), 0.6);
        routing.insert(String::from("pool-b"), 0.4);
        let e2 = Engine2MinersConfig {
            pool_routing_row_sum_tol: 0.0,
            cohorts: vec![make_cohort("c1", "entity-miner", false, 100.0, &[])],
            initial_active_fleet_hashrate_ehs: 100.0,
        };
        let mut e2_with_routing = e2;
        e2_with_routing.cohorts[0].pool_routing_weights = routing;

        let mut e3 = Engine3PoolGovernanceConfig {
            censorship_horizon_blocks: 6,
            nominal_share_sum_tol: 0.25,
            soft_fork_signaling: SoftForkSignalingConfig {
                activation_threshold: 0.55,
                signaling_window_blocks: 10,
                initial_signaled_blocks_in_window: 0,
                inscription_fee_loss_fraction: 0.85,
                miner_switching_penalty_btc_per_block: 0.005,
            },
            pools: vec![
                MiningPoolConfig {
                    pool_id: String::from("pool-a"),
                    nominal_share: 0.6,
                    beneficial_entity_id: String::from("entity-pool"),
                    is_residual_bucket: false,
                    stratum_v2_job_negotiation_share: 0.5,
                    pre_activation_filters_inscriptions: false,
                    ideological_utility_btc_per_block: 0.0,
                },
                MiningPoolConfig {
                    pool_id: String::from("pool-b"),
                    nominal_share: 0.4,
                    beneficial_entity_id: String::from("entity-pool"),
                    is_residual_bucket: false,
                    stratum_v2_job_negotiation_share: 0.5,
                    pre_activation_filters_inscriptions: false,
                    ideological_utility_btc_per_block: 0.0,
                },
            ],
            initial_routed_pool_shares: BTreeMap::new(),
        };

        // Exact dyadic tolerance boundary: |1.25 - 1.0| == 0.25 -> Ok, and s_p = raw_s_p / 1.25
        // gives 0.5 for entity-pool and 0.5 for entity-miner.
        let metrics =
            evaluate_entity_concentration(&e2_with_routing, &e3, &[100.0], &[0.75, 0.50]).unwrap();
        assert!((metrics.named_entity_shares["entity-pool"] - 0.5).abs() < 1.0e-12);
        assert!((metrics.named_entity_shares["entity-miner"] - 0.5).abs() < 1.0e-12);

        // Just beyond exact tolerance -> Err.
        assert_eq!(
            evaluate_entity_concentration(&e2_with_routing, &e3, &[100.0], &[0.75, 0.500_001])
                .unwrap_err(),
            SimulationError::InvalidGovernanceState {
                detail: "sum of opening_pool_shares deviates from 1.0 beyond configured tolerance",
            }
        );

        // +INFINITY sum -> Err.
        assert_eq!(
            evaluate_entity_concentration(&e2_with_routing, &e3, &[100.0], &[1.0e308, 1.0e308])
                .unwrap_err(),
            SimulationError::InvalidGovernanceState {
                detail: "sum of opening_pool_shares deviates from 1.0 beyond configured tolerance",
            }
        );

        // pool_share_sum == 0.0 even when share_tol = 1.5 covers |0.0 - 1.0| -> Err.
        e3.nominal_share_sum_tol = 1.5;
        assert_eq!(
            evaluate_entity_concentration(&e2_with_routing, &e3, &[100.0], &[0.0, 0.0])
                .unwrap_err(),
            SimulationError::InvalidGovernanceState {
                detail: "sum of opening_pool_shares deviates from 1.0 beyond configured tolerance",
            }
        );

        // Positive pool share sum with zero finite template mass (SV2 = 1.0 and routing weight = 0.0).
        let mut zero_mass_routing = BTreeMap::new();
        zero_mass_routing.insert(String::from("pool-a"), 0.0);
        let e2_zero_mass = Engine2MinersConfig {
            pool_routing_row_sum_tol: 0.0,
            cohorts: vec![MinerCohortConfig {
                pool_routing_weights: zero_mass_routing,
                ..make_cohort("c1", "entity-miner", false, 100.0, &[])
            }],
            initial_active_fleet_hashrate_ehs: 100.0,
        };
        let e3_zero_mass = Engine3PoolGovernanceConfig {
            nominal_share_sum_tol: 0.0,
            pools: vec![MiningPoolConfig {
                pool_id: String::from("pool-a"),
                nominal_share: 1.0,
                beneficial_entity_id: String::from("entity-pool"),
                is_residual_bucket: false,
                stratum_v2_job_negotiation_share: 1.0,
                pre_activation_filters_inscriptions: false,
                ideological_utility_btc_per_block: 0.0,
            }],
            ..e3
        };
        assert_eq!(
            evaluate_entity_concentration(&e2_zero_mass, &e3_zero_mass, &[100.0], &[1.0])
                .unwrap_err(),
            SimulationError::InvalidGovernanceState {
                detail: "template attribution requires positive finite mass",
            }
        );
    }

    #[test]
    fn validates_engine3_step_and_config_exact_boundaries_and_word_counter() {
        let (e2, mut e3) = sample_governance_pair();
        // Exact config boundaries: nominal_share_sum_tol = 0.0, initial == window, threshold = 1.0,
        // penalty = 0.0, SV2 in {0.0, 1.0}, ideological_utility = 0.0 -> all Ok.
        e3.nominal_share_sum_tol = 0.0;
        e3.soft_fork_signaling.signaling_window_blocks = 10;
        e3.soft_fork_signaling.initial_signaled_blocks_in_window = 10;
        e3.soft_fork_signaling.activation_threshold = 1.0;
        e3.soft_fork_signaling.miner_switching_penalty_btc_per_block = 0.0;
        e3.pools[0].stratum_v2_job_negotiation_share = 0.0;
        e3.pools[1].stratum_v2_job_negotiation_share = 1.0;
        e3.pools[0].ideological_utility_btc_per_block = 0.0;

        let mut sig_state = Engine3SignalingState::from_config(&e3).unwrap();
        assert!(sig_state.soft_fork_active);
        let routing = Engine3RoutingState::initial_from_config(&e2, &e3, true).unwrap();

        // Pre-advance RNG by 2 words (one u64), then run advance_engine3_step with 3 blocks (6 words)
        // and inscription fee = 0.0 (exact >= 0.0 boundary): rng_words_consumed == 8 - 2 == 6.
        let mut rng = StepStageRng::new(&[0x77; 32], 0, RngStageId::Stage4Engine3Governance, 0, 64);
        rng.next_u64().unwrap();
        assert_eq!(rng.words_consumed(), 2);
        let out = advance_engine3_step(
            &e2,
            &e3,
            &mut sig_state,
            &[600.0, 400.0],
            routing.pool_shares.as_deref(),
            3,
            0.0,
            &mut rng,
        )
        .unwrap();
        assert_eq!(rng.words_consumed(), 8);
        assert_eq!(out.rng_words_consumed, 6);

        // Negative inscription fee fails.
        assert!(
            advance_engine3_step(
                &e2,
                &e3,
                &mut sig_state,
                &[600.0, 400.0],
                routing.pool_shares.as_deref(),
                1,
                -1.0e-9,
                &mut rng,
            )
            .is_err()
        );

        // Single-field invalid config rejections.
        let mut bad = e3.clone();
        bad.nominal_share_sum_tol = -1.0e-9;
        assert!(Engine3SignalingState::from_config(&bad).is_err());

        let mut bad = e3.clone();
        bad.soft_fork_signaling.initial_signaled_blocks_in_window = 11;
        assert!(Engine3SignalingState::from_config(&bad).is_err());

        let mut exact_max_window = e3.clone();
        exact_max_window.soft_fork_signaling.signaling_window_blocks =
            crate::consensus::MAX_SIGNALING_WINDOW_BLOCKS;
        assert!(Engine3SignalingState::from_config(&exact_max_window).is_ok());

        let mut exact_unanimity = e3.clone();
        exact_unanimity.soft_fork_signaling.activation_threshold = 1.0;
        assert!(Engine3SignalingState::from_config(&exact_unanimity).is_ok());

        let mut bad = e3.clone();
        bad.soft_fork_signaling.activation_threshold = 1.000_1;
        assert!(Engine3SignalingState::from_config(&bad).is_err());

        let mut bad = e3.clone();
        bad.soft_fork_signaling
            .miner_switching_penalty_btc_per_block = -1.0e-9;
        assert!(Engine3SignalingState::from_config(&bad).is_err());

        for bad_sv2 in [f64::NAN, -0.01, 1.01] {
            let mut bad = e3.clone();
            bad.pools[0].stratum_v2_job_negotiation_share = bad_sv2;
            assert!(Engine3SignalingState::from_config(&bad).is_err());
        }
        for bad_util in [f64::NAN, f64::INFINITY, -0.01] {
            let mut bad = e3.clone();
            bad.pools[0].ideological_utility_btc_per_block = bad_util;
            assert!(Engine3SignalingState::from_config(&bad).is_err());
        }
    }
}
