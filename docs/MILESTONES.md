---
title: "PoW Security Models milestones"
document_type: "operations-guide"
status: "current"
version: "0.11.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-22"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models milestones

This plan defines the evidence-gated delivery roadmap of PoW Security Models from `M0` through `M5`, progressing from repository normalization and architectural specification (`M0`), empirical `2023–2026` dataset freeze (`M1`), and the coupled `v2.0.0` Rust simulation engine (`M2`) to the February-vs.-December 2026 out-of-sample backtest (`M3`), the standalone follow-up research paper and `v2.1.0` archival release (`M4`), and the multi-part technical community synthesis series (`M5`). [PROJECT-STATUS](PROJECT-STATUS.md) tracks live execution state.

## 1. Milestone overview

The dependency flow below illustrates how the `v1.2.0` legacy baseline and `M0` specification unlock the `v2.0.0` Rust engine, the `v2.1.0` empirical follow-up paper, and public dissemination.

```mermaid
flowchart LR
  M0["M0 Normalization & Concept"] --> M1["M1 2023-2026 Dataset Freeze"]
  M1 --> M2["M2 Coupled Rust Engine (v2.0.0)"]
  M2 --> M3["M3 Feb-vs-Dec 2026 Backtest"]
  M3 --> M4["M4 Follow-Up Paper & DOI (v2.1.0)"]
  M4 --> M5["M5 Community Technical Series"]
```

Table 1 lists every milestone in delivery order with its synchronized status, deliverable, and exit gate.

**Table 1.** Milestones and their status. `Milestone and status` names the identifier and title with the status synchronized with [PROJECT-STATUS](PROJECT-STATUS.md), `Objective and exit criterion` states the deliverable and when it counts as complete, and `Release` names the target release tag.

| Milestone and status | Objective and exit criterion | Release |
|---|---|---|
| M0 Repository normalization, architecture, and requirements *(released 2026-12-07)* | Migrate to `main`, adopt Scaffolder `2.0.1`, freeze `v1.2.0` in `legacy/`, init `powsec-core`, pass `check-fast.sh`/`check-full.sh` and `ENG-036` `schema_fixtures`, close `M0` reviews, and obtain acceptance + `M0` release `v1.3.0` | `v1.3.0` |
| M1 Prior-art evaluation and dataset freeze (`2023–2026`) *(released 2026-12-16)* | Evaluate `>= 1,000` prior-art sources in `literature/` (gitignored downloads) and SHA-256-pin `2023–2026` BTC, miner 10-Q/10-K, AI-beta, `BIP-110`, and ETF/treasury snapshots in `data/` | `v2.0.0` |
| M2 Coupled Rust simulation engine and sensitivity suite *(released 2026-12-16)* | Implement five coupled engines in `powsec-core` + `powsec-cli` via 14-day Gates `M2.1`–`M2.4` (strict loader, `(path, stage)` RNG, cash/BTC/OTC conservation, bijective Sobol, property/mutation tests) and release `v2.0.0` | `v2.0.0` |
| M3 February-vs.-December 2026 ex-post backtest and early-warning indicators *(current since 2026-12-16)* | Score frozen `v1.2.0` predictions head-to-head against realized Feb–Dec 2026 stress data and `v2.0.0` coupled hindcasts; validate operational hashprice, block-dilation, and treasury/ETF cascade indicators | `v2.1.0` |
| M4 Follow-up research paper and adversarial review *(planned; draft prepared alongside M3)* | Review the standalone [paper](../paper/README.md) and reproducible figures for acceptance. Publication targets a new Zenodo record and DOI plus a separate arXiv submission. | `v2.1.0` |
| M5 Technical community series and synthesis *(planned)* | Publish a structured multi-part technical series addressing community peer critiques of the February 2026 study, presenting the backtest verdict, and linking the `v2.1.0` Rust suite and follow-up DOI | Post-`v2.1.0` |

Independent peer reviews must close without blockers before the design authority decides milestone acceptance. Acceptance does not authorize a release tag. Tagging `v2.1.0` requires a separate design-authority decision (`VCS-011`). After publication authorization, deposit the preprint as a new Zenodo record with its own DOI and submit it separately to arXiv. Record the actual publication dates and identifiers only after confirmation.

## 2. Structured plan records

The machine-readable `yaml release` and `yaml milestone` blocks below allow automated status reporting to track progress against planned release goals.

### 2.1 Historical and planned releases

```yaml release
version: "1.2.0"
state: "released"
planned_date: "2026-02-17"
released_date: "2026-02-17"
tag: "v1.2.0"
goals:
  - "Initial Python PoW security simulation suite and February 2026 preprint (DOI 10.5281/zenodo.18675186)"
milestones: []
```

```yaml release
version: "1.3.0"
state: "released"
planned_date: "2026-12-07"
released_date: "2026-12-07"
tag: "v1.3.0"
goals:
  - "Complete Project Scaffolder 2.0.1 normalization on main, preserve SHA-256-verified v1.2.0 baseline under legacy/, publish coupled v2.0 mathematical specification and 171-parameter scenario schema contract, and deliver accepted M0 showcase and powsec-core schedule primitives"
milestones:
  - "M0"
```

```yaml release
version: "2.0.0"
state: "released"
planned_date: "2026-12-26"
released_date: "2026-12-16"
tag: "v2.0.0"
goals:
  - "Complete >=1,000-source scientific prior-art evaluation in literature/, provenance-pinned 2023-2026 empirical dataset corpus in data/, and coupled 100% Rust five-engine simulation suite with Sobol sensitivity analysis"
milestones:
  - "M1"
  - "M2"
```

```yaml release
version: "2.1.0"
state: "planned"
planned_date: "2027-01-16"
released_date: null
tag: null
goals:
  - "Complete reproducible February-vs.-December 2026 out-of-sample backtest, early-warning indicator validation, and independently reviewed follow-up paper for Zenodo deposit and separate arXiv submission"
milestones:
  - "M3"
  - "M4"
```

### 2.2 Milestone M0

```yaml milestone
id: "M0"
title: "Repository normalization, architecture, and requirements"
objective: "Migrate repository to main under Project Scaffolder 2.0.1, preserve v1.2.0 under legacy/, establish the Rust workspace skeleton, and specify the coupled v2.0 architecture and binding requirements."
exit_criterion: "check-fast.sh, check-full.sh, and online project-scaffolder check (including ENG-036 validation of baseline-bitcoin-2026.json and schema_fixtures) pass with zero errors; M0 peer-review records (review-20261206-01, review-20261206-02) are closed; independent architecture and mathematical/schema acceptance reviews approve; design authority accepts M0."
state: "released"
planned_start: "2026-12-06"
planned_completion: "2026-12-08"
completed: "2026-12-07"
target_release: "1.3.0"
milestone_branch: null
milestone_commit: "a918d7fa04c4992e9c1f6f33ec37598ba6c134e8"
requires_implementation: true
```

### 2.3 Milestone M1

```yaml milestone
id: "M1"
title: "Prior-art evaluation and dataset freeze (2023-2026)"
objective: "Conduct and record a comprehensive scientific and technical prior-art evaluation of at least 1,000 authoritative sources in literature/ (staging downloaded source artifacts locally outside version control for centralized archival), and collect, normalize, schema-validate, and SHA-256-pin the empirical 2023-2026 market, consensus epoch, public miner 10-Q/10-K, AI/HPC equity-beta, BIP-110 signaling, and ETF/treasury dataset corpus in data/."
exit_criterion: "At least 1,000 verified scientific and technical prior-art reference records in literature/ pass Scaffolder validation with structured domain and model relevance evaluations and locally staged downloads; all dataset tables in data/ validate against Draft 2020-12 JSON schemas with documented primary-source provenance, zero missing checksums, and independent data-audit approval."
state: "released"
planned_start: "2026-12-07"
planned_completion: "2026-12-12"
completed: "2026-12-13"
target_release: "2.0.0"
milestone_branch: null
milestone_commit: "4606463d4a386360f42d27e2a2c947a41cb7ad9f"
requires_implementation: true
```

### 2.4 Milestone M2

`M2` runs across a 14-day implementation window (`2026-12-12` to `2026-12-26`) structured into four explicit internal quality gates:

- **Gate `M2.1`:** Strict scenario loader, duplicate-key UTF-8 JSON parser (rejecting fractional floats on integer fields), `data/dataset-manifest.schema.json` + exact raw-file SHA-256 verification, exact pinned dataset table `schema_version` compatibility and Table 4 cross-record loader checks (unique dated `template_capability_evidence` within `cutoff_utc`, eligible-date joins on non-null `template_protocol` rows, `BIP-110` `signaling_share` vs. `signaling_blocks / window_blocks` consistency, and inherited chain invalidity across epochs after a failed `MUST_SIGNAL` window), checked per-mode Monte Carlo and Sobol evaluation budgets, canonical loader normalization unit test for tolerance-perturbed routing/nominal shares (`1 + 5e-7`), Poisson tail truncation bound check (`posterior_jump_tail_mass_tol`), RFC 6901 `sobol_dimensions[]` resolution and image validity, and all cross-field runtime unit tests (`SCENARIO-CONTRACT.md` §1–§2).
- **Gate `M2.2`:** Deterministic domain-separated `(path, stage, step)` `ChaCha20Rng` cryptographic keys ($K_{m,s,n}$) with fixed ordered draw schedules and Engines 1, 4, and 3, including deterministic error tests for `max_blocks_per_step` (`SimulationError::StepBlockBudgetExceeded`) and `max_step_rng_words` (`SimulationError::StepRngWordBudgetExceeded`), all-signaling tolerance-perturbed routing test ($S^{\text{sig}}_t \le 1.0$), intra-step multi-block soft-fork threshold cross-and-drop preserving absorbing lock-in, one-time disallowed-inscription purge at $\Lambda^{\text{sf}}: 0 \to 1$, and all-template SV2 + pool entity HHI bounds.
- **Gate `M2.3`:** Engines 2 and 5 with exact orchestrator cash, BTC inventory, and OTC buffer conservation, including mandatory edge-case verification for opposite jump-order `(-0.20, +0.20)` vs. `(+0.20, -0.20)` liquidation asymmetry under jump-time-segmented Brownian bridges, post-retarget expected-revenue dispatch across cutoff (including restart from $H_t = 0$), credit-ineligible zero-draw test ($C^{\text{pre}} < C^{\min}$ with $d^{\text{eq}} > \delta_{\text{refi}} \implies \Delta L = 0$, unchanged debt), zero-eligible-volume execution-price test ($Q^{\text{elig}} = 0 \implies P^{\text{exec}} = P^{\text{exo}}$), step-zero equity/loss updates without negative-step indexing, and execution-shortfall permanent insolvency.
- **Gate `M2.4`:** `powsec-cli`, parallel `rayon` runner with ascending path-index reductions, bijective RQMC Sobol sensitivity analyzer with approximate conditional outer-net $t_{R_{\text{valid}}-1}$ 95% confidence intervals across independent Owen-scramble replicates, deterministic mixed-null replicate test ($R_{\text{valid}} = 0, 1, \ge 2$), property tests, and `cargo-mutants` qualification.

```yaml milestone
id: "M2"
title: "Coupled Rust simulation engine and sensitivity suite"
objective: "Implement the five coupled PoW security engines, strict scenario loader, parallel ChaCha Monte Carlo runner, and bijective Sobol sensitivity analyzer in Rust (powsec-core and powsec-cli) across Gates M2.1-M2.4 with zero hard-coded constants."
exit_criterion: "Gates M2.1-M2.4, check-full.sh, property tests, and cargo-mutants qualification pass cleanly; independent architecture and numerical reviews approve; design authority approves v2.0.0 tag."
state: "released"
planned_start: "2026-12-12"
planned_completion: "2026-12-26"
completed: "2026-12-16"
target_release: "2.0.0"
milestone_branch: null
milestone_commit: "668909e2b453d2eae5eb422bac3cb59566eb7771"
requires_implementation: true
```

### 2.5 Milestone M3

`M3` executes across four sequential internal quality gates (`M3.1`–`M3.4`), strictly enforcing the `2026-02-17T23:59:59Z` ex-ante calibration boundary against the `2026-12-06T23:59:59Z` evaluation vintage (`CONCEPT.md` §§4.1–4.2):

- **Gate `M3.1`:** Conditioned Regime 2 Stage 0 adaptive conjugate Poisson-Gaussian jump-posterior driver in `powsec-core` (`ln B_bar_N - ln A_N(y_t) <= ln(eps / (1 - eps))` up to `max_posterior_jump_count`, deterministic `SimulationError::PosteriorJumpTruncationExceeded`, ordered `(eps_1, U_post, U_bridge)` draw schedule under `K_{m,0,n}`), strict pre-cutoff (`<= 2026-02-17T23:59:59Z`) scenario calibration config & schema validation, and immutable SHA-256-verified `legacy/python-v1/output/*.csv` `v1.2.0` reader.
- **Gate `M3.2`:** Head-to-head out-of-sample scoring engine implementing all 12 rows of `CONCEPT.md` Table 3 (calendar hindcasts `2026-02-18`–`2026-12-06` vs. `$5k`-binned stress curves and scenario matrices, exact `256`-bit `SetCompact`/`GetCompact` header replay and fixed `2016`-block `BIP-110` state machine on historical epochs, SEC/CFTC release-gated filing granularity without synthetic daily interpolation, RMSE, asymmetric pinball loss at `q in {0.05, 0.50, 0.95}`, empirical exceedance coverage, Spearman rank agreement, Newey-West HAC, and stationary block-bootstrap SEs).
- **Gate `M3.3`:** Matched-stream leave-one-out and pairwise ablation runner across Engines 1–5 (pathwise identical Stage 0 innovations and step-aligned common random numbers across Stages 1, 2, 4, and 5) plus operational early-warning indicator evaluation (hashprice breakeven compression, `2016`-block epoch dilation and attack-cost windows, and Spot ETF / CME basis / corporate-treasury `mNAV` cascade triggers).
- **Gate `M3.4`:** `powsec-cli backtest` command, deterministic JSON/CSV scorecards and vector SVG comparison figures, property and change-scoped/affected-test clean-tree `cargo-mutants` qualification (`configuration/mutation-policy.json`, `--changed-since v2.0.0` atop the `3,693/3,693` `v2.0.0` baseline; full `--workspace` sweeps reserved for major releases), `docs/showcase/M3.html`, and independent exact-revision architectural and mathematical/schema acceptance reviews.

Before closing `M3.4`, record the following evidence against the reviewed implementation revision:

1. Run the property tests and reproduce all `11` `powsec-cli backtest` artifacts plus `backtest-manifest.json` byte for byte from a fresh clone.
2. Report all `25` [mutation scopes](../configuration/mutation-policy.json), including empty catalogs, and account for caught and unviable mutants. Require zero missed mutants and zero timeouts.
3. Bind the draft `M3` showcase to the same revision and evidence. Obtain independent architecture and mathematical/schema reviews, including calibration metrics and point-in-time release gates.

Conditioned Regime 2 `M3` verification includes the conjugate Poisson-Gaussian conditional jump-posterior regression checks: (a) `baseline-bitcoin-2026.json` (`max_posterior_jump_count: 64`) with $\Delta t_h = 1$ and observed `-0.03` hourly AI return updating $\mathbb{P}[J_t \ge 1]$ from `0.0004565` to `0.94816` (certified at $N_t = 4$), plus exact truncated Poisson prior recovery at $\beta_{J,\text{AI}} = 0$; and (b) the rare-observation posterior-mode-above-16 test ($\lambda_J = 4$, $\Delta t_h = 1$, $\beta_{J,\text{AI}} = 1$, $\mu_J = -0.002$, $\sigma_J = 0$, $\sigma_F = 0.01$, $y_t = a_F\Delta t_{\text{yr}} - 0.034$, posterior mode $n = 17$), verifying that $N_{J,\max} = 16$ deterministically returns `SimulationError::PosteriorJumpTruncationExceeded` while $N_{J,\max} = 64$ adaptively expands to $N_t = 19$ with certified omitted conditional posterior mass $\le 1.40 \times 10^{-14} \le 10^{-12}$.

```yaml milestone
id: "M3"
title: "February-vs.-December 2026 ex-post backtest and early-warning indicators"
objective: "Execute reproducible out-of-sample scoring of frozen v1.2.0 predictions against realized Feb-Dec 2026 stress data and compare against v2.0.0 coupled simulations and early-warning indicators."
exit_criterion: "Complete every M3.4 check above, including fresh-clone reproduction, property and mutation qualification, revision-bound showcase, and independent architecture and mathematical/schema reviews of the implementation and calibration."
state: "in-progress"
planned_start: "2026-12-16"
planned_completion: "2027-01-04"
completed: null
target_release: "2.1.0"
milestone_branch: null
requires_implementation: true
```

### 2.6 Milestone M4

The [draft manuscript](../paper/paper.qmd), typeset PDF, and vector figures are available for parallel review while `M3` remains active. Draft completion does not close `M4` or establish publication. Check the manuscript against the reviewed backtest outputs and verify the tag URL and deposit date before publication.

```yaml milestone
id: "M4"
title: "Follow-up research paper, adversarial review, and Zenodo/arXiv release"
objective: "Write and typeset the standalone follow-up study in paper/ with complete mathematical specification, empirical backtest tables, and reproducible figures, and prepare the v2.1.0 archival release."
exit_criterion: "Manuscript compiles with no broken citations or figure discrepancies, passes independent scientific and technical review, and receives design-authority acceptance and explicit approval for Zenodo deposit and separate arXiv submission."
state: "planned"
planned_start: "2026-12-21"
planned_completion: "2027-01-16"
completed: null
target_release: "2.1.0"
milestone_branch: null
requires_implementation: false
```

### 2.7 Milestone M5

```yaml milestone
id: "M5"
title: "Technical community series and synthesis"
objective: "Prepare and publish a multi-part technical post series synthesizing the Feb-vs.-Dec 2026 empirical lessons, responses to community feedback, and open-source v2.1.0 artifacts."
exit_criterion: "All series installments pass factual/claim-entailment verification against the accepted v2.1.0 paper and receive design-authority publication approval."
state: "planned"
planned_start: "2027-01-16"
planned_completion: "2027-01-23"
completed: null
target_release: null
milestone_branch: null
requires_implementation: false
```
