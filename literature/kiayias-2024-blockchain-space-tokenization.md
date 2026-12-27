---
title: "Blockchain Space Tokenization"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "kiayias-2024-blockchain-space-tokenization"
---
# Blockchain Space Tokenization

This record registers and evaluates *Blockchain Space Tokenization* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kiayias, A., Koutsoupias, E., Lazos, P., & Panagiotakos, G. (2024). *Blockchain Space Tokenization*. DROPS (Schloss Dagstuhl – Leibniz Center for Informatics). Retrieved December 7, 2026, from [primary source](https://doi.org/10.4230/lipics.aft.2024.9).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kiayias-2024-blockchain-space-tokenization",
  "type": "article-journal",
  "title": "Blockchain Space Tokenization",
  "author": [
    {
      "given": "Aggelos",
      "family": "Kiayias"
    },
    {
      "given": "Elias",
      "family": "Koutsoupias"
    },
    {
      "given": "Philip",
      "family": "Lazos"
    },
    {
      "given": "Giorgos",
      "family": "Panagiotakos"
    }
  ],
  "container-title": "DROPS (Schloss Dagstuhl \u2013 Leibniz Center for Informatics)",
  "issued": {
    "date-parts": [
      [
        2024
      ]
    ]
  },
  "accessed": {
    "date-parts": [
      [
        2026,
        12,
        7
      ]
    ]
  },
  "URL": "https://doi.org/10.4230/lipics.aft.2024.9",
  "DOI": "10.4230/lipics.aft.2024.9"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.4230/lipics.aft.2024.9`, OpenAlex `W7154632280`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `1` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1227328` bytes, SHA-256 `d33ecf8e7465f579c0c090132fd2c2ecf23f0121f539f283404a227d0f806166`) and full registry metadata snapshot (SHA-256 `15efa195a365c8bacba615fb6dc87dfcd97753e0f0e68371491fb8d65d822068`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `9/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
