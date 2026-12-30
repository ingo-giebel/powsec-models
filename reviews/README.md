---
title: "PoW Security Models review index"
document_type: "readme"
status: "current"
version: "0.9.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-30"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models review index

This directory holds the reviews of PoW Security Models, their optional action plans, and the templates that both follow. A review records findings for the design authority, so a reviewed artifact changes only after the design authority has decided the finding.

## 1. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file or directory, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [action-plan-template](action-plan-template.md) | Template for action plans |
| [review-20261227-01](review-20261227-01.md) | Review of commit `023583c` |
| [review-20261227-01-action-plan](review-20261227-01-action-plan.md) | Action plan for review 2026-12-27-01 |
| [review-20261228-01](review-20261228-01.md) | Review of commit `4770f56`; `done` (32/32 findings) |
| [review-20261228-01-action-plan](review-20261228-01-action-plan.md) | Action plan for review 2026-12-28-01; `done` (9/9 packages) |
| [review-20261228-02](review-20261228-02.md) | Review of commit `5402649` |
| [review-20261228-02-action-plan](review-20261228-02-action-plan.md) | Action plan for review 2026-12-28-02 |
| [review-20261229-01](review-20261229-01.md) | Review of commit `80d4b48` |
| [review-20261229-01-action-plan](review-20261229-01-action-plan.md) | Action plan for review 2026-12-29-01 |
| [review-20261230-01](review-20261230-01.md) | Review of commit `78a3e34` |
| [review-20261230-02](review-20261230-02.md) | Review of commit `0f2f18f` |
| [review-template](review-template.md) | Template for review documents |

## 2. Lifecycle

Every review passes through the following steps:

1. The reviewer files the review as `review-YYYYMMDD-NN.md` from [review-template](review-template.md).
2. An agent commits the review unchanged before anything is added.
3. The design authority decides a verdict for every finding.
4. The implementer changes the owning artifacts and completes the logs of each finding.
5. Before the next release tag, every finding of every review has a verdict and is done or deferred to a later milestone or release that the requirements or [MILESTONES](../docs/MILESTONES.md) record and [PROJECT-STATUS](../docs/PROJECT-STATUS.md) names among the next steps.
6. The completed review remains in this directory until then, and only then is it removed with `git rm` before the tag.

This directory keeps no CHANGELOG, because each review records its own decisions and Git history retains removed reviews.
