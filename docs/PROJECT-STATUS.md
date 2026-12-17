---
title: "PoW Security Models project status"
document_type: "operations-guide"
status: "current"
version: "0.66.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-17"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models project status

This document shows at a glance where PoW Security Models stands: the latest release, the current milestone, the open review cycle, the status of every milestone from `M0` through `M5`, and the dependency-ordered next steps; [MILESTONES](MILESTONES.md) owns the delivery plan.

## 1. Current baseline

Subsections 1.1 to 1.4 keep apart the latest release, the current milestone, the open review cycle, and the status of every milestone.

### 1.1 Latest release

The latest tagged release is `v2.0.0` (December 16, 2026), bundling Milestone `M1` (*Prior-art evaluation and dataset freeze `2023–2026`*, accepted December 13, 2026 at reviewed revision [`4606463`](https://github.com/IngoGiebel/powsec-models/commit/4606463d4a386360f42d27e2a2c947a41cb7ad9f); [acceptance.json](showcase/acceptance.json), accepted [M1 showcase](showcase/M1.html)) and Milestone `M2` (*Coupled Rust simulation engine and sensitivity suite*, accepted December 16, 2026 at reviewed revision [`668909e`](https://github.com/IngoGiebel/powsec-models/commit/668909e2b453d2eae5eb422bac3cb59566eb7771); [acceptance.json](showcase/acceptance.json), accepted [M2 showcase](showcase/M2.html)) atop the `v1.3.0` (`M0`, December 7, 2026, accepted [M0 showcase](showcase/M0.html)) foundation:

- **Scientific prior-art corpus and point-in-time `2023–2026` empirical freeze (`M1`):** Freezes `1,161` PRISMA-2020-evaluated domain prior-art sources in [literature](../literature/README.md) (`0.4.0`, `1,187` active records across `P01`–`P10`, [PRIOR-ART-EVALUATION](../concept/PRIOR-ART-EVALUATION.md) `0.6.0`) and `12` point-in-time `2023–2026` empirical calibration and evaluation snapshots across `6` Draft 2020-12 schemas, `21` `ENG-036` data fixtures, and `2` SHA-256 manifests ([ex-ante](../data/empirical-v1-cutoff-20260217-manifest.json) at `2026-02-17T23:59:59Z` and [evaluation](../data/empirical-m3-eval-20261206-manifest.json) at `2026-12-06T23:59:59Z`) in [data](../data/README.md) (`0.8.0`), alongside the SHA-256-preserved February 17, 2026 `v1.2.0` (`dc836b1`, `DOI: 10.5281/zenodo.18675186`) baseline under [legacy](../legacy/README.md).
- **Coupled safe-Rust simulation workspace and bijective RQMC Sobol suite (`M2`, `powsec-core` and `powsec-cli` `2.0.0`):** Implements the complete single-writer six-stage coupled pipeline specified in [CONCEPT](../concept/CONCEPT.md) (`0.6.5`), [SCENARIO-CONTRACT](../concept/SCENARIO-CONTRACT.md) (`0.5.3`, `171` parameters), [scenario.schema.json](../configuration/scenario.schema.json) (`0.5.0`), and [cli-runtime-policy.json](../configuration/cli-runtime-policy.json) (`53` `ENG-036` polarity fixtures across `9` schemas) with `unsafe_code = "forbid"`, zero hard-coded domain tuning constants (`PSM-REQ-002`), domain-separated `(path, stage, step)` `ChaCha20Rng` keys, pure-Rust `libm` (`0.2.16`) IEEE-754 arithmetic, `11` step-level BTC/OTC/USD conservation identities, parallel `rayon` Monte Carlo runner, 64-dimension bijective RQMC Owen-scrambled Sobol sensitivity analyzer with outward-rounded interval branch-and-bound routing and binary64 strict-increment certification, uncapped `4,320`-step baseline verification (`simulate` `43.2M` steps with `724/10,000` [`7.24%`] corporate-equity wipeouts; `sobol` `283.1M` steps with `8/8` valid replicates and `6,184/65,536` [`9.436%`] wipeouts), `229/229` passing tests (`97.51%` line coverage across `19,822` lines, `94.74%` function coverage), and `100%` clean-tree `18/18`-module `cargo-mutants` qualification (`3,693/3,693` unique column-span-bound mutants: `3,542` caught, `151` unviable, `0` missed, `0` timeouts).

### 1.2 Current milestone

The current milestone is `M3` (*February-vs.-December 2026 ex-post backtest and early-warning indicators*), activated on December 16, 2026 immediately upon `M2` acceptance and `v2.0.0` release approval and targeting release `v2.1.0`. Execution proceeds across the four sequential internal gates defined in [MILESTONES](MILESTONES.md):

- **Gate `M3.1` (delivered):** Completes the three foundational `M3` pre-cutoff and Regime 2 primitives in `powsec-core` (`256/256` workspace tests passing at `97.72%` line coverage across `22,127` lines and `95.35%` function coverage):
  1. *Regime 2 Stage 0 adaptive conjugate Poisson-Gaussian conditional jump-posterior driver* (`powsec-core::stage0`: `ConditionedJumpPosterior`, `evaluate_conditioned_jump_posterior`, `advance_stage0_conditioned_step`, and `advance_stage0_conditioned_step_with_posterior`, `CONCEPT.md` §4.1; log-space geometric upper-tail certification $\mathbb{P}[J_t > N_t \mid y_t] \le \varepsilon_{\text{jump,tail}}$ up to `max_posterior_jump_count`, deterministic `SimulationError::PosteriorJumpTruncationExceeded`, ordered $(\epsilon_{1,t}, U^{\text{post}}_t, U^{\text{bridge}}_t)$ stream draws under $K_{m,0,n}$, exact exchangeable Gaussian jump-mark splitting, both normative truncation benchmarks, and `16,384`-path Bayesian tower-property checks in [m31_conditioned_stage0.rs](../programs/rust/powsec-core/tests/m31_conditioned_stage0.rs)).
  2. *Immutable SHA-256-verified `v1.2.0` legacy CSV reader* (`powsec-core::legacy_v1`: `load_verified_legacy_v1_baseline`, `verify_provenance_table1_files`, and `parse_provenance_table1_pins`, cross-authenticating [PROVENANCE](../legacy/PROVENANCE.md) Table 1 against the five immutable February 17, 2026 `v1.2.0` `DOI: 10.5281/zenodo.18675186` CSV digests before RFC 4180 parsing, symlink rejection, and 36-month institutional exit ledger conservation, at `100.00%` function and `99.71%` line coverage).
  3. *Strict pre-cutoff (`<= 2026-02-17T23:59:59Z`) ex-ante calibration configuration and guard* ([ex-ante-bitcoin-20260217.json](../configuration/ex-ante-bitcoin-20260217.json) over the `292.0`-day `2026-02-18`–`2026-12-06` evaluation horizon, registered in `project-manifest.json` `schema_fixtures` (`54` total polarity fixtures across `9` schemas), [SCENARIO-CONTRACT](../concept/SCENARIO-CONTRACT.md) `0.5.4`, and `powsec-core::scenario::{verify_ex_ante_calibration_scenario, load_verified_ex_ante_scenario_file}` rejecting synthetic, incomplete, or post-cutoff `2026-12-06T23:59:59Z` evaluation manifests, verified in [m31_legacy_and_calibration.rs](../programs/rust/powsec-core/tests/m31_legacy_and_calibration.rs)).
- **Gate `M3.2` (in progress — consensus replay and paired scoring primitives delivered; Table 3 integration pending):**
  1. *Exact `256`-bit `pow.cpp` consensus header replay, independent `BIP-54`/`BIP-94` timewarp diagnostics, and height-aligned `BIP-110` (`NO_TIMEOUT`) state-machine evaluator* (`powsec-core::consensus`, `PRIOR-ART-EVALUATION.md` §4 Guardrails 1 and 2, `CONCEPT.md` §4.2, [m32_consensus_replay.rs](../programs/rust/powsec-core/tests/m32_consensus_replay.rs); `284/284` workspace tests passing at `97.78%` line coverage across `23,451` lines and `95.75%` function coverage, with `consensus.rs` at `100.00%` function [`102/102`] and `98.72%` line [`1,307/1,324`] coverage): implements fixed-width `Uint256` `SetCompact`/`GetCompact` target arithmetic, `src/pow.cpp` `CalculateNextWorkRequired` (`2015`-interval span, `[T/4, 4T]` clamps, `powLimit`), `PermittedDifficultyTransition`, `CheckProofOfWork`, shift-scaled binary64 `GetDifficulty`, independent `BIP-54` (`T_N >= T_{N-1} - 7200 s` and `T_last >= T_first`) and `BIP-94` (`600 s` boundary grace without Testnet4 difficulty-reset rules) diagnostics, and the modified-`BIP-9` `BIP-110` `DEFINED -> STARTED -> MUST_SIGNAL -> LOCKED_IN -> ACTIVE -> EXPIRED` evaluator (`0xE0000000 == 0x20000000` bit-`4` mask disambiguating `BIP-320` ASICBoost rolling bits). Empirically replays `83/83` retargets, `251` PoW boundary hashes, and `4/4` `BIP-110` windows (`STARTED`, valid) on the `2026-02-17` ex-ante cutoff manifest and `104/104` retargets, `314` PoW boundary hashes, and `19/19` `BIP-110` windows (`LOCKED_IN`, `mainnet_chain_valid_under_bip110 = false` after `0/2016` signaling in mandatory epoch `477`) on the `2026-12-06` evaluation manifest (`max_difficulty_rel_err < 10^{-15}`, `max_nbits_quantization_rel_err` in `(7\times 10^{-6}, 8\times 10^{-6})`, `0` timewarp violations).
  2. *Head-to-head out-of-sample `CONCEPT.md` Table 3 scoring engine (in progress):* [`powsec_core::scoring`](../programs/rust/powsec-core/src/scoring.rs) computes point RMSE, mean asymmetric pinball loss at $q \in \{0.05, 0.50, 0.95\}$, and strict empirical exceedance on already paired forecasts. It rejects empty, nonfinite, and crossed-quantile input rather than silently dropping observations. Dated joins (`2026-02-18`–`2026-12-06`), SEC/CFTC filing or release-granularity evaluation, `$5k`-binned stress curves and scenario comparisons, Spearman rank agreement, Newey-West HAC, and stationary block-bootstrap standard errors are not yet implemented.
- **Gate `M3.3` (planned):** Matched-stream leave-one-out and pairwise ablation runner across Engines 1–5 (pathwise identical Stage 0 innovations and step-aligned common random numbers across Stages 1, 2, 4, and 5) plus operational early-warning indicator validation (hashprice breakeven compression, `2016`-block epoch dilation and attack-cost windows, and Spot ETF / CME basis / corporate-treasury `mNAV` cascade triggers).
- **Gate `M3.4` (planned):** `powsec-cli backtest` subcommand, deterministic JSON/CSV scorecards and vector SVG comparison plots, property and clean-tree `cargo-mutants` qualification across all new and modified Rust modules, draft `M3` [showcase](showcase/README.md), and independent exact-revision architectural and mathematical/schema acceptance reviews.

### 1.3 Open review cycle

No repository review record is open in [reviews](../reviews/README.md) (`M0` peer-review records were retired before `v1.3.0` per `DOC-036`). Both independent exact-revision architectural and mathematical/schema third delta reviews of `M2` approved reviewed implementation [`668909e`](https://github.com/IngoGiebel/powsec-models/commit/668909e2b453d2eae5eb422bac3cb59566eb7771) and showcase bundle [`f10ff00`](https://github.com/IngoGiebel/powsec-models/commit/f10ff00aa16c6f2363c09e574be905e3df1c4592) on December 16, 2026 with zero open `P0`, `P1`, `P2`, or `P3` findings, and design-authority acceptance closed `M2` and authorized `v2.0.0` on the same day. Independent architectural and numerical/statistical backtest reviews will open upon completion of Gate `M3.4`.

### 1.4 Milestone status

Table 1 gives the status of every milestone of [MILESTONES](MILESTONES.md).

**Table 1.** Milestone status. `Milestone` names the milestone, `Status and release` states its state, date, and release target, and `Delivered or planned scope` summarizes the result.

| Milestone | Status and release | Delivered or planned scope |
|---|---|---|
| M0 Repository normalization, architecture, and requirements | Released 2026-12-07 (`v1.3.0`) | `trunk` -> `main`, Scaffolder `2.0.1`, `legacy/` `v1.2.0`, `powsec-core` (`14/14` tests), `CONCEPT` `0.6.1` at release, `SCENARIO-CONTRACT` `0.5.1`, schema `0.5.0` + `11` fixtures, `VISION.html`, accepted [M0 showcase](showcase/M0.html) |
| M1 Prior-art evaluation and dataset freeze (`2023–2026`) | Released 2026-12-16 (`v2.0.0`) | `1,161` prior-art records (`literature/` `0.4.0`), `12` point-in-time snapshots + `2` SHA-256 manifests (`data/` `0.8.0` at [`4606463`](https://github.com/IngoGiebel/powsec-models/commit/4606463d4a386360f42d27e2a2c947a41cb7ad9f)), and accepted [M1 showcase](showcase/M1.html) |
| M2 Coupled Rust simulation engine and sensitivity suite | Released 2026-12-16 (`v2.0.0`) | Gates `M2.1`–`M2.4` at [`668909e`](https://github.com/IngoGiebel/powsec-models/commit/668909e2b453d2eae5eb422bac3cb59566eb7771) (`powsec-core` & `powsec-cli` `2.0.0`, `229` tests, `97.51%` cov, `3,693/3,693` clean-tree mutants), and accepted [M2 showcase](showcase/M2.html) |
| M3 February-vs.-December 2026 ex-post backtest and early-warning indicators | **Current** since 2026-12-16 (target `v2.1.0`) | Gate `M3.1` complete; Gate `M3.2` consensus replay and paired loss primitives delivered; Table 3 integration & `M3.3`–`M3.4` pending |
| M4 Follow-up research paper, adversarial review, and Zenodo/arXiv release | Planned (target `v2.1.0`) | Standalone follow-up manuscript and vector figures in `paper/`, adversarial scientific review, and new Zenodo/arXiv DOI |
| M5 Technical community series and synthesis | Planned (post-`v2.1.0`) | Multi-part technical post series addressing February 2026 community feedback and presenting the `v2.1.0` backtest and Rust suite |

## 2. Next steps

The immediate priorities follow in dependency order:

1. Extend `M3` Gate `M3.2` with dependence-aware inference for paired calendar losses (Newey-West HAC and stationary block-bootstrap standard errors); then integrate the 12 Table 3 comparisons with release-gated alignment, exact legacy curve/scenario mapping, and Spearman rank agreement. Do not interpolate undisclosed daily observations or calendar-score static legacy grids.
2. Deliver `M3` Gates `M3.3`–`M3.4` (matched-stream Engine 1–5 leave-one-out and pairwise ablations plus operational early-warning indicator validation; `powsec-cli backtest`, deterministic JSON/CSV scorecards and vector SVGs, clean-tree `cargo-mutants` qualification, `M3` showcase, and peer acceptance reviews).
3. Author the standalone `M4` follow-up research paper and reproducible vector figures in `paper/` toward archival `v2.1.0` publication.

## 3. Open items

The project open-item register in [open-items](../open-items/README.md) currently holds `0` open items (`1` closed item: [OI-20261213-01-post-m1-dataset-loader-and-wording-followups](../open-items/OI-20261213-01-post-m1-dataset-loader-and-wording-followups.md), `3/3` completed, `0` register problems).
