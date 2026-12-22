//! Point-in-time empirical daily evaluation series loaders for Tables 1, 2, 3, 4, and 6
//! (`CONCEPT.md` §4.2, `PSM-REQ-002`, `PSM-REQ-008`).
//!
//! Every loader verifies the governing dataset manifest, raw-file byte lengths, SHA-256 digests,
//! closed object schemas, and causal release timestamps before returning typed records with
//! direct [`ReleasedObservation`] projections. No missing observation, closed equity session, or
//! undisclosed daily value is interpolated, forward-filled, or coerced to zero.

use core::fmt;
use std::collections::{BTreeMap, BTreeSet};
use std::path::Path;

use crate::alignment::ReleasedObservation;
use crate::dataset::{
    DatasetError, DatasetTableKind, DatasetVerificationPolicy, MILLIS_PER_SECOND, MinerTicker,
    SECONDS_PER_DAY, as_obj, check_closed_keys, iso_date_epoch_days,
    load_verified_empirical_table_value, map_wire, opt_f64, opt_nonneg_f64, req_arr, req_bool,
    req_f64, req_str, req_u32, require_field, utc_unix_seconds, validate_https_uri,
    validate_iso_date_utc, validate_min_chars_no_newlines, validate_slug_id,
    validate_uppercase_ticker_1_to_6,
};
use crate::wire_json::WireJsonValue;

const TABLE1_ROOT_KEYS: [&str; 8] = [
    "$schema",
    "schema_version",
    "table_id",
    "cutoff_utc",
    "null_policy",
    "methodology_note",
    "epochs",
    "daily_chain_stats",
];

const TABLE1_DAILY_KEYS: [&str; 9] = [
    "date_utc",
    "as_of_utc",
    "blocks_mined",
    "difficulty_close",
    "estimated_active_hashrate_ehs",
    "total_fee_btc",
    "inscription_fee_btc",
    "inscription_fee_share",
    "median_feerate_sat_per_vb",
];

const TABLE2_ROOT_KEYS: [&str; 7] = [
    "$schema",
    "schema_version",
    "table_id",
    "cutoff_utc",
    "null_policy",
    "index_definition",
    "daily_observations",
];

const TABLE2_INDEX_DEF_KEYS: [&str; 5] = [
    "index_id",
    "base_date_utc",
    "base_value",
    "weighting_method",
    "constituents",
];

const TABLE2_CONSTITUENT_KEYS: [&str; 2] = ["ticker", "weight"];

const TABLE2_DAILY_KEYS: [&str; 15] = [
    "date_utc",
    "btc_observation_utc",
    "ai_observation_utc",
    "as_of_utc",
    "btc_open_usd",
    "btc_high_usd",
    "btc_low_usd",
    "btc_close_usd",
    "btc_log_return",
    "btc_spot_adv_usd",
    "btc_trading_halt_flag",
    "ai_market_open",
    "ai_index_close",
    "ai_index_log_return",
    "ai_constituent_count",
];

const TABLE3_ROOT_KEYS: [&str; 8] = [
    "$schema",
    "schema_version",
    "table_id",
    "cutoff_utc",
    "null_policy",
    "filings",
    "calibrated_betas",
    "daily_equity_returns",
];

const TABLE3_BETA_KEYS: [&str; 5] = [
    "ticker",
    "estimation_window_end_utc",
    "as_of_utc",
    "equity_beta_btc",
    "equity_beta_ai",
];

const TABLE3_RETURN_KEYS: [&str; 6] = [
    "date_utc",
    "as_of_utc",
    "ticker",
    "market_open_flag",
    "equity_close_usd",
    "equity_log_return",
];

const TABLE6_ROOT_KEYS: [&str; 8] = [
    "$schema",
    "schema_version",
    "table_id",
    "cutoff_utc",
    "null_policy",
    "filings",
    "index_events",
    "daily_mnav",
];

const TABLE6_INDEX_EVENT_KEYS: [&str; 9] = [
    "entity_id",
    "index_provider",
    "event_type",
    "announcement_utc",
    "effective_utc",
    "as_of_utc",
    "primary_source_uri",
    "threshold_rule",
    "assumed_passive_outflow_usd",
];

const TABLE6_DAILY_MNAV_KEYS: [&str; 9] = [
    "date_utc",
    "as_of_utc",
    "entity_id",
    "equity_market_open",
    "equity_close_usd",
    "diluted_market_cap_usd",
    "gross_mnav_multiple",
    "net_ltv_ratio",
    "disclosed_btc_sales_btc_per_day",
];

// Exact schema contract bounds from `data/public-miners-filings.schema.json`
// (`$defs/calibrated_beta`), not model tuning constants.
const TABLE3_SCHEMA_BETA_MIN: f64 = -5.0;
const TABLE3_SCHEMA_BETA_MAX: f64 = 5.0;

fn normalize_zero(value: f64) -> f64 {
    if value == 0.0 { 0.0 } else { value }
}

fn utc_rfc3339_ms(ts: &str, context: &str, field: &str) -> Result<i64, DatasetError> {
    let secs = utc_unix_seconds(ts).ok_or_else(|| DatasetError::InvalidCausalTimestamp {
        context: String::from(context),
        detail: format!("field `{field}` carries an invalid or leap-second UTC timestamp `{ts}`"),
    })?;
    secs.checked_mul(MILLIS_PER_SECOND)
        .ok_or_else(|| DatasetError::InvalidCausalTimestamp {
            context: String::from(context),
            detail: format!("field `{field}` timestamp `{ts}` overflows millisecond range"),
        })
}

fn utc_day_start_ms(date_utc: &str, context: &str) -> Result<i64, DatasetError> {
    let days = iso_date_epoch_days(date_utc, context)?;
    let day_ms = SECONDS_PER_DAY * MILLIS_PER_SECOND;
    days.checked_mul(day_ms)
        .ok_or_else(|| DatasetError::InvalidCausalTimestamp {
            context: String::from(context),
            detail: format!("UTC date `{date_utc}` overflows millisecond range"),
        })
}

fn opt_u32(
    obj: &BTreeMap<String, WireJsonValue>,
    field: &str,
    context: &str,
) -> Result<Option<u32>, DatasetError> {
    let raw = require_field(obj, field, context)?;
    if raw.is_null() {
        return Ok(None);
    }
    Ok(Some(map_wire(raw.as_u32_exact(), context)?))
}

fn opt_rfc3339_ms(
    obj: &BTreeMap<String, WireJsonValue>,
    field: &str,
    context: &str,
) -> Result<Option<i64>, DatasetError> {
    let raw = require_field(obj, field, context)?;
    if raw.is_null() {
        return Ok(None);
    }
    let ts = map_wire(raw.as_str(), context)?;
    Ok(Some(utc_rfc3339_ms(ts, context, field)?))
}

fn req_nonneg_f64(
    obj: &BTreeMap<String, WireJsonValue>,
    field: &str,
    context: &str,
) -> Result<f64, DatasetError> {
    let val = req_f64(obj, field, context)?;
    if !val.is_finite() || val < 0.0 {
        return Err(DatasetError::SchemaStructure {
            context: String::from(context),
            detail: format!("field `{field}` must be finite and non-negative"),
        });
    }
    Ok(normalize_zero(val))
}

fn req_positive_f64(
    obj: &BTreeMap<String, WireJsonValue>,
    field: &str,
    context: &str,
) -> Result<f64, DatasetError> {
    let val = req_f64(obj, field, context)?;
    if !val.is_finite() || val <= 0.0 {
        return Err(DatasetError::SchemaStructure {
            context: String::from(context),
            detail: format!("field `{field}` must be finite and strictly positive"),
        });
    }
    Ok(val)
}

fn req_unit_f64(
    obj: &BTreeMap<String, WireJsonValue>,
    field: &str,
    context: &str,
) -> Result<f64, DatasetError> {
    let val = req_nonneg_f64(obj, field, context)?;
    if val > 1.0 {
        return Err(DatasetError::SchemaStructure {
            context: String::from(context),
            detail: format!("field `{field}` must lie in [0.0, 1.0]"),
        });
    }
    Ok(val)
}

fn verify_table_header<'a>(
    table: &'a WireJsonValue,
    context: &str,
    expected_kind: DatasetTableKind,
    allowed_keys: &[&str],
) -> Result<(&'a BTreeMap<String, WireJsonValue>, &'a str, i64), DatasetError> {
    let obj = as_obj(table, context)?;
    check_closed_keys(obj, allowed_keys, context)?;
    let schema_str = req_str(obj, "$schema", context)?;
    let actual_kind = DatasetTableKind::from_schema_id(schema_str)?;
    if actual_kind != expected_kind {
        return Err(DatasetError::SchemaStructure {
            context: String::from(context),
            detail: format!(
                "expected table schema for `{}` but found `{schema_str}`",
                expected_kind.expected_schema_version()
            ),
        });
    }
    let actual_ver = req_str(obj, "schema_version", context)?;
    let expected_ver = expected_kind.expected_schema_version();
    if actual_ver != expected_ver {
        return Err(DatasetError::IncompatibleTableSchemaVersion {
            context: String::from(context),
            expected: expected_ver,
            actual: String::from(actual_ver),
        });
    }
    let table_id = req_str(obj, "table_id", context)?;
    validate_slug_id(table_id, context, "table_id")?;
    let null_policy = req_str(obj, "null_policy", context)?;
    validate_min_chars_no_newlines(null_policy, 3, context, "null_policy")?;
    let cutoff_utc = req_str(obj, "cutoff_utc", context)?;
    let cutoff_ms = utc_rfc3339_ms(cutoff_utc, context, "cutoff_utc")?;
    Ok((obj, cutoff_utc, cutoff_ms))
}

fn require_non_empty<'a>(
    obj: &'a BTreeMap<String, WireJsonValue>,
    field: &str,
    context: &str,
) -> Result<&'a [WireJsonValue], DatasetError> {
    let arr = req_arr(obj, field, context)?;
    if arr.is_empty() {
        return Err(DatasetError::SchemaStructure {
            context: String::from(context),
            detail: format!("array field `{field}` must be non-empty"),
        });
    }
    Ok(arr)
}

/// Returns the exact scheduled UTC `HH:MM:SSZ` close suffix for an open New York equity trading
/// session on `date_utc` (`YYYY-MM-DD`) per `data/README.md`:
/// - Regular sessions close at `16:00 America/New_York` (`"20:00:00Z"` in EDT, `"21:00:00Z"` in EST).
/// - Early-close sessions (`July 3`, `December 24`, and the Friday immediately following the fourth
///   Thursday of November) close at `13:00 America/New_York` (`"17:00:00Z"` in EDT, `"18:00:00Z"` in EST).
pub(crate) fn expected_ny_equity_close_utc_hms(
    date_utc: &str,
) -> Result<&'static str, DatasetError> {
    validate_iso_date_utc(date_utc, "NY equity close calendar")?;
    let year = date_utc.get(0..4).unwrap_or("");
    let month: u32 = date_utc
        .get(5..7)
        .and_then(|s| s.parse().ok())
        .ok_or_else(|| DatasetError::InvalidCausalTimestamp {
            context: String::from("NY equity close calendar"),
            detail: format!("invalid month in `{date_utc}`"),
        })?;
    let day: u32 = date_utc
        .get(8..10)
        .and_then(|s| s.parse().ok())
        .ok_or_else(|| DatasetError::InvalidCausalTimestamp {
            context: String::from("NY equity close calendar"),
            detail: format!("invalid day in `{date_utc}`"),
        })?;
    let mar1_days = iso_date_epoch_days(&format!("{year}-03-01"), "NY equity close calendar")?;
    let nov1_days = iso_date_epoch_days(&format!("{year}-11-01"), "NY equity close calendar")?;
    // 1970-01-01 (epoch day 0) was Thursday (4 with Sunday == 0 .. Thursday == 4 .. Saturday == 6).
    let mar1_dow = (mar1_days + 4).rem_euclid(7);
    let nov1_dow = (nov1_days + 4).rem_euclid(7);
    let second_sunday_march = 1 + (7 - mar1_dow).rem_euclid(7) + 7;
    let first_sunday_nov = 1 + (7 - nov1_dow).rem_euclid(7);
    let first_thursday_nov = 1 + (4 - nov1_dow).rem_euclid(7);
    let day_after_thanksgiving = first_thursday_nov + 21 + 1;

    let is_edt = (4..=10).contains(&month)
        || (month == 3 && i64::from(day) >= second_sunday_march)
        || (month == 11 && i64::from(day) < first_sunday_nov);
    let is_early_close = matches!((month, day), (7, 3) | (12, 24))
        || (month == 11 && i64::from(day) == day_after_thanksgiving);

    match (is_edt, is_early_close) {
        (true, false) => Ok("20:00:00Z"),
        (true, true) => Ok("17:00:00Z"),
        (false, false) => Ok("21:00:00Z"),
        (false, true) => Ok("18:00:00Z"),
    }
}

fn check_ny_session_close_clock(
    date_utc: &str,
    ts_utc: &str,
    market_open: bool,
    released_at_ms: i64,
    cutoff_ms: i64,
    context: &str,
    field: &str,
) -> Result<(), DatasetError> {
    if released_at_ms > cutoff_ms {
        return Err(DatasetError::InvalidCausalTimestamp {
            context: String::from(context),
            detail: format!("{field} `{ts_utc}` exceeds table cutoff_utc"),
        });
    }
    if ts_utc.get(0..10) != Some(date_utc) {
        return Err(DatasetError::InvalidCausalTimestamp {
            context: String::from(context),
            detail: format!("{field} `{ts_utc}` must fall on date_utc `{date_utc}`"),
        });
    }
    let hms = ts_utc.get(11..).unwrap_or("");
    if market_open {
        let expected = expected_ny_equity_close_utc_hms(date_utc)?;
        if hms != expected {
            return Err(DatasetError::InvalidCausalTimestamp {
                context: String::from(context),
                detail: format!(
                    "open equity session {field} `{ts_utc}` must match scheduled NY close `{expected}`"
                ),
            });
        }
    } else if hms != "23:59:59Z" {
        return Err(DatasetError::InvalidCausalTimestamp {
            context: String::from(context),
            detail: format!(
                "closed equity session {field} `{ts_utc}` must equal `{date_utc}T23:59:59Z`"
            ),
        });
    }
    Ok(())
}

// ============================================================================
// Table 1: Daily chain statistics
// ============================================================================

/// One verified UTC daily on-chain consensus and fee summary from Table 1
/// (`data/btc-consensus-epochs-*.json`, `CONCEPT.md` §4.2).
#[derive(Debug, Clone, PartialEq)]
pub struct DailyChainStatRecord {
    /// UTC calendar date (`YYYY-MM-DD`).
    pub date_utc: String,
    /// Point-in-time availability timestamp (`as_of_utc`) in UTC Unix milliseconds.
    pub released_at_ms: i64,
    /// Count of blocks mined on `date_utc`.
    pub blocks_mined: u32,
    /// Active consensus difficulty at close of `date_utc` (`>= 1.0`).
    pub difficulty_close: f64,
    /// Estimated daily active hashrate in `EH/s`, or `None` when `blocks_mined == 0`.
    pub estimated_active_hashrate_ehs: Option<f64>,
    /// Total transaction fees mined on `date_utc` in BTC (`>= 0.0`).
    pub total_fee_btc: f64,
    /// Estimated inscription fees on `date_utc` in BTC (`0.0 <= inscription_fee_btc <= total_fee_btc`).
    pub inscription_fee_btc: f64,
    /// Daily inscription fee share in `[0.0, 1.0]`, or `None` when `total_fee_btc == 0.0`.
    pub inscription_fee_share: Option<f64>,
    /// Median block feerate in `sat/vB`, or `None` when `blocks_mined == 0`.
    pub median_feerate_sat_per_vb: Option<f64>,
}

impl DailyChainStatRecord {
    /// Projects closing difficulty into a release-gated [`ReleasedObservation`] keyed by `date_utc`.
    #[must_use]
    pub fn released_difficulty_close_observation(&self) -> ReleasedObservation<String> {
        ReleasedObservation {
            key: self.date_utc.clone(),
            released_at_ms: self.released_at_ms,
            value: Some(self.difficulty_close),
        }
    }

    /// Projects estimated daily active hashrate (`EH/s`) into a release-gated
    /// [`ReleasedObservation`] keyed by `date_utc`, preserving `None` on zero-block days.
    #[must_use]
    pub fn released_active_hashrate_ehs_observation(&self) -> ReleasedObservation<String> {
        ReleasedObservation {
            key: self.date_utc.clone(),
            released_at_ms: self.released_at_ms,
            value: self.estimated_active_hashrate_ehs,
        }
    }

    /// Projects daily inscription fee share (`[0, 1]`) into a release-gated
    /// [`ReleasedObservation`] keyed by `date_utc`, preserving `None` on zero-fee days.
    #[must_use]
    pub fn released_inscription_fee_share_observation(&self) -> ReleasedObservation<String> {
        ReleasedObservation {
            key: self.date_utc.clone(),
            released_at_ms: self.released_at_ms,
            value: self.inscription_fee_share,
        }
    }

    /// Projects daily median feerate (`sat/vB`) into a release-gated
    /// [`ReleasedObservation`] keyed by `date_utc`, preserving `None` on zero-block days.
    #[must_use]
    pub fn released_median_feerate_sat_per_vb_observation(&self) -> ReleasedObservation<String> {
        ReleasedObservation {
            key: self.date_utc.clone(),
            released_at_ms: self.released_at_ms,
            value: self.median_feerate_sat_per_vb,
        }
    }
}

/// Loads and verifies daily on-chain statistics from the sole Table 1 snapshot in an empirical
/// manifest (`CONCEPT.md` §4.2, `PSM-REQ-008`).
///
/// # Errors
///
/// Returns [`DatasetError`] on manifest/pin errors, missing or duplicate Table 1 sources,
/// closed-object or timestamp violations, non-ascending dates, invalid fee or difficulty bounds,
/// or zero-block/zero-fee nullability violations.
pub fn load_verified_daily_chain_stats(
    repo_root: &Path,
    manifest_rel_path: &str,
    policy: &DatasetVerificationPolicy,
) -> Result<Vec<DailyChainStatRecord>, DatasetError> {
    let (source_path, table) = load_verified_empirical_table_value(
        repo_root,
        manifest_rel_path,
        policy,
        DatasetTableKind::BtcConsensusEpochs,
        "Table 1",
    )?;
    parse_daily_chain_stats(&table, &source_path)
}

pub(crate) fn parse_daily_chain_stats(
    table: &WireJsonValue,
    context: &str,
) -> Result<Vec<DailyChainStatRecord>, DatasetError> {
    let (obj, cutoff_utc, cutoff_ms) = verify_table_header(
        table,
        context,
        DatasetTableKind::BtcConsensusEpochs,
        &TABLE1_ROOT_KEYS,
    )?;
    let methodology_note = req_str(obj, "methodology_note", context)?;
    validate_min_chars_no_newlines(methodology_note, 3, context, "methodology_note")?;
    let _epochs = require_non_empty(obj, "epochs", context)?;
    let rows = require_non_empty(obj, "daily_chain_stats", context)?;

    let mut out = Vec::with_capacity(rows.len());
    let mut prev_day_ms: Option<i64> = None;
    let cutoff_day = cutoff_utc.get(0..10).unwrap_or("");

    for (idx, row_val) in rows.iter().enumerate() {
        let row_ctx = format!("{context}:daily_chain_stats[{idx}]");
        let row = as_obj(row_val, &row_ctx)?;
        check_closed_keys(row, &TABLE1_DAILY_KEYS, &row_ctx)?;

        let date_utc = req_str(row, "date_utc", &row_ctx)?;
        let day_start_ms = utc_day_start_ms(date_utc, &row_ctx)?;
        if let Some(prev) = prev_day_ms
            && day_start_ms <= prev
        {
            return Err(DatasetError::InvalidCausalTimestamp {
                context: row_ctx,
                detail: format!(
                    "daily_chain_stats date_utc `{date_utc}` is not strictly ascending"
                ),
            });
        }
        prev_day_ms = Some(day_start_ms);

        let as_of_utc = req_str(row, "as_of_utc", &row_ctx)?;
        let released_at_ms = utc_rfc3339_ms(as_of_utc, &row_ctx, "as_of_utc")?;
        let expected_eod = format!("{date_utc}T23:59:59Z");
        let matches_eod = as_of_utc == expected_eod;
        let matches_cutoff_day = date_utc == cutoff_day && as_of_utc == cutoff_utc;
        if released_at_ms > cutoff_ms || (!matches_eod && !matches_cutoff_day) {
            return Err(DatasetError::InvalidCausalTimestamp {
                context: row_ctx,
                detail: format!(
                    "daily_chain_stats as_of_utc `{as_of_utc}` must equal `{expected_eod}` (or cutoff_utc on the cutoff day) and not exceed cutoff_utc"
                ),
            });
        }

        let blocks_mined = req_u32(row, "blocks_mined", &row_ctx)?;
        let difficulty_close = req_f64(row, "difficulty_close", &row_ctx)?;
        if !difficulty_close.is_finite() || difficulty_close < 1.0 {
            return Err(DatasetError::SchemaStructure {
                context: row_ctx,
                detail: String::from("difficulty_close must be finite and >= 1.0"),
            });
        }

        let estimated_active_hashrate_ehs =
            opt_f64(row, "estimated_active_hashrate_ehs", &row_ctx)?;
        let total_fee_btc = req_nonneg_f64(row, "total_fee_btc", &row_ctx)?;
        let inscription_fee_btc = req_nonneg_f64(row, "inscription_fee_btc", &row_ctx)?;
        if inscription_fee_btc > total_fee_btc {
            return Err(DatasetError::CrossRecordInvariant {
                context: row_ctx,
                detail: format!(
                    "inscription_fee_btc ({inscription_fee_btc}) exceeds total_fee_btc ({total_fee_btc})"
                ),
            });
        }
        let inscription_fee_share = opt_f64(row, "inscription_fee_share", &row_ctx)?;
        let median_feerate_sat_per_vb = opt_nonneg_f64(row, "median_feerate_sat_per_vb", &row_ctx)?;

        if blocks_mined == 0 {
            if estimated_active_hashrate_ehs.is_some()
                || median_feerate_sat_per_vb.is_some()
                || total_fee_btc != 0.0
            {
                return Err(DatasetError::CrossRecordInvariant {
                    context: row_ctx,
                    detail: String::from(
                        "zero-block day must have null active hashrate, null median feerate, and total_fee_btc == 0.0",
                    ),
                });
            }
        } else {
            let Some(hr) = estimated_active_hashrate_ehs else {
                return Err(DatasetError::CrossRecordInvariant {
                    context: row_ctx,
                    detail: String::from(
                        "positive-block day requires non-null estimated_active_hashrate_ehs",
                    ),
                });
            };
            if hr <= 0.0 {
                return Err(DatasetError::SchemaStructure {
                    context: row_ctx,
                    detail: String::from("estimated_active_hashrate_ehs must be strictly positive"),
                });
            }
            if median_feerate_sat_per_vb.is_none() {
                return Err(DatasetError::CrossRecordInvariant {
                    context: row_ctx,
                    detail: String::from(
                        "positive-block day requires non-null median_feerate_sat_per_vb",
                    ),
                });
            }
        }

        if total_fee_btc == 0.0 {
            if inscription_fee_share.is_some() {
                return Err(DatasetError::CrossRecordInvariant {
                    context: row_ctx,
                    detail: String::from("zero-fee day must have null inscription_fee_share"),
                });
            }
        } else {
            let Some(share) = inscription_fee_share else {
                return Err(DatasetError::CrossRecordInvariant {
                    context: row_ctx,
                    detail: String::from(
                        "positive-fee day requires non-null inscription_fee_share",
                    ),
                });
            };
            if !(0.0..=1.0).contains(&share) {
                return Err(DatasetError::SchemaStructure {
                    context: row_ctx,
                    detail: String::from("inscription_fee_share must lie in [0.0, 1.0]"),
                });
            }
        }

        out.push(DailyChainStatRecord {
            date_utc: String::from(date_utc),
            released_at_ms,
            blocks_mined,
            difficulty_close,
            estimated_active_hashrate_ehs,
            total_fee_btc,
            inscription_fee_btc,
            inscription_fee_share,
            median_feerate_sat_per_vb,
        });
    }

    Ok(out)
}

// ============================================================================
// Table 2: Daily BTC spot and AI/HPC index
// ============================================================================

/// One constituent equity entry in the Table 2 AI/HPC benchmark index definition.
#[derive(Debug, Clone, PartialEq)]
pub struct AiIndexConstituent {
    /// Uppercase ASCII exchange ticker symbol.
    pub ticker: String,
    /// Fixed positive basket weight in `(0.0, 1.0]`.
    pub weight: f64,
}

/// Pinned benchmark basket specification carried by Table 2 snapshots.
#[derive(Debug, Clone, PartialEq)]
pub struct AiHpcIndexDefinition {
    /// Unique AI/HPC index identifier slug.
    pub index_id: String,
    /// Index normalization base date (`YYYY-MM-DD`).
    pub base_date_utc: String,
    /// Strictly positive index base level at `base_date_utc`.
    pub base_value: f64,
    /// Documented basket weighting method without CR/LF.
    pub weighting_method: String,
    /// Non-empty list of unique uppercase constituent tickers and weights.
    pub constituents: Vec<AiIndexConstituent>,
}

/// One verified daily BTC spot bar and AI/HPC equity benchmark record from Table 2
/// (`data/btc-spot-and-ai-index-daily-*.json`, `CONCEPT.md` §4.2).
#[derive(Debug, Clone, PartialEq)]
pub struct BtcSpotAndAiIndexRecord {
    /// UTC calendar date (`YYYY-MM-DD`).
    pub date_utc: String,
    /// End-of-day UTC timestamp (`YYYY-MM-DDT23:59:59Z`) in UTC Unix milliseconds.
    pub btc_observation_ms: i64,
    /// US equity session close timestamp in UTC Unix milliseconds, or `None` when closed.
    pub ai_observation_ms: Option<i64>,
    /// Point-in-time availability timestamp (`as_of_utc`) in UTC Unix milliseconds.
    pub released_at_ms: i64,
    /// BTC/USD spot open price (`> 0.0`).
    pub btc_open_usd: f64,
    /// BTC/USD spot high price (`> 0.0`).
    pub btc_high_usd: f64,
    /// BTC/USD spot low price (`> 0.0`).
    pub btc_low_usd: f64,
    /// BTC/USD spot close price at `23:59:59Z` (`> 0.0`).
    pub btc_close_usd: f64,
    /// Daily BTC log return `ln(P_t / P_{t-1})`, or `None` on initial observation date.
    pub btc_log_return: Option<f64>,
    /// Consolidated 24-hour BTC spot trading volume in USD (`>= 0.0`).
    pub btc_spot_adv_usd: f64,
    /// Whether reference pricing experienced a feed or venue halt.
    pub btc_trading_halt_flag: bool,
    /// Whether NYSE/NASDAQ equity markets traded on `date_utc`.
    pub ai_market_open: bool,
    /// Closing level of the AI/HPC benchmark index (`Some(> 0.0)` iff `ai_market_open`).
    pub ai_index_close: Option<f64>,
    /// Session log return of the AI/HPC benchmark index, or `None` when closed or on base session.
    pub ai_index_log_return: Option<f64>,
    /// Count of priced AI/HPC constituents (`Some(>= 1)` iff `ai_market_open`).
    pub ai_constituent_count: Option<u32>,
}

impl BtcSpotAndAiIndexRecord {
    /// Projects BTC/USD spot close into a release-gated [`ReleasedObservation`] keyed by `date_utc`.
    #[must_use]
    pub fn released_btc_close_usd_observation(&self) -> ReleasedObservation<String> {
        ReleasedObservation {
            key: self.date_utc.clone(),
            released_at_ms: self.released_at_ms,
            value: Some(self.btc_close_usd),
        }
    }

    /// Projects daily BTC spot log return into a release-gated [`ReleasedObservation`] keyed by
    /// `date_utc`, preserving `None` on the initial date.
    #[must_use]
    pub fn released_btc_log_return_observation(&self) -> ReleasedObservation<String> {
        ReleasedObservation {
            key: self.date_utc.clone(),
            released_at_ms: self.released_at_ms,
            value: self.btc_log_return,
        }
    }

    /// Projects AI/HPC benchmark close into a release-gated [`ReleasedObservation`] keyed by
    /// `date_utc`, preserving `None` on closed equity sessions.
    #[must_use]
    pub fn released_ai_index_close_observation(&self) -> ReleasedObservation<String> {
        ReleasedObservation {
            key: self.date_utc.clone(),
            released_at_ms: self.released_at_ms,
            value: self.ai_index_close,
        }
    }

    /// Projects AI/HPC benchmark log return into a release-gated [`ReleasedObservation`] keyed by
    /// `date_utc`, preserving `None` on closed equity sessions and base session.
    #[must_use]
    pub fn released_ai_index_log_return_observation(&self) -> ReleasedObservation<String> {
        ReleasedObservation {
            key: self.date_utc.clone(),
            released_at_ms: self.released_at_ms,
            value: self.ai_index_log_return,
        }
    }
}

/// Verified Table 2 index definition paired with its strictly ascending daily observations.
#[derive(Debug, Clone, PartialEq)]
pub struct VerifiedBtcSpotAndAiIndexDaily {
    /// Verified benchmark basket specification.
    pub index_definition: AiHpcIndexDefinition,
    /// Ordered daily BTC spot and AI/HPC index observations.
    pub daily_observations: Vec<BtcSpotAndAiIndexRecord>,
}

/// Loads and verifies daily BTC spot bars and AI/HPC benchmark index observations from the sole
/// Table 2 snapshot in an empirical manifest (`CONCEPT.md` §4.2, `PSM-REQ-008`).
///
/// # Errors
///
/// Returns [`DatasetError`] on manifest/pin errors, missing or duplicate Table 2 sources,
/// invalid index definition or constituent symbols/weights, non-ascending dates, non-EOD BTC
/// timestamps, OHLC inconsistencies, or market-open/closed nullability violations.
pub fn load_verified_btc_spot_and_ai_index_daily(
    repo_root: &Path,
    manifest_rel_path: &str,
    policy: &DatasetVerificationPolicy,
) -> Result<VerifiedBtcSpotAndAiIndexDaily, DatasetError> {
    let (source_path, table) = load_verified_empirical_table_value(
        repo_root,
        manifest_rel_path,
        policy,
        DatasetTableKind::BtcSpotAndAiIndexDaily,
        "Table 2",
    )?;
    parse_btc_spot_and_ai_index_daily(&table, &source_path)
}

pub(crate) fn parse_btc_spot_and_ai_index_daily(
    table: &WireJsonValue,
    context: &str,
) -> Result<VerifiedBtcSpotAndAiIndexDaily, DatasetError> {
    let (obj, _cutoff_utc, cutoff_ms) = verify_table_header(
        table,
        context,
        DatasetTableKind::BtcSpotAndAiIndexDaily,
        &TABLE2_ROOT_KEYS,
    )?;

    let def_ctx = format!("{context}:index_definition");
    let def_obj = as_obj(require_field(obj, "index_definition", context)?, &def_ctx)?;
    check_closed_keys(def_obj, &TABLE2_INDEX_DEF_KEYS, &def_ctx)?;
    let index_id = req_str(def_obj, "index_id", &def_ctx)?;
    validate_slug_id(index_id, &def_ctx, "index_id")?;
    let base_date_utc = req_str(def_obj, "base_date_utc", &def_ctx)?;
    validate_iso_date_utc(base_date_utc, &def_ctx)?;
    let base_value = req_positive_f64(def_obj, "base_value", &def_ctx)?;
    let weighting_method = req_str(def_obj, "weighting_method", &def_ctx)?;
    validate_min_chars_no_newlines(weighting_method, 3, &def_ctx, "weighting_method")?;

    let raw_constituents = require_non_empty(def_obj, "constituents", &def_ctx)?;
    let mut constituents = Vec::with_capacity(raw_constituents.len());
    let mut seen_tickers = BTreeSet::new();
    for (idx, item) in raw_constituents.iter().enumerate() {
        let c_ctx = format!("{def_ctx}:constituents[{idx}]");
        let c_obj = as_obj(item, &c_ctx)?;
        check_closed_keys(c_obj, &TABLE2_CONSTITUENT_KEYS, &c_ctx)?;
        let ticker = req_str(c_obj, "ticker", &c_ctx)?;
        validate_uppercase_ticker_1_to_6(ticker, &c_ctx, "ticker")?;
        if !seen_tickers.insert(ticker) {
            return Err(DatasetError::CrossRecordInvariant {
                context: c_ctx,
                detail: format!("duplicate index constituent ticker `{ticker}`"),
            });
        }
        let weight = req_unit_f64(c_obj, "weight", &c_ctx)?;
        if weight <= 0.0 {
            return Err(DatasetError::SchemaStructure {
                context: c_ctx,
                detail: String::from("constituent weight must be strictly positive"),
            });
        }
        constituents.push(AiIndexConstituent {
            ticker: String::from(ticker),
            weight,
        });
    }

    let index_definition = AiHpcIndexDefinition {
        index_id: String::from(index_id),
        base_date_utc: String::from(base_date_utc),
        base_value,
        weighting_method: String::from(weighting_method),
        constituents,
    };

    let rows = require_non_empty(obj, "daily_observations", context)?;
    let mut daily_observations = Vec::with_capacity(rows.len());
    let mut prev_day_ms: Option<i64> = None;

    for (idx, row_val) in rows.iter().enumerate() {
        let row_ctx = format!("{context}:daily_observations[{idx}]");
        let row = as_obj(row_val, &row_ctx)?;
        check_closed_keys(row, &TABLE2_DAILY_KEYS, &row_ctx)?;

        let date_utc = req_str(row, "date_utc", &row_ctx)?;
        let day_start_ms = utc_day_start_ms(date_utc, &row_ctx)?;
        if let Some(prev) = prev_day_ms
            && day_start_ms <= prev
        {
            return Err(DatasetError::InvalidCausalTimestamp {
                context: row_ctx,
                detail: format!(
                    "daily_observations date_utc `{date_utc}` is not strictly ascending"
                ),
            });
        }
        prev_day_ms = Some(day_start_ms);

        let expected_btc_obs = format!("{date_utc}T23:59:59Z");
        let btc_obs_utc = req_str(row, "btc_observation_utc", &row_ctx)?;
        if btc_obs_utc != expected_btc_obs {
            return Err(DatasetError::InvalidCausalTimestamp {
                context: row_ctx,
                detail: format!(
                    "btc_observation_utc `{btc_obs_utc}` must equal `{expected_btc_obs}`"
                ),
            });
        }
        let btc_observation_ms = utc_rfc3339_ms(btc_obs_utc, &row_ctx, "btc_observation_utc")?;

        let as_of_utc = req_str(row, "as_of_utc", &row_ctx)?;
        let released_at_ms = utc_rfc3339_ms(as_of_utc, &row_ctx, "as_of_utc")?;
        if as_of_utc != btc_obs_utc || released_at_ms > cutoff_ms {
            return Err(DatasetError::InvalidCausalTimestamp {
                context: row_ctx,
                detail: format!(
                    "as_of_utc `{as_of_utc}` must equal btc_observation_utc `{btc_obs_utc}` and not exceed cutoff_utc"
                ),
            });
        }

        let btc_open_usd = req_positive_f64(row, "btc_open_usd", &row_ctx)?;
        let btc_high_usd = req_positive_f64(row, "btc_high_usd", &row_ctx)?;
        let btc_low_usd = req_positive_f64(row, "btc_low_usd", &row_ctx)?;
        let btc_close_usd = req_positive_f64(row, "btc_close_usd", &row_ctx)?;
        if btc_low_usd > btc_open_usd
            || btc_open_usd > btc_high_usd
            || btc_low_usd > btc_close_usd
            || btc_close_usd > btc_high_usd
        {
            return Err(DatasetError::CrossRecordInvariant {
                context: row_ctx,
                detail: String::from(
                    "BTC OHLC bars must satisfy low <= open <= high and low <= close <= high",
                ),
            });
        }

        let btc_log_return = opt_f64(row, "btc_log_return", &row_ctx)?;
        let btc_spot_adv_usd = req_nonneg_f64(row, "btc_spot_adv_usd", &row_ctx)?;
        let btc_trading_halt_flag = req_bool(row, "btc_trading_halt_flag", &row_ctx)?;
        let ai_market_open = req_bool(row, "ai_market_open", &row_ctx)?;

        let ai_obs_raw = require_field(row, "ai_observation_utc", &row_ctx)?;
        let (ai_obs_str, ai_observation_ms) = if ai_obs_raw.is_null() {
            (None, None)
        } else {
            let ts = map_wire(ai_obs_raw.as_str(), &row_ctx)?;
            (
                Some(ts),
                Some(utc_rfc3339_ms(ts, &row_ctx, "ai_observation_utc")?),
            )
        };
        let ai_index_close = opt_f64(row, "ai_index_close", &row_ctx)?;
        let ai_index_log_return = opt_f64(row, "ai_index_log_return", &row_ctx)?;
        let ai_constituent_count = opt_u32(row, "ai_constituent_count", &row_ctx)?;

        if ai_market_open {
            let Some(ai_str) = ai_obs_str else {
                return Err(DatasetError::CrossRecordInvariant {
                    context: row_ctx,
                    detail: String::from("open AI session requires non-null ai_observation_utc"),
                });
            };
            if ai_str.get(0..10) != Some(date_utc) {
                return Err(DatasetError::InvalidCausalTimestamp {
                    context: row_ctx,
                    detail: format!(
                        "ai_observation_utc `{ai_str}` must fall on date_utc `{date_utc}`"
                    ),
                });
            }
            let expected_hms = expected_ny_equity_close_utc_hms(date_utc)?;
            let ai_hms = ai_str.get(11..).unwrap_or("");
            // The same-date NY close is always before the required 23:59:59Z BTC release.
            if ai_hms != expected_hms {
                return Err(DatasetError::InvalidCausalTimestamp {
                    context: row_ctx,
                    detail: format!(
                        "ai_observation_utc `{ai_str}` must match scheduled NY close `{expected_hms}` and satisfy ai_observation_utc <= as_of_utc"
                    ),
                });
            }
            let Some(close) = ai_index_close else {
                return Err(DatasetError::CrossRecordInvariant {
                    context: row_ctx,
                    detail: String::from("open AI session requires non-null ai_index_close"),
                });
            };
            if close <= 0.0 {
                return Err(DatasetError::SchemaStructure {
                    context: row_ctx,
                    detail: String::from("ai_index_close must be strictly positive"),
                });
            }
            let Some(count) = ai_constituent_count else {
                return Err(DatasetError::CrossRecordInvariant {
                    context: row_ctx,
                    detail: String::from("open AI session requires non-null ai_constituent_count"),
                });
            };
            if count == 0 {
                return Err(DatasetError::SchemaStructure {
                    context: row_ctx,
                    detail: String::from("ai_constituent_count must be >= 1 on open sessions"),
                });
            }
        } else if ai_observation_ms.is_some()
            || ai_index_close.is_some()
            || ai_index_log_return.is_some()
            || ai_constituent_count.is_some()
        {
            return Err(DatasetError::CrossRecordInvariant {
                context: row_ctx,
                detail: String::from(
                    "closed AI session must have null ai_observation_utc, ai_index_close, ai_index_log_return, and ai_constituent_count",
                ),
            });
        }

        daily_observations.push(BtcSpotAndAiIndexRecord {
            date_utc: String::from(date_utc),
            btc_observation_ms,
            ai_observation_ms,
            released_at_ms,
            btc_open_usd,
            btc_high_usd,
            btc_low_usd,
            btc_close_usd,
            btc_log_return,
            btc_spot_adv_usd,
            btc_trading_halt_flag,
            ai_market_open,
            ai_index_close,
            ai_index_log_return,
            ai_constituent_count,
        });
    }

    Ok(VerifiedBtcSpotAndAiIndexDaily {
        index_definition,
        daily_observations,
    })
}

// ============================================================================
// Table 3: Calibrated betas & daily miner equity returns
// ============================================================================

/// Bivariate OLS sensitivity pair estimated for one public miner ticker in Table 3.
#[derive(Debug, Clone, PartialEq)]
pub struct MinerCalibratedBeta {
    /// Canonical listed-miner ticker symbol.
    pub ticker: MinerTicker,
    /// Inclusive end timestamp of the OLS estimation window in UTC Unix milliseconds.
    pub estimation_window_end_ms: i64,
    /// Point-in-time availability timestamp (`as_of_utc`) in UTC Unix milliseconds.
    pub released_at_ms: i64,
    /// Finite sensitivity to daily BTC spot log returns.
    pub equity_beta_btc: f64,
    /// Finite sensitivity to daily AI/HPC benchmark log returns.
    pub equity_beta_ai: f64,
}

/// Exact observation identity for a Table 3 daily public miner equity return row.
#[derive(Debug, Clone, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub struct MinerEquityDailyKey {
    /// UTC calendar date (`YYYY-MM-DD`).
    pub date_utc: String,
    /// Canonical listed-miner ticker symbol.
    pub ticker: MinerTicker,
}

/// One verified daily public miner equity close and session log return from Table 3
/// (`data/public-miners-filings-*.json`, `CONCEPT.md` §4.2).
#[derive(Debug, Clone, PartialEq)]
pub struct MinerDailyEquityReturnRecord {
    /// Observation identity `(date_utc, ticker)`.
    pub key: MinerEquityDailyKey,
    /// Point-in-time equity close availability timestamp (`as_of_utc`) in UTC Unix milliseconds.
    pub released_at_ms: i64,
    /// Whether the issuer traded on an active exchange session on `key.date_utc`.
    pub market_open_flag: bool,
    /// Split-adjusted closing share price in USD (`Some(> 0.0)` iff `market_open_flag`).
    pub equity_close_usd: Option<f64>,
    /// Trading-session log return, or `None` when closed or on initial listing session.
    pub equity_log_return: Option<f64>,
}

impl MinerDailyEquityReturnRecord {
    /// Projects split-adjusted equity close (`USD`) into a release-gated
    /// [`ReleasedObservation`] keyed by `(date_utc, ticker)`.
    #[must_use]
    pub fn released_equity_close_usd_observation(
        &self,
    ) -> ReleasedObservation<MinerEquityDailyKey> {
        ReleasedObservation {
            key: self.key.clone(),
            released_at_ms: self.released_at_ms,
            value: self.equity_close_usd,
        }
    }

    /// Projects daily equity log return into a release-gated [`ReleasedObservation`] keyed by
    /// `(date_utc, ticker)`, preserving `None` on closed or initial listing sessions.
    #[must_use]
    pub fn released_equity_log_return_observation(
        &self,
    ) -> ReleasedObservation<MinerEquityDailyKey> {
        ReleasedObservation {
            key: self.key.clone(),
            released_at_ms: self.released_at_ms,
            value: self.equity_log_return,
        }
    }
}

/// Verified Table 3 calibrated equity betas paired with daily miner equity return rows.
#[derive(Debug, Clone, PartialEq)]
pub struct VerifiedPublicMinerEquitySeries {
    /// Unique per-ticker bivariate OLS beta estimates.
    pub calibrated_betas: Vec<MinerCalibratedBeta>,
    /// Non-decreasing daily equity return panel with unique `(date_utc, ticker)` keys.
    pub daily_equity_returns: Vec<MinerDailyEquityReturnRecord>,
}

/// Loads and verifies calibrated miner betas and daily equity returns from the sole Table 3
/// snapshot in an empirical manifest (`CONCEPT.md` §4.2, `PSM-REQ-008`).
///
/// # Errors
///
/// Returns [`DatasetError`] on manifest/pin errors, missing or duplicate Table 3 sources,
/// empty arrays, unknown tickers, duplicate beta tickers or daily keys, chronology errors,
/// non-finite values, or open/closed market nullability violations.
pub fn load_verified_public_miner_equity_series(
    repo_root: &Path,
    manifest_rel_path: &str,
    policy: &DatasetVerificationPolicy,
) -> Result<VerifiedPublicMinerEquitySeries, DatasetError> {
    let (source_path, table) = load_verified_empirical_table_value(
        repo_root,
        manifest_rel_path,
        policy,
        DatasetTableKind::PublicMinersFilings,
        "Table 3",
    )?;
    parse_public_miner_equity_series(&table, &source_path)
}

fn parse_miner_ticker(raw: &str, context: &str) -> Result<MinerTicker, DatasetError> {
    MinerTicker::parse(raw).ok_or_else(|| DatasetError::SchemaStructure {
        context: String::from(context),
        detail: format!("unknown Table 3 miner ticker `{raw}`"),
    })
}

pub(crate) fn parse_public_miner_equity_series(
    table: &WireJsonValue,
    context: &str,
) -> Result<VerifiedPublicMinerEquitySeries, DatasetError> {
    let (obj, _cutoff_utc, cutoff_ms) = verify_table_header(
        table,
        context,
        DatasetTableKind::PublicMinersFilings,
        &TABLE3_ROOT_KEYS,
    )?;
    let _filings = require_non_empty(obj, "filings", context)?;
    let raw_betas = require_non_empty(obj, "calibrated_betas", context)?;
    let raw_returns = require_non_empty(obj, "daily_equity_returns", context)?;

    let mut calibrated_betas = Vec::with_capacity(raw_betas.len());
    let mut seen_beta_tickers = BTreeSet::new();
    for (idx, item) in raw_betas.iter().enumerate() {
        let b_ctx = format!("{context}:calibrated_betas[{idx}]");
        let row = as_obj(item, &b_ctx)?;
        check_closed_keys(row, &TABLE3_BETA_KEYS, &b_ctx)?;
        let ticker = parse_miner_ticker(req_str(row, "ticker", &b_ctx)?, &b_ctx)?;
        if !seen_beta_tickers.insert(ticker) {
            return Err(DatasetError::CrossRecordInvariant {
                context: b_ctx,
                detail: format!("duplicate calibrated_betas entry for ticker `{ticker}`"),
            });
        }
        let est_end_utc = req_str(row, "estimation_window_end_utc", &b_ctx)?;
        let estimation_window_end_ms =
            utc_rfc3339_ms(est_end_utc, &b_ctx, "estimation_window_end_utc")?;
        let as_of_utc = req_str(row, "as_of_utc", &b_ctx)?;
        let released_at_ms = utc_rfc3339_ms(as_of_utc, &b_ctx, "as_of_utc")?;
        if estimation_window_end_ms > released_at_ms || released_at_ms > cutoff_ms {
            return Err(DatasetError::InvalidCausalTimestamp {
                context: b_ctx,
                detail: String::from(
                    "calibrated_betas must satisfy estimation_window_end_utc <= as_of_utc <= cutoff_utc",
                ),
            });
        }
        let equity_beta_btc = normalize_zero(req_f64(row, "equity_beta_btc", &b_ctx)?);
        if !(TABLE3_SCHEMA_BETA_MIN..=TABLE3_SCHEMA_BETA_MAX).contains(&equity_beta_btc) {
            return Err(DatasetError::SchemaStructure {
                context: b_ctx,
                detail: format!(
                    "equity_beta_btc ({equity_beta_btc}) must lie in [{TABLE3_SCHEMA_BETA_MIN}, {TABLE3_SCHEMA_BETA_MAX}]"
                ),
            });
        }
        let equity_beta_ai = normalize_zero(req_f64(row, "equity_beta_ai", &b_ctx)?);
        if !(TABLE3_SCHEMA_BETA_MIN..=TABLE3_SCHEMA_BETA_MAX).contains(&equity_beta_ai) {
            return Err(DatasetError::SchemaStructure {
                context: b_ctx,
                detail: format!(
                    "equity_beta_ai ({equity_beta_ai}) must lie in [{TABLE3_SCHEMA_BETA_MIN}, {TABLE3_SCHEMA_BETA_MAX}]"
                ),
            });
        }
        calibrated_betas.push(MinerCalibratedBeta {
            ticker,
            estimation_window_end_ms,
            released_at_ms,
            equity_beta_btc,
            equity_beta_ai,
        });
    }

    let mut daily_equity_returns = Vec::with_capacity(raw_returns.len());
    let mut prev_day_ms: Option<i64> = None;
    let mut seen_keys = BTreeSet::new();
    for (idx, item) in raw_returns.iter().enumerate() {
        let r_ctx = format!("{context}:daily_equity_returns[{idx}]");
        let row = as_obj(item, &r_ctx)?;
        check_closed_keys(row, &TABLE3_RETURN_KEYS, &r_ctx)?;
        let date_utc = req_str(row, "date_utc", &r_ctx)?;
        let day_start_ms = utc_day_start_ms(date_utc, &r_ctx)?;
        if let Some(prev) = prev_day_ms
            && day_start_ms < prev
        {
            return Err(DatasetError::InvalidCausalTimestamp {
                context: r_ctx,
                detail: format!("daily_equity_returns date_utc `{date_utc}` decreases"),
            });
        }
        prev_day_ms = Some(day_start_ms);

        let as_of_utc = req_str(row, "as_of_utc", &r_ctx)?;
        let released_at_ms = utc_rfc3339_ms(as_of_utc, &r_ctx, "as_of_utc")?;

        let ticker = parse_miner_ticker(req_str(row, "ticker", &r_ctx)?, &r_ctx)?;
        let key = MinerEquityDailyKey {
            date_utc: String::from(date_utc),
            ticker,
        };
        if !seen_keys.insert(key.clone()) {
            return Err(DatasetError::CrossRecordInvariant {
                context: r_ctx,
                detail: format!("duplicate daily_equity_returns key (`{date_utc}`, `{ticker}`)"),
            });
        }

        let market_open_flag = req_bool(row, "market_open_flag", &r_ctx)?;
        check_ny_session_close_clock(
            date_utc,
            as_of_utc,
            market_open_flag,
            released_at_ms,
            cutoff_ms,
            &r_ctx,
            "as_of_utc",
        )?;
        let equity_close_usd = opt_f64(row, "equity_close_usd", &r_ctx)?;
        let equity_log_return = opt_f64(row, "equity_log_return", &r_ctx)?;
        if market_open_flag {
            let Some(close) = equity_close_usd else {
                return Err(DatasetError::CrossRecordInvariant {
                    context: r_ctx,
                    detail: String::from("open market session requires non-null equity_close_usd"),
                });
            };
            if close <= 0.0 {
                return Err(DatasetError::SchemaStructure {
                    context: r_ctx,
                    detail: String::from("equity_close_usd must be strictly positive"),
                });
            }
        } else if equity_close_usd.is_some() || equity_log_return.is_some() {
            return Err(DatasetError::CrossRecordInvariant {
                context: r_ctx,
                detail: String::from(
                    "closed market session must have null equity_close_usd and equity_log_return",
                ),
            });
        }

        daily_equity_returns.push(MinerDailyEquityReturnRecord {
            key,
            released_at_ms,
            market_open_flag,
            equity_close_usd,
            equity_log_return,
        });
    }

    Ok(VerifiedPublicMinerEquitySeries {
        calibrated_betas,
        daily_equity_returns,
    })
}

// ============================================================================
// Table 4: Daily pool concentration snapshots & template capability evidence
// ============================================================================

/// Miner-template protocol enum declared by `data/mining-pools-and-bip110.schema.json`.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub enum TemplateCapabilityProtocol {
    /// DATUM decentralized template protocol (`"datum"`).
    Datum,
    /// Stratum V2 Job Declaration protocol (`"stratum-v2-jd"`).
    StratumV2Jd,
}

impl TemplateCapabilityProtocol {
    /// Parses a schema wire string into its canonical [`TemplateCapabilityProtocol`].
    ///
    /// # Errors
    ///
    /// Returns [`DatasetError::SchemaStructure`] for any string other than `"datum"` or
    /// `"stratum-v2-jd"`.
    pub fn from_wire_str(raw: &str, context: &str) -> Result<Self, DatasetError> {
        match raw {
            "datum" => Ok(Self::Datum),
            "stratum-v2-jd" => Ok(Self::StratumV2Jd),
            other => Err(DatasetError::SchemaStructure {
                context: String::from(context),
                detail: format!(
                    "unsupported capability protocol `{other}` (expected `datum` or `stratum-v2-jd`)"
                ),
            }),
        }
    }

    /// Returns the exact schema wire string (`"datum"` or `"stratum-v2-jd"`).
    #[must_use]
    pub const fn as_str(self) -> &'static str {
        match self {
            Self::Datum => "datum",
            Self::StratumV2Jd => "stratum-v2-jd",
        }
    }
}

impl fmt::Display for TemplateCapabilityProtocol {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(self.as_str())
    }
}

/// Dated primary-source evidence authorizing a pool's non-null `template_protocol` citation.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct TemplateCapabilitySource {
    /// Pool identifier covered by the evidence.
    pub pool_id: String,
    /// Documented miner-template protocol.
    pub protocol: TemplateCapabilityProtocol,
    /// Evidence publication timestamp in UTC Unix milliseconds.
    pub source_published_ms: i64,
    /// First complete eligible UTC date (`YYYY-MM-DD`).
    pub eligible_from_date_utc: String,
    /// Primary-source `https://` URI.
    pub source_uri: String,
}

/// One pool's attributed daily block count, share, and optional template capability citation.
#[derive(Debug, Clone, PartialEq)]
pub struct PoolShareRecord {
    /// Unique pool identifier within the day's snapshot.
    pub pool_id: String,
    /// Beneficial entity identifier.
    pub beneficial_entity_id: String,
    /// Whether this entry represents the residual unknown/unattributed bucket.
    pub is_residual_bucket: bool,
    /// Attributed blocks mined on the snapshot day.
    pub blocks_mined: u32,
    /// Rounded pool block share in `[0.0, 1.0]`.
    pub pool_block_share: f64,
    /// Eligible documented template protocol, or `None` when none applies.
    pub template_protocol: Option<TemplateCapabilityProtocol>,
}

/// One verified daily mining pool concentration snapshot from Table 4
/// (`data/mining-pools-and-bip110-*.json`, `CONCEPT.md` §4.2).
#[derive(Debug, Clone, PartialEq)]
pub struct DailyPoolSnapshotRecord {
    /// UTC calendar date (`YYYY-MM-DD`).
    pub date_utc: String,
    /// Causal running-maximum header timestamp (`as_of_utc`) in UTC Unix milliseconds.
    pub released_at_ms: i64,
    /// Inclusive first block height in the day's causal partition.
    pub block_height_start: u32,
    /// Inclusive last block height in the day's causal partition.
    pub block_height_end: u32,
    /// Total blocks mined in the day's causal partition (`>= 1`).
    pub total_blocks: u32,
    /// Non-empty list of unique pool share entries summing to `total_blocks`.
    pub pools: Vec<PoolShareRecord>,
    /// Lower-bound beneficial-entity HHI in `[0.0, 1.0]`.
    pub hhi_entity_lower_bound: f64,
    /// Disjoint upper-bound beneficial-entity HHI in `[lower, upper]`.
    pub hhi_entity_upper_bound_disjoint: f64,
    /// Upper-bound beneficial-entity HHI in `[upper_disjoint, 1.0]`.
    pub hhi_entity_upper_bound: f64,
    /// Minimum count of named beneficial entities exceeding 50%, or `None` if `no_entity_majority`.
    pub entity_nakamoto_coefficient_51: Option<u32>,
    /// True iff named non-residual beneficial entities hold at most 50% of daily blocks.
    pub no_entity_majority: bool,
}

impl DailyPoolSnapshotRecord {
    /// Projects lower-bound entity HHI into a release-gated [`ReleasedObservation`] keyed by
    /// `date_utc`.
    #[must_use]
    pub fn released_hhi_lower_bound_observation(&self) -> ReleasedObservation<String> {
        ReleasedObservation {
            key: self.date_utc.clone(),
            released_at_ms: self.released_at_ms,
            value: Some(self.hhi_entity_lower_bound),
        }
    }

    /// Projects disjoint upper-bound entity HHI into a release-gated [`ReleasedObservation`] keyed
    /// by `date_utc`.
    #[must_use]
    pub fn released_hhi_upper_bound_disjoint_observation(&self) -> ReleasedObservation<String> {
        ReleasedObservation {
            key: self.date_utc.clone(),
            released_at_ms: self.released_at_ms,
            value: Some(self.hhi_entity_upper_bound_disjoint),
        }
    }

    /// Projects upper-bound entity HHI into a release-gated [`ReleasedObservation`] keyed by
    /// `date_utc`.
    #[must_use]
    pub fn released_hhi_upper_bound_observation(&self) -> ReleasedObservation<String> {
        ReleasedObservation {
            key: self.date_utc.clone(),
            released_at_ms: self.released_at_ms,
            value: Some(self.hhi_entity_upper_bound),
        }
    }

    /// Projects the 51% entity Nakamoto coefficient into a release-gated [`ReleasedObservation`]
    /// keyed by `date_utc`, preserving `None` when no named entity majority exists.
    #[must_use]
    pub fn released_nakamoto_coefficient_51_observation(&self) -> ReleasedObservation<String> {
        ReleasedObservation {
            key: self.date_utc.clone(),
            released_at_ms: self.released_at_ms,
            value: self.entity_nakamoto_coefficient_51.map(f64::from),
        }
    }
}

/// Verified Table 4 template capability evidence paired with daily pool concentration snapshots.
#[derive(Debug, Clone, PartialEq)]
pub struct VerifiedDailyPoolSnapshots {
    /// Dated primary-source template protocol capability records.
    pub template_capability_evidence: Vec<TemplateCapabilitySource>,
    /// Strictly ascending, height-contiguous daily pool snapshots.
    pub daily_pool_snapshots: Vec<DailyPoolSnapshotRecord>,
}

/// Loads and verifies template capability evidence and daily pool concentration snapshots from
/// the sole Table 4 snapshot in an empirical manifest (`CONCEPT.md` §4.2, `PSM-REQ-008`).
///
/// # Errors
///
/// Returns [`DatasetError`] on manifest/pin errors, missing or duplicate Table 4 sources,
/// cross-record Table 4 invariant violations, non-ascending dates, non-contiguous block height
/// ranges, duplicate daily `pool_id` entries, out-of-order HHI bounds, or majority/Nakamoto
/// consistency violations.
pub fn load_verified_daily_pool_snapshots(
    repo_root: &Path,
    manifest_rel_path: &str,
    policy: &DatasetVerificationPolicy,
) -> Result<VerifiedDailyPoolSnapshots, DatasetError> {
    let (source_path, table) = load_verified_empirical_table_value(
        repo_root,
        manifest_rel_path,
        policy,
        DatasetTableKind::MiningPoolsAndBip110,
        "Table 4",
    )?;
    // `load_verified_empirical_table_value` already executed `verify_dataset_table_value`
    // (including `verify_table4_cross_record_invariants`), so extract typed records directly.
    let obj = as_obj(&table, &source_path)?;
    extract_verified_daily_pool_snapshots(obj, &source_path)
}

#[cfg(test)]
pub(crate) fn parse_daily_pool_snapshots(
    table: &WireJsonValue,
    context: &str,
    policy: &DatasetVerificationPolicy,
) -> Result<VerifiedDailyPoolSnapshots, DatasetError> {
    policy.validate()?;
    let obj = as_obj(table, context)?;
    let schema_str = req_str(obj, "$schema", context)?;
    let actual_kind = DatasetTableKind::from_schema_id(schema_str)?;
    if actual_kind != DatasetTableKind::MiningPoolsAndBip110 {
        return Err(DatasetError::SchemaStructure {
            context: String::from(context),
            detail: format!("expected Table 4 schema, found `{schema_str}`"),
        });
    }
    let actual_ver = req_str(obj, "schema_version", context)?;
    let expected_ver = DatasetTableKind::MiningPoolsAndBip110.expected_schema_version();
    if actual_ver != expected_ver {
        return Err(DatasetError::IncompatibleTableSchemaVersion {
            context: String::from(context),
            expected: expected_ver,
            actual: String::from(actual_ver),
        });
    }
    let table_id = req_str(obj, "table_id", context)?;
    validate_slug_id(table_id, context, "table_id")?;
    let cutoff_utc = req_str(obj, "cutoff_utc", context)?;
    crate::dataset::verify_table4_cross_record_invariants(obj, context, cutoff_utc, policy)?;
    extract_verified_daily_pool_snapshots(obj, context)
}

fn extract_verified_daily_pool_snapshots(
    obj: &BTreeMap<String, WireJsonValue>,
    context: &str,
) -> Result<VerifiedDailyPoolSnapshots, DatasetError> {
    let ev_arr = req_arr(obj, "template_capability_evidence", context)?;
    let mut template_capability_evidence = Vec::with_capacity(ev_arr.len());
    for (idx, item) in ev_arr.iter().enumerate() {
        let ev_ctx = format!("{context}:template_capability_evidence[{idx}]");
        let ev = as_obj(item, &ev_ctx)?;
        let pool_id = req_str(ev, "pool_id", &ev_ctx)?;
        let protocol =
            TemplateCapabilityProtocol::from_wire_str(req_str(ev, "protocol", &ev_ctx)?, &ev_ctx)?;
        let source_published_ms = utc_rfc3339_ms(
            req_str(ev, "source_published_utc", &ev_ctx)?,
            &ev_ctx,
            "source_published_utc",
        )?;
        let eligible_from_date_utc = req_str(ev, "eligible_from_date_utc", &ev_ctx)?;
        let source_uri = req_str(ev, "source_uri", &ev_ctx)?;
        template_capability_evidence.push(TemplateCapabilitySource {
            pool_id: String::from(pool_id),
            protocol,
            source_published_ms,
            eligible_from_date_utc: String::from(eligible_from_date_utc),
            source_uri: String::from(source_uri),
        });
    }

    let days_arr = require_non_empty(obj, "daily_pool_snapshots", context)?;
    let mut daily_pool_snapshots = Vec::with_capacity(days_arr.len());
    let mut prev_day_ms: Option<i64> = None;
    let mut prev_end_height: Option<u32> = None;

    for (day_idx, day_val) in days_arr.iter().enumerate() {
        let day_ctx = format!("{context}:daily_pool_snapshots[{day_idx}]");
        let day = as_obj(day_val, &day_ctx)?;

        let date_utc = req_str(day, "date_utc", &day_ctx)?;
        let day_start_ms = utc_day_start_ms(date_utc, &day_ctx)?;
        if let Some(prev) = prev_day_ms
            && day_start_ms <= prev
        {
            return Err(DatasetError::InvalidCausalTimestamp {
                context: day_ctx,
                detail: format!(
                    "daily_pool_snapshots date_utc `{date_utc}` is not strictly ascending"
                ),
            });
        }
        prev_day_ms = Some(day_start_ms);

        let as_of_utc = req_str(day, "as_of_utc", &day_ctx)?;
        let released_at_ms = utc_rfc3339_ms(as_of_utc, &day_ctx, "as_of_utc")?;

        let block_height_start = req_u32(day, "block_height_start", &day_ctx)?;
        let block_height_end = req_u32(day, "block_height_end", &day_ctx)?;
        let total_blocks = req_u32(day, "total_blocks", &day_ctx)?;
        if total_blocks == 0 || block_height_end < block_height_start {
            return Err(DatasetError::CrossRecordInvariant {
                context: day_ctx,
                detail: String::from(
                    "daily snapshot requires total_blocks >= 1 and block_height_end >= block_height_start",
                ),
            });
        }
        let span_blocks = u64::from(block_height_end) - u64::from(block_height_start) + 1;
        if span_blocks != u64::from(total_blocks) {
            return Err(DatasetError::CrossRecordInvariant {
                context: day_ctx,
                detail: format!(
                    "block height span ({span_blocks}) disagrees with total_blocks ({total_blocks})"
                ),
            });
        }
        if let Some(prev_end) = prev_end_height {
            let expected_start =
                prev_end
                    .checked_add(1)
                    .ok_or_else(|| DatasetError::CrossRecordInvariant {
                        context: day_ctx.clone(),
                        detail: String::from("previous block_height_end overflowed u32"),
                    })?;
            if block_height_start != expected_start {
                return Err(DatasetError::CrossRecordInvariant {
                    context: day_ctx,
                    detail: format!(
                        "block_height_start ({block_height_start}) is not contiguous with previous end ({prev_end})"
                    ),
                });
            }
        }
        prev_end_height = Some(block_height_end);

        let pools_arr = require_non_empty(day, "pools", &day_ctx)?;
        let mut pools = Vec::with_capacity(pools_arr.len());
        let mut seen_pools = BTreeSet::new();
        for (p_idx, p_val) in pools_arr.iter().enumerate() {
            let p_ctx = format!("{day_ctx}:pools[{p_idx}]");
            let pool = as_obj(p_val, &p_ctx)?;
            let pool_id = req_str(pool, "pool_id", &p_ctx)?;
            if !seen_pools.insert(pool_id) {
                return Err(DatasetError::CrossRecordInvariant {
                    context: p_ctx,
                    detail: format!("duplicate pool_id `{pool_id}` on `{date_utc}`"),
                });
            }
            let beneficial_entity_id = req_str(pool, "beneficial_entity_id", &p_ctx)?;
            let is_residual_bucket = req_bool(pool, "is_residual_bucket", &p_ctx)?;
            let blocks_mined = req_u32(pool, "blocks_mined", &p_ctx)?;
            let pool_block_share = req_unit_f64(pool, "pool_block_share", &p_ctx)?;
            let proto_val = require_field(pool, "template_protocol", &p_ctx)?;
            let template_protocol = if proto_val.is_null() {
                None
            } else {
                Some(TemplateCapabilityProtocol::from_wire_str(
                    map_wire(proto_val.as_str(), &p_ctx)?,
                    &p_ctx,
                )?)
            };
            pools.push(PoolShareRecord {
                pool_id: String::from(pool_id),
                beneficial_entity_id: String::from(beneficial_entity_id),
                is_residual_bucket,
                blocks_mined,
                pool_block_share,
                template_protocol,
            });
        }

        let hhi_entity_lower_bound = req_unit_f64(day, "hhi_entity_lower_bound", &day_ctx)?;
        let hhi_entity_upper_bound_disjoint =
            req_unit_f64(day, "hhi_entity_upper_bound_disjoint", &day_ctx)?;
        let hhi_entity_upper_bound = req_unit_f64(day, "hhi_entity_upper_bound", &day_ctx)?;
        if hhi_entity_lower_bound > hhi_entity_upper_bound_disjoint
            || hhi_entity_upper_bound_disjoint > hhi_entity_upper_bound
        {
            return Err(DatasetError::CrossRecordInvariant {
                context: day_ctx,
                detail: String::from(
                    "HHI bounds must satisfy lower <= upper_disjoint <= upper <= 1.0",
                ),
            });
        }

        let entity_nakamoto_coefficient_51 =
            opt_u32(day, "entity_nakamoto_coefficient_51", &day_ctx)?;
        let no_entity_majority = req_bool(day, "no_entity_majority", &day_ctx)?;
        if no_entity_majority {
            if entity_nakamoto_coefficient_51.is_some() {
                return Err(DatasetError::CrossRecordInvariant {
                    context: day_ctx,
                    detail: String::from(
                        "no_entity_majority == true requires null entity_nakamoto_coefficient_51",
                    ),
                });
            }
        } else {
            match entity_nakamoto_coefficient_51 {
                Some(nc) if nc >= 1 => {}
                _ => {
                    return Err(DatasetError::CrossRecordInvariant {
                        context: day_ctx,
                        detail: String::from(
                            "no_entity_majority == false requires entity_nakamoto_coefficient_51 >= 1",
                        ),
                    });
                }
            }
        }

        daily_pool_snapshots.push(DailyPoolSnapshotRecord {
            date_utc: String::from(date_utc),
            released_at_ms,
            block_height_start,
            block_height_end,
            total_blocks,
            pools,
            hhi_entity_lower_bound,
            hhi_entity_upper_bound_disjoint,
            hhi_entity_upper_bound,
            entity_nakamoto_coefficient_51,
            no_entity_majority,
        });
    }

    Ok(VerifiedDailyPoolSnapshots {
        template_capability_evidence,
        daily_pool_snapshots,
    })
}

// ============================================================================
// Table 6: Corporate treasury index events & daily mNAV
// ============================================================================

/// One verified equity index eligibility or rebalance event from Table 6.
#[derive(Debug, Clone, PartialEq)]
pub struct TreasuryIndexEvent {
    /// Target corporate BTC treasury entity slug.
    pub entity_id: String,
    /// Equity index provider identifier.
    pub index_provider: String,
    /// Index review or rebalance event classification.
    pub event_type: String,
    /// Primary notice publication instant in UTC Unix milliseconds.
    pub announcement_ms: i64,
    /// Approved effective boundary in UTC Unix milliseconds, or `None` when not approved.
    pub effective_ms: Option<i64>,
    /// Point-in-time availability timestamp (`as_of_utc == announcement_utc`) in UTC Unix ms.
    pub released_at_ms: i64,
    /// Primary-source `https://` notice URI without whitespace.
    pub primary_source_uri: String,
    /// Concise summary of the index eligibility or threshold rule.
    pub threshold_rule: String,
    /// Optional modeled passive outflow scenario input in USD (`>= 0.0`).
    pub assumed_passive_outflow_usd: Option<f64>,
}

/// Exact observation identity for a Table 6 daily corporate treasury mNAV record.
#[derive(Debug, Clone, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub struct CorporateTreasuryDailyKey {
    /// Corporate BTC treasury entity slug.
    pub entity_id: String,
    /// UTC calendar date (`YYYY-MM-DD`).
    pub date_utc: String,
}

/// One verified daily corporate treasury mNAV and leverage observation from Table 6
/// (`data/corporate-treasuries-mnav-*.json`, `CONCEPT.md` §4.2).
#[derive(Debug, Clone, PartialEq)]
pub struct CorporateTreasuryDailyMnavRecord {
    /// Observation identity `(entity_id, date_utc)`.
    pub key: CorporateTreasuryDailyKey,
    /// Point-in-time valuation availability timestamp (`as_of_utc`) in UTC Unix milliseconds.
    pub released_at_ms: i64,
    /// Whether US equity markets traded on `key.date_utc`.
    pub equity_market_open: bool,
    /// Closing share price in USD (`Some(> 0.0)` iff `equity_market_open`).
    pub equity_close_usd: Option<f64>,
    /// Diluted equity market cap in USD (`Some(> 0.0)` iff `equity_market_open`).
    pub diluted_market_cap_usd: Option<f64>,
    /// Gross mNAV multiple (`Some(> 0.0)` on open sessions when holdings > 0, else `None`).
    pub gross_mnav_multiple: Option<f64>,
    /// Nonnegative net LTV ratio, or `None` when BTC holdings are zero.
    pub net_ltv_ratio: Option<f64>,
    /// Verified date-specific BTC sale outcome in `BTC/day`, or `None` when unavailable.
    pub disclosed_btc_sales_btc_per_day: Option<f64>,
}

impl CorporateTreasuryDailyMnavRecord {
    /// Projects gross mNAV multiple into a release-gated [`ReleasedObservation`] keyed by
    /// `(entity_id, date_utc)`.
    #[must_use]
    pub fn released_gross_mnav_observation(
        &self,
    ) -> ReleasedObservation<CorporateTreasuryDailyKey> {
        ReleasedObservation {
            key: self.key.clone(),
            released_at_ms: self.released_at_ms,
            value: self.gross_mnav_multiple,
        }
    }

    /// Projects net LTV ratio into a release-gated [`ReleasedObservation`] keyed by
    /// `(entity_id, date_utc)`.
    #[must_use]
    pub fn released_net_ltv_observation(&self) -> ReleasedObservation<CorporateTreasuryDailyKey> {
        ReleasedObservation {
            key: self.key.clone(),
            released_at_ms: self.released_at_ms,
            value: self.net_ltv_ratio,
        }
    }

    /// Projects verified date-specific BTC sales (`BTC/day`) into a release-gated
    /// [`ReleasedObservation`] keyed by `(entity_id, date_utc)`.
    #[must_use]
    pub fn released_daily_btc_sales_observation(
        &self,
    ) -> ReleasedObservation<CorporateTreasuryDailyKey> {
        ReleasedObservation {
            key: self.key.clone(),
            released_at_ms: self.released_at_ms,
            value: self.disclosed_btc_sales_btc_per_day,
        }
    }
}

/// Verified Table 6 index events paired with daily corporate treasury mNAV observations.
#[derive(Debug, Clone, PartialEq)]
pub struct VerifiedCorporateTreasuryDailyMnav {
    /// Verified equity index eligibility and rebalance events.
    pub index_events: Vec<TreasuryIndexEvent>,
    /// Strictly ascending per-entity daily mNAV records.
    pub daily_mnav: Vec<CorporateTreasuryDailyMnavRecord>,
}

/// Loads and verifies equity index events and daily corporate treasury mNAV series from the sole
/// Table 6 snapshot in an empirical manifest (`CONCEPT.md` §4.2, `PSM-REQ-008`).
///
/// # Errors
///
/// Returns [`DatasetError`] on manifest/pin errors, missing or duplicate Table 6 sources,
/// empty `filings` or `daily_mnav`, invalid index-event URIs or timestamps, non-ascending dates
/// per entity, or equity-open/closed nullability and positivity violations.
pub fn load_verified_corporate_treasury_daily_mnav(
    repo_root: &Path,
    manifest_rel_path: &str,
    policy: &DatasetVerificationPolicy,
) -> Result<VerifiedCorporateTreasuryDailyMnav, DatasetError> {
    let (source_path, table) = load_verified_empirical_table_value(
        repo_root,
        manifest_rel_path,
        policy,
        DatasetTableKind::CorporateTreasuriesMnav,
        "Table 6",
    )?;
    parse_corporate_treasury_daily_mnav(&table, &source_path)
}

pub(crate) fn parse_corporate_treasury_daily_mnav(
    table: &WireJsonValue,
    context: &str,
) -> Result<VerifiedCorporateTreasuryDailyMnav, DatasetError> {
    let (obj, _cutoff_utc, cutoff_ms) = verify_table_header(
        table,
        context,
        DatasetTableKind::CorporateTreasuriesMnav,
        &TABLE6_ROOT_KEYS,
    )?;
    let _filings = require_non_empty(obj, "filings", context)?;
    let raw_events = req_arr(obj, "index_events", context)?;
    let raw_mnav = require_non_empty(obj, "daily_mnav", context)?;

    let mut index_events = Vec::with_capacity(raw_events.len());
    for (idx, item) in raw_events.iter().enumerate() {
        let ev_ctx = format!("{context}:index_events[{idx}]");
        let ev = as_obj(item, &ev_ctx)?;
        check_closed_keys(ev, &TABLE6_INDEX_EVENT_KEYS, &ev_ctx)?;

        let entity_id = req_str(ev, "entity_id", &ev_ctx)?;
        validate_slug_id(entity_id, &ev_ctx, "entity_id")?;
        let index_provider = req_str(ev, "index_provider", &ev_ctx)?;
        validate_min_chars_no_newlines(index_provider, 2, &ev_ctx, "index_provider")?;
        let event_type = req_str(ev, "event_type", &ev_ctx)?;
        validate_min_chars_no_newlines(event_type, 3, &ev_ctx, "event_type")?;
        let threshold_rule = req_str(ev, "threshold_rule", &ev_ctx)?;
        validate_min_chars_no_newlines(threshold_rule, 3, &ev_ctx, "threshold_rule")?;

        let primary_source_uri = req_str(ev, "primary_source_uri", &ev_ctx)?;
        validate_https_uri(primary_source_uri, &ev_ctx, "primary_source_uri")?;

        let announcement_ms = utc_rfc3339_ms(
            req_str(ev, "announcement_utc", &ev_ctx)?,
            &ev_ctx,
            "announcement_utc",
        )?;
        let effective_ms = opt_rfc3339_ms(ev, "effective_utc", &ev_ctx)?;
        let released_at_ms =
            utc_rfc3339_ms(req_str(ev, "as_of_utc", &ev_ctx)?, &ev_ctx, "as_of_utc")?;
        if announcement_ms != released_at_ms || released_at_ms > cutoff_ms {
            return Err(DatasetError::InvalidCausalTimestamp {
                context: ev_ctx,
                detail: String::from(
                    "index event must satisfy announcement_utc == as_of_utc <= cutoff_utc",
                ),
            });
        }
        let assumed_passive_outflow_usd =
            opt_nonneg_f64(ev, "assumed_passive_outflow_usd", &ev_ctx)?;

        index_events.push(TreasuryIndexEvent {
            entity_id: String::from(entity_id),
            index_provider: String::from(index_provider),
            event_type: String::from(event_type),
            announcement_ms,
            effective_ms,
            released_at_ms,
            primary_source_uri: String::from(primary_source_uri),
            threshold_rule: String::from(threshold_rule),
            assumed_passive_outflow_usd,
        });
    }

    let mut daily_mnav = Vec::with_capacity(raw_mnav.len());
    let mut prev_by_entity: BTreeMap<String, i64> = BTreeMap::new();
    for (idx, item) in raw_mnav.iter().enumerate() {
        let m_ctx = format!("{context}:daily_mnav[{idx}]");
        let row = as_obj(item, &m_ctx)?;
        check_closed_keys(row, &TABLE6_DAILY_MNAV_KEYS, &m_ctx)?;

        let entity_id = req_str(row, "entity_id", &m_ctx)?;
        validate_slug_id(entity_id, &m_ctx, "entity_id")?;
        let date_utc = req_str(row, "date_utc", &m_ctx)?;
        let day_start_ms = utc_day_start_ms(date_utc, &m_ctx)?;
        if let Some(prev) = prev_by_entity.get(entity_id)
            && day_start_ms <= *prev
        {
            return Err(DatasetError::InvalidCausalTimestamp {
                context: m_ctx,
                detail: format!(
                    "daily_mnav date_utc `{date_utc}` for `{entity_id}` is not strictly ascending"
                ),
            });
        }
        prev_by_entity.insert(String::from(entity_id), day_start_ms);

        let as_of_utc = req_str(row, "as_of_utc", &m_ctx)?;
        let released_at_ms = utc_rfc3339_ms(as_of_utc, &m_ctx, "as_of_utc")?;
        let equity_market_open = req_bool(row, "equity_market_open", &m_ctx)?;
        check_ny_session_close_clock(
            date_utc,
            as_of_utc,
            equity_market_open,
            released_at_ms,
            cutoff_ms,
            &m_ctx,
            "as_of_utc",
        )?;
        let equity_close_usd = opt_f64(row, "equity_close_usd", &m_ctx)?;
        let diluted_market_cap_usd = opt_f64(row, "diluted_market_cap_usd", &m_ctx)?;
        let gross_mnav_multiple = opt_f64(row, "gross_mnav_multiple", &m_ctx)?;
        let net_ltv_ratio = opt_nonneg_f64(row, "net_ltv_ratio", &m_ctx)?;
        let disclosed_btc_sales_btc_per_day =
            opt_nonneg_f64(row, "disclosed_btc_sales_btc_per_day", &m_ctx)?;

        if equity_market_open {
            let Some(close) = equity_close_usd else {
                return Err(DatasetError::CrossRecordInvariant {
                    context: m_ctx,
                    detail: String::from("open equity session requires non-null equity_close_usd"),
                });
            };
            if close <= 0.0 {
                return Err(DatasetError::SchemaStructure {
                    context: m_ctx,
                    detail: String::from("equity_close_usd must be strictly positive"),
                });
            }
            let Some(mcap) = diluted_market_cap_usd else {
                return Err(DatasetError::CrossRecordInvariant {
                    context: m_ctx,
                    detail: String::from(
                        "open equity session requires non-null diluted_market_cap_usd",
                    ),
                });
            };
            if mcap <= 0.0 {
                return Err(DatasetError::SchemaStructure {
                    context: m_ctx,
                    detail: String::from("diluted_market_cap_usd must be strictly positive"),
                });
            }
            if let Some(mnav) = gross_mnav_multiple
                && mnav <= 0.0
            {
                return Err(DatasetError::SchemaStructure {
                    context: m_ctx,
                    detail: String::from("gross_mnav_multiple must be strictly positive"),
                });
            }
        } else if equity_close_usd.is_some()
            || diluted_market_cap_usd.is_some()
            || gross_mnav_multiple.is_some()
        {
            return Err(DatasetError::CrossRecordInvariant {
                context: m_ctx,
                detail: String::from(
                    "closed equity session must have null equity_close_usd, diluted_market_cap_usd, and gross_mnav_multiple",
                ),
            });
        }

        daily_mnav.push(CorporateTreasuryDailyMnavRecord {
            key: CorporateTreasuryDailyKey {
                entity_id: String::from(entity_id),
                date_utc: String::from(date_utc),
            },
            released_at_ms,
            equity_market_open,
            equity_close_usd,
            diluted_market_cap_usd,
            gross_mnav_multiple,
            net_ltv_ratio,
            disclosed_btc_sales_btc_per_day,
        });
    }

    Ok(VerifiedCorporateTreasuryDailyMnav {
        index_events,
        daily_mnav,
    })
}

#[cfg(test)]
#[allow(clippy::unwrap_used, clippy::expect_used, clippy::panic)]
mod tests {
    use super::*;
    use crate::wire_json::parse_wire_json;
    use std::fs;

    fn repo_root() -> std::path::PathBuf {
        Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../../..")
            .canonicalize()
            .unwrap()
    }

    fn policy() -> DatasetVerificationPolicy {
        DatasetVerificationPolicy {
            max_json_depth: 32,
            signaling_share_abs_tol: 1.0e-6,
        }
    }

    fn load_fixture(name: &str) -> WireJsonValue {
        let path = repo_root().join("data/fixtures").join(name);
        let text = fs::read_to_string(path).unwrap();
        parse_wire_json(&text, 32).unwrap()
    }

    fn mutate_fixture(name: &str, f: impl FnOnce(&mut String)) -> WireJsonValue {
        let path = repo_root().join("data/fixtures").join(name);
        let mut text = fs::read_to_string(path).unwrap();
        f(&mut text);
        parse_wire_json(&text, 32).unwrap()
    }

    fn set_row_field(table: &mut WireJsonValue, key: &str, idx: usize, field: &str, json: &str) {
        let WireJsonValue::Object(root) = table else {
            panic!("expected a table object");
        };
        let WireJsonValue::Array(rows) = root.get_mut(key).unwrap() else {
            panic!("expected an array at {key}");
        };
        let WireJsonValue::Object(row) = &mut rows[idx] else {
            panic!("expected an object at {key}[{idx}]");
        };
        *row.get_mut(field).unwrap() = parse_wire_json(json, 32).unwrap();
    }

    #[test]
    fn utc_day_and_nullable_timestamp_preserve_exact_milliseconds() {
        assert_eq!(utc_day_start_ms("1970-01-03", "day").unwrap(), 172_800_000);
        let table = parse_wire_json(
            r#"{"none":null,"time":"1970-01-03T01:02:03Z","bad":"not a timestamp"}"#,
            32,
        )
        .unwrap();
        let obj = as_obj(&table, "time").unwrap();
        let read = |key| opt_rfc3339_ms(obj, key, "time");
        assert_eq!(read("none").unwrap(), None);
        assert_eq!(read("time").unwrap(), Some(176_523_000));
        assert!(matches!(
            read("bad"),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));
        // Nullable fields must still be present on the wire.
        assert!(matches!(
            read("missing"),
            Err(DatasetError::SchemaStructure { .. })
        ));
    }

    #[test]
    fn template_capability_protocol_wire_roundtrip_and_rejects_underscore() {
        assert_eq!(
            TemplateCapabilityProtocol::from_wire_str("datum", "t").unwrap(),
            TemplateCapabilityProtocol::Datum
        );
        assert_eq!(
            TemplateCapabilityProtocol::from_wire_str("stratum-v2-jd", "t").unwrap(),
            TemplateCapabilityProtocol::StratumV2Jd
        );
        assert_eq!(TemplateCapabilityProtocol::Datum.as_str(), "datum");
        assert_eq!(
            TemplateCapabilityProtocol::StratumV2Jd.to_string(),
            "stratum-v2-jd"
        );
        assert!(matches!(
            TemplateCapabilityProtocol::from_wire_str("stratum_v2_jd", "t"),
            Err(DatasetError::SchemaStructure { .. })
        ));
    }

    #[test]
    fn table1_partial_day_requires_both_cutoff_date_and_instant() {
        let mut table = mutate_fixture("valid-btc-consensus-epochs.json", |s| {
            *s = s.replace("2026-02-17T23:59:59Z", "2024-04-24T12:00:00Z");
        });
        let key = "daily_chain_stats";
        set_row_field(&mut table, key, 0, "difficulty_close", "1.0");
        set_row_field(&mut table, key, 0, "as_of_utc", r#""2024-04-24T12:00:00Z""#);
        let rows = parse_daily_chain_stats(&table, "t1").unwrap();
        assert_eq!(rows[0].difficulty_close, 1.0);

        let mut wrong_day = table.clone();
        set_row_field(&mut wrong_day, key, 0, "date_utc", r#""2024-04-23""#);
        set_row_field(&mut table, key, 0, "as_of_utc", r#""2024-04-24T11:59:59Z""#);
        for invalid in [wrong_day, table] {
            assert!(matches!(
                parse_daily_chain_stats(&invalid, "t1"),
                Err(DatasetError::InvalidCausalTimestamp { .. })
            ));
        }
    }

    #[test]
    fn table1_parses_fixture_and_rejects_invalid_variants() {
        let valid = load_fixture("valid-btc-consensus-epochs.json");
        let rows = parse_daily_chain_stats(&valid, "t1").unwrap();
        assert_eq!(rows.len(), 1);
        assert_eq!(
            rows[0].released_difficulty_close_observation().value,
            Some(rows[0].difficulty_close)
        );
        assert_eq!(
            rows[0].released_active_hashrate_ehs_observation().value,
            rows[0].estimated_active_hashrate_ehs
        );
        assert_eq!(
            rows[0].released_inscription_fee_share_observation().value,
            rows[0].inscription_fee_share
        );
        assert_eq!(
            rows[0]
                .released_median_feerate_sat_per_vb_observation()
                .value,
            rows[0].median_feerate_sat_per_vb
        );

        // Wrong schema kind
        let wrong_schema = mutate_fixture("valid-btc-consensus-epochs.json", |s| {
            *s = s.replace(
                "urn:powsec-models:schema:btc-consensus-epochs:1",
                "urn:powsec-models:schema:btc-spot-and-ai-index-daily:1",
            );
        });
        assert!(matches!(
            parse_daily_chain_stats(&wrong_schema, "t1"),
            Err(DatasetError::SchemaStructure { .. })
        ));

        // Wrong schema version
        let wrong_ver = mutate_fixture("valid-btc-consensus-epochs.json", |s| {
            *s = s.replace(
                r#""schema_version": "0.2.0""#,
                r#""schema_version": "0.1.0""#,
            );
        });
        assert!(matches!(
            parse_daily_chain_stats(&wrong_ver, "t1"),
            Err(DatasetError::IncompatibleTableSchemaVersion { .. })
        ));

        // Empty daily_chain_stats
        let empty_rows = mutate_fixture("valid-btc-consensus-epochs.json", |s| {
            let start = s.find(r#""daily_chain_stats":"#).unwrap();
            s.truncate(start);
            s.push_str(r#""daily_chain_stats": []}"#);
        });
        assert!(matches!(
            parse_daily_chain_stats(&empty_rows, "t1"),
            Err(DatasetError::SchemaStructure { .. })
        ));

        // Difficulty < 1.0
        let low_diff = mutate_fixture("valid-btc-consensus-epochs.json", |s| {
            *s = s.replace(
                r#""difficulty_close": 88104185792485.1"#,
                r#""difficulty_close": 0.5"#,
            );
        });
        assert!(matches!(
            parse_daily_chain_stats(&low_diff, "t1"),
            Err(DatasetError::SchemaStructure { .. })
        ));

        // Negative total fee
        let neg_fee = mutate_fixture("valid-btc-consensus-epochs.json", |s| {
            *s = s.replace(r#""total_fee_btc": 112.8"#, r#""total_fee_btc": -1.0"#);
        });
        assert!(matches!(
            parse_daily_chain_stats(&neg_fee, "t1"),
            Err(DatasetError::SchemaStructure { .. })
        ));

        // inscription_fee_btc > total_fee_btc
        let bad_insc = mutate_fixture("valid-btc-consensus-epochs.json", |s| {
            *s = s.replace(
                r#""inscription_fee_btc": 36.096"#,
                r#""inscription_fee_btc": 200.0"#,
            );
        });
        assert!(matches!(
            parse_daily_chain_stats(&bad_insc, "t1"),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        // Valid zero-block zero-fee day (with -0.0 normalized to 0.0)
        let zero_block_ok = mutate_fixture("valid-btc-consensus-epochs.json", |s| {
            *s = s
                .replace(r#""blocks_mined": 146"#, r#""blocks_mined": 0"#)
                .replace(
                    r#""estimated_active_hashrate_ehs": 639.42"#,
                    r#""estimated_active_hashrate_ehs": null"#,
                )
                .replace(r#""total_fee_btc": 112.8"#, r#""total_fee_btc": -0.0"#)
                .replace(
                    r#""inscription_fee_btc": 36.096"#,
                    r#""inscription_fee_btc": -0.0"#,
                )
                .replace(
                    r#""inscription_fee_share": 0.32"#,
                    r#""inscription_fee_share": null"#,
                )
                .replace(
                    r#""median_feerate_sat_per_vb": 31.4"#,
                    r#""median_feerate_sat_per_vb": null"#,
                );
        });
        let zrows = parse_daily_chain_stats(&zero_block_ok, "t1").unwrap();
        assert!(zrows[0].total_fee_btc.is_sign_positive());
        assert!(zrows[0].inscription_fee_btc.is_sign_positive());
        assert_eq!(zrows[0].inscription_fee_share, None);

        for field in [
            "estimated_active_hashrate_ehs",
            "median_feerate_sat_per_vb",
            "total_fee_btc",
        ] {
            let mut bad = zero_block_ok.clone();
            let key = "daily_chain_stats";
            set_row_field(&mut bad, key, 0, field, "1.0");
            if field == "total_fee_btc" {
                // A positive fee otherwise requires a share, even with no inscriptions.
                set_row_field(&mut bad, key, 0, "inscription_fee_share", "0.0");
            }
            assert!(matches!(
                parse_daily_chain_stats(&bad, "t1"),
                Err(DatasetError::CrossRecordInvariant { detail, .. })
                    if detail.starts_with("zero-block day")
            ));
        }

        // Positive-block day missing hashrate / non-positive hashrate / missing feerate
        let pos_null_hr = mutate_fixture("valid-btc-consensus-epochs.json", |s| {
            *s = s.replace(
                r#""estimated_active_hashrate_ehs": 639.42"#,
                r#""estimated_active_hashrate_ehs": null"#,
            );
        });
        assert!(matches!(
            parse_daily_chain_stats(&pos_null_hr, "t1"),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));
        let pos_zero_hr = mutate_fixture("valid-btc-consensus-epochs.json", |s| {
            *s = s.replace(
                r#""estimated_active_hashrate_ehs": 639.42"#,
                r#""estimated_active_hashrate_ehs": 0.0"#,
            );
        });
        assert!(matches!(
            parse_daily_chain_stats(&pos_zero_hr, "t1"),
            Err(DatasetError::SchemaStructure { .. })
        ));
        let pos_null_fee = mutate_fixture("valid-btc-consensus-epochs.json", |s| {
            *s = s.replace(
                r#""median_feerate_sat_per_vb": 31.4"#,
                r#""median_feerate_sat_per_vb": null"#,
            );
        });
        assert!(matches!(
            parse_daily_chain_stats(&pos_null_fee, "t1"),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        // Zero-fee day with non-null share
        let zero_fee_share = mutate_fixture("valid-btc-consensus-epochs.json", |s| {
            *s = s
                .replace(r#""total_fee_btc": 112.8"#, r#""total_fee_btc": 0.0"#)
                .replace(
                    r#""inscription_fee_btc": 36.096"#,
                    r#""inscription_fee_btc": 0.0"#,
                );
        });
        assert!(matches!(
            parse_daily_chain_stats(&zero_fee_share, "t1"),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        // Positive-fee day missing share or share > 1.0
        let pos_null_share = mutate_fixture("valid-btc-consensus-epochs.json", |s| {
            *s = s.replace(
                r#""inscription_fee_share": 0.32"#,
                r#""inscription_fee_share": null"#,
            );
        });
        assert!(matches!(
            parse_daily_chain_stats(&pos_null_share, "t1"),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));
        let bad_share = mutate_fixture("valid-btc-consensus-epochs.json", |s| {
            *s = s.replace(
                r#""inscription_fee_share": 0.32"#,
                r#""inscription_fee_share": 1.2"#,
            );
        });
        assert!(matches!(
            parse_daily_chain_stats(&bad_share, "t1"),
            Err(DatasetError::SchemaStructure { .. })
        ));

        // Release window violation
        let early_release = mutate_fixture("valid-btc-consensus-epochs.json", |s| {
            *s = s.replace(
                r#""as_of_utc": "2024-04-24T23:59:59Z""#,
                r#""as_of_utc": "2024-04-23T23:59:59Z""#,
            );
        });
        assert!(matches!(
            parse_daily_chain_stats(&early_release, "t1"),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));

        // Non-ascending dates
        let dup_date = mutate_fixture("valid-btc-consensus-epochs.json", |s| {
            let row = r#"{
      "date_utc": "2024-04-24",
      "as_of_utc": "2024-04-24T23:59:59Z",
      "blocks_mined": 146,
      "difficulty_close": 88104185792485.1,
      "estimated_active_hashrate_ehs": 639.42,
      "total_fee_btc": 112.8,
      "inscription_fee_btc": 36.096,
      "inscription_fee_share": 0.32,
      "median_feerate_sat_per_vb": 31.4
    }"#;
            *s = s.replace(row, &format!("{row}, {row}"));
        });
        assert!(matches!(
            parse_daily_chain_stats(&dup_date, "t1"),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));

        // Premature midnight release rejected (must be EOD 23:59:59Z or cutoff on cutoff day).
        let premature_midnight = mutate_fixture("valid-btc-consensus-epochs.json", |s| {
            *s = s.replace(
                r#""as_of_utc": "2024-04-24T23:59:59Z""#,
                r#""as_of_utc": "2024-04-24T00:00:00Z""#,
            );
        });
        assert!(matches!(
            parse_daily_chain_stats(&premature_midnight, "t1"),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));

        // Short methodology_note rejected (minLength 3).
        let short_note = mutate_fixture("valid-btc-consensus-epochs.json", |s| {
            let needle = r#""methodology_note": ""#;
            if let Some(start) = s.find(needle) {
                let val_start = start + needle.len();
                if let Some(rel_end) = s[val_start..].find('"') {
                    s.replace_range(val_start..val_start + rel_end, "ab");
                }
            }
        });
        assert!(matches!(
            parse_daily_chain_stats(&short_note, "t1"),
            Err(DatasetError::SchemaStructure { .. })
        ));

        // Leap second rejected
        let leap_sec = mutate_fixture("valid-btc-consensus-epochs.json", |s| {
            *s = s.replace(
                r#""as_of_utc": "2024-04-24T23:59:59Z""#,
                r#""as_of_utc": "2024-04-24T23:59:60Z""#,
            );
        });
        assert!(matches!(
            parse_daily_chain_stats(&leap_sec, "t1"),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));
    }

    #[test]
    fn table2_open_and_close_must_each_lie_within_inclusive_bar() {
        let valid = load_fixture("valid-btc-spot-and-ai-index-daily.json");
        let key = "daily_observations";
        for field in ["btc_open_usd", "btc_close_usd"] {
            // The first bar spans 95410.25 through 97840.00.
            for outside in ["95410.24", "97840.01"] {
                let mut bad = valid.clone();
                set_row_field(&mut bad, key, 0, field, outside);
                assert!(matches!(
                    parse_btc_spot_and_ai_index_daily(&bad, "t2"),
                    Err(DatasetError::CrossRecordInvariant { detail, .. })
                        if detail.starts_with("BTC OHLC")
                ));
            }
            for edge in ["95410.25", "97840.0"] {
                let mut bar = valid.clone();
                set_row_field(&mut bar, key, 0, field, edge);
                parse_btc_spot_and_ai_index_daily(&bar, "t2").unwrap();
            }
        }
    }

    #[test]
    fn table2_parses_fixture_and_rejects_invalid_variants() {
        let valid = load_fixture("valid-btc-spot-and-ai-index-daily.json");
        let parsed = parse_btc_spot_and_ai_index_daily(&valid, "t2").unwrap();
        assert_eq!(parsed.index_definition.constituents.len(), 4);
        assert_eq!(parsed.daily_observations.len(), 2);
        assert_eq!(
            parsed.daily_observations[0]
                .released_btc_close_usd_observation()
                .value,
            Some(97250.0)
        );
        assert_eq!(
            parsed.daily_observations[0]
                .released_btc_log_return_observation()
                .value,
            Some(0.011682)
        );
        assert_eq!(
            parsed.daily_observations[1]
                .released_ai_index_close_observation()
                .value,
            None
        );
        assert_eq!(
            parsed.daily_observations[1]
                .released_ai_index_log_return_observation()
                .value,
            None
        );

        let closed_nonnull =
            load_fixture("invalid-btc-spot-and-ai-index-daily-closed-market-nonnull.json");
        assert!(matches!(
            parse_btc_spot_and_ai_index_daily(&closed_nonnull, "t2"),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        let non_eod =
            load_fixture("invalid-btc-spot-and-ai-index-daily-non-eod-btc-timestamp.json");
        assert!(matches!(
            parse_btc_spot_and_ai_index_daily(&non_eod, "t2"),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));

        let lower_ticker = mutate_fixture("valid-btc-spot-and-ai-index-daily.json", |s| {
            *s = s.replace(r#""ticker": "NVDA""#, r#""ticker": "nvda""#);
        });
        assert!(matches!(
            parse_btc_spot_and_ai_index_daily(&lower_ticker, "t2"),
            Err(DatasetError::SchemaStructure { .. })
        ));

        // 7-letter ticker rejected (schema ^[A-Z]{1,6}$).
        let long_ticker = mutate_fixture("valid-btc-spot-and-ai-index-daily.json", |s| {
            *s = s.replace(r#""ticker": "NVDA""#, r#""ticker": "ABCDEFG""#);
        });
        assert!(matches!(
            parse_btc_spot_and_ai_index_daily(&long_ticker, "t2"),
            Err(DatasetError::SchemaStructure { .. })
        ));

        // Invalid slug index_id (uppercase / too short) and short weighting_method.
        let bad_index_id = mutate_fixture("valid-btc-spot-and-ai-index-daily.json", |s| {
            *s = s.replace(
                r#""index_id": "ai-hpc-hyperscaler-equal-weight-4""#,
                r#""index_id": "AB""#,
            );
        });
        assert!(matches!(
            parse_btc_spot_and_ai_index_daily(&bad_index_id, "t2"),
            Err(DatasetError::SchemaStructure { .. })
        ));
        let short_weighting = mutate_fixture("valid-btc-spot-and-ai-index-daily.json", |s| {
            let needle = r#""weighting_method": ""#;
            if let Some(start) = s.find(needle) {
                let val_start = start + needle.len();
                if let Some(rel_end) = s[val_start..].find('"') {
                    s.replace_range(val_start..val_start + rel_end, "ab");
                }
            }
        });
        assert!(matches!(
            parse_btc_spot_and_ai_index_daily(&short_weighting, "t2"),
            Err(DatasetError::SchemaStructure { .. })
        ));

        let bad_ai_close_time = mutate_fixture("valid-btc-spot-and-ai-index-daily.json", |s| {
            *s = s.replace(
                r#""ai_observation_utc": "2026-02-13T21:00:00Z""#,
                r#""ai_observation_utc": "2026-02-13T20:00:00Z""#,
            );
        });
        assert!(matches!(
            parse_btc_spot_and_ai_index_daily(&bad_ai_close_time, "t2"),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));

        let dup_ticker = mutate_fixture("valid-btc-spot-and-ai-index-daily.json", |s| {
            *s = s.replace(r#""ticker": "MSFT""#, r#""ticker": "NVDA""#);
        });
        assert!(matches!(
            parse_btc_spot_and_ai_index_daily(&dup_ticker, "t2"),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        let zero_weight = mutate_fixture("valid-btc-spot-and-ai-index-daily.json", |s| {
            *s = s.replace(r#""weight": 0.25"#, r#""weight": 0.0"#);
        });
        assert!(matches!(
            parse_btc_spot_and_ai_index_daily(&zero_weight, "t2"),
            Err(DatasetError::SchemaStructure { .. })
        ));

        let over_weight = mutate_fixture("valid-btc-spot-and-ai-index-daily.json", |s| {
            *s = s.replace(r#""weight": 0.25"#, r#""weight": 1.5"#);
        });
        assert!(matches!(
            parse_btc_spot_and_ai_index_daily(&over_weight, "t2"),
            Err(DatasetError::SchemaStructure { .. })
        ));

        let mut closed_count = valid.clone();
        set_row_field(
            &mut closed_count,
            "daily_observations",
            1,
            "ai_constituent_count",
            "4",
        );
        assert!(matches!(
            parse_btc_spot_and_ai_index_daily(&closed_count, "t2"),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        let bad_release = mutate_fixture("valid-btc-spot-and-ai-index-daily.json", |s| {
            *s = s.replace(
                r#""as_of_utc": "2026-02-13T23:59:59Z""#,
                r#""as_of_utc": "2026-02-13T23:59:58Z""#,
            );
        });
        assert!(matches!(
            parse_btc_spot_and_ai_index_daily(&bad_release, "t2"),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));

        let dup_day = mutate_fixture("valid-btc-spot-and-ai-index-daily.json", |s| {
            *s = s
                .replace(r#""date_utc": "2026-02-14""#, r#""date_utc": "2026-02-13""#)
                .replace(
                    r#""btc_observation_utc": "2026-02-14T23:59:59Z""#,
                    r#""btc_observation_utc": "2026-02-13T23:59:59Z""#,
                );
        });
        assert!(matches!(
            parse_btc_spot_and_ai_index_daily(&dup_day, "t2"),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));

        let open_null_obs = mutate_fixture("valid-btc-spot-and-ai-index-daily.json", |s| {
            *s = s.replace(
                r#""ai_observation_utc": "2026-02-13T21:00:00Z""#,
                r#""ai_observation_utc": null"#,
            );
        });
        assert!(matches!(
            parse_btc_spot_and_ai_index_daily(&open_null_obs, "t2"),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        let open_bad_ai_ms = mutate_fixture("valid-btc-spot-and-ai-index-daily.json", |s| {
            *s = s.replace(
                r#""ai_observation_utc": "2026-02-13T21:00:00Z""#,
                r#""ai_observation_utc": "2026-02-12T21:00:00Z""#,
            );
        });
        assert!(matches!(
            parse_btc_spot_and_ai_index_daily(&open_bad_ai_ms, "t2"),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));

        let open_null_close = mutate_fixture("valid-btc-spot-and-ai-index-daily.json", |s| {
            *s = s.replace(r#""ai_index_close": 248.62"#, r#""ai_index_close": null"#);
        });
        assert!(matches!(
            parse_btc_spot_and_ai_index_daily(&open_null_close, "t2"),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        let open_zero_close = mutate_fixture("valid-btc-spot-and-ai-index-daily.json", |s| {
            *s = s.replace(r#""ai_index_close": 248.62"#, r#""ai_index_close": 0.0"#);
        });
        assert!(matches!(
            parse_btc_spot_and_ai_index_daily(&open_zero_close, "t2"),
            Err(DatasetError::SchemaStructure { .. })
        ));

        let open_null_cnt = mutate_fixture("valid-btc-spot-and-ai-index-daily.json", |s| {
            *s = s.replace(
                r#""ai_constituent_count": 4"#,
                r#""ai_constituent_count": null"#,
            );
        });
        assert!(matches!(
            parse_btc_spot_and_ai_index_daily(&open_null_cnt, "t2"),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        let open_zero_cnt = mutate_fixture("valid-btc-spot-and-ai-index-daily.json", |s| {
            *s = s.replace(
                r#""ai_constituent_count": 4"#,
                r#""ai_constituent_count": 0"#,
            );
        });
        assert!(matches!(
            parse_btc_spot_and_ai_index_daily(&open_zero_cnt, "t2"),
            Err(DatasetError::SchemaStructure { .. })
        ));

        let zero_base = mutate_fixture("valid-btc-spot-and-ai-index-daily.json", |s| {
            *s = s.replace(r#""base_value": 100.0"#, r#""base_value": 0.0"#);
        });
        assert!(matches!(
            parse_btc_spot_and_ai_index_daily(&zero_base, "t2"),
            Err(DatasetError::SchemaStructure { .. })
        ));
    }

    #[test]
    fn table3_parses_fixture_and_rejects_invalid_variants() {
        // Raw fixture stamps closed day 2026-02-14 at 21:00:00Z; verify that raw value is rejected
        // while normalizing it in memory to 23:59:59Z serves as the positive control.
        let raw_valid = load_fixture("valid-public-miners-filings.json");
        assert!(matches!(
            parse_public_miner_equity_series(&raw_valid, "t3"),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));

        let norm_t3 = |s: &mut String| {
            *s = s.replace(
                r#""as_of_utc": "2026-02-14T21:00:00Z""#,
                r#""as_of_utc": "2026-02-14T23:59:59Z""#,
            );
        };
        let valid = mutate_fixture("valid-public-miners-filings.json", norm_t3);
        let parsed = parse_public_miner_equity_series(&valid, "t3").unwrap();
        assert_eq!(parsed.calibrated_betas.len(), 1);
        assert_eq!(parsed.daily_equity_returns.len(), 2);
        assert_eq!(
            parsed.daily_equity_returns[0]
                .released_equity_close_usd_observation()
                .value,
            Some(11.84)
        );
        assert_eq!(
            parsed.daily_equity_returns[0]
                .released_equity_log_return_observation()
                .value,
            Some(0.02482)
        );
        assert_eq!(
            parsed.daily_equity_returns[1]
                .released_equity_close_usd_observation()
                .value,
            None
        );

        let closed_price = mutate_fixture(
            "invalid-public-miners-filings-closed-market-price.json",
            norm_t3,
        );
        assert!(matches!(
            parse_public_miner_equity_series(&closed_price, "t3"),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        // Schema bounds [-5.0, 5.0] for both calibrated beta fields.
        for ok_beta in ["-5.0", "5.0"] {
            let ok = mutate_fixture("valid-public-miners-filings.json", |s| {
                norm_t3(s);
                *s = s
                    .replace(
                        r#""equity_beta_btc": 1.48"#,
                        &format!(r#""equity_beta_btc": {ok_beta}"#),
                    )
                    .replace(
                        r#""equity_beta_ai": 0.34"#,
                        &format!(r#""equity_beta_ai": {ok_beta}"#),
                    );
            });
            assert!(parse_public_miner_equity_series(&ok, "t3").is_ok());
        }
        for bad_beta in ["-5.000001", "5.000001"] {
            let bad_btc = mutate_fixture("valid-public-miners-filings.json", |s| {
                norm_t3(s);
                *s = s.replace(
                    r#""equity_beta_btc": 1.48"#,
                    &format!(r#""equity_beta_btc": {bad_beta}"#),
                );
            });
            assert!(matches!(
                parse_public_miner_equity_series(&bad_btc, "t3"),
                Err(DatasetError::SchemaStructure { detail, .. })
                    if detail.contains("equity_beta_btc")
            ));
            let bad_ai = mutate_fixture("valid-public-miners-filings.json", |s| {
                norm_t3(s);
                *s = s.replace(
                    r#""equity_beta_ai": 0.34"#,
                    &format!(r#""equity_beta_ai": {bad_beta}"#),
                );
            });
            assert!(matches!(
                parse_public_miner_equity_series(&bad_ai, "t3"),
                Err(DatasetError::SchemaStructure { detail, .. })
                    if detail.contains("equity_beta_ai")
            ));
        }

        // Premature open-session midnight timestamp rejected.
        let open_midnight = mutate_fixture("valid-public-miners-filings.json", |s| {
            norm_t3(s);
            *s = s.replace(
                r#""as_of_utc": "2026-02-13T21:00:00Z""#,
                r#""as_of_utc": "2026-02-13T00:00:00Z""#,
            );
        });
        assert!(matches!(
            parse_public_miner_equity_series(&open_midnight, "t3"),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));

        let unknown_ticker = mutate_fixture("valid-public-miners-filings.json", |s| {
            norm_t3(s);
            *s = s.replace(
                r#""ticker": "RIOT",
      "estimation_window_end_utc""#,
                r#""ticker": "UNKN",
      "estimation_window_end_utc""#,
            );
        });
        assert!(matches!(
            parse_public_miner_equity_series(&unknown_ticker, "t3"),
            Err(DatasetError::SchemaStructure { .. })
        ));

        let dup_beta = mutate_fixture("valid-public-miners-filings.json", |s| {
            norm_t3(s);
            let entry = r#"{
      "ticker": "RIOT",
      "estimation_window_end_utc": "2026-02-17T23:59:59Z",
      "as_of_utc": "2026-02-17T23:59:59Z",
      "equity_beta_btc": 1.48,
      "equity_beta_ai": 0.34
    }"#;
            *s = s.replace(entry, &format!("{entry}, {entry}"));
        });
        assert!(matches!(
            parse_public_miner_equity_series(&dup_beta, "t3"),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        let bad_beta_time = mutate_fixture("valid-public-miners-filings.json", |s| {
            norm_t3(s);
            *s = s.replace(
                r#""estimation_window_end_utc": "2026-02-17T23:59:59Z""#,
                r#""estimation_window_end_utc": "2026-02-18T00:00:00Z""#,
            );
        });
        assert!(matches!(
            parse_public_miner_equity_series(&bad_beta_time, "t3"),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));

        let decreasing_day = mutate_fixture("valid-public-miners-filings.json", |s| {
            norm_t3(s);
            *s = s.replace(r#""date_utc": "2026-02-14""#, r#""date_utc": "2026-02-12""#);
        });
        assert!(matches!(
            parse_public_miner_equity_series(&decreasing_day, "t3"),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));

        let dup_key = mutate_fixture("valid-public-miners-filings.json", |s| {
            norm_t3(s);
            *s = s
                .replace(r#""date_utc": "2026-02-14""#, r#""date_utc": "2026-02-13""#)
                .replace(
                    r#""as_of_utc": "2026-02-14T23:59:59Z""#,
                    r#""as_of_utc": "2026-02-13T21:00:00Z""#,
                );
        });
        assert!(matches!(
            parse_public_miner_equity_series(&dup_key, "t3"),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        let open_null_close = mutate_fixture("valid-public-miners-filings.json", |s| {
            norm_t3(s);
            *s = s.replace(
                r#""equity_close_usd": 11.84"#,
                r#""equity_close_usd": null"#,
            );
        });
        assert!(matches!(
            parse_public_miner_equity_series(&open_null_close, "t3"),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        let open_zero_close = mutate_fixture("valid-public-miners-filings.json", |s| {
            norm_t3(s);
            *s = s.replace(r#""equity_close_usd": 11.84"#, r#""equity_close_usd": 0.0"#);
        });
        assert!(matches!(
            parse_public_miner_equity_series(&open_zero_close, "t3"),
            Err(DatasetError::SchemaStructure { .. })
        ));
    }

    #[test]
    fn table4_extractor_checks_inclusive_height_span_and_majority_count() {
        // Exercise the extractor directly: full table verification rejects some inputs earlier.
        let single = parse_wire_json(
            r#"{
                "template_capability_evidence": [],
                "daily_pool_snapshots": [{
                    "date_utc": "2026-09-15", "as_of_utc": "2026-09-15T23:59:59Z",
                    "block_height_start": 10, "block_height_end": 10, "total_blocks": 1,
                    "pools": [{
                        "pool_id": "pool-a", "beneficial_entity_id": "entity-a",
                        "is_residual_bucket": false, "blocks_mined": 1,
                        "pool_block_share": 1.0, "template_protocol": null
                    }],
                    "hhi_entity_lower_bound": 1.0, "hhi_entity_upper_bound_disjoint": 1.0,
                    "hhi_entity_upper_bound": 1.0, "entity_nakamoto_coefficient_51": 1,
                    "no_entity_majority": false
                }]
            }"#,
            32,
        )
        .unwrap();
        let extract = |table: &WireJsonValue| {
            extract_verified_daily_pool_snapshots(as_obj(table, "t4")?, "t4")
        };
        let parsed = extract(&single).unwrap();
        assert_eq!(parsed.daily_pool_snapshots[0].total_blocks, 1);
        for (field, value, reason) in [
            ("total_blocks", "0", "daily snapshot requires"),
            ("block_height_end", "9", "daily snapshot requires"),
            (
                "entity_nakamoto_coefficient_51",
                "0",
                "no_entity_majority == false",
            ),
        ] {
            let mut bad = single.clone();
            set_row_field(&mut bad, "daily_pool_snapshots", 0, field, value);
            assert!(matches!(
                extract(&bad),
                Err(DatasetError::CrossRecordInvariant { detail, .. }) if detail.starts_with(reason)
            ));
        }
    }

    #[test]
    fn table4_parses_fixture_and_rejects_invalid_variants() {
        let valid = load_fixture("valid-mining-pools-and-bip110.json");
        let parsed = parse_daily_pool_snapshots(&valid, "t4", &policy()).unwrap();
        assert_eq!(parsed.template_capability_evidence.len(), 1);
        assert_eq!(parsed.daily_pool_snapshots.len(), 2);
        assert_eq!(
            parsed.daily_pool_snapshots[0]
                .released_hhi_lower_bound_observation()
                .value,
            Some(0.171007)
        );
        assert_eq!(
            parsed.daily_pool_snapshots[0]
                .released_hhi_upper_bound_disjoint_observation()
                .value,
            Some(0.344618)
        );
        assert_eq!(
            parsed.daily_pool_snapshots[0]
                .released_hhi_upper_bound_observation()
                .value,
            Some(0.605035)
        );
        assert_eq!(
            parsed.daily_pool_snapshots[0]
                .released_nakamoto_coefficient_51_observation()
                .value,
            Some(2.0)
        );
        assert_eq!(
            parsed.daily_pool_snapshots[1]
                .released_nakamoto_coefficient_51_observation()
                .value,
            None
        );

        let no_maj = load_fixture("invalid-mining-pools-and-bip110-no-majority-with-nc51.json");
        assert!(matches!(
            parse_daily_pool_snapshots(&no_maj, "t4", &policy()),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        let wrong_schema = mutate_fixture("valid-mining-pools-and-bip110.json", |s| {
            *s = s.replace(
                "urn:powsec-models:schema:mining-pools-and-bip110:1",
                "urn:powsec-models:schema:btc-consensus-epochs:1",
            );
        });
        assert!(matches!(
            parse_daily_pool_snapshots(&wrong_schema, "t4", &policy()),
            Err(DatasetError::SchemaStructure { .. })
        ));

        let wrong_ver = mutate_fixture("valid-mining-pools-and-bip110.json", |s| {
            *s = s.replace(
                r#""schema_version": "0.4.0""#,
                r#""schema_version": "0.3.0""#,
            );
        });
        assert!(matches!(
            parse_daily_pool_snapshots(&wrong_ver, "t4", &policy()),
            Err(DatasetError::IncompatibleTableSchemaVersion { .. })
        ));

        let non_contig = mutate_fixture("valid-mining-pools-and-bip110.json", |s| {
            *s = s
                .replace(
                    r#""block_height_start": 914644"#,
                    r#""block_height_start": 914645"#,
                )
                .replace(
                    r#""block_height_end": 914787"#,
                    r#""block_height_end": 914788"#,
                );
        });
        assert!(matches!(
            parse_daily_pool_snapshots(&non_contig, "t4", &policy()),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        let bad_span = mutate_fixture("valid-mining-pools-and-bip110.json", |s| {
            *s = s.replace(
                r#""block_height_end": 914643"#,
                r#""block_height_end": 914642"#,
            );
        });
        assert!(matches!(
            parse_daily_pool_snapshots(&bad_span, "t4", &policy()),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        let bad_hhi = mutate_fixture("valid-mining-pools-and-bip110.json", |s| {
            *s = s.replace(
                r#""hhi_entity_lower_bound": 0.171007"#,
                r#""hhi_entity_lower_bound": 0.5"#,
            );
        });
        assert!(matches!(
            parse_daily_pool_snapshots(&bad_hhi, "t4", &policy()),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        let dup_pool = mutate_fixture("valid-mining-pools-and-bip110.json", |s| {
            *s = s.replace(
                r#""pool_id": "braiins-pool""#,
                r#""pool_id": "unknown-residual""#,
            );
        });
        assert!(matches!(
            parse_daily_pool_snapshots(&dup_pool, "t4", &policy()),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        let missing_nc51 = mutate_fixture("valid-mining-pools-and-bip110.json", |s| {
            *s = s.replace(
                r#""entity_nakamoto_coefficient_51": 2"#,
                r#""entity_nakamoto_coefficient_51": null"#,
            );
        });
        assert!(matches!(
            parse_daily_pool_snapshots(&missing_nc51, "t4", &policy()),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        let dup_date = mutate_fixture("valid-mining-pools-and-bip110.json", |s| {
            *s = s
                .replace(r#""date_utc": "2026-09-16""#, r#""date_utc": "2026-09-15""#)
                .replace(
                    r#""as_of_utc": "2026-09-16T23:49:02Z""#,
                    r#""as_of_utc": "2026-09-15T23:55:00Z""#,
                );
        });
        assert!(matches!(
            parse_daily_pool_snapshots(&dup_date, "t4", &policy()),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));

        let zero_blocks = mutate_fixture("valid-mining-pools-and-bip110.json", |s| {
            *s = s
                .replace(r#""total_blocks": 144"#, r#""total_blocks": 0"#)
                .replace(r#""blocks_mined": 45"#, r#""blocks_mined": 0"#)
                .replace(r#""blocks_mined": 39"#, r#""blocks_mined": 0"#)
                .replace(r#""blocks_mined": 60"#, r#""blocks_mined": 0"#);
        });
        assert!(matches!(
            parse_daily_pool_snapshots(&zero_blocks, "t4", &policy()),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        // Broken 6-decimal share conservation rejected.
        let broken_share = mutate_fixture("valid-mining-pools-and-bip110.json", |s| {
            *s = s.replace(
                r#""pool_block_share": 0.3125"#,
                r#""pool_block_share": 0.0"#,
            );
        });
        assert!(matches!(
            parse_daily_pool_snapshots(&broken_share, "t4", &policy()),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        // Wrong NC_51 rejected (45+39=84 > 72 requires NC_51 == 2, not 1).
        let wrong_nc51 = mutate_fixture("valid-mining-pools-and-bip110.json", |s| {
            *s = s.replace(
                r#""entity_nakamoto_coefficient_51": 2"#,
                r#""entity_nakamoto_coefficient_51": 1"#,
            );
        });
        assert!(matches!(
            parse_daily_pool_snapshots(&wrong_nc51, "t4", &policy()),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        // Bare https:// and whitespace URI rejected in Table 4 evidence.
        let bare_uri = mutate_fixture("valid-mining-pools-and-bip110.json", |s| {
            *s = s.replace(
                "https://github.com/OCEAN-xyz/datum_gateway/releases/tag/v0.2beta",
                "https://",
            );
        });
        assert!(matches!(
            parse_daily_pool_snapshots(&bare_uri, "t4", &policy()),
            Err(DatasetError::SchemaStructure { .. })
        ));
        let ws_uri = mutate_fixture("valid-mining-pools-and-bip110.json", |s| {
            *s = s.replace(
                "https://github.com/OCEAN-xyz/datum_gateway/releases/tag/v0.2beta",
                "https://example.com/a b",
            );
        });
        assert!(matches!(
            parse_daily_pool_snapshots(&ws_uri, "t4", &policy()),
            Err(DatasetError::SchemaStructure { .. })
        ));

        // Exact 50% (72/144) named non-residual entity boundary -> no_entity_majority = true, NC_51 = null.
        let exact_half = r#"{
  "$schema": "urn:powsec-models:schema:mining-pools-and-bip110:1",
  "schema_version": "0.4.0",
  "table_id": "t4-half",
  "cutoff_utc": "2026-09-16T23:59:59Z",
  "null_policy": "test",
  "template_capability_evidence": [],
  "daily_pool_snapshots": [
    {
      "date_utc": "2026-09-15",
      "as_of_utc": "2026-09-15T23:54:18Z",
      "block_height_start": 100,
      "block_height_end": 243,
      "total_blocks": 144,
      "pools": [
        {
          "pool_id": "pool-a",
          "beneficial_entity_id": "entity-one",
          "is_residual_bucket": false,
          "blocks_mined": 72,
          "pool_block_share": 0.5,
          "template_protocol": null
        },
        {
          "pool_id": "unknown-residual",
          "beneficial_entity_id": "dispersed-residual",
          "is_residual_bucket": true,
          "blocks_mined": 72,
          "pool_block_share": 0.5,
          "template_protocol": null
        }
      ],
      "hhi_entity_lower_bound": 0.25,
      "hhi_entity_upper_bound_disjoint": 0.5,
      "hhi_entity_upper_bound": 0.75,
      "entity_nakamoto_coefficient_51": null,
      "no_entity_majority": true
    }
  ],
  "bip110_signaling_windows": []
}"#;
        assert!(
            parse_daily_pool_snapshots(
                &parse_wire_json(exact_half, 32).unwrap(),
                "t4-h",
                &policy()
            )
            .is_ok()
        );
        let exact_half_bad_flag = exact_half
            .replace(
                r#""entity_nakamoto_coefficient_51": null"#,
                r#""entity_nakamoto_coefficient_51": 1"#,
            )
            .replace(
                r#""no_entity_majority": true"#,
                r#""no_entity_majority": false"#,
            );
        assert!(matches!(
            parse_daily_pool_snapshots(
                &parse_wire_json(&exact_half_bad_flag, 32).unwrap(),
                "t4-hb",
                &policy()
            ),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        // Multi-pool beneficial-entity aggregation: two pools of 37 blocks each under same entity
        // aggregate to 74/144 (> 50%), so NC_51 MUST be 1 (not 2).
        let multi_pool = r#"{
  "$schema": "urn:powsec-models:schema:mining-pools-and-bip110:1",
  "schema_version": "0.4.0",
  "table_id": "t4-multi",
  "cutoff_utc": "2026-09-16T23:59:59Z",
  "null_policy": "test",
  "template_capability_evidence": [],
  "daily_pool_snapshots": [
    {
      "date_utc": "2026-09-15",
      "as_of_utc": "2026-09-15T23:54:18Z",
      "block_height_start": 100,
      "block_height_end": 243,
      "total_blocks": 144,
      "pools": [
        {
          "pool_id": "pool-a",
          "beneficial_entity_id": "shared-entity",
          "is_residual_bucket": false,
          "blocks_mined": 37,
          "pool_block_share": 0.256944,
          "template_protocol": null
        },
        {
          "pool_id": "pool-b",
          "beneficial_entity_id": "shared-entity",
          "is_residual_bucket": false,
          "blocks_mined": 37,
          "pool_block_share": 0.256944,
          "template_protocol": null
        },
        {
          "pool_id": "unknown-residual",
          "beneficial_entity_id": "dispersed-residual",
          "is_residual_bucket": true,
          "blocks_mined": 70,
          "pool_block_share": 0.486112,
          "template_protocol": null
        }
      ],
      "hhi_entity_lower_bound": 0.264082,
      "hhi_entity_upper_bound_disjoint": 0.5,
      "hhi_entity_upper_bound": 0.75,
      "entity_nakamoto_coefficient_51": 1,
      "no_entity_majority": false
    }
  ],
  "bip110_signaling_windows": []
}"#;
        assert!(
            parse_daily_pool_snapshots(
                &parse_wire_json(multi_pool, 32).unwrap(),
                "t4-m",
                &policy()
            )
            .is_ok()
        );
        let multi_pool_wrong_nc = multi_pool.replace(
            r#""entity_nakamoto_coefficient_51": 1"#,
            r#""entity_nakamoto_coefficient_51": 2"#,
        );
        assert!(matches!(
            parse_daily_pool_snapshots(
                &parse_wire_json(&multi_pool_wrong_nc, 32).unwrap(),
                "t4-mw",
                &policy()
            ),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));
    }

    #[test]
    fn ny_equity_close_calendar_handles_us_dst_and_early_closes() {
        // In 2025 November starts on Saturday, one day before the first Sunday.
        assert_eq!(
            expected_ny_equity_close_utc_hms("2025-11-01").unwrap(),
            "20:00:00Z"
        );
        assert_eq!(
            expected_ny_equity_close_utc_hms("2025-11-02").unwrap(),
            "21:00:00Z"
        );
        assert_eq!(
            expected_ny_equity_close_utc_hms("2026-02-13").unwrap(),
            "21:00:00Z"
        );
        // 2026 US DST starts Sunday 2026-03-08 and ends Sunday 2026-11-01.
        assert_eq!(
            expected_ny_equity_close_utc_hms("2026-03-07").unwrap(),
            "21:00:00Z"
        );
        assert_eq!(
            expected_ny_equity_close_utc_hms("2026-03-08").unwrap(),
            "20:00:00Z"
        );
        assert_eq!(
            expected_ny_equity_close_utc_hms("2026-07-02").unwrap(),
            "20:00:00Z"
        );
        assert_eq!(
            expected_ny_equity_close_utc_hms("2026-07-03").unwrap(),
            "17:00:00Z"
        );
        assert_eq!(
            expected_ny_equity_close_utc_hms("2026-10-31").unwrap(),
            "20:00:00Z"
        );
        assert_eq!(
            expected_ny_equity_close_utc_hms("2026-11-01").unwrap(),
            "21:00:00Z"
        );
        assert_eq!(
            expected_ny_equity_close_utc_hms("2026-11-27").unwrap(),
            "18:00:00Z"
        );
        assert_eq!(
            expected_ny_equity_close_utc_hms("2026-12-24").unwrap(),
            "18:00:00Z"
        );

        // Reject early-close substitution (18:00:00Z) on regular open day 2026-02-13 across Tables 2, 3, 6.
        let t2_early_on_regular = mutate_fixture("valid-btc-spot-and-ai-index-daily.json", |s| {
            *s = s.replace("2026-02-13T21:00:00Z", "2026-02-13T18:00:00Z");
        });
        assert!(matches!(
            parse_btc_spot_and_ai_index_daily(&t2_early_on_regular, "t2-early"),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));

        let t3_early_on_regular = mutate_fixture("valid-public-miners-filings.json", |s| {
            *s = s
                .replace("2026-02-14T21:00:00Z", "2026-02-14T23:59:59Z")
                .replace("2026-02-13T21:00:00Z", "2026-02-13T18:00:00Z");
        });
        assert!(matches!(
            parse_public_miner_equity_series(&t3_early_on_regular, "t3-early"),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));

        let t6_early_on_regular = mutate_fixture("valid-corporate-treasuries-mnav.json", |s| {
            *s = s
                .replace("2026-02-14T21:00:00Z", "2026-02-14T23:59:59Z")
                .replace("2026-02-13T21:00:00Z", "2026-02-13T18:00:00Z");
        });
        assert!(matches!(
            parse_corporate_treasury_daily_mnav(&t6_early_on_regular, "t6-early"),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));

        // Reject regular-close substitution (21:00:00Z) on Black Friday early-close 2026-11-27,
        // and reject Unicode non-breaking space in Table 6 primary_source_uri.
        let t6_regular_on_early = mutate_fixture("valid-corporate-treasuries-mnav.json", |s| {
            *s = s
                .replace("2026-02-14T21:00:00Z", "2026-11-28T23:59:59Z")
                .replace(r#""date_utc": "2026-02-14""#, r#""date_utc": "2026-11-28""#)
                .replace("2026-02-13T21:00:00Z", "2026-11-27T21:00:00Z")
                .replace(r#""date_utc": "2026-02-13""#, r#""date_utc": "2026-11-27""#);
        });
        assert!(matches!(
            parse_corporate_treasury_daily_mnav(&t6_regular_on_early, "t6-bf"),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));

        let t6_nbsp_uri = mutate_fixture("valid-corporate-treasuries-mnav.json", |s| {
            *s = s
                .replace("2026-02-14T21:00:00Z", "2026-02-14T23:59:59Z")
                .replace("format=html", "format=ht\\u00a0ml");
        });
        assert!(matches!(
            parse_corporate_treasury_daily_mnav(&t6_nbsp_uri, "t6-nbsp"),
            Err(DatasetError::SchemaStructure { .. })
        ));
    }

    fn norm_t6(s: &mut String) {
        *s = s.replace(
            r#""as_of_utc": "2026-02-14T21:00:00Z""#,
            r#""as_of_utc": "2026-02-14T23:59:59Z""#,
        );
    }

    #[test]
    fn table6_index_event_cutoff_is_inclusive() {
        // Hold announcement and release equal and vary only the cutoff by one second.
        let with_cutoff = |cutoff: &str| {
            mutate_fixture("valid-corporate-treasuries-mnav.json", |s| {
                norm_t6(s);
                *s = s.replace("2026-12-06T23:59:59Z", cutoff);
            })
        };
        let at_release = with_cutoff("2026-11-11T22:23:00Z");
        parse_corporate_treasury_daily_mnav(&at_release, "t6").unwrap();
        let before_release = with_cutoff("2026-11-11T22:22:59Z");
        assert!(matches!(
            parse_corporate_treasury_daily_mnav(&before_release, "t6"),
            Err(DatasetError::InvalidCausalTimestamp { detail, .. })
                if detail.starts_with("index event")
        ));
    }

    #[test]
    fn table6_parses_fixture_and_rejects_invalid_variants() {
        // Raw fixture stamps closed day 2026-02-14 at 21:00:00Z; verify raw rejection while
        // normalizing to 23:59:59Z in memory serves as the positive control.
        let raw_valid = load_fixture("valid-corporate-treasuries-mnav.json");
        assert!(matches!(
            parse_corporate_treasury_daily_mnav(&raw_valid, "t6"),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));

        let valid = mutate_fixture("valid-corporate-treasuries-mnav.json", norm_t6);
        let parsed = parse_corporate_treasury_daily_mnav(&valid, "t6").unwrap();
        assert_eq!(parsed.index_events.len(), 1);
        assert_eq!(parsed.daily_mnav.len(), 2);
        let mut closed_cap = valid.clone();
        set_row_field(
            &mut closed_cap,
            "daily_mnav",
            1,
            "diluted_market_cap_usd",
            "1.0",
        );
        assert!(matches!(
            parse_corporate_treasury_daily_mnav(&closed_cap, "t6"),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));
        assert_eq!(
            parsed.daily_mnav[0].released_gross_mnav_observation().value,
            Some(1.9631)
        );
        assert_eq!(
            parsed.daily_mnav[0].released_net_ltv_observation().value,
            Some(0.1753)
        );
        assert_eq!(
            parsed.daily_mnav[0]
                .released_daily_btc_sales_observation()
                .value,
            None
        );

        let closed_mnav = mutate_fixture(
            "invalid-corporate-treasuries-mnav-closed-market-mnav.json",
            norm_t6,
        );
        assert!(matches!(
            parse_corporate_treasury_daily_mnav(&closed_mnav, "t6"),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        let extra_prop = mutate_fixture("valid-corporate-treasuries-mnav.json", |s| {
            norm_t6(s);
            *s = s.replace(
                r#""disclosed_btc_sales_btc_per_day": null"#,
                r#""disclosed_btc_sales_btc_per_day": null, "extra": 1"#,
            );
        });
        assert!(matches!(
            parse_corporate_treasury_daily_mnav(&extra_prop, "t6"),
            Err(DatasetError::SchemaStructure { .. })
        ));

        let bad_uri = mutate_fixture("valid-corporate-treasuries-mnav.json", |s| {
            norm_t6(s);
            *s = s.replace("https://app2.msci.com", "http://app2.msci.com");
        });
        assert!(matches!(
            parse_corporate_treasury_daily_mnav(&bad_uri, "t6"),
            Err(DatasetError::SchemaStructure { .. })
        ));

        let bare_uri = mutate_fixture("valid-corporate-treasuries-mnav.json", |s| {
            norm_t6(s);
            *s = s.replace(
                "https://app2.msci.com/webapp/index_ann/DocGet?pub_key=mRYGl6UqEfM%3D&lang=en&format=html",
                "https://",
            );
        });
        assert!(matches!(
            parse_corporate_treasury_daily_mnav(&bare_uri, "t6"),
            Err(DatasetError::SchemaStructure { .. })
        ));

        let ws_uri = mutate_fixture("valid-corporate-treasuries-mnav.json", |s| {
            norm_t6(s);
            *s = s.replace(
                "https://app2.msci.com/webapp/index_ann/DocGet?pub_key=mRYGl6UqEfM%3D&lang=en&format=html",
                "https://app2.msci.com/bad uri",
            );
        });
        assert!(matches!(
            parse_corporate_treasury_daily_mnav(&ws_uri, "t6"),
            Err(DatasetError::SchemaStructure { .. })
        ));

        let short_provider = mutate_fixture("valid-corporate-treasuries-mnav.json", |s| {
            norm_t6(s);
            *s = s.replace(r#""index_provider": "MSCI""#, r#""index_provider": "M""#);
        });
        assert!(matches!(
            parse_corporate_treasury_daily_mnav(&short_provider, "t6"),
            Err(DatasetError::SchemaStructure { .. })
        ));

        let bad_entity_slug = mutate_fixture("valid-corporate-treasuries-mnav.json", |s| {
            norm_t6(s);
            *s = s.replace(
                r#""entity_id": "mstr-strategy""#,
                r#""entity_id": "Bad Entity""#,
            );
        });
        assert!(matches!(
            parse_corporate_treasury_daily_mnav(&bad_entity_slug, "t6"),
            Err(DatasetError::SchemaStructure { .. })
        ));

        let ann_mismatch = mutate_fixture("valid-corporate-treasuries-mnav.json", |s| {
            norm_t6(s);
            *s = s.replace(
                r#""announcement_utc": "2026-11-11T22:23:00Z""#,
                r#""announcement_utc": "2026-11-11T22:22:00Z""#,
            );
        });
        assert!(matches!(
            parse_corporate_treasury_daily_mnav(&ann_mismatch, "t6"),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));

        let dup_date = mutate_fixture("valid-corporate-treasuries-mnav.json", |s| {
            norm_t6(s);
            *s = s
                .replace(r#""date_utc": "2026-02-14""#, r#""date_utc": "2026-02-13""#)
                .replace(
                    r#""as_of_utc": "2026-02-14T23:59:59Z""#,
                    r#""as_of_utc": "2026-02-13T21:00:00Z""#,
                );
        });
        assert!(matches!(
            parse_corporate_treasury_daily_mnav(&dup_date, "t6"),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));

        let open_null_close = mutate_fixture("valid-corporate-treasuries-mnav.json", |s| {
            norm_t6(s);
            *s = s.replace(
                r#""equity_close_usd": 324.8"#,
                r#""equity_close_usd": null"#,
            );
        });
        assert!(matches!(
            parse_corporate_treasury_daily_mnav(&open_null_close, "t6"),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        let open_zero_close = mutate_fixture("valid-corporate-treasuries-mnav.json", |s| {
            norm_t6(s);
            *s = s.replace(r#""equity_close_usd": 324.8"#, r#""equity_close_usd": 0.0"#);
        });
        assert!(matches!(
            parse_corporate_treasury_daily_mnav(&open_zero_close, "t6"),
            Err(DatasetError::SchemaStructure { .. })
        ));

        let open_null_mcap = mutate_fixture("valid-corporate-treasuries-mnav.json", |s| {
            norm_t6(s);
            *s = s.replace(
                r#""diluted_market_cap_usd": 91398720000.0"#,
                r#""diluted_market_cap_usd": null"#,
            );
        });
        assert!(matches!(
            parse_corporate_treasury_daily_mnav(&open_null_mcap, "t6"),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        let open_zero_mcap = mutate_fixture("valid-corporate-treasuries-mnav.json", |s| {
            norm_t6(s);
            *s = s.replace(
                r#""diluted_market_cap_usd": 91398720000.0"#,
                r#""diluted_market_cap_usd": 0.0"#,
            );
        });
        assert!(matches!(
            parse_corporate_treasury_daily_mnav(&open_zero_mcap, "t6"),
            Err(DatasetError::SchemaStructure { .. })
        ));

        let open_zero_mnav = mutate_fixture("valid-corporate-treasuries-mnav.json", |s| {
            norm_t6(s);
            *s = s.replace(
                r#""gross_mnav_multiple": 1.9631"#,
                r#""gross_mnav_multiple": 0.0"#,
            );
        });
        assert!(matches!(
            parse_corporate_treasury_daily_mnav(&open_zero_mnav, "t6"),
            Err(DatasetError::SchemaStructure { .. })
        ));

        let neg_ltv = mutate_fixture("valid-corporate-treasuries-mnav.json", |s| {
            norm_t6(s);
            *s = s.replace(r#""net_ltv_ratio": 0.1753"#, r#""net_ltv_ratio": -0.01"#);
        });
        assert!(matches!(
            parse_corporate_treasury_daily_mnav(&neg_ltv, "t6"),
            Err(DatasetError::SchemaStructure { .. })
        ));

        let neg_outflow = mutate_fixture("valid-corporate-treasuries-mnav.json", |s| {
            norm_t6(s);
            *s = s.replace(
                r#""assumed_passive_outflow_usd": 2800000000.0"#,
                r#""assumed_passive_outflow_usd": -1.0"#,
            );
        });
        assert!(matches!(
            parse_corporate_treasury_daily_mnav(&neg_outflow, "t6"),
            Err(DatasetError::SchemaStructure { .. })
        ));
    }
}
