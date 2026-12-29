---
title: "Action plan for review 2026-12-28-02"
document_type: "operations-guide"
status: "current"
version: "0.3.0"
language: "en-US"
author: "Claude"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# Action plan for review 2026-12-28-02

This plan orders the corrections for the 19 findings of [review-20261228-02](review-20261228-02.md). It contains five decided choices of the design authority (`D-01`–`D-05`) and eight execution packages (`AP-01`–`AP-08`).

## 1. Plan header

Listing 1 identifies the plan, its parent review, and the revision on which it was written.

~~~yaml
action_plan_id: "review-20261228-02-action-plan"
parent_review: "review-20261228-02.md"
created_date: "2026-12-28"
design_authority: "Ingo Giebel"
assessed_commit: "54026498d51ef05a7e14ee6c9aa47e5ab1a66334"
planning_baseline: "54026498d51ef05a7e14ee6c9aa47e5ab1a66334"
target_release: "v2.2.0"
plan_status: "done"
~~~

**Listing 1.** Action-plan header record; `plan_status` is `open`, `in-progress`, or `done`.

**Permitted scope.** Following design-authority approval of all 19 verdicts and five decisions (`D-01`–`D-05`, all Option A), each package changes only its declared paths, regenerated companion outputs and manifests, provenance hashes for amended non-sealed text, directory change logs, and documents or tests that quote their numbers. Sealed research files, frozen data, all existing tags, the frozen showcase pages, stored forecasts, and the stored lines of the live record stay unchanged.

**Shared files.** Several packages change `paper/paper.qmd`, `programs/python/test_manuscript_claims.py`, `supplementary/README.md`, or a record in `literature/`. Within a wave, they change a shared file one after the other in the order of their numbers. Only `AP-08` builds `paper/paper.pdf` and `paper/paper.tex` for the final edition.

## 2. Design-authority decisions

All five choices are decided. The decisions of the two earlier plans stay in force and are not reopened.

### 2.1 D-01 — Hashes for a live record that grows

The provenance table holds the hash of the complete live record. The record gets a new line after each trading day, so this hash is out of date after the first one.

**Recommendation.** Option A. The program already compares the first part of plans that grow at the end. The same method keeps the frozen part protected and lets the record grow. With option B, the public version history would show the decisions only after the release.

**Compatibility.** With option A, the frozen lines keep their hashes, and the hash of the provenance table in the paper changes once. Models, settings, and stored lines do not change in either option.

**Waiting packages.** `AP-01`.

~~~yaml
decision_id: "D-01"
title: "Hashes for a live record that grows"
related_findings:
  - "F-01"
options_summary: "A: compare the hash of the frozen first part and check chain and receipts after it; one change in run.py, the tests, and one digest of the paper. B: keep new lines uncommitted until the tag v2.2.0 exists and run the lanes in a separate clean clone; no change now, but the lanes fail in the working copy of the live record, the public evidence for the time of each decision is missing, and the same change is needed after the release."
decision_status: "decided"
selected_option: "A"
decided_by: "Ingo Giebel"
decided_date: "2026-12-29"
rationale_and_constraints: "Compare the SHA-256 of the frozen byte prefix (through 2026-12-24) for research/strategy-live/log.jsonl, receipts.jsonl, and AMENDMENTS.txt in research/run.py and research/provenance.csv while verifying full hash-chain and receipt continuity for all appended lines, isolate test_live.py calendar fixtures to the frozen prefix, and update the printed provenance.csv digest once."
~~~

### 2.2 D-02 — Evidence for the plans of Rounds 18 and 20

For these two rounds, the repository has a hash without a time. Only the author can know whether a dated local record exists.

**Recommendation.** Option A, unless a dated record exists. Option A needs no further evidence.

**Compatibility.** The results, the counts, and the catalog do not change in either option. With option B, the package `AP-02` also adds the dated record under `research/` and updates the provenance table and its printed hash.

**Waiting packages.** `AP-02`.

~~~yaml
decision_id: "D-02"
title: "Evidence for the plans of Rounds 18 and 20"
related_findings:
  - "F-04"
options_summary: "A: name four plans with 64 of 338 main tests for which no hash is recorded before the run; needs no further evidence. B: publish an existing dated local record for Rounds 18 and 20 and keep two exceptions; stronger, but possible only if such a record exists."
decision_status: "decided"
selected_option: "A"
decided_by: "Ingo Giebel"
decided_date: "2026-12-29"
rationale_and_constraints: "State truthfully across all five plan-hash passages that four plans with main tests lack a recorded pre-run hash timestamp (first comparison 37, Round 1 development 12, Round 18 6, Round 20 9; 64 of 338 main tests), and record commit 591e2da for Round 15 and runtime-enforced/stored plan_sha256 for Round 19 in research/PLANS.md."
~~~

### 2.3 D-03 — Use of the recalculation of Round 20 after changes to the sources

The recalculation accepts only the Rust sources that were reviewed. Both files have changed since then.

**Recommendation.** Option A. It follows the decision on the replay of Round 14 and leaves the sealed recalculation untouched. In this audit, 29 test configurations gave identical results with both versions of the program.

**Compatibility.** With option A, all sealed files keep their hashes. With option B, the program `recalc20.py`, its result, and its hash file change. These three files are sealed, so option B needs an explicit exception from the permitted scope.

**Waiting packages.** `AP-03`.

~~~yaml
decision_id: "D-03"
title: "Use of the recalculation of Round 20 after changes to the sources"
related_findings:
  - "F-06"
options_summary: "A: document the commit 6258ac0 at which the check runs, with the commands for a separate clone; no change to sealed files, a reader needs a second clone. B: review the two sources again and store new hashes; the check runs on the current revision, but each later change of the engine needs another review."
decision_status: "decided"
selected_option: "A"
decided_by: "Ingo Giebel"
decided_date: "2026-12-29"
rationale_and_constraints: "Keep all sealed files and HASHES.txt in research/checks/round-20-second-program unchanged and document the clean-clone replay recipe at reviewed commit 6258ac0 in research/checks/round-20-second-program/README.md, verified against Git history."
~~~

### 2.4 D-04 — Application of the scope rule to the literature corpus

The rule was written after the selection. Some retained works do not meet it.

**Recommendation.** Option A. The paper cites none of the five works that this audit found, and the corpus is described as a search result and not as a systematic review.

**Compatibility.** With option B, the count of 1,112 works changes in the paper, the flow chart, the register, and the status pages.

**Waiting packages.** `AP-04`.

~~~yaml
decision_id: "D-04"
title: "Application of the scope rule to the literature corpus"
related_findings:
  - "F-09"
options_summary: "A: describe the rule as the intended criterion that was not applied record by record, and mark the named works as kept although they do not meet it; short and true. B: apply the rule to all 1,112 records and remove those that fail; cleaner, but a review of the whole corpus and new counts in many places."
decision_status: "decided"
selected_option: "A"
decided_by: "Ingo Giebel"
decided_date: "2026-12-29"
rationale_and_constraints: "Keep the 1,112-work corpus and its counts unchanged; describe the written scope rule in concept/PRIOR-ART-EVALUATION.md and paper/paper.qmd as the intended criterion formulated afterward without record-by-record re-screening, and mark retained energy-system exceptions explicitly in test_literature_register.py."
~~~

### 2.5 D-05 — Further checks in the running live program

The program belongs to a running prospective test. Each change needs a decision and a dated amendment.

**Recommendation.** Option A. The two checks can only stop a run. They cannot change a model or a stored line, and they prevent only decisions from old or broken files. Amendments 3 and 4 are precedents, although both were made before the first trade.

**Compatibility.** The format of the record stays the same, and all stored lines remain valid.

**Waiting packages.** `AP-01`.

~~~yaml
decision_id: "D-05"
title: "Further checks in the running live program"
related_findings:
  - "F-10"
options_summary: "A: amendment 5 with a check that the prices of the last trading day are present for world shares, Treasury bills, and Bitcoin, and a check of the line break at the end of both files; two small stops, no effect on a normal run. B: leave the program unchanged and describe the two gaps; no change to the program under test, but a decision from old prices of world shares or Treasury bills would be stored without a sign."
decision_status: "decided"
selected_option: "A"
decided_by: "Ingo Giebel"
decided_date: "2026-12-29"
rationale_and_constraints: "Add dated Operational Amendment 5 (explicitly noted as the first operational amendment after the December 28, 2026 US close while keeping all frozen models, parameters, and stored lines unchanged) requiring trailing newlines and valid JSON lines in log.jsonl and receipts.jsonl plus current-session URTH, BIL, and 16:00 New York hourly BTC prices."
~~~

## 3. Ordered action packages

Table 1 gives the order. The live record comes first, because the prospective test is running. Texts, evidence, literature, and figures follow in parallel, then the release path, then the hosted run, and last the final edition with its records.

**Table 1.** Package order. `Package` names the identifier, priority, and wave, `Findings` lists the addressed findings, and `Prerequisites` lists the packages and decisions it waits for.

| Package | Findings | Prerequisites |
|---|---|---|
| `AP-01` P2, wave 0 | `F-01`, `F-10` | `D-01`, `D-05` |
| `AP-02` P2, wave 1 | `F-04`, `F-11` | `D-02` |
| `AP-03` P2, wave 1 | `F-05`, `F-06`, `F-08`, `F-15` | `D-03` |
| `AP-04` P3, wave 1 | `F-09`, `F-12`, `F-18` | `D-04` |
| `AP-05` P3, wave 1 | `F-13` | None |
| `AP-06` P2, wave 2 | `F-03`, `F-07`, `F-14`, `F-17` | `AP-02`, `AP-03` |
| `AP-07` P2, wave 3 | `F-02`, `F-16` | `AP-01`, `AP-02`, `AP-03`, `AP-04`, `AP-05`, `AP-06` |
| `AP-08` P2, wave 4 | `F-19` | `AP-01`, `AP-02`, `AP-03`, `AP-04`, `AP-05`, `AP-06`, `AP-07` |

### 3.1 AP-01 — The live record can grow without breaking the lanes

After each trading day, a new line can be committed, and both lanes still pass. The live program stops visibly in the remaining cases of old or broken files.

~~~yaml
package_id: "AP-01"
priority: "P2"
execution_wave: "0"
owner_role: "Implementer of the live record"
addresses_findings:
  - "F-01"
  - "F-10"
depends_on_decisions:
  - "D-01"
  - "D-05"
depends_on_packages: []
affected_paths:
  - "research/run.py"
  - "research/provenance.csv"
  - "research/strategy-live/test_live.py"
  - "research/strategy-live/live.py"
  - "research/strategy-live/AMENDMENTS.txt"
  - "research/strategy-live/README.md"
  - "paper/paper.qmd"
proposed_paths: []
acceptance_criteria:
  - "If D-01 is decided as Option A, with valid lines for December 28, 29, and 30, 2026, the live tests, run.py verify, and the test of the reproduction table pass."
  - "A changed byte in the frozen part, a broken chain, and a missing receipt each make a check fail."
  - "If D-05 is decided as Option A, an old file for world shares, Treasury bills, or Bitcoin stops the run and is named, a normal run at 18:30 New York still stores its decision, and models, settings, and stored lines are unchanged."
  - "A receipt written only in part and a missing final line break each stop the program with a named message before it writes, and after the described steps the next run stores its decision."
  - "Negative case: the tests of the assessed commit fail with one new line, and a changed cutoff, a removed holiday, or an unfinished session that is no longer excluded makes a test fail."
target_milestone: "current"
implementation_log: "Commit 68764ee isolated test_live.py calendar fixtures to the frozen 2026-12-24 prefix, added frozen byte-prefix plus appended hash-chain and receipt continuity checks in research/run.py and research/provenance.csv (updating paper/paper.qmd provenance digests to 547cdfc93fed), and added Operational Amendment 5 companion-price freshness (URTH, BIL, 16:00 New York hourly BTC) and trailing-newline/JSON-line guards in research/strategy-live/live.py with updated AMENDMENTS.txt, README.md, and CHANGELOGs."
verification_log: "passed: on 54c9228, test_live.py (17/17), research/run.py verify (852 files, 32 plans), reproduce_from_github.py --check-code-hashes, and test_reproduction_table.py (11/11) passed with appended 2026-12-28..30 lines and 18:30 New York unfinished-daily-BTC runs, while frozen-prefix byte edits, broken chains, missing receipts, partial/unterminated lines, stale companion prices, assessed 5402649 with one appended line, and all seven holiday/cutoff mutations failed."
status: "done"
~~~

### 3.2 AP-02 — The paper and the metadata state only what the files show

A reader who follows a number or a statement to its file finds the same number and the same statement.

~~~yaml
package_id: "AP-02"
priority: "P2"
execution_wave: "1"
owner_role: "Editor of the manuscript"
addresses_findings:
  - "F-04"
  - "F-11"
depends_on_decisions:
  - "D-02"
depends_on_packages: []
affected_paths:
  - "paper/paper.qmd"
  - "paper/.zenodo.json"
  - "supplementary/README.md"
  - "research/PLANS.md"
  - "research/provenance.csv"
  - "forecasts/README.md"
  - "research/KNOWN-ISSUES.md"
  - "research/round-19-selforg/README.md"
  - "paper/figures/README.md"
  - "programs/python/test_manuscript_claims.py"
proposed_paths: []
acceptance_criteria:
  - "The statement on hashed plans is the same in all five places and agrees with the table in research/PLANS.md."
  - "The seven sentences named in the review agree with their files."
  - "Negative case: the present statement on hashed plans fails the test."
target_milestone: "current"
implementation_log: "Commit a17bce6 aligned all five plan-hash disclosures (paper/paper.qmd, paper/.zenodo.json, supplementary/README.md, and research/PLANS.md) with Table 1 of research/PLANS.md under D-02 Option A (naming the four plans covering 64 of 338 main tests without pre-run hash timestamp evidence and recording commit 591e2da for Round 15 and runtime-enforced plan_sha256 for Round 19), corrected all seven factual statements across forecasts/README.md, paper/paper.qmd, research/KNOWN-ISSUES.md, research/round-19-selforg/README.md, and paper/figures/README.md, and added table- and result-backed assertions in programs/python/test_manuscript_claims.py."
verification_log: "passed: on 49fae01, test_manuscript_claims.py (78/78), full Python suite (288/288), research/run.py verify (852 files, 32 plans), and project-scaffolder check (2,780 files, 0 errors, 0 warnings) passed, while the assessed 5402649 plan-hash text and seven factual passages failed."
status: "done"
~~~

### 3.3 AP-03 — The evidence for Round 20 can be checked and is described correctly

The named test finds a look-ahead, the recalculation runs as described, and no text gives a cause that the comparison excludes.

~~~yaml
package_id: "AP-03"
priority: "P2"
execution_wave: "1"
owner_role: "Implementer of the coupled networks"
addresses_findings:
  - "F-05"
  - "F-06"
  - "F-08"
  - "F-15"
depends_on_decisions:
  - "D-03"
depends_on_packages: []
affected_paths:
  - "programs/rust/powsec-core/tests/coupled_nn_learning.rs"
  - "programs/rust/powsec-core/src/coupled_nn_graph.rs"
  - "research/checks/round-20-second-program/README.md"
  - "research/checks/round-20-second-program/CHANGELOG.md"
  - "programs/python/figures_coupled_nn.py"
  - "programs/python/test_figures_coupled_nn.py"
  - "programs/python/test_manuscript_claims.py"
  - "paper/figures/study-105-coupled-settling.svg"
  - "paper/figures/study-105-coupled-settling.pdf"
  - "paper/figures/study-106-coupled-diagnostics.svg"
  - "paper/figures/study-106-coupled-diagnostics.pdf"
  - "paper/paper.qmd"
  - "research/README.md"
  - "research/round-20-coupled-rust/README.md"
  - "literature/carandini-2012-normalization.md"
  - "docs/PROJECT-STATUS.md"
  - "supplementary/build_supplementary.py"
  - "supplementary/all-models-master.csv"
  - "supplementary/executive-summary.csv"
  - "supplementary/model-outcomes-overview.xlsx"
  - "supplementary/supplementary-manifest.json"
  - "supplementary/README.md"
proposed_paths: []
acceptance_criteria:
  - "If each test decision reads the inputs of the following day, the prefix test itself fails."
  - "The documented commands of the recalculation end without an error in a clean clone."
  - "No active text or figure names normalization or coupling as the cause of settling, or an untested cause as a fact."
  - "In the example of the review, protection of one input leaves the pruning of the other synapses active."
  - "The hashes of all files of research/round-20-coupled-rust that its HASHES.txt lists are unchanged. If D-03 is decided as Option A, those of the second program are unchanged too."
  - "Negative case: the present texts on settling fail the check."
target_milestone: "current"
implementation_log: "Commit 0706aba compared complete daily records at the 2021-12-31 and 2022-12-30 cutoffs in coupled_nn_learning.rs check_boundary and updated paper/paper.qmd, documented the clean-clone replay recipe at reviewed commit 6258ac0 in research/checks/round-20-second-program/README.md under D-03 Option A while keeping all sealed files and HASHES.txt unchanged, relabeled study-106-coupled-diagnostics to SUSPECTED CAUSE (UNTESTED) and qualified constant-sum slow settling in study-105-coupled-settling and paper/paper.qmd as untested while aligning empirical Round 20 settling and speed statements across manuscript, READMEs, carandini-2012-normalization.md, docs/PROJECT-STATUS.md, and rebuilt supplementary/, and locked widest-bottleneck (shortest-tiebreak) protected-input paths before synapse ranking in coupled_nn_graph.rs."
verification_log: "passed: on 49fae01, cargo test (848/848 including 514 powsec-core unit tests and 6/6 coupled_nn_learning), clean-clone recalc20.py replay at 6258ac0, shasum -a 256 -c HASHES.txt in both round-20-coupled-rust and round-20-second-program, supplementary/build_supplementary.py --verify (5/5 byte-identical) and --test, test_figures_coupled_nn.py (46/46), test_manuscript_claims.py (78/78), visual inspection of rendered study-105 and study-106 PNG images, and project-scaffolder check (2,780 files, 0 errors, 0 warnings) passed, while next-day input look-ahead in coupled_nn.rs and verbatim 5402649 settling texts and SVGs failed."
status: "done"
~~~

### 3.4 AP-04 — The register says what was checked

The scope rule and its justifications describe the corpus as it is, and retracted terms are gone from all active records.

~~~yaml
package_id: "AP-04"
priority: "P3"
execution_wave: "1"
owner_role: "Editor of the literature register"
addresses_findings:
  - "F-09"
  - "F-12"
  - "F-18"
depends_on_decisions:
  - "D-04"
depends_on_packages: []
affected_paths:
  - "concept/PRIOR-ART-EVALUATION.md"
  - "programs/python/test_literature_register.py"
  - "programs/python/test_manuscript_claims.py"
  - "literature/"
  - "paper/paper.qmd"
proposed_paths: []
acceptance_criteria:
  - "The fourteen records named in the review agree with the registries, and no record names an archive as the place of publication."
  - "The text on the scope rule does not claim that every retained record meets it, or every record does."
  - "None of the five named works has a justification that claims that it passes the rule."
  - "The search for retracted phrases covers the complete paper and literature/, with named exceptions."
  - "Negative case: the present table row on M3 and the eight present notes fail."
target_milestone: "current"
implementation_log: "Commit 49fae01 updated concept/PRIOR-ART-EVALUATION.md and paper/paper.qmd under D-04 Option A to describe the topical scope rule truthfully without record-by-record re-screening while explicitly marking the five named energy-system exceptions and covering all 1,112 M1 records (including 176 venue-less records) in test_literature_register.py, replaced M3 Out-of-Sample Backtest Harness across 117 Pillar P09 records, paper/paper.qmd, and nine project-result literature notes while extending retracted-term checks across the complete paper/paper.qmd and literature/, and reconciled 14 bibliographic records against primary registries with DROPS added to the archive-as-venue denylist."
verification_log: "passed: on 49fae01, test_literature_register.py (27/27), test_manuscript_claims.py (78/78), full Python suite (288/288), and project-scaffolder check (2,780 files, 0 errors, 0 warnings) passed, while assessed 5402649 failed scope-rule text, 182 scope-justification checks (5/5 energy exceptions and 177/177 skipped venue-less checks at 5402649), all retracted-term targets (paper table row + L1590, 9 notes, 117 M3 records), all 14 bibliographic checks, and all 11 DROPS venue checks."
status: "done"
~~~

### 3.5 AP-05 — Labels are free, and bars show what the heading says

No line crosses a label, and each comparison uses one measure.

~~~yaml
package_id: "AP-05"
priority: "P3"
execution_wave: "1"
owner_role: "Implementer of the figures"
addresses_findings:
  - "F-13"
depends_on_decisions: []
depends_on_packages: []
affected_paths:
  - "programs/python/figures.py"
  - "paper/figures/build_atlas.py"
  - "programs/python/test_figures.py"
  - "programs/python/test_figures_coupled_nn.py"
  - "paper/figures/atlas-cards.txt"
  - "paper/figures/study-58-macro.svg"
  - "paper/figures/study-58-macro.pdf"
  - "paper/figures/study-43-survivors.svg"
  - "paper/figures/study-43-survivors.pdf"
  - "paper/figures/study-40-joint.svg"
  - "paper/figures/study-40-joint.pdf"
  - "paper/figures/study-100-atlas.svg"
  - "paper/figures/study-100-atlas.pdf"
  - "paper/figures/study-120-atlas.svg"
  - "paper/figures/study-120-atlas.pdf"
  - "paper/figures/study-114-atlas.svg"
  - "paper/figures/study-115-atlas.svg"
  - "paper/figures/study-116-atlas.svg"
  - "paper/figures/study-117-atlas.svg"
  - "paper/figures/study-118-atlas.svg"
  - "paper/figures/study-119-atlas.svg"
  - "paper/figures/study-121-atlas.svg"
  - "paper/figures/study-122-atlas.svg"
  - "paper/figures/study-114-atlas.pdf"
  - "paper/figures/study-115-atlas.pdf"
  - "paper/figures/study-116-atlas.pdf"
  - "paper/figures/study-117-atlas.pdf"
  - "paper/figures/study-118-atlas.pdf"
  - "paper/figures/study-119-atlas.pdf"
  - "paper/figures/study-121-atlas.pdf"
  - "paper/figures/study-122-atlas.pdf"
  - "paper/figures/atlas-r16.pdf"
  - "paper/figures/atlas-specs.json"
proposed_paths: []
acceptance_criteria:
  - "No label is crossed by an arrow, a reference line, or another box in any plate, checked in the rendered image."
  - "Each bar and each reference line on the plates study-114-atlas to study-122-atlas equals the stored value that its heading or label names, and each axis label differs from the position of its line by less than $0.01 million."
  - "Negative case: the four plates of the assessed commit fail the overlap check."
target_milestone: "current"
implementation_log: "Commit 54c9228 cleared line and arrow crossings across study-40-joint, study-43-survivors, study-50-learning, study-52-honesty, and study-58-macro, widened the router boxes on study-120-atlas, printed two-decimal delay-axis labels ($1.25m) on study-100-atlas, unified 0-5d delay mean bars and Bitcoin reference lines across study-114..122-atlas with updated Kohonen text in atlas-cards.txt and regenerated atlas-specs.json and atlas-r16.pdf, and added all-plate geometry, axis-precision, and bar-measure assertions in programs/python/test_figures.py."
verification_log: "passed: on 54c9228, test_figures.py (67/67), full Python suite (247/247), Rust suite (847/847), PyTorch-free atlas replay (113/113 byte-identical), visual rendered-PNG-image checks across all nine modified plates, and project-scaffolder check (2,779 files, 0 errors, 0 warnings) passed, while all 16 negative probes on assessed 5402649 SVGs and 9 shifted reference-line probes failed."
status: "done"
~~~

### 3.6 AP-06 — The release commit passes with true texts only

The version can be raised to 2.2.0 by a written list of steps, the full lane passes, and the gate notices a wrong tag or an old PDF.

~~~yaml
package_id: "AP-06"
priority: "P2"
execution_wave: "2"
owner_role: "Implementer of the release gate"
addresses_findings:
  - "F-03"
  - "F-07"
  - "F-14"
  - "F-17"
depends_on_decisions: []
depends_on_packages:
  - "AP-02"
  - "AP-03"
affected_paths:
  - "programs/python/test_reproduction_table.py"
  - "programs/python/test_layout_and_public_pages.py"
  - "programs/rust/powsec-cli/tests/release_seal_gate.rs"
  - "paper/README.md"
  - "paper/paper.qmd"
  - "docs/MILESTONES.md"
  - "configuration/backtest-policy.schema.json"
  - "programs/rust/powsec-core/src/consensus.rs"
proposed_paths: []
acceptance_criteria:
  - "In a rehearsal with version 2.2.0 and rebuilt figures and texts, the full lane passes, and the rows for stored results keep their true version."
  - "Manifest digest and seals in paper/README.md equal those of a fresh run of the active version, and the caption of the reproduction table says where each version runs."
  - "The gate fails for a tag without annotation, for a tag on a commit with another version, and for a PDF that does not show the seals of the release version."
  - "The schema rejects a threshold of 52,561 blocks and an interval of 1 block."
  - "Negative case: paper/README.md of the assessed commit fails."
target_milestone: "current"
implementation_log: "Committed 80b92fea4e7c7d2e49b016b7e87b841122087fe3: separated stored producer versions (Round 14 manifests, Round 20 topology20.json receipts, and research/checks/README.md at 2.2.0-alpha.1) from the active workspace version in programs/python/test_reproduction_table.py and programs/python/test_layout_and_public_pages.py (F-03); documented the seven-step 2.2.0 release checklist in docs/MILESTONES.md (F-03); updated paper/README.md and paper/paper.qmd with the active 2.2.0-alpha.1 backtest-manifest.json SHA-256 (1779586dd68a...), all three JSON report_sha256 seals (d229702778bd, a2d01af3656e, 8d8a08847cd4), seal-versus-file-hash explanations, and v2.1.0 tag-checkout caption guidance (F-07); bounded bip110_lock_in_threshold_blocks (<= 52560) and retarget_interval_blocks (>= 2) in configuration/backtest-policy.schema.json with field-named errors in programs/rust/powsec-core/src/consensus.rs (F-14); and required version-matched annotated tags, non-prerelease PDF release seals, removed the obsolete paper.tex exception, and logged named SKIPPED checks in programs/rust/powsec-cli/tests/release_seal_gate.rs and Python tests (F-17)."
verification_log: "passed: disposable 2.2.0 release rehearsal in an isolated clone with rebuilt figures, seals, texts, and PDF while keeping stored rows at 2.2.0-alpha.1 passed programs/shell/check-full.sh (292/292 Python tests at 97.82% coverage, 853/853 Rust tests at 97.12% line coverage, project-scaffolder check 2,780 files: 0 errors, 0 warnings); at 80b92fea4e7c7d2e49b016b7e87b841122087fe3, cargo test --locked -p powsec-cli --test release_seal_gate (14/14, including lightweight-tag, wrong-version-tag, stale-alpha-PDF, and assessed 54026498d51ef05a7e14ee6c9aa47e5ab1a66334 paper/README.md failures), cargo test --locked -p powsec-cli --test cli_integration (26/26, rejecting threshold 52561 and interval 1), and uv run --locked pytest test_reproduction_table.py test_layout_and_public_pages.py passed."
status: "done"
~~~

### 3.7 AP-07 — One hosted run passes, and the tests protect the corrections

The hosted runner uses the same tools as the local lane, and a corrected statement cannot return without a failing test.

~~~yaml
package_id: "AP-07"
priority: "P2"
execution_wave: "3"
owner_role: "Implementer of the lanes"
addresses_findings:
  - "F-02"
  - "F-16"
depends_on_decisions: []
depends_on_packages:
  - "AP-01"
  - "AP-02"
  - "AP-03"
  - "AP-04"
  - "AP-05"
  - "AP-06"
affected_paths:
  - ".github/workflows/check.yml"
  - "programs/shell/check-fast.sh"
  - "programs/shell/check-full.sh"
  - "docs/PROJECT-STATUS.md"
  - "programs/python/test_manuscript_claims.py"
  - "programs/python/test_figures.py"
  - "programs/python/test_layout_and_public_pages.py"
  - "supplementary/build_supplementary.py"
  - "programs/rust/powsec-core/src/coupled_nn_graph.rs"
  - "programs/rust/powsec-core/tests/coupled_nn_learning.rs"
proposed_paths: []
acceptance_criteria:
  - "One hosted run on an unchanged commit ends with success, and one run with a deliberate error ends with failure; both addresses are recorded."
  - "Every tool that the fast lane calls is installed by the workflow in a pinned version with a checksum."
  - "Each change listed in the finding on tests makes at least one test fail, and a new entry in the register of known issues with a correct status page passes."
  - "The checks that the hosted lane leaves out are listed beside the workflow and printed in its log."
target_milestone: "current"
implementation_log: "Committed 9f0c880c9b3fa59dc4f76a90a0d96e582cd88d40: pinned and SHA-256-verified ShellCheck 0.12.0 x86-64 Linux in .github/workflows/check.yml alongside all other fast-lane tools, listed the four omitted Linux x86-64 checks in .github/workflows/check.yml and printed them from programs/shell/check-fast.sh under GITHUB_ACTIONS=true, updated docs/PROJECT-STATUS.md section 1.3, and added workflow tool-pin parity in programs/python/test_layout_and_public_pages.py (F-02); extended $600,247, 59-of-64, full-paper commit-ancestor, Round 20 catalog settling and named-field dollar, and dynamic KNOWN-ISSUES.md guards across Python tests and supplementary/build_supplementary.py, and added deterministic Bellman, per-network target-permutation, row_l1_contraction, settling, unsettled-hold, min-ticks, and multi-protected-input pruning tests in programs/rust/powsec-core (F-16)."
verification_log: "passed: GitHub Actions run https://github.com/ingo-giebel/powsec-models/actions/runs/52505002056 succeeded on unchanged main commit 9f0c880c9b3fa59dc4f76a90a0d96e582cd88d40 (290 passed and 6 skipped Python tests with named SKIPPED lines, 858/858 Rust tests on Linux x86-64), negative-probe GitHub Actions run https://github.com/ingo-giebel/powsec-models/actions/runs/52505423465 failed as expected on deliberate-typo branch commit 93f844e (typos exit code 2), assessed commit 54026498d51ef05a7e14ee6c9aa47e5ab1a66334 failed tool-pin parity, all listed F-16 defect reintroductions failed, synthetic KNOWN-ISSUES.md entry 168 with matching PROJECT-STATUS.md passed, and supplementary/build_supplementary.py --verify confirmed 5/5 byte-identical files."
status: "done"
~~~

### 3.8 AP-08 — The final edition and its records agree

The manuscript is built once from all corrections, with its true date, and the records describe it.

~~~yaml
package_id: "AP-08"
priority: "P2"
execution_wave: "4"
owner_role: "Editor of the records and the edition"
addresses_findings:
  - "F-19"
depends_on_decisions: []
depends_on_packages:
  - "AP-01"
  - "AP-02"
  - "AP-03"
  - "AP-04"
  - "AP-05"
  - "AP-06"
  - "AP-07"
affected_paths:
  - "CHANGELOG.md"
  - "docs/PROJECT-STATUS.md"
  - "docs/MILESTONES.md"
  - "concept/CHANGELOG.md"
  - "literature/CHANGELOG.md"
  - "research/CHANGELOG.md"
  - "research/checks/round-13-second-program/CHANGELOG.md"
  - "research/round-17-policy/CHANGELOG.md"
  - "supplementary/CHANGELOG.md"
  - "programs/rust/powsec-cli/src/backtest.rs"
  - "programs/rust/powsec-cli/tests/cli_integration.rs"
  - "paper/paper.qmd"
  - "paper/.zenodo.json"
  - "paper/paper.pdf"
  - "paper/paper.tex"
proposed_paths: []
acceptance_criteria:
  - "Each entry of the change logs names only changes that were made, checked by a reviewer against the commit."
  - "The date of the edition is the same in the paper, the metadata, and the status page, and it is the date of the final build."
  - "A package is marked as done only if each criterion was checked on the committed state."
  - "The full lane passes on the final commit, and the log names this commit."
target_milestone: "current"
implementation_log: "Committed 7150bb1431ae3ac5db11c83c9f503dd02205a1b7: added corrective entries naming only actual changes across CHANGELOG.md, concept/CHANGELOG.md, literature/CHANGELOG.md, research/CHANGELOG.md, research/checks/round-13-second-program/CHANGELOG.md, research/round-17-policy/CHANGELOG.md, supplementary/CHANGELOG.md, and forecasts/CHANGELOG.md without modifying closed review records; updated the two 13-file backtest bundle comments in programs/rust/powsec-cli/src/backtest.rs and programs/rust/powsec-cli/tests/cli_integration.rs; synchronized the 2026-12-29 final edition build date across paper/paper.qmd, paper/.zenodo.json, paper/README.md (0.20.2), paper/CHANGELOG.md, and docs/PROJECT-STATUS.md (0.123.4) with test_edition_date_matches_newest_paper_changelog_entry in programs/python/test_layout_and_public_pages.py; pruned gitignored local directories from active_pages() in programs/python/test_manuscript_claims.py; and rendered the final 183-page paper/paper.pdf and paper/paper.tex (837 accepted index marks)."
verification_log: "passed: independent read-only changelog review approved 7150bb1431ae3ac5db11c83c9f503dd02205a1b7 across all 47 entries in 21 changelogs since 54026498d51ef05a7e14ee6c9aa47e5ab1a66334 (zero unmade changes claimed), assessed commit 54026498d51ef05a7e14ee6c9aa47e5ab1a66334 failed test_edition_date_matches_newest_paper_changelog_entry, rendered paper/paper.pdf pages 1 and 183 were visually verified, all AP-01 through AP-08 criteria were checked on committed revisions, and programs/shell/check-full.sh passed on clean committed revision 7150bb1431ae3ac5db11c83c9f503dd02205a1b7 (17/17 test_live.py, share-matched-null.py --test, build_supplementary.py --test and --verify 5/5 byte-identical, 298/298 Python tests at 97.82% coverage across 3,898 statements, osv-scanner 0 vulnerabilities, research/run.py verify 852 files and 32 plans, cargo deny ok, 858/858 Rust tests at 97.14% line coverage across 75,631 lines plus 47 doctests, gitleaks 0, typos 0, project-scaffolder check 2,780 files against 174 rules: 0 errors, 0 warnings)."
status: "done"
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
