//! Core domain contracts and configuration-driven primitives for PoW Security Models (`v2`).
//!
//! All simulation parameters load from validated scenario configuration: every production
//! schedule is constructed explicitly from that configuration, there are no production
//! `Default` constructors, and no hard-coded tuning literals exist in this crate.

use core::fmt;

pub mod dataset;
pub mod engine1;
pub mod engine2;
pub mod engine3;
pub mod engine4;
pub mod engine5;
pub mod orchestrator;
pub mod rng;
pub mod scenario;
pub mod scenario_schema;
pub mod sha256;
pub mod stage0;
pub mod wire_json;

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
}
