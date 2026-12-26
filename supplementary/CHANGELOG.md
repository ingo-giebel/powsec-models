---
title: "PoW Security Models supplementary material changelog"
document_type: "changelog"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-26"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models supplementary material changelog

This changelog records intentional changes in `supplementary/` and their consequences.

## CHG-20261226-001

```yaml
id: "CHG-20261226-001"
date: "2026-12-26"
author: "Ingo Giebel"
category: "feature"
scope:
  - "supplementary"
breaking: false
```

Adds 20 primary decisions in sheet 09, with the original 2,445 master entries preserved.

## CHG-20261225-001

```yaml
id: "CHG-20261225-001"
date: "2026-12-25"
author: "Ingo Giebel"
category: "feature"
scope:
  - "supplementary"
breaking: false
```

Adds the catalog of all tested models ([README](README.md) `0.1.0`): `17` stages (`S01`–`S17`, through Round 14), `2,445` rows, and `296` main tests, of which `25` (`8.45%`) met the rule of their plan. The program [build_supplementary.py](build_supplementary.py) writes the workbook [model-outcomes-overview.xlsx](model-outcomes-overview.xlsx), three CSV files, and the [manifest](supplementary-manifest.json) from the committed result files and checks them byte for byte with `--verify`.
