---
title: "Censorship Resistance in On-Chain Auctions"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "fox-2023-censorship-resistance-chain"
---
# Censorship Resistance in On-Chain Auctions

This record registers and evaluates *Censorship Resistance in On-Chain Auctions* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Fox, E., Pai, M. M., & Resnick, M. (2023). *Censorship Resistance in On-Chain Auctions*. In *5th Conference on Advances in Financial Technologies (AFT 2023), LIPIcs, Volume 282* (pp. 19:1-19:20). Schloss Dagstuhl – Leibniz-Zentrum für Informatik. Retrieved December 7, 2026, from [primary source](https://doi.org/10.4230/lipics.aft.2023.19).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "fox-2023-censorship-resistance-chain",
  "type": "paper-conference",
  "title": "Censorship Resistance in On-Chain Auctions",
  "author": [
    {
      "given": "Elijah",
      "family": "Fox"
    },
    {
      "given": "Mallesh M.",
      "family": "Pai"
    },
    {
      "given": "Max",
      "family": "Resnick"
    }
  ],
  "container-title": "5th Conference on Advances in Financial Technologies (AFT 2023), LIPIcs, Volume 282",
  "publisher": "Schloss Dagstuhl \u2013 Leibniz-Zentrum f\u00fcr Informatik",
  "volume": "282",
  "page": "19:1-19:20",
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
  "URL": "https://doi.org/10.4230/lipics.aft.2023.19",
  "DOI": "10.4230/lipics.aft.2023.19"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.4230/lipics.aft.2023.19`, arXiv `2301.13321`, OpenAlex `W4318903378`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `33` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `983953` bytes, SHA-256 `2ec4f1defb15877eadad72e240743a7a308b1c88ca6a153f8dae6040be238636`) and full registry metadata snapshot (SHA-256 `8d0f6b76b7e38db5f20a898f9f5c327616843c77461754065a38e156bd50c558`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Publication type, conference proceedings title (`5th Conference on Advances in Financial Technologies (AFT 2023), LIPIcs, Volume 282`), page span (`19:1-19:20`), and publisher (`Schloss Dagstuhl – Leibniz-Zentrum für Informatik`) were reconciled on `2026-12-29` against the DataCite DOI registry.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
