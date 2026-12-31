---
title: "PoW Security Models showcases changelog"
document_type: "changelog"
status: "current"
version: "0.44.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-31"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models showcases changelog

This changelog records additions and updates to milestone showcase files.

## CHG-20261231-004

```yaml
id: "CHG-20261231-004"
date: "2026-12-31"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/showcase/M6.html"
  - "docs/showcase/README.md"
  - "docs/showcase/acceptance.json"
breaking: false
```

Adds the accepted showcase [M6.html](M6.html) for the published Zenodo preprint, bound to `48d39ad62578e9572866bf74a543e6d19fc1ca07` in [acceptance.json](acceptance.json), and lists it in [README](README.md) (`0.12.0`).

## CHG-20261231-003

```yaml
id: "CHG-20261231-003"
date: "2026-12-31"
author: "Ingo Giebel"
category: "release"
scope:
  - "docs/showcase/M5.html"
  - "docs/showcase/README.md"
  - "docs/showcase/acceptance.json"
breaking: false
```

Records design-authority acceptance of Milestone `M5` on `2026-12-31` bound to `9711c2a7a7263387f2c4c9b06248c9273ade3590` in [acceptance.json](acceptance.json), promotes [M5.html](M5.html) from `draft` to `accepted` for release `v2.2.0` (`SHW-006`), and updates Table 1 of [README](README.md) (`0.11.0`).

## CHG-20261231-002

```yaml
id: "CHG-20261231-002"
date: "2026-12-31"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/showcase/M5.html"
breaking: false
```

Clarifies the summary row of the mutation table in [M5.html](M5.html) (`19 files in 9 scopes; other 17 scopes: 0 in diff`) so it distinguishes scopes with zero in-diff mutants from unchanged files.

## CHG-20261231-001

```yaml
id: "CHG-20261231-001"
date: "2026-12-31"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/showcase/M5.html"
breaking: false
```

Binds the untagged [M5 draft](M5.html) to qualified revision `9711c2a` (`2026-12-31`) and replaces the pending mutation placeholder with the completed 26-scope `--changed-since v2.1.0` run (`1,943` mutants across `19` changed Rust files and `0` across `17` unchanged scopes in `2h 26m 32s`: `1,880` caught, `63` not compilable, `0` missed, `0` timeouts). The milestone has not been accepted.

## CHG-20261230-003

```yaml
id: "CHG-20261230-003"
date: "2026-12-30"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/showcase/M5.html"
breaking: false
```

Binds the untagged [M5 draft](M5.html) to the integrated implementation `2a600b2`. The milestone has not been accepted.

## CHG-20261230-002

```yaml
id: "CHG-20261230-002"
date: "2026-12-30"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/showcase/M5.html"
  - "docs/showcase/README.md"
  - "docs/showcase/CHANGELOG.md"
breaking: false
```

Adds the draft [M5 showcase](M5.html) and its index entry. The draft identifies the revision assessed in `review-20261230-02` (`0f2f18f`); it does not record acceptance. The accepted pages for M0 through M4 have not changed.

## CHG-20261230-001

```yaml
id: "CHG-20261230-001"
date: "2026-12-30"
author: "Ingo Giebel"
category: "docs"
scope:
  - "README.md"
breaking: false
```

Adds section 2 "Corrections since acceptance" to the showcase index: the mining-power figures of `M3` with all five links off are now `61 of 64` paths and a mean low of `6.2%`. The accepted pages `M0` to `M4` are unchanged.

## CHG-20261225-004

```yaml
id: "CHG-20261225-004"
date: "2026-12-25"
author: "Ingo Giebel"
category: "release"
scope:
  - "M3.html"
  - "M3/CHANGELOG.md"
  - "M4.html"
  - "M4/CHANGELOG.md"
  - "README.md"
  - "acceptance.json"
breaking: false
```

Records formal design-authority acceptance of Milestones `M3` and `M4` on `2026-12-25` bound to reviewed revision `2071fa255fde02072ea629f71e33d463006f8831` in [acceptance.json](acceptance.json) and promotes [M3](M3.html), [M4](M4.html), and [README](README.md) (`0.9.0`) from `draft` to `accepted` (`SHW-006`) for release `v2.1.0`.

## CHG-20261225-003

```yaml
id: "CHG-20261225-003"
date: "2026-12-25"
author: "Ingo Giebel"
category: "docs"
scope:
  - "M3.html"
  - "M3/CHANGELOG.md"
  - "M4.html"
  - "M4/CHANGELOG.md"
breaking: false
```

Replaces the printed February 17 fee controls in [M3](M3.html) with the exact cutoff values (`1.4562` sat/vB and `0.084108`) and attributes `Holm p = 0.0024` in [M4](M4.html) to the `1,699`-common-shift drawdown sensitivity test rather than the separate constant-share growth inequality (plus `14 lessons` wording in Appendix A), keeping both pages bound to `2071fa255fde02072ea629f71e33d463006f8831`.

## CHG-20261225-002

```yaml
id: "CHG-20261225-002"
date: "2026-12-25"
author: "Ingo Giebel"
category: "docs"
scope:
  - "M3.html"
  - "M3/CHANGELOG.md"
  - "M4.html"
  - "M4/CHANGELOG.md"
breaking: false
```

Refines simple-benchmark control counts, Round 11/12 AUC and comparator descriptions, the exact `$68,236.54` `r2` November 13 Bitcoin close, the `15`-section Appendix A textbook summary, `146`-entry subject index, `117`/`119` reference count, `paper.pdf` byte count, and ten-architecture Round 12 taxonomy in [M3](M3.html) and [M4](M4.html), and rebinds both generated headers to `2071fa255fde02072ea629f71e33d463006f8831` (tree `19b94566d1ce0f26a0687621c9ada31c094a6fa9`).

## CHG-20261225-001

```yaml
id: "CHG-20261225-001"
date: "2026-12-25"
author: "Ingo Giebel"
category: "docs"
scope:
  - "M3.html"
  - "M3/CHANGELOG.md"
  - "M4.html"
  - "M4/CHANGELOG.md"
breaking: false
```

Synchronizes the draft [M3](M3.html) and [M4](M4.html) showcases through Round 12, the December 24, 2026 thirteen-strategy live-record receipt, and the provisional `M5`–`M8` roadmap, and rebinds both generated headers to candidate revision `747811c23d0b61eceeed4a294a81069d43e2f88e` (tree `ec7d1a08f87070c665b03c8b2d624b00cb0343b0`).

## CHG-20261224-007

```yaml
id: "CHG-20261224-007"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "docs/showcase"
breaking: false
```

M4 names the total of 89 tests after the second series on neural networks and mixtures. Status and reviewed revision are unchanged.

## CHG-20261224-006

```yaml
id: "CHG-20261224-006"
date: "2026-12-24"
author: "Ingo Giebel"
category: "fix"
scope:
  - "docs/showcase"
breaking: false
```

`M4.html` no longer says that the price cannot be predicted, but that no model we tried worked, and states the decision of December 23, 2026.

## CHG-20261224-005

```yaml
id: "CHG-20261224-005"
date: "2026-12-24"
author: "Ingo Giebel"
category: "fix"
scope:
  - "docs/showcase"
breaking: false
```

`M4.html` states 19 models for the price change and twelve signals for its direction instead of 15 and eight, because the fourth round of tests had added four of each.

## CHG-20261224-004

```yaml
id: "CHG-20261224-004"
date: "2026-12-24"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/showcase"
breaking: false
```

`M4.html` states the result of 63 further tests and the new number of figures.

## CHG-20261224-003

```yaml
id: "CHG-20261224-003"
date: "2026-12-24"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/showcase/M4.html"
breaking: false
```

States in the draft showcase of `M4` that forecasts of trading volume and the daily span are published together with the eight forecasts.

## CHG-20261224-002

```yaml
id: "CHG-20261224-002"
date: "2026-12-24"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/showcase/M4.html"
breaking: false
```

States in the draft showcase of `M4` that the forecasts of price swings have shown no gain in percentage points since 2023.

## CHG-20261224-001

```yaml
id: "CHG-20261224-001"
date: "2026-12-24"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/showcase"
breaking: false
```

`M3.html` and `M4.html` state what causes the simulated collapse, according to additional runs after the test. `M3.html` explains that the lowest block count of June 3 can arise by chance.

## CHG-20261223-017

```yaml
id: "CHG-20261223-017"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/showcase/M3.html"
  - "docs/showcase/M4.html"
breaking: false
```

Describes the paper as it is now. M4 says which checks and limits concern the earlier simulation draft, and fills the second bar of its chart.

## CHG-20261223-016

```yaml
id: "CHG-20261223-016"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "docs/showcase/M4.html"
breaking: false
```

Follows a referee report on the paper: names the four further checks as checks on Bitcoin, says that the result on six other cryptocurrencies is a joint one, and states when the daily forecasts appear.

## CHG-20261223-015

```yaml
id: "CHG-20261223-015"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "docs/showcase/M4.html"
breaking: false
```

Adds the tests on the direction of the price and on other cryptocurrencies.

## CHG-20261223-014

```yaml
id: "CHG-20261223-014"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "docs/showcase/M3.html"
  - "docs/showcase/M4.html"
breaking: false
```

Updates the numbers and one chart point that depend on the corrected Bitcoin price of November 13, 2026.

## CHG-20261223-013

```yaml
id: "CHG-20261223-013"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "docs/showcase/M4.html"
breaking: false
```

Corrects the statements about the price, the tests and the number of figures, and names the check that the 4% forecast fails.

## CHG-20261223-012

```yaml
id: "CHG-20261223-012"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "docs/showcase/M4.html"
breaking: false
```

States the first, missed test of five forecasts and the start date of the eight daily forecasts.

## CHG-20261223-011

```yaml
id: "CHG-20261223-011"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "docs/showcase/M4.html"
breaking: false
```

Opens the page on the follow-up paper with the eight forecasts that passed and the models that failed.

## CHG-20261223-010

```yaml
id: "CHG-20261223-010"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "M3.html"
  - "M4.html"
breaking: false
```

Calls the revenue levels at which modeled fleets switch off thresholds instead of costs, and says that two of them are payments for switching off. The switch experiment is described by the lowest point of mining power, not as a lasting shutdown.

## CHG-20261223-009

```yaml
id: "CHG-20261223-009"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "M3.html"
  - "M4.html"
breaking: false
```

States on both draft pages what the switch experiment does and does not show: most of the simulated mining shutdown occurs with all five links off, and withdrawals triggered by falling prices stay active in every combination.

## CHG-20261223-008

```yaml
id: "CHG-20261223-008"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - "M3.html"
  - "M4.html"
breaking: false
```

States the full benchmark result on both draft pages: simple rules won 10 of 11 comparisons, the prior-year average also beats the model on the eleventh (the futures premium), and fees were the largest failure. The [M3](M3.html) page now also reports where the model did better, how rarely its price range held, and that the matching $40,000–45,000 band rests on one real day. The [M4](M4.html) page separates the reviewed draft with four figures from the revised draft with 19.

## CHG-20261223-007

```yaml
id: "CHG-20261223-007"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - "M0.html"
breaking: false
```

Explains why the original baseline is frozen and which parts of the proposed simulation actually ran at acceptance. The [M0](M0.html) page keeps its generated evidence and reviewed revision.

## CHG-20261223-006

```yaml
id: "CHG-20261223-006"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - "M1.html"
breaking: false
```

Shows how the two evidence cutoffs separate model settings from evaluation and which outcomes cannot be inferred. The [M1](M1.html) page keeps its generated evidence and reviewed revision.

## CHG-20261223-005

```yaml
id: "CHG-20261223-005"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - "M2.html"
breaking: false
```

Explains how a synthetic shock moves through the accepted simulation, with the accounting checks and limits of the exercise. The [M2](M2.html) page keeps its generated evidence and reviewed revision.

## CHG-20261223-004

```yaml
id: "CHG-20261223-004"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - "M3.html"
breaking: false
```

Contrasts the 292-day replay with observed prices, mining power, difficulty and simple benchmarks. Separates warnings from forecasts and the draft from formal acceptance. The [M3](M3.html) page keeps its generated evidence and reviewed revision.

## CHG-20261223-003

```yaml
id: "CHG-20261223-003"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - "M4.html"
breaking: false
```

Opens the follow-up study with the gap between modeled and observed mining and fund flows. Distinguishes the draft under revision from its original review evidence. The [M4](M4.html) page keeps its generated evidence and reviewed revision.

## CHG-20261223-002

```yaml
id: "CHG-20261223-002"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - "M3.html"
  - "M3/CHANGELOG.md"
breaking: false
```

Rebinds the draft [M3](M3.html) showcase to candidate revision 44a3598cdeef8a159e702a8c96cb58ec8faaed3f (tree 5480c8ff888bc82ae41d6872b1a75c2a3b058aba) after the first joint review round: workspace crates versioned `2.1.0` with re-sealed report digests (`f500c8f86637`, `5083e455cf1b`, `7b3ccdfee0bf`), the reference-target seal disclosure, the corrected Figure 1 panel description, the `4,645` final-tree plus `3,092` carried-forward mutation composition with all `238` weakly bound carried kills re-run and caught, and a new `release_seal_gate` integration suite (787 passing test executions: 740 unit and integration tests plus 47 doctests; 97.10% line coverage across 70,373 lines; 92.28% function coverage across 3,434 functions).

## CHG-20261223-001

```yaml
id: "CHG-20261223-001"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - "M3.html"
  - "M3/CHANGELOG.md"
  - "M3/README.md"
  - "README.md"
breaking: false
```

Adds the draft [M3](M3.html) showcase bound to candidate revision `f2032933626de8c37db35c61d4194c1c424a4611` (tree `ed62857de9608e767f1454b0f72f1194c23bb199`) and indexes its [M3](M3/README.md) inline-SVG asset notes: `784` passing test executions (`737` unit/integration tests plus `47` doctests), `97.10%` line coverage across `70,373` lines (`92.28%` function coverage across `3,434` functions), `25/25` disjoint `--changed-since v2.0.0` mutation scopes passed across all `34` production Rust files (`7,737` mutants: `7,063` caught, `674` unviable, `0` missed, `0` timeouts), and `12/12` byte-identical fresh-clone `powsec-cli backtest` replay against the sealed `7124dc1` bundle (`backtest-manifest.json` `2e5f19d2a28a7e68…`). Independent exact-revision acceptance reviews and the design-authority decision remain open.

## CHG-20261216-003

```yaml
id: "CHG-20261216-003"
date: "2026-12-16"
author: "Ingo Giebel"
category: "docs"
scope:
  - "M2.html"
  - "README.md"
  - "acceptance.json"
breaking: false
```

Records formal design-authority acceptance of Milestone `M2` on `2026-12-16` bound to reviewed revision `668909e2b453d2eae5eb422bac3cb59566eb7771` in `acceptance.json` and promotes `M2.html` and the showcase directory index from `draft` to `accepted`.

## CHG-20261216-002

```yaml
id: "CHG-20261216-002"
date: "2026-12-16"
author: "Ingo Giebel"
category: "docs"
scope:
  - "M2.html"
breaking: false
```

Re-binds the draft Milestone `M2` showcase (`M2.html`) to candidate revision `668909e2b453d2eae5eb422bac3cb59566eb7771` (tree `c25b8cf051184911adccd6a4b2199767cd01a5d6`): `229/229` tests, `97.51%` line coverage across `19,822` lines, `3,693/3,693` unique column-span-bound mutants across all `18/18` workspace modules (`3,542` caught, `151` unviable, `0` missed, `0` timeouts, `0` tool errors; `457` fresh across `powsec-core/src/scenario.rs` [`435` caught, `22` unviable] plus `3,236` carried from `17` SHA-256-identical modules [`3,107` caught, `129` unviable]); verifies `95/95` numeric tokens against the authoritative `powsec-cli` JSON receipts; and updates the Figure 1, Figure 4, and schema-fixture revision captions.

## CHG-20261216-001

```yaml
id: "CHG-20261216-001"
date: "2026-12-16"
author: "Ingo Giebel"
category: "docs"
scope:
  - "M2.html"
breaking: false
```

Re-binds the draft Milestone `M2` showcase (`M2.html`) to candidate revision `f1833a84280ea81c809016a3b2e64786920cad9a` (tree `34ce394991de662c17fefb3319e915aa8a80d469`): `228/228` tests, `97.50%` line coverage across `19,787` lines, `3,676/3,676` unique column-span-bound mutants across all `18/18` workspace modules (`3,525` caught, `151` unviable, `0` missed, `0` timeouts, `0` tool errors; `1,103` fresh across `powsec-core/src/{scenario,engine5,orchestrator}.rs` [`1,070` caught, `33` unviable] plus `2,573` carried from `15` SHA-256-identical modules); regenerates every receipt excerpt from the final JSON keyed by field and dimension ID (default `powsec-cli simulate` `724/10,000` [`7.24%`] and `powsec-cli sobol` `6,184/65,536` [`9.436%`] corporate equity wipeouts); states the Sobol work as `R × (d + 2) × N × M_inner × T = 8 × 8 × 32 × 32 × 4,320 = 283,115,520` steps; and separates per-step tolerance enforcement in both runs from the observed Monte Carlo residual maxima.

## CHG-20261215-002

```yaml
id: "CHG-20261215-002"
date: "2026-12-15"
author: "Ingo Giebel"
category: "docs"
scope:
  - "M2.html"
breaking: false
```

Refreshed and re-bound the draft Milestone `M2` showcase (`M2.html`) to clean-tree post-remediation candidate revision `bfcd25c6868494889f0dea52dbbce2a943332811` (`powsec-core` `0.8.0`, `powsec-cli` `0.3.0`, `concept/CONCEPT.md` `0.6.3`, `concept/PRIOR-ART-EVALUATION.md` `0.6.0`). Embedded the uncapped `4,320`-step (`180`-day) default `powsec-cli simulate` (`10,000` paths = `43.2M` steps, `63` corporate equity wipeouts [`0.63%`]) and default `powsec-cli sobol` (`8 x 32 x 32` = `65,536` trajectories = `283.1M` steps, `8/8` valid replicates, `584` trajectory wipeouts [`0.891%`]) receipts alongside the `400`-step intermediate and `12`-step zero-variance control views, added `policy_sha256` to `RunProvenance` documentation, aligned multi-thread receipt-identity, multi-epoch retarget test, domain tuning-constant, and stylized `M2` vs. exact `M1`/`M3` guardrail scope statements across all ten chapters and four SVG figures, and updated the `18`-module coverage and clean-tree `.tree-binding.json` mutation census (`224/224` passing tests, `97.43%` line coverage across `19,033` lines, `94.54%` function coverage, and `3,600/3,600` unique column-span-bound mutants: `3,449` caught, `151` unviable, `0` missed, `0` timeouts, `0` tool errors).

## CHG-20261215-001

```yaml
id: "CHG-20261215-001"
date: "2026-12-15"
author: "Ingo Giebel"
category: "docs"
scope:
  - "M2.html"
breaking: false
```

Re-bound the draft Milestone `M2` showcase (`M2.html`) to frozen `18/18`-module post-mutation candidate revision `3f0dea8cd5cff58b16aa12859d4884ae9d2afb87`. Updated all ten chapters, lifecycle and gate-progression SVG figures, and the `18`-module workspace coverage and mutation-testing census to reflect `205/205` passing workspace tests (`167` unit, `15` integration and `proptest`, `23` doctests), `97.28%` measured line coverage (`17,568 / 18,060` lines; `93.88%` function coverage [`797 / 849`]; `94.16%` region coverage [`18,944 / 20,118`]), and `100%` (`3,542/3,542`) `cargo-mutants` qualification across all `18` instrumented Rust modules (`3,394` caught, `148` unviable, `0` missed, `0` timeouts, `0` tool errors across Slices 2a [`0a4b98f`], 2c-1 [`4fc9271`], 2c-2 [`a417073`], and 2c-3 [`3f0dea8`]), with byte-identical `powsec-cli` validation, Monte Carlo, and RQMC Sobol receipts.

## CHG-20261214-001

```yaml
id: "CHG-20261214-001"
date: "2026-12-14"
author: "Ingo Giebel"
category: "docs"
scope:
  - "M2.html"
  - "M2/README.md"
  - "M2/CHANGELOG.md"
  - "README.md"
breaking: false
```

Authored the draft Milestone `M2` showcase (`M2.html`) bound to candidate revision `0a4b98f3be932e015442a0aa587ba0cf44fa3c20`. All ten chapters are present: an eight-tile evidence grid, four theme-adaptive inline SVG figures (lifecycle roadmap position, six-stage coupled `ChaCha20` step topology and 11-identity conservation auditor, measured 400-step RQMC Owen-scrambled Sobol sensitivity profile alongside the 12-step zero-variance Guardrail 4 null control, and Gate `M2.1`–`M2.4` execution and mutation-testing status), the `18`-module workspace coverage and mutant census (`156/156` tests, `95.09%` line coverage across `13,396` lines, `595/595` Gate `M2.4` mutants qualified with `0` missed and `3,079` `M2.1`–`M2.3` mutants queued), the `9`-schema / `53`-fixture `ENG-036` matrix, and scrubbed `powsec-cli` and `check-full.sh`/`check-deep.sh` transcripts. Initialized the `M2` asset directory (`M2/README.md`, `M2/CHANGELOG.md`) and registered both entries in `README.md` (`0.5.0`).

## CHG-20261213-001

```yaml
id: "CHG-20261213-001"
date: "2026-12-13"
author: "Ingo Giebel"
category: "docs"
scope:
  - "M1.html"
  - "README.md"
  - "acceptance.json"
breaking: false
```

Records design-authority acceptance of Milestone `M1` on `2026-12-13` bound to reviewed evidence revision `4606463d4a386360f42d27e2a2c947a41cb7ad9f` in `acceptance.json` and promotes `M1.html` and the showcase directory index from `draft` to `accepted`.

## CHG-20261212-002

```yaml
id: "CHG-20261212-002"
date: "2026-12-12"
author: "Ingo Giebel"
category: "docs"
scope:
  - "M1.html"
breaking: false
```

Rebinds the draft M1 showcase to `4606463`, refreshes the checksum inventory, and distinguishes operator default-template policy from measured filtering. Both exact-revision re-reviews remain pending.

## CHG-20261212-001

```yaml
id: "CHG-20261212-001"
date: "2026-12-12"
author: "Ingo Giebel"
category: "docs"
scope:
  - "M1.html"
breaking: false
```

Rebinds the draft M1 showcase to `2c61711` and updates its checksum inventory, ETF AUM release gate, template evidence, screening limits, and CME basis coverage. Separates automated verification from peer and design-authority decisions.

## CHG-20261211-001

```yaml
id: "CHG-20261211-001"
date: "2026-12-11"
author: "Ingo Giebel"
category: "docs"
scope:
  - "M1.html"
breaking: false
```

Rebinds the draft M1 showcase to the corrected empirical freeze and updates its checksum inventory, clock definitions, and evidence limits. Acceptance is unchanged.

## CHG-20261208-001

```yaml
id: "CHG-20261208-001"
date: "2026-12-08"
author: "Ingo Giebel"
category: "docs"
scope:
  - "M1.html"
  - "M1/README.md"
  - "M1/CHANGELOG.md"
  - "README.md"
breaking: false
```

Authored the draft Milestone `M1` showcase (`M1.html`) bound to reviewed revision `0729fba052cdf57a59dfc8eb3b2c28071ea7b4dd`. All ten chapters are present: an eight-tile evidence grid, four theme-adaptive inline SVG figures (lifecycle position, dual point-in-time vintages and causal clocks, PRISMA-2020 funnel with the ten-pillar breakdown, and audit convergence), the full `15`-artifact checksum inventory, the `P01`–`P10` pillar and guardrail tables, and scrubbed validation transcripts. Initialized the `M1` asset directory (`M1/README.md`, `M1/CHANGELOG.md`) and registered both entries in `README.md` (`0.3.0`).

## CHG-20261207-001

```yaml
id: "CHG-20261207-001"
date: "2026-12-07"
author: "Ingo Giebel"
category: "docs"
scope:
  - "M0.html"
  - "acceptance.json"
  - "README.md"
breaking: false
```

Recorded design-authority (`Ingo Giebel`) acceptance of Milestone `M0` at reviewed revision `a918d7fa04c4992e9c1f6f33ec37598ba6c134e8` in `acceptance.json`, promoted `M0.html` to `status: "accepted"`, and registered `acceptance.json` in `README.md` (`0.2.0`).

## CHG-20261206-002

```yaml
id: "CHG-20261206-002"
date: "2026-12-06"
author: "Ingo Giebel"
category: "docs"
scope:
  - "M0.html"
breaking: false
```

Bound `M0.html` generated header and reviewed-commit attestation to verified `M0` revision `a918d7fa04c4992e9c1f6f33ec37598ba6c134e8`.

## CHG-20261206-001

```yaml
id: "CHG-20261206-001"
date: "2026-12-06"
author: "Ingo Giebel"
category: "docs"
scope:
  - "M0.html"
  - "README.md"
breaking: false
```

Initialize the milestone showcase directory and populate the comprehensive `M0` draft showcase (`M0.html`) with lifecycle roadmap figures, coupled six-stage architecture diagrams, review convergence evidence, and scrubbed validation transcripts.
