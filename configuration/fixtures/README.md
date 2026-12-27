---
title: "PoW Security Models scenario schema fixtures"
document_type: "readme"
status: "current"
version: "0.10.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models scenario schema fixtures

This directory holds positive and negative JSON fixture instances bound to [scenario.schema.json](../scenario.schema.json) (`schema_version: "0.5.0"`), [cli-runtime-policy.schema.json](../cli-runtime-policy.schema.json) (`schema_version: "0.1.0"`), [coupled-nn-policy.schema.json](../coupled-nn-policy.schema.json) (`schema_version: "0.2.0"`), [mutation-policy.schema.json](../mutation-policy.schema.json) (`schema_version: "0.1.0"`), and [backtest-policy.schema.json](../backtest-policy.schema.json) (`schema_version: "0.1.0"`) via `schema_fixtures` in [project-manifest.json](../../project-manifest.json) under rule `ENG-036`. The checker validates `11` valid instances including the top-level scenarios and default policies, and `17` negative fixtures.

## 1. Contents

Table 1 maps every file in this directory to its validation polarity and tested invariant.

**Table 1.** Scenario schema fixture directory contents. `Entry` links the file, and `Responsibility` states its polarity (`valid` or `invalid`) and tested rule.

| Entry | Responsibility |
|---|---|
| [coupled-nn-small.json](coupled-nn-small.json) | Valid `0.2.0` neural policy for Rust CLI and learning tests |
| [coupled-nn.csv](coupled-nn.csv) | Synthetic two-part session panel with an unavailable initial Bitcoin level |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
| [valid-backtest-policy.json](valid-backtest-policy.json) | Valid backtest policy fixture: fast CI defaults (`16` hindcast paths, `8` ablation paths, `128` bootstrap replications) |
| [valid-calm-stationary-no-treasury.json](valid-calm-stationary-no-treasury.json) | Valid scenario fixture: fast MC + Sobol (`84` steps, `4` dims), active cohorts (`1.0`), `kappa_rev = 0.0`, pinned manifest, `corporate_treasuries: []` |
| [valid-cli-runtime-policy.json](valid-cli-runtime-policy.json) | Valid CLI runtime policy fixture: bounded two-thread Rayon pool and strict conservation tolerances |
| [valid-mutation-policy.json](valid-mutation-policy.json) | Valid mutation policy fixture: single `alignment` scope using `nextest` with `scenario_tests.rs` excluded as test-only |
| [valid-signed-etf-miner-band.json](valid-signed-etf-miner-band.json) | Valid scenario fixture: bounded ETF creation, proportional redemption and dispersed tariffs |
| [invalid-all-cohorts-inactive.json](invalid-all-cohorts-inactive.json) | Invalid scenario fixture: violates `cohorts.contains` $H_0 > 0$ guard (`initial_active_fraction = 0.0` on all cohorts) |
| [invalid-avoided-tariff-with-credit.json](invalid-avoided-tariff-with-credit.json) | Invalid scenario fixture: violates `allOf` conditional banning positive `curtailment_credit_usd_per_mwh` under `avoided_tariff_only` |
| [invalid-backtest-policy-bad-alpha.json](invalid-backtest-policy-bad-alpha.json) | Invalid backtest policy fixture: violates `exclusiveMaximum: 1.0` on `scorecard.bootstrap_ci_alpha` (`1.0`) |
| [invalid-backtest-policy-unknown-property.json](invalid-backtest-policy-unknown-property.json) | Invalid backtest policy fixture: violates `additionalProperties: false` via extra `unexpected_backtest_knob` property |
| [invalid-cli-runtime-policy-bad-confidence.json](invalid-cli-runtime-policy-bad-confidence.json) | Invalid CLI policy fixture: violates `exclusiveMaximum: 1.0` on `sobol_confidence_level` (`1.0`) |
| [invalid-cli-runtime-policy-unknown-property.json](invalid-cli-runtime-policy-unknown-property.json) | Invalid CLI policy fixture: violates `additionalProperties: false` via extra `unexpected_tuning_knob` property |
| [invalid-coupled-nn-policy-zero-learning-rate.json](invalid-coupled-nn-policy-zero-learning-rate.json) | Invalid neural policy: zero `nn1_learning_rate` disables learning and violates the positive lower bound |
| [invalid-epoch-blocks-u32-overflow.json](invalid-epoch-blocks-u32-overflow.json) | Invalid fixture: violates `u32::MAX` upper bound (`epoch_blocks = 4294967296`) |
| [invalid-eviction-below-block-weight.json](invalid-eviction-below-block-weight.json) | Invalid fixture: violates `allOf` conditional requiring `mempool_eviction_limit_wu >= 4000000` when `block_weight_limit_wu >= 4000000` |
| [invalid-mutation-policy-empty-scopes.json](invalid-mutation-policy-empty-scopes.json) | Invalid mutation policy fixture: violates `minItems: 1` on `scopes` (`[]`) |
| [invalid-mutation-policy-unknown-property.json](invalid-mutation-policy-unknown-property.json) | Invalid mutation policy fixture: violates `additionalProperties: false` via extra `unexpected_policy_field` property |
| [invalid-negative-etf-inflow.json](invalid-negative-etf-inflow.json) | Invalid scenario fixture: negative ETF creation sensitivity |
| [invalid-negative-miner-band.json](invalid-negative-miner-band.json) | Invalid scenario fixture: negative tariff half-width |
| [invalid-scenario-id-trailing-newline.json](invalid-scenario-id-trailing-newline.json) | Invalid fixture: violates `"not": { "pattern": "[\\r\\n]" }` on `scenario_id` (`"abc\n"`) |
| [invalid-seed-trailing-newline.json](invalid-seed-trailing-newline.json) | Invalid fixture: violates exact 64-hex `seed_hex` length (`minLength`/`maxLength` 64) and newline exclusion due to trailing newline |
| [invalid-signaling-window-too-large.json](invalid-signaling-window-too-large.json) | Invalid scenario fixture: violates `maximum: 52560` upper bound on `signaling_window_blocks` (`52561`) |
| [invalid-sobol-non-power-of-two.json](invalid-sobol-non-power-of-two.json) | Invalid fixture: violates power-of-two `sobol_samples` enumeration (`sobol_samples = 1000`) |
| [invalid-unknown-cohort-property.json](invalid-unknown-cohort-property.json) | Invalid fixture: violates closed object policy (`additionalProperties: false`) via extra `magic_constant` key in `cohorts[0]` |
| [invalid-wrong-schema-id.json](invalid-wrong-schema-id.json) | Invalid fixture: violates pinned `$schema` enum via `"urn:example:unrelated-schema"` |
