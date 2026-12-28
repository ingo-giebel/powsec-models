---
title: "GhostCite: A Large-Scale Analysis of Citation Validity in the Age of Large Language Models"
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
reference_key: "xu-2026-ghostcite-large-scale"
---
# GhostCite: A Large-Scale Analysis of Citation Validity in the Age of Large Language Models

This record registers and evaluates *GhostCite: A Large-Scale Analysis of Citation Validity in the Age of Large Language Models* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Xu, Z., Qiu, Y., Sun, L., Miao, F., Wu, F., Li, X., Wang, X., Lu, H., Zhang, Z., Hu, Y., Li, J., Jin, L., Zhang, F., Luo, R., Liu, X., Li, Y., & Liu, J. (2026). *GhostCite: A Large-Scale Analysis of Citation Validity in the Age of Large Language Models*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2602.06718).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "xu-2026-ghostcite-large-scale",
  "type": "report",
  "title": "GhostCite: A Large-Scale Analysis of Citation Validity in the Age of Large Language Models",
  "author": [
    {
      "given": "Zuyao",
      "family": "Xu"
    },
    {
      "given": "Yuqi",
      "family": "Qiu"
    },
    {
      "given": "Lu",
      "family": "Sun"
    },
    {
      "given": "Fasheng",
      "family": "Miao"
    },
    {
      "given": "Fubin",
      "family": "Wu"
    },
    {
      "given": "Xiang",
      "family": "Li"
    },
    {
      "given": "Xinyi",
      "family": "Wang"
    },
    {
      "given": "Haozhe",
      "family": "Lu"
    },
    {
      "given": "ZhengZe",
      "family": "Zhang"
    },
    {
      "given": "Yuxin",
      "family": "Hu"
    },
    {
      "given": "Jialu",
      "family": "Li"
    },
    {
      "given": "Luo",
      "family": "Jin"
    },
    {
      "given": "Feng",
      "family": "Zhang"
    },
    {
      "given": "Rui",
      "family": "Luo"
    },
    {
      "given": "Xinran",
      "family": "Liu"
    },
    {
      "given": "Yingxian",
      "family": "Li"
    },
    {
      "given": "Jiaji",
      "family": "Liu"
    }
  ],
  "publisher": "arXiv",
  "issued": {
    "date-parts": [
      [
        2026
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
  "URL": "https://doi.org/10.48550/arxiv.2602.06718",
  "DOI": "10.48550/arxiv.2602.06718"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2602.06718`, arXiv `2602.06718`, OpenAlex `W7128402130`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `40` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2118387` bytes, SHA-256 `5142d40b814f570c41a3259045aa9a19882764b2e748b6c7c9e1e97a7a5fc240`) and full registry metadata snapshot (SHA-256 `27439092c97fd86e4d10fed7fa362b1fd46cd8571550c649a698e92197f661f7`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `15/25`, coupled-model relevance `13/25`, citation authority `22/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
