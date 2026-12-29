//! Bitcoin compact targets, proof-of-work retargets, and height-aligned BIP-110 replay.
//!
//! This historical verifier uses integer targets, not the forward model's continuous
//! difficulty approximation. Boundary hashes are checked as supplied, not reconstructed
//! from full headers. See `concept/PRIOR-ART-EVALUATION.md` §4, guardrails 1 and 2.

use std::cmp::Ordering;
use std::collections::BTreeMap;
use std::fmt;
use std::fs;
use std::path::{Component, Path, PathBuf};

use crate::dataset::{
    DatasetError, DatasetMode, DatasetTableKind, DatasetVerificationPolicy,
    VerifiedDatasetManifest, utc_unix_seconds, verify_dataset_manifest_file,
};
use crate::sha256::sha256_hex;
use crate::wire_json::{WireJsonError, WireJsonValue, parse_wire_json_bytes};

/// Consensus input, arithmetic, or replay verification failure.
#[derive(Debug)]
#[non_exhaustive]
pub enum ConsensusError {
    /// A caller-supplied policy violates the named constraint.
    InvalidPolicy(&'static str),
    /// A hash or compact encoding is not fixed-width lowercase hexadecimal.
    InvalidHex,
    /// Invalid or out-of-range compact target.
    InvalidTarget(u32),
    /// Scaling would overflow the fixed-width target.
    TargetArithmeticOverflow,
    /// Timestamp subtraction did not fit in signed seconds.
    TimeOverflow,
    /// Not a valid whole-second UTC timestamp.
    InvalidTimestamp,
    /// The signaling window at this starting height is malformed or out of sequence.
    InvalidWindow(u32),
    /// Replay disagrees with a snapshot at the specified height.
    Mismatch(u32, &'static str),
    /// Missing field, unrecognized field, or invalid table structure.
    InvalidTable(&'static str),
    /// An input path traversed a symlink or escaped the data directory.
    UnsafePath(PathBuf),
    /// An input changed between verification and consumption.
    PinMismatch(String),
    /// Filesystem operation failed.
    Io(std::io::Error),
    /// Dataset contract or source verification failed.
    Dataset(DatasetError),
    /// JSON decoding or field conversion failed.
    Json(WireJsonError),
}

impl fmt::Display for ConsensusError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::InvalidPolicy(s) => write!(f, "invalid consensus policy: {s}"),
            Self::InvalidHex => f.write_str("expected fixed-width lowercase hexadecimal"),
            Self::InvalidTarget(n) => write!(f, "invalid compact target {n:08x}"),
            Self::TargetArithmeticOverflow => f.write_str("256-bit target overflow"),
            Self::TimeOverflow => f.write_str("timespan overflow"),
            Self::InvalidTimestamp => f.write_str("expected YYYY-MM-DDTHH:MM:SSZ"),
            Self::InvalidWindow(h) => write!(f, "invalid signaling window at {h}"),
            Self::Mismatch(h, s) => write!(f, "consensus mismatch at height {h}: {s}"),
            Self::InvalidTable(s) => write!(f, "invalid consensus dataset: {s}"),
            Self::UnsafePath(path) => write!(f, "unsafe dataset path: {}", path.display()),
            Self::PinMismatch(path) => write!(f, "dataset pin changed: {path}"),
            Self::Io(e) => e.fmt(f),
            Self::Dataset(e) => e.fmt(f),
            Self::Json(e) => e.fmt(f),
        }
    }
}
impl std::error::Error for ConsensusError {}
impl From<DatasetError> for ConsensusError {
    fn from(e: DatasetError) -> Self {
        Self::Dataset(e)
    }
}
impl From<WireJsonError> for ConsensusError {
    fn from(e: WireJsonError) -> Self {
        Self::Json(e)
    }
}
impl From<std::io::Error> for ConsensusError {
    fn from(e: std::io::Error) -> Self {
        Self::Io(e)
    }
}

/// Unsigned 256-bit value stored least-significant limb first.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub struct Uint256 {
    limbs: [u64; 4],
}

impl Ord for Uint256 {
    fn cmp(&self, other: &Self) -> Ordering {
        self.limbs.iter().rev().cmp(other.limbs.iter().rev())
    }
}
impl PartialOrd for Uint256 {
    fn partial_cmp(&self, other: &Self) -> Option<Ordering> {
        Some(self.cmp(other))
    }
}

/// Bitcoin Core `SetCompact` magnitude and independent status flags.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct CompactTargetDecode {
    /// Truncated unsigned magnitude.
    pub target: Uint256,
    /// Nonzero significand with the sign bit set.
    pub is_negative: bool,
    /// Encoded magnitude exceeds 256 bits.
    pub is_overflow: bool,
}

const MANTISSA: u32 = 0x007f_ffff;
const SIGN: u32 = 0x0080_0000;

fn decode_hex<const N: usize>(s: &str) -> Result<[u8; N], ConsensusError> {
    fn digit(b: u8) -> Result<u8, ConsensusError> {
        match b {
            b'0'..=b'9' => Ok(b - b'0'),
            b'a'..=b'f' => Ok(b - b'a' + 10),
            _ => Err(ConsensusError::InvalidHex),
        }
    }
    if s.len() != N * 2 {
        return Err(ConsensusError::InvalidHex);
    }
    let mut bytes = [0; N];
    for (byte, pair) in bytes.iter_mut().zip(s.as_bytes().as_chunks::<2>().0) {
        *byte = digit(pair[0])? * 16 + digit(pair[1])?;
    }
    Ok(bytes)
}

impl Uint256 {
    /// Additive identity.
    pub const ZERO: Self = Self::from_u64(0);
    /// Largest representable unsigned magnitude.
    pub const MAX: Self = Self {
        limbs: [u64::MAX; 4],
    };
    /// Zero-extends a single limb.
    #[must_use]
    pub const fn from_u64(v: u64) -> Self {
        Self {
            limbs: [v, 0, 0, 0],
        }
    }
    /// Reads a big-endian byte array.
    #[must_use]
    pub fn from_be_bytes(bytes: [u8; 32]) -> Self {
        let mut out = Self::ZERO;
        for (limb, chunk) in out.limbs.iter_mut().zip(bytes.rchunks_exact(8)) {
            let mut word = [0; 8];
            word.copy_from_slice(chunk);
            *limb = u64::from_be_bytes(word);
        }
        out
    }
    /// Writes a big-endian byte array.
    #[must_use]
    pub fn to_be_bytes(&self) -> [u8; 32] {
        let mut out = [0; 32];
        for (chunk, limb) in out.rchunks_exact_mut(8).zip(self.limbs) {
            chunk.copy_from_slice(&limb.to_be_bytes());
        }
        out
    }
    /// Parses a hash in displayed (most significant digit first) order.
    /// # Errors
    /// Rejects anything other than 64 lowercase hexadecimal digits.
    pub fn from_lower_hex64(s: &str) -> Result<Self, ConsensusError> {
        Ok(Self::from_be_bytes(decode_hex(s)?))
    }
    /// Renders exactly 64 lowercase hexadecimal digits.
    #[must_use]
    pub fn to_lower_hex64(&self) -> String {
        let [a, b, c, d] = self.limbs;
        format!("{d:016x}{c:016x}{b:016x}{a:016x}")
    }
    /// Whether all four limbs are zero.
    #[must_use]
    pub fn is_zero(&self) -> bool {
        *self == Self::ZERO
    }
    /// Number of significant bits, or zero for zero.
    #[must_use]
    pub fn bit_len(&self) -> u32 {
        for (i, word) in self.limbs.iter().enumerate().rev() {
            if *word != 0 {
                return (i as u32 + 1) * 64 - word.leading_zeros();
            }
        }
        0
    }
    /// Left shift modulo 2^256, discarding high bits.
    #[must_use]
    pub fn shl_bits_truncating(&self, shift: usize) -> Self {
        let (words, bits) = (shift / 64, shift % 64);
        let mut result = Self::ZERO;
        for i in words..4 {
            result.limbs[i] = self.limbs[i - words] << bits;
            if bits != 0 && i > words {
                result.limbs[i] |= self.limbs[i - words - 1] >> (64 - bits);
            }
        }
        result
    }
    /// Logical right shift, returning zero for shifts of at least 256 bits.
    #[must_use]
    pub fn shr_bits(&self, shift: usize) -> Self {
        let (words, bits) = (shift / 64, shift % 64);
        let mut result = Self::ZERO;
        for i in words..4 {
            result.limbs[i - words] = self.limbs[i] >> bits;
            if bits != 0 && i + 1 < 4 {
                result.limbs[i - words] |= self.limbs[i + 1] << (64 - bits);
            }
        }
        result
    }
    /// Multiplies by a limb, returning `None` on carry beyond the high limb.
    #[must_use]
    pub fn checked_mul_u64(&self, rhs: u64) -> Option<Self> {
        let mut out = Self::ZERO;
        let mut carry = 0_u128;
        for (dst, src) in out.limbs.iter_mut().zip(self.limbs) {
            let product = u128::from(src) * u128::from(rhs) + carry;
            *dst = product as u64;
            carry = product >> 64;
        }
        (carry == 0).then_some(out)
    }
    /// Computes the integer quotient, returning `None` for zero divisor.
    #[must_use]
    pub fn checked_div_u64(&self, rhs: u64) -> Option<Self> {
        if rhs == 0 {
            return None;
        }
        let mut out = Self::ZERO;
        let mut remainder = 0_u128;
        let divisor = u128::from(rhs);
        for (dst, src) in out.limbs.iter_mut().zip(self.limbs).rev() {
            let numerator = (remainder << 64) + u128::from(src);
            *dst = (numerator / divisor) as u64;
            remainder = numerator % divisor;
        }
        Some(out)
    }
    /// Decodes `nBits`, checking sign after discarding sub-unit bits as in `SetCompact`.
    #[must_use]
    pub fn from_compact(nbits: u32) -> CompactTargetDecode {
        let size = (nbits >> 24) as usize;
        let mut word = nbits & MANTISSA;
        let target = if size <= 3 {
            word >>= 8 * (3 - size);
            Self::from_u64(u64::from(word))
        } else {
            Self::from_u64(u64::from(word)).shl_bits_truncating(8 * (size - 3))
        };
        CompactTargetDecode {
            target,
            is_negative: word != 0 && nbits & SIGN != 0,
            is_overflow: word != 0
                && (size > 34 || (word > 0xff && size > 33) || (word > 0xffff && size > 32)),
        }
    }
    /// Encodes the magnitude using Bitcoin Core `GetCompact` truncation and sign normalization.
    #[must_use]
    pub fn to_compact(&self, is_negative: bool) -> u32 {
        let mut size = self.bit_len().div_ceil(8) as usize;
        let mut compact = if size <= 3 {
            (self.limbs[0] as u32) << (8 * (3 - size))
        } else {
            self.shr_bits(8 * (size - 3)).limbs[0] as u32
        };
        if compact & SIGN != 0 {
            compact >>= 8;
            size += 1;
        }
        compact |= (size as u32) << 24;
        if is_negative && compact & MANTISSA != 0 {
            compact |= SIGN;
        }
        compact
    }
}

/// Parses the displayed compact target.
/// # Errors
/// Rejects anything other than eight lowercase hexadecimal digits.
pub fn parse_nbits_lower_hex8(s: &str) -> Result<u32, ConsensusError> {
    Ok(u32::from_be_bytes(decode_hex(s)?))
}
/// Formats a compact target with leading zeroes.
#[must_use]
pub fn format_nbits_lower_hex8(nbits: u32) -> String {
    format!("{nbits:08x}")
}

/// BIP-54 period-start and optional period-end constraints.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Bip54TimewarpPolicy {
    /// Maximum backward step from the previous period's last header.
    pub max_period_start_backwarp_seconds: i64,
    /// Require the last timestamp not to precede the first.
    pub enforce_period_end_monotonicity: bool,
}
impl Bip54TimewarpPolicy {
    /// Checks the period-start allowance.
    /// # Errors
    /// Rejects negative allowances.
    pub fn validate(&self) -> Result<(), ConsensusError> {
        if self.max_period_start_backwarp_seconds < 0 {
            return Err(ConsensusError::InvalidPolicy("BIP-54 backwarp"));
        }
        Ok(())
    }
}

/// Explicit network retarget and optional timestamp policies.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct PowConsensusParams {
    /// Easiest allowed compact target and difficulty reference.
    pub pow_limit_nbits: u32,
    /// Nominal duration of a retarget period in seconds.
    pub target_timespan_seconds: i64,
    /// Number of blocks per retarget period.
    pub retarget_interval_blocks: u32,
    /// Divisor defining the lower timespan clamp.
    pub min_timespan_divisor: i64,
    /// Multiplier defining the upper timespan clamp.
    pub max_timespan_multiplier: i64,
    /// Keep the previous compact target even at period boundaries.
    pub no_retargeting: bool,
    /// Independent BIP-54 diagnostics, or disabled.
    pub bip54_timewarp: Option<Bip54TimewarpPolicy>,
    /// Independent BIP-94 boundary grace, without Testnet4 difficulty rules.
    pub bip94_boundary_grace_seconds: Option<i64>,
}

fn positive_target(nbits: u32) -> Result<Uint256, ConsensusError> {
    let decoded = Uint256::from_compact(nbits);
    if decoded.is_negative || decoded.is_overflow || decoded.target.is_zero() {
        return Err(ConsensusError::InvalidTarget(nbits));
    }
    Ok(decoded.target)
}
fn bounded_target(nbits: u32, limit: Uint256) -> Result<Uint256, ConsensusError> {
    let target = positive_target(nbits)?;
    if target > limit {
        return Err(ConsensusError::InvalidTarget(nbits));
    }
    Ok(target)
}

impl PowConsensusParams {
    /// Checks the reference target, retarget interval, clamp arithmetic and timewarp policies.
    /// # Errors
    /// Rejects invalid targets, empty or overflowing timespan bounds and negative allowances.
    pub fn validate(&self) -> Result<(), ConsensusError> {
        self.validated_limit().map(|_| ())
    }

    fn validated_limit(&self) -> Result<Uint256, ConsensusError> {
        let limit = positive_target(self.pow_limit_nbits)?;
        if self.retarget_interval_blocks < 2 {
            return Err(ConsensusError::InvalidPolicy(
                "retarget_interval_blocks must be at least 2",
            ));
        }
        if self.target_timespan_seconds < 1
            || self.min_timespan_divisor < 1
            || self.target_timespan_seconds / self.min_timespan_divisor < 1
            || self.max_timespan_multiplier < 1
            || self
                .target_timespan_seconds
                .checked_mul(self.max_timespan_multiplier)
                .is_none()
        {
            return Err(ConsensusError::InvalidPolicy("retarget timespan bounds"));
        }
        if let Some(policy) = self.bip54_timewarp {
            policy.validate()?;
        }
        if self.bip94_boundary_grace_seconds.is_some_and(|s| s < 0) {
            return Err(ConsensusError::InvalidPolicy("BIP-94 grace"));
        }
        Ok(limit)
    }
    // Only called after validation establishes positive, representable bounds.
    fn bounds(&self) -> (i64, i64) {
        (
            self.target_timespan_seconds / self.min_timespan_divisor,
            self.target_timespan_seconds * self.max_timespan_multiplier,
        )
    }
    fn scale(&self, old: Uint256, span: i64, limit: Uint256) -> Result<Uint256, ConsensusError> {
        old.checked_mul_u64(span as u64)
            .and_then(|v| v.checked_div_u64(self.target_timespan_seconds as u64))
            .map(|v| v.min(limit))
            .ok_or(ConsensusError::TargetArithmeticOverflow)
    }
}

/// Computes the next compact target from first and last header times in the same period.
/// # Errors
/// Rejects invalid parameters, invalid old targets and overflowing time or target arithmetic.
pub fn calculate_next_work_required(
    period_end_nbits: u32,
    first_block_time_s: i64,
    last_block_time_s: i64,
    params: &PowConsensusParams,
) -> Result<u32, ConsensusError> {
    let limit = params.validated_limit()?;
    let old = bounded_target(period_end_nbits, limit)?;
    if params.no_retargeting {
        return Ok(period_end_nbits);
    }
    let span = last_block_time_s
        .checked_sub(first_block_time_s)
        .ok_or(ConsensusError::TimeOverflow)?;
    let (min, max) = params.bounds();
    Ok(params
        .scale(old, span.clamp(min, max), limit)?
        .to_compact(false))
}

/// Checks transition bounds after compact rounding. Invalid candidate targets return `false`.
/// # Errors
/// Rejects invalid parameters, invalid old targets and overflowing target arithmetic.
pub fn permitted_difficulty_transition(
    height: u32,
    old_nbits: u32,
    new_nbits: u32,
    params: &PowConsensusParams,
) -> Result<bool, ConsensusError> {
    let limit = params.validated_limit()?;
    let old = bounded_target(old_nbits, limit)?;
    let Ok(new) = bounded_target(new_nbits, limit) else {
        return Ok(false);
    };
    if params.no_retargeting || !height.is_multiple_of(params.retarget_interval_blocks) {
        return Ok(old_nbits == new_nbits);
    }
    let rounded = |span| -> Result<Uint256, ConsensusError> {
        let compact = params.scale(old, span, limit)?.to_compact(false);
        Ok(Uint256::from_compact(compact).target)
    };
    let (min, max) = params.bounds();
    let largest = rounded(max)?;
    let smallest = rounded(min)?;
    Ok((smallest..=largest).contains(&new))
}

/// Checks a displayed header hash against a valid bounded target, accepting equality.
/// # Errors
/// Rejects invalid parameters. An invalid header target instead returns `false`.
pub fn check_proof_of_work(
    block_hash: &Uint256,
    nbits: u32,
    params: &PowConsensusParams,
) -> Result<bool, ConsensusError> {
    let limit = params.validated_limit()?;
    Ok(bounded_target(nbits, limit).is_ok_and(|target| *block_hash <= target))
}

/// Computes Bitcoin Core's binary64 `GetDifficulty` relative to the given compact reference.
/// # Errors
/// Rejects nonpositive or overflowing compact target encodings.
pub fn difficulty_from_nbits(nbits: u32, pow_limit_nbits: u32) -> Result<f64, ConsensusError> {
    positive_target(pow_limit_nbits)?;
    positive_target(nbits)?;
    let shift = nbits >> 24;
    let reference = pow_limit_nbits >> 24;
    let mut difficulty = f64::from(pow_limit_nbits & MANTISSA) / f64::from(nbits & MANTISSA);
    for _ in shift..reference {
        difficulty *= 256.0;
    }
    for _ in reference..shift {
        difficulty /= 256.0;
    }
    Ok(difficulty)
}

/// Independent timewarp checks. `None` means disabled or not yet observable.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct TimewarpGuardEvaluation {
    /// Whether the period start respects the BIP-54 backwarp bound.
    pub bip54_period_start_ok: Option<bool>,
    /// Whether the completed period ends at or after its first header.
    pub bip54_period_end_ok: Option<bool>,
    /// Whether the period start respects the BIP-94 grace.
    pub bip94_boundary_grace_ok: Option<bool>,
}

/// Evaluates BIP-54 and the BIP-94 boundary rule without changing the retarget algorithm.
/// # Errors
/// Rejects invalid consensus parameters.
pub fn evaluate_epoch_timewarp_guards(
    prev_epoch_end_time_s: i64,
    start_block_time_s: i64,
    end_block_time_s: Option<i64>,
    params: &PowConsensusParams,
) -> Result<TimewarpGuardEvaluation, ConsensusError> {
    params.validate()?;
    let within = |grace| start_block_time_s >= prev_epoch_end_time_s.saturating_sub(grace);
    Ok(TimewarpGuardEvaluation {
        bip54_period_start_ok: params
            .bip54_timewarp
            .map(|p| within(p.max_period_start_backwarp_seconds)),
        bip54_period_end_ok: params
            .bip54_timewarp
            .filter(|p| p.enforce_period_end_monotonicity)
            .and(end_block_time_s)
            .map(|t| t >= start_block_time_s),
        bip94_boundary_grace_ok: params.bip94_boundary_grace_seconds.map(within),
    })
}

/// BIP-110 lifecycle with `NO_TIMEOUT` (no `FAILED` state).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Bip110DeploymentState {
    /// Before signaling begins.
    Defined,
    /// Optional threshold signaling.
    Started,
    /// Every block must signal.
    MustSignal,
    /// One final period before activation.
    LockedIn,
    /// Temporary rules in force.
    Active,
    /// Temporary rules expired permanently.
    Expired,
}
impl Bip110DeploymentState {
    /// Canonical Table 4 spelling.
    #[must_use]
    pub const fn as_dataset_str(self) -> &'static str {
        match self {
            Self::Defined => "DEFINED",
            Self::Started => "STARTED",
            Self::MustSignal => "MUST_SIGNAL",
            Self::LockedIn => "LOCKED_IN",
            Self::Active => "ACTIVE",
            Self::Expired => "EXPIRED",
        }
    }
}

/// Maximum permitted signaling window or deployment period length in blocks (`365 * 144 = 52,560`,
/// approximately one nominal year of 10-minute blocks).
pub const MAX_SIGNALING_WINDOW_BLOCKS: u32 = 52_560;

/// Height-aligned deployment parameters for replay after the start-time boundary is known.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Bip110DeploymentParams {
    /// Blocks per deployment period.
    pub period_blocks: u32,
    /// First height eligible for signaling.
    pub started_start_height: u32,
    /// Minimum signaling count for optional lock-in.
    pub lock_in_threshold_blocks: u32,
    /// Latest permitted first active height.
    pub max_activation_height: u32,
    /// Duration of the active rules from actual activation.
    pub active_duration_blocks: u32,
    /// Mask selecting the required version prefix.
    pub version_top_bits_mask: u32,
    /// Expected masked version prefix.
    pub version_top_bits_expected: u32,
    /// Zero-based deployment bit outside the prefix.
    pub signal_bit: u8,
}
impl Bip110DeploymentParams {
    /// Checks all period boundaries, counts and version masks before replay.
    /// # Errors
    /// Rejects misalignment, unreachable heights, overflow and conflicting bits.
    pub fn validate(&self) -> Result<(), ConsensusError> {
        let period = self.period_blocks;
        if !(1..=MAX_SIGNALING_WINDOW_BLOCKS).contains(&period) {
            return Err(ConsensusError::InvalidPolicy(
                "BIP-110 signaling period (bip110_period_blocks) must be 1 to 52,560 blocks",
            ));
        }
        if !(1..=period).contains(&self.lock_in_threshold_blocks) {
            return Err(ConsensusError::InvalidPolicy(
                "bip110_lock_in_threshold_blocks must be in 1..=bip110_period_blocks (at most 52,560 blocks)",
            ));
        }
        if !self.started_start_height.is_multiple_of(period)
            || !self.max_activation_height.is_multiple_of(period)
            || period
                .checked_mul(2)
                .and_then(|n| self.started_start_height.checked_add(n))
                .is_none_or(|h| h > self.max_activation_height)
            || self.active_duration_blocks < period
            || !self.active_duration_blocks.is_multiple_of(period)
            || self
                .max_activation_height
                .checked_add(self.active_duration_blocks)
                .is_none()
        {
            return Err(ConsensusError::InvalidPolicy("BIP-110 period or height"));
        }
        if self.version_top_bits_mask == 0
            || self.version_top_bits_expected & !self.version_top_bits_mask != 0
            || self.signal_bit >= 32
            || (1_u32 << self.signal_bit) & self.version_top_bits_mask != 0
        {
            return Err(ConsensusError::InvalidPolicy("BIP-110 version bits"));
        }
        Ok(())
    }
}

/// Tests both the version prefix and deployment bit, independently of ASICBoost rolling bits.
/// # Errors
/// Rejects invalid deployment parameters.
pub fn block_version_signals_bip110(
    n_version: i32,
    params: &Bip110DeploymentParams,
) -> Result<bool, ConsensusError> {
    params.validate()?;
    let v = n_version as u32;
    Ok(
        v & params.version_top_bits_mask == params.version_top_bits_expected
            && v & (1_u32 << params.signal_bit) != 0,
    )
}

/// Count observed across one complete signaling period.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Bip110WindowObservation {
    /// Inclusive first block height.
    pub start_height: u32,
    /// Inclusive last block height.
    pub end_height: u32,
    /// Number of blocks signaling the deployment.
    pub signaling_blocks: u32,
}
/// Deployment state during a completed period and chain validity through its end.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Bip110EvaluatedWindow {
    /// Inclusive first block height.
    pub start_height: u32,
    /// Inclusive last block height.
    pub end_height: u32,
    /// State governing this period, before its count affects the next period.
    pub deployment_state: Bip110DeploymentState,
    /// Observed signaling count.
    pub signaling_blocks: u32,
    /// Signaling count divided by period length.
    pub signaling_share: f64,
    /// Optional threshold, present only in `STARTED`.
    pub activation_threshold_share: Option<f64>,
    /// False from the first failed mandatory period onward.
    pub chain_valid_under_bip110: bool,
}

/// Replays contiguous complete periods, retaining invalidity even as deployment states advance.
/// # Errors
/// Rejects invalid parameters, missing initial history, gaps, partial windows and impossible counts.
pub fn evaluate_bip110_windows(
    windows: &[Bip110WindowObservation],
    params: &Bip110DeploymentParams,
) -> Result<Vec<Bip110EvaluatedWindow>, ConsensusError> {
    use Bip110DeploymentState::*;
    params.validate()?;
    let Some(first) = windows.first() else {
        return Ok(Vec::new());
    };
    let period = params.period_blocks;
    if !first.start_height.is_multiple_of(period)
        || first.start_height > params.started_start_height
    {
        return Err(ConsensusError::InvalidWindow(first.start_height));
    }
    let mandatory = params.max_activation_height - 2 * period;
    let initial = |height| {
        if height < params.started_start_height {
            Defined
        } else if height == mandatory {
            MustSignal
        } else {
            Started
        }
    };
    let mut state = initial(first.start_height);
    let mut expected = Some(first.start_height);
    let mut valid = true;
    let mut result = Vec::with_capacity(windows.len());
    let threshold = f64::from(params.lock_in_threshold_blocks) / f64::from(period);
    let mut expiry = None;
    for w in windows {
        if Some(w.start_height) != expected
            || w.start_height.checked_add(period - 1) != Some(w.end_height)
            || w.signaling_blocks > period
        {
            return Err(ConsensusError::InvalidWindow(w.start_height));
        }
        if state == MustSignal && w.signaling_blocks < period {
            valid = false;
        }
        result.push(Bip110EvaluatedWindow {
            start_height: w.start_height,
            end_height: w.end_height,
            deployment_state: state,
            signaling_blocks: w.signaling_blocks,
            signaling_share: f64::from(w.signaling_blocks) / f64::from(period),
            activation_threshold_share: (state == Started).then_some(threshold),
            chain_valid_under_bip110: valid,
        });
        expected = w.end_height.checked_add(1);
        // A final window ending at u32::MAX is valid but cannot have a successor.
        let Some(next) = expected else {
            continue;
        };
        state = match state {
            Defined => initial(next),
            Started if w.signaling_blocks < params.lock_in_threshold_blocks => initial(next),
            Started | MustSignal => LockedIn,
            LockedIn => {
                // `next` is the actual activation height, bounded by max_activation_height.
                expiry = Some(next + params.active_duration_blocks);
                Active
            }
            Active if expiry.is_some_and(|h| next >= h) => Expired,
            Active => Active,
            Expired => Expired,
        };
    }
    Ok(result)
}

/// Converts `YYYY-MM-DDTHH:MM:SSZ` to Unix seconds using the proleptic Gregorian calendar.
/// # Errors
/// Rejects invalid calendar dates, leap seconds, fractional seconds and non-UTC forms.
pub fn parse_rfc3339_utc_seconds(ts: &str) -> Result<i64, ConsensusError> {
    utc_unix_seconds(ts).ok_or(ConsensusError::InvalidTimestamp)
}

/// One frozen Table 1 epoch with the original and parsed compact encoding.
#[derive(Debug, Clone, PartialEq)]
pub struct ConsensusEpochRecord {
    /// Zero-based retarget interval number.
    pub epoch_index: u32,
    /// First observed height.
    pub start_height: u32,
    /// Last observed height (possibly cutoff-truncated).
    pub end_height: u32,
    /// Whether this period includes its final block.
    pub is_complete_epoch: bool,
    /// Number of observed blocks, inclusive of both endpoints.
    pub observed_blocks: u32,
    /// Displayed hash immediately preceding this epoch.
    pub prev_epoch_end_block_hash: String,
    /// Displayed hash at the start height.
    pub start_block_hash: String,
    /// Displayed hash at the end height.
    pub end_block_hash: String,
    /// Timestamp of the preceding header.
    pub prev_epoch_end_header_utc: String,
    /// Timestamp of the first header.
    pub start_block_header_utc: String,
    /// Timestamp of the last observed header.
    pub end_block_header_utc: String,
    /// Availability timestamp for this observation.
    pub as_of_utc: String,
    /// Elapsed seconds since the previous epoch's last block.
    pub realized_duration_seconds: i64,
    /// First-to-last header span, only for completed periods.
    pub pow_cpp_timespan_seconds: Option<i64>,
    /// Snapshot's exact eight-character compact target.
    pub nbits_hex: String,
    /// Numeric compact target.
    pub nbits: u32,
    /// Snapshot difficulty relative to the reference target.
    pub difficulty: f64,
    /// Equilibrium hashrate implied by difficulty, in EH/s.
    pub implied_equilibrium_hashrate_ehs: f64,
    /// Estimated active hashrate, in EH/s.
    pub estimated_active_hashrate_ehs: f64,
    /// Subsidy per block in BTC.
    pub block_subsidy_btc: f64,
    /// Total fees in BTC.
    pub total_fee_btc: f64,
    /// Estimated inscription fees in BTC.
    pub inscription_fee_btc: f64,
    /// Inscription fee fraction, absent for zero fees.
    pub inscription_fee_share: Option<f64>,
    /// Median fee rate in satoshis per virtual byte.
    pub median_feerate_sat_per_vb: f64,
}

/// Caller-supplied snapshot verification, network and deployment contracts.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct ConsensusReplayVerificationPolicy {
    /// Structural and signaling-share checks for the pinned dataset.
    pub dataset_policy: DatasetVerificationPolicy,
    /// Retarget, proof-of-work and diagnostic settings.
    pub pow_params: PowConsensusParams,
    /// Height and version-bit contract.
    pub bip110_params: Bip110DeploymentParams,
    /// Maximum relative difficulty discrepancy in (0, 1).
    pub difficulty_rel_tol: f64,
    /// Maximum absolute threshold rounding discrepancy in [0, 1).
    pub activation_threshold_abs_tol: f64,
}
impl ConsensusReplayVerificationPolicy {
    /// Validates nested policies and numeric tolerances.
    /// # Errors
    /// Rejects any invalid nested policy or nonfinite or out-of-range tolerance.
    pub fn validate(&self) -> Result<(), ConsensusError> {
        self.dataset_policy.validate()?;
        self.pow_params.validate()?;
        self.bip110_params.validate()?;
        if !(self.difficulty_rel_tol > 0.0 && self.difficulty_rel_tol < 1.0)
            || !(0.0..1.0).contains(&self.activation_threshold_abs_tol)
        {
            return Err(ConsensusError::InvalidPolicy("replay tolerances"));
        }
        Ok(())
    }
}

/// Verified empirical snapshot and consensus diagnostics through its observation cutoff.
#[derive(Debug, Clone, PartialEq)]
pub struct ConsensusReplaySummary {
    /// Verified manifest identifier.
    pub manifest_id: String,
    /// Digest of the raw manifest bytes.
    pub manifest_sha256: String,
    /// UTC information cutoff.
    pub cutoff_utc: String,
    /// Number of observed epochs including any open period.
    pub total_epochs: usize,
    /// Number of full periods.
    pub completed_epochs: usize,
    /// Number of exact adjacent retargets verified.
    pub verified_retarget_transitions: usize,
    /// Number of target checks including repeated predecessor observations.
    pub verified_pow_hashes: usize,
    /// Observed BIP-54 start violations under the selected policy.
    pub bip54_period_start_violations: usize,
    /// Observed BIP-54 end violations in completed periods.
    pub bip54_period_end_violations: usize,
    /// Observed BIP-94 boundary violations under the selected policy.
    pub bip94_boundary_grace_violations: usize,
    /// Largest relative deviation from compact-derived difficulty.
    pub max_difficulty_rel_err: f64,
    /// Largest relative difference from unrounded retarget difficulty.
    pub max_nbits_quantization_rel_err: f64,
    /// Number of verified Table 4 periods.
    pub verified_bip110_windows: usize,
    /// State of the last observed window, absent before signaling observations begin.
    pub terminal_bip110_state: Option<Bip110DeploymentState>,
    /// Last observed validity, absent when there are no completed signaling windows.
    pub terminal_mainnet_valid_under_bip110: Option<bool>,
    /// Verified Table 1 epochs in chain order.
    pub epochs: Vec<ConsensusEpochRecord>,
    /// Recomputed Table 4 observations in chain order.
    pub evaluated_bip110_windows: Vec<Bip110EvaluatedWindow>,
}

type Object = BTreeMap<String, WireJsonValue>;
fn field<'a>(obj: &'a Object, name: &'static str) -> Result<&'a WireJsonValue, ConsensusError> {
    obj.get(name).ok_or(ConsensusError::InvalidTable(name))
}
fn optional_float(v: &WireJsonValue) -> Result<Option<f64>, ConsensusError> {
    if v.is_null() {
        Ok(None)
    } else {
        Ok(Some(v.as_f64_finite()?))
    }
}

fn reject_symlinks(path: &Path) -> Result<(), ConsensusError> {
    let mut prefix = PathBuf::new();
    for component in path.components() {
        prefix.push(component);
        if fs::symlink_metadata(&prefix)?.is_symlink() {
            return Err(ConsensusError::UnsafePath(prefix));
        }
    }
    Ok(())
}
fn checked_path(root: &Path, rel: &str) -> Result<PathBuf, ConsensusError> {
    let path = Path::new(rel);
    if !rel.starts_with("data/")
        || rel.contains(['\\', '\n', '\r'])
        || rel.split('/').any(|s| matches!(s, "" | "." | ".."))
        || !path.components().all(|c| matches!(c, Component::Normal(_)))
        || !path
            .extension()
            .is_some_and(|e| e.eq_ignore_ascii_case("json"))
    {
        return Err(ConsensusError::UnsafePath(path.to_owned()));
    }
    let full = root.join(path);
    reject_symlinks(&full)?;
    Ok(full)
}

fn verified_manifest(
    root: &Path,
    rel: &str,
    policy: &DatasetVerificationPolicy,
) -> Result<VerifiedDatasetManifest, ConsensusError> {
    // Preflight every source before the dataset verifier opens even the non-replay tables.
    let bytes = fs::read(checked_path(root, rel)?)?;
    let value = parse_wire_json_bytes(&bytes, policy.max_json_depth)?;
    for source in field(value.as_object()?, "sources")?.as_array()? {
        checked_path(root, field(source.as_object()?, "path")?.as_str()?)?;
    }
    let manifest = verify_dataset_manifest_file(root, rel, policy)?;
    if manifest.manifest_sha256 != sha256_hex(&bytes) {
        return Err(ConsensusError::PinMismatch(rel.into()));
    }
    if manifest.dataset_mode != DatasetMode::Empirical {
        return Err(ConsensusError::InvalidTable("expected empirical manifest"));
    }
    Ok(manifest)
}
fn read_table(
    root: &Path,
    manifest: &VerifiedDatasetManifest,
    kind: DatasetTableKind,
    depth: usize,
) -> Result<WireJsonValue, ConsensusError> {
    let mut sources = manifest.sources.iter().filter(|s| s.table_kind == kind);
    let Some(source) = sources.next() else {
        return Err(ConsensusError::InvalidTable("missing replay table"));
    };
    if sources.next().is_some() {
        return Err(ConsensusError::InvalidTable("duplicate replay table"));
    }
    let bytes = fs::read(checked_path(root, &source.path)?)?;
    if u64::try_from(bytes.len()) != Ok(source.byte_length) || sha256_hex(&bytes) != source.sha256 {
        return Err(ConsensusError::PinMismatch(source.path.clone()));
    }
    Ok(parse_wire_json_bytes(&bytes, depth)?)
}

impl ConsensusEpochRecord {
    fn parse(value: &WireJsonValue) -> Result<Self, ConsensusError> {
        let obj = value.as_object()?;
        // Every schema key is required below. An exact count also excludes extensions.
        if obj.len() != 23 {
            return Err(ConsensusError::InvalidTable("epoch keys"));
        }
        let get = |key| field(obj, key);
        let text = |key| -> Result<String, ConsensusError> { Ok(get(key)?.as_str()?.to_owned()) };
        let nbits_hex = text("nbits")?;
        let span = get("pow_cpp_timespan_seconds")?;
        let row = Self {
            epoch_index: get("epoch_index")?.as_u32_exact()?,
            start_height: get("start_height")?.as_u32_exact()?,
            end_height: get("end_height")?.as_u32_exact()?,
            is_complete_epoch: get("is_complete_epoch")?.as_bool()?,
            observed_blocks: get("observed_blocks")?.as_u32_exact()?,
            prev_epoch_end_block_hash: text("prev_epoch_end_block_hash")?,
            start_block_hash: text("start_block_hash")?,
            end_block_hash: text("end_block_hash")?,
            prev_epoch_end_header_utc: text("prev_epoch_end_header_utc")?,
            start_block_header_utc: text("start_block_header_utc")?,
            end_block_header_utc: text("end_block_header_utc")?,
            as_of_utc: text("as_of_utc")?,
            realized_duration_seconds: get("realized_duration_seconds")?.as_i64_exact()?,
            pow_cpp_timespan_seconds: if span.is_null() {
                None
            } else {
                Some(span.as_i64_exact()?)
            },
            nbits: parse_nbits_lower_hex8(&nbits_hex)?,
            nbits_hex,
            difficulty: get("difficulty")?.as_f64_finite()?,
            implied_equilibrium_hashrate_ehs: get("implied_equilibrium_hashrate_ehs")?
                .as_f64_finite()?,
            estimated_active_hashrate_ehs: get("estimated_active_hashrate_ehs")?.as_f64_finite()?,
            block_subsidy_btc: get("block_subsidy_btc")?.as_f64_finite()?,
            total_fee_btc: get("total_fee_btc")?.as_f64_finite()?,
            inscription_fee_btc: get("inscription_fee_btc")?.as_f64_finite()?,
            inscription_fee_share: optional_float(get("inscription_fee_share")?)?,
            median_feerate_sat_per_vb: get("median_feerate_sat_per_vb")?.as_f64_finite()?,
        };
        if row.difficulty < 1.0
            || row.implied_equilibrium_hashrate_ehs <= 0.0
            || row.estimated_active_hashrate_ehs <= 0.0
            || row.block_subsidy_btc < 0.0
            || row.total_fee_btc < 0.0
            || !(0.0..=row.total_fee_btc).contains(&row.inscription_fee_btc)
            || row.median_feerate_sat_per_vb < 0.0
            || row.inscription_fee_share.is_none() != (row.total_fee_btc == 0.0)
            || row
                .inscription_fee_share
                .is_some_and(|s| !(0.0..=1.0).contains(&s))
        {
            return Err(ConsensusError::Mismatch(
                row.start_height,
                "epoch numeric fields",
            ));
        }
        Ok(row)
    }
}

fn verify_transition(
    a: &ConsensusEpochRecord,
    b: &ConsensusEpochRecord,
    params: &PowConsensusParams,
) -> Result<f64, ConsensusError> {
    if a.epoch_index.checked_add(1) != Some(b.epoch_index)
        || !a.is_complete_epoch
        || a.end_block_hash != b.prev_epoch_end_block_hash
        || a.end_block_header_utc != b.prev_epoch_end_header_utc
        || a.as_of_utc > b.as_of_utc
    {
        return Err(ConsensusError::Mismatch(b.start_height, "predecessor link"));
    }
    let start = parse_rfc3339_utc_seconds(&a.start_block_header_utc)?;
    let end = parse_rfc3339_utc_seconds(&a.end_block_header_utc)?;
    let expected = calculate_next_work_required(a.nbits, start, end, params)?;
    if expected != b.nbits
        || !permitted_difficulty_transition(b.start_height, a.nbits, b.nbits, params)?
    {
        return Err(ConsensusError::Mismatch(b.start_height, "retarget"));
    }
    let (min, max) = params.bounds();
    let mut unrounded = a.difficulty;
    if !params.no_retargeting {
        unrounded *= params.target_timespan_seconds as f64 / (end - start).clamp(min, max) as f64;
        if expected == params.pow_limit_nbits {
            unrounded = unrounded.max(1.0);
        }
    }
    Ok(libm::fabs(b.difficulty - unrounded) / b.difficulty)
}

fn verify_epochs(
    table: &WireJsonValue,
    policy: &ConsensusReplayVerificationPolicy,
    summary: &mut ConsensusReplaySummary,
) -> Result<(), ConsensusError> {
    let obj = table.as_object()?;
    // The dataset verifier requires $schema, schema_version, table_id and cutoff_utc.
    if obj.len() != 8 {
        return Err(ConsensusError::InvalidTable("Table 1 keys"));
    }
    field(obj, "null_policy")?.as_str()?;
    field(obj, "methodology_note")?.as_str()?;
    field(obj, "daily_chain_stats")?.as_array()?;
    let cutoff = parse_rfc3339_utc_seconds(field(obj, "cutoff_utc")?.as_str()?)?;
    let rows = field(obj, "epochs")?.as_array()?;
    if rows.is_empty() || cutoff > parse_rfc3339_utc_seconds(&summary.cutoff_utc)? {
        return Err(ConsensusError::InvalidTable("epochs or cutoff"));
    }
    let params = &policy.pow_params;
    let period = params.retarget_interval_blocks;
    for (idx, value) in rows.iter().enumerate() {
        let row = ConsensusEpochRecord::parse(value)?;
        let h = row.start_height;
        if row.epoch_index.checked_mul(period) != Some(h)
            || !(1..=period).contains(&row.observed_blocks)
            || h.checked_add(row.observed_blocks - 1) != Some(row.end_height)
            || row.is_complete_epoch != (row.observed_blocks == period)
            || (!row.is_complete_epoch && idx + 1 != rows.len())
        {
            return Err(ConsensusError::Mismatch(h, "epoch heights or completeness"));
        }
        let prev = parse_rfc3339_utc_seconds(&row.prev_epoch_end_header_utc)?;
        let start = parse_rfc3339_utc_seconds(&row.start_block_header_utc)?;
        let end = parse_rfc3339_utc_seconds(&row.end_block_header_utc)?;
        let as_of = parse_rfc3339_utc_seconds(&row.as_of_utc)?;
        if row.realized_duration_seconds != end - prev
            || row.pow_cpp_timespan_seconds != row.is_complete_epoch.then_some(end - start)
            || end > as_of
            || start > as_of
            || prev > as_of
            || as_of > cutoff
        {
            return Err(ConsensusError::Mismatch(h, "timestamps or durations"));
        }
        let guards = evaluate_epoch_timewarp_guards(
            prev,
            start,
            row.is_complete_epoch.then_some(end),
            params,
        )?;
        summary.bip54_period_start_violations +=
            usize::from(guards.bip54_period_start_ok == Some(false));
        summary.bip54_period_end_violations +=
            usize::from(guards.bip54_period_end_ok == Some(false));
        summary.bip94_boundary_grace_violations +=
            usize::from(guards.bip94_boundary_grace_ok == Some(false));
        for hash in [&row.start_block_hash, &row.end_block_hash] {
            if !check_proof_of_work(&Uint256::from_lower_hex64(hash)?, row.nbits, params)? {
                return Err(ConsensusError::Mismatch(h, "boundary proof of work"));
            }
            summary.verified_pow_hashes += 1;
        }
        let previous_hash = Uint256::from_lower_hex64(&row.prev_epoch_end_block_hash)?;
        if let Some(a) = summary.epochs.last() {
            if !check_proof_of_work(&previous_hash, a.nbits, params)? {
                return Err(ConsensusError::Mismatch(h, "predecessor proof of work"));
            }
            summary.verified_pow_hashes += 1;
            let quantization = verify_transition(a, &row, params)?;
            summary.max_nbits_quantization_rel_err =
                summary.max_nbits_quantization_rel_err.max(quantization);
            summary.verified_retarget_transitions += 1;
        }
        let expected = difficulty_from_nbits(row.nbits, params.pow_limit_nbits)?;
        let error = libm::fabs(row.difficulty - expected) / expected;
        if error > policy.difficulty_rel_tol {
            return Err(ConsensusError::Mismatch(h, "difficulty"));
        }
        summary.max_difficulty_rel_err = summary.max_difficulty_rel_err.max(error);
        summary.completed_epochs += usize::from(row.is_complete_epoch);
        summary.epochs.push(row);
    }
    summary.total_epochs = summary.epochs.len();
    Ok(())
}

fn verify_windows(
    table: &WireJsonValue,
    policy: &ConsensusReplayVerificationPolicy,
    epochs: &[ConsensusEpochRecord],
) -> Result<Vec<Bip110EvaluatedWindow>, ConsensusError> {
    let rows = field(table.as_object()?, "bip110_signaling_windows")?.as_array()?;
    let mut observations = Vec::with_capacity(rows.len());
    for value in rows {
        let obj = value.as_object()?;
        observations.push(Bip110WindowObservation {
            start_height: field(obj, "start_height")?.as_u32_exact()?,
            end_height: field(obj, "end_height")?.as_u32_exact()?,
            signaling_blocks: field(obj, "signaling_blocks")?.as_u32_exact()?,
        });
    }
    let evaluated = evaluate_bip110_windows(&observations, &policy.bip110_params)?;
    for (value, win) in rows.iter().zip(&evaluated) {
        let obj = value.as_object()?;
        let h = win.start_height;
        let threshold_ok = match (
            optional_float(field(obj, "activation_threshold")?)?,
            win.activation_threshold_share,
        ) {
            (None, None) => true,
            (Some(actual), Some(expected)) => {
                (0.0..=1.0).contains(&actual)
                    && libm::fabs(actual - expected) <= policy.activation_threshold_abs_tol
            }
            _ => false,
        };
        let share = field(obj, "signaling_share")?.as_f64_finite()?;
        if !threshold_ok
            || !(0.0..=1.0).contains(&share)
            || libm::fabs(share - win.signaling_share)
                > policy.dataset_policy.signaling_share_abs_tol
            || field(obj, "window_blocks")?.as_u32_exact()? != policy.bip110_params.period_blocks
            || field(obj, "deployment_state")?.as_str()? != win.deployment_state.as_dataset_str()
            || field(obj, "mainnet_chain_valid_under_bip110")?.as_bool()?
                != win.chain_valid_under_bip110
        {
            return Err(ConsensusError::Mismatch(h, "BIP-110 window"));
        }
        let idx = epochs
            .binary_search_by_key(&h, |e| e.start_height)
            .map_err(|_| ConsensusError::Mismatch(h, "missing Table 1 epoch"))?;
        let epoch = &epochs[idx];
        if !epoch.is_complete_epoch
            || epoch.end_height != win.end_height
            || epoch.as_of_utc != field(obj, "as_of_utc")?.as_str()?
        {
            return Err(ConsensusError::Mismatch(h, "Table 1 / Table 4 alignment"));
        }
    }
    Ok(evaluated)
}

/// Verifies an empirical manifest, rechecks both table pins and replays its consensus observations.
///
/// Ancestors of the checkout (for example, the system temporary directory) may be aliases.
/// The checkout itself and every component below it must not be symlinks. Use a stable
/// checkout: component checks are not an atomic filesystem lock.
/// Guard violations and a failed mandatory signaling period are returned as historical observations.
/// # Errors
/// Rejects invalid policy, unsafe paths, unreadable or unpinned tables, malformed observations,
/// and discrepancies in proof of work, retargets, difficulty, chain links or deployment history.
pub fn replay_and_verify_manifest_consensus(
    repo_root: &Path,
    manifest_rel_path: &str,
    policy: &ConsensusReplayVerificationPolicy,
) -> Result<ConsensusReplaySummary, ConsensusError> {
    policy.validate()?;
    if fs::symlink_metadata(repo_root)?.is_symlink() {
        return Err(ConsensusError::UnsafePath(repo_root.to_owned()));
    }
    // Resolve only the trusted checkout, never a path supplied by the manifest.
    let repo_root = &repo_root.canonicalize()?;
    let manifest = verified_manifest(repo_root, manifest_rel_path, &policy.dataset_policy)?;
    let depth = policy.dataset_policy.max_json_depth;
    let mut summary = ConsensusReplaySummary {
        manifest_id: manifest.manifest_id.clone(),
        manifest_sha256: manifest.manifest_sha256.clone(),
        cutoff_utc: manifest.cutoff_utc.clone(),
        total_epochs: 0,
        completed_epochs: 0,
        verified_retarget_transitions: 0,
        verified_pow_hashes: 0,
        bip54_period_start_violations: 0,
        bip54_period_end_violations: 0,
        bip94_boundary_grace_violations: 0,
        max_difficulty_rel_err: 0.0,
        max_nbits_quantization_rel_err: 0.0,
        verified_bip110_windows: 0,
        terminal_bip110_state: None,
        terminal_mainnet_valid_under_bip110: None,
        epochs: Vec::new(),
        evaluated_bip110_windows: Vec::new(),
    };
    verify_epochs(
        &read_table(
            repo_root,
            &manifest,
            DatasetTableKind::BtcConsensusEpochs,
            depth,
        )?,
        policy,
        &mut summary,
    )?;
    let windows = verify_windows(
        &read_table(
            repo_root,
            &manifest,
            DatasetTableKind::MiningPoolsAndBip110,
            depth,
        )?,
        policy,
        &summary.epochs,
    )?;
    summary.verified_bip110_windows = windows.len();
    summary.terminal_bip110_state = windows.last().map(|w| w.deployment_state);
    summary.terminal_mainnet_valid_under_bip110 =
        windows.last().map(|w| w.chain_valid_under_bip110);
    summary.evaluated_bip110_windows = windows;
    Ok(summary)
}

#[cfg(test)]
mod tests {
    use super::*;
    use proptest::prelude::*;

    type TestResult = Result<(), Box<dyn std::error::Error>>;
    fn pow() -> PowConsensusParams {
        PowConsensusParams {
            pow_limit_nbits: 0x1d00ffff,
            target_timespan_seconds: 1209600,
            retarget_interval_blocks: 2016,
            min_timespan_divisor: 4,
            max_timespan_multiplier: 4,
            no_retargeting: false,
            bip54_timewarp: None,
            bip94_boundary_grace_seconds: None,
        }
    }
    fn deployment() -> Bip110DeploymentParams {
        Bip110DeploymentParams {
            period_blocks: 4,
            started_start_height: 4,
            lock_in_threshold_blocks: 3,
            max_activation_height: 20,
            active_duration_blocks: 8,
            version_top_bits_mask: 0xe000_0000,
            version_top_bits_expected: 0x2000_0000,
            signal_bit: 4,
        }
    }
    fn observations(counts: &[u32]) -> Vec<Bip110WindowObservation> {
        counts
            .iter()
            .enumerate()
            .map(|(i, &signaling_blocks)| Bip110WindowObservation {
                start_height: i as u32 * 4,
                end_height: i as u32 * 4 + 3,
                signaling_blocks,
            })
            .collect()
    }

    #[test]
    fn compact_negative_zero_sign_and_normalization() {
        for n in [0, 0x00ff_ffff, 0x0180_0001, 0x0280_00ff, 0xff80_0000] {
            assert_eq!(
                Uint256::from_compact(n),
                CompactTargetDecode {
                    target: Uint256::ZERO,
                    is_negative: false,
                    is_overflow: false
                }
            );
        }
        assert_eq!(Uint256::ZERO.to_compact(true), 0);
        for (n, magnitude, negative, canonical) in [
            (0x0112_3456, 0x12, false, 0x0112_0000),
            (0x01ff_ffff, 0x7f, true, 0x01ff_0000),
            (0x0200_8000, 0x80, false, 0x0200_8000),
            (0x0292_3456, 0x1234, true, 0x0292_3400),
            (0x0380_0001, 1, true, 0x0181_0000),
            (0x0412_3456, 0x12345600, false, 0x0412_3456),
        ] {
            let d = Uint256::from_compact(n);
            assert_eq!(d.target, Uint256::from_u64(magnitude));
            assert_eq!(d.is_negative, negative);
            assert!(!d.is_overflow);
            assert_eq!(d.target.to_compact(negative), canonical);
        }
        assert_eq!(Uint256::MAX.to_compact(false), 0x2100_ffff);
        assert_eq!(Uint256::MAX.to_compact(true), 0x2180_ffff);
    }
    #[test]
    fn compact_overflow_edges() {
        for (n, overflow) in [
            (0x207f_ffff, false),
            (0x2100_ffff, false),
            (0x2101_0000, true),
            (0x2200_00ff, false),
            (0x2200_0100, true),
            (0x2300_0001, true),
            (0xff00_0000, false),
        ] {
            assert_eq!(Uint256::from_compact(n).is_overflow, overflow, "{n:08x}");
        }
        let d = Uint256::from_compact(0x2380_0001);
        assert!(d.is_negative && d.is_overflow && d.target.is_zero());
    }
    #[test]
    fn limb_boundaries_carry_and_division() {
        let one = Uint256::from_u64(1);
        assert_eq!(Uint256::ZERO.bit_len(), 0);
        for shift in [0, 1, 63, 64, 65, 127, 128, 129, 191, 192, 193, 255] {
            let value = one.shl_bits_truncating(shift);
            assert_eq!(value.bit_len(), shift as u32 + 1);
            assert_eq!(value.shr_bits(shift), one);
            assert_eq!(
                Uint256::MAX.shr_bits(255 - shift).bit_len(),
                shift as u32 + 1
            );
        }
        for shift in [256, 257, usize::MAX] {
            assert!(Uint256::MAX.shl_bits_truncating(shift).is_zero());
            assert!(Uint256::MAX.shr_bits(shift).is_zero());
        }
        assert!(one.shl_bits_truncating(64) > Uint256::from_u64(u64::MAX));
        assert_eq!(Uint256::MAX.checked_mul_u64(2), None);
        assert_eq!(Uint256::MAX.checked_div_u64(0), None);
        assert_eq!(
            Uint256::MAX.checked_div_u64(u64::MAX),
            Some(Uint256 { limbs: [1; 4] })
        );
        assert_eq!(Uint256::MAX.checked_mul_u64(0), Some(Uint256::ZERO));
        assert_eq!(
            Uint256 { limbs: [1; 4] }.checked_mul_u64(u64::MAX),
            Some(Uint256::MAX)
        );
    }
    #[test]
    fn rejects_noncanonical_hex() {
        for s in [
            "1D00FFFF",
            "+0000001",
            "ff",
            "123456789",
            " 0000000",
            "é000000",
        ] {
            assert!(parse_nbits_lower_hex8(s).is_err());
        }
        for s in [
            "A".repeat(64),
            "0".repeat(63),
            "f".repeat(65),
            "é".repeat(32),
        ] {
            assert!(Uint256::from_lower_hex64(&s).is_err());
        }
    }
    #[test]
    fn retarget_clamps_rounding_cap_and_height() -> TestResult {
        let p = pow();
        let old = 0x1712_3457;
        let low = calculate_next_work_required(old, 100, 99, &p)?;
        let high = calculate_next_work_required(old, 0, i64::MAX, &p)?;
        assert_eq!(low, 0x1704_8d15);
        assert_eq!(high, 0x1748_d15c);
        for n in [low, high, old] {
            assert!(permitted_difficulty_transition(2016, old, n, &p)?);
        }
        for n in [low - 1, high + 1, 0, 0x1780_0001, 0x2300_0001, 0x1d01_0000] {
            assert!(!permitted_difficulty_transition(2016, old, n, &p)?);
        }
        assert!(!permitted_difficulty_transition(2015, old, low, &p)?);
        assert!(permitted_difficulty_transition(2015, old, old, &p)?);
        assert_eq!(
            calculate_next_work_required(p.pow_limit_nbits, 0, i64::MAX, &p)?,
            p.pow_limit_nbits
        );
        assert_eq!(
            calculate_next_work_required(0x1707_f590, 0, 1254676, &p)?,
            0x1708_417e
        );
        assert!(matches!(
            calculate_next_work_required(old, i64::MIN, i64::MAX, &p),
            Err(ConsensusError::TimeOverflow)
        ));
        let fixed = PowConsensusParams {
            no_retargeting: true,
            ..p
        };
        assert_eq!(
            calculate_next_work_required(old, i64::MIN, i64::MAX, &fixed)?,
            old
        );
        assert!(!permitted_difficulty_transition(2016, old, low, &fixed)?);
        assert!(calculate_next_work_required(0, 0, 0, &fixed).is_err());
        Ok(())
    }
    #[test]
    fn oversized_target_multiplication_fails_before_division() {
        let p = PowConsensusParams {
            pow_limit_nbits: 0x2100_ffff,
            ..pow()
        };
        let n = p.pow_limit_nbits;
        assert!(matches!(
            calculate_next_work_required(n, 0, p.target_timespan_seconds, &p),
            Err(ConsensusError::TargetArithmeticOverflow)
        ));
        assert!(matches!(
            permitted_difficulty_transition(2016, n, n, &p),
            Err(ConsensusError::TargetArithmeticOverflow)
        ));
    }
    #[test]
    fn work_and_shift_scaled_difficulty() -> TestResult {
        let p = pow();
        let n = p.pow_limit_nbits;
        assert!(check_proof_of_work(
            &Uint256::from_compact(n).target,
            n,
            &p
        )?);
        assert!(!check_proof_of_work(&Uint256::MAX, n, &p)?);
        for bad in [0, 0x0180_0001, 0x1d80_ffff, 0x2300_0001, 0x1d01_0000] {
            assert!(!check_proof_of_work(&Uint256::ZERO, bad, &p)?);
            assert!(permitted_difficulty_transition(2016, bad, n, &p).is_err());
        }
        for bad in [0, 0x0100_0001, 0x1d80_ffff, 0x2300_0001] {
            assert!(difficulty_from_nbits(bad, n).is_err());
            assert!(difficulty_from_nbits(n, bad).is_err());
        }
        assert_eq!(difficulty_from_nbits(n, n)?, 1.0);
        assert_eq!(difficulty_from_nbits(n, 0x1c00_ffff)?, 1.0 / 256.0);
        assert_eq!(difficulty_from_nbits(0x1b00_ffff, n)?, 65536.0);
        Ok(())
    }
    #[test]
    fn timewarp_toggles_are_independent() -> TestResult {
        let mut p = pow();
        let off = evaluate_epoch_timewarp_guards(10000, 2800, Some(2799), &p)?;
        assert_eq!(
            off,
            TimewarpGuardEvaluation {
                bip54_period_start_ok: None,
                bip54_period_end_ok: None,
                bip94_boundary_grace_ok: None
            }
        );
        p.bip54_timewarp = Some(Bip54TimewarpPolicy {
            max_period_start_backwarp_seconds: 7200,
            enforce_period_end_monotonicity: true,
        });
        p.bip94_boundary_grace_seconds = Some(600);
        let checks = evaluate_epoch_timewarp_guards(10000, 2800, Some(2799), &p)?;
        assert_eq!(
            checks,
            TimewarpGuardEvaluation {
                bip54_period_start_ok: Some(true),
                bip54_period_end_ok: Some(false),
                bip94_boundary_grace_ok: Some(false)
            }
        );
        assert_eq!(
            evaluate_epoch_timewarp_guards(10000, 2799, None, &p)?.bip54_period_start_ok,
            Some(false)
        );
        let boundary = evaluate_epoch_timewarp_guards(10000, 9400, Some(9400), &p)?;
        assert_eq!(boundary.bip94_boundary_grace_ok, Some(true));
        assert_eq!(boundary.bip54_period_end_ok, Some(true));
        assert_eq!(
            evaluate_epoch_timewarp_guards(i64::MIN, i64::MIN, None, &p)?.bip54_period_end_ok,
            None
        );
        p.bip54_timewarp = Some(Bip54TimewarpPolicy {
            max_period_start_backwarp_seconds: 0,
            enforce_period_end_monotonicity: false,
        });
        assert_eq!(
            evaluate_epoch_timewarp_guards(0, 0, Some(-1), &p)?.bip54_period_end_ok,
            None
        );
        Ok(())
    }
    #[test]
    fn invalid_pow_and_replay_policies() {
        let p = pow();
        for invalid in [
            PowConsensusParams {
                pow_limit_nbits: 0,
                ..p
            },
            PowConsensusParams {
                target_timespan_seconds: 0,
                ..p
            },
            PowConsensusParams {
                min_timespan_divisor: 0,
                ..p
            },
            PowConsensusParams {
                min_timespan_divisor: 1209601,
                ..p
            },
            PowConsensusParams {
                max_timespan_multiplier: 0,
                ..p
            },
            PowConsensusParams {
                max_timespan_multiplier: i64::MAX,
                ..p
            },
            PowConsensusParams {
                bip94_boundary_grace_seconds: Some(-1),
                ..p
            },
            PowConsensusParams {
                bip54_timewarp: Some(Bip54TimewarpPolicy {
                    max_period_start_backwarp_seconds: -1,
                    enforce_period_end_monotonicity: true,
                }),
                ..p
            },
        ] {
            assert!(invalid.validate().is_err());
        }
        let policy = ConsensusReplayVerificationPolicy {
            dataset_policy: DatasetVerificationPolicy {
                max_json_depth: 32,
                signaling_share_abs_tol: 0.0,
            },
            pow_params: p,
            bip110_params: deployment(),
            difficulty_rel_tol: 1e-12,
            activation_threshold_abs_tol: 0.0,
        };
        assert!(policy.validate().is_ok());
        for value in [f64::NAN, f64::INFINITY, -1.0, 1.0, 0.0] {
            assert!(
                ConsensusReplayVerificationPolicy {
                    difficulty_rel_tol: value,
                    ..policy
                }
                .validate()
                .is_err()
            );
            assert_eq!(
                ConsensusReplayVerificationPolicy {
                    activation_threshold_abs_tol: value,
                    ..policy
                }
                .validate()
                .is_ok(),
                value == 0.0
            );
        }
    }
    #[test]
    fn early_lock_in_and_expiry_follow_actual_activation() -> TestResult {
        let evaluated =
            evaluate_bip110_windows(&observations(&[4, 3, 0, 0, 4, 0, 4]), &deployment())?;
        let states: Vec<_> = evaluated
            .iter()
            .map(|w| w.deployment_state.as_dataset_str())
            .collect();
        assert_eq!(
            states,
            [
                "DEFINED",
                "STARTED",
                "LOCKED_IN",
                "ACTIVE",
                "ACTIVE",
                "EXPIRED",
                "EXPIRED"
            ]
        );
        assert!(evaluated.iter().all(|w| w.chain_valid_under_bip110));
        assert_eq!(evaluated[1].signaling_share, 0.75);
        assert_eq!(evaluated[1].activation_threshold_share, Some(0.75));
        assert!(
            evaluated
                .iter()
                .filter(|w| w.start_height != 4)
                .all(|w| w.activation_threshold_share.is_none())
        );
        let late = evaluate_bip110_windows(&observations(&[0, 2, 3, 0]), &deployment())?;
        assert_eq!(late[3].deployment_state, Bip110DeploymentState::LockedIn);
        Ok(())
    }
    #[test]
    fn mandatory_signaling_is_all_or_nothing_and_failure_is_sticky() -> TestResult {
        for count in 0..=4 {
            let evaluated = evaluate_bip110_windows(
                &observations(&[0, 0, 2, count, 4, 4, 4, 4, 4]),
                &deployment(),
            )?;
            let states: Vec<_> = evaluated
                .iter()
                .map(|w| w.deployment_state.as_dataset_str())
                .collect();
            assert_eq!(
                states,
                [
                    "DEFINED",
                    "STARTED",
                    "STARTED",
                    "MUST_SIGNAL",
                    "LOCKED_IN",
                    "ACTIVE",
                    "ACTIVE",
                    "EXPIRED",
                    "EXPIRED"
                ]
            );
            for (i, w) in evaluated.iter().enumerate() {
                assert_eq!(w.chain_valid_under_bip110, i < 3 || count == 4);
            }
        }
        let p = Bip110DeploymentParams {
            max_activation_height: 12,
            ..deployment()
        };
        let rows = observations(&[0, 0, 0]);
        for start in [0, 1] {
            let evaluated = evaluate_bip110_windows(&rows[start..], &p)?;
            assert_eq!(
                evaluated[1 - start].deployment_state,
                Bip110DeploymentState::MustSignal
            );
            assert!(!evaluated[1 - start].chain_valid_under_bip110);
        }
        Ok(())
    }
    #[test]
    fn version_prefix_separates_asicboost_rolling_bits() -> TestResult {
        let p = deployment();
        for rolling in [0, 0x2000, 0x1000_0000, 0x1fff_e000] {
            assert!(block_version_signals_bip110(0x2000_0010 | rolling, &p)?);
            assert!(!block_version_signals_bip110(0x2000_0000 | rolling, &p)?);
            assert!(!block_version_signals_bip110(0x4000_0010 | rolling, &p)?);
        }
        assert!(!block_version_signals_bip110(-1, &p)?);
        Ok(())
    }
    #[test]
    fn consensus_errors_name_interval_and_threshold_bounds() {
        let error = PowConsensusParams {
            retarget_interval_blocks: 1,
            ..pow()
        }
        .validate()
        .unwrap_err()
        .to_string();
        assert!(error.contains("retarget_interval_blocks") && error.contains("at least 2"));
        let p = deployment();
        for lock_in_threshold_blocks in [0, p.period_blocks + 1] {
            let error = Bip110DeploymentParams {
                lock_in_threshold_blocks,
                ..p
            }
            .validate()
            .unwrap_err()
            .to_string();
            assert!(error.contains("bip110_lock_in_threshold_blocks"));
            assert!(error.contains("1..=bip110_period_blocks") && error.contains("52,560"));
        }
    }
    #[test]
    fn bip110_signaling_period_names_the_inclusive_limit() -> TestResult {
        let aligned = |period| Bip110DeploymentParams {
            period_blocks: period,
            started_start_height: 0,
            lock_in_threshold_blocks: 1,
            max_activation_height: period * 2,
            active_duration_blocks: period,
            ..deployment()
        };
        aligned(52_560).validate()?;
        let error = aligned(52_561).validate().unwrap_err().to_string();
        assert!(error.contains("bip110_period_blocks") && error.contains("52,560 blocks"));
        Ok(())
    }
    #[test]
    fn invalid_deployment_parameters_and_incomplete_windows() -> TestResult {
        let p = deployment();
        for bad in [
            Bip110DeploymentParams {
                period_blocks: 0,
                ..p
            },
            Bip110DeploymentParams {
                started_start_height: 1,
                ..p
            },
            Bip110DeploymentParams {
                max_activation_height: 19,
                ..p
            },
            Bip110DeploymentParams {
                max_activation_height: 8,
                ..p
            },
            Bip110DeploymentParams {
                active_duration_blocks: 0,
                ..p
            },
            Bip110DeploymentParams {
                active_duration_blocks: 5,
                ..p
            },
            Bip110DeploymentParams {
                max_activation_height: u32::MAX - 3,
                ..p
            },
            Bip110DeploymentParams {
                version_top_bits_mask: 0,
                ..p
            },
            Bip110DeploymentParams {
                version_top_bits_expected: 1,
                ..p
            },
            Bip110DeploymentParams {
                signal_bit: 29,
                ..p
            },
            Bip110DeploymentParams {
                signal_bit: 32,
                ..p
            },
        ] {
            assert!(evaluate_bip110_windows(&[], &bad).is_err());
            assert!(block_version_signals_bip110(0, &bad).is_err());
        }
        assert!(evaluate_bip110_windows(&[], &p)?.is_empty());
        let rows = observations(&[0, 0, 0]);
        assert!(evaluate_bip110_windows(&rows[2..], &p).is_err());
        assert!(evaluate_bip110_windows(&[rows[0], rows[2]], &p).is_err());
        for (start_height, end_height, signaling_blocks) in [
            (1, 4, 0),
            (0, 2, 0),
            (0, 4, 0),
            (4, 3, 0),
            (0, u32::MAX, 0),
            (0, 3, 5),
        ] {
            assert!(
                evaluate_bip110_windows(
                    &[Bip110WindowObservation {
                        start_height,
                        end_height,
                        signaling_blocks
                    }],
                    &p
                )
                .is_err()
            );
        }
        Ok(())
    }
    #[test]
    fn strict_gregorian_whole_seconds() -> TestResult {
        for (s, t) in [
            ("0001-01-01T00:00:00Z", -62135596800),
            ("1969-12-31T23:59:59Z", -1),
            ("1970-01-01T00:00:00Z", 0),
            ("2000-02-29T00:00:00Z", 951782400),
            ("2038-01-19T03:14:08Z", 2147483648),
            ("9999-12-31T23:59:59Z", 253402300799),
        ] {
            assert_eq!(parse_rfc3339_utc_seconds(s)?, t);
        }
        for s in [
            "",
            "1900-02-29T00:00:00Z",
            "2024-02-30T00:00:00Z",
            "2024-04-31T00:00:00Z",
            "2024-00-01T00:00:00Z",
            "2024-01-00T00:00:00Z",
            "2024-01-01T24:00:00Z",
            "2024-01-01T00:60:00Z",
            "2024-01-01T00:00:60Z",
            "2024-01-01T00:00:00.0Z",
            "2024-01-01T00:00:00+00:00",
            "é24-01-01T00:00:00Z",
        ] {
            assert!(parse_rfc3339_utc_seconds(s).is_err());
        }
        Ok(())
    }

    #[test]
    fn error_display_conversions_and_missing_epoch_branches() -> TestResult {
        let bad_json = match parse_wire_json_bytes(b"{", 8) {
            Err(err) => ConsensusError::from(err),
            Ok(_) => return Err("expected JSON error".into()),
        };
        let io_err = ConsensusError::from(std::io::Error::new(
            std::io::ErrorKind::NotFound,
            "missing snapshot",
        ));
        let ds_err = ConsensusError::from(DatasetError::InvalidVerificationPolicy);
        let variants = [
            (ConsensusError::InvalidPolicy("bounds"), "bounds"),
            (ConsensusError::InvalidHex, "hexadecimal"),
            (ConsensusError::InvalidTarget(0x1d00_ffff), "1d00ffff"),
            (ConsensusError::TargetArithmeticOverflow, "overflow"),
            (ConsensusError::TimeOverflow, "timespan"),
            (ConsensusError::InvalidTimestamp, "YYYY-MM-DD"),
            (ConsensusError::InvalidWindow(2016), "2016"),
            (ConsensusError::Mismatch(4032, "retarget"), "4032"),
            (ConsensusError::InvalidTable("epochs"), "epochs"),
            (
                ConsensusError::UnsafePath(PathBuf::from("data/bad.json")),
                "data/bad.json",
            ),
            (
                ConsensusError::PinMismatch(String::from("data/pin.json")),
                "data/pin.json",
            ),
            (io_err, "missing snapshot"),
            (ds_err, "DatasetVerificationPolicy"),
            (bad_json, "JSON"),
        ];
        let mut messages = std::collections::BTreeSet::new();
        for (err, needle) in variants {
            assert!(
                messages.insert(err.to_string()),
                "duplicate diagnostic for {err:?}"
            );
            let rendered = err.to_string();
            assert!(
                rendered.contains(needle),
                "rendered `{rendered}` missing `{needle}`"
            );
        }

        let win_json = parse_wire_json_bytes(
            br#"{"bip110_signaling_windows":[{"window_id":"w0","start_height":4,"end_height":7,"deployment_state":"STARTED","window_blocks":4,"signaling_blocks":0,"signaling_share":0.0,"activation_threshold":0.75,"mainnet_chain_valid_under_bip110":true,"as_of_utc":"2026-01-01T00:00:00Z"}]}"#,
            16,
        )?;
        let pol = ConsensusReplayVerificationPolicy {
            dataset_policy: DatasetVerificationPolicy {
                max_json_depth: 16,
                signaling_share_abs_tol: 1.0e-6,
            },
            pow_params: pow(),
            bip110_params: deployment(),
            difficulty_rel_tol: 1.0e-12,
            activation_threshold_abs_tol: 1.0e-6,
        };
        assert!(matches!(
            verify_windows(&win_json, &pol, &[]),
            Err(ConsensusError::Mismatch(4, "missing Table 1 epoch"))
        ));

        let zero_fee_epoch = parse_wire_json_bytes(
            br#"{"epoch_index":0,"start_height":0,"end_height":2015,"is_complete_epoch":true,"observed_blocks":2016,"prev_epoch_end_block_hash":"0000000000000000000000000000000000000000000000000000000000000000","start_block_hash":"00000000ffff0000000000000000000000000000000000000000000000000000","end_block_hash":"00000000ffff0000000000000000000000000000000000000000000000000000","prev_epoch_end_header_utc":"2009-01-03T18:15:05Z","start_block_header_utc":"2009-01-03T18:15:05Z","end_block_header_utc":"2009-01-31T18:15:05Z","as_of_utc":"2009-01-31T18:15:05Z","realized_duration_seconds":2419200,"pow_cpp_timespan_seconds":2419200,"nbits":"1d00ffff","difficulty":1.0,"implied_equilibrium_hashrate_ehs":0.000001,"estimated_active_hashrate_ehs":0.000001,"block_subsidy_btc":50.0,"total_fee_btc":0.0,"inscription_fee_btc":0.0,"inscription_fee_share":null,"median_feerate_sat_per_vb":0.0}"#,
            16,
        )?;
        let a = ConsensusEpochRecord::parse(&zero_fee_epoch)?;
        let mut b = a.clone();
        b.epoch_index = 1;
        b.start_height = 2016;
        b.end_height = 4031;
        b.prev_epoch_end_block_hash = a.end_block_hash.clone();
        b.prev_epoch_end_header_utc = a.end_block_header_utc.clone();
        assert_eq!(verify_transition(&a, &b, &pow())?, 0.0);

        let bad_diff = parse_wire_json_bytes(
            br#"{"epoch_index":0,"start_height":0,"end_height":2015,"is_complete_epoch":true,"observed_blocks":2016,"prev_epoch_end_block_hash":"0000000000000000000000000000000000000000000000000000000000000000","start_block_hash":"00000000ffff0000000000000000000000000000000000000000000000000000","end_block_hash":"00000000ffff0000000000000000000000000000000000000000000000000000","prev_epoch_end_header_utc":"2009-01-03T18:15:05Z","start_block_header_utc":"2009-01-03T18:15:05Z","end_block_header_utc":"2009-01-31T18:15:05Z","as_of_utc":"2009-01-31T18:15:05Z","realized_duration_seconds":2419200,"pow_cpp_timespan_seconds":2419200,"nbits":"1d00ffff","difficulty":0.5,"implied_equilibrium_hashrate_ehs":0.000001,"estimated_active_hashrate_ehs":0.000001,"block_subsidy_btc":50.0,"total_fee_btc":0.0,"inscription_fee_btc":0.0,"inscription_fee_share":null,"median_feerate_sat_per_vb":0.0}"#,
            16,
        )?;
        assert!(matches!(
            ConsensusEpochRecord::parse(&bad_diff),
            Err(ConsensusError::Mismatch(0, "epoch numeric fields"))
        ));
        Ok(())
    }

    #[test]
    fn smallest_period_and_forced_first_window_are_inclusive() -> TestResult {
        let params = PowConsensusParams {
            retarget_interval_blocks: 2,
            target_timespan_seconds: 1,
            min_timespan_divisor: 1,
            max_timespan_multiplier: 1,
            bip94_boundary_grace_seconds: Some(0),
            ..pow()
        };
        assert_eq!(params.bounds(), (1, 1));
        assert_eq!(
            calculate_next_work_required(0x1c123456, 1, 10, &params)?,
            0x1c123456
        );
        assert!(permitted_difficulty_transition(
            2, 0x1c123456, 0x1c123456, &params
        )?);
        let d = Bip110DeploymentParams {
            max_activation_height: 12,
            active_duration_blocks: 4,
            signal_bit: 31,
            version_top_bits_mask: 0x6000_0000,
            ..deployment()
        };
        assert!(block_version_signals_bip110(0xa000_0000_u32 as i32, &d)?);
        let wins = evaluate_bip110_windows(&observations(&[0, 4, 0, 1, 2])[1..], &d)?;
        assert_eq!(
            wins.iter()
                .map(|w| w.deployment_state.as_dataset_str())
                .collect::<Vec<_>>(),
            ["MUST_SIGNAL", "LOCKED_IN", "ACTIVE", "EXPIRED"]
        );
        assert!(
            wins.iter()
                .all(|w| w.chain_valid_under_bip110 && w.activation_threshold_share.is_none())
        );
        assert_eq!(wins[2].signaling_share, 0.25);
        Ok(())
    }

    const EPOCH: &str = r#"{
        "epoch_index":1,"start_height":4,"end_height":7,"observed_blocks":4,"is_complete_epoch":true,
        "prev_epoch_end_block_hash":"0000000000000000000000000000000000000000000000000000000000000001",
        "start_block_hash":"0000000000000000000000000000000000000000000000000000000000000002",
        "end_block_hash":"0000000000000000000000000000000000000000000000000000000000000003",
        "prev_epoch_end_header_utc":"2026-01-01T00:00:04Z","start_block_header_utc":"2026-01-01T00:00:03Z",
        "end_block_header_utc":"2026-01-01T00:00:02Z","as_of_utc":"2026-01-01T00:00:04Z",
        "realized_duration_seconds":-2,"pow_cpp_timespan_seconds":-1,"nbits":"1d00ffff","difficulty":1.125,
        "implied_equilibrium_hashrate_ehs":1,"estimated_active_hashrate_ehs":1,"block_subsidy_btc":0,
        "total_fee_btc":2,"inscription_fee_btc":2,"inscription_fee_share":1,"median_feerate_sat_per_vb":0
    }"#;

    fn replay_policy() -> ConsensusReplayVerificationPolicy {
        ConsensusReplayVerificationPolicy {
            dataset_policy: DatasetVerificationPolicy {
                max_json_depth: 16,
                signaling_share_abs_tol: 0.125,
            },
            pow_params: PowConsensusParams {
                retarget_interval_blocks: 4,
                bip54_timewarp: Some(Bip54TimewarpPolicy {
                    max_period_start_backwarp_seconds: 0,
                    enforce_period_end_monotonicity: true,
                }),
                bip94_boundary_grace_seconds: Some(0),
                ..pow()
            },
            bip110_params: deployment(),
            difficulty_rel_tol: 0.125,
            activation_threshold_abs_tol: 0.125,
        }
    }

    fn replay_rows(rows: &str) -> Result<ConsensusReplaySummary, ConsensusError> {
        let table = format!(
            r#"{{"$schema":"test","schema_version":"test","cutoff_utc":"2026-01-01T00:00:04Z",
            "null_policy":"none","methodology_note":"test","daily_chain_stats":[],"epochs":[{rows}],"description":"test"}}"#
        );
        let mut summary = ConsensusReplaySummary {
            manifest_id: String::new(),
            manifest_sha256: String::new(),
            cutoff_utc: "2026-01-01T00:00:04Z".into(),
            total_epochs: 0,
            completed_epochs: 0,
            verified_retarget_transitions: 0,
            verified_pow_hashes: 0,
            bip54_period_start_violations: 0,
            bip54_period_end_violations: 0,
            bip94_boundary_grace_violations: 0,
            max_difficulty_rel_err: 0.0,
            max_nbits_quantization_rel_err: 0.0,
            verified_bip110_windows: 0,
            terminal_bip110_state: None,
            terminal_mainnet_valid_under_bip110: None,
            epochs: vec![],
            evaluated_bip110_windows: vec![],
        };
        verify_epochs(
            &parse_wire_json_bytes(table.as_bytes(), 16)?,
            &replay_policy(),
            &mut summary,
        )?;
        Ok(summary)
    }

    #[test]
    fn epoch_numeric_and_temporal_guards_are_independent() -> TestResult {
        let s = replay_rows(EPOCH)?;
        assert_eq!((s.completed_epochs, s.verified_pow_hashes), (1, 2));
        assert_eq!(s.max_difficulty_rel_err, 0.125);
        assert_eq!(
            (
                s.bip54_period_start_violations,
                s.bip54_period_end_violations,
                s.bip94_boundary_grace_violations
            ),
            (1, 1, 1)
        );
        assert!(matches!(
            replay_rows(""),
            Err(ConsensusError::InvalidTable("epochs or cutoff"))
        ));
        for (old, new) in [
            ("difficulty\":1.125", "difficulty\":0.999"),
            (
                "implied_equilibrium_hashrate_ehs\":1",
                "implied_equilibrium_hashrate_ehs\":0",
            ),
            (
                "estimated_active_hashrate_ehs\":1",
                "estimated_active_hashrate_ehs\":0",
            ),
            ("block_subsidy_btc\":0", "block_subsidy_btc\":-1"),
            ("inscription_fee_btc\":2", "inscription_fee_btc\":3"),
            ("inscription_fee_btc\":2", "inscription_fee_btc\":-1"),
            ("inscription_fee_share\":1", "inscription_fee_share\":1.01"),
            ("inscription_fee_share\":1", "inscription_fee_share\":null"),
            (
                "median_feerate_sat_per_vb\":0",
                "median_feerate_sat_per_vb\":-1",
            ),
        ] {
            assert!(
                matches!(
                    replay_rows(&EPOCH.replace(old, new)),
                    Err(ConsensusError::Mismatch(4, "epoch numeric fields"))
                ),
                "{old}"
            );
        }
        for (old, new) in [
            ("epoch_index\":1", "epoch_index\":2"),
            ("end_height\":7", "end_height\":6"),
            ("observed_blocks\":4", "observed_blocks\":0"),
            ("is_complete_epoch\":true", "is_complete_epoch\":false"),
        ] {
            assert!(
                matches!(
                    replay_rows(&EPOCH.replace(old, new)),
                    Err(ConsensusError::Mismatch(4, "epoch heights or completeness"))
                ),
                "{old}"
            );
        }
        let partial = EPOCH
            .replace("height\":7", "height\":6")
            .replace("blocks\":4", "blocks\":3")
            .replace("true", "false")
            .replace("seconds\":-1", "seconds\":null");
        let last = replay_rows(&partial)?;
        assert_eq!(
            (last.completed_epochs, last.bip54_period_end_violations),
            (0, 0)
        );
        assert!(matches!(
            replay_rows(&format!("{partial},{EPOCH}")),
            Err(ConsensusError::Mismatch(4, "epoch heights or completeness"))
        ));
        for invalid in [
            EPOCH.replace("seconds\":-2", "seconds\":2"),
            EPOCH.replace("seconds\":-1", "seconds\":1"),
            EPOCH.replace(
                "as_of_utc\":\"2026-01-01T00:00:04",
                "as_of_utc\":\"2026-01-01T00:00:03",
            ),
            EPOCH.replace(
                "as_of_utc\":\"2026-01-01T00:00:04",
                "as_of_utc\":\"2026-01-01T00:00:05",
            ),
            EPOCH
                .replace("03Z", "05Z")
                .replace("seconds\":-1", "seconds\":-3"),
            EPOCH
                .replace("02Z", "05Z")
                .replace("seconds\":-2", "seconds\":1")
                .replace("seconds\":-1", "seconds\":2"),
        ] {
            assert!(
                matches!(
                    replay_rows(&invalid),
                    Err(ConsensusError::Mismatch(4, "timestamps or durations"))
                ),
                "{invalid}"
            );
        }
        assert!(matches!(
            replay_rows(&EPOCH.replace("1.125", "1.126")),
            Err(ConsensusError::Mismatch(4, "difficulty"))
        ));
        assert!(matches!(
            replay_rows(&EPOCH.replace("00000000", "ffffffff")),
            Err(ConsensusError::Mismatch(4, "boundary proof of work"))
        ));
        Ok(())
    }

    #[test]
    fn predecessor_links_and_relative_error_use_the_observed_successor() -> TestResult {
        let a = replay_rows(EPOCH)?.epochs.remove(0);
        let mut b = a.clone();
        b.start_height = 8;
        b.epoch_index = 2;
        b.prev_epoch_end_block_hash = a.end_block_hash.clone();
        b.prev_epoch_end_header_utc = a.end_block_header_utc.clone();
        b.nbits = calculate_next_work_required(a.nbits, 3, 2, &pow())?;
        b.difficulty = 4.0;
        assert_eq!(
            verify_transition(&a, &b, &replay_policy().pow_params)?,
            0.125
        );
        for bad in [
            ConsensusEpochRecord {
                epoch_index: 3,
                ..b.clone()
            },
            ConsensusEpochRecord {
                prev_epoch_end_block_hash: String::new(),
                ..b.clone()
            },
            ConsensusEpochRecord {
                prev_epoch_end_header_utc: String::new(),
                ..b.clone()
            },
            ConsensusEpochRecord {
                as_of_utc: String::new(),
                ..b.clone()
            },
        ] {
            assert!(matches!(
                verify_transition(&a, &bad, &pow()),
                Err(ConsensusError::Mismatch(8, "predecessor link"))
            ));
        }
        assert!(matches!(
            verify_transition(
                &ConsensusEpochRecord {
                    is_complete_epoch: false,
                    ..a.clone()
                },
                &b,
                &pow()
            ),
            Err(ConsensusError::Mismatch(8, "predecessor link"))
        ));
        assert!(matches!(
            verify_transition(&a, &b, &pow()),
            Err(ConsensusError::Mismatch(8, "retarget"))
        ));

        let mut slow_a = a.clone();
        slow_a.nbits = pow().pow_limit_nbits;
        slow_a.difficulty = 1.0;
        slow_a.start_block_header_utc = "2026-01-01T00:00:00Z".into();
        slow_a.end_block_header_utc = "2026-03-01T00:00:00Z".into();
        slow_a.as_of_utc = "2026-03-01T00:00:00Z".into();
        let mut slow_b = slow_a.clone();
        slow_b.start_height = 8;
        slow_b.epoch_index = 2;
        slow_b.prev_epoch_end_block_hash = slow_a.end_block_hash.clone();
        slow_b.prev_epoch_end_header_utc = slow_a.end_block_header_utc.clone();
        assert_eq!(
            verify_transition(&slow_a, &slow_b, &replay_policy().pow_params)?,
            0.0
        );
        Ok(())
    }

    #[test]
    fn consensus_boundary_and_pin_guards_are_independent() -> TestResult {
        assert!((difficulty_from_nbits(0x0101_0000, 0x207f_ffff)? > 1.0));
        assert!((difficulty_from_nbits(0x207f_ffff, 0x0101_0000)? > 0.0));

        let start_eq_as_of = EPOCH
            .replace(
                "start_block_header_utc\":\"2026-01-01T00:00:03Z",
                "start_block_header_utc\":\"2026-01-01T00:00:04Z",
            )
            .replace(
                "pow_cpp_timespan_seconds\":-1",
                "pow_cpp_timespan_seconds\":-2",
            );
        assert_eq!(replay_rows(&start_eq_as_of)?.completed_epochs, 1);

        let table_json = format!(
            r#"{{"$schema":"test","schema_version":"test","cutoff_utc":"2026-01-01T00:00:04Z",
            "null_policy":"none","methodology_note":"test","daily_chain_stats":[],"epochs":[{EPOCH}],"description":"test"}}"#
        );
        let parsed = parse_wire_json_bytes(table_json.as_bytes(), 16)?;
        let mut later_summary = replay_rows(EPOCH)?;
        later_summary.cutoff_utc = "2026-01-01T00:00:05Z".into();
        later_summary.epochs.clear();
        verify_epochs(&parsed, &replay_policy(), &mut later_summary)?;
        assert_eq!(later_summary.total_epochs, 1);

        let mut earlier_summary = replay_rows(EPOCH)?;
        earlier_summary.cutoff_utc = "2026-01-01T00:00:03Z".into();
        earlier_summary.epochs.clear();
        assert!(matches!(
            verify_epochs(&parsed, &replay_policy(), &mut earlier_summary),
            Err(ConsensusError::InvalidTable("epochs or cutoff"))
        ));

        let tmp = std::env::temp_dir().canonicalize()?.join(format!(
            "powsec-consensus-pin-{}-{}",
            std::process::id(),
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)?
                .as_nanos()
        ));
        fs::create_dir_all(tmp.join("data"))?;
        let payload = br#"{"ok":true}"#;
        fs::write(tmp.join("data/t.json"), payload)?;
        let digest = sha256_hex(payload);
        let make_manifest = |byte_length: u64, sha256: String| VerifiedDatasetManifest {
            manifest_id: "test".into(),
            manifest_version: "0.1.0".into(),
            dataset_mode: DatasetMode::Empirical,
            cutoff_utc: "2026-01-01T00:00:04Z".into(),
            manifest_sha256: "0".repeat(64),
            sources: vec![crate::dataset::VerifiedDatasetSource {
                source_id: "s1".into(),
                path: "data/t.json".into(),
                table_kind: DatasetTableKind::BtcConsensusEpochs,
                schema_version: "0.1.0".into(),
                byte_length,
                sha256,
            }],
        };
        assert!(
            read_table(
                &tmp,
                &make_manifest(payload.len() as u64, digest.clone()),
                DatasetTableKind::BtcConsensusEpochs,
                16
            )
            .is_ok()
        );
        assert!(matches!(
            read_table(
                &tmp,
                &make_manifest(payload.len() as u64 + 1, digest),
                DatasetTableKind::BtcConsensusEpochs,
                16
            ),
            Err(ConsensusError::PinMismatch(_))
        ));
        assert!(matches!(
            read_table(
                &tmp,
                &make_manifest(payload.len() as u64, "0".repeat(64)),
                DatasetTableKind::BtcConsensusEpochs,
                16
            ),
            Err(ConsensusError::PinMismatch(_))
        ));
        #[cfg(unix)]
        {
            // Even a link to the same pinned bytes within data/ must fail preflight.
            let link = tmp.join("data/link.json");
            std::os::unix::fs::symlink("t.json", &link)?;
            assert!(matches!(
                replay_and_verify_manifest_consensus(&tmp, "data/link.json", &replay_policy()),
                Err(ConsensusError::UnsafePath(path)) if path == link
            ));
        }
        let _ = fs::remove_dir_all(&tmp);
        Ok(())
    }

    #[test]
    fn window_threshold_share_and_epoch_alignment_have_separate_guards() -> TestResult {
        let window = r#"{"bip110_signaling_windows":[{"start_height":4,"end_height":7,"signaling_blocks":2,
            "signaling_share":0.375,"activation_threshold":0.875,"window_blocks":4,"deployment_state":"STARTED",
            "mainnet_chain_valid_under_bip110":true,"as_of_utc":"2026-01-01T00:00:04Z"}]}"#;
        let check = |json: &str, epochs: &[ConsensusEpochRecord]| {
            verify_windows(
                &parse_wire_json_bytes(json.as_bytes(), 16)?,
                &replay_policy(),
                epochs,
            )
        };
        let epochs = replay_rows(EPOCH)?.epochs;
        let win = check(window, &epochs)?[0];
        assert_eq!(
            (win.signaling_share, win.activation_threshold_share),
            (0.5, Some(0.75))
        );
        for (old, new) in [
            ("0.375", "0.374"),
            ("0.375", "0.626"),
            ("0.875", "0.876"),
            ("0.875", "0.624"),
            ("0.875", "null"),
            ("window_blocks\":4", "window_blocks\":5"),
            ("STARTED", "DEFINED"),
            ("true", "false"),
        ] {
            assert!(
                matches!(
                    check(&window.replace(old, new), &epochs),
                    Err(ConsensusError::Mismatch(4, "BIP-110 window"))
                ),
                "{old} -> {new}"
            );
        }
        for bad in [
            ConsensusEpochRecord {
                is_complete_epoch: false,
                ..epochs[0].clone()
            },
            ConsensusEpochRecord {
                end_height: 6,
                ..epochs[0].clone()
            },
            ConsensusEpochRecord {
                as_of_utc: String::new(),
                ..epochs[0].clone()
            },
        ] {
            assert!(matches!(
                check(window, &[bad]),
                Err(ConsensusError::Mismatch(4, "Table 1 / Table 4 alignment"))
            ));
        }
        Ok(())
    }

    proptest! {
        #[test]
        fn bytes_hex_order_and_shifts(a in any::<[u8;32]>(),b in any::<[u8;32]>(),shift in 0usize..=300) {
            let x=Uint256::from_be_bytes(a);
            prop_assert_eq!(x.to_be_bytes(),a);
            prop_assert_eq!(x.cmp(&Uint256::from_be_bytes(b)),a.cmp(&b));
            prop_assert_eq!(Uint256::from_lower_hex64(&x.to_lower_hex64()).ok(),Some(x));
            let mut left=x;
            let mut right=x;
            for _ in 0..shift {left=left.shl_bits_truncating(1);right=right.shr_bits(1);}
            prop_assert_eq!(x.shl_bits_truncating(shift),left);
            prop_assert_eq!(x.shr_bits(shift),right);
        }
        #[test]
        fn compact_round_trip_is_canonical(bytes in any::<[u8;32]>(),negative in any::<bool>(),n in any::<u32>()) {
            let x=Uint256::from_be_bytes(bytes);
            let compact=x.to_compact(negative);
            let d=Uint256::from_compact(compact);
            prop_assert!(!d.is_overflow);
            prop_assert_eq!(d.is_negative,negative && !x.is_zero());
            prop_assert!(d.target<=x);
            prop_assert_eq!(d.target.to_compact(d.is_negative),compact);
            prop_assert_eq!(parse_nbits_lower_hex8(&format_nbits_lower_hex8(n)).ok(),Some(n));
        }
        #[test]
        fn multiply_divide_identity(limbs in any::<[u64;3]>(),factor in 1u64..=u64::MAX){
            let [a,b,c]=limbs;
            let x=Uint256{limbs:[a,b,c,0]};
            prop_assert_eq!(x.checked_mul_u64(factor).and_then(|p|p.checked_div_u64(factor)),Some(x));
        }
        #[test]
        fn calculated_retargets_are_permitted(span in -1_000_000i64..10_000_000,word in 0x008000u32..=0x7fffff){
            let p=pow();
            let old=0x1700_0000|word;
            let next=calculate_next_work_required(old,0,span,&p)?;
            prop_assert!(permitted_difficulty_transition(2016,old,next,&p)?);
        }
        #[test]
        fn validity_never_recovers(counts in proptest::collection::vec(0u32..=4,0..40)) {
            let rows=evaluate_bip110_windows(&observations(&counts),&deployment())?;
            let mut valid=true;
            for row in rows {
                if row.deployment_state==Bip110DeploymentState::MustSignal && row.signaling_blocks<4 {valid=false;}
                prop_assert_eq!(row.chain_valid_under_bip110,valid);
            }
        }
    }
}
