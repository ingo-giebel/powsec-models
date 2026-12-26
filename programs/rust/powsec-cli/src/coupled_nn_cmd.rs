//! Explicit input paths and stdout-only receipt; no output/input aliasing.
use crate::{CliCommand, CliError, next_flag_value, split_flag_tokens};
use std::{
    collections::BTreeSet,
    path::{Path, PathBuf},
};

pub(crate) fn parse(raw: &[String]) -> Result<CliCommand, CliError> {
    let tokens = split_flag_tokens(raw);
    let mut iter = tokens.iter();
    let mut seen = BTreeSet::new();
    let (mut config, mut panel) = (None, None);
    while let Some(tok) = iter.next() {
        let path = match tok.as_str() {
            "--help" | "-h" => return Ok(CliCommand::Help),
            "--config" => &mut config,
            "--panel" => &mut panel,
            _ => {
                return Err(CliError::Usage {
                    detail: format!("unknown coupled-nn option {tok}"),
                });
            }
        };
        *path = Some(PathBuf::from(next_flag_value(&mut iter, tok, &mut seen)?));
    }
    match (config, panel) {
        (Some(config), Some(panel)) => Ok(CliCommand::CoupledNn { config, panel }),
        _ => Err(CliError::Usage {
            detail: "coupled-nn requires --config and --panel".into(),
        }),
    }
}
pub(crate) fn execute(config: &Path, panel: &Path) -> Result<Option<String>, CliError> {
    let read = |path: &Path| {
        std::fs::read_to_string(path).map_err(|e| CliError::Backtest {
            detail: format!("{}: {e}", path.display()),
        })
    };
    powsec_core::coupled_nn::run(&read(config)?, &read(panel)?)
        .map(Some)
        .map_err(|detail| CliError::Backtest { detail })
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::{execute_cli_command, parse_cli_args};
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
        ] {
            assert!(parse(args).is_err());
        }
        assert_eq!(parse(&["coupled-nn", "-h"]).unwrap(), CliCommand::Help);
        let cmd = parse(&["coupled-nn", "--config", config, "--panel", panel]).unwrap();
        let out = execute_cli_command(&cmd).unwrap().unwrap();
        assert!(out.contains("\"sessions\":4"));
        assert!(out.contains("dataset_manifest_sha256"));
        assert!(execute(Path::new("missing"), Path::new(panel)).is_err());
        assert!(execute(Path::new(panel), Path::new(config)).is_err());
    }
}
