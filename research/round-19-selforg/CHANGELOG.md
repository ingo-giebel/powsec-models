---
title: "PoW Security Models Round 19 self-organizing and self-modifying networks changelog"
document_type: "changelog"
status: "current"
version: "0.3.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models Round 19 self-organizing and self-modifying networks changelog

This changelog records intentional changes to this directory of PoW Security Models and their consequences.

## CHG-20261229-001

```yaml
id: "CHG-20261229-001"
date: "2026-12-29"
author: "Ingo Giebel"
category: "docs"
scope:
  - "research/round-19-selforg/README.md"
breaking: false
```

Describes the plan hash check and links the second program that checked the sealed files. Neither provides an independent time stamp for the choices.

## CHG-20261228-001

```yaml
id: "CHG-20261228-001"
date: "2026-12-28"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/round-19-selforg/README.md"
breaking: false
```

Separates the seven planned architecture comparisons from the post-hoc correction run that used an already seen holdout.

## CHG-20261227-002

```yaml
id: "CHG-20261227-002"
date: "2026-12-27"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/round-19-selforg"
breaking: false
```

Adds `AMENDMENTS.txt` (seven code defects and eleven reading limits found after the first run), the sealed post-hoc correction program `correction19.py`, its output `correction19.json`, and `README.md`. No first-run file was changed.

## CHG-20261227-001

```yaml
id: "CHG-20261227-001"
date: "2026-12-27"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/round-19-selforg"
breaking: false
```

Freezes the Round 19 plan, six programs, and first-run results in git as they were produced.
