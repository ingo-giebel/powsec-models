---
title: "On the insecurity of quantum Bitcoin mining"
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
reference_key: "sattath-2020-insecurity-quantum-bitcoin"
---
# On the insecurity of quantum Bitcoin mining

This record registers and evaluates *On the insecurity of quantum Bitcoin mining* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Sattath, O. (2020). *On the insecurity of quantum Bitcoin mining*. International Journal of Information Security. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s10207-020-00493-9).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "sattath-2020-insecurity-quantum-bitcoin",
  "type": "article-journal",
  "title": "On the insecurity of quantum Bitcoin mining",
  "author": [
    {
      "given": "Or",
      "family": "Sattath"
    }
  ],
  "container-title": "International Journal of Information Security",
  "issued": {
    "date-parts": [
      [
        2020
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
  "URL": "https://doi.org/10.1007/s10207-020-00493-9",
  "DOI": "10.1007/s10207-020-00493-9"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s10207-020-00493-9`, arXiv `1804.08118`, OpenAlex `W2798392044`). Inspected registry bibliographic record, venue classification, and citation metadata (`64` recorded citations at verification). A verified local artifact (`application/pdf`, `447980` bytes, SHA-256 `8cf6c04cf8f9a080bc0cf6cf26c9be4d7e5ad43ac18950bafb0dcfc959e49481`) and full registry metadata snapshot (SHA-256 `3389bd07f081adae434c439d6e7cc9eadf1da37c51ea8bac72077c822d7fb157`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `17/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
