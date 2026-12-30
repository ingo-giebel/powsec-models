---
title: "PoW Security Models Shell root changelog"
document_type: "changelog"
status: "current"
version: "0.7.5"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-30"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models Shell root changelog

This changelog records intentional changes to the Shell language root of PoW Security Models and their consequences.

## CHG-20261230-003

```yaml
id: "CHG-20261230-003"
date: "2026-12-30"
author: "Ingo Giebel"
category: "docs"
scope:
  - "programs/shell/README.md"
breaking: false
```

Documents the required live directory and the precedence of `--live-dir` over `POWSEC_LIVE_DIR`. No implicit directory search is performed.

## CHG-20261230-002

```yaml
id: "CHG-20261230-002"
date: "2026-12-30"
author: "Ingo Giebel"
category: "docs"
scope:
  - "programs/shell/README.md"
breaking: false
```

Labels the link to the forecast rules in `README.md` (`0.1.2`) with its directory name, as rule `DOC-023` requires.

## CHG-20261230-001

```yaml
id: "CHG-20261230-001"
date: "2026-12-30"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/shell/README.md"
  - "programs/shell/issue-forecast.sh"
  - "programs/shell/publish-live-line.sh"
breaking: false
```

Fails outside the configured UTC window unless explicitly overridden. Adds isolated, append-only publication of live strategy decisions and receipts.

## CHG-20261229-002

```yaml
id: "CHG-20261229-002"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/shell/check-fast.sh"
breaking: false
```

Adds the deep-lane plan test (`m34_backtest_properties.rs`, requiring the `v2.0.0` tag and `cargo-mutants`) as item `5` of the hosted omitted-check log block in `programs/shell/check-fast.sh`.

## CHG-20261229-001

```yaml
id: "CHG-20261229-001"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/shell/check-fast.sh"
breaking: false
```

Logs the four local and reference-platform checks omitted on the hosted Linux x86-64 runner (`project-scaffolder`, `pdftotext` PDF assertions, `aarch64-apple-darwin` fresh backtest and SVG footer replay, and `check-full.sh`-only gates) at the start of `programs/shell/check-fast.sh` when `GITHUB_ACTIONS=true`.

## CHG-20261228-001

```yaml
id: "CHG-20261228-001"
date: "2026-12-28"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/shell/check-fast.sh"
  - "programs/shell/check-full.sh"
breaking: false
```

Records the December 27 lane changes: verify the research register, distinguish the hosted workflow from local checker failures, measure four Python modules and verify the supplementary catalog from locked dependencies. The December 28 fast lane also runs `test_live.py`, `share-matched-null.py --test` and `build_supplementary.py --test`.

## CHG-20261223-003

```yaml
id: "CHG-20261223-003"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/shell/issue-forecast.sh"
breaking: false
```

Publishes the daily forecast from a temporary worktree of the published main branch. Unfinished local work can no longer enter or block a forecast, commits that were not pushed stay local, and a rejected push is repeated on top of the new state. Each commit names the program state that made the forecast.

## CHG-20261223-002

```yaml
id: "CHG-20261223-002"
date: "2026-12-23"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/shell"
breaking: false
```

Adds the script that publishes the daily forecast, and includes the forecast program in the coverage check of the full lane.

## CHG-20261223-001

```yaml
id: "CHG-20261223-001"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "programs/shell"
breaking: false
```

Checks Python formatting, tests, coverage and dependency licenses in the existing validation lanes.

## CHG-20261222-001

```yaml
id: "CHG-20261222-001"
date: "2026-12-22"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/shell/check-deep.sh"
breaking: false
```

Updates `--plan` and `selected_count` JSON catalog loaders in `programs/shell/check-deep.sh` to treat whitespace-empty `cargo mutants --list --json` stdout (`INFO No mutants to filter` on zero-function module diffs such as `scope=lib`) as an empty mutant array (`[]`) while keeping non-empty malformed catalogs fail-closed.

## CHG-20261221-001

```yaml
id: "CHG-20261221-001"
date: "2026-12-21"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/shell/check-deep.sh"
breaking: false
```

Upgrades `programs/shell/check-deep.sh` to enforce `configuration/mutation-policy.json` (`PSM-REQ-002`) with fail-closed source-file coverage checks, `--plan`, `--workspace`, `--changed-since <git_ref>` (strict-ancestor guard, default `previous_release_tag`), `--scope <scope_id>` (zero-mutant diff clean-pass receipts, `--test-workspace false --package <pkg> --test-tool nextest` with exact affected targets), `--skip-check-full` (allowed only in `--scope` mode), `cargo test` and `cargo nextest` failing-test extraction, all-unviable diff handling, strict `schema_version: 1` `deep` lane-evidence output, and extended `.tree-binding.json` qualification metadata.

## CHG-20261215-001

```yaml
id: "CHG-20261215-001"
date: "2026-12-15"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/shell/check-deep.sh"
breaking: false
```

Hardens `programs/shell/check-deep.sh` (`TST-028`) to require a clean committed Git working tree by default (`CHECK_DEEP_ALLOW_DIRTY=1` opt-in for local pre-commit debugging), verify that the isolated mutation workspace Git tree digest matches `HEAD^{tree}`, keep `mutants-summary.json` strictly conformant to the `schema_version: 1` lane-evidence contract, and write a companion `.tree-binding.json` receipt recording `reviewed_head`, `head_tree_sha`, `tested_tree_sha`, `dirty`, tracked source/config SHA-256 digests, and full start/end line-and-column mutant spans.

## CHG-20261205-001

```yaml
id: "CHG-20261205-001"
date: "2026-12-05"
author: "Ingo Giebel"
category: "structure"
scope:
  - "programs/shell/"
breaking: false
```

Project Scaffolder created the Shell language root of PoW Security Models from template revision 0.5.4 of standard set 2.0.1.
