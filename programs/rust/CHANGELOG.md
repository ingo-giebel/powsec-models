---
title: "PoW Security Models Rust root changelog"
document_type: "changelog"
status: "current"
version: "0.51.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-31"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models Rust root changelog

This changelog records intentional changes in `programs/rust` and their consequences.

## CHG-20261231-003

```yaml
id: "CHG-20261231-003"
date: "2026-12-31"
author: "Ingo Giebel"
category: "release"
scope:
  - "programs/rust/Cargo.toml"
  - "programs/rust/Cargo.lock"
breaking: false
```

Sets the workspace to the `2.2.0` release candidate, not tagged and not accepted as of the edition date. The two workspace packages change their version in `Cargo.lock`; no dependency changes.

## CHG-20261231-002

```yaml
id: "CHG-20261231-002"
date: "2026-12-31"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-core/CHANGELOG.md"
breaking: false
```

Pins the neural learner's stream encoding and the wire representation of empty and two-session walk summaries. The workspace version and public interfaces are unchanged.

## CHG-20261231-001

```yaml
id: "CHG-20261231-001"
date: "2026-12-31"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-core/CHANGELOG.md"
breaking: false
```

Records the powsec-core change that kills every surviving mutant of the focused mutation screening with exact-boundary tests, removes provably redundant or unreachable branches without changing results, and lets runaway graph traversals fail fast in debug builds. The `powsec-cli` screening had no survivors and the CLI is unchanged.

## CHG-20261230-002

```yaml
id: "CHG-20261230-002"
date: "2026-12-30"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust/powsec-core/src/coupled_nn_graph.rs"
  - "programs/rust/.config/nextest.toml"
breaking: false
```

Skips synapse ranking in both pruning modes when the quota and minimum utility are zero. Tests verify that this preserves NaN weights and that a positive quota or minimum utility alone enables pruning. Clarifies the nextest header without changing test order.

## CHG-20261230-001

```yaml
id: "CHG-20261230-001"
date: "2026-12-30"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/.config/nextest.toml"
  - "programs/rust/powsec-core/CHANGELOG.md"
  - "programs/rust/powsec-cli/CHANGELOG.md"
breaking: false
```

Prioritizes core unit tests and the coupled learner in nextest, with immediate termination after one failure. Keeps the CLI integration and release seal suites enabled and schedules them after the fast tests. The mutation baseline now fetches the source history and previous release tag without changing the tested tree.

## CHG-20261229-002

```yaml
id: "CHG-20261229-002"
date: "2026-12-29"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-cli/tests/release_seal_gate.rs"
  - "programs/rust/powsec-core/tests/m34_backtest_properties.rs"
breaking: false
```

Emits explicit `SKIPPED` notices to `stderr` when a final release version lacks `refs/tags/v<version>` in `release_seal_gate.rs` or when `v2.0.0` / `cargo-mutants` is absent in `m34_backtest_properties.rs`, and adds automated regression tests covering absent and misnamed release tags, `legacy_cascade_conservation_abs_tol` unit rejection versus sub-unit acceptance, and `cargo-mutants`-absent deep-lane plan skipping.

## CHG-20261229-001

```yaml
id: "CHG-20261229-001"
date: "2026-12-29"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-core/tests/coupled_nn_learning.rs"
  - "programs/rust/powsec-core/src/coupled_nn_graph.rs"
  - "programs/rust/powsec-core/src/coupled_nn_data.rs"
breaking: false
```

Adds a second Round 20 prefix test with missing BTC volumes, risky positions and separate upward and downward price shocks. Checks the daily ledger against the held and purchased assets, distinguishes morning execution marks from opens in both partitions, and verifies that pruning keeps the entire protected path. Clarifies the local tie rules for widest paths. The original synthetic panel, stored digests and learner behavior are unchanged.

## CHG-20261227-003

```yaml
id: "CHG-20261227-003"
date: "2026-12-27"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust/powsec-core"
  - "programs/rust/powsec-cli"
breaking: false
```

Anchors the switched-off Engine 1 continuous difficulty proxy at the equilibrium hashrate implied by the opening difficulty, bounds the switched-off Engine 4 fee counterfactual (active memory-pool cap, clearing fee held at its initial level), centers the Saltelli first-order Sobol estimator at the pooled sample mean and renames `ci95_half_width` to `ci_half_width`, reads the configured temporary-impact exponent in creation mode, rejects signaling windows above `52,560` blocks, exports the `32` coalition means of the ablation report, and moves the release-seal gate to the remediated `engine-ablation-shapley` seal while every all-links-on version-free artifact stays pinned to `v2.1.0`. A fresh canonical replay keeps `table3-scorecard.csv`, `early-warning-indicators.csv`, `hindcast-daily-summary.csv`, and `fig1-hindcast-trajectories.svg` byte-identical to `v2.1.0`.

## CHG-20261227-002

```yaml
id: "CHG-20261227-002"
date: "2026-12-27"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core"
  - "programs/rust/powsec-cli"
breaking: false
```

Adds deterministic `Cycle 0`, `Cycle 4`, and post-test concrete graph architecture snapshot extraction, grouped input/hidden/output bundle summaries, and frozen-versus-online `NN2` decision-margin diagnostics (`powsec-core::coupled_nn_graph`, `powsec-core::coupled_nn`, `powsec-cli coupled-nn --snapshots-out`, `825/825` workspace tests passing).

## CHG-20261227-001

```yaml
id: "CHG-20261227-001"
date: "2026-12-27"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core"
  - "programs/rust/powsec-cli"
  - "programs/rust/README.md"
breaking: true
```

Upgrades `coupled-nn` to Wave-2 (`schema_version: "0.2.0"`): switches CSR source indices to `u16` (`6` bytes/synapse) with exact L2 cache footprint reporting, splits `ChaCha20Rng` into three SHA-256 domain-separated streams (topology/growth, initial/newborn weights, sample order/permutation), implements three cyclic propagation regimes (`saturating_divisive`, `constant_sum`, `row_l1_contraction`) with hidden+output residual and period-2 oscillation detection plus `hold_on_unsettled` fallback, adds newborn `grace_cycles`, protected I/O, input/output reachability, purged expanding walk-forward OOF NN1->NN2 coupling, multi-day Bellman DP teacher, exact Almeida-Pineda equilibrium gradient alignment solver, `src_*` source-ID channels, 5-minute bar-volume-weighted proxy helper, cryptographic zero-mutation verification for `kappa = 0`, and multi-cutoff truncation/corruption tests.

## CHG-20261226-001

```yaml
id: "CHG-20261226-001"
date: "2026-12-26"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core"
  - "programs/rust/powsec-cli"
breaking: false
```

Adds `coupled-nn` for safe Rust graph evolution, causal feature encoding, trading and deterministic provenance. The workspace dependencies and existing runner inputs are unchanged.

## CHG-20261225-003

```yaml
id: "CHG-20261225-003"
date: "2026-12-25"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Hardens the `powsec-core` step conservation raw-flow reference scale (`raw_flow_btc_scale`) to an absolute-magnitude maximum across `q_raw_btc`, `summed_eligible`, and `q_etf_spot_btc` with unit-test verification under opposing signed flows.

## CHG-20261225-002

```yaml
id: "CHG-20261225-002"
date: "2026-12-25"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core"
  - "programs/rust/powsec-cli"
breaking: false
```

Implements optional proportional ETF flows and dispersed miner dispatch. The backtest manifest now reports terminal median ETF custody in BTC.

## CHG-20261225-001

```yaml
id: "CHG-20261225-001"
date: "2026-12-25"
author: "Ingo Giebel"
category: "release"
scope:
  - "programs/rust/Cargo.lock"
  - "programs/rust/Cargo.toml"
  - "programs/rust/powsec-cli"
breaking: false
```

Opens the `2.2.0-alpha.1` development cycle for `powsec-core` and `powsec-cli` after `v2.1.0` publication and pins `release_seal_gate.rs` to the frozen `v2.1.0` manuscript report seals and `paper/README.md` manifest prefix (`d93d43a90491`).

## CHG-20261223-002

```yaml
id: "CHG-20261223-002"
date: "2026-12-23"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Moves the tests to the corrected evaluation vintage `r2` and adds a test that rejects daily bars whose close does not meet the next open. No production code changes.

## CHG-20261223-001

```yaml
id: "CHG-20261223-001"
date: "2026-12-23"
author: "Ingo Giebel"
category: "release"
scope:
  - "programs/rust/Cargo.lock"
  - "programs/rust/Cargo.toml"
  - "programs/rust/powsec-cli/tests/release_seal_gate.rs"
breaking: false
```

Promotes the Rust workspace package version (`powsec-core` and `powsec-cli`) from `2.0.0` to `2.1.0` ahead of Milestone `M3` and `M4` acceptance so `powsec-cli backtest` provenance seals (`crate_version = "2.1.0"`) match the `v2.1.0` release target with zero production `.rs` source modifications; the only `.rs` addition is the `powsec-cli` integration suite `release_seal_gate.rs`.

## CHG-20261222-009

```yaml
id: "CHG-20261222-009"
date: "2026-12-22"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Extracts and unit-tests `powsec-core::early_warning` calibration-pin, daily-span, Pillar 1/2 mining-metric, and Pillar 3 ETF/CME/treasury cascade boundaries across all `102` catalogued surviving mutants (`early_warning.rs` at `96.76%` line coverage; workspace `723` passing Rust test executions and `96.79%` line coverage across `67,778` lines).

## CHG-20261222-008

```yaml
id: "CHG-20261222-008"
date: "2026-12-22"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-cli"
  - "programs/rust/powsec-core"
breaking: false
```

Completes `powsec-core::scorecard` release-window, provenance, curve-support, and row-calculation boundary unit coverage across all `71` catalogued full-scan surviving mutants, and expands `early_warning`, `hindcast`, and `powsec-cli` unit suites (`710` passing Rust test executions, `96.69%` line coverage across `67,049` lines).

## CHG-20261222-007

```yaml
id: "CHG-20261222-007"
date: "2026-12-22"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-cli"
  - "programs/rust/powsec-core"
breaking: false
```

Hardens Table 3 scorecard extended-float interval arithmetic, Clopper–Pearson endpoint brackets, stationary block-bootstrap mean confidence intervals, entity-share perturbation normalization, and canonical digest helpers in `powsec-core::scorecard`, and expands `hindcast`, `early_warning`, `backtest_policy`, and `backtest` unit suites (`653` passing Rust test executions, `96.18%` line coverage across `65,145` lines).

## CHG-20261222-006

```yaml
id: "CHG-20261222-006"
date: "2026-12-22"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-cli"
  - "programs/rust/powsec-core"
breaking: false
```

Hardens Stage 0 domain hashing, state commits, unbiased substep bucket rejection bounds, and compensated Gaussian bridge means in `powsec-core::stage0` (`49/49` delta verified at `0` missed) and expands `scorecard`, `hindcast`, `early_warning`, and `powsec-cli` policy, provenance, and preflight integration suites (`631` passing Rust test executions, `96.04%` line coverage across `63,926` lines).

## CHG-20261222-005

```yaml
id: "CHG-20261222-005"
date: "2026-12-22"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-cli"
  - "programs/rust/powsec-core"
breaking: false
```

Hardens consensus replay boundary and manifest-pin verification in `powsec-core::consensus` and expands `scorecard`, `hindcast`, `early_warning`, and `powsec-cli` integration boundary suites (`611` passing Rust test executions, `95.85%` line coverage across `63,849` lines; `ablation` `364/364` full `--changed-since v2.0.0` receipt and `consensus` `28/28` delta verified at `0` missed).

## CHG-20261222-004

```yaml
id: "CHG-20261222-004"
date: "2026-12-22"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-cli"
  - "programs/rust/powsec-core"
breaking: false
```

Expands `legacy_matching`, `ablation`, `dataset`, `early_warning`, `hindcast`, `scorecard`, `stage0`, and `powsec-cli` backtest boundary and underflow unit tests and simplifies redundant pool-share and micro-contract checks in `powsec-core::dataset` (`591` passing Rust test executions, `95.85%` line coverage across `63,771` lines; `legacy-matching` verified at `0` missed and `ablation`/`dataset` remediated).

## CHG-20261222-003

```yaml
id: "CHG-20261222-003"
date: "2026-12-22"
author: "Ingo Giebel"
category: "docs"
scope:
  - "programs/rust/README.md"
  - "programs/rust/powsec-core/README.md"
breaking: false
```

Documents the new `powsec-cli backtest` workflow, library responsibilities, policy files, and connection to the `M4` paper without changing the released engine version.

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

Covers daily-series UTC day, nullable timestamp, DST/EST NY close, OHLC, single-height pool snapshot, inclusive corporate index-event cutoff, and substep-scaled Stage 0 posterior-truncation boundaries and simplifies a redundant same-date close comparison in `powsec-core::dataset_series` (`481` passing Rust test executions, `93.31%` line coverage across `59,261` lines; `342/342` `dataset-series` `--changed-since v2.0.0` mutants passed with `0` missed and `0` timeouts).

## CHG-20261222-001

```yaml
id: "CHG-20261222-001"
date: "2026-12-22"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust/powsec-cli"
  - "programs/rust/powsec-core"
breaking: false
```

Adds IEEE-754 and word-width loop liveness bounds, distinct `Display` diagnostic tests across all `13` error types, and targeted mutation-killing boundary tests in `inference`, `scoring`, `orchestrator`, `engine1`, `engine4`, `legacy_v1`, and `powsec-cli` (`475` passing Rust test executions, `93.28%` line coverage across `59,121` lines).

## CHG-20261221-008

```yaml
id: "CHG-20261221-008"
date: "2026-12-21"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-core/tests/m34_backtest_properties.rs"
  - "programs/rust/powsec-cli/tests/cli_integration.rs"
breaking: false
```

Adds the Gate `M3.4` `proptest` invariant suite (`powsec-core/tests/m34_backtest_properties.rs`) exercising `scoring`, `inference`, `stage0`, `consensus`, `ablation`, and `early_warning` with scenario and policy values loaded from `configuration/`, and tightens `powsec-cli/tests/cli_integration.rs` to assert exact 12-file output directory inventory and SHA-256 parity across `--threads 1` and `--threads 2` for `powsec-cli backtest`.

## CHG-20261221-007

```yaml
id: "CHG-20261221-007"
date: "2026-12-21"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-cli"
breaking: false
```

Adds Gate `M3.4` `powsec-cli backtest` subcommand with validated `backtest-policy.json` loading (`powsec_cli::backtest_policy`), Regime 2 hindcast + Table 3 scorecard + 32-coalition Engine 1–5 Shapley ablation + 3-pillar early-warning orchestration (`powsec_cli::backtest`), deterministic Okabe-Ito vector SVG figure emission (`powsec_cli::backtest_svg`), atomic SHA-256-sealed `backtest-manifest.json` receipts, and multi-thread bit-reproducibility integration tests.

## CHG-20261221-006

```yaml
id: "CHG-20261221-006"
date: "2026-12-21"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Completes Gate `M3.3` in `powsec-core` with the operational early-warning indicator validation harness (`powsec_core::early_warning` and integration suite `tests/m33_early_warning.rs`, `436/436` workspace tests passing at `93.86%` line coverage across `49,661` lines).

## CHG-20261221-005

```yaml
id: "CHG-20261221-005"
date: "2026-12-21"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Delivers Gate `M3.3` Slice `3a` in `powsec-core` with the matched-stream Engine 1–5 ablation runner (`powsec_core::ablation`), minimal `pub(crate)` ablation hooks across Engines 1, 2, 4, and 5, shared conservation snapshot verification in `orchestrator`, and shared Regime 2 preflight helpers in `hindcast` (`418/418` workspace tests passing).

## CHG-20261221-004

```yaml
id: "CHG-20261221-004"
date: "2026-12-21"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Completes Gate `M3.2` in `powsec-core` with the 12-row `CONCEPT.md` Table 3 scorecard evaluator (`powsec_core::scorecard`), `O(1)`-workspace stack-streaming SHA-256 (`powsec_core::sha256::Sha256Stream`), producer-sealed `Regime2HindcastReport` binding (`powsec_core::hindcast`), outward-rounded two-sided certified Clopper–Pearson confidence intervals, `Layout::array::<f64>`-guarded per-draw-rescaled stationary circular block-bootstrap confidence intervals, and exact Engine 3 single-normalization entity concentration baseline parity (`392/392` workspace tests passing).

## CHG-20261221-003

```yaml
id: "CHG-20261221-003"
date: "2026-12-21"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Adds `powsec_core::hindcast` with SHA-256-sealed conditioning schedules (`load_verified_regime2_conditioning_schedule`), multi-substep conditioned Stage 0 window sampling and closed-equity BTC evolution (`powsec_core::stage0`), shared 11-identity conservation hooks (`powsec_core::orchestrator`), canonical effective scenario digests (`powsec_core::scenario`), allocation-free workspace/epoch/tail preflight bounds, and parallel Rayon path execution with bit-identical ascending-path reductions on the calling thread (`CONCEPT.md` §§4.1–4.2, `PSM-REQ-002`, `PSM-REQ-008`).

## CHG-20261221-002

```yaml
id: "CHG-20261221-002"
date: "2026-12-21"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Adds `powsec_core::legacy_matching` with exact IEEE-754 price-bin grids (capacity-checked `try_reserve_exact`), Neumaier compensated/overflow-rescaled conditional curve binning and independently validated matched-bin scoring, cross-firm SEC XBRL balance-sheet distress contrasts preserving undisclosed operational `EH/s`, canonical 5-scenario hashrate concentration matching, and contiguous elapsed-month institutional exit cascade reconciliation rejecting zero-exit phantom sales (`CONCEPT.md` §§4.1–4.2 Table 3 Rows 9–12; Row 12 exercised as a `0..=8` complete 30-day Table 5 ETF-only empirical fixture measuring negative-day net ETF outflow magnitude, distinct from the full `v2.0` ETF-plus-basis hindcast).

## CHG-20261221-001

```yaml
id: "CHG-20261221-001"
date: "2026-12-21"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Adds `powsec_core::dataset_series` with manifest-verified loaders and `ReleasedObservation` projections for Table 1 daily chain stats, Table 2 daily BTC spot and AI/HPC index bars, Table 3 calibrated betas and daily miner equity returns, Table 4 daily pool concentration snapshots and template capability evidence, and Table 6 corporate treasury index events and daily mNAV observations, and aligns Table 4 protocol validation with `"stratum-v2-jd"`.

## CHG-20261220-002

```yaml
id: "CHG-20261220-002"
date: "2026-12-20"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Adds `powsec_core::cadence` (`VerifiedCadenceLosses`, `verify_utc_daily_cadence`, `verify_active_session_cadence`, `verify_ordinal_step_cadence`, and `parse_utc_civil_day`), per-observation paired loss differences in `powsec_core::scoring`, and cadence-gated HAC/bootstrap mean-loss inference in `powsec_core::inference` without new dependencies.

## CHG-20261220-001

```yaml
id: "CHG-20261220-001"
date: "2026-12-20"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Adds verified CFTC Commitments of Traders millisecond release-gated open-interest and interval-delta loaders, native Table 5 US Spot BTC ETF flow and CME futures basis loaders, and cross-table settlement-join verification without new dependencies.

## CHG-20261217-007

```yaml
id: "CHG-20261217-007"
date: "2026-12-17"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Adds disclosure pairing with exact target keys and explicit gaps, without new dependencies.

## CHG-20261217-006

```yaml
id: "CHG-20261217-006"
date: "2026-12-17"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Adds Spearman rank agreement without new dependencies.

## CHG-20261217-005

```yaml
id: "CHG-20261217-005"
date: "2026-12-17"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Adds Bartlett Newey–West and stationary circular block-bootstrap standard errors without adding dependencies.

## CHG-20261217-004

```yaml
id: "CHG-20261217-004"
date: "2026-12-17"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Adds dependency-free paired-calendar loss summaries and Table 3 contract tests.

## CHG-20261217-003

```yaml
id: "CHG-20261217-003"
date: "2026-12-17"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Adds the Milestone `M3` Gate `M3.2` historical consensus header and height-aligned `BIP-110` (`NO_TIMEOUT`) replay module (`powsec-core::consensus`, `0.13.0` crate changelog) and integration/tamper test suite (`m32_consensus_replay.rs`), expanding the workspace test suite from `256` to `284` passing tests (`97.78%` line coverage across `23,451` lines, `95.75%` function coverage).

## CHG-20261217-002

```yaml
id: "CHG-20261217-002"
date: "2026-12-17"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Completes Milestone `M3` Gate `M3.1` in `powsec-core` (`0.12.0` changelog) with the immutable SHA-256-verified `v1.2.0` legacy CSV reader (`powsec_core::legacy_v1`), the strict pre-cutoff empirical calibration guard (`powsec_core::scenario::{verify_ex_ante_calibration_scenario, load_verified_ex_ante_scenario_file}`), and end-to-end tamper/leakage integration tests (`256/256` passing workspace tests, `97.72%` line coverage across `22,127` lines).

## CHG-20261217-001

```yaml
id: "CHG-20261217-001"
date: "2026-12-17"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Adds the Milestone `M3` Gate `M3.1` Regime 2 conditioned Stage 0 adaptive conjugate Poisson-Gaussian jump-posterior driver and integration/property test suite to `powsec-core` (`0.11.0` changelog), expanding the workspace test suite from `229` to `239` passing tests (`97.64%` line coverage).

## CHG-20261216-002

```yaml
id: "CHG-20261216-002"
date: "2026-12-16"
author: "Ingo Giebel"
category: "release"
scope:
  - "programs/rust/Cargo.lock"
  - "programs/rust/Cargo.toml"
breaking: false
```

Promotes the Rust workspace package version (`powsec-core` and `powsec-cli`) from `2.0.0-alpha.1` to `2.0.0` for the tagged `v2.0.0` release following Milestone `M2` acceptance.

## CHG-20261216-001

```yaml
id: "CHG-20261216-001"
date: "2026-12-16"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Updates `powsec-core` (`0.10.0`) to require finite, strictly increasing binary64 sums throughout Sobol increment chains. The scenario loader checks each propagated range before sampling, and point evaluation reports a typed error if the sum fails to advance or overflows.

## CHG-20261215-004

```yaml
id: "CHG-20261215-004"
date: "2026-12-15"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust/powsec-cli"
  - "programs/rust/powsec-core"
breaking: false
```

Updates `powsec-core` (`0.9.0`) with the `min_denominator_usd` corporate-equity wipeout floor latch, post-wipeout repricing bypass and overflow-free log-ratio fallback, and outward-rounded interval branch-and-bound Sobol continuum certification for nonlinear coupled fleet-routing share parity, and expands `powsec-cli` (`0.4.0`) full-horizon 4,320-step regressions to 64 Monte Carlo and 1,024 Sobol trajectories asserting nonzero wipeout counts.

## CHG-20261215-003

```yaml
id: "CHG-20261215-003"
date: "2026-12-15"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust/powsec-cli"
  - "programs/rust/powsec-core"
breaking: false
```

Updates `powsec-core` (`0.8.0`) to model absorbing corporate equity wipeouts without interrupting treasury settlement. Adds trajectory-level and run-level diagnostics and exercises both `powsec-cli` (`0.3.0`) simulation commands over the full 180-day baseline.

## CHG-20261215-002

```yaml
id: "CHG-20261215-002"
date: "2026-12-15"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust/powsec-cli"
  - "programs/rust/powsec-core"
breaking: false
```

Remediates the Milestone `M2` technical review findings across `powsec-core` (`0.7.0`: coupled-constraint joint-vertex Sobol image validation, overflow-free `libm` log-uniform transforms with zero production standard `f64` transcendental calls, anchor-shifted exact zero-variance constant-estimand Sobol moments down to `1e-35`, `RunProvenance::policy_sha256`, and `(path_index, step_index)` trajectory failure diagnostics) and `powsec-cli` (`0.2.0`: `provenance.policy_sha256` across `validate`, `simulate`, and `sobol` receipts), re-qualifying all `7` modified Rust modules on a clean committed tree (`1,166/1,166` mutants with `0` missed, `0` timeouts, and `0` tool errors; `3,588/3,588` cumulative workspace mutants across `18/18` modules; `217/217` workspace tests passing with `94.44%` function and `97.38%` line coverage across `18,755` lines).

## CHG-20261215-001

```yaml
id: "CHG-20261215-001"
date: "2026-12-15"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Completes `check-deep.sh` (`cargo-mutants`) qualification across all four Gate `M2.3` modules of `powsec-core` (`stage0`, `engine2`, `engine5`, and `orchestrator`) with `1,172` caught, `18` unviable, `0` missed, and `0` timed-out mutants out of `1,190` (`3,542/3,542` cumulative mutants qualified across all `18` workspace Rust modules; `205/205` workspace tests passing, `93.88%` function coverage and `97.28%` line coverage across `18,060` lines).

## CHG-20261214-004

```yaml
id: "CHG-20261214-004"
date: "2026-12-14"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Completes `check-deep.sh` (`cargo-mutants`) qualification across all four Gate `M2.2` modules of `powsec-core` (`rng`, `engine1`, `engine3`, and `engine4`) with `866` caught, `23` unviable, `0` missed, and `0` timed-out mutants out of `889` (`2,352/2,352` cumulative mutants qualified across `14` modules; `188/188` workspace tests passing, `96.70%` line coverage across `16,080` lines).

## CHG-20261214-003

```yaml
id: "CHG-20261214-003"
date: "2026-12-14"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Completes `check-deep.sh` (`cargo-mutants`) qualification across all five Gate `M2.1` modules of `powsec-core` (`sha256`, `wire_json`, `dataset`, `scenario_schema`, and `scenario`) with `808` caught, `60` unviable, `0` missed, and `0` timed-out mutants out of `868` (`1,463/1,463` cumulative mutants qualified across `10` modules; `177/177` workspace tests passing, `96.51%` line coverage across `15,113` lines).

## CHG-20261214-002

```yaml
id: "CHG-20261214-002"
date: "2026-12-14"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/Cargo.toml"
  - "programs/rust/powsec-cli"
  - "programs/rust/powsec-core"
breaking: false
```

Configures `[profile.test]` (`opt-level = 1`, `debug-assertions = true`, `overflow-checks = true`) and completes `check-deep.sh` (`cargo-mutants`) qualification across `powsec-cli` (`src/{main,lib}.rs`) and `powsec-core` (`src/{lib,runner,sobol}.rs`) with `548` caught, `47` unviable, `0` missed, and `0` timed-out mutants (`156/156` workspace tests passing, `95.09%` line coverage across `13,396` lines).

## CHG-20261214-001

```yaml
id: "CHG-20261214-001"
date: "2026-12-14"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/Cargo.lock"
  - "programs/rust/Cargo.toml"
  - "programs/rust/README.md"
  - "programs/rust/powsec-cli"
  - "programs/rust/powsec-core"
breaking: false
```

Delivers Milestone `M2` Gate `M2.4` Slice 1 across `powsec-core` (`runner`, `sobol`, `sobol_direction_numbers`, `build.rs`, `RunProvenance`, deterministic `WireJsonValue::to_pretty_json`, and `tests/m24_property_suite.rs` with `proptest` `1.12.0` and `rayon` `1.12.0` pinned in `Cargo.lock`) and the new `powsec-cli` binary crate (`validate`, `simulate`, and `sobol` subcommands backed by `configuration/cli-runtime-policy.json`; `115/115` unit tests, `15/15` integration and property tests, and `23/23` doctests = `153/153` tests passing; `94.66%` line coverage across `12,995` lines).

## CHG-20261213-004

```yaml
id: "CHG-20261213-004"
date: "2026-12-13"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Completes Milestone `M2` Gate `M2.3` in `powsec-core` (`stage0`, `engine2`, `engine5`, `orchestrator`, and `tests/m23_coupled_orchestrator.rs`; `90/90` unit tests, `7/7` coupled integration tests, `16/16` doctests, `99.24%` function / `95.55%` line coverage).

## CHG-20261213-003

```yaml
id: "CHG-20261213-003"
date: "2026-12-13"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/Cargo.lock"
  - "programs/rust/Cargo.toml"
  - "programs/rust/powsec-core"
breaking: false
```

Pins `rand_chacha` (`0.10.0`) and pure-Rust `libm` (`0.2.16`) in `Cargo.toml` and `Cargo.lock` and completes Milestone `M2` Gate `M2.2` in `powsec-core` (`rng`, `engine1`, `engine3`, `engine4`, and `tests/m22_coupled_pipeline.rs`; `64/64` unit tests, `2/2` coupled integration tests, and `9/9` doctests).

## CHG-20261213-002

```yaml
id: "CHG-20261213-002"
date: "2026-12-13"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Completes Gate `M2.1` in `powsec-core` by delivering `scenario_schema` (metadata-driven Draft 2020-12 `scenario.schema.json` validator and RFC 6901 float-leaf pointer resolver with zero hard-coded tuning constants) and `scenario` (`171`-parameter typed `ScenarioConfig` loader, checked MC/Sobol step-evaluation budgets, non-integer residual step-grid tracking, canonical loader normalization of tolerance-perturbed shares, step-zero routed share parity, log-space unconditional Poisson tail check, Sobol coordinate transforms and chain-extremum image verification, and SHA-256 dataset manifest binding; `31/31` unit tests and `3/3` doctests).

## CHG-20261213-001

```yaml
id: "CHG-20261213-001"
date: "2026-12-13"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Delivers Gate `M2.1` Slice 1 in `powsec-core` (`sha256`, `wire_json`, and `dataset` modules), verifying duplicate-key-free UTF-8 JSON parsing, exact integer token extraction, raw-file SHA-256 manifest pins across all three repository manifests and twelve frozen snapshots, exact `schema_version` checks, and Table 4 capability/`BIP-110` cross-record invariants (`21/21` unit tests).

## CHG-20261206-003

```yaml
id: "CHG-20261206-003"
date: "2026-12-06"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Added `ConfigError::ArithmeticUnderflow` in `powsec-core` (`lib.rs`), returning it in `ProtocolScheduleConfig::dilated_epoch_seconds` when a positive epoch duration underflows to zero in IEEE-754 `f64` arithmetic, with unit test `rejects_dilated_epoch_subnormal_underflow` and `Display` coverage (`14/14` tests).

## CHG-20261206-002

```yaml
id: "CHG-20261206-002"
date: "2026-12-06"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust/powsec-core"
breaking: true
```
Removed the production `Default` implementation for `ProtocolScheduleConfig` so explicit, validated scenario configuration is the sole construction path (`PSM-REQ-002`); made `ConfigError` `#[non_exhaustive]` with `Display` and `std::error::Error` implementations; added the `NonPositiveRealizedEpochSeconds` and `ArithmeticOverflow` variants, returning the former for invalid `realized_epoch_seconds` and the latter for non-finite nominal or dilated epoch durations; lowered the leading word of the crate description; and expanded boundary tests for overflow, subnormal, and non-finite inputs.

## CHG-20261206-001

```yaml
id: "CHG-20261206-001"
date: "2026-12-06"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust"
breaking: false
```

Set workspace license to `MIT`, added the initial `powsec-core` crate, and committed `Cargo.lock`.


## CHG-20261205-001

```yaml
id: "CHG-20261205-001"
date: "2026-12-05"
author: "Ingo Giebel"
category: "structure"
scope:
  - "programs/rust"
breaking: false
```

Project Scaffolder initialized the `rust` language root from template revision 0.5.4 of standard set 2.0.1.
