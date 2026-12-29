---
title: "PoW Security Models second program for Round 20 coupled cyclic neural policies changelog"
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
# PoW Security Models second program for Round 20 coupled cyclic neural policies changelog

This changelog records intentional changes to this directory of PoW Security Models and their consequences.

## CHG-20261229-001

```yaml
id: "CHG-20261229-001"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/checks/round-20-second-program/README.md"
breaking: false
```

Documents in [README.md](README.md) that [recalc20.py](recalc20.py) pins the five safe-Rust source digests reviewed at commit `6258ac0` and gives the clean-clone `git checkout 6258ac0` commands for both offline modes without altering sealed files or [HASHES.txt](HASHES.txt).

## CHG-20261228-001

```yaml
id: "CHG-20261228-001"
date: "2026-12-28"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/checks/round-20-second-program/README.md"
breaking: false
```

Records the December 27 qualification of the independent check: the neural hyperparameter selection history was not archived, so the final settings cannot establish how they were selected.

## CHG-20261227-001

```yaml
id: "CHG-20261227-001"
date: "2026-12-27"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/checks/round-20-second-program"
breaking: false
```

Publishes the independent Round 20 verifier, deterministic audit results and seals. Replays all 63 Rust receipts and checks data availability, ledgers, causality and multiplicity. Records the internal Bellman horizon, adjoint workspace and other interpretation limits without changing the historical verdict.
