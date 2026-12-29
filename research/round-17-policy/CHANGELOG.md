---
title: "PoW Security Models Round 17 Buy/Sell/Hold decision rules and neural policy representations changelog"
document_type: "changelog"
status: "current"
version: "0.3.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models Round 17 Buy/Sell/Hold decision rules and neural policy representations changelog

This changelog records intentional changes to this directory of PoW Security Models and their consequences.

## CHG-20261229-001

```yaml
id: "CHG-20261229-001"
date: "2026-12-29"
author: "Ingo Giebel"
category: "docs"
scope:
  - "research/round-17-policy/CHANGELOG.md"
breaking: false
```

Clarifies `CHG-20261228-001` (`4770f56..5402649`): that revision changed four lines of `research/round-17-policy/README.md` (`0.2.1`), replacing `"pre-registered"` with `"planned"` on lines `21`, `23`, and `41` and `"Pre-registered plan, sealed"` with `"Plan, written and sealed"` on line `104`, and added no `"replay"` description of the historical tests.

## CHG-20261228-001

```yaml
id: "CHG-20261228-001"
date: "2026-12-28"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/round-17-policy/README.md"
breaking: false
```

Describes the decision rules and thresholds as planned before the run and the historical tests as replay, without changing the sealed plan or ledger.

## CHG-20261226-002

```yaml
id: "CHG-20261226-002"
date: "2026-12-26"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/round-17-policy"
breaking: false
```

Adds `AMENDMENTS.txt` recording the thirteen post-run precision and plan-vs-code findings from the independent second-program recalculation and raw fill-ledger replay (`research/checks/round-17-second-program/recalc17.py`, `<= $1.77e-8` terminal-wealth discrepancy) without modifying any sealed file.

## CHG-20261226-001

```yaml
id: "CHG-20261226-001"
date: "2026-12-26"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/round-17-policy"
breaking: false
```

Publishes the pre-registered plan, sealed SHA-256 hashes, causal data/rules/policy scripts, pre-2020 validation lock, 2020–2026 Bitcoin holdout comparison, 98-market and 483-coin survivorship-free transfer results, 2022 truncation controls, and infographic curves and policy surfaces for Round 17.
