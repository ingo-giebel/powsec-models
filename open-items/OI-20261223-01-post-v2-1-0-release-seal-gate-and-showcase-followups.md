---
title: "Retire or pin the release-seal gate and close review follow-ups after v2.1.0"
document_type: "open-item"
status: "current"
version: "0.5.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-31"
design_authority: "Ingo Giebel"
parent: "README.md"
item_id: "OI-20261223-01"
kind: "problem"
state: "closed"
resolution: "done"
importance: "medium"
urgency: "planned"
priority: "P3"
reporter: "Ingo Giebel"
source: "M3 and M4 joint exact-revision re-review, round 2, 2026-12-23"
reported: "2026-12-23"
responsible: "Ingo Giebel"
due: "2027-01-15"
progress: "5/5"
closed: "2026-12-31"
---
# Retire or pin the release-seal gate and close review follow-ups after v2.1.0

Five nonblocking follow-ups from the second-round `M3` and `M4` re-review are deferred past design-authority acceptance so that the peer-approved revisions stay byte-identical, and must be closed at acceptance, at deposit, or at the first version bump after `v2.1.0`.

## 1. Situation

Both exact-revision re-reviews of implementation `44a3598cdeef8a159e702a8c96cb58ec8faaed3f` and bundle `6ca80a715bca7d64a457f741eac3478bf41bf2c6` approved the `M3` and `M4` deliverables on 2026-12-23 with zero open `P0`, `P1`, `P2`, or `P3` findings. The architectural review recorded six notes that change no published claim; five of them need a later change, and the sixth is a rule for future review packets:

1. **Mutation carry-forward audit:** The audit that binds every carried caught mutant to its killing test skips scopes whose production sources are byte-identical to the reviewed revision, even when test sources differ. In a synthetic commit that removed all thirteen tests of `m33_early_warning.rs`, the audit still reported a complete binding. At `44a3598` this has no effect, because the only change below `tests/` since the five latest receipt revisions is the added `release_seal_gate.rs`.
2. **Showcase wording:** `docs/showcase/M3.html` describes two mutation scopes as run on the "final Rust tree"; the paper's "final production source tree" is exact, because the gate test and the workspace version were added after those runs.
3. **Dates:** The manuscript is dated 2026-12-22 and `paper/.zenodo.json` carries `2026-12-23`.
4. **Gate after release:** `release_seal_gate.rs` ties the workspace version and the printed report seals to the published paper, so the first version bump after `v2.1.0` fails the gate.
5. **Ungated digest:** The manifest digest in `paper/README.md` is correct but is not covered by the gate.

## 2. Assessment

The importance is `medium` and the urgency is `planned` (`P3`). None of the five notes changes a published number, seal, figure, or test result at the reviewed revisions. Left open, the gate would fail at the next routine version bump and invite editing the published paper to satisfy a test, the showcase would carry a less exact phrase into its accepted state, and the deposit metadata could drift from the reviewed manuscript date.

## 3. Options and recommendation

Two timing options exist:

1. **Option A (not recommended before acceptance):** Fold all five notes into the reviewed trees now. This creates a new implementation revision, a new PDF and source tarball, and a third review round for notes that the review itself classified as nonblocking.
2. **Option B (recommended):** Keep `44a3598` and `6ca80a7` byte-identical until design-authority acceptance, record the five follow-ups here, and close each one where it belongs: the showcase wording when the showcase is regenerated for acceptance, the date rule at deposit, the gate and the digest at the first version bump after `v2.1.0`, and the audit rule before the audit is used again.

Option B is selected because the re-review states that none of the notes needs a new round.

## 4. Decision

Tracked as scheduled technical work after `v2.1.0` acceptance (`due: 2027-01-15`). The reviewed revisions stay unchanged until the design authority decides on acceptance.

## 5. Actions

Table 1 lists the actions of this item.

**Table 1.** Actions. `Action` states the step and its evidence, `Assignee and due` names who carries it out and by when, and `State` is `open`, `in-progress`, `done`, or `dropped`.

| Action | Assignee and due | State |
|---|---|---|
| Run the killer-binding check of the mutation carry-forward audit on every scope, also when only test sources differ, and add a removed-test negative control | Ingo Giebel, 2026-12-30 | done |
| Regenerate `docs/showcase/M3.html` for acceptance with "final production source tree" in place of "final Rust tree" | Ingo Giebel, 2026-12-30 | done |
| At Zenodo deposit, set only `publication_date` in `paper/.zenodo.json` and keep the reviewed manuscript date | Ingo Giebel, 2027-01-15 | done |
| At the first workspace version bump after `v2.1.0`, retire `release_seal_gate.rs` or pin it to the `v2.1.0` seals | Ingo Giebel, 2027-01-15 | done |
| Extend the release-seal gate to the manifest digest printed in `paper/README.md` | Ingo Giebel, 2027-01-15 | done |

## 6. Log

The log records every step in order:

- 2026-12-23 Ingo Giebel: filed and triaged the five nonblocking follow-ups from the second-round `M3` and `M4` re-review, so that the peer-approved revisions `44a3598` and `6ca80a7` stay untouched ahead of design-authority acceptance.
- 2026-12-23 Ingo Giebel: closed the first action and set the item to `in-progress`. The mutation carry-forward audit now runs its killer-binding check on every scope, also when only test sources differ between the receipt revision and the target revision. At `44a3598cdeef8a159e702a8c96cb58ec8faaed3f` it checks the `5` scopes with changed test sources (`stage0`, `hindcast`, `scorecard`, `early-warning`, `powsec-cli`) and binds `4,428` caught mutants strongly with `0` weak; the published carried totals are unchanged. A control commit that empties `m33_early_warning.rs` reports `14` weak kills and fails the check, where the earlier audit version still passed. The control is rerun after every change to the audit. No reviewed artifact changed.
- 2026-12-25 Ingo Giebel: closed the second action (`2/5`) upon formal `M3` and `M4` acceptance and `v2.1.0` release publication; the accepted `docs/showcase/M3.html` bound to `2071fa255fde02072ea629f71e33d463006f8831` uses the exact `"final production source tree"` wording in both metadata and prose.
- 2026-12-25 Ingo Giebel: closed the fourth and fifth actions (`4/5`) when opening the `2.2.0-alpha.1` workspace for Milestone `M5`; `release_seal_gate.rs` now pins the `v2.1.0` manuscript report seals and committed figure digests across post-`v2.1.0` crate versions (while still checking fresh numerical CSV and normalized SVG replay invariants) and verifies the `backtest-manifest.json` prefix (`d93d43a90491`) printed in `paper/README.md`. Only the Zenodo deposit date action (`M6`) remains open.
- 2026-12-31 Ingo Giebel: closed the third action (`5/5`) and the item. The `2.2.0` preprint was published on Zenodo as `10.5281/zenodo.25836458` on December 31, 2026. The record, the reviewed manuscript and `paper/.zenodo.json` in tag `v2.2.0` all carry the date `2026-12-31`, so no file had to change.

## 7. Incorporation

Incorporated into [PROJECT-STATUS](../docs/PROJECT-STATUS.md) (`0.124.2`), [MILESTONES](../docs/MILESTONES.md) (`0.17.2`), `programs/rust/powsec-cli/tests/release_seal_gate.rs`, [M3.html](../docs/showcase/M3.html), and [paper README](../paper/README.md) (`0.22.2`).
