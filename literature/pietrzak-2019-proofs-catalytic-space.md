---
title: "Proofs of Catalytic Space"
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
reference_key: "pietrzak-2019-proofs-catalytic-space"
---
# Proofs of Catalytic Space

This record registers and evaluates *Proofs of Catalytic Space* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Pietrzak, K. (2019). *Proofs of Catalytic Space*. In *10th Innovations in Theoretical Computer Science Conference (ITCS 2019), LIPIcs, Volume 124* (pp. 59:1-59:25). Schloss Dagstuhl – Leibniz-Zentrum für Informatik. Retrieved December 7, 2026, from [primary source](https://doi.org/10.4230/lipics.itcs.2019.59).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "pietrzak-2019-proofs-catalytic-space",
  "type": "paper-conference",
  "title": "Proofs of Catalytic Space",
  "author": [
    {
      "given": "Krzysztof",
      "family": "Pietrzak"
    }
  ],
  "container-title": "10th Innovations in Theoretical Computer Science Conference (ITCS 2019), LIPIcs, Volume 124",
  "publisher": "Schloss Dagstuhl \u2013 Leibniz-Zentrum f\u00fcr Informatik",
  "volume": "124",
  "page": "59:1-59:25",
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
  "URL": "https://doi.org/10.4230/lipics.itcs.2019.59",
  "DOI": "10.4230/lipics.itcs.2019.59"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.4230/lipics.itcs.2019.59`, OpenAlex `W2794842518`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `28` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `822884` bytes, SHA-256 `98e3abf5061317f20c4de2736cf33aa1579219055f9d85188032c2341c03b89d`) and full registry metadata snapshot (SHA-256 `ca2c68df991921d838c8906d3a103aa09288af10b4119bf762285aee52ec47f9`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Publication type, conference proceedings title (`10th Innovations in Theoretical Computer Science Conference (ITCS 2019), LIPIcs, Volume 124`), page span (`59:1-59:25`), and publisher (`Schloss Dagstuhl – Leibniz-Zentrum für Informatik`) were reconciled on `2026-12-29` against the DataCite DOI registry.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
