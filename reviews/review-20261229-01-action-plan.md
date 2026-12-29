---
title: "Action plan for review 2026-12-29-01"
document_type: "operations-guide"
status: "current"
version: "0.2.0"
language: "en-US"
author: "Claude"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# Action plan for review 2026-12-29-01

This plan orders the corrections for the 15 findings of [review-20261229-01](review-20261229-01.md). It contains three decided choices of the design authority (`D-01`–`D-03`) and seven execution packages (`AP-01`–`AP-07`).

## 1. Plan header

Listing 1 identifies the plan, its parent review, and the revision on which it was written.

~~~yaml
action_plan_id: "review-20261229-01-action-plan"
parent_review: "review-20261229-01.md"
created_date: "2026-12-29"
design_authority: "Ingo Giebel"
assessed_commit: "80d4b48539fa907c1c0213d4741d10970bd5a8de"
planning_baseline: "80d4b48539fa907c1c0213d4741d10970bd5a8de"
target_release: "v2.2.0"
plan_status: "in-progress"
~~~

**Listing 1.** Action-plan header record; `plan_status` is `open`, `in-progress`, or `done`.

**Permitted scope.** Following design-authority approval of all 15 verdicts and three decisions (`D-01`–`D-03`, all Option A), each package changes only its declared paths, regenerated companion outputs and manifests, provenance hashes for amended non-sealed text, directory change logs, and documents or tests that quote their numbers. Sealed research files, frozen data, all existing tags, the frozen showcase pages, stored forecasts, and the stored lines of the live record stay unchanged.

**Shared files.** Several packages change `paper/paper.qmd`, `programs/python/test_manuscript_claims.py`, or `research/round-18-horizons/README.md`. Within a wave, they change a shared file one after the other in the order of their numbers. Only `AP-07` builds `paper/paper.pdf` and `paper/paper.tex` for the final edition.

## 2. Design-authority decisions

All three choices are decided. The decisions of the three earlier plans stay in force and are not reopened.

### 2.1 D-01 — The original commit with the plan of Round 15

The published commit `591e2da` was rewritten nine hours after the first result. The original commit `3a3601393ab0392418cab8e3817fa2cece0841e4` has the same content and the commit time 02:30:53, before the result at 02:33:25. No branch or tag contains it, so Git may delete it when it cleans up, by default two weeks after it was written at the earliest. The original commits for the amendments of Round 19 and their result, `17eb1c0` and `7022f47`, are in the same state.

**Recommendation.** Option A. The time of a commit is set by our own computer, so publishing the commit would not make the order independently verifiable. A private reference costs nothing and keeps the choice open.

**Compatibility.** The count of 64 of 338 main tests stays the same in both options, because a dated local record exists. `research/PLANS.md` gets the exact times in both options.

**Waiting packages.** `AP-02`.

~~~yaml
decision_id: "D-01"
title: "The original commit with the plan of Round 15"
related_findings:
  - "F-03"
options_summary: "A: keep the original commits in the local repository under references that are not pushed, for example refs/backup/round-15-plan and refs/backup/round-19-correction, and describe both times in research/PLANS.md; no change to the public history. B: also publish them under a branch or tag; a reader can then see the commits, but the public repository gets a reference outside its history, and the time is still set by our own computer."
decision_status: "decided"
selected_option: "A"
decided_by: "Ingo Giebel"
decided_date: "2026-12-29"
rationale_and_constraints: "Keep the original unrewritten commits for Round 15 (3a36013, db3a954, 3023726) and Round 19 (17eb1c0, 7022f47) under local non-pushed refs/backup/* references so Git garbage collection cannot prune them, and state both author times and rewritten commit times truthfully in research/PLANS.md while keeping 64 of 338 main tests unchanged."
~~~

### 2.2 D-02 — A retained work with a justification that it does not meet

`sharma-2019-high-performance-computing` describes general high-performance computing in a cloud. Its abstract mentions neither mining nor AI data centers, so its present justification is not true. A second work without a link to the scope, `mehrabi-2025-optimal-mechanisms-demand`, has no justification and needs no change, but it can be named at the same time.

**Recommendation.** Option A. It follows the earlier decision on the five named works, and no count changes.

**Compatibility.** With option B, the count of 1,112 works changes in the paper, the flow chart, the register, and the status pages, and `AP-04` may then also change these files. The paper does not cite the work in either case.

**Waiting packages.** `AP-04`.

~~~yaml
decision_id: "D-02"
title: "A retained work with a justification that it does not meet"
related_findings:
  - "F-12"
options_summary: "A: name it as the sixth work that is kept although it does not meet the rule, and adjust the text of the concept, which now speaks only of works on energy systems. B: remove it from the corpus and change the counts in many places."
decision_status: "decided"
selected_option: "A"
decided_by: "Ingo Giebel"
decided_date: "2026-12-29"
rationale_and_constraints: "Keep sharma-2019-high-performance-computing in the 1,112-work corpus as the sixth named retained_exception in test_literature_register.py so all corpus counts stay invariant, and adjust concept/PRIOR-ART-EVALUATION.md so the exception disclosure no longer speaks only of energy-system works."
~~~

### 2.3 D-03 — The term out-of-sample on the plates of the networks

The third part of 56 plates has the heading "(c) Out-of-sample test", although the years were known. The earlier finding on this term named one table row and the literature records, but not the plates.

**Recommendation.** Option A. The heading is one line of the program, and the paper is built again anyway. A plate is often read without the text around it.

**Compatibility.** All numbers and bars stay the same in both options. With option A, 56 plates in two formats, their collection, and the paper are built again.

**Waiting packages.** `AP-05`.

~~~yaml
decision_id: "D-03"
title: "The term out-of-sample on the plates of the networks"
related_findings:
  - "F-13"
options_summary: "A: rename the heading, the captions, one axis label, the lines in the README of Round 18, and the other uses that the review names, and remove the exceptions in the test; many generated files change, the content does not. B: keep the heading and explain in the introduction of the plates and in the glossary that the years were known; small change, but a plate that is read alone can still be misunderstood."
decision_status: "decided"
selected_option: "A"
decided_by: "Ingo Giebel"
decided_date: "2026-12-29"
rationale_and_constraints: "Rename (c) Out-of-sample test on all 56 network plates to (c) Test on the known years <period>, replace remaining active uses of out-of-sample for the known holdout years across captions, figures, and Round 18 README, remove obsolete test allowlist entries, and scan plate text in test_manuscript_claims.py."
~~~

## 3. Ordered action packages

Table 1 gives the order. The live record comes first, because the prospective test is running. Texts, tests, literature, and figures follow in parallel, then the release path, and last the final edition with its records.

**Table 1.** Package order. `Package` names the identifier, priority, and wave, `Findings` lists the addressed findings, and `Prerequisites` lists the packages and decisions it waits for.

| Package | Findings | Prerequisites |
|---|---|---|
| `AP-01` P2, wave 0 | `F-01`, `F-06` | None |
| `AP-02` P2, wave 1 | `F-03`, `F-04`, `F-05` | `D-01` |
| `AP-03` P3, wave 1 | `F-07`, `F-08` | None |
| `AP-04` P3, wave 1 | `F-11`, `F-12` | `D-02` |
| `AP-05` P3, wave 1 | `F-13`, `F-14` | `D-03` |
| `AP-06` P2, wave 2 | `F-02`, `F-09`, `F-10` | `AP-01`, `AP-02`, `AP-03` |
| `AP-07` P3, wave 3 | `F-15` | `AP-01`, `AP-02`, `AP-03`, `AP-04`, `AP-05`, `AP-06` |

### 3.1 AP-01 — The tests pass for every length of the live record

After each trading day, a new line can be committed, and both lanes still pass, also in the working copy in which the live program runs.

~~~yaml
package_id: "AP-01"
priority: "P2"
execution_wave: "0"
owner_role: "Implementer of the live record"
addresses_findings:
  - "F-01"
  - "F-06"
depends_on_decisions: []
depends_on_packages: []
affected_paths:
  - "research/run.py"
  - "research/provenance.csv"
  - "research/strategy-live/test_live.py"
  - "research/strategy-live/reproduce_from_github.py"
  - "research/strategy-live/README.md"
  - "paper/paper.qmd"
proposed_paths: []
acceptance_criteria:
  - "With valid lines for December 28, 29, and 30, 2026, appended to the record in a disposable clone, the live tests, run.py verify, and the test of the reproduction table pass."
  - "With an appended sixth amendment, reproduce_from_github.py --check-code-hashes ends without a failure, and with a changed byte in the first part it fails."
  - "With research/strategy-live/root/, work.pkl, and replay.pkl present, run.py verify passes. With one more unlisted file, it fails and names this file."
  - "The README describes the repair of a decision line that was written only in part, and after these steps the next run stores its decision."
  - "With an artificial clock in March 2027, the reproduction program requests hourly prices without a gap after December 24, 2026."
  - "The README says when test_books.py prints BOOKS WRONG although the record is valid."
  - "Negative case: the live tests of the assessed commit fail with one new line."
target_milestone: "current"
implementation_log: ""
verification_log: ""
status: "open"
~~~

### 3.2 AP-02 — The paper and the overviews state only what the files show

No page claims a hash before a run without a record, and the numbers, references, and causes agree with their files.

~~~yaml
package_id: "AP-02"
priority: "P2"
execution_wave: "1"
owner_role: "Editor of the manuscript"
addresses_findings:
  - "F-03"
  - "F-04"
  - "F-05"
depends_on_decisions:
  - "D-01"
depends_on_packages: []
affected_paths:
  - "research/round-18-horizons/README.md"
  - "research/README.md"
  - "research/PLANS.md"
  - "research/round-20-coupled-rust/README.md"
  - "literature/lillicrap-2016-feedback-alignment.md"
  - "paper/paper.qmd"
  - "programs/python/test_manuscript_claims.py"
proposed_paths: []
acceptance_criteria:
  - "No active page calls the plan of the first comparison, of the development of Round 1, of Round 18, or of Round 20 sealed or hashed before its run."
  - "research/PLANS.md gives the author times and the commit times for Round 15 and for the amendments of Round 19, and 64 of 338 is unchanged."
  - "research/README.md no longer says that each plan came first according to the log and to file dates, and the caption of Table 1 of research/PLANS.md says that the times of first results are file times."
  - "git for-each-ref lists references to the original commits, as decided in D-01."
  - "The three sentences on Round 20 contain no cause that was not tested, and the sign of the average advantage of a switch was checked on the project's own price panel."
  - "The numbers named in the review agree with their files, and the table of the network families refers to the printed figure numbers."
  - "Negative case: line 205 of the README of Round 18 at the assessed commit fails the test."
target_milestone: "current"
implementation_log: ""
verification_log: ""
status: "open"
~~~

### 3.3 AP-03 — The tests find more kinds of look-ahead and accept true sentences

An error of the kinds that this review tried fails with a clear message, and a true sentence passes.

~~~yaml
package_id: "AP-03"
priority: "P3"
execution_wave: "1"
owner_role: "Implementer of the tests"
addresses_findings:
  - "F-07"
  - "F-08"
depends_on_decisions: []
depends_on_packages: []
affected_paths:
  - "programs/rust/powsec-core/tests/coupled_nn_learning.rs"
  - "programs/rust/powsec-core/src/coupled_nn_graph.rs"
  - "programs/rust/powsec-core/src/coupled_nn_data.rs"
  - "programs/python/test_manuscript_claims.py"
  - "programs/python/test_layout_and_public_pages.py"
  - "supplementary/build_supplementary.py"
proposed_paths: []
acceptance_criteria:
  - "Each of the three look-aheads named in the review makes the prefix test itself fail, and the unchanged program passes."
  - "The digests of the stored results of Round 20 and of the present test table are unchanged."
  - "The two comments on protected paths describe what the program does."
  - "If the ranking ignores the protected path, or the overnight factor of the wrong asset is booked, a test with a message in words fails, not only a digest."
  - "The true sentences named in the review pass, and the reintroduced phrases fail."
  - "A later entry for a README passes the test of the edition date, and a changed date without a new paper/paper.tex fails it."
  - "Negative case: the prefix test of the assessed commit passes with each of the three look-aheads."
target_milestone: "current"
implementation_log: ""
verification_log: ""
status: "open"
~~~

### 3.4 AP-04 — The remaining records agree with the registries

Title, year, author, edition, and type of each named record are those of the work itself, as its registry entry, its title page, or its source shows them.

~~~yaml
package_id: "AP-04"
priority: "P3"
execution_wave: "1"
owner_role: "Editor of the literature register"
addresses_findings:
  - "F-11"
  - "F-12"
depends_on_decisions:
  - "D-02"
depends_on_packages: []
affected_paths:
  - "literature/"
  - "programs/python/test_literature_register.py"
  - "concept/PRIOR-ART-EVALUATION.md"
proposed_paths: []
acceptance_criteria:
  - "The eight records named in the review agree with the registry or, for the theses and the forum thread, with the title page or the thread."
  - "The 126 records of conference papers have the type paper-conference."
  - "No justification in the scope list claims something that the abstract does not support."
  - "If D-02 is decided as Option A, the list marks sharma-2019-high-performance-computing as an exception, and the concept names six exceptions and no longer speaks only of works on energy systems."
  - "Negative case: the record of pugatsov-2026 at the assessed commit fails the test."
target_milestone: "current"
implementation_log: ""
verification_log: ""
status: "open"
~~~

### 3.5 AP-05 — The plates name the test correctly, and the overlap test finds covering boxes

No plate can be mistaken for a blind test, and a filled box that is drawn over a label makes a test fail.

~~~yaml
package_id: "AP-05"
priority: "P3"
execution_wave: "1"
owner_role: "Implementer of the figures"
addresses_findings:
  - "F-13"
  - "F-14"
depends_on_decisions:
  - "D-03"
depends_on_packages: []
affected_paths:
  - "paper/figures/build_atlas.py"
  - "paper/figures/"
  - "programs/python/figures.py"
  - "programs/python/test_figures.py"
  - "programs/python/test_manuscript_claims.py"
  - "research/round-18-horizons/README.md"
  - "paper/paper.qmd"
proposed_paths: []
acceptance_criteria:
  - "If D-03 is decided as Option A, no plate, caption, or active page uses out-of-sample for the known years, apart from cited works and the definition, and all numbers on the 56 plates are unchanged."
  - "On study-50-learning, no character touches the border of its box in the PDF."
  - "Negative case: a filled box drawn over a label makes the overlap test fail."
target_milestone: "current"
implementation_log: ""
verification_log: ""
status: "open"
~~~

### 3.6 AP-06 — The written steps alone lead to a correct release

Whoever follows the checklist gets a tag, a PDF, and pages that all name version 2.2.0 correctly.

~~~yaml
package_id: "AP-06"
priority: "P2"
execution_wave: "2"
owner_role: "Implementer of the release path"
addresses_findings:
  - "F-02"
  - "F-09"
  - "F-10"
depends_on_decisions: []
depends_on_packages:
  - "AP-01"
  - "AP-02"
  - "AP-03"
affected_paths:
  - "docs/MILESTONES.md"
  - "paper/paper.qmd"
  - "programs/rust/powsec-cli/tests/release_seal_gate.rs"
  - "configuration/backtest-policy.schema.json"
  - ".github/workflows/check.yml"
  - "programs/shell/check-fast.sh"
  - "docs/PROJECT-STATUS.md"
  - "programs/rust/powsec-core/tests/m34_backtest_properties.rs"
  - "programs/python/test_manuscript_claims.py"
proposed_paths: []
acceptance_criteria:
  - "In a rehearsal that follows only the written steps, the full lane passes before the tag, and the release gate passes after the annotated tag."
  - "The text of the rehearsal PDF does not call the active workspace 2.2.0-alpha.1."
  - "With version 2.2.0, the gate prints the skipped check without the tag v2.2.0 and with a tag of another name; with the annotated tag v2.2.0 it does not."
  - "The schema rejects the tolerance 1.0."
  - "The three lists of omitted checks name the plan test of the deep lane, and this test prints a line if cargo-mutants is missing. The comparison test fails if the workflow runs true instead of the fast lane, or if the step has continue-on-error or if."
target_milestone: "current"
implementation_log: ""
verification_log: ""
status: "open"
~~~

### 3.7 AP-07 — One final build and true records

The manuscript is built once from all corrections, and a package counts as done only if each of its criteria was checked.

~~~yaml
package_id: "AP-07"
priority: "P3"
execution_wave: "3"
owner_role: "Editor of the records and the edition"
addresses_findings:
  - "F-15"
depends_on_decisions: []
depends_on_packages:
  - "AP-01"
  - "AP-02"
  - "AP-03"
  - "AP-04"
  - "AP-05"
  - "AP-06"
affected_paths:
  - "paper/paper.qmd"
  - "paper/.zenodo.json"
  - "paper/paper.tex"
  - "paper/paper.pdf"
  - "paper/README.md"
  - "docs/PROJECT-STATUS.md"
  - "research/provenance.csv"
proposed_paths: []
acceptance_criteria:
  - "For each criterion of each package, the log names the command and its result on the committed state or, for a check by reading, what was read and by whom."
  - "The date of the edition is the same in the paper, the metadata, the status page, and paper/README.md, and it is the date of the final build."
  - "The full lane passes on the final commit with at least one new line in the live record, and the hosted run on this commit passes."
  - "Negative case: a package whose log names neither a command nor a reading for one of its criteria is not marked as done."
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
