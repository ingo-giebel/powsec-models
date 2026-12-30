//! Explicit input paths and stdout-only receipt; optional read-only
//! `--architecture-snapshot <PATH>` export with no output/input aliasing.
use crate::{CliCommand, CliError, next_flag_value, split_flag_tokens};
use std::{
    cell::RefCell,
    collections::BTreeSet,
    path::{Path, PathBuf},
};

thread_local! {
    static ARCHITECTURE_SNAPSHOT_PATH: RefCell<Option<PathBuf>> = const { RefCell::new(None) };
}

fn paths_alias(a: &Path, b: &Path) -> bool {
    if a == b {
        return true;
    }
    match (std::fs::canonicalize(a), std::fs::canonicalize(b)) {
        (Ok(ca), Ok(cb)) => ca == cb,
        _ => false,
    }
}

pub(crate) fn parse(raw: &[String]) -> Result<CliCommand, CliError> {
    ARCHITECTURE_SNAPSHOT_PATH.with(|slot| *slot.borrow_mut() = None);
    let tokens = split_flag_tokens(raw);
    let mut iter = tokens.iter();
    let mut seen = BTreeSet::new();
    let (mut config, mut panel, mut snapshot) = (None, None, None);
    while let Some(tok) = iter.next() {
        let path = match tok.as_str() {
            "--help" | "-h" => return Ok(CliCommand::Help),
            "--config" => &mut config,
            "--panel" => &mut panel,
            "--architecture-snapshot" => &mut snapshot,
            _ => {
                return Err(CliError::Usage {
                    detail: format!("unknown coupled-nn option {tok}"),
                });
            }
        };
        *path = Some(PathBuf::from(next_flag_value(&mut iter, tok, &mut seen)?));
    }
    match (config, panel) {
        (Some(config), Some(panel)) => {
            if let Some(ref snap) = snapshot
                && (paths_alias(snap, &config) || paths_alias(snap, &panel))
            {
                return Err(CliError::Usage {
                    detail: "coupled-nn --architecture-snapshot must not alias --config or --panel"
                        .into(),
                });
            }
            ARCHITECTURE_SNAPSHOT_PATH.with(|slot| *slot.borrow_mut() = snapshot);
            Ok(CliCommand::CoupledNn { config, panel })
        }
        _ => Err(CliError::Usage {
            detail: "coupled-nn requires --config and --panel".into(),
        }),
    }
}

pub(crate) fn execute(config: &Path, panel: &Path) -> Result<Option<String>, CliError> {
    let snapshot_path = ARCHITECTURE_SNAPSHOT_PATH.with(|slot| slot.borrow_mut().take());
    let read = |path: &Path| {
        std::fs::read_to_string(path).map_err(|e| CliError::Backtest {
            detail: format!("{}: {e}", path.display()),
        })
    };
    let config_raw = read(config)?;
    let panel_raw = read(panel)?;
    if let Some(dest) = snapshot_path {
        if paths_alias(&dest, config) || paths_alias(&dest, panel) {
            return Err(CliError::Usage {
                detail: "coupled-nn --architecture-snapshot must not alias --config or --panel"
                    .into(),
            });
        }
        let (receipt, snapshot_json) =
            powsec_core::coupled_nn::run_with_architecture_snapshot(&config_raw, &panel_raw)
                .map_err(|detail| CliError::Backtest { detail })?;
        if let Some(parent) = dest.parent().filter(|p| !p.as_os_str().is_empty()) {
            std::fs::create_dir_all(parent).map_err(|e| CliError::OutputIo {
                destination: dest.display().to_string(),
                detail: e.to_string(),
            })?;
        }
        std::fs::write(&dest, snapshot_json).map_err(|e| CliError::OutputIo {
            destination: dest.display().to_string(),
            detail: e.to_string(),
        })?;
        Ok(Some(receipt))
    } else {
        powsec_core::coupled_nn::run(&config_raw, &panel_raw)
            .map(Some)
            .map_err(|detail| CliError::Backtest { detail })
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::{execute_cli_command, parse_cli_args};
    use powsec_core::wire_json::parse_wire_json;

    #[test]
    fn cli_fixture_receipt_and_usage_errors() {
        let config = concat!(
            env!("CARGO_MANIFEST_DIR"),
            "/../../../configuration/fixtures/coupled-nn-small.json"
        );
        let panel = concat!(
            env!("CARGO_MANIFEST_DIR"),
            "/../../../configuration/fixtures/coupled-nn.csv"
        );
        let parse =
            |args: &[&str]| parse_cli_args(&args.iter().map(|s| s.to_string()).collect::<Vec<_>>());
        for args in [
            &["coupled-nn"][..],
            &["coupled-nn", "--oops"],
            &["coupled-nn", "--config"],
            &["coupled-nn", "--config=a", "--config=b"],
            &[
                "coupled-nn",
                "--config",
                config,
                "--panel",
                panel,
                "--architecture-snapshot",
            ],
            &[
                "coupled-nn",
                "--config",
                config,
                "--panel",
                panel,
                "--architecture-snapshot=a",
                "--architecture-snapshot=b",
            ],
            &[
                "coupled-nn",
                "--config",
                config,
                "--panel",
                panel,
                "--architecture-snapshot",
                config,
            ],
            &[
                "coupled-nn",
                "--config",
                config,
                "--panel",
                panel,
                "--architecture-snapshot",
                panel,
            ],
        ] {
            assert!(parse(args).is_err(), "expected error for {args:?}");
        }
        assert_eq!(parse(&["coupled-nn", "-h"]).unwrap(), CliCommand::Help);
        let cmd = parse(&["coupled-nn", "--config", config, "--panel", panel]).unwrap();
        let baseline_out = execute_cli_command(&cmd).unwrap().unwrap();
        assert!(baseline_out.contains("\"sessions\":4"));
        assert!(baseline_out.contains("dataset_manifest_sha256"));
        assert!(execute(Path::new("missing"), Path::new(panel)).is_err());
        assert!(execute(Path::new(panel), Path::new(config)).is_err());

        // Verify optional read-only `--architecture-snapshot` writes deterministic JSON
        // while keeping stdout receipt byte-for-byte identical.
        let mut snap_path = std::env::temp_dir();
        snap_path.push(format!(
            "powsec-coupled-nn-snap-{}.json",
            std::process::id()
        ));
        let _ = std::fs::remove_file(&snap_path);
        let snap_str = snap_path.to_str().unwrap();
        let cmd_with_snap = parse(&[
            "coupled-nn",
            "--config",
            config,
            "--panel",
            panel,
            "--architecture-snapshot",
            snap_str,
        ])
        .unwrap();
        let snap_receipt = execute_cli_command(&cmd_with_snap).unwrap().unwrap();
        assert_eq!(snap_receipt, baseline_out);
        let snap_raw = std::fs::read_to_string(&snap_path).unwrap();
        let snap_val = parse_wire_json(&snap_raw, 32).unwrap();
        let snap_obj = snap_val.as_object().unwrap();
        assert_eq!(
            snap_obj["snapshot_schema_version"].as_str().unwrap(),
            "1.0.0"
        );
        assert!(snap_obj.contains_key("initial"));
        assert!(snap_obj.contains_key("trained_pre_test"));
        assert!(snap_obj.contains_key("post_test_online"));
        std::fs::remove_file(&snap_path).unwrap();

        // Subsequent parse without `--architecture-snapshot` must NOT re-create the snapshot file.
        let cmd_plain = parse(&["coupled-nn", "--config", config, "--panel", panel]).unwrap();
        let plain_out = execute_cli_command(&cmd_plain).unwrap().unwrap();
        assert_eq!(plain_out, baseline_out);
        assert!(!snap_path.exists());
    }

    #[test]
    fn a_snapshot_cannot_replace_an_input_under_another_spelling_and_creates_its_folder() {
        let fixtures = concat!(
            env!("CARGO_MANIFEST_DIR"),
            "/../../../configuration/fixtures"
        );
        let config = format!("{fixtures}/coupled-nn-small.json");
        let panel = format!("{fixtures}/coupled-nn.csv");
        let args = |snapshot: &str| {
            [
                "coupled-nn",
                "--config",
                &config,
                "--panel",
                &panel,
                "--architecture-snapshot",
                snapshot,
            ]
            .map(str::to_owned)
        };
        for alias in ["coupled-nn-small.json", "coupled-nn.csv"] {
            assert!(parse_cli_args(&args(&format!("{fixtures}/../fixtures/{alias}"))).is_err());
        }

        let folder = std::env::temp_dir().join(format!("powsec-snap-{}", std::process::id()));
        let _ = std::fs::remove_dir_all(&folder);
        let snapshot = folder.join("new/snapshot.json");
        let cmd = parse_cli_args(&args(snapshot.to_str().unwrap())).unwrap();
        let first = execute_cli_command(&cmd).unwrap().unwrap();
        assert!(snapshot.is_file());

        // Overwriting an existing non-input snapshot file succeeds cleanly.
        std::fs::write(&snapshot, "stale").unwrap();
        let cmd_overwrite = parse_cli_args(&args(snapshot.to_str().unwrap())).unwrap();
        let second = execute_cli_command(&cmd_overwrite).unwrap().unwrap();
        assert_eq!(second, first);
        assert_ne!(std::fs::read_to_string(&snapshot).unwrap(), "stale");

        // Exercise execute()'s defensive paths_alias guard directly on isolated copies
        // so neither --config nor --panel can be aliased even if parse() were bypassed.
        let sub = folder.join("sub");
        std::fs::create_dir_all(&sub).unwrap();
        let tmp_cfg = folder.join("cfg.json");
        let tmp_panel = folder.join("panel.csv");
        std::fs::copy(&config, &tmp_cfg).unwrap();
        std::fs::copy(&panel, &tmp_panel).unwrap();
        for aliased_target in [
            sub.join("../cfg.json"),
            sub.join("../panel.csv"),
            tmp_cfg.clone(),
            tmp_panel.clone(),
        ] {
            ARCHITECTURE_SNAPSHOT_PATH.with(|slot| *slot.borrow_mut() = Some(aliased_target));
            assert!(matches!(
                execute(&tmp_cfg, &tmp_panel),
                Err(CliError::Usage { .. })
            ));
        }

        std::fs::remove_dir_all(&folder).unwrap();
    }
}
