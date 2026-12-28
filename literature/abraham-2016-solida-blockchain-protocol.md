---
title: "Solida: A Blockchain Protocol Based on Reconfigurable Byzantine Consensus"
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
reference_key: "abraham-2016-solida-blockchain-protocol"
---
# Solida: A Blockchain Protocol Based on Reconfigurable Byzantine Consensus

This record registers and evaluates *Solida: A Blockchain Protocol Based on Reconfigurable Byzantine Consensus* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Abraham, I., Malkhi, D., Nayak, K., Ren, L., & Spiegelman, A. (2016). *Solida: A Blockchain Protocol Based on Reconfigurable Byzantine Consensus*. arXiv. Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/1612.02916), DOI [10.48550/arxiv.1612.02916](https://doi.org/10.48550/arxiv.1612.02916).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "abraham-2016-solida-blockchain-protocol",
  "type": "report",
  "title": "Solida: A Blockchain Protocol Based on Reconfigurable Byzantine Consensus",
  "author": [
    {
      "given": "Ittai",
      "family": "Abraham"
    },
    {
      "given": "Dahlia",
      "family": "Malkhi"
    },
    {
      "given": "Kartik",
      "family": "Nayak"
    },
    {
      "given": "Ling",
      "family": "Ren"
    },
    {
      "given": "Alexander",
      "family": "Spiegelman"
    }
  ],
  "publisher": "arXiv",
  "number": "arXiv:1612.02916",
  "issued": {
    "date-parts": [
      [
        2016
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
  "URL": "https://arxiv.org/abs/1612.02916",
  "DOI": "10.48550/arxiv.1612.02916"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.48550/arxiv.1612.02916`, arXiv `1612.02916`). Inspected abstract and bibliographic scope (638 characters of registry abstract text; `171` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `461844` bytes, SHA-256 `f690627fc38803cb920006f8e3f274149a817f642f058f38f480652ffa659eec`) and full registry metadata snapshot (SHA-256 `941c12d784456d62f977e5901ce05192f19a35f44a22d6d360230ebfa0b7d303`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `66/100`: methodological rigor `15/25`, coupled-model relevance `18/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
