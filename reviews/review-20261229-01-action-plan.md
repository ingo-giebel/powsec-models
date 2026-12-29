---
title: "Action plan for review 2026-12-29-01"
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
plan_status: "done"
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
implementation_log: "Commit cc13805 truncated shadow log.jsonl, receipts.jsonl, and AMENDMENTS.txt copies in make_research_shadow of research/strategy-live/test_live.py to their frozen byte prefixes (8,305, 415, and 6,466 bytes) across any real record length, published the December 28, 2026 live decision line and receipt (2026-12-29T06:14:55+00:00), excluded gitignored LIVE_SCRATCH paths (strategy-live/root/, strategy-live/work.pkl, strategy-live/replay.pkl) from unlisted-file errors in research/run.py, updated research/strategy-live/reproduce_from_github.py to hash only the frozen 6,466-byte AMENDMENTS.txt prefix and fetch hourly Bitstamp prices through the current UTC hour, documented partial log.jsonl fragment repair and frozen test_books.py BOOKS WRONG limits in research/strategy-live/README.md, and updated research/provenance.csv and both printed provenance digests in paper/paper.qmd to SHA-256 prefix a5fbeb29e654."
verification_log: "passed: on 5588666 (storing the December 28, 2026 line) and in a disposable clone with valid lines for December 28, 29, and 30, 2026 in log.jsonl and receipts.jsonl (C1), 'uv run --project programs/python --locked python -B -m unittest discover -s research/strategy-live -p test_live.py' -> 'Ran 21 tests in 39.649s / OK' on clean 5588666 and 'Ran 21 tests in 44.104s / OK' on the 5-line clone, 'uv run --project programs/python --locked python -B research/run.py verify' -> '852 files agree with provenance.csv, 32 plan hashes agree', and single-file 'uv run --project programs/python --locked pytest programs/python/test_reproduction_table.py' -> '== 12 passed in 55.57s ==' on 5588666 ('== 12 passed in 62.09s (0:01:02) ==' on the 5-line clone); with an appended 6th amendment (C2), '(cd research/strategy-live && uv run --project ../../programs/python --locked python -B reproduce_from_github.py --check-code-hashes)' -> 'Summary: exact_ok=17, documented_change_ok=3, data_ok=0, data_absent_or_revised=4, failures=0' (exit 0), whereas a 1-byte edit at offset 10 in the 6,466-byte prefix exited 1 with '[FAIL]        AMENDMENTS.md'; with research/strategy-live/root/, work.pkl, and replay.pkl present (C3), 'uv run --project programs/python --locked python -B research/run.py verify' -> '852 files agree with provenance.csv, 32 plan hashes agree', whereas adding research/strategy-live/unlisted_probe.txt exited 1 with 'strategy-live/unlisted_probe.txt: not listed in provenance.csv'; the remediation coordinator read research/strategy-live/README.md:27 on partial log.jsonl repair and ran '(cd research/strategy-live && uv run --project ../../programs/python --locked python -B -m unittest test_live.LiveRecord.test_partial_log_decision_line_stops_and_recovers_after_trim)' -> 'Ran 1 test in 3.295s / OK' (C4); under a mocked 2027-03-15T12:34:56Z clock (C5), '(cd research/strategy-live && uv run --project ../../programs/python --locked python -B -m unittest test_live.LiveRecord.test_fetch_bitstamp_hourly_extends_past_december_2026_to_current_utc_hour)' -> 'Ran 1 test in 0.023s / OK' (10,524 contiguous hourly bars without a gap after 2026-12-24); the remediation coordinator read research/strategy-live/README.md:29 on when frozen test_books.py prints BOOKS WRONG and fails after 2027-11-26 (C6); and for the negative case on assessed commit 80d4b48 with one valid 2026-12-28 line appended (C7), 'uv run --project programs/python --locked python -B -m unittest discover -s research/strategy-live -p test_live.py' exited 1 with 'Ran 17 tests in 27.799s / FAILED (failures=1)'."
status: "done"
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
implementation_log: "Commit 49c8885 carried out D-01 Option A (preserving the five unrewritten Round 15 and Round 19 commits under local non-pushed refs/backup/* references in the canonical repository while keeping 64 of 338 main tests unchanged), updated research/round-18-horizons/README.md:205, research/README.md:43,81, and research/PLANS.md:23,37,84,90 to qualify undated plan hashes, author versus rewritten commit times, Table 1 file-time captions, and provenance category counts (644 unchanged, 110 modified, 1 added after the first review, plus frozen-prefix live-record verification), updated the three Round 20 causal sentences in paper/paper.qmd:1847,1899,1903 after checking single-day switch returns on the Round 20 2015-2019 standard.csv panel, aligned settling-tick means and the -0.12 to -0.27 cosine range in research/round-20-coupled-rust/README.md:81 and literature/lillicrap-2016-feedback-alignment.md:85, corrected all seven F-05 references and numbers across paper/paper.qmd ([-@fig-atlas-*] cross-references in @tbl-nn-lineage, 21-to-126-day TDNN/TCN/patch windows, no-delay vs. 0-5d fair-measure wealth, 53% to 75% Bitcoin share, Round 18 vs. Round 19 delayed holding, and Round 19 28-feature panel), and added regression tests in programs/python/test_manuscript_claims.py; commit 7be3ab0 rendered paper/paper.tex and paper/paper.pdf, and commit 5588666 aligned paper/CHANGELOG.md."
verification_log: "passed: on 5588666, single-file 'uv run --project programs/python --locked pytest programs/python/test_manuscript_claims.py' -> '== 88 passed in 11.41s =='; for C1, 'uv run --project programs/python --locked pytest programs/python/test_manuscript_claims.py -k test_undated_plans_in_round_readmes_and_commit_time_disclosures' -> '== 1 passed, 87 deselected in 6.66s ==' and the remediation coordinator read research/round-18-horizons/README.md:205; for C2, the remediation coordinator read research/PLANS.md:19,23,84,90 confirming 64 of 338 is unchanged alongside author and commit times for Round 15 (02:30:53/02:33:25 vs. 11:49:46) and Round 19 amendments (00:50:38/01:05:50 vs. 01:44:09); for C3, the remediation coordinator read research/README.md:43 and research/PLANS.md:37 (Table 1 file-time caption); for C4, 'git for-each-ref refs/backup/' in the canonical repository listed all 5 expected commits (refs/backup/round-15-full-results -> 3023726050c8, refs/backup/round-15-plan -> 3a3601393ab0, refs/backup/round-15-val-result -> db3a954f2d0d, refs/backup/round-19-amendments -> 17eb1c018d86, refs/backup/round-19-correction -> 7022f4785f8e); for C5, on the local Round 20 standard.csv panel (SHA-256 prefix 8542377934fa matching research/round-20-coupled-rust/results20.json:1667), \"R20_STANDARD_CSV=$PANEL_DIR/standard.csv uv run --project programs/python --locked python -c 'import csv,os; rows=[r for r in csv.DictReader(open(os.environ[\"R20_STANDARD_CSV\"])) if \"2015-01-01\"<=r[\"date\"]<=\"2019-12-31\"]; btc=[((float(r[\"btc_evening_price\"])/float(r[\"btc_morning\"]))*(1-0.0022)-float(r[\"tbill_evening_price\"])/float(r[\"tbill_morning\"]))*1e4 for r in rows]; msci=[((float(r[\"msci_evening_price\"])/float(r[\"msci_morning\"]))*(1-0.0007)-float(r[\"tbill_evening_price\"])/float(r[\"tbill_morning\"]))*1e4 for r in rows]; print(f\"n={len(rows)} btc_pos={sum(x>0 for x in btc)/len(btc):.4%} btc_mean_bps={sum(btc)/len(btc):.2f} msci_pos={sum(x>0 for x in msci)/len(msci):.4%} msci_mean_bps={sum(msci)/len(msci):.2f}\")'\" printed 'n=1258 btc_pos=41.6534% btc_mean_bps=-21.59 msci_pos=43.4817% msci_mean_bps=-10.48' and the remediation coordinator read paper/paper.qmd:1847,1899,1903; for C6, the remediation coordinator read paper/paper.qmd:294,327,1458,1531,1568-1574,1584,1899, research/round-20-coupled-rust/README.md:81, literature/lillicrap-2016-feedback-alignment.md:85, and research/README.md:81, verified Table 22 on page 77 of paper/paper.pdf prints figure numbers 41--96 (and Appendix F), and ran 'uv run --project programs/python --locked pytest programs/python/test_manuscript_claims.py -k \"test_round20_readme_ticks_alignment_and_causal_sentences or test_research_readme_provenance_category_counts or test_nn_lineage_table_figure_references_and_f05_numbers\"' -> '== 3 passed, 85 deselected in 3.62s =='; and for the negative case (C7) with 80d4b48:research/round-18-horizons/README.md restored in a disposable clone, 'uv run --project programs/python --locked pytest programs/python/test_manuscript_claims.py -k test_undated_plans_in_round_readmes_and_commit_time_disclosures' exited 1 with '== 1 failed, 87 deselected in 4.54s =='."
status: "done"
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
implementation_log: "Commit a3e6472 added a trading-active multi-cutoff prefix-invariance test (trading_prefix_records_are_independent_of_later_rows on trading_panel with missing cutoff-adjacent volumes and asymmetric surge and crash post-cutoff shocks) and a step-by-step daily wealth ledger check (daily_ledger_books_the_held_asset_overnight_and_the_target_intraday) in programs/rust/powsec-core/tests/coupled_nn_learning.rs while leaving synthetic_panel and Round 20 digests untouched, updated both protected-path comments and added protected_input_keeps_both_edges_of_the_widest_path_despite_low_activity in programs/rust/powsec-core/src/coupled_nn_graph.rs, added distinct open-versus-morning price assertions in programs/rust/powsec-core/src/coupled_nn_data.rs, refined Round 20 settling-cause and 64-path patterns plus paper/.zenodo.json retracted-word scanning across programs/python/test_manuscript_claims.py and supplementary/build_supplementary.py, and scoped assert_edition_date_synchronized in programs/python/test_layout_and_public_pages.py to paper/CHANGELOG.md entries touching paper/paper.pdf while verifying \\date{...} in paper/paper.tex."
verification_log: "passed: on 5588666, unchanged 'cargo test --manifest-path programs/rust/Cargo.toml --locked -p powsec-core --lib' -> 'test result: ok. 517 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 5.53s' and 'cargo test --manifest-path programs/rust/Cargo.toml --locked -p powsec-core --test coupled_nn_learning' -> 'test result: ok. 12 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.02s', while injecting each of the three look-aheads (future volume fallback, next-day >10% drop to bills, and better next-day fill) in a disposable clone made 'cargo test --manifest-path programs/rust/Cargo.toml --locked -p powsec-core --test coupled_nn_learning -- --exact trading_prefix_records_are_independent_of_later_rows' fail with 'test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 11 filtered out; finished in 0.01s' (C1); '(cd research/round-20-coupled-rust && shasum -a 256 -c HASHES.txt)' verified all 9 files OK and 'git diff --stat 80d4b48..5588666 -- research/round-20-coupled-rust/HASHES.txt \"research/round-20-coupled-rust/*.json\" configuration/fixtures/coupled-nn.csv' returned 0 diff bytes (C2); the remediation coordinator read programs/rust/powsec-core/src/coupled_nn_graph.rs:186-189 and :1069-1074 confirming both protected-path comments match the two-step tie-breaking algorithm (C3); in a disposable clone, removing '|| locked_edge[e]' in coupled_nn_graph.rs:1308 failed 'cargo test --manifest-path programs/rust/Cargo.toml --locked -p powsec-core --lib -- --exact coupled_nn_graph::tests::protected_input_keeps_both_edges_of_the_widest_path_despite_low_activity' with 'pruning must keep both edges of the protected input's widest path to a readout' ('test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 516 filtered out; finished in 0.00s'), replacing d.overnight[i] with d.overnight[chosen] in coupled_nn.rs:141 failed 'cargo test --manifest-path programs/rust/Cargo.toml --locked -p powsec-core --test coupled_nn_learning -- --exact daily_ledger_books_the_held_asset_overnight_and_the_target_intraday' with '2020-01-07: overnight must use the previously held asset's morning divided by its previous evening' ('test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 11 filtered out; finished in 0.00s'), and dividing by open in coupled_nn_data.rs:308 failed 'cargo test --manifest-path programs/rust/Cargo.toml --locked -p powsec-core --lib -- coupled_nn_data::tests::' with '2019-12-27 asset 0: intraday must use evening over morning, not open' ('test result: FAILED. 3 passed; 2 failed; 0 ignored; 0 measured; 512 filtered out; finished in 0.05s') (C4); 'uv run --project programs/python --locked pytest programs/python/test_manuscript_claims.py -k \"test_round_20_settling_guard_distinguishes_path_counts_from_causes or test_retracted_59_of_64_rejected_across_vision_readme_and_active_pages\"' -> '== 2 passed, 86 deselected in 2.77s ==' and 'uv run --no-project --with-requirements supplementary/requirements.lock python -B supplementary/build_supplementary.py --test' exited 0 (C5); single-file 'uv run --project programs/python --locked pytest programs/python/test_layout_and_public_pages.py' -> '== 45 passed in 8.70s ==' including 'uv run --project programs/python --locked pytest programs/python/test_layout_and_public_pages.py -k test_edition_date_matches_newest_paper_changelog_entry' -> '== 1 passed, 44 deselected in 0.11s ==' (C6); and for the negative case on assessed commit 80d4b48 (C7), 'cargo test --manifest-path programs/rust/Cargo.toml --locked -p powsec-core --test coupled_nn_learning -- --exact pre_test_state_is_independent_of_every_holdout_observation' passed ('test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 9 filtered out; finished in 0.01s') under each of the three look-aheads."
status: "done"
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
implementation_log: "Commit 06f5c09 reconciled all eight F-11 literature records against Crossref/DataCite, primary Warwick thesis PDF title pages, and Bitcoin Forum Topic 43692 (updating pugatsov-2026-blockchain-execution-dilemma.md to its published LIPIcs title and pinning titles across F18_EXPECTED_RECORDS, reconciling roughgarden-2021-transaction-fee-mechanism.md to ACM EC 2021 proceedings as paper-conference, updating scharnowski-2026-bitcoin-blackout-proof.md and mazur-2025-spot-bitcoin-etfs.md to published journal DOIs 10.1016/j.jfs.2026.101569 and 10.3905/jai.2025.1.239 with explicit preprint-abstract provenance notes, renaming title-page-verified Warwick theses geng-2015-limit-order-book.md for Xin Geng, wong-2002-pricing-corporate-debt.md, and rozental-2019-essays-exchange-traded.md with updated literature/README.md rows and author digest, and restoring thread title 'Possible way to make a very profitable 50 plus ish attack for pools?' with replies #6-#14 attribution in artforz-2011-bitcoin-timewarp-off-by-one.md), reclassified all 126 conference-paper records from article-journal to paper-conference, and carried out D-02 Option A and F-12 by adding sharma-2019-high-performance-computing as the sixth RETAINED_SCOPE_EXCEPTIONS entry in programs/python/test_literature_register.py, broadening concept/PRIOR-ART-EVALUATION.md:29,38 beyond energy-system works, and aligning scope justifications with staged abstracts."
verification_log: "passed: on 5588666, single-file 'uv run --project programs/python --locked pytest programs/python/test_literature_register.py' -> '== 30 passed in 0.70s =='; for C1, the remediation coordinator read all eight reconciled literature records on 5588666 (pugatsov-2026, roughgarden-2021, scharnowski-2026, mazur-2025, geng-2015, wong-2002, rozental-2019, and artforz-2011) and ran 'uv run --project programs/python --locked pytest programs/python/test_literature_register.py -k \"test_f18_fourteen_reconciled_records or test_f11_reconciled_records_and_readme_rows\"' -> '== 2 passed, 28 deselected in 0.09s =='; for C2, 'uv run --project programs/python --locked pytest programs/python/test_literature_register.py -k \"test_conference_proceedings_are_not_typed_article_journal or test_negative_rejects_conference_typed_as_article_journal\"' -> '== 2 passed, 28 deselected in 0.07s ==' and \"uv run --project programs/python --locked python -c 'import json,pathlib,re,subprocess; pat=re.compile(r\"```json\\s*(\\{.*?\\})\\s*```\",re.S); cur={p.name:json.loads(pat.search(p.read_text()).group(1))[\"type\"] for p in sorted(pathlib.Path(\"literature\").glob(\"*.md\")) if pat.search(p.read_text())}; changed=[p.split(\"/\",1)[1] for p in subprocess.check_output([\"git\",\"diff\",\"--name-only\",\"80d4b48..5588666\",\"--\",\"literature\"],text=True).splitlines() if p.endswith(\".md\")]; chg=[(n,json.loads(pat.search(subprocess.check_output([\"git\",\"show\",f\"80d4b48:literature/{n}\"],text=True)).group(1))[\"type\"],cur[n]) for n in changed if n in cur and subprocess.run([\"git\",\"cat-file\",\"-e\",f\"80d4b48:literature/{n}\"],capture_output=True).returncode==0]; chg=[x for x in chg if x[1]!=x[2]]; print(\"retyped_count=\"+str(len(chg)),\"all_article_to_conf=\"+str(all(a==\"article-journal\" and b==\"paper-conference\" for _,a,b in chg)),\"total_paper_conference=\"+str(sum(v==\"paper-conference\" for v in cur.values())))'\" printed 'retyped_count=126 all_article_to_conf=True total_paper_conference=166'; for C3, the remediation coordinator read CROSS_DISCIPLINARY_VENUES in programs/python/test_literature_register.py and ran 'uv run --project programs/python --locked pytest programs/python/test_literature_register.py -k \"test_venues_outside_core_disciplines_are_justified or test_negative_rejects_misjustified_or_unauthorized_scope_exceptions\"' -> '== 2 passed, 28 deselected in 0.22s =='; for C4, the remediation coordinator read programs/python/test_literature_register.py:1443-1452,1833 and concept/PRIOR-ART-EVALUATION.md:29,38 (verifying all six named exceptions including sharma-2019-high-performance-computing and broadened energy-plus-cloud-HPC wording); and for the negative case (C5) with 80d4b48:literature/pugatsov-2026-blockchain-execution-dilemma.md restored in a disposable clone, 'uv run --project programs/python --locked pytest programs/python/test_literature_register.py -k test_f18_fourteen_reconciled_records' exited 1 with '== 1 failed, 29 deselected in 0.08s =='."
status: "done"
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
implementation_log: "Commit a30bb1a carried out D-03 Option A by replacing '(c) Out-of-sample test' in paper/figures/build_atlas.py with '(c) Test on the known years <period>' (2020-2026, 2019-2026, or 1990-2026) and regenerating all 56 network plates (study-62-atlas through study-103-atlas and study-109-atlas through study-122-atlas, .svg and .pdf), replacing remaining active uses of out-of-sample for known holdout years across paper/paper.qmd, programs/python/figures.py, paper/figures/README.md, and research/round-18-horizons/README.md, removing obsolete allowlist exemptions and extending test_retracted_words_are_absent_from_active_pages in programs/python/test_manuscript_claims.py to scan plate text directly, widening the 'Stress above average?' box on study-50-learning in programs/python/figures.py:3279 to (23, 72, 56) and rebuilding study-50-learning.svg/.pdf and study-59-regimes.svg/.pdf, and extending _check_svg_clearance with 8 parametrized negative tests in programs/python/test_figures.py to reject filled shapes with effective opacity >= 0.8 painted over prior text."
verification_log: "passed: on 5588666, for C1, single-file 'uv run --project programs/python --locked pytest programs/python/test_manuscript_claims.py' -> '== 88 passed in 11.41s ==' (targeted 'uv run --project programs/python --locked pytest programs/python/test_manuscript_claims.py -k \"test_retracted_words_are_absent_from_active_pages or test_retracted_words_of_the_reviewed_revision_are_found\"' -> '== 23 passed, 65 deselected in 4.12s ==') and \"uv run --project programs/python --locked python -c 'import collections,pathlib,re,subprocess; nums=list(range(62,104))+list(range(109,123)); gs=lambda p:subprocess.check_output([\"git\",\"show\",p]); pt=lambda b:subprocess.check_output([\"pdftotext\",\"-\",\"-\"],input=b).decode(); chk=lambda n:(s1:=gs(f\"80d4b48:paper/figures/study-{n}-atlas.svg\").decode(),s2:=pathlib.Path(f\"paper/figures/study-{n}-atlas.svg\").read_text(),m:=re.search(r\"\\(c\\) Test on the known years ([0-9\\u2013-]+)\",s2),p1:=pt(gs(f\"80d4b48:paper/figures/study-{n}-atlas.pdf\")),p2:=pt(pathlib.Path(f\"paper/figures/study-{n}-atlas.pdf\").read_bytes()),m and [l for l in s2.splitlines() if \"<!-- \" in l and \"(c)\" not in l]==[l for l in s1.splitlines() if \"<!-- \" in l and \"(c)\" not in l] and p1.replace(\"(c) Out-of-sample test\",m.group(0))==p2 and m.group(1))[-1]; vals=[chk(n) for n in nums]; assert all(vals); print(\"plates=\"+str(len(vals)),\"periods=\"+str(dict(collections.Counter(vals))))'\" printed \"plates=56 periods={'2020–2026': 39, '1990–2026': 16, '2019–2026': 1}\"; for C2, the remediation coordinator read programs/python/figures.py:3279 ('(23, 72, 56, \"Stress above average?\", BLUE)') and visually inspected both standalone paper/figures/study-50-learning.pdf (rendered via pdftoppm at 300 DPI) and page 56 of rendered paper/paper.pdf (rendered via pdftoppm at 250 DPI), confirming clear horizontal margins on both 'S' and '?' without touching the blue border; and for C3, single-file 'uv run --project programs/python --locked pytest programs/python/test_figures.py' -> '== 30 passed in 49.57s ==' (targeted 'uv run --project programs/python --locked pytest programs/python/test_figures.py -k \"test_svg_rejects_late_fill_over_text or test_svg_rejects_partial_cover_at_threshold\"' -> '== 8 passed, 22 deselected in 1.02s ==')."
status: "done"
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
implementation_log: "Commit 34a077b completed steps 2, 6, and 7 of the 2.2.0 release checklist in docs/MILESTONES.md (four-place edition-date synchronization, concise 2.2.0 RC Table 1 wording in docs/PROJECT-STATUS.md, paper/CHANGELOG.md and programs/rust/CHANGELOG.md entries, removal of completed reviews and conversion of remaining review links into code spans, and pre-/post-tag release_seal_gate checks while keeping rehearsals untagged), made the active workspace qualification sentence in paper/paper.qmd:2970 release-invariant, emitted explicit 'SKIPPED release tag annotation and tagged version: refs/tags/v<version> is absent' and 'SKIPPED deep lane plan: needs the v2.0.0 tag and cargo-mutants' stderr notices in programs/rust/powsec-cli/tests/release_seal_gate.rs and programs/rust/powsec-core/tests/m34_backtest_properties.rs, tightened legacy_cascade_conservation_abs_tol in configuration/backtest-policy.schema.json to exclusiveMaximum 1.0, added the deep-lane plan test as the fifth hosted omission across .github/workflows/check.yml:78, programs/shell/check-fast.sh:188, and docs/PROJECT-STATUS.md:60, and hardened workflow parity and regression tests in programs/python/test_manuscript_claims.py; commit 5588666 aligned configuration/CHANGELOG.md and programs/rust/powsec-cli/CHANGELOG.md."
verification_log: "passed: for C1, in a disposable, subsequently trashed 2.2.0 rehearsal clone prepared from committed 34a077b strictly following the written untagged rehearsal steps in docs/MILESTONES.md, 'programs/shell/check-full.sh' exited 0 before tagging (21 live tests, 316 Python tests in each lane at 97.82% coverage, 864 Rust tests at 97.14% line coverage across 75,682 lines, 5/5 supplementary artifacts, and 'Checked 2774 files against 174 rules of standard set 2.0.1: 0 errors, 0 warnings, 0 infos, 2782 review tasks'), and in a separate post-tag gate probe inside that isolated clone before trashing it, 'cargo test --manifest-path programs/rust/Cargo.toml --locked -p powsec-cli --test release_seal_gate' passed 'test result: ok. 16 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 32.65s' after annotated tag v2.2.0; for C2, 'pdftotext -layout paper/paper.pdf - | grep -n \"2\\\\.2\\\\.0-alpha\\\\.1\"' on the disposable 2.2.0 rehearsal PDF returned only 6 historical/stored-experiment matches while line 10897 identified producing CLI 2.2.0, and on 5588666 'uv run --project programs/python --locked pytest programs/python/test_manuscript_claims.py -k workspace_qualification_sentence' -> '== 1 passed, 87 deselected in 1.98s =='; for C3, on 5588666 'cargo test --manifest-path programs/rust/Cargo.toml --locked -p powsec-cli --test release_seal_gate missing_and_misnamed_final_release_tags_emit_skipped_notice -- --exact' -> 'test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 15 filtered out; finished in 0.35s', and in the separate disposable-clone tag probe 'cargo test --manifest-path programs/rust/Cargo.toml --locked -p powsec-cli --test release_seal_gate -- --nocapture' printed 'test result: ok. 16 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 33.26s' without a tag (absent.log), 'test result: ok. 16 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 33.27s' with annotated misnamed tags v2.2 and 2.2.0 (misnamed.log), and 'test result: ok. 16 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 32.65s' with annotated tag v2.2.0 (tagged.log), with 'grep -cF \"SKIPPED release tag\"' -> absent.log:1, misnamed.log:1, tagged.log:0 (temporary clone trashed and canonical checkout verified clean and untagged); for C4, on 5588666 'cargo test --manifest-path programs/rust/Cargo.toml --locked -p powsec-cli --test release_seal_gate backtest_policy_schema_rejects_unit_cascade_tolerance_and_accepts_sub_unit -- --exact' -> 'test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 15 filtered out; finished in 0.03s' and 'uv run --project programs/python --locked pytest programs/python/test_manuscript_claims.py -k backtest_policy_schema_rejects_unit_cascade_tolerance' -> '== 1 passed, 87 deselected in 1.35s ==' (rejecting 1.0 and accepting 0.999999); and for C5, the remediation coordinator read .github/workflows/check.yml:78, programs/shell/check-fast.sh:188, and docs/PROJECT-STATUS.md:60 confirming all three omitted-check lists name the deep-lane plan test, 'cargo test --manifest-path programs/rust/Cargo.toml --locked -p powsec-core --test m34_backtest_properties deep_plan_prints_skipped_line_when_cargo_mutants_is_missing -- --exact' -> 'test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 8 filtered out; finished in 0.04s', and 'uv run --project programs/python --locked pytest programs/python/test_manuscript_claims.py -k fast_lane_workflow_pins' -> '== 1 passed, 87 deselected in 1.39s ==' (including negative pytest.raises(AssertionError) probes at programs/python/test_manuscript_claims.py:2280-2330 for 'run: true', 'continue-on-error: true', 'if: false', 'if: always()', command-prefixed unpinned tools, and unsupported Cargo subcommands)."
status: "done"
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
implementation_log: "Commit 7be3ab0 rendered final 183-page paper/paper.pdf and paper/paper.tex (dated 2026-12-29, 837 accepted index marks, embedding all 58 updated vector plates and provenance SHA-256 prefix a5fbeb29e654) from paper/paper.qmd, and commit 5588666 aligned changelog and status wording across paper/CHANGELOG.md (0.55.2), configuration/CHANGELOG.md (0.19.2), programs/rust/powsec-cli/CHANGELOG.md (0.19.3), docs/PROJECT-STATUS.md (0.123.7), and docs/CHANGELOG.md (0.111.5) alongside programs/rust/powsec-core/CHANGELOG.md (0.45.2) for 17/17 modified-directory changelog coverage while keeping closed review-20261228-02 files untouched and paper/paper.pdf byte-identical, and recorded complete per-criterion committed-state command outputs and named reader checks across AP-01 through AP-07 and F-01 through F-15."
verification_log: "passed: for C1, the remediation coordinator and the independent cross-audit reviewer read every package and finding log in reviews/review-20261229-01-action-plan.md and reviews/review-20261229-01.md, confirming that each of the 38 acceptance criteria across AP-01 through AP-07 names an exact command and result on a published committed SHA or a named reading check with single-file test counts, zero unresolved commit SHAs, and untouched review-20261228-02 records ('git diff 80d4b48..5588666 -- reviews/review-20261228-02*' empty); for C2, the remediation coordinator read paper/paper.qmd:9 ('date: \"2026-12-29\"'), paper/.zenodo.json:5 ('\"publication_date\": \"2026-12-29\"'), docs/PROJECT-STATUS.md:50 ('dated 2026-12-29'), paper/README.md:17 ('the 2026-12-29 183-page paper.pdf'), and paper/CHANGELOG.md CHG-20261229-003, visually inspected rendered paper/paper.pdf pages 1, 56, and 183 (rendered via pdftoppm), and ran single-file 'uv run --project programs/python --locked pytest programs/python/test_layout_and_public_pages.py' -> '== 45 passed in 8.70s ==' (including 'uv run --project programs/python --locked pytest programs/python/test_layout_and_public_pages.py -k test_edition_date_matches_newest_paper_changelog_entry' -> '== 1 passed, 44 deselected in 0.11s =='); for C3, on committed 5588666 with the December 28, 2026 live decision line and receipt in research/strategy-live/log.jsonl and receipts.jsonl, 'programs/shell/check-full.sh' exited 0 ('==> check-full passed': gitleaks 'no leaks found', typos, shellcheck, taplo, Python figure checks 'All checks passed!', 'Ran 21 tests in 39.670s' in research/strategy-live/test_live.py, share-matched-null and supplementary unit self-tests, '================== 316 passed, 1 warning in 181.67s (0:03:01) ==================' in check-fast and '================== 316 passed, 1 warning in 182.58s (0:03:02) ==================' under coverage at 97.82% across 3,898 statements ('TOTAL                    3898     85    98%'), '852 files agree with provenance.csv, 32 plan hashes agree', 864/864 Rust tests across 26 suites, 'Checked 2782 files against 174 rules of standard set 2.0.1: 0 errors, 0 warnings, 0 infos, 2814 review tasks.', osv-scanner 'Total 0 packages affected by 0 known vulnerabilities', 'Verified 5/5 supplementary artifacts byte-for-byte (xlsx=1,000,006 B, sha256=cc31549e7b215201da23fb8ffcc77cc0404bc4a3f59f69ff2d4422637fb76dad; master_rows=2,487).', cargo deny 'advisories ok, bans ok, licenses ok, sources ok', and 817/817 llvm-cov tests across 23 suites at '97.14%' line coverage across 75,682 lines) and hosted GitHub Actions Check (Fast lane) run 52613425948 (https://github.com/ingo-giebel/powsec-models/actions/runs/52613425948) on commit 55886667ae77e6076d30e0fd814eeada9fc1dabc passed ('curl -fsS https://api.github.com/repos/ingo-giebel/powsec-models/actions/runs/52613425948' -> status 'completed', conclusion 'success', following passing run 52609335351 on 7be3ab0); and for C4 (negative cases), running \"uv run --project programs/python --locked python -c 'import json,pathlib,re,sys; QS=r\"(?:(?<!\\w)\\x27(?:[^\\x27]|(?<=\\w)\\x27(?=\\w))*\\x27(?!\\w)|\\x22(?:[^\\x22]|(?<!\\w)\\x27[^\\x27]*\\x27(?!\\w))*\\x22)\"; CMD=re.compile(r\"\\b(?:cargo|uv|git|shasum|pdftotext|curl)\\b|programs/\"); RES=re.compile(r\"->|\\b(?:exited [01]|printed|passed|verified|returned|listed|failed|fail with)\\b\"); RD=re.compile(r\"\\b(?:remediation coordinator|independent cross-audit reviewer)\\b.*\\bread\\b.*\\b[A-Za-z0-9_./-]+(?:\\.[a-z0-9]+|:\\d+)\"); t=pathlib.Path(sys.argv[1]).read_text(); blocks=re.findall(r\"~~~yaml\\n(package_id:.*?)\\n~~~\",t,re.S); blocks or sys.exit(\"REJECT: no package records found\"); ev=lambda c,qs:(any(CMD.search(q) for q in qs) and bool(RES.search(c))) or bool(RD.search(c)); chk=lambda v,n:(ts:=[],u:=re.sub(QS,lambda m:(ts.append(m.group(0)),f\"\\x00{len(ts)-1}\\x00\")[1],v),cs:=u.split(\"; \"),[f\"C{i}\" for i in range(1,n+1) if not any(re.search(rf\"\\bC{i}\\b\",c) and ev(c,[ts[int(k)] for k in re.findall(r\"\\x00(\\d+)\\x00\",c)]) for c in cs)])[-1]; parsed=[(re.search(r\"package_id:\\s*\\x22(AP-\\d+)\\x22\",b).group(1),re.search(r\"status:\\s*\\x22([^\\x22]+)\\x22\",b).group(1),len(re.search(r\"acceptance_criteria:\\n((?:  - .*\\n)+)\",b).group(1).strip().splitlines()),json.loads(re.search(r\"verification_log:\\s*(\\x22.*\\x22)\\nstatus:\",b,re.S).group(1))) for b in blocks]; done=[(p,n,chk(v,n)) for p,s,n,v in parsed if s==\"done\"]; bad=[(p,m) for p,_,m in done if m]; bad and sys.exit(f\"REJECT {bad[0][0]} status=done: missing criterion evidence for {bad[0][1]}\"); print(f\"OK {len(done)}/{len(done)} done packages cover {sum(n for _,n,_ in done)}/{sum(n for _,n,_ in done)} criteria with command/result or named-reading evidence\")' reviews/review-20261229-01-action-plan.md\" printed 'OK 7/7 done packages cover 38/38 criteria with command/result or named-reading evidence' (exit 0), whereas running the same command on a synthetic copy with AP-07's C4 clause omitted while status remained 'done' exited 1 with \"REJECT AP-07 status=done: missing criterion evidence for ['C4']\", running it on a synthetic copy replacing AP-07's C4 clause with 'and for C4, no evidence.' while status remained 'done' likewise exited 1 with \"REJECT AP-07 status=done: missing criterion evidence for ['C4']\", and setting status to 'in-progress' on that incomplete copy exited 0 ('OK 6/6 done packages cover 34/34 criteria with command/result or named-reading evidence')."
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
