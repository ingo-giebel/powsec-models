---
title: "Tailstorm: A Secure and Fair Blockchain for Cash Transactions"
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
reference_key: "keller-2023-tailstorm-secure-fair"
---
# Tailstorm: A Secure and Fair Blockchain for Cash Transactions

This record registers and evaluates *Tailstorm: A Secure and Fair Blockchain for Cash Transactions* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Keller, P., Glickenhaus, B., Bissias, G. D., & Griffith, G. (2023). *Tailstorm: A Secure and Fair Blockchain for Cash Transactions*. In *5th Conference on Advances in Financial Technologies (AFT 2023), LIPIcs, Volume 282* (pp. 6:1-6:26). Schloss Dagstuhl – Leibniz-Zentrum für Informatik. Retrieved December 7, 2026, from [primary source](https://doi.org/10.4230/lipics.aft.2023.6).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "keller-2023-tailstorm-secure-fair",
  "type": "paper-conference",
  "title": "Tailstorm: A Secure and Fair Blockchain for Cash Transactions",
  "author": [
    {
      "given": "Patrik",
      "family": "Keller"
    },
    {
      "given": "Ben",
      "family": "Glickenhaus"
    },
    {
      "given": "George Dean",
      "family": "Bissias"
    },
    {
      "given": "Gregory",
      "family": "Griffith"
    }
  ],
  "container-title": "5th Conference on Advances in Financial Technologies (AFT 2023), LIPIcs, Volume 282",
  "publisher": "Schloss Dagstuhl \u2013 Leibniz-Zentrum f\u00fcr Informatik",
  "volume": "282",
  "page": "6:1-6:26",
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
  "URL": "https://doi.org/10.4230/lipics.aft.2023.6",
  "DOI": "10.4230/lipics.aft.2023.6"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.4230/lipics.aft.2023.6`, arXiv `2306.12206`, OpenAlex `W4381714122`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `5` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1933247` bytes, SHA-256 `84dc6b782231b886d79e2d73f7ac2128ee128a4e16b08543ec095c52b3a726da`) and full registry metadata snapshot (SHA-256 `4e9e38cf59d6f62e81b4776738cd50498022b9b1e413b704d3d5c0ba665c5c30`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page. Publication type, conference proceedings title (`5th Conference on Advances in Financial Technologies (AFT 2023), LIPIcs, Volume 282`), page span (`6:1-6:26`), and publisher (`Schloss Dagstuhl – Leibniz-Zentrum für Informatik`) were reconciled on `2026-12-29` against the DataCite DOI registry.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
