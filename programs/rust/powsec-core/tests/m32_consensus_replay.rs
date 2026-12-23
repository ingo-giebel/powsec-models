// Contract source: concept/PRIOR-ART-EVALUATION.md
//! Frozen M3.2 historical consensus vectors and re-pinned negative controls.

use std::fs;
use std::path::PathBuf;
use std::sync::atomic::{AtomicUsize, Ordering};

use powsec_core::consensus::{
    Bip54TimewarpPolicy, Bip110DeploymentParams, Bip110DeploymentState, ConsensusError,
    ConsensusReplaySummary, ConsensusReplayVerificationPolicy, PowConsensusParams,
    replay_and_verify_manifest_consensus,
};
use powsec_core::dataset::DatasetVerificationPolicy;
use powsec_core::sha256::sha256_hex;

type TestResult = Result<(), Box<dyn std::error::Error>>;
const FEB: &str = "data/empirical-v1-cutoff-20260217-manifest.json";
const DEC: &str = "data/empirical-m3-eval-20261206-r2-manifest.json";
const EPOCHS: &str = "data/btc-consensus-epochs-2023-20260217.json";
const POOLS: &str = "data/mining-pools-and-bip110-2023-20260217.json";

fn root() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../..")
}

fn policy() -> ConsensusReplayVerificationPolicy {
    ConsensusReplayVerificationPolicy {
        dataset_policy: DatasetVerificationPolicy {
            max_json_depth: 32,
            signaling_share_abs_tol: 1e-6,
        },
        pow_params: PowConsensusParams {
            pow_limit_nbits: 0x1d00ffff,
            target_timespan_seconds: 1_209_600,
            retarget_interval_blocks: 2016,
            min_timespan_divisor: 4,
            max_timespan_multiplier: 4,
            no_retargeting: false,
            bip54_timewarp: Some(Bip54TimewarpPolicy {
                max_period_start_backwarp_seconds: 7200,
                enforce_period_end_monotonicity: true,
            }),
            bip94_boundary_grace_seconds: Some(600),
        },
        bip110_params: Bip110DeploymentParams {
            period_blocks: 2016,
            started_start_height: 927_360,
            lock_in_threshold_blocks: 1109,
            max_activation_height: 965_664,
            active_duration_blocks: 52_416,
            version_top_bits_mask: 0xe000_0000,
            version_top_bits_expected: 0x2000_0000,
            signal_bit: 4,
        },
        difficulty_rel_tol: 1e-15,
        activation_threshold_abs_tol: 1e-6,
    }
}

fn assert_metrics(
    s: &ConsensusReplaySummary,
    counts: (usize, usize, usize, usize),
    state: Bip110DeploymentState,
    valid: bool,
) {
    assert_eq!(
        (
            s.total_epochs,
            s.verified_retarget_transitions,
            s.verified_pow_hashes,
            s.verified_bip110_windows
        ),
        counts
    );
    assert_eq!(s.completed_epochs, counts.0 - 1);
    assert_eq!(s.epochs.len(), counts.0);
    assert_eq!(s.evaluated_bip110_windows.len(), counts.3);
    assert_eq!(s.terminal_bip110_state, Some(state));
    assert_eq!(s.terminal_mainnet_valid_under_bip110, Some(valid));
    assert!(s.max_difficulty_rel_err < 1e-15);
    assert!(s.max_nbits_quantization_rel_err > 7e-6 && s.max_nbits_quantization_rel_err < 8e-6);
    assert_eq!(
        (
            s.bip54_period_start_violations,
            s.bip54_period_end_violations,
            s.bip94_boundary_grace_violations
        ),
        (0, 0, 0)
    );
    assert_eq!(s.epochs[0].epoch_index, 381);
    assert_eq!(s.epochs[0].pow_cpp_timespan_seconds, Some(1_254_676));
    assert_eq!(s.epochs[counts.0 - 1].pow_cpp_timespan_seconds, None);
}

#[test]
fn february_cutoff_replays_only_then_observable_periods() -> TestResult {
    let summary = replay_and_verify_manifest_consensus(&root(), FEB, &policy())?;
    assert_eq!(summary.manifest_id, "empirical-v1-cutoff-20260217");
    assert_eq!(
        summary.manifest_sha256,
        "f0207d84680acd1e7dfba7b410aada4b792554f49fc482cee9db564afe4f469a"
    );
    assert_eq!(summary.cutoff_utc, "2026-02-17T23:59:59Z");
    assert_metrics(
        &summary,
        (84, 83, 251, 4),
        Bip110DeploymentState::Started,
        true,
    );
    assert_eq!(summary.epochs[83].observed_blocks, 1732);
    Ok(())
}

#[test]
fn december_evaluation_retains_invalidity_after_mandatory_period() -> TestResult {
    let summary = replay_and_verify_manifest_consensus(&root(), DEC, &policy())?;
    assert_eq!(summary.manifest_id, "empirical-m3-eval-20261206-r2");
    assert_eq!(
        summary.manifest_sha256,
        "2c26438361dcbc65cfe612e66957e8b02bc302a74ecd5fdbc289117cee0212c7"
    );
    assert_eq!(summary.cutoff_utc, "2026-12-06T23:59:59Z");
    assert_metrics(
        &summary,
        (105, 104, 314, 19),
        Bip110DeploymentState::LockedIn,
        false,
    );
    let windows = &summary.evaluated_bip110_windows;
    assert!(windows[..17].iter().all(
        |w| w.deployment_state == Bip110DeploymentState::Started && w.chain_valid_under_bip110
    ));
    assert_eq!(
        windows[17].deployment_state,
        Bip110DeploymentState::MustSignal
    );
    assert_eq!(windows[17].start_height, 961_632);
    assert!(!windows[17].chain_valid_under_bip110);
    Ok(())
}

// A fresh directory and independent pins ensure negative tests reach semantic checks.
struct Fixture(PathBuf);
impl Drop for Fixture {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.0);
    }
}
impl Fixture {
    fn new() -> std::io::Result<Self> {
        static NEXT: AtomicUsize = AtomicUsize::new(0);
        let path = std::env::temp_dir().canonicalize()?.join(format!(
            "powsec-replay-{}-{}",
            std::process::id(),
            NEXT.fetch_add(1, Ordering::Relaxed)
        ));
        fs::create_dir(&path)?;
        let fixture = Self(path);
        fs::create_dir(fixture.0.join("data"))?;
        for path in [EPOCHS, POOLS] {
            fs::copy(root().join(path), fixture.0.join(path))?;
        }
        fixture.pin()?;
        Ok(fixture)
    }
    fn pin(&self) -> std::io::Result<()> {
        let mut sources = Vec::new();
        for (i, path) in [EPOCHS, POOLS].into_iter().enumerate() {
            let bytes = fs::read(self.0.join(path))?;
            sources.push(format!(r#"{{"source_id":"table-{i}","path":"{path}","primary_source_uri":"https://example.org/","observation_window_start_utc":"2022-12-19T15:12:10Z","observation_window_end_utc":"2026-02-17T23:59:59Z","as_of_utc":"2026-02-17T23:59:59Z","byte_length":{},"sha256":"{}"}}"#,bytes.len(),sha256_hex(&bytes)));
        }
        fs::write(
            self.0.join(FEB),
            format!(
                r#"{{"$schema":"dataset-manifest.schema.json","manifest_version":"0.1.0","manifest_id":"replay-test","dataset_mode":"empirical","cutoff_utc":"2026-02-17T23:59:59Z","description":"Consensus test fixture","sources":[{}]}}"#,
                sources.join(",")
            ),
        )
    }
    fn replace(&self, path: &str, old: &str, new: &str) -> std::io::Result<()> {
        let original = fs::read_to_string(root().join(path))?;
        assert!(original.contains(old));
        fs::write(self.0.join(path), original.replacen(old, new, 1))?;
        self.pin()
    }
    fn replay(&self) -> Result<ConsensusReplaySummary, ConsensusError> {
        replay_and_verify_manifest_consensus(&self.0, FEB, &policy())
    }
}

#[test]
fn repinned_compact_target_must_be_exact_not_merely_permitted() -> TestResult {
    let f = Fixture::new()?;
    f.replace(EPOCHS, "1708417e", "1708417f")?;
    assert!(matches!(
        f.replay(),
        Err(ConsensusError::Mismatch(770112, "retarget"))
    ));
    Ok(())
}
#[test]
fn predecessor_below_target_still_must_match_previous_end() -> TestResult {
    let f = Fixture::new()?;
    f.replace(
        EPOCHS,
        "\"prev_epoch_end_block_hash\": \"00000000000000000001fe51",
        "\"prev_epoch_end_block_hash\": \"00000000000000000000fe51",
    )?;
    assert!(matches!(
        f.replay(),
        Err(ConsensusError::Mismatch(770112, "predecessor link"))
    ));
    Ok(())
}
#[test]
fn repinned_deployment_state_and_cross_table_time_are_checked() -> TestResult {
    let f = Fixture::new()?;
    f.replace(POOLS, "\"STARTED\"", "\"LOCKED_IN\"")?;
    assert!(matches!(
        f.replay(),
        Err(ConsensusError::Mismatch(927360, "BIP-110 window"))
    ));
    f.replace(POOLS, "2025-12-25T03:39:13Z", "2025-12-25T03:39:14Z")?;
    assert!(matches!(
        f.replay(),
        Err(ConsensusError::Mismatch(
            927360,
            "Table 1 / Table 4 alignment"
        ))
    ));
    Ok(())
}
#[test]
fn closed_keys_cutoff_and_durations_are_enforced() -> TestResult {
    let f = Fixture::new()?;
    for (old, new) in [
        ("\"epoch_index\": 381", "\"extra\": 1, \"epoch_index\": 381"),
        ("\"epochs\":", "\"extra\": 1, \"epochs\":"),
        ("1254676", "1254677"),
        ("1255022", "1255021"),
        (
            "\"as_of_utc\": \"2023-01-03T03:49:12Z\"",
            "\"as_of_utc\": \"2027-01-03T03:49:12Z\"",
        ),
        ("\"observed_blocks\": 2016", "\"observed_blocks\": 2015"),
        ("35364065900457.12", "35364065900456.12"),
    ] {
        f.replace(EPOCHS, old, new)?;
        assert!(
            matches!(
                f.replay(),
                Err(ConsensusError::InvalidTable(_) | ConsensusError::Mismatch(_, _))
            ),
            "{old}"
        );
    }
    Ok(())
}
#[test]
fn stale_source_pin_and_unsafe_manifest_fail_closed() -> TestResult {
    let f = Fixture::new()?;
    fs::write(f.0.join(EPOCHS), "{}")?;
    assert!(matches!(f.replay(), Err(ConsensusError::Dataset(_))));
    for path in [
        "data/../manifest.json",
        "/data/manifest.json",
        "data//manifest.json",
        "data/./manifest.json",
        "data/a\\b.json",
        "data/a\nb.json",
        "data/a\rb.json",
        "data/manifest.txt",
        "data/manifest",
        "manifest.json",
    ] {
        assert!(matches!(
            replay_and_verify_manifest_consensus(&f.0, path, &policy()),
            Err(ConsensusError::UnsafePath(_))
        ));
    }
    assert!(matches!(
        replay_and_verify_manifest_consensus(
            &root(),
            "data/synthetic-baseline-manifest.json",
            &policy()
        ),
        Err(ConsensusError::InvalidTable("expected empirical manifest"))
    ));
    Ok(())
}
#[cfg(unix)]
#[test]
fn symlinked_root_directory_manifest_and_source_are_rejected() -> TestResult {
    use std::os::unix::fs::symlink;
    let f = Fixture::new()?;
    let alias = f.0.join("alias");
    symlink(&f.0, &alias)?;
    assert!(matches!(
        replay_and_verify_manifest_consensus(&alias, FEB, &policy()),
        Err(ConsensusError::UnsafePath(_))
    ));
    symlink(f.0.join(FEB), f.0.join("data/link.json"))?;
    assert!(matches!(
        replay_and_verify_manifest_consensus(&f.0, "data/link.json", &policy()),
        Err(ConsensusError::UnsafePath(_))
    ));
    fs::rename(f.0.join(EPOCHS), f.0.join("original.json"))?;
    symlink(f.0.join("original.json"), f.0.join(EPOCHS))?;
    assert!(matches!(f.replay(), Err(ConsensusError::UnsafePath(_))));
    fs::rename(f.0.join("data"), f.0.join("tables"))?;
    symlink(f.0.join("tables"), f.0.join("data"))?;
    assert!(matches!(f.replay(), Err(ConsensusError::UnsafePath(_))));
    Ok(())
}
