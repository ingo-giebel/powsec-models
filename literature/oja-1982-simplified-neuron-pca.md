---
title: "Simplified neuron model as a principal component analyzer"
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
reference_key: "oja-1982-simplified-neuron-pca"
---
# Simplified neuron model as a principal component analyzer

This record registers and evaluates *Simplified neuron model as a principal component analyzer* within the scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its neural-architecture application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Oja, E. (1982). *Simplified neuron model as a principal component analyzer*. Journal of Mathematical Biology, *15*(3), 267-273. Retrieved December 27, 2026, from [primary source](https://doi.org/10.1007/BF00275687).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "oja-1982-simplified-neuron-pca",
  "type": "article-journal",
  "title": "Simplified neuron model as a principal component analyzer",
  "author": [
    {
      "given": "Erkki",
      "family": "Oja"
    }
  ],
  "container-title": "Journal of Mathematical Biology",
  "volume": "15",
  "issue": "3",
  "page": "267-273",
  "issued": {
    "date-parts": [
      [
        1982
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
  "URL": "https://doi.org/10.1007/BF00275687",
  "DOI": "10.1007/BF00275687"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `Crossref and OpenAlex` (DOI `10.1007/BF00275687`, OpenAlex `W2432567885`). Inspected bibliographic registry record, venue classification, and citation metadata (no verbatim registry abstract returned by Crossref or OpenAlex; `3014` recorded scholarly citations in OpenAlex on `2026-12-27`). Verified directly against live Crossref and OpenAlex registry endpoints during the Wave-2 neural-architecture and coupled-policy prior-art expansion; raw full-text artifacts and local registry snapshots remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `86/100`: methodological rigor `25/25`, coupled-model relevance `20/25`, citation authority `24/25`, openness and reproducibility `17/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Rounds 15 & 19 Fast-Weight Hebbian Plasticity (`FASTWEIGHT_OJA`, `FASTWEIGHT_OJA_HOMEOSTATIC`, `#fig-atlas-90`, `#fig-atlas-117`) across **M3, M5**.

Derives the stabilized local Hebbian synaptic rule `Delta w = eta y (x - y w)` that prevents unbounded Hebbian weight divergence and converges asymptotically to the dominant eigenvector of the input covariance matrix. Specific anchor note: Directly governs the online synaptic trace normalization in Round 15 (`study-90-atlas.pdf`) and Round 19's `FASTWEIGHT_OJA_HOMEOSTATIC` allocation policy (`study-117-atlas.pdf`). Source-specific methodological boundary: Tracking the leading variance subspace online captures contemporaneous volatility spikes (similar to absorption-ratio principal components) rather than signed forward 30-day return premia, yielding zero significant gain over static-weight twins (`0/7` Round 19 gates passed).
