---
title: "Deep Learning for Portfolio Optimization"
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
reference_key: "zhang-2020-deep-learning-portfolio-optimization"
---
# Deep Learning for Portfolio Optimization

This record registers and evaluates *Deep Learning for Portfolio Optimization* within the scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its neural-architecture application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Zhang, Z., Zohren, S., & Roberts, S. (2020). *Deep Learning for Portfolio Optimization*. The Journal of Financial Data Science, *2*(4), 8-20. Retrieved December 27, 2026, from [primary source](https://doi.org/10.3905/jfds.2020.1.042).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "zhang-2020-deep-learning-portfolio-optimization",
  "type": "article-journal",
  "title": "Deep Learning for Portfolio Optimization",
  "author": [
    {
      "given": "Zihao",
      "family": "Zhang"
    },
    {
      "given": "Stefan",
      "family": "Zohren"
    },
    {
      "given": "Stephen",
      "family": "Roberts"
    }
  ],
  "container-title": "The Journal of Financial Data Science",
  "volume": "2",
  "issue": "4",
  "page": "8-20",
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
        27
      ]
    ]
  },
  "URL": "https://doi.org/10.3905/jfds.2020.1.042",
  "DOI": "10.3905/jfds.2020.1.042"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `Crossref, OpenAlex, and arXiv` (DOI `10.3905/jfds.2020.1.042`, arXiv `2005.13665`, OpenAlex `W3032048943`). Inspected verbatim OpenAlex registry abstract and bibliographic scope (`1863` characters of verbatim OpenAlex abstract text; `311` recorded scholarly citations in OpenAlex on `2026-12-27`). Verified directly against live Crossref, OpenAlex, and arXiv registry endpoints during the Wave-2 neural-architecture and coupled-policy prior-art expansion; raw full-text artifacts and local registry snapshots remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `88/100`: methodological rigor `22/25`, coupled-model relevance `24/25`, citation authority `20/25`, openness and reproducibility `22/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Portfolio Execution, and Fire-Sale Impact*), supporting Rounds 17-19 End-to-End Differentiable Portfolio Allocation Policies (`#fig-atlas-99`..`101`, `#fig-atlas-113`..`122`) across **M3, M5**.

Feeds asset prices and returns into deep sequence networks trained end-to-end to emit portfolio weights maximizing the portfolio Sharpe ratio directly, bypassing two-step return forecasting and mean-variance optimization (with transaction costs applied in evaluation reporting rather than via recursive prior-position state feedback as in `moody-2001-direct-reinforcement`). Specific anchor note: Directly governs Round 17's `Direct wealth policy` (`study-99-atlas.pdf`) and `Direct time-delay policy` (`study-101-atlas.pdf`), as well as the differentiable net-wealth training objective shared across Rounds 18 and 19. Source-specific methodological boundary: End-to-end Sharpe or log-wealth optimization without explicit holding-state hysteresis still suffers excessive turnover (`12.4x/yr` in `#fig-atlas-99`) and fails circular-shift timing tests (`p_adj = 0.327`) when single-asset regime trends reverse abruptly.
