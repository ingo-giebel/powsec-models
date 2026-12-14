//! Build script capturing the Cargo compiler target triple for `PSM-REQ-008` provenance receipts.

use std::env;

fn main() -> Result<(), env::VarError> {
    println!("cargo:rerun-if-env-changed=TARGET");
    let target = env::var("TARGET")?;
    println!("cargo:rustc-env=POWSEC_TARGET_TRIPLE={target}");
    Ok(())
}
