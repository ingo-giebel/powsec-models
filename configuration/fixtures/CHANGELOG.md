---
title: "PoW Security Models scenario schema fixtures changelog"
document_type: "changelog"
status: "current"
version: "0.11.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models scenario schema fixtures changelog

This changelog records intentional changes in `configuration/fixtures/` and their consequences.

## CHG-20261227-002

```yaml
id: "CHG-20261227-002"
date: "2026-12-27"
author: "Ingo Giebel"
category: "test"
scope:
  - "configuration/fixtures/invalid-signaling-window-too-large.json"
  - "configuration/fixtures/README.md"
breaking: false
```

Adds the negative scenario fixture `invalid-signaling-window-too-large.json` (`signaling_window_blocks = 52561`), registered under the `invalid` list of `configuration/scenario.schema.json` in `project-manifest.json` and rejected by the `powsec-core` scenario tests, raising the negative fixtures to `16`.

## CHG-20261227-001

```yaml
id: "CHG-20261227-001"
date: "2026-12-27"
author: "Ingo Giebel"
category: "test"
scope:
  - "configuration/fixtures/coupled-nn-small.json"
  - "configuration/fixtures/README.md"
breaking: true
```

Updates `coupled-nn-small.json` to `schema_version: "0.2.0"` with `saturating_divisive` propagation, grace period, L2 cache budget, and Almeida-Pineda equilibrium check parameters for Rust unit and CLI integration tests.

## CHG-20261226-001

```yaml
id: "CHG-20261226-001"
date: "2026-12-26"
author: "Ingo Giebel"
category: "test"
scope:
  - "configuration/fixtures/coupled-nn-small.json"
  - "configuration/fixtures/coupled-nn.csv"
breaking: false
```

Adds a synthetic panel and small neural policy for fast chronological CLI, ledger and feature tests.

## CHG-20261225-001

```yaml
id: "CHG-20261225-001"
date: "2026-12-25"
author: "Ingo Giebel"
category: "config"
scope:
  - "configuration/fixtures/valid-signed-etf-miner-band.json"
  - "configuration/fixtures/invalid-negative-miner-band.json"
  - "configuration/fixtures/invalid-negative-etf-inflow.json"
breaking: false
```

Adds one valid two-sided ETF and dispersed miner scenario and two negative `ENG-036` cases for negative inflow sensitivity and tariff half-width.

## CHG-20261223-001

```yaml
id: "CHG-20261223-001"
date: "2026-12-23"
author: "Ingo Giebel"
category: "test"
scope:
  - "configuration/fixtures"
breaking: false
```

Points the three backtest-policy fixtures to the corrected evaluation manifest `empirical-m3-eval-20261206-r2`.

## CHG-20261221-002

```yaml
id: "CHG-20261221-002"
date: "2026-12-21"
author: "Ingo Giebel"
category: "feature"
scope:
  - "configuration/fixtures/README.md"
  - "configuration/fixtures/invalid-backtest-policy-bad-alpha.json"
  - "configuration/fixtures/invalid-backtest-policy-unknown-property.json"
  - "configuration/fixtures/valid-backtest-policy.json"
breaking: false
```

Adds `valid-backtest-policy.json`, `invalid-backtest-policy-unknown-property.json`, and `invalid-backtest-policy-bad-alpha.json` bound to `urn:powsec-models:schema:backtest-policy:1` (`ENG-036`).

## CHG-20261221-001

```yaml
id: "CHG-20261221-001"
date: "2026-12-21"
author: "Ingo Giebel"
category: "feature"
scope:
  - "configuration/fixtures/README.md"
  - "configuration/fixtures/invalid-mutation-policy-empty-scopes.json"
  - "configuration/fixtures/invalid-mutation-policy-unknown-property.json"
  - "configuration/fixtures/valid-mutation-policy.json"
breaking: false
```

Adds `valid-mutation-policy.json`, `invalid-mutation-policy-unknown-property.json`, and `invalid-mutation-policy-empty-scopes.json` bound to `urn:powsec-models:schema:mutation-policy:1` (`ENG-036`).

## CHG-20261214-001

```yaml
id: "CHG-20261214-001"
date: "2026-12-14"
author: "Ingo Giebel"
category: "feature"
scope:
  - "configuration/fixtures/README.md"
  - "configuration/fixtures/invalid-cli-runtime-policy-bad-confidence.json"
  - "configuration/fixtures/invalid-cli-runtime-policy-unknown-property.json"
  - "configuration/fixtures/valid-cli-runtime-policy.json"
breaking: false
```

Added `valid-cli-runtime-policy.json`, `invalid-cli-runtime-policy-bad-confidence.json`, and `invalid-cli-runtime-policy-unknown-property.json` bound to `urn:powsec-models:schema:cli-runtime-policy:1` (`ENG-036`).

## CHG-20261206-003

```yaml
id: "CHG-20261206-003"
date: "2026-12-06"
author: "Ingo Giebel"
category: "fix"
scope:
  - "configuration/fixtures"
breaking: true
```

Upgraded `valid-calm-stationary-no-treasury.json` to `schema_version: "0.5.0"` (`max_blocks_per_step: 10000`, `max_step_rng_words: 65536`, `max_posterior_jump_count: 32`, `posterior_jump_tail_mass_tol: 1e-12`), regenerated all `9` negative fixtures against `0.5.0` so each fails exclusively on its single targeted rule, and updated `configuration/fixtures/README.md` (`0.3.0`).

## CHG-20261206-002

```yaml
id: "CHG-20261206-002"
date: "2026-12-06"
author: "Ingo Giebel"
category: "fix"
scope:
  - "configuration/fixtures"
breaking: true
```

Upgraded `valid-calm-stationary-no-treasury.json` to `schema_version: "0.4.0"` as a fast runnable MC + Sobol fixture pinned to `data/synthetic-baseline-manifest.json`, regenerated all `7` existing negative fixtures against `0.4.0` so each fails exclusively on its single targeted rule, added `invalid-scenario-id-trailing-newline.json` and `invalid-all-cohorts-inactive.json`, and updated `configuration/fixtures/README.md` (`0.2.0`).

## CHG-20261206-001

```yaml
id: "CHG-20261206-001"
date: "2026-12-06"
author: "Ingo Giebel"
category: "feature"
scope:
  - "configuration/fixtures"
breaking: false
```

Initialized the positive and negative Draft 2020-12 scenario validation fixture suite bound to `configuration/scenario.schema.json` (`0.3.0`) under `ENG-036` (`review-20261206-01` `F-10`, `review-20261206-02` `F-05`).
