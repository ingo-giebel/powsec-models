---
title: "PoW Security Models follow-up study figures"
document_type: "readme"
status: "current"
version: "0.6.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-23"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models follow-up study figures

The study plates compare the model with the observed market and simple benchmarks. See the [renderer README](../../programs/python/README.md) for reproduction. This directory also stores the canonical vector SVG figures emitted by `powsec-cli backtest` (preserved byte-for-byte against `backtest-manifest.json`) alongside their vector PDF conversions used in the standalone `v2.1.0` follow-up manuscript ([paper.qmd](../paper.qmd)).

## 1. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [inputs](inputs/) | Read-only subset of the sealed report and its original manifest |
| [fig1-hindcast-trajectories.svg](fig1-hindcast-trajectories.svg) | Canonical vector SVG of Figure 1: realized vs. Regime 2 hindcast hashrate, difficulty, hashprice, and fee revenue (`2026-02-18`--`2026-12-06`, `M=256` paths) |
| [fig1-hindcast-trajectories.pdf](fig1-hindcast-trajectories.pdf) | Vector PDF conversion of Figure 1 for XeLaTeX/arXiv manuscript compilation |
| [fig2-table3-scorecard-comparison.svg](fig2-table3-scorecard-comparison.svg) | Canonical vector SVG of Figure 2: Table 3 `v1.2.0` vs. `v2.0.0` Row 9 RMSE comparison and empirical quantile exceedance rates |
| [fig2-table3-scorecard-comparison.pdf](fig2-table3-scorecard-comparison.pdf) | Vector PDF conversion of Figure 2 for XeLaTeX/arXiv manuscript compilation |
| [fig3-engine-shapley-attribution.svg](fig3-engine-shapley-attribution.svg) | Canonical vector SVG of Figure 3: exact five-engine Shapley vs. leave-one-out attributions (`32` coalitions, `64` paths/coalition) |
| [fig3-engine-shapley-attribution.pdf](fig3-engine-shapley-attribution.pdf) | Vector PDF conversion of Figure 3 for XeLaTeX/arXiv manuscript compilation |
| [fig4-early-warning-timeline.svg](fig4-early-warning-timeline.svg) | Canonical vector SVG of Figure 4: three-pillar operational early-warning timeline (`2026-02-18`--`2026-12-06`) |
| [fig4-early-warning-timeline.pdf](fig4-early-warning-timeline.pdf) | Vector PDF conversion of Figure 4 for XeLaTeX/arXiv manuscript compilation |
| [study-01-overview.pdf](study-01-overview.pdf) | Study plate 1: overview (PDF) |
| [study-01-overview.svg](study-01-overview.svg) | Study plate 1: overview (SVG) |
| [study-02-literature.pdf](study-02-literature.pdf) | Study plate 2: literature (PDF) |
| [study-02-literature.svg](study-02-literature.svg) | Study plate 2: literature (SVG) |
| [study-03-model.pdf](study-03-model.pdf) | Study plate 3: model (PDF) |
| [study-03-model.svg](study-03-model.svg) | Study plate 3: model (SVG) |
| [study-04-epochs.pdf](study-04-epochs.pdf) | Study plate 4: epochs (PDF) |
| [study-04-epochs.svg](study-04-epochs.svg) | Study plate 4: epochs (SVG) |
| [study-05-fleets.pdf](study-05-fleets.pdf) | Study plate 5: fleets (PDF) |
| [study-05-fleets.svg](study-05-fleets.svg) | Study plate 5: fleets (SVG) |
| [study-06-pools.pdf](study-06-pools.pdf) | Study plate 6: pools (PDF) |
| [study-06-pools.svg](study-06-pools.svg) | Study plate 6: pools (SVG) |
| [study-07-fees.pdf](study-07-fees.pdf) | Study plate 7: fees (PDF) |
| [study-07-fees.svg](study-07-fees.svg) | Study plate 7: fees (SVG) |
| [study-08-cascade.pdf](study-08-cascade.pdf) | Study plate 8: cascade (PDF) |
| [study-08-cascade.svg](study-08-cascade.svg) | Study plate 8: cascade (SVG) |
| [study-09-coverage.pdf](study-09-coverage.pdf) | Study plate 9: coverage (PDF) |
| [study-09-coverage.svg](study-09-coverage.svg) | Study plate 9: coverage (SVG) |
| [study-10-evaluation.pdf](study-10-evaluation.pdf) | Study plate 10: evaluation (PDF) |
| [study-10-evaluation.svg](study-10-evaluation.svg) | Study plate 10: evaluation (SVG) |
| [study-11-benchmarks.pdf](study-11-benchmarks.pdf) | Study plate 11: benchmarks (PDF) |
| [study-11-benchmarks.svg](study-11-benchmarks.svg) | Study plate 11: benchmarks (SVG) |
| [study-12-price.pdf](study-12-price.pdf) | Study plate 12: price (PDF) |
| [study-12-price.svg](study-12-price.svg) | Study plate 12: price (SVG) |
| [study-13-network.pdf](study-13-network.pdf) | Study plate 13: network (PDF) |
| [study-13-network.svg](study-13-network.svg) | Study plate 13: network (SVG) |
| [study-14-bins.pdf](study-14-bins.pdf) | Study plate 14: bins (PDF) |
| [study-14-bins.svg](study-14-bins.svg) | Study plate 14: bins (SVG) |
| [study-15-funds.pdf](study-15-funds.pdf) | Study plate 15: funds (PDF) |
| [study-15-funds.svg](study-15-funds.svg) | Study plate 15: funds (SVG) |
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
