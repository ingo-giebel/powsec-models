---
title: "Spot Bitcoin ETFs: The Effect of Fund Flows on Bitcoin Price Formation"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "mazur-2025-spot-bitcoin-etfs"
---
# Spot Bitcoin ETFs: The Effect of Fund Flows on Bitcoin Price Formation

This record registers and evaluates *Spot Bitcoin ETFs: The Effect of Fund Flows on Bitcoin Price Formation* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Mazur, M., & Polyzos, E. (2025). *Spot Bitcoin ETFs: The Effect of Fund Flows on Bitcoin Price Formation*. The Journal of Alternative Investments, *27*(4), 110-123. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3905/jai.2025.1.239).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "mazur-2025-spot-bitcoin-etfs",
  "type": "article-journal",
  "title": "Spot Bitcoin ETFs: The Effect of Fund Flows on Bitcoin Price Formation",
  "author": [
    {
      "given": "Mieszko",
      "family": "Mazur"
    },
    {
      "given": "Efstathios",
      "family": "Polyzos"
    }
  ],
  "container-title": "The Journal of Alternative Investments",
  "publisher": "With Intelligence LLC",
  "volume": "27",
  "issue": "4",
  "page": "110-123",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.3905/jai.2025.1.239",
  "DOI": "10.3905/jai.2025.1.239"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (`W4407860113`; published journal DOI `10.3905/jai.2025.1.239`, earlier SSRN preprint DOI `10.2139/ssrn.4810965`). Inspected abstract and bibliographic scope (960 characters of registry abstract text inspected under the earlier SSRN preprint DOI `10.2139/ssrn.4810965`; `20` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `99afeb9f7072cd1dd0e945b9c12d49a229a844e35e14097b5c833dac50adfb16`) are staged outside version control under gitignored `literature/downloads/metadata/mazur-2025-spot-bitcoin-etfs.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Published journal DOI (`10.3905/jai.2025.1.239`), volume (`27`), issue (`4`), page span (`110-123`), and publisher (`With Intelligence LLC`) for *The Journal of Alternative Investments* were reconciled on `2026-12-29` against the Crossref DOI registry; the inspected abstract was read under the earlier SSRN preprint DOI `10.2139/ssrn.4810965`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `96/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `22/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Specific anchor note: Mazur & Polyzos (2024) early empirical analysis of U.S. Spot Bitcoin ETF launch flows; launch-window price/flow comovement does not identify causal stress outflow elasticity. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
