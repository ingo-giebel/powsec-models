---
title: "Action plan for review 2026-12-27-01"
document_type: "operations-guide"
status: "current"
version: "0.3.0"
language: "en-US"
author: "Claude Opus 5.6"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# Action plan for review 2026-12-27-01

This plan groups the 47 findings of [review-20261227-01](review-20261227-01.md) into 10 action packages and lists 9 decisions. It proposes work; creating it authorizes no implementation and closes no finding.

## 1. Plan header

Listing 1 names the parent review and the commit on which the plan was written.

~~~yaml
action_plan_id: "review-20261227-01-action-plan"
parent_review: "review-20261227-01.md"
created_date: "2026-12-27"
design_authority: "Ingo Giebel"
assessed_commit: "023583ce464d182b62b11c8773a2ea210cae4320"
planning_baseline: "023583ce464d182b62b11c8773a2ea210cae4320"
target_release: "v2.2.0"
plan_status: "done"
~~~

**Listing 1.** Action-plan header record; `plan_status` is `open`, `in-progress`, or `done`.

**Permitted scope.** After approval, a package may change its affected and proposed paths and the documents that quote their numbers. Sealed plans, results, and receipts of finished rounds stay unchanged; a correction to them is recorded as an amendment next to the original. Implementation is not authorized until the design authority has decided the finding and the decisions that the package waits for.

**Shared file.** Most packages edit `paper/paper.qmd`. They should land one after the other. The PDF is rebuilt once in `AP-09` and once more for the tag in `AP-10`.

## 2. Design-authority decisions

Each decision below gives the alternatives, a recommendation, the consequence for compatibility, and the packages that wait for it.

### 2.1 D-01 — Reference state of the switched-off block-production link

The present counterfactual changes the level of difficulty together with its timing. Option A changes only the switched-off arm and needs one rerun of the ablation and of the five Round 14 cells. Option B also changes every published run with all links on. Option C needs no rerun but gives up a published result.

**Recommendation.** Option A. It matches the description in the paper and leaves the main results untouched.

**Compatibility.** The attribution table, one figure, and the collapse rates without links change; the file format stays the same.

**Waiting packages.** `AP-02`.

~~~yaml
decision_id: "D-01"
title: "Reference state of the switched-off block-production link"
related_findings:
  - "F-01"
  - "F-06"
options_summary: "A: anchor the smooth proxy at the hashrate implied by the opening difficulty and rerun. B: set the opening difficulty to match the initial fleet. C: keep the code, disclose the 14.6% surplus, and withdraw the attributions to block production."
decision_status: "decided"
selected_option: "A"
decided_by: "Ingo Giebel"
decided_date: "2026-12-27"
rationale_and_constraints: "Anchor the switched-off Engine 1 continuous difficulty proxy to the equilibrium hashrate implied by initial_difficulty (900.97 EH/s), rerun the 32-coalition ablation and Round 14 switched-off cells, and update active manuscript and overview surfaces while keeping accepted historical M3 and M4 showcases frozen at 2071fa2."
~~~

### 2.2 D-02 — Counterfactual for the switched-off fee link

Without elastic demand and eviction, the queue and its price grow without limit. Option A gives a usable attribution of fees but needs a justified bound. Option B is the smallest honest change. Option C leaves a table row that nobody can use.

**Recommendation.** Option A if a bound can be justified from data, for example the highest fee day on record; otherwise option B.

**Compatibility.** Option A changes all 16 coalitions without the fee link and should share the rerun of D-01.

**Waiting packages.** `AP-02`.

~~~yaml
decision_id: "D-02"
title: "Counterfactual for the switched-off fee link"
related_findings:
  - "F-04"
options_summary: "A: bound the queue or the clearing fee when the link is off. B: keep the design and remove the fee outcome from the attribution. C: keep both and explain the implausible values."
decision_status: "decided"
selected_option: "A"
decided_by: "Ingo Giebel"
decided_date: "2026-12-27"
rationale_and_constraints: "Keep the configured physical mempool eviction cap mempool_eviction_limit_wu active and hold clearing_fee_sat_per_vb at initial_clearing_fee_sat_per_vb when the Engine 4 fee-thermostat link is switched off, introducing zero hard-coded constants under PSM-REQ-002."
~~~

### 2.3 D-03 — Treatment of the pruned holding inputs in Round 20

The published network lost its inputs for the bitcoin and share holdings. Option A is enough for this release. Option B is a new experiment with its own plan and its own correction for multiple tests. Option C would replace a planned test after its result is known.

**Recommendation.** Option A now, option B as a candidate for a later milestone, and not option C.

**Compatibility.** Options A and B leave all sealed files unchanged.

**Waiting packages.** `AP-03`, `AP-04`.

~~~yaml
decision_id: "D-03"
title: "Treatment of the pruned holding inputs in Round 20"
related_findings:
  - "F-08"
  - "F-09"
options_summary: "A: report the limitation and keep the sealed results. B: plan a new round with protected inputs, and keep Round 20 as it is. C: replace the Round 20 results by a rerun."
decision_status: "decided"
selected_option: "A"
decided_by: "Ingo Giebel"
decided_date: "2026-12-27"
rationale_and_constraints: "Preserve all sealed Round 20 results and provenance digests unchanged; export architecture snapshots for all three seeds, disclose disconnected holding and drawdown channels, unarchived Rust hyperparameter selection, and the thirteen scale-run parameter changes, and add opt-in protected-input and reachability-enforcing pruning tests in powsec-core."
~~~

### 2.4 D-04 — Purpose of the hosted check

The workflow cannot run its lane on the present image. Option A gives independent evidence for each commit. Option B adds a machine that needs care and is risky for a public repository. Option C is honest but gives up the outside check.

**Recommendation.** Option A. If the project checker cannot be installed there, run the remaining steps and say which one is missing.

**Compatibility.** Option A adds pinned versions that need regular updates.

**Waiting packages.** `AP-04`.

~~~yaml
decision_id: "D-04"
title: "Purpose of the hosted check"
related_findings:
  - "F-26"
options_summary: "A: install pinned tools with verified digests in the workflow. B: use an own runner that has the tools. C: remove the workflow and state that validation is local."
decision_status: "decided"
selected_option: "A"
decided_by: "Ingo Giebel"
decided_date: "2026-12-27"
rationale_and_constraints: "Install pinned, SHA-256-verified releases of gitleaks, typos, taplo, uv, and the pinned Rust toolchain in .github/workflows/check.yml under ENG-007 and VCS-032, and emit an explicit hosted-runner report note when the non-public project-scaffolder binary is absent while keeping generated docs/TESTING-STANDARD.md frozen."
~~~

### 2.5 D-05 — Counting rule and wording for the main tests

The number of passes lies between 22 and 26 of 338, depending on the rule. Option A keeps the published number and explains it. Option B gives a smaller and cleaner set but changes many places. Option C cannot be defended, because the paper itself says that the plans were not public.

**Recommendation.** Option A, with a small table of the count under each rule.

**Compatibility.** The abstract, the metadata, the catalog, and the status page change their wording together.

**Waiting packages.** `AP-05`, `AP-06`.

~~~yaml
decision_id: "D-05"
title: "Counting rule and wording for the main tests"
related_findings:
  - "F-03"
  - "F-13"
options_summary: "A: keep one total of 338, write planned instead of pre-registered, and show S01 and S12 separately. B: count only tests whose plan states a pass rule. C: keep the present wording."
decision_status: "decided"
selected_option: "A"
decided_by: "Ingo Giebel"
decided_date: "2026-12-27"
rationale_and_constraints: "Replace pre-registered with planned before the run across manuscript, Zenodo metadata, catalog, and status documents, retain the 338-row catalog denominator, and derive and print exact pass counts under each rule (25/338 catalog, 24/326 excluding S01, 22/338 dual-null S12, 26/338 original S07)."
~~~

### 2.6 D-06 — Serializer of the supplementary workbook

The same content yields different bytes with and without this package. Option A removes a dependency but changes the published hashes once. Option B keeps the present bytes and adds a requirement for every reader.

**Recommendation.** Option A, together with the corrected p-values, which change the workbook in any case.

**Compatibility.** The hashes in the manifest change once under option A.

**Waiting packages.** `AP-05`.

~~~yaml
decision_id: "D-06"
title: "Serializer of the supplementary workbook"
related_findings:
  - "F-24"
options_summary: "A: force the serializer of the standard library in the builder. B: pin lxml in a lock file and document it."
decision_status: "decided"
selected_option: "A"
decided_by: "Ingo Giebel"
decided_date: "2026-12-27"
rationale_and_constraints: "Force standard-library XML serialization in supplementary/build_supplementary.py so workbook bytes do not depend on optional lxml presence, record supplementary/requirements.lock and docs/SOFTWARE.md entries, and run build_supplementary.py --verify in check-full.sh."
~~~

### 2.7 D-07 — Depth of the correction of the literature register

The register supports the claim of a broad search. Option A corrects the false statements with little effort. Option B would make it a real review but is a project of its own. Option C is the cleanest set but gives up the register.

**Recommendation.** Option A for this release.

**Compatibility.** The counts in the paper, the flow chart, and the register change together.

**Waiting packages.** `AP-08`.

~~~yaml
decision_id: "D-07"
title: "Depth of the correction of the literature register"
related_findings:
  - "F-21"
  - "F-41"
options_summary: "A: label the generic paragraph, remove clearly unrelated works, and state the limits. B: screen all 1,161 works again with two passes and write a contribution for each. C: publish only the works that the paper cites."
decision_status: "decided"
selected_option: "A"
decided_by: "Ingo Giebel"
decided_date: "2026-12-27"
rationale_and_constraints: "Relabel repeated topic paragraphs in literature records as topic inclusion rationales rather than source-specific findings, remove off-domain keyword collisions, disclose the 1,200-character abstract preview cut, separate curated additions from the screened M1 corpus, and normalize author and venue metadata."
~~~

### 2.8 D-08 — Version and tag of the manuscript

Two different papers now carry the version 2.1.0, one with 114 and one with 178 pages. Option A separates them. Option B rewrites a published tag and breaks existing references. Option C avoids a new version but leaves the double meaning.

**Recommendation.** Option A.

**Compatibility.** The version changes in the paper, the metadata, the changelog, and the release test.

**Waiting packages.** `AP-10`.

~~~yaml
decision_id: "D-08"
title: "Version and tag of the manuscript"
related_findings:
  - "F-22"
  - "F-23"
options_summary: "A: release the corrected manuscript as version 2.2.0 with a new tag. B: keep version 2.1.0 and move the existing tag. C: keep the version and link a commit in the metadata."
decision_status: "decided"
selected_option: "A"
decided_by: "Ingo Giebel"
decided_date: "2026-12-27"
rationale_and_constraints: "Target release v2.2.0 for the expanded manuscript without altering frozen v2.1.0; align pre-release workspace and Zenodo metadata to 2.2.0-alpha.1 while M5 prospective evaluation runs, synchronize keywords and Round 1-20 reproducibility tables, and enforce path and tag checks in release_seal_gate.rs without creating an unauthorized v2.2.0 tag."
~~~

### 2.9 D-09 — Named miners in PSM-REQ-005

The required coupling exists for the other three companies. Option B needs a new data source and a new rerun without a clear scientific gain.

**Recommendation.** Option A.

**Compatibility.** Option A changes a binding requirement and therefore needs an explicit decision.

**Waiting packages.** `AP-02`.

~~~yaml
decision_id: "D-09"
title: "Named miners in PSM-REQ-005"
related_findings:
  - "F-38"
options_summary: "A: amend the requirement so that the companies are examples. B: add BTDR to the data and the cohorts."
decision_status: "decided"
selected_option: "A"
decided_by: "Ingo Giebel"
decided_date: "2026-12-27"
rationale_and_constraints: "Amend PSM-REQ-005 in BINDING-REQUIREMENTS.md and concept/CONCEPT.md so named AI/HPC-pivot tickers (such as CORZ, WULF, IREN) are illustrative cohort examples rather than an exhaustive mandatory ticker list, keeping frozen M1 dataset manifests untouched."
~~~

## 3. Ordered action packages

Table 1 shows the order. It puts the finding with a deadline and the code error first, then the evidence, the text, and the release. Packages of the same wave can run side by side, apart from their edits to the manuscript.

**Table 1.** Package order. `Package` names the identifier, priority, and wave, `Findings` lists the addressed findings, and `Prerequisites` lists the packages and decisions it waits for.

| Package | Findings | Prerequisites |
|---|---|---|
| `AP-01` P2, wave 0 | `F-02`, `F-47` | None |
| `AP-02` P1, wave 0 | `F-01`, `F-04`, `F-05`, `F-06`, `F-37`, `F-38` | `D-01`, `D-02`, `D-09` |
| `AP-03` P2, wave 1 | `F-07`, `F-08`, `F-09`, `F-36` | `D-03` |
| `AP-04` P2, wave 1 | `F-10`, `F-12`, `F-25`, `F-26`, `F-46` | `D-03`, `D-04` |
| `AP-05` P2, wave 1 | `F-03`, `F-11`, `F-13`, `F-14`, `F-24`, `F-34`, `F-35` | `D-05`, `D-06` |
| `AP-06` P2, wave 2 | `F-15`, `F-16`, `F-17`, `F-31`, `F-32`, `F-33` | `AP-05`, `D-05` |
| `AP-07` P2, wave 2 | `F-27`, `F-28`, `F-29`, `F-30`, `F-43` | `AP-02` |
| `AP-08` P2, wave 2 | `F-18`, `F-19`, `F-20`, `F-21`, `F-39`, `F-40`, `F-41` | `D-07` |
| `AP-09` P3, wave 3 | `F-42`, `F-44`, `F-45` | `AP-02`, `AP-03`, `AP-05`, `AP-06`, `AP-07`, `AP-08` |
| `AP-10` P2, wave 4 | `F-22`, `F-23` | `AP-01`, `AP-02`, `AP-03`, `AP-04`, `AP-05`, `AP-06`, `AP-07`, `AP-08`, `AP-09`, `D-08` |

### 3.1 AP-01 — Guard the live record

A failed download or a changed log stops the live program with a clear message, so that no decision is lost without notice. Apply the guard before the decision that is due on December 28, 2026, and record it as an amendment. The models and the decisions already logged stay unchanged.

~~~yaml
package_id: "AP-01"
priority: "P2"
execution_wave: "0"
owner_role: "Strategy maintainer"
addresses_findings:
  - "F-02"
  - "F-47"
depends_on_decisions: []
depends_on_packages: []
affected_paths:
  - "forecasts/README.md"
  - "programs/python/forecast.py"
  - "research/strategy-live/AMENDMENTS.txt"
  - "research/strategy-live/README.md"
  - "research/strategy-live/live.py"
  - "research/strategy-live/models.py"
proposed_paths:
  - "research/strategy-live/test_live.py"
acceptance_criteria:
  - "With a failed SPY download and a stale file, the program exits with a nonzero code and names the source."
  - "With fresh files and no new session, it prints NOTHING NEW and exits with code 0."
  - "Negative case: an altered or deleted last log line stops the program."
  - "The existing log lines and receipts still verify, and the amendment is dated."
target_milestone: "current"
implementation_log: "Committed 33eaea12aff4a7477ac8e0b6f508dfaa46c6538e: moved critical price-source refresh check ahead of NOTHING NEW in research/strategy-live/live.py, added full ordered log-to-receipt parity enforcement and dated operational amendment 3 in AMENDMENTS.txt, added rounded input_tail + input_tail_sha256 + verify_input_tail in programs/python/forecast.py, and added offline regression suites research/strategy-live/test_live.py and programs/python/test_forecast.py."
verification_log: "passed: python3.14 -B research/strategy-live/test_live.py (9 passed), pytest programs/python/test_forecast.py (40 passed), python3.14 -B research/run.py verify (849 files, 32 plan hashes), project-scaffolder check (0 errors, 0 warnings)."
status: "done"
~~~

### 3.2 AP-02 — Correct the counterfactuals of the simulation and rerun the attribution

The switched-off states mean what the paper says, the sensitivity indices no longer depend on the level of the output, and all dependent numbers come from one rerun.

~~~yaml
package_id: "AP-02"
priority: "P1"
execution_wave: "0"
owner_role: "Simulation maintainer"
addresses_findings:
  - "F-01"
  - "F-04"
  - "F-05"
  - "F-06"
  - "F-37"
  - "F-38"
depends_on_decisions:
  - "D-01"
  - "D-02"
  - "D-09"
depends_on_packages: []
affected_paths:
  - "BINDING-REQUIREMENTS.md"
  - "README.md"
  - "VISION.html"
  - "concept/CONCEPT.md"
  - "configuration/ex-ante-bitcoin-20260217.json"
  - "configuration/scenario.schema.json"
  - "docs/showcase/M3.html"
  - "docs/showcase/M4.html"
  - "paper/figures/inputs/engine-ablation-shapley.csv"
  - "paper/paper.qmd"
  - "programs/python/figures.py"
  - "programs/rust/powsec-core/src/ablation.rs"
  - "programs/rust/powsec-core/src/consensus.rs"
  - "programs/rust/powsec-core/src/engine1.rs"
  - "programs/rust/powsec-core/src/engine4.rs"
  - "programs/rust/powsec-core/src/engine5.rs"
  - "programs/rust/powsec-core/src/sobol.rs"
  - "research/round-14-simrepair/README.md"
  - "research/round-14-simrepair/runs"
proposed_paths:
  - "paper/figures/inputs/engine-ablation-coalitions.csv"
acceptance_criteria:
  - "The smooth difficulty proxy converges to 600 seconds per block for fleets above, at, and below the implied hashrate."
  - "Sobol indices of a linear test function agree across offsets 0, 100, and 60,000 within 1e-6."
  - "The rerun with all links on is byte-identical to the present values."
  - "The attribution table, the repair table, the abstract, VISION.html, and both showcase pages carry the new numbers."
  - "Negative case: with the old divisor, the convergence test fails for a fleet above the implied hashrate."
target_milestone: "current"
implementation_log: "Committed 6397f05 (rebased from 14fe37c): anchored switched-off Engine 1 continuous difficulty proxy to initial_difficulty equilibrium hashrate (900.97 EH/s, D-01 Option A), bounded switched-off Engine 4 fee market at initial_clearing_fee_sat_per_vb with active mempool eviction cap (D-02 Option A), centered Saltelli first-order Sobol numerator and renamed ci95_half_width to ci_half_width, applied configured temporary_impact_exponent in Engine 5 creation mode, capped signaling_window_blocks at 52,560, amended PSM-REQ-005 (D-09 Option A), reran 32-coalition ablation (seal a2d01af3656e, engine-ablation-coalitions.csv) and Round 14 switched-off cells (remediated_ablation14.json), and updated manuscript and figures."
verification_log: "passed: cargo test --locked (all unit, integration, property, and release_seal_gate suites passed; all-links-on outputs byte-identical to v2.1.0), pytest programs/python/test_figures.py, python3.14 -B research/run.py verify, project-scaffolder check (2,766 files, 0 errors, 0 warnings)."
status: "done"
~~~

### 3.3 AP-03 — Correct the account of Round 20

The appendix states what the committed snapshot shows: the share of metadata inputs, the lost holding inputs, the missing selection record, and the thirteen changed settings of the scale run. The sealed results stay unchanged.

~~~yaml
package_id: "AP-03"
priority: "P2"
execution_wave: "1"
owner_role: "Manuscript author with the maintainer of the coupled networks"
addresses_findings:
  - "F-07"
  - "F-08"
  - "F-09"
  - "F-36"
depends_on_decisions:
  - "D-03"
depends_on_packages: []
affected_paths:
  - "paper/figures/coupled-nn-snapshots.json"
  - "paper/paper.qmd"
  - "programs/python/figures_coupled_nn.py"
  - "programs/rust/powsec-core/src/coupled_nn_graph.rs"
  - "research/checks/round-20-second-program/README.md"
  - "research/round-20-coupled-rust/PLAN.txt"
  - "research/round-20-coupled-rust/README.md"
  - "research/round-20-coupled-rust/run20.py"
proposed_paths: []
acceptance_criteria:
  - "Each share and synapse count in the text is derived from the snapshot by the figure program."
  - "The text names the inputs without outgoing synapses for every published snapshot."
  - "The hashes of all sealed Round 20 files are unchanged."
  - "Negative case: the program check fails when the text claims a rising metadata share."
target_milestone: "current"
implementation_log: "Committed adf66a2 (rebased from 23f33bf): archived all three Round 20 seeds (01, 02, 03) in paper/figures/coupled-nn-snapshots.json under D-03 Option A with all 11 sealed Round 20 files untouched, added opt-in PruneConstraints and Graph::prune_with_constraints() plus protected-input and reachability unit tests in coupled_nn_graph.rs, updated study-107/study-108 and figures_coupled_nn.py to derive metadata weight-share fall (58.1% -> 52.3%) vs. test drive share (89.5%) and disconnected NN2 channels directly from snapshots, disclosed unarchived Rust hyperparameter selection, all 13 scale_10k_1m parameter changes, and fractional PyTorch holding feedback, and registered round-20-coupled-rust/AMENDMENTS.txt."
verification_log: "passed: cargo test --locked -p powsec-core -p powsec-cli, pytest programs/python/test_figures_coupled_nn.py (8 passed including negative prose and selection checks), shasum -a 256 -c HASHES.txt (9/9 and 2/2 OK), python3.14 -B research/run.py verify, project-scaffolder check (0 errors, 0 warnings)."
status: "done"
~~~

### 3.4 AP-04 — Make the tests protect the published arithmetic on every platform

The learning rule, the training targets, and the boundary between training and test are pinned by tests, and the lanes run on macOS and in the hosted check.

~~~yaml
package_id: "AP-04"
priority: "P2"
execution_wave: "1"
owner_role: "Test and release engineer"
addresses_findings:
  - "F-10"
  - "F-12"
  - "F-25"
  - "F-26"
  - "F-46"
depends_on_decisions:
  - "D-03"
  - "D-04"
depends_on_packages: []
affected_paths:
  - ".github/workflows/check.yml"
  - "configuration/mutation-policy.json"
  - "docs/PROJECT-STATUS.md"
  - "docs/TESTING-STANDARD.md"
  - "paper/paper.qmd"
  - "programs/rust/powsec-cli/tests/cli_integration.rs"
  - "programs/rust/powsec-core/src/consensus.rs"
  - "programs/rust/powsec-core/src/coupled_nn.rs"
  - "programs/rust/powsec-core/src/coupled_nn_graph.rs"
  - "programs/shell/check-fast.sh"
  - "programs/shell/check-full.sh"
  - "project-manifest.json"
  - "research/round-20-coupled-rust/prepare_data20.py"
  - "research/round-20-coupled-rust/run20.py"
proposed_paths:
  - "programs/rust/powsec-core/tests/coupled_nn_learning.rs"
acceptance_criteria:
  - "All tests pass with a temporary directory behind a symbolic link."
  - "The truncation at 2019-12-31 leaves the model hash before the test unchanged."
  - "The hosted lane runs to its end on an unchanged commit."
  - "Negative cases: the reversed learning sign, zero targets, and a link inside the dataset tree each make a test fail."
target_milestone: "current"
implementation_log: "Committed 5903daf (rebased from 516a00e): added programs/rust/powsec-core/tests/coupled_nn_learning.rs pinning gradient-ascent sign, nonzero NN1 targets, 2019-12-31 truncation/corruption invariance across all three seeds on standard.csv and proxy.csv, and zero-learning-rate schema rejection; canonicalized only trusted checkout roots in consensus.rs while rejecting symlinks at or below the checkout; governed coupled_nn integration targets in mutation-policy.json; updated paper.qmd qualification scope note; and pinned SHA-256-verified Rust 1.100.1, gitleaks 8.30.1, typos 1.53.0, taplo 0.10.0, and uv 0.14.0 in .github/workflows/check.yml under D-04 Option A."
verification_log: "passed: cargo test --locked (including symlinked TMPDIR and negative reversed-sign/zero-target/dataset-symlink tests; 97.13% Rust line coverage), pytest --cov (85 passed, 97.89% four-module Python coverage), hosted-mode fast-lane simulation, project-scaffolder check (0 errors, 0 warnings)."
status: "done"
~~~

### 3.5 AP-05 — Align the counts, null models, and catalog

The headline count, the comparison with random strategies, and the catalog use rules that a reader can check.

~~~yaml
package_id: "AP-05"
priority: "P2"
execution_wave: "1"
owner_role: "Statistics maintainer"
addresses_findings:
  - "F-03"
  - "F-11"
  - "F-13"
  - "F-14"
  - "F-24"
  - "F-34"
  - "F-35"
depends_on_decisions:
  - "D-05"
  - "D-06"
depends_on_packages: []
affected_paths:
  - "docs/PROJECT-STATUS.md"
  - "docs/SOFTWARE.md"
  - "paper/.zenodo.json"
  - "paper/paper.qmd"
  - "research/KNOWN-ISSUES.md"
  - "research/STRATEGIES.md"
  - "research/checks/round-9-second-program/positions.csv"
  - "research/round-15-selfmod/README.md"
  - "research/round-19-selforg/PLAN.txt"
  - "research/round-7-strategy/AMENDMENTS.txt"
  - "research/round-7-strategy/PLAN.txt"
  - "research/round-7-strategy/run7.py"
  - "research/round-9-strategy/PLAN.txt"
  - "research/round-9-strategy/README.md"
  - "supplementary/README.md"
  - "supplementary/all-models-master.csv"
  - "supplementary/build_supplementary.py"
  - "supplementary/executive-summary.csv"
  - "supplementary/failure-taxonomy.csv"
  - "supplementary/model-outcomes-overview.xlsx"
  - "supplementary/supplementary-manifest.json"
proposed_paths:
  - "research/checks/share-matched-null.py"
  - "supplementary/requirements.lock"
acceptance_criteria:
  - "In every catalog row, the corrected p-value lies between the raw value and the raw value times the family size."
  - "The count of passes is printed under each rule and derived by the builder."
  - "The paper reports the random-strategy result with uniform and with matched shares."
  - "The catalog builds byte for byte in a clean environment from the lock file."
  - "Negative case: a constant bitcoin position does not pass the share-matched comparison."
target_milestone: "current"
implementation_log: "Committed 94d951b (rebased from 8a4991e with post-AP-02 Shapley rebuild and check-full.sh wiring): replaced pre-registered wording with planned before the run and derived all four main-test pass counts (25/338, 24/326, 22/338, 26/338) under D-05 Option A, implemented research/checks/share-matched-null.py for Round 9/10 uniform vs. share-matched nulls, paired Forecast Rounds 4-5 raw/Holm p-values with bounds checks, forced stdlib ElementTree XML serialization with SHA-256-pinned supplementary/requirements.lock and check-full.sh --verify under D-06 Option A, labeled matched mechanism controls and ledger fill conventions, and recorded Round 7 amendment 6 and KNOWN-ISSUES entry 167."
verification_log: "passed: python3.14 -B supplementary/build_supplementary.py --test && --verify (5/5 artifacts byte-identical across host and clean lockfile venv, xlsx sha256=47e88c311896e6ee..), python3.14 -B research/checks/share-matched-null.py --test, python3.14 -B research/run.py verify (852 files, 32 plan hashes), python3.14 -B research/strategies.py --check, project-scaffolder check (2,766 files, 0 errors, 0 warnings)."
status: "done"
~~~

### 3.6 AP-06 — Correct single statements in the manuscript

Every sentence listed in the findings agrees with its result file.

~~~yaml
package_id: "AP-06"
priority: "P2"
execution_wave: "2"
owner_role: "Manuscript author"
addresses_findings:
  - "F-15"
  - "F-16"
  - "F-17"
  - "F-31"
  - "F-32"
  - "F-33"
depends_on_decisions:
  - "D-05"
depends_on_packages:
  - "AP-05"
affected_paths:
  - "configuration/backtest-policy.json"
  - "paper/paper.qmd"
  - "research/round-10-strategy/general10.json"
  - "research/round-11-strategy/eval11.txt"
proposed_paths: []
acceptance_criteria:
  - "The three values for the coin strategy, the four p-values of the stop-loss, and the falls with and without the stress alarm match their result files."
  - "No sentence calls the comparison with the period after February out-of-sample."
  - "Negative case: a search for each replaced phrase in the manuscript returns no match."
target_milestone: "current"
implementation_log: "Committed ad0802b (rebased from f06e605): qualified stress-alarm drawdown claims and per-dataset simple-rule comparisons in conclusions against general10.json and eval11.json, reported all four shifted-copy p-values (0.014, 0.083, 0.925, 0.246) from eval11.txt and aligned 93% drawdowns, separated survivorship ($49 -> $1,786) from five-winner hindsight selection ($18 million) and 169 delistings + 2 token swaps from fair11.json, disclosed the 2026-12-21 codification date of early-warning thresholds, renamed Table 3 caption to historical-replay scorecard, corrected all twelve factual slips and 16-variant composite skill range (0.07-0.17) in paper/paper.qmd, and added programs/python/test_manuscript_claims.py."
verification_log: "passed: pytest programs/python/test_manuscript_claims.py (14 passed including negative retracted-phrase checks), ruff check/format, typos, gitleaks, project-scaffolder check (2,771 files, 0 errors, 0 warnings)."
status: "done"
~~~

### 3.7 AP-07 — Repair the figures and extend their tests

No figure cuts text, draws a mark that is not data, or prints text below the agreed size.

~~~yaml
package_id: "AP-07"
priority: "P2"
execution_wave: "2"
owner_role: "Figure maintainer"
addresses_findings:
  - "F-27"
  - "F-28"
  - "F-29"
  - "F-30"
  - "F-43"
depends_on_decisions: []
depends_on_packages:
  - "AP-02"
affected_paths:
  - "paper/figures"
  - "paper/figures/atlas-specs.json"
  - "paper/figures/build_atlas.py"
  - "paper/paper.qmd"
  - "programs/python/figures.py"
  - "programs/python/figures_coupled_nn.py"
  - "programs/python/test_figures.py"
  - "programs/rust/powsec-cli/src/backtest_svg.rs"
proposed_paths: []
acceptance_criteria:
  - "All text boxes of all plates lie inside the page and do not overlap."
  - "The smallest printed text is at least 6 points for main figures."
  - "Each schematic plate says so in its caption."
  - "Two builds give identical bytes."
  - "Negative case: the present versions of study-42, study-44, and study-55 fail the bounds test."
target_milestone: "current"
implementation_log: "Committed 93ffb7d (rebased from 2ac8c0e): fixed clipped/colliding labels and formulas on study-42, study-44, and study-55, moved study-59 Swing legend to the panel header strip, derived study-45 section references dynamically from paper/paper.qmd, disclosed schematic panel (b) status across 26 of 56 Field Guide plates in prose, captions, and atlas-specs.json while fixing study-86, study-69, and all five Round 15 starting-state checks, removed the artificial 35.0 reference clamp on study-105 and anchored auc_compare bars at 0.50 with vertical ticks on study-94..103 and study-113, added native study-28-headline and study-123-scorecard plates and raised printed text across all 123 included figures to >= 6.00 pt, and resolved all ten F-43 minor count, end-date, histogram, rounding, clearance, cosine-range, and schematic-arrow items."
verification_log: "passed: double-build byte-identity across all 249 rebuilt artifacts (0 mismatches), pytest programs/python (106 passed including all-plate bounds/overlap, >= 6.00 pt printed type, schematic caption parity, and negative pre-fix failure checks), cargo test --locked -p powsec-cli --test release_seal_gate (5 passed), project-scaffolder check (2,771 files, 0 errors, 0 warnings)."
status: "done"
~~~

### 3.8 AP-08 — Correct citations, bibliography, and literature register

Each cited work supports the sentence that cites it, and the register no longer attributes generic text to single sources.

~~~yaml
package_id: "AP-08"
priority: "P2"
execution_wave: "2"
owner_role: "Literature maintainer"
addresses_findings:
  - "F-18"
  - "F-19"
  - "F-20"
  - "F-21"
  - "F-39"
  - "F-40"
  - "F-41"
depends_on_decisions:
  - "D-07"
depends_on_packages: []
affected_paths:
  - "concept/PRIOR-ART-EVALUATION.md"
  - "literature"
  - "literature/README.md"
  - "literature/bip-0054-consensus-cleanup.md"
  - "literature/page-2021-prisma-2020-statement.md"
  - "literature/zhang-2020-deep-learning-portfolio-optimization.md"
  - "paper/paper.qmd"
  - "paper/references.bib"
proposed_paths: []
acceptance_criteria:
  - "Every corrected sentence has a supporting passage in the literature record of its source."
  - "Years, titles, and author counts agree with the registries for all entries with a DOI."
  - "The totals in the paper, the flow chart, and the register agree."
  - "Negative case: the register check rejects an unlabeled text that occurs in two records."
target_milestone: "current"
implementation_log: "Committed 4ecd8a2 (rebased from dc1e33c6a92349cd2bf40d1a7e3b0416f7eaa8ca): aligned paper/references.bib (157 entries, 157/157 cited) and paper/paper.qmd prior-art/mechanism/risk/simple-rule citations, prefixed 1,094 repeated M1 pillar rationales, removed 49 uncited off-domain collisions (1,112 M1 + 48 curated + 26 standards = 1,186 active literature records), disclosed 1,200-character preview truncation, normalized author/venue/DOI-year metadata across literature/*.md, and added programs/python/test_literature_register.py."
verification_log: "passed: pytest programs/python/test_literature_register.py (6 passed including negative cases), ruff check/format, typos, gitleaks, project-scaffolder check (2,758 files, 0 errors, 0 warnings)."
status: "done"
~~~

### 3.9 AP-09 — Clean up layout and public pages

The PDF has no raw commands, colliding cells, or nearly empty pages, and the public pages describe the current edition.

~~~yaml
package_id: "AP-09"
priority: "P3"
execution_wave: "3"
owner_role: "Manuscript author"
addresses_findings:
  - "F-42"
  - "F-44"
  - "F-45"
depends_on_decisions: []
depends_on_packages:
  - "AP-02"
  - "AP-03"
  - "AP-05"
  - "AP-06"
  - "AP-07"
  - "AP-08"
affected_paths:
  - "README.md"
  - "VISION.html"
  - "paper/figures/README.md"
  - "paper/paper.pdf"
  - "paper/paper.qmd"
  - "programs/python/README.md"
proposed_paths: []
acceptance_criteria:
  - "The text of the PDF contains none of the listed LaTeX commands."
  - "Every numbered table and figure is mentioned in the text."
  - "README.md and VISION.html give the page, file, and plate counts of the built edition."
  - "Negative case: the documentation test fails when a count is changed by one."
target_milestone: "current"
implementation_log: "Committed a4064db and b0d3def: replaced raw LaTeX in code spans with math mode, eliminated table cell collisions and nearly empty pages across the rebuilt 181-page paper/paper.pdf (Title, Abstract, Figure 1, and all 16 Keywords on Page 1; Contents on Pages 2-4; max Overfull \\hbox 7.15 pt), cited all numbered floats, normalized afterward to en-US, updated paper/figures/README.md and programs/python/README.md, synchronized README.md and VISION.html edition counts, and added programs/python/test_layout_and_public_pages.py."
verification_log: "passed: pytest programs/python/test_layout_and_public_pages.py (18/18 passed including literal-LaTeX, uncited-float, and +/-1 count negative tests), typos, gitleaks, project-scaffolder check (2,773 files, 0 errors, 0 warnings)."
status: "done"
~~~

### 3.10 AP-10 — Seal one version of paper, code, and metadata

A reader who starts from the metadata reaches a tag that contains every file the paper cites and can repeat each round with the stated command.

~~~yaml
package_id: "AP-10"
priority: "P2"
execution_wave: "4"
owner_role: "Release engineer"
addresses_findings:
  - "F-22"
  - "F-23"
depends_on_decisions:
  - "D-08"
depends_on_packages:
  - "AP-01"
  - "AP-02"
  - "AP-03"
  - "AP-04"
  - "AP-05"
  - "AP-06"
  - "AP-07"
  - "AP-08"
  - "AP-09"
affected_paths:
  - "docs/MILESTONES.md"
  - "paper/.zenodo.json"
  - "paper/README.md"
  - "paper/paper.qmd"
  - "programs/rust/powsec-cli/tests/release_seal_gate.rs"
proposed_paths:
  - "programs/python/test_reproduction_table.py"
acceptance_criteria:
  - "The tag named in the metadata contains all cited folders, and the paper in it is the deposited file."
  - "The appendix lists round, folder, program version, command, and digest up to Round 20."
  - "The listed commands succeed in a clean clone of the tag."
  - "The full lane passes on the tagged commit."
  - "Negative case: the release test fails for the present metadata with tag v2.1.0."
target_milestone: "current"
implementation_log: "Committed b0d3def: updated paper/.zenodo.json to 2.2.0-alpha.1 targeting tree/v2.2.0 with all 16 frontmatter keywords synchronized in order, clarified M5/M6 release-gate rules in docs/MILESTONES.md and recorded SW-19 poppler in docs/SOFTWARE.md, updated paper/README.md with explicit git checkout v2.1.0 backtest instructions and 181-page metadata, extended Appendix W of paper/paper.qmd with cited Round 1-20 reproducibility Table 48 ({#tbl-repro-rounds}) and rebuilt paper/paper.tex + paper/paper.pdf, extended programs/rust/powsec-cli/tests/release_seal_gate.rs with strict version/keyword/cited-path/tag/seal checks and negative v2.1.0 failure cases, and added programs/python/test_reproduction_table.py."
verification_log: "passed: cargo test --locked -p powsec-cli --test release_seal_gate (6/6 passed including negative_present_v210_metadata_and_tag_fail_release_gate), pytest programs/python/test_reproduction_table.py (5/5 passed), check-full.sh, project-scaffolder check (2,773 files, 0 errors, 0 warnings)."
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
