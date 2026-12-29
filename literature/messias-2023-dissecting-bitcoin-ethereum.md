---
title: "Dissecting Bitcoin and Ethereum Transactions: On the Lack of Transaction Contention and Prioritization Transparency in Blockchains"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "messias-2023-dissecting-bitcoin-ethereum"
---
# Dissecting Bitcoin and Ethereum Transactions: On the Lack of Transaction Contention and Prioritization Transparency in Blockchains

This record registers and evaluates *Dissecting Bitcoin and Ethereum Transactions: On the Lack of Transaction Contention and Prioritization Transparency in Blockchains* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Messias, J., Pahari, V., Chandrasekaran, B., Gummadi, K. P., & Loiseau, P. (2023). *Dissecting Bitcoin and Ethereum Transactions: On the Lack of Transaction Contention and Prioritization Transparency in Blockchains*. Lecture notes in computer science. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/978-3-031-47751-5_13).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "messias-2023-dissecting-bitcoin-ethereum",
  "type": "paper-conference",
  "title": "Dissecting Bitcoin and Ethereum Transactions: On the Lack of Transaction Contention and Prioritization Transparency in Blockchains",
  "author": [
    {
      "given": "Johnnatan",
      "family": "Messias"
    },
    {
      "given": "Vabuk",
      "family": "Pahari"
    },
    {
      "given": "B.",
      "family": "Chandrasekaran"
    },
    {
      "given": "Krishna P.",
      "family": "Gummadi"
    },
    {
      "given": "Patrick",
      "family": "Loiseau"
    }
  ],
  "container-title": "Lecture notes in computer science",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.1007/978-3-031-47751-5_13",
  "DOI": "10.1007/978-3-031-47751-5_13"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/978-3-031-47751-5_13`, arXiv `2302.06962`, OpenAlex `W4387558443`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `16` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1059933` bytes, SHA-256 `0d208bedabcef811a5478bd5d61260820c1382d293e953682138eedb281fc50d`) and full registry metadata snapshot (SHA-256 `453a6872f53448c4349baaa573fd7306f01dd96fb250b689200bdfbb5d013fd7`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `95/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Specific anchor note: Messias et al. FC'23 selfish transaction ordering and mempool priority deviations. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
