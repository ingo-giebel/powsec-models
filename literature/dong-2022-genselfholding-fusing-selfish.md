---
title: "GenSelfHolding: Fusing Selfish Mining and Block Withholding Attacks on Bitcoin Revisited"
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
reference_key: "dong-2022-genselfholding-fusing-selfish"
---
# GenSelfHolding: Fusing Selfish Mining and Block Withholding Attacks on Bitcoin Revisited

This record registers and evaluates *GenSelfHolding: Fusing Selfish Mining and Block Withholding Attacks on Bitcoin Revisited* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Dong, X., & Gao, S. (2022). *GenSelfHolding: Fusing Selfish Mining and Block Withholding Attacks on Bitcoin Revisited*. Journal of Networking and Network Applications. Retrieved December 7, 2026, from [primary source](https://doi.org/10.33969/j-nana.2022.020102).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "dong-2022-genselfholding-fusing-selfish",
  "type": "article-journal",
  "title": "GenSelfHolding: Fusing Selfish Mining and Block Withholding Attacks on Bitcoin Revisited",
  "author": [
    {
      "given": "Xuewen",
      "family": "Dong"
    },
    {
      "given": "Sheng",
      "family": "Gao"
    }
  ],
  "container-title": "Journal of Networking and Network Applications",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.33969/j-nana.2022.020102",
  "DOI": "10.33969/j-nana.2022.020102"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.33969/j-nana.2022.020102`, OpenAlex `W4226118489`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `2` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2194001` bytes, SHA-256 `d85c27039f16d99259fd09ec9b3def3a11372635af47cc0d30577413f503d611`) and full registry metadata snapshot (SHA-256 `3c600a306567911f36d9f6ed8582965f61f7e4416bd0941565076efc099425b2`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `20/25`, citation authority `9/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
