---
title: "Review template"
document_type: "operations-guide"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-05"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# Review template

This template defines the structure of a review document `review-YYYYMMDD-nn.md`, where `YYYYMMDD` is the creation date and `nn` the two-digit sequence number of the day. Copy it, keep the four sections, and replace every placeholder in angle brackets. Each finding carries a fenced `yaml` record so that the completion rules of Section 4 can be verified before the review is deleted ahead of a release tag.

## 1. Review header

Section 1 of a review holds the header record of Listing 1. The assessed commit is the full Git object ID in the repository's object format, and `assessed_object` names the reviewed artifacts with their versions.

```yaml
review_id: "review-YYYYMMDD-nn"
review_date: "YYYY-MM-DD"
reviewer: "<reviewer or model name>"
design_authority: "Ingo Giebel"
assessed_commit: "<full Git object ID>"
assessed_object: "<reviewed artifacts with versions>"
target_release: "<next release tag or milestone>"
companion_action_plan: "none"
review_status: "open"
```

**Listing 1.** Review header record; `companion_action_plan` names `review-YYYYMMDD-nn-action-plan.md` when an action plan exists, and `review_status` is `open`, `in-progress`, or `done`.

## 2. Executive summary and scope

Section 2 states the assessed scope, what was verified in files and what was assumed, the overall verdict, and the number of findings per priority: `P1` for a critical correctness, safety, or data-loss risk, `P2` for a material contract or operability gap, and `P3` for a minor simplification or editorial improvement. Table 1 shows the summary table that every review contains.

**Table 1.** Summary table of a review. `Finding` names the identifier and priority, `Title and scope` summarizes the issue, and `Verdict` states the current verdict.

| Finding | Title and scope | Verdict |
|---|---|---|
| F-01 P1 | `<short title>` (`<affected artifact>`) | `pending` |
| F-02 P2 | `<short title>` (`<affected artifact>`) | `pending` |

## 3. Detailed findings

Section 3 has one subsection `### 3.N F-NN — <title>` per finding in priority order. Each subsection describes the observation, why it matters, and the proposed correction in single-line paragraphs, and it contains the record of Listing 2.

```yaml
finding_id: "F-01"
priority: "P1"
affected:
  - "<path or requirement identifier>"
verdict: "pending"
verdict_by: "Ingo Giebel"
verdict_rationale: ""
action_plan_ref: "inline"
target_milestone: "current"
implementation_log: ""
verification_log: ""
status: "open"
```

**Listing 2.** Finding record; `verdict` is `pending`, `rejected`, `accepted`, `accepted-modified`, or `deferred-to-release`, `action_plan_ref` names an action package `AP-NN` when an action plan carries the work, and `status` is `open`, `in-progress`, or `done`.

## 4. Completion rules

A review is complete, and may be deleted before the next release tag, when all of the following conditions hold:

1. `review_status` in the header record is `done`.
2. Every finding record has `status` `done` and a verdict other than `pending`.
3. Every finding with verdict `rejected` has a nonempty `verdict_rationale`.
4. Every other finding has a nonempty `implementation_log` and a `verification_log` that starts with `passed:`.
5. Every finding with verdict `deferred-to-release` names a later milestone or release in `target_milestone`, which the requirements or [MILESTONES](../docs/MILESTONES.md) record and [PROJECT-STATUS](../docs/PROJECT-STATUS.md) names among the next steps, so that the finding survives the deletion of the review.
