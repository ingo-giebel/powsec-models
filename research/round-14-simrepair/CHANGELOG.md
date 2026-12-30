---
title: "PoW Security Models Round 14 coupled simulation realism repair and December holdout changelog"
document_type: "changelog"
status: "current"
version: "0.3.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-30"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models Round 14 coupled simulation realism repair and December holdout changelog

This changelog records intentional changes to this directory of PoW Security Models and their consequences.

## CHG-20261230-001

```yaml
id: "CHG-20261230-001"
date: "2026-12-30"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/round-14-simrepair/README.md"
breaking: false
```

Corrects the statements named in `review-20261230-02`.

## CHG-20261228-001

```yaml
id: "CHG-20261228-001"
date: "2026-12-28"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/round-14-simrepair/README.md"
  - "research/round-14-simrepair/AMENDMENTS.txt"
breaking: false
```

Distinguishes the remediated disabled-link replay from the original run and reports the December holdout ETF error ratio as `1.399x` (`15,765.59 / 11,265.52`).

## CHG-20261227-001

```yaml
id: "CHG-20261227-001"
date: "2026-12-27"
author: "Ingo Giebel"
category: "fix"
scope:
  - "research/round-14-simrepair/AMENDMENTS.txt"
  - "research/round-14-simrepair/README.md"
  - "research/round-14-simrepair/remediated_ablation14.json"
breaking: false
```

Adds `remediated_ablation14.json` and dated Finding 10 in `AMENDMENTS.txt` recording the `D-01` and `D-02` switched-off counterfactual ablation reruns and exact per-experiment collapse-date shifts relative to `v2.1.0` while preserving all sealed `HASHES.txt` files untouched.

## CHG-20261225-001

```yaml
id: "CHG-20261225-001"
date: "2026-12-25"
author: "Ingo Giebel"
category: "content"
scope:
  - "research/round-14-simrepair"
breaking: false
```

Publishes the sealed plan, pre-score deviation note, post-run counter-read amendments, calibration and evaluation programs, raw December 2026 holdout observations, per-cell diagnostic hindcast summaries, and December 7–24, 2026 out-of-sample holdout results for Round 14 (`Track M5.2`).
