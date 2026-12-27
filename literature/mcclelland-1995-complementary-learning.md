---
title: "Why there are complementary learning systems in the hippocampus and neocortex: Insights from the successes and failures of connectionist models of learning and memory"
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
reference_key: "mcclelland-1995-complementary-learning"
---
# Why there are complementary learning systems in the hippocampus and neocortex: Insights from the successes and failures of connectionist models of learning and memory

This record registers and evaluates *Why there are complementary learning systems in the hippocampus and neocortex: Insights from the successes and failures of connectionist models of learning and memory* within the scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its neural-architecture application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

McClelland, J. L., McNaughton, B. L., & O'Reilly, R. C. (1995). *Why there are complementary learning systems in the hippocampus and neocortex: Insights from the successes and failures of connectionist models of learning and memory*. Psychological Review, *102*(3), 419-457. Retrieved December 27, 2026, from [primary source](https://doi.org/10.1037/0033-295X.102.3.419).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "mcclelland-1995-complementary-learning",
  "type": "article-journal",
  "title": "Why there are complementary learning systems in the hippocampus and neocortex: Insights from the successes and failures of connectionist models of learning and memory",
  "author": [
    {
      "given": "James L.",
      "family": "McClelland"
    },
    {
      "given": "Bruce L.",
      "family": "McNaughton"
    },
    {
      "given": "Randall C.",
      "family": "O'Reilly"
    }
  ],
  "container-title": "Psychological Review",
  "volume": "102",
  "issue": "3",
  "page": "419-457",
  "issued": {
    "date-parts": [
      [
        1995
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
  "URL": "https://doi.org/10.1037/0033-295X.102.3.419",
  "DOI": "10.1037/0033-295X.102.3.419"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `Crossref and OpenAlex` (DOI `10.1037/0033-295X.102.3.419`, OpenAlex `W2047057213`). Inspected verbatim OpenAlex registry abstract and bibliographic scope (`955` characters of verbatim OpenAlex abstract text; `7014` recorded scholarly citations in OpenAlex on `2026-12-27`). Verified directly against live Crossref and OpenAlex registry endpoints during the Wave-2 neural-architecture and coupled-policy prior-art expansion; raw full-text artifacts and local registry snapshots remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `87/100`: methodological rigor `24/25`, coupled-model relevance `20/25`, citation authority `25/25`, openness and reproducibility `18/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Round 20 Dual-System Architecture (`NN1`/`NN2`) and Online Plasticity Tri-Comparison across **M3, M5**.

Establishes why connectionist learners suffer catastrophic interference when rapid online updates overwrite slow structural representations, motivating separated slow cortical and fast context-sensitive subsystems. Specific anchor note: Motivates both the `NN1`/`NN2` sensory-versus-deliberation split and Round 20's online plasticity audit comparing frozen (`kappa = 0`), unconditional loss-only (`kappa = 0.1`), and mistake-gated regret updates. Source-specific methodological boundary: Separating slow and fast weights prevents catastrophic forgetting only when fast updates are gated on genuine distributional shifts; unanchored daily financial updates either drift into a risk-free `BIL` fixed point or chase noisy single-day reversals.
