---
title: "PoW Security Models research round 15, networks that change while learning changelog"
document_type: "changelog"
status: "current"
version: "0.2.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models research round 15, networks that change while learning changelog

This changelog records intentional changes to this directory of PoW Security Models and their consequences.

## CHG-20261227-001

```yaml
id: "CHG-20261227-001"
date: "2026-12-27"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/round-15-selfmod/README.md"
breaking: false
```

Clarifies in [README](README.md) Section 2 that Round 15's paired bootstrap interval compares the selected router against the volatility rule `SWING` rather than a matched frozen twin (matched static-topology twins were introduced in Round 19).

## CHG-20261226-002

```yaml
id: "CHG-20261226-002"
date: "2026-12-26"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/round-15-selfmod"
breaking: false
```

Adds `AMENDMENTS.txt` recording the ten post-run precision and plan-vs-code findings from the independent second-program verification (`research/checks/round-15-second-program/recalc15.py`, `0.0` maximum discrepancy) while keeping every sealed script and result file unchanged.

## CHG-20261226-001

```yaml
id: "CHG-20261226-001"
date: "2026-12-26"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/round-15-selfmod"
breaking: false
```

Publishes the preregistered adaptive learners, validation lock, two historical tests, multiplicity and causality checks, and structural measurements. No primary test passed.
