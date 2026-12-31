---
title: "PoW Security Models changelog"
document_type: "changelog"
status: "current"
version: "0.129.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-31"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models changelog

This changelog records intentional changes to the root of PoW Security Models and their consequences.

## CHG-20261231-005

```yaml
id: "CHG-20261231-005"
date: "2026-12-31"
author: "Ingo Giebel"
category: "docs"
scope:
  - "README.md"
  - "VISION.html"
  - "docs"
breaking: false
```

Records design-authority acceptance of Milestone `M6` at `48d39ad62578e9572866bf74a543e6d19fc1ca07` and starts Milestone `M7` in [README](README.md) (`0.23.0`) and [VISION.html](VISION.html). The planned arXiv submission is dropped from the scope of `M6`, because the design authority considers the Zenodo preprint sufficient.

## CHG-20261231-004

```yaml
id: "CHG-20261231-004"
date: "2026-12-31"
author: "Ingo Giebel"
category: "docs"
scope:
  - "README.md"
  - "VISION.html"
  - "open-items"
breaking: false
```

Records the Zenodo preprint of edition `2.2.0`, `DOI: 10.5281/zenodo.25836458`, in [README](README.md) (`0.22.1`, now with the badge of the current study) and [VISION.html](VISION.html), and closes [OI-20261223-01-post-v2-1-0-release-seal-gate-and-showcase-followups](open-items/OI-20261223-01-post-v2-1-0-release-seal-gate-and-showcase-followups.md) (`5/5`).

## CHG-20261231-003

```yaml
id: "CHG-20261231-003"
date: "2026-12-31"
author: "Ingo Giebel"
category: "release"
scope:
  - "README.md"
  - "VISION.html"
  - "docs"
  - "paper/README.md"
  - "programs/python"
breaking: false
```

Release `v2.2.0` (Milestone `M5` accepted and released on `2026-12-31`): records formal design-authority acceptance of Milestone `M5` bound to mutation-qualified revision `9711c2a7a7263387f2c4c9b06248c9273ade3590` in [acceptance.json](docs/showcase/acceptance.json) atop peer-approved candidate `1db5f42ee0ca2450296844fbf4b97cc95dbf05bd`, promotes [M5.html](docs/showcase/M5.html) to `accepted` (`SHW-006`), updates [README](README.md) (`0.22.0`), [VISION.html](VISION.html), [MILESTONES](docs/MILESTONES.md) (`0.17.0`), [PROJECT-STATUS](docs/PROJECT-STATUS.md) (`0.124.0`), [showcase README](docs/showcase/README.md) (`0.11.0`), and [paper README](paper/README.md) (`0.22.1`) without rebuilding `paper/paper.pdf`, and activates Milestone `M6` (*Standalone preprint archival deposit and submission*).

## CHG-20261231-002

```yaml
id: "CHG-20261231-002"
date: "2026-12-31"
author: "Ingo Giebel"
category: "docs"
scope:
  - "open-items/OI-20261231-01-guard-finished-year-live-feeds-against-stale-truncation.md"
breaking: false
```

Files [OI-20261231-01-guard-finished-year-live-feeds-against-stale-truncation](open-items/OI-20261231-01-guard-finished-year-live-feeds-against-stale-truncation.md) (`P3`, `triaged`, `0/2` actions) to enforce `small=1.0` on completed prior-year Treasury and reverse-repurchase feed mirrors in `research/strategy-live/fetch_live.py` at the next `research/provenance.csv` update without altering `2.2.0` research seals.

## CHG-20261231-001

```yaml
id: "CHG-20261231-001"
date: "2026-12-31"
author: "Ingo Giebel"
category: "release"
scope:
  - "README.md"
  - "VISION.html"
breaking: false
```

Names the `2.2.0` release candidate on the public pages, not tagged and not accepted as of the edition date. The paper row of `README.md` and the status section of `VISION.html` name it.

## CHG-20261230-004

```yaml
id: "CHG-20261230-004"
date: "2026-12-30"
author: "Ingo Giebel"
category: "docs"
scope:
  - "README.md"
  - "CHANGELOG.md"
breaking: false
```

Links the draft [M5 showcase](docs/showcase/M5.html) separately from the five accepted showcases and describes the verification guide without internal numbering.

## CHG-20261230-003

```yaml
id: "CHG-20261230-003"
date: "2026-12-30"
author: "Ingo Giebel"
category: "docs"
scope:
  - "CONTRIBUTING.md"
  - "LICENSE.md"
  - "NOTICE"
  - "NOTICE.md"
  - "README.md"
breaking: false
```

States the two licenses of the project everywhere the root documents name one: software, configuration, and schemas are `MIT`, the manuscript and the project-authored figures under `paper/` are `CC-BY-4.0`, and vendored third-party material keeps its own licenses. `CONTRIBUTING.md` (`0.1.1`) no longer names the Apache License 2.0. `LICENSE.md`, `NOTICE`, and `NOTICE.md` (`0.1.1`) follow, and `LICENSE` is unchanged. `README.md` (`0.20.1`) describes these files accordingly, adds Cargo and the pinned Rust toolchain to the prerequisites of verification level 2, and replaces a fixed test count by the kind of checks that fail without the Git history.

## CHG-20261230-002

```yaml
id: "CHG-20261230-002"
date: "2026-12-30"
author: "Ingo Giebel"
category: "docs"
scope:
  - "README.md"
breaking: false
```

Adds section 3 "Check it yourself" to `README.md` (`0.20.0`) with three depths of verification, their commands, and what each one does not show.

## CHG-20261230-001

```yaml
id: "CHG-20261230-001"
date: "2026-12-30"
author: "Ingo Giebel"
category: "docs"
scope:
  - "VISION.html"
breaking: false
```

Updates both first-trade descriptions in `VISION.html` (`F-06` of `review-20261230-01`) to past tense reflecting that prospective trading began at the close of December 28, 2026.

## CHG-20261229-003

```yaml
id: "CHG-20261229-003"
date: "2026-12-29"
author: "Ingo Giebel"
category: "docs"
scope:
  - ".github/workflows/check.yml"
breaking: false
```

Adds the deep-lane plan test (`m34_backtest_properties.rs`, requiring the `v2.0.0` tag and `cargo-mutants`) as item `5` of the omitted-check header comment in `.github/workflows/check.yml`.

## CHG-20261229-002

```yaml
id: "CHG-20261229-002"
date: "2026-12-29"
author: "Ingo Giebel"
category: "docs"
scope:
  - "CHANGELOG.md"
breaking: false
```

Clarifies `CHG-20261228-003` (`4770f56..5402649`): that revision replaced `"out-of-sample head-to-head backtesting"` with `"head-to-head historical-replay backtesting"` in `PSM-REQ-003` of `BINDING-REQUIREMENTS.md` (`0.5.1`), added `fetch-tags: true` to `.github/workflows/check.yml`, updated `README.md` and `VISION.html`, and filed `reviews/review-20261228-01.md` and `reviews/review-20261228-01-action-plan.md`; it did not change any miner-evidence requirement.

## CHG-20261229-001

```yaml
id: "CHG-20261229-001"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - ".github/workflows/check.yml"
breaking: false
```

Pins ShellCheck `0.12.0` (`shellcheck-v0.12.0.linux.x86_64.tar.xz`) with SHA-256 verification alongside the other Linux x86-64 fast-lane tools in `.github/workflows/check.yml` and documents the four local/reference-platform checks omitted on the hosted runner beside the workflow steps.

## CHG-20261228-003

```yaml
id: "CHG-20261228-003"
date: "2026-12-28"
author: "Ingo Giebel"
category: "fix"
scope:
  - "README.md"
  - "VISION.html"
  - "BINDING-REQUIREMENTS.md"
  - ".github/workflows/check.yml"
  - "reviews"
breaking: false
```

Records the December 28 re-audit and action plan, clarifies the miner evidence requirement and the hosted Linux workflow, and aligns the public pages and root inventory with the `183`-page `2.2.0-alpha.1` working paper.

## CHG-20261228-002

```yaml
id: "CHG-20261228-002"
date: "2026-12-28"
author: "Ingo Giebel"
category: "fix"
scope:
  - "README.md"
  - "VISION.html"
breaking: false
```

Synchronizes both public pages with the final `181`-page working paper after adding Appendix W reproducibility Table 48 (`{#tbl-repro-rounds}`) and restoring single-page Title/Abstract/Figure 1/Keywords fit on Page 1.

## CHG-20261228-001

```yaml
id: "CHG-20261228-001"
date: "2026-12-28"
author: "Ingo Giebel"
category: "fix"
scope:
  - "README.md"
  - "VISION.html"
breaking: false
```

Aligns both public pages with the 180-page working paper, its 123 embedded figures and the 128-pair vector archive. Distinguishes the 340 Python scripts among 852 provenance files from the 338 main tests across 23 catalog stages.

## CHG-20261227-005

```yaml
id: "CHG-20261227-005"
date: "2026-12-27"
author: "Ingo Giebel"
category: "fix"
scope:
  - "BINDING-REQUIREMENTS.md"
  - "README.md"
  - "VISION.html"
  - "project-manifest.json"
breaking: false
```

Remediates the switched-off counterfactuals of the coupled simulation after review `20261227-01` (`F-01`, `F-04`, `F-05`, `F-06`, `F-37`, and `F-38` under `D-01`, `D-02`, and `D-09`). Amends `PSM-REQ-005` so that the named AI/HPC-pivot miners are illustrative cohort examples rather than a required ticker list (`BINDING-REQUIREMENTS.md` `0.5.0`), registers the negative scenario fixture `invalid-signaling-window-too-large.json` in `project-manifest.json`, and restates the headline collapse result in `README.md` and the ablation note in `VISION.html` from the regenerated attribution: relative to `v2.1.0` (`May 30, 2026`), full coupling still collapses mining `16–17` days earlier with both repairs, `20` days earlier with the fund-flow repair alone, and `6` days later with the miner tariff-band repair alone; with all five links switched off, mining power averages `6.2%` of its starting level at its lowest point and drops below half in `61` of `64` paths. The engine, test, figure, concept, configuration, and Round 14 changes are recorded in the changelogs of `programs/rust`, `programs/python`, `paper`, `paper/figures`, `concept`, `configuration`, and `research`.

## CHG-20261227-004

```yaml
id: "CHG-20261227-004"
date: "2026-12-27"
author: "Ingo Giebel"
category: "feature"
scope:
  - ".typos.toml"
  - "docs"
  - "literature"
  - "paper"
  - "programs/python"
  - "programs/rust"
breaking: false
```

Publishes the `2026-12-27` `178`-page manuscript edition of [paper](paper/README.md) (`0.18.0`, `paper.tex`, `paper.pdf`, `.zenodo.json`): fits the complete Title, Abstract, Figure 1, and `16` Keywords on Page 1; adds a clickable Monograph-Preprint Table of Contents across Pages 2–4 (`1,558` `/GoTo` links covering Sections 1–11, Appendices A–W, `References`, and `Index`); upgrades all `42` existing Field Guide plates and adds `14` new plates (`study-62-atlas`–`study-103-atlas` and `study-109-atlas`–`study-122-atlas` = `56` initial-versus-trained plates backed by `paper/figures/atlas-specs.json`, plus layer/neuron/connection detail on `study-32-designs` and `study-33-swingnets`); adds safe-Rust `Cycle 0` versus `Cycle 4` concrete architecture snapshot extraction (`powsec-core::coupled_nn*`, `powsec-cli coupled-nn`, `paper/figures/coupled-nn-snapshots.json`, `825/825` Rust tests) and Appendix F vector plates `study-107-coupled-nn1-architecture` and `study-108-coupled-nn2-architecture` (`126` governed vector figures total, `73/73` Python tests); adds the seven-family foundational neural-architecture synthesis (`@tbl-nn-lineage`), `21` verified BibTeX works (`155` entries, `153` cited), `811` accepted index marks, and `33` foundational prior-art records in [literature](literature/README.md) (`0.5.0`, `1,220` records total); and synchronizes [PROJECT-STATUS](docs/PROJECT-STATUS.md) (`0.121.0`).

## CHG-20261227-003

```yaml
id: "CHG-20261227-003"
date: "2026-12-27"
author: "Ingo Giebel"
category: "fix"
scope:
  - "docs"
  - "literature"
breaking: false
```

Remediates the two remaining protocol-specification abstract-provenance descriptions (`bip-0054-consensus-cleanup` and `bip-0110-reduced-data-softfork`) in [literature](literature/README.md) (`0.6.5`, `52` records total) and synchronizes [PROJECT-STATUS](docs/PROJECT-STATUS.md) (`0.120.1`).

## CHG-20261227-002

```yaml
id: "CHG-20261227-002"
date: "2026-12-27"
author: "Ingo Giebel"
category: "feature"
scope:
  - ".gitignore"
  - "docs"
  - "literature"
  - "paper"
  - "programs/python"
  - "research"
breaking: false
```

Adds dedicated top-level Appendix F (`#sec-app-coupled-nn`) on the Round 20 safe-Rust coupled cyclic dual-network experiment to [paper](paper/README.md) (`0.17.0`), accompanied by deterministic vector plates `study-104-coupled-mechanism`, `study-105-coupled-settling`, and `study-106-coupled-diagnostics` generated by `programs/python/figures_coupled_nn.py` (`test_figures_coupled_nn.py`), `12` Crossref/NeurIPS-verified primary references (`134` BibTeX entries, `132` cited), `3` new index entries, and the recompiled `159`-page `paper.pdf` (`110` governed vector figures total, `0` unresolved references); remediates `50` abstract-provenance labels in [literature](literature/README.md) (`0.6.4`), adds turnkey GitHub live-strategy reproduction (`research/strategy-live/reproduce_from_github.py`, `848` verified files in `research/provenance.csv`), and synchronizes [PROJECT-STATUS](docs/PROJECT-STATUS.md) (`0.120.0`).

## CHG-20261227-001

```yaml
id: "CHG-20261227-001"
date: "2026-12-27"
author: "Ingo Giebel"
category: "feature"
scope:
  - "README.md"
  - "VISION.html"
  - "configuration"
  - "docs"
  - "literature"
  - "paper"
  - "programs/rust"
  - "research"
  - "supplementary"
breaking: false
```

Integrates M5 literature artifact-edition fixes (`literature/`), Rounds 18, 19, and 20 in [research](research/README.md) (`0.15.0`: multi-horizon allocation and Wave-2 invariance/bootstrap/Round 17 audit controls, self-organizing networks with sealed amendments and post-hoc correction replay, and safe-Rust coupled cyclic dual-NN policies; `0/22` primary tests passed, `0/42` across Rounds 15–20; verified by independent second programs `recalc18.py`, `recalc19.py`, and `recalc20.py`, bringing `provenance.csv` to `847` files, `run.py` to `337` Python scripts / `324` steps / `32` verified unchanged plan seals, and `KNOWN-ISSUES.md` through entry `166`), safe-Rust coupled cyclic dual-NN workspace modules (`powsec-core` + `powsec-cli` `2.2.0-alpha.1`, `823/823` tests passing at `97.14%` line coverage), expands [supplementary](supplementary/README.md) (`0.2.0`) to `23` empirical stages (`S01`–`S23`) and `2,487` model rows (`25` of `338` main tests passed, `7.40%`, nine-sheet `model-outcomes-overview.xlsx`), adds the Rounds 18–20 synthesis and summary table (`@tbl-neural-rounds`) to the `148`-page [paper](paper/README.md) (`0.16.0`), and synchronizes [README](README.md) (`0.17.0`), [VISION.html](VISION.html), and [PROJECT-STATUS](docs/PROJECT-STATUS.md) (`0.119.0`).

## CHG-20261226-001

```yaml
id: "CHG-20261226-001"
date: "2026-12-26"
author: "Ingo Giebel"
category: "feature"
scope:
  - "README.md"
  - "VISION.html"
  - "docs"
  - "paper"
  - "research"
  - "supplementary"
breaking: false
```

Publishes Rounds 15, 16, and 17 in [research](research/README.md) (`0.14.0`: self-modifying learners, time-delay window networks with their retained shuffled-control failure, and Buy/Sell/Hold decision rules plus direct neural policies; `0/20` primary tests passed; verified by distinct-model standalone second programs `recalc15.py`–`recalc17.py`, bringing `provenance.csv` to `795` files, `run.py` to `317` executable scripts and `29` verified unchanged plan seals, and `KNOWN-ISSUES.md` through entry `158`), integrates the 21-page, 42-plate pure-vector neural field guide (`study-62-atlas`–`study-103-atlas`, `107` total vector figures) into the `147`-page [paper](paper/README.md) (`0.15.0`), expands [supplementary](supplementary/README.md) (`0.2.0`) to `20` empirical stages and `2,465` model rows (`25` of `316` main tests passed, nine-sheet `model-outcomes-overview.xlsx`), and synchronizes [README](README.md) (`0.16.0`), [VISION.html](VISION.html), and [PROJECT-STATUS](docs/PROJECT-STATUS.md) (`0.118.0`).

## CHG-20261225-011

```yaml
id: "CHG-20261225-011"
date: "2026-12-25"
author: "Ingo Giebel"
category: "feature"
scope:
  - ".gitattributes"
  - "README.md"
  - "VISION.html"
  - "docs"
  - "paper"
  - "project-manifest.json"
  - "research"
  - "supplementary"
breaking: false
```

Adds the content area [supplementary](supplementary/README.md) (`0.1.0`) to [project-manifest.json](project-manifest.json), `.gitattributes`, [VISION.html](VISION.html), and [README](README.md) (`0.15.0`): a deterministic eight-sheet Excel workbook ([model-outcomes-overview.xlsx](supplementary/model-outcomes-overview.xlsx)) with UTF-8 CSV and JSON copies cataloging all `2,445` tested and failed model rows across `17` empirical stages (`S01`–`S17`, through Round 14; `25` of `296` main tests [`8.45%`] met their plan rule), generated from the committed result files by [build_supplementary.py](supplementary/build_supplementary.py) (`--verify`). [paper](paper/README.md), [research](research/README.md), and [PROJECT-STATUS](docs/PROJECT-STATUS.md) refer to it.

## CHG-20261225-010

```yaml
id: "CHG-20261225-010"
date: "2026-12-25"
author: "Ingo Giebel"
category: "feature"
scope:
  - "README.md"
  - "docs"
  - "paper"
  - "programs/python"
  - "programs/rust"
  - "research"
breaking: false
```

Publishes Track `M5.2` (Round 14 coupled simulation realism repair: pre-cutoff-calibrated bidirectional proportional Spot ETF flows and exploratory continuous miner tariff-band curtailment across a `2 x 2` + `10,000`-path diagnostic `r2` ablation and an untouched December 7–24, 2026 post-`M3` holdout of `20,000` unconditional paths) and its independent standalone second-program recalculation (`recalc14.py`, `0.0` max discrepancy, `737` provenance files, `292` scripts, `26` plan hashes, nine findings in `KNOWN-ISSUES.md` entries `132`–`140`), hardens `StepConservationAudit.raw_flow_btc_scale` in `powsec-core` (`orchestrator.rs`) to an absolute-magnitude maximum across opposing signed flows, adds pure-vector plates 60 and 61 (`study-60-simrepair`, `study-61-holdout`), integrates subsection `#sec-simrepair` into the `124`-page manuscript (`paper/paper.pdf`), and updates `docs/PROJECT-STATUS.md`.

## CHG-20261225-009

```yaml
id: "CHG-20261225-009"
date: "2026-12-25"
author: "Ingo Giebel"
category: "feature"
scope:
  - "README.md"
  - "docs"
  - "paper"
  - "programs/python"
  - "research"
breaking: false
```

Publishes Track `M5.1` (Round 13 / Strategy test 9: 14 causal US exogenous interest-rate, yield-curve, credit-spread, and valuation signals across seven Round-12 neural architectures on 12 untouched single-country equity indices, Round-12 series, MSCI World, and 389 coins) and its independent second-program recalculation (`recalc13.py`) as a negative finding (`651` provenance files, `288` scripts, `383` raw inputs), adds pure-vector plates 58 and 59 (`study-58-macro`, `study-59-regimes`), integrates subsection `#sec-macro-shares` with three Crossref-verified citations (`122` BibTeX entries, `120` cited) into the `118`-page manuscript (`paper/paper.pdf`), and advances Track `M5.2` in `docs/PROJECT-STATUS.md`.

## CHG-20261225-008

```yaml
id: "CHG-20261225-008"
date: "2026-12-25"
author: "Ingo Giebel"
category: "feature"
scope:
  - "configuration"
  - "docs"
  - "open-items"
  - "programs/rust"
breaking: false
```

Opens the Milestone `M5` (`v2.2.0`) development workspace (`powsec-core` and `powsec-cli` `2.2.0-alpha.1`, `configuration/mutation-policy.json` `previous_release_tag: "v2.1.0"`, `target_release_tag: "v2.2.0"`), pins `programs/rust/powsec-cli/tests/release_seal_gate.rs` to the frozen `v2.1.0` manuscript and figure seals while verifying fresh numerical CSV/SVG replay invariance and the `backtest-manifest.json` prefix (`d93d43a90491`) printed in `paper/README.md`, and closes Actions 4 and 5 of `OI-20261223-01` (`4/5`).

## CHG-20261225-007

```yaml
id: "CHG-20261225-007"
date: "2026-12-25"
author: "Ingo Giebel"
category: "release"
scope:
  - "README.md"
  - "VISION.html"
  - "docs"
  - "open-items"
breaking: false
```

Release `v2.1.0` (Milestones `M3` and `M4` accepted and released on `2026-12-25`): records formal design-authority acceptance of `M3` and `M4` bound to reviewed revision `2071fa255fde02072ea629f71e33d463006f8831` in `docs/showcase/acceptance.json`, promotes `docs/showcase/M3.html` and `docs/showcase/M4.html` to `accepted` (`SHW-006`, closing Action 2 of `OI-20261223-01` at `2/5`), updates `README.md` (`0.12.0`), `VISION.html`, `docs/MILESTONES.md` (`0.13.0`), `docs/PROJECT-STATUS.md` (`0.113.0`), and `docs/showcase/README.md` (`0.9.0`), and activates Milestone `M5` (*Exogenous macro-credit structural networks and prospective live evaluation*) toward `v2.2.0` ahead of the December 28, 2026 first paper trade.

## CHG-20261225-006

```yaml
id: "CHG-20261225-006"
date: "2026-12-25"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs"
breaking: false
```

Corrects the printed February 17 fee-rate (`1.4562` sat/vB) and stored-data fee-share (`0.084108`) benchmark controls in `docs/showcase/M3.html` and the Round 12 common-shift drawdown sensitivity `p`-value attribution (`Holm p = 0.0024` on `1,699` common shifts, separate from the constant-share log-growth condition) plus Appendix A lesson wording in `docs/showcase/M4.html`, remaining bound to `2071fa255fde02072ea629f71e33d463006f8831`.

## CHG-20261225-005

```yaml
id: "CHG-20261225-005"
date: "2026-12-25"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs"
breaking: false
```

Updates the draft `M3` and `M4` showcases (Round 11 `0.48` vs. Round 12 transfer `0.53` AUC binding, Round 12 primary detection/protection comparators, `7/1/3` simple-benchmark controls, exact `$68,236.54` `r2` November 13 Bitcoin close, `15`-section Appendix A textbook topics, `146`-entry subject index, `117`/`119` reference count, recompiled `paper.pdf` byte count, `217`+`58` research-script launch breakdown, and ten-architecture taxonomy), rebinds both showcases to `2071fa255fde02072ea629f71e33d463006f8831`, and updates `docs/PROJECT-STATUS.md` (`0.112.0`).

## CHG-20261225-004

```yaml
id: "CHG-20261225-004"
date: "2026-12-25"
author: "Ingo Giebel"
category: "docs"
scope:
  - "README.md"
  - "VISION.html"
  - "data"
  - "docs"
  - "paper"
breaking: false
```

Updates canonical GitHub links to `github.com/ingo-giebel/powsec-models` and recompiles `paper/paper.tex` and `paper/paper.pdf`; aligns simple-benchmark control counts (`7/1/3`), Round 12 ten-architecture taxonomy and primary comparators, `15`-section Appendix A textbook (`A.1`–`A.15`), `146`-entry subject index (`680` marks), `117` cited (`119` BibTeX) references, and Milestone `M3` planned completion (`2026-12-27`) across `README.md`, `VISION.html`, `data/README.md`, `paper/`, `docs/MILESTONES.md`, and `docs/PROJECT-STATUS.md`.

## CHG-20261225-003

```yaml
id: "CHG-20261225-003"
date: "2026-12-25"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs"
breaking: false
```

Synchronizes the draft `M3` and `M4` showcases through Round 12 and the December 24, 2026 thirteen-strategy live-record receipt, rebinds both to candidate revision `747811c23d0b61eceeed4a294a81069d43e2f88e`, and updates `docs/PROJECT-STATUS.md` (`0.110.0`).

## CHG-20261225-002

```yaml
id: "CHG-20261225-002"
date: "2026-12-25"
author: "Ingo Giebel"
category: "docs"
scope:
  - "README.md"
  - "VISION.html"
  - "docs"
  - "research"
breaking: false
```

Synchronizes `README.md`, `VISION.html`, and `docs/PROJECT-STATUS.md` through Round 12, records the December 24, 2026 live-record decision and hash-chained receipt for all thirteen frozen trading strategies in `research/strategy-live/`, and adds the provisional `M5` (`v2.2.0`) through `M8` milestone roadmap in `docs/MILESTONES.md`.

## CHG-20261225-001

```yaml
id: "CHG-20261225-001"
date: "2026-12-25"
author: "Ingo Giebel"
category: "content"
scope:
  - "README.md"
  - "paper"
  - "programs/python"
  - "research"
breaking: false
```

The paper asks whether collapses of shares can be recognized, with ten kinds of neural networks and data since 1926. All are better than chance, none is clearly better than the latest swings, and at the top the alarms were silent. The textbook gets six new sections: a century of falls, how much to invest, networks that rebuild themselves, ten questions for every strategy, mistakes that cost money, and practical risks of coins. No published forecast changed.

## CHG-20261224-019

```yaml
id: "CHG-20261224-019"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - ".typos.toml"
  - "README.md"
  - "VISION.html"
  - "paper"
  - "programs/python"
  - "research"
breaking: false
```

The paper tests a rhythm-free price network for great falls (no better than chance on 483 coins), repeats the strategies with other coins including delisted Binance pairs (the lead disappears), and gets a short textbook in pictures, all terms from A to Z and an index. No published forecast changed.

## CHG-20261224-018

```yaml
id: "CHG-20261224-018"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "README.md"
  - "VISION.html"
  - "paper"
  - "programs/python"
  - "research"
breaking: false
```

The paper presents a joint model that leaves Bitcoin when either the leading model or market stress warns, tests other coins in the decision, other years and 98 other markets, and has a new outlook on better data and models. `trade_signal.py` uses the joint model. The live record of the strategies gets two more models before its first trade. No published forecast changed.

## CHG-20261224-017

```yaml
id: "CHG-20261224-017"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "research"
breaking: false
```

`research` corrects a statement on look-ahead in the leading model and adds two checks. No conclusion changes.

## CHG-20261224-016

```yaml
id: "CHG-20261224-016"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "README.md"
  - "VISION.html"
  - "paper"
  - "programs/python"
  - "research"
breaking: false
```

The paper has a new title and a new order: it starts with the decision to buy, sell or hold, presents the new models one by one, weighs each call by its information value, and treats the old models in one chapter. A new leading model joins the learned rhythm with a network trained on 98 markets; `trade_signal.py` uses it. No published forecast changed.

## CHG-20261224-015

```yaml
id: "CHG-20261224-015"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "paper"
  - "research"
breaking: false
```

Paper and `research` state from which close the daily calls of the strategies are scored, with a check of the alternative. No conclusion changes.

## CHG-20261224-014

```yaml
id: "CHG-20261224-014"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "README.md"
  - "VISION.html"
  - "paper"
  - "programs/python"
  - "research"
breaking: false
```

The paper now leads with the purpose of each question. It tests every daily call of the trading strategies against chance, compares them with crude rules, varies the numbers of the rule, gives reasons for the results and an outlook, and explains terms, networks and the use of the software in three new appendices. `trade_signal.py` turns the learned rhythm into an instruction. No published forecast changed.

## CHG-20261224-013

```yaml
id: "CHG-20261224-013"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "README.md"
  - "VISION.html"
  - "paper"
  - "programs/python"
  - "research"
breaking: false
```

Paper, `README.md` and `VISION.html` report what trading strategies based on forecasts would have earned, and why this proves no skill. `research` holds three strategy tests with an audit and a correction, an overview of every strategy, and the setup of a live record with play money. No published forecast changed.

## CHG-20261224-012

```yaml
id: "CHG-20261224-012"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "README.md"
  - "VISION.html"
  - "docs/showcase"
  - "paper"
  - "research"
breaking: false
```

Paper, `README.md`, `VISION.html` and M4 report a second series of tests: larger and other neural networks and their mixtures with statistical models, the value of a better forecast in money, and a follow-up on shorter memory. `research` holds plans, programs, results and failures. No published model or forecast changed.

## CHG-20261224-011

```yaml
id: "CHG-20261224-011"
date: "2026-12-24"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper"
  - "research"
breaking: false
```

The paper states how AI was used and what the author decided and answers for. Paper and `research/SOURCES.md` say where, when and how the data were obtained and where comparable data can be found. No test, model or forecast changed.

## CHG-20261224-010

```yaml
id: "CHG-20261224-010"
date: "2026-12-24"
author: "Ingo Giebel"
category: "fix"
scope:
  - "README.md"
  - "VISION.html"
  - "docs/showcase"
  - "forecasts"
  - "paper"
  - "programs"
  - "research"
breaking: false
```

Corrects statements after a review of the fourth round of forecast tests. The repository no longer says that the price cannot be predicted, but that no model we tried worked. `README.md` names the limits of the eight forecasts. The paper describes the 40 tests of economic data correctly, and its abstract is short enough for arXiv. No test, model or forecast changed.

## CHG-20261224-009

```yaml
id: "CHG-20261224-009"
date: "2026-12-24"
author: "Ingo Giebel"
category: "fix"
scope:
  - "README.md"
  - "VISION.html"
  - "docs/showcase"
  - "forecasts"
  - "paper"
  - "project-manifest.json"
breaking: false
```

Corrects the number of models that failed to predict the price. The fourth round of forecast tests had added four models with economic data for the price change and four for its direction, but the totals still said 15 and eight. They now say 19 and twelve. The paper and the forecast rules now also name the published programs and register of that round. No result, model or forecast changed.

## CHG-20261224-008

```yaml
id: "CHG-20261224-008"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - ".typos.toml"
  - "README.md"
  - "research"
breaking: false
```

Adds the fourth round of forecast tests, its follow-up on other coins, the later checks and the checks of the simulation to [research](research/README.md): plans, programs, results, failures and known weaknesses. The register now holds all planned tests up to December 24, 2026. No result, model or forecast changed.

## CHG-20261224-007

```yaml
id: "CHG-20261224-007"
date: "2026-12-24"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper"
breaking: false
```

Reports in the paper that a linear correction for typical days, the one lead of the fourth round of forecast tests, failed on five other coins. No model or forecast changed.

## CHG-20261224-006

```yaml
id: "CHG-20261224-006"
date: "2026-12-24"
author: "Ingo Giebel"
category: "docs"
scope:
  - "README.md"
  - "VISION.html"
  - "docs/showcase"
  - "forecasts"
  - "paper"
breaking: false
```

Reports a fourth round of forecast tests. Neural networks, further risk models and data on the world economy did not reliably beat our published models in 63 further tests. The paper has a new section and figure; `README.md`, `VISION.html`, the milestone page `M4.html` and the forecast rules say so in one sentence. No model or forecast changed.

## CHG-20261224-005

```yaml
id: "CHG-20261224-005"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - ".typos.toml"
  - "README.md"
  - "forecasts"
  - "project-manifest.json"
  - "research"
breaking: false
```

Publishes the plans, programs and results of the forecast tests up to December 23, 2026 as the content area [research](research/README.md), with a register of these tests, the known weaknesses and the hashes of all files. Raw data of third parties are not included. The spelling check skips the programs there, because they stay as they ran. No result, model or forecast changed.

## CHG-20261224-004

```yaml
id: "CHG-20261224-004"
date: "2026-12-24"
author: "Ingo Giebel"
category: "feature"
scope:
  - "forecasts"
  - "programs/python"
breaking: false
```

Adds trading volume and the daily span to the daily [forecasts](forecasts/README.md). The first eight forecasts are unchanged.

## CHG-20261224-003

```yaml
id: "CHG-20261224-003"
date: "2026-12-24"
author: "Ingo Giebel"
category: "docs"
scope:
  - "VISION.html"
breaking: false
```

States in `VISION.html` that the forecasts of price swings have shown no gain in percentage points since 2023 and that a plain 30-day average was better for seven days.

## CHG-20261224-002

```yaml
id: "CHG-20261224-002"
date: "2026-12-24"
author: "Ingo Giebel"
category: "docs"
scope:
  - "VISION.html"
breaking: false
```

`VISION.html` follows the paper in three more places: the observed stock returns did not help the simulation, the lowest block count of June 3 can arise by chance, and the losses of the mining stocks on December 4 are given in percent instead of log returns.

## CHG-20261224-001

```yaml
id: "CHG-20261224-001"
date: "2026-12-24"
author: "Ingo Giebel"
category: "docs"
scope:
  - "VISION.html"
  - "paper"
  - "docs/showcase"
breaking: false
```

Finds out what causes the simulated collapse of the coupled model. Additional runs, made after the test, switch off one kind of sale at a time: withdrawals from funds and forced sales by leveraged traders cause it together. `VISION.html`, the paper and the milestone pages say so. `VISION.html` also gives the full range of the five-session correlation between fund flows and price.

## CHG-20261223-018

```yaml
id: "CHG-20261223-018"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - "README.md"
  - "VISION.html"
breaking: false
```

States the main results at the top of the README. The vision adds the results on six other cryptocurrencies and the typical miss of the seven-day fee forecast, limits the statement on the longest horizon to price risk and fees, describes the paper as it is now, and aligns a table column.

## CHG-20261223-017

```yaml
id: "CHG-20261223-017"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "VISION.html"
breaking: false
```

Follows a referee report on the paper: the four further checks are named as checks on Bitcoin, the start and time of the daily forecasts are stated, and the rise in difficulty is traced to one adjustment on February 19, 2026.

## CHG-20261223-016

```yaml
id: "CHG-20261223-016"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "VISION.html"
  - "docs/showcase"
  - "forecasts"
  - "paper"
  - "programs/python"
breaking: false
```

Adds a third round of tests to the [paper](paper/README.md) and the [forecasts](forecasts/README.md): the direction of the price, the horizon of the forecasts, six other cryptocurrencies, trading volume and the daily span.

## CHG-20261223-015

```yaml
id: "CHG-20261223-015"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "configuration"
  - "data"
  - "docs/showcase"
  - "paper"
  - "programs/python"
  - "programs/rust"
  - "VISION.html"
  - "project-manifest.json"
breaking: false
```

Corrects the wrong Bitcoin price of November 13, 2026 in a separately identified revision of the evaluation data ([data](data/README.md), section 5), regenerates the backtest, the first forecast comparison and the figures, and updates every number that depends on it. The simulated paths and all conclusions are unchanged; simple rules still win ten of eleven comparisons.

## CHG-20261223-014

```yaml
id: "CHG-20261223-014"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "forecasts"
  - "programs/python"
  - "programs/shell"
breaking: false
```

Folds a code review of the [live forecasts](forecasts/README.md): the daily run is now independent of unfinished local work and stops on incomplete data. Models, forecasts and test results are unchanged.

## CHG-20261223-013

```yaml
id: "CHG-20261223-013"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "VISION.html"
  - "docs"
  - "forecasts"
  - "paper"
  - "programs/python"
breaking: false
```

Folds an independent read of the [paper](paper/README.md). States that four of the first five forecasts changed their swing model before they passed, that we tested the error of price forecasts and not the direction alone, and that no limit of one week was measured. Adds simple rules that look back one year to the [live forecasts](forecasts/README.md); against them, the forecast of a 4% move has had no advantage since 2023.

## CHG-20261223-012

```yaml
id: "CHG-20261223-012"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "VISION.html"
  - "docs"
  - "forecasts"
  - "paper"
  - "programs/python"
breaking: false
```

States that five of the eight forecasts missed the first criterion on 2025 and 2026 before they passed on 2016 to 2022. Corrects further statements about the tests in the [paper](paper/README.md), the [vision](VISION.html) and the [live forecasts](forecasts/README.md).

## CHG-20261223-011

```yaml
id: "CHG-20261223-011"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "VISION.html"
  - "docs"
  - "paper"
  - "programs/python"
breaking: false
```

The [vision](VISION.html), the page on the follow-up paper and the [paper](paper/README.md) now answer one question: what can be predicted about Bitcoin? They separate the February models, the coupled model and the forecast models.

## CHG-20261223-010

```yaml
id: "CHG-20261223-010"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "VISION.html"
breaking: false
```

Corrects the vision page after an independent read of the paper: shutdown thresholds are not operating costs, news shocks add sales without a seller's inventory, and the February conclusions are described as seen or consistent instead of confirmed.

## CHG-20261223-009

```yaml
id: "CHG-20261223-009"
date: "2026-12-23"
author: "Ingo Giebel"
category: "feature"
scope:
  - "forecasts"
  - "programs/python"
  - "programs/shell"
  - "project-manifest.json"
breaking: false
```

Starts live forecasts in the new content area [forecasts](forecasts/README.md). Five models for the size of price swings and the next difficulty passed a test on 2016 to 2022, years that had played no part in building them. A sixth candidate, which follows the price trend, failed.

## CHG-20261223-008

```yaml
id: "CHG-20261223-008"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - ".gitattributes"
  - ".typos.toml"
  - "VISION.html"
  - "docs/PROJECT-STATUS.md"
  - "docs/showcase"
  - "paper"
  - "programs/python"
breaking: false
```

Revises `M3` and `M4` after the design-authority review of December 23, 2026, which did not accept them. The [vision](VISION.html), the milestone pages and the [paper](paper/README.md) now open with purpose, results and meaning. The paper compares the coupled model with simple benchmarks, which had smaller errors in ten of eleven comparisons, and reports that the simulated collapse did not occur. A Python renderer adds twenty figures. The paper also compares standard forecasting models with simple rules and checks the February conclusions against the data. `.gitattributes` keeps the original bytes of the sealed CSV files, whose checksums the renderer verifies. The spelling check now also skips the prefixed hexadecimal identifiers in generated SVG files. Model code, settings and sealed results are unchanged.

## CHG-20261223-007

```yaml
id: "CHG-20261223-007"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/showcase/M4.html"
  - "docs/showcase/M4/README.md"
  - "docs/showcase/M4/CHANGELOG.md"
  - "docs/showcase/README.md"
  - "docs/PROJECT-STATUS.md"
  - "README.md"
breaking: false
```

Publishes the draft [M4 showcase](docs/showcase/M4.html) for the standalone follow-up manuscript, bound to reviewed revision `44a3598` and linked from the README and the showcase index, and corrects section 1.2 of [PROJECT-STATUS](docs/PROJECT-STATUS.md) (`0.107.0`), which still listed both second-round re-reviews as open although both returned `APPROVE` on 2026-12-23. The page stays a draft until the design authority accepts `M3` and `M4`; no reviewed artifact changes.

## CHG-20261223-006

```yaml
id: "CHG-20261223-006"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
  - "open-items/OI-20261223-01-post-v2-1-0-release-seal-gate-and-showcase-followups.md"
breaking: false
```

Closes the first action of [OI-20261223-01-post-v2-1-0-release-seal-gate-and-showcase-followups](open-items/OI-20261223-01-post-v2-1-0-release-seal-gate-and-showcase-followups.md) (`1/5` actions done, state `in-progress`): the mutation carry-forward audit now runs its killer-binding check on every scope and rejects a control commit with removed tests. [PROJECT-STATUS](docs/PROJECT-STATUS.md) moves to `0.106.0`; no reviewed artifact changes.

## CHG-20261223-005

```yaml
id: "CHG-20261223-005"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
  - "open-items/OI-20261223-01-post-v2-1-0-release-seal-gate-and-showcase-followups.md"
breaking: false
```

Records both approved independent exact-revision re-reviews of `M3` and `M4` at 44a3598cdeef8a159e702a8c96cb58ec8faaed3f and bundle 6ca80a715bca7d64a457f741eac3478bf41bf2c6 in [PROJECT-STATUS](docs/PROJECT-STATUS.md) (`0.105.0`), files the five nonblocking reviewer notes as [OI-20261223-01-post-v2-1-0-release-seal-gate-and-showcase-followups](open-items/OI-20261223-01-post-v2-1-0-release-seal-gate-and-showcase-followups.md), and moves the next step to design-authority acceptance; no reviewed artifact changes.

## CHG-20261223-004

```yaml
id: "CHG-20261223-004"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
  - "docs/showcase"
breaking: false
```

Rebinds the draft [M3 showcase](docs/showcase/M3.html) to candidate revision 44a3598cdeef8a159e702a8c96cb58ec8faaed3f and updates [PROJECT-STATUS](docs/PROJECT-STATUS.md) (`0.104.0`) with the `2.1.0` crate version, re-sealed report digests, the release-seal gate suite, and the reviewed mutation composition ahead of independent re-reviews.

## CHG-20261223-003

```yaml
id: "CHG-20261223-003"
date: "2026-12-23"
author: "Ingo Giebel"
category: "release"
scope:
  - "paper"
  - "programs/rust"
  - "programs/rust/powsec-cli/tests/release_seal_gate.rs"
breaking: false
```

Promotes the Rust workspace (`powsec-core` and `powsec-cli`) to `2.1.0` with zero production `.rs` source modifications (adding the `release_seal_gate` integration suite, which binds the crate version and the printed report seals to a fresh replay), re-seals the `M4` [paper](paper/README.md) (`0.6.0`) report digests (`f500c8f86637`, `5083e455cf1b`, `7b3ccdfee0bf`) and vector figures (`fig2`--`fig4`), clarifies `aarch64-apple-darwin` target-triple seal provenance and `4,645` final-tree plus `3,092` carried-forward mutation composition, aligns Figure 1 Panel A--D statistical descriptions and Table 3 `R10`/`R11` column-to-estimand semantics, and regenerates `paper.tex` and `paper.pdf`.

## CHG-20261223-002

```yaml
id: "CHG-20261223-002"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - "README.md"
  - "docs/PROJECT-STATUS.md"
  - "docs/showcase"
breaking: false
```

Links the draft [M3 showcase](docs/showcase/M3.html) bound to candidate revision `f2032933626de8c37db35c61d4194c1c424a4611` in [README](README.md) (`0.9.0`) and [PROJECT-STATUS](docs/PROJECT-STATUS.md) (`0.103.0`), recording complete `25/25`-scope `--changed-since v2.0.0` mutation qualification (`7,737/7,737` mutants, `0` missed, `0` timeouts) and `12/12` byte-identical fresh-clone `powsec-cli backtest` reproduction ahead of independent acceptance reviews.

## CHG-20261223-001

```yaml
id: "CHG-20261223-001"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - "paper"
breaking: false
```

Synchronizes final `M3` workspace verification and `25/25`-scope `--changed-since v2.0.0` mutation qualification totals (`784` passing test executions, `97.10%` line coverage across `70,373` lines, `92.28%` function coverage across `3,434` functions, and `7,737/7,737` resolved mutants: `7,063` caught, `674` unviable, `0` missed, `0` timeouts) in [paper](paper/README.md) and regenerates `paper.tex` and `paper.pdf`.

## CHG-20261222-010

```yaml
id: "CHG-20261222-010"
date: "2026-12-22"
author: "Ingo Giebel"
category: "docs"
scope:
  - "README.md"
  - "VISION.html"
  - "concept/CONCEPT.md"
  - "docs/PROJECT-STATUS.md"
  - "legacy/README.md"
  - "legacy/paper-v1/README.md"
  - "paper"
breaking: false
```

Unifies baseline version and DOI provenance (`Zenodo preprint v1.1.0`, `DOI: 10.5281/zenodo.18675186`, preprint Concept `DOI: 10.5281/zenodo.18675185`; `software v1.1.0`, `DOI: 10.5281/zenodo.18673975`; frozen repository tag `v1.2.0`, `dc836b1`) and frozen `2026-12-06` empirical summary figures across [README](README.md) (`0.8.0`), [VISION.html](VISION.html), [CONCEPT](concept/CONCEPT.md) (`0.6.7`), [legacy](legacy/README.md) (`0.3.0`, documenting byte-frozen [PROVENANCE](legacy/PROVENANCE.md) `0.2.0`), [paper-v1](legacy/paper-v1/README.md) (`0.2.0`), [paper](paper/README.md), and [PROJECT-STATUS](docs/PROJECT-STATUS.md) (`0.92.0`).

## CHG-20261222-009

```yaml
id: "CHG-20261222-009"
date: "2026-12-22"
author: "Ingo Giebel"
category: "test"
scope:
  - "docs/PROJECT-STATUS.md"
  - "paper"
  - "programs/rust/powsec-core"
breaking: false
```

Extracts and unit-tests `powsec-core::early_warning` provenance-pin, daily-span, Pillar 1/2 mining-metric, and Pillar 3 ETF/CME/treasury cascade boundaries across all `102` catalogued surviving mutants (`723` passing Rust test executions [`676` unit/integration tests + `47` doctests], `96.79%` line coverage across `67,778` lines), synchronizes verification totals and regenerates `paper.tex` and `paper.pdf` in [paper](paper/README.md), and updates [PROJECT-STATUS](docs/PROJECT-STATUS.md) (`0.90.0`).

## CHG-20261222-008

```yaml
id: "CHG-20261222-008"
date: "2026-12-22"
author: "Ingo Giebel"
category: "test"
scope:
  - "docs/PROJECT-STATUS.md"
  - "programs/rust/powsec-cli"
  - "programs/rust/powsec-core"
breaking: false
```

Extracts and unit-tests Table 3 scorecard release-window, provenance-pin, evaluation-clock, curve-support, and row-summary helpers across all `71` remaining `powsec-core::scorecard` mutation boundaries, adds `50` unit tests across `early_warning`, `hindcast`, `backtest`, `backtest_policy`, `backtest_svg`, and `powsec-cli` (`710` passing Rust test executions [`663` unit/integration tests + `47` doctests], `96.69%` line coverage across `67,049` lines), and updates [PROJECT-STATUS](docs/PROJECT-STATUS.md) (`0.89.0`).

## CHG-20261222-007

```yaml
id: "CHG-20261222-007"
date: "2026-12-22"
author: "Ingo Giebel"
category: "test"
scope:
  - "docs/PROJECT-STATUS.md"
  - "programs/rust/powsec-cli"
  - "programs/rust/powsec-core"
breaking: false
```

Hardens Table 3 scorecard extended-float interval bounds, Clopper–Pearson endpoint tolerances, stationary block-bootstrap mean confidence intervals, entity-share perturbation scaling, CFTC squared-residual HAC inference, and canonical report-digest helpers in `powsec-core::scorecard`, adds `21` unit tests across `hindcast`, `early_warning`, `backtest_policy`, and `backtest` (`653` passing Rust test executions [`606` unit/integration tests + `47` doctests], `96.18%` line coverage across `65,145` lines), and updates [PROJECT-STATUS](docs/PROJECT-STATUS.md) (`0.88.0`).

## CHG-20261222-006

```yaml
id: "CHG-20261222-006"
date: "2026-12-22"
author: "Ingo Giebel"
category: "test"
scope:
  - "docs/PROJECT-STATUS.md"
  - "programs/rust/powsec-cli"
  - "programs/rust/powsec-core"
breaking: false
```

Hardens Stage 0 domain hashing, state commits, unbiased substep bucket rejection sampling, and Knuth compensated Gaussian bridge means in `powsec-core::stage0` (`746`-mutant scan remediated and `49/49` delta verified at `0` missed), adds `19` integration boundary tests across `scorecard`, `hindcast`, `early_warning`, and `powsec-cli` (`631` passing Rust test executions [`584` unit/integration tests + `47` doctests], `96.04%` line coverage across `63,926` lines; `21/25` `--changed-since v2.0.0` mutation scopes scanned and verified/delta-verified at `0` missed), and updates [PROJECT-STATUS](docs/PROJECT-STATUS.md) (`0.87.0`).

## CHG-20261222-005

```yaml
id: "CHG-20261222-005"
date: "2026-12-22"
author: "Ingo Giebel"
category: "test"
scope:
  - "docs/PROJECT-STATUS.md"
  - "programs/rust/powsec-cli"
  - "programs/rust/powsec-core"
breaking: false
```

Hardens consensus replay boundary and manifest-pin verification in `powsec-core::consensus`, adds `19` integration boundary tests across `scorecard`, `hindcast`, `early_warning`, and `powsec-cli` (`611` passing Rust test executions [`564` unit/integration tests + `47` doctests], `95.85%` line coverage across `63,849` lines; `17/25` `--changed-since v2.0.0` mutation scopes sealed at `0` missed including `ablation` `364/364`, plus `legacy-matching`, `dataset`, and `consensus` delta-verified at `0` missed), and updates [PROJECT-STATUS](docs/PROJECT-STATUS.md) (`0.86.0`).

## CHG-20261222-004

```yaml
id: "CHG-20261222-004"
date: "2026-12-22"
author: "Ingo Giebel"
category: "test"
scope:
  - "docs/PROJECT-STATUS.md"
  - "programs/rust/powsec-cli"
  - "programs/rust/powsec-core"
breaking: false
```

Hardens `legacy_matching`, `ablation`, `dataset`, `early_warning`, `hindcast`, `scorecard`, `stage0`, and `powsec-cli` backtest boundary tests and simplifies redundant pool-share and micro-contract invariance checks in `powsec-core::dataset` (`591` passing Rust test executions [`544` unit/integration tests + `47` doctests], `95.85%` line coverage across `63,771` lines; `17/25` `--changed-since v2.0.0` mutation scopes verified with `0` missed and `0` timeouts and `ablation`/`dataset` remediated), and updates [PROJECT-STATUS](docs/PROJECT-STATUS.md) (`0.85.0`).

## CHG-20261222-003

```yaml
id: "CHG-20261222-003"
date: "2026-12-22"
author: "Ingo Giebel"
category: "docs"
scope:
  - "README.md"
  - "docs"
  - "programs/rust"
  - "paper"
breaking: false
```

Distinguishes the released `v2.0.0` engine from the `M3` backtest and parallel `M4` draft targeting `v2.1.0`. Updates the review gates, tool inventory, manuscript, and reproduction instructions.

## CHG-20261222-002

```yaml
id: "CHG-20261222-002"
date: "2026-12-22"
author: "Ingo Giebel"
category: "test"
scope:
  - "docs/PROJECT-STATUS.md"
  - "programs/rust/powsec-core"
breaking: false
```

Adds daily empirical series boundary, DST/EST session-close, nullable causal-timestamp, and substep-scaled Stage 0 posterior-truncation tests and simplifies an algebraically redundant same-date close-vs.-midnight release comparison in `powsec-core::dataset_series` (`481` passing Rust test executions, `93.31%` line coverage across `59,261` lines; `16/25` `--changed-since v2.0.0` mutation scopes verified with `0` missed and `0` timeouts across `inference`, `scoring`, `orchestrator`, `engines`, `legacy-v1`, `dataset-series`, `alignment`, `cadence`, `sha256`, `scenario`, and `6` zero-mutant foundation scopes), and updates [PROJECT-STATUS](docs/PROJECT-STATUS.md) (`0.84.0`).

## CHG-20261222-001

```yaml
id: "CHG-20261222-001"
date: "2026-12-22"
author: "Ingo Giebel"
category: "fix"
scope:
  - "docs/PROJECT-STATUS.md"
  - "programs/rust"
  - "programs/shell/check-deep.sh"
breaking: false
```

Hardens Gate `M3.4` mutation-qualification liveness, diagnostic coverage, and empty-catalog handling across [programs](programs/README.md): bounds uniform rejection sampling, rank tie grouping, compact-target exponent shifts, multi-word carry/borrow scans, probability-bracket bisections, and Unicode canonical mark runs via IEEE-754 and machine-word architectural constants (`PSM-REQ-002`); adds boundary and variant-distinct diagnostic tests across `inference`, `scoring`, `orchestrator`, `engine1`, `engine4`, `legacy_v1`, and `powsec-cli` (`475` passing Rust test executions, `93.28%` line coverage across `59,121` lines); and accepts whitespace-empty `cargo mutants --list --json` catalogs for zero-function module diffs in `programs/shell/check-deep.sh`.

## CHG-20261221-009

```yaml
id: "CHG-20261221-009"
date: "2026-12-21"
author: "Ingo Giebel"
category: "feature"
scope:
  - "configuration/mutation-policy.json"
  - "docs/PROJECT-STATUS.md"
  - "paper"
  - "programs/rust"
breaking: false
```

Delivers the Milestone `M3` Gate `M3.4` property-based invariant suite (`programs/rust/powsec-core/tests/m34_backtest_properties.rs`, cross-thread `powsec-cli backtest` 12-file SHA-256 inventory parity, `ScenarioConfig::canonical_effective_config_sha256` serialization unit coverage, `Sha256Stream::update` branch normalization, and concretely affected test-target routing in `configuration/mutation-policy.json`) together with the complete standalone Milestone `M4` `v2.1.0` follow-up research manuscript and vector figure suite in [paper](paper/README.md) (`paper.qmd`, `paper.tex`, `28`-page `paper.pdf`, [figures](paper/figures/README.md) `fig1`–`fig4.{svg,pdf}`, and `.zenodo.json` citing `v1.2.0` `DOI: 10.5281/zenodo.18675186` as the frozen ex-ante baseline).

## CHG-20261221-008

```yaml
id: "CHG-20261221-008"
date: "2026-12-21"
author: "Ingo Giebel"
category: "feature"
scope:
  - "configuration"
  - "docs/PROJECT-STATUS.md"
  - "programs/rust/powsec-cli"
  - "project-manifest.json"
breaking: false
```

Delivers the Milestone `M3` Gate `M3.4` `powsec-cli backtest` command, policy schema, and deterministic vector SVG rendering suite ([backtest-policy.schema.json](configuration/backtest-policy.schema.json), [backtest-policy.json](configuration/backtest-policy.json), `3` `ENG-036` polarity fixtures, and `programs/rust/powsec-cli/src/{backtest,backtest_policy,backtest_svg}.rs` registered in `mutation-policy.json` across `34` production Rust source files), emitting SHA-256-sealed JSON and CSV scorecards (`table3-scorecard.{json,csv}`, `regime2-hindcast-daily.{json,csv}`, `engine-ablation-shapley.{json,csv}`, `early-warning-indicators.{json,csv}`, `backtest-manifest.json`) and four deterministic Okabe-Ito vector comparison figures (`fig1`–`fig4.svg`) via single-install atomic directory publication (`PSM-REQ-002`, `PSM-REQ-008`).

## CHG-20261221-007

```yaml
id: "CHG-20261221-007"
date: "2026-12-21"
author: "Ingo Giebel"
category: "feature"
scope:
  - "configuration"
  - "docs"
  - "paper"
  - "programs/shell"
  - "project-manifest.json"
breaking: false
```

Delivers the Milestone `M3` Gate `M3.4` change-scoped and affected-test `cargo-mutants` qualification contract ([mutation-policy.schema.json](configuration/mutation-policy.schema.json), [mutation-policy.json](configuration/mutation-policy.json), `3` `ENG-036` polarity fixtures across `25` disjoint Rust module scopes covering all `31` production `.rs` files, and upgraded [check-deep.sh](programs/shell/check-deep.sh) supporting `--plan`, `--changed-since`, `--scope`, `cargo-nextest` fail-fast target routing, catalog multiset bijection checks, and `--workspace` major-release sweeps under `PSM-REQ-002` and `TST-028`) and initializes the standalone Milestone `M4` `v2.1.0` follow-up research manuscript package under [paper](paper/README.md) (`paper.qmd`, `paper.tex`, `20`-page `paper.pdf`, `55` primary-source-verified BibTeX citations in `references.bib` anchoring the frozen February 17, 2026 `v1.2.0` baseline `DOI: 10.5281/zenodo.18675186`, and standalone follow-up deposit metadata `.zenodo.json`).

## CHG-20261221-006

```yaml
id: "CHG-20261221-006"
date: "2026-12-21"
author: "Ingo Giebel"
category: "feature"
scope:
  - "docs/PROJECT-STATUS.md"
  - "programs/rust/powsec-core"
breaking: false
```

Completes Milestone `M3` Gate `M3.3` (Slice `3b`) by adding the operational early-warning indicator validation harness (`powsec_core::early_warning`: `evaluate_early_warning_indicators`, `EarlyWarningPolicy`, and private-sealed `EarlyWarningReport`) across hashprice breakeven compression, `2016`-block consensus epoch dilation and transient majority-attack throughput-barrier windows, Spot ETF negative-momentum redemptions, CME futures basis hurdle compression and weekly CFTC COT unwinds, corporate-treasury `mNAV` / `LTV` / index-exclusion and SEC Form `8-K` sale windows, and multi-pillar co-movement (`CONCEPT.md` §§2.3, 2.5, 2.7, 4.1–4.2; `PSM-REQ-002`, `PSM-REQ-004`, `PSM-REQ-005`, `PSM-REQ-007`, `PSM-REQ-008`), verified across `436/436` passing workspace tests (`93.86%` line coverage across `49,661` lines; `early_warning.rs` at `90.94%` across `5,100` lines).

## CHG-20261221-005

```yaml
id: "CHG-20261221-005"
date: "2026-12-21"
author: "Ingo Giebel"
category: "feature"
scope:
  - "docs/PROJECT-STATUS.md"
  - "programs/rust/powsec-core"
breaking: false
```

Delivers Milestone `M3` Gate `M3.3` Slice `3a` by adding the matched-stream leave-one-out, pairwise leave-two-out, and exact 5-player Shapley / Grabisch-Roubens interaction ablation runner (`powsec_core::ablation`) across Engines 1–5 (`CONCEPT.md` §4.1 Regime 3, `PSM-REQ-002`, `PSM-REQ-008`), with runtime `f64::to_bits()` Stage 0 pathwise-identity enforcement, bit-identical `ALL_ENABLED` baseline delegation, 11-identity BTC/OTC/USD conservation verification across all 32 coalition masks, shared Regime 2 preflight guards, `Layout::array` workspace budgeting, rescaled Shewchuk-expansion means and paired CRN standard errors, and thread-count-invariant streaming `Sha256Stream` report seals (`418/418` workspace tests passing).

## CHG-20261221-004

```yaml
id: "CHG-20261221-004"
date: "2026-12-21"
author: "Ingo Giebel"
category: "feature"
scope:
  - "docs/PROJECT-STATUS.md"
  - "programs/rust/powsec-core"
breaking: false
```

Completes Milestone `M3` Gate `M3.2` by adding the unified 12-row `CONCEPT.md` Table 3 out-of-sample backtest scorecard evaluator (`powsec_core::scorecard`: `evaluate_table3_scorecard`, `Table3ScorecardPolicy`, `Table3ScorecardReport`, `canonical_report_digest`, and outward-rounded two-sided certified `clopper_pearson_binomial_ci`), `O(1)`-workspace streaming FIPS 180-4 SHA-256 hashing (`powsec_core::sha256::Sha256Stream`, eliminating report-sized heap serialization buffers during producer sealing and scorecard digesting), and cryptographic producer-report seals plus shared boundary/policy binding (`powsec_core::hindcast::verify_regime2_producer_binding`) under `CONCEPT.md` §§4.1–4.2, `PSM-REQ-002`, and `PSM-REQ-008`. Enforces zero synthetic daily interpolation of coarse SEC/CFTC disclosures, zero calendar scoring of static `v1.2.0` grids, bidirectional `(entity_id, cik)` corporate sale-window verification, `Layout::array::<f64>`-validated seeded stationary circular block-bootstrap confidence intervals on Rows 5 and 11, and exact single-normalization Engine 3 baseline parity, verified across `392/392` workspace tests (`94.52%` line coverage across `40,749` lines) with thread-count-invariant scorecard digests on `ex-ante-bitcoin-20260217.json` against `data/empirical-m3-eval-20261206-manifest.json`.

## CHG-20261221-003

```yaml
id: "CHG-20261221-003"
date: "2026-12-21"
author: "Ingo Giebel"
category: "feature"
scope:
  - "docs/PROJECT-STATUS.md"
  - "programs/rust/powsec-core"
breaking: false
```

Adds the deterministic parallel `M3` Regime 2 conditioned coupled hindcast runner (`powsec_core::hindcast`), multi-substep exact Gaussian bridge and Shewchuk residual-expansion Stage 0 window conditioning plus closed-equity unconditional BTC steps (`powsec_core::stage0`), shared 11-identity conservation step hooks (`powsec_core::orchestrator`), and sealed canonical effective scenario digests (`powsec_core::scenario::ScenarioConfig::canonical_effective_config_sha256`) under `CONCEPT.md` §§4.1–4.2, `PSM-REQ-002`, and `PSM-REQ-008`. Verified across `373/373` workspace tests (`96.76%` line coverage across `34,188` lines) including live `292`-day (`7,008`-step) `ex-ante-bitcoin-20260217.json` conditioned execution against `data/empirical-m3-eval-20261206-manifest.json` with bit-for-bit `f64::to_bits()` parity across dedicated (`1`, `2`) and ambient (`0`) Rayon thread pools and allocation-free workspace preflight guards.

## CHG-20261221-002

```yaml
id: "CHG-20261221-002"
date: "2026-12-21"
author: "Ingo Giebel"
category: "feature"
scope:
  - "docs/PROJECT-STATUS.md"
  - "programs/rust/powsec-core"
breaking: false
```

Adds `powsec_core::legacy_matching` (`PriceBinGridPolicy`, `PriceBinGrid`, `bin_conditional_means`, `bin_legacy_stress_test_curves`, `compare_binned_conditional_curves`, `match_legacy_miners_to_released_filings`, `match_hashrate_concentration_scenarios`, and `match_institutional_exit_cascade_months`) to match immutable `v1.2.0` (`legacy_v1`) stress-curve bins and scenario rows prior to Spearman rank-agreement and conditional-curve RMSE scoring (`CONCEPT.md` §§4.1–4.2 Table 3 Rows 9–12, `PSM-REQ-002`). Zero hard-coded tuning literals, zero interpolation of unvisited bins or undisclosed SEC XBRL `EH/s`, zero calendar scoring of undated legacy grids, and `libm::sqrt` rescaled RMSE are enforced and verified against `data/empirical-m3-eval-20261206-manifest.json` (Row 9 model-vs-empirical orientation, Row 10 observed `2026-09-30` mark bin 12, Row 11 constant smoke plus nonconstant reversed-key check, and Row 12 `0..=8` complete 30-day Table 5 ETF-only empirical fixture measuring negative-day net ETF outflow magnitude vs signed net outflow with the trailing `22`-day remainder separated and a separate synthetic `0..=9` month-9 `FBTC` exit check, distinct from the full `v2.0` ETF-plus-basis hindcast; `342/342` workspace tests passing).

## CHG-20261221-001

```yaml
id: "CHG-20261221-001"
date: "2026-12-21"
author: "Ingo Giebel"
category: "feature"
scope:
  - "docs/PROJECT-STATUS.md"
  - "programs/rust/powsec-core"
breaking: false
```

Adds manifest-verified daily evaluation series loaders for Tables 1, 2, 3, 4, and 6 (`powsec_core::dataset_series`) with direct `ReleasedObservation` projections, aligns Table 4 `template_protocol` validation with the schema's hyphenated `"stratum-v2-jd"` enum value, and verifies exact row counts and schema/clock invariants across both frozen manifests (`2026-02-17` and `2026-12-06`), with 100% 9-ticker US equity session-calendar parity across Tables 2, 3, 5, and 6 verified over the `292`-day `2026-02-18`–`2026-12-06` out-of-sample evaluation window (preserving the `265` historical pre-relisting `CORZ` closed rows from `2023-01-03` through `2024-01-23`).

## CHG-20261220-002

```yaml
id: "CHG-20261220-002"
date: "2026-12-20"
author: "Ingo Giebel"
category: "feature"
scope:
  - "docs/PROJECT-STATUS.md"
  - "programs/rust/powsec-core"
breaking: false
```

Adds explicit calendar-cadence verification (`powsec_core::cadence`), per-observation loss and paired loss-difference evaluation (`powsec_core::scoring`), and cadence-gated Newey–West HAC and stationary block-bootstrap mean-loss standard-error entry points (`powsec_core::inference`), preventing silent gap compression across unarchived active market sessions or irregular filing intervals.

## CHG-20261220-001

```yaml
id: "CHG-20261220-001"
date: "2026-12-20"
author: "Ingo Giebel"
category: "feature"
scope:
  - "project-manifest.json"
  - "data"
  - "docs/PROJECT-STATUS.md"
  - "programs/rust/powsec-core"
breaking: false
```

Registers the supplemental Milestone `M3` dated CFTC Commitments of Traders (`133741` + `133742`) release-evidence schema, point-in-time vintage manifests, and `ENG-036` polarity fixtures in `project-manifest.json`, and adds native CFTC release-gated and Table 5 ETF/CME loaders with bit-exact settlement-session reconciliation while preserving all `15` frozen `M1` artifacts unchanged.

## CHG-20261217-007

```yaml
id: "CHG-20261217-007"
date: "2026-12-17"
author: "Ingo Giebel"
category: "feature"
scope:
  - "docs/PROJECT-STATUS.md"
  - "programs/rust/powsec-core"
breaking: false
```

Adds release-gated pairing at exact disclosure granularity for the M3 backtest.

## CHG-20261217-006

```yaml
id: "CHG-20261217-006"
date: "2026-12-17"
author: "Ingo Giebel"
category: "feature"
scope:
  - "docs/PROJECT-STATUS.md"
  - "programs/rust/powsec-core"
breaking: false
```

Adds a tie-aware Spearman score for matched curve bins or scenario rows.

## CHG-20261217-005

```yaml
id: "CHG-20261217-005"
date: "2026-12-17"
author: "Ingo Giebel"
category: "feature"
scope:
  - "docs/PROJECT-STATUS.md"
  - "programs/rust/powsec-core"
breaking: false
```

Adds dependence-aware standard errors for mean calendar losses; Table 3 alignment is not part of this change.

## CHG-20261217-004

```yaml
id: "CHG-20261217-004"
date: "2026-12-17"
author: "Ingo Giebel"
category: "feature"
scope:
  - "docs/PROJECT-STATUS.md"
  - "programs/rust"
breaking: false
```

Adds the paired-calendar scoring foundation for Gate `M3.2` and records the remaining Table 3 integration in the project status.

## CHG-20261217-003

```yaml
id: "CHG-20261217-003"
date: "2026-12-17"
author: "Ingo Giebel"
category: "feature"
scope:
  - "docs/PROJECT-STATUS.md"
  - "programs/rust"
breaking: false
```

Delivers the Milestone `M3` Gate `M3.2` historical consensus header and `BIP-110` deployment replay module (`powsec-core::consensus`, `PRIOR-ART-EVALUATION.md` §4 Guardrails 1 and 2, `CONCEPT.md` §4.2): implements exact `256`-bit `SetCompact`/`GetCompact` target arithmetic, `src/pow.cpp` `CalculateNextWorkRequired` / `PermittedDifficultyTransition` / `CheckProofOfWork`, shift-scaled `GetDifficulty`, independent `BIP-54` and `BIP-94` timewarp boundary diagnostics, the height-aligned `BIP-110` (`NO_TIMEOUT`) `DEFINED -> STARTED -> MUST_SIGNAL -> LOCKED_IN -> ACTIVE -> EXPIRED` state machine, and SHA-256-pinned manifest replay (`83/83` retargets and `4/4` `BIP-110` windows on `2026-02-17`; `104/104` retargets and `19/19` `BIP-110` windows on `2026-12-06`; `284/284` passing workspace tests, `97.78%` line coverage across `23,451` lines), and updates `docs/PROJECT-STATUS.md` (`0.65.0`).

## CHG-20261217-002

```yaml
id: "CHG-20261217-002"
date: "2026-12-17"
author: "Ingo Giebel"
category: "feature"
scope:
  - "concept/SCENARIO-CONTRACT.md"
  - "configuration/ex-ante-bitcoin-20260217.json"
  - "docs/PROJECT-STATUS.md"
  - "programs/rust"
  - "project-manifest.json"
breaking: false
```

Completes Milestone `M3` Gate `M3.1` by delivering the immutable SHA-256-verified `legacy/python-v1/output/*.csv` `v1.2.0` reader (`powsec-core::legacy_v1`, `legacy/PROVENANCE.md` Table 1 cross-authentication and 36-month exit-cascade conservation), the strict pre-cutoff (`<= 2026-02-17T23:59:59Z`) ex-ante calibration scenario configuration (`configuration/ex-ante-bitcoin-20260217.json`, registered in `project-manifest.json` `schema_fixtures`), and the pre-cutoff empirical calibration guard (`powsec-core::scenario::{verify_ex_ante_calibration_scenario, load_verified_ex_ante_scenario_file}`, `SCENARIO-CONTRACT.md` `0.5.4`), verified by `256/256` passing workspace tests (`97.72%` line coverage across `22,127` lines, `95.35%` function coverage), and updates `docs/PROJECT-STATUS.md` (`0.64.0`).

## CHG-20261217-001

```yaml
id: "CHG-20261217-001"
date: "2026-12-17"
author: "Ingo Giebel"
category: "feature"
scope:
  - "docs/PROJECT-STATUS.md"
  - "programs/rust"
breaking: false
```

Delivers the Milestone `M3` Gate `M3.1` Regime 2 conditioned Stage 0 adaptive conjugate Poisson-Gaussian jump-posterior driver in `powsec-core::stage0` (`ConditionedJumpPosterior`, `evaluate_conditioned_jump_posterior`, `advance_stage0_conditioned_step`, and `advance_stage0_conditioned_step_with_posterior`, `CONCEPT.md` §4.1), verified across both normative posterior truncation regression benchmarks, Bayesian tower-property marginal moment/covariance identities, and `proptest` invariants (`239/239` passing workspace tests, `97.64%` line coverage), and updates `docs/PROJECT-STATUS.md` (`0.63.0`).

## CHG-20261216-006

```yaml
id: "CHG-20261216-006"
date: "2026-12-16"
author: "Ingo Giebel"
category: "release"
scope:
  - "README.md"
  - "VISION.html"
  - "docs/MILESTONES.md"
  - "docs/PROJECT-STATUS.md"
  - "docs/showcase"
  - "programs/rust"
breaking: false
```

Release `v2.0.0` (Milestones `M1` and `M2` accepted and released on `2026-12-16`): records formal design-authority acceptance of Milestone `M2` bound to reviewed revision `668909e2b453d2eae5eb422bac3cb59566eb7771` (`docs/showcase/acceptance.json`, accepted `docs/showcase/M2.html`), promotes the safe-Rust simulation workspace (`powsec-core` and `powsec-cli`) to `2.0.0`, updates `README.md` (`0.6.0`), `VISION.html`, `docs/MILESTONES.md` (`0.9.0`), and `docs/PROJECT-STATUS.md` (`0.62.0`), and activates Milestone `M3` (*February-vs.-December 2026 ex-post backtest and early-warning indicators*, Gates `M3.1`–`M3.4`) toward `v2.1.0`.

## CHG-20261216-005

```yaml
id: "CHG-20261216-005"
date: "2026-12-16"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records both exact-revision delta-3 architectural and mathematical/schema acceptance re-review `APPROVE` verdicts (`0` `P0`, `0` `P1`, `0` `P2`, `0` `P3` across both reviews) on Milestone `M2` candidate `668909e2b453d2eae5eb422bac3cb59566eb7771` and rebound draft showcase `f10ff00aa16c6f2363c09e574be905e3df1c4592` in `docs/PROJECT-STATUS.md` (`0.61.0`), clearing `M2` for design-authority acceptance.

## CHG-20261216-004

```yaml
id: "CHG-20261216-004"
date: "2026-12-16"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
  - "docs/showcase/M2.html"
breaking: false
```

Re-binds the draft Milestone `M2` showcase (`docs/showcase/M2.html`) to candidate revision `668909e2b453d2eae5eb422bac3cb59566eb7771` (tree `c25b8cf051184911adccd6a4b2199767cd01a5d6`): `229/229` tests, `97.51%` line coverage across `19,822` lines, `3,693/3,693` unique column-span-bound mutants across all `18/18` workspace modules (`3,542` caught, `151` unviable, `0` missed, `0` timeouts, `0` tool errors; `457` fresh across `powsec-core/src/scenario.rs` [`435` caught, `22` unviable] plus `3,236` carried from `17` SHA-256-identical modules [`3,107` caught, `129` unviable]); verifies `95/95` numeric tokens against the authoritative `powsec-cli` JSON receipts; and updates the Figure 1, Figure 4, and schema-fixture revision captions. Updates `docs/PROJECT-STATUS.md` (`0.60.0`).

## CHG-20261216-003

```yaml
id: "CHG-20261216-003"
date: "2026-12-16"
author: "Ingo Giebel"
category: "fix"
scope:
  - "concept/CONCEPT.md"
  - "concept/SCENARIO-CONTRACT.md"
  - "docs/PROJECT-STATUS.md"
  - "programs/rust/powsec-core"
breaking: false
```

Aligns `powsec-core` (`0.10.0`) with `CONCEPT.md` (`0.6.5`) §3.2 and `SCENARIO-CONTRACT.md` (`0.5.3`) §§1 and 2.1 on finite, strictly increasing Sobol increments in IEEE-754 binary64: the scenario loader propagates `[prev_min + lower_bound, prev_max + upper_bound]` through every `positive_increment_above_previous` chain and rejects half-ULP ties (`lower_bound <= 0.5 * max(ulp_up(prev_min), ulp_up(prev_max))`) or overflowing upper sums before sampling, while `evaluate_sobol_coordinates` guards point evaluation with `ScenarioError::NonRepresentableSobolPositiveIncrement`. Clarifies `min_denominator_usd`'s dual denominator-floor and absorbing corporate-treasury equity-wipeout role across `SCENARIO-CONTRACT.md` §2.7 and Rustdoc, and updates `docs/PROJECT-STATUS.md` (`0.59.0`).

## CHG-20261216-002

```yaml
id: "CHG-20261216-002"
date: "2026-12-16"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updates `docs/PROJECT-STATUS.md` (`0.58.0`) to record the December 16, 2026 exact-revision delta-2 acceptance re-review outcomes on Milestone `M2` candidate `f1833a84280ea81c809016a3b2e64786920cad9a` and rebound draft showcase `3de253674f574ce02a77d4f72822d7d8681da4ce` (architectural `APPROVE` with `0` `P0`/`P1`/`P2` and `2` nonblocking `P3` wording/caption items; mathematical/schema `CHANGES REQUESTED` with `0` `P0`/`P1`, `1` `P2` half-ULP `positive_increment_above_previous` binary64 rounding-tie edge case, and all four prior delta-1 items closed).

## CHG-20261216-001

```yaml
id: "CHG-20261216-001"
date: "2026-12-16"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
  - "docs/showcase/M2.html"
breaking: false
```

Re-binds the draft Milestone `M2` showcase (`docs/showcase/M2.html`) to candidate revision `f1833a84280ea81c809016a3b2e64786920cad9a` (tree `34ce394991de662c17fefb3319e915aa8a80d469`): `228/228` tests, `97.50%` line coverage across `19,787` lines, `3,676/3,676` unique column-span-bound mutants across all `18/18` workspace modules (`3,525` caught, `151` unviable, `0` missed, `0` timeouts, `0` tool errors; `1,103` fresh across `powsec-core/src/{scenario,engine5,orchestrator}.rs` [`1,070` caught, `33` unviable] plus `2,573` carried from `15` SHA-256-identical modules); regenerates every receipt excerpt from the final JSON keyed by field and dimension ID (default `powsec-cli simulate` `724/10,000` [`7.24%`] and `powsec-cli sobol` `6,184/65,536` [`9.436%`] corporate equity wipeouts); states the Sobol work as `R × (d + 2) × N × M_inner × T = 8 × 8 × 32 × 32 × 4,320 = 283,115,520` steps; and separates per-step tolerance enforcement in both runs from the observed Monte Carlo residual maxima. Updates `docs/PROJECT-STATUS.md` (`0.57.0`).

## CHG-20261215-009

```yaml
id: "CHG-20261215-009"
date: "2026-12-15"
author: "Ingo Giebel"
category: "fix"
scope:
  - "concept/CONCEPT.md"
  - "concept/SCENARIO-CONTRACT.md"
  - "docs/PROJECT-STATUS.md"
  - "programs/rust/powsec-cli"
  - "programs/rust/powsec-core"
breaking: false
```

Latches corporate-treasury equity to absorbing zero whenever repriced closing equity drops below declared `min_denominator_usd`, bypasses repricing directly at zero equity, evaluates extreme overflowing intermediate outflow ratios in log space across `concept/CONCEPT.md` (`0.6.4`) and `powsec-core` (`0.9.0`: `724 / 10,000` [`7.24%`] wipeouts on default `43.2M`-step `simulate`, `6,184 / 65,536` [`9.436%`] on default `283.1M`-step `sobol`), supplements $2^k$ Sobol vertex validation with outward-rounded IEEE-754 interval branch-and-bound continuum certification of nonlinear coupled step-zero fleet-routing share parity across `concept/SCENARIO-CONTRACT.md` (`0.5.2`) and `powsec_core::scenario`, expands `powsec-cli` (`0.4.0`) full-horizon `4,320`-step baseline tests to `64` Monte Carlo and `1,024` Sobol trajectories asserting nonzero wipeout counts (`228/228` tests passing, `97.50%` line coverage across `19,787` lines, `94.74%` function coverage), and updates `docs/PROJECT-STATUS.md` (`0.56.0`).

## CHG-20261215-008

```yaml
id: "CHG-20261215-008"
date: "2026-12-15"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
  - "docs/showcase/M2.html"
breaking: false
```

Refreshes and re-binds the draft Milestone `M2` showcase (`docs/showcase/M2.html`) to clean-tree post-remediation candidate revision `bfcd25c6868494889f0dea52dbbce2a943332811` (`tree 7957d99ccea68592217f151ddce840f558537cab`) with uncapped `4,320`-step (`180`-day) default `powsec-cli simulate` (`43.2M` steps) and `powsec-cli sobol` (`283.1M` steps) receipts, `RunProvenance::policy_sha256`, updated multi-thread determinism, multi-epoch retarget test, domain tuning-constant, and `M1`/`M3` vs. `M2` guardrail scope statements, and the clean-tree `18/18`-module `cargo-mutants` census (`1,230/1,230` freshly re-qualified across `powsec-cli/src/{main,lib}.rs` and `powsec-core/src/{engine5,orchestrator,runner,sobol}.rs` at `bfcd25c` + `2,370/2,370` carried across the `12` byte-identical SHA-256-verified `powsec-core` modules from `ac5c869` = `3,600/3,600` unique column-span-bound mutants: `3,449` caught, `151` unviable, `0` missed, `0` timeouts, `0` tool errors), and updates `docs/PROJECT-STATUS.md` (`0.55.0`) ahead of independent exact-revision delta acceptance re-reviews. Candidate code, frozen `M1` pins, `acceptance.json`, and release tag `v1.3.0` are unchanged.

## CHG-20261215-007

```yaml
id: "CHG-20261215-007"
date: "2026-12-15"
author: "Ingo Giebel"
category: "fix"
scope:
  - "concept/CONCEPT.md"
  - "concept/PRIOR-ART-EVALUATION.md"
  - "docs/PROJECT-STATUS.md"
  - "programs/rust/powsec-cli"
  - "programs/rust/powsec-core"
breaking: false
```

Adopts the bounded log-share secondary index-exclusion equity impact law $-\gamma_{\text{eq},m} \ln(1 + \Delta U^{\text{idx}}_{m,t} / \max(E^{\text{corp}}_{m,t}, \varepsilon_{\text{USD}}))$ (`libm::log1p`) with absorbing non-negative corporate equity $E^{\text{corp}}_{m,t} \ge 0$ (`0.0` = secondary-market equity wipeout preserving closed treasury BTC, cash, and senior-secured-first debt waterfall conservation) across `concept/CONCEPT.md` (`0.6.3`), `powsec-core` (`0.8.0`: `engine5`, `orchestrator`, `runner`, `sobol`), and `powsec-cli` (`0.3.0`, adding full `4,320`-step `180`-day `simulate` and `sobol` CLI regression tests on `configuration/baseline-bitcoin-2026.json` alongside trajectory- and run-level wipeout diagnostics), separates exact historical `M1` dataset and `M3` epoch-boundary scoring rules from the stylized continuous-step `M2` simulation abstractions across `concept/CONCEPT.md` §2.6 and `concept/PRIOR-ART-EVALUATION.md` (`0.6.0`) §4 (`G1`–`G2`, `G5`–`G7`), and updates `docs/PROJECT-STATUS.md` (`0.54.0`; `224/224` workspace tests passing, `94.54%` function coverage and `97.43%` line coverage across `19,033` lines). Frozen `M1` pins, `acceptance.json`, and release tag `v1.3.0` are unchanged.

## CHG-20261215-006

```yaml
id: "CHG-20261215-006"
date: "2026-12-15"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updates `docs/PROJECT-STATUS.md` (`0.53.0`) to record clean-tree `check-deep.sh` (`0.2.0`) `HEAD` + `HEAD^{tree}` + 8-tuple column-span `.tree-binding.json` qualification across the remaining `11` workspace Rust modules (`2,422/2,422` mutants: `2,346` caught, `76` unviable) at `ac5c86953a03dace8762661bf6073f7850de4751` (`tree 623aec019c6bb8ad6c8006466b5bac4413ad87af`, `dirty: false`), completing contemporaneous exact-tree mutation qualification across all `18/18` workspace Rust modules (`1,166 + 2,422 = 3,588/3,588` unique column-span-bound mutants: `3,437` caught, `151` unviable, `0` missed, `0` timeouts, `0` tool errors across all `65` SHA-256-verified Rust/shell/configuration files) alongside independent 9-schema (`53/53`-instance), `2,048`-word Sobol direction-number, zero-standard-transcendental, and `15/15` frozen `M1` pin verification. Rust source, configuration, frozen `M1` pins, `acceptance.json`, and release tag `v1.3.0` are unchanged.

## CHG-20261215-005

```yaml
id: "CHG-20261215-005"
date: "2026-12-15"
author: "Ingo Giebel"
category: "fix"
scope:
  - "docs/PROJECT-STATUS.md"
  - "programs/rust/powsec-cli"
  - "programs/rust/powsec-core"
  - "programs/shell/check-deep.sh"
breaking: false
```

Delivers the Milestone `M2` technical review remediation slice across `powsec-core` (`0.7.0`), `powsec-cli` (`0.2.0`), `programs/shell/check-deep.sh` (`0.2.0`), and `docs/PROJECT-STATUS.md` (`0.52.0`): enforces joint-vertex Sobol image validation across coupled runtime constraint dependency sets (`scenario`), replaces ratio-form `log_uniform_interval` interpolation and all production standard `f64` transcendental/rounding calls in `scenario` with overflow-free log-domain `libm` arithmetic, centers pooled replicate and cross-replicate Sobol moments on observed anchors for exact `0.0` constant-estimand variance down to `1e-35` (`sobol`), attaches `(path_index, step_index)` diagnostics to trajectory errors (`orchestrator`, `runner`, `sobol`), embeds `policy_sha256` inside `RunProvenance` across `validate`, `simulate`, and `sobol` receipts (`lib`, `powsec-cli`), and binds `check-deep.sh` mutation qualification to clean committed Git trees (`HEAD` and `HEAD^{tree}`). All `7` modified Rust modules (`1,166/1,166` mutants; `3,588/3,588` cumulative across `18/18` modules) pass clean-tree mutation qualification with `0` missed and `0` timeouts (`217/217` tests, `94.44%` function / `97.38%` line coverage); frozen `M1` pins, `acceptance.json`, and release tag `v1.3.0` are unchanged.

## CHG-20261215-004

```yaml
id: "CHG-20261215-004"
date: "2026-12-15"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records the first-hand verified findings from both independent exact-revision Milestone `M2` architectural and mathematical/schema acceptance reviews of candidate `3f0dea8cd5cff58b16aa12859d4884ae9d2afb87` and draft showcase `0f0368109b20b5fa90ee00f78964192d909a6761` in `docs/PROJECT-STATUS.md` (`0.51.0`), grouping the pending design-authority equation/scope decisions (`CONCEPT.md` §2.7 corporate-equity wipeout law and `PRIOR-ART-EVALUATION.md` §4 `G1`–`G2` / `G5`–`G7` scope alignment) alongside the loader, Sobol zero-variance centering, `libm` log-uniform transform, `RunProvenance` policy digest, `check-deep.sh` tree-binding, and showcase remediation items. Candidate code, frozen `M1` pins, `acceptance.json`, and release tag `v1.3.0` are unchanged.

## CHG-20261215-003

```yaml
id: "CHG-20261215-003"
date: "2026-12-15"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records the active Milestone `M2` exact-revision architectural and mathematical/schema peer-review requests for candidate implementation `3f0dea8cd5cff58b16aa12859d4884ae9d2afb87` and rebound draft showcase `0f0368109b20b5fa90ee00f78964192d909a6761` in `docs/PROJECT-STATUS.md` (`0.50.0`). Both verdicts are pending; the candidate, showcase binding, acceptance registry, and release tag (`v1.3.0`) are unchanged.

## CHG-20261215-002

```yaml
id: "CHG-20261215-002"
date: "2026-12-15"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
  - "docs/showcase/M2.html"
breaking: false
```

Re-binds the draft Milestone `M2` showcase (`docs/showcase/M2.html`) to frozen `18/18`-module post-mutation candidate revision `3f0dea8cd5cff58b16aa12859d4884ae9d2afb87` (`205/205` workspace tests passing, `93.88%` function coverage and `97.28%` line coverage across `18,060` lines, and `3,542/3,542` `cargo-mutants` qualified across all `18` workspace Rust modules with `3,394` caught, `148` unviable, `0` missed, `0` timeouts, and `0` tool errors) and updates `docs/PROJECT-STATUS.md` (`0.49.0`) ahead of independent architectural and mathematical/schema peer reviews.

## CHG-20261215-001

```yaml
id: "CHG-20261215-001"
date: "2026-12-15"
author: "Ingo Giebel"
category: "test"
scope:
  - "docs/PROJECT-STATUS.md"
  - "programs/rust"
breaking: false
```

Completes Milestone `M2` Gate `M2.4` Slice 2c-3 mutation-testing qualification (`TST-018`, `TST-028`) across all four Gate `M2.3` `powsec-core` modules (`stage0`, `engine2`, `engine5`, and `orchestrator`): simplifies equivalent revolver, treasury-trigger, margin-breach, and step-duration guards in `engine2`, `engine5`, and `orchestrator`, and expands exact error-detail, multi-jump Brownian-bridge, window-capacity, and conservation-violation unit tests (`205/205` workspace tests passing, `93.88%` function coverage and `97.28%` line coverage across `18,060` lines; `check-deep.sh` passes across Gate `M2.3` with `1,190` mutants tested, `1,172` caught, `18` unviable, `0` missed, `0` timeouts, and `0` tool errors, completing `100%` `M2` workspace mutation qualification at `3,542/3,542` mutants across all `18` Rust modules).

## CHG-20261214-005

```yaml
id: "CHG-20261214-005"
date: "2026-12-14"
author: "Ingo Giebel"
category: "test"
scope:
  - "docs/PROJECT-STATUS.md"
  - "programs/rust"
breaking: false
```

Completes Milestone `M2` Gate `M2.4` Slice 2c-2 mutation-testing qualification (`TST-018`, `TST-028`) across all four Gate `M2.2` `powsec-core` modules (`rng`, `engine1`, `engine3`, and `engine4`): bounds `StepStageRng::sample_poisson` `PTRS` rejection iterations by `max_step_rng_words`, extracts pure `PtrsSampler` decision evaluation with bit-identical IEEE-754 arithmetic, eliminates subsumed finiteness predicates in `engine1`, `engine3`, and `engine4`, and expands exact boundary and reference-oracle unit tests (`188/188` workspace tests passing, `96.70%` line coverage across `16,080` lines; `check-deep.sh` passes across Gate `M2.2` with `889` mutants tested, `866` caught, `23` unviable, `0` missed, `0` timeouts, and `0` tool errors, bringing cumulative `M2` qualification to `2,352/2,352` mutants across `14` modules).

## CHG-20261214-004

```yaml
id: "CHG-20261214-004"
date: "2026-12-14"
author: "Ingo Giebel"
category: "test"
scope:
  - "docs/PROJECT-STATUS.md"
  - "programs/rust"
breaking: false
```

Completes Milestone `M2` Gate `M2.4` Slice 2c-1 mutation-testing qualification (`TST-018`, `TST-028`) across all five Gate `M2.1` `powsec-core` modules (`sha256`, `wire_json`, `dataset`, `scenario_schema`, and `scenario`): fixes the lower-tail `exp_m1` sign and upper-tail series strict-decay overflow guard in `log_poisson_upper_tail`, simplifies equivalent boolean and accumulator forms in `sha256`, `wire_json`, `dataset`, `scenario_schema`, and `scenario`, and adds boundary and reference-oracle unit tests (`177/177` workspace tests passing, `96.51%` line coverage across `15,113` lines; `check-deep.sh` passes across Gate `M2.1` with `868` mutants tested, `808` caught, `60` unviable, `0` missed, `0` timeouts, and `0` tool errors, bringing cumulative `M2` qualification to `1,463/1,463` mutants across `10` modules).

## CHG-20261214-003

```yaml
id: "CHG-20261214-003"
date: "2026-12-14"
author: "Ingo Giebel"
category: "docs"
scope:
  - "README.md"
  - "docs/PROJECT-STATUS.md"
  - "docs/showcase"
breaking: false
```

Assembles the 10-chapter draft Milestone `M2` showcase (`docs/showcase/M2.html`) bound to candidate revision `0a4b98f3be932e015442a0aa587ba0cf44fa3c20` (`SHW-001`–`SHW-006`), initializes the `docs/showcase/M2/` asset directory, links `docs/showcase/M2.html` from `README.md` (`0.5.1`) and `docs/PROJECT-STATUS.md` (`0.45.0`), and records measured `powsec-cli` validation, 400-step Monte Carlo conservation, RQMC Owen-scrambled Sobol sensitivity, `cargo-llvm-cov` (`95.09%` line coverage across `13,396` lines), and `cargo-mutants` census evidence (`595/595` Gate `M2.4` mutants qualified with `0` missed; `3,079` Gate `M2.1`–`M2.3` mutants queued prior to `M2` exit).

## CHG-20261214-002

```yaml
id: "CHG-20261214-002"
date: "2026-12-14"
author: "Ingo Giebel"
category: "test"
scope:
  - "docs/PROJECT-STATUS.md"
  - "programs/rust"
breaking: false
```

Completes Milestone `M2` Gate `M2.4` Slice 2a mutation-testing qualification (`TST-018`, `TST-028`) across `powsec-cli` (`src/{main,lib}.rs`) and `powsec-core` (`src/{lib,runner,sobol}.rs`): enables `[profile.test]` `opt-level = 1` with `debug-assertions = true` and `overflow-checks = true`, eliminates potential non-terminating loops under mutation via slice-iterator CLI flag consumption and bounded `Student-t` upper-bracket doubling, deduplicates Sobol net dimension/sample pre-validation, and expands contract-derived reference-oracle unit tests (`156/156` workspace tests passing, `95.09%` line coverage across `13,396` lines; `check-deep.sh` passes with `595` mutants tested, `548` caught, `47` unviable, `0` missed, `0` timeouts, and `0` tool errors).

## CHG-20261214-001

```yaml
id: "CHG-20261214-001"
date: "2026-12-14"
author: "Ingo Giebel"
category: "feature"
scope:
  - "configuration"
  - "docs/PROJECT-STATUS.md"
  - "programs/rust"
  - "project-manifest.json"
breaking: false
```

Delivers Milestone `M2` Gate `M2.4` Slice 1 (`CONCEPT.md` §§3.1–3.2; `PSM-REQ-001`, `PSM-REQ-002`, `PSM-REQ-008`): parallel `rayon` Monte Carlo runner (`powsec_core::runner`) with preallocated path slots and thread-count-invariant ascending reductions, bijective `RQMC` Owen-scrambled Sobol sensitivity analyzer (`powsec_core::sobol`) with 64-column Joe & Kuo (2008) direction numbers, stateless `ChaCha20` binary-tree nested uniform Owen scrambling, Saltelli/Jansen estimators, three-branch mixed-null replicate aggregation ($R_{\text{valid}} = 0, 1, \ge 2$), and cancellation-free `libm` Student-$t$ confidence intervals, metadata-driven `powsec-cli` (`validate`, `simulate`, `sobol`) backed by `configuration/cli-runtime-policy.json` (`cli-runtime-policy.schema.json` `0.1.0` + `ENG-036` fixtures), and `proptest` property tests (`tests/m24_property_suite.rs`; `153/153` workspace tests passing, `94.66%` line coverage across `12,995` lines).

## CHG-20261213-005

```yaml
id: "CHG-20261213-005"
date: "2026-12-13"
author: "Ingo Giebel"
category: "feature"
scope:
  - "docs/PROJECT-STATUS.md"
  - "programs/rust/powsec-core"
breaking: false
```

Completes Milestone `M2` Gate `M2.3` in `powsec-core` (`stage0` bivariate Merton jump-diffusion and jump-segmented Brownian-bridge excursion driver, `engine2` deterministic miner accounting, three PPA curtailment modes, credit-covenant revolver gating, and post-retarget expected-revenue dispatch with restart from $H_t = 0$, `engine5` closed stock-and-flow Spot ETF/basis/corporate-treasury/derivatives/OTC liquidity cascades, continuous-time zero-order-hold Ornstein-Uhlenbeck price impact, zero-eligible-volume execution price fallback, execution-shortfall permanent insolvency, and post-settlement active-fleet and pool-routing commits, and `orchestrator` + `tests/m23_coupled_orchestrator.rs` full six-stage coupled execution and `11`-identity BTC/OTC/USD conservation verification; `90/90` unit tests, `7/7` integration tests, and `16/16` doctests).

## CHG-20261213-004

```yaml
id: "CHG-20261213-004"
date: "2026-12-13"
author: "Ingo Giebel"
category: "feature"
scope:
  - "docs/PROJECT-STATUS.md"
  - "programs/rust/Cargo.lock"
  - "programs/rust/Cargo.toml"
  - "programs/rust/powsec-core"
breaking: false
```

Completes Milestone `M2` Gate `M2.2` in `powsec-core` (`rng` domain-separated `(path, stage, step)` Bernstein `ChaCha20Rng` streams with `max_step_rng_words` enforcement and pure-Rust `libm`-backed samplers, `engine1` discrete 2016-block DAA and conditional Poisson arrival splitting with `max_blocks_per_step` ceiling and zero-hashrate halt, `engine4` fluid-weight priority fee clearing with one-time $\Lambda^{\text{sf}}: 0 \to 1$ disallowed-inscription purge and mempool eviction, `engine3` dynamic cohort-to-pool routing, all-template Stratum V2 + pool entity `HHI` bounds, unit-simplex-clamped $S^{\text{sig}}_t \le 1.0$, and absorbing intra-step soft-fork lock-in, and `tests/m22_coupled_pipeline.rs`; `64/64` unit tests, `2/2` integration tests, and `9/9` doctests).

## CHG-20261213-003

```yaml
id: "CHG-20261213-003"
date: "2026-12-13"
author: "Ingo Giebel"
category: "feature"
scope:
  - "docs/PROJECT-STATUS.md"
  - "programs/rust/powsec-core"
breaking: false
```

Completes Milestone `M2` Gate `M2.1` in `powsec-core` (`scenario_schema` and `scenario` `171`-parameter typed loader, checked Monte Carlo and RQMC Sobol evaluation budgets, canonical loader normalization of tolerance-perturbed routing and nominal shares, step-zero routed share parity, log-space unconditional Poisson tail check, RFC 6901 `sobol_dimensions[]` float-leaf resolution and pairwise chain-extremum image verification, and SHA-256 dataset manifest binding with zero hard-coded tuning constants; `31/31` unit tests and `3/3` doctests).

## CHG-20261213-002

```yaml
id: "CHG-20261213-002"
date: "2026-12-13"
author: "Ingo Giebel"
category: "feature"
scope:
  - "data/btc-consensus-epochs.schema.json"
  - "data/fixtures/"
  - "docs/MILESTONES.md"
  - "docs/PROJECT-STATUS.md"
  - "literature/"
  - "open-items/OI-20261213-01-post-m1-dataset-loader-and-wording-followups.md"
  - "programs/rust/powsec-core"
  - "project-manifest.json"
breaking: false
```

Delivers Milestone `M2` Gate `M2.1` Slice 1 (`powsec_core::{sha256, wire_json, dataset}` strict UTF-8 duplicate-key/fractional-integer wire-JSON parser, SHA-256 dataset manifest verifier, exact `schema_version` enforcement, and Table 4 cross-record checks), registers two `0.4.0` Table 4 negative control fixtures in `project-manifest.json`, and resolves and closes `OI-20261213-01` (`3/3`) without modifying any frozen `M1` empirical snapshot or SHA-256 manifest pin.

## CHG-20261213-001

```yaml
id: "CHG-20261213-001"
date: "2026-12-13"
author: "Ingo Giebel"
category: "docs"
scope:
  - "README.md"
  - "VISION.html"
  - "docs/MILESTONES.md"
  - "docs/PROJECT-STATUS.md"
  - "docs/showcase/M1.html"
  - "docs/showcase/acceptance.json"
breaking: false
```

Records formal design-authority acceptance of Milestone `M1` on `2026-12-13` bound to reviewed revision `4606463d4a386360f42d27e2a2c947a41cb7ad9f`, promotes `docs/showcase/M1.html` to `accepted`, updates root `README.md` and `VISION.html`, and activates Milestone `M2` (*Coupled Rust simulation engine and sensitivity suite*, Gates `M2.1`–`M2.4`) toward release `v2.0.0`.

## CHG-20261209-001

```yaml
id: "CHG-20261209-001"
date: "2026-12-09"
author: "Ingo Giebel"
category: "fix"
scope:
  - "literature/"
  - "concept/PRIOR-ART-EVALUATION.md"
  - "concept/CONCEPT.md"
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Remediated the prior-art and specification slice of `M1` acceptance-review findings (`literature/` `0.4.0`, `concept/PRIOR-ART-EVALUATION.md` `0.5.0`, `concept/CONCEPT.md` `0.6.2`, `docs/PROJECT-STATUS.md` `0.15.0`): updated `bip-0054-consensus-cleanup.md` to upstream `bip-0054.md` (`Status: Complete`) with its staged local artifact; recorded the complete `NO_TIMEOUT` `BIP-110` deployment state machine and `reduced_data` GBT token; authored `47` bespoke `Source-specific methodological boundary` statements across all normative specifications, consensus implementations, regulatory orders, and standards while labeling the `1,114` scholarly articles `Pillar methodological boundary`; reclassified `11` non-full-text HTML landing/challenge shells to metadata-only (`624` verified primary artifacts); documented the exact per-pillar lexicographic PRISMA-2020 admission tuple; and refined Guardrails 1, 2, and 9 plus `CONCEPT.md` Table 3 scoring granularity.

## CHG-20261208-003

```yaml
id: "CHG-20261208-003"
date: "2026-12-08"
author: "Ingo Giebel"
category: "docs"
scope:
  - "README.md"
  - "docs/showcase"
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Published the draft Milestone `M1` showcase (`docs/showcase/M1.html`) bound to reviewed revision `0729fba052cdf57a59dfc8eb3b2c28071ea7b4dd` and linked it from `README.md` (`0.4.1`) and `docs/PROJECT-STATUS.md` (`0.14.0`) as the latest milestone showcase (`SHW-006`). The final `M1` acceptance reviews are now underway.

## CHG-20261208-002

```yaml
id: "CHG-20261208-002"
date: "2026-12-08"
author: "Ingo Giebel"
category: "fix"
scope:
  - "concept/PRIOR-ART-EVALUATION.md"
  - "concept/README.md"
  - "literature"
  - "data"
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Remediated all Milestone `M1` scientific prior-art and point-in-time empirical dataset audit findings across `literature/` (`0.3.0`), `concept/PRIOR-ART-EVALUATION.md` (`0.4.0`), `data/` (`0.5.0`), and `docs/PROJECT-STATUS.md` (`0.13.0`): deduplicated `7` working-paper/conference editions and excluded `24` out-of-scope discovery records (`1,161` admitted domain records, `1,187` total active `literature/` records, `304` `Tier S`, `0` sub-score or tier-boundary mismatches, `0` unsourced protocol-spec citation counts, and `634` locally staged primary full-text artifacts); enforced official CFTC holiday and Release `9147-25` shutdown-blackout disclosure timestamps on CME open interest, exact `13:00 ET` early-close timestamps, synchronous equity-close Coinbase `BTC-USD` valuation in `corporate-treasuries-mnav`, point-in-time `is_ai_pivot_cohort` transitions and causal OLS beta timestamps in `public-miners-filings`, strict calendar/URI/`BIP-110` JSON Schema constraints across `data/*.schema.json`, and updated SHA-256 manifests (`empirical-v1-cutoff-20260217-manifest.json` and `empirical-m3-eval-20261206-manifest.json`).

## CHG-20261208-001

```yaml
id: "CHG-20261208-001"
date: "2026-12-08"
author: "Ingo Giebel"
category: "feature"
scope:
  - "project-manifest.json"
  - "data"
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Completed the Milestone `M1` `2023–2026` point-in-time empirical calibration and evaluation dataset freeze in `data/` (`0.4.0`): authored six Draft 2020-12 dataset schemas (`btc-consensus-epochs`, `btc-spot-and-ai-index-daily`, `public-miners-filings`, `mining-pools-and-bip110`, `etf-and-cme-flows`, `corporate-treasuries-mnav`), froze twelve SHA-256-verified snapshots separating the ex-ante `2026-02-17T23:59:59Z` `v1.2.0` cutoff from the full `2026-12-06T23:59:59Z` evaluation corpus (`209,299` causally partitioned mainnet blocks across heights `769,787`–`979,085`, `130` listed miner SEC EDGAR filings and bivariate BTC/AI OLS betas, `19` historical `BIP-110` signaling windows prior to height `965,664`, `1,061` daily US Spot BTC ETF and CME futures basis/OI rows, and `129` `MSTR` SEC treasury disclosures plus `6` MSCI consultation events), pinned `data/empirical-v1-cutoff-20260217-manifest.json` and `data/empirical-m3-eval-20261206-manifest.json`, registered `7` schemas and `21` positive/negative fixtures (`data/fixtures/`) under `ENG-036` in `project-manifest.json`, and updated `docs/PROJECT-STATUS.md` (`0.12.0`).

## CHG-20261207-004

```yaml
id: "CHG-20261207-004"
date: "2026-12-07"
author: "Ingo Giebel"
category: "fix"
scope:
  - ".typos.toml"
  - "literature"
  - "concept/PRIOR-ART-EVALUATION.md"
  - "concept/README.md"
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Expanded the Milestone `M1` scientific prior-art corpus with `45` consensus, DAA, eclipse/pool-game, soft-fork/template specification (`BIP-22`/`23`/`90`/`91`/`148`/`320`/`343`, Core `v0.21.1` and `v28.0`, `0xb10c`, `P2Pool`, `BetterHash`, `DATUM`, `Braidpool`, `Ordinals`/`Runes`, `ASERT`), fee-market, and deterministic discrete-event simulation/PRNG/IEEE-754 sources (`Bernstein` 2008 ChaCha, `O'Neill` 2014 PCG, `Burley` 2020 hash-based Owen scrambling, `Lewis-Shedler` 1979, `Asmussen-Glynn` 2007, `Law` 2015, `Shadow-Bitcoin`, `IEEE Std 754-2019`, `Demmel-Nguyen` 2015), upgraded `Capponi-Olafsson-Alsabah` (`Management Science` 2023) and `Sapirshtein-Sompolinsky-Zohar` (`FC 2016`) to archival DOIs (`2,635` unique works screened, `1,190` evaluated domain records / `1,216` total active `literature/` records, `292` `Tier S`, `646` gitignored primary downloads), and formalized Guardrail 9 on `rand_chacha` counter ceilings, domain-separated `256`-bit key derivation, pure-Rust `libm` float determinism, and `BTreeMap` event ordering in `concept/PRIOR-ART-EVALUATION.md` (`0.3.0`) and `docs/PROJECT-STATUS.md` (`0.11.2`).

## CHG-20261207-003

```yaml
id: "CHG-20261207-003"
date: "2026-12-07"
author: "Ingo Giebel"
category: "fix"
scope:
  - "literature"
  - "concept/PRIOR-ART-EVALUATION.md"
  - "concept/README.md"
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Expanded the Milestone `M1` scientific prior-art corpus with `34` foundational stochastic-process, dependent-variable RQMC/Shapley, market-microstructure, regulatory (`SEC Release 34-99306` and `34-103571`), CME carry (`BIS WP 1087`), ASIC/grid-flexibility, and proper-scoring sources while deduplicating working-paper vs. archival journal editions (`2,593` unique intellectual works screened, `1,145` evaluated domain records across `P01`–`P10` including `273` `Tier S`, `1,171` total active `literature/` records, and `614` gitignored primary downloads), corrected the `Capponi-Olafsson-Alsabah` vs. `Capponi-Jia-Wang` attribution boundary, and updated `concept/PRIOR-ART-EVALUATION.md` (`0.2.0`) and `docs/PROJECT-STATUS.md` (`0.11.1`).

## CHG-20261207-002

```yaml
id: "CHG-20261207-002"
date: "2026-12-07"
author: "Ingo Giebel"
category: "feature"
scope:
  - ".gitleaks.toml"
  - ".typos.toml"
  - "literature"
  - "concept/PRIOR-ART-EVALUATION.md"
  - "concept/README.md"
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Completed the Milestone `M1` scientific prior-art evaluation wave: screened `2,560` unique registry-verified scholarly works and protocol specifications under PRISMA-2020, registered `1,140` multi-criteria-evaluated `reference-record` entries in `literature/` (`240` `Tier S`, `784` `Tier A`, `115` `Tier B`, `1` `Tier C`, bringing `literature/` to `1,166` total active records across Pillars `P01`–`P10`), authored `concept/PRIOR-ART-EVALUATION.md` (`0.1.0`), staged `602` verified primary full-text artifacts (`575` PDFs, `16` protocol/code specs, `11` HTML snapshots) plus `1,140` SHA-256 metadata snapshots locally under gitignored `literature/downloads/`, and updated `docs/PROJECT-STATUS.md` (`0.11.0`).

## CHG-20261207-001

```yaml
id: "CHG-20261207-001"
date: "2026-12-07"
author: "Ingo Giebel"
category: "release"
scope:
  - ".gitignore"
  - "VISION.html"
  - "docs/MILESTONES.md"
  - "docs/PROJECT-STATUS.md"
  - "docs/showcase"
  - "reviews"
breaking: false
```

Release `v1.3.0` (Milestone `M0` accepted by design authority `Ingo Giebel` at reviewed revision `a918d7fa04c4992e9c1f6f33ec37598ba6c134e8`): recorded `docs/showcase/acceptance.json` and promoted `docs/showcase/M0.html` to `accepted`; completed Project Scaffolder `2.0.1` normalization on `main` (`MIT` license, `rust` and `shell` modules), SHA-256 archival preservation of all 25 `v1.2.0` Python and paper artifacts under `legacy/`, initial `powsec-core` schedule crate (`14/14` unit tests, `100.00%` coverage), `BINDING-REQUIREMENTS.md` (`0.4.0`), `concept/CONCEPT.md` (`0.6.1`), `concept/SCENARIO-CONTRACT.md` (`0.5.1`), `configuration/scenario.schema.json` (`0.5.0`) with `11` validation fixtures, and `VISION.html`; retired completed `M0` reviews from `reviews/` per `DOC-036`; excluded `/literature/downloads/` from version control; and activated Milestone `M1` (`>= 1,000`-source scientific prior-art evaluation in `literature/` plus `2023–2026` SHA-256 empirical dataset corpus).

## CHG-20261206-011

```yaml
id: "CHG-20261206-011"
date: "2026-12-06"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/showcase/M0.html"
  - "docs/showcase/CHANGELOG.md"
  - "docs/CHANGELOG.md"
breaking: false
```

Bound the `M0` draft showcase (`docs/showcase/M0.html`) to verified `M0` revision `a918d7fa04c4992e9c1f6f33ec37598ba6c134e8`.

## CHG-20261206-010

```yaml
id: "CHG-20261206-010"
date: "2026-12-06"
author: "Ingo Giebel"
category: "docs"
scope:
  - "VISION.html"
  - "README.md"
  - "docs/README.md"
  - "docs/PROJECT-STATUS.md"
  - "docs/showcase"
breaking: false
```

Expanded root `VISION.html` into a comprehensive self-contained project vision with clear mission framing, five theme-adaptive inline SVG figures (`2024–2026` empirical `BTC-USD` spot trajectory, `Feb–Dec 2026` cross-asset equity divergence, frozen `v1.2.0` vs. coupled `v2.0` stress/cascade curves, six-stage single-writer causal architecture, and `M0–M5` delivery pipeline), and verified internal and repository-wide navigation links; added the `M0` milestone draft showcase (`docs/showcase/M0.html`) and updated `README.md` (`0.4.0`), `docs/README.md` (`0.3.0`), and `docs/PROJECT-STATUS.md` (`0.9.0`).

## CHG-20261206-009

```yaml
id: "CHG-20261206-009"
date: "2026-12-06"
author: "Ingo Giebel"
category: "fix"
scope:
  - "concept/CONCEPT.md"
  - "concept/SCENARIO-CONTRACT.md"
  - "configuration/scenario.schema.json"
  - "configuration/baseline-bitcoin-2026.json"
  - "docs/MILESTONES.md"
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Completed `M0` delta acceptance update Wave 6: upgraded `concept/CONCEPT.md` (`0.6.1`) §4.1 with per-observation certified adaptive conditional posterior tail truncation (`ln B_bar_N - ln A_N(y_t) <= ln(eps / (1 - eps))` up to hard cap `N_J_max`, returning `SimulationError::PosteriorJumpTruncationExceeded` on exceedance) and the rare-observation posterior-mode-above-16 regression benchmark; aligned `concept/SCENARIO-CONTRACT.md` (`0.5.1`) and `configuration/scenario.schema.json` (`0.5.0` field descriptions) so `posterior_jump_tail_mass_tol` bounds both load-time Poisson tail (in log space) and per-observation conditional posterior tail; raised `configuration/baseline-bitcoin-2026.json` `max_posterior_jump_count` to `64`; and synchronized `docs/MILESTONES.md` (`0.6.1`) and `docs/PROJECT-STATUS.md` (`0.8.1`).

## CHG-20261206-008

```yaml
id: "CHG-20261206-008"
date: "2026-12-06"
author: "Ingo Giebel"
category: "fix"
scope:
  - "concept/CONCEPT.md"
  - "concept/SCENARIO-CONTRACT.md"
  - "configuration/scenario.schema.json"
  - "configuration/baseline-bitcoin-2026.json"
  - "configuration/fixtures"
  - "docs/MILESTONES.md"
  - "docs/PROJECT-STATUS.md"
breaking: true
```

Completed `M0` delta acceptance update Wave 5: updated `concept/CONCEPT.md` (`0.6.0`) with an explicit closed piecewise revolver draw/zero-draw rule in §2.5, canonical loader row normalization and clamped signaling simplex in §2.6, `1/day` units on `permanent_impact_gamma`, closed corporate treasury disposal/debt-waterfall equations, and zero-volume execution price settlement in §2.7, cryptographic `(path, stage, step)` `ChaCha20Rng` keys ($K_{m,s,n}$) with `max_blocks_per_step` and `max_step_rng_words` deterministic ceilings in §3.1 and Table 2, conditional outer-net RQMC Sobol scope with deterministic mixed-null handling ($R_{\text{valid}} = 0, 1, \ge 2$) in §3.2, exact conjugate Poisson-Gaussian conditional jump-posterior law with numerical benchmark in §4.1, and split DAA vs. named-miner capitulation curve rows in §4.2 Table 3; upgraded `configuration/scenario.schema.json` (`0.5.0`), `concept/SCENARIO-CONTRACT.md` (`0.5.0`), `configuration/baseline-bitcoin-2026.json` (`sobol_scramble_replicates: 8`, `sobol_samples: 32`), and `configuration/fixtures/` (`0.3.0`, `2` valid + `9` single-rule negative fixtures); and synchronized `docs/MILESTONES.md` (`0.6.0`) and `docs/PROJECT-STATUS.md` (`0.8.0`).

## CHG-20261206-007

```yaml
id: "CHG-20261206-007"
date: "2026-12-06"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/rust/powsec-core"
  - "data"
  - "legacy/PROVENANCE.md"
  - "concept/CONCEPT.md"
  - "concept/SCENARIO-CONTRACT.md"
  - "configuration/scenario.schema.json"
  - "configuration/baseline-bitcoin-2026.json"
  - "configuration/fixtures"
  - "project-manifest.json"
  - "docs/MILESTONES.md"
  - "docs/PROJECT-STATUS.md"
breaking: true
```

Completed `M0` acceptance update Wave 4: added `ConfigError::ArithmeticUnderflow` and subnormal dilated-epoch underflow test in `programs/rust/powsec-core` (`14/14` tests); added `data/dataset-manifest.schema.json` and SHA-256-pinned `data/synthetic-baseline-manifest.json` (`data/README.md` `0.3.0`); clarified exact `FMT-001` and figure-path archival scope in `legacy/PROVENANCE.md` (`0.2.0`); upgraded `concept/CONCEPT.md` (`0.5.0`) with single-writer six-stage pipeline and Table 1 warm-up, jump-time-segmented Brownian-bridge minima, one-time activation purge, post-retarget expected-revenue dispatch, all-template SV2 + pool entity HHI bounds, interpolated ETF lookback and ZOH basis/OI transitions, step-indexed `(path, stage, step)` `ChaCha20Rng` offsets, RQMC Owen-scramble replicate Sobol design, conditional `M3` hindcast law, and partitioned Table 3 scoring matrix; upgraded `configuration/scenario.schema.json` (`0.4.0`), `concept/SCENARIO-CONTRACT.md` (`0.4.0`), `configuration/baseline-bitcoin-2026.json`, and `configuration/fixtures/` (`2` valid + `9` single-rule negative fixtures wired in `project-manifest.json`); and updated `docs/MILESTONES.md` (`0.5.0`) and `docs/PROJECT-STATUS.md` (`0.7.0`).

## CHG-20261206-006

```yaml
id: "CHG-20261206-006"
date: "2026-12-06"
author: "Ingo Giebel"
category: "fix"
scope:
  - "concept/CONCEPT.md"
  - "concept/SCENARIO-CONTRACT.md"
  - "configuration"
  - "project-manifest.json"
  - "docs/MILESTONES.md"
  - "docs/PROJECT-STATUS.md"
  - "reviews"
breaking: false
```

Completed `M0` review remediation Wave 3: polished deterministic futures-basis and uniform index-exclusion transitions in `concept/CONCEPT.md` (`0.4.0`), upgraded `configuration/scenario.schema.json` (`0.3.0`) with Draft 2020-12 `allOf` rules and independent schema versioning, calibrated stationary `configuration/baseline-bitcoin-2026.json`, created positive/negative `configuration/fixtures/` (`2` valid, `7` invalid) wired into `project-manifest.json` `schema_fixtures` (`ENG-036`), aligned `concept/SCENARIO-CONTRACT.md` (`0.3.0`) across all 157 schema keys and three validation layers, tightened `M0` exit gates and 14-day `M2` Gates `M2.1`–`M2.4` in `docs/MILESTONES.md` (`0.4.0`) and `docs/PROJECT-STATUS.md` (`0.6.0`), and closed all `25/25` findings across `review-20261206-01` (`0.4.0`) and `review-20261206-02` (`0.4.0`).

## CHG-20261206-005

```yaml
id: "CHG-20261206-005"
date: "2026-12-06"
author: "Ingo Giebel"
category: "fix"
scope:
  - "concept/CONCEPT.md"
  - "data/README.md"
  - "reviews"
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Completed `M0` review remediation Wave 2: authored `concept/CONCEPT.md` (`0.3.0`) resolving all mathematical, coupling, state-vector, `(path, stage)` `ChaCha20Rng` draw-order, Sobol design, and `M3` scoring-matrix findings, added `M1` point-in-time vintage rules in `data/README.md` (`0.2.0`), recorded `25/25` design-authority verdicts across `review-20261206-01` (`4/16` `done`) and `review-20261206-02` (`4/9` `done`), and updated `docs/PROJECT-STATUS.md` (`0.5.0`).

## CHG-20261206-004

```yaml
id: "CHG-20261206-004"
date: "2026-12-06"
author: "Ingo Giebel"
category: "fix"
scope:
  - "BINDING-REQUIREMENTS.md"
  - "programs/rust/powsec-core"
  - "legacy"
  - "concept/SCENARIO-CONTRACT.md"
  - "configuration/scenario.schema.json"
  - "reviews"
  - "docs/PROJECT-STATUS.md"
breaking: true
```

Completed `M0` review remediation Wave 1 (`review-20261206-01` `F-11`, `F-15`, `F-16` and `review-20261206-02` `F-07`, `F-08`): removed production `Default` from `powsec-core`, hardened `ConfigError` and finite overflow validation (`13/13` tests, `100%` coverage), pinned `v1.2.0` (`dc836b1`) SHA-256 archival provenance in `legacy/PROVENANCE.md`, aligned requirement traceability, and updated `PROJECT-STATUS.md` (`0.4.0`).

## CHG-20261206-003

```yaml
id: "CHG-20261206-003"
date: "2026-12-06"
author: "Ingo Giebel"
category: "documentation"
scope:
  - "reviews"
breaking: false
```

Recorded the two unchanged independent `M0` peer reviews (`review-20261206-01.md` and `review-20261206-02.md`) against commit `582dde7d847b886fcd8315b0bb4358f63f19c38b` under `DOC-035`.

## CHG-20261206-002

```yaml
id: "CHG-20261206-002"
date: "2026-12-06"
author: "Ingo Giebel"
category: "feature"
scope:
  - "."
breaking: false
```

Added the `configuration/` directory (`scenario.schema.json` and `baseline-bitcoin-2026.json`) and expanded `concept/` (`CONCEPT.md` `0.2.0` and `SCENARIO-CONTRACT.md` `0.1.0`) to complete the `M0` specification package.

## CHG-20261206-001

```yaml
id: "CHG-20261206-001"
date: "2026-12-06"
author: "Ingo Giebel"
category: "structure"
scope:
  - "."
breaking: true
```

Migrated default branch from `trunk` to `main`, normalized repository layout to Project Scaffolder `2.0.1` (`MIT` license, `rust` and `shell` modules), archived `v1.2.0` Python and paper artifacts under `legacy/`, initialized the `powsec-core` Rust crate, and recorded binding requirements (`PSM-REQ-001`..`008`) and the `M0`–`M5` roadmap.

## CHG-20261205-001

```yaml
id: "CHG-20261205-001"
date: "2026-12-05"
author: "Ingo Giebel"
category: "structure"
scope:
  - "."
breaking: false
```

Project Scaffolder created the root of PoW Security Models from template revision 0.5.4 of standard set 2.0.1.
