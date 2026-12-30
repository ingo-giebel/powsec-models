---
title: "PoW Security Models checks of the forecast research changelog"
document_type: "changelog"
status: "current"
version: "0.17.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-30"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models checks of the forecast research changelog

This changelog records intentional changes to this part of the forecast research of PoW Security Models and their consequences.

## CHG-20261230-001

```yaml
id: "CHG-20261230-001"
date: "2026-12-30"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/checks/README.md"
breaking: false
```

Corrects the statements named in `review-20261230-02`.

## CHG-20261229-001

```yaml
id: "CHG-20261229-001"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/checks/README.md"
breaking: false
```

Records `powsec-cli` `2.2.0-alpha.1` as the producer of the stored independent checks, separately from the active workspace version.

## CHG-20261227-002

```yaml
id: "CHG-20261227-002"
date: "2026-12-27"
author: "Ingo Giebel"
category: "feature"
scope:
  - "research/checks/share-matched-null.py"
  - "research/checks/README.md"
breaking: false
```

Adds [share-matched-null.py](share-matched-null.py) comparing the uniform (`1/3, 1/3, 1/3`) and empirical asset-share-matched reversible Markov random-strategy nulls across all 17 Round 9 strategies, 2 crude rules, passive Bitcoin (negative case `p = 1.0000`), and the Round 10 Joint model solely from committed CSV artifacts.

## CHG-20261227-001

```yaml
id: "CHG-20261227-001"
date: "2026-12-27"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/checks"
breaking: false
```

Adds standalone second programs and deterministic audit records for Round 18 (`round-18-second-program/recalc18.py`, `4,553` numerical checks within `<= 7.34e-12` bps, `0/6` primaries), Round 19 (`round-19-second-program/recalc19.py`, `16` seals, `< $3.4e-8` terminal replay error, `0/7` primaries both registered and corrected, dual truncation/shock prefix tests), and Round 20 (`round-20-second-program/recalc20.py`, `9` seals, `18` raw input digests, `63` complete Rust receipts across `103,761` records within `<= $2.57e-8` daily wealth error, `0/9` primaries, exact normalized-ReLU adjoint verification).

## CHG-20261226-001

```yaml
id: "CHG-20261226-001"
date: "2026-12-26"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/checks"
breaking: false
```

Adds standalone distinct-model second programs and deterministic audit records for Round 15 (`round-15-second-program/recalc15.py`, `0.0` max discrepancy, 10 findings), Round 16 (`round-16-second-program/recalc16.py` and `AMENDMENT_PROPOSAL.txt`, `1,923` checks, `0` failed, `4.3e-11` exact-identity max discrepancy, 14 findings), and Round 17 (`round-17-second-program/recalc17.py`, `<= $1.77e-8` terminal-wealth discrepancy across 16 replayed strategy fill ledgers, 13 findings).

## CHG-20261225-003

```yaml
id: "CHG-20261225-003"
date: "2026-12-25"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/checks"
breaking: false
```

Adds a standalone second program (`recalc14.py`), deterministic recalculation record (`recalc14.json`), and nine precision counter-read findings for Round 14 coupled simulation repair and the December 7–24, 2026 post-`M3` holdout.

## CHG-20261225-002

```yaml
id: "CHG-20261225-002"
date: "2026-12-25"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/checks"
breaking: false
```

Adds a second program (`recalc13.py`), blind Step A native-calendar sensitivity check, and full audit output for exogenous macro-credit networks (strategy test 9).

## CHG-20261225-001

```yaml
id: "CHG-20261225-001"
date: "2026-12-25"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/checks"
breaking: false
```

Adds a second program for networks that rebuild themselves.

## CHG-20261224-011

```yaml
id: "CHG-20261224-011"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/checks"
breaking: false
```

Adds a second program for alarms without a rhythm.

## CHG-20261224-010

```yaml
id: "CHG-20261224-010"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/checks"
breaking: false
```

Adds a second program for the joint model.

## CHG-20261224-009

```yaml
id: "CHG-20261224-009"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/checks"
breaking: false
```

Adds two checks of the leading model and corrects a statement on look-ahead. No conclusion changes.

## CHG-20261224-008

```yaml
id: "CHG-20261224-008"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/checks"
breaking: false
```

Adds a second program for the value of the calls.

## CHG-20261224-007

```yaml
id: "CHG-20261224-007"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/checks"
breaking: false
```

Adds a check that scores the daily calls of the strategies from the close of the trade. No conclusion changes.

## CHG-20261224-006

```yaml
id: "CHG-20261224-006"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/checks"
breaking: false
```

Adds a second program for the daily calls of the strategies.

## CHG-20261224-005

```yaml
id: "CHG-20261224-005"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/checks"
breaking: false
```

Adds the audit of the strategy tests and the correction of their halving input.

## CHG-20261224-004

```yaml
id: "CHG-20261224-004"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/checks"
breaking: false
```

Adds the second program for round 5 with its output. No earlier result changed.

## CHG-20261224-003

```yaml
id: "CHG-20261224-003"
date: "2026-12-24"
author: "Ingo Giebel"
category: "docs"
scope:
  - "research/checks"
breaking: false
```

`README.md` says how to start the programs.

## CHG-20261224-002

```yaml
id: "CHG-20261224-002"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/checks"
breaking: false
```

Adds the second program and the audit of round 4, the later checks of December 23, 2026 and the checks of the simulation. No earlier file changed.

## CHG-20261224-001

```yaml
id: "CHG-20261224-001"
date: "2026-12-24"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/checks"
breaking: false
```

Publishes the second programs, the stress tests and the audit programs with their results.
