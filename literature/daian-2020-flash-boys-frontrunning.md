---
title: "Flash Boys 2.0: Frontrunning in Decentralized Exchanges, Miner Extractable Value, and Consensus Instability"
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
reference_key: "daian-2020-flash-boys-frontrunning"
---
# Flash Boys 2.0: Frontrunning in Decentralized Exchanges, Miner Extractable Value, and Consensus Instability

This record registers and evaluates *Flash Boys 2.0: Frontrunning in Decentralized Exchanges, Miner Extractable Value, and Consensus Instability* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Daian, P., Goldfeder, S., Kell, T., Li, Y., Zhao, X., Bentov, I., Breidenbach, L., & Juels, A. (2020). *Flash Boys 2.0: Frontrunning in Decentralized Exchanges, Miner Extractable Value, and Consensus Instability*. IEEE Symposium on Security and Privacy (S&P). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/sp40000.2020.00040).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "daian-2020-flash-boys-frontrunning",
  "type": "paper-conference",
  "title": "Flash Boys 2.0: Frontrunning in Decentralized Exchanges, Miner Extractable Value, and Consensus Instability",
  "author": [
    {
      "given": "Philip",
      "family": "Daian"
    },
    {
      "given": "Steven",
      "family": "Goldfeder"
    },
    {
      "given": "Tyler",
      "family": "Kell"
    },
    {
      "given": "Yunqi",
      "family": "Li"
    },
    {
      "given": "Xueyuan",
      "family": "Zhao"
    },
    {
      "given": "Iddo",
      "family": "Bentov"
    },
    {
      "given": "Lorenz",
      "family": "Breidenbach"
    },
    {
      "given": "Ari",
      "family": "Juels"
    }
  ],
  "container-title": "IEEE Symposium on Security and Privacy (S&P)",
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
  "URL": "https://doi.org/10.1109/sp40000.2020.00040",
  "DOI": "10.1109/sp40000.2020.00040"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/sp40000.2020.00040`, arXiv `1904.05234`, OpenAlex `W3016124762`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `1254` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1129511` bytes, SHA-256 `4443199406a5c63184e87970eb75ebd796290944d7faa9eea2b670ff11011b7e`) and full registry metadata snapshot (SHA-256 `b756729359a09b47823f8f61b2fc22f4b08df207f70d23a7de9d8a71d9abaae3`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `99/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Specific anchor note: Daian et al. (2020) Flash Boys 2.0 priority-gas auctions and consensus-threatening MEV incentives. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
