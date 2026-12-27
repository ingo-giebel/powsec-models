---
title: "Do ETFs Increase Volatility?"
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
reference_key: "ben-2014-etfs-increase-volatility"
---
# Do ETFs Increase Volatility?

This record registers and evaluates *Do ETFs Increase Volatility?* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Ben-David, I., Franzoni, F. A., & Moussawi, R. (2018). *Do ETFs Increase Volatility?*. The Journal of Finance, *73*(6), 2471-2535. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1111/jofi.12727).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "ben-2014-etfs-increase-volatility",
  "type": "article-journal",
  "title": "Do ETFs Increase Volatility?",
  "author": [
    {
      "given": "Itzhak",
      "family": "Ben-David"
    },
    {
      "given": "Francesco A.",
      "family": "Franzoni"
    },
    {
      "given": "Rabih",
      "family": "Moussawi"
    }
  ],
  "container-title": "The Journal of Finance",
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
  "URL": "https://doi.org/10.1111/jofi.12727",
  "DOI": "10.1111/jofi.12727",
  "volume": "73",
  "issue": "6",
  "page": "2471-2535"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1111/jofi.12727`, OpenAlex `W2893004677`). Inspected abstract and bibliographic scope (696 characters of registry abstract text; `809` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `74db2f324ca23c003a0dd1053f5f105adff6c9c1e4bc50881fc92f54fc5668ee`) are staged outside version control under gitignored `literature/downloads/metadata/ben-2014-etfs-increase-volatility.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `99/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P07`** (*Spot Bitcoin ETFs, Futures Basis Arbitrage, and Corporate BTC Treasury Spirals*), supporting **Engine 5b (Spot ETF AP flows, CME basis/OI unwinds, corporate convertible debt, index exclusion)** across **M1 (ETF & MSTR/index corpus), M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Models authorized-participant (AP) ETF creation/redemption frictions under liquidity mismatch, CME cash-and-carry basis compression, structural corporate credit/convertible-debt waterfalls, and mechanical equity-index exclusion outflows. Specific anchor note: Ben-David-Franzoni-Moussawi (2018) JF transmission of ETF arbitrage demand shocks to underlying volatility. Pillar methodological boundary: Early post-launch Spot ETF comovement studies do not by themselves identify causal stress outflow elasticities, and contractual unsecured convertible-debt maturities must be distinguished from instantaneous margin-call liquidations.
