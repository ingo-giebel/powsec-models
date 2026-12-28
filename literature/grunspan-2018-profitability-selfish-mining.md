---
title: "On profitability of selfish mining"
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
reference_key: "grunspan-2018-profitability-selfish-mining"
---
# On profitability of selfish mining

This record registers and evaluates *On profitability of selfish mining* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Grunspan, C., & Pérez-Marco, R. (2018). *On profitability of selfish mining*. arXiv. Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/1805.08281), DOI [10.48550/arxiv.1805.08281](https://doi.org/10.48550/arxiv.1805.08281).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "grunspan-2018-profitability-selfish-mining",
  "type": "report",
  "title": "On profitability of selfish mining",
  "author": [
    {
      "given": "Cyril",
      "family": "Grunspan"
    },
    {
      "given": "Ricardo",
      "family": "P\u00e9rez-Marco"
    }
  ],
  "publisher": "arXiv",
  "number": "arXiv:1805.08281",
  "issued": {
    "date-parts": [
      [
        2018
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
  "URL": "https://arxiv.org/abs/1805.08281",
  "DOI": "10.48550/arxiv.1805.08281"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.48550/arxiv.1805.08281`, arXiv `1805.08281`). Inspected abstract and bibliographic scope (963 characters of registry abstract text; `46` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). Authoritative bibliographic metadata and abstract provenance (SHA-256 `dba2efe9d61b25d4d7cc32c7649c8ade8d99dd17f33a06c7c6f364b28ff3e639`) are staged outside version control under gitignored `literature/downloads/metadata/grunspan-2018-profitability-selfish-mining.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `21/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Grunspan & Perez-Marco (2018) proof that selfish mining becomes profitable specifically via DAA epoch dilation. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
