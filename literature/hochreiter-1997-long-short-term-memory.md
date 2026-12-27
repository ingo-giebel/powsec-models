---
title: "Long Short-Term Memory"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-27"
reference_key: "hochreiter-1997-long-short-term-memory"
---
# Long Short-Term Memory

This record registers and evaluates *Long Short-Term Memory* within the scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its neural-architecture application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hochreiter, S., & Schmidhuber, J. (1997). *Long Short-Term Memory*. Neural Computation, *9*(8), 1735-1780. Retrieved December 27, 2026, from [primary source](https://doi.org/10.1162/neco.1997.9.8.1735).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "hochreiter-1997-long-short-term-memory",
  "type": "article-journal",
  "title": "Long Short-Term Memory",
  "author": [
    {
      "given": "Sepp",
      "family": "Hochreiter"
    },
    {
      "given": "J\u00fcrgen",
      "family": "Schmidhuber"
    }
  ],
  "container-title": "Neural Computation",
  "volume": "9",
  "issue": "8",
  "page": "1735-1780",
  "issued": {
    "date-parts": [
      [
        1997
      ]
    ]
  },
  "accessed": {
    "date-parts": [
      [
        2026,
        12,
        27
      ]
    ]
  },
  "URL": "https://doi.org/10.1162/neco.1997.9.8.1735",
  "DOI": "10.1162/neco.1997.9.8.1735"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `Crossref and OpenAlex` (DOI `10.1162/neco.1997.9.8.1735`, OpenAlex `W2064675550`). Inspected verbatim OpenAlex registry abstract and bibliographic scope (`1205` characters of verbatim OpenAlex abstract text; `142124` recorded scholarly citations in OpenAlex on `2026-12-27`). Verified directly against live Crossref and OpenAlex registry endpoints during the Wave-2 neural-architecture and coupled-policy prior-art expansion; raw full-text artifacts and local registry snapshots remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `91/100`: methodological rigor `25/25`, coupled-model relevance `21/25`, citation authority `25/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Gated Recurrent Sequence Models across Rounds 5, 7 & 12 (Appendix E `#sec-nn-foundations`, `#fig-atlas-62`, `#fig-atlas-80`) across **M3, M5**.

Resolves vanishing and exploding recurrent gradients via constant-error-carousel memory cells protected by multiplicative input and output gates, enabling credit assignment across long temporal lags. Specific anchor note: Establishes the gated recurrent memory family synthesized in Appendix E (`#sec-nn-foundations`) alongside its streamlined GRU descendant (`cho-2014-gru`, `#fig-atlas-62`, `#fig-atlas-80`). Source-specific methodological boundary: Gated memory cells add substantial parameter overhead to retain arbitrary state sequences, whereas financial volatility persistence decays smoothly across daily, weekly, and monthly scales already spanned by three linear HAR averages (`-0.7%` to `-0.9%` vs HAR in Round 5).
