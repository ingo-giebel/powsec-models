---
title: "Action plan template"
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
# Action plan template

This template defines the structure of an optional action plan `review-YYYYMMDD-nn-action-plan.md`, which accompanies a review when its changes span several areas, execution waves, or open decisions. An action plan records proposed decisions, ordered action packages, and acceptance criteria; creating it authorizes no implementation and closes no finding.

## 1. Plan header

Section 1 identifies the parent review, the assessed commit, and the commit on which the plan was written, and it states the permitted change scope and whether implementation is authorized. Listing 1 shows the header record.

```yaml
action_plan_id: "review-YYYYMMDD-nn-action-plan"
parent_review: "review-YYYYMMDD-nn.md"
created_date: "YYYY-MM-DD"
design_authority: "Ingo Giebel"
assessed_commit: "<full Git object ID>"
planning_baseline: "<full Git object ID>"
target_release: "<next release tag or milestone>"
plan_status: "open"
```

**Listing 1.** Action-plan header record; `plan_status` is `open`, `in-progress`, or `done`.

The parent review names this plan in `companion_action_plan`, and each finding that the plan carries names its closing package in `action_plan_ref`.

## 2. Design-authority decisions

Section 2 lists the choices that the design authority still has to make, each as a decision `D-NN` with the alternatives, the recommendation in the surrounding prose, the compatibility consequence, and the packages that wait for it. Decisions already recorded elsewhere are referenced by their identifiers and not reopened. Listing 2 shows a pending decision record.

```yaml
decision_id: "D-01"
title: "<short decision title>"
related_findings:
  - "F-01"
options_summary: "<alternatives and their tradeoffs>"
decision_status: "pending"
selected_option: ""
decided_by: "Ingo Giebel"
decided_date: ""
rationale_and_constraints: ""
```

**Listing 2.** Decision record; `selected_option`, `decided_date`, and the rationale stay empty until the design authority decides.

## 3. Ordered action packages

Section 3 maps every finding of the parent review to action packages `AP-NN`, ordered by safety, prerequisites, and integration needs, with acyclic dependencies. Table 1 summarizes the order; one subsection `### 3.N AP-NN — <title>` per package then states the outcome, the affected and proposed paths, and acceptance criteria that name observable results and negative cases.

**Table 1.** Package order. `Package` names the identifier, priority, and wave, `Findings` lists the addressed findings, and `Prerequisites` lists the packages and decisions it waits for.

| Package | Findings | Prerequisites |
|---|---|---|
| `AP-01` P1, wave 0 | `F-01` | None |
| `AP-02` P2, wave 1 | `F-02` | `AP-01`, `D-01` |

Listing 3 shows the record that every package subsection contains.

```yaml
package_id: "AP-01"
priority: "P1"
execution_wave: "0"
owner_role: "<responsible role>"
addresses_findings:
  - "F-01"
depends_on_decisions: []
depends_on_packages: []
affected_paths:
  - "<existing path>"
proposed_paths: []
acceptance_criteria:
  - "<observable success condition>"
  - "<negative case>"
target_milestone: "current"
implementation_log: ""
verification_log: ""
status: "open"
```

**Listing 3.** Action-package record; a package is `done` only when its acceptance criteria hold and its logs name the implementing commit and the executed verification.

## 4. Completion rules

An action plan is complete, and may be deleted with its parent review before the next release tag, when all of the following conditions hold:

1. `plan_status` in the header record is `done`.
2. Every decision record has `decision_status` `decided`, a nonempty `selected_option`, a decision date, and its binding constraints.
3. Every package has `status` `done`, a nonempty `implementation_log`, and a `verification_log` that starts with `passed:`.
4. Every finding of the parent review is covered by at least one package.
5. Every referenced identifier resolves.
6. The package dependencies are acyclic.
7. Every finding of the parent review has a final verdict and `status` `done`.
