---
title: "PoW Security Models configuration changelog"
document_type: "changelog"
status: "current"
version: "0.2.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-06"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models configuration changelog

This changelog records intentional changes in `configuration/` and their consequences.

## CHG-20261206-002

```yaml
id: "CHG-20261206-002"
date: "2026-12-06"
author: "Ingo Giebel"
category: "fix"
scope:
  - "configuration/scenario.schema.json"
breaking: false
```

Bounded `epoch_blocks` and `confirmation_depth_blocks` at `4294967295` (`u32::MAX`) so structurally valid scenarios fit Rust `u32` schedule fields (`review-20261206-02` `F-08`).

## CHG-20261206-001

```yaml
id: "CHG-20261206-001"
date: "2026-12-06"
author: "Ingo Giebel"
category: "feature"
scope:
  - "configuration"
breaking: false
```

Added `scenario.schema.json` (JSON Schema Draft 2020-12) and `baseline-bitcoin-2026.json` specifying zero-magic-number scenario configurations across all five coupled `v2.0` engines.
