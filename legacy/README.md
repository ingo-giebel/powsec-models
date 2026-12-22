---
title: "PoW Security Models legacy v1.2.0 archive"
document_type: "readme"
status: "current"
version: "0.3.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-22"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models legacy v1.2.0 archive

This content area preserves, frozen for exact scientific reproducibility at Git tag `v1.2.0` (`dc836b1`), the Python simulation scripts, CSV/PDF outputs, and February 2026 manuscript artifacts accompanying *Quantitative Risk Assessment of Bitcoin's Proof-of-Work Security Model* (Zenodo preprint `v1.1.0`, `DOI: 10.5281/zenodo.18675186`, preprint Concept `DOI: 10.5281/zenodo.18675185`; software `v1.1.0`, `DOI: 10.5281/zenodo.18673975`). All active `v2.0` development takes place in [programs/rust](../programs/rust/README.md), [data](../data/README.md), and [paper](../paper/README.md).

Because [PROVENANCE](PROVENANCE.md) (`0.2.0`) is SHA-256-sealed as an authenticated backtest input (`legacy_provenance_sha256` in `backtest-manifest.json`), it remains byte-frozen as captured on December 6, 2026; its Section 1 parenthetical (`concept DOI: 10.5281/zenodo.18673975`) cites the `v1.1.0` software deposit (`10.5281/zenodo.18673975`, software Concept `DOI: 10.5281/zenodo.18673974`), whereas the `v1.1.0` preprint deposit (`10.5281/zenodo.18675186`) belongs to preprint Concept `DOI: 10.5281/zenodo.18675185`.

## 1. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [paper-v1](paper-v1/README.md) | Frozen February 2026 Quarto/LaTeX manuscript sources, bibliography, figure generator, and compiled PDF |
| [python-v1](python-v1/README.md) | Frozen `v1.2.0` standalone Python simulation modules, dependency list, and generated CSV/PDF outputs |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |
| [PROVENANCE](PROVENANCE.md) | Archival provenance of the `v1.2.0` baseline with pinned SHA-256 digests and the binding `M3` scoring rule |
