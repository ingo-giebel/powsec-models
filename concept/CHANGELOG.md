---
title: "PoW Security Models concept changelog"
document_type: "changelog"
status: "current"
version: "0.26.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models concept changelog

This changelog records intentional changes in `concept/` and their consequences.

## CHG-20261229-003

```yaml
id: "CHG-20261229-003"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "concept/PRIOR-ART-EVALUATION.md"
breaking: false
```

Updates Section 1.1 of [PRIOR-ART-EVALUATION](PRIOR-ART-EVALUATION.md) (`0.8.3`) so the retained post-screening exception disclosure names six exceptions—the five energy-system works plus `sharma-2019-high-performance-computing` on general cloud high-performance computing—rather than speaking only of energy-system works (noting also that venue-matched records such as `mehrabi-2025-optimal-mechanisms-demand` were likewise not re-screened record by record), and updates Section 1.2 to document the `2026-12-29` reconciliation of eight literature records and reclassification of `126` conference-proceedings records to `paper-conference` with corpus counts unchanged (`1,112` screened `M1` records; `1,186` active records).

## CHG-20261229-002

```yaml
id: "CHG-20261229-002"
date: "2026-12-29"
author: "Ingo Giebel"
category: "docs"
scope:
  - "concept/CHANGELOG.md"
breaking: false
```

Clarifies `CHG-20261228-001` (`4770f56..5402649`): in `concept/PRIOR-ART-EVALUATION.md` (`0.8.1`), that revision added the topical scope rule (`### 1.1`, tests `D` and `T`), added the `### 1.2 Screening record and corpus counts` subsection heading and the `2026-12-28` author/venue metadata reconciliation note (the `1,112`-source screening counts already existed at `4770f56`), replaced `"M3 out-of-sample backtest"` with `"M3 historical-replay backtest"` in the `P09` table row, and distinguished exception-count test power from expected-shortfall backtests in item `8` (no `"pre-registered"` wording changed in that file); it also updated `1,161` to `1,112` in `concept/README.md` (`0.4.5`) and aligned `etf_max_aum_btc` signed-power `sign(v) * |v|^nu` temporary impact in `concept/SCENARIO-CONTRACT.md` (`0.5.7`). No change in `concept/` addressed evidence for named companies versus deployment claims.

## CHG-20261229-001

```yaml
id: "CHG-20261229-001"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "concept/PRIOR-ART-EVALUATION.md"
breaking: false
```

States truthfully in [PRIOR-ART-EVALUATION](PRIOR-ART-EVALUATION.md) (`0.8.2`) that the written topical scope rule was formulated afterward to describe the intended criterion without record-by-record application and that some retained energy-system works do not pass it (`D-04` Option A, `1,112` screened `M1` records unchanged); documents complete screened coverage including venue-less records and the explicit `retained_exception` mark for the five named energy-system works; and records the `2026-12-29` DataCite, Crossref, and HAL reconciliation of fourteen remaining records alongside adding `DROPS` to the archive-as-venue denylist.

## CHG-20261228-001

```yaml
id: "CHG-20261228-001"
date: "2026-12-28"
author: "Ingo Giebel"
category: "fix"
scope:
  - "concept/PRIOR-ART-EVALUATION.md"
  - "concept/README.md"
  - "concept/SCENARIO-CONTRACT.md"
breaking: false
```

Updates the screening totals and research terminology, distinguishes evidence for named companies from deployment claims, and aligns the ETF flow contract with the configured depth and impact rules.

## CHG-20261227-002

```yaml
id: "CHG-20261227-002"
date: "2026-12-27"
author: "Ingo Giebel"
category: "docs"
scope:
  - "concept/CONCEPT.md"
  - "concept/SCENARIO-CONTRACT.md"
breaking: false
```

States the law of the switched-off block-production link (`CONCEPT.md` `0.6.9`): the continuous difficulty proxy relaxes at `0.25` per day toward the target `D_0 H_t / H_eq(D_0)`, anchored at the equilibrium hashrate implied by the opening difficulty, above the floor `0.25 D_0`, so constant fleet power converges to `600`-second blocks. Defines the bounded switched-off fee link (base-rate arrivals, active memory-pool cap, clearing fee held at its initial level), gives the pooled-mean-centered first-order Sobol estimator of Saltelli and others (2010) with the level-independent `ci_half_width` key, writes the creation-mode temporary impact with the configured exponent, and declares the named AI/HPC-pivot miners illustrative examples under `PSM-REQ-005`. Bounds `signaling_window_blocks` and `initial_signaled_blocks_in_window` to at most `52560` blocks in `SCENARIO-CONTRACT.md` `0.5.6`.

## CHG-20261227-001

```yaml
id: "CHG-20261227-001"
date: "2026-12-27"
author: "Ingo Giebel"
category: "docs"
scope:
  - "concept/PRIOR-ART-EVALUATION.md"
breaking: false
```

Updates [PRIOR-ART-EVALUATION](PRIOR-ART-EVALUATION.md) (`0.7.0`) for `D-07` Option A literature register cleanup: publishes all `49` excluded off-domain keyword collisions (`73` total out-of-scope exclusions; `1,112` retained `M1` domain records), separates `48` unscreened curated post-`M1` additions from the screened `M1` funnel alongside `26` seeded standards (`1,186` active register records), discloses `1,200`-character upstream registry abstract preview truncation (`493` originally admitted, `460` remaining), and documents explicit topic-inclusion-rationale labeling across `1,094` `M1` records.

## CHG-20261225-001

```yaml
id: "CHG-20261225-001"
date: "2026-12-25"
author: "Ingo Giebel"
category: "docs"
scope:
  - "concept/CONCEPT.md"
  - "concept/SCENARIO-CONTRACT.md"
breaking: false
```

Documents optional uniform miner dispatch, integrated power cost, signed ETF custody flows and two-sided execution.

## CHG-20261222-002

```yaml
id: "CHG-20261222-002"
date: "2026-12-22"
author: "Ingo Giebel"
category: "docs"
scope:
  - "concept/CONCEPT.md"
breaking: false
```

Separates frozen repository tag `v1.2.0` (`dc836b1`), software `v1.1.0` (`DOI: 10.5281/zenodo.18673975`), and Zenodo preprint `v1.1.0` (`DOI: 10.5281/zenodo.18675186`, preprint Concept `DOI: 10.5281/zenodo.18675185`) in `CONCEPT.md` (`0.6.7`) and labels Table 3 Row 4 feerate comparison as observed daily median vs. simulated closing feerate.

## CHG-20261222-001

```yaml
id: "CHG-20261222-001"
date: "2026-12-22"
author: "Ingo Giebel"
category: "docs"
scope:
  - "concept/CONCEPT.md"
breaking: false
```

Aligns motivating empirical figures in `CONCEPT.md` (`0.6.6`) §1 with the frozen `2026-12-06` evaluation snapshots (`-23.10%` November UTC close-to-close return, `915.98 EH/s` and `973.68 EH/s` active hashrate on November 30 and December 3, `135` blocks / `10.67` min per block on December 3, nominal raw-pool Nakamoto coefficient counts `2/3/4` across `60/229/3` evaluation days, December 4 AI-pivot vs. pure-play mean daily log returns `-9.77%` vs. `-11.71%`, `$6.2036 billion` November net Spot ETF outflows, and `852,500 BTC` November 30 Strategy holdings at `$75,424/BTC`) and clarifies the $\tau_{\text{realized},k} \ge 0$ upper-clamp retarget convention in §2.2.

## CHG-20261217-001

```yaml
id: "CHG-20261217-001"
date: "2026-12-17"
author: "Ingo Giebel"
category: "feature"
scope:
  - "concept/SCENARIO-CONTRACT.md"
breaking: false
```

Documents the Milestone `M3` Gate `M3.1` pre-cutoff empirical calibration guard (`verify_ex_ante_calibration_scenario` and `load_verified_ex_ante_scenario_file`) in `SCENARIO-CONTRACT.md` (`0.5.4`) §2.1, requiring `dataset_mode == "empirical"`, `cutoff_utc <= max_cutoff_utc`, and complete six-table `M1` empirical snapshot coverage for Regime 2 structural hindcast scenarios.

## CHG-20261216-001

```yaml
id: "CHG-20261216-001"
date: "2026-12-16"
author: "Ingo Giebel"
category: "fix"
scope:
  - "concept/CONCEPT.md"
  - "concept/SCENARIO-CONTRACT.md"
breaking: false
```

Defines the binary64 strict-increment rule in `CONCEPT.md` (`0.6.5`) §3.2 and `SCENARIO-CONTRACT.md` (`0.5.3`) §§1 and 2.1. Each Sobol increment must exceed half the largest upward spacing over the preceding range, and the maximum sum must remain finite. Section 2.7 of the contract now identifies `min_denominator_usd` as both a denominator floor and the absorbing corporate-treasury equity-wipeout threshold.

## CHG-20261215-002

```yaml
id: "CHG-20261215-002"
date: "2026-12-15"
author: "Ingo Giebel"
category: "fix"
scope:
  - "concept/CONCEPT.md"
  - "concept/SCENARIO-CONTRACT.md"
breaking: false
```

Updates `CONCEPT.md` (`0.6.4`) and `SCENARIO-CONTRACT.md` (`0.5.2`) following delta peer-review findings on corporate-treasury equity wipeout regularisation and nonlinear Sobol image admission. In `CONCEPT.md` §2.7, declared `min_denominator_usd` ($\varepsilon_{\text{USD}} > 0$) now also acts as the absorbing corporate-equity wipeout floor ($E^{\text{corp}}_{m,t+\Delta t} \leftarrow 0$ whenever $E^{\text{corp}}_{m,t} = 0$ or $E^{\text{corp,raw}}_{m,t+\Delta t} < \varepsilon_{\text{USD}}$), bypassing repricing directly at $E^{\text{corp}}_{m,t} = 0$ and falling back to overflow-free $\ln \Delta U^{\text{idx}}_{m,t} - \ln \max(E^{\text{corp}}_{m,t}, \varepsilon_{\text{USD}})$ whenever an extreme configured floor overflows the intermediate quotient, so the absorbing wipeout indicator fires on economic wipeout rather than IEEE-754 subnormal underflow. In `CONCEPT.md` §3.2 and `SCENARIO-CONTRACT.md` §1, load-time Sobol image validation supplements $2^k$ coupled-group vertex checks with outward-rounded IEEE-754 interval branch-and-bound certification across the continuous unit hypercube for nonlinear coupled step-zero fleet-routing pool-share parity with a reserved $2^{-36}$ absolute binary64 evaluation margin, failing closed if safety cannot be certified within the subdivision ceiling.

## CHG-20261215-001

```yaml
id: "CHG-20261215-001"
date: "2026-12-15"
author: "Ingo Giebel"
category: "fix"
scope:
  - "concept/CONCEPT.md"
  - "concept/PRIOR-ART-EVALUATION.md"
breaking: true
```

Updated `CONCEPT.md` (`0.6.3`) and `PRIOR-ART-EVALUATION.md` (`0.6.0`) following the Milestone `M2` peer-review findings on the corporate-treasury equity law and the scope of the prior-art guardrails. In `CONCEPT.md`, §2.6 now states the consensus abstraction of Engine 3: historical `BIP-9` / `BIP-110` deployments tally signaling over fixed `2016`-block periods and pass through `STARTED`, `MUST_SIGNAL`, `LOCKED_IN`, `ACTIVE`, and `EXPIRED` (enforced on `M1` Table 4 snapshots by `powsec_core::dataset`), whereas the `M2` simulation uses a rolling `W_sig`-block FIFO ring with immediate absorbing lock-in, and `M3` maps empirical epoch windows onto `W_sig = 2016` explicitly. §2.7 replaces the linear-in-exponent index-exclusion equity impact with the bounded log-share-outflow law $-\gamma_{\text{eq},m} \ln(1 + \Delta U^{\text{idx}}_{m,t} / \max(E^{\text{corp}}_{m,t}, \varepsilon_{\text{USD}}))$ (first-order equal to the linear impact for small outflows, without a singularity as equity shrinks) and declares corporate equity $E^{\text{corp}}_{m,t} \ge 0$ a valid state whose zero value is an absorbing equity wipeout rather than a runtime abort, while treasury BTC, cash, and the senior-secured-first debt waterfall remain closed stock-and-flow conserved. §3.1 adds `policy_sha256` to the emitted run receipt fields, and §3.2 writes the `log_uniform_interval` transform as the overflow-free log interpolation $\exp((1 - u_j)\ln a_j + u_j \ln b_j)$, which is algebraically identical to the previous form. In `PRIOR-ART-EVALUATION.md`, §4 now separates the exact historical protocol, header, and point-in-time disclosure rules enforced in `M1` dataset validation and `M3` epoch-boundary scoring from the stylized continuous-step `M2` abstractions in `CONCEPT.md` §§2.2–2.7, refining guardrails 1, 2, 5, 6, and 7. All source links, corpus counts, tiers, and the remaining guardrails are unchanged.

## CHG-20261212-001

```yaml
id: "CHG-20261212-001"
date: "2026-12-12"
author: "Ingo Giebel"
category: "fix"
scope:
  - "concept/PRIOR-ART-EVALUATION.md"
breaking: false
```

Documented the discovery ranking, historical retention, and targeted additions. Verified that the final screening log matches the domain register by key and withdrew the claim that the ranking inputs alone reproduce historical admissions. The register, evaluations, and tiers are unchanged.

## CHG-20261209-001

```yaml
id: "CHG-20261209-001"
date: "2026-12-09"
author: "Ingo Giebel"
category: "fix"
scope:
  - "concept/PRIOR-ART-EVALUATION.md"
  - "concept/CONCEPT.md"
  - "concept/README.md"
breaking: false
```

Updated `PRIOR-ART-EVALUATION.md` (`0.5.0`), `CONCEPT.md` (`0.6.2`), and `README.md` (`0.4.4`) following `M1` acceptance-review findings (`Wave 3c-1`): documented the exact per-pillar lexicographic PRISMA-2020 admission tuple `(curated_anchor, primary_fulltext_available_at_screening, composite_score, cited_by_count)` (`1,290/1,443` excluded-tail score relationship) and `624` verified primary artifacts (`588` `%PDF-` PDFs, `33` protocol/code specs, `3` complete full-text HTML primary documents after reclassifying `11` publisher landing/redirect/challenge HTML shells to metadata-only); documented the separation of `47` bespoke `Source-specific methodological boundary` statements from `1,114` `Pillar methodological boundary` annotations; refined Guardrail 1 (`BIP-110` `NO_TIMEOUT` `STARTED` -> `MUST_SIGNAL` -> `LOCKED_IN` state machine, `BIP-9` top-bits `BIP-320` disambiguation, and `DATUM` vs. `Stratum V2 Job Declaration` separation), Guardrail 2 (separate `BIP-54` vs. Testnet4-excluded `BIP-94` timewarp toggle parameters and `Gate M2.1` integer/`256`-bit `SetCompact`/`GetCompact` transition), and Guardrail 9 (constant intra-epoch hashrate condition for `Gamma(2016, ·)` and integer-tick / `NaN`-rejecting `-0.0`-canonicalized `total_cmp` event keys); and aligned `CONCEPT.md` Table 3 (`§4.2`) with filing-interval corporate BTC sale scoring and SEC XBRL balance-sheet granularity.

## CHG-20261208-001

```yaml
id: "CHG-20261208-001"
date: "2026-12-08"
author: "Ingo Giebel"
category: "fix"
scope:
  - "concept/PRIOR-ART-EVALUATION.md"
  - "concept/README.md"
breaking: false
```

Updated `PRIOR-ART-EVALUATION.md` (`0.4.0`) and `README.md` (`0.4.3`) following the Milestone `M1` prior-art audit: documented edition-level deduplication (`2,635` candidate records identified -> `7` working-paper/conference duplicates merged -> `2,628` unique works screened), explicit out-of-scope (`24`) versus per-pillar lower-priority discovery-tail (`1,443`) exclusions, and strict bijective score-to-tier partitioning (`>= 83` `Tier S`: `304`; `70–82` `Tier A`: `747`; `58–69` `Tier B`: `109`; `< 58` `Tier C`: `1`; `1,161` admitted domain records, `1,187` total active `literature/` records, and `634` locally staged primary full-text artifacts).

## CHG-20261207-003

```yaml
id: "CHG-20261207-003"
date: "2026-12-07"
author: "Ingo Giebel"
category: "fix"
scope:
  - "concept/PRIOR-ART-EVALUATION.md"
  - "concept/README.md"
breaking: false
```

Updated `PRIOR-ART-EVALUATION.md` (`0.3.0`) and `README.md` (`0.4.2`) to incorporate the expanded `2,635`-work / `1,190`-admitted (`292` `Tier S`, `646` primary downloads) prior-art corpus, link conference/preprint and archival journal editions (`Management Science` `2023` for `Capponi-Olafsson-Alsabah`, `FC 2016` for `Sapirshtein-Sompolinsky-Zohar`, `IER 2025` for `Noda-Okumura-Hashimoto`, `SICOMP 2026` for `Budish-Lewis-Pye-Roughgarden`, `J.ACM 2024` for `Roughgarden`), and add Guardrail 9 governing `rand_chacha` Bernstein `64+64`-bit counter ceilings, domain-separated `256`-bit key derivation (forbidding `seed_from_u64` PCG expansion), pure-Rust `libm` cross-OS float determinism, fixed-order reductions, `BTreeMap`/`IndexMap` total event keys, bit-for-bit `pow.cpp` header validation with a `BIP-54`/`94` timewarp toggle, Stratum V2 Job Declaration, `0xb10c` proxy-pool attribution, and Bitcoin Core `v28.0` full-RBF/TRUC/P2A policy defaults.

## CHG-20261207-002

```yaml
id: "CHG-20261207-002"
date: "2026-12-07"
author: "Ingo Giebel"
category: "fix"
scope:
  - "concept/PRIOR-ART-EVALUATION.md"
  - "concept/README.md"
breaking: false
```

Updated `PRIOR-ART-EVALUATION.md` (`0.2.0`) and `README.md` (`0.4.1`) to incorporate the expanded `2,593`-work / `1,145`-admitted (`273` `Tier S`) prior-art corpus and formalize eight binding calibration, attribution, and testing guardrails covering jump-segmented Brownian-bridge exactness, coupled-engine RQMC/Shapley Sobol estimands, no-dynamic-arbitrage metaorder impact, Spot ETP regulatory orders (`34-99306`, `34-103571`), CME basis margin vs. spot mark-to-market, mining hardware vs. routing attribution, and observable-target proper scoring.

## CHG-20261207-001

```yaml
id: "CHG-20261207-001"
date: "2026-12-07"
author: "Ingo Giebel"
category: "feature"
scope:
  - "concept/PRIOR-ART-EVALUATION.md"
  - "concept/README.md"
breaking: false
```

Added `PRIOR-ART-EVALUATION.md` (`0.1.0`) synthesizing the Milestone `M1` PRISMA-2020 systematic screening of `2,560` registry-verified works, the multi-criteria appraisal of `1,140` admitted domain prior-art sources (`240` `Tier S`, `784` `Tier A`, `115` `Tier B`, `1` `Tier C`) across Pillars `P01`–`P10`, six binding calibration and implementation rules (including `BIP-110` closed signaling lifecycle, `src/pow.cpp` DAA exactness, jump-segmented Brownian bridges, RQMC replicate intervals, and institutional forced-seller differentiation), and the literature gap motivating `v2.0.0`/`v2.1.0`; indexed in `concept/README.md` (`0.4.0`).

## CHG-20261206-008

```yaml
id: "CHG-20261206-008"
date: "2026-12-06"
author: "Ingo Giebel"
category: "fix"
scope:
  - "concept/CONCEPT.md"
  - "concept/SCENARIO-CONTRACT.md"
breaking: false
```

Updated `CONCEPT.md` (`0.6.1`) §4.1 to replace fixed `N_J_max` truncation with per-observation certified adaptive conditional posterior tail truncation (`ln B_bar_N` log-space geometric bound, `SimulationError::PosteriorJumpTruncationExceeded` on exceedance) and added the rare-observation posterior-mode-above-16 benchmark; updated `SCENARIO-CONTRACT.md` (`0.5.1`) Table 2, §1, §2.2, and §3 to align `max_posterior_jump_count` (`64` in `baseline-bitcoin-2026.json`) and `posterior_jump_tail_mass_tol` with both load-time and per-observation conditional tail certification.

## CHG-20261206-007

```yaml
id: "CHG-20261206-007"
date: "2026-12-06"
author: "Ingo Giebel"
category: "fix"
scope:
  - "concept/CONCEPT.md"
  - "concept/SCENARIO-CONTRACT.md"
breaking: true
```

Updated `CONCEPT.md` (`0.6.0`) with an explicit closed piecewise revolver draw/zero-draw equation in §2.5, canonical loader normalization of `pool_routing_weights` and `pools[].nominal_share` plus unit-simplex clamping of $S^{\text{sig}}_t$ in §2.6, `1/day` units for `permanent_impact_gamma`, closed corporate treasury disposal/debt-waterfall equations, and zero-volume execution settlement price $P^{\text{exec}}_t$ in §2.7, cryptographic `(path, stage, step)` `ChaCha20Rng` keys ($K_{m,s,n}$) with `max_blocks_per_step` and `max_step_rng_words` ceilings in §3.1 and Table 2, conditional outer-net RQMC Sobol uncertainty with deterministic mixed-null handling ($R_{\text{valid}} = 0, 1, \ge 2$) in §3.2, the exact conjugate Poisson-Gaussian conditional jump-posterior law with numerical benchmark in §4.1, and split DAA vs. named-miner capitulation curve rows in §4.2 Table 3; aligned `SCENARIO-CONTRACT.md` (`0.5.0`) across all 170 contract parameter keys (`scenario.schema.json` `0.5.0`) and updated `baseline-bitcoin-2026.json` Sobol replicate parameters.

## CHG-20261206-006

```yaml
id: "CHG-20261206-006"
date: "2026-12-06"
author: "Ingo Giebel"
category: "fix"
scope:
  - "concept/CONCEPT.md"
  - "concept/SCENARIO-CONTRACT.md"
breaking: true
```

Updated `CONCEPT.md` (`0.5.0`) with strict single-writer stage ownership and warm-up rules in §2.1 and Table 1, exact jump-time-segmented Brownian-bridge intra-step minima in §2.2, declared `equilibrium_hashrate_rel_tol` and `minimum_difficulty_floor` in §2.3, explicit post-activation admission and one-time purge equations in §2.4, post-retarget dispatch and opening-to-closing equity settlement in §2.5, all-template SV2 + pool entity HHI bounds and absorbing intra-step signaling in §2.6, interpolated ETF lookback, ZOH basis/OI transitions, and held-forcing OU wording in §2.7, step-indexed `ChaCha20Rng` seeks (`u128::from(n) << 32`) and RQMC Owen-scramble replicate Sobol design in §3, and the exact conditional `M3` hindcast law and partitioned Table 3 scoring matrix in §4; aligned `SCENARIO-CONTRACT.md` (`0.4.0`) with `scenario.schema.json` (`0.4.0`) and all `M2` Gate `M2.1` cross-field runtime checks.

## CHG-20261206-005

```yaml
id: "CHG-20261206-005"
date: "2026-12-06"
author: "Ingo Giebel"
category: "fix"
scope:
  - "concept/CONCEPT.md"
  - "concept/SCENARIO-CONTRACT.md"
breaking: false
```

Updated `CONCEPT.md` (`0.4.0`) §2.7 with explicit deterministic mean-reversion and spot-return sensitivity dynamics for annualized futures basis $b^{\text{fut}}_t$ (`equilibrium_futures_basis_annual_pct`, `basis_reversion_rate_per_day`, `basis_return_sensitivity_pct`, `min_denominator_btc`) and uniform index-exclusion outflow scheduling (`index_exclusion_start_day`, `index_exclusion_window_days`, `min_denominator_usd`), and updated `SCENARIO-CONTRACT.md` (`0.3.0`) documenting all 157 keys of `scenario.schema.json` (`0.3.0`) across `M2` parser, `M0` structural schema (`ENG-036`), and `M2` Gate `M2.1` runtime validation layers.

## CHG-20261206-004

```yaml
id: "CHG-20261206-004"
date: "2026-12-06"
author: "Ingo Giebel"
category: "fix"
scope:
  - "concept/CONCEPT.md"
breaking: false
```

Updated `CONCEPT.md` (`0.3.0`) to close the M0 mathematical and architectural review findings: explicit intra-step price marks and complete Markov state vector (Table 1), compensated AI co-jump drift and Brownian-bridge intra-step drawdown, exact conditional exponential block splitting and zero-hashrate halt behavior, fluid-weight fee clearing with `sat/vB` conversion and empty-block fee EMA persistence, expected-revenue miner dispatch with three PPA payoff modes and conserved cash/inventory settlement, dynamic cohort-to-pool routing with residual HHI bounds and outbound Engine 4 filtering feedback, closed stock-and-flow Engine 5 cascades with step-size-invariant OU log-impact, domain-separated `(path, stage)` `ChaCha20Rng` stream schedule (Table 2), bijective Sobol design, and the M3 outcome-to-artifact scoring matrix (Table 3).

## CHG-20261206-003

```yaml
id: "CHG-20261206-003"
date: "2026-12-06"
author: "Ingo Giebel"
category: "fix"
scope:
  - "concept/SCENARIO-CONTRACT.md"
breaking: false
```

Updated `SCENARIO-CONTRACT.md` (`0.2.0`) Table 1 to cover all eight binding requirements (`PSM-REQ-001`..`008`), link owning sections of `CONCEPT.md` and `legacy/PROVENANCE.md`, and separate `M0` structural JSON Schema validation from `M2` runtime loader and compile/archive checks (`review-20261206-01` `F-16`).

## CHG-20261206-002

```yaml
id: "CHG-20261206-002"
date: "2026-12-06"
author: "Ingo Giebel"
category: "feature"
scope:
  - "concept"
breaking: false
```

Expanded `CONCEPT.md` with explicit state equations, causal intra-step engine ordering, bivariate jump-diffusion shocks, fixed-difficulty capacity vs. total-work DAA mechanics, and exponential log-impact price dynamics, and added `SCENARIO-CONTRACT.md` mapping `PSM-REQ-001`..`008` to `configuration/scenario.schema.json`.

## CHG-20261206-001

```yaml
id: "CHG-20261206-001"
date: "2026-12-06"
author: "Ingo Giebel"
category: "feature"
scope:
  - "concept"
breaking: false
```

Added `CONCEPT.md` specifying the coupled five-engine `v2.0` Rust architecture, zero-magic-number configuration contract, and February-vs.-December 2026 backtest methodology.

## CHG-20261205-001

```yaml
id: "CHG-20261205-001"
date: "2026-12-05"
author: "Ingo Giebel"
category: "structure"
scope:
  - "concept"
breaking: false
```

Project Scaffolder created `concept/` from template revision 0.5.4 of standard set 2.0.1.
