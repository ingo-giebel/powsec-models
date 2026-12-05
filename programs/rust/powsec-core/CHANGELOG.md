---
title: "powsec-core changelog"
document_type: "changelog"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-06"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# powsec-core changelog

This changelog records intentional changes in `programs/rust/powsec-core` and their consequences.

## CHG-20261206-001

```yaml
id: "CHG-20261206-001"
date: "2026-12-06"
author: "Ingo Giebel"
category: "feature"
scope:
  - "programs/rust/powsec-core"
breaking: false
```

Initialized `powsec-core` with configuration-driven protocol difficulty-epoch validation, vulnerability-window dilation, and consensus clamp primitives (`PSM-REQ-001`, `PSM-REQ-004`).
