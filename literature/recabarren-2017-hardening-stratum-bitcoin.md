---
title: "Hardening Stratum, the Bitcoin Pool Mining Protocol"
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
reference_key: "recabarren-2017-hardening-stratum-bitcoin"
---
# Hardening Stratum, the Bitcoin Pool Mining Protocol

This record registers and evaluates *Hardening Stratum, the Bitcoin Pool Mining Protocol* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Recabarren, R., & Cărbunar, B. (2017). *Hardening Stratum, the Bitcoin Pool Mining Protocol*. Proceedings on Privacy Enhancing Technologies. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1515/popets-2017-0028).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "recabarren-2017-hardening-stratum-bitcoin",
  "type": "article-journal",
  "title": "Hardening Stratum, the Bitcoin Pool Mining Protocol",
  "author": [
    {
      "given": "Ruben",
      "family": "Recabarren"
    },
    {
      "given": "Bogdan",
      "family": "C\u0103rbunar"
    }
  ],
  "container-title": "Proceedings on Privacy Enhancing Technologies",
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
  "URL": "https://doi.org/10.1515/popets-2017-0028",
  "DOI": "10.1515/popets-2017-0028"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1515/popets-2017-0028`, arXiv `1703.06545`, OpenAlex `W2604248381`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `52` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `11c3bee76d1510bfa8d24181810e8816744a9c3b7f34bebf6413f3afc737aeda`) are staged outside version control under gitignored `literature/downloads/metadata/recabarren-2017-hardening-stratum-bitcoin.json`; unauthenticated publisher HTTP retrieval returned a landing, redirect, or anti-bot challenge shell rather than verifiable primary full text, so no local full-text artifact is claimed.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `95/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Recabarren & Carbunar PoPETs'17 Hardening Stratum against passive/active pool wiretap attacks. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
