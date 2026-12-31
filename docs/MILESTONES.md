---
title: "PoW Security Models milestones"
document_type: "operations-guide"
status: "current"
version: "0.18.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-31"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models milestones

This plan defines the evidence-gated delivery roadmap of PoW Security Models from `M0` through `M8`, progressing from repository normalization and architectural specification (`M0`), empirical `2023–2026` dataset freeze (`M1`), and the coupled `v2.0.0` Rust simulation engine (`M2`) to the February-vs.-December 2026 historical-replay backtest (`M3`), the standalone follow-up decision-model monograph, illustrated textbook, and pre-trade live-record freeze (`M4`, completing `v2.1.0`), exogenous macro-credit structural neural networks and prospective live evaluation (`M5`, targeting `v2.2.0`), standalone preprint archival deposit and submission (`M6`), and a two-part public technical community report series (`M7` and `M8`). All post-`v2.1.0` planning (`M5` through `M8` and `v2.2.0`) is provisional and may be adjusted or extended with additional milestones by the design authority as new empirical findings and prospective live data arrive. [PROJECT-STATUS](PROJECT-STATUS.md) tracks live execution state.

## 1. Milestone overview

The dependency flow below illustrates how the `v1.2.0` legacy baseline and `M0` specification unlock the `v2.0.0` Rust engine, the `v2.1.0` empirical backtest, decision-model monograph, and frozen live records, the `v2.2.0` exogenous macro-network and prospective evaluation cycle, standalone preprint publication, and public synthesis series.

```mermaid
flowchart LR
  M0["M0 Normalization & Concept"] --> M1["M1 2023-2026 Dataset Freeze"]
  M1 --> M2["M2 Coupled Rust Engine (v2.0.0)"]
  M2 --> M3["M3 Feb-vs-Dec 2026 Backtest"]
  M3 --> M4["M4 Study, Textbook & Live Freeze (v2.1.0)"]
  M4 --> M5["M5 Macro Networks & Live Eval (v2.2.0)"]
  M5 --> M6["M6 Preprint Deposit & Submission"]
  M6 --> M7["M7 Community Report Series I"]
  M7 --> M8["M8 Community Report Series II"]
```

Table 1 lists every milestone in delivery order with its synchronized status, deliverable, and exit gate.

**Table 1.** Milestones and their status. `Milestone and status` names the identifier and title with the status synchronized with [PROJECT-STATUS](PROJECT-STATUS.md), `Objective and exit criterion` states the deliverable and when it counts as complete, and `Release` names the target release tag.

| Milestone and status | Objective and exit criterion | Release |
|---|---|---|
| M0 Repository normalization, architecture, and requirements *(released 2026-12-07)* | Migrate to `main`, adopt Scaffolder `2.0.1`, freeze `v1.2.0` in `legacy/`, init `powsec-core`, pass `check-fast.sh`/`check-full.sh` and `ENG-036` `schema_fixtures`, close `M0` reviews, and obtain acceptance + `M0` release `v1.3.0` | `v1.3.0` |
| M1 Prior-art evaluation and dataset freeze (`2023–2026`) *(released 2026-12-16)* | Evaluate `>= 1,000` prior-art sources in `literature/` (gitignored downloads) and SHA-256-pin `2023–2026` BTC, miner 10-Q/10-K, AI-beta, `BIP-110`, and ETF/treasury snapshots in `data/` | `v2.0.0` |
| M2 Coupled Rust simulation engine and sensitivity suite *(released 2026-12-16)* | Implement five coupled engines in `powsec-core` + `powsec-cli` via 14-day Gates `M2.1`–`M2.4` (strict loader, `(path, stage)` RNG, cash/BTC/OTC conservation, bijective Sobol, property/mutation tests) and release `v2.0.0` | `v2.0.0` |
| M3 February-vs.-December 2026 ex-post backtest and early-warning indicators *(released 2026-12-25)* | Score frozen `v1.2.0` predictions against Feb–Dec 2026 `r2` data, simple rules, and `v2.0.0` coupled hindcasts; validate operational early-warning indicators | `v2.1.0` |
| M4 Follow-up decision-model study, textbook synthesis, and live-record freeze *(released 2026-12-25)* | Deliver the reviewed [paper](../paper/README.md) and textbook, publish twelve [research](../research/README.md) rounds, and freeze eleven [forecasts](../forecasts/README.md) plus thirteen [strategy-live](../research/strategy-live/README.md) models | `v2.1.0` |
| M5 Exogenous macro-credit structural networks and prospective live evaluation *(released 2026-12-31)* | Provisional `v2.2.0` cycle: feed yield-curve, credit-spread, valuation, and liquidity signals into self-modifying networks on fresh splits, test simulation repairs, and audit live runs | `v2.2.0` |
| M6 Standalone preprint archival deposit and submission *(accepted 2026-12-31)* | In a clean clone of `v2.2.0`, verify cited folders and the deposit PDF, run all reproduction commands, `check-full.sh` and `release_seal_gate.rs`, then publish the study as a Zenodo preprint | Post-`v2.2.0` |
| M7 Technical community report series I: simulation post-mortem and forecast limits *(current since 2026-12-31)* | Provisional report series I: explain why the coupled collapse forecast lost `10/11` simple-rule checks, short-horizon risk/fee skill, and crypto survivorship/calendar bias | Post-`M6` |
| M8 Technical community report series II: structural neural networks and live scorecard *(planned)* | Provisional report series II: present self-rebuilding networks across a century of shares and macro signals, textbook takeaways, and interim live scorecards | Post-`M7` |

Independent peer reviews must close without blockers before the design authority decides milestone acceptance. Acceptance does not authorize a release tag. Tagging `v2.1.0` or `v2.2.0` requires a separate design-authority decision (`VCS-011`). External preprint publication was handled separately in `M6`: the design authority published the preprint as a new Zenodo record with its own DOI on December 31, 2026 and decided that no arXiv submission follows. All milestones from `M5` onward remain provisional and subject to reprioritization or expansion with further milestones as empirical evidence accumulates.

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
state: "released"
planned_date: "2026-12-27"
released_date: "2026-12-25"
tag: "v2.1.0"
goals:
  - "Complete reproducible February-vs.-December 2026 historical-replay backtest (r2 vintage) and simple-benchmark audit, twelve empirical forecast and trading-strategy research rounds (including negative findings on delisted coins and structural neural networks over a century of shares), the standalone 114-page monograph and illustrated textbook, and the pre-trade cryptographic freeze of eleven daily forecasts and thirteen paper-trading strategies"
milestones:
  - "M3"
  - "M4"
```

```yaml release
version: "2.2.0"
state: "released"
planned_date: "2027-02-15"
released_date: "2026-12-31"
tag: "v2.2.0"
goals:
  - "Provisional next research release: test exogenous macro, yield-curve, credit-spread, earnings-yield, and liquidity signals in self-rebuilding plastic and evolutionary neural architectures on fresh splits, evaluate coupled simulation inflow and miner-cost realism, extend the non-specialist textbook, and audit initial prospective live forecast and paper-trading runs"
milestones:
  - "M5"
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
- **Gate `M3.2`:** Head-to-head historical-replay scoring engine implementing all 12 rows of `CONCEPT.md` Table 3 (calendar hindcasts `2026-02-18`–`2026-12-06` vs. `$5k`-binned stress curves and scenario matrices, exact `256`-bit `SetCompact`/`GetCompact` header replay and fixed `2016`-block `BIP-110` state machine on historical epochs, SEC/CFTC release-gated filing granularity without synthetic daily interpolation, RMSE, asymmetric pinball loss at `q in {0.05, 0.50, 0.95}`, empirical exceedance coverage, Spearman rank agreement, Newey-West HAC, and stationary block-bootstrap SEs).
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
objective: "Execute reproducible historical-replay scoring of frozen v1.2.0 predictions against realized Feb-Dec 2026 stress data and compare against v2.0.0 coupled simulations and early-warning indicators."
exit_criterion: "Complete every M3.4 check above, including fresh-clone reproduction, property and mutation qualification, revision-bound showcase, and independent architecture and mathematical/schema reviews of the implementation and calibration."
state: "released"
planned_start: "2026-12-16"
planned_completion: "2026-12-27"
completed: "2026-12-25"
target_release: "2.1.0"
milestone_branch: null
milestone_commit: "2071fa255fde02072ea629f71e33d463006f8831"
requires_implementation: true
```

### 2.6 Milestone M4

The [follow-up monograph](../paper/paper.qmd), typeset `114`-page PDF, `57` study plates plus `4` backtest figures, illustrated `15`-section textbook (`A.1`–`A.15`), `146`-term glossary, `146`-entry subject index (`680` index marks), twelve reproducible [research](../research/README.md) rounds (`275` executable scripts, `624` provenance-verified files), eleven daily [forecasts](../forecasts/README.md), and thirteen frozen [strategy-live](../research/strategy-live/README.md) models (including the December 24, 2026 pre-trade receipt for all thirteen models) were accepted alongside `M3` for release `v2.1.0` on December 25, 2026 ahead of the December 28, 2026 first paper trade; external preprint archival deposit remains scheduled separately in `M6`.

```yaml milestone
id: "M4"
title: "Follow-up decision-model study, textbook synthesis, and live-record freeze"
objective: "Write and typeset the standalone follow-up study and illustrated non-specialist textbook in paper/, publish all twelve forecast and strategy research rounds including negative results in research/, and freeze the eleven daily forecasts and thirteen paper-trading strategies ahead of the December 28, 2026 prospective start."
exit_criterion: "Manuscript compiles cleanly with zero unresolved references or figure discrepancies, all 624 research provenance entries and 275 programs verify, the December 24 pre-trade live decision receipt for all thirteen strategies is committed, independent architectural and mathematical/statistical exact-revision reviews approve, and the design authority accepts M4 for release v2.1.0."
state: "released"
planned_start: "2026-12-21"
planned_completion: "2026-12-27"
completed: "2026-12-25"
target_release: "2.1.0"
milestone_branch: null
milestone_commit: "2071fa255fde02072ea629f71e33d463006f8831"
requires_implementation: false
```

### 2.7 Milestone M5

`M5` opens the provisional `v2.2.0` research and evaluation cycle immediately after the `v2.1.0` pre-trade freeze. Because the `1990–2026` equity price-only test window was consumed in Round 12, further structural-network experiments require genuinely exogenous inputs and fresh out-of-sample discipline:

- **Exogenous macro, rates, and credit signals for self-modifying networks:** Supply long-horizon series outside equity and coin prices—Treasury yield-curve slope and inversions, corporate credit spreads, equity earnings yields, real interest rates, dollar funding liquidity, and cross-asset volatility—to the plastic, pruning, growing, reservoir, and neuro-evolutionary network architectures (`PLASTIC`, `EVOLUTION`, pruning/growing perceptrons) under temporal validation/test splits planned before the run and survivorship-free asset universes.
- **Prospective live-record evaluation:** Score the automated daily [forecasts](../forecasts/README.md) and the thirteen frozen `$100,000` [strategy-live](../research/strategy-live/README.md) models trading prospectively from December 28, 2026 against realized market closes, transaction costs, and data-source revisions without retrospective retuning.
- **Coupled simulation realism and textbook extension:** Test two structural repairs isolated by the `M3` post-mortem—bidirectional Spot ETF net inflows alongside outflows, and heterogeneous miner power-curtailment and cost distributions—against simple rules on fresh dates, and extend the illustrated textbook, failure catalog, and glossary for non-specialist readers.

Scope and milestone decomposition from `M5` onward remain provisional; the design authority may split or insert additional research milestones before `v2.2.0` or before preprint deposit as findings warrant. During pre-release `2.2.0-alpha.1` development, `programs/rust/powsec-cli/tests/release_seal_gate.rs` enforces version and keyword parity between `paper/paper.qmd` and `paper/.zenodo.json` while verifying all cited repository paths against the active checkout without minting `v2.2.0` prematurely; tagging `v2.2.0` remains gated on `M5` acceptance once the `-alpha` pre-release suffix is removed.

**Release checklist for `2.2.0`.** Rehearse in a disposable clone with full history, tags and the `main` branch. For the release comparison on `aarch64-apple-darwin`, put the pinned Rust `1.100.1` toolchain first on `PATH`: run `export PATH="$(dirname "$(rustup which --toolchain 1.100.1 rustc)"):$PATH"` and verify `rustc --version` and `cargo --version` before building. Follow these steps from the repository root unless noted:

1. Set `workspace.package.version` in `programs/rust/Cargo.toml` to `2.2.0`. In `programs/rust`, run `cargo build --release -p powsec-cli` and check that both workspace packages in `Cargo.lock` changed to `2.2.0` without dependency changes. Check `configuration/mutation-policy.json`: `previous_release_tag` stays `v2.1.0` and `target_release_tag` is `v2.2.0`.
2. Set `paper/.zenodo.json` version to `2.2.0`, keep `isSupplementedBy` at `v2.2.0`, and match the manuscript keywords. Update the active version in `paper/README.md`, the root `README.md` (including both `2.2.0` and `v2.2.0` in the paper row), `VISION.html`, and `docs/PROJECT-STATUS.md` (using concise ``**Current** (`2.2.0` RC)`` in Table 1 so the row stays within `DOC-021`). State that the paper describes a release candidate as of its edition date, not an already published tag. Do not globally replace the prerelease string. Set the same `YYYY-MM-DD` in exactly four source locations: the `date` frontmatter field in `paper/paper.qmd`, `publication_date` in `paper/.zenodo.json`, the date after `dated` in the `Current edition` paragraph of `docs/PROJECT-STATUS.md`, and the date immediately before the page count of `paper.pdf` in the edition sentence of `paper/README.md`.
3. Run `programs/rust/target/release/powsec-cli backtest --backtest-policy configuration/backtest-policy.json --output-dir scratch/backtest-release` into a fresh directory. Compare the three JSON `report_sha256` values and `shasum -a 256 scratch/backtest-release/backtest-manifest.json` with the `2.2.0` reference in `programs/rust/powsec-cli/tests/release_seal_gate.rs`. Rerun the same command with `--output-dir scratch/backtest-repeat` in a second fresh directory. Compare the three report seals and manifest digest across runs and use `cmp` on each corresponding `fig[234]-*.svg` pair. Investigate any discrepancy before continuing.
4. Use the deterministic SVGs rendered by the backtest, not a manual redraw. Copy `scratch/backtest-release/fig[234]-*.svg` to `paper/figures/`. There, run `for src in fig[234]-*.svg; do rsvg-convert -f pdf -o "${src%.svg}.pdf" "$src"; done` and `shasum -a 256 fig[234]-*.svg`. Record the SVG digests, producing version and new footer seals in `paper/figures/README.md`. Preserve the seal-free `fig1`, the frozen `inputs` receipt, and the historical origin of the CSV files.
5. Update the active backtest version, scorecard, attribution and early-warning seals and manifest digest (first 12 hex digits) in `paper/README.md` and in both the prose and Backtest row of `paper/paper.qmd`. Check the figure and table captions against the regenerated reports and SVG footers for the release version, values, and seals. Preserve the `v2.1.0` baseline and keep the stored Round 14, Round 20 and `research/checks` rows at `2.2.0-alpha.1`.
6. In `paper/`, run `PATH="/Library/TeX/texbin:$PATH" quarto render paper.qmd` to rebuild both `paper.pdf` and `paper.tex`. Check seals, page and index counts and public descriptions. Add an entry with the edition date to `paper/CHANGELOG.md` (newest first, with `paper/paper.pdf` in `scope`), `programs/rust/CHANGELOG.md` and the changelog of every other directory with a changed file. Remove the completed reviews and action plans with `git rm reviews/review-[0-9]*.md`, delete their rows in Table 1 of `reviews/README.md`, and turn the links to them in `docs/PROJECT-STATUS.md` and `docs/CHANGELOG.md` into code spans. Commit the sources and generated files together.
7. On the clean `2.2.0` commit, run `programs/shell/check-full.sh` **before** tagging. The gate checks cited paths in both `HEAD` and the checkout while `refs/tags/v2.2.0` is absent. Only after the full lane passes and the design authority approves the release, create the annotated `v2.2.0` tag on that same commit and rerun `cargo test -p powsec-cli --test release_seal_gate` from `programs/rust` to verify the annotation, tagged workspace version and cited paths. Before the tag, the gate prints `SKIPPED release tag annotation and tagged version`; the rerun must not print it. Never tag a rehearsal.

The hosted workflow is not a substitute for step 7. Off the reference target, the fresh seal, manifest and SVG comparisons and false-attribution probe are skipped. The hosted runner skips the local XeLaTeX check and, if Poppler tools are missing, the PDF text, page-count cross-checks, glossary index and release PDF seal checks. The release PDF seal check applies only to versions without a prerelease suffix. The clean-clone tests in `M6` remain separate: under `D-08` of `review-20261227-01-action-plan`, the three tag-dependent criteria of `AP-10` belong to `M6`, not to pre-tag acceptance.

```yaml milestone
id: "M5"
title: "Exogenous macro-credit structural networks and prospective live evaluation"
objective: "Test whether long-horizon exogenous macro, yield-curve, credit-spread, and valuation signals give self-rebuilding plastic and evolutionary neural networks statistically established warning skill beyond price swings, evaluate coupled simulation inflow/cost repairs, extend the textbook, and audit prospective live forecast and paper-trading runs for release v2.2.0."
exit_criterion: "All planned exogenous-signal network studies, independent second-program recalculations, prospective live-record audits, textbook updates, and revision-bound showcase pass check-full.sh, pre-tag release_seal_gate.rs checkout and HEAD path checks, independent peer review, and design-authority acceptance for v2.2.0."
state: "released"
planned_start: "2026-12-25"
planned_completion: "2027-02-15"
completed: "2026-12-31"
target_release: "2.2.0"
milestone_branch: null
milestone_commit: "9711c2a7a7263387f2c4c9b06248c9273ade3590"
requires_implementation: true
```

### 2.8 Milestone M6

`M6` governs external archival preprint publication (provisional timing following `M5` / `v2.2.0`, or earlier if redirected by the design authority). The pre-tag `check-full.sh` result on the clean `2.2.0` commit is not deposit clearance. Before deposit, verify the following three deferred `AP-10` criteria (`D-08`) in a clean clone of the approved annotated tag `v2.2.0`:

1. Confirm that the `isSupplementedBy` tag named in `paper/.zenodo.json` is `v2.2.0`, contains every folder and file cited in `paper/paper.qmd`, and contains the exact `paper/paper.pdf` to be deposited. Compare the PDF byte for byte with the deposit copy.
2. Run every listed reproduction command from the clean clone, using the documented inputs and environments. Check that each succeeds and yields its stated result.
3. Run `programs/shell/check-full.sh` from the repository root and `cargo test -p powsec-cli --test release_seal_gate` from `programs/rust` on the tagged commit. Both must pass. The latter runs `release_seal_gate.rs` to check version and keyword parity and all cited paths against both checkout and tag.

Clone the repository with its default branch and then run `git checkout v2.2.0`; `git clone --branch v2.2.0` creates no local `main` branch, and the repository check then fails with `VCS-023`.

Record the tagged commit and results before requesting publication approval; [PROJECT-STATUS](PROJECT-STATUS.md) §1.2 holds the results of December 31, 2026. Record confirmed external identifiers only after minting. The Zenodo preprint was published on December 31, 2026 as [`10.5281/zenodo.25836458`](https://doi.org/10.5281/zenodo.25836458); On the same day, the design authority decided that this preprint is sufficient, as for the February study, dropped the planned arXiv submission from the scope and accepted `M6` ([M6 showcase](showcase/M6.html)).

```yaml milestone
id: "M6"
title: "Standalone preprint archival deposit and submission"
objective: "Prepare the sterile archival LaTeX/PDF package and deposit metadata of the accepted follow-up monograph (incorporating approved v2.1.0 and v2.2.0 findings), and mint a new standalone Zenodo preprint record and DOI continuing 10.5281/zenodo.18675186."
exit_criterion: "Sterile source archive compiles cleanly under standalone XeLaTeX with zero discrepancies against reviewed artifacts, a clean clone of the v2.2.0 tag named in paper/.zenodo.json contains every cited folder and file and the exact deposited paper/paper.pdf, all listed reproduction commands succeed in that clone, check-full.sh and release_seal_gate.rs pass on the tagged commit with non-prerelease version and keyword parity, design authority grants explicit deposit approval, and the confirmed Zenodo DOI is recorded."
state: "accepted"
planned_start: "2026-12-31"
planned_completion: "2027-02-28"
completed: "2026-12-31"
target_release: null
milestone_branch: null
milestone_commit: "48d39ad62578e9572866bf74a543e6d19fc1ca07"
requires_implementation: false
```

### 2.9 Milestone M7

`M7` and `M8` structure the provisional public technical community report series into two thematic waves (additional installments or milestones may follow as prospective live evidence grows). On December 31, 2026, the design authority approved one report per day from that day on: the simulation post-mortem and the forecast limits in `M7`, then the neural networks and the live scorecard in `M8`. Each report is checked claim by claim against the released study before it appears.

```yaml milestone
id: "M7"
title: "Technical community report series I: simulation post-mortem and forecast limits"
objective: "Prepare and publish the first multi-part technical community report series explaining why the coupled February 2026 collapse simulation lost ten of eleven simple-rule comparisons, which short-horizon Bitcoin risk and fee forecasts held up, and how survivorship bias across 483 coins and four-year calendar hindsight erase apparent trading fortunes."
exit_criterion: "Every installment passes factual and numerical claim-entailment verification against the accepted monograph and repository artifacts and receives design-authority publication approval."
state: "in-progress"
planned_start: "2026-12-31"
planned_completion: "2027-01-01"
completed: null
target_release: null
milestone_branch: null
requires_implementation: false
```

### 2.10 Milestone M8

```yaml milestone
id: "M8"
title: "Technical community report series II: structural neural networks and live scorecard"
objective: "Prepare and publish the follow-up multi-part technical community report series covering self-modifying plastic and evolutionary neural networks across a century of shares and exogenous macro-credit signals, non-specialist textbook takeaways, and transparent prospective live scorecards of the frozen forecasts and paper-trading strategies."
exit_criterion: "Every installment passes factual and numerical claim-entailment verification against the accepted monograph and live logs and receives design-authority publication approval."
state: "planned"
planned_start: "2027-01-02"
planned_completion: "2027-01-03"
completed: null
target_release: null
milestone_branch: null
requires_implementation: false
```
