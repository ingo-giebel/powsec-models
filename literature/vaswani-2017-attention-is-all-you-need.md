---
title: "Attention Is All You Need"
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
reference_key: "vaswani-2017-attention-is-all-you-need"
---
# Attention Is All You Need

This record registers and evaluates *Attention Is All You Need* within the scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its neural-architecture application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, Ł., & Polosukhin, I. (2017). *Attention Is All You Need*. Advances in Neural Information Processing Systems, *30*, 5998-6008. Retrieved December 27, 2026, from [primary source](https://proceedings.neurips.cc/paper_files/paper/2017/hash/3f5ee243547dee91fbd053c1c4a845aa-Abstract.html).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "vaswani-2017-attention-is-all-you-need",
  "type": "paper-conference",
  "title": "Attention Is All You Need",
  "author": [
    {
      "given": "Ashish",
      "family": "Vaswani"
    },
    {
      "given": "Noam",
      "family": "Shazeer"
    },
    {
      "given": "Niki",
      "family": "Parmar"
    },
    {
      "given": "Jakob",
      "family": "Uszkoreit"
    },
    {
      "given": "Llion",
      "family": "Jones"
    },
    {
      "given": "Aidan N.",
      "family": "Gomez"
    },
    {
      "given": "\u0141ukasz",
      "family": "Kaiser"
    },
    {
      "given": "Illia",
      "family": "Polosukhin"
    }
  ],
  "container-title": "Advances in Neural Information Processing Systems",
  "volume": "30",
  "page": "5998-6008",
  "issued": {
    "date-parts": [
      [
        2017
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
  "URL": "https://proceedings.neurips.cc/paper_files/paper/2017/hash/3f5ee243547dee91fbd053c1c4a845aa-Abstract.html",
  "DOI": "10.48550/arxiv.1706.03762"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `OpenAlex and arXiv` (DOI `10.48550/arxiv.1706.03762`, arXiv `1706.03762`, OpenAlex `W2626778328`). Inspected verbatim OpenAlex registry abstract and bibliographic scope (`1136` characters of verbatim OpenAlex abstract text; `137789` recorded scholarly citations in OpenAlex on `2026-12-27`). Verified directly against live OpenAlex and arXiv registry endpoints during the Wave-2 neural-architecture and coupled-policy prior-art expansion; raw full-text artifacts and local registry snapshots remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `94/100`: methodological rigor `25/25`, coupled-model relevance `20/25`, citation authority `25/25`, openness and reproducibility `24/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Rounds 5, 16 & 18 Self-Attention & Patch-Attention Time-Series Models (`#fig-atlas-63`, `#fig-atlas-97`) across **M3, M5**.

Replaces recurrent and convolutional sequence recurrence with multi-head scaled dot-product self-attention, residual layer normalization, and positional encodings enabling direct all-to-all token interaction. Specific anchor note: Directly governs Round 5's multi-week hourly volatility Transformer (`study-63-atlas.pdf`, `+0.4%` to `+0.5%` vs HAR) and anchors the self-attention versus linear lag benchmark analysis in Appendix E (`#sec-nn-foundations`). Source-specific methodological boundary: Content-addressed pairwise token attention thrives on semantically rich discrete sequences, whereas single-step numeric financial returns carry minimal semantic content per timestamp and allow pairwise attention weights to overfit spurious historical co-movements.
