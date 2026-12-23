//! Provenance-pinned dataset manifest loader, raw-file SHA-256 verifier, and cross-record
//! empirical dataset contract checks (`SCENARIO-CONTRACT.md` §1.3, Gate `M2.1`).
//!
//! All numeric tolerances and parser depth bounds are supplied explicitly by the caller through
//! [`DatasetVerificationPolicy`] (`PSM-REQ-002`); no hidden tuning literals exist in this module.

use core::fmt;
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::path::Path;

use crate::alignment::ReleasedObservation;
pub use crate::dataset_series::*;
use crate::sha256::sha256_hex;
use crate::wire_json::{WireJsonError, WireJsonValue, parse_wire_json_bytes};

/// Caller-supplied structural limits and numeric tolerances for dataset verification.
///
/// Constructed explicitly by the caller (`PSM-REQ-002`); there is no `Default` implementation.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct DatasetVerificationPolicy {
    /// Maximum nested JSON container depth permitted while parsing manifests and snapshots.
    pub max_json_depth: usize,
    /// Maximum absolute rounding tolerance between `signaling_blocks / window_blocks` and
    /// `signaling_share` in six-decimal Table 4 `BIP-110` signaling windows.
    pub signaling_share_abs_tol: f64,
}

impl DatasetVerificationPolicy {
    /// Validates that the caller-supplied verification policy parameters are well-formed.
    ///
    /// # Errors
    ///
    /// Returns [`DatasetError::InvalidVerificationPolicy`] if `max_json_depth == 0` or if
    /// `signaling_share_abs_tol` is negative, non-finite, or `>= 1.0`.
    pub fn validate(&self) -> Result<(), DatasetError> {
        if self.max_json_depth == 0
            || !self.signaling_share_abs_tol.is_finite()
            || self.signaling_share_abs_tol < 0.0
            || self.signaling_share_abs_tol >= 1.0
        {
            return Err(DatasetError::InvalidVerificationPolicy);
        }
        Ok(())
    }
}

/// Dataset provenance mode declared by a `dataset-manifest.schema.json` file.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum DatasetMode {
    /// Synthetic configuration reference manifest (permits empty `sources`).
    Synthetic,
    /// Point-in-time empirical calibration or evaluation manifest (requires non-empty `sources`).
    Empirical,
}

/// Canonical empirical table family recognized by the pinned `M1`/`M2` dataset contracts.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
pub enum DatasetTableKind {
    /// Table 1 (`data/btc-consensus-epochs.schema.json`, exact `schema_version == "0.2.0"`).
    BtcConsensusEpochs,
    /// Table 2 (`data/btc-spot-and-ai-index-daily.schema.json`, exact `schema_version == "0.1.0"`).
    BtcSpotAndAiIndexDaily,
    /// Table 3 (`data/public-miners-filings.schema.json`, exact `schema_version == "0.2.0"`).
    PublicMinersFilings,
    /// Table 4 (`data/mining-pools-and-bip110.schema.json`, exact `schema_version == "0.4.0"`).
    MiningPoolsAndBip110,
    /// Table 5 (`data/etf-and-cme-flows.schema.json`, exact `schema_version == "0.3.0"`).
    EtfAndCmeFlows,
    /// Table 6 (`data/corporate-treasuries-mnav.schema.json`, exact `schema_version == "0.1.3"`).
    CorporateTreasuriesMnav,
    /// Supplemental M3 CFTC COT release table (`data/cftc-cot-releases.schema.json`, exact `schema_version == "0.1.0"`).
    CftcCotReleases,
}

impl DatasetTableKind {
    /// Resolves a dataset snapshot's `$schema` identifier to its canonical table family.
    ///
    /// # Errors
    ///
    /// Returns [`DatasetError::UnknownTableSchema`] if `schema_id` is not one of the pinned
    /// `powsec-models` empirical table schemas.
    pub fn from_schema_id(schema_id: &str) -> Result<Self, DatasetError> {
        match schema_id {
            "btc-consensus-epochs.schema.json"
            | "urn:powsec-models:schema:btc-consensus-epochs:1" => Ok(Self::BtcConsensusEpochs),
            "btc-spot-and-ai-index-daily.schema.json"
            | "urn:powsec-models:schema:btc-spot-and-ai-index-daily:1" => {
                Ok(Self::BtcSpotAndAiIndexDaily)
            }
            "public-miners-filings.schema.json"
            | "urn:powsec-models:schema:public-miners-filings:1" => Ok(Self::PublicMinersFilings),
            "mining-pools-and-bip110.schema.json"
            | "urn:powsec-models:schema:mining-pools-and-bip110:1" => {
                Ok(Self::MiningPoolsAndBip110)
            }
            "etf-and-cme-flows.schema.json" | "urn:powsec-models:schema:etf-and-cme-flows:1" => {
                Ok(Self::EtfAndCmeFlows)
            }
            "corporate-treasuries-mnav.schema.json"
            | "urn:powsec-models:schema:corporate-treasuries-mnav:1" => {
                Ok(Self::CorporateTreasuriesMnav)
            }
            "cftc-cot-releases.schema.json" | "urn:powsec-models:schema:cftc-cot-releases:1" => {
                Ok(Self::CftcCotReleases)
            }
            other => Err(DatasetError::UnknownTableSchema {
                schema: String::from(other),
            }),
        }
    }

    /// All six canonical empirical table families required for a complete point-in-time `M1`/`M3`
    /// calibration or evaluation corpus.
    pub const ALL: [Self; 6] = [
        Self::BtcConsensusEpochs,
        Self::BtcSpotAndAiIndexDaily,
        Self::PublicMinersFilings,
        Self::MiningPoolsAndBip110,
        Self::EtfAndCmeFlows,
        Self::CorporateTreasuriesMnav,
    ];

    /// Returns a stable short identifier for diagnostic messages.
    #[must_use]
    pub const fn canonical_name(self) -> &'static str {
        match self {
            Self::BtcConsensusEpochs => "btc-consensus-epochs",
            Self::BtcSpotAndAiIndexDaily => "btc-spot-and-ai-index-daily",
            Self::PublicMinersFilings => "public-miners-filings",
            Self::MiningPoolsAndBip110 => "mining-pools-and-bip110",
            Self::EtfAndCmeFlows => "etf-and-cme-flows",
            Self::CorporateTreasuriesMnav => "corporate-treasuries-mnav",
            Self::CftcCotReleases => "cftc-cot-releases",
        }
    }

    /// Returns the exact pinned `schema_version` required by Gate `M2.1` / `M3.2` for this table family.
    #[must_use]
    pub const fn expected_schema_version(self) -> &'static str {
        match self {
            Self::BtcConsensusEpochs | Self::PublicMinersFilings => "0.2.0",
            Self::BtcSpotAndAiIndexDaily | Self::CftcCotReleases => "0.1.0",
            Self::MiningPoolsAndBip110 => "0.4.0",
            Self::EtfAndCmeFlows => "0.3.0",
            Self::CorporateTreasuriesMnav => "0.1.3",
        }
    }
}

/// Verified metadata record for a single SHA-256-pinned dataset source file.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct VerifiedDatasetSource {
    /// Unique identifier of the source entry within the manifest.
    pub source_id: String,
    /// Repository-relative path (`data/...json`) verified free of path traversal.
    pub path: String,
    /// Verified table family of the target JSON snapshot.
    pub table_kind: DatasetTableKind,
    /// Exact pinned `schema_version` verified inside the snapshot.
    pub schema_version: String,
    /// Verified raw file size in bytes.
    pub byte_length: u64,
    /// Verified 64-character lowercase hexadecimal SHA-256 digest of the raw file bytes.
    pub sha256: String,
}

/// Verified `dataset-manifest.schema.json` descriptor together with its verified source entries.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct VerifiedDatasetManifest {
    /// Manifest identifier (`manifest_id`).
    pub manifest_id: String,
    /// Exact manifest contract version (`"0.1.0"`).
    pub manifest_version: String,
    /// Synthetic or empirical dataset mode.
    pub dataset_mode: DatasetMode,
    /// Point-in-time information cutoff (`YYYY-MM-DDTHH:MM:SSZ`).
    pub cutoff_utc: String,
    /// SHA-256 digest of the raw manifest file itself.
    pub manifest_sha256: String,
    /// All verified source entries in manifest declaration order.
    pub sources: Vec<VerifiedDatasetSource>,
}

/// Errors returned while loading or verifying a dataset manifest or frozen table snapshot.
#[non_exhaustive]
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum DatasetError {
    /// Caller-supplied [`DatasetVerificationPolicy`] parameters are invalid.
    InvalidVerificationPolicy,
    /// Repository-relative path is empty, absolute, contains `..` or `\`, or lies outside `data/`.
    UnsafeRelativePath {
        /// Offending path string.
        path: String,
    },
    /// File system read failed for a manifest or pinned source snapshot.
    IoError {
        /// Repository-relative path being read.
        path: String,
        /// Human-readable OS I/O error message.
        detail: String,
    },
    /// Wire-level UTF-8 JSON parsing or exact-type extraction failed.
    WireJson {
        /// Path or artifact label where parsing failed.
        context: String,
        /// Underlying wire-JSON parser error.
        source: WireJsonError,
    },
    /// Manifest or table object is missing a required property or carries an undeclared property.
    SchemaStructure {
        /// Artifact or field context.
        context: String,
        /// Description of the structural violation.
        detail: String,
    },
    /// Manifest `$schema` or `manifest_version` does not match `"0.1.0"`.
    IncompatibleManifestContract {
        /// Observed `$schema` or `manifest_version`.
        observed: String,
    },
    /// Empirical manifest declared an empty `sources` array, or repeated `source_id`/`path`.
    InvalidManifestSources {
        /// Explanation of the manifest `sources` violation.
        detail: String,
    },
    /// Date (`YYYY-MM-DD`) or UTC timestamp (`YYYY-MM-DDTHH:MM:SSZ`) is malformed or out of order.
    InvalidCausalTimestamp {
        /// Field or record context.
        context: String,
        /// Description of the format or causal-ordering failure.
        detail: String,
    },
    /// Raw file byte length on disk differed from the manifest's `byte_length`.
    ByteLengthMismatch {
        /// Repository-relative source path.
        path: String,
        /// Expected byte length declared in the manifest.
        expected: u64,
        /// Actual byte length read from disk.
        actual: u64,
    },
    /// Raw file SHA-256 digest differed from the manifest's `sha256` pin.
    Sha256Mismatch {
        /// Repository-relative source path.
        path: String,
        /// Expected 64-hex SHA-256 declared in the manifest.
        expected: String,
        /// Actual 64-hex SHA-256 computed from raw file bytes.
        actual: String,
    },
    /// Snapshot `$schema` does not match any recognized `powsec-models` dataset table family.
    UnknownTableSchema {
        /// Observed `$schema` string.
        schema: String,
    },
    /// Snapshot `schema_version` does not match the exact pinned version for its table family.
    IncompatibleTableSchemaVersion {
        /// Table identifier or path.
        context: String,
        /// Exact required `schema_version`.
        expected: &'static str,
        /// Observed `schema_version` in the JSON payload.
        actual: String,
    },
    /// Cross-record domain invariant failed within a dataset snapshot (e.g. Table 4 capability or
    /// `BIP-110` signaling consistency).
    CrossRecordInvariant {
        /// Table and record identifier.
        context: String,
        /// Specific cross-record invariant violation.
        detail: String,
    },
}

impl fmt::Display for DatasetError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::InvalidVerificationPolicy => f.write_str(
                "DatasetVerificationPolicy requires max_json_depth >= 1 and signaling_share_abs_tol in [0.0, 1.0).",
            ),
            Self::UnsafeRelativePath { path } => {
                write!(f, "Unsafe or out-of-scope dataset relative path `{path}`.")
            }
            Self::IoError { path, detail } => {
                write!(f, "Failed reading dataset artifact `{path}`: {detail}")
            }
            Self::WireJson { context, source } => {
                write!(f, "Wire-JSON error in `{context}`: {source}")
            }
            Self::SchemaStructure { context, detail } => {
                write!(f, "Structural contract violation in `{context}`: {detail}")
            }
            Self::IncompatibleManifestContract { observed } => {
                write!(
                    f,
                    "Incompatible dataset manifest contract `{observed}` (expected dataset-manifest.schema.json v0.1.0)."
                )
            }
            Self::InvalidManifestSources { detail } => {
                write!(f, "Invalid dataset manifest sources: {detail}")
            }
            Self::InvalidCausalTimestamp { context, detail } => {
                write!(f, "Invalid causal timestamp in `{context}`: {detail}")
            }
            Self::ByteLengthMismatch {
                path,
                expected,
                actual,
            } => {
                write!(
                    f,
                    "Byte length mismatch for `{path}`: expected {expected}, found {actual}."
                )
            }
            Self::Sha256Mismatch {
                path,
                expected,
                actual,
            } => {
                write!(
                    f,
                    "SHA-256 digest mismatch for `{path}`: expected {expected}, computed {actual}."
                )
            }
            Self::UnknownTableSchema { schema } => {
                write!(f, "Unrecognized dataset table `$schema` `{schema}`.")
            }
            Self::IncompatibleTableSchemaVersion {
                context,
                expected,
                actual,
            } => {
                write!(
                    f,
                    "Incompatible `schema_version` in `{context}`: expected `{expected}`, found `{actual}`."
                )
            }
            Self::CrossRecordInvariant { context, detail } => {
                write!(f, "Cross-record dataset invariant failed in `{context}`: {detail}")
            }
        }
    }
}

impl std::error::Error for DatasetError {}

fn validate_safe_data_rel_path(rel_path: &str) -> Result<(), DatasetError> {
    if rel_path.contains('\\')
        || rel_path.contains('\r')
        || rel_path.contains('\n')
        || !Path::new(rel_path)
            .extension()
            .is_some_and(|ext| ext.eq_ignore_ascii_case("json"))
    {
        return Err(DatasetError::UnsafeRelativePath {
            path: String::from(rel_path),
        });
    }
    let mut parts = rel_path.split('/');
    if parts.next() != Some("data") {
        return Err(DatasetError::UnsafeRelativePath {
            path: String::from(rel_path),
        });
    }
    let mut count = 0_usize;
    for seg in parts {
        count = count.saturating_add(1);
        if seg.is_empty() || seg == "." || seg == ".." {
            return Err(DatasetError::UnsafeRelativePath {
                path: String::from(rel_path),
            });
        }
    }
    if count == 0 {
        return Err(DatasetError::UnsafeRelativePath {
            path: String::from(rel_path),
        });
    }
    Ok(())
}

fn is_leap_year(year: u32) -> bool {
    (year.is_multiple_of(4) && !year.is_multiple_of(100)) || year.is_multiple_of(400)
}

fn parse_uint_ascii(bytes: &[u8]) -> Option<u32> {
    let mut acc = 0_u32;
    for &b in bytes {
        if !b.is_ascii_digit() {
            return None;
        }
        acc = acc.saturating_mul(10).saturating_add(u32::from(b - b'0'));
    }
    Some(acc)
}

pub(crate) fn validate_iso_date_utc(date_str: &str, context: &str) -> Result<(), DatasetError> {
    let b = date_str.as_bytes();
    if b.len() != 10 || b.get(4) != Some(&b'-') || b.get(7) != Some(&b'-') {
        return Err(DatasetError::InvalidCausalTimestamp {
            context: String::from(context),
            detail: format!("expected YYYY-MM-DD date, found `{date_str}`"),
        });
    }
    let year = b.get(0..4).and_then(parse_uint_ascii).unwrap_or(0);
    let month = b.get(5..7).and_then(parse_uint_ascii).unwrap_or(0);
    let day = b.get(8..10).and_then(parse_uint_ascii).unwrap_or(0);
    let max_day = match month {
        1 | 3 | 5 | 7 | 8 | 10 | 12 => 31,
        4 | 6 | 9 | 11 => 30,
        2 if is_leap_year(year) => 29,
        2 => 28,
        _ => 0,
    };
    if year == 0 || !(1..=12).contains(&month) || day == 0 || day > max_day {
        return Err(DatasetError::InvalidCausalTimestamp {
            context: String::from(context),
            detail: format!("out-of-range calendar date `{date_str}`"),
        });
    }
    Ok(())
}

pub(crate) fn validate_rfc3339_utc(ts: &str, context: &str) -> Result<(), DatasetError> {
    let b = ts.as_bytes();
    if b.len() != 20
        || b.get(10) != Some(&b'T')
        || b.get(13) != Some(&b':')
        || b.get(16) != Some(&b':')
        || b.get(19) != Some(&b'Z')
    {
        return Err(DatasetError::InvalidCausalTimestamp {
            context: String::from(context),
            detail: format!("expected YYYY-MM-DDTHH:MM:SSZ UTC timestamp, found `{ts}`"),
        });
    }
    if let Some(date_part) = ts.get(0..10) {
        validate_iso_date_utc(date_part, context)?;
    }
    let hour = b.get(11..13).and_then(parse_uint_ascii);
    let minute = b.get(14..16).and_then(parse_uint_ascii);
    let second = b.get(17..19).and_then(parse_uint_ascii);
    let (Some(h), Some(m), Some(s)) = (hour, minute, second) else {
        return Err(DatasetError::InvalidCausalTimestamp {
            context: String::from(context),
            detail: format!("non-digit time component in `{ts}`"),
        });
    };
    if h > 23 || m > 59 || s > 60 {
        return Err(DatasetError::InvalidCausalTimestamp {
            context: String::from(context),
            detail: format!("out-of-range time component in `{ts}`"),
        });
    }
    Ok(())
}

pub(crate) fn utc_unix_seconds(ts: &str) -> Option<i64> {
    if !ts.is_ascii() || validate_rfc3339_utc(ts, "Unix timestamp").is_err() || &ts[17..19] == "60"
    {
        return None;
    }
    let number = |range: std::ops::Range<usize>| ts[range].parse::<i64>().ok();
    let month = number(5..7)?;
    // Howard Hinnant's days_from_civil: March starts the year, so leap days come last.
    let year = number(0..4)? - i64::from(month <= 2);
    let era = year.div_euclid(400);
    let y = year - era * 400;
    let m = if month > 2 { month - 3 } else { month + 9 };
    let day_of_year = (153 * m + 2) / 5 + number(8..10)? - 1;
    let days = era * 146097 + y * 365 + y / 4 - y / 100 + day_of_year - 719468;
    Some(days * 86400 + number(11..13)? * 3600 + number(14..16)? * 60 + number(17..19)?)
}

pub(crate) fn validate_no_newlines(
    value: &str,
    context: &str,
    field: &str,
) -> Result<(), DatasetError> {
    if value.is_empty() || value.contains('\r') || value.contains('\n') {
        return Err(DatasetError::SchemaStructure {
            context: String::from(context),
            detail: format!("field `{field}` must be non-empty and free of CR/LF characters"),
        });
    }
    Ok(())
}

pub(crate) fn validate_slug_id(
    value: &str,
    context: &str,
    field: &str,
) -> Result<(), DatasetError> {
    let bytes = value.as_bytes();
    let valid_first = bytes
        .first()
        .is_some_and(|b| b.is_ascii_lowercase() || b.is_ascii_digit());
    let valid_rest = bytes
        .iter()
        .all(|b| b.is_ascii_lowercase() || b.is_ascii_digit() || *b == b'-');
    if !(3..=64).contains(&bytes.len()) || !valid_first || !valid_rest {
        return Err(DatasetError::SchemaStructure {
            context: String::from(context),
            detail: format!(
                "field `{field}` value `{value}` must match ^[a-z0-9][a-z0-9-]{{2,63}}$"
            ),
        });
    }
    Ok(())
}

pub(crate) fn validate_min_chars_no_newlines(
    value: &str,
    min_chars: usize,
    context: &str,
    field: &str,
) -> Result<(), DatasetError> {
    if value.contains(['\r', '\n']) || value.chars().count() < min_chars {
        return Err(DatasetError::SchemaStructure {
            context: String::from(context),
            detail: format!(
                "field `{field}` must have at least {min_chars} characters and be free of CR/LF characters"
            ),
        });
    }
    Ok(())
}

pub(crate) fn validate_uppercase_ticker_1_to_6(
    value: &str,
    context: &str,
    field: &str,
) -> Result<(), DatasetError> {
    if !(1..=6).contains(&value.len()) || !value.bytes().all(|b| b.is_ascii_uppercase()) {
        return Err(DatasetError::SchemaStructure {
            context: String::from(context),
            detail: format!("field `{field}` value `{value}` must match ^[A-Z]{{1,6}}$"),
        });
    }
    Ok(())
}

pub(crate) fn validate_https_uri(
    value: &str,
    context: &str,
    field: &str,
) -> Result<(), DatasetError> {
    let has_nonempty_suffix = value
        .strip_prefix("https://")
        .is_some_and(|s| !s.is_empty());
    if !has_nonempty_suffix
        || value.contains(['\r', '\n'])
        || value.chars().any(|c| c.is_whitespace() || c == '\u{feff}')
    {
        return Err(DatasetError::SchemaStructure {
            context: String::from(context),
            detail: format!(
                "field `{field}` value `{value}` must start with https://, have a non-empty suffix, and contain no whitespace"
            ),
        });
    }
    Ok(())
}

fn validate_lower_hex64(value: &str, context: &str, field: &str) -> Result<(), DatasetError> {
    if value.len() != 64
        || !value
            .bytes()
            .all(|b| b.is_ascii_digit() || (b'a'..=b'f').contains(&b))
    {
        return Err(DatasetError::SchemaStructure {
            context: String::from(context),
            detail: format!(
                "field `{field}` must be a 64-character lowercase hexadecimal SHA-256 string"
            ),
        });
    }
    Ok(())
}

pub(crate) fn map_wire<T>(res: Result<T, WireJsonError>, context: &str) -> Result<T, DatasetError> {
    match res {
        Ok(val) => Ok(val),
        Err(source) => Err(DatasetError::WireJson {
            context: String::from(context),
            source,
        }),
    }
}

pub(crate) fn as_obj<'a>(
    val: &'a WireJsonValue,
    context: &str,
) -> Result<&'a BTreeMap<String, WireJsonValue>, DatasetError> {
    map_wire(val.as_object(), context)
}

pub(crate) fn require_field<'a>(
    obj: &'a BTreeMap<String, WireJsonValue>,
    field: &str,
    context: &str,
) -> Result<&'a WireJsonValue, DatasetError> {
    match obj.get(field) {
        Some(v) => Ok(v),
        None => Err(DatasetError::SchemaStructure {
            context: String::from(context),
            detail: format!("missing required field `{field}`"),
        }),
    }
}

pub(crate) fn req_str<'a>(
    obj: &'a BTreeMap<String, WireJsonValue>,
    field: &str,
    context: &str,
) -> Result<&'a str, DatasetError> {
    map_wire(require_field(obj, field, context)?.as_str(), context)
}

pub(crate) fn req_u32(
    obj: &BTreeMap<String, WireJsonValue>,
    field: &str,
    context: &str,
) -> Result<u32, DatasetError> {
    map_wire(require_field(obj, field, context)?.as_u32_exact(), context)
}

fn req_u64(
    obj: &BTreeMap<String, WireJsonValue>,
    field: &str,
    context: &str,
) -> Result<u64, DatasetError> {
    map_wire(require_field(obj, field, context)?.as_u64_exact(), context)
}

pub(crate) fn req_bool(
    obj: &BTreeMap<String, WireJsonValue>,
    field: &str,
    context: &str,
) -> Result<bool, DatasetError> {
    map_wire(require_field(obj, field, context)?.as_bool(), context)
}

pub(crate) fn req_f64(
    obj: &BTreeMap<String, WireJsonValue>,
    field: &str,
    context: &str,
) -> Result<f64, DatasetError> {
    map_wire(require_field(obj, field, context)?.as_f64_finite(), context)
}

pub(crate) fn req_arr<'a>(
    obj: &'a BTreeMap<String, WireJsonValue>,
    field: &str,
    context: &str,
) -> Result<&'a [WireJsonValue], DatasetError> {
    map_wire(require_field(obj, field, context)?.as_array(), context)
}

pub(crate) fn check_closed_keys(
    obj: &BTreeMap<String, WireJsonValue>,
    allowed: &[&str],
    context: &str,
) -> Result<(), DatasetError> {
    for key in obj.keys() {
        if !allowed.contains(&key.as_str()) {
            return Err(DatasetError::SchemaStructure {
                context: String::from(context),
                detail: format!("undeclared property `{key}` violates closed object contract"),
            });
        }
    }
    Ok(())
}

/// Validates a parsed dataset table JSON document against its exact pinned `schema_version` and
/// cross-record causal invariants (`OI-20261213-01` / Gate `M2.1`).
///
/// # Errors
///
/// Returns [`DatasetError`] if `$schema` is unrecognized, `schema_version` does not match the
/// exact pinned contract version, `cutoff_utc` exceeds `manifest_cutoff_utc` (when provided),
/// or any Table 4 capability-evidence or `BIP-110` cross-record invariant is violated.
pub fn verify_dataset_table_value(
    root: &WireJsonValue,
    context: &str,
    manifest_cutoff_utc: Option<&str>,
    policy: &DatasetVerificationPolicy,
) -> Result<(DatasetTableKind, String), DatasetError> {
    policy.validate()?;
    let obj = as_obj(root, context)?;
    let schema_str = req_str(obj, "$schema", context)?;
    let kind = DatasetTableKind::from_schema_id(schema_str)?;
    let actual_ver = req_str(obj, "schema_version", context)?;
    let expected_ver = kind.expected_schema_version();
    if actual_ver != expected_ver {
        return Err(DatasetError::IncompatibleTableSchemaVersion {
            context: String::from(context),
            expected: expected_ver,
            actual: String::from(actual_ver),
        });
    }

    let table_id = req_str(obj, "table_id", context)?;
    validate_slug_id(table_id, context, "table_id")?;

    let table_cutoff = req_str(obj, "cutoff_utc", context)?;
    validate_rfc3339_utc(table_cutoff, context)?;
    if let Some(manifest_cutoff) = manifest_cutoff_utc
        && table_cutoff > manifest_cutoff
    {
        return Err(DatasetError::InvalidCausalTimestamp {
            context: String::from(context),
            detail: format!(
                "table cutoff_utc `{table_cutoff}` exceeds manifest cutoff_utc `{manifest_cutoff}`"
            ),
        });
    }

    if kind == DatasetTableKind::MiningPoolsAndBip110 {
        verify_table4_cross_record_invariants(obj, context, table_cutoff, policy)?;
    } else if kind == DatasetTableKind::CftcCotReleases {
        parse_cftc_cot_releases(root, context).map(|_| ())?;
    }

    Ok((kind, String::from(actual_ver)))
}

pub(crate) fn verify_table4_cross_record_invariants(
    obj: &BTreeMap<String, WireJsonValue>,
    context: &str,
    table_cutoff: &str,
    policy: &DatasetVerificationPolicy,
) -> Result<(), DatasetError> {
    check_closed_keys(
        obj,
        &[
            "$schema",
            "schema_version",
            "table_id",
            "cutoff_utc",
            "null_policy",
            "template_capability_evidence",
            "daily_pool_snapshots",
            "bip110_signaling_windows",
        ],
        context,
    )?;

    let null_policy = req_str(obj, "null_policy", context)?;
    validate_min_chars_no_newlines(null_policy, 3, context, "null_policy")?;
    let table_cutoff_secs =
        utc_unix_seconds(table_cutoff).ok_or_else(|| DatasetError::InvalidCausalTimestamp {
            context: String::from(context),
            detail: format!("table cutoff_utc `{table_cutoff}` is invalid or uses leap second"),
        })?;
    let cutoff_ms = table_cutoff_secs.checked_mul(1000).ok_or_else(|| {
        DatasetError::InvalidCausalTimestamp {
            context: String::from(context),
            detail: format!("table cutoff_utc `{table_cutoff}` overflows millisecond range"),
        }
    })?;

    // 1. Validate `template_capability_evidence`: unique (pool_id, protocol), https:// URI,
    //    `source_published_utc <= table_cutoff`, and strict next-UTC-day `eligible_from_date_utc > pub_day`.
    let evidence_arr = req_arr(obj, "template_capability_evidence", context)?;
    let mut eligible_dates: BTreeMap<(String, TemplateCapabilityProtocol), String> =
        BTreeMap::new();
    for (idx, item) in evidence_arr.iter().enumerate() {
        let ev_ctx = format!("{context}:template_capability_evidence[{idx}]");
        let ev = as_obj(item, &ev_ctx)?;
        check_closed_keys(
            ev,
            &[
                "pool_id",
                "protocol",
                "source_published_utc",
                "eligible_from_date_utc",
                "source_uri",
            ],
            &ev_ctx,
        )?;
        let pool_id = req_str(ev, "pool_id", &ev_ctx)?;
        validate_slug_id(pool_id, &ev_ctx, "pool_id")?;
        let protocol =
            TemplateCapabilityProtocol::from_wire_str(req_str(ev, "protocol", &ev_ctx)?, &ev_ctx)?;
        let published_utc = req_str(ev, "source_published_utc", &ev_ctx)?;
        let published_secs =
            utc_unix_seconds(published_utc).ok_or_else(|| DatasetError::InvalidCausalTimestamp {
                context: ev_ctx.clone(),
                detail: format!(
                    "capability evidence source_published_utc `{published_utc}` is invalid or uses leap second"
                ),
            })?;
        let source_published_ms =
            published_secs
                .checked_mul(1000)
                .ok_or_else(|| DatasetError::InvalidCausalTimestamp {
                    context: ev_ctx.clone(),
                    detail: format!(
                        "capability evidence source_published_utc `{published_utc}` overflows millisecond range"
                    ),
                })?;
        if source_published_ms > cutoff_ms {
            return Err(DatasetError::CrossRecordInvariant {
                context: ev_ctx,
                detail: format!(
                    "capability evidence source_published_utc `{published_utc}` exceeds cutoff_utc `{table_cutoff}`"
                ),
            });
        }
        let eligible_from = req_str(ev, "eligible_from_date_utc", &ev_ctx)?;
        let eligible_day = iso_date_epoch_days(eligible_from, &ev_ctx)?;
        let pub_day = published_utc.get(0..10).unwrap_or("");
        let pub_epoch_day = iso_date_epoch_days(pub_day, &ev_ctx)?;
        if eligible_day != pub_epoch_day + 1 {
            return Err(DatasetError::CrossRecordInvariant {
                context: ev_ctx,
                detail: format!(
                    "eligible_from_date_utc `{eligible_from}` must equal the first complete UTC day after source_published_utc day `{pub_day}`"
                ),
            });
        }
        let source_uri = req_str(ev, "source_uri", &ev_ctx)?;
        validate_https_uri(source_uri, &ev_ctx, "source_uri")?;
        let key = (String::from(pool_id), protocol);
        if eligible_dates.contains_key(&key) {
            return Err(DatasetError::CrossRecordInvariant {
                context: ev_ctx,
                detail: format!(
                    "duplicate template_capability_evidence entry for (`{pool_id}`, `{protocol}`)"
                ),
            });
        }
        eligible_dates.insert(key, String::from(eligible_from));
    }

    // 2. Validate `daily_pool_snapshots`: closed keys (rejecting retired filtering flags),
    //    same-day monotonic clock bounds, block sum & 6-decimal share conservation,
    //    exact integer named-entity strict-majority / NC_51, and dated capability joins.
    let days_arr = req_arr(obj, "daily_pool_snapshots", context)?;
    let mut prev_snapshot_as_of_ms: Option<i64> = None;
    for (day_idx, day_val) in days_arr.iter().enumerate() {
        let day_ctx = format!("{context}:daily_pool_snapshots[{day_idx}]");
        let day = as_obj(day_val, &day_ctx)?;
        check_closed_keys(
            day,
            &[
                "date_utc",
                "as_of_utc",
                "block_height_start",
                "block_height_end",
                "total_blocks",
                "pools",
                "hhi_entity_lower_bound",
                "hhi_entity_upper_bound_disjoint",
                "hhi_entity_upper_bound",
                "entity_nakamoto_coefficient_51",
                "no_entity_majority",
            ],
            &day_ctx,
        )?;
        let date_utc = req_str(day, "date_utc", &day_ctx)?;
        validate_iso_date_utc(date_utc, &day_ctx)?;
        let as_of_utc = req_str(day, "as_of_utc", &day_ctx)?;
        let as_of_secs =
            utc_unix_seconds(as_of_utc).ok_or_else(|| DatasetError::InvalidCausalTimestamp {
                context: day_ctx.clone(),
                detail: format!(
                    "daily snapshot as_of_utc `{as_of_utc}` is invalid or uses leap second"
                ),
            })?;
        let snapshot_as_of_ms =
            as_of_secs
                .checked_mul(1000)
                .ok_or_else(|| DatasetError::InvalidCausalTimestamp {
                    context: day_ctx.clone(),
                    detail: format!(
                        "daily snapshot as_of_utc `{as_of_utc}` overflows millisecond range"
                    ),
                })?;
        if snapshot_as_of_ms > cutoff_ms {
            return Err(DatasetError::InvalidCausalTimestamp {
                context: day_ctx,
                detail: format!(
                    "daily snapshot as_of_utc `{as_of_utc}` exceeds cutoff_utc `{table_cutoff}`"
                ),
            });
        }
        if as_of_utc.get(0..10) != Some(date_utc) {
            return Err(DatasetError::InvalidCausalTimestamp {
                context: day_ctx,
                detail: format!(
                    "daily snapshot as_of_utc `{as_of_utc}` must fall on date_utc `{date_utc}`"
                ),
            });
        }
        if let Some(prev_ms) = prev_snapshot_as_of_ms
            && snapshot_as_of_ms < prev_ms
        {
            return Err(DatasetError::InvalidCausalTimestamp {
                context: day_ctx,
                detail: format!(
                    "daily snapshot as_of_utc `{as_of_utc}` decreases relative to previous snapshot"
                ),
            });
        }
        prev_snapshot_as_of_ms = Some(snapshot_as_of_ms);

        let total_blocks = req_u32(day, "total_blocks", &day_ctx)?;
        if total_blocks == 0 {
            return Err(DatasetError::CrossRecordInvariant {
                context: day_ctx,
                detail: String::from("daily snapshot requires total_blocks >= 1"),
            });
        }
        let tot = u64::from(total_blocks);
        let pools_arr = req_arr(day, "pools", &day_ctx)?;
        let mut block_sum = 0_u64;
        let mut ppm_sum = 0_u64;
        let mut base_ppm_sum = 0_u64;
        let mut max_blocks_mined = 0_u32;
        let mut shares_ppm: Vec<(u32, u64, u64)> = Vec::with_capacity(pools_arr.len());
        let mut named_entity_blocks: BTreeMap<String, u64> = BTreeMap::new();
        for (p_idx, p_val) in pools_arr.iter().enumerate() {
            let p_ctx = format!("{day_ctx}:pools[{p_idx}]");
            let pool = as_obj(p_val, &p_ctx)?;
            check_closed_keys(
                pool,
                &[
                    "pool_id",
                    "beneficial_entity_id",
                    "is_residual_bucket",
                    "blocks_mined",
                    "pool_block_share",
                    "template_protocol",
                ],
                &p_ctx,
            )?;
            let pool_id = req_str(pool, "pool_id", &p_ctx)?;
            validate_slug_id(pool_id, &p_ctx, "pool_id")?;
            let beneficial_entity_id = req_str(pool, "beneficial_entity_id", &p_ctx)?;
            validate_slug_id(beneficial_entity_id, &p_ctx, "beneficial_entity_id")?;
            let is_residual = req_bool(pool, "is_residual_bucket", &p_ctx)?;
            let blocks_mined = req_u32(pool, "blocks_mined", &p_ctx)?;
            block_sum = block_sum.saturating_add(u64::from(blocks_mined));
            max_blocks_mined = max_blocks_mined.max(blocks_mined);
            if !is_residual {
                let entry = named_entity_blocks
                    .entry(String::from(beneficial_entity_id))
                    .or_insert(0);
                *entry = entry.saturating_add(u64::from(blocks_mined));
            }

            let share = req_f64(pool, "pool_block_share", &p_ctx)?;
            if !(0.0..=1.0).contains(&share) {
                return Err(DatasetError::SchemaStructure {
                    context: p_ctx,
                    detail: format!("pool_block_share `{share}` must be finite and in [0.0, 1.0]"),
                });
            }
            let ppm_f = libm::rint(share * 1_000_000.0);
            #[allow(clippy::cast_possible_truncation, clippy::cast_sign_loss)]
            let ppm = ppm_f as u64;
            #[allow(clippy::cast_precision_loss)]
            let reconstructed = (ppm as f64) / 1_000_000.0;
            if reconstructed.to_bits() != share.to_bits() {
                return Err(DatasetError::CrossRecordInvariant {
                    context: p_ctx,
                    detail: format!(
                        "pool_block_share `{share}` is not an exact 6-decimal IEEE-754 value"
                    ),
                });
            }
            let num = u64::from(blocks_mined) * 1_000_000_u64;
            let mut base_ppm = num / tot;
            let rem = num % tot;
            if rem * 2 > tot || (rem * 2 == tot && (base_ppm & 1) == 1) {
                base_ppm += 1;
            }
            ppm_sum = ppm_sum.saturating_add(ppm);
            base_ppm_sum = base_ppm_sum.saturating_add(base_ppm);
            shares_ppm.push((blocks_mined, ppm, base_ppm));

            let proto_val = require_field(pool, "template_protocol", &p_ctx)?;
            if !proto_val.is_null() {
                let proto_raw = map_wire(proto_val.as_str(), &p_ctx)?;
                if is_residual {
                    return Err(DatasetError::SchemaStructure {
                        context: p_ctx,
                        detail: format!(
                            "invalid template_protocol `{proto_raw}` (residual={is_residual})"
                        ),
                    });
                }
                let proto = TemplateCapabilityProtocol::from_wire_str(proto_raw, &p_ctx)?;
                let lookup_key = (String::from(pool_id), proto);
                let Some(eligible_from) = eligible_dates.get(&lookup_key) else {
                    return Err(DatasetError::CrossRecordInvariant {
                        context: p_ctx,
                        detail: format!(
                            "pool `{pool_id}` cites template_protocol `{proto}` without matching template_capability_evidence"
                        ),
                    });
                };
                // as_of_utc falls on date_utc >= eligible_from, at least one UTC day after publication day.
                if date_utc < eligible_from.as_str() {
                    return Err(DatasetError::CrossRecordInvariant {
                        context: p_ctx,
                        detail: format!(
                            "pool `{pool_id}` cites `{proto}` on `{date_utc}` before eligible_from_date_utc `{eligible_from}`"
                        ),
                    });
                }
            }
        }
        if block_sum != tot {
            return Err(DatasetError::CrossRecordInvariant {
                context: day_ctx,
                detail: format!(
                    "sum of pools[].blocks_mined ({block_sum}) differs from total_blocks ({total_blocks})"
                ),
            });
        }
        if ppm_sum != 1_000_000 {
            return Err(DatasetError::CrossRecordInvariant {
                context: day_ctx,
                detail: format!(
                    "sum of 6-decimal pool_block_share ppm ({ppm_sum}) differs from 1_000_000"
                ),
            });
        }
        let remainder_delta = 1_000_000_i128 - i128::from(base_ppm_sum);
        let mut adjusted_count = 0_usize;
        for (blocks_mined, ppm, base_ppm) in shares_ppm {
            if ppm != base_ppm {
                adjusted_count += 1;
                let diff = i128::from(ppm) - i128::from(base_ppm);
                if blocks_mined != max_blocks_mined || diff != remainder_delta {
                    return Err(DatasetError::CrossRecordInvariant {
                        context: day_ctx,
                        detail: format!(
                            "pool_block_share rounding adjustment violates largest-pool remainder rule (diff={diff}, expected={remainder_delta}, blocks={blocks_mined}, max={max_blocks_mined})"
                        ),
                    });
                }
            }
        }
        if remainder_delta != 0 && adjusted_count != 1 {
            return Err(DatasetError::CrossRecordInvariant {
                context: day_ctx,
                detail: format!(
                    "expected exactly one largest-pool rounding adjustment of {remainder_delta} ppm"
                ),
            });
        }

        let no_entity_majority = req_bool(day, "no_entity_majority", &day_ctx)?;
        let nc51_raw = require_field(day, "entity_nakamoto_coefficient_51", &day_ctx)?;
        let nc51 = if nc51_raw.is_null() {
            None
        } else {
            Some(map_wire(nc51_raw.as_u32_exact(), &day_ctx)?)
        };
        let mut entity_totals: Vec<u64> = named_entity_blocks.into_values().collect();
        entity_totals.sort_unstable_by(|a, b| b.cmp(a));
        let named_sum: u64 = entity_totals.iter().sum();
        if named_sum * 2 <= tot {
            if !no_entity_majority || nc51.is_some() {
                return Err(DatasetError::CrossRecordInvariant {
                    context: day_ctx,
                    detail: format!(
                        "named entity blocks ({named_sum}) <= 50% of total_blocks ({tot}) requires no_entity_majority=true and null entity_nakamoto_coefficient_51"
                    ),
                });
            }
        } else {
            let mut running = 0_u64;
            let mut expected_k: Option<u32> = None;
            for (idx, ent_blocks) in entity_totals.iter().enumerate() {
                running = running.saturating_add(*ent_blocks);
                if running * 2 > tot {
                    expected_k = u32::try_from(idx + 1).ok();
                    break;
                }
            }
            if no_entity_majority || nc51 != expected_k {
                return Err(DatasetError::CrossRecordInvariant {
                    context: day_ctx,
                    detail: format!(
                        "expected no_entity_majority=false and entity_nakamoto_coefficient_51={expected_k:?} for named block distribution against total_blocks={tot}"
                    ),
                });
            }
        }
    }

    // 3. Validate `bip110_signaling_windows`: share arithmetic and inherited chain invalidity
    //    across windows after a failed `MUST_SIGNAL` or previously invalidated epoch.
    let windows_arr = req_arr(obj, "bip110_signaling_windows", context)?;
    let mut prev_end_height: Option<u32> = None;
    let mut chain_invalidated = false;
    for (w_idx, w_val) in windows_arr.iter().enumerate() {
        let w_ctx = format!("{context}:bip110_signaling_windows[{w_idx}]");
        let win = as_obj(w_val, &w_ctx)?;
        check_closed_keys(
            win,
            &[
                "window_id",
                "start_height",
                "end_height",
                "deployment_state",
                "window_blocks",
                "signaling_blocks",
                "signaling_share",
                "activation_threshold",
                "mainnet_chain_valid_under_bip110",
                "as_of_utc",
            ],
            &w_ctx,
        )?;
        let window_id = req_str(win, "window_id", &w_ctx)?;
        validate_slug_id(window_id, &w_ctx, "window_id")?;
        let start_height = req_u32(win, "start_height", &w_ctx)?;
        let end_height = req_u32(win, "end_height", &w_ctx)?;
        if end_height < start_height {
            return Err(DatasetError::CrossRecordInvariant {
                context: w_ctx,
                detail: format!("end_height ({end_height}) < start_height ({start_height})"),
            });
        }
        if let Some(prev_end) = prev_end_height
            && start_height <= prev_end
        {
            return Err(DatasetError::CrossRecordInvariant {
                context: w_ctx,
                detail: format!(
                    "window start_height ({start_height}) must strictly follow previous end_height ({prev_end})"
                ),
            });
        }
        prev_end_height = Some(end_height);

        let state = req_str(win, "deployment_state", &w_ctx)?;
        let window_blocks = req_u32(win, "window_blocks", &w_ctx)?;
        let signaling_blocks = req_u32(win, "signaling_blocks", &w_ctx)?;
        if window_blocks == 0 || signaling_blocks > window_blocks {
            return Err(DatasetError::CrossRecordInvariant {
                context: w_ctx,
                detail: format!(
                    "invalid signaling block counts {signaling_blocks}/{window_blocks}"
                ),
            });
        }
        let signaling_share = req_f64(win, "signaling_share", &w_ctx)?;
        let expected_share = f64::from(signaling_blocks) / f64::from(window_blocks);
        if (expected_share - signaling_share).abs() > policy.signaling_share_abs_tol {
            return Err(DatasetError::CrossRecordInvariant {
                context: w_ctx,
                detail: format!(
                    "signaling_share ({signaling_share}) disagrees with {signaling_blocks}/{window_blocks} ({expected_share})"
                ),
            });
        }
        let as_of_utc = req_str(win, "as_of_utc", &w_ctx)?;
        validate_rfc3339_utc(as_of_utc, &w_ctx)?;
        if as_of_utc > table_cutoff {
            return Err(DatasetError::InvalidCausalTimestamp {
                context: w_ctx,
                detail: format!(
                    "signaling window as_of_utc `{as_of_utc}` exceeds cutoff_utc `{table_cutoff}`"
                ),
            });
        }

        let chain_valid = req_bool(win, "mainnet_chain_valid_under_bip110", &w_ctx)?;
        if state == "MUST_SIGNAL" && signaling_blocks < window_blocks && chain_valid {
            return Err(DatasetError::CrossRecordInvariant {
                context: w_ctx,
                detail: String::from(
                    "failed MUST_SIGNAL window cannot mark mainnet_chain_valid_under_bip110 = true",
                ),
            });
        }
        if chain_invalidated && chain_valid {
            return Err(DatasetError::CrossRecordInvariant {
                context: w_ctx,
                detail: String::from(
                    "subsequent window cannot restore mainnet_chain_valid_under_bip110 = true after chain invalidity",
                ),
            });
        }
        // Earlier check already rejected MUST_SIGNAL windows with signaling_blocks < window_blocks
        // and chain_valid == true, so `!chain_valid` captures every invalidation case.
        if !chain_valid {
            chain_invalidated = true;
        }
    }

    Ok(())
}

fn read_pinned_source(
    repo_root: &Path,
    path: &str,
    expected_len: u64,
    expected_sha: &str,
) -> Result<Vec<u8>, DatasetError> {
    let raw_bytes = match fs::read(repo_root.join(path)) {
        Ok(bytes) => bytes,
        Err(err) => {
            return Err(DatasetError::IoError {
                path: String::from(path),
                detail: err.to_string(),
            });
        }
    };
    let actual_len = u64::try_from(raw_bytes.len()).unwrap_or(u64::MAX);
    if actual_len != expected_len {
        return Err(DatasetError::ByteLengthMismatch {
            path: String::from(path),
            expected: expected_len,
            actual: actual_len,
        });
    }
    let actual_sha = sha256_hex(&raw_bytes);
    if actual_sha != expected_sha {
        return Err(DatasetError::Sha256Mismatch {
            path: String::from(path),
            expected: String::from(expected_sha),
            actual: actual_sha,
        });
    }
    Ok(raw_bytes)
}

/// Loads a `dataset-manifest.schema.json` file relative to `repo_root`, verifies its contract,
/// checks raw-file byte lengths and SHA-256 digests for every declared source snapshot, and
/// validates each pinned snapshot's exact `schema_version` and cross-record invariants.
///
/// # Errors
///
/// Returns [`DatasetError`] on unsafe relative paths, I/O errors, wire-JSON syntax/duplicate-key
/// or fractional-integer violations, manifest contract or causal-window violations, byte-length or
/// SHA-256 pin mismatches, incompatible table `schema_version`, or cross-record invariant errors.
pub fn verify_dataset_manifest_file(
    repo_root: &Path,
    manifest_rel_path: &str,
    policy: &DatasetVerificationPolicy,
) -> Result<VerifiedDatasetManifest, DatasetError> {
    policy.validate()?;
    validate_safe_data_rel_path(manifest_rel_path)?;

    let manifest_full_path = repo_root.join(manifest_rel_path);
    let manifest_bytes = match fs::read(&manifest_full_path) {
        Ok(bytes) => bytes,
        Err(err) => {
            return Err(DatasetError::IoError {
                path: String::from(manifest_rel_path),
                detail: err.to_string(),
            });
        }
    };
    let manifest_sha256 = sha256_hex(&manifest_bytes);
    let root = map_wire(
        parse_wire_json_bytes(&manifest_bytes, policy.max_json_depth),
        manifest_rel_path,
    )?;
    let obj = as_obj(&root, manifest_rel_path)?;

    check_closed_keys(
        obj,
        &[
            "$schema",
            "manifest_version",
            "manifest_id",
            "dataset_mode",
            "cutoff_utc",
            "description",
            "sources",
        ],
        manifest_rel_path,
    )?;

    let schema_str = req_str(obj, "$schema", manifest_rel_path)?;
    if !matches!(
        schema_str,
        "dataset-manifest.schema.json" | "urn:powsec-models:schema:dataset-manifest:1"
    ) {
        return Err(DatasetError::IncompatibleManifestContract {
            observed: String::from(schema_str),
        });
    }

    let manifest_version = req_str(obj, "manifest_version", manifest_rel_path)?;
    if manifest_version != "0.1.0" {
        return Err(DatasetError::IncompatibleManifestContract {
            observed: String::from(manifest_version),
        });
    }

    let manifest_id = req_str(obj, "manifest_id", manifest_rel_path)?;
    validate_no_newlines(manifest_id, manifest_rel_path, "manifest_id")?;

    let description = req_str(obj, "description", manifest_rel_path)?;
    validate_no_newlines(description, manifest_rel_path, "description")?;

    let dataset_mode = match req_str(obj, "dataset_mode", manifest_rel_path)? {
        "synthetic" => DatasetMode::Synthetic,
        "empirical" => DatasetMode::Empirical,
        other => {
            return Err(DatasetError::SchemaStructure {
                context: String::from(manifest_rel_path),
                detail: format!("invalid dataset_mode `{other}`"),
            });
        }
    };

    let cutoff_utc = req_str(obj, "cutoff_utc", manifest_rel_path)?;
    validate_rfc3339_utc(cutoff_utc, manifest_rel_path)?;

    let sources_arr = req_arr(obj, "sources", manifest_rel_path)?;
    if dataset_mode == DatasetMode::Empirical && sources_arr.is_empty() {
        return Err(DatasetError::InvalidManifestSources {
            detail: String::from("empirical dataset manifest must declare at least one source"),
        });
    }

    let mut seen_ids = BTreeSet::new();
    let mut seen_paths = BTreeSet::new();
    let mut verified_sources = Vec::with_capacity(sources_arr.len());

    for (idx, item) in sources_arr.iter().enumerate() {
        let src_ctx = format!("{manifest_rel_path}:sources[{idx}]");
        let src_obj = as_obj(item, &src_ctx)?;
        check_closed_keys(
            src_obj,
            &[
                "source_id",
                "path",
                "primary_source_uri",
                "observation_window_start_utc",
                "observation_window_end_utc",
                "as_of_utc",
                "byte_length",
                "sha256",
            ],
            &src_ctx,
        )?;
        let source_id = req_str(src_obj, "source_id", &src_ctx)?;
        validate_no_newlines(source_id, &src_ctx, "source_id")?;
        if !seen_ids.insert(String::from(source_id)) {
            return Err(DatasetError::InvalidManifestSources {
                detail: format!("duplicate source_id `{source_id}`"),
            });
        }

        let src_path = req_str(src_obj, "path", &src_ctx)?;
        validate_safe_data_rel_path(src_path)?;
        if !seen_paths.insert(String::from(src_path)) {
            return Err(DatasetError::InvalidManifestSources {
                detail: format!("duplicate source path `{src_path}`"),
            });
        }

        let primary_uri = req_str(src_obj, "primary_source_uri", &src_ctx)?;
        validate_no_newlines(primary_uri, &src_ctx, "primary_source_uri")?;
        if !primary_uri.starts_with("https://") {
            return Err(DatasetError::SchemaStructure {
                context: src_ctx,
                detail: format!("primary_source_uri `{primary_uri}` must start with https://"),
            });
        }

        let win_start = req_str(src_obj, "observation_window_start_utc", &src_ctx)?;
        let win_end = req_str(src_obj, "observation_window_end_utc", &src_ctx)?;
        let as_of_utc = req_str(src_obj, "as_of_utc", &src_ctx)?;
        validate_rfc3339_utc(win_start, &src_ctx)?;
        validate_rfc3339_utc(win_end, &src_ctx)?;
        validate_rfc3339_utc(as_of_utc, &src_ctx)?;
        if win_start > win_end || win_end > as_of_utc || as_of_utc > cutoff_utc {
            return Err(DatasetError::InvalidCausalTimestamp {
                context: src_ctx,
                detail: format!(
                    "causal window ordering violated: start `{win_start}` <= end `{win_end}` <= as_of `{as_of_utc}` <= cutoff `{cutoff_utc}` required"
                ),
            });
        }

        let expected_len = req_u64(src_obj, "byte_length", &src_ctx)?;
        if expected_len == 0 {
            return Err(DatasetError::SchemaStructure {
                context: src_ctx,
                detail: String::from("source byte_length must be >= 1"),
            });
        }
        let expected_sha = req_str(src_obj, "sha256", &src_ctx)?;
        validate_lower_hex64(expected_sha, &src_ctx, "sha256")?;

        let raw_bytes = read_pinned_source(repo_root, src_path, expected_len, expected_sha)?;
        let table_val = map_wire(
            parse_wire_json_bytes(&raw_bytes, policy.max_json_depth),
            src_path,
        )?;
        let (table_kind, schema_version) =
            verify_dataset_table_value(&table_val, src_path, Some(cutoff_utc), policy)?;

        verified_sources.push(VerifiedDatasetSource {
            source_id: String::from(source_id),
            path: String::from(src_path),
            table_kind,
            schema_version,
            byte_length: expected_len,
            sha256: String::from(expected_sha),
        });
    }

    Ok(VerifiedDatasetManifest {
        manifest_id: String::from(manifest_id),
        manifest_version: String::from(manifest_version),
        dataset_mode,
        cutoff_utc: String::from(cutoff_utc),
        manifest_sha256,
        sources: verified_sources,
    })
}

/// Target identity for a disclosed BTC sale total, independent of the filing that released it.
#[derive(Debug, Clone, PartialEq, Eq, PartialOrd, Ord)]
pub struct TreasurySaleWindowKey {
    /// Zero-padded SEC Central Index Key of the treasury issuer, not the submitter's CIK.
    pub issuer_cik: String,
    /// First included calendar date (`YYYY-MM-DD`), as reported.
    pub start_date_utc: String,
    /// Last included calendar date (`YYYY-MM-DD`), as reported.
    pub end_date_utc: String,
}

/// One Form 8-K disclosure of incremental BTC sales over an inclusive date interval.
#[derive(Debug, Clone, PartialEq)]
pub struct TreasurySaleDisclosure {
    /// SEC accession number of the filing that disclosed the total.
    pub accession_number: String,
    /// BTC sold as reported, eligible at the filing's SEC acceptance time.
    pub observation: ReleasedObservation<TreasurySaleWindowKey>,
}

fn is_valid_sec_cik(cik: &str) -> bool {
    cik.len() == 10 && cik.bytes().all(|b| b.is_ascii_digit())
}

fn is_valid_sec_accession(accession: &str) -> bool {
    accession.len() == 20
        && accession.bytes().enumerate().all(|(i, b)| {
            if matches!(i, 10 | 13) {
                b == b'-'
            } else {
                b.is_ascii_digit()
            }
        })
}

pub(crate) fn load_verified_empirical_table_from_manifest(
    repo_root: &Path,
    manifest: &VerifiedDatasetManifest,
    policy: &DatasetVerificationPolicy,
    expected_kind: DatasetTableKind,
    table_label: &str,
) -> Result<(VerifiedDatasetSource, WireJsonValue), DatasetError> {
    let mut matching = manifest
        .sources
        .iter()
        .filter(|source| source.table_kind == expected_kind);
    let source = matching
        .next()
        .filter(|_| manifest.dataset_mode == DatasetMode::Empirical && matching.next().is_none())
        .ok_or_else(|| DatasetError::InvalidManifestSources {
            detail: format!("expected an empirical manifest with exactly one {table_label} source"),
        })?;
    let bytes = read_pinned_source(repo_root, &source.path, source.byte_length, &source.sha256)?;
    let table = map_wire(
        parse_wire_json_bytes(&bytes, policy.max_json_depth),
        &source.path,
    )?;
    Ok((source.clone(), table))
}

pub(crate) fn load_verified_empirical_table_value(
    repo_root: &Path,
    manifest_rel_path: &str,
    policy: &DatasetVerificationPolicy,
    expected_kind: DatasetTableKind,
    table_label: &str,
) -> Result<(String, WireJsonValue), DatasetError> {
    let manifest = verify_dataset_manifest_file(repo_root, manifest_rel_path, policy)?;
    let (source, table) = load_verified_empirical_table_from_manifest(
        repo_root,
        &manifest,
        policy,
        expected_kind,
        table_label,
    )?;
    Ok((source.path, table))
}

/// Extracts native BTC sale windows from the sole Table 6 snapshot in an empirical manifest.
///
/// Verifies all manifest pins, then rechecks the Table 6 bytes it parses. A window is not a
/// daily series, and empty disclosure arrays contribute no observations, including no zeros.
/// Different accessions for the same target remain separate records: resolve any revisions
/// explicitly before alignment if more than one has been released. Records retain snapshot order.
/// The result covers the selected vintage; callers must apply their own evaluation cutoff.
///
/// # Errors
///
/// Returns [`DatasetError`] for manifest or pin failures, missing or multiple Table 6 sources,
/// or invalid extracted fields, window or release chronology, or repeated keys in one accession.
pub fn load_verified_treasury_sale_windows(
    repo_root: &Path,
    manifest_rel_path: &str,
    policy: &DatasetVerificationPolicy,
) -> Result<Vec<TreasurySaleDisclosure>, DatasetError> {
    let (source_path, table) = load_verified_empirical_table_value(
        repo_root,
        manifest_rel_path,
        policy,
        DatasetTableKind::CorporateTreasuriesMnav,
        "Table 6",
    )?;
    parse_treasury_sale_windows(&table, &source_path)
}

fn parse_treasury_sale_windows(
    table: &WireJsonValue,
    context: &str,
) -> Result<Vec<TreasurySaleDisclosure>, DatasetError> {
    let table = as_obj(table, context)?;
    let cutoff = req_str(table, "cutoff_utc", context)?;
    let mut result = Vec::new();
    let mut seen = BTreeSet::new();
    for (index, filing) in req_arr(table, "filings", context)?.iter().enumerate() {
        let filing_ctx = format!("{context}:filings[{index}]");
        let filing = as_obj(filing, &filing_ctx)?;
        let windows = req_arr(filing, "disclosed_sale_windows", &filing_ctx)?;
        if windows.is_empty() {
            continue;
        }
        let cik = req_str(filing, "cik", &filing_ctx)?;
        let accession = req_str(filing, "accession_number", &filing_ctx)?;
        if req_str(filing, "form_type", &filing_ctx)? != "8-K"
            || !is_valid_sec_cik(cik)
            || !is_valid_sec_accession(accession)
        {
            return Err(DatasetError::SchemaStructure {
                context: filing_ctx,
                detail: String::from("sale windows require Form 8-K with valid CIK and accession"),
            });
        }
        let acceptance = req_str(filing, "as_of_utc", &filing_ctx)?;
        let released_at_ms = utc_unix_seconds(acceptance)
            .filter(|_| acceptance <= cutoff)
            .ok_or_else(|| DatasetError::InvalidCausalTimestamp {
                context: filing_ctx.clone(),
                detail: String::from(
                    "invalid SEC acceptance time or acceptance after table cutoff",
                ),
            })?
            * 1000;
        for (window_index, window) in windows.iter().enumerate() {
            let window_ctx = format!("{filing_ctx}:disclosed_sale_windows[{window_index}]");
            let window = as_obj(window, &window_ctx)?;
            let start = req_str(window, "window_start_date_utc", &window_ctx)?;
            let end = req_str(window, "window_end_date_utc", &window_ctx)?;
            validate_iso_date_utc(start, &window_ctx)?;
            validate_iso_date_utc(end, &window_ctx)?;
            if start > end || end > &acceptance[..10] {
                return Err(DatasetError::InvalidCausalTimestamp {
                    context: window_ctx,
                    detail: String::from(
                        "sale window dates must be ordered and not follow acceptance",
                    ),
                });
            }
            let btc_sold = req_f64(window, "btc_sold", &window_ctx)?;
            if btc_sold <= 0.0 || !seen.insert((accession, cik, start, end)) {
                return Err(DatasetError::CrossRecordInvariant {
                    context: window_ctx,
                    detail: String::from(
                        "sale total must be positive and the target unique within the accession",
                    ),
                });
            }
            result.push(TreasurySaleDisclosure {
                accession_number: String::from(accession),
                observation: ReleasedObservation {
                    key: TreasurySaleWindowKey {
                        issuer_cik: String::from(cik),
                        start_date_utc: String::from(start),
                        end_date_utc: String::from(end),
                    },
                    released_at_ms,
                    value: Some(btc_sold),
                },
            });
        }
    }
    Ok(result)
}

/// Canonical listed-miner ticker symbols declared by `public-miners-filings.schema.json`.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub enum MinerTicker {
    /// MARA Holdings, Inc. (`MARA`).
    Mara,
    /// CleanSpark, Inc. (`CLSK`).
    Clsk,
    /// Riot Platforms, Inc. (`RIOT`).
    Riot,
    /// Core Scientific, Inc. (`CORZ`).
    Corz,
    /// IREN Limited (`IREN`).
    Iren,
    /// Cipher Mining Inc. (`CIFR`).
    Cifr,
    /// TeraWulf Inc. (`WULF`).
    Wulf,
    /// Bitfarms Ltd. (`BITF`).
    Bitf,
    /// Hut 8 Corp. / predecessor Hut 8 Mining Corp. (`HUT`).
    Hut,
}

impl MinerTicker {
    /// Canonical uppercase ticker symbol as stored in Table 3 JSON snapshots.
    #[must_use]
    pub const fn as_str(self) -> &'static str {
        match self {
            Self::Mara => "MARA",
            Self::Clsk => "CLSK",
            Self::Riot => "RIOT",
            Self::Corz => "CORZ",
            Self::Iren => "IREN",
            Self::Cifr => "CIFR",
            Self::Wulf => "WULF",
            Self::Bitf => "BITF",
            Self::Hut => "HUT",
        }
    }

    /// Parses a Table 3 ticker string into its canonical [`MinerTicker`] variant.
    #[must_use]
    pub fn parse(value: &str) -> Option<Self> {
        match value {
            "MARA" => Some(Self::Mara),
            "CLSK" => Some(Self::Clsk),
            "RIOT" => Some(Self::Riot),
            "CORZ" => Some(Self::Corz),
            "IREN" => Some(Self::Iren),
            "CIFR" => Some(Self::Cifr),
            "WULF" => Some(Self::Wulf),
            "BITF" => Some(Self::Bitf),
            "HUT" => Some(Self::Hut),
            _ => None,
        }
    }
}

impl fmt::Display for MinerTicker {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(self.as_str())
    }
}

/// SEC EDGAR periodic and current form types permitted in Table 3 `filings` records.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub enum MinerSecFormType {
    /// Quarterly domestic report (`10-Q`).
    Form10Q,
    /// Annual domestic report (`10-K`).
    Form10K,
    /// Annual foreign private issuer report (`20-F`).
    Form20F,
    /// Annual MJDS Canadian issuer report (`40-F`).
    Form40F,
    /// Foreign private issuer interim/current report (`6-K`).
    Form6K,
    /// Domestic current report (`8-K`).
    Form8K,
}

impl MinerSecFormType {
    /// Canonical SEC EDGAR form designator string.
    #[must_use]
    pub const fn as_str(self) -> &'static str {
        match self {
            Self::Form10Q => "10-Q",
            Self::Form10K => "10-K",
            Self::Form20F => "20-F",
            Self::Form40F => "40-F",
            Self::Form6K => "6-K",
            Self::Form8K => "8-K",
        }
    }

    /// Parses a Table 3 `form_type` string into its canonical [`MinerSecFormType`] variant.
    #[must_use]
    pub fn parse(value: &str) -> Option<Self> {
        match value {
            "10-Q" => Some(Self::Form10Q),
            "10-K" => Some(Self::Form10K),
            "20-F" => Some(Self::Form20F),
            "40-F" => Some(Self::Form40F),
            "6-K" => Some(Self::Form6K),
            "8-K" => Some(Self::Form8K),
            _ => None,
        }
    }
}

impl fmt::Display for MinerSecFormType {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(self.as_str())
    }
}

/// Quantitative measure reported on a listed-miner SEC filing at native period-end granularity.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub enum MinerFilingMeasure {
    /// Reported average fleet energy efficiency (`fleet_efficiency_j_per_th`, `J/TH`).
    FleetEfficiencyJPerTh,
    /// Installed or energized fleet capacity (`installed_hashrate_ehs`, `EH/s`).
    InstalledHashrateEhs,
    /// Realized operating hashrate (`active_hashrate_ehs`, `EH/s`).
    ActiveHashrateEhs,
    /// Unrestricted cash and cash equivalents (`cash_and_equivalents_usd`, `USD`).
    CashAndEquivalentsUsd,
    /// Unrestricted bitcoin units held on hand (`btc_treasury`, `BTC`).
    BtcTreasury,
    /// Aggregate balance-sheet carrying value of financial debt (`total_debt_usd`, `USD`).
    TotalDebtUsd,
    /// Drawn revolving credit or liquidity facility balance (`revolver_drawn_usd`, `USD`).
    RevolverDrawnUsd,
    /// Total committed revolving credit limit (`revolver_limit_usd`, `USD`).
    RevolverLimitUsd,
    /// Weighted-average annual debt interest coupon (`weighted_avg_coupon_pct`, `%`).
    WeightedAvgCouponPct,
    /// Period SG&A and fixed hosting overhead (`fixed_opex_usd_per_day`, `USD/day`).
    FixedOpexUsdPerDay,
    /// Disclosed average electricity cost (`power_tariff_usd_per_mwh`, `USD/MWh`).
    PowerTariffUsdPerMwh,
    /// Disclosed demand-response or curtailment credit (`curtailment_credit_usd_per_mwh`, `USD/MWh`).
    CurtailmentCreditUsdPerMwh,
    /// Recognized or run-rate AI/HPC revenue (`ai_hpc_contracted_revenue_usd_per_day`, `USD/day`).
    AiHpcContractedRevenueUsdPerDay,
    /// Reported AI/HPC segment gross margin fraction (`ai_hpc_gross_margin_fraction`, `[0, 1]`).
    AiHpcGrossMarginFraction,
}

/// Target reporting-period identity for a listed-miner SEC balance-sheet or fleet disclosure,
/// independent of the filing accession or acceptance instant that released it.
#[derive(Debug, Clone, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub struct MinerFilingPeriodKey {
    /// Zero-padded 10-digit SEC Central Index Key of the reporting miner registrant (`cik`).
    pub issuer_cik: String,
    /// Accounting or operational reporting period end date (`YYYY-MM-DD`).
    pub period_end_date_utc: String,
}

/// One verified SEC EDGAR periodic or current filing for the listed-miner cohort at native
/// reporting-period granularity (`CONCEPT.md` §4.2, Table 3).
#[derive(Debug, Clone, PartialEq)]
pub struct MinerFilingDisclosure {
    /// Listed public miner ticker symbol as of the filing.
    pub ticker: MinerTicker,
    /// Reporting registrant CIK and accounting/operational `period_end_date_utc`.
    pub period: MinerFilingPeriodKey,
    /// SEC EDGAR form type (`10-Q`, `10-K`, `20-F`, `40-F`, `6-K`, or `8-K`).
    pub form_type: MinerSecFormType,
    /// Hyphenated 20-character SEC EDGAR accession number (`NNNNNNNNNN-YY-NNNNNN`).
    pub accession_number: String,
    /// Exact SEC EDGAR `acceptanceDateTime` in UTC Unix milliseconds (`as_of_utc`).
    pub released_at_ms: i64,
    /// Canonical SEC EDGAR Archives URL (`https://www.sec.gov/Archives/edgar/data/...`).
    pub primary_source_uri: String,
    /// Reported average fleet energy efficiency in `J/TH`, or `None` when undisclosed.
    pub fleet_efficiency_j_per_th: Option<f64>,
    /// Installed or energized fleet capacity in `EH/s`, or `None` when undisclosed.
    pub installed_hashrate_ehs: Option<f64>,
    /// Realized operating hashrate in `EH/s`, or `None` when undisclosed.
    pub active_hashrate_ehs: Option<f64>,
    /// Unrestricted cash and cash equivalents in `USD`, or `None` when undisclosed.
    pub cash_and_equivalents_usd: Option<f64>,
    /// Unrestricted bitcoin units (`BTC`) held on hand at `period_end_date_utc`, or `None`.
    pub btc_treasury: Option<f64>,
    /// Aggregate financial debt carrying value in `USD` at `period_end_date_utc`, or `None`.
    pub total_debt_usd: Option<f64>,
    /// Drawn revolving credit facility balance in `USD`, or `None` when undisclosed.
    pub revolver_drawn_usd: Option<f64>,
    /// Committed revolving credit limit in `USD`, or `None` when undisclosed.
    pub revolver_limit_usd: Option<f64>,
    /// Weighted-average annual debt interest coupon in percent, or `None` when undisclosed.
    pub weighted_avg_coupon_pct: Option<f64>,
    /// Nearest material debt maturity date or UTC timestamp, or `None`.
    pub nearest_debt_maturity_utc: Option<String>,
    /// Summary of minimum liquidity or leverage covenants, or `None`.
    pub debt_covenant_notes: Option<String>,
    /// Period SG&A and fixed hosting overhead normalized to `USD/day`, or `None`.
    pub fixed_opex_usd_per_day: Option<f64>,
    /// Disclosed average electricity cost in `USD/MWh`, or `None`.
    pub power_tariff_usd_per_mwh: Option<f64>,
    /// Disclosed demand-response or curtailment credit in `USD/MWh`, or `None`.
    pub curtailment_credit_usd_per_mwh: Option<f64>,
    /// Recognized or run-rate AI/HPC revenue in `USD/day`, or `None`.
    pub ai_hpc_contracted_revenue_usd_per_day: Option<f64>,
    /// Reported AI/HPC segment gross margin fraction in `[0, 1]`, or `None`.
    pub ai_hpc_gross_margin_fraction: Option<f64>,
    /// Whether the issuer belongs to the active AI/HPC colocation pivot cohort as of this filing.
    pub is_ai_pivot_cohort: bool,
}

impl MinerFilingDisclosure {
    /// Returns the disclosed native period-end quantity for `measure`, or `None` when undisclosed.
    #[must_use]
    pub const fn measure_value(&self, measure: MinerFilingMeasure) -> Option<f64> {
        match measure {
            MinerFilingMeasure::FleetEfficiencyJPerTh => self.fleet_efficiency_j_per_th,
            MinerFilingMeasure::InstalledHashrateEhs => self.installed_hashrate_ehs,
            MinerFilingMeasure::ActiveHashrateEhs => self.active_hashrate_ehs,
            MinerFilingMeasure::CashAndEquivalentsUsd => self.cash_and_equivalents_usd,
            MinerFilingMeasure::BtcTreasury => self.btc_treasury,
            MinerFilingMeasure::TotalDebtUsd => self.total_debt_usd,
            MinerFilingMeasure::RevolverDrawnUsd => self.revolver_drawn_usd,
            MinerFilingMeasure::RevolverLimitUsd => self.revolver_limit_usd,
            MinerFilingMeasure::WeightedAvgCouponPct => self.weighted_avg_coupon_pct,
            MinerFilingMeasure::FixedOpexUsdPerDay => self.fixed_opex_usd_per_day,
            MinerFilingMeasure::PowerTariffUsdPerMwh => self.power_tariff_usd_per_mwh,
            MinerFilingMeasure::CurtailmentCreditUsdPerMwh => self.curtailment_credit_usd_per_mwh,
            MinerFilingMeasure::AiHpcContractedRevenueUsdPerDay => {
                self.ai_hpc_contracted_revenue_usd_per_day
            }
            MinerFilingMeasure::AiHpcGrossMarginFraction => self.ai_hpc_gross_margin_fraction,
        }
    }

    /// Projects `measure` into a release-gated [`ReleasedObservation`] keyed by [`MinerFilingPeriodKey`].
    ///
    /// Preserves `None` when `measure` is undisclosed in the filing (for example unstandardized
    /// XBRL `EH/s` or non-USD debt) and preserves `Some(0.0)` when the filing establishes zero.
    #[must_use]
    pub fn released_observation(
        &self,
        measure: MinerFilingMeasure,
    ) -> ReleasedObservation<MinerFilingPeriodKey> {
        ReleasedObservation {
            key: self.period.clone(),
            released_at_ms: self.released_at_ms,
            value: self.measure_value(measure),
        }
    }
}

const MINER_FILING_ALLOWED_KEYS: [&str; 24] = [
    "ticker",
    "cik",
    "form_type",
    "accession_number",
    "period_end_date_utc",
    "as_of_utc",
    "primary_source_uri",
    "fleet_efficiency_j_per_th",
    "installed_hashrate_ehs",
    "active_hashrate_ehs",
    "cash_and_equivalents_usd",
    "btc_treasury",
    "total_debt_usd",
    "revolver_drawn_usd",
    "revolver_limit_usd",
    "weighted_avg_coupon_pct",
    "nearest_debt_maturity_utc",
    "debt_covenant_notes",
    "fixed_opex_usd_per_day",
    "power_tariff_usd_per_mwh",
    "curtailment_credit_usd_per_mwh",
    "ai_hpc_contracted_revenue_usd_per_day",
    "ai_hpc_gross_margin_fraction",
    "is_ai_pivot_cohort",
];

const SEC_EDGAR_ARCHIVES_PREFIX: &str = "https://www.sec.gov/Archives/edgar/data/";

pub(crate) fn opt_f64(
    obj: &BTreeMap<String, WireJsonValue>,
    field: &str,
    context: &str,
) -> Result<Option<f64>, DatasetError> {
    let raw = require_field(obj, field, context)?;
    if raw.is_null() {
        return Ok(None);
    }
    let val = map_wire(raw.as_f64_finite(), context)?;
    Ok(Some(if val == 0.0 { 0.0 } else { val }))
}

pub(crate) fn opt_nonneg_f64(
    obj: &BTreeMap<String, WireJsonValue>,
    field: &str,
    context: &str,
) -> Result<Option<f64>, DatasetError> {
    let parsed = opt_f64(obj, field, context)?;
    if let Some(val) = parsed
        && val < 0.0
    {
        return Err(DatasetError::SchemaStructure {
            context: String::from(context),
            detail: format!("field `{field}` must be non-negative"),
        });
    }
    Ok(parsed)
}

/// Extracts native listed-miner SEC EDGAR filings from the sole Table 3 snapshot in an empirical
/// manifest (`CONCEPT.md` §4.2).
///
/// Verifies all manifest pins, then rechecks the Table 3 bytes it parses. Preserves native
/// reporting-period granularity (`period_end_date_utc`) and exact SEC acceptance times (`as_of_utc`)
/// without interpolating daily series or substituting zeros for `null` undisclosed measures (such
/// as unstandardized XBRL operating `EH/s`). Different accessions for the same reporting period
/// remain separate records in snapshot order so any restatement or revision is resolved explicitly
/// before alignment; duplicate `(cik, accession_number)` entries are rejected.
///
/// # Errors
///
/// Returns [`DatasetError`] for manifest or pin failures, missing or multiple Table 3 sources,
/// empty `filings`, closed-object or domain-bound violations, period-end or acceptance chronology
/// errors, inconsistent capacity/revolver bounds, or duplicate `(cik, accession_number)` records.
pub fn load_verified_public_miner_filings(
    repo_root: &Path,
    manifest_rel_path: &str,
    policy: &DatasetVerificationPolicy,
) -> Result<Vec<MinerFilingDisclosure>, DatasetError> {
    let (source_path, table) = load_verified_empirical_table_value(
        repo_root,
        manifest_rel_path,
        policy,
        DatasetTableKind::PublicMinersFilings,
        "Table 3",
    )?;
    parse_public_miner_filings(&table, &source_path)
}

fn parse_public_miner_filings(
    table: &WireJsonValue,
    context: &str,
) -> Result<Vec<MinerFilingDisclosure>, DatasetError> {
    let table = as_obj(table, context)?;
    let cutoff = req_str(table, "cutoff_utc", context)?;
    let filings = req_arr(table, "filings", context)?;
    if filings.is_empty() {
        return Err(DatasetError::SchemaStructure {
            context: String::from(context),
            detail: String::from("Table 3 filings array must not be empty"),
        });
    }
    let mut result = Vec::with_capacity(filings.len());
    let mut seen_accessions = BTreeSet::new();
    for (index, filing_val) in filings.iter().enumerate() {
        let filing_ctx = format!("{context}:filings[{index}]");
        let filing = as_obj(filing_val, &filing_ctx)?;
        check_closed_keys(filing, &MINER_FILING_ALLOWED_KEYS, &filing_ctx)?;

        let Some(ticker) = MinerTicker::parse(req_str(filing, "ticker", &filing_ctx)?) else {
            return Err(DatasetError::SchemaStructure {
                context: filing_ctx,
                detail: String::from("unrecognized listed-miner ticker"),
            });
        };
        let cik = req_str(filing, "cik", &filing_ctx)?;
        let Some(form_type) = MinerSecFormType::parse(req_str(filing, "form_type", &filing_ctx)?)
        else {
            return Err(DatasetError::SchemaStructure {
                context: filing_ctx,
                detail: String::from("unrecognized Table 3 SEC form_type"),
            });
        };
        let accession = req_str(filing, "accession_number", &filing_ctx)?;
        let primary_source_uri = req_str(filing, "primary_source_uri", &filing_ctx)?;
        validate_no_newlines(primary_source_uri, &filing_ctx, "primary_source_uri")?;
        let uri_valid = primary_source_uri
            .strip_prefix(SEC_EDGAR_ARCHIVES_PREFIX)
            .is_some_and(|rest| !rest.is_empty());
        if !is_valid_sec_cik(cik) || !is_valid_sec_accession(accession) || !uri_valid {
            return Err(DatasetError::SchemaStructure {
                context: filing_ctx,
                detail: String::from(
                    "Table 3 filing requires valid 10-digit CIK, SEC accession, and EDGAR Archives URI",
                ),
            });
        }

        let period_end = req_str(filing, "period_end_date_utc", &filing_ctx)?;
        validate_iso_date_utc(period_end, &filing_ctx)?;
        let acceptance = req_str(filing, "as_of_utc", &filing_ctx)?;
        let released_at_ms = utc_unix_seconds(acceptance)
            .filter(|_| acceptance <= cutoff)
            .ok_or_else(|| DatasetError::InvalidCausalTimestamp {
                context: filing_ctx.clone(),
                detail: String::from(
                    "invalid SEC acceptance time or acceptance after table cutoff",
                ),
            })?
            * 1000;
        if period_end > &acceptance[..10] {
            return Err(DatasetError::InvalidCausalTimestamp {
                context: filing_ctx,
                detail: String::from(
                    "filing period_end_date_utc cannot follow SEC acceptance date",
                ),
            });
        }
        if !seen_accessions.insert((cik, accession)) {
            return Err(DatasetError::CrossRecordInvariant {
                context: filing_ctx,
                detail: String::from(
                    "duplicate SEC accession_number for issuer CIK in Table 3 filings",
                ),
            });
        }

        let fleet_efficiency_j_per_th = opt_f64(filing, "fleet_efficiency_j_per_th", &filing_ctx)?;
        if let Some(eff) = fleet_efficiency_j_per_th
            && eff <= 0.0
        {
            return Err(DatasetError::SchemaStructure {
                context: filing_ctx,
                detail: String::from("fleet_efficiency_j_per_th must be strictly positive"),
            });
        }
        let installed_hashrate_ehs = opt_nonneg_f64(filing, "installed_hashrate_ehs", &filing_ctx)?;
        let active_hashrate_ehs = opt_nonneg_f64(filing, "active_hashrate_ehs", &filing_ctx)?;
        if let (Some(active), Some(installed)) = (active_hashrate_ehs, installed_hashrate_ehs)
            && active > installed
        {
            return Err(DatasetError::CrossRecordInvariant {
                context: filing_ctx,
                detail: String::from("active_hashrate_ehs cannot exceed installed_hashrate_ehs"),
            });
        }
        let cash_and_equivalents_usd =
            opt_nonneg_f64(filing, "cash_and_equivalents_usd", &filing_ctx)?;
        let btc_treasury = opt_nonneg_f64(filing, "btc_treasury", &filing_ctx)?;
        let total_debt_usd = opt_nonneg_f64(filing, "total_debt_usd", &filing_ctx)?;
        let revolver_drawn_usd = opt_nonneg_f64(filing, "revolver_drawn_usd", &filing_ctx)?;
        let revolver_limit_usd = opt_nonneg_f64(filing, "revolver_limit_usd", &filing_ctx)?;
        if let (Some(drawn), Some(limit)) = (revolver_drawn_usd, revolver_limit_usd)
            && drawn > limit
        {
            return Err(DatasetError::CrossRecordInvariant {
                context: filing_ctx,
                detail: String::from("revolver_drawn_usd cannot exceed revolver_limit_usd"),
            });
        }
        let weighted_avg_coupon_pct =
            opt_nonneg_f64(filing, "weighted_avg_coupon_pct", &filing_ctx)?;
        let fixed_opex_usd_per_day = opt_nonneg_f64(filing, "fixed_opex_usd_per_day", &filing_ctx)?;
        let power_tariff_usd_per_mwh =
            opt_nonneg_f64(filing, "power_tariff_usd_per_mwh", &filing_ctx)?;
        let curtailment_credit_usd_per_mwh =
            opt_nonneg_f64(filing, "curtailment_credit_usd_per_mwh", &filing_ctx)?;
        let ai_hpc_contracted_revenue_usd_per_day =
            opt_nonneg_f64(filing, "ai_hpc_contracted_revenue_usd_per_day", &filing_ctx)?;
        let ai_hpc_gross_margin_fraction =
            opt_nonneg_f64(filing, "ai_hpc_gross_margin_fraction", &filing_ctx)?;
        if let Some(margin) = ai_hpc_gross_margin_fraction
            && margin > 1.0
        {
            return Err(DatasetError::SchemaStructure {
                context: filing_ctx,
                detail: String::from("ai_hpc_gross_margin_fraction cannot exceed 1.0"),
            });
        }

        let maturity_raw = require_field(filing, "nearest_debt_maturity_utc", &filing_ctx)?;
        let nearest_debt_maturity_utc = if maturity_raw.is_null() {
            None
        } else {
            let mat = map_wire(maturity_raw.as_str(), &filing_ctx)?;
            if mat.len() == 10 {
                validate_iso_date_utc(mat, &filing_ctx)?;
            } else {
                validate_rfc3339_utc(mat, &filing_ctx)?;
            }
            Some(String::from(mat))
        };

        let covenant_raw = require_field(filing, "debt_covenant_notes", &filing_ctx)?;
        let debt_covenant_notes = if covenant_raw.is_null() {
            None
        } else {
            let notes = map_wire(covenant_raw.as_str(), &filing_ctx)?;
            validate_no_newlines(notes, &filing_ctx, "debt_covenant_notes")?;
            Some(String::from(notes))
        };

        let is_ai_pivot_cohort = req_bool(filing, "is_ai_pivot_cohort", &filing_ctx)?;

        result.push(MinerFilingDisclosure {
            ticker,
            period: MinerFilingPeriodKey {
                issuer_cik: String::from(cik),
                period_end_date_utc: String::from(period_end),
            },
            form_type,
            accession_number: String::from(accession),
            released_at_ms,
            primary_source_uri: String::from(primary_source_uri),
            fleet_efficiency_j_per_th,
            installed_hashrate_ehs,
            active_hashrate_ehs,
            cash_and_equivalents_usd,
            btc_treasury,
            total_debt_usd,
            revolver_drawn_usd,
            revolver_limit_usd,
            weighted_avg_coupon_pct,
            nearest_debt_maturity_utc,
            debt_covenant_notes,
            fixed_opex_usd_per_day,
            power_tariff_usd_per_mwh,
            curtailment_credit_usd_per_mwh,
            ai_hpc_contracted_revenue_usd_per_day,
            ai_hpc_gross_margin_fraction,
            is_ai_pivot_cohort,
        });
    }
    Ok(result)
}

/// CME Bitcoin standard contract (`133741`) unit size in tenths of BTC (`5.0 BTC = 50 tenths`).
const CME_STANDARD_133741_TENTHS_BTC: u64 = 50;
/// CME Micro Bitcoin contract (`133742`) unit size in tenths of BTC (`0.1 BTC = 1 tenth`).
const CME_MICRO_133742_TENTHS_BTC: u64 = 1;
const _: () = assert!(CME_MICRO_133742_TENTHS_BTC == 1);
/// Exact conversion denominator from integer tenths of BTC to binary64 BTC (`10.0`).
const TENTHS_PER_BTC: f64 = 10.0;
/// Milliseconds per UTC second (`1000`).
pub(crate) const MILLIS_PER_SECOND: i64 = 1000;
/// Seconds per UTC civil day (`86,400`).
pub(crate) const SECONDS_PER_DAY: i64 = 86_400;

/// Target observation-date identity for a CFTC Commitments of Traders futures-only open-interest
/// level (`CONCEPT.md` §4.2, Table 3).
#[derive(Debug, Clone, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub struct CftcCotReportKey {
    /// CFTC Commitments of Traders Tuesday (or holiday-shifted Monday) report date (`YYYY-MM-DD`).
    pub report_date_utc: String,
}

/// Target report-interval identity for a signed CFTC Commitments of Traders futures-only
/// open-interest change across `(previous_report_date_utc, report_date_utc]`.
#[derive(Debug, Clone, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub struct CftcCotIntervalKey {
    /// Preceding CFTC report observation date (`YYYY-MM-DD`).
    pub previous_report_date_utc: String,
    /// Current CFTC report observation date (`YYYY-MM-DD`).
    pub report_date_utc: String,
}

/// One verified CFTC Commitments of Traders futures-only report release pairing CME Bitcoin
/// (`133741`, `5.0 BTC`) and CME Micro Bitcoin (`133742`, `0.1 BTC`) with exact millisecond portal
/// publication provenance (`CONCEPT.md` §4.2).
#[derive(Debug, Clone, PartialEq)]
pub struct CftcCotReportRelease {
    /// CFTC Commitments of Traders observation date (`YYYY-MM-DD`, Monday or Tuesday).
    pub report_date_utc: String,
    /// Official scheduled release instant (`15:30 America/New_York` plus federal/catch-up notices) in UTC Unix milliseconds.
    pub scheduled_released_at_ms: i64,
    /// CFTC public-reporting portal `:created_at` instant for contract `133741` in UTC Unix milliseconds.
    pub standard_133741_created_at_ms: i64,
    /// CFTC public-reporting portal `:updated_at` instant for contract `133741` in UTC Unix milliseconds.
    pub standard_133741_updated_at_ms: i64,
    /// Futures-only open interest in contracts for CME Bitcoin `133741` (`5.0 BTC` per contract).
    pub standard_133741_open_interest_contracts: u64,
    /// CFTC public-reporting portal `:created_at` instant for contract `133742` in UTC Unix milliseconds.
    pub micro_133742_created_at_ms: i64,
    /// CFTC public-reporting portal `:updated_at` instant for contract `133742` in UTC Unix milliseconds.
    pub micro_133742_updated_at_ms: i64,
    /// Futures-only open interest in contracts for CME Micro Bitcoin `133742` (`0.1 BTC` per contract).
    pub micro_133742_open_interest_contracts: u64,
    /// Effective public availability instant (`max` of scheduled and both contracts' portal timestamps) in UTC Unix milliseconds.
    pub released_at_ms: i64,
    /// Exact combined futures-only open interest in tenths of BTC (`50 * standard + micro`).
    pub futures_open_interest_tenths_btc: u64,
    /// Combined futures-only open interest in BTC (`futures_open_interest_tenths_btc / 10.0`).
    pub futures_open_interest_btc: f64,
    /// Preceding CFTC report observation date (`YYYY-MM-DD`), or `None` on the initial anchor report.
    pub previous_report_date_utc: Option<String>,
    /// Signed report-to-report open-interest change in BTC, or `None` on the initial anchor report.
    pub report_change_btc: Option<f64>,
}

impl CftcCotReportRelease {
    /// Projects total futures-only open interest (`BTC`) into a release-gated [`ReleasedObservation`]
    /// keyed by [`CftcCotReportKey`] at millisecond release precision.
    #[must_use]
    pub fn released_open_interest_observation(&self) -> ReleasedObservation<CftcCotReportKey> {
        ReleasedObservation {
            key: CftcCotReportKey {
                report_date_utc: self.report_date_utc.clone(),
            },
            released_at_ms: self.released_at_ms,
            value: Some(self.futures_open_interest_btc),
        }
    }

    /// Projects the signed report-to-report open-interest change (`BTC`) into a release-gated
    /// [`ReleasedObservation`] keyed by [`CftcCotIntervalKey`], returning `None` on the initial
    /// anchor report where no prior report exists in the series.
    #[must_use]
    pub fn released_interval_change_observation(
        &self,
    ) -> Option<ReleasedObservation<CftcCotIntervalKey>> {
        let prev = self.previous_report_date_utc.as_ref()?;
        let delta = self.report_change_btc?;
        Some(ReleasedObservation {
            key: CftcCotIntervalKey {
                previous_report_date_utc: prev.clone(),
                report_date_utc: self.report_date_utc.clone(),
            },
            released_at_ms: self.released_at_ms,
            value: Some(delta),
        })
    }
}

const CFTC_COT_ROOT_KEYS: [&str; 6] = [
    "$schema",
    "schema_version",
    "table_id",
    "cutoff_utc",
    "null_policy",
    "reports",
];

const CFTC_COT_REPORT_KEYS: [&str; 13] = [
    "report_date_utc",
    "scheduled_release_utc",
    "standard_133741_created_utc",
    "standard_133741_updated_utc",
    "standard_133741_open_interest_contracts",
    "micro_133742_created_utc",
    "micro_133742_updated_utc",
    "micro_133742_open_interest_contracts",
    "effective_released_utc",
    "futures_open_interest_tenths_btc",
    "futures_open_interest_btc",
    "previous_report_date_utc",
    "report_change_btc",
];

fn parse_utc_millis_exact_3dp(ts: &str, context: &str, field: &str) -> Result<i64, DatasetError> {
    let b = ts.as_bytes();
    if b.len() != 24 || b.get(19) != Some(&b'.') || b.get(23) != Some(&b'Z') {
        return Err(DatasetError::InvalidCausalTimestamp {
            context: String::from(context),
            detail: format!("field `{field}` must be YYYY-MM-DDTHH:MM:SS.sssZ, found `{ts}`"),
        });
    }
    let Some(millis) = b.get(20..23).and_then(parse_uint_ascii) else {
        return Err(DatasetError::InvalidCausalTimestamp {
            context: String::from(context),
            detail: format!("field `{field}` carries non-digit milliseconds in `{ts}`"),
        });
    };
    let mut whole_sec_bytes = [0_u8; 20];
    whole_sec_bytes[..19].copy_from_slice(&b[..19]);
    whole_sec_bytes[19] = b'Z';
    let whole_sec_str = std::str::from_utf8(&whole_sec_bytes).map_err(|_| {
        DatasetError::InvalidCausalTimestamp {
            context: String::from(context),
            detail: format!("field `{field}` is non-ASCII in `{ts}`"),
        }
    })?;
    let secs =
        utc_unix_seconds(whole_sec_str).ok_or_else(|| DatasetError::InvalidCausalTimestamp {
            context: String::from(context),
            detail: format!("field `{field}` carries an invalid UTC timestamp `{ts}`"),
        })?;
    Ok(secs * MILLIS_PER_SECOND + i64::from(millis))
}

pub(crate) fn iso_date_epoch_days(date_str: &str, context: &str) -> Result<i64, DatasetError> {
    validate_iso_date_utc(date_str, context)?;
    let ts = format!("{date_str}T00:00:00Z");
    let secs = utc_unix_seconds(&ts).ok_or_else(|| DatasetError::InvalidCausalTimestamp {
        context: String::from(context),
        detail: format!("invalid UTC date `{date_str}`"),
    })?;
    Ok(secs.div_euclid(SECONDS_PER_DAY))
}

/// Loads and verifies dated CFTC Commitments of Traders futures-only report releases (`133741` +
/// `133742`) from a supplemental empirical manifest (`CONCEPT.md` §4.2).
///
/// Verifies all manifest SHA-256 pins, rechecks the CFTC table bytes, validates every closed
/// object, Monday/Tuesday report-date chronology, millisecond portal timestamps, exact contract
/// arithmetic (`50 * standard + micro == tenths`), and report-to-report interval changes without
/// interpolating daily unwinds.
///
/// # Errors
///
/// Returns [`DatasetError`] for manifest/pin mismatches, missing or duplicate CFTC sources,
/// closed-object or timestamp violations, post-cutoff releases, or contract/delta mismatches.
pub fn load_verified_cftc_cot_releases(
    repo_root: &Path,
    manifest_rel_path: &str,
    policy: &DatasetVerificationPolicy,
) -> Result<Vec<CftcCotReportRelease>, DatasetError> {
    let (source_path, table) = load_verified_empirical_table_value(
        repo_root,
        manifest_rel_path,
        policy,
        DatasetTableKind::CftcCotReleases,
        "CFTC COT releases",
    )?;
    parse_cftc_cot_releases(&table, &source_path)
}

fn parse_cftc_cot_releases(
    table: &WireJsonValue,
    context: &str,
) -> Result<Vec<CftcCotReportRelease>, DatasetError> {
    let table_obj = as_obj(table, context)?;
    check_closed_keys(table_obj, &CFTC_COT_ROOT_KEYS, context)?;
    let null_policy = req_str(table_obj, "null_policy", context)?;
    validate_no_newlines(null_policy, context, "null_policy")?;
    let cutoff = req_str(table_obj, "cutoff_utc", context)?;
    let cutoff_ms =
        utc_unix_seconds(cutoff).ok_or_else(|| DatasetError::InvalidCausalTimestamp {
            context: String::from(context),
            detail: format!("invalid table cutoff_utc `{cutoff}`"),
        })? * MILLIS_PER_SECOND;
    let reports = req_arr(table_obj, "reports", context)?;
    if reports.is_empty() {
        return Err(DatasetError::SchemaStructure {
            context: String::from(context),
            detail: String::from("CFTC COT reports array must not be empty"),
        });
    }

    let mut out = Vec::with_capacity(reports.len());
    let mut prev_report: Option<(String, i64, u64)> = None;
    for (idx, item) in reports.iter().enumerate() {
        let rep_ctx = format!("{context}:reports[{idx}]");
        let rep = as_obj(item, &rep_ctx)?;
        check_closed_keys(rep, &CFTC_COT_REPORT_KEYS, &rep_ctx)?;

        let report_date = req_str(rep, "report_date_utc", &rep_ctx)?;
        let report_days = iso_date_epoch_days(report_date, &rep_ctx)?;
        // 1970-01-01 was Thursday (ISO weekday 4); CFTC observation dates are Tuesday (2) or holiday Monday (1).
        let iso_weekday = (report_days + 3).rem_euclid(7) + 1;
        if !matches!(iso_weekday, 1 | 2) {
            return Err(DatasetError::InvalidCausalTimestamp {
                context: rep_ctx,
                detail: format!(
                    "CFTC report_date_utc `{report_date}` must fall on Monday or Tuesday"
                ),
            });
        }
        if let Some((_, prev_days, _)) = &prev_report
            && report_days <= *prev_days
        {
            return Err(DatasetError::CrossRecordInvariant {
                context: rep_ctx,
                detail: format!("CFTC report_date_utc `{report_date}` must be strictly ascending"),
            });
        }

        let scheduled_str = req_str(rep, "scheduled_release_utc", &rep_ctx)?;
        let scheduled_released_at_ms = utc_unix_seconds(scheduled_str).ok_or_else(|| {
            DatasetError::InvalidCausalTimestamp {
                context: rep_ctx.clone(),
                detail: format!("invalid scheduled_release_utc `{scheduled_str}`"),
            }
        })? * MILLIS_PER_SECOND;
        let report_end_ms = report_days * SECONDS_PER_DAY * MILLIS_PER_SECOND;
        if scheduled_released_at_ms <= report_end_ms {
            return Err(DatasetError::InvalidCausalTimestamp {
                context: rep_ctx,
                detail: format!(
                    "scheduled_release_utc `{scheduled_str}` must follow report_date_utc `{report_date}`"
                ),
            });
        }

        let standard_133741_created_at_ms = parse_utc_millis_exact_3dp(
            req_str(rep, "standard_133741_created_utc", &rep_ctx)?,
            &rep_ctx,
            "standard_133741_created_utc",
        )?;
        let standard_133741_updated_at_ms = parse_utc_millis_exact_3dp(
            req_str(rep, "standard_133741_updated_utc", &rep_ctx)?,
            &rep_ctx,
            "standard_133741_updated_utc",
        )?;
        let micro_133742_created_at_ms = parse_utc_millis_exact_3dp(
            req_str(rep, "micro_133742_created_utc", &rep_ctx)?,
            &rep_ctx,
            "micro_133742_created_utc",
        )?;
        let micro_133742_updated_at_ms = parse_utc_millis_exact_3dp(
            req_str(rep, "micro_133742_updated_utc", &rep_ctx)?,
            &rep_ctx,
            "micro_133742_updated_utc",
        )?;
        if standard_133741_updated_at_ms < standard_133741_created_at_ms
            || micro_133742_updated_at_ms < micro_133742_created_at_ms
        {
            return Err(DatasetError::InvalidCausalTimestamp {
                context: rep_ctx,
                detail: String::from("CFTC portal :updated_at cannot precede :created_at"),
            });
        }
        let released_at_ms = parse_utc_millis_exact_3dp(
            req_str(rep, "effective_released_utc", &rep_ctx)?,
            &rep_ctx,
            "effective_released_utc",
        )?;
        let expected_released_ms = scheduled_released_at_ms
            .max(standard_133741_created_at_ms)
            .max(standard_133741_updated_at_ms)
            .max(micro_133742_created_at_ms)
            .max(micro_133742_updated_at_ms);
        if released_at_ms != expected_released_ms || released_at_ms > cutoff_ms {
            return Err(DatasetError::InvalidCausalTimestamp {
                context: rep_ctx,
                detail: String::from(
                    "effective_released_utc must equal max(scheduled, portal timestamps) and not exceed cutoff_utc",
                ),
            });
        }

        let standard_133741_open_interest_contracts =
            req_u64(rep, "standard_133741_open_interest_contracts", &rep_ctx)?;
        let micro_133742_open_interest_contracts =
            req_u64(rep, "micro_133742_open_interest_contracts", &rep_ctx)?;
        let futures_open_interest_tenths_btc =
            req_u64(rep, "futures_open_interest_tenths_btc", &rep_ctx)?;
        let expected_tenths = standard_133741_open_interest_contracts
            .checked_mul(CME_STANDARD_133741_TENTHS_BTC)
            .and_then(|v| v.checked_add(micro_133742_open_interest_contracts))
            .ok_or_else(|| DatasetError::CrossRecordInvariant {
                context: rep_ctx.clone(),
                detail: String::from("CFTC open-interest tenths-of-BTC overflow"),
            })?;
        let futures_open_interest_btc = req_f64(rep, "futures_open_interest_btc", &rep_ctx)?;
        let expected_oi_btc = (expected_tenths as f64) / TENTHS_PER_BTC;
        if futures_open_interest_tenths_btc != expected_tenths
            || futures_open_interest_btc.to_bits() != expected_oi_btc.to_bits()
        {
            return Err(DatasetError::CrossRecordInvariant {
                context: rep_ctx,
                detail: String::from(
                    "CFTC futures_open_interest_tenths_btc and futures_open_interest_btc must match 5.0 * standard + 0.1 * micro",
                ),
            });
        }

        let prev_date_raw = require_field(rep, "previous_report_date_utc", &rep_ctx)?;
        let previous_report_date_utc = if prev_date_raw.is_null() {
            None
        } else {
            let s = map_wire(prev_date_raw.as_str(), &rep_ctx)?;
            validate_iso_date_utc(s, &rep_ctx)?;
            Some(String::from(s))
        };
        let report_change_btc = opt_f64(rep, "report_change_btc", &rep_ctx)?;

        match (&prev_report, &previous_report_date_utc, report_change_btc) {
            (None, None, None) => {}
            (Some((prev_date, _, prev_tenths)), Some(actual_prev), Some(actual_change))
                if actual_prev == prev_date =>
            {
                let delta_tenths = i128::from(expected_tenths) - i128::from(*prev_tenths);
                let expected_change = (delta_tenths as f64) / TENTHS_PER_BTC;
                let normalized_expected = if expected_change == 0.0 {
                    0.0
                } else {
                    expected_change
                };
                if actual_change.to_bits() != normalized_expected.to_bits() {
                    return Err(DatasetError::CrossRecordInvariant {
                        context: rep_ctx,
                        detail: String::from(
                            "report_change_btc does not match exact tenths-of-BTC difference from previous report",
                        ),
                    });
                }
            }
            _ => {
                return Err(DatasetError::CrossRecordInvariant {
                    context: rep_ctx,
                    detail: String::from(
                        "previous_report_date_utc and report_change_btc must be null only at index 0 and chain to the preceding report thereafter",
                    ),
                });
            }
        }

        prev_report = Some((String::from(report_date), report_days, expected_tenths));
        out.push(CftcCotReportRelease {
            report_date_utc: String::from(report_date),
            scheduled_released_at_ms,
            standard_133741_created_at_ms,
            standard_133741_updated_at_ms,
            standard_133741_open_interest_contracts,
            micro_133742_created_at_ms,
            micro_133742_updated_at_ms,
            micro_133742_open_interest_contracts,
            released_at_ms,
            futures_open_interest_tenths_btc,
            futures_open_interest_btc: expected_oi_btc,
            previous_report_date_utc,
            report_change_btc,
        });
    }
    Ok(out)
}

/// Three-state CME Bitcoin futures settlement observation regime declared by
/// `etf-and-cme-flows.schema.json`.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub enum CmeObservationStatus {
    /// Dated CME settlement session with archived front-month settlement price and annualized basis (`"observed"`).
    Observed,
    /// Open CME expiry session whose next-month contract settlement is unarchived (`"unarchived-expiry-roll"`).
    UnarchivedExpiryRoll,
    /// Date without a separate CME settlement session (`"no-settlement-session"`).
    NoSettlementSession,
}

impl CmeObservationStatus {
    /// Parses a wire string into its canonical [`CmeObservationStatus`].
    ///
    /// # Errors
    ///
    /// Returns [`DatasetError::SchemaStructure`] if `raw` is not one of the three schema states.
    pub fn from_wire_str(raw: &str, context: &str) -> Result<Self, DatasetError> {
        match raw {
            "observed" => Ok(Self::Observed),
            "unarchived-expiry-roll" => Ok(Self::UnarchivedExpiryRoll),
            "no-settlement-session" => Ok(Self::NoSettlementSession),
            other => Err(DatasetError::SchemaStructure {
                context: String::from(context),
                detail: format!("unknown cme_observation_status `{other}`"),
            }),
        }
    }

    /// Returns the exact schema string representation.
    #[must_use]
    pub const fn as_str(self) -> &'static str {
        match self {
            Self::Observed => "observed",
            Self::UnarchivedExpiryRoll => "unarchived-expiry-roll",
            Self::NoSettlementSession => "no-settlement-session",
        }
    }
}

impl core::fmt::Display for CmeObservationStatus {
    fn fmt(&self, f: &mut core::fmt::Formatter<'_>) -> core::fmt::Result {
        f.write_str(self.as_str())
    }
}

/// One verified daily US Spot BTC ETF flow and CME futures settlement observation from Table 5
/// (`data/etf-and-cme-flows-*.json`, `CONCEPT.md` §4.2 Table 3 Rows 6 and 7).
#[derive(Debug, Clone, PartialEq)]
pub struct EtfAndCmeFlowRecord {
    /// UTC calendar date (`YYYY-MM-DD`).
    pub date_utc: String,
    /// Point-in-time issuer/exchange settlement availability timestamp (`as_of_utc`) in UTC Unix milliseconds.
    pub released_at_ms: i64,
    /// Whether an active US equity trading session governed Spot BTC ETF creations/redemptions.
    pub nyse_market_open: bool,
    /// Flow-reconstructed aggregate US Spot BTC ETF AUM in BTC once the GBTC 10-K anchor is public, or `None`.
    pub estimated_etf_total_aum_btc: Option<f64>,
    /// Signed daily net US Spot BTC ETF flow in `BTC/day` (`Some` iff `nyse_market_open`), or `None`.
    pub etf_net_flow_btc: Option<f64>,
    /// Signed daily net US Spot BTC ETF flow in `USD/day` (`Some` iff `nyse_market_open`), or `None`.
    pub etf_net_flow_usd: Option<f64>,
    /// Whether a dated CME Bitcoin futures settlement session occurred on `date_utc`.
    pub cme_market_open: bool,
    /// Three-state CME front-month settlement status.
    pub cme_observation_status: CmeObservationStatus,
    /// Synchronous Coinbase `BTC-USD` spot reference mark at CME settlement (`Some` iff `cme_market_open`), or `None`.
    pub cme_spot_ref_usd: Option<f64>,
    /// Archived CME front-month settlement price in `USD/BTC` (`Some` iff `Observed`), or `None`.
    pub cme_front_month_futures_usd: Option<f64>,
    /// Calendar days to active front-month CME contract expiration (`Some(>= 1)` iff `cme_market_open`), or `None`.
    pub cme_front_month_days_to_expiry: Option<u32>,
    /// Annualized CME front-month futures basis in `%/yr` (`Some` iff `Observed`), or `None`.
    pub cme_annualized_basis_pct: Option<f64>,
    /// Step-held CFTC futures-only open interest (`BTC`) visible at `released_at_ms` on open CME sessions, or `None`.
    pub cme_settlement_visible_cftc_oi_btc: Option<f64>,
    /// Session-to-session change (`BTC`) of step-held visible CFTC open interest (not an observed daily unwind).
    pub cme_settlement_oi_step_change_btc: Option<f64>,
}

impl EtfAndCmeFlowRecord {
    /// Projects signed daily US Spot BTC ETF net flow (`BTC/day`) into a release-gated
    /// [`ReleasedObservation`] keyed by `date_utc`, preserving `None` on closed NYSE dates.
    #[must_use]
    pub fn released_etf_net_flow_btc_observation(&self) -> ReleasedObservation<String> {
        ReleasedObservation {
            key: self.date_utc.clone(),
            released_at_ms: self.released_at_ms,
            value: self.etf_net_flow_btc,
        }
    }

    /// Projects annualized CME front-month futures basis (`%/yr`) into a release-gated
    /// [`ReleasedObservation`] keyed by `date_utc`, preserving `None` on both
    /// `no-settlement-session` dates and `unarchived-expiry-roll` open sessions.
    #[must_use]
    pub fn released_cme_annualized_basis_pct_observation(&self) -> ReleasedObservation<String> {
        ReleasedObservation {
            key: self.date_utc.clone(),
            released_at_ms: self.released_at_ms,
            value: self.cme_annualized_basis_pct,
        }
    }
}

const TABLE5_ROOT_KEYS: [&str; 6] = [
    "$schema",
    "schema_version",
    "table_id",
    "cutoff_utc",
    "null_policy",
    "daily_flows",
];

const TABLE5_FLOW_KEYS: [&str; 14] = [
    "date_utc",
    "as_of_utc",
    "nyse_market_open",
    "estimated_etf_total_aum_btc",
    "etf_net_flow_btc",
    "etf_net_flow_usd",
    "cme_market_open",
    "cme_observation_status",
    "cme_spot_ref_usd",
    "cme_front_month_futures_usd",
    "cme_front_month_days_to_expiry",
    "cme_annualized_basis_pct",
    "cme_open_interest_btc",
    "cme_oi_change_btc_per_day",
];

/// Extracts verified daily US Spot BTC ETF net flows and CME futures settlement observations from
/// the sole Table 5 snapshot in an empirical manifest (`CONCEPT.md` §4.2).
///
/// Verifies all manifest SHA-256 pins, rechecks the Table 5 bytes, enforces all NYSE and 3-state
/// CME nullability invariants (`observed`, `unarchived-expiry-roll`, `no-settlement-session`), and
/// keeps closed sessions and unarchived expiry rolls `None` without zero-filling or interpolation.
/// Step-held `cme_open_interest_btc` and `cme_oi_change_btc_per_day` are retained strictly for
/// settlement-session provenance checks via [`verify_table5_cftc_settlement_join`]; release-level
/// CFTC comparisons must use [`load_verified_cftc_cot_releases`].
///
/// # Errors
///
/// Returns [`DatasetError`] for manifest/pin failures, missing or duplicate Table 5 sources,
/// closed-object violations, non-ascending `date_utc`, post-cutoff `as_of_utc`, or NYSE/CME
/// field-nullability mismatches.
pub fn load_verified_etf_and_cme_flows(
    repo_root: &Path,
    manifest_rel_path: &str,
    policy: &DatasetVerificationPolicy,
) -> Result<Vec<EtfAndCmeFlowRecord>, DatasetError> {
    let (source_path, table) = load_verified_empirical_table_value(
        repo_root,
        manifest_rel_path,
        policy,
        DatasetTableKind::EtfAndCmeFlows,
        "Table 5",
    )?;
    parse_etf_and_cme_flows(&table, &source_path)
}

fn parse_etf_and_cme_flows(
    table: &WireJsonValue,
    context: &str,
) -> Result<Vec<EtfAndCmeFlowRecord>, DatasetError> {
    let table_obj = as_obj(table, context)?;
    check_closed_keys(table_obj, &TABLE5_ROOT_KEYS, context)?;
    let null_policy = req_str(table_obj, "null_policy", context)?;
    validate_no_newlines(null_policy, context, "null_policy")?;
    let cutoff = req_str(table_obj, "cutoff_utc", context)?;
    let cutoff_ms =
        utc_unix_seconds(cutoff).ok_or_else(|| DatasetError::InvalidCausalTimestamp {
            context: String::from(context),
            detail: format!("invalid Table 5 cutoff_utc `{cutoff}`"),
        })? * MILLIS_PER_SECOND;
    let rows = req_arr(table_obj, "daily_flows", context)?;
    if rows.is_empty() {
        return Err(DatasetError::SchemaStructure {
            context: String::from(context),
            detail: String::from("Table 5 daily_flows array must not be empty"),
        });
    }

    let mut out = Vec::with_capacity(rows.len());
    let mut prev_days: Option<i64> = None;
    let mut seen_open_cme = false;
    for (idx, item) in rows.iter().enumerate() {
        let row_ctx = format!("{context}:daily_flows[{idx}]");
        let row = as_obj(item, &row_ctx)?;
        check_closed_keys(row, &TABLE5_FLOW_KEYS, &row_ctx)?;

        let date_utc = req_str(row, "date_utc", &row_ctx)?;
        let day_num = iso_date_epoch_days(date_utc, &row_ctx)?;
        if let Some(prev) = prev_days
            && day_num <= prev
        {
            return Err(DatasetError::CrossRecordInvariant {
                context: row_ctx,
                detail: format!("Table 5 date_utc `{date_utc}` must be strictly ascending"),
            });
        }
        prev_days = Some(day_num);

        let as_of_str = req_str(row, "as_of_utc", &row_ctx)?;
        let released_at_ms =
            utc_unix_seconds(as_of_str).ok_or_else(|| DatasetError::InvalidCausalTimestamp {
                context: row_ctx.clone(),
                detail: format!("invalid Table 5 as_of_utc `{as_of_str}`"),
            })? * MILLIS_PER_SECOND;
        let day_start_ms = day_num * SECONDS_PER_DAY * MILLIS_PER_SECOND;
        if released_at_ms < day_start_ms || released_at_ms > cutoff_ms {
            return Err(DatasetError::InvalidCausalTimestamp {
                context: row_ctx,
                detail: format!(
                    "Table 5 as_of_utc `{as_of_str}` must fall on or after `{date_utc}` and not exceed `{cutoff}`"
                ),
            });
        }

        let nyse_market_open = req_bool(row, "nyse_market_open", &row_ctx)?;
        let estimated_etf_total_aum_btc =
            opt_nonneg_f64(row, "estimated_etf_total_aum_btc", &row_ctx)?;
        let etf_net_flow_btc = opt_f64(row, "etf_net_flow_btc", &row_ctx)?;
        let etf_net_flow_usd = opt_f64(row, "etf_net_flow_usd", &row_ctx)?;
        if nyse_market_open {
            if etf_net_flow_btc.is_none() || etf_net_flow_usd.is_none() {
                return Err(DatasetError::SchemaStructure {
                    context: row_ctx,
                    detail: String::from(
                        "open NYSE sessions require non-null etf_net_flow_btc and etf_net_flow_usd",
                    ),
                });
            }
        } else if estimated_etf_total_aum_btc.is_some()
            || etf_net_flow_btc.is_some()
            || etf_net_flow_usd.is_some()
        {
            return Err(DatasetError::SchemaStructure {
                context: row_ctx,
                detail: String::from("closed NYSE sessions must keep all ETF fields null"),
            });
        }

        let cme_market_open = req_bool(row, "cme_market_open", &row_ctx)?;
        let cme_observation_status = CmeObservationStatus::from_wire_str(
            req_str(row, "cme_observation_status", &row_ctx)?,
            &row_ctx,
        )?;
        let cme_spot_ref_usd = opt_f64(row, "cme_spot_ref_usd", &row_ctx)?;
        if let Some(spot) = cme_spot_ref_usd
            && spot <= 0.0
        {
            return Err(DatasetError::SchemaStructure {
                context: row_ctx,
                detail: String::from("cme_spot_ref_usd must be strictly positive when present"),
            });
        }
        let cme_front_month_futures_usd = opt_f64(row, "cme_front_month_futures_usd", &row_ctx)?;
        if let Some(fut) = cme_front_month_futures_usd
            && fut <= 0.0
        {
            return Err(DatasetError::SchemaStructure {
                context: row_ctx,
                detail: String::from(
                    "cme_front_month_futures_usd must be strictly positive when present",
                ),
            });
        }
        let days_raw = require_field(row, "cme_front_month_days_to_expiry", &row_ctx)?;
        let cme_front_month_days_to_expiry = if days_raw.is_null() {
            None
        } else {
            let d = map_wire(days_raw.as_u32_exact(), &row_ctx)?;
            if d == 0 {
                return Err(DatasetError::SchemaStructure {
                    context: row_ctx,
                    detail: String::from("cme_front_month_days_to_expiry must be >= 1"),
                });
            }
            Some(d)
        };
        let cme_annualized_basis_pct = opt_f64(row, "cme_annualized_basis_pct", &row_ctx)?;
        let cme_settlement_visible_cftc_oi_btc =
            opt_nonneg_f64(row, "cme_open_interest_btc", &row_ctx)?;
        let cme_settlement_oi_step_change_btc =
            opt_f64(row, "cme_oi_change_btc_per_day", &row_ctx)?;

        match cme_observation_status {
            CmeObservationStatus::Observed => {
                if !cme_market_open
                    || cme_spot_ref_usd.is_none()
                    || cme_front_month_futures_usd.is_none()
                    || cme_front_month_days_to_expiry.is_none()
                    || cme_annualized_basis_pct.is_none()
                    || cme_settlement_visible_cftc_oi_btc.is_none()
                {
                    return Err(DatasetError::SchemaStructure {
                        context: row_ctx,
                        detail: String::from(
                            "observed CME session requires cme_market_open=true and non-null spot, futures, expiry, basis, and open interest",
                        ),
                    });
                }
            }
            CmeObservationStatus::UnarchivedExpiryRoll => {
                if !cme_market_open
                    || cme_spot_ref_usd.is_none()
                    || cme_front_month_futures_usd.is_some()
                    || cme_front_month_days_to_expiry.is_none()
                    || cme_annualized_basis_pct.is_some()
                    || cme_settlement_visible_cftc_oi_btc.is_none()
                {
                    return Err(DatasetError::SchemaStructure {
                        context: row_ctx,
                        detail: String::from(
                            "unarchived-expiry-roll CME session requires cme_market_open=true, null futures/basis, and non-null spot, expiry, and open interest",
                        ),
                    });
                }
            }
            CmeObservationStatus::NoSettlementSession => {
                if cme_market_open
                    || cme_spot_ref_usd.is_some()
                    || cme_front_month_futures_usd.is_some()
                    || cme_front_month_days_to_expiry.is_some()
                    || cme_annualized_basis_pct.is_some()
                    || cme_settlement_visible_cftc_oi_btc.is_some()
                    || cme_settlement_oi_step_change_btc.is_some()
                {
                    return Err(DatasetError::SchemaStructure {
                        context: row_ctx,
                        detail: String::from(
                            "no-settlement-session requires cme_market_open=false and all CME fields null",
                        ),
                    });
                }
            }
        }
        if cme_market_open {
            if !seen_open_cme {
                if cme_settlement_oi_step_change_btc.is_some() {
                    return Err(DatasetError::CrossRecordInvariant {
                        context: row_ctx,
                        detail: String::from(
                            "first open CME session in Table 5 must keep cme_oi_change_btc_per_day null",
                        ),
                    });
                }
                seen_open_cme = true;
            } else if cme_settlement_oi_step_change_btc.is_none() {
                return Err(DatasetError::CrossRecordInvariant {
                    context: row_ctx,
                    detail: String::from(
                        "subsequent open CME sessions in Table 5 require non-null cme_oi_change_btc_per_day",
                    ),
                });
            }
        }

        out.push(EtfAndCmeFlowRecord {
            date_utc: String::from(date_utc),
            released_at_ms,
            nyse_market_open,
            estimated_etf_total_aum_btc,
            etf_net_flow_btc,
            etf_net_flow_usd,
            cme_market_open,
            cme_observation_status,
            cme_spot_ref_usd,
            cme_front_month_futures_usd,
            cme_front_month_days_to_expiry,
            cme_annualized_basis_pct,
            cme_settlement_visible_cftc_oi_btc,
            cme_settlement_oi_step_change_btc,
        });
    }
    Ok(out)
}

/// Cross-verifies every open CME settlement session in `flows` against the dated CFTC Commitments
/// of Traders report releases in `cftc_releases` (`data/README.md` §2).
///
/// Selects on each open CME settlement session the latest CFTC report by `(report_date_utc,
/// released_at_ms)` whose millisecond publication instant `released_at_ms <= session.released_at_ms`,
/// proving bit-exact agreement with `cme_settlement_visible_cftc_oi_btc` and the session-to-session
/// step change `cme_settlement_oi_step_change_btc`.
///
/// # Errors
///
/// Returns [`DatasetError::CrossRecordInvariant`] if an open CME session has no eligible CFTC
/// report at or before `session.released_at_ms`, or if its visible open interest or step change
/// disagrees with the eligible CFTC report.
pub fn verify_table5_cftc_settlement_join(
    flows: &[EtfAndCmeFlowRecord],
    cftc_releases: &[CftcCotReportRelease],
) -> Result<(), DatasetError> {
    let mut prev_open_tenths: Option<u64> = None;
    for (idx, row) in flows.iter().enumerate() {
        if !row.cme_market_open {
            continue;
        }
        let ctx = format!("Table 5 CFTC join:daily_flows[{idx}]({})", row.date_utc);
        let eligible = cftc_releases
            .iter()
            .filter(|rep| rep.released_at_ms <= row.released_at_ms)
            .max_by(|a, b| {
                a.report_date_utc
                    .cmp(&b.report_date_utc)
                    .then_with(|| a.released_at_ms.cmp(&b.released_at_ms))
            })
            .ok_or_else(|| DatasetError::CrossRecordInvariant {
                context: ctx.clone(),
                detail: String::from("no CFTC report released at or before CME session as_of_utc"),
            })?;

        let expected_oi = (eligible.futures_open_interest_tenths_btc as f64) / TENTHS_PER_BTC;
        let Some(actual_oi) = row.cme_settlement_visible_cftc_oi_btc else {
            return Err(DatasetError::CrossRecordInvariant {
                context: ctx,
                detail: String::from("open CME session missing cme_open_interest_btc"),
            });
        };
        if actual_oi.to_bits() != expected_oi.to_bits() {
            return Err(DatasetError::CrossRecordInvariant {
                context: ctx,
                detail: format!(
                    "CME session open interest `{actual_oi}` disagrees with eligible CFTC report `{}` (`{expected_oi}`)",
                    eligible.report_date_utc
                ),
            });
        }

        match (prev_open_tenths, row.cme_settlement_oi_step_change_btc) {
            (None, None) => {}
            (Some(prev_t), Some(actual_delta)) => {
                let delta_tenths =
                    i128::from(eligible.futures_open_interest_tenths_btc) - i128::from(prev_t);
                let raw_expected = (delta_tenths as f64) / TENTHS_PER_BTC;
                let expected_delta = if raw_expected == 0.0 {
                    0.0
                } else {
                    raw_expected
                };
                if actual_delta.to_bits() != expected_delta.to_bits() {
                    return Err(DatasetError::CrossRecordInvariant {
                        context: ctx,
                        detail: format!(
                            "CME session step OI change `{actual_delta}` disagrees with CFTC step change `{expected_delta}`"
                        ),
                    });
                }
            }
            _ => {
                return Err(DatasetError::CrossRecordInvariant {
                    context: ctx,
                    detail: String::from(
                        "cme_oi_change_btc_per_day nullability does not match first vs. subsequent open CME session",
                    ),
                });
            }
        }
        prev_open_tenths = Some(eligible.futures_open_interest_tenths_btc);
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use std::fs;
    use std::path::{Path, PathBuf};

    use super::{
        DatasetError, DatasetMode, DatasetTableKind, DatasetVerificationPolicy,
        validate_iso_date_utc, validate_lower_hex64, validate_no_newlines, validate_rfc3339_utc,
        validate_safe_data_rel_path, verify_dataset_manifest_file, verify_dataset_table_value,
    };
    use crate::sha256::sha256_hex;
    use crate::wire_json::{WireJsonError, WireJsonValue, parse_wire_json};

    fn repo_root() -> PathBuf {
        Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../../..")
            .canonicalize()
            .unwrap()
    }

    fn test_policy() -> DatasetVerificationPolicy {
        DatasetVerificationPolicy {
            max_json_depth: 32,
            signaling_share_abs_tol: 1.0e-6,
        }
    }

    #[test]
    fn rejects_invalid_sale_windows_without_filling_gaps() {
        let source = fs::read_to_string(
            repo_root().join("data/fixtures/valid-corporate-treasuries-mnav.json"),
        )
        .unwrap();
        let parse = |text: &str| {
            super::parse_treasury_sale_windows(&parse_wire_json(text, 32).unwrap(), "control")
        };
        let baseline = parse(&source).unwrap();
        assert_eq!(baseline.len(), 2);
        assert_eq!(
            parse(&source.replace("1363.0", "1363.25")).unwrap()[0]
                .observation
                .value,
            Some(1363.25)
        );

        for (old, new) in [
            ("2026-06-29", "2026-06-31"),
            ("2026-06-30", "2026-06-28"),
            ("2026-07-05", "2026-07-07"),
            ("2026-07-06T12:00:15Z", "2026-07-06T12:00:60Z"),
            ("2026-07-06T12:00:15Z", "2026-12-07T00:00:00Z"),
        ] {
            assert!(
                matches!(
                    parse(&source.replace(old, new)),
                    Err(DatasetError::InvalidCausalTimestamp { .. })
                ),
                "{new}"
            );
        }
        for (old, new) in [
            (r#""8-K""#, r#""10-Q""#),
            ("0001050446", "000105044X"),
            ("0001193125-26-295586", "0001193125-26-29558X"),
        ] {
            assert!(
                matches!(
                    parse(&source.replace(old, new)),
                    Err(DatasetError::SchemaStructure { .. })
                ),
                "{new}"
            );
        }
        for mutant in [
            source.replace("1363.0", "0.0"),
            source
                .replace("2026-07-01", "2026-06-29")
                .replace("2026-07-05", "2026-06-30"),
        ] {
            assert!(matches!(
                parse(&mutant),
                Err(DatasetError::CrossRecordInvariant { .. })
            ));
        }
    }

    #[test]
    fn parses_public_miner_filings_and_rejects_invalid_mutations() {
        use super::{MinerFilingMeasure, MinerSecFormType, MinerTicker};

        let source =
            fs::read_to_string(repo_root().join("data/fixtures/valid-public-miners-filings.json"))
                .unwrap();
        let parse = |text: &str| {
            super::parse_public_miner_filings(&parse_wire_json(text, 32).unwrap(), "control")
        };

        for (raw, variant) in [
            ("MARA", MinerTicker::Mara),
            ("CLSK", MinerTicker::Clsk),
            ("RIOT", MinerTicker::Riot),
            ("CORZ", MinerTicker::Corz),
            ("IREN", MinerTicker::Iren),
            ("CIFR", MinerTicker::Cifr),
            ("WULF", MinerTicker::Wulf),
            ("BITF", MinerTicker::Bitf),
            ("HUT", MinerTicker::Hut),
        ] {
            assert_eq!(MinerTicker::parse(raw), Some(variant));
            assert_eq!(variant.as_str(), raw);
            assert_eq!(variant.to_string(), raw);
        }
        assert_eq!(MinerTicker::parse("MSTR"), None);

        for (raw, variant) in [
            ("10-Q", MinerSecFormType::Form10Q),
            ("10-K", MinerSecFormType::Form10K),
            ("20-F", MinerSecFormType::Form20F),
            ("40-F", MinerSecFormType::Form40F),
            ("6-K", MinerSecFormType::Form6K),
            ("8-K", MinerSecFormType::Form8K),
        ] {
            assert_eq!(MinerSecFormType::parse(raw), Some(variant));
            assert_eq!(variant.as_str(), raw);
            assert_eq!(variant.to_string(), raw);
        }
        assert_eq!(MinerSecFormType::parse("S-1"), None);

        let rows = parse(&source).unwrap();
        assert_eq!(rows.len(), 1);
        let row = &rows[0];
        assert_eq!(row.ticker, MinerTicker::Riot);
        assert_eq!(row.form_type, MinerSecFormType::Form10Q);
        assert_eq!(row.period.issuer_cik, "0001167419");
        assert_eq!(row.period.period_end_date_utc, "2025-09-30");
        assert_eq!(row.released_at_ms, 1_761_855_492_000);
        assert_eq!(row.nearest_debt_maturity_utc.as_deref(), Some("2030-01-15"));
        assert!(!row.is_ai_pivot_cohort);

        for (measure, expected) in [
            (MinerFilingMeasure::FleetEfficiencyJPerTh, Some(21.2)),
            (MinerFilingMeasure::InstalledHashrateEhs, Some(31.5)),
            (MinerFilingMeasure::ActiveHashrateEhs, Some(28.4)),
            (
                MinerFilingMeasure::CashAndEquivalentsUsd,
                Some(355_200_000.0),
            ),
            (MinerFilingMeasure::BtcTreasury, Some(19_287.0)),
            (MinerFilingMeasure::TotalDebtUsd, Some(579_000_000.0)),
            (MinerFilingMeasure::RevolverDrawnUsd, Some(0.0)),
            (MinerFilingMeasure::RevolverLimitUsd, Some(100_000_000.0)),
            (MinerFilingMeasure::WeightedAvgCouponPct, Some(0.75)),
            (MinerFilingMeasure::FixedOpexUsdPerDay, Some(685_000.0)),
            (MinerFilingMeasure::PowerTariffUsdPerMwh, Some(34.5)),
            (MinerFilingMeasure::CurtailmentCreditUsdPerMwh, Some(48.0)),
            (
                MinerFilingMeasure::AiHpcContractedRevenueUsdPerDay,
                Some(0.0),
            ),
            (MinerFilingMeasure::AiHpcGrossMarginFraction, None),
        ] {
            assert_eq!(row.measure_value(measure), expected);
            let obs = row.released_observation(measure);
            assert_eq!(obs.key, row.period);
            assert_eq!(obs.released_at_ms, row.released_at_ms);
            assert_eq!(obs.value, expected);
        }

        // RFC3339 debt maturity, boundary margin 1.0, and negative-zero normalization are valid.
        let rfc_mat = source
            .replace(
                r#""nearest_debt_maturity_utc": "2030-01-15""#,
                r#""nearest_debt_maturity_utc": "2030-01-15T00:00:00Z""#,
            )
            .replace(
                r#""ai_hpc_gross_margin_fraction": null"#,
                r#""ai_hpc_gross_margin_fraction": 1.0"#,
            )
            .replace(
                r#""revolver_drawn_usd": 0.0"#,
                r#""revolver_drawn_usd": -0.0"#,
            );
        let parsed_mat = &parse(&rfc_mat).unwrap()[0];
        assert_eq!(
            parsed_mat.nearest_debt_maturity_utc.as_deref(),
            Some("2030-01-15T00:00:00Z")
        );
        assert_eq!(
            parsed_mat.measure_value(MinerFilingMeasure::AiHpcGrossMarginFraction),
            Some(1.0)
        );
        assert_eq!(
            parsed_mat.revolver_drawn_usd.unwrap().to_bits(),
            0.0_f64.to_bits()
        );

        // Causal timestamp rejections.
        for (old, new) in [
            ("2025-09-30", "2025-09-31"),
            ("2025-09-30", "2025-10-31"),
            ("2025-10-30T20:18:12Z", "2025-10-30T20:18:60Z"),
            ("2025-10-30T20:18:12Z", "2026-02-18T00:00:00Z"),
            ("2030-01-15", "2030-02-30"),
            (
                r#""nearest_debt_maturity_utc": "2030-01-15""#,
                r#""nearest_debt_maturity_utc": "2030-01-15T25:00:00Z""#,
            ),
        ] {
            assert!(
                matches!(
                    parse(&source.replace(old, new)),
                    Err(DatasetError::InvalidCausalTimestamp { .. })
                ),
                "expected InvalidCausalTimestamp for {new}"
            );
        }

        // SchemaStructure rejections.
        for (old, new) in [
            (r#""filings": ["#, r#""filings": [], "unused": ["#),
            (r#""RIOT""#, r#""UNKNOWN""#),
            (r#""10-Q""#, r#""10-Q/A""#),
            ("0001167419", "000116741X"),
            ("0001167419-25-000048", "0001167419-25-00004X"),
            (
                "https://www.sec.gov/Archives/edgar/data/1167419/000116741925000048/riot-20250930.htm",
                "https://www.sec.gov/Archives/edgar/data/",
            ),
            (
                r#""fleet_efficiency_j_per_th": 21.2"#,
                r#""fleet_efficiency_j_per_th": 0.0"#,
            ),
            (r#""btc_treasury": 19287.0"#, r#""btc_treasury": -1.0"#),
            (
                r#""ai_hpc_gross_margin_fraction": null"#,
                r#""ai_hpc_gross_margin_fraction": 1.01"#,
            ),
            (
                r#""debt_covenant_notes": "Senior convertible notes due 2030 without minimum BTC collateral maintenance covenants.""#,
                r#""debt_covenant_notes": """#,
            ),
            (
                r#""is_ai_pivot_cohort": false"#,
                r#""is_ai_pivot_cohort": false, "extra_field": 1"#,
            ),
        ] {
            let mutated = if old == r#""filings": ["# {
                r#"{"$schema":"public-miners-filings.schema.json","schema_version":"0.2.0","table_id":"empty","cutoff_utc":"2026-02-17T23:59:59Z","null_policy":"none","filings":[],"calibrated_betas":[],"daily_equity_returns":[]}"#.to_string()
            } else {
                source.replacen(old, new, 1)
            };
            assert!(
                matches!(parse(&mutated), Err(DatasetError::SchemaStructure { .. })),
                "expected SchemaStructure for {new}"
            );
        }

        // CrossRecordInvariant rejections: active > installed, revolver drawn > limit, duplicate accession.
        for mutant in [
            source.replacen(
                r#""active_hashrate_ehs": 28.4"#,
                r#""active_hashrate_ehs": 31.6"#,
                1,
            ),
            source.replacen(
                r#""revolver_drawn_usd": 0.0"#,
                r#""revolver_drawn_usd": 100000001.0"#,
                1,
            ),
        ] {
            assert!(matches!(
                parse(&mutant),
                Err(DatasetError::CrossRecordInvariant { .. })
            ));
        }

        let mut dup_val = parse_wire_json(&source, 32).unwrap();
        if let WireJsonValue::Object(root_map) = &mut dup_val
            && let Some(WireJsonValue::Array(arr)) = root_map.get_mut("filings")
        {
            let first = arr[0].clone();
            arr.push(first);
        }
        assert!(matches!(
            super::parse_public_miner_filings(&dup_val, "dup"),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));
    }

    #[test]
    fn verifies_all_three_frozen_repository_manifests_and_twelve_snapshots() {
        let root = repo_root();
        let policy = test_policy();

        let synth =
            verify_dataset_manifest_file(&root, "data/synthetic-baseline-manifest.json", &policy)
                .unwrap();
        assert_eq!(synth.dataset_mode, DatasetMode::Synthetic);
        assert!(synth.sources.is_empty());

        let ex_ante = verify_dataset_manifest_file(
            &root,
            "data/empirical-v1-cutoff-20260217-manifest.json",
            &policy,
        )
        .unwrap();
        assert_eq!(ex_ante.dataset_mode, DatasetMode::Empirical);
        assert_eq!(
            ex_ante.manifest_sha256,
            "f0207d84680acd1e7dfba7b410aada4b792554f49fc482cee9db564afe4f469a"
        );
        assert_eq!(ex_ante.sources.len(), 6);

        let eval = verify_dataset_manifest_file(
            &root,
            "data/empirical-m3-eval-20261206-r2-manifest.json",
            &policy,
        )
        .unwrap();
        assert_eq!(eval.dataset_mode, DatasetMode::Empirical);
        assert_eq!(
            eval.manifest_sha256,
            "2c26438361dcbc65cfe612e66957e8b02bc302a74ecd5fdbc289117cee0212c7"
        );
        assert_eq!(eval.sources.len(), 6);

        // The accepted vintage stays available and unchanged next to its correction.
        let accepted = verify_dataset_manifest_file(
            &root,
            "data/empirical-m3-eval-20261206-manifest.json",
            &policy,
        )
        .unwrap();
        assert_eq!(
            accepted.manifest_sha256,
            "e69209205fb08936b69c3c2da3850a463da539d9f7c4970ef9308b425d8d8c6f"
        );
    }

    fn assert_invalid_table_sources(mode: DatasetMode, count: usize) {
        let root = repo_root();
        let policy = test_policy();
        let mut manifest =
            verify_dataset_manifest_file(&root, "data/synthetic-baseline-manifest.json", &policy)
                .unwrap();
        let kind = DatasetTableKind::MiningPoolsAndBip110;
        let path = "data/fixtures/valid-mining-pools-and-bip110.json";
        let bytes = fs::read(root.join(path)).unwrap();
        manifest.dataset_mode = mode;
        manifest.sources = (0..count)
            .map(|i| super::VerifiedDatasetSource {
                source_id: format!("pools-{i}"),
                path: path.into(),
                table_kind: kind,
                schema_version: "0.4.0".into(),
                byte_length: bytes.len() as u64,
                sha256: sha256_hex(&bytes),
            })
            .collect();
        assert!(matches!(
            super::load_verified_empirical_table_from_manifest(
                &root, &manifest, &policy, kind, "Table 4"
            ),
            Err(DatasetError::InvalidManifestSources { .. })
        ));
    }

    #[test]
    fn empirical_loader_rejects_synthetic_manifest_with_one_match() {
        assert_invalid_table_sources(DatasetMode::Synthetic, 1);
    }

    #[test]
    fn empirical_loader_rejects_two_matching_sources() {
        assert_invalid_table_sources(DatasetMode::Empirical, 2);
    }

    #[test]
    fn rejects_all_eight_deferred_table4_cross_record_mutants_and_edge_cases() {
        let root = repo_root();
        let policy = test_policy();
        let fixture_text =
            fs::read_to_string(root.join("data/fixtures/valid-mining-pools-and-bip110.json"))
                .unwrap();
        let valid_val = parse_wire_json(&fixture_text, policy.max_json_depth).unwrap();
        assert_eq!(
            verify_dataset_table_value(
                &valid_val,
                "valid-table4",
                Some("2026-12-06T23:59:59Z"),
                &policy
            ),
            Ok((
                DatasetTableKind::MiningPoolsAndBip110,
                String::from("0.4.0")
            ))
        );

        // Table cutoff exceeding manifest cutoff rejected.
        assert!(matches!(
            verify_dataset_table_value(
                &valid_val,
                "cutoff-exceeded",
                Some("2026-02-17T23:59:59Z"),
                &policy
            ),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));

        // Unknown table schema rejected.
        let unk = parse_wire_json(
            r#"{"$schema":"unknown.json","schema_version":"0.1.0","table_id":"tbl-test","cutoff_utc":"2026-02-17T23:59:59Z"}"#,
            8,
        )
        .unwrap();
        assert!(matches!(
            verify_dataset_table_value(&unk, "unk", None, &policy),
            Err(DatasetError::UnknownTableSchema { .. })
        ));

        // Stale schema_version 0.3.0 must fail exact compatibility check.
        let stale = fixture_text.replacen(
            r#""schema_version": "0.4.0""#,
            r#""schema_version": "0.3.0""#,
            1,
        );
        assert_eq!(
            verify_dataset_table_value(
                &parse_wire_json(&stale, 32).unwrap(),
                "stale",
                None,
                &policy
            ),
            Err(DatasetError::IncompatibleTableSchemaVersion {
                context: String::from("stale"),
                expected: "0.4.0",
                actual: String::from("0.3.0"),
            })
        );

        // Retired filtering flag on any pool row must fail closed-object check.
        let retired = fixture_text.replacen(
            r#""template_protocol": "datum""#,
            r#""template_protocol": "datum", "pre_activation_filters_inscriptions": true"#,
            1,
        );
        assert!(matches!(
            verify_dataset_table_value(
                &parse_wire_json(&retired, 32).unwrap(),
                "retired",
                None,
                &policy
            ),
            Err(DatasetError::SchemaStructure { .. })
        ));

        // 1. DATUM row without capability evidence.
        let m1 = fixture_text.replacen(
            r#""pool_id": "ocean-pool""#,
            r#""pool_id": "foundry-usa""#,
            1,
        );
        assert!(matches!(
            verify_dataset_table_value(&parse_wire_json(&m1, 32).unwrap(), "m1", None, &policy),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        // 2. Stratum V2 JD row without capability evidence.
        let m2 = fixture_text.replacen(
            r#""template_protocol": null"#,
            r#""template_protocol": "stratum-v2-jd""#,
            1,
        );
        assert!(matches!(
            verify_dataset_table_value(&parse_wire_json(&m2, 32).unwrap(), "m2", None, &policy),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        // 2b. Underscored legacy spelling is rejected as SchemaStructure.
        let m2_legacy = fixture_text.replacen(
            r#""template_protocol": null"#,
            r#""template_protocol": "stratum_v2_jd""#,
            1,
        );
        assert!(matches!(
            verify_dataset_table_value(
                &parse_wire_json(&m2_legacy, 32).unwrap(),
                "m2_legacy",
                None,
                &policy
            ),
            Err(DatasetError::SchemaStructure { .. })
        ));
        let m2_ev_legacy = fixture_text.replacen(
            r#""protocol": "datum""#,
            r#""protocol": "stratum_v2_jd""#,
            1,
        );
        assert!(matches!(
            verify_dataset_table_value(
                &parse_wire_json(&m2_ev_legacy, 32).unwrap(),
                "m2_ev_legacy",
                None,
                &policy
            ),
            Err(DatasetError::SchemaStructure { .. })
        ));

        // 3. Duplicate (pool_id, protocol) evidence with different URI.
        let m3 = fixture_text.replacen(
            r#""source_uri": "https://github.com/OCEAN-xyz/datum_gateway/releases/tag/v0.2beta"
    }"#,
            r#""source_uri": "https://github.com/OCEAN-xyz/datum_gateway/releases/tag/v0.2beta"
    },
    {
      "pool_id": "ocean-pool",
      "protocol": "datum",
      "source_published_utc": "2024-11-01T00:00:00Z",
      "eligible_from_date_utc": "2024-11-02",
      "source_uri": "https://github.com/OCEAN-xyz/datum_gateway/releases/tag/v0.3beta"
    }"#,
            1,
        );
        assert!(matches!(
            verify_dataset_table_value(&parse_wire_json(&m3, 32).unwrap(), "m3", None, &policy),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        // 4. eligible_from_date_utc before source_published_utc calendar day.
        let m4 = fixture_text.replacen(
            r#""eligible_from_date_utc": "2024-10-19""#,
            r#""eligible_from_date_utc": "2024-10-17""#,
            1,
        );
        assert!(matches!(
            verify_dataset_table_value(&parse_wire_json(&m4, 32).unwrap(), "m4", None, &policy),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        // 5. Evidence published after table cutoff_utc.
        let m5 = fixture_text.replacen(
            r#""source_published_utc": "2024-10-18T21:49:08Z""#,
            r#""source_published_utc": "2026-12-07T00:00:01Z""#,
            1,
        );
        assert!(matches!(
            verify_dataset_table_value(&parse_wire_json(&m5, 32).unwrap(), "m5", None, &policy),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        // 6. Pool row citing DATUM before eligible_from_date_utc, plus two-days-late evidence date.
        let m6_two_days_late = fixture_text.replacen(
            r#""eligible_from_date_utc": "2024-10-19""#,
            r#""eligible_from_date_utc": "2024-10-20""#,
            1,
        );
        assert!(matches!(
            verify_dataset_table_value(
                &parse_wire_json(&m6_two_days_late, 32).unwrap(),
                "m6_two_days_late",
                None,
                &policy
            ),
            Err(DatasetError::CrossRecordInvariant { detail, .. })
                if detail.contains("first complete UTC day")
        ));

        let m6 = fixture_text
            .replacen(
                r#""source_published_utc": "2024-10-18T21:49:08Z""#,
                r#""source_published_utc": "2026-09-30T21:49:08Z""#,
                1,
            )
            .replacen(
                r#""eligible_from_date_utc": "2024-10-19""#,
                r#""eligible_from_date_utc": "2026-10-01""#,
                1,
            );
        assert!(matches!(
            verify_dataset_table_value(&parse_wire_json(&m6, 32).unwrap(), "m6", None, &policy),
            Err(DatasetError::CrossRecordInvariant { detail, .. })
                if detail.contains("before eligible_from_date_utc")
        ));

        // 6b. Unicode non-breaking space in Table 4 source_uri is rejected as SchemaStructure.
        let m6_nbsp_uri = fixture_text.replacen(
            "https://github.com/OCEAN-xyz/datum_gateway/releases/tag/v0.2beta",
            "https://github.com/OCEAN-xyz/datum_gateway/releases/tag/v0.2\\u00a0beta",
            1,
        );
        assert!(matches!(
            verify_dataset_table_value(
                &parse_wire_json(&m6_nbsp_uri, 32).unwrap(),
                "m6_nbsp_uri",
                None,
                &policy
            ),
            Err(DatasetError::SchemaStructure { .. })
        ));

        // 7. BIP-110 signaling_share inconsistent with signaling_blocks / window_blocks.
        let m7 = fixture_text.replacen(
            r#""signaling_share": 0.025298"#,
            r#""signaling_share": 0.550099"#,
            1,
        );
        assert!(matches!(
            verify_dataset_table_value(&parse_wire_json(&m7, 32).unwrap(), "m7", None, &policy),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        // 8. LOCKED_IN window marked valid after failed MUST_SIGNAL window, plus MUST_SIGNAL itself valid.
        let m8 = fixture_text.replacen(
            r#""deployment_state": "LOCKED_IN",
      "window_blocks": 2016,
      "signaling_blocks": 0,
      "signaling_share": 0.0,
      "activation_threshold": null,
      "mainnet_chain_valid_under_bip110": false"#,
            r#""deployment_state": "LOCKED_IN",
      "window_blocks": 2016,
      "signaling_blocks": 0,
      "signaling_share": 0.0,
      "activation_threshold": null,
      "mainnet_chain_valid_under_bip110": true"#,
            1,
        );
        assert!(matches!(
            verify_dataset_table_value(&parse_wire_json(&m8, 32).unwrap(), "m8", None, &policy),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        let m_must = fixture_text.replacen(
            r#""deployment_state": "MUST_SIGNAL",
      "window_blocks": 2016,
      "signaling_blocks": 0,
      "signaling_share": 0.0,
      "activation_threshold": null,
      "mainnet_chain_valid_under_bip110": false"#,
            r#""deployment_state": "MUST_SIGNAL",
      "window_blocks": 2016,
      "signaling_blocks": 0,
      "signaling_share": 0.0,
      "activation_threshold": null,
      "mainnet_chain_valid_under_bip110": true"#,
            1,
        );
        assert!(matches!(
            verify_dataset_table_value(
                &parse_wire_json(&m_must, 32).unwrap(),
                "must",
                None,
                &policy
            ),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        // Block-sum mismatch, window overlap, and http:// capability URI rejected.
        let m_sum = fixture_text.replacen(r#""blocks_mined": 45"#, r#""blocks_mined": 44"#, 1);
        assert!(matches!(
            verify_dataset_table_value(&parse_wire_json(&m_sum, 32).unwrap(), "sum", None, &policy),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));
        let m_http = fixture_text.replacen("https://github.com", "http://github.com", 1);
        assert!(matches!(
            verify_dataset_table_value(
                &parse_wire_json(&m_http, 32).unwrap(),
                "http",
                None,
                &policy
            ),
            Err(DatasetError::SchemaStructure { .. })
        ));
    }

    #[test]
    fn rejects_manifest_pin_mismatches_unsafe_paths_timestamps_and_bad_policies() {
        let policy = test_policy();
        assert_eq!(
            (DatasetVerificationPolicy {
                max_json_depth: 0,
                signaling_share_abs_tol: 1e-6,
            })
            .validate(),
            Err(DatasetError::InvalidVerificationPolicy)
        );
        assert_eq!(
            (DatasetVerificationPolicy {
                max_json_depth: 16,
                signaling_share_abs_tol: -0.1,
            })
            .validate(),
            Err(DatasetError::InvalidVerificationPolicy)
        );

        let tmp = std::env::temp_dir().join(format!("powsec-ds-test-{}", std::process::id()));
        let _ = fs::remove_dir_all(&tmp);
        fs::create_dir_all(tmp.join("data")).unwrap();

        assert!(matches!(
            verify_dataset_manifest_file(&tmp, "data/missing.json", &policy),
            Err(DatasetError::IoError { .. })
        ));

        for bad in [
            "",
            "/etc/passwd.json",
            "data/../secrets.json",
            "other/file.json",
            "data\\file.json",
            "data/not-json.txt",
            "data/",
        ] {
            assert!(matches!(
                verify_dataset_manifest_file(&tmp, bad, &policy),
                Err(DatasetError::UnsafeRelativePath { .. })
            ));
        }

        let table_bytes = br#"{
  "$schema": "urn:powsec-models:schema:btc-spot-and-ai-index-daily:1",
  "schema_version": "0.1.0",
  "table_id": "tbl-t2",
  "cutoff_utc": "2026-02-17T23:59:59Z"
}"#;
        fs::write(tmp.join("data/t2.json"), table_bytes).unwrap();
        let real_sha = sha256_hex(table_bytes);
        let real_len = table_bytes.len();

        let bad_len_manifest = format!(
            r#"{{
  "$schema": "dataset-manifest.schema.json",
  "manifest_version": "0.1.0",
  "manifest_id": "m",
  "dataset_mode": "empirical",
  "cutoff_utc": "2026-02-17T23:59:59Z",
  "description": "d",
  "sources": [{{
    "source_id": "s1",
    "path": "data/t2.json",
    "primary_source_uri": "https://example.com/s1",
    "observation_window_start_utc": "2024-02-29T00:00:00Z",
    "observation_window_end_utc": "2026-02-17T23:59:59Z",
    "as_of_utc": "2026-02-17T23:59:59Z",
    "byte_length": {},
    "sha256": "{real_sha}"
  }}]
}}"#,
            real_len + 1
        );
        fs::write(tmp.join("data/bad-len.json"), bad_len_manifest).unwrap();
        assert!(matches!(
            verify_dataset_manifest_file(&tmp, "data/bad-len.json", &policy),
            Err(DatasetError::ByteLengthMismatch { .. })
        ));

        let wrong_sha = "0".repeat(64);
        let bad_sha_manifest = format!(
            r#"{{
  "$schema": "urn:powsec-models:schema:dataset-manifest:1",
  "manifest_version": "0.1.0",
  "manifest_id": "m",
  "dataset_mode": "empirical",
  "cutoff_utc": "2026-02-17T23:59:59Z",
  "description": "d",
  "sources": [{{
    "source_id": "s1",
    "path": "data/t2.json",
    "primary_source_uri": "https://example.com/s1",
    "observation_window_start_utc": "2024-02-29T00:00:00Z",
    "observation_window_end_utc": "2026-02-17T23:59:59Z",
    "as_of_utc": "2026-02-17T23:59:59Z",
    "byte_length": {real_len},
    "sha256": "{wrong_sha}"
  }}]
}}"#
        );
        fs::write(tmp.join("data/bad-sha.json"), bad_sha_manifest).unwrap();
        assert!(matches!(
            verify_dataset_manifest_file(&tmp, "data/bad-sha.json", &policy),
            Err(DatasetError::Sha256Mismatch { .. })
        ));

        // Bad calendar dates (non-leap Feb 29, bad time, bad manifest contract, missing field).
        for (name, payload) in [
            (
                "bad-ver.json",
                r#"{"$schema":"dataset-manifest.schema.json","manifest_version":"0.2.0","manifest_id":"m","dataset_mode":"synthetic","cutoff_utc":"2026-02-17T23:59:59Z","description":"d","sources":[]}"#,
            ),
            (
                "bad-date.json",
                r#"{"$schema":"dataset-manifest.schema.json","manifest_version":"0.1.0","manifest_id":"m","dataset_mode":"synthetic","cutoff_utc":"2025-02-29T23:59:59Z","description":"d","sources":[]}"#,
            ),
            (
                "bad-time.json",
                r#"{"$schema":"dataset-manifest.schema.json","manifest_version":"0.1.0","manifest_id":"m","dataset_mode":"synthetic","cutoff_utc":"2025-02-28T25:00:00Z","description":"d","sources":[]}"#,
            ),
            (
                "missing-key.json",
                r#"{"$schema":"dataset-manifest.schema.json","manifest_version":"0.1.0"}"#,
            ),
            (
                "empty-emp.json",
                r#"{"$schema":"dataset-manifest.schema.json","manifest_version":"0.1.0","manifest_id":"m","dataset_mode":"empirical","cutoff_utc":"2026-02-17T23:59:59Z","description":"d","sources":[]}"#,
            ),
        ] {
            fs::write(tmp.join("data").join(name), payload).unwrap();
            assert!(
                verify_dataset_manifest_file(&tmp, &format!("data/{name}"), &policy).is_err(),
                "expected failure for {name}"
            );
        }

        let _ = fs::remove_dir_all(&tmp);

        crate::tests::assert_distinct_diagnostics(&[
            DatasetError::InvalidVerificationPolicy,
            DatasetError::UnsafeRelativePath {
                path: String::from("p"),
            },
            DatasetError::IoError {
                path: String::from("p"),
                detail: String::from("e"),
            },
            DatasetError::WireJson {
                context: String::from("c"),
                source: WireJsonError::UnexpectedEof,
            },
            DatasetError::SchemaStructure {
                context: String::from("c"),
                detail: String::from("d"),
            },
            DatasetError::IncompatibleManifestContract {
                observed: String::from("0.9"),
            },
            DatasetError::InvalidManifestSources {
                detail: String::from("d"),
            },
            DatasetError::InvalidCausalTimestamp {
                context: String::from("c"),
                detail: String::from("d"),
            },
            DatasetError::ByteLengthMismatch {
                path: String::from("p"),
                expected: 1,
                actual: 2,
            },
            DatasetError::Sha256Mismatch {
                path: String::from("p"),
                expected: String::from("a"),
                actual: String::from("b"),
            },
            DatasetError::UnknownTableSchema {
                schema: String::from("s"),
            },
            DatasetError::IncompatibleTableSchemaVersion {
                context: String::from("c"),
                expected: "0.4.0",
                actual: String::from("0.3.0"),
            },
            DatasetError::CrossRecordInvariant {
                context: String::from("c"),
                detail: String::from("d"),
            },
        ]);
    }

    #[test]
    fn validates_policy_boundaries_and_path_date_time_hex_helpers() {
        assert_eq!(
            (DatasetVerificationPolicy {
                max_json_depth: 1,
                signaling_share_abs_tol: 0.0,
            })
            .validate(),
            Ok(())
        );
        assert_eq!(
            (DatasetVerificationPolicy {
                max_json_depth: 1,
                signaling_share_abs_tol: 0.999,
            })
            .validate(),
            Ok(())
        );
        for bad_tol in [-1.0e-12, 1.0, f64::NAN, f64::INFINITY] {
            assert_eq!(
                (DatasetVerificationPolicy {
                    max_json_depth: 1,
                    signaling_share_abs_tol: bad_tol,
                })
                .validate(),
                Err(DatasetError::InvalidVerificationPolicy)
            );
        }

        assert_eq!(validate_safe_data_rel_path("data/a.json"), Ok(()));
        assert_eq!(validate_safe_data_rel_path("data/sub/b.JSON"), Ok(()));
        for bad_path in [
            "",
            "/data/a.json",
            "data/a\\b.json",
            "data/a\rb.json",
            "data/a\nb.json",
            "data/a.txt",
            "other/a.json",
            "data//a.json",
            "data/./a.json",
            "data/../a.json",
        ] {
            assert!(
                matches!(
                    validate_safe_data_rel_path(bad_path),
                    Err(DatasetError::UnsafeRelativePath { .. })
                ),
                "expected UnsafeRelativePath for {bad_path:?}"
            );
        }

        for good_date in [
            "2024-02-29",
            "2000-02-29",
            "2025-02-28",
            "2025-04-30",
            "2025-01-31",
        ] {
            assert_eq!(validate_iso_date_utc(good_date, "ctx"), Ok(()));
        }
        for bad_date in [
            "2025-02-280",
            "2025/02-28",
            "2025-02/28",
            "0000-02-28",
            "2025-00-01",
            "2025-13-01",
            "2025-02-00",
            "2025-02-29",
            "1900-02-29",
            "2025-04-31",
            "202a-02-28",
        ] {
            assert!(
                matches!(
                    validate_iso_date_utc(bad_date, "ctx"),
                    Err(DatasetError::InvalidCausalTimestamp { .. })
                ),
                "expected InvalidCausalTimestamp for date {bad_date:?}"
            );
        }

        for good_ts in ["2025-02-28T23:59:59Z", "2025-02-28T23:59:60Z"] {
            assert_eq!(validate_rfc3339_utc(good_ts, "ctx"), Ok(()));
        }
        for bad_ts in [
            "2025-02-28T23:59:59Z0",
            "2025-02-28 23:59:59Z",
            "2025-02-28T23-59:59Z",
            "2025-02-28T23:59-59Z",
            "2025-02-28T23:59:59z",
            "2025-02-28T24:00:00Z",
            "2025-02-28T23:60:00Z",
            "2025-02-28T23:59:61Z",
            "2025-02-28T2a:00:00Z",
        ] {
            assert!(
                matches!(
                    validate_rfc3339_utc(bad_ts, "ctx"),
                    Err(DatasetError::InvalidCausalTimestamp { .. })
                ),
                "expected InvalidCausalTimestamp for timestamp {bad_ts:?}"
            );
        }

        assert_eq!(validate_no_newlines("ok", "ctx", "f"), Ok(()));
        for bad_str in ["", "a\rb", "a\nb"] {
            assert!(matches!(
                validate_no_newlines(bad_str, "ctx", "f"),
                Err(DatasetError::SchemaStructure { .. })
            ));
        }

        let valid_hex = "0123456789abcdef".repeat(4);
        assert_eq!(validate_lower_hex64(&valid_hex, "ctx", "sha256"), Ok(()));
        let bad_hex_63 = "0".repeat(63);
        let bad_hex_65 = "0".repeat(65);
        let bad_hex_g = format!("{}g", "0".repeat(63));
        let bad_hex_upper = format!("{}A", "0".repeat(63));
        for bad_hex in [bad_hex_63, bad_hex_65, bad_hex_g, bad_hex_upper] {
            assert!(matches!(
                validate_lower_hex64(&bad_hex, "ctx", "sha256"),
                Err(DatasetError::SchemaStructure { .. })
            ));
        }
    }

    #[test]
    fn verifies_table4_cross_record_boundaries_and_window_rules() {
        let root = repo_root();
        let fixture_text =
            fs::read_to_string(root.join("data/fixtures/valid-mining-pools-and-bip110.json"))
                .unwrap();
        let policy = test_policy();

        // Exact equalities:
        // - evidence #1: eligible_from_date_utc == pub_day + 1 AND daily snapshot date_utc == eligible_from
        // - evidence #2: source_published_utc == 2026-12-05T23:59:59Z AND eligible_from_date_utc == 2026-12-06
        // - snapshot as_of_utc on date_utc == 2026-09-15T23:59:59Z
        // - window #0: end_height == start_height, MUST_SIGNAL with signaling_blocks == window_blocks
        //   and chain_valid == true, window as_of_utc == table_cutoff
        // - window #1: |expected_share - signaling_share| == signaling_share_abs_tol (exact binary 0.25)
        let boundary_valid = r#"{
  "$schema": "urn:powsec-models:schema:mining-pools-and-bip110:1",
  "schema_version": "0.4.0",
  "table_id": "t4-boundary",
  "cutoff_utc": "2026-12-06T23:59:59Z",
  "null_policy": "test",
  "template_capability_evidence": [
    {
      "pool_id": "ocean-pool",
      "protocol": "datum",
      "source_published_utc": "2026-09-14T23:59:59Z",
      "eligible_from_date_utc": "2026-09-15",
      "source_uri": "https://example.com/datum"
    },
    {
      "pool_id": "braiins-pool",
      "protocol": "stratum-v2-jd",
      "source_published_utc": "2026-12-05T23:59:59Z",
      "eligible_from_date_utc": "2026-12-06",
      "source_uri": "https://example.com/sv2"
    }
  ],
  "daily_pool_snapshots": [
    {
      "date_utc": "2026-09-15",
      "as_of_utc": "2026-09-15T23:59:59Z",
      "block_height_start": 914500,
      "block_height_end": 914501,
      "total_blocks": 2,
      "pools": [
        {
          "pool_id": "ocean-pool",
          "beneficial_entity_id": "ocean-group",
          "is_residual_bucket": false,
          "blocks_mined": 2,
          "pool_block_share": 1.0,
          "template_protocol": "datum"
        }
      ],
      "hhi_entity_lower_bound": 1.0,
      "hhi_entity_upper_bound_disjoint": 1.0,
      "hhi_entity_upper_bound": 1.0,
      "entity_nakamoto_coefficient_51": 1,
      "no_entity_majority": false
    }
  ],
  "bip110_signaling_windows": [
    {
      "window_id": "win-0",
      "start_height": 959616,
      "end_height": 959616,
      "deployment_state": "MUST_SIGNAL",
      "window_blocks": 2016,
      "signaling_blocks": 2016,
      "signaling_share": 1.0,
      "activation_threshold": null,
      "mainnet_chain_valid_under_bip110": true,
      "as_of_utc": "2026-12-06T23:59:59Z"
    },
    {
      "window_id": "win-1",
      "start_height": 959617,
      "end_height": 959618,
      "deployment_state": "STARTED",
      "window_blocks": 2,
      "signaling_blocks": 1,
      "signaling_share": 0.75,
      "activation_threshold": 0.55,
      "mainnet_chain_valid_under_bip110": true,
      "as_of_utc": "2026-12-06T23:59:59Z"
    }
  ]
}"#;
        let tol_policy = DatasetVerificationPolicy {
            max_json_depth: 32,
            signaling_share_abs_tol: 0.25,
        };
        assert_eq!(
            verify_dataset_table_value(
                &parse_wire_json(boundary_valid, 32).unwrap(),
                "t4-boundary",
                Some("2026-12-06T23:59:59Z"),
                &tol_policy
            ),
            Ok((
                DatasetTableKind::MiningPoolsAndBip110,
                String::from("0.4.0")
            ))
        );

        // Same-day eligible_from_date_utc == pub_day must be rejected (strict next-UTC-day rule).
        let same_day_eligible = boundary_valid.replacen(
            r#""source_published_utc": "2026-09-14T23:59:59Z""#,
            r#""source_published_utc": "2026-09-15T00:00:00Z""#,
            1,
        );
        assert!(matches!(
            verify_dataset_table_value(
                &parse_wire_json(&same_day_eligible, 32).unwrap(),
                "same-day-ev",
                Some("2026-12-06T23:59:59Z"),
                &tol_policy
            ),
            Err(DatasetError::CrossRecordInvariant { detail, .. })
                if detail.contains("first complete UTC day")
        ));

        // Next-day eligible_from_date_utc when source was published after snapshot_as_of_utc must also fail.
        let ev_after_snap = fixture_text
            .replacen(
                r#""source_published_utc": "2024-10-18T21:49:08Z""#,
                r#""source_published_utc": "2026-09-15T23:59:59Z""#,
                1,
            )
            .replacen(
                r#""eligible_from_date_utc": "2024-10-19""#,
                r#""eligible_from_date_utc": "2026-09-16""#,
                1,
            );
        assert!(matches!(
            verify_dataset_table_value(
                &parse_wire_json(&ev_after_snap, 32).unwrap(),
                "ev-after-snap",
                None,
                &policy
            ),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        // Evidence published strictly after table cutoff with matching eligible_from_date_utc.
        let ev_after_cutoff = fixture_text
            .replacen(
                r#""source_published_utc": "2024-10-18T21:49:08Z""#,
                r#""source_published_utc": "2026-12-07T00:00:00Z""#,
                1,
            )
            .replacen(
                r#""eligible_from_date_utc": "2024-10-19""#,
                r#""eligible_from_date_utc": "2026-12-07""#,
                1,
            );
        assert!(matches!(
            verify_dataset_table_value(
                &parse_wire_json(&ev_after_cutoff, 32).unwrap(),
                "ev-after",
                None,
                &policy
            ),
            Err(DatasetError::CrossRecordInvariant { detail, .. })
                if detail.contains("source_published_utc")
        ));

        // Daily snapshot as_of_utc strictly after table cutoff.
        let snap_after_cutoff = fixture_text.replacen(
            r#""as_of_utc": "2026-09-15T23:54:18Z""#,
            r#""as_of_utc": "2026-12-07T00:00:00Z""#,
            1,
        );
        assert!(matches!(
            verify_dataset_table_value(
                &parse_wire_json(&snap_after_cutoff, 32).unwrap(),
                "snap-after",
                None,
                &policy
            ),
            Err(DatasetError::InvalidCausalTimestamp { detail, .. })
                if detail.contains("daily snapshot as_of_utc")
        ));

        // Residual bucket claiming a template_protocol must fail SchemaStructure (not just capability lookup).
        let residual_with_proto = fixture_text.replacen(
            r#""is_residual_bucket": true,
          "blocks_mined": 60,
          "pool_block_share": 0.416667,
          "template_protocol": null"#,
            r#""is_residual_bucket": true,
          "blocks_mined": 60,
          "pool_block_share": 0.416667,
          "template_protocol": "datum""#,
            1,
        );
        assert!(matches!(
            verify_dataset_table_value(
                &parse_wire_json(&residual_with_proto, 32).unwrap(),
                "res-proto",
                None,
                &policy
            ),
            Err(DatasetError::SchemaStructure { .. })
        ));

        // Non-residual pool with unknown template_protocol must fail SchemaStructure.
        let unknown_proto = fixture_text.replacen(
            r#""template_protocol": "datum""#,
            r#""template_protocol": "unknown_proto""#,
            1,
        );
        assert!(matches!(
            verify_dataset_table_value(
                &parse_wire_json(&unknown_proto, 32).unwrap(),
                "unk-proto",
                None,
                &policy
            ),
            Err(DatasetError::SchemaStructure { .. })
        ));

        // Window end_height < start_height.
        let bad_heights = fixture_text.replacen(
            r#""start_height": 959616,
      "end_height": 961631"#,
            r#""start_height": 959616,
      "end_height": 959615"#,
            1,
        );
        assert!(matches!(
            verify_dataset_table_value(
                &parse_wire_json(&bad_heights, 32).unwrap(),
                "bad-heights",
                None,
                &policy
            ),
            Err(DatasetError::CrossRecordInvariant { detail, .. })
                if detail.contains("end_height")
        ));

        // Window with window_blocks == 0 and signaling_blocks == 0.
        let zero_window = fixture_text.replacen(
            r#""window_blocks": 2016,
      "signaling_blocks": 51,
      "signaling_share": 0.025298"#,
            r#""window_blocks": 0,
      "signaling_blocks": 0,
      "signaling_share": 0.0"#,
            1,
        );
        assert!(matches!(
            verify_dataset_table_value(
                &parse_wire_json(&zero_window, 32).unwrap(),
                "zero-win",
                None,
                &policy
            ),
            Err(DatasetError::CrossRecordInvariant { detail, .. })
                if detail.contains("invalid signaling block counts")
        ));

        // Window with signaling_blocks > window_blocks.
        let over_window = fixture_text.replacen(
            r#""window_blocks": 2016,
      "signaling_blocks": 51,
      "signaling_share": 0.025298"#,
            r#""window_blocks": 2016,
      "signaling_blocks": 2017,
      "signaling_share": 1.000496"#,
            1,
        );
        assert!(matches!(
            verify_dataset_table_value(
                &parse_wire_json(&over_window, 32).unwrap(),
                "over-win",
                None,
                &policy
            ),
            Err(DatasetError::CrossRecordInvariant { detail, .. })
                if detail.contains("invalid signaling block counts")
        ));

        // Signaling window as_of_utc strictly after table cutoff.
        let win_after_cutoff = fixture_text.replacen(
            r#""as_of_utc": "2026-08-08T19:33:48Z""#,
            r#""as_of_utc": "2026-12-07T00:00:00Z""#,
            1,
        );
        assert!(matches!(
            verify_dataset_table_value(
                &parse_wire_json(&win_after_cutoff, 32).unwrap(),
                "win-after",
                None,
                &policy
            ),
            Err(DatasetError::InvalidCausalTimestamp { detail, .. })
                if detail.contains("signaling window as_of_utc")
        ));

        // Non-MUST_SIGNAL window marking chain invalid must prevent subsequent window from restoring true.
        let invalid_started = fixture_text
            .replacen(
                r#""deployment_state": "STARTED",
      "window_blocks": 2016,
      "signaling_blocks": 51,
      "signaling_share": 0.025298,
      "activation_threshold": 0.550099,
      "mainnet_chain_valid_under_bip110": true"#,
                r#""deployment_state": "STARTED",
      "window_blocks": 2016,
      "signaling_blocks": 51,
      "signaling_share": 0.025298,
      "activation_threshold": 0.550099,
      "mainnet_chain_valid_under_bip110": false"#,
                1,
            )
            .replacen(
                r#""deployment_state": "MUST_SIGNAL",
      "window_blocks": 2016,
      "signaling_blocks": 0,
      "signaling_share": 0.0,
      "activation_threshold": null,
      "mainnet_chain_valid_under_bip110": false"#,
                r#""deployment_state": "LOCKED_IN",
      "window_blocks": 2016,
      "signaling_blocks": 0,
      "signaling_share": 0.0,
      "activation_threshold": null,
      "mainnet_chain_valid_under_bip110": true"#,
                1,
            );
        assert!(matches!(
            verify_dataset_table_value(
                &parse_wire_json(&invalid_started, 32).unwrap(),
                "inv-started",
                None,
                &policy
            ),
            Err(DatasetError::CrossRecordInvariant { detail, .. })
                if detail.contains("restore mainnet_chain_valid_under_bip110 = true")
        ));
    }

    #[test]
    fn verifies_manifest_causal_window_boundaries() {
        let policy = test_policy();
        let tmp =
            std::env::temp_dir().join(format!("powsec-ds-causal-test-{}", std::process::id()));
        let _ = fs::remove_dir_all(&tmp);
        fs::create_dir_all(tmp.join("data")).unwrap();

        let table_bytes = br#"{
  "$schema": "urn:powsec-models:schema:btc-spot-and-ai-index-daily:1",
  "schema_version": "0.1.0",
  "table_id": "tbl-t2",
  "cutoff_utc": "2026-02-17T00:00:00Z"
}"#;
        fs::write(tmp.join("data/t2.json"), table_bytes).unwrap();
        let real_sha = sha256_hex(table_bytes);
        let real_len = table_bytes.len();

        let write_manifest = |name: &str, start: &str, end: &str, as_of: &str, cutoff: &str| {
            let body = format!(
                r#"{{
  "$schema": "dataset-manifest.schema.json",
  "manifest_version": "0.1.0",
  "manifest_id": "m",
  "dataset_mode": "empirical",
  "cutoff_utc": "{cutoff}",
  "description": "d",
  "sources": [{{
    "source_id": "s1",
    "path": "data/t2.json",
    "primary_source_uri": "https://example.com/s1",
    "observation_window_start_utc": "{start}",
    "observation_window_end_utc": "{end}",
    "as_of_utc": "{as_of}",
    "byte_length": {real_len},
    "sha256": "{real_sha}"
  }}]
}}"#
            );
            fs::write(tmp.join("data").join(name), body).unwrap();
            verify_dataset_manifest_file(&tmp, &format!("data/{name}"), &policy)
        };

        // Exact equalities: start == end == as_of == cutoff.
        assert!(
            write_manifest(
                "eq.json",
                "2026-02-17T23:59:59Z",
                "2026-02-17T23:59:59Z",
                "2026-02-17T23:59:59Z",
                "2026-02-17T23:59:59Z",
            )
            .is_ok()
        );

        // Strictly increasing: start < end < as_of < cutoff.
        assert!(
            write_manifest(
                "strict.json",
                "2026-02-15T00:00:00Z",
                "2026-02-16T00:00:00Z",
                "2026-02-17T00:00:00Z",
                "2026-02-17T23:59:59Z",
            )
            .is_ok()
        );

        // Each causal violation independently:
        assert!(matches!(
            write_manifest(
                "start-gt-end.json",
                "2026-02-17T00:00:01Z",
                "2026-02-17T00:00:00Z",
                "2026-02-17T00:00:00Z",
                "2026-02-17T23:59:59Z",
            ),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));
        assert!(matches!(
            write_manifest(
                "end-gt-asof.json",
                "2026-02-16T00:00:00Z",
                "2026-02-17T00:00:01Z",
                "2026-02-17T00:00:00Z",
                "2026-02-17T23:59:59Z",
            ),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));
        assert!(matches!(
            write_manifest(
                "asof-gt-cutoff.json",
                "2026-02-16T00:00:00Z",
                "2026-02-17T00:00:00Z",
                "2026-02-18T00:00:00Z",
                "2026-02-17T23:59:59Z",
            ),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));

        let _ = fs::remove_dir_all(&tmp);
    }

    #[test]
    fn cftc_release_at_cutoff_is_inclusive() {
        let mut table = fixture("cftc-cot-releases");
        for field in ["micro_133742_updated_utc", "effective_released_utc"] {
            table = replace_row_field(&table, "reports", 1, field, r#""2026-02-17T23:59:59.000Z""#);
        }
        assert!(super::parse_cftc_cot_releases(&table, "test").is_ok());
    }

    #[test]
    fn cftc_correct_change_does_not_excuse_wrong_previous_report_date() {
        let table = replace_row_field(
            &fixture("cftc-cot-releases"),
            "reports",
            1,
            "previous_report_date_utc",
            r#""2025-12-09""#,
        );
        assert!(matches!(
            super::parse_cftc_cot_releases(&table, "test"),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));
    }

    #[test]
    fn parses_cftc_cot_releases_and_rejects_timestamp_contract_and_chain_mutations() {
        let root = repo_root();
        let policy = test_policy();
        let valid_text =
            fs::read_to_string(root.join("data/fixtures/valid-cftc-cot-releases.json")).unwrap();
        let valid_val = parse_wire_json(&valid_text, 32).unwrap();
        let (kind, ver) =
            verify_dataset_table_value(&valid_val, "cftc-fixture", None, &policy).unwrap();
        assert_eq!(kind, DatasetTableKind::CftcCotReleases);
        assert_eq!(kind.canonical_name(), "cftc-cot-releases");
        assert_eq!(ver, "0.1.0");

        let parsed = super::parse_cftc_cot_releases(&valid_val, "cftc-fixture").unwrap();
        assert_eq!(parsed.len(), 2);
        assert!(parsed[0].released_interval_change_observation().is_none());
        let second_interval = parsed[1].released_interval_change_observation().unwrap();
        assert_eq!(second_interval.key.previous_report_date_utc, "2025-12-16");
        assert_eq!(second_interval.key.report_date_utc, "2025-12-23");
        assert_eq!(second_interval.value, Some(-12_876.4));

        // Verify negative ENG-036 fixtures also fail native Rust verification.
        for neg in [
            "data/fixtures/invalid-cftc-cot-releases-null-change-with-previous-date.json",
            "data/fixtures/invalid-cftc-cot-releases-whole-second-portal-timestamp.json",
        ] {
            let neg_val =
                parse_wire_json(&fs::read_to_string(root.join(neg)).unwrap(), 32).unwrap();
            assert!(verify_dataset_table_value(&neg_val, neg, None, &policy).is_err());
        }

        // Targeted mutations covering closed keys, weekday, order, schedule, portal order,
        // tenths arithmetic, overflow, and chain mismatches.
        let parse_mut = |old: &str, new: &str| {
            assert!(valid_text.contains(old), "missing `{old}` in fixture");
            let mutated = valid_text.replacen(old, new, 1);
            super::parse_cftc_cot_releases(&parse_wire_json(&mutated, 32).unwrap(), "mut")
        };

        assert!(matches!(
            parse_mut(
                "\"schema_version\": \"0.1.0\",",
                "\"schema_version\": \"0.1.0\", \"extra\": 1,",
            ),
            Err(DatasetError::SchemaStructure { .. })
        ));
        assert!(matches!(
            parse_mut(
                "\"report_date_utc\": \"2025-12-16\",",
                "\"report_date_utc\": \"2025-12-16\", \"extra\": 1,",
            ),
            Err(DatasetError::SchemaStructure { .. })
        ));
        // Empty reports array
        let empty_reports = r#"{
  "$schema": "cftc-cot-releases.schema.json",
  "schema_version": "0.1.0",
  "table_id": "empty-cftc",
  "cutoff_utc": "2026-02-17T23:59:59Z",
  "null_policy": "valid policy",
  "reports": []
}"#;
        assert!(matches!(
            super::parse_cftc_cot_releases(&parse_wire_json(empty_reports, 32).unwrap(), "empty"),
            Err(DatasetError::SchemaStructure { .. })
        ));
        // Wednesday report_date_utc rejected
        assert!(matches!(
            parse_mut(
                "\"report_date_utc\": \"2025-12-16\"",
                "\"report_date_utc\": \"2025-12-17\""
            ),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));
        // Non-ascending second report_date_utc rejected (Monday 2025-12-15 <= Tuesday 2025-12-16)
        assert!(matches!(
            parse_mut(
                "\"report_date_utc\": \"2025-12-23\"",
                "\"report_date_utc\": \"2025-12-15\""
            ),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));
        // Scheduled release on or before report_date_utc 00:00:00Z rejected
        assert!(matches!(
            parse_mut(
                "\"scheduled_release_utc\": \"2025-12-23T20:30:00Z\"",
                "\"scheduled_release_utc\": \"2025-12-16T00:00:00Z\""
            ),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));
        // Non-digit milliseconds rejected
        assert!(matches!(
            parse_mut(".627Z", ".62aZ"),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));
        // Invalid calendar day in millisecond timestamp rejected
        assert!(matches!(
            parse_mut("2025-12-31T20:30:46.627Z", "2025-02-29T20:30:46.627Z"),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));
        // :updated_at < :created_at rejected
        assert!(matches!(
            parse_mut(
                "\"standard_133741_updated_utc\": \"2025-12-31T20:30:46.627Z\"",
                "\"standard_133741_updated_utc\": \"2025-12-31T20:30:46.626Z\""
            ),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));
        // effective_released_utc exceeding cutoff_utc rejected
        assert!(matches!(
            parse_mut(
                "\"cutoff_utc\": \"2026-02-17T23:59:59Z\"",
                "\"cutoff_utc\": \"2025-12-30T23:59:59Z\""
            ),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));
        // Contract tenths arithmetic mismatch rejected
        assert!(matches!(
            parse_mut(
                "\"futures_open_interest_tenths_btc\": 1130230",
                "\"futures_open_interest_tenths_btc\": 1130231"
            ),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));
        // Contract count u64 overflow rejected
        assert!(matches!(
            parse_mut(
                "\"standard_133741_open_interest_contracts\": 21988",
                "\"standard_133741_open_interest_contracts\": 18446744073709551615"
            ),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));
        // Anchor report carrying non-null report_change_btc rejected
        assert!(matches!(
            parse_mut("\"report_change_btc\": null", "\"report_change_btc\": 0.0"),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));
        // Subsequent report carrying wrong delta rejected
        assert!(matches!(
            parse_mut(
                "\"report_change_btc\": -12876.4",
                "\"report_change_btc\": -12876.3"
            ),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));
    }

    #[test]
    fn parses_table5_flows_and_validates_cme_states_and_cftc_join_boundaries() {
        use super::{
            CftcCotReportRelease, CmeObservationStatus, parse_cftc_cot_releases,
            parse_etf_and_cme_flows, verify_table5_cftc_settlement_join,
        };

        assert_eq!(CmeObservationStatus::Observed.to_string(), "observed");
        assert_eq!(
            CmeObservationStatus::UnarchivedExpiryRoll.to_string(),
            "unarchived-expiry-roll"
        );
        assert_eq!(
            CmeObservationStatus::NoSettlementSession.to_string(),
            "no-settlement-session"
        );
        assert!(matches!(
            CmeObservationStatus::from_wire_str("bogus", "ctx"),
            Err(DatasetError::SchemaStructure { .. })
        ));

        let root = repo_root();
        let valid_text =
            fs::read_to_string(root.join("data/fixtures/valid-etf-and-cme-flows.json")).unwrap();
        let rows =
            parse_etf_and_cme_flows(&parse_wire_json(&valid_text, 32).unwrap(), "t5").unwrap();
        assert_eq!(rows.len(), 4);
        assert_eq!(
            rows[0].released_etf_net_flow_btc_observation().value,
            Some(14_159.794_6)
        );
        assert_eq!(
            rows[1]
                .released_cme_annualized_basis_pct_observation()
                .value,
            None
        );
        assert_eq!(rows[3].released_etf_net_flow_btc_observation().value, None);

        let parse_mut = |old: &str, new: &str| {
            assert!(
                valid_text.contains(old),
                "missing `{old}` in Table 5 fixture"
            );
            let mutated = valid_text.replacen(old, new, 1);
            parse_etf_and_cme_flows(&parse_wire_json(&mutated, 32).unwrap(), "t5-mut")
        };

        for neg in [
            "data/fixtures/invalid-etf-and-cme-flows-cme-open-null-basis.json",
            "data/fixtures/invalid-etf-and-cme-flows-nyse-closed-nonnull-flow.json",
        ] {
            let neg_val =
                parse_wire_json(&fs::read_to_string(root.join(neg)).unwrap(), 32).unwrap();
            assert!(parse_etf_and_cme_flows(&neg_val, neg).is_err());
        }

        // Empty daily_flows
        let empty_t5 = r#"{
  "$schema": "etf-and-cme-flows.schema.json",
  "schema_version": "0.3.0",
  "table_id": "empty-t5",
  "cutoff_utc": "2026-02-17T23:59:59Z",
  "null_policy": "valid policy",
  "daily_flows": []
}"#;
        assert!(matches!(
            parse_etf_and_cme_flows(&parse_wire_json(empty_t5, 32).unwrap(), "empty"),
            Err(DatasetError::SchemaStructure { .. })
        ));
        // Duplicate / non-ascending date_utc
        assert!(matches!(
            parse_mut(
                "\"date_utc\": \"2026-01-30\"",
                "\"date_utc\": \"2024-01-11\""
            ),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));
        // as_of_utc before date_utc
        assert!(matches!(
            parse_mut(
                "\"as_of_utc\": \"2024-01-11T23:30:00Z\"",
                "\"as_of_utc\": \"2024-01-10T23:30:00Z\""
            ),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));
        // Open NYSE with null flow
        assert!(matches!(
            parse_mut(
                "\"etf_net_flow_btc\": 14159.7946",
                "\"etf_net_flow_btc\": null"
            ),
            Err(DatasetError::SchemaStructure { .. })
        ));
        // Non-positive spot ref or zero expiry days
        assert!(matches!(
            parse_mut(
                "\"cme_spot_ref_usd\": 46278.92",
                "\"cme_spot_ref_usd\": 0.0"
            ),
            Err(DatasetError::SchemaStructure { .. })
        ));
        assert!(matches!(
            parse_mut(
                "\"cme_front_month_futures_usd\": 46350.0",
                "\"cme_front_month_futures_usd\": -1.0"
            ),
            Err(DatasetError::SchemaStructure { .. })
        ));
        assert!(matches!(
            parse_mut(
                "\"cme_front_month_days_to_expiry\": 15",
                "\"cme_front_month_days_to_expiry\": 0"
            ),
            Err(DatasetError::SchemaStructure { .. })
        ));
        // Unarchived expiry roll carrying non-null basis
        assert!(matches!(
            parse_mut(
                "\"cme_observation_status\": \"unarchived-expiry-roll\",\n      \"cme_spot_ref_usd\": 102000.0,\n      \"cme_front_month_futures_usd\": null,\n      \"cme_front_month_days_to_expiry\": 28,\n      \"cme_annualized_basis_pct\": null",
                "\"cme_observation_status\": \"unarchived-expiry-roll\",\n      \"cme_spot_ref_usd\": 102000.0,\n      \"cme_front_month_futures_usd\": null,\n      \"cme_front_month_days_to_expiry\": 28,\n      \"cme_annualized_basis_pct\": 1.5"
            ),
            Err(DatasetError::SchemaStructure { .. })
        ));
        // No-settlement-session carrying cme_market_open=true
        assert!(matches!(
            parse_mut(
                "\"cme_market_open\": false,\n      \"cme_observation_status\": \"no-settlement-session\"",
                "\"cme_market_open\": true,\n      \"cme_observation_status\": \"no-settlement-session\""
            ),
            Err(DatasetError::SchemaStructure { .. })
        ));
        // First open CME session carrying non-null OI change
        assert!(matches!(
            parse_mut(
                "\"cme_oi_change_btc_per_day\": null",
                "\"cme_oi_change_btc_per_day\": 0.0"
            ),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));
        // Subsequent open CME session carrying null OI change
        assert!(matches!(
            parse_mut(
                "\"cme_oi_change_btc_per_day\": 1240.0",
                "\"cme_oi_change_btc_per_day\": null"
            ),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        // CFTC settlement join error branches + late-restatement precedence by report_date_utc
        let cftc_fixture = parse_cftc_cot_releases(
            &parse_wire_json(
                &fs::read_to_string(root.join("data/fixtures/valid-cftc-cot-releases.json"))
                    .unwrap(),
                32,
            )
            .unwrap(),
            "cftc",
        )
        .unwrap();
        // rows[0] is 2024-01-11, before 2025-12-23 CFTC release -> rejected
        assert!(matches!(
            verify_table5_cftc_settlement_join(&rows[..1], &cftc_fixture),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        let mut synthetic_flow = rows[0].clone();
        synthetic_flow.date_utc = String::from("2025-12-31");
        synthetic_flow.released_at_ms = cftc_fixture[1].released_at_ms;
        synthetic_flow.cme_settlement_visible_cftc_oi_btc = Some(113_023.0);
        synthetic_flow.cme_settlement_oi_step_change_btc = None;

        // Even if an older report had a later restatement timestamp, latest report_date_utc wins.
        let mut restated_older: CftcCotReportRelease = cftc_fixture[0].clone();
        restated_older.released_at_ms = cftc_fixture[1].released_at_ms;
        assert!(
            verify_table5_cftc_settlement_join(
                &[synthetic_flow.clone()],
                &[restated_older, cftc_fixture[1].clone()]
            )
            .is_ok()
        );

        let mut bad_oi = synthetic_flow.clone();
        bad_oi.cme_settlement_visible_cftc_oi_btc = Some(113_023.1);
        assert!(matches!(
            verify_table5_cftc_settlement_join(&[bad_oi], &cftc_fixture),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));

        let mut second_flow = synthetic_flow.clone();
        second_flow.date_utc = String::from("2026-01-02");
        second_flow.released_at_ms += 86_400_000;
        second_flow.cme_settlement_oi_step_change_btc = Some(1.0);
        assert!(matches!(
            verify_table5_cftc_settlement_join(&[synthetic_flow, second_flow], &cftc_fixture),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));
    }

    #[test]
    fn canonical_labels_and_exact_wire_boundaries() {
        use super::{
            MinerSecFormType, MinerTicker, validate_https_uri, validate_min_chars_no_newlines,
            validate_slug_id, validate_uppercase_ticker_1_to_6,
        };
        for name in [
            "btc-consensus-epochs",
            "btc-spot-and-ai-index-daily",
            "public-miners-filings",
            "mining-pools-and-bip110",
            "etf-and-cme-flows",
            "corporate-treasuries-mnav",
            "cftc-cot-releases",
        ] {
            let kind = DatasetTableKind::from_schema_id(&format!("{name}.schema.json")).unwrap();
            assert_eq!(kind.canonical_name(), name);
            assert_eq!(
                DatasetTableKind::from_schema_id(&format!("urn:powsec-models:schema:{name}:1")),
                Ok(kind)
            );
        }
        for ticker in [
            "MARA", "CLSK", "RIOT", "CORZ", "IREN", "CIFR", "WULF", "BITF", "HUT",
        ] {
            assert_eq!(MinerTicker::parse(ticker).unwrap().to_string(), ticker);
        }
        for form in ["10-Q", "10-K", "20-F", "40-F", "6-K", "8-K"] {
            assert_eq!(MinerSecFormType::parse(form).unwrap().to_string(), form);
        }
        for slug in ["abc", "1-a", &"a".repeat(64)] {
            assert!(validate_slug_id(slug, "test", "id").is_ok());
        }
        for slug in ["aa", "-aa", "aA1", &"1".repeat(65)] {
            assert!(validate_slug_id(slug, "test", "id").is_err());
        }
        for value in ["A", "ABCDEF"] {
            assert!(validate_uppercase_ticker_1_to_6(value, "test", "ticker").is_ok());
        }
        for value in ["", "ABCDEFZ", "ABC1", "a"] {
            assert!(validate_uppercase_ticker_1_to_6(value, "test", "ticker").is_err());
        }
        assert!(validate_min_chars_no_newlines("éàü", 3, "test", "note").is_ok());
        for value in ["éà", "abc\n", "abc\r"] {
            assert!(validate_min_chars_no_newlines(value, 3, "test", "note").is_err());
        }
        assert!(validate_https_uri("https://x", "test", "url").is_ok());
        for value in [
            "https://",
            "http://example.org",
            "https://x y",
            "https://x\u{feff}",
            "https://x\n",
        ] {
            assert!(validate_https_uri(value, "test", "url").is_err());
        }
    }

    #[test]
    fn epoch_seconds_and_portal_milliseconds_keep_signed_offsets() {
        use super::{iso_date_epoch_days, parse_utc_millis_exact_3dp, utc_unix_seconds};
        assert_eq!(utc_unix_seconds("2000-02-29T12:34:56Z"), Some(951_827_696));
        assert_eq!(
            utc_unix_seconds("1900-03-01T00:00:00Z"),
            Some(-2_203_891_200)
        );
        assert_eq!(iso_date_epoch_days("1969-12-31", "test"), Ok(-1));
        assert_eq!(iso_date_epoch_days("1970-01-01", "test"), Ok(0));
        let millis = |s| parse_utc_millis_exact_3dp(s, "test", "time");
        assert_eq!(millis("1969-12-31T23:59:59.999Z"), Ok(-1));
        assert_eq!(millis("1970-01-01T00:00:01.001Z"), Ok(1001));
        for ts in [
            "1970-01-01T00:00:00.01Z",
            "1970-01-01T00:00:00,001Z",
            "1970-01-01T00:00:00.001X",
            "1970-01-01T00:00:00.0x1Z",
            "1970-01-01T00:00:60.000Z",
            "1970-02-29T00:00:00.000Z",
        ] {
            assert!(
                matches!(millis(ts), Err(DatasetError::InvalidCausalTimestamp { .. })),
                "{ts}"
            );
        }
    }

    fn fixture(name: &str) -> WireJsonValue {
        let text = fs::read_to_string(repo_root().join(format!("data/fixtures/valid-{name}.json")))
            .unwrap();
        parse_wire_json(&text, 32).unwrap()
    }

    fn replace_row_field(
        table: &WireJsonValue,
        rows: &str,
        index: usize,
        key: &str,
        json: &str,
    ) -> WireJsonValue {
        let mut obj = table.as_object().unwrap().clone();
        let mut values = obj[rows].as_array().unwrap().to_vec();
        let mut row = values[index].as_object().unwrap().clone();
        let new = parse_wire_json(json, 8).unwrap();
        let old = row.insert(key.into(), new.clone()).unwrap();
        assert_ne!(old, new, "unchanged field {key}");
        values[index] = WireJsonValue::Object(row);
        obj.insert(rows.into(), WireJsonValue::Array(values));
        WireJsonValue::Object(obj)
    }

    #[test]
    fn sec_acceptance_cutoff_and_disclosed_capacity_allow_equality() {
        let table = fixture("public-miners-filings");
        let mut edited = table.clone();
        for (key, value) in [
            ("period_end_date_utc", r#""2026-02-17""#),
            ("as_of_utc", r#""2026-02-17T23:59:59Z""#),
            ("active_hashrate_ehs", "31.5"),
            ("revolver_drawn_usd", "100000000"),
            ("ai_hpc_gross_margin_fraction", "1"),
            ("btc_treasury", "-0.0"),
        ] {
            edited = replace_row_field(&edited, "filings", 0, key, value);
        }
        let rows = super::parse_public_miner_filings(&edited, "test").unwrap();
        assert_eq!(rows[0].active_hashrate_ehs, Some(31.5));
        assert_eq!(rows[0].revolver_drawn_usd, Some(100_000_000.0));
        assert_eq!(rows[0].ai_hpc_gross_margin_fraction, Some(1.0));
        assert_eq!(rows[0].btc_treasury.map(f64::to_bits), Some(0));
        for (key, value) in [
            ("cik", r#""000116741X""#),
            ("accession_number", r#""0001167419-25_000048""#),
            (
                "primary_source_uri",
                r#""https://www.sec.gov/Archives/edgar/data/""#,
            ),
            ("fleet_efficiency_j_per_th", "0"),
            ("ai_hpc_gross_margin_fraction", "1.001"),
        ] {
            assert!(
                matches!(
                    super::parse_public_miner_filings(
                        &replace_row_field(&table, "filings", 0, key, value),
                        "test"
                    ),
                    Err(DatasetError::SchemaStructure { .. })
                ),
                "{key}"
            );
        }
        let sale = parse_wire_json(r#"{"cutoff_utc":"1970-01-01T00:00:01Z","filings":[{"disclosed_sale_windows":[]},
        {"form_type":"8-K","accession_number":"1234567890-70-000001","cik":"1234567890","as_of_utc":"1970-01-01T00:00:01Z",
        "disclosed_sale_windows":[{"window_start_date_utc":"1970-01-01","window_end_date_utc":"1970-01-01","btc_sold":1.25}]}]}"#,16).unwrap();
        let sales = super::parse_treasury_sale_windows(&sale, "test").unwrap();
        assert_eq!(sales.len(), 1);
        assert_eq!(sales[0].observation.released_at_ms, 1000);
        assert_eq!(sales[0].observation.value, Some(1.25));
    }

    #[test]
    fn pool_rounding_and_named_majority_are_integer_exact() {
        // Construct a single small day with independent entity and residual assignments.
        let table = fixture("mining-pools-and-bip110");
        let check = |pools: &[(u32, &str, bool, &str)], k: Option<u32>| {
            let mut obj = table.as_object().unwrap().clone();
            let mut day = obj["daily_pool_snapshots"].as_array().unwrap()[0]
                .as_object()
                .unwrap()
                .clone();
            let total: u32 = pools.iter().map(|p| p.0).sum();
            let rows=pools.iter().enumerate().map(|(i,(blocks,share,residual,entity))|parse_wire_json(&format!(r#"{{"pool_id":"pool-{i}","beneficial_entity_id":"{entity}","is_residual_bucket":{residual},"blocks_mined":{blocks},"pool_block_share":{share},"template_protocol":null}}"#),8).unwrap()).collect();
            day.insert("pools".into(), WireJsonValue::Array(rows));
            day.insert(
                "total_blocks".into(),
                parse_wire_json(&total.to_string(), 8).unwrap(),
            );
            day.insert(
                "no_entity_majority".into(),
                WireJsonValue::Bool(k.is_none()),
            );
            day.insert(
                "entity_nakamoto_coefficient_51".into(),
                k.map_or(WireJsonValue::Null, |n| {
                    parse_wire_json(&n.to_string(), 8).unwrap()
                }),
            );
            obj.insert(
                "daily_pool_snapshots".into(),
                WireJsonValue::Array(vec![WireJsonValue::Object(day)]),
            );
            verify_dataset_table_value(&WireJsonValue::Object(obj), "test", None, &test_policy())
        };
        let half = [(1, "0.5", false, "one"), (1, "0.5", true, "two")];
        assert!(check(&half, None).is_ok());
        assert!(check(&half, Some(1)).is_err());
        for share in ["-0.000001", "1.000001"] {
            assert!(matches!(
                check(&[(1, share, false, "one")], Some(1)),
                Err(DatasetError::SchemaStructure { .. })
            ));
        }
        // Opposite adjustments conserve the total but neither half needs rounding.
        let shifted = [(1, "0.500001", false, "one"), (1, "0.499999", true, "two")];
        assert!(matches!(
            check(&shifted, None),
            Err(DatasetError::CrossRecordInvariant { .. })
        ));
        let split = [
            (1, "0.25", false, "one"),
            (2, "0.5", false, "two"),
            (1, "0.25", false, "one"),
        ];
        assert!(check(&split, Some(2)).is_ok());
        assert!(check(&split, Some(1)).is_err());
        let combined = [
            split[0],
            (2, "0.5", false, "one"),
            (1, "0.25", false, "two"),
        ];
        assert!(check(&combined, Some(1)).is_ok());
        // Half-ppm ties round down for even 7812 and up for odd 23437.
        let ties = [
            (1, "0.007812", false, "one"),
            (3, "0.023438", false, "two"),
            (124, "0.96875", false, "big"),
        ];
        assert!(check(&ties, Some(1)).is_ok());
        let thirds = [
            (1, "0.333333", false, "one"),
            (1, "0.333333", false, "two"),
            (1, "0.333334", false, "big"),
        ];
        assert!(check(&thirds, Some(2)).is_ok());
        let sixths = [
            (1, "0.166667", false, "one"),
            (1, "0.166667", false, "two"),
            (4, "0.666666", false, "big"),
        ];
        assert!(check(&sixths, Some(1)).is_ok());
        for invalid in [
            [
                (1, "0.166666", false, "one"),
                sixths[1],
                (4, "0.666667", false, "big"),
            ],
            [(1, "0.1666661", false, "one"), sixths[1], sixths[2]],
            [sixths[0], sixths[1], (4, "0.666667", false, "big")],
        ] {
            assert!(matches!(
                check(&invalid, Some(1)),
                Err(DatasetError::CrossRecordInvariant { .. })
            ));
        }
    }

    #[test]
    fn table4_accepts_publication_at_cutoff_before_first_eligible_day() {
        let mut table = fixture("mining-pools-and-bip110");
        for (field, value) in [
            ("source_published_utc", r#""2026-12-06T23:59:59Z""#),
            ("eligible_from_date_utc", r#""2026-12-07""#),
        ] {
            table = replace_row_field(&table, "template_capability_evidence", 0, field, value);
        }
        let mut obj = table.as_object().unwrap().clone();
        obj.insert("daily_pool_snapshots".into(), WireJsonValue::Array(vec![]));
        let cutoff = obj["cutoff_utc"].as_str().unwrap();
        assert_eq!(
            super::verify_table4_cross_record_invariants(&obj, "test", cutoff, &test_policy()),
            Ok(())
        );
    }

    #[test]
    fn table4_accepts_snapshot_at_cutoff() {
        let table = fixture("mining-pools-and-bip110");
        let mut obj = table.as_object().unwrap().clone();
        let last = obj["daily_pool_snapshots"]
            .as_array()
            .unwrap()
            .last()
            .unwrap();
        let timestamp = last.as_object().unwrap()["as_of_utc"].clone();
        obj.insert("cutoff_utc".into(), timestamp);
        let cutoff = obj["cutoff_utc"].as_str().unwrap();
        assert_eq!(
            super::verify_table4_cross_record_invariants(&obj, "test", cutoff, &test_policy()),
            Ok(())
        );
    }

    #[test]
    fn table4_publication_and_snapshot_clocks_are_independent() {
        let source = fixture("mining-pools-and-bip110");
        let check =
            |table: &WireJsonValue| verify_dataset_table_value(table, "test", None, &test_policy());
        let edit = |index, key, value| {
            replace_row_field(&source, "daily_pool_snapshots", index, key, value)
        };
        for invalid in [
            edit(0, "as_of_utc", r#""2026-09-15T23:54:60Z""#),
            edit(0, "as_of_utc", r#""2026-09-16T00:00:00Z""#),
            edit(1, "as_of_utc", r#""2026-12-07T00:00:00Z""#),
            replace_row_field(
                &source,
                "template_capability_evidence",
                0,
                "source_published_utc",
                r#""2024-10-18T21:49:60Z""#,
            ),
        ] {
            assert!(matches!(
                check(&invalid),
                Err(DatasetError::InvalidCausalTimestamp { .. })
            ));
        }
        let same_day = edit(1, "date_utc", r#""2026-09-15""#);
        let second =
            |time| replace_row_field(&same_day, "daily_pool_snapshots", 1, "as_of_utc", time);
        assert!(check(&second(r#""2026-09-15T23:54:18Z""#)).is_ok());
        assert!(matches!(
            check(&second(r#""2026-09-15T23:54:17Z""#)),
            Err(DatasetError::InvalidCausalTimestamp { .. })
        ));
        for (key, val) in [
            ("total_blocks", "0"),
            ("no_entity_majority", "true"),
            ("entity_nakamoto_coefficient_51", "1"),
        ] {
            assert!(matches!(
                check(&edit(0, key, val)),
                Err(DatasetError::CrossRecordInvariant { .. })
            ));
        }
        for (key, val) in [
            ("no_entity_majority", "false"),
            ("entity_nakamoto_coefficient_51", "1"),
        ] {
            assert!(matches!(
                check(&edit(1, key, val)),
                Err(DatasetError::CrossRecordInvariant { .. })
            ));
        }
    }

    #[test]
    fn each_exchange_field_is_required_or_excluded_by_its_own_session_state() {
        let table = fixture("etf-and-cme-flows");
        let edit = |index, key, value| replace_row_field(&table, "daily_flows", index, key, value);
        let parse = |table: &WireJsonValue| super::parse_etf_and_cme_flows(table, "test");
        for (index, field, value) in [
            (0, "etf_net_flow_btc", "null"),
            (0, "etf_net_flow_usd", "null"),
            (3, "estimated_etf_total_aum_btc", "0"),
            (3, "etf_net_flow_btc", "0"),
            (3, "etf_net_flow_usd", "0"),
            (0, "cme_market_open", "false"),
            (1, "cme_market_open", "false"),
            (3, "cme_market_open", "true"),
            (0, "cme_front_month_futures_usd", "0"),
            (0, "cme_front_month_futures_usd", "null"),
            (0, "cme_annualized_basis_pct", "null"),
            (1, "cme_front_month_futures_usd", "1"),
            (1, "cme_annualized_basis_pct", "0"),
            (3, "cme_front_month_futures_usd", "1"),
            (3, "cme_annualized_basis_pct", "0"),
            (3, "cme_oi_change_btc_per_day", "0"),
        ] {
            assert!(
                matches!(
                    parse(&edit(index, field, value)),
                    Err(DatasetError::SchemaStructure { .. })
                ),
                "{index}:{field}"
            );
        }
        for field in [
            "cme_spot_ref_usd",
            "cme_front_month_days_to_expiry",
            "cme_open_interest_btc",
        ] {
            for (index, value) in [(0, "null"), (1, "null"), (3, "1")] {
                assert!(
                    matches!(
                        parse(&edit(index, field, value)),
                        Err(DatasetError::SchemaStructure { .. })
                    ),
                    "{index}:{field}"
                );
            }
        }
        for (index, time) in [
            (0, r#""2024-01-11T00:00:00Z""#),
            (3, r#""2026-02-17T23:59:59Z""#),
        ] {
            assert_eq!(parse(&edit(index, "as_of_utc", time)).unwrap().len(), 4);
        }
        for time in [
            r#""2024-01-10T23:59:59Z""#,
            r#""2026-02-18T00:00:00Z""#,
            r#""2024-01-11T00:00:60Z""#,
        ] {
            assert!(matches!(
                parse(&edit(0, "as_of_utc", time)),
                Err(DatasetError::InvalidCausalTimestamp { .. })
            ));
        }
    }

    #[test]
    fn report_visibility_prefers_latest_revision_and_signed_settlement_steps() {
        use super::verify_table5_cftc_settlement_join as join;
        let table = fixture("cftc-cot-releases");
        let parse = |v: &WireJsonValue| super::parse_cftc_cot_releases(v, "test");
        for (idx, key, time) in [
            (0, "scheduled_release_utc", r#""2025-12-16T00:00:00Z""#),
            (0, "scheduled_release_utc", r#""2025-12-23T20:30:60Z""#),
            (
                1,
                "micro_133742_updated_utc",
                r#""2025-12-31T20:30:46.626Z""#,
            ),
            (
                1,
                "standard_133741_updated_utc",
                r#""2025-12-31T20:30:46.626Z""#,
            ),
        ] {
            assert!(
                parse(&replace_row_field(&table, "reports", idx, key, time)).is_err(),
                "{key}"
            );
        }
        let reports = parse(&table).unwrap();
        let obs = reports[1].released_open_interest_observation();
        assert_eq!(obs.key.report_date_utc, "2025-12-23");
        assert_eq!(obs.released_at_ms, 1_767_213_046_627);
        assert_eq!(obs.value, Some(113_023.0));
        let mut flows =
            super::parse_etf_and_cme_flows(&fixture("etf-and-cme-flows"), "test").unwrap();
        for (flow, report) in flows.iter_mut().zip(&reports) {
            flow.released_at_ms = report.released_at_ms;
            flow.cme_settlement_visible_cftc_oi_btc = Some(report.futures_open_interest_btc);
            flow.cme_settlement_oi_step_change_btc = report.report_change_btc;
        }
        flows[2].cme_settlement_visible_cftc_oi_btc = obs.value;
        flows[2].cme_settlement_oi_step_change_btc = Some(0.0);
        let mut stale = reports[1].clone();
        stale.released_at_ms -= 1;
        stale.futures_open_interest_tenths_btc += 1;
        let versions = [reports[1].clone(), stale, reports[0].clone()];
        assert_eq!(join(&flows, &versions), Ok(()));
        for (idx, change) in [
            (0, Some(0.0)),
            (1, None),
            (1, Some(12876.4)),
            (2, Some(-0.0)),
        ] {
            let mut bad = flows.clone();
            bad[idx].cme_settlement_oi_step_change_btc = change;
            assert!(join(&bad, &versions).is_err());
        }
        flows[1].released_at_ms -= 1;
        assert!(join(&flows, &versions).is_err());
        flows[0].cme_settlement_visible_cftc_oi_btc = None;
        assert!(join(&flows[..1], &versions).is_err());
    }
}
