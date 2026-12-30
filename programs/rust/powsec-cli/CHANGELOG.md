---
title: "powsec-cli changelog"
document_type: "changelog"
status: "current"
version: "0.19.4"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-30"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# powsec-cli changelog

This changelog records intentional changes in `programs/rust/powsec-cli` and their consequences.

## CHG-20261230-001

```yaml
id: "CHG-20261230-001"
date: "2026-12-30"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-cli/src/coupled_nn_cmd.rs"
breaking: false
```

Tests snapshot path aliases at parse and execution time for both inputs, parent creation, and replacement of a non-input snapshot.

## CHG-20261229-003

```yaml
id: "CHG-20261229-003"
date: "2026-12-29"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-cli/tests/release_seal_gate.rs"
breaking: false
```

Prints `SKIPPED release tag annotation and tagged version: refs/tags/v<version> is absent` to `stderr` when a final workspace version has no `refs/tags/v<version>` tag reference yet (whereas a same-name lightweight tag still fails annotation verification), and adds regression tests covering absent and misnamed tags (`v2.2`, `2.2.0`) as well as strict `< 1.0` `legacy_cascade_conservation_abs_tol` schema validation.

## CHG-20261229-002

```yaml
id: "CHG-20261229-002"
date: "2026-12-29"
author: "Ingo Giebel"
category: "docs"
scope:
  - "programs/rust/powsec-cli/src/backtest.rs"
  - "programs/rust/powsec-cli/tests/cli_integration.rs"
breaking: false
```

Updates two comments in `src/backtest.rs` and `tests/cli_integration.rs` from `12-file bundle` to `13-file bundle` (`11` sealed artifacts, `engine-ablation-coalitions.csv`, and `backtest-manifest.json`).

## CHG-20261229-001

```yaml
id: "CHG-20261229-001"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust/powsec-cli/tests/cli_integration.rs"
  - "programs/rust/powsec-cli/tests/release_seal_gate.rs"
breaking: false
```

Tests the retarget interval and lock-in threshold schema bounds. Checks the active paper README and release PDF against the three report seals and manifest digest, removes the obsolete TeX exception and verifies tag annotation and tagged workspace version. Adds negative cases for stale texts and incorrect tags and reports skipped comparisons.

## CHG-20261228-002

```yaml
id: "CHG-20261228-002"
date: "2026-12-28"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust/powsec-cli/src/backtest.rs"
  - "programs/rust/powsec-cli/src/backtest_svg.rs"
  - "programs/rust/powsec-cli/tests/cli_integration.rs"
  - "programs/rust/powsec-cli/tests/release_seal_gate.rs"
breaking: false
```

Exports the coalition comparison, corrects the scorecard rendering and tests the pre-tag and tagged release checks against the appropriate checkout, paths and versioned seals.

## CHG-20261228-001

```yaml
id: "CHG-20261228-001"
date: "2026-12-28"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust/powsec-cli/tests/release_seal_gate.rs"
breaking: false
```

Enforces strict `zenodo_version == crate_version` parity (`2.2.0-alpha.1` targeting `v2.2.0`), exact 16-keyword parity between `paper/paper.qmd` and `paper/.zenodo.json`, cited repository-path verification against the `isSupplementedBy` release tag (requiring `refs/tags/v2.2.0` once `-alpha` is dropped and rejecting `v2.1.0` metadata/tag mismatches in `negative_present_v210_metadata_and_tag_fail_release_gate`), and strict `paper.tex` `a2d01af3656e` seal parity after rebuilding `paper.tex`.

## CHG-20261227-001

```yaml
id: "CHG-20261227-001"
date: "2026-12-27"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust/powsec-cli/src/backtest.rs"
  - "programs/rust/powsec-cli/tests/release_seal_gate.rs"
  - "programs/rust/powsec-cli/tests/cli_integration.rs"
breaking: false
```

Adds the `coalitions` array and `steps_per_path` to `engine-ablation-shapley.json` and `render_engine_ablation_coalitions_csv_from_json` for the deterministic `32`-row coalition table; moves the release-seal gate to the remediated `engine_ablation_sha256` seal `a2d01af3656e` and the regenerated `engine-ablation-shapley.csv` while `table3-scorecard.csv`, `early-warning-indicators.csv`, `hindcast-daily-summary.csv`, and `fig1-hindcast-trajectories.svg` stay pinned to their `v2.1.0` digests; and verifies the committed `engine-ablation-coalitions.csv`, mean daily fee revenue below `1,257.7 BTC` in every coalition, and that every ticker named by `PSM-REQ-005` and the backtest policy exists in the pinned miner filings.

## CHG-20261225-002

```yaml
id: "CHG-20261225-002"
date: "2026-12-25"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-cli/src/backtest.rs"
  - "programs/rust/powsec-cli/tests/release_seal_gate.rs"
breaking: false
```

Adds `headline_summary.terminal_median_etf_aum_btc` to the backtest manifest and tests fixture acceptance, rejection and replay across worker counts.

## CHG-20261225-001

```yaml
id: "CHG-20261225-001"
date: "2026-12-25"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/Cargo.toml"
  - "programs/rust/powsec-cli/tests/release_seal_gate.rs"
breaking: false
```

Inherits workspace version `2.2.0-alpha.1`, pins `release_seal_gate.rs` to the frozen `v2.1.0` paper report seals and committed figure digests while verifying fresh version-independent CSV/SVG replay invariance across `2.2.0-alpha.1`, and adds verification of the `backtest-manifest.json` prefix (`d93d43a90491`) printed in `paper/README.md` (`OI-20261223-01` Actions 4 and 5).

## CHG-20261223-001

```yaml
id: "CHG-20261223-001"
date: "2026-12-23"
author: "Ingo Giebel"
category: "release"
scope:
  - "programs/rust/Cargo.toml"
  - "programs/rust/powsec-cli/README.md"
  - "programs/rust/powsec-cli/tests/release_seal_gate.rs"
breaking: false
```

Inherits workspace package version `2.1.0` from `programs/rust/Cargo.toml` so `powsec-cli backtest` manifests, JSON reports, and SVG provenance footers seal `crate_version = "2.1.0"`. Adds the `release_seal_gate` integration suite, which asserts that the crate version equals the workspace version, both `Cargo.lock` package versions, the mutation-policy `target_release_tag` and the manuscript Zenodo version; that the report-seal prefixes printed in `paper/paper.qmd`, `paper/paper.tex` and `paper/figures/fig2`--`fig4.svg` equal a fresh canonical replay on the reference target (with committed figures byte-identical to that replay); and that Figure 1 draws a median band for active hashrate only and binds Panels C and D to their single point-estimate inputs.

## CHG-20261222-006

```yaml
id: "CHG-20261222-006"
date: "2026-12-22"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-cli/src/backtest.rs"
  - "programs/rust/powsec-cli/src/backtest_policy.rs"
  - "programs/rust/powsec-cli/src/backtest_svg.rs"
  - "programs/rust/powsec-cli/src/lib.rs"
breaking: false
```

Expands `powsec-cli` unit-test coverage across atomic bundle publication and verification failure modes, CSV/JSON serialization helpers, `BacktestPolicy` validation thresholds, CLI argument parsing boundaries, and deterministic vector SVG coordinate and range calculations.

## CHG-20261222-005

```yaml
id: "CHG-20261222-005"
date: "2026-12-22"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-cli/src/backtest.rs"
  - "programs/rust/powsec-cli/src/backtest_policy.rs"
breaking: false
```

Adds unit-test verification across `BacktestPolicy` domain boundary rejections, staging cleanup versus disarm guards, and JSON serialization of optional score, confidence-interval, filing-contrast, and mark-status payloads.

## CHG-20261222-004

```yaml
id: "CHG-20261222-004"
date: "2026-12-22"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-cli/tests/cli_integration.rs"
breaking: false
```

Expands `cli_integration` verification across `BacktestPolicy` execution projections, loader file attribution, relative-path suffix/segment grammar, and output destination preflight guards.

## CHG-20261222-003

```yaml
id: "CHG-20261222-003"
date: "2026-12-22"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-cli/tests/cli_integration.rs"
breaking: false
```

Expands `cli_integration` boundary tests across CLI flag syntax, single-field `backtest-policy.json` schema limits, confidence-interval parameter independence, bundle size-versus-digest pin verification, and SVG palette/geometry validation.

## CHG-20261222-002

```yaml
id: "CHG-20261222-002"
date: "2026-12-22"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-cli/src/backtest.rs"
  - "programs/rust/powsec-cli/src/backtest_policy.rs"
  - "programs/rust/powsec-cli/src/backtest_svg.rs"
breaking: false
```

Adds boundary unit tests across backtest path/calendar helpers, policy numeric and grammar validators, and SVG coordinate, tick-anchor, and bar-baseline helpers without altering CLI outputs.

## CHG-20261222-001

```yaml
id: "CHG-20261222-001"
date: "2026-12-22"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust/powsec-cli/src/backtest.rs"
  - "programs/rust/powsec-cli/src/lib.rs"
breaking: false
```

Replaces manual Unicode canonical-mark index loops with bounded slice splits and adds distinct `CliError` variant diagnostic assertions while preserving bit-identical `powsec-cli backtest` JSON, CSV, and SVG outputs.

## CHG-20261221-002

```yaml
id: "CHG-20261221-002"
date: "2026-12-21"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-cli/tests/cli_integration.rs"
breaking: false
```

Tightens `backtest_emits_bit_identical_artifacts_across_threads_and_valid_json_csv_svg` in `tests/cli_integration.rs` to assert exact 12-file output directory inventories (no stray files) and matching SHA-256 digests across `--threads 1` and `--threads 2` for every emitted `powsec-cli backtest` artifact.

## CHG-20261221-001

```yaml
id: "CHG-20261221-001"
date: "2026-12-21"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-cli/README.md"
  - "programs/rust/powsec-cli/src/lib.rs"
  - "programs/rust/powsec-cli/src/backtest_policy.rs"
  - "programs/rust/powsec-cli/src/backtest.rs"
  - "programs/rust/powsec-cli/src/backtest_svg.rs"
  - "programs/rust/powsec-cli/tests/cli_integration.rs"
breaking: false
```

Implements Gate `M3.4` Track A2 `powsec-cli backtest` subcommand backed by zero-magic-number `configuration/backtest-policy.json` (`backtest-policy.schema.json` `0.1.0`), running Regime 2 conditioned hindcast, Table 3 12-row scorecard, matched-stream 32-coalition Engine 1–5 Shapley/LOO/pairwise ablation, and 3-pillar early-warning evaluation, verifying every report seal, and atomically emitting deterministic SHA-256-sealed JSON, RFC-4180 CSV, and Okabe-Ito vector SVG comparison artifacts plus `backtest-manifest.json` (`PSM-REQ-001`, `PSM-REQ-002`, `PSM-REQ-008`).

## CHG-20261215-003

```yaml
id: "CHG-20261215-003"
date: "2026-12-15"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-cli/tests/cli_integration.rs"
breaking: false
```

Expands the uncapped 4,320-step baseline CLI integration regression to 64 Monte Carlo trajectories and 1,024 Sobol inner trajectories, asserting nonzero ensemble corporate-equity wipeout counts and verifying that baseline path 3 latches to wiped-out corporate equity while path 0 remains solvent.

## CHG-20261215-002

```yaml
id: "CHG-20261215-002"
date: "2026-12-15"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-cli/tests/cli_integration.rs"
breaking: false
```

Runs the baseline `simulate` and `sobol` binaries for all 4,320 steps without a horizon override. Verifies successful conservation audits, policy provenance, trajectory counts and corporate equity wipeout diagnostics, including completion of Monte Carlo path 3.

## CHG-20261215-001

```yaml
id: "CHG-20261215-001"
date: "2026-12-15"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust/powsec-cli/src/lib.rs"
  - "programs/rust/powsec-cli/tests/cli_integration.rs"
breaking: false
```

Propagates the governing 64-character SHA-256 runtime-policy digest (`policy_sha256`) into `RunProvenance` across `validate`, `simulate`, and `sobol` JSON receipts (`PSM-REQ-008`) and verifies multi-thread receipt provenance parity in `tests/cli_integration.rs`.

## CHG-20261214-002

```yaml
id: "CHG-20261214-002"
date: "2026-12-14"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-cli/src/lib.rs"
breaking: false
```

Refactors CLI option parsing onto unconditional slice-iterator consumption and adds inclusive schema-maximum, single-clause slug-syntax, and nested output-directory unit tests, achieving `0` missed and `0` timed-out mutants across `powsec-cli` in `check-deep.sh`.

## CHG-20261214-001

```yaml
id: "CHG-20261214-001"
date: "2026-12-14"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-cli/Cargo.toml"
  - "programs/rust/powsec-cli/README.md"
  - "programs/rust/powsec-cli/src/lib.rs"
  - "programs/rust/powsec-cli/src/main.rs"
  - "programs/rust/powsec-cli/tests/cli_integration.rs"
breaking: false
```

Delivers `powsec-cli` for Milestone `M2` Gate `M2.4` (`PSM-REQ-001`, `PSM-REQ-002`, `PSM-REQ-008`), providing `validate`, `simulate`, and `sobol` subcommands backed by `configuration/cli-runtime-policy.json` (`cli-runtime-policy.schema.json` `0.1.0`) and emitting SHA-256 provenance-hashed RFC 8259 JSON receipts.
