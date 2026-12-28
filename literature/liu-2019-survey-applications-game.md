---
title: "A Survey on Applications of Game Theory in Blockchain"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "liu-2019-survey-applications-game"
---
# A Survey on Applications of Game Theory in Blockchain

This record registers and evaluates *A Survey on Applications of Game Theory in Blockchain* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Liu, Z., Luong, N. C., Wang, W., Niyato, D. T., Wang, P., Liang, Y., & Kim, D. I. (2019). *A Survey on Applications of Game Theory in Blockchain*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.1902.10865).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "liu-2019-survey-applications-game",
  "type": "report",
  "title": "A Survey on Applications of Game Theory in Blockchain",
  "author": [
    {
      "given": "Ziyao",
      "family": "Liu"
    },
    {
      "given": "Nguyen Cong",
      "family": "Luong"
    },
    {
      "given": "Wenbo",
      "family": "Wang"
    },
    {
      "given": "Dusit Tao",
      "family": "Niyato"
    },
    {
      "given": "Ping",
      "family": "Wang"
    },
    {
      "given": "Ying\u2010Chang",
      "family": "Liang"
    },
    {
      "given": "Dong In",
      "family": "Kim"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.1902.10865",
  "DOI": "10.48550/arxiv.1902.10865"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.1902.10865`, arXiv `1902.10865`, OpenAlex `W2917360260`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `161` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1142382` bytes, SHA-256 `57ef1dcdda6899a3214c615344481e16afe40b9b33b8b00d0b850796434890e2`) and full registry metadata snapshot (SHA-256 `b0f8475e191ffb546dcfd16df87e80b03042328ad8de2d0c4d903dfaf4c66615`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `15/25`, coupled-model relevance `16/25`, citation authority `20/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
