---
title: "PoW Security Models empirical calibration datasets"
document_type: "readme"
status: "current"
version: "0.3.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-06"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models empirical calibration datasets

This content area holds provenance-pinned empirical snapshots (`2023` through `December 2026`), JSON schemas, and SHA-256 manifests assembled in milestone `M1` for calibrating and backtesting the `v2.0` Rust simulation suite: Bitcoin spot/derivatives market series, 2016-block difficulty epochs and hashprice series, public miner quarterly fleet/balance-sheet and AI/HPC equity-beta panels, pool concentration and `BIP-110` signaling observations, and Spot BTC ETF plus corporate-treasury (`MSTR`/index) flow series.

## 1. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
| [dataset-manifest.schema.json](dataset-manifest.schema.json) | Draft 2020-12 JSON Schema governing synthetic and empirical provenance manifests (`PSM-REQ-008`) |
| [synthetic-baseline-manifest.json](synthetic-baseline-manifest.json) | Declared synthetic structural reference manifest (`dataset_mode: "synthetic"`, `sources: []`) |

## 2. Point-in-time vintage, provenance, and revision policy

To prevent look-ahead leakage and unverified retrospective claims in `M3` hindcasts and prospective evaluations, every `M1` empirical snapshot and manifest entry must comply with the following point-in-time rules:

1. **Primary source and release timestamps:** Each series records its primary source URI or filing identifier, observation timestamp, and exact publication or filing release timestamp (`as_of_utc`) in UTC ISO-8601 format, separating when an economic quantity occurred from when market participants could first observe it.
2. **SHA-256 manifest pinning:** Every stochastic run (`PSM-REQ-008`), including declared synthetic structural reference runs, validates its referenced manifest under `data/` (`dataset_manifest_path`, such as [synthetic-baseline-manifest.json](synthetic-baseline-manifest.json)) against [dataset-manifest.schema.json](dataset-manifest.schema.json) and verifies its raw-file SHA-256 digest against `dataset_manifest_sha256` rather than accepting unpinned sentinel strings. Every frozen `M1` empirical table registered in `sources[]` also records its exact `byte_length` and lowercase 64-character hexadecimal `sha256`.
3. **Explicit missing-data handling:** Market halts, delayed fund reports, and unobservables between quarterly SEC 10-Q/10-K filings must be recorded with explicit `null` values and gap flags; silent forward-filling across trading halts or across unfiled reporting boundaries is prohibited.
4. **Immutable vintage revisions:** Corrections, restated filings, or post-freeze extensions are published as new timestamped vintage snapshots with distinct manifest digests rather than overwriting prior frozen files in place.
