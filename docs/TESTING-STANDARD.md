---
title: "Testing standard"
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
# Testing standard

This standard states the rules of standard set 2.0.1 for the tests, their oracles, and the validation lanes of PoW Security Models. It is generated from the rule catalog of Project Scaffolder and never edited by hand: project-specific rules belong in separate extension standards, deviations from a rule belong in waivers, and `project-scaffolder upgrade` replaces this file when a newer standard set is applied.

Each rule has a stable identifier, one statement that uses the keywords MUST, SHOULD, or MAY, a severity, a verification method, and the files it applies to. The command `project-scaffolder check` reports every violation of an automated rule as a finding with the rule identifier and the reason, and it turns every agent-assisted rule into a review task for the invoking agent.

## 1. Test authority and oracles

These rules fix where test expectations come from and what tests may touch.

### 1.1 TST-001 Contract-derived expectations

Every test expectation MUST derive from the owning contract, such as a standard, a schema, a retained test vector, or interface documentation, and never from the implementation under test.

The rule has severity `error`, is answered as a review task by the invoking agent, and applies to `programs/rust/**/tests/**/*.rs`, `programs/python/**/tests/**/*.py`, and `programs/typescript/**/*.test.ts` in every topology. A test that copies the implementation's output can only confirm what the code already does. Sources: `SD-04` and `SD-08`.

The review question is: Do the expectations of this test file derive from a named contract rather than from the output of the implementation?

### 1.2 TST-002 Unweakened expectations

A failing test MUST NOT be made to pass by weakening its expectation without a prior change of the owning contract.

The rule has severity `error`, is verified in a manual review, and applies to the whole project, with its review task anchored at `project-manifest.json`, in every topology. The contract decides correctness, so only a contract change may change an expectation. Sources: `SD-04`.

The review question is: Was every expectation that changed since the last release preceded by a change of its owning contract?

### 1.3 TST-003 Production isolation

Tests MUST NOT touch production databases, repositories, or forges.

The rule has severity `error`, is answered as a review task by the invoking agent, and applies to `programs/rust/**/tests/**/*.rs`, `programs/python/**/tests/**/*.py`, and `programs/typescript/**/*.test.ts` in every topology. A test run must never be able to damage or publish real data. Sources: `SD-04` and `PS-NFR-04`.

The review question is: Does this test file use only scratch databases, temporary repositories, and test forges?

### 1.4 TST-004 Deterministic tests

Every test of `check-fast` MUST give the same result on every run, using fixed seeds, fixed clocks, and fixed ordering.

The rule has severity `error`, is answered as a review task by the invoking agent, and applies to `programs/rust/**/tests/**/*.rs`, `programs/python/**/tests/**/*.py`, and `programs/typescript/**/*.test.ts` in every topology. A test that fails at random erodes trust in every lane result. Sources: `PS-STD-10`.

The review question is: Does this test file fix its seeds, clocks, and ordering so that every run gives the same result?

### 1.5 TST-005 Test fixtures

Test fixtures MUST be committed with their tests and contain no secrets or production data.

The rule has severity `error`, is answered as a review task by the invoking agent, and applies to `programs/rust/**/tests/**/*.rs`, `programs/python/**/tests/**/*.py`, and `programs/typescript/**/*.test.ts` in every topology. Committed fixtures make every result reproducible without exposing protected data. Sources: `PS-STD-10`.

The review question is: Are the fixtures of this test file committed and free of secrets and production data?

### 1.6 TST-026 Operator-state isolation snapshot

`check-fast` MUST verify via an offline filesystem digest guard that running tests does not modify any live user configuration or operator state directory outside the test workspace.

The rule has severity `error`, is answered as a review task by the invoking agent, and applies to `programs/shell/check-fast.sh` in every topology. Digest-verifying user configuration and state directories (including registry, receipts, root inodes, and symlink targets) before and after tests prevents silent side effects on operator credentials or global state without printing any secret contents. Sources: `PS-NFR-04` and `PS-STD-10`.

The review question is: Does `programs/shell/check-fast.sh` compute pre/post SHA-256 metadata, root inode, and symlink-target digests across XDG config, XDG state, and macOS application-support directories and fail on any modification?

## 2. Validation lanes

These rules fix the validation lanes that every project provides and the checks they run.

### 2.1 TST-006 Validation lanes

Every project MUST provide the validation lanes `programs/shell/check-fast.sh` for every change and `programs/shell/check-full.sh` before integration and release.

The rule has severity `error`, is checked automatically, and applies to `**` in every topology. Two named lanes give every project the same commands for routine changes and for releases. Sources: `SD-07` and `PS-STD-10`.

### 2.2 TST-007 Full lane includes fast lane

`check-full` MUST run `check-fast` before its own checks.

The rule has severity `error`, is checked automatically, and applies to `programs/shell/check-full.sh` in every topology. The full lane then never passes a change that the fast lane rejects. Sources: `SD-07`.

### 2.3 TST-008 Offline fast lane

`check-fast` MUST need no live service and no network access beyond fetching the pinned dependencies.

The rule has severity `error`, is answered as a review task by the invoking agent, and applies to `programs/shell/check-fast.sh` in every topology. The fast lane must run on every change, on every machine, and without credentials. Sources: `SD-07` and `PS-STD-10`.

The review question is: Does this lane run without live services and without network access beyond fetching pinned dependencies?

### 2.4 TST-009 Checker in the lane

`check-fast` MUST run `project-scaffolder check` on the project.

The rule has severity `error`, is checked automatically, and applies to `programs/shell/check-fast.sh` in every topology. The lane then enforces the standard set on every change. Sources: `PS-CNF-14`.

### 2.5 TST-010 Secret scan

`check-fast` MUST scan the working tree with `gitleaks` using the committed `.gitleaks.toml`.

The rule has severity `error`, is checked automatically, and applies to `programs/shell/check-fast.sh` in every topology. An automatic scan catches tokens and passwords before they are committed or pushed. Sources: `SD-19`.

### 2.6 TST-011 Secret-scan configuration

Every project MUST contain `.gitleaks.toml` in its root.

The rule has severity `error`, is checked automatically, and applies to `**` in every topology. A committed configuration makes the secret scan reproducible and its allowlist reviewable. Sources: `SD-19`.

### 2.7 TST-025 Python and npm audit

`check-full` MUST scan the lockfiles of the Python and TypeScript roots with `osv-scanner` against the core license list.

The rule has severity `error`, is checked automatically, and applies to `programs/shell/check-full.sh` in every topology for the modules `python` and `typescript-ui`. One scanner checks advisories and licenses of both ecosystems with the license list of `cargo-deny`. Sources: `SD-24` and `SD-15`.

### 2.8 TST-027 Source-wide spelling gate

`check-fast` MUST verify repository source, comments, and documentation against `.typos.toml` using `typos`.

The rule has severity `error`, is answered as a review task by the invoking agent, and applies to `programs/shell/check-fast.sh` in every topology. Automated dictionary scanning catches spelling defects in identifiers and prose early across every language root and document. Sources: `PS-STD-10`.

The review question is: Does `programs/shell/check-fast.sh` run `typos` against `.typos.toml` on every fast check?

### 2.9 TST-028 Deep pre-release validation lane

Every project with a Rust module SHOULD provide `programs/shell/check-deep.sh`, which runs `check-full.sh` and `cargo mutants` with committed `.cargo/mutants.toml` timeouts and zero missed or unresolved timed-out mutants before release tagging.

The rule has severity `warning`, is answered as a review task by the invoking agent, and applies to `programs/shell/check-deep.sh` in every topology. A dedicated deep lane operationalizes mutation testing and full supply-chain and coverage checks as an executable pre-release gate. Sources: `PS-STD-10` and `SD-09`.

The review question is: Does `programs/shell/check-deep.sh` run `check-full.sh` followed by `cargo mutants` against `.cargo/mutants.toml` with clean timeout handling?

## 3. Rust module

These rules fix the commands that the lanes run for Rust code. This module section applies because the project declares the module `rust`.

### 3.1 TST-012 Toolchain comparison

`check-fast` MUST compare `rustc --version` with the version that `rust-toolchain.toml` pins and fail on a mismatch.

The rule has severity `error`, is checked automatically, and applies to `programs/shell/check-fast.sh` in every topology for the modules `rust`. Machines without `rustup` ignore the pin, so the lane verifies it explicitly. Sources: `SD-18`.

### 3.2 TST-013 Locked Cargo commands

Every Cargo command of a lane that resolves dependencies MUST pass `--locked`.

The rule has severity `error`, is checked automatically, and applies to `programs/shell/check-fast.sh` and `programs/shell/check-full.sh` in every topology for the modules `rust`. The flag stops a lane that would silently update `Cargo.lock`. Sources: `SD-15` and `SD-04`.

### 3.3 TST-014 Rust tests in the lane

`check-fast` MUST run all unit, integration, and documentation tests of the Rust workspace with `cargo test`.

The rule has severity `error`, is checked automatically, and applies to `programs/shell/check-fast.sh` in every topology for the modules `rust`. `cargo test` includes the doctests that `SD-05` requires. Sources: `SD-05` and `SD-07`.

### 3.4 TST-015 Contract source header

Every Rust integration test file MUST begin with a line `// Contract source:` that names the standard section, schema, or Rustdoc item whose contract it verifies.

The rule has severity `error`, is checked automatically, and applies to `programs/rust/*/tests/**/*.rs` and `programs/rust/tests/**/*.rs` in every topology for the modules `rust`. The header traces each integration test to the contract that decides its expectations. Sources: `SD-08`.

### 3.5 TST-016 Coverage threshold

`check-full` MUST measure line coverage with `cargo llvm-cov` and fail below the threshold that the manifest records as `coverage_threshold`, 70 percent by default.

The rule has severity `error`, is checked automatically, and applies to `programs/shell/check-full.sh` in every topology for the modules `rust`. A threshold keeps untested code from growing unnoticed. Sources: `SD-09`.

### 3.6 TST-017 Supply-chain audit

`check-full` MUST run `cargo deny check`.

The rule has severity `error`, is checked automatically, and applies to `programs/shell/check-full.sh` in every topology for the modules `rust`. The audit checks advisories, bans, licenses, and sources before integration and release. Sources: `SD-15`.

### 3.7 TST-018 Mutation testing

The release procedure SHOULD run `cargo mutants` before a release tag and leave no missed or unresolved timed-out mutants. It MUST retain timed-out, caught, missed, and non-viable outcomes separately and commit the timeout policy.

The rule has severity `warning`, is verified in a manual review, and applies to the whole project, with its review task anchored at `project-manifest.json`, in every topology for the modules `rust`. Mutation testing shows whether the tests detect deliberate defects, which coverage alone cannot show. Sources: `SD-09`.

The review question is: Did the run use committed timeout settings, leave no missed mutant, and explicitly resolve each timeout without treating it as caught?

## 4. Python module

These rules fix the commands that the lanes run for Python code. This module section applies because the project declares the module `python`.

### 4.1 TST-019 Python tests

`check-fast` MUST run the Python tests with `uv run --locked pytest`.

The rule has severity `error`, is checked automatically, and applies to `programs/shell/check-fast.sh` in every topology for the modules `python`. The locked run uses exactly the interpreter and packages that `uv.lock` pins. Sources: `SD-21`.

### 4.2 TST-020 Python coverage

`check-full` MUST measure the line coverage of the Python code with `pytest-cov` and fail below `coverage_threshold`, 70 percent by default.

The rule has severity `error`, is checked automatically, and applies to `programs/shell/check-full.sh` in every topology for the modules `python`. The Python helpers meet the same coverage threshold as the Rust code. Sources: `SD-21` and `SD-09`.

## 5. Changes in standard set 2.0.1

Review-20261202-01 hardening and ergonomic standard-set refinements: action-plan verification, anti-hollowing inventory and section-span checks, YAML-vs-table milestone parity, strict local SVG images, commit ancestry proofs, priority-based branch-protection readback, schema fixture verification, and expanded technical table/glossary/prose-link ergonomics. The release changes no rule of this standard.
