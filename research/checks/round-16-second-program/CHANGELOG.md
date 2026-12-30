---
title: "PoW Security Models second program for Round 16 time-delay neural networks changelog"
document_type: "changelog"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-30"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models second program for Round 16 time-delay neural networks changelog

This changelog records intentional changes to this directory of PoW Security Models and their consequences.

## CHG-20261230-001

```yaml
id: "CHG-20261230-001"
date: "2026-12-30"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/checks/round-16-second-program/README.md"
breaking: false
```

Corrects the statements named in `review-20261230-02`.

## CHG-20261226-001

```yaml
id: "CHG-20261226-001"
date: "2026-12-26"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/checks/round-16-second-program"
breaking: false
```

Publishes the independent standalone second-program verifier (`recalc16.py`), its deterministic output (`recalc16.json`), the amendment proposal (`AMENDMENT_PROPOSAL.txt`) and this documentation for Round 16 (`round-16-tdnn`). The pre-existing lines 1-360 of the verifier (seals, `Audit` class, archived pre-lock diff, static plan-vs-code checks) were kept and only reformatted by `ruff format`; one unbalanced regex in the pre-existing tie-break flag was corrected. Part 2-4 were added: offline recalculation of validation, holdout, text report, strategy, transfer, control and kernel tables; an optional raw rebuild of the daily Bitcoin panel; fourteen counter-read findings; determinism gates; and the guarded entry point.

Consequences: all published Round 16 tables reproduce with 0 failed checks; the `0/7` primary verdict and `all_controls_passed = False` stand; the numbered findings are handed to the Round 16 lead for an amendment decision.
