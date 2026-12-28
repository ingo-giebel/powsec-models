---
title: "Action plan for review 2026-12-28-01"
document_type: "operations-guide"
status: "current"
version: "0.2.0"
language: "en-US"
author: "Claude Opus 5.6"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# Action plan for review 2026-12-28-01

This plan orders the corrections for the 32 findings of [review-20261228-01](review-20261228-01.md). It records five open decisions and nine packages. It authorizes no change and closes no finding.

## 1. Plan header

Listing 1 identifies the plan, its parent review, and the revision on which it was written.

~~~yaml
action_plan_id: "review-20261228-01-action-plan"
parent_review: "review-20261228-01.md"
created_date: "2026-12-28"
design_authority: "Ingo Giebel"
assessed_commit: "4770f569bea2147973f49ca3c6c527e6e33a2b78"
planning_baseline: "4770f569bea2147973f49ca3c6c527e6e33a2b78"
target_release: "v2.2.0"
plan_status: "in-progress"
~~~

**Listing 1.** Action-plan header record; `plan_status` is `open`, `in-progress`, or `done`.

**Permitted scope.** Implementation is not authorized. After the design authority has decided the verdicts and decisions, the packages may change only the paths that they list. Sealed research files, frozen data, the tag `v2.1.0`, the frozen showcase pages, stored forecasts, and the lines of the live record stay unchanged.

**Shared file.** Several packages change `paper/paper.qmd`. They change it one after the other in the order of their waves. Only `AP-09` builds `paper/paper.pdf` and `paper/paper.tex` for the final edition.

## 2. Design-authority decisions

Five choices are open. The decisions of the earlier plan stay in force and are not reopened. "The earlier" decision refers to `review-20261227-01-action-plan`.

### 2.1 D-01 — Check of the expected trading day in the live program

The live program accepts a successful download of old prices as a day without news. The program belongs to a running prospective test, so any change needs a decision.

**Recommendation.** Option A. The check changes no model, setting, or logged line, and the earlier amendment 3 is a precedent. Option B leaves the exit code of the program wrong.

**Compatibility.** The log format and all stored lines stay valid. The change is recorded as a dated amendment.

**Waiting packages.** `AP-01`.

~~~yaml
decision_id: "D-01"
title: "Check of the expected trading day in the live program"
related_findings:
  - "F-01"
options_summary: "A: add the check to live.py as a dated amendment; one place, needs a list of market holidays. B: leave the program unchanged and add a separate check that reports a missing line on each trading evening; no change to the program under test, but a second program to maintain."
decision_status: "decided"
selected_option: "A"
decided_by: "Ingo Giebel"
decided_date: "2026-12-28"
rationale_and_constraints: "Add expected completed US session verification with a NYSE holiday calendar through 2028-04-19 directly to research/strategy-live/live.py as dated Operational Amendment 4, keeping frozen models, parameters, and stored log/receipt lines unchanged."
~~~

### 2.2 D-02 — Use of the hosted check

The workflow is written but disabled. Only the owner of the repository can enable it.

**Recommendation.** Option A. The cost is one or two correction runs, and each later commit then has evidence that does not come from the computer of the author.

**Compatibility.** Option A has no effect on artifacts. With option B, the documents that name the workflow change.

**Waiting packages.** `AP-08`.

~~~yaml
decision_id: "D-02"
title: "Use of the hosted check"
related_findings:
  - "F-03"
options_summary: "A: enable the workflow and correct it until one run is complete; independent evidence, possible corrections for Linux. B: remove the workflow and state that all checks run locally; simple, but the purpose of the earlier decision D-04 is given up."
decision_status: "decided"
selected_option: "A"
decided_by: "Ingo Giebel"
decided_date: "2026-12-28"
rationale_and_constraints: "Keep .github/workflows/check.yml with pinned, SHA-256-verified Linux tools under VCS-018, VCS-032, and ENG-007 so hosted fast-lane checks run on every push and pull request once enabled by the repository owner."
~~~

### 2.3 D-03 — Order of the release tag and the full lane

The versioning standard demands the full lane before the tag, and the release gate inside the lane demands the tag.

**Recommendation.** Option A. The standard comes from the shared structure rules and should not be changed for one gate.

**Compatibility.** Existing tags are not affected. The gate stays as strict as before once the tag exists.

**Waiting packages.** `AP-07`.

~~~yaml
decision_id: "D-03"
title: "Order of the release tag and the full lane"
related_findings:
  - "F-04"
options_summary: "A: the gate checks the cited paths against the current revision while the tag is missing, and against the tag afterwards; no change to the standard. B: change the standard so that a local tag may exist before the lane; the gate stays, but a rule for all releases becomes weaker."
decision_status: "decided"
selected_option: "A"
decided_by: "Ingo Giebel"
decided_date: "2026-12-28"
rationale_and_constraints: "Keep docs/VERSIONING-AND-GIT-STANDARD.md unchanged: check cited release paths against HEAD while refs/tags/v<version> is absent so check-full.sh passes before tagging, and enforce exact tag tree checks once the tag exists."
~~~

### 2.4 D-04 — Replay of the sealed Round 14 runs

The present program uses the configured exponent, so the sealed runs with fund inflows need the earlier program.

**Recommendation.** Option A. This review replayed one cell with the published commit `b6bd961`, and all four tables were byte-identical.

**Compatibility.** The sealed files, the scenario files, and the present program stay unchanged.

**Waiting packages.** `AP-02`.

~~~yaml
decision_id: "D-04"
title: "Replay of the sealed Round 14 runs"
related_findings:
  - "F-06"
options_summary: "A: document the replay with the published commit and its digests; no code, two builds for a reader. B: add a setting that restores the old law; one build, but a permanent option for a retired behavior."
decision_status: "decided"
selected_option: "A"
decided_by: "Ingo Giebel"
decided_date: "2026-12-28"
rationale_and_constraints: "Keep all sealed Round 14 artifacts unchanged and powsec-core free of retired legacy flags; document the clean-clone replay recipe at published ancestor commit b6bd961 with expected SHA-256 digests."
~~~

### 2.5 D-05 — Statements on the present industrial use of network types

About eleven passages and one table column state where methods are in use today. None has a source for the use.

**Recommendation.** Option A. The argument of the appendix rests on the properties of the data, and these are documented.

**Compatibility.** The table keeps its citations for the origin of the methods.

**Waiting packages.** `AP-04`.

~~~yaml
decision_id: "D-05"
title: "Statements on the present industrial use of network types"
related_findings:
  - "F-13"
options_summary: "A: remove the statements and rename the column; short and safe. B: find a source for each statement; richer, but more work and a source that ages quickly."
decision_status: "decided"
selected_option: "A"
decided_by: "Ingo Giebel"
decided_date: "2026-12-28"
rationale_and_constraints: "Remove unsourced assertions of current industrial production deployment across the neural-architecture passages and rename the Table @tbl-nn-lineage column to Typical Field of Application while retaining origin citations."
~~~

## 3. Ordered action packages

Table 1 gives the order. The live record comes first, because the prospective test is running. Texts, tests, and figures follow in parallel, then the public pages and the release gate, then the lanes, and last the final edition with its records.

**Table 1.** Package order. `Package` names the identifier, priority, and wave, `Findings` lists the addressed findings, and `Prerequisites` lists the packages and decisions it waits for.

| Package | Findings | Prerequisites |
|---|---|---|
| `AP-01` P2, wave 0 | `F-01`, `F-19` | `D-01` |
| `AP-02` P2, wave 1 | `F-06`, `F-08`, `F-25` | `D-04` |
| `AP-03` P2, wave 1 | `F-02`, `F-23`, `F-24` | None |
| `AP-04` P2, wave 1 | `F-11`, `F-12`, `F-13`, `F-28` | `D-05` |
| `AP-05` P2, wave 1 | `F-14`, `F-15`, `F-16`, `F-29`, `F-30` | None |
| `AP-06` P2, wave 2 | `F-07`, `F-09`, `F-10`, `F-26`, `F-27` | `AP-03` |
| `AP-07` P2, wave 2 | `F-04`, `F-05`, `F-17` | `AP-02`, `D-03` |
| `AP-08` P2, wave 3 | `F-03`, `F-20`, `F-21` | `AP-01`, `AP-02`, `AP-03`, `AP-04`, `AP-05`, `AP-06`, `AP-07`, `D-02` |
| `AP-09` P2, wave 4 | `F-18`, `F-22`, `F-31`, `F-32` | `AP-01`, `AP-02`, `AP-03`, `AP-04`, `AP-05`, `AP-06`, `AP-07`, `AP-08` |

### 3.1 AP-01 — The live record reports a missing trading day

The scheduled run fails visibly when no new session arrives on a trading day, and an operator finds the way out of an interrupted write in the documents.

~~~yaml
package_id: "AP-01"
priority: "P2"
execution_wave: "0"
owner_role: "Implementer of the live record"
addresses_findings:
  - "F-01"
  - "F-19"
depends_on_decisions:
  - "D-01"
depends_on_packages: []
affected_paths:
  - "research/strategy-live/live.py"
  - "research/strategy-live/test_live.py"
  - "research/strategy-live/AMENDMENTS.txt"
  - "research/strategy-live/README.md"
  - "forecasts/README.md"
proposed_paths: []
acceptance_criteria:
  - "With a successful download that lacks the last session, the program names both days and exits with a nonzero code."
  - "On a weekend and on a market holiday, it prints NOTHING NEW and exits with code 0."
  - "The documented recovery after an interrupted write leads to a stored decision on the next run."
  - "Negative case: the program of the assessed commit fails the first criterion."
  - "All stored lines and receipts still verify, and the amendment is dated."
target_milestone: "current"
implementation_log: ""
verification_log: ""
status: "open"
~~~

### 3.2 AP-02 — Simulation texts, contract, and replay agree with the program

The paper gives one value for each result, the contract describes the program, and a reader can repeat a sealed run.

~~~yaml
package_id: "AP-02"
priority: "P2"
execution_wave: "1"
owner_role: "Implementer of the simulation"
addresses_findings:
  - "F-06"
  - "F-08"
  - "F-25"
depends_on_decisions:
  - "D-04"
depends_on_packages: []
affected_paths:
  - "concept/SCENARIO-CONTRACT.md"
  - "research/round-14-simrepair/README.md"
  - "research/round-14-simrepair/AMENDMENTS.txt"
  - "research/KNOWN-ISSUES.md"
  - "paper/paper.qmd"
  - "programs/python/test_figures.py"
  - "configuration/backtest-policy.schema.json"
  - "programs/rust/powsec-core/src/consensus.rs"
  - "programs/rust/powsec-cli/src/backtest.rs"
  - "paper/figures/README.md"
proposed_paths: []
acceptance_criteria:
  - "Every sentence on the 64 paths agrees with the coalition table."
  - "The replay recipe gives byte-identical tables for one cell of Round 14 in a clean clone."
  - "Every cited commit is an ancestor of the current revision."
  - "The schema rejects a period of 52,561 blocks."
  - "Negative case: the text of the assessed commit with 59 paths fails the test."
target_milestone: "current"
implementation_log: ""
verification_log: ""
status: "open"
~~~

### 3.3 AP-03 — The training of Round 20 is pinned and its statements have evidence

A change to the training loops is noticed, the optional protection keeps its promise, and the text separates measured results from assumptions.

~~~yaml
package_id: "AP-03"
priority: "P2"
execution_wave: "1"
owner_role: "Implementer of the coupled networks"
addresses_findings:
  - "F-02"
  - "F-23"
  - "F-24"
depends_on_decisions: []
depends_on_packages: []
affected_paths:
  - "programs/rust/powsec-core/src/coupled_nn.rs"
  - "programs/rust/powsec-core/src/coupled_nn_graph.rs"
  - "programs/rust/powsec-core/tests/coupled_nn_learning.rs"
  - "paper/paper.qmd"
  - "supplementary/build_supplementary.py"
  - "supplementary/all-models-master.csv"
  - "supplementary/executive-summary.csv"
proposed_paths: []
acceptance_criteria:
  - "Each of the seven changes to the training loops named in F-02 makes at least one test fail."
  - "The graph described in F-23 keeps a synapse of the protected input."
  - "The hashes of all sealed Round 20 files are unchanged."
  - "Negative case: a catalog text that names the normalization as the cause of settling fails."
target_milestone: "current"
implementation_log: ""
verification_log: ""
status: "open"
~~~

### 3.4 AP-04 — Statements on other work are correct and have a source

The section on related work, the passages on valuation, and the overview of network types state only what the sources show.

~~~yaml
package_id: "AP-04"
priority: "P2"
execution_wave: "1"
owner_role: "Editor of the literature"
addresses_findings:
  - "F-11"
  - "F-12"
  - "F-13"
  - "F-28"
depends_on_decisions:
  - "D-05"
depends_on_packages: []
affected_paths:
  - "paper/paper.qmd"
  - "literature/campbell-1998-valuation-ratios.md"
  - "paper/references.bib"
  - "concept/PRIOR-ART-EVALUATION.md"
  - "literature/borup-2022-anatomy-out-sample.md"
  - "literature/keller-2023-tailstorm-secure-fair.md"
  - "literature/colberg-2011-highly-accelerated-glassy.md"
  - "programs/python/test_literature_register.py"
proposed_paths: []
acceptance_criteria:
  - "The sentence on valuation ratios gives opposite directions for the two ratios, and the literature record agrees."
  - "The section on related work describes the comparisons as the catalog lists them."
  - "No statement on present use lacks a source."
  - "The register test compares all names with a reviewed list."
  - "Negative case: the sentence of the assessed commit on both ratios fails the test."
target_milestone: "current"
implementation_log: ""
verification_log: ""
status: "open"
~~~

### 3.5 AP-05 — The figures show the results of what they draw

Numbers in the figures come from the results of the plate, and all texts are legible.

~~~yaml
package_id: "AP-05"
priority: "P2"
execution_wave: "1"
owner_role: "Implementer of the figures"
addresses_findings:
  - "F-14"
  - "F-15"
  - "F-16"
  - "F-29"
  - "F-30"
depends_on_decisions: []
depends_on_packages: []
affected_paths:
  - "programs/python/figures.py"
  - "paper/figures/study-02-literature.pdf"
  - "paper/figures/study-02-literature.svg"
  - "paper/figures/README.md"
  - "concept/README.md"
  - "programs/python/test_literature_register.py"
  - "paper/figures/atlas-cards.txt"
  - "paper/figures/build_atlas.py"
  - "paper/figures/study-63-atlas.pdf"
  - "paper/figures/study-63-atlas.svg"
  - "paper/figures/study-65-atlas.pdf"
  - "paper/figures/study-65-atlas.svg"
  - "paper/figures/study-118-atlas.pdf"
  - "paper/figures/study-118-atlas.svg"
  - "programs/python/figures_coupled_nn.py"
  - "paper/figures/study-41-skill.pdf"
  - "paper/figures/study-112-atlas.pdf"
  - "docs/SOFTWARE.md"
proposed_paths: []
acceptance_criteria:
  - "The flow chart shows 1,112 included studies, derived from the register."
  - "Every printed value on a plate of rounds 5, 12, and 19 equals the result of the named network and run."
  - "No label is covered by another box, a node, or a reference line."
  - "The documented command runs in an environment with only the documented packages."
  - "Negative case: the plates 63, 65, and 118 of the assessed commit fail."
target_milestone: "current"
implementation_log: ""
verification_log: ""
status: "open"
~~~

### 3.6 AP-06 — Public pages, metadata, and catalog give supported numbers and words

A reader of any page meets the same values and the same careful wording as in the paper.

~~~yaml
package_id: "AP-06"
priority: "P2"
execution_wave: "2"
owner_role: "Editor of the public pages and the catalog"
addresses_findings:
  - "F-07"
  - "F-09"
  - "F-10"
  - "F-26"
  - "F-27"
depends_on_decisions: []
depends_on_packages:
  - "AP-03"
affected_paths:
  - "VISION.html"
  - "research/README.md"
  - "programs/python/test_manuscript_claims.py"
  - "supplementary/build_supplementary.py"
  - "supplementary/all-models-master.csv"
  - "supplementary/executive-summary.csv"
  - "paper/paper.qmd"
  - "docs/PROJECT-STATUS.md"
  - "paper/.zenodo.json"
  - "supplementary/README.md"
  - "docs/MILESTONES.md"
  - "research/round-14-simrepair/README.md"
  - "research/round-17-policy/README.md"
  - "research/round-18-horizons/README.md"
  - "research/round-19-selforg/README.md"
  - "programs/rust/powsec-cli/src/backtest_svg.rs"
proposed_paths: []
acceptance_criteria:
  - "Every dollar value in a text of the catalog equals a loaded result."
  - "Both public pages give all three values of the coin strategy."
  - "The statement on hashed plans names the two exceptions in all three places."
  - "The catalog builds byte for byte in a clean environment."
  - "Negative case: a search for the retracted phrases in the active pages finds the text of the assessed commit."
target_milestone: "current"
implementation_log: ""
verification_log: ""
status: "open"
~~~

### 3.7 AP-07 — The release can be carried out and checked as written

The steps to the tag follow each other without conflict, the seals are compared, and each listed command works.

~~~yaml
package_id: "AP-07"
priority: "P2"
execution_wave: "2"
owner_role: "Implementer of the release gate"
addresses_findings:
  - "F-04"
  - "F-05"
  - "F-17"
depends_on_decisions:
  - "D-03"
depends_on_packages:
  - "AP-02"
affected_paths:
  - "programs/rust/powsec-cli/tests/release_seal_gate.rs"
  - "docs/MILESTONES.md"
  - "paper/figures/README.md"
  - "paper/paper.qmd"
  - "programs/python/test_reproduction_table.py"
proposed_paths: []
acceptance_criteria:
  - "With version 2.2.0 and no tag, the gate passes if all cited paths exist, and it fails if one is missing."
  - "A false seal in the gate, the figure, and the documents fails on the reference platform."
  - "Each command of the reproduction table is accepted by the real program and gives the listed digests of its version."
  - "Negative case: the row for the backtest of the assessed commit fails."
target_milestone: "current"
implementation_log: ""
verification_log: ""
status: "open"
~~~

### 3.8 AP-08 — The lanes run all tests, and the tests can fail

Every test that a record names as evidence runs in a lane and fails when its defect returns.

~~~yaml
package_id: "AP-08"
priority: "P2"
execution_wave: "3"
owner_role: "Implementer of the validation lanes"
addresses_findings:
  - "F-03"
  - "F-20"
  - "F-21"
depends_on_decisions:
  - "D-02"
depends_on_packages:
  - "AP-01"
  - "AP-02"
  - "AP-03"
  - "AP-04"
  - "AP-05"
  - "AP-06"
  - "AP-07"
affected_paths:
  - ".github/workflows/check.yml"
  - "docs/PROJECT-STATUS.md"
  - "programs/shell/check-fast.sh"
  - "research/strategy-live/test_live.py"
  - "research/checks/share-matched-null.py"
  - "programs/python/test_figures.py"
  - "programs/python/test_figures_coupled_nn.py"
  - "programs/python/figures_coupled_nn.py"
  - "programs/python/test_manuscript_claims.py"
  - "programs/python/test_layout_and_public_pages.py"
  - "supplementary/build_supplementary.py"
proposed_paths: []
acceptance_criteria:
  - "One hosted run on an unchanged commit is complete, or the workflow is removed as decided."
  - "The fast lane runs the tests of the live record and of the comparison with equal shares."
  - "Each change listed in F-21 makes at least one test fail."
  - "Negative case: the live program from before the first remediation makes the fast lane fail."
target_milestone: "current"
implementation_log: ""
verification_log: ""
status: "open"
~~~

### 3.9 AP-09 — Records and edition describe the final state

The manuscript is built once from all corrections, and status page, milestones, and change logs describe it.

~~~yaml
package_id: "AP-09"
priority: "P2"
execution_wave: "4"
owner_role: "Editor of the records and the edition"
addresses_findings:
  - "F-18"
  - "F-22"
  - "F-31"
  - "F-32"
depends_on_decisions: []
depends_on_packages:
  - "AP-01"
  - "AP-02"
  - "AP-03"
  - "AP-04"
  - "AP-05"
  - "AP-06"
  - "AP-07"
  - "AP-08"
affected_paths:
  - "docs/MILESTONES.md"
  - "docs/PROJECT-STATUS.md"
  - "README.md"
  - "research/round-14-simrepair/README.md"
  - "paper/paper.qmd"
  - "paper/index.lua"
  - "programs/python/test_layout_and_public_pages.py"
  - "programs/shell/CHANGELOG.md"
  - "research/checks/round-20-second-program/README.md"
  - "CONTRIBUTING.md"
  - "paper/paper.pdf"
  - "paper/paper.tex"
proposed_paths: []
acceptance_criteria:
  - "The criteria that need the tag are part of milestone M6."
  - "The status page, the README, and the paper give the same values."
  - "Every table and figure is mentioned in the text outside captions, and the bold index pages lead to the glossary entries."
  - "Every changed directory has a change entry."
  - "The full lane passes on the final commit, and the log names this commit."
  - "Negative case: the float check fails for the assessed commit."
target_milestone: "current"
implementation_log: ""
verification_log: ""
status: "open"
~~~

## 4. Completion rules

An action plan is complete, and may be deleted with its parent review before the next release tag, when all of the following conditions hold:

1. `plan_status` in the header record is `done`.
2. Every decision record has `decision_status` `decided`, a nonempty `selected_option`, a decision date, and its binding constraints.
3. Every package has `status` `done`, a nonempty `implementation_log`, and a `verification_log` that starts with `passed:`.
4. Every finding of the parent review is covered by at least one package.
5. Every referenced identifier resolves.
6. The package dependencies are acyclic.
7. Every finding of the parent review has a final verdict and `status` `done`.
