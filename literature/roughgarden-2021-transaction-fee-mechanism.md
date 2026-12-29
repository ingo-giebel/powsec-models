---
title: "Transaction Fee Mechanism Design"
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
reference_key: "roughgarden-2021-transaction-fee-mechanism"
---
# Transaction Fee Mechanism Design

This record registers and evaluates *Transaction Fee Mechanism Design* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Roughgarden, T. (2021). *Transaction Fee Mechanism Design*. In *Proceedings of the 22nd ACM Conference on Economics and Computation* (p. 792). ACM. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3465456.3467591).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "roughgarden-2021-transaction-fee-mechanism",
  "type": "paper-conference",
  "title": "Transaction Fee Mechanism Design",
  "author": [
    {
      "given": "Tim",
      "family": "Roughgarden"
    }
  ],
  "container-title": "Proceedings of the 22nd ACM Conference on Economics and Computation",
  "publisher": "ACM",
  "page": "792-792",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://doi.org/10.1145/3465456.3467591",
  "DOI": "10.1145/3465456.3467591"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3465456.3467591`, arXiv `2106.01340`, OpenAlex `W3168113290`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `230` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `69c6c25b749ce5079bb69108df8bd9574aafc43aa6f2d1e5cfa091e022125461`) are staged outside version control under gitignored `literature/downloads/metadata/roughgarden-2021-transaction-fee-mechanism.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Publication type (`paper-conference`), proceedings title (`Proceedings of the 22nd ACM Conference on Economics and Computation`), page (`792`), and publisher (`ACM`) were reconciled on `2026-12-29` against the Crossref DOI registry for `10.1145/3465456.3467591` (the later 2024 *Journal of the ACM* archival edition carries DOI `10.1145/3674143`).

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `99/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Specific anchor note: Roughgarden (ACM EC 2021, DOI 10.1145/3465456.3467591; archival journal publication in Journal of the ACM 2024, DOI 10.1145/3674143): axiomatic incentive-compatibility characterization (UIC, MMIC, OCA-proofness) for blockchain transaction-fee mechanisms. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
