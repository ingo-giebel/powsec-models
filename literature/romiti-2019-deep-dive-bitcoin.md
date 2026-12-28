---
title: "A Deep Dive into Bitcoin Mining Pools: An Empirical Analysis of Mining Shares"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-08"
reference_key: "romiti-2019-deep-dive-bitcoin"
---
# A Deep Dive into Bitcoin Mining Pools: An Empirical Analysis of Mining Shares

This record registers and evaluates *A Deep Dive into Bitcoin Mining Pools: An Empirical Analysis of Mining Shares* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Romiti, M., Judmayer, A., Zamyatin, A., & Haslhofer, B. (2019). *A Deep Dive into Bitcoin Mining Pools: An Empirical Analysis of Mining Shares*. arXiv. Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/1905.05999), DOI [10.48550/arxiv.1905.05999](https://doi.org/10.48550/arxiv.1905.05999).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "romiti-2019-deep-dive-bitcoin",
  "type": "report",
  "title": "A Deep Dive into Bitcoin Mining Pools: An Empirical Analysis of Mining Shares",
  "author": [
    {
      "given": "Matteo",
      "family": "Romiti"
    },
    {
      "given": "Aljosha",
      "family": "Judmayer"
    },
    {
      "given": "Alexei",
      "family": "Zamyatin"
    },
    {
      "given": "Bernhard",
      "family": "Haslhofer"
    }
  ],
  "publisher": "arXiv",
  "number": "arXiv:1905.05999",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://arxiv.org/abs/1905.05999",
  "DOI": "10.48550/arxiv.1905.05999"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.48550/arxiv.1905.05999`, arXiv `1905.05999`). Inspected abstract and bibliographic scope (1132 characters of registry abstract text; `70` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `596400` bytes, SHA-256 `cce8f26633ee763eb314f51f31c1ef6422957dd7ecc2be4db7fdae03671baf4a`) and full registry metadata snapshot (SHA-256 `0dcd6017f8bec2e48589212700cf686103af1793cf71652a11d808d7063134cb`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `21/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Romiti et al. (2019) empirical cross-pool reward flow and entity-consolidation measurement. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
