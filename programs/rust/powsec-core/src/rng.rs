//! Domain-separated `(path, stage, step)` `ChaCha20Rng` streams, deterministic word-budget
//! ceilings, and cross-platform `libm`-backed random variate samplers (`CONCEPT.md` §3.1,
//! `PSM-REQ-001`, `PSM-REQ-002`, `PSM-REQ-008`, Gate `M2.2`).
//!
//! Every stochastic stage (`0, 1, 2, 4, 5`) derives an isolated 256-bit `ChaCha20` key via
//! FIPS 180-4 SHA-256 domain separation starting at Bernstein word offset `0` (`stream_id = 0`).
//! Stage 3 (Engine 2 miner dispatch and balance-sheet accounting) is strictly deterministic and
//! cannot instantiate a [`StepStageRng`] by type construction.

use core::f64::consts::{PI, TAU};
use core::fmt;

use rand_chacha::ChaCha20Rng;
use rand_chacha::rand_core::{Rng, SeedableRng};

use crate::sha256::sha256_bytes;

/// Versioned domain-separation prefix for coupled neural learner `ChaCha20Rng` keys.
const NEURAL_KEY_DOMAIN_PREFIX: &[u8; 17] = b"powsec-v2-neural\0";

/// Wire layout: domain, 32-byte seed, then little-endian network, fold, and role IDs.
const NEURAL_KEY_PREIMAGE_LEN: usize = NEURAL_KEY_DOMAIN_PREFIX.len() + 32 + 8 + 8 + 8;

/// Purpose-separated deterministic `ChaCha20Rng` stream roles for the coupled neural learner.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub(crate) enum NeuralStreamRole {
    /// Stream 1: initial topology, shuffled ring, and neurogenesis edge wiring.
    TopologyAndGrowth = 1,
    /// Stream 2: initial sparse weights, readouts, fixed error feedback, and newborn weights.
    InitialWeights = 2,
    /// Stream 3: training sample-order scheduling and permuted-target control draws.
    SampleOrder = 3,
}

/// Derives an isolated domain-separated `ChaCha20Rng` stream for the coupled neural learner
/// keyed by `(master_seed, network_id, fold_id, role)` via FIPS 180-4 SHA-256.
pub(crate) fn neural_role_stream(
    seed: [u8; 32],
    network_id: u64,
    fold_id: u64,
    role: NeuralStreamRole,
) -> ChaCha20Rng {
    let mut preimage = [0u8; NEURAL_KEY_PREIMAGE_LEN];
    preimage[..17].copy_from_slice(NEURAL_KEY_DOMAIN_PREFIX);
    preimage[17..49].copy_from_slice(&seed);
    preimage[49..57].copy_from_slice(&network_id.to_le_bytes());
    preimage[57..65].copy_from_slice(&fold_id.to_le_bytes());
    preimage[65..73].copy_from_slice(&(role as u64).to_le_bytes());
    ChaCha20Rng::from_seed(sha256_bytes(&preimage))
}

/// Versioned domain-separation prefix for per-`(path, stage, step)` `ChaCha20Rng` keys
/// (`CONCEPT.md` §3.1: `"powsec-v2-rng\x00"`).
const RNG_KEY_DOMAIN_PREFIX: &[u8; 14] = b"powsec-v2-rng\0";

/// Versioned domain-separation prefix for replicate-indexed Sobol Owen-scramble keys
/// (`CONCEPT.md` §3.1: `"powsec-v2-sobol\x00"`).
const SOBOL_KEY_DOMAIN_PREFIX: &[u8; 16] = b"powsec-v2-sobol\0";

/// Number of IEEE-754 binary64 significand bits (`53`), defining the $2^{-53}$ dyadic uniform grid.
const F64_SIGNIFICAND_BITS: u32 = 53;

/// Shift converting a `u64` draw into `53` uniform high bits (`64 - 53 = 11`).
const U64_TO_F64_SHIFT: u32 = u64::BITS - F64_SIGNIFICAND_BITS;

/// Exact dyadic unit step $2^{-53}$ for binary64 uniform generation.
const DYADIC_2_POW_NEG_53: f64 = 1.0 / ((1_u64 << F64_SIGNIFICAND_BITS) as f64);

/// Exact integer precision limit $2^{53}$ of IEEE-754 binary64 for discrete count distributions.
const MAX_EXACT_F64_INTEGER_MEAN: f64 = (1_u64 << F64_SIGNIFICAND_BITS) as f64;

/// Crossover rate $\mu = 10$ between exact single-uniform CDF inversion and Wolfgang Hörmann's
/// (1993) exact transformed-rejection algorithm (`PTRS`, valid for all $\mu \ge 10$).
const POISSON_PTRS_THRESHOLD: f64 = 10.0;

/// Crossover integer $k = 32$ above which cancellation-free 7th-order Stirling expansion
/// evaluates $\ln \mathbb{P}_{\text{Pois}}(k; \mu)$ within `< 2.5e-17` truncation error.
const STIRLING_LOG_PMF_MIN_K: u64 = 32;

/// Pipeline stage identifier across the six-stage causal step loop (`CONCEPT.md` §2.1, Table 1).
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub enum StageId {
    /// Stage 0: Exogenous bivariate Merton jump-diffusion and Brownian-bridge low (`s = 0`).
    Stage0Exogenous = 0,
    /// Stage 1: Engine 1 discrete difficulty adjustment and Poisson block splitting (`s = 1`).
    Stage1Engine1Daa = 1,
    /// Stage 2: Engine 4 fluid-weight priority fee clearing and mempool eviction (`s = 2`).
    Stage2Engine4Fees = 2,
    /// Stage 3: Engine 2 deterministic miner balance-sheet update and dispatch (`s = 3`).
    Stage3Engine2Miners = 3,
    /// Stage 4: Engine 3 pool concentration, SV2 template bounds, and soft-fork signaling (`s = 4`).
    Stage4Engine3Governance = 4,
    /// Stage 5: Engine 5 institutional liquidity cascade and post-settlement commit (`s = 5`).
    Stage5Engine5Cascade = 5,
}

impl StageId {
    /// Returns the numeric stage code $s \in \{0, 1, 2, 3, 4, 5\}$.
    #[must_use]
    pub const fn as_u32(self) -> u32 {
        self as u32
    }
}

impl fmt::Display for StageId {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        let label = match self {
            Self::Stage0Exogenous => "stage 0 (exogenous shock driver)",
            Self::Stage1Engine1Daa => "stage 1 (engine 1 DAA and blocks)",
            Self::Stage2Engine4Fees => "stage 2 (engine 4 fee clearing)",
            Self::Stage3Engine2Miners => "stage 3 (engine 2 miner dispatch)",
            Self::Stage4Engine3Governance => "stage 4 (engine 3 pool governance)",
            Self::Stage5Engine5Cascade => "stage 5 (engine 5 liquidity cascade)",
        };
        f.write_str(label)
    }
}

/// Subset of pipeline stages permitted to own a stochastic `ChaCha20Rng` stream (`CONCEPT.md`
/// §3.1, Table 2; excludes deterministic Stage 3 by construction).
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub enum RngStageId {
    /// Stage 0 exogenous shock driver ($K_{m,0,n}$).
    Stage0Exogenous = 0,
    /// Stage 1 Engine 1 DAA and block arrivals ($K_{m,1,n}$).
    Stage1Engine1Daa = 1,
    /// Stage 2 Engine 4 fee-market arrivals ($K_{m,2,n}$).
    Stage2Engine4Fees = 2,
    /// Stage 4 Engine 3 version-bit signaling indicators ($K_{m,4,n}$).
    Stage4Engine3Governance = 4,
    /// Stage 5 Engine 5 narrative shock arrivals ($K_{m,5,n}$).
    Stage5Engine5Cascade = 5,
}

impl RngStageId {
    /// Returns the canonical 32-bit stage discriminator encoded as `le32(s)` in $K_{m,s,n}$.
    #[must_use]
    pub const fn as_u32(self) -> u32 {
        self as u32
    }

    /// Converts this stochastic stage discriminator into the general [`StageId`].
    #[must_use]
    pub const fn into_stage_id(self) -> StageId {
        match self {
            Self::Stage0Exogenous => StageId::Stage0Exogenous,
            Self::Stage1Engine1Daa => StageId::Stage1Engine1Daa,
            Self::Stage2Engine4Fees => StageId::Stage2Engine4Fees,
            Self::Stage4Engine3Governance => StageId::Stage4Engine3Governance,
            Self::Stage5Engine5Cascade => StageId::Stage5Engine5Cascade,
        }
    }
}

impl From<RngStageId> for StageId {
    fn from(value: RngStageId) -> Self {
        value.into_stage_id()
    }
}

/// Typed runtime errors emitted by `powsec-core` simulation engines and PRNG budget guards
/// (`CONCEPT.md` §§2.3–2.7, 3.1, 4.1; `ENG-019`).
#[non_exhaustive]
#[derive(Debug, Clone, PartialEq)]
pub enum SimulationError {
    /// Stage 1 block arrivals exceeded `simulation.max_blocks_per_step` before residual step
    /// time reached zero (`CONCEPT.md` §3.1).
    StepBlockBudgetExceeded {
        /// Zero-based Monte Carlo trajectory index $m$.
        path_index: u64,
        /// Zero-based step index $n$.
        step_index: u64,
        /// Configured `simulation.max_blocks_per_step` ceiling $K_{\max,\text{step}}$.
        max_blocks_per_step: u32,
    },
    /// Per-`(path, stage, step)` `ChaCha20Rng` 32-bit word consumption exceeded
    /// `simulation.max_step_rng_words` (`CONCEPT.md` §3.1).
    StepRngWordBudgetExceeded {
        /// Zero-based Monte Carlo trajectory index $m$.
        path_index: u64,
        /// Pipeline stage that exceeded its word budget.
        stage: StageId,
        /// Zero-based step index $n$.
        step_index: u64,
        /// Attempted cumulative 32-bit word position (`> u128::from(max_step_rng_words)`).
        words_consumed: u128,
        /// Configured `simulation.max_step_rng_words` ceiling $W_{\max,\text{rng}}$.
        max_step_rng_words: u32,
    },
    /// Conditioned `M3` Stage 0 conjugate Poisson-Gaussian posterior could not certify omitted
    /// tail mass within `posterior_jump_tail_mass_tol` at `max_posterior_jump_count`
    /// (`CONCEPT.md` §4.1).
    PosteriorJumpTruncationExceeded {
        /// Zero-based Monte Carlo trajectory index $m$.
        path_index: u64,
        /// Zero-based step index $n$.
        step_index: u64,
        /// Configured `exogenous_factors.max_posterior_jump_count` hard cap $N_{J,\max}$.
        max_posterior_jump_count: u32,
    },
    /// Caller supplied a [`StepStageRng`] initialized for a different pipeline stage than the
    /// invoked engine stage.
    StageRngMismatch {
        /// Expected stochastic stage for the engine routine.
        expected: RngStageId,
        /// Actual stage attached to the supplied [`StepStageRng`].
        actual: RngStageId,
    },
    /// Step duration in seconds must be finite and strictly positive.
    InvalidStepDurationSeconds {
        /// Supplied invalid step duration in seconds.
        step_seconds: f64,
    },
    /// Distribution rate or probability parameter violated its mathematical domain.
    InvalidDistributionParameter {
        /// Pipeline stage requesting the sample.
        stage: StageId,
        /// Human-readable description of the violated distribution domain.
        detail: &'static str,
    },
    /// Active or idle fleet hashrate input was negative or non-finite.
    InvalidActiveHashrate {
        /// Supplied invalid hashrate in `EH/s`.
        hashrate_ehs: f64,
    },
    /// Engine 1 consensus state or configuration precondition failed.
    InvalidDifficultyState {
        /// Static description of the violated consensus invariant.
        detail: &'static str,
    },
    /// Engine 4 fee-market state or configuration precondition failed.
    InvalidFeeMarketState {
        /// Static description of the violated fee-market invariant.
        detail: &'static str,
    },
    /// Step duration in hours must be finite and strictly positive in `(0.0, 24.0]`.
    InvalidStepDurationHours {
        /// Supplied invalid step duration in hours.
        step_hours: f64,
    },
    /// Stage 0 exogenous shock driver state or configuration precondition failed.
    InvalidExogenousState {
        /// Static description of the violated Stage 0 invariant.
        detail: &'static str,
    },
    /// Engine 2 miner balance-sheet or dispatch state precondition failed.
    InvalidMinerState {
        /// Static description of the violated Engine 2 invariant.
        detail: &'static str,
    },
    /// Engine 3 pool-governance state or routing precondition failed.
    InvalidGovernanceState {
        /// Static description of the violated governance or routing invariant.
        detail: &'static str,
    },
    /// Engine 5 liquidity-cascade, OTC, or corporate-treasury precondition failed.
    InvalidLiquidityCascadeState {
        /// Static description of the violated Engine 5 invariant.
        detail: &'static str,
    },
    /// Step-level cash, BTC inventory, or OTC buffer conservation failed runtime verification.
    ConservationViolation {
        /// Pipeline stage where conservation verification failed.
        stage: StageId,
        /// Static description of the violated conservation identity.
        detail: &'static str,
    },
    /// An intermediate floating-point quantity overflowed finite IEEE-754 `f64` arithmetic.
    NonFiniteArithmetic {
        /// Pipeline stage where non-finite arithmetic occurred.
        stage: StageId,
        /// Static description of the overflowing expression.
        detail: &'static str,
    },
}

impl fmt::Display for SimulationError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::StepBlockBudgetExceeded {
                path_index,
                step_index,
                max_blocks_per_step,
            } => write!(
                f,
                "Stage 1 block arrivals on path {path_index}, step {step_index} exceeded max_blocks_per_step ({max_blocks_per_step})."
            ),
            Self::StepRngWordBudgetExceeded {
                path_index,
                stage,
                step_index,
                words_consumed,
                max_step_rng_words,
            } => write!(
                f,
                "ChaCha20Rng word consumption ({words_consumed}) on path {path_index}, {stage}, step {step_index} exceeded max_step_rng_words ({max_step_rng_words})."
            ),
            Self::PosteriorJumpTruncationExceeded {
                path_index,
                step_index,
                max_posterior_jump_count,
            } => write!(
                f,
                "Conditioned jump posterior on path {path_index}, step {step_index} exceeded max_posterior_jump_count ({max_posterior_jump_count})."
            ),
            Self::StageRngMismatch { expected, actual } => write!(
                f,
                "Engine expected RNG stream for {}, but received {}.",
                expected.into_stage_id(),
                actual.into_stage_id()
            ),
            Self::InvalidStepDurationSeconds { step_seconds } => write!(
                f,
                "Step duration in seconds ({step_seconds}) must be finite and strictly positive."
            ),
            Self::InvalidStepDurationHours { step_hours } => write!(
                f,
                "Step duration in hours ({step_hours}) must be finite and lie in (0.0, 24.0]."
            ),
            Self::InvalidDistributionParameter { stage, detail } => {
                write!(f, "Invalid random variate parameter in {stage}: {detail}")
            }
            Self::InvalidActiveHashrate { hashrate_ehs } => write!(
                f,
                "Fleet hashrate ({hashrate_ehs} EH/s) must be finite and non-negative."
            ),
            Self::InvalidDifficultyState { detail } => {
                write!(f, "Invalid Engine 1 difficulty state: {detail}")
            }
            Self::InvalidFeeMarketState { detail } => {
                write!(f, "Invalid Engine 4 fee-market state: {detail}")
            }
            Self::InvalidExogenousState { detail } => {
                write!(f, "Invalid Stage 0 exogenous state: {detail}")
            }
            Self::InvalidMinerState { detail } => {
                write!(f, "Invalid Engine 2 miner state: {detail}")
            }
            Self::InvalidGovernanceState { detail } => {
                write!(f, "Invalid Engine 3 governance state: {detail}")
            }
            Self::InvalidLiquidityCascadeState { detail } => {
                write!(f, "Invalid Engine 5 liquidity cascade state: {detail}")
            }
            Self::ConservationViolation { stage, detail } => {
                write!(f, "Conservation violation in {stage}: {detail}")
            }
            Self::NonFiniteArithmetic { stage, detail } => {
                write!(f, "Non-finite IEEE-754 arithmetic in {stage}: {detail}")
            }
        }
    }
}

impl std::error::Error for SimulationError {}

/// Derives the domain-separated 256-bit `ChaCha20Rng` key
/// $K_{m,s,n} = \operatorname{SHA-256}(\texttt{"powsec-v2-rng\x00"} \parallel K_0 \parallel \operatorname{le64}(m) \parallel \operatorname{le32}(s) \parallel \operatorname{le64}(n))$
/// (`CONCEPT.md` §3.1).
///
/// # Guarantees
///
/// Deterministic, pure, total function returning an exact 32-byte FIPS 180-4 SHA-256 digest
/// collision-isolated from [`derive_sobol_scramble_key`] by its NUL-terminated versioned label.
///
/// # Caller requirements
///
/// `master_seed` ($K_0$) must be the decoded 32-byte scenario seed (`SimulationControlConfig::master_seed`).
///
/// # Errors
///
/// Infallible.
///
/// # Cancellation and commit point
///
/// Pure stack computation with no external I/O or shared state mutation.
///
/// # Non-guarantees
///
/// Key derivation does not enforce per-step word budgets; wrap the key in [`StepStageRng`] to
/// enforce `max_step_rng_words`.
///
/// # Examples
///
/// ```
/// use powsec_core::rng::{RngStageId, derive_step_stage_key};
///
/// let master = [0x26_u8; 32];
/// let k_s1_step0 = derive_step_stage_key(&master, 0, RngStageId::Stage1Engine1Daa, 0);
/// let k_s1_step1 = derive_step_stage_key(&master, 0, RngStageId::Stage1Engine1Daa, 1);
/// assert_ne!(k_s1_step0, k_s1_step1);
/// ```
#[must_use]
pub fn derive_step_stage_key(
    master_seed: &[u8; 32],
    path_index: u64,
    stage: RngStageId,
    step_index: u64,
) -> [u8; 32] {
    let mut preimage = [0_u8; 66];
    preimage[..14].copy_from_slice(RNG_KEY_DOMAIN_PREFIX);
    preimage[14..46].copy_from_slice(master_seed);
    preimage[46..54].copy_from_slice(&path_index.to_le_bytes());
    preimage[54..58].copy_from_slice(&stage.as_u32().to_le_bytes());
    preimage[58..66].copy_from_slice(&step_index.to_le_bytes());
    sha256_bytes(&preimage)
}

/// Derives the domain-separated 256-bit Owen-scramble replicate key
/// $K_{\text{sobol},r} = \operatorname{SHA-256}(\texttt{"powsec-v2-sobol\x00"} \parallel K_0 \parallel \operatorname{le32}(r))$
/// (`CONCEPT.md` §3.1).
///
/// # Guarantees
///
/// Deterministic, pure, total function returning an exact 32-byte FIPS 180-4 SHA-256 digest
/// collision-isolated from [`derive_step_stage_key`] by its NUL-terminated versioned label.
///
/// # Caller requirements
///
/// `master_seed` ($K_0$) must be the decoded 32-byte scenario seed and `replicate` ($r$) the
/// scramble replicate index ($r \in \{1, \dots, R_{\text{scram}}\}$).
///
/// # Errors
///
/// Infallible.
///
/// # Cancellation and commit point
///
/// Pure stack computation with no external I/O or shared state mutation.
///
/// # Non-guarantees
///
/// Does not construct the scrambled Sobol net itself (`Gate M2.4`).
///
/// # Examples
///
/// ```
/// use powsec_core::rng::derive_sobol_scramble_key;
///
/// let master = [0x11_u8; 32];
/// assert_ne!(
///     derive_sobol_scramble_key(&master, 1),
///     derive_sobol_scramble_key(&master, 2)
/// );
/// ```
#[must_use]
pub fn derive_sobol_scramble_key(master_seed: &[u8; 32], replicate: u32) -> [u8; 32] {
    let mut preimage = [0_u8; 52];
    preimage[..16].copy_from_slice(SOBOL_KEY_DOMAIN_PREFIX);
    preimage[16..48].copy_from_slice(master_seed);
    preimage[48..52].copy_from_slice(&replicate.to_le_bytes());
    sha256_bytes(&preimage)
}

/// Per-`(path, stage, step)` Bernstein 20-round `ChaCha20Rng` wrapper enforcing
/// `max_step_rng_words` and providing cross-platform `libm`-backed variate samplers
/// (`CONCEPT.md` §3.1, `PRIOR-ART-EVALUATION.md` §4 Guardrail 9).
///
/// # Guarantees
///
/// - Seeded exclusively from the full 256-bit SHA-256 key [`derive_step_stage_key`] via
///   [`SeedableRng::from_seed`] (never via `seed_from_u64` PCG expansion), starting at Bernstein
///   64-bit block counter `0` (`word_pos == 0`) and 64-bit stream identifier `0`.
/// - Every word draw verifies `rng.get_word_pos() + words_needed <= u128::from(max_step_rng_words)`
///   prior to advancing the underlying stream, guaranteeing `words_consumed() <= u128::from(max_step_rng_words)`
///   at all times and returning [`SimulationError::StepRngWordBudgetExceeded`] deterministically on overflow.
/// - All transcendental functions route through pure-Rust `libm` without implicit FMA contraction.
///
/// # Caller requirements
///
/// Construct one fresh [`StepStageRng`] per `(path_index, stage, step_index)` using the scenario's
/// `master_seed` and `max_step_rng_words`.
///
/// # Errors
///
/// Sampling methods return [`SimulationError::StepRngWordBudgetExceeded`] when a draw would exceed
/// `max_step_rng_words`, or [`SimulationError::InvalidDistributionParameter`] if a rate, mean, or
/// probability argument violates its mathematical domain.
///
/// # Cancellation and commit point
///
/// When [`SimulationError::StepRngWordBudgetExceeded`] is returned, the underlying `ChaCha20Rng`
/// word position is not advanced past `max_step_rng_words`.
///
/// # Non-guarantees
///
/// Designed for reproducible Monte Carlo simulation under scenario seeds, not for OS-entropy
/// secret key generation.
///
/// # Examples
///
/// ```
/// use powsec_core::rng::{RngStageId, StepStageRng};
///
/// let master = [0x42_u8; 32];
/// let mut rng = StepStageRng::new(&master, 0, RngStageId::Stage1Engine1Daa, 0, 64);
/// assert_eq!(rng.words_consumed(), 0);
/// let u = rng.sample_uniform_open0_closed1().unwrap();
/// assert!(u > 0.0 && u <= 1.0);
/// assert_eq!(rng.words_consumed(), 2);
/// ```
#[derive(Debug, Clone)]
pub struct StepStageRng {
    rng: ChaCha20Rng,
    derived_key: [u8; 32],
    path_index: u64,
    stage: RngStageId,
    step_index: u64,
    max_step_rng_words: u32,
}

impl StepStageRng {
    /// Derives $K_{m,s,n}$ and initializes a fresh `ChaCha20Rng` at Bernstein word offset `0`
    /// and stream identifier `0`.
    #[must_use]
    pub fn new(
        master_seed: &[u8; 32],
        path_index: u64,
        stage: RngStageId,
        step_index: u64,
        max_step_rng_words: u32,
    ) -> Self {
        let derived_key = derive_step_stage_key(master_seed, path_index, stage, step_index);
        let rng = ChaCha20Rng::from_seed(derived_key);
        Self {
            rng,
            derived_key,
            path_index,
            stage,
            step_index,
            max_step_rng_words,
        }
    }

    /// Returns the zero-based Monte Carlo trajectory index $m$.
    #[must_use]
    pub const fn path_index(&self) -> u64 {
        self.path_index
    }

    /// Returns the stochastic stage discriminator $s$.
    #[must_use]
    pub const fn stage(&self) -> RngStageId {
        self.stage
    }

    /// Returns the zero-based step index $n$.
    #[must_use]
    pub const fn step_index(&self) -> u64 {
        self.step_index
    }

    /// Returns the configured 32-bit word consumption ceiling $W_{\max,\text{rng}}$.
    #[must_use]
    pub const fn max_step_rng_words(&self) -> u32 {
        self.max_step_rng_words
    }

    /// Returns the derived 256-bit stream key $K_{m,s,n}$.
    #[must_use]
    pub const fn derived_key(&self) -> &[u8; 32] {
        &self.derived_key
    }

    /// Returns the exact number of 32-bit `ChaCha20` words consumed so far (`rng.get_word_pos()`).
    #[must_use]
    pub fn words_consumed(&self) -> u128 {
        self.rng.get_word_pos()
    }

    /// Returns the Bernstein 64-bit stream identifier (`0` for all canonical `powsec-core` streams).
    #[must_use]
    pub fn stream_id(&self) -> u64 {
        self.rng.get_stream()
    }

    /// Verifies that this stream was constructed for `expected_stage`.
    ///
    /// # Errors
    ///
    /// Returns [`SimulationError::StageRngMismatch`] if `self.stage != expected_stage`.
    pub const fn ensure_stage(&self, expected_stage: RngStageId) -> Result<(), SimulationError> {
        if self.stage as u32 != expected_stage as u32 {
            return Err(SimulationError::StageRngMismatch {
                expected: expected_stage,
                actual: self.stage,
            });
        }
        Ok(())
    }

    fn reserve_words(&self, words: u128) -> Result<(), SimulationError> {
        let attempted = self.rng.get_word_pos().saturating_add(words);
        if attempted > u128::from(self.max_step_rng_words) {
            return Err(SimulationError::StepRngWordBudgetExceeded {
                path_index: self.path_index,
                stage: self.stage.into_stage_id(),
                step_index: self.step_index,
                words_consumed: attempted,
                max_step_rng_words: self.max_step_rng_words,
            });
        }
        Ok(())
    }

    /// Draws one 32-bit unsigned word (`+1` word consumed).
    ///
    /// # Errors
    ///
    /// Returns [`SimulationError::StepRngWordBudgetExceeded`] if advancing by `1` word would exceed
    /// `max_step_rng_words`.
    pub fn next_u32(&mut self) -> Result<u32, SimulationError> {
        self.reserve_words(1)?;
        Ok(self.rng.next_u32())
    }

    /// Draws one 64-bit unsigned word (`+2` 32-bit words consumed).
    ///
    /// # Errors
    ///
    /// Returns [`SimulationError::StepRngWordBudgetExceeded`] if advancing by `2` words would exceed
    /// `max_step_rng_words`.
    pub fn next_u64(&mut self) -> Result<u64, SimulationError> {
        self.reserve_words(2)?;
        Ok(self.rng.next_u64())
    }

    /// Samples a 53-bit dyadic uniform variate $U \in [0, 1)$ (`+2` words consumed).
    ///
    /// # Errors
    ///
    /// Returns [`SimulationError::StepRngWordBudgetExceeded`] if advancing by `2` words would exceed
    /// `max_step_rng_words`.
    pub fn sample_uniform_closed0_open1(&mut self) -> Result<f64, SimulationError> {
        let bits = self.next_u64()? >> U64_TO_F64_SHIFT;
        Ok((bits as f64) * DYADIC_2_POW_NEG_53)
    }

    /// Samples a strictly positive 53-bit dyadic uniform variate $U \in (0, 1]$ (`+2` words consumed),
    /// ensuring $\ln(U) \in [-53\ln 2, 0]$ is always finite.
    ///
    /// # Errors
    ///
    /// Returns [`SimulationError::StepRngWordBudgetExceeded`] if advancing by `2` words would exceed
    /// `max_step_rng_words`.
    pub fn sample_uniform_open0_closed1(&mut self) -> Result<f64, SimulationError> {
        let bits = (self.next_u64()? >> U64_TO_F64_SHIFT) + 1;
        Ok((bits as f64) * DYADIC_2_POW_NEG_53)
    }

    /// Samples an exponential interarrival time $\delta\tau = -\ln(U) / \lambda \ge 0$ (`+2` words
    /// consumed) via `libm::log` (`CONCEPT.md` §2.3).
    ///
    /// # Errors
    ///
    /// Returns [`SimulationError::InvalidDistributionParameter`] if `rate` is non-finite or `<= 0.0`,
    /// [`SimulationError::StepRngWordBudgetExceeded`] if the word ceiling is exceeded, or
    /// [`SimulationError::NonFiniteArithmetic`] if division overflows finite `f64`.
    pub fn sample_exponential(&mut self, rate: f64) -> Result<f64, SimulationError> {
        let stage_id = self.stage.into_stage_id();
        if !rate.is_finite() || rate <= 0.0 {
            return Err(SimulationError::InvalidDistributionParameter {
                stage: stage_id,
                detail: "exponential rate must be finite and strictly positive",
            });
        }
        let u = self.sample_uniform_open0_closed1()?;
        let neg_ln_u = if u == 1.0 { 0.0 } else { -libm::log(u) };
        let delta = neg_ln_u / rate;
        if !delta.is_finite() {
            return Err(SimulationError::NonFiniteArithmetic {
                stage: stage_id,
                detail: "exponential interarrival draw overflowed finite f64",
            });
        }
        Ok(delta)
    }

    /// Samples a $\operatorname{Bernoulli}(p)$ indicator (`+2` words consumed) for $p \in [0, 1]$.
    ///
    /// Consumes exactly one uniform draw in $[0, 1)$ for all $p \in [0, 1]$, returning `false`
    /// identically at $p = 0$ and `true` identically at $p = 1$.
    ///
    /// # Errors
    ///
    /// Returns [`SimulationError::InvalidDistributionParameter`] if `probability` is outside
    /// `[0.0, 1.0]` or non-finite, or [`SimulationError::StepRngWordBudgetExceeded`] if the word
    /// ceiling is exceeded.
    pub fn sample_bernoulli(&mut self, probability: f64) -> Result<bool, SimulationError> {
        if !probability.is_finite() || !(0.0..=1.0).contains(&probability) {
            return Err(SimulationError::InvalidDistributionParameter {
                stage: self.stage.into_stage_id(),
                detail: "Bernoulli probability must be finite in [0.0, 1.0]",
            });
        }
        let u = self.sample_uniform_closed0_open1()?;
        Ok(u < probability)
    }

    /// Samples an independent standard normal pair $(Z_1, Z_2) \sim \mathcal{N}(0, I_2)$ (`+4` words
    /// consumed) via exact `libm`-backed Box-Muller transformation.
    ///
    /// # Errors
    ///
    /// Returns [`SimulationError::StepRngWordBudgetExceeded`] if advancing by `4` words would exceed
    /// `max_step_rng_words`.
    pub fn sample_standard_normal_pair(&mut self) -> Result<(f64, f64), SimulationError> {
        let u1 = self.sample_uniform_open0_closed1()?;
        let u2 = self.sample_uniform_closed0_open1()?;
        let radius = if u1 == 1.0 {
            0.0
        } else {
            libm::sqrt(-2.0 * libm::log(u1))
        };
        let angle = TAU * u2;
        Ok((radius * libm::cos(angle), radius * libm::sin(angle)))
    }

    /// Samples a single standard normal variate $Z \sim \mathcal{N}(0, 1)$ (`+4` words consumed).
    ///
    /// # Errors
    ///
    /// Returns [`SimulationError::StepRngWordBudgetExceeded`] if advancing by `4` words would exceed
    /// `max_step_rng_words`.
    pub fn sample_standard_normal(&mut self) -> Result<f64, SimulationError> {
        let (z1, _) = self.sample_standard_normal_pair()?;
        Ok(z1)
    }

    /// Samples an exact $\operatorname{Poisson}(\mu)$ count via `libm`:
    /// - deterministic `0` (consuming zero RNG words) when $\mu = 0$;
    /// - exact single-uniform CDF inversion (`+2` words consumed) for $0 < \mu < 10$;
    /// - Wolfgang Hörmann's (1993) exact transformed-rejection algorithm `PTRS` paired with
    ///   cancellation-free Stirling log-PMF evaluation for $10 \le \mu \le 2^{53}$.
    ///
    /// # Errors
    ///
    /// Returns [`SimulationError::InvalidDistributionParameter`] if `mean` is negative, non-finite,
    /// or exceeds $2^{53}$ (binary64 unit-integer resolution), or
    /// [`SimulationError::StepRngWordBudgetExceeded`] if the word budget is exceeded.
    pub fn sample_poisson(&mut self, mean: f64) -> Result<u64, SimulationError> {
        let stage_id = self.stage.into_stage_id();
        if !mean.is_finite() || !(0.0..=MAX_EXACT_F64_INTEGER_MEAN).contains(&mean) {
            return Err(SimulationError::InvalidDistributionParameter {
                stage: stage_id,
                detail: "Poisson mean must be finite in [0.0, 2^53]",
            });
        }
        if mean == 0.0 {
            return Ok(0);
        }
        if mean < POISSON_PTRS_THRESHOLD {
            let u = self.sample_uniform_closed0_open1()?;
            let mut p = libm::exp(-mean);
            let mut cdf = p;
            let mut k: u64 = 0;
            while u >= cdf {
                k += 1;
                p *= mean / (k as f64);
                let next_cdf = cdf + p;
                if next_cdf == cdf {
                    break;
                }
                cdf = next_cdf;
            }
            return Ok(k);
        }

        // Hörmann (1993), "The transformed rejection method for generating Poisson random
        // variables", Insurance: Mathematics and Economics 12(1), 39-45, Algorithm PTRS.
        let ptrs = PtrsSampler::new(mean);
        for _ in 0..self.max_step_rng_words {
            let u = self.sample_uniform_closed0_open1()?;
            let v = self.sample_uniform_open0_closed1()?;
            match ptrs.evaluate(u, v) {
                PtrsDecision::SqueezeAccept(k) | PtrsDecision::LogAccept(k) => return Ok(k),
                PtrsDecision::OutOfRange
                | PtrsDecision::TailPreReject
                | PtrsDecision::LogReject => {}
            }
        }
        let _ = self.sample_uniform_closed0_open1()?;
        Err(SimulationError::StepRngWordBudgetExceeded {
            path_index: self.path_index,
            stage: stage_id,
            step_index: self.step_index,
            words_consumed: self.rng.get_word_pos(),
            max_step_rng_words: self.max_step_rng_words,
        })
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum PtrsDecision {
    SqueezeAccept(u64),
    OutOfRange,
    TailPreReject,
    LogAccept(u64),
    LogReject,
}

#[derive(Debug, Clone, Copy)]
struct PtrsSampler {
    mean: f64,
    b: f64,
    a: f64,
    ln_inv_alpha: f64,
    vr: f64,
}

impl PtrsSampler {
    fn new(mean: f64) -> Self {
        let sqrt_mu = libm::sqrt(mean);
        let b = 0.931 + 2.53 * sqrt_mu;
        let a = -0.059 + 0.02483 * b;
        let ln_inv_alpha = libm::log(1.1239 + 1.1328 / (b - 3.4));
        let vr = 0.9277 - 3.6224 / (b - 2.0);
        Self {
            mean,
            b,
            a,
            ln_inv_alpha,
            vr,
        }
    }

    fn evaluate(self, u01_closed_open: f64, v01_open_closed: f64) -> PtrsDecision {
        let u = u01_closed_open - 0.5;
        let v = v01_open_closed;
        let abs_u = libm::fabs(u);
        let us = 0.5 - abs_u;
        let candidate_f = libm::floor((2.0 * self.a / us + self.b) * u + self.mean + 0.43);
        if us >= 0.07 && v <= self.vr {
            return PtrsDecision::SqueezeAccept(candidate_f as u64);
        }
        if candidate_f < 0.0 || candidate_f > (u64::MAX as f64) {
            return PtrsDecision::OutOfRange;
        }
        if abs_u > 0.487 && v > us {
            return PtrsDecision::TailPreReject;
        }
        let k = candidate_f as u64;
        let lhs = libm::log(v) + self.ln_inv_alpha - libm::log(self.a / (us * us) + self.b);
        let rhs = log_poisson_pmf_cancellation_free(k, self.mean);
        if lhs <= rhs {
            PtrsDecision::LogAccept(k)
        } else {
            PtrsDecision::LogReject
        }
    }
}

/// Evaluates $\ln \mathbb{P}_{\text{Pois}}(k; \mu) = -\mu + k\ln\mu - \ln(k!)$ for $\mu > 0$
/// without catastrophic cancellation at large $\mu$ (accurate within ~1-2 ULPs across `[0, 2^53]`).
#[must_use]
pub fn log_poisson_pmf_cancellation_free(k: u64, mean: f64) -> f64 {
    if k == 0 {
        return -mean;
    }
    if k < STIRLING_LOG_PMF_MIN_K {
        let kf = k as f64;
        return -mean + kf * libm::log(mean) - libm::lgamma(kf + 1.0);
    }
    let kf = k as f64;
    let v = (mean - kf) / kf;
    let main_term = if libm::fabs(v) <= 1.0e-2 {
        // k * (ln(1 + v) - v) = -k * v^2 * sum_{m=0}^6 (-v)^m / (m + 2)
        let poly = 0.5 - v / 3.0 + (v * v) / 4.0 - (v * v * v) / 5.0 + (v * v * v * v) / 6.0
            - (v * v * v * v * v) / 7.0
            + (v * v * v * v * v * v) / 8.0;
        -kf * (v * v) * poly
    } else {
        kf * libm::log1p(v) - (mean - kf)
    };
    let inv_k = 1.0 / kf;
    let inv_k2 = inv_k * inv_k;
    let stirling_rem =
        inv_k * (1.0 / 12.0 - inv_k2 * (1.0 / 360.0 - inv_k2 * (1.0 / 1260.0 - inv_k2 / 1680.0)));
    main_term - 0.5 * libm::log(2.0 * PI * kf) - stirling_rem
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::sha256::sha256_bytes;

    #[test]
    fn neural_role_stream_separates_each_field_and_matches_the_wire_layout() {
        let mut streams = std::collections::BTreeSet::new();
        for (role, id) in [
            (NeuralStreamRole::TopologyAndGrowth, 1_u64),
            (NeuralStreamRole::InitialWeights, 2),
            (NeuralStreamRole::SampleOrder, 3),
        ] {
            for (seed, network, fold) in [
                ([0x5a; 32], 1_u64, 2_u64),
                ([0xa5; 32], 1, 2),
                ([0x5a; 32], 0x0100_0000_0000_0001, 2),
                ([0x5a; 32], 1, 0x0200_0000_0000_0002),
            ] {
                // Encode independently of the production offsets and enum discriminants.
                let mut bytes = b"powsec-v2-neural\0".to_vec();
                bytes.extend_from_slice(&seed);
                bytes.extend_from_slice(&network.to_le_bytes());
                bytes.extend_from_slice(&fold.to_le_bytes());
                bytes.extend_from_slice(&id.to_le_bytes());
                let mut reference = ChaCha20Rng::from_seed(sha256_bytes(&bytes));
                let mut actual = neural_role_stream(seed, network, fold, role);
                assert_eq!(actual, reference);
                let mut expected = [0_u8; 64];
                let mut block = [0_u8; 64];
                reference.fill_bytes(&mut expected);
                actual.fill_bytes(&mut block);
                assert_eq!(block, expected);
                assert!(streams.insert(block), "duplicate stream for {role:?}");
            }
        }
    }

    #[test]
    fn verifies_bernstein_64_plus_64_chacha20_layout_and_golden_vector() {
        // Verify rand_chacha implements Bernstein's 64-bit block counter + 64-bit stream_id layout
        // (16 u32 words per block -> 2^68 total 32-bit words before wraparound, stream_id = 0)
        // rather than RFC 8439's 32-bit counter + 96-bit nonce (Guardrail 9).
        let zero_seed = [0_u8; 32];
        let mut raw = ChaCha20Rng::from_seed(zero_seed);
        assert_eq!(raw.get_word_pos(), 0);
        assert_eq!(raw.get_stream(), 0);

        let mut first_32_bytes = [0_u8; 32];
        raw.fill_bytes(&mut first_32_bytes);
        let expected_zero_key_stream: [u8; 32] = [
            118, 184, 224, 173, 160, 241, 61, 144, 64, 93, 106, 229, 83, 134, 189, 40, 189, 210,
            25, 184, 160, 141, 237, 26, 168, 54, 239, 204, 139, 119, 13, 199,
        ];
        assert_eq!(first_32_bytes, expected_zero_key_stream);
        assert_eq!(raw.get_word_pos(), 8);

        // Verify 64-bit block counter addresses word positions >= 2^36 (impossible under a 32-bit
        // RFC 8439 block counter, which wraps at 2^32 * 16 = 2^36 words).
        let beyond_rfc8439_words: u128 = (1_u128 << 40) + 16;
        raw.set_word_pos(beyond_rfc8439_words);
        assert_eq!(raw.get_word_pos(), beyond_rfc8439_words);
        let word_at_2_pow_40 = raw.next_u32();
        assert_eq!(raw.get_word_pos(), beyond_rfc8439_words + 1);

        let mut raw_zero = ChaCha20Rng::from_seed(zero_seed);
        raw_zero.set_word_pos(16);
        assert_ne!(
            word_at_2_pow_40,
            raw_zero.next_u32(),
            "64-bit Bernstein counter must not wrap modulo 2^32 blocks"
        );
    }

    #[test]
    fn derives_exact_domain_separated_step_and_sobol_golden_keys() {
        let mut master = [0_u8; 32];
        master[0] = 0x20;
        master[1] = 0x26;
        master[31] = 0x01;

        let k_s1 = derive_step_stage_key(&master, 7, RngStageId::Stage1Engine1Daa, 42);
        // Reconstruct explicit 66-byte preimage independently per CONCEPT.md §3.1.
        let mut manual = Vec::new();
        manual.extend_from_slice(b"powsec-v2-rng\0");
        manual.extend_from_slice(&master);
        manual.extend_from_slice(&7_u64.to_le_bytes());
        manual.extend_from_slice(&1_u32.to_le_bytes());
        manual.extend_from_slice(&42_u64.to_le_bytes());
        assert_eq!(manual.len(), 66);
        assert_eq!(sha256_bytes(&manual), k_s1);

        let k_sobol = derive_sobol_scramble_key(&master, 3);
        let mut manual_sobol = Vec::new();
        manual_sobol.extend_from_slice(b"powsec-v2-sobol\0");
        manual_sobol.extend_from_slice(&master);
        manual_sobol.extend_from_slice(&3_u32.to_le_bytes());
        assert_eq!(manual_sobol.len(), 52);
        assert_eq!(sha256_bytes(&manual_sobol), k_sobol);

        // Domain isolation across path, stage, step, and Sobol replicate space.
        assert_ne!(
            k_s1,
            derive_step_stage_key(&master, 8, RngStageId::Stage1Engine1Daa, 42)
        );
        assert_ne!(
            k_s1,
            derive_step_stage_key(&master, 7, RngStageId::Stage4Engine3Governance, 42)
        );
        assert_ne!(
            k_s1,
            derive_step_stage_key(&master, 7, RngStageId::Stage1Engine1Daa, 43)
        );
        assert_ne!(k_s1, k_sobol);
    }

    #[test]
    fn enforces_step_rng_word_budget_without_advancing_past_ceiling() {
        let master = [0x55_u8; 32];
        let mut rng = StepStageRng::new(&master, 3, RngStageId::Stage2Engine4Fees, 9, 5);
        assert_eq!(rng.stream_id(), 0);
        assert_eq!(rng.path_index(), 3);
        assert_eq!(rng.stage(), RngStageId::Stage2Engine4Fees);
        assert_eq!(rng.step_index(), 9);
        assert_eq!(rng.max_step_rng_words(), 5);
        assert_eq!(
            rng.derived_key(),
            &derive_step_stage_key(&master, 3, RngStageId::Stage2Engine4Fees, 9)
        );

        // 2 words + 2 words + 1 word = 5 words exact ceiling.
        let _ = rng.next_u64().unwrap();
        assert_eq!(rng.words_consumed(), 2);
        let _ = rng.sample_uniform_open0_closed1().unwrap();
        assert_eq!(rng.words_consumed(), 4);

        // Requesting a 2-word u64 at word_pos 4 would hit 6 > 5 -> must fail without advancing!
        let err_u64 = rng.next_u64().unwrap_err();
        assert_eq!(
            err_u64,
            SimulationError::StepRngWordBudgetExceeded {
                path_index: 3,
                stage: StageId::Stage2Engine4Fees,
                step_index: 9,
                words_consumed: 6,
                max_step_rng_words: 5,
            }
        );
        assert_eq!(rng.words_consumed(), 4);

        // Requesting a 1-word u32 at word_pos 4 reaches 5 <= 5 and succeeds.
        let _ = rng.next_u32().unwrap();
        assert_eq!(rng.words_consumed(), 5);

        // Next 1-word u32 fails at 6 > 5 and leaves words_consumed == 5.
        let err_u32 = rng.next_u32().unwrap_err();
        assert_eq!(
            err_u32,
            SimulationError::StepRngWordBudgetExceeded {
                path_index: 3,
                stage: StageId::Stage2Engine4Fees,
                step_index: 9,
                words_consumed: 6,
                max_step_rng_words: 5,
            }
        );
        assert_eq!(rng.words_consumed(), 5);
    }

    #[test]
    fn isolates_variable_draw_counts_across_steps_and_stages() {
        let master = [0xAB_u8; 32];
        let mut s1_step0_heavy =
            StepStageRng::new(&master, 0, RngStageId::Stage1Engine1Daa, 0, 4_096);
        for _ in 0..500 {
            let _ = s1_step0_heavy.sample_exponential(2.5).unwrap();
        }
        assert_eq!(s1_step0_heavy.words_consumed(), 1_000);

        // Step 1 and Stage 4 on step 0 remain bit-identical regardless of step 0 Stage 1 draws.
        let mut s1_step1_a = StepStageRng::new(&master, 0, RngStageId::Stage1Engine1Daa, 1, 64);
        let mut s1_step1_b = StepStageRng::new(&master, 0, RngStageId::Stage1Engine1Daa, 1, 64);
        assert_eq!(s1_step1_a.next_u64(), s1_step1_b.next_u64());

        let mut s4_step0_a =
            StepStageRng::new(&master, 0, RngStageId::Stage4Engine3Governance, 0, 64);
        let mut s4_step0_b =
            StepStageRng::new(&master, 0, RngStageId::Stage4Engine3Governance, 0, 64);
        assert_eq!(s4_step0_a.next_u64(), s4_step0_b.next_u64());
    }

    #[test]
    fn validates_samplers_and_moments_across_regimes() {
        let master = [0x77_u8; 32];
        let mut rng = StepStageRng::new(&master, 0, RngStageId::Stage0Exogenous, 0, 262_144);

        // Zero-mean Poisson consumes zero words.
        assert_eq!(rng.sample_poisson(0.0).unwrap(), 0);
        assert_eq!(rng.words_consumed(), 0);

        // Bernoulli boundary invariants (0.0 -> false, 1.0 -> true, 2 words each).
        for _ in 0..16 {
            assert!(!rng.sample_bernoulli(0.0).unwrap());
            assert!(rng.sample_bernoulli(1.0).unwrap());
        }
        assert_eq!(rng.words_consumed(), 64);

        // Poisson small-mean (CDF inversion) and large-mean (PTRS + Stirling log-PMF) checks.
        let n_samples: usize = 4_000;
        for mean in [2.5_f64, 15.0, 13_000.0, 5_000_000.0] {
            let mut sum = 0.0_f64;
            for _ in 0..n_samples {
                sum += rng.sample_poisson(mean).unwrap() as f64;
            }
            let sample_mean = sum / (n_samples as f64);
            let std_err = libm::sqrt(mean / (n_samples as f64));
            assert!(
                libm::fabs(sample_mean - mean) <= 4.5 * std_err,
                "Poisson mean {mean}: got {sample_mean}, std_err {std_err}"
            );
        }

        // Standard normal check.
        let mut z_sum = 0.0_f64;
        let mut z_sq_sum = 0.0_f64;
        for _ in 0..2_000 {
            let z = rng.sample_standard_normal().unwrap();
            z_sum += z;
            z_sq_sum += z * z;
        }
        let z_mean = z_sum / 2_000.0;
        let z_var = z_sq_sum / 2_000.0 - z_mean * z_mean;
        assert!(libm::fabs(z_mean) < 0.08, "z_mean={z_mean}");
        assert!(libm::fabs(z_var - 1.0) < 0.10, "z_var={z_var}");

        // Domain rejections and stage check.
        assert!(matches!(
            rng.ensure_stage(RngStageId::Stage1Engine1Daa),
            Err(SimulationError::StageRngMismatch { .. })
        ));
        assert!(matches!(
            rng.sample_exponential(0.0),
            Err(SimulationError::InvalidDistributionParameter { .. })
        ));
        assert!(matches!(
            rng.sample_bernoulli(1.000_01),
            Err(SimulationError::InvalidDistributionParameter { .. })
        ));
        assert!(matches!(
            rng.sample_poisson(-1.0),
            Err(SimulationError::InvalidDistributionParameter { .. })
        ));
        assert!(matches!(
            rng.sample_poisson(MAX_EXACT_F64_INTEGER_MEAN * 2.0),
            Err(SimulationError::InvalidDistributionParameter { .. })
        ));
    }

    #[test]
    fn formats_stage_and_simulation_error_messages() {
        for stage in [
            StageId::Stage0Exogenous,
            StageId::Stage1Engine1Daa,
            StageId::Stage2Engine4Fees,
            StageId::Stage3Engine2Miners,
            StageId::Stage4Engine3Governance,
            StageId::Stage5Engine5Cascade,
        ] {
            assert!(!stage.to_string().is_empty());
            assert!(stage.as_u32() <= 5);
        }
        for rng_stage in [
            RngStageId::Stage0Exogenous,
            RngStageId::Stage1Engine1Daa,
            RngStageId::Stage2Engine4Fees,
            RngStageId::Stage4Engine3Governance,
            RngStageId::Stage5Engine5Cascade,
        ] {
            assert_eq!(StageId::from(rng_stage).as_u32(), rng_stage.as_u32());
        }
        let errs = [
            SimulationError::StepBlockBudgetExceeded {
                path_index: 0,
                step_index: 1,
                max_blocks_per_step: 10,
            },
            SimulationError::StepRngWordBudgetExceeded {
                path_index: 0,
                stage: StageId::Stage1Engine1Daa,
                step_index: 1,
                words_consumed: 65,
                max_step_rng_words: 64,
            },
            SimulationError::PosteriorJumpTruncationExceeded {
                path_index: 0,
                step_index: 1,
                max_posterior_jump_count: 16,
            },
            SimulationError::StageRngMismatch {
                expected: RngStageId::Stage1Engine1Daa,
                actual: RngStageId::Stage2Engine4Fees,
            },
            SimulationError::InvalidStepDurationSeconds { step_seconds: 0.0 },
            SimulationError::InvalidStepDurationHours { step_hours: 0.0 },
            SimulationError::InvalidDistributionParameter {
                stage: StageId::Stage2Engine4Fees,
                detail: "bad mean",
            },
            SimulationError::InvalidActiveHashrate { hashrate_ehs: -1.0 },
            SimulationError::InvalidDifficultyState { detail: "bad diff" },
            SimulationError::InvalidFeeMarketState { detail: "bad fee" },
            SimulationError::InvalidExogenousState { detail: "bad exo" },
            SimulationError::InvalidMinerState {
                detail: "bad miner",
            },
            SimulationError::InvalidGovernanceState { detail: "bad gov" },
            SimulationError::InvalidLiquidityCascadeState { detail: "bad liq" },
            SimulationError::ConservationViolation {
                stage: StageId::Stage5Engine5Cascade,
                detail: "bad conservation",
            },
            SimulationError::NonFiniteArithmetic {
                stage: StageId::Stage1Engine1Daa,
                detail: "overflow",
            },
        ];
        for e in errs {
            assert!(!e.to_string().is_empty());
        }
    }

    #[test]
    fn verifies_stream_id_open0_closed1_bits_and_bernoulli_strict_lt() {
        let master = [0x5A_u8; 32];
        let mut rng = StepStageRng::new(&master, 1, RngStageId::Stage1Engine1Daa, 2, 64);
        assert_eq!(rng.stream_id(), 0);
        rng.rng.set_stream(42);
        assert_eq!(rng.stream_id(), 42);

        // Verify open0_closed1 adds +1 to shifted high 53 bits.
        let mut probe = StepStageRng::new(&master, 1, RngStageId::Stage1Engine1Daa, 3, 64);
        let mut replay = probe.clone();
        let raw = probe.next_u64().unwrap();
        assert!((raw >> U64_TO_F64_SHIFT) > 1);
        let u_open = replay.sample_uniform_open0_closed1().unwrap();
        assert_eq!(
            u_open.to_bits(),
            ((((raw >> U64_TO_F64_SHIFT) + 1) as f64) * DYADIC_2_POW_NEG_53).to_bits()
        );

        // Verify Bernoulli uses strict `<`: probability == exact_u -> false, +1 ULP -> true.
        let mut bern_probe =
            StepStageRng::new(&master, 2, RngStageId::Stage4Engine3Governance, 4, 64);
        let mut bern_exact = bern_probe.clone();
        let mut bern_above = bern_probe.clone();
        let exact_u = bern_probe.sample_uniform_closed0_open1().unwrap();
        assert!(exact_u > 0.0 && exact_u < 1.0);
        assert!(!bern_exact.sample_bernoulli(exact_u).unwrap());
        assert!(
            bern_above
                .sample_bernoulli(f64::from_bits(exact_u.to_bits() + 1))
                .unwrap()
        );
    }

    #[test]
    fn verifies_ptrs_threshold_golden_draws_and_sampler_boundaries() {
        // At exact threshold mean == 10.0, PTRS must execute (>= 4 words consumed vs 2 for CDF).
        let master = [0x3C_u8; 32];
        let mut r_zero = StepStageRng::new(&master, 0, RngStageId::Stage1Engine1Daa, 0, 0);
        assert_eq!(
            r_zero.sample_poisson(POISSON_PTRS_THRESHOLD).unwrap_err(),
            SimulationError::StepRngWordBudgetExceeded {
                path_index: 0,
                stage: StageId::Stage1Engine1Daa,
                step_index: 0,
                words_consumed: 2,
                max_step_rng_words: 0,
            }
        );

        let mut r_thresh = StepStageRng::new(&master, 0, RngStageId::Stage1Engine1Daa, 0, 128);
        let k_thresh = r_thresh.sample_poisson(POISSON_PTRS_THRESHOLD).unwrap();
        assert!(r_thresh.words_consumed() >= 4);

        // Pin deterministic golden draws across threshold and large-mean regimes.
        let golden_cases: [(u64, f64); 5] = [
            (0, 10.0),
            (1, 15.5),
            (2, 42.0),
            (3, 1_000.0),
            (4, MAX_EXACT_F64_INTEGER_MEAN),
        ];
        let mut observed_golden = Vec::new();
        for (step, mean) in golden_cases {
            let mut r1 = StepStageRng::new(&master, 7, RngStageId::Stage0Exogenous, step, 256);
            let mut r2 = r1.clone();
            let k1 = r1.sample_poisson(mean).unwrap();
            let k2 = r2.sample_poisson(mean).unwrap();
            assert_eq!(k1, k2);
            assert_eq!(r1.words_consumed(), r2.words_consumed());
            assert!(r1.words_consumed() >= 4);
            observed_golden.push((k1, r1.words_consumed()));
        }
        assert_eq!(
            (
                k_thresh,
                r_thresh.words_consumed(),
                observed_golden.as_slice()
            ),
            (
                15,
                4,
                &[
                    (2, 4),
                    (15, 4),
                    (38, 4),
                    (963, 4),
                    (9_007_199_295_147_794, 4),
                ][..]
            )
        );
        // Also exercise a rejection-then-acceptance path in sample_poisson (words_consumed > 4).
        let mut saw_retry = false;
        for step in 0_u64..32 {
            let mut r = StepStageRng::new(&master, 9, RngStageId::Stage1Engine1Daa, step, 128);
            let _ = r.sample_poisson(10.0).unwrap();
            if r.words_consumed() > 4 {
                saw_retry = true;
                break;
            }
        }
        assert!(saw_retry);

        // Verify PtrsSampler parameters to < 1e-15 at mean = 10.0 and mean = 144.0.
        let p10 = PtrsSampler::new(10.0);
        assert!(libm::fabs(p10.b - 8.931_562_480_225_999) < 1.0e-15);
        assert!(libm::fabs(p10.a - 0.162_770_696_384_011_57) < 1.0e-15);
        assert!(libm::fabs(p10.ln_inv_alpha - 0.284_192_313_392_955_2) < 1.0e-15);
        assert!(libm::fabs(p10.vr - 0.405_104_984_758_660_97) < 1.0e-15);

        let p144 = PtrsSampler::new(144.0);
        assert!(libm::fabs(p144.b - 31.291) < 1.0e-15);
        assert!(libm::fabs(p144.a - 0.717_955_53) < 1.0e-15);
        assert!(libm::fabs(p144.ln_inv_alpha - 0.152_304_907_922_352_43) < 1.0e-15);
        assert!(libm::fabs(p144.vr - 0.804_030_613_499_026_9) < 1.0e-15);

        // Verify candidate_f arithmetic and SqueezeAccept boundaries on p144.
        assert_eq!(
            p144.evaluate(0.5, p144.vr),
            PtrsDecision::SqueezeAccept(144)
        );
        assert_eq!(
            p144.evaluate(0.1, p144.vr),
            PtrsDecision::SqueezeAccept(126)
        );

        // Exact squeeze boundary: us == 0.07 (u01 = 0.07) & v == vr -> SqueezeAccept.
        assert_eq!(
            p144.evaluate(0.07, p144.vr),
            PtrsDecision::SqueezeAccept(122)
        );
        // 1 ULP above vr -> leaves squeeze and enters log-PMF check.
        let vr_plus_1 = f64::from_bits(p144.vr.to_bits() + 1);
        assert!(!matches!(
            p144.evaluate(0.07, vr_plus_1),
            PtrsDecision::SqueezeAccept(_)
        ));
        // 1 ULP below us == 0.07 (u01 stepped by 2^-54) -> leaves squeeze even at v == vr.
        let u_below_007 = f64::from_bits(0.07_f64.to_bits() - 2);
        assert!(!matches!(
            p144.evaluate(u_below_007, p144.vr),
            PtrsDecision::SqueezeAccept(_)
        ));

        // candidate_f < 0.0 vs == 0.0 vs == u64::MAX as f64 vs > u64::MAX as f64.
        assert_eq!(p10.evaluate(0.02, 0.5), PtrsDecision::OutOfRange);
        assert_eq!(p10.evaluate(0.029, 0.5), PtrsDecision::LogReject);

        let mean_exact_max = f64::from_bits(0x41ef_aceb_f366_e911);
        let u_near_1 = f64::from_bits(0x3fef_ffff_ffff_fffe);
        let p_max = PtrsSampler::new(mean_exact_max);
        assert_eq!(p_max.evaluate(u_near_1, 1.0e-17), PtrsDecision::LogReject);

        let p_2pow53 = PtrsSampler::new(MAX_EXACT_F64_INTEGER_MEAN);
        assert_eq!(
            p_2pow53.evaluate(u_near_1, 1.0e-17),
            PtrsDecision::OutOfRange
        );

        // TailPreReject boundaries around |u| == 0.487 (equivalent to us < 0.013) and v > us.
        let u_at_0487 = 0.987_f64;
        let u_above_0487 = f64::from_bits(u_at_0487.to_bits() + 1);
        let us_above = 0.5 - libm::fabs(u_above_0487 - 0.5);
        assert_eq!(p144.evaluate(u_at_0487, 0.99), PtrsDecision::LogReject);
        assert_eq!(
            p144.evaluate(u_above_0487, 0.99),
            PtrsDecision::TailPreReject
        );
        assert_eq!(
            p144.evaluate(u_above_0487, us_above),
            PtrsDecision::LogReject
        );
        assert_eq!(
            p144.evaluate(u_above_0487, f64::from_bits(us_above.to_bits() - 1)),
            PtrsDecision::LogReject
        );
        assert_eq!(p144.evaluate(0.95, 0.99), PtrsDecision::LogReject);

        // Tight 1-ULP lhs <= rhs boundary checks at two distinct (mean, u01) points.
        for (mean, u01, expected_k) in [
            (144.0_f64, 0.94_f64, 168_u64),
            (25.0_f64, 0.945_f64, 35_u64),
        ] {
            let sampler = PtrsSampler::new(mean);
            let u = u01 - 0.5;
            let us = 0.5 - libm::fabs(u);
            let rhs = log_poisson_pmf_cancellation_free(expected_k, mean);
            let denom_log = libm::log(sampler.a / (us * us) + sampler.b);
            let v_star = libm::exp(rhs - sampler.ln_inv_alpha + denom_log);
            // Step to exact transition between LogAccept and LogReject within a bounded 8-ULP window.
            let mut v_acc = f64::from_bits(v_star.to_bits() - 4);
            for _ in 0..8 {
                let next_v = f64::from_bits(v_acc.to_bits() + 1);
                if sampler.evaluate(u01, next_v) == PtrsDecision::LogAccept(expected_k) {
                    v_acc = next_v;
                } else {
                    break;
                }
            }
            let v_rej = f64::from_bits(v_acc.to_bits() + 1);
            assert_eq!(
                sampler.evaluate(u01, v_acc),
                PtrsDecision::LogAccept(expected_k)
            );
            assert_eq!(sampler.evaluate(u01, v_rej), PtrsDecision::LogReject);
        }

        // Pin golden sample_poisson exact values at threshold and above.
        assert!(k_thresh <= 40);
    }

    #[test]
    fn verifies_log_poisson_pmf_cancellation_free_branches_and_terms() {
        assert_eq!(
            log_poisson_pmf_cancellation_free(0, 12.5).to_bits(),
            (-12.5_f64).to_bits()
        );
        assert_eq!(
            log_poisson_pmf_cancellation_free(1, 12.5).to_bits(),
            (-12.5_f64 + libm::log(12.5)).to_bits()
        );
        assert_eq!(
            log_poisson_pmf_cancellation_free(31, 25.0).to_bits(),
            (-25.0_f64 + 31.0 * libm::log(25.0) - libm::lgamma(32.0)).to_bits()
        );

        // At k == STIRLING_LOG_PMF_MIN_K (32), Stirling differs in bits from lgamma formula.
        let stirling_32 = log_poisson_pmf_cancellation_free(32, 32.125);
        let lgamma_32 = -32.125_f64 + 32.0 * libm::log(32.125) - libm::lgamma(33.0);
        assert_ne!(stirling_32.to_bits(), lgamma_32.to_bits());
        assert!(libm::fabs(stirling_32 - lgamma_32) < 1.0e-13);

        // At |v| == 1.0e-2 (k=10000, mean=10100.0), polynomial branch differs in bits from log1p.
        let poly_boundary = log_poisson_pmf_cancellation_free(10_000, 10_100.0);
        let v_exact = (10_100.0_f64 - 10_000.0) / 10_000.0;
        assert_eq!(v_exact, 1.0e-2);
        let inv_k = 1.0 / 10_000.0_f64;
        let inv_k2 = inv_k * inv_k;
        let rem = inv_k
            * (1.0 / 12.0 - inv_k2 * (1.0 / 360.0 - inv_k2 * (1.0 / 1260.0 - inv_k2 / 1680.0)));
        let log1p_alt =
            (10_000.0 * libm::log1p(v_exact) - 100.0) - 0.5 * libm::log(2.0 * PI * 10_000.0) - rem;
        assert_ne!(poly_boundary.to_bits(), log1p_alt.to_bits());
        assert!(libm::fabs(poly_boundary - log1p_alt) < 1.0e-13);

        // Pin exact 64-bit representation across poly signs, stirling_rem, and log1p branch.
        let cases: [(u64, f64, f64, u64); 6] = [
            (32, 32.125, -2.654_654_073_222_753_5, 0xc005_3cbb_4655_7ab5),
            (32, 32.25, -2.655_382_072_378_029_3, 0xc005_3e38_f4b9_fc9a),
            (64, 80.0, -4.718_494_863_512_775, 0xc012_dfbd_1e14_8681),
            (
                10_000,
                10_100.0,
                -6.020_808_520_845_268,
                0xc018_154e_d432_08c4,
            ),
            (
                10_000,
                10_095.0,
                -5.972_529_344_974_751,
                0xc017_e3de_bb8c_4476,
            ),
            (
                10_000,
                9_905.0,
                -5.978_245_487_840_412,
                0xc017_e9b9_2f66_efc1,
            ),
        ];
        for (k, mean, ref_val, expected_bits) in cases {
            let got = log_poisson_pmf_cancellation_free(k, mean);
            assert!(
                libm::fabs(got - ref_val) <= 2.0e-15,
                "k={k}, mean={mean}: got={got}, ref={ref_val}"
            );
            assert_eq!(got.to_bits(), expected_bits, "k={k}, mean={mean}");
        }
    }

    #[test]
    fn neural_role_streams_are_isolated_across_seed_network_fold_and_role() {
        let seed_a = [0x11; 32];
        let seed_b = [0x22; 32];
        let mut topo_1 = neural_role_stream(seed_a, 1, 0, NeuralStreamRole::TopologyAndGrowth);
        let mut topo_1_replay =
            neural_role_stream(seed_a, 1, 0, NeuralStreamRole::TopologyAndGrowth);
        let mut weight_1 = neural_role_stream(seed_a, 1, 0, NeuralStreamRole::InitialWeights);
        let mut sample_1 = neural_role_stream(seed_a, 1, 0, NeuralStreamRole::SampleOrder);
        let mut topo_net2 = neural_role_stream(seed_a, 2, 0, NeuralStreamRole::TopologyAndGrowth);
        let mut topo_fold1 = neural_role_stream(seed_a, 1, 1, NeuralStreamRole::TopologyAndGrowth);
        let mut topo_seedb = neural_role_stream(seed_b, 1, 0, NeuralStreamRole::TopologyAndGrowth);

        let a = topo_1.next_u64();
        assert_eq!(a, topo_1_replay.next_u64());
        for other in [
            weight_1.next_u64(),
            sample_1.next_u64(),
            topo_net2.next_u64(),
            topo_fold1.next_u64(),
            topo_seedb.next_u64(),
        ] {
            assert_ne!(a, other);
        }
    }
}
