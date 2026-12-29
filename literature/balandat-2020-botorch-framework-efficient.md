---
title: "BoTorch: A Framework for Efficient Monte-Carlo Bayesian Optimization"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "balandat-2020-botorch-framework-efficient"
---
# BoTorch: A Framework for Efficient Monte-Carlo Bayesian Optimization

This record registers and evaluates *BoTorch: A Framework for Efficient Monte-Carlo Bayesian Optimization* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Balandat, M., Karrer, B., Jiang, D., Daulton, S., Letham, B., Wilson, A. G., & Bakshy, E. (2020). *BoTorch: A Framework for Efficient Monte-Carlo Bayesian Optimization*. neural information processing systems. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.1910.06403).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "balandat-2020-botorch-framework-efficient",
  "type": "paper-conference",
  "title": "BoTorch: A Framework for Efficient Monte-Carlo Bayesian Optimization",
  "author": [
    {
      "given": "Maximilian",
      "family": "Balandat"
    },
    {
      "given": "Brian",
      "family": "Karrer"
    },
    {
      "given": "Daniel",
      "family": "Jiang"
    },
    {
      "given": "Samuel",
      "family": "Daulton"
    },
    {
      "given": "Benjamin",
      "family": "Letham"
    },
    {
      "given": "Andrew Gordon",
      "family": "Wilson"
    },
    {
      "given": "Eytan",
      "family": "Bakshy"
    }
  ],
  "container-title": "neural information processing systems",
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
        7
      ]
    ]
  },
  "URL": "https://doi.org/10.48550/arxiv.1910.06403",
  "DOI": "10.48550/arxiv.1910.06403"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.1910.06403`, arXiv `1910.06403`, OpenAlex `W3105441357`). Inspected abstract and bibliographic scope (1095 characters of registry abstract text; `1624` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `710781` bytes, SHA-256 `c2c1d040407a7c6f14ea8e474ef12ab650d56f2c500a00dae1e0126447f77cac`) and full registry metadata snapshot (SHA-256 `a5715eeaaccf0255b2a72916c10dd0246ed752c32c484ab063504cb2f2cf0f02`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Peer-reviewed archival venue verified: Advances in Neural Information Processing Systems 33 (NeurIPS 2020); the registry DOI `10.48550/arxiv.1910.06403` identifies the open arXiv edition of the same peer-reviewed paper, so the `usable-verified` gate rests on the archival venue rather than on the preprint server.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `84/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
