---
title: "PoW Security Models live forecasts changelog"
document_type: "changelog"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-23"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models live forecasts changelog

This changelog records intentional changes to the live forecasts of PoW Security Models and their consequences. The daily forecast files are not listed.

## CHG-20261223-003

```yaml
id: "CHG-20261223-003"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "forecasts"
  - "programs/python"
breaking: false
```

Repairs the program for days on which the difficulty is adjusted; it would have published nothing on such a day. Difficulty forecasts made after an adjustment no longer count, and each adjustment counts once. The rules now state what an independent check found: which four models passed every stress test, which four did not, and that the 90% range for difficulty is too narrow. The models are unchanged.

## CHG-20261223-002

```yaml
id: "CHG-20261223-002"
date: "2026-12-23"
author: "Ingo Giebel"
category: "feature"
scope:
  - "forecasts"
breaking: false
```

Adds forecasts of fees for one and seven days and of the risk of a 10% fall within seven days (model version `1.1.0`), with their evaluation. The first five models are unchanged.

## CHG-20261223-001

```yaml
id: "CHG-20261223-001"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "forecasts"
breaking: false
```

Starts the live test with five fixed models, their rules and the evaluation on earlier years.
