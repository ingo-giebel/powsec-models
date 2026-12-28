---
title: "Double-Spend Counterattacks: Threat of Retaliation in Proof-of-Work Systems"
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
reference_key: "moroz-2020-double-spend-counterattacks"
---
# Double-Spend Counterattacks: Threat of Retaliation in Proof-of-Work Systems

This record registers and evaluates *Double-Spend Counterattacks: Threat of Retaliation in Proof-of-Work Systems* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Moroz, D. J., Aronoff, D. J., Narula, N., & Parkes, D. C. (2020). *Double-Spend Counterattacks: Threat of Retaliation in Proof-of-Work Systems*. arXiv. Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/2002.10736), DOI [10.48550/arxiv.2002.10736](https://doi.org/10.48550/arxiv.2002.10736).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "moroz-2020-double-spend-counterattacks",
  "type": "report",
  "title": "Double-Spend Counterattacks: Threat of Retaliation in Proof-of-Work Systems",
  "author": [
    {
      "given": "Daniel J.",
      "family": "Moroz"
    },
    {
      "given": "Daniel J.",
      "family": "Aronoff"
    },
    {
      "given": "Neha",
      "family": "Narula"
    },
    {
      "given": "David C.",
      "family": "Parkes"
    }
  ],
  "publisher": "arXiv",
  "number": "arXiv:2002.10736",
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
  "URL": "https://arxiv.org/abs/2002.10736",
  "DOI": "10.48550/arxiv.2002.10736"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.48550/arxiv.2002.10736`, arXiv `2002.10736`). Inspected abstract and bibliographic scope (679 characters of registry abstract text; `41` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `768444` bytes, SHA-256 `63b8c49f30c4c7415763df05fc70c34d348db8d35667ee6682dff08055d7b6b8`) and full registry metadata snapshot (SHA-256 `99672f81db55654c5f01dfea2250b7746987b0c2b1f9985597d00a5f02ddb38a`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `21/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Moroz et al. (2020) subgame-perfect retaliation dynamics in double-spend counterattacks. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
