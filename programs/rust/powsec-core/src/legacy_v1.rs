//! Read the frozen Python `v1.2.0` outputs without executing the historical simulations.
//!
//! The path and SHA-256 constants identify immutable artifacts from Zenodo
//! `10.5281/zenodo.18675186`, Git tag `v1.2.0` (`dc836b1`). They are not tuning
//! constants. A modified CSV and a matching edit to Table 1 cannot change the baseline.

use crate::sha256::sha256_hex;
use std::collections::{BTreeMap, BTreeSet};
use std::fmt;
use std::fs;
use std::path::Path;

/// Repository-relative path to the archived miner stress test.
pub const LEGACY_STRESS_TEST_CSV_PATH: &str = "legacy/python-v1/output/stress_test_data.csv";
/// Immutable `v1.2.0` SHA-256 of the stress-test CSV bytes.
pub const LEGACY_STRESS_TEST_CSV_SHA256: &str =
    "73b187461af9b6e817073c2829ee5b017ff8c89183e7c1094c5c92ab4ffde853";
/// Repository-relative path to the archived content pollution series.
pub const LEGACY_CONTENT_POLLUTION_CSV_PATH: &str =
    "legacy/python-v1/output/content_pollution_data.csv";
/// Immutable `v1.2.0` SHA-256 of the content pollution CSV bytes.
pub const LEGACY_CONTENT_POLLUTION_CSV_SHA256: &str =
    "c77a02614d50976891808fa133838b1fae4e5bbe7c71600f51b0e69432bc7bc4";
/// Repository-relative path to the archived hashrate concentration scenarios.
pub const LEGACY_HASHRATE_CONCENTRATION_CSV_PATH: &str =
    "legacy/python-v1/output/hashrate_concentration_data.csv";
/// Immutable `v1.2.0` SHA-256 of the hashrate concentration CSV bytes.
pub const LEGACY_HASHRATE_CONCENTRATION_CSV_SHA256: &str =
    "6729e214f53c0c41797ec71503362f4aa181ab46a8f1eb3cd45bee70fd94cb7d";
/// Repository-relative path to the archived institutional exit cascade.
pub const LEGACY_INSTITUTIONAL_EXIT_CASCADE_CSV_PATH: &str =
    "legacy/python-v1/output/institutional_exit_cascade.csv";
/// Immutable `v1.2.0` SHA-256 of the exit cascade CSV bytes.
pub const LEGACY_INSTITUTIONAL_EXIT_CASCADE_CSV_SHA256: &str =
    "b888daf7b66f54df1da42da5f7a484c3c48fd2ebea1c2025dd55fd3aadf70b58";
/// Repository-relative path to the archived institutional risk inventory.
pub const LEGACY_INSTITUTIONAL_EXIT_RISK_CSV_PATH: &str =
    "legacy/python-v1/output/institutional_exit_risk.csv";
/// Immutable `v1.2.0` SHA-256 of the exit risk CSV bytes.
pub const LEGACY_INSTITUTIONAL_EXIT_RISK_CSV_SHA256: &str =
    "0dbf86c964e562b6e2450a753ea11d4db88482bb04b3ca699ea2e258619c7a63";

const CSV_PINS: [(&str, &str); 5] = [
    (LEGACY_STRESS_TEST_CSV_PATH, LEGACY_STRESS_TEST_CSV_SHA256),
    (
        LEGACY_CONTENT_POLLUTION_CSV_PATH,
        LEGACY_CONTENT_POLLUTION_CSV_SHA256,
    ),
    (
        LEGACY_HASHRATE_CONCENTRATION_CSV_PATH,
        LEGACY_HASHRATE_CONCENTRATION_CSV_SHA256,
    ),
    (
        LEGACY_INSTITUTIONAL_EXIT_CASCADE_CSV_PATH,
        LEGACY_INSTITUTIONAL_EXIT_CASCADE_CSV_SHA256,
    ),
    (
        LEGACY_INSTITUTIONAL_EXIT_RISK_CSV_PATH,
        LEGACY_INSTITUTIONAL_EXIT_RISK_CSV_SHA256,
    ),
];

/// Immutable release date (`YYYY-MM-DD`) of the frozen `v1.2.0` baseline (`legacy/PROVENANCE.md` §1,
/// `DOI: 10.5281/zenodo.18675186`).
pub const LEGACY_V1_RELEASE_DATE_UTC: &str = "2026-02-17";

/// Number of byte-identical archived `v1.2.0` artifacts listed in `legacy/PROVENANCE.md` §2 Table 1.
pub const LEGACY_PROVENANCE_TABLE1_MIN_ARTIFACTS: usize = 19;

/// Explicit input policy for reading the frozen baseline (`PSM-REQ-002`).
#[derive(Debug, Clone, PartialEq)]
pub struct LegacyV1VerificationPolicy {
    /// Safe repository-relative Markdown path under `legacy/`.
    pub provenance_rel_path: String,
    /// Absolute tolerance in BTC, finite and in `[0, 1)`, for each balance check.
    pub cascade_conservation_abs_tol: f64,
}

impl LegacyV1VerificationPolicy {
    /// Check the provenance path and BTC tolerance before accessing the filesystem.
    ///
    /// # Errors
    ///
    /// Returns [`LegacyV1Error::UnsafePath`] if `provenance_rel_path` is not a safe `.md` path
    /// under `legacy/`, or [`LegacyV1Error::InvalidTolerance`] if `cascade_conservation_abs_tol`
    /// is non-finite or outside `[0.0, 1.0)`.
    pub fn validate(&self) -> Result<(), LegacyV1Error> {
        validate_provenance_path(&self.provenance_rel_path)?;
        if !(0.0..1.0).contains(&self.cascade_conservation_abs_tol) {
            return Err(LegacyV1Error::InvalidTolerance);
        }
        Ok(())
    }
}

/// An archival assertion in Table 1, not yet checked against the file on disk.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct ProvenanceTable1Pin {
    /// Safe repository-relative file path under `legacy/`.
    pub archived_path: String,
    /// Description of this artifact's role in the release.
    pub role: String,
    /// Lowercase hexadecimal digest without the `sha256:` prefix.
    pub sha256: String,
}

/// Receipt for a file whose raw bytes matched the expected SHA-256.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct VerifiedLegacyArtifact {
    /// Repository-relative file path.
    pub rel_path: String,
    /// Length of the verified byte sequence.
    pub byte_length: u64,
    /// Lowercase hexadecimal SHA-256 of that same sequence.
    pub sha256: String,
}

/// One miner stress-test price step, in descending price order.
#[derive(Debug, Clone, PartialEq)]
pub struct LegacyStressTestRow {
    /// Positive USD price of one BTC (`btc_price`).
    pub btc_price_usd: f64,
    /// Positive mining difficulty multiplier.
    pub difficulty_factor: f64,
    /// WULF capitulation probability.
    pub cap_wulf: f64,
    /// CIFR capitulation probability.
    pub cap_cifr: f64,
    /// CORZ capitulation probability.
    pub cap_corz: f64,
    /// MARA capitulation probability.
    pub cap_mara: f64,
    /// RIOT capitulation probability.
    pub cap_riot: f64,
    /// CLSK capitulation probability.
    pub cap_clsk: f64,
    /// Fractional security degradation in `[0, 1]`.
    pub security_degradation: f64,
}

impl LegacyStressTestRow {
    /// Look up the capitulation probability by exact uppercase miner ticker.
    #[must_use]
    pub fn capitulation_by_ticker(&self, ticker: &str) -> Option<f64> {
        match ticker {
            "WULF" => Some(self.cap_wulf),
            "CIFR" => Some(self.cap_cifr),
            "CORZ" => Some(self.cap_corz),
            "MARA" => Some(self.cap_mara),
            "RIOT" => Some(self.cap_riot),
            "CLSK" => Some(self.cap_clsk),
            _ => None,
        }
    }
}

/// One dated observation in the frozen content pollution series.
#[derive(Debug, Clone, PartialEq)]
pub struct LegacyContentPollutionRow {
    /// UTC calendar date (`YYYY-MM-DD`), no later than `2026-02-17`.
    pub date_utc: String,
    /// Fraction of block capacity used.
    pub block_utilization: f64,
    /// Nonnegative inscription density.
    pub inscription_density: f64,
    /// Probability of pollution in `[0, 1]`.
    pub pollution_probability: f64,
    /// Despite the `cumulative_tainted_pct` header, `v1.2.0` stores unit-interval
    /// fractions (approximately `0.0..=0.1034`), not percentage points.
    pub cumulative_tainted_fraction: f64,
    /// Fee displacement ratio in `[0, 1]`.
    pub fee_displacement_ratio: f64,
}

/// One hashrate concentration scenario, in ascending top-entity share order.
#[derive(Debug, Clone, PartialEq)]
pub struct LegacyHashrateConcentrationRow {
    /// Unique scenario label.
    pub scenario: String,
    /// Largest entity's share in `(0, 1]`.
    pub top_entity_share: f64,
    /// Positive Nakamoto coefficient.
    pub nakamoto_coeff: u32,
    /// Archived `hhi` in points, in `(0, 10_000]`.
    pub hhi_points: f64,
    /// Concentration resilience score in `[0, 100]`.
    pub cr_score: f64,
}

impl LegacyHashrateConcentrationRow {
    /// Convert HHI points to the unit scale of `CONCEPT.md` Table 3, row 11.
    #[must_use]
    pub fn hhi_unit_scale(&self) -> f64 {
        self.hhi_points * 1.0e-4
    }
}

/// Monthly sales and closing balance of the institutional exit cascade.
#[derive(Debug, Clone, PartialEq)]
pub struct LegacyInstitutionalExitCascadeRow {
    /// Contiguous zero-based month.
    pub month: u32,
    /// Pollution rate in `[0, 1]`.
    pub pollution_rate: f64,
    /// Positive USD price of one BTC (`btc_price`).
    pub btc_price_usd: f64,
    /// Trimmed uppercase tickers in archival order; empty if nobody exits.
    pub exits_this_month: Vec<String>,
    /// Nonnegative BTC sold during the month.
    pub btc_sold_this_month: f64,
    /// Nonnegative closing BTC balance.
    pub remaining_institutional_btc: f64,
    /// Percentage of institutional BTC remaining, in `[0, 100]`.
    pub institutional_pct_remaining: f64,
}

/// One holder's opening inventory and risk metrics.
#[derive(Debug, Clone, PartialEq)]
pub struct LegacyInstitutionalExitRiskRow {
    /// Name of the holder.
    pub holder: String,
    /// Unique ticker used to match sales to holdings.
    pub ticker: String,
    /// Positive opening BTC balance.
    pub btc_holdings: f64,
    /// Positive USD exposure.
    pub usd_at_risk: f64,
    /// Compliance strictness in `[0, 1]`.
    pub compliance_strictness: f64,
    /// Trigger threshold in `(0, 1]`.
    pub pollution_threshold: f64,
    /// Nonnegative months until the trigger.
    pub months_to_trigger: f64,
    /// Probability of triggering within 24 months.
    pub trigger_prob_24m: f64,
    /// Nonnegative price impact in percentage points.
    pub price_impact_pct: f64,
    /// Jurisdiction label.
    pub jurisdiction: String,
}

/// All five typed outputs together with provenance and raw-byte verification receipts.
#[derive(Debug, Clone, PartialEq)]
pub struct LegacyV1BaselineBundle {
    /// Repository-relative path to the provenance document read.
    pub provenance_rel_path: String,
    /// Lowercase SHA-256 of the raw Markdown bytes read.
    pub provenance_sha256: String,
    /// Stress-test receipt.
    pub stress_test_artifact: VerifiedLegacyArtifact,
    /// Content pollution receipt.
    pub content_pollution_artifact: VerifiedLegacyArtifact,
    /// Concentration receipt.
    pub hashrate_concentration_artifact: VerifiedLegacyArtifact,
    /// Exit cascade receipt.
    pub institutional_exit_cascade_artifact: VerifiedLegacyArtifact,
    /// Exit risk receipt.
    pub institutional_exit_risk_artifact: VerifiedLegacyArtifact,
    /// Stress-test price steps.
    pub stress_test: Vec<LegacyStressTestRow>,
    /// Dated pollution observations.
    pub content_pollution: Vec<LegacyContentPollutionRow>,
    /// Concentration scenarios.
    pub hashrate_concentration: Vec<LegacyHashrateConcentrationRow>,
    /// Monthly exit ledger.
    pub institutional_exit_cascade: Vec<LegacyInstitutionalExitCascadeRow>,
    /// Opening inventory by holder.
    pub institutional_exit_risk: Vec<LegacyInstitutionalExitRiskRow>,
}

/// Failures while authenticating or interpreting the frozen baseline.
#[derive(Debug)]
#[non_exhaustive]
pub enum LegacyV1Error {
    /// BTC tolerance is outside the permitted finite interval.
    InvalidTolerance,
    /// An unsafe or inappropriate archive path.
    UnsafePath(String),
    /// A filesystem lookup or read failed.
    Read(String, std::io::Error),
    /// A required text file is not UTF-8.
    InvalidUtf8(String),
    /// Malformed, incomplete or ambiguous Table 1.
    InvalidTable1(String),
    /// The table omitted a CSV or contradicted its release digest.
    ProvenancePinMismatch {
        /// Canonical CSV path.
        path: String,
        /// Immutable archival digest.
        expected: String,
        /// Table digest, or `None` when absent.
        actual: Option<String>,
    },
    /// CSV bytes differ from the archival digest.
    CsvSha256Mismatch {
        /// CSV path.
        path: String,
        /// Required digest.
        expected: String,
        /// Observed digest.
        actual: String,
    },
    /// A non-CSV artifact differs from its Table 1 digest.
    ArtifactSha256Mismatch {
        /// Artifact path.
        path: String,
        /// Required digest.
        expected: String,
        /// Observed digest.
        actual: String,
    },
    /// CSV syntax, schema or row constraint violation.
    InvalidCsv {
        /// CSV path.
        path: String,
        /// One-based logical record number, including the header.
        record: usize,
        /// Failed rule.
        detail: String,
    },
    /// The monthly ledger does not reconcile with the risk inventory.
    CascadeMismatch(u32, String),
}

impl fmt::Display for LegacyV1Error {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::InvalidTolerance => {
                f.write_str("cascade BTC tolerance must be finite and in [0, 1)")
            }
            Self::UnsafePath(path) => write!(f, "unsafe legacy path: {path:?}"),
            Self::Read(path, err) => write!(f, "cannot read {path}: {err}"),
            Self::InvalidUtf8(path) => write!(f, "invalid UTF-8 in {path}"),
            Self::InvalidTable1(detail) => write!(f, "invalid provenance Table 1: {detail}"),
            Self::ProvenancePinMismatch {
                path,
                expected,
                actual,
            } => write!(
                f,
                "Table 1 pin for {path}: expected {expected}, found {}",
                actual.as_deref().unwrap_or("no entry")
            ),
            Self::CsvSha256Mismatch {
                path,
                expected,
                actual,
            } => write!(
                f,
                "CSV SHA-256 for {path}: expected {expected}, found {actual}"
            ),
            Self::ArtifactSha256Mismatch {
                path,
                expected,
                actual,
            } => write!(
                f,
                "artifact SHA-256 for {path}: expected {expected}, found {actual}"
            ),
            Self::InvalidCsv {
                path,
                record,
                detail,
            } => write!(f, "{path} record {record}: {detail}"),
            Self::CascadeMismatch(month, detail) => {
                write!(f, "exit cascade month {month}: {detail}")
            }
        }
    }
}

impl std::error::Error for LegacyV1Error {
    fn source(&self) -> Option<&(dyn std::error::Error + 'static)> {
        match self {
            Self::Read(_, err) => Some(err),
            _ => None,
        }
    }
}

type Checked<T> = Result<T, LegacyV1Error>;

fn validate_archive_path(path: &str) -> Checked<()> {
    if !path.starts_with("legacy/")
        || path.contains(['\\', ':'])
        || path.chars().any(char::is_control)
        || path.split('/').any(|part| {
            matches!(part, "" | "." | "..") || part.trim() != part || part.ends_with('.')
        })
    {
        return Err(LegacyV1Error::UnsafePath(path.into()));
    }
    Ok(())
}

fn validate_provenance_path(path: &str) -> Checked<()> {
    validate_archive_path(path)?;
    if Path::new(path).extension().is_none_or(|ext| ext != "md") {
        return Err(LegacyV1Error::UnsafePath(path.into()));
    }
    Ok(())
}

// The caller chooses the checkout root. Reject symlinks in every archive component.
fn read_archive(root: &Path, path: &str) -> Checked<Vec<u8>> {
    validate_archive_path(path)?;
    let read_error = |err| LegacyV1Error::Read(path.into(), err);
    let mut full = root.to_path_buf();
    for component in path.split('/') {
        full.push(component);
        let meta = fs::symlink_metadata(&full).map_err(read_error)?;
        if !meta.is_dir() && !meta.is_file() {
            return Err(LegacyV1Error::UnsafePath(path.into()));
        }
    }
    fs::read(full).map_err(read_error)
}

fn decode<'a>(path: &str, bytes: &'a [u8]) -> Checked<&'a str> {
    std::str::from_utf8(bytes).map_err(|_| LegacyV1Error::InvalidUtf8(path.into()))
}

/// Parse only section 2, Table 1 of the archive guide, preserving the listed order.
///
/// This validates the table's structure and requires at least five distinct pins.
/// It does not read files or authenticate the digests against release constants.
///
/// # Errors
///
/// Returns [`LegacyV1Error::InvalidTable1`] on missing section/caption headers, malformed rows,
/// duplicate archived paths, invalid SHA-256 digests, or fewer than five artifacts, and
/// [`LegacyV1Error::UnsafePath`] if any listed path escapes `legacy/`.
pub fn parse_provenance_table1_pins(
    markdown: &str,
) -> Result<Vec<ProvenanceTable1Pin>, LegacyV1Error> {
    parse_table1(markdown, false)
}

fn parse_table1(markdown: &str, authenticate_csvs: bool) -> Checked<Vec<ProvenanceTable1Pin>> {
    let invalid = |reason: &str| LegacyV1Error::InvalidTable1(reason.into());
    let mut lines = markdown.lines().map(str::trim);
    if !lines.any(|s| s.starts_with("## 2.")) {
        return Err(invalid("missing section 2"));
    }
    let mut section = lines
        .take_while(|s| !s.starts_with("## "))
        .filter(|s| !s.is_empty());
    if !section.any(|s| s.trim_start_matches("**").starts_with("Table 1.")) {
        return Err(invalid("missing Table 1 caption"));
    }
    let mut pins = Vec::new();
    let mut paths = BTreeSet::new();
    for line in section {
        let mut cells = line
            .strip_prefix('|')
            .and_then(|s| s.strip_suffix('|'))
            .ok_or_else(|| invalid("malformed table row"))?
            .split('|')
            .map(str::trim);
        let (Some(path), Some(role), Some(token), None) =
            (cells.next(), cells.next(), cells.next(), cells.next())
        else {
            return Err(invalid("expected three cells"));
        };
        if pins.is_empty()
            && ([path, role, token] == ["Archived path", "Role", "SHA-256 digest"]
                || [path, role, token].iter().all(|cell| {
                    let rule = cell.trim_matches(':');
                    rule.len() >= 3 && rule.bytes().all(|b| b == b'-')
                }))
        {
            continue;
        }
        validate_archive_path(path)?;
        if !paths.insert(path) {
            return Err(invalid(&format!("duplicate archived path {path}")));
        }
        if role.is_empty() {
            return Err(invalid("empty role"));
        }
        let digest = token
            .strip_prefix("`sha256:")
            .and_then(|s| s.strip_suffix('`'));
        if authenticate_csvs
            && let Some(&(_, expected)) = CSV_PINS.iter().find(|&&(csv, _)| csv == path)
            && digest != Some(expected)
        {
            return Err(LegacyV1Error::ProvenancePinMismatch {
                path: path.into(),
                expected: expected.into(),
                actual: Some(digest.unwrap_or(token).into()),
            });
        }
        let sha256 = digest
            .filter(|s| {
                s.len() == 64
                    && s.bytes()
                        .all(|b| b.is_ascii_digit() || (b'a'..=b'f').contains(&b))
            })
            .ok_or_else(|| invalid(&format!("invalid SHA-256 for {path}")))?;
        pins.push(ProvenanceTable1Pin {
            archived_path: path.into(),
            role: role.into(),
            sha256: sha256.into(),
        });
    }
    if authenticate_csvs {
        for (path, expected) in CSV_PINS {
            if !paths.contains(path) {
                return Err(LegacyV1Error::ProvenancePinMismatch {
                    path: path.into(),
                    expected: expected.into(),
                    actual: None,
                });
            }
        }
    }
    if pins.len() < CSV_PINS.len() {
        return Err(invalid("fewer than five artifacts"));
    }
    Ok(pins)
}

fn read_provenance(root: &Path, path: &str) -> Checked<(String, Vec<ProvenanceTable1Pin>)> {
    validate_provenance_path(path)?;
    let bytes = read_archive(root, path)?;
    let pins = parse_table1(decode(path, &bytes)?, true)?;
    Ok((sha256_hex(&bytes), pins))
}

fn verify_bytes(path: &str, expected: &str, bytes: &[u8]) -> Checked<VerifiedLegacyArtifact> {
    let actual = sha256_hex(bytes);
    if actual != expected {
        return Err(if path.ends_with(".csv") {
            LegacyV1Error::CsvSha256Mismatch {
                path: path.into(),
                expected: expected.into(),
                actual,
            }
        } else {
            LegacyV1Error::ArtifactSha256Mismatch {
                path: path.into(),
                expected: expected.into(),
                actual,
            }
        });
    }
    Ok(VerifiedLegacyArtifact {
        rel_path: path.into(),
        byte_length: bytes.len() as u64,
        sha256: actual,
    })
}

/// Verify all Table 1 files, including scripts and binary figures, in document order.
///
/// The complete archive has at least 19 entries. CSV pins must also match `v1.2.0`.
/// The normalized manuscript sources in Table 2 are deliberately excluded.
///
/// # Errors
///
/// Returns [`LegacyV1Error`] if `provenance_rel_path` is unsafe or unreadable, Table 1 is
/// malformed or contains fewer than [`LEGACY_PROVENANCE_TABLE1_MIN_ARTIFACTS`] entries, any CSV pin
/// disagrees with `v1.2.0`, or any listed file fails SHA-256 verification on disk.
pub fn verify_provenance_table1_files(
    repo_root: &Path,
    provenance_rel_path: &str,
) -> Result<Vec<VerifiedLegacyArtifact>, LegacyV1Error> {
    let (_, pins) = read_provenance(repo_root, provenance_rel_path)?;
    if pins.len() < LEGACY_PROVENANCE_TABLE1_MIN_ARTIFACTS {
        return Err(LegacyV1Error::InvalidTable1(
            "fewer than 19 archived artifacts".into(),
        ));
    }
    pins.into_iter()
        .map(|pin| {
            let bytes = read_archive(repo_root, &pin.archived_path)?;
            verify_bytes(&pin.archived_path, &pin.sha256, &bytes)
        })
        .collect()
}

fn csv_error(path: &str, record: usize, detail: impl Into<String>) -> LegacyV1Error {
    LegacyV1Error::InvalidCsv {
        path: path.into(),
        record,
        detail: detail.into(),
    }
}

// RFC 4180 quoting with LF as well as CRLF record boundaries. Newlines inside
// quoted fields are data, so record numbers need not equal physical line numbers.
fn csv_records(path: &str, text: &str) -> Checked<Vec<Vec<String>>> {
    let mut chars = text.chars().peekable();
    let mut records = Vec::new();
    while chars.peek().is_some() {
        let error = |why: &str| csv_error(path, records.len() + 1, why);
        let mut row = Vec::new();
        loop {
            let mut field = String::new();
            if chars.next_if_eq(&'"').is_some() {
                loop {
                    match chars.next() {
                        Some('"') if chars.next_if_eq(&'"').is_some() => field.push('"'),
                        Some('"') => break,
                        Some(c) => field.push(c),
                        None => return Err(error("unclosed quoted field")),
                    }
                }
            } else {
                while let Some(c) = chars.next_if(|c| !matches!(c, ',' | '\r' | '\n')) {
                    if c == '"' {
                        return Err(error("quote in unquoted field"));
                    }
                    field.push(c);
                }
            }
            row.push(field);
            match chars.next() {
                Some(',') => continue,
                Some('\n') | None => break,
                Some('\r') if chars.next_if_eq(&'\n').is_some() => break,
                Some('\r') => return Err(error("bare carriage return")),
                _ => return Err(error("characters after closing quote")),
            }
        }
        records.push(row);
    }
    Ok(records)
}

struct Record<'a> {
    path: &'a str,
    number: usize,
    names: &'a [&'a str],
    cells: &'a [String],
}

impl Record<'_> {
    fn error(&self, detail: impl Into<String>) -> LegacyV1Error {
        csv_error(self.path, self.number, detail)
    }

    fn invalid(&self, col: usize) -> LegacyV1Error {
        self.error(format!(
            "invalid {}: {:?}",
            self.names[col], self.cells[col]
        ))
    }

    fn label(&self, col: usize) -> Checked<String> {
        let text = self.cells[col].trim();
        if text.is_empty() {
            return Err(self.invalid(col));
        }
        Ok(text.into())
    }

    fn integer(&self, col: usize) -> Checked<u32> {
        let text = &self.cells[col];
        if !text.bytes().all(|b| b.is_ascii_digit()) {
            return Err(self.invalid(col));
        }
        text.parse().map_err(|_| self.invalid(col))
    }

    fn number(&self, col: usize, valid: impl FnOnce(f64) -> bool) -> Checked<f64> {
        self.cells[col]
            .parse::<f64>()
            .ok()
            .filter(|&v| v.is_finite() && valid(v))
            .ok_or_else(|| self.invalid(col))
    }

    fn unit(&self, col: usize) -> Checked<f64> {
        self.number(col, |v| (0.0..=1.0).contains(&v))
    }

    fn positive(&self, col: usize) -> Checked<f64> {
        self.number(col, |v| v > 0.0)
    }

    fn nonnegative(&self, col: usize) -> Checked<f64> {
        self.number(col, |v| v >= 0.0)
    }
}

fn table<T>(
    path: &str,
    text: &str,
    header: &str,
    mut parse: impl FnMut(&Record<'_>, Option<&T>) -> Checked<T>,
) -> Checked<Vec<T>> {
    let records = csv_records(path, text)?;
    let names: Vec<_> = header.split(',').collect();
    let mut records = records.iter();
    if records.next().is_none_or(|fields| fields != &names) {
        return Err(csv_error(path, 1, format!("expected header {header}")));
    }
    let mut rows = Vec::new();
    for (i, cells) in records.enumerate() {
        let row = Record {
            path,
            number: i + 2,
            names: &names,
            cells,
        };
        if cells.len() != names.len() {
            return Err(row.error(format!(
                "expected {} columns, found {}",
                names.len(),
                cells.len()
            )));
        }
        rows.push(parse(&row, rows.last())?);
    }
    if rows.is_empty() {
        return Err(csv_error(path, 2, "missing data rows"));
    }
    Ok(rows)
}

const STRESS_HEADER: &str = "btc_price,difficulty_factor,cap_WULF,cap_CIFR,cap_CORZ,cap_MARA,cap_RIOT,cap_CLSK,security_degradation";
const CONTENT_HEADER: &str = "date,block_utilization,inscription_density,pollution_probability,cumulative_tainted_pct,fee_displacement_ratio";
const CONCENTRATION_HEADER: &str = "scenario,top_entity_share,nakamoto_coeff,hhi,cr_score";
const CASCADE_HEADER: &str = "month,pollution_rate,btc_price,exits_this_month,btc_sold_this_month,remaining_institutional_btc,institutional_pct_remaining";
const RISK_HEADER: &str = "holder,ticker,btc_holdings,usd_at_risk,compliance_strictness,pollution_threshold,months_to_trigger,trigger_prob_24m,price_impact_pct,jurisdiction";

fn parse_stress(text: &str) -> Checked<Vec<LegacyStressTestRow>> {
    table(
        LEGACY_STRESS_TEST_CSV_PATH,
        text,
        STRESS_HEADER,
        |r, prev: Option<&LegacyStressTestRow>| {
            let btc_price_usd = r.positive(0)?;
            if prev.is_some_and(|p| p.btc_price_usd <= btc_price_usd) {
                return Err(r.error("btc_price must strictly decrease"));
            }
            Ok(LegacyStressTestRow {
                btc_price_usd,
                difficulty_factor: r.positive(1)?,
                cap_wulf: r.unit(2)?,
                cap_cifr: r.unit(3)?,
                cap_corz: r.unit(4)?,
                cap_mara: r.unit(5)?,
                cap_riot: r.unit(6)?,
                cap_clsk: r.unit(7)?,
                security_degradation: r.unit(8)?,
            })
        },
    )
}

fn is_baseline_date(text: &str) -> bool {
    let bytes = text.as_bytes();
    if bytes.len() != 10
        || bytes[4] != b'-'
        || bytes[7] != b'-'
        || text > LEGACY_V1_RELEASE_DATE_UTC
    {
        return false;
    }
    let mut parts = text.split('-').map(|s| {
        if s.bytes().all(|b| b.is_ascii_digit()) {
            s.parse::<u32>().ok()
        } else {
            None
        }
    });
    let (Some(Some(year)), Some(Some(month)), Some(Some(day)), None) =
        (parts.next(), parts.next(), parts.next(), parts.next())
    else {
        return false;
    };
    let leap = year.is_multiple_of(4) && (!year.is_multiple_of(100) || year.is_multiple_of(400));
    let last = match month {
        2 if leap => 29,
        2 => 28,
        4 | 6 | 9 | 11 => 30,
        1 | 3 | 5 | 7 | 8 | 10 | 12 => 31,
        _ => return false,
    };
    year > 0 && (1..=last).contains(&day)
}

fn parse_content(text: &str) -> Checked<Vec<LegacyContentPollutionRow>> {
    table(
        LEGACY_CONTENT_POLLUTION_CSV_PATH,
        text,
        CONTENT_HEADER,
        |r, prev: Option<&LegacyContentPollutionRow>| {
            let date = r.cells[0].as_str();
            if !is_baseline_date(date) || prev.is_some_and(|p| p.date_utc.as_str() >= date) {
                return Err(r.invalid(0));
            }
            Ok(LegacyContentPollutionRow {
                date_utc: date.into(),
                block_utilization: r.unit(1)?,
                inscription_density: r.nonnegative(2)?,
                pollution_probability: r.unit(3)?,
                cumulative_tainted_fraction: r.unit(4)?,
                fee_displacement_ratio: r.unit(5)?,
            })
        },
    )
}

fn parse_concentration(text: &str) -> Checked<Vec<LegacyHashrateConcentrationRow>> {
    let mut scenarios = BTreeSet::new();
    table(
        LEGACY_HASHRATE_CONCENTRATION_CSV_PATH,
        text,
        CONCENTRATION_HEADER,
        |r, prev: Option<&LegacyHashrateConcentrationRow>| {
            let scenario = r.label(0)?;
            if !scenarios.insert(scenario.clone()) {
                return Err(r.error("duplicate scenario"));
            }
            let top_entity_share = r.number(1, |v| v > 0.0 && v <= 1.0)?;
            if prev.is_some_and(|p| p.top_entity_share >= top_entity_share) {
                return Err(r.error("top_entity_share must strictly increase"));
            }
            let nakamoto_coeff = r.integer(2)?;
            if nakamoto_coeff == 0 {
                return Err(r.invalid(2));
            }
            Ok(LegacyHashrateConcentrationRow {
                scenario,
                top_entity_share,
                nakamoto_coeff,
                hhi_points: r.number(3, |v| v > 0.0 && v <= 10_000.0)?,
                cr_score: r.number(4, |v| (0.0..=100.0).contains(&v))?,
            })
        },
    )
}

fn parse_cascade(text: &str) -> Checked<Vec<LegacyInstitutionalExitCascadeRow>> {
    table(
        LEGACY_INSTITUTIONAL_EXIT_CASCADE_CSV_PATH,
        text,
        CASCADE_HEADER,
        |r, _| {
            let month = r.integer(0)?;
            if usize::try_from(month).ok() != Some(r.number - 2) {
                return Err(r.error("months must be contiguous starting at zero"));
            }
            let mut exits_this_month = Vec::new();
            if !r.cells[3].is_empty() {
                for ticker in r.cells[3].split(',').map(str::trim) {
                    if ticker.is_empty() || !ticker.bytes().all(|b| b.is_ascii_uppercase()) {
                        return Err(r.invalid(3));
                    }
                    exits_this_month.push(ticker.to_owned());
                }
            }
            Ok(LegacyInstitutionalExitCascadeRow {
                month,
                pollution_rate: r.unit(1)?,
                btc_price_usd: r.positive(2)?,
                exits_this_month,
                btc_sold_this_month: r.nonnegative(4)?,
                remaining_institutional_btc: r.nonnegative(5)?,
                institutional_pct_remaining: r.number(6, |v| (0.0..=100.0).contains(&v))?,
            })
        },
    )
}

fn parse_risk(text: &str) -> Checked<Vec<LegacyInstitutionalExitRiskRow>> {
    let mut tickers = BTreeSet::new();
    table(
        LEGACY_INSTITUTIONAL_EXIT_RISK_CSV_PATH,
        text,
        RISK_HEADER,
        |r, _| {
            let ticker = r.label(1)?;
            if !tickers.insert(ticker.clone()) {
                return Err(r.error("duplicate ticker"));
            }
            Ok(LegacyInstitutionalExitRiskRow {
                holder: r.label(0)?,
                ticker,
                btc_holdings: r.positive(2)?,
                usd_at_risk: r.positive(3)?,
                compliance_strictness: r.unit(4)?,
                pollution_threshold: r.number(5, |v| v > 0.0 && v <= 1.0)?,
                months_to_trigger: r.nonnegative(6)?,
                trigger_prob_24m: r.unit(7)?,
                price_impact_pct: r.nonnegative(8)?,
                jurisdiction: r.label(9)?,
            })
        },
    )
}

fn reconcile(
    risk: &[LegacyInstitutionalExitRiskRow],
    cascade: &[LegacyInstitutionalExitCascadeRow],
    tol: f64,
) -> Checked<()> {
    let mut holdings: BTreeMap<_, _> = risk
        .iter()
        .map(|r| (r.ticker.as_str(), r.btc_holdings))
        .collect();
    let mut previous: f64 = risk.iter().map(|r| r.btc_holdings).sum();
    let opening = cascade
        .first()
        .ok_or_else(|| LegacyV1Error::CascadeMismatch(0, "missing opening month".into()))?;
    let opening_balance = opening.remaining_institutional_btc + opening.btc_sold_this_month;
    if !previous.is_finite() || (previous - opening_balance).abs() > tol {
        return Err(LegacyV1Error::CascadeMismatch(
            0,
            format!("opening inventory {previous} BTC, ledger {opening_balance} BTC"),
        ));
    }
    for row in cascade {
        let mismatch = |reason| LegacyV1Error::CascadeMismatch(row.month, reason);
        let mut expected = 0.0;
        for ticker in &row.exits_this_month {
            // Removing a holding also prevents another sale in this or any later month.
            expected += holdings
                .remove(ticker.as_str())
                .ok_or_else(|| mismatch(format!("unknown or repeated exit {ticker}")))?;
        }
        let sold = row.btc_sold_this_month;
        if (row.exits_this_month.is_empty() && sold != 0.0) || (expected - sold).abs() > tol {
            return Err(mismatch(format!(
                "exiting holders owned {expected} BTC, sold {sold} BTC"
            )));
        }
        if (previous - sold - row.remaining_institutional_btc).abs() > tol {
            return Err(mismatch(format!(
                "{previous} BTC less {sold} BTC does not match closing {} BTC",
                row.remaining_institutional_btc
            )));
        }
        previous = row.remaining_institutional_btc;
    }
    Ok(())
}

fn load_csv<T>(
    root: &Path,
    (path, expected): (&str, &str),
    parse: fn(&str) -> Checked<Vec<T>>,
) -> Checked<(VerifiedLegacyArtifact, Vec<T>)> {
    let bytes = read_archive(root, path)?;
    let receipt = verify_bytes(path, expected, &bytes)?;
    let rows = parse(decode(path, &bytes)?)?;
    Ok((receipt, rows))
}

/// Authenticate Table 1's five CSV pins, hash raw files before decoding, parse
/// the verified bytes and reconcile the entire exit ledger against opening holdings.
///
/// This does not require the non-CSV artifacts. Use [`verify_provenance_table1_files`]
/// for a full archive audit.
///
/// # Errors
///
/// Returns [`LegacyV1Error`] if `policy` is invalid, `PROVENANCE.md` cannot be authenticated, any
/// CSV fails raw-byte SHA-256 verification or schema/domain checks, or the 36-month institutional
/// exit ledger fails conservation against opening holdings.
pub fn load_verified_legacy_v1_baseline(
    repo_root: &Path,
    policy: &LegacyV1VerificationPolicy,
) -> Result<LegacyV1BaselineBundle, LegacyV1Error> {
    policy.validate()?;
    let (provenance_sha256, _) = read_provenance(repo_root, &policy.provenance_rel_path)?;
    let [stress, content, concentration, cascade, risk] = CSV_PINS;
    let (stress_test_artifact, stress_test) = load_csv(repo_root, stress, parse_stress)?;
    let (content_pollution_artifact, content_pollution) =
        load_csv(repo_root, content, parse_content)?;
    let (hashrate_concentration_artifact, hashrate_concentration) =
        load_csv(repo_root, concentration, parse_concentration)?;
    let (institutional_exit_cascade_artifact, institutional_exit_cascade) =
        load_csv(repo_root, cascade, parse_cascade)?;
    let (institutional_exit_risk_artifact, institutional_exit_risk) =
        load_csv(repo_root, risk, parse_risk)?;
    reconcile(
        &institutional_exit_risk,
        &institutional_exit_cascade,
        policy.cascade_conservation_abs_tol,
    )?;
    Ok(LegacyV1BaselineBundle {
        provenance_rel_path: policy.provenance_rel_path.clone(),
        provenance_sha256,
        stress_test_artifact,
        content_pollution_artifact,
        hashrate_concentration_artifact,
        institutional_exit_cascade_artifact,
        institutional_exit_risk_artifact,
        stress_test,
        content_pollution,
        hashrate_concentration,
        institutional_exit_cascade,
        institutional_exit_risk,
    })
}

#[cfg(test)]
#[allow(clippy::unwrap_used)]
mod tests {
    use super::*;
    use std::error::Error;
    use std::path::PathBuf;

    const GUIDE: &str = "legacy/PROVENANCE.md";

    fn root() -> PathBuf {
        Path::new(env!("CARGO_MANIFEST_DIR")).join("../../..")
    }

    fn policy() -> LegacyV1VerificationPolicy {
        LegacyV1VerificationPolicy {
            provenance_rel_path: GUIDE.into(),
            cascade_conservation_abs_tol: 1.0e-9,
        }
    }

    #[test]
    fn error_diagnostics_distinguish_all_variants() {
        use LegacyV1Error as E;
        crate::tests::assert_distinct_diagnostics(&[
            E::InvalidTolerance,
            E::UnsafePath("p".into()),
            E::Read("p".into(), std::io::Error::other("missing")),
            E::InvalidUtf8("p".into()),
            E::InvalidTable1("invalid".into()),
            E::ProvenancePinMismatch {
                path: "p".into(),
                expected: "a".into(),
                actual: None,
            },
            E::CsvSha256Mismatch {
                path: "p".into(),
                expected: "a".into(),
                actual: "b".into(),
            },
            E::ArtifactSha256Mismatch {
                path: "p".into(),
                expected: "a".into(),
                actual: "b".into(),
            },
            E::InvalidCsv {
                path: "p".into(),
                record: 3,
                detail: "invalid".into(),
            },
            E::CascadeMismatch(3, "invalid".into()),
        ]);
    }

    #[test]
    fn full_release_and_typed_bundle_agree() {
        let root = root();
        let files = verify_provenance_table1_files(&root, GUIDE).unwrap();
        assert_eq!(files.len(), 19);
        assert_eq!(files[0].rel_path, "legacy/python-v1/__init__.py");
        assert_eq!(files[18].rel_path, "legacy/paper-v1/paper.pdf");
        for file in &files {
            let raw = fs::read(root.join(&file.rel_path)).unwrap();
            assert_eq!(file.byte_length, raw.len() as u64);
            assert_eq!(file.sha256, sha256_hex(&raw));
        }
        let b = load_verified_legacy_v1_baseline(&root, &policy()).unwrap();
        assert_eq!(b.provenance_rel_path, GUIDE);
        assert_eq!(
            b.provenance_sha256,
            sha256_hex(&fs::read(root.join(GUIDE)).unwrap())
        );
        let receipts = [
            &b.stress_test_artifact,
            &b.content_pollution_artifact,
            &b.hashrate_concentration_artifact,
            &b.institutional_exit_cascade_artifact,
            &b.institutional_exit_risk_artifact,
        ];
        for ((path, digest), receipt) in CSV_PINS.into_iter().zip(receipts) {
            assert_eq!(receipt.rel_path, path);
            assert_eq!(receipt.sha256, digest);
            assert!(files.contains(receipt));
        }
        assert_eq!(b.stress_test.len(), 50);
        assert_eq!(b.stress_test[0].btc_price_usd, 100_000.0);
        assert_eq!(b.stress_test[49].btc_price_usd, 20_000.0);
        assert_eq!(b.content_pollution.len(), 12);
        assert_eq!(b.content_pollution[11].date_utc, "2025-05-01");
        assert_eq!(
            b.content_pollution[11].cumulative_tainted_fraction,
            0.1034090909090909
        );
        assert_eq!(b.hashrate_concentration.len(), 5);
        assert_eq!(b.hashrate_concentration[0].hhi_points, 1612.0);
        assert_eq!(b.institutional_exit_risk.len(), 10);
        assert_eq!(b.institutional_exit_risk[0].ticker, "IBIT");
        let c = &b.institutional_exit_cascade;
        assert_eq!(c.len(), 36);
        assert_eq!(c[0].remaining_institutional_btc, 1_150_500.0);
        assert!(c[0].exits_this_month.is_empty());
        assert_eq!(c[7].exits_this_month, ["BTCC", "ABTC"]);
        assert_eq!(c[11].exits_this_month, ["IBIT", "HODL", "BTCO"]);
        assert_eq!(c[11].btc_sold_this_month, 590_500.0);
        assert_eq!(c[35].remaining_institutional_btc, 0.0);
        reconcile(&b.institutional_exit_risk, c, 0.0).unwrap();
    }

    #[test]
    fn policy_validation_precedes_file_access() {
        let mut p = policy();
        for path in [
            "",
            "/legacy/a.md",
            "outside/a.md",
            "legacy/./a.md",
            "legacy/../a.md",
            "legacy//a.md",
            "legacy/ doc/a.md",
            "legacy/doc /a.md",
            "legacy/doc./a.md",
            "legacy/a.md/",
            "legacy/\\a.md",
            "legacy/a\r.md",
            "legacy/a\n.md",
            "legacy/a\0.md",
            "legacy/.md",
            "legacy/a.MD",
            "legacy/x.csv",
            "legacy/C:/a.md",
        ] {
            p.provenance_rel_path = path.into();
            assert!(
                matches!(p.validate(), Err(LegacyV1Error::UnsafePath(_))),
                "{path:?}"
            );
            assert!(matches!(
                verify_provenance_table1_files(&root(), path),
                Err(LegacyV1Error::UnsafePath(_))
            ));
        }
        p.provenance_rel_path = "legacy/doc/pins.md".into();
        for tolerance in [0.0, 0.999] {
            p.cascade_conservation_abs_tol = tolerance;
            p.validate().unwrap();
        }
        for tolerance in [-0.1, 1.0, f64::NAN, f64::INFINITY, f64::NEG_INFINITY] {
            p.cascade_conservation_abs_tol = tolerance;
            assert!(matches!(
                load_verified_legacy_v1_baseline(&root(), &p),
                Err(LegacyV1Error::InvalidTolerance)
            ));
        }
    }

    fn guide() -> String {
        let mut text = String::from(
            "## 2. Archive\n\n**Table 1.** Archive\n\n| Archived path | Role | SHA-256 digest |\n|---|---|---|\n",
        );
        for (path, sha) in CSV_PINS {
            text.push_str(&format!("| {path} | output | `sha256:{sha}` |\n"));
        }
        text
    }

    #[test]
    fn table_scope_structure_uniqueness_and_hex_are_strict() {
        let text = guide();
        let pins =
            parse_provenance_table1_pins(&format!("{text}\n## 3. Other\n| bad | row | here |\n"))
                .unwrap();
        assert_eq!(pins.len(), 5);
        assert_eq!(
            pins[0],
            ProvenanceTable1Pin {
                archived_path: CSV_PINS[0].0.into(),
                role: "output".into(),
                sha256: CSV_PINS[0].1.into()
            }
        );
        for broken in [
            String::new(),
            text.replace("## 2.", "## 1."),
            text.replace("Table 1.", "Table 2."),
            text.lines().take(10).collect::<Vec<_>>().join("\n"),
            text.replace(CSV_PINS[0].0, CSV_PINS[1].0),
            text.replace("| output |", "| |"),
            text.replace("| output |", "| output | extra |"),
            text.replace("| output |", "| output "),
            text.replace("`sha256:", "sha256:"),
            text.replace("` |", " |"),
            text.replace(CSV_PINS[0].1, "ab"),
            text.replace(CSV_PINS[0].1, &"A".repeat(64)),
            text.replace(CSV_PINS[0].1, &"g".repeat(64)),
            format!("{text}not a row"),
        ] {
            assert!(parse_provenance_table1_pins(&broken).is_err(), "{broken}");
        }
        for path in [
            "legacy/../other",
            "legacy/./a",
            "elsewhere/file",
            "/legacy/file",
            "legacy/dir\\file",
        ] {
            assert!(matches!(
                parse_provenance_table1_pins(&text.replace(CSV_PINS[0].0, path)),
                Err(LegacyV1Error::UnsafePath(_))
            ));
        }
    }

    #[test]
    fn a_rewritten_or_omitted_pin_cannot_redefine_the_archive() {
        let original = guide();
        parse_table1(&original, true).unwrap();
        for (path, expected) in CSV_PINS {
            let changed = original.replace(expected, &"0".repeat(64));
            assert!(parse_provenance_table1_pins(&changed).is_ok());
            assert!(
                matches!(parse_table1(&changed, true), Err(LegacyV1Error::ProvenancePinMismatch { path: p, expected: e, actual: Some(a) }) if p == path && e == expected && a == "0".repeat(64))
            );
            let omitted = original
                .lines()
                .filter(|line| !line.contains(path))
                .collect::<Vec<_>>()
                .join("\n");
            assert!(
                matches!(parse_table1(&omitted, true), Err(LegacyV1Error::ProvenancePinMismatch { path: p, actual: None, .. }) if path == p)
            );
            let mut raw = fs::read(root().join(path)).unwrap();
            raw[0] = 0xff;
            assert!(
                matches!(verify_bytes(path, expected, &raw), Err(LegacyV1Error::CsvSha256Mismatch { path: p, expected: e, actual: a }) if p == path && e == expected && a == sha256_hex(&raw))
            );
        }
        assert!(matches!(
            verify_bytes("legacy/paper.pdf", "bad", b"pdf"),
            Err(LegacyV1Error::ArtifactSha256Mismatch { .. })
        ));
        assert!(matches!(
            decode("x", &[0xff]),
            Err(LegacyV1Error::InvalidUtf8(_))
        ));
    }

    #[test]
    fn csv_quoting_escapes_record_endings_and_empty_cells() {
        for eol in ["\r\n", "\n"] {
            let input = format!("a,\"b,c\",\"d\"\"e\",{eol},\"\",\"x\r\ny\",z{eol}");
            let records = csv_records("x", &input).unwrap();
            assert_eq!(records, [["a", "b,c", "d\"e", ""], ["", "", "x\r\ny", "z"]]);
        }
        assert_eq!(csv_records("x", "\"quoted\",").unwrap(), [["quoted", ""]]);
        assert!(csv_records("x", "").unwrap().is_empty());
        for malformed in [
            "\"unclosed",
            "\"closed\"!",
            "bad\"quote",
            "\"x\" ",
            "\"\"\"",
        ] {
            assert!(
                matches!(
                    csv_records("test", &format!("header\n{malformed}")),
                    Err(LegacyV1Error::InvalidCsv { record: 2, .. })
                ),
                "{malformed:?}"
            );
        }
    }

    #[test]
    fn csv_bare_cr_after_crlf_identifies_the_logical_record() {
        for malformed in ["x\ry", "x\r"] {
            let input = format!("\"a\r\nb\",c\r\n{malformed}");
            assert!(matches!(
                csv_records("test", &input),
                Err(LegacyV1Error::InvalidCsv { record: 2, detail, .. })
                    if detail == "bare carriage return"
            ));
        }
    }

    fn check_rows<T>(
        parse: fn(&str) -> Checked<Vec<T>>,
        header: &str,
        valid: &str,
        invalid: &[(usize, &str)],
    ) {
        assert!(parse(&format!("{header}\n{valid}\n")).is_ok());
        for broken in [
            String::new(),
            header.into(),
            format!("wrong\n{valid}"),
            format!("{header}\n{valid},"),
            format!("{header}\nshort"),
            format!("{header}\n{valid}\n\n"),
        ] {
            assert!(parse(&broken).is_err(), "{broken:?}");
        }
        for &(col, value) in invalid {
            let mut cells = valid.split(',').collect::<Vec<_>>();
            cells[col] = value;
            let broken = format!("{header}\n{}", cells.join(","));
            assert!(
                matches!(
                    parse(&broken),
                    Err(LegacyV1Error::InvalidCsv { record: 2, .. })
                ),
                "{broken:?}"
            );
        }
    }

    #[test]
    fn stress_price_order_bounds_and_ticker_mapping() {
        let s = "10,1,0,0.2,0.3,0.4,0.5,1,0.7";
        check_rows(
            parse_stress,
            STRESS_HEADER,
            s,
            &[
                (0, "0"),
                (0, "inf"),
                (1, "-1"),
                (1, "0"),
                (2, "NaN"),
                (3, "-0.1"),
                (4, "1.01"),
                (5, "inf"),
                (6, "-1"),
                (7, "2"),
                (8, "1.1"),
            ],
        );
        let rows = parse_stress(&format!("{STRESS_HEADER}\n{s}")).unwrap();
        let row = &rows[0];
        assert_eq!(row.difficulty_factor, 1.0);
        assert_eq!(row.security_degradation, 0.7);
        for (ticker, value) in [
            ("WULF", 0.0),
            ("CIFR", 0.2),
            ("CORZ", 0.3),
            ("MARA", 0.4),
            ("RIOT", 0.5),
            ("CLSK", 1.0),
        ] {
            assert_eq!(row.capitulation_by_ticker(ticker), Some(value));
        }
        assert_eq!(row.capitulation_by_ticker("riot"), None);
        for next in [10, 11] {
            assert!(
                parse_stress(&format!("{STRESS_HEADER}\n{s}\n{next},1,0,0,0,0,0,0,0")).is_err()
            );
        }
    }

    #[test]
    fn pollution_calendar_cutoff_order_and_unit_scale() {
        let s = "2024-02-29,1,2,0,0.1,1";
        check_rows(
            parse_content,
            CONTENT_HEADER,
            s,
            &[
                (0, "2023-02-29"),
                (1, "1.1"),
                (2, "-1"),
                (2, "NaN"),
                (3, "-0.1"),
                (4, "10"),
                (5, "inf"),
            ],
        );
        for valid in [
            "2000-02-29",
            "1900-02-28",
            "2026-02-17",
            "2023-04-30",
            "2023-12-31",
        ] {
            assert!(is_baseline_date(valid));
        }
        for bad in [
            "",
            "0000-01-01",
            "1900-02-29",
            "2026-02-18",
            "2024-04-31",
            "2025-13-01",
            "2025-00-01",
            "2025-01-00",
            "2025-01-32",
            "2025-2-02",
            // Valid numeric components, but only one separator is in the right column.
            "025-002-17",
            "2025-2-017",
            "2025/02/02",
            "2025-+1-01",
            "2025-01-0é",
            "2025-01-01 ",
        ] {
            assert!(!is_baseline_date(bad), "{bad}");
        }
        for date in ["2024-02-29", "2024-02-28"] {
            assert!(parse_content(&format!("{CONTENT_HEADER}\n{s}\n{date},0,0,0,0,0")).is_err());
        }
    }

    #[test]
    fn concentration_scenario_order_integer_and_point_scale() {
        let s = "Base,0.5,1,2500,100";
        check_rows(
            parse_concentration,
            CONCENTRATION_HEADER,
            s,
            &[
                (0, " "),
                (1, "0"),
                (1, "1.1"),
                (2, "0"),
                (2, "+1"),
                (2, "1.0"),
                (2, "4294967296"),
                (3, "0"),
                (3, "10001"),
                (4, "-1"),
                (4, "101"),
            ],
        );
        let rows =
            parse_concentration(&format!("{CONCENTRATION_HEADER}\n{s}\nMax,1,2,10000,0")).unwrap();
        assert_eq!(rows[0].hhi_unit_scale(), 0.25);
        assert_eq!(rows[1].hhi_unit_scale(), 1.0);
        for next in ["Base,1", "Other,0.5", "Other,0.4"] {
            assert!(
                parse_concentration(&format!("{CONCENTRATION_HEADER}\n{s}\n{next},1,1,0")).is_err()
            );
        }
    }

    #[test]
    fn cascade_sequence_ticker_syntax_and_risk_inventory() {
        let month = "0,0,1,,0,10,100";
        check_rows(
            parse_cascade,
            CASCADE_HEADER,
            month,
            &[
                (0, "1"),
                (0, "0.0"),
                (1, "1.1"),
                (2, "0"),
                (3, "abc"),
                (3, " "),
                (3, "\"BTCC, \""),
                (3, "\",ABTC\""),
                (4, "-1"),
                (5, "-1"),
                (6, "101"),
                (6, "-1"),
            ],
        );
        for next in [0, 2] {
            assert!(
                parse_cascade(&format!("{CASCADE_HEADER}\n{month}\n{next},1,1,A,10,0,0")).is_err()
            );
        }
        let risk = "Fund,A,10,100,0,1,0,1,0,US";
        check_rows(
            parse_risk,
            RISK_HEADER,
            risk,
            &[
                (0, ""),
                (1, " "),
                (2, "0"),
                (3, "0"),
                (4, "1.1"),
                (5, "0"),
                (5, "1.1"),
                (6, "-1"),
                (7, "NaN"),
                (7, "1.2"),
                (8, "-1"),
                (9, ""),
            ],
        );
        assert!(parse_risk(&format!("{RISK_HEADER}\n{risk}\n{risk}")).is_err());
    }

    #[test]
    fn ledger_matches_sales_balances_and_tolerance_independently() {
        let risk = parse_risk(&format!(
            "{RISK_HEADER}\nFund,A,4,40,0,1,0,1,0,US\nOther,B,6,60,1,1,0,0,0,CA"
        ))
        .unwrap();
        let mut c = parse_cascade(&format!(
            "{CASCADE_HEADER}\n0,0,1,A,4,6,60\n1,0,1,,0,6,60\n2,0,1,B,6,0,0"
        ))
        .unwrap();
        reconcile(&risk, &c, 0.0).unwrap();
        assert!(reconcile(&risk, &[], 0.0).is_err());
        assert!(matches!(
            reconcile(&risk[..1], &c, 0.0),
            Err(LegacyV1Error::CascadeMismatch(0, detail)) if detail.starts_with("opening inventory")
        ));
        c[1].remaining_institutional_btc = 6.25;
        reconcile(&risk, &c, 0.25).unwrap();
        assert!(matches!(
            reconcile(&risk, &c, 0.24),
            Err(LegacyV1Error::CascadeMismatch(1, _))
        ));
        c[1].remaining_institutional_btc = 6.0;
        c[1].btc_sold_this_month = 0.125;
        assert!(reconcile(&risk, &c, 0.25).is_err());
        c[1].btc_sold_this_month = 0.0;
        for exits in [
            vec!["Z".into()],
            vec!["A".into()],
            vec!["B".into(), "B".into()],
        ] {
            c[2].exits_this_month = exits;
            let err = reconcile(&risk, &c, 0.0).unwrap_err();
            assert!(err.to_string().contains("unknown or repeated"));
        }
        c[2].exits_this_month = vec!["B".into()];
        c[2].btc_sold_this_month = 5.75;
        c[2].remaining_institutional_btc = 0.25;
        reconcile(&risk, &c, 0.25).unwrap();
        assert!(matches!(
            reconcile(&risk, &c, 0.24),
            Err(LegacyV1Error::CascadeMismatch(2, _))
        ));
        let both = parse_cascade(&format!("{CASCADE_HEADER}\n0,1,1,\" A , B \",10,0,0")).unwrap();
        reconcile(&risk, &both, 0.0).unwrap();
    }

    #[test]
    fn opening_inventory_rejects_overflow_even_when_both_totals_are_infinite() {
        let risk = parse_risk(&format!(
            "{RISK_HEADER}\nFund,A,1e308,40,0,1,0,1,0,US\nOther,B,1e308,60,1,1,0,0,0,CA"
        ))
        .unwrap();
        let cascade = parse_cascade(&format!("{CASCADE_HEADER}\n0,0,1,A,1e308,1e308,60")).unwrap();
        // The difference is NaN, so the tolerance comparison alone cannot reject it.
        assert!(matches!(
            reconcile(&risk, &cascade, 0.0),
            Err(LegacyV1Error::CascadeMismatch(0, detail)) if detail.starts_with("opening inventory")
        ));
    }

    #[test]
    fn diagnostics_name_the_failing_artifact_or_rule() {
        use LegacyV1Error::*;
        let err = read_archive(&root(), "legacy/nonexistent-test-file.md").unwrap_err();
        assert!(err.source().is_some());
        assert!(
            err.to_string()
                .starts_with("cannot read legacy/nonexistent-test-file.md:")
        );
        for (error, message) in [
            (
                InvalidTolerance,
                "cascade BTC tolerance must be finite and in [0, 1)",
            ),
            (UnsafePath("..".into()), "unsafe legacy path: \"..\""),
            (InvalidUtf8("x".into()), "invalid UTF-8 in x"),
            (
                InvalidTable1("bad".into()),
                "invalid provenance Table 1: bad",
            ),
            (
                ProvenancePinMismatch {
                    path: "x".into(),
                    expected: "a".into(),
                    actual: None,
                },
                "Table 1 pin for x: expected a, found no entry",
            ),
            (
                ProvenancePinMismatch {
                    path: "x".into(),
                    expected: "a".into(),
                    actual: Some("b".into()),
                },
                "Table 1 pin for x: expected a, found b",
            ),
            (
                CsvSha256Mismatch {
                    path: "x".into(),
                    expected: "a".into(),
                    actual: "b".into(),
                },
                "CSV SHA-256 for x: expected a, found b",
            ),
            (
                ArtifactSha256Mismatch {
                    path: "x".into(),
                    expected: "a".into(),
                    actual: "b".into(),
                },
                "artifact SHA-256 for x: expected a, found b",
            ),
            (csv_error("x", 3, "bad"), "x record 3: bad"),
            (
                CascadeMismatch(5, "bad".into()),
                "exit cascade month 5: bad",
            ),
        ] {
            assert_eq!(error.to_string(), message);
            assert!(error.source().is_none());
        }
    }
}
