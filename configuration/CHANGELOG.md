---
title: "PoW Security Models configuration changelog"
document_type: "changelog"
status: "current"
version: "0.19.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-30"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models configuration changelog

This changelog records intentional changes in `configuration/` and their consequences.

## CHG-20261230-001

```yaml
id: "CHG-20261230-001"
date: "2026-12-30"
author: "Ingo Giebel"
category: "test"
scope:
  - "configuration/mutation-policy.json"
breaking: false
```

Adds `coupled_nn_learning` to the `rng` scope so the learner stream is exercised. Gives CLI-inclusive mutation tests 600 seconds and budgets six workers, three build jobs and three test threads per worker.

## CHG-20261229-002

```yaml
id: "CHG-20261229-002"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "configuration/backtest-policy.schema.json"
breaking: false
```

Tightens `scorecard.legacy_cascade_conservation_abs_tol` in `configuration/backtest-policy.schema.json` from inclusive `maximum: 1.0` to `exclusiveMaximum: 1.0` (narrowing the schema interval to `(0, 1)`) so the strict `< 1.0` upper bound matches the runtime check.

## CHG-20261229-001

```yaml
id: "CHG-20261229-001"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "configuration/backtest-policy.schema.json"
breaking: false
```

Requires a retarget interval of at least two blocks and caps the BIP-110 threshold at 52,560 blocks. Documents the additional limit imposed by the configured signaling period.

## CHG-20261228-001

```yaml
id: "CHG-20261228-001"
date: "2026-12-28"
author: "Ingo Giebel"
category: "fix"
scope:
  - "configuration/backtest-policy.schema.json"
breaking: false
```

Aligns the backtest schema’s upper bound on BIP-110 signaling with the runtime validation rule.

## CHG-20261227-002

```yaml
id: "CHG-20261227-002"
date: "2026-12-27"
author: "Ingo Giebel"
category: "fix"
scope:
  - "configuration/scenario.schema.json"
breaking: false
```

Bounds `signaling_window_blocks` to `[1, 52560]` and `initial_signaled_blocks_in_window` to `[0, 52560]` in `scenario.schema.json`, about one nominal year of blocks, so a valid scenario can no longer allocate an unbounded rolling signaling window; existing scenarios and fixtures stay at `2016`.

## CHG-20261227-001

```yaml
id: "CHG-20261227-001"
date: "2026-12-27"
author: "Ingo Giebel"
category: "config"
scope:
  - "configuration/coupled-nn-policy.json"
  - "configuration/coupled-nn-policy.schema.json"
  - "configuration/mutation-policy.json"
  - "configuration/fixtures"
  - "configuration/README.md"
breaking: true
```

Upgrades [coupled-nn-policy.schema.json](coupled-nn-policy.schema.json) and [coupled-nn-policy.json](coupled-nn-policy.json) to `schema_version: "0.2.0"`, replacing boolean `normalize` with explicit `propagation_mode` (`saturating_divisive`, `constant_sum`, `row_l1_contraction`, `unnormalized`), adding `contraction_rho`, `hold_on_unsettled`, `grace_cycles`, `oof_folds`, `oof_embargo_sessions`, `teacher_mode` (`single_day`, `bellman_dp`), `bellman_discount`, `bellman_horizon_sessions`, `online_feedback_mode` (`relative_hold_regret`, `loss_only`), `l2_cache_budget_bytes`, `almeida_pineda_eval_samples`, `almeida_pineda_max_ticks`, and `permute_targets`, setting primary training to the complete unmasked `2015-01-02..2019-12-31` window with capacity selected strictly in nested pre-2020 validation, and registering `coupled_nn*.rs` (new `coupled-nn` scope) and `coupled_nn_cmd.rs` (inside `powsec-cli`) in [mutation-policy.json](mutation-policy.json).

## CHG-20261226-001

```yaml
id: "CHG-20261226-001"
date: "2026-12-26"
author: "Ingo Giebel"
category: "config"
scope:
  - "configuration/coupled-nn-policy.json"
  - "configuration/coupled-nn-policy.schema.json"
  - "configuration/fixtures"
breaking: false
```

Adds a closed policy for two sparse recurrent networks. Graph sizes, learning rates, normalization, timing, trading costs and seed are explicit; no existing scenario or CLI policy changes.

## CHG-20261225-002

```yaml
id: "CHG-20261225-002"
date: "2026-12-25"
author: "Ingo Giebel"
category: "config"
scope:
  - "configuration/scenario.schema.json"
  - "configuration/fixtures"
breaking: false
```

Extends the scenario schema with four optional fields. Existing scenarios need no migration. Adds positive and negative schema fixtures.

## CHG-20261225-001

```yaml
id: "CHG-20261225-001"
date: "2026-12-25"
author: "Ingo Giebel"
category: "config"
scope:
  - "configuration/mutation-policy.json"
breaking: false
```

Updates [mutation-policy.json](mutation-policy.json) for the Milestone `M5` (`v2.2.0`) development cycle (`policy_id: "powsec-models-v2-2-mutation-policy"`, `previous_release_tag: "v2.1.0"`, `target_release_tag: "v2.2.0"`).

## CHG-20261223-001

```yaml
id: "CHG-20261223-001"
date: "2026-12-23"
author: "Ingo Giebel"
category: "config"
scope:
  - "configuration/backtest-policy.json"
  - "configuration/fixtures"
breaking: false
```

Points the backtest policy and its fixtures to the corrected evaluation manifest `empirical-m3-eval-20261206-r2`. All thresholds, seeds and windows are unchanged.

## CHG-20261221-003

```yaml
id: "CHG-20261221-003"
date: "2026-12-21"
author: "Ingo Giebel"
category: "config"
scope:
  - "configuration/mutation-policy.json"
breaking: false
```

Registers `m34_backtest_properties` in `test_targets` (sorted and deduplicated, validated against `mutation-policy.schema.json`) for scopes `lib`, `sha256`, `wire-json`, `rng`, `scenario`, `scenario-schema`, `stage0`, `consensus`, `scoring`, `inference`, `ablation`, and `early-warning`, and narrows `powsec-core` internal M3 scopes from setup-only blanket workspace test binaries down to `--lib` plus their concretely affected contract, caller-verification, and property integration suites (`include_workspace_cli_tests` retained on cross-crate foundation and CLI digest-verifying scopes `lib`, `sha256`, `wire-json`, `rng`, `scenario-schema`, `sobol`, and `runner`).

## CHG-20261221-002

```yaml
id: "CHG-20261221-002"
date: "2026-12-21"
author: "Ingo Giebel"
category: "feature"
scope:
  - "configuration/README.md"
  - "configuration/backtest-policy.json"
  - "configuration/backtest-policy.schema.json"
  - "configuration/fixtures"
  - "configuration/mutation-policy.json"
breaking: false
```

Adds `backtest-policy.schema.json` (`0.1.0`), `backtest-policy.json`, and positive/negative `ENG-036` polarity fixtures in `configuration/fixtures/` (`valid-backtest-policy.json`, `invalid-backtest-policy-unknown-property.json`, `invalid-backtest-policy-bad-alpha.json`) governing `powsec-cli backtest` with zero hard-coded domain or plotting constants (`PSM-REQ-002`), and registers `backtest.rs`, `backtest_policy.rs`, and `backtest_svg.rs` under the `powsec-cli` scope of `mutation-policy.json` (`34` production Rust source files covered).

## CHG-20261221-001

```yaml
id: "CHG-20261221-001"
date: "2026-12-21"
author: "Ingo Giebel"
category: "feature"
scope:
  - "configuration/README.md"
  - "configuration/mutation-policy.json"
  - "configuration/mutation-policy.schema.json"
  - "configuration/fixtures"
breaking: false
```

Adds `mutation-policy.schema.json` (`0.1.0`), `mutation-policy.json`, and positive/negative `ENG-036` fixtures in `configuration/fixtures/` so `programs/shell/check-deep.sh` runs change-scoped and affected-test `cargo-mutants` qualification (`--changed-since v2.0.0`, `nextest`, disjoint scopes covering all `31` production Rust source files across `powsec-core` and `powsec-cli`, excluding `scenario_tests.rs` as test-only) with zero hard-coded scope lists (`PSM-REQ-002`).

## CHG-20261217-001

```yaml
id: "CHG-20261217-001"
date: "2026-12-17"
author: "Ingo Giebel"
category: "feature"
scope:
  - "configuration/README.md"
  - "configuration/ex-ante-bitcoin-20260217.json"
breaking: false
```

Adds `ex-ante-bitcoin-20260217.json`, the strict pre-cutoff (`<= 2026-02-17T23:59:59Z`) ex-ante Bitcoin calibration scenario configuration for Milestone `M3` Regime 2 structural hindcasts (`2026-02-18` through `2026-12-06`, `292.0` days), pinned exclusively to `data/empirical-v1-cutoff-20260217-manifest.json` (`f0207d84680acd1e7dfba7b410aada4b792554f49fc482cee9db564afe4f469a`) with zero post-cutoff look-ahead.

## CHG-20261214-001

```yaml
id: "CHG-20261214-001"
date: "2026-12-14"
author: "Ingo Giebel"
category: "feature"
scope:
  - "configuration/README.md"
  - "configuration/cli-runtime-policy.json"
  - "configuration/cli-runtime-policy.schema.json"
  - "configuration/fixtures"
breaking: false
```

Added `cli-runtime-policy.schema.json` (`0.1.0`), `cli-runtime-policy.json`, and positive/negative `ENG-036` fixtures in `configuration/fixtures/` so `powsec-cli` loads every JSON depth limit, signaling-share tolerance, `rayon` thread-pool policy, conservation tolerance, and RQMC Sobol confidence level from validated configuration with zero hard-coded tuning literals (`PSM-REQ-002`).

## CHG-20261206-006

```yaml
id: "CHG-20261206-006"
date: "2026-12-06"
author: "Ingo Giebel"
category: "fix"
scope:
  - "configuration/scenario.schema.json"
  - "configuration/baseline-bitcoin-2026.json"
breaking: false
```

Updated `scenario.schema.json` (`0.5.0`) descriptions for `max_posterior_jump_count` and `posterior_jump_tail_mass_tol` to specify adaptive per-observation conditional posterior tail certification (`B_bar_N / (A_N(y_t) + B_bar_N) <= posterior_jump_tail_mass_tol`) up to hard cap `N_J_max`, and raised `baseline-bitcoin-2026.json` `max_posterior_jump_count` from `32` to `64`.

## CHG-20261206-005

```yaml
id: "CHG-20261206-005"
date: "2026-12-06"
author: "Ingo Giebel"
category: "fix"
scope:
  - "configuration/scenario.schema.json"
  - "configuration/baseline-bitcoin-2026.json"
  - "configuration/fixtures"
breaking: true
```

Upgraded `scenario.schema.json` to `schema_version: "0.5.0"` (adding required `simulation.max_blocks_per_step`, `simulation.max_step_rng_words`, `exogenous_factors.max_posterior_jump_count`, and `exogenous_factors.posterior_jump_tail_mass_tol`, clarifying `sobol_scramble_replicates` conditional mixed-null RQMC semantics, and declaring `1/day` units on `permanent_impact_gamma`), updated `baseline-bitcoin-2026.json` (`sobol_scramble_replicates: 8`, `sobol_samples: 32`, `max_blocks_per_step: 100000`, `max_step_rng_words: 1048576`, `max_posterior_jump_count: 32`, `posterior_jump_tail_mass_tol: 1e-12`), and updated `configuration/fixtures/` (`0.3.0`, `2` valid, `9` negative).

## CHG-20261206-004

```yaml
id: "CHG-20261206-004"
date: "2026-12-06"
author: "Ingo Giebel"
category: "fix"
scope:
  - "configuration/scenario.schema.json"
  - "configuration/baseline-bitcoin-2026.json"
  - "configuration/fixtures"
breaking: true
```

Upgraded `scenario.schema.json` to `schema_version: "0.4.0"` (`slug_id`/`hex64`/`manifest_rel_path` with `[\r\n]` exclusion, checked per-mode `max_mc_step_evaluations`/`max_sobol_step_evaluations`, `sobol_scramble_replicates`, `sobol_dimensions[]` with `allOf` lower-bound positivity, unconditional 64-hex `dataset_manifest_sha256` + `dataset_manifest_path`, `cohorts.contains` $H_0 > 0$ guard, and cohort `template_entity_id`/`is_dispersed_fleet_bucket`), updated `baseline-bitcoin-2026.json` pinned to `data/synthetic-baseline-manifest.json`, and updated `configuration/fixtures/` (`2` valid, `9` negative).

## CHG-20261206-003

```yaml
id: "CHG-20261206-003"
date: "2026-12-06"
author: "Ingo Giebel"
category: "fix"
scope:
  - "configuration/scenario.schema.json"
  - "configuration/baseline-bitcoin-2026.json"
  - "configuration/fixtures"
  - "configuration/README.md"
breaking: true
```

Upgraded `scenario.schema.json` to `schema_version: "0.3.0"` (pinned `$schema` enum, exact 64-hex lengths, power-of-two `sobol_samples`, `allOf` conditionals, and complete five-engine zero-magic-number parameterization), recalibrated stationary `baseline-bitcoin-2026.json` (`1,150.0 EH/s` installed / `980.0 EH/s` active with step-zero `pool_routing_weights` matching `pools[].nominal_share`), added `configuration/fixtures/` (`2` valid and `7` invalid fixtures under `ENG-036`), and updated `configuration/README.md` (`0.2.0`).

## CHG-20261206-002

```yaml
id: "CHG-20261206-002"
date: "2026-12-06"
author: "Ingo Giebel"
category: "fix"
scope:
  - "configuration/scenario.schema.json"
breaking: false
```

Bounded `epoch_blocks` and `confirmation_depth_blocks` at `4294967295` (`u32::MAX`) so structurally valid scenarios fit Rust `u32` schedule fields (`review-20261206-02` `F-08`).

## CHG-20261206-001

```yaml
id: "CHG-20261206-001"
date: "2026-12-06"
author: "Ingo Giebel"
category: "feature"
scope:
  - "configuration"
breaking: false
```

Added `scenario.schema.json` (JSON Schema Draft 2020-12) and `baseline-bitcoin-2026.json` specifying zero-magic-number scenario configurations across all five coupled `v2.0` engines.
