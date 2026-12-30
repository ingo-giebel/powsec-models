---
title: "PoW Security Models Round 16 time-delay networks changelog"
document_type: "changelog"
status: "current"
version: "0.2.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-30"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models Round 16 time-delay networks changelog

This changelog records intentional changes to this directory of PoW Security Models and their consequences.

## CHG-20261230-001

```yaml
id: "CHG-20261230-001"
date: "2026-12-30"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/round-16-tdnn/README.md"
breaking: false
```

Corrects the statements named in `review-20261230-02`.

## CHG-20261226-002

```yaml
id: "CHG-20261226-002"
date: "2026-12-26"
author: "Ingo Giebel"
category: "docs"
scope:
  - "research/round-16-tdnn"
breaking: false
```

Documents the independent second-program verification (`research/checks/round-16-second-program/recalc16.py`, `1,923` checks, `0` failed), the `+7` seed offset between the main holdout run and the `W63` window-sensitivity diagnostic, and the `803 -> 566` Binance transfer pair accounting while keeping sealed `AMENDMENTS.txt` and all result files unchanged.

## CHG-20261226-001

```yaml
id: "CHG-20261226-001"
date: "2026-12-26"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/round-16-tdnn"
breaking: false
```

Records five time-delay designs, the validation boundary correction, seven negative primary tests and the failed shuffled-training control without replacing the historical results.
