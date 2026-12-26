---
title: "PoW Security Models Round 20 coupled networks"
document_type: "readme"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-26"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models Round 20 coupled networks

**The coupled policy did not pass.** All three seeds held Treasury bills for all `1,754` sessions, turning `$100,000` into `$121,085` with a `0.209%` maximum drawdown. Bitcoin reached `$660,731`, world shares `$223,184` and a simple Bitcoin/bills moving-average rule `$626,864`. The coupled policy made no switches even after `1,093` delayed learning updates per seed. Its low drawdown reflects the asset it held, not demonstrated timing skill. These are historical simulations on a previously examined path, not blind evidence or trading advice.

## 1. Results

Table 1 shows how the result changed when we altered one component. The three seeds repeat the indicated hexadecimal byte 32 times. The July 2013 outlier was not selected as a replacement for the planned start.

**Table 1.** End wealth in USD at zero added delay on January 2, 2020 through December 23, 2026. All variants use two full training cycles and the same starting capital and fee schedule. SHY replaces BIL in the bond slot.

| Variant | Seed `01` | Seed `02` | Seed `03` |
|---|---:|---:|---:|
| Coupled | 121,085 | 121,085 | 121,085 |
| Frozen test | 121,085 | 121,085 | 121,085 |
| NN1 argmax | 25,164 | 224,478 | 104,872 |
| No divisive normalization | 121,085 | 121,085 | 121,085 |
| Fixed random reservoir, readouts learn | 130,254 | 112,963 | 121,085 |
| Standard Bitcoin open/close | 121,085 | 121,085 | 121,085 |
| SHY | 113,286 | 113,286 | 113,286 |
| July 2013 start | 825,325 | 121,085 | 121,085 |
| January 2015 start | 223,184 | 121,085 | 121,085 |
| Mask and age only | 121,085 | 121,085 | 121,085 |

NN1 alone switched `835`, `787` and `736` times. Without fees its fixed decisions reached `$97,432`, `$989,882` and `$398,947`; at five times fees they reached `$110`, `$579` and `$490`. The coupled runs reached `$121,109`, `$121,085`, `$121,049` and `$120,988` at `0`, `1`, `2.5` and `5` times fees. Each extra delay from zero to five sessions left the coupled result unchanged. Delay means for NN1 were `$60,267`, `$111,076` and `$105,683`. These are **fixed-call replays**, delaying the entire position sequence with a bills holding before its first fill, not retraining under altered costs or feeding delayed results back to the learner.

All `1,753` paired nonzero circular shifts give unadjusted upper-tail probabilities `0.104`, `0.928` and `0.669` on the log wealth ratio to NN1. Holm across six tests gives `0.623`, `1` and `1`. All `10,000` turnover-matched random traders per seed did at least as well as the coupled policy: with zero switches, the null reduces to random buy-and-hold. No claim follows from a single seed. Annual omission results are attribution, not retraining.

## 2. Model and chronology

The [configuration](../../configuration/coupled-nn-policy.json) sets the dated partitions, seed, graph budgets and all tunings. The [Rust model](../../programs/rust/powsec-core/src/coupled_nn.rs) uses separate ChaCha20 streams, sparse incoming rows, dense linear readouts, random fixed error feedback and per-cell thresholds. Graph sizes count hidden neurons and forward synapses, including readout edges. The two hot arrays use eight bytes per sparse edge, not eight bytes per entire-network state. A shuffled ring guarantees an initial cycle. Births add random incoming and outgoing edges. Pruning ranks sparse edges by final absolute weight times mean absolute presynaptic activity, then repeatedly removes hidden vertices without both a recurrent input and output. Counts include all lost incident edges and readouts. Cyclicity is tested after each pass by directed graph peeling.

The first graph grew `404` cells, lost `46,863` synapses, had no isolated deaths and finished with `10,404` cells and `995,153` synapses for each seed. The second grew `41`, lost `3,367` to `3,610` synapses and lost `3` to `7` cells. Both remained cyclic. Both took the full four ticks on every full-policy holdout day. **Neither met the configured output tolerance on those days.** Divisive normalization bounds hidden activation, not convergence. The cap therefore matters. Full runs took `34.1–34.4 s` each with nine concurrent jobs; all `33` runs took `110.4 s` together. A second full replay after extending the fixture schema identifier reproduced all 33 daily ledgers and model outputs exactly; only timing, binary and schema provenance changed. Timings are machine- and load-dependent, not a latency guarantee.

Each morning uses only previous completed sessions: `757` levels support `756` disjoint return lags in `16` buckets. Each observed return contributes equally to its bucket mean. Other channels include realized and downside root-mean-square returns, Parkinson range volatility, volume relative to trailing positive volume, volume-return products, drawdown, pairwise correlation, and signed inverse-hyperbolic-sine changes in auxiliary levels. Mask fractions and trailing missing-run lengths relative to bucket length distinguish absent returns from zero. The first graph has `1,680` input channels. Its eight outputs target centered intraday log returns, a cost-hurdle gain, three one-hot oracle switch gains and dispersion. The second consumes these outputs, tick fraction, residual, forecast spread, holdings, smoothed turnover and drawdown. Its four outputs estimate scaled log gains versus holding. A shift must beat the hold score by the configured margin. NN1-only ignores NN2 in the decision, but still records its diagnostics. During testing only the previous session's settled state and realized regret beyond the margin can trigger a weak update; no final-session update is applied.

The portfolio starts uninvested with a bills fallback. Entry charges one purchase. A switch charges a sale then a purchase; holding costs nothing. Yesterday's asset earns the overnight return including weekends. Today's asset earns the intraday return. There is no terminal liquidation. Intraday alone including fees reached `$101,310` for the full model. The CLI writes daily wealth and both factors; the independent replay differed by at most `$0.000000004` across all runs. The December 30, 2022 raw-source cut reproduced every prior daily record, including scores, weights, clocks and wealth, for all seeds.

## 3. Data boundaries

The input calendar consists of SPY sessions from 2009 plus a December 31, 2008 anchor. The four timestamps are prior-row availability, decision at `09:29` Eastern, fill-window start at `09:30`, and session close at `16:00` or `13:00`. Bitcoin uses the first and final hours' five-minute bar typical prices weighted by bar volume, **not** tick or dollar-trade VWAP. A full UTC-day proxy is an auxiliary feature in both variants. The archive has `114,387` zero-volume bars; `59` morning and `71` evening training windows fall back to stale standard marks. On December 23, 2026, five-minute data were unavailable. Both variants instead use the hourly `10:00` open and `16:00` close. The clock marks the window start, not a guarantee of fills at its first instant.

Daily Bitcoin levels in the local archive begin in January 2011. The July 2013 start still has masked lags; January 2015 has a full prior Bitcoin price window, not complete coverage of every auxiliary series. The MSCI World index supplies warm-up levels and a separate auxiliary series. The execution series uses a short SPY bridge through January 12, 2012, then adjusted URTH; SPY supplies volume. URTH has `198` zero-volume training sessions and none in test. These are proxy marks, not proof of executable prices. BIL and SHY use consistently adjusted OHLC. Lagged economic series include nominal and real rates, liquidity, spreads, stress and attention. Revised vintages, retrospective ETF adjustments and precomputed Round 7 features remain limitations that a truncation check cannot exclude. Source hashes, exact lags, gaps and substitutions appear in [results20.json](results20.json).

## 4. Replay

Run from the repository root with `POWSEC_DATA_ROOT` set to the authorized local archive. Python `3.14`, NumPy `2.5.5` and pandas `3.1.2` were used. Dependencies for Rust are unchanged. Keep panels and daily traces outside the checkout. The public summaries contain no raw vendor panels. Compare analytical results separately from timing and binary metadata.

```sh
work=$(mktemp -d)
r=research/round-20-coupled-rust
(cd programs/rust && cargo build --locked --release -p powsec-cli)
python3.14 -B "$r/prepare_data20.py" --out "$work"
python3.14 -B "$r/run20.py" --work "$work" --jobs 9
python3.14 -B "$r/controls20.py" --work "$work" --out "$work"
(cd "$r" && shasum -a 256 -c HASHES.txt)
```

For a small synthetic run without vendor files, use `programs/rust/target/release/powsec-cli coupled-nn --config configuration/fixtures/coupled-nn-small.json --panel configuration/fixtures/coupled-nn.csv`. The CSV header fixes column order. Empty fields denote unavailable observations. Each run emits the explicit seed, crate version, target, schema and configuration hashes and the SHA-256 of the entire single-file panel as its dataset manifest hash. The replay stores `calls-01.csv` through `calls-03.csv` and complete per-run JSON ledgers in the external directory.

## 5. Contents

Table 2 identifies every accompanying file.

**Table 2.** Directory contents. `Entry` links each file, and `Responsibility` states its purpose.

| Entry | Responsibility |
|---|---|
| [CHANGELOG](CHANGELOG.md) | Changes to this directory |
| [PLAN.txt](PLAN.txt) | Comparison, decision rule and known outcomes recorded before running |
| [HASHES.txt](HASHES.txt) | SHA-256 checksums for the plan, programs and reports |
| [prepare_data20.py](prepare_data20.py) | Local input transformation, source cut and price-proxy checks |
| [run20.py](run20.py) | Full-size release runner, seeds and ablation overrides |
| [controls20.py](controls20.py) | Independent replay, stress tests, timing null, random controls and Holm correction |
| [results20.json](results20.json) | Main metrics, passive comparisons and source metadata |
| [results20.txt](results20.txt) | Human-readable comparison for every run |
| [ablation20.json](ablation20.json) | Per-seed variants, intraday factors, fees and delays |
| [controls20.json](controls20.json) | Paired controls, annual attribution and truncation checks |
| [topology20.json](topology20.json) | Training and test diagnostics, timings and provenance digests |
