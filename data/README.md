---
title: "PoW Security Models empirical calibration datasets"
document_type: "readme"
status: "current"
version: "0.5.0"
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
2. **Causal chain-prefix UTC partitioning:** Because Bitcoin consensus (`src/pow.cpp`) permits non-monotonic block header timestamps (`nTime > MTP_11`), daily on-chain tables ([btc-consensus-epochs-2023-2026.json](btc-consensus-epochs-2023-2026.json) and [mining-pools-and-bip110-2023-2026.json](mining-pools-and-bip110-2023-2026.json)) partition heights `769,787` through `979,085` by the causal running-maximum header clock $T_{\text{mono}}(h) = \max_{j \le h} \text{ts}(j)$. Every UTC day forms a contiguous block-height interval without retroactive reassignment when a subsequent block carries an earlier `nTime` across a midnight boundary, while 2016-block difficulty retarget epochs preserve exact raw consensus header timestamps (`realized_duration_seconds` uses the terminal header minus the carried predecessor header, vs. `pow_cpp_timespan_seconds` across the 2015 intra-epoch intervals). Both consensus manifest entries therefore set `observation_window_start_utc` to the raw header time of predecessor block `768,095` (`2022-12-19T15:12:10Z`), which is consumed by epoch `381`. Completed `BIP-110` windows record the raw `nTime` of their terminal header, not the daily partition clock.
3. **SHA-256 manifest pinning:** Every stochastic run (`PSM-REQ-008`), including declared synthetic structural reference runs, validates its referenced manifest under `data/` (`dataset_manifest_path`) against [dataset-manifest.schema.json](dataset-manifest.schema.json) and verifies its raw-file SHA-256 digest against `dataset_manifest_sha256` rather than accepting unpinned sentinel strings. Every frozen `M1` empirical table registered in `sources[]` records its exact `byte_length` and lowercase 64-character hexadecimal `sha256`.
4. **Explicit missing-data handling:** Market halts, NYSE/NASDAQ/CME weekends and holidays, undefined entity-majority Nakamoto coefficients (`no_entity_majority == true`), and unobservables between quarterly SEC filings are recorded with explicit `null` values and boolean availability flags; silent forward-filling or zero-filling across closed trading sessions or unfiled reporting boundaries is prohibited.
5. **Immutable vintage revisions:** Corrections, restated filings, or post-freeze extensions are published as new timestamped vintage snapshots with distinct manifest digests rather than overwriting prior frozen files in place.

Open NYSE/NASDAQ sessions in Tables 2, 3, and 6 use the session's actual scheduled equity close, `16:00 America/New_York` on regular sessions and `13:00` local time on early-close sessions, converted to UTC. The early-close rules cover the day after Thanksgiving and open sessions on July 3 and December 24. Table 3 classifies AI/HPC pivot cohorts at SEC filing acceptance; the BTC/AI betas are available only after the latest input, the Table 2 UTC end-of-day BTC mark of the last included equity session (`2026-02-17T23:59:59Z` or `2026-12-04T23:59:59Z`).

On open equity sessions, Table 6 values BTC holdings for both gross `mNAV` and net `LTV` with the **open** of the [Coinbase Exchange `BTC-USD`](https://api.exchange.coinbase.com/products/BTC-USD/candles) 1-hour candle starting at the equity close. This synchronous mark uses no later candle close or UTC end-of-day price. On closed equity days, `net_ltv_ratio` uses the Table 2 UTC end-of-day BTC close at `23:59:59Z`; equity values and gross `mNAV` are null. The October 2025 MSCI consultation took effect as a consultation on announcement; its proposed February 2026 exclusion never took effect.

On each retained open CME session, Table 5 takes the latest CFTC futures-only open interest with `release_utc <= as_of_utc`: `5.0 × standard contracts + 0.1 × micro contracts`; the change is from the previous retained open CME session. Releases use `15:30 America/New_York` (`19:30Z` EDT / `20:30Z` EST) on the [official COT schedule](https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm), including holiday shifts, the January 2025 National Day of Mourning, and the [accelerated post-shutdown schedule (Release 9147-25)](https://www.cftc.gov/PressRoom/PressReleases/9147-25).

Table 4's `entity_nakamoto_coefficient_51` (`NC_51`) is the **strict greater-than-50%** block-majority entity count, $\min\{k : \sum_{i=1}^{k} s_{(i)} > 0.50\}$, with named beneficial-entity block shares $s_{(i)}$ sorted in descending order. It is null if those entities' combined share is at most 50%; residual unattributed blocks are not counted as a single beneficial entity.

## 3. Frozen M1 dataset checksum inventory

Table 2 records the exact raw byte lengths and SHA-256 digests of the three provenance manifests and twelve frozen `M1` empirical snapshots.

**Table 2.** Frozen Milestone `M1` manifests and empirical snapshots. `Artifact` links the file, `Vintage cutoff` states `cutoff_utc`, `Bytes` gives the exact UTF-8 byte length, and `SHA-256` records the lowercase hexadecimal digest.

| Artifact | Vintage cutoff | Bytes | SHA-256 |
|---|---|---|---|
| [synthetic-baseline-manifest.json](synthetic-baseline-manifest.json) | `2026-12-06T00:00:00Z` | `372` | `5b9b439e43b32bb48b43083381048ce80d143d99b480df62f261718f17405c89` |
| [empirical-v1-cutoff-20260217-manifest.json](empirical-v1-cutoff-20260217-manifest.json) | `2026-02-17T23:59:59Z` | `3,411` | `bbaf490c47fdc321ba1cad593d47859faa93f094eb92e01ed827e947c1ce8513` |
| [empirical-m3-eval-20261206-manifest.json](empirical-m3-eval-20261206-manifest.json) | `2026-12-06T23:59:59Z` | `3,331` | `ddebf3819134596f0926ab5ea648ce4253b4a2de7918e01348638cb55e9f0b1f` |
| [btc-consensus-epochs-2023-20260217.json](btc-consensus-epochs-2023-20260217.json) | `2026-02-17T23:59:59Z` | `488,942` | `2d4acc951872c110f0f88759842caac96a8ffa699de78fc4d04205c70005d1f0` |
| [btc-spot-and-ai-index-daily-2023-20260217.json](btc-spot-and-ai-index-daily-2023-20260217.json) | `2026-02-17T23:59:59Z` | `650,090` | `f213e8ccc2f096d4d045a1a4f41bb6d5f5fb8b034c223d1abc5f33c89bfa7716` |
| [public-miners-filings-2023-20260217.json](public-miners-filings-2023-20260217.json) | `2026-02-17T23:59:59Z` | `2,291,074` | `a66e2b6493660d017fd4ea49fee0d29b5e4ad98b4712bd267a8c97619299a96a` |
| [mining-pools-and-bip110-2023-20260217.json](mining-pools-and-bip110-2023-20260217.json) | `2026-02-17T23:59:59Z` | `6,185,717` | `a71f94d776d331d2ef2e9b1dc08a4a323fbc8f9b520a4eeff4c33e6bd0c09ff7` |
| [etf-and-cme-flows-2024-20260217.json](etf-and-cme-flows-2024-20260217.json) | `2026-02-17T23:59:59Z` | `391,068` | `2b506b45c2d6acd08daccf54125cef8efc2d5ca2a9ed6cf16699c0a36f273459` |
| [corporate-treasuries-mnav-2023-20260217.json](corporate-treasuries-mnav-2023-20260217.json) | `2026-02-17T23:59:59Z` | `459,174` | `0e8787f0362ae1d686f7ae75a2e6c575e25765fa72ba7e050f9ba6b58aea9d8b` |
| [btc-consensus-epochs-2023-2026.json](btc-consensus-epochs-2023-2026.json) | `2026-12-06T23:59:59Z` | `612,824` | `31e4b4893dccb0e8d46433bd803bf36541f2a09e53a4ccbbcbb2753279376954` |
| [btc-spot-and-ai-index-daily-2023-2026.json](btc-spot-and-ai-index-daily-2023-2026.json) | `2026-12-06T23:59:59Z` | `815,492` | `c1ac347ed16f38aeac7edcd13f44b3924fb89affdc69354b15653089d804f968` |
| [public-miners-filings-2023-2026.json](public-miners-filings-2023-2026.json) | `2026-12-06T23:59:59Z` | `2,887,822` | `e1a1d5549dbb897741f1612b99467b554c379705342a010623a0217417f5af2e` |
| [mining-pools-and-bip110-2023-2026.json](mining-pools-and-bip110-2023-2026.json) | `2026-12-06T23:59:59Z` | `7,744,684` | `1594641d6f070a6137d442c3cf4d3a4fdc60540dbf51550daeadd0bd4bdefa85` |
| [etf-and-cme-flows-2024-2026.json](etf-and-cme-flows-2024-2026.json) | `2026-12-06T23:59:59Z` | `539,219` | `bea664ada9cac38307735769dce44da51999130c63d4572d54f832f7728fb648` |
| [corporate-treasuries-mnav-2023-2026.json](corporate-treasuries-mnav-2023-2026.json) | `2026-12-06T23:59:59Z` | `585,690` | `bb811dfbea64cdd6a306d231a11e01b8d6b1892b0ca73a0ebf7645fa8ac3e362` |
