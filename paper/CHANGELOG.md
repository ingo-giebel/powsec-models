---
title: "PoW Security Models follow-up paper changelog"
document_type: "changelog"
status: "current"
version: "0.2.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-21"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models follow-up paper changelog

This changelog records intentional changes in `paper` and their consequences.

## CHG-20261221-001

```yaml
id: "CHG-20261221-001"
date: "2026-12-21"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper"
breaking: false
```

Initialized the standalone `v2.1.0` follow-up research paper package in `paper/`: copied and hardened the Quarto/arXiv LaTeX build infrastructure (`_extensions/`, `_quarto.yml`, `arxiv.sty`, `orcidlink.sty`, `preamble.tex`), extracted `55` verified BibTeX records directly from `literature/*.md` CSL-JSON metadata into `references.bib` (including `@techreport{giebel2026v1}` citing frozen baseline DOI `10.5281/zenodo.18675186`), created standalone new-DOI deposit metadata in `.zenodo.json`, drafted and compiled `paper.qmd` to `paper.tex` and `paper.pdf` with complete `Sections 1–3` and structured `Sections 4–8` grounded in verified repository evidence, and updated `README.md` (`0.2.0`).

## CHG-20261206-001

```yaml
id: "CHG-20261206-001"
date: "2026-12-06"
author: "Ingo Giebel"
category: "structure"
scope:
  - "paper"
breaking: false
```

Initialized the `paper/` content area for the `M4` follow-up study manuscript.
