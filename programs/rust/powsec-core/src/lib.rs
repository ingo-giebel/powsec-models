//! Core domain contracts and configuration-driven primitives for PoW Security Models (`v2`).
//!
//! All simulation parameters are supplied through explicit configuration records with
//! documented baseline defaults; no tuning constants are hard-coded inside engine routines.

/// Validation errors returned when a scenario configuration violates domain invariants.
#[derive(Debug, Clone, PartialEq)]
pub enum ConfigError {
    /// Block interval target must be strictly positive.
    NonPositiveTargetBlockSeconds,
    /// Difficulty adjustment epoch length in blocks must be strictly positive.
    ZeroEpochBlocks,
    /// Maximum upward retarget clamp must be at least unity (`1.0`).
    InvalidMaxUpwardClamp,
    /// Minimum downward retarget clamp must lie in `(0.0, 1.0]`.
    InvalidMinDownwardClamp,
    /// Surviving hashrate fraction must lie in `(0.0, 1.0]` for finite epoch dilation.
    InvalidHashrateFraction,
}

/// Protocol-level difficulty adjustment schedule parameters (`PSM-REQ-001`, `PSM-REQ-004`).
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

impl Default for ProtocolScheduleConfig {
    fn default() -> Self {
        Self {
            target_block_seconds: 600.0,
            epoch_blocks: 2016,
            max_upward_retarget_factor: 4.0,
            min_downward_retarget_factor: 0.25,
        }
    }
}

impl ProtocolScheduleConfig {
    /// Validates that all protocol schedule parameters satisfy physical and consensus bounds.
    ///
    /// # Errors
    ///
    /// Returns [`ConfigError`] if any interval, block count, or clamp bound is out of range.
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
        Ok(())
    }

    /// Computes the nominal epoch duration in seconds when hashrate matches current difficulty.
    ///
    /// # Errors
    ///
    /// Propagates any [`ConfigError`] from [`Self::validate`].
    pub fn nominal_epoch_seconds(&self) -> Result<f64, ConfigError> {
        self.validate()?;
        Ok(self.target_block_seconds * f64::from(self.epoch_blocks))
    }

    /// Computes the dilated epoch duration in seconds when active hashrate drops or rises to
    /// `active_hashrate_fraction` of the pre-shock equilibrium hashrate prior to retargeting.
    ///
    /// During miner capitulation (`active_hashrate_fraction < 1.0`), the vulnerability window
    /// before difficulty adjusts stretches inversely with surviving hashrate.
    ///
    /// # Errors
    ///
    /// Returns [`ConfigError::InvalidHashrateFraction`] if `active_hashrate_fraction` is not
    /// finite or is non-positive, or propagates schedule validation errors.
    pub fn dilated_epoch_seconds(&self, active_hashrate_fraction: f64) -> Result<f64, ConfigError> {
        let nominal = self.nominal_epoch_seconds()?;
        if !active_hashrate_fraction.is_finite() || active_hashrate_fraction <= 0.0 {
            return Err(ConfigError::InvalidHashrateFraction);
        }
        Ok(nominal / active_hashrate_fraction)
    }

    /// Computes the clamped multiplicative difficulty adjustment factor at epoch boundary
    /// given the observed `realized_epoch_seconds`.
    ///
    /// # Errors
    ///
    /// Returns [`ConfigError::NonPositiveTargetBlockSeconds`] if `realized_epoch_seconds` is
    /// non-positive or non-finite, or propagates schedule validation errors.
    pub fn clamped_retarget_factor(&self, realized_epoch_seconds: f64) -> Result<f64, ConfigError> {
        let nominal = self.nominal_epoch_seconds()?;
        if !realized_epoch_seconds.is_finite() || realized_epoch_seconds <= 0.0 {
            return Err(ConfigError::NonPositiveTargetBlockSeconds);
        }
        let raw_factor = nominal / realized_epoch_seconds;
        Ok(raw_factor.clamp(
            self.min_downward_retarget_factor,
            self.max_upward_retarget_factor,
        ))
    }
}

#[cfg(test)]
mod tests {
    use super::{ConfigError, ProtocolScheduleConfig};

    #[test]
    fn default_bitcoin_schedule_validates_and_computes_dilation() {
        let cfg = ProtocolScheduleConfig::default();
        assert_eq!(cfg.validate(), Ok(()));
        assert_eq!(cfg.nominal_epoch_seconds(), Ok(1_209_600.0));
        // A 50% sudden hashrate drop dilates the 14-day retarget window to 28 days.
        assert_eq!(cfg.dilated_epoch_seconds(0.5), Ok(2_419_200.0));
    }

    #[test]
    fn retarget_factor_respects_consensus_clamps() {
        let cfg = ProtocolScheduleConfig::default();
        // 2x slower epoch -> 0.5x difficulty
        assert_eq!(cfg.clamped_retarget_factor(2_419_200.0), Ok(0.5));
        // 10x slower epoch -> clamped at 0.25x
        assert_eq!(cfg.clamped_retarget_factor(12_096_000.0), Ok(0.25));
        // 10x faster epoch -> clamped at 4.0x
        assert_eq!(cfg.clamped_retarget_factor(120_960.0), Ok(4.0));
    }

    #[test]
    fn rejects_invalid_parameters_cleanly() {
        let bad_target = ProtocolScheduleConfig {
            target_block_seconds: 0.0,
            ..ProtocolScheduleConfig::default()
        };
        assert_eq!(
            bad_target.validate(),
            Err(ConfigError::NonPositiveTargetBlockSeconds)
        );

        let bad_blocks = ProtocolScheduleConfig {
            epoch_blocks: 0,
            ..ProtocolScheduleConfig::default()
        };
        assert_eq!(bad_blocks.validate(), Err(ConfigError::ZeroEpochBlocks));

        let bad_up = ProtocolScheduleConfig {
            max_upward_retarget_factor: 0.9,
            ..ProtocolScheduleConfig::default()
        };
        assert_eq!(bad_up.validate(), Err(ConfigError::InvalidMaxUpwardClamp));

        let bad_down = ProtocolScheduleConfig {
            min_downward_retarget_factor: 1.2,
            ..ProtocolScheduleConfig::default()
        };
        assert_eq!(
            bad_down.validate(),
            Err(ConfigError::InvalidMinDownwardClamp)
        );

        let cfg = ProtocolScheduleConfig::default();
        assert_eq!(
            cfg.dilated_epoch_seconds(0.0),
            Err(ConfigError::InvalidHashrateFraction)
        );
        assert_eq!(
            cfg.clamped_retarget_factor(-10.0),
            Err(ConfigError::NonPositiveTargetBlockSeconds)
        );
    }
}
