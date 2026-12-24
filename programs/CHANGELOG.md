---
title: "PoW Security Models programs changelog"
document_type: "changelog"
status: "current"
version: "0.6.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-24"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models programs changelog

This changelog records intentional changes to the programs directory of PoW Security Models and their consequences.

## CHG-20261224-001

```yaml
id: "CHG-20261224-001"
date: "2026-12-24"
author: "Ingo Giebel"
category: "docs"
scope:
  - "programs"
breaking: false
```

`README.md` names the daily forecasts next to the figures.

## CHG-20261223-001

```yaml
id: "CHG-20261223-001"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "programs"
breaking: false
```

Registers the Python publication helper alongside Rust and shell.

## CHG-20261222-002

```yaml
id: "CHG-20261222-002"
date: "2026-12-22"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Adds targeted daily-series boundary, DST/EST equity-close, and nullable RFC-3339 timestamp tests and removes an algebraically unreachable duplicate same-date NY-close vs. `23:59:59Z` comparison in `powsec-core::dataset_series` (`342/342` `dataset-series` `--changed-since v2.0.0` mutants verified with `0` missed and `0` timeouts).

## CHG-20261222-001

```yaml
id: "CHG-20261222-001"
date: "2026-12-22"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust"
  - "programs/shell/check-deep.sh"
breaking: false
```

Hardens Gate `M3.4` loop liveness bounds, error-variant diagnostic coverage, and boundary tests across `powsec-core` and `powsec-cli`, and updates `programs/shell/check-deep.sh` so empty `cargo mutants --list --json` stdout on zero-function module diffs parses cleanly as an empty mutant catalog.

## CHG-20261221-001

```yaml
id: "CHG-20261221-001"
date: "2026-12-21"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-core/tests/m34_backtest_properties.rs"
  - "programs/rust/powsec-cli/tests/cli_integration.rs"
breaking: false
```

Adds the Gate `M3.4` property-based invariant suite (`tests/m34_backtest_properties.rs`) covering forecast scoring, dependence-aware inference and Spearman rank agreement, conditioned Stage 0 jump posteriors and intra-step minima, consensus compact `nBits` round-trips and retarget clamping, exact 5-player Shapley ablation, and early-warning binary classification bounds, and tightens `powsec-cli backtest` cross-thread integration checks to verify exact 12-file artifact inventory and SHA-256 parity across worker counts.

## CHG-20261205-001

```yaml
id: "CHG-20261205-001"
date: "2026-12-05"
author: "Ingo Giebel"
category: "structure"
scope:
  - "programs/"
breaking: false
```

Project Scaffolder created the programs directory of PoW Security Models from template revision 0.5.4 of standard set 2.0.1.
