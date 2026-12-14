//! Binary entry point for `powsec-cli` (`PSM-REQ-001`, `PSM-REQ-002`, `PSM-REQ-008`).

use std::env;
use std::io::{self, Write};
use std::process::ExitCode;

use powsec_cli::{CliError, run_cli_with_writer};

fn main() -> ExitCode {
    let mut raw_os = env::args_os();
    let _program = raw_os.next();
    let mut args = Vec::new();
    for os_arg in raw_os {
        match os_arg.into_string() {
            Ok(s) => args.push(s),
            Err(_) => {
                let _ = writeln!(
                    io::stderr(),
                    "CLI usage error: non-UTF-8 command-line argument is unsupported"
                );
                return ExitCode::from(2);
            }
        }
    }

    let stdout = io::stdout();
    match run_cli_with_writer(&args, stdout.lock()) {
        Ok(()) => ExitCode::SUCCESS,
        Err(err) => {
            let code = match &err {
                CliError::Usage { .. } => 2,
                _ => 1,
            };
            let _ = writeln!(io::stderr(), "{err}");
            ExitCode::from(code)
        }
    }
}
