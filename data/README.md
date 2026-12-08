---
title: "PoW Security Models empirical calibration datasets"
document_type: "readme"
status: "current"
version: "0.4.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-08"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models empirical calibration datasets

This content area holds provenance-pinned empirical snapshots (`2023` through `December 2026`), Draft 2020-12 JSON schemas, validation fixtures, and SHA-256 manifests assembled in milestone `M1` for calibrating and backtesting the `v2.0` Rust simulation suite: Bitcoin spot/derivatives market series, 2016-block difficulty epochs and causal daily chain series, public miner quarterly fleet/balance-sheet and AI/HPC equity-beta panels, entity-consolidated pool concentration and closed `BIP-110` signaling windows, and Spot BTC ETF plus corporate-treasury (`MSTR`/MSCI index) flow series.

## 1. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory in alphabetical order, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
| [btc-consensus-epochs-2023-2026.json](btc-consensus-epochs-2023-2026.json) | Full `2026-12-06T23:59:59Z` consensus snapshot (`105` epochs, `1,436` causal UTC days through height `979,085`) |
| [btc-consensus-epochs-2023-20260217.json](btc-consensus-epochs-2023-20260217.json) | Ex-ante `2026-02-17T23:59:59Z` consensus snapshot (`84` epochs, `1,144` causal UTC days through height `937,155`) |
| [btc-consensus-epochs.schema.json](btc-consensus-epochs.schema.json) | Draft 2020-12 JSON Schema for 2016-block `pow.cpp` retarget epochs and daily chain fee/hashrate observations |
| [btc-spot-and-ai-index-daily-2023-2026.json](btc-spot-and-ai-index-daily-2023-2026.json) | Full `2026-12-06T23:59:59Z` daily `BTC-USD` OHLCV and 10-constituent AI/HPC index series (`1,436` rows, `985` US trading sessions) |
| [btc-spot-and-ai-index-daily-2023-20260217.json](btc-spot-and-ai-index-daily-2023-20260217.json) | Ex-ante `2026-02-17T23:59:59Z` daily `BTC-USD` OHLCV and AI/HPC index series (`1,144` rows, `783` US trading sessions) |
| [btc-spot-and-ai-index-daily.schema.json](btc-spot-and-ai-index-daily.schema.json) | Draft 2020-12 JSON Schema for daily `BTC-USD` spot market candles and AI/HPC benchmark closes without holiday forward-fill |
| [corporate-treasuries-mnav-2023-2026.json](corporate-treasuries-mnav-2023-2026.json) | Full `2026-12-06T23:59:59Z` `MSTR` SEC EDGAR treasury panel (`129` filings, `6` MSCI events, `1,436` daily `mNAV`/LTV rows) |
| [corporate-treasuries-mnav-2023-20260217.json](corporate-treasuries-mnav-2023-20260217.json) | Ex-ante `2026-02-17T23:59:59Z` `MSTR` SEC EDGAR treasury panel (`90` filings, `3` MSCI events, `1,144` daily `mNAV`/LTV rows) |
| [corporate-treasuries-mnav.schema.json](corporate-treasuries-mnav.schema.json) | Draft 2020-12 JSON Schema for corporate BTC treasury SEC disclosures, index consultation events, and daily `mNAV`/LTV metrics |
| [dataset-manifest.schema.json](dataset-manifest.schema.json) | Draft 2020-12 JSON Schema governing synthetic and empirical provenance manifests (`PSM-REQ-008`) |
| [empirical-m3-eval-20261206-manifest.json](empirical-m3-eval-20261206-manifest.json) | Point-in-time empirical provenance manifest frozen at `2026-12-06T23:59:59Z` pinning the six full `2023–2026` tables |
| [empirical-v1-cutoff-20260217-manifest.json](empirical-v1-cutoff-20260217-manifest.json) | Ex-ante empirical provenance manifest frozen at `2026-02-17T23:59:59Z` (`v1.2.0` cutoff) with zero look-ahead leakage |
| [etf-and-cme-flows-2024-2026.json](etf-and-cme-flows-2024-2026.json) | Full `2026-12-06T23:59:59Z` US Spot Bitcoin ETF daily flows and CME futures basis/OI panel (`1,061` rows, `728` NYSE / `691` CME open days) |
| [etf-and-cme-flows-2024-20260217.json](etf-and-cme-flows-2024-20260217.json) | Ex-ante `2026-02-17T23:59:59Z` US Spot Bitcoin ETF daily flows and CME futures basis/OI panel (`769` rows, `526` NYSE / `498` CME open days) |
| [etf-and-cme-flows.schema.json](etf-and-cme-flows.schema.json) | Draft 2020-12 JSON Schema for daily Spot BTC ETF net flows/AUM and CME futures annualized basis and CFTC open interest |
| [fixtures](fixtures/README.md) | Positive (`7`) and single-violation negative (`14`) Draft 2020-12 schema validation fixtures registered under `ENG-036` |
| [mining-pools-and-bip110-2023-2026.json](mining-pools-and-bip110-2023-2026.json) | Full `2026-12-06T23:59:59Z` entity-consolidated pool concentration (`209,299` blocks) and `19` completed `BIP-110` signaling windows |
| [mining-pools-and-bip110-2023-20260217.json](mining-pools-and-bip110-2023-20260217.json) | Ex-ante `2026-02-17T23:59:59Z` entity-consolidated pool concentration (`167,369` blocks) and `4` pre-cutoff `BIP-110` signaling windows |
| [mining-pools-and-bip110.schema.json](mining-pools-and-bip110.schema.json) | Draft 2020-12 JSON Schema for daily pool block attribution, beneficial-entity HHI bounds, `NC_51`, Stratum V2 share, and `BIP-110` windows |
| [public-miners-filings-2023-2026.json](public-miners-filings-2023-2026.json) | Full `2026-12-06T23:59:59Z` 9-miner SEC EDGAR panel (`130` filings, `9` bivariate BTC/AI OLS betas, `12,924` daily equity rows) |
| [public-miners-filings-2023-20260217.json](public-miners-filings-2023-20260217.json) | Ex-ante `2026-02-17T23:59:59Z` 9-miner SEC EDGAR panel (`96` filings excluding post-cutoff FY2025 10-Ks, `10,296` daily equity rows) |
| [public-miners-filings.schema.json](public-miners-filings.schema.json) | Draft 2020-12 JSON Schema for listed PoW miner SEC 10-Q/10-K/20-F/40-F filings, bivariate BTC/AI equity betas, and daily returns |
| [synthetic-baseline-manifest.json](synthetic-baseline-manifest.json) | Declared synthetic structural reference manifest (`dataset_mode: "synthetic"`, `sources: []`) |

## 2. Point-in-time vintage, provenance, and revision policy

To prevent look-ahead leakage and unverified retrospective claims in `M3` hindcasts and prospective evaluations, every `M1` empirical snapshot and manifest entry complies with the following point-in-time rules:

1. **Primary source and release timestamps:** Each series records its primary source URI or filing identifier, observation timestamp, and exact publication or filing release timestamp (`as_of_utc`) in UTC ISO-8601 format, separating when an economic quantity occurred from when market participants could first observe it (`observation_window_start_utc <= observation_window_end_utc <= as_of_utc <= cutoff_utc`).
2. **Causal chain-prefix UTC partitioning:** Because Bitcoin consensus (`src/pow.cpp`) permits non-monotonic block header timestamps (`nTime > MTP_11`), daily on-chain tables ([btc-consensus-epochs-2023-2026.json](btc-consensus-epochs-2023-2026.json) and [mining-pools-and-bip110-2023-2026.json](mining-pools-and-bip110-2023-2026.json)) partition heights `769,787` through `979,085` by the causal running-maximum header clock $T_{\text{mono}}(h) = \max_{j \le h} \text{ts}(j)$. Every UTC day forms a contiguous block-height interval without retroactive reassignment when a subsequent block carries an earlier `nTime` across a midnight boundary, while 2016-block difficulty retarget epochs preserve exact raw consensus header timestamps (`realized_duration_seconds` across 2016 blocks vs. `pow_cpp_timespan_seconds` across the 2015 intra-epoch intervals).
3. **SHA-256 manifest pinning:** Every stochastic run (`PSM-REQ-008`), including declared synthetic structural reference runs, validates its referenced manifest under `data/` (`dataset_manifest_path`) against [dataset-manifest.schema.json](dataset-manifest.schema.json) and verifies its raw-file SHA-256 digest against `dataset_manifest_sha256` rather than accepting unpinned sentinel strings. Every frozen `M1` empirical table registered in `sources[]` records its exact `byte_length` and lowercase 64-character hexadecimal `sha256`.
4. **Explicit missing-data handling:** Market halts, NYSE/NASDAQ/CME weekends and holidays, undefined entity-majority Nakamoto coefficients (`no_entity_majority == true`), and unobservables between quarterly SEC filings are recorded with explicit `null` values and boolean availability flags; silent forward-filling or zero-filling across closed trading sessions or unfiled reporting boundaries is prohibited.
5. **Immutable vintage revisions:** Corrections, restated filings, or post-freeze extensions are published as new timestamped vintage snapshots with distinct manifest digests rather than overwriting prior frozen files in place.

## 3. Frozen M1 dataset checksum inventory

Table 2 records the exact raw byte lengths and SHA-256 digests of the three provenance manifests and twelve frozen `M1` empirical snapshots.

**Table 2.** Frozen Milestone `M1` manifests and empirical snapshots. `Artifact` links the file, `Vintage cutoff` states `cutoff_utc`, `Bytes` gives the exact UTF-8 byte length, and `SHA-256` records the lowercase hexadecimal digest.

| Artifact | Vintage cutoff | Bytes | SHA-256 |
|---|---|---|---|
| [synthetic-baseline-manifest.json](synthetic-baseline-manifest.json) | `2026-12-06T00:00:00Z` | `372` | `5b9b439e43b32bb48b43083381048ce80d143d99b480df62f261718f17405c89` |
| [empirical-v1-cutoff-20260217-manifest.json](empirical-v1-cutoff-20260217-manifest.json) | `2026-02-17T23:59:59Z` | `3,411` | `9203c27ebcc2ef33fc2e0ee355a6753d00a53f386ecfe7014cf6ac80070869ad` |
| [empirical-m3-eval-20261206-manifest.json](empirical-m3-eval-20261206-manifest.json) | `2026-12-06T23:59:59Z` | `3,331` | `b52651ba7bb181c7892be7f0b2bfb2f176c1d45ee8f9f224b45016a40df6b8e1` |
| [btc-consensus-epochs-2023-20260217.json](btc-consensus-epochs-2023-20260217.json) | `2026-02-17T23:59:59Z` | `488,942` | `2d4acc951872c110f0f88759842caac96a8ffa699de78fc4d04205c70005d1f0` |
| [btc-spot-and-ai-index-daily-2023-20260217.json](btc-spot-and-ai-index-daily-2023-20260217.json) | `2026-02-17T23:59:59Z` | `650,090` | `07092eb350ffcd0928eecf36718445564dd854ba151e9244bf3d2a90f2c88574` |
| [public-miners-filings-2023-20260217.json](public-miners-filings-2023-20260217.json) | `2026-02-17T23:59:59Z` | `2,291,050` | `694e87bc45315d0b7a2c6e41bf163ab88cc312cf7c0394d040bbedbe86ce6a81` |
| [mining-pools-and-bip110-2023-20260217.json](mining-pools-and-bip110-2023-20260217.json) | `2026-02-17T23:59:59Z` | `6,185,717` | `9f771be2be93484f36a5925646f9be4db6483c05c44bd92df3495c5bf0e82d34` |
| [etf-and-cme-flows-2024-20260217.json](etf-and-cme-flows-2024-20260217.json) | `2026-02-17T23:59:59Z` | `390,857` | `f0f546111ae47f5e528bc58da8fe958fdc7516208b37ae1db75a95e4ff9d366d` |
| [corporate-treasuries-mnav-2023-20260217.json](corporate-treasuries-mnav-2023-20260217.json) | `2026-02-17T23:59:59Z` | `459,015` | `563723c010e1325c81220c07c3d3d04663cf12e16242b4192e4f40555b0ec893` |
| [btc-consensus-epochs-2023-2026.json](btc-consensus-epochs-2023-2026.json) | `2026-12-06T23:59:59Z` | `612,824` | `31e4b4893dccb0e8d46433bd803bf36541f2a09e53a4ccbbcbb2753279376954` |
| [btc-spot-and-ai-index-daily-2023-2026.json](btc-spot-and-ai-index-daily-2023-2026.json) | `2026-12-06T23:59:59Z` | `815,492` | `a2cd4fabb8101aaa105974172ee048aaf0a70ea12b8e0f426cfc35aa21f4267a` |
| [public-miners-filings-2023-2026.json](public-miners-filings-2023-2026.json) | `2026-12-06T23:59:59Z` | `2,887,798` | `5213f57fe6dd86e49a9d9c1f38768dd89e39d915068aa3db6754d0497edefc87` |
| [mining-pools-and-bip110-2023-2026.json](mining-pools-and-bip110-2023-2026.json) | `2026-12-06T23:59:59Z` | `7,744,684` | `f2f71286ef47bf89a992a62f18e47281699aa3746e2d6a18a6d8240fa9f201bd` |
| [etf-and-cme-flows-2024-2026.json](etf-and-cme-flows-2024-2026.json) | `2026-12-06T23:59:59Z` | `539,008` | `5e985ac9c2881b8a4e9029410c251dd684aed57e67e680b48c30b262f4c276f2` |
| [corporate-treasuries-mnav-2023-2026.json](corporate-treasuries-mnav-2023-2026.json) | `2026-12-06T23:59:59Z` | `585,521` | `14c3a3f2088109765cb0e37c1503a4af2fc3cb5f390772552bc8fe5345e3929a` |
