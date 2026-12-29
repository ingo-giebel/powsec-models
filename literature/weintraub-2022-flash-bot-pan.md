---
title: "A flash(bot) in the pan: measuring maximal extractable value in private pools"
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
reference_key: "weintraub-2022-flash-bot-pan"
---
# A flash(bot) in the pan: measuring maximal extractable value in private pools

This record registers and evaluates *A flash(bot) in the pan: measuring maximal extractable value in private pools* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Weintraub, B., Torres, C. F., Nita-Rotaru, C., & State, R. (2022). *A flash(bot) in the pan: measuring maximal extractable value in private pools*. ACM Internet Measurement Conference (IMC). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3517745.3561448).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "weintraub-2022-flash-bot-pan",
  "type": "paper-conference",
  "title": "A flash(bot) in the pan: measuring maximal extractable value in private pools",
  "author": [
    {
      "given": "Ben",
      "family": "Weintraub"
    },
    {
      "given": "Christof Ferreira",
      "family": "Torres"
    },
    {
      "given": "Cristina",
      "family": "Nita-Rotaru"
    },
    {
      "given": "Radu",
      "family": "State"
    }
  ],
  "container-title": "ACM Internet Measurement Conference (IMC)",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.1145/3517745.3561448",
  "DOI": "10.1145/3517745.3561448"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3517745.3561448`, arXiv `2206.04185`, OpenAlex `W4281638018`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `163` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1172331` bytes, SHA-256 `f5b02e55bcd07a4ba108ada42f0906b28949bd34c51aefe13c3b2ce08b5be905`) and full registry metadata snapshot (SHA-256 `34a32fef65137dce879e82d363c2d443d8259e36bcf348bd169f1dcd4713b8ac`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `83/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
