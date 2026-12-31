---
title: "PoW Security Models follow-up paper changelog"
document_type: "changelog"
status: "current"
version: "0.57.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-31"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models follow-up paper changelog

This changelog records intentional changes in `paper` and their consequences.

## CHG-20261231-005

```yaml
id: "CHG-20261231-005"
date: "2026-12-31"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper/README.md"
breaking: false
```

Adds the Zenodo DOI `10.5281/zenodo.25836458` of the published edition `2.2.0` to [README](README.md) (`0.22.2`). `paper.qmd`, `paper.tex`, `.zenodo.json` and `paper.pdf` are unchanged.

## CHG-20261231-004

```yaml
id: "CHG-20261231-004"
date: "2026-12-31"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper/README.md"
breaking: false
```

Updates [README](README.md) (`0.22.1`) upon Milestone `M5` acceptance and `v2.2.0` release authorization without modifying `paper.qmd`, `paper.tex`, `.zenodo.json`, or `paper.pdf`.

## CHG-20261231-003

```yaml
id: "CHG-20261231-003"
date: "2026-12-31"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper/paper.pdf"
  - "paper/paper.qmd"
  - "paper/paper.tex"
breaking: false
```

Aligns the December 24, 2026 pre-trade example sentence in Appendix `#sec-app-use` with `#sec-use-strategy`, clarifies the 26-scope `--changed-since v2.1.0` mutation summary in `#sec-repro` (`19` changed Rust files in `9` scopes, while the other `17` scopes had no mutants in the diff), and rebuilds the `183`-page `paper.pdf` and `paper.tex`.

## CHG-20261231-002

```yaml
id: "CHG-20261231-002"
date: "2026-12-31"
author: "Ingo Giebel"
category: "release"
scope:
  - "paper/paper.pdf"
  - "paper/paper.qmd"
  - "paper/paper.tex"
  - "paper/.zenodo.json"
  - "paper/README.md"
breaking: false
```

Prepares the `2.2.0` release candidate of the manuscript, not tagged and not accepted as of the edition date. The metadata, the reproduction table and `README.md` (`0.22.0`) name `powsec-cli` `2.2.0` with manifest `d0c7a7356263` and report seals `d8aba67cd7a8`, `f0949d93bdd6`, and `a93584a2c36e`. `paper.pdf` and `paper.tex` are rebuilt from this source. The stored Round 14, Round 20 and `research/checks` rows stay at `2.2.0-alpha.1`.

## CHG-20261231-001

```yaml
id: "CHG-20261231-001"
date: "2026-12-31"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper/paper.qmd"
breaking: false
```

Records the completed 26-scope `--changed-since v2.1.0` workspace mutation and test qualification in the reproducibility section (`9711c2a`: `893` automated Rust tests covering `97.24%` of source lines and `1,943` mutants across `19` changed Rust files with `1,880` caught, `63` not compilable, `0` missed, and `0` timeouts) without prerelease active-workspace phrasing and without adding index marks.

## CHG-20261230-004

```yaml
id: "CHG-20261230-004"
date: "2026-12-30"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper/CHANGELOG.md"
breaking: false
```

Describes license, navigation, and research updates by subject. The manuscript, its provenance digest, and its rendered files are unchanged.

## CHG-20261230-003

```yaml
id: "CHG-20261230-003"
date: "2026-12-30"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper/paper.pdf"
  - "paper/paper.qmd"
  - "paper/paper.tex"
breaking: false
```

Corrects four statements of the manuscript and rebuilds `paper.pdf` and `paper.tex` (183 pages). The provenance digest `69ae5fef68d5` is unchanged.

- The December holdout argues against an immediate network-wide shutdown at the assumed thresholds, and it compares simulated closing snapshots with observed daily averages
- The December 24 decisions of the live record are calls made before trading began, not holdings
- The 2030 wealth check can refute the rhythm claim but cannot prove skill, and the second measure correlates forecast and realized return differences (Operational Amendment 6)
- The two validation stages of Round 18 are separate: the 42 window and horizon cells used the reference network `DILATED_MULTISCALE_TDNN` and Ridge regressions, and the second stage compared nine neural architectures at six horizons

## CHG-20261230-002

```yaml
id: "CHG-20261230-002"
date: "2026-12-30"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper/paper.pdf"
  - "paper/paper.qmd"
  - "paper/paper.tex"
  - "paper/preamble.tex"
  - "paper/.zenodo.json"
  - "paper/README.md"
breaking: false
```

Corrects the manuscript source after `review-20261230-02` and adds navigation and license changes (paper `README.md` `0.21.0`):

- Round 18 input windows are `W ∈ [5, 756]` (`F-02`)
- Six outdated, unexplained, or wrongly rounded places are corrected (`F-05`)
- The arXiv file list names `paper.ind` and how to build it (`F-08`)
- Text and project-authored figures are licensed under `CC-BY-4.0`, software stays `MIT`
- PDF bookmarks carry section numbers, the language is `en-US`, and running heads name the section
- The shutdown section reports 18 December days of miner revenue
- The outlooks name the fixed rules of the live record and a control for successor networks

`paper.pdf` and `paper.tex` (183 pages) are rebuilt from this source with the provenance digest `69ae5fef68d5`.

## CHG-20261230-001

```yaml
id: "CHG-20261230-001"
date: "2026-12-30"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper/paper.qmd"
  - "paper/paper.tex"
  - "paper/paper.pdf"
  - "paper/.zenodo.json"
  - "paper/README.md"
breaking: false
```

Updates both printed `research/provenance.csv` SHA-256 prefixes in Appendix W Table 48 (`@tbl-repro-rounds`) of `paper/paper.qmd` to `ca8dd341f50c` (`F-04` of `review-20261230-01`), synchronizes the `2026-12-30` edition date across `paper/paper.qmd`, `paper/.zenodo.json`, `paper/README.md` (`0.20.3`), and `docs/PROJECT-STATUS.md` (`0.123.8`), and renders synchronized `183`-page `paper/paper.pdf` and `paper/paper.tex`.

## CHG-20261229-003

```yaml
id: "CHG-20261229-003"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper/paper.qmd"
  - "paper/paper.tex"
  - "paper/paper.pdf"
breaking: false
```

Renders the `183`-page `2.2.0-alpha.1` working paper (`paper.pdf` and `paper.tex`, dated `2026-12-29`, `837` accepted index marks) from all `review-20261229-01` corrections (`AP-02`, `AP-05`, `AP-06`, and `AP-07`: updated `research/provenance.csv` digest `a5fbeb29e654`, printed figure references `Figures 41--96` and Appendix F across `@tbl-nn-lineage`, empirical Round 20 settling and switch-advantage wording without untested causal claims, corrected Round 19 delayed-holding and 28-feature panel numbers, historical holdout terminology on all `56` neural field-guide plates and `study-59-regimes` plus widened `study-50-learning` decision-tree box margins, and release-invariant active workspace qualification wording).

## CHG-20261229-002

```yaml
id: "CHG-20261229-002"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper/paper.qmd"
  - "paper/paper.tex"
  - "paper/paper.pdf"
  - "paper/.zenodo.json"
  - "paper/README.md"
breaking: false
```

Renders the `183`-page `2.2.0-alpha.1` working paper (`paper.pdf` and `paper.tex`) from all `review-20261228-02` corrections (`AP-01`–`AP-08`: updated `research/provenance.csv` and `supplementary` digests, four unlogged pre-run plan exceptions covering `64` of `338` main tests, seven corrected factual statements, Round 20 empirical settling and full-daily-record `2021`/`2022` prefix-test disclosures plus qualified untested causal attributions on `study-105` and `study-106`, topical scope rule and retracted-term cleanup, cleared figure label geometry on `study-40`, `study-43`, `study-50`, `study-52`, and `study-58` alongside `study-100` two-decimal axis ticks and unified `0–5d` delay comparison bars across `study-114` through `study-122`, and reproduction-table stored-producer versus active-release seal notes) and sets the synchronized edition date `2026-12-29` across `paper.qmd`, `.zenodo.json`, and `paper/README.md` (`0.20.2`, `837` accepted index marks).

## CHG-20261229-001

```yaml
id: "CHG-20261229-001"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper/README.md"
  - "paper/paper.qmd"
breaking: false
```

Corrects the active manifest digest and lists the three version-dependent report seals. Distinguishes JSON report fields from file digests and specifies the checkout for each backtest in the reproduction table.

## CHG-20261228-003

```yaml
id: "CHG-20261228-003"
date: "2026-12-28"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper/paper.qmd"
  - "paper/paper.tex"
  - "paper/paper.pdf"
  - "paper/index.lua"
  - "paper/README.md"
  - "paper/references.bib"
  - "paper/.zenodo.json"
breaking: false
```

Integrates the December 28 corrections to evidence, terminology, figures, reproduction instructions and bibliography. Cites the storm results in the body, completes Appendix B for all `159` index terms and attaches index marks to the text they describe. The rebuilt `183`-page manuscript has `158` cited works and `835` accepted marks.

## CHG-20261228-002

```yaml
id: "CHG-20261228-002"
date: "2026-12-28"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper/.zenodo.json"
  - "paper/README.md"
  - "paper/paper.qmd"
  - "paper/preamble.tex"
  - "paper/paper.tex"
  - "paper/paper.pdf"
breaking: false
```

Aligns `.zenodo.json` and `README.md` (`0.19.0`) to active pre-release `2.2.0-alpha.1` targeting `v2.2.0` (`isSupplementedBy` `tree/v2.2.0`, 16 frontmatter keywords synchronized in order, `git checkout v2.1.0` backtest replay instructions), adds Appendix W Round 1–20 reproducibility Table 48 (`{#tbl-repro-rounds}`), tightens Page 1 abstract side margins in `preamble.tex` so all 16 Keywords remain on Page 1 with the Table of Contents on Pages 2–4, and rebuilds `paper.tex` and the `181`-page `paper.pdf`.

## CHG-20261228-001

```yaml
id: "CHG-20261228-001"
date: "2026-12-28"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper/paper.qmd"
  - "paper/paper.tex"
  - "paper/paper.pdf"
breaking: false
```

Typesets the Round 19 and Round 14 formulas as math, keeps the diagnostic counts together and breaks the holdout identifier before the sample-size column. Reflows the text before the neural field guide and its plates, shortens two full-page captions, cites all numbered floats and rebuilds the manuscript.

## CHG-20261227-005

```yaml
id: "CHG-20261227-005"
date: "2026-12-27"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper/paper.qmd"
breaking: false
```

Corrects the simulation passages of the manuscript source after review `20261227-01`: states the law of the switched-off block-production and fee links, reports the regenerated Shapley attribution (`engine-ablation-shapley.csv`, seal `a2d01af3656e`, with all `32` coalition means in `engine-ablation-coalitions.csv`), names `v2.1.0` (`May 30, 2026`) as the reference of the Round 14 collapse-date shifts (`16–17` days earlier with both repairs, `20` days with the fund-flow repair alone, `6` days later with the miner tariff-band repair alone), reports the remediated switched-off collapse rates, credits the fund-flow repair under switched-off links in the study-60 caption, cites Saltelli and others (2010) for the centered first-order Sobol estimator, notes that the MSCI index-exclusion equity-outflow channel is `0` in the ex-ante scenario and that `MUST_SIGNAL` is the label of this simulation, and discloses the configured temporary-impact exponent. `paper.tex` and `paper.pdf` are not rebuilt by this change.

## CHG-20261227-004

```yaml
id: "CHG-20261227-004"
date: "2026-12-27"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/paper.qmd"
  - "paper/references.bib"
breaking: false
```

Corrects citations, bibliography metadata, and PRISMA register counts (`F-18`–`F-21`, `F-39`–`F-40`): aligns `paper/references.bib` (`157` entries, all `157` cited; removes `2` uncited entries, fixes `6` volume publication years, sets `BIP 54` to `2025`, restores the exact SEC Release `34-103571` Bitcoin/Ether title, adds all `26` PRISMA 2020 authors, upgrades `Evci`/`Hoefler`/`Sagawa` to ICML/JMLR/ICLR published editions, and adds `Fukushima 1980`, `Gers et al. 2000`, `Sullivan, Timmermann, & White 1999`, and `Hudson & Urquhart 2021`); corrects prior-art mechanism and risk-citation statements in `paper/paper.qmd`; and synchronizes screened `M1` (`1,112`), separate curated post-`M1` (`48`), seeded (`26`), and total active register (`1,186`) counts with `1,200`-character preview truncation disclosure.

## CHG-20261227-003

```yaml
id: "CHG-20261227-003"
date: "2026-12-27"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper"
breaking: false
```

Sets the manuscript date to `2026-12-27` (`paper.qmd`, `.zenodo.json`) with a single-page front-matter fit on Page 1 and a clickable Monograph-Preprint Table of Contents across Pages 2–4 (`_quarto.yml`, `preamble.tex`, `_extensions/arxiv/partials/before-body.tex`, `\phantomsection` anchors on `References` and `Index`), upgrades all `42` existing Field Guide plates and adds `14` new plates (`study-62-atlas`–`study-103-atlas` and `study-109-atlas`–`study-122-atlas` = `56` initial-versus-trained plates backed by `figures/atlas-specs.json`, plus upgraded `study-32-designs` and `study-33-swingnets`), adds Appendix F concrete `Cycle 0` versus `Cycle 4` topology prose (`#sec-coupled-nn-topology`) and vector plates `study-107-coupled-nn1-architecture` and `study-108-coupled-nn2-architecture` backed by `figures/coupled-nn-snapshots.json` (`126` governed vector figures total), adds the seven-family foundational neural-architecture synthesis (`#sec-nn-foundations`, `@tbl-nn-lineage`) and `21` primary-source-verified BibTeX works (`155` entries, `153` cited), expands `index-terms.csv` (`811` accepted index marks, `0` rejected), and recompiles `paper.tex` and the `178`-page `paper.pdf` (`0` unresolved references).

## CHG-20261227-002

```yaml
id: "CHG-20261227-002"
date: "2026-12-27"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper"
breaking: false
```

Adds dedicated top-level Appendix F (`#sec-app-coupled-nn`: mechanism, primary-source prior art, empirical falsification post-mortem with `@tbl-coupled-r20`, and four-part follow-up redesign roadmap) for the Round 20 safe-Rust coupled cyclic dual-network experiment, adds three deterministic vector figures (`study-104-coupled-mechanism`, `study-105-coupled-settling`, `study-106-coupled-diagnostics`; `110` governed vector plates total), appends `12` Crossref/NeurIPS-verified primary references to `references.bib` (`134` entries, `132` cited), adds three index entries (`Divisive normalization`, `Equilibrium network`, `Feedback alignment`), cross-references Appendix F from `#sec-nn-field-guide`, and recompiles `paper.tex` and the `159`-page `paper.pdf` (`0` unresolved references, `0` replacement characters).

## CHG-20261227-001

```yaml
id: "CHG-20261227-001"
date: "2026-12-27"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper"
breaking: false
```

Adds the Rounds 18–20 synthesis paragraphs and summary table (`@tbl-neural-rounds`, `S18`–`S23`, `0/42` pre-registered primary tests passed, each verified by an independent second program) to `#sec-nn-field-guide`, updates the catalog totals to `23` stages / `2,487` rows / `25` of `338` main tests (`7.40%`), and recompiles `paper.tex` and the `148`-page `paper.pdf` (`0` unresolved references, `0` replacement characters).

## CHG-20261226-001

```yaml
id: "CHG-20261226-001"
date: "2026-12-26"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper"
breaking: false
```

Adds a field guide to 42 neural methods with historical comparisons and the failed decoder control.

## CHG-20261225-005

```yaml
id: "CHG-20261225-005"
date: "2026-12-25"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper/README.md"
breaking: false
```

Links the `17`-stage, `2,445`-row Supplementary Material catalog ([supplementary](../supplementary/README.md) and [model-outcomes-overview.xlsx](../supplementary/model-outcomes-overview.xlsx)) from [README](README.md) (`0.15.0`) without altering any sealed `v2.1.0` backtest prefix.

## CHG-20261225-004

```yaml
id: "CHG-20261225-004"
date: "2026-12-25"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper"
breaking: false
```

Adds subsection `#sec-simrepair` reporting Round 14 (`Track M5.2`) pre-cutoff-calibrated bidirectional proportional Spot ETF flows and exploratory continuous miner power-tariff bands across the `2 x 2` + `10,000`-path diagnostic `r2` ablation and untouched December 7–24, 2026 holdout (including all nine independent counter-read findings), documents optional `v2.2.0-alpha.1` subsystem extensions in `#sec-engine2`, `#sec-engine5`, and `#sec-conservation`, adds Farside Investors and Blockchair to `#tbl-sources`, adds plates 60 and 61 (`study-60-simrepair`, `study-61-holdout`), and recompiles `paper.tex` and the `124`-page `paper.pdf`.

## CHG-20261225-003

```yaml
id: "CHG-20261225-003"
date: "2026-12-25"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper"
breaking: false
```

Adds subsection `#sec-macro-shares` reporting Round 13 (`M5.1`, strategy test 9) exogenous macro, yield-curve, credit-spread, and valuation results across 12 untouched countries, Round-12 series, MSCI World, and 389 coins, together with plates 58 and 59 (`study-58-macro`, `study-59-regimes`), three Crossref-verified primary references (`122` BibTeX entries, `120` cited), three new index terms, and recompiled `paper.tex` and `paper.pdf`.

## CHG-20261225-002

```yaml
id: "CHG-20261225-002"
date: "2026-12-25"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper/.zenodo.json"
  - "paper/README.md"
  - "paper/index.lua"
  - "paper/paper.pdf"
  - "paper/paper.qmd"
  - "paper/paper.tex"
breaking: false
```

Updates the canonical GitHub owner URL (`github.com/ingo-giebel/powsec-models`) in `paper.qmd` and `.zenodo.json`, makes ASCII word boundaries in `index.lua` locale-independent across UTF-8 and `C` locales, recompiles `paper.tex` and the 114-page `paper.pdf`, and records the exact `119`-entry (`117` cited) `references.bib` breakdown in [README](README.md).

## CHG-20261225-001

```yaml
id: "CHG-20261225-001"
date: "2026-12-25"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper"
breaking: false
```

New sections on ten kinds of networks and on collapses of shares. Six new sections in the textbook, 20 new terms, five new figures and 19 new references.

## CHG-20261224-017

```yaml
id: "CHG-20261224-017"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper"
breaking: false
```

New sections on the storm network and on great falls without a rhythm. The section on other coins now includes the failed ones. New appendices: a short textbook in pictures with eight figures, and 126 terms from A to Z, which replace the former list of terms. New index, made by `index.lua` from `index-terms.csv`. Six new references.

## CHG-20261224-016

```yaml
id: "CHG-20261224-016"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper"
breaking: false
```

New sections on the joint model, on other coins in the decision and on other years and markets. The outlook is new: how good a forecast must be, what better warnings are worth, better data, better models, and how to notice progress, with 15 new references. New abstract.

## CHG-20261224-015

```yaml
id: "CHG-20261224-015"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper"
breaking: false
```

New title and order. New sections on the decision matrix, on each new model with its architecture, on the value of a call and on great falls. The simulation and the older models are summed up in one chapter; their details moved to appendices. Fifteen references on the value of forecasts are new. Corrects the number of inputs of the boosted trees (42 and 85).

## CHG-20261224-014

```yaml
id: "CHG-20261224-014"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper"
breaking: false
```

Section 7.3 states from which close a daily call is scored, and that the close of the trade gives the same conclusions.

## CHG-20261224-013

```yaml
id: "CHG-20261224-013"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper"
breaking: false
```

Rewrites the abstract, which now shows what $100,000 became, and the section on trading strategies: daily calls against chance, crude rules, other settings, combined networks and reasons. Adds the purpose to each section, an outlook, and appendices on terms, on trading instructions and on all neural networks. Repairs a macro that left pages nearly empty.

## CHG-20261224-012

```yaml
id: "CHG-20261224-012"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper"
breaking: false
```

A new section reports what trading strategies would have earned in hindsight, with one figure and one table: several ended far above holding bitcoin, mostly because of two falls. Abstract, introduction, limitations, conclusions and the table of sources mention them. The published models stay as they are.

## CHG-20261224-011

```yaml
id: "CHG-20261224-011"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper"
breaking: false
```

Section 5.6 and Appendix E report 26 further tests of neural networks and mixtures, the test of what a better forecast of the swings is worth, and the failed follow-up on shorter memory. The table of sources names Binance for the prices of 16 more coins. The published models stay as they are.

## CHG-20261224-010

```yaml
id: "CHG-20261224-010"
date: "2026-12-24"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper"
breaking: false
```

Adds a section on the use of AI and the role of the author. The section on reproducibility now says where, when and how the data of the forecast models were obtained and where comparable data can be found, with a new table. No result changes.

## CHG-20261224-009

```yaml
id: "CHG-20261224-009"
date: "2026-12-24"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper"
breaking: false
```

Shortens the abstract to fewer than 1,920 characters, the limit of arXiv. Corrects Appendix E.4: four sets of economic data met the four risk questions, four others the six price questions. Section 5.6 now names its yardstick and the seven side tests of the networks that met the rule, and Section 5.5 the four further signals for the direction. Figure 19 states that the swing forecasts show no gain in percentage points since 2023.

## CHG-20261224-008

```yaml
id: "CHG-20261224-008"
date: "2026-12-24"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper"
breaking: false
```

Corrects the number of models that failed to predict the price. The fourth round of forecast tests had added four models with economic data for the price change and four for its direction, but the totals still said 15 and eight. They now say 19 and twelve. The section on reproducibility says that `research` holds the fourth round of tests too. No result changes.

## CHG-20261224-007

```yaml
id: "CHG-20261224-007"
date: "2026-12-24"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper"
breaking: false
```

Corrects the account of the fourth round of forecast tests after a review. Figure 13 now measures direction with values of the coming days against the same guess as the tests (0.4%, 4.1% and 8.0% instead of 0.5%, 4.4% and 8.2%), and its caption no longer suggests that it shows when information arrives. The appendix states that two networks also failed the check with shuffled outcomes for typical swings over seven days, so only two of seven such gains count as confirmed. The loss of the linear correction on other coins for one day is 2.1%, not 2.2%. No verdict changes.

## CHG-20261224-006

```yaml
id: "CHG-20261224-006"
date: "2026-12-24"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper"
breaking: false
```

Reports that the linear correction for typical days failed on five other coins. Until then, it had been the one lead of the fourth round. We wrote the plan for these two tests before the run. The section and the appendix now say so and name the short history of these coins as a likely reason.

## CHG-20261224-005

```yaml
id: "CHG-20261224-005"
date: "2026-12-24"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper"
breaking: false
```

Adds the fourth round of forecast tests: a section and a figure in the main text, details in the appendix. Neural networks, further risk models and data on the world economy did not reliably beat our published models in 63 further tests. The appendix also names what we found after the tests: a linear correction that helps on typical days and still needs its own test. The sentence on forced sales of 145,000 BTC now gives the fall as 13.1%, says that it is a calculation for the opening state, and the appendix shows the calculation. The section on reproducibility names the published programs. One reference on neural networks for Bitcoin is new.

## CHG-20261224-004

```yaml
id: "CHG-20261224-004"
date: "2026-12-24"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper"
breaking: false
```

Corrects the account of the fund-flow forecast: after correction for the number of tests, neither of its two gains was significant. States for which two test plans only file dates show the order of plan and run. No test result changes.

## CHG-20261224-003

```yaml
id: "CHG-20261224-003"
date: "2026-12-24"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper"
breaking: false
```

States that the forecasts of trading volume and the daily span are now part of the daily publication, how often their 90% ranges held since 2023, and that both one-day forecasts are too high for Saturdays. No test result changes.

## CHG-20261224-002

```yaml
id: "CHG-20261224-002"
date: "2026-12-24"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper"
breaking: false
```

Shows the eight forecasts in plain units for the main test and for the years since 2023. In percentage points, the swing forecasts gained little from 2016 to 2022 and nothing since 2023; for seven days, a plain 30-day average was better. Explains one reason, the level of the forecast, with a comparison made after the test. States that the seven-day fee forecast lost to plain averages in 2025 and 2026, that almost 190 tests were planned over all rounds, and that only four forecasts would pass one correction for all of them. The table of the forecasts and the introduction now say which forecasts passed only at the second attempt. For the seven-day swing, the average miss is now compared with the simple rule that has the smallest one (1.47 instead of 1.52 points). The conclusions no longer use the two weakest forecasts as their example. No test result changes.

## CHG-20261224-001

```yaml
id: "CHG-20261224-001"
date: "2026-12-24"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper"
breaking: false
```

Finds out what causes the simulated collapse of the coupled model. Additional runs, made after the test, switch off one kind of sale at a time: withdrawals from funds and forced sales by leveraged traders cause it together. Without both, the median price ends at $54,654 instead of $10,340. New figure, new appendix section and new table. Corrects two statements that a comparison of the appendix with the program had found: the observed stock returns gave the model no advantage, and the main text had said that no cause was isolated. States for the first time that the volatility of the stock index uses the wrong clock (252 trading days spread over 365), that all runs use steps of one hour, how the replay spreads the stock return over the day, that the lowest daily mining power is mostly chance, and that Strategy bought more bitcoin than the funds lost. The results of the original test are unchanged.

## CHG-20261223-019

```yaml
id: "CHG-20261223-019"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper"
breaking: false
```

States the rules of the combined warning signal completely: which valuation threshold it uses, on which days each part counts, how daily mining power is measured and when an episode starts. A second program, written from the text and the data, had shown that the earlier text did not suffice to rebuild the signal; with these rules it reproduces all 15 rows of the table. Adds how much the result depends on the rules: the signal is weak in every version tried. No number in the table changed.

## CHG-20261223-018

```yaml
id: "CHG-20261223-018"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper"
breaking: false
```

Answers a reader from outside the project. One table now shows how each forecast did in the further checks; the adaptive versions, a suspicious record of 2011 and the results of the 28-day price trend move to an appendix. States that the typical miss of the seven-day fee forecast is no smaller than that of a plain 7-day average, and that the one-year rule was already part of the main test for the 10% fall. Explains why the figure on horizons looks stricter than the main test, why the test years come before the ranking years, why the coupled model's difficulty is no success, and what two of the shutdown thresholds mean. Makes the practical gains comparable, introduces Strategy and the unit of fee rates, closes half-empty pages and removes the repeated title line. No test result changed.

## CHG-20261223-017

```yaml
id: "CHG-20261223-017"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper"
breaking: false
```

Answers a referee report. States the tests, the correction and what a joint test over six cryptocurrencies does and does not show. Corrects the account of two extreme prices, $0.06 for bitcoin and $0.10 for Ether in 2017: both were real trades, not recording errors, and the swing results depend on replacing these days. Adds the comparison with the plain HAR model, a simple blend that matches the difficulty forecast, a correction over all 19 tests, and earlier work on Bitcoin volatility and fees. Says when daily forecasts appear and that an independent time stamp is missing. Removes the claims of a full PRISMA review and of a decline in security. No test result changed.

## CHG-20261223-016

```yaml
id: "CHG-20261223-016"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper"
breaking: false
```

Corrects the account of the third round of tests after an independent audit, which reproduced all corrected p-values and changed no verdict. Separates the hit rate of the price trend from its test. States that the bands over the horizons are too narrow and that a stricter version shows gains for three days at most. Names the comparison rule for typical misses and the results for seven days. Reports that the first-ranked model for the daily span failed, that volume and span passed the further checks, and that no adaptive version is reliably better than the published models. Adds that the test plans were not public before the runs.

## CHG-20261223-015

```yaml
id: "CHG-20261223-015"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper"
breaking: false
```

Reports the third round of tests. No signal predicted the direction of the price. The data do not show at which horizon the forecasts stop working (new figure). On six other cryptocurrencies, four of eight unchanged forecasts passed. Trading volume and the daily span passed a later search. States that most of the difficulty gain disappears against the better of two simple rules chosen with hindsight.

## CHG-20261223-014

```yaml
id: "CHG-20261223-014"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper"
breaking: false
```

Updates every number that depends on the wrong Bitcoin price of November 13, 2026, and the report seals. The price errors change by less than 0.1%; simple rules still win ten of eleven comparisons. The combined warning of price drops catches 6 of 38 days instead of 5 of 37 and stays weak.

## CHG-20261223-013

```yaml
id: "CHG-20261223-013"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper"
breaking: false
```

Adds a missing limitation: the tests on past data use all series as published today, and we did not check when each value first appeared or whether it was revised later. No number and no verdict changes.

## CHG-20261223-012

```yaml
id: "CHG-20261223-012"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper"
breaking: false
```

Folds an independent read. Corrects the account of the first and second test, separates the error of price forecasts from their direction, withdraws the limit of one week, softens causal statements about security, explains the error measures, and adds a check against rules that look back one year. Three forecasts now count as passing every check, no longer the forecast of a 4% move.

## CHG-20261223-011

```yaml
id: "CHG-20261223-011"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper"
breaking: false
```

Discloses a second faulty price record, from November 25, 2011, that the plan of the second test required us to check. Repeating the test with a corrected value changes no verdict. Names two further years without which the difficulty forecast and the seven-day swing are borderline or miss.

## CHG-20261223-010

```yaml
id: "CHG-20261223-010"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper"
breaking: false
```

Corrects statements about the tests that were too favorable. The paper now says that the first five forecasts passed only at the second attempt, that the 10% fall and the range also fail the other significance test, how the second program came to the same results, that the forecast of large moves has been too high since 2023, and that the difficulty forecast does not help in the first tenth of an epoch. It explains which value of the simulation is scored. The figure on the tests now includes the forecast tests.

## CHG-20261223-009

```yaml
id: "CHG-20261223-009"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper"
breaking: false
```

Rewrites the paper along one question: what can be predicted about Bitcoin, and by which model? The main text is half as long. It names three families of models, shows what failed and what passed, and moves equations and detailed results of the simulation to appendices. Five figures are new or redrawn.

## CHG-20261223-008

```yaml
id: "CHG-20261223-008"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/.zenodo.json"
  - "paper/paper.pdf"
  - "paper/paper.qmd"
  - "paper/paper.tex"
breaking: false
```

Corrects statements that an independent read against the data and the source code found wrong or too strong. The prices at which modeled fleets switch off are assumed thresholds, two of them payments for switching off; the most efficient fleet still covered its electricity at the price low. The switch experiment shows how low mining power falls, not how long it stays down. The effect of missing fund deposits and of the difficulty adjustment was not isolated. The check on 2024 used months from the training data. The February table now says what was seen, not what was confirmed. The appendix gains two warning tests that were missing.

## CHG-20261223-007

```yaml
id: "CHG-20261223-007"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/paper.pdf"
  - "paper/paper.qmd"
  - "paper/paper.tex"
  - "paper/preamble.tex"
breaking: false
```

Adds findings from the independent second program for the forecast comparison. Falls of 10% at any daily close within the week could not be predicted either. The coupled model received later stock returns, which the simple price ranges did not use. One starting day does not show how reliable those ranges are. The limitations now give the number of separate forecast windows. The table of February statements stays on one page.

## CHG-20261223-006

```yaml
id: "CHG-20261223-006"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/paper.pdf"
  - "paper/paper.qmd"
  - "paper/paper.tex"
breaking: false
```

Corrects statements after a check against the data and the source code. The switch experiment turns off five links, not whole models, and each link is now described. The volatility gain does not meet the significance criterion at seven days either. The pace of blocks added little to the known part of the epoch before 2026. The price low came one day before the data end, not two. The February conclusion is quoted with its qualification, and the February topic that the data cannot check is named. Three of the four modeled fleets supply all of the starting power; the oldest starts switched off.

## CHG-20261223-005

```yaml
id: "CHG-20261223-005"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/.zenodo.json"
  - "paper/README.md"
  - "paper/figures"
  - "paper/paper.pdf"
  - "paper/paper.qmd"
  - "paper/paper.tex"
  - "paper/references.bib"
breaking: false
```

Adds a section on what can be predicted. Standard models are compared with simple rules for the price, the size of price swings, price ranges, sharp falls and the next difficulty. The conclusions now check each main statement of the February study. The February difficulty curve is compared on a common starting price: it equals 1 at $100,000, the observations at $67,467. Its error is therefore 0.202 (price groups weighted equally) and 0.085 (days weighted equally), not 0.366 and 0.277.

## CHG-20261223-004

```yaml
id: "CHG-20261223-004"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/.zenodo.json"
  - "paper/figures"
  - "paper/paper.pdf"
  - "paper/paper.qmd"
  - "paper/paper.tex"
breaking: false
```

Corrects two readings of the switch experiment. Most of the simulated mining shutdown occurs with all five tested links off, and no switch turns off miner sales, so the experiment does not show that miners barely affect the price. The conclusion now compares the number of new coins with observed fund flows instead. Benchmarks are counted as ten of eleven throughout, including both fee measures.

## CHG-20261223-003

```yaml
id: "CHG-20261223-003"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/.zenodo.json"
  - "paper/README.md"
  - "paper/figures"
  - "paper/paper.pdf"
  - "paper/paper.qmd"
  - "paper/paper.tex"
  - "paper/preamble.tex"
breaking: false
```

Rewrites the study around its main result: the collapse produced by the simulation did not occur in 2026. Adds a structured abstract, an opening figure for every main section, simple benchmarks, and conclusions on security and price. Long lists become sections, tables get suitable column widths, and the test plan, full scorecards, numerical methods and file checksums move to appendices. The title and the deposit description change accordingly. The equations and the sealed results are unchanged.

## CHG-20261223-002

```yaml
id: "CHG-20261223-002"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper/.zenodo.json"
  - "paper/README.md"
  - "paper/figures"
  - "paper/paper.pdf"
  - "paper/paper.qmd"
  - "paper/paper.tex"
breaking: false
```

Re-seals `paper/figures/fig2`--`fig4` and printed report digests (`f500c8f86637`, `5083e455cf1b`, `7b3ccdfee0bf`) under `powsec-cli` `2.1.0` (`aarch64-apple-darwin`), documents `target_triple` seal scope in `paper/README.md` (`0.6.0`) and `paper.qmd`, records the `4,645` final-tree plus `3,092` carried-forward (`238` killer-reverified) mutation composition, binds Figure 1 Panel A--D descriptions to their exact quantile versus ensemble-mean estimators, separates `R10` modeled zero insolvency fraction from legacy-contrast RMSEs and moves `R11` `NC`/`BIP-110` RMSEs to Column 3 alongside `q50` pinball and exceedance tuples in Column 4 under a broader diagnostics heading, updates `.zenodo.json` `publication_date` to `2026-12-23`, and regenerates `paper.tex` and `paper.pdf`.

## CHG-20261223-001

```yaml
id: "CHG-20261223-001"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper/paper.pdf"
  - "paper/paper.qmd"
  - "paper/paper.tex"
breaking: false
```

Synchronizes final `M3` workspace verification and change-scoped mutation qualification totals in `paper.qmd` (`a48b195`: `737` unit and integration tests plus `47` doctests = `784` test executions, `97.10%` line coverage across `70,373` lines, `92.28%` function coverage across `3,434` functions, and `7,737/7,737` `--changed-since v2.0.0` mutation tests resolved across all `25/25` disjoint module scopes with `7,063` caught, `674` unviable, `0` missed, and `0` timeouts) and regenerates `paper.tex` and `paper.pdf`.

## CHG-20261222-006

```yaml
id: "CHG-20261222-006"
date: "2026-12-22"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper/.zenodo.json"
  - "paper/paper.pdf"
  - "paper/paper.qmd"
  - "paper/paper.tex"
breaking: false
```

Orders the baseline version and DOI parenthetical in `paper.qmd` and `.zenodo.json` (`software v1.1.0, DOI 10.5281/zenodo.18673975; frozen repository baseline v1.2.0`) and regenerates `paper.tex` and `paper.pdf`.

## CHG-20261222-005

```yaml
id: "CHG-20261222-005"
date: "2026-12-22"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper"
breaking: false
```

Completes primary-source bibliographic metadata (`volume`, `number`, `pages`, `booktitle`, `publisher`, and LaTeX case protection across all `55` entries in `references.bib`, eliminating citeproc `ahead of print` placeholders), distinguishes the February 17, 2026 Zenodo preprint (`v1.1.0`, DOI `10.5281/zenodo.18675186`, preprint Concept DOI `10.5281/zenodo.18675185`) from the frozen repository baseline (`v1.2.0`, software DOI `10.5281/zenodo.18673975`) across `paper.qmd`, `.zenodo.json`, `README.md`, and `references.bib`, refines mathematical boundary, inference, Shapley, early-warning, and licensing descriptions in `paper.qmd`, documents XeLaTeX arXiv packaging in `README.md` (`0.5.0`) and SVG-only digest scope in `figures/README.md` (`0.2.0`), and regenerates `paper.tex` and `paper.pdf`.

## CHG-20261222-004

```yaml
id: "CHG-20261222-004"
date: "2026-12-22"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper"
breaking: false
```

Synchronizes workspace verification totals in `paper.qmd` with `M3` revision `0bec416` (`676` unit and integration tests plus `47` doctests = `723` test executions, `96.79%` line coverage across `67,778` lines, and `91.98%` function coverage across `3,303` functions) and regenerates `paper.tex` and `paper.pdf`.

## CHG-20261222-003

```yaml
id: "CHG-20261222-003"
date: "2026-12-22"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper"
breaking: false
```

Defines segment bridge minima, the rare-event benchmark, disclosure clocks, scorecard units, and warning labels. Updates workspace verification evidence at `48e3783`, aligns preprint keywords and fixes trailing whitespace in the arXiv keyword template, adds replay instructions, and regenerates TeX and PDF.

## CHG-20261221-004

```yaml
id: "CHG-20261221-004"
date: "2026-12-21"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper"
  - "paper/figures"
breaking: false
```

Integrated complete canonical `powsec-cli backtest` empirical results (`256` Regime 2 hindcast paths, `32 x 64 = 2,048` full-factorial five-engine ablation paths, seed `20260217...0001`) into `paper.qmd`, `.zenodo.json`, and `README.md` (`0.3.0`): added governed `paper/figures/` with SHA-256-verified canonical vector SVGs and `rsvg-convert` PDF conversions (`fig1`--`fig4`), embedded all four publication figures with detailed captions, added the full Table 3 empirical scorecard (`R1`--`R12`), the 9-estimand exact Shapley and Grabisch--Roubens interaction table, and the upgraded early-warning confusion-matrix table with `95%` Clopper--Pearson confidence intervals and Hanssen--Kuipers skill scores.

## CHG-20261221-003

```yaml
id: "CHG-20261221-003"
date: "2026-12-21"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper"
breaking: false
```

Closed the final delta-2 polish findings (`2 P2 + 2 P3`): replaced causal wording on December 4, 2026 miner returns in `paper.qmd` §§1 and 8 with strict descriptive comparison plus separate modeling motivation from positive pre-cutoff AI-factor equity betas; replaced unbreakable legacy CSV filenames in Table 5 (`@tbl-scoring`) column 2 with compact artifact tags keyed to exact `legacy/python-v1/output/*.csv` paths and column names directly below the table; replaced monospace `` `1/2016 ≈ 0.0496%` `` in §7 item 5 with inline math `$1/2016 \approx 0.0496\%$` to eliminate the missing U+FFFD glyph; and replaced the miscased `\LuaTeXversion` guard in both `paper/arxiv.sty` and `paper/_extensions/arxiv/arxiv.sty` with `\RequirePackage{iftex}` + `\ifPDFTeX`. Re-rendered `paper.tex` and `paper.pdf`.

## CHG-20261221-002

```yaml
id: "CHG-20261221-002"
date: "2026-12-21"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper"
breaking: false
```

Remediated all eight independent counter-read findings (`B-01`--`B-08`, `3 P1 + 3 P2 + 2 P3`): updated `.zenodo.json` and `paper.qmd` to Zenodo's canonical `continues` relation; aligned December 4, 2026 miner cohort returns and November/December BTC spot figures in `paper.qmd` §§1 and 8 directly to the pinned `2023–2026` evaluation snapshot; split the `ChaCha20`/`Sobol` key-derivation display equation across two `aligned` rows and guarded legacy `ptm`/`phv` font overrides in `arxiv.sty` under XeLaTeX/LuaLaTeX; restored the `1,443`-record `excluded-lower-priority-tail` row in PRISMA-2020 Table 1; restored missing `CONCEPT.md` and `hindcast.rs` boundary conditions across §3 (insolvent miner freeze and `(1 - \iota)` AI cashflow factor, named-entity max with `{0}`, positive corporate BTC guard, `Q_deriv = Q_narr + Q_margin`, closing log-price clamp with `\Delta \psi^{\text{temp}}`, `\Lambda_J = 0` deterministic branch, and `24`-hour open/closed session bridge distinction); restored Table 3 disclosure and legacy distinctions (`Row 7`, `Row 8`, `Row 11`, `Row 12`) in §4; separated the `2015`-gap convention (`1/2016 ≈ 0.0496%`) from compact `nBits` quantization in §6; and normalized three literal CSL typography strings in `references.bib` (`Easley`, `Fissler`, `Merton 1974`). Re-rendered `paper.tex` and `paper.pdf`.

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
