---
title: "Learning to Forget: Continual Prediction with LSTM"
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
reference_key: "gers-2000-learning-to-forget"
---
# Learning to Forget: Continual Prediction with LSTM

This record registers and evaluates *Learning to Forget: Continual Prediction with LSTM* within the curated post-`M1` prior-art additions of PoW Security Models (tracked separately from the screened Milestone `M1` corpus), documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Gers, F. A., Schmidhuber, J., & Cummins, F. (2000). *Learning to Forget: Continual Prediction with LSTM*. Neural Computation, *12*(10), 2451-2471. Retrieved December 27, 2026, from [primary source](https://doi.org/10.1162/089976600300015015).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "gers-2000-learning-to-forget",
  "type": "article-journal",
  "title": "Learning to Forget: Continual Prediction with LSTM",
  "author": [
    {
      "given": "Felix A.",
      "family": "Gers"
    },
    {
      "given": "Jürgen",
      "family": "Schmidhuber"
    },
    {
      "given": "Fred",
      "family": "Cummins"
    }
  ],
  "container-title": "Neural Computation",
  "volume": "12",
  "issue": "10",
  "page": "2451-2471",
  "issued": {
    "date-parts": [
      [
        2000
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
  "URL": "https://doi.org/10.1162/089976600300015015",
  "DOI": "10.1162/089976600300015015"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `Crossref and OpenAlex` (DOI `10.1162/089976600300015015`, OpenAlex `W2136848157`; inspected verbatim OpenAlex abstract; `7314` recorded scholarly citations in OpenAlex on `2026-12-27`). Added outside the Milestone `M1` PRISMA screening funnel as a curated foundational neural-architecture verification record; raw full-text artifacts remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `25/25`, coupled-model relevance `21/25`, citation authority `25/25`, openness and reproducibility `21/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Appendix E Gated Recurrent Architecture Lineage (`#sec-nn-foundations`) across **M3, M5**.

Introduces the adaptive forget gate to Long Short-Term Memory (`LSTM`) cells so continual input streams without explicit subsequence resets can clear internal cell state and avoid unbounded state growth. Specific anchor note: Correctly credits the LSTM forget gate in Appendix E (`#sec-nn-foundations`), distinguishing it from the original constant-error-carousel plus input/output gate architecture of `hochreiter-1997-long-short-term-memory`. Source-specific methodological boundary: Adaptive state resets improve continual sequence processing on high-SNR streams but do not overcome the low-dimensional daily volatility persistence already spanned by linear HAR regressions.
