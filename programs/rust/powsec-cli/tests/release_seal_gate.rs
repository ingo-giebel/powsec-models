// Contract source: concept/CONCEPT.md
//! Release-seal gate for the v2.1.0 publication bundle (PSM-REQ-008 provenance).
//!
//! The crate version hashed into every 'powsec-cli backtest' report seal must equal the
//! workspace version, both Cargo.lock package versions, the mutation-policy release
//! target and the manuscript's Zenodo version. The report-seal prefixes printed in
//! paper/paper.qmd, paper/paper.tex and paper/figures/fig2..fig4.svg must equal a fresh
//! canonical replay on the reference target. A third test binds the Figure 1 panel
//! semantics to the renderer inputs: a median plus q05..q95 band for active hashrate only,
//! a median for closing difficulty, and single point estimates (not pathwise medians) for
//! equilibrium hashprice and fee revenue per block.

use std::collections::BTreeMap;
use std::fs;
use std::path::{Path, PathBuf};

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

/// (manifest seal key, report artifact, figure whose footer embeds the seal).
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

#[test]
fn release_version_is_uniform_across_workspace_lock_policy_and_zenodo() -> TestResult {
    let crate_version = env!("CARGO_PKG_VERSION");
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
        crate_version,
        "mutation-policy target_release_tag must match the crate version"
    );
    let zenodo = read_repo_text("paper/.zenodo.json")?;
    assert_eq!(
        top_level_json_string(&zenodo, "version")?.as_str(),
        crate_version,
        "paper/.zenodo.json version must match the crate version"
    );
    Ok(())
}

#[test]
fn printed_report_seals_match_fresh_backtest_on_reference_target() -> TestResult {
    let guard = TempDirGuard::create_exclusive("powsec-release-seal-gate")?;
    let qmd = read_repo_text("paper/paper.qmd")?;
    let tex = read_repo_text("paper/paper.tex")?;
    let (out_dir, manifest) = run_canonical_backtest(&guard)?;
    let provenance = manifest
        .get("run_provenance")
        .ok_or_else(|| missing("run_provenance"))?
        .as_object()?;
    assert_eq!(
        string_member(provenance, "crate_version")?,
        env!("CARGO_PKG_VERSION"),
        "manifest crate_version must equal the crate version"
    );
    let seals = manifest
        .get("report_seals")
        .ok_or_else(|| missing("report_seals"))?
        .as_object()?;
    let target_triple = string_member(provenance, "target_triple")?;
    let on_reference_target = target_triple == reference_target(&qmd)?;
    if !on_reference_target {
        // Seals hash target_triple, so only the reference target can reproduce the
        // printed prefixes; other targets still verify the version and digest shape.
        eprintln!(
            "release-seal gate: target {target_triple} is not the reference target; \
             printed-seal equality is not checked"
        );
    }

    let mut prefixes = Vec::new();
    for (seal_key, artifact, figure) in SEAL_ARTIFACTS {
        let fresh_seal = string_member(seals, seal_key)?;
        assert!(
            fresh_seal.len() == 64 && is_lower_hex(fresh_seal),
            "{seal_key} must be a 64-character lower-hex digest"
        );
        let prefix = &fresh_seal[..12];
        prefixes.push(prefix);
        let qmd_bound = seals_bound_to_artifact(&qmd, artifact, TICK, TICK);
        let tex_bound = seals_bound_to_artifact(&tex, artifact, TEX_TT_OPEN, TEX_TT_CLOSE);
        assert!(
            !qmd_bound.is_empty() && !tex_bound.is_empty(),
            "{artifact} must have its seal printed next to it in paper.qmd and paper.tex"
        );
        let figure_svg = fs::read_to_string(fig_path(figure))?;
        if on_reference_target {
            assert!(
                qmd_bound.iter().all(|token| *token == prefix),
                "seals next to {artifact} in paper.qmd must equal the fresh replay {prefix}: {qmd_bound:?}"
            );
            assert!(
                tex_bound.iter().all(|token| *token == prefix),
                "seals next to {artifact} in paper.tex must equal the fresh replay {prefix}: {tex_bound:?}"
            );
            assert!(
                figure_svg.contains(prefix),
                "{figure} must embed the fresh {seal_key} prefix"
            );
        }
    }
    prefixes.sort_unstable();
    prefixes.dedup();
    assert_eq!(
        prefixes.len(),
        3,
        "the three report seals must be pairwise distinct"
    );
    if on_reference_target {
        for (text, surface, open, close) in [
            (&qmd, "paper.qmd", TICK, TICK),
            (&tex, "paper.tex", TEX_TT_OPEN, TEX_TT_CLOSE),
        ] {
            for token in seals_in_seal_role(text, open, close) {
                assert!(
                    prefixes.contains(&token),
                    "{surface} prints stale seal {token}"
                );
            }
        }
        for (seal_key, _, figure) in SEAL_ARTIFACTS {
            let own = &string_member(seals, seal_key)?[..12];
            let figure_svg = fs::read_to_string(fig_path(figure))?;
            for (other_key, _, other_figure) in SEAL_ARTIFACTS {
                let other = &string_member(seals, other_key)?[..12];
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
        for prefix in &prefixes {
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
            let replayed = fs::read(out_dir.join(figure))?;
            let committed = fs::read(fig_path(figure))?;
            assert_eq!(
                sha256_hex(&replayed),
                sha256_hex(&committed),
                "committed {figure} must be byte-identical to the fresh replay"
            );
            let digest = sha256_hex(&replayed);
            assert!(
                figures_readme.contains(&digest),
                "paper/figures/README.md must print the digest of {figure}"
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
