---
title: "PoW Security Models literature changelog"
document_type: "changelog"
status: "current"
version: "0.11.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models literature changelog

This changelog records intentional changes to the literature register of PoW Security Models and their consequences.

## CHG-20261229-005

```yaml
id: "CHG-20261229-005"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "literature/lillicrap-2016-feedback-alignment.md"
breaking: false
```

Aligns the negative feedback-alignment cosine range in `lillicrap-2016-feedback-alignment.md` (`-0.12` to `-0.27`) with `research/round-20-coupled-rust/results20.json`.

## CHG-20261229-004

```yaml
id: "CHG-20261229-004"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "literature"
breaking: false
```

Reconciles eight bibliographic records against primary title pages, Crossref/DataCite registries, and the staged Bitcoin Forum Topic 43692 snapshot, and reclassifies `126` conference-proceedings records from `article-journal` to `paper-conference`: updates `pugatsov-2026-blockchain-execution-dilemma` (and `literature/README.md`) to the published LIPIcs title (*The Execution Dilemma in Pessimistic Blockchains: Profitability XOR Fair Ordering*); aligns `roughgarden-2021-transaction-fee-mechanism` with the ACM EC 2021 proceedings edition (`10.1145/3465456.3467591`, `paper-conference`); updates `scharnowski-2026-bitcoin-blackout-proof` (`10.1016/j.jfs.2026.101569`, *Journal of Financial Stability* 85, 101569) and `mazur-2025-spot-bitcoin-etfs` (`10.3905/jai.2025.1.239`, *The Journal of Alternative Investments* 27(4), 110-123) to their published journal DOIs while recording that inspected abstracts originated from the earlier SSRN preprint DOIs; renames the three University of Warwick theses to their title-page completion years and author order (`geng-2015-limit-order-book` for Xin Geng, February 2015; `wong-2002-pricing-corporate-debt`, March 2002; `rozental-2019-essays-exchange-traded`, September 2019) while noting 2026 WRAP DOI registration; restores the exact Bitcoin Forum Topic 43692 thread title (*Possible way to make a very profitable 50 plus ish attack for pools?*) with ArtForz reply attribution (`#6`–`#14`) in `artforz-2011-bitcoin-timewarp-off-by-one` and `literature/README.md`; and sets `"type": "paper-conference"` across all `126` conference-paper records (`94` Crossref `proceedings-article` including `roughgarden-2021-transaction-fee-mechanism`, `25` Crossref `book-chapter` proceedings papers, `6` archive-DOI conference records, and `1` no-DOI workshop proceedings record). Corpus counts remain unchanged (`1,186` active records; `1,112` screened `M1` records).

## CHG-20261229-003

```yaml
id: "CHG-20261229-003"
date: "2026-12-29"
author: "Ingo Giebel"
category: "docs"
scope:
  - "literature/CHANGELOG.md"
breaking: false
```

Clarifies `CHG-20261228-001` (`4770f56..5402649`): that revision reconciled author names, author lists, and venue-versus-publisher metadata across `281` individual `reference-record` files and corrected the `P/E` and `D/P` valuation-ratio summary in `campbell-1998-valuation-ratios.md` (`282` record files in total); no retracted project phrasing, `literature/README.md` content, or screening total changed in `literature/` during that range.

## CHG-20261229-002

```yaml
id: "CHG-20261229-002"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "literature"
breaking: false
```

Replaces `M3 Out-of-Sample Backtest Harness` with `M3 Historical-Replay Backtest Harness` across all `117` Pillar `P09` records, removes retracted `pre-registered` and `out-of-sample` project phrasing in nine literature notes (`mnih-2015-human-level-control-dqn`, `moody-2001-direct-reinforcement`, `ha-2017-hypernetworks`, `jacobs-1991-adaptive-mixtures-local-experts`, `ba-2016-using-fast-weights`, `fritzke-1994-growing-neural-gas`, `liu-2025-kan-kolmogorov-arnold-networks`, `nie-2023-time-series-64-words-patchtst`, and `giebel-2026-quantitative-risk-assessment`), and reconciles fourteen bibliographic records against primary registries: separates the 2014 University of Oxford doctoral dissertation from `arXiv:1102.1348` in `burgos-2014-computation-greeks-multilevel`, aligns `campbell-1998-valuation-ratios` provenance with the Winter 1998 *Journal of Portfolio Management* article (`10.3905/jpm.24.2.11`) instead of the post-2000 OpenAlex update abstract, reclassifies eleven LIPIcs records previously listing `DROPS` as conference papers with DataCite volume titles, page spans, and publisher (`Schloss Dagstuhl – Leibniz-Zentrum für Informatik`), and reclassifies `hill-2022-reproducibility-simulations-high` as an `ESM 2022` conference paper (`EUROSIS-ETI`, pages `5–9`, `HAL` recorded solely as archive). Corpus counts are unchanged (`1,186` active records; `1,112` screened `M1` records).

## CHG-20261229-001

```yaml
id: "CHG-20261229-001"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "literature/carandini-2012-normalization.md"
breaking: false
```

Updates the Round 20 project-use note in `carandini-2012-normalization.md` to state the empirical 32-tick settling and saturating-divisive-normalization speed comparison from `ablation20.json` without crediting normalization for 100% settling.

## CHG-20261228-001

```yaml
id: "CHG-20261228-001"
date: "2026-12-28"
author: "Ingo Giebel"
category: "fix"
scope:
  - "literature"
breaking: false
```

Corrects bibliographic metadata, identifiers and source descriptions across the register and reconciles the screening totals and references with the manuscript.

## CHG-20261227-005

```yaml
id: "CHG-20261227-005"
date: "2026-12-27"
author: "Ingo Giebel"
category: "changed"
scope:
  - "literature"
breaking: false
```

Executes review cleanup (`D-07` Option A): prefixes all `1,094` repeated topic-level pillar paragraphs as `Topic inclusion rationale (pillar scope, not an individual claim of this source)`; removes `49` uncited off-domain keyword collisions (`1,161 -> 1,112` screened `M1` records); adds `15` registry-verified curated post-`M1` records (`48` curated post-`M1` records tracked separately from `1,112` `M1` records and `26` seeded standards = `1,186` active records); discloses the `1,200`-character upstream registry abstract preview truncation (`493` originally admitted, `460` remaining); normalizes `16` remaining `Scholarly Publication` placeholder venues, mangled author names (`Steele Jr.`, `Huanliang Xiong`, `Devansh Reddy`, `Olena Melnikov`, `Oleksiy V. Klymenko`, `Anastasiia Smirnova`, `Mykhailo Kuzheliev`, `Thomas Hardjono`, `Bank for International Settlements`), working-paper-versus-journal-DOI years (`Shleifer 1997`, `Ben-David 2018`, `Saltelli 2010`, `Gourio 2013`, `Kasahara 2019`, `Grunspan 2018`, `Angeris 2025`), and `F-40` bibliography records (complete `26`-author list on `page-2021-prisma-2020-statement`, `BIP 54` `2025-04-11`, exact SEC Release `34-103571` title, and `6` volume publication years); and updates `zhang-2020-deep-learning-portfolio-optimization`, `watkins-1992-q-learning`, `kupiec-1995-techniques-verifying-accuracy`, `acerbi-2014-backtesting-expected-shortfall`, and [README](README.md) (`0.6.0`).

## CHG-20261227-004

```yaml
id: "CHG-20261227-004"
date: "2026-12-27"
author: "Ingo Giebel"
category: "added"
scope:
  - "literature/almeida-1989-feedback.md"
  - "literature/ba-2016-using-fast-weights.md"
  - "literature/bai-2018-empirical-evaluation-tcn.md"
  - "literature/bai-2019-deep-equilibrium.md"
  - "literature/carandini-2012-normalization.md"
  - "literature/fritzke-1994-growing-neural-gas.md"
  - "literature/gu-2020-empirical-asset-pricing-ml.md"
  - "literature/ha-2017-hypernetworks.md"
  - "literature/he-2016-deep-residual-learning.md"
  - "literature/heeger-1992-normalization.md"
  - "literature/hochreiter-1997-long-short-term-memory.md"
  - "literature/hopfield-1982-neural-networks.md"
  - "literature/hopfield-1984-graded-response.md"
  - "literature/jacobs-1991-adaptive-mixtures-local-experts.md"
  - "literature/kipf-2017-semi-supervised-gcn.md"
  - "literature/kohonen-1982-self-organized-feature-maps.md"
  - "literature/lecun-1998-gradient-based-learning.md"
  - "literature/lillicrap-2016-feedback-alignment.md"
  - "literature/liu-2025-kan-kolmogorov-arnold-networks.md"
  - "literature/mcclelland-1995-complementary-learning.md"
  - "literature/mnih-2015-human-level-control-dqn.md"
  - "literature/moody-2001-direct-reinforcement.md"
  - "literature/nie-2023-time-series-64-words-patchtst.md"
  - "literature/oja-1982-simplified-neuron-pca.md"
  - "literature/pineda-1987-recurrent.md"
  - "literature/rumelhart-1986-backpropagating-errors.md"
  - "literature/shazeer-2017-sparsely-gated-moe.md"
  - "literature/vaswani-2017-attention-is-all-you-need.md"
  - "literature/waibel-1989-time-delay-neural-networks.md"
  - "literature/watkins-1992-q-learning.md"
  - "literature/winston-2020-monotone-equilibrium.md"
  - "literature/zeng-2023-transformers-effective-time-series.md"
  - "literature/zhang-2020-deep-learning-portfolio-optimization.md"
  - "literature/README.md"
breaking: false
```

Registers `33` verified foundational and modern neural-network, equilibrium-attractor, divisive-normalization, sparse-routing, time-series, and direct-reinforcement portfolio-policy prior-art records (`12` Round-20 and direct-policy architectural anchors plus `21` Wave-2 foundational neural-lineage records spanning `1982`–`2025`), verified directly against live `Crossref`, `OpenAlex`, and `arXiv` registries on `2026-12-27` with honest registry-abstract reporting and source-specific methodological boundaries for daily and intraday financial time series, raising `literature/README.md` (`0.5.0`) to `1,220` active reference records (`1,194` domain prior-art records plus `26` engineering specifications).

## CHG-20261227-003

```yaml
id: "CHG-20261227-003"
date: "2026-12-27"
author: "Ingo Giebel"
category: "fix"
scope:
  - "literature/bip-0054-consensus-cleanup.md"
  - "literature/bip-0110-reduced-data-softfork.md"
breaking: false
```

Remediates the two remaining protocol-specification records (`bip-0054-consensus-cleanup` and `bip-0110-reduced-data-softfork`) where shortened internal screening summaries had been stored in `abstract` and described as registry abstract text in Section 3 (*Inspected scope*): clears `abstract` to `null` in the gitignored `literature/downloads/metadata/<slug>.json` files while preserving `curated_note`, updates Section 3 to state the actual verification basis and refreshed metadata snapshot SHA-256 digests, and patch-bumps both records (`0.1.3` and `0.1.4`), completing all `52` abstract-provenance fixes across the register.

## CHG-20261227-002

```yaml
id: "CHG-20261227-002"
date: "2026-12-27"
author: "Ingo Giebel"
category: "fix"
scope:
  - "literature/acerbi-2014-backtesting-expected-shortfall.md"
  - "literature/artforz-2011-bitcoin-timewarp-off-by-one.md"
  - "literature/b10c-2021-miningpool-observer-template-attribution.md"
  - "literature/bernstein-2008-chacha-variant-salsa20.md"
  - "literature/bip-0008-version-bits-lockin-height.md"
  - "literature/bip-0009-version-bits-soft-fork.md"
  - "literature/bip-0022-getblocktemplate-fundamentals.md"
  - "literature/bip-0023-getblocktemplate-pooled-mining.md"
  - "literature/bip-0090-buried-deployments.md"
  - "literature/bip-0091-reduced-threshold-segwit-masf.md"
  - "literature/bip-0094-testnet4.md"
  - "literature/bip-0113-median-time-past.md"
  - "literature/bip-0125-replace-by-fee.md"
  - "literature/bip-0141-segregated-witness.md"
  - "literature/bip-0148-mandatory-activation-segwit-uasf.md"
  - "literature/bip-0310-stratum-version-rolling.md"
  - "literature/bip-0320-version-bits-general-purpose.md"
  - "literature/bip-0331-ancestor-package-relay.md"
  - "literature/bip-0341-taproot-segwit-v1.md"
  - "literature/bip-0343-mandatory-activation-taproot.md"
  - "literature/bip-0431-truc-topology-restrictions.md"
  - "literature/bip-0433-pay-to-anchor.md"
  - "literature/bitcoin-core-2021-v0211-taproot-speedy-trial.md"
  - "literature/bitcoin-core-2024-v28-full-rbf-package-relay.md"
  - "literature/bitcoin-core-pow-cpp-consensus-daa.md"
  - "literature/burley-2020-practical-hash-owen-scrambling.md"
  - "literature/corallo-2018-betterhash-decentralized-mining.md"
  - "literature/donier-2015-million-metaorder-market-impact.md"
  - "literature/heilman-2015-eclipse-attacks-bitcoin-p2p.md"
  - "literature/ieee-2019-std-754-floating-point.md"
  - "literature/law-2015-simulation-modeling-analysis.md"
  - "literature/lewenberg-2015-bitcoin-mining-pools-cooperative.md"
  - "literature/lundeberg-2020-aserti3-2d-exponential-daa.md"
  - "literature/miller-2013-feather-forks-sub50-blacklist.md"
  - "literature/miller-2015-shadow-bitcoin-scalable-simulation.md"
  - "literature/nakamoto-2008-bitcoin-whitepaper.md"
  - "literature/ocean-2024-datum-decentralized-template-protocol.md"
  - "literature/oneill-2014-pcg-family-simple.md"
  - "literature/rizun-2015-transaction-fee-market-without-limit.md"
  - "literature/rodarmor-2024-ordinals-runes-protocol-spec.md"
  - "literature/sec-2024-release-34-99306-spot-btc-etp.md"
  - "literature/sec-2025-release-34-103571-inkind-etp.md"
  - "literature/singh-2024-braidpool-dag-decentralized-pool.md"
  - "literature/sobol-1993-sensitivity-estimates-nonlinear.md"
  - "literature/stratum-v2-job-declaration-spec.md"
  - "literature/stratum-v2-template-distribution-spec.md"
  - "literature/voight-2011-p2pool-decentralized-mining-pool.md"
  - "literature/yaish-2023-correct-cryptocurrency-asic-pricing.md"
  - "literature/zarinelli-2015-beyond-square-root-impact.md"
  - "literature/zawy12-2018-lwma-difficulty-algorithms.md"
breaking: false
```

Remediates all 50 literature records where the internal `curated_note` string was previously stored in the metadata JSON `abstract` field and described as registry abstract text in Section 3 (*Inspected scope*): sets `abstract` to `null` in the gitignored `literature/downloads/metadata/<slug>.json` copies while preserving `curated_note`, updates each record's Section 3 to remove the false registry-abstract character count and state the actual verification basis (keeping all staged local artifact statements and digests intact for the 45 records with local artifacts), updates the recorded metadata JSON SHA-256 digests, and patch-bumps each affected record to `0.1.3`. This covers the 36 flagged specification, disclosure, standard, and monograph records plus 14 additional exact-match records identified across the full 1,161-record metadata scan (all 14 of which also carry staged local artifacts, except `acerbi-2014-backtesting-expected-shortfall` which is metadata-only).

## CHG-20261227-001

```yaml
id: "CHG-20261227-001"
date: "2026-12-27"
author: "Ingo Giebel"
category: "fix"
scope:
  - "literature/arnosti-2022-bitcoin-natural-oligopoly.md"
  - "literature/boyarchenko-2010-valuation-continuously.md"
  - "literature/cheng-2022-lawyer-perspective-payment.md"
  - "literature/gervais-2016-security-performance-proof.md"
  - "literature/higham-2002-accuracy-stability-numerical.md"
  - "literature/jordan-2016-scoringrules-scoring-rules.md"
  - "literature/sun-2026-towards-robust-blockchain.md"
  - "literature/vesel-2019-efficient-computation-sobol.md"
breaking: false
```

Corrects local artifact provenance and edition annotations across eight literature records following a full PDF identity and readability audit: removes false foreign arXiv identifiers and quarantined foreign PDF digests from `boyarchenko-2010-valuation-continuously.md`, `vesel-2019-efficient-computation-sobol.md`, and `cheng-2022-lawyer-perspective-payment.md`; downgrades `sun-2026-towards-robust-blockchain.md` (`type: "thesis"`) and `higham-2002-accuracy-stability-numerical.md` to registry metadata and abstract provenance after quarantining an unextractable PDF and a frontmatter-only preview; and documents exact artifact editions for `gervais-2016-security-performance-proof.md` (ETH Zurich Diss. No. 24057 summary deposit), `jordan-2016-scoringrules-scoring-rules.md` (`type: "software"`, CRAN R package manual), and `arnosti-2022-bitcoin-natural-oligopoly.md` (1-page ITCS 2019 LIPIcs extended abstract).

## CHG-20261213-001

```yaml
id: "CHG-20261213-001"
date: "2026-12-13"
author: "Ingo Giebel"
category: "docs"
scope:
  - "literature/singh-2024-braidpool-dag-decentralized-pool.md"
  - "literature/voight-2011-p2pool-decentralized-mining-pool.md"
breaking: false
```

Replaces the generic quantitative incentive-threshold lead in the two decentralized sharechain pool specification records (`Braidpool` and `P2Pool`) with descriptive protocol-architecture relevance statements (`OI-20261213-01`), leaving all composite scores, tiers, and locally staged artifact digests unchanged.

## CHG-20261212-001

```yaml
id: "CHG-20261212-001"
date: "2026-12-12"
author: "Ingo Giebel"
category: "docs"
scope:
  - "literature/bip-0008-version-bits-lockin-height.md"
  - "literature/bip-0009-version-bits-soft-fork.md"
  - "literature/bip-0022-getblocktemplate-fundamentals.md"
  - "literature/bip-0023-getblocktemplate-pooled-mining.md"
  - "literature/bip-0090-buried-deployments.md"
  - "literature/bip-0091-reduced-threshold-segwit-masf.md"
  - "literature/bip-0110-reduced-data-softfork.md"
  - "literature/bip-0148-mandatory-activation-segwit-uasf.md"
  - "literature/bip-0310-stratum-version-rolling.md"
  - "literature/bip-0320-version-bits-general-purpose.md"
  - "literature/bip-0343-mandatory-activation-taproot.md"
  - "literature/bitcoin-core-2021-v0211-taproot-speedy-trial.md"
  - "literature/corallo-2018-betterhash-decentralized-mining.md"
  - "literature/ocean-2024-datum-decentralized-template-protocol.md"
  - "literature/stratum-v2-job-declaration-spec.md"
  - "literature/stratum-v2-template-distribution-spec.md"
breaking: false
```

Replaces generic quantification claims in 16 pool-protocol and activation records with source-specific statements of relevance. DATUM is a separate alternative to Stratum V2 Job Declaration. No record keys, tier scores, or primary metadata changed.

## CHG-20261209-001

```yaml
id: "CHG-20261209-001"
date: "2026-12-09"
author: "Ingo Giebel"
category: "fix"
scope:
  - "literature/"
  - "concept/PRIOR-ART-EVALUATION.md"
breaking: false
```

Remediated `M1` acceptance-review findings across `literature/` (`0.4.0`): updated `bip-0054-consensus-cleanup.md` (`0.1.2`) from retired `bip-0054.mediawiki` to canonical upstream `bip-0054.md` (`Status: Complete`) and staged its verified `20,191`-byte local specification artifact; expanded `bip-0110-reduced-data-softfork.md` (`0.1.2`) with the complete `NO_TIMEOUT` deployment state machine (`STARTED` epochs `460–476` under `1109/2016`, mandatory bit-4 validity across heights `961,632–963,647` in epoch `477`, `LOCKED_IN` `<= 963,648` in epoch `478`, `ACTIVE` at `965,664`, `EXPIRED` at `1,018,080`, and GBT token `reduced_data`); replaced misfitting pillar templates with `47` bespoke `Source-specific methodological boundary` statements across all normative protocol specifications, consensus C++ implementations and releases, regulatory orders, IEEE/IETF/PRNG standards, security disclosures, and baseline comparators while labeling the `1,114` domain scholarly papers `Pillar methodological boundary`; and removed `11` non-full-text HTML landing, redirect, and anti-bot challenge shells from gitignored `literature/downloads/files/` so local primary full-text counts reflect `624` verified primary artifacts (`588` `%PDF-` PDFs, `33` protocol/code specs, and `3` complete full-text HTML primary documents).

## CHG-20261208-001

```yaml
id: "CHG-20261208-001"
date: "2026-12-08"
author: "Ingo Giebel"
category: "fix"
scope:
  - "literature/"
  - "concept/PRIOR-ART-EVALUATION.md"
breaking: false
```

Remediated the Milestone `M1` prior-art corpus: merged `5` duplicate preprint, working-paper, and conference editions into their canonical archival records (`settlements-2019` into `auer-2022`, `bano-2017` into `bano-2019`, `kucherenko-2015` into `kucherenko-2017`, `alberge-2024` into `alberge-2025`, and `bravo-2020` into the excluded `bravo-2021`), removed `2` duplicate screening-log editions (`eyal-2013`, `scaillet-2003`), and moved `24` out-of-scope records (Internet of Things, smart-grid trading, medical physics, materials, tourism, education, mortality-bond, and bibliographic-stub sources) to `excluded-out-of-scope`, leaving `1,161` evaluated domain records (`1,187` total active records). Made every composite score the exact sum of its four sub-scores and every tier a strict function of the composite score (`Tier S` `>= 83`, `Tier A` `70` to `82`, `Tier B` `58` to `69`, `Tier C` `< 58`) with no overrides (`304` `Tier S`, `747` `Tier A`, `109` `Tier B`, `1` `Tier C`); replaced placeholder citation counts with OpenAlex citation-index counts or an explicit `n/a` count for `44` normative protocol, regulatory, and technical artifacts; set `nir-2018-chacha20-poly1305-ietf` to `usable-verified` and `aggarwal-2019`, `houy-2014`, `rizun-2015`, and `lee-2026` to `usable-preprint-caution`; recorded the peer-reviewed archival venue of `10` arXiv- or SSRN-registered papers; corrected malformed CSL author names (renaming `bredahl-2011-forecasting-oracle-efficient` to `kock-2011-forecasting-oracle-efficient`); added missing DOIs to APA citations; resynchronized the local staging manifest, screening log, and metadata snapshots one-to-one with the records; and updated `literature/README.md` (`0.3.0`).

## CHG-20261207-003

```yaml
id: "CHG-20261207-003"
date: "2026-12-07"
author: "Ingo Giebel"
category: "fix"
scope:
  - "literature/"
breaking: false
```

Added `45` domain prior-art and protocol-specification records spanning asynchronous Nakamoto consensus (`Pass-Seeman-Shelat` EUROCRYPT 2017), DAA control and coin-hopping (`Kraft` 2016, `Meshkov-Chepurnoy-Jansen` 2017, `Aggarwal-Tan` 2019, `ArtForz` 2011, `ASERT` `aserti3-2d`, `LWMA`), P2P eclipse and cooperative pool games (`Heilman et al.` USENIX Security 2015, `Lewenberg et al.` AAMAS 2015, `Miller` 2013 feather-forks), template and soft-fork activation specs (`BIP-22`, `BIP-23`, `BIP-90`, `BIP-91`, `BIP-148`, `BIP-320`, `BIP-343`, Core `v0.21.1` Speedy Trial, Core `v28.0` full-RBF/TRUC/P2A, `0xb10c` template fingerprinting, `P2Pool`, `BetterHash`, `DATUM`, `Braidpool`, `Ordinals`/`Runes`), mining economics and fee markets (`Ma-Gans-Tourky`, `Halaburda-He-Li`, `Scharnowski-Shi`, `Houy` 2014, `Rizun` 2015, `Schar-Thurkauf-Yermack` 2026, `Lee` 2026, `Shao` 2026, `Wright` 2026), and deterministic simulation/RNG engineering (`Bernstein` 2008 ChaCha, `O'Neill` 2014 PCG, `Burley` 2020 hash-based Owen scrambling, `Lewis-Shedler` 1979 thinning, `Asmussen-Glynn` 2007, `Law` 2015, `Shadow-Bitcoin`, `IEEE Std 754-2019`, `Demmel-Nguyen` 2015); upgraded `capponi-2021-proof-work-cryptocurrencies` (`Management Science` 2023) and `sapirshtein-2015-optimal-selfish-mining` (`FC 2016`) to archival DOIs; updated `literature/README.md` (`0.2.2`, `1,216` total active records / `1,190` domain prior-art entries); and staged `646` verified primary downloads (`600` PDFs, `32` specs, `14` HTML snapshots) under gitignored `literature/downloads/`.

## CHG-20261207-002

```yaml
id: "CHG-20261207-002"
date: "2026-12-07"
author: "Ingo Giebel"
category: "fix"
scope:
  - "literature/"
breaking: false
```

Added `34` foundational stochastic, dependent-input Sobol/Shapley, market-impact, Spot Bitcoin ETP regulatory (`SEC Release 34-99306` and `34-103571`), CME crypto-carry, ASIC real-options, ERCOT frequency-regulation, and ES/CPA forecast-evaluation records, deduplicated the NBER working-paper duplicate of `cong-2020-decentralized-mining-centralized`, separated `capponi-2021-proof-work-cryptocurrencies` hardware concentration from `capponi-2022-evolution-blockchain-lit` transaction routing, updated `literature/README.md` (`0.2.1`, `1,171` total active records / `1,145` domain prior-art entries), and staged `614` local primary full-text artifacts under gitignored `literature/downloads/`.

## CHG-20261207-001

```yaml
id: "CHG-20261207-001"
date: "2026-12-07"
author: "Ingo Giebel"
category: "feature"
scope:
  - "literature/"
breaking: false
```

Populated the Milestone `M1` scientific and technical prior-art corpus with `1,140` multi-registry-verified, evaluated `reference-record` entries (`240` `Tier S`, `784` `Tier A`, `115` `Tier B`, `1` `Tier C`, bringing `literature/` to `1,166` total active records across Pillars `P01`–`P10`), updated `literature/README.md` (`0.2.0`), and staged `602` verified primary full-text artifacts (`575` PDFs, `16` protocol/code specs, `11` HTML snapshots) plus `1,140` SHA-256 metadata snapshots locally under gitignored `literature/downloads/`.

## CHG-20261205-001

```yaml
id: "CHG-20261205-001"
date: "2026-12-05"
author: "Ingo Giebel"
category: "structure"
scope:
  - "literature/"
breaking: false
```

Project Scaffolder created the literature register of PoW Security Models from template revision 0.5.4 of standard set 2.0.1.
