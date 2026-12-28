---
title: "PoW Security Models Python v1.2.0 changelog"
document_type: "changelog"
status: "current"
version: "0.2.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models Python v1.2.0 changelog

This changelog records intentional changes in `legacy/python-v1` and their consequences.

## CHG-20261228-001

```yaml
id: "CHG-20261228-001"
date: "2026-12-28"
author: "Ingo Giebel"
category: "fix"
scope:
  - "legacy/python-v1/README.md"
breaking: false
```

Describes the comparison with the frozen February 2026 simulation as historical replay. The scripts and results are unchanged.

## CHG-20261206-001

```yaml
id: "CHG-20261206-001"
date: "2026-12-06"
author: "Ingo Giebel"
category: "structure"
scope:
  - "legacy/python-v1"
breaking: false
```

Relocated the `v1.2.0` Python modules, `requirements.txt`, and `output/` artifacts into `legacy/python-v1/` without modifying simulation logic.
