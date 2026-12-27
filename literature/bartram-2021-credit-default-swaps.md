---
title: "Credit Default Swaps around the World"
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
reference_key: "bartram-2021-credit-default-swaps"
---
# Credit Default Swaps around the World

This record registers and evaluates *Credit Default Swaps around the World* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bartram, S. M., Conrad, J. S., Lee, J., & Subrahmanyam, M. G. (2021). *Credit Default Swaps around the World*. Review of Financial Studies. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1093/rfs/hhab092).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bartram-2021-credit-default-swaps",
  "type": "article-journal",
  "title": "Credit Default Swaps around the World",
  "author": [
    {
      "given": "S\u00f6hnke M.",
      "family": "Bartram"
    },
    {
      "given": "Jennifer S.",
      "family": "Conrad"
    },
    {
      "given": "Jongsub",
      "family": "Lee"
    },
    {
      "given": "Marti G.",
      "family": "Subrahmanyam"
    }
  ],
  "container-title": "Review of Financial Studies",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://doi.org/10.1093/rfs/hhab092",
  "DOI": "10.1093/rfs/hhab092"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1093/rfs/hhab092`, OpenAlex `W3121867537`). Inspected abstract and bibliographic scope (637 characters of registry abstract text; `47` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `6c659a343cbc6c8843ee19e9a5f72cbb728a19abe68db4bf1cfe718793d9b39d`) are staged outside version control under gitignored `literature/downloads/metadata/bartram-2021-credit-default-swaps.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
