---
title: "PoW Security Models follow-up study figures"
document_type: "readme"
status: "current"
version: "0.3.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-23"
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

Canonical SVG SHA-256 digests (`powsec-cli` `2.1.0` on reference target `aarch64-apple-darwin`, seed `2026021700000000000000000000000000000000000000000000000000000001`; `fig2`--`fig4` embed target- and crate-version-bound report seals, whereas `fig1` is seal-free):

- `fig1-hindcast-trajectories.svg`: `18d6995805ca8733ffe50cdaf2cc2aede34e280c6a071fcfaa308413cea65eef`
- `fig2-table3-scorecard-comparison.svg`: `bd0a027afe4421bf627b7f571bc2efc0b24a131905a96f5505827bb407dcaad7`
- `fig3-engine-shapley-attribution.svg`: `328ab1432ef0a48411bdf2243dc11b5a7d4d5e17b004f472d79c5ae2d3ba9ee4`
- `fig4-early-warning-timeline.svg`: `0d2d029f078b3cb79c446487a952991806ffdf31ff77480560742cc18befb6be`
