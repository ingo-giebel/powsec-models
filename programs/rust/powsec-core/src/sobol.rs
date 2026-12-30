//! Bijective randomized quasi-Monte Carlo (`RQMC`) Owen-scrambled Sobol global sensitivity
//! analyzer (`CONCEPT.md` §§3.1–3.2; `PSM-REQ-001`, `PSM-REQ-002`, `PSM-REQ-008`; Gate `M2.4`).
//!
//! This module constructs $2d$-dimensional Joe & Kuo (2008) digital nets ($1 \le d \le 32$,
//! $2d \le 64$) in Antonov–Saleev Gray-code order, applies stateless cryptographic binary-tree
//! nested uniform Owen (1995, 1998) scrambling seeded per outer replicate $r \in \{1, \dots, R_{\text{scram}}\}$
//! from $K_{\text{sobol},r}$ (`derive_sobol_scramble_key`) with zero hard-coded hash multipliers,
//! maps latent coordinates $\mathbf{u} \in (0, 1)^d$ bijectively into validated [`ScenarioConfig`]
//! vectors $\theta = T(\mathbf{u})$, evaluates inner trajectories under common random numbers on
//! preallocated `rayon` slots, and computes Saltelli (2010) first-order and Jansen (1999)
//! total-effect sensitivity indices with three-branch mixed-null replicate aggregation and
//! `libm`-backed Student-$t$ intervals.

use core::f64::consts::PI;
use core::fmt;
use std::collections::BTreeMap;
use std::sync::atomic::{AtomicU64, Ordering};

use rand_chacha::ChaCha20Rng;
use rand_chacha::rand_core::{Rng, SeedableRng};
use rayon::iter::{IndexedParallelIterator, IntoParallelRefMutIterator, ParallelIterator};

use crate::RunProvenance;
use crate::orchestrator::{ConservationTolerancePolicy, simulate_single_path_detailed};
use crate::rng::{SimulationError, derive_sobol_scramble_key};
use crate::scenario::{ScenarioConfig, ScenarioError, SobolEstimand, VerifiedScenario};
use crate::scenario_schema::ScenarioSchemaContract;
use crate::sha256::sha256_bytes;
use crate::sobol_direction_numbers::JOE_KUO_64_DIRECTION_NUMBERS;
use crate::wire_json::{WireJsonError, WireJsonNumber, WireJsonValue};

/// Maximum configured Sobol sensitivity dimensionality $d_{\max} = 32$ (`SCENARIO-CONTRACT.md` §2.1).
const MAX_SOBOL_DIMENSIONS: usize = 32;

/// Maximum Joe–Kuo digital-net columns $2 d_{\max} = 64$.
const MAX_NET_COLUMNS: usize = 64;
const _: () = assert!(2 * MAX_SOBOL_DIMENSIONS == MAX_NET_COLUMNS);

/// Minimum power-of-two base sample count $N_{\text{sobol}} \ge 16$ (`SCENARIO-CONTRACT.md` §2.1).
const MIN_SOBOL_SAMPLES: u32 = 16;

/// Maximum power-of-two base sample count $N_{\text{sobol}} \le 2^{20} = 1\,048\,576$
/// (`SCENARIO-CONTRACT.md` §2.1).
const MAX_SOBOL_SAMPLES: u32 = 1_u32 << 20;

/// Minimum outer Owen-scramble replicate count $R_{\text{scram}} \ge 2$ (`CONCEPT.md` §3.2).
const MIN_SOBOL_REPLICATES: u32 = 2;

/// Number of binary dyadic bits in each 32-bit Joe–Kuo Sobol coordinate.
const SOBOL_BITS: u32 = 32;

/// Exact dyadic scale $2^{-32}$ projecting 33-bit midpoint-centered integers $(\tilde{v} + 0.5)$
/// into $(0, 1)$ without IEEE-754 binary64 significand rounding.
const EXP2_NEG_32: f64 = 1.0 / ((1_u64 << SOBOL_BITS) as f64);

/// Tree depth cutoff $k \le 8$ (`511` binary tree nodes total) cached in a single 64-byte
/// `ChaCha20` block (`stream = 0, word_pos = 0`) per `(replicate, column)`.
const TOP_TREE_CACHED_MAX_DEPTH: u32 = 8;

/// Underflow guard for Modified Lentz continued-fraction denominators in IEEE-754 binary64.
const LENTZ_FPMIN: f64 = 1.0e-300;

/// Relative convergence criterion for Modified Lentz continued-fraction evaluation of $I_x(a, b)$.
const LENTZ_REL_EPS: f64 = 1.0e-15;

/// Maximum Modified Lentz continued-fraction iterations for regularized incomplete beta.
const LENTZ_MAX_ITERS: u32 = 200;

/// Monotonic bracketed bisection steps pinning Student-$t$ quantiles to binary64 precision.
const BISECTION_ITERS: u32 = 80;

/// Bounded upper-bracket doubling steps ($2 \cdot 2^{32} \approx 8.59 \times 10^9$) preventing
/// non-terminating loops while bracketing all representable Student-$t$ upper quantiles ($\nu \ge 3$).
const MAX_QUANTILE_BRACKET_DOUBLINGS: usize = 32;

/// Typed errors returned by RQMC Sobol digital-net generation, sensitivity estimation, and
/// JSON receipt encoding (`ENG-019`).
#[non_exhaustive]
#[derive(Debug, Clone, PartialEq)]
pub enum SobolError {
    /// Caller-supplied [`SobolExecutionPolicy`] or confidence level violated domain bounds.
    InvalidExecutionPolicy {
        /// Static description of the violated policy precondition.
        detail: &'static str,
    },
    /// Requested Sobol dimensionality lay outside `1..=32` (or column index `>= 64`).
    InvalidDimensionCount {
        /// Supplied invalid dimension or column count.
        dimensions: usize,
    },
    /// Outer Owen-scramble replicate count was less than `2` (or zero one-based index).
    InvalidReplicateCount {
        /// Supplied invalid replicate count or index.
        replicates: u32,
    },
    /// Base Sobol sample count was not a power of two in `[16, 1_048_576]`.
    NonPowerOfTwoSamples {
        /// Supplied invalid base sample count.
        samples: u32,
    },
    /// Inner common-random-number path count $M_{\text{inner}}$ was zero.
    ZeroInnerPaths,
    /// Resolved horizon step count per inner path was zero.
    ZeroStepsRequested,
    /// Total `replicates * samples * (d + 2) * inner_paths * steps` evaluations overflowed `u64`
    /// or exceeded `simulation.max_sobol_step_evaluations`.
    SobolStepBudgetExceeded {
        /// Requested total step evaluations (`u64::MAX` on multiplication overflow).
        requested_step_evaluations: u64,
        /// Configured `simulation.max_sobol_step_evaluations` ceiling.
        max_sobol_step_evaluations: u64,
    },
    /// Dedicated `rayon` worker pool construction failed.
    ThreadPoolBuild {
        /// Underlying thread-pool construction error message.
        detail: String,
    },
    /// Bijective Sobol coordinate transformation $T(\mathbf{u})$ rejected a design point.
    ScenarioTransform(ScenarioError),
    /// Inner coupled trajectory simulation failed on at least one design evaluation.
    PathSimulation {
        /// One-based scramble replicate number.
        replicate_one_based: u32,
        /// Zero-based trajectory index.
        path_index: u64,
        /// Zero-based step, or `None` if the path failed during initialization.
        step_index: Option<u64>,
        /// Original simulation error.
        source: SimulationError,
    },
    /// A simulation error outside trajectory execution, such as a policy validation error.
    Simulation(SimulationError),
    /// Run-receipt JSON serialization encountered a non-finite floating-point value.
    JsonEncode(WireJsonError),
}

impl fmt::Display for SobolError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::InvalidExecutionPolicy { detail } => {
                write!(f, "Invalid RQMC Sobol execution policy: {detail}.")
            }
            Self::InvalidDimensionCount { dimensions } => write!(
                f,
                "Sobol dimension count ({dimensions}) must lie in 1..={MAX_SOBOL_DIMENSIONS} (64 max radial columns)."
            ),
            Self::InvalidReplicateCount { replicates } => write!(
                f,
                "Sobol Owen-scramble replicate count ({replicates}) must be at least {MIN_SOBOL_REPLICATES}."
            ),
            Self::NonPowerOfTwoSamples { samples } => write!(
                f,
                "Sobol base sample count ({samples}) must be a power of two in [{MIN_SOBOL_SAMPLES}, {MAX_SOBOL_SAMPLES}]."
            ),
            Self::ZeroInnerPaths => {
                f.write_str("Sobol inner common-random-number path count must be at least 1.")
            }
            Self::ZeroStepsRequested => {
                f.write_str("Sobol inner trajectory step count must be at least 1.")
            }
            Self::SobolStepBudgetExceeded {
                requested_step_evaluations,
                max_sobol_step_evaluations,
            } => write!(
                f,
                "Sobol step evaluations ({requested_step_evaluations}) exceed max_sobol_step_evaluations ({max_sobol_step_evaluations})."
            ),
            Self::ThreadPoolBuild { detail } => {
                write!(
                    f,
                    "Dedicated Rayon thread pool construction failed: {detail}"
                )
            }
            Self::ScenarioTransform(err) => {
                write!(f, "Sobol design-point transformation failed: {err}")
            }
            Self::PathSimulation {
                replicate_one_based,
                path_index,
                step_index,
                source,
            } => {
                write!(
                    f,
                    "Sobol replicate {replicate_one_based}, inner path {path_index} failed "
                )?;
                match step_index {
                    Some(step) => write!(f, "at step {step}: {source}"),
                    None => write!(f, "before step 0: {source}"),
                }
            }
            Self::Simulation(err) => write!(f, "Sobol inner trajectory simulation failed: {err}"),
            Self::JsonEncode(err) => write!(f, "Sobol receipt JSON encoding failed: {err}"),
        }
    }
}

impl std::error::Error for SobolError {
    fn source(&self) -> Option<&(dyn std::error::Error + 'static)> {
        match self {
            Self::ScenarioTransform(err) => Some(err),
            Self::PathSimulation { source, .. } | Self::Simulation(source) => Some(source),
            Self::JsonEncode(err) => Some(err),
            Self::InvalidExecutionPolicy { .. }
            | Self::InvalidDimensionCount { .. }
            | Self::InvalidReplicateCount { .. }
            | Self::NonPowerOfTwoSamples { .. }
            | Self::ZeroInnerPaths
            | Self::ZeroStepsRequested
            | Self::SobolStepBudgetExceeded { .. }
            | Self::ThreadPoolBuild { .. } => None,
        }
    }
}

impl From<ScenarioError> for SobolError {
    fn from(value: ScenarioError) -> Self {
        Self::ScenarioTransform(value)
    }
}

impl From<SimulationError> for SobolError {
    fn from(value: SimulationError) -> Self {
        Self::Simulation(value)
    }
}

impl From<WireJsonError> for SobolError {
    fn from(value: WireJsonError) -> Self {
        Self::JsonEncode(value)
    }
}

/// Caller-supplied RQMC Sobol execution policy (`PSM-REQ-002`; no `Default` implementation).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct SobolExecutionPolicy {
    /// Worker thread count: `0` uses the ambient `rayon` pool; `>= 1` builds a dedicated bounded pool.
    pub rayon_threads: usize,
    /// Two-sided confidence level in `(0.5, 1.0)` for outer-replicate Student-$t$ intervals.
    pub confidence_level: f64,
    /// Optional Owen-scramble replicate count override (`>= 2`).
    pub override_replicates: Option<u32>,
    /// Optional power-of-two base sample count override (`16..=1_048_576`).
    pub override_samples: Option<u32>,
    /// Optional common-random-number inner path count override (`>= 1`).
    pub override_inner_paths: Option<u32>,
    /// Optional horizon step cap per inner trajectory (`>= 1`).
    pub override_max_steps: Option<u64>,
    /// Step-level BTC, OTC, and USD conservation tolerance policy.
    pub conservation_policy: ConservationTolerancePolicy,
}

impl SobolExecutionPolicy {
    /// Validates conservation tolerances and `confidence_level in (0.5, 1.0)`.
    ///
    /// # Errors
    ///
    /// Returns [`SobolError::InvalidExecutionPolicy`] if `confidence_level` is non-finite or lies
    /// outside `(0.5, 1.0)`, or if `conservation_policy` contains negative or non-finite tolerances.
    pub fn validate(&self) -> Result<(), SobolError> {
        if !self.confidence_level.is_finite()
            || self.confidence_level <= 0.5
            || self.confidence_level >= 1.0
        {
            return Err(SobolError::InvalidExecutionPolicy {
                detail: "confidence_level must be finite and lie strictly in (0.5, 1.0)",
            });
        }
        self.conservation_policy
            .validate()
            .map_err(|err| match err {
                SimulationError::ConservationViolation { detail, .. } => {
                    SobolError::InvalidExecutionPolicy { detail }
                }
                other => SobolError::Simulation(other),
            })
    }
}

/// Returns the unscrambled 32-bit Joe & Kuo (2008) Sobol integer for zero-based `sample_index`
/// and `column_index in 0..64` using Antonov–Saleev Gray-code ordering (`i ^ (i >> 1)`).
///
/// # Errors
///
/// Returns [`SobolError::InvalidDimensionCount`] if `column_index >= 64`.
pub fn unscrambled_sobol_u32(sample_index: u32, column_index: usize) -> Result<u32, SobolError> {
    let Some(dir_row) = JOE_KUO_64_DIRECTION_NUMBERS.get(column_index) else {
        return Err(SobolError::InvalidDimensionCount {
            dimensions: column_index,
        });
    };
    let mut gray = sample_index ^ (sample_index >> 1);
    let mut acc = 0_u32;
    let mut bit = 0_usize;
    while gray != 0 {
        if (gray & 1) != 0 {
            acc ^= dir_row[bit];
        }
        gray >>= 1;
        bit += 1;
    }
    Ok(acc)
}

/// Precomputed per-`(replicate, column)` cryptographic binary-tree Owen scrambler.
#[derive(Debug, Clone, Copy)]
struct ColumnOwenScrambler {
    col_key: [u8; 32],
    top_tree_words: [u32; 16],
}

impl ColumnOwenScrambler {
    fn new(master_seed: &[u8; 32], replicate_one_based: u32, column_index: u32) -> Self {
        let rep_key = derive_sobol_scramble_key(master_seed, replicate_one_based);
        let mut preimage = [0_u8; 36];
        preimage[..32].copy_from_slice(&rep_key);
        preimage[32..36].copy_from_slice(&column_index.to_le_bytes());
        let col_key = sha256_bytes(&preimage);

        let mut rng = ChaCha20Rng::from_seed(col_key);
        rng.set_stream(0);
        rng.set_word_pos(0);
        let mut top_tree_words = [0_u32; 16];
        for slot in &mut top_tree_words {
            *slot = rng.next_u32();
        }
        Self {
            col_key,
            top_tree_words,
        }
    }

    fn scramble_u32(&self, unscrambled: u32) -> u32 {
        let mut flip_mask = 0_u32;
        for depth in 0..=TOP_TREE_CACHED_MAX_DEPTH {
            let prefix = if depth == 0 {
                0_u32
            } else {
                unscrambled >> (SOBOL_BITS - depth)
            };
            let node_idx = ((1_usize << depth) - 1) + (prefix as usize);
            let flip_bit = (self.top_tree_words[node_idx >> 5] >> (node_idx & 31)) & 1;
            flip_mask |= flip_bit << (SOBOL_BITS - 1 - depth);
        }

        let mut rng = ChaCha20Rng::from_seed(self.col_key);
        for depth in (TOP_TREE_CACHED_MAX_DEPTH + 1)..SOBOL_BITS {
            let prefix = unscrambled >> (SOBOL_BITS - depth);
            rng.set_stream(u64::from(depth));
            rng.set_word_pos(u128::from(prefix >> 5));
            let word = rng.next_u32();
            let flip_bit = (word >> (prefix & 31)) & 1;
            flip_mask |= flip_bit << (SOBOL_BITS - 1 - depth);
        }
        unscrambled ^ flip_mask
    }
}

/// Applies stateless cryptographic binary-tree nested uniform Owen (1995, 1998) scrambling across
/// all 32 dyadic bits of `unscrambled` for `(master_seed, replicate_one_based, column_index)`.
///
/// At every dyadic depth $k \in \{0, \dots, 31\}$, the bit permutation applied to bit $31 - k$
/// depends **exclusively** on the $k$-bit unscrambled prefix $\lfloor v / 2^{32 - k} \rfloor$,
/// preserving exact $(t, m, s)$-net stratification across all power-of-two sample counts.
#[must_use]
pub fn owen_scramble_u32(
    unscrambled: u32,
    master_seed: &[u8; 32],
    replicate_one_based: u32,
    column_index: u32,
) -> u32 {
    ColumnOwenScrambler::new(master_seed, replicate_one_based, column_index)
        .scramble_u32(unscrambled)
}

/// Pair of `samples × dimensions` Owen-scrambled Sobol base matrices $(\mathbf{A}^{(r)}, \mathbf{B}^{(r)})$
/// in $(0, 1)^d$ (`CONCEPT.md` §3.2).
pub type SobolBaseMatrices = (Vec<Vec<f64>>, Vec<Vec<f64>>);

/// Generates an Owen-scrambled $2d$-dimensional Joe–Kuo Sobol base design split into two
/// `samples × dimensions` matrices $(\mathbf{A}^{(r)}, \mathbf{B}^{(r)})$ in $(0, 1)^d$
/// (`CONCEPT.md` §3.2).
///
/// Each scrambled 32-bit coordinate $\tilde{v}$ maps to $(\tilde{v} + 0.5) \cdot 2^{-32} \in (0, 1)$,
/// yielding exact binary64 representation, exact mean $1/2$, and exact elementary dyadic interval
/// stratification $\lfloor 2^q u \rfloor = \tilde{v} \gg (32 - q)$ for all $q \in \{0, \dots, 32\}$.
///
/// # Errors
///
/// Returns [`SobolError::InvalidReplicateCount`] if `replicate_one_based == 0`,
/// [`SobolError::InvalidDimensionCount`] if `dimensions == 0` or `dimensions > 32`, or
fn validate_net_dimensions_and_samples(dimensions: usize, samples: u32) -> Result<(), SobolError> {
    if dimensions == 0 || dimensions > MAX_SOBOL_DIMENSIONS {
        return Err(SobolError::InvalidDimensionCount { dimensions });
    }
    if !(MIN_SOBOL_SAMPLES..=MAX_SOBOL_SAMPLES).contains(&samples) || !samples.is_power_of_two() {
        return Err(SobolError::NonPowerOfTwoSamples { samples });
    }
    Ok(())
}

/// [`SobolError::NonPowerOfTwoSamples`] if `samples` is not a power of two in `[16, 1_048_576]`.
pub fn generate_scrambled_sobol_ab_matrices(
    master_seed: &[u8; 32],
    replicate_one_based: u32,
    dimensions: usize,
    samples: u32,
) -> Result<SobolBaseMatrices, SobolError> {
    if replicate_one_based == 0 {
        return Err(SobolError::InvalidReplicateCount { replicates: 0 });
    }
    validate_net_dimensions_and_samples(dimensions, samples)?;

    let total_cols = 2 * dimensions;
    let scramblers: Vec<ColumnOwenScrambler> = (0..total_cols)
        .map(|col| ColumnOwenScrambler::new(master_seed, replicate_one_based, col as u32))
        .collect();

    let n_usize = samples as usize;
    let mut mat_a = vec![vec![0.0_f64; dimensions]; n_usize];
    let mut mat_b = vec![vec![0.0_f64; dimensions]; n_usize];

    for n in 0..samples {
        let row_idx = n as usize;
        for j in 0..dimensions {
            let raw_a = unscrambled_sobol_u32(n, j)?;
            let scr_a = scramblers[j].scramble_u32(raw_a);
            mat_a[row_idx][j] = (f64::from(scr_a) + 0.5) * EXP2_NEG_32;

            let col_b = dimensions + j;
            let raw_b = unscrambled_sobol_u32(n, col_b)?;
            let scr_b = scramblers[col_b].scramble_u32(raw_b);
            mat_b[row_idx][j] = (f64::from(scr_b) + 0.5) * EXP2_NEG_32;
        }
    }

    Ok((mat_a, mat_b))
}

/// Evaluates the upper Student-$t$ critical quantile $t_{(1 + c)/2,\, \nu}$ for two-sided
/// confidence level $c \in (0.5, 1.0)$ and degrees of freedom $\nu \ge 1$ using pure `libm`
/// arithmetic (`CONCEPT.md` §3.2).
///
/// # Errors
///
/// Returns [`SobolError::InvalidExecutionPolicy`] if `two_sided_confidence` is not in `(0.5, 1.0)`
/// or if `degrees_of_freedom == 0`.
///
/// # Examples
///
/// ```
/// use powsec_core::sobol::student_t_upper_quantile;
///
/// let t_df7 = student_t_upper_quantile(0.95, 7)?;
/// assert!((t_df7 - 2.364_624_251_59).abs() < 1.0e-10);
/// # Ok::<(), powsec_core::sobol::SobolError>(())
/// ```
pub fn student_t_upper_quantile(
    two_sided_confidence: f64,
    degrees_of_freedom: u32,
) -> Result<f64, SobolError> {
    if !two_sided_confidence.is_finite()
        || two_sided_confidence <= 0.5
        || two_sided_confidence >= 1.0
    {
        return Err(SobolError::InvalidExecutionPolicy {
            detail: "two_sided_confidence must be finite and lie strictly in (0.5, 1.0)",
        });
    }
    if degrees_of_freedom == 0 {
        return Err(SobolError::InvalidExecutionPolicy {
            detail: "Student-t degrees_of_freedom must be at least 1",
        });
    }

    if degrees_of_freedom == 1 {
        return Ok(libm::tan(0.5 * PI * two_sided_confidence));
    }
    if degrees_of_freedom == 2 {
        let c = two_sided_confidence;
        return Ok(c * libm::sqrt(2.0 / (1.0 - c * c)));
    }

    let target_two_sided_tail = 1.0 - two_sided_confidence;
    let nu = f64::from(degrees_of_freedom);
    let half_nu = 0.5 * nu;
    let log_beta = log_beta_half_nu_half(degrees_of_freedom);

    // Evaluate `true` when `t > 0` lies strictly below the target upper quantile (i.e. two-sided
    // tail > 1 - c, equivalently central probability < c), avoiding `1.0 - x` cancellation by
    // passing exact `x = nu / (nu + t^2)` and `y = t^2 / (nu + t^2)`.
    let is_below_quantile = |t: f64| -> bool {
        let t2 = t * t;
        let denom = nu + t2;
        let x = nu / denom;
        let y = t2 / denom;
        let bt = libm::exp(half_nu * libm::log(x) + 0.5 * libm::log(y) - log_beta);
        let threshold = beta_cf_crossover(half_nu, 0.5);
        if x.total_cmp(&threshold).is_lt() {
            let tail = bt * betacf_lentz(half_nu, 0.5, x) / half_nu;
            tail.total_cmp(&target_two_sided_tail).is_gt()
        } else {
            let central = 2.0 * bt * betacf_lentz(0.5, half_nu, y);
            central.total_cmp(&two_sided_confidence).is_lt()
        }
    };

    let mut lo = 0.0_f64;
    let mut hi = 2.0_f64;
    for _ in 0..MAX_QUANTILE_BRACKET_DOUBLINGS {
        if !is_below_quantile(hi) {
            break;
        }
        lo = hi;
        hi *= 2.0;
    }

    for _ in 0..BISECTION_ITERS {
        let mid = 0.5 * (lo + hi);
        if is_below_quantile(mid) {
            lo = mid;
        } else {
            hi = mid;
        }
    }
    Ok(0.5 * (lo + hi))
}

/// DLMF §8.17.22 continued-fraction symmetry crossover `(a + 1) / (a + b + 2)`.
fn beta_cf_crossover(a: f64, b: f64) -> f64 {
    (a + 1.0) / (a + b + 2.0)
}

/// Clamps near-zero Modified Lentz denominators away from zero without altering values with
/// magnitude `>= LENTZ_FPMIN`.
fn guard_lentz_fpmin(value: f64) -> f64 {
    if libm::fabs(value).total_cmp(&LENTZ_FPMIN).is_lt() {
        LENTZ_FPMIN
    } else {
        value
    }
}

/// Computes $\ln B(\nu / 2, 1/2)$ without `lgamma` subtraction cancellation via the exact
/// Gamma recurrence $B(a + 1, 1/2) = \frac{2a}{2a + 1} B(a, 1/2)$ from $B(1/2, 1/2) = \pi$ and
/// $B(1, 1/2) = 2$.
fn log_beta_half_nu_half(degrees_of_freedom: u32) -> f64 {
    let (mut m, mut log_b) = if degrees_of_freedom % 2 == 1 {
        (1_u32, libm::log(PI))
    } else {
        (2_u32, libm::log(2.0))
    };
    while m < degrees_of_freedom {
        log_b += libm::log(f64::from(m) / f64::from(m + 1));
        m += 2;
    }
    log_b
}

fn betacf_lentz(a: f64, b: f64, x: f64) -> f64 {
    betacf_lentz_with_iters(a, b, x).0
}

fn betacf_lentz_with_iters(a: f64, b: f64, x: f64) -> (f64, u32) {
    let qab = a + b;
    let qap = a + 1.0;
    let qam = a - 1.0;
    let mut c = 1.0_f64;
    let mut d = 1.0 / guard_lentz_fpmin(1.0 - qab * x / qap);
    let mut h = d;
    let mut iters_used = LENTZ_MAX_ITERS;

    for m in 1..=LENTZ_MAX_ITERS {
        let mf = f64::from(m);
        let m2 = 2.0 * mf;
        let aa_even = mf * (b - mf) * x / ((qam + m2) * (a + m2));
        d = 1.0 / guard_lentz_fpmin(1.0 + aa_even * d);
        c = guard_lentz_fpmin(1.0 + aa_even / c);
        h *= d * c;

        let aa_odd = -(a + mf) * (qab + mf) * x / ((a + m2) * (qap + m2));
        d = 1.0 / guard_lentz_fpmin(1.0 + aa_odd * d);
        c = guard_lentz_fpmin(1.0 + aa_odd / c);
        let del = d * c;
        h *= del;
        if libm::fabs(del - 1.0).total_cmp(&LENTZ_REL_EPS).is_le() {
            iters_used = m;
            break;
        }
    }
    (h, iters_used)
}

/// Three-branch mixed-null replicate aggregation summary for a single Sobol index
/// (`CONCEPT.md` §3.2).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct SobolIndexSummary {
    /// Count of outer Owen-scramble replicates with $\widehat{\operatorname{Var}}_r(g) > \varepsilon_{\text{sobol}}$.
    pub valid_replicates: u32,
    /// `true` **if and only if** `valid_replicates == 0` across all $R_{\text{scram}}$ scrambles.
    pub constant_estimand: bool,
    /// Point estimate (`None` when `valid_replicates == 0`, unique $\hat{S}_{r^*}$ when `1`, mean $\bar{S}$ when `>= 2`).
    pub point: Option<f64>,
    /// Replicate sample standard deviation $s_j$ (`None` when `valid_replicates < 2`).
    pub sample_std_dev: Option<f64>,
    /// Approximate replicate-based Student-$t$ half-width $t_{(1+c)/2,\, R_{\text{valid}}-1}\, s_j / \sqrt{R_{\text{valid}}}$ (`None` when `valid_replicates < 2`).
    pub ci_half_width: Option<f64>,
}

impl SobolIndexSummary {
    /// Encodes this summary as a deterministic RFC 8259 JSON object (`CONCEPT.md` §3.2).
    ///
    /// # Errors
    ///
    /// Returns [`SobolError::JsonEncode`] if any present `f64` value is non-finite.
    pub fn to_wire_json(&self) -> Result<WireJsonValue, SobolError> {
        let mut map = BTreeMap::new();
        map.insert(
            String::from("ci_half_width"),
            match self.ci_half_width {
                Some(v) => WireJsonValue::float_finite(v)?,
                None => WireJsonValue::Null,
            },
        );
        map.insert(
            String::from("constant_estimand"),
            WireJsonValue::Bool(self.constant_estimand),
        );
        map.insert(
            String::from("point"),
            match self.point {
                Some(v) => WireJsonValue::float_finite(v)?,
                None => WireJsonValue::Null,
            },
        );
        map.insert(
            String::from("sample_std_dev"),
            match self.sample_std_dev {
                Some(v) => WireJsonValue::float_finite(v)?,
                None => WireJsonValue::Null,
            },
        );
        map.insert(
            String::from("valid_replicates"),
            WireJsonValue::Number(WireJsonNumber::UnsignedInt(u64::from(
                self.valid_replicates,
            ))),
        );
        Ok(WireJsonValue::Object(map))
    }
}

/// First-order (Saltelli 2010) and total-effect (Jansen 1999) sensitivity report for one
/// configured `sobol_dimensions[]` coordinate.
#[derive(Debug, Clone, PartialEq)]
pub struct SobolDimensionReport {
    /// Coordinate identifier slug (`dimension_id`).
    pub dimension_id: String,
    /// Target RFC 6901 JSON Pointer (`target_pointer`).
    pub target_pointer: String,
    /// Aggregated Saltelli (2010) first-order sensitivity index $\hat{S}_j$.
    pub first_order: SobolIndexSummary,
    /// Aggregated Jansen (1999) total-effect sensitivity index $\hat{S}_{T_j}$.
    pub total_effect: SobolIndexSummary,
    /// Per-replicate first-order estimates (`None` on zero-variance replicates).
    pub per_replicate_first_order: Vec<Option<f64>>,
    /// Per-replicate total-effect estimates (`None` on zero-variance replicates).
    pub per_replicate_total_effect: Vec<Option<f64>>,
}

impl SobolDimensionReport {
    /// Encodes this dimension report as a deterministic RFC 8259 JSON object.
    ///
    /// # Errors
    ///
    /// Returns [`SobolError::JsonEncode`] if any floating-point estimate is non-finite.
    pub fn to_wire_json(&self) -> Result<WireJsonValue, SobolError> {
        let encode_opt_vec = |items: &[Option<f64>]| -> Result<WireJsonValue, SobolError> {
            let mut arr = Vec::with_capacity(items.len());
            for item in items {
                match item {
                    Some(v) => arr.push(WireJsonValue::float_finite(*v)?),
                    None => arr.push(WireJsonValue::Null),
                }
            }
            Ok(WireJsonValue::Array(arr))
        };

        let mut map = BTreeMap::new();
        map.insert(
            String::from("dimension_id"),
            WireJsonValue::String(self.dimension_id.clone()),
        );
        map.insert(
            String::from("first_order"),
            self.first_order.to_wire_json()?,
        );
        map.insert(
            String::from("per_replicate_first_order"),
            encode_opt_vec(&self.per_replicate_first_order)?,
        );
        map.insert(
            String::from("per_replicate_total_effect"),
            encode_opt_vec(&self.per_replicate_total_effect)?,
        );
        map.insert(
            String::from("target_pointer"),
            WireJsonValue::String(self.target_pointer.clone()),
        );
        map.insert(
            String::from("total_effect"),
            self.total_effect.to_wire_json()?,
        );
        Ok(WireJsonValue::Object(map))
    }
}

/// Pooled $(\mathbf{A}^{(r)}, \mathbf{B}^{(r)})$ mean, variance, and validity flag for outer
/// Owen-scramble replicate $r \in \{1, \dots, R_{\text{scram}}\}$.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct SobolReplicateDiagnostic {
    /// One-based replicate index $r \in \{1, \dots, R_{\text{scram}}\}$.
    pub replicate_one_based: u32,
    /// Pooled $2 N_{\text{sobol}}$-row mean $\bar{g}_r$.
    pub pooled_mean: f64,
    /// Pooled $2 N_{\text{sobol}}$-row centered variance $\widehat{\operatorname{Var}}_r(g)$.
    pub pooled_variance: f64,
    /// True iff $\widehat{\operatorname{Var}}_r(g) > \varepsilon_{\text{sobol}}$.
    pub valid: bool,
}

impl SobolReplicateDiagnostic {
    /// Encodes this replicate diagnostic as a deterministic RFC 8259 JSON object.
    ///
    /// # Errors
    ///
    /// Returns [`SobolError::JsonEncode`] if `pooled_mean` or `pooled_variance` is non-finite.
    pub fn to_wire_json(&self) -> Result<WireJsonValue, SobolError> {
        let mut map = BTreeMap::new();
        map.insert(
            String::from("pooled_mean"),
            WireJsonValue::float_finite(self.pooled_mean)?,
        );
        map.insert(
            String::from("pooled_variance"),
            WireJsonValue::float_finite(self.pooled_variance)?,
        );
        map.insert(
            String::from("replicate_one_based"),
            WireJsonValue::Number(WireJsonNumber::UnsignedInt(u64::from(
                self.replicate_one_based,
            ))),
        );
        map.insert(String::from("valid"), WireJsonValue::Bool(self.valid));
        Ok(WireJsonValue::Object(map))
    }
}

/// Complete global RQMC Sobol variance-attribution report across all replicates and dimensions.
#[derive(Debug, Clone, PartialEq)]
pub struct SobolSensitivityReport {
    /// Decomposed scalar estimand $g(\mathbf{u})$.
    pub estimand: SobolEstimand,
    /// Executed outer Owen-scramble replicate count $R_{\text{scram}} \ge 2$.
    pub scramble_replicates: u32,
    /// Valid replicate count $R_{\text{valid}} = |\mathcal{R}_{\text{valid}}|$.
    pub valid_replicates: u32,
    /// `true` iff `valid_replicates == 0`.
    pub constant_estimand: bool,
    /// Power-of-two base sample count $N_{\text{sobol}}$.
    pub sobol_samples: u32,
    /// Inner common-random-number trajectory count $M_{\text{inner}}$.
    pub inner_paths: u32,
    /// Executed horizon steps per inner trajectory.
    pub steps_per_path: u64,
    /// Total executed step evaluations $R_{\text{scram}} N_{\text{sobol}} (d + 2) M_{\text{inner}} N_{\text{steps}}$.
    pub total_step_evaluations: u64,
    /// Configured zero-variance floor $\varepsilon_{\text{sobol}}$.
    pub zero_variance_tol: f64,
    /// Two-sided confidence level used for Student-$t$ half-widths.
    pub confidence_level: f64,
    /// Per-replicate pooled mean/variance diagnostics in ascending order $r = 1 \dots R_{\text{scram}}$.
    pub replicates: Vec<SobolReplicateDiagnostic>,
    /// Per-dimension first-order and total-effect summaries in configuration order.
    pub dimensions: Vec<SobolDimensionReport>,
}

impl SobolSensitivityReport {
    /// Encodes this sensitivity report as a deterministic RFC 8259 JSON object.
    ///
    /// # Errors
    ///
    /// Returns [`SobolError::JsonEncode`] if any nested floating-point field is non-finite.
    pub fn to_wire_json(&self) -> Result<WireJsonValue, SobolError> {
        let estimand_name = match self.estimand {
            SobolEstimand::HashrateSurvivalExceedance => "hashrate_survival_exceedance",
            SobolEstimand::PeakEpochDurationSeconds => "peak_epoch_duration_seconds",
            SobolEstimand::MaxLogPriceDrawdown => "max_log_price_drawdown",
        };
        let mut rep_arr = Vec::with_capacity(self.replicates.len());
        for rep in &self.replicates {
            rep_arr.push(rep.to_wire_json()?);
        }
        let mut dim_arr = Vec::with_capacity(self.dimensions.len());
        for dim in &self.dimensions {
            dim_arr.push(dim.to_wire_json()?);
        }

        let mut map = BTreeMap::new();
        map.insert(
            String::from("confidence_level"),
            WireJsonValue::float_finite(self.confidence_level)?,
        );
        map.insert(
            String::from("constant_estimand"),
            WireJsonValue::Bool(self.constant_estimand),
        );
        map.insert(String::from("dimensions"), WireJsonValue::Array(dim_arr));
        map.insert(
            String::from("estimand"),
            WireJsonValue::String(String::from(estimand_name)),
        );
        map.insert(
            String::from("inner_paths"),
            WireJsonValue::Number(WireJsonNumber::UnsignedInt(u64::from(self.inner_paths))),
        );
        map.insert(String::from("replicates"), WireJsonValue::Array(rep_arr));
        map.insert(
            String::from("scramble_replicates"),
            WireJsonValue::Number(WireJsonNumber::UnsignedInt(u64::from(
                self.scramble_replicates,
            ))),
        );
        map.insert(
            String::from("sobol_samples"),
            WireJsonValue::Number(WireJsonNumber::UnsignedInt(u64::from(self.sobol_samples))),
        );
        map.insert(
            String::from("steps_per_path"),
            WireJsonValue::Number(WireJsonNumber::UnsignedInt(self.steps_per_path)),
        );
        map.insert(
            String::from("total_step_evaluations"),
            WireJsonValue::Number(WireJsonNumber::UnsignedInt(self.total_step_evaluations)),
        );
        map.insert(
            String::from("valid_replicates"),
            WireJsonValue::Number(WireJsonNumber::UnsignedInt(u64::from(
                self.valid_replicates,
            ))),
        );
        map.insert(
            String::from("zero_variance_tol"),
            WireJsonValue::float_finite(self.zero_variance_tol)?,
        );
        Ok(WireJsonValue::Object(map))
    }
}

/// Provenance-bound RQMC Sobol run receipt (`CONCEPT.md` §§3.1–3.2, `PSM-REQ-008`).
#[derive(Debug, Clone, PartialEq)]
pub struct SobolRunReceipt {
    /// Cryptographic configuration, schema, dataset manifest, seed, and target provenance.
    pub provenance: RunProvenance,
    /// Configured `rayon` thread count (`0` = automatic parallelism).
    pub rayon_threads_configured: usize,
    /// Inner trajectories with at least one equity wipeout across all A, B and hybrid rows.
    pub corporate_equity_wipeout_count: u64,
    /// Fraction of evaluated inner trajectories, not a population probability estimate.
    pub corporate_equity_wipeout_rate: f64,
    /// Complete RQMC Sobol sensitivity report.
    pub report: SobolSensitivityReport,
}

impl SobolRunReceipt {
    /// Encodes this run receipt as a deterministic RFC 8259 JSON object.
    ///
    /// # Errors
    ///
    /// Returns [`SobolError::JsonEncode`] if any numeric value in the report is non-finite.
    pub fn to_wire_json(&self) -> Result<WireJsonValue, SobolError> {
        let mut map = BTreeMap::new();
        map.insert(String::from("provenance"), self.provenance.to_wire_json());
        map.insert(
            String::from("corporate_equity_wipeout_count"),
            WireJsonValue::Number(WireJsonNumber::UnsignedInt(
                self.corporate_equity_wipeout_count,
            )),
        );
        map.insert(
            String::from("corporate_equity_wipeout_rate"),
            WireJsonValue::float_finite(self.corporate_equity_wipeout_rate)?,
        );
        map.insert(
            String::from("rayon_threads_configured"),
            WireJsonValue::Number(WireJsonNumber::UnsignedInt(
                self.rayon_threads_configured as u64,
            )),
        );
        map.insert(
            String::from("receipt_kind"),
            WireJsonValue::String(String::from("sobol_sensitivity")),
        );
        map.insert(String::from("report"), self.report.to_wire_json()?);
        Ok(WireJsonValue::Object(map))
    }

    /// Formats this run receipt as two-space-indented deterministic UTF-8 JSON with trailing newline.
    ///
    /// # Errors
    ///
    /// Returns [`SobolError::JsonEncode`] if any numeric value in the report is non-finite.
    pub fn to_pretty_json(&self) -> Result<String, SobolError> {
        Ok(self.to_wire_json()?.to_pretty_json()?)
    }
}

#[derive(Debug, Clone)]
struct FlatDesignTask {
    replicate_one_based: u32,
    coords: Vec<f64>,
}

/// Evaluates the RQMC Owen-scrambled Sobol sensitivity design against an arbitrary deterministic
/// estimand oracle `eval_fn(replicate_one_based, unit_coords)` (`CONCEPT.md` §3.2).
///
/// # Guarantees
///
/// - Constructs independent $2d$-dimensional Joe–Kuo scrambled nets $(\mathbf{A}^{(r)}, \mathbf{B}^{(r)})$
///   for $r = 1 \dots R_{\text{scram}}$ and radial column-replacement matrices $\mathbf{A}^{(r,j)}$.
/// - Evaluates all $R_{\text{scram}} N_{\text{sobol}} (d + 2)$ design rows into preallocated slots
///   via `rayon`, reporting the lowest-slot error deterministically and performing all sums in
///   strict ascending row and replicate order (`thread-count invariant`).
/// - Applies the three-branch mixed-null aggregation rule (`R_valid = 0, 1, >= 2`) identically to
///   Saltelli first-order and Jansen total-effect indices.
///
/// # Errors
///
/// Returns [`SobolError`] if dimension, replicate, sample, or confidence bounds are invalid, if a
/// dedicated `rayon` pool cannot be built, or if `eval_fn` returns an error or non-finite value.
#[allow(clippy::too_many_arguments)]
pub fn evaluate_sobol_with_oracle<F>(
    master_seed: &[u8; 32],
    dimension_meta: &[(String, String)],
    scramble_replicates: u32,
    sobol_samples: u32,
    inner_paths: u32,
    steps_per_path: u64,
    total_step_evaluations: u64,
    estimand: SobolEstimand,
    zero_variance_tol: f64,
    confidence_level: f64,
    rayon_threads: usize,
    eval_fn: F,
) -> Result<SobolSensitivityReport, SobolError>
where
    F: Fn(u32, &[f64]) -> Result<f64, SobolError> + Sync,
{
    let d = dimension_meta.len();
    if scramble_replicates < MIN_SOBOL_REPLICATES {
        return Err(SobolError::InvalidReplicateCount {
            replicates: scramble_replicates,
        });
    }
    validate_net_dimensions_and_samples(d, sobol_samples)?;
    if inner_paths == 0 {
        return Err(SobolError::ZeroInnerPaths);
    }
    if steps_per_path == 0 {
        return Err(SobolError::ZeroStepsRequested);
    }
    if !zero_variance_tol.is_finite() || zero_variance_tol <= 0.0 {
        return Err(SobolError::InvalidExecutionPolicy {
            detail: "sobol_zero_variance_tol must be finite and strictly positive",
        });
    }
    if !confidence_level.is_finite() || confidence_level <= 0.5 || confidence_level >= 1.0 {
        return Err(SobolError::InvalidExecutionPolicy {
            detail: "confidence_level must be finite and lie strictly in (0.5, 1.0)",
        });
    }

    let n_usize = sobol_samples as usize;
    let r_usize = scramble_replicates as usize;
    let blocks_per_rep = d + 2; // block 0 = A, block 1 = B, blocks 2..(d+2) = AB^{(0..d)}
    let rows_per_rep = blocks_per_rep * n_usize;
    let total_tasks = r_usize * rows_per_rep;

    let mut tasks: Vec<FlatDesignTask> = Vec::with_capacity(total_tasks);
    for r_idx in 0..r_usize {
        let rep_one = (r_idx as u32) + 1;
        let (mat_a, mat_b) =
            generate_scrambled_sobol_ab_matrices(master_seed, rep_one, d, sobol_samples)?;
        for row in &mat_a {
            tasks.push(FlatDesignTask {
                replicate_one_based: rep_one,
                coords: row.clone(),
            });
        }
        for row in &mat_b {
            tasks.push(FlatDesignTask {
                replicate_one_based: rep_one,
                coords: row.clone(),
            });
        }
        for j in 0..d {
            for n in 0..n_usize {
                let mut ab_row = mat_a[n].clone();
                ab_row[j] = mat_b[n][j];
                tasks.push(FlatDesignTask {
                    replicate_one_based: rep_one,
                    coords: ab_row,
                });
            }
        }
    }

    let mut slots: Vec<Option<Result<f64, SobolError>>> = vec![None; total_tasks];
    let run_parallel = |slots_slice: &mut [Option<Result<f64, SobolError>>]| {
        slots_slice
            .par_iter_mut()
            .enumerate()
            .for_each(|(slot_idx, slot)| {
                let task = &tasks[slot_idx];
                let res = eval_fn(task.replicate_one_based, &task.coords).and_then(|val| {
                    if val.is_finite() {
                        Ok(val)
                    } else {
                        Err(SobolError::InvalidExecutionPolicy {
                            detail: "Sobol estimand evaluation produced a non-finite value",
                        })
                    }
                });
                *slot = Some(res);
            });
    };

    run_in_sobol_pool(rayon_threads, || run_parallel(&mut slots))?;

    let mut values = Vec::with_capacity(total_tasks);
    for (slot_idx, slot_opt) in slots.into_iter().enumerate() {
        let res = match slot_opt {
            Some(r) => r,
            None => {
                let task = &tasks[slot_idx];
                eval_fn(task.replicate_one_based, &task.coords)
            }
        };
        values.push(res?);
    }

    let n_f64 = f64::from(sobol_samples);
    let two_n_f64 = 2.0 * n_f64;

    let mut replicates_diag = Vec::with_capacity(r_usize);
    let mut per_rep_first: Vec<Vec<Option<f64>>> = vec![vec![None; r_usize]; d];
    let mut per_rep_total: Vec<Vec<Option<f64>>> = vec![vec![None; r_usize]; d];
    let mut valid_rep_indices: Vec<usize> = Vec::with_capacity(r_usize);

    for r_idx in 0..r_usize {
        let base = r_idx * rows_per_rep;
        let g_a = &values[base..base + n_usize];
        let g_b = &values[base + n_usize..base + 2 * n_usize];

        // Shift both passes so a constant output has exactly zero variance, even when
        // summing its unshifted values would round the pooled mean away from the constant.
        let anchor = g_a[0];
        let mut delta_sum = 0.0_f64;
        for &v in g_a {
            delta_sum += v - anchor;
        }
        for &v in g_b {
            delta_sum += v - anchor;
        }
        let mean_delta = delta_sum / two_n_f64;
        let pooled_mean = anchor + mean_delta;

        let mut sq_sum = 0.0_f64;
        for &v in g_a {
            let centered = (v - anchor) - mean_delta;
            sq_sum += centered * centered;
        }
        for &v in g_b {
            let centered = (v - anchor) - mean_delta;
            sq_sum += centered * centered;
        }
        let pooled_variance = sq_sum / two_n_f64;
        let is_valid = pooled_variance > zero_variance_tol;

        replicates_diag.push(SobolReplicateDiagnostic {
            replicate_one_based: (r_idx as u32) + 1,
            pooled_mean,
            pooled_variance,
            valid: is_valid,
        });

        if is_valid {
            valid_rep_indices.push(r_idx);
            for j in 0..d {
                let ab_offset = base + (2 + j) * n_usize;
                let g_ab_j = &values[ab_offset..ab_offset + n_usize];

                let mut saltelli_num = 0.0_f64;
                let mut jansen_num = 0.0_f64;
                for n in 0..n_usize {
                    let centered_b = (g_b[n] - anchor) - mean_delta;
                    saltelli_num += centered_b * (g_ab_j[n] - g_a[n]);
                    let diff = g_a[n] - g_ab_j[n];
                    jansen_num += diff * diff;
                }
                let s_first = (saltelli_num / n_f64) / pooled_variance;
                let s_total = (jansen_num / two_n_f64) / pooled_variance;
                per_rep_first[j][r_idx] = Some(s_first);
                per_rep_total[j][r_idx] = Some(s_total);
            }
        }
    }

    let r_valid = valid_rep_indices.len() as u32;
    let constant_estimand = r_valid == 0;
    let t_crit = if r_valid >= 2 {
        Some(student_t_upper_quantile(confidence_level, r_valid - 1)?)
    } else {
        None
    };

    let mut dim_reports = Vec::with_capacity(d);
    for (j, (dim_id, ptr)) in dimension_meta.iter().enumerate() {
        let first_summary =
            aggregate_mixed_null_replicates(&per_rep_first[j], &valid_rep_indices, t_crit);
        let total_summary =
            aggregate_mixed_null_replicates(&per_rep_total[j], &valid_rep_indices, t_crit);
        dim_reports.push(SobolDimensionReport {
            dimension_id: dim_id.clone(),
            target_pointer: ptr.clone(),
            first_order: first_summary,
            total_effect: total_summary,
            per_replicate_first_order: per_rep_first[j].clone(),
            per_replicate_total_effect: per_rep_total[j].clone(),
        });
    }

    Ok(SobolSensitivityReport {
        estimand,
        scramble_replicates,
        valid_replicates: r_valid,
        constant_estimand,
        sobol_samples,
        inner_paths,
        steps_per_path,
        total_step_evaluations,
        zero_variance_tol,
        confidence_level,
        replicates: replicates_diag,
        dimensions: dim_reports,
    })
}

fn run_in_sobol_pool<T, F>(rayon_threads: usize, op: F) -> Result<T, SobolError>
where
    T: Send,
    F: FnOnce() -> T + Send,
{
    if rayon_threads == 0 {
        Ok(op())
    } else {
        let pool = rayon::ThreadPoolBuilder::new()
            .num_threads(rayon_threads)
            .build()
            .map_err(|err| SobolError::ThreadPoolBuild {
                detail: err.to_string(),
            })?;
        Ok(pool.install(op))
    }
}

fn aggregate_mixed_null_replicates(
    per_rep: &[Option<f64>],
    valid_indices: &[usize],
    t_crit: Option<f64>,
) -> SobolIndexSummary {
    let r_valid = valid_indices.len() as u32;
    match r_valid {
        0 => SobolIndexSummary {
            valid_replicates: 0,
            constant_estimand: true,
            point: None,
            sample_std_dev: None,
            ci_half_width: None,
        },
        1 => {
            let unique_val = per_rep[valid_indices[0]];
            SobolIndexSummary {
                valid_replicates: 1,
                constant_estimand: false,
                point: unique_val,
                sample_std_dev: None,
                ci_half_width: None,
            }
        }
        _ => {
            let count_f = f64::from(r_valid);
            let anchor = per_rep[valid_indices[0]].unwrap_or(0.0);
            let mut delta_sum = 0.0_f64;
            for &idx in valid_indices {
                if let Some(v) = per_rep[idx] {
                    delta_sum += v - anchor;
                }
            }
            let mean_delta = delta_sum / count_f;
            let mean = anchor + mean_delta;
            let mut sq = 0.0_f64;
            for &idx in valid_indices {
                if let Some(v) = per_rep[idx] {
                    let diff = (v - anchor) - mean_delta;
                    sq += diff * diff;
                }
            }
            let std_dev = libm::sqrt(sq / f64::from(r_valid - 1));
            let half_width = t_crit.map(|tc| tc * std_dev / libm::sqrt(count_f));
            SobolIndexSummary {
                valid_replicates: r_valid,
                constant_estimand: false,
                point: Some(mean),
                sample_std_dev: Some(std_dev),
                ci_half_width: half_width,
            }
        }
    }
}

/// Executes the coupled six-stage RQMC Owen-scrambled Sobol global sensitivity analyzer on
/// `verified` against `schema` under `policy` (`CONCEPT.md` §3.2, `PSM-REQ-002`, `PSM-REQ-008`).
///
/// # Guarantees
///
/// - Enforces checked `u64` step-evaluation budget `replicates * samples * (d + 2) * inner_paths * steps_per_path <= max_sobol_step_evaluations` prior to simulation.
/// - Evaluates every Sobol design row $\mathbf{u}$ via [`ScenarioConfig::transform_sobol_point`]
///   and simulates $M_{\text{inner}}$ trajectories with common random numbers ($m = 0 \dots M_{\text{inner}}-1$),
///   verifying all 11 step-level conservation laws at every simulated step.
/// - Produces bit-identical floating-point sensitivity estimates and JSON receipts across any
///   `rayon` thread count.
///
/// # Caller requirements
///
/// - `verified` must come from [`crate::scenario::load_verified_scenario_file`] and `schema` must
///   be the matching [`ScenarioSchemaContract`].
///
/// # Errors
///
/// Returns [`SobolError`] on policy, dimension, power-of-two sample, or evaluation-budget
/// violations, design-point transformation errors, or inner trajectory simulation errors.
///
/// # Cancellation and commit point
///
/// Pure in-memory computation without filesystem mutations; aborts and returns the deterministic
/// lowest-slot [`SobolError`] if any design evaluation fails.
///
/// # Non-guarantees
///
/// Outer Student-$t$ confidence half-widths quantify RQMC digital-net integration variance
/// conditional on fixed common-random-number inner path seeds rather than exact finite-sample
/// ratio-estimator coverage (`CONCEPT.md` §3.2).
///
/// # Examples
///
/// ```no_run
/// use std::path::Path;
/// use powsec_core::dataset::DatasetVerificationPolicy;
/// use powsec_core::orchestrator::ConservationTolerancePolicy;
/// use powsec_core::scenario::{ScenarioLoaderPolicy, load_verified_scenario_file};
/// use powsec_core::scenario_schema::ScenarioSchemaContract;
/// use powsec_core::sobol::{SobolExecutionPolicy, execute_sobol_sensitivity};
///
/// # fn main() -> Result<(), Box<dyn std::error::Error>> {
/// let loader = ScenarioLoaderPolicy {
///     schema_rel_path: String::from("configuration/scenario.schema.json"),
///     dataset_policy: DatasetVerificationPolicy {
///         max_json_depth: 32,
///         signaling_share_abs_tol: 1.0e-6,
///     },
/// };
/// let root = Path::new("../../..");
/// let schema = ScenarioSchemaContract::from_file(root, &loader.schema_rel_path, 32)?;
/// let verified = load_verified_scenario_file(
///     root,
///     "configuration/fixtures/valid-calm-stationary-no-treasury.json",
///     &loader,
/// )?;
/// let policy = SobolExecutionPolicy {
///     rayon_threads: 2,
///     confidence_level: 0.95,
///     override_replicates: Some(2),
///     override_samples: Some(16),
///     override_inner_paths: Some(2),
///     override_max_steps: Some(4),
///     conservation_policy: ConservationTolerancePolicy {
///         btc_abs_tol: 1.0e-9,
///         btc_rel_tol: 1.0e-12,
///         usd_abs_tol: 1.0e-4,
///         usd_rel_tol: 1.0e-12,
///     },
/// };
/// let receipt = execute_sobol_sensitivity(&verified, &schema, &policy)?;
/// assert_eq!(receipt.report.dimensions.len(), 4);
/// # Ok(())
/// # }
/// ```
pub fn execute_sobol_sensitivity(
    verified: &VerifiedScenario,
    schema: &ScenarioSchemaContract,
    policy: &SobolExecutionPolicy,
) -> Result<SobolRunReceipt, SobolError> {
    policy.validate()?;
    let sim = &verified.config.simulation;
    let d = sim.sobol_dimensions.len();
    let replicates = policy
        .override_replicates
        .unwrap_or(sim.sobol_scramble_replicates);
    if replicates < MIN_SOBOL_REPLICATES {
        return Err(SobolError::InvalidReplicateCount { replicates });
    }
    let samples = policy.override_samples.unwrap_or(sim.sobol_samples);
    validate_net_dimensions_and_samples(d, samples)?;

    let inner_paths = policy.override_inner_paths.unwrap_or(sim.sobol_inner_paths);
    if inner_paths == 0 {
        return Err(SobolError::ZeroInnerPaths);
    }

    let steps_per_path = match policy.override_max_steps {
        None => sim.total_steps,
        Some(0) => return Err(SobolError::ZeroStepsRequested),
        Some(cap) => cap.min(sim.total_steps),
    };
    if steps_per_path == 0 {
        return Err(SobolError::ZeroStepsRequested);
    }

    let total_step_evaluations = u64::from(replicates)
        .checked_mul(u64::from(samples))
        .and_then(|v| v.checked_mul((d as u64) + 2))
        .and_then(|v| v.checked_mul(u64::from(inner_paths)))
        .and_then(|v| v.checked_mul(steps_per_path))
        .ok_or(SobolError::SobolStepBudgetExceeded {
            requested_step_evaluations: u64::MAX,
            max_sobol_step_evaluations: sim.max_sobol_step_evaluations,
        })?;
    if total_step_evaluations > sim.max_sobol_step_evaluations {
        return Err(SobolError::SobolStepBudgetExceeded {
            requested_step_evaluations: total_step_evaluations,
            max_sobol_step_evaluations: sim.max_sobol_step_evaluations,
        });
    }

    let dim_meta: Vec<(String, String)> = sim
        .sobol_dimensions
        .iter()
        .map(|dim| (dim.dimension_id.clone(), dim.target_pointer.clone()))
        .collect();
    let estimand = sim.sobol_estimand;
    let inner_f64 = f64::from(inner_paths);
    // The checked step budget bounds this order-independent integer reduction.
    // Keep trajectory diagnostics separate from the generic scalar oracle report.
    let wipeouts = AtomicU64::new(0);

    let report = evaluate_sobol_with_oracle(
        &sim.master_seed,
        &dim_meta,
        replicates,
        samples,
        inner_paths,
        steps_per_path,
        total_step_evaluations,
        estimand,
        sim.sobol_zero_variance_tol,
        policy.confidence_level,
        policy.rayon_threads,
        |replicate_one_based, unit_coords| {
            let mutated_cfg: ScenarioConfig =
                verified.config.transform_sobol_point(unit_coords, schema)?;
            let mut sum_g = 0.0_f64;
            for m in 0..inner_paths {
                let (_final_state, summary) = simulate_single_path_detailed(
                    &mutated_cfg,
                    u64::from(m),
                    Some(steps_per_path),
                    &policy.conservation_policy,
                )
                .map_err(|err| SobolError::PathSimulation {
                    replicate_one_based,
                    path_index: err.path_index,
                    step_index: err.step_index,
                    source: err.source,
                })?;
                if summary.wiped_out_corporate_treasuries > 0 {
                    wipeouts.fetch_add(1, Ordering::Relaxed);
                }
                sum_g += summary.sobol_estimand_value(estimand);
            }
            Ok(sum_g / inner_f64)
        },
    )?;

    let corporate_equity_wipeout_count = wipeouts.into_inner();
    let evaluations = total_step_evaluations / steps_per_path;
    Ok(SobolRunReceipt {
        provenance: RunProvenance::from_verified_scenario(verified),
        rayon_threads_configured: policy.rayon_threads,
        corporate_equity_wipeout_count,
        corporate_equity_wipeout_rate: corporate_equity_wipeout_count as f64 / evaluations as f64,
        report,
    })
}

#[cfg(test)]
mod tests {
    use std::path::PathBuf;

    use super::*;
    use crate::dataset::DatasetVerificationPolicy;
    use crate::orchestrator::simulate_single_path;
    use crate::scenario::{ScenarioLoaderPolicy, load_verified_scenario_file};
    use crate::wire_json::parse_wire_json;

    fn repo_root() -> PathBuf {
        PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../..")
    }

    fn default_tol() -> ConservationTolerancePolicy {
        ConservationTolerancePolicy {
            btc_abs_tol: 1.0e-9,
            btc_rel_tol: 1.0e-12,
            usd_abs_tol: 1.0e-4,
            usd_rel_tol: 1.0e-12,
        }
    }

    #[test]
    fn unscrambled_joe_kuo_gray_code_matches_published_golden_vectors() {
        let scale = 1.0 / ((1_u64 << 32) as f64);
        let expected_first4 = [
            [0.0, 0.0, 0.0, 0.0],
            [0.5, 0.5, 0.5, 0.5],
            [0.75, 0.25, 0.25, 0.25],
            [0.25, 0.75, 0.75, 0.75],
        ];
        for (n, row) in expected_first4.iter().enumerate() {
            for (col, &exp) in row.iter().enumerate() {
                let got = f64::from(unscrambled_sobol_u32(n as u32, col).expect("col")) * scale;
                assert!((got - exp).abs() < 1.0e-15, "n={n} col={col}");
            }
        }
        let dim64_expected = [0.0, 0.5, 0.75, 0.25];
        for (n, &exp) in dim64_expected.iter().enumerate() {
            let got = f64::from(unscrambled_sobol_u32(n as u32, 63).expect("col63")) * scale;
            assert!((got - exp).abs() < 1.0e-15, "dim64 n={n}");
        }
        assert_eq!(
            unscrambled_sobol_u32(0, 64),
            Err(SobolError::InvalidDimensionCount { dimensions: 64 })
        );
    }

    #[test]
    fn owen_scrambled_matrices_satisfy_dyadic_stratification_and_replicate_independence() {
        let seed = [0x42_u8; 32];
        let (a1, b1) = generate_scrambled_sobol_ab_matrices(&seed, 1, 6, 64).expect("rep 1");
        let (a2, _b2) = generate_scrambled_sobol_ab_matrices(&seed, 2, 6, 64).expect("rep 2");
        assert_ne!(a1, a2);
        assert_ne!(a1, b1);

        for col in 0..6 {
            let mut buckets = [false; 64];
            for row in &a1 {
                let idx = (row[col] * 64.0) as usize;
                assert!(idx < 64);
                assert!(!buckets[idx], "duplicate dyadic bucket {idx} in col {col}");
                buckets[idx] = true;
            }
            assert!(buckets.into_iter().all(|hit| hit));
        }
    }

    #[test]
    fn student_t_upper_quantile_matches_scipy_golden_values() {
        let golden_095 = [
            (1_u32, 12.706_204_736_174_705),
            (2, 4.302_652_729_749_464),
            (3, 3.182_446_305_283_709_5),
            (4, 2.776_445_105_197_794_3),
            (7, 2.364_624_251_592_785_3),
            (15, 2.131_449_545_559_775_5),
            (31, 2.039_513_446_396_408_6),
            (63, 1.998_340_542_520_741_7),
            (127, 1.978_819_534_702_854),
            (255, 1.969_310_569_849_875_2),
        ];
        for (df, expected) in golden_095 {
            let got = student_t_upper_quantile(0.95, df).expect("t quantile");
            let rel_err = libm::fabs(got - expected) / expected;
            assert!(
                rel_err < 1.0e-13,
                "df={df}: got={got}, expected={expected}, rel_err={rel_err}"
            );
        }
        let got_99_df7 = student_t_upper_quantile(0.99, 7).expect("t 0.99 df 7");
        assert!(libm::fabs(got_99_df7 - 3.499_483_297_350_494) < 1.0e-12);
    }

    #[test]
    fn analytical_linear_and_interaction_models_recover_theoretical_sobol_indices() {
        let seed = [0x07_u8; 32];
        let meta = vec![
            (String::from("x1"), String::from("/p1")),
            (String::from("x2"), String::from("/p2")),
            (String::from("x3-dummy"), String::from("/p3")),
        ];
        // f(u) = u1 + 2 * u2 + 0 * u3 => Var(u1) = 1/12, Var(2*u2) = 4/12 => S1 = 0.2, S2 = 0.8, S3 = 0.0
        let rep = evaluate_sobol_with_oracle(
            &seed,
            &meta,
            8,
            256,
            1,
            1,
            8 * 256 * 5,
            SobolEstimand::MaxLogPriceDrawdown,
            1.0e-15,
            0.95,
            2,
            |_r, u| Ok(u[0] + 2.0 * u[1]),
        )
        .expect("linear sobol");

        assert_eq!(rep.valid_replicates, 8);
        assert!(!rep.constant_estimand);
        let s1 = rep.dimensions[0].first_order.point.expect("s1");
        let s2 = rep.dimensions[1].first_order.point.expect("s2");
        let s3 = rep.dimensions[2].first_order.point.expect("s3");
        let st1 = rep.dimensions[0].total_effect.point.expect("st1");
        let st2 = rep.dimensions[1].total_effect.point.expect("st2");
        let st3 = rep.dimensions[2].total_effect.point.expect("st3");
        assert!(libm::fabs(s1 - 0.2) < 0.015, "s1={s1}");
        assert!(libm::fabs(s2 - 0.8) < 0.015, "s2={s2}");
        assert!(libm::fabs(s3) < 1.0e-12, "s3={s3}");
        assert!(libm::fabs(st1 - 0.2) < 0.015, "st1={st1}");
        assert!(libm::fabs(st2 - 0.8) < 0.015, "st2={st2}");
        assert!(libm::fabs(st3) < 1.0e-12, "st3={st3}");

        // Pure multiplicative interaction f(u) = (u1 - 0.5) * (u2 - 0.5): S1 = S2 = 0, ST1 = ST2 = 1.
        let inter = evaluate_sobol_with_oracle(
            &seed,
            &meta[..2],
            8,
            256,
            1,
            1,
            8 * 256 * 4,
            SobolEstimand::MaxLogPriceDrawdown,
            1.0e-15,
            0.95,
            2,
            |_r, u| Ok((u[0] - 0.5) * (u[1] - 0.5)),
        )
        .expect("interaction sobol");
        let inter_s1 = inter.dimensions[0].first_order.point.expect("inter s1");
        let inter_st1 = inter.dimensions[0].total_effect.point.expect("inter st1");
        assert!(libm::fabs(inter_s1) < 0.03, "inter_s1={inter_s1}");
        assert!(libm::fabs(inter_st1 - 1.0) < 0.03, "inter_st1={inter_st1}");
    }

    #[test]
    fn nonbinary_constants_have_exact_zero_variance_and_null_indices()
    -> Result<(), Box<dyn std::error::Error>> {
        let meta = [(String::from("x"), String::from("/x"))];
        for c in [0.1, 0.037_073_883_388_504_036] {
            for samples in [16, 32, 64, 128, 256] {
                let report = evaluate_sobol_with_oracle(
                    &[7; 32],
                    &meta,
                    2,
                    samples,
                    1,
                    1,
                    6 * u64::from(samples),
                    SobolEstimand::MaxLogPriceDrawdown,
                    1.0e-35,
                    0.95,
                    2,
                    |_, _| Ok(c),
                )?;
                assert_eq!(report.valid_replicates, 0);
                assert!(report.constant_estimand);
                for replicate in &report.replicates {
                    assert_eq!(replicate.pooled_mean, c);
                    assert_eq!(replicate.pooled_variance, 0.0);
                    assert!(!replicate.valid);
                }
                let dim = &report.dimensions[0];
                for summary in [&dim.first_order, &dim.total_effect] {
                    assert_eq!(summary.valid_replicates, 0);
                    assert!(summary.constant_estimand);
                    assert_eq!(summary.point, None);
                    assert_eq!(summary.sample_std_dev, None);
                    assert_eq!(summary.ci_half_width, None);
                    let json = summary.to_wire_json()?;
                    for field in ["point", "sample_std_dev", "ci_half_width"] {
                        assert_eq!(json.as_object()?[field], WireJsonValue::Null);
                    }
                }
            }
            let repeated = aggregate_mixed_null_replicates(
                &[None, Some(c), Some(c), Some(c)],
                &[1, 2, 3],
                Some(2.0),
            );
            assert_eq!(repeated.point, Some(c));
            assert_eq!(repeated.sample_std_dev, Some(0.0));
            assert_eq!(repeated.ci_half_width, Some(0.0));
        }
        Ok(())
    }

    #[test]
    fn asymmetric_shifted_moments_match_exact_population_and_sample_formulas()
    -> Result<(), SobolError> {
        // Each scrambled net places exactly one quarter of its points in the first quartile.
        // The dyadic increment keeps both the mean shift and variance exactly representable.
        let increment = 1.0 / 1024.0;
        let report = evaluate_sobol_with_oracle(
            &[7; 32],
            &[(String::from("x"), String::from("/x"))],
            2,
            16,
            1,
            1,
            96,
            SobolEstimand::MaxLogPriceDrawdown,
            1.0e-35,
            0.95,
            2,
            |_, u| {
                Ok(if u[0] < 0.25 {
                    100.1 + increment
                } else {
                    100.1
                })
            },
        )?;
        for replicate in &report.replicates {
            assert_eq!(replicate.pooled_mean, 100.1 + increment / 4.0);
            assert_eq!(
                replicate.pooled_variance,
                3.0 * increment * increment / 16.0
            );
        }
        // Three low values and one high value give a sample variance of increment² / 4.
        let values = [
            None,
            Some(100.1),
            Some(100.1 + increment),
            None,
            Some(100.1),
            Some(100.1),
        ];
        let index = aggregate_mixed_null_replicates(&values, &[1, 2, 4, 5], Some(3.0));
        assert_eq!(index.point, Some(100.1 + increment / 4.0));
        assert_eq!(index.sample_std_dev, Some(increment / 2.0));
        assert_eq!(index.ci_half_width, Some(3.0 * increment / 4.0));
        Ok(())
    }

    #[test]
    fn mixed_null_replicate_aggregation_covers_zero_one_and_multiple_valid_branches() {
        let seed = [0x99_u8; 32];
        let meta = vec![
            (String::from("d1"), String::from("/d1")),
            (String::from("d2"), String::from("/d2")),
        ];

        // Branch 1: R_valid == 0 (all replicates constant).
        let r0 = evaluate_sobol_with_oracle(
            &seed,
            &meta,
            4,
            16,
            1,
            1,
            4 * 16 * 4,
            SobolEstimand::HashrateSurvivalExceedance,
            1.0e-12,
            0.95,
            2,
            |_r, _u| Ok(0.0),
        )
        .expect("R_valid = 0");
        assert_eq!(r0.valid_replicates, 0);
        assert!(r0.constant_estimand);
        for dim in &r0.dimensions {
            assert_eq!(dim.first_order.valid_replicates, 0);
            assert!(dim.first_order.constant_estimand);
            assert_eq!(dim.first_order.point, None);
            assert_eq!(dim.first_order.ci_half_width, None);
            assert!(dim.total_effect.constant_estimand);
            assert_eq!(dim.total_effect.point, None);
            assert_eq!(dim.total_effect.ci_half_width, None);
        }

        // Branch 2: R_valid == 1 (only replicate 3 has non-zero variance; others constant).
        let r1 = evaluate_sobol_with_oracle(
            &seed,
            &meta,
            4,
            32,
            1,
            1,
            4 * 32 * 4,
            SobolEstimand::HashrateSurvivalExceedance,
            1.0e-12,
            0.95,
            2,
            |rep, u| {
                if rep == 3 {
                    Ok(u[0] + 0.5 * u[1])
                } else {
                    Ok(0.0)
                }
            },
        )
        .expect("R_valid = 1");
        assert_eq!(r1.valid_replicates, 1);
        assert!(!r1.constant_estimand);
        for dim in &r1.dimensions {
            assert_eq!(dim.first_order.valid_replicates, 1);
            assert!(!dim.first_order.constant_estimand);
            assert!(dim.first_order.point.is_some());
            assert_eq!(dim.first_order.sample_std_dev, None);
            assert_eq!(dim.first_order.ci_half_width, None);
            assert_eq!(
                dim.per_replicate_first_order
                    .iter()
                    .filter(|x| x.is_some())
                    .count(),
                1
            );
        }

        // Branch 3: R_valid == 3 out of 5 scrambles (replicates 1, 3, 5 valid; 2, 4 null).
        let r3 = evaluate_sobol_with_oracle(
            &seed,
            &meta,
            5,
            32,
            1,
            1,
            5 * 32 * 4,
            SobolEstimand::HashrateSurvivalExceedance,
            1.0e-12,
            0.95,
            2,
            |rep, u| {
                if rep % 2 == 1 {
                    Ok(2.0 * u[0] + u[1])
                } else {
                    Ok(1.0)
                }
            },
        )
        .expect("R_valid = 3 of 5");
        assert_eq!(r3.valid_replicates, 3);
        assert!(!r3.constant_estimand);
        for dim in &r3.dimensions {
            assert_eq!(dim.first_order.valid_replicates, 3);
            assert!(!dim.first_order.constant_estimand);
            assert!(dim.first_order.point.is_some());
            assert!(dim.first_order.sample_std_dev.is_some());
            assert!(dim.first_order.ci_half_width.expect("hw") >= 0.0);
            assert_eq!(dim.per_replicate_first_order[1], None);
            assert_eq!(dim.per_replicate_first_order[3], None);
        }
    }

    #[test]
    fn sobol_preserves_inner_failure_location_and_source() -> Result<(), Box<dyn std::error::Error>>
    {
        use std::error::Error;
        let root = repo_root();
        let loader = ScenarioLoaderPolicy {
            schema_rel_path: String::from("configuration/scenario.schema.json"),
            dataset_policy: DatasetVerificationPolicy {
                max_json_depth: 32,
                signaling_share_abs_tol: 1.0e-6,
            },
        };
        let schema = ScenarioSchemaContract::from_file(&root, &loader.schema_rel_path, 32)?;
        let path = "configuration/baseline-bitcoin-2026.json";
        let mut verified = load_verified_scenario_file(&root, path, &loader)?;
        // Design transforms decode the original wire data, so set the budget there as well.
        let raw = std::fs::read_to_string(root.join(path))?.replace(
            "\"max_blocks_per_step\": 100000",
            "\"max_blocks_per_step\": 1",
        );
        verified.config =
            crate::scenario::parse_and_validate_scenario_bytes(raw.as_bytes(), &schema, 32)?;
        let policy = SobolExecutionPolicy {
            rayon_threads: 2,
            confidence_level: 0.95,
            override_replicates: Some(2),
            override_samples: Some(16),
            override_inner_paths: Some(3),
            override_max_steps: Some(4),
            conservation_policy: default_tol(),
        };
        let failure = execute_sobol_sensitivity(&verified, &schema, &policy)
            .err()
            .ok_or("block budget must fail")?;
        let SobolError::PathSimulation {
            replicate_one_based: 1,
            path_index,
            step_index: Some(step),
            source,
        } = &failure
        else {
            return Err("missing inner path context".into());
        };
        assert_eq!(
            *source,
            SimulationError::StepBlockBudgetExceeded {
                path_index: *path_index,
                step_index: *step,
                max_blocks_per_step: 1
            }
        );
        assert_eq!(
            failure.to_string(),
            format!("Sobol replicate 1, inner path {path_index} failed at step {step}: {source}")
        );
        assert_eq!(
            failure
                .source()
                .and_then(|e| e.downcast_ref::<SimulationError>()),
            Some(source)
        );
        let before = SobolError::PathSimulation {
            replicate_one_based: 3,
            path_index: 7,
            step_index: None,
            source: source.clone(),
        };
        assert_eq!(
            before.to_string(),
            format!("Sobol replicate 3, inner path 7 failed before step 0: {source}")
        );
        assert_eq!(
            before
                .source()
                .and_then(|e| e.downcast_ref::<SimulationError>()),
            Some(source)
        );
        Ok(())
    }

    #[test]
    fn coupled_sobol_sensitivity_is_thread_count_invariant_and_roundtrips_json()
    -> Result<(), Box<dyn std::error::Error>> {
        let root = repo_root();
        let loader = ScenarioLoaderPolicy {
            schema_rel_path: String::from("configuration/scenario.schema.json"),
            dataset_policy: DatasetVerificationPolicy {
                max_json_depth: 32,
                signaling_share_abs_tol: 1.0e-6,
            },
        };
        let schema =
            ScenarioSchemaContract::from_file(&root, &loader.schema_rel_path, 32).expect("schema");
        let mut verified =
            load_verified_scenario_file(&root, "configuration/baseline-bitcoin-2026.json", &loader)
                .expect("baseline scenario");
        verified.config.simulation.sobol_estimand = SobolEstimand::MaxLogPriceDrawdown;

        let pol_t1 = SobolExecutionPolicy {
            rayon_threads: 1,
            confidence_level: 0.95,
            override_replicates: Some(3),
            override_samples: Some(16),
            override_inner_paths: Some(3),
            override_max_steps: Some(4),
            conservation_policy: default_tol(),
        };
        let pol_t3 = SobolExecutionPolicy {
            rayon_threads: 3,
            ..pol_t1
        };

        let rec1 = execute_sobol_sensitivity(&verified, &schema, &pol_t1).expect("sobol t1");
        let rec3 = execute_sobol_sensitivity(&verified, &schema, &pol_t3).expect("sobol t3");
        assert_eq!(rec1.report, rec3.report);
        assert_eq!(rec1.corporate_equity_wipeout_count, 0);
        assert_eq!(rec3.corporate_equity_wipeout_rate, 0.0);
        assert_eq!(rec1.provenance, rec3.provenance);
        // 3 replicates * 16 samples * (6 + 2) blocks * 3 inner_paths * 4 steps = 4608.
        assert_eq!(rec1.report.total_step_evaluations, 4_608);
        assert_eq!(rec1.report.replicates[0].replicate_one_based, 1);
        assert_eq!(rec1.report.replicates[1].replicate_one_based, 2);
        assert_eq!(rec1.report.replicates[2].replicate_one_based, 3);
        assert!(rec1.report.replicates[0].pooled_mean > 1.0e-5);

        // Verify exact CRN inner-path arithmetic on replicate 1 against direct trajectory average.
        let (mat_a, mat_b) =
            generate_scrambled_sobol_ab_matrices(&verified.config.simulation.master_seed, 1, 6, 16)
                .expect("ab matrices");
        let mut expected_ab_sum = 0.0_f64;
        for row in mat_a.iter().chain(mat_b.iter()) {
            let mutated = verified
                .config
                .transform_sobol_point(row, &schema)
                .expect("transform");
            let mut inner_sum = 0.0_f64;
            for m in 0..3_u64 {
                let (_st, summary) =
                    simulate_single_path(&mutated, m, Some(4), &default_tol()).expect("sim");
                inner_sum +=
                    summary.sobol_estimand_value(verified.config.simulation.sobol_estimand);
            }
            expected_ab_sum += inner_sum / 3.0;
        }
        let expected_pooled_mean = expected_ab_sum / 32.0;
        assert!(
            (rec1.report.replicates[0].pooled_mean - expected_pooled_mean).abs() < 1.0e-12,
            "pooled_mean={} vs expected={expected_pooled_mean}",
            rec1.report.replicates[0].pooled_mean
        );

        let json_text = rec1.to_pretty_json().expect("pretty json");
        let parsed = parse_wire_json(&json_text, 32).expect("parse json");
        assert_eq!(rec1.provenance.policy_sha256, None);
        assert_eq!(
            parsed.as_object()?["provenance"].as_object()?["policy_sha256"],
            WireJsonValue::Null
        );
        let mut governed = rec3;
        let digest = "a".repeat(64);
        governed.provenance = governed.provenance.with_policy_sha256(&digest);
        let json = governed.to_wire_json()?;
        assert_eq!(
            json.as_object()?["provenance"].as_object()?["policy_sha256"].as_str()?,
            digest
        );
        assert_eq!(
            parsed
                .as_object()
                .expect("obj")
                .get("receipt_kind")
                .and_then(|v| v.as_str().ok()),
            Some("sobol_sensitivity")
        );

        // Every design row starts with tiny equity and immediate passive sales.
        // Count inner trajectories, not steps, design points or replicates.
        let stressed = include_str!("../../../../configuration/baseline-bitcoin-2026.json")
            .replace(
                "\"initial_mnav_multiple\": 1.18",
                "\"initial_mnav_multiple\": 1e-300",
            )
            .replace(
                "\"index_exclusion_start_day\": 15.0",
                "\"index_exclusion_start_day\": 0.0",
            )
            .replace(
                "\"index_outflow_equity_impact\": 0.85",
                "\"index_outflow_equity_impact\": 10.0",
            );
        let mut wipeout = verified.clone();
        wipeout.config =
            crate::scenario::parse_and_validate_scenario_bytes(stressed.as_bytes(), &schema, 32)?;
        let stressed_receipt = execute_sobol_sensitivity(&wipeout, &schema, &pol_t3)?;
        let wire = stressed_receipt.to_wire_json()?;
        assert_eq!(
            wire.as_object()?["corporate_equity_wipeout_count"].as_u64_exact()?,
            1152
        );
        assert_eq!(
            wire.as_object()?["corporate_equity_wipeout_rate"].as_f64_finite()?,
            1.0
        );

        // Exact step-evaluation budget boundary (`4608` succeeds; `4607` and u64 overflow fail fast).
        let mut exact_budget_verified = verified.clone();
        exact_budget_verified
            .config
            .simulation
            .max_sobol_step_evaluations = 4_608;
        assert!(execute_sobol_sensitivity(&exact_budget_verified, &schema, &pol_t1).is_ok());

        // Replicate boundary checks on execute_sobol_sensitivity (`1` rejected, `2` and `3` accepted).
        assert_eq!(
            execute_sobol_sensitivity(
                &exact_budget_verified,
                &schema,
                &SobolExecutionPolicy {
                    override_replicates: Some(1),
                    ..pol_t1
                }
            ),
            Err(SobolError::InvalidReplicateCount { replicates: 1 })
        );
        assert!(
            execute_sobol_sensitivity(
                &exact_budget_verified,
                &schema,
                &SobolExecutionPolicy {
                    override_replicates: Some(2),
                    ..pol_t1
                }
            )
            .is_ok()
        );

        exact_budget_verified
            .config
            .simulation
            .max_sobol_step_evaluations = 4_607;
        assert_eq!(
            execute_sobol_sensitivity(&exact_budget_verified, &schema, &pol_t1),
            Err(SobolError::SobolStepBudgetExceeded {
                requested_step_evaluations: 4_608,
                max_sobol_step_evaluations: 4_607,
            })
        );

        let mut overflow_verified = verified.clone();
        overflow_verified.config.simulation.total_steps = u64::MAX;
        let overflow_pol = SobolExecutionPolicy {
            override_max_steps: Some(u64::MAX),
            ..pol_t1
        };
        assert!(matches!(
            execute_sobol_sensitivity(&overflow_verified, &schema, &overflow_pol),
            Err(SobolError::SobolStepBudgetExceeded {
                requested_step_evaluations: u64::MAX,
                ..
            })
        ));

        // Dimension and sample boundary checks on execute_sobol_sensitivity.
        let mut zero_dim_verified = verified.clone();
        zero_dim_verified.config.simulation.sobol_dimensions.clear();
        zero_dim_verified
            .config
            .simulation
            .max_sobol_step_evaluations = 0;
        assert_eq!(
            execute_sobol_sensitivity(&zero_dim_verified, &schema, &pol_t1),
            Err(SobolError::InvalidDimensionCount { dimensions: 0 })
        );

        let first_dim = verified.config.simulation.sobol_dimensions[0].clone();
        let mut max_dim_verified = verified.clone();
        max_dim_verified.config.simulation.sobol_dimensions = vec![first_dim.clone(); 32];
        // For 32 dimensions and 3 replicates: 3 * 16 * (32 + 2) * 1 * 1 = 1632 evaluations.
        max_dim_verified
            .config
            .simulation
            .max_sobol_step_evaluations = 1_631;
        let pol_1x1 = SobolExecutionPolicy {
            override_inner_paths: Some(1),
            override_max_steps: Some(1),
            ..pol_t1
        };
        assert_eq!(
            execute_sobol_sensitivity(&max_dim_verified, &schema, &pol_1x1),
            Err(SobolError::SobolStepBudgetExceeded {
                requested_step_evaluations: 1_632,
                max_sobol_step_evaluations: 1_631,
            })
        );

        let mut over_dim_verified = verified;
        over_dim_verified.config.simulation.sobol_dimensions = vec![first_dim; 33];
        over_dim_verified
            .config
            .simulation
            .max_sobol_step_evaluations = 0;
        assert_eq!(
            execute_sobol_sensitivity(&over_dim_verified, &schema, &pol_1x1),
            Err(SobolError::InvalidDimensionCount { dimensions: 33 })
        );

        for bad_samples in [8_u32, 24_u32, 2_097_152_u32] {
            let bad_pol = SobolExecutionPolicy {
                override_samples: Some(bad_samples),
                ..pol_1x1
            };
            assert_eq!(
                execute_sobol_sensitivity(&exact_budget_verified, &schema, &bad_pol),
                Err(SobolError::NonPowerOfTwoSamples {
                    samples: bad_samples
                })
            );
        }
        Ok(())
    }

    #[test]
    fn sobol_domain_guards_and_error_formatting_reject_invalid_inputs() {
        use std::error::Error as _;

        let seed = [0x12_u8; 32];
        assert_eq!(
            generate_scrambled_sobol_ab_matrices(&seed, 0, 2, 16),
            Err(SobolError::InvalidReplicateCount { replicates: 0 })
        );
        assert_eq!(
            generate_scrambled_sobol_ab_matrices(&seed, 1, 0, 16),
            Err(SobolError::InvalidDimensionCount { dimensions: 0 })
        );
        assert_eq!(
            generate_scrambled_sobol_ab_matrices(&seed, 1, 33, 16),
            Err(SobolError::InvalidDimensionCount { dimensions: 33 })
        );
        assert_eq!(
            generate_scrambled_sobol_ab_matrices(&seed, 1, 2, 15),
            Err(SobolError::NonPowerOfTwoSamples { samples: 15 })
        );
        assert!(student_t_upper_quantile(0.5, 4).is_err());
        assert!(student_t_upper_quantile(1.0, 4).is_err());
        assert!(student_t_upper_quantile(0.95, 0).is_err());

        let meta = vec![(String::from("x"), String::from("/x"))];
        assert_eq!(
            evaluate_sobol_with_oracle(
                &seed,
                &[],
                2,
                16,
                1,
                1,
                64,
                SobolEstimand::PeakEpochDurationSeconds,
                1.0e-12,
                0.95,
                1,
                |_r, _u| Ok(1.0),
            ),
            Err(SobolError::InvalidDimensionCount { dimensions: 0 })
        );
        assert_eq!(
            evaluate_sobol_with_oracle(
                &seed,
                &meta,
                1,
                16,
                1,
                1,
                64,
                SobolEstimand::PeakEpochDurationSeconds,
                1.0e-12,
                0.95,
                1,
                |_r, _u| Ok(1.0),
            ),
            Err(SobolError::InvalidReplicateCount { replicates: 1 })
        );
        assert_eq!(
            evaluate_sobol_with_oracle(
                &seed,
                &meta,
                2,
                20,
                1,
                1,
                64,
                SobolEstimand::PeakEpochDurationSeconds,
                1.0e-12,
                0.95,
                1,
                |_r, _u| Ok(1.0),
            ),
            Err(SobolError::NonPowerOfTwoSamples { samples: 20 })
        );
        assert_eq!(
            evaluate_sobol_with_oracle(
                &seed,
                &meta,
                2,
                16,
                0,
                1,
                64,
                SobolEstimand::PeakEpochDurationSeconds,
                1.0e-12,
                0.95,
                1,
                |_r, _u| Ok(1.0),
            ),
            Err(SobolError::ZeroInnerPaths)
        );
        assert_eq!(
            evaluate_sobol_with_oracle(
                &seed,
                &meta,
                2,
                16,
                1,
                0,
                64,
                SobolEstimand::PeakEpochDurationSeconds,
                1.0e-12,
                0.95,
                1,
                |_r, _u| Ok(1.0),
            ),
            Err(SobolError::ZeroStepsRequested)
        );
        assert!(
            evaluate_sobol_with_oracle(
                &seed,
                &meta,
                2,
                16,
                1,
                1,
                64,
                SobolEstimand::PeakEpochDurationSeconds,
                0.0,
                0.95,
                1,
                |_r, _u| Ok(1.0),
            )
            .is_err()
        );
        assert!(
            evaluate_sobol_with_oracle(
                &seed,
                &meta,
                2,
                16,
                1,
                1,
                64,
                SobolEstimand::PeakEpochDurationSeconds,
                1.0e-12,
                0.95,
                1,
                |_r, _u| Ok(f64::NAN),
            )
            .is_err()
        );

        let without_source = [
            SobolError::InvalidExecutionPolicy { detail: "bad" },
            SobolError::InvalidDimensionCount { dimensions: 99 },
            SobolError::InvalidReplicateCount { replicates: 1 },
            SobolError::NonPowerOfTwoSamples { samples: 12 },
            SobolError::ZeroInnerPaths,
            SobolError::ZeroStepsRequested,
            SobolError::SobolStepBudgetExceeded {
                requested_step_evaluations: 10,
                max_sobol_step_evaluations: 5,
            },
            SobolError::ThreadPoolBuild {
                detail: String::from("pool err"),
            },
        ];
        for err in &without_source {
            assert!(!err.to_string().is_empty());
            assert!(err.source().is_none());
        }

        let with_source = [
            SobolError::from(ScenarioError::InvalidLoaderPolicy),
            SobolError::from(SimulationError::InvalidActiveHashrate { hashrate_ehs: -1.0 }),
            SobolError::from(WireJsonError::ZeroMaxDepth),
        ];
        for err in &with_source {
            assert!(!err.to_string().is_empty());
            assert!(err.source().is_some());
        }
    }

    #[test]
    fn owen_scrambler_lentz_helpers_and_closed_form_aggregation_match_reference_oracles() {
        let seed = [0x42_u8; 32];

        // 1. Direct reference-oracle verification of stateless ChaCha20 binary-tree Owen scrambling
        // across all 32 dyadic depths (0..=8 cached top tree and 9..32 deep streams).
        let reference_scramble = |v: u32, rep: u32, col: u32| -> u32 {
            let rep_key = derive_sobol_scramble_key(&seed, rep);
            let mut pre = [0_u8; 36];
            pre[..32].copy_from_slice(&rep_key);
            pre[32..36].copy_from_slice(&col.to_le_bytes());
            let col_key = sha256_bytes(&pre);

            let mut rng_top = ChaCha20Rng::from_seed(col_key);
            rng_top.set_stream(0);
            rng_top.set_word_pos(0);
            let mut top_words = [0_u32; 16];
            for w in &mut top_words {
                *w = rng_top.next_u32();
            }

            let mut mask = 0_u32;
            for depth in 0..=8_u32 {
                let prefix = if depth == 0 { 0 } else { v >> (32 - depth) };
                let node = ((1_usize << depth) - 1) + (prefix as usize);
                let bit = (top_words[node >> 5] >> (node & 31)) & 1;
                mask |= bit << (31 - depth);
            }
            for depth in 9..32_u32 {
                let prefix = v >> (32 - depth);
                let mut rng_d = ChaCha20Rng::from_seed(col_key);
                rng_d.set_stream(u64::from(depth));
                rng_d.set_word_pos(u128::from(prefix >> 5));
                let word = rng_d.next_u32();
                let bit = (word >> (prefix & 31)) & 1;
                mask |= bit << (31 - depth);
            }
            v ^ mask
        };

        let probe_words = [
            0x0000_0000_u32,
            0xFFFF_FFFF,
            0x8000_0001,
            0x7FFF_FFFE,
            0xA5A5_5A5A,
            0x5A5A_A5A5,
            0x1234_5678,
            0xFEDC_BA98,
        ];
        for rep in [1_u32, 2] {
            for col in [0_u32, 1, 7, 63] {
                for &v in &probe_words {
                    assert_eq!(
                        owen_scramble_u32(v, &seed, rep, col),
                        reference_scramble(v, rep, col),
                        "rep={rep} col={col} v={v:#010x}"
                    );
                }
            }
        }

        // Verify exact bit-level dyadic midpoint projection in generate_scrambled_sobol_ab_matrices
        // and maximum 32-dimension acceptance (`2d = 64` Joe-Kuo columns).
        let (mat_a, mat_b) =
            generate_scrambled_sobol_ab_matrices(&seed, 1, 32, 16).expect("32 dimensions");
        assert_eq!(mat_a.len(), 16);
        assert_eq!(mat_a[0].len(), 32);
        for n in 0..16_u32 {
            for j in 0..32_usize {
                let expected_a = (f64::from(owen_scramble_u32(
                    unscrambled_sobol_u32(n, j).expect("raw a"),
                    &seed,
                    1,
                    j as u32,
                )) + 0.5)
                    * EXP2_NEG_32;
                let expected_b = (f64::from(owen_scramble_u32(
                    unscrambled_sobol_u32(n, 32 + j).expect("raw b"),
                    &seed,
                    1,
                    (32 + j) as u32,
                )) + 0.5)
                    * EXP2_NEG_32;
                assert_eq!(mat_a[n as usize][j].to_bits(), expected_a.to_bits());
                assert_eq!(mat_b[n as usize][j].to_bits(), expected_b.to_bits());
            }
        }
        for bad_samples in [8_u32, 24_u32, 2_097_152_u32] {
            assert_eq!(
                generate_scrambled_sobol_ab_matrices(&seed, 1, 2, bad_samples),
                Err(SobolError::NonPowerOfTwoSamples {
                    samples: bad_samples
                })
            );
        }

        // 2. SobolExecutionPolicy::validate single-condition rejections.
        let base_pol = SobolExecutionPolicy {
            rayon_threads: 1,
            confidence_level: 0.95,
            override_replicates: None,
            override_samples: None,
            override_inner_paths: None,
            override_max_steps: None,
            conservation_policy: default_tol(),
        };
        assert_eq!(base_pol.validate(), Ok(()));
        for bad_c in [f64::NAN, f64::INFINITY, 0.5, 1.0] {
            assert!(
                SobolExecutionPolicy {
                    confidence_level: bad_c,
                    ..base_pol
                }
                .validate()
                .is_err(),
                "expected bad confidence {bad_c} to fail"
            );
        }
        let mut bad_tol = default_tol();
        bad_tol.btc_abs_tol = -1.0;
        assert!(
            SobolExecutionPolicy {
                conservation_policy: bad_tol,
                ..base_pol
            }
            .validate()
            .is_err()
        );

        // 3. DLMF 8.17.22 crossover, Lentz FPMIN guard, early Lentz convergence, and extreme mpmath quantiles.
        assert_eq!(beta_cf_crossover(1.5, 0.5), 0.625);
        assert_eq!(beta_cf_crossover(5.0, 0.5), 6.0 / 7.5);
        assert_eq!(guard_lentz_fpmin(0.0), LENTZ_FPMIN);
        assert_eq!(guard_lentz_fpmin(0.5 * LENTZ_FPMIN), LENTZ_FPMIN);
        assert_eq!(guard_lentz_fpmin(-0.5 * LENTZ_FPMIN), LENTZ_FPMIN);
        assert_eq!(guard_lentz_fpmin(LENTZ_FPMIN), LENTZ_FPMIN);
        assert_eq!(guard_lentz_fpmin(-LENTZ_FPMIN), -LENTZ_FPMIN);
        assert_eq!(guard_lentz_fpmin(1.0), 1.0);
        let (_cf_val, iters_used) = betacf_lentz_with_iters(1.5, 0.5, 0.25);
        assert!(
            iters_used < 20,
            "expected early Lentz convergence, got {iters_used}"
        );

        let c_dyadic = 1.0 - 2.0_f64.powi(-20);
        let t_extreme_tail = student_t_upper_quantile(c_dyadic, 3).expect("extreme tail df=3");
        assert!(
            ((t_extreme_tail - 132.229_112_278_974_67) / 132.229_112_278_974_67).abs() < 1.0e-13,
            "t_extreme_tail={t_extreme_tail}"
        );
        let c_near_half = 0.5 + 2.0_f64.powi(-13);
        let t_large_df = student_t_upper_quantile(c_near_half, 10_000).expect("near-0.5 df=10000");
        assert!(
            ((t_large_df - 0.674_706_377_687_312_8) / 0.674_706_377_687_312_8).abs() < 1.0e-13,
            "t_large_df={t_large_df}"
        );

        // 4. Pool selector, evaluate_sobol_with_oracle boundary checks, exact zero-variance boundary,
        // and exact closed-form sample_std_dev + ci_half_width arithmetic across R_valid = 3.
        let outer_pool = rayon::ThreadPoolBuilder::new()
            .num_threads(5)
            .build()
            .expect("outer pool");
        let (ambient_count, dedicated_count) = outer_pool
            .install(|| -> Result<_, SobolError> {
                Ok((
                    run_in_sobol_pool(0, rayon::current_num_threads)?,
                    run_in_sobol_pool(2, rayon::current_num_threads)?,
                ))
            })
            .expect("pool counts");
        assert_eq!(ambient_count, 5);
        assert_eq!(dedicated_count, 2);

        let meta_32: Vec<(String, String)> = (0..32)
            .map(|i| (format!("d{i}"), format!("/d{i}")))
            .collect();
        assert!(
            evaluate_sobol_with_oracle(
                &seed,
                &meta_32,
                2,
                16,
                1,
                1,
                1_088,
                SobolEstimand::PeakEpochDurationSeconds,
                1.0e-12,
                0.95,
                1,
                |_r, u| Ok(u[0]),
            )
            .is_ok()
        );
        let mut meta_33 = meta_32;
        meta_33.push((String::from("d32"), String::from("/d32")));
        assert_eq!(
            evaluate_sobol_with_oracle(
                &seed,
                &meta_33,
                2,
                16,
                1,
                1,
                1_120,
                SobolEstimand::PeakEpochDurationSeconds,
                1.0e-12,
                0.95,
                1,
                |_r, u| Ok(u[0]),
            ),
            Err(SobolError::InvalidDimensionCount { dimensions: 33 })
        );
        let meta_1 = vec![(String::from("x"), String::from("/x"))];
        for bad_samples in [8_u32, 24_u32, 2_097_152_u32] {
            assert_eq!(
                evaluate_sobol_with_oracle(
                    &seed,
                    &meta_1,
                    2,
                    bad_samples,
                    1,
                    1,
                    64,
                    SobolEstimand::PeakEpochDurationSeconds,
                    1.0e-12,
                    0.95,
                    1,
                    |_r, _u| Ok(1.0),
                ),
                Err(SobolError::NonPowerOfTwoSamples {
                    samples: bad_samples
                })
            );
        }
        for bad_c in [f64::NAN, 0.5, 1.0] {
            assert!(
                evaluate_sobol_with_oracle(
                    &seed,
                    &meta_1,
                    2,
                    16,
                    1,
                    1,
                    64,
                    SobolEstimand::PeakEpochDurationSeconds,
                    1.0e-12,
                    bad_c,
                    1,
                    |_r, _u| Ok(1.0),
                )
                .is_err()
            );
        }

        // Exact pooled_variance == zero_variance_tol boundary: u[0] in (0, 1) with two values +-1.0
        // split by u[0] < 0.5 gives exact 50/50 stratification (`8` +1 and `8` -1 in both A and B),
        // so pooled_mean = 0.0 and pooled_variance = 1.0 exactly!
        let boundary_rep = evaluate_sobol_with_oracle(
            &seed,
            &meta_1,
            2,
            16,
            1,
            1,
            96,
            SobolEstimand::PeakEpochDurationSeconds,
            1.0,
            0.95,
            1,
            |_r, u| Ok(if u[0] < 0.5 { -1.0 } else { 1.0 }),
        )
        .expect("exact zero-variance tolerance boundary");
        assert_eq!(boundary_rep.valid_replicates, 0);
        assert!(boundary_rep.constant_estimand);
        assert_eq!(boundary_rep.replicates[0].pooled_variance, 1.0);
        assert!(!boundary_rep.replicates[0].valid);

        // Closed-form verification of aggregate_mixed_null_replicates and t_{R_valid - 1} for R_valid = 3.
        let t_df2 = student_t_upper_quantile(0.95, 2).expect("t df=2");
        let per_rep = [Some(0.20), None, Some(0.50), Some(0.80)];
        let valid_idx = [0_usize, 2, 3];
        let agg = aggregate_mixed_null_replicates(&per_rep, &valid_idx, Some(t_df2));
        assert_eq!(agg.valid_replicates, 3);
        assert!(!agg.constant_estimand);
        assert!((agg.point.expect("mean") - 0.50).abs() < 1.0e-15);
        // Sample variance = ((0.2 - 0.5)^2 + 0 + (0.8 - 0.5)^2) / (3 - 1) = 0.18 / 2 = 0.09 => s = 0.30.
        assert!((agg.sample_std_dev.expect("sd") - 0.30).abs() < 1.0e-15);
        let expected_hw = t_df2 * 0.30 / libm::sqrt(3.0);
        assert!((agg.ci_half_width.expect("hw") - expected_hw).abs() < 1.0e-15);

        // Also verify end-to-end t_{R_valid - 1} propagation through evaluate_sobol_with_oracle across 3 valid replicates.
        let meta_2 = vec![
            (String::from("x1"), String::from("/x1")),
            (String::from("x2"), String::from("/x2")),
        ];
        let r3_exact = evaluate_sobol_with_oracle(
            &seed,
            &meta_2,
            3,
            16,
            1,
            1,
            192,
            SobolEstimand::PeakEpochDurationSeconds,
            1.0e-12,
            0.95,
            1,
            |rep, u| {
                let w = f64::from(rep);
                Ok(w * u[0] + (4.0 - w) * u[1])
            },
        )
        .expect("r3 exact");
        assert_eq!(r3_exact.valid_replicates, 3);
        let d0 = &r3_exact.dimensions[0];
        let s_vals: Vec<f64> = d0
            .per_replicate_first_order
            .iter()
            .map(|v| v.expect("valid rep"))
            .collect();
        let mean_s = (s_vals[0] + s_vals[1] + s_vals[2]) / 3.0;
        let var_s = ((s_vals[0] - mean_s).powi(2)
            + (s_vals[1] - mean_s).powi(2)
            + (s_vals[2] - mean_s).powi(2))
            / 2.0;
        let sd_s = libm::sqrt(var_s);
        let hw_s = t_df2 * sd_s / libm::sqrt(3.0);
        assert!((d0.first_order.point.expect("pt") - mean_s).abs() < 1.0e-15);
        assert!((d0.first_order.sample_std_dev.expect("sd") - sd_s).abs() < 1.0e-15);
        assert!((d0.first_order.ci_half_width.expect("hw") - hw_s).abs() < 1.0e-15);
    }

    #[test]
    fn centered_first_order_and_total_indices_are_translation_invariant_across_large_offsets() {
        let seed = [0x42_u8; 32];
        let meta = vec![
            (String::from("u0"), String::from("/u0")),
            (String::from("u1"), String::from("/u1")),
        ];
        let eval_at_offset = |offset: f64| {
            evaluate_sobol_with_oracle(
                &seed,
                &meta,
                8,
                32,
                1,
                1,
                8 * 32 * 4,
                SobolEstimand::PeakEpochDurationSeconds,
                1.0e-12,
                0.95,
                1,
                |_r, u| Ok(offset + u[0] + 2.0 * u[1]),
            )
            .expect("linear oracle")
        };

        let r0 = eval_at_offset(0.0);
        let r100 = eval_at_offset(100.0);
        let r60k = eval_at_offset(60_000.0);

        // Exact variance decomposition of u0 + 2*u1 on [0, 1]^2 has S_0 = 1/5 = 0.2, S_1 = 4/5 = 0.8.
        let s0_base = r0.dimensions[0].first_order.point.expect("s0");
        let s1_base = r0.dimensions[1].first_order.point.expect("s1");
        assert!((s0_base - 0.2).abs() < 0.05, "s0_base={s0_base}");
        assert!((s1_base - 0.8).abs() < 0.05, "s1_base={s1_base}");

        for other in [&r100, &r60k] {
            for dim_idx in 0..2 {
                let f_base = r0.dimensions[dim_idx].first_order.point.expect("f_base");
                let f_other = other.dimensions[dim_idx]
                    .first_order
                    .point
                    .expect("f_other");
                let t_base = r0.dimensions[dim_idx].total_effect.point.expect("t_base");
                let t_other = other.dimensions[dim_idx]
                    .total_effect
                    .point
                    .expect("t_other");
                let hw_base = r0.dimensions[dim_idx]
                    .first_order
                    .ci_half_width
                    .expect("hw_base");
                let hw_other = other.dimensions[dim_idx]
                    .first_order
                    .ci_half_width
                    .expect("hw_other");
                assert!(
                    (f_other - f_base).abs() <= 1.0e-6,
                    "dim {dim_idx} first-order shifted: {f_base} vs {f_other}"
                );
                assert!(
                    (t_other - t_base).abs() <= 1.0e-6,
                    "dim {dim_idx} total-effect shifted: {t_base} vs {t_other}"
                );
                assert!(
                    (hw_other - hw_base).abs() <= 1.0e-6,
                    "dim {dim_idx} ci_half_width shifted: {hw_base} vs {hw_other}"
                );
            }
        }
    }

    #[test]
    fn centered_saltelli_first_order_matches_exact_pooled_mean_on_non_additive_oracle() {
        let seed = [0x42_u8; 32];
        let meta = vec![
            (String::from("u0"), String::from("/u0")),
            (String::from("u1"), String::from("/u1")),
        ];
        let n_samples = MIN_SOBOL_SAMPLES;
        let replicates = 8_u32;
        let oracle = |u: &[f64]| {
            if u[0] > 0.5 && u[1] > 0.5 {
                10.0 * (u[0] + 0.25).powi(4) * (u[1] + 0.5).powi(4)
            } else {
                0.0
            }
        };

        let report = evaluate_sobol_with_oracle(
            &seed,
            &meta,
            replicates,
            n_samples,
            1,
            1,
            u64::from(replicates) * u64::from(n_samples) * 4,
            SobolEstimand::PeakEpochDurationSeconds,
            1.0e-12,
            0.95,
            1,
            |_r, u| Ok(oracle(u)),
        )
        .expect("multiplicative oracle");

        let n_usize = n_samples as usize;
        let mut saw_nonzero_mean_delta_interaction = false;
        for rep_one in 1..=replicates {
            let r_idx = (rep_one - 1) as usize;
            let (mat_a, mat_b) = generate_scrambled_sobol_ab_matrices(&seed, rep_one, 2, n_samples)
                .expect("sobol matrices");
            let g_a: Vec<f64> = mat_a.iter().map(|row| oracle(row)).collect();
            let g_b: Vec<f64> = mat_b.iter().map(|row| oracle(row)).collect();
            let pooled_mean =
                (g_a.iter().sum::<f64>() + g_b.iter().sum::<f64>()) / (2.0 * f64::from(n_samples));
            let pooled_var = (g_a.iter().map(|v| (v - pooled_mean).powi(2)).sum::<f64>()
                + g_b.iter().map(|v| (v - pooled_mean).powi(2)).sum::<f64>())
                / (2.0 * f64::from(n_samples));

            for j in 0..2 {
                let g_ab_j: Vec<f64> = (0..n_usize)
                    .map(|n| {
                        let mut row = mat_a[n].clone();
                        row[j] = mat_b[n][j];
                        oracle(&row)
                    })
                    .collect();
                let diff_sum: f64 = g_ab_j.iter().zip(&g_a).map(|(ab, a)| ab - a).sum();
                let mean_delta = pooled_mean - g_a[0];
                if (mean_delta * diff_sum).abs() > 1.0e-4 {
                    saw_nonzero_mean_delta_interaction = true;
                }
                let expected_first = (g_b
                    .iter()
                    .zip(g_ab_j.iter().zip(&g_a))
                    .map(|(b, (ab, a))| (b - pooled_mean) * (ab - a))
                    .sum::<f64>()
                    / f64::from(n_samples))
                    / pooled_var;
                let actual_first =
                    report.dimensions[j].per_replicate_first_order[r_idx].expect("valid replicate");
                assert!(
                    (actual_first - expected_first).abs() < 1.0e-13,
                    "rep {r_idx} dim {j}: actual={actual_first}, expected={expected_first}"
                );
            }
        }
        assert!(
            saw_nonzero_mean_delta_interaction,
            "test oracle must produce non-zero mean_delta * sum(g_ab - g_a)"
        );
    }
}
