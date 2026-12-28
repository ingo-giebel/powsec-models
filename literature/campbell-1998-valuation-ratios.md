---
title: "Valuation Ratios and the Long-Run Stock Market Outlook"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-27"
reference_key: "campbell-1998-valuation-ratios"
---
# Valuation Ratios and the Long-Run Stock Market Outlook

This record registers and evaluates *Valuation Ratios and the Long-Run Stock Market Outlook* within the curated post-`M1` prior-art additions of PoW Security Models (tracked separately from the screened Milestone `M1` corpus), documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Campbell, J. Y., & Shiller, R. J. (1998). *Valuation Ratios and the Long-Run Stock Market Outlook*. The Journal of Portfolio Management, *24*(2), 11-26. Retrieved December 27, 2026, from [primary source](https://doi.org/10.3905/jpm.24.2.11).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "campbell-1998-valuation-ratios",
  "type": "article-journal",
  "title": "Valuation Ratios and the Long-Run Stock Market Outlook",
  "author": [
    {
      "given": "John Y.",
      "family": "Campbell"
    },
    {
      "given": "Robert J.",
      "family": "Shiller"
    }
  ],
  "container-title": "The Journal of Portfolio Management",
  "volume": "24",
  "issue": "2",
  "page": "11-26",
  "issued": {
    "date-parts": [
      [
        1998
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
  "URL": "https://doi.org/10.3905/jpm.24.2.11",
  "DOI": "10.3905/jpm.24.2.11"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `Crossref and OpenAlex` (DOI `10.3905/jpm.24.2.11`, OpenAlex `W2133396489`; inspected verbatim OpenAlex abstract; `868` recorded scholarly citations in OpenAlex on `2026-12-27`). Added outside the Milestone `M1` PRISMA screening funnel as a curated macro-valuation citation-verification record; raw full-text artifacts remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `90/100`: methodological rigor `24/25`, coupled-model relevance `21/25`, citation authority `25/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Round 13 Macro-Equity Inputs Motivation (`#sec-macro-shares`) across **M3, M5**.

Examines aggregate valuation price ratios—specifically price-earnings (`P/E`, including smoothed ten-year earnings) and dividend-price (`D/P`) ratios—and reports that the ratios forecast stock price changes rather than subsequent dividend or earnings growth. High equity valuations show as elevated price-earnings ratios and low (depressed) dividend-price ratios, and both precede weak long-run real stock returns. Specific anchor note: Cited in `#sec-macro-shares` specifically for the long-horizon predictability of `P/E` and `D/P` valuation price ratios (distinct from our Round 13 feature transform to excess CAPE earnings yield). Source-specific methodological boundary: Long-horizon (ten-year) valuation predictability does not translate into short-horizon weekly crash timing.
