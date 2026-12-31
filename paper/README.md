---
title: "PoW Security Models follow-up study manuscript"
document_type: "readme"
status: "current"
version: "0.22.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-31"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models follow-up study manuscript

This content area holds edition `2.2.0` of the follow-up research paper package accepted in Milestone `M5` for release `v2.2.0` and published on Zenodo on December 31, 2026 (DOI [`10.5281/zenodo.25836458`](https://doi.org/10.5281/zenodo.25836458)): *Buy, Sell or Hold? Decision Models for Bitcoin After a Collapse Forecast That Failed*. This study is a new standalone publication with its own Zenodo record (prepared metadata in [.zenodo.json](.zenodo.json)); it continues the frozen February 17, 2026 ex-ante baseline (Zenodo preprint `v1.1.0`, DOI `10.5281/zenodo.18675186`; preprint Concept DOI `10.5281/zenodo.18675185`; frozen repository baseline `v1.2.0` archived under [legacy/paper-v1](../legacy/paper-v1/README.md)) and the frozen `v2.1.0` `M4` simulation/backtest baseline. The Supplementary Material in [supplementary](../supplementary/README.md) catalogs every tested and failed model across all `23` stages (`2,487` rows; `25` of `338` main tests passed, `7.40%`) in one deterministic nine-sheet Excel workbook ([model-outcomes-overview.xlsx](../supplementary/model-outcomes-overview.xlsx)) with CSV and JSON copies.

Adds a 56-plate initial-versus-trained neural network field guide (`study-62-atlas`–`study-103-atlas` and `study-109-atlas`–`study-122-atlas`, backed by `figures/atlas-specs.json`) with a seven-family foundational prior-art synthesis (`@tbl-nn-lineage`), historical comparisons, and the failed decoder control, together with the Rounds 18–20 synthesis and summary table (`S18`–`S23`, `0/42` primary decisions passed, all six rounds audited by independent second programs), a dedicated Appendix F (`#sec-app-coupled-nn`) documenting the Round 20 safe-Rust coupled cyclic dual-network mechanism, `Cycle 0` versus `Cycle 4` concrete graph topology (`figures/coupled-nn-snapshots.json`), primary-source prior art, empirical falsification controls, and follow-up redesign roadmap across five deterministic vector figures (`study-104`–`study-108`), and a clickable Monograph-Preprint Table of Contents across Pages 2–4 of the `2026-12-31` `183`-page `paper.pdf`. Appendix B defines all `159` index terms. Each bold page number in the index points to its definition. The new panels and summary tables report historical results, not prospective forecasts.

## 1. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [.zenodo.json](.zenodo.json) | Zenodo deposit metadata for edition `2.2.0` (`isSupplementedBy` tag `v2.2.0`), prepared for the Milestone `M6` preprint deposit; the published record uses five of its `16` keywords and writes amounts as `USD` |
| [`_extensions`](_extensions) | Quarto `arxiv` format extension templates, partials, and Lua shortcodes |
| [`_quarto.yml`](_quarto.yml) | Quarto project and `arxiv-pdf` build configuration |
| [arxiv.sty](arxiv.sty) | LaTeX preprint style package |
| [`figures`](figures/README.md) | One hundred and twenty-four study plates (including `study-28-headline` and `study-123-scorecard`, with `123` `figures/study-*.pdf` plates embedded in `paper.qmd`) drawn from the sealed report, forecast results, 56-plate neural field guide, and Round 20 coupled cyclic neural system, plus the four canonical CLI figures (`fig1`--`fig4`; `128` governed vector figure pairs total) |
| [orcidlink.sty](orcidlink.sty) | LaTeX macro package for ORCID author links |
| [paper.pdf](paper.pdf) | Compiled follow-up manuscript PDF (edition `2.2.0` for `v2.2.0`, awaiting Milestone `M6` archival deposit) |
| [paper.qmd](paper.qmd) | Manuscript source with all sections, tables, figures and appendices |
| [paper.tex](paper.tex) | Rendered LaTeX source for the arXiv submission bundle |
| [preamble.tex](preamble.tex) | LaTeX preamble packages (`amsmath`, `amssymb`, `mathtools`, `bm`, `booktabs`, `longtable`, `graphicx`, `placeins`), float rules, numbered PDF bookmarks, document language, and section running heads |
| [index-terms.csv](index-terms.csv) | Terms of the index with the words that mark them in the text |
| [index.lua](index.lua) | Filter that sets the marks of the index |
| [references.bib](references.bib) | Primary-source-verified BibTeX bibliography (`158` entries, `158` cited in the paper, checked against canonical CSL-JSON records in `literature/` and DOI registries) |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |

## 2. Reproduce the empirical artifacts

To reproduce the frozen `v2.1.0` `backtest-manifest.json` (`d93d43a90491…`) byte for byte on the reference target `aarch64-apple-darwin`, check out the frozen `v2.1.0` tag first:

```sh
git checkout v2.1.0
```

From the repository root, with the matching `powsec-cli` on `PATH`, run the following command using a fresh output directory:

```sh
powsec-cli backtest --backtest-policy configuration/backtest-policy.json --output-dir scratch/backtest
```

The [policy](../configuration/backtest-policy.json) selects the ex-ante scenario, `256` hindcast paths, and `64` paths per coalition. On `v2.1.0` (`aarch64-apple-darwin`), all `11` artifacts match `backtest-manifest.json` (`d93d43a90491…`), including the frozen scorecard (`a8cd8c00ce5d`) and early-warning (`0e0e9e54b7d6`) report seals.

On the active `2.2.0` tree (`v2.2.0`), the all-links-on hindcast, scorecard, and early-warning numerical CSV outputs and `fig1-hindcast-trajectories.svg` remain byte-identical. The corrected switched-off counterfactuals change `engine-ablation-shapley.json` and its CSV file. The program version (`crate_version`) enters every report seal, so the seals of the scorecard, attribution, and early-warning reports are `d8aba67cd7a8`, `f0949d93bdd6`, and `a93584a2c36e`, and the `backtest-manifest.json` digest is `d0c7a7356263…`.

A report seal is the `report_sha256` field inside the JSON report, not a hash of the report file. The manifest digest is the SHA-256 of the `backtest-manifest.json` file. Compare the committed four SVGs with the [figure digests](figures/README.md). Because `report_seals` and the provenance footers in `fig2`--`fig4.svg` hash `target_triple` alongside `crate_version`, replays on other platforms (such as `x86_64-unknown-linux-gnu`) should verify numerical outputs against the four seal-free CSV artifacts and `fig1-hindcast-trajectories.svg`. The released `v2.0.0` binary predates this command.

## 3. Build

Compile the manuscript from inside `paper/` with Quarto and XeLaTeX:

```sh
PATH="/Library/TeX/texbin:$PATH" quarto render paper.qmd
```

For arXiv submission, select the XeLaTeX engine with top-level `paper.tex`, and include `arxiv.sty`, `orcidlink.sty`, the sorted index `paper.ind`, and the `123` vector files `figures/study-*.pdf` that `paper.tex` cites (all except `study-28-strategies.pdf`), with their directory structure preserved (requiring a standard TeX Live installation providing TikZ, `unicode-math`, and Latin Modern fonts). The other PDF figures, among them `figures/fig[1-4]*.pdf`, are not used by `paper.tex`. arXiv does not run `makeindex`, and a Quarto build deletes `paper.ind`, so create it first: run `xelatex paper.tex` twice in a clean directory with these files, and then `makeindex paper.idx`.

## 4. License

The text and the project-authored figures of this paper are licensed under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/) (`CC-BY-4.0`). The software, settings, and schemas of the repository are licensed under the [MIT License](../LICENSE.md). Source data and third-party components keep their own licenses, which [ATTRIBUTIONS](../docs/ATTRIBUTIONS.md) records for the vendored files.
