//! Matched-stream leave-one-out, pairwise, and exact 5-player Shapley Engine 1-5 ablation runner
//! (`CONCEPT.md` §4.1 Regime 3, `PSM-REQ-002`, `PSM-REQ-008`; Gate `M3.3` Slice `3a`).
//!
//! Every coalition mask $S \subseteq \{E_1, E_2, E_3, E_4, E_5\}$ executes on the exact same
//! `(path, stage, step)` `ChaCha20Rng` keys $K_{m,s,n}$ and observes bit-identical Stage 0
//! exogenous innovations (verified at runtime across every `(path, step)` via `f64::to_bits()`
//! comparisons). When `mask == EngineAblationMask::ALL_ENABLED`, step execution delegates
//! directly to [`crate::orchestrator`] so baseline state transitions and reports remain
//! bit-for-bit identical to the canonical six-stage coupled pipeline, while every coalition mask
//! `0..=31` verifies all 11 step-level BTC, OTC, and USD conservation identities.
//!
//! There are no production `Default` implementations or hard-coded domain tuning literals
//! (`PSM-REQ-002`).

use core::alloc::Layout;
use core::fmt;

use rayon::iter::{IndexedParallelIterator, IntoParallelRefMutIterator, ParallelIterator};

use crate::RunProvenance;
use crate::engine1::{
    EpochRetargetEvent, advance_engine1_continuous_daa_proxy_step, advance_engine1_step,
};
use crate::engine2::{
    Engine2CohortSettlementState, Engine2CohortStage3State, Engine2CohortStepOutput,
    advance_engine2_step_with_ai_coupling,
};
use crate::engine3::{Engine3RoutingState, advance_engine3_step, evaluate_entity_concentration};
use crate::engine4::advance_engine4_step_with_ablation;
use crate::engine5::{
    CorporateTreasuryState, CorporateTreasuryStepOutput, MinerSettlementCohortOutput,
    advance_engine5_step_with_ablation,
};
use crate::hindcast::{
    DailyAiConditioningSlot, EnsembleSummary, ExactWeightedSum68, HindcastConditioningProvenance,
    HindcastError, Regime2ExperimentBoundary, VerifiedConditioningSchedule, exact_banded_mean,
    exact_weighted_quotient, is_lower_sha256_hex, preflight_window_prior_jump_tail, two_prod_fma,
    validate_step_grid_alignment, verify_declared_experiment_boundary,
    verify_scenario_replay_metadata,
};
use crate::orchestrator::{
    ConservationOpeningSnapshot, ConservationTolerancePolicy, CoupledPathState,
    advance_coupled_closed_equity_step, advance_coupled_precomputed_stage0_step_with_window_open,
    advance_coupled_step,
};
use crate::rng::{RngStageId, SimulationError, StageId, StepStageRng};
use crate::scenario::{ScenarioConfig, VerifiedScenario, verify_ex_ante_calibration_scenario};
use crate::sha256::Sha256Stream;
use crate::stage0::{
    ConditionedSubstepShock, ConditionedWindowSamplingPolicy, Stage0StepOutput,
    advance_stage0_closed_equity_step, advance_stage0_step, compress_expansion, grow_expansion,
    round_compressed_expansion, sample_conditioned_window_substeps, two_sum,
};

const SECONDS_PER_HOUR: f64 = 3_600.0;
const HOURS_PER_DAY: f64 = 24.0;
const ESTIMAND_COUNT: usize = 9;
const ENGINE_COUNT: usize = 5;
const FULL_COALITION_COUNT: usize = 32;
const SHAPLEY_DENOM: f64 = 120.0;
const INTERACTION_DENOM: f64 = 24.0;

const EFFECTIVE_POLICY_DIGEST_DOMAIN: &[u8] = b"powsec:m3:ablation-effective-policy:v1\0";
const EFFECTIVE_BOUNDARY_POLICY_DIGEST_DOMAIN: &[u8] = b"powsec:m3:ablation-boundary-policy:v1\0";
const REPORT_SEAL_DIGEST_DOMAIN: &[u8] = b"powsec:m3:ablation-report-seal:v1\0";

/// The five coupled `v2.0` mechanism channels toggled in matched-stream ablation experiments
/// (`CONCEPT.md` §4.1 item 3).
#[repr(u8)]
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub enum AblationEngineId {
    /// Bit `0x01`: discrete `epoch_blocks` consensus DAA vs. continuous `v1` partial adjustment.
    Engine1DiscreteDaa = 0,
    /// Bit `0x02`: miner equity AI-beta and hyperscaler counterparty distress haircut vs. static buffer.
    Engine2AiEquityAndCounterpartyBeta = 1,
    /// Bit `0x04`: dynamic cohort-to-pool routing, SV2 template shares, and E3->E4 filtering/purge feedback.
    Engine3CohortPoolRoutingAndFiltering = 2,
    /// Bit `0x08`: fee-elastic arrival rates and mempool tail eviction vs. inelastic un-evicted queue.
    Engine4ElasticFeeEviction = 3,
    /// Bit `0x10`: state-dependent depth evaporation and corporate `mNAV`/LTV forced-sale gate.
    Engine5DepthEvaporationAndCorporateGate = 4,
}

impl AblationEngineId {
    /// All five engines in canonical ascending bit order (`E1..=E5`).
    pub const ALL: [Self; ENGINE_COUNT] = [
        Self::Engine1DiscreteDaa,
        Self::Engine2AiEquityAndCounterpartyBeta,
        Self::Engine3CohortPoolRoutingAndFiltering,
        Self::Engine4ElasticFeeEviction,
        Self::Engine5DepthEvaporationAndCorporateGate,
    ];

    /// Returns the single-bit mask (`0x01 << (self as u8)`).
    #[must_use]
    pub const fn bit(self) -> u8 {
        1_u8 << (self as u8)
    }

    /// Returns the zero-based engine index in `0..5`.
    #[must_use]
    pub const fn index(self) -> usize {
        self as usize
    }

    /// Returns the canonical short identifier (`"e1"`..`"e5"`).
    #[must_use]
    pub const fn short_slug(self) -> &'static str {
        match self {
            Self::Engine1DiscreteDaa => "e1",
            Self::Engine2AiEquityAndCounterpartyBeta => "e2",
            Self::Engine3CohortPoolRoutingAndFiltering => "e3",
            Self::Engine4ElasticFeeEviction => "e4",
            Self::Engine5DepthEvaporationAndCorporateGate => "e5",
        }
    }
}

/// Validated 5-bit coalition mask (`0..=31`) identifying which Engines 1-5 remain coupled.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub struct EngineAblationMask {
    bits: u8,
}

impl EngineAblationMask {
    /// All five coupling channels disabled (`0b00000`).
    pub const ALL_DISABLED: Self = Self { bits: 0 };
    /// All five coupling channels enabled (`0b11111`, canonical `v2.0` baseline).
    pub const ALL_ENABLED: Self = Self { bits: 0b1_1111 };
    /// All five engine identifiers in ascending bit order.
    pub const ALL_ENGINES: [AblationEngineId; ENGINE_COUNT] = AblationEngineId::ALL;

    /// Constructs a mask from raw 5-bit integer `bits`, returning `None` if `bits > 31`.
    #[must_use]
    pub const fn from_bits(bits: u8) -> Option<Self> {
        if bits <= Self::ALL_ENABLED.bits {
            Some(Self { bits })
        } else {
            None
        }
    }

    /// Returns the raw 5-bit mask integer in `0..=31`.
    #[must_use]
    pub const fn bits(self) -> u8 {
        self.bits
    }

    /// Returns `true` iff `engine` is enabled in this coalition mask.
    #[must_use]
    pub const fn contains(self, engine: AblationEngineId) -> bool {
        (self.bits & engine.bit()) != 0
    }

    /// Returns a copy of this mask with `engine` enabled.
    #[must_use]
    pub const fn with(self, engine: AblationEngineId) -> Self {
        Self {
            bits: self.bits | engine.bit(),
        }
    }

    /// Returns a copy of this mask with `engine` disabled.
    #[must_use]
    pub const fn without(self, engine: AblationEngineId) -> Self {
        Self {
            bits: self.bits & !engine.bit(),
        }
    }

    /// Returns the number of enabled coupling channels (`0..=5`).
    #[must_use]
    pub const fn enabled_count(self) -> u32 {
        self.bits.count_ones()
    }

    /// Returns `"none"`, `"all"`, or `+`-joined canonical engine slugs (e.g. `"e1+e3+e5"`).
    #[must_use]
    pub fn canonical_slug(self) -> String {
        if self.bits == 0 {
            return String::from("none");
        }
        if self.bits == Self::ALL_ENABLED.bits {
            return String::from("all");
        }
        let mut out = String::new();
        for engine in Self::ALL_ENGINES {
            if self.contains(engine) {
                if !out.is_empty() {
                    out.push('+');
                }
                out.push_str(engine.short_slug());
            }
        }
        out
    }
}

/// Caller-supplied continuous `v1` partial-adjustment DAA proxy parameters used when
/// [`AblationEngineId::Engine1DiscreteDaa`] is disabled (`PSM-REQ-002`; no `Default`).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct ContinuousDaaProxyPolicy {
    /// Exponential adjustment rate per UTC day (`>= 0.0`, finite).
    pub adjustment_rate_per_day: f64,
    /// Lower difficulty clamp as a fraction of `config.initial_difficulty` (`(0.0, 1.0]`, finite).
    pub min_difficulty_factor: f64,
}

impl ContinuousDaaProxyPolicy {
    /// Validates continuous DAA proxy parameters against physical domain bounds.
    ///
    /// # Errors
    ///
    /// Returns [`AblationError::InvalidExecutionPolicy`] if either parameter is non-finite or
    /// outside its domain.
    pub fn validate(&self) -> Result<(), AblationError> {
        if !self.adjustment_rate_per_day.is_finite() || self.adjustment_rate_per_day < 0.0 {
            return Err(AblationError::InvalidExecutionPolicy {
                detail: String::from(
                    "continuous_daa_policy.adjustment_rate_per_day must be finite and >= 0.0",
                ),
            });
        }
        if !self.min_difficulty_factor.is_finite()
            || self.min_difficulty_factor <= 0.0
            || self.min_difficulty_factor > 1.0
        {
            return Err(AblationError::InvalidExecutionPolicy {
                detail: String::from(
                    "continuous_daa_policy.min_difficulty_factor must be finite in (0.0, 1.0]",
                ),
            });
        }
        Ok(())
    }
}

/// Coalition experimental design evaluated across matched Stage 0 / CRN streams.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub enum AblationDesignMode {
    /// All 32 coalitions `0..=31` (enables LOO, add-one-in, L2O, exact Shapley values and interactions).
    FullFactorial32,
    /// 17-coalition design: `{0} U {N \ {i,j}} U {N \ {i}} U {31}` (LOO and L2O without Shapley).
    LeaveOneAndTwoOut17,
}

impl AblationDesignMode {
    /// Returns the number of distinct coalition masks in this design (`32` or `17`).
    #[must_use]
    pub const fn coalition_count(self) -> usize {
        match self {
            Self::FullFactorial32 => 32,
            Self::LeaveOneAndTwoOut17 => 17,
        }
    }

    /// Returns the distinct coalition masks in strictly ascending mask order.
    #[must_use]
    pub fn masks(self) -> Vec<EngineAblationMask> {
        match self {
            Self::FullFactorial32 => (0_u8..32_u8)
                .filter_map(EngineAblationMask::from_bits)
                .collect(),
            Self::LeaveOneAndTwoOut17 => {
                let mut present = [false; FULL_COALITION_COUNT];
                present[EngineAblationMask::ALL_DISABLED.bits() as usize] = true;
                present[EngineAblationMask::ALL_ENABLED.bits() as usize] = true;
                for (&e_i, rest) in
                    std::iter::successors(AblationEngineId::ALL.split_first(), |(_, tail)| {
                        tail.split_first()
                    })
                {
                    let loo = EngineAblationMask::ALL_ENABLED.without(e_i);
                    present[loo.bits() as usize] = true;
                    for &e_j in rest {
                        let l2o = loo.without(e_j);
                        present[l2o.bits() as usize] = true;
                    }
                }
                let mut masks = Vec::with_capacity(17);
                for (bits, &flag) in present.iter().enumerate() {
                    if flag && let Some(mask) = EngineAblationMask::from_bits(bits as u8) {
                        masks.push(mask);
                    }
                }
                masks
            }
        }
    }
}

/// Caller-supplied execution policy for matched-stream ablation runs (`PSM-REQ-002`; no `Default`).
#[derive(Debug, Clone, PartialEq)]
pub struct AblationExecutionPolicy {
    /// Coalition design (`FullFactorial32` or `LeaveOneAndTwoOut17`).
    pub design_mode: AblationDesignMode,
    /// Rayon worker thread count (`0` uses ambient pool; `>= 1` builds a dedicated pool).
    pub rayon_threads: usize,
    /// Optional path-count override replacing `scenario.simulation.monte_carlo_paths`.
    pub override_paths: Option<u32>,
    /// Optional step ceiling for forward mode (must be `None` in Regime 2 conditioned mode).
    pub override_max_steps: Option<u64>,
    /// Optional 64-character lowercase hex SHA-256 digest of the governing policy file.
    pub policy_sha256: Option<String>,
    /// Parameters for the continuous `v1` DAA proxy used when Engine 1 is disabled.
    pub continuous_daa_policy: ContinuousDaaProxyPolicy,
    /// Per-step BTC, OTC, and USD conservation tolerance policy enforced on every coalition step.
    pub conservation_policy: ConservationTolerancePolicy,
    /// Explicit ceiling on total coalition-step evaluations (`paths * steps_per_path * coalitions`).
    pub max_total_step_evaluations: u64,
    /// Explicit ceiling on modeled live workspace memory in bytes before allocating worker slots.
    pub max_workspace_bytes: usize,
}

impl AblationExecutionPolicy {
    /// Computes the deterministic SHA-256 digest over all resolved numerical and budget policy
    /// fields (excluding `rayon_threads`, which does not affect numerical outputs).
    #[must_use]
    pub fn effective_policy_sha256(&self) -> String {
        let mut s = Sha256Stream::new();
        s.update(EFFECTIVE_POLICY_DIGEST_DOMAIN);
        let design_tag = match self.design_mode {
            AblationDesignMode::FullFactorial32 => 0_u8,
            AblationDesignMode::LeaveOneAndTwoOut17 => 1_u8,
        };
        s.update(&[design_tag]);
        stream_opt_u32(&mut s, self.override_paths);
        stream_opt_u64(&mut s, self.override_max_steps);
        stream_opt_str(&mut s, self.policy_sha256.as_deref());
        stream_f64(&mut s, self.continuous_daa_policy.adjustment_rate_per_day);
        stream_f64(&mut s, self.continuous_daa_policy.min_difficulty_factor);
        stream_f64(&mut s, self.conservation_policy.btc_abs_tol);
        stream_f64(&mut s, self.conservation_policy.btc_rel_tol);
        stream_f64(&mut s, self.conservation_policy.usd_abs_tol);
        stream_f64(&mut s, self.conservation_policy.usd_rel_tol);
        stream_u64(&mut s, self.max_total_step_evaluations);
        stream_u64(&mut s, self.max_workspace_bytes as u64);
        s.finalize_hex()
    }
}

/// Empirical preflight and boundary policy for [`execute_regime2_conditioned_ablation`].
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Regime2AblationBoundaryPolicy {
    /// Inclusive RFC 3339 UTC ex-ante calibration cutoff (`YYYY-MM-DDTHH:MM:SSZ`).
    pub max_calibration_cutoff_utc: String,
    /// Optional declared canonical experiment boundary enforced before execution.
    pub expected_experiment_boundary: Option<Regime2ExperimentBoundary>,
    /// Explicit maximum allowed substeps per 24-hour UTC day (`>= 1`).
    pub max_substeps_per_day: u32,
}

impl Regime2AblationBoundaryPolicy {
    /// Computes the deterministic SHA-256 digest over the calibration cutoff, substep limit, and
    /// framed optional experiment boundary (option tag plus all five boundary pins).
    #[must_use]
    pub fn effective_boundary_policy_sha256(&self) -> String {
        let mut s = Sha256Stream::new();
        s.update(EFFECTIVE_BOUNDARY_POLICY_DIGEST_DOMAIN);
        stream_str(&mut s, &self.max_calibration_cutoff_utc);
        stream_u32(&mut s, self.max_substeps_per_day);
        stream_opt_experiment_boundary(&mut s, self.expected_experiment_boundary.as_ref());
        s.finalize_hex()
    }
}

/// The nine trajectory-level outcome estimands evaluated across every coalition mask.
#[repr(u8)]
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub enum AblationEstimand {
    /// Indicator `1.0` iff `min_t (H_t / H_0) < sobol_critical_hashrate_fraction`.
    HashrateSurvivalExceedance = 0,
    /// Minimum active-to-initial hashrate ratio `min_t (H_t / H_0)`.
    MinActiveHashrateFraction = 1,
    /// Peak `epoch_blocks` window duration in seconds (completed windows and open elapsed clock).
    PeakEpochDurationSeconds = 2,
    /// Maximum closing log-price drawdown `max_t (peak_log_price - closing_log_price)`.
    MaxLogPriceDrawdown = 3,
    /// Terminal closing log BTC price.
    TerminalLogBtcPrice = 4,
    /// Cumulative step fee revenue in BTC.
    TotalFeeRevenueBtc = 5,
    /// Fraction of configured miner cohorts ending permanently insolvent.
    PermanentlyInsolventCohortFraction = 6,
    /// Fraction of configured corporate treasuries ending with zero equity (`0.0` if none).
    CorporateEquityWipeoutRate = 7,
    /// Maximum entity-level lower-bound HHI across step 0 and all post-step positive-hashrate states.
    PeakEntityHhiLb = 8,
}

impl AblationEstimand {
    /// All nine estimands in canonical ascending order.
    pub const ALL: [Self; ESTIMAND_COUNT] = [
        Self::HashrateSurvivalExceedance,
        Self::MinActiveHashrateFraction,
        Self::PeakEpochDurationSeconds,
        Self::MaxLogPriceDrawdown,
        Self::TerminalLogBtcPrice,
        Self::TotalFeeRevenueBtc,
        Self::PermanentlyInsolventCohortFraction,
        Self::CorporateEquityWipeoutRate,
        Self::PeakEntityHhiLb,
    ];

    /// Returns the zero-based index in `0..9`.
    #[must_use]
    pub const fn index(self) -> usize {
        self as usize
    }

    /// Returns the canonical snake-case identifier.
    #[must_use]
    pub const fn canonical_slug(self) -> &'static str {
        match self {
            Self::HashrateSurvivalExceedance => "hashrate_survival_exceedance",
            Self::MinActiveHashrateFraction => "min_active_hashrate_fraction",
            Self::PeakEpochDurationSeconds => "peak_epoch_duration_seconds",
            Self::MaxLogPriceDrawdown => "max_log_price_drawdown",
            Self::TerminalLogBtcPrice => "terminal_log_btc_price",
            Self::TotalFeeRevenueBtc => "total_fee_revenue_btc",
            Self::PermanentlyInsolventCohortFraction => "permanently_insolvent_cohort_fraction",
            Self::CorporateEquityWipeoutRate => "corporate_equity_wipeout_rate",
            Self::PeakEntityHhiLb => "peak_entity_hhi_lb",
        }
    }
}

/// Execution mode recorded on every [`MatchedStreamAblationReport`].
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub enum MatchedStreamAblationMode {
    /// Unconditional forward Stage 0 matched-stream ablation.
    ForwardUnconditional,
    /// Regime 2 AI/HPC-conditioned matched-stream ablation.
    Regime2Conditioned,
}

/// Typed errors emitted by matched-stream ablation preflight, execution, statistics, and seal checks.
#[non_exhaustive]
#[derive(Debug, Clone, PartialEq)]
pub enum AblationError {
    /// Caller-supplied ablation execution or boundary policy violated a precondition.
    InvalidExecutionPolicy {
        /// Diagnostic description.
        detail: String,
    },
    /// Scenario configuration failed replay or structural metadata checks.
    InvalidScenario {
        /// Diagnostic description.
        detail: String,
    },
    /// In-memory mutation was detected on a [`VerifiedScenario`].
    TamperedVerifiedScenario {
        /// Diagnostic description.
        detail: String,
    },
    /// Scenario-pinned calibration manifest digest disagreed with the loaded manifest digest.
    ScenarioManifestDigestMismatch {
        /// Expected digest from `scenario.simulation.dataset_manifest_sha256`.
        config_pinned_sha256: String,
        /// Actual loaded digest from `verified.dataset_manifest.manifest_sha256`.
        loaded_manifest_sha256: String,
    },
    /// Shared Regime 2 hindcast preflight guard rejected the scenario, schedule, or boundary.
    HindcastPreflight(HindcastError),
    /// Resolved path count was zero.
    ZeroPathsRequested,
    /// Resolved per-path step count was zero.
    ZeroStepsRequested,
    /// `paths * steps_per_path` overflowed or exceeded `scenario.simulation.max_mc_step_evaluations`.
    McStepBudgetExceeded {
        /// Requested per-coalition step evaluations (`u64::MAX` on overflow).
        requested_step_evaluations: u64,
        /// Configured ceiling.
        max_mc_step_evaluations: u64,
    },
    /// `paths * steps_per_path * coalitions` overflowed or exceeded `policy.max_total_step_evaluations`.
    TotalStepBudgetExceeded {
        /// Requested total coalition-step evaluations (`u64::MAX` on overflow).
        requested_step_evaluations: u64,
        /// Configured ceiling.
        max_total_step_evaluations: u64,
    },
    /// Modeled live workspace bytes overflowed `usize`, failed `Layout::array`, or exceeded budget.
    WorkMemoryBudgetExceeded {
        /// Diagnostic description.
        detail: String,
    },
    /// Construction of the dedicated Rayon thread pool failed.
    ThreadPoolBuild {
        /// Underlying Rayon error message.
        detail: String,
    },
    /// Runtime Stage 0 pathwise-identity check detected divergence between coalitions on a step.
    Stage0PathwiseDivergence {
        /// Zero-based path index.
        path_index: u64,
        /// Zero-based step index.
        step_index: u64,
        /// Raw 5-bit coalition mask that diverged from coalition `0`.
        coalition_mask: u8,
        /// Divergent Stage 0 field name.
        field: &'static str,
    },
    /// Lowest-index failing path returned a simulation error.
    PathSimulation {
        /// Zero-based path index.
        path_index: u64,
        /// Zero-based step index (`None` if initialization or day sampling failed before step).
        step_index: Option<u64>,
        /// Divergent or failing coalition mask (`None` if shared Stage 0 or path setup failed).
        coalition_mask: Option<u8>,
        /// Underlying simulation error.
        source: SimulationError,
    },
    /// Statistical reduction produced a non-finite value or invalid ordering.
    NonFiniteStatistic {
        /// Diagnostic description.
        detail: String,
    },
    /// Standalone Shapley computation received a non-finite coalition value.
    InvalidShapleyInput {
        /// Static description.
        detail: &'static str,
    },
    /// Report cryptographic seal verification failed.
    TamperedReport {
        /// Diagnostic description.
        detail: String,
    },
}

impl fmt::Display for AblationError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::InvalidExecutionPolicy { detail } => {
                write!(f, "Invalid ablation execution policy: {detail}.")
            }
            Self::InvalidScenario { detail } => {
                write!(f, "Invalid ablation scenario configuration: {detail}.")
            }
            Self::TamperedVerifiedScenario { detail } => {
                write!(f, "VerifiedScenario tamper check failed: {detail}.")
            }
            Self::ScenarioManifestDigestMismatch {
                config_pinned_sha256,
                loaded_manifest_sha256,
            } => write!(
                f,
                "Scenario manifest digest mismatch: config pinned `{config_pinned_sha256}`, loaded `{loaded_manifest_sha256}`."
            ),
            Self::HindcastPreflight(err) => write!(f, "Regime 2 ablation preflight failed: {err}"),
            Self::ZeroPathsRequested => {
                f.write_str("Ablation execution requires at least one path.")
            }
            Self::ZeroStepsRequested => {
                f.write_str("Ablation execution requires at least one step per path.")
            }
            Self::McStepBudgetExceeded {
                requested_step_evaluations,
                max_mc_step_evaluations,
            } => write!(
                f,
                "Per-coalition MC step evaluations ({requested_step_evaluations}) exceed max_mc_step_evaluations ({max_mc_step_evaluations})."
            ),
            Self::TotalStepBudgetExceeded {
                requested_step_evaluations,
                max_total_step_evaluations,
            } => write!(
                f,
                "Total ablation step evaluations ({requested_step_evaluations}) exceed max_total_step_evaluations ({max_total_step_evaluations})."
            ),
            Self::WorkMemoryBudgetExceeded { detail } => {
                write!(f, "Ablation workspace memory budget exceeded: {detail}.")
            }
            Self::ThreadPoolBuild { detail } => {
                write!(f, "Dedicated Rayon thread pool build failed: {detail}.")
            }
            Self::Stage0PathwiseDivergence {
                path_index,
                step_index,
                coalition_mask,
                field,
            } => write!(
                f,
                "Stage 0 pathwise divergence at path {path_index}, step {step_index}, mask {coalition_mask}: field `{field}` disagreed with baseline coalition."
            ),
            Self::PathSimulation {
                path_index,
                step_index,
                coalition_mask,
                source,
            } => {
                write!(f, "Ablation path {path_index} failed")?;
                if let Some(step) = step_index {
                    write!(f, " at step {step}")?;
                }
                if let Some(mask) = coalition_mask {
                    write!(f, " (mask {mask})")?;
                }
                write!(f, ": {source}")
            }
            Self::NonFiniteStatistic { detail } => {
                write!(f, "Non-finite ablation statistic: {detail}.")
            }
            Self::InvalidShapleyInput { detail } => {
                write!(f, "Invalid Shapley coalition input: {detail}.")
            }
            Self::TamperedReport { detail } => {
                write!(f, "Ablation report seal verification failed: {detail}.")
            }
        }
    }
}

impl std::error::Error for AblationError {
    fn source(&self) -> Option<&(dyn std::error::Error + 'static)> {
        match self {
            Self::HindcastPreflight(err) => Some(err),
            Self::PathSimulation { source, .. } => Some(source),
            _ => None,
        }
    }
}

/// Summary statistics for one outcome estimand under a single coalition mask.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct CoalitionEstimandSummary {
    /// Estimand identifier.
    pub estimand: AblationEstimand,
    /// Number of trajectories included (`>= 1`).
    pub sample_count: usize,
    /// Residual-corrected exponent-banded Shewchuk expansion sample mean.
    pub point_mean: f64,
    /// Rescaled sample standard error (`None` when `sample_count < 2`).
    pub standard_error: Option<f64>,
    /// Empirical Hyndman-Fan Type 7 quantiles at `[0.05, 0.50, 0.95]`.
    pub quantiles: [f64; 3],
}

/// Ensemble outcomes and worst conservation residuals for one coalition mask.
#[derive(Debug, Clone, PartialEq)]
pub struct CoalitionAblationSummary {
    /// 5-bit coalition mask.
    pub mask: EngineAblationMask,
    /// Canonical mask slug (`"none"`, `"all"`, or `+`-joined `"e1"`..`"e5"`).
    pub canonical_slug: String,
    /// Number of enabled coupling channels (`0..=5`).
    pub enabled_count: u32,
    /// Number of trajectories executed.
    pub paths_executed: u32,
    /// Number of steps executed per trajectory.
    pub steps_per_path: u64,
    /// Nine estimand summaries in [`AblationEstimand::ALL`] order.
    pub estimands: Vec<CoalitionEstimandSummary>,
    /// Worst BTC conservation residual across all paths and steps.
    pub max_btc_conservation_residual: f64,
    /// Worst OTC buffer conservation residual across all paths and steps.
    pub max_otc_conservation_residual: f64,
    /// Worst USD cash/debt conservation residual across all paths and steps.
    pub max_usd_conservation_residual: f64,
}

/// Leave-one-out marginal effect `v(N) - v(N \ {i})` for one engine.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct LeaveOneOutEffect {
    /// Ablated engine `i`.
    pub engine: AblationEngineId,
    /// Mask `N \ {i}`.
    pub ablated_mask: EngineAblationMask,
    /// Mean outcome under `N \ {i}`.
    pub ablated_mean: f64,
    /// Mean paired CRN marginal contribution `v_m(N) - v_m(N \ {i})`.
    pub marginal_contribution_mean: f64,
    /// Paired CRN standard error (`None` when `paths < 2`).
    pub marginal_contribution_se: Option<f64>,
}

/// Add-one-in marginal effect `v({i}) - v(0)` for one engine (full 32-coalition design only).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct AddOneEffect {
    /// Added engine `i`.
    pub engine: AblationEngineId,
    /// Singleton mask `{i}`.
    pub coalition_mask: EngineAblationMask,
    /// Mean outcome under `{i}`.
    pub coalition_mean: f64,
    /// Mean paired CRN marginal contribution `v_m({i}) - v_m(0)`.
    pub marginal_contribution_mean: f64,
    /// Paired CRN standard error (`None` when `paths < 2`).
    pub marginal_contribution_se: Option<f64>,
}

/// Pairwise leave-two-out effect and top-coalition interaction for `a < b`.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct PairwiseLeaveTwoOutEffect {
    /// First engine `a`.
    pub engine_a: AblationEngineId,
    /// Second engine `b` (`a < b`).
    pub engine_b: AblationEngineId,
    /// Mask `N \ {a, b}`.
    pub ablated_mask: EngineAblationMask,
    /// Mean outcome under `N \ {a, b}`.
    pub ablated_mean: f64,
    /// Mean paired CRN joint removal effect `v_m(N) - v_m(N \ {a, b})`.
    pub joint_removal_effect_mean: f64,
    /// Paired CRN standard error of joint removal (`None` when `paths < 2`).
    pub joint_removal_effect_se: Option<f64>,
    /// Mean paired CRN mixed difference `v_m(N) - v_m(N \ {a}) - v_m(N \ {b}) + v_m(N \ {a, b})`.
    pub top_coalition_interaction_mean: f64,
    /// Paired CRN standard error of top-coalition interaction (`None` when `paths < 2`).
    pub top_coalition_interaction_se: Option<f64>,
}

/// Exact 5-player Shapley main effect `phi_i` for one engine (full 32-coalition design only).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct ShapleyEngineEffect {
    /// Engine `i`.
    pub engine: AblationEngineId,
    /// Mean pathwise Shapley value `phi_{m,i}`.
    pub shapley_mean: f64,
    /// Paired CRN standard error across pathwise Shapley values (`None` when `paths < 2`).
    pub shapley_se: Option<f64>,
}

/// Exact Grabisch-Roubens 2-way Shapley interaction index `I_{ab}` for `a < b` (full 32-coalition design only).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct ShapleyPairwiseInteraction {
    /// First engine `a`.
    pub engine_a: AblationEngineId,
    /// Second engine `b` (`a < b`).
    pub engine_b: AblationEngineId,
    /// Mean pathwise Grabisch-Roubens 2-way interaction index `I_{m,ab}`.
    pub interaction_mean: f64,
    /// Paired CRN standard error across pathwise interaction indices (`None` when `paths < 2`).
    pub interaction_se: Option<f64>,
    /// Mean bottom-coalition mixed difference `v_m({a, b}) - v_m({a}) - v_m({b}) + v_m(0)`.
    pub bottom_coalition_interaction_mean: f64,
}

/// Complete game-theoretic contrast analysis for one outcome estimand.
#[derive(Debug, Clone, PartialEq)]
pub struct EstimandAblationAnalysis {
    /// Estimand analyzed.
    pub estimand: AblationEstimand,
    /// Mean outcome under `ALL_DISABLED` (`0`).
    pub all_disabled_mean: f64,
    /// Mean outcome under `ALL_ENABLED` (`31`).
    pub all_enabled_mean: f64,
    /// Mean total coupling effect `v_m(N) - v_m(0)`.
    pub total_coupling_effect_mean: f64,
    /// Paired CRN standard error of total coupling effect (`None` when `paths < 2`).
    pub total_coupling_effect_se: Option<f64>,
    /// Leave-one-out marginal contributions (5 entries in `E1..=E5` order).
    pub leave_one_out: Vec<LeaveOneOutEffect>,
    /// Non-additivity gap `(v(N) - v(0)) - sum_i (v(N) - v(N \ {i}))`.
    pub non_additivity_gap_loo: f64,
    /// Pairwise leave-two-out effects and top interactions (10 entries, `a < b`).
    pub pairwise_leave_two_out: Vec<PairwiseLeaveTwoOutEffect>,
    /// Add-one-in marginal contributions (`Some(5)` for `FullFactorial32`, `None` otherwise).
    pub add_one_in: Option<Vec<AddOneEffect>>,
    /// Non-additivity gap `(v(N) - v(0)) - sum_i (v({i}) - v(0))` (`FullFactorial32` only).
    pub non_additivity_gap_add_one: Option<f64>,
    /// Exact 5-player Shapley main effects (`Some(5)` for `FullFactorial32`, `None` otherwise).
    pub shapley_effects: Option<Vec<ShapleyEngineEffect>>,
    /// Efficiency residual `|sum_i phi_i - (v(N) - v(0))|` (`FullFactorial32` only).
    pub shapley_efficiency_residual: Option<f64>,
    /// Exact Grabisch-Roubens 2-way Shapley interaction indices (`Some(10)` for `FullFactorial32`).
    pub shapley_interactions: Option<Vec<ShapleyPairwiseInteraction>>,
}

/// Sealed output report of a matched-stream forward or Regime 2 conditioned ablation experiment.
///
/// # Non-guarantees
///
/// The private `seal_sha256` field prevents safe-Rust callers from reassigning the stored seal or
/// fabricating a report without executing the producer, and [`Self::verify_untampered`] detects
/// post-production in-process mutation. It does not authenticate an untrusted external artifact
/// without an independently trusted reference digest.
///
/// Direct external reassignment of `seal_sha256` is rejected at compile time:
///
/// ```compile_fail
/// use powsec_core::ablation::MatchedStreamAblationReport;
///
/// fn tamper(report: &mut MatchedStreamAblationReport) {
///     report.seal_sha256 = String::new();
/// }
/// ```
///
/// External struct construction / update syntax is also rejected because `seal_sha256` is private:
///
/// ```compile_fail
/// use powsec_core::ablation::MatchedStreamAblationReport;
///
/// fn forge(report: MatchedStreamAblationReport) -> MatchedStreamAblationReport {
///     MatchedStreamAblationReport {
///         rayon_threads_configured: 2,
///         ..report
///     }
/// }
/// ```
#[derive(Debug, Clone, PartialEq)]
pub struct MatchedStreamAblationReport {
    /// Forward unconditional or Regime 2 conditioned execution mode.
    pub mode: MatchedStreamAblationMode,
    /// Coalition design executed (`FullFactorial32` or `LeaveOneAndTwoOut17`).
    pub design_mode: AblationDesignMode,
    /// Complete `PSM-REQ-008` provenance metadata.
    pub provenance: RunProvenance,
    /// Canonical SHA-256 digest of all effective in-memory scenario parameters.
    pub effective_config_sha256: String,
    /// Deterministic SHA-256 digest of all numerical and budget policy fields.
    pub effective_policy_sha256: String,
    /// Optional path-count override applied from policy.
    pub override_paths_configured: Option<u32>,
    /// Optional step ceiling override applied from policy (always `None` in Regime 2 mode).
    pub override_max_steps_configured: Option<u64>,
    /// Empirical conditioning provenance (`Some` in Regime 2 mode, `None` in forward mode).
    pub conditioning_provenance: Option<HindcastConditioningProvenance>,
    /// Ex-ante calibration cutoff enforced (`Some` in Regime 2 mode, `None` in forward mode).
    pub boundary_cutoff_utc: Option<String>,
    /// Substeps-per-day ceiling enforced (`Some` in Regime 2 mode, `None` in forward mode).
    pub boundary_max_substeps_per_day: Option<u32>,
    /// Full Regime 2 boundary policy enforced (`Some` in Regime 2 mode, `None` in forward mode).
    pub regime2_boundary_policy: Option<Regime2AblationBoundaryPolicy>,
    /// Deterministic SHA-256 digest of `regime2_boundary_policy` (`Some` in Regime 2 mode).
    pub effective_boundary_policy_sha256: Option<String>,
    /// Continuous `v1` DAA proxy policy used whenever Engine 1 was disabled.
    pub continuous_daa_policy: ContinuousDaaProxyPolicy,
    /// Scenario identifier slug.
    pub scenario_id: String,
    /// Executed Monte Carlo trajectory count `M`.
    pub paths_executed: u32,
    /// Rayon worker threads requested (`0` = ambient pool; excluded from `seal_sha256`).
    pub rayon_threads_configured: usize,
    /// Executed steps per trajectory.
    pub steps_per_path: u64,
    /// Number of coalitions evaluated (`32` or `17`).
    pub coalitions_executed: usize,
    /// Total `(path, step)` pairs verified bit-identical in Stage 0 across all coalitions.
    pub verified_stage0_matched_steps: u64,
    /// Per-coalition summaries in ascending mask order.
    pub coalitions: Vec<CoalitionAblationSummary>,
    /// Game-theoretic contrast analyses in [`AblationEstimand::ALL`] order.
    pub analyses: Vec<EstimandAblationAnalysis>,
    /// Worst BTC conservation residual across all coalitions, paths, and steps.
    pub max_btc_conservation_residual: f64,
    /// Worst OTC buffer conservation residual across all coalitions, paths, and steps.
    pub max_otc_conservation_residual: f64,
    /// Worst USD cash/debt conservation residual across all coalitions, paths, and steps.
    pub max_usd_conservation_residual: f64,
    /// Private producer-computed streaming FIPS 180-4 SHA-256 report seal over every public field
    /// except `rayon_threads_configured` and `seal_sha256`.
    seal_sha256: String,
}

impl MatchedStreamAblationReport {
    /// Returns the producer-computed FIPS 180-4 SHA-256 report seal.
    #[must_use]
    pub fn seal_sha256(&self) -> &str {
        &self.seal_sha256
    }

    /// Computes the canonical `O(1)`-stack streaming SHA-256 digest over every public field
    /// except `rayon_threads_configured` and `seal_sha256` (normalizing `-0.0` to `+0.0`).
    #[must_use]
    pub fn canonical_report_digest(&self) -> String {
        let mut s = Sha256Stream::new();
        s.update(REPORT_SEAL_DIGEST_DOMAIN);
        let mode_tag = match self.mode {
            MatchedStreamAblationMode::ForwardUnconditional => 0_u8,
            MatchedStreamAblationMode::Regime2Conditioned => 1_u8,
        };
        let design_tag = match self.design_mode {
            AblationDesignMode::FullFactorial32 => 0_u8,
            AblationDesignMode::LeaveOneAndTwoOut17 => 1_u8,
        };
        s.update(&[mode_tag, design_tag]);

        // Provenance.
        stream_str(&mut s, &self.provenance.scenario_id);
        stream_str(&mut s, &self.provenance.config_sha256);
        stream_opt_str(&mut s, self.provenance.policy_sha256.as_deref());
        stream_str(&mut s, &self.provenance.schema_sha256);
        stream_str(&mut s, &self.provenance.schema_version);
        stream_str(&mut s, &self.provenance.dataset_manifest_path);
        stream_str(&mut s, &self.provenance.dataset_manifest_sha256);
        stream_str(&mut s, &self.provenance.seed_hex);
        stream_str(&mut s, &self.provenance.crate_version);
        stream_str(&mut s, &self.provenance.target_triple);

        stream_str(&mut s, &self.effective_config_sha256);
        stream_str(&mut s, &self.effective_policy_sha256);
        stream_opt_u32(&mut s, self.override_paths_configured);
        stream_opt_u64(&mut s, self.override_max_steps_configured);

        match &self.conditioning_provenance {
            None => s.update(&[0]),
            Some(cp) => {
                s.update(&[1]);
                stream_str(&mut s, &cp.origin_cutoff_utc);
                stream_str(&mut s, &cp.evaluation_manifest_path);
                stream_str(&mut s, &cp.evaluation_manifest_sha256);
                stream_str(&mut s, &cp.evaluation_table2_path);
                stream_str(&mut s, &cp.evaluation_table2_sha256);
                stream_str(&mut s, &cp.start_date_utc);
                stream_str(&mut s, &cp.end_date_utc);
                stream_u64(&mut s, cp.schedule_days as u64);
                stream_u64(&mut s, cp.open_equity_sessions as u64);
                stream_u64(&mut s, cp.closed_equity_days as u64);
                stream_str(&mut s, &cp.schedule_sha256);
            }
        }
        stream_opt_str(&mut s, self.boundary_cutoff_utc.as_deref());
        stream_opt_u32(&mut s, self.boundary_max_substeps_per_day);
        match &self.regime2_boundary_policy {
            None => s.update(&[0]),
            Some(bp) => {
                s.update(&[1]);
                stream_str(&mut s, &bp.max_calibration_cutoff_utc);
                stream_u32(&mut s, bp.max_substeps_per_day);
                stream_opt_experiment_boundary(&mut s, bp.expected_experiment_boundary.as_ref());
            }
        }
        stream_opt_str(&mut s, self.effective_boundary_policy_sha256.as_deref());
        stream_f64(&mut s, self.continuous_daa_policy.adjustment_rate_per_day);
        stream_f64(&mut s, self.continuous_daa_policy.min_difficulty_factor);

        stream_str(&mut s, &self.scenario_id);
        stream_u32(&mut s, self.paths_executed);
        stream_u64(&mut s, self.steps_per_path);
        stream_u64(&mut s, self.coalitions_executed as u64);
        stream_u64(&mut s, self.verified_stage0_matched_steps);

        stream_u64(&mut s, self.coalitions.len() as u64);
        for c in &self.coalitions {
            s.update(&[c.mask.bits()]);
            stream_str(&mut s, &c.canonical_slug);
            stream_u32(&mut s, c.enabled_count);
            stream_u32(&mut s, c.paths_executed);
            stream_u64(&mut s, c.steps_per_path);
            stream_u64(&mut s, c.estimands.len() as u64);
            for e in &c.estimands {
                s.update(&[e.estimand as u8]);
                stream_u64(&mut s, e.sample_count as u64);
                stream_f64(&mut s, e.point_mean);
                stream_opt_f64(&mut s, e.standard_error);
                for q in e.quantiles {
                    stream_f64(&mut s, q);
                }
            }
            stream_f64(&mut s, c.max_btc_conservation_residual);
            stream_f64(&mut s, c.max_otc_conservation_residual);
            stream_f64(&mut s, c.max_usd_conservation_residual);
        }

        stream_u64(&mut s, self.analyses.len() as u64);
        for a in &self.analyses {
            s.update(&[a.estimand as u8]);
            stream_f64(&mut s, a.all_disabled_mean);
            stream_f64(&mut s, a.all_enabled_mean);
            stream_f64(&mut s, a.total_coupling_effect_mean);
            stream_opt_f64(&mut s, a.total_coupling_effect_se);
            stream_u64(&mut s, a.leave_one_out.len() as u64);
            for l in &a.leave_one_out {
                s.update(&[l.engine as u8, l.ablated_mask.bits()]);
                stream_f64(&mut s, l.ablated_mean);
                stream_f64(&mut s, l.marginal_contribution_mean);
                stream_opt_f64(&mut s, l.marginal_contribution_se);
            }
            stream_f64(&mut s, a.non_additivity_gap_loo);
            stream_u64(&mut s, a.pairwise_leave_two_out.len() as u64);
            for p in &a.pairwise_leave_two_out {
                s.update(&[p.engine_a as u8, p.engine_b as u8, p.ablated_mask.bits()]);
                stream_f64(&mut s, p.ablated_mean);
                stream_f64(&mut s, p.joint_removal_effect_mean);
                stream_opt_f64(&mut s, p.joint_removal_effect_se);
                stream_f64(&mut s, p.top_coalition_interaction_mean);
                stream_opt_f64(&mut s, p.top_coalition_interaction_se);
            }
            match &a.add_one_in {
                None => s.update(&[0]),
                Some(items) => {
                    s.update(&[1]);
                    stream_u64(&mut s, items.len() as u64);
                    for item in items {
                        s.update(&[item.engine as u8, item.coalition_mask.bits()]);
                        stream_f64(&mut s, item.coalition_mean);
                        stream_f64(&mut s, item.marginal_contribution_mean);
                        stream_opt_f64(&mut s, item.marginal_contribution_se);
                    }
                }
            }
            stream_opt_f64(&mut s, a.non_additivity_gap_add_one);
            match &a.shapley_effects {
                None => s.update(&[0]),
                Some(items) => {
                    s.update(&[1]);
                    stream_u64(&mut s, items.len() as u64);
                    for item in items {
                        s.update(&[item.engine as u8]);
                        stream_f64(&mut s, item.shapley_mean);
                        stream_opt_f64(&mut s, item.shapley_se);
                    }
                }
            }
            stream_opt_f64(&mut s, a.shapley_efficiency_residual);
            match &a.shapley_interactions {
                None => s.update(&[0]),
                Some(items) => {
                    s.update(&[1]);
                    stream_u64(&mut s, items.len() as u64);
                    for item in items {
                        s.update(&[item.engine_a as u8, item.engine_b as u8]);
                        stream_f64(&mut s, item.interaction_mean);
                        stream_opt_f64(&mut s, item.interaction_se);
                        stream_f64(&mut s, item.bottom_coalition_interaction_mean);
                    }
                }
            }
        }

        stream_f64(&mut s, self.max_btc_conservation_residual);
        stream_f64(&mut s, self.max_otc_conservation_residual);
        stream_f64(&mut s, self.max_usd_conservation_residual);
        s.finalize_hex()
    }

    /// Recomputes [`Self::canonical_report_digest`] and verifies equality with the private
    /// producer seal `self.seal_sha256`.
    ///
    /// # Non-guarantees
    ///
    /// This check detects post-production in-process mutation of a live report instance. It does
    /// not authenticate an untrusted external artifact without an independently trusted reference
    /// digest.
    ///
    /// # Errors
    ///
    /// Returns [`AblationError::TamperedReport`] if the stored seal disagrees with the recomputed
    /// digest.
    pub fn verify_untampered(&self) -> Result<(), AblationError> {
        let recomputed = self.canonical_report_digest();
        if self.seal_sha256 != recomputed {
            return Err(AblationError::TamperedReport {
                detail: format!(
                    "seal mismatch: stored `{}`, recomputed `{recomputed}`",
                    self.seal_sha256
                ),
            });
        }
        Ok(())
    }
}

/// Computes 5-player Shapley main effects $\phi_i$ and symmetric Grabisch-Roubens 2-way Shapley
/// interaction indices $I_{ij}$ ($I_{ii} = 0$) from a complete 32-entry coalition value table
/// indexed by raw 5-bit mask `0..=31`.
///
/// Subset enumeration over all 32 coalitions is exact. Signed weighted coalition terms are
/// accumulated in a zero-heap-allocation `O(1)`-stack `4,352`-bit (`[u64; 68]`, base `2^-2148`)
/// exact fixed-point dyadic accumulator (`ExactWeightedSum68`) before dividing by `5! = 120`
/// (main effects) and `4! = 24` (2-way interactions) and rounding once to IEEE-754 binary64
/// (`RoundTiesToEven`).
///
/// # Errors
///
/// Returns [`AblationError::InvalidShapleyInput`] if any coalition value is non-finite, or
/// [`AblationError::NonFiniteStatistic`] if any final Shapley value or interaction overflows
/// finite `f64`.
pub fn compute_exact_shapley_5(
    coalition_values: &[f64; FULL_COALITION_COUNT],
) -> Result<([f64; ENGINE_COUNT], [[f64; ENGINE_COUNT]; ENGINE_COUNT]), AblationError> {
    for &v in coalition_values {
        if !v.is_finite() {
            return Err(AblationError::InvalidShapleyInput {
                detail: "all 32 coalition values must be finite",
            });
        }
    }

    // Integer weights |S|! * (4 - |S|)! for |S| in 0..=4 (sum over subsets = 5! = 120).
    const SHAPLEY_WEIGHTS: [f64; 5] = [24.0, 6.0, 4.0, 6.0, 24.0];
    // Integer weights |T|! * (3 - |T|)! for |T| in 0..=3 (sum over subsets = 4! = 24).
    const INTERACTION_WEIGHTS: [f64; 4] = [6.0, 2.0, 2.0, 6.0];

    let mut phi = [0.0_f64; ENGINE_COUNT];
    for (engine, phi_slot) in AblationEngineId::ALL.into_iter().zip(&mut phi) {
        let mut acc = ExactWeightedSum68::new();
        for (bits, &v_without) in coalition_values.iter().enumerate() {
            let mask = EngineAblationMask { bits: bits as u8 };
            if mask.contains(engine) {
                continue;
            }
            let s_card = mask.enabled_count() as usize;
            let w = SHAPLEY_WEIGHTS[s_card];
            acc.add_product(w, coalition_values[mask.with(engine).bits() as usize])
                .map_err(|detail| AblationError::NonFiniteStatistic {
                    detail: format!("Shapley main effect failed: {detail}"),
                })?;
            acc.add_product(-w, v_without)
                .map_err(|detail| AblationError::NonFiniteStatistic {
                    detail: format!("Shapley main effect failed: {detail}"),
                })?;
        }
        let raw = acc.finish_quotient(SHAPLEY_DENOM).map_err(|detail| {
            AblationError::NonFiniteStatistic {
                detail: format!("Shapley main effect failed: {detail}"),
            }
        })?;
        if !raw.is_finite() {
            return Err(AblationError::NonFiniteStatistic {
                detail: String::from("Shapley main effect overflowed finite f64"),
            });
        }
        *phi_slot = normalize_zero(raw);
    }

    let mut inter = [[0.0_f64; ENGINE_COUNT]; ENGINE_COUNT];
    for a in 0..ENGINE_COUNT {
        for b in (a + 1)..ENGINE_COUNT {
            let engine_a = AblationEngineId::ALL[a];
            let engine_b = AblationEngineId::ALL[b];
            let mut acc = ExactWeightedSum68::new();
            for (bits, &v_0) in coalition_values.iter().enumerate() {
                let mask = EngineAblationMask { bits: bits as u8 };
                if mask.contains(engine_a) || mask.contains(engine_b) {
                    continue;
                }
                let t_card = mask.enabled_count() as usize;
                let w = INTERACTION_WEIGHTS[t_card];
                acc.add_product(
                    w,
                    coalition_values[mask.with(engine_a).with(engine_b).bits() as usize],
                )
                .map_err(|detail| AblationError::NonFiniteStatistic {
                    detail: format!("Shapley interaction index failed: {detail}"),
                })?;
                acc.add_product(-w, coalition_values[mask.with(engine_a).bits() as usize])
                    .map_err(|detail| AblationError::NonFiniteStatistic {
                        detail: format!("Shapley interaction index failed: {detail}"),
                    })?;
                acc.add_product(-w, coalition_values[mask.with(engine_b).bits() as usize])
                    .map_err(|detail| AblationError::NonFiniteStatistic {
                        detail: format!("Shapley interaction index failed: {detail}"),
                    })?;
                acc.add_product(w, v_0)
                    .map_err(|detail| AblationError::NonFiniteStatistic {
                        detail: format!("Shapley interaction index failed: {detail}"),
                    })?;
            }
            let raw = acc.finish_quotient(INTERACTION_DENOM).map_err(|detail| {
                AblationError::NonFiniteStatistic {
                    detail: format!("Shapley interaction index failed: {detail}"),
                }
            })?;
            if !raw.is_finite() {
                return Err(AblationError::NonFiniteStatistic {
                    detail: String::from("Shapley interaction index overflowed finite f64"),
                });
            }
            let val = normalize_zero(raw);
            inter[a][b] = val;
            inter[b][a] = val;
        }
    }

    Ok((phi, inter))
}

/// Executes a matched-stream unconditional forward Stage 0 ablation across Engines 1-5
/// (`CONCEPT.md` §4.1 item 3, `PSM-REQ-002`, `PSM-REQ-008`).
///
/// # Guarantees
///
/// - Verifies `verified.verify_untampered()`, replay metadata, policy domains, MC and total step
///   budgets, and `Layout::array`-checked workspace bytes before allocating worker slots.
/// - Runs all coalitions inside each trajectory `m` in lockstep on the exact same
///   `(path, stage, step)` `ChaCha20Rng` keys, enforcing runtime `f64::to_bits()` equality of all
///   Stage 0 exogenous innovation fields across every active coalition on every step.
/// - Delegates `EngineAblationMask::ALL_ENABLED` directly to
///   [`crate::orchestrator::advance_coupled_step`] for bit-identical baseline parity and verifies
///   all 11 BTC/OTC/USD conservation identities on every coalition step.
/// - Executes trajectories in indexed Rayon slots and reduces in strictly ascending path order so
///   the returned report and `seal_sha256` are bit-identical across worker thread counts.
///
/// # Caller requirements
///
/// - Supply an untampered [`VerifiedScenario`] loaded from a validated scenario and pinned manifest.
/// - Supply a valid [`AblationExecutionPolicy`] with explicit `continuous_daa_policy`,
///   `conservation_policy`, `max_total_step_evaluations`, and `max_workspace_bytes`.
/// - `override_max_steps` must not be `Some(0)`.
///
/// # Errors
///
/// Returns [`AblationError`] on tampered scenario, invalid policy, zero paths/steps, budget or
/// workspace overflow, thread-pool construction error, Stage 0 divergence, lowest-index path
/// simulation error, or non-finite summary statistics.
///
/// # Cancellation and commit point
///
/// All dispatched Rayon worker tasks run to completion before inspecting slots in ascending path
/// order `0..paths`. Returns the lowest-index failing path's error with no partial report. Performs
/// zero filesystem I/O or global state mutation.
///
/// # Non-guarantees
///
/// Forward mode uses unconditional Stage 0 Merton innovations and does not enforce empirical
/// Regime 2 conditioning windows; use [`execute_regime2_conditioned_ablation`] for conditioned
/// historical experiments. `max_workspace_bytes` bounds the deterministic modeled live workspace
/// rather than OS allocator metadata or thread stack RSS.
///
/// # Examples
///
/// ```no_run
/// use std::path::Path;
/// use powsec_core::ablation::{
///     AblationDesignMode, AblationExecutionPolicy, ContinuousDaaProxyPolicy,
///     execute_matched_stream_ablation,
/// };
/// use powsec_core::dataset::DatasetVerificationPolicy;
/// use powsec_core::orchestrator::ConservationTolerancePolicy;
/// use powsec_core::scenario::{ScenarioLoaderPolicy, load_verified_scenario_file};
///
/// # fn main() -> Result<(), Box<dyn std::error::Error>> {
/// let loader = ScenarioLoaderPolicy {
///     schema_rel_path: String::from("configuration/scenario.schema.json"),
///     dataset_policy: DatasetVerificationPolicy {
///         max_json_depth: 16,
///         signaling_share_abs_tol: 1.0e-6,
///     },
/// };
/// let verified = load_verified_scenario_file(
///     Path::new("../../.."),
///     "configuration/baseline-bitcoin-2026.json",
///     &loader,
/// )?;
/// let policy = AblationExecutionPolicy {
///     design_mode: AblationDesignMode::LeaveOneAndTwoOut17,
///     rayon_threads: 1,
///     override_paths: Some(2),
///     override_max_steps: Some(4),
///     policy_sha256: None,
///     continuous_daa_policy: ContinuousDaaProxyPolicy {
///         adjustment_rate_per_day: 0.05,
///         min_difficulty_factor: 0.25,
///     },
///     conservation_policy: ConservationTolerancePolicy {
///         btc_abs_tol: 1.0e-9,
///         btc_rel_tol: 1.0e-12,
///         usd_abs_tol: 1.0e-4,
///         usd_rel_tol: 1.0e-12,
///     },
///     max_total_step_evaluations: 1_000_000,
///     max_workspace_bytes: 64 * 1024 * 1024,
/// };
/// let report = execute_matched_stream_ablation(&verified, &policy)?;
/// report.verify_untampered()?;
/// # Ok(())
/// # }
/// ```
pub fn execute_matched_stream_ablation(
    verified: &VerifiedScenario,
    policy: &AblationExecutionPolicy,
) -> Result<MatchedStreamAblationReport, AblationError> {
    verified
        .verify_untampered()
        .map_err(|detail| AblationError::TamperedVerifiedScenario { detail })?;
    verify_scenario_replay_metadata(&verified.config).map_err(AblationError::HindcastPreflight)?;
    validate_ablation_policy(policy, false)?;

    let scenario = &verified.config;
    let paths_u32 = policy
        .override_paths
        .unwrap_or(scenario.simulation.monte_carlo_paths);
    if paths_u32 == 0 {
        return Err(AblationError::ZeroPathsRequested);
    }
    let total_steps = scenario.simulation.total_steps;
    if total_steps == 0 {
        return Err(AblationError::ZeroStepsRequested);
    }
    let steps_per_path = match policy.override_max_steps {
        Some(0) => {
            return Err(AblationError::InvalidExecutionPolicy {
                detail: String::from("override_max_steps cannot be Some(0)"),
            });
        }
        Some(limit) => limit.min(total_steps),
        None => total_steps,
    };

    let masks = policy.design_mode.masks();
    check_step_budgets(scenario, paths_u32, steps_per_path, masks.len(), policy)?;
    preflight_workspace_bytes(scenario, paths_u32 as usize, masks.len(), None, policy)?;

    let slot_results =
        run_paths_parallel(paths_u32 as usize, policy.rayon_threads, |path_index| {
            run_forward_path_coalitions(scenario, &masks, path_index, steps_per_path, policy)
        })?;

    assemble_report(
        MatchedStreamAblationMode::ForwardUnconditional,
        verified,
        None,
        None,
        policy,
        &masks,
        paths_u32,
        steps_per_path,
        slot_results,
    )
}

/// Executes a matched-stream `M3` Regime 2 conditioned ablation across Engines 1-5 on an
/// ex-ante-calibrated scenario and SHA-256-verified empirical conditioning schedule
/// (`CONCEPT.md` §4.1 item 3, `PSM-REQ-002`, `PSM-REQ-008`).
///
/// # Guarantees
///
/// - Enforces the exact same preflight guards as [`crate::hindcast::execute_regime2_hindcast`]:
///   ex-ante calibration cutoff, manifest SHA-256 parity, untampered scenario verification,
///   replay metadata parity, origin-cutoff binding, distinct evaluation vintage, optional
///   experiment boundary, uniform step-grid alignment, and 24-hour Poisson jump-tail bound.
/// - Rejects `policy.override_max_steps.is_some()` so the verified conditioning schedule governs
///   the exact evaluation horizon.
/// - Samples `sample_conditioned_window_substeps` **once** per `(path, open_day)` and applies
///   each substep shock identically across all active coalitions, verifying runtime
///   `f64::to_bits()` Stage 0 equality on every `(path, step)`.
/// - Delegates `EngineAblationMask::ALL_ENABLED` directly to
///   [`crate::orchestrator::advance_coupled_precomputed_stage0_step_with_window_open`] and
///   [`crate::orchestrator::advance_coupled_closed_equity_step`] for bit-identical parity with
///   [`crate::hindcast::execute_regime2_hindcast`].
///
/// # Caller requirements
///
/// - Supply an untampered ex-ante [`VerifiedScenario`], a verified
///   [`VerifiedConditioningSchedule`], a [`Regime2AblationBoundaryPolicy`], and an
///   [`AblationExecutionPolicy`] with `override_max_steps == None`.
///
/// # Errors
///
/// Returns [`AblationError`] on any failed preflight guard, non-`None` `override_max_steps`,
/// invalid policy, budget or workspace overflow, thread-pool failure, Stage 0 divergence,
/// lowest-index path failure, or non-finite statistic.
///
/// # Cancellation and commit point
///
/// All dispatched Rayon worker tasks run to completion before inspecting slots in ascending path
/// order `0..paths`. Returns the lowest-index failing path's error with no partial report. Performs
/// zero filesystem I/O or global state mutation.
///
/// # Non-guarantees
///
/// Does not recompute daily/epoch/bin tables emitted by
/// [`crate::hindcast::execute_regime2_hindcast`]; emits coalition-level summaries and exact
/// matched-stream game-theoretic contrasts across the nine [`AblationEstimand`] functionals.
///
/// # Examples
///
/// ```no_run
/// use std::path::Path;
/// use powsec_core::ablation::{
///     AblationDesignMode, AblationExecutionPolicy, ContinuousDaaProxyPolicy,
///     Regime2AblationBoundaryPolicy, execute_regime2_conditioned_ablation,
/// };
/// use powsec_core::dataset::DatasetVerificationPolicy;
/// use powsec_core::hindcast::load_verified_regime2_conditioning_schedule;
/// use powsec_core::orchestrator::ConservationTolerancePolicy;
/// use powsec_core::scenario::{ScenarioLoaderPolicy, load_verified_scenario_file};
///
/// # fn main() -> Result<(), Box<dyn std::error::Error>> {
/// let repo = Path::new("../../..");
/// let ds = DatasetVerificationPolicy {
///     max_json_depth: 16,
///     signaling_share_abs_tol: 1.0e-6,
/// };
/// let loader = ScenarioLoaderPolicy {
///     schema_rel_path: String::from("configuration/scenario.schema.json"),
///     dataset_policy: ds.clone(),
/// };
/// let verified = load_verified_scenario_file(
///     repo,
///     "configuration/ex-ante-bitcoin-20260217.json",
///     &loader,
/// )?;
/// let schedule = load_verified_regime2_conditioning_schedule(
///     repo,
///     "data/empirical-m3-eval-20261206-r2-manifest.json",
///     &ds,
///     "2026-02-17T23:59:59Z",
///     "2026-12-06",
/// )?;
/// let boundary = Regime2AblationBoundaryPolicy {
///     max_calibration_cutoff_utc: String::from("2026-02-17T23:59:59Z"),
///     expected_experiment_boundary: None,
///     max_substeps_per_day: 24,
/// };
/// let policy = AblationExecutionPolicy {
///     design_mode: AblationDesignMode::LeaveOneAndTwoOut17,
///     rayon_threads: 1,
///     override_paths: Some(2),
///     override_max_steps: None,
///     policy_sha256: None,
///     continuous_daa_policy: ContinuousDaaProxyPolicy {
///         adjustment_rate_per_day: 0.05,
///         min_difficulty_factor: 0.25,
///     },
///     conservation_policy: ConservationTolerancePolicy {
///         btc_abs_tol: 1.0e-9,
///         btc_rel_tol: 1.0e-12,
///         usd_abs_tol: 1.0e-4,
///         usd_rel_tol: 1.0e-12,
///     },
///     max_total_step_evaluations: 1_000_000,
///     max_workspace_bytes: 64 * 1024 * 1024,
/// };
/// let report = execute_regime2_conditioned_ablation(&verified, &schedule, &boundary, &policy)?;
/// report.verify_untampered()?;
/// # Ok(())
/// # }
/// ```
pub fn execute_regime2_conditioned_ablation(
    verified: &VerifiedScenario,
    schedule: &VerifiedConditioningSchedule,
    boundary_policy: &Regime2AblationBoundaryPolicy,
    policy: &AblationExecutionPolicy,
) -> Result<MatchedStreamAblationReport, AblationError> {
    // 1. Strict pre-cutoff ex-ante empirical calibration boundary.
    verify_ex_ante_calibration_scenario(verified, &boundary_policy.max_calibration_cutoff_utc)
        .map_err(|e| AblationError::HindcastPreflight(HindcastError::ExAnteCalibration(e)))?;

    // 2. Calibration manifest SHA-256 parity.
    let config_pinned = &verified.config.simulation.dataset_manifest_sha256;
    let loaded_sha = &verified.dataset_manifest.manifest_sha256;
    if loaded_sha != config_pinned {
        return Err(AblationError::ScenarioManifestDigestMismatch {
            config_pinned_sha256: config_pinned.clone(),
            loaded_manifest_sha256: loaded_sha.clone(),
        });
    }

    // 3. Untampered VerifiedScenario and replay metadata checks.
    verified
        .verify_untampered()
        .map_err(|detail| AblationError::TamperedVerifiedScenario { detail })?;
    verify_scenario_replay_metadata(&verified.config).map_err(AblationError::HindcastPreflight)?;

    // 4. Origin cutoff, distinct evaluation vintage, and optional experiment boundary.
    if verified.dataset_manifest.cutoff_utc != schedule.origin_cutoff_utc() {
        return Err(AblationError::HindcastPreflight(
            HindcastError::InvalidConditioningSchedule {
                detail: format!(
                    "calibration manifest cutoff `{}` does not match conditioning schedule origin_cutoff_utc `{}`",
                    verified.dataset_manifest.cutoff_utc,
                    schedule.origin_cutoff_utc()
                ),
            },
        ));
    }
    if loaded_sha == schedule.evaluation_manifest_sha256() {
        return Err(AblationError::HindcastPreflight(
            HindcastError::InvalidConditioningSchedule {
                detail: String::from(
                    "evaluation manifest SHA-256 must differ from calibration manifest SHA-256",
                ),
            },
        ));
    }
    if let Some(boundary) = &boundary_policy.expected_experiment_boundary {
        verify_declared_experiment_boundary(
            verified,
            schedule,
            boundary,
            &boundary_policy.max_calibration_cutoff_utc,
        )
        .map_err(AblationError::HindcastPreflight)?;
    }

    // 5. Reject override_max_steps in Regime 2 mode and validate policy + grid + jump tail.
    validate_ablation_policy(policy, true)?;
    if boundary_policy.max_substeps_per_day == 0 {
        return Err(AblationError::InvalidExecutionPolicy {
            detail: String::from("boundary_policy.max_substeps_per_day must be >= 1"),
        });
    }
    let scenario = &verified.config;
    let steps_per_day = validate_step_grid_alignment(
        scenario,
        schedule.len(),
        boundary_policy.max_substeps_per_day,
    )
    .map_err(AblationError::HindcastPreflight)?;
    preflight_window_prior_jump_tail(scenario, schedule.slots())
        .map_err(AblationError::HindcastPreflight)?;

    let paths_u32 = policy
        .override_paths
        .unwrap_or(scenario.simulation.monte_carlo_paths);
    if paths_u32 == 0 {
        return Err(AblationError::ZeroPathsRequested);
    }
    let steps_per_path = (schedule.len() as u64)
        .checked_mul(u64::from(steps_per_day))
        .ok_or_else(|| AblationError::InvalidExecutionPolicy {
            detail: String::from("schedule_days * steps_per_day overflowed u64"),
        })?;
    if steps_per_path == 0 {
        return Err(AblationError::ZeroStepsRequested);
    }

    let masks = policy.design_mode.masks();
    check_step_budgets(scenario, paths_u32, steps_per_path, masks.len(), policy)?;
    preflight_workspace_bytes(
        scenario,
        paths_u32 as usize,
        masks.len(),
        Some(steps_per_day),
        policy,
    )?;

    let slots = schedule.slots();
    let slot_results =
        run_paths_parallel(paths_u32 as usize, policy.rayon_threads, |path_index| {
            run_regime2_path_coalitions(
                scenario,
                slots,
                steps_per_day,
                &masks,
                path_index,
                policy,
                boundary_policy.max_substeps_per_day,
            )
        })?;

    assemble_report(
        MatchedStreamAblationMode::Regime2Conditioned,
        verified,
        Some(schedule.provenance()),
        Some(boundary_policy),
        policy,
        &masks,
        paths_u32,
        steps_per_path,
        slot_results,
    )
}

// -----------------------------------------------------------------------------
// Validation, budget, and parallel dispatch helpers
// -----------------------------------------------------------------------------

fn validate_ablation_policy(
    policy: &AblationExecutionPolicy,
    regime2_mode: bool,
) -> Result<(), AblationError> {
    policy.continuous_daa_policy.validate()?;
    policy
        .conservation_policy
        .validate()
        .map_err(|_| AblationError::InvalidExecutionPolicy {
            detail: String::from("conservation_policy tolerances must be finite and >= 0.0"),
        })?;
    if regime2_mode && policy.override_max_steps.is_some() {
        return Err(AblationError::InvalidExecutionPolicy {
            detail: String::from(
                "override_max_steps must be None in Regime 2 conditioned ablation mode",
            ),
        });
    }
    if policy.override_max_steps == Some(0) {
        return Err(AblationError::InvalidExecutionPolicy {
            detail: String::from("override_max_steps cannot be Some(0)"),
        });
    }
    if policy.override_paths == Some(0) {
        return Err(AblationError::ZeroPathsRequested);
    }
    if let Some(sha) = &policy.policy_sha256
        && !is_lower_sha256_hex(sha)
    {
        return Err(AblationError::InvalidExecutionPolicy {
            detail: String::from("policy_sha256 must be 64 lowercase hexadecimal characters"),
        });
    }
    if policy.max_total_step_evaluations == 0 {
        return Err(AblationError::InvalidExecutionPolicy {
            detail: String::from("max_total_step_evaluations must be >= 1"),
        });
    }
    if policy.max_workspace_bytes == 0 {
        return Err(AblationError::InvalidExecutionPolicy {
            detail: String::from("max_workspace_bytes must be >= 1"),
        });
    }
    Ok(())
}

fn check_step_budgets(
    scenario: &ScenarioConfig,
    paths_u32: u32,
    steps_per_path: u64,
    coalition_count: usize,
    policy: &AblationExecutionPolicy,
) -> Result<(), AblationError> {
    let mc_evals = u64::from(paths_u32).checked_mul(steps_per_path);
    let max_mc = scenario.simulation.max_mc_step_evaluations;
    match mc_evals {
        None => {
            return Err(AblationError::McStepBudgetExceeded {
                requested_step_evaluations: u64::MAX,
                max_mc_step_evaluations: max_mc,
            });
        }
        Some(n) if n > max_mc => {
            return Err(AblationError::McStepBudgetExceeded {
                requested_step_evaluations: n,
                max_mc_step_evaluations: max_mc,
            });
        }
        Some(n) => {
            let total_evals = n.checked_mul(coalition_count as u64);
            match total_evals {
                None => {
                    return Err(AblationError::TotalStepBudgetExceeded {
                        requested_step_evaluations: u64::MAX,
                        max_total_step_evaluations: policy.max_total_step_evaluations,
                    });
                }
                Some(t) if t > policy.max_total_step_evaluations => {
                    return Err(AblationError::TotalStepBudgetExceeded {
                        requested_step_evaluations: t,
                        max_total_step_evaluations: policy.max_total_step_evaluations,
                    });
                }
                Some(_) => {}
            }
        }
    }
    Ok(())
}

fn layout_array_bytes<T>(count: usize, label: &str) -> Result<usize, AblationError> {
    Layout::array::<T>(count).map(|l| l.size()).map_err(|_| {
        AblationError::WorkMemoryBudgetExceeded {
            detail: format!("Layout::array overflow at {label} (count {count})"),
        }
    })
}

fn checked_add_bytes(a: usize, b: usize, label: &str) -> Result<usize, AblationError> {
    a.checked_add(b)
        .ok_or_else(|| AblationError::WorkMemoryBudgetExceeded {
            detail: format!("workspace byte estimate overflowed usize at {label}"),
        })
}

fn checked_mul_bytes(a: usize, b: usize, label: &str) -> Result<usize, AblationError> {
    a.checked_mul(b)
        .ok_or_else(|| AblationError::WorkMemoryBudgetExceeded {
            detail: format!("workspace byte estimate overflowed usize at {label}"),
        })
}

fn checked_next_pow2(n: usize, label: &str) -> Result<usize, AblationError> {
    n.max(1)
        .checked_next_power_of_two()
        .ok_or_else(|| AblationError::WorkMemoryBudgetExceeded {
            detail: format!("power-of-two capacity overflowed usize at {label} (len {n})"),
        })
}

fn vec_deque_ring_bytes<T>(len: usize, label: &str) -> Result<usize, AblationError> {
    if len == 0 {
        return Ok(0);
    }
    let plus_one = checked_add_bytes(len, 1, label)?;
    let cap = checked_next_pow2(plus_one, label)?;
    layout_array_bytes::<T>(cap, label)
}

fn estimate_ablation_workspace_bytes(
    scenario: &ScenarioConfig,
    paths_usize: usize,
    coalition_count: usize,
    steps_per_day: Option<u32>,
    policy: &AblationExecutionPolicy,
) -> Result<usize, AblationError> {
    let cohort_count = scenario.engine2_miners.cohorts.len();
    let pool_count = scenario.engine3_pool_governance.pools.len();
    let treasury_count = scenario
        .engine5_liquidity_cascade
        .corporate_treasuries
        .len();
    let sig_win = scenario
        .engine3_pool_governance
        .soft_fork_signaling
        .signaling_window_blocks as usize;

    let e5 = &scenario.engine5_liquidity_cascade;
    let dt_hours = scenario.simulation.time_step_hours;
    if !(dt_hours.is_finite() && dt_hours > 0.0)
        || !(e5.etf_momentum_window_days.is_finite() && e5.etf_momentum_window_days >= 0.0)
        || !(e5.realized_vol_window_days.is_finite() && e5.realized_vol_window_days >= 0.0)
    {
        return Err(AblationError::WorkMemoryBudgetExceeded {
            detail: String::from("invalid time step or Engine 5 lookback window"),
        });
    }
    let e5_lag_f = libm::floor(HOURS_PER_DAY * e5.etf_momentum_window_days / dt_hours);
    let e5_vol_f = libm::ceil(HOURS_PER_DAY * e5.realized_vol_window_days / dt_hours).max(1.0);
    let max_f64_elems = (isize::MAX as usize / core::mem::size_of::<f64>()) as f64;
    // Finite nonnegative windows and a positive finite divisor rule out NaN;
    // positive overflow is also caught by the storage limit.
    if e5_lag_f >= max_f64_elems || e5_vol_f >= max_f64_elems {
        return Err(AblationError::WorkMemoryBudgetExceeded {
            detail: String::from("Engine 5 history window exceeds addressable storage"),
        });
    }
    let e5_mom_cap = checked_add_bytes(e5_lag_f as usize, 3, "e5_mom_cap")?;
    let e5_vol_cap = checked_add_bytes(e5_vol_f as usize, 1, "e5_vol_cap")?;
    let e5_history_bytes = checked_add_bytes(
        vec_deque_ring_bytes::<f64>(e5_mom_cap, "e5_log_price_history")?,
        vec_deque_ring_bytes::<f64>(e5_vol_cap, "e5_squared_return_ring")?,
        "e5_history_bytes",
    )?;

    // Exact ring buffer allowance for Engine 3 signaling FIFO deque (power-of-two capacity).
    let fifo_ring_bytes = vec_deque_ring_bytes::<bool>(sig_win, "e3_fifo_bits")?;
    let e2_cohorts_bytes = checked_add_bytes(
        layout_array_bytes::<Engine2CohortStage3State>(cohort_count, "e2_stage3_cohorts")?,
        layout_array_bytes::<Engine2CohortSettlementState>(cohort_count, "e2_settlement_cohorts")?,
        "e2_cohorts_bytes",
    )?;
    let pool_shares_pair_bytes = checked_mul_bytes(
        layout_array_bytes::<f64>(pool_count, "pool_shares")?,
        2,
        "pool_shares_pair",
    )?;
    let initial_active_cohorts_bytes =
        layout_array_bytes::<f64>(cohort_count, "initial_active_cohorts")?;
    let e5_treasuries_bytes =
        layout_array_bytes::<CorporateTreasuryState>(treasury_count, "e5_treasuries")?;
    let meta_allowance = checked_add_bytes(
        512,
        checked_add_bytes(
            checked_mul_bytes(cohort_count, 64, "cohort_meta")?,
            checked_add_bytes(
                checked_mul_bytes(pool_count, 64, "pool_meta")?,
                checked_mul_bytes(treasury_count, 64, "treasury_meta")?,
                "pool_treasury_meta",
            )?,
            "all_entity_meta",
        )?,
        "meta_allowance",
    )?;

    let per_coalition_heap = checked_add_bytes(
        checked_add_bytes(
            checked_add_bytes(e2_cohorts_bytes, pool_shares_pair_bytes, "state_cp")?,
            checked_add_bytes(
                initial_active_cohorts_bytes,
                e5_treasuries_bytes,
                "state_init_treasuries",
            )?,
            "state_arrays",
        )?,
        checked_add_bytes(
            checked_add_bytes(fifo_ring_bytes, e5_history_bytes, "state_rings")?,
            meta_allowance,
            "state_rings_and_meta",
        )?,
        "per_coalition_heap",
    )?;

    // Trackers vector header + all per-coalition owned heap resident simultaneously.
    let per_worker_trackers = checked_add_bytes(
        layout_array_bytes::<CoalitionPathTracker>(coalition_count, "trackers")?,
        checked_mul_bytes(coalition_count, per_coalition_heap, "worker_coalition_heap")?,
        "per_worker_trackers",
    )?;

    // Per-worker transient single-step peak live while all coalition trackers remain resident.
    let max_blocks = scenario.simulation.max_blocks_per_step as usize;
    let epoch_blocks = scenario.engine1_daa.epoch_blocks.max(1) as usize;
    let stage4_transient = checked_add_bytes(
        checked_add_bytes(
            fifo_ring_bytes,
            layout_array_bytes::<bool>(max_blocks, "stage4_block_signals")?,
            "stage4_fifo_clone_and_signals",
        )?,
        checked_add_bytes(
            checked_add_bytes(
                layout_array_bytes::<bool>(pool_count, "stage4_signaling_pools")?,
                layout_array_bytes::<f64>(cohort_count, "stage4_active_cohorts")?,
                "stage4_pools_cohorts",
            )?,
            checked_mul_bytes(
                checked_add_bytes(cohort_count, pool_count, "stage4_entities")?,
                64,
                "stage4_conc_map",
            )?,
            "stage4_aux",
        )?,
        "stage4_transient",
    )?;

    // Bound actual geometric Vec::push growth capacity for EpochRetargetEvent, including
    // RawVec::MIN_NON_ZERO_CAP = 4 (160 B for 40-byte EpochRetargetEvent).
    let stage1_transient = stage1_retarget_bytes(max_blocks, epoch_blocks)?;

    let max_step_rng_words = scenario.simulation.max_step_rng_words as usize;
    let forward_jump_bound = checked_add_bytes(max_step_rng_words / 8, 1, "forward_jump_bound")?;
    let forward_jump_transient = checked_mul_bytes(forward_jump_bound, 32, "stage0_forward_jumps")?;
    let stage0_transient = match steps_per_day {
        None => forward_jump_transient,
        Some(k) => {
            let k_usize = k as usize;
            let per_k_bytes = checked_add_bytes(
                core::mem::size_of::<StepStageRng>(),
                8 * core::mem::size_of::<f64>(),
                "conditioned_per_k_scratch",
            )?;
            let substeps_bytes = checked_add_bytes(
                layout_array_bytes::<ConditionedSubstepShock>(k_usize, "conditioned_substeps")?,
                checked_mul_bytes(k_usize, per_k_bytes, "conditioned_k_scratch")?,
                "conditioned_substeps_total",
            )?;
            let max_jumps = checked_add_bytes(
                scenario.exogenous_factors.max_posterior_jump_count as usize,
                2,
                "posterior_jump_cap",
            )?;
            let jump_bytes = checked_mul_bytes(max_jumps, 32, "posterior_jump_tables")?;
            let conditioned_window_transient =
                checked_add_bytes(substeps_bytes, jump_bytes, "stage0_conditioned_transient")?;
            // Closed equity days still invoke the unconditional forward jump bridge.
            forward_jump_transient.max(conditioned_window_transient)
        }
    };

    let conservation_snapshot_bytes = checked_add_bytes(
        checked_mul_bytes(
            cohort_count,
            3 * core::mem::size_of::<f64>() + core::mem::size_of::<bool>(),
            "conservation_cohorts",
        )?,
        checked_mul_bytes(
            treasury_count,
            4 * core::mem::size_of::<f64>(),
            "conservation_corp",
        )?,
        "conservation_snapshot_bytes",
    )?;
    let step_outputs_bytes = checked_add_bytes(
        layout_array_bytes::<Engine2CohortStepOutput>(cohort_count, "out2_cohorts")?,
        checked_add_bytes(
            layout_array_bytes::<CorporateTreasuryStepOutput>(treasury_count, "out5_treasuries")?,
            layout_array_bytes::<MinerSettlementCohortOutput>(cohort_count, "out5_miners")?,
            "out5_vectors",
        )?,
        "step_outputs_bytes",
    )?;

    let per_path_retained = checked_mul_bytes(
        coalition_count,
        checked_add_bytes(
            layout_array_bytes::<f64>(ESTIMAND_COUNT, "estimands_per_coalition")?,
            3 * core::mem::size_of::<f64>(),
            "retained_per_coalition",
        )?,
        "per_path_retained",
    )?;

    let per_worker_transient = checked_add_bytes(
        checked_add_bytes(stage4_transient, stage1_transient, "transient_s4_s1")?,
        checked_add_bytes(
            stage0_transient,
            checked_add_bytes(
                conservation_snapshot_bytes,
                step_outputs_bytes,
                "transient_snap_out",
            )?,
            "transient_s0_snap_out",
        )?,
        "per_worker_transient",
    )?;

    let raw_workers = if policy.rayon_threads == 0 {
        rayon::current_num_threads().max(1)
    } else {
        policy.rayon_threads
    };
    let effective_workers = raw_workers.min(paths_usize.max(1));

    let slots_bytes = layout_array_bytes::<Option<Result<PathAblationResult, AblationError>>>(
        paths_usize,
        "slots",
    )?;
    let path_data_bytes = layout_array_bytes::<PathAblationResult>(paths_usize, "path_data")?;
    let total_retained = checked_mul_bytes(paths_usize, per_path_retained, "total_retained")?;

    // Phase A: parallel workers executing concurrently alongside the slots vector and all
    // completed PathAblationResult payloads retained inside slots (plus in-flight results).
    let per_worker_exec =
        checked_add_bytes(per_worker_trackers, per_worker_transient, "worker_live")?;
    let phase_a_peak = checked_add_bytes(
        checked_add_bytes(slots_bytes, total_retained, "phase_a_slots_and_retained")?,
        checked_mul_bytes(effective_workers, per_worker_exec, "all_workers_live")?,
        "phase_a_peak",
    )?;

    // Phase B: slot collection moving completed PathAblationResults into slot_results.
    let phase_b_peak = checked_add_bytes(
        slots_bytes,
        checked_add_bytes(path_data_bytes, total_retained, "phase_b_results")?,
        "phase_b_peak",
    )?;

    // Phase C: calling-thread reduction, quantile sorting, SE expansion scratch, optional Shapley
    // tables, and final report output.
    let samples_buf_bytes = layout_array_bytes::<f64>(paths_usize, "samples_buf")?;
    let diff_buf_bytes = layout_array_bytes::<f64>(paths_usize, "diff_buf")?;
    let quantile_sort_bytes = checked_mul_bytes(
        layout_array_bytes::<f64>(paths_usize, "quantile_sort_base")?,
        3,
        "quantile_sort_scratch",
    )?;
    let se_sq_cap = checked_add_bytes(checked_mul_bytes(3, paths_usize, "se_sq_3n")?, 2, "se_sq")?;
    let se_sum_cap =
        checked_add_bytes(checked_mul_bytes(2, paths_usize, "se_sum_2n")?, 2, "se_sum")?;
    let se_scratch_bytes = checked_add_bytes(
        layout_array_bytes::<f64>(se_sq_cap, "se_sq_exp")?,
        layout_array_bytes::<f64>(se_sum_cap, "se_sum_exp")?,
        "se_scratch_bytes",
    )?;
    let shapley_arrays_bytes = match policy.design_mode {
        AblationDesignMode::FullFactorial32 => layout_array_bytes::<(
            [f64; ENGINE_COUNT],
            [[f64; ENGINE_COUNT]; ENGINE_COUNT],
        )>(paths_usize, "pathwise_shapley_arrays")?,
        AblationDesignMode::LeaveOneAndTwoOut17 => 0,
    };
    let report_coalitions_bytes = checked_add_bytes(
        layout_array_bytes::<CoalitionAblationSummary>(coalition_count, "report_coalitions")?,
        checked_mul_bytes(
            coalition_count,
            checked_add_bytes(
                layout_array_bytes::<CoalitionEstimandSummary>(
                    ESTIMAND_COUNT,
                    "report_coalition_estimands",
                )?,
                32,
                "report_coalition_slug",
            )?,
            "report_coalitions_heap",
        )?,
        "report_coalitions_bytes",
    )?;
    let per_analysis_heap = checked_add_bytes(
        checked_add_bytes(
            layout_array_bytes::<LeaveOneOutEffect>(ENGINE_COUNT, "report_loo")?,
            layout_array_bytes::<PairwiseLeaveTwoOutEffect>(10, "report_l2o")?,
            "report_loo_l2o",
        )?,
        match policy.design_mode {
            AblationDesignMode::FullFactorial32 => checked_add_bytes(
                checked_add_bytes(
                    layout_array_bytes::<AddOneEffect>(ENGINE_COUNT, "report_add_one")?,
                    layout_array_bytes::<ShapleyEngineEffect>(ENGINE_COUNT, "report_shapley")?,
                    "report_add_shapley",
                )?,
                layout_array_bytes::<ShapleyPairwiseInteraction>(10, "report_shapley_inter")?,
                "report_full_analysis_heap",
            )?,
            AblationDesignMode::LeaveOneAndTwoOut17 => 0,
        },
        "per_analysis_heap",
    )?;
    let report_analyses_bytes = checked_add_bytes(
        layout_array_bytes::<EstimandAblationAnalysis>(ESTIMAND_COUNT, "report_analyses")?,
        checked_mul_bytes(ESTIMAND_COUNT, per_analysis_heap, "report_analyses_heap")?,
        "report_analyses_bytes",
    )?;
    let report_output_bytes = checked_add_bytes(
        report_coalitions_bytes,
        report_analyses_bytes,
        "report_output_bytes",
    )?;

    let phase_c_scratch = checked_add_bytes(
        checked_add_bytes(samples_buf_bytes, diff_buf_bytes, "phase_c_bufs")?,
        checked_add_bytes(
            checked_add_bytes(quantile_sort_bytes, se_scratch_bytes, "phase_c_q_se")?,
            checked_add_bytes(shapley_arrays_bytes, report_output_bytes, "phase_c_sh_out")?,
            "phase_c_rest",
        )?,
        "phase_c_scratch",
    )?;
    let phase_c_peak = checked_add_bytes(
        checked_add_bytes(path_data_bytes, total_retained, "phase_c_results")?,
        phase_c_scratch,
        "phase_c_peak",
    )?;

    Ok(phase_a_peak.max(phase_b_peak).max(phase_c_peak))
}

fn preflight_workspace_bytes(
    scenario: &ScenarioConfig,
    paths_usize: usize,
    coalition_count: usize,
    steps_per_day: Option<u32>,
    policy: &AblationExecutionPolicy,
) -> Result<(), AblationError> {
    let total_bytes = estimate_ablation_workspace_bytes(
        scenario,
        paths_usize,
        coalition_count,
        steps_per_day,
        policy,
    )?;
    if total_bytes > policy.max_workspace_bytes {
        return Err(AblationError::WorkMemoryBudgetExceeded {
            detail: format!(
                "estimated workspace bytes ({total_bytes}) exceed max_workspace_bytes ({})",
                policy.max_workspace_bytes
            ),
        });
    }
    Ok(())
}

fn try_reserve_vec<T>(cap: usize, label: &str) -> Result<Vec<T>, AblationError> {
    let mut v = Vec::new();
    v.try_reserve_exact(cap)
        .map_err(|err| AblationError::WorkMemoryBudgetExceeded {
            detail: format!("allocation failed for {label} (capacity {cap}): {err}"),
        })?;
    Ok(v)
}

fn run_paths_parallel<F>(
    paths_usize: usize,
    rayon_threads: usize,
    run_path: F,
) -> Result<Vec<PathAblationResult>, AblationError>
where
    F: Fn(u64) -> Result<PathAblationResult, AblationError> + Sync + Send,
{
    let mut slots: Vec<Option<Result<PathAblationResult, AblationError>>> =
        try_reserve_vec(paths_usize, "ablation path slots")?;
    slots.resize_with(paths_usize, || None);

    let mut execute = || {
        slots.par_iter_mut().enumerate().for_each(|(idx, slot)| {
            *slot = Some(run_path(idx as u64));
        });
    };

    if rayon_threads == 0 {
        execute();
    } else {
        let pool = rayon::ThreadPoolBuilder::new()
            .num_threads(rayon_threads)
            .build()
            .map_err(|err| AblationError::ThreadPoolBuild {
                detail: err.to_string(),
            })?;
        pool.install(execute);
    }

    let mut results = try_reserve_vec(paths_usize, "ablation path results")?;
    for (idx, slot) in slots.into_iter().enumerate() {
        let item = slot.ok_or(AblationError::PathSimulation {
            path_index: idx as u64,
            step_index: None,
            coalition_mask: None,
            source: SimulationError::InvalidExogenousState {
                detail: "parallel worker failed to populate result slot",
            },
        })?;
        results.push(item?);
    }
    Ok(results)
}

// -----------------------------------------------------------------------------
// Stage 0 pathwise fingerprint & per-coalition trajectory tracking
// -----------------------------------------------------------------------------

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
struct Stage0Fingerprint {
    exo_btc_log_return_bits: u64,
    ai_equity_log_return_bits: u64,
    opening_ai_equity_factor_bits: u64,
    closing_ai_equity_factor_bits: u64,
    jump_count: u64,
    cumulative_btc_log_jump_bits: u64,
    diffusive_btc_log_increment_bits: u64,
    intra_step_log_minimum_bits: u64,
    intra_step_relative_drawdown_bits: u64,
    rng_words_consumed: u128,
}

impl Stage0Fingerprint {
    fn from_output(out: &Stage0StepOutput) -> Self {
        Self {
            exo_btc_log_return_bits: out.exo_btc_log_return.to_bits(),
            ai_equity_log_return_bits: out.ai_equity_log_return.to_bits(),
            opening_ai_equity_factor_bits: out.opening_ai_equity_factor.to_bits(),
            closing_ai_equity_factor_bits: out.closing_ai_equity_factor.to_bits(),
            jump_count: out.jump_count,
            cumulative_btc_log_jump_bits: out.cumulative_btc_log_jump.to_bits(),
            diffusive_btc_log_increment_bits: out.diffusive_btc_log_increment.to_bits(),
            intra_step_log_minimum_bits: out.intra_step_log_minimum.to_bits(),
            intra_step_relative_drawdown_bits: out.intra_step_relative_drawdown.to_bits(),
            rng_words_consumed: out.rng_words_consumed,
        }
    }

    fn check_or_set_reference(
        self,
        reference: &mut Option<Self>,
        path_index: u64,
        step_index: u64,
        coalition_mask: u8,
    ) -> Result<(), AblationError> {
        if let Some(expected) = reference {
            expected.check_match(&self, path_index, step_index, coalition_mask)
        } else {
            *reference = Some(self);
            Ok(())
        }
    }

    fn check_match(
        &self,
        other: &Self,
        path_index: u64,
        step_index: u64,
        coalition_mask: u8,
    ) -> Result<(), AblationError> {
        let checks: [(&'static str, bool); 10] = [
            (
                "exo_btc_log_return",
                self.exo_btc_log_return_bits == other.exo_btc_log_return_bits,
            ),
            (
                "ai_equity_log_return",
                self.ai_equity_log_return_bits == other.ai_equity_log_return_bits,
            ),
            (
                "opening_ai_equity_factor",
                self.opening_ai_equity_factor_bits == other.opening_ai_equity_factor_bits,
            ),
            (
                "closing_ai_equity_factor",
                self.closing_ai_equity_factor_bits == other.closing_ai_equity_factor_bits,
            ),
            ("jump_count", self.jump_count == other.jump_count),
            (
                "cumulative_btc_log_jump",
                self.cumulative_btc_log_jump_bits == other.cumulative_btc_log_jump_bits,
            ),
            (
                "diffusive_btc_log_increment",
                self.diffusive_btc_log_increment_bits == other.diffusive_btc_log_increment_bits,
            ),
            (
                "intra_step_log_minimum",
                self.intra_step_log_minimum_bits == other.intra_step_log_minimum_bits,
            ),
            (
                "intra_step_relative_drawdown",
                self.intra_step_relative_drawdown_bits == other.intra_step_relative_drawdown_bits,
            ),
            (
                "rng_words_consumed",
                self.rng_words_consumed == other.rng_words_consumed,
            ),
        ];
        for (field, ok) in checks {
            if !ok {
                return Err(AblationError::Stage0PathwiseDivergence {
                    path_index,
                    step_index,
                    coalition_mask,
                    field,
                });
            }
        }
        Ok(())
    }
}

struct CoalitionPathTracker {
    mask: EngineAblationMask,
    state: CoupledPathState,
    initial_active_cohorts: Vec<f64>,
    static_pool_shares: Option<Vec<f64>>,
    min_active_ehs: f64,
    peak_epoch_sec: f64,
    peak_log_price: f64,
    max_log_drawdown: f64,
    total_fee_revenue_btc: f64,
    peak_entity_hhi_lb: f64,
    max_btc_res: f64,
    max_otc_res: f64,
    max_usd_res: f64,
    initial_active_ehs: f64,
}

fn active_pool_shares(routing: &Engine3RoutingState) -> Option<&[f64]> {
    routing
        .pool_shares
        .as_deref()
        .filter(|_| routing.active_fleet_hashrate_ehs > 0.0)
}

impl CoalitionPathTracker {
    fn init(
        scenario: &ScenarioConfig,
        mask: EngineAblationMask,
        path_index: u64,
    ) -> Result<Self, AblationError> {
        let map_err = |source| AblationError::PathSimulation {
            path_index,
            step_index: None,
            coalition_mask: Some(mask.bits()),
            source,
        };
        let mut state = CoupledPathState::from_scenario(scenario).map_err(map_err)?;
        let e3_enabled = mask.contains(AblationEngineId::Engine3CohortPoolRoutingAndFiltering);

        let mut initial_active_cohorts = try_reserve_vec(
            scenario.engine2_miners.cohorts.len(),
            "initial active cohorts",
        )?;
        for c in &scenario.engine2_miners.cohorts {
            initial_active_cohorts.push(c.initial_active_hashrate_ehs());
        }
        let initial_active_ehs = state.engine2_settlement.total_active_hashrate_ehs();

        let static_pool_shares = if e3_enabled {
            None
        } else {
            let static_routing = Engine3RoutingState::compute_from_active_hashrates(
                &scenario.engine2_miners,
                &scenario.engine3_pool_governance,
                &initial_active_cohorts,
                false,
            )
            .map_err(map_err)?;
            state.engine3_routing.pre_activation_filter_share = 0.0;
            state.engine3_routing.pool_shares = static_routing.pool_shares.clone();
            state.engine4.disallowed_inscriptions_purged = false;
            static_routing.pool_shares
        };

        let mut peak_entity_hhi_lb = 0.0_f64;
        if let Some(pool_shares) = active_pool_shares(&state.engine3_routing) {
            let conc = evaluate_entity_concentration(
                &scenario.engine2_miners,
                &scenario.engine3_pool_governance,
                &initial_active_cohorts,
                pool_shares,
            )
            .map_err(map_err)?;
            peak_entity_hhi_lb = peak_entity_hhi_lb.max(conc.hhi_entity_lb);
        }

        let peak_epoch_sec = state.engine1.epoch_elapsed_seconds;
        let peak_log_price = state.engine5.log_btc_price;
        Ok(Self {
            mask,
            state,
            initial_active_cohorts,
            static_pool_shares,
            initial_active_ehs,
            min_active_ehs: initial_active_ehs,
            peak_epoch_sec,
            peak_log_price,
            max_log_drawdown: 0.0,
            total_fee_revenue_btc: 0.0,
            peak_entity_hhi_lb,
            max_btc_res: 0.0,
            max_otc_res: 0.0,
            max_usd_res: 0.0,
        })
    }

    fn record_step_report(
        &mut self,
        scenario: &ScenarioConfig,
        report: &crate::orchestrator::CoupledStepReport,
        path_index: u64,
        step_index: u64,
    ) -> Result<(), AblationError> {
        let closing_log_price = report.stage5_engine5.closing_log_btc_price;
        self.peak_log_price = self.peak_log_price.max(closing_log_price);
        let close_dd = (self.peak_log_price - closing_log_price).max(0.0);
        self.max_log_drawdown = self.max_log_drawdown.max(close_dd);

        let committed_active = report.stage5_engine5.committed_active_fleet_hashrate_ehs;
        self.min_active_ehs = self.min_active_ehs.min(committed_active);

        for retarget in &report.stage1_engine1.retargets {
            self.peak_epoch_sec = self.peak_epoch_sec.max(retarget.realized_epoch_seconds);
        }
        self.peak_epoch_sec = self
            .peak_epoch_sec
            .max(self.state.engine1.epoch_elapsed_seconds);

        self.total_fee_revenue_btc += report.stage2_engine4.total_fee_revenue_btc;
        self.max_btc_res = self.max_btc_res.max(report.conservation.max_btc_residual());
        self.max_otc_res = self
            .max_otc_res
            .max(report.conservation.otc_buffer_residual);
        self.max_usd_res = self.max_usd_res.max(report.conservation.max_usd_residual());

        if let Some(pool_shares) = active_pool_shares(&self.state.engine3_routing) {
            let dynamic_cohorts;
            let cohorts_for_hhi: &[f64] = if self
                .mask
                .contains(AblationEngineId::Engine3CohortPoolRoutingAndFiltering)
            {
                dynamic_cohorts = self.state.engine2_settlement.active_hashrates_vec();
                &dynamic_cohorts
            } else {
                &self.initial_active_cohorts
            };
            let conc = evaluate_entity_concentration(
                &scenario.engine2_miners,
                &scenario.engine3_pool_governance,
                cohorts_for_hhi,
                pool_shares,
            )
            .map_err(|source| AblationError::PathSimulation {
                path_index,
                step_index: Some(step_index),
                coalition_mask: Some(self.mask.bits()),
                source,
            })?;
            self.peak_entity_hhi_lb = self.peak_entity_hhi_lb.max(conc.hhi_entity_lb);
        }
        Ok(())
    }

    fn finalize_estimands(&self, scenario: &ScenarioConfig) -> [f64; ESTIMAND_COUNT] {
        let min_active_fraction = self.min_active_ehs / self.initial_active_ehs;
        let hashrate_exceedance =
            if min_active_fraction < scenario.simulation.sobol_critical_hashrate_fraction {
                1.0
            } else {
                0.0
            };
        let cohort_count = scenario.engine2_miners.cohorts.len();
        let insolvent_count = self
            .state
            .engine2_settlement
            .cohorts
            .iter()
            .filter(|c| c.permanently_insolvent)
            .count();
        let insolvent_frac = insolvent_count as f64 / cohort_count as f64;
        let treasury_count = self.state.engine5.corporate_treasuries.len();
        let wipeout_rate = if treasury_count == 0 {
            0.0
        } else {
            let wiped = self
                .state
                .engine5
                .corporate_treasuries
                .iter()
                .filter(|t| t.corporate_equity_usd == 0.0)
                .count();
            wiped as f64 / treasury_count as f64
        };
        [
            hashrate_exceedance,
            min_active_fraction,
            self.peak_epoch_sec,
            self.max_log_drawdown,
            self.state.engine5.log_btc_price,
            self.total_fee_revenue_btc,
            insolvent_frac,
            wipeout_rate,
            self.peak_entity_hhi_lb,
        ]
    }
}

struct PathAblationResult {
    coalition_estimands: Vec<[f64; ESTIMAND_COUNT]>,
    coalition_max_btc_res: Vec<f64>,
    coalition_max_otc_res: Vec<f64>,
    coalition_max_usd_res: Vec<f64>,
}

// Execute a single ablated coupled step (never called when mask == ALL_ENABLED).
#[allow(clippy::too_many_arguments)]
fn advance_ablated_step<F>(
    scenario: &ScenarioConfig,
    tracker: &mut CoalitionPathTracker,
    path_index: u64,
    step_index: u64,
    policy: &AblationExecutionPolicy,
    run_stage0: F,
) -> Result<crate::orchestrator::CoupledStepReport, SimulationError>
where
    F: FnOnce(
        &crate::scenario::ExogenousFactorsConfig,
        &mut crate::stage0::Stage0State,
        f64,
        f64,
        f64,
    ) -> Result<Stage0StepOutput, SimulationError>,
{
    let state = &mut tracker.state;
    let mask = tracker.mask;
    policy.conservation_policy.validate()?;
    if step_index >= scenario.simulation.total_steps {
        return Err(SimulationError::InvalidStepDurationHours { step_hours: 0.0 });
    }
    let step_hours = if step_index + 1 == scenario.simulation.total_steps {
        scenario.simulation.final_step_hours
    } else {
        scenario.simulation.time_step_hours
    };
    let step_seconds = step_hours * SECONDS_PER_HOUR;

    let e1_on = mask.contains(AblationEngineId::Engine1DiscreteDaa);
    let e2_on = mask.contains(AblationEngineId::Engine2AiEquityAndCounterpartyBeta);
    let e3_on = mask.contains(AblationEngineId::Engine3CohortPoolRoutingAndFiltering);
    let e4_on = mask.contains(AblationEngineId::Engine4ElasticFeeEviction);
    let e5_on = mask.contains(AblationEngineId::Engine5DepthEvaporationAndCorporateGate);

    let opening_btc_price_usd = state.engine5.spot_btc_price_usd;
    let prev_exo_btc_price_usd = state.engine5.prev_exo_btc_price_usd;
    let opening_active_cohorts = state.engine2_settlement.active_hashrates_vec();
    let opening_active_total_ehs = state.engine2_settlement.total_active_hashrate_ehs();
    let opening_idle_solvent_ehs = state
        .engine2_settlement
        .total_idle_solvent_hashrate_ehs(&scenario.engine2_miners);
    let opening_soft_fork_active = if e3_on {
        state.engine3_signaling.soft_fork_active
    } else {
        false
    };
    let opening_filter_share = if e3_on {
        state.engine3_routing.pre_activation_filter_share
    } else {
        0.0
    };
    let snapshot = ConservationOpeningSnapshot::capture(state);

    let master_seed = &scenario.simulation.master_seed;
    let max_rng_words = scenario.simulation.max_step_rng_words;

    // Stage 0
    let out0 = run_stage0(
        &scenario.exogenous_factors,
        &mut state.stage0,
        opening_btc_price_usd,
        prev_exo_btc_price_usd,
        step_hours,
    )?;

    // Stage 1 (Engine 1)
    let mut rng_s1 = StepStageRng::new(
        master_seed,
        path_index,
        RngStageId::Stage1Engine1Daa,
        step_index,
        max_rng_words,
    );
    let out1 = if e1_on {
        advance_engine1_step(
            &scenario.engine1_daa,
            &mut state.engine1,
            opening_active_total_ehs,
            opening_idle_solvent_ehs,
            step_seconds,
            scenario.simulation.max_blocks_per_step,
            &mut rng_s1,
        )?
    } else {
        advance_engine1_continuous_daa_proxy_step(
            &scenario.engine1_daa,
            &mut state.engine1,
            opening_active_total_ehs,
            opening_idle_solvent_ehs,
            scenario.engine2_miners.initial_active_fleet_hashrate_ehs,
            policy.continuous_daa_policy.adjustment_rate_per_day,
            policy.continuous_daa_policy.min_difficulty_factor,
            step_seconds,
            scenario.simulation.max_blocks_per_step,
            &mut rng_s1,
        )?
    };

    // Stage 2 (Engine 4)
    let mut rng_s2 = StepStageRng::new(
        master_seed,
        path_index,
        RngStageId::Stage2Engine4Fees,
        step_index,
        max_rng_words,
    );
    let out2 = advance_engine4_step_with_ablation(
        &scenario.engine4_fee_thermostat,
        &mut state.engine4,
        out1.blocks_mined,
        opening_soft_fork_active,
        scenario
            .engine3_pool_governance
            .soft_fork_signaling
            .inscription_fee_loss_fraction,
        opening_filter_share,
        step_seconds,
        &mut rng_s2,
        e4_on,
    )?;

    // Stage 3 (Engine 2)
    let out3 = advance_engine2_step_with_ai_coupling(
        &scenario.engine2_miners,
        &scenario.engine1_daa,
        &mut state.engine2_stage3,
        &state.engine2_settlement,
        step_hours,
        out1.blocks_mined,
        state.engine1.equilibrium_hashrate_ehs,
        out2.total_fee_revenue_btc,
        state.engine4.expected_total_fee_btc_per_block,
        out0.exo_btc_price_usd,
        out0.non_overlapping_exo_btc_log_return,
        out0.closing_ai_equity_factor,
        out0.ai_equity_log_return,
        e2_on,
    )?;

    // Stage 4 (Engine 3) — still consumes K_{m,4,n} Bernoulli draws when Engine 3 is disabled.
    let mut rng_s4 = StepStageRng::new(
        master_seed,
        path_index,
        RngStageId::Stage4Engine3Governance,
        step_index,
        max_rng_words,
    );
    let stage4_cohorts: &[f64] = if e3_on || opening_active_total_ehs == 0.0 {
        &opening_active_cohorts
    } else {
        &tracker.initial_active_cohorts
    };
    let opening_pool_shares_ref = state.engine3_routing.pool_shares.as_deref();
    let out4 = advance_engine3_step(
        &scenario.engine2_miners,
        &scenario.engine3_pool_governance,
        &mut state.engine3_signaling,
        stage4_cohorts,
        opening_pool_shares_ref,
        out1.blocks_mined,
        state.engine4.expected_inscription_fee_btc_per_block,
        &mut rng_s4,
    )?;

    // Stage 5 (Engine 5)
    let mut rng_s5 = StepStageRng::new(
        master_seed,
        path_index,
        RngStageId::Stage5Engine5Cascade,
        step_index,
        max_rng_words,
    );
    let static_shares_ref = if e3_on {
        None
    } else {
        tracker.static_pool_shares.as_deref()
    };
    let out5 = advance_engine5_step_with_ablation(
        &scenario.engine5_liquidity_cascade,
        &scenario.engine2_miners,
        &scenario.engine3_pool_governance,
        scenario.exogenous_factors.btc_vol_annual,
        &mut state.engine5,
        &state.engine2_stage3,
        &out3,
        &mut state.engine2_settlement,
        out4.closing_soft_fork_active,
        &mut state.engine3_routing,
        step_index,
        step_hours,
        out0.exo_btc_price_usd,
        out0.non_overlapping_exo_btc_log_return,
        out0.intra_step_relative_drawdown,
        &mut rng_s5,
        e5_on,
        static_shares_ref,
    )?;

    let conservation = snapshot.compute_and_verify(
        scenario,
        state,
        &out1,
        &out2,
        &out3,
        &out5,
        &policy.conservation_policy,
    )?;

    Ok(crate::orchestrator::CoupledStepReport {
        path_index,
        step_index,
        step_hours,
        stage0: out0,
        stage1_engine1: out1,
        stage2_engine4: out2,
        stage3_engine2: out3,
        stage4_engine3: out4,
        stage5_engine5: out5,
        conservation,
    })
}

fn run_forward_path_coalitions(
    scenario: &ScenarioConfig,
    masks: &[EngineAblationMask],
    path_index: u64,
    steps_per_path: u64,
    policy: &AblationExecutionPolicy,
) -> Result<PathAblationResult, AblationError> {
    let mut trackers = try_reserve_vec(masks.len(), "forward coalition trackers")?;
    for &mask in masks {
        trackers.push(CoalitionPathTracker::init(scenario, mask, path_index)?);
    }

    let master_seed = &scenario.simulation.master_seed;
    let max_rng_words = scenario.simulation.max_step_rng_words;

    for step_index in 0..steps_per_path {
        let mut ref_fp: Option<Stage0Fingerprint> = None;
        for tracker in &mut trackers {
            let report = if tracker.mask == EngineAblationMask::ALL_ENABLED {
                advance_coupled_step(
                    scenario,
                    &mut tracker.state,
                    path_index,
                    step_index,
                    &policy.conservation_policy,
                )
            } else {
                advance_ablated_step(
                    scenario,
                    tracker,
                    path_index,
                    step_index,
                    policy,
                    |cfg, s0, open_btc, prev_exo, dt_h| {
                        let mut rng_s0 = StepStageRng::new(
                            master_seed,
                            path_index,
                            RngStageId::Stage0Exogenous,
                            step_index,
                            max_rng_words,
                        );
                        advance_stage0_step(cfg, s0, open_btc, prev_exo, dt_h, &mut rng_s0)
                    },
                )
            }
            .map_err(|source| AblationError::PathSimulation {
                path_index,
                step_index: Some(step_index),
                coalition_mask: Some(tracker.mask.bits()),
                source,
            })?;

            Stage0Fingerprint::from_output(&report.stage0).check_or_set_reference(
                &mut ref_fp,
                path_index,
                step_index,
                tracker.mask.bits(),
            )?;
            tracker.record_step_report(scenario, &report, path_index, step_index)?;
        }
    }

    finalize_path_trackers(scenario, &trackers)
}

fn conditioned_window_error(
    source: SimulationError,
    path_index: u64,
    day_start_step: u64,
) -> AblationError {
    let exact_step = match &source {
        SimulationError::StepRngWordBudgetExceeded { step_index, .. } => *step_index,
        SimulationError::PosteriorJumpTruncationExceeded { step_index, .. } => *step_index,
        _ => day_start_step,
    };
    AblationError::PathSimulation {
        path_index,
        step_index: Some(exact_step),
        coalition_mask: None,
        source,
    }
}

fn validate_conditioned_shock(
    shock: &ConditionedSubstepShock,
    scenario: &ScenarioConfig,
    path_index: u64,
    step_index: u64,
    dt_h: f64,
) -> Result<(), SimulationError> {
    let max_rng_words = scenario.simulation.max_step_rng_words;
    if !(dt_h > 0.0 && dt_h <= HOURS_PER_DAY) {
        return Err(SimulationError::InvalidStepDurationHours { step_hours: dt_h });
    }
    if shock.master_seed() != scenario.simulation.master_seed
        || !shock.matches_exogenous_config(&scenario.exogenous_factors)
        || shock.path_index() != path_index
        || shock.step_index() != step_index
        || shock.step_hours() != dt_h
    {
        return Err(SimulationError::InvalidExogenousState {
            detail: "precomputed shock identity mismatch in ablation runner",
        });
    }
    if shock.rng_words_consumed() > u128::from(max_rng_words) {
        return Err(SimulationError::StepRngWordBudgetExceeded {
            path_index,
            stage: StageId::Stage0Exogenous,
            step_index,
            words_consumed: shock.rng_words_consumed(),
            max_step_rng_words: max_rng_words,
        });
    }
    Ok(())
}

fn run_regime2_path_coalitions(
    scenario: &ScenarioConfig,
    schedule: &[DailyAiConditioningSlot],
    steps_per_day: u32,
    masks: &[EngineAblationMask],
    path_index: u64,
    policy: &AblationExecutionPolicy,
    max_substeps_per_day: u32,
) -> Result<PathAblationResult, AblationError> {
    let mut trackers = try_reserve_vec(masks.len(), "regime2 coalition trackers")?;
    for &mask in masks {
        trackers.push(CoalitionPathTracker::init(scenario, mask, path_index)?);
    }

    let step_hours = scenario.simulation.time_step_hours;
    let k_u64 = u64::from(steps_per_day);
    let k_usize = steps_per_day as usize;
    let master_seed = scenario.simulation.master_seed;
    let max_rng_words = scenario.simulation.max_step_rng_words;

    for (day_idx, slot) in schedule.iter().enumerate() {
        let day_start_step = (day_idx as u64) * k_u64;
        if slot.ai_market_open {
            let observed_y = slot
                .observed_ai_log_return
                .ok_or(AblationError::PathSimulation {
                    path_index,
                    step_index: Some(day_start_step),
                    coalition_mask: None,
                    source: SimulationError::InvalidExogenousState {
                        detail: "open equity session missing observed_ai_log_return",
                    },
                })?;
            let window_opening_ai_factor = trackers[0].state.stage0.ai_equity_factor;
            let (shocks, _posterior) = sample_conditioned_window_substeps(
                &scenario.exogenous_factors,
                &master_seed,
                path_index,
                day_start_step,
                steps_per_day,
                step_hours,
                observed_y,
                ConditionedWindowSamplingPolicy {
                    max_substeps_in_window: max_substeps_per_day,
                    max_step_rng_words: max_rng_words,
                },
            )
            .map_err(|source| conditioned_window_error(source, path_index, day_start_step))?;

            for (h, shock) in shocks.iter().enumerate().take(k_usize) {
                let step_index = day_start_step + (h as u64);
                let mut ref_fp: Option<Stage0Fingerprint> = None;
                for tracker in &mut trackers {
                    let report = if tracker.mask == EngineAblationMask::ALL_ENABLED {
                        advance_coupled_precomputed_stage0_step_with_window_open(
                            scenario,
                            &mut tracker.state,
                            path_index,
                            step_index,
                            shock,
                            Some(window_opening_ai_factor),
                            &policy.conservation_policy,
                        )
                    } else {
                        advance_ablated_step(
                            scenario,
                            tracker,
                            path_index,
                            step_index,
                            policy,
                            |_, s0, open_btc, prev_exo, dt_h| {
                                validate_conditioned_shock(
                                    shock, scenario, path_index, step_index, dt_h,
                                )?;
                                shock.apply_to_marks_with_window_open(
                                    s0,
                                    open_btc,
                                    prev_exo,
                                    Some(window_opening_ai_factor),
                                )
                            },
                        )
                    }
                    .map_err(|source| AblationError::PathSimulation {
                        path_index,
                        step_index: Some(step_index),
                        coalition_mask: Some(tracker.mask.bits()),
                        source,
                    })?;

                    Stage0Fingerprint::from_output(&report.stage0).check_or_set_reference(
                        &mut ref_fp,
                        path_index,
                        step_index,
                        tracker.mask.bits(),
                    )?;
                    tracker.record_step_report(scenario, &report, path_index, step_index)?;
                }
            }
        } else {
            for h in 0..k_usize {
                let step_index = day_start_step + (h as u64);
                let mut ref_fp: Option<Stage0Fingerprint> = None;
                for tracker in &mut trackers {
                    let report = if tracker.mask == EngineAblationMask::ALL_ENABLED {
                        advance_coupled_closed_equity_step(
                            scenario,
                            &mut tracker.state,
                            path_index,
                            step_index,
                            &policy.conservation_policy,
                        )
                    } else {
                        advance_ablated_step(
                            scenario,
                            tracker,
                            path_index,
                            step_index,
                            policy,
                            |cfg, s0, open_btc, prev_exo, dt_h| {
                                let mut rng_s0 = StepStageRng::new(
                                    &master_seed,
                                    path_index,
                                    RngStageId::Stage0Exogenous,
                                    step_index,
                                    max_rng_words,
                                );
                                advance_stage0_closed_equity_step(
                                    cfg,
                                    s0,
                                    open_btc,
                                    prev_exo,
                                    dt_h,
                                    &mut rng_s0,
                                )
                            },
                        )
                    }
                    .map_err(|source| AblationError::PathSimulation {
                        path_index,
                        step_index: Some(step_index),
                        coalition_mask: Some(tracker.mask.bits()),
                        source,
                    })?;

                    Stage0Fingerprint::from_output(&report.stage0).check_or_set_reference(
                        &mut ref_fp,
                        path_index,
                        step_index,
                        tracker.mask.bits(),
                    )?;
                    tracker.record_step_report(scenario, &report, path_index, step_index)?;
                }
            }
        }
    }

    finalize_path_trackers(scenario, &trackers)
}

fn finalize_path_trackers(
    scenario: &ScenarioConfig,
    trackers: &[CoalitionPathTracker],
) -> Result<PathAblationResult, AblationError> {
    let mut coalition_estimands = try_reserve_vec(trackers.len(), "coalition estimands")?;
    let mut coalition_max_btc_res = try_reserve_vec(trackers.len(), "coalition btc residuals")?;
    let mut coalition_max_otc_res = try_reserve_vec(trackers.len(), "coalition otc residuals")?;
    let mut coalition_max_usd_res = try_reserve_vec(trackers.len(), "coalition usd residuals")?;
    for t in trackers {
        let est = t.finalize_estimands(scenario);
        for &v in &est {
            if !v.is_finite() {
                return Err(AblationError::NonFiniteStatistic {
                    detail: format!(
                        "non-finite estimand produced for coalition mask {}",
                        t.mask.bits()
                    ),
                });
            }
        }
        coalition_estimands.push(est);
        coalition_max_btc_res.push(t.max_btc_res);
        coalition_max_otc_res.push(t.max_otc_res);
        coalition_max_usd_res.push(t.max_usd_res);
    }
    Ok(PathAblationResult {
        coalition_estimands,
        coalition_max_btc_res,
        coalition_max_otc_res,
        coalition_max_usd_res,
    })
}

// -----------------------------------------------------------------------------
// Reduction, statistics, game-theoretic contrasts, and report assembly
// -----------------------------------------------------------------------------

fn normalize_zero(v: f64) -> f64 {
    if v == 0.0 { 0.0 } else { v }
}

fn mean_and_se(samples: &[f64], context: &str) -> Result<(f64, Option<f64>), AblationError> {
    if samples.is_empty() {
        return Err(AblationError::NonFiniteStatistic {
            detail: format!("empty sample slice for {context}"),
        });
    }
    for &x in samples {
        if !x.is_finite() {
            return Err(AblationError::NonFiniteStatistic {
                detail: format!("non-finite sample for {context}"),
            });
        }
    }
    let mean = exact_banded_mean(samples).map_err(|_| AblationError::NonFiniteStatistic {
        detail: format!("mean computation failed for {context}"),
    })?;
    let se = rescaled_sample_standard_error(samples, mean, context)?;
    Ok((normalize_zero(mean), se))
}

fn stage1_retarget_bytes(max_blocks: usize, epoch_blocks: usize) -> Result<usize, AblationError> {
    let raw_retarget_cap = checked_add_bytes(max_blocks / epoch_blocks, 1, "retarget_cap")?.max(4);
    let retarget_cap = raw_retarget_cap
        .checked_next_power_of_two()
        .ok_or_else(|| AblationError::WorkMemoryBudgetExceeded {
            detail: String::from("retarget_cap power-of-two overflow"),
        })?;
    layout_array_bytes::<EpochRetargetEvent>(retarget_cap, "stage1_retargets")
}

fn exact_two_term_diff(a: f64, b: f64, context: &str) -> Result<f64, AblationError> {
    let raw = exact_weighted_quotient(&[(1.0, a), (-1.0, b)], 1.0).map_err(|detail| {
        AblationError::NonFiniteStatistic {
            detail: format!("difference failed for {context}: {detail}"),
        }
    })?;
    if !raw.is_finite() {
        return Err(AblationError::NonFiniteStatistic {
            detail: format!("difference overflowed finite f64 for {context}"),
        });
    }
    Ok(normalize_zero(raw))
}

fn exact_four_term_mixed_diff(
    v_ab: f64,
    v_a: f64,
    v_b: f64,
    v_0: f64,
    context: &str,
) -> Result<f64, AblationError> {
    let raw = exact_weighted_quotient(&[(1.0, v_ab), (-1.0, v_a), (-1.0, v_b), (1.0, v_0)], 1.0)
        .map_err(|detail| AblationError::NonFiniteStatistic {
            detail: format!("mixed difference failed for {context}: {detail}"),
        })?;
    if !raw.is_finite() {
        return Err(AblationError::NonFiniteStatistic {
            detail: format!("mixed difference overflowed finite f64 for {context}"),
        });
    }
    Ok(normalize_zero(raw))
}

fn exact_gap_from_total_and_terms(
    total: f64,
    terms: &[f64],
    context: &str,
) -> Result<f64, AblationError> {
    let mut acc = ExactWeightedSum68::new();
    acc.add_product(1.0, total)
        .map_err(|detail| AblationError::NonFiniteStatistic {
            detail: format!("gap failed for {context}: {detail}"),
        })?;
    for &t in terms {
        acc.add_product(-1.0, t)
            .map_err(|detail| AblationError::NonFiniteStatistic {
                detail: format!("gap failed for {context}: {detail}"),
            })?;
    }
    let raw = acc
        .finish_quotient(1.0)
        .map_err(|detail| AblationError::NonFiniteStatistic {
            detail: format!("gap failed for {context}: {detail}"),
        })?;
    if !raw.is_finite() {
        return Err(AblationError::NonFiniteStatistic {
            detail: format!("gap overflowed finite f64 for {context}"),
        });
    }
    Ok(normalize_zero(raw))
}

fn standard_error_shift(max_abs_x: f64) -> i32 {
    if (1.0e-150..=1.0e150).contains(&max_abs_x) {
        0
    } else {
        -libm::ilogb(max_abs_x)
    }
}

fn deviation_magnitude(x: f64, mean: f64) -> f64 {
    let (hi, lo) = two_sum(x, -mean);
    libm::fabs(hi) + libm::fabs(lo)
}

fn rescaled_sample_standard_error(
    samples: &[f64],
    mean: f64,
    context: &str,
) -> Result<Option<f64>, AblationError> {
    let n = samples.len();
    if n < 2 {
        return Ok(None);
    }
    let mut max_abs_x = 0.0_f64;
    for &x in samples {
        if !x.is_finite() {
            return Err(AblationError::NonFiniteStatistic {
                detail: format!("non-finite sample for {context}"),
            });
        }
        max_abs_x = max_abs_x.max(libm::fabs(x));
    }
    if max_abs_x == 0.0 {
        return Ok(Some(0.0));
    }

    // Prescale uniformly by an exact power of two whenever magnitudes approach overflow/underflow.
    let shift = standard_error_shift(max_abs_x);
    let eff_mean = if shift == 0 {
        mean
    } else {
        let mut scaled = try_reserve_vec(n, "se scaled samples")?;
        for &x in samples {
            scaled.push(libm::scalbn(x, shift));
        }
        exact_banded_mean(&scaled).map_err(|_| AblationError::NonFiniteStatistic {
            detail: format!("scaled mean computation failed for {context}"),
        })?
    };

    let mut max_abs_dev = 0.0_f64;
    for &x in samples {
        let sx = if shift == 0 {
            x
        } else {
            libm::scalbn(x, shift)
        };
        let dev = deviation_magnitude(sx, eff_mean);
        if !dev.is_finite() {
            return Err(AblationError::NonFiniteStatistic {
                detail: format!("deviation overflowed for {context}"),
            });
        }
        max_abs_dev = max_abs_dev.max(dev);
    }
    if max_abs_dev == 0.0 {
        return Ok(Some(0.0));
    }

    // Compensated two-pass centered variance: accumulate S2 = sum r_i^2 and S1 = sum r_i
    // using error-free two_sum deviations and two_prod_fma squares, then subtract S1^2 / n.
    // Pre-reserve exact upper bounds (up to 3 grows/sample for S2, 2 for S1) so grow_expansion
    // never triggers infallible reallocation.
    let sq_cap = checked_add_bytes(checked_mul_bytes(3, n, "se sq 3n")?, 2, "se sq cap")?;
    let sum_cap = checked_add_bytes(checked_mul_bytes(2, n, "se sum 2n")?, 2, "se sum cap")?;
    let mut sq_exp = try_reserve_vec(sq_cap, "se sq expansion")?;
    let mut sum_exp = try_reserve_vec(sum_cap, "se sum expansion")?;
    for &x in samples {
        let sx = if shift == 0 {
            x
        } else {
            libm::scalbn(x, shift)
        };
        let (u, v) = two_sum(sx, -eff_mean);
        let r_hi = u / max_abs_dev;
        let r_lo = v / max_abs_dev;
        let (r2_hi, r2_lo) = two_prod_fma(r_hi, r_hi);
        grow_expansion(&mut sq_exp, r2_hi);
        grow_expansion(&mut sq_exp, r2_lo);
        grow_expansion(&mut sq_exp, 2.0 * r_hi * r_lo);
        grow_expansion(&mut sum_exp, r_hi);
        grow_expansion(&mut sum_exp, r_lo);
    }
    compress_expansion(&mut sq_exp);
    compress_expansion(&mut sum_exp);
    let s2 = round_compressed_expansion(&mut sq_exp);
    let s1 = round_compressed_expansion(&mut sum_exp);
    let m_f = n as f64;
    let s_centered = (s2 - (s1 * s1) / m_f).max(0.0);
    let denom = m_f * (m_f - 1.0);
    // Shrink by sqrt(s_centered / (n*(n-1))) BEFORE undoing the power-of-two prescale so values
    // near f64::MAX never overflow transiently.
    let shrunk = max_abs_dev * libm::sqrt(s_centered / denom);
    let se = if shift == 0 {
        shrunk
    } else {
        libm::scalbn(shrunk, -shift)
    };
    if !se.is_finite() {
        return Err(AblationError::NonFiniteStatistic {
            detail: format!("standard error overflowed for {context}"),
        });
    }
    Ok(Some(normalize_zero(se)))
}

#[allow(clippy::too_many_arguments)]
fn assemble_report(
    mode: MatchedStreamAblationMode,
    verified: &VerifiedScenario,
    conditioning_provenance: Option<HindcastConditioningProvenance>,
    boundary_policy: Option<&Regime2AblationBoundaryPolicy>,
    policy: &AblationExecutionPolicy,
    masks: &[EngineAblationMask],
    paths_u32: u32,
    steps_per_path: u64,
    slot_results: Vec<PathAblationResult>,
) -> Result<MatchedStreamAblationReport, AblationError> {
    let paths_usize = paths_u32 as usize;
    let c_count = masks.len();
    let mut mask_to_pos = [None; FULL_COALITION_COUNT];
    for (pos, &mask) in masks.iter().enumerate() {
        mask_to_pos[mask.bits() as usize] = Some(pos);
    }
    let pos_of = |mask: EngineAblationMask| -> Result<usize, AblationError> {
        mask_to_pos[mask.bits() as usize].ok_or_else(|| AblationError::InvalidExecutionPolicy {
            detail: format!(
                "design mode missing required coalition mask {}",
                mask.bits()
            ),
        })
    };

    let mut samples_buf: Vec<f64> = try_reserve_vec(paths_usize, "ablation samples buffer")?;
    let mut diff_buf: Vec<f64> = try_reserve_vec(paths_usize, "ablation diff buffer")?;
    let mut coalitions = try_reserve_vec(c_count, "coalition summaries")?;
    let mut global_max_btc_res = 0.0_f64;
    let mut global_max_otc_res = 0.0_f64;
    let mut global_max_usd_res = 0.0_f64;

    for (c_pos, &mask) in masks.iter().enumerate() {
        let mut max_btc_res = 0.0_f64;
        let mut max_otc_res = 0.0_f64;
        let mut max_usd_res = 0.0_f64;
        for path_res in &slot_results {
            max_btc_res = max_btc_res.max(path_res.coalition_max_btc_res[c_pos]);
            max_otc_res = max_otc_res.max(path_res.coalition_max_otc_res[c_pos]);
            max_usd_res = max_usd_res.max(path_res.coalition_max_usd_res[c_pos]);
        }
        global_max_btc_res = global_max_btc_res.max(max_btc_res);
        global_max_otc_res = global_max_otc_res.max(max_otc_res);
        global_max_usd_res = global_max_usd_res.max(max_usd_res);

        let mut estimand_summaries = Vec::with_capacity(ESTIMAND_COUNT);
        for estimand in AblationEstimand::ALL {
            samples_buf.clear();
            let e_idx = estimand.index();
            for path_res in &slot_results {
                samples_buf.push(path_res.coalition_estimands[c_pos][e_idx]);
            }
            let ens = EnsembleSummary::from_samples(&samples_buf, estimand.canonical_slug())
                .map_err(AblationError::HindcastPreflight)?;
            let se = rescaled_sample_standard_error(
                &samples_buf,
                ens.point_mean,
                estimand.canonical_slug(),
            )?;
            estimand_summaries.push(CoalitionEstimandSummary {
                estimand,
                sample_count: ens.sample_count,
                point_mean: ens.point_mean,
                standard_error: se,
                quantiles: ens.quantiles,
            });
        }
        coalitions.push(CoalitionAblationSummary {
            mask,
            canonical_slug: mask.canonical_slug(),
            enabled_count: mask.enabled_count(),
            paths_executed: paths_u32,
            steps_per_path,
            estimands: estimand_summaries,
            max_btc_conservation_residual: max_btc_res,
            max_otc_conservation_residual: max_otc_res,
            max_usd_conservation_residual: max_usd_res,
        });
    }

    let pos_zero = pos_of(EngineAblationMask::ALL_DISABLED)?;
    let pos_all = pos_of(EngineAblationMask::ALL_ENABLED)?;
    let full_design = policy.design_mode == AblationDesignMode::FullFactorial32;

    let mut analyses = Vec::with_capacity(ESTIMAND_COUNT);
    for estimand in AblationEstimand::ALL {
        let e_idx = estimand.index();
        let all_disabled_mean = coalitions[pos_zero].estimands[e_idx].point_mean;
        let all_enabled_mean = coalitions[pos_all].estimands[e_idx].point_mean;

        diff_buf.clear();
        for path_res in &slot_results {
            diff_buf.push(exact_two_term_diff(
                path_res.coalition_estimands[pos_all][e_idx],
                path_res.coalition_estimands[pos_zero][e_idx],
                "total_coupling_effect",
            )?);
        }
        let (total_coupling_effect_mean, total_coupling_effect_se) =
            mean_and_se(&diff_buf, "total_coupling_effect")?;

        let mut leave_one_out = Vec::with_capacity(ENGINE_COUNT);
        let mut loo_marginals = [0.0_f64; ENGINE_COUNT];
        for (idx, engine) in AblationEngineId::ALL.into_iter().enumerate() {
            let ablated_mask = EngineAblationMask::ALL_ENABLED.without(engine);
            let pos_loo = pos_of(ablated_mask)?;
            let ablated_mean = coalitions[pos_loo].estimands[e_idx].point_mean;
            diff_buf.clear();
            for path_res in &slot_results {
                diff_buf.push(exact_two_term_diff(
                    path_res.coalition_estimands[pos_all][e_idx],
                    path_res.coalition_estimands[pos_loo][e_idx],
                    "leave_one_out",
                )?);
            }
            let (marginal_mean, marginal_se) = mean_and_se(&diff_buf, "leave_one_out")?;
            loo_marginals[idx] = marginal_mean;
            leave_one_out.push(LeaveOneOutEffect {
                engine,
                ablated_mask,
                ablated_mean,
                marginal_contribution_mean: marginal_mean,
                marginal_contribution_se: marginal_se,
            });
        }
        let non_additivity_gap_loo = exact_gap_from_total_and_terms(
            total_coupling_effect_mean,
            &loo_marginals,
            "non_additivity_gap_loo",
        )?;

        let mut pairwise_leave_two_out = Vec::with_capacity(10);
        for a_idx in 0..ENGINE_COUNT {
            for b_idx in (a_idx + 1)..ENGINE_COUNT {
                let engine_a = AblationEngineId::ALL[a_idx];
                let engine_b = AblationEngineId::ALL[b_idx];
                let mask_a = EngineAblationMask::ALL_ENABLED.without(engine_a);
                let mask_b = EngineAblationMask::ALL_ENABLED.without(engine_b);
                let ablated_mask = mask_a.without(engine_b);
                let pos_a = pos_of(mask_a)?;
                let pos_b = pos_of(mask_b)?;
                let pos_ab = pos_of(ablated_mask)?;
                let ablated_mean = coalitions[pos_ab].estimands[e_idx].point_mean;

                diff_buf.clear();
                for path_res in &slot_results {
                    diff_buf.push(exact_two_term_diff(
                        path_res.coalition_estimands[pos_all][e_idx],
                        path_res.coalition_estimands[pos_ab][e_idx],
                        "joint_removal",
                    )?);
                }
                let (joint_mean, joint_se) = mean_and_se(&diff_buf, "joint_removal")?;

                diff_buf.clear();
                for path_res in &slot_results {
                    let v_all = path_res.coalition_estimands[pos_all][e_idx];
                    let v_a = path_res.coalition_estimands[pos_a][e_idx];
                    let v_b = path_res.coalition_estimands[pos_b][e_idx];
                    let v_ab = path_res.coalition_estimands[pos_ab][e_idx];
                    diff_buf.push(exact_four_term_mixed_diff(
                        v_all,
                        v_a,
                        v_b,
                        v_ab,
                        "top_coalition_interaction",
                    )?);
                }
                let (top_inter_mean, top_inter_se) =
                    mean_and_se(&diff_buf, "top_coalition_interaction")?;

                pairwise_leave_two_out.push(PairwiseLeaveTwoOutEffect {
                    engine_a,
                    engine_b,
                    ablated_mask,
                    ablated_mean,
                    joint_removal_effect_mean: joint_mean,
                    joint_removal_effect_se: joint_se,
                    top_coalition_interaction_mean: top_inter_mean,
                    top_coalition_interaction_se: top_inter_se,
                });
            }
        }

        let (
            add_one_in,
            non_additivity_gap_add_one,
            shapley_effects,
            shapley_efficiency_residual,
            shapley_interactions,
        ) = if full_design {
            let mut add_one_vec = Vec::with_capacity(ENGINE_COUNT);
            let mut add_one_marginals = [0.0_f64; ENGINE_COUNT];
            for (idx, engine) in AblationEngineId::ALL.into_iter().enumerate() {
                let c_mask = EngineAblationMask::ALL_DISABLED.with(engine);
                let pos_c = pos_of(c_mask)?;
                let coalition_mean = coalitions[pos_c].estimands[e_idx].point_mean;
                diff_buf.clear();
                for path_res in &slot_results {
                    diff_buf.push(exact_two_term_diff(
                        path_res.coalition_estimands[pos_c][e_idx],
                        path_res.coalition_estimands[pos_zero][e_idx],
                        "add_one_in",
                    )?);
                }
                let (marginal_mean, marginal_se) = mean_and_se(&diff_buf, "add_one_in")?;
                add_one_marginals[idx] = marginal_mean;
                add_one_vec.push(AddOneEffect {
                    engine,
                    coalition_mask: c_mask,
                    coalition_mean,
                    marginal_contribution_mean: marginal_mean,
                    marginal_contribution_se: marginal_se,
                });
            }
            let add_one_gap = exact_gap_from_total_and_terms(
                total_coupling_effect_mean,
                &add_one_marginals,
                "non_additivity_gap_add_one",
            )?;

            // Compute pathwise Shapley main effects and Grabisch-Roubens 2-way interactions.
            let mut path_phis = try_reserve_vec(paths_usize, "pathwise shapley phi")?;
            let mut path_inters = try_reserve_vec(paths_usize, "pathwise shapley inter")?;
            for path_res in &slot_results {
                let mut table = [0.0_f64; FULL_COALITION_COUNT];
                for (bits, slot) in table.iter_mut().enumerate() {
                    let Some(m) = EngineAblationMask::from_bits(bits as u8) else {
                        return Err(AblationError::InvalidExecutionPolicy {
                            detail: String::from("internal coalition mask index out of bounds"),
                        });
                    };
                    let p = pos_of(m)?;
                    *slot = path_res.coalition_estimands[p][e_idx];
                }
                let (phi, inter) = compute_exact_shapley_5(&table)?;
                path_phis.push(phi);
                path_inters.push(inter);
            }

            let mut shapley_vec = Vec::with_capacity(ENGINE_COUNT);
            let mut phi_means = [0.0_f64; ENGINE_COUNT];
            for (idx, engine) in AblationEngineId::ALL.into_iter().enumerate() {
                samples_buf.clear();
                for phi in &path_phis {
                    samples_buf.push(phi[idx]);
                }
                let (shapley_mean, shapley_se) = mean_and_se(&samples_buf, "shapley_mean")?;
                phi_means[idx] = shapley_mean;
                shapley_vec.push(ShapleyEngineEffect {
                    engine,
                    shapley_mean,
                    shapley_se,
                });
            }
            let efficiency_res = libm::fabs(exact_gap_from_total_and_terms(
                total_coupling_effect_mean,
                &phi_means,
                "shapley_efficiency_residual",
            )?);

            let mut inter_vec = Vec::with_capacity(10);
            for a_idx in 0..ENGINE_COUNT {
                for b_idx in (a_idx + 1)..ENGINE_COUNT {
                    let engine_a = AblationEngineId::ALL[a_idx];
                    let engine_b = AblationEngineId::ALL[b_idx];
                    samples_buf.clear();
                    for inter in &path_inters {
                        samples_buf.push(inter[a_idx][b_idx]);
                    }
                    let (interaction_mean, interaction_se) =
                        mean_and_se(&samples_buf, "shapley_interaction")?;

                    let pos_a = pos_of(EngineAblationMask::ALL_DISABLED.with(engine_a))?;
                    let pos_b = pos_of(EngineAblationMask::ALL_DISABLED.with(engine_b))?;
                    let pos_ab = pos_of(
                        EngineAblationMask::ALL_DISABLED
                            .with(engine_a)
                            .with(engine_b),
                    )?;
                    diff_buf.clear();
                    for path_res in &slot_results {
                        let v_ab = path_res.coalition_estimands[pos_ab][e_idx];
                        let v_a = path_res.coalition_estimands[pos_a][e_idx];
                        let v_b = path_res.coalition_estimands[pos_b][e_idx];
                        let v_0 = path_res.coalition_estimands[pos_zero][e_idx];
                        diff_buf.push(exact_four_term_mixed_diff(
                            v_ab,
                            v_a,
                            v_b,
                            v_0,
                            "bottom_coalition_interaction",
                        )?);
                    }
                    let (bottom_mean, _) = mean_and_se(&diff_buf, "bottom_coalition_interaction")?;

                    inter_vec.push(ShapleyPairwiseInteraction {
                        engine_a,
                        engine_b,
                        interaction_mean,
                        interaction_se,
                        bottom_coalition_interaction_mean: bottom_mean,
                    });
                }
            }

            (
                Some(add_one_vec),
                Some(add_one_gap),
                Some(shapley_vec),
                Some(efficiency_res),
                Some(inter_vec),
            )
        } else {
            (None, None, None, None, None)
        };

        analyses.push(EstimandAblationAnalysis {
            estimand,
            all_disabled_mean,
            all_enabled_mean,
            total_coupling_effect_mean,
            total_coupling_effect_se,
            leave_one_out,
            non_additivity_gap_loo,
            pairwise_leave_two_out,
            add_one_in,
            non_additivity_gap_add_one,
            shapley_effects,
            shapley_efficiency_residual,
            shapley_interactions,
        });
    }

    let mut provenance = RunProvenance::from_verified_scenario(verified);
    if let Some(policy_sha) = &policy.policy_sha256 {
        provenance = provenance.with_policy_sha256(policy_sha.clone());
    }

    let verified_stage0_matched_steps = u64::from(paths_u32)
        .checked_mul(steps_per_path)
        .ok_or_else(|| AblationError::NonFiniteStatistic {
            detail: String::from("verified_stage0_matched_steps overflowed u64"),
        })?;

    let mut report = MatchedStreamAblationReport {
        mode,
        design_mode: policy.design_mode,
        provenance,
        effective_config_sha256: verified.config.canonical_effective_config_sha256(),
        effective_policy_sha256: policy.effective_policy_sha256(),
        override_paths_configured: policy.override_paths,
        override_max_steps_configured: policy.override_max_steps,
        conditioning_provenance,
        boundary_cutoff_utc: boundary_policy.map(|b| b.max_calibration_cutoff_utc.clone()),
        boundary_max_substeps_per_day: boundary_policy.map(|b| b.max_substeps_per_day),
        regime2_boundary_policy: boundary_policy.cloned(),
        effective_boundary_policy_sha256: boundary_policy
            .map(Regime2AblationBoundaryPolicy::effective_boundary_policy_sha256),
        continuous_daa_policy: policy.continuous_daa_policy,
        scenario_id: verified.config.scenario_id.clone(),
        paths_executed: paths_u32,
        rayon_threads_configured: policy.rayon_threads,
        steps_per_path,
        coalitions_executed: c_count,
        verified_stage0_matched_steps,
        coalitions,
        analyses,
        max_btc_conservation_residual: global_max_btc_res,
        max_otc_conservation_residual: global_max_otc_res,
        max_usd_conservation_residual: global_max_usd_res,
        seal_sha256: String::new(),
    };
    report.seal_sha256 = report.canonical_report_digest();
    Ok(report)
}

// -----------------------------------------------------------------------------
// Streaming FIPS 180-4 encoding primitives (O(1) stack workspace)
// -----------------------------------------------------------------------------

fn stream_u32(s: &mut Sha256Stream, v: u32) {
    s.update(&v.to_le_bytes());
}

fn stream_u64(s: &mut Sha256Stream, v: u64) {
    s.update(&v.to_le_bytes());
}

fn stream_f64(s: &mut Sha256Stream, v: f64) {
    s.update(&normalize_zero(v).to_bits().to_le_bytes());
}

fn stream_str(s: &mut Sha256Stream, v: &str) {
    stream_u64(s, v.len() as u64);
    s.update(v.as_bytes());
}

fn stream_opt_u32(s: &mut Sha256Stream, v: Option<u32>) {
    match v {
        None => s.update(&[0]),
        Some(x) => {
            s.update(&[1]);
            stream_u32(s, x);
        }
    }
}

fn stream_opt_u64(s: &mut Sha256Stream, v: Option<u64>) {
    match v {
        None => s.update(&[0]),
        Some(x) => {
            s.update(&[1]);
            stream_u64(s, x);
        }
    }
}

fn stream_opt_f64(s: &mut Sha256Stream, v: Option<f64>) {
    match v {
        None => s.update(&[0]),
        Some(x) => {
            s.update(&[1]);
            stream_f64(s, x);
        }
    }
}

fn stream_opt_str(s: &mut Sha256Stream, v: Option<&str>) {
    match v {
        None => s.update(&[0]),
        Some(x) => {
            s.update(&[1]);
            stream_str(s, x);
        }
    }
}

fn stream_opt_experiment_boundary(s: &mut Sha256Stream, v: Option<&Regime2ExperimentBoundary>) {
    match v {
        None => s.update(&[0]),
        Some(b) => {
            s.update(&[1]);
            stream_str(s, &b.expected_calibration_manifest_sha256);
            stream_str(s, &b.expected_evaluation_manifest_sha256);
            stream_str(s, &b.expected_origin_cutoff_utc);
            stream_str(s, &b.expected_start_date_utc);
            stream_str(s, &b.expected_end_date_utc);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn error_diagnostics_distinguish_all_variants() {
        use AblationError as E;
        crate::tests::assert_distinct_diagnostics(&[
            E::InvalidExecutionPolicy {
                detail: "invalid".into(),
            },
            E::InvalidScenario {
                detail: "invalid".into(),
            },
            E::TamperedVerifiedScenario {
                detail: "invalid".into(),
            },
            E::ScenarioManifestDigestMismatch {
                config_pinned_sha256: "a".into(),
                loaded_manifest_sha256: "b".into(),
            },
            E::HindcastPreflight(HindcastError::ZeroPathsRequested),
            E::ZeroPathsRequested,
            E::ZeroStepsRequested,
            E::McStepBudgetExceeded {
                requested_step_evaluations: 2,
                max_mc_step_evaluations: 1,
            },
            E::TotalStepBudgetExceeded {
                requested_step_evaluations: 2,
                max_total_step_evaluations: 1,
            },
            E::WorkMemoryBudgetExceeded {
                detail: "invalid".into(),
            },
            E::ThreadPoolBuild {
                detail: "invalid".into(),
            },
            E::Stage0PathwiseDivergence {
                path_index: 1,
                step_index: 2,
                coalition_mask: 3,
                field: "value",
            },
            E::PathSimulation {
                path_index: 1,
                step_index: Some(2),
                coalition_mask: Some(3),
                source: SimulationError::InvalidExogenousState { detail: "invalid" },
            },
            E::NonFiniteStatistic {
                detail: "invalid".into(),
            },
            E::InvalidShapleyInput { detail: "invalid" },
            E::TamperedReport {
                detail: "invalid".into(),
            },
        ]);
    }

    #[test]
    fn exhaustive_mask_membership_and_engine_order() -> Result<(), AblationError> {
        let reduced = AblationDesignMode::LeaveOneAndTwoOut17;
        assert_eq!(reduced.coalition_count(), 17);
        assert_eq!(AblationDesignMode::FullFactorial32.coalition_count(), 32);
        let selected = reduced.masks();
        for bits in 0..=u8::MAX {
            let parsed = EngineAblationMask::from_bits(bits);
            assert_eq!(parsed.is_some(), bits < 32);
            if let Some(mask) = parsed {
                assert_eq!(mask.bits(), bits);
                assert_eq!(mask.enabled_count(), bits.count_ones());
                assert_eq!(
                    selected.contains(&mask),
                    bits == 0 || bits.count_ones() >= 3
                );
                for (idx, engine) in AblationEngineId::ALL.into_iter().enumerate() {
                    let bit = [1, 2, 4, 8, 16][idx];
                    assert_eq!(engine.index(), idx);
                    assert_eq!(engine.short_slug(), format!("e{}", idx + 1));
                    assert_eq!(engine.bit(), bit);
                    assert_eq!(mask.contains(engine), bits & bit != 0);
                    assert_eq!(mask.with(engine).bits(), bits | bit);
                    assert_eq!(mask.without(engine).bits(), bits & !bit);
                }
            }
        }
        let proxy = ContinuousDaaProxyPolicy {
            adjustment_rate_per_day: 0.0,
            min_difficulty_factor: 1.0,
        };
        proxy.validate()?;
        for bad in [f64::NAN, f64::INFINITY, -f64::MIN_POSITIVE] {
            assert!(
                ContinuousDaaProxyPolicy {
                    adjustment_rate_per_day: bad,
                    ..proxy
                }
                .validate()
                .is_err()
            );
        }
        for bad in [f64::NAN, 0.0, -0.5, 1.0 + f64::EPSILON] {
            assert!(
                ContinuousDaaProxyPolicy {
                    min_difficulty_factor: bad,
                    ..proxy
                }
                .validate()
                .is_err()
            );
        }
        Ok(())
    }

    #[test]
    fn path_errors_preserve_optional_location_and_cause() {
        use std::error::Error;
        assert!(AblationError::ZeroStepsRequested.source().is_none());
        assert!(
            AblationError::HindcastPreflight(HindcastError::ZeroPathsRequested)
                .source()
                .is_some_and(|e| e.is::<HindcastError>())
        );
        for step_index in [None, Some(7)] {
            for coalition_mask in [None, Some(11)] {
                let err = AblationError::PathSimulation {
                    path_index: 5,
                    step_index,
                    coalition_mask,
                    source: SimulationError::InvalidExogenousState {
                        detail: "bad input",
                    },
                };
                assert!(err.source().is_some_and(|e| e.is::<SimulationError>()));
                let msg = err.to_string();
                assert!(msg.starts_with("Ablation path 5 failed"));
                assert_eq!(msg.contains("at step 7"), step_index.is_some());
                assert_eq!(msg.contains("(mask 11)"), coalition_mask.is_some());
            }
        }
    }

    #[test]
    fn checked_workspace_arithmetic_and_growth_boundaries() -> Result<(), AblationError> {
        use core::mem::size_of;
        assert_eq!(checked_add_bytes(7, 5, "sum")?, 12);
        assert_eq!(checked_mul_bytes(7, 5, "product")?, 35);
        for (len, cap) in [(0, 0), (1, 2), (3, 4), (4, 8), (7, 8), (8, 16)] {
            assert_eq!(vec_deque_ring_bytes::<u32>(len, "ring")?, 4 * cap);
        }
        for (blocks, cap) in [(0, 4), (39, 4), (40, 8), (79, 8), (80, 16)] {
            assert_eq!(
                stage1_retarget_bytes(blocks, 10)?,
                cap * size_of::<EpochRetargetEvent>()
            );
        }
        for result in [
            checked_add_bytes(usize::MAX, 1, "sum"),
            checked_mul_bytes(usize::MAX, 2, "product"),
            checked_next_pow2(usize::MAX, "cap"),
            vec_deque_ring_bytes::<u8>(usize::MAX, "ring"),
            stage1_retarget_bytes(usize::MAX - 1, 1),
            try_reserve_vec::<f64>(usize::MAX, "samples").map(|v| v.capacity()),
        ] {
            assert!(matches!(
                result,
                Err(AblationError::WorkMemoryBudgetExceeded { .. })
            ));
        }
        Ok(())
    }

    #[test]
    fn invalid_statistics_and_interaction_overflow_fail_closed() -> Result<(), AblationError> {
        use AblationError::NonFiniteStatistic;
        assert!(matches!(
            mean_and_se(&[], "empty"),
            Err(NonFiniteStatistic { .. })
        ));
        for bad in [f64::NAN, f64::NEG_INFINITY, f64::INFINITY] {
            assert!(matches!(
                mean_and_se(&[3.0, bad], "bad"),
                Err(NonFiniteStatistic { .. })
            ));
            assert!(matches!(
                rescaled_sample_standard_error(&[bad, 0.0], 0.0, "bad"),
                Err(NonFiniteStatistic { .. })
            ));
            let mut table = [0.0; 32];
            table[31] = bad;
            assert!(matches!(
                compute_exact_shapley_5(&table),
                Err(AblationError::InvalidShapleyInput { .. })
            ));
        }
        for result in [
            exact_two_term_diff(f64::NAN, 1.0, "diff"),
            exact_four_term_mixed_diff(f64::MAX, -f64::MAX, 1.0, 0.0, "mixed"),
            exact_gap_from_total_and_terms(f64::NAN, &[], "total"),
            exact_gap_from_total_and_terms(3.0, &[1.0, f64::INFINITY], "term"),
            exact_gap_from_total_and_terms(f64::MAX, &[-f64::MAX], "overflow"),
        ] {
            assert!(matches!(result, Err(NonFiniteStatistic { .. })));
        }
        // Equal signs for both or neither of the first two players cancel main effects.
        let game = std::array::from_fn(|m| {
            if matches!(m % 4, 0 | 3) {
                f64::MAX
            } else {
                -f64::MAX
            }
        });
        assert!(
            matches!(compute_exact_shapley_5(&game), Err(NonFiniteStatistic { detail }) if detail.contains("interaction"))
        );
        assert_eq!(
            exact_gap_from_total_and_terms(17.0, &[8.0, -3.0, 5.0], "gap")?,
            7.0
        );
        assert_eq!(
            exact_four_term_mixed_diff(17.0, 8.0, 3.0, 5.0, "mix")?,
            11.0
        );
        Ok(())
    }

    #[test]
    fn mask_and_design_mode_contracts() {
        assert_eq!(EngineAblationMask::ALL_DISABLED.bits(), 0);
        assert_eq!(EngineAblationMask::ALL_ENABLED.bits(), 31);
        assert_eq!(EngineAblationMask::ALL_DISABLED.enabled_count(), 0);
        assert_eq!(EngineAblationMask::ALL_ENABLED.enabled_count(), 5);
        assert_eq!(EngineAblationMask::ALL_DISABLED.canonical_slug(), "none");
        assert_eq!(EngineAblationMask::ALL_ENABLED.canonical_slug(), "all");
        assert!(EngineAblationMask::from_bits(32).is_none());

        let m = EngineAblationMask::ALL_DISABLED
            .with(AblationEngineId::Engine1DiscreteDaa)
            .with(AblationEngineId::Engine3CohortPoolRoutingAndFiltering)
            .with(AblationEngineId::Engine5DepthEvaporationAndCorporateGate);
        assert_eq!(m.canonical_slug(), "e1+e3+e5");
        assert!(m.contains(AblationEngineId::Engine1DiscreteDaa));
        assert!(!m.contains(AblationEngineId::Engine2AiEquityAndCounterpartyBeta));
        assert_eq!(
            m.without(AblationEngineId::Engine3CohortPoolRoutingAndFiltering)
                .canonical_slug(),
            "e1+e5"
        );

        let full = AblationDesignMode::FullFactorial32.masks();
        assert_eq!(full.len(), 32);
        assert!(full.windows(2).all(|w| w[0].bits() < w[1].bits()));

        let partial = AblationDesignMode::LeaveOneAndTwoOut17.masks();
        assert_eq!(partial.len(), 17);
        assert!(partial.windows(2).all(|w| w[0].bits() < w[1].bits()));
        assert_eq!(partial[0], EngineAblationMask::ALL_DISABLED);
        assert_eq!(partial[16], EngineAblationMask::ALL_ENABLED);
    }

    #[test]
    fn additive_game_has_exact_shapley_and_zero_interactions() -> Result<(), AblationError> {
        let weights = [1.25_f64, -2.5, 4.0, 0.5, 3.75];
        let base = 10.0_f64;
        let mut v = [0.0_f64; 32];
        for (mask, slot) in v.iter_mut().enumerate() {
            let mut sum = base;
            for (i, &w) in weights.iter().enumerate() {
                if (mask & (1 << i)) != 0 {
                    sum += w;
                }
            }
            *slot = sum;
        }
        let (phi, inter) = compute_exact_shapley_5(&v)?;
        for (i, row) in inter.iter().enumerate() {
            assert!((phi[i] - weights[i]).abs() < 1.0e-14);
            assert_eq!(row[i], 0.0);
            for &val in row {
                assert!(val.abs() < 1.0e-14);
            }
        }
        let phi_sum: f64 = phi.iter().sum();
        assert!((phi_sum - (v[31] - v[0])).abs() < 1.0e-14);
        Ok(())
    }

    #[test]
    fn pairwise_product_game_matches_closed_form() -> Result<(), AblationError> {
        // v(S) = c_0 * x_0 + c_1 * x_1 + k * x_0 * x_1
        let mut v = [0.0_f64; 32];
        for (mask, slot) in v.iter_mut().enumerate() {
            let x0 = f64::from((mask & 1) as u32);
            let x1 = f64::from(((mask >> 1) & 1) as u32);
            *slot = 2.0 * x0 + 5.0 * x1 + 6.0 * x0 * x1;
        }
        let (phi, inter) = compute_exact_shapley_5(&v)?;
        assert!((phi[0] - 5.0).abs() < 1.0e-14); // 2 + 6/2
        assert!((phi[1] - 8.0).abs() < 1.0e-14); // 5 + 6/2
        assert_eq!(phi[2], 0.0);
        assert_eq!(phi[3], 0.0);
        assert_eq!(phi[4], 0.0);
        assert!((inter[0][1] - 6.0).abs() < 1.0e-14);
        assert!((inter[1][0] - 6.0).abs() < 1.0e-14);
        for (i, row) in inter.iter().enumerate() {
            for (j, &val) in row.iter().enumerate().skip(i + 1) {
                if (i, j) != (0, 1) {
                    assert_eq!(val, 0.0);
                }
            }
        }
        Ok(())
    }

    #[test]
    fn unanimity_games_match_exact_rational_shapley_and_interactions() -> Result<(), AblationError>
    {
        // 3-player unanimity game A = {0, 2, 4} -> phi_i = 1/3 for i in A, 0 outside;
        // Grabisch-Roubens 2-way interaction I_{ij} = 1/(|A|-1) = 1/2 for i,j in A, 0 otherwise.
        let req_mask: usize = (1 << 0) | (1 << 2) | (1 << 4);
        let mut v = [0.0_f64; 32];
        for (mask, slot) in v.iter_mut().enumerate() {
            if (mask & req_mask) == req_mask {
                *slot = 1.0;
            }
        }
        let (phi, inter) = compute_exact_shapley_5(&v)?;
        for (i, row) in inter.iter().enumerate() {
            let expected = if (req_mask & (1 << i)) != 0 {
                1.0 / 3.0
            } else {
                0.0
            };
            assert!((phi[i] - expected).abs() < 1.0e-15);
            for (j, &val) in row.iter().enumerate().skip(i + 1) {
                let both_in = (req_mask & (1 << i)) != 0 && (req_mask & (1 << j)) != 0;
                let expected_ij = if both_in { 0.5 } else { 0.0 };
                assert!((val - expected_ij).abs() < 1.0e-15);
            }
        }

        // 5-player unanimity game A = {0,1,2,3,4} -> phi_i = 1/5, I_{ij} = 1/4.
        let mut v5 = [0.0_f64; 32];
        v5[31] = 1.0;
        let (phi5, inter5) = compute_exact_shapley_5(&v5)?;
        for (i, row) in inter5.iter().enumerate() {
            assert!((phi5[i] - 0.2).abs() < 1.0e-15);
            for &val in row.iter().skip(i + 1) {
                assert!((val - 0.25).abs() < 1.0e-15);
            }
        }
        assert!(matches!(
            compute_exact_shapley_5(&[f64::NAN; 32]),
            Err(AblationError::InvalidShapleyInput { .. })
        ));
        Ok(())
    }

    #[test]
    fn rescaled_standard_error_is_stable_at_extreme_exponents() -> Result<(), AblationError> {
        for scale in [1.0e-200_f64, 1.0e200_f64] {
            let samples = [1.0 * scale, 3.0 * scale, 5.0 * scale, 7.0 * scale];
            let (mean, se) = mean_and_se(&samples, "extreme")?;
            let se = se.ok_or_else(|| AblationError::NonFiniteStatistic {
                detail: String::from("missing SE"),
            })?;
            // Sample mean = 4*scale, sample variance = (9+1+1+9)/3 * scale^2 = (20/3)*scale^2,
            // SE = sqrt((20/3) / 4) * scale = sqrt(5/3) * scale.
            let expected_mean = 4.0 * scale;
            let expected_se = libm::sqrt(5.0 / 3.0) * scale;
            assert!(((mean - expected_mean) / expected_mean).abs() < 1.0e-14);
            assert!(((se - expected_se) / expected_se).abs() < 1.0e-14);
        }
        let (_, single_se) = mean_and_se(&[42.0], "single")?;
        assert_eq!(single_se, None);
        let (_, const_se) = mean_and_se(&[7.0, 7.0, 7.0], "const")?;
        assert_eq!(const_se, Some(0.0));
        Ok(())
    }

    #[test]
    fn stage0_fingerprint_detects_every_field_mismatch() {
        let base = Stage0Fingerprint {
            exo_btc_log_return_bits: 1.0_f64.to_bits(),
            ai_equity_log_return_bits: 2.0_f64.to_bits(),
            opening_ai_equity_factor_bits: 3.0_f64.to_bits(),
            closing_ai_equity_factor_bits: 4.0_f64.to_bits(),
            jump_count: 5,
            cumulative_btc_log_jump_bits: 6.0_f64.to_bits(),
            diffusive_btc_log_increment_bits: 7.0_f64.to_bits(),
            intra_step_log_minimum_bits: 8.0_f64.to_bits(),
            intra_step_relative_drawdown_bits: 9.0_f64.to_bits(),
            rng_words_consumed: 10,
        };
        let mut reference = None;
        assert!(base.check_or_set_reference(&mut reference, 3, 7, 0).is_ok());
        assert_eq!(reference, Some(base));
        assert!(base.check_or_set_reference(&mut reference, 3, 7, 1).is_ok());

        let cases: [(&str, Stage0Fingerprint); 10] = [
            (
                "exo_btc_log_return",
                Stage0Fingerprint {
                    exo_btc_log_return_bits: base.exo_btc_log_return_bits ^ 1,
                    ..base
                },
            ),
            (
                "ai_equity_log_return",
                Stage0Fingerprint {
                    ai_equity_log_return_bits: base.ai_equity_log_return_bits ^ 1,
                    ..base
                },
            ),
            (
                "opening_ai_equity_factor",
                Stage0Fingerprint {
                    opening_ai_equity_factor_bits: base.opening_ai_equity_factor_bits ^ 1,
                    ..base
                },
            ),
            (
                "closing_ai_equity_factor",
                Stage0Fingerprint {
                    closing_ai_equity_factor_bits: base.closing_ai_equity_factor_bits ^ 1,
                    ..base
                },
            ),
            (
                "jump_count",
                Stage0Fingerprint {
                    jump_count: base.jump_count + 1,
                    ..base
                },
            ),
            (
                "cumulative_btc_log_jump",
                Stage0Fingerprint {
                    cumulative_btc_log_jump_bits: base.cumulative_btc_log_jump_bits ^ 1,
                    ..base
                },
            ),
            (
                "diffusive_btc_log_increment",
                Stage0Fingerprint {
                    diffusive_btc_log_increment_bits: base.diffusive_btc_log_increment_bits ^ 1,
                    ..base
                },
            ),
            (
                "intra_step_log_minimum",
                Stage0Fingerprint {
                    intra_step_log_minimum_bits: base.intra_step_log_minimum_bits ^ 1,
                    ..base
                },
            ),
            (
                "intra_step_relative_drawdown",
                Stage0Fingerprint {
                    intra_step_relative_drawdown_bits: base.intra_step_relative_drawdown_bits ^ 1,
                    ..base
                },
            ),
            (
                "rng_words_consumed",
                Stage0Fingerprint {
                    rng_words_consumed: base.rng_words_consumed + 2,
                    ..base
                },
            ),
        ];

        for (expected_field, mutated) in cases {
            let err = mutated
                .check_or_set_reference(&mut reference, 3, 7, 17)
                .err()
                .map(|e| e.to_string());
            let msg = err.unwrap_or_default();
            assert!(
                msg.contains(expected_field),
                "expected field `{expected_field}` in `{msg}`"
            );
        }
    }

    #[test]
    fn layout_array_rejects_usize_max_without_panicking() {
        assert!(matches!(
            layout_array_bytes::<f64>(usize::MAX, "overflow_probe"),
            Err(AblationError::WorkMemoryBudgetExceeded { .. })
        ));
    }

    #[test]
    fn standard_error_handles_ties_subnormals_max_values_signs_and_permutations()
    -> Result<(), AblationError> {
        // [1.0, 1.0 + eps]: exact paired SE is 0.5 * eps = 2^-53.
        let eps = f64::EPSILON;
        let expected_half_eps = 0.5 * eps;
        for perm in [
            [1.0_f64, 1.0 + eps],
            [1.0 + eps, 1.0],
            [-1.0_f64, -(1.0 + eps)],
            [-(1.0 + eps), -1.0],
        ] {
            let (m, se) = mean_and_se(&perm, "tie_eps")?;
            let se = se.ok_or_else(|| AblationError::NonFiniteStatistic {
                detail: String::from("missing SE"),
            })?;
            assert!(m.is_finite());
            assert_eq!(se.to_bits(), expected_half_eps.to_bits());
        }

        // [0.0, 2^-1074]: exact half-minimum rounds to 0.0 under IEEE-754 ties-to-even.
        let min_sub = f64::from_bits(1);
        for perm in [[0.0_f64, min_sub], [min_sub, 0.0], [0.0, -min_sub]] {
            let (_, se) = mean_and_se(&perm, "min_sub")?;
            assert_eq!(se, Some(0.0));
        }

        // [f64::MAX, f64::MAX, -f64::MAX]: true SE = (2/3) * f64::MAX without transient overflow.
        let max_v = f64::MAX;
        let expected_max_se = (2.0 / 3.0) * max_v;
        for perm in [
            [max_v, max_v, -max_v],
            [max_v, -max_v, max_v],
            [-max_v, max_v, max_v],
            [-max_v, -max_v, max_v],
        ] {
            let (_, se) = mean_and_se(&perm, "max_spread")?;
            let se = se.ok_or_else(|| AblationError::NonFiniteStatistic {
                detail: String::from("missing SE"),
            })?;
            assert!(se.is_finite());
            let rel_err = libm::fabs(se - expected_max_se) / expected_max_se;
            assert!(rel_err <= 1.0e-14, "se={se} expected={expected_max_se}");
        }

        // Singleton and constant slices.
        assert_eq!(mean_and_se(&[123.0], "singleton")?.1, None);
        assert_eq!(
            mean_and_se(&[-5.0, -5.0, -5.0, -5.0], "constant")?.1,
            Some(0.0)
        );

        // Paired contrast SE verified directly against a known pathwise difference.
        let a = [100.0_f64, 200.0, 300.0, 400.0];
        let b = [99.0_f64, 198.0, 297.0, 396.0];
        let diffs: [f64; 4] = [a[0] - b[0], a[1] - b[1], a[2] - b[2], a[3] - b[3]]; // [1,2,3,4]
        let (diff_mean, diff_se) = mean_and_se(&diffs, "paired_contrast")?;
        let diff_se = diff_se.ok_or_else(|| AblationError::NonFiniteStatistic {
            detail: String::from("missing paired SE"),
        })?;
        // Mean = 2.5, sample var = (2.25+0.25+0.25+2.25)/3 = 5/3, SE = sqrt((5/3)/4) = sqrt(5/12).
        assert_eq!(diff_mean, 2.5);
        assert!((diff_se - libm::sqrt(5.0 / 12.0)).abs() <= 1.0e-15);
        Ok(())
    }

    #[test]
    fn shapley_and_mixed_differences_preserve_tiny_cancellations_and_large_games()
    -> Result<(), AblationError> {
        let e = libm::scalbn(1.0, -55); // 2^-55

        // Table 1: [e, 1, 1, 0] repeated across 3 dummy players -> phi_0 = phi_1 = -e/2 = -2^-56.
        let base1 = [e, 1.0, 1.0, 0.0];
        let mut t1 = [0.0_f64; 32];
        for (mask, slot) in t1.iter_mut().enumerate() {
            *slot = base1[mask & 3];
        }
        let (phi1, _) = compute_exact_shapley_5(&t1)?;
        assert_eq!(phi1[0].to_bits(), (-0.5 * e).to_bits());
        assert_eq!(phi1[1].to_bits(), (-0.5 * e).to_bits());
        assert_eq!(phi1[2], 0.0);
        assert_eq!(phi1[3], 0.0);
        assert_eq!(phi1[4], 0.0);

        // Table 2: [e, 0, 1, 1] repeated across 3 dummy players -> inter[0][1] = +e exact
        // and invariant under swapping players 0 and 1.
        let base2 = [e, 0.0, 1.0, 1.0];
        let mut t2 = [0.0_f64; 32];
        let mut t2_swap = [0.0_f64; 32];
        for mask in 0_usize..32 {
            t2[mask] = base2[mask & 3];
            let swapped = ((mask & 1) << 1) | ((mask >> 1) & 1) | (mask & !3);
            t2_swap[swapped] = t2[mask];
        }
        let (_, inter2) = compute_exact_shapley_5(&t2)?;
        let (_, inter2_swap) = compute_exact_shapley_5(&t2_swap)?;
        assert_eq!(inter2[0][1].to_bits(), e.to_bits());
        assert_eq!(inter2[1][0].to_bits(), e.to_bits());
        assert_eq!(inter2_swap[0][1].to_bits(), e.to_bits());
        assert_eq!(
            exact_four_term_mixed_diff(1.0, 0.0, 1.0, e, "mixed_e")?.to_bits(),
            e.to_bits()
        );
        assert_eq!(
            exact_four_term_mixed_diff(1.0, 1.0, 0.0, e, "mixed_e_swap")?.to_bits(),
            e.to_bits()
        );

        // Table 3: 1-player game returning f64::MAX / 16.0 when player 0 is enabled, 0 otherwise.
        let big = f64::MAX / 16.0;
        let mut t3 = [0.0_f64; 32];
        for (mask, slot) in t3.iter_mut().enumerate() {
            if (mask & 1) != 0 {
                *slot = big;
            }
        }
        let (phi3, inter3) = compute_exact_shapley_5(&t3)?;
        assert!(phi3[0].is_finite());
        assert_eq!(phi3[0].to_bits(), big.to_bits());
        for (i, row) in inter3.iter().enumerate() {
            if i > 0 {
                assert_eq!(phi3[i], 0.0);
            }
            for &val in row {
                assert_eq!(val, 0.0);
            }
        }

        // Exact overflow-safe difference and gap checks.
        assert_eq!(
            exact_two_term_diff(big, 0.0, "big_diff")?.to_bits(),
            big.to_bits()
        );
        assert!(matches!(
            exact_two_term_diff(f64::MAX, -f64::MAX, "overflow_diff"),
            Err(AblationError::NonFiniteStatistic { .. })
        ));
        assert_eq!(
            exact_gap_from_total_and_terms(big, &[big, 0.0, 0.0, 0.0, 0.0], "big_gap")?,
            0.0
        );

        // Mixed-scale subnormal + near-MAX cancellation game across all 20 ordered placements
        // of the two active players: u = 2^-1074, B = f64::MAX / 4.0, base = [2u, 0, B, B].
        // Exact rationals:
        // - player a absent, b absent: 0 - 2u = -2u (weight sum 60 -> -120u / 120 = -u);
        // - player a absent, b present: B - B = 0;
        // - interaction(a, b) = (B - B) - (0 - 2u) = +2u exact.
        let u = f64::from_bits(1);
        let huge = f64::MAX / 4.0;
        let mixed_base = [2.0 * u, 0.0, huge, huge];
        for a in 0..ENGINE_COUNT {
            for b in 0..ENGINE_COUNT {
                if a == b {
                    continue;
                }
                let mut table = [0.0_f64; FULL_COALITION_COUNT];
                for (mask, slot) in table.iter_mut().enumerate() {
                    let idx = ((mask >> a) & 1) | (((mask >> b) & 1) << 1);
                    *slot = mixed_base[idx];
                }
                let (phi, inter) = compute_exact_shapley_5(&table)?;
                assert_eq!(
                    phi[a].to_bits(),
                    (-u).to_bits(),
                    "mixed-scale phi_a mismatch for ({a}, {b}): {}",
                    phi[a]
                );
                assert_eq!(
                    inter[a][b].to_bits(),
                    (2.0 * u).to_bits(),
                    "mixed-scale inter[a][b] mismatch for ({a}, {b}): {}",
                    inter[a][b]
                );
                assert_eq!(inter[b][a].to_bits(), (2.0 * u).to_bits());
            }
        }
        assert_eq!(
            exact_four_term_mixed_diff(huge, huge, 0.0, 2.0 * u, "mixed_subnormal_huge")?.to_bits(),
            (2.0 * u).to_bits()
        );
        assert_eq!(
            exact_four_term_mixed_diff(huge, 0.0, huge, 2.0 * u, "mixed_subnormal_huge_swap")?
                .to_bits(),
            (2.0 * u).to_bits()
        );
        assert_eq!(
            exact_gap_from_total_and_terms(
                huge,
                &[huge, 2.0 * u, 0.0, 0.0, 0.0],
                "mixed_subnormal_huge_gap",
            )?
            .to_bits(),
            (-2.0 * u).to_bits()
        );
        Ok(())
    }

    #[test]
    fn assemble_report_computes_paired_crn_contrast_se_and_detects_reordering()
    -> Result<(), Box<dyn std::error::Error>> {
        let root = std::path::PathBuf::from(env!("CARGO_MANIFEST_DIR"))
            .join("..")
            .join("..")
            .join("..");
        let verified = crate::scenario::load_verified_scenario_file(
            &root,
            "configuration/baseline-bitcoin-2026.json",
            &crate::scenario::ScenarioLoaderPolicy {
                schema_rel_path: String::from("configuration/scenario.schema.json"),
                dataset_policy: crate::dataset::DatasetVerificationPolicy {
                    max_json_depth: 32,
                    signaling_share_abs_tol: 1.0e-6,
                },
            },
        )?;
        let policy = AblationExecutionPolicy {
            design_mode: AblationDesignMode::LeaveOneAndTwoOut17,
            rayon_threads: 1,
            override_paths: Some(4),
            override_max_steps: Some(1),
            policy_sha256: None,
            continuous_daa_policy: ContinuousDaaProxyPolicy {
                adjustment_rate_per_day: 0.25,
                min_difficulty_factor: 0.25,
            },
            conservation_policy: ConservationTolerancePolicy {
                btc_abs_tol: 1.0e-9,
                btc_rel_tol: 1.0e-12,
                usd_abs_tol: 1.0e-4,
                usd_rel_tol: 1.0e-12,
            },
            max_total_step_evaluations: 1_000,
            max_workspace_bytes: usize::MAX,
        };
        let masks = policy.design_mode.masks();
        let pos_all = masks
            .iter()
            .position(|&m| m == EngineAblationMask::ALL_ENABLED)
            .ok_or("missing ALL_ENABLED")?;
        let pos_no_e1 = masks
            .iter()
            .position(|&m| {
                m == EngineAblationMask::ALL_ENABLED.without(AblationEngineId::Engine1DiscreteDaa)
            })
            .ok_or("missing ALL_ENABLED without E1")?;

        let build_slots = |all_vals: [f64; 4], loo_vals: [f64; 4]| -> Vec<PathAblationResult> {
            (0..4)
                .map(|p| {
                    let mut coalition_estimands = vec![[0.0_f64; ESTIMAND_COUNT]; masks.len()];
                    coalition_estimands[pos_all][AblationEstimand::TerminalLogBtcPrice.index()] =
                        all_vals[p];
                    coalition_estimands[pos_no_e1][AblationEstimand::TerminalLogBtcPrice.index()] =
                        loo_vals[p];
                    PathAblationResult {
                        coalition_estimands,
                        coalition_max_btc_res: vec![0.0_f64; masks.len()],
                        coalition_max_otc_res: vec![0.0_f64; masks.len()],
                        coalition_max_usd_res: vec![0.0_f64; masks.len()],
                    }
                })
                .collect()
        };

        let all_vals = [100.0_f64, 200.0, 300.0, 400.0];
        let aligned_loo = [99.0_f64, 198.0, 297.0, 396.0];
        let reversed_loo = [396.0_f64, 297.0, 198.0, 99.0];

        let r_aligned = assemble_report(
            MatchedStreamAblationMode::ForwardUnconditional,
            &verified,
            None,
            None,
            &policy,
            &masks,
            4,
            1,
            build_slots(all_vals, aligned_loo),
        )?;
        let r_reversed = assemble_report(
            MatchedStreamAblationMode::ForwardUnconditional,
            &verified,
            None,
            None,
            &policy,
            &masks,
            4,
            1,
            build_slots(all_vals, reversed_loo),
        )?;

        let e_idx = AblationEstimand::TerminalLogBtcPrice.index();
        let aligned_loo_e1 = &r_aligned.analyses[e_idx].leave_one_out[0];
        let reversed_loo_e1 = &r_reversed.analyses[e_idx].leave_one_out[0];
        assert_eq!(aligned_loo_e1.engine, AblationEngineId::Engine1DiscreteDaa);
        assert_eq!(aligned_loo_e1.marginal_contribution_mean, 2.5);
        let expected_aligned_se = libm::sqrt(5.0 / 12.0);
        let actual_aligned_se = aligned_loo_e1
            .marginal_contribution_se
            .ok_or("missing aligned LOO SE")?;
        assert!(
            actual_aligned_se
                .to_bits()
                .abs_diff(expected_aligned_se.to_bits())
                <= 1,
            "actual={actual_aligned_se} expected={expected_aligned_se} ulp_diff={}",
            actual_aligned_se
                .to_bits()
                .abs_diff(expected_aligned_se.to_bits())
        );

        // Reversing only the ablated vector leaves both coalitions' marginal summaries identical
        // while changing the paired CRN contrast SE from sqrt(5/12) to 199 * sqrt(5/12).
        for pos in [pos_all, pos_no_e1] {
            assert_eq!(
                r_aligned.coalitions[pos].estimands[e_idx]
                    .point_mean
                    .to_bits(),
                r_reversed.coalitions[pos].estimands[e_idx]
                    .point_mean
                    .to_bits()
            );
            assert_eq!(
                r_aligned.coalitions[pos].estimands[e_idx]
                    .standard_error
                    .map(f64::to_bits),
                r_reversed.coalitions[pos].estimands[e_idx]
                    .standard_error
                    .map(f64::to_bits)
            );
        }
        let expected_reversed_se = 199.0 * libm::sqrt(5.0 / 12.0);
        let actual_reversed_se = reversed_loo_e1
            .marginal_contribution_se
            .ok_or("missing reversed LOO SE")?;
        assert!(
            actual_reversed_se
                .to_bits()
                .abs_diff(expected_reversed_se.to_bits())
                <= 1,
            "actual={actual_reversed_se} expected={expected_reversed_se} ulp_diff={}",
            actual_reversed_se
                .to_bits()
                .abs_diff(expected_reversed_se.to_bits())
        );
        Ok(())
    }

    #[test]
    fn exact_weighted_sum68_rounds_midpoints_subnormals_and_overflow_boundary()
    -> Result<(), Box<dyn std::error::Error>> {
        // (a) Near-overflow Shapley table: [1.0, M, -M, 2^971] repeated by mask & 3 (M = f64::MAX).
        // Exact phi_0 = M + 2^970 - 1/2 (strictly below overflow midpoint -> rounds to f64::MAX),
        // phi_1 = -M + 2^970 - 1/2 (rounds to -f64::MAX), I_01 = 2^971 + 1 (rounds to 2^971).
        let max_val = f64::MAX;
        let step_971 = libm::scalbn(1.0, 971);
        let near_ov_base = [1.0, max_val, -max_val, step_971];
        let mut near_ov_table = [0.0_f64; FULL_COALITION_COUNT];
        for (mask, slot) in near_ov_table.iter_mut().enumerate() {
            *slot = near_ov_base[mask & 3];
        }
        let (phi_ov, inter_ov) = compute_exact_shapley_5(&near_ov_table)?;
        assert_eq!(phi_ov[0].to_bits(), f64::MAX.to_bits());
        assert_eq!(phi_ov[1].to_bits(), (-f64::MAX).to_bits());
        assert_eq!(inter_ov[0][1].to_bits(), step_971.to_bits());
        assert_eq!(inter_ov[1][0].to_bits(), step_971.to_bits());
        for &dummy in &phi_ov[2..] {
            assert_eq!(dummy.to_bits(), 0.0_f64.to_bits());
        }

        // Replacing v[0] = 1.0 with 0.0 yields exact overflow midpoint M + 2^970 (odd tie -> overflow).
        let ov_tie_base = [0.0, max_val, -max_val, step_971];
        let mut ov_tie_table = [0.0_f64; FULL_COALITION_COUNT];
        for (mask, slot) in ov_tie_table.iter_mut().enumerate() {
            *slot = ov_tie_base[mask & 3];
        }
        assert!(matches!(
            compute_exact_shapley_5(&ov_tie_table),
            Err(AblationError::NonFiniteStatistic { .. })
        ));

        // (b) Normal midpoints + tiny tie-breakers (exact RoundTiesToEven).
        let half_ulp = libm::scalbn(1.0, -53);
        let one_ulp = libm::scalbn(1.0, -52);
        let tiny_tie_breaker = libm::scalbn(1.0, -120);
        let one_plus_ulp = f64::from_bits(0x3ff0_0000_0000_0001);
        assert_eq!(
            exact_four_term_mixed_diff(1.0, -half_ulp, -tiny_tie_breaker, 0.0, "norm_mid")?
                .to_bits(),
            one_plus_ulp.to_bits()
        );
        assert_eq!(
            exact_gap_from_total_and_terms(
                1.0,
                &[-half_ulp, -tiny_tie_breaker, 0.0, 0.0, 0.0],
                "norm_gap",
            )?
            .to_bits(),
            one_plus_ulp.to_bits()
        );
        // Exact even tie 1.0 + 2^-53 -> 1.0; exact odd tie (1.0 + 2^-52) + 2^-53 -> 1.0 + 2^-51.
        assert_eq!(
            exact_two_term_diff(1.0, -half_ulp, "even_tie")?.to_bits(),
            1.0_f64.to_bits()
        );
        assert_eq!(
            exact_two_term_diff(1.0 + one_ulp, -half_ulp, "odd_tie")?.to_bits(),
            (1.0 + 2.0 * one_ulp).to_bits()
        );
        // Symmetric negative midpoint and negative even tie.
        assert_eq!(
            exact_four_term_mixed_diff(-1.0, half_ulp, tiny_tie_breaker, 0.0, "neg_norm_mid")?
                .to_bits(),
            (-one_plus_ulp).to_bits()
        );
        assert_eq!(
            exact_two_term_diff(-1.0, half_ulp, "neg_even_tie")?.to_bits(),
            (-1.0_f64).to_bits()
        );

        // (c) Subnormal output & subnormal-to-normal rollover.
        let mut sub_table = [0.0_f64; FULL_COALITION_COUNT];
        sub_table[1] = f64::from_bits((5_u64 << 50) + 3);
        let (phi_sub, _) = compute_exact_shapley_5(&sub_table)?;
        assert_eq!(phi_sub[0].to_bits(), ((1_u64 << 50) + 1));

        let u = f64::from_bits(1);
        // Exact subnormal even tie: 5u / 2 = 2.5u -> 2u; odd tie: 7u / 2 = 3.5u -> 4u.
        assert_eq!(
            crate::hindcast::exact_weighted_quotient(&[(1.0, 5.0 * u)], 2.0)?.to_bits(),
            2
        );
        assert_eq!(
            crate::hindcast::exact_weighted_quotient(&[(1.0, 7.0 * u)], 2.0)?.to_bits(),
            4
        );
        // Underflow tie at 0.5u rounds to +0.0 (even); strictly above 0.5u rounds to u.
        assert_eq!(
            crate::hindcast::exact_weighted_quotient(&[(1.0, u)], 2.0)?.to_bits(),
            0.0_f64.to_bits()
        );
        assert_eq!(
            crate::hindcast::exact_weighted_quotient(
                &[(1.0, u), (libm::scalbn(1.0, -50), u)],
                2.0
            )?
            .to_bits(),
            1
        );
        // Subnormal-to-normal rollover: (2^52 - 1 + 0.5)u -> 2^-1022 (0x0010_0000_0000_0000),
        // while exact even tie (2^52 - 2 + 0.5)u stays subnormal (2^52 - 2)u.
        let max_subnormal = f64::from_bits((1_u64 << 52) - 1);
        let min_normal = f64::from_bits(1_u64 << 52);
        assert_eq!(
            crate::hindcast::exact_weighted_quotient(&[(2.0, max_subnormal), (1.0, u)], 2.0)?
                .to_bits(),
            min_normal.to_bits()
        );
        let prev_even_subnormal = f64::from_bits((1_u64 << 52) - 2);
        assert_eq!(
            crate::hindcast::exact_weighted_quotient(&[(2.0, prev_even_subnormal), (1.0, u)], 2.0)?
                .to_bits(),
            prev_even_subnormal.to_bits()
        );

        // k == 0 exact quotient path (subnormal denominator and subnormal output, so ed == -1074
        // and u_exp == -1074 -> cap_e - u_exp == 0), negative-denom zero normalization, and
        // invalid-input guards.
        assert_eq!(
            crate::hindcast::exact_weighted_quotient(&[(u, u)], u)?.to_bits(),
            u.to_bits()
        );
        assert_eq!(
            crate::hindcast::exact_weighted_quotient(&[(5.0 * u, u)], 2.0 * u)?.to_bits(),
            (2.0 * u).to_bits()
        );
        assert_eq!(
            crate::hindcast::exact_weighted_quotient(&[(7.0 * u, u)], 2.0 * u)?.to_bits(),
            (4.0 * u).to_bits()
        );
        assert_eq!(
            crate::hindcast::exact_weighted_quotient(&[(1.0, 1.0)], 1.0)?.to_bits(),
            1.0_f64.to_bits()
        );
        assert_eq!(
            crate::hindcast::exact_weighted_quotient(&[(1.0, u)], u)?.to_bits(),
            1.0_f64.to_bits()
        );
        assert_eq!(
            crate::hindcast::exact_weighted_quotient(&[(1.0, u), (-1.0, u)], -1.0)?.to_bits(),
            0.0_f64.to_bits()
        );
        assert!(crate::hindcast::exact_weighted_quotient(&[(1.0, 1.0)], u).is_err());
        assert!(crate::hindcast::exact_weighted_quotient(&[(1.0, 1.0)], 0.0).is_err());
        assert!(crate::hindcast::exact_weighted_quotient(&[(1.0, f64::NAN)], 1.0).is_err());
        Ok(())
    }

    #[test]
    fn disabled_e3_tracker_preserves_static_concentration_across_h_transitions()
    -> Result<(), Box<dyn std::error::Error>> {
        let root = std::path::PathBuf::from(env!("CARGO_MANIFEST_DIR"))
            .join("..")
            .join("..")
            .join("..");
        let verified = crate::scenario::load_verified_scenario_file(
            &root,
            "configuration/baseline-bitcoin-2026.json",
            &crate::scenario::ScenarioLoaderPolicy {
                schema_rel_path: String::from("configuration/scenario.schema.json"),
                dataset_policy: crate::dataset::DatasetVerificationPolicy {
                    max_json_depth: 32,
                    signaling_share_abs_tol: 1.0e-6,
                },
            },
        )?;
        let mut cfg = verified.config.clone();
        let template_cohort = cfg.engine2_miners.cohorts[0].clone();
        let mut cohorts = Vec::with_capacity(3);
        for (id, entity, hashrate) in [
            ("cohort-a", "entity-a", 6.0_f64),
            ("cohort-b", "entity-b", 2.0_f64),
            ("cohort-c", "entity-c", 4.0_f64),
        ] {
            let mut c = template_cohort.clone();
            c.cohort_id = String::from(id);
            c.template_entity_id = String::from(entity);
            c.is_dispersed_fleet_bucket = false;
            c.installed_hashrate_ehs = hashrate;
            c.initial_active_fraction = 1.0;
            c.curtailment_payoff_mode = crate::scenario::CurtailmentPayoffMode::AvoidedTariffOnly;
            c.power_tariff_usd_per_mwh = 1.0;
            c.curtailment_credit_usd_per_mwh = 0.0;
            c.initial_cash_usd = 1.0e12;
            c.initial_btc_treasury = 0.0;
            c.operating_btc_liquidation_fraction = 1.0;
            c.fixed_opex_usd_per_day = 0.0;
            c.debt_service_usd_per_day = 0.0;
            c.min_cash_covenant_usd = 0.0;
            c.pool_routing_weights =
                std::collections::BTreeMap::from([(String::from("pool-sv2"), 1.0)]);
            cohorts.push(c);
        }
        cfg.engine2_miners.cohorts = cohorts;
        cfg.engine2_miners.initial_active_fleet_hashrate_ehs = 12.0;

        let mut pool = cfg.engine3_pool_governance.pools[0].clone();
        pool.pool_id = String::from("pool-sv2");
        pool.nominal_share = 1.0;
        pool.beneficial_entity_id = String::from("pool-operator");
        pool.is_residual_bucket = false;
        pool.stratum_v2_job_negotiation_share = 1.0;
        pool.pre_activation_filters_inscriptions = true;
        cfg.engine3_pool_governance.pools = vec![pool];
        cfg.engine3_pool_governance.initial_routed_pool_shares =
            std::collections::BTreeMap::from([(String::from("pool-sv2"), 1.0)]);

        let target_d = 12.0_f64 * 1.0e18 * 600.0 / libm::scalbn(1.0, 32);
        let target_eq = crate::engine1::derive_equilibrium_hashrate_ehs(target_d, 600.0)?;
        cfg.engine1_daa.initial_difficulty = target_d;
        cfg.engine1_daa.initial_equilibrium_hashrate_ehs = target_eq;

        let policy = AblationExecutionPolicy {
            design_mode: AblationDesignMode::LeaveOneAndTwoOut17,
            rayon_threads: 1,
            override_paths: Some(1),
            override_max_steps: Some(4),
            policy_sha256: None,
            continuous_daa_policy: ContinuousDaaProxyPolicy {
                adjustment_rate_per_day: 0.25,
                min_difficulty_factor: 0.25,
            },
            conservation_policy: ConservationTolerancePolicy {
                btc_abs_tol: 1.0e-9,
                btc_rel_tol: 1.0e-12,
                usd_abs_tol: 1.0e-4,
                usd_rel_tol: 1.0e-12,
            },
            max_total_step_evaluations: 1_000,
            max_workspace_bytes: usize::MAX,
        };
        let mask = EngineAblationMask::ALL_ENABLED
            .without(AblationEngineId::Engine3CohortPoolRoutingAndFiltering);
        let mut tracker = CoalitionPathTracker::init(&cfg, mask, 0)?;
        assert!(tracker.static_pool_shares.is_some());
        let master_seed = cfg.simulation.master_seed;
        let max_rng_words = cfg.simulation.max_step_rng_words;

        let run_step = |tracker: &mut CoalitionPathTracker, step_index: u64| {
            advance_ablated_step(
                &cfg,
                tracker,
                0,
                step_index,
                &policy,
                |s0_cfg, s0, open_btc, prev_exo, dt_h| {
                    let mut rng = StepStageRng::new(
                        &master_seed,
                        0,
                        RngStageId::Stage0Exogenous,
                        step_index,
                        max_rng_words,
                    );
                    advance_stage0_step(s0_cfg, s0, open_btc, prev_exo, dt_h, &mut rng)
                },
            )
        };

        assert!(matches!(
            run_step(&mut tracker, cfg.simulation.total_steps),
            Err(SimulationError::InvalidStepDurationHours { .. })
        ));

        // 1. Initial positive H = 12.0.
        assert_eq!(
            tracker.state.engine2_settlement.total_active_hashrate_ehs(),
            12.0
        );
        let r0 = run_step(&mut tracker, 0)?;
        let c0 = r0
            .stage4_engine3
            .concentration
            .as_ref()
            .ok_or("step 0 concentration missing")?;
        assert_eq!(c0.nakamoto_coefficient_51, Some(2));
        assert_eq!(
            tracker.state.engine3_routing.pool_shares,
            tracker.static_pool_shares
        );
        assert_eq!(
            tracker.state.engine3_routing.pre_activation_filter_share,
            0.0
        );

        // 2. Changed positive H = 7.0 ([1.0, 2.0, 4.0]): concentration must stay bitwise identical.
        for (slot, val) in tracker
            .state
            .engine2_settlement
            .cohorts
            .iter_mut()
            .zip([1.0_f64, 2.0, 4.0])
        {
            slot.active_hashrate_ehs = val;
        }
        tracker.state.engine3_routing.active_fleet_hashrate_ehs = 7.0;
        assert_eq!(
            tracker.state.engine2_settlement.total_active_hashrate_ehs(),
            7.0
        );
        let r1 = run_step(&mut tracker, 1)?;
        let c1 = r1
            .stage4_engine3
            .concentration
            .as_ref()
            .ok_or("step 1 concentration missing")?;
        assert_eq!(c1.hhi_entity_lb.to_bits(), c0.hhi_entity_lb.to_bits());
        assert_eq!(c1.hhi_entity_ub.to_bits(), c0.hhi_entity_ub.to_bits());
        assert_eq!(c1.nakamoto_coefficient_51, Some(2));
        assert_eq!(
            tracker.state.engine3_routing.pool_shares,
            tracker.static_pool_shares
        );
        assert_eq!(
            tracker.state.engine3_routing.pre_activation_filter_share,
            0.0
        );

        // 3. Halted H = 0.0: Stage 4 concentration and closing routing pool_shares must be None.
        for (slot, stage3_slot) in tracker
            .state
            .engine2_settlement
            .cohorts
            .iter_mut()
            .zip(tracker.state.engine2_stage3.cohorts.iter_mut())
        {
            slot.active_hashrate_ehs = 0.0;
            slot.permanently_insolvent = true;
            stage3_slot.btc_treasury = 0.0;
        }
        tracker.state.engine3_routing.active_fleet_hashrate_ehs = 0.0;
        tracker.state.engine3_routing.pool_shares = None;
        assert_eq!(
            tracker.state.engine2_settlement.total_active_hashrate_ehs(),
            0.0
        );
        let r2 = run_step(&mut tracker, 2)?;
        assert!(r2.stage4_engine3.concentration.is_none());
        assert!(tracker.state.engine3_routing.pool_shares.is_none());

        // 4. Restarted positive H > 0.0: concentration and static_pool_shares must restore bitwise.
        for (slot, val) in tracker
            .state
            .engine2_settlement
            .cohorts
            .iter_mut()
            .zip([6.0_f64, 2.0, 4.0])
        {
            slot.permanently_insolvent = false;
            slot.active_hashrate_ehs = val;
        }
        tracker.state.engine3_routing.active_fleet_hashrate_ehs = 12.0;
        tracker.state.engine3_routing.pool_shares = tracker.static_pool_shares.clone();
        assert_eq!(
            tracker.state.engine2_settlement.total_active_hashrate_ehs(),
            12.0
        );
        let r3 = run_step(&mut tracker, 3)?;
        let c3 = r3
            .stage4_engine3
            .concentration
            .as_ref()
            .ok_or("step 3 concentration missing")?;
        assert_eq!(c3.hhi_entity_lb.to_bits(), c0.hhi_entity_lb.to_bits());
        assert_eq!(c3.hhi_entity_ub.to_bits(), c0.hhi_entity_ub.to_bits());
        assert_eq!(c3.nakamoto_coefficient_51, Some(2));
        assert_eq!(
            tracker.state.engine3_routing.pool_shares,
            tracker.static_pool_shares
        );
        assert_eq!(
            tracker.state.engine3_routing.pre_activation_filter_share,
            0.0
        );
        Ok(())
    }

    fn baseline() -> Result<VerifiedScenario, Box<dyn std::error::Error>> {
        let root = std::path::PathBuf::from(env!("CARGO_MANIFEST_DIR"))
            .join("..")
            .join("..")
            .join("..");
        Ok(crate::scenario::load_verified_scenario_file(
            &root,
            "configuration/baseline-bitcoin-2026.json",
            &crate::scenario::ScenarioLoaderPolicy {
                schema_rel_path: String::from("configuration/scenario.schema.json"),
                dataset_policy: crate::dataset::DatasetVerificationPolicy {
                    max_json_depth: 32,
                    signaling_share_abs_tol: 1.0e-6,
                },
            },
        )?)
    }

    fn test_policy() -> AblationExecutionPolicy {
        AblationExecutionPolicy {
            design_mode: AblationDesignMode::LeaveOneAndTwoOut17,
            rayon_threads: 1,
            override_paths: Some(1),
            override_max_steps: Some(1),
            policy_sha256: None,
            continuous_daa_policy: ContinuousDaaProxyPolicy {
                adjustment_rate_per_day: 0.25,
                min_difficulty_factor: 0.25,
            },
            conservation_policy: ConservationTolerancePolicy {
                btc_abs_tol: 1.0e-9,
                btc_rel_tol: 1.0e-12,
                usd_abs_tol: 1.0e-4,
                usd_rel_tol: 1.0e-12,
            },
            max_total_step_evaluations: 1_000_000,
            max_workspace_bytes: usize::MAX,
        }
    }

    #[test]
    fn estimand_slugs_and_policy_encoding_are_canonical() {
        assert_eq!(
            AblationEstimand::ALL.map(AblationEstimand::canonical_slug),
            [
                "hashrate_survival_exceedance",
                "min_active_hashrate_fraction",
                "peak_epoch_duration_seconds",
                "max_log_price_drawdown",
                "terminal_log_btc_price",
                "total_fee_revenue_btc",
                "permanently_insolvent_cohort_fraction",
                "corporate_equity_wipeout_rate",
                "peak_entity_hhi_lb",
            ]
        );
        let mut policy = test_policy();
        policy.policy_sha256 = Some("ab".repeat(32));
        policy.override_paths = Some(0x1234);
        policy.override_max_steps = Some(0x1234_5678_9abc);
        policy.max_workspace_bytes = 1 << 26;
        let mut bytes = b"powsec:m3:ablation-effective-policy:v1\0".to_vec();
        bytes.extend([1, 1]); // leave-one-and-two-out, paths present
        bytes.extend(0x1234_u32.to_le_bytes());
        bytes.push(1);
        bytes.extend(0x1234_5678_9abc_u64.to_le_bytes());
        bytes.push(1);
        bytes.extend(64_u64.to_le_bytes());
        bytes.extend("ab".repeat(32).as_bytes());
        for value in [0.25_f64, 0.25, 1e-9, 1e-12, 1e-4, 1e-12] {
            bytes.extend(value.to_le_bytes());
        }
        bytes.extend(1_000_000_u64.to_le_bytes());
        bytes.extend((1_u64 << 26).to_le_bytes());
        let expected = crate::sha256::sha256_hex(&bytes);
        assert_eq!(policy.effective_policy_sha256(), expected);
        policy.rayon_threads = 0;
        assert_eq!(policy.effective_policy_sha256(), expected);

        let mut stream = Sha256Stream::new();
        stream_opt_u32(&mut stream, None);
        stream_opt_u64(&mut stream, None);
        stream_opt_str(&mut stream, None);
        stream_opt_f64(&mut stream, None);
        stream_opt_f64(&mut stream, Some(-0.0));
        stream_opt_f64(&mut stream, Some(-2.5));
        let mut bytes = vec![0, 0, 0, 0, 1];
        bytes.extend(0.0_f64.to_le_bytes());
        bytes.push(1);
        bytes.extend((-2.5_f64).to_le_bytes());
        assert_eq!(stream.finalize_hex(), crate::sha256::sha256_hex(&bytes));
    }

    #[test]
    fn history_windows_reject_invalid_inputs_before_allocation()
    -> Result<(), Box<dyn std::error::Error>> {
        let mut cfg = baseline()?.config;
        let max_elems = (isize::MAX as usize / size_of::<f64>()) as f64;
        for (dt, momentum, vol, detail) in [
            (
                0.0,
                1.0,
                1.0,
                "invalid time step or Engine 5 lookback window",
            ),
            (
                24.0,
                max_elems,
                1.0,
                "Engine 5 history window exceeds addressable storage",
            ),
            (
                24.0,
                1.0,
                max_elems,
                "Engine 5 history window exceeds addressable storage",
            ),
        ] {
            cfg.simulation.time_step_hours = dt;
            cfg.engine5_liquidity_cascade.etf_momentum_window_days = momentum;
            cfg.engine5_liquidity_cascade.realized_vol_window_days = vol;
            assert!(matches!(
                estimate_ablation_workspace_bytes(&cfg, 1, 17, None, &test_policy()),
                Err(AblationError::WorkMemoryBudgetExceeded { detail: actual }) if actual == detail
            ));
        }
        Ok(())
    }

    #[test]
    fn phase_a_workspace_deltas_isolate_ring_jump_and_snapshot_costs()
    -> Result<(), Box<dyn std::error::Error>> {
        let mut cfg = baseline()?.config;
        cfg.simulation.time_step_hours = 2.0;
        cfg.engine5_liquidity_cascade.etf_momentum_window_days = 0.0;
        cfg.engine5_liquidity_cascade.realized_vol_window_days = 0.0;
        let estimate = |cfg: &ScenarioConfig, masks, k| {
            estimate_ablation_workspace_bytes(cfg, 1, masks, k, &test_policy())
        };
        let base = estimate(&cfg, 17, None)?;
        // 48 samples + ring slack: capacity 64 instead of 4 for each history.
        for (momentum, vol) in [(4.0, 0.0), (0.0, 4.0)] {
            let mut other = cfg.clone();
            other.engine5_liquidity_cascade.etf_momentum_window_days = momentum;
            other.engine5_liquidity_cascade.realized_vol_window_days = vol;
            assert_eq!(estimate(&other, 17, None)?, base + 17 * (64 - 4) * 8);
        }
        let mut other = cfg.clone();
        other.simulation.max_step_rng_words += 8;
        assert_eq!(estimate(&other, 17, None)?, base + 32);
        other.simulation.max_step_rng_words = 8;
        let substep_bytes = size_of::<ConditionedSubstepShock>() + size_of::<StepStageRng>() + 64;
        assert_eq!(
            estimate(&other, 17, Some(12))?,
            estimate(&other, 17, Some(11))? + substep_bytes
        );

        // Cancel per-mask tracker storage, leaving only single-step transient costs.
        let transient_delta = |other: &ScenarioConfig| -> Result<usize, AblationError> {
            let delta_one = estimate(other, 1, None)? - estimate(&cfg, 1, None)?;
            let delta_two = estimate(other, 2, None)? - estimate(&cfg, 2, None)?;
            Ok(2 * delta_one - delta_two)
        };
        let mut extra = cfg.clone();
        extra
            .engine2_miners
            .cohorts
            .push(cfg.engine2_miners.cohorts[0].clone());
        // Active rate, concentration map, snapshot (three f64s + flag), two output vectors.
        assert_eq!(
            transient_delta(&extra)?,
            8 + 64
                + 25
                + size_of::<Engine2CohortStepOutput>()
                + size_of::<MinerSettlementCohortOutput>()
        );
        let mut extra = cfg.clone();
        extra
            .engine5_liquidity_cascade
            .corporate_treasuries
            .push(cfg.engine5_liquidity_cascade.corporate_treasuries[0].clone());
        assert_eq!(
            transient_delta(&extra)?,
            32 + size_of::<CorporateTreasuryStepOutput>()
        );
        Ok(())
    }

    #[test]
    fn ambient_and_dedicated_pools_match_their_workspace_charge()
    -> Result<(), Box<dyn std::error::Error>> {
        let cfg = baseline()?.config;
        let ambient = rayon::ThreadPoolBuilder::new().num_threads(2).build()?;
        ambient.install(|| -> Result<(), AblationError> {
            let estimate = |threads| {
                estimate_ablation_workspace_bytes(
                    &cfg,
                    3,
                    17,
                    None,
                    &AblationExecutionPolicy {
                        rayon_threads: threads,
                        ..test_policy()
                    },
                )
            };
            assert_eq!(estimate(0)?, estimate(2)?);
            assert!(estimate(0)? > estimate(1)?);
            for (requested, expected) in [(0, 2), (1, 1)] {
                let paths = run_paths_parallel(3, requested, |_| {
                    assert_eq!(rayon::current_num_threads(), expected);
                    Ok(PathAblationResult {
                        coalition_estimands: vec![],
                        coalition_max_btc_res: vec![],
                        coalition_max_otc_res: vec![],
                        coalition_max_usd_res: vec![],
                    })
                })?;
                assert_eq!(paths.len(), 3);
            }
            Ok(())
        })?;
        Ok(())
    }

    #[test]
    fn optional_seal_fields_use_presence_tags_and_canonical_payload_bytes() {
        let mut h = Sha256Stream::new();
        stream_opt_u32(&mut h, None);
        stream_opt_u32(&mut h, Some(0x1234));
        stream_opt_u64(&mut h, None);
        stream_opt_u64(&mut h, Some(1 << 40));
        stream_opt_f64(&mut h, None);
        stream_opt_f64(&mut h, Some(-0.0));
        stream_opt_str(&mut h, None);
        stream_opt_str(&mut h, Some("λ"));
        stream_opt_experiment_boundary(&mut h, None);
        let mut bytes = Vec::new();
        for field in [
            &0x1234_u32.to_le_bytes()[..],
            &(1_u64 << 40).to_le_bytes(),
            &0.0_f64.to_le_bytes(),
            &2_u64.to_le_bytes(),
        ] {
            bytes.extend([0, 1]);
            bytes.extend_from_slice(field);
        }
        bytes.extend_from_slice("λ".as_bytes());
        bytes.push(0);
        assert_eq!(h.finalize_bytes(), crate::sha256::sha256_bytes(&bytes));
    }

    #[test]
    fn deviation_magnitude_handles_cancellation_signed_ties_and_overflow() {
        assert_eq!(deviation_magnitude(-3.5, -3.5).to_bits(), 0);
        for sign in [-1.0, 1.0] {
            assert_eq!(deviation_magnitude(sign * 7.5, sign * 2.0), 5.5);
            // Half an ulp above 2 rounds back to 2; subtracting it steps below 2.
            let residual = sign * f64::EPSILON;
            assert_eq!(two_sum(sign * 2.0, residual), (sign * 2.0, residual));
            assert_eq!(deviation_magnitude(sign * 2.0, -residual), 2.0);
        }
        // For finite sums the absolute residual rounds away. On overflow the
        // residual is NaN, distinguishable from the infinite high part alone.
        assert!(deviation_magnitude(f64::MAX, -f64::MAX).is_nan());
    }

    #[test]
    fn deviation_rescaling_recovers_two_sample_error_when_squares_underflow()
    -> Result<(), AblationError> {
        let x = 2.0e-149;
        let y = x * (1.0 + f64::exp2(-45.0));
        assert_eq!(standard_error_shift(y), 0);
        let expected = (y - x) / 2.0;
        assert!(expected > 0.0);
        assert_eq!(expected * expected, 0.0);
        let se = rescaled_sample_standard_error(&[x, y], (x + y) / 2.0, "tiny spread")?
            .unwrap_or_default();
        assert!(se.is_finite() && se > 0.0);
        assert!((se / expected - 1.0).abs() < 1e-11);
        Ok(())
    }

    #[test]
    fn standard_error_scale_boundaries_and_signed_residuals() -> Result<(), AblationError> {
        let lo = 1e-150_f64;
        let hi = 1e150_f64;
        for x in [lo, lo.next_up(), hi.next_down(), hi] {
            assert_eq!(standard_error_shift(x), 0);
        }
        for x in [lo.next_down(), hi.next_up()] {
            assert_eq!(standard_error_shift(x), -libm::ilogb(x));
        }
        let half_ulp = f64::EPSILON / 2.0;
        for sign in [1.0, -1.0] {
            assert_eq!(deviation_magnitude(sign * 4.0, sign * 3.0), 1.0);
            // Rounded high part is exactly +/-1; subtracting the low part gives 1.next_down().
            assert_eq!(two_sum(sign, sign * half_ulp), (sign, sign * half_ulp));
            assert_eq!(deviation_magnitude(sign, -sign * half_ulp), 1.0);
            let big = 1e16;
            let samples = [big, sign, -big];
            let (mean, se) = mean_and_se(&samples, "signed residual")?;
            assert_eq!(mean, sign / 3.0);
            let expected = big / libm::sqrt(3.0);
            assert!((se.unwrap_or_default() - expected).abs() <= 2.0);
        }
        Ok(())
    }

    #[test]
    fn tracker_uses_live_shares_and_fractional_wipeouts() -> Result<(), Box<dyn std::error::Error>>
    {
        let mut cfg = baseline()?.config;
        cfg.simulation.total_steps = 2;
        cfg.simulation.final_step_hours = 0.25;
        let policy = test_policy();
        let mut tracker = CoalitionPathTracker::init(&cfg, EngineAblationMask::ALL_DISABLED, 0)?;
        let initial_hhi = tracker.peak_entity_hhi_lb;
        assert!(initial_hhi > 0.0);
        let mut closing_report = None;
        for (index, hours, elapsed) in [(0, 1.0, 3600.0), (1, 0.25, 4500.0)] {
            let report = advance_ablated_step(
                &cfg,
                &mut tracker,
                0,
                index,
                &policy,
                |law, state, open, previous, dt| {
                    let mut rng = StepStageRng::new(
                        &cfg.simulation.master_seed,
                        0,
                        RngStageId::Stage0Exogenous,
                        index,
                        cfg.simulation.max_step_rng_words,
                    );
                    advance_stage0_step(law, state, open, previous, dt, &mut rng)
                },
            )?;
            assert_eq!(report.step_hours, hours);
            assert!((tracker.state.engine1.epoch_elapsed_seconds - elapsed).abs() < 1e-8);
            closing_report = Some(report);
        }
        let report = closing_report.ok_or("missing closing report")?;
        // A halt must not contribute stale pool shares to the peak.
        tracker.peak_entity_hhi_lb = 0.0;
        assert!(tracker.state.engine3_routing.pool_shares.is_some());
        tracker.state.engine3_routing.active_fleet_hashrate_ehs = 0.0;
        tracker.record_step_report(&cfg, &report, 0, 1)?;
        assert_eq!(tracker.peak_entity_hhi_lb, 0.0);
        tracker.state.engine3_routing.active_fleet_hashrate_ehs = tracker.initial_active_ehs;
        tracker.record_step_report(&cfg, &report, 0, 1)?;
        assert_eq!(tracker.peak_entity_hhi_lb, initial_hhi);
        let mut treasury = tracker.state.engine5.corporate_treasuries[0];
        treasury.corporate_equity_usd = 1.0;
        tracker.state.engine5.corporate_treasuries = vec![treasury; 3];
        tracker.state.engine5.corporate_treasuries[0].corporate_equity_usd = 0.0;
        assert_eq!(
            tracker.finalize_estimands(&cfg)[AblationEstimand::CorporateEquityWipeoutRate.index()],
            1.0 / 3.0
        );
        Ok(())
    }

    #[test]
    fn conditioned_errors_keep_exact_step_or_fall_back_to_day_start() {
        for (source, expected) in [
            (
                SimulationError::StepRngWordBudgetExceeded {
                    path_index: 3,
                    stage: StageId::Stage0Exogenous,
                    step_index: 29,
                    words_consumed: 5,
                    max_step_rng_words: 4,
                },
                29,
            ),
            (
                SimulationError::PosteriorJumpTruncationExceeded {
                    path_index: 3,
                    step_index: 30,
                    max_posterior_jump_count: 1,
                },
                30,
            ),
            (
                SimulationError::InvalidStepDurationHours { step_hours: 0.0 },
                24,
            ),
        ] {
            assert!(
                matches!(conditioned_window_error(source.clone(),3,24),AblationError::PathSimulation{
                path_index:3,step_index:Some(actual),coalition_mask:None,source:cause
            } if actual==expected && cause==source)
            );
        }
    }

    #[test]
    fn conditioned_shock_replay_checks_each_identity_and_budget()
    -> Result<(), Box<dyn std::error::Error>> {
        let mut cfg = baseline()?.config;
        let (shocks, _) = sample_conditioned_window_substeps(
            &cfg.exogenous_factors,
            &cfg.simulation.master_seed,
            3,
            7,
            1,
            24.0,
            0.01,
            ConditionedWindowSamplingPolicy {
                max_substeps_in_window: 1,
                max_step_rng_words: cfg.simulation.max_step_rng_words,
            },
        )?;
        let shock = &shocks[0];
        let check = |scenario: &ScenarioConfig, path, step, hours| {
            validate_conditioned_shock(shock, scenario, path, step, hours)
        };
        check(&cfg, 3, 7, 24.0)?;
        for hours in [0.0, -1.0, 24.0_f64.next_up(), f64::NAN] {
            assert!(matches!(
                check(&cfg, 3, 7, hours),
                Err(SimulationError::InvalidStepDurationHours { .. })
            ));
        }
        let mut seed = cfg.clone();
        seed.simulation.master_seed[0] ^= 1;
        let mut law = cfg.clone();
        law.exogenous_factors.btc_vol_annual *= 0.5;
        for result in [
            check(&seed, 3, 7, 24.0),
            check(&law, 3, 7, 24.0),
            check(&cfg, 4, 7, 24.0),
            check(&cfg, 3, 8, 24.0),
            check(&cfg, 3, 7, 23.0),
        ] {
            assert!(matches!(
                result,
                Err(SimulationError::InvalidExogenousState {
                    detail: "precomputed shock identity mismatch in ablation runner"
                })
            ));
        }
        let words = u32::try_from(shock.rng_words_consumed())?;
        assert!(words > 0);
        cfg.simulation.max_step_rng_words = words;
        check(&cfg, 3, 7, 24.0)?;
        cfg.simulation.max_step_rng_words = words - 1;
        assert_eq!(
            check(&cfg, 3, 7, 24.0),
            Err(SimulationError::StepRngWordBudgetExceeded {
                path_index: 3,
                stage: StageId::Stage0Exogenous,
                step_index: 7,
                words_consumed: u128::from(words),
                max_step_rng_words: words - 1
            })
        );
        Ok(())
    }

    #[test]
    fn regime2_dispatch_keeps_ablations_distinct_on_open_and_closed_days()
    -> Result<(), Box<dyn std::error::Error>> {
        let cfg = baseline()?.config;
        let policy = test_policy();
        let masks = [
            EngineAblationMask::ALL_DISABLED,
            EngineAblationMask::ALL_ENABLED,
            EngineAblationMask::ALL_ENABLED.without(AblationEngineId::Engine4ElasticFeeEviction),
        ];
        for open in [true, false] {
            let day = DailyAiConditioningSlot {
                date_utc: if open { "2026-02-20" } else { "2026-02-21" }.into(),
                ai_market_open: open,
                observed_ai_log_return: open.then_some(0.01),
            };
            let result = run_regime2_path_coalitions(&cfg, &[day], 24, &masks, 0, &policy, 24)?;
            // Routing with a frozen fleet must retain the initial HHI; dynamic fees and
            // endogenous prices need not agree even though Stage 0 is shared.
            let idx = AblationEstimand::PeakEntityHhiLb.index();
            assert_eq!(
                result.coalition_estimands[0][idx],
                CoalitionPathTracker::init(&cfg, masks[0], 0)?.peak_entity_hhi_lb
            );
            let fees = AblationEstimand::TotalFeeRevenueBtc.index();
            assert_ne!(
                result.coalition_estimands[1][fees],
                result.coalition_estimands[2][fees]
            );
        }
        Ok(())
    }

    #[test]
    fn workspace_estimator_accounts_for_all_three_phases_independently()
    -> Result<(), Box<dyn std::error::Error>> {
        let verified = baseline()?;
        let base_policy = test_policy();
        let mut cfg = verified.config.clone();
        cfg.simulation.max_mc_step_evaluations = 15;
        let mut budget = base_policy.clone();
        budget.max_total_step_evaluations = 255;
        check_step_budgets(&cfg, 3, 5, 17, &budget)?;
        for (steps, expected) in [(6, 18), (u64::MAX, u64::MAX)] {
            assert!(matches!(check_step_budgets(&cfg, 3, steps, 17, &budget),
                Err(AblationError::McStepBudgetExceeded { requested_step_evaluations, max_mc_step_evaluations: 15 }) if requested_step_evaluations == expected));
        }
        cfg.simulation.max_mc_step_evaluations = u64::MAX;
        for (steps, expected) in [(16, 272), (u64::MAX, u64::MAX)] {
            assert!(matches!(check_step_budgets(&cfg, 1, steps, 17, &budget),
                Err(AblationError::TotalStepBudgetExceeded { requested_step_evaluations, max_total_step_evaluations: 255 }) if requested_step_evaluations == expected));
        }
        for (dt, momentum, volatility) in [
            (0.0, 1.0, 1.0),
            (f64::INFINITY, 1.0, 1.0),
            (1.0, -1.0, 1.0),
            (1.0, 1.0, -1.0),
            (1.0, f64::NAN, 1.0),
            (1.0, 1.0, f64::NAN),
            (1.0, f64::MAX, 1.0),
            (1.0, 1.0, f64::MAX),
            (1.0, 1e20, 1.0),
            (1.0, 1.0, 1e20),
        ] {
            cfg.simulation.time_step_hours = dt;
            cfg.engine5_liquidity_cascade.etf_momentum_window_days = momentum;
            cfg.engine5_liquidity_cascade.realized_vol_window_days = volatility;
            assert!(matches!(
                estimate_ablation_workspace_bytes(&cfg, 1, 17, None, &base_policy),
                Err(AblationError::WorkMemoryBudgetExceeded { .. })
            ));
        }
        let mut cfg = verified.config.clone();
        cfg.simulation.sobol_critical_hashrate_fraction = 0.5;
        let mut tracker = CoalitionPathTracker::init(&cfg, EngineAblationMask::ALL_DISABLED, 2)?;
        tracker.initial_active_ehs = 16.0;
        tracker.state.engine5.corporate_treasuries.clear();
        tracker.state.engine2_settlement.cohorts[0].permanently_insolvent = true;
        for (minimum, indicator) in [(7.0, 1.0), (8.0, 0.0), (9.0, 0.0)] {
            tracker.min_active_ehs = minimum;
            let values = tracker.finalize_estimands(&cfg);
            assert_eq!(values[0], indicator);
            assert_eq!(values[1], minimum / 16.0);
            assert_eq!(values[6], 1.0 / cfg.engine2_miners.cohorts.len() as f64);
            assert_eq!(values[7], 0.0);
        }
        tracker.total_fee_revenue_btc = f64::NAN;
        assert!(matches!(
            finalize_path_trackers(&cfg, &[tracker]),
            Err(AblationError::NonFiniteStatistic { .. })
        ));

        // (a) Combined large-W / many-path arithmetic lower bound (no 50k-path execution).
        // Baseline dimensions except W = (1 << 23) - 1, initial_signaled_blocks_in_window = 0,
        // rayon_threads = 1, paths = 50_000. Both designs must strictly exceed their independent
        // simultaneous payload + FIFO lower bound in Phase A, and an intermediate 220 MB budget
        // (above the pre-fix ~210.6 MB estimate but below the true 232.6 MB live bound) must fail.
        let mut combined_cfg = verified.config.clone();
        let w = (1_u32 << 23) - 1;
        combined_cfg
            .engine3_pool_governance
            .soft_fork_signaling
            .signaling_window_blocks = w;
        combined_cfg
            .engine3_pool_governance
            .soft_fork_signaling
            .initial_signaled_blocks_in_window = 0;
        let paths_50k = 50_000_usize;
        let mut p17_50k = base_policy.clone();
        p17_50k.design_mode = AblationDesignMode::LeaveOneAndTwoOut17;
        p17_50k.override_paths = Some(paths_50k as u32);
        let mut p32_50k = base_policy.clone();
        p32_50k.design_mode = AblationDesignMode::FullFactorial32;
        p32_50k.override_paths = Some(paths_50k as u32);
        let est_17_combined =
            estimate_ablation_workspace_bytes(&combined_cfg, paths_50k, 17, None, &p17_50k)?;
        let est_32_combined =
            estimate_ablation_workspace_bytes(&combined_cfg, paths_50k, 32, None, &p32_50k)?;
        let lb_17 = 18_usize * (w as usize) + (paths_50k - 1) * (17 * 12 * 8);
        let lb_32 = 33_usize * (w as usize) + (paths_50k - 1) * (32 * 12 * 8);
        assert_eq!(lb_17, 232_593_294);
        assert!(
            est_17_combined > lb_17,
            "est_17_combined={est_17_combined} <= lb_17={lb_17}"
        );
        assert!(
            est_32_combined > lb_32,
            "est_32_combined={est_32_combined} <= lb_32={lb_32}"
        );
        assert!(est_32_combined > est_17_combined);
        let mut mid_budget = p17_50k.clone();
        mid_budget.max_workspace_bytes = 220_000_000;
        assert!(matches!(
            preflight_workspace_bytes(&combined_cfg, paths_50k, 17, None, &mid_budget),
            Err(AblationError::WorkMemoryBudgetExceeded { .. })
        ));
        let mut ok_budget = p17_50k;
        ok_budget.max_workspace_bytes = est_17_combined;
        preflight_workspace_bytes(&combined_cfg, paths_50k, 17, None, &ok_budget)?;

        // (b) Many paths comparing FullFactorial32 vs LeaveOneAndTwoOut17: Phase C Shapley adds
        // 240 * paths bytes simultaneously with path_data, total_retained, samples_buf, diff_buf,
        // quantile sorting scratch, and SE expansion scratch (even after slots is dropped).
        let many_paths = 1_000_000_usize;
        let mut p17 = base_policy.clone();
        p17.design_mode = AblationDesignMode::LeaveOneAndTwoOut17;
        p17.override_paths = Some(many_paths as u32);
        let mut p32 = base_policy.clone();
        p32.design_mode = AblationDesignMode::FullFactorial32;
        p32.override_paths = Some(many_paths as u32);
        let est_17_real =
            estimate_ablation_workspace_bytes(&verified.config, many_paths, 17, None, &p17)?;
        let est_17_same_c =
            estimate_ablation_workspace_bytes(&verified.config, many_paths, 32, None, &p17)?;
        let est_32_same_c =
            estimate_ablation_workspace_bytes(&verified.config, many_paths, 32, None, &p32)?;
        let retained_32 = many_paths * 32 * (ESTIMAND_COUNT + 3) * core::mem::size_of::<f64>();
        let phase_c_path_data = layout_array_bytes::<PathAblationResult>(many_paths, "test_pd")?;
        let phase_c_shapley_lb = many_paths * 240;
        let phase_c_se_scratch_lb = (5 * many_paths + 4) * core::mem::size_of::<f64>();
        let independent_phase_c_32_lb = phase_c_path_data
            + retained_32
            + 5 * many_paths * core::mem::size_of::<f64>()
            + phase_c_se_scratch_lb
            + phase_c_shapley_lb;
        assert!(
            est_32_same_c >= independent_phase_c_32_lb,
            "est_32={est_32_same_c} < independent_phase_c_32_lb={independent_phase_c_32_lb}"
        );
        // Verify Phase C with 240 B/path Shapley arrays exceeds the 17-mode policy on both 32 and 17 masks.
        assert!(
            est_32_same_c > est_17_same_c,
            "est_32={est_32_same_c} should exceed est_17_same_c={est_17_same_c}"
        );
        assert!(
            est_32_same_c > est_17_real,
            "est_32={est_32_same_c} should exceed est_17_real={est_17_real}"
        );

        // (c) Conditioned Regime 2 substeps take max(open, closed) Stage 0 transient so closed
        // equity days calling unconditional jump bridges are always covered.
        let est_fwd =
            estimate_ablation_workspace_bytes(&verified.config, 1, 17, None, &base_policy)?;
        let est_r2_small_k =
            estimate_ablation_workspace_bytes(&verified.config, 1, 17, Some(1), &base_policy)?;
        assert!(
            est_r2_small_k >= est_fwd,
            "est_r2_small_k={est_r2_small_k} < est_fwd={est_fwd}"
        );
        let mut r2_cfg = verified.config.clone();
        r2_cfg.simulation.max_step_rng_words = 128;
        let est_fwd_small_rng =
            estimate_ablation_workspace_bytes(&r2_cfg, 1, 17, None, &base_policy)?;
        let est_r2_k = estimate_ablation_workspace_bytes(&r2_cfg, 1, 17, Some(1024), &base_policy)?;
        assert!(est_r2_k > est_fwd_small_rng);
        assert!(est_fwd >= est_fwd_small_rng);

        // Just-below / at-bound preflight decisions on the real verified scenario.
        let exact_budget =
            estimate_ablation_workspace_bytes(&verified.config, 1, 17, None, &base_policy)?;
        let mut below = base_policy.clone();
        below.max_workspace_bytes = exact_budget - 1;
        assert!(matches!(
            execute_matched_stream_ablation(&verified, &below),
            Err(AblationError::WorkMemoryBudgetExceeded { .. })
        ));
        let mut at_bound = base_policy;
        at_bound.max_workspace_bytes = exact_budget;
        let report = execute_matched_stream_ablation(&verified, &at_bound)?;
        report.verify_untampered()?;

        // (d) One-crossing retarget minimum capacity floor (RawVec::MIN_NON_ZERO_CAP = 4):
        // starting at intra_epoch_blocks = 2015 of 2016 with max_blocks_per_step = 1 still crosses
        // once and grows Vec<EpochRetargetEvent> to capacity 4 (160 B for 40-byte event).
        let mut one_cross_cfg = verified.config.clone();
        one_cross_cfg.engine1_daa.epoch_blocks = 2_016;
        one_cross_cfg.engine1_daa.initial_intra_epoch_blocks = 2_015;
        one_cross_cfg.engine1_daa.initial_epoch_elapsed_seconds =
            2_015.0 * one_cross_cfg.engine1_daa.target_block_seconds;
        let eq_ehs = crate::engine1::derive_equilibrium_hashrate_ehs(
            one_cross_cfg.engine1_daa.initial_difficulty,
            one_cross_cfg.engine1_daa.target_block_seconds,
        )?;
        let mut e1_state = crate::engine1::Engine1State::from_config(&one_cross_cfg.engine1_daa)?;
        let lambda_blk = 1.0 / one_cross_cfg.engine1_daa.target_block_seconds;
        let mut probe_rng = StepStageRng::new(
            &[0x11_u8; 32],
            0,
            RngStageId::Stage1Engine1Daa,
            0,
            one_cross_cfg.simulation.max_step_rng_words,
        );
        let tau1 = probe_rng.sample_exponential(lambda_blk)?;
        let tau2 = probe_rng.sample_exponential(lambda_blk)?;
        let exact_one_block_step_seconds = tau1 + 0.5 * tau2;
        let mut rng = StepStageRng::new(
            &[0x11_u8; 32],
            0,
            RngStageId::Stage1Engine1Daa,
            0,
            one_cross_cfg.simulation.max_step_rng_words,
        );
        let out = advance_engine1_continuous_daa_proxy_step(
            &one_cross_cfg.engine1_daa,
            &mut e1_state,
            eq_ehs,
            0.0,
            eq_ehs,
            0.25,
            0.25,
            exact_one_block_step_seconds,
            1,
            &mut rng,
        )?;
        assert_eq!(out.blocks_mined, 1);
        assert_eq!(out.retargets.len(), 1);
        assert_eq!(out.retargets.capacity(), 4);
        assert_eq!(core::mem::size_of::<EpochRetargetEvent>(), 40);
        let actual_retarget_bytes =
            out.retargets.capacity() * core::mem::size_of::<EpochRetargetEvent>();
        assert_eq!(actual_retarget_bytes, 160);
        let modeled_retarget_bytes = stage1_retarget_bytes(1, 2_016)?;
        assert_eq!(modeled_retarget_bytes, 160);
        assert!(modeled_retarget_bytes >= actual_retarget_bytes);
        Ok(())
    }
}
