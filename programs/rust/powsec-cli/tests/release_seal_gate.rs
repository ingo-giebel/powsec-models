// Contract source: concept/CONCEPT.md
//! Release-seal gate pinning the v2.1.0 backtest baseline alongside active pre-release
//! 2.2.0-alpha.1 / target v2.2.0 manuscript and Zenodo parity (PSM-REQ-008 provenance;
//! OI-20261223-01 Actions 4 and 5; F-22 under D-08 Option A).
//!
//! The active crate version must equal the workspace version, both Cargo.lock package
//! versions, and paper/.zenodo.json version strictly, while its base release version matches
//! the mutation-policy target_release_tag. Frontmatter keywords in paper/paper.qmd must match
//! paper/.zenodo.json verbatim in order, and every repository path cited by paper/paper.qmd
//! must resolve against the isSupplementedBy Git tag once the pre-release suffix is dropped
//! (or against the active checkout while a pre-release target tag is not yet minted).
//! Frozen v2.1.0 backtest-manifest.json and report-seal checks remain enforced alongside
//! canonical numerical CSV replay, Figure 1 panel binding, and negative release-gate checks.

use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;

use powsec_cli::{
    BacktestPolicy, CliRuntimePolicy, DEFAULT_POLICY_REL_PATH, backtest_svg, run_cli_with_writer,
};
use powsec_core::sha256::sha256_hex;
use powsec_core::wire_json::{WireJsonValue, parse_wire_json_bytes};

type TestResult = Result<(), Box<dyn std::error::Error>>;
type TestError = Box<dyn std::error::Error>;
type JsonObject = BTreeMap<String, WireJsonValue>;

/// Inline-code delimiter of the manuscript source, written as an escape.
const TICK: &str = "\u{60}";
const TEX_TT_OPEN: &str = "\\texttt{";
const TEX_TT_CLOSE: &str = "}";

const PINNED_V210_VERSION: &str = "2.1.0";
const REPO_TREE_URL_PREFIX: &str = "https://github.com/ingo-giebel/powsec-models/tree/";
const CITED_PATH_PREFIXES: [&str; 12] = [
    "research/",
    "supplementary/",
    "programs/",
    "configuration/",
    "data/",
    "forecasts/",
    "literature/",
    "legacy/",
    "paper/",
    "figures/",
    "docs/",
    "concept/",
];
const REQUIRED_CITED_ROUND_DIRS: [&str; 8] = [
    "research/round-13-strategy",
    "research/round-14-simrepair",
    "research/round-15-selfmod",
    "research/round-16-tdnn",
    "research/round-17-policy",
    "research/round-18-horizons",
    "research/round-19-selforg",
    "research/round-20-coupled-rust",
];
const REQUIRED_CITED_ANCHORS: [&str; 5] = [
    "supplementary",
    "programs/python/forecast.py",
    "configuration/backtest-policy.json",
    "paper/figures/atlas-specs.json",
    "paper/figures/coupled-nn-snapshots.json",
];
const PINNED_V210_MANIFEST_SHA256: &str =
    "d93d43a90491a2dcde99e17ef8b2fc08c591283e8910043820c63c0f7e5da553";

/// (manifest seal key, report artifact, figure whose footer embeds the seal, pinned seal).
const SEAL_ARTIFACTS: [(&str, &str, &str, &str); 3] = [
    (
        "table3_scorecard_sha256",
        "table3-scorecard.json",
        "fig2-table3-scorecard-comparison.svg",
        "a8cd8c00ce5db418b8f0d3fadbd67ca58a04f982da3b352e50c0d9652f113891",
    ),
    (
        "engine_ablation_sha256",
        "engine-ablation-shapley.json",
        "fig3-engine-shapley-attribution.svg",
        "a2d01af3656ed8b697bf5d0fa7d663843ebe1d3cc6360f799798f3886858d794",
    ),
    (
        "early_warning_sha256",
        "early-warning-indicators.json",
        "fig4-early-warning-timeline.svg",
        "0e0e9e54b7d6e8b9f203503907c6d4c164dae7f801fcdffad805cf3acd685e7a",
    ),
];

/// Version-independent CSV and seal-free SVG artifacts frozen in the canonical backtest bundle.
const PINNED_V210_VERSION_FREE_ARTIFACTS: [(&str, &str); 5] = [
    (
        "table3-scorecard.csv",
        "1346ca0f6b0f9ee0163b39f04dd3fa01613a756d1bcd739498b227312d2a2b05",
    ),
    (
        "engine-ablation-shapley.csv",
        "85c545e71b74e959cffdbe3096b950b6910b758ac4b7ccc744cbfa4624b725ed",
    ),
    (
        "early-warning-indicators.csv",
        "739c01a098fe06fb10b962e573e74002a8d144c9043d3636401cd2f196f62af5",
    ),
    (
        "hindcast-daily-summary.csv",
        "259b44645ef3cca80630e6d040b99178545ce84d6e6c4a35c2eaea38add8a9a1",
    ),
    (
        "fig1-hindcast-trajectories.svg",
        "9b1214e5a715ef99fdb27eaf9bec654b6c5f2a16764feda8cba5c9e19a3ac63e",
    ),
];

struct TempDirGuard(PathBuf);

impl TempDirGuard {
    fn create_exclusive(prefix: &str) -> std::io::Result<Self> {
        let base = std::env::temp_dir().join(format!("{prefix}-{}", std::process::id()));
        let _ = fs::remove_dir_all(&base);
        fs::create_dir_all(&base)?;
        Ok(Self(base))
    }
}

impl Drop for TempDirGuard {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.0);
    }
}

fn repo_root() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../..")
}

fn read_repo_text(rel: &str) -> std::io::Result<String> {
    fs::read_to_string(repo_root().join(rel))
}

fn fig_path(name: &str) -> PathBuf {
    repo_root().join("paper/figures").join(name)
}

fn is_lower_hex(token: &str) -> bool {
    !token.is_empty()
        && token
            .bytes()
            .all(|b| matches!(b, b'0'..=b'9' | b'a'..=b'f'))
}

fn missing(what: &str) -> Box<dyn std::error::Error> {
    format!("release-seal gate: missing {what}").into()
}

/// Returns the value of the first top-level '"key": "value"' string member.
fn top_level_json_string(text: &str, key: &str) -> Result<String, Box<dyn std::error::Error>> {
    let needle = format!("\n  \"{key}\": \"");
    let start = text.find(&needle).ok_or_else(|| missing(key))? + needle.len();
    let rest = &text[start..];
    let end = rest.find('"').ok_or_else(|| missing(key))?;
    Ok(rest[..end].to_owned())
}

/// Returns the 'version = "..."' entry that follows 'name = "<package>"' in Cargo.lock.
fn lock_package_version(lock: &str, package: &str) -> Result<String, Box<dyn std::error::Error>> {
    let needle = format!("name = \"{package}\"\nversion = \"");
    let start = lock.find(&needle).ok_or_else(|| missing(package))? + needle.len();
    let rest = &lock[start..];
    let end = rest.find('"').ok_or_else(|| missing(package))?;
    Ok(rest[..end].to_owned())
}

/// Returns the 'version = "..."' entry of the '[workspace.package]' table.
fn workspace_version(cargo_toml: &str) -> Result<String, Box<dyn std::error::Error>> {
    let table = cargo_toml
        .find("[workspace.package]")
        .ok_or_else(|| missing("[workspace.package]"))?;
    let needle = "\nversion = \"";
    let start = cargo_toml[table..]
        .find(needle)
        .ok_or_else(|| missing("workspace version"))?
        + table
        + needle.len();
    let rest = &cargo_toml[start..];
    let end = rest.find('"').ok_or_else(|| missing("workspace version"))?;
    Ok(rest[..end].to_owned())
}

fn string_member<'a>(
    obj: &'a JsonObject,
    key: &str,
) -> Result<&'a str, Box<dyn std::error::Error>> {
    obj.get(key)
        .ok_or_else(|| missing(key))?
        .as_str()
        .map_err(|_| missing(key))
}

/// Returns the reference target the manuscript names for its sealed replay.
fn reference_target(qmd: &str) -> Result<String, Box<dyn std::error::Error>> {
    let needle = format!("reference target {TICK}");
    let start = qmd
        .find(&needle)
        .ok_or_else(|| missing("reference target"))?
        + needle.len();
    let rest = &qmd[start..];
    let end = rest.find(TICK).ok_or_else(|| missing("reference target"))?;
    Ok(rest[..end].to_owned())
}

/// Returns every seal prefix that is printed directly before '(<artifact>)' or directly
/// after '<artifact>, seal' on one manuscript surface.
fn seals_bound_to_artifact<'a>(
    text: &'a str,
    artifact: &str,
    open: &str,
    close: &str,
) -> Vec<&'a str> {
    let needle = format!("{open}{artifact}{close}");
    let mut bound = Vec::new();
    let mut search_from = 0;
    while let Some(rel) = text[search_from..].find(&needle) {
        let start = search_from + rel;
        let end = start + needle.len();
        let before = text[..start].trim_end();
        if let Some(without_paren) = before.strip_suffix('(')
            && let Some(inside) = without_paren.trim_end().strip_suffix(close)
            && let Some(open_pos) = inside.rfind(open)
        {
            let token = &inside[open_pos + open.len()..];
            if token.len() == 12 && is_lower_hex(token) {
                bound.push(token);
            }
        }
        let after = text[end..].trim_start();
        if let Some(rest) = after.strip_prefix(',').map(str::trim_start)
            && let Some(rest) = rest.strip_prefix("seal").map(str::trim_start)
            && let Some(rest) = rest
                .strip_prefix("\\protect")
                .unwrap_or(rest)
                .strip_prefix(open)
            && let Some(close_pos) = rest.find(close)
        {
            let token = &rest[..close_pos];
            if token.len() == 12 && is_lower_hex(token) {
                bound.push(token);
            }
        }
        search_from = end;
    }
    bound
}

/// Returns every seal prefix printed after the word 'seal' on one manuscript surface.
fn seals_in_seal_role<'a>(text: &'a str, open: &str, close: &str) -> Vec<&'a str> {
    let mut tokens = Vec::new();
    let mut search_from = 0;
    while let Some(rel) = text[search_from..].find("seal") {
        search_from += rel + "seal".len();
        let mut rest = &text[search_from..];
        rest = rest.trim_start();
        let rest = rest.strip_prefix("\\protect").unwrap_or(rest);
        let Some(rest) = rest.strip_prefix(open) else {
            continue;
        };
        let Some(close_pos) = rest.find(close) else {
            continue;
        };
        let token = &rest[..close_pos];
        if token.len() == 12 && is_lower_hex(token) {
            tokens.push(token);
        }
    }
    tokens
}

/// Runs the canonical 'powsec-cli backtest' with the committed default policy into the
/// guarded temporary directory and returns the output directory with the parsed manifest.
fn run_canonical_backtest(guard: &TempDirGuard) -> Result<(PathBuf, JsonObject), TestError> {
    let root = repo_root();
    let root_str = root.to_str().ok_or_else(|| missing("utf-8 repo root"))?;
    let out_dir = guard.0.join("backtest");
    let receipt = guard.0.join("manifest-receipt.json");
    let mut stdout = Vec::new();
    run_cli_with_writer(
        &[
            String::from("backtest"),
            String::from("--repo-root"),
            root_str.to_owned(),
            String::from("--backtest-policy"),
            String::from("configuration/backtest-policy.json"),
            String::from("--output-dir"),
            out_dir
                .to_str()
                .ok_or_else(|| missing("utf-8 output directory"))?
                .to_owned(),
            String::from("--output"),
            receipt
                .to_str()
                .ok_or_else(|| missing("utf-8 receipt path"))?
                .to_owned(),
        ],
        &mut stdout,
    )?;
    assert!(stdout.is_empty(), "the receipt must go to --output");
    let manifest_bytes = fs::read(out_dir.join("backtest-manifest.json"))?;
    assert_eq!(manifest_bytes, fs::read(&receipt)?);
    let manifest = parse_wire_json_bytes(&manifest_bytes, 32)?
        .as_object()?
        .clone();
    Ok((out_dir, manifest))
}

fn parse_qmd_frontmatter_keywords(qmd: &str) -> Result<Vec<String>, TestError> {
    let mut lines = qmd.lines();
    let first = lines.next().ok_or_else(|| missing("paper.qmd content"))?;
    if first.trim() != "---" {
        return Err(missing("paper.qmd YAML frontmatter start"));
    }
    let mut frontmatter = Vec::new();
    let mut closed = false;
    for line in lines {
        if line.trim() == "---" {
            closed = true;
            break;
        }
        frontmatter.push(line);
    }
    if !closed {
        return Err(missing("paper.qmd YAML frontmatter end"));
    }
    let mut in_keywords = false;
    let mut keywords = Vec::new();
    for line in frontmatter {
        if !in_keywords {
            if line.trim() == "keywords:" {
                in_keywords = true;
            }
            continue;
        }
        let trimmed = line.trim_start();
        if let Some(rest) = trimmed.strip_prefix("- ") {
            let item = rest.trim().trim_matches('"').trim_matches('\'');
            if !item.is_empty() {
                keywords.push(item.to_owned());
            }
        } else {
            break;
        }
    }
    if keywords.is_empty() {
        return Err(missing("paper.qmd frontmatter keywords"));
    }
    Ok(keywords)
}

fn parse_zenodo_keywords(zenodo_obj: &JsonObject) -> Result<Vec<String>, TestError> {
    let items = zenodo_obj
        .get("keywords")
        .ok_or_else(|| missing("zenodo keywords"))?
        .as_array()?;
    let mut keywords = Vec::with_capacity(items.len());
    for item in items {
        keywords.push(item.as_str()?.to_owned());
    }
    if keywords.is_empty() {
        return Err(missing("non-empty zenodo keywords"));
    }
    Ok(keywords)
}

fn parse_zenodo_supplement_tag(zenodo_obj: &JsonObject) -> Result<String, TestError> {
    let related = zenodo_obj
        .get("related_identifiers")
        .ok_or_else(|| missing("zenodo related_identifiers"))?
        .as_array()?;
    let mut supplements = Vec::new();
    for entry in related {
        let obj = entry.as_object()?;
        if string_member(obj, "relation")? == "isSupplementedBy" {
            supplements.push(string_member(obj, "identifier")?);
        }
    }
    if supplements.len() != 1 {
        return Err(format!(
            "release-seal gate: expected exactly one isSupplementedBy identifier, found {}",
            supplements.len()
        )
        .into());
    }
    let identifier = supplements[0];
    let tag = identifier
        .strip_prefix(REPO_TREE_URL_PREFIX)
        .ok_or_else(|| {
            format!(
                "release-seal gate: isSupplementedBy ({identifier}) must start with {REPO_TREE_URL_PREFIX}"
            )
        })?
        .trim_end_matches('/');
    if tag.is_empty() || tag.contains('/') {
        return Err(format!(
            "release-seal gate: invalid supplement tag extracted from {identifier}"
        )
        .into());
    }
    Ok(tag.to_owned())
}

fn is_path_token_byte(b: u8) -> bool {
    b.is_ascii_alphanumeric() || matches!(b, b'.' | b'_' | b'/' | b'-' | b'*')
}

fn is_path_boundary_before(b: u8) -> bool {
    matches!(
        b,
        b' ' | b'\t'
            | b'\r'
            | b'\n'
            | b'`'
            | b'('
            | b'['
            | b'{'
            | b'"'
            | b'\''
            | b'|'
            | b','
            | b';'
    )
}

fn extract_cited_repo_paths(qmd: &str) -> BTreeSet<String> {
    let bytes = qmd.as_bytes();
    let mut cited = BTreeSet::new();
    for prefix in CITED_PATH_PREFIXES {
        let mut search_from = 0;
        while let Some(rel) = qmd[search_from..].find(prefix) {
            let start = search_from + rel;
            search_from = start + 1;
            if start > 0 && !is_path_boundary_before(bytes[start - 1]) {
                continue;
            }
            let mut end = start + prefix.len();
            while end < bytes.len() && is_path_token_byte(bytes[end]) {
                end += 1;
            }
            let raw = qmd[start..end].trim_end_matches(|c: char| {
                matches!(
                    c,
                    '.' | ',' | ';' | ':' | ')' | ']' | '}' | '\'' | '"' | '`' | '/'
                )
            });
            let normalized = if raw.contains('*') {
                let mut kept = Vec::new();
                for segment in raw.split('/') {
                    if segment.contains('*') {
                        break;
                    }
                    kept.push(segment);
                }
                kept.join("/")
            } else {
                raw.to_owned()
            };
            if normalized.is_empty() {
                continue;
            }
            let mapped = if normalized == "figures" {
                String::from("paper/figures")
            } else if normalized.starts_with("figures/") {
                format!("paper/{normalized}")
            } else {
                normalized
            };
            cited.insert(mapped);
        }
    }
    cited.insert(String::from("paper/paper.qmd"));
    cited.insert(String::from("paper/paper.pdf"));
    cited
}

fn cited_set_covers(cited: &BTreeSet<String>, target: &str) -> bool {
    let dir_prefix = format!("{target}/");
    cited
        .iter()
        .any(|path| path == target || path.starts_with(&dir_prefix))
}

fn git_tag_exists(root: &Path, tag: &str) -> Result<bool, TestError> {
    let output = Command::new("git")
        .arg("-C")
        .arg(root)
        .args([
            "rev-parse",
            "--verify",
            "--quiet",
            &format!("refs/tags/{tag}"),
        ])
        .output()?;
    Ok(output.status.success())
}

fn verify_cited_paths_in_git_tag(
    root: &Path,
    tag: &str,
    cited_paths: &BTreeSet<String>,
) -> Result<(), TestError> {
    if !git_tag_exists(root, tag)? {
        return Err(format!("release-seal gate: Git tag refs/tags/{tag} does not exist").into());
    }
    let output = Command::new("git")
        .arg("-C")
        .arg(root)
        .args(["ls-tree", "-r", "--name-only", &format!("refs/tags/{tag}")])
        .output()?;
    if !output.status.success() {
        return Err(format!(
            "release-seal gate: git ls-tree failed for refs/tags/{tag}: {}",
            String::from_utf8_lossy(&output.stderr)
        )
        .into());
    }
    let stdout = String::from_utf8(output.stdout)?;
    let tree_files: BTreeSet<&str> = stdout.lines().filter(|l| !l.is_empty()).collect();
    let mut missing_paths = Vec::new();
    for path in cited_paths {
        let dir_prefix = format!("{path}/");
        let found = tree_files.contains(path.as_str())
            || tree_files
                .iter()
                .any(|entry| entry.starts_with(&dir_prefix));
        if !found {
            missing_paths.push(path.as_str());
        }
    }
    if !missing_paths.is_empty() {
        return Err(format!(
            "release-seal gate: Git tag {tag} is missing {} cited path(s): {}",
            missing_paths.len(),
            missing_paths.join(", ")
        )
        .into());
    }
    Ok(())
}

fn verify_cited_paths_on_disk(
    root: &Path,
    cited_paths: &BTreeSet<String>,
) -> Result<(), TestError> {
    let mut missing_paths = Vec::new();
    for path in cited_paths {
        if !root.join(path).exists() {
            missing_paths.push(path.as_str());
        }
    }
    if !missing_paths.is_empty() {
        return Err(format!(
            "release-seal gate: active checkout is missing {} cited path(s): {}",
            missing_paths.len(),
            missing_paths.join(", ")
        )
        .into());
    }
    Ok(())
}

fn validate_zenodo_supplement_and_cited_paths(
    root: &Path,
    crate_version: &str,
    target_tag: &str,
    zenodo_text: &str,
    qmd_text: &str,
) -> Result<BTreeSet<String>, TestError> {
    let zenodo_json = parse_wire_json_bytes(zenodo_text.as_bytes(), 32)?;
    let zenodo_obj = zenodo_json.as_object()?;
    let zenodo_version = string_member(zenodo_obj, "version")?;
    if zenodo_version != crate_version {
        return Err(format!(
            "release-seal gate: paper/.zenodo.json version ({zenodo_version}) must equal active crate version ({crate_version})"
        )
        .into());
    }

    let zenodo_keywords = parse_zenodo_keywords(zenodo_obj)?;
    let qmd_keywords = parse_qmd_frontmatter_keywords(qmd_text)?;
    if zenodo_keywords != qmd_keywords {
        return Err(format!(
            "release-seal gate: paper/.zenodo.json keywords ({zenodo_keywords:?}) differ from paper/paper.qmd keywords ({qmd_keywords:?})"
        )
        .into());
    }

    let supplement_tag = parse_zenodo_supplement_tag(zenodo_obj)?;
    let cited_paths = extract_cited_repo_paths(qmd_text);
    if cited_paths.len() < 25 {
        return Err(format!(
            "release-seal gate: expected at least 25 distinct cited repository paths in paper/paper.qmd, found {}",
            cited_paths.len()
        )
        .into());
    }
    for required in REQUIRED_CITED_ROUND_DIRS
        .iter()
        .chain(REQUIRED_CITED_ANCHORS.iter())
    {
        if !cited_set_covers(&cited_paths, required) {
            return Err(format!(
                "release-seal gate: paper/paper.qmd cited-path set is missing required anchor {required}"
            )
            .into());
        }
    }

    let is_prerelease = crate_version.contains('-');
    if is_prerelease {
        if supplement_tag != target_tag {
            return Err(format!(
                "release-seal gate: pre-release isSupplementedBy tag ({supplement_tag}) must equal target_release_tag ({target_tag})"
            )
            .into());
        }
        if git_tag_exists(root, &supplement_tag)? {
            verify_cited_paths_in_git_tag(root, &supplement_tag, &cited_paths)?;
        } else {
            verify_cited_paths_on_disk(root, &cited_paths)?;
        }
    } else {
        let expected_tag = format!("v{crate_version}");
        if supplement_tag != expected_tag || supplement_tag != target_tag {
            return Err(format!(
                "release-seal gate: release isSupplementedBy tag ({supplement_tag}) must equal {expected_tag} and target_release_tag ({target_tag})"
            )
            .into());
        }
        verify_cited_paths_in_git_tag(root, &supplement_tag, &cited_paths)?;
    }

    Ok(cited_paths)
}

#[test]
fn release_version_is_uniform_across_workspace_lock_policy_and_zenodo() -> TestResult {
    let root = repo_root();
    let crate_version = env!("CARGO_PKG_VERSION");
    let base_version = crate_version.split('-').next().unwrap_or(crate_version);
    let cargo_toml = read_repo_text("programs/rust/Cargo.toml")?;
    assert_eq!(workspace_version(&cargo_toml)?.as_str(), crate_version);
    let lock = read_repo_text("programs/rust/Cargo.lock")?;
    for package in ["powsec-core", "powsec-cli"] {
        assert_eq!(
            lock_package_version(&lock, package)?.as_str(),
            crate_version,
            "{package} must carry the workspace version in Cargo.lock"
        );
    }
    let policy = read_repo_text("configuration/mutation-policy.json")?;
    let target_tag = top_level_json_string(&policy, "target_release_tag")?;
    assert_eq!(
        target_tag.trim_start_matches('v'),
        base_version,
        "mutation-policy target_release_tag must match the base crate version"
    );
    let prev_tag = top_level_json_string(&policy, "previous_release_tag")?;
    let zenodo = read_repo_text("paper/.zenodo.json")?;
    let qmd = read_repo_text("paper/paper.qmd")?;
    let zenodo_version = top_level_json_string(&zenodo, "version")?;
    assert_eq!(
        zenodo_version.as_str(),
        crate_version,
        "paper/.zenodo.json version ({zenodo_version}) must strictly equal active crate version ({crate_version})"
    );
    let cited_paths = validate_zenodo_supplement_and_cited_paths(
        &root,
        crate_version,
        &target_tag,
        &zenodo,
        &qmd,
    )?;
    assert!(
        cited_paths.len() >= 25,
        "expected >= 25 distinct cited repository paths, got {}",
        cited_paths.len()
    );
    if crate_version != PINNED_V210_VERSION {
        assert_eq!(
            prev_tag.trim_start_matches('v'),
            PINNED_V210_VERSION,
            "previous_release_tag must record v2.1.0 while frozen v2.1.0 backtest seals remain referenced"
        );
    }
    let paper_readme = read_repo_text("paper/README.md")?;
    let manifest_prefix = &PINNED_V210_MANIFEST_SHA256[..12];
    let expected_readme_binding = format!("`backtest-manifest.json` (`{manifest_prefix}\u{2026}`)");
    assert!(
        paper_readme.contains(&expected_readme_binding),
        "paper/README.md must bind backtest-manifest.json to pinned v2.1.0 prefix {manifest_prefix}"
    );
    Ok(())
}

#[test]
fn negative_present_v210_metadata_and_tag_fail_release_gate() -> TestResult {
    let root = repo_root();
    let crate_version = env!("CARGO_PKG_VERSION");
    let policy = read_repo_text("configuration/mutation-policy.json")?;
    let target_tag = top_level_json_string(&policy, "target_release_tag")?;
    let zenodo = read_repo_text("paper/.zenodo.json")?;
    let qmd = read_repo_text("paper/paper.qmd")?;

    // 1. Pre-fix Zenodo metadata with stale version "2.1.0" must fail.
    let stale_version = zenodo.replacen(
        &format!("\"version\": \"{crate_version}\""),
        "\"version\": \"2.1.0\"",
        1,
    );
    let err = validate_zenodo_supplement_and_cited_paths(
        &root,
        crate_version,
        &target_tag,
        &stale_version,
        &qmd,
    )
    .err()
    .ok_or_else(|| missing("expected error for stale Zenodo version 2.1.0"))?;
    assert!(
        err.to_string().contains("2.1.0"),
        "unexpected error for stale version: {err}"
    );

    // 2. Mismatched keywords (pre-fix v2.1.0 Zenodo keyword set) must fail.
    let mismatched_keywords = zenodo.replacen("\"forecasting\"", "\"market liquidity\"", 1);
    let err = validate_zenodo_supplement_and_cited_paths(
        &root,
        crate_version,
        &target_tag,
        &mismatched_keywords,
        &qmd,
    )
    .err()
    .ok_or_else(|| missing("expected error for mismatched keywords"))?;
    assert!(
        err.to_string().contains("keywords"),
        "unexpected error for mismatched keywords: {err}"
    );

    // 3. Pre-fix isSupplementedBy pointing to tree/v2.1.0 must fail both at active pre-release
    //    target v2.2.0 and even if evaluated as a simulated 2.1.0 release against real tag v2.1.0.
    let stale_tag_zenodo = zenodo.replacen(
        &format!(
            "\"identifier\": \"{REPO_TREE_URL_PREFIX}{target_tag}\",\n      \"relation\": \"isSupplementedBy\""
        ),
        &format!(
            "\"identifier\": \"{REPO_TREE_URL_PREFIX}v2.1.0\",\n      \"relation\": \"isSupplementedBy\""
        ),
        1,
    );
    let err = validate_zenodo_supplement_and_cited_paths(
        &root,
        crate_version,
        &target_tag,
        &stale_tag_zenodo,
        &qmd,
    )
    .err()
    .ok_or_else(|| missing("expected error for v2.1.0 supplement tag at target v2.2.0"))?;
    assert!(
        err.to_string().contains("v2.1.0"),
        "unexpected error for stale supplement tag: {err}"
    );

    let simulated_v210_zenodo = stale_tag_zenodo.replacen(
        &format!("\"version\": \"{crate_version}\""),
        "\"version\": \"2.1.0\"",
        1,
    );
    let err = validate_zenodo_supplement_and_cited_paths(
        &root,
        "2.1.0",
        "v2.1.0",
        &simulated_v210_zenodo,
        &qmd,
    )
    .err()
    .ok_or_else(|| missing("expected error when resolving cited paths against tag v2.1.0"))?;
    let err_msg = err.to_string();
    assert!(
        err_msg.contains("Git tag v2.1.0 is missing"),
        "unexpected error for simulated v2.1.0 tag check: {err_msg}"
    );

    // 4. Directly verify real Git tag refs/tags/v2.1.0 against cited paths in paper/paper.qmd:
    //    it must fail naming missing Rounds 13-20, supplementary/, and coupled-nn-snapshots.json.
    let cited_paths = extract_cited_repo_paths(&qmd);
    let tag_err = verify_cited_paths_in_git_tag(&root, "v2.1.0", &cited_paths)
        .err()
        .ok_or_else(|| missing("expected refs/tags/v2.1.0 to miss Rounds 13-20 cited paths"))?;
    let tag_err_msg = tag_err.to_string();
    for expected_missing in [
        "research/round-13-strategy",
        "research/round-20-coupled-rust",
        "supplementary/model-outcomes-overview.xlsx",
        "paper/figures/coupled-nn-snapshots.json",
    ] {
        assert!(
            tag_err_msg.contains(expected_missing),
            "tag v2.1.0 error did not name missing path {expected_missing}: {tag_err_msg}"
        );
    }

    // 5. Dropping the pre-release suffix before tagging v2.2.0 must fail until refs/tags/v2.2.0 exists.
    if crate_version.contains('-') && !git_tag_exists(&root, &target_tag)? {
        let final_version = crate_version.split('-').next().unwrap_or(crate_version);
        let final_zenodo = zenodo.replacen(
            &format!("\"version\": \"{crate_version}\""),
            &format!("\"version\": \"{final_version}\""),
            1,
        );
        let err = validate_zenodo_supplement_and_cited_paths(
            &root,
            final_version,
            &target_tag,
            &final_zenodo,
            &qmd,
        )
        .err()
        .ok_or_else(|| missing("expected non-prerelease version to require existing Git tag"))?;
        assert!(
            err.to_string().contains(&format!("refs/tags/{target_tag}")),
            "unexpected error for untagged final release: {err}"
        );
    }

    Ok(())
}

#[test]
fn printed_report_seals_match_fresh_backtest_on_reference_target() -> TestResult {
    let crate_version = env!("CARGO_PKG_VERSION");
    let guard = TempDirGuard::create_exclusive("powsec-release-seal-gate")?;
    let qmd = read_repo_text("paper/paper.qmd")?;
    let tex = read_repo_text("paper/paper.tex")?;
    let paper_readme = read_repo_text("paper/README.md")?;
    assert!(
        paper_readme.contains(&PINNED_V210_MANIFEST_SHA256[..12]),
        "paper/README.md must print the pinned v2.1.0 backtest-manifest.json prefix"
    );
    let (out_dir, manifest) = run_canonical_backtest(&guard)?;
    let provenance = manifest
        .get("run_provenance")
        .ok_or_else(|| missing("run_provenance"))?
        .as_object()?;
    assert_eq!(
        string_member(provenance, "crate_version")?,
        crate_version,
        "manifest crate_version must equal the crate version"
    );
    let summary = manifest
        .get("headline_summary")
        .ok_or_else(|| missing("headline_summary"))?
        .as_object()?;
    let terminal = summary
        .get("terminal_median_etf_aum_btc")
        .ok_or_else(|| missing("terminal_median_etf_aum_btc"))?
        .as_f64_finite()?;
    assert!(terminal.is_finite() && terminal >= 0.0);
    let seals = manifest
        .get("report_seals")
        .ok_or_else(|| missing("report_seals"))?
        .as_object()?;
    let target_triple = string_member(provenance, "target_triple")?;
    let on_reference_target = target_triple == reference_target(&qmd)?;
    if !on_reference_target {
        eprintln!(
            "release-seal gate: target {target_triple} is not the reference target; \
             printed-seal equality is not checked"
        );
    }

    let mut pinned_prefixes = Vec::new();
    for (seal_key, artifact, figure, pinned_seal) in SEAL_ARTIFACTS {
        let fresh_seal = string_member(seals, seal_key)?;
        assert!(
            fresh_seal.len() == 64 && is_lower_hex(fresh_seal),
            "{seal_key} must be a 64-character lower-hex digest"
        );
        if on_reference_target && crate_version == PINNED_V210_VERSION {
            assert_eq!(
                fresh_seal, pinned_seal,
                "at v2.1.0, fresh {seal_key} must equal the pinned v2.1.0 digest"
            );
        }
        let pinned_prefix = &pinned_seal[..12];
        pinned_prefixes.push(pinned_prefix);
        let qmd_bound = seals_bound_to_artifact(&qmd, artifact, TICK, TICK);
        let tex_bound = seals_bound_to_artifact(&tex, artifact, TEX_TT_OPEN, TEX_TT_CLOSE);
        assert!(
            !qmd_bound.is_empty() && !tex_bound.is_empty(),
            "{artifact} must have its seal printed next to it in paper.qmd and paper.tex"
        );
        let figure_svg = fs::read_to_string(fig_path(figure))?;
        assert!(
            qmd_bound.iter().all(|token| *token == pinned_prefix),
            "seals next to {artifact} in paper.qmd must equal pinned {pinned_prefix}: {qmd_bound:?}"
        );
        assert!(
            tex_bound.iter().all(|token| *token == pinned_prefix),
            "seals next to {artifact} in paper.tex must equal pinned {pinned_prefix}: {tex_bound:?}"
        );
        assert!(
            figure_svg.contains(pinned_prefix),
            "committed {figure} must embed the pinned {seal_key} prefix {pinned_prefix}"
        );
    }
    pinned_prefixes.sort_unstable();
    pinned_prefixes.dedup();
    assert_eq!(
        pinned_prefixes.len(),
        3,
        "the three pinned report seals must be pairwise distinct"
    );

    for token in seals_in_seal_role(&qmd, TICK, TICK) {
        assert!(
            pinned_prefixes.contains(&token),
            "paper.qmd prints stale seal {token}"
        );
    }
    for token in seals_in_seal_role(&tex, TEX_TT_OPEN, TEX_TT_CLOSE) {
        assert!(
            pinned_prefixes.contains(&token),
            "paper.tex prints stale seal {token}"
        );
    }
    for (_, _, figure, own_pinned) in SEAL_ARTIFACTS {
        let own = &own_pinned[..12];
        let figure_svg = fs::read_to_string(fig_path(figure))?;
        for (other_key, _, other_figure, other_pinned) in SEAL_ARTIFACTS {
            let other = &other_pinned[..12];
            if other_figure != figure {
                assert!(
                    !figure_svg.contains(other),
                    "{figure} must not embed the {other_key} seal {other}"
                );
            }
        }
        assert!(figure_svg.contains(own), "{figure} must embed {own}");
    }
    let fig1_committed = fs::read_to_string(fig_path("fig1-hindcast-trajectories.svg"))?;
    for prefix in &pinned_prefixes {
        assert!(
            !fig1_committed.contains(prefix),
            "fig1 is seal-free and must not embed {prefix}"
        );
    }

    let figures_readme = read_repo_text("paper/figures/README.md")?;
    for figure in [
        "fig1-hindcast-trajectories.svg",
        "fig2-table3-scorecard-comparison.svg",
        "fig3-engine-shapley-attribution.svg",
        "fig4-early-warning-timeline.svg",
    ] {
        let committed = fs::read(fig_path(figure))?;
        let digest = sha256_hex(&committed);
        assert!(
            figures_readme.contains(&digest),
            "paper/figures/README.md must print the committed v2.1.0 digest of {figure}"
        );
    }

    // Version-independent numerical CSVs and seal-free fig1 must still match the fresh replay.
    for (rel_file, expected_sha) in PINNED_V210_VERSION_FREE_ARTIFACTS {
        let replayed = fs::read(out_dir.join(rel_file))?;
        assert_eq!(
            sha256_hex(&replayed),
            expected_sha,
            "fresh replay of version-free {rel_file} must match the frozen baseline"
        );
    }

    // Verify exported 32-coalition CSV parity and bounded switched-off daily fee revenue (< 1,257.7 BTC/day).
    let ab_json =
        parse_wire_json_bytes(&fs::read(out_dir.join("engine-ablation-shapley.json"))?, 32)?;
    let expected_coalitions_csv =
        powsec_cli::backtest::render_engine_ablation_coalitions_csv_from_json(&ab_json)?;
    let committed_coalitions_csv =
        read_repo_text("paper/figures/inputs/engine-ablation-coalitions.csv")?;
    assert_eq!(
        committed_coalitions_csv, expected_coalitions_csv,
        "paper/figures/inputs/engine-ablation-coalitions.csv must match fresh canonical replay"
    );
    let eval_days = summary
        .get("evaluation_days")
        .ok_or_else(|| missing("evaluation_days"))?
        .as_u64_exact()? as f64;
    let coalitions = ab_json
        .as_object()?
        .get("coalitions")
        .ok_or_else(|| missing("coalitions"))?
        .as_array()?;
    assert_eq!(coalitions.len(), 32);
    for c in coalitions {
        let c_obj = c.as_object()?;
        let slug = string_member(c_obj, "coalition_slug")?;
        let total_fee_btc = c_obj
            .get("estimand_means")
            .ok_or_else(|| missing("estimand_means"))?
            .as_object()?
            .get("total_fee_revenue_btc")
            .ok_or_else(|| missing("total_fee_revenue_btc"))?
            .as_f64_finite()?;
        let mean_daily_fee_btc = total_fee_btc / eval_days;
        assert!(
            (0.0..1_257.7).contains(&mean_daily_fee_btc),
            "coalition {slug} mean daily fee {mean_daily_fee_btc} BTC/day exceeded historical 1,257.7 BTC/day bound"
        );
    }

    if on_reference_target {
        for (seal_key, _, figure, pinned_seal) in SEAL_ARTIFACTS {
            let fresh_seal_prefix = &string_member(seals, seal_key)?[..12];
            let pinned_prefix = &pinned_seal[..12];
            let replayed_svg = fs::read_to_string(out_dir.join(figure))?;
            let normalized_svg = replayed_svg
                .replace(crate_version, PINNED_V210_VERSION)
                .replace(fresh_seal_prefix, pinned_prefix);
            let committed_svg = fs::read_to_string(fig_path(figure))?;
            assert_eq!(
                sha256_hex(normalized_svg.as_bytes()),
                sha256_hex(committed_svg.as_bytes()),
                "fresh {figure} normalized for crate version and seal footer must match committed v2.1.0 SVG"
            );
        }
    }
    Ok(())
}

fn trajectory_point(date: &str, fee_per_block_btc: f64) -> backtest_svg::DailyTrajectoryPoint {
    backtest_svg::DailyTrajectoryPoint {
        date_utc: String::from(date),
        realized_hashrate_ehs: None,
        hindcast_hashrate_q: [750.0, 800.0, 850.0],
        realized_difficulty_t: None,
        hindcast_difficulty_q50_t: 100.0,
        realized_hashprice: None,
        hindcast_hashprice: Some(50.0),
        realized_fee_per_block_btc: None,
        hindcast_fee_per_block_btc: Some(fee_per_block_btc),
    }
}

fn small_hindcast_report(
    root: &Path,
    policy: &BacktestPolicy,
) -> Result<powsec_core::hindcast::Regime2HindcastReport, TestError> {
    let runtime_policy = CliRuntimePolicy::load_from_repo(root, DEFAULT_POLICY_REL_PATH)?;
    let dataset_policy = runtime_policy.scenario_loader_policy().dataset_policy;
    let scenario = powsec_core::scenario::load_verified_scenario_file(
        root,
        &policy.ex_ante_scenario_rel_path,
        &runtime_policy.scenario_loader_policy(),
    )?;
    let eval_manifest = powsec_core::dataset::verify_dataset_manifest_file(
        root,
        &policy.evaluation_manifest_rel_path,
        &dataset_policy,
    )?;
    let boundary = policy.experiment_boundary(
        scenario.dataset_manifest.manifest_sha256.clone(),
        eval_manifest.manifest_sha256,
    );
    let hindcast_policy = policy.hindcast_execution_policy(1, Some(4), boundary, Vec::new());
    let schedule = powsec_core::hindcast::load_verified_regime2_conditioning_schedule(
        root,
        &policy.evaluation_manifest_rel_path,
        &dataset_policy,
        &policy.origin_cutoff_utc,
        &policy.hindcast_end_date_utc,
    )?;
    Ok(powsec_core::hindcast::execute_regime2_hindcast(
        &scenario,
        &schedule,
        &hindcast_policy,
    )?)
}

/// Returns the y coordinate of the first point of the element that starts at 'at'.
fn first_point_y(svg: &str, at: usize) -> Option<f64> {
    let rest = &svg[at..];
    let start = rest.find("points=\"")? + "points=\"".len();
    let rest = &rest[start..];
    let end = rest.find('"')?;
    rest[..end]
        .split(' ')
        .next()?
        .split_once(',')?
        .1
        .parse()
        .ok()
}

/// Returns the number of elements with the given tag whose first point lies inside the
/// vertical band [y_lo, y_hi].
fn count_in_band(svg: &str, tag: &str, y_lo: f64, y_hi: f64) -> usize {
    let mut count = 0;
    let mut search_from = 0;
    while let Some(rel) = svg[search_from..].find(tag) {
        let at = search_from + rel + tag.len();
        if first_point_y(svg, at).is_some_and(|y| y >= y_lo && y <= y_hi) {
            count += 1;
        }
        search_from = at;
    }
    count
}

/// Returns the y coordinates of every path trace whose first point lies inside the
/// vertical band [y_lo, y_hi].
fn path_traces_in_band(svg: &str, y_lo: f64, y_hi: f64) -> Vec<Vec<f64>> {
    let mut traces = Vec::new();
    let mut search_from = 0;
    while let Some(rel) = svg[search_from..].find("<path d=\"M ") {
        let start = search_from + rel + "<path d=\"M ".len();
        let Some(end_rel) = svg[start..].find('"') else {
            break;
        };
        let body = &svg[start..start + end_rel];
        let ys = body
            .split(" L ")
            .filter_map(|pair| pair.rsplit_once(' '))
            .filter_map(|(_, y)| y.parse::<f64>().ok())
            .collect::<Vec<f64>>();
        if ys.first().is_some_and(|y| *y >= y_lo && *y <= y_hi) {
            traces.push(ys);
        }
        search_from = start + end_rel;
    }
    traces
}

#[test]
fn fig1_panels_bind_band_to_hashrate_only_and_points_to_estimator_inputs() -> TestResult {
    // Skewed three-path day: fees (1, 2, 90) BTC and blocks (1, 2, 3).
    let fees = [1.0_f64, 2.0, 90.0];
    let blocks = [1.0_f64, 2.0, 3.0];
    let mean = |xs: &[f64]| xs.iter().sum::<f64>() / xs.len() as f64;
    let ratio_of_means = mean(&fees) / mean(&blocks);
    let mut per_path_rate = [
        fees[0] / blocks[0],
        fees[1] / blocks[1],
        fees[2] / blocks[2],
    ];
    per_path_rate.sort_by(|a, b| a.total_cmp(b));
    let median_pathwise_rate = per_path_rate[1];
    let mut daily_totals = fees;
    daily_totals.sort_by(|a, b| a.total_cmp(b));
    let median_daily_total_fee = daily_totals[1];
    assert_eq!(ratio_of_means, 15.5);
    assert_eq!(median_pathwise_rate, 1.0);
    assert_eq!(median_daily_total_fee, 2.0);
    assert_ne!(ratio_of_means, median_pathwise_rate);
    assert_ne!(ratio_of_means, median_daily_total_fee);

    let root = repo_root();
    let policy =
        BacktestPolicy::load_from_repo(&root, "configuration/fixtures/valid-backtest-policy.json")?;
    let hindcast = small_hindcast_report(&root, &policy)?;
    // A wide, single-row legend keeps the four-panel geometry independent of wrapping:
    // 67 + 4*224 + 3*33 + 48; each panel maps its padded range onto [y0 + 12, y0 + 212].
    let mut render_policy = policy.svg_render.clone();
    render_policy.width_px = 1612.0;
    render_policy.panel_height_px = 224.0;
    render_policy.margin_top_px = 67.0;
    render_policy.panel_gap_px = 33.0;
    render_policy.band_opacity = 0.375;
    let panel_y0 = [67.0_f64, 324.0, 581.0, 838.0];
    let (a_lo, a_hi) = (panel_y0[0], panel_y0[0] + 224.0);
    let (b_lo, b_hi) = (panel_y0[1], panel_y0[1] + 224.0);
    let (c_lo, c_hi) = (panel_y0[2], panel_y0[2] + 224.0);
    let (d_lo, d_hi) = (panel_y0[3], panel_y0[3] + 224.0);

    let panel_d_values = [1.0_f64, ratio_of_means, 2.0];
    let panel_c_values = [40.0_f64, 50.0, 80.0];
    let moved_c_values = [50.0_f64, 80.0, 130.0];
    let dates = ["2026-02-18", "2026-02-19", "2026-02-20"];
    let points =
        |hashprice: [f64; 3], fee_per_block: [f64; 3]| -> Vec<backtest_svg::DailyTrajectoryPoint> {
            dates
                .iter()
                .enumerate()
                .map(|(index, date)| {
                    let mut point = trajectory_point(date, fee_per_block[index]);
                    point.hindcast_hashprice = Some(hashprice[index]);
                    point
                })
                .collect()
        };
    let svg = backtest_svg::render_fig1_hindcast_trajectories(
        &points(panel_c_values, panel_d_values),
        &hindcast,
        &render_policy,
    )?;

    // Only Panel A carries a band; only Panels A and B carry a median polyline.
    assert_eq!(
        svg.matches("<polygon").count(),
        1,
        "exactly one band polygon"
    );
    assert_eq!(count_in_band(&svg, "<polygon", a_lo, a_hi), 1);
    assert_eq!(
        svg.matches("<polyline").count(),
        2,
        "median polylines in Panels A and B only"
    );
    assert_eq!(count_in_band(&svg, "<polyline", a_lo, a_hi), 1);
    assert_eq!(count_in_band(&svg, "<polyline", b_lo, b_hi), 1);
    for (lo, hi) in [(c_lo, c_hi), (d_lo, d_hi)] {
        assert_eq!(count_in_band(&svg, "<polygon", lo, hi), 0);
        assert_eq!(count_in_band(&svg, "<polyline", lo, hi), 0);
    }

    // Panel D is a single point-estimate trace placed by hindcast_fee_per_block_btc.
    let panel_d = path_traces_in_band(&svg, d_lo, d_hi);
    assert_eq!(panel_d.len(), 1, "Panel D draws exactly one hindcast trace");
    let ys = &panel_d[0];
    assert_eq!(ys.len(), 3);
    let slope_0_1 = (ys[0] - ys[1]) / (panel_d_values[0] - panel_d_values[1]);
    let slope_2_1 = (ys[2] - ys[1]) / (panel_d_values[2] - panel_d_values[1]);
    assert!(
        slope_0_1 < 0.0 && (slope_0_1 - slope_2_1).abs() < 0.02,
        "Panel D y must be affine and decreasing in the ratio of means: {slope_0_1} vs {slope_2_1}"
    );
    let panel_c = path_traces_in_band(&svg, c_lo, c_hi);
    assert_eq!(panel_c.len(), 1, "Panel C draws exactly one hindcast trace");
    // Moving only the hashprice leaves Panel D untouched; moving only the fee estimate
    // leaves Panel C untouched.
    let moved_hashprice = backtest_svg::render_fig1_hindcast_trajectories(
        &points(moved_c_values, panel_d_values),
        &hindcast,
        &render_policy,
    )?;
    assert_eq!(path_traces_in_band(&moved_hashprice, d_lo, d_hi), panel_d);
    assert_ne!(path_traces_in_band(&moved_hashprice, c_lo, c_hi), panel_c);
    let moved_fees = backtest_svg::render_fig1_hindcast_trajectories(
        &points(panel_c_values, [median_daily_total_fee; 3]),
        &hindcast,
        &render_policy,
    )?;
    assert_eq!(path_traces_in_band(&moved_fees, c_lo, c_hi), panel_c);
    assert_ne!(path_traces_in_band(&moved_fees, d_lo, d_hi), panel_d);
    Ok(())
}

#[test]
fn signed_etf_and_miner_band_cli_polarity_and_determinism() -> TestResult {
    let root = repo_root();
    let invoke = |fixture: &str, threads: &str| -> Result<Vec<u8>, TestError> {
        let mut bytes = Vec::new();
        run_cli_with_writer(
            &[
                String::from("simulate"),
                String::from("--repo-root"),
                root.to_string_lossy().into_owned(),
                String::from("--scenario"),
                format!("configuration/fixtures/{fixture}.json"),
                String::from("--threads"),
                String::from(threads),
                String::from("--paths"),
                String::from("4"),
                String::from("--include-paths"),
            ],
            &mut bytes,
        )?;
        Ok(bytes)
    };
    let fixture = "valid-signed-etf-miner-band";
    let first = invoke(fixture, "1")?;
    let second = invoke(fixture, "2")?;
    let parse = |bytes: &[u8]| -> Result<WireJsonValue, TestError> {
        Ok(parse_wire_json_bytes(bytes, 32)?
            .as_object()?
            .get("paths")
            .ok_or_else(|| missing("paths"))?
            .clone())
    };
    assert_eq!(parse(&first)?, parse(&second)?);
    for invalid in ["invalid-negative-etf-inflow", "invalid-negative-miner-band"] {
        assert!(invoke(invalid, "1").is_err());
    }
    Ok(())
}

#[test]
fn backtest_policy_and_binding_requirement_miner_tickers_exist_in_pinned_filings() -> TestResult {
    let root = repo_root();
    let runtime_policy = CliRuntimePolicy::load_from_repo(&root, DEFAULT_POLICY_REL_PATH)?;
    let dataset_policy = runtime_policy.scenario_loader_policy().dataset_policy;
    let bt_policy =
        BacktestPolicy::load_from_repo(&root, powsec_cli::DEFAULT_BACKTEST_POLICY_REL_PATH)?;

    let mut required_tickers: std::collections::BTreeSet<String> =
        std::collections::BTreeSet::new();
    for t in &bt_policy.scorecard.ai_pivot_tickers {
        required_tickers.insert(String::from(t.as_str()));
    }
    for t in &bt_policy.scorecard.pure_play_tickers {
        required_tickers.insert(String::from(t.as_str()));
    }
    for (miner, _) in &bt_policy.scorecard.legacy_miner_cohort_indices {
        let ticker = match miner {
            powsec_core::legacy_matching::LegacyNamedMiner::Wulf => "WULF",
            powsec_core::legacy_matching::LegacyNamedMiner::Cifr => "CIFR",
            powsec_core::legacy_matching::LegacyNamedMiner::Corz => "CORZ",
            powsec_core::legacy_matching::LegacyNamedMiner::Mara => "MARA",
            powsec_core::legacy_matching::LegacyNamedMiner::Riot => "RIOT",
            powsec_core::legacy_matching::LegacyNamedMiner::Clsk => "CLSK",
        };
        required_tickers.insert(String::from(ticker));
    }

    // Also extract every backticked upper-case ticker example in PSM-REQ-005 of BINDING-REQUIREMENTS.md.
    let binding_reqs = read_repo_text("BINDING-REQUIREMENTS.md")?;
    let req_005_line = binding_reqs
        .lines()
        .find(|line| line.contains("`PSM-REQ-005`"))
        .ok_or_else(|| missing("PSM-REQ-005 row in BINDING-REQUIREMENTS.md"))?;
    let mut rest = req_005_line;
    while let Some(open_idx) = rest.find('`') {
        let after_open = &rest[open_idx + 1..];
        let Some(close_idx) = after_open.find('`') else {
            break;
        };
        let token = &after_open[..close_idx];
        if (3..=5).contains(&token.len()) && token.bytes().all(|b| b.is_ascii_uppercase()) {
            required_tickers.insert(String::from(token));
        }
        rest = &after_open[close_idx + 1..];
    }
    assert!(required_tickers.contains("CORZ"));
    assert!(required_tickers.contains("WULF"));
    assert!(required_tickers.contains("IREN"));

    for manifest_rel in [
        "data/empirical-v1-cutoff-20260217-manifest.json",
        bt_policy.evaluation_manifest_rel_path.as_str(),
    ] {
        let verified = powsec_core::dataset::verify_dataset_manifest_file(
            &root,
            manifest_rel,
            &dataset_policy,
        )?;
        let filings_src = verified
            .sources
            .iter()
            .find(|s| s.table_kind == powsec_core::dataset::DatasetTableKind::PublicMinersFilings)
            .ok_or_else(|| missing("PublicMinersFilings source"))?;
        let filings_json = parse_wire_json_bytes(
            &fs::read(root.join(&filings_src.path))?,
            dataset_policy.max_json_depth,
        )?;
        let filings_obj = filings_json.as_object()?;
        let mut present_tickers = std::collections::BTreeSet::new();
        for key in ["filings", "daily_equity_returns"] {
            for row in filings_obj
                .get(key)
                .ok_or_else(|| missing(key))?
                .as_array()?
            {
                present_tickers.insert(string_member(row.as_object()?, "ticker")?.to_owned());
            }
        }
        for ticker in &required_tickers {
            assert!(
                present_tickers.contains(ticker),
                "ticker {ticker} missing from pinned {manifest_rel} ({})",
                filings_src.path
            );
        }
        // Negative check: unpinned ticker BTDR is absent from the frozen M1 filings snapshot.
        assert!(!present_tickers.contains("BTDR"));
    }
    Ok(())
}
