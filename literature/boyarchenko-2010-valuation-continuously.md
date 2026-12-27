---
title: "VALUATION OF CONTINUOUSLY MONITORED DOUBLE BARRIER OPTIONS AND RELATED SECURITIES"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "boyarchenko-2010-valuation-continuously"
---
# VALUATION OF CONTINUOUSLY MONITORED DOUBLE BARRIER OPTIONS AND RELATED SECURITIES

This record registers and evaluates *VALUATION OF CONTINUOUSLY MONITORED DOUBLE BARRIER OPTIONS AND RELATED SECURITIES* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Boyarchenko, M., & Levendorskiǐ, S. (2010). *VALUATION OF CONTINUOUSLY MONITORED DOUBLE BARRIER OPTIONS AND RELATED SECURITIES*. Mathematical Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1111/j.1467-9965.2010.00469.x).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "boyarchenko-2010-valuation-continuously",
  "type": "article-journal",
  "title": "VALUATION OF CONTINUOUSLY MONITORED DOUBLE BARRIER OPTIONS AND RELATED SECURITIES",
  "author": [
    {
      "given": "Mitya",
      "family": "Boyarchenko"
    },
    {
      "given": "Sergei",
      "family": "Levendorski\u01d0"
    }
  ],
  "container-title": "Mathematical Finance",
  "issued": {
    "date-parts": [
      [
        2010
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
  "URL": "https://doi.org/10.1111/j.1467-9965.2010.00469.x",
  "DOI": "10.1111/j.1467-9965.2010.00469.x"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1111/j.1467-9965.2010.00469.x`, OpenAlex `W2318252431`). Inspected abstract and bibliographic scope (1000 characters of registry abstract text; `61` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `2ccbaf3c9b73c0791828497a33b284f75e480aae5c155cc1c46c5199f43fb0d2`) are staged outside version control under gitignored `literature/downloads/metadata/boyarchenko-2010-valuation-continuously.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
