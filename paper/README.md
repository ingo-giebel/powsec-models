---
title: "PoW Security Models follow-up study manuscript"
document_type: "readme"
status: "current"
version: "0.18.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models follow-up study manuscript

This content area holds the standalone `v2.1.0` follow-up research paper package created in milestone `M4`: *Buy, Sell or Hold? Decision Models for Bitcoin After a Collapse Forecast That Failed*. This study is a new standalone publication targeting a new Zenodo record and DOI (metadata in [.zenodo.json](.zenodo.json)); it treats the frozen February 17, 2026 study (Zenodo preprint `v1.1.0`, DOI `10.5281/zenodo.18675186`; preprint Concept DOI `10.5281/zenodo.18675185`; frozen repository baseline `v1.2.0` archived under [legacy/paper-v1](../legacy/paper-v1/README.md)) as the ex-ante baseline. The Supplementary Material in [supplementary](../supplementary/README.md) catalogs every tested and failed model across all `23` stages (`2,487` rows; `25` of `338` main tests passed, `7.40%`) in one deterministic nine-sheet Excel workbook ([model-outcomes-overview.xlsx](../supplementary/model-outcomes-overview.xlsx)) with CSV and JSON copies.

Adds a 56-plate initial-versus-trained neural network field guide (`study-62-atlas`–`study-103-atlas` and `study-109-atlas`–`study-122-atlas`, backed by `figures/atlas-specs.json`) with a seven-family foundational prior-art synthesis (`@tbl-nn-lineage`), historical comparisons, and the failed decoder control, together with the Rounds 18–20 synthesis and summary table (`S18`–`S23`, `0/42` primary decisions passed, all six rounds audited by independent second programs), a dedicated Appendix F (`#sec-app-coupled-nn`) documenting the Round 20 safe-Rust coupled cyclic dual-network mechanism, `Cycle 0` versus `Cycle 4` concrete graph topology (`figures/coupled-nn-snapshots.json`), primary-source prior art, empirical falsification controls, and follow-up redesign roadmap across five deterministic vector figures (`study-104`–`study-108`), and a clickable Monograph-Preprint Table of Contents across Pages 2–4 of the `2026-12-27` `178`-page `paper.pdf`. The new panels and summary tables report historical results, not prospective forecasts.

## 1. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [.zenodo.json](.zenodo.json) | Zenodo deposit metadata for minting the standalone `v2.1.0` follow-up preprint DOI |
| [`_extensions`](_extensions) | Quarto `arxiv` format extension templates, partials, and Lua shortcodes |
| [`_quarto.yml`](_quarto.yml) | Quarto project and `arxiv-pdf` build configuration |
| [arxiv.sty](arxiv.sty) | LaTeX preprint style package |
| [`figures`](figures/README.md) | One hundred and twenty-two study plates (`study-01`--`study-122`) drawn from the sealed report, forecast results, 56-plate neural field guide, and Round 20 coupled cyclic neural system, plus the four original figures of the simulation program (`fig1`--`fig4`; `126` governed vector figures total) |
| [orcidlink.sty](orcidlink.sty) | LaTeX macro package for ORCID author links |
| [paper.pdf](paper.pdf) | Compiled standalone `v2.1.0` follow-up manuscript PDF |
| [paper.qmd](paper.qmd) | Manuscript source with all sections, tables, figures and appendices |
| [paper.tex](paper.tex) | Rendered LaTeX source for the arXiv submission bundle |
| [preamble.tex](preamble.tex) | LaTeX preamble packages (`amsmath`, `amssymb`, `mathtools`, `bm`, `booktabs`, `longtable`, `graphicx`, `placeins`) and float rules |
| [index-terms.csv](index-terms.csv) | Terms of the index with the words that mark them in the text |
| [index.lua](index.lua) | Filter that sets the marks of the index |
| [references.bib](references.bib) | Primary-source-verified BibTeX bibliography (155 entries, 153 cited in the rendered paper: 54 extracted from canonical CSL-JSON records in `literature/`, the February study, 67 references for the forecasts, the value of a call, alarms, networks, macro-credit indicators, textbook and outlook, and 33 foundational neural-architecture, equilibrium-network, divisive-normalization, constructive-topology, complementary-learning, and direct-reinforcement references checked against Crossref or NeurIPS/ICLR/ICML/arXiv, two entries remaining uncited) |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |

## 2. Reproduce the empirical artifacts

From the repository root, with the candidate `powsec-cli` on `PATH`, run the following command using a fresh output directory:

```sh
powsec-cli backtest --backtest-policy configuration/backtest-policy.json --output-dir scratch/backtest
```

The [policy](../configuration/backtest-policy.json) selects the ex-ante scenario, `256` hindcast paths, and `64` paths per coalition. On the reference target `aarch64-apple-darwin` with `powsec-cli` `2.1.0`, check all `11` artifacts against `backtest-manifest.json` (`d93d43a90491…`) and compare the four SVGs with the [figure digests](figures/README.md). Because `report_seals` and the provenance footers in `fig2`--`fig4.svg` hash `target_triple` alongside `crate_version`, replays on other platforms (such as `x86_64-unknown-linux-gnu`) should verify numerical outputs against the four seal-free CSV artifacts and `fig1-hindcast-trajectories.svg`. The released `v2.0.0` binary predates this command.

## 3. Build

Compile the manuscript from inside `paper/` with Quarto and XeLaTeX:

```sh
PATH="/Library/TeX/texbin:$PATH" quarto render paper.qmd
```

For arXiv submission, select the XeLaTeX engine with top-level `paper.tex`, and include `arxiv.sty`, `orcidlink.sty`, the vector files `figures/study-*.pdf`, and `figures/fig2-table3-scorecard-comparison.pdf` with their directory structure preserved (requiring a standard TeX Live installation providing TikZ, `unicode-math`, and Latin Modern fonts).
