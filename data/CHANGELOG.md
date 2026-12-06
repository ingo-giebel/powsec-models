---
title: "PoW Security Models data changelog"
document_type: "changelog"
status: "current"
version: "0.3.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-06"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models data changelog

This changelog records intentional changes in `data` and their consequences.

## CHG-20261206-003

```yaml
id: "CHG-20261206-003"
date: "2026-12-06"
author: "Ingo Giebel"
category: "feature"
scope:
  - "data/dataset-manifest.schema.json"
  - "data/synthetic-baseline-manifest.json"
  - "data/README.md"
breaking: false
```

Added Draft 2020-12 `data/dataset-manifest.schema.json` (`$id: "urn:powsec-models:schema:dataset-manifest:1"`) enforcing `synthetic` (`sources: []`) vs. `empirical` (`sources.minItems: 1`) manifest structure, added `data/synthetic-baseline-manifest.json`, and updated `data/README.md` (`0.3.0`) Table 1 and Section 2 (`PSM-REQ-008` zero unpinned sentinel exceptions).

## CHG-20261206-002

```yaml
id: "CHG-20261206-002"
date: "2026-12-06"
author: "Ingo Giebel"
category: "docs"
scope:
  - "data/README.md"
breaking: false
```

Added Section 2 (`Point-in-time vintage, provenance, and revision policy`) to `data/README.md` (`0.2.0`), requiring `as_of_utc` release timestamps, SHA-256 manifest pinning, explicit `null`/gap flags without silent forward-fill, and immutable vintage revisions for `M1` datasets (`review-20261206-01` `F-13`).

## CHG-20261206-001

```yaml
id: "CHG-20261206-001"
date: "2026-12-06"
author: "Ingo Giebel"
category: "structure"
scope:
  - "data"
breaking: false
```

Initialized the `data/` content area for `M1` empirical calibration and backtest snapshots.
