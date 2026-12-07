---
title: "PoW Security Models systematic prior-art evaluation"
document_type: "concept"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-07"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models systematic prior-art evaluation

This specification synthesizes the Milestone `M1` systematic prior-art search, screening, and multi-criteria source appraisal across `2,560` unique registry-verified scholarly works and protocol specifications, admitting `1,140` evaluated domain prior-art records into [literature](../literature/README.md) alongside `26` engineering standards (`1,166` total active reference records); [CONCEPT](CONCEPT.md) and [SCENARIO-CONTRACT](SCENARIO-CONTRACT.md) govern the mathematical model that builds upon this corpus.

## 1. PRISMA-2020 screening methodology and corpus funnel

Following the PRISMA-2020 systematic review reporting standard ([page-2021-prisma-2020-statement](../literature/page-2021-prisma-2020-statement.md)), candidate works were queried programmatically on December 7, 2026 across four primary bibliographic and technical registries: Crossref DOI metadata, OpenAlex scholarly indexing, the arXiv Atom preprint archive (`cs.CR`, `q-fin.CP`, `q-fin.TR`, `q-fin.RM`, `econ.EM`, `stat.CO`), and canonical protocol repositories (`bitcoin.org`, `bitcoin/bips`, `bitcoin/bitcoin`, `stratum-mining/sv2-spec`, and IETF RFCs).

Deduplication enforced exact normalized DOI matching, arXiv identifier matching, and alphanumeric title normalization, eliminating retracted publications (`is_retracted: false`) and incomplete bibliographic stubs. Table 1 summarizes the screening funnel and local artifact staging counts.

**Table 1.** PRISMA-2020 prior-art screening funnel and local staging counts (`2026-12-07`). `Stage` names the funnel step, `Count` states the verified volume, and `Disposition` documents repository and local staging handling.

| Stage | Count | Disposition |
|---|---|---|
| Unique deduplicated domain candidates screened | `2,560` | Full screening log staged in gitignored `literature/downloads/` |
| Excluded lower-priority discovery tail | `1,420` | Retained in local screening log outside core per-pillar quota |
| Admitted domain prior-art records | `1,140` | Individual `reference-record` files in `literature/*.md` |
| Seeded engineering and formatting standards | `26` | Normative tooling records preserved in `literature/*.md` |
| Total active `literature/` register records | `1,166` | Indexed in `literature/README.md` with validated CSL-JSON |
| Primary full-text and spec artifacts downloaded | `602` | `575` `%PDF-` PDFs, `16` protocol/code specs, `11` HTML snapshots |
| Registry metadata JSON snapshots staged | `1,140` | `100%` of admitted domain sources staged with SHA-256 digests |

All downloaded PDFs, protocol specifications, HTML snapshots, and JSONL staging manifests remain excluded from Git version control via `/literature/downloads/` in `.gitignore` to respect publisher copyright while preparing deterministic ingestion into centralized archival storage.

## 2. Multi-criteria source evaluation rubric

Every admitted source in [literature](../literature/README.md) is scored on a `0–100` scale across four `0–25` dimensions and assigned an explicit evidentiary gate (`usable-verified` for peer-reviewed publications and normative protocol standards vs. `usable-preprint-caution` for unrefereed preprints requiring independent equation or empirical verification):

- **Methodological rigor (`0–25`):** Peer-reviewed archival journal, flagship conference, or normative protocol specification status, formal proof or econometric identification discipline, and non-retraction verification.
- **Coupled-model relevance (`0–25`):** Direct mechanistic linkage to the five coupled engines of [CONCEPT](CONCEPT.md), the `(path, stage, step)` `ChaCha20Rng` and RQMC Sobol analyzer, or the `M1`/`M3` empirical datasets.
- **Citation and domain authority (`0–25`):** Age-normalized annual scholarly citation velocity (`ln(1 + citations / age)`) combined with canonical foundational-anchor recognition.
- **Openness and reproducibility (`0–25`):** Persistent identifier resolution (DOI, arXiv, RFC, BIP), open-access full-text availability, and inspectable equations or data.

Table 2 defines the four evaluation tiers and their empirical distribution across the `1,140` admitted domain sources.

**Table 2.** Evaluation tier definitions and corpus distribution. `Tier` names the class, `Score rule` gives the threshold, `Count` states admitted volume, and `Modeling role` fixes how `powsec-models` uses the tier.

| Tier | Score rule | Count | Modeling role |
|---|---|---|---|
| `Tier S` | `>= 83` or model-binding `P0` | `240` | Governs core equations, protocol rules, or acceptance benchmarks |
| `Tier A` | `70` to `82` (`P1`) | `784` | Supplies empirical calibration ranges or structural comparators |
| `Tier B` | `58` to `69` (`P2`) | `115` | Provides broader domain context and secondary mechanism evidence |
| `Tier C` | `< 58` or rejected control | `1` | Documents explicitly rejected alternatives (such as `MT19937`) |

## 3. Domain-pillar synthesis and foundational anchors (`P01`–`P10`)

The `1,140` domain records span ten structural pillars mapping 1-to-1 onto the coupled `v2.0.0` simulation architecture and `v2.1.0` backtest study. Table 3 summarizes pillar volumes and representative `Tier S` anchors.

**Table 3.** Domain-pillar distribution and primary `Tier S` anchors. `Pillar` names the research domain, `Count` gives admitted records, `Owning component` maps the pillar, and `Primary Tier S anchors` links key records.

| Pillar | Count | Owning component | Primary Tier S anchors |
|---|---|---|---|
| `P01` Consensus & DAA dynamics | `127` | Engine 1 (`powsec-core`) | [nakamoto-2008-bitcoin-whitepaper](../literature/nakamoto-2008-bitcoin-whitepaper.md), [bitcoin-core-pow-cpp-consensus-daa](../literature/bitcoin-core-pow-cpp-consensus-daa.md), [garay-2017-bitcoin-backbone-protocol](../literature/garay-2017-bitcoin-backbone-protocol.md), [carlsten-2016-instability-bitcoin-without](../literature/carlsten-2016-instability-bitcoin-without.md), [gervais-2016-security-performance-proof](../literature/gervais-2016-security-performance-proof.md) |
| `P02` Adversarial mining & governance | `125` | Engine 3 (`HHI`, `SV2`, `BIP`) | [eyal-2018-majority-not-enough](../literature/eyal-2018-majority-not-enough.md), [arnosti-2022-bitcoin-natural-oligopoly](../literature/arnosti-2022-bitcoin-natural-oligopoly.md), [cong-2020-decentralized-mining-centralized](../literature/cong-2020-decentralized-mining-centralized.md), [stratum-v2-job-declaration-spec](../literature/stratum-v2-job-declaration-spec.md), [bip-0110-reduced-data-softfork](../literature/bip-0110-reduced-data-softfork.md) |
| `P03` Miner balance sheets & energy/AI | `125` | Engine 2 & `M1` 10-Q/10-K | [prat-2021-equilibrium-model-market](../literature/prat-2021-equilibrium-model-market.md), [pagnotta-2021-decentralizing-money-bitcoin](../literature/pagnotta-2021-decentralizing-money-bitcoin.md), [biais-2019-blockchain-folk-theorem](../literature/biais-2019-blockchain-folk-theorem.md) |
| `P04` Mempool queues & fee auctions | `124` | Engine 4 (4 MWU fee market) | [huberman-2021-monopoly-without-monopolist](../literature/huberman-2021-monopoly-without-monopolist.md), [easley-2019-mining-markets-evolution](../literature/easley-2019-mining-markets-evolution.md), [bip-0141-segregated-witness](../literature/bip-0141-segregated-witness.md), [bip-0341-taproot-segwit-v1](../literature/bip-0341-taproot-segwit-v1.md) |
| `P05` Jump-diffusion & Brownian bridges | `116` | Exogenous core & `M3` posterior | [merton-1976-option-pricing-when](../literature/merton-1976-option-pricing-when.md), [heston-1993-closed-form-solution](../literature/heston-1993-closed-form-solution.md), [bates-1996-jumps-stochastic-volatility](../literature/bates-1996-jumps-stochastic-volatility.md), [duffie-2000-transform-analysis-asset](../literature/duffie-2000-transform-analysis-asset.md), [broadie-1997-continuity-correction-barrier](../literature/broadie-1997-continuity-correction-barrier.md) |
| `P06` Microstructure & fire-sale impact | `111` | Engine 5a (depth & impact) | [kyle-1985-continuous-auctions-insider](../literature/kyle-1985-continuous-auctions-insider.md), [obizhaeva-2012-optimal-trading-strategy](../literature/obizhaeva-2012-optimal-trading-strategy.md), [brunnermeier-2008-market-liquidity-funding](../literature/brunnermeier-2008-market-liquidity-funding.md) |
| `P07` Spot ETFs, basis & BTC treasuries | `87` | Engine 5b & `M1` flow corpus | [ben-2014-etfs-increase-volatility](../literature/ben-2014-etfs-increase-volatility.md), [merton-1974-pricing-corporate-debt](../literature/merton-1974-pricing-corporate-debt.md), [leland-1994-corporate-debt-value](../literature/leland-1994-corporate-debt-value.md) |
| `P08` Randomized QMC & Sobol indices | `122` | `Gate M2.4` Sobol analyzer | [sobol-2001-global-sensitivity-indices](../literature/sobol-2001-global-sensitivity-indices.md), [owen-1995-randomly-permuted-nets](../literature/owen-1995-randomly-permuted-nets.md), [joe-2008-constructing-sobol-sequences](../literature/joe-2008-constructing-sobol-sequences.md), [saltelli-2002-making-best-use](../literature/saltelli-2002-making-best-use.md), [saltelli-2009-variance-sensitivity-model](../literature/saltelli-2009-variance-sensitivity-model.md) |
| `P09` Scoring rules & tail backtesting | `126` | `M3` out-of-sample backtest | [gneiting-2007-strictly-proper-scoring](../literature/gneiting-2007-strictly-proper-scoring.md), [diebold-1995-comparing-predictive-accuracy](../literature/diebold-1995-comparing-predictive-accuracy.md), [kupiec-1995-techniques-verifying-accuracy](../literature/kupiec-1995-techniques-verifying-accuracy.md), [christoffersen-1998-evaluating-interval](../literature/christoffersen-1998-evaluating-interval.md), [fissler-2016-higher-order-elicitability](../literature/fissler-2016-higher-order-elicitability.md) |
| `P10` Deterministic PRNG & epistemology | `77` | `ChaCha20` runner & audit | [salmon-2011-parallel-random-numbers](../literature/salmon-2011-parallel-random-numbers.md), [nir-2018-chacha20-poly1305-ietf](../literature/nir-2018-chacha20-poly1305-ietf.md), [page-2021-prisma-2020-statement](../literature/page-2021-prisma-2020-statement.md) |

## 4. Binding methodological findings for M1 calibration and M2 implementation

Critical appraisal of the `1,140`-source corpus yields six concrete modeling and calibration rules governing `M1` through `M4`:

1. **`BIP-110` historical lifecycle fidelity (`P02`):** Primary inspection of [bip-0110-reduced-data-softfork](../literature/bip-0110-reduced-data-softfork.md) confirms that `BIP-110` (*Reduced Data Temporary Softfork*, deploying modified [bip-0009-version-bits-soft-fork](../literature/bip-0009-version-bits-soft-fork.md) signaling with a `1109/2016` (`55%`) threshold, `max_activation_height = 965664`, `active_duration = 52416` blocks, and template name `reduced_data`) reached `Status: Closed` in the upstream BIP repository on August 10, 2026. The `M1` empirical dataset freeze and `M3` 2026 backtest therefore treat `BIP-110` as a bounded historical signaling episode evaluated against actual on-chain version-bit shares.
2. **Consensus DAA and timewarp exactness (`P01`):** Formal variable-difficulty proofs ([garay-2017-bitcoin-backbone-protocol](../literature/garay-2017-bitcoin-backbone-protocol.md)) idealize retarget intervals, whereas [bitcoin-core-pow-cpp-consensus-daa](../literature/bitcoin-core-pow-cpp-consensus-daa.md) enforces the `2015`-interval off-by-one timestamp span, `x4` and `/4` retarget clamps, `powLimit`, and `nBits` truncation, with timewarp mitigations specified in [bip-0054-consensus-cleanup](../literature/bip-0054-consensus-cleanup.md) and [bip-0094-testnet4](../literature/bip-0094-testnet4.md). `M1` epoch snapshots must verify exact block-header timestamps against these rules.
3. **Exact jump-segmented Brownian-bridge barriers vs. discrete covenants (`P05`):** Continuous margin/liquidation monitoring between discrete simulation timestamps follows the conditional constant-volatility log-bridge crossing probability $\exp[-2(b-x)(b-y)/(\sigma^2 h)]$ strictly *between* sampled finite-activity Poisson jumps, checking each jump discontinuity explicitly, whereas discrete end-of-day debt covenants are evaluated only on contractual grid dates ([broadie-1997-continuity-correction-barrier](../literature/broadie-1997-continuity-correction-barrier.md), [broadie-2006-exact-simulation-stochastic](../literature/broadie-2006-exact-simulation-stochastic.md)). Moreover, option-implied risk-neutral jump intensities must never be conflated with physical `M3` forecast probabilities.
4. **RQMC confidence intervals on discontinuous indicator payoffs (`P08`):** Because miner capitulation, revolver cliff freezes, and soft-fork threshold crossings introduce discontinuous indicator functions lacking bounded Hardy-Krause variation, smooth-integrand $O(N^{-3/2+\epsilon})$ scrambled-net convergence rates cannot be assumed by citation. `Gate M2.4` estimates Sobol index uncertainty strictly *between* independent Owen-scrambled `(t,m,s)`-net replicates ([owen-1997-scrambled-net-variance](../literature/owen-1997-scrambled-net-variance.md), [joe-2008-constructing-sobol-sequences](../literature/joe-2008-constructing-sobol-sequences.md), [saltelli-2009-variance-sensitivity-model](../literature/saltelli-2009-variance-sensitivity-model.md)).
5. **Institutional forced-selling differentiation (`P06`, `P07`):** Market-impact propagation must separate permanent informational impact ([kyle-1985-continuous-auctions-insider](../literature/kyle-1985-continuous-auctions-insider.md)), transient limit-order-book resilience ([obizhaeva-2012-optimal-trading-strategy](../literature/obizhaeva-2012-optimal-trading-strategy.md)), Spot ETF authorized-participant arbitrage under liquidity mismatch ([ben-2014-etfs-increase-volatility](../literature/ben-2014-etfs-increase-volatility.md)), delta-neutral CME cash-and-carry basis unwinds, and unsecured corporate convertible-debt maturity waterfalls ([merton-1974-pricing-corporate-debt](../literature/merton-1974-pricing-corporate-debt.md), [leland-1994-corporate-debt-value](../literature/leland-1994-corporate-debt-value.md)). Early post-launch ETF price-flow correlations do not by themselves identify stress outflow elasticities.
6. **Cross-platform deterministic simulation engineering (`P10`):** Reproducible parallel Monte Carlo requires keyed counter-based random stream partitioning ([salmon-2011-parallel-random-numbers](../literature/salmon-2011-parallel-random-numbers.md), [nir-2018-chacha20-poly1305-ietf](../literature/nir-2018-chacha20-poly1305-ietf.md)) rather than stateful shift-register generators ([matsumoto-1998-mersenne-twister-623](../literature/matsumoto-1998-mersenne-twister-623.md)), deterministic ordered map iteration, and fixed ascending path-index floating-point reductions ([goldberg-1991-what-every-computer](../literature/goldberg-1991-what-every-computer.md), [higham-2002-accuracy-stability-numerical](../literature/higham-2002-accuracy-stability-numerical.md)).

## 5. Identified scientific gap for the v2.1.0 follow-up study

Across all `2,560` screened works, existing research fragments Bitcoin PoW security into isolated silos:

- cryptographic backbone and selfish-mining analyses (`P01`, `P02`) hold exchange rates, miner debt covenants, and order-book liquidity exogenous;
- structural mining-equilibrium models (`P03`) assume frictionless capital entry or omit AI/HPC datacenter retrofit hysteresis and working-capital credit cliffs;
- queueing-theoretic fee-market models (`P04`) assume stationary arrival rates decoupled from epoch-dilation panics and soft-fork data restrictions; and
- cryptocurrency market-microstructure and ETF studies (`P06`, `P07`) treat hashpower and consensus block production as an invariant background utility.

By coupling all five engines in safe Rust with zero hard-coded constants (`v2.0.0`) and scoring the frozen February 2026 ex-ante baseline ([giebel-2026-quantitative-risk-assessment](../literature/giebel-2026-quantitative-risk-assessment.md), `v1.2.0`) head-to-head against realized February–December 2026 market stress under strictly proper scoring rules (`v2.1.0`), PoW Security Models addresses a clear, empirically testable gap in the literature.
