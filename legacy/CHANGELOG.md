---
title: "PoW Security Models legacy changelog"
document_type: "changelog"
status: "current"
version: "0.4.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-22"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models legacy changelog

This changelog records intentional changes in `legacy` and their consequences.

## CHG-20261222-001

```yaml
id: "CHG-20261222-001"
date: "2026-12-22"
author: "Ingo Giebel"
category: "docs"
scope:
  - "legacy/README.md"
  - "legacy/paper-v1/README.md"
breaking: false
```

Distinguishes frozen repository tag `v1.2.0` (`dc836b1`), Zenodo preprint `v1.1.0` (`DOI: 10.5281/zenodo.18675186`, preprint Concept `DOI: 10.5281/zenodo.18675185`), and software `v1.1.0` (`DOI: 10.5281/zenodo.18673975`, software Concept `DOI: 10.5281/zenodo.18673974`) in `README.md` (`0.3.0`) and `paper-v1/README.md` (`0.2.0`) while leaving SHA-256-sealed `PROVENANCE.md` (`0.2.0`) and all archived `v1.2.0` simulation and manuscript files byte-unchanged.

## CHG-20261206-003

```yaml
id: "CHG-20261206-003"
date: "2026-12-06"
author: "Ingo Giebel"
category: "fix"
scope:
  - "legacy/PROVENANCE.md"
breaking: false
```

Updated `PROVENANCE.md` (`0.2.0`) Section 3 to document exact `FMT-001` hard-line-break removal in `legacy/paper-v1/paper.qmd` (lines 28–30) and historical `../output/` figure include paths in `legacy/paper-v1/paper.tex` (e.g. line 453), clarifying that `legacy/paper-v1/` is an archival inspection tree while compiled `paper.pdf` and all frozen `legacy/python-v1/output/` artifacts remain byte-identical to tag `v1.2.0` (`dc836b1`).

## CHG-20261206-002

```yaml
id: "CHG-20261206-002"
date: "2026-12-06"
author: "Ingo Giebel"
category: "documentation"
scope:
  - "legacy"
breaking: false
```
Added [PROVENANCE](PROVENANCE.md), which designates Git tag `v1.2.0` (`dc836b1`) and the Zenodo record `DOI: 10.5281/zenodo.18675186` as the authoritative historical baseline, pins the SHA-256 digests of the byte-identical archived artifacts, documents the whitespace-normalized manuscript sources, and establishes the binding `M3` rule to score the immutable `v1.2.0` CSV outputs directly.

## CHG-20261206-001

```yaml
id: "CHG-20261206-001"
date: "2026-12-06"
author: "Ingo Giebel"
category: "structure"
scope:
  - "legacy"
breaking: false
```

Archived the `v1.2.0` Python reference modules and February 2026 paper artifacts under `legacy/` for baseline reproducibility.
