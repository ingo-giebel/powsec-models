---
title: "Prediction-Enhanced Monte Carlo: A Machine Learning View on Control Variate"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "li-2024-prediction-enhanced-monte"
---
# Prediction-Enhanced Monte Carlo: A Machine Learning View on Control Variate

This record registers and evaluates *Prediction-Enhanced Monte Carlo: A Machine Learning View on Control Variate* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Li, F., Chen, H., Lin, J., Gupta, A., Tan, X., Zhao, H., Xu, G., Nevmyvaka, Y., Capponi, A., & Lam, H. (2024). *Prediction-Enhanced Monte Carlo: A Machine Learning View on Control Variate*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2412.11257).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "li-2024-prediction-enhanced-monte",
  "type": "report",
  "title": "Prediction-Enhanced Monte Carlo: A Machine Learning View on Control Variate",
  "author": [
    {
      "given": "Fengpei",
      "family": "Li"
    },
    {
      "given": "Haoxian",
      "family": "Chen"
    },
    {
      "given": "Jiahe",
      "family": "Lin"
    },
    {
      "given": "Arkin",
      "family": "Gupta"
    },
    {
      "given": "Xiaowei",
      "family": "Tan"
    },
    {
      "given": "Honglei",
      "family": "Zhao"
    },
    {
      "given": "Gang",
      "family": "Xu"
    },
    {
      "given": "Yuriy",
      "family": "Nevmyvaka"
    },
    {
      "given": "Agostino",
      "family": "Capponi"
    },
    {
      "given": "Henry",
      "family": "Lam"
    }
  ],
  "publisher": "arXiv",
  "issued": {
    "date-parts": [
      [
        2024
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
  "URL": "https://doi.org/10.48550/arxiv.2412.11257",
  "DOI": "10.48550/arxiv.2412.11257"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2412.11257`, arXiv `2412.11257`, OpenAlex `W4405469849`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `8` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `97a321ee9de0779033c51628277f98dc86b8ccbda97e002093b4dfc833c905e9`) are staged outside version control under gitignored `literature/downloads/metadata/li-2024-prediction-enhanced-monte.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `68/100`: methodological rigor `15/25`, coupled-model relevance `15/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
