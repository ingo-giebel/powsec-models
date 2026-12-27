---
title: "Corporate Debt Value, Bond Covenants, and Optimal Capital Structure"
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
reference_key: "leland-1994-corporate-debt-value"
---
# Corporate Debt Value, Bond Covenants, and Optimal Capital Structure

This record registers and evaluates *Corporate Debt Value, Bond Covenants, and Optimal Capital Structure* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Leland, H. E. (1994). *Corporate Debt Value, Bond Covenants, and Optimal Capital Structure*. The Journal of Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1111/j.1540-6261.1994.tb02452.x).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "leland-1994-corporate-debt-value",
  "type": "article-journal",
  "title": "Corporate Debt Value, Bond Covenants, and Optimal Capital Structure",
  "author": [
    {
      "given": "Hayne E.",
      "family": "Leland"
    }
  ],
  "container-title": "The Journal of Finance",
  "issued": {
    "date-parts": [
      [
        1994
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
  "URL": "https://doi.org/10.1111/j.1540-6261.1994.tb02452.x",
  "DOI": "10.1111/j.1540-6261.1994.tb02452.x"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1111/j.1540-6261.1994.tb02452.x`, OpenAlex `W2154044885`). Inspected abstract and bibliographic scope (619 characters of registry abstract text; `3286` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `60377e4109317d96fba96d280577ea56521a470ce981e91ce3129b033746900f`) are staged outside version control under gitignored `literature/downloads/metadata/leland-1994-corporate-debt-value.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `94/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Specific anchor note: Leland (1994) JF endogenous bankruptcy boundary, debt covenants, and leverage structure. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
