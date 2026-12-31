---
title: "powsec-core changelog"
document_type: "changelog"
status: "current"
version: "0.45.7"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-31"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# powsec-core changelog

This changelog records intentional changes in `programs/rust/powsec-core` and their consequences.

## CHG-20261231-002

```yaml
id: "CHG-20261231-002"
date: "2026-12-31"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-core/src/coupled_nn.rs"
  - "programs/rust/powsec-core/src/rng.rs"
breaking: false
```

Names the fixed 73-byte neural key preimage length. Checks each stream role against an independently encoded seed, network, fold, and role tuple, including high identifier bits. Preserves `0` rather than `-0` for empty walk margin means and tests the overall and per-asset means across two sessions.

## CHG-20261231-001

```yaml
id: "CHG-20261231-001"
date: "2026-12-31"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-core/src/coupled_nn.rs"
  - "programs/rust/powsec-core/src/coupled_nn_config.rs"
  - "programs/rust/powsec-core/src/coupled_nn_data.rs"
  - "programs/rust/powsec-core/src/coupled_nn_graph.rs"
  - "programs/rust/powsec-core/src/engine2.rs"
  - "programs/rust/powsec-core/src/engine3.rs"
  - "programs/rust/powsec-core/src/engine5.rs"
  - "programs/rust/powsec-core/src/scenario_tests.rs"
  - "programs/rust/powsec-core/src/sobol.rs"
breaking: false
```

Kills every surviving mutant of the focused mutation screening across the coupled learner, the scenario config digest, the Sobol estimator, and engines 2, 3, and 5. Adds exact-boundary tests for retention bisection, Bellman value updates, relative-to-HOLD regret, switch-gate margins, walk diagnostics, out-of-fold partition diagnostics, u16 CSR capacity, panel header and volume guards, centered correlation, widest-path ordering, row L1 contraction, settling and Almeida-Pineda alignment guards, constrained pruning with protected-input locking, CSR footprint accounting, canonical config digests, the centered Saltelli first-order estimator, dispatch cutoffs, and the signaling-window ceiling. Removes branches that are provably redundant or mathematically unreachable without changing any result, including the engine 5 impact law, which is odd-symmetric for every reachable net sell velocity and bit-identical to the unsigned power law when ETF creation is disabled. Bounds the graph reachability sweeps and the Tarjan component scan so that a runaway traversal fails fast in debug builds instead of hanging.

## CHG-20261230-003

```yaml
id: "CHG-20261230-003"
date: "2026-12-30"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust/powsec-core/src/coupled_nn_graph.rs"
breaking: false
```

Skips synapse ranking when both the pruning quota and the minimum utility are zero. Two tests cover disabled pruning with NaN weights and activation by either setting alone.

## CHG-20261230-002

```yaml
id: "CHG-20261230-002"
date: "2026-12-30"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-core/src/coupled_nn.rs"
  - "programs/rust/powsec-core/src/coupled_nn_config.rs"
  - "programs/rust/powsec-core/src/coupled_nn_data.rs"
  - "programs/rust/powsec-core/src/coupled_nn_graph.rs"
  - "programs/rust/powsec-core/src/engine2.rs"
  - "programs/rust/powsec-core/src/engine5.rs"
  - "programs/rust/powsec-core/tests/coupled_nn_learning.rs"
breaking: false
```

Bounds core peeling by the hidden population and uses adjacency iterators for the component scan. Pins four receipts and four architecture snapshots, checks both directions of same-session perturbations, and tests every initial purchase and ordered switch. Covers pruning, clock, margin, workspace, tariff and ETF flow boundaries.

## CHG-20261230-001

```yaml
id: "CHG-20261230-001"
date: "2026-12-30"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-core/tests/coupled_nn_learning.rs"
breaking: false
```

Recalculates the daily `retention` fee factor directly from `asset_transaction_costs_bps` in `daily_ledger_books_the_held_asset_overnight_and_the_target_intraday` (`F-03` of `review-20261230-01`) so double-charged fees fail with a descriptive error ahead of change-scoped `cargo-mutants`, and adds `a_test_decision_does_not_read_the_prices_of_its_own_session` verifying that test-session decisions do not depend on same-day evening prices.

## CHG-20261229-004

```yaml
id: "CHG-20261229-004"
date: "2026-12-29"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-core/tests/coupled_nn_learning.rs"
  - "programs/rust/powsec-core/src/coupled_nn_graph.rs"
  - "programs/rust/powsec-core/src/coupled_nn_data.rs"
  - "programs/rust/powsec-core/tests/m34_backtest_properties.rs"
breaking: false
```

Adds a trading-active Round 20 prefix-invariance test with missing cutoff-adjacent volumes and asymmetric post-cutoff shocks plus a daily wealth ledger asset-matching test in `coupled_nn_learning.rs`, aligns both protected-path tie-breaking comments and adds a multi-edge protected-path pruning test in `coupled_nn_graph.rs`, verifies morning-mark versus open separation in `coupled_nn_data.rs`, and emits an explicit `SKIPPED` notice with subprocess regression coverage in `m34_backtest_properties.rs` when `v2.0.0` or `cargo-mutants` is absent.

## CHG-20261229-003

```yaml
id: "CHG-20261229-003"
date: "2026-12-29"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-core/src/coupled_nn_graph.rs"
  - "programs/rust/powsec-core/tests/coupled_nn_learning.rs"
breaking: false
```

Pins deterministic states and invariants in `coupled_nn_learning.rs` for Bellman Q-target and discount/horizon training, isolated `NN1` and `NN2` target permutation, `row_l1_contraction` recurrent weight bounds, output and hidden settling tolerances, `min_propagation_ticks` enforcement at zero residual, and per-network unsettled `HOLD` fallback, and adds a simultaneous multi-protected-input pruning unit test in `coupled_nn_graph.rs`.

## CHG-20261229-002

```yaml
id: "CHG-20261229-002"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust/powsec-core/src/consensus.rs"
breaking: false
```

Names the affected fields and bounds in retarget interval and BIP-110 threshold errors. Tests the minimum interval and both limits of the threshold relative to the configured period.

## CHG-20261229-001

```yaml
id: "CHG-20261229-001"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust/powsec-core/src/coupled_nn_graph.rs"
  - "programs/rust/powsec-core/tests/coupled_nn_learning.rs"
breaking: false
```

Compares complete daily records (including forecasts, policies, targets, wealth, and mistake flags) across the `2021-12-31` and `2022-12-30` cutoffs in `coupled_nn_learning.rs`. Locks widest-bottleneck (shortest-length tiebreak) protected-input paths before synapse ranking in `coupled_nn_graph.rs`, exempts path units from isolated-unit removal during reachability checks so non-protected synapses still prune cleanly, corrects the path-selection doc comment, documents the locked-path rule on `PruneConstraints::protected_inputs`, renames the path test to `constrained_pruning_locks_best_output_path_and_shields_reachable_grace_unit`, and adds the 1-input 4-unit pruning regression test while keeping unconstrained Round 20 behavior unchanged.

## CHG-20261228-001

```yaml
id: "CHG-20261228-001"
date: "2026-12-28"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust/powsec-core/src/consensus.rs"
  - "programs/rust/powsec-core/src/coupled_nn_graph.rs"
  - "programs/rust/powsec-core/tests/coupled_nn_learning.rs"
breaking: false
```

Aligns the signaling bound, preserves the last connection of a protected input during pruning and exercises the coupled training loops with deterministic regression cases.

## CHG-20261227-001

```yaml
id: "CHG-20261227-001"
date: "2026-12-27"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust/powsec-core/src"
  - "programs/rust/powsec-core/tests"
breaking: false
```

`engine1.rs`: `advance_engine1_continuous_daa_proxy_step` derives its target from the equilibrium hashrate implied by `initial_difficulty` and `target_block_seconds` instead of the initial active fleet hashrate, with a convergence test to `600`-second blocks for fleets above, at, and below the implied hashrate and negative checks for the old divisor. `engine4.rs`: the switched-off fee link keeps `mempool_eviction_limit_wu` enforced and holds the clearing fee at `initial_clearing_fee_sat_per_vb`; `m33_ablation.rs` asserts mean daily fee revenue below `1,257.7 BTC` for all `32` coalitions. `sobol.rs`: the first-order estimator centers `g_b` at the pooled sample mean and reports `ci_half_width`, with a linear-oracle test at offsets `0`, `100`, and `60,000`. `engine5.rs`: creation-mode temporary impact uses `temporary_impact_exponent_nu`. `consensus.rs` and `engine3.rs`: signaling windows above `52,560` blocks are rejected. `ablation.rs`, `scenario_tests.rs`, and `m24_property_suite.rs` follow the renamed fields and the new fixture.

## CHG-20261225-002

```yaml
id: "CHG-20261225-002"
date: "2026-12-25"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust/powsec-core/src"
breaking: false
```

Hardens `StepConservationAudit.raw_flow_btc_scale` in `orchestrator.rs` to use the absolute-magnitude maximum across raw, OTC-eligible, and Spot ETF BTC flows so opposing signed ETF creations and institutional or miner sales cannot collapse the relative conservation denominator to zero or negative values, and adds a unit test covering exact opposing-flow cancellation.

## CHG-20261225-001

```yaml
id: "CHG-20261225-001"
date: "2026-12-25"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core/src"
breaking: false
```

Adds signed ETF netting, two-sided impact, bounded custody and continuous tariff-band dispatch, including validation, effective configuration seals and conservation tests.

## CHG-20261223-002

```yaml
id: "CHG-20261223-002"
date: "2026-12-23"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-core/src"
  - "programs/rust/powsec-core/tests"
breaking: false
```

Binds unit, integration and documentation tests to `empirical-m3-eval-20261206-r2`. Pinned values that depend on the price of November 13, 2026 follow: two price-bin counts, the errors of the February curve, twelve instead of eleven days with a sharp price drop, and the combined warning matrices. Adds `daily_btc_close_meets_next_open_except_on_the_corrected_day` and keeps the accepted manifest under test. No production code changes.

## CHG-20261223-001

```yaml
id: "CHG-20261223-001"
date: "2026-12-23"
author: "Ingo Giebel"
category: "release"
scope:
  - "programs/rust/Cargo.toml"
breaking: false
```

Inherits workspace package version `2.1.0` from `programs/rust/Cargo.toml` so `powsec-core` report-seal provenance hashes `crate_version = "2.1.0"` with zero `.rs` source modifications.

## CHG-20261222-009

```yaml
id: "CHG-20261222-009"
date: "2026-12-22"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-core/src/early_warning.rs"
breaking: false
```

Extracts and unit-tests `powsec-core::early_warning` calibration-pin, daily-span, civil-day formatting, point-error comparison, report float-finiteness, Pillar 1/2 hashprice and epoch-dilation boundaries, and Pillar 3 ETF/CME/corporate-treasury cascade boundaries across all `102` catalogued surviving mutants (`early_warning.rs` at `96.76%` line coverage) while preserving bit-identical `powsec-cli backtest` outputs.

## CHG-20261222-008

```yaml
id: "CHG-20261222-008"
date: "2026-12-22"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-core/src/early_warning.rs"
  - "programs/rust/powsec-core/src/hindcast.rs"
  - "programs/rust/powsec-core/src/scorecard.rs"
breaking: false
```

Extracts and unit-tests `powsec-core::scorecard` release-window, provenance-pin, evaluation-clock, curve-support, and row-calculation boundaries across all `71` catalogued full-scan surviving mutants, and expands `early_warning` and `hindcast` unit-test suites across report seals, substep indexing, and replay digests while preserving bit-identical `powsec-cli backtest` outputs.

## CHG-20261222-007

```yaml
id: "CHG-20261222-007"
date: "2026-12-22"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-core/src/early_warning.rs"
  - "programs/rust/powsec-core/src/hindcast.rs"
  - "programs/rust/powsec-core/src/scorecard.rs"
breaking: false
```

Simplifies equivalent extended-float, Clopper–Pearson width, percentile-rank, entity-perturbation, and rescaled-loss guards in `powsec-core::scorecard`, and expands `scorecard`, `hindcast`, and `early_warning` unit-test suites across precision helpers, provenance metadata, policy thresholds, and canonical digest leaves while preserving bit-identical `powsec-cli backtest` outputs.

## CHG-20261222-006

```yaml
id: "CHG-20261222-006"
date: "2026-12-22"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-core/src/stage0.rs"
  - "programs/rust/powsec-core/tests/m32_regime2_hindcast.rs"
  - "programs/rust/powsec-core/tests/m32_table3_scorecard.rs"
  - "programs/rust/powsec-core/tests/m33_early_warning.rs"
breaking: false
```

Simplifies equivalent subnormal scaling/ratio guards and window duration bounds in `powsec-core::stage0`, extracts unit-tested substep bucket rejection and compensated bridge mean helpers, and expands `stage0`, `hindcast`, `scorecard`, and `early_warning` boundary and error-source integration suites while preserving bit-identical `powsec-cli backtest` outputs.

## CHG-20261222-005

```yaml
id: "CHG-20261222-005"
date: "2026-12-22"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-core/src/consensus.rs"
  - "programs/rust/powsec-core/tests/m32_regime2_hindcast.rs"
  - "programs/rust/powsec-core/tests/m32_table3_scorecard.rs"
  - "programs/rust/powsec-core/tests/m33_early_warning.rs"
breaking: false
```

Simplifies equivalent nibble/limb combination, redundant `positive_target` mantissa checks, unreachable compact-target `f64` range guards, and `f64::max` accumulators in `powsec-core::consensus`, and adds unit and integration boundary tests across consensus replay, Regime 2 hindcast, Table 3 scorecard, and early-warning evaluation while preserving bit-identical `powsec-cli backtest` outputs.

## CHG-20261222-004

```yaml
id: "CHG-20261222-004"
date: "2026-12-22"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-core/src/ablation.rs"
  - "programs/rust/powsec-core/src/dataset.rs"
  - "programs/rust/powsec-core/src/early_warning.rs"
  - "programs/rust/powsec-core/src/hindcast.rs"
  - "programs/rust/powsec-core/src/legacy_matching.rs"
  - "programs/rust/powsec-core/src/scorecard.rs"
  - "programs/rust/powsec-core/src/stage0.rs"
breaking: false
```

Adds compensated-mean, unscaled deviation-underflow, Table 4 and CFTC cutoff-equality, empirical-manifest cardinality, and backtest helper boundary tests, and simplifies redundant Table 4 pool-share and CFTC micro-contract invariance checks while preserving bit-identical `powsec-cli backtest` outputs.

## CHG-20261222-003

```yaml
id: "CHG-20261222-003"
date: "2026-12-22"
author: "Ingo Giebel"
category: "docs"
scope:
  - "programs/rust/powsec-core/README.md"
breaking: false
```

Identifies the backtest library components used by the CLI and links the scoring and mutation policies.

## CHG-20261222-002

```yaml
id: "CHG-20261222-002"
date: "2026-12-22"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-core/src/dataset_series.rs"
  - "programs/rust/powsec-core/tests/m31_conditioned_stage0.rs"
breaking: false
```

Adds boundary and single-condition validation tests across UTC day-start arithmetic, nullable RFC-3339 timestamps, US DST/EST equity-close schedules, Table 1 partial-day and zero-block invariants, Table 2 OHLC and closed-session invariants, Table 4 single-height and majority-NC guards, Table 6 inclusive index-event cutoffs, and substep-scaled Stage 0 `PosteriorJumpTruncationExceeded` boundaries, and removes an algebraically unreachable same-date NY-close vs. `23:59:59Z` comparison in `dataset_series.rs` (`98.32%` line coverage; `342/342` `--changed-since v2.0.0` mutants verified with `0` missed and `0` timeouts).

## CHG-20261222-001

```yaml
id: "CHG-20261222-001"
date: "2026-12-22"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust/powsec-core/src"
  - "programs/rust/powsec-core/tests"
breaking: false
```

Adds fail-closed `4 * u64::BITS` rejection-sampling liveness (`InferenceError::RejectionLimitExceeded`), slice-grouped midrank tie scans (`100.00%` `scoring.rs` coverage), IEEE-754 exponent-bounded Clopper-Pearson bisections, word-bounded multi-limb carry/borrow loops, distinct `Display` variant diagnostics, and boundary tests killing surviving `M3.4` mutants across `inference`, `scoring`, `orchestrator`, `engine1`, `engine4`, and `legacy_v1`.

## CHG-20261221-007

```yaml
id: "CHG-20261221-007"
date: "2026-12-21"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-core/src/scenario_tests.rs"
  - "programs/rust/powsec-core/src/sha256.rs"
  - "programs/rust/powsec-core/tests/m34_backtest_properties.rs"
breaking: false
```

Adds `tests/m34_backtest_properties.rs` (`ProptestConfig::with_cases(24)`, `unsafe_code = "forbid"`, configuration-driven parameters loaded from `configuration/cli-runtime-policy.json`, `configuration/ex-ante-bitcoin-20260217.json`, `configuration/baseline-bitcoin-2026.json`, and `configuration/backtest-policy.json`) covering `scoring::score_forecasts` (including exact dyadic power-of-two scale invariance for strict exceedance), `inference` (`newey_west_mean_se`, `stationary_bootstrap_mean_se`) and `scoring::spearman_rank_agreement`, `stage0` (`evaluate_conditioned_jump_posterior`, `advance_stage0_conditioned_step`), `consensus` (`Uint256` compact `nBits` round-trips, `calculate_next_work_required`), `ablation` (`compute_exact_shapley_5`, short `FullFactorial32` Stage 0 matching), and `early_warning::compute_binary_classification` (`Clopper-Pearson` interval containment and Hanssen-Kuipers skill bounds); adds direct unit coverage for all string/length-prefix serialization branches of `ScenarioConfig::canonical_effective_config_sha256()` in `src/scenario_tests.rs`; and replaces `self.buffered_len > 0` with `self.buffered_len != 0` in `Sha256Stream::update` (`src/sha256.rs`) to eliminate an equivalent `>= 0` mutant.

## CHG-20261221-006

```yaml
id: "CHG-20261221-006"
date: "2026-12-21"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core/src/early_warning.rs"
  - "programs/rust/powsec-core/src/lib.rs"
  - "programs/rust/powsec-core/tests/m33_early_warning.rs"
breaking: false
```

Adds `powsec_core::early_warning` (`EarlyWarningError`, `EarlyWarningPolicy`, `BinaryClassificationSummary`, `UncensoredForwardHorizonSummary`, `EpisodeOnsetLeadSummary`, `HashpriceCompressionReport`, `EpochDilationAndAttackWindowReport`, `InstitutionalCascadeTriggerReport`, `CompositeEarlyWarningSummary`, `EarlyWarningReport`, and `evaluate_early_warning_indicators`) and integration suite `tests/m33_early_warning.rs` (`CONCEPT.md` §§2.3, 2.5, 2.7, 4.1–4.2; `PSM-REQ-002`, `PSM-REQ-004`, `PSM-REQ-005`, `PSM-REQ-007`, `PSM-REQ-008`), completing Gate `M3.3` Slice `3b`. Enforces full producer-binding parity against `Regime2HindcastReport`, overflow-safe lookback bounds, local day-end UTC release gating (`released_at_ms <= day_end_utc_ms`), checked finite arithmetic across all derived products/sums/ratios plus pre-seal finiteness checks, pre-cutoff Table 2 warm-up parity on trailing Spot ETF momentum, observed-vs-unarchived-roll CME basis separation and weekly CFTC COT pre-interval vs pre-release nowcast classification without zero-imputing unobserved intervals, explicit policy-configured approved index-deletion event classifications, bidirectional `(entity_id, cik)` binding and strictly pre-window (`released_at_ms < w_start_ms`) SEC Form `8-K` sale-window evaluation, right-censoring-free forward classification, and thread-count-invariant private `Sha256Stream` report seals (`436/436` workspace tests passing at `93.86%` line coverage across `49,661` lines; `early_warning.rs` at `90.94%` across `5,100` lines).

## CHG-20261221-005

```yaml
id: "CHG-20261221-005"
date: "2026-12-21"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core/src/ablation.rs"
  - "programs/rust/powsec-core/src/engine1.rs"
  - "programs/rust/powsec-core/src/engine2.rs"
  - "programs/rust/powsec-core/src/engine4.rs"
  - "programs/rust/powsec-core/src/engine5.rs"
  - "programs/rust/powsec-core/src/hindcast.rs"
  - "programs/rust/powsec-core/src/lib.rs"
  - "programs/rust/powsec-core/src/orchestrator.rs"
  - "programs/rust/powsec-core/tests/m33_ablation.rs"
breaking: false
```

Adds `powsec_core::ablation` (`AblationEngineId`, `EngineAblationMask`, `ContinuousDaaProxyPolicy`, `AblationDesignMode`, `AblationExecutionPolicy`, `Regime2AblationBoundaryPolicy`, `AblationEstimand`, `AblationError`, `MatchedStreamAblationReport`, `compute_exact_shapley_5`, `execute_matched_stream_ablation`, and `execute_regime2_conditioned_ablation`) plus minimal `pub(crate)` ablation hooks in `engine1`, `engine2`, `engine4`, and `engine5`, shared `ConservationOpeningSnapshot` verification in `orchestrator`, and shared Regime 2 preflight helpers in `hindcast` (`CONCEPT.md` §4.1 Regime 3, `PSM-REQ-002`, `PSM-REQ-008`). Verified by analytic cooperative game tests (including a zero-heap-allocation `O(1)`-stack `4,352`-bit `[u64; 68]` base-`2^-2148` exact fixed-point dyadic accumulator rounded once to IEEE-754 binary64 `RoundTiesToEven`, covering normal/subnormal midpoints, subnormal-to-normal rollover, and exact finite-vs-overflow boundaries), 0-ULP forward baseline parity, single-path Regime 2 terminal spot (`<= 1 ULP`) and conservation residual (`0 ULP`) parity plus cumulative daily fee agreement, mixed open/closed Regime 2 full-factorial execution with sealed optional experiment-boundary pinning, exact bitwise step-zero static Engine 3 concentration across positive, changed positive, halted, and restarted `H_t` transitions, zero-hashrate continuous DAA halt preservation, phase-bounded checked workspace memory preflight (charging live completed payloads in Phase A, `max(open, closed)` Stage 0 workload, power-of-two retarget growth with the four-event `RawVec` floor and fallible growth guard, and pre-reserved expansion capacities), all-5-channel stressed directional sensitivity and non-additivity checks, thread-count-invariant private producer `Sha256Stream` seals (with `compile_fail` doctests), deterministic owned-parent collision safety, and tamper/budget/policy negative guards (`418/418` workspace tests passing).

## CHG-20261221-004

```yaml
id: "CHG-20261221-004"
date: "2026-12-21"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core/src/hindcast.rs"
  - "programs/rust/powsec-core/src/lib.rs"
  - "programs/rust/powsec-core/src/scorecard.rs"
  - "programs/rust/powsec-core/src/sha256.rs"
  - "programs/rust/powsec-core/tests/m32_table3_scorecard.rs"
breaking: false
```

Adds `powsec_core::scorecard` (`Table3ScorecardPolicy`, `Table3ScorecardReport`, `ScorecardError`, `evaluate_table3_scorecard`, `canonical_report_digest`, and `clopper_pearson_binomial_ci`), `powsec_core::sha256::Sha256Stream`, and producer-report cryptographic sealing plus shared boundary/policy binding (`verify_regime2_producer_binding`) in `powsec_core::hindcast` (`CONCEPT.md` §§4.1–4.2 Table 3 Rows 1–12, `PSM-REQ-002`, `PSM-REQ-008`). Evaluates all 8 calendar hindcast rows and all 4 conditional curve/scenario rows without interpolating coarse SEC/CFTC disclosures or calendar-scoring static `v1.2.0` grids, enforces bidirectional `(entity_id, cik)` binding on SEC Form `8-K` sale windows, certifies two-sided outward-rounded Clopper–Pearson roots in extended-exponent binary64 intervals, computes `Layout::array::<f64>`-validated per-draw-rescaled stationary circular block-bootstrap confidence intervals on Rows 5 and 11, preserves exact single-normalization Engine 3 entity-key HHI and `NC_51` parity, and streams report/policy seals and recursive leaf-level digests in `O(1)` stack workspace (`392/392` workspace tests passing at `94.52%` line coverage across `40,749` lines).

## CHG-20261221-003

```yaml
id: "CHG-20261221-003"
date: "2026-12-21"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core/src/dataset.rs"
  - "programs/rust/powsec-core/src/hindcast.rs"
  - "programs/rust/powsec-core/src/lib.rs"
  - "programs/rust/powsec-core/src/orchestrator.rs"
  - "programs/rust/powsec-core/src/scenario.rs"
  - "programs/rust/powsec-core/src/stage0.rs"
  - "programs/rust/powsec-core/tests/m32_regime2_hindcast.rs"
breaking: false
```

Adds `powsec_core::hindcast` (`VerifiedConditioningSchedule`, `load_verified_regime2_conditioning_schedule`, `build_daily_ai_conditioning_schedule`, `Regime2ExperimentBoundary`, `HindcastExecutionPolicy`, `EnsembleSummary`, `Regime2HindcastReport`, `execute_regime2_hindcast`, and `execute_synthetic_conditioned_hindcast`), multi-substep exact Gaussian bridge decomposition with Shewchuk residual-expansion midpoint tie-breaking (`sample_conditioned_window_substeps`, `ConditionedSubstepShock`) and closed-equity BTC evolution (`advance_stage0_closed_equity_step`) in `powsec_core::stage0`, shared six-stage 11-identity conservation hooks (`advance_coupled_conditioned_step`, `advance_coupled_closed_equity_step`, `advance_coupled_precomputed_stage0_step`, and `advance_coupled_precomputed_stage0_step_with_window_open`) in `powsec_core::orchestrator`, single-manifest Table 2 pinning (`load_verified_empirical_table_from_manifest`) in `powsec_core::dataset`, and sealed effective scenario digests (`ScenarioConfig::canonical_effective_config_sha256`) in `powsec_core::scenario`. Verified across `373/373` workspace tests (`96.76%` line coverage across `34,188` lines) with bit-for-bit `f64::to_bits()` identity across `rayon_threads` `{0, 1, 2}` on the `292`-day (`7,008`-step) `ex-ante-bitcoin-20260217.json` evaluation run, `K = 1` coupled-step parity, `K = 6` Bayesian tower-property recovery, and allocation-free workspace/epoch/tail preflight bounds.

## CHG-20261221-002

```yaml
id: "CHG-20261221-002"
date: "2026-12-21"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core/src/legacy_matching.rs"
  - "programs/rust/powsec-core/src/lib.rs"
  - "programs/rust/powsec-core/tests/m32_legacy_matching.rs"
breaking: false
```

Adds `powsec_core::legacy_matching` (`PriceBinGridPolicy`, `PriceBinGrid`, `PriceBinPlacement`, `PriceOutcomeSample`, `PriceBinSummary`, `BinnedConditionalCurve`, `LegacyNamedMiner`, `BinnedLegacyStressCurves`, `MatchedBinnedCurveComparison`, `MatchedMinerFilingContrast`, `ConcentrationScenarioCandidate`, `MatchedConcentrationScenarios`, `ExitCascadeMonthCandidate`, `MatchedInstitutionalExitCascade`, and `LegacyMatchingError`) matching immutable `v1.2.0` stress-curve bins and scenario rows across `CONCEPT.md` Table 3 Rows 9–12 without hard-coded tuning literals, interpolation of unvisited bins, invented SEC XBRL `EH/s`, or calendar scoring of undated legacy grids. Verified at `342/342` passing workspace tests against the SHA-256-verified `legacy_v1` bundle and `data/empirical-m3-eval-20261206-manifest.json` (`292` post-cutoff days across `10` populated `$5k` bins `[40k, 90k)` out of `16` bins `[20k, 100k]`, exact `50 = 4 + 14*3 + 4` legacy partition, Row 9 model-vs-empirical orientation weighting by empirical counts `[1, 2, 1, 13, 77, 43, 35, 66, 49, 5]`, Row 10 `6`-firm `2026-09-30` SEC XBRL contrast at observed mark bin `12` (`[$80k, $85k)`) with `0` disclosed operational `EH/s`, Row 11 constant-margin smoke test plus nonconstant reversed-key `5`-scenario concentration matching, and Row 12 `0..=8` complete 30-day post-cutoff Table 5 ETF-only empirical fixture contrasting negative-day net ETF outflow magnitude (`294,446.6318 BTC`, not intraday gross creations/redemptions and distinct from the full `v2.0` ETF-plus-basis hindcast) and signed net ETF outflow (`8,133.1715 BTC`) vs `70,000 BTC` (`3` triggered holders) with the trailing `22`-day remainder separated, plus a synthetic `0..=9` complete-window fixture verifying month-9 `FBTC` exit at `275,000 BTC` / `4` holders).

## CHG-20261221-001

```yaml
id: "CHG-20261221-001"
date: "2026-12-21"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core/src/dataset.rs"
  - "programs/rust/powsec-core/src/dataset_series.rs"
  - "programs/rust/powsec-core/src/lib.rs"
  - "programs/rust/powsec-core/tests/m32_daily_series.rs"
breaking: false
```

Adds `powsec_core::dataset_series` (re-exported from `powsec_core::dataset`) with manifest-verified daily evaluation series loaders and `ReleasedObservation` projections for Tables 1, 2, 3, 4, and 6, and routes Table 4 `template_protocol` checks through `TemplateCapabilityProtocol::from_wire_str` (`"datum"` / `"stratum-v2-jd"`) so underscored `"stratum_v2_jd"` is rejected with `DatasetError::SchemaStructure`. Exact row counts and schema/clock invariants are verified across both frozen manifests (`1,144` ex-ante vs `1,436` evaluation daily rows, `6` evaluation vs `3` ex-ante index events, and `0` non-null `disclosed_btc_sales_btc_per_day` rows), while 100% 9-ticker US equity session-calendar parity (`202` open US equity sessions vs `90` closed days across Tables 2, 3, 5, and 6) is verified over the `292`-day `2026-02-18`–`2026-12-06` out-of-sample evaluation window (preserving the `265` historical pre-relisting `CORZ` closed rows from `2023-01-03` through `2024-01-23`).

## CHG-20261220-003

```yaml
id: "CHG-20261220-003"
date: "2026-12-20"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core/src/cadence.rs"
  - "programs/rust/powsec-core/src/inference.rs"
  - "programs/rust/powsec-core/src/lib.rs"
  - "programs/rust/powsec-core/src/scoring.rs"
  - "programs/rust/powsec-core/tests/m32_cadence.rs"
breaking: false
```

Adds `powsec_core::cadence` (`parse_utc_civil_day`, `VerifiedCadenceLosses`, `verify_utc_daily_cadence`, `verify_active_session_cadence`, and `verify_ordinal_step_cadence`), `MeanLossMetric` and per-observation / paired loss-difference evaluators in `scoring.rs`, and `newey_west_cadence_mean_se` / `stationary_bootstrap_cadence_mean_se` in `inference.rs`, verified across the `2026-02-18`–`2026-12-06` evaluation vintage (`202` open NYSE ETF sessions, `9` rejected unarchived CME expiry rolls, `41` in-window weekly CFTC COT report dates across `42` post-cutoff releases, and `21` completed `2016`-block consensus epochs `464..=484`).

## CHG-20261220-002

```yaml
id: "CHG-20261220-002"
date: "2026-12-20"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core/src/dataset.rs"
  - "programs/rust/powsec-core/tests/m32_release_alignment.rs"
breaking: false
```

Adds `DatasetTableKind::CftcCotReleases`, `load_verified_cftc_cot_releases`, `load_verified_etf_and_cme_flows`, and `verify_table5_cftc_settlement_join`, pairing dated CFTC `133741`/`133742` open-interest levels and report-interval deltas at millisecond portal timestamps while preserving Table 5 unarchived expiry rolls and closed NYSE/CME days as `None` without inferring daily unwinds.

## CHG-20261220-001

```yaml
id: "CHG-20261220-001"
date: "2026-12-20"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core/src/dataset.rs"
  - "programs/rust/powsec-core/tests/m32_release_alignment.rs"
breaking: false
```

Loads native listed-miner SEC EDGAR filings from a verified empirical Table 3 snapshot at reporting-period granularity, preserving registrant CIK, period end, form type, accession, millisecond SEC acceptance, disclosed zero balances, and `null` unstandardized operating `EH/s` measures without daily interpolation.

## CHG-20261218-001

```yaml
id: "CHG-20261218-001"
date: "2026-12-18"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core/src/dataset.rs"
  - "programs/rust/powsec-core/src/consensus.rs"
  - "programs/rust/powsec-core/tests/m32_release_alignment.rs"
breaking: false
```

Loads native BTC sale windows from a verified empirical Table 6 snapshot, retaining exact issuer, window, and SEC acceptance provenance without inventing daily outcomes. Shares the existing whole-second UTC conversion with consensus replay.

## CHG-20261217-007

```yaml
id: "CHG-20261217-007"
date: "2026-12-17"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core/src/alignment.rs"
  - "programs/rust/powsec-core/src/lib.rs"
  - "programs/rust/powsec-core/tests/m32_release_alignment.rs"
breaking: false
```

Pairs only eligible observations on exact keys and preserves unpaired forecast slots. Regressions cover the delayed CFTC report and native SEC sale windows.

## CHG-20261217-006

```yaml
id: "CHG-20261217-006"
date: "2026-12-17"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core/src/scoring.rs"
breaking: false
```

Scores already matched numeric pairs with average ranks for ties and an explicit undefined result for short or constant margins.

## CHG-20261217-005

```yaml
id: "CHG-20261217-005"
date: "2026-12-17"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core/src/inference.rs"
  - "programs/rust/powsec-core/src/lib.rs"
  - "programs/rust/powsec-core/src/scoring.rs"
  - "programs/rust/powsec-core/tests/m32_inference.rs"
breaking: false
```

Adds caller-configured standard errors of mean losses or paired loss differences on an already aligned calendar series. Tests use direct Bartlett and exact conditional bootstrap variance references.

## CHG-20261217-004

```yaml
id: "CHG-20261217-004"
date: "2026-12-17"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core/src/scoring.rs"
  - "programs/rust/powsec-core/src/lib.rs"
  - "programs/rust/powsec-core/tests/m32_scoring.rs"
breaking: false
```

Adds point RMSE, mean pinball at the three Table 3 quantiles, and strict exceedance fractions over the same paired sample. Invalid pairs are rejected, ties are not counted as exceedances, and scaled RMSE avoids squaring residuals in their original units.

## CHG-20261217-003

```yaml
id: "CHG-20261217-003"
date: "2026-12-17"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core/src/consensus.rs"
  - "programs/rust/powsec-core/src/lib.rs"
  - "programs/rust/powsec-core/tests/m32_consensus_replay.rs"
breaking: false
```

Implements the Milestone `M3` Gate `M3.2` exact `256`-bit `src/pow.cpp` consensus header and `BIP-110` (`NO_TIMEOUT`) deployment replay module (`powsec-core::consensus`, `PRIOR-ART-EVALUATION.md` §4 Guardrails 1 and 2, `CONCEPT.md` §4.2; `100.00%` function [`102/102`] and `98.72%` line [`1,307/1,324`] coverage): `Uint256` `from_compact`/`to_compact` (`SetCompact`/`GetCompact`), `calculate_next_work_required`, `permitted_difficulty_transition`, `check_proof_of_work`, `difficulty_from_nbits`, independent `BIP-54` and `BIP-94` timewarp diagnostics, `block_version_signals_bip110` (`BIP-320` ASICBoost disambiguation), `evaluate_bip110_windows`, and symlink-rejecting SHA-256-pinned manifest replay (`replay_and_verify_manifest_consensus`) across both frozen `2026-02-17` (`83/83` retargets, `251` PoW hashes, `4/4` `BIP-110` windows) and `2026-12-06` (`104/104` retargets, `314` PoW hashes, `19/19` `BIP-110` windows) empirical manifests.

## CHG-20261217-002

```yaml
id: "CHG-20261217-002"
date: "2026-12-17"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core/src/dataset.rs"
  - "programs/rust/powsec-core/src/legacy_v1.rs"
  - "programs/rust/powsec-core/src/lib.rs"
  - "programs/rust/powsec-core/src/scenario.rs"
  - "programs/rust/powsec-core/src/scenario_tests.rs"
  - "programs/rust/powsec-core/tests/m31_legacy_and_calibration.rs"
breaking: false
```

Completes Milestone `M3` Gate `M3.1` in `powsec-core`: adds `legacy_v1` (`load_verified_legacy_v1_baseline`, `verify_provenance_table1_files`, and `parse_provenance_table1_pins`) authenticating `legacy/PROVENANCE.md` Table 1 and all five frozen `v1.2.0` (`DOI: 10.5281/zenodo.18675186`) CSV outputs before RFC 4180 parsing, rejecting symlinks, and reconciling 36-month exit-cascade conservation (`100.00%` function / `99.71%` line coverage), alongside `verify_ex_ante_calibration_scenario` and `load_verified_ex_ante_scenario_file` in `scenario` enforcing strict pre-cutoff (`<= max_cutoff_utc`) empirical six-table coverage (`DatasetTableKind::ALL`).

## CHG-20261217-001

```yaml
id: "CHG-20261217-001"
date: "2026-12-17"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core/src/stage0.rs"
  - "programs/rust/powsec-core/tests/m31_conditioned_stage0.rs"
breaking: false
```

Implements the `M3` Regime 2 conditioned Stage 0 adaptive conjugate Poisson-Gaussian jump-posterior driver (`CONCEPT.md` §§3.1 Table 2, 4.1; Gate `M3.1`) via `ConditionedJumpPosterior`, `evaluate_conditioned_jump_posterior`, `advance_stage0_conditioned_step`, and `advance_stage0_conditioned_step_with_posterior`. Certifies per-observation omitted posterior tail mass in log-space without `1 - CDF` cancellation, returns `SimulationError::PosteriorJumpTruncationExceeded` deterministically when `max_posterior_jump_count` cannot certify `posterior_jump_tail_mass_tol`, enforces zero-probability-safe CDF inversion and exact exchangeable Gaussian jump-mark splitting under $K_{m,0,n}$, and verifies both normative posterior benchmarks alongside Bayesian tower-property moment/covariance and `proptest` suites.

## CHG-20261216-001

```yaml
id: "CHG-20261216-001"
date: "2026-12-16"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust/powsec-core/src/scenario.rs"
  - "programs/rust/powsec-core/src/scenario_tests.rs"
breaking: false
```

Rejects Sobol increments that can round back to their predecessor or overflow. The loader propagates both range endpoints through each chain, and the evaluator checks the actual sum. `ScenarioError::NonRepresentableSobolPositiveIncrement` reports the dimension, predecessor range, increment bounds and half-ULP floor. Regression tests cover interior ties, signed ranges, chained sums, overflow and in-memory edits. The `min_denominator_usd` field documentation now includes its equity-wipeout role.

## CHG-20261215-004

```yaml
id: "CHG-20261215-004"
date: "2026-12-15"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust/powsec-core/src/engine5.rs"
  - "programs/rust/powsec-core/src/orchestrator.rs"
  - "programs/rust/powsec-core/src/scenario.rs"
breaking: false
```

Latches corporate-treasury equity to the absorbing wipeout state (`0.0`) whenever repriced closing equity drops below declared `min_denominator_usd`, bypasses repricing directly once equity is zero while preserving cumulative outflow accounting and senior-secured-first debt settlement, and evaluates overflowing intermediate outflow ratios in log space (`ln(flow) - ln(den)`). Supplements $2^k$ Sobol vertex checks in `scenario.rs` with outward-rounded IEEE-754 interval branch-and-bound continuum certification of nonlinear coupled step-zero fleet-routing share parity, reserving an algorithmic $2^{-36}$ absolute share margin so certification dominates binary64 evaluation error of the runtime loader path (`ScenarioError::UncertifiedSobolConstraintImage` on uncertified tangent or within-margin boundaries), and adds unit regressions covering interior fleet-routing violations, non-underflow wipeout latching, baseline path 3 wipeout classification, the reserved float margin, and extreme small `min_denominator_usd` floors.

## CHG-20261215-003

```yaml
id: "CHG-20261215-003"
date: "2026-12-15"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust/powsec-core/src/engine5.rs"
  - "programs/rust/powsec-core/src/orchestrator.rs"
  - "programs/rust/powsec-core/src/runner.rs"
  - "programs/rust/powsec-core/src/sobol.rs"
breaking: false
```

Applies `libm::log1p` to the passive index outflow ratio and treats zero secondary-market equity as an absorbing state, not a balance-sheet default. Tests cover equity underflow, the denominator floor, velocity-dependent impact, convertible liquidation gates and secured-first repayment. Monte Carlo receipts count wiped-out treasuries per path and affected paths per run. Sobol receipts count affected inner trajectories across all design rows separately from sensitivity indices.

## CHG-20261215-002

```yaml
id: "CHG-20261215-002"
date: "2026-12-15"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust/powsec-core/src/lib.rs"
  - "programs/rust/powsec-core/src/orchestrator.rs"
  - "programs/rust/powsec-core/src/runner.rs"
  - "programs/rust/powsec-core/src/scenario.rs"
  - "programs/rust/powsec-core/src/sobol.rs"
breaking: false
```

Remediates the Milestone `M2` loader, Sobol variance, `libm` determinism, trajectory error-context, and receipt-provenance review findings across `powsec-core`: replaces pairwise Sobol extremum checks in `scenario` with deduplicated joint-vertex enumeration across coupled runtime constraint dependency sets (capped at `2^10` vertices with conservative fail-closed `ScenarioError::SobolCoupledConstraintDimensionLimitExceeded`), replaces ratio-form `log_uniform_interval` interpolation and all remaining production standard `f64` transcendental/rounding calls in `scenario` with overflow-free log-domain `libm` arithmetic, centers pooled replicate and cross-replicate moments in `sobol` on an observed anchor so constant non-binary-exact outputs produce exact `0.0` variance and JSON `null` indices down to `1e-35`, adds `RunProvenance::policy_sha256` (`lib`), and attaches `(path_index, step_index)` diagnostics to trajectory failures via `PathSimulationFailure` and `simulate_single_path_detailed` (`orchestrator`, `runner`, `sobol`; `175/175` unit tests, `11/11` integration and property tests, `21/21` doctests, and `1,088/1,088` clean-tree `powsec-core` slice mutants qualified with `0` missed and `0` timeouts).

## CHG-20261215-001

```yaml
id: "CHG-20261215-001"
date: "2026-12-15"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-core/src/engine2.rs"
  - "programs/rust/powsec-core/src/engine5.rs"
  - "programs/rust/powsec-core/src/orchestrator.rs"
  - "programs/rust/powsec-core/src/stage0.rs"
breaking: false
```

Qualifies `stage0`, `engine2`, `engine5`, and `orchestrator` under `check-deep.sh` (`cargo-mutants` `TST-018` / `TST-028`) with `1,190/1,190` mutants (`1,172` caught, `18` unviable, `0` missed, `0` timeouts): simplifies equivalent revolver, treasury-trigger, margin-breach, and step-duration guards across `engine2`, `engine5`, and `orchestrator` without altering step semantics, and adds exact error-detail, multi-jump Brownian-bridge, window-capacity, and conservation-violation unit tests (`164/164` `powsec-core` unit tests, `11/11` integration and property tests, `20/20` doctests).

## CHG-20261214-004

```yaml
id: "CHG-20261214-004"
date: "2026-12-14"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-core/src/engine1.rs"
  - "programs/rust/powsec-core/src/engine3.rs"
  - "programs/rust/powsec-core/src/engine4.rs"
  - "programs/rust/powsec-core/src/rng.rs"
breaking: false
```

Qualifies `rng`, `engine1`, `engine3`, and `engine4` under `check-deep.sh` (`cargo-mutants` `TST-018` / `TST-028`) with `889/889` mutants (`866` caught, `23` unviable, `0` missed, `0` timeouts): bounds `sample_poisson` `PTRS` rejection iterations by `max_step_rng_words`, extracts bit-identical `PtrsSampler` decision evaluation, removes subsumed finiteness predicates in `engine1`, `engine3`, and `engine4`, and expands exact boundary and reference-oracle unit tests (`147/147` `powsec-core` unit tests, `11/11` integration and property tests, `20/20` doctests).

## CHG-20261214-003

```yaml
id: "CHG-20261214-003"
date: "2026-12-14"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-core/src/dataset.rs"
  - "programs/rust/powsec-core/src/scenario.rs"
  - "programs/rust/powsec-core/src/scenario_schema.rs"
  - "programs/rust/powsec-core/src/sha256.rs"
  - "programs/rust/powsec-core/src/wire_json.rs"
breaking: false
```

Qualifies `sha256`, `wire_json`, `dataset`, `scenario_schema`, and `scenario` under `check-deep.sh` (`cargo-mutants` `TST-018` / `TST-028`) with `868/868` mutants (`808` caught, `60` unviable, `0` missed, `0` timeouts): corrects the lower-tail `exp_m1` sign and upper-tail geometric decay guard in `log_poisson_upper_tail`, removes equivalent boolean/accumulator branches in `sha256` (`ch`, `maj`), `wire_json` (`parse_hex4`), `dataset`, `scenario_schema`, and `scenario`, and expands boundary unit tests (`136/136` `powsec-core` unit tests, `11/11` integration and property tests, `20/20` doctests).

## CHG-20261214-002

```yaml
id: "CHG-20261214-002"
date: "2026-12-14"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/rust/powsec-core/src/lib.rs"
  - "programs/rust/powsec-core/src/runner.rs"
  - "programs/rust/powsec-core/src/sobol.rs"
breaking: false
```

Hardens `lib`, `runner`, and `sobol` for `TST-018` / `TST-028` mutation-testing qualification: bounds Student-$t$ upper-bracket doublings, extracts dedicated `rayon` pool-selection and DLMF §8.17.22 / Modified Lentz underflow helpers, deduplicates Sobol design dimension/sample validation, and adds reference-oracle `ChaCha20` binary-tree Owen-scrambling, exact dyadic `mpmath` quantile, closed-form mixed-null Student-$t$ interval, and positive-estimand CRN mean tests (`0` missed and `0` timed-out mutants across `lib.rs`, `runner.rs`, and `sobol.rs`; `115/115` unit tests, `11/11` integration and property tests, `20/20` doctests).

## CHG-20261214-001

```yaml
id: "CHG-20261214-001"
date: "2026-12-14"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core/Cargo.toml"
  - "programs/rust/powsec-core/README.md"
  - "programs/rust/powsec-core/build.rs"
  - "programs/rust/powsec-core/src/lib.rs"
  - "programs/rust/powsec-core/src/runner.rs"
  - "programs/rust/powsec-core/src/scenario_schema.rs"
  - "programs/rust/powsec-core/src/sobol.rs"
  - "programs/rust/powsec-core/src/sobol_direction_numbers.rs"
  - "programs/rust/powsec-core/src/wire_json.rs"
  - "programs/rust/powsec-core/tests/m24_property_suite.rs"
breaking: false
```

Delivers Gate `M2.4` Slice 1 in `powsec-core` (`CONCEPT.md` §§3.1–3.2; `PSM-REQ-001`, `PSM-REQ-002`, `PSM-REQ-008`): parallel `rayon` Monte Carlo trajectory runner (`runner`) writing preallocated path slots with strict ascending path-index reductions and lowest-index error propagation, bijective `RQMC` Sobol sensitivity analyzer (`sobol`, 64-column Joe & Kuo 2008 Gray-code digital nets, stateless `ChaCha20` binary-tree nested uniform Owen scrambling with zero hard-coded hash constants, Saltelli 2010 first-order and Jansen 1999 total-effect estimators, three-branch mixed-null replicate aggregation, and cancellation-free `libm` Student-$t$ critical quantiles), `RunProvenance` + `WireJsonValue::to_pretty_json` receipt serialization, and `proptest` property verification (`tests/m24_property_suite.rs`; `112/112` unit tests, `11/11` integration and property tests, `20/20` doctests).

## CHG-20261213-004

```yaml
id: "CHG-20261213-004"
date: "2026-12-13"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core/src/engine2.rs"
  - "programs/rust/powsec-core/src/engine5.rs"
  - "programs/rust/powsec-core/src/lib.rs"
  - "programs/rust/powsec-core/src/orchestrator.rs"
  - "programs/rust/powsec-core/src/rng.rs"
  - "programs/rust/powsec-core/src/stage0.rs"
  - "programs/rust/powsec-core/tests/m23_coupled_orchestrator.rs"
breaking: false
```

Completes Gate `M2.3` in `powsec-core` (`CONCEPT.md` §§2.1, 2.2, 2.5, 2.7, 3.1–3.2; `PSM-REQ-001`, `PSM-REQ-002`, `PSM-REQ-004`, `PSM-REQ-005`, `PSM-REQ-007`): Stage 0 bivariate Merton jump-diffusion and jump-time-segmented Brownian-bridge excursion driver (`stage0`), Stage 3 deterministic miner balance-sheet accounting, three PPA curtailment modes, credit-covenant revolver gating, and post-retarget expected-revenue dispatch with restart from $H_t = 0$ (`engine2`), Stage 5 closed stock-and-flow Spot ETF/basis/corporate-treasury/derivatives/OTC cascades, continuous-time zero-order-hold Ornstein-Uhlenbeck temporary price impact, zero-eligible-volume execution price fallback, execution-shortfall permanent insolvency, and post-settlement active-fleet and pool-routing commits (`engine5`), and the full six-stage single-path coupled orchestrator and runtime conservation auditor (`orchestrator`, `tests/m23_coupled_orchestrator.rs`; `90/90` unit tests, `7/7` coupled integration tests, `16/16` doctests).

## CHG-20261213-003

```yaml
id: "CHG-20261213-003"
date: "2026-12-13"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core/Cargo.toml"
  - "programs/rust/powsec-core/README.md"
  - "programs/rust/powsec-core/src/engine1.rs"
  - "programs/rust/powsec-core/src/engine3.rs"
  - "programs/rust/powsec-core/src/engine4.rs"
  - "programs/rust/powsec-core/src/lib.rs"
  - "programs/rust/powsec-core/src/rng.rs"
  - "programs/rust/powsec-core/tests/m22_coupled_pipeline.rs"
breaking: false
```

Completes Gate `M2.2` in `powsec-core` (`CONCEPT.md` §§2.1, 2.3, 2.4, 2.6, 3.1; `PSM-REQ-001`, `PSM-REQ-002`, `PSM-REQ-004`, `PSM-REQ-006`, `PSM-REQ-008`): domain-separated `(path, stage, step)` Bernstein `ChaCha20Rng` streams (`rng`, $K_{m,s,n}$ and $K_{\text{sobol},r}$, `max_step_rng_words` enforcement via `SimulationError::StepRngWordBudgetExceeded`, and pure-Rust `libm`-backed samplers including exact cancellation-free Hörmann `PTRS` Poisson sampling), Stage 1 discrete DAA and conditional exponential block arrival splitting (`engine1`, zero-hashrate halt, multi-retarget clamps, `minimum_difficulty_floor`, `SimulationError::StepBlockBudgetExceeded`, and single-regime security metrics), Stage 2 fluid-weight priority fee clearing (`engine4`, ordered Poisson arrivals, one-time disallowed-inscription backlog purge at $\Lambda^{\text{sf}}: 0 \to 1$, head-of-line monetary preservation and inscription-first mempool eviction, `sat/vB` fee revenues, and zero-block fee EMA persistence), Stage 4 pool governance (`engine3`, dynamic cohort-to-pool routing, all-template Stratum V2 + pool entity `HHI` bounds, $\operatorname{NC}_{51\%}$, censorship probabilities, unit-simplex-clamped $S^{\text{sig}}_t \le 1.0$, and intra-step multi-block absorbing soft-fork lock-in), and coupled multi-stage scenario integration tests (`64/64` unit tests, `2/2` integration tests, `9/9` doctests).

## CHG-20261213-002

```yaml
id: "CHG-20261213-002"
date: "2026-12-13"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core/src/lib.rs"
  - "programs/rust/powsec-core/src/scenario.rs"
  - "programs/rust/powsec-core/src/scenario_schema.rs"
  - "programs/rust/powsec-core/src/scenario_tests.rs"
breaking: false
```

Adds `scenario_schema` and `scenario` to `powsec-core`, completing Gate `M2.1` (`SCENARIO-CONTRACT.md` §§1–2, `PSM-REQ-002`, `PSM-REQ-008`): metadata-driven `scenario.schema.json` (`0.5.0`) validation with zero hard-coded tuning constants, typed `171`-parameter `ScenarioConfig` decoding, checked Monte Carlo and RQMC Sobol evaluation budgets, canonical loader normalization of tolerance-perturbed routing and nominal shares (`1 + 5e-7`), step-zero routed share parity, log-space unconditional Poisson tail verification, RFC 6901 `sobol_dimensions[]` resolution and chain-extremum image validity, and SHA-256 dataset manifest binding (`31/31` unit tests, `3/3` doctests, `99.42%` function / `91.22%` line coverage).

## CHG-20261213-001

```yaml
id: "CHG-20261213-001"
date: "2026-12-13"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core/src/dataset.rs"
  - "programs/rust/powsec-core/src/lib.rs"
  - "programs/rust/powsec-core/src/sha256.rs"
  - "programs/rust/powsec-core/src/wire_json.rs"
breaking: false
```

Adds Gate `M2.1` foundational modules to `powsec-core`: pure safe-Rust FIPS 180-4 SHA-256 (`sha256`), an RFC 8259 UTF-8 wire-JSON parser rejecting duplicate object keys and fractional float tokens on exact integer fields (`wire_json`, `SCENARIO-CONTRACT.md` §1.1), and `dataset-manifest.schema.json` raw-file SHA-256 verification with exact pinned table `schema_version` compatibility and Table 4 capability/`BIP-110` cross-record checks (`dataset`, `OI-20261213-01`).

## CHG-20261206-001

```yaml
id: "CHG-20261206-001"
date: "2026-12-06"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Initialized `powsec-core` with configuration-driven protocol difficulty-epoch validation, vulnerability-window dilation, and consensus clamp primitives (`PSM-REQ-001`, `PSM-REQ-004`).
