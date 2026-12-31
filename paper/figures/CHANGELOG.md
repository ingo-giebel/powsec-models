---
title: "PoW Security Models follow-up study figures changelog"
document_type: "changelog"
status: "current"
version: "0.38.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-31"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models follow-up study figures changelog

This changelog records intentional changes in `paper/figures` and their consequences.

## CHG-20261231-001

```yaml
id: "CHG-20261231-001"
date: "2026-12-31"
author: "Ingo Giebel"
category: "release"
scope:
  - "paper/figures/README.md"
  - "paper/figures/fig2-table3-scorecard-comparison.svg"
  - "paper/figures/fig2-table3-scorecard-comparison.pdf"
  - "paper/figures/fig3-engine-shapley-attribution.svg"
  - "paper/figures/fig3-engine-shapley-attribution.pdf"
  - "paper/figures/fig4-early-warning-timeline.svg"
  - "paper/figures/fig4-early-warning-timeline.pdf"
breaking: false
```

Draws the figures of the `2.2.0` release candidate, not tagged and not accepted as of the edition date. `fig2`, `fig3`, and `fig4` come from a fresh backtest and carry its report seals. `fig1`, the frozen inputs and the origin of the CSV files are unchanged.

## CHG-20261229-004

```yaml
id: "CHG-20261229-004"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper/figures/README.md"
  - "paper/figures/build_atlas.py"
  - "paper/figures/study-*-atlas.svg"
  - "paper/figures/study-*-atlas.pdf"
  - "paper/figures/atlas-r16.pdf"
  - "paper/figures/study-50-learning.svg"
  - "paper/figures/study-50-learning.pdf"
  - "paper/figures/study-59-regimes.svg"
  - "paper/figures/study-59-regimes.pdf"
breaking: false
```

Names the known test years in panel `(c)` of all 56 Field Guide plates and the two-up reading copy. The headings span `1990–2026` for Rounds 12, 13 and 15, `2019–2026` for Round 11, and `2020–2026` otherwise. The plotted results and `atlas-specs.json` are unchanged. The figure index and the AUC axis on `study-59-regimes` describe historical holdouts. The wider decision box on `study-50-learning` separates the first and last characters from the blue border.

## CHG-20261229-003

```yaml
id: "CHG-20261229-003"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper/figures/study-105-coupled-settling.svg"
  - "paper/figures/study-105-coupled-settling.pdf"
  - "paper/figures/study-106-coupled-diagnostics.svg"
  - "paper/figures/study-106-coupled-diagnostics.pdf"
breaking: false
```

Regenerates `study-105-coupled-settling` and `study-106-coupled-diagnostics` (.svg and .pdf) with the constant-sum low-drive jump marked as an untested slow-settling explanation and the diagnostic table heading relabeled to `SUSPECTED CAUSE (UNTESTED)`.

## CHG-20261229-002

```yaml
id: "CHG-20261229-002"
date: "2026-12-29"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper/figures/README.md"
breaking: false
```

Distinguishes the Round 15 size and width checks for all 12 members of each design from the trained-weight checks for the first member of three designs, all modular members and the one self-surgery member without a reset.

## CHG-20261229-001

```yaml
id: "CHG-20261229-001"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper/figures"
breaking: false
```

Regenerates the SVG and PDF pairs for `study-40`, `study-43`, `study-50`, `study-52` and `study-58` with clear labels. Corrects the `$1.25m` tick on `study-100` and widens both router boxes on `study-120`. Uses each round’s 0–5 day means for every bar and the Bitcoin reference on `study-114` through `study-122`. Distinguishes the Kohonen result from holding Bitcoin without delay, updates the specifications and rebuilds the affected atlas plates and two-up reading copy.

## CHG-20261228-002

```yaml
id: "CHG-20261228-002"
date: "2026-12-28"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper/figures"
breaking: false
```

Corrects screening totals, scenario and field-guide labels, scorecard geometry and the Round 20 diagrams. Documents the locked replay of the initial network arrays and updates the vector plates.

## CHG-20261228-001

```yaml
id: "CHG-20261228-001"
date: "2026-12-28"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper/figures/README.md"
breaking: false
```

Distinguishes the four archived CLI figure pairs from the 124 study pairs and identifies the 123 plates used in the paper. Documents the compact title-page comparison and the paper-sized scorecard in the inventory and caption guide.

## CHG-20261227-004

```yaml
id: "CHG-20261227-004"
date: "2026-12-27"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper/figures/build_atlas.py"
  - "paper/figures/atlas-specs.json"
  - "paper/figures/atlas-r16.pdf"
  - "paper/figures/study-*.svg"
  - "paper/figures/study-*.pdf"
breaking: false
```

Rebuilds all study, coupled-NN, and Field Guide vector plates (`124` `.svg`/`.pdf` pairs plus `atlas-r16.pdf`, verified byte-identical across consecutive builds) while keeping all four frozen `v2.1.0` backtest artifacts (`fig1-*`..`fig4-*`) untouched: adds `study-28-headline` and `study-123-scorecard`, raises every Field Guide and coupled-NN plate to `>= 6.0 pt` printed type size, records `panel_b_evidence_class` across all `56` plates (`26` schematic) with automated caption enforcement in `build_atlas.py`, relabels `study-86` as illustrative schematic correlation wiring, fixes `study-69` to `6` families and `$2.62m` (`C2`), extends Round 15 starting-state verification to all five architectures, anchors `auc_compare` bars (`study-89..93`, `study-110`, `study-112`) at the `0.50` chance baseline, and adds explicit vertical axis ticks to `study-94..103` and `study-113`.

## CHG-20261227-003

```yaml
id: "CHG-20261227-003"
date: "2026-12-27"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper/figures/README.md"
  - "paper/figures/fig3-engine-shapley-attribution.svg"
  - "paper/figures/fig3-engine-shapley-attribution.pdf"
  - "paper/figures/study-16-attribution.svg"
  - "paper/figures/study-16-attribution.pdf"
  - "paper/figures/study-60-simrepair.svg"
  - "paper/figures/study-60-simrepair.pdf"
  - "paper/figures/inputs/engine-ablation-shapley.csv"
  - "paper/figures/inputs/engine-ablation-coalitions.csv"
breaking: false
```

Regenerates `fig3-engine-shapley-attribution` (remediated `engine_ablation_sha256` seal `a2d01af3656e`), `study-16-attribution`, and `study-60-simrepair` from the remediated switched-off counterfactuals; replaces `inputs/engine-ablation-shapley.csv`; adds `inputs/engine-ablation-coalitions.csv` with all `32` coalition means across the nine estimands; moves the study-60 callout clear of the Miner-only curve; and documents in `README.md` that the frozen `v2.1.0` `inputs/backtest-manifest.json` keeps authenticating the all-links-on inputs while the two ablation tables are pinned in `programs/python/figures.py` and checked against a fresh replay.

## CHG-20261227-002

```yaml
id: "CHG-20261227-002"
date: "2026-12-27"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/figures"
breaking: false
```

Redraws Field Guide vector plates 62 through 103 (`study-62-atlas`–`study-103-atlas`) and adds plates 109 through 122 (`study-109-atlas`–`study-122-atlas`, `56` initial-versus-trained plates total) together with `atlas-specs.json` and `atlas-r16.pdf` via `build_atlas.py`, upgrades layer/neuron/connection annotations on `study-32-designs` and `study-33-swingnets`, and adds safe-Rust `Cycle 0` versus `Cycle 4` architecture snapshot receipt `coupled-nn-snapshots.json` and deterministic Appendix F vector plates `study-107-coupled-nn1-architecture` and `study-108-coupled-nn2-architecture` (`126` governed vector figures total: `122` study plates plus `fig1`--`fig4`).

## CHG-20261227-001

```yaml
id: "CHG-20261227-001"
date: "2026-12-27"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/figures"
breaking: false
```

Adds deterministic vector plates 104 through 106 (`study-104-coupled-mechanism`, `study-105-coupled-settling`, `study-106-coupled-diagnostics`) rendered from committed Round 20 artifacts by `programs/python/figures_coupled_nn.py` for Appendix F (`#sec-app-coupled-nn`), bringing the governed figure inventory to `110` vector plates (`106` study plates plus `fig1`--`fig4`).

## CHG-20261226-001

```yaml
id: "CHG-20261226-001"
date: "2026-12-26"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/figures"
breaking: false
```

Adds vector plates 62 through 103 for the neural network field guide.

## CHG-20261225-003

```yaml
id: "CHG-20261225-003"
date: "2026-12-25"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/figures"
breaking: false
```

Adds study plates 60 and 61 (`study-60-simrepair`, `study-61-holdout`): Round 14 diagnostic `2 x 2` + `10,000`-path `r2` comparison of Spot ETF custody retention and coupled active-hashrate collapse, and the untouched December 7–24, 2026 post-`M3` holdout trajectories and 4-channel RMSE ratios against persistence.

## CHG-20261225-002

```yaml
id: "CHG-20261225-002"
date: "2026-12-25"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/figures"
breaking: false
```

Adds study plates 58 and 59 (`study-58-macro`, `study-59-regimes`): paired `PRICE`/`JOINT`/`MACRO` detection and drawdown vs. growth on 12 untouched countries, US validation decade regime shifts, post-1989 panel generalization, and eight retrospective peak diagnostics.

## CHG-20261225-001

```yaml
id: "CHG-20261225-001"
date: "2026-12-25"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/figures"
breaking: false
```

Adds study plates 53 to 57: a century of falls, ten kinds of networks, alarms for shares, networks before and after they rebuilt themselves, and alarms around six collapses.

## CHG-20261224-009

```yaml
id: "CHG-20261224-009"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/figures"
breaking: false
```

Adds study plates 42 to 52: storm network, coins that failed, and the plates of the textbook appendix.

## CHG-20261224-008

```yaml
id: "CHG-20261224-008"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/figures"
breaking: false
```

Adds study plates 40 (joint model) and 41 (skill of a forecast). Plate 28 shows the joint and the leading model without the trees and the average of nine, plate 39 has a row for the joint model, plate 19 names it.

## CHG-20261224-007

```yaml
id: "CHG-20261224-007"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/figures"
breaking: false
```

Adds study plates 34 to 39: decision matrix, leading model, bubble network, learned rhythm, three further models and value of the calls. Plate 28 shows the four calls and the range of random strategies, plate 19 the new first question. Plate 31 names the right number of inputs.

## CHG-20261224-006

```yaml
id: "CHG-20261224-006"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/figures"
breaking: false
```

Adds study plates 29 to 33: daily calls against chance, crude rules, settings, and the layers of all networks. Plate 28 also shows the halving clock.

## CHG-20261224-005

```yaml
id: "CHG-20261224-005"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/figures"
breaking: false
```

Adds study plate 28: what five strategies and holding bitcoin or world shares made of $100,000.

## CHG-20261224-004

```yaml
id: "CHG-20261224-004"
date: "2026-12-24"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper/figures"
breaking: false
```

Plate 19 names the limit of the swing forecasts, and plate 27 calls its diamonds possible only in hindsight.

## CHG-20261224-003

```yaml
id: "CHG-20261224-003"
date: "2026-12-24"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper/figures"
breaking: false
```

Corrects plate 27 and `other-models.json`: the direction with values of the coming days is measured against the best constant guess, like the tests, and the p-values are corrected before rounding. New legend and caption.

## CHG-20261224-002

```yaml
id: "CHG-20261224-002"
date: "2026-12-24"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper/figures"
breaking: false
```

Adds study plate 27 (networks, other risk models and economic data) and its input file `other-models.json` with the 63 tests and the comparison with values known in advance.

## CHG-20261224-001

```yaml
id: "CHG-20261224-001"
date: "2026-12-24"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper/figures"
breaking: false
```

Adds study plate 26 (causes of the simulated collapse) and its input file `collapse-causes.json` with the settings, random seeds and results of the additional runs.

## CHG-20261223-016

```yaml
id: "CHG-20261223-016"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper/figures/study-11-benchmarks.pdf"
  - "paper/figures/study-11-benchmarks.svg"
  - "paper/figures/study-20-forecasts.pdf"
  - "paper/figures/study-20-forecasts.svg"
breaking: false
```

Redraws the benchmark plate with the names used in the tables and the forecast plate without the price trend.

## CHG-20261223-015

```yaml
id: "CHG-20261223-015"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper/figures/study-24-families.pdf"
  - "paper/figures/study-24-families.svg"
breaking: false
```

Redraws the plate of the three model families with the wording on the four further checks.

## CHG-20261223-014

```yaml
id: "CHG-20261223-014"
date: "2026-12-23"
author: "Ingo Giebel"
category: "feature"
scope:
  - "paper/figures"
breaking: false
```

Adds plate 25, the gain of the forecast models by horizon, with its data and caption.

## CHG-20261223-013

```yaml
id: "CHG-20261223-013"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper/figures"
breaking: false
```

Regenerates the sealed backtest inputs, the forecast comparison, the four original figures and the study plates 1, 5, 11, 12, 14 and 17 from revision `r2` of the evaluation vintage, which corrects the Bitcoin price of November 13, 2026. No caption changes.

## CHG-20261223-012

```yaml
id: "CHG-20261223-012"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "paper/figures"
breaking: false
```

Corrects labels on the plates for families, evaluation, findings and forecasts, and shows the missing test period of the price trend.

## CHG-20261223-011

```yaml
id: "CHG-20261223-011"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/figures"
breaking: false
```

Adds the tests of the forecast models to the plate on evaluation.

## CHG-20261223-010

```yaml
id: "CHG-20261223-010"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/figures"
breaking: false
```

Redraws the forecast and findings plates and adds plates for risk, difficulty, the year 2026 and the three families of models.

## CHG-20261223-009

```yaml
id: "CHG-20261223-009"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/figures"
breaking: false
```

Redraws four study plates. The fleet plate adds the electricity cost of the two fleets whose threshold is a payment for switching off. The overview marks the day of the lowest hashrate with a line instead of a point on the hashprice curve. The benchmark and findings plates name what they measure. Captions and sources follow.

## CHG-20261223-008

```yaml
id: "CHG-20261223-008"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/figures"
breaking: false
```

Redraws nine study plates after an editorial review. The attribution plate now shows that most of the simulated mining shutdown happens with all five links off, which the earlier version did not reveal. The fee plate covers the queue lengths at which the rule fails. Captions and sources follow.

## CHG-20261223-007

```yaml
id: "CHG-20261223-007"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/figures"
breaking: false
```

Restores the original bytes of the sealed CSV inputs, which line-ending normalization had changed, so that the renderer accepts them in a fresh checkout. The benchmark figure drops the rows based on the first later retarget, which was unknown at the cutoff, and names its rows in plain words.

## CHG-20261223-006

```yaml
id: "CHG-20261223-006"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/figures"
breaking: false
```

Normalizes line endings in vector paths to keep generated SVG changes whitespace-clean without changing the drawings.

## CHG-20261223-005

```yaml
id: "CHG-20261223-005"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/figures"
breaking: false
```

Adds attribution, warning performance, model boundaries and the closing summary.

## CHG-20261223-004

```yaml
id: "CHG-20261223-004"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/figures"
breaking: false
```

Compares simple benchmarks, price, block production, binned difficulty and fund balances.

## CHG-20261223-003

```yaml
id: "CHG-20261223-003"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/figures"
breaking: false
```

Adds pool concentration, fees, the selling loop, data coverage and evaluation design.

## CHG-20261223-002

```yaml
id: "CHG-20261223-002"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/figures"
breaking: false
```

Adds the locked Python figure helper and the overview, literature, model, epoch and fleet plates.

## CHG-20261223-001

```yaml
id: "CHG-20261223-001"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/figures"
breaking: false
```

Re-seals `fig2-table3-scorecard-comparison.svg` (`bd0a027afe44…`), `fig3-engine-shapley-attribution.svg` (`328ab1432ef0…`), and `fig4-early-warning-timeline.svg` (`0d2d029f078b…`) plus their `rsvg-convert` PDF counterparts under workspace crate version `2.1.0` (`aarch64-apple-darwin`; `fig1-hindcast-trajectories.svg` unchanged at `18d6995805ca…`), and documents target-triple seal provenance in `README.md` (`0.3.0`).

## CHG-20261222-001

```yaml
id: "CHG-20261222-001"
date: "2026-12-22"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper/figures/README.md"
breaking: false
```

Clarifies in `paper/figures/README.md` (`0.2.0`) that the pinned SHA-256 digests authenticate the canonical `powsec-cli backtest` `.svg` vector files (whereas rendered `.pdf` bytes depend on PDF creation metadata, font resolution, and `librsvg`/Cairo versions) and provides a directly runnable shell loop for regenerating `fig1`--`fig4.pdf`.

## CHG-20261221-001

```yaml
id: "CHG-20261221-001"
date: "2026-12-21"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper/figures"
breaking: false
```

Added the four canonical SHA-256-sealed vector SVGs emitted by `powsec-cli backtest` (`fig1-hindcast-trajectories.svg`, `fig2-table3-scorecard-comparison.svg`, `fig3-engine-shapley-attribution.svg`, `fig4-early-warning-timeline.svg`) and rendered their vector PDF counterparts via `rsvg-convert` for standalone XeLaTeX/arXiv compilation.
