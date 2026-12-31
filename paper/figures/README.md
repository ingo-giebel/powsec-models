---
title: "PoW Security Models follow-up study figures"
document_type: "readme"
status: "current"
version: "0.26.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-31"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models follow-up study figures

This directory contains **128 governed vector figure pairs** (SVG and PDF): 124 study plates and four report figures. We preserve `fig1`–`fig4` byte-for-byte as the canonical `powsec-cli backtest` SVG artifacts and their archived vector PDF conversions. The [manuscript](../paper.qmd) embeds 123 `study-*.pdf` files directly, not the four report PDFs. It uses `study-28-headline.pdf` on page 1 instead of the full `study-28-strategies.pdf`, and the paper-sized `study-123-scorecard.pdf` for `#fig-scorecard` instead of `fig2`.

The study plates include 56 neural network field guide plates (`study-62-atlas`–`study-103-atlas` and `study-109-atlas`–`study-122-atlas`, backed by [atlas-specs.json](atlas-specs.json)) and five Round 20 coupled-network plates (`study-104`–`study-108`, backed by [coupled-nn-snapshots.json](coupled-nn-snapshots.json)) for Appendix F. They report historical results, not prospective forecasts. See the [renderer README](../../programs/python/README.md) for reproduction.

## 1. Contents

Table 1 maps each entry of this directory to its responsibility.

**Table 1.** Directory contents. `Entry` links the file, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [inputs](inputs/) | Read-only subset of the sealed `v2.1.0` report with its original manifest (`early-warning-indicators.csv`, `hindcast-daily-summary.csv`, `table3-scorecard.json`), the engine attribution regenerated after review 20261227-01 under the remediated switched-off counterfactuals (`engine-ablation-shapley.csv`, `engine-ablation-coalitions.csv`; section 2), and the results of the forecast comparison (`forecast-comparison.json`), of the forecast models (`forecast-models.json`), of the additional runs of the coupled model (`collapse-causes.json`), and of the tests of networks, other risk models and economic data (`other-models.json`) |
| [fig1-hindcast-trajectories.svg](fig1-hindcast-trajectories.svg) | Canonical vector SVG of Figure 1: realized vs. Regime 2 hindcast hashrate, difficulty, hashprice, and fee revenue (`2026-02-18`--`2026-12-06`, `M=256` paths) |
| [fig1-hindcast-trajectories.pdf](fig1-hindcast-trajectories.pdf) | Vector PDF conversion of Figure 1 in the report archive |
| [fig2-table3-scorecard-comparison.svg](fig2-table3-scorecard-comparison.svg) | Canonical vector SVG of Figure 2: Table 3 `v1.2.0` vs. `v2.0.0` Row 9 RMSE comparison and empirical quantile exceedance rates |
| [fig2-table3-scorecard-comparison.pdf](fig2-table3-scorecard-comparison.pdf) | Vector PDF conversion of Figure 2 in the report archive |
| [fig3-engine-shapley-attribution.svg](fig3-engine-shapley-attribution.svg) | Canonical vector SVG of Figure 3: exact five-engine Shapley vs. leave-one-out attributions (`32` coalitions, `64` paths/coalition) |
| [fig3-engine-shapley-attribution.pdf](fig3-engine-shapley-attribution.pdf) | Vector PDF conversion of Figure 3 in the report archive |
| [fig4-early-warning-timeline.svg](fig4-early-warning-timeline.svg) | Canonical vector SVG of Figure 4: three-pillar operational early-warning timeline (`2026-02-18`--`2026-12-06`) |
| [fig4-early-warning-timeline.pdf](fig4-early-warning-timeline.pdf) | Vector PDF conversion of Figure 4 in the report archive |
| [study-01-overview.pdf](study-01-overview.pdf) | Study plate 1: overview (PDF) |
| [study-01-overview.svg](study-01-overview.svg) | Study plate 1: overview (SVG) |
| [study-02-literature.pdf](study-02-literature.pdf) | Study plate 2: literature (PDF) |
| [study-02-literature.svg](study-02-literature.svg) | Study plate 2: literature (SVG) |
| [study-03-model.pdf](study-03-model.pdf) | Study plate 3: model (PDF) |
| [study-03-model.svg](study-03-model.svg) | Study plate 3: model (SVG) |
| [study-04-epochs.pdf](study-04-epochs.pdf) | Study plate 4: epochs (PDF) |
| [study-04-epochs.svg](study-04-epochs.svg) | Study plate 4: epochs (SVG) |
| [study-05-fleets.pdf](study-05-fleets.pdf) | Study plate 5: fleets (PDF) |
| [study-05-fleets.svg](study-05-fleets.svg) | Study plate 5: fleets (SVG) |
| [study-06-pools.pdf](study-06-pools.pdf) | Study plate 6: pools (PDF) |
| [study-06-pools.svg](study-06-pools.svg) | Study plate 6: pools (SVG) |
| [study-07-fees.pdf](study-07-fees.pdf) | Study plate 7: fees (PDF) |
| [study-07-fees.svg](study-07-fees.svg) | Study plate 7: fees (SVG) |
| [study-08-cascade.pdf](study-08-cascade.pdf) | Study plate 8: cascade (PDF) |
| [study-08-cascade.svg](study-08-cascade.svg) | Study plate 8: cascade (SVG) |
| [study-09-coverage.pdf](study-09-coverage.pdf) | Study plate 9: coverage (PDF) |
| [study-09-coverage.svg](study-09-coverage.svg) | Study plate 9: coverage (SVG) |
| [study-10-evaluation.pdf](study-10-evaluation.pdf) | Study plate 10: evaluation (PDF) |
| [study-10-evaluation.svg](study-10-evaluation.svg) | Study plate 10: evaluation (SVG) |
| [study-11-benchmarks.pdf](study-11-benchmarks.pdf) | Study plate 11: benchmarks (PDF) |
| [study-11-benchmarks.svg](study-11-benchmarks.svg) | Study plate 11: benchmarks (SVG) |
| [study-12-price.pdf](study-12-price.pdf) | Study plate 12: price (PDF) |
| [study-12-price.svg](study-12-price.svg) | Study plate 12: price (SVG) |
| [study-13-network.pdf](study-13-network.pdf) | Study plate 13: network (PDF) |
| [study-13-network.svg](study-13-network.svg) | Study plate 13: network (SVG) |
| [study-14-bins.pdf](study-14-bins.pdf) | Study plate 14: bins (PDF) |
| [study-14-bins.svg](study-14-bins.svg) | Study plate 14: bins (SVG) |
| [study-15-funds.pdf](study-15-funds.pdf) | Study plate 15: funds (PDF) |
| [study-15-funds.svg](study-15-funds.svg) | Study plate 15: funds (SVG) |
| [study-16-attribution.pdf](study-16-attribution.pdf) | Study plate 16: attribution (PDF) |
| [study-16-attribution.svg](study-16-attribution.svg) | Study plate 16: attribution (SVG) |
| [study-17-warnings.pdf](study-17-warnings.pdf) | Study plate 17: warnings (PDF) |
| [study-17-warnings.svg](study-17-warnings.svg) | Study plate 17: warnings (SVG) |
| [study-18-limits.pdf](study-18-limits.pdf) | Study plate 18: limits (PDF) |
| [study-18-limits.svg](study-18-limits.svg) | Study plate 18: limits (SVG) |
| [study-19-findings.pdf](study-19-findings.pdf) | Study plate 19: findings (PDF) |
| [study-19-findings.svg](study-19-findings.svg) | Study plate 19: findings (SVG) |
| [study-20-forecasts.pdf](study-20-forecasts.pdf) | Study plate 20: forecasts (PDF) |
| [study-20-forecasts.svg](study-20-forecasts.svg) | Study plate 20: forecasts (SVG) |
| [study-21-risk.pdf](study-21-risk.pdf) | Study plate 21: risk (PDF) |
| [study-21-risk.svg](study-21-risk.svg) | Study plate 21: risk (SVG) |
| [study-22-adjustment.pdf](study-22-adjustment.pdf) | Study plate 22: adjustment (PDF) |
| [study-22-adjustment.svg](study-22-adjustment.svg) | Study plate 22: adjustment (SVG) |
| [study-23-year.pdf](study-23-year.pdf) | Study plate 23: year (PDF) |
| [study-23-year.svg](study-23-year.svg) | Study plate 23: year (SVG) |
| [study-24-families.pdf](study-24-families.pdf) | Study plate 24: families (PDF) |
| [study-24-families.svg](study-24-families.svg) | Study plate 24: families (SVG) |
| [study-25-reach.pdf](study-25-reach.pdf) | Study plate 25: reach (PDF) |
| [study-25-reach.svg](study-25-reach.svg) | Study plate 25: reach (SVG) |
| [study-26-causes.pdf](study-26-causes.pdf) | Study plate 26: causes (PDF) |
| [study-26-causes.svg](study-26-causes.svg) | Study plate 26: causes (SVG) |
| [study-27-others.pdf](study-27-others.pdf) | Study plate 27: others (PDF) |
| [study-27-others.svg](study-27-others.svg) | Study plate 27: others (SVG) |
| [study-28-headline.pdf](study-28-headline.pdf) | Study plate 28: compact title-page comparison of strategies (PDF) |
| [study-28-headline.svg](study-28-headline.svg) | Study plate 28: compact title-page comparison of strategies (SVG) |
| [study-28-strategies.pdf](study-28-strategies.pdf) | Study plate 28: strategies (PDF) |
| [study-28-strategies.svg](study-28-strategies.svg) | Study plate 28: strategies (SVG) |
| [study-29-chance.pdf](study-29-chance.pdf) | Study plate 29: daily calls against chance (PDF) |
| [study-29-chance.svg](study-29-chance.svg) | Study plate 29: daily calls against chance (SVG) |
| [study-30-crude.pdf](study-30-crude.pdf) | Study plate 30: crude rules (PDF) |
| [study-30-crude.svg](study-30-crude.svg) | Study plate 30: crude rules (SVG) |
| [study-31-settings.pdf](study-31-settings.pdf) | Study plate 31: settings of the rule (PDF) |
| [study-31-settings.svg](study-31-settings.svg) | Study plate 31: settings of the rule (SVG) |
| [study-32-designs.pdf](study-32-designs.pdf) | Study plate 32: networks in the strategies (PDF) |
| [study-32-designs.svg](study-32-designs.svg) | Study plate 32: networks in the strategies (SVG) |
| [study-33-swingnets.pdf](study-33-swingnets.pdf) | Study plate 33: networks for price swings (PDF) |
| [study-33-swingnets.svg](study-33-swingnets.svg) | Study plate 33: networks for price swings (SVG) |
| [study-34-matrix.pdf](study-34-matrix.pdf) | Study plate 34: decision matrix (PDF) |
| [study-34-matrix.svg](study-34-matrix.svg) | Study plate 34: decision matrix (SVG) |
| [study-35-leading.pdf](study-35-leading.pdf) | Study plate 35: leading model (PDF) |
| [study-35-leading.svg](study-35-leading.svg) | Study plate 35: leading model (SVG) |
| [study-36-bubble.pdf](study-36-bubble.pdf) | Study plate 36: bubble network (PDF) |
| [study-36-bubble.svg](study-36-bubble.svg) | Study plate 36: bubble network (SVG) |
| [study-37-rhythm.pdf](study-37-rhythm.pdf) | Study plate 37: learned rhythm (PDF) |
| [study-37-rhythm.svg](study-37-rhythm.svg) | Study plate 37: learned rhythm (SVG) |
| [study-38-classic.pdf](study-38-classic.pdf) | Study plate 38: three further models (PDF) |
| [study-38-classic.svg](study-38-classic.svg) | Study plate 38: three further models (SVG) |
| [study-39-worth.pdf](study-39-worth.pdf) | Study plate 39: value of the calls (PDF) |
| [study-39-worth.svg](study-39-worth.svg) | Study plate 39: value of the calls (SVG) |
| [study-40-joint.pdf](study-40-joint.pdf) | Study plate 40: joint model (PDF) |
| [study-40-joint.svg](study-40-joint.svg) | Study plate 40: joint model (SVG) |
| [study-41-skill.pdf](study-41-skill.pdf) | Study plate 41: skill of a forecast (PDF) |
| [study-41-skill.svg](study-41-skill.svg) | Study plate 41: skill of a forecast (SVG) |
| [study-42-storm.pdf](study-42-storm.pdf) | Study plate 42: recognizing great falls and limiting losses (PDF) |
| [study-42-storm.svg](study-42-storm.svg) | Study plate 42: recognizing great falls and limiting losses (SVG) |
| [study-43-survivors.pdf](study-43-survivors.pdf) | Study plate 43: coins that failed (PDF) |
| [study-43-survivors.svg](study-43-survivors.svg) | Study plate 43: coins that failed (SVG) |
| [study-44-stormnet.pdf](study-44-stormnet.pdf) | Study plate 44: storm network (PDF) |
| [study-44-stormnet.svg](study-44-stormnet.svg) | Study plate 44: storm network (SVG) |
| [study-45-atlas.pdf](study-45-atlas.pdf) | Study plate 45: map of all approaches (PDF) |
| [study-45-atlas.svg](study-45-atlas.svg) | Study plate 45: map of all approaches (SVG) |
| [study-46-blockchain.pdf](study-46-blockchain.pdf) | Study plate 46: how Bitcoin works (PDF) |
| [study-46-blockchain.svg](study-46-blockchain.svg) | Study plate 46: how Bitcoin works (SVG) |
| [study-47-growth.pdf](study-47-growth.pdf) | Study plate 47: returns (PDF) |
| [study-47-growth.svg](study-47-growth.svg) | Study plate 47: returns (SVG) |
| [study-48-danger.pdf](study-48-danger.pdf) | Study plate 48: measures of risk (PDF) |
| [study-48-danger.svg](study-48-danger.svg) | Study plate 48: measures of risk (SVG) |
| [study-49-rules.pdf](study-49-rules.pdf) | Study plate 49: classical strategies (PDF) |
| [study-49-rules.svg](study-49-rules.svg) | Study plate 49: classical strategies (SVG) |
| [study-50-learning.pdf](study-50-learning.pdf) | Study plate 50: regression and trees (PDF) |
| [study-50-learning.svg](study-50-learning.svg) | Study plate 50: regression and trees (SVG) |
| [study-51-textnets.pdf](study-51-textnets.pdf) | Study plate 51: neural networks (PDF) |
| [study-51-textnets.svg](study-51-textnets.svg) | Study plate 51: neural networks (SVG) |
| [study-52-honesty.pdf](study-52-honesty.pdf) | Study plate 52: honest tests (PDF) |
| [study-52-honesty.svg](study-52-honesty.svg) | Study plate 52: honest tests (SVG) |
| [study-53-century.pdf](study-53-century.pdf) | Study plate 53: a century of falls (PDF) |
| [study-53-century.svg](study-53-century.svg) | Study plate 53: a century of falls (SVG) |
| [study-54-tennets.pdf](study-54-tennets.pdf) | Study plate 54: eight kinds of networks (PDF) |
| [study-54-tennets.svg](study-54-tennets.svg) | Study plate 54: eight kinds of networks (SVG) |
| [study-55-sharealarm.pdf](study-55-sharealarm.pdf) | Study plate 55: recognizing collapses of shares and limiting losses (PDF) |
| [study-55-sharealarm.svg](study-55-sharealarm.svg) | Study plate 55: recognizing collapses of shares and limiting losses (SVG) |
| [study-56-rebuilt.pdf](study-56-rebuilt.pdf) | Study plate 56: networks before and after they rebuilt themselves (PDF) |
| [study-56-rebuilt.svg](study-56-rebuilt.svg) | Study plate 56: networks before and after they rebuilt themselves (SVG) |
| [study-57-tops.pdf](study-57-tops.pdf) | Study plate 57: alarms around six collapses (PDF) |
| [study-57-tops.svg](study-57-tops.svg) | Study plate 57: alarms around six collapses (SVG) |
| [study-58-macro.pdf](study-58-macro.pdf) | Study plate 58: exogenous macro-credit detection and drawdown vs. growth on 12 untouched countries (PDF) |
| [study-58-macro.svg](study-58-macro.svg) | Study plate 58: exogenous macro-credit detection and drawdown vs. growth on 12 untouched countries (SVG) |
| [study-59-regimes.pdf](study-59-regimes.pdf) | Study plate 59: US validation decades, post-1989 generalization panels, and eight retrospective peak diagnostics (PDF) |
| [study-59-regimes.svg](study-59-regimes.svg) | Study plate 59: US validation decades, post-1989 generalization panels, and eight retrospective peak diagnostics (SVG) |
| [study-60-simrepair.pdf](study-60-simrepair.pdf) | Study plate 60: Round 14 diagnostic `2 x 2` + `10,000`-path `r2` comparison of Spot ETF custody and active hashrate collapse (PDF) |
| [study-60-simrepair.svg](study-60-simrepair.svg) | Study plate 60: Round 14 diagnostic `2 x 2` + `10,000`-path `r2` comparison of Spot ETF custody and active hashrate collapse (SVG) |
| [study-61-holdout.pdf](study-61-holdout.pdf) | Study plate 61: Round 14 untouched December 7–24, 2026 post-`M3` holdout trajectories and 4-channel RMSE ratios vs. persistence (PDF) |
| [study-61-holdout.svg](study-61-holdout.svg) | Study plate 61: Round 14 untouched December 7–24, 2026 post-`M3` holdout trajectories and 4-channel RMSE ratios vs. persistence (SVG) |
| [study-104-coupled-mechanism.pdf](study-104-coupled-mechanism.pdf) | Study plate 104: Round 20 safe-Rust coupled cyclic dual-network architecture, causal clocks, L2-resident CSR core, and settling/audit/plasticity blocks (PDF) |
| [study-104-coupled-mechanism.svg](study-104-coupled-mechanism.svg) | Study plate 104: Round 20 safe-Rust coupled cyclic dual-network architecture, causal clocks, L2-resident CSR core, and settling/audit/plasticity blocks (SVG) |
| [study-105-coupled-settling.pdf](study-105-coupled-settling.pdf) | Study plate 105: Round 20 divisive gain curves, test-time settling ticks and Almeida–Pineda cosine alignment, and 16 MiB L2 working-set footprint (PDF) |
| [study-105-coupled-settling.svg](study-105-coupled-settling.svg) | Study plate 105: Round 20 divisive gain curves, test-time settling ticks and Almeida–Pineda cosine alignment, and 16 MiB L2 working-set footprint (SVG) |
| [study-106-coupled-diagnostics.pdf](study-106-coupled-diagnostics.pdf) | Study plate 106: Round 20 empirical falsification on `2020–2026` (permuted targets and mask+age+source-ID controls) and `F1`–`F4` to `R1`–`R4` redesign roadmap (PDF) |
| [study-106-coupled-diagnostics.svg](study-106-coupled-diagnostics.svg) | Study plate 106: Round 20 empirical falsification on `2020–2026` (permuted targets and mask+age+source-ID controls) and `F1`–`F4` to `R1`–`R4` redesign roadmap (SVG) |
| [study-107-coupled-nn1-architecture.pdf](study-107-coupled-nn1-architecture.pdf) | Study plate 107: Round 20 concrete `Cycle 0` vs. `Cycle 4` architecture, synapse ledger, and metadata drive concentration of sensory attractor `NN1` (PDF) |
| [study-107-coupled-nn1-architecture.svg](study-107-coupled-nn1-architecture.svg) | Study plate 107: Round 20 concrete `Cycle 0` vs. `Cycle 4` architecture, synapse ledger, and metadata drive concentration of sensory attractor `NN1` (SVG) |
| [study-108-coupled-nn2-architecture.pdf](study-108-coupled-nn2-architecture.pdf) | Study plate 108: Round 20 concrete `Cycle 0` vs. `Cycle 4` architecture, decision-margin bottleneck, and readout weights of policy attractor `NN2` (PDF) |
| [study-108-coupled-nn2-architecture.svg](study-108-coupled-nn2-architecture.svg) | Study plate 108: Round 20 concrete `Cycle 0` vs. `Cycle 4` architecture, decision-margin bottleneck, and readout weights of policy attractor `NN2` (SVG) |
| [study-123-scorecard.pdf](study-123-scorecard.pdf) | Study plate 123: paper-sized replay scorecard (PDF) |
| [study-123-scorecard.svg](study-123-scorecard.svg) | Study plate 123: paper-sized replay scorecard (SVG) |
| [atlas-starts.npz](inputs/atlas-starts.npz) | Untrained starting arrays and parameter counts for the field guide (Section 6) |
| [atlas-specs.json](atlas-specs.json) | Machine-readable five-column Architecture Passport, initial/trained panel evidence, and historical holdout test metrics for all 56 Field Guide plates (`study-62-atlas`–`study-103-atlas`, `study-109-atlas`–`study-122-atlas`) |
| [coupled-nn-snapshots.json](coupled-nn-snapshots.json) | Safe-Rust `Cycle 0`, `Cycle 4`, and post-2026 architecture snapshot receipt for `NN1` and `NN2` emitted by `powsec-cli coupled-nn --snapshots-out` |
| [CHANGELOG](CHANGELOG.md) | Structured record of changes in this directory |

## 2. Provenance and Conversion

Each `fig1`–`fig4` report PDF is rendered from its sibling `.svg` using `rsvg-convert`; the SHA-256 digests below authenticate the canonical `.svg` files only, because PDF creation metadata, host font resolution, and `librsvg`/Cairo versions can affect rendered `.pdf` byte streams:

```sh
for src in fig*.svg; do rsvg-convert -f pdf -o "${src%.svg}.pdf" "$src"; done
```

The canonical SVGs use the reference target `aarch64-apple-darwin` and seed `2026021700000000000000000000000000000000000000000000000000000001`. `fig1` is seal-free. For `fig2` (scorecard), `fig3` (attribution), and `fig4` (early warning), read the embedded report seals in that order: `powsec-cli` `2.1.0` produced `a8cd8c00ce5d`, `3f1cbf4c1e49`, and `0e0e9e54b7d6`; the release candidate `powsec-cli` `2.2.0` produced `d8aba67cd7a8`, `f0949d93bdd6`, and `a93584a2c36e`. The candidate is not tagged and not accepted as of the edition date. The regenerated `fig2`, `fig3`, and `fig4` carry these three seals. The SHA-256 digests below cover the SVG files themselves:

- `fig1-hindcast-trajectories.svg`: `9b1214e5a715ef99fdb27eaf9bec654b6c5f2a16764feda8cba5c9e19a3ac63e`
- `fig2-table3-scorecard-comparison.svg`: `74f4b27a5ce38fbf802703498eb92a6f1ad563b9f297254b174961c3630c08aa`
- `fig3-engine-shapley-attribution.svg`: `d4e5a9c586d4ef03470e20bfab8db68356644f88df5fd2f6b4edaabca3d1aae8`
- `fig4-early-warning-timeline.svg`: `d2c21dc7eafdc11c83b21b8c9a1718cca8647ed7b601f214a75801089c93e378`

The `inputs` manifest `backtest-manifest.json` (`d93d43a90491…`) is the frozen `v2.1.0` receipt and still authenticates every all-links-on input (`early-warning-indicators.csv`, `hindcast-daily-summary.csv`, `table3-scorecard.json`). After review 20261227-01 the switched-off counterfactuals were remediated: the continuous difficulty proxy of the switched-off block-production link is anchored at the equilibrium hashrate implied by the opening difficulty (`900.97 EH/s`), and the switched-off fee link keeps the physical memory-pool cap while holding the clearing fee at its initial February 17 level. `engine-ablation-shapley.csv` and the new `engine-ablation-coalitions.csv` therefore come from a `powsec-cli` `2.2.0-alpha.1` replay whose `all_enabled_mean` values equal the `v2.1.0` values; their SHA-256 digests are `85c545e71b74e959cffdbe3096b950b6910b758ac4b7ccc744cbfa4624b725ed` and `0562878c81ae6961128e25a2e27d53926a220cf143625e3bcc87b45166f90e3d`, pinned in `programs/python/figures.py` and checked against a fresh replay by `release_seal_gate.rs` rather than by the frozen manifest.

From the repository root, run `programs/rust/target/release/powsec-cli backtest --backtest-policy configuration/backtest-policy.json --output-dir replay` with a fresh output directory to write both attribution CSVs. `engine-ablation-coalitions.csv` is derived from the sealed `engine-ablation-shapley.json` and published alongside the 11 manifest entries without changing `backtest-manifest.json`.

## 3. Messages and proposed captions

Use the bold sentence as the one-line message and the start of the caption. The study covers February 18 through December 6, 2026, unless noted. The PDF and SVG in each pair contain the same marks. The first four `fig` pairs above are separate historical outputs; the conversion command in section 2 applies only to those pairs.

### 3.1 Overview

**Bitcoin lost half its peak value, but mining difficulty ended higher.** Difficulty measures the work required to find a block. Hashprice, expected daily mining revenue per unit of computing power, tracked the price more closely. Each series starts at 100 on February 17. The dotted vertical line marks July 22, the low in estimated computing power, which is not plotted.

### 3.2 Literature

**Four research strands leave one shared question open.** The review screened 2,628 distinct works and included 1,112 after excluding 73 out-of-scope and 1,443 lower-priority works. The schematic groups recurring questions rather than assigning each study to exactly one category.

### 3.3 Model

**A price shock can change both mining activity and the next round of selling.** Each numbered component, or engine, represents one mechanism. Arrows trace selected directions of influence, not their strength. The external driver supplies the Bitcoin and equity shocks, which also reach the miners directly.

### 3.4 Epochs

**Nine of 21 completed periods led to lower difficulty.** Each epoch spans 2,016 blocks. The upper panel compares elapsed time with the 14-day target. The lower panel shows the next retarget, the change in difficulty at the boundary. The first epoch began before the cutoff.

### 3.5 Fleets

**The December 5 close fell below all four modeled shutdown thresholds.** Dashed lines hold December 5 difficulty and fees fixed and vary only the price. For the hydro and AI fleets, the threshold is the payment for switching off; dotted lines show their electricity cost alone, and the hydro fleet's lies below the December 5 close. None of the lines is a full cost or a historical daily threshold. AI sites also serve artificial intelligence customers.

### 3.6 Pools

**Two or three owner groups accounted for at least 51% of attributed blocks on any given day.** The upper panel bounds concentration under different assignments of unattributed blocks. The lower panel gives the share of days in each month on which two entities were enough. February and December are partial months. Block attribution does not establish common control of transaction selection.

### 3.7 Fees

**At the queue limit, the fee formula gives about 17,700 satoshis per virtual byte; observed daily medians never exceeded 5.5.** The curve is the frozen rule, not a fit. One usable block excludes reserved space. The band compares daily medians with a closing rate, which are not identical measurements.

### 3.8 Liquidity

**The modeled funds can sell but cannot attract fresh inflows.** The schematic shows how losses can trigger redemptions, add sell orders and deepen price losses. The loop weakens as funds run out of Bitcoin.

### 3.9 Data

**The cutoff separates what was available in February from later observations.** Marks show dates of available records, not continuous trading or complete fields. Corporate disclosures enter on acceptance and futures positions on release, not on the dates they describe. The dashed line marks February 17.

### 3.10 Evaluation

**Four tests answer different questions.** The frozen grids test static relationships. The historical replay uses observed equity returns and cannot serve as a prospective forecast. Switching links on and off under the same shocks shows their contribution inside the model. The forecast models are judged on years that were not used to choose them.

### 3.11 Benchmarks

**Simple benchmarks usually had smaller errors.** Root mean squared error (RMSE) measures the typical size of a miss, giving larger misses more weight. A ratio above one favors the simple benchmark. The simple rule wins ten of the eleven rows above the dotted line. The fee rate lies outside the scale. Epoch length covers 19 matched epochs. The last four rows compare difficulty ratios by price bin. The prior year uses 365 days ending February 17.

### 3.12 Price

**The observed price finished well above the simulated range shown.** The line and band summarize the daily median and 5th to 95th percentiles across 256 historical replays. The December 6 close was $46,391, versus a median of $10,340. The band is not a forecast interval.

### 3.13 Network

**Median active computing power reached zero in the model, not on the network.** The median remained zero at daily closes from May 30, and the 95th percentile from November 5. Difficulty barely moved in the median replay. Daily percentiles do not prove a continuous halt on every path. EH/s means quintillions of hashes per second.

### 3.14 Price bins

**The new curve improved on the old one, but a constant was competitive.** Each marker is a mean difficulty relative to February 17 within a $5,000 price interval. The lower row counts observed days. Only one observed close supports the lowest bin. The prior-year line uses no evaluation days.

### 3.15 Funds

**The model almost emptied the funds while real holdings fell much less.** The upper panel adds reported net flows to the opening spot exchange-traded fund balance and compares it with mean simulated balances at nine 30-day endpoints. The model series ends November 14, not December 6. The bars pair calendar-month net flows with Bitcoin returns. February and December are partial months.

### 3.16 Attribution

**The five links deepened the simulated price fall, but mining power also dropped sharply without them.** The upper panels show levels with all links off and on. The lower panels show Shapley values, which average the effect of adding a link across all possible orders. The mining panels show the lowest point of each path, not how long a shutdown lasts. Withdrawals triggered by falling prices and forced miner sales stay active in every combination. Attribution depends on the calibration and switches used.

### 3.17 Warnings

**Slow blocks warned of lower difficulty more reliably than the combined signal warned of price drops.** Recall counts the share of events flagged. The false-alarm rate counts the share of nonevents flagged. The diagonal marks equal rates. The panels separate advance alerts from same-period detection. Each point tests its own target; only the price-drop points score Bitcoin losses directly.

### 3.18 Limits

**The model tests mechanisms, not a future price.** Each row pairs a modeled feature with a question it cannot settle. In particular, observed block shares cannot identify every actor choosing transactions, and a redemption rule cannot describe fund purchases.

### 3.19 Findings

**The modeled shutdown thresholds were not a price floor, and the simulated sell-off was exaggerated.** Estimated mining power stayed high below those thresholds. Same-session flows did not establish a leading price signal. Slower blocks provided an operational warning, not a price target.

### 3.20 Reach

**The data do not show where the forecasts stop working.** Each model keeps one form while the horizon grows from one to 60 days. Filled circles mark gains that stay above zero in the 95% band over all horizons. The years were used before, so the plate describes and does not confirm.

### 3.21 Causes

**Two kinds of sales cause the simulated collapse together.** Each bar shows the median price on December 6 after one change to the simulation, with the original random numbers. Black lines show the range over six sets of random numbers. The runs were made after the test. They explain the simulation, not the real price.

### 3.22 Others

**More data and other methods did not reliably beat what we had.** Each colored mark is one test of a neural network, another risk model or a set of economic data on 2020 to December 2026. None passed. Triangles use today's versions of the economic series with the usual release delays. Diamonds are separate fits that also see the values of the coming days, which is possible only in hindsight; they do not show when information arrives.

### 3.23 Strategies

**In hindsight, strategies based on forecasts ended far above holding bitcoin.** Each line shows what $100,000 of January 2, 2020 became, on a logarithmic scale, with trading costs and without taxes. The shaded spans mark the two falls that made most of the lead. All years were known when the models were built, so the plate describes the past and proves no skill. The halving clock is a crude calendar rule: out of bitcoin from 18 to 30 months after each halving. Triangles mark the four calls of the leading model, the shaded band holds 90% of random strategies. The curves come from [curves10.json](../../research/round-10-strategy/curves10.json).

The compact title-page pair [study-28-headline.pdf](study-28-headline.pdf) and [study-28-headline.svg](study-28-headline.svg) shows the comparison against holding bitcoin, the halving clock and a band containing 90% of random strategies. The full `study-28-strategies` pair remains available separately.

### 3.24 Chance

**No strategy calls reliably better than chance.** Dots show the share of right daily calls and the advantage of the called asset over the average of three. Bars show the middle 90% of the same calls moved in time. A dot inside its bar is what chance would often give.

### 3.25 Crude rules

**One rule without a model beats most strategies.** Dots show the end value of $100,000 with the usual numbers of each rule, bars the range when these numbers are varied.

### 3.26 Settings

**The learned rhythm hardly depends on our numbers, the other models do.** Each dot is one of 75 settings of horizon, required lead and frequency of decisions; the red one is ours.

### 3.27 Networks in the strategies

**Every design is drawn with its exact layers.** Blue marks the network, green the statistical partner, red the place where they meet. The amount is the end value of $100,000.

### 3.28 Networks for price swings

**These networks forecast the size of a move, not its direction.** The amount shows the strategy with the learned rhythm and the swing forecast of the network.

### 3.29 Decision matrix

**Two forecasts and the present holding give one action.** Dots show the forecasts of the leading model since 2020.

### 3.30 Leading model

**A rhythm and a network each give the chances of seven outcomes.** Their average leads to the decision.

### 3.31 Bubble network

**Every unit and connection is drawn.** The boxes below show the three steps of training.

### 3.32 Learned rhythm

**The wave is calculated only from prices known on each day.** Red marks times in which the model expects less than usual.

### 3.33 Three further models

**Each model is drawn from its inputs to its forecast.** The amount is the end value of $100,000.

### 3.34 Value of the calls

**Most models beat most random strategies.** Bars hold 90% of 10,000 random strategies that change their asset as often as the model; the scale counts doublings against holding bitcoin.

### 3.35 Joint model

**Bitcoin only if neither part warns.** The bars show what the joint model and its two parts held on every day; dotted lines mark the two falls of 30% within a week.

### 3.36 Skill of a forecast

**A forecast must be fairly good before it is worth money, and a proof takes years.** The line shows the median of 400 made-up forecasters for each quality, dots our models. The right part gives the time until chance can be excluded.

### 3.37 Recognizing great falls

**Our rhythm-free price network did not beat chance on 483 coins.** Left: area under the ROC curve with 95% range; right: largest fall (converted from mean log drawdown across 98 markets) against a constant share.

### 3.38 Coins that failed

**The median coin lost 87%.** Red bars mark histories that ended early. The right part compares two strategies with five survivors and with all 551 eligible coins.

### 3.39 Storm network

**From the price to the chance of a great fall to the share held.** Changes smaller than 20 percentage points are ignored.

### 3.40 Textbook

**Eight plates explain the ideas behind all approaches:** a map, Bitcoin, returns, risk, classical strategies, learning from data, neural networks and honest tests. Prices and results are real; the examples for regression, trees, one unit and overfitting are made up.

### 3.41 A century of falls

**Falls are normal, and wild times are dangerous without paying more.** Top: distance of US shares from their last high. Bottom: share of days followed by a fall of 10% within three months, and average return, by the swing of the days before.

### 3.42 Kinds of networks

**Eight schematic drawings.** They show networks with memory, networks that change their structure, a graph network and training on artificial crashes.

### 3.43 Alarms for shares

**All models are better than chance, none is clearly better than the swing.** Left: area under the ROC curve with 95% range; right: largest fall against a constant share.

### 3.44 Networks that rebuilt themselves

**Real networks, trained for 2025.** Left: connections of the first layer before and after training; right: all connections of one bred network that carry something.

### 3.45 Alarms around six collapses

**At the high, almost all networks stood below the pooled US training rate.** Each dot is one of ten networks.

### 3.46 Replay scorecard

**The reduction in difficulty error depends on the starting prices.** [study-123-scorecard.pdf](study-123-scorecard.pdf) and [study-123-scorecard.svg](study-123-scorecard.svg) compare the row R9 errors and show how often observations exceeded the simulated quantiles. The paper-sized version omits the report’s “Figure 2” heading so the manuscript supplies its own number and caption.

## 4. Numerical provenance

Table 2 identifies every data source. The [inputs](inputs/) directory holds the original report manifest and only the four files the renderer consumes. The manifest also lists files not copied here. The renderer verifies each consumed file against its entry. Repository observations come from [data](../../data/README.md). Static labels and diagram parameters describe the frozen study, not additional fitted inputs.

**Table 2.** Plate provenance. `Plate` gives the sequence number, `Source` the file or record, and `Transformation` the plotted quantity.

| Plate | Source | Transformation |
|---|---|---|
| 1 | `hindcast-daily-summary.csv`, spot and chain snapshots | Divide by Feb 17 levels. Base hashprice = price × (subsidy + fee per block) × 86,400 × 10¹⁵ / (difficulty × 2³²). |
| 2 | [paper.qmd](../paper.qmd), literature screening | Record, unique and included counts; qualitative grouping. |
| 3, 8, 10, 18 | [paper.qmd](../paper.qmd), model and methods | Selected links, omissions and five binary switches (32 combinations). |
| 4 | `btc-consensus-epochs`, scorecard R3 | Epochs 464–484; elapsed seconds / 86,400 and following difficulty change in percent. |
| 5 | Daily summary and [February scenario](../../configuration/ex-ante-bitcoin-20260217.json) | Dec 5 price × threshold / hashprice. Threshold = 0.024 × joules per terahash × rate (55, 52, 47, 64 USD/MWh). The first two rates are payments for switching off; the electricity prices of these fleets are 36 and 46 USD/MWh (dotted lines). |
| 6 | `mining-pools-and-bip110` | Daily entity concentration bounds; monthly share of days with `entity_nakamoto_coefficient_51` equal to 2. |
| 7 | February scenario, `engine4_fee_thermostat`; chain snapshot | Floor 1 plus reference 8 times backlog to power 1.35, up to the queue limit of 1.2 × 10⁹ weight units. Band: range of `median_feerate_sat_per_vb`. |
| 9 | Seven evaluation snapshots in `data/` | Record dates from `as_of_utc` or `effective_released_utc`; calendar rows include market closures. |
| 11 | `table3-scorecard.json`, R1–R8 | Divide reported RMSE by fixed-origin RMSE. Use final pre-cutoff values, a 14-day target or zero as labeled. Exclude missing sessions. |
| 11 | `public-miners-filings`, [score definitions](../../configuration/backtest-policy.json) | R5 uses equal-weight log returns of CIFR, CORZ, HUT, IREN and WULF minus BITF, CLSK, MARA and RIOT. |
| 11, 14 | Scorecard R9, chain snapshot | Ten matched bins, weighted equally or by observed days. Constants: last value or prior 365-day mean, relative to Feb 17. |
| 12, 13 | Daily summary | Spot, active computing power and difficulty: observed levels and daily simulated quantiles. Dates start the final zero runs. |
| 15 | `etf-and-cme-flows`, daily summary, R12 | Feb 17 stock plus signed flows, versus opening stock less mean cumulative fund redemptions. Calendar returns use the preceding close. |
| 16 | `engine-ablation-shapley.csv`, daily summary | `all_disabled_mean`, `all_enabled_mean` and `shapley_mean` for `max_log_price_drawdown` (levels as 1 − exp(−x)) and 100 × `min_active_hashrate_fraction`. Observed: peak-to-low close and lowest daily hashrate estimate. |
| 17 | `early-warning-indicators.csv` | All 13 classifications reporting both recall and false-alarm rate; no invented negatives for onset or sale-window tests. |
| 19 | Plates 1, 4, 5, 13, 15, 17 | Peak-to-low close, final difficulty change, low-date hashrate and alert counts. Compare net flow ranks to same and following session returns. |
| 25 | `forecast-models.json`, entry `reach` | Error reduction in percent against the best simple rule at each horizon, with the 95% band over all horizons; parts outside the scale are cut off. |
| 26 | `collapse-causes.json` | Median final price (`q50`) of six versions of the coupled model; the bar uses the first run, the line the lowest and highest of six runs. |
| 27 | `other-models.json` | Error reduction in percent over both test periods (`gain`), Bitstamp prices; 59 of 63 tests. Left out: two loss limits (another unit), the difficulty drop (outside the scale) and the slow days. Diamonds: entry `hindsight`, for the direction measured against the best constant guess, like the triangles. |
| 28 | [curves10.json](../../research/round-10-strategy/curves10.json) | Value of $100,000 in dollars, every fifth trading day and the last one, for the joint and the leading model, a crude rule and two assets; 5% to 95% quantile of 4,000 random strategies. |
| 29 | [chance8.json](../../research/round-8-strategy/chance8.json) | Right calls in percent of 1,734 days and advantage in points; bars from the 5% to the 95% quantile of the moved calls. |
| 30 | [rules8.json](../../research/round-8-strategy/rules8.json), `chance8.json` | End value with the usual numbers; bars from the lowest to the highest end value of the neighboring numbers. |
| 31 | [grid8.json](../../research/round-8-strategy/grid8.json) | End value of 75 settings for each of five models; vertical spread is random. |
| 32 | [comb8.json](../../research/round-8-strategy/comb8.json), `comb8b.json` | Layers and weights from the programs; end value of the mean of nine runs; runs better than the learned rhythm. |
| 33 | [swing8.json](../../research/round-8-strategy/swing8.json) | Layers and weights from the programs of rounds 4 and 5; end value with the learned rhythm. |
| 34 | [matrix9.json](../../research/round-9-strategy/matrix9.json) | Forecast returns of the leading model in percent, every third trading day; borders of the rule. |
| 35, 36, 38 | Programs of the strategy tests | Layers, weights, inputs and training of the models; end values from `eval9.json`. |
| 37 | [rhythm9.json](../../research/round-9-strategy/rhythm9.json) | Price in dollars and wave in usual swings, every tenth trading day. |
| 39 | [chimps9.json](../../research/round-9-strategy/chimps9.json) | Base-2 logarithm of end value over that of holding bitcoin; quantiles of 10,000 random strategies each. |
| 39 | [timeline10.json](../../research/round-10-strategy/timeline10.json), entry `chimpanzees` | The same for the joint model. |
| 40 | [timeline10.json](../../research/round-10-strategy/timeline10.json) | Price in dollars, every fifth trading day; asset held between two changes. |
| 41 | [skill10.json](../../research/round-10-strategy/skill10.json) | Base-2 logarithm of end value over that of holding bitcoin; months until a correlation is significant at 5% with 80% power. |
| 42 | [eval11.json](../../research/round-11-strategy/eval11.json) | Area under the ROC curve with range from 2,000 resamplings of quarters; largest fall converted from mean log drawdown in percent. |
| 43 | [textbook11.json](../../research/round-11-strategy/textbook11.json), [fair11.json](../../research/round-11-strategy/fair11.json) | Number of coins by end value of one dollar; end values of strategies. |
| 44, 45, 50, 51 | Programs of the strategy tests, made-up examples | Layers, weights and rules; schematic drawings. |
| 46 | Rules of the Bitcoin protocol | New coins per day and dates of the halvings, those after 2024 estimated. |
| 47 | [rhythm9.json](../../research/round-9-strategy/rhythm9.json) | Price in dollars, every tenth trading day; arithmetic of gains and losses. |
| 48, 49, 52 | [textbook11.json](../../research/round-11-strategy/textbook11.json) | Price, highest price so far, returns over 21 trading days, shares held by three rules, random strategies, 1,712 shifts of the joint model. |
| 53 | [textbook12.json](../../research/round-12-strategy/textbook12.json) | Lowest distance from the last high in each month, in percent; shares and average returns by fifths of the swing. |
| 54 | Programs of the eighth strategy test | Schematic drawings, no measured values. |
| 55, 57 | [test12-test.json](../../research/round-12-strategy/test12-test.json) | Area under the ROC curve with range from 2,000 resamplings of years; average largest fall in percent; chance divided by the usual frequency. |
| 56 | [textbook12.json](../../research/round-12-strategy/textbook12.json) | Connections of the first layer; weights of one bred network. |
| 58 | [test13.json](../../research/round-13-strategy/test13.json) | Paired `PRICE`, `JOINT`, and `MACRO` ROC AUC with 95% year-block bootstrap ranges, mean largest fall in percent, and cumulative mean log growth on 12 untouched countries. |
| 59 | [val13.json](../../research/round-13-strategy/val13.json), [test13.json](../../research/round-13-strategy/test13.json), [later13.json](../../research/round-13-strategy/later13.json) | US validation log-score gain over `SWING` by decade, post-1989 AUC across five panels, and forecast-to-baseline ratio at eight retrospective market highs. |
| 60 | [runs](../../research/round-14-simrepair/runs/) (`backtest-manifest.json`, `table3-scorecard.json`, `hindcast-daily-summary.csv`), [remediated_ablation14.json](../../research/round-14-simrepair/remediated_ablation14.json), `etf-and-cme-flows` | 30-day window and terminal median Spot ETF custody (`million BTC`), daily median active hashrate (`EH/s`), remediated `all_disabled` vs. `all_enabled` collapse rates, and terminal median spot across Round 14 diagnostic `r2` cells. |
| 61 | [holdout14.json](../../research/round-14-simrepair/holdout14.json), [recalc14.json](../../research/checks/round-14-second-program/recalc14.json) | Daily BTC spot closes, estimated active hashrate, 14-session cumulative Spot ETF net flows, and 4-channel median (plus `spot_usd` cross-path mean) RMSE ratios against December 6 persistence with paired circular block-bootstrap `p`-values. |
| 104, 105, 106, 107, 108 | [coupled-nn-policy.json](../../configuration/coupled-nn-policy.json), [results20.json](../../research/round-20-coupled-rust/results20.json), [ablation20.json](../../research/round-20-coupled-rust/ablation20.json), [controls20.json](../../research/round-20-coupled-rust/controls20.json), [topology20.json](../../research/round-20-coupled-rust/topology20.json), [coupled-nn-snapshots.json](coupled-nn-snapshots.json) | Safe-Rust coupled cyclic dual-NN architecture, concrete `Cycle 0` vs. `Cycle 4` `NN1`/`NN2` topologies and decision-margin bottlenecks, analytical divisive gain curves, three-seed mean settling ticks and Almeida–Pineda cosines, persistent vector-payload footprint against `16 MiB` L2, per-seed `2020–2026` terminal wealth and drawdowns across variants and null controls, and `F1`–`F4` to `R1`–`R4` redesign map. |
| 123 | [table3-scorecard.json](inputs/table3-scorecard.json) | Row R9 difficulty-ratio RMSE and empirical quantile exceedance rates. |

## 5. Original figure assessment

Table 3 records the proposed editorial use of the original report figures. The manuscript uses study plates rather than embedding these report figures.

**Table 3.** Editorial assessment. `Original` names the report figure and `Recommendation` describes what to retain or replace.

| Original | Recommendation |
|---|---|
| 1 | The hashrate divergence is clear, but four panels and a shared key obscure it. Use plates 12 and 13 in the main text; keep the fee series as a diagnostic. |
| 2 | Replace with 11 and 14. The old comparison supports improvement over the frozen curve only and omits the simple alternatives. |
| 3 | Useful for comparing attribution methods and pool concentration. Use 16 for the price question, absent from the original. |
| 4 | Useful for dating stress episodes, not for distinguishing timely hits from false alarms. Use 17 to evaluate the warnings. |

## 6. Neural network field guide

From `programs/python`, run `uv run --locked python ../../paper/figures/build_atlas.py ../../scratch/atlas-replay` to verify [atlas-specs.json](atlas-specs.json) and rebuild the plates and two-up reading copy in a separate directory. Omit the output directory to refresh the tracked specifications and figures. The renderer uses Matplotlib 3.11.2 and NumPy 2.5.5 from the lock file. No training or PyTorch installation is required.

[The cards](atlas-cards.txt) identify the network, not the winning size for each horizon. Round 5 reads `gain_vs_present` for `A+B` from [the first run](../../research/round-5-networks/results-first-run.json), with `C2` for the six-family average. Round 12 reads the [test results](../../research/round-12-strategy/test12-test.json): AUC gain over Swing and the log-growth difference versus constant exposure, annualized using the elapsed test days divided by 365.25. Round 19 uses [planned results](../../research/round-19-selforg/test19.json); only the explicitly marked “Repaired” comparison uses [the correction](../../research/round-19-selforg/correction19.json). The companion TDNN is outside the Holm family.

[The starting arrays](inputs/atlas-starts.npz) store the Round 9 bubble weights, Round 12 rewiring masks, and Round 15 base weights, counts, gates and mixtures used for the seed checks. For an optional refresh, use Python 3.14.11, NumPy 2.5.5, Matplotlib 3.11.2 and CPU PyTorch 2.16.0 (see [SOFTWARE](../../docs/SOFTWARE.md)) and run `python ../../paper/figures/build_atlas.py --export-starts` from `programs/python`. The export replays recorded seeds without fitting. The regular build checks the archived masks and network dimensions. For Round 15, the checks depend on the design. Sizes and widths are compared for all 12 members. Trained weights are compared for the first member of three designs, for all members of the modular design, and only for the one member of the self-surgery design without a reset.

## 7. Experimental coupled cyclic neural system

Run `python3.14 -B programs/python/figures_coupled_nn.py --output scratch/r20-figures` from the repository root (and `python3.14 -m pytest programs/python/test_figures_coupled_nn.py` to verify `468pt` vector contracts, `458pt` right-margin bounds, determinism, and exact numerical alignment) to reproduce plates `104`–`108` directly from [configuration/coupled-nn-policy.json](../../configuration/coupled-nn-policy.json), [coupled-nn-snapshots.json](coupled-nn-snapshots.json), and [research/round-20-coupled-rust](../../research/round-20-coupled-rust/README.md).
