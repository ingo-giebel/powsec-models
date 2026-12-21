---
title: "PoW Security Models follow-up study manuscript"
document_type: "readme"
status: "current"
version: "0.2.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-21"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models follow-up study manuscript

This content area holds the standalone `v2.1.0` follow-up research paper package created in milestone `M4`: *Out-of-Sample Empirical Evaluation and Coupled Stochastic Risk Modeling of Bitcoin's Proof-of-Work Security (2023–2026)*. This study is a new standalone publication targeting a new Zenodo record and DOI (metadata in [.zenodo.json](.zenodo.json)); it treats the frozen February 17, 2026 preprint (`v1.2.0`, Version DOI `10.5281/zenodo.18675186`, Concept DOI `10.5281/zenodo.18673975`, archived under [legacy/paper-v1](../legacy/paper-v1/README.md)) as the ex-ante baseline.

## 1. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [.zenodo.json](.zenodo.json) | Zenodo deposit metadata for minting the standalone `v2.1.0` follow-up preprint DOI |
| [`_extensions`](_extensions) | Quarto `arxiv` format extension templates, partials, and Lua shortcodes |
| [`_quarto.yml`](_quarto.yml) | Quarto project and `arxiv-pdf` build configuration |
| [arxiv.sty](arxiv.sty) | LaTeX preprint style package |
| [orcidlink.sty](orcidlink.sty) | LaTeX macro package for ORCID author links |
| [paper.pdf](paper.pdf) | Compiled standalone `v2.1.0` follow-up manuscript PDF |
| [paper.qmd](paper.qmd) | Primary Quarto manuscript source (`Sections 1–3` complete; `Sections 4–8` structured for final backtest table and figure binding) |
| [paper.tex](paper.tex) | Rendered LaTeX source for the arXiv submission bundle |
| [preamble.tex](preamble.tex) | LaTeX preamble packages (`amsmath`, `amssymb`, `mathtools`, `bm`, `booktabs`, `longtable`, `graphicx`, `placeins`) and float rules |
| [references.bib](references.bib) | Primary-source-verified BibTeX bibliography (55 entries extracted from canonical CSL-JSON records in `literature/`) |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |

## 2. Build

Compile the manuscript from inside `paper/` with Quarto and XeLaTeX:

```sh
PATH="/Library/TeX/texbin:$PATH" quarto render paper.qmd
```
