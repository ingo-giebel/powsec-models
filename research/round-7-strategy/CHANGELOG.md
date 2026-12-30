---
title: "PoW Security Models strategy test 3, indicators, networks and other coins changelog"
document_type: "changelog"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-30"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models strategy test 3, indicators, networks and other coins changelog

This changelog records intentional changes to this directory of PoW Security Models and their consequences.

## CHG-20261230-001

```yaml
id: "CHG-20261230-001"
date: "2026-12-30"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/round-7-strategy/README.md"
breaking: false
```

Corrects the statements named in `review-20261230-02`.

## CHG-20261227-001

```yaml
id: "CHG-20261227-001"
date: "2026-12-27"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/round-7-strategy/AMENDMENTS.txt"
  - "research/round-7-strategy/README.md"
breaking: false
```

Records post-audit amendment 6 in [AMENDMENTS.txt](AMENDMENTS.txt) and [README](README.md) disclosing that `run7.py` (`reliable(..., parts=4, need=3)`) requires same-sign subperiod estimates in at least three of the four equal past subperiods (`cnt >= 60` per subperiod) rather than all four as written in `PLAN.txt:26`, and that the strict 4-of-4 variant was not run. Sealed `PLAN.txt`, `PLAN-B.txt`, `HASHES.txt`, and `run7.py` remain unchanged.

## CHG-20261224-001

```yaml
id: "CHG-20261224-001"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/round-7-strategy"
breaking: false
```

Publishes the plans, programs and results of the third strategy test.
