//! Core domain contracts and configuration-driven primitives for PoW Security Models (`v2`).
//!
//! All simulation parameters load from validated scenario configuration: every production
//! schedule is constructed explicitly from that configuration, there are no production
//! `Default` constructors, and no hard-coded tuning literals exist in this crate.

use core::fmt;

pub mod ablation;
pub mod alignment;
pub mod cadence;
pub mod consensus;
pub mod coupled_nn;
mod coupled_nn_config;
mod coupled_nn_data;
mod coupled_nn_graph;
pub mod dataset;
pub mod dataset_series;
pub mod early_warning;
pub mod engine1;
pub mod engine2;
pub mod engine3;
pub mod engine4;
pub mod engine5;
pub mod hindcast;
pub mod inference;
pub mod legacy_matching;
pub mod legacy_v1;
pub mod orchestrator;
pub mod rng;
pub mod runner;
pub mod scenario;
pub mod scenario_schema;
pub mod scorecard;
pub mod scoring;
pub mod sha256;
pub mod sobol;
pub(crate) mod sobol_direction_numbers;
pub mod stage0;
pub mod wire_json;

/// Returns the exact crate version string embedded at compile time (`PSM-REQ-008`).
#[must_use]
pub const fn crate_version() -> &'static str {
    env!("CARGO_PKG_VERSION")
}

/// Returns the exact Cargo compiler target triple embedded at compile time (`CONCEPT.md` §3.1).
#[must_use]
pub const fn crate_target_triple() -> &'static str {
    env!("POWSEC_TARGET_TRIPLE")
}

/// Cryptographic and build provenance metadata emitted on every Monte Carlo and RQMC Sobol run
/// receipt (`CONCEPT.md` §3.1, `PSM-REQ-008`).
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct RunProvenance {
    /// Unique scenario identifier slug (`scenario_id`).
    pub scenario_id: String,
    /// Exact 64-character lowercase hexadecimal SHA-256 digest of the raw scenario JSON bytes.
    pub config_sha256: String,
    /// Optional 64-character lowercase hexadecimal SHA-256 digest of the governing CLI runtime
    /// policy JSON bytes. Direct in-memory library calls have no policy file and record `None`.
    pub policy_sha256: Option<String>,
    /// Exact 64-character lowercase hexadecimal SHA-256 digest of `scenario.schema.json`.
    pub schema_sha256: String,
    /// Exact scenario contract `schema_version` (`"0.5.0"`).
    pub schema_version: String,
    /// Repository-relative path to the SHA-256-pinned dataset manifest (`data/...json`).
    pub dataset_manifest_path: String,
    /// Exact 64-character lowercase hexadecimal SHA-256 digest of the raw dataset manifest bytes.
    pub dataset_manifest_sha256: String,
    /// 64-character lowercase hexadecimal 256-bit master `ChaCha20` seed (`seed_hex`).
    pub seed_hex: String,
    /// Exact `powsec-core` crate version (`CARGO_PKG_VERSION`).
    pub crate_version: String,
    /// Exact Rust compiler target triple (`POWSEC_TARGET_TRIPLE`).
    pub target_triple: String,
}

impl RunProvenance {
    /// Captures complete `PSM-REQ-008` provenance metadata from a [`scenario::VerifiedScenario`].
    ///
    /// # Examples
    ///
    /// ```no_run
    /// use std::path::Path;
    /// use powsec_core::RunProvenance;
    /// use powsec_core::dataset::DatasetVerificationPolicy;
    /// use powsec_core::scenario::{ScenarioLoaderPolicy, load_verified_scenario_file};
    ///
    /// # fn main() -> Result<(), Box<dyn std::error::Error>> {
    /// let policy = ScenarioLoaderPolicy {
    ///     schema_rel_path: String::from("configuration/scenario.schema.json"),
    ///     dataset_policy: DatasetVerificationPolicy {
    ///         max_json_depth: 32,
    ///         signaling_share_abs_tol: 1.0e-6,
    ///     },
    /// };
    /// let verified = load_verified_scenario_file(
    ///     Path::new("../../.."),
    ///     "configuration/baseline-bitcoin-2026.json",
    ///     &policy,
    /// )?;
    /// let prov = RunProvenance::from_verified_scenario(&verified);
    /// assert_eq!(prov.config_sha256.len(), 64);
    /// assert_eq!(prov.dataset_manifest_sha256.len(), 64);
    /// assert_eq!(prov.policy_sha256, None);
    /// let digest = powsec_core::sha256::sha256_hex(&std::fs::read(
    ///     "../../../configuration/cli-runtime-policy.json",
    /// )?);
    /// let governed = prov.with_policy_sha256(&digest);
    /// assert_eq!(governed.to_wire_json().as_object()?["policy_sha256"].as_str()?, digest);
    /// # Ok(())
    /// # }
    /// ```
    #[must_use]
    pub fn from_verified_scenario(verified: &scenario::VerifiedScenario) -> Self {
        Self {
            scenario_id: verified.config.scenario_id.clone(),
            config_sha256: verified.config_sha256.clone(),
            policy_sha256: None,
            schema_sha256: verified.schema_sha256.clone(),
            schema_version: verified.config.schema_version.clone(),
            dataset_manifest_path: verified.config.simulation.dataset_manifest_path.clone(),
            dataset_manifest_sha256: verified.dataset_manifest.manifest_sha256.clone(),
            seed_hex: verified.config.simulation.seed_hex.clone(),
            crate_version: String::from(crate_version()),
            target_triple: String::from(crate_target_triple()),
        }
    }

    /// Attaches the caller-supplied lowercase SHA-256 digest of the runtime policy file.
    #[must_use]
    pub fn with_policy_sha256(mut self, policy_sha256: impl Into<String>) -> Self {
        self.policy_sha256 = Some(policy_sha256.into());
        self
    }

    /// Encodes this provenance record as a deterministic RFC 8259 JSON object.
    #[must_use]
    pub fn to_wire_json(&self) -> wire_json::WireJsonValue {
        use std::collections::BTreeMap;
        use wire_json::WireJsonValue;
        let mut map = BTreeMap::new();
        map.insert(
            String::from("config_sha256"),
            WireJsonValue::String(self.config_sha256.clone()),
        );
        map.insert(
            String::from("crate_version"),
            WireJsonValue::String(self.crate_version.clone()),
        );
        map.insert(
            String::from("dataset_manifest_path"),
            WireJsonValue::String(self.dataset_manifest_path.clone()),
        );
        map.insert(
            String::from("dataset_manifest_sha256"),
            WireJsonValue::String(self.dataset_manifest_sha256.clone()),
        );
        map.insert(
            String::from("policy_sha256"),
            match &self.policy_sha256 {
                Some(s) => WireJsonValue::String(s.clone()),
                None => WireJsonValue::Null,
            },
        );
        map.insert(
            String::from("scenario_id"),
            WireJsonValue::String(self.scenario_id.clone()),
        );
        map.insert(
            String::from("schema_sha256"),
            WireJsonValue::String(self.schema_sha256.clone()),
        );
        map.insert(
            String::from("schema_version"),
            WireJsonValue::String(self.schema_version.clone()),
        );
        map.insert(
            String::from("seed_hex"),
            WireJsonValue::String(self.seed_hex.clone()),
        );
        map.insert(
            String::from("target_triple"),
            WireJsonValue::String(self.target_triple.clone()),
        );
        WireJsonValue::Object(map)
    }
}

/// Validation and arithmetic errors returned when a scenario configuration or a derived
/// quantity violates domain invariants.
#[non_exhaustive]
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ConfigError {
    /// Block interval target must be finite and strictly positive.
    NonPositiveTargetBlockSeconds,
    /// Difficulty adjustment epoch length in blocks must be strictly positive.
    ZeroEpochBlocks,
    /// Maximum upward retarget clamp must be finite and at least unity (`1.0`).
    InvalidMaxUpwardClamp,
    /// Minimum downward retarget clamp must be finite and lie in `(0.0, 1.0]`.
    InvalidMinDownwardClamp,
    /// Active hashrate fraction must be finite and strictly positive.
    InvalidHashrateFraction,
    /// Realized epoch duration must be finite and strictly positive.
    NonPositiveRealizedEpochSeconds,
    /// A derived epoch duration overflowed finite IEEE-754 `f64` arithmetic.
    ArithmeticOverflow,
    /// A derived positive duration underflowed to zero in IEEE-754 `f64` arithmetic.
    ArithmeticUnderflow,
}

impl fmt::Display for ConfigError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        let message = match self {
            Self::NonPositiveTargetBlockSeconds => {
                "Block interval target must be finite and strictly positive."
            }
            Self::ZeroEpochBlocks => {
                "Difficulty adjustment epoch length in blocks must be strictly positive."
            }
            Self::InvalidMaxUpwardClamp => {
                "Maximum upward retarget clamp must be finite and at least unity (`1.0`)."
            }
            Self::InvalidMinDownwardClamp => {
                "Minimum downward retarget clamp must be finite and lie in `(0.0, 1.0]`."
            }
            Self::InvalidHashrateFraction => {
                "Active hashrate fraction must be finite and strictly positive in `(0.0, +inf)`."
            }
            Self::NonPositiveRealizedEpochSeconds => {
                "Realized epoch duration in seconds must be finite and strictly positive."
            }
            Self::ArithmeticOverflow => {
                "Derived epoch duration overflowed finite IEEE-754 `f64` arithmetic."
            }
            Self::ArithmeticUnderflow => {
                "Derived positive epoch duration underflowed to zero in IEEE-754 `f64` arithmetic."
            }
        };
        f.write_str(message)
    }
}

impl std::error::Error for ConfigError {}

/// Protocol-level difficulty adjustment schedule parameters (`PSM-REQ-001`, `PSM-REQ-004`).
///
/// Production code constructs this record explicitly from validated scenario configuration
/// (`PSM-REQ-002`); there is no `Default` implementation.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct ProtocolScheduleConfig {
    /// Target inter-block interval in seconds (documented Bitcoin baseline: `600.0`).
    pub target_block_seconds: f64,
    /// Number of blocks per difficulty retarget epoch (documented Bitcoin baseline: `2016`).
    pub epoch_blocks: u32,
    /// Upper multiplicative retarget factor per epoch (documented Bitcoin baseline: `4.0`).
    pub max_upward_retarget_factor: f64,
    /// Lower multiplicative retarget factor per epoch (documented Bitcoin baseline: `0.25`).
    pub min_downward_retarget_factor: f64,
}

impl ProtocolScheduleConfig {
    /// Validates that all protocol schedule parameters satisfy physical and consensus bounds.
    ///
    /// # Errors
    ///
    /// Returns `ConfigError::NonPositiveTargetBlockSeconds`, `ConfigError::ZeroEpochBlocks`,
    /// `ConfigError::InvalidMaxUpwardClamp`, or `ConfigError::InvalidMinDownwardClamp` if any
    /// interval, block count, or clamp bound is out of range, and
    /// `ConfigError::ArithmeticOverflow` if the nominal epoch duration
    /// (`target_block_seconds * epoch_blocks`) is not finite.
    pub fn validate(&self) -> Result<(), ConfigError> {
        if !self.target_block_seconds.is_finite() || self.target_block_seconds <= 0.0 {
            return Err(ConfigError::NonPositiveTargetBlockSeconds);
        }
        if self.epoch_blocks == 0 {
            return Err(ConfigError::ZeroEpochBlocks);
        }
        if !self.max_upward_retarget_factor.is_finite() || self.max_upward_retarget_factor < 1.0 {
            return Err(ConfigError::InvalidMaxUpwardClamp);
        }
        if !self.min_downward_retarget_factor.is_finite()
            || self.min_downward_retarget_factor <= 0.0
            || self.min_downward_retarget_factor > 1.0
        {
            return Err(ConfigError::InvalidMinDownwardClamp);
        }
        let nominal = self.target_block_seconds * f64::from(self.epoch_blocks);
        if !nominal.is_finite() {
            return Err(ConfigError::ArithmeticOverflow);
        }
        Ok(())
    }

    /// Computes the nominal epoch duration in seconds when hashrate matches current difficulty.
    ///
    /// The result is finite and strictly positive for any schedule accepted by `validate`.
    ///
    /// # Errors
    ///
    /// Propagates any `ConfigError` from `Self::validate`.
    pub fn nominal_epoch_seconds(&self) -> Result<f64, ConfigError> {
        self.validate()?;
        Ok(self.target_block_seconds * f64::from(self.epoch_blocks))
    }

    /// Computes the dilated epoch duration in seconds when active hashrate drops to or rises
    /// to `active_hashrate_fraction` of the pre-shock equilibrium hashrate prior to retargeting.
    ///
    /// During miner capitulation (`active_hashrate_fraction < 1.0`), the vulnerability window
    /// before difficulty adjusts stretches inversely with surviving hashrate; during hashrate
    /// growth (`active_hashrate_fraction > 1.0`) the window shrinks proportionally.
    ///
    /// # Errors
    ///
    /// Returns `ConfigError::InvalidHashrateFraction` if `active_hashrate_fraction` is not
    /// finite or is non-positive, `ConfigError::ArithmeticOverflow` if the quotient is not
    /// finite, `ConfigError::ArithmeticUnderflow` if a positive epoch duration underflows to
    /// zero, or propagates schedule validation errors.
    pub fn dilated_epoch_seconds(&self, active_hashrate_fraction: f64) -> Result<f64, ConfigError> {
        let nominal = self.nominal_epoch_seconds()?;
        if !active_hashrate_fraction.is_finite() || active_hashrate_fraction <= 0.0 {
            return Err(ConfigError::InvalidHashrateFraction);
        }
        let dilated = nominal / active_hashrate_fraction;
        if !dilated.is_finite() {
            return Err(ConfigError::ArithmeticOverflow);
        }
        if dilated <= 0.0 {
            return Err(ConfigError::ArithmeticUnderflow);
        }
        Ok(dilated)
    }

    /// Computes the clamped multiplicative difficulty adjustment factor at epoch boundary
    /// given the observed `realized_epoch_seconds`.
    ///
    /// # Errors
    ///
    /// Returns `ConfigError::NonPositiveRealizedEpochSeconds` if `realized_epoch_seconds` is
    /// not finite or is non-positive, or propagates schedule validation errors.
    pub fn clamped_retarget_factor(&self, realized_epoch_seconds: f64) -> Result<f64, ConfigError> {
        let nominal = self.nominal_epoch_seconds()?;
        if !realized_epoch_seconds.is_finite() || realized_epoch_seconds <= 0.0 {
            return Err(ConfigError::NonPositiveRealizedEpochSeconds);
        }
        Ok((nominal / realized_epoch_seconds).clamp(
            self.min_downward_retarget_factor,
            self.max_upward_retarget_factor,
        ))
    }
}

#[cfg(test)]
mod tests {
    use super::{ConfigError, ProtocolScheduleConfig};

    pub(super) fn assert_distinct_diagnostics(errors: &[impl std::error::Error]) {
        let mut messages = std::collections::BTreeSet::new();
        for error in errors {
            let message = error.to_string();
            assert!(!message.trim().is_empty(), "empty diagnostic for {error:?}");
            assert!(
                messages.insert(message),
                "duplicate diagnostic for {error:?}"
            );
        }
    }

    /// Test-only Bitcoin baseline schedule; production code has no `Default` constructor.
    fn sample_bitcoin_schedule() -> ProtocolScheduleConfig {
        ProtocolScheduleConfig {
            target_block_seconds: 600.0,
            epoch_blocks: 2016,
            max_upward_retarget_factor: 4.0,
            min_downward_retarget_factor: 0.25,
        }
    }

    fn with(
        cfg: &ProtocolScheduleConfig,
        mutate: impl FnOnce(&mut ProtocolScheduleConfig),
    ) -> ProtocolScheduleConfig {
        let mut out = *cfg;
        mutate(&mut out);
        out
    }

    #[test]
    fn all_error_variants_display_non_empty_messages_without_source() {
        let variants = [
            ConfigError::NonPositiveTargetBlockSeconds,
            ConfigError::ZeroEpochBlocks,
            ConfigError::InvalidMaxUpwardClamp,
            ConfigError::InvalidMinDownwardClamp,
            ConfigError::InvalidHashrateFraction,
            ConfigError::NonPositiveRealizedEpochSeconds,
            ConfigError::ArithmeticOverflow,
            ConfigError::ArithmeticUnderflow,
        ];
        let expected = [
            "Block interval target must be finite and strictly positive.",
            "Difficulty adjustment epoch length in blocks must be strictly positive.",
            "Maximum upward retarget clamp must be finite and at least unity (`1.0`).",
            "Minimum downward retarget clamp must be finite and lie in `(0.0, 1.0]`.",
            "Active hashrate fraction must be finite and strictly positive in `(0.0, +inf)`.",
            "Realized epoch duration in seconds must be finite and strictly positive.",
            "Derived epoch duration overflowed finite IEEE-754 `f64` arithmetic.",
            "Derived positive epoch duration underflowed to zero in IEEE-754 `f64` arithmetic.",
        ];
        for (variant, message) in variants.iter().zip(expected.iter()) {
            assert_eq!(variant.to_string(), *message);
            assert!(!variant.to_string().is_empty());
            let err: &dyn std::error::Error = variant;
            assert!(std::error::Error::source(err).is_none());
        }
    }

    #[test]
    fn sample_bitcoin_schedule_validates_and_computes_nominal_epoch() {
        let cfg = sample_bitcoin_schedule();
        assert_eq!(cfg.validate(), Ok(()));
        assert_eq!(cfg.nominal_epoch_seconds(), Ok(1_209_600.0));
    }

    #[test]
    fn dilated_epoch_seconds_handles_drops_and_rises_in_hashrate() {
        let cfg = sample_bitcoin_schedule();
        // A 50% sudden hashrate drop dilates the 14-day retarget window to 28 days.
        assert_eq!(cfg.dilated_epoch_seconds(0.5), Ok(2_419_200.0));
        // A 2x hashrate rise compresses the window to 7 days.
        assert_eq!(cfg.dilated_epoch_seconds(2.0), Ok(604_800.0));
        // Unit hashrate reproduces the nominal epoch exactly.
        assert_eq!(cfg.dilated_epoch_seconds(1.0), Ok(1_209_600.0));
    }

    #[test]
    fn dilated_epoch_seconds_rejects_non_finite_and_non_positive_fractions() {
        let cfg = sample_bitcoin_schedule();
        for bad in [0.0, -1.0, f64::NEG_INFINITY, f64::NAN] {
            assert_eq!(
                cfg.dilated_epoch_seconds(bad),
                Err(ConfigError::InvalidHashrateFraction),
                "fraction {bad}"
            );
        }
        // Positive infinity is not finite either.
        assert_eq!(
            cfg.dilated_epoch_seconds(f64::INFINITY),
            Err(ConfigError::InvalidHashrateFraction)
        );
    }

    #[test]
    fn dilated_epoch_seconds_reports_overflow_for_tiny_positive_fractions() {
        let cfg = sample_bitcoin_schedule();
        // Subnormal and denormal-range positive inputs are valid but overflow the quotient.
        assert_eq!(
            cfg.dilated_epoch_seconds(f64::from_bits(1)),
            Err(ConfigError::ArithmeticOverflow)
        );
        assert_eq!(
            cfg.dilated_epoch_seconds(1.0e-320),
            Err(ConfigError::ArithmeticOverflow)
        );
    }

    #[test]
    fn retarget_factor_respects_consensus_clamps() {
        let cfg = sample_bitcoin_schedule();
        // 2x slower epoch -> 0.5x difficulty
        assert_eq!(cfg.clamped_retarget_factor(2_419_200.0), Ok(0.5));
        // 10x slower epoch -> clamped at 0.25x
        assert_eq!(cfg.clamped_retarget_factor(12_096_000.0), Ok(0.25));
        // 10x faster epoch -> clamped at 4.0x
        assert_eq!(cfg.clamped_retarget_factor(120_960.0), Ok(4.0));
    }

    #[test]
    fn retarget_factor_hits_both_clamps_exactly() {
        let cfg = sample_bitcoin_schedule();
        assert_eq!(cfg.clamped_retarget_factor(1_209_600.0 / 4.0), Ok(4.0));
        assert_eq!(cfg.clamped_retarget_factor(1_209_600.0 / 0.25), Ok(0.25));
    }

    #[test]
    fn retarget_factor_clamps_tiny_positive_epochs() {
        let cfg = sample_bitcoin_schedule();
        // The nominal epoch is finite, so even subnormal realizations clamp to the upper bound.
        assert_eq!(cfg.clamped_retarget_factor(1.0e-320), Ok(4.0));
        assert_eq!(cfg.clamped_retarget_factor(f64::from_bits(1)), Ok(4.0));
    }

    #[test]
    fn retarget_factor_rejects_non_finite_and_non_positive_realized_epochs() {
        let cfg = sample_bitcoin_schedule();
        for bad in [0.0, -10.0, f64::NAN, f64::INFINITY, f64::NEG_INFINITY] {
            assert_eq!(
                cfg.clamped_retarget_factor(bad),
                Err(ConfigError::NonPositiveRealizedEpochSeconds),
                "realized {bad}"
            );
        }
    }

    #[test]
    fn retarget_factor_propagates_schedule_validation_errors() {
        let cfg = with(&sample_bitcoin_schedule(), |c| c.epoch_blocks = 0);
        assert_eq!(
            cfg.clamped_retarget_factor(1_209_600.0),
            Err(ConfigError::ZeroEpochBlocks)
        );
    }

    #[test]
    fn rejects_invalid_parameters_cleanly() {
        let base = sample_bitcoin_schedule();

        let bad_target = with(&base, |c| c.target_block_seconds = 0.0);
        assert_eq!(
            bad_target.validate(),
            Err(ConfigError::NonPositiveTargetBlockSeconds)
        );

        let bad_blocks = with(&base, |c| c.epoch_blocks = 0);
        assert_eq!(bad_blocks.validate(), Err(ConfigError::ZeroEpochBlocks));

        let bad_up = with(&base, |c| c.max_upward_retarget_factor = 0.9);
        assert_eq!(bad_up.validate(), Err(ConfigError::InvalidMaxUpwardClamp));

        let bad_down = with(&base, |c| c.min_downward_retarget_factor = 1.2);
        assert_eq!(
            bad_down.validate(),
            Err(ConfigError::InvalidMinDownwardClamp)
        );

        let cfg = sample_bitcoin_schedule();
        assert_eq!(
            cfg.dilated_epoch_seconds(0.0),
            Err(ConfigError::InvalidHashrateFraction)
        );
        assert_eq!(
            cfg.clamped_retarget_factor(-10.0),
            Err(ConfigError::NonPositiveRealizedEpochSeconds)
        );
    }

    #[test]
    fn rejects_non_finite_and_negative_field_values() {
        let base = sample_bitcoin_schedule();
        for bad in [f64::NAN, f64::INFINITY, f64::NEG_INFINITY, -1.0] {
            assert_eq!(
                with(&base, |c| c.target_block_seconds = bad).validate(),
                Err(ConfigError::NonPositiveTargetBlockSeconds),
                "target {bad}"
            );
            assert_eq!(
                with(&base, |c| c.max_upward_retarget_factor = bad).validate(),
                Err(ConfigError::InvalidMaxUpwardClamp),
                "max {bad}"
            );
            assert_eq!(
                with(&base, |c| c.min_downward_retarget_factor = bad).validate(),
                Err(ConfigError::InvalidMinDownwardClamp),
                "min {bad}"
            );
        }
        // Boundary values that are valid.
        assert_eq!(
            with(&base, |c| {
                c.max_upward_retarget_factor = 1.0;
                c.min_downward_retarget_factor = 1.0;
            })
            .validate(),
            Ok(())
        );
        // Zero lower clamp is invalid.
        assert_eq!(
            with(&base, |c| c.min_downward_retarget_factor = 0.0).validate(),
            Err(ConfigError::InvalidMinDownwardClamp)
        );
    }

    #[test]
    fn rejects_nominal_epoch_overflow() {
        let cfg = with(&sample_bitcoin_schedule(), |c| {
            c.target_block_seconds = 1.0e308;
            c.epoch_blocks = 2016;
        });
        assert_eq!(cfg.validate(), Err(ConfigError::ArithmeticOverflow));
        assert_eq!(
            cfg.nominal_epoch_seconds(),
            Err(ConfigError::ArithmeticOverflow)
        );
        assert_eq!(
            cfg.dilated_epoch_seconds(0.5),
            Err(ConfigError::ArithmeticOverflow)
        );
        assert_eq!(
            cfg.clamped_retarget_factor(1.0e-320),
            Err(ConfigError::ArithmeticOverflow)
        );
        // The largest u32 epoch with a unit interval stays finite.
        assert_eq!(
            with(&sample_bitcoin_schedule(), |c| c.epoch_blocks = u32::MAX).validate(),
            Ok(())
        );
    }

    #[test]
    fn rejects_dilated_epoch_subnormal_underflow() {
        let cfg = ProtocolScheduleConfig {
            target_block_seconds: f64::from_bits(1),
            epoch_blocks: 1,
            max_upward_retarget_factor: 4.0,
            min_downward_retarget_factor: 0.25,
        };
        assert_eq!(cfg.validate(), Ok(()));
        assert_eq!(
            cfg.dilated_epoch_seconds(2.0),
            Err(ConfigError::ArithmeticUnderflow)
        );
    }

    #[test]
    fn embedded_crate_version_and_target_triple_match_build_contract() {
        assert_eq!(super::crate_version(), env!("CARGO_PKG_VERSION"));
        assert!(super::crate_version().contains('.'));
        assert_eq!(super::crate_target_triple(), env!("POWSEC_TARGET_TRIPLE"));
        assert!(super::crate_target_triple().contains('-'));
    }
}
