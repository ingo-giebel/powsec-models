---
title: "PoW Security Models February 2026 manuscript archive"
document_type: "readme"
status: "current"
version: "0.2.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-22"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models February 2026 manuscript archive

This directory preserves, at frozen Git tag `v1.2.0` (`dc836b1`), the Quarto, LaTeX, BibTeX, and infographic sources and the compiled PDF of the February 17, 2026 Zenodo preprint `v1.1.0` (`DOI: 10.5281/zenodo.18675186`, preprint Concept `DOI: 10.5281/zenodo.18675185`).

## 1. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [`_extensions`](_extensions) | Quarto `arxiv` format extension templates and Lua shortcodes |
| [`_quarto.yml`](_quarto.yml) | Quarto configuration at Git tag `v1.2.0` |
| [arxiv.sty](arxiv.sty) | LaTeX preprint style package |
| [create_infographics.py](create_infographics.py) | Vector diagram generator for the `v1.2.0` conceptual figures |
| [orcidlink.sty](orcidlink.sty) | LaTeX macro package for ORCID author links |
| [paper.pdf](paper.pdf) | Compiled Zenodo `v1.1.0` preprint PDF (`DOI: 10.5281/zenodo.18675186`), preserved at Git tag `v1.2.0` |
| [paper.qmd](paper.qmd) | Primary Quarto manuscript source of the February 2026 study |
| [paper.tex](paper.tex) | Rendered LaTeX source for the arXiv submission bundle |
| [preamble.tex](preamble.tex) | LaTeX preamble definitions for `paper.qmd` and `paper.tex` |
| [references.bib](references.bib) | BibTeX bibliography of the February 2026 study |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
