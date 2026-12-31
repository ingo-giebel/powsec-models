---
title: "PoW Security Models figure renderer changelog"
document_type: "changelog"
status: "current"
version: "0.44.5"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-31"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models figure renderer changelog

This changelog records intentional changes to the figure renderer of PoW Security Models and their consequences.

## CHG-20261231-003

```yaml
id: "CHG-20261231-003"
date: "2026-12-31"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/python/test_layout_and_public_pages.py"
breaking: false
```

Anchors `assert_current_milestone` and `test_status_off_by_one_is_rejected` in `test_layout_and_public_pages.py` to the `Track M5.1`–`Track M5.3` subsection of `docs/PROJECT-STATUS.md` as `M5` moves into `### 1.1 Latest release` (`v2.2.0`) and `M6` becomes `### 1.2 Current milestone`.

## CHG-20261231-002

```yaml
id: "CHG-20261231-002"
date: "2026-12-31"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/python/test_manuscript_claims.py"
breaking: false
```

Updates the release-invariant workspace qualification assertion in `test_manuscript_claims.py` to match the `19` changed Rust files in `9` scopes (`other 17 scopes` with `0` mutants in the diff) phrasing, and adds a regression check verifying consistent pre-trade December 24, 2026 wording across both the main text and Appendix `#sec-app-use`.

## CHG-20261231-001

```yaml
id: "CHG-20261231-001"
date: "2026-12-31"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/python/test_manuscript_claims.py"
breaking: false
```

Pins the release-invariant workspace qualification check in `test_manuscript_claims.py` to the `893` automated Rust tests and the 26-scope `--changed-since v2.1.0` mutation totals (`1,943` mutants across `19` changed Rust files and `0` across `17` unchanged scopes: `1,880` caught, `63` not compilable, `0` missed, `0` timeouts).

## CHG-20261230-006

```yaml
id: "CHG-20261230-006"
date: "2026-12-30"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/python/README.md"
  - "programs/python/publish_live_line.py"
  - "programs/python/test_publish_live_line.py"
  - "programs/python/test_layout_and_public_pages.py"
  - "programs/python/test_manuscript_claims.py"
breaking: false
```

Checks directory selection and receipt order before live publication. Verifies the draft M5 page against the supplementary counts and manuscript claims. The helper index also documents the expanded paper bindings.

## CHG-20261230-005

```yaml
id: "CHG-20261230-005"
date: "2026-12-30"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/python/README.md"
  - "programs/python/paper-bindings.toml"
  - "programs/python/test_paper_bindings.py"
breaking: false
```

Binds the two Holm family sizes in the caption of `tbl-value` and the date span in the caption of `tbl-joint` to stored results. The appendix count, the last appendix letter, and the textbook section count of the Zenodo description are now counted from the manuscript headings instead of being constants. The negative checks change each digit of each bound value one at a time, including those in captions.

## CHG-20261230-004

```yaml
id: "CHG-20261230-004"
date: "2026-12-30"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/python/README.md"
  - "programs/python/forecast.py"
  - "programs/python/paper-bindings.toml"
  - "programs/python/publish_live_line.py"
  - "programs/python/test_figures.py"
  - "programs/python/test_figures_coupled_nn.py"
  - "programs/python/test_forecast.py"
  - "programs/python/test_layout_and_public_pages.py"
  - "programs/python/test_manuscript_claims.py"
  - "programs/python/test_paper_bindings.py"
  - "programs/python/test_publish_live_line.py"
breaking: false
```

Implements the accepted corrections of `review-20261230-02` and the accompanying verification changes: `forecast.py issue` can refuse to run outside the daily UTC window (`F-07`), `publish_live_line.py` checks the live record before publication, `paper-bindings.toml` binds the abstract and two main tables to the stored results, and the page, figure and workflow tests close the gaps found by the review.

## CHG-20261230-003

```yaml
id: "CHG-20261230-003"
date: "2026-12-30"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/python/test_manuscript_claims.py"
breaking: false
```

Derives appendix letters dynamically from manuscript headings via `_appendix_letter_map` and `_synthetic_lineage_pdf_text` in `programs/python/test_manuscript_claims.py` (`F-02` of `review-20261230-01`) instead of hardcoding appendix `"F"` in the synthetic `@tbl-nn-lineage` PDF fixture, and adds an insertion regression covering simultaneous figure-number and appendix-letter shifts (`F` to `G`).

## CHG-20261230-002

```yaml
id: "CHG-20261230-002"
date: "2026-12-30"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/python/test_figures.py"
  - "programs/python/test_manuscript_claims.py"
breaking: false
```

Closes two false-negative edge cases in `F-02` of `review-20261230-01`: restricts `_glyph_uses` in `programs/python/test_figures.py` to unstyled glyph `<use>` elements inside comment-paired Matplotlib `text_*` lines referencing `scale(0.015625)` glyph definitions while retaining all painted shapes from multi-shape `<use>` definitions in `fills`, and requires terminated parenthesized figure-number and appendix sequences for all seven `@tbl-nn-lineage` rows in `programs/python/test_manuscript_claims.py` so numeric prefix collisions such as `Fig. 650` fail.

## CHG-20261230-001

```yaml
id: "CHG-20261230-001"
date: "2026-12-30"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/python/test_manuscript_claims.py"
  - "programs/python/test_figures.py"
breaking: false
```

Hardens `programs/python/test_manuscript_claims.py` and `programs/python/test_figures.py` (`F-02` of `review-20261230-01`): verifies all seven rows of `@tbl-nn-lineage` unconditionally in `paper/paper.tex` and whitespace-normalized `paper/paper.pdf` text without hardcoded figure numbers `65` and `86`, prints explicit `SKIPPED` notices when `pdftotext` is unavailable, checks the five `D-01` backup references as a subset when `round-15-` or `round-19-` backup refs exist, rejects job-level `if` and `continue-on-error` in `.github/workflows/check.yml`, and resolves non-glyph SVG `<use>` references in `_svg_paint`.

## CHG-20261229-012

```yaml
id: "CHG-20261229-012"
date: "2026-12-29"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/python/test_manuscript_claims.py"
breaking: false
```

Hardens the hosted fast-lane parity test in `test_manuscript_claims.py` to verify the fifth omitted check (`m34_backtest_properties.rs` / `cargo-mutants`), extract tools invoked through `command`, restrict `cargo` subcommands to `{metadata, fmt, clippy, doc, test}`, and require a dedicated `run: programs/shell/check-fast.sh` workflow step without `continue-on-error` or `if`, splits LaTeX `longtable` columns on unescaped `&` in `_verify_nn_lineage_table`, and adds regression tests for `exclusiveMaximum: 1.0` on `legacy_cascade_conservation_abs_tol` and release-invariant workspace qualification wording in `paper/paper.qmd`.

## CHG-20261229-011

```yaml
id: "CHG-20261229-011"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/python/figures.py"
  - "programs/python/test_figures.py"
  - "programs/python/test_manuscript_claims.py"
breaking: false
```

Widens the first decision box on `study-50-learning` and describes the historical holdout on `study-59-regimes`. Checks native SVG text and outlined Matplotlib labels as well as active pages for retracted wording. The clearance test rejects fills painted over earlier labels at an effective opacity of at least `0.8`, including inherited paint settings. Regression cases cover rectangles, paths and polygons with and without borders.

## CHG-20261229-010

```yaml
id: "CHG-20261229-010"
date: "2026-12-29"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/python/test_manuscript_claims.py"
breaking: false
```

Extends `test_manuscript_claims.py` for `AP-02` (`F-03`, `F-04`, `F-05` under `D-01` Option A): checks round and check `README.md` files and active pages so none of the four undated plans (`first-comparison`, Round 1 development, Round 18, Round 20) can be called sealed or hashed before its run (with an explicit negative check against `80d4b48:research/round-18-horizons/README.md:205`), verifies Round 15 and Round 19 author versus rewritten commit timestamps in `research/PLANS.md` (and local `refs/backup/*` unrewritten commits when present), compares `research/round-20-coupled-rust/README.md` settling-tick means against `ablation20.json` and the `-0.12` to `-0.27` alignment range across `research/round-20-coupled-rust/README.md` and `literature/lillicrap-2016-feedback-alignment.md` against `results20.json`, checks the three Round 20 causal sentences and five `F-05` numerical/window/holding notes in `paper/paper.qmd`, compares `research/provenance.csv` category counts (`644`, `80`, `110`, `1`, `17` = `852`) and the three `LIVE_PREFIXES` files against `research/README.md`, and validates `[-@fig-atlas-*]` cross-references and printed figure-number mappings across `@tbl-nn-lineage`.

## CHG-20261229-009

```yaml
id: "CHG-20261229-009"
date: "2026-12-29"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/python/test_literature_register.py"
breaking: false
```

Adds exact `title` checks across all `14` entries in `F18_EXPECTED_RECORDS` (with a negative check catching the superseded `pugatsov-2026` preprint title), adds `F11_EXPECTED_RECORDS` pinning the seven additional reconciled records and `literature/README.md` rows (including the renamed title-page-verified Warwick theses `geng-2015-limit-order-book`, `wong-2002-pricing-corporate-debt`, and `rozental-2019-essays-exchange-traded` plus Geng's updated author digest `b1a673c4242e`), adds conference-proceedings type regression and negative tests rejecting `article-journal` on conference/proceedings/workshop/LNCS/LIPIcs venues, expands `RETAINED_SCOPE_EXCEPTIONS` to the six named records including `sharma-2019-high-performance-computing`, updates the `concept/PRIOR-ART-EVALUATION.md` scope-rule text assertions, and aligns `CROSS_DISCIPLINARY_VENUES` justifications (`pop-2018`, `dilley-2016`, `yiu-2021`, and sibling entries) strictly with each work's staged abstract.

## CHG-20261229-008

```yaml
id: "CHG-20261229-008"
date: "2026-12-29"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/python/test_layout_and_public_pages.py"
  - "programs/python/test_manuscript_claims.py"
breaking: false
```

Distinguishes simulated path counts from Round 20 settling claims, rejects passive and reworded causal claims, and checks the paper metadata for retracted terms. Tests the switched-off count in additional wordings without rejecting unrelated experiments. Uses the latest PDF change for the edition date and checks the rendered LaTeX date alongside the four published dates.

## CHG-20261229-007

```yaml
id: "CHG-20261229-007"
date: "2026-12-29"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/python/test_layout_and_public_pages.py"
  - "programs/python/test_manuscript_claims.py"
breaking: false
```

Adds `test_edition_date_matches_newest_paper_changelog_entry` verifying that the edition date in `paper/paper.qmd`, `paper/.zenodo.json`, `docs/PROJECT-STATUS.md`, and `paper/README.md` equals the newest entry date in `paper/CHANGELOG.md` (while assessed commit `5402649` fails), includes `5402649` in `test_changed_directories_have_changelog_entries`, and prunes gitignored local directories (`.obsidian`, `.quarto`, `literature/downloads`, `research/strategy-live/root`, `mutants.out*`, `*.egg-info`, and `open-items/OVERVIEW.md`) from `active_pages()` in `test_manuscript_claims.py`.

## CHG-20261229-006

```yaml
id: "CHG-20261229-006"
date: "2026-12-29"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/python/test_figures.py"
  - "programs/python/test_layout_and_public_pages.py"
  - "programs/python/test_manuscript_claims.py"
breaking: false
```

Adds fast-lane workflow tool-pin and omitted-check parity tests (with a negative check against unpinned ShellCheck at `5402649`), extends Round 18 matched-Ridge `$600,168` / `$600,247` and retracted `"59 of 64"` guards across `research/README.md`, `VISION.html`, root `README.md`, and active pages in `test_manuscript_claims.py`, scans the complete `paper/paper.qmd` for cited ancestor commits in `test_figures.py`, and derives the latest `KNOWN-ISSUES.md` entry number dynamically in `test_layout_and_public_pages.py`.

## CHG-20261229-005

```yaml
id: "CHG-20261229-005"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/python/test_reproduction_table.py"
  - "programs/python/test_layout_and_public_pages.py"
breaking: false
```

Checks stored producer versions against all five Round 14 manifests, all Round 20 receipts and the independent checks README. Checks the root paper row against the active workspace. Separates PDF checks from source checks and names skipped PDF and reference-target comparisons.

## CHG-20261229-004

```yaml
id: "CHG-20261229-004"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/python/test_literature_register.py"
  - "programs/python/test_manuscript_claims.py"
breaking: false
```

Updates `test_literature_register.py` to cover all `1,112` screened `M1` records without skipping the `176` venue-less records, enforce the explicit `retained_exception` mark strictly for the five named energy-system works while rejecting rule-compliance claims for them and rejecting unjustified venue-less records, assert the updated scope-rule text in `concept/PRIOR-ART-EVALUATION.md` and `paper/paper.qmd`, add `DROPS` to the archive-as-venue denylist, and verify the type, authors, venues, publishers, and identifiers of all fourteen reconciled literature records. Extends `test_manuscript_claims.py` retracted-term checks across the complete `paper/paper.qmd` and `literature/` directory with tightly scoped named exceptions for external paper titles, statistical terms, and untouched holdouts.

## CHG-20261229-003

```yaml
id: "CHG-20261229-003"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/python/figures_coupled_nn.py"
  - "programs/python/test_figures_coupled_nn.py"
  - "programs/python/test_manuscript_claims.py"
breaking: false
```

Relabels the middle diagnostic column of `study-106-coupled-diagnostics` to `SUSPECTED CAUSE (UNTESTED)` and marks the low-drive constant-sum jump annotation on `study-105-coupled-settling` as an untested slow-settling explanation. Adds regression checks in `test_figures_coupled_nn.py` and `test_manuscript_claims.py` covering the Round 20 prefix-test description, `recalc20.py` pinned Rust source digests against Git history, and empirical Round 20 settling statements across text and SVG files. The settling and prefix negative probes read the verbatim assessed-revision (`5402649`) texts and SVGs from Git and must fail on the disproved claim itself, and the cause patterns no longer let a period inside a file name or value (such as `AMENDMENTS.txt` or `0.0%`) hide a clause.

## CHG-20261229-002

```yaml
id: "CHG-20261229-002"
date: "2026-12-29"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/python/test_manuscript_claims.py"
breaking: false
```

Checks five plan disclosures against Table 1, the catalog, the Round 15 commit and the Round 19 program and results. Adds regression checks for early forecast hashes, coin histories, literature selection, Round 16 and 18 AUC comparators, sealed and corrected Round 14 shares, the Round 19 second program and the scope of Round 15 atlas checks.

## CHG-20261229-001

```yaml
id: "CHG-20261229-001"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/python"
breaking: false
```

Keeps crash lines below the holdings legend on `study-40` and clears reference lines and arrows from labels on `study-43`, `study-50`, `study-52` and `study-58`. Adds SVG tests for line and box clearances across the study plates, numerical accuracy of the delay axes, and agreement of the comparison bars, reference lines and footers with the Round 18 and 19 delay means.

## CHG-20261228-003

```yaml
id: "CHG-20261228-003"
date: "2026-12-28"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/python"
breaking: false
```

Updates figure generation and tests of literature, manuscript claims, field-guide geometry and reproduction commands. Checks body citations outside captions, bold index destinations in the PDF, public counts, root inventory and changelog coverage for both review ranges.

## CHG-20261228-002

```yaml
id: "CHG-20261228-002"
date: "2026-12-28"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/python/README.md"
  - "programs/python/test_layout_and_public_pages.py"
  - "programs/python/test_reproduction_table.py"
breaking: false
```

Adds `test_reproduction_table.py` (`F-23`) verifying Appendix W Table 48 (`{#tbl-repro-rounds}`) folder coverage, SHA-256 prefixes, file/row counts, verification commands, and negative corruption cases; and strengthens `test_layout_and_public_pages.py` to enforce Page 1 `Keywords` fit, Page 2 `Contents` start, zero nearly-empty pages across the full PDF, and pure-Python PDF page-count cross-verification for hosted CI runners.

## CHG-20261228-001

```yaml
id: "CHG-20261228-001"
date: "2026-12-28"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/python/README.md"
  - "programs/python/test_layout_and_public_pages.py"
breaking: false
```

Adds checks for literal LaTeX, plate breaks, table columns, spelling and missing float citations. Compares both public pages with the built PDF and source inventories, including one-count changes in either direction. Updates the Round 20 renderer guide through plate 108.

## CHG-20261227-006

```yaml
id: "CHG-20261227-006"
date: "2026-12-27"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/python/figures.py"
  - "programs/python/figures_coupled_nn.py"
  - "programs/python/test_figures.py"
breaking: false
```

Repairs all AP-07 figure bounds, labels, type sizes, and diagnostics: fixes clipped/overlapping labels on `study-42`, `study-44`, `study-55`, and `study-59`; derives `study-45` section/appendix numbers dynamically from `paper/paper.qmd`; adds dedicated Page-1 `study-28-headline` (`396 pt × 116.64 pt`, printed 1:1 at `>= 6.8 pt`) and paper-sized `study-123-scorecard` (without internal "Figure 2" header, leaving sealed `fig2-table3-scorecard-comparison` untouched); removes the artificial `35.0` linear-reference clamp on `study-105`; raises all coupled-NN text (`study-104..108`) to `>= 6.0 pt` and separates deployed saturating-divisive vs. reference Almeida–Pineda cosine ranges on `study-106` while noting schematic recurrent motifs on `study-107` and `study-108`; fixes all ten `F-43` minor count, end-date, histogram-axis, rounding, inequality, and line-clearance defects; and extends `test_figures.py` with full-plate bounds/overlap checks (including pre-fix negative cases), schematic-caption parity, bar-baseline validation, `>= 6.0 pt` printed-size verification across all `123` manuscript figures, and byte-identical determinism checks.

## CHG-20261227-005

```yaml
id: "CHG-20261227-005"
date: "2026-12-27"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/python/figures.py"
  - "programs/python/test_figures.py"
breaking: false
```

Reads the remediated Round 14 switched-off collapse rates from `research/round-14-simrepair/remediated_ablation14.json`, rewrites the study-60 callout so that it credits the fund-flow repair under switched-off links against the `v2.1.0` reference date and stays clear of the Miner-only curve, pins the SHA-256 digests of the regenerated `engine-ablation-shapley.csv` and `engine-ablation-coalitions.csv` in `sealed()` while the frozen `v2.1.0` manifest keeps authenticating every all-links-on input, and adds a test that derives the four collapse dates and five switched-off collapse rates from the committed runs and compares them with the manuscript and README texts.

## CHG-20261227-004

```yaml
id: "CHG-20261227-004"
date: "2026-12-27"
author: "Ingo Giebel"
category: "test"
scope:
  - "programs/python/test_literature_register.py"
  - "programs/python/README.md"
breaking: false
```

Adds [test_literature_register.py](test_literature_register.py) and indexes it in [README](README.md) (`0.14.0`) to enforce zero unlabeled duplicate contribution paragraphs, clean CSL-JSON author/venue/DOI-year metadata (with explicit negative test cases), exact corpus count parity across `literature/`, `literature/README.md`, `concept/PRIOR-ART-EVALUATION.md`, and `paper/paper.qmd`, and `100%` citation parity with `paper/references.bib`.

## CHG-20261227-003

```yaml
id: "CHG-20261227-003"
date: "2026-12-27"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/python/forecast.py"
  - "programs/python/test_forecast.py"
  - "programs/python/pyproject.toml"
breaking: false
```

Archives the latest input rows and their hash with each new forecast. Offline tests verify the serialized rows and detect changes without altering model outputs, historical hashes or scoring. Ruff now resolves local imports from either the repository root or the Python project directory.

## CHG-20261227-002

```yaml
id: "CHG-20261227-002"
date: "2026-12-27"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/python"
breaking: false
```

Extends [figures_coupled_nn.py](figures_coupled_nn.py) and [test_figures_coupled_nn.py](test_figures_coupled_nn.py) with deterministic `468pt` vector plates `study-107-coupled-nn1-architecture` and `study-108-coupled-nn2-architecture` (`458pt` right-edge glyph bounds in both Agg and 72-DPI unhinted renderers, card-containment checks, and `coupled-nn-snapshots.json` conservation assertions), and upgrades [figures.py](figures.py) (`designs`, `swingnets`) and [test_figures.py](test_figures.py) with exact layer/neuron/connection headers and non-overlap assertions (`73/73` Python tests passing).

## CHG-20261227-001

```yaml
id: "CHG-20261227-001"
date: "2026-12-27"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/python"
breaking: false
```

Adds [figures_coupled_nn.py](figures_coupled_nn.py) and [test_figures_coupled_nn.py](test_figures_coupled_nn.py) to render and test deterministic `468pt` vector plates `study-104-coupled-mechanism`, `study-105-coupled-settling`, and `study-106-coupled-diagnostics` directly from committed Round 20 JSON receipts and policy files.

## CHG-20261225-003

```yaml
id: "CHG-20261225-003"
date: "2026-12-25"
author: "Ingo Giebel"
category: "content"
scope:
  - "programs/python"
breaking: false
```

`figures.py` adds study plates 60 (`simrepair`) and 61 (`holdout`) reading directly from `research/round-14-simrepair/` and `research/checks/round-14-second-program/`.

## CHG-20261225-002

```yaml
id: "CHG-20261225-002"
date: "2026-12-25"
author: "Ingo Giebel"
category: "content"
scope:
  - "programs/python"
breaking: false
```

`figures.py` adds study plates 58 (`macro`) and 59 (`regimes`) reading directly from `research/round-13-strategy/`.

## CHG-20261225-001

```yaml
id: "CHG-20261225-001"
date: "2026-12-25"
author: "Ingo Giebel"
category: "content"
scope:
  - "programs/python"
breaking: false
```

`figures.py` draws five new plates.

## CHG-20261224-010

```yaml
id: "CHG-20261224-010"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "programs/python"
breaking: false
```

`figures.py` draws eleven new plates.

## CHG-20261224-009

```yaml
id: "CHG-20261224-009"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "programs/python"
breaking: false
```

`trade_signal.py` uses the joint model by default: it loads the inputs of the stress alarm, shows what each part says and the largest fall. `--model` chooses `joint`, `leading`, `stress` or `rhythm`. Stored price files need the new inputs. Adds the plates `joint` and `skill`.

## CHG-20261224-008

```yaml
id: "CHG-20261224-008"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "programs/python"
breaking: false
```

`trade_signal.py` uses the leading model with the stored weights of the bubble network and states the value of the calls. Adds the plates `matrix`, `leading`, `bubble`, `rhythm`, `classic` and `worth`.

## CHG-20261224-007

```yaml
id: "CHG-20261224-007"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "programs/python"
breaking: false
```

Adds `trade_signal.py`, which prints a trading instruction from public prices, with its tests, and the plates `chance`, `crude`, `settings`, `designs` and `swingnets`. The plate `strategies` reads `research/round-8-strategy/curves8.json`.

## CHG-20261224-006

```yaml
id: "CHG-20261224-006"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "programs/python"
breaking: false
```

Adds the plate `strategies`, drawn from `research/checks/strategy-correction/curves.json`.

## CHG-20261224-005

```yaml
id: "CHG-20261224-005"
date: "2026-12-24"
author: "Ingo Giebel"
category: "docs"
scope:
  - "programs/python"
breaking: false
```

Changes one line of the plate `findings` and one legend entry of the plate `others`.

## CHG-20261224-004

```yaml
id: "CHG-20261224-004"
date: "2026-12-24"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/python"
breaking: false
```

Renames two legend entries of the plate `others` and makes it slightly lower.

## CHG-20261224-003

```yaml
id: "CHG-20261224-003"
date: "2026-12-24"
author: "Ingo Giebel"
category: "docs"
scope:
  - "programs/python"
breaking: false
```

Adds the plate `others` to the figure renderer. The other plates are unchanged.

## CHG-20261224-002

```yaml
id: "CHG-20261224-002"
date: "2026-12-24"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/python/README.md"
  - "programs/python/forecast.py"
  - "programs/python/test_forecast.py"
breaking: false
```

Adds forecasts of trading volume and the daily span, their 90% ranges, simple rules, scoring and evaluation. If their input is missing or cannot be right, the file names the missing forecast and all others are still published. Files of earlier versions are still scored. The first eight models are unchanged.

## CHG-20261224-001

```yaml
id: "CHG-20261224-001"
date: "2026-12-24"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/python"
breaking: false
```

The figure program draws study plate 26: the final median price of the coupled model after switching off one kind of sale.

## CHG-20261223-018

```yaml
id: "CHG-20261223-018"
date: "2026-12-23"
author: "Ingo Giebel"
category: "docs"
scope:
  - "programs/python/figures.py"
breaking: false
```

Uses the names of the paper's tables in the benchmark plate. Removes the price trend from the forecast plate, whose circles now have two meanings instead of four; its results are in an appendix of the paper.

## CHG-20261223-017

```yaml
id: "CHG-20261223-017"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/python/figures.py"
breaking: false
```

Changes one sentence in the plate of the three model families: three forecasts passed four further checks, not every possible one.

## CHG-20261223-016

```yaml
id: "CHG-20261223-016"
date: "2026-12-23"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/python/figures.py"
breaking: false
```

Draws plate 25, the gain of the forecast models by horizon.

## CHG-20261223-015

```yaml
id: "CHG-20261223-015"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/python/figures.py"
  - "programs/python/test_figures.py"
breaking: false
```

Reads Bitcoin prices and miner returns from revision `r2` of the evaluation vintage. The expected error ratios follow.

## CHG-20261223-014

```yaml
id: "CHG-20261223-014"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/python/forecast.py"
  - "programs/python/test_forecast.py"
breaking: false
```

Makes the daily forecast more robust: failed downloads are repeated twice, an empty page of blocks stops the program instead of repeating forever, and a day with far too few or too many blocks is rejected. Scoring stops if the rules changed between forecasts. Adds the period since 2023 to the evaluation. Models and forecasts are unchanged.

## CHG-20261223-013

```yaml
id: "CHG-20261223-013"
date: "2026-12-23"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/python"
breaking: false
```

Adds simple rules that look back one year to the price range and the 4% move, in the live forecasts and as a separate entry of the evaluation. The models and the main test are unchanged. Corrects labels of four plates.

## CHG-20261223-012

```yaml
id: "CHG-20261223-012"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "programs/python/figures.py"
breaking: false
```

Adds the tests of the forecast models to the plate on evaluation.

## CHG-20261223-011

```yaml
id: "CHG-20261223-011"
date: "2026-12-23"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/python"
breaking: false
```

Adds models for fees and for the risk of a 10% fall to the forecast program, a second price source, and tests that later data cannot change a forecast.

## CHG-20261223-010

```yaml
id: "CHG-20261223-010"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "programs/python/figures.py"
breaking: false
```

Draws the electricity-only lines on the fleet plate, a date line on the overview plate, and corrected labels on the benchmark and findings plates.

## CHG-20261223-009

```yaml
id: "CHG-20261223-009"
date: "2026-12-23"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/python"
breaking: false
```

Adds the forecast program. It predicts the size of price swings, a 90% price range, the chance of a move of 4%, and the next difficulty change. It does not predict the direction of the price. pandas, SciPy and scikit-learn join the pinned packages.

## CHG-20261223-008

```yaml
id: "CHG-20261223-008"
date: "2026-12-23"
author: "Ingo Giebel"
category: "tooling"
scope:
  - "programs/python"
breaking: false
```

Records reasoned exceptions for five packages that only draw figures. Two are BSD-licensed but reported as non-standard; three carry other permissive licenses. An open Pillow advisory concerns crafted images, which the tools never read; the exception ends on March 31, 2027.

## CHG-20261223-007

```yaml
id: "CHG-20261223-007"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "programs/python"
breaking: false
```

Shows how far price and computing power fell with all model links off and on, next to the contribution of each link. Plots the fee rule up to its queue limit with the observed range, adds the two fee comparisons to the benchmark chart, replaces the daily entity count with monthly shares, and draws the direct effect of outside shocks on miners. Labels no longer use version numbers.

## CHG-20261223-006

```yaml
id: "CHG-20261223-006"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "programs/python"
breaking: false
```

Removes the benchmark that used information from after the cutoff and labels the comparison rows in plain words.

## CHG-20261223-005

```yaml
id: "CHG-20261223-005"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "programs/python"
breaking: false
```

Normalizes line endings in vector paths to keep generated SVG changes whitespace-clean without changing the drawings.

## CHG-20261223-004

```yaml
id: "CHG-20261223-004"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "programs/python"
breaking: false
```

Adds attribution, warning performance, model boundaries and the closing summary.

## CHG-20261223-003

```yaml
id: "CHG-20261223-003"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "programs/python"
breaking: false
```

Compares simple benchmarks, price, block production, binned difficulty and fund balances.

## CHG-20261223-002

```yaml
id: "CHG-20261223-002"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "programs/python"
breaking: false
```

Adds pool concentration, fees, the selling loop, data coverage and evaluation design.

## CHG-20261223-001

```yaml
id: "CHG-20261223-001"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "programs/python"
breaking: false
```

Adds the locked Python figure helper and the overview, literature, model, epoch and fleet plates.
