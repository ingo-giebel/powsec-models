---
title: "PoW Security Models showcases changelog"
document_type: "changelog"
status: "current"
version: "0.10.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-15"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models showcases changelog

This changelog records additions and updates to milestone showcase files.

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
