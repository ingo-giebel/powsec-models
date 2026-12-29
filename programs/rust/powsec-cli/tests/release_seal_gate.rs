// Contract source: concept/CONCEPT.md
//! Release-seal gate pinning the v2.1.0 backtest baseline alongside active pre-release
//! 2.2.0-alpha.1 / target v2.2.0 manuscript and Zenodo parity (PSM-REQ-008 provenance;
//! OI-20261223-01 Actions 4 and 5; F-22 under D-08 Option A).
//!
//! The active crate version must equal the workspace version, both Cargo.lock package
//! versions, and paper/.zenodo.json version strictly, while its base release version matches
//! the mutation-policy target_release_tag. Frontmatter keywords in paper/paper.qmd must match
//! paper/.zenodo.json verbatim in order, and every repository path cited by paper/paper.qmd
//! must exist in the active checkout. Check the clean release commit before tagging, then
//! check the isSupplementedBy tag itself as soon as it exists.
//! Frozen v2.1.0 backtest-manifest.json and report-seal checks remain enforced alongside
//! canonical numerical CSV replay, Figure 1 panel binding, and negative release-gate checks.

use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::io::Write;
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
const REFERENCE_TARGET: &str = "aarch64-apple-darwin";

/// The order here is also the order of the report seals in the reproduction table.
const SEAL_ARTIFACTS: [(&str, &str, &str); 3] = [
    (
        "table3_scorecard_sha256",
        "table3-scorecard.json",
        "fig2-table3-scorecard-comparison.svg",
    ),
    (
        "engine_ablation_sha256",
        "engine-ablation-shapley.json",
        "fig3-engine-shapley-attribution.svg",
    ),
    (
        "early_warning_sha256",
        "early-warning-indicators.json",
        "fig4-early-warning-timeline.svg",
    ),
];

#[derive(Clone, Copy)]
struct ReferenceRun {
    version: &'static str,
    reports: [&'static str; 3],
    manifest: &'static str,
}

// Also read by test_reproduction_table.py. An SVG change affects the manifest, not the reports.
const REFERENCE_RUNS: [ReferenceRun; 3] = [
    ReferenceRun {
        version: "2.1.0",
        reports: [
            "a8cd8c00ce5db418b8f0d3fadbd67ca58a04f982da3b352e50c0d9652f113891",
            "3f1cbf4c1e497fbd5a7bff62e7712ef73f4442024225523d2773fe17a6829bca",
            "0e0e9e54b7d6e8b9f203503907c6d4c164dae7f801fcdffad805cf3acd685e7a",
        ],
        manifest: "d93d43a90491a2dcde99e17ef8b2fc08c591283e8910043820c63c0f7e5da553",
    },
    ReferenceRun {
        version: "2.2.0-alpha.1",
        reports: [
            "d229702778bdd8879fbad18e278b43405cda84343085e4b558d519fee110300b",
            "a2d01af3656ed8b697bf5d0fa7d663843ebe1d3cc6360f799798f3886858d794",
            "8d8a08847cd44825b2f42667f5d65cf811d5045214009b0d95c503c58957efeb",
        ],
        manifest: "1779586dd68aff287eba0f88afd5905798b4904e97b28b7c4327f6c5afcc56ec",
    },
    ReferenceRun {
        version: "2.2.0",
        reports: [
            "d8aba67cd7a8eeb4062457a7e27d2e9c869bdde2eb21532a5bb4ac536de9bdba",
            "f0949d93bdd6952a2aacd85f644a18b3ff688ee9e958b44d50e79d513a195882",
            "a93584a2c36eef6c88658d9148b6a7847c4fa5555dc0ff02b650b8366329385d",
        ],
        manifest: "d0c7a7356263f9057f866c544863020e10b10166c6a7c1b3fdacd4ed03bae682",
    },
];

fn reference_run(version: &str) -> Result<ReferenceRun, TestError> {
    REFERENCE_RUNS
        .iter()
        .find(|run| run.version == version)
        .copied()
        .ok_or_else(|| missing(&format!("reference seals for powsec-cli {version}")))
}

impl ReferenceRun {
    fn prefixes(self) -> [&'static str; 3] {
        self.reports.map(|digest| &digest[..12])
    }

    fn printed_digests(self) -> impl Iterator<Item = &'static str> {
        self.prefixes().into_iter().chain([&self.manifest[..12]])
    }

    fn verify_printed_seals(self, path: &str, text: &str) -> TestResult {
        let tokens: BTreeSet<_> = text
            .split(|c: char| !c.is_ascii_hexdigit())
            .filter(|token| token.len() == 12)
            .collect();
        for prefix in self.printed_digests() {
            if !tokens.contains(prefix) {
                return Err(missing(&format!(
                    "powsec-cli {} digest {prefix} in {path}",
                    self.version
                )));
            }
        }
        Ok(())
    }

    fn verify_reports(self, manifest: &JsonObject) -> TestResult {
        let provenance = manifest
            .get("run_provenance")
            .ok_or_else(|| missing("run_provenance"))?
            .as_object()?;
        let target = string_member(provenance, "target_triple")?;
        assert_eq!(string_member(provenance, "crate_version")?, self.version);
        let seals = manifest
            .get("report_seals")
            .ok_or_else(|| missing("report_seals"))?
            .as_object()?;
        for ((key, _, _), expected) in SEAL_ARTIFACTS.into_iter().zip(self.reports) {
            let fresh = string_member(seals, key)?;
            if fresh.len() != 64
                || !is_lower_hex(fresh)
                || (target == REFERENCE_TARGET && fresh != expected)
            {
                return Err(format!(
                    "powsec-cli {}: fresh {key} {fresh} differs from reference {expected}",
                    self.version
                )
                .into());
            }
        }
        Ok(())
    }
}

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

/// Inline code in Quarto or its generated LaTeX. A row can wrap across several TeX lines.
fn code_tokens(text: &str, tex: bool) -> Vec<&str> {
    if tex {
        text.split(TEX_TT_OPEN)
            .skip(1)
            .filter_map(|s| s.split_once(TEX_TT_CLOSE).map(|(code, _)| code))
            .collect()
    } else {
        text.split(TICK).skip(1).step_by(2).collect()
    }
}

fn validate_manuscript(
    text: &str,
    tex: bool,
    baseline: ReferenceRun,
    active: ReferenceRun,
) -> TestResult {
    let runs = [baseline, active];
    let allowed = |i: usize, token: &str| runs.iter().any(|run| run.prefixes()[i] == token);
    // The scorecard and early-warning captions print a single seal each, in this order.
    let normalized = text.replace("\\protect", "");
    let open = if tex { TEX_TT_OPEN } else { TICK };
    let close = if tex { TEX_TT_CLOSE } else { TICK };
    let captions: Vec<_> = normalized
        .split("seal")
        .skip(1)
        .filter_map(|tail| {
            tail.trim_start()
                .strip_prefix(open)?
                .split_once(close)
                .map(|(token, _)| token)
        })
        .collect();
    if captions.len() != 2 || !allowed(0, captions[0]) || !allowed(2, captions[1]) {
        return Err(
            format!("invalid scorecard or early-warning caption seals: {captions:?}").into(),
        );
    }

    // Each slot must still match its own artifact, not just any known report prefix.
    let paragraphs: Vec<_> = text
        .split("\n\n")
        .filter(|p| p.contains("early-warning-indicators.json"))
        .collect();
    let rows: Vec<_> = if tex {
        text.split("Backtest &")
            .skip(1)
            .filter_map(|row| row.split_once("\\\\").map(|(cells, _)| cells))
            .collect()
    } else {
        text.lines()
            .filter(|line| line.starts_with("| Backtest |"))
            .collect()
    };
    let count = runs.len();
    if paragraphs.len() != count || rows.len() != count {
        return Err(format!(
            "expected {count} report lists and backtest rows, found {} and {}",
            paragraphs.len(),
            rows.len()
        )
        .into());
    }
    for ((paragraph, row), run) in paragraphs.into_iter().zip(rows).zip(runs) {
        let prose = code_tokens(paragraph, tex);
        let cells = code_tokens(row, tex);
        let digests = |tokens: &[&str]| {
            tokens
                .iter()
                .copied()
                .filter(|t| t.len() == 12 && is_lower_hex(t))
                .map(str::to_owned)
                .collect::<Vec<_>>()
        };
        let listed = digests(&cells);
        let printed = digests(&prose);
        if printed.len() != 4
            || listed.len() != 4
            || printed[0] != run.manifest[..12]
            || listed[3] != run.manifest[..12]
        {
            return Err(format!(
                "invalid {} manifest or report count: {printed:?}, {listed:?}",
                run.version
            )
            .into());
        }
        if !prose
            .windows(2)
            .any(|pair| pair == ["powsec-cli", run.version])
            || !cells
                .windows(2)
                .any(|pair| pair == ["powsec-cli", run.version])
        {
            return Err(missing(&format!("powsec-cli {} attribution", run.version)));
        }
        for (i, (_, artifact, _)) in SEAL_ARTIFACTS.iter().enumerate() {
            let seal = &printed[i + 1];
            if !prose
                .windows(2)
                .any(|pair| pair == [seal.as_str(), *artifact])
                || seal != run.prefixes()[i]
                || listed[i] != run.prefixes()[i]
            {
                return Err(format!(
                    "invalid {} seal for {artifact}: {seal}, {}",
                    run.version, listed[i]
                )
                .into());
            }
        }
    }
    Ok(())
}

fn validate_figure(
    svg: &str,
    i: usize,
    baseline: ReferenceRun,
    active: ReferenceRun,
) -> Result<&str, TestError> {
    let tokens: Vec<_> = svg
        .split(|c: char| !c.is_ascii_hexdigit())
        .filter(|s| s.len() >= 12)
        .collect();
    if let [token] = tokens.as_slice()
        && [baseline.prefixes()[i], active.prefixes()[i]].contains(token)
    {
        return Ok(token);
    }
    Err(format!("invalid {} report seal: {tokens:?}", SEAL_ARTIFACTS[i].2).into())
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
    match output.status.code() {
        Some(0) => Ok(true),
        Some(1) => Ok(false),
        _ => Err(format!(
            "cannot resolve refs/tags/{tag}: {}",
            String::from_utf8_lossy(&output.stderr)
        )
        .into()),
    }
}

fn git_text(root: &Path, args: &[&str]) -> Result<String, TestError> {
    let output = Command::new("git")
        .arg("-C")
        .arg(root)
        .args(args)
        .output()?;
    if !output.status.success() {
        return Err(format!("git {args:?}: {}", String::from_utf8_lossy(&output.stderr)).into());
    }
    Ok(String::from_utf8(output.stdout)?)
}

fn verify_release_tag(root: &Path, revision: &str, crate_version: &str) -> TestResult {
    if git_text(root, &["cat-file", "-t", revision])?.trim() != "tag" {
        return Err(format!("{revision} must be an annotated tag").into());
    }
    let cargo = git_text(
        root,
        &["show", &format!("{revision}:programs/rust/Cargo.toml")],
    )?;
    let tagged_version = workspace_version(&cargo)?;
    if tagged_version != crate_version {
        return Err(format!(
            "{revision} workspace version {tagged_version} must equal {crate_version}"
        )
        .into());
    }
    Ok(())
}

fn verify_cited_paths_in_revision(
    root: &Path,
    revision: &str,
    cited_paths: &BTreeSet<String>,
) -> Result<(), TestError> {
    let output = Command::new("git")
        .arg("-C")
        .arg(root)
        .args(["ls-tree", "-rz", "--name-only", revision])
        .output()?;
    if !output.status.success() {
        return Err(format!(
            "release-seal gate: git ls-tree failed for {revision}: {}",
            String::from_utf8_lossy(&output.stderr)
        )
        .into());
    }
    let stdout = String::from_utf8(output.stdout)?;
    let tree_files: BTreeSet<&str> = stdout.split_terminator('\0').collect();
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
            "release-seal gate: {revision} is missing {} cited path(s): {}",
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
    } else {
        let expected_tag = format!("v{crate_version}");
        if supplement_tag != expected_tag || supplement_tag != target_tag {
            return Err(format!(
                "release-seal gate: release isSupplementedBy tag ({supplement_tag}) must equal {expected_tag} and target_release_tag ({target_tag})"
            )
            .into());
        }
    }

    verify_cited_paths_on_disk(root, &cited_paths)?;
    if git_tag_exists(root, &supplement_tag)? {
        let revision = format!("refs/tags/{supplement_tag}");
        verify_release_tag(root, &revision, crate_version)?;
        verify_cited_paths_in_revision(root, &revision, &cited_paths)?;
    } else if !is_prerelease {
        // Untracked files must not satisfy the pre-tag release check (VCS-011).
        verify_cited_paths_in_revision(root, "HEAD", &cited_paths)?;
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
    note_missing_final_release_tag(&root, crate_version, std::io::stderr().lock())?;
    if crate_version != PINNED_V210_VERSION {
        assert_eq!(
            prev_tag.trim_start_matches('v'),
            PINNED_V210_VERSION,
            "previous_release_tag must record v2.1.0 while frozen v2.1.0 backtest seals remain referenced"
        );
    }
    let paper_readme = read_repo_text("paper/README.md")?;
    let manifest_prefix = &reference_run(PINNED_V210_VERSION)?.manifest[..12];
    let expected_readme_binding = format!("`backtest-manifest.json` (`{manifest_prefix}\u{2026}`)");
    assert!(
        paper_readme.contains(&expected_readme_binding),
        "paper/README.md must bind backtest-manifest.json to pinned v2.1.0 prefix {manifest_prefix}"
    );
    reference_run(crate_version)?.verify_printed_seals("paper/README.md", &paper_readme)
}

#[test]
fn assessed_paper_readme_and_each_missing_active_digest_fail() -> TestResult {
    let path = "paper/README.md";
    let old = git_text(&repo_root(), &["show", "5402649:paper/README.md"])?;
    let alpha = reference_run("2.2.0-alpha.1")?;
    assert!(alpha.verify_printed_seals(path, &old).is_err());
    let active = reference_run(env!("CARGO_PKG_VERSION"))?;
    let text = read_repo_text(path)?;
    for prefix in active.printed_digests() {
        let altered = text.replace(prefix, "deadbeef0000");
        assert!(active.verify_printed_seals(path, &altered).is_err());
    }
    Ok(())
}

#[test]
fn lightweight_and_wrong_version_annotated_tags_fail() -> TestResult {
    let guard = TempDirGuard::create_exclusive("powsec-release-tags")?;
    let root = &guard.0;
    let status = Command::new("git")
        .args(["clone", "--quiet", "--shared", "--bare", "--no-tags"])
        .arg(repo_root())
        .arg(root)
        .status()?;
    assert!(status.success());
    let revision = "refs/tags/v2.2.0";
    git_text(root, &["update-ref", revision, "5402649"])?;
    let err = verify_release_tag(root, revision, "2.2.0").unwrap_err();
    assert!(err.to_string().contains("annotated tag"), "{err}");
    git_text(
        root,
        &[
            "-c",
            "user.name=Release Test",
            "-c",
            "user.email=test@example.org",
            "tag",
            "--no-sign",
            "-f",
            "-a",
            "v2.2.0",
            "-m",
            "Test release",
            "5402649",
        ],
    )?;
    let err = verify_release_tag(root, revision, "2.2.0").unwrap_err();
    assert!(
        err.to_string().contains("workspace version 2.2.0-alpha.1"),
        "{err}"
    );
    Ok(())
}

fn skipped_to(mut out: impl Write, check: &str, reason: &str) -> TestResult {
    writeln!(out, "SKIPPED {check}: {reason}")?;
    Ok(())
}

// Write directly to stderr so a passing test cannot hide a skipped check in captured output.
fn skipped(check: &str, reason: &str) -> TestResult {
    skipped_to(std::io::stderr().lock(), check, reason)
}

fn note_missing_final_release_tag(root: &Path, crate_version: &str, out: impl Write) -> TestResult {
    let tag = format!("v{crate_version}");
    if !crate_version.contains('-') && !git_tag_exists(root, &tag)? {
        skipped_to(
            out,
            "release tag annotation and tagged version",
            &format!("refs/tags/{tag} is absent"),
        )?;
    }
    Ok(())
}

#[test]
fn missing_and_misnamed_final_release_tags_emit_skipped_notice() -> TestResult {
    let guard = TempDirGuard::create_exclusive("powsec-release-tag-skip")?;
    let root = &guard.0;
    let status = Command::new("git")
        .args(["clone", "--quiet", "--shared", "--bare", "--no-tags"])
        .arg(repo_root())
        .arg(root)
        .status()?;
    assert!(status.success());

    let expected =
        "SKIPPED release tag annotation and tagged version: refs/tags/v2.2.0 is absent\n";

    let mut prerelease_out = Vec::new();
    note_missing_final_release_tag(root, "2.2.0-alpha.1", &mut prerelease_out)?;
    assert!(prerelease_out.is_empty());

    // 1. Without any v2.2.0 tag, the SKIPPED notice is emitted.
    let mut no_tag_out = Vec::new();
    note_missing_final_release_tag(root, "2.2.0", &mut no_tag_out)?;
    assert_eq!(String::from_utf8(no_tag_out)?, expected);

    // 2. When only misnamed tags v2.2 and 2.2.0 exist, the SKIPPED notice is still emitted.
    for misnamed in ["v2.2", "2.2.0"] {
        git_text(
            root,
            &[
                "-c",
                "user.name=Release Test",
                "-c",
                "user.email=test@example.org",
                "tag",
                "--no-sign",
                "-a",
                misnamed,
                "-m",
                "Misnamed release tag",
                "HEAD",
            ],
        )?;
        assert!(git_tag_exists(root, misnamed)?);
    }
    let mut misnamed_out = Vec::new();
    note_missing_final_release_tag(root, "2.2.0", &mut misnamed_out)?;
    assert_eq!(String::from_utf8(misnamed_out)?, expected);

    // 3. When annotated tag v2.2.0 exists, no SKIPPED line is emitted.
    git_text(
        root,
        &[
            "-c",
            "user.name=Release Test",
            "-c",
            "user.email=test@example.org",
            "tag",
            "--no-sign",
            "-a",
            "v2.2.0",
            "-m",
            "Release v2.2.0",
            "HEAD",
        ],
    )?;
    assert!(git_tag_exists(root, "v2.2.0")?);
    let mut tagged_out = Vec::new();
    note_missing_final_release_tag(root, "2.2.0", &mut tagged_out)?;
    assert!(tagged_out.is_empty());
    Ok(())
}

#[test]
fn release_pdf_shows_active_backtest_seals() -> TestResult {
    let version = env!("CARGO_PKG_VERSION");
    if version.contains('-') {
        return skipped("release PDF backtest seals", "prerelease workspace");
    }
    let path = "paper/paper.pdf";
    let output = match Command::new("pdftotext")
        .arg("-layout")
        .arg(repo_root().join(path))
        .arg("-")
        .output()
    {
        Err(err) if err.kind() == std::io::ErrorKind::NotFound => {
            if std::env::var("GITHUB_ACTIONS").as_deref() == Ok("true") {
                return skipped(
                    "release PDF backtest seals",
                    "pdftotext unavailable on hosted runner",
                );
            }
            return Err(missing("pdftotext for release PDF backtest seals"));
        }
        result => result?,
    };
    if !output.status.success() {
        return Err(format!("pdftotext: {}", String::from_utf8_lossy(&output.stderr)).into());
    }
    reference_run(version)?.verify_printed_seals(path, &String::from_utf8(output.stdout)?)
}

#[test]
fn release_pdf_rejects_alpha_seals_but_allows_stored_alpha_versions() -> TestResult {
    let release = reference_run("2.2.0")?;
    let alpha = reference_run("2.2.0-alpha.1")?;
    let text = |run: ReferenceRun| {
        format!(
            "Round 14: 2.2.0-alpha.1\nBacktest: {} {} {}",
            run.version,
            run.prefixes().join(" "),
            &run.manifest[..12]
        )
    };
    release.verify_printed_seals("paper/paper.pdf", &text(release))?;
    assert!(
        release
            .verify_printed_seals("paper/paper.pdf", &text(alpha))
            .is_err()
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
        err_msg.contains("refs/tags/v2.1.0 is missing"),
        "unexpected error for simulated v2.1.0 tag check: {err_msg}"
    );

    Ok(())
}

#[test]
fn existing_release_tag_must_contain_each_citation_even_if_checkout_has_it() -> TestResult {
    // 4. The real annotated v2.1.0 predates these paths in the current checkout.
    let root = repo_root();
    let qmd = read_repo_text("paper/paper.qmd")?;
    let cited_paths = extract_cited_repo_paths(&qmd);
    verify_cited_paths_on_disk(&root, &cited_paths)?;
    let tag_err_msg = verify_cited_paths_in_revision(&root, "refs/tags/v2.1.0", &cited_paths)
        .err()
        .ok_or_else(|| missing("expected cited-path error"))?
        .to_string();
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

    Ok(())
}

#[test]
fn untagged_final_release_requires_citations_in_both_head_and_checkout() -> TestResult {
    // 5. Exercise the pre-tag path even after the real release tag has been minted.
    let guard = TempDirGuard::create_exclusive("powsec-untagged-release")?;
    let root = &guard.0;
    let status = Command::new("git")
        .args(["clone", "--quiet", "--shared", "--no-tags"])
        .arg(repo_root())
        .arg(root)
        .status()?;
    assert!(status.success());
    assert!(!git_tag_exists(root, "v2.2.0")?);
    let zenodo =
        read_repo_text("paper/.zenodo.json")?.replacen(env!("CARGO_PKG_VERSION"), "2.2.0", 1);
    let qmd = read_repo_text("paper/paper.qmd")?;
    let validate =
        |text| validate_zenodo_supplement_and_cited_paths(root, "2.2.0", "v2.2.0", &zenodo, text);
    validate(&qmd)?;

    let path = "paper/uncommitted-citation.json";
    let extra = format!("{qmd}\n`{path}`");
    let absent = validate(&extra)
        .err()
        .ok_or_else(|| missing("expected cited-path error"))?
        .to_string();
    assert!(
        absent.contains("active checkout") && absent.contains(path),
        "{absent}"
    );
    fs::write(root.join(path), "{}")?;
    let untracked = validate(&extra)
        .err()
        .ok_or_else(|| missing("expected cited-path error"))?
        .to_string();
    assert!(
        untracked.contains("HEAD") && untracked.contains(path),
        "{untracked}"
    );
    Ok(())
}

fn validate_figure_readme(text: &str, run: ReferenceRun) -> TestResult {
    let [scorecard, attribution, warning] = run.prefixes();
    let binding = format!(
        "`powsec-cli` `{}` produced `{scorecard}`, `{attribution}`, and `{warning}`",
        run.version
    );
    if !text.contains(&binding) {
        return Err(missing(&binding));
    }
    Ok(())
}

#[test]
fn unknown_versions_and_wrong_artifact_seals_are_rejected() -> TestResult {
    assert!(reference_run("9.9.9").is_err());
    let baseline = reference_run(PINNED_V210_VERSION)?;
    let active = reference_run(env!("CARGO_PKG_VERSION"))?;
    let svg = fs::read_to_string(fig_path(SEAL_ARTIFACTS[0].2))?;
    let original = validate_figure(&svg, 0, baseline, active)?;
    for run in [baseline, active] {
        let updated = svg.replace(original, run.prefixes()[0]);
        validate_figure(&updated, 0, baseline, active)?;
    }
    for wrong in ["deadbeef0000", active.prefixes()[1]] {
        assert!(validate_figure(&svg.replace(original, wrong), 0, baseline, active).is_err());
        for (path, tex) in [("paper/paper.qmd", false), ("paper/paper.tex", true)] {
            let altered = read_repo_text(path)?.replace(baseline.prefixes()[0], wrong);
            assert!(validate_manuscript(&altered, tex, baseline, active).is_err());
        }
    }
    Ok(())
}

#[test]
fn consistent_but_false_attribution_still_fails_fresh_replay() -> TestResult {
    if powsec_core::crate_target_triple() != REFERENCE_TARGET {
        return skipped(
            "fresh backtest seal check for false attribution",
            REFERENCE_TARGET,
        );
    }
    let baseline = reference_run(PINNED_V210_VERSION)?;
    let active = reference_run(env!("CARGO_PKG_VERSION"))?;
    let mut forged = active;
    let original = forged.prefixes()[1];
    forged.reports[1] = "deadbeef00000000000000000000000000000000000000000000000000000000";
    let substitute = |text: &str| text.replace(original, forged.prefixes()[1]);
    let figure = fs::read_to_string(fig_path(SEAL_ARTIFACTS[1].2))?;
    let embedded = validate_figure(&figure, 1, baseline, active)?;
    let false_figure = figure.replace(embedded, forged.prefixes()[1]);
    let readme = substitute(&read_repo_text("paper/figures/README.md")?).replace(
        &sha256_hex(figure.as_bytes()),
        &sha256_hex(false_figure.as_bytes()),
    );
    assert!(readme.contains(&sha256_hex(false_figure.as_bytes())));
    validate_figure_readme(&readme, forged)?;
    assert_eq!(
        validate_figure(&false_figure, 1, baseline, forged)?,
        forged.prefixes()[1]
    );
    for (path, tex) in [("paper/paper.qmd", false), ("paper/paper.tex", true)] {
        validate_manuscript(&substitute(&read_repo_text(path)?), tex, baseline, forged)?;
    }
    let guard = TempDirGuard::create_exclusive("powsec-false-attribution")?;
    let (_, manifest) = run_canonical_backtest(&guard)?;
    let err = forged
        .verify_reports(&manifest)
        .err()
        .ok_or_else(|| missing("fresh attribution mismatch"))?;
    assert!(
        err.to_string().contains("fresh engine_ablation_sha256"),
        "{err}"
    );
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
        paper_readme.contains(&reference_run(PINNED_V210_VERSION)?.manifest[..12]),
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
    let target_triple = string_member(provenance, "target_triple")?;
    assert_eq!(target_triple, powsec_core::crate_target_triple());
    assert_eq!(reference_target(&qmd)?, REFERENCE_TARGET);
    let baseline = reference_run(PINNED_V210_VERSION)?;
    let active = reference_run(crate_version)?;
    active.verify_reports(&manifest)?;
    if target_triple == REFERENCE_TARGET {
        assert_eq!(
            sha256_hex(&fs::read(out_dir.join("backtest-manifest.json"))?),
            active.manifest
        );
    } else {
        skipped(
            "fresh backtest report seals, manifest and SVG comparison",
            REFERENCE_TARGET,
        )?;
    }
    let frozen = fs::read(fig_path("inputs/backtest-manifest.json"))?;
    assert_eq!(sha256_hex(&frozen), baseline.manifest);
    baseline.verify_reports(parse_wire_json_bytes(&frozen, 32)?.as_object()?)?;
    validate_manuscript(&qmd, false, baseline, active)?;
    validate_manuscript(&tex, true, baseline, active)?;
    let figures_readme = read_repo_text("paper/figures/README.md")?;
    let fig1_committed = fs::read_to_string(fig_path("fig1-hindcast-trajectories.svg"))?;
    for run in [baseline, active] {
        validate_figure_readme(&figures_readme, run)?;
        let prefixes = run.prefixes();
        assert_eq!(prefixes.into_iter().collect::<BTreeSet<_>>().len(), 3);
        for prefix in prefixes {
            assert!(
                !fig1_committed.contains(prefix),
                "fig1 must not embed {prefix}"
            );
        }
    }
    for figure in ["fig1-hindcast-trajectories.svg"]
        .into_iter()
        .chain(SEAL_ARTIFACTS.map(|(_, _, figure)| figure))
    {
        let digest = sha256_hex(&fs::read(fig_path(figure))?);
        assert!(
            figures_readme.contains(&format!("`{figure}`: `{digest}`")),
            "invalid SVG digest for {figure}"
        );
    }
    for (i, (_, _, figure)) in SEAL_ARTIFACTS.into_iter().enumerate() {
        let committed = fs::read_to_string(fig_path(figure))?;
        let embedded = validate_figure(&committed, i, baseline, active)?;
        if target_triple == REFERENCE_TARGET {
            let replayed = fs::read_to_string(out_dir.join(figure))?;
            let fresh = active.prefixes()[i];
            assert_eq!(validate_figure(&replayed, i, baseline, active)?, fresh);
            // Only the already-validated footer may differ from a fresh SVG.
            let normalized = replayed.replace(fresh, embedded);
            assert_eq!(
                sha256_hex(normalized.as_bytes()),
                sha256_hex(committed.as_bytes()),
                "fresh {figure} differs beyond its report seal"
            );
        }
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

#[test]
fn backtest_policy_schema_rejects_unit_cascade_tolerance_and_accepts_sub_unit() -> TestResult {
    let guard = TempDirGuard::create_exclusive("powsec-backtest-tol-bound")?;
    let temp_root = &guard.0;
    let cfg_dir = temp_root.join("configuration");
    fs::create_dir_all(&cfg_dir)?;

    let schema_text = read_repo_text("configuration/backtest-policy.schema.json")?;
    for name in [
        "backtest-policy.schema.json",
        "cli-runtime-policy.schema.json",
        "cli-runtime-policy.json",
    ] {
        fs::copy(
            repo_root().join("configuration").join(name),
            cfg_dir.join(name),
        )?;
    }

    let base_policy = read_repo_text("configuration/backtest-policy.json")?;
    let needle = "\"legacy_cascade_conservation_abs_tol\": 1e-4";
    assert!(
        base_policy.contains(needle),
        "missing expected tolerance field in configuration/backtest-policy.json"
    );

    let unit_policy =
        base_policy.replacen(needle, "\"legacy_cascade_conservation_abs_tol\": 1.0", 1);
    let sub_unit_policy = base_policy.replacen(
        needle,
        "\"legacy_cascade_conservation_abs_tol\": 0.999999",
        1,
    );
    fs::write(cfg_dir.join("tol-unit.json"), &unit_policy)?;
    fs::write(cfg_dir.join("tol-sub-unit.json"), &sub_unit_policy)?;

    let err = BacktestPolicy::load_from_repo(temp_root, "configuration/tol-unit.json")
        .err()
        .ok_or_else(|| missing("expected schema rejection for tolerance 1.0"))?
        .to_string();
    assert!(
        err.contains("legacy_cascade_conservation_abs_tol")
            && err.contains("must be strictly below 1"),
        "unexpected tolerance 1.0 error: {err}"
    );

    let mut cli_out = Vec::new();
    let cli_err = run_cli_with_writer(
        &[
            String::from("backtest"),
            String::from("--repo-root"),
            temp_root.to_string_lossy().into_owned(),
            String::from("--backtest-policy"),
            String::from("configuration/tol-unit.json"),
            String::from("--output-dir"),
            temp_root.join("out").to_string_lossy().into_owned(),
        ],
        &mut cli_out,
    )
    .err()
    .ok_or_else(|| missing("expected CLI schema rejection for tolerance 1.0"))?
    .to_string();
    assert!(
        cli_err.contains("legacy_cascade_conservation_abs_tol")
            && cli_err.contains("must be strictly below 1"),
        "unexpected CLI tolerance 1.0 error: {cli_err}"
    );

    let accepted = BacktestPolicy::load_from_repo(temp_root, "configuration/tol-sub-unit.json")?;
    assert!(
        (accepted.scorecard.legacy_cascade_conservation_abs_tol - 0.999_999).abs() <= 1e-12,
        "unexpected decoded tolerance: {}",
        accepted.scorecard.legacy_cascade_conservation_abs_tol
    );

    // Negative check: restoring inclusive `"maximum": 1.0` would accept `tol-unit.json` at load.
    let old_schema = schema_text.replacen(
        "\"legacy_cascade_conservation_abs_tol\": { \"type\": \"number\", \"exclusiveMinimum\": 0.0, \"exclusiveMaximum\": 1.0 }",
        "\"legacy_cascade_conservation_abs_tol\": { \"type\": \"number\", \"exclusiveMinimum\": 0.0, \"maximum\": 1.0 }",
        1,
    );
    assert_ne!(old_schema, schema_text);
    fs::write(cfg_dir.join("backtest-policy.schema.json"), &old_schema)?;
    assert!(BacktestPolicy::load_from_repo(temp_root, "configuration/tol-unit.json").is_ok());
    Ok(())
}
