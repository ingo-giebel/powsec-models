---
title: "PoW Security Models scenario schema fixtures"
document_type: "readme"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-06"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models scenario schema fixtures

This directory holds positive and negative JSON fixture instances bound to [scenario.schema.json](../scenario.schema.json) (`schema_version: "0.3.0"`) via `schema_fixtures` in [project-manifest.json](../../project-manifest.json) under rule `ENG-036`. Every fixture uses a URN `$schema` identifier so `ENG-036` validates each fixture strictly according to its `valid` or `invalid` list membership.

## 1. Contents

Table 1 maps every file in this directory to its validation polarity and tested invariant.

**Table 1.** Scenario schema fixture directory contents. `Entry` links the file, and `Responsibility` states its polarity (`valid` or `invalid`) and tested rule.

| Entry | Responsibility |
|---|---|
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
| [valid-calm-stationary-no-treasury.json](valid-calm-stationary-no-treasury.json) | Valid fixture: active cohorts (`1.0`), `temporary_reversion_rate_per_day = 0.0`, SHA-256-pinned manifest, and disabled `corporate_treasuries: []` |
| [invalid-avoided-tariff-with-credit.json](invalid-avoided-tariff-with-credit.json) | Invalid fixture: violates `allOf` conditional banning positive `curtailment_credit_usd_per_mwh` under `avoided_tariff_only` |
| [invalid-epoch-blocks-u32-overflow.json](invalid-epoch-blocks-u32-overflow.json) | Invalid fixture: violates `u32::MAX` upper bound (`epoch_blocks = 4294967296`) |
| [invalid-eviction-below-block-weight.json](invalid-eviction-below-block-weight.json) | Invalid fixture: violates `allOf` conditional requiring `mempool_eviction_limit_wu >= 4000000` when `block_weight_limit_wu >= 4000000` |
| [invalid-seed-trailing-newline.json](invalid-seed-trailing-newline.json) | Invalid fixture: violates exact 64-hex `seed_hex` length (`minLength`/`maxLength` 64) due to trailing newline |
| [invalid-sobol-non-power-of-two.json](invalid-sobol-non-power-of-two.json) | Invalid fixture: violates power-of-two `sobol_samples` enumeration (`sobol_samples = 1000`) |
| [invalid-unknown-cohort-property.json](invalid-unknown-cohort-property.json) | Invalid fixture: violates closed object policy (`additionalProperties: false`) via extra `magic_constant` key in `cohorts[0]` |
| [invalid-wrong-schema-id.json](invalid-wrong-schema-id.json) | Invalid fixture: violates pinned `$schema` enum via `"urn:example:unrelated-schema"` |
