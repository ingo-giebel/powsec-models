//! Verify unbroken observation steps for dependence-aware mean-loss inference (`CONCEPT.md` §4.2).
//!
//! Keep the full grid until verification: missing dates, censored open sessions and irregular
//! filing intervals must not silently become lag-one steps. Only explicitly closed sessions
//! may be skipped. Supply the intended window and an independent market calendar or native
//! step identifiers, not row numbers assigned after filtering. Verification cannot detect
//! omitted endpoints or establish whether a declared closure is genuine.
//!
//! Pass the verified series to [`crate::inference::newey_west_cadence_mean_se`] or
//! [`crate::inference::stationary_bootstrap_cadence_mean_se`].

use core::fmt;

/// Parses a strict ASCII `YYYY-MM-DD` in Gregorian years 0001–9999 into days since 1970-01-01.
#[must_use]
pub fn parse_utc_civil_day(date_utc: &str) -> Option<i64> {
    let b = date_utc.as_bytes();
    if b.len() != 10 || b[4] != b'-' || b[7] != b'-' {
        return None;
    }
    let digits = |bytes: &[u8]| {
        bytes.iter().try_fold(0_u32, |value, &byte| {
            byte.is_ascii_digit()
                .then(|| value * 10 + u32::from(byte - b'0'))
        })
    };
    let year = digits(&b[..4])?;
    let month = digits(&b[5..7])?;
    let day = digits(&b[8..])?;
    let leap = (year.is_multiple_of(4) && !year.is_multiple_of(100)) || year.is_multiple_of(400);
    let max_day = match month {
        1 | 3 | 5 | 7 | 8 | 10 | 12 => 31,
        4 | 6 | 9 | 11 => 30,
        2 if leap => 29,
        2 => 28,
        _ => return None,
    };
    if year == 0 || !(1..=max_day).contains(&day) {
        return None;
    }

    // Howard Hinnant's days_from_civil: March starts the year. The shifted year is nonnegative.
    let y = i64::from(year) - i64::from(month <= 2);
    let era = y / 400;
    let yoe = y - era * 400;
    let m = if month > 2 { month - 3 } else { month + 9 };
    let doy = i64::from((153 * m + 2) / 5 + day - 1);
    Some(era * 146097 + yoe * 365 + yoe / 4 - yoe / 100 + doy - 719468)
}

/// The verified lag unit and inclusive input bounds.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum CadenceKind {
    /// One step for every UTC calendar day.
    UtcCalendarDay {
        /// First supplied date.
        start_date_utc: String,
        /// Last supplied date.
        end_date_utc: String,
    },
    /// One step for every open session in a complete daily market calendar.
    ActiveMarketSession {
        /// First calendar date, possibly closed.
        start_date_utc: String,
        /// Last calendar date, possibly closed.
        end_date_utc: String,
        /// Number of supplied days including closures.
        calendar_days: usize,
        /// Number of explicitly closed days.
        inactive_days: usize,
    },
    /// One step per consecutive native index, e.g. a completed retarget epoch.
    OrdinalStep {
        /// First supplied index.
        start_step: u64,
        /// Last supplied index.
        end_step: u64,
    },
}

/// One required UTC day in a daily loss series.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct UtcDailyGridSlot<D> {
    /// UTC date (`YYYY-MM-DD`).
    pub date_utc: D,
    /// Loss or signed loss difference; `None` represents a missing observation.
    pub loss: Option<f64>,
}

/// One calendar day, including closures, in a market-session loss series.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct SessionCalendarSlot<D> {
    /// UTC date (`YYYY-MM-DD`).
    pub date_utc: D,
    /// Scheduled session status, independent of whether the outcome was archived.
    pub session_open: bool,
    /// Loss or signed loss difference, required exactly on open dates.
    pub loss: Option<f64>,
}

/// One required step in a naturally indexed series.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct OrdinalStepSlot {
    /// Original step identifier, not a renumbered sample position.
    pub step_index: u64,
    /// Loss or signed loss difference; `None` represents a missing observation.
    pub loss: Option<f64>,
}

/// First cadence violation, indexed in the original input before any closures are removed.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum CadenceError {
    /// Fewer than two active observations remain after checking every slot.
    TooFewObservations,
    /// Invalid Gregorian UTC date or noncanonical format.
    InvalidUtcDate {
        /// Zero-based slot index.
        index: usize,
    },
    /// Repeated or decreasing date.
    NonIncreasingUtcDate {
        /// Zero-based slot index.
        index: usize,
    },
    /// At least one calendar day is absent.
    CalendarDayGap {
        /// Zero-based index after the gap.
        index: usize,
        /// Number of skipped calendar days.
        missing_days: u64,
    },
    /// Repeated or decreasing ordinal.
    NonIncreasingStep {
        /// Zero-based slot index.
        index: usize,
    },
    /// At least one ordinal step is absent.
    StepGap {
        /// Zero-based index after the gap.
        index: usize,
        /// Number of skipped ordinals.
        missing_steps: u64,
    },
    /// A closed session carries an observation.
    UnexpectedClosedSessionObservation {
        /// Zero-based slot index.
        index: usize,
    },
    /// An explicit daily or ordinal slot lacks a loss.
    MissingGridObservation {
        /// Zero-based slot index.
        index: usize,
    },
    /// An open market session lacks a loss.
    MissingActiveSessionObservation {
        /// Zero-based slot index.
        index: usize,
    },
    /// A supplied loss or difference is not finite.
    NonFiniteLoss {
        /// Zero-based slot index.
        index: usize,
    },
}

impl fmt::Display for CadenceError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::TooFewObservations => {
                f.write_str("cadence requires at least two active observations")
            }
            Self::InvalidUtcDate { index } => write!(f, "invalid UTC date at slot {index}"),
            Self::NonIncreasingUtcDate { index } => {
                write!(f, "non-increasing UTC date at slot {index}")
            }
            Self::CalendarDayGap {
                index,
                missing_days,
            } => write!(
                f,
                "calendar gap before slot {index}: {missing_days} missing days"
            ),
            Self::NonIncreasingStep { index } => write!(f, "non-increasing step at slot {index}"),
            Self::StepGap {
                index,
                missing_steps,
            } => write!(
                f,
                "step gap before slot {index}: {missing_steps} missing steps"
            ),
            Self::UnexpectedClosedSessionObservation { index } => {
                write!(f, "unexpected closed-session observation at slot {index}")
            }
            Self::MissingGridObservation { index } => {
                write!(f, "missing grid observation at slot {index}")
            }
            Self::MissingActiveSessionObservation { index } => {
                write!(f, "missing active-session observation at slot {index}")
            }
            Self::NonFiniteLoss { index } => write!(f, "nonfinite loss at slot {index}"),
        }
    }
}

impl std::error::Error for CadenceError {}

/// Finite losses or paired loss differences in verified step order.
#[derive(Debug, Clone, PartialEq)]
pub struct VerifiedCadenceLosses {
    kind: CadenceKind,
    losses: Vec<f64>,
}

impl VerifiedCadenceLosses {
    /// Lag unit and bounds of the original grid.
    #[must_use]
    pub fn kind(&self) -> &CadenceKind {
        &self.kind
    }

    /// Observations in step order, excluding explicitly inactive days.
    #[must_use]
    pub fn losses(&self) -> &[f64] {
        &self.losses
    }

    /// Number of verified observation steps.
    #[must_use]
    pub fn step_count(&self) -> usize {
        self.losses.len()
    }
}

fn checked_day(date: &str, previous: Option<i64>, index: usize) -> Result<i64, CadenceError> {
    let day = parse_utc_civil_day(date).ok_or(CadenceError::InvalidUtcDate { index })?;
    if let Some(prev) = previous {
        if day <= prev {
            return Err(CadenceError::NonIncreasingUtcDate { index });
        }
        if day > prev + 1 {
            return Err(CadenceError::CalendarDayGap {
                index,
                missing_days: (day - prev - 1) as u64,
            });
        }
    }
    Ok(day)
}

fn required_loss(loss: Option<f64>, index: usize) -> Result<f64, CadenceError> {
    let loss = loss.ok_or(CadenceError::MissingGridObservation { index })?;
    if !loss.is_finite() {
        return Err(CadenceError::NonFiniteLoss { index });
    }
    Ok(loss)
}

/// Verifies one finite loss per consecutive UTC date, including weekends.
///
/// # Errors
/// Returns the first invalid slot, or [`CadenceError::TooFewObservations`] for a short grid.
pub fn verify_utc_daily_cadence<D: AsRef<str>>(
    slots: &[UtcDailyGridSlot<D>],
) -> Result<VerifiedCadenceLosses, CadenceError> {
    let mut previous = None;
    let mut bounds: Option<(&str, &str)> = None;
    let mut losses = Vec::with_capacity(slots.len());
    for (index, slot) in slots.iter().enumerate() {
        let date = slot.date_utc.as_ref();
        previous = Some(checked_day(date, previous, index)?);
        bounds = Some(match bounds {
            Some((first, _)) => (first, date),
            None => (date, date),
        });
        losses.push(required_loss(slot.loss, index)?);
    }
    let Some((start, end)) = bounds.filter(|_| losses.len() >= 2) else {
        return Err(CadenceError::TooFewObservations);
    };
    let kind = CadenceKind::UtcCalendarDay {
        start_date_utc: start.to_owned(),
        end_date_utc: end.to_owned(),
    };
    Ok(VerifiedCadenceLosses { kind, losses })
}

/// Verifies consecutive UTC days and exactly one finite loss per open session.
///
/// # Errors
/// Returns the first invalid slot, or [`CadenceError::TooFewObservations`] for fewer than two open sessions.
pub fn verify_active_session_cadence<D: AsRef<str>>(
    slots: &[SessionCalendarSlot<D>],
) -> Result<VerifiedCadenceLosses, CadenceError> {
    let mut previous = None;
    let mut bounds: Option<(&str, &str)> = None;
    let mut losses = Vec::with_capacity(slots.len());
    for (index, slot) in slots.iter().enumerate() {
        let date = slot.date_utc.as_ref();
        previous = Some(checked_day(date, previous, index)?);
        bounds = Some(match bounds {
            Some((first, _)) => (first, date),
            None => (date, date),
        });
        match (slot.session_open, slot.loss) {
            (false, None) => (),
            (false, Some(_)) => {
                return Err(CadenceError::UnexpectedClosedSessionObservation { index });
            }
            (true, None) => return Err(CadenceError::MissingActiveSessionObservation { index }),
            (true, Some(_)) => losses.push(required_loss(slot.loss, index)?),
        }
    }
    let Some((start, end)) = bounds.filter(|_| losses.len() >= 2) else {
        return Err(CadenceError::TooFewObservations);
    };
    let kind = CadenceKind::ActiveMarketSession {
        start_date_utc: start.to_owned(),
        end_date_utc: end.to_owned(),
        calendar_days: slots.len(),
        inactive_days: slots.len() - losses.len(),
    };
    Ok(VerifiedCadenceLosses { kind, losses })
}

/// Verifies one finite loss per consecutive native step, independent of wall-clock duration.
///
/// # Errors
/// Returns the first invalid slot, or [`CadenceError::TooFewObservations`] for a short grid.
pub fn verify_ordinal_step_cadence(
    slots: &[OrdinalStepSlot],
) -> Result<VerifiedCadenceLosses, CadenceError> {
    let mut losses = Vec::with_capacity(slots.len());
    let mut previous = None;
    for (index, slot) in slots.iter().enumerate() {
        let step = slot.step_index;
        if let Some(prev) = previous {
            if step <= prev {
                return Err(CadenceError::NonIncreasingStep { index });
            }
            if step - prev > 1 {
                return Err(CadenceError::StepGap {
                    index,
                    missing_steps: step - prev - 1,
                });
            }
        }
        previous = Some(step);
        losses.push(required_loss(slot.loss, index)?);
    }
    if losses.len() < 2 {
        return Err(CadenceError::TooFewObservations);
    }
    let kind = CadenceKind::OrdinalStep {
        start_step: slots[0].step_index,
        end_step: slots[slots.len() - 1].step_index,
    };
    Ok(VerifiedCadenceLosses { kind, losses })
}
