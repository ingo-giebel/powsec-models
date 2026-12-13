---
title: "Bind deferred M1 dataset loader invariants and wording cleanups in M2.1"
document_type: "open-item"
status: "current"
version: "0.2.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-13"
design_authority: "Ingo Giebel"
parent: "README.md"
item_id: "OI-20261213-01"
kind: "problem"
state: "closed"
resolution: "done"
importance: "medium"
urgency: "planned"
priority: "P3"
reporter: "Ingo Giebel"
source: "M1 delta acceptance reviews, 2026-12-12 and 2026-12-13"
reported: "2026-12-13"
responsible: "Ingo Giebel"
due: "2026-12-20"
progress: "3/3"
closed: "2026-12-13"
---
# Bind deferred M1 dataset loader invariants and wording cleanups in M2.1

Three nonblocking `P3` follow-ups from the `M1` delta reviews are deferred past `M1` acceptance so the frozen `2023–2026` snapshot and literature trees stay undisturbed, and must be enforced during `M2` Gate `M2.1`.

## 1. Situation

Both exact-revision peer reviews of `M1` evidence `4606463d4a386360f42d27e2a2c947a41cb7ad9f` and draft showcase `9628785a7bdd13f3968270647bff67b8b752dd8f` approved the `M1` deliverables with zero open `P0`, `P1`, or `P2` findings while noting three nonblocking `P3` follow-ups:

1. **Gate `M2.1` dataset cross-record and exact schema-version checks:** Draft 2020-12 JSON Schema validation enforces per-record structure and single-record bounds across all `12` frozen snapshots and `21` registered fixtures, whereas cross-record invariants (`BIP-110` signaling-share arithmetic, inherited chain invalidity across epochs after a failed mandatory signaling window, and dated protocol-capability eligibility joins against `as_of_utc`) and exact `schema_version` compatibility checks belong to the strict Rust loader in Gate `M2.1` (`docs/MILESTONES.md`) and are not yet named explicitly in the written Gate `M2.1` bullet.
2. **Schema and prior-art wording residue:** `data/btc-consensus-epochs.schema.json` describes derived `difficulty` as `"Consensus difficulty target scalar"`, whereas `data/README.md` makes compact target `nbits` authoritative; in addition, `literature/singh-2024-braidpool-dag-decentralized-pool.md` and `literature/voight-2011-p2pool-decentralized-mining-pool.md` retain a generic `"Quantifies incentive-compatibility thresholds"` lead on descriptive decentralized-pool protocol specifications.
3. **Fixtures changelog completeness:** `data/CHANGELOG.md` (`CHG-20261212-002`) records the breaking Table 4 schema `0.4.0` migration including `data/fixtures/`, whereas `data/fixtures/CHANGELOG.md` (`0.3.1`) does not yet carry a dedicated entry for migrating the three `mining-pools-and-bip110` fixtures from `0.3.0` to `0.4.0`.

## 2. Assessment

The importance is `medium` and the urgency is `planned` (`P3`). Both frozen `M1` empirical vintages (`2026-02-17T23:59:59Z` and `2026-12-06T23:59:59Z`) already satisfy all cross-record relations and exact `0.4.0` / `0.3.0` contracts, and no snapshot bytes or SHA-256 manifest pins are affected. Without durable tracking outside `docs/PROJECT-STATUS.md` review-cycle prose, however, the post-acceptance status update could drop the Gate `M2.1` loader requirements or leave minor documentation wording drift unaddressed.

## 3. Options and recommendation

Two timing options exist:

1. **Option A (not recommended before `M1` sign-off):** Edit `docs/MILESTONES.md`, `data/btc-consensus-epochs.schema.json`, `data/fixtures/CHANGELOG.md`, and the two `literature/` files prior to `M1` design-authority acceptance, creating unnecessary churn across already reviewed `M1` trees and requiring a fourth showcase re-bind and review pass for nonblocking `P3` prose.
2. **Option B (recommended):** Record all three follow-ups durably in `open-items/` now, preserve the exact peer-approved `M1` evidence and showcase revisions unchanged for design-authority review, and land all three actions at the start of `M2` Gate `M2.1` without altering frozen empirical observations or snapshot pins.

Option B is selected because both peer reviews explicitly accepted post-`M1` deferral conditional on durable tracking.

## 4. Decision

Tracked as scheduled technical work for `M2` Gate `M2.1` (`due: 2026-12-20`), preserving frozen `M1` observation bytes and manifest pins unchanged.

## 5. Actions

Table 1 lists the actions of this item.

**Table 1.** Actions. `Action` states the step and its evidence, `Assignee and due` names who carries it out and by when, and `State` is `open`, `in-progress`, `done`, or `dropped`.

| Action | Assignee and due | State |
|---|---|---|
| Bind exact `schema_version` and cross-record dataset loader checks plus `0.4.0` negative controls in Gate `M2.1` | Ingo Giebel, 2026-12-20 | done |
| Clarify Table 1 derived `difficulty` wording and the two decentralized-pool protocol leads without changing frozen data | Ingo Giebel, 2026-12-20 | done |
| Record the Table 4 schema `0.4.0` migration of the three `mining-pools-and-bip110` fixtures in `data/fixtures/CHANGELOG.md` | Ingo Giebel, 2026-12-20 | done |

## 6. Log

The log records every step in order:

- 2026-12-13 Ingo Giebel: filed and triaged the three nonblocking `P3` follow-ups from the `M1` delta reviews for `M2` Gate `M2.1` execution so the peer-approved `M1` candidate trees stay untouched ahead of design-authority acceptance.
- 2026-12-13 Ingo Giebel: following `M1` design-authority acceptance, bound exact dataset `schema_version` and Table 4 cross-record checks in `docs/MILESTONES.md` Gate `M2.1` and implemented them in `powsec_core::dataset` (with unit tests rejecting all eight cross-record mutant classes and verifying all three frozen manifests and twelve snapshots), registered `0.4.0` negative control fixtures in `project-manifest.json` and `data/fixtures/`, clarified derived `difficulty` in `data/btc-consensus-epochs.schema.json` and the two decentralized-pool protocol leads in `literature/`, and recorded the `0.4.0` fixture migration in `data/fixtures/CHANGELOG.md` without modifying any frozen snapshot or manifest pin.

## 7. Incorporation

Incorporated into [MILESTONES](../docs/MILESTONES.md) (`0.8.1`, Gate `M2.1`), `programs/rust/powsec-core/src/dataset.rs`, [project-manifest.json](../project-manifest.json), `data/btc-consensus-epochs.schema.json`, [CHANGELOG](../data/fixtures/CHANGELOG.md) (`0.4.0`), [singh-2024-braidpool-dag-decentralized-pool](../literature/singh-2024-braidpool-dag-decentralized-pool.md) (`0.1.3`), and [voight-2011-p2pool-decentralized-mining-pool](../literature/voight-2011-p2pool-decentralized-mining-pool.md) (`0.1.3`).
