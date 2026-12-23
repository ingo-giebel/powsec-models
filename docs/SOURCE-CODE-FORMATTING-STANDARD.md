---
title: "Source-code formatting standard"
document_type: "standard"
status: "normative"
version: "2.0.1"
language: "en-US"
author: "Project Scaffolder"
owner: "PoW Security Models"
last_updated: "2026-12-02"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# Source-code formatting standard

This standard states the rules of standard set 2.0.1 for the formatting and linting of source code, configuration files, and scripts of PoW Security Models. It is generated from the rule catalog of Project Scaffolder and never edited by hand: project-specific rules belong in separate extension standards, deviations from a rule belong in waivers, and `project-scaffolder upgrade` replaces this file when a newer standard set is applied.

Each rule has a stable identifier, one statement that uses the keywords MUST, SHOULD, or MAY, a severity, a verification method, and the files it applies to. The command `project-scaffolder check` reports every violation of an automated rule as a finding with the rule identifier and the reason, and it turns every agent-assisted rule into a review task for the invoking agent.

## 1. Text files

These rules fix the encoding, the layout, and the language that every text file shares.

### 1.1 FMT-001 Text layout

Every text file MUST be UTF-8 without byte-order mark, use LF line endings, carry no trailing whitespace, and end with exactly one newline.

The rule has severity `error`, is checked automatically, and applies to `**` except `**/*.png`, `**/*.jpg`, `**/*.jpeg`, `**/*.gif`, `**/*.ico`, `**/*.pdf`, `**/*.zip`, `**/*.gz`, `**/*.zst`, `**/*.woff`, `**/*.woff2`, `**/*.ttf`, and `**/*.otf` in every topology. A uniform byte layout keeps diffs, checksums, and generated files stable across editors and platforms. Sources: `SD-04`.

### 1.2 FMT-002 JSON layout

Every JSON file MUST be valid JSON indented by two spaces per level.

The rule has severity `error`, is checked automatically, and applies to `**/*.json` in every topology. One indentation keeps JSON diffs small and matches the output of the generators. Sources: `SD-04`.

### 1.3 FMT-003 American English in code

Identifiers, comments, and diagnostic messages MUST use American English.

The rule has severity `error`, is answered as a review task by the invoking agent, and applies to `programs/**/*.rs`, `programs/**/*.py`, `programs/**/*.sh`, and `programs/**/*.ts` in every topology. One spelling variant keeps code searchable and consistent with the documentation. Sources: `PS-DOC-15` and `OD-01`.

The review question is: Do the identifiers, comments, and messages of this file use American English?

### 1.4 FMT-004 TOML formatting

`check-fast` MUST verify the formatting of every TOML file with `taplo fmt --check`.

The rule has severity `error`, is checked automatically, and applies to `programs/shell/check-fast.sh` in every topology for the modules `rust` and `python`. A formatter instead of review keeps the manifests and tool configurations in one layout. Sources: `SD-06`.

## 2. Rust module

These rules fix the formatter, the linter, and the documentation build of Rust code. This module section applies because the project declares the module `rust`.

### 2.1 FMT-005 Rust formatting

`check-fast` MUST verify the layout of all Rust code with `cargo fmt --all -- --check`.

The rule has severity `error`, is checked automatically, and applies to `programs/shell/check-fast.sh` in every topology for the modules `rust`. `rustfmt` is the only layout authority for Rust, so no layout question reaches review. Sources: `SD-04`.

### 2.2 FMT-006 Clippy

`check-fast` MUST run Clippy on all targets with warnings denied.

The rule has severity `error`, is checked automatically, and applies to `programs/shell/check-fast.sh` in every topology for the modules `rust`. Denied warnings keep every lint finding from accumulating as accepted debt. Sources: `SD-04`.

### 2.3 FMT-007 Rustdoc build

`check-fast` MUST build the Rustdoc of the workspace with warnings denied.

The rule has severity `error`, is checked automatically, and applies to `programs/shell/check-fast.sh` in every topology for the modules `rust`. Broken intra-documentation links and malformed Rustdoc fail before review. Sources: `SD-05`.

## 3. Python module

These rules fix the formatter and the linter of Python code. This module section applies because the project declares the module `python`.

### 3.1 FMT-008 Ruff

`check-fast` MUST run `ruff format --check` and `ruff check` on all Python code.

The rule has severity `error`, is checked automatically, and applies to `programs/shell/check-fast.sh` in every topology for the modules `python`. Ruff is the only formatter and linter of Python, so no layout question reaches review. Sources: `SD-04` and `SD-06`.

## 4. Shell module

These rules fix the linter of shell scripts. This module section applies because the project declares the module `shell`.

### 4.1 FMT-009 ShellCheck

`check-fast` MUST run `shellcheck` on every shell script.

The rule has severity `error`, is checked automatically, and applies to `programs/shell/check-fast.sh` in every topology for the modules `shell`. ShellCheck finds quoting and portability defects that shell itself silently accepts. Sources: `SD-06`.

## 5. Changes in standard set 2.0.1

Review-20261202-01 hardening and ergonomic standard-set refinements: action-plan verification, anti-hollowing inventory and section-span checks, YAML-vs-table milestone parity, strict local SVG images, commit ancestry proofs, priority-based branch-protection readback, schema fixture verification, and expanded technical table/glossary/prose-link ergonomics. The release changes no rule of this standard.
