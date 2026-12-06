---
title: "PoW Security Models configuration changelog"
document_type: "changelog"
status: "current"
version: "0.4.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-06"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models configuration changelog

This changelog records intentional changes in `configuration/` and their consequences.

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
