---
title: "PoW Security Models Shell root changelog"
document_type: "changelog"
status: "current"
version: "0.2.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-15"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models Shell root changelog

This changelog records intentional changes to the Shell language root of PoW Security Models and their consequences.

## CHG-20261215-001

```yaml
id: "CHG-20261215-001"
date: "2026-12-15"
author: "Ingo Giebel"
category: "fix"
scope:
  - "programs/shell/check-deep.sh"
breaking: false
```

Hardens `programs/shell/check-deep.sh` (`TST-028`) to require a clean committed Git working tree by default (`CHECK_DEEP_ALLOW_DIRTY=1` opt-in for local pre-commit debugging), verify that the isolated mutation workspace Git tree digest matches `HEAD^{tree}`, keep `mutants-summary.json` strictly conformant to the `schema_version: 1` lane-evidence contract, and write a companion `.tree-binding.json` receipt recording `reviewed_head`, `head_tree_sha`, `tested_tree_sha`, `dirty`, tracked source/config SHA-256 digests, and full start/end line-and-column mutant spans.

## CHG-20261205-001

```yaml
id: "CHG-20261205-001"
date: "2026-12-05"
author: "Ingo Giebel"
category: "structure"
scope:
  - "programs/shell/"
breaking: false
```

Project Scaffolder created the Shell language root of PoW Security Models from template revision 0.5.4 of standard set 2.0.1.
