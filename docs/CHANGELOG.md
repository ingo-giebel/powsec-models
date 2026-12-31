---
title: "PoW Security Models documentation changelog"
document_type: "changelog"
status: "current"
version: "0.113.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-31"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models documentation changelog

This changelog records intentional changes in `docs/` and their consequences.

## CHG-20261231-008

```yaml
id: "CHG-20261231-008"
date: "2026-12-31"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/MILESTONES.md"
  - "docs/PROJECT-STATUS.md"
  - "docs/showcase"
breaking: false
```

Marks `M6` as accepted and `M7` as current in [MILESTONES](MILESTONES.md) (`0.18.0`) and [PROJECT-STATUS](PROJECT-STATUS.md) (`0.125.0`), removes the arXiv submission from the objective and exit criterion of `M6` by decision of the design authority, and moves the provisional dates of `M7` and `M8` forward to December 31, 2026 through January 3, 2027.

## CHG-20261231-007

```yaml
id: "CHG-20261231-007"
date: "2026-12-31"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/MILESTONES.md"
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records the published Zenodo preprint `10.5281/zenodo.25836458`, its verified PDF, its two deliberate metadata differences and the separate software archive in [PROJECT-STATUS](PROJECT-STATUS.md) (`0.124.2`) and [MILESTONES](MILESTONES.md) (`0.17.2`). The decision on an arXiv submission remains open.

## CHG-20261231-006

```yaml
id: "CHG-20261231-006"
date: "2026-12-31"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/MILESTONES.md"
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records the passed `M6` clean-clone checks of tag `v2.2.0` (`7ec0fc6`) and hosted run `52942053753` in [PROJECT-STATUS](PROJECT-STATUS.md) (`0.124.1`), names the committed December 30 live decision line (`bc4ba0f`), and states in [MILESTONES](MILESTONES.md) (`0.17.1`) how to clone the tag so that the local `main` branch exists. The preprint deposit still needs design-authority approval.

## CHG-20261231-005

```yaml
id: "CHG-20261231-005"
date: "2026-12-31"
author: "Ingo Giebel"
category: "release"
scope:
  - "docs/MILESTONES.md"
  - "docs/PROJECT-STATUS.md"
  - "docs/showcase"
breaking: false
```

Records formal design-authority acceptance of Milestone `M5` on `2026-12-31` (`9711c2a7a7263387f2c4c9b06248c9273ade3590` in [acceptance.json](showcase/acceptance.json), peer-approved candidate `1db5f42ee0ca2450296844fbf4b97cc95dbf05bd`), marks `M5` and release `2.2.0` (`v2.2.0`) as `released` in [MILESTONES](MILESTONES.md) (`0.17.0`) and [PROJECT-STATUS](PROJECT-STATUS.md) (`0.124.0`), promotes [M5.html](showcase/M5.html) to `accepted`, and activates Milestone `M6` (*Standalone preprint archival deposit and submission*).

## CHG-20261231-004

```yaml
id: "CHG-20261231-004"
date: "2026-12-31"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
  - "docs/CHANGELOG.md"
breaking: false
```

Updates [PROJECT-STATUS](PROJECT-STATUS.md) (`0.123.13`) and `CHG-20261231-001` with the measured `97.93%` Python line coverage across `370` tests in `programs/python`, and records [OI-20261231-01-guard-finished-year-live-feeds-against-stale-truncation](../open-items/OI-20261231-01-guard-finished-year-live-feeds-against-stale-truncation.md) (`2` open items, `0` register problems).

## CHG-20261231-003

```yaml
id: "CHG-20261231-003"
date: "2026-12-31"
author: "Ingo Giebel"
category: "release"
scope:
  - "docs/PROJECT-STATUS.md"
  - "docs/CHANGELOG.md"
  - "reviews/README.md"
  - "reviews/review-20261227-01-action-plan.md"
  - "reviews/review-20261227-01.md"
  - "reviews/review-20261228-01-action-plan.md"
  - "reviews/review-20261228-01.md"
  - "reviews/review-20261228-02-action-plan.md"
  - "reviews/review-20261228-02.md"
  - "reviews/review-20261229-01-action-plan.md"
  - "reviews/review-20261229-01.md"
  - "reviews/review-20261230-01.md"
  - "reviews/review-20261230-02.md"
breaking: false
```

Removes the completed reviews and action plans before the release tag. Git history retains the files. Links to them in `PROJECT-STATUS.md` and this changelog are now code spans.

## CHG-20261231-002

```yaml
id: "CHG-20261231-002"
date: "2026-12-31"
author: "Ingo Giebel"
category: "release"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records the `2.2.0` release candidate, not tagged and not accepted as of the edition date. `PROJECT-STATUS.md` names the candidate and its edition date.

## CHG-20261231-001

```yaml
id: "CHG-20261231-001"
date: "2026-12-31"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
  - "reviews/review-20261230-02.md"
breaking: false
```

Closes `review-20261230-02` (`0.3.0`, all `9` findings `F-01`–`F-09` verified through `9711c2a`) and updates [PROJECT-STATUS](PROJECT-STATUS.md) (`0.123.11`) with the `893` Rust tests (`97.24%` line coverage), `1,943/1,943` change-scoped mutants across `26` policy scopes since `v2.1.0`, `369` Python tests (`97.93%` coverage), `23` live tests, and the committed December 28 and 29, 2026 live decision lines.

## CHG-20261230-003

```yaml
id: "CHG-20261230-003"
date: "2026-12-30"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
  - "docs/MILESTONES.md"
  - "reviews/README.md"
  - "reviews/review-20261228-01.md"
  - "reviews/review-20261228-01-action-plan.md"
  - "reviews/review-20261230-02.md"
breaking: false
```

Links the draft M5 showcase and records hosted Linux verification for `F-03` and `AP-08` of `review-20261228-01`. Documents the two-hour UTC default for `F-07` of `review-20261230-02`. Clarifies Rust selection, deterministic backtest renders, edition dates, captions, and release-candidate wording in the `2.2.0` checklist.

## CHG-20261230-002

```yaml
id: "CHG-20261230-002"
date: "2026-12-30"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/ATTRIBUTIONS.md"
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records the `CC-BY-4.0` license of the manuscript and completes the vendored third-party record in `docs/ATTRIBUTIONS.md` (`0.3.0`, `F-09` of `review-20261230-02`), with the license notice of the Sobol direction numbers. Corrects the Round 18 window range to `W ∈ [5, 756]` and names paper `0.21.0` in `docs/PROJECT-STATUS.md` (`0.123.9`).

## CHG-20261230-001

```yaml
id: "CHG-20261230-001"
date: "2026-12-30"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/MILESTONES.md"
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Fixes the nested code-span delimiter in step 2 of the `2.2.0` release checklist in `docs/MILESTONES.md` (`0.16.2`, `F-01` of `review-20261230-01`) and updates `docs/PROJECT-STATUS.md` (`0.123.8`) with the `2026-12-30` paper edition (`paper/README.md` `0.20.3`), current test counts (`865/865` Rust tests, `317/317` Python tests, `21/21` live tests), `review-20261230-01`, and passing hosted runs `52620318961` (`78a3e34`) and `52644990185` (`30c2fff`).

## CHG-20261229-006

```yaml
id: "CHG-20261229-006"
date: "2026-12-29"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updates `docs/PROJECT-STATUS.md` (`0.123.7`) with the current post-`review-20261229-01` verification counts (`864/864` Rust tests at `97.14%` line coverage across `75,682` lines, `316/316` Python tests at `97.82%` coverage across `3,898` statements, and `21/21` live tests), records the committed December 28, 2026 live decision line and receipt, and links `review-20261229-01` (`AP-01`–`AP-07`, `D-01`–`D-03` Option A) and passing hosted runs `52528711040` (`80d4b48`) and `52609335351` (`7be3ab0`).

## CHG-20261229-005

```yaml
id: "CHG-20261229-005"
date: "2026-12-29"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/MILESTONES.md"
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Completes steps 2, 6, and 7 of the `2.2.0` release checklist in `docs/MILESTONES.md` (`0.16.1`: four-place edition-date synchronization, concise `2.2.0` RC Table 1 wording, `paper/CHANGELOG.md` and `programs/rust/CHANGELOG.md` entries, removal of completed review and action-plan records with conversion of remaining review links into code spans, and pre- versus post-tag `SKIPPED release tag annotation and tagged version` verification), shortens the `M5` Table 1 summary in `docs/PROJECT-STATUS.md` (`0.123.5`) for `DOC-021` release-candidate headroom, and adds the deep-lane plan test (`cargo-mutants`) to its hosted omitted-check list.

## CHG-20261229-004

```yaml
id: "CHG-20261229-004"
date: "2026-12-29"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Synchronizes `docs/PROJECT-STATUS.md` (`0.123.4`) with the `2026-12-29` `183`-page working-paper build (`paper` `0.20.2`, `837` accepted index marks), updated test and coverage counts (`858/858` Rust tests at `97.14%`, `298/298` Python tests at `97.82%`, `17/17` live tests), `review-20261228-02` remediation status (`AP-01`–`AP-08`), and the passing hosted GitHub Actions run (`52505002056` on `9f0c880`) alongside the expected failing deliberate-error probe (`52505423465` on `93f844e`).

## CHG-20261229-003

```yaml
id: "CHG-20261229-003"
date: "2026-12-29"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Replaces the stale workflow-enablement note in `docs/PROJECT-STATUS.md` (`0.123.3`) with the active GitHub Actions status, the six SHA-256-verified Linux x86-64 tool pins (`rust 1.100.1`, `gitleaks 8.30.1`, `typos 1.53.0`, `shellcheck 0.12.0`, `taplo 0.10.0`, and `uv 0.14.0`), and the checks omitted on the hosted runner.

## CHG-20261229-002

```yaml
id: "CHG-20261229-002"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "docs/MILESTONES.md"
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Lists the version, replay, figure, manuscript, metadata and verification steps for a clean `2.2.0` release commit before tagging. Names the checks unavailable on the hosted runner and updates the paper README version in the current inventory.

## CHG-20261229-001

```yaml
id: "CHG-20261229-001"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updates the Round 20 summary in `docs/PROJECT-STATUS.md` to report the empirical 32-tick settling and saturating-divisive-normalization speed result across all tested variants.

## CHG-20261228-003

```yaml
id: "CHG-20261228-003"
date: "2026-12-28"
author: "Ingo Giebel"
category: "fix"
scope:
  - "docs/MILESTONES.md"
  - "docs/PROJECT-STATUS.md"
  - "docs/SOFTWARE.md"
breaking: false
```

Separates pre-tag validation from the three clean-clone checks in `M6`. Reports the re-audit, pending hosted run, corrected Round 14 and Round 20 results and current edition counts. Documents the optional PyTorch replay dependency.

## CHG-20261228-002

```yaml
id: "CHG-20261228-002"
date: "2026-12-28"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updates [PROJECT-STATUS](PROJECT-STATUS.md) (`0.122.0`) for the completion of `review-20261227-01` (`47/47` findings, `9/9` decisions, `10/10` action packages `AP-01`–`AP-10`), synchronizing `836/836` Rust tests (`97.12%` line coverage), `129/129` Python tests (`97.85%` four-module coverage), `852` provenance files (`340` Python scripts), `1,186` active `literature/` records, `157/157` cited BibTeX entries, and the `181`-page `paper.pdf` (`128` governed vector figure pairs).

## CHG-20261228-001

```yaml
id: "CHG-20261228-001"
date: "2026-12-28"
author: "Ingo Giebel"
category: "fix"
scope:
  - "docs/MILESTONES.md"
  - "docs/SOFTWARE.md"
breaking: false
```

Clarifies pre-release `2.2.0-alpha.1` versus `v2.2.0` tag and cited-path parity enforcement by `release_seal_gate.rs` in `M5` and `M6` of [MILESTONES](MILESTONES.md) (`0.14.0`), and records `SW-19` (`poppler` `26.12.0` for `pdftotext`/`pdfinfo`) in [SOFTWARE](SOFTWARE.md) (`0.5.0`).

## CHG-20261227-004

```yaml
id: "CHG-20261227-004"
date: "2026-12-27"
author: "Ingo Giebel"
category: "fix"
scope:
  - "docs/SOFTWARE.md"
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Adds `SW-15` (`python` `3.14.11`), `SW-16` (`uv`), `SW-17` (`openpyxl` `3.1.5`), and `SW-18` (`osv-scanner`) records to [SOFTWARE](SOFTWARE.md) (`0.4.0`), and replaces "pre-registered" wording with "planned before the run" plus the four-rule main-test count summary in [PROJECT-STATUS](PROJECT-STATUS.md).

## CHG-20261227-003

```yaml
id: "CHG-20261227-003"
date: "2026-12-27"
author: "Ingo Giebel"
category: "fix"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updates [PROJECT-STATUS](PROJECT-STATUS.md) (`0.120.1`) to reflect all `52` remediated abstract-provenance descriptions in `literature/` (`0.6.5`).

## CHG-20261227-002

```yaml
id: "CHG-20261227-002"
date: "2026-12-27"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updates [PROJECT-STATUS](PROJECT-STATUS.md) (`0.120.0`) to record the `159`-page `paper.pdf`, `110` governed vector figures (`study-104`–`study-106`), `134` BibTeX entries (`132` cited), and dedicated Appendix F (`#sec-app-coupled-nn`) on the Round 20 safe-Rust coupled cyclic dual-network experiment.

## CHG-20261227-001

```yaml
id: "CHG-20261227-001"
date: "2026-12-27"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records linear M5 Wave-2/Wave-3 integration of Rounds 18–20 (`0/22` primary tests passed; `0/42` across Rounds 15–20), independent second-program audits (`recalc18.py`, `recalc19.py`, `recalc20.py`), safe-Rust coupled cyclic dual-NN workspace modules (`823/823` tests passing at `97.14%` line coverage across `73,247` lines), `847` provenance files (`337` Python scripts, `32` verified unchanged plan seals, `KNOWN-ISSUES.md` through entry `166`), the `148`-page `paper.pdf` with `S18`–`S23` synthesis table, and the expanded `23`-stage, `2,487`-row (`25/338` main tests, `7.40%`) [supplementary](../supplementary/README.md) catalog in [PROJECT-STATUS](PROJECT-STATUS.md) (`0.119.0`).

## CHG-20261226-001

```yaml
id: "CHG-20261226-001"
date: "2026-12-26"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records publication of Rounds 15–17 (`0/20` primary tests passed, independent second-program recalculations `recalc15.py`–`recalc17.py`, `795` provenance files, `317` scripts), the 42-plate neural field guide (`study-62-atlas`–`study-103-atlas`, `147`-page `paper.pdf`), and the expanded `20`-stage, `2,465`-row (`25/316` main tests) nine-sheet [supplementary](../supplementary/README.md) catalog in [PROJECT-STATUS](PROJECT-STATUS.md) (`0.118.0`).

## CHG-20261225-010

```yaml
id: "CHG-20261225-010"
date: "2026-12-25"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records publication of the `17`-stage, `2,445`-row [supplementary](../supplementary/README.md) multi-sheet Excel and CSV model-outcomes catalog in [PROJECT-STATUS](PROJECT-STATUS.md) (`0.117.0`).

## CHG-20261225-009

```yaml
id: "CHG-20261225-009"
date: "2026-12-25"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updates [PROJECT-STATUS](PROJECT-STATUS.md) (`0.116.0`) to record completion and publication of Track `M5.2` (Round 14 coupled simulation realism repair, `2 x 2` + `10,000`-path diagnostic `r2` ablation, untouched December 7–24, 2026 post-`M3` holdout, standalone `recalc14.py` second-program check, plates `60`–`61`, and `124`-page manuscript update) and advance Track `M5.3` prospective live evaluation as the active next step.

## CHG-20261225-008

```yaml
id: "CHG-20261225-008"
date: "2026-12-25"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updates [PROJECT-STATUS](PROJECT-STATUS.md) (`0.115.0`) to mark Track `M5.1` (Round 13 / Strategy test 9 exogenous macro-credit study and independent recalculation) completed and published as a negative finding and advance Track `M5.2` (coupled simulation realism repairs) as active.

## CHG-20261225-007

```yaml
id: "CHG-20261225-007"
date: "2026-12-25"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updates [PROJECT-STATUS](PROJECT-STATUS.md) (`0.114.0`) to record the `2.2.0-alpha.1` workspace opening for Milestone `M5` and completion of Actions 4 and 5 (`4/5`) of `OI-20261223-01`.

## CHG-20261225-006

```yaml
id: "CHG-20261225-006"
date: "2026-12-25"
author: "Ingo Giebel"
category: "release"
scope:
  - "docs/MILESTONES.md"
  - "docs/PROJECT-STATUS.md"
  - "docs/showcase"
breaking: false
```

Records formal acceptance of `M3` and `M4` at `2071fa255fde02072ea629f71e33d463006f8831` in [acceptance.json](showcase/acceptance.json), promotes [M3](showcase/M3.html), [M4](showcase/M4.html), and [showcase](showcase/README.md) (`0.9.0`) to `accepted`, marks `v2.1.0`, `M3`, and `M4` as `released` on `2026-12-25`, and activates Milestone `M5` toward `v2.2.0` in [MILESTONES](MILESTONES.md) (`0.13.0`) and [PROJECT-STATUS](PROJECT-STATUS.md) (`0.113.0`).

## CHG-20261225-005

```yaml
id: "CHG-20261225-005"
date: "2026-12-25"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/showcase"
breaking: false
```

Corrects the February 17 fee controls in [M3](showcase/M3.html) and the Round 12 protection `p`-value attribution and Appendix A lesson count wording in [M4](showcase/M4.html), preserving binding to `2071fa255fde02072ea629f71e33d463006f8831`.

## CHG-20261225-004

```yaml
id: "CHG-20261225-004"
date: "2026-12-25"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
  - "docs/showcase"
breaking: false
```

Updates and rebinds the draft [M3](showcase/M3.html) and [M4](showcase/M4.html) showcases to candidate revision `2071fa255fde02072ea629f71e33d463006f8831` and records that binding in [PROJECT-STATUS](PROJECT-STATUS.md) (`0.112.0`).

## CHG-20261225-003

```yaml
id: "CHG-20261225-003"
date: "2026-12-25"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/MILESTONES.md"
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updates [MILESTONES](MILESTONES.md) (`0.12.1`, aligning `M3` `planned_completion` to `2026-12-27`) and [PROJECT-STATUS](PROJECT-STATUS.md) (`0.111.0`, canonical `github.com/ingo-giebel/powsec-models` links, recompiled `paper.pdf` digest, `15`-section textbook, `146`-entry index, `117`/`119` bibliography counts, simple-benchmark controls, and ten-architecture taxonomy).

## CHG-20261225-002

```yaml
id: "CHG-20261225-002"
date: "2026-12-25"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
  - "docs/showcase"
breaking: false
```

Updates and rebinds the draft [M3](showcase/M3.html) and [M4](showcase/M4.html) showcases to candidate revision `747811c23d0b61eceeed4a294a81069d43e2f88e` and records that binding in [PROJECT-STATUS](PROJECT-STATUS.md) (`0.110.0`).

## CHG-20261225-001

```yaml
id: "CHG-20261225-001"
date: "2026-12-25"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/MILESTONES.md"
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Synchronizes [PROJECT-STATUS](PROJECT-STATUS.md) (`0.109.0`) through Round 12 and the December 24, 2026 thirteen-strategy live-record receipt, decouples external preprint deposit from the `v2.1.0` pre-trade freeze, and extends [MILESTONES](MILESTONES.md) (`0.12.0`) with the provisional post-`v2.1.0` roadmap: `M5` (`v2.2.0`) exogenous macro-credit signals for self-rebuilding networks and prospective live evaluation, `M6` standalone Zenodo/arXiv preprint publication, and `M7`–`M8` technical community report series.

## CHG-20261223-007

```yaml
id: "CHG-20261223-007"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
  - "docs/showcase"
breaking: false
```

Records in [PROJECT-STATUS](PROJECT-STATUS.md) (`0.108.0`) that the design authority did not accept `M3` and `M4` on December 23, 2026 and that both are under revision. The milestone pages are redesigned.

## CHG-20261223-006

```yaml
id: "CHG-20261223-006"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "docs"
breaking: false
```

Regenerates the three module-dependent standards for the Python publication helper.

## CHG-20261223-005

```yaml
id: "CHG-20261223-005"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
  - "docs/showcase/M4.html"
  - "docs/showcase/README.md"
  - "docs/showcase/M4/README.md"
  - "docs/showcase/M4/CHANGELOG.md"
breaking: false
```

Adds the draft [M4 showcase](showcase/M4.html) with its asset notes to the [showcase index](showcase/README.md) and corrects section 1.2 of [PROJECT-STATUS](PROJECT-STATUS.md) (`0.107.0`), which still listed both second-round re-reviews as open although both returned `APPROVE` on 2026-12-23. The page stays a draft until the design authority accepts `M3` and `M4`; the reviewed showcases `M0` to `M3` are unchanged.

## CHG-20261223-004

```yaml
id: "CHG-20261223-004"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updates [PROJECT-STATUS](PROJECT-STATUS.md) (`0.106.0`) to `in-progress` with `1/5` completed actions in [OI-20261223-01-post-v2-1-0-release-seal-gate-and-showcase-followups](../open-items/OI-20261223-01-post-v2-1-0-release-seal-gate-and-showcase-followups.md) after closing the killer-binding check of the mutation carry-forward audit; no reviewed artifact changes.

## CHG-20261223-003

```yaml
id: "CHG-20261223-003"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updates [PROJECT-STATUS](PROJECT-STATUS.md) (`0.105.0`) with both approved independent exact-revision re-reviews of `M3` and the standalone `M4` manuscript at 44a3598cdeef8a159e702a8c96cb58ec8faaed3f and bundle 6ca80a715bca7d64a457f741eac3478bf41bf2c6 (`0 P0 / 0 P1 / 0 P2 / 0 P3` from both review lanes), the open item for the five nonblocking reviewer notes, and design-authority acceptance as the next step.

## CHG-20261223-002

```yaml
id: "CHG-20261223-002"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
  - "docs/showcase"
breaking: false
```

Rebinds the draft [M3 showcase](showcase/M3.html) to candidate revision 44a3598cdeef8a159e702a8c96cb58ec8faaed3f and updates [PROJECT-STATUS](PROJECT-STATUS.md) (`0.104.0`) with the `2.1.0` crate version and re-sealed report digests, the `release_seal_gate` integration suite (787 passing test executions: 740 unit and integration tests plus 47 doctests; 97.10% line coverage across 70,373 lines; 92.28% function coverage across 3,434 functions), the `4,645` final-tree plus `3,092` carried-forward mutation composition with all `238` weakly bound carried kills re-run and caught, and the corrected Figure 1 panel description.

## CHG-20261223-001

```yaml
id: "CHG-20261223-001"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
  - "docs/showcase"
breaking: false
```

Publishes the draft [M3 showcase](showcase/M3.html) bound to candidate revision `f2032933626de8c37db35c61d4194c1c424a4611` and updates [PROJECT-STATUS](PROJECT-STATUS.md) (`0.103.0`) with complete `25/25`-scope `--changed-since v2.0.0` `cargo-mutants` qualification (`7,737/7,737` mutants: `7,063` caught, `674` unviable, `0` missed, `0` timeouts) and `12/12` byte-identical fresh-clone `powsec-cli backtest` replay verification.

## CHG-20261222-010

```yaml
id: "CHG-20261222-010"
date: "2026-12-22"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updates [PROJECT-STATUS](PROJECT-STATUS.md) (`0.92.0`) to separate frozen repository tag `v1.2.0` (`dc836b1`), software `v1.1.0` (`DOI: 10.5281/zenodo.18673975`), and Zenodo preprint `v1.1.0` (`DOI: 10.5281/zenodo.18675186`, preprint Concept `DOI: 10.5281/zenodo.18675185`), record Pillar 2 epoch false-alarm counts (`10` and `5`), and synchronize `CONCEPT.md` `0.6.7`.

## CHG-20261222-009

```yaml
id: "CHG-20261222-009"
date: "2026-12-22"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updates [PROJECT-STATUS](PROJECT-STATUS.md) (`0.90.0`) with the latest Gate `M3.4` test, line-coverage, and change-scoped `cargo-mutants` qualification totals (`723` passing Rust test executions, `96.79%` line coverage across `67,778` lines, and `91.98%` function coverage across `3,303` functions).

## CHG-20261222-008

```yaml
id: "CHG-20261222-008"
date: "2026-12-22"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updates [PROJECT-STATUS](PROJECT-STATUS.md) (`0.89.0`) with the latest Gate `M3.4` test, line-coverage, and change-scoped `cargo-mutants` qualification totals (`710` passing Rust test executions, `96.69%` line coverage across `67,049` lines, and `91.88%` function coverage across `3,264` functions).

## CHG-20261222-007

```yaml
id: "CHG-20261222-007"
date: "2026-12-22"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updates [PROJECT-STATUS](PROJECT-STATUS.md) (`0.88.0`) with the latest Gate `M3.4` test, line-coverage, and change-scoped `cargo-mutants` qualification totals (`653` passing Rust test executions, `96.18%` line coverage across `65,145` lines, and `90.64%` function coverage across `3,152` functions).

## CHG-20261222-006

```yaml
id: "CHG-20261222-006"
date: "2026-12-22"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updates [PROJECT-STATUS](PROJECT-STATUS.md) (`0.87.0`) with the latest Gate `M3.4` test, line-coverage, and change-scoped `cargo-mutants` qualification totals (`631` passing Rust test executions, `96.04%` line coverage across `63,926` lines, `17/25` `--changed-since v2.0.0` scopes sealed with `0` missed and `0` timeouts, and `legacy-matching`, `dataset`, `consensus`, and `stage0` remediated and delta-verified at `0` missed).

## CHG-20261222-005

```yaml
id: "CHG-20261222-005"
date: "2026-12-22"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updates [PROJECT-STATUS](PROJECT-STATUS.md) (`0.86.0`) with the latest Gate `M3.4` test, line-coverage, and change-scoped `cargo-mutants` qualification totals (`611` passing Rust test executions, `95.85%` line coverage across `63,849` lines, `17/25` `--changed-since v2.0.0` scopes sealed with `0` missed and `0` timeouts including `ablation` `364/364`, and `legacy-matching`, `dataset`, and `consensus` remediated and delta-verified at `0` missed).

## CHG-20261222-004

```yaml
id: "CHG-20261222-004"
date: "2026-12-22"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updates [PROJECT-STATUS](PROJECT-STATUS.md) (`0.85.0`) with the latest Gate `M3.4` test, line-coverage, and change-scoped `cargo-mutants` qualification totals (`591` passing Rust test executions, `95.85%` line coverage across `63,771` lines, `17/25` `--changed-since v2.0.0` scopes verified with `0` missed and `0` timeouts plus `ablation` and `dataset` remediated) and aligns section 2 next steps with the delivered `powsec-cli backtest` and `M4` manuscript baseline.

## CHG-20261222-003

```yaml
id: "CHG-20261222-003"
date: "2026-12-22"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/MILESTONES.md"
  - "docs/SOFTWARE.md"
breaking: false
```

Expands the `M3.4` evidence checklist and distinguishes peer review, milestone acceptance, tagging, and publication. Records observed nextest, Quarto, XeLaTeX, and SVG conversion tools without new pins.

## CHG-20261222-002

```yaml
id: "CHG-20261222-002"
date: "2026-12-22"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updates [PROJECT-STATUS](PROJECT-STATUS.md) (`0.84.0`) to record the Gate `M3.4` batch-2 `dataset_series` and Stage 0 test boundary remediations (`481` passing Rust test executions, `93.31%` line coverage across `59,261` lines) and clean `--changed-since v2.0.0` `cargo-mutants` qualification across `16/25` workspace scopes (`0` missed, `0` timeouts).

## CHG-20261222-001

```yaml
id: "CHG-20261222-001"
date: "2026-12-22"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updates [PROJECT-STATUS](PROJECT-STATUS.md) (`0.83.0`) to record the Gate `M3.4` batch-1 change-scoped mutation remediations, liveness bounds, diagnostic invariant tests (`475` passing Rust test executions, `93.28%` line coverage across `59,121` lines), and empty-catalog handling in `check-deep.sh`.

## CHG-20261221-009

```yaml
id: "CHG-20261221-009"
date: "2026-12-21"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updates `docs/PROJECT-STATUS.md` (`0.82.0`) to record delivery of the Gate `M3.4` property-based verification suite (`m34_backtest_properties.rs`, `458` passing workspace tests), concretely affected-suite routing in `configuration/mutation-policy.json`, and completion of the standalone `M4` `v2.1.0` follow-up manuscript (`28`-page `paper.pdf` with empirical backtest tables, Shapley attributions, early-warning classification metrics, and vector figures `paper/figures/fig1`–`fig4.{svg,pdf}`).

## CHG-20261221-008

```yaml
id: "CHG-20261221-008"
date: "2026-12-21"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updates Gate `M3.4` in `docs/PROJECT-STATUS.md` (`0.81.0`) to record delivery of `powsec-cli backtest`, `backtest-policy.{schema.json,json}`, SHA-256-sealed JSON/CSV scorecards, and four deterministic Okabe-Ito vector SVG figures (`448` passing workspace tests, `34` production `.rs` files covered by `mutation-policy.json`).

## CHG-20261221-007

```yaml
id: "CHG-20261221-007"
date: "2026-12-21"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/MILESTONES.md"
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Advances Milestone `M4` `planned_start` to `2026-12-21` (parallel manuscript preparation alongside `M3` toward `v2.1.0`, keeping `M3` as the sole `Current`/`in-progress` milestone per `DOC-051`) and updates Gate `M3.4` in `docs/MILESTONES.md` (`0.10.0`) and `docs/PROJECT-STATUS.md` (`0.80.0`) to specify change-scoped and affected-test `cargo-mutants` qualification (`--changed-since v2.0.0` via `configuration/mutation-policy.json` atop the `3,693/3,693` `v2.0.0` baseline, reserving full `--workspace` sweeps for major releases).

## CHG-20261221-006

```yaml
id: "CHG-20261221-006"
date: "2026-12-21"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Marks Milestone `M3` Gate `M3.3` delivered in `docs/PROJECT-STATUS.md` (`0.79.0`) upon completion of Slice `3b` operational early-warning indicator validation (`powsec_core::early_warning`, `436/436` workspace tests passing at `93.86%` line coverage across `49,661` lines) and promotes Gate `M3.4` (`powsec-cli backtest`, JSON/CSV scorecards and vector SVGs, clean-tree `cargo-mutants`, `M3` showcase, and peer reviews) to immediate priority #1.

## CHG-20261221-005

```yaml
id: "CHG-20261221-005"
date: "2026-12-21"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records Milestone `M3` Gate `M3.3` Slice `3a` (`powsec_core::ablation` matched-stream leave-one-out, pairwise, and exact 5-player Shapley ablation runner, `418/418` workspace tests passing) in `docs/PROJECT-STATUS.md` and advances immediate priority #1 to Gate `M3.3` Slice `3b` operational early-warning indicator validation.

## CHG-20261221-004

```yaml
id: "CHG-20261221-004"
date: "2026-12-21"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Marks Milestone `M3` Gate `M3.2` delivered upon integration of the 12-row `CONCEPT.md` Table 3 out-of-sample scorecard evaluator (`powsec_core::scorecard`), streaming `Sha256Stream` producer seals, and verified empirical evaluation tests (`392/392` workspace tests passing at `94.52%` line coverage across `40,749` lines), advancing immediate priority #1 to Gate `M3.3` matched-stream ablations and early-warning indicators.

## CHG-20261221-003

```yaml
id: "CHG-20261221-003"
date: "2026-12-21"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records delivery of the deterministic parallel `M3` Regime 2 conditioned coupled hindcast runner (`powsec_core::hindcast`) and supporting `stage0`, `orchestrator`, and `scenario` replay-provenance hooks (`373/373` workspace tests passing at `96.76%` line coverage across `34,188` lines), narrowing the remaining Gate `M3.2` scope to the 12-row `CONCEPT.md` Table 3 scorecard evaluator.

## CHG-20261221-002

```yaml
id: "CHG-20261221-002"
date: "2026-12-21"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records delivery of the immutable `v1.2.0` curve-bin and scenario-row matchers (`powsec_core::legacy_matching`) for `CONCEPT.md` Table 3 Rows 9–12, including the `0..=8` complete 30-day Table 5 ETF-only empirical fixture (negative-day net ETF outflow magnitude and signed net outflow vs `70,000 BTC`, distinct from the full `v2.0` ETF-plus-basis hindcast, with the `22`-day remainder excluded and a separate synthetic `0..=9` month-9 `FBTC` ledger fixture; `342/342` workspace tests passing), narrowing the remaining Gate `M3.2` scope to 12-row Table 3 integration.

## CHG-20261221-001

```yaml
id: "CHG-20261221-001"
date: "2026-12-21"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records delivery of the manifest-verified Table 1, 2, 3, 4, and 6 daily evaluation series loaders (`powsec_core::dataset_series`) and the Table 4 `"stratum-v2-jd"` schema enum alignment fix, advancing the next-step queue to legacy curve/scenario mapping and 12-row Table 3 integration.

## CHG-20261220-003

```yaml
id: "CHG-20261220-003"
date: "2026-12-20"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records delivery of explicit M3 Gate M3.2 calendar-cadence verification (`powsec_core::cadence`), per-observation paired loss differences, and cadence-gated Newey–West HAC and stationary block-bootstrap inference, advancing the next-step queue to the remaining Table 1/2/4/6 evaluation series loaders and 12-row Table 3 integration.

## CHG-20261220-002

```yaml
id: "CHG-20261220-002"
date: "2026-12-20"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records delivery of the supplemental M3 dated CFTC Commitments of Traders release-evidence corpus, Table 5 ETF/CME adapter, and bit-exact settlement-session join verification, updating the remaining Gate M3.2 cadence and 12-row Table 3 integration steps.

## CHG-20261220-001

```yaml
id: "CHG-20261220-001"
date: "2026-12-20"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records delivery of the verified Table 3 listed-miner SEC filing adapter and updates remaining M3.2 source integration steps.

## CHG-20261218-001

```yaml
id: "CHG-20261218-001"
date: "2026-12-18"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records verified SEC treasury sale-window extraction and the remaining M3 source integration.

## CHG-20261217-007

```yaml
id: "CHG-20261217-007"
date: "2026-12-17"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records the release-gated pairing primitive and the remaining source, cadence, and scoring integration work.

## CHG-20261217-006

```yaml
id: "CHG-20261217-006"
date: "2026-12-17"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records delivery of the rank-agreement primitive and the remaining Table 3 integration work.

## CHG-20261217-005

```yaml
id: "CHG-20261217-005"
date: "2026-12-17"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records delivery of the mean-loss inference estimators and the remaining Gate `M3.2` integration work.

## CHG-20261217-004

```yaml
id: "CHG-20261217-004"
date: "2026-12-17"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records delivery of the paired RMSE, pinball, and exceedance primitives and the remaining Gate `M3.2` work.

## CHG-20261217-003

```yaml
id: "CHG-20261217-003"
date: "2026-12-17"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updates `docs/PROJECT-STATUS.md` (`0.65.0`) to record delivery of the Milestone `M3` Gate `M3.2` exact `256`-bit `pow.cpp` consensus header and height-aligned `BIP-110` (`NO_TIMEOUT`) historical replay module (`powsec-core::consensus`, `284/284` passing workspace tests, `97.78%` line coverage) and narrow the remaining Gate `M3.2` step to the `CONCEPT.md` Table 3 12-row scoring engine.

## CHG-20261217-002

```yaml
id: "CHG-20261217-002"
date: "2026-12-17"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updates `docs/PROJECT-STATUS.md` (`0.64.0`) to record completion of Milestone `M3` Gate `M3.1` (`powsec-core::legacy_v1` SHA-256-verified `v1.2.0` CSV reader, `configuration/ex-ante-bitcoin-20260217.json`, and pre-cutoff empirical calibration guard; `256/256` passing workspace tests, `97.72%` line coverage) and advance next steps to Gate `M3.2`.

## CHG-20261217-001

```yaml
id: "CHG-20261217-001"
date: "2026-12-17"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updates `docs/PROJECT-STATUS.md` (`0.63.0`) to record delivery of the Milestone `M3` Gate `M3.1` Regime 2 conditioned Stage 0 adaptive conjugate Poisson-Gaussian jump-posterior driver and regression suite (`239/239` passing workspace tests, `97.64%` line coverage).

## CHG-20261216-006

```yaml
id: "CHG-20261216-006"
date: "2026-12-16"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/MILESTONES.md"
  - "docs/PROJECT-STATUS.md"
  - "docs/showcase"
breaking: false
```

Records design-authority acceptance of Milestone `M2` at reviewed revision `668909e2b453d2eae5eb422bac3cb59566eb7771` (`docs/showcase/acceptance.json`, accepted `docs/showcase/M2.html`), marks release `v2.0.0` (`M1` + `M2`) released on `2026-12-16` in `docs/MILESTONES.md` (`0.9.0`) and `docs/PROJECT-STATUS.md` (`0.62.0`), and activates Milestone `M3` (*February-vs.-December 2026 ex-post backtest and early-warning indicators*, Gates `M3.1`–`M3.4`) toward `v2.1.0`.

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
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updates `docs/PROJECT-STATUS.md` (`0.59.0`) for the delta-3 IEEE-754 binary64 strict Sobol positive-increment certification (`CONCEPT.md` `0.6.5`, `SCENARIO-CONTRACT.md` `0.5.3`, `powsec-core` `0.10.0`, `229/229` passing tests, `97.51%` line coverage across `19,822` lines) ahead of clean-tree `scenario.rs` `cargo-mutants` re-qualification and `M2.html` refresh.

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

## CHG-20261215-008

```yaml
id: "CHG-20261215-008"
date: "2026-12-15"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updates `docs/PROJECT-STATUS.md` (`0.56.0`) to record completion of the Milestone `M2` delta-review regularisations across `concept/CONCEPT.md` (`0.6.4`), `concept/SCENARIO-CONTRACT.md` (`0.5.2`), `powsec-core` (`0.9.0`), and `powsec-cli` (`0.4.0`) (`228/228` passing workspace tests, `97.50%` line coverage across `19,787` lines, `94.74%` function coverage, `724 / 10,000` [`7.24%`] corporate-equity wipeouts on the default `43.2M`-step Monte Carlo baseline and `6,184 / 65,536` [`9.436%`] across the `283.1M`-step default Sobol ensemble), ahead of clean-tree `check-deep.sh` re-qualification of `powsec-core/src/{scenario,engine5,orchestrator}.rs`, `docs/showcase/M2.html` refresh, and exact-revision delta acceptance re-reviews.

## CHG-20261215-007

```yaml
id: "CHG-20261215-007"
date: "2026-12-15"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
  - "docs/showcase/M2.html"
breaking: false
```

Refreshes and re-binds the draft Milestone `M2` showcase (`docs/showcase/M2.html`) to clean-tree post-remediation candidate revision `bfcd25c6868494889f0dea52dbbce2a943332811` (`224/224` passing workspace tests, `97.43%` line coverage across `19,033` lines, `94.54%` function coverage, uncapped `4,320`-step default `simulate` and `sobol` receipts, and `3,600/3,600` clean-tree 8-tuple column-span-bound mutants across all `18/18` workspace Rust modules: `3,449` caught, `151` unviable, `0` missed, `0` timeouts, `0` tool errors) and updates `docs/PROJECT-STATUS.md` (`0.55.0`) to record active exact-revision architectural and mathematical/schema delta acceptance re-reviews.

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

Updates `docs/PROJECT-STATUS.md` (`0.54.0`) to record completion of the Milestone `M2` equation and prior-art guardrail scope remediation across `concept/CONCEPT.md` (`0.6.3`), `concept/PRIOR-ART-EVALUATION.md` (`0.6.0`), `powsec-core` (`0.8.0`), and `powsec-cli` (`0.3.0`) (`224/224` workspace tests passing, `94.54%` function coverage and `97.43%` line coverage across `19,033` lines, full `4,320`-step baseline `simulate` and `sobol` completion), ahead of clean-tree `check-deep.sh` re-qualification of the `4` modified Rust modules, `docs/showcase/M2.html` refresh, and exact-revision delta acceptance re-reviews.

## CHG-20261215-005

```yaml
id: "CHG-20261215-005"
date: "2026-12-15"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updates `docs/PROJECT-STATUS.md` (`0.53.0`) to record clean-tree `check-deep.sh` (`0.2.0`) `HEAD` + `HEAD^{tree}` + 8-tuple column-span `.tree-binding.json` qualification across the remaining `11` workspace Rust modules (`2,422/2,422` mutants: `2,346` caught, `76` unviable) at `ac5c86953a03dace8762661bf6073f7850de4751` (`tree 623aec019c6bb8ad6c8006466b5bac4413ad87af`, `dirty: false`), completing contemporaneous exact-tree mutation qualification across all `18/18` workspace Rust modules (`3,588/3,588` unique column-span-bound mutants: `3,437` caught, `151` unviable, `0` missed, `0` timeouts, `0` tool errors across all `65` SHA-256-verified Rust/shell/configuration files), leaving only the pending design-authority decisions on `CONCEPT.md` §2.7 corporate-equity wipeout and `PRIOR-ART-EVALUATION.md` §4 guardrail scope alignment plus the subsequent `docs/showcase/M2.html` refresh and delta re-reviews open.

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

Updates `docs/PROJECT-STATUS.md` (`0.52.0`) to record completion and clean-tree `1,166/1,166` `cargo-mutants` re-qualification (`3,588/3,588` cumulative across `18/18` modules; `217/217` tests, `94.44%` function / `97.38%` line coverage) of the Milestone `M2` loader, Sobol variance, `libm` determinism, trajectory error-context, `RunProvenance::policy_sha256`, and `check-deep.sh` tree-binding fixes, leaving the pending design-authority decisions on `CONCEPT.md` §2.7 corporate-equity wipeout and `PRIOR-ART-EVALUATION.md` §4 guardrail scope alignment plus the subsequent `docs/showcase/M2.html` refresh and delta re-reviews clearly tracked.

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

Records the verified Milestone `M2` exact-revision architectural and mathematical/schema acceptance-review findings (`CHANGES REQUESTED` on `3f0dea8` and `0f03681`) and two-track remediation plan in `docs/PROJECT-STATUS.md` (`0.51.0`). Candidate code, frozen `M1` dataset pins, showcase binding, `acceptance.json`, and release tag `v1.3.0` are unchanged.

## CHG-20261215-002

```yaml
id: "CHG-20261215-002"
date: "2026-12-15"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records the active Milestone `M2` exact-revision architectural and mathematical/schema peer-review requests for candidate implementation `3f0dea8` and rebound draft showcase `0f03681` in `docs/PROJECT-STATUS.md` (`0.50.0`). Both verdicts are pending; the candidate, showcase binding, acceptance registry, and release tag (`v1.3.0`) are unchanged.

## CHG-20261215-001

```yaml
id: "CHG-20261215-001"
date: "2026-12-15"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
  - "docs/showcase/M2.html"
breaking: false
```

Re-binds the draft Milestone `M2` showcase (`docs/showcase/M2.html`) to frozen `18/18`-module post-mutation candidate revision `3f0dea8cd5cff58b16aa12859d4884ae9d2afb87` (`205/205` tests, `97.28%` line coverage across `18,060` lines, `3,542/3,542` qualified mutants with `0` missed and `0` timeouts) and updates `docs/PROJECT-STATUS.md` (`0.49.0`) ahead of independent exact-revision peer reviews.

## CHG-20261213-007

```yaml
id: "CHG-20261213-007"
date: "2026-12-13"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records full completion of Milestone `M2` Gate `M2.3` in `powsec-core` (`stage0`, `engine2`, `engine5`, `orchestrator`, and `tests/m23_coupled_orchestrator.rs`; `90/90` unit tests, `7/7` coupled integration tests, `16/16` doctests, `99.24%` function / `95.55%` line coverage across `9,689` lines) and advances Gate `M2.4` to the active implementation priority.

## CHG-20261213-006

```yaml
id: "CHG-20261213-006"
date: "2026-12-13"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records full completion of Milestone `M2` Gate `M2.2` in `powsec-core` (`rng`, `engine1`, `engine3`, `engine4`, and `tests/m22_coupled_pipeline.rs`; `64/64` unit tests, `2/2` coupled integration tests, `9/9` doctests, `99.64%` function / `94.54%` line coverage) and advances Gate `M2.3` to the active implementation priority.

## CHG-20261213-005

```yaml
id: "CHG-20261213-005"
date: "2026-12-13"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records full completion of Milestone `M2` Gate `M2.1` in `powsec-core` (`scenario_schema` and `scenario` `171`-parameter loader, canonical routing/nominal share normalization, log-space Poisson tail truncation check, RFC 6901 `sobol_dimensions[]` resolution and chain-extremum image verification, and cross-field runtime invariant tests; `31/31` unit tests and `3/3` doctests) and advances Gate `M2.2` to the active implementation priority.

## CHG-20261213-004

```yaml
id: "CHG-20261213-004"
date: "2026-12-13"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/MILESTONES.md"
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Binds exact pinned dataset `schema_version` compatibility and Table 4 cross-record checks explicitly in the `docs/MILESTONES.md` Gate `M2.1` definition and records delivery of Gate `M2.1` Slice 1 (`powsec_core::{sha256, wire_json, dataset}`, `21/21` tests, `2` new Table 4 `0.4.0` negative control fixtures, and closure of `OI-20261213-01`).

## CHG-20261213-003

```yaml
id: "CHG-20261213-003"
date: "2026-12-13"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/MILESTONES.md"
  - "docs/PROJECT-STATUS.md"
  - "docs/showcase/M1.html"
  - "docs/showcase/README.md"
  - "docs/showcase/acceptance.json"
breaking: false
```

Records formal design-authority acceptance of Milestone `M1` on `2026-12-13` bound to reviewed revision `4606463d4a386360f42d27e2a2c947a41cb7ad9f`, promotes `docs/showcase/M1.html` to `accepted`, and activates Milestone `M2` (*Coupled Rust simulation engine and sensitivity suite*, Gates `M2.1`–`M2.4`) toward release `v2.0.0`.

## CHG-20261213-002

```yaml
id: "CHG-20261213-002"
date: "2026-12-13"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records both exact-revision architectural and mathematical/schema peer-review approvals on corrected `M1` evidence `4606463` and refreshed draft showcase `9628785`, links the three nonblocking post-`M1` `P3` follow-ups tracked in `open-items/OI-20261213-01-post-m1-dataset-loader-and-wording-followups.md`, and notes that `M1` awaits design-authority acceptance while keeping `docs/showcase/acceptance.json` and `v1.3.0` unchanged.

## CHG-20261213-001

```yaml
id: "CHG-20261213-001"
date: "2026-12-13"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records the third M1 delta review requests for the corrected evidence at `4606463` and refreshed draft showcase at `9628785`. Both verdicts are pending; the candidate, acceptance registry, and release are unchanged.

## CHG-20261212-007

```yaml
id: "CHG-20261212-007"
date: "2026-12-12"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
  - "docs/showcase/M1.html"
breaking: false
```

Records the refreshed draft at evidence revision `4606463` and separates the verified Table 4 correction from pending peer review and acceptance.

## CHG-20261212-006

```yaml
id: "CHG-20261212-006"
date: "2026-12-12"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records the Table 4 policy-field removal and revised pins. The showcase must be rebound before both reviewers assess the new candidate.

## CHG-20261212-005

```yaml
id: "CHG-20261212-005"
date: "2026-12-12"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records the mathematical/schema approval and the architectural finding on Table 4 filtering-policy provenance. The candidate, acceptance registry, and release are unchanged.

## CHG-20261212-004

```yaml
id: "CHG-20261212-004"
date: "2026-12-12"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records the second M1 delta review requests for the corrected evidence and refreshed showcase. Both verdicts are pending; the candidate, acceptance registry, and release are unchanged.

## CHG-20261212-003

```yaml
id: "CHG-20261212-003"
date: "2026-12-12"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
  - "docs/showcase/M1.html"
breaking: false
```

Records the refreshed M1 draft and its binding to `2c61711`. Both exact-revision re-reviews remain pending; no milestone decision or release changed.

## CHG-20261212-002

```yaml
id: "CHG-20261212-002"
date: "2026-12-12"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records the remaining nonblocking M1 review dispositions and makes the draft showcase refresh the next step before exact-revision re-review.

## CHG-20261212-001

```yaml
id: "CHG-20261212-001"
date: "2026-12-12"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Recorded the prior-art screening correction and its pending re-review. Remaining nonblocking dispositions and the draft showcase refresh precede re-review.

## CHG-20261211-005

```yaml
id: "CHG-20261211-005"
date: "2026-12-11"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records the Table 4 template provenance correction, removal of uptake assumptions from empirical inputs, and remaining delta review work. The draft showcase remains bound to the earlier revision.

## CHG-20261211-004

```yaml
id: "CHG-20261211-004"
date: "2026-12-11"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records the Table 5 release-time correction and remaining delta review work. The draft showcase remains bound to the earlier revision.

## CHG-20261211-003

```yaml
id: "CHG-20261211-003"
date: "2026-12-11"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records both M1 delta review verdicts and the remaining acceptance findings. The reviewed data, showcase, and acceptance registry are unchanged.

## CHG-20261211-002

```yaml
id: "CHG-20261211-002"
date: "2026-12-11"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records the integrated M1 showcase rebind and identifies independent delta reviews as the next gate.

## CHG-20261211-001

```yaml
id: "CHG-20261211-001"
date: "2026-12-11"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Records integration of the corrected M1 empirical freeze and both checksum pins. The draft showcase remains bound to the previous revision pending its refresh and independent delta reviews.

## CHG-20261210-002

```yaml
id: "CHG-20261210-002"
date: "2026-12-10"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Recorded verification of the draft Table 6 holdings replay. Index notices and interval sales remain pending; published data, manifest digests, and showcase binding are unchanged.

## CHG-20261210-001

```yaml
id: "CHG-20261210-001"
date: "2026-12-10"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Recorded verification of the draft Table 4 signaling-state and miner-template changes. The published snapshots, checksums, and showcase binding remain unchanged pending the combined vintage refresh.

## CHG-20261209-001

```yaml
id: "CHG-20261209-001"
date: "2026-12-09"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updated `docs/PROJECT-STATUS.md` (`0.15.0`) to record completion of the `M1` prior-art and specification acceptance-review remediation (`literature/` `0.4.0`, `concept/PRIOR-ART-EVALUATION.md` `0.5.0`, `concept/CONCEPT.md` `0.6.2`, `624` verified primary artifacts), clarify unique early-close (`9`), completed-epoch (`104`), index-event (`5` MSCI + `1` Nasdaq-100), and open-session (`985` open vs. `451` closed) counts, and queue the `data/` (`0.6.0`) and `docs/showcase/M1.html` remediation slice ahead of delta acceptance re-review.

## CHG-20261208-003

```yaml
id: "CHG-20261208-003"
date: "2026-12-08"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/showcase"
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Authored the draft Milestone `M1` showcase (`docs/showcase/M1.html`) bound to reviewed revision `0729fba052cdf57a59dfc8eb3b2c28071ea7b4dd`, with all ten chapters present, four inline SVG figures, the `15`-artifact checksum inventory, and scrubbed validation transcripts. Initialized `docs/showcase/M1/` and updated `docs/showcase/README.md` (`0.3.0`) and `docs/showcase/CHANGELOG.md` (`0.4.0`). Updated `docs/PROJECT-STATUS.md` (`0.14.0`) to record the assembled and verified `M1` showcase, the `731,152`-assertion dataset audit at `0729fba`, and the start of the final `M1` acceptance reviews.

## CHG-20261208-002

```yaml
id: "CHG-20261208-002"
date: "2026-12-08"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updated `docs/PROJECT-STATUS.md` (`0.13.0`) to record completion of the Milestone `M1` prior-art rubric/deduplication reconciliation (`1,161` domain prior-art records / `1,187` total active `literature/` records, `304` `Tier S`, `634` locally staged primary artifacts; `PRIOR-ART-EVALUATION.md` `0.4.0`) and the `731,150`-assertion point-in-time empirical dataset and schema boundary remediation (`data/` `0.5.0`), advancing `M1` to showcase assembly and milestone acceptance review.

## CHG-20261208-001

```yaml
id: "CHG-20261208-001"
date: "2026-12-08"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updated `docs/PROJECT-STATUS.md` (`0.12.0`) to record completion of the Milestone `M1` `2023–2026` point-in-time empirical dataset freeze in `data/` (`6` Draft 2020-12 table schemas, `12` frozen vintage snapshots across `2026-02-17T23:59:59Z` and `2026-12-06T23:59:59Z`, `2` SHA-256-pinned empirical provenance manifests, and `21` `ENG-036` validation fixtures) and advance `M1` to independent audit and showcase preparation.

## CHG-20261207-004

```yaml
id: "CHG-20261207-004"
date: "2026-12-07"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updated `docs/PROJECT-STATUS.md` (`0.11.2`) with the reconciled Milestone `M1` scientific prior-art counts (`2,635` unique works screened, `1,190` admitted domain prior-art records / `1,216` total `literature/` entries, `292` `Tier S`, `646` gitignored primary downloads, and `concept/PRIOR-ART-EVALUATION.md` `0.3.0`).

## CHG-20261207-003

```yaml
id: "CHG-20261207-003"
date: "2026-12-07"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updated `docs/PROJECT-STATUS.md` (`0.11.1`) with the expanded Milestone `M1` scientific prior-art counts (`2,593` unique works screened, `1,145` admitted domain prior-art records / `1,171` total `literature/` entries, `273` `Tier S`, and `614` gitignored primary downloads).

## CHG-20261207-002

```yaml
id: "CHG-20261207-002"
date: "2026-12-07"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updated `docs/PROJECT-STATUS.md` (`0.11.0`) to record completion of the Milestone `M1` systematic prior-art evaluation wave (`2,560` screened works, `1,140` admitted `literature/` domain records across Pillars `P01`–`P10`, `602` gitignored local full-text downloads, and `concept/PRIOR-ART-EVALUATION.md` `0.1.0`).

## CHG-20261207-001

```yaml
id: "CHG-20261207-001"
date: "2026-12-07"
author: "Ingo Giebel"
category: "release"
scope:
  - "docs/MILESTONES.md"
  - "docs/PROJECT-STATUS.md"
  - "docs/showcase"
breaking: false
```

Recorded design-authority (`Ingo Giebel`) acceptance of Milestone `M0` (`docs/showcase/acceptance.json`, `docs/showcase/M0.html` `status: "accepted"`) for release `v1.3.0`, and transitioned `docs/MILESTONES.md` (`0.7.0`) and `docs/PROJECT-STATUS.md` (`0.10.0`) to Milestone `M1` (expanded to include a scientific prior-art evaluation of at least `1,000` sources in `literature/` with gitignored downloads alongside the `2023–2026` empirical dataset corpus).

## CHG-20261206-010

```yaml
id: "CHG-20261206-010"
date: "2026-12-06"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/showcase/M0.html"
  - "docs/showcase/CHANGELOG.md"
breaking: false
```

Bound `docs/showcase/M0.html` to verified `M0` revision `a918d7fa04c4992e9c1f6f33ec37598ba6c134e8` (`project-scaffolder showcase M0 --check` clean).

## CHG-20261206-009

```yaml
id: "CHG-20261206-009"
date: "2026-12-06"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/README.md"
  - "docs/PROJECT-STATUS.md"
  - "docs/showcase"
breaking: false
```

Initialized `docs/showcase/` with the comprehensive `M0` milestone draft showcase (`docs/showcase/M0.html`), registered `showcase/` in `docs/README.md` (`0.3.0`), and synchronized `docs/PROJECT-STATUS.md` (`0.9.0`) with links to `VISION.html` and `docs/showcase/M0.html`.

## CHG-20261206-008

```yaml
id: "CHG-20261206-008"
date: "2026-12-06"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/MILESTONES.md"
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updated `MILESTONES.md` (`0.6.1`) §2.5 `M3` with the rare-observation posterior-mode-above-16 regression test (`N_J_max = 16` -> `SimulationError::PosteriorJumpTruncationExceeded`, `N_J_max = 64` -> certified expansion at $N_t = 19$) alongside `-0.03` (`0.0004565 -> 0.94816`) and $\beta_{J,\text{AI}} = 0$; synchronized `PROJECT-STATUS.md` (`0.8.1`) to reflect Wave 6 completion.

## CHG-20261206-007

```yaml
id: "CHG-20261206-007"
date: "2026-12-06"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/MILESTONES.md"
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updated `MILESTONES.md` (`0.6.0`) Gates `M2.1`–`M2.4` and §2.5 `M3` with mandatory tests for canonical loader normalization (`1 + 5e-7`), Poisson tail truncation bounds (`posterior_jump_tail_mass_tol`), cryptographic `(path, stage, step)` `ChaCha20Rng` keys ($K_{m,s,n}$) with `max_blocks_per_step`/`max_step_rng_words` deterministic errors, clamped all-signaling simplex ($S^{\text{sig}}_t \le 1.0$), credit-ineligible zero-draw and zero-eligible-volume execution price fallbacks, approximate conditional outer-net RQMC intervals with mixed-null replicate aggregation ($R_{\text{valid}} = 0, 1, \ge 2$), and the `M3` conjugate Poisson-Gaussian jump-posterior regression benchmark; synchronized `PROJECT-STATUS.md` (`0.8.0`) to reflect Wave 5 completion.

## CHG-20261206-006

```yaml
id: "CHG-20261206-006"
date: "2026-12-06"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/MILESTONES.md"
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updated `MILESTONES.md` (`0.5.0`) §2.4 Gates `M2.1`–`M2.4` with explicit mandatory edge-case verification tests (intra-step multi-block soft-fork threshold cross-and-drop lock-in, opposite jump-order liquidation asymmetry, post-retarget expected-revenue dispatch across cutoff, step-zero equity indexing without negative-step lookup, execution-shortfall insolvency, and independent RQMC Owen-scramble confidence intervals), and updated `PROJECT-STATUS.md` (`0.7.0`) to reflect Wave 4 completion.

## CHG-20261206-005

```yaml
id: "CHG-20261206-005"
date: "2026-12-06"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/MILESTONES.md"
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updated `MILESTONES.md` (`0.4.0`) tightening `M0` exit criteria (`check-fast.sh`, `check-full.sh`, online `project-scaffolder check` with `ENG-036` `schema_fixtures`, closed `M0` peer-review records, and acceptance reviews) and re-estimating `M2` to 14 days (`2026-12-12` to `2026-12-26`, shifting `v2.0.0` to `2026-12-26`, `v2.1.0` to `2027-01-16`, and `M5` to `2027-01-23`) with Gates `M2.1`–`M2.4`, and synchronized `PROJECT-STATUS.md` (`0.6.0`) reflecting `25/25` closed findings across `review-20261206-01` and `review-20261206-02`.

## CHG-20261206-004

```yaml
id: "CHG-20261206-004"
date: "2026-12-06"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updated `PROJECT-STATUS.md` (`0.5.0`) to record completion of `M0` remediation Wave 2 (`CONCEPT.md` `0.3.0`, `data/README.md` `0.2.0`, `25/25` review verdicts decided, `8/25` findings `done`, and `17/25` queued for Wave 3 schema/contract/fixture completion).

## CHG-20261206-003

```yaml
id: "CHG-20261206-003"
date: "2026-12-06"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs/PROJECT-STATUS.md"
breaking: false
```

Updated `PROJECT-STATUS.md` (`0.4.0`) to cite tag `v1.2.0` (`dc836b1`), record active `M0` peer reviews `review-20261206-01` and `review-20261206-02` with Wave 1 closures (`5/25` findings done), and order Wave 2 (`CONCEPT.md` `0.3.0`) and Wave 3 (schema/fixtures/delta review) ahead of `M0` acceptance.

## CHG-20261206-002

```yaml
id: "CHG-20261206-002"
date: "2026-12-06"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs"
breaking: false
```

Updated `PROJECT-STATUS.md` to reflect completion of `CONCEPT.md` `0.2.0`, `SCENARIO-CONTRACT.md` `0.1.0`, `configuration/scenario.schema.json`, and `configuration/baseline-bitcoin-2026.json` ahead of `M0` peer reviews.

## CHG-20261206-001

```yaml
id: "CHG-20261206-001"
date: "2026-12-06"
author: "Ingo Giebel"
category: "docs"
scope:
  - "docs"
breaking: false
```

Defined the `M0`–`M5` delivery plan in `MILESTONES.md`, synchronized `PROJECT-STATUS.md`, updated `ATTRIBUTIONS.md` to the `MIT` license and legacy LaTeX attributions, and added PoW security domain definitions in `GLOSSARY.md`.

## CHG-20261205-001

```yaml
id: "CHG-20261205-001"
date: "2026-12-05"
author: "Ingo Giebel"
category: "structure"
scope:
  - "docs"
breaking: false
```

Project Scaffolder initialized `docs/` from template revision 0.5.4 of standard set 2.0.1.
