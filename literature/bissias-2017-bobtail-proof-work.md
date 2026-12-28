---
title: "Bobtail: A Proof-of-Work Target that Minimizes Blockchain Mining Variance (Draft)"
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
reference_key: "bissias-2017-bobtail-proof-work"
---
# Bobtail: A Proof-of-Work Target that Minimizes Blockchain Mining Variance (Draft)

This record registers and evaluates *Bobtail: A Proof-of-Work Target that Minimizes Blockchain Mining Variance (Draft)* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bissias, G., & Levine, B. N. (2017). *Bobtail: A Proof-of-Work Target that Minimizes Blockchain Mining Variance (Draft)*. arXiv. Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/1709.08750), DOI [10.48550/arxiv.1709.08750](https://doi.org/10.48550/arxiv.1709.08750).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bissias-2017-bobtail-proof-work",
  "type": "report",
  "title": "Bobtail: A Proof-of-Work Target that Minimizes Blockchain Mining Variance (Draft)",
  "author": [
    {
      "given": "George",
      "family": "Bissias"
    },
    {
      "given": "Brian Neil",
      "family": "Levine"
    }
  ],
  "publisher": "arXiv",
  "number": "arXiv:1709.08750",
  "issued": {
    "date-parts": [
      [
        2017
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
  "URL": "https://arxiv.org/abs/1709.08750",
  "DOI": "10.48550/arxiv.1709.08750"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.48550/arxiv.1709.08750`, arXiv `1709.08750`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `14` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `1006813` bytes, SHA-256 `e67fd642985220e36d8da620ff1c9a2e55c49259d9d2d6b4dfa75cc7791e1d93`) and full registry metadata snapshot (SHA-256 `27b42c45e5a233f97a9e20451c98d8615c1d548b45eb4ba4228bd112e372ea5b`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `21/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Bissias & Levine (2017) Bobtail low-variance PoW block-time comparator highlighting Poisson tail risk. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
