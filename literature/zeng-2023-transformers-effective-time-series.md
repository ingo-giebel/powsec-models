---
title: "Are Transformers Effective for Time Series Forecasting?"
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
reference_key: "zeng-2023-transformers-effective-time-series"
---
# Are Transformers Effective for Time Series Forecasting?

This record registers and evaluates *Are Transformers Effective for Time Series Forecasting?* within the scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its neural-architecture application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Zeng, A., Chen, M., Zhang, L., & Xu, Q. (2023). *Are Transformers Effective for Time Series Forecasting?*. Proceedings of the AAAI Conference on Artificial Intelligence, *37*(9), 11121-11128. Retrieved December 27, 2026, from [primary source](https://doi.org/10.1609/aaai.v37i9.26317).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "zeng-2023-transformers-effective-time-series",
  "type": "paper-conference",
  "title": "Are Transformers Effective for Time Series Forecasting?",
  "author": [
    {
      "given": "Ailing",
      "family": "Zeng"
    },
    {
      "given": "Muxi",
      "family": "Chen"
    },
    {
      "given": "Lei",
      "family": "Zhang"
    },
    {
      "given": "Qiang",
      "family": "Xu"
    }
  ],
  "container-title": "Proceedings of the AAAI Conference on Artificial Intelligence",
  "volume": "37",
  "issue": "9",
  "page": "11121-11128",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.1609/aaai.v37i9.26317",
  "DOI": "10.1609/aaai.v37i9.26317"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `Crossref, OpenAlex, and arXiv` (DOI `10.1609/aaai.v37i9.26317`, arXiv `2205.13504`, OpenAlex `W4382203079`). Inspected verbatim OpenAlex registry abstract and bibliographic scope (`1468` characters of verbatim OpenAlex abstract text; `6830` recorded scholarly citations in OpenAlex on `2026-12-27`). Verified directly against live Crossref, OpenAlex, and arXiv registry endpoints during the Wave-2 neural-architecture and coupled-policy prior-art expansion; raw full-text artifacts and local registry snapshots remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `96/100`: methodological rigor `24/25`, coupled-model relevance `23/25`, citation authority `25/25`, openness and reproducibility `24/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Linear Baseline Mandate across Rounds 5, 16, 18, 19 & 20 (Appendix E `#sec-nn-foundations`) across **M3, M5**.

Demonstrates that permutation-invariant self-attention degrades temporal order information in numerical time series and that embarrassingly simple single-layer direct linear lag projections (`LTSF-Linear` / `DLinear` / `NLinear`) outperform complex Transformers across standard multi-horizon benchmarks. Specific anchor note: Directly motivates our mandatory matched linear Ridge / HAR baselines in every neural study (`S18`-`S23`), empirically confirmed when linear models beat neural architectures on Round 16 crossing/direction AUC (`0.605`/`0.737`), Round 18 endpoint AUC (`0.679` vs `0.597`), and Round 19 wealth (`$1,233,567`). Source-specific methodological boundary: Even `DLinear`-style direct multi-horizon linear projections require stationary lag autocovariances; on 30-day to 252-day Bitcoin and equity returns, linear Ridge beats overparameterized neural nets in calibration yet still fails strict circular-shift market-timing gates.
