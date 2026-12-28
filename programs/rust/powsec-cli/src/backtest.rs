//! End-to-end Gate `M3.4` backtest orchestration, deterministic JSON/RFC-4180 CSV serialization,
//! SHA-256 artifact sealing, atomic bundle staging, and vector SVG figure emission for
//! `powsec-cli backtest` (`PSM-REQ-001`, `PSM-REQ-002`, `PSM-REQ-008`).

use core::sync::atomic::{AtomicU64, Ordering};
use std::collections::BTreeMap;
use std::fs;
use std::io::{ErrorKind, Write};
use std::path::{Component, Path, PathBuf};

use powsec_core::ablation::{
    AblationDesignMode, AblationEngineId, AblationEstimand, MatchedStreamAblationReport,
    PairwiseLeaveTwoOutEffect, ShapleyPairwiseInteraction, execute_regime2_conditioned_ablation,
};
use powsec_core::cadence::CadenceKind;
use powsec_core::dataset::{load_verified_treasury_sale_windows, verify_dataset_manifest_file};
use powsec_core::dataset_series::{
    load_verified_btc_spot_and_ai_index_daily, load_verified_daily_chain_stats,
};
use powsec_core::early_warning::{
    BinaryClassificationSummary, ContinuousSeriesComparison, EarlyWarningReport,
    EpisodeOnsetLeadSummary, UncensoredForwardHorizonSummary, evaluate_early_warning_indicators,
};
use powsec_core::hindcast::{
    HindcastSaleWindowSpec, Regime2HindcastReport, execute_regime2_hindcast,
    load_verified_regime2_conditioning_schedule,
};
use powsec_core::legacy_matching::{
    BinnedConditionalCurve, LegacyNamedMiner, MatchedBinnedCurveComparison,
    MatchedConcentrationScenarios, MatchedInstitutionalExitCascade, MatchedMinerFilingContrast,
};
use powsec_core::scenario::load_verified_scenario_file;
use powsec_core::scorecard::{
    BootstrapConfidenceInterval, CadenceInferenceReport, CalendarSeriesEvaluation,
    ConcentrationBootstrapConfidenceIntervals, ConcentrationPerturbationEvaluation,
    ConcentrationWindowScores, DailyDisclosureEvaluation, DisclosureScoringStatus,
    ForecastBootstrapConfidenceIntervals, LegacyCalendarStatus, PriceBinAtMarkStatus,
    QuarterlyCohortUnmappedDisclosureStatus, Row10PeriodFilingEvaluation, Table3ScorecardReport,
    canonical_report_digest, evaluate_table3_scorecard,
};
use powsec_core::scoring::ForecastScores;
use powsec_core::sha256::sha256_hex;
use powsec_core::wire_json::{WireJsonNumber, WireJsonValue, parse_wire_json_bytes};

use crate::backtest_policy::BacktestPolicy;
use crate::backtest_svg::{
    DailyTrajectoryPoint, render_fig1_hindcast_trajectories,
    render_fig2_table3_scorecard_comparison, render_fig3_engine_shapley_attribution,
    render_fig4_early_warning_timeline_for_entity,
};
use crate::{CliError, CliRuntimePolicy};

/// Artifacts sealed by `backtest-manifest.json` (11 files).
pub const BACKTEST_ARTIFACT_FILES: &[&str] = &[
    "table3-scorecard.json",
    "table3-scorecard.csv",
    "engine-ablation-shapley.json",
    "engine-ablation-shapley.csv",
    "early-warning-indicators.json",
    "early-warning-indicators.csv",
    "hindcast-daily-summary.csv",
    "fig1-hindcast-trajectories.svg",
    "fig2-table3-scorecard-comparison.svg",
    "fig3-engine-shapley-attribution.svg",
    "fig4-early-warning-timeline.svg",
];

const COALITIONS_CSV: &str = "engine-ablation-coalitions.csv";

/// All reserved output filenames: sealed artifacts, derived coalition table and manifest.
pub const BACKTEST_ALL_ARTIFACT_FILES: &[&str] = &[
    "table3-scorecard.json",
    "table3-scorecard.csv",
    "engine-ablation-shapley.json",
    "engine-ablation-shapley.csv",
    "early-warning-indicators.json",
    "early-warning-indicators.csv",
    "hindcast-daily-summary.csv",
    "fig1-hindcast-trajectories.svg",
    "fig2-table3-scorecard-comparison.svg",
    "fig3-engine-shapley-attribution.svg",
    "fig4-early-warning-timeline.svg",
    COALITIONS_CSV,
    "backtest-manifest.json",
];

/// Commit-marker manifest filename published strictly last in an atomic bundle write.
pub const BACKTEST_MANIFEST_FILE: &str = "backtest-manifest.json";

static STAGING_DIR_SEQ: AtomicU64 = AtomicU64::new(0);

/// Inputs controlling one `powsec-cli backtest` execution.
#[derive(Debug, Clone)]
pub struct BacktestRequest<'a> {
    /// Repository root containing policies, schemas, scenarios, and pinned empirical datasets.
    pub repo_root: &'a Path,
    /// Repository-relative path to `cli-runtime-policy.json`.
    pub policy_rel_path: &'a str,
    /// Repository-relative path to `backtest-policy.json`.
    pub backtest_policy_rel_path: &'a str,
    /// Optional override for `ex_ante_scenario_rel_path`.
    pub scenario_override_rel_path: Option<&'a str>,
    /// Optional override for `CliRuntimePolicy.rayon_threads`.
    pub threads_override: Option<usize>,
    /// Optional override for `default_hindcast_paths`.
    pub paths_override: Option<u32>,
    /// Optional override for `default_ablation_paths`.
    pub ablation_paths_override: Option<u32>,
    /// Destination directory where all deterministic JSON, CSV, and SVG artifacts are written.
    pub output_dir: &'a Path,
}

/// Emitted artifact record included in `backtest-manifest.json`.
#[derive(Debug, Clone, PartialEq, Eq)]
struct EmittedArtifact {
    file: String,
    bytes: u64,
    sha256: String,
}

struct StagingGuard {
    dir: PathBuf,
    active: bool,
}

impl StagingGuard {
    fn create_exclusive(output_dir: &Path) -> Result<Self, CliError> {
        let pid = std::process::id();
        for _ in 0..1024 {
            let seq = STAGING_DIR_SEQ.fetch_add(1, Ordering::Relaxed);
            let candidate = output_dir.join(format!(".powsec-staging-{pid}-{seq}"));
            match fs::create_dir(&candidate) {
                Ok(()) => {
                    return Ok(Self {
                        dir: candidate,
                        active: true,
                    });
                }
                Err(err) if err.kind() == std::io::ErrorKind::AlreadyExists => continue,
                Err(err) => {
                    return Err(CliError::OutputIo {
                        destination: candidate.display().to_string(),
                        detail: format!("failed to create exclusive staging directory: {err}"),
                    });
                }
            }
        }
        Err(CliError::OutputIo {
            destination: output_dir.display().to_string(),
            detail: String::from("exhausted attempts creating unique staging directory"),
        })
    }

    fn path(&self) -> &Path {
        &self.dir
    }

    fn disarm(mut self) {
        self.active = false;
    }
}

impl Drop for StagingGuard {
    fn drop(&mut self) {
        if self.active {
            let _ = fs::remove_dir_all(&self.dir);
        }
    }
}

fn bt_err(detail: impl Into<String>) -> CliError {
    CliError::Backtest {
        detail: detail.into(),
    }
}

fn json_num_f64(val: f64) -> Result<WireJsonValue, CliError> {
    if !val.is_finite() {
        return Err(bt_err(format!(
            "non-finite float `{val}` cannot be serialized to JSON"
        )));
    }
    let clean = if val == 0.0 { 0.0 } else { val };
    Ok(WireJsonValue::Number(WireJsonNumber::Float {
        value: clean,
        has_fraction_or_exponent: true,
    }))
}

fn json_opt_f64(val: Option<f64>) -> Result<WireJsonValue, CliError> {
    match val {
        Some(v) => json_num_f64(v),
        None => Ok(WireJsonValue::Null),
    }
}

fn json_u64(val: u64) -> WireJsonValue {
    WireJsonValue::Number(WireJsonNumber::UnsignedInt(val))
}

fn json_i64(val: i64) -> WireJsonValue {
    if val >= 0 {
        WireJsonValue::Number(WireJsonNumber::UnsignedInt(val as u64))
    } else {
        WireJsonValue::Number(WireJsonNumber::SignedInt(val))
    }
}

fn json_opt_i64(val: Option<i64>) -> WireJsonValue {
    val.map(json_i64).unwrap_or(WireJsonValue::Null)
}

fn json_opt_u64(val: Option<u64>) -> WireJsonValue {
    val.map(json_u64).unwrap_or(WireJsonValue::Null)
}

fn json_bool(val: bool) -> WireJsonValue {
    WireJsonValue::Bool(val)
}

fn json_str(val: impl Into<String>) -> WireJsonValue {
    WireJsonValue::String(val.into())
}

fn json_opt_str(val: Option<&str>) -> WireJsonValue {
    match val {
        Some(s) => json_str(s),
        None => WireJsonValue::Null,
    }
}

fn csv_escape(raw: &str) -> String {
    if raw.contains(',') || raw.contains('"') || raw.contains('\n') || raw.contains('\r') {
        let mut out = String::with_capacity(raw.len() + 2);
        out.push('"');
        for ch in raw.chars() {
            if ch == '"' {
                out.push('"');
            }
            out.push(ch);
        }
        out.push('"');
        out
    } else {
        String::from(raw)
    }
}

/// Lossless IEEE-754 binary64 decimal formatting for CSV; refuses non-finite values and
/// canonicalizes `-0.0` to `"0"`.
fn fmt_csv_f64(val: f64) -> Result<String, CliError> {
    if !val.is_finite() {
        return Err(bt_err(format!(
            "non-finite float `{val}` cannot be serialized to CSV"
        )));
    }
    let clean = if val == 0.0 { 0.0 } else { val };
    Ok(format!("{clean}"))
}

fn fmt_csv_opt_f64(val: Option<f64>) -> Result<String, CliError> {
    match val {
        Some(v) => fmt_csv_f64(v),
        None => Ok(String::new()),
    }
}

fn fmt_csv_opt_usize(val: Option<usize>) -> String {
    val.map(|v| v.to_string()).unwrap_or_default()
}

const MAX_PATH_SYMLINK_HOPS: u8 = 32;

fn is_sep(byte: u8) -> bool {
    std::path::is_separator(char::from(byte))
}

fn ends_with_dot_segment(bytes: &[u8]) -> bool {
    matches!(bytes, b"." | b"..")
        || matches!(bytes, [.., sep, b'.'] | [.., sep, b'.', b'.'] if is_sep(*sep))
}

/// Canonical filesystem-order resolution of a path into `(resolved_existing_base, absent_tail,
/// final_is_symlink)`.
///
/// Walks every component in OS filesystem order relative to `current_dir()`:
/// Rejects invalid terminal path syntax before `Path::components()` normalizes away trailing
/// separators or dot segments.
///
/// - Rejects empty paths, `.`, `..`, and paths ending with `/.` or `/..` for both directory and
///   file targets.
/// - For file targets (`is_file_target == true`), also rejects any raw path ending with `/` (or
///   the platform main separator).
pub(crate) fn validate_raw_path_syntax(path: &Path, is_file_target: bool) -> Result<(), CliError> {
    let raw = path.as_os_str().as_encoded_bytes();
    if raw.is_empty() {
        return Err(CliError::Usage {
            detail: String::from("path must not be empty"),
        });
    }
    if is_file_target && raw.last().copied().is_some_and(is_sep) {
        return Err(CliError::Usage {
            detail: format!(
                "file output path `{}` must not end with a directory separator",
                path.display()
            ),
        });
    }

    let check = if is_file_target {
        raw
    } else {
        let end = raw.iter().rposition(|&b| !is_sep(b)).map_or(0, |i| i + 1);
        &raw[..end]
    };

    if check.is_empty() {
        return Err(CliError::Usage {
            detail: format!("path `{}` must name a valid terminal entry", path.display()),
        });
    }

    if ends_with_dot_segment(check) {
        return Err(CliError::Usage {
            detail: format!(
                "path `{}` must not be `.` or `..` or end with `/.` or `/..`",
                path.display()
            ),
        });
    }
    Ok(())
}

/// Returns `true` when raw path bytes carry directory-only terminal syntax (`.` or `..`, or a
/// trailing `/`, `/.`, or `/..`) that POSIX path resolution requires to name an existing directory.
fn raw_path_implies_directory(path: &Path) -> bool {
    let raw = path.as_os_str().as_encoded_bytes();
    if raw.is_empty() {
        return false;
    }
    if raw.last().copied().is_some_and(is_sep) {
        return true;
    }
    ends_with_dot_segment(raw)
}

/// Verifies that `cur` exists and is a directory (following symlinks at intermediate traversal
/// steps) before applying a subsequent `.`, `..`, or child path segment.
fn ensure_traversable_dir(cur: &Path, full_path: &Path) -> Result<(), CliError> {
    match fs::metadata(cur) {
        Ok(meta) if meta.is_dir() => Ok(()),
        Ok(_) => Err(CliError::Usage {
            detail: format!(
                "path `{}` traverses non-directory component `{}`",
                full_path.display(),
                cur.display()
            ),
        }),
        Err(err) if err.kind() == ErrorKind::NotFound => Err(CliError::Usage {
            detail: format!(
                "path `{}` traverses non-existent component `{}`",
                full_path.display(),
                cur.display()
            ),
        }),
        Err(err) if err.kind() == ErrorKind::NotADirectory => Err(CliError::Usage {
            detail: format!(
                "path `{}` traverses non-directory component `{}`",
                full_path.display(),
                cur.display()
            ),
        }),
        Err(err) => Err(CliError::OutputIo {
            destination: cur.display().to_string(),
            detail: format!(
                "failed inspecting traversed path component in `{}`: {err}",
                full_path.display()
            ),
        }),
    }
}

/// - While the accumulated prefix exists on disk, symlinks are resolved via `read_link` before
///   applying subsequent components (especially `..`), so `A/link/../out` with `link -> B/child`
///   resolves to `<canon B>/out` rather than `<canon A>/out`.
/// - Before applying any subsequent `.`, `..`, or child segment to an existing prefix, verifies
///   via `fs::metadata` that the prefix is an actual directory (rejecting `ENOTDIR` such as
///   `regular/../copy.json` or `link_to_regular/../out` with [`CliError::Usage`]).
/// - Once any component does not exist on disk (`NotFound`), a subsequent `..`
///   (`Component::ParentDir`) is rejected with [`CliError::Usage`] because `nonexistent/../x` is
///   invalid to the OS kernel and lexically ambiguous.
/// - When `follow_final_symlink` is `false`, a symlink in the terminal position is preserved and
///   reported via `final_is_symlink = true` so callers can refuse symlink destinations directly.
fn resolve_path_fs_order_core(
    path: &Path,
    follow_final_symlink: bool,
    hops_left: u8,
) -> Result<(PathBuf, Vec<String>, bool), CliError> {
    if path.as_os_str().is_empty() {
        return Err(CliError::Usage {
            detail: String::from("path must not be empty"),
        });
    }
    let abs = if path.is_absolute() {
        path.to_path_buf()
    } else {
        std::env::current_dir()
            .map(|cwd| cwd.join(path))
            .map_err(|err| CliError::OutputIo {
                destination: path.display().to_string(),
                detail: format!("failed to resolve current directory: {err}"),
            })?
    };

    let comps: Vec<Component<'_>> = abs.components().collect();
    let last_significant_idx = comps
        .iter()
        .rposition(|c| matches!(c, Component::Normal(_) | Component::ParentDir));

    let mut existing = PathBuf::new();
    let mut trailing: Vec<String> = Vec::new();
    let mut final_is_symlink = false;

    for (idx, comp) in comps.iter().enumerate() {
        let has_more_significant = last_significant_idx.is_some_and(|last| idx < last);
        match comp {
            Component::Prefix(p) => {
                if trailing.is_empty() {
                    existing.push(p.as_os_str());
                }
            }
            Component::RootDir => {
                if trailing.is_empty() {
                    existing.push(Component::RootDir.as_os_str());
                }
            }
            Component::CurDir => {}
            Component::ParentDir => {
                if !trailing.is_empty() {
                    return Err(CliError::Usage {
                        detail: format!(
                            "path `{}` contains `..` after a non-existent path component",
                            path.display()
                        ),
                    });
                }
                if existing.as_os_str().is_empty() {
                    return Err(CliError::Usage {
                        detail: format!("path `{}` has no valid parent component", path.display()),
                    });
                }
                ensure_traversable_dir(&existing, path)?;
                existing.pop();
                if existing.as_os_str().is_empty() {
                    existing.push(Component::RootDir.as_os_str());
                }
            }
            Component::Normal(seg) => {
                if trailing.is_empty() {
                    ensure_traversable_dir(&existing, path)?;
                    let next = existing.join(seg);
                    match fs::symlink_metadata(&next) {
                        Ok(meta) if meta.file_type().is_symlink() => {
                            let must_follow = follow_final_symlink || has_more_significant;
                            if !must_follow {
                                existing = next;
                                final_is_symlink = true;
                            } else {
                                if hops_left == 0 {
                                    return Err(CliError::Usage {
                                        detail: format!(
                                            "path `{}` exceeded symlink resolution limit ({MAX_PATH_SYMLINK_HOPS})",
                                            path.display()
                                        ),
                                    });
                                }
                                let target =
                                    fs::read_link(&next).map_err(|err| CliError::OutputIo {
                                        destination: next.display().to_string(),
                                        detail: format!("failed reading symlink target: {err}"),
                                    })?;
                                let target_implies_dir = raw_path_implies_directory(&target);
                                let joined = if target.is_absolute() {
                                    target.clone()
                                } else {
                                    existing.join(&target)
                                };
                                let (res_base, res_tail, res_sym) = resolve_path_fs_order_core(
                                    &joined,
                                    must_follow,
                                    hops_left - 1,
                                )?;
                                if target_implies_dir {
                                    if !res_tail.is_empty() || res_sym {
                                        return Err(CliError::Usage {
                                            detail: format!(
                                                "symlink `{}` target `{}` requires an existing directory",
                                                next.display(),
                                                target.display()
                                            ),
                                        });
                                    }
                                    ensure_traversable_dir(&res_base, path)?;
                                }
                                existing = res_base;
                                trailing = res_tail;
                                final_is_symlink = res_sym;
                            }
                        }
                        Ok(_) => {
                            existing = fs::canonicalize(&next).unwrap_or(next);
                        }
                        Err(err) if err.kind() == ErrorKind::NotFound => {
                            trailing.push(seg.to_string_lossy().into_owned());
                        }
                        Err(err) => {
                            return Err(CliError::OutputIo {
                                destination: next.display().to_string(),
                                detail: format!("failed inspecting path component: {err}"),
                            });
                        }
                    }
                } else {
                    trailing.push(seg.to_string_lossy().into_owned());
                }
            }
        }
    }

    if trailing.is_empty()
        && !final_is_symlink
        && let Ok(canon) = fs::canonicalize(&existing)
    {
        existing = canon;
    }
    Ok((existing, trailing, final_is_symlink))
}

/// Validates raw path syntax and resolves any filesystem path strictly in OS component order
/// into `(existing_canonical_base, absent_trailing_segments, final_is_symlink)`.
pub(crate) fn resolve_path_fs_order_split(
    path: &Path,
    follow_final_symlink: bool,
    is_file_target: bool,
) -> Result<(PathBuf, Vec<String>, bool), CliError> {
    validate_raw_path_syntax(path, is_file_target)?;
    resolve_path_fs_order_core(path, follow_final_symlink, MAX_PATH_SYMLINK_HOPS)
}

/// Validates and resolves a file target path (such as `--output`) in OS component order,
/// refusing terminal symlinks and existing directory targets.
pub(crate) fn resolve_output_file_path(path: &Path) -> Result<PathBuf, CliError> {
    let (base, tail, final_is_symlink) = resolve_path_fs_order_split(path, false, true)?;
    if final_is_symlink {
        return Err(CliError::Usage {
            detail: format!(
                "file output path `{}` must not be a symlink",
                path.display()
            ),
        });
    }
    if tail.is_empty() && fs::metadata(&base).is_ok_and(|m| m.is_dir()) {
        return Err(CliError::Usage {
            detail: format!(
                "file output path `{}` resolves to an existing directory",
                path.display()
            ),
        });
    }
    let mut out = base;
    for seg in tail {
        out.push(seg);
    }
    Ok(out)
}

/// Resolves any filesystem path strictly in OS component order (following symlinks before `..`
/// and rejecting `..` after any absent component or non-directory traversal). Used identically
/// by collision checks and destination resolution.
#[cfg(test)]
pub(crate) fn resolve_path_fs_order(path: &Path) -> Result<PathBuf, CliError> {
    let (base, tail, _) = resolve_path_fs_order_split(path, true, false)?;
    let mut out = base;
    for seg in tail {
        out.push(seg);
    }
    Ok(out)
}

/// Resolved, validated destination directory metadata for atomic single-install publication.
#[derive(Debug, Clone, PartialEq, Eq)]
pub(crate) struct ResolvedOutputDir {
    pub parent: PathBuf,
    pub target: PathBuf,
    pub dir_name: String,
}

fn validate_resolved_target_installable(target: &Path) -> Result<(), CliError> {
    let canon_cwd = std::env::current_dir()
        .ok()
        .and_then(|c| fs::canonicalize(c).ok());
    if let Some(cwd) = canon_cwd
        && target == cwd
    {
        return Err(CliError::OutputIo {
            destination: target.display().to_string(),
            detail: String::from("refusing to publish into the current working directory (`.`)"),
        });
    }
    match fs::symlink_metadata(target) {
        Err(err) if err.kind() == ErrorKind::NotFound => Ok(()),
        Err(err) => Err(CliError::OutputIo {
            destination: target.display().to_string(),
            detail: format!("failed inspecting output directory: {err}"),
        }),
        Ok(meta) => {
            if meta.file_type().is_symlink() {
                return Err(CliError::OutputIo {
                    destination: target.display().to_string(),
                    detail: String::from("output directory path must not be a symlink"),
                });
            }
            if !meta.file_type().is_dir() {
                return Err(CliError::OutputIo {
                    destination: target.display().to_string(),
                    detail: String::from("output directory path exists and is not a directory"),
                });
            }
            let mut entries = fs::read_dir(target).map_err(|err| CliError::OutputIo {
                destination: target.display().to_string(),
                detail: format!("failed reading output directory: {err}"),
            })?;
            if let Some(first) = entries.next() {
                let detail = match first {
                    Ok(ent) => format!(
                        "refusing to publish into non-empty directory (found `{}`)",
                        ent.file_name().to_string_lossy()
                    ),
                    Err(err) => format!("failed reading output directory entry: {err}"),
                };
                return Err(CliError::OutputIo {
                    destination: target.display().to_string(),
                    detail,
                });
            }
            Ok(())
        }
    }
}

/// Validates and resolves `--output-dir` in filesystem component order without following a
/// terminal symlink. Allows publishing ONLY when:
/// - the parent is an existing real directory (not a symlink or missing directory), and
/// - the target either does not exist yet OR is an existing empty real directory (not `.`,
///   not a symlink, not a regular file, and containing zero entries).
pub(crate) fn validate_and_resolve_output_dir(
    output_dir: &Path,
) -> Result<ResolvedOutputDir, CliError> {
    validate_raw_path_syntax(output_dir, false)?;
    let (base, tail, final_is_symlink) =
        resolve_path_fs_order_core(output_dir, false, MAX_PATH_SYMLINK_HOPS)?;
    if final_is_symlink {
        return Err(CliError::OutputIo {
            destination: output_dir.display().to_string(),
            detail: String::from("output directory path must not be a symlink"),
        });
    }
    if tail.len() > 1 {
        return Err(CliError::OutputIo {
            destination: output_dir.display().to_string(),
            detail: format!(
                "output directory parent `{}` does not exist",
                base.join(&tail[0]).display()
            ),
        });
    }
    let target = if let Some(seg) = tail.first() {
        base.join(seg)
    } else {
        base
    };
    let Some(name_os) = target.file_name() else {
        return Err(CliError::Usage {
            detail: format!(
                "output directory path `{}` must have a terminal directory name",
                output_dir.display()
            ),
        });
    };
    let dir_name = name_os.to_string_lossy().into_owned();
    let Some(parent_raw) = target.parent() else {
        return Err(CliError::Usage {
            detail: format!(
                "output directory path `{}` must have a parent directory",
                output_dir.display()
            ),
        });
    };
    if parent_raw.as_os_str().is_empty() {
        return Err(CliError::Usage {
            detail: format!(
                "output directory path `{}` must have a parent directory",
                output_dir.display()
            ),
        });
    }
    let parent_meta = fs::symlink_metadata(parent_raw).map_err(|err| CliError::OutputIo {
        destination: parent_raw.display().to_string(),
        detail: format!("output directory parent is not accessible: {err}"),
    })?;
    if !parent_meta.file_type().is_dir() {
        return Err(CliError::OutputIo {
            destination: parent_raw.display().to_string(),
            detail: String::from("output directory parent must be an existing real directory"),
        });
    }
    let parent = fs::canonicalize(parent_raw).map_err(|err| CliError::OutputIo {
        destination: parent_raw.display().to_string(),
        detail: err.to_string(),
    })?;
    let resolved_target = parent.join(name_os);
    validate_resolved_target_installable(&resolved_target)?;
    Ok(ResolvedOutputDir {
        parent,
        target: resolved_target,
        dir_name,
    })
}

fn write_and_sync_file(path: &Path, bytes: &[u8]) -> Result<(), CliError> {
    let mut file = fs::OpenOptions::new()
        .write(true)
        .create_new(true)
        .open(path)
        .map_err(|err| CliError::OutputIo {
            destination: path.display().to_string(),
            detail: err.to_string(),
        })?;
    file.write_all(bytes)
        .and_then(|()| file.sync_all())
        .map_err(|err| CliError::OutputIo {
            destination: path.display().to_string(),
            detail: err.to_string(),
        })
}

fn sanitize_lock_label(name: &str) -> String {
    let mut out = String::with_capacity(name.len());
    for ch in name.chars() {
        if ch.is_ascii_alphanumeric() || ch == '-' || ch == '_' || ch == '.' {
            out.push(ch);
        } else {
            out.push('_');
        }
    }
    if out.is_empty() {
        String::from("output")
    } else {
        out
    }
}

fn staged_bytes_match(actual: &[u8], expected: &[u8]) -> bool {
    actual.len() == expected.len() && sha256_hex(actual) == sha256_hex(expected)
}

/// Atomically stages all payloads and `backtest-manifest.json` in an exclusive sibling staging
/// directory, verifies every staged file's byte length and SHA-256 digest, serializes competing
/// publishers with an advisory exclusive lock inside the parent directory, and installs the
/// complete directory with a single atomic `rename`.
///
/// Refuses to publish if `output_dir` resolves to a symlink, `.`, a non-directory, or any
/// non-empty directory (both before staging and again under the publish lock right before
/// `rename`). Never moves an existing destination aside and never recursively deletes a
/// caller-owned directory.
pub fn publish_backtest_bundle_atomic(
    output_dir: &Path,
    payloads: &[(&str, &[u8])],
    manifest_text: &str,
) -> Result<(), CliError> {
    let resolved = validate_and_resolve_output_dir(output_dir)?;

    // Acquire exclusive OS advisory lock inside parent directory (kept on disk so all writers
    // contend on the same inode).
    let lock_name = format!(
        ".powsec-publish-{}.lock",
        sanitize_lock_label(&resolved.dir_name)
    );
    let lock_path = resolved.parent.join(lock_name);
    let lock_file = fs::OpenOptions::new()
        .create(true)
        .read(true)
        .write(true)
        .truncate(false)
        .open(&lock_path)
        .map_err(|err| CliError::OutputIo {
            destination: lock_path.display().to_string(),
            detail: format!("failed opening publish lock file: {err}"),
        })?;
    lock_file.lock().map_err(|err| CliError::OutputIo {
        destination: lock_path.display().to_string(),
        detail: format!("failed acquiring exclusive publish lock: {err}"),
    })?;

    let publish_res = (|| -> Result<(), CliError> {
        validate_resolved_target_installable(&resolved.target)?;

        let staging = StagingGuard::create_exclusive(&resolved.parent)?;
        for &(file_name, content) in payloads {
            let staged = staging.path().join(file_name);
            write_and_sync_file(&staged, content)?;
        }
        let staged_manifest = staging.path().join(BACKTEST_MANIFEST_FILE);
        write_and_sync_file(&staged_manifest, manifest_text.as_bytes())?;

        // Verify every staged file's size and SHA-256 prior to installing into target.
        for &(file_name, content) in payloads {
            let staged = staging.path().join(file_name);
            let disk_bytes = fs::read(&staged).map_err(|err| CliError::OutputIo {
                destination: staged.display().to_string(),
                detail: format!("failed verifying staged artifact: {err}"),
            })?;
            if !staged_bytes_match(&disk_bytes, content) {
                return Err(CliError::OutputIo {
                    destination: staged.display().to_string(),
                    detail: format!("staged artifact `{file_name}` failed integrity verification"),
                });
            }
        }
        let m_bytes = fs::read(&staged_manifest).map_err(|err| CliError::OutputIo {
            destination: staged_manifest.display().to_string(),
            detail: format!("failed verifying staged manifest: {err}"),
        })?;
        if !staged_bytes_match(&m_bytes, manifest_text.as_bytes()) {
            return Err(CliError::OutputIo {
                destination: staged_manifest.display().to_string(),
                detail: String::from("staged manifest failed integrity verification"),
            });
        }

        // Re-check destination state right before the single atomic install syscall.
        validate_resolved_target_installable(&resolved.target)?;

        // Single atomic directory install: succeeds only if target does not exist or is an empty
        // real directory; fails with ENOTEMPTY/EEXIST if populated concurrently.
        fs::rename(staging.path(), &resolved.target).map_err(|err| CliError::OutputIo {
            destination: resolved.target.display().to_string(),
            detail: format!("failed atomic directory install: {err}"),
        })?;
        staging.disarm();
        Ok(())
    })();

    let _ = lock_file.unlock();
    publish_res
}

/// Re-verifies every artifact listed in `output_dir/backtest-manifest.json` against its exact
/// on-disk byte length and SHA-256 digest (used after standalone `--output` writes to guarantee
/// zero clobbering of the published 12-file bundle).
pub fn verify_published_bundle(output_dir: &Path) -> Result<(), CliError> {
    let manifest_path = output_dir.join(BACKTEST_MANIFEST_FILE);
    let manifest_bytes = fs::read(&manifest_path).map_err(|err| CliError::OutputIo {
        destination: manifest_path.display().to_string(),
        detail: format!("failed reading manifest for post-write verification: {err}"),
    })?;
    let parsed = parse_wire_json_bytes(&manifest_bytes, 32).map_err(|err| {
        bt_err(format!(
            "failed parsing published `{BACKTEST_MANIFEST_FILE}`: {err}"
        ))
    })?;
    let root = parsed
        .as_object()
        .map_err(|_| bt_err("published manifest root must be a JSON object"))?;
    let artifacts = root
        .get("artifacts")
        .and_then(|v| v.as_array().ok())
        .ok_or_else(|| bt_err("published manifest missing `artifacts` array"))?;
    if artifacts.len() != BACKTEST_ARTIFACT_FILES.len() {
        return Err(bt_err(format!(
            "published manifest artifact count mismatch: expected {}, found {}",
            BACKTEST_ARTIFACT_FILES.len(),
            artifacts.len()
        )));
    }
    for entry in artifacts {
        let obj = entry
            .as_object()
            .map_err(|_| bt_err("manifest artifact entry must be an object"))?;
        let file = obj
            .get("file")
            .and_then(|v| v.as_str().ok())
            .ok_or_else(|| bt_err("manifest artifact entry missing `file`"))?;
        let expected_bytes = obj
            .get("bytes")
            .and_then(|v| match v {
                WireJsonValue::Number(WireJsonNumber::UnsignedInt(n)) => Some(*n),
                _ => None,
            })
            .ok_or_else(|| bt_err(format!("manifest artifact `{file}` missing `bytes`")))?;
        let expected_sha = obj
            .get("sha256")
            .and_then(|v| v.as_str().ok())
            .ok_or_else(|| bt_err(format!("manifest artifact `{file}` missing `sha256`")))?;
        let path = output_dir.join(file);
        let bytes = fs::read(&path).map_err(|err| CliError::OutputIo {
            destination: path.display().to_string(),
            detail: format!("failed reading published artifact `{file}`: {err}"),
        })?;
        if bytes.len() as u64 != expected_bytes {
            return Err(bt_err(format!(
                "published artifact `{file}` size mismatch: expected {expected_bytes} bytes, found {}",
                bytes.len()
            )));
        }
        let actual_sha = sha256_hex(&bytes);
        if actual_sha != expected_sha {
            return Err(bt_err(format!(
                "published artifact `{file}` SHA-256 mismatch: expected {expected_sha}, found {actual_sha}"
            )));
        }
    }
    Ok(())
}

fn serialize_pretty_json(val: &WireJsonValue) -> Result<String, CliError> {
    val.to_pretty_json()
        .map_err(|err| bt_err(format!("JSON serialization failed: {err}")))
}

fn design_mode_slug(mode: AblationDesignMode) -> &'static str {
    match mode {
        AblationDesignMode::FullFactorial32 => "full_factorial_32",
        AblationDesignMode::LeaveOneAndTwoOut17 => "leave_one_and_two_out_17",
    }
}

fn engine_slug(eng: AblationEngineId) -> &'static str {
    match eng {
        AblationEngineId::Engine1DiscreteDaa => "e1_discrete_daa",
        AblationEngineId::Engine2AiEquityAndCounterpartyBeta => "e2_ai_equity_beta",
        AblationEngineId::Engine3CohortPoolRoutingAndFiltering => "e3_cohort_pool_routing",
        AblationEngineId::Engine4ElasticFeeEviction => "e4_elastic_fee_eviction",
        AblationEngineId::Engine5DepthEvaporationAndCorporateGate => "e5_depth_and_corporate_gate",
    }
}

fn estimand_slug(est: AblationEstimand) -> &'static str {
    match est {
        AblationEstimand::HashrateSurvivalExceedance => "hashrate_survival_exceedance",
        AblationEstimand::MinActiveHashrateFraction => "min_active_hashrate_fraction",
        AblationEstimand::PeakEpochDurationSeconds => "peak_epoch_duration_seconds",
        AblationEstimand::MaxLogPriceDrawdown => "max_log_price_drawdown",
        AblationEstimand::TerminalLogBtcPrice => "terminal_log_btc_price",
        AblationEstimand::TotalFeeRevenueBtc => "total_fee_revenue_btc",
        AblationEstimand::PermanentlyInsolventCohortFraction => {
            "permanently_insolvent_cohort_fraction"
        }
        AblationEstimand::CorporateEquityWipeoutRate => "corporate_equity_wipeout_rate",
        AblationEstimand::PeakEntityHhiLb => "peak_entity_hhi_lb",
    }
}

fn legacy_miner_ticker(miner: LegacyNamedMiner) -> &'static str {
    match miner {
        LegacyNamedMiner::Wulf => "WULF",
        LegacyNamedMiner::Cifr => "CIFR",
        LegacyNamedMiner::Corz => "CORZ",
        LegacyNamedMiner::Mara => "MARA",
        LegacyNamedMiner::Riot => "RIOT",
        LegacyNamedMiner::Clsk => "CLSK",
    }
}

fn legacy_calendar_status_to_json(status: &LegacyCalendarStatus) -> WireJsonValue {
    let mut m = BTreeMap::new();
    match status {
        LegacyCalendarStatus::NotApplicable { reason } => {
            m.insert(String::from("status"), json_str("not_applicable"));
            m.insert(String::from("reason"), json_str(*reason));
        }
    }
    WireJsonValue::Object(m)
}

fn legacy_calendar_reason(status: &LegacyCalendarStatus) -> &'static str {
    match status {
        LegacyCalendarStatus::NotApplicable { reason } => reason,
    }
}

fn scores_to_json(scores: &ForecastScores) -> Result<WireJsonValue, CliError> {
    let mut m = BTreeMap::new();
    m.insert(String::from("count"), json_u64(scores.count as u64));
    m.insert(String::from("rmse"), json_num_f64(scores.rmse)?);
    m.insert(
        String::from("mean_pinball_q05"),
        json_num_f64(scores.mean_pinball[0])?,
    );
    m.insert(
        String::from("mean_pinball_q50"),
        json_num_f64(scores.mean_pinball[1])?,
    );
    m.insert(
        String::from("mean_pinball_q95"),
        json_num_f64(scores.mean_pinball[2])?,
    );
    m.insert(
        String::from("exceedance_q05"),
        json_num_f64(scores.exceedance[0])?,
    );
    m.insert(
        String::from("exceedance_q50"),
        json_num_f64(scores.exceedance[1])?,
    );
    m.insert(
        String::from("exceedance_q95"),
        json_num_f64(scores.exceedance[2])?,
    );
    Ok(WireJsonValue::Object(m))
}

fn ci_to_json(ci: BootstrapConfidenceInterval) -> Result<WireJsonValue, CliError> {
    let mut m = BTreeMap::new();
    m.insert(String::from("lower"), json_num_f64(ci.lower)?);
    m.insert(String::from("upper"), json_num_f64(ci.upper)?);
    Ok(WireJsonValue::Object(m))
}

fn forecast_bs_ci_to_json(
    ci: &ForecastBootstrapConfidenceIntervals,
    confidence_level: f64,
) -> Result<WireJsonValue, CliError> {
    let mut m = BTreeMap::new();
    m.insert(
        String::from("confidence_level"),
        json_num_f64(confidence_level)?,
    );
    m.insert(String::from("rmse"), ci_to_json(ci.rmse)?);
    m.insert(
        String::from("mean_pinball_q05"),
        ci_to_json(ci.mean_pinball[0])?,
    );
    m.insert(
        String::from("mean_pinball_q50"),
        ci_to_json(ci.mean_pinball[1])?,
    );
    m.insert(
        String::from("mean_pinball_q95"),
        ci_to_json(ci.mean_pinball[2])?,
    );
    m.insert(
        String::from("exceedance_q05"),
        ci_to_json(ci.exceedance[0])?,
    );
    m.insert(
        String::from("exceedance_q50"),
        ci_to_json(ci.exceedance[1])?,
    );
    m.insert(
        String::from("exceedance_q95"),
        ci_to_json(ci.exceedance[2])?,
    );
    Ok(WireJsonValue::Object(m))
}

fn concentration_bs_ci_to_json(
    ci: &ConcentrationBootstrapConfidenceIntervals,
    confidence_level: f64,
) -> Result<WireJsonValue, CliError> {
    let mut m = BTreeMap::new();
    m.insert(
        String::from("confidence_level"),
        json_num_f64(confidence_level)?,
    );
    m.insert(String::from("rmse"), ci_to_json(ci.rmse)?);
    m.insert(
        String::from("mean_pinball_q05"),
        ci_to_json(ci.mean_pinball[0])?,
    );
    m.insert(
        String::from("mean_pinball_q50"),
        ci_to_json(ci.mean_pinball[1])?,
    );
    m.insert(
        String::from("mean_pinball_q95"),
        ci_to_json(ci.mean_pinball[2])?,
    );
    Ok(WireJsonValue::Object(m))
}

struct InferenceFields {
    status: &'static str,
    cadence_kind: &'static str,
    gap_count: Option<usize>,
    detail: Option<String>,
    nw_mse: Option<f64>,
    nw_p05: Option<f64>,
    nw_p50: Option<f64>,
    nw_p95: Option<f64>,
    bs_mse: Option<f64>,
    bs_p05: Option<f64>,
    bs_p50: Option<f64>,
    bs_p95: Option<f64>,
}

fn cadence_kind_slug(kind: &CadenceKind) -> &'static str {
    match kind {
        CadenceKind::UtcCalendarDay { .. } => "utc_calendar_day",
        CadenceKind::ActiveMarketSession { .. } => "active_market_session",
        CadenceKind::OrdinalStep { .. } => "ordinal_step",
    }
}

fn cadence_kind_to_json(kind: &CadenceKind) -> WireJsonValue {
    let mut m = BTreeMap::new();
    m.insert(String::from("kind"), json_str(cadence_kind_slug(kind)));
    match kind {
        CadenceKind::UtcCalendarDay {
            start_date_utc,
            end_date_utc,
        } => {
            m.insert(
                String::from("start_date_utc"),
                json_str(start_date_utc.clone()),
            );
            m.insert(String::from("end_date_utc"), json_str(end_date_utc.clone()));
        }
        CadenceKind::ActiveMarketSession {
            start_date_utc,
            end_date_utc,
            calendar_days,
            inactive_days,
        } => {
            m.insert(
                String::from("start_date_utc"),
                json_str(start_date_utc.clone()),
            );
            m.insert(String::from("end_date_utc"), json_str(end_date_utc.clone()));
            m.insert(
                String::from("calendar_days"),
                json_u64(*calendar_days as u64),
            );
            m.insert(
                String::from("inactive_days"),
                json_u64(*inactive_days as u64),
            );
        }
        CadenceKind::OrdinalStep {
            start_step,
            end_step,
        } => {
            m.insert(String::from("start_step"), json_u64(*start_step));
            m.insert(String::from("end_step"), json_u64(*end_step));
        }
    }
    WireJsonValue::Object(m)
}

fn extract_inference_fields(inf: &CadenceInferenceReport) -> InferenceFields {
    match inf {
        CadenceInferenceReport::Verified {
            cadence,
            step_count: _,
            newey_west_se,
            stationary_bootstrap_se,
        } => InferenceFields {
            status: "verified",
            cadence_kind: cadence_kind_slug(cadence),
            gap_count: Some(0),
            detail: None,
            nw_mse: Some(newey_west_se.squared_error),
            nw_p05: Some(newey_west_se.pinball_05),
            nw_p50: Some(newey_west_se.pinball_50),
            nw_p95: Some(newey_west_se.pinball_95),
            bs_mse: Some(stationary_bootstrap_se.squared_error),
            bs_p05: Some(stationary_bootstrap_se.pinball_05),
            bs_p50: Some(stationary_bootstrap_se.pinball_50),
            bs_p95: Some(stationary_bootstrap_se.pinball_95),
        },
        CadenceInferenceReport::BrokenCadence {
            error,
            missing_active_slots,
            detail,
        } => InferenceFields {
            status: "broken_cadence",
            cadence_kind: "broken",
            gap_count: Some(*missing_active_slots),
            detail: Some(format!("{error:?}: {detail}")),
            nw_mse: None,
            nw_p05: None,
            nw_p50: None,
            nw_p95: None,
            bs_mse: None,
            bs_p05: None,
            bs_p50: None,
            bs_p95: None,
        },
        CadenceInferenceReport::IrregularDisclosureIntervals {
            interval_count: _,
            detail,
        } => InferenceFields {
            status: "irregular_intervals",
            cadence_kind: "irregular_disclosure",
            gap_count: None,
            detail: Some(detail.clone()),
            nw_mse: None,
            nw_p05: None,
            nw_p50: None,
            nw_p95: None,
            bs_mse: None,
            bs_p05: None,
            bs_p50: None,
            bs_p95: None,
        },
    }
}

fn series_eval_to_json(eval: &CalendarSeriesEvaluation) -> Result<WireJsonValue, CliError> {
    let mut m = BTreeMap::new();
    m.insert(
        String::from("evaluated_pairs"),
        json_u64(eval.evaluated_pairs as u64),
    );
    m.insert(String::from("scores"), scores_to_json(&eval.scores)?);
    let mut inf = BTreeMap::new();
    match &eval.inference {
        CadenceInferenceReport::Verified {
            cadence,
            step_count,
            newey_west_se,
            stationary_bootstrap_se,
        } => {
            inf.insert(String::from("status"), json_str("verified"));
            inf.insert(String::from("cadence"), cadence_kind_to_json(cadence));
            inf.insert(String::from("step_count"), json_u64(*step_count as u64));
            inf.insert(String::from("missing_active_slots"), json_u64(0));
            let mut nw = BTreeMap::new();
            nw.insert(
                String::from("squared_error"),
                json_num_f64(newey_west_se.squared_error)?,
            );
            nw.insert(
                String::from("pinball_q05"),
                json_num_f64(newey_west_se.pinball_05)?,
            );
            nw.insert(
                String::from("pinball_q50"),
                json_num_f64(newey_west_se.pinball_50)?,
            );
            nw.insert(
                String::from("pinball_q95"),
                json_num_f64(newey_west_se.pinball_95)?,
            );
            inf.insert(String::from("newey_west_se"), WireJsonValue::Object(nw));
            let mut bs = BTreeMap::new();
            bs.insert(
                String::from("squared_error"),
                json_num_f64(stationary_bootstrap_se.squared_error)?,
            );
            bs.insert(
                String::from("pinball_q05"),
                json_num_f64(stationary_bootstrap_se.pinball_05)?,
            );
            bs.insert(
                String::from("pinball_q50"),
                json_num_f64(stationary_bootstrap_se.pinball_50)?,
            );
            bs.insert(
                String::from("pinball_q95"),
                json_num_f64(stationary_bootstrap_se.pinball_95)?,
            );
            inf.insert(
                String::from("stationary_bootstrap_se"),
                WireJsonValue::Object(bs),
            );
        }
        CadenceInferenceReport::BrokenCadence {
            error,
            missing_active_slots,
            detail,
        } => {
            inf.insert(String::from("status"), json_str("broken_cadence"));
            inf.insert(String::from("error"), json_str(format!("{error:?}")));
            inf.insert(
                String::from("missing_active_slots"),
                json_u64(*missing_active_slots as u64),
            );
            inf.insert(String::from("detail"), json_str(detail.clone()));
            inf.insert(String::from("newey_west_se"), WireJsonValue::Null);
            inf.insert(String::from("stationary_bootstrap_se"), WireJsonValue::Null);
        }
        CadenceInferenceReport::IrregularDisclosureIntervals {
            interval_count,
            detail,
        } => {
            inf.insert(String::from("status"), json_str("irregular_intervals"));
            inf.insert(
                String::from("interval_count"),
                json_u64(*interval_count as u64),
            );
            inf.insert(String::from("detail"), json_str(detail.clone()));
            inf.insert(String::from("newey_west_se"), WireJsonValue::Null);
            inf.insert(String::from("stationary_bootstrap_se"), WireJsonValue::Null);
        }
    }
    m.insert(String::from("inference"), WireJsonValue::Object(inf));
    Ok(WireJsonValue::Object(m))
}

fn format_unix_ms_rfc3339_utc(ms: i64) -> String {
    let secs = ms.div_euclid(1_000);
    let millis = ms.rem_euclid(1_000);
    let days = secs.div_euclid(86_400);
    let sod = secs.rem_euclid(86_400);
    let hour = sod.div_euclid(3_600);
    let minute = sod.rem_euclid(3_600).div_euclid(60);
    let second = sod.rem_euclid(60);

    // Howard Hinnant's civil_from_days algorithm (exact Gregorian calendar conversion).
    let z = days + 719_468;
    let era = z.div_euclid(146_097);
    let doe = (z - era * 146_097) as u64;
    let yoe = (doe - doe / 1_460 + doe / 36_524 - doe / 146_096) / 365;
    let y = (yoe as i64) + era * 400;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let d = doy - (153 * mp + 2) / 5 + 1;
    let m = if mp < 10 { mp + 3 } else { mp - 9 };
    let year = y + i64::from(m <= 2);

    if millis == 0 {
        format!("{year:04}-{m:02}-{d:02}T{hour:02}:{minute:02}:{second:02}Z")
    } else {
        format!("{year:04}-{m:02}-{d:02}T{hour:02}:{minute:02}:{second:02}.{millis:03}Z")
    }
}

fn binned_curve_to_json(curve: &BinnedConditionalCurve) -> Result<WireJsonValue, CliError> {
    let mut m = BTreeMap::new();
    m.insert(
        String::from("in_grid_count"),
        json_u64(curve.in_grid_count as u64),
    );
    m.insert(
        String::from("below_grid_count"),
        json_u64(curve.below_grid_count as u64),
    );
    m.insert(
        String::from("above_grid_count"),
        json_u64(curve.above_grid_count as u64),
    );
    let mut bins_arr = Vec::with_capacity(curve.bins.len());
    for b in &curve.bins {
        let mut bm = BTreeMap::new();
        bm.insert(String::from("bin_index"), json_u64(b.bin_index as u64));
        bm.insert(String::from("lower_usd"), json_num_f64(b.lower_usd)?);
        bm.insert(String::from("upper_usd"), json_num_f64(b.upper_usd)?);
        bm.insert(
            String::from("upper_inclusive"),
            json_bool(b.upper_inclusive),
        );
        bm.insert(
            String::from("sample_count"),
            json_u64(b.sample_count as u64),
        );
        bm.insert(
            String::from("conditional_mean"),
            json_opt_f64(b.conditional_mean)?,
        );
        bins_arr.push(WireJsonValue::Object(bm));
    }
    m.insert(String::from("bins"), WireJsonValue::Array(bins_arr));
    Ok(WireJsonValue::Object(m))
}

fn matched_curve_to_json(c: &MatchedBinnedCurveComparison) -> Result<WireJsonValue, CliError> {
    let mut m = BTreeMap::new();
    m.insert(
        String::from("matched_bin_count"),
        json_u64(c.matched_bin_count as u64),
    );
    m.insert(
        String::from("skipped_candidate_only_bins"),
        json_u64(c.skipped_candidate_only_bins as u64),
    );
    m.insert(
        String::from("skipped_reference_only_bins"),
        json_u64(c.skipped_reference_only_bins as u64),
    );
    m.insert(
        String::from("skipped_both_empty_bins"),
        json_u64(c.skipped_both_empty_bins as u64),
    );
    m.insert(
        String::from("equal_bin_rmse"),
        json_num_f64(c.equal_bin_rmse)?,
    );
    m.insert(
        String::from("reference_weighted_rmse"),
        json_num_f64(c.reference_weighted_rmse)?,
    );
    m.insert(
        String::from("mean_signed_difference"),
        json_num_f64(c.mean_signed_difference)?,
    );
    m.insert(
        String::from("max_abs_difference"),
        json_num_f64(c.max_abs_difference)?,
    );
    m.insert(
        String::from("spearman_rank_agreement"),
        json_opt_f64(c.spearman_rank_agreement)?,
    );
    let mut mb_arr = Vec::with_capacity(c.matched_bins.len());
    for b in &c.matched_bins {
        let mut bm = BTreeMap::new();
        bm.insert(String::from("bin_index"), json_u64(b.bin_index as u64));
        bm.insert(String::from("lower_usd"), json_num_f64(b.lower_usd)?);
        bm.insert(String::from("upper_usd"), json_num_f64(b.upper_usd)?);
        bm.insert(
            String::from("upper_inclusive"),
            json_bool(b.upper_inclusive),
        );
        bm.insert(
            String::from("candidate_count"),
            json_u64(b.candidate_count as u64),
        );
        bm.insert(
            String::from("reference_count"),
            json_u64(b.reference_count as u64),
        );
        bm.insert(
            String::from("candidate_mean"),
            json_num_f64(b.candidate_mean)?,
        );
        bm.insert(
            String::from("reference_mean"),
            json_num_f64(b.reference_mean)?,
        );
        bm.insert(
            String::from("signed_difference"),
            json_num_f64(b.signed_difference)?,
        );
        mb_arr.push(WireJsonValue::Object(bm));
    }
    m.insert(String::from("matched_bins"), WireJsonValue::Array(mb_arr));
    Ok(WireJsonValue::Object(m))
}

fn filing_contrast_to_json(c: &MatchedMinerFilingContrast) -> Result<WireJsonValue, CliError> {
    let mut m = BTreeMap::new();
    m.insert(
        String::from("period_end_date_utc"),
        json_str(c.period_end_date_utc.clone()),
    );
    m.insert(
        String::from("evaluation_as_of_ms"),
        json_i64(c.evaluation_as_of_ms),
    );
    m.insert(
        String::from("evaluation_as_of_utc"),
        json_str(format_unix_ms_rfc3339_utc(c.evaluation_as_of_ms)),
    );
    m.insert(String::from("btc_mark_usd"), json_opt_f64(c.btc_mark_usd)?);
    m.insert(
        String::from("matched_rows_count"),
        json_u64(c.rows.len() as u64),
    );
    let mut rows_arr = Vec::with_capacity(c.rows.len());
    for r in &c.rows {
        let mut rm = BTreeMap::new();
        rm.insert(
            String::from("miner"),
            json_str(legacy_miner_ticker(r.miner)),
        );
        rm.insert(
            String::from("ticker"),
            json_str(legacy_miner_ticker(r.miner)),
        );
        rm.insert(
            String::from("period_end_date_utc"),
            json_str(r.period_end_date_utc.clone()),
        );
        rm.insert(
            String::from("accession_number"),
            json_str(r.accession_number.clone()),
        );
        rm.insert(String::from("released_at_ms"), json_i64(r.released_at_ms));
        rm.insert(
            String::from("release_utc"),
            json_str(format_unix_ms_rfc3339_utc(r.released_at_ms)),
        );
        rm.insert(
            String::from("model_capitulation_prob"),
            json_num_f64(r.model_capitulation_prob)?,
        );
        rm.insert(
            String::from("total_debt_usd"),
            json_opt_f64(r.total_debt_usd)?,
        );
        rm.insert(
            String::from("cash_and_equivalents_usd"),
            json_opt_f64(r.cash_and_equivalents_usd)?,
        );
        rm.insert(String::from("btc_treasury"), json_opt_f64(r.btc_treasury)?);
        rm.insert(
            String::from("net_debt_ex_btc_usd"),
            json_opt_f64(r.net_debt_ex_btc_usd)?,
        );
        rm.insert(
            String::from("net_debt_after_btc_mark_usd"),
            json_opt_f64(r.net_debt_after_btc_mark_usd)?,
        );
        rm.insert(
            String::from("gross_debt_to_cash_ratio"),
            json_opt_f64(r.gross_debt_to_cash_ratio)?,
        );
        rm.insert(
            String::from("active_hashrate_ehs"),
            json_opt_f64(r.active_hashrate_ehs)?,
        );
        rm.insert(
            String::from("is_ai_pivot_cohort"),
            json_bool(r.is_ai_pivot_cohort),
        );
        rows_arr.push(WireJsonValue::Object(rm));
    }
    m.insert(String::from("rows"), WireJsonValue::Array(rows_arr));
    m.insert(
        String::from("unmatched_miners"),
        WireJsonValue::Array(
            c.unmatched_miners
                .iter()
                .map(|x| json_str(legacy_miner_ticker(*x)))
                .collect(),
        ),
    );
    m.insert(
        String::from("spearman_vs_net_debt_ex_btc"),
        json_opt_f64(c.spearman_vs_net_debt_ex_btc)?,
    );
    m.insert(
        String::from("spearman_vs_net_debt_after_btc_mark"),
        json_opt_f64(c.spearman_vs_net_debt_after_btc_mark)?,
    );
    m.insert(
        String::from("spearman_vs_debt_to_cash_ratio"),
        json_opt_f64(c.spearman_vs_debt_to_cash_ratio)?,
    );
    m.insert(
        String::from("operational_ehs_disclosed_count"),
        json_u64(c.operational_ehs_disclosed_count as u64),
    );
    m.insert(
        String::from("operational_ehs_spearman"),
        json_opt_f64(c.operational_ehs_spearman)?,
    );
    Ok(WireJsonValue::Object(m))
}

fn mark_status_to_json(
    status: &PriceBinAtMarkStatus<MatchedMinerFilingContrast>,
) -> Result<WireJsonValue, CliError> {
    let mut m = BTreeMap::new();
    match status {
        PriceBinAtMarkStatus::Evaluated(c) => {
            m.insert(String::from("status"), json_str("evaluated"));
            m.insert(String::from("contrast"), filing_contrast_to_json(c)?);
        }
        PriceBinAtMarkStatus::UnpopulatedMarkBin {
            bin_index,
            mark_btc_usd,
        } => {
            m.insert(String::from("status"), json_str("unpopulated_mark_bin"));
            m.insert(String::from("bin_index"), json_u64(*bin_index as u64));
            m.insert(String::from("mark_btc_usd"), json_num_f64(*mark_btc_usd)?);
        }
    }
    Ok(WireJsonValue::Object(m))
}

fn concentration_match_to_json(
    m_res: &ConcentrationPerturbationEvaluation,
) -> Result<WireJsonValue, CliError> {
    let mut m = BTreeMap::new();
    match m_res {
        ConcentrationPerturbationEvaluation::Matched(s) => {
            m.insert(String::from("status"), json_str("matched"));
            m.insert(
                String::from("matched"),
                matched_concentration_scenarios_to_json(s)?,
            );
        }
        ConcentrationPerturbationEvaluation::UnrankableNoNamedMajority {
            scenario,
            named_total_share,
        } => {
            m.insert(
                String::from("status"),
                json_str("unrankable_no_named_majority"),
            );
            m.insert(String::from("scenario"), json_str(scenario.clone()));
            m.insert(
                String::from("named_total_share"),
                json_num_f64(*named_total_share)?,
            );
        }
    }
    Ok(WireJsonValue::Object(m))
}

fn matched_concentration_scenarios_to_json(
    s: &MatchedConcentrationScenarios,
) -> Result<WireJsonValue, CliError> {
    let mut m = BTreeMap::new();
    m.insert(
        String::from("nakamoto_coeff_spearman"),
        json_opt_f64(s.nakamoto_coeff_spearman)?,
    );
    m.insert(
        String::from("hhi_lower_bound_spearman"),
        json_opt_f64(s.hhi_lower_bound_spearman)?,
    );
    m.insert(
        String::from("hhi_upper_bound_spearman"),
        json_opt_f64(s.hhi_upper_bound_spearman)?,
    );
    m.insert(
        String::from("hhi_lower_bound_rmse"),
        json_num_f64(s.hhi_lower_bound_rmse)?,
    );
    m.insert(
        String::from("hhi_upper_bound_rmse"),
        json_num_f64(s.hhi_upper_bound_rmse)?,
    );
    let mut rows = Vec::with_capacity(s.rows.len());
    for r in &s.rows {
        let mut rm = BTreeMap::new();
        rm.insert(String::from("scenario"), json_str(r.scenario.clone()));
        rm.insert(
            String::from("legacy_top_entity_share"),
            json_num_f64(r.legacy_top_entity_share)?,
        );
        rm.insert(
            String::from("legacy_nakamoto_coeff"),
            json_u64(u64::from(r.legacy_nakamoto_coeff)),
        );
        rm.insert(
            String::from("legacy_hhi_unit"),
            json_num_f64(r.legacy_hhi_unit)?,
        );
        rm.insert(
            String::from("legacy_cr_score"),
            json_num_f64(r.legacy_cr_score)?,
        );
        rm.insert(
            String::from("candidate_nakamoto_coeff_51"),
            json_num_f64(r.candidate_nakamoto_coeff_51)?,
        );
        rm.insert(
            String::from("candidate_hhi_entity_lower_bound"),
            json_num_f64(r.candidate_hhi_entity_lower_bound)?,
        );
        rm.insert(
            String::from("candidate_hhi_entity_upper_bound"),
            json_num_f64(r.candidate_hhi_entity_upper_bound)?,
        );
        rm.insert(
            String::from("hhi_lower_signed_difference"),
            json_num_f64(r.hhi_lower_signed_difference)?,
        );
        rm.insert(
            String::from("hhi_upper_signed_difference"),
            json_num_f64(r.hhi_upper_signed_difference)?,
        );
        rows.push(WireJsonValue::Object(rm));
    }
    m.insert(String::from("rows"), WireJsonValue::Array(rows));
    Ok(WireJsonValue::Object(m))
}

fn concentration_window_to_json(
    win: &ConcentrationWindowScores,
    confidence_level: f64,
) -> Result<WireJsonValue, CliError> {
    let mut m = BTreeMap::new();
    m.insert(
        String::from("start_date_utc"),
        json_str(win.start_date_utc.clone()),
    );
    m.insert(
        String::from("end_date_utc"),
        json_str(win.end_date_utc.clone()),
    );
    m.insert(
        String::from("hhi_entity_lb"),
        series_eval_to_json(&win.hhi_entity_lb)?,
    );
    m.insert(
        String::from("hhi_entity_lb_bootstrap_ci"),
        match &win.hhi_entity_lb_bootstrap_ci {
            Some(ci) => concentration_bs_ci_to_json(ci, confidence_level)?,
            None => WireJsonValue::Null,
        },
    );
    m.insert(
        String::from("hhi_entity_ub"),
        series_eval_to_json(&win.hhi_entity_ub)?,
    );
    m.insert(
        String::from("hhi_entity_ub_bootstrap_ci"),
        match &win.hhi_entity_ub_bootstrap_ci {
            Some(ci) => concentration_bs_ci_to_json(ci, confidence_level)?,
            None => WireJsonValue::Null,
        },
    );
    m.insert(
        String::from("nakamoto_coefficient_51"),
        series_eval_to_json(&win.nakamoto_coefficient_51)?,
    );
    m.insert(
        String::from("nakamoto_coefficient_51_bootstrap_ci"),
        match &win.nakamoto_coefficient_51_bootstrap_ci {
            Some(ci) => concentration_bs_ci_to_json(ci, confidence_level)?,
            None => WireJsonValue::Null,
        },
    );
    Ok(WireJsonValue::Object(m))
}

fn matched_exit_cascade_to_json(
    c: &MatchedInstitutionalExitCascade,
) -> Result<WireJsonValue, CliError> {
    let mut m = BTreeMap::new();
    m.insert(
        String::from("opening_institutional_btc"),
        json_num_f64(c.opening_institutional_btc)?,
    );
    m.insert(
        String::from("terminal_month"),
        json_u64(u64::from(c.terminal_month)),
    );
    m.insert(
        String::from("terminal_legacy_cumulative_btc_sold"),
        json_num_f64(c.terminal_legacy_cumulative_btc_sold)?,
    );
    m.insert(
        String::from("terminal_legacy_triggered_holder_count"),
        json_u64(c.terminal_legacy_triggered_holder_count as u64),
    );
    m.insert(
        String::from("terminal_candidate_cumulative_outflow_btc"),
        json_num_f64(c.terminal_candidate_cumulative_outflow_btc)?,
    );
    m.insert(
        String::from("terminal_cumulative_signed_difference_btc"),
        json_num_f64(c.terminal_cumulative_signed_difference_btc)?,
    );
    m.insert(
        String::from("monthly_outflow_spearman"),
        json_opt_f64(c.monthly_outflow_spearman)?,
    );
    m.insert(
        String::from("cumulative_outflow_spearman"),
        json_opt_f64(c.cumulative_outflow_spearman)?,
    );
    let mut rows = Vec::with_capacity(c.rows.len());
    for r in &c.rows {
        let mut rm = BTreeMap::new();
        rm.insert(String::from("month"), json_u64(u64::from(r.month)));
        rm.insert(
            String::from("legacy_pollution_rate"),
            json_num_f64(r.legacy_pollution_rate)?,
        );
        rm.insert(
            String::from("legacy_btc_price_usd"),
            json_num_f64(r.legacy_btc_price_usd)?,
        );
        rm.insert(
            String::from("legacy_exits_this_month"),
            WireJsonValue::Array(
                r.legacy_exits_this_month
                    .iter()
                    .map(|t| json_str(t.clone()))
                    .collect(),
            ),
        );
        rm.insert(
            String::from("legacy_btc_sold_this_month"),
            json_num_f64(r.legacy_btc_sold_this_month)?,
        );
        rm.insert(
            String::from("legacy_cumulative_btc_sold"),
            json_num_f64(r.legacy_cumulative_btc_sold)?,
        );
        rm.insert(
            String::from("legacy_triggered_holder_count"),
            json_u64(r.legacy_triggered_holder_count as u64),
        );
        rm.insert(
            String::from("legacy_remaining_institutional_btc"),
            json_num_f64(r.legacy_remaining_institutional_btc)?,
        );
        rm.insert(
            String::from("candidate_outflow_btc"),
            json_num_f64(r.candidate_outflow_btc)?,
        );
        rm.insert(
            String::from("candidate_cumulative_outflow_btc"),
            json_num_f64(r.candidate_cumulative_outflow_btc)?,
        );
        rm.insert(
            String::from("monthly_signed_difference_btc"),
            json_num_f64(r.monthly_signed_difference_btc)?,
        );
        rm.insert(
            String::from("cumulative_signed_difference_btc"),
            json_num_f64(r.cumulative_signed_difference_btc)?,
        );
        rows.push(WireJsonValue::Object(rm));
    }
    m.insert(String::from("rows"), WireJsonValue::Array(rows));
    Ok(WireJsonValue::Object(m))
}

struct ScorecardRowCsv {
    row_id: &'static str,
    metric: String,
    model_version: &'static str,
    status: &'static str,
    sample_count: usize,
    rmse: Option<f64>,
    pinball_q05: Option<f64>,
    pinball_q50: Option<f64>,
    pinball_q95: Option<f64>,
    exceedance_q05: Option<f64>,
    exceedance_q50: Option<f64>,
    exceedance_q95: Option<f64>,
    cadence_status: &'static str,
    cadence_kind: &'static str,
    cadence_gap_count: Option<usize>,
    nw_mse_se: Option<f64>,
    nw_p05_se: Option<f64>,
    nw_p50_se: Option<f64>,
    nw_p95_se: Option<f64>,
    bs_mse_se: Option<f64>,
    bs_mean_se: Option<f64>,
    bs_p05_se: Option<f64>,
    bs_p50_se: Option<f64>,
    bs_p95_se: Option<f64>,
    ci_confidence_level: Option<f64>,
    ci_lower: Option<f64>,
    ci_upper: Option<f64>,
    spearman: Option<f64>,
    note: String,
}

impl ScorecardRowCsv {
    fn blank(
        row_id: &'static str,
        metric: impl Into<String>,
        model_version: &'static str,
        status: &'static str,
        sample_count: usize,
        note: impl Into<String>,
    ) -> Self {
        Self {
            row_id,
            metric: metric.into(),
            model_version,
            status,
            sample_count,
            rmse: None,
            pinball_q05: None,
            pinball_q50: None,
            pinball_q95: None,
            exceedance_q05: None,
            exceedance_q50: None,
            exceedance_q95: None,
            cadence_status: "not_applicable",
            cadence_kind: "",
            cadence_gap_count: None,
            nw_mse_se: None,
            nw_p05_se: None,
            nw_p50_se: None,
            nw_p95_se: None,
            bs_mse_se: None,
            bs_mean_se: None,
            bs_p05_se: None,
            bs_p50_se: None,
            bs_p95_se: None,
            ci_confidence_level: None,
            ci_lower: None,
            ci_upper: None,
            spearman: None,
            note: note.into(),
        }
    }
}

fn push_eval_row(
    rows: &mut Vec<ScorecardRowCsv>,
    row_id: &'static str,
    metric: impl Into<String>,
    eval: &CalendarSeriesEvaluation,
    note: impl Into<String>,
) {
    let inf = extract_inference_fields(&eval.inference);
    let mut final_note = note.into();
    if let Some(detail) = inf.detail {
        final_note = format!("{final_note}; {detail}");
    }
    rows.push(ScorecardRowCsv {
        row_id,
        metric: metric.into(),
        model_version: "v2.0.0",
        status: "scored",
        sample_count: eval.evaluated_pairs,
        rmse: Some(eval.scores.rmse),
        pinball_q05: Some(eval.scores.mean_pinball[0]),
        pinball_q50: Some(eval.scores.mean_pinball[1]),
        pinball_q95: Some(eval.scores.mean_pinball[2]),
        exceedance_q05: Some(eval.scores.exceedance[0]),
        exceedance_q50: Some(eval.scores.exceedance[1]),
        exceedance_q95: Some(eval.scores.exceedance[2]),
        cadence_status: inf.status,
        cadence_kind: inf.cadence_kind,
        cadence_gap_count: inf.gap_count,
        nw_mse_se: inf.nw_mse,
        nw_p05_se: inf.nw_p05,
        nw_p50_se: inf.nw_p50,
        nw_p95_se: inf.nw_p95,
        bs_mse_se: inf.bs_mse,
        bs_mean_se: None,
        bs_p05_se: inf.bs_p05,
        bs_p50_se: inf.bs_p50,
        bs_p95_se: inf.bs_p95,
        ci_confidence_level: None,
        ci_lower: None,
        ci_upper: None,
        spearman: None,
        note: final_note,
    });
}

fn push_legacy_na_row(
    rows: &mut Vec<ScorecardRowCsv>,
    row_id: &'static str,
    status: &LegacyCalendarStatus,
) {
    rows.push(ScorecardRowCsv::blank(
        row_id,
        "legacy_calendar_metric",
        "v1.2.0",
        "not_applicable",
        0,
        legacy_calendar_reason(status),
    ));
}

fn push_ci_row(
    rows: &mut Vec<ScorecardRowCsv>,
    row_id: &'static str,
    metric: impl Into<String>,
    confidence_level: f64,
    ci: BootstrapConfidenceInterval,
    note: impl Into<String>,
) {
    let mut r = ScorecardRowCsv::blank(row_id, metric, "v2.0.0", "bootstrap_ci", 0, note);
    r.ci_confidence_level = Some(confidence_level);
    r.ci_lower = Some(ci.lower);
    r.ci_upper = Some(ci.upper);
    rows.push(r);
}

fn push_concentration_window_csv_rows(
    rows: &mut Vec<ScorecardRowCsv>,
    prefix: &str,
    win: &ConcentrationWindowScores,
    confidence_level: f64,
) {
    let span = format!("{}..={}", win.start_date_utc, win.end_date_utc);
    push_eval_row(
        rows,
        "R11",
        format!("{prefix}_hhi_entity_lb"),
        &win.hhi_entity_lb,
        format!("{span} beneficial-entity HHI lower bound"),
    );
    if let Some(ci) = &win.hhi_entity_lb_bootstrap_ci {
        push_ci_row(
            rows,
            "R11",
            format!("{prefix}_hhi_entity_lb_rmse_ci"),
            confidence_level,
            ci.rmse,
            format!("{span} bootstrap CI"),
        );
        for (idx, q_lbl) in ["q05", "q50", "q95"].iter().enumerate() {
            push_ci_row(
                rows,
                "R11",
                format!("{prefix}_hhi_entity_lb_pinball_{q_lbl}_ci"),
                confidence_level,
                ci.mean_pinball[idx],
                format!("{span} bootstrap CI"),
            );
        }
    }
    push_eval_row(
        rows,
        "R11",
        format!("{prefix}_hhi_entity_ub"),
        &win.hhi_entity_ub,
        format!("{span} beneficial-entity HHI upper bound"),
    );
    if let Some(ci) = &win.hhi_entity_ub_bootstrap_ci {
        push_ci_row(
            rows,
            "R11",
            format!("{prefix}_hhi_entity_ub_rmse_ci"),
            confidence_level,
            ci.rmse,
            format!("{span} bootstrap CI"),
        );
        for (idx, q_lbl) in ["q05", "q50", "q95"].iter().enumerate() {
            push_ci_row(
                rows,
                "R11",
                format!("{prefix}_hhi_entity_ub_pinball_{q_lbl}_ci"),
                confidence_level,
                ci.mean_pinball[idx],
                format!("{span} bootstrap CI"),
            );
        }
    }
    push_eval_row(
        rows,
        "R11",
        format!("{prefix}_nakamoto_51"),
        &win.nakamoto_coefficient_51,
        format!("{span} 51% Nakamoto coefficient"),
    );
    if let Some(ci) = &win.nakamoto_coefficient_51_bootstrap_ci {
        push_ci_row(
            rows,
            "R11",
            format!("{prefix}_nakamoto_51_rmse_ci"),
            confidence_level,
            ci.rmse,
            format!("{span} bootstrap CI"),
        );
        for (idx, q_lbl) in ["q05", "q50", "q95"].iter().enumerate() {
            push_ci_row(
                rows,
                "R11",
                format!("{prefix}_nakamoto_51_pinball_{q_lbl}_ci"),
                confidence_level,
                ci.mean_pinball[idx],
                format!("{span} bootstrap CI"),
            );
        }
    }
}

fn fmt_csv_opt_f64_or_empty(val: Option<f64>) -> Result<String, CliError> {
    match val {
        Some(v) => fmt_csv_f64(v),
        None => Ok(String::from("none")),
    }
}

fn push_r10_filing_csv_detail(
    rows: &mut Vec<ScorecardRowCsv>,
    metric: &str,
    model_version: &'static str,
    period_end: &str,
    extra_note: &str,
    c: &MatchedMinerFilingContrast,
) -> Result<(), CliError> {
    let mut r = ScorecardRowCsv::blank(
        "R10",
        metric,
        model_version,
        "evaluated",
        c.rows.len(),
        format!(
            "{extra_note} unmatched={} ehs_disclosed={}",
            c.unmatched_miners.len(),
            c.operational_ehs_disclosed_count,
        ),
    );
    r.spearman = c.spearman_vs_net_debt_ex_btc;
    rows.push(r);

    let net_debt_ex_btc_count = c
        .rows
        .iter()
        .filter(|row| row.net_debt_ex_btc_usd.is_some())
        .count();
    let net_debt_after_btc_mark_count = if c.btc_mark_usd.is_some() {
        c.rows
            .iter()
            .filter(|row| row.net_debt_after_btc_mark_usd.is_some())
            .count()
    } else {
        0
    };
    let debt_to_cash_ratio_count = c
        .rows
        .iter()
        .filter(|row| row.gross_debt_to_cash_ratio.is_some())
        .count();

    for (rank_suffix, rank_val, sample_count, rank_desc) in [
        (
            "spearman_net_debt_ex_btc",
            c.spearman_vs_net_debt_ex_btc,
            net_debt_ex_btc_count,
            "Spearman vs net debt ex-BTC",
        ),
        (
            "spearman_net_debt_after_btc_mark",
            c.spearman_vs_net_debt_after_btc_mark,
            net_debt_after_btc_mark_count,
            "Spearman vs net debt after BTC mark",
        ),
        (
            "spearman_debt_to_cash_ratio",
            c.spearman_vs_debt_to_cash_ratio,
            debt_to_cash_ratio_count,
            "Spearman vs gross debt-to-cash ratio",
        ),
        (
            "spearman_operational_ehs",
            c.operational_ehs_spearman,
            c.operational_ehs_disclosed_count,
            "Spearman vs disclosed operational EH/s",
        ),
    ] {
        let mut rr = ScorecardRowCsv::blank(
            "R10",
            format!("{metric}_{rank_suffix}"),
            model_version,
            "rank_correlation",
            sample_count,
            format!("period={period_end} {rank_desc}"),
        );
        rr.spearman = rank_val;
        rows.push(rr);
    }

    for row in &c.rows {
        let ticker = legacy_miner_ticker(row.miner);
        let rel_utc = format_unix_ms_rfc3339_utc(row.released_at_ms);
        rows.push(ScorecardRowCsv::blank(
            "R10",
            format!("{metric}_filing_{ticker}"),
            model_version,
            "matched_filing",
            1,
            format!(
                "ticker={ticker} period={period_end} accession={} release_utc={rel_utc} cap_prob={} total_debt_usd={} cash_usd={} btc_treasury={} net_debt_ex_btc_usd={} net_debt_after_btc_mark_usd={} debt_to_cash_ratio={} active_ehs={} is_ai_pivot={}",
                row.accession_number,
                fmt_csv_f64(row.model_capitulation_prob)?,
                fmt_csv_opt_f64_or_empty(row.total_debt_usd)?,
                fmt_csv_opt_f64_or_empty(row.cash_and_equivalents_usd)?,
                fmt_csv_opt_f64_or_empty(row.btc_treasury)?,
                fmt_csv_opt_f64_or_empty(row.net_debt_ex_btc_usd)?,
                fmt_csv_opt_f64_or_empty(row.net_debt_after_btc_mark_usd)?,
                fmt_csv_opt_f64_or_empty(row.gross_debt_to_cash_ratio)?,
                fmt_csv_opt_f64_or_empty(row.active_hashrate_ehs)?,
                row.is_ai_pivot_cohort,
            ),
        ));
    }
    Ok(())
}

fn push_r10_filing_csv_row(
    rows: &mut Vec<ScorecardRowCsv>,
    metric: impl Into<String>,
    model_version: &'static str,
    period_end: &str,
    mark_btc_usd: f64,
    mark_bin: usize,
    status: &PriceBinAtMarkStatus<MatchedMinerFilingContrast>,
) -> Result<(), CliError> {
    let metric_s = metric.into();
    match status {
        PriceBinAtMarkStatus::Evaluated(c) => {
            push_r10_filing_csv_detail(
                rows,
                &metric_s,
                model_version,
                period_end,
                &format!("period={period_end} mark={mark_btc_usd} bin={mark_bin}"),
                c,
            )?;
        }
        PriceBinAtMarkStatus::UnpopulatedMarkBin {
            bin_index,
            mark_btc_usd,
        } => {
            rows.push(ScorecardRowCsv::blank(
                "R10",
                metric_s,
                model_version,
                "unpopulated_mark_bin",
                0,
                format!("period={period_end} mark={mark_btc_usd} bin={bin_index}"),
            ));
        }
    }
    Ok(())
}

fn build_scorecard_artifacts(
    scorecard: &Table3ScorecardReport,
    exit_cascade_window_days: usize,
    binomial_ci_alpha: f64,
    focus_signaling_obs_count: usize,
) -> Result<(String, String), CliError> {
    let bootstrap_confidence_level = 1.0 - scorecard.bootstrap_ci_alpha;
    let binomial_confidence_level = 1.0 - binomial_ci_alpha;
    let confidence_level = bootstrap_confidence_level;
    let mut rows: Vec<ScorecardRowCsv> = Vec::new();

    // Row 1
    push_legacy_na_row(
        &mut rows,
        "R1",
        &scorecard.row1_spot_btc.legacy_calendar_status,
    );
    push_eval_row(
        &mut rows,
        "R1",
        "spot_btc_close_usd",
        &scorecard.row1_spot_btc.v2_spot_btc_close_usd,
        "daily UTC close",
    );

    // Row 2
    push_legacy_na_row(
        &mut rows,
        "R2",
        &scorecard
            .row2_hashrate_and_difficulty
            .legacy_calendar_status,
    );
    push_eval_row(
        &mut rows,
        "R2",
        "daily_active_hashrate_ehs",
        &scorecard
            .row2_hashrate_and_difficulty
            .v2_daily_active_hashrate_ehs,
        "daily active network hashrate",
    );
    push_eval_row(
        &mut rows,
        "R2",
        "daily_difficulty_close",
        &scorecard
            .row2_hashrate_and_difficulty
            .v2_daily_difficulty_close,
        "daily difficulty close",
    );
    push_eval_row(
        &mut rows,
        "R2",
        "epoch_retarget_difficulty",
        &scorecard
            .row2_hashrate_and_difficulty
            .v2_epoch_retarget_difficulty,
        "completed retarget epochs",
    );
    match &scorecard
        .row2_hashrate_and_difficulty
        .listed_miner_operational_ehs
    {
        QuarterlyCohortUnmappedDisclosureStatus::UnavailableInReleasedPrimaryDisclosures {
            eligible_filings_checked,
        } => {
            rows.push(ScorecardRowCsv::blank(
                "R2",
                "listed_miner_operational_ehs",
                "v2.0.0",
                "unavailable_in_released_primary_disclosures",
                *eligible_filings_checked,
                format!("{eligible_filings_checked} eligible filings checked"),
            ));
        }
        QuarterlyCohortUnmappedDisclosureStatus::DisclosedInQuarterlyFilingsUnmappedToAggregatedCohorts {
            eligible_filings_checked,
            disclosed_filings_count,
        } => {
            rows.push(ScorecardRowCsv::blank(
                "R2",
                "listed_miner_operational_ehs",
                "v2.0.0",
                "disclosed_unmapped_to_aggregated_cohorts",
                *disclosed_filings_count,
                format!(
                    "{disclosed_filings_count}/{eligible_filings_checked} filings disclosed operational EH/s"
                ),
            ));
        }
    }

    // Row 3 (derived epoch labels, never hardcoded)
    let r3 = &scorecard.row3_epoch_duration;
    let r3_note = if r3.uncompleted_tail_epoch_censored {
        format!(
            "completed epochs {}..={}; open tail {} censored",
            r3.first_post_cutoff_epoch_index,
            r3.last_completed_epoch_index,
            r3.last_completed_epoch_index + 1,
        )
    } else {
        format!(
            "completed epochs {}..={}; no open tail censored",
            r3.first_post_cutoff_epoch_index, r3.last_completed_epoch_index,
        )
    };
    push_legacy_na_row(&mut rows, "R3", &r3.legacy_calendar_status);
    push_eval_row(
        &mut rows,
        "R3",
        "epoch_duration_seconds",
        &r3.v2_epoch_duration_seconds,
        r3_note,
    );

    // Row 4
    push_legacy_na_row(
        &mut rows,
        "R4",
        &scorecard.row4_fee_and_feerate.legacy_calendar_status,
    );
    push_eval_row(
        &mut rows,
        "R4",
        "inscription_fee_share",
        &scorecard.row4_fee_and_feerate.v2_inscription_fee_share,
        "daily inscription fee share",
    );
    push_eval_row(
        &mut rows,
        "R4",
        "clearing_fee_sat_per_vb",
        &scorecard.row4_fee_and_feerate.v2_clearing_fee_sat_per_vb,
        "daily closing fee rate",
    );

    // Row 5 + bootstrap CIs
    let r5 = &scorecard.row5_ai_equity_spread;
    push_legacy_na_row(&mut rows, "R5", &r5.legacy_calendar_status);
    push_eval_row(
        &mut rows,
        "R5",
        "ai_pivot_vs_pureplay_equity_spread",
        &r5.v2_equity_spread_log_return,
        "open US equity sessions",
    );
    push_ci_row(
        &mut rows,
        "R5",
        "ai_pivot_vs_pureplay_equity_spread_rmse_ci",
        confidence_level,
        r5.v2_equity_spread_bootstrap_ci.rmse,
        "stationary bootstrap percentile CI",
    );
    for (idx, q_lbl) in ["q05", "q50", "q95"].iter().enumerate() {
        push_ci_row(
            &mut rows,
            "R5",
            format!("ai_pivot_vs_pureplay_equity_spread_pinball_{q_lbl}_ci"),
            confidence_level,
            r5.v2_equity_spread_bootstrap_ci.mean_pinball[idx],
            "stationary bootstrap percentile CI",
        );
        push_ci_row(
            &mut rows,
            "R5",
            format!("ai_pivot_vs_pureplay_equity_spread_exceedance_{q_lbl}_ci"),
            confidence_level,
            r5.v2_equity_spread_bootstrap_ci.exceedance[idx],
            "stationary bootstrap percentile CI",
        );
    }

    // Row 6
    push_legacy_na_row(
        &mut rows,
        "R6",
        &scorecard.row6_spot_etf_redemption.legacy_calendar_status,
    );
    push_eval_row(
        &mut rows,
        "R6",
        "etf_positive_part_redemption_btc",
        &scorecard
            .row6_spot_etf_redemption
            .v2_positive_part_redemption_btc,
        "open NYSE sessions",
    );
    push_eval_row(
        &mut rows,
        "R6",
        "etf_signed_net_outflow_btc",
        &scorecard.row6_spot_etf_redemption.v2_signed_net_outflow_btc,
        "open NYSE sessions",
    );

    // Row 7 (daily CME basis + daily unwind status + BOTH CFTC weekly targets)
    let r7 = &scorecard.row7_cme_basis_and_unwind;
    push_legacy_na_row(&mut rows, "R7", &r7.legacy_calendar_status);
    push_eval_row(
        &mut rows,
        "R7",
        "cme_annualized_basis_pct",
        &r7.v2_cme_annualized_basis_pct,
        format!(
            "open_sessions={} unarchived_expiry_rolls={}",
            r7.open_cme_sessions, r7.unarchived_expiry_roll_sessions
        ),
    );
    match &r7.daily_basis_unwind_disclosure {
        DisclosureScoringStatus::Scored(count) => {
            rows.push(ScorecardRowCsv::blank(
                "R7",
                "daily_basis_unwind_disclosure",
                "v2.0.0",
                "scored",
                *count,
                format!("{count} daily basis unwind disclosures"),
            ));
        }
        DisclosureScoringStatus::UnavailableInPrimaryDisclosures {
            checked_records,
            detail,
        } => {
            rows.push(ScorecardRowCsv::blank(
                "R7",
                "daily_basis_unwind_disclosure",
                "v2.0.0",
                "unavailable_in_primary_disclosures",
                *checked_records,
                detail.clone(),
            ));
        }
    }
    let cftc = &r7.cftc_interval_unwind;
    for (metric_name, tgt, note) in [
        (
            "cftc_weekly_oi_positive_part_unwind_btc",
            &cftc.positive_part_unwind,
            "positive-part weekly CFTC COT unwind",
        ),
        (
            "cftc_weekly_oi_signed_net_outflow_btc",
            &cftc.signed_net_outflow,
            "signed weekly CFTC COT net outflow",
        ),
    ] {
        let mut row = ScorecardRowCsv::blank(
            "R7",
            metric_name,
            "v2.0.0",
            "scored",
            cftc.interval_count,
            format!(
                "{note}; mean_signed_diff_btc={}",
                fmt_csv_f64(tgt.mean_signed_difference_btc)?
            ),
        );
        row.rmse = Some(tgt.point_rmse_btc);
        row.cadence_status = if cftc.uniform_contiguous_cadence {
            "verified"
        } else {
            "irregular_intervals"
        };
        row.cadence_kind = "cftc_weekly_interval";
        row.nw_mse_se = tgt.newey_west_mse_se;
        row.bs_mse_se = tgt.stationary_bootstrap_mse_se;
        row.spearman = tgt.spearman_rank_agreement;
        rows.push(row);
    }

    // Row 8 (daily mNAV + daily BTC sales disclosure + Form 8-K sale windows scored or unavailable)
    let r8 = &scorecard.row8_corporate_treasury;
    push_legacy_na_row(&mut rows, "R8", &r8.legacy_calendar_status);
    for ent in &r8.daily_gross_mnav {
        push_eval_row(
            &mut rows,
            "R8",
            format!("treasury_daily_gross_mnav_{}", ent.entity_id),
            &ent.gross_mnav,
            format!("entity_id={}", ent.entity_id),
        );
    }
    match &r8.daily_btc_sales_disclosure {
        DailyDisclosureEvaluation::Scored {
            evaluated_pairs,
            scores,
        } => {
            let mut r = ScorecardRowCsv::blank(
                "R8",
                "daily_btc_sales_disclosure",
                "v2.0.0",
                "scored",
                *evaluated_pairs,
                "released post-cutoff daily corporate BTC sales",
            );
            r.rmse = Some(scores.rmse);
            r.pinball_q05 = Some(scores.mean_pinball[0]);
            r.pinball_q50 = Some(scores.mean_pinball[1]);
            r.pinball_q95 = Some(scores.mean_pinball[2]);
            r.exceedance_q05 = Some(scores.exceedance[0]);
            r.exceedance_q50 = Some(scores.exceedance[1]);
            r.exceedance_q95 = Some(scores.exceedance[2]);
            rows.push(r);
        }
        DailyDisclosureEvaluation::UnavailableInReleasedPrimaryDisclosures {
            eligible_records_checked,
        } => {
            rows.push(ScorecardRowCsv::blank(
                "R8",
                "daily_btc_sales_disclosure",
                "v2.0.0",
                "unavailable_in_released_primary_disclosures",
                *eligible_records_checked,
                format!("{eligible_records_checked} eligible daily records checked"),
            ));
        }
    }
    match &r8.form_8k_sale_windows {
        DisclosureScoringStatus::Scored(eval) => {
            push_eval_row(
                &mut rows,
                "R8",
                "form_8k_sale_windows_btc",
                eval,
                "released post-cutoff Form 8-K sale windows",
            );
        }
        DisclosureScoringStatus::UnavailableInPrimaryDisclosures {
            checked_records,
            detail,
        } => {
            rows.push(ScorecardRowCsv::blank(
                "R8",
                "form_8k_sale_windows_btc",
                "v2.0.0",
                "unavailable_in_primary_disclosures",
                *checked_records,
                detail.clone(),
            ));
        }
    }

    // Row 9 (3-way + realized curve bins + matched pairwise bin records)
    let r9_full = &scorecard.row9_binned_difficulty_curve;
    let r9 = &r9_full.three_way_comparison;
    let joint_bins_csv: String = r9
        .joint_bin_indices
        .iter()
        .map(|i| i.to_string())
        .collect::<Vec<_>>()
        .join(";");
    for (metric, model_version, rmse, spearman, note) in [
        (
            "binned_difficulty_ratio_equal_bin",
            "v1.2.0",
            r9.legacy_equal_bin_rmse,
            r9.legacy_spearman_rank_agreement,
            format!("3-way joint populated bins joint_bins={joint_bins_csv}"),
        ),
        (
            "binned_difficulty_ratio_equal_bin",
            "v2.0.0",
            r9.v2_equal_bin_rmse,
            r9.v2_spearman_rank_agreement,
            format!("3-way joint populated bins joint_bins={joint_bins_csv}"),
        ),
        (
            "binned_difficulty_ratio_weighted",
            "v1.2.0",
            r9.legacy_realized_weighted_rmse,
            r9.legacy_spearman_rank_agreement,
            format!("3-way realized-count weighted joint_bins={joint_bins_csv}"),
        ),
        (
            "binned_difficulty_ratio_weighted",
            "v2.0.0",
            r9.v2_realized_weighted_rmse,
            r9.v2_spearman_rank_agreement,
            format!("3-way realized-count weighted joint_bins={joint_bins_csv}"),
        ),
    ] {
        let mut r = ScorecardRowCsv::blank(
            "R9",
            metric,
            model_version,
            "scored",
            r9.joint_bin_indices.len(),
            note,
        );
        r.rmse = Some(rmse);
        r.cadence_status = "price_bins";
        r.cadence_kind = "price_bins";
        r.spearman = spearman;
        rows.push(r);
    }
    for b in &r9_full.realized_curve.bins {
        let mut r = ScorecardRowCsv::blank(
            "R9",
            format!("binned_difficulty_realized_bin_{}", b.bin_index),
            "realized",
            "realized_bin",
            b.sample_count,
            format!(
                "bin_index={} lower_usd={} upper_usd={} upper_inclusive={} conditional_mean={}",
                b.bin_index,
                fmt_csv_f64(b.lower_usd)?,
                fmt_csv_f64(b.upper_usd)?,
                b.upper_inclusive,
                fmt_csv_opt_f64_or_empty(b.conditional_mean)?,
            ),
        );
        r.cadence_status = "price_bins";
        r.cadence_kind = "price_bins";
        rows.push(r);
    }

    // Row 10 (all 6 miner curve contrasts + per-bin rows + all period-end SEC XBRL filing evaluations)
    let r10 = &scorecard.row10_miner_capitulation;
    for mc in &r10.miner_curve_contrasts {
        let ticker = legacy_miner_ticker(mc.miner);
        for (kind, cmp) in [
            (
                "permanent_insolvency_vs_legacy",
                &mc.permanent_insolvency_vs_legacy,
            ),
            (
                "inactive_hashrate_fraction_vs_legacy",
                &mc.inactive_hashrate_fraction_vs_legacy,
            ),
        ] {
            let mut r = ScorecardRowCsv::blank(
                "R10",
                format!("miner_curve_{ticker}_{kind}"),
                "v2.0.0_vs_v1.2.0",
                "scored",
                cmp.matched_bin_count,
                format!(
                    "cohort_index={} cohort_id={} mean_signed_diff={}",
                    mc.cohort_index,
                    mc.cohort_id,
                    fmt_csv_f64(cmp.mean_signed_difference)?
                ),
            );
            r.rmse = Some(cmp.equal_bin_rmse);
            r.cadence_status = "price_bins";
            r.cadence_kind = "price_bins";
            r.spearman = cmp.spearman_rank_agreement;
            rows.push(r);
            for b in &cmp.matched_bins {
                let mut br = ScorecardRowCsv::blank(
                    "R10",
                    format!("miner_curve_{ticker}_{kind}_bin_{}", b.bin_index),
                    "v2.0.0_vs_v1.2.0",
                    "matched_bin",
                    b.reference_count,
                    format!(
                        "bin_index={} lower_usd={} upper_usd={} upper_inclusive={} candidate_count={} reference_count={} candidate_mean={} reference_mean={} signed_difference={}",
                        b.bin_index,
                        fmt_csv_f64(b.lower_usd)?,
                        fmt_csv_f64(b.upper_usd)?,
                        b.upper_inclusive,
                        b.candidate_count,
                        b.reference_count,
                        fmt_csv_f64(b.candidate_mean)?,
                        fmt_csv_f64(b.reference_mean)?,
                        fmt_csv_f64(b.signed_difference)?,
                    ),
                );
                br.cadence_status = "price_bins";
                br.cadence_kind = "price_bins";
                rows.push(br);
            }
        }
    }
    for pe in &r10.period_evaluations {
        let p = &pe.period_end_date_utc;
        push_r10_filing_csv_row(
            &mut rows,
            format!("period_filing_{p}_legacy_v1_at_mark"),
            "v1.2.0",
            p,
            pe.mark_btc_usd,
            pe.mark_bin_index,
            &pe.legacy_v1_at_mark,
        )?;
        push_r10_filing_csv_row(
            &mut rows,
            format!("period_filing_{p}_v2_insolvency_curve_at_mark"),
            "v2.0.0",
            p,
            pe.mark_btc_usd,
            pe.mark_bin_index,
            &pe.v2_insolvency_curve_at_mark,
        )?;
        push_r10_filing_csv_row(
            &mut rows,
            format!("period_filing_{p}_v2_inactive_curve_at_mark"),
            "v2.0.0",
            p,
            pe.mark_btc_usd,
            pe.mark_bin_index,
            &pe.v2_inactive_curve_at_mark,
        )?;
        for (lbl, c) in [
            ("v2_date_matched_insolvency", &pe.v2_date_matched_insolvency),
            (
                "v2_date_matched_inactive_fraction",
                &pe.v2_date_matched_inactive_fraction,
            ),
        ] {
            push_r10_filing_csv_detail(
                &mut rows,
                &format!("period_filing_{p}_{lbl}"),
                "v2.0.0",
                p,
                &format!("period={p} mark={}", pe.mark_btc_usd),
                c,
            )?;
        }
    }

    // Row 11 (full + focus HHI LB/UB + Nakamoto + CIs + scenario matches + BIP-110 windows + focus SE/CIs)
    let r11 = &scorecard.row11_pool_concentration_and_bip110;
    push_legacy_na_row(&mut rows, "R11", &r11.legacy_calendar_status);
    push_concentration_window_csv_rows(
        &mut rows,
        "full_window",
        &r11.full_window_daily,
        confidence_level,
    );
    push_concentration_window_csv_rows(
        &mut rows,
        "focus_window",
        &r11.focus_window_daily,
        confidence_level,
    );
    for (lbl, pm) in [
        (
            "empirical_focus_perturbation_match",
            &r11.empirical_focus_perturbation_match,
        ),
        (
            "v2_initial_perturbation_match",
            &r11.v2_initial_perturbation_match,
        ),
    ] {
        match pm {
            ConcentrationPerturbationEvaluation::Matched(s) => {
                let mut r_lb = ScorecardRowCsv::blank(
                    "R11",
                    format!("{lbl}_hhi_lb"),
                    "v2.0.0_vs_v1.2.0",
                    "matched",
                    s.rows.len(),
                    "legacy concentration perturbation match (HHI lower bound)",
                );
                r_lb.rmse = Some(s.hhi_lower_bound_rmse);
                r_lb.spearman = s.hhi_lower_bound_spearman;
                rows.push(r_lb);

                let mut r_ub = ScorecardRowCsv::blank(
                    "R11",
                    format!("{lbl}_hhi_ub"),
                    "v2.0.0_vs_v1.2.0",
                    "matched",
                    s.rows.len(),
                    "legacy concentration perturbation match (HHI upper bound)",
                );
                r_ub.rmse = Some(s.hhi_upper_bound_rmse);
                r_ub.spearman = s.hhi_upper_bound_spearman;
                rows.push(r_ub);

                let mut r_nk = ScorecardRowCsv::blank(
                    "R11",
                    format!("{lbl}_nakamoto"),
                    "v2.0.0_vs_v1.2.0",
                    "matched",
                    s.rows.len(),
                    "legacy concentration perturbation match (Nakamoto)",
                );
                r_nk.spearman = s.nakamoto_coeff_spearman;
                rows.push(r_nk);
            }
            ConcentrationPerturbationEvaluation::UnrankableNoNamedMajority {
                scenario,
                named_total_share,
            } => {
                rows.push(ScorecardRowCsv::blank(
                    "R11",
                    lbl,
                    "v2.0.0_vs_v1.2.0",
                    "unrankable_no_named_majority",
                    0,
                    format!("scenario={scenario} named_total_share={named_total_share}"),
                ));
            }
        }
    }
    for w in &r11.bip110_windows {
        let mut r = ScorecardRowCsv::blank(
            "R11",
            format!("bip110_epoch_{}_signaling", w.epoch_index),
            "v2.0.0",
            w.deployment_state.as_dataset_str(),
            w.period_blocks as usize,
            format!(
                "date={} heights={}..={} signal_share={} v2_sample_count={} v2_mean={} v2_q05={} v2_q50={} v2_q95={} valid={}",
                w.completion_date_utc,
                w.start_height,
                w.end_height,
                fmt_csv_f64(w.signaling_share)?,
                w.v2_window_signaling_share.sample_count,
                fmt_csv_f64(w.v2_window_signaling_share.point_mean)?,
                fmt_csv_f64(w.v2_window_signaling_share.quantiles[0])?,
                fmt_csv_f64(w.v2_window_signaling_share.quantiles[1])?,
                fmt_csv_f64(w.v2_window_signaling_share.quantiles[2])?,
                w.chain_valid_under_bip110,
            ),
        );
        r.ci_confidence_level = Some(binomial_confidence_level);
        r.ci_lower = Some(w.clopper_pearson_lower);
        r.ci_upper = Some(w.clopper_pearson_upper);
        rows.push(r);
    }
    let mut r_bip = ScorecardRowCsv::blank(
        "R11",
        "bip110_window_scores",
        "v2.0.0",
        "scored",
        r11.bip110_window_scores.count,
        "post-cutoff completed BIP-110 signaling windows",
    );
    r_bip.rmse = Some(r11.bip110_window_scores.rmse);
    r_bip.pinball_q05 = Some(r11.bip110_window_scores.mean_pinball[0]);
    r_bip.pinball_q50 = Some(r11.bip110_window_scores.mean_pinball[1]);
    r_bip.pinball_q95 = Some(r11.bip110_window_scores.mean_pinball[2]);
    r_bip.exceedance_q05 = Some(r11.bip110_window_scores.exceedance[0]);
    r_bip.exceedance_q50 = Some(r11.bip110_window_scores.exceedance[1]);
    r_bip.exceedance_q95 = Some(r11.bip110_window_scores.exceedance[2]);
    rows.push(r_bip);

    let mut r_sig_se = ScorecardRowCsv::blank(
        "R11",
        "focus_window_v2_signaling_bootstrap_se",
        "v2.0.0",
        "stationary_bootstrap_mean_se",
        focus_signaling_obs_count,
        "stationary block-bootstrap SE of focus-window v2.0 signaling share mean",
    );
    r_sig_se.bs_mean_se = Some(r11.focus_window_v2_signaling_bootstrap_se);
    rows.push(r_sig_se);
    push_ci_row(
        &mut rows,
        "R11",
        "full_window_v2_signaling_bootstrap_ci",
        confidence_level,
        r11.full_window_v2_signaling_bootstrap_ci,
        "full-window v2.0 signaling share bootstrap CI",
    );
    push_ci_row(
        &mut rows,
        "R11",
        "focus_window_v2_signaling_bootstrap_ci",
        confidence_level,
        r11.focus_window_v2_signaling_bootstrap_ci,
        "focus-window v2.0 signaling share bootstrap CI",
    );

    // Row 12 (all 4 legacy contrasts + ETF-only vs combined empirical contrasts, derived window days)
    let r12 = &scorecard.row12_compliance_exit_cascade;
    for (lbl, c) in [
        (
            "v2_combined_exit_vs_legacy",
            &r12.v2_combined_exit_vs_legacy,
        ),
        (
            "v2_etf_redemption_vs_legacy",
            &r12.v2_etf_redemption_vs_legacy,
        ),
        (
            "realized_positive_etf_vs_legacy",
            &r12.realized_positive_etf_vs_legacy,
        ),
        (
            "realized_signed_etf_vs_legacy",
            &r12.realized_signed_etf_vs_legacy,
        ),
    ] {
        let mut r_m = ScorecardRowCsv::blank(
            "R12",
            format!("{lbl}_monthly"),
            "v1.2.0",
            "matched",
            c.rows.len(),
            format!(
                "{exit_cascade_window_days}-day windows; terminal_month={} terminal_diff_btc={} triggered_holders={}",
                c.terminal_month,
                fmt_csv_f64(c.terminal_cumulative_signed_difference_btc)?,
                c.terminal_legacy_triggered_holder_count,
            ),
        );
        r_m.spearman = c.monthly_outflow_spearman;
        r_m.cadence_status = "monthly_windows";
        r_m.cadence_kind = "elapsed_months";
        rows.push(r_m);

        let mut r_c = ScorecardRowCsv::blank(
            "R12",
            format!("{lbl}_cumulative"),
            "v1.2.0",
            "matched",
            c.rows.len(),
            format!(
                "{exit_cascade_window_days}-day windows; legacy_cum_btc={} cand_cum_btc={}",
                fmt_csv_f64(c.terminal_legacy_cumulative_btc_sold)?,
                fmt_csv_f64(c.terminal_candidate_cumulative_outflow_btc)?,
            ),
        );
        r_c.spearman = c.cumulative_outflow_spearman;
        r_c.cadence_status = "monthly_windows";
        r_c.cadence_kind = "elapsed_months";
        rows.push(r_c);
    }

    for (metric, sc, m_sp, c_sp, desc) in [
        (
            "exit_cascade_v2_etf_vs_realized_pos_btc",
            &r12.v2_etf_vs_realized_positive_scores,
            r12.v2_etf_vs_realized_positive_monthly_spearman,
            r12.v2_etf_vs_realized_positive_cumulative_spearman,
            format!(
                "ETF-only modeled exits vs positive-day ETF outflows ({exit_cascade_window_days}-day windows)"
            ),
        ),
        (
            "exit_cascade_v2_combined_vs_realized_pos_btc",
            &r12.v2_combined_vs_realized_positive_scores,
            r12.v2_combined_vs_realized_positive_monthly_spearman,
            r12.v2_combined_vs_realized_positive_cumulative_spearman,
            format!(
                "Combined ETF+basis modeled exits vs positive-day ETF outflows ({exit_cascade_window_days}-day windows)"
            ),
        ),
    ] {
        let mut rm = ScorecardRowCsv::blank(
            "R12",
            metric,
            "v2.0.0",
            "scored",
            r12.complete_window_count,
            desc,
        );
        rm.rmse = Some(sc.rmse);
        rm.pinball_q05 = Some(sc.mean_pinball[0]);
        rm.pinball_q50 = Some(sc.mean_pinball[1]);
        rm.pinball_q95 = Some(sc.mean_pinball[2]);
        rm.exceedance_q05 = Some(sc.exceedance[0]);
        rm.exceedance_q50 = Some(sc.exceedance[1]);
        rm.exceedance_q95 = Some(sc.exceedance[2]);
        rm.cadence_status = "monthly_windows";
        rm.cadence_kind = "elapsed_months";
        rm.spearman = m_sp;
        rows.push(rm);

        let mut rc = ScorecardRowCsv::blank(
            "R12",
            format!("{metric}_cumulative_spearman"),
            "v2.0.0",
            "scored",
            r12.complete_window_count,
            format!("cumulative Spearman ({exit_cascade_window_days}-day windows)"),
        );
        rc.spearman = c_sp;
        rc.cadence_status = "monthly_windows";
        rc.cadence_kind = "elapsed_months";
        rows.push(rc);
    }

    let mut csv = String::from(
        "row_id,metric,model_version,status,sample_count,rmse,mean_pinball_q05,mean_pinball_q50,mean_pinball_q95,exceedance_q05,exceedance_q50,exceedance_q95,cadence_status,cadence_kind,cadence_gap_count,nw_mse_se,nw_pinball_q05_se,nw_pinball_q50_se,nw_pinball_q95_se,bs_mse_se,bs_mean_se,bs_pinball_q05_se,bs_pinball_q50_se,bs_pinball_q95_se,ci_confidence_level,ci_lower,ci_upper,spearman_rank,note\r\n",
    );
    for r in &rows {
        csv.push_str(&format!(
            "{},{},{},{},{},{},{},{},{},{},{},{},{},{},{},{},{},{},{},{},{},{},{},{},{},{},{},{},{}\r\n",
            r.row_id,
            csv_escape(&r.metric),
            r.model_version,
            r.status,
            r.sample_count,
            fmt_csv_opt_f64(r.rmse)?,
            fmt_csv_opt_f64(r.pinball_q05)?,
            fmt_csv_opt_f64(r.pinball_q50)?,
            fmt_csv_opt_f64(r.pinball_q95)?,
            fmt_csv_opt_f64(r.exceedance_q05)?,
            fmt_csv_opt_f64(r.exceedance_q50)?,
            fmt_csv_opt_f64(r.exceedance_q95)?,
            r.cadence_status,
            r.cadence_kind,
            fmt_csv_opt_usize(r.cadence_gap_count),
            fmt_csv_opt_f64(r.nw_mse_se)?,
            fmt_csv_opt_f64(r.nw_p05_se)?,
            fmt_csv_opt_f64(r.nw_p50_se)?,
            fmt_csv_opt_f64(r.nw_p95_se)?,
            fmt_csv_opt_f64(r.bs_mse_se)?,
            fmt_csv_opt_f64(r.bs_mean_se)?,
            fmt_csv_opt_f64(r.bs_p05_se)?,
            fmt_csv_opt_f64(r.bs_p50_se)?,
            fmt_csv_opt_f64(r.bs_p95_se)?,
            fmt_csv_opt_f64(r.ci_confidence_level)?,
            fmt_csv_opt_f64(r.ci_lower)?,
            fmt_csv_opt_f64(r.ci_upper)?,
            fmt_csv_opt_f64(r.spearman)?,
            csv_escape(&r.note),
        ));
    }

    // Complete 12-row JSON export.
    let mut root = BTreeMap::new();
    root.insert(
        String::from("report_sha256"),
        json_str(scorecard.scorecard_digest_sha256.clone()),
    );
    root.insert(
        String::from("scenario_id"),
        json_str(scorecard.scenario_id.clone()),
    );
    root.insert(
        String::from("evaluation_as_of_utc"),
        json_str(scorecard.evaluation_as_of_utc.clone()),
    );
    root.insert(
        String::from("config_sha256"),
        json_str(scorecard.config_sha256.clone()),
    );
    root.insert(
        String::from("effective_config_sha256"),
        json_str(scorecard.effective_config_sha256.clone()),
    );
    root.insert(
        String::from("effective_policy_sha256"),
        json_str(scorecard.effective_policy_sha256.clone()),
    );
    root.insert(
        String::from("scorecard_policy_sha256"),
        json_str(scorecard.scorecard_policy_sha256.clone()),
    );
    root.insert(
        String::from("calibration_manifest_sha256"),
        json_str(scorecard.calibration_manifest_sha256.clone()),
    );
    root.insert(
        String::from("evaluation_manifest_sha256"),
        json_str(scorecard.evaluation_manifest_sha256.clone()),
    );
    root.insert(
        String::from("cftc_cot_manifest_sha256"),
        json_str(scorecard.cftc_cot_manifest_sha256.clone()),
    );
    root.insert(
        String::from("legacy_provenance_sha256"),
        json_str(scorecard.legacy_provenance_sha256.clone()),
    );
    root.insert(
        String::from("bootstrap_ci_alpha"),
        json_num_f64(scorecard.bootstrap_ci_alpha)?,
    );
    root.insert(
        String::from("bootstrap_ci_confidence_level"),
        json_num_f64(confidence_level)?,
    );

    let mut r_map = BTreeMap::new();

    // Row 1
    let mut r1_j = BTreeMap::new();
    r1_j.insert(
        String::from("legacy_calendar_status"),
        legacy_calendar_status_to_json(&scorecard.row1_spot_btc.legacy_calendar_status),
    );
    r1_j.insert(
        String::from("v2_spot_btc_close_usd"),
        series_eval_to_json(&scorecard.row1_spot_btc.v2_spot_btc_close_usd)?,
    );
    r_map.insert(String::from("row1_spot_btc"), WireJsonValue::Object(r1_j));

    // Row 2
    let mut r2_j = BTreeMap::new();
    r2_j.insert(
        String::from("legacy_calendar_status"),
        legacy_calendar_status_to_json(
            &scorecard
                .row2_hashrate_and_difficulty
                .legacy_calendar_status,
        ),
    );
    r2_j.insert(
        String::from("v2_daily_active_hashrate_ehs"),
        series_eval_to_json(
            &scorecard
                .row2_hashrate_and_difficulty
                .v2_daily_active_hashrate_ehs,
        )?,
    );
    r2_j.insert(
        String::from("v2_daily_difficulty_close"),
        series_eval_to_json(
            &scorecard
                .row2_hashrate_and_difficulty
                .v2_daily_difficulty_close,
        )?,
    );
    r2_j.insert(
        String::from("v2_epoch_retarget_difficulty"),
        series_eval_to_json(
            &scorecard
                .row2_hashrate_and_difficulty
                .v2_epoch_retarget_difficulty,
        )?,
    );
    let mut op_ehs = BTreeMap::new();
    match &scorecard
        .row2_hashrate_and_difficulty
        .listed_miner_operational_ehs
    {
        QuarterlyCohortUnmappedDisclosureStatus::UnavailableInReleasedPrimaryDisclosures {
            eligible_filings_checked,
        } => {
            op_ehs.insert(
                String::from("status"),
                json_str("unavailable_in_released_primary_disclosures"),
            );
            op_ehs.insert(
                String::from("eligible_filings_checked"),
                json_u64(*eligible_filings_checked as u64),
            );
        }
        QuarterlyCohortUnmappedDisclosureStatus::DisclosedInQuarterlyFilingsUnmappedToAggregatedCohorts {
            eligible_filings_checked,
            disclosed_filings_count,
        } => {
            op_ehs.insert(
                String::from("status"),
                json_str("disclosed_unmapped_to_aggregated_cohorts"),
            );
            op_ehs.insert(
                String::from("eligible_filings_checked"),
                json_u64(*eligible_filings_checked as u64),
            );
            op_ehs.insert(
                String::from("disclosed_filings_count"),
                json_u64(*disclosed_filings_count as u64),
            );
        }
    }
    r2_j.insert(
        String::from("listed_miner_operational_ehs"),
        WireJsonValue::Object(op_ehs),
    );
    r_map.insert(
        String::from("row2_hashrate_and_difficulty"),
        WireJsonValue::Object(r2_j),
    );

    // Row 3
    let mut r3_j = BTreeMap::new();
    r3_j.insert(
        String::from("legacy_calendar_status"),
        legacy_calendar_status_to_json(&r3.legacy_calendar_status),
    );
    r3_j.insert(
        String::from("first_post_cutoff_epoch_index"),
        json_u64(u64::from(r3.first_post_cutoff_epoch_index)),
    );
    r3_j.insert(
        String::from("last_completed_epoch_index"),
        json_u64(u64::from(r3.last_completed_epoch_index)),
    );
    r3_j.insert(
        String::from("uncompleted_tail_epoch_censored"),
        json_bool(r3.uncompleted_tail_epoch_censored),
    );
    r3_j.insert(
        String::from("simulated_extra_epochs_beyond_cutoff"),
        json_u64(r3.simulated_extra_epochs_beyond_cutoff as u64),
    );
    r3_j.insert(
        String::from("unreached_realized_epochs_within_cutoff"),
        json_u64(r3.unreached_realized_epochs_within_cutoff as u64),
    );
    r3_j.insert(
        String::from("min_completion_fraction_across_scored_epochs"),
        json_num_f64(r3.min_completion_fraction_across_scored_epochs)?,
    );
    r3_j.insert(
        String::from("v2_epoch_duration_seconds"),
        series_eval_to_json(&r3.v2_epoch_duration_seconds)?,
    );
    r_map.insert(
        String::from("row3_epoch_duration"),
        WireJsonValue::Object(r3_j),
    );

    // Row 4
    let mut r4_j = BTreeMap::new();
    r4_j.insert(
        String::from("legacy_calendar_status"),
        legacy_calendar_status_to_json(&scorecard.row4_fee_and_feerate.legacy_calendar_status),
    );
    r4_j.insert(
        String::from("v2_inscription_fee_share"),
        series_eval_to_json(&scorecard.row4_fee_and_feerate.v2_inscription_fee_share)?,
    );
    r4_j.insert(
        String::from("v2_clearing_fee_sat_per_vb"),
        series_eval_to_json(&scorecard.row4_fee_and_feerate.v2_clearing_fee_sat_per_vb)?,
    );
    r_map.insert(
        String::from("row4_fee_and_feerate"),
        WireJsonValue::Object(r4_j),
    );

    // Row 5
    let mut r5_j = BTreeMap::new();
    r5_j.insert(
        String::from("legacy_calendar_status"),
        legacy_calendar_status_to_json(&r5.legacy_calendar_status),
    );
    r5_j.insert(
        String::from("v2_equity_spread_log_return"),
        series_eval_to_json(&r5.v2_equity_spread_log_return)?,
    );
    r5_j.insert(
        String::from("v2_equity_spread_bootstrap_ci"),
        forecast_bs_ci_to_json(&r5.v2_equity_spread_bootstrap_ci, confidence_level)?,
    );
    r_map.insert(
        String::from("row5_ai_equity_spread"),
        WireJsonValue::Object(r5_j),
    );

    // Row 6
    let mut r6_j = BTreeMap::new();
    r6_j.insert(
        String::from("legacy_calendar_status"),
        legacy_calendar_status_to_json(&scorecard.row6_spot_etf_redemption.legacy_calendar_status),
    );
    r6_j.insert(
        String::from("v2_positive_part_redemption_btc"),
        series_eval_to_json(
            &scorecard
                .row6_spot_etf_redemption
                .v2_positive_part_redemption_btc,
        )?,
    );
    r6_j.insert(
        String::from("v2_signed_net_outflow_btc"),
        series_eval_to_json(&scorecard.row6_spot_etf_redemption.v2_signed_net_outflow_btc)?,
    );
    r_map.insert(
        String::from("row6_spot_etf_redemption"),
        WireJsonValue::Object(r6_j),
    );

    // Row 7
    let mut r7_j = BTreeMap::new();
    r7_j.insert(
        String::from("legacy_calendar_status"),
        legacy_calendar_status_to_json(&r7.legacy_calendar_status),
    );
    r7_j.insert(
        String::from("open_cme_sessions"),
        json_u64(r7.open_cme_sessions as u64),
    );
    r7_j.insert(
        String::from("unarchived_expiry_roll_sessions"),
        json_u64(r7.unarchived_expiry_roll_sessions as u64),
    );
    r7_j.insert(
        String::from("v2_cme_annualized_basis_pct"),
        series_eval_to_json(&r7.v2_cme_annualized_basis_pct)?,
    );
    let mut daily_bu = BTreeMap::new();
    match &r7.daily_basis_unwind_disclosure {
        DisclosureScoringStatus::Scored(count) => {
            daily_bu.insert(String::from("status"), json_str("scored"));
            daily_bu.insert(String::from("count"), json_u64(*count as u64));
        }
        DisclosureScoringStatus::UnavailableInPrimaryDisclosures {
            checked_records,
            detail,
        } => {
            daily_bu.insert(
                String::from("status"),
                json_str("unavailable_in_primary_disclosures"),
            );
            daily_bu.insert(
                String::from("checked_records"),
                json_u64(*checked_records as u64),
            );
            daily_bu.insert(String::from("detail"), json_str(detail.clone()));
        }
    }
    r7_j.insert(
        String::from("daily_basis_unwind_disclosure"),
        WireJsonValue::Object(daily_bu),
    );
    let mut cftc_j = BTreeMap::new();
    cftc_j.insert(
        String::from("interval_count"),
        json_u64(cftc.interval_count as u64),
    );
    cftc_j.insert(
        String::from("first_interval"),
        match &cftc.first_interval {
            Some((a, b)) => WireJsonValue::Array(vec![json_str(a.clone()), json_str(b.clone())]),
            None => WireJsonValue::Null,
        },
    );
    cftc_j.insert(
        String::from("last_interval"),
        match &cftc.last_interval {
            Some((a, b)) => WireJsonValue::Array(vec![json_str(a.clone()), json_str(b.clone())]),
            None => WireJsonValue::Null,
        },
    );
    cftc_j.insert(
        String::from("uniform_contiguous_cadence"),
        json_bool(cftc.uniform_contiguous_cadence),
    );
    cftc_j.insert(
        String::from("uniform_span_days"),
        json_opt_i64(cftc.uniform_span_days),
    );
    for (k, tgt) in [
        ("positive_part_unwind", &cftc.positive_part_unwind),
        ("signed_net_outflow", &cftc.signed_net_outflow),
    ] {
        let mut tj = BTreeMap::new();
        tj.insert(
            String::from("point_rmse_btc"),
            json_num_f64(tgt.point_rmse_btc)?,
        );
        tj.insert(
            String::from("mean_signed_difference_btc"),
            json_num_f64(tgt.mean_signed_difference_btc)?,
        );
        tj.insert(
            String::from("spearman_rank_agreement"),
            json_opt_f64(tgt.spearman_rank_agreement)?,
        );
        tj.insert(
            String::from("newey_west_mse_se"),
            json_opt_f64(tgt.newey_west_mse_se)?,
        );
        tj.insert(
            String::from("stationary_bootstrap_mse_se"),
            json_opt_f64(tgt.stationary_bootstrap_mse_se)?,
        );
        cftc_j.insert(String::from(k), WireJsonValue::Object(tj));
    }
    r7_j.insert(
        String::from("cftc_interval_unwind"),
        WireJsonValue::Object(cftc_j),
    );
    r_map.insert(
        String::from("row7_cme_basis_and_unwind"),
        WireJsonValue::Object(r7_j),
    );

    // Row 8
    let mut r8_j = BTreeMap::new();
    r8_j.insert(
        String::from("legacy_calendar_status"),
        legacy_calendar_status_to_json(&r8.legacy_calendar_status),
    );
    let mut mnav_arr = Vec::with_capacity(r8.daily_gross_mnav.len());
    for ent in &r8.daily_gross_mnav {
        let mut em = BTreeMap::new();
        em.insert(String::from("entity_id"), json_str(ent.entity_id.clone()));
        em.insert(
            String::from("gross_mnav"),
            series_eval_to_json(&ent.gross_mnav)?,
        );
        mnav_arr.push(WireJsonValue::Object(em));
    }
    r8_j.insert(
        String::from("daily_gross_mnav"),
        WireJsonValue::Array(mnav_arr),
    );
    let mut daily_sales_j = BTreeMap::new();
    match &r8.daily_btc_sales_disclosure {
        DailyDisclosureEvaluation::Scored {
            evaluated_pairs,
            scores,
        } => {
            daily_sales_j.insert(String::from("status"), json_str("scored"));
            daily_sales_j.insert(
                String::from("evaluated_pairs"),
                json_u64(*evaluated_pairs as u64),
            );
            daily_sales_j.insert(String::from("scores"), scores_to_json(scores)?);
        }
        DailyDisclosureEvaluation::UnavailableInReleasedPrimaryDisclosures {
            eligible_records_checked,
        } => {
            daily_sales_j.insert(
                String::from("status"),
                json_str("unavailable_in_released_primary_disclosures"),
            );
            daily_sales_j.insert(
                String::from("eligible_records_checked"),
                json_u64(*eligible_records_checked as u64),
            );
        }
    }
    r8_j.insert(
        String::from("daily_btc_sales_disclosure"),
        WireJsonValue::Object(daily_sales_j),
    );
    let mut f8k_j = BTreeMap::new();
    match &r8.form_8k_sale_windows {
        DisclosureScoringStatus::Scored(eval) => {
            f8k_j.insert(String::from("status"), json_str("scored"));
            f8k_j.insert(String::from("evaluation"), series_eval_to_json(eval)?);
        }
        DisclosureScoringStatus::UnavailableInPrimaryDisclosures {
            checked_records,
            detail,
        } => {
            f8k_j.insert(
                String::from("status"),
                json_str("unavailable_in_primary_disclosures"),
            );
            f8k_j.insert(
                String::from("checked_records"),
                json_u64(*checked_records as u64),
            );
            f8k_j.insert(String::from("detail"), json_str(detail.clone()));
        }
    }
    r8_j.insert(
        String::from("form_8k_sale_windows"),
        WireJsonValue::Object(f8k_j),
    );
    r_map.insert(
        String::from("row8_corporate_treasury"),
        WireJsonValue::Object(r8_j),
    );

    // Row 9
    let r9_full = &scorecard.row9_binned_difficulty_curve;
    let mut r9_obj = BTreeMap::new();
    r9_obj.insert(
        String::from("realized_sample_count"),
        json_u64(r9_full.realized_sample_count as u64),
    );
    r9_obj.insert(
        String::from("realized_populated_bin_indices"),
        WireJsonValue::Array(
            r9_full
                .realized_populated_bin_indices
                .iter()
                .map(|i| json_u64(*i as u64))
                .collect(),
        ),
    );
    r9_obj.insert(
        String::from("realized_curve"),
        binned_curve_to_json(&r9_full.realized_curve)?,
    );
    r9_obj.insert(
        String::from("legacy_v1_vs_realized"),
        matched_curve_to_json(&r9_full.legacy_v1_vs_realized)?,
    );
    r9_obj.insert(
        String::from("v2_hindcast_vs_realized"),
        matched_curve_to_json(&r9_full.v2_hindcast_vs_realized)?,
    );
    let mut r9_3w = BTreeMap::new();
    r9_3w.insert(
        String::from("joint_bin_count"),
        json_u64(r9.joint_bin_indices.len() as u64),
    );
    r9_3w.insert(
        String::from("joint_populated_bin_indices"),
        WireJsonValue::Array(
            r9.joint_bin_indices
                .iter()
                .map(|i| json_u64(*i as u64))
                .collect(),
        ),
    );
    r9_3w.insert(
        String::from("legacy_equal_bin_rmse"),
        json_num_f64(r9.legacy_equal_bin_rmse)?,
    );
    r9_3w.insert(
        String::from("v2_equal_bin_rmse"),
        json_num_f64(r9.v2_equal_bin_rmse)?,
    );
    r9_3w.insert(
        String::from("equal_bin_rmse_diff_v2_minus_legacy"),
        json_num_f64(r9.equal_bin_rmse_diff_v2_minus_legacy)?,
    );
    r9_3w.insert(
        String::from("legacy_realized_weighted_rmse"),
        json_num_f64(r9.legacy_realized_weighted_rmse)?,
    );
    r9_3w.insert(
        String::from("v2_realized_weighted_rmse"),
        json_num_f64(r9.v2_realized_weighted_rmse)?,
    );
    r9_3w.insert(
        String::from("realized_weighted_rmse_diff_v2_minus_legacy"),
        json_num_f64(r9.realized_weighted_rmse_diff_v2_minus_legacy)?,
    );
    r9_3w.insert(
        String::from("legacy_spearman_rank_agreement"),
        json_opt_f64(r9.legacy_spearman_rank_agreement)?,
    );
    r9_3w.insert(
        String::from("v2_spearman_rank_agreement"),
        json_opt_f64(r9.v2_spearman_rank_agreement)?,
    );
    r9_obj.insert(
        String::from("three_way_comparison"),
        WireJsonValue::Object(r9_3w),
    );
    r_map.insert(
        String::from("row9_binned_difficulty_curve"),
        WireJsonValue::Object(r9_obj),
    );

    // Row 10
    let mut r10_j = BTreeMap::new();
    let mut mc_arr = Vec::with_capacity(r10.miner_curve_contrasts.len());
    for mc in &r10.miner_curve_contrasts {
        let mut mm = BTreeMap::new();
        mm.insert(
            String::from("miner"),
            json_str(legacy_miner_ticker(mc.miner)),
        );
        mm.insert(
            String::from("cohort_index"),
            json_u64(mc.cohort_index as u64),
        );
        mm.insert(String::from("cohort_id"), json_str(mc.cohort_id.clone()));
        mm.insert(
            String::from("permanent_insolvency_vs_legacy"),
            matched_curve_to_json(&mc.permanent_insolvency_vs_legacy)?,
        );
        mm.insert(
            String::from("inactive_hashrate_fraction_vs_legacy"),
            matched_curve_to_json(&mc.inactive_hashrate_fraction_vs_legacy)?,
        );
        mc_arr.push(WireJsonValue::Object(mm));
    }
    r10_j.insert(
        String::from("miner_curve_contrasts"),
        WireJsonValue::Array(mc_arr),
    );
    let mut pe_arr = Vec::with_capacity(r10.period_evaluations.len());
    for pe in &r10.period_evaluations {
        pe_arr.push(period_eval_to_json(pe)?);
    }
    r10_j.insert(
        String::from("period_evaluations"),
        WireJsonValue::Array(pe_arr),
    );
    r_map.insert(
        String::from("row10_miner_capitulation"),
        WireJsonValue::Object(r10_j),
    );

    // Row 11
    let mut r11_j = BTreeMap::new();
    r11_j.insert(
        String::from("bootstrap_confidence_level"),
        json_num_f64(bootstrap_confidence_level)?,
    );
    r11_j.insert(
        String::from("binomial_confidence_level"),
        json_num_f64(binomial_confidence_level)?,
    );
    r11_j.insert(
        String::from("legacy_calendar_status"),
        legacy_calendar_status_to_json(&r11.legacy_calendar_status),
    );
    r11_j.insert(
        String::from("full_window_daily"),
        concentration_window_to_json(&r11.full_window_daily, confidence_level)?,
    );
    r11_j.insert(
        String::from("focus_window_daily"),
        concentration_window_to_json(&r11.focus_window_daily, confidence_level)?,
    );
    r11_j.insert(
        String::from("empirical_focus_perturbation_match"),
        concentration_match_to_json(&r11.empirical_focus_perturbation_match)?,
    );
    r11_j.insert(
        String::from("v2_initial_perturbation_match"),
        concentration_match_to_json(&r11.v2_initial_perturbation_match)?,
    );
    let mut bip_arr = Vec::with_capacity(r11.bip110_windows.len());
    for w in &r11.bip110_windows {
        let mut bm = BTreeMap::new();
        bm.insert(
            String::from("epoch_index"),
            json_u64(u64::from(w.epoch_index)),
        );
        bm.insert(
            String::from("start_height"),
            json_u64(u64::from(w.start_height)),
        );
        bm.insert(
            String::from("end_height"),
            json_u64(u64::from(w.end_height)),
        );
        bm.insert(
            String::from("completion_date_utc"),
            json_str(w.completion_date_utc.clone()),
        );
        bm.insert(
            String::from("deployment_state"),
            json_str(w.deployment_state.as_dataset_str()),
        );
        bm.insert(
            String::from("chain_valid_under_bip110"),
            json_bool(w.chain_valid_under_bip110),
        );
        bm.insert(
            String::from("signaling_blocks"),
            json_u64(u64::from(w.signaling_blocks)),
        );
        bm.insert(
            String::from("period_blocks"),
            json_u64(u64::from(w.period_blocks)),
        );
        bm.insert(
            String::from("signaling_share"),
            json_num_f64(w.signaling_share)?,
        );
        bm.insert(
            String::from("clopper_pearson_confidence_level"),
            json_num_f64(binomial_confidence_level)?,
        );
        bm.insert(
            String::from("clopper_pearson_lower"),
            json_num_f64(w.clopper_pearson_lower)?,
        );
        bm.insert(
            String::from("clopper_pearson_upper"),
            json_num_f64(w.clopper_pearson_upper)?,
        );
        bm.insert(
            String::from("legacy_v1_signaling_share"),
            json_opt_f64(w.legacy_v1_signaling_share)?,
        );
        bm.insert(
            String::from("v2_window_signaling_share_mean"),
            json_num_f64(w.v2_window_signaling_share.point_mean)?,
        );
        let mut ens = BTreeMap::new();
        ens.insert(
            String::from("sample_count"),
            json_u64(w.v2_window_signaling_share.sample_count as u64),
        );
        ens.insert(
            String::from("mean"),
            json_num_f64(w.v2_window_signaling_share.point_mean)?,
        );
        ens.insert(
            String::from("q05"),
            json_num_f64(w.v2_window_signaling_share.quantiles[0])?,
        );
        ens.insert(
            String::from("q50"),
            json_num_f64(w.v2_window_signaling_share.quantiles[1])?,
        );
        ens.insert(
            String::from("q95"),
            json_num_f64(w.v2_window_signaling_share.quantiles[2])?,
        );
        bm.insert(
            String::from("v2_window_signaling_share"),
            WireJsonValue::Object(ens),
        );
        bip_arr.push(WireJsonValue::Object(bm));
    }
    r11_j.insert(
        String::from("bip110_windows"),
        WireJsonValue::Array(bip_arr),
    );
    r11_j.insert(
        String::from("bip110_window_scores"),
        scores_to_json(&r11.bip110_window_scores)?,
    );
    r11_j.insert(
        String::from("focus_window_v2_signaling_bootstrap_se"),
        json_num_f64(r11.focus_window_v2_signaling_bootstrap_se)?,
    );
    r11_j.insert(
        String::from("full_window_v2_signaling_bootstrap_ci"),
        ci_to_json(r11.full_window_v2_signaling_bootstrap_ci)?,
    );
    r11_j.insert(
        String::from("focus_window_v2_signaling_bootstrap_ci"),
        ci_to_json(r11.focus_window_v2_signaling_bootstrap_ci)?,
    );
    r_map.insert(
        String::from("row11_pool_concentration_and_bip110"),
        WireJsonValue::Object(r11_j),
    );

    // Row 12
    let mut r12_j = BTreeMap::new();
    r12_j.insert(
        String::from("exit_cascade_window_days"),
        json_u64(exit_cascade_window_days as u64),
    );
    r12_j.insert(
        String::from("complete_window_count"),
        json_u64(r12.complete_window_count as u64),
    );
    r12_j.insert(
        String::from("omitted_trailing_remainder_days"),
        json_u64(r12.omitted_trailing_remainder_days as u64),
    );
    r12_j.insert(
        String::from("v2_combined_exit_vs_legacy"),
        matched_exit_cascade_to_json(&r12.v2_combined_exit_vs_legacy)?,
    );
    r12_j.insert(
        String::from("v2_etf_redemption_vs_legacy"),
        matched_exit_cascade_to_json(&r12.v2_etf_redemption_vs_legacy)?,
    );
    r12_j.insert(
        String::from("realized_positive_etf_vs_legacy"),
        matched_exit_cascade_to_json(&r12.realized_positive_etf_vs_legacy)?,
    );
    r12_j.insert(
        String::from("realized_signed_etf_vs_legacy"),
        matched_exit_cascade_to_json(&r12.realized_signed_etf_vs_legacy)?,
    );
    let mut etf_emp = BTreeMap::new();
    etf_emp.insert(
        String::from("contrast_kind"),
        json_str("etf_only_modeled_vs_realized_positive"),
    );
    etf_emp.insert(
        String::from("scores"),
        scores_to_json(&r12.v2_etf_vs_realized_positive_scores)?,
    );
    etf_emp.insert(
        String::from("monthly_spearman"),
        json_opt_f64(r12.v2_etf_vs_realized_positive_monthly_spearman)?,
    );
    etf_emp.insert(
        String::from("cumulative_spearman"),
        json_opt_f64(r12.v2_etf_vs_realized_positive_cumulative_spearman)?,
    );
    r12_j.insert(
        String::from("v2_etf_only_vs_realized_positive"),
        WireJsonValue::Object(etf_emp),
    );
    let mut comb_emp = BTreeMap::new();
    comb_emp.insert(
        String::from("contrast_kind"),
        json_str("combined_etf_plus_basis_modeled_vs_realized_positive"),
    );
    comb_emp.insert(
        String::from("scores"),
        scores_to_json(&r12.v2_combined_vs_realized_positive_scores)?,
    );
    comb_emp.insert(
        String::from("monthly_spearman"),
        json_opt_f64(r12.v2_combined_vs_realized_positive_monthly_spearman)?,
    );
    comb_emp.insert(
        String::from("cumulative_spearman"),
        json_opt_f64(r12.v2_combined_vs_realized_positive_cumulative_spearman)?,
    );
    r12_j.insert(
        String::from("v2_combined_etf_and_basis_vs_realized_positive"),
        WireJsonValue::Object(comb_emp),
    );
    r_map.insert(
        String::from("row12_compliance_exit_cascade"),
        WireJsonValue::Object(r12_j),
    );

    root.insert(String::from("rows"), WireJsonValue::Object(r_map));
    Ok((serialize_pretty_json(&WireJsonValue::Object(root))?, csv))
}

fn period_eval_to_json(pe: &Row10PeriodFilingEvaluation) -> Result<WireJsonValue, CliError> {
    let mut pm = BTreeMap::new();
    pm.insert(
        String::from("period_end_date_utc"),
        json_str(pe.period_end_date_utc.clone()),
    );
    pm.insert(String::from("mark_btc_usd"), json_num_f64(pe.mark_btc_usd)?);
    pm.insert(
        String::from("mark_bin_index"),
        json_u64(pe.mark_bin_index as u64),
    );
    pm.insert(
        String::from("legacy_v1_at_mark"),
        mark_status_to_json(&pe.legacy_v1_at_mark)?,
    );
    pm.insert(
        String::from("v2_insolvency_curve_at_mark"),
        mark_status_to_json(&pe.v2_insolvency_curve_at_mark)?,
    );
    pm.insert(
        String::from("v2_inactive_curve_at_mark"),
        mark_status_to_json(&pe.v2_inactive_curve_at_mark)?,
    );
    pm.insert(
        String::from("v2_date_matched_insolvency"),
        filing_contrast_to_json(&pe.v2_date_matched_insolvency)?,
    );
    pm.insert(
        String::from("v2_date_matched_inactive_fraction"),
        filing_contrast_to_json(&pe.v2_date_matched_inactive_fraction)?,
    );
    Ok(WireJsonValue::Object(pm))
}

fn build_ablation_artifacts(
    ablation: &MatchedStreamAblationReport,
) -> Result<(String, String, String), CliError> {
    let mut csv = String::from(
        "record_type,estimand,engine,engine_b,all_disabled_mean,all_enabled_mean,total_coupling_effect_mean,total_coupling_effect_se,non_additivity_gap_loo,non_additivity_gap_add_one,loo_mean,loo_se,add_one_mean,add_one_se,shapley_mean,shapley_se,shapley_efficiency_residual,pair_ablated_mean,joint_removal_effect_mean,joint_removal_effect_se,top_coalition_interaction_mean,top_coalition_interaction_se,shapley_interaction_mean,shapley_interaction_se,bottom_coalition_interaction_mean\r\n",
    );
    let mut analyses_json = Vec::with_capacity(ablation.analyses.len());
    for a in &ablation.analyses {
        let est_name = estimand_slug(a.estimand);
        let mut am = BTreeMap::new();
        am.insert(String::from("estimand"), json_str(est_name));
        am.insert(
            String::from("all_disabled_mean"),
            json_num_f64(a.all_disabled_mean)?,
        );
        am.insert(
            String::from("all_enabled_mean"),
            json_num_f64(a.all_enabled_mean)?,
        );
        am.insert(
            String::from("total_coupling_effect_mean"),
            json_num_f64(a.total_coupling_effect_mean)?,
        );
        am.insert(
            String::from("total_coupling_effect_se"),
            json_opt_f64(a.total_coupling_effect_se)?,
        );
        am.insert(
            String::from("non_additivity_gap_loo"),
            json_num_f64(a.non_additivity_gap_loo)?,
        );
        am.insert(
            String::from("non_additivity_gap_add_one"),
            json_opt_f64(a.non_additivity_gap_add_one)?,
        );
        am.insert(
            String::from("shapley_efficiency_residual"),
            json_opt_f64(a.shapley_efficiency_residual)?,
        );

        let mut eng_arr = Vec::with_capacity(AblationEngineId::ALL.len());
        for eng in AblationEngineId::ALL {
            let loo = a.leave_one_out.iter().find(|x| x.engine == eng);
            let add_one = a
                .add_one_in
                .as_ref()
                .and_then(|v| v.iter().find(|x| x.engine == eng));
            let sh = a
                .shapley_effects
                .as_ref()
                .and_then(|v| v.iter().find(|x| x.engine == eng));
            let mut em = BTreeMap::new();
            em.insert(String::from("engine"), json_str(engine_slug(eng)));
            em.insert(
                String::from("loo_mean"),
                json_opt_f64(loo.map(|x| x.marginal_contribution_mean))?,
            );
            em.insert(
                String::from("loo_se"),
                json_opt_f64(loo.and_then(|x| x.marginal_contribution_se))?,
            );
            em.insert(
                String::from("add_one_mean"),
                json_opt_f64(add_one.map(|x| x.marginal_contribution_mean))?,
            );
            em.insert(
                String::from("add_one_se"),
                json_opt_f64(add_one.and_then(|x| x.marginal_contribution_se))?,
            );
            em.insert(
                String::from("shapley_mean"),
                json_opt_f64(sh.map(|x| x.shapley_mean))?,
            );
            em.insert(
                String::from("shapley_se"),
                json_opt_f64(sh.and_then(|x| x.shapley_se))?,
            );
            eng_arr.push(WireJsonValue::Object(em));

            csv.push_str(&format!(
                "main_effect,{},{},,{},{},{},{},{},{},{},{},{},{},{},{},{},,,,,,,,\r\n",
                est_name,
                engine_slug(eng),
                fmt_csv_f64(a.all_disabled_mean)?,
                fmt_csv_f64(a.all_enabled_mean)?,
                fmt_csv_f64(a.total_coupling_effect_mean)?,
                fmt_csv_opt_f64(a.total_coupling_effect_se)?,
                fmt_csv_f64(a.non_additivity_gap_loo)?,
                fmt_csv_opt_f64(a.non_additivity_gap_add_one)?,
                fmt_csv_opt_f64(loo.map(|x| x.marginal_contribution_mean))?,
                fmt_csv_opt_f64(loo.and_then(|x| x.marginal_contribution_se))?,
                fmt_csv_opt_f64(add_one.map(|x| x.marginal_contribution_mean))?,
                fmt_csv_opt_f64(add_one.and_then(|x| x.marginal_contribution_se))?,
                fmt_csv_opt_f64(sh.map(|x| x.shapley_mean))?,
                fmt_csv_opt_f64(sh.and_then(|x| x.shapley_se))?,
                fmt_csv_opt_f64(a.shapley_efficiency_residual)?,
            ));
        }
        am.insert(String::from("engines"), WireJsonValue::Array(eng_arr));

        let mut pair_arr = Vec::with_capacity(a.pairwise_leave_two_out.len());
        let mut sh_pair_arr = Vec::new();
        for p in &a.pairwise_leave_two_out {
            let sh_int: Option<&ShapleyPairwiseInteraction> =
                a.shapley_interactions.as_ref().and_then(|v| {
                    v.iter()
                        .find(|s| s.engine_a == p.engine_a && s.engine_b == p.engine_b)
                });
            pair_arr.push(pairwise_lto_to_json(p)?);
            csv.push_str(&format!(
                "pairwise_interaction,{},{},{},{},{},{},{},{},{},,,,,,,,{},{},{},{},{},{},{},{}\r\n",
                est_name,
                engine_slug(p.engine_a),
                engine_slug(p.engine_b),
                fmt_csv_f64(a.all_disabled_mean)?,
                fmt_csv_f64(a.all_enabled_mean)?,
                fmt_csv_f64(a.total_coupling_effect_mean)?,
                fmt_csv_opt_f64(a.total_coupling_effect_se)?,
                fmt_csv_f64(a.non_additivity_gap_loo)?,
                fmt_csv_opt_f64(a.non_additivity_gap_add_one)?,
                fmt_csv_f64(p.ablated_mean)?,
                fmt_csv_f64(p.joint_removal_effect_mean)?,
                fmt_csv_opt_f64(p.joint_removal_effect_se)?,
                fmt_csv_f64(p.top_coalition_interaction_mean)?,
                fmt_csv_opt_f64(p.top_coalition_interaction_se)?,
                fmt_csv_opt_f64(sh_int.map(|s| s.interaction_mean))?,
                fmt_csv_opt_f64(sh_int.and_then(|s| s.interaction_se))?,
                fmt_csv_opt_f64(sh_int.map(|s| s.bottom_coalition_interaction_mean))?,
            ));
        }
        if let Some(sh_ints) = &a.shapley_interactions {
            for s in sh_ints {
                sh_pair_arr.push(shapley_pair_to_json(s)?);
            }
        }
        am.insert(
            String::from("pairwise_leave_two_out"),
            WireJsonValue::Array(pair_arr),
        );
        am.insert(
            String::from("shapley_interactions"),
            match &a.shapley_interactions {
                Some(_) => WireJsonValue::Array(sh_pair_arr),
                None => WireJsonValue::Null,
            },
        );
        am.insert(
            String::from("interaction_summary"),
            build_interaction_summary(
                &a.pairwise_leave_two_out,
                a.shapley_interactions.as_deref(),
            )?,
        );
        analyses_json.push(WireJsonValue::Object(am));
    }

    let mut coalitions_json = Vec::with_capacity(ablation.coalitions.len());
    for c in &ablation.coalitions {
        let mut cm = BTreeMap::new();
        cm.insert(
            String::from("coalition_mask"),
            json_u64(u64::from(c.mask.bits())),
        );
        cm.insert(
            String::from("coalition_slug"),
            json_str(c.canonical_slug.clone()),
        );
        cm.insert(
            String::from("enabled_count"),
            json_u64(u64::from(c.enabled_count)),
        );
        for eng in AblationEngineId::ALL {
            cm.insert(
                String::from(engine_slug(eng)),
                WireJsonValue::Bool(c.mask.contains(eng)),
            );
        }
        let mut est_means = BTreeMap::new();
        for es in &c.estimands {
            est_means.insert(
                String::from(estimand_slug(es.estimand)),
                json_num_f64(es.point_mean)?,
            );
        }
        cm.insert(
            String::from("estimand_means"),
            WireJsonValue::Object(est_means),
        );
        coalitions_json.push(WireJsonValue::Object(cm));
    }

    let mut root = BTreeMap::new();
    root.insert(
        String::from("report_sha256"),
        json_str(ablation.seal_sha256()),
    );
    root.insert(
        String::from("design_mode"),
        json_str(design_mode_slug(ablation.design_mode)),
    );
    root.insert(
        String::from("effective_config_sha256"),
        json_str(ablation.effective_config_sha256.clone()),
    );
    root.insert(
        String::from("effective_policy_sha256"),
        json_str(ablation.effective_policy_sha256.clone()),
    );
    root.insert(
        String::from("effective_boundary_policy_sha256"),
        json_opt_str(ablation.effective_boundary_policy_sha256.as_deref()),
    );
    root.insert(
        String::from("paths_executed"),
        json_u64(u64::from(ablation.paths_executed)),
    );
    root.insert(
        String::from("steps_per_path"),
        json_u64(ablation.steps_per_path),
    );
    root.insert(
        String::from("coalitions_executed"),
        json_u64(ablation.coalitions_executed as u64),
    );
    root.insert(
        String::from("coalitions"),
        WireJsonValue::Array(coalitions_json),
    );
    root.insert(
        String::from("analyses"),
        WireJsonValue::Array(analyses_json),
    );
    let report = WireJsonValue::Object(root);
    let coalitions = render_engine_ablation_coalitions_csv_from_json(&report)?;
    Ok((serialize_pretty_json(&report)?, csv, coalitions))
}

/// Renders all executed coalition means across the nine [`AblationEstimand`] outcomes as a
/// deterministic RFC 4180 CSV table from a parsed `engine-ablation-shapley.json` document.
///
/// # Errors
///
/// Returns [`CliError`] if the JSON structure is malformed or contains non-finite numbers.
pub fn render_engine_ablation_coalitions_csv_from_json(
    ablation_json: &WireJsonValue,
) -> Result<String, CliError> {
    let obj = ablation_json
        .as_object()
        .map_err(|_| bt_err("ablation JSON root must be an object"))?;
    let paths = match obj.get("paths_executed") {
        Some(WireJsonValue::Number(WireJsonNumber::UnsignedInt(n))) => *n,
        _ => return Err(bt_err("ablation JSON missing `paths_executed`")),
    };
    let steps = match obj.get("steps_per_path") {
        Some(WireJsonValue::Number(WireJsonNumber::UnsignedInt(n))) => *n,
        _ => return Err(bt_err("ablation JSON missing `steps_per_path`")),
    };
    let coalitions = obj
        .get("coalitions")
        .and_then(|v| v.as_array().ok())
        .ok_or_else(|| bt_err("ablation JSON missing `coalitions` array"))?;

    let mut csv = String::from(
        "coalition_mask,coalition_slug,enabled_count,e1_discrete_daa,e2_ai_equity_beta,e3_cohort_pool_routing,e4_elastic_fee_eviction,e5_depth_and_corporate_gate,paths_executed,steps_per_path,hashrate_survival_exceedance,min_active_hashrate_fraction,peak_epoch_duration_seconds,max_log_price_drawdown,terminal_log_btc_price,total_fee_revenue_btc,permanently_insolvent_cohort_fraction,corporate_equity_wipeout_rate,peak_entity_hhi_lb\r\n",
    );
    for entry in coalitions {
        let c = entry
            .as_object()
            .map_err(|_| bt_err("coalition entry must be an object"))?;
        let mask = match c.get("coalition_mask") {
            Some(WireJsonValue::Number(WireJsonNumber::UnsignedInt(n))) => *n,
            _ => return Err(bt_err("coalition missing `coalition_mask`")),
        };
        let slug = c
            .get("coalition_slug")
            .and_then(|v| v.as_str().ok())
            .ok_or_else(|| bt_err("coalition missing `coalition_slug`"))?;
        let enabled = match c.get("enabled_count") {
            Some(WireJsonValue::Number(WireJsonNumber::UnsignedInt(n))) => *n,
            _ => return Err(bt_err("coalition missing `enabled_count`")),
        };
        let mut line = format!("{mask},{slug},{enabled}");
        for eng in AblationEngineId::ALL {
            let b = c
                .get(engine_slug(eng))
                .and_then(|v| v.as_bool().ok())
                .ok_or_else(|| bt_err("coalition missing engine boolean"))?;
            line.push(',');
            line.push(if b { '1' } else { '0' });
        }
        line.push_str(&format!(",{paths},{steps}"));
        let means = c
            .get("estimand_means")
            .and_then(|v| v.as_object().ok())
            .ok_or_else(|| bt_err("coalition missing `estimand_means`"))?;
        for est in AblationEstimand::ALL {
            let val = means
                .get(estimand_slug(est))
                .and_then(|v| v.as_f64_finite().ok())
                .ok_or_else(|| bt_err("coalition missing estimand mean"))?;
            line.push(',');
            line.push_str(&fmt_csv_f64(val)?);
        }
        line.push_str("\r\n");
        csv.push_str(&line);
    }
    Ok(csv)
}

fn pairwise_lto_to_json(p: &PairwiseLeaveTwoOutEffect) -> Result<WireJsonValue, CliError> {
    let mut pm = BTreeMap::new();
    pm.insert(String::from("engine_a"), json_str(engine_slug(p.engine_a)));
    pm.insert(String::from("engine_b"), json_str(engine_slug(p.engine_b)));
    pm.insert(String::from("ablated_mean"), json_num_f64(p.ablated_mean)?);
    pm.insert(
        String::from("joint_removal_effect_mean"),
        json_num_f64(p.joint_removal_effect_mean)?,
    );
    pm.insert(
        String::from("joint_removal_effect_se"),
        json_opt_f64(p.joint_removal_effect_se)?,
    );
    pm.insert(
        String::from("top_coalition_interaction_mean"),
        json_num_f64(p.top_coalition_interaction_mean)?,
    );
    pm.insert(
        String::from("top_coalition_interaction_se"),
        json_opt_f64(p.top_coalition_interaction_se)?,
    );
    Ok(WireJsonValue::Object(pm))
}

fn shapley_pair_to_json(s: &ShapleyPairwiseInteraction) -> Result<WireJsonValue, CliError> {
    let mut sm = BTreeMap::new();
    sm.insert(String::from("engine_a"), json_str(engine_slug(s.engine_a)));
    sm.insert(String::from("engine_b"), json_str(engine_slug(s.engine_b)));
    sm.insert(
        String::from("interaction_mean"),
        json_num_f64(s.interaction_mean)?,
    );
    sm.insert(
        String::from("interaction_se"),
        json_opt_f64(s.interaction_se)?,
    );
    sm.insert(
        String::from("bottom_coalition_interaction_mean"),
        json_num_f64(s.bottom_coalition_interaction_mean)?,
    );
    Ok(WireJsonValue::Object(sm))
}

fn build_interaction_summary(
    lto: &[PairwiseLeaveTwoOutEffect],
    sh_ints: Option<&[ShapleyPairwiseInteraction]>,
) -> Result<WireJsonValue, CliError> {
    let mut m = BTreeMap::new();
    let pair_obj =
        |a: AblationEngineId, b: AblationEngineId, val: f64| -> Result<WireJsonValue, CliError> {
            let mut o = BTreeMap::new();
            o.insert(String::from("engine_a"), json_str(engine_slug(a)));
            o.insert(String::from("engine_b"), json_str(engine_slug(b)));
            o.insert(String::from("value"), json_num_f64(val)?);
            Ok(WireJsonValue::Object(o))
        };
    let top_lto = lto.iter().max_by(|x, y| {
        x.top_coalition_interaction_mean
            .total_cmp(&y.top_coalition_interaction_mean)
    });
    let bot_lto = lto.iter().min_by(|x, y| {
        x.top_coalition_interaction_mean
            .total_cmp(&y.top_coalition_interaction_mean)
    });
    m.insert(
        String::from("max_top_coalition_interaction"),
        match top_lto {
            Some(p) => pair_obj(p.engine_a, p.engine_b, p.top_coalition_interaction_mean)?,
            None => WireJsonValue::Null,
        },
    );
    m.insert(
        String::from("min_top_coalition_interaction"),
        match bot_lto {
            Some(p) => pair_obj(p.engine_a, p.engine_b, p.top_coalition_interaction_mean)?,
            None => WireJsonValue::Null,
        },
    );
    let top_sh = sh_ints.and_then(|v| {
        v.iter()
            .max_by(|x, y| x.interaction_mean.total_cmp(&y.interaction_mean))
    });
    let bot_sh = sh_ints.and_then(|v| {
        v.iter()
            .min_by(|x, y| x.interaction_mean.total_cmp(&y.interaction_mean))
    });
    m.insert(
        String::from("max_shapley_interaction"),
        match top_sh {
            Some(s) => pair_obj(s.engine_a, s.engine_b, s.interaction_mean)?,
            None => WireJsonValue::Null,
        },
    );
    m.insert(
        String::from("min_shapley_interaction"),
        match bot_sh {
            Some(s) => pair_obj(s.engine_a, s.engine_b, s.interaction_mean)?,
            None => WireJsonValue::Null,
        },
    );
    let bot_coal_max = sh_ints.and_then(|v| {
        v.iter().max_by(|x, y| {
            x.bottom_coalition_interaction_mean
                .total_cmp(&y.bottom_coalition_interaction_mean)
        })
    });
    let bot_coal_min = sh_ints.and_then(|v| {
        v.iter().min_by(|x, y| {
            x.bottom_coalition_interaction_mean
                .total_cmp(&y.bottom_coalition_interaction_mean)
        })
    });
    m.insert(
        String::from("max_bottom_coalition_interaction"),
        match bot_coal_max {
            Some(s) => pair_obj(s.engine_a, s.engine_b, s.bottom_coalition_interaction_mean)?,
            None => WireJsonValue::Null,
        },
    );
    m.insert(
        String::from("min_bottom_coalition_interaction"),
        match bot_coal_min {
            Some(s) => pair_obj(s.engine_a, s.engine_b, s.bottom_coalition_interaction_mean)?,
            None => WireJsonValue::Null,
        },
    );
    Ok(WireJsonValue::Object(m))
}

fn classification_to_json(c: &BinaryClassificationSummary) -> Result<WireJsonValue, CliError> {
    let mut m = BTreeMap::new();
    m.insert(
        String::from("sample_count"),
        json_u64(c.sample_count as u64),
    );
    m.insert(
        String::from("true_positives"),
        json_u64(u64::from(c.true_positives)),
    );
    m.insert(
        String::from("false_positives"),
        json_u64(u64::from(c.false_positives)),
    );
    m.insert(
        String::from("false_negatives"),
        json_u64(u64::from(c.false_negatives)),
    );
    m.insert(
        String::from("true_negatives"),
        json_u64(u64::from(c.true_negatives)),
    );
    m.insert(
        String::from("hit_rate_recall"),
        json_opt_f64(c.hit_rate_recall)?,
    );
    m.insert(
        String::from("hit_rate_clopper_pearson_ci"),
        match c.hit_rate_clopper_pearson_ci {
            Some((lo, hi)) => WireJsonValue::Array(vec![json_num_f64(lo)?, json_num_f64(hi)?]),
            None => WireJsonValue::Null,
        },
    );
    m.insert(
        String::from("false_alarm_rate"),
        json_opt_f64(c.false_alarm_rate)?,
    );
    m.insert(
        String::from("false_alarm_clopper_pearson_ci"),
        match c.false_alarm_clopper_pearson_ci {
            Some((lo, hi)) => WireJsonValue::Array(vec![json_num_f64(lo)?, json_num_f64(hi)?]),
            None => WireJsonValue::Null,
        },
    );
    m.insert(String::from("precision"), json_opt_f64(c.precision)?);
    m.insert(
        String::from("hanssen_kuipers_skill_score"),
        json_opt_f64(c.hanssen_kuipers_skill_score)?,
    );
    Ok(WireJsonValue::Object(m))
}

fn forward_horizon_to_json(f: &UncensoredForwardHorizonSummary) -> Result<WireJsonValue, CliError> {
    let mut m = BTreeMap::new();
    m.insert(
        String::from("horizon_steps"),
        json_u64(f.horizon_steps as u64),
    );
    m.insert(
        String::from("total_observations"),
        json_u64(f.total_observations as u64),
    );
    m.insert(
        String::from("right_censored_tail_excluded"),
        json_u64(f.right_censored_tail_excluded as u64),
    );
    m.insert(
        String::from("classification"),
        classification_to_json(&f.classification)?,
    );
    Ok(WireJsonValue::Object(m))
}

fn onset_lead_to_json(o: &EpisodeOnsetLeadSummary) -> Result<WireJsonValue, CliError> {
    let mut m = BTreeMap::new();
    m.insert(
        String::from("lookback_steps"),
        json_u64(o.lookback_steps as u64),
    );
    m.insert(
        String::from("total_episode_onsets"),
        json_u64(o.total_episode_onsets as u64),
    );
    m.insert(
        String::from("verifiable_post_origin_onsets"),
        json_u64(o.verifiable_post_origin_onsets as u64),
    );
    m.insert(
        String::from("warned_onsets"),
        json_u64(o.warned_onsets as u64),
    );
    m.insert(String::from("onset_recall"), json_opt_f64(o.onset_recall)?);
    m.insert(
        String::from("min_earliest_lead_steps"),
        json_opt_u64(o.min_earliest_lead_steps.map(|v| v as u64)),
    );
    m.insert(
        String::from("max_earliest_lead_steps"),
        json_opt_u64(o.max_earliest_lead_steps.map(|v| v as u64)),
    );
    Ok(WireJsonValue::Object(m))
}

fn comparison_to_json(c: &ContinuousSeriesComparison) -> Result<WireJsonValue, CliError> {
    let mut m = BTreeMap::new();
    m.insert(String::from("pair_count"), json_u64(c.pair_count as u64));
    m.insert(
        String::from("quantile_scores"),
        match &c.quantile_scores {
            Some(s) => scores_to_json(s)?,
            None => WireJsonValue::Null,
        },
    );
    m.insert(String::from("point_rmse"), json_opt_f64(c.point_rmse)?);
    m.insert(
        String::from("mean_signed_error"),
        json_opt_f64(c.mean_signed_error)?,
    );
    m.insert(
        String::from("spearman_rank_agreement"),
        json_opt_f64(c.spearman_rank_agreement)?,
    );
    m.insert(
        String::from("newey_west_mse_se"),
        json_opt_f64(c.newey_west_mse_se)?,
    );
    m.insert(
        String::from("stationary_bootstrap_mse_se"),
        json_opt_f64(c.stationary_bootstrap_mse_se)?,
    );
    Ok(WireJsonValue::Object(m))
}

fn build_early_warning_artifacts(
    ew: &EarlyWarningReport,
    primary_treasury_entity_id: Option<&str>,
) -> Result<(String, String), CliError> {
    let p1 = &ew.pillar1_hashprice_compression;
    let p2 = &ew.pillar2_epoch_dilation_and_attack;
    let etf = &ew.pillar3_cascade_triggers.etf_channel;
    let cme = &ew.pillar3_cascade_triggers.cme_basis_channel;
    let entities = &ew
        .pillar3_cascade_triggers
        .corporate_treasury_channel
        .entities;
    let comp = &ew.composite;

    let bound_entity = match primary_treasury_entity_id {
        Some(id) => entities.iter().find(|e| e.entity_id == id),
        None => entities.first(),
    };

    // Rectangular CSV combining daily series (with pillar3_active and explicit entity_id/issuer_cik)
    // plus coincident, forward-horizon, onset-lead, comparison, and per-entity treasury recall rows.
    let mut csv = String::from(
        "record_type,date_or_label,entity_id,issuer_cik,p1_hashprice_usd_ph_day,p1_sub_marginal_share,p1_warning_active,p2_phi,p2_attack_barrier_discount,p2_dilation_warning_active,p3_active,etf_net_flow_btc,cme_basis_annual_pct,treasury_gross_mnav,composite_active_pillars,composite_warning_active,acute_btc_drop_event,sample_count,tp,fp,fn,tn,recall,ci_lower,ci_upper,false_alarm_rate,precision,hk_skill_score,horizon_steps,total_obs,censored_tail,point_rmse,mean_signed_error,spearman_rank,nw_mse_se,bs_mse_se,min_lead_steps,max_lead_steps,parity_warned_windows,covenant_window_recall,parity_volume_recall\r\n",
    );
    let push_row = |out: &mut String, cols: [&str; 41]| {
        for (i, col) in cols.iter().enumerate() {
            if i > 0 {
                out.push(',');
            }
            out.push_str(col);
        }
        out.push_str("\r\n");
    };

    let bound_id = bound_entity.map(|e| e.entity_id.as_str()).unwrap_or("");
    let bound_cik = bound_entity.map(|e| e.issuer_cik.as_str()).unwrap_or("");

    for i in 0..p1.daily_records.len() {
        let r1 = &p1.daily_records[i];
        let r2 = &p2.daily_records[i];
        let re = &etf.daily_records[i];
        let rc = &cme.daily_records[i];
        let rm = bound_entity.and_then(|e| e.daily_records.get(i));
        let rcomp = &comp.daily_records[i];
        let s_hp = fmt_csv_f64(r1.observed_equilibrium_hashprice_usd_per_ph_day)?;
        let s_sub = fmt_csv_f64(r1.observed_sub_marginal_fleet_share)?;
        let s_phi = fmt_csv_opt_f64(r2.active_to_equilibrium_phi)?;
        let s_disc = fmt_csv_f64(r2.transient_attack_barrier_discount)?;
        let s_etf = fmt_csv_opt_f64(re.etf_net_flow_btc)?;
        let s_cme = fmt_csv_opt_f64(rc.cme_annualized_basis_pct)?;
        let s_mnav = fmt_csv_opt_f64(rm.and_then(|x| x.gross_mnav_multiple))?;
        let s_act = rcomp.active_pillar_count.to_string();
        push_row(
            &mut csv,
            [
                "daily",
                &r1.date_utc,
                bound_id,
                bound_cik,
                &s_hp,
                &s_sub,
                if r1.warning_active { "true" } else { "false" },
                &s_phi,
                &s_disc,
                if r2.dilation_warning_active {
                    "true"
                } else {
                    "false"
                },
                if rcomp.pillar3_cascade_active {
                    "true"
                } else {
                    "false"
                },
                &s_etf,
                &s_cme,
                &s_mnav,
                &s_act,
                if rcomp.composite_warning_active {
                    "true"
                } else {
                    "false"
                },
                if rcomp.acute_btc_drop_event {
                    "true"
                } else {
                    "false"
                },
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
            ],
        );
    }

    let push_cls = |out: &mut String,
                    rec_type: &str,
                    label: &str,
                    c: &BinaryClassificationSummary,
                    h_steps: Option<usize>,
                    t_obs: Option<usize>,
                    c_tail: Option<usize>|
     -> Result<(), CliError> {
        let s_n = c.sample_count.to_string();
        let s_tp = c.true_positives.to_string();
        let s_fp = c.false_positives.to_string();
        let s_fn = c.false_negatives.to_string();
        let s_tn = c.true_negatives.to_string();
        let s_rec = fmt_csv_opt_f64(c.hit_rate_recall)?;
        let s_lo = fmt_csv_opt_f64(c.hit_rate_clopper_pearson_ci.map(|x| x.0))?;
        let s_hi = fmt_csv_opt_f64(c.hit_rate_clopper_pearson_ci.map(|x| x.1))?;
        let s_far = fmt_csv_opt_f64(c.false_alarm_rate)?;
        let s_pre = fmt_csv_opt_f64(c.precision)?;
        let s_hk = fmt_csv_opt_f64(c.hanssen_kuipers_skill_score)?;
        let s_h = fmt_csv_opt_usize(h_steps);
        let s_to = fmt_csv_opt_usize(t_obs);
        let s_ct = fmt_csv_opt_usize(c_tail);
        push_row(
            out,
            [
                rec_type, label, "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", &s_n,
                &s_tp, &s_fp, &s_fn, &s_tn, &s_rec, &s_lo, &s_hi, &s_far, &s_pre, &s_hk, &s_h,
                &s_to, &s_ct, "", "", "", "", "", "", "", "", "", "",
            ],
        );
        Ok(())
    };
    let push_cmp =
        |out: &mut String, label: &str, c: &ContinuousSeriesComparison| -> Result<(), CliError> {
            let s_n = c.pair_count.to_string();
            let s_rmse = fmt_csv_opt_f64(c.point_rmse)?;
            let s_mse = fmt_csv_opt_f64(c.mean_signed_error)?;
            let s_sp = fmt_csv_opt_f64(c.spearman_rank_agreement)?;
            let s_nw = fmt_csv_opt_f64(c.newey_west_mse_se)?;
            let s_bs = fmt_csv_opt_f64(c.stationary_bootstrap_mse_se)?;
            push_row(
                out,
                [
                    "comparison",
                    label,
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    &s_n,
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    &s_rmse,
                    &s_mse,
                    &s_sp,
                    &s_nw,
                    &s_bs,
                    "",
                    "",
                    "",
                    "",
                    "",
                ],
            );
            Ok(())
        };
    let push_lead =
        |out: &mut String, label: &str, o: &EpisodeOnsetLeadSummary| -> Result<(), CliError> {
            let s_n = o.verifiable_post_origin_onsets.to_string();
            let s_tp = o.warned_onsets.to_string();
            let s_tot = o.total_episode_onsets.to_string();
            let s_lb = o.lookback_steps.to_string();
            let s_rec = fmt_csv_opt_f64(o.onset_recall)?;
            let s_min = fmt_csv_opt_usize(o.min_earliest_lead_steps);
            let s_max = fmt_csv_opt_usize(o.max_earliest_lead_steps);
            push_row(
                out,
                [
                    "onset_lead",
                    label,
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    &s_n,
                    &s_tp,
                    "",
                    "",
                    "",
                    &s_rec,
                    "",
                    "",
                    "",
                    "",
                    "",
                    &s_lb,
                    &s_tot,
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    &s_min,
                    &s_max,
                    "",
                    "",
                    "",
                ],
            );
            Ok(())
        };

    // Coincident & Predictive rows
    push_cls(
        &mut csv,
        "coincident_classification",
        "p1_hashprice_coincident",
        &p1.coincident_classification,
        None,
        None,
        None,
    )?;
    push_cls(
        &mut csv,
        "forward_horizon_predictive",
        "p1_hashprice_forward",
        &p1.forward_horizon_evaluation.classification,
        Some(p1.forward_horizon_evaluation.horizon_steps),
        Some(p1.forward_horizon_evaluation.total_observations),
        Some(p1.forward_horizon_evaluation.right_censored_tail_excluded),
    )?;
    push_lead(&mut csv, "p1_retreat_onset_lead", &p1.episode_onset_lead)?;
    push_cmp(
        &mut csv,
        "p1_hindcast_hashprice",
        &p1.hindcast_hashprice_comparison,
    )?;

    push_cls(
        &mut csv,
        "epoch_warning_predictive",
        "p2_epoch_dilation_warning",
        &p2.epoch_dilation_warning_classification,
        None,
        None,
        None,
    )?;
    push_cls(
        &mut csv,
        "epoch_warning_predictive",
        "p2_downward_retarget_warning",
        &p2.downward_retarget_warning_classification,
        None,
        None,
        None,
    )?;
    push_cls(
        &mut csv,
        "forward_horizon_predictive",
        "p2_daily_forward_retarget",
        &p2.daily_forward_retarget_evaluation.classification,
        Some(p2.daily_forward_retarget_evaluation.horizon_steps),
        Some(p2.daily_forward_retarget_evaluation.total_observations),
        Some(
            p2.daily_forward_retarget_evaluation
                .right_censored_tail_excluded,
        ),
    )?;
    let s_p2_sp = fmt_csv_opt_f64(p2.hindcast_epoch_duration_spearman)?;
    let p2_matched_pairs = p2
        .completed_epoch_windows
        .iter()
        .filter(|w| w.hindcast_realized_epoch_seconds_mean.is_some())
        .count();
    let s_p2_n = p2_matched_pairs.to_string();
    push_row(
        &mut csv,
        [
            "comparison",
            "p2_hindcast_epoch_duration_spearman",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            &s_p2_n,
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            &s_p2_sp,
            "",
            "",
            "",
            "",
            "",
            "",
            "",
        ],
    );

    push_cls(
        &mut csv,
        "coincident_classification",
        "p3_etf_coincident_net_outflow",
        &etf.coincident_net_outflow_classification,
        None,
        None,
        None,
    )?;
    push_cls(
        &mut csv,
        "coincident_classification",
        "p3_etf_coincident_acute_outflow",
        &etf.coincident_acute_outflow_classification,
        None,
        None,
        None,
    )?;
    push_cls(
        &mut csv,
        "forward_horizon_predictive",
        "p3_etf_forward_session_acute_outflow",
        &etf.forward_session_acute_outflow_evaluation.classification,
        Some(etf.forward_session_acute_outflow_evaluation.horizon_steps),
        Some(
            etf.forward_session_acute_outflow_evaluation
                .total_observations,
        ),
        Some(
            etf.forward_session_acute_outflow_evaluation
                .right_censored_tail_excluded,
        ),
    )?;
    push_lead(
        &mut csv,
        "p3_etf_acute_outflow_onset_lead",
        &etf.acute_outflow_onset_lead,
    )?;
    push_cmp(
        &mut csv,
        "p3_hindcast_etf_redemption",
        &etf.hindcast_etf_redemption_comparison,
    )?;

    push_cls(
        &mut csv,
        "forward_horizon_predictive",
        "p3_cme_pre_interval_contraction",
        &cme.pre_interval_contraction_classification,
        None,
        None,
        None,
    )?;
    push_cls(
        &mut csv,
        "nowcast_classification",
        "p3_cme_in_interval_contraction",
        &cme.in_interval_nowcast_contraction_classification,
        None,
        None,
        None,
    )?;
    push_cls(
        &mut csv,
        "nowcast_classification",
        "p3_cme_in_interval_acute_unwind",
        &cme.in_interval_acute_unwind_classification,
        None,
        None,
        None,
    )?;
    let s_cme_sp = fmt_csv_opt_f64(cme.shortfall_vs_unwind_spearman)?;
    let cme_matched_pairs = cme
        .cftc_intervals
        .iter()
        .filter(|iv| iv.in_interval_max_hurdle_shortfall_pct.is_some())
        .count();
    let s_cme_n = cme_matched_pairs.to_string();
    push_row(
        &mut csv,
        [
            "comparison",
            "p3_cme_shortfall_vs_cftc_unwind_spearman",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            &s_cme_n,
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            &s_cme_sp,
            "",
            "",
            "",
            "",
            "",
            "",
            "",
        ],
    );
    push_cmp(
        &mut csv,
        "p3_hindcast_cme_basis",
        &cme.hindcast_basis_comparison,
    )?;

    for ent in entities {
        let s_n = ent.disclosed_windows_count.to_string();
        let s_cov = ent.covenant_warned_windows_count.to_string();
        let s_par = ent.parity_warned_windows_count.to_string();
        let s_cov_vol = fmt_csv_opt_f64(ent.covenant_volume_weighted_recall)?;
        let s_par_vol = fmt_csv_opt_f64(ent.parity_volume_weighted_recall)?;
        let s_cov_win = fmt_csv_opt_f64(ent.covenant_window_recall)?;
        push_row(
            &mut csv,
            [
                "treasury_entity_summary",
                "p3_treasury_covenant_and_parity_recall",
                &ent.entity_id,
                &ent.issuer_cik,
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                &s_n,
                &s_cov,
                "",
                "",
                "",
                &s_cov_vol,
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                &s_par,
                &s_cov_win,
                &s_par_vol,
            ],
        );
        push_cmp(
            &mut csv,
            &format!("p3_treasury_mnav_{}", ent.entity_id),
            &ent.hindcast_gross_mnav_comparison,
        )?;
    }

    push_cls(
        &mut csv,
        "coincident_classification",
        "composite_coincident",
        &comp.coincident_classification,
        None,
        None,
        None,
    )?;
    push_cls(
        &mut csv,
        "forward_horizon_predictive",
        "composite_forward_horizon",
        &comp.forward_horizon_evaluation.classification,
        Some(comp.forward_horizon_evaluation.horizon_steps),
        Some(comp.forward_horizon_evaluation.total_observations),
        Some(comp.forward_horizon_evaluation.right_censored_tail_excluded),
    )?;
    push_lead(
        &mut csv,
        "composite_acute_drop_onset_lead",
        &comp.episode_onset_lead,
    )?;

    // Complete JSON export (coincident and predictive explicitly separated).
    let mut root = BTreeMap::new();
    root.insert(String::from("report_sha256"), json_str(ew.seal_sha256()));
    root.insert(
        String::from("effective_config_sha256"),
        json_str(ew.effective_config_sha256.clone()),
    );
    root.insert(
        String::from("effective_policy_sha256"),
        json_str(ew.effective_policy_sha256.clone()),
    );
    root.insert(
        String::from("start_date_utc"),
        json_str(ew.start_date_utc.clone()),
    );
    root.insert(
        String::from("end_date_utc"),
        json_str(ew.end_date_utc.clone()),
    );
    root.insert(
        String::from("evaluation_as_of_utc"),
        json_str(ew.evaluation_as_of_utc.clone()),
    );

    let mut p1_obj = BTreeMap::new();
    p1_obj.insert(
        String::from("min_observed_hashprice_usd_per_ph_day"),
        json_num_f64(p1.min_observed_equilibrium_hashprice_usd_per_ph_day)?,
    );
    p1_obj.insert(
        String::from("min_observed_hashprice_date_utc"),
        json_str(p1.min_observed_hashprice_date_utc.clone()),
    );
    p1_obj.insert(
        String::from("max_observed_sub_marginal_fleet_share"),
        json_num_f64(p1.max_observed_sub_marginal_fleet_share)?,
    );
    p1_obj.insert(
        String::from("warning_days_count"),
        json_u64(p1.warning_days_count as u64),
    );
    p1_obj.insert(
        String::from("retreat_event_days_count"),
        json_u64(p1.retreat_event_days_count as u64),
    );
    p1_obj.insert(
        String::from("late_after_day_close_count"),
        json_u64(p1.late_after_day_close_count as u64),
    );
    p1_obj.insert(
        String::from("coincident_classification"),
        classification_to_json(&p1.coincident_classification)?,
    );
    p1_obj.insert(
        String::from("predictive_forward_horizon_evaluation"),
        forward_horizon_to_json(&p1.forward_horizon_evaluation)?,
    );
    p1_obj.insert(
        String::from("predictive_episode_onset_lead"),
        onset_lead_to_json(&p1.episode_onset_lead)?,
    );
    p1_obj.insert(
        String::from("hindcast_hashprice_comparison"),
        comparison_to_json(&p1.hindcast_hashprice_comparison)?,
    );
    root.insert(
        String::from("pillar1_hashprice"),
        WireJsonValue::Object(p1_obj),
    );

    let mut p2_obj = BTreeMap::new();
    p2_obj.insert(
        String::from("completed_epochs_count"),
        json_u64(p2.completed_epoch_windows.len() as u64),
    );
    p2_obj.insert(
        String::from("dilated_epochs_count"),
        json_u64(p2.dilated_epochs_count as u64),
    );
    p2_obj.insert(
        String::from("downward_retarget_epochs_count"),
        json_u64(p2.downward_retarget_epochs_count as u64),
    );
    p2_obj.insert(
        String::from("late_after_day_close_count"),
        json_u64(p2.late_after_day_close_count as u64),
    );
    p2_obj.insert(
        String::from("max_transient_attack_barrier_discount"),
        json_num_f64(p2.max_transient_attack_barrier_discount)?,
    );
    p2_obj.insert(
        String::from("max_transient_discount_date_utc"),
        json_str(p2.max_transient_discount_date_utc.clone()),
    );
    p2_obj.insert(
        String::from("predictive_epoch_dilation_warning_classification"),
        classification_to_json(&p2.epoch_dilation_warning_classification)?,
    );
    p2_obj.insert(
        String::from("predictive_downward_retarget_warning_classification"),
        classification_to_json(&p2.downward_retarget_warning_classification)?,
    );
    p2_obj.insert(
        String::from("predictive_daily_forward_retarget_evaluation"),
        forward_horizon_to_json(&p2.daily_forward_retarget_evaluation)?,
    );
    p2_obj.insert(
        String::from("hindcast_epoch_duration_spearman"),
        json_opt_f64(p2.hindcast_epoch_duration_spearman)?,
    );
    p2_obj.insert(
        String::from("hindcast_epoch_duration_n_pairs"),
        json_u64(p2_matched_pairs as u64),
    );
    let mut ep_arr = Vec::with_capacity(p2.completed_epoch_windows.len());
    for ep in &p2.completed_epoch_windows {
        let mut em = BTreeMap::new();
        em.insert(
            String::from("epoch_index"),
            json_u64(u64::from(ep.epoch_index)),
        );
        em.insert(
            String::from("end_block_header_utc"),
            json_str(ep.end_block_header_utc.clone()),
        );
        em.insert(
            String::from("realized_duration_seconds"),
            json_i64(ep.realized_duration_seconds),
        );
        em.insert(
            String::from("dilation_ratio"),
            json_num_f64(ep.dilation_ratio)?,
        );
        em.insert(
            String::from("is_dilated_epoch_event"),
            json_bool(ep.is_dilated_epoch_event),
        );
        em.insert(
            String::from("is_downward_retarget"),
            json_bool(ep.is_downward_retarget),
        );
        em.insert(
            String::from("eligible_pre_close_eval_days"),
            json_u64(ep.eligible_pre_close_eval_days as u64),
        );
        em.insert(
            String::from("preceded_by_daily_dilation_warning"),
            json_bool(ep.preceded_by_daily_dilation_warning),
        );
        em.insert(
            String::from("earliest_warning_lead_seconds"),
            json_opt_i64(ep.earliest_warning_lead_seconds),
        );
        ep_arr.push(WireJsonValue::Object(em));
    }
    p2_obj.insert(
        String::from("completed_epoch_windows"),
        WireJsonValue::Array(ep_arr),
    );
    root.insert(
        String::from("pillar2_epoch_dilation_attack"),
        WireJsonValue::Object(p2_obj),
    );

    let mut p3_obj = BTreeMap::new();
    let mut etf_obj = BTreeMap::new();
    etf_obj.insert(
        String::from("open_nyse_sessions"),
        json_u64(etf.open_nyse_sessions as u64),
    );
    etf_obj.insert(
        String::from("closed_nyse_days"),
        json_u64(etf.closed_nyse_days as u64),
    );
    etf_obj.insert(
        String::from("late_after_day_close_count"),
        json_u64(etf.late_after_day_close_count as u64),
    );
    etf_obj.insert(
        String::from("coincident_net_outflow_classification"),
        classification_to_json(&etf.coincident_net_outflow_classification)?,
    );
    etf_obj.insert(
        String::from("coincident_acute_outflow_classification"),
        classification_to_json(&etf.coincident_acute_outflow_classification)?,
    );
    etf_obj.insert(
        String::from("predictive_forward_session_acute_outflow_evaluation"),
        forward_horizon_to_json(&etf.forward_session_acute_outflow_evaluation)?,
    );
    etf_obj.insert(
        String::from("predictive_acute_outflow_onset_lead"),
        onset_lead_to_json(&etf.acute_outflow_onset_lead)?,
    );
    etf_obj.insert(
        String::from("hindcast_etf_redemption_comparison"),
        comparison_to_json(&etf.hindcast_etf_redemption_comparison)?,
    );
    p3_obj.insert(String::from("etf_channel"), WireJsonValue::Object(etf_obj));

    let mut cme_obj = BTreeMap::new();
    cme_obj.insert(
        String::from("basis_hurdle_annual_pct"),
        json_num_f64(cme.basis_hurdle_annual_pct)?,
    );
    cme_obj.insert(
        String::from("daily_unwind_disclosure_available"),
        json_bool(cme.daily_unwind_disclosure_available),
    );
    cme_obj.insert(
        String::from("observed_cme_sessions"),
        json_u64(cme.observed_cme_sessions as u64),
    );
    cme_obj.insert(
        String::from("unarchived_expiry_roll_sessions"),
        json_u64(cme.unarchived_expiry_roll_sessions as u64),
    );
    cme_obj.insert(
        String::from("closed_cme_days"),
        json_u64(cme.closed_cme_days as u64),
    );
    cme_obj.insert(
        String::from("cftc_intervals_count"),
        json_u64(cme.cftc_intervals.len() as u64),
    );
    cme_obj.insert(
        String::from("excluded_unobserved_pre_intervals"),
        json_u64(cme.excluded_unobserved_pre_intervals as u64),
    );
    cme_obj.insert(
        String::from("excluded_unobserved_nowcast_intervals"),
        json_u64(cme.excluded_unobserved_nowcast_intervals as u64),
    );
    cme_obj.insert(
        String::from("predictive_pre_interval_contraction_classification"),
        classification_to_json(&cme.pre_interval_contraction_classification)?,
    );
    cme_obj.insert(
        String::from("nowcast_in_interval_contraction_classification"),
        classification_to_json(&cme.in_interval_nowcast_contraction_classification)?,
    );
    cme_obj.insert(
        String::from("nowcast_in_interval_acute_unwind_classification"),
        classification_to_json(&cme.in_interval_acute_unwind_classification)?,
    );
    cme_obj.insert(
        String::from("shortfall_vs_unwind_spearman"),
        json_opt_f64(cme.shortfall_vs_unwind_spearman)?,
    );
    cme_obj.insert(
        String::from("shortfall_vs_unwind_n_pairs"),
        json_u64(cme_matched_pairs as u64),
    );
    cme_obj.insert(
        String::from("hindcast_basis_comparison"),
        comparison_to_json(&cme.hindcast_basis_comparison)?,
    );
    p3_obj.insert(
        String::from("cme_basis_channel"),
        WireJsonValue::Object(cme_obj),
    );

    let mut ent_arr = Vec::with_capacity(entities.len());
    for ent in entities {
        let mut em = BTreeMap::new();
        em.insert(String::from("entity_id"), json_str(ent.entity_id.clone()));
        em.insert(String::from("issuer_cik"), json_str(ent.issuer_cik.clone()));
        em.insert(
            String::from("open_equity_sessions"),
            json_u64(ent.open_equity_sessions as u64),
        );
        em.insert(
            String::from("closed_equity_days"),
            json_u64(ent.closed_equity_days as u64),
        );
        em.insert(
            String::from("observed_gross_mnav_open_sessions"),
            json_u64(ent.observed_gross_mnav_open_sessions as u64),
        );
        em.insert(
            String::from("missing_open_session_gross_mnav_count"),
            json_u64(ent.missing_open_session_gross_mnav_count as u64),
        );
        em.insert(
            String::from("disclosed_sale_windows_count"),
            json_u64(ent.disclosed_windows_count as u64),
        );
        em.insert(
            String::from("total_disclosed_btc_sold"),
            json_num_f64(ent.total_disclosed_btc_sold)?,
        );
        em.insert(
            String::from("covenant_warned_windows_count"),
            json_u64(ent.covenant_warned_windows_count as u64),
        );
        em.insert(
            String::from("covenant_warned_btc_sold"),
            json_num_f64(ent.covenant_warned_btc_sold)?,
        );
        em.insert(
            String::from("covenant_window_recall"),
            json_opt_f64(ent.covenant_window_recall)?,
        );
        em.insert(
            String::from("covenant_volume_weighted_recall"),
            json_opt_f64(ent.covenant_volume_weighted_recall)?,
        );
        em.insert(
            String::from("parity_warned_windows_count"),
            json_u64(ent.parity_warned_windows_count as u64),
        );
        em.insert(
            String::from("parity_warned_btc_sold"),
            json_num_f64(ent.parity_warned_btc_sold)?,
        );
        em.insert(
            String::from("parity_volume_weighted_recall"),
            json_opt_f64(ent.parity_volume_weighted_recall)?,
        );
        em.insert(
            String::from("conjunctive_ltv_warned_windows_count"),
            json_u64(ent.conjunctive_ltv_warned_windows_count as u64),
        );
        em.insert(
            String::from("min_observed_gross_mnav"),
            json_opt_f64(ent.min_observed_gross_mnav)?,
        );
        em.insert(
            String::from("max_observed_net_ltv"),
            json_opt_f64(ent.max_observed_net_ltv)?,
        );
        em.insert(
            String::from("hindcast_gross_mnav_comparison"),
            comparison_to_json(&ent.hindcast_gross_mnav_comparison)?,
        );
        let mut sw_arr = Vec::with_capacity(ent.sale_windows.len());
        for w in &ent.sale_windows {
            let mut wm = BTreeMap::new();
            wm.insert(
                String::from("accession_number"),
                json_str(w.accession_number.clone()),
            );
            wm.insert(
                String::from("start_date_utc"),
                json_str(w.start_date_utc.clone()),
            );
            wm.insert(
                String::from("end_date_utc"),
                json_str(w.end_date_utc.clone()),
            );
            wm.insert(
                String::from("disclosed_btc_sold"),
                json_num_f64(w.disclosed_btc_sold)?,
            );
            wm.insert(
                String::from("preceded_by_covenant_mnav_breach"),
                json_bool(w.preceded_by_covenant_mnav_breach),
            );
            wm.insert(
                String::from("preceded_by_parity_mnav_warning"),
                json_bool(w.preceded_by_parity_mnav_warning),
            );
            wm.insert(
                String::from("preceded_by_conjunctive_mnav_and_ltv_breach"),
                json_bool(w.preceded_by_conjunctive_mnav_and_ltv_breach),
            );
            wm.insert(
                String::from("hindcast_window_btc_sold_mean"),
                json_opt_f64(w.hindcast_window_btc_sold_mean)?,
            );
            sw_arr.push(WireJsonValue::Object(wm));
        }
        em.insert(String::from("sale_windows"), WireJsonValue::Array(sw_arr));
        ent_arr.push(WireJsonValue::Object(em));
    }
    p3_obj.insert(
        String::from("corporate_treasuries"),
        WireJsonValue::Array(ent_arr),
    );
    root.insert(
        String::from("pillar3_cascade_triggers"),
        WireJsonValue::Object(p3_obj),
    );

    let mut comp_obj = BTreeMap::new();
    comp_obj.insert(
        String::from("multi_pillar_warning_days"),
        json_u64(comp.multi_pillar_warning_days as u64),
    );
    comp_obj.insert(
        String::from("acute_btc_drop_days"),
        json_u64(comp.acute_btc_drop_days as u64),
    );
    comp_obj.insert(
        String::from("coincident_classification"),
        classification_to_json(&comp.coincident_classification)?,
    );
    comp_obj.insert(
        String::from("predictive_forward_horizon_evaluation"),
        forward_horizon_to_json(&comp.forward_horizon_evaluation)?,
    );
    comp_obj.insert(
        String::from("predictive_episode_onset_lead"),
        onset_lead_to_json(&comp.episode_onset_lead)?,
    );
    root.insert(String::from("composite"), WireJsonValue::Object(comp_obj));

    Ok((serialize_pretty_json(&WireJsonValue::Object(root))?, csv))
}

fn build_daily_summary_and_points(
    hindcast: &Regime2HindcastReport,
    ew: &EarlyWarningReport,
    spot_by_date: &BTreeMap<String, f64>,
    chain_by_date: &BTreeMap<String, (f64, f64, Option<f64>)>,
) -> Result<(String, Vec<DailyTrajectoryPoint>), CliError> {
    let mut csv = String::from(
        "date_utc,realized_spot_btc_usd,hc_spot_q05,hc_spot_q50,hc_spot_q95,realized_hashrate_ehs,hc_hr_q05,hc_hr_q50,hc_hr_q95,realized_difficulty,hc_diff_q05,hc_diff_q50,hc_diff_q95,realized_total_fee_btc,hc_fee_q05,hc_fee_q50,hc_fee_q95,realized_hashprice_usd_ph_day,hc_hashprice_usd_ph_day\r\n",
    );
    let mut points = Vec::with_capacity(hindcast.daily.len());
    let p1_recs = &ew.pillar1_hashprice_compression.daily_records;
    let p2_recs = &ew.pillar2_epoch_dilation_and_attack.daily_records;

    for (i, d) in hindcast.daily.iter().enumerate() {
        let spot_obs = spot_by_date.get(&d.date_utc).copied();
        let chain_obs = chain_by_date.get(&d.date_utc).copied();
        let diff_obs = chain_obs.map(|c| c.0);
        let fee_obs = chain_obs.map(|c| c.1);
        let hr_chain_obs = chain_obs.and_then(|c| c.2);
        let hr_obs = p2_recs
            .get(i)
            .filter(|r| r.date_utc == d.date_utc)
            .and_then(|r| r.observed_active_hashrate_ehs)
            .or(hr_chain_obs);
        let p1_match = p1_recs.get(i).filter(|r| r.date_utc == d.date_utc);
        let hp_obs = p1_match.map(|r| r.observed_equilibrium_hashprice_usd_per_ph_day);
        let hp_hc = p1_match.map(|r| r.hindcast_equilibrium_hashprice_usd_per_ph_day);
        let fee_blk_obs = p1_match.map(|r| r.realized_fee_per_block_btc);
        let fee_blk_hc = p1_match.map(|r| r.hindcast_fee_per_block_btc);

        csv.push_str(&format!(
            "{},{},{},{},{},{},{},{},{},{},{},{},{},{},{},{},{},{},{}\r\n",
            d.date_utc,
            fmt_csv_opt_f64(spot_obs)?,
            fmt_csv_f64(d.spot_btc_close_usd.quantiles[0])?,
            fmt_csv_f64(d.spot_btc_close_usd.quantiles[1])?,
            fmt_csv_f64(d.spot_btc_close_usd.quantiles[2])?,
            fmt_csv_opt_f64(hr_obs)?,
            fmt_csv_f64(d.active_hashrate_ehs.quantiles[0])?,
            fmt_csv_f64(d.active_hashrate_ehs.quantiles[1])?,
            fmt_csv_f64(d.active_hashrate_ehs.quantiles[2])?,
            fmt_csv_opt_f64(diff_obs)?,
            fmt_csv_f64(d.difficulty_close.quantiles[0])?,
            fmt_csv_f64(d.difficulty_close.quantiles[1])?,
            fmt_csv_f64(d.difficulty_close.quantiles[2])?,
            fmt_csv_opt_f64(fee_obs)?,
            fmt_csv_f64(d.total_fee_btc.quantiles[0])?,
            fmt_csv_f64(d.total_fee_btc.quantiles[1])?,
            fmt_csv_f64(d.total_fee_btc.quantiles[2])?,
            fmt_csv_opt_f64(hp_obs)?,
            fmt_csv_opt_f64(hp_hc)?,
        ));

        points.push(DailyTrajectoryPoint {
            date_utc: d.date_utc.clone(),
            realized_hashrate_ehs: hr_obs,
            hindcast_hashrate_q: d.active_hashrate_ehs.quantiles,
            realized_difficulty_t: diff_obs.filter(|v| v.is_finite()).map(|v| v / 1.0e12),
            hindcast_difficulty_q50_t: d.difficulty_close.quantiles[1] / 1.0e12,
            realized_hashprice: hp_obs,
            hindcast_hashprice: hp_hc,
            realized_fee_per_block_btc: fee_blk_obs,
            hindcast_fee_per_block_btc: fee_blk_hc,
        });
    }

    Ok((csv, points))
}

fn sale_window_in_horizon(start: &str, end: &str, horizon_start: &str, horizon_end: &str) -> bool {
    start >= horizon_start && end <= horizon_end
}

/// Executes the complete Gate `M3.4` backtest pipeline, stages the 11 sealed artifacts, the
/// derived coalition CSV and the manifest in an exclusive directory, publishes them atomically with
/// `backtest-manifest.json` committed last, and returns the pretty-printed manifest receipt.
///
/// # Guarantees
///
/// - Verifies runtime policy, backtest policy (including `ex_ante_scenario_rel_path` even when
///   overridden via `--scenario`), scenario schema, dataset manifest SHA-256 pins, scorecard
///   canonical digest, ablation tamper seal, and early-warning report seal before writing any
///   output artifact.
/// - Emits bit-for-bit identical output artifacts across `--threads` settings for identical policy
///   and path counts.
///
/// # Errors
///
/// Returns [`CliError`] if policy/scenario validation, simulation, seal verification, SVG
/// rendering, or atomic staging/publication fails.
pub fn execute_backtest_pipeline(request: &BacktestRequest<'_>) -> Result<String, CliError> {
    // Validate and resolve destination in filesystem component order up front before running.
    let resolved_output_dir = validate_and_resolve_output_dir(request.output_dir)?;

    let runtime_policy =
        CliRuntimePolicy::load_from_repo(request.repo_root, request.policy_rel_path)?;
    let bt_policy =
        BacktestPolicy::load_from_repo(request.repo_root, request.backtest_policy_rel_path)?;
    let dataset_policy = runtime_policy.scenario_loader_policy().dataset_policy;
    let scenario_rel = request
        .scenario_override_rel_path
        .unwrap_or(bt_policy.ex_ante_scenario_rel_path.as_str());
    let verified_scenario = load_verified_scenario_file(
        request.repo_root,
        scenario_rel,
        &runtime_policy.scenario_loader_policy(),
    )?;

    let eval_manifest = verify_dataset_manifest_file(
        request.repo_root,
        &bt_policy.evaluation_manifest_rel_path,
        &dataset_policy,
    )
    .map_err(|err| bt_err(format!("evaluation manifest verification failed: {err}")))?;

    let sales = load_verified_treasury_sale_windows(
        request.repo_root,
        &bt_policy.evaluation_manifest_rel_path,
        &dataset_policy,
    )
    .map_err(|err| bt_err(format!("failed loading treasury sale windows: {err}")))?;

    let cik_to_entity: BTreeMap<&str, &str> = bt_policy
        .scorecard
        .treasury_entity_ciks
        .iter()
        .map(|(entity, cik)| (cik.as_str(), entity.as_str()))
        .collect();
    let sale_windows: Vec<HindcastSaleWindowSpec> = sales
        .iter()
        .filter_map(|s| {
            let entity = cik_to_entity.get(s.observation.key.issuer_cik.as_str())?;
            if sale_window_in_horizon(
                &s.observation.key.start_date_utc,
                &s.observation.key.end_date_utc,
                &bt_policy.hindcast_start_date_utc,
                &bt_policy.hindcast_end_date_utc,
            ) {
                Some(HindcastSaleWindowSpec {
                    entity_id: String::from(*entity),
                    start_date_utc: s.observation.key.start_date_utc.clone(),
                    end_date_utc: s.observation.key.end_date_utc.clone(),
                })
            } else {
                None
            }
        })
        .collect();

    let threads = request
        .threads_override
        .unwrap_or(runtime_policy.rayon_threads);
    let boundary = bt_policy.experiment_boundary(
        verified_scenario.dataset_manifest.manifest_sha256.clone(),
        eval_manifest.manifest_sha256.clone(),
    );
    let hindcast_policy = bt_policy.hindcast_execution_policy(
        threads,
        request.paths_override,
        boundary.clone(),
        sale_windows,
    );
    let schedule = load_verified_regime2_conditioning_schedule(
        request.repo_root,
        &bt_policy.evaluation_manifest_rel_path,
        &dataset_policy,
        &bt_policy.origin_cutoff_utc,
        &bt_policy.hindcast_end_date_utc,
    )
    .map_err(|err| bt_err(format!("failed loading conditioning schedule: {err}")))?;

    let hindcast = execute_regime2_hindcast(&verified_scenario, &schedule, &hindcast_policy)
        .map_err(|err| bt_err(format!("Regime 2 hindcast execution failed: {err}")))?;

    let scorecard_policy = bt_policy.table3_scorecard_policy(dataset_policy);
    let scorecard = evaluate_table3_scorecard(
        request.repo_root,
        &verified_scenario,
        &hindcast_policy,
        &hindcast,
        &scorecard_policy,
    )
    .map_err(|err| bt_err(format!("Table 3 scorecard evaluation failed: {err}")))?;
    let recomputed_sc_digest = canonical_report_digest(&scorecard);
    if recomputed_sc_digest != scorecard.scorecard_digest_sha256 {
        return Err(bt_err(
            "Table 3 scorecard canonical SHA-256 digest mismatch",
        ));
    }

    let ablation_policy =
        bt_policy.ablation_execution_policy(threads, request.ablation_paths_override);
    let ablation_boundary = bt_policy.ablation_boundary_policy(boundary);
    let ablation = execute_regime2_conditioned_ablation(
        &verified_scenario,
        &schedule,
        &ablation_boundary,
        &ablation_policy,
    )
    .map_err(|err| bt_err(format!("Engine 1-5 ablation execution failed: {err}")))?;
    ablation
        .verify_untampered()
        .map_err(|err| bt_err(format!("ablation report seal verification failed: {err}")))?;

    let ew_policy = bt_policy.early_warning_policy(dataset_policy);
    let ew = evaluate_early_warning_indicators(
        request.repo_root,
        &verified_scenario,
        &hindcast_policy,
        &hindcast,
        &ew_policy,
    )
    .map_err(|err| bt_err(format!("early-warning indicator evaluation failed: {err}")))?;
    ew.verify_seal().map_err(|err| {
        bt_err(format!(
            "early-warning report seal verification failed: {err}"
        ))
    })?;

    let spot_series = load_verified_btc_spot_and_ai_index_daily(
        request.repo_root,
        &bt_policy.evaluation_manifest_rel_path,
        &dataset_policy,
    )
    .map_err(|err| bt_err(format!("failed loading Table 2 spot series: {err}")))?;
    let spot_by_date: BTreeMap<String, f64> = spot_series
        .daily_observations
        .into_iter()
        .map(|r| (r.date_utc, r.btc_close_usd))
        .collect();

    let chain_stats = load_verified_daily_chain_stats(
        request.repo_root,
        &bt_policy.evaluation_manifest_rel_path,
        &dataset_policy,
    )
    .map_err(|err| bt_err(format!("failed loading Table 1 chain stats: {err}")))?;
    let chain_by_date: BTreeMap<String, (f64, f64, Option<f64>)> = chain_stats
        .into_iter()
        .map(|r| {
            (
                r.date_utc,
                (
                    r.difficulty_close,
                    r.total_fee_btc,
                    r.estimated_active_hashrate_ehs,
                ),
            )
        })
        .collect();

    let primary_treasury_entity_id = bt_policy
        .scorecard
        .treasury_entity_ciks
        .first()
        .map(|(id, _)| id.as_str());
    let focus_start = scorecard
        .row11_pool_concentration_and_bip110
        .focus_window_daily
        .start_date_utc
        .as_str();
    let focus_end = scorecard
        .row11_pool_concentration_and_bip110
        .focus_window_daily
        .end_date_utc
        .as_str();
    let focus_signaling_obs_count = hindcast
        .daily
        .iter()
        .filter(|d| d.date_utc.as_str() >= focus_start && d.date_utc.as_str() <= focus_end)
        .count();
    let (sc_json, sc_csv) = build_scorecard_artifacts(
        &scorecard,
        bt_policy.hindcast.exit_cascade_window_days,
        bt_policy.scorecard.binomial_ci_alpha,
        focus_signaling_obs_count,
    )?;
    let (ab_json, ab_csv, coalitions_csv) = build_ablation_artifacts(&ablation)?;
    let (ew_json, ew_csv) = build_early_warning_artifacts(&ew, primary_treasury_entity_id)?;
    let (daily_csv, traj_points) =
        build_daily_summary_and_points(&hindcast, &ew, &spot_by_date, &chain_by_date)?;

    let fig1_svg =
        render_fig1_hindcast_trajectories(&traj_points, &hindcast, &bt_policy.svg_render)?;
    let fig2_svg = render_fig2_table3_scorecard_comparison(&scorecard, &bt_policy.svg_render)?;
    let fig3_svg = render_fig3_engine_shapley_attribution(&ablation, &bt_policy.svg_render)?;
    let fig4_svg = render_fig4_early_warning_timeline_for_entity(
        &ew,
        primary_treasury_entity_id,
        &bt_policy.svg_render,
    )?;

    let mut payloads: Vec<(&str, &[u8])> = vec![
        ("table3-scorecard.json", sc_json.as_bytes()),
        ("table3-scorecard.csv", sc_csv.as_bytes()),
        ("engine-ablation-shapley.json", ab_json.as_bytes()),
        ("engine-ablation-shapley.csv", ab_csv.as_bytes()),
        ("early-warning-indicators.json", ew_json.as_bytes()),
        ("early-warning-indicators.csv", ew_csv.as_bytes()),
        ("hindcast-daily-summary.csv", daily_csv.as_bytes()),
        ("fig1-hindcast-trajectories.svg", fig1_svg.as_bytes()),
        ("fig2-table3-scorecard-comparison.svg", fig2_svg.as_bytes()),
        ("fig3-engine-shapley-attribution.svg", fig3_svg.as_bytes()),
        ("fig4-early-warning-timeline.svg", fig4_svg.as_bytes()),
    ];

    let artifacts: Vec<EmittedArtifact> = payloads
        .iter()
        .map(|&(file, bytes)| EmittedArtifact {
            file: String::from(file),
            bytes: bytes.len() as u64,
            sha256: sha256_hex(bytes),
        })
        .collect();

    let mut manifest = BTreeMap::new();
    manifest.insert(String::from("receipt_kind"), json_str("backtest_manifest"));
    manifest.insert(
        String::from("backtest_policy_id"),
        json_str(bt_policy.policy_id.clone()),
    );
    manifest.insert(
        String::from("backtest_policy_sha256"),
        json_str(bt_policy.policy_sha256.clone()),
    );
    manifest.insert(
        String::from("runtime_policy_id"),
        json_str(runtime_policy.policy_id.clone()),
    );
    manifest.insert(
        String::from("runtime_policy_sha256"),
        json_str(runtime_policy.policy_sha256.clone()),
    );
    let prov = hindcast
        .provenance
        .clone()
        .with_policy_sha256(runtime_policy.policy_sha256.clone());
    manifest.insert(String::from("run_provenance"), prov.to_wire_json());
    manifest.insert(
        String::from("scenario_sha256"),
        json_str(scorecard.config_sha256.clone()),
    );
    manifest.insert(
        String::from("calibration_manifest_sha256"),
        json_str(scorecard.calibration_manifest_sha256.clone()),
    );
    manifest.insert(
        String::from("evaluation_manifest_sha256"),
        json_str(scorecard.evaluation_manifest_sha256.clone()),
    );
    manifest.insert(
        String::from("cftc_cot_manifest_sha256"),
        json_str(scorecard.cftc_cot_manifest_sha256.clone()),
    );
    // Direct digest inventory (P3-1) at top level AND structured `digests` map.
    manifest.insert(
        String::from("legacy_provenance_sha256"),
        json_str(scorecard.legacy_provenance_sha256.clone()),
    );
    manifest.insert(
        String::from("effective_hindcast_config_sha256"),
        json_str(scorecard.effective_config_sha256.clone()),
    );
    manifest.insert(
        String::from("scorecard_policy_digest"),
        json_str(scorecard.scorecard_policy_sha256.clone()),
    );
    manifest.insert(
        String::from("ablation_config_sha256"),
        json_str(ablation.effective_config_sha256.clone()),
    );
    manifest.insert(
        String::from("ablation_boundary_sha256"),
        json_opt_str(ablation.effective_boundary_policy_sha256.as_deref()),
    );
    manifest.insert(
        String::from("early_warning_policy_digest"),
        json_str(ew.effective_policy_sha256.clone()),
    );

    let mut digests = BTreeMap::new();
    digests.insert(
        String::from("backtest_policy_sha256"),
        json_str(bt_policy.policy_sha256),
    );
    digests.insert(
        String::from("runtime_policy_sha256"),
        json_str(runtime_policy.policy_sha256),
    );
    digests.insert(
        String::from("scenario_sha256"),
        json_str(scorecard.config_sha256.clone()),
    );
    digests.insert(
        String::from("calibration_manifest_sha256"),
        json_str(scorecard.calibration_manifest_sha256.clone()),
    );
    digests.insert(
        String::from("evaluation_manifest_sha256"),
        json_str(scorecard.evaluation_manifest_sha256.clone()),
    );
    digests.insert(
        String::from("cftc_cot_manifest_sha256"),
        json_str(scorecard.cftc_cot_manifest_sha256.clone()),
    );
    digests.insert(
        String::from("legacy_provenance_sha256"),
        json_str(scorecard.legacy_provenance_sha256.clone()),
    );
    digests.insert(
        String::from("effective_hindcast_config_sha256"),
        json_str(scorecard.effective_config_sha256.clone()),
    );
    digests.insert(
        String::from("effective_hindcast_policy_sha256"),
        json_str(scorecard.effective_policy_sha256.clone()),
    );
    digests.insert(
        String::from("scorecard_policy_digest"),
        json_str(scorecard.scorecard_policy_sha256.clone()),
    );
    digests.insert(
        String::from("ablation_config_sha256"),
        json_str(ablation.effective_config_sha256.clone()),
    );
    digests.insert(
        String::from("ablation_policy_sha256"),
        json_str(ablation.effective_policy_sha256.clone()),
    );
    digests.insert(
        String::from("ablation_boundary_sha256"),
        json_opt_str(ablation.effective_boundary_policy_sha256.as_deref()),
    );
    digests.insert(
        String::from("early_warning_config_sha256"),
        json_str(ew.effective_config_sha256.clone()),
    );
    digests.insert(
        String::from("early_warning_policy_digest"),
        json_str(ew.effective_policy_sha256.clone()),
    );
    manifest.insert(String::from("digests"), WireJsonValue::Object(digests));

    let mut seals = BTreeMap::new();
    seals.insert(
        String::from("table3_scorecard_sha256"),
        json_str(scorecard.scorecard_digest_sha256.clone()),
    );
    seals.insert(
        String::from("engine_ablation_sha256"),
        json_str(ablation.seal_sha256()),
    );
    seals.insert(
        String::from("early_warning_sha256"),
        json_str(ew.seal_sha256()),
    );
    manifest.insert(String::from("report_seals"), WireJsonValue::Object(seals));

    let mut summary = BTreeMap::new();
    if let Some(last) = hindcast.daily.last() {
        summary.insert(
            String::from("terminal_median_etf_aum_btc"),
            json_num_f64(last.etf_aum_btc.quantiles[1])?,
        );
    }
    summary.insert(
        String::from("hindcast_paths"),
        json_u64(u64::from(hindcast.paths_executed)),
    );
    summary.insert(
        String::from("ablation_paths_per_coalition"),
        json_u64(u64::from(ablation.paths_executed)),
    );
    summary.insert(
        String::from("ablation_coalitions"),
        json_u64(ablation.coalitions_executed as u64),
    );
    summary.insert(
        String::from("evaluation_days"),
        json_u64(hindcast.daily.len() as u64),
    );
    summary.insert(
        String::from("completed_epochs"),
        json_u64(
            ew.pillar2_epoch_dilation_and_attack
                .completed_epoch_windows
                .len() as u64,
        ),
    );
    summary.insert(
        String::from("row9_legacy_equal_bin_rmse"),
        json_num_f64(
            scorecard
                .row9_binned_difficulty_curve
                .three_way_comparison
                .legacy_equal_bin_rmse,
        )?,
    );
    summary.insert(
        String::from("row9_v2_equal_bin_rmse"),
        json_num_f64(
            scorecard
                .row9_binned_difficulty_curve
                .three_way_comparison
                .v2_equal_bin_rmse,
        )?,
    );
    summary.insert(
        String::from("max_transient_attack_barrier_discount"),
        json_num_f64(
            ew.pillar2_epoch_dilation_and_attack
                .max_transient_attack_barrier_discount,
        )?,
    );
    summary.insert(
        String::from("max_transient_discount_date_utc"),
        json_str(
            ew.pillar2_epoch_dilation_and_attack
                .max_transient_discount_date_utc
                .clone(),
        ),
    );
    summary.insert(
        String::from("min_observed_hashprice_usd_per_ph_day"),
        json_num_f64(
            ew.pillar1_hashprice_compression
                .min_observed_equilibrium_hashprice_usd_per_ph_day,
        )?,
    );
    manifest.insert(
        String::from("headline_summary"),
        WireJsonValue::Object(summary),
    );

    let art_json: Vec<WireJsonValue> = artifacts
        .into_iter()
        .map(|a| {
            let mut am = BTreeMap::new();
            am.insert(String::from("file"), json_str(a.file));
            am.insert(String::from("bytes"), json_u64(a.bytes));
            am.insert(String::from("sha256"), json_str(a.sha256));
            WireJsonValue::Object(am)
        })
        .collect();
    manifest.insert(String::from("artifacts"), WireJsonValue::Array(art_json));

    let manifest_text = serialize_pretty_json(&WireJsonValue::Object(manifest))?;
    // This projection of the sealed Shapley JSON is staged and verified atomically,
    // but does not extend the historical 11-entry manifest or change its digest.
    payloads.push((COALITIONS_CSV, coalitions_csv.as_bytes()));
    publish_backtest_bundle_atomic(&resolved_output_dir.target, &payloads, &manifest_text)?;
    Ok(manifest_text)
}

#[cfg(test)]
mod tests {
    use powsec_core::legacy_matching::MatchedMinerFilingContrastRow;

    use super::*;

    // Keep STAGING_DIR_SEQ stable between seeding a collision and checking the retry.
    fn lock_staging_names() -> std::sync::MutexGuard<'static, ()> {
        static LOCK: std::sync::Mutex<()> = std::sync::Mutex::new(());
        LOCK.lock().unwrap_or_else(|e| e.into_inner())
    }

    #[test]
    fn backtest_schema_bounds_bip110_period_at_policy_load()
    -> Result<(), Box<dyn std::error::Error>> {
        let _names = lock_staging_names();
        let tmp = StagingGuard::create_exclusive(&std::env::temp_dir())?;
        let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../..");
        fs::create_dir(tmp.path().join("configuration"))?;
        let schema = crate::DEFAULT_BACKTEST_POLICY_SCHEMA_REL_PATH;
        fs::copy(root.join(schema), tmp.path().join(schema))?;
        let path = crate::DEFAULT_BACKTEST_POLICY_REL_PATH;
        let mut policy = parse_wire_json_bytes(&fs::read(root.join(path))?, 32)?
            .as_object()?
            .clone();
        for period in [52_560, 52_561] {
            let Some(WireJsonValue::Object(params)) = policy.get_mut("consensus_replay") else {
                return Err("missing consensus policy".into());
            };
            params.insert("bip110_period_blocks".into(), json_u64(period));
            params.insert("bip110_started_start_height".into(), json_u64(0));
            params.insert("bip110_max_activation_height".into(), json_u64(2 * period));
            params.insert("bip110_active_duration_blocks".into(), json_u64(period));
            fs::write(
                tmp.path().join(path),
                serialize_pretty_json(&WireJsonValue::Object(policy.clone()))?,
            )?;
            let loaded = BacktestPolicy::load_from_repo(tmp.path(), path);
            if period == 52_560 {
                loaded?;
            } else {
                assert!(
                    matches!(loaded, Err(CliError::InvalidBacktestPolicy { detail, .. })
                    if detail.contains("bip110_period_blocks") && detail.contains("exceeds maximum 52560"))
                );
            }
        }
        Ok(())
    }

    #[test]
    fn backtest_exports_the_published_coalitions_without_extending_the_manifest()
    -> Result<(), Box<dyn std::error::Error>> {
        let _names = lock_staging_names();
        let tmp = StagingGuard::create_exclusive(&std::env::temp_dir())?;
        let root = Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../../..")
            .canonicalize()?;
        let out = tmp.path().join("backtest");
        let mut receipt = Vec::new();
        crate::run_cli_with_writer(
            &[
                "backtest".into(),
                "--repo-root".into(),
                root.to_str().ok_or("non-UTF-8 root")?.into(),
                "--output-dir".into(),
                out.to_str().ok_or("non-UTF-8 output")?.into(),
            ],
            &mut receipt,
        )?;
        assert_eq!(
            fs::read(out.join(COALITIONS_CSV))?,
            fs::read(root.join("paper/figures/inputs/engine-ablation-coalitions.csv"))?
        );
        assert_eq!(receipt, fs::read(out.join(BACKTEST_MANIFEST_FILE))?);
        assert!(!std::str::from_utf8(&receipt)?.contains(COALITIONS_CSV));
        verify_published_bundle(&out)?;
        Ok(())
    }

    fn sample_r10_row(
        miner: LegacyNamedMiner,
        net_debt_ex_btc_usd: Option<f64>,
        net_debt_after_btc_mark_usd: Option<f64>,
        gross_debt_to_cash_ratio: Option<f64>,
        active_hashrate_ehs: Option<f64>,
    ) -> MatchedMinerFilingContrastRow {
        MatchedMinerFilingContrastRow {
            miner,
            period_end_date_utc: String::from("2026-03-31"),
            accession_number: String::from("0000000000-26-000001"),
            released_at_ms: 1_772_323_200_000,
            model_capitulation_prob: 0.25,
            total_debt_usd: net_debt_ex_btc_usd.map(|v| v.max(0.0)),
            cash_and_equivalents_usd: Some(100.0),
            btc_treasury: Some(10.0),
            net_debt_ex_btc_usd,
            net_debt_after_btc_mark_usd,
            gross_debt_to_cash_ratio,
            active_hashrate_ehs,
            is_ai_pivot_cohort: false,
        }
    }

    #[test]
    fn r10_rank_rows_report_exact_non_null_sample_counts() -> Result<(), CliError> {
        let contrast = MatchedMinerFilingContrast {
            period_end_date_utc: String::from("2026-03-31"),
            evaluation_as_of_ms: 1_772_409_600_000,
            btc_mark_usd: Some(90_000.0),
            rows: vec![
                sample_r10_row(
                    LegacyNamedMiner::Wulf,
                    Some(10.0),
                    Some(5.0),
                    Some(1.5),
                    None,
                ),
                sample_r10_row(LegacyNamedMiner::Mara, Some(20.0), None, Some(2.0), None),
                sample_r10_row(LegacyNamedMiner::Riot, None, None, None, None),
            ],
            unmatched_miners: Vec::new(),
            spearman_vs_net_debt_ex_btc: Some(1.0),
            spearman_vs_net_debt_after_btc_mark: None,
            spearman_vs_debt_to_cash_ratio: Some(1.0),
            operational_ehs_disclosed_count: 0,
            operational_ehs_spearman: None,
        };
        let mut csv_rows = Vec::new();
        push_r10_filing_csv_detail(
            &mut csv_rows,
            "period_end_2026_03_31",
            "v2.0.0",
            "2026-03-31",
            "test",
            &contrast,
        )?;
        let find_count = |suffix: &str| {
            let target = format!("period_end_2026_03_31_{suffix}");
            csv_rows
                .iter()
                .find(|r| r.metric == target)
                .map(|r| r.sample_count)
                .expect("expected rank row")
        };
        assert_eq!(find_count("spearman_net_debt_ex_btc"), 2);
        assert_eq!(find_count("spearman_net_debt_after_btc_mark"), 1);
        assert_eq!(find_count("spearman_debt_to_cash_ratio"), 2);
        assert_eq!(find_count("spearman_operational_ehs"), 0);

        let mut no_mark = contrast;
        no_mark.btc_mark_usd = None;
        let mut no_mark_rows = Vec::new();
        push_r10_filing_csv_detail(
            &mut no_mark_rows,
            "period_end_2026_03_31",
            "v2.0.0",
            "2026-03-31",
            "test",
            &no_mark,
        )?;
        let mark_count = no_mark_rows
            .iter()
            .find(|r| r.metric == "period_end_2026_03_31_spearman_net_debt_after_btc_mark")
            .map(|r| r.sample_count)
            .expect("expected mark rank row");
        assert_eq!(mark_count, 0);
        Ok(())
    }

    #[cfg(unix)]
    #[test]
    fn fs_order_resolver_handles_symlink_dotdot_and_rejects_ambiguous_paths()
    -> Result<(), Box<dyn std::error::Error>> {
        let base = std::env::temp_dir().join(format!("powsec-fs-resolve-{}", std::process::id()));
        let _ = fs::remove_dir_all(&base);
        let dir_a = base.join("A");
        let dir_b_child = base.join("B").join("child");
        fs::create_dir_all(&dir_a)?;
        fs::create_dir_all(&dir_b_child)?;
        let link = dir_a.join("link");
        std::os::unix::fs::symlink(&dir_b_child, &link)?;

        let canon_b = fs::canonicalize(base.join("B"))?;
        let via_link = link.join("..").join("out");
        assert_eq!(resolve_path_fs_order(&via_link)?, canon_b.join("out"));

        let resolved_dest = validate_and_resolve_output_dir(&via_link)?;
        assert_eq!(resolved_dest.target, canon_b.join("out"));
        assert_eq!(resolved_dest.parent, canon_b);

        // `..` after a non-existent path component must be rejected with CliError::Usage.
        let bad_nonexistent = base.join("nonexistent").join("..").join("out");
        assert!(matches!(
            resolve_path_fs_order(&bad_nonexistent),
            Err(CliError::Usage { .. })
        ));
        assert!(matches!(
            validate_and_resolve_output_dir(&bad_nonexistent),
            Err(CliError::Usage { .. })
        ));

        // Dangling symlink followed by `..` must also be rejected.
        let dangling = dir_a.join("dangling");
        std::os::unix::fs::symlink(base.join("B").join("missing_child"), &dangling)?;
        assert!(matches!(
            validate_and_resolve_output_dir(&dangling.join("..").join("out")),
            Err(CliError::Usage { .. })
        ));

        // Terminal symlink destination must be refused.
        assert!(matches!(
            validate_and_resolve_output_dir(&link),
            Err(CliError::OutputIo { .. })
        ));

        // Explicit `.`, `..`, and trailing `/.` / `/..` must be refused with CliError::Usage.
        for bad_dir in [
            Path::new("."),
            Path::new(".."),
            Path::new("out/."),
            Path::new("out/.."),
            Path::new("out/./"),
        ] {
            assert!(
                matches!(
                    validate_and_resolve_output_dir(bad_dir),
                    Err(CliError::Usage { .. })
                ),
                "expected Usage for bad dir `{}`",
                bad_dir.display()
            );
        }

        // File target rejects trailing `/`, `/.`, `/..`, `.`, `..`.
        for bad_file in [
            Path::new("."),
            Path::new(".."),
            Path::new("copy.json/"),
            Path::new("copy.json/."),
            Path::new("copy.json/.."),
        ] {
            assert!(
                matches!(
                    resolve_output_file_path(bad_file),
                    Err(CliError::Usage { .. })
                ),
                "expected Usage for bad file `{}`",
                bad_file.display()
            );
        }

        // ENOTDIR traversal via regular file or symlink to regular file before `..` / `.` / child.
        let regular_file = base.join("regular");
        fs::write(&regular_file, b"not-a-dir")?;
        let link_to_regular = dir_a.join("link_to_regular");
        std::os::unix::fs::symlink(&regular_file, &link_to_regular)?;
        for bad in [
            regular_file.join("..").join("copy.json"),
            regular_file.join("..").join("out"),
            regular_file.join(".").join("copy.json"),
            regular_file.join("child"),
            link_to_regular.join("..").join("out"),
            link_to_regular.join("..").join("copy.json"),
            link_to_regular.join("child"),
        ] {
            assert!(
                matches!(resolve_output_file_path(&bad), Err(CliError::Usage { .. })),
                "expected Usage for ENOTDIR file path `{}`",
                bad.display()
            );
            assert!(
                matches!(
                    validate_and_resolve_output_dir(&bad),
                    Err(CliError::Usage { .. })
                ),
                "expected Usage for ENOTDIR dir path `{}`",
                bad.display()
            );
        }

        let _ = fs::remove_dir_all(&base);
        Ok(())
    }

    #[test]
    fn csv_and_json_preserve_missing_values_signed_numbers_and_quoting() {
        for (raw, expected) in [
            ("", ""),
            ("λ plain", "λ plain"),
            ("a,b", "\"a,b\""),
            ("x\"y", "\"x\"\"y\""),
            ("a\rb", "\"a\rb\""),
            ("a\nb", "\"a\nb\""),
            ("\"a,b\"\r\n", "\"\"\"a,b\"\"\r\n\""),
        ] {
            assert_eq!(csv_escape(raw), expected);
        }
        assert_eq!(fmt_csv_opt_usize(None), "");
        assert_eq!(fmt_csv_opt_usize(Some(0)), "0");
        assert_eq!(fmt_csv_opt_f64(None).unwrap(), "");
        assert_eq!(fmt_csv_opt_f64_or_empty(Some(-0.0)).unwrap(), "0");
        assert_eq!(fmt_csv_opt_f64_or_empty(None).unwrap(), "none");
        for v in [-12.25, 1.0_f64.next_up(), f64::MIN_POSITIVE] {
            assert_eq!(
                fmt_csv_opt_f64(Some(v))
                    .unwrap()
                    .parse::<f64>()
                    .unwrap()
                    .to_bits(),
                v.to_bits()
            );
            assert_eq!(
                json_opt_f64(Some(v))
                    .unwrap()
                    .as_f64_finite()
                    .unwrap()
                    .to_bits(),
                v.to_bits()
            );
        }
        for invalid in [f64::INFINITY, f64::NEG_INFINITY, f64::NAN] {
            assert!(fmt_csv_opt_f64(Some(invalid)).is_err());
            assert!(fmt_csv_opt_f64_or_empty(Some(invalid)).is_err());
            assert!(
                fmt_csv_f64(invalid)
                    .unwrap_err()
                    .to_string()
                    .contains("to CSV")
            );
            assert!(
                json_opt_f64(Some(invalid))
                    .unwrap_err()
                    .to_string()
                    .contains("to JSON")
            );
        }
        assert_eq!(
            json_num_f64(-0.0)
                .unwrap()
                .as_f64_finite()
                .unwrap()
                .to_bits(),
            0
        );
        for missing in [
            json_opt_f64(None).unwrap(),
            json_opt_i64(None),
            json_opt_u64(None),
            json_opt_str(None),
        ] {
            assert_eq!(missing, WireJsonValue::Null);
        }
        assert_eq!(json_opt_str(Some("")), WireJsonValue::String(String::new()));
        assert_eq!(
            json_opt_i64(Some(i64::MIN)),
            WireJsonValue::Number(WireJsonNumber::SignedInt(i64::MIN))
        );
        assert_eq!(
            json_i64(0),
            WireJsonValue::Number(WireJsonNumber::UnsignedInt(0))
        );
        assert_eq!(
            json_opt_u64(Some(u64::MAX)),
            WireJsonValue::Number(WireJsonNumber::UnsignedInt(u64::MAX))
        );
        assert_eq!(
            serialize_pretty_json(&json_bool(true)).unwrap().trim(),
            "true"
        );
        assert_eq!(
            bt_err("broken").to_string(),
            "Backtest execution error: broken"
        );
    }

    #[test]
    fn calendar_conversion_handles_pre_epoch_leap_eras_and_fractional_seconds() {
        for (ms, expected) in [
            (-62_167_219_200_000, "0000-01-01T00:00:00Z"),
            (-62_162_035_200_000, "0000-03-01T00:00:00Z"),
            (-2_203_891_200_000, "1900-03-01T00:00:00Z"),
            (-1, "1969-12-31T23:59:59.999Z"),
            (0, "1970-01-01T00:00:00Z"),
            (951_782_400_001, "2000-02-29T00:00:00.001Z"),
            (951_827_696_789, "2000-02-29T12:34:56.789Z"),
            (4_107_542_400_000, "2100-03-01T00:00:00Z"),
        ] {
            assert_eq!(format_unix_ms_rfc3339_utc(ms), expected);
        }
    }

    #[test]
    fn ablation_axes_have_stable_ordered_slugs() {
        assert_eq!(
            AblationEngineId::ALL.map(engine_slug),
            [
                "e1_discrete_daa",
                "e2_ai_equity_beta",
                "e3_cohort_pool_routing",
                "e4_elastic_fee_eviction",
                "e5_depth_and_corporate_gate",
            ]
        );
        assert_eq!(
            AblationEstimand::ALL.map(estimand_slug),
            [
                "hashrate_survival_exceedance",
                "min_active_hashrate_fraction",
                "peak_epoch_duration_seconds",
                "max_log_price_drawdown",
                "terminal_log_btc_price",
                "total_fee_revenue_btc",
                "permanently_insolvent_cohort_fraction",
                "corporate_equity_wipeout_rate",
                "peak_entity_hhi_lb",
            ]
        );
    }

    #[test]
    fn csv_confidence_rows_match_json_endpoints_and_keep_legacy_fields_blank() {
        let ci = BootstrapConfidenceInterval {
            lower: -0.75,
            upper: 0.125,
        };
        let mut rows = Vec::new();
        let status = LegacyCalendarStatus::NotApplicable { reason: "no data" };
        push_legacy_na_row(&mut rows, "R5", &status);
        push_ci_row(&mut rows, "R5", "mean", 0.95, ci, "interval");
        assert_eq!(rows.len(), 2);
        let legacy = &rows[0];
        assert_eq!(legacy.note, "no data");
        assert_eq!(legacy.status, "not_applicable");
        assert_eq!(legacy.ci_confidence_level, None);
        assert_eq!((legacy.ci_lower, legacy.ci_upper), (None, None));
        let row = &rows[1];
        assert_eq!(row.status, "bootstrap_ci");
        assert_eq!(row.ci_confidence_level, Some(0.95));
        let json = ci_to_json(ci).unwrap();
        let obj = json.as_object().unwrap();
        for (key, value, text) in [
            ("lower", row.ci_lower, "-0.75"),
            ("upper", row.ci_upper, "0.125"),
        ] {
            assert_eq!(fmt_csv_opt_f64(value).unwrap(), text);
            assert_eq!(obj[key], json_opt_f64(value).unwrap());
        }
        assert!(
            ci_to_json(BootstrapConfidenceInterval {
                upper: f64::NAN,
                ..ci
            })
            .is_err()
        );
    }

    #[test]
    fn lock_labels_preserve_safe_ascii_and_replace_each_unsafe_character() {
        assert_eq!(sanitize_lock_label(""), "output");
        assert_eq!(sanitize_lock_label("A0-z_9.λ /"), "A0-z_9.___");
    }

    #[test]
    fn design_and_cadence_serialization_distinguishes_all_axes() {
        assert_eq!(
            design_mode_slug(AblationDesignMode::LeaveOneAndTwoOut17),
            "leave_one_and_two_out_17"
        );
        assert_eq!(
            design_mode_slug(AblationDesignMode::FullFactorial32),
            "full_factorial_32"
        );
        let status = LegacyCalendarStatus::NotApplicable {
            reason: "no reference",
        };
        let legacy = legacy_calendar_status_to_json(&status);
        assert_eq!(
            legacy.as_object().unwrap()["reason"].as_str().unwrap(),
            "no reference"
        );
        assert_eq!(legacy_calendar_reason(&status), "no reference");
        let axes = [
            (
                CadenceKind::OrdinalStep {
                    start_step: 7,
                    end_step: 19,
                },
                r#"{"kind":"ordinal_step","start_step":7,"end_step":19}"#,
            ),
            (
                CadenceKind::UtcCalendarDay {
                    start_date_utc: "a".into(),
                    end_date_utc: "b".into(),
                },
                r#"{"kind":"utc_calendar_day","start_date_utc":"a","end_date_utc":"b"}"#,
            ),
            (
                CadenceKind::ActiveMarketSession {
                    start_date_utc: "a".into(),
                    end_date_utc: "b".into(),
                    calendar_days: 7,
                    inactive_days: 2,
                },
                r#"{"kind":"active_market_session","start_date_utc":"a","end_date_utc":"b","calendar_days":7,"inactive_days":2}"#,
            ),
        ];
        for (axis, expected) in axes {
            assert_eq!(
                cadence_kind_to_json(&axis),
                parse_wire_json_bytes(expected.as_bytes(), 3).unwrap()
            );
        }
    }

    #[test]
    fn terminal_path_checks_do_not_confuse_suffixes_with_directory_components() {
        for raw in [
            ".", "..", "/.", "/..", "a/.", "a/..", "a/.///", "a/../", "/",
        ] {
            let path = Path::new(raw);
            assert!(raw_path_implies_directory(path), "{raw}");
            for file in [true, false] {
                assert!(validate_raw_path_syntax(path, file).is_err(), "{raw}");
            }
        }
        assert!(!raw_path_implies_directory(Path::new("")));
        for raw in [
            "a", "ab", "a.", "a..", "a/.b", "a/..b", "a/b.", "a/...", "a/./b",
        ] {
            let path = Path::new(raw);
            assert!(!raw_path_implies_directory(path), "{raw}");
            for file in [true, false] {
                validate_raw_path_syntax(path, file).unwrap();
            }
        }
        assert!(validate_raw_path_syntax(Path::new("a///"), false).is_ok());
        assert!(validate_raw_path_syntax(Path::new("a///"), true).is_err());
        assert_eq!(sanitize_lock_label(""), "output");
        assert_eq!(sanitize_lock_label("ab-9._ λ/"), "ab-9.____");
    }

    #[test]
    fn staged_bytes_must_match_size_and_digest() {
        assert!(staged_bytes_match(b"abc", b"abc"));
        assert!(!staged_bytes_match(b"abc", b"abx"));
        assert!(!staged_bytes_match(b"abc", b"ab"));
    }

    #[test]
    fn bundle_verifier_rejects_malformed_entries_and_same_size_tampering()
    -> Result<(), Box<dyn std::error::Error>> {
        let _names = lock_staging_names();
        let dir = std::env::temp_dir().join(format!("powsec-verify-{}", std::process::id()));
        fs::create_dir(&dir)?;
        let manifest = dir.join(BACKTEST_MANIFEST_FILE);
        assert!(matches!(
            verify_published_bundle(&dir),
            Err(CliError::OutputIo { .. })
        ));
        let reject = |body: &str, reason: &str| {
            fs::write(&manifest, body).unwrap();
            let err = verify_published_bundle(&dir).unwrap_err();
            assert!(err.to_string().contains(reason), "{err}");
        };
        for (body, reason) in [
            ("{", "failed parsing"),
            ("[]", "root must"),
            ("{}", "missing `artifacts`"),
            (r#"{"artifacts":[]}"#, "count mismatch"),
        ] {
            reject(body, reason);
        }
        let wrap = |entries: Vec<&str>| format!(r#"{{"artifacts":[{}]}}"#, entries.join(","));
        for count in [10, 12] {
            reject(
                &wrap(vec!["null"; count]),
                &format!("expected 11, found {count}"),
            );
        }
        for (entry, reason) in [
            ("false", "entry must"),
            ("{}", "missing `file`"),
            (r#"{"file":"x","bytes":1.0}"#, "missing `bytes`"),
            (r#"{"file":"x","bytes":1}"#, "missing `sha256`"),
            (
                r#"{"file":"x","bytes":1,"sha256":"00"}"#,
                "failed reading published artifact",
            ),
        ] {
            reject(&wrap(vec![entry; BACKTEST_ARTIFACT_FILES.len()]), reason);
        }
        let entries: Vec<_> = BACKTEST_ARTIFACT_FILES
            .iter()
            .map(|name| {
                fs::write(dir.join(name), b"x").unwrap();
                format!(
                    r#"{{"file":"{name}","bytes":1,"sha256":"{}"}}"#,
                    sha256_hex(b"x")
                )
            })
            .collect();
        let valid = wrap(entries.iter().map(String::as_str).collect());
        fs::write(&manifest, &valid)?;
        verify_published_bundle(&dir)?;
        let last = dir.join(BACKTEST_ARTIFACT_FILES.last().unwrap());
        fs::write(&last, b"xx")?;
        reject(&valid, "size mismatch");
        fs::write(&last, b"z")?;
        reject(&valid, "SHA-256 mismatch");
        assert!(write_and_sync_file(&dir, b"x").is_err());
        assert!(StagingGuard::create_exclusive(&last).is_err());
        let stage = StagingGuard::create_exclusive(&dir)?;
        let path = stage.path().to_owned();
        assert!(path.is_dir());
        drop(stage);
        assert!(!path.exists());
        fs::remove_dir_all(dir)?;
        Ok(())
    }

    #[test]
    fn scores_and_intervals_keep_each_quantile_in_its_own_column() -> Result<(), CliError> {
        let scores = ForecastScores {
            count: 8,
            rmse: 4.0,
            mean_pinball: [1.0, 2.0, 3.0],
            exceedance: [0.875, 0.5, 0.0],
        };
        let interval = |lower| BootstrapConfidenceInterval {
            lower,
            upper: lower + 0.125,
        };
        let forecast = ForecastBootstrapConfidenceIntervals {
            rmse: interval(scores.rmse),
            mean_pinball: scores.mean_pinball.map(interval),
            exceedance: scores.exceedance.map(interval),
        };
        let concentration = ConcentrationBootstrapConfidenceIntervals {
            rmse: forecast.rmse,
            mean_pinball: forecast.mean_pinball,
        };
        let score_json = scores_to_json(&scores)?;
        let full_json = forecast_bs_ci_to_json(&forecast, 0.95)?;
        let reduced_json = concentration_bs_ci_to_json(&concentration, 0.9)?;
        let score = score_json.as_object().unwrap();
        let full = full_json.as_object().unwrap();
        let reduced = reduced_json.as_object().unwrap();
        assert_eq!((score.len(), full.len(), reduced.len()), (8, 8, 5));
        assert_eq!(score["count"], json_u64(8));
        assert_eq!(full["confidence_level"], json_num_f64(0.95)?);
        assert_eq!(reduced["confidence_level"], json_num_f64(0.9)?);
        for (key, value) in [
            ("rmse", 4.0),
            ("mean_pinball_q05", 1.0),
            ("mean_pinball_q50", 2.0),
            ("mean_pinball_q95", 3.0),
            ("exceedance_q05", 0.875),
            ("exceedance_q50", 0.5),
            ("exceedance_q95", 0.0),
        ] {
            assert_eq!(score[key], json_num_f64(value)?);
            let bounds = full[key].as_object().unwrap();
            assert_eq!(bounds["lower"], json_num_f64(value)?);
            assert_eq!(bounds["upper"], json_num_f64(value + 0.125)?);
            if key.starts_with("exceedance") {
                assert!(!reduced.contains_key(key));
            } else {
                assert_eq!(reduced[key], full[key]);
            }
        }
        for bad in [f64::NAN, f64::INFINITY, f64::NEG_INFINITY] {
            assert!(forecast_bs_ci_to_json(&forecast, bad).is_err());
            assert!(concentration_bs_ci_to_json(&concentration, bad).is_err());
            assert!(
                scores_to_json(&ForecastScores {
                    rmse: bad,
                    ..scores
                })
                .is_err()
            );
            for i in 0..3 {
                let mut s = scores;
                s.mean_pinball[i] = bad;
                assert!(scores_to_json(&s).is_err());
                let mut s = scores;
                s.exceedance[i] = bad;
                assert!(scores_to_json(&s).is_err());
                let mut f = forecast;
                f.exceedance[i].lower = bad;
                assert!(forecast_bs_ci_to_json(&f, 0.95).is_err());
                let mut c = concentration;
                c.mean_pinball[i].upper = bad;
                assert!(concentration_bs_ci_to_json(&c, 0.95).is_err());
            }
        }
        Ok(())
    }

    #[test]
    fn filing_and_mark_status_preserve_disclosed_zeroes_and_absent_values() -> Result<(), CliError>
    {
        use LegacyNamedMiner::{Mara, Riot, Wulf};
        let mut contrast = MatchedMinerFilingContrast {
            period_end_date_utc: "2026-03-31".into(),
            evaluation_as_of_ms: 0,
            btc_mark_usd: None,
            rows: vec![
                sample_r10_row(Mara, None, Some(0.0), None, Some(0.0)),
                sample_r10_row(Riot, Some(0.0), None, Some(0.0), None),
            ],
            unmatched_miners: vec![Wulf],
            spearman_vs_net_debt_ex_btc: Some(0.0),
            spearman_vs_net_debt_after_btc_mark: None,
            spearman_vs_debt_to_cash_ratio: Some(-0.5),
            operational_ehs_disclosed_count: 1,
            operational_ehs_spearman: None,
        };
        let json = filing_contrast_to_json(&contrast)?;
        let root = json.as_object().unwrap();
        let zero = json_num_f64(0.0)?;
        assert_eq!(root["btc_mark_usd"], WireJsonValue::Null);
        assert_eq!(root["matched_rows_count"], json_u64(2));
        assert_eq!(root["operational_ehs_disclosed_count"], json_u64(1));
        assert_eq!(root["operational_ehs_spearman"], WireJsonValue::Null);
        assert_eq!(root["spearman_vs_net_debt_ex_btc"], zero);
        assert_eq!(
            root["spearman_vs_net_debt_after_btc_mark"],
            WireJsonValue::Null
        );
        assert_eq!(root["spearman_vs_debt_to_cash_ratio"], json_num_f64(-0.5)?);
        assert_eq!(
            root["unmatched_miners"],
            WireJsonValue::Array(vec![json_str("WULF")])
        );
        let rows = root["rows"].as_array().unwrap();
        let first = rows[0].as_object().unwrap();
        let second = rows[1].as_object().unwrap();
        assert_eq!(first["ticker"], json_str("MARA"));
        assert_eq!(second["miner"], json_str("RIOT"));
        for key in ["net_debt_after_btc_mark_usd", "active_hashrate_ehs"] {
            assert_eq!(first[key], zero);
            assert_eq!(second[key], WireJsonValue::Null);
        }
        for key in [
            "net_debt_ex_btc_usd",
            "total_debt_usd",
            "gross_debt_to_cash_ratio",
        ] {
            assert_eq!(first[key], WireJsonValue::Null);
            assert_eq!(second[key], zero);
        }
        let evaluated = mark_status_to_json(&PriceBinAtMarkStatus::Evaluated(contrast.clone()))?;
        let obj = evaluated.as_object().unwrap();
        assert_eq!(obj.len(), 2);
        assert_eq!(obj["status"], json_str("evaluated"));
        assert_eq!(obj["contrast"], json);
        contrast.btc_mark_usd = Some(0.0);
        assert_eq!(
            filing_contrast_to_json(&contrast)?.as_object().unwrap()["btc_mark_usd"],
            zero
        );
        contrast.rows[1].active_hashrate_ehs = Some(f64::NAN);
        assert!(mark_status_to_json(&PriceBinAtMarkStatus::Evaluated(contrast)).is_err());
        let missing = |mark_btc_usd| {
            mark_status_to_json(&PriceBinAtMarkStatus::UnpopulatedMarkBin {
                bin_index: 0,
                mark_btc_usd,
            })
        };
        let json = missing(0.0)?;
        let obj = json.as_object().unwrap();
        assert_eq!(obj.len(), 3);
        assert_eq!(obj["status"], json_str("unpopulated_mark_bin"));
        assert_eq!(obj["bin_index"], json_u64(0));
        assert_eq!(obj["mark_btc_usd"], zero);
        assert!(missing(f64::INFINITY).is_err());
        Ok(())
    }

    #[test]
    fn staging_retries_a_taken_name_without_claiming_the_existing_directory()
    -> Result<(), Box<dyn std::error::Error>> {
        let _names = lock_staging_names();
        let temp = StagingGuard::create_exclusive(&std::env::temp_dir())?;
        let root = temp.path();
        let seq = STAGING_DIR_SEQ.load(Ordering::Relaxed);
        let name = |n| root.join(format!(".powsec-staging-{}-{n}", std::process::id()));
        fs::create_dir(name(seq))?;
        let sentinel = name(seq).join("sentinel");
        fs::write(&sentinel, b"keep")?;
        let staging = StagingGuard::create_exclusive(root)?;
        assert_eq!(staging.path(), name(seq + 1));
        drop(staging);
        assert!(!name(seq + 1).try_exists()?);
        assert_eq!(fs::read(&sentinel)?, b"keep");
        let failed = StagingGuard::create_exclusive(&sentinel);
        assert!(
            matches!(failed, Err(CliError::OutputIo { destination, detail })
            if Path::new(&destination).parent() == Some(sentinel.as_path())
                && detail.contains("failed to create exclusive staging directory"))
        );
        assert_eq!(STAGING_DIR_SEQ.load(Ordering::Relaxed), seq + 3);
        Ok(())
    }

    #[cfg(unix)]
    #[test]
    fn resolver_spends_one_hop_per_followed_link_and_checks_directory_suffixes()
    -> Result<(), Box<dyn std::error::Error>> {
        use std::os::unix::fs::symlink;
        let _names = lock_staging_names();
        let temp = StagingGuard::create_exclusive(&std::env::temp_dir())?;
        let root = fs::canonicalize(temp.path())?;
        let link = root.join("link");
        let real = root.join("real");
        fs::create_dir(&real)?;
        symlink("real/", root.join("via"))?;
        symlink("via", &link)?;
        assert_eq!(
            resolve_path_fs_order_core(&link, false, 0)?,
            (link.clone(), vec![], true)
        );
        for follow in [true, false] {
            let path = if follow {
                link.clone()
            } else {
                link.join("copy")
            };
            assert!(matches!(resolve_path_fs_order_core(&path, follow, 1),
                Err(CliError::Usage { detail }) if detail.contains("resolution limit")));
            let tail = if follow {
                vec![]
            } else {
                vec![String::from("copy")]
            };
            assert_eq!(
                resolve_path_fs_order_core(&path, follow, 2)?,
                (real.clone(), tail, false)
            );
        }
        let dangling = root.join("dangling");
        symlink("absent/", &dangling)?;
        assert!(matches!(resolve_path_fs_order_core(&dangling, true, 1),
            Err(CliError::Usage { detail }) if detail.contains("requires an existing directory")));
        Ok(())
    }

    #[test]
    fn staging_guard_only_removes_its_own_armed_directory() -> Result<(), Box<dyn std::error::Error>>
    {
        let _names = lock_staging_names();
        let root = std::env::temp_dir().join(format!("powsec-guard-{}", std::process::id()));
        fs::create_dir(&root)?;
        assert!(
            matches!(StagingGuard::create_exclusive(&root.join("absent")), Err(CliError::OutputIo { detail, .. }) if detail.contains("exclusive staging directory"))
        );
        let keep = StagingGuard::create_exclusive(&root)?;
        let kept = keep.path().to_owned();
        fs::write(kept.join("payload"), b"kept")?;
        let discarded = {
            let guard = StagingGuard::create_exclusive(&root)?;
            assert_ne!(guard.path(), kept);
            assert_eq!(guard.path().parent(), Some(root.as_path()));
            fs::create_dir(guard.path().join("nested"))?;
            fs::write(guard.path().join("nested/payload"), b"discarded")?;
            guard.path().to_owned()
        };
        assert!(!discarded.try_exists()?);
        keep.disarm();
        assert_eq!(fs::read(kept.join("payload"))?, b"kept");
        fs::remove_dir_all(root)?;
        Ok(())
    }

    #[test]
    fn output_target_checks_distinguish_missing_parents_files_and_occupied_directories()
    -> Result<(), Box<dyn std::error::Error>> {
        let _names = lock_staging_names();
        let temp = StagingGuard::create_exclusive(&std::env::temp_dir())?;
        let root = fs::canonicalize(temp.path())?;
        let file = root.join("payload");
        write_and_sync_file(&file, b"original")?;
        assert!(write_and_sync_file(&file, b"changed").is_err());
        assert_eq!(fs::read(&file)?, b"original");
        let child = file.join("child");
        let missing = root.join("absent");
        for (component, reason) in [
            (&missing, "non-existent"),
            (&file, "non-directory"),
            (&child, "non-directory"),
        ] {
            assert!(
                matches!(ensure_traversable_dir(component,&child),Err(CliError::Usage{detail}) if detail.contains(reason) && detail.contains(&component.display().to_string()))
            );
        }
        for (path, reason) in [
            (
                fs::canonicalize(std::env::current_dir()?)?,
                "current working directory",
            ),
            (root.clone(), "non-empty directory"),
            (file, "not a directory"),
            (child, "failed inspecting"),
        ] {
            assert!(
                matches!(validate_resolved_target_installable(&path),Err(CliError::OutputIo{destination,detail}) if destination==path.display().to_string() && detail.contains(reason)),
                "{reason}"
            );
        }
        assert!(
            matches!(resolve_path_fs_order_core(Path::new(""),false,0),Err(CliError::Usage{detail}) if detail=="path must not be empty")
        );
        assert!(
            matches!(validate_and_resolve_output_dir(&missing.join("out")),Err(CliError::OutputIo{detail,..}) if detail.contains("does not exist"))
        );
        let resolved = validate_and_resolve_output_dir(&missing)?;
        assert_eq!(resolved.parent, root);
        assert_eq!(resolved.target, missing);
        assert_eq!(resolved.dir_name, "absent");
        fs::create_dir(&missing)?;
        assert_eq!(validate_and_resolve_output_dir(&missing)?.target, missing);
        Ok(())
    }

    #[cfg(unix)]
    #[test]
    fn installability_rejects_live_and_dangling_links_before_following_them()
    -> Result<(), Box<dyn std::error::Error>> {
        let _names = lock_staging_names();
        let temp = StagingGuard::create_exclusive(&std::env::temp_dir())?;
        let target = temp.path().join("real");
        let link = temp.path().join("alias");
        std::os::unix::fs::symlink(&target, &link)?;
        for exists in [false, true] {
            if exists {
                fs::create_dir(&target)?;
            }
            assert!(
                matches!(validate_resolved_target_installable(&link),Err(CliError::OutputIo{detail,..}) if detail.ends_with("must not be a symlink"))
            );
            assert!(
                matches!(validate_and_resolve_output_dir(&link),Err(CliError::OutputIo{detail,..}) if detail.ends_with("must not be a symlink"))
            );
        }
        assert!(raw_path_implies_directory(Path::new("ab/..")));
        assert!(raw_path_implies_directory(Path::new("ab/.")));
        assert!(!raw_path_implies_directory(Path::new("ab..")));
        assert!(validate_raw_path_syntax(Path::new("ab/.."), false).is_err());
        assert!(validate_raw_path_syntax(Path::new("ab/."), true).is_err());

        use std::os::unix::fs::PermissionsExt;
        let locked = temp.path().join("locked_dir");
        fs::create_dir(&locked)?;
        fs::set_permissions(&locked, fs::Permissions::from_mode(0o000))?;
        let perm_blocked = fs::metadata(locked.join("probe"))
            .is_err_and(|e| e.kind() == ErrorKind::PermissionDenied);
        let trav_res = ensure_traversable_dir(&locked.join("sub"), &locked.join("sub/leaf"));
        let res_core = resolve_path_fs_order_core(&locked.join("child"), false, 4);
        fs::set_permissions(&locked, fs::Permissions::from_mode(0o700))?;
        if perm_blocked {
            assert!(matches!(trav_res, Err(CliError::OutputIo { .. })));
            assert!(matches!(res_core, Err(CliError::OutputIo { .. })));
        }
        Ok(())
    }

    #[test]
    fn publishing_cleans_failed_staging_and_never_replaces_an_installed_bundle()
    -> Result<(), Box<dyn std::error::Error>> {
        let _names = lock_staging_names();
        let temp = StagingGuard::create_exclusive(&std::env::temp_dir())?;
        let root = temp.path();
        let lock = root.join(".powsec-publish-results.lock");
        let out = root.join("results");
        fs::create_dir(&lock)?;
        let publish = |files: &[(&str, &[u8])]| publish_backtest_bundle_atomic(&out, files, "{}\n");
        assert!(
            matches!(publish(&[]),Err(CliError::OutputIo{detail,..}) if detail.contains("opening publish lock"))
        );
        fs::remove_dir(&lock)?;
        assert!(matches!(
            publish(&[("a", b"one"), ("a", b"two")]),
            Err(CliError::OutputIo { .. })
        ));
        assert!(!out.try_exists()?);
        assert!(lock.is_file());
        assert_eq!(fs::read_dir(root)?.count(), 1);
        publish(&[("a", b"one"), ("b", b"two")])?;
        assert!(
            matches!(publish(&[("a",b"changed")]),Err(CliError::OutputIo{detail,..}) if detail.contains("non-empty"))
        );
        assert_eq!(fs::read(out.join("a"))?, b"one");
        assert_eq!(fs::read(out.join("b"))?, b"two");
        assert_eq!(fs::read(out.join(BACKTEST_MANIFEST_FILE))?, b"{}\n");
        Ok(())
    }

    fn evaluation(inference: CadenceInferenceReport) -> CalendarSeriesEvaluation {
        CalendarSeriesEvaluation {
            evaluated_pairs: 3,
            scores: ForecastScores {
                count: 3,
                rmse: 1.5,
                mean_pinball: [1., 2., 3.],
                exceedance: [1., 0.5, 0.],
            },
            inference,
        }
    }

    #[test]
    fn verified_inference_keeps_loss_and_estimator_columns_separate() -> Result<(), CliError> {
        use powsec_core::scorecard::MeanLossStandardErrors;
        let errors = |[squared_error, pinball_05, pinball_50, pinball_95]: [f64; 4]| {
            MeanLossStandardErrors {
                squared_error,
                pinball_05,
                pinball_50,
                pinball_95,
            }
        };
        let mut eval = evaluation(CadenceInferenceReport::Verified {
            cadence: CadenceKind::OrdinalStep {
                start_step: 7,
                end_step: 9,
            },
            step_count: 3,
            newey_west_se: errors([1., 2., 3., 4.]),
            stationary_bootstrap_se: errors([5., 6., 7., 8.]),
        });
        let mut rows = Vec::new();
        push_eval_row(&mut rows, "R1", "metric", &eval, "note");
        let r = &rows[0];
        assert_eq!(
            (
                r.cadence_status,
                r.cadence_kind,
                r.cadence_gap_count,
                r.note.as_str()
            ),
            ("verified", "ordinal_step", Some(0), "note")
        );
        assert_eq!(
            [
                r.nw_mse_se,
                r.nw_p05_se,
                r.nw_p50_se,
                r.nw_p95_se,
                r.bs_mse_se,
                r.bs_p05_se,
                r.bs_p50_se,
                r.bs_p95_se
            ],
            [1., 2., 3., 4., 5., 6., 7., 8.].map(Some)
        );
        let json = series_eval_to_json(&eval)?;
        let root = json.as_object().unwrap();
        assert_eq!(root["evaluated_pairs"], json_u64(3));
        let inf = root["inference"].as_object().unwrap();
        assert_eq!(inf["step_count"], json_u64(3));
        assert_eq!(inf["missing_active_slots"], json_u64(0));
        for (key, values) in [
            ("newey_west_se", [1., 2., 3., 4.]),
            ("stationary_bootstrap_se", [5., 6., 7., 8.]),
        ] {
            let fields = inf[key].as_object().unwrap();
            for (name, value) in ["squared_error", "pinball_q05", "pinball_q50", "pinball_q95"]
                .into_iter()
                .zip(values)
            {
                assert_eq!(fields[name], json_num_f64(value)?);
            }
        }
        if let CadenceInferenceReport::Verified {
            stationary_bootstrap_se,
            ..
        } = &mut eval.inference
        {
            stationary_bootstrap_se.pinball_95 = f64::INFINITY;
        }
        assert!(series_eval_to_json(&eval).is_err());
        Ok(())
    }

    #[test]
    fn broken_and_irregular_rows_distinguish_missing_slots_from_interval_counts()
    -> Result<(), CliError> {
        let broken = evaluation(CadenceInferenceReport::BrokenCadence {
            error: powsec_core::cadence::CadenceError::CalendarDayGap {
                index: 2,
                missing_days: 4,
            },
            missing_active_slots: 4,
            detail: "gap, \"daily\"".into(),
        });
        let irregular = evaluation(CadenceInferenceReport::IrregularDisclosureIntervals {
            interval_count: 3,
            detail: "no\ncadence".into(),
        });
        let mut rows = Vec::new();
        for (eval, status, key, count) in [
            (&broken, "broken_cadence", "missing_active_slots", 4),
            (&irregular, "irregular_intervals", "interval_count", 3),
        ] {
            push_eval_row(&mut rows, "R2", "loss", eval, "source");
            let json = series_eval_to_json(eval)?;
            let inf = json.as_object().unwrap()["inference"].as_object().unwrap();
            assert_eq!(inf["status"], json_str(status));
            assert_eq!(inf[key], json_u64(count));
            assert_eq!(inf["newey_west_se"], WireJsonValue::Null);
            assert_eq!(inf["stationary_bootstrap_se"], WireJsonValue::Null);
            assert_eq!(inf.contains_key("error"), key == "missing_active_slots");
        }
        assert_eq!(rows.len(), 2);
        assert_eq!(
            (rows[0].cadence_gap_count, rows[1].cadence_gap_count),
            (Some(4), None)
        );
        assert_eq!(
            csv_escape(&rows[0].note),
            r#""source; CalendarDayGap { index: 2, missing_days: 4 }: gap, ""daily""""#
        );
        assert_eq!(csv_escape(&rows[1].note), "\"source; no\ncadence\"");
        Ok(())
    }

    #[test]
    fn curve_json_preserves_empty_bins_skips_and_signed_endpoint_differences()
    -> Result<(), Box<dyn std::error::Error>> {
        use powsec_core::legacy_matching::{
            PriceBinGrid, PriceBinGridPolicy, PriceOutcomeSample, bin_conditional_means,
            compare_binned_conditional_curves,
        };
        let grid = PriceBinGrid::from_policy(PriceBinGridPolicy {
            lower_bound_usd: 10.,
            bin_width_usd: 5.,
            bin_count: 6,
        })?;
        let curve = |pairs: &[(f64, f64)]| {
            bin_conditional_means(
                &grid,
                &pairs
                    .iter()
                    .map(|&(btc_price_usd, outcome)| PriceOutcomeSample {
                        btc_price_usd,
                        outcome,
                    })
                    .collect::<Vec<_>>(),
            )
        };
        let mut candidate = curve(&[
            (9., 1.),
            (10., 4.),
            (15., 3.),
            (35., 1.),
            (40., 3.),
            (41., 8.),
            (42., 8.),
        ])?;
        let reference = curve(&[(10., 2.), (20., 1.), (25., 1.), (40., 5.)])?;
        let json = binned_curve_to_json(&candidate)?;
        let m = json.as_object()?;
        assert_eq!(
            [
                &m["in_grid_count"],
                &m["below_grid_count"],
                &m["above_grid_count"]
            ],
            [&json_u64(4), &json_u64(1), &json_u64(2)]
        );
        let bins = m["bins"].as_array()?;
        assert_eq!(bins.len(), 6);
        assert_eq!(
            bins[4].as_object()?["conditional_mean"],
            WireJsonValue::Null
        );
        assert_eq!(bins[4].as_object()?["upper_inclusive"], json_bool(false));
        let last = bins[5].as_object()?;
        assert_eq!(last["upper_inclusive"], json_bool(true));
        assert_eq!(last["sample_count"], json_u64(2));
        assert_eq!(last["conditional_mean"], json_num_f64(2.)?);
        let mut comparison = compare_binned_conditional_curves(&candidate, &reference)?;
        let json = matched_curve_to_json(&comparison)?;
        let m = json.as_object()?;
        for (key, n) in [
            ("matched_bin_count", 2),
            ("skipped_candidate_only_bins", 1),
            ("skipped_reference_only_bins", 2),
            ("skipped_both_empty_bins", 1),
        ] {
            assert_eq!(m[key], json_u64(n));
        }
        assert_eq!(m["mean_signed_difference"], json_num_f64(-0.5)?);
        let last = m["matched_bins"].as_array()?[1].as_object()?;
        assert_eq!(last["bin_index"], json_u64(5));
        assert_eq!(last["signed_difference"], json_num_f64(-3.)?);
        assert_eq!(last["candidate_count"], json_u64(2));
        assert_eq!(last["reference_count"], json_u64(1));
        candidate.bins[5].conditional_mean = Some(f64::NAN);
        assert!(binned_curve_to_json(&candidate).is_err());
        comparison.matched_bins[1].signed_difference = f64::INFINITY;
        assert!(matched_curve_to_json(&comparison).is_err());
        Ok(())
    }

    #[test]
    fn manifest_collision_rolls_back_before_install_into_empty_directory()
    -> Result<(), Box<dyn std::error::Error>> {
        let _names = lock_staging_names();
        let temp = StagingGuard::create_exclusive(&std::env::temp_dir())?;
        let out = temp.path().join("bundle");
        fs::create_dir(&out)?;
        let payloads = [
            ("first", b"hello".as_slice()),
            (BACKTEST_MANIFEST_FILE, b"duplicate"),
        ];
        assert!(
            matches!(publish_backtest_bundle_atomic(&out,&payloads,"{}"),Err(CliError::OutputIo { destination,.. }) if destination.ends_with(BACKTEST_MANIFEST_FILE))
        );
        assert_eq!(fs::read_dir(&out)?.count(), 0);
        assert_eq!(fs::read_dir(temp.path())?.count(), 2);
        publish_backtest_bundle_atomic(&out, &payloads[..1], "{}")?;
        assert_eq!(fs::read(out.join("first"))?, b"hello");
        assert_eq!(fs::read(out.join(BACKTEST_MANIFEST_FILE))?, b"{}");
        Ok(())
    }

    #[cfg(unix)]
    #[test]
    fn published_artifact_link_to_changed_or_missing_content_fails_verification()
    -> Result<(), Box<dyn std::error::Error>> {
        let _names = lock_staging_names();
        let temp = StagingGuard::create_exclusive(&std::env::temp_dir())?;
        let out = temp.path().join("bundle");
        let entries = BACKTEST_ARTIFACT_FILES
            .iter()
            .map(|file| {
                format!(
                    r#"{{"file":"{file}","bytes":3,"sha256":"{}"}}"#,
                    sha256_hex(b"abc")
                )
            })
            .collect::<Vec<_>>();
        let payloads = BACKTEST_ARTIFACT_FILES
            .iter()
            .map(|&file| (file, b"abc".as_slice()))
            .collect::<Vec<_>>();
        publish_backtest_bundle_atomic(
            &out,
            &payloads,
            &format!(r#"{{"artifacts":[{}]}}"#, entries.join(",")),
        )?;
        verify_published_bundle(&out)?;
        let artifact = out.join(BACKTEST_ARTIFACT_FILES.last().unwrap());
        fs::remove_file(&artifact)?;
        let replacement = temp.path().join("replacement");
        std::os::unix::fs::symlink(&replacement, &artifact)?;
        assert!(
            matches!(verify_published_bundle(&out), Err(CliError::OutputIo {destination,..}) if Path::new(&destination)==artifact)
        );
        fs::write(&replacement, b"ab")?;
        assert!(
            verify_published_bundle(&out)
                .unwrap_err()
                .to_string()
                .contains("expected 3 bytes, found 2")
        );
        fs::write(&replacement, b"xyz")?;
        assert!(
            verify_published_bundle(&out)
                .unwrap_err()
                .to_string()
                .contains(&format!(
                    "expected {}, found {}",
                    sha256_hex(b"abc"),
                    sha256_hex(b"xyz")
                ))
        );
        Ok(())
    }

    #[test]
    fn legacy_tickers_and_cadence_slugs_are_stable() {
        assert_eq!(legacy_miner_ticker(LegacyNamedMiner::Wulf), "WULF");
        assert_eq!(legacy_miner_ticker(LegacyNamedMiner::Cifr), "CIFR");
        assert_eq!(legacy_miner_ticker(LegacyNamedMiner::Corz), "CORZ");
        assert_eq!(legacy_miner_ticker(LegacyNamedMiner::Mara), "MARA");
        assert_eq!(legacy_miner_ticker(LegacyNamedMiner::Riot), "RIOT");
        assert_eq!(legacy_miner_ticker(LegacyNamedMiner::Clsk), "CLSK");

        let axes = [
            (
                CadenceKind::OrdinalStep {
                    start_step: 1,
                    end_step: 3,
                },
                "ordinal_step",
            ),
            (
                CadenceKind::UtcCalendarDay {
                    start_date_utc: "a".into(),
                    end_date_utc: "b".into(),
                },
                "utc_calendar_day",
            ),
            (
                CadenceKind::ActiveMarketSession {
                    start_date_utc: "a".into(),
                    end_date_utc: "b".into(),
                    calendar_days: 7,
                    inactive_days: 2,
                },
                "active_market_session",
            ),
        ];
        for (axis, slug) in axes {
            assert_eq!(cadence_kind_slug(&axis), slug);
        }
    }

    #[test]
    fn forward_and_onset_json_keep_missing_rates_distinct_from_zero() -> Result<(), CliError> {
        let mut cls = BinaryClassificationSummary {
            sample_count: 4,
            true_positives: 1,
            false_positives: 1,
            false_negatives: 1,
            true_negatives: 1,
            hit_rate_recall: Some(0.5),
            hit_rate_clopper_pearson_ci: Some((0.01, 0.99)),
            false_alarm_rate: None,
            false_alarm_clopper_pearson_ci: None,
            precision: Some(0.5),
            hanssen_kuipers_skill_score: Some(0.0),
        };
        let j = classification_to_json(&cls)?;
        let m = j.as_object().unwrap();
        assert_eq!(
            m["hit_rate_clopper_pearson_ci"],
            WireJsonValue::Array(vec![json_num_f64(0.01)?, json_num_f64(0.99)?])
        );
        assert_eq!(m["false_alarm_clopper_pearson_ci"], WireJsonValue::Null);
        assert_eq!(m["hanssen_kuipers_skill_score"], json_num_f64(0.0)?);
        cls.hit_rate_clopper_pearson_ci = None;
        cls.false_alarm_clopper_pearson_ci = Some((0.2, 0.8));
        let f = UncensoredForwardHorizonSummary {
            horizon_steps: 2,
            total_observations: 6,
            right_censored_tail_excluded: 2,
            classification: cls,
        };
        let j = forward_horizon_to_json(&f)?;
        let m = j.as_object().unwrap();
        assert_eq!(m["total_observations"], json_u64(6));
        assert_eq!(m["right_censored_tail_excluded"], json_u64(2));
        let nested = m["classification"].as_object().unwrap();
        assert_eq!(nested["hit_rate_clopper_pearson_ci"], WireJsonValue::Null);
        assert_eq!(
            nested["false_alarm_clopper_pearson_ci"],
            WireJsonValue::Array(vec![json_num_f64(0.2)?, json_num_f64(0.8)?])
        );
        for (lead, expected) in [(Some(2), json_u64(2)), (None, WireJsonValue::Null)] {
            let onset = EpisodeOnsetLeadSummary {
                lookback_steps: 7,
                total_episode_onsets: 2,
                verifiable_post_origin_onsets: 1,
                warned_onsets: usize::from(lead.is_some()),
                onset_recall: Some(if lead.is_some() { 1.0 } else { 0.0 }),
                min_earliest_lead_steps: lead,
                max_earliest_lead_steps: lead,
            };
            let j = onset_lead_to_json(&onset)?;
            let m = j.as_object().unwrap();
            assert_eq!(m["min_earliest_lead_steps"], expected);
            assert_eq!(m["max_earliest_lead_steps"], expected);
        }
        Ok(())
    }

    #[test]
    fn comparison_json_preserves_quantiles_and_signed_statistics() -> Result<(), CliError> {
        let mut c = ContinuousSeriesComparison {
            pair_count: 0,
            quantile_scores: None,
            point_rmse: None,
            mean_signed_error: None,
            spearman_rank_agreement: None,
            newey_west_mse_se: None,
            stationary_bootstrap_mse_se: None,
        };
        let j = comparison_to_json(&c)?;
        for (key, value) in j.as_object().unwrap() {
            if key != "pair_count" {
                assert_eq!(*value, WireJsonValue::Null, "{key}");
            }
        }
        let scores = ForecastScores {
            count: 3,
            rmse: 2.0,
            mean_pinball: [1., 2., 3.],
            exceedance: [1., 0.5, 0.],
        };
        let expected = scores_to_json(&scores)?;
        c.pair_count = 3;
        c.quantile_scores = Some(scores);
        c.point_rmse = Some(2.0);
        c.mean_signed_error = Some(-1.5);
        c.spearman_rank_agreement = Some(-0.5);
        c.newey_west_mse_se = Some(0.125);
        c.stationary_bootstrap_mse_se = Some(0.375);
        let j = comparison_to_json(&c)?;
        let m = j.as_object().unwrap();
        assert_eq!(m["quantile_scores"], expected);
        for (k, v) in [
            ("point_rmse", 2.0),
            ("mean_signed_error", -1.5),
            ("spearman_rank_agreement", -0.5),
            ("newey_west_mse_se", 0.125),
            ("stationary_bootstrap_mse_se", 0.375),
        ] {
            assert_eq!(m[k], json_num_f64(v)?);
        }
        Ok(())
    }

    #[test]
    fn concentration_csv_and_json_keep_optional_intervals_on_their_own_metrics()
    -> Result<(), CliError> {
        let e = evaluation(CadenceInferenceReport::IrregularDisclosureIntervals {
            interval_count: 3,
            detail: "irregular".into(),
        });
        let mut w = ConcentrationWindowScores {
            start_date_utc: "2026-03-01".into(),
            end_date_utc: "2026-03-03".into(),
            hhi_entity_lb: e.clone(),
            hhi_entity_lb_bootstrap_ci: None,
            hhi_entity_ub: e.clone(),
            hhi_entity_ub_bootstrap_ci: None,
            nakamoto_coefficient_51: e,
            nakamoto_coefficient_51_bootstrap_ci: None,
        };
        let interval = |lower| BootstrapConfidenceInterval {
            lower,
            upper: lower + 0.125,
        };
        let ci = |base| ConcentrationBootstrapConfidenceIntervals {
            rmse: interval(base),
            mean_pinball: [base + 1., base + 2., base + 3.].map(interval),
        };
        for include in [false, true] {
            if include {
                w.hhi_entity_lb_bootstrap_ci = Some(ci(1.));
                w.hhi_entity_ub_bootstrap_ci = Some(ci(5.));
                w.nakamoto_coefficient_51_bootstrap_ci = Some(ci(9.));
            }
            let j = concentration_window_to_json(&w, 0.9)?;
            let m = j.as_object().unwrap();
            let mut rows = Vec::new();
            push_concentration_window_csv_rows(&mut rows, "daily", &w, 0.9);
            assert_eq!(rows.len(), if include { 15 } else { 3 });
            for (idx, (key, slug, base)) in [
                ("hhi_entity_lb", "hhi_entity_lb", 1.),
                ("hhi_entity_ub", "hhi_entity_ub", 5.),
                ("nakamoto_coefficient_51", "nakamoto_51", 9.),
            ]
            .into_iter()
            .enumerate()
            {
                let offset = if include { idx * 5 } else { idx };
                assert_eq!(rows[offset].metric, format!("daily_{slug}"));
                assert_eq!(rows[offset].row_id, "R11");
                let expected = if include {
                    concentration_bs_ci_to_json(&ci(base), 0.9)?
                } else {
                    WireJsonValue::Null
                };
                assert_eq!(m[&format!("{key}_bootstrap_ci")], expected);
                if include {
                    for (i, label) in ["rmse", "pinball_q05", "pinball_q50", "pinball_q95"]
                        .into_iter()
                        .enumerate()
                    {
                        let row = &rows[offset + 1 + i];
                        assert_eq!(row.metric, format!("daily_{slug}_{label}_ci"));
                        assert_eq!(row.ci_lower, Some(base + i as f64));
                        assert_eq!(row.ci_upper, Some(base + i as f64 + 0.125));
                        assert_eq!(row.ci_confidence_level, Some(0.9));
                    }
                }
            }
        }
        Ok(())
    }

    #[test]
    fn concentration_status_and_exit_cascade_json_preserve_missing_ranks() -> Result<(), CliError> {
        use powsec_core::legacy_matching::MatchedExitCascadeMonthRow;
        let unranked = ConcentrationPerturbationEvaluation::UnrankableNoNamedMajority {
            scenario: "split".into(),
            named_total_share: 0.5,
        };
        let j = concentration_match_to_json(&unranked)?;
        assert_eq!(
            j.as_object().unwrap()["status"],
            json_str("unrankable_no_named_majority")
        );
        let matched = ConcentrationPerturbationEvaluation::Matched(MatchedConcentrationScenarios {
            rows: vec![],
            nakamoto_coeff_spearman: None,
            hhi_lower_bound_spearman: Some(-1.0),
            hhi_upper_bound_spearman: None,
            hhi_lower_bound_rmse: 0.1,
            hhi_upper_bound_rmse: 0.2,
        });
        let j = concentration_match_to_json(&matched)?;
        let m = j.as_object().unwrap()["matched"].as_object().unwrap();
        assert_eq!(m["nakamoto_coeff_spearman"], WireJsonValue::Null);
        assert_eq!(m["hhi_lower_bound_spearman"], json_num_f64(-1.)?);
        let cascade = MatchedInstitutionalExitCascade {
            opening_institutional_btc: 100.,
            terminal_month: 1,
            terminal_legacy_cumulative_btc_sold: 12.,
            terminal_legacy_triggered_holder_count: 1,
            terminal_candidate_cumulative_outflow_btc: 9.,
            terminal_cumulative_signed_difference_btc: -3.,
            monthly_outflow_spearman: None,
            cumulative_outflow_spearman: Some(0.5),
            rows: vec![MatchedExitCascadeMonthRow {
                month: 1,
                legacy_pollution_rate: 0.1,
                legacy_btc_price_usd: 50000.,
                legacy_exits_this_month: vec!["fund".into()],
                legacy_btc_sold_this_month: 12.,
                legacy_cumulative_btc_sold: 12.,
                legacy_triggered_holder_count: 1,
                legacy_remaining_institutional_btc: 88.,
                candidate_outflow_btc: 9.,
                candidate_cumulative_outflow_btc: 9.,
                monthly_signed_difference_btc: -3.,
                cumulative_signed_difference_btc: -3.,
            }],
        };
        let j = matched_exit_cascade_to_json(&cascade)?;
        let m = j.as_object().unwrap();
        assert_eq!(m["monthly_outflow_spearman"], WireJsonValue::Null);
        assert_eq!(m["cumulative_outflow_spearman"], json_num_f64(0.5)?);
        let row = m["rows"].as_array().unwrap()[0].as_object().unwrap();
        assert_eq!(
            row["legacy_exits_this_month"],
            WireJsonValue::Array(vec![json_str("fund")])
        );
        assert_eq!(row["monthly_signed_difference_btc"], json_num_f64(-3.)?);
        Ok(())
    }

    #[test]
    fn filing_csv_distinguishes_empty_bins_from_disclosed_zeroes() -> Result<(), CliError> {
        let mut rows = Vec::new();
        let period = "2026-03-31";
        let missing = PriceBinAtMarkStatus::UnpopulatedMarkBin {
            bin_index: 2,
            mark_btc_usd: 30000.,
        };
        push_r10_filing_csv_row(&mut rows, "empty", "legacy", period, 1., 9, &missing)?;
        assert_eq!(rows.len(), 1);
        let r = &rows[0];
        assert_eq!(r.note, "period=2026-03-31 mark=30000 bin=2");
        assert_eq!(r.status, "unpopulated_mark_bin");
        assert_eq!(r.sample_count, 0);
        assert_eq!(r.cadence_status, "not_applicable");
        assert_eq!([r.rmse, r.spearman, r.ci_lower, r.ci_upper], [None; 4]);
        let evaluated = PriceBinAtMarkStatus::Evaluated(MatchedMinerFilingContrast {
            period_end_date_utc: period.into(),
            evaluation_as_of_ms: 1772409600000,
            btc_mark_usd: None,
            rows: vec![sample_r10_row(
                LegacyNamedMiner::Mara,
                Some(0.),
                None,
                None,
                Some(0.),
            )],
            unmatched_miners: vec![LegacyNamedMiner::Riot],
            spearman_vs_net_debt_ex_btc: None,
            spearman_vs_net_debt_after_btc_mark: None,
            spearman_vs_debt_to_cash_ratio: None,
            operational_ehs_disclosed_count: 1,
            operational_ehs_spearman: None,
        });
        push_r10_filing_csv_row(
            &mut rows,
            "filled",
            "candidate",
            period,
            31000.,
            3,
            &evaluated,
        )?;
        assert_eq!(rows[1].status, "evaluated");
        assert_eq!(rows[1].sample_count, 1);
        assert_eq!(
            rows[1].note,
            "period=2026-03-31 mark=31000 bin=3 unmatched=1 ehs_disclosed=1"
        );
        assert_eq!(rows[2].sample_count, 1);
        assert_eq!(rows[3].sample_count, 0);
        Ok(())
    }

    #[test]
    fn sale_windows_must_fit_entirely_inside_the_inclusive_horizon() {
        let fits = |start, end| sale_window_in_horizon(start, end, "2026-02-18", "2026-02-20");
        assert!(fits("2026-02-18", "2026-02-20"));
        assert!(!fits("2026-02-17", "2026-02-19"));
        assert!(!fits("2026-02-19", "2026-02-21"));
    }

    #[test]
    fn daily_summary_uses_matching_pillars_and_falls_back_to_chain_hashrate()
    -> Result<(), Box<dyn std::error::Error>> {
        let root = Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../../..")
            .canonicalize()?;
        let loader = CliRuntimePolicy::load_from_repo(&root, crate::DEFAULT_POLICY_REL_PATH)?
            .scenario_loader_policy();
        let policy =
            BacktestPolicy::load_from_repo(&root, crate::DEFAULT_BACKTEST_POLICY_REL_PATH)?;
        let scenario =
            load_verified_scenario_file(&root, &policy.ex_ante_scenario_rel_path, &loader)?;
        let schedule = load_verified_regime2_conditioning_schedule(
            &root,
            &policy.evaluation_manifest_rel_path,
            &loader.dataset_policy,
            &policy.origin_cutoff_utc,
            &policy.hindcast_end_date_utc,
        )?;
        let boundary = policy.experiment_boundary(
            scenario.dataset_manifest.manifest_sha256.clone(),
            schedule.evaluation_manifest_sha256().into(),
        );
        let execution = policy.hindcast_execution_policy(1, Some(1), boundary, Vec::new());
        let mut hc = execute_regime2_hindcast(&scenario, &schedule, &execution)?;
        let mut ew = evaluate_early_warning_indicators(
            &root,
            &scenario,
            &execution,
            &hc,
            &policy.early_warning_policy(loader.dataset_policy),
        )?;
        hc.daily.truncate(3);
        hc.daily[0].difficulty_close.quantiles[1] = 3e12;
        let p2 = &mut ew.pillar2_epoch_dilation_and_attack.daily_records;
        p2.truncate(2);
        p2[0].observed_active_hashrate_ehs = Some(101.);
        p2[1].observed_active_hashrate_ehs = Some(202.);
        p2[1].date_utc.clear();
        let p1 = &mut ew.pillar1_hashprice_compression.daily_records;
        p1.truncate(2);
        p1[0].observed_equilibrium_hashprice_usd_per_ph_day = 15.;
        p1[0].hindcast_equilibrium_hashprice_usd_per_ph_day = 16.;
        p1[1].date_utc.clear();
        let d0 = hc.daily[0].date_utc.clone();
        let spot = BTreeMap::from([(d0.clone(), 45000.)]);
        let chain = BTreeMap::from([
            (d0, (2e12, 0., Some(99.))),
            (hc.daily[1].date_utc.clone(), (3e12, 5., Some(88.))),
        ]);
        let (csv, points) = build_daily_summary_and_points(&hc, &ew, &spot, &chain)?;
        assert_eq!(points[0].realized_hashrate_ehs, Some(101.));
        assert_eq!(points[1].realized_hashrate_ehs, Some(88.));
        assert_eq!(points[2].realized_hashrate_ehs, None);
        assert_eq!(points[0].realized_difficulty_t, Some(2.));
        assert_eq!(points[0].hindcast_difficulty_q50_t, 3.0);
        assert_eq!(points[1].realized_hashprice, None);
        let rows: Vec<Vec<_>> = csv
            .lines()
            .skip(1)
            .map(|s| s.split(',').collect())
            .collect();
        assert_eq!(rows.len(), 3);
        assert_eq!(
            [
                rows[0][1],
                rows[0][5],
                rows[0][13],
                rows[0][17],
                rows[0][18]
            ],
            ["45000", "101", "0", "15", "16"]
        );
        assert_eq!(
            [rows[1][1], rows[1][5], rows[1][17], rows[1][18]],
            ["", "88", "", ""]
        );
        assert_eq!([rows[2][5], rows[2][9], rows[2][13]], [""; 3]);
        Ok(())
    }
}
