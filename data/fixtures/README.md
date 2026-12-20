---
title: "PoW Security Models empirical dataset schema fixtures"
document_type: "readme"
status: "current"
version: "0.5.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-20"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models empirical dataset schema fixtures

This directory holds positive and negative JSON validation fixtures bound to [dataset-manifest.schema.json](../dataset-manifest.schema.json), [btc-consensus-epochs.schema.json](../btc-consensus-epochs.schema.json), [btc-spot-and-ai-index-daily.schema.json](../btc-spot-and-ai-index-daily.schema.json), [public-miners-filings.schema.json](../public-miners-filings.schema.json), [mining-pools-and-bip110.schema.json](../mining-pools-and-bip110.schema.json), [etf-and-cme-flows.schema.json](../etf-and-cme-flows.schema.json), [corporate-treasuries-mnav.schema.json](../corporate-treasuries-mnav.schema.json), and [cftc-cot-releases.schema.json](../cftc-cot-releases.schema.json) via `schema_fixtures` in [project-manifest.json](../../project-manifest.json) under rule `ENG-036` (`PSM-REQ-008`). Every fixture uses a URN `$schema` identifier so `ENG-036` validates each instance strictly according to its `valid` or `invalid` fixture registration (`8` positive fixtures and `18` single-violation negative fixtures).

## 1. Contents

Table 1 maps every file in this directory to its validation polarity and tested Draft 2020-12 invariant.

**Table 1.** Empirical dataset schema fixture directory contents. `Entry` links the file in alphabetical order, and `Responsibility` states its polarity (`valid` or `invalid`) and tested contract rule.

| Entry | Responsibility |
|---|---|
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
| [invalid-btc-consensus-epochs-incomplete-with-timespan.json](invalid-btc-consensus-epochs-incomplete-with-timespan.json) | Invalid fixture: violates `epoch_record` `if/then/else` by setting integer `pow_cpp_timespan_seconds` when `is_complete_epoch` is `false` |
| [invalid-btc-consensus-epochs-unaligned-start-height.json](invalid-btc-consensus-epochs-unaligned-start-height.json) | Invalid fixture: violates `start_height` `multipleOf: 2016` consensus retarget boundary (`start_height = 838657`) |
| [invalid-btc-spot-and-ai-index-daily-closed-market-nonnull.json](invalid-btc-spot-and-ai-index-daily-closed-market-nonnull.json) | Invalid fixture: violates `daily_observation` `if/then/else` no-forward-fill rule via non-null `ai_index_close` when `ai_market_open` is `false` |
| [invalid-btc-spot-and-ai-index-daily-non-eod-btc-timestamp.json](invalid-btc-spot-and-ai-index-daily-non-eod-btc-timestamp.json) | Invalid fixture: violates `btc_observation_utc` end-of-day UTC timestamp pattern `T23:59:59Z` (`2026-02-13T16:00:00Z`) |
| [invalid-cftc-cot-releases-null-change-with-previous-date.json](invalid-cftc-cot-releases-null-change-with-previous-date.json) | Invalid fixture: violates `cftc_cot_report` `if/then/else` chain rule via `report_change_btc = null` when `previous_report_date_utc` is non-null |
| [invalid-cftc-cot-releases-whole-second-portal-timestamp.json](invalid-cftc-cot-releases-whole-second-portal-timestamp.json) | Invalid fixture: violates `utc_millis_timestamp` `.sssZ` precision rule on `effective_released_utc` (`2025-12-31T20:30:46Z`) |
| [invalid-corporate-treasuries-mnav-closed-market-mnav.json](invalid-corporate-treasuries-mnav-closed-market-mnav.json) | Invalid fixture: violates `daily_mnav_record` `if/then` rule via non-null `gross_mnav_multiple` when `equity_market_open` is `false` |
| [invalid-corporate-treasuries-mnav-extra-property.json](invalid-corporate-treasuries-mnav-extra-property.json) | Invalid fixture: violates closed object policy (`additionalProperties: false`) via undeclared `unaudited_estimate` key in `filings[0]` |
| [invalid-dataset-manifest-empirical-empty-sources.json](invalid-dataset-manifest-empirical-empty-sources.json) | Invalid fixture: violates `allOf` conditional requiring non-empty `sources` (`minItems: 1`) when `dataset_mode` is `"empirical"` |
| [invalid-dataset-manifest-path-traversal.json](invalid-dataset-manifest-path-traversal.json) | Invalid fixture: violates `sources[].path` parent-directory traversal exclusion (`"data/sub/../secrets-config.json"`) |
| [invalid-etf-and-cme-flows-cme-open-null-basis.json](invalid-etf-and-cme-flows-cme-open-null-basis.json) | Invalid fixture: sets the annualized basis to null on an open CME session marked `observed` |
| [invalid-etf-and-cme-flows-nyse-closed-nonnull-flow.json](invalid-etf-and-cme-flows-nyse-closed-nonnull-flow.json) | Invalid fixture: violates `nyse_market_open` `if/then/else` no-zero-fill rule via `etf_net_flow_btc = 0.0` when `nyse_market_open` is `false` |
| [invalid-mining-pools-and-bip110-no-majority-with-nc51.json](invalid-mining-pools-and-bip110-no-majority-with-nc51.json) | Invalid fixture: violates `daily_pool_snapshot` `if/then/else` via integer `entity_nakamoto_coefficient_51` when `no_entity_majority` is `true` |
| [invalid-mining-pools-and-bip110-retired-filter-flag.json](invalid-mining-pools-and-bip110-retired-filter-flag.json) | Invalid fixture: violates Table 4 schema `0.4.0` closed pool-row contract (`additionalProperties: false`) by reintroducing retired `pre_activation_filters_inscriptions` |
| [invalid-mining-pools-and-bip110-stale-schema-version.json](invalid-mining-pools-and-bip110-stale-schema-version.json) | Invalid fixture: violates Table 4 schema `0.4.0` exact `schema_version` constant (`"0.3.0"`) |
| [invalid-mining-pools-and-bip110-trailing-newline-slug.json](invalid-mining-pools-and-bip110-trailing-newline-slug.json) | Invalid fixture: violates `"not": { "pattern": "[\\r\\n]" }` newline exclusion on `pool_id` (`"foundry-usa\n"`) |
| [invalid-public-miners-filings-closed-market-price.json](invalid-public-miners-filings-closed-market-price.json) | Invalid fixture: violates `daily_equity_return` `if/then` rule via non-null `equity_close_usd` when `market_open_flag` is `false` |
| [invalid-public-miners-filings-unknown-ticker.json](invalid-public-miners-filings-unknown-ticker.json) | Invalid fixture: violates 9-miner listed cohort `miner_ticker` enumeration (`"UNKN"`) |
| [valid-btc-consensus-epochs.json](valid-btc-consensus-epochs.json) | Valid fixture: completed 2016-block epoch, open partial cutoff epoch (`pow_cpp_timespan_seconds: null`), and daily chain summary |
| [valid-btc-spot-and-ai-index-daily.json](valid-btc-spot-and-ai-index-daily.json) | Valid fixture: 4-constituent AI/HPC benchmark definition with open US session and weekend null-AI daily observations |
| [valid-cftc-cot-releases.json](valid-cftc-cot-releases.json) | Valid fixture: initial anchor CFTC report (`2025-12-16`) with null delta and delayed December 23, 2025 report released at `2025-12-31T20:30:46.627Z` |
| [valid-corporate-treasuries-mnav.json](valid-corporate-treasuries-mnav.json) | Valid fixture: point-in-time SEC Form 8-K treasury disclosure, MSCI index exclusion event, and trading plus weekend `daily_mnav` rows |
| [valid-dataset-manifest.json](valid-dataset-manifest.json) | Valid fixture: empirical provenance manifest (`dataset_mode: "empirical"`) pinning a SHA-256-verified dataset source |
| [valid-etf-and-cme-flows.json](valid-etf-and-cme-flows.json) | Valid fixture: observed ETF flow with unavailable AUM on an equity session, a priced `observed` settlement, an open `unarchived-expiry-roll` with null futures price and basis, and a weekend `no-settlement-session` with null CME fields |
| [valid-mining-pools-and-bip110.json](valid-mining-pools-and-bip110.json) | Valid fixture: daily pool snapshots covering both majority and `no_entity_majority` HHI regimes, dated DATUM and null protocol records, and BIP-110 signaling windows |
| [valid-public-miners-filings.json](valid-public-miners-filings.json) | Valid fixture: SEC Form 10-Q EDGAR filing record, bivariate OLS equity beta estimate, and open/closed daily equity return rows |
