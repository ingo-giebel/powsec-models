---
title: "PoW Security Models follow-up study figures"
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
# PoW Security Models follow-up study figures

This directory stores the canonical vector SVG figures emitted by `powsec-cli backtest` (preserved byte-for-byte against `backtest-manifest.json`) alongside their vector PDF conversions used in the standalone `v2.1.0` follow-up manuscript ([paper.qmd](../paper.qmd)).

## 1. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [fig1-hindcast-trajectories.svg](fig1-hindcast-trajectories.svg) | Canonical vector SVG of Figure 1: realized vs. Regime 2 hindcast hashrate, difficulty, hashprice, and fee revenue (`2026-02-18`--`2026-12-06`, `M=256` paths) |
| [fig1-hindcast-trajectories.pdf](fig1-hindcast-trajectories.pdf) | Vector PDF conversion of Figure 1 for XeLaTeX/arXiv manuscript compilation |
| [fig2-table3-scorecard-comparison.svg](fig2-table3-scorecard-comparison.svg) | Canonical vector SVG of Figure 2: Table 3 `v1.2.0` vs. `v2.0.0` Row 9 RMSE comparison and empirical quantile exceedance rates |
| [fig2-table3-scorecard-comparison.pdf](fig2-table3-scorecard-comparison.pdf) | Vector PDF conversion of Figure 2 for XeLaTeX/arXiv manuscript compilation |
| [fig3-engine-shapley-attribution.svg](fig3-engine-shapley-attribution.svg) | Canonical vector SVG of Figure 3: exact five-engine Shapley vs. leave-one-out attributions (`32` coalitions, `64` paths/coalition) |
| [fig3-engine-shapley-attribution.pdf](fig3-engine-shapley-attribution.pdf) | Vector PDF conversion of Figure 3 for XeLaTeX/arXiv manuscript compilation |
| [fig4-early-warning-timeline.svg](fig4-early-warning-timeline.svg) | Canonical vector SVG of Figure 4: three-pillar operational early-warning timeline (`2026-02-18`--`2026-12-06`) |
| [fig4-early-warning-timeline.pdf](fig4-early-warning-timeline.pdf) | Vector PDF conversion of Figure 4 for XeLaTeX/arXiv manuscript compilation |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |

## 2. Provenance and Conversion

Each `.pdf` file is rendered from its sibling `.svg` using `rsvg-convert`; the SHA-256 digests below authenticate the canonical `.svg` files only, because PDF creation metadata, host font resolution, and `librsvg`/Cairo versions can affect rendered `.pdf` byte streams:

```sh
for src in fig*.svg; do rsvg-convert -f pdf -o "${src%.svg}.pdf" "$src"; done
```

Canonical SVG SHA-256 digests (`powsec-cli backtest` seed `2026021700000000000000000000000000000000000000000000000000000001`):

- `fig1-hindcast-trajectories.svg`: `18d6995805ca8733ffe50cdaf2cc2aede34e280c6a071fcfaa308413cea65eef`
- `fig2-table3-scorecard-comparison.svg`: `f9bec139179015e46402824f18ef2cca15c0a82c82854911298d5bd61f0ac360`
- `fig3-engine-shapley-attribution.svg`: `da9059c17568917e869af2fd7d8f53fa2a86cf56798e11e6b7a85d57e08cb2c5`
- `fig4-early-warning-timeline.svg`: `c060f0557b6dbda983e661b316f5f575eb76175d2e019e8c539c6f9f97c4e5f4`
